"""Read the game's own file formats for the preview: .dds with mips and cube faces, .mesh with every
UV set, .asset / accessory_variations script. Reading only; nothing of Paradox's is copied."""
import re
import struct
from functools import lru_cache
from pathlib import Path

import numpy as np

from body import load as load_tree


# ---------------------------------------------------------------- script
def script(path):
    """A Paradox script file as nested lists of (key, value); value is a string or such a list."""
    text = Path(path).read_text(encoding="utf-8-sig", errors="replace")
    text = re.sub(r"#[^\n]*", "", text)
    tokens = re.findall(r'"[^"]*"|[{}=]|[^\s{}="]+', text)
    pos = 0

    def block():
        nonlocal pos
        out = []
        while pos < len(tokens) and tokens[pos] != "}":
            key = tokens[pos].strip('"')
            pos += 1
            if pos < len(tokens) and tokens[pos] == "=":
                pos += 1
                if tokens[pos] == "{":
                    pos += 1
                    out.append((key, block()))
                    pos += 1
                elif pos + 1 < len(tokens) and tokens[pos + 1] == "{" and tokens[pos] in ("hsv", "rgb", "cylindrical"):
                    kind = tokens[pos]
                    pos += 2
                    out.append((key, [(kind, block())]))
                    pos += 1
                else:
                    out.append((key, tokens[pos].strip('"')))
                    pos += 1
            elif key == "{":
                out.append(("", block()))
                pos += 1
            else:
                out.append((key, None))
        return out

    return block()


def first(block, key, default=None):
    return next((v for k, v in block if k == key), default)


def every(block, key):
    return [v for k, v in block if k == key]


def numbers(block):
    return [float(k) for k, _ in block]


# ---------------------------------------------------------------- dds
def _565(c):
    c = c.astype(np.int32)
    return np.stack([(c >> 11) / 31, ((c >> 5) & 63) / 63, (c & 31) / 31], -1)


def _bc(raw, fmt):
    size = 8 if fmt == "DXT1" else 16
    raw = raw.reshape(-1, size)
    col = np.frombuffer(raw[:, -8:].tobytes(), dtype=[("c0", "<u2"), ("c1", "<u2"), ("i", "<u4")])
    p0, p1 = _565(col["c0"]), _565(col["c1"])
    four = ((col["c0"] > col["c1"]) | (fmt != "DXT1"))[:, None]
    pal = np.stack([p0, p1, np.where(four, (2 * p0 + p1) / 3, (p0 + p1) / 2),
                    np.where(four, (p0 + 2 * p1) / 3, 0)], 1)
    idx = (col["i"][:, None] >> (2 * np.arange(16, dtype=np.uint32))) & 3
    out = np.ones((len(raw), 16, 4), np.float32)
    out[:, :, :3] = np.take_along_axis(pal, idx[:, :, None].astype(np.int64), 1)
    if fmt == "DXT5":
        a0, a1 = raw[:, 0].astype(float), raw[:, 1].astype(float)
        bits = sum(raw[:, 2 + k].astype(np.uint64) << np.uint64(8 * k) for k in range(6))
        ai = ((bits[:, None] >> (3 * np.arange(16, dtype=np.uint64))) & np.uint64(7)).astype(np.int64)
        s, f = np.arange(1, 7), np.arange(1, 5)
        eight = np.concatenate([a0[:, None], a1[:, None], ((7 - s) * a0[:, None] + s * a1[:, None]) / 7], 1)
        six = np.concatenate([a0[:, None], a1[:, None], ((5 - f) * a0[:, None] + f * a1[:, None]) / 5,
                              np.zeros((len(raw), 1)), np.full((len(raw), 1), 255.0)], 1)
        out[:, :, 3] = np.take_along_axis(np.where((a0 > a1)[:, None], eight, six), ai, 1) / 255
    elif fmt == "DXT3":
        bits = sum(raw[:, k].astype(np.uint64) << np.uint64(8 * k) for k in range(8))
        out[:, :, 3] = ((bits[:, None] >> (4 * np.arange(16, dtype=np.uint64))) & np.uint64(15)).astype(float) / 15
    return out


@lru_cache(maxsize=None)
def dds(path):
    """[faces][mips] of height x width x RGBA float32 in 0..1 (as stored, no colour conversion)."""
    data = Path(path).read_bytes()
    h, w = struct.unpack_from("<2I", data, 12)
    mips = max(1, struct.unpack_from("<I", data, 28)[0])
    fourcc, bits = data[84:88].strip(b"\0").decode("latin-1"), struct.unpack_from("<I", data, 88)[0]
    masks = struct.unpack_from("<4I", data, 92)
    faces = 6 if struct.unpack_from("<I", data, 112)[0] & 0x200 else 1
    pos = 128
    if fourcc == "DX10":
        raise ValueError("%s: BC7 textures are not read" % path)
    out = []
    for _ in range(faces):
        levels, x, y = [], w, h
        for _ in range(mips):
            if fourcc:
                bw, bh = (x + 3) // 4, (y + 3) // 4
                size = bw * bh * (8 if fourcc == "DXT1" else 16)
                px = _bc(np.frombuffer(data, np.uint8, size, pos), fourcc)
                img = px.reshape(bh, bw, 4, 4, 4).swapaxes(1, 2).reshape(bh * 4, bw * 4, 4)[:y, :x]
            else:
                n = bits // 8
                size = x * y * n
                raw = np.frombuffer(data, np.uint8, size, pos).reshape(y, x, n)
                img = np.ones((y, x, 4), np.float32)
                for c, m in enumerate(masks):
                    if m:
                        img[..., c] = raw[..., (m.bit_length() - 8) // 8] / 255
            levels.append(np.ascontiguousarray(img, np.float32))
            pos += size
            if x == 1 and y == 1:
                break
            x, y = max(1, x // 2), max(1, y // 2)
        out.append(levels)
    return out


# ---------------------------------------------------------------- mesh
class Mesh:
    pass


@lru_cache(maxsize=None)
def read_mesh(path):
    tree = load_tree(str(path))
    out = []
    for shape in tree.find("object").c:
        skeleton = shape.find("skeleton")
        for node in (c for c in shape.c if c.name == "mesh"):
            m = Mesh()
            m.name = shape.name
            m.p = node.p["p"].reshape(-1, 3).astype(np.float64)
            m.n = node.p["n"].reshape(-1, 3).astype(np.float64)
            m.ta = node.p["ta"].reshape(-1, 4).astype(np.float64) if "ta" in node.p else None
            m.tri = node.p["tri"].reshape(-1, 3).astype(np.int64)
            m.uv = [node.p["u%d" % k].reshape(-1, 2).astype(np.float64) for k in range(4) if "u%d" % k in node.p]
            skin = node.find("skin")
            m.ix = skin.p["ix"].reshape(-1, 4) if skin else None
            m.w = skin.p["w"].reshape(-1, 4).astype(np.float64) if skin else None
            m.bones = [b.name.split(":")[-1] for b in skeleton.c] if skeleton else None
            m.skeleton = skeleton
            mat = node.find("material")
            m.material = dict(mat.p) if mat else {}
            out.append(m)
    return out
