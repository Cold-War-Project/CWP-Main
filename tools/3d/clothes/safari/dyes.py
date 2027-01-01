"""The safari suit's cloths: the accessories, their variations, palettes and a weave of its own; what equals
a file of the Zhongshan suit (the relief of drill and of plain buttons) is named from there, not written again.
Step 7:  python3 run.py safari dyes MOD_ROOT

The masks say what is what: red = the suit's cloth, green = buttons, blue = the cloth's other side inside the collar, alpha = the inside of the skirt; a palette
row has four columns for each. All cloths are light and matt: cotton drill, and a tropical wool, plainly woven of two shades of yarn."""
import sys
from pathlib import Path

import numpy as np

from export import CLOTHS, FOLDER as HOME, NAME, VARIATION           # before `common`, which puts the common folder first
from garment import common

common(globals())

DRILL = TROPICAL = 0.80                                              # the mean shading of both weaves
#            the cloth: colour as it shall look, its weave, the buttons
COLOURS = dict(sand=((0.390, 0.332, 0.245), "drill", (0.250, 0.180, 0.120)),
               grey_blue=((0.268, 0.292, 0.324), "tropical", (0.190, 0.215, 0.250)),
               pale_grey=((0.365, 0.362, 0.350), "tropical", (0.300, 0.300, 0.300)),
               stone=((0.445, 0.415, 0.358), "drill", (0.430, 0.380, 0.300)),
               olive_brown=((0.222, 0.162, 0.108), "drill", (0.130, 0.105, 0.070)),
               dark_blue=((0.088, 0.102, 0.136), "tropical", (0.060, 0.066, 0.090)))
SHARED = {k: "gfx/models/portraits/cwp_clothes/male_suit_zhongshan_01/cwp_zhongshan_%s_normal.dds" % k for k in ("drill", "button")}
ROWS = 8                                                             # so many bolts of each cloth, no two dyed quite alike


def drill(size=13.5, seed=8):
    """Cotton drill: a steep twill, its yarns thicker and thinner by turns, no nap. Heights (cm) and shading."""
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(seed)
    y, x = np.meshgrid(*[np.arange(N) / N] * 2, indexing="ij")       # noqa: F821
    f = lambda *s: (lambda a: a / a.std())(gaussian_filter(rng.standard_normal((N, N)), s, mode="wrap"))      # noqa: F821
    twill = np.cos(2 * np.pi * (66 * x + 40 * y) + 0.8 * f(6, 4)) * (1 + 0.35 * f(9, 9))
    slub = 0.8 * f(0.8, 9) + 0.8 * f(12, 0.8) + 0.5 * f(2.5, 2.5)
    shade = DRILL + 0.026 * twill + 0.016 * slub + 0.020 * f(3.0, 3.0)
    return 0.0016 * twill + 0.0011 * slub, size, np.stack([np.clip(shade, 0, 1), np.zeros((N, N)), np.zeros((N, N)), 0.90 + 0.02 * f(2.0, 2.0)], -1)      # noqa: F821


def tropical(size=13.5, seed=14):
    """Tropical wool, plainly woven of a lighter and a darker yarn: a faint irregular speckle, no nap. Heights (cm) and shading."""
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(seed)
    y, x = np.meshgrid(*[np.arange(N) / N] * 2, indexing="ij")       # noqa: F821
    f = lambda *s: (lambda a: a / a.std())(gaussian_filter(rng.standard_normal((N, N)), s, mode="wrap"))      # noqa: F821
    weave = np.sin(2 * np.pi * 96 * x + 0.5 * f(5, 5)) * np.sin(2 * np.pi * 96 * y + 0.5 * f(5, 5))
    yarn = 0.9 * f(0.7, 7) + 0.9 * f(7, 0.7)
    shade = TROPICAL + 0.016 * weave + 0.022 * yarn + 0.012 * f(3.5, 3.5)
    return 0.0013 * weave + 0.0009 * yarn, size, np.stack([np.clip(shade, 0, 1), np.zeros((N, N)), np.zeros((N, N)), 0.89 + 0.02 * f(2.0, 2.0)], -1)      # noqa: F821


