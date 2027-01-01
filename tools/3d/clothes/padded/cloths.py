"""The five cloths of the padded suit, its ties and shirts: palettes, a smoother worsted and a fine pinstripe of its own, accessories and
accessory variations.
    python3 run.py padded cloths MOD_ROOT

Weaves, silks, shirtings and layouts that cwp_clothes.txt already has are named from there. What the columns of a palette mean is said in dyes.py."""
import struct
import sys
from pathlib import Path

import numpy as np

import dds
from dyes import LINEN, N, NAP, SILK, WOOL, gam, lin, soft, worsted  # noqa: F401  (bake.py paints for these)
from export import CLOTHS, FOLDER, NAME, VARIATION

PLAIN, PINSTRIPE = "cwp_wool_padded_worsted", "cwp_wool_padded_pinstripe"
SMOOTH = 0.6                                                         # the nap's height, as a share of the older suits'
STRIPES, WIDTH = 9, 0.8                                              # on a tile of 13.5 cm: one every 15 mm, so many mm wide
# weave, colour of the wool and of its figure, as they shall look
WOOLS = dict(navy=(PLAIN, (0.108, 0.124, 0.186), None),
             charcoal=(PLAIN, (0.194, 0.196, 0.206), None),
             mid_grey=(PLAIN, (0.318, 0.324, 0.336), None),
             blue_stripe=(PINSTRIPE, (0.118, 0.137, 0.200), (0.365, 0.395, 0.470)),
             grey_brown=(PLAIN, (0.298, 0.262, 0.238), None))
WHITE, BLUE = (1, 1, 0.985), (0.62, 0.72, 0.90)                      # as dyes.py has them, and why they are so deep
ON_WHITE, ON_BLUE, WINE = (0.52, 0.63, 0.80), (0.46, 0.58, 0.77), (0.78, 0.50, 0.53)      # their stripes
NAVY, RED, SILVER, GOLD = (0.082, 0.100, 0.198), (0.440, 0.082, 0.080), (0.540, 0.540, 0.560), (0.600, 0.490, 0.270)
# ties: ground, figure, second figure
TIES = dict(burgundy=((0.262, 0.056, 0.082), SILVER, NAVY), burgundy_navy=((0.250, 0.052, 0.078), (0.095, 0.115, 0.225), GOLD),
            navy_red=(NAVY, RED, SILVER), navy=((0.088, 0.110, 0.212), SILVER, RED), navy_gold=(NAVY, GOLD, RED),
            red=((0.360, 0.054, 0.070), (0.105, 0.125, 0.250), GOLD), yellow=((0.500, 0.388, 0.170), (0.125, 0.150, 0.300), RED),
            blue=((0.118, 0.168, 0.315), (0.660, 0.640, 0.560), (0.300, 0.070, 0.095)), steel=((0.230, 0.268, 0.342), (0.110, 0.135, 0.245), RED),
            bronze=((0.285, 0.190, 0.118), (0.110, 0.125, 0.215), GOLD), green=((0.085, 0.160, 0.125), GOLD, RED))
# what goes with what, one row of the palette each: tie / shirt [stripes of the shirt, if it has any]
WORN = dict(navy="burgundy/white red/white navy_red/white yellow/blue burgundy_navy/blue navy/white steel/white burgundy/white_wine",
            charcoal="burgundy/white navy_red/white red/blue navy/blue burgundy_navy/white yellow/white blue/white navy_gold/white_wine",
            mid_grey="navy_red/white burgundy/white navy/white burgundy_navy/blue red/white blue/white navy_gold/blue burgundy/white_wine",
            blue_stripe="burgundy/white navy/white red/white burgundy_navy/blue yellow/white navy_red/white steel/blue burgundy/white_wine",
            grey_brown="burgundy/white navy_gold/white bronze/white burgundy_navy/blue green/white navy_red/blue bronze/blue blue/white")
SHIRTS = dict(white=(WHITE, ON_WHITE), blue=(BLUE, ON_BLUE), white_wine=(WHITE, WINE))
# silk, shirting, how often
SETS = [("rib", "poplin", 4), ("rib", "striped", 2), ("club", "poplin", 4), ("club", "striped", 1), ("neat", "poplin", 3), ("dots", "poplin", 2), ("dots", "striped", 1), ("paisley", "poplin", 1)]


