"""The three-piece suit's textures: the suit's step with the seams of this cut, a jacket that stands open with two empty buttonholes, a back without a
vent whose folds are painted, and the waistcoat: its stitched edges, six buttonholes, four pockets and the darts. Step 6."""
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

import vest
from form import BUTTONS, border
from garment import common

OPEN = dict(tie_blade=0.45, shirt_front=0.55, vest_l=0.50, vest_r=0.50)      # how much of the sky's shade is left there
COARSE = 4                                                           # from this level of the mask on
LAPEL_HOLE = (12.2, 133.4), (10.3, 133.9)                           # in the lapel, along its upper edge; its eye lies towards the outer one
VEST_DART = (9.2, 110.6), (8.9, 104.0), (9.0, 99.6)                 # from the upper pocket down into the lower one

# How much of the light from above is painted on the large forms of the trunk, 2 to 6 cm wide. The real light does that as well, but the game's own coats
# have it painted, and without it a plain front looks empty beside them. (As on the Zhongshan suit.)
FORM = 0.36
MOST = 0.42                                                          # so much lighter at most: beside the armpit and on the upper arm steep folds shone as if wet

common(globals(), DART=((12.4, 122.6), (12.2, 108.0), (12.6, 93.5)), LAPEL_HOLE=LAPEL_HOLE, INSIDE=(0, 0), SOFT=0.26,
       DRAWN=dict(fine=2.4, relief=2.75, close=1.1, held=0.45, deepest=0.50),      # the sleeves' folds are deep enough to bear more paint
       PLAIN=[((9.2, 79, -0.5), (11.0, 46, 1.4), 5.7, 4.8), ((-9.2, 79, -0.5), (-11.0, 46, 1.4), 5.7, 4.8), ((-4.5, 91, -1), (4.5, 91, -1), 7.2, 7.2),
              ((0, 97, -3.6), (0, 122, -4.2), 8.6, 9.6), ((0, 134, -1.5), (0, 156, -4.6), 5.2, 5.4), ((0, 164, -4), (0, 171, -3), 8.4, 8.2)],
       lines=[
    # the edge hangs straight from the break on, and is stitched from the lapel to the hem
    ("        P.stitches(f, line([r0 + 0.52 * nl, r0], c0, 120), 0.5)\n", "        P.stitches(f, line([r0 + 0.66 * nl, r0], c0, 120), 0.5)\n"),
    # the seam in the back goes through to the hem
    (("    P.groove(b, line([r0 + 0.30 * nl, up + nu], mid), 0.09, 0.05, 0.32)\n", "    d, u, _ = b.line(line(r0, [0, wide], 120))\n"),
     "    P.groove(b, line([r0, up + nu], mid), 0.09, 0.05, 0.32)\n"),
    (("    from form import BUTTON_Y, swing\n", '    for name in ("button_0", "button_1"):\n'),
     "    f = P.sheet['front_l']\n"
     "    for inside, y in BUTTONS:\n"
     "        x = float(border(y))\n"
     "        buttonhole(P, f, f.at_xyz(x + 1.35, y), f.at_xyz(x + 3.65, y - 0.05))\n"
     "    for tag, s in (('l', 1),):\n"
     "        f = P.sheet['lapel_' + tag]\n"
     "        buttonhole(P, f, *(f.at_xyz(x * s, y) for x, y in LAPEL_HOLE))\n"),
    ('    for name in ("button_0", "button_1"):\n        holes(P, P.sheet[name])\n',
     '    for i in range(2):\n        holes(P, P.sheet["button_%d" % i])\n    for i in range(6):\n        holes(P, P.sheet["vest_button_%d" % i], vest.R_BUTTON)\n    for tag in "lr":\n        waistcoat(P, P.sheet["vest_" + tag])\n    drape(P, P.sheet["back"])\n    for tag in "lr":\n        drape(P, P.sheet["front_" + tag], 0.42, 0.08, 0.12, 0.44)\n'),
    # deeper shade than on the other lounge suits, as on the game's own coats, with a wide soft part along the seams, and violet in the depth
    ("    shade = (0.16 + 0.84 * far ** 1.25) * (0.42 + 0.58 * near ** 1.1) * (1 - 0.42 * np.clip(valley, 0, 1)) * (1 + 0.10 * crown) * (1 + 0.42 * lit) * (1 - inner) * dark * hand\n",
     "    hand = hand + 0.018 * noise(tx, rng, 75 * px)\n"
     "    form = np.where(trunk, (tx.level(N, 34 * px) - tx.level(N, 110 * px)) @ unit(np.array([0, 0.85, -0.50])), 0)\n"
     "    hand = hand * (1 + FORM * np.tanh(form / 0.35))\n"
     "    lit = np.where(lit > 0, MOST * np.tanh(lit / MOST), lit)\n"
     "    shade = (0.13 + 0.87 * far ** 1.35) * (0.37 + 0.63 * near ** 1.25) * (1 - np.where(trunk, 0.56, 0.46) * np.clip(valley, 0, 1)) * (1 + 0.12 * crown) * (1 + np.where(trunk, 0.66, 0.45) * lit)\n"
     "    shade = shade * (1 - inner) * (1 - np.clip(P.wide, 0, 0.5)) * dark * hand\n"),
    ("    col = v[:, None] * (1 + dusk * np.array([0.05, -0.05, 0.08]))\n", "    col = v[:, None] * (1 + dusk * np.array([0.06, -0.05, 0.11]))\n"),
    ("(1 - 0.7 * smooth(0.55, 0.85, far[m]))", "(1 - 0.35 * smooth(0.55, 0.85, far[m]))"),
    ("    c1, c2, c3 = (curvature(tx, N, k * px) for k in (1.2, 6, 20))\n", "    c1, c2, c3 = (beside(tx, curvature(tx, N, k * px)) for k in (1.2, 6, 20))\n"),
    # eight buttons make this front: on navy the common dark horn could not be told from the cloth
    ("    horn = (0.080 + 0.06 * ridge)[:, None] * np.array([1.06, 0.92, 0.82]) * (0.35 + 0.65 * near)[:, None] * dark[:, None]\n    horn = horn + (0.16 - horn)",
     "    horn = (0.120 + 0.13 * ridge)[:, None] * np.array([1.10, 0.90, 0.74]) * (0.35 + 0.65 * near)[:, None] * dark[:, None]\n    horn = horn + (0.24 - horn)"),
    # what one front of the waistcoat covers of the other comes out on a heavy man: no black there
    ("    # the trousers: a hard black edge under the jacket would stay where it is while both move, so its shadow is only faint\n",
     '    out = laps(tx, names, kind, V, T, coarse, out, ("vest_r",), ["vest_l"] + ["vest_button_%d" % i for i in range(5)])\n'
     "    # a button is stiff, the cloth under it is not: on a stout man its black came out all round the button\n"
     '    for front, some in (("front_r", ("button_0", "button_1")), ("vest_l", ["vest_button_%d" % i for i in range(5)]), ("vest_r", ("vest_button_5",))):\n'
     '        out = laps(tx, names, kind, V, T, coarse, out, (front,), some, 1.6, 0.25, 0.72)\n')])


