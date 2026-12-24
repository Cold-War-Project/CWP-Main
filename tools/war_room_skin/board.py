#!/usr/bin/env python3
"""The map side of the war room skin: zoomed out, the paper map becomes a black board lit from
behind, lying on a black lacquered table under a ring of lamps.

    python3 board.py --cache DIR [--only flatmap table ...] [--vanilla GAMEFOLDER]

Everything is painted by code. The coast comes from the mod's own map_data (provinces.png and the
sea and lake lists of default.map), because the game's map shader tells land from water by
province too. The tools on the table need the shapes of vanilla's meshes: they are only painted
when --vanilla names the game folder.

Coordinates are pixels of the flat map (8192 x 3616), colours are stored values from 0 to 1.
"""
import argparse
import re
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import dds

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[2]
MAPS = ROOT / "gfx/map/textures/cwp_war_room"
MODELS = ROOT / "gfx/models/papermap/cwp_war_room"
FONT = ROOT / "fonts/cwe/BebasNeue.ttf"

W, H = 8192, 3616
LAND, SEA, LAKE = 0, 1, 2

# The map is a Miller projection. Zero point and scale were fitted to twenty capes (error: 3 px).
K = W / (2 * np.pi)
X0, Y0 = 4094.1, 2103.25

# The switch of the shaders: this flat map is wider for its height than any other, because it has 96 rows
# less. CwpWarRoom() in gfx/FX/*.shader asks for the size, which costs no texture read.
ROWS = 3520

LAMP = np.array([1.0, 0.973, 0.925], np.float32)  # #FFF8EC
PARTS = {}


def part(f):
    PARTS[f.__name__] = f
    return f


def clip(a, lo=0.0, hi=1.0):
    return np.clip(a, lo, hi)


