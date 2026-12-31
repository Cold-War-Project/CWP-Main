"""The cloths of the woman's suit and the blouses that go with them, in files of its own: three patterns that the men do not have, a
palette for each cloth and the accessory variations.
Step 7:  python3 run.py womans_suit dyes MOD_ROOT

As in the common dyes.py one row of a palette is one combination. The tie's slot stays empty: her mask has none.
"""
import sys
from pathlib import Path

import numpy as np

from hers import hers

hers(globals(), main=False)

NAMES = "cwp_womans_"                                                # our own names even for shared textures, so that no file depends on another
# weave: its files (colormask, normal, properties); the plain ones are the men's
_MEN = FOLDER + "/cwp_"
WEAVES = dict(worsted=(_MEN + "silk_rib", _MEN + "wool_worsted", _MEN + "wool_worsted"), flannel=(FOLDER + "/cwp_womans_flannel",) * 3, tweed=(FOLDER + "/cwp_womans_tweed",) * 3,
              poplin=(_MEN + "silk_rib", _MEN + "cotton_poplin", _MEN + "cotton_poplin"), striped=(_MEN + "cotton_striped", _MEN + "cotton_poplin", _MEN + "cotton_poplin"),
              dotted=(FOLDER + "/cwp_womans_dotted", _MEN + "cotton_poplin", _MEN + "cotton_poplin"))
OWN = dict(flannel=("womans_flannel",) * 3, tweed=("womans_tweed",) * 3, dotted=("womans_dotted", "cotton_poplin", "cotton_poplin"))
# cloth: weave, its own mean shading, colour of the wool, then of its figures; all as they shall look
SUITS = dict(navy=("worsted", NAP, (0.104, 0.120, 0.172)),
             charcoal=("worsted", NAP, (0.195, 0.196, 0.206)),
             grey_flannel=("flannel", NAP, (0.292, 0.296, 0.306), (0.352, 0.355, 0.362)),
             bottle_green=("worsted", NAP, (0.074, 0.128, 0.104)),
             tweed=("tweed", NAP, (0.128, 0.100, 0.082), (0.335, 0.278, 0.212), (0.420, 0.190, 0.095), (0.170, 0.275, 0.235)),
             wine=("worsted", NAP, (0.228, 0.076, 0.100)))
# blouse and its figure (stripes or dots)
BLOUSES = dict(white=((1, 1, 0.985), (0.42, 0.50, 0.66)), white_red=((1, 1, 0.985), (0.62, 0.20, 0.22)), ivory=((0.985, 0.955, 0.875), (0.50, 0.38, 0.27)),
               cream=((0.965, 0.915, 0.790), (0.46, 0.28, 0.20)), sky=((0.790, 0.870, 0.955), (0.98, 0.98, 0.97)), blush=((0.965, 0.835, 0.805), (0.99, 0.97, 0.95)),
               grey=((0.800, 0.805, 0.815), (0.98, 0.98, 0.97)), primrose=((0.965, 0.915, 0.660), (0.99, 0.98, 0.93)), sea=((0.775, 0.875, 0.825), (0.98, 0.98, 0.96)))
WORN = dict(navy="white white_red sky ivory white blush white_red cream", charcoal="white blush ivory sky white primrose grey white_red",
            grey_flannel="white blush sky primrose white_red ivory sea white", bottle_green="ivory cream white primrose ivory white grey cream",
            tweed="ivory cream sea white cream sky ivory primrose", wine="white ivory grey blush cream white ivory grey")
SETS = [("poplin", 5), ("striped", 3), ("dotted", 2)]                # pattern of the blouse, how often; pale colours look white in the game's warm light, so figures carry the variety


