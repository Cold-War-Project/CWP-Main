"""The double-breasted suit's cloths: accessories, their variations and palettes, a smoother worsted and a chalk stripe.
Step 7:  python3 run.py double dyes MOD_ROOT

The masks say what is what: red = the suit's wool, green = tie, blue = shirt, alpha = white (not worn here); a palette row has four columns for each
and is one combination of all of them. The suit was worn twice, about 1946 to 1958 and about 1980 to 1992: cloths, ties and shirts are such as both
knew. Worsteds, silks, shirtings and the layouts are those of cwp_clothes.txt, by name."""
import sys
from pathlib import Path

import numpy as np

from export import CLOTHS, FOLDER as HOME, NAME, VARIATION           # before `common`, which puts the common folder first
from garment import common

common(globals())

# The common worsted's nap stood out wherever light came from the side, as pale specks on dark cloth, and on light cloth the edge of the shade was
# furry: a lower one for all six, and nothing of metal in it
SMOOTH, NAP_HEIGHT, MATTER = "cwp_wool_double_worsted", 0.40, 0.05
# The common silk throws so much light back that a fold of the tie, seen from the side, had a pale stripe down its whole length: these are duller
SILKS, DULL = "cwp_silk_double_", (1.0, 0.10, 0.60, 0.66)            # the second list: of no account, gloss, metal, roughness
SHADOW, PLAID = "cwp_wool_double_shadow", "cwp_wool_double_plaid"     # the common figures on it
CHALK = "cwp_wool_double_chalk"                                      # the game's stripes are 8 mm apart; on this suit they were twice that
STRIPES, WIDTH = 8, 1.5                                              # so many on a tile of 13.5 cm, so many mm wide
# weave; the wool's colour, its figure's and its second figure's, as they shall look
WOOLS = dict(navy=(SMOOTH, (0.101, 0.113, 0.151)),
             navy_stripe=(CHALK, (0.093, 0.104, 0.140), (0.318, 0.328, 0.362)),
             charcoal=(SMOOTH, (0.186, 0.187, 0.197)),
             mid_grey=(SMOOTH, (0.318, 0.322, 0.334)),
             brown=(SHADOW, (0.222, 0.174, 0.142), (0.262, 0.210, 0.174)),
             glen_check=(PLAID, (0.400, 0.402, 0.406), (0.196, 0.200, 0.212), (0.235, 0.285, 0.385)))
NAVY, GOLD, SILVER, WINE, INK = (0.082, 0.100, 0.198), (0.455, 0.392, 0.275), (0.540, 0.540, 0.560), (0.270, 0.065, 0.090), (0.070, 0.080, 0.140)
# ties: ground, figure, second figure
TIES = dict(burgundy=((0.262, 0.056, 0.082), SILVER, NAVY), wine=((0.205, 0.050, 0.072), GOLD, NAVY), navy=((0.088, 0.108, 0.208), SILVER, WINE),
            navy_wine=((0.082, 0.098, 0.186), (0.330, 0.080, 0.100), SILVER), navy_gold=((0.084, 0.102, 0.192), GOLD, WINE),
            steel=((0.240, 0.280, 0.355), INK, SILVER), pewter=((0.300, 0.308, 0.328), (0.105, 0.120, 0.210), WINE), red=((0.345, 0.062, 0.072), (0.095, 0.110, 0.215), SILVER),
            green=((0.085, 0.158, 0.122), GOLD, WINE), bronze=((0.308, 0.216, 0.126), (0.105, 0.085, 0.075), GOLD), brown=((0.104, 0.066, 0.052), (0.560, 0.470, 0.330), WINE),
            rust=((0.300, 0.128, 0.072), (0.120, 0.085, 0.075), GOLD), blue=((0.134, 0.174, 0.256), (0.580, 0.580, 0.560), WINE), black=((0.088, 0.088, 0.096), SILVER, (0.300, 0.300, 0.320)))
