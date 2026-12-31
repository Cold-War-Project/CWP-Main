"""Cloth, tie and shirt colours that differ from character to character: patterns for silk and shirting, a colour palette
for each suit and the accessory variations that tie them together.
Step 7:  python3 dyes.py MOD_ROOT

The masks texture of the suit says what is what: red = wool, green = tie, blue = shirt, alpha = a white handkerchief if
there is one. A character gets one row of the palette for all of them at once, so every row is a combination that goes
together. Columns of a row: 0-3 the wool's colours, 4-7 the tie's, 8-11 the shirt's: ground, figure, (unused), a second
figure in the last. All weaves are our own but the striped one and the herringbone, which are the game's textures, named by path.
"""
import threads  # before numpy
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
             brown=("cwp_wool_herringbone", 0.49, (0.215, 0.178, 0.145), (0.272, 0.226, 0.182)),
             # of the narrow suit
             narrow_charcoal=("cwp_wool_worsted", NAP, (0.180, 0.182, 0.192), None),
             narrow_midnight=("cwp_wool_worsted", NAP, (0.088, 0.098, 0.145), None),
             narrow_sharkskin=("cwp_wool_sharkskin", NAP, (0.385, 0.392, 0.408), (0.185, 0.190, 0.205)),
             narrow_light_grey=("cwp_wool_worsted", NAP, (0.395, 0.402, 0.410), None),
             narrow_black=("cwp_wool_worsted", NAP, (0.092, 0.092, 0.097), None),
             narrow_glen_check=("cwp_wool_glen", NAP, (0.345, 0.348, 0.352), (0.170, 0.175, 0.188)),
             # of the wide suit
             wide_brown=("cwp_wool_worsted", NAP, (0.250, 0.186, 0.140), None),
             wide_tan=("cwp_wool_worsted", NAP, (0.470, 0.398, 0.305), None),
             wide_mid_blue=("cwp_wool_shadow", NAP, (0.168, 0.196, 0.258), (0.194, 0.224, 0.288)),
             wide_bottle_green=("cwp_wool_worsted", NAP, (0.120, 0.172, 0.142), None),
             wide_grey_check=("cwp_wool_plaid", NAP, (0.390, 0.392, 0.395), (0.205, 0.208, 0.220), (0.215, 0.265, 0.360)),
             wide_dark_grey=("cwp_wool_worsted", NAP, (0.232, 0.235, 0.244), None))
