"""Colours of the officers' tunics: one accessory variation and one palette for each cloth, and the pattern of the trimmings.
Step 7:  python3 run.py officer_west dyes MOD_ROOT

The masks say what is what: red = the uniform's cloth, green = tie, blue = shirt, alpha = trimmings. One pattern fills a slot
with four colours; for the trimmings it repeats once in 54 cm and consists of four stripes, each of one colour: collar tab, the
tab's cord, cuff braid, metal. gamemesh.py lays each trimming into its stripe. Where a uniform has no tabs or no braid they take
the cloth's colour and disappear: the first three stripes carry the cloth's own nap, in step with the cloth beside them.
Columns of a palette row: 0-3 cloth, 4-7 tie, 8-11 shirt, 12 tab, 13 cord, 14 braid, 15 metal.
"""
import struct
import sys
from pathlib import Path

import numpy as np

from base import common

# weaves, how light bake.py paints each stuff, colour helpers; without its search path, which from here would put the common folder first
common(globals(), lines=[("sys.path.insert(0, str(Path(__file__).parent.parent))\n", "")])
from cloths import BLACK, BLUE, BRASS, DRILL, GREEN, KHAKI, LACE, NAVY, SCARLET, SILVER, STONE, WHITE      # noqa: E402  (after it: the common file has a WHITE and a BLUE of its own)
SHARED = FOLDER                                                      # noqa: F821  (the common step writes the weaves there)
FOLDER = "gfx/models/portraits/cwp_clothes/officer_cloths"
FILE = "gfx/portraits/accessory_variations/cwp_clothes_officer_west.txt"
TAN, SHIRT_DRILL, SHIRT_LIGHT, LINEN_WHITE, POWDER = (0.560, 0.495, 0.380), (0.500, 0.425, 0.305), (0.580, 0.515, 0.395), (0.93, 0.93, 0.915), (0.60, 0.69, 0.79)
# cloth: its colour as it shall look, tie, shirt, tab, cord, braid (None = the cloth's), metal, and which of the three trimmings are metal
CLOTHS = dict(army_green=(GREEN, BLACK, TAN, None, None, BLACK, BRASS, ""),
              khaki=(KHAKI, (0.375, 0.300, 0.202), SHIRT_DRILL, SCARLET, LACE, None, BRASS, "cord"),
              tropical=(DRILL, (0.430, 0.362, 0.260), SHIRT_LIGHT, SCARLET, LACE, None, BRASS, "cord"),
              stone=(STONE, BLACK, LINEN_WHITE, None, None, None, BRASS, ""),
              air_force=(BLUE, (0.075, 0.082, 0.110), POWDER, None, None, (0.082, 0.092, 0.125), SILVER, ""),
              navy=(NAVY, BLACK, LINEN_WHITE, None, None, LACE, BRASS, "braid"),
              white=(WHITE, BLACK, LINEN_WHITE, None, None, None, BRASS, ""))
STRIPES = "tab", "cord", "braid", "metal"