def beside(tx, a):
    """Values a of the texels, those in slivers of triangles taken from the nearest one outside: a triangle one texel high does not know how long its
    surface is, and counted as a deep valley. An open front shows its edge, and had a row of black dashes down it."""
    p = tx.G["uv"][tx.G["tri"]] * tx.S
    e = p - p[:, [1, 2, 0]]
    high = np.abs(e[:, 0, 0] * e[:, 1, 1] - e[:, 0, 1] * e[:, 1, 0]) / np.linalg.norm(e, axis=2).max(1)
    im = tx.image(np.where(high[tx.t] < 2.5 * tx.S / 2048, np.nan, a), np.nan)
    return im[tuple(distance_transform_edt(np.isnan(im), return_indices=True)[1])][tx.y, tx.x]      # noqa: F821


def waistcoat(P, s):
    """Stitching, buttonholes, pockets and darts of one front of the waistcoat, by the places (s, y) that its points have."""
    p = s.p
    e, q = edges(s), on_grid(p.spot, np.clip(s.tx.rc[s.m] - [p.r0, p.c0], 0, None))      # noqa: F821
    P.stitches(s, e["first"], 0.5)                                   # noqa: F821
    P.stitches(s, np.r_[e["top"], e["bottom"]][:40], 0.5)            # noqa: F821
    near = lambda a, y: np.array(np.unravel_index(np.argmin(((p.spot - [a, y]) ** 2).sum(-1)), p.spot.shape[:2]), float) + [p.r0, p.c0]
    for a, y in vest.BUTTONS if p.side > 0 else ():
        x = -a if a < 0 else a                                       # the open one's hole lies as far from the middle as its button
        buttonhole(P, s, near(x - 0.25, y), near(x + 1.55, y))       # noqa: F821
    P.groove(s, np.array([near(a * p.side, y) for a, y in VEST_DART]), 0.08, 0.04, 0.26)
    # a welt is a narrow band sewn on over the pocket's mouth: it stands up by its thickness, its upper edge is open, its ends are stitched down
    inside, along, up = vest.welt(q)
    P.h[s.m] += 0.085 * smooth(-0.03, 0.10, inside)                  # noqa: F821
    low = smooth(0.5, 0.0, np.abs(up))                               # noqa: F821
    P.dark[s.m] += (0.26 + 0.14 * (1 - low)) * bump(np.clip(-inside, 0, None), 0.11) * (inside < 0.02)      # noqa: F821
    P.lit[s.m] += 0.16 * bump(inside - 0.09, 0.07)                   # noqa: F821
    P.h[s.m] -= 0.015 * bump(inside - 0.28, 0.07)                    # noqa: F821
    P.dark[s.m] += 0.07 * bump(inside - 0.28, 0.06)                  # noqa: F821
    drape(P, s, 0.38, 0.12, 0.16, 0.44)


