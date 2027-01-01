"""Colours of the officers' tunics: one accessory variation and one palette for each cloth, and the pattern of the trimmings.
Step 7:  python3 run.py officer_west dyes MOD_ROOT

The masks say what is what: red = the uniform's cloth, green = tie, blue = shirt, alpha = trimmings. One pattern fills a slot
with four colours; for the trimmings it repeats once in 54 cm and consists of four stripes, each of one colour: collar tab, one that
is free, cuff braid, metal. gamemesh.py lays each trimming into its stripe. Where a uniform has no braid that takes the cloth's colour
and disappears: its stripe then carries the cloth's own nap, in step with the cloth beside it.
Columns of a palette row: 0-3 cloth, 4-7 tie, 8-11 shirt, 12 tab, 14 braid, 15 metal.
"""
import struct
import sys
from pathlib import Path

import numpy as np

from base import common

# weaves, how light bake.py paints each stuff, colour helpers; without its search path, which from here would put the common folder first
common(globals(), lines=[("sys.path.insert(0, str(Path(__file__).parent.parent))\n", "")])
from cloths import BLACK, BLUE, BRASS, DRAB, DRILL, GREEN, KHAKI, LACE, NAVY, SCARLET, SILVER, STONE, TIE_BLACK, WHITE      # noqa: E402  (after it: the common file has a WHITE and a BLUE of its own)
SHARED = FOLDER                                                      # noqa: F821  (the common step writes the weaves there)
FOLDER = "gfx/models/portraits/cwp_clothes/officer_cloths"
FILE = "gfx/portraits/accessory_variations/cwp_clothes_officer_west.txt"
TAN, SHIRT_DRILL, SHIRT_LIGHT, LINEN_WHITE, POWDER = (0.560, 0.495, 0.380), (0.500, 0.425, 0.305), (0.580, 0.515, 0.395), (0.93, 0.93, 0.915), (0.60, 0.69, 0.79)
# cloth: its colour as it shall look, tie, shirt, tab, braid (None = the cloth's), metal, and what the braid is woven of ("" = there is none)
CLOTHS = dict(army_green=(GREEN, TIE_BLACK, TAN, None, BLACK, BRASS, "mohair"),
              olive_drab=(DRAB, (0.405, 0.340, 0.228), SHIRT_DRILL, None, (0.170, 0.148, 0.098), BRASS, "mohair"),
              khaki=(KHAKI, (0.375, 0.300, 0.202), SHIRT_DRILL, SCARLET, None, BRASS, ""),
              tropical=(DRILL, (0.430, 0.362, 0.260), SHIRT_LIGHT, SCARLET, None, BRASS, ""),
              stone=(STONE, TIE_BLACK, LINEN_WHITE, None, None, BRASS, ""),
              air_force=(BLUE, (0.090, 0.098, 0.126), POWDER, None, (0.082, 0.092, 0.125), SILVER, "mohair"),
              navy=(NAVY, TIE_BLACK, LINEN_WHITE, None, LACE, BRASS, "lace"),
              white=(WHITE, TIE_BLACK, LINEN_WHITE, None, None, BRASS, ""))
STRIPES = "tab", "free", "braid", "metal"