def palette(cloth):
    """16 colours wide, a row for each combination, plain 32-bit like the game's."""
    weave, wool, figure = WOOLS[cloth]
    rows = []
    for i, worn in enumerate(WORN[cloth].split()):
        tie, shirt = worn.split("/")
        k = 1 + 0.08 * np.sin(2.4 * i + len(cloth))                  # no two bolts are dyed quite alike
        c = np.ones((16, 3))
        c[:4] = gam(lin(wool) * k / (lin(WOOL) * NAP))
        if figure:
            c[1] = gam(lin(figure) * k / (lin(WOOL) * NAP))
        c[4:8] = gam(lin(np.array([TIES[tie][j] for j in (0, 1, 0, 2)])) / lin(SILK))
        c[8:12] = SHIRTS[shirt][0]
        c[9] = SHIRTS[shirt][1]
        rows.append(c)
    a = (np.array(rows) * 255 + 0.5).astype(np.uint8)
    h, w = a.shape[:2]
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0x100F, h, w, w * 4, 1, 1) + struct.pack("<8I", 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    return head + struct.pack("<5I", 0x1000, 0, 0, 0, 0) + np.concatenate([a[..., ::-1], np.full((h, w, 1), 255, np.uint8)], -1).tobytes()


def smooth(path):
    """The common worsted with a lower nap: the finer, smoother cloth of these years. On navy every light from the side made pale specks of the higher one."""
    h, size, _ = worsted()
    d = 2 * size / N
    gx, gy = ((np.roll(h, -1, a) - np.roll(h, 1, a)) * SMOOTH / d for a in (1, 0))
    k = 1 / np.sqrt(1 + gx ** 2 + gy ** 2)
    dds.save(str(path), np.stack([-gx * k, -gx * k, np.ones_like(h), gy * k], -1) * 127.5 + 127.5, "DXT5")


def pinstripe(path):
    """Ground in red, a fine stripe in green: a row of small dots, as it is woven."""
    y, x = np.meshgrid(*[(np.arange(N) + 0.5) / N] * 2, indexing="ij")
    mm = np.abs((x * STRIPES) % 1 - 0.5) * 135 / STRIPES             # from the middle of the next stripe
    img = np.zeros((N, N, 4))
    img[..., 0], img[..., 1] = 1, (1 - soft(WIDTH / 2 - 0.13, WIDTH / 2 + 0.13, mm)) * (0.80 + 0.20 * np.cos(2 * np.pi * 128 * y))
    dds.save(str(path), img * 255, "DXT5")


def accessories():
    t = "# The padded suit of about 1980 to 2004, one accessory for each cloth. Written by tools/3d/clothes/padded/cloths.py.\n"
    for c in CLOTHS:
        t += f'\n{NAME}_{c} = {{\n\tset_tags = "shrink_arms,shrink_chest,shrink_belly,shrink_legs"\n\tentity = {{ required_tags = "" shared_pose_entity = torso entity = "{NAME}_{c}_entity" }}\n}}\n'
    return t


def variations():
    t = "# Cloth, tie and shirt of the padded suit: r = wool, g = tie, b = shirt, a is not worn. Written by tools/3d/clothes/padded/cloths.py.\n"
    t += "# What is not defined here (silks, shirtings, layouts) is in cwp_clothes.txt.\n"
    cloths = "gfx/models/portraits/cwp_clothes/cloths"
    for name, colours in ((PLAIN, cloths + "/cwp_silk_rib"), (PINSTRIPE, f"{FOLDER}/{PINSTRIPE}")):
        t += f'\npattern_textures = {{\n\tname = "{name}"\n\tcolormask = "{colours}_masks.dds"\n\tnormal = "{FOLDER}/{PLAIN}_normal.dds"\n\tproperties = "{cloths}/cwp_wool_worsted_properties.dds"\n}}\n'
    for c in CLOTHS:
        t += f'\nvariation = {{\n\tname = "{VARIATION % c}"\n'
        for tie, shirt, often in SETS:
            rows = (("r", WOOLS[c][0], "cwp_wool_layout"), ("g", "cwp_silk_" + tie, "cwp_tie_layout"), ("b", "cwp_cotton_" + shirt, "cwp_tie_layout"), ("a", "cwp_cotton_poplin", "cwp_tie_layout"))
            t += f"\n\tpattern = {{\n\t\tweight = {often}\n\n" + "".join(f'\t\t{k} = {{ textures = "{p}" layout = "{how}" }}\n' for k, p, how in rows) + "\t}\n"
        t += f'\n\tcolor_palette = {{ weight = 1 texture = "{FOLDER}/{VARIATION % c}_palette.dds" }}\n}}\n'
    return t


if __name__ == "__main__":
    root = Path(sys.argv[1])
    (root / FOLDER).mkdir(parents=True, exist_ok=True)
    for c in CLOTHS:
        (root / FOLDER / (VARIATION % c + "_palette.dds")).write_bytes(palette(c))
    smooth(root / FOLDER / (PLAIN + "_normal.dds"))
    pinstripe(root / FOLDER / (PINSTRIPE + "_masks.dds"))
    for name, text in (("accessories", accessories()), ("accessory_variations", variations())):
        p = root / "gfx/portraits" / name / "cwp_clothes_padded.txt"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8-sig", newline="\n")