WINE_LINE = (0.78, 0.50, 0.53)                                       # shirts: ground, and its stripes where the shirting has any
SHIRTS = dict(white=(WHITE, STRIPE), cream=(CREAM, SAND), blue=(BLUE, SKY), white_wine=(WHITE, WINE_LINE))      # noqa: F821
WORN = dict(navy="burgundy/white navy_gold/white steel/white pewter/blue red/white wine/cream blue/white navy_wine/blue",
            navy_stripe="burgundy/white pewter/white navy/white red/blue steel/white wine/white navy_gold/white burgundy/white_wine",
            charcoal="burgundy/white navy/white pewter/white red/white steel/blue green/cream navy_wine/white black/white",
            mid_grey="burgundy/white navy/white navy_gold/blue green/white red/white black/white blue/white wine/white_wine",
            brown="bronze/cream green/cream burgundy/white navy_gold/white brown/cream rust/white wine/cream navy/blue",
            glen_check="burgundy/white navy/white black/white navy_wine/blue green/white wine/cream blue/white red/white")
# silk, shirting, how often
SETS = [("rib", "poplin", 4), ("club", "poplin", 3), ("dots", "poplin", 3), ("neat", "poplin", 2), ("paisley", "poplin", 2), ("broad", "poplin", 2), ("rib", "soft", 2), ("dots", "soft", 1), ("club", "soft", 1)]


def smooth(folder):
    """The common worsted with a lower nap."""
    h, size, props = worsted()                                       # noqa: F821
    d = 2 * size / N                                                 # noqa: F821
    gx, gy = ((np.roll(h, -1, a) - np.roll(h, 1, a)) * NAP_HEIGHT / d for a in (1, 0))
    k = 1 / np.sqrt(1 + gx ** 2 + gy ** 2)
    dds.save(str(folder / (SMOOTH + "_normal.dds")), np.stack([-gx * k, -gx * k, np.ones_like(h), gy * k], -1) * 127.5 + 127.5, "DXT5")      # noqa: F821
    dds.save(str(folder / (SMOOTH + "_properties.dds")), (props * [1, 1, 0, 1] + [0, 0, 0, MATTER]) * 255, "DXT5")      # noqa: F821


def silk(path):
    """What the silks of this suit's ties have in common; masks and weaves are the common ones."""
    dds.save(str(path), np.ones((N, N, 4)) * np.array(DULL) * 255, "DXT5")      # noqa: F821


def chalk(path, seed=9):
    """Ground in red, a stripe in green as if drawn with tailor's chalk: soft edges, broken by the nap it lies under."""
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(seed)
    f = lambda *s: (lambda a: a / a.std())(gaussian_filter(rng.standard_normal((N, N)), s, mode="wrap"))      # noqa: F821
    x = (np.arange(N) + 0.5) / N                                     # noqa: F821
    mm = np.abs((x * STRIPES) % 1 - 0.5) * 135 / STRIPES             # from the middle of the next stripe
    line = 1 - soft(WIDTH / 2 - 0.45, WIDTH / 2 + 0.45, mm[None] + 0.10 * f(2.5, 1.2))      # noqa: F821
    img = np.zeros((N, N, 4))                                        # noqa: F821
    img[..., 0], img[..., 1] = 1, np.clip(line * (0.86 + 0.10 * f(1.6, 0.8)), 0, 1)
    dds.save(str(path), img * 255, "DXT5")                           # noqa: F821