def small(a):
    """One repeat of the cloth's pattern at the size and in the place it has under one stripe."""
    a = np.roll(a, (N // 2, N // 2), (0, 1))                         # the game counts a pattern's repeats from the middle
    return np.tile(a.reshape(N // 4, 4, N // 4, 4, -1).mean((1, 3)), (1, 4, 1))


def trimmings(out):
    """Colour mask, normals and three kinds of properties."""
    h, size, props = worsted()                                       # noqa: F821
    d = 2 * size / N
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / d, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / d
    k = 1 / np.sqrt(1 + gx ** 2 + gy ** 2)
    slope, nap = small(np.stack([-gx * k, -gy * k], -1)), small(props)
    mask, normal = np.zeros((N, N, 4)), np.zeros((N, N, 4))
    normal[..., 2] = 1
    for i in range(4):
        m = slice(i * N // 4, (i + 1) * N // 4)
        mask[m, :, i] = 1
        if i < 3:
            normal[m, :, :2] = slope
    dds.save(str(out / "cwp_officer_trim_masks.dds"), mask * 255, "DXT5")
    xy = normal[..., :2]
    dds.save(str(out / "cwp_officer_trim_normal.dds"), np.stack([xy[..., 0], xy[..., 0], np.ones((N, N)), -xy[..., 1]], -1) * 127.5 + 127.5, "DXT5")
    for kind in sorted({c[-1] for c in CLOTHS.values()}):
        p = np.zeros((N, N, 4))
        for i, name in enumerate(STRIPES):
            m = slice(i * N // 4, (i + 1) * N // 4)
            if name == "metal":
                p[m] = 1.0, 0.55, 1.0, 0.36
            elif name == kind:                                       # woven of gilt wire
                p[m] = 1.0, 0.50, 0.95, 0.47
            else:
                p[m] = nap
        dds.save(str(out / ("cwp_officer_trim%s_properties.dds" % (kind and "_" + kind))), p * 255, "DXT5")


def palette(path, name):
    cloth, tie, shirt, tab, cord, braid, metal, kind = CLOTHS[name]
    rows = []
    for i in range(6):
        k = 1 + 0.07 * np.sin(2.4 * i + len(name))                   # no two bolts are dyed quite alike
        wool = gam(lin(cloth) * k / (lin(WOOL) * NAP))
        plain = lambda c: gam(lin(c) / (lin(WOOL) * NAP))
        c = np.ones((16, 3))
        c[0:4] = wool
        c[4:8] = gam(lin(tie) * k / lin(SILK))
        c[8:12] = gam(lin(shirt) / lin(LINEN))
        c[12] = wool if tab is None else plain(tab)
        c[13] = wool if cord is None else cord if kind == "cord" else plain(cord)
        c[14] = wool if braid is None else gam(lin(braid) / lin(WOOL)) if kind == "braid" else plain(braid)
        c[15] = metal
        rows.append(c)
    a = (np.clip(rows, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w = a.shape[:2]
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0x100F, h, w, w * 4, 1, 1) + struct.pack("<8I", 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    head += struct.pack("<5I", 0x1000, 0, 0, 0, 0)
    path.write_bytes(head + np.concatenate([a[..., ::-1], np.full((h, w, 1), 255, np.uint8)], -1).tobytes())


def text():
    t = "# Cloth, tie, shirt and trimmings of the western officers' tunic. Written by tools/3d/clothes/officer_west/dyes.py.\n"
    t += "# r = cloth, g = tie, b = shirt, a = trimmings (collar tab, its cord, cuff braid, metal).\n"
    tex = {"cwp_officer_wool": ("silk_rib", "wool_worsted", "wool_worsted"), "cwp_officer_tie": ("silk_rib",) * 3, "cwp_officer_tie_wool": ("silk_rib", "silk_knit", "silk_knit"),
           "cwp_officer_shirt": ("silk_rib", "cotton_poplin", "cotton_poplin")}
    block = lambda n, a, b, c: f'\npattern_textures = {{\n\tname = "{n}"\n\tcolormask = "{a}_masks.dds"\n\tnormal = "{b}_normal.dds"\n\tproperties = "{c}_properties.dds"\n}}\n'
    for n, files in tex.items():
        t += block(n, *(f"{SHARED}/cwp_{f}" for f in files))
    for kind in sorted({c[-1] for c in CLOTHS.values()}):
        end = kind and "_" + kind
        t += block("cwp_officer_trim" + end, f"{FOLDER}/cwp_officer_trim", f"{FOLDER}/cwp_officer_trim", f"{FOLDER}/cwp_officer_trim{end}")
    for name, scale in (("cwp_officer_wool_layout", 0.25), ("cwp_officer_fine_layout", 0.1), ("cwp_officer_trim_layout", 1.0)):
        t += f'\npattern_layout = {{\n\tname = "{name}"\n\tscale = {{ min = {scale} max = {scale} }}\n\trotation = {{ min = 0 max = 0 }}\n\toffset = {{ x = {{ min = 0 max = 0 }} y = {{ min = 0 max = 0 }} }}\n}}\n'
    for name, c in CLOTHS.items():
        tie = "cwp_officer_tie_wool" if name in ("khaki", "tropical") else "cwp_officer_tie"
        t += f'\nvariation = {{\n\tname = "cwp_officer_west_{name}"\n\n\tpattern = {{\n\t\tweight = 1\n\n\t\tr = {{ textures = "cwp_officer_wool" layout = "cwp_officer_wool_layout" }}\n'
        t += f'\t\tg = {{ textures = "{tie}" layout = "cwp_officer_fine_layout" }}\n\t\tb = {{ textures = "cwp_officer_shirt" layout = "cwp_officer_fine_layout" }}\n'
        t += f'\t\ta = {{ textures = "cwp_officer_trim{c[-1] and "_" + c[-1]}" layout = "cwp_officer_trim_layout" }}\n\t}}\n'
        t += f'\n\tcolor_palette = {{ weight = 1 texture = "{FOLDER}/cwp_officer_west_{name}_palette.dds" }}\n}}\n'
    return t


if __name__ == "__main__":
    root = Path(sys.argv[1])
    out = root / FOLDER
    out.mkdir(parents=True, exist_ok=True)
    trimmings(out)
    for name in CLOTHS:
        palette(out / ("cwp_officer_west_%s_palette.dds" % name), name)
    (root / FILE).parent.mkdir(parents=True, exist_ok=True)
    (root / FILE).write_text(text(), encoding="utf-8-sig", newline="\n")
