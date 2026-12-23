"""Write and read DXT1/DXT5 .dds textures with a full mip chain (numpy only).

Victoria 3's "standard" mesh shader reads three textures:
  diffuse     DXT1  RGB colour (sRGB)
  normal      DXT5  G = normal x, A = normal y, B = light emitted at night, R unused
  properties  DXT5  R = share of the map tint to keep out, G = specular, B = metalness,
                    A = roughness
"""
import struct
from pathlib import Path

import numpy as np


def _blocks(img):
    h, w, c = img.shape
    return img.reshape(h // 4, 4, w // 4, 4, c).swapaxes(1, 2).reshape(-1, 16, c)


def _pad(img):
    h, w = img.shape[:2]
    return np.pad(img, ((0, -h % 4), (0, -w % 4), (0, 0)), mode="edge")


def _pack565(rgb):
    q = np.rint(rgb / 255.0 * np.array([31, 63, 31])).astype(np.uint16)
    return (q[..., 0] << 11) | (q[..., 1] << 5) | q[..., 2]


def _unpack565(c):
    c = c.astype(np.int32)
    return np.stack([(c >> 11) * 255 / 31, ((c >> 5) & 63) * 255 / 63, (c & 31) * 255 / 31], -1)


def _colour_blocks(px):
    """BC1 colour: end points on the block's main axis, indices by nearest palette entry."""
    mean = px.mean(1, keepdims=True)
    d = px - mean
    cov = np.einsum("bic,bid->bcd", d, d)
    axis = np.linalg.eigh(cov)[1][:, :, -1]
    t = np.einsum("bic,bc->bi", d, axis)
    lo = np.clip(mean[:, 0] + axis * t.min(1)[:, None], 0, 255)
    hi = np.clip(mean[:, 0] + axis * t.max(1)[:, None], 0, 255)
    c0, c1 = _pack565(hi), _pack565(lo)
    swap = c0 < c1
    c0, c1 = np.where(swap, c1, c0), np.where(swap, c0, c1)
    p0, p1 = _unpack565(c0), _unpack565(c1)
    pal = np.stack([p0, p1, (2 * p0 + p1) / 3, (p0 + 2 * p1) / 3], 1)
    idx = ((px[:, :, None] - pal[:, None]) ** 2).sum(-1).argmin(-1).astype(np.uint32)
    idx[c0 == c1] = 0  # equal end points select the three-colour mode; index 0 is safe
    bits = (idx << (2 * np.arange(16, dtype=np.uint32))).sum(1).astype(np.uint32)
    out = np.zeros(len(px), dtype=[("c0", "<u2"), ("c1", "<u2"), ("i", "<u4")])
    out["c0"], out["c1"], out["i"] = c0, c1, bits
    return out


def _alpha_blocks(a):
    a0, a1 = a.max(1), a.min(1)
    steps = np.arange(1, 7)
    pal = np.concatenate([a0[:, None], a1[:, None],
                          ((7 - steps) * a0[:, None] + steps * a1[:, None]) / 7], 1)
    idx = np.abs(a[:, :, None] - pal[:, None]).argmin(-1).astype(np.uint64)
    idx[a0 == a1] = 0
    bits = (idx << (3 * np.arange(16, dtype=np.uint64))).sum(1).astype(np.uint64)
    raw = np.zeros((len(a), 8), np.uint8)
    raw[:, 0], raw[:, 1] = a0, a1
    for k in range(6):
        raw[:, 2 + k] = (bits >> np.uint64(8 * k)) & np.uint64(255)
    return raw


def encode(img, fmt):
    img = _pad(np.clip(np.rint(img), 0, 255).astype(np.float64))
    px = _blocks(img)
    colour = np.frombuffer(_colour_blocks(px[:, :, :3]).tobytes(), np.uint8).reshape(-1, 8)
    if fmt == "DXT1":
        return colour.tobytes()
    return np.concatenate([_alpha_blocks(px[:, :, 3]), colour], 1).tobytes()


def save(path, img, fmt, mips=True):
    """img: height x width x 3 (DXT1) or 4 (DXT5), 0..255; the top level's sides must divide by four."""
    img = np.asarray(img, np.float64)
    h, w = img.shape[:2]
    levels = [img]
    while mips and max(levels[-1].shape[:2]) > 1:
        top = levels[-1]
        if top.shape[0] > 1:
            top = (top[0:-1:2] + top[1::2]) / 2
        if top.shape[1] > 1:
            top = (top[:, 0:-1:2] + top[:, 1::2]) / 2
        levels.append(top)
    body = [encode(level, fmt) for level in levels]
    header = struct.pack("<4s7I44x", b"DDS ", 124, 0xA1007 if mips else 0x81007, h, w, len(body[0]), 0, len(levels) if mips else 0)
    header += struct.pack("<2I4s5I", 32, 4, fmt.encode(), 0, 0, 0, 0, 0)
    header += struct.pack("<5I", 0x401008 if mips else 0x1000, 0, 0, 0, 0)
    Path(path).write_bytes(header + b"".join(body))


def save_plain(path, img):
    """Uncompressed 32-bit file without mipmaps, for sizes that do not divide by four. img: height x width x 4, 0..255."""
    img = np.asarray(img, np.uint8)
    h, w = img.shape[:2]
    header = struct.pack("<4s7I44x", b"DDS ", 124, 0x2100F, h, w, w * 4, 1, 1)
    header += struct.pack("<2I4s5I", 32, 0x41, b"", 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    header += struct.pack("<5I", 0x1000, 0, 0, 0, 0)
    Path(path).write_bytes(header + img[..., [2, 1, 0, 3]].tobytes())


def load(path):
    """Decode the top level of a DXT1/DXT5 file to height x width x 4 (0..255)."""
    data = Path(path).read_bytes()
    h, w = struct.unpack_from("<2I", data, 12)
    fmt = data[84:88].decode()
    if fmt not in ("DXT1", "DXT5"):
        raise ValueError("%s: only DXT1 and DXT5 are read, not %r" % (path, fmt))
    size = 8 if fmt == "DXT1" else 16
    bh, bw = (h + 3) // 4, (w + 3) // 4
    raw = np.frombuffer(data, np.uint8, bh * bw * size, 128).reshape(-1, size)
    col = np.frombuffer(raw[:, -8:].tobytes(), dtype=[("c0", "<u2"), ("c1", "<u2"), ("i", "<u4")])
    p0, p1 = _unpack565(col["c0"]), _unpack565(col["c1"])
    four = ((col["c0"] > col["c1"]) | (fmt == "DXT5"))[:, None]
    pal = np.stack([p0, p1, np.where(four, (2 * p0 + p1) / 3, (p0 + p1) / 2),
                    np.where(four, (p0 + 2 * p1) / 3, 0)], 1)
    idx = (col["i"][:, None] >> (2 * np.arange(16, dtype=np.uint32))) & 3
    out = np.full((len(raw), 16, 4), 255.0)
    out[:, :, :3] = np.take_along_axis(pal, idx[:, :, None].astype(np.int64), 1)
    if fmt == "DXT5":
        a0, a1 = raw[:, 0].astype(float), raw[:, 1].astype(float)
        bits = sum(raw[:, 2 + k].astype(np.uint64) << np.uint64(8 * k) for k in range(6))
        ai = ((bits[:, None] >> (3 * np.arange(16, dtype=np.uint64))) & np.uint64(7)).astype(np.int64)
        s = np.arange(1, 7)
        eight = np.concatenate([a0[:, None], a1[:, None],
                                ((7 - s) * a0[:, None] + s * a1[:, None]) / 7], 1)
        f = np.arange(1, 5)
        six = np.concatenate([a0[:, None], a1[:, None],
                              ((5 - f) * a0[:, None] + f * a1[:, None]) / 5,
                              np.zeros((len(raw), 1)), np.full((len(raw), 1), 255.0)], 1)
        out[:, :, 3] = np.take_along_axis(np.where((a0 > a1)[:, None], eight, six), ai, 1)
    return out.reshape(bh, bw, 4, 4, 4).swapaxes(1, 2).reshape(bh * 4, bw * 4, 4)[:h, :w]
