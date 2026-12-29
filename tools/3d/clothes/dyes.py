"""Cloth, tie and shirt colours that differ from character to character: patterns for silk and shirting, a colour palette
for each suit and the accessory variations that tie them together.
Step 7:  python3 dyes.py MOD_ROOT

The masks texture of the suit says what is what: red = wool, green = tie, blue = shirt. A character gets one row of the
palette for all three at once, so every row is a combination that goes together. Columns of a row: 0-3 the wool's colours,
4-7 the tie's, 8-11 the shirt's (ground, figure). The plain worsted is our own; the
striped and the herringbone weave are the game's textures, named by path.
"""
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))
import dds                                                          # noqa: E402

FOLDER = "gfx/models/portraits/cwp_clothes/cloths"
N = 512                                                              # as every pattern of the game: they share one array
WOOL, SILK, LINEN = 0.80, 0.80, 0.88                                 # how light bake.py paints them (sRGB)
lin = lambda c: np.asarray(c, float) ** 2.2
gam = lambda c: np.clip(c, 0, 1) ** (1 / 2.2)

# weaves of the game (texture path without its ending); named again here, as each of the game's own files does
WEAVES = {"cwp_wool_chalk_stripe": "european/european_wool_standard_striped_01",
          "cwp_wool_herringbone": "european/european_wool_standard_herringbone_01"}
# suit: weave, its own shading (mean), colour of the wool, of its figure; both as they shall look
NAP = 0.78                                                           # our own plain worsted, its mean shading
SUITS = dict(navy=("cwp_wool_worsted", NAP, (0.120, 0.136, 0.190), None),
             charcoal=("cwp_wool_worsted", NAP, (0.205, 0.205, 0.213), None),
             grey_pinstripe=("cwp_wool_chalk_stripe", 0.68, (0.215, 0.225, 0.250), (0.36, 0.37, 0.40)),
             mid_grey=("cwp_wool_worsted", NAP, (0.295, 0.303, 0.315), None),
             brown=("cwp_wool_herringbone", 0.49, (0.215, 0.178, 0.145), (0.272, 0.226, 0.182)))
WHITE, CREAM, BLUE, STRIPE = (1, 1, 0.985), (0.985, 0.96, 0.89), (0.83, 0.90, 0.975), (0.52, 0.63, 0.80)
# tie, its figure, shirt
OUTFITS = dict(burgundy=((0.290, 0.085, 0.110), (0.58, 0.50, 0.38), WHITE), navy=((0.105, 0.130, 0.225), (0.50, 0.53, 0.58), WHITE),
               green=((0.105, 0.185, 0.140), (0.54, 0.47, 0.29), CREAM), steel=((0.255, 0.310, 0.390), (0.13, 0.16, 0.25), WHITE),
               red=((0.400, 0.110, 0.115), (0.14, 0.16, 0.26), BLUE), brown=((0.270, 0.185, 0.130), (0.56, 0.48, 0.36), CREAM),
               silver=((0.450, 0.458, 0.475), (0.20, 0.22, 0.27), WHITE), black=((0.105, 0.105, 0.115), (0.40, 0.40, 0.42), WHITE),
               plum=((0.235, 0.130, 0.200), (0.48, 0.46, 0.50), WHITE), ochre=((0.450, 0.350, 0.190), (0.20, 0.15, 0.11), BLUE))
WORN = dict(navy="burgundy navy steel red silver burgundy plum ochre", charcoal="burgundy navy steel red silver black plum green",
            grey_pinstripe="burgundy navy steel red silver black plum navy", mid_grey="burgundy navy green red black steel plum brown",
            brown="burgundy navy green ochre brown black green red")
# pattern of the tie, of the shirt, how often
SETS = [("rib", "poplin", 4), ("club", "poplin", 3), ("bands", "poplin", 2), ("dots", "poplin", 2), ("dots", "striped", 1), ("rib", "striped", 2)]


