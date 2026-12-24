"""Reads and writes the picture format of the game. Interface textures are written as BC7 with a full
mip chain: a quarter of the memory of vanilla's uncompressed ones, and dark gradients still don't band
(DXT5 would). That needs the package etcpak 0.9.13 (newer versions crash). Small textures stay
uncompressed BGRA, because thin lines suffer there and little memory is at stake, and so do sizes that
don't divide by 4, which the graphics card refuses to compress.
"""
import struct

import numpy as np
from PIL import Image

try:
    import etcpak
    QUALITY = etcpak.BC7CompressBlockParams()
    QUALITY.init_linear_weights()
    QUALITY.m_uber_level = 2
except ImportError:
    QUALITY = None
SMALL = 8192  # pixels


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


def bc7(t):
    """One mip level as BC7 blocks. The game's own newest pictures use the same format."""
    if t.shape[0] % 4 or t.shape[1] % 4:
        t = np.pad(t, ((0, -t.shape[0] % 4), (0, -t.shape[1] % 4), (0, 0)), mode="edge")
    h, w = t.shape[0] // 4, t.shape[1] // 4
    clear = np.pad(t[..., 3].reshape(h, 4, w, 4).max((1, 3)) < 0.002, 1, mode="wrap")
    hidden = np.logical_and.reduce([clear[y:y + h, x:x + w] for y in range(3) for x in range(3)])
    if hidden.any():  # nobody sees the colour of a clear block among clear blocks; one colour makes small files
        t = np.where(np.repeat(np.repeat(hidden, 4, 0), 4, 1)[..., None], 0, t)
    return etcpak.compress_bc7((t * 255 + 0.5).astype(np.uint8).tobytes(), w * 4, h * 4, QUALITY)


def write(path, rgba, mips=True):
    """rgba: float array 0 to 1 (h, w, 4) or a PIL image."""
    if isinstance(rgba, Image.Image):
        rgba = np.asarray(rgba.convert("RGBA"), np.float32) / 255
    t = np.clip(rgba.astype(np.float32), 0, 1)
    h, w = t.shape[:2]
    levels = [t]
    while mips and max(levels[-1].shape[:2]) > 1:
        levels.append(half(levels[-1]))
    packed = QUALITY is not None and h * w >= SMALL and h % 4 == 0 and w % 4 == 0
    flags = 0x1 | 0x2 | 0x4 | 0x1000 | (0x80000 if packed else 0x8) | (0x20000 if mips else 0)
    caps = 0x1000 | (0x400008 if mips else 0)
    size = w * h if packed else w * 4
    head = b"DDS " + struct.pack("<7I", 124, flags, h, w, size, 1 if packed else 0, len(levels) if mips else 0)
    head += b"\0" * 44
    if packed:
        head += struct.pack("<2I4s5I", 32, 0x4, b"DX10", 0, 0, 0, 0, 0)
    else:
        head += struct.pack("<2I4s5I", 32, 0x41, b"\0" * 4, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    head += struct.pack("<5I", caps, 0, 0, 0, 0)
    if packed:
        head += struct.pack("<5I", 98, 3, 0, 1, 1)  # BC7_UNORM, 2D, one picture, plain transparency
    with open(path, "wb") as f:
        f.write(head)
        for lv in levels:
            f.write(bc7(lv) if packed else (lv[..., [2, 1, 0, 3]] * 255 + 0.5).astype(np.uint8).tobytes())
