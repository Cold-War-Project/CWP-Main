"""Reads and writes the picture format of the game. Interface textures are written the way the
game's own skins are: uncompressed BGRA with a full mip chain, so dark gradients don't band.
"""
import struct

import numpy as np
from PIL import Image


def read(path):
    """RGBA, float32, 0 to 1."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:4] == b"DDS " and data[84:88] == b"\0\0\0\0":
        h, w = struct.unpack_from("<II", data, 12)
        bits, r, g, b, a = struct.unpack_from("<IIIII", data, 88)
        if bits == 32:
            px = np.frombuffer(data, "<u4", w * h, 128).reshape(h, w)
            out = np.empty((h, w, 4), np.uint8)
            for i, m in enumerate((r, g, b)):
                shift = (m & -m).bit_length() - 1 if m else 0
                out[..., i] = (px & m) >> shift
            out[..., 3] = (px >> ((a & -a).bit_length() - 1)) & 255 if a else 255
            return out.astype(np.float32) / 255
    return np.asarray(Image.open(path).convert("RGBA"), np.float32) / 255


def shrink(t, axis, m):
    """Area filter from n to m samples along one axis, m <= n."""
    t = np.moveaxis(t, axis, 0)
    n = t.shape[0]
    if m == n:
        return np.moveaxis(t, 0, axis)
    c = np.concatenate([np.zeros((1,) + t.shape[1:], np.float64), np.cumsum(t, 0, dtype=np.float64)])
    at = np.arange(m + 1) * (n / m)
    i = np.minimum(at.astype(int), n - 1)
    f = (at - i).reshape((-1,) + (1,) * (t.ndim - 1))
    v = c[i] * (1 - f) + c[i + 1] * f
    return np.moveaxis(((v[1:] - v[:-1]) * (m / n)).astype(np.float32), 0, axis)


def resize(t, w, h):
    """Smaller copy. Colour is weighted by alpha, so that edges don't get a dark fringe."""
    a = shrink(shrink(t[..., 3:4], 0, h), 1, w)
    pre = shrink(shrink(t[..., :3] * t[..., 3:4], 0, h), 1, w)
    raw = shrink(shrink(t[..., :3], 0, h), 1, w)
    return np.concatenate([np.where(a > 1e-3, pre / np.maximum(a, 1e-3), raw), a], -1)


def half(t):
    return resize(t, max(1, t.shape[1] // 2), max(1, t.shape[0] // 2))


def write(path, rgba, mips=True):
    """rgba: float array 0 to 1 (h, w, 4) or a PIL image."""
    if isinstance(rgba, Image.Image):
        rgba = np.asarray(rgba.convert("RGBA"), np.float32) / 255
    t = np.clip(rgba.astype(np.float32), 0, 1)
    h, w = t.shape[:2]
    levels = [t]
    while mips and max(levels[-1].shape[:2]) > 1:
        levels.append(half(levels[-1]))
    flags = 0x1 | 0x2 | 0x4 | 0x8 | 0x1000 | (0x20000 if mips else 0)
    caps = 0x1000 | (0x400008 if mips else 0)
    head = b"DDS " + struct.pack("<7I", 124, flags, h, w, w * 4, 0, len(levels) if mips else 0)
    head += b"\0" * 44
    head += struct.pack("<2I4s5I", 32, 0x41, b"\0" * 4, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    head += struct.pack("<5I", caps, 0, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(head)
        for lv in levels:
            f.write((lv[..., [2, 1, 0, 3]] * 255 + 0.5).astype(np.uint8).tobytes())