def flannel(seed=8):
    """Milled wool: hardly a yarn to be seen under the nap, light and dark hairs mixed in every thread. Height, share of the
    lighter hair, properties."""
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(seed)
    f = lambda *s: (lambda a: a / a.std())(gaussian_filter(rng.standard_normal((N, N)), s, mode="wrap"))
    lean = lambda a: np.stack([np.roll(r, i) for i, r in enumerate(a)])
    h = 0.0050 * (0.25 * lean(f(3.2, 0.9)) + 0.6 * f(1.3, 1.3) + 1.2 * f(2.8, 2.8) + 0.4 * f(7.0, 7.0))
    hair = np.clip(0.42 + 0.17 * lean(f(4.5, 0.8)) + 0.10 * f(1.0, 1.0) + 0.03 * f(5.0, 5.0), 0, 1)        # nothing larger than a few hairs: from afar that looks like stains
    shade = np.clip(NAP + 0.026 * f(1.6, 1.6) + 0.006 * f(6.0, 6.0), 0, 1)
    return h, hair, np.stack([shade, np.zeros((N, N)), np.full((N, N), 0.02), 0.86 + 0.03 * f(2.0, 2.0)], -1)


def tweed(seed=11, yarn=4, stripe=16):
    """Homespun: yarns of a millimetre, light ones across dark ones in a herringbone that turns every 1.7 cm, none of them even,
    and knots of dyed wool spun in here and there. Height, share of the light yarn, both kinds of knots, properties."""
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(seed)
    f = lambda *s: (lambda a: a / a.std())(gaussian_filter(rng.standard_normal((N, N)), s, mode="wrap"))
    n = N // yarn
    i, j = np.arange(n)[None], np.arange(n)[:, None]
    turn = (i // stripe) % 2
    up = ((np.where(turn, -i, i) + 2 * turn + j) % 4 < 2).astype(float)       # two over, two under: here the light yarn, which runs down, lies on top
    big = np.kron(up, np.ones((yarn, yarn)))
    y, x = np.meshgrid(*[np.arange(N)] * 2, indexing="ij")
    across = np.where(big > 0.5, x, y) % yarn
    round_ = np.sin(np.pi * (across + 0.5) / yarn)                             # each yarn is round
    soft_ = lambda a, s: gaussian_filter(a, s, mode="wrap")
    uneven = np.where(big > 0.5, f(14, 1.4), f(1.4, 14))
    side = np.kron(turn + 0 * j, np.ones((yarn, yarn))) - 0.5                 # from afar one slant looks lighter than the other
    light = np.clip(0.06 + 0.84 * soft_(big, 0.8) + 0.12 * soft_(side, 3) + 0.10 * uneven + 0.05 * f(1, 1) + 0.015 * f(24, 24), 0, 1)
    knots = np.zeros((2, N, N))
    for k in range(190):
        cy, cx = rng.uniform(0, N, 2)
        long, wide = rng.uniform(3.5, 9.0), rng.uniform(1.3, 2.3)
        dy, dx = (y - cy + N / 2) % N - N / 2, (x - cx + N / 2) % N - N / 2
        if big[int(cy), int(cx)] < 0.5:
            dy, dx = dx, dy
        a = np.exp(-((dy / long) ** 2 + (dx / wide) ** 2) ** 2)
        knots[k % 2] = np.maximum(knots[k % 2], a * rng.uniform(0.55, 1.0))
    h = 0.016 * soft_(round_, 0.7) + 0.004 * uneven + 0.0035 * f(1.2, 1.2) + 0.014 * soft_(knots.max(0), 0.8)
    shade = np.clip(NAP + 0.16 * (soft_(round_, 0.6) - round_.mean()) + 0.03 * f(1.5, 1.5) + 0.005 * f(9, 9), 0, 1)
    return h, light, knots, np.stack([shade, np.zeros((N, N)), np.full((N, N), 0.02), np.clip(0.88 + 0.03 * f(2, 2), 0, 1)], -1)


def patterns(out):
    out.mkdir(parents=True, exist_ok=True)
    h, hair, props = flannel()
    pattern(out, "cwp_womans_flannel", hair, (h, 13.5), props)
    h, light, knots, props = tweed()
    pattern(out, "cwp_womans_tweed", light, (h, 13.5), props)
    dds.save(str(out / "cwp_womans_tweed_masks.dds"), np.stack([np.ones((N, N)), light, *knots], -1) * 255, "DXT5")      # four colours, not two
    y, x = np.meshgrid(*[(np.arange(N) + 0.5) / N] * 2, indexing="ij")
    dot = np.zeros((N, N))
    for o in (0.0, 0.5):                                             # dots of 4 mm on 5.4 cm of cloth, 1.35 cm from one to the next
        dot = np.maximum(dot, 1 - soft(0.13, 0.17, np.hypot((x * 4 + o) % 1 - 0.5, (y * 4 + o) % 1 - 0.5)))
    pattern(out, "cwp_womans_dotted", dot, None, None)


def rows(suit):
    weave, shade, wool, *figures = SUITS[suit]
    out = []
    for i, w in enumerate(WORN[suit].split()):
        ground, ink = BLOUSES[w]
        k = 1 + 0.10 * np.sin(2.4 * i + len(suit))                   # no two bolts are dyed quite alike
        c = np.ones((16, 3))
        c[0:4] = gam(lin(wool) * k / (lin(WOOL) * shade))
        for n, figure in enumerate(figures):
            c[1 + n] = gam(lin(figure) * k / (lin(WOOL) * shade))
        c[8:12] = ground
        c[9] = ink
        out.append(c)
    return np.array(out)


def palette(path, suit):
    """16 colours wide, one row for each combination, plain 32-bit like the game's."""
    a = (np.clip(rows(suit), 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w = a.shape[:2]
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0x100F, h, w, w * 4, 1, 1) + struct.pack("<8I", 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    path.write_bytes(head + struct.pack("<5I", 0x1000, 0, 0, 0, 0) + np.concatenate([a[..., ::-1], np.full((h, w, 1), 255, np.uint8)], -1).tobytes())


def text():
    t = "# Cloth and blouse of the woman's tailored suit in gfx/models/portraits/cwp_clothes. Written by tools/3d/clothes/womans_suit/dyes.py.\n"
    t += "# r = wool, b = blouse (g and a are not used); one row of the palette is one combination of both.\n"
    for n, files in WEAVES.items():
        a, b, c = files
        t += f'\npattern_textures = {{\n\tname = "{NAMES}{n}"\n\tcolormask = "{a}_masks.dds"\n\tnormal = "{b}_normal.dds"\n\tproperties = "{c}_properties.dds"\n}}\n'
    for name, scale in (("wool_layout", 0.25), ("blouse_layout", 0.1)):
        t += f'\npattern_layout = {{\n\tname = "{NAMES}{name}"\n\tscale = {{ min = {scale} max = {scale} }}\n\trotation = {{ min = 0 max = 0 }}\n\toffset = {{ x = {{ min = 0 max = 0 }} y = {{ min = 0 max = 0 }} }}\n}}\n'
    slot = lambda s, weave, layout: f'\t\t{s} = {{ textures = "{NAMES}{weave}" layout = "{NAMES}{layout}_layout" }}\n'
    for suit, (weave, *_) in SUITS.items():
        t += f'\nvariation = {{\n\tname = "cwp_womans_suit_{suit}"\n'
        for shirt, often in SETS:
            t += f"\n\tpattern = {{\n\t\tweight = {often}\n\n" + slot("r", weave, "wool") + slot("g", "poplin", "blouse") + slot("b", shirt, "blouse") + slot("a", "poplin", "blouse") + "\t}\n"
        t += f'\n\tcolor_palette = {{ weight = 1 texture = "{FOLDER}/cwp_womans_suit_{suit}_palette.dds" }}\n}}\n'
    return t


if __name__ == "__main__":
    root = Path(sys.argv[1])
    patterns(root / FOLDER)
    for suit in SUITS:
        palette(root / FOLDER / ("cwp_womans_suit_%s_palette.dds" % suit), suit)
    p = root / "gfx/portraits/accessory_variations/cwp_womans_suit.txt"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text(), encoding="utf-8-sig", newline="\n")