# Shirts. In the light of a portrait a sunlit shirt is over-exposed: a cream or a pale blue as one would dye it is as white as white there. These
# are deep enough to keep their colour, and have little green in them, or the light would make them lemon and turquoise.
WHITE, CREAM, BLUE = (1, 1, 0.985), (0.91, 0.815, 0.69), (0.62, 0.72, 0.90)
STRIPE, SAND, SKY, MARINE = (0.52, 0.63, 0.80), (0.68, 0.53, 0.36), (0.46, 0.58, 0.77), (0.25, 0.40, 0.66)      # their stripes: on white, on cream, on pale blue; on the wide suit's white
# tie, its figure, shirt; if there are any: the tie's second figure, the shirt's stripes
OUTFITS = dict(burgundy=((0.290, 0.085, 0.110), (0.58, 0.50, 0.38), WHITE), navy=((0.105, 0.130, 0.225), (0.50, 0.53, 0.58), WHITE),
               green=((0.105, 0.185, 0.140), (0.54, 0.47, 0.29), CREAM), steel=((0.255, 0.310, 0.390), (0.13, 0.16, 0.25), WHITE),
               red=((0.400, 0.110, 0.115), (0.14, 0.16, 0.26), BLUE), brown=((0.270, 0.185, 0.130), (0.56, 0.48, 0.36), CREAM),
               silver=((0.450, 0.458, 0.475), (0.20, 0.22, 0.27), WHITE), black=((0.105, 0.105, 0.115), (0.40, 0.40, 0.42), WHITE),
               plum=((0.235, 0.130, 0.200), (0.48, 0.46, 0.50), WHITE), ochre=((0.450, 0.350, 0.190), (0.20, 0.15, 0.11), BLUE),
               # the darker ones of the narrow suit
               ink=((0.080, 0.095, 0.155), (0.33, 0.37, 0.46), WHITE), jet=((0.082, 0.082, 0.090), (0.36, 0.36, 0.38), WHITE),
               slate=((0.165, 0.172, 0.190), (0.42, 0.43, 0.46), WHITE), wine=((0.195, 0.062, 0.082), (0.44, 0.37, 0.34), WHITE),
               fir=((0.080, 0.130, 0.105), (0.38, 0.37, 0.27), WHITE), smoke=((0.225, 0.260, 0.315), (0.10, 0.12, 0.19), WHITE),
               tobacco=((0.190, 0.135, 0.100), (0.42, 0.35, 0.26), BLUE), ink_on_blue=((0.080, 0.095, 0.155), (0.38, 0.33, 0.27), BLUE),
               pewter=((0.345, 0.350, 0.365), (0.15, 0.16, 0.20), WHITE), wine_on_blue=((0.195, 0.062, 0.082), (0.30, 0.34, 0.44), BLUE),
               # of the wide suit: each in three colours
               maroon=((0.228, 0.060, 0.080), (0.085, 0.100, 0.190), WHITE, (0.64, 0.58, 0.45), MARINE), midnight=((0.085, 0.105, 0.200), (0.330, 0.095, 0.120), WHITE, (0.58, 0.61, 0.67), MARINE),
               rust=((0.268, 0.122, 0.078), (0.150, 0.095, 0.075), CREAM, (0.72, 0.60, 0.41), SAND), cocoa=((0.205, 0.130, 0.090), (0.345, 0.200, 0.115), CREAM, (0.70, 0.60, 0.42), SAND),
               amber=((0.312, 0.228, 0.112), (0.215, 0.125, 0.075), CREAM, (0.78, 0.70, 0.52), SAND), pine=((0.075, 0.155, 0.110), (0.380, 0.305, 0.150), CREAM, (0.66, 0.63, 0.49), SAND),
               tin=((0.330, 0.338, 0.356), (0.110, 0.130, 0.230), WHITE, (0.300, 0.085, 0.110), MARINE), azure=((0.112, 0.150, 0.238), (0.070, 0.085, 0.165), WHITE, (0.56, 0.64, 0.77), MARINE),
               grape=((0.220, 0.095, 0.165), (0.075, 0.075, 0.125), WHITE, (0.60, 0.52, 0.58), MARINE), coal=((0.090, 0.090, 0.098), (0.290, 0.295, 0.310), WHITE, (0.60, 0.60, 0.62), MARINE),
               crimson=((0.305, 0.070, 0.085), (0.080, 0.095, 0.180), BLUE, (0.66, 0.66, 0.68), SKY))
SHIRTS = dict(white=(WHITE, MARINE), cream=(CREAM, SAND), blue=(BLUE, SKY))      # in WORN, "maroon/cream" is that outfit with another shirt
WORN = dict(navy="burgundy navy steel red silver burgundy plum ochre", charcoal="burgundy navy steel red silver black plum green",
            grey_pinstripe="burgundy navy steel red silver black plum navy", mid_grey="burgundy navy green red black steel plum brown",
            brown="burgundy navy green ochre brown black green red",
            narrow_charcoal="ink jet wine slate smoke ink_on_blue fir pewter", narrow_midnight="ink wine jet smoke pewter ink_on_blue slate wine_on_blue",
            narrow_sharkskin="jet ink wine slate fir ink_on_blue jet wine_on_blue", narrow_light_grey="ink jet wine tobacco fir ink_on_blue slate wine_on_blue",
            narrow_black="jet slate ink wine pewter jet smoke slate", narrow_glen_check="ink jet wine fir tobacco ink_on_blue slate jet",
            wide_brown="rust cocoa amber midnight/blue maroon/cream pine cocoa/white amber/white", wide_tan="cocoa midnight/blue rust maroon/white pine cocoa/white azure rust/white",
            wide_mid_blue="maroon midnight tin crimson azure/blue maroon/blue grape tin", wide_bottle_green="pine amber cocoa maroon/cream coal pine/white rust amber/white",
            wide_grey_check="maroon midnight coal azure/blue crimson grape pine/white midnight/blue", wide_dark_grey="midnight maroon coal tin azure crimson/white grape cocoa/white")
