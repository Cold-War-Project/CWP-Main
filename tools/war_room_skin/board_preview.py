#!/usr/bin/env python3
"""Shows the zoomed-out map without the game: a software copy of the flat map pass of
gfx/FX/pdxterrain.shader with the countries of the start date.

    python3 board_preview.py OUT.png [--view world|europe | --at x,y,w,h] [--vanilla GAMEFOLDER]

Without --vanilla it shows the war room board, with it the game's own paper map and formula, so
that the copy can be held against a screenshot. What the engine draws on top (borders between
countries, names) is only sketched. Coordinates are pixels of the flat map (8192 x 3616).
"""
import argparse
import io
import re
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

from paint import clip, smooth

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[2]
BOARD = ROOT / "gfx/map/textures/cwp_board.dds"
FONT = ROOT / "fonts/cwe/BebasNeue.ttf"
W, H = 8192, 3616
VIEWS = {"world": (0, -496, 8192, 4608), "europe": (3620, 470, 1920, 1080)}
SEA, LAKE, NOBODY = -1, -2, -3
ROWS = 3520  # of our flat map, see board.py

# gfx/map/gradient_border_settings: "default" on the flat map. The distance field counts 1 for
# about 160 pixels (measured on a screenshot: the dark edge of 0.035 is 5.5 pixels wide).
REACH, INSIDE, OUTSIDE, WIDTH, EDGE, EDGE_SOFT, EDGE_MUL = 160.0, 0.8, 1.0, 0.5, 0.03, 0.005, 0.7

# The curve that turns the light of the scene into the picture on the screen: tonemap_curve in
# gfx/map/environment/environment.txt. HAZE is the light that CwpBoard() lays over everything.
CURVE, WHITE, HAZE = (0.318, 0.145, 0.148, 0.423, 0.025, 0.288), 4.20, 0.0068

# gfx/FX/pdxborder.shader. The game: black, half transparent, 2 pixels of the map wide. The war room:
# light, density, and how many pixels of a picture 1080 pixels high a line spans at least.
LINE = (0.0, 0.5, 0.0)
LINE_WAR_ROOM = (0.75, 0.9, 2.2)

# What common/dynamic_country_map_colors and dynamic_country_names give by script at the start.
COLOURS = {"RUS": (0.35, 0.0208, 0.0175), "FRA": (0.15, 0.39, 0.61), "TUR": (0.92, 0.25, 0.17)}
NAMES = {
    "RUS": "Union of Soviet Socialist Republics", "NEJ": "Saudi Arabia", "HND": "British Raj",
    "WAU": "French West Africa", "EQA": "French Equatorial Africa", "SDN": "Anglo-Egyptian Sudan",
    "CNG": "Belgian Congo", "OVM": "Angola", "MKU": "Mozambique", "SOK": "Nigeria", "DLA": "Cameroon",
    "KKY": "Kenya", "TNZ": "Tanganyika", "LZO": "North Rhodesia", "MTB": "South Rhodesia",
    "TSW": "Bechuanaland", "NAM": "South West Africa", "IDS": "Dutch East Indies", "MYY": "Malaya",
    "VNM": "French Indochina",
}

linear = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)
stored = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)
overlay = lambda a, b: np.where(a < 0.5, 2 * a * b, 1 - 2 * (1 - a) * (1 - b))


def curve(x):
    a, b, c, d, e, f = CURVE
    hable = lambda x: (x * (a * x + c * b) + d * e) / (x * (a * x + b) + d * f) - e / f
    return clip(hable(2 * x) / hable(WHITE))


def hsv(h, s, v):
    k = (np.array([5, 3, 1]) + h * 6) % 6
    return v - v * s * clip(np.minimum(k, 4 - k))


PAPER = linear(hsv(0.11, 0.06, 0.89))  # LAND_COLOR