def palette(path, cloth):
    """16 colours wide, a row for each combination, plain 32-bit like the game's."""
    _, wool, *figure = WOOLS[cloth]
    rows = np.ones((len(WORN[cloth].split()), 16, 3))
    for i, (c, worn) in enumerate(zip(rows, WORN[cloth].split())):
        tie, shirt = worn.split("/")
        k = (1 + 0.08 * np.sin(2.4 * i + len(cloth))) / (lin(WOOL) * NAP)      # noqa: F821  (no two bolts are dyed quite alike)
        c[:4] = gam(lin(wool) * k)                                   # noqa: F821
        for j, other in zip((1, 3), figure):
            c[j] = gam(lin(other) * k)                               # noqa: F821
        c[4:8] = gam(lin(np.array([TIES[tie][j] for j in (0, 1, 0, 2)])) / lin(SILK))      # noqa: F821
        c[8:12], c[9] = SHIRTS[shirt][0], SHIRTS[shirt][1]
    a = (np.clip(rows, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w = a.shape[:2]
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0x100F, h, w, w * 4, 1, 1) + struct.pack("<8I", 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)      # noqa: F821
    path.write_bytes(head + struct.pack("<5I", 0x1000, 0, 0, 0, 0) + np.concatenate([a[..., ::-1], np.full((h, w, 1), 255, np.uint8)], -1).tobytes())      # noqa: F821


def accessories():
    t = "# The double-breasted suit in six cloths. Written by tools/3d/clothes/double/dyes.py.\n"
    for cloth in CLOTHS:
        t += f'\n{NAME}_{cloth} = {{\n\tset_tags = "shrink_arms,shrink_chest,shrink_belly,shrink_legs"\n'
        t += f'\tentity = {{ required_tags = "" shared_pose_entity = torso entity = "{NAME}_{cloth}_entity" }}\n}}\n'
    return t


def variations():
    t = "# Cloth, tie and shirt of the double-breasted suit. Written by tools/3d/clothes/double/dyes.py. Other patterns and the layouts are in cwp_clothes.txt.\n"
    t += "# r = wool, g = tie, b = shirt, a = white, not worn here; one row of the palette is one combination of all.\n"
    for name, colours in ((SMOOTH, FOLDER + "/cwp_silk_rib"), (SHADOW, FOLDER + "/cwp_wool_shadow"), (PLAID, FOLDER + "/cwp_wool_plaid"), (CHALK, f"{HOME}/{CHALK}")):      # noqa: F821
        t += f'\npattern_textures = {{\n\tname = "{name}"\n\tcolormask = "{colours}_masks.dds"\n'
        t += f'\tnormal = "{HOME}/{SMOOTH}_normal.dds"\n\tproperties = "{HOME}/{SMOOTH}_properties.dds"\n}}\n'
    for tie in dict.fromkeys(s[0] for s in SETS):
        figure, weave, _ = OWN["cwp_silk_" + tie]                    # noqa: F821
        t += f'\npattern_textures = {{\n\tname = "{SILKS}{tie}"\n\tcolormask = "{FOLDER}/cwp_{figure}_masks.dds"\n'      # noqa: F821
        t += f'\tnormal = "{FOLDER}/cwp_{weave}_normal.dds"\n\tproperties = "{HOME}/{SILKS}properties.dds"\n}}\n'      # noqa: F821
    for cloth in CLOTHS:
        t += f'\nvariation = {{\n\tname = "{VARIATION % cloth}"\n'
        for tie, shirt, often in SETS:
            t += f"\n\tpattern = {{\n\t\tweight = {often}\n\n"
            for slot, stuff, layout in (("r", WOOLS[cloth][0], "wool"), ("g", SILKS + tie, "tie"), ("b", "cwp_cotton_" + shirt, "tie"), ("a", "cwp_cotton_poplin", "tie")):
                t += f'\t\t{slot} = {{ textures = "{stuff}" layout = "cwp_{layout}_layout" }}\n'
            t += "\t}\n"
        t += f'\n\tcolor_palette = {{ weight = 1 texture = "{HOME}/{VARIATION % cloth}_palette.dds" }}\n}}\n'
    return t


if __name__ == "__main__":
    root = Path(sys.argv[1])
    (root / HOME).mkdir(parents=True, exist_ok=True)
    smooth(root / HOME)
    silk(root / HOME / (SILKS + "properties.dds"))
    chalk(root / HOME / (CHALK + "_masks.dds"))
    for cloth in CLOTHS:
        palette(root / HOME / (VARIATION % cloth + "_palette.dds"), cloth)
    for folder, text in (("accessories", accessories()), ("accessory_variations", variations())):
        file = root / "gfx/portraits" / folder / "cwp_clothes_double.txt"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8-sig", newline="\n")
