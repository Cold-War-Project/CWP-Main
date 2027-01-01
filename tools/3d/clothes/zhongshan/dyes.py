"""The Zhongshan suit's cloths: the accessories, their variations, palettes and three patterns of its own.
Step 7:  python3 run.py zhongshan dyes MOD_ROOT

The masks say what is what: red = the suit's cloth, green = buttons, blue = the linen in the collar, alpha = lining; a palette row has four columns for each.
Cloth and buttons are of one colour, the buttons a little darker. All cloths are plain and matt: wool serge, and cotton drill for olive drab and
the summer's grey-beige."""
import sys
from pathlib import Path

import numpy as np

from export import CLOTHS, FOLDER as HOME, NAME, VARIATION           # before `common`, which puts the common folder first
from garment import common

common(globals())

DRILL = 0.80                                                         # the drill's mean shading
#            the cloth: colour as it shall look, pattern, its mean shading; the lining
COLOURS = dict(blue_grey=((0.258, 0.284, 0.322), "cwp_zhongshan_serge", NAP, (0.150, 0.165, 0.190)),      # noqa: F821
               mid_grey=((0.335, 0.336, 0.342), "cwp_zhongshan_serge", NAP, (0.180, 0.183, 0.190)),      # noqa: F821
               navy=((0.098, 0.110, 0.150), "cwp_zhongshan_serge", NAP, (0.075, 0.080, 0.100)),      # noqa: F821
               charcoal=((0.160, 0.160, 0.166), "cwp_zhongshan_serge", NAP, (0.100, 0.100, 0.106)),      # noqa: F821
               olive_drab=((0.285, 0.268, 0.200), "cwp_zhongshan_drill", DRILL, (0.200, 0.190, 0.140)),
               grey_beige=((0.440, 0.404, 0.368), "cwp_zhongshan_drill", DRILL, (0.340, 0.325, 0.292)))
ROWS = 5                                                             # so many bolts of each cloth, no two dyed quite alike
COLLAR = 0.70, 0.69, 0.66                                            # linen, washed often


def drill(size=13.5, seed=8):
    """Cotton drill: a steep twill, its yarns thicker and thinner by turns, no nap. Heights (cm) and shading."""
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(seed)
    y, x = np.meshgrid(*[np.arange(N) / N] * 2, indexing="ij")       # noqa: F821
    f = lambda *s: (lambda a: a / a.std())(gaussian_filter(rng.standard_normal((N, N)), s, mode="wrap"))      # noqa: F821
    twill = np.cos(2 * np.pi * (66 * x + 40 * y) + 0.8 * f(6, 4)) * (1 + 0.35 * f(9, 9))
    slub = 0.8 * f(0.8, 9) + 0.8 * f(12, 0.8) + 0.5 * f(2.5, 2.5)
    shade = DRILL + 0.026 * twill + 0.016 * slub + 0.020 * f(3.0, 3.0)
    return 0.0016 * twill + 0.0011 * slub, size, np.stack([np.clip(shade, 0, 1), np.zeros((N, N)), np.zeros((N, N)), 0.86 + 0.02 * f(2.0, 2.0)], -1)      # noqa: F821


def patterns(out):
    """The normals (x in red and green, y in alpha) and properties: the serge is the suits' worsted, pressed and worn flat; the drill; smooth buttons."""
    (nap, wide, wool), (h, size, cotton) = worsted(), drill()        # noqa: F821
    wool = wool * [1, 1, 0, 1] + [0, 0, 0, 0.09]                     # matter than on the lounge suits: in navy the folds shone like leather
    for name, h, size, p in (("serge", 0.55 * nap, wide, wool), ("drill", h, size, cotton), ("button", 0 * h, size, np.broadcast_to([1.0, 0.05, 0.0, 0.50], (N, N, 4)))):      # noqa: F821
        d = 2 * size / N                                             # noqa: F821
        gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / d, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / d
        k = 1 / np.sqrt(1 + gx ** 2 + gy ** 2)
        x, y = -gx * k, -gy * k
        dds.save(str(out / ("cwp_zhongshan_%s_normal.dds" % name)), np.stack([x, x, np.ones_like(x), -y], -1) * 127.5 + 127.5, "DXT5")      # noqa: F821
        dds.save(str(out / ("cwp_zhongshan_%s_properties.dds" % name)), p * 255, "DXT5")      # noqa: F821


def palette(path, cloth):
    """16 colours a row, four for each slot, plain 32-bit like the game's."""
    colour, _, shade, lining = COLOURS[cloth]
    rows = np.ones((ROWS, 16, 3))
    for i, c in enumerate(rows):
        k = 1 + 0.09 * np.sin(2.4 * i + len(cloth))
        c[0:4] = gam(lin(colour) * k / (lin(WOOL) * shade))          # noqa: F821
        c[4:8] = gam(lin(colour) * 0.72 * k / lin(WOOL))             # noqa: F821
        c[8:12] = gam(lin(COLLAR) / lin(LINEN))                      # noqa: F821
        c[12:16] = gam(lin(lining) / lin(WOOL))                      # noqa: F821
    a = (np.clip(rows, 0, 1) * 255 + 0.5).astype(np.uint8)
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0x100F, ROWS, 16, 64, 1, 1) + struct.pack("<8I", 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)      # noqa: F821
    path.write_bytes(head + struct.pack("<5I", 0x1000, 0, 0, 0, 0) + np.concatenate([a[..., ::-1], np.full((ROWS, 16, 1), 255, np.uint8)], -1).tobytes())      # noqa: F821


def accessories():
    t = "# The Zhongshan suit in six cloths. Written by tools/3d/clothes/zhongshan/dyes.py.\n"
    for cloth in CLOTHS:
        t += f'\n{NAME}_{cloth} = {{\n\tset_tags = "shrink_arms,shrink_legs,shrink_chest,shrink_belly"\n'
        t += f'\tentity = {{ required_tags = "" shared_pose_entity = torso entity = "{NAME}_{cloth}_entity" }}\n}}\n'
    return t


def variations():
    t = "# Cloths of the Zhongshan suit. Written by tools/3d/clothes/zhongshan/dyes.py. Other patterns and the layouts are in cwp_clothes.txt.\n"
    t += "# r = the suit's cloth, g = buttons, b = linen in the collar, a = lining.\n"
    for name in ("serge", "drill", "button"):
        t += f'\npattern_textures = {{\n\tname = "cwp_zhongshan_{name}"\n\tcolormask = "{FOLDER}/cwp_silk_rib_masks.dds"\n'      # noqa: F821
        t += f'\tnormal = "{HOME}/cwp_zhongshan_{name}_normal.dds"\n\tproperties = "{HOME}/cwp_zhongshan_{name}_properties.dds"\n}}\n'
    for cloth in CLOTHS:
        t += f'\nvariation = {{\n\tname = "{VARIATION % cloth}"\n\n\tpattern = {{\n\t\tweight = 1\n\n'
        for slot, stuff, layout in (("r", COLOURS[cloth][1], "wool"), ("g", "cwp_zhongshan_button", "tie"), ("b", "cwp_cotton_poplin", "tie"), ("a", "cwp_cotton_poplin", "tie")):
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
        (root / "gfx/portraits" / folder / "cwp_clothes_zhongshan.txt").write_text(text, encoding="utf-8-sig", newline="\n")