# --- what the game reads -------------------------------------------------------------------------
def read(path, mip=0):
    """One mip level of a DXT or 32 bit picture, stored values."""
    b = Path(path).read_bytes()
    h, w = struct.unpack_from("<II", b, 12)
    raw = b[84:88] == b"\0\0\0\0"
    size = lambda m: max(1, w >> m) * max(1, h >> m) * 4 if raw else \
        ((max(1, w >> m) + 3) // 4) * ((max(1, h >> m) + 3) // 4) * (8 if b[84:88] == b"DXT1" else 16)
    at = 128 + sum(size(m) for m in range(mip))
    w, h, n = max(1, w >> mip), max(1, h >> mip), size(mip)
    if raw:
        return np.frombuffer(b, np.uint8, n, at).reshape(h, w, 4)[..., 2::-1]
    head = bytearray(b[:128])
    struct.pack_into("<II", head, 12, h, w)
    struct.pack_into("<I", head, 28, 1)
    return np.asarray(Image.open(io.BytesIO(bytes(head) + b[at:at + n])).convert("RGB"))


def text(pattern):
    return "\n".join(re.sub(r"#.*", "", p.read_text("utf-8-sig", "replace")) for p in sorted(ROOT.glob(pattern)))


def countries():
    """Owner of each province at the start and the colour each country has on the map."""
    owner, tags = np.full(1 << 24, NOBODY, np.int16), []
    states = text("common/history/states/*.txt")
    for tag, provinces in re.findall(r"country\s*=\s*c:(\w+)\s+owned_provinces\s*=\s*{([^}]*)}", states):
        if tag not in tags:
            tags.append(tag)
        owner[[int(p, 16) for p in re.findall(r"x([0-9A-Fa-f]{6})", provinces)]] = tags.index(tag)
    default = text("map_data/default.map")
    for key, value in (("sea_starts", SEA), ("lakes", LAKE)):
        found = re.search(key + r"\s*=\s*{([^}]*)}", default)[1]
        owner[[int(p, 16) for p in re.findall(r"x([0-9A-Fa-f]{6})", found)]] = value
    colour = {}
    for tag, rgb in re.findall(r"(?m)^(\w+)\s*=\s*{\s*color\s*=\s*{([^}]*)}", text("common/country_definitions/*.txt")):
        c = np.array(COLOURS.get(tag, rgb.split()[:3]), float)
        c = c / 255 if c.max() > 1 else c
        hi, lo = c.max(), c.min()
        s = (hi - lo) / hi if hi else 0
        if s > 0:  # the game keeps the saturation between .25 and .75
            c = hi - (hi - c) * clip(s, 0.25, 0.75) / s
        colour[tag] = c
    # Subjects are drawn in a shade of their overlord.
    pacts = text("common/history/diplomacy/00_subject_relationships.txt")
    for block in re.split(r"(?m)^\s*c:(?=\w+\s*\??=)", pacts)[1:]:
        lord = block[:3]
        for tag in re.findall(r"country\s*=\s*c:(\w+)\s+type\s*=\s*(?!grant)", block):
            if lord in colour and tag in tags:
                colour[tag] = colour[lord] * (0.94 if tags.index(tag) % 2 else 1.04)
    return owner, tags, np.array([colour.get(t, np.array([0.5, 0.5, 0.5])) for t in tags])


# --- the pass ------------------------------------------------------------------------------------
def paper_map(tex, sea, land, colour, paint, noise):
    """Vanilla: paper times country colour, stripes along the coast."""
    if noise is not None:
        blur = ndimage.gaussian_filter(land.astype(np.float32), 14 / noise["step"])
        stripes = clip(clip(blur * noise["shore"] * 0.6 * 8) * 0.6, 0, 0.5)
        tex = tex * (1 - stripes)[..., None]
    tex = np.where(land[..., None], PAPER, tex)
    return tex * (1 + (colour - 1) * paint[..., None])


def war_room(tex, colour, paint):
    """CwpBoard() in pdxterrain.shader: the picture, a quarter paler, times the plain country colour."""
    away = clip((OUTSIDE - paint) / (OUTSIDE - INSIDE)) * WIDTH
    colour = colour / (1 + (EDGE_MUL - 1) * smooth(EDGE_SOFT, 0, away))[..., None]
    land = 0.96 * (0.75 * tex + 0.25 * PAPER) * colour
    return tex + (land - tex) * clip(paint / INSIDE)[..., None] + HAZE


def borders(who, step, unit, kind):
    """How much of the border ribbons covers each point. Coasts have none, and both countries draw theirs."""
    land, line = who >= 0, np.zeros(who.shape, bool)
    for a, b in ((np.s_[:, 1:], np.s_[:, :-1]), (np.s_[1:], np.s_[:-1])):
        cut = (who[a] != who[b]) & land[a] & land[b]
        line[a] |= cut
        line[b] |= cut
    _, density, least = kind
    away = ndimage.gaussian_filter((ndimage.distance_transform_edt(~line) + 0.5) * step, 1 / step) - 0.5
    if least:
        cover = clip(max(1.0, least * unit / 2) / unit - away / unit)
    else:
        cover = away < max(1.0, step / 2)
    return 1 - (1 - density * cover) ** 2


def picture(at, vanilla, size=(1920, 1080), names=True):
    x, y, w, h = at
    step = max(1, min(4, 2 ** int(np.log2(max(1, w / size[0])))))
    pad = 160
    owner, tags, colours = countries()
    xs = (np.arange(x - pad, x + w + pad, step) + step // 2) % W
    ys = np.arange(y - pad, y + h + pad, step) + step // 2
    inside = (ys >= 0) & (ys < H)
    row = clip(ys, 0, H - 1)
    rgb = np.asarray(Image.open(ROOT / "map_data/provinces.png").convert("RGB"))[row][:, xs].astype(np.uint32)
    who = owner[rgb[..., 0] << 16 | rgb[..., 1] << 8 | rgb[..., 2]]
    path = vanilla / "gfx/models/papermap/flatmap.dds" if vanilla else BOARD
    if vanilla:
        tex = read(path)[row][:, xs]
    else:
        tex = read(path, step.bit_length() - 1)[row * ROWS // (H * step)][:, xs // step]
    tex = linear(tex.astype(np.float32) / 255)

    same = np.ones(who.shape, bool)
    same[:, 1:] &= who[:, 1:] == who[:, :-1]
    same[1:] &= who[1:] == who[:-1]
    line = ~same
    dist = ndimage.distance_transform_edt(same) * step / REACH
    dist = ndimage.gaussian_filter(dist, 1.5 / step)
    edge = smooth(EDGE + EDGE_SOFT, EDGE, dist)
    paint = INSIDE + (OUTSIDE - INSIDE) * clip(1 - (dist - EDGE) / WIDTH)
    paint = np.maximum(paint, edge) * (who >= 0)
    colour = colours[np.maximum(who, 0)].astype(np.float32)  # the game takes these numbers as light
    colour = colour * (1 + (EDGE_MUL - 1) * edge)[..., None]

    noise = None
    if vanilla:  # paper grain; CwpWithoutGrain() takes it off the board
        n = read(vanilla / "gfx/map/textures/flatmap_noise.dds").astype(np.float32) / 255
        u, v = np.meshgrid(xs / W, 1 - ys / H)
        tile = lambda a, b, ch: ndimage.map_coordinates(n[..., ch], [b * 512 % 512, a * 512 % 512], order=1, mode="grid-wrap")
        d = overlay(tile(u * 6, 1 - v * 3, 1), tile(u * 20, 1 - v * 10, 1))
        colour = clip(overlay((1 - d)[..., None], colour))
        noise = {"shore": tile(u * 40, v * 40, 0), "step": step}
    sea, land = who == SEA, (who != SEA) & (who != LAKE)
    out = paper_map(tex, sea, land, colour, paint, noise) if vanilla else war_room(tex, colour, paint)
    kind = LINE if vanilla else LINE_WAR_ROOM
    out += (kind[0] - out) * borders(who, step, h / 1080, kind)[..., None]
    out[~inside], who[~inside] = 0.35 if vanilla else 0.002, NOBODY
    cut = pad // step
    out, who = out[cut:-cut, cut:-cut], who[cut:-cut, cut:-cut]
    im = np.stack([np.asarray(Image.fromarray(out[..., c]).resize(size, Image.BOX if step > 1 or w > size[0] else Image.BICUBIC)) for c in range(3)], -1)
    im = Image.fromarray((clip(stored(curve(im))) * 255 + 0.5).astype(np.uint8))
    return label(im, who, tags, bool(vanilla)) if names else im


def label(im, who, tags, dark):
    """Country names, straight along the longest direction of the largest piece of land."""
    names = dict(re.findall(r"(?m)^\s*(\w+):\d*\s*\"([^\"]*)\"", text("localization/english/replace/map/countries_l_english.yml")))
    k = max(1, who.shape[1] // 960)
    small, scale = who[::k, ::k], im.width / who.shape[1] * k
    for i, tag in enumerate(tags):
        parts, n = ndimage.label(small == i)
        if not n:
            continue
        count = np.bincount(parts.ravel())
        count[0] = 0
        if count.max() < 60:
            continue
        py, px = np.nonzero(parts == count.argmax())
        c = np.array([px.mean(), py.mean()])
        _, axes = np.linalg.eigh(np.cov(np.stack([px, py])))
        ax = axes[:, 1] * (np.sign(axes[0, 1]) or 1)
        along = (np.stack([px, py], 1) - c) @ ax
        across = (np.stack([px, py], 1) - c) @ np.array([-ax[1], ax[0]])
        length = 1.9 * np.sqrt(3) * along.std() * scale * 0.86
        tall = 1.9 * np.sqrt(3) * across.std() * scale * 0.5
        word = NAMES.get(tag, names.get(tag, tag)).upper()
        size = int(min(tall, length / max(1, len(word)) * 2.1, 90))
        if size < 9:
            continue
        font = ImageFont.truetype(str(FONT), size)
        wide = font.getlength(word)
        gap = clip((length - wide) / max(1, len(word) - 1), 0, size * 0.9)
        layer = Image.new("L", (int(wide + gap * len(word)) + 12, size + 12))
        pen = 6.0
        for ch in word:
            ImageDraw.Draw(layer).text((pen, 6), ch, 255, font)
            pen += font.getlength(ch) + gap
        angle = -np.degrees(np.arctan2(ax[1], ax[0]))
        layer = layer.rotate(angle, Image.BICUBIC, expand=True)
        at = (int(c[0] * scale - layer.width / 2), int(c[1] * scale - layer.height / 2))
        if dark:
            im.paste((20, 20, 24), at, layer.point(lambda v: int(v * 0.75)))
        else:
            im.paste((228, 228, 228), at, layer)
    return im


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--view", choices=list(VIEWS), default="world")
    ap.add_argument("--at", help="x,y,w,h in map pixels instead of a named view")
    ap.add_argument("--vanilla", type=Path, help="game folder: show its paper map instead")
    ap.add_argument("--no-names", action="store_true")
    opt = ap.parse_args()
    at = tuple(map(int, opt.at.split(","))) if opt.at else VIEWS[opt.view]
    picture(at, opt.vanilla, names=not opt.no_names).save(opt.out)


if __name__ == "__main__":
    main()