def soft(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# our own patterns: files (colormask, normal, properties). What two of them have in common is there once
OWN = dict(cwp_wool_worsted=("silk_rib", "wool_worsted", "wool_worsted"), cwp_silk_rib=("silk_rib",) * 3, cwp_silk_club=("silk_club", "silk_club", "silk_rib"),
           cwp_silk_bands=("silk_bands", "silk_club", "silk_rib"), cwp_silk_dots=("silk_dots", "silk_dots", "silk_rib"),
           cwp_cotton_poplin=("silk_rib", "cotton_poplin", "cotton_poplin"), cwp_cotton_striped=("cotton_striped", "cotton_poplin", "cotton_poplin"))


def pattern(out, name, figure, height, props):
    """masks: ground in red, figure in green. height in cm on a tile of `size` cm. Writes the files that OWN asks for."""
    has = lambda i: any(name == "cwp_" + v[i] for v in OWN.values())
    if has(0):
        img = np.zeros((N, N, 4))
        img[..., 0], img[..., 1] = 1, figure
        dds.save(str(out / (name + "_masks.dds")), img * 255, "DXT5")
    if has(1):
        h, size = height
        d = 2 * size / N
        gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / d, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / d
        k = 1 / np.sqrt(1 + gx ** 2 + gy ** 2)
        x, y = -gx * k, -gy * k                                      # x right, y down the texture
        dds.save(str(out / (name + "_normal.dds")), np.stack([x, x, np.full_like(x, 1.0), -y], -1) * 127.5 + 127.5, "DXT5")
    if has(2):
        dds.save(str(out / (name + "_properties.dds")), np.broadcast_to(np.asarray(props) * 255.0, (N, N, 4)), "DXT5")


def worsted(size=13.5, seed=5):
    """Plain suiting: a fine twill whose yarns are a little uneven, under a short nap. Heights (cm) and shading.
    The nap is what one sees close up; it has every size from a yarn to half a centimetre, so it fades with distance
    into an even cloth and does not shimmer as a regular weave would."""
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(seed)
    y, x = np.meshgrid(*[np.arange(N) / N] * 2, indexing="ij")
    f = lambda *s: (lambda a: a / a.std())(gaussian_filter(rng.standard_normal((N, N)), s, mode="wrap"))
    lean = lambda a: np.stack([np.roll(r, i) for i, r in enumerate(a)])     # yarns of the twill run at 45 degrees; the shift closes after N rows
    twill = np.cos(2 * np.pi * 72 * (x + y) + 0.9 * f(5, 5)) * (1 + 0.35 * f(9, 9))
    nap = 0.35 * lean(f(3.2, 0.9)) + 0.45 * f(1.5, 1.5) + 1.25 * f(3.0, 3.0) + 0.7 * f(8.0, 8.0)
    h = 0.0011 * twill + 0.0046 * nap
    shade = NAP + 0.022 * twill + 0.026 * lean(f(3.2, 0.8)) + 0.030 * f(2.4, 2.4)
    return h, size, np.stack([np.clip(shade, 0, 1), np.zeros((N, N)), np.full((N, N), 0.03), 0.80 + 0.03 * f(2.0, 2.0)], -1)


def patterns(out):
    out.mkdir(parents=True, exist_ok=True)
    y, x = np.meshgrid(*[(np.arange(N) + 0.5) / N] * 2, indexing="ij")
    wave = lambda t: 0.5 + 0.5 * np.cos(2 * np.pi * t)
    h, size, props = worsted()
    pattern(out, "cwp_wool_worsted", None, (h, size), props)
    silk, cotton = (1.0, 0.10, 0.70, 0.52), (1.0, 0.0, 0.0, 0.84)
    twill = 0.0035 * wave(32 * (x + y))                              # on 5.4 cm: a rib every 1.2 mm
    pattern(out, "cwp_silk_rib", np.zeros((N, N)), (0.010 * wave(6 * (x + y)) + twill, 5.4), silk)
    s = (x + y) % 1                                                  # one repeat of stripes: 3.8 cm
    line = lambda at, half: 1 - soft(half - 0.006, half + 0.006, np.abs((s - at + 0.5) % 1 - 0.5))
    pattern(out, "cwp_silk_club", np.maximum(line(0.40, 0.040), line(0.54, 0.020)), (twill, 5.4), silk)
    pattern(out, "cwp_silk_bands", np.maximum(line(0.25, 0.130), 0.6 * line(0.75, 0.018)), (twill, 5.4), silk)
    g = 5
    dot = np.zeros((N, N))
    for o in (0.0, 0.5):
        dot = np.maximum(dot, 1 - soft(0.105, 0.145, np.hypot((x * g + o) % 1 - 0.5, (y * g + o) % 1 - 0.5)))
    pattern(out, "cwp_silk_dots", dot, (twill + 0.004 * dot, 5.4), silk)
    weave = 0.0016 * (wave(64 * x) + wave(64 * y))
    pattern(out, "cwp_cotton_poplin", np.zeros((N, N)), (weave, 5.4), cotton)
    pattern(out, "cwp_cotton_striped", 0.75 * (1 - soft(0.10, 0.16, np.abs((x * 12) % 1 - 0.5))), (weave, 5.4), cotton)


def palette(path, suit):
    """16 colours wide, one row for each combination, plain 32-bit like the game's."""
    weave, shade, wool, figure = SUITS[suit]
    rows = []
    for i, w in enumerate(WORN[suit].split()):
        tie, tie2, shirt = OUTFITS[w]
        k = 1 + 0.10 * np.sin(2.4 * i + len(suit))                   # no two bolts are dyed quite alike
        c = np.ones((16, 3))
        c[0:4] = gam(lin(wool) * k / (lin(WOOL) * shade))
        if figure:
            c[1] = gam(lin(figure) * k / (lin(WOOL) * shade))
        c[4:8] = gam(lin(tie) / lin(SILK))
        c[5] = gam(lin(tie2) / lin(SILK))
        c[8:12] = shirt
        c[9] = STRIPE
        rows.append(c)
    a = (np.array(rows) * 255 + 0.5).astype(np.uint8)
    h, w = a.shape[:2]
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0x100F, h, w, w * 4, 1, 1) + struct.pack("<8I", 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    head += struct.pack("<5I", 0x1000, 0, 0, 0, 0)
    path.write_bytes(head + np.concatenate([a[..., ::-1], np.full((h, w, 1), 255, np.uint8)], -1).tobytes())


def text():
    t = "# Cloth, tie and shirt of the suits in gfx/models/portraits/cwp_clothes. Written by tools/3d/clothes/dyes.py.\n"
    t += "# r = wool, g = tie, b = shirt; one row of the palette is one combination of all three.\n"
    game = {n: ["gfx/portraits/accessory_variations/textures/patterns/" + p] * 3 for n, p in WEAVES.items()}
    own = {n: [f"{FOLDER}/cwp_{f}" for f in files] for n, files in OWN.items()}
    for n, (a, b, c) in {**game, **own}.items():
        t += f'\npattern_textures = {{\n\tname = "{n}"\n\tcolormask = "{a}_masks.dds"\n\tnormal = "{b}_normal.dds"\n\tproperties = "{c}_properties.dds"\n}}\n'
    for name, scale in (("cwp_wool_layout", 0.25), ("cwp_tie_layout", 0.1)):
        t += f'\npattern_layout = {{\n\tname = "{name}"\n\tscale = {{ min = {scale} max = {scale} }}\n\trotation = {{ min = 0 max = 0 }}\n\toffset = {{ x = {{ min = 0 max = 0 }} y = {{ min = 0 max = 0 }} }}\n}}\n'
    for suit, (weave, *_) in SUITS.items():
        t += f'\nvariation = {{\n\tname = "cwp_suit_{suit}"\n'
        for tie, shirt, often in SETS:
            t += f'\n\tpattern = {{\n\t\tweight = {often}\n\n\t\tr = {{ textures = "{weave}" layout = "cwp_wool_layout" }}\n\t\tg = {{ textures = "cwp_silk_{tie}" layout = "cwp_tie_layout" }}\n'
            t += f'\t\tb = {{ textures = "cwp_cotton_{shirt}" layout = "cwp_tie_layout" }}\n\t\ta = {{ textures = "cwp_cotton_poplin" layout = "cwp_tie_layout" }}\n\t}}\n'
        t += f'\n\tcolor_palette = {{ weight = 1 texture = "{FOLDER}/cwp_suit_{suit}_palette.dds" }}\n}}\n'
    return t


if __name__ == "__main__":
    root = Path(sys.argv[1])
    patterns(root / FOLDER)
    for suit in SUITS:
        palette(root / FOLDER / ("cwp_suit_%s_palette.dds" % suit), suit)
    p = root / "gfx/portraits/accessory_variations/cwp_clothes.txt"
    p.parent.mkdir(exist_ok=True)
    p.write_text(text(), encoding="utf-8-sig", newline="\n")