# pattern of the tie, of the shirt, how often
SETS = [("rib", "poplin", 4), ("club", "poplin", 3), ("bands", "poplin", 2), ("dots", "poplin", 2), ("dots", "striped", 1), ("rib", "striped", 2)]
NARROW = [("rib", "poplin", 3), ("knit", "poplin", 3), ("fine", "poplin", 3), ("neat", "poplin", 2)]
WIDE = [("broad", "poplin", 4), ("paisley", "poplin", 3), ("rib", "poplin", 3), ("rib", "soft", 2)]


def soft(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# our own patterns: files (colormask, normal, properties). What two of them have in common is there once
OWN = dict(cwp_wool_worsted=("silk_rib", "wool_worsted", "wool_worsted"), cwp_silk_rib=("silk_rib",) * 3, cwp_silk_club=("silk_club", "silk_club", "silk_rib"),
           cwp_silk_bands=("silk_bands", "silk_club", "silk_rib"), cwp_silk_dots=("silk_dots", "silk_dots", "silk_rib"),
           cwp_cotton_poplin=("silk_rib", "cotton_poplin", "cotton_poplin"), cwp_cotton_striped=("cotton_striped", "cotton_poplin", "cotton_poplin"),
           cwp_wool_sharkskin=("wool_sharkskin",) * 3, cwp_wool_glen=("wool_glen", "wool_worsted", "wool_worsted"), cwp_silk_fine=("silk_fine", "silk_club", "silk_rib"),
           cwp_silk_neat=("silk_neat", "silk_club", "silk_rib"), cwp_silk_knit=("silk_rib", "silk_knit", "silk_knit"),
           cwp_wool_shadow=("wool_shadow", "wool_worsted", "wool_worsted"), cwp_wool_plaid=("wool_plaid", "wool_worsted", "wool_worsted"),
           cwp_silk_broad=("silk_broad", "silk_club", "silk_rib"), cwp_silk_paisley=("silk_paisley", "silk_paisley", "silk_rib"),
           cwp_cotton_soft=("cotton_soft", "cotton_poplin", "cotton_poplin"))


def pattern(out, name, figure, height, props, second=0):
    """masks: ground in red, figure in green, a second figure in alpha. height in cm on a tile of `size` cm. Writes the files
    that OWN asks for."""
    has = lambda i: any(name == "cwp_" + v[i] for v in OWN.values())
    if has(0):
        img = np.zeros((N, N, 4))
        img[..., 0], img[..., 1], img[..., 3] = 1, figure, second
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


def woven(warp, weft, yarn=2):
    """The dark yarn's share where dark and light yarns cross in a twill: over two, under two. warp, weft: which yarns of the
    tile are dark. yarn: its thickness in pixels (one is a quarter of a millimetre)."""
    i, j = np.arange(N // yarn)[None], np.arange(N // yarn)[:, None]
    dark = np.where((i + j) % 4 < 2, np.resize(warp, N // yarn)[None], np.resize(weft, N // yarn)[:, None])
    return np.kron(dark, np.ones((yarn, yarn)))


def sharkskin(seed=6):
    """Dark and light yarns by turns both ways. From afar that is one grey; what makes it live is that no yarn is quite even,
    so long faint streaks run down and across."""
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(seed)
    f = lambda *s: (lambda a: a / a.std())(gaussian_filter(rng.standard_normal((N, N)), s, mode="wrap"))
    return np.clip(woven([1, 0], [1, 0]) + 0.10 * f(60, 1.2) + 0.07 * f(1.2, 40) + 0.05 * f(6, 6), 0, 1)


def glen():
    """A small glen check: fours and twos by turns, 3.4 cm from check to check."""
    line = [1, 1, 1, 1, 0, 0, 0, 0] * 4 + [1, 1, 0, 0] * 8
    return woven(line, line)


def plaid():
    """A large glen check, 6.8 cm from check to check, and over it a fine line in a colour of its own both ways."""
    line = [1, 1, 1, 1, 0, 0, 0, 0] * 8 + [1, 1, 0, 0] * 16
    over = np.resize([1 if i in (95, 96) else 0 for i in range(128)], N // 2)
    return woven(line, line), np.kron(np.maximum(over[None], over[:, None]), np.ones((2, 2)))


def paisley():
    """Drops with a bent tip and a double border, every other one the other way up, and small flowers between them: figure,
    second figure."""
    from scipy.interpolate import CubicSpline
    y, x = np.meshgrid(*[(np.arange(N) + 0.5) / N * 5.4] * 2, indexing="ij")      # cm
    line = lambda a, b, d: 1 - soft(b - 0.02, b + 0.02, np.abs(d - a))
    fig, sec = np.zeros((N, N)), np.zeros((N, N))
    drop = np.array([(0, -1.35), (0.55, -1.22), (0.88, -0.80), (0.95, -0.25), (0.78, 0.30), (0.52, 0.72), (0.46, 1.04), (0.66, 1.16), (0.92, 1.00), (0.86, 1.36),
                     (0.46, 1.60), (-0.04, 1.44), (-0.45, 1.02), (-0.78, 0.45), (-0.95, -0.15), (-0.92, -0.70), (-0.58, -1.18), (0, -1.35)])
    k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(drop, axis=0), axis=1) ** 0.5)]
    drop = CubicSpline(k, drop, bc_type="periodic")(np.linspace(0, k[-1], 161))
    flower = lambda u, v, r, n: 1 - soft(-0.02, 0.02, np.hypot(u, v) - r * (0.72 + 0.28 * np.cos(n * np.arctan2(v, u))))
    for at, way in (((1.35, 1.50), 1), ((4.05, 4.20), -1)):
        u, v = ((x - at[0] + 2.7) % 5.4 - 2.7) * way, -((y - at[1] + 2.7) % 5.4 - 2.7) * way
        d, inside = np.full((N, N), 1e9), np.zeros((N, N), bool)
        for a, b in zip(drop[:-1], drop[1:]):
            e = b - a
            k = np.clip(((u - a[0]) * e[0] + (v - a[1]) * e[1]) / (e @ e), 0, 1)
            d = np.minimum(d, np.hypot(u - a[0] - k * e[0], v - a[1] - k * e[1]))
            inside ^= ((a[1] > v) != (b[1] > v)) & (u < a[0] + (v - a[1]) * e[0] / (e[1] if abs(e[1]) > 1e-12 else 1e-12))
        d = np.where(inside, d, -d)                                  # cm inside the drop's outline
        beads = np.abs((np.arctan2(v + 0.2, u) * 17 / np.pi) % 2 - 1)      # a row of them round the drop
        fig = np.max([fig, line(0.06, 0.06, d), soft(0.31, 0.35, d), line(-0.17, 0.06, d) * soft(0.40, 0.55, beads)], 0)
        core = (d > 0.36) * 1.0
        sec = np.max([sec, line(0.215, 0.055, d), core * flower(u, v + 0.45, 0.34, 6), core * flower(u + 0.02, v - 0.22, 0.13, 1), core * flower(u + 0.02, v - 0.58, 0.09, 1)], 0)
    for at in ((4.05, 1.35), (1.35, 4.05)):
        u, v = (x - at[0] + 2.7) % 5.4 - 2.7, (y - at[1] + 2.7) % 5.4 - 2.7
        fig = np.maximum(fig, flower(u, v, 0.46, 8))
        sec = np.maximum(sec, flower(u, v, 0.15, 1))
    return fig, sec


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
    # the narrow suit's: a pair of fine stripes every 1.3 cm, tiny open squares, knitted silk with its rows of loops
    s = 3 * (x + y) % 1
    pattern(out, "cwp_silk_fine", np.maximum(0.8 * line(0.40, 0.050), 0.6 * line(0.60, 0.030)), (twill, 5.4), silk)
    neat = np.zeros((N, N))
    for o in (0.0, 0.5):
        r = np.abs((x * 5 + o) % 1 - 0.5) + np.abs((y * 5 + o) % 1 - 0.5)
        neat = np.maximum(neat, (1 - soft(0.115, 0.145, r)) * soft(0.035, 0.065, r))
    pattern(out, "cwp_silk_neat", neat, (twill, 5.4), silk)
    loops = wave(22 * y + 0.16 * np.cos(2 * np.pi * 26 * x)) * (0.75 + 0.25 * wave(26 * x))
    matt = np.stack([0.80 + 0.20 * loops, np.full((N, N), 0.06), np.full((N, N), 0.35), np.full((N, N), 0.74)], -1)
    pattern(out, "cwp_silk_knit", None, (0.016 * loops, 5.4), matt)
    pattern(out, "cwp_wool_glen", glen(), None, None)
    shiny = props.copy()                                             # hard-twisted yarns with mohair in them: hardly any nap, a faint sheen
    shiny[..., 1], shiny[..., 2], shiny[..., 3] = 0.10, 0.20, 0.60 + (props[..., 3] - 0.80)
    pattern(out, "cwp_wool_sharkskin", sharkskin(), (0.4 * h, size), shiny)
    weave = 0.0016 * (wave(64 * x) + wave(64 * y))
    pattern(out, "cwp_cotton_poplin", np.zeros((N, N)), (weave, 5.4), cotton)
    pattern(out, "cwp_cotton_striped", 0.75 * (1 - soft(0.10, 0.16, np.abs((x * 12) % 1 - 0.5))), (weave, 5.4), cotton)
    # the wide suit's: stripes in the wool's own colour, a large check; broad stripes edged with fine ones, paisley; soft stripes for shirts
    pattern(out, "cwp_wool_shadow", 1 - soft(0.06, 0.12, np.abs((x * 12) % 1 - 0.5)), None, None)
    check, over = plaid()
    pattern(out, "cwp_wool_plaid", check, None, None, 0.8 * over)
    s = (x + y) % 1
    pattern(out, "cwp_silk_broad", line(0.30, 0.150), (twill, 5.4), silk, np.maximum(line(0.095, 0.018), line(0.505, 0.018)))
    fig, sec = paisley()
    pattern(out, "cwp_silk_paisley", fig, (twill + 0.004 * np.maximum(fig, sec), 5.4), silk, sec)
    pattern(out, "cwp_cotton_soft", 0.65 * (1 - soft(0.05, 0.25, np.abs((x * 8) % 1 - 0.5))), (weave, 5.4), cotton)


def palette(path, suit):
    """16 colours wide, one row for each combination, plain 32-bit like the game's."""
    weave, shade, wool, figure, *second = SUITS[suit]
    rows = []
    for i, w in enumerate(WORN[suit].split()):
        w, _, other = w.partition("/")
        tie, tie2, shirt, *more = OUTFITS[w]
        k = 1 + 0.10 * np.sin(2.4 * i + len(suit))                   # no two bolts are dyed quite alike
        c = np.ones((16, 3))
        c[0:4] = gam(lin(wool) * k / (lin(WOOL) * shade))
        if figure:
            c[1] = gam(lin(figure) * k / (lin(WOOL) * shade))
        if second:
            c[3] = gam(lin(second[0]) * k / (lin(WOOL) * shade))
        c[4:8] = gam(lin(tie) / lin(SILK))
        c[5] = gam(lin(tie2) / lin(SILK))
        c[8:12] = shirt
        c[9] = {CREAM: SAND, BLUE: SKY}.get(shirt, STRIPE)
        if more:
            c[7], c[9] = gam(lin(more[0]) / lin(SILK)), more[1]
        if other:
            c[8:12] = SHIRTS[other][0]
            c[9] = SHIRTS[other][1]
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
        for tie, shirt, often in dict(narrow=NARROW, wide=WIDE).get(suit.split("_")[0], SETS):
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