def patterns(out):
    """The normals (x in red and green, y in alpha) and properties: both weaves, and smooth buttons, but for those in SHARED."""
    for name, (h, size, p) in (("drill", drill()), ("tropical", tropical()), ("button", (np.zeros((N, N)), 13.5, np.broadcast_to([1.0, 0.05, 0.0, 0.52], (N, N, 4))))):      # noqa: F821
        d = 2 * size / N                                             # noqa: F821
        gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / d, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / d
        k = 1 / np.sqrt(1 + gx ** 2 + gy ** 2)
        x, y = -gx * k, -gy * k
        if name not in SHARED:
            dds.save(str(out / ("cwp_safari_%s_normal.dds" % name)), np.stack([x, x, np.ones_like(x), -y], -1) * 127.5 + 127.5, "DXT5")      # noqa: F821
        dds.save(str(out / ("cwp_safari_%s_properties.dds" % name)), p * 255, "DXT5")      # noqa: F821


def palette(path, cloth):
    """16 colours a row, four for each slot, plain 32-bit like the game's."""
    colour, _, horn = COLOURS[cloth]
    rows = np.ones((ROWS, 16, 3))
    for i, c in enumerate(rows):
        k = 1 + 0.08 * np.sin(2.4 * i + len(cloth))
        tint = 1 + 0.025 * np.array([1, 0, -1]) * np.sin(1.7 * i + 0.8)      # some a little warmer, some cooler
        c[0:4] = gam(lin(colour) * k * tint / (lin(WOOL) * DRILL))   # noqa: F821
        c[4:8] = gam(lin(horn) * (1 + 0.15 * np.sin(1.9 * i)) / lin(WOOL))      # noqa: F821
        c[8:12] = gam(lin(colour) * 1.04 * k * tint / (lin(WOOL) * DRILL))      # noqa: F821
        c[12:16] = gam(lin(colour) * 0.70 * k / lin(WOOL))           # noqa: F821
    a = (np.clip(rows, 0, 1) * 255 + 0.5).astype(np.uint8)
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0x100F, ROWS, 16, 64, 1, 1) + struct.pack("<8I", 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)      # noqa: F821
    path.write_bytes(head + struct.pack("<5I", 0x1000, 0, 0, 0, 0) + np.concatenate([a[..., ::-1], np.full((ROWS, 16, 1), 255, np.uint8)], -1).tobytes())      # noqa: F821


def accessories():
    t = "# The safari suit in six cloths. Written by tools/3d/clothes/safari/dyes.py.\n"
    for cloth in CLOTHS:
        t += f'\n{NAME}_{cloth} = {{\n\tset_tags = "shrink_arms,shrink_legs,shrink_chest,shrink_belly"\n'
        t += f'\tentity = {{ required_tags = "" shared_pose_entity = torso entity = "{NAME}_{cloth}_entity" }}\n}}\n'
    return t


def variations():
    t = "# Cloths of the safari suit. Written by tools/3d/clothes/safari/dyes.py. Other patterns and the layouts are in cwp_clothes.txt.\n"
    t += "# r = the suit's cloth, g = buttons, b = its other side inside the collar, a = the inside of the skirt.\n"
    for name in ("drill", "tropical", "button"):
        t += f'\npattern_textures = {{\n\tname = "cwp_safari_{name}"\n\tcolormask = "{FOLDER}/cwp_silk_rib_masks.dds"\n'      # noqa: F821
        t += f'\tnormal = "{SHARED.get(name, f'{HOME}/cwp_safari_{name}_normal.dds')}"\n\tproperties = "{HOME}/cwp_safari_{name}_properties.dds"\n}}\n'
    for cloth in CLOTHS:
        t += f'\nvariation = {{\n\tname = "{VARIATION % cloth}"\n\n\tpattern = {{\n\t\tweight = 1\n\n'
        for slot, stuff, layout in (("r", "cwp_safari_" + COLOURS[cloth][1], "wool"), ("g", "cwp_safari_button", "tie"), ("b", "cwp_safari_" + COLOURS[cloth][1], "wool"), ("a", "cwp_cotton_poplin", "tie")):
            t += f'\t\t{slot} = {{ textures = "{stuff}" layout = "cwp_{layout}_layout" }}\n'
        t += f'\t}}\n\n\tcolor_palette = {{ weight = 1 texture = "{HOME}/{VARIATION % cloth}_palette.dds" }}\n}}\n'
    return t


if __name__ == "__main__":
    root = Path(sys.argv[1])
    (root / HOME).mkdir(parents=True, exist_ok=True)
    patterns(root / HOME)
    for cloth in CLOTHS:
        palette(root / HOME / ("%s_palette.dds" % (VARIATION % cloth)), cloth)
    for folder, text in (("accessories", accessories()), ("accessory_variations", variations())):
        file = root / "gfx/portraits" / folder / "cwp_clothes_safari.txt"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8-sig", newline="\n")
