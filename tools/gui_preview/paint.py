"""Paints a laid out widget tree onto a picture."""

from __future__ import annotations

import colorsys
import hashlib
import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from data import UNKNOWN, Report
from layout import SCROLLBAR_WIDTH, fills_from_the_far_end, is_round, progress, text_align
from sprites import SIMPLE, STRETCHED, TILED, Layer, TextureStore, draw_sprite, sample_layer
from text import Run, TextEngine
from tree import Widget

_SPRITE_KINDS = {"corneredtiled": TILED, "corneredstretched": STRETCHED}
_DRAWS_TEXTURE = {"icon", "button", "checkbutton", "window", "background", "editbox", "margin_widget", "widget"}
# Drawn where the game shows a person
_SILHOUETTE = "gfx/interface/cwp_ui/portrait/silhouette.dds"
_PERSON = "tool:person.png"
# The soft shadow behind letters, fitted to a screenshot: blur in screen pixels, then strengthened
_SHADOW_BLUR = 1.43
_STRONGER = [min(255, round(value * 1.24)) for value in range(256)]
_CHANNELS = {"red": 0, "green": 1, "blue": 2, "alpha": 3}

Box = tuple[float, float, float, float]


class Painter:
	def __init__(self, canvas: Image.Image, texts: TextEngine, textures: TextureStore, report: Report, zoom: float):
		self.pixels = np.asarray(canvas.convert("RGB"), dtype=np.float32) / 255
		self.height, self.width = self.pixels.shape[:2]
		self.texts = texts
		self.textures = textures
		self.report = report
		self.zoom = zoom
		self.outlines: list[tuple[Box, str]] = []

	def image(self) -> Image.Image:
		return Image.fromarray((np.clip(self.pixels, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")

	def paint(self, root: Widget) -> None:
		screen = (0.0, 0.0, float(self.width), float(self.height))
		self._widget(root, 0.0, 0.0, self.zoom, 1.0, screen)

	# --- one widget and what is in it

	def _widget(self, widget: Widget, x: float, y: float, zoom: float, alpha: float, clip: Box) -> None:
		"""`x`, `y` and `clip` are output pixels; `zoom` is output pixels per unit of the parent."""
		if not widget.visible:
			return
		x += widget.pos[0] * zoom
		y += widget.pos[1] * zoom
		zoom *= widget.scale
		alpha *= max(0.0, widget.number("alpha", 1.0))
		width, height = widget.size[0] * zoom, widget.size[1] * zoom
		if widget.children or widget.backgrounds or widget.props.keys() & {"text", "raw_text", "texture"}:
			self.outlines.append(((x, y, x + width, y + height), widget.name))
		if alpha <= 0.003:
			return
		if widget.flag("scissor") or widget.base == "scrollarea":
			clip = _cut(clip, (x, y, x + width, y + height))
			if clip[2] <= clip[0] or clip[3] <= clip[1]:
				return
		for background in widget.backgrounds:
			self._background(background, x, y, widget.size, zoom, alpha, clip)
		self._own_look(widget, x, y, zoom, alpha, clip)
		if widget.text_layout:
			self._text(widget, x, y, zoom, alpha, clip)
		content = widget.parts.get("scrollwidget")
		if content:
			for child in content.children:
				self._widget(child, x, y, zoom, alpha, clip)
			self._scrollbar(widget, content, x, y, zoom, alpha, clip)
		for child in widget.children:
			self._widget(child, x, y, zoom, alpha, clip)

	def _background(
		self, background: Widget, x: float, y: float, size: list[float], zoom: float, alpha: float, clip: Box
	) -> None:
		if not background.visible:
			return
		left, top, right, bottom = background.margins()
		area = [size[0] + left + right, size[1] + top + bottom]
		alpha *= max(0.0, background.number("alpha", 1.0))
		self._sprite(background, "texture", x - left * zoom, y - top * zoom, area, zoom, alpha, clip)

	def _own_look(self, widget: Widget, x: float, y: float, zoom: float, alpha: float, clip: Box) -> None:
		if is_round(widget):
			self._pie(widget, x, y, zoom, alpha, clip)
		elif widget.base == "progressbar":
			self._progressbar(widget, x, y, zoom, alpha, clip)
		elif widget.base in ("piechart", "progresspie"):
			self._circle(x, y, widget.size, zoom, alpha, clip)
		elif widget.base in ("treemapchart", "plotline", "minimap", "colorpicker"):
			self._placeholder(widget.base, x, y, widget.size, zoom, alpha, clip)
		elif widget.base == "portrait_button":
			# The faces of two opponents have no frame and no background of their own
			alone = "environment_front_generals" in str(widget.props.get("portrait_texture", ""))
			widget.props.setdefault("stand_in", _PERSON if alone else _SILHOUETTE)
			self._sprite(widget, "stand_in", x, y, widget.size, zoom, alpha, clip)
		elif widget.base in _DRAWS_TEXTURE and widget.props.get("texture"):
			self._sprite(widget, "texture", x, y, widget.size, zoom, alpha, clip)

	# --- sprites

	def _sprite(
		self, widget: Widget, key: str, x: float, y: float, size: list[float], zoom: float, alpha: float, clip: Box,
		part: Box | None = None,
	) -> None:  # fmt: skip
		"""Draw a texture property with all its modify_textures. `part` keeps only a share (0..1) of the area."""
		name = widget.props.get(key)
		if isinstance(name, str) and name.startswith("["):
			value = widget.scope.evaluate(name)
			if value is UNKNOWN or not isinstance(value, str):
				if "flag" in name.lower():
					self._flag(widget, x, y, size, zoom, alpha, clip)
				else:
					self.report.add("pictures without a value, box drawn", name)
					self._placeholder("", x, y, size, zoom, alpha, clip)
				return
			name = value
		if not name or size[0] <= 0 or size[1] <= 0:
			return
		texture = self.textures.get(str(name))
		if texture is None:
			self._placeholder("", x, y, size, zoom, alpha, clip)
			return
		base = self._layer(widget, texture, self._frame(widget))
		modifiers = []
		for modifier in widget.modify:
			layer = self._modifier(modifier)
			if layer:
				modifiers.append(layer)
		area: Box = (x, y, x + size[0] * zoom, y + size[1] * zoom)
		window = self._window(_share(area, part) if part else area, clip)
		if window is None:
			return
		sprite = draw_sprite(base, modifiers, *_places(window, area), (size[0], size[1]), zoom)
		color = self._color(widget, "color")
		tint = self._color(widget, "tintcolor")
		if color or tint:
			for factor in (color, tint):
				if factor:
					sprite = sprite * np.asarray(factor, dtype=np.float32)
			np.clip(sprite, 0, 1, out=sprite)
		effect = widget.word("effectname")
		if effect == "greyedout" or (not widget.enabled and effect != "nograyoutondisable"):
			grey = sprite[..., :3] @ np.array([0.212671, 0.715160, 0.072169], dtype=np.float32)
			sprite[..., :3] = grey[..., None]
		self._blend(window, sprite[..., :3], sprite[..., 3:] * alpha)

	def _frame(self, widget: Widget) -> int:
		if widget.base in ("button", "checkbutton"):
			if not widget.enabled and "disableframe" in widget.props:
				return int(widget.number("disableframe", 1))
			pressed = widget.base == "checkbutton" and widget.flag("checked")
			if "down" in widget.props and widget.scope.evaluate(str(widget.props["down"])) is True:
				pressed = True
			if pressed and "downframe" in widget.props:
				return int(widget.number("downframe", 1))
			if "upframe" in widget.props:
				return int(widget.number("upframe", 1))
		return int(widget.number("frame", 1))

	def _layer(self, widget: Widget, texture: Any, frame: int) -> Layer:
		borders = [0.0, 0.0, 0.0, 0.0]
		names = {"spriteborder_left": 0, "spriteborder_top": 1, "spriteborder_right": 2, "spriteborder_bottom": 3}
		for key in widget.props:
			if key == "spriteborder":
				across, down = (widget.scope.number(part, 0.0, "spriteborder") for part in widget.pair("spriteborder"))
				borders = [across, down, across, down]
			elif key in names:
				borders[names[key]] = widget.number(key)
		kind = _SPRITE_KINDS.get(widget.word("spriteType") or widget.word("spritetype"), SIMPLE)
		frame_size = widget.pair("framesize")
		sized = frame_size[0] is not None
		translate = widget.pair("translate_uv")
		mirror = widget.word("mirror")
		return Layer(
			texture,
			kind=kind,
			border=(borders[0], borders[1], borders[2], borders[3]),
			density=widget.number("texture_density", 1.0) or 1.0,
			frame=frame,
			frame_size=tuple(widget.scope.number(part, 0.0, "framesize") for part in frame_size) if sized else None,
			mirror=("horizontal" in mirror, "vertical" in mirror),
			translate=tuple(widget.scope.number(part, 0.0, "translate_uv") for part in translate)
			if translate[0] is not None
			else (0.0, 0.0),
			rotate=math.radians(widget.number("rotate_uv")),
			lod_bias=widget.number("mipmaplodbias"),
		)

	def _modifier(self, modifier: Widget) -> Layer | None:
		alpha = modifier.number("alpha", 1.0)
		name = modifier.props.get("texture")
		if not modifier.visible or alpha <= 0 or not isinstance(name, str):
			return None
		if name.startswith("["):
			value = modifier.scope.evaluate(name)
			if not isinstance(value, str):
				return None
			name = value
		texture = self.textures.get(name)
		if texture is None:
			return None
		layer = self._layer(modifier, texture, int(modifier.number("frame", 1)))
		layer.alpha = alpha
		layer.color = self._color(modifier, "color") or (1, 1, 1, 1)
		layer.blend = modifier.word("blend_mode") or "add"
		layer.channel = _CHANNELS.get(modifier.word("mask_channel"), 3)
		return layer

	def _color(self, widget: Widget, key: str) -> tuple[float, float, float, float] | None:
		value = widget.props.get(key)
		space = "rgb"
		if isinstance(value, tuple):
			space, body = value
			value = [entry[1] for entry in body]
		if isinstance(value, str) and value.startswith("["):
			value = widget.scope.evaluate(value)
			if value is UNKNOWN:
				self.report.add("colours without a value, drawn untinted", str(widget.props[key]))
				return None
		if not isinstance(value, (list, tuple)) or len(value) < 3:
			return None
		numbers = [widget.scope.number(part, 1.0, key) for part in value][:4]
		if space.startswith("hsv"):
			hue = numbers[0] / 360 if space == "hsv360" else numbers[0]
			divide = 100 if space == "hsv360" else 1
			numbers[:3] = colorsys.hsv_to_rgb(hue, numbers[1] / divide, numbers[2] / divide)
		elif max(numbers[:3]) > 1.5 and space == "rgb" and isinstance(widget.props.get(key), tuple):
			numbers[:3] = [number / 255 for number in numbers[:3]]
		numbers += [1.0] * (4 - len(numbers))
		return numbers[0], numbers[1], numbers[2], numbers[3]

	# --- progress

	def _progressbar(self, widget: Widget, x: float, y: float, zoom: float, alpha: float, clip: Box) -> None:
		share = progress(widget)
		vertical = widget.word("direction") == "vertical"
		filled: Box = (0.0, 0.0, share, 1.0) if not vertical else (0.0, 0.0, 1.0, share)
		rest: Box = (share, 0.0, 1.0, 1.0) if not vertical else (0.0, share, 1.0, 1.0)
		if fills_from_the_far_end(widget):
			filled = (1 - share, 0.0, 1.0, 1.0) if not vertical else (0.0, 1 - share, 1.0, 1.0)
			rest = (0.0, 0.0, 1 - share, 1.0) if not vertical else (0.0, 0.0, 1.0, 1 - share)
		if share < 1:
			self._sprite(widget, "noprogresstexture", x, y, widget.size, zoom, alpha, clip, rest)
		if share > 0:
			self._sprite(widget, "progresstexture", x, y, widget.size, zoom, alpha, clip, filled)
		marker = widget.parts.get("marker")
		if marker and marker.visible:
			for child in marker.children:
				self._widget(child, x, y, zoom, alpha, clip)

	def _pie(self, widget: Widget, x: float, y: float, zoom: float, alpha: float, clip: Box) -> None:
		"""gui_progresspie.shader: frame `frame` shows clockwise from the top as far as the progress goes."""
		name = widget.props.get("texture")
		texture = self.textures.get(name) if isinstance(name, str) and name and not name.startswith("[") else None
		if widget.number("max", 1.0) != 1:
			self.report.add(
				"round bars whose `max` the game ignores: it draws the value from 0 to 1, divide it",
				f"{widget.file}:{widget.line}",
			)
		if texture is None:
			self._circle(x, y, widget.size, zoom, alpha, clip)
			return
		size = (widget.size[0], widget.size[1])
		area: Box = (x, y, x + size[0] * zoom, y + size[1] * zoom)
		window = self._window(area, clip)
		if window is None:
			return
		across, down = _places(window, area)
		front_frame = int(widget.number("frame", 2))
		back, front = (
			draw_sprite(self._layer(widget, texture, frame), [], across, down, size, zoom)
			for frame in (1 if front_frame != 1 else 2, front_frame)
		)
		color = self._color(widget, "color")
		if color:
			front = front * np.asarray(color, dtype=np.float32)
		turn = (np.arctan2(across[None, :] - 0.5, 0.5 - down[:, None]) / (2 * np.pi)) % 1.0
		filled = (turn <= progress(widget)).astype(np.float32)[..., None]
		mixed = back + (front - back) * filled
		self._blend(window, mixed[..., :3], mixed[..., 3:] * alpha)

	# --- stand-ins

	def _flag(
		self, widget: Widget, x: float, y: float, size: list[float], zoom: float, alpha: float, clip: Box
	) -> None:
		"""A coloured rectangle for a country flag; the colour comes from the data file or from the name."""
		scope = widget.scope
		country = scope.evaluate("[Country.GetName]")
		if country is UNKNOWN:
			country = scope.evaluate("[PdxGuiWidget.GetIndexInDataModel]")
		country = "ours" if country is UNKNOWN else str(country)
		color = scope.flag_color(country)
		if isinstance(color, str) and not color.startswith("#"):
			self._flag_picture(widget, Path(color), x, y, size, zoom, alpha, clip)
			return
		if not isinstance(color, str):
			hue = int(hashlib.sha1(country.encode()).hexdigest()[:4], 16) / 65535
			red, green, blue = colorsys.hsv_to_rgb(hue, 0.55, 0.62)
		else:
			red, green, blue = (int(color.lstrip("#")[index : index + 2], 16) / 255 for index in (0, 2, 4))
		box: Box = (x, y, x + size[0] * zoom, y + size[1] * zoom)
		if "entity_instance" in widget.props:
			box = _share(box, (0.04, 0.06, 0.7, 0.9))  # the waving 3D flag in its picture, measured in the top bar
		box = (round(box[0]), round(box[1]), round(box[2]), round(box[3]))
		self._fill(box, (red, green, blue), alpha, clip)
		third = (box[3] - box[1]) / 3
		self._fill((box[0], round(box[1] + third), box[2], round(box[3] - third)), (0.9, 0.9, 0.88), alpha * 0.55, clip)
		self._frame_lines(box, (0.1, 0.09, 0.08), alpha, clip)

	def _flag_picture(
		self, widget: Widget, path: Path, x: float, y: float, size: list[float], zoom: float, alpha: float, clip: Box
	) -> None:
		box: Box = (round(x), round(y), round(x + size[0] * zoom), round(y + size[1] * zoom))
		window = self._window(box, clip)
		if window is None:
			return
		width, height = int(box[2] - box[0]), int(box[3] - box[1])
		with Image.open(path) as picture:
			flag = np.asarray(picture.convert("RGB").resize((width, height), Image.LANCZOS), dtype=np.float32) / 255
		left, top = window[0] - int(box[0]), window[1] - int(box[1])
		cloth: Array | float = alpha
		for modifier in widget.modify:
			layer = self._modifier(modifier)
			if layer and layer.blend == "alphamultiply":
				mask = sample_layer(layer, *_places(window, box), (size[0], size[1]), zoom)
				cloth = cloth * mask[..., layer.channel : layer.channel + 1]
		self._blend(window, flag[top : top + window[3] - window[1], left : left + window[2] - window[0]], cloth)
		self._frame_lines(box, (0.1, 0.09, 0.08), alpha, clip)

	def _placeholder(
		self, label: str, x: float, y: float, size: list[float], zoom: float, alpha: float, clip: Box
	) -> None:
		box: Box = (round(x), round(y), round(x + size[0] * zoom), round(y + size[1] * zoom))
		self._fill(box, (0.35, 0.4, 0.45), alpha * 0.35, clip)
		self._frame_lines(box, (0.6, 0.65, 0.7), alpha * 0.8, clip)
		if label:
			self._draw_text(label, ImageFont.load_default(11), (0.8, 0.85, 0.9), box[0] + 4, box[1] + 12, alpha, clip)

	def _circle(self, x: float, y: float, size: list[float], zoom: float, alpha: float, clip: Box) -> None:
		width, height = max(1, round(size[0] * zoom)), max(1, round(size[1] * zoom))
		disc = Image.new("L", (width, height), 0)
		ImageDraw.Draw(disc).ellipse((0, 0, width - 1, height - 1), fill=255)
		self._mask(disc, (0.45, 0.5, 0.55), round(x), round(y), alpha * 0.8, clip)

	def _scrollbar(
		self, widget: Widget, content: Widget, x: float, y: float, zoom: float, alpha: float, clip: Box
	) -> None:
		"""A track and a slider when the content is higher than the area; the content stands at its top."""
		height = widget.size[1]
		if content.size[1] <= height + 0.5 or widget.word("scrollbarpolicy_vertical") == "always_off":
			return
		left = x + (widget.size[0] - SCROLLBAR_WIDTH) * zoom
		slider = max(30.0, height * height / content.size[1])
		bar = next(iter(widget.parts["scrollbar_vertical"].children), None) if "scrollbar_vertical" in widget.parts else None
		for name, length, shade in (("track", height, 0.1), ("slider", slider, 0.45)):
			button = next(iter(bar.parts[name].children), None) if bar and name in bar.parts else None
			if button:
				self._sprite(button, "texture", left, y, [SCROLLBAR_WIDTH, length], zoom, alpha, clip)
			else:
				right = left + SCROLLBAR_WIDTH * zoom
				self._fill((left, y, right, y + length * zoom), (shade, shade, shade), alpha * 0.8, clip)

	# --- text

	def _text(self, widget: Widget, x: float, y: float, zoom: float, alpha: float, clip: Box) -> None:
		laid = widget.text_layout
		margins = widget.margins() if widget.base == "textbox" else [0.0, 0.0, 0.0, 0.0]
		room = [widget.size[0] - margins[0] - margins[2], widget.size[1] - margins[1] - margins[3]]
		across, down = text_align(widget) if widget.word("align") or widget.base == "textbox" else (0.5, 0.5)
		tint = self._color(widget, "fonttintcolor")
		top = margins[1] + (room[1] - laid.height) * down
		places: list[tuple[Run, float, float]] = []
		# Letters stand on whole pixels. The rounding and the quarter pixel are fitted to 104 texts in four screenshots:
		# 88 stand on the game's own pixel, the others one beside it
		corner = (math.floor(x + 0.01), math.floor(y + 0.01))
		for line in laid.lines:
			cursor = margins[0] + (room[0] - line.width) * across - line.lead
			baseline = corner[1] + math.floor((top + laid.baseline + 0.25) * zoom)
			for run in line.runs:
				places.append((run, corner[0] + math.floor(cursor * zoom + 0.5), baseline))
				cursor += run.width
			top += laid.step
		# All shadows go below all letters, or the shadow of one word would darken the end of the word before it
		for run, left, baseline in places:
			if run.style.shadow and not run.icon:
				self._run(run, left, baseline, zoom, alpha, clip, tint, shadow=True)
		for run, left, baseline in places:
			if run.icon:
				self._text_icon(run, left, baseline, zoom, alpha, clip)
			else:
				self._run(run, left, baseline, zoom, alpha, clip, tint)

	def _run(
		self, run: Run, x: float, y: float, zoom: float, alpha: float, clip: Box, tint: tuple[float, ...] | None,
		shadow: bool = False,
	) -> None:  # fmt: skip
		font = self.texts.fonts.get(run.style, zoom)
		color = list(run.style.color)
		if tint:
			color = [part * factor for part, factor in zip(color, tint)]
		alpha *= color[3]
		ink = (0.0, 0.0, 0.0) if shadow else (color[0], color[1], color[2])
		split = self.texts.fonts.kerned_parts if zoom == 1 else self.texts.fonts.letters
		for place, letters in split(run.style, run.text):
			self._draw_text(letters, font, ink, x + place * zoom, y, alpha, clip, _SHADOW_BLUR * zoom if shadow else 0)
		if run.style.underline and not shadow:
			below = y + 2 * zoom
			self._fill((x, below, x + run.width * zoom, below + zoom), ink, alpha, clip)

	def _draw_text(
		self, text: str, font: Any, color: tuple[float, float, float], x: float, y: float, alpha: float, clip: Box,
		blur: float = 0.0,
	) -> None:  # fmt: skip
		"""Draw with the baseline at `y`."""
		left, top, right, bottom = (math.floor(value) for value in font.getbbox(text, anchor="ls"))
		if right <= left or bottom <= top:
			return
		pad = 2 + math.ceil(3 * blur)
		mask = Image.new("L", (right - left + 2 * pad, bottom - top + 2 * pad), 0)
		ImageDraw.Draw(mask).text((pad - left, pad - top), text, font=font, fill=255, anchor="ls")
		if blur:
			mask = mask.filter(ImageFilter.GaussianBlur(blur)).point(_STRONGER)
		self._mask(mask, color, round(x) + left - pad, round(y) + top - pad, alpha, clip)

	def _text_icon(self, run: Run, x: float, baseline: float, zoom: float, alpha: float, clip: Box) -> None:
		entry, width, height, below = self.texts.icon_box(run.icon, run.style)
		texture = self.textures.get(str(entry.get("texture"))) if entry.get("texture") else None
		left, top = round(x), round(baseline + (below - height) * zoom)
		across, down = max(1, round(width * zoom)), max(1, round(height * zoom))
		if texture is None:
			self.report.add("text icons not found", run.icon)
			self._placeholder("", left + zoom, top + zoom, [width - 2, height - 2], zoom, alpha, clip)
			return
		frame = entry.get("framesize")
		layer = Layer(
			texture,
			frame=int(float(entry.get("frame", 1))),
			frame_size=(float(frame[0]), float(frame[1])) if frame else None,
		)
		area: Box = (left, top, left + across, top + down)
		window = self._window(area, clip)
		if window:
			sprite = draw_sprite(layer, [], *_places(window, area), (width, height), zoom)
			self._blend(window, sprite[..., :3], sprite[..., 3:] * alpha)

	# --- pixels

	def _window(self, box: Box, clip: Box) -> tuple[int, int, int, int] | None:
		"""The visible part of a box as whole pixels, or None. A pixel counts when its centre is inside."""
		left, top = (max(0, math.ceil(max(box[side], clip[side]) - 0.5)) for side in (0, 1))
		right = min(self.width, math.ceil(min(box[2], clip[2]) - 0.5))
		bottom = min(self.height, math.ceil(min(box[3], clip[3]) - 0.5))
		return (left, top, right, bottom) if right > left and bottom > top else None

	def _blend(self, window: tuple[int, int, int, int], color: Any, alpha: Any) -> None:
		target = self.pixels[window[1] : window[3], window[0] : window[2]]
		target += (color - target) * alpha

	def _fill(self, box: Box, color: tuple[float, float, float], alpha: float, clip: Box) -> None:
		window = self._window(box, clip)
		if window:
			self._blend(window, np.asarray(color, dtype=np.float32), alpha)

	def _frame_lines(self, box: Box, color: tuple[float, float, float], alpha: float, clip: Box) -> None:
		left, top, right, bottom = box
		thick = max(1, round(self.zoom))
		for side in (
			(left, top, right, top + thick), (left, bottom - thick, right, bottom),
			(left, top + thick, left + thick, bottom - thick), (right - thick, top + thick, right, bottom - thick),
		):  # fmt: skip
			self._fill(side, color, alpha, clip)

	def _mask(self, mask: Image.Image, color: tuple[float, ...], x: int, y: int, alpha: float, clip: Box) -> None:
		window = self._window((x, y, x + mask.width, y + mask.height), clip)
		if window:
			cover = np.asarray(mask, dtype=np.float32)[window[1] - y : window[3] - y, window[0] - x : window[2] - x]
			self._blend(window, np.asarray(color, dtype=np.float32), cover[..., None] / 255 * alpha)

	def draw_outlines(self) -> None:
		"""--boxes: a thin frame and the name of every widget, in a colour per nesting order."""
		screen = (0.0, 0.0, float(self.width), float(self.height))
		font = ImageFont.load_default(10)
		for index, (box, name) in enumerate(self.outlines):
			color = colorsys.hsv_to_rgb(index * 0.137 % 1, 0.75, 1.0)
			self._frame_lines(box, color, 0.8, screen)
			if box[2] - box[0] > 16 and box[3] - box[1] > 8:
				self._draw_text(name, font, color, box[0] + 2, box[1] + 9, 0.95, screen)


def _places(window: tuple[int, int, int, int], area: Box) -> tuple[np.ndarray, np.ndarray]:
	"""Where the columns and the rows of a window lie on the area it belongs to, 0 to 1."""
	across = (np.arange(window[0], window[2]) + 0.5 - area[0]) / (area[2] - area[0])
	down = (np.arange(window[1], window[3]) + 0.5 - area[1]) / (area[3] - area[1])
	return across, down


def _share(area: Box, part: Box) -> Box:
	"""The part of an area given as shares (0..1) of its width and height."""
	width, height = area[2] - area[0], area[3] - area[1]
	return (
		area[0] + part[0] * width, area[1] + part[1] * height, area[0] + part[2] * width, area[1] + part[3] * height
	)  # fmt: skip


def _cut(one: Box, two: Box) -> Box:
	return max(one[0], two[0]), max(one[1], two[1]), min(one[2], two[2]), min(one[3], two[3])