def small(a):
    """One repeat of the cloth's pattern at the size and in the place it has under one stripe."""
    a = np.roll(a, (N // 2, N // 2), (0, 1))                         # the game counts a pattern's repeats from the middle
    return np.tile(a.reshape(N // 4, 4, N // 4, 4, -1).mean((1, 3)), (1, 4, 1))


def slopes(h, size):
    """A height field (cm, on a tile of `size` cm) as the x and y of its normals."""
    d = 2 * size / N
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / d, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / d
    k = 1 / np.sqrt(1 + gx ** 2 + gy ** 2)
    return np.stack([-gx * k, -gy * k], -1)


def save_normal(path, xy):
    dds.save(str(path), np.stack([xy[..., 0], xy[..., 0], np.ones((N, N)), -xy[..., 1]], -1) * 127.5 + 127.5, "DXT5")      # noqa: F821


def braids(kind):
    """The weave of a braid: height (cm) on the whole tile of 54 cm, shading. Mohair lies in zigzags, gilt wire in fine ribs across."""
    y, x = np.meshgrid(*[np.arange(N) / N] * 2, indexing="ij")
    if kind == "mohair":
        w = 0.5 + 0.5 * np.cos(2 * np.pi * (96 * x + 0.9 * np.abs((y * 57) % 1 - 0.5)))
        return 0.016 * w, 0.84 + 0.16 * w
    w = 0.5 + 0.5 * np.cos(2 * np.pi * 120 * x)
    return 0.012 * w, 0.85 + 0.15 * w


def trimmings(out):
    """Colour mask, and normals and properties for each kind of braid."""
    h, size, props = worsted()                                       # noqa: F821
    slope, nap = small(slopes(h, size)), small(props)
    stripe = [slice(i * N // 4, (i + 1) * N // 4) for i in range(4)]
    mask = np.zeros((N, N, 4))
    for i, m in enumerate(stripe):
        mask[m, :, i] = 1
    dds.save(str(out / "cwp_officer_trim_masks.dds"), mask * 255, "DXT5")      # noqa: F821
    for kind in KINDS:
        xy, p = np.zeros((N, N, 2)), np.zeros((N, N, 4))
        for i, m in enumerate(stripe[:3]):
            xy[m], p[m] = slope, nap
        p[stripe[3]] = 1.0, 0.55, 1.0, 0.36                          # pressed metal, smooth
        if kind:
            m = stripe[2]
            high, shade = braids(kind)
            xy[m] = slopes(high, 54.0)[m]
            p[m] = (0.0, 0.03, 0.0, 0.72) if kind == "mohair" else (0.0, 0.50, 0.95, 0.47)
            p[m, :, 0] = shade[m]
        end = kind and "_" + kind
        save_normal(out / f"cwp_officer_trim{end}_normal.dds", xy)
        dds.save(str(out / f"cwp_officer_trim{end}_properties.dds"), p * 255, "DXT5")      # noqa: F821


KINDS = sorted({c[-1] for c in CLOTHS.values()})


def tie(out):
    """The uniform's tie: matt wool in a plain weave of thick yarns. The suits' silk shines, and in black it looked like leather."""
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(12)
    f = lambda *s: (lambda a: a / a.std())(gaussian_filter(rng.standard_normal((N, N)), s, mode="wrap"))
    y, x = np.meshgrid(*[np.arange(N) / N] * 2, indexing="ij")
    k = 28                                                           # on 5.4 cm: a yarn is 1 mm thick
    up = np.cos(2 * np.pi * k * (x + y) / 1.0)                       # a twill: its ribs run aslant, each made of short floats
    float_ = np.cos(2 * np.pi * 2 * k * (x - y)) * (0.5 + 0.5 * up)
    w = 0.5 + 0.5 * np.clip(0.8 * up + 0.35 * float_, -1, 1)
    save_normal(out / "cwp_officer_tie_normal.dds", slopes(0.013 * w + 0.003 * f(1.5, 1.5) + 0.004 * f(5, 5), 5.4))
    dds.save(str(out / "cwp_officer_tie_properties.dds"), np.stack([np.clip(0.74 + 0.24 * w + 0.03 * f(2, 2), 0, 1), np.full((N, N), 0.03), np.zeros((N, N)), 0.80 + 0.02 * f(2, 2)], -1) * 255, "DXT5")      # noqa: F821


TIE = 0.86                                                           # the mean shading of that weave


def palette(path, name):
    cloth, tie, shirt, tab, braid, metal, kind = CLOTHS[name]
    rows = []
    for i in range(6):
        k = 1 + 0.07 * np.sin(2.4 * i + len(name))                   # no two bolts are dyed quite alike
        wool = gam(lin(cloth) * k / (lin(WOOL) * NAP))
        plain = lambda c: gam(lin(c) / (lin(WOOL) * NAP))
        c = np.ones((16, 3))
        c[0:4] = wool
        c[4:8] = gam(lin(tie) * k / (lin(SILK) * TIE))
        c[8:12] = gam(lin(shirt) / lin(LINEN))
        c[12] = wool if tab is None else plain(tab)
        c[13], c[14] = wool, wool if braid is None else gam(lin(braid) / lin(WOOL))
        c[15] = metal
        rows.append(c)
    save_palette(path, rows)


def save_palette(path, rows):
    """16 colours wide, one row for each bolt of cloth, plain 32-bit like the game's."""
    a = (np.clip(rows, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w = a.shape[:2]
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0x100F, h, w, w * 4, 1, 1) + struct.pack("<8I", 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    head += struct.pack("<5I", 0x1000, 0, 0, 0, 0)
    path.write_bytes(head + np.concatenate([a[..., ::-1], np.full((h, w, 1), 255, np.uint8)], -1).tobytes())


def text():
    t = "# Cloth, tie, shirt and trimmings of the western officers' tunic. Written by tools/3d/clothes/officer_west/dyes.py.\n"
    t += "# r = cloth, g = tie, b = shirt, a = trimmings (collar tab, cuff braid, metal).\n"
    tex = {"cwp_officer_wool": ("silk_rib", "wool_worsted", "wool_worsted"), "cwp_officer_shirt": ("silk_rib", "cotton_poplin", "cotton_poplin")}
    block = lambda n, a, b, c: f'\npattern_textures = {{\n\tname = "{n}"\n\tcolormask = "{a}_masks.dds"\n\tnormal = "{b}_normal.dds"\n\tproperties = "{c}_properties.dds"\n}}\n'
    for n, files in tex.items():
        t += block(n, *(f"{SHARED}/cwp_{f}" for f in files))
    t += block("cwp_officer_tie", f"{SHARED}/cwp_silk_rib", *[f"{FOLDER}/cwp_officer_tie"] * 2)
    for kind in KINDS:
        end = kind and "_" + kind
        t += block("cwp_officer_trim" + end, f"{FOLDER}/cwp_officer_trim", *[f"{FOLDER}/cwp_officer_trim{end}"] * 2)
    for name, scale in (("cwp_officer_wool_layout", 0.25), ("cwp_officer_fine_layout", 0.1), ("cwp_officer_trim_layout", 1.0)):
        t += f'\npattern_layout = {{\n\tname = "{name}"\n\tscale = {{ min = {scale} max = {scale} }}\n\trotation = {{ min = 0 max = 0 }}\n\toffset = {{ x = {{ min = 0 max = 0 }} y = {{ min = 0 max = 0 }} }}\n}}\n'
    for name, c in CLOTHS.items():
        t += f'\nvariation = {{\n\tname = "cwp_officer_west_{name}"\n\n\tpattern = {{\n\t\tweight = 1\n\n\t\tr = {{ textures = "cwp_officer_wool" layout = "cwp_officer_wool_layout" }}\n'
        t += f'\t\tg = {{ textures = "cwp_officer_tie" layout = "cwp_officer_fine_layout" }}\n\t\tb = {{ textures = "cwp_officer_shirt" layout = "cwp_officer_fine_layout" }}\n'
        t += f'\t\ta = {{ textures = "cwp_officer_trim{c[-1] and "_" + c[-1]}" layout = "cwp_officer_trim_layout" }}\n\t}}\n'
        t += f'\n\tcolor_palette = {{ weight = 1 texture = "{FOLDER}/cwp_officer_west_{name}_palette.dds" }}\n}}\n'
    return t


if __name__ == "__main__":
    root = Path(sys.argv[1])
    out = root / FOLDER
    out.mkdir(parents=True, exist_ok=True)
    trimmings(out)
    tie(out)
    for name in CLOTHS:
        palette(out / ("cwp_officer_west_%s_palette.dds" % name), name)
    (root / FILE).parent.mkdir(parents=True, exist_ok=True)
    (root / FILE).write_text(text(), encoding="utf-8-sig", newline="\n")
