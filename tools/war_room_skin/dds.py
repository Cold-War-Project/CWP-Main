"""Reads and writes the picture format of the game. Interface textures are written the way the
game's own skins are: uncompressed BGRA with a full mip chain, so dark gradients don't band.
Only a texture of one single colour (a glow over the whole screen) is compressed: DXT5 keeps its
transparency smooth at a quarter of the size.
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


def dxt5(t):
    """Blocks of a texture whose colour is the same everywhere: only the transparency varies."""
    r, g, b = (int(round(float(c) * m)) for c, m in zip(t[0, 0, :3], (31, 63, 31)))
    c = r << 11 | g << 5 | b
    a = np.pad(t[..., 3], ((0, -t.shape[0] % 4), (0, -t.shape[1] % 4)), mode="edge") * 255
    h, w = a.shape
    a = a.reshape(h // 4, 4, w // 4, 4).swapaxes(1, 2).reshape(-1, 16)
    hi, lo = np.ceil(a.max(1)).astype(int), np.floor(a.min(1)).astype(int)
    hi = np.where(hi == lo, np.minimum(lo + 1, 255), hi)
    lo = np.where(hi == lo, hi - 1, lo)
    step = np.rint((hi[:, None] - a) / (hi - lo)[:, None] * 7).astype(np.uint64)  # 0 = hi, 7 = lo
    code = np.where(step == 0, 0, np.where(step == 7, 1, step + 1)).astype(np.uint64)
    bits = (code << (3 * np.arange(16, dtype=np.uint64))).sum(1, dtype=np.uint64)
    out = np.zeros(len(a), np.dtype([("hi", "u1"), ("lo", "u1"), ("a", "u1", 6), ("c", "<u2", 2), ("i", "<u4")]))
    out["hi"], out["lo"], out["c"] = hi, lo, c
    out["a"] = bits.astype("<u8").view(np.uint8).reshape(-1, 8)[:, :6]
    return out.tobytes()


def write(path, rgba, mips=True):
    """rgba: float array 0 to 1 (h, w, 4) or a PIL image."""
    if isinstance(rgba, Image.Image):
        rgba = np.asarray(rgba.convert("RGBA"), np.float32) / 255
    t = np.clip(rgba.astype(np.float32), 0, 1)
    h, w = t.shape[:2]
    levels = [t]
    while mips and max(levels[-1].shape[:2]) > 1:
        levels.append(half(levels[-1]))
    packed = h * w > 4e6 and not np.ptp(t[..., :3], (0, 1)).any()
    flags = 0x1 | 0x2 | 0x4 | 0x1000 | (0x80000 if packed else 0x8) | (0x20000 if mips else 0)
    caps = 0x1000 | (0x400008 if mips else 0)
    head = b"DDS " + struct.pack("<7I", 124, flags, h, w, h * w if packed else w * 4, 0, len(levels) if mips else 0)
    head += b"\0" * 44
    if packed:
        head += struct.pack("<2I4s5I", 32, 0x4, b"DXT5", 0, 0, 0, 0, 0)
    else:
        head += struct.pack("<2I4s5I", 32, 0x41, b"\0" * 4, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    head += struct.pack("<5I", caps, 0, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(head)
        for lv in levels:
            f.write(dxt5(lv) if packed else (lv[..., [2, 1, 0, 3]] * 255 + 0.5).astype(np.uint8).tobytes())
