"""Draws interface textures the way the game's pdxgui_sprite shaders do (cw/pdxgui_sprite_base.fxh)."""

from __future__ import annotations

import math
import struct
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image

from data import Report
from library import Folders

SIMPLE, TILED, STRETCHED = 0, 1, 2

Array = np.ndarray


class Texture:
	"""A texture with its mip levels, values 0..1. Colours stay as stored: the interface does not convert them."""

	def __init__(self, pixels: Array, has_mips: bool):
		self.levels = [pixels]
		self.has_mips = has_mips
		self.height, self.width = pixels.shape[:2]

	def level(self, number: int) -> Array:
		while len(self.levels) <= number and min(self.levels[-1].shape[:2]) > 1:
			last = self.levels[-1]
			height, width = last.shape[0] // 2 * 2, last.shape[1] // 2 * 2
			quarter = last[:height, :width].reshape(height // 2, 2, width // 2, 2, 4).mean(axis=(1, 3))
			self.levels.append(quarter)
		return self.levels[min(number, len(self.levels) - 1)]

	def sample(self, u: Array, v: Array, lod: float) -> Array:
		"""Trilinear sampling with clamped edges. u and v are a row and a column, or one full array each."""
		if not self.has_mips or lod <= 0:
			return _bilinear(self.levels[0], u, v)
		low = int(lod)
		part = lod - low
		result = _bilinear(self.level(low), u, v)
		if part > 0.01:
			result = result * (1 - part) + _bilinear(self.level(low + 1), u, v) * part
		return result


def _split(position: Array, count: int) -> tuple[Array, Array, Array]:
	exact = position * count - 0.5
	first = np.floor(exact)
	part = (exact - first).astype(np.float32)
	first = first.astype(np.int64)
	return np.clip(first, 0, count - 1), np.clip(first + 1, 0, count - 1), part


def _bilinear(image: Array, u: Array, v: Array) -> Array:
	height, width = image.shape[:2]
	x0, x1, fx = _split(u, width)
	y0, y1, fy = _split(v, height)
	if u.ndim == 1:
		rows = image[y0] * (1 - fy)[:, None, None] + image[y1] * fy[:, None, None]
		return rows[:, x0] * (1 - fx)[None, :, None] + rows[:, x1] * fx[None, :, None]
	fx, fy = fx[..., None], fy[..., None]
	top = image[y0, x0] * (1 - fx) + image[y0, x1] * fx
	bottom = image[y1, x0] * (1 - fx) + image[y1, x1] * fx
	return top * (1 - fy) + bottom * fy


@dataclass
class Layer:
	"""One texture of a sprite: the base, or a modify_texture on top of it. Sizes are screen pixels at scale 1."""

	texture: Texture
	kind: int = SIMPLE
	border: tuple[float, float, float, float] = (0, 0, 0, 0)  # left, top, right, bottom
	density: float = 1.0
	frame: int = 1
	frame_size: tuple[float, float] | None = None
	mirror: tuple[bool, bool] = (False, False)
	translate: tuple[float, float] = (0, 0)
	rotate: float = 0.0
	color: tuple[float, float, float, float] = (1, 1, 1, 1)
	alpha: float = 1.0
	blend: str = "normal"
	channel: int = 3
	lod_bias: float = 0.0
	image_size: tuple[float, float] = field(init=False)
	uv_rect: tuple[float, float, float, float] = field(init=False)

	def __post_init__(self) -> None:
		"""Find the part of the texture that holds the frame. Frames count from 1, row by row."""
		whole = (self.texture.width / self.density, self.texture.height / self.density)
		self.image_size, self.uv_rect = whole, (0.0, 0.0, 1.0, 1.0)
		if not self.frame_size or min(self.frame_size) <= 0:
			return
		columns = max(1, round(whole[0] / self.frame_size[0]))
		rows = max(1, round(whole[1] / self.frame_size[1]))
		index = max(0, self.frame - 1)
		row = min(index // columns, rows - 1)
		column = min(index - row * columns, columns - 1)
		width, height = self.frame_size[0] / whole[0], self.frame_size[1] / whole[1]
		self.image_size = self.frame_size
		self.uv_rect = (column * width, row * height, width, height)


def _axis(
	where: Array, size: float, image: float, start: float, length: float, before: float, after: float, kind: int
) -> Array:
	"""Texture coordinates along one axis for positions 0..1 across the sprite (SampleSpriteTexture)."""
	if kind == SIMPLE or size <= 0:
		return start + where * length
	if before + after > size:
		before = before * size / (before + after)
		after = size - before
	pixels = where * size
	middle, texture_middle = size - before - after, image - before - after
	scale = length / image
	inner = np.zeros_like(where)
	if middle > 0:
		inner = (pixels - before) / middle
		if kind == TILED and texture_middle > 0:
			inner = np.mod(inner * middle / texture_middle, 1.0)
	return np.where(
		pixels <= before,
		start + pixels * scale,
		np.where(
			pixels >= size - after,
			start + length - (size - pixels) * scale,
			start + (before + inner * texture_middle) * scale,
		),
	)


def sample_layer(layer: Layer, across: Array, down: Array, size: tuple[float, float], zoom: float) -> Array:
	"""The layer's colours for sprite positions 0..1. `zoom` is output pixels per screen pixel."""
	if layer.mirror[0]:
		across = 1 - across
	if layer.mirror[1]:
		down = 1 - down
	left, top, right, bottom = layer.border
	start_u, start_v, length_u, length_v = layer.uv_rect
	u = _axis(across, size[0], layer.image_size[0], start_u, length_u, left, right, layer.kind)
	v = _axis(down, size[1], layer.image_size[1], start_v, length_v, top, bottom, layer.kind)
	u, v = u + layer.translate[0], v + layer.translate[1]
	if layer.rotate:
		sine, cosine = math.sin(layer.rotate), math.cos(layer.rotate)
		x = (np.broadcast_to(u[None, :], (len(v), len(u))) - 0.5) * size[0]
		y = (np.broadcast_to(v[:, None], (len(v), len(u))) - 0.5) * size[1]
		u, v = (x * cosine - y * sine) / size[0] + 0.5, (y * cosine + x * sine) / size[1] + 0.5
	# Texels per output pixel: cornered sprites keep the texture's own scale, simple ones are fitted to the size
	fitted = size if layer.kind == SIMPLE else layer.image_size
	step = max(
		length_u * layer.texture.width / max(fitted[0], 1e-6), length_v * layer.texture.height / max(fitted[1], 1e-6)
	)
	lod = math.log2(max(step / zoom, 1e-6)) + layer.lod_bias
	return layer.texture.sample(u, v, lod)


def _overlay(base: Array, blend: Array) -> Array:
	return np.where(base < 0.5, 2 * base * blend, 1 - 2 * (1 - base) * (1 - blend))


def _color_dodge(base: Array, blend: Array) -> Array:
	return np.where(blend >= 1, blend, np.minimum(base / np.maximum(1 - blend, 1e-6), 1))


_BLENDS = {
	"add": lambda base, blend: base + blend,
	"overlay": _overlay,
	"multiply": lambda base, blend: base * blend,
	"colordodge": _color_dodge,
	"lighten": np.maximum,
	"darken": np.minimum,
}


def draw_sprite(
	base: Layer, modifiers: list[Layer], across: Array, down: Array, size: tuple[float, float], zoom: float
) -> Array:
	"""The finished sprite, rows x columns x 4, for pixels at the places `across` and `down` (0..1) on it."""
	result = sample_layer(base, across, down, size, zoom).astype(np.float32, copy=True)
	mask: Array | float = 1.0
	for layer in modifiers:
		blend = sample_layer(layer, across, down, size, zoom)
		if layer.color != (1, 1, 1, 1):
			blend = blend * np.asarray(layer.color, dtype=np.float32)
		opacity = mask * layer.alpha
		if layer.blend == "mask":
			mask = blend[..., layer.channel : layer.channel + 1] * opacity
		elif layer.blend == "alphamultiply":
			result[..., 3:] *= 1 + (blend[..., layer.channel : layer.channel + 1] - 1) * opacity
		elif layer.blend == "normal":
			amount = blend[..., 3:] * opacity
			result[..., :3] += (blend[..., :3] - result[..., :3]) * amount
		else:
			mixed = _BLENDS[layer.blend](result[..., :3], blend[..., :3])
			result[..., :3] += (mixed - result[..., :3]) * opacity
	return np.clip(result, 0, 1, out=result)


def _uncompressed_dds(data: bytes) -> Array | None:
	"""Pixels of a DDS file with plain 24 or 32 bit colours, else None.

	Pillow can read these too, but one byte at a time in Python: seconds for a large background.
	"""
	if data[:4] != b"DDS " or len(data) < 128:
		return None
	height, width = struct.unpack_from("<II", data, 12)
	flags, code, bits, *masks = struct.unpack_from("<I4sIIIII", data, 80)
	start = 128
	if code == b"DX10":
		start, bits = 148, 32
		layout = struct.unpack_from("<I", data, 128)[0]
		if layout not in (28, 29, 87, 91):  # R8G8B8A8 and B8G8R8A8, each also as sRGB
			return None
		masks = [0xFF, 0xFF00, 0xFF0000, 0xFF000000]
		if layout in (87, 91):
			masks[0], masks[2] = masks[2], masks[0]
	elif flags & 0x4 or not flags & 0x40 or bits not in (24, 32):
		return None
	places = {0xFF: 0, 0xFF00: 1, 0xFF0000: 2, 0xFF000000: 3}
	if any(mask not in places for mask in masks[:3]):
		return None
	count = bits // 8
	raw = np.frombuffer(data, np.uint8, width * height * count, start).reshape(height, width, count)
	pixels = np.ones((height, width, 4), dtype=np.float32)
	for channel, mask in enumerate(masks):
		if mask in places and places[mask] < count and (channel < 3 or code == b"DX10" or flags & 0x1):
			pixels[..., channel] = raw[..., places[mask]] / np.float32(255)
	return pixels


# These come with the engine, not with the game's own gfx folder
_PLAIN_COLORS = {"gfx/interface/colors/white.dds": 1.0, "gfx/interface/colors/black.dds": 0.0}


class TextureStore:
	"""Opens each texture once."""

	def __init__(self, folders: Folders, report: Report):
		self.folders = folders
		self.report = report
		self._textures: dict[str, Texture | None] = {}

	def get(self, name: str) -> Texture | None:
		if name not in self._textures:
			self._textures[name] = self._open(name)
		return self._textures[name]

	def _open(self, name: str) -> Texture | None:
		path = Path(__file__).parent / name[5:] if name.startswith("tool:") else self.folders.texture(name)
		if path is None and name in _PLAIN_COLORS:
			return Texture(np.array([[[_PLAIN_COLORS[name]] * 3 + [1.0]]], dtype=np.float32), has_mips=False)
		if path is None:
			self.report.add("texture files not found", name)
			return None
		try:
			data = path.read_bytes()
			pixels = _uncompressed_dds(data)
			if pixels is None:
				with Image.open(path) as image:
					pixels = np.asarray(image.convert("RGBA"), dtype=np.float32) / 255
		except (OSError, NotImplementedError, ValueError, SyntaxError, struct.error) as error:
			self.report.add("texture files that cannot be read", f"{name} ({error})")
			return None
		has_mips = data[:4] == b"DDS " and int.from_bytes(data[28:32], "little") > 1
		return Texture(pixels, has_mips)