def smooth(a, b, x):
    t = clip((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def light(v):
    """Grey to lamp light: dark values stay neutral, bright ones get the warmth of the lamps."""
    v = np.asarray(v, np.float32)[..., None]
    return v * (1 + (LAMP - 1) * smooth(0.55, 0.9, v))


# --- the game's picture format: BC1 (DXT1) with dither, written by numpy -------------------------
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32)
BAYER = ((BAYER + 0.5) / 16 - 0.5).ravel()


def blocks(t):
    """(h, w, 3) to (n, 16, 3). Mips smaller than a block repeat their edge."""
    h, w = t.shape[:2]
    if h % 4 or w % 4:
        t = np.pad(t, ((0, -h % 4), (0, -w % 4), (0, 0)), "edge")
        h, w = t.shape[:2]
    return t.reshape(h // 4, 4, w // 4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 3)


GREY, BAIZE = np.array([1, 63 / 31, 1], np.float32), np.array([1, 5, 5 / 3], np.float32)


def bc1(t, hue=GREY):
    """Two end colours and four steps for 4 x 4 pixels. The end colours are the corners of the
    colours in the block; between them the pixels are dithered, so dark slopes don't band. The
    channels have only 32, 64 and 32 steps: colours that lie on the line from black through hue
    (in these steps) keep to it, or dark greys would turn green and pink by turns."""
    out = []
    for start in range(0, t.shape[0], 256):
        b = blocks(clip(t[start:start + 256]).astype(np.float32))
        lo, hi = b.min(1), b.max(1)
        # the diagonal of the colour box that the pixels follow (green leads)
        c = b - b.mean(1, keepdims=True)
        for ch in (0, 2):
            flip = (c[..., ch] * c[..., 1]).sum(1) < 0
            lo[flip, ch], hi[flip, ch] = hi[flip, ch], lo[flip, ch]
        size = np.array([31, 63, 31], np.float32)
        l5, h5 = np.rint(lo * size), np.rint(hi * size)
        k = b[..., 1:2] * size[1] / hue[1]
        pure = (np.abs(b - k * hue / size) < 0.012).all((1, 2))
        l5[pure] = np.minimum(np.rint(np.floor(k[pure].min(1)) * hue), size)
        h5[pure] = np.minimum(np.rint(np.ceil(k[pure].max(1)) * hue), size)
        p = lambda q: (q[:, 0].astype(np.uint32) << 11) | (q[:, 1].astype(np.uint32) << 5) | q[:, 2].astype(np.uint32)
        a, z = p(h5), p(l5)
        swap = a < z
        a[swap], z[swap] = z[swap], a[swap]
        h5[swap], l5[swap] = l5[swap], h5[swap]
        e0, e1 = h5 / size, l5 / size
        axis = e0 - e1
        length = np.maximum((axis * axis).sum(1), 1e-9)
        f = ((b - e1[:, None]) * axis[:, None]).sum(2) / length[:, None] * 3
        # Dither only between close steps: next to a white line it would sparkle.
        f += BAYER * (np.sqrt(length) < 0.3)[:, None]
        step = clip(np.rint(f), 0, 3).astype(np.uint32)
        code = np.array([1, 3, 2, 0], np.uint32)[step]
        code[a == z] = 0
        bits = (code << (2 * np.arange(16, dtype=np.uint32))).sum(1, dtype=np.uint32)
        out.append(np.stack([a | (z << 16), bits], 1).astype("<u4").tobytes())
    return b"".join(out)


def save(path, faces, four=b"DXT1", raw=None, hue=GREY):
    """faces: list of mip chains, one for a picture, six for a cube."""
    chain = faces[0]
    h, w = chain[0].shape[:2]
    mips, size = len(chain), max(1, w // 4) * max(1, h // 4) * (8 if four == b"DXT1" else 16)
    head = b"DDS " + struct.pack("<7I", 124, 0xA1007, h, w, size, 0, mips) + b"\0" * 44
    head += struct.pack("<2I4s5I", 32, 4, four, 0, 0, 0, 0, 0)
    head += struct.pack("<5I", 0x401008 if mips > 1 else 0x1000, 0xFE00 if len(faces) == 6 else 0, 0, 0, 0)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        f.write(head)
        for chain in faces:
            for level in chain:
                f.write(raw(level) if raw else bc1(level, hue))
    print("%-60s %5d x %-5d %6.2f MB" % (path.relative_to(ROOT), w, h, path.stat().st_size / 1e6))


def half(t):
    h, w = t.shape[0] // 2 * 2, t.shape[1] // 2 * 2  # an odd last row or column is dropped
    if h:
        t = (t[0:h:2] + t[1:h:2]) / 2
    if w:
        t = (t[:, 0:w:2] + t[:, 1:w:2]) / 2
    return t


def chain(t, last=1):
    """Mip chain, averaged as light (squares are close enough to the screen's curve)."""
    levels, lin = [t], t * t
    while max(lin.shape[:2]) > last:
        lin = half(lin)
        levels.append(np.sqrt(lin))
    return levels


# --- the flat map --------------------------------------------------------------------------------
def coast(cache):
    """Distance to the sea coast in pixels, positive at sea, and a soft mask of the lakes."""
    if cache and (cache / "coast.npy").exists():
        return np.load(cache / "coast.npy").astype(np.float32), np.load(cache / "lake.npy").astype(np.float32)
    rgb = np.asarray(Image.open(ROOT / "map_data/provinces.png").convert("RGB"), np.uint32)
    code = rgb[..., 0] << 16 | rgb[..., 1] << 8 | rgb[..., 2]
    text = (ROOT / "map_data/default.map").read_text("utf-8-sig")
    kind = np.full(1 << 24, LAND, np.uint8)
    for key, value in (("sea_starts", SEA), ("lakes", LAKE)):
        found = re.search(key + r"\s*=\s*{([^}]*)}", text)[1]
        kind[[int(x, 16) for x in re.findall(r"x([0-9A-Fa-f]{6})", found)]] = value
    kind = kind[code]
    pad, dist = 128, np.empty((H, W), np.float32)
    for y in range(0, H, 452):
        a, b = max(0, y - pad), min(H, y + 452 + pad)
        sea = np.pad(kind[a:b] == SEA, ((0, 0), (pad, pad)), "wrap")  # the world is round
        d = ndimage.distance_transform_edt(sea).astype(np.float32)
        d -= ndimage.distance_transform_edt(~sea).astype(np.float32)
        # The blur rounds the stairs that the pixels of the province map leave in the coast.
        d = ndimage.gaussian_filter(clip(d - 0.5 * np.sign(d), -pad, pad), 1.5)
        dist[y:y + 452] = d[y - a:y - a + 452, pad:-pad]
    lake = ndimage.gaussian_filter((kind == LAKE).astype(np.float32), 1.2)
    # Half precision with or without the cache, so that every run paints the same picture.
    dist, lake = dist.astype(np.float16), lake.astype(np.float16)
    if cache:
        cache.mkdir(parents=True, exist_ok=True)
        np.save(cache / "coast.npy", dist)
        np.save(cache / "lake.npy", lake)
    return dist.astype(np.float32), lake.astype(np.float32)


def graticule(s, shape):
    """Lines every 15 degrees for texels of s pixels."""
    x, y = (np.arange(shape[1]) + 0.5) * s, (np.arange(shape[0]) + 0.5) * s * H / ROWS
    lon = X0 + K * np.radians(np.arange(-180, 181, 15))
    lat = Y0 - K * np.arcsinh(np.tan(0.8 * np.radians(np.arange(-75, 76, 15)))) / 0.8
    near = lambda at, lines: np.abs(at[:, None] - lines).min(1)
    line = lambda d: clip((max(0.5, 0.25 * s) + 0.5 * s - d) / s)
    return np.maximum(line(near(x, lon))[None, :], line(near(y, lat))[:, None]).astype(np.float32)


def over(v, line, white):
    """Lays a line over a picture, mixed as light and not as stored value."""
    return np.sqrt(v * v + (white * white - v * v) * line)


def board(d, lake, s):
    """The picture for texels of s pixels. Each mip level draws its own lines: a shrunken line
    fades to grey, and the coast has to stay white when the whole world is in view."""
    away = np.abs(d)
    near, far = np.exp(-away / 7.0), np.exp(-away / 38.0)
    sea = 0.031 + 0.11 * near + 0.05 * far + 0.07 * graticule(s, d.shape) * smooth(4, 24, d)
    # On land the glow keeps a few pixels away from the line, so that the line stands free.
    land = 0.12 + (0.12 * np.exp(-away / 11.0) + 0.06 * far) * smooth(1, 6, -d)
    land += (0.031 - land) * smooth(0.35, 0.65, lake)
    land = over(land, 16 * (lake * (1 - lake)) ** 2, 0.42)
    # The line lies on the water, where no country colours it.
    half_width = max(0.62, 0.40 * s)
    line = clip((half_width + 0.5 * s - np.abs(d - half_width - 0.65)) / s)
    return over(np.where(d > 0, sea, land), line, 0.95)


@part
def flatmap(opt):
    at = (np.arange(ROWS) + 0.5) * H / ROWS - 0.5
    row, part_ = at.astype(int), (at % 1).astype(np.float32)[:, None]
    d, lake = (t[row] * (1 - part_) + t[row + 1] * part_ for t in coast(opt.cache))
    levels, s = [], 1
    while True:
        levels.append(light(board(d, lake, s)))
        if max(d.shape) == 1:
            break
        d, lake, s = half(d), half(lake), s * 2
    save(MAPS / "cwp_board.dds", [levels])


# --- lamps, strips and the table -----------------------------------------------------------------
def grid(w, h):
    return np.meshgrid(np.arange(w, dtype=np.float32) + 0.5, np.arange(h, dtype=np.float32) + 0.5)


def lamp(v, d, r, on=0.95):
    """A round lamp with a small halo; d: distance to its middle, r: radius."""
    v = np.maximum(v, on * 0.25 * np.exp(-np.maximum(d - r, 0) / (0.6 * r)) * (on > 0.5))
    return over(v, clip(r + 0.5 - d), on)


def strip(top):
    """Frame of the board above or below the map: a row of lamps, one for every 5 degrees. Those on
    the lines of the graticule are lit and numbered."""
    w, h = W, 128
    x, y = grid(w, h)
    e = h - y if top else y  # distance from the map
    v = 0.031 + 0.022 * smooth(14, 22, e) - 0.03 * smooth(112, 128, e)
    v = over(v, clip(1.3 - np.abs(e - 5)), 0.62)
    v = over(v, clip(1.1 - np.abs(e - 108)), 0.30)
    lon = np.arange(-180, 181, 5)
    at = X0 + K * np.radians(lon)
    n = np.abs(x[0][:, None] - at).argmin(1)
    dx, big = (x[0] - at[n])[None, :], (lon[n] % 15 == 0)[None, :]
    v = over(v, clip(1.1 - np.abs(dx)) * (e > 5) * (e < np.where(big, 18, 12)), 0.45)
    d = np.hypot(dx, e - 36)
    v = np.where(big, lamp(v, d, 5.0), lamp(v, d, 3.4, 0.20))
    words = Image.new("L", (w, h))
    pen, font = ImageDraw.Draw(words), ImageFont.truetype(str(FONT), 34)
    for a, m in zip(lon, at):
        if a % 15 == 0:
            pen.text((m, h - 74 if top else 74), "%d\u00b0" % abs(a), 255, font, anchor="mm")
    v = over(v, np.asarray(words, np.float32) / 255, 0.40)
    save(MODELS / ("cwp_board_strip_%s.dds" % ("top" if top else "bottom")), [chain(light(v))])


@part
def strips(opt):
    strip(True)
    strip(False)


@part
def table(opt):
    """Black lacquer. The picture runs along the edge of the map three times; its upper eighth is
    the moulding, the rest the flat top, on which the ring of lamps is mirrored. The mesh is drawn
    without any light of its own, so the mirror image has to be painted."""
    w, h = 2048, 1024
    x, y = grid(w, h)
    v = 0.035 + 0.03 * smooth(0, 43, y) * (y < 43) + 0.05 * (1 - smooth(43, 62, y)) * (y >= 43)
    for at, white in ((43, 0.55), (87, 0.26), (119, 0.40)):
        v = v * (1 - 0.8 * clip(2.0 - np.abs(y - at + 2)))  # shadow above the lit edge
        v = over(v, clip(1.2 - np.abs(y - at)), white)
    # one pixel is 1.33 units wide and 3.4 high; the far side of the ring is dimmer
    dx = (np.abs((x % 256) - 128)) * 1.33
    for at, white, size in ((232, 0.58, 44), (610, 0.28, 32)):
        dy = (y - at) * 3.4
        spot = smooth(1.15 * size, 0.45 * size, np.hypot(dx, dy))
        streak = np.exp(-(dx / (1.3 * size)) ** 2) * np.exp(-np.abs(dy) / (5.5 * size)) * (y > 124)
        sheen = np.exp(-(dy / (7 * size)) ** 2) * (y > 124)
        v = np.maximum(v, 0.035 + white * (0.16 * streak + 0.05 * sheen))
        v = over(v, spot, white)
    save(MODELS / "cwp_board_table.dds", [chain(light(v))])


@part
def room(opt):
    """What polished things mirror: a black room with the ring of lamps above."""
    n = 256
    a, b = (t / n * 2 - 1 for t in grid(n, n))
    one = np.ones_like(a)
    faces = []
    for x, y, z in ((one, -b, -a), (-one, -b, a), (a, one, b), (a, -one, -b), (a, -b, one), (-a, -b, -one)):
        size = np.sqrt(x * x + y * y + z * z)
        high = np.degrees(np.arccos(clip(y / size, -1, 1)))  # angle from straight up
        round_ = np.degrees(np.arctan2(z, x)) % 10 - 5
        d = np.hypot(high - 32, round_ * np.sin(np.radians(32)))
        v = 0.03 + 0.05 * np.exp(-(((high - 32) / 14) ** 2))
        faces.append(chain(light(lamp(v, d, 1.5, 0.95))))
    save(MAPS / "cwp_board_room.dds", faces)


@part
def small(opt):
    """The overlay for folds and drawings on the paper is empty. Trees get darker with the ground.
    Terrain that nobody can cross is hatched in grey, because white haze would glare at night."""
    save(MAPS / "cwp_board_overlay.dds", [[np.zeros((32, 64, 3), np.float32)]], b"DXT5", lambda t: bytes(t.shape[0] * t.shape[1]))
    save(MODELS / "cwp_board_empty.dds", [[np.zeros((4, 4, 3), np.float32)]], b"DXT5", lambda t: bytes(16))
    save(MAPS / "cwp_board_trees.dds", [chain(np.ones((32, 64, 3), np.float32) * (0.26, 0.28, 0.25), 4)])
    x, y = grid(256, 256)
    hatch = clip(3.5 - np.abs((x + y) % 64 - 32))
    save(MAPS / "cwp_board_impassable.dds", [chain(light(over(np.full_like(x, 0.10), hatch, 0.30)))])


# --- things on the table -------------------------------------------------------------------------
def shapes(path):
    """Points, texture coordinates, normals and triangles of each part of a .mesh file."""
    data, at, found, props = path.read_bytes(), 4, [], {}
    while at < len(data):
        if data[at:at + 1] == b"[":
            at = data.index(b"\0", at) + 1
            props = {}
            found.append(props)
            continue
        end = at + 2 + data[at + 1]
        name, kind = data[at + 2:end].decode(), data[end:end + 1]
        count, at = struct.unpack_from("<I", data, end + 1)[0], end + 5
        if kind == b"s":
            for _ in range(count):
                at += 4 + struct.unpack_from("<I", data, at)[0]
        else:
            props[name] = np.frombuffer(data, "<i4" if kind == b"i" else "<f4", count, at)
            at += 4 * count
    return [(m["p"].reshape(-1, 3), m["u0"].reshape(-1, 2), m["n"].reshape(-1, 3), m["tri"].reshape(-1, 3))
            for m in found if "tri" in m and "u0" in m]


def unfold(parts, size):
    """Position and normal of the surface at each pixel of its texture; pixels beside it copy the
    nearest one, so that no seam shows."""
    out, seen = np.zeros((size, size, 6), np.float32), np.zeros((size, size), bool)
    for p, uv, n, tri in parts:
        have = np.concatenate([p, n], 1)
        for t in tri:
            (ax, ay), (bx, by), (cx, cy) = uv[t] * size - 0.5
            area = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(area) < 1e-6:
                continue
            x0, x1 = int(max(0, min(ax, bx, cx) - 1)), int(min(size - 1, max(ax, bx, cx) + 2))
            y0, y1 = int(max(0, min(ay, by, cy) - 1)), int(min(size - 1, max(ay, by, cy) + 2))
            x, y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            k1 = ((x - ax) * (cy - ay) - (cx - ax) * (y - ay)) / area
            k2 = ((bx - ax) * (y - ay) - (x - ax) * (by - ay)) / area
            on = (k1 >= -1e-3) & (k2 >= -1e-3) & (k1 + k2 <= 1.001)
            v = (1 - k1 - k2)[..., None] * have[t[0]] + k1[..., None] * have[t[1]] + k2[..., None] * have[t[2]]
            out[y0:y1 + 1, x0:x1 + 1][on] = v[on]
            seen[y0:y1 + 1, x0:x1 + 1] |= on
    near = ndimage.distance_transform_edt(~seen, return_distances=False, return_indices=True)
    out = out[near[0], near[1]]
    n = out[..., 3:]
    return out[..., :3], n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)


def steel(n, ground=0.05, shine=0.45):
    """Black metal under the ring of lamps: faces that lean by about 28 degrees mirror the ring."""
    up = n[..., 1]
    ring = np.exp(-(((up - 0.88) / 0.05) ** 2)) + 0.25 * np.exp(-(((up - 0.88) / 0.10) ** 2))
    return ground + 0.06 * clip(up) + shine * ring * (up > 0)


@part
def tools(opt):
    """Compass and divider share a sheet, as in vanilla."""
    if not opt.vanilla:
        return print("tools: needs --vanilla")
    models, size = opt.vanilla / "gfx/models/papermap", 1024
    compass, divider = shapes(models / "papermap_object_compass.mesh"), shapes(models / "papermap_object_divider.mesh")
    p, n = unfold([compass[0], divider[0]], size)
    v = steel(n)
    # the dial: black, with a scale of 36 marks and a letter for north
    x, y = grid(size, size)
    dx, dy = x - 0.6656 * size, y - 0.4822 * size
    r, a = np.hypot(dx, dy) / (0.1489 * size), np.degrees(np.arctan2(dy, dx))
    face = clip((1.0 - r) * 60)
    v = v * (1 - face) + face * 0.055
    for turn, start, wide, white in ((10, 0.86, 1.2, 0.45), (30, 0.78, 1.8, 0.66)):
        off = np.abs((a + turn / 2) % turn - turn / 2) * np.pi / 180 * r * 0.1489 * size
        v = over(v, clip(wide - off + 0.5) * (r > start) * (r < 0.94), white)
    word = Image.new("L", (size, size))
    ImageDraw.Draw(word).text((0.6656 * size, (0.4822 - 0.088) * size), "N", 255, ImageFont.truetype(str(FONT), 46), anchor="mm")
    v = over(v, np.asarray(word, np.float32) / 255, 0.66)
    lid = np.hypot(x - 0.192 * size, y - 0.808 * size) / size
    v = over(v, clip(1.4 - np.minimum(np.abs(lid - 0.158), np.abs(lid - 0.150)) * size), 0.34)
    # the needles lie left of the glass: steel, bright enough to read
    v = np.where((x > 0.375 * size) & (x < 0.62 * size) & (y > 0.67 * size) & (y < 0.85 * size), 0.42 + 0.2 * clip(n[..., 1]), v)
    save(MODELS / "cwp_board_tools.dds", [chain(light(v))])
    # the glass: clear, with a piece of the ring of lamps as a thin arc
    x, y = grid(256, 256)
    x, y = x - 0.833 * 256, y - 0.838 * 256
    arc = clip(1.5 - np.abs(np.hypot(x, y - 4) - 30)) * smooth(-9, -22, y)
    dds.write(MODELS / "cwp_board_glass.dds", np.dstack([light(np.ones_like(x)), 0.004 + 0.45 * arc]), mips=False)


def envelope(p, n):
    """Plain paper, a stamp, and the seal that belongs to the mesh in black."""
    size = p.shape[0]
    x, y = (t / size for t in grid(size, size))
    v = 0.40 * (0.62 + 0.38 * smooth(0.55, 1.0, n[..., 1])) * (1 - 0.25 * clip(np.hypot(x - 0.5, (y - 0.75) * 1.7) - 0.15))
    for side in (-1, 1):  # the flap
        fold = np.abs((y - 0.51) - (0.5 + side * (x - 0.5)) * 0.42)
        on = (y < 0.74) & (side * (x - 0.5) < 0)
        v = v * (1 - 0.30 * clip(1.6 - fold * size * 0.9) * on)
    stamp = Image.new("L", (360, 110))
    pen = ImageDraw.Draw(stamp)
    pen.rectangle((6, 6, 353, 103), outline=255, width=6)
    pen.text((180, 57), "TOP SECRET", 255, ImageFont.truetype(str(FONT), 84), anchor="mm")
    ink = Image.new("L", (size, size))
    # The envelope lies with its lower edge away from the player: the stamp stands on its head here.
    stamp = stamp.resize((250 * size // 1024, 76 * size // 1024), Image.LANCZOS).rotate(187, Image.BICUBIC, expand=True)
    ink.paste(stamp, (int(0.64 * size), int(0.86 * size)))
    v = v * (1 - 0.72 * np.asarray(ink, np.float32) / 255)
    seal = clip((0.088 - np.hypot(x - 0.501, y - 0.744)) * size)
    ring = clip(1.4 - np.abs(np.hypot(x - 0.501, y - 0.744) - 0.058) * size)
    v = v * (1 - seal) + seal * over(steel(n, 0.03), ring, 0.30)
    return light(v)


@part
def things(opt):
    """A black steel case and an envelope with a black pen take the place of cigar box and letter."""
    if not opt.vanilla:
        return print("things: needs --vanilla")
    models = opt.vanilla / "gfx/models/papermap"
    _, n = unfold(shapes(models / "papermap_cigarbox_01.mesh")[:1], 512)
    x, y = grid(512, 512)
    lid = clip(1.3 - np.abs(np.maximum(np.abs(x - 382) - 52, np.abs(y - 340) - 142)))
    save(MODELS / "cwp_board_case.dds", [chain(light(over(steel(n, 0.04, 0.30), lid, 0.30)))])
    letter = shapes(models / "papermap_letter.mesh")
    p, n = unfold(letter[:1], 512)
    save(MODELS / "cwp_board_envelope.dds", [chain(envelope(p, n))])
    p, n = unfold(letter[3:4], 256)
    save(MODELS / "cwp_board_pen.dds", [chain(light(steel(n)))])


@part
def cloth(opt):
    """Green baize instead of the damask."""
    if not opt.vanilla:
        return print("cloth: needs --vanilla")
    p, n = unfold(shapes(opt.vanilla / "gfx/models/papermap/papermap_cloth_01.mesh")[:1], 1024)
    noise = np.random.default_rng(4).normal(0, 1, (1024, 1024)).astype(np.float32)
    felt = 0.6 * noise + 2.0 * ndimage.gaussian_filter(noise, 1.2) + 3.0 * ndimage.gaussian_filter(noise, 5)
    v = (0.42 + 0.62 * smooth(0.45, 1.0, n[..., 1])) * (0.62 + 0.38 * smooth(-0.3, 2.6, p[..., 1])) * (1 + 0.012 * felt)
    green = 3 * BAIZE / (31, 63, 31)  # #193D29
    save(MODELS / "cwp_board_cloth.dds", [chain(clip(v)[..., None] * green.astype(np.float32))], hue=BAIZE)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="+", choices=list(PARTS), help="paint only these")
    ap.add_argument("--cache", type=Path, help="folder that keeps the distances to the coast between runs")
    ap.add_argument("--vanilla", type=Path, help="game folder with gfx/models/papermap/*.mesh")
    opt = ap.parse_args()
    for name in opt.only or PARTS:
        PARTS[name](opt)


if __name__ == "__main__":
    main()