def laps(tx, names, kind, V, T, coarse, out, below, above, reach=5.0, much=0.85, least=0):
    """The shade on what lies close under another piece's edge: most of it calculated without that piece, and never less light than `least` of what
    there were without it."""
    eased = lambda with_it, free: np.maximum((1 - much) * with_it + much * free, least * free)
    over = np.isin(names, above)
    pts = np.isin(names, below)[tx.piece]
    use = (kind < 0) | ~over[np.maximum(kind, 0)]
    pts[pts] = cKDTree(V[T[~use]].reshape(-1, 3)).query(tx.P[pts])[0] < reach      # noqa: F821
    few = pts & coarse
    out[0, few] = eased(out[0, few], light(tx.P[few], tx.N[few], V, T[use], at=(tx.x[few] // 2, tx.y[few] // 2)))      # noqa: F821
    out[1, pts] = eased(out[1, pts], light(tx.P[pts], tx.N[pts], V, T[use], 40, 0.25, 2.6, 0.04, (tx.x[pts], tx.y[pts])))      # noqa: F821
    return out


def drape(P, s, crease=0.20, hollow=0.14, above=0.17, deepest=0.32):
    """The back is seen in the shade, where no light draws its folds: they are painted as the game's coats have them, a thin light line on each ridge
    and the crease beside it, a broad hollow darker and a slope lighter or darker by how it leans. deepest: what all of it takes away at most. On the
    fronts less of it, because the light draws their folds well, and none along their edge."""
    p, c0 = s.p, s.p.c0 if s.p.name.startswith(("front", "vest")) else 0
    Q, N = (np.where(np.isfinite(a), a, 0)[p.r0:, c0:] for a in (p.P, p.n))
    Pu, Pv = np.gradient(Q, axis=1), np.gradient(Q, axis=0)
    u, v = (np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 0.02) for a in (Pu, Pv))
    spread = lambda a, cm: gaussian_filter(a, (cm / np.median(v), cm / np.median(u), 0)[:a.ndim], mode="nearest")      # noqa: F821
    bend = lambda n: (np.gradient(n, axis=1) * Pu / u ** 2 + np.gradient(n, axis=0) * Pv / v ** 2).sum(-1)
    soft = [unit(spread(N, cm)) for cm in (0.35, 1.3, 5.0)]          # noqa: F821  (the last one is the body's own round)
    fine = bend(soft[0])
    F = np.stack([fine - spread(fine, 0.8), bend(soft[1]) - bend(soft[2]), (soft[0] - soft[2]) @ unit(np.array([0, 0.80, 0.60]))], -1)      # noqa: F821
    F = on_grid(F, np.clip(s.tx.rc[s.m] - [p.r0, c0], 0, None))      # noqa: F821
    if c0:
        F = F * (smooth(0.8, 2.4, (s.tx.rc[s.m, 1] - c0) * np.median(u)) * smooth(0, 1.5, (s.tx.rc[s.m, 0] - p.r0) * np.median(v)))[:, None]      # noqa: F821
    print("the folds of %s: " % p.name + ", ".join("%s %s" % (k, np.round(np.percentile(a, (1, 5, 50, 95, 99)), 3)) for k, a in zip(("crease", "hollow", "slope"), F.T)))
    fine, wide, lean = np.tanh(F / [0.20, 0.12, 0.16]).T
    down = lambda a: np.clip(-a, 0, 1)
    dark = crease * down(fine) + hollow * down(wide) + above * down(lean)
    P.dark[s.m] += deepest * np.tanh(dark / deepest)
    P.lit[s.m] += 0.38 * (crease * down(-fine) ** 1.3 + 0.4 * hollow * down(-wide) + 0.6 * above * down(-lean))


class Paint(Paint):                                                  # noqa: F821
    """The common brush, with a wide soft shade along the seams. (From the Zhongshan suit.)"""

    def __init__(self, tx):
        super().__init__(tx)
        self.wide = np.zeros(len(tx.t))

    def groove(self, s, line, width=0.10, depth=0.05, dark=0.35, flat=False, part=None):
        d, a = super().groove(s, line, width, depth, dark, flat, part)
        k = 1 if part is None else smooth(part[0], part[0] + part[2], a) * smooth(part[1], part[1] - part[2], a)      # noqa: F821
        self.wide[s.m] += k * 0.40 * dark * bump(d, 0.85)            # noqa: F821
        self.lit[s.m] += k * 0.10 * dark * bump(d - width * 3.4, width * 1.6)      # noqa: F821
        return d, a


heaven = sky                                                         # noqa: F821


def sky(tx, ao):
    """On a stout build the fronts stand further apart than on the one that is painted: the shade beside the jacket's edges then lies open on the
    waistcoat, that beside the waistcoat's on tie and shirt. All get a share of it only."""
    far, near = heaven(tx, ao)
    for i, p in enumerate(tx.pieces):
        if p.name in OPEN:
            m = tx.piece == i
            far[m], near[m] = 1 - (1 - far[m]) * OPEN[p.name], 1 - (1 - near[m]) * OPEN[p.name] ** 0.75
    return far, near


files, dds = dds, SimpleNamespace(**vars(dds))                       # noqa: F821


def save(path, img, fmt):
    """The common one. In the mask's small levels wool, shirt, tie and lining are mixed, and a thin edge seen from its side takes its colour from
    them: on dark cloth a small portrait had light specks down the fronts. There all is wool but what is wholly shirt or tie."""
    files.save(path, img, fmt)
    if not path.endswith("_masks.dds"):
        return
    raw, at, img = bytearray(Path(path).read_bytes()), 128, img / 255
    for level in range(int(np.log2(len(img))) + 1):
        h, w = img.shape[:2]
        size = max(h // 4, 1) * max(w // 4, 1) * 16
        if level >= COARSE:
            shirt, tie = (np.clip(img[..., k] / 0.4 - 1.5, 0, 1) for k in (2, 1))
            raw[at:at + size] = files.encode(np.stack([1 - shirt - tie, tie, shirt, 0 * tie], -1) * 255.0, "DXT5")
        at, img = at + size, (img[::2, ::2] + img[1::2, ::2] + img[::2, 1::2] + img[1::2, 1::2]) / 4 if h > 1 else img
    assert at == len(raw)
    Path(path).write_bytes(raw)


dds.save = save

if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2048, "again" in sys.argv)      # noqa: F821
