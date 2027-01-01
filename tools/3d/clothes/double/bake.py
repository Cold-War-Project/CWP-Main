"""The double-breasted suit's textures: the suit's step with the seams of this cut, a buttonhole at each of the two closed buttons and in both lapels, a
back without a vent whose folds are painted, and little shade where the left front covers the right one. Step 6."""
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from form import BUTTONS, EDGE_X
from garment import common

OPEN = dict(tie_blade=0.38, shirt_front=0.55)                        # how much of the sky's shade is left there
COARSE = 4                                                           # from this level of the mask on
LAPEL_HOLE = (12.45, 134.4), (10.6, 133.25)                          # in the peak, along its upper edge; its eye lies towards the outer one

# How much of the light from above is painted on the large forms of the trunk, 2 to 6 cm wide. The real light does that as well, but the game's own coats
# have it painted, and without it a plain front looks empty beside them. (As on the Zhongshan suit.)
FORM = 0.36
MOST = 0.42                                                          # so much lighter at most: beside the armpit and on the upper arm steep folds shone as if wet

common(globals(), DART=((12.6, 121.8), (12.2, 107.5), (12.5, 95.0)), LAPEL_HOLE=LAPEL_HOLE, INSIDE=(0, 0), SOFT=0.26,
       DRAWN=dict(fine=3.7, relief=2.75, close=0.8, held=0.45, deepest=0.50),      # the sleeves' folds are deep enough to bear more paint
       PLAIN=[((9.2, 79, -0.5), (11.0, 46, 1.4), 5.7, 4.8), ((-9.2, 79, -0.5), (-11.0, 46, 1.4), 5.7, 4.8), ((-4.5, 91, -1), (4.5, 91, -1), 7.2, 7.2),
              ((0, 97, -3.6), (0, 122, -4.2), 8.6, 9.6), ((0, 134, -1.5), (0, 156, -4.6), 5.2, 5.4), ((0, 164, -4), (0, 171, -3), 8.4, 8.2)],
       lines=[
    # the edge hangs straight from the last button's row on, and is stitched from the lapel to the hem
    ("        P.stitches(f, line([r0 + 0.52 * nl, r0], c0, 120), 0.5)\n", "        P.stitches(f, line([r0 + 0.69 * nl, r0], c0, 120), 0.5)\n"),
    # the seam in the back goes through to the hem
    (("    P.groove(b, line([r0 + 0.30 * nl, up + nu], mid), 0.09, 0.05, 0.32)\n", "    d, u, _ = b.line(line(r0, [0, wide], 120))\n"),
     "    P.groove(b, line([r0, up + nu], mid), 0.09, 0.05, 0.32)\n"),
    (("    from form import BUTTON_Y, swing\n", '    for name in ("button_0", "button_1"):\n'),
     "    f = P.sheet['front_l']\n"
     "    for x, y in (BUTTONS['fast'], BUTTONS['low']):                   # the left front is pulled outwards: the button sits at the hole's end near the edge\n"
     "        buttonhole(P, f, f.at_xyz(-x - 0.15, y), f.at_xyz(-x + 2.2, y))\n"
     "    for tag, s in (('l', 1), ('r', -1)):\n"
     "        f = P.sheet['lapel_' + tag]\n"
     "        buttonhole(P, f, *(f.at_xyz(x * s, y) for x, y in LAPEL_HOLE))\n"),
    ('    for name in ("button_0", "button_1"):\n        holes(P, P.sheet[name])\n',
     '    for i in range(6):\n        holes(P, P.sheet["button_%d" % i])\n    drape(P, P.sheet["back"])\n    for tag in "lr":\n        drape(P, P.sheet["front_" + tag], 0.17, 0.13, 0.14, 0.26)\n'),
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
    # six buttons make this front: on navy the common dark horn could not be told from the cloth
    ("    horn = (0.080 + 0.06 * ridge)[:, None] * np.array([1.06, 0.92, 0.82]) * (0.35 + 0.65 * near)[:, None] * dark[:, None]\n    horn = horn + (0.16 - horn)",
     "    horn = (0.120 + 0.13 * ridge)[:, None] * np.array([1.10, 0.90, 0.74]) * (0.35 + 0.65 * near)[:, None] * dark[:, None]\n    horn = horn + (0.24 - horn)"),
    # what the left front covers of the right one comes out from under it on a heavy man: no black there
    ("    # the trousers: a hard black edge under the jacket would stay where it is while both move, so its shadow is only faint\n",
     '    out = laps(tx, names, kind, V, T, coarse, out, ("front_r",), ("front_l", "lapel_l", "button_0", "button_1", "button_2", "button_3", "button_4", "button_5"))\n'
     "    # a button is stiff, the cloth under it is not: on a stout man its black came out all round the button\n"
     '    for front, some in (("front_l", "01234"), ("front_r", "5")):\n'
     '        out = laps(tx, names, kind, V, T, coarse, out, (front,), ["button_" + i for i in some], 1.6, 0.25, 0.72)\n')])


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
    """The back is seen in the shade, where no light draws its folds: they are painted, as the game's coats have them, a thin light line on each ridge
    and the crease beside it, a broad hollow darker and a slope lighter or darker by how it leans. deepest: what all of it takes away at most. On the
    fronts less of it, because the light draws their folds well, and none along their edge."""
    p, c0 = s.p, getattr(s.p, "c0", 0) if s.p.name.startswith("front") else 0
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
    P.lit[s.m] += 0.55 * (crease * down(-fine) ** 1.3 + 0.4 * hollow * down(-wide) + 0.6 * above * down(-lean))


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
    """On a stout build the fronts stand further apart than on the one that is painted: the shade beside the lapels then lies open on tie and
    shirt, a dark band on the one and as if soiled on the other. Both get a share of it only."""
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
