"""The double-breasted suit's textures: the suit's step with the seams of this cut, a buttonhole at each of the two closed buttons and in both lapels, a
back without a vent whose folds are painted, in front and on the sleeves each fold painted from its own depth, and little shade where the left front
covers the right one. Step 6."""
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.ndimage import distance_transform_edt

from form import BUTTONS, EDGE_X
from garment import common
from surface import grid_normals

OPEN = dict(tie_blade=0.38, shirt_front=0.55)                        # how much of the sky's shade is left there
COARSE = 4                                                           # from this level of the mask on
LAPEL_HOLE = (12.45, 134.4), (10.6, 133.25)                          # in the peak, along its upper edge; its eye lies towards the outer one

# How much of the light from above is painted on the large forms of the trunk, 2 to 6 cm wide. The real light does that as well, but the game's own coats
# have it painted, and without it a plain back looks empty beside them. (As on the Zhongshan suit.)
FORM = 0.36
MOST = 0.42                                                          # so much lighter at most: beside the armpit and on the upper arm steep folds shone as if wet
# In front and on the sleeves nothing is painted where no fold is, or light cloth looks like satin and its shade like stains: see `deep`.
FOLDED = 0.06, 0.17                                                  # from how much relief on (cm)
PAINT = dict(front=dict(hollow=0.50, under=0.24, edge=0.20, most=0.52, rest=0.25), sleeve=dict(hollow=0.54, under=0.24, edge=0.28, most=0.56, rest=0))

common(globals(), DART=((12.6, 121.8), (12.2, 107.5), (12.5, 95.0)), LAPEL_HOLE=LAPEL_HOLE, INSIDE=(0, 0), SOFT=0.26,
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
     '    for i in range(6):\n        holes(P, P.sheet["button_%d" % i])\n    drape(P, P.sheet["back"])\n    for tag in "lr":\n        deep(P, P.sheet["front_" + tag], **PAINT["front"])\n'
     '        deep(P, P.sheet["sleeve_" + tag], **PAINT["sleeve"])\n'),
    # deeper shade than on the other lounge suits, as on the game's own coats, with a wide soft part along the seams, and violet in the depth
    ("    shade = (0.16 + 0.84 * far ** 1.25) * (0.42 + 0.58 * near ** 1.1) * (1 - 0.42 * np.clip(valley, 0, 1)) * (1 + 0.10 * crown) * (1 + 0.42 * lit) * (1 - inner) * dark * hand\n",
     "    hand = hand + 0.018 * noise(tx, rng, 75 * px)\n"
     "    sharp = np.clip(-c1 / 3.0, 0, 1) * 0.40, np.clip(c1 / 3.0, 0, 1) * 0.55      # stitches and seams; all else in the next line is the large forms\n"
     "    valley, ridge, lit, crown = (np.where(trunk, a + (b - a) * P.folded, b) for a, b in zip((*sharp, 0, 0), (valley, ridge, lit, crown)))\n"
     "    form = np.where(trunk, (tx.level(N, 34 * px) - tx.level(N, 110 * px)) @ unit(np.array([0, 0.85, -0.50])), 0) * P.folded\n"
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
    and the crease beside it, a broad hollow darker and a slope lighter or darker by how it leans. deepest: what all of it takes away at most."""
    p = s.p
    Q, N = (np.where(np.isfinite(a), a, 0)[p.r0:] for a in (p.P, p.n))
    Pu, Pv = np.gradient(Q, axis=1), np.gradient(Q, axis=0)
    u, v = (np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 0.02) for a in (Pu, Pv))
    spread = lambda a, cm: gaussian_filter(a, (cm / np.median(v), cm / np.median(u), 0)[:a.ndim], mode="nearest")      # noqa: F821
    bend = lambda n: (np.gradient(n, axis=1) * Pu / u ** 2 + np.gradient(n, axis=0) * Pv / v ** 2).sum(-1)
    soft = [unit(spread(N, cm)) for cm in (0.35, 1.3, 5.0)]          # noqa: F821  (the last one is the body's own round)
    fine = bend(soft[0])
    F = np.stack([fine - spread(fine, 0.8), bend(soft[1]) - bend(soft[2]), (soft[0] - soft[2]) @ unit(np.array([0, 0.80, 0.60]))], -1)      # noqa: F821
    F = on_grid(F, np.clip(s.tx.rc[s.m] - [p.r0, 0], 0, None))       # noqa: F821
    print("the folds of %s: " % p.name + ", ".join("%s %s" % (k, np.round(np.percentile(a, (1, 5, 50, 95, 99)), 3)) for k, a in zip(("crease", "hollow", "slope"), F.T)))
    fine, wide, lean = np.tanh(F / [0.20, 0.12, 0.16]).T
    down = lambda a: np.clip(-a, 0, 1)
    dark = crease * down(fine) + hollow * down(wide) + above * down(lean)
    P.dark[s.m] += deepest * np.tanh(dark / deepest)
    P.lit[s.m] += 0.55 * (crease * down(-fine) ** 1.3 + 0.4 * hollow * down(-wide) + 0.6 * above * down(-lean))


def heights(p):
    """A piece's folds on its fine grid: (rows, columns, 5): how high (cm) the cloth stands above or lies below the cloth round about, how sharply it bends there
    more than close by, how far it leans up or down (sine), 0..1 whether there is a fold at all, and how steep it is close by. On the sleeves, whose own
    form has corners, it is measured from the plain sleeve, on the trunk from the cloth evened out, where no flap, lapel or button presses on it."""
    P, N, arm, n = p.P, p.n, p.name.startswith("sleeve"), 40
    on = np.isfinite(P).all(-1).astype(float)
    on[:p.r0], on[:, :p.c0] = 0, 0                                   # the hem and the edge are turned in there
    off, free = None, getattr(p, "bare", on)
    if arm:
        d = pickle.load(open(WORK + "/jacket.pkl", "rb"))            # noqa: F821
        plain = d["plain"][p.side]
        plain = np.concatenate([plain[:, p.cut:], plain[:, :p.cut + 1]], 1)
        on[len(plain):] = 0
        off = np.zeros(P.shape[:2])
        off[:len(plain)] = ((P[:len(plain)] - plain) * grid_normals(np.concatenate([plain[:, -4:-1], plain, plain[:, 1:4]], 1), p.flip)[:, 3:-3]).sum(-1)
    P, N = (np.where(on[..., None] > 0, np.nan_to_num(a), 0) for a in (P, N))
    if arm:
        P, N, on, off, free = (np.concatenate([a[:, -n - 1:-1], a, a[:, 1:n + 1]], 1) for a in (P, N, on, off, free))
    Pu, Pv = np.gradient(P, axis=1), np.gradient(P, axis=0)
    dot = lambda a, b: (a * b).sum(-1)
    u, v = (np.median(np.sqrt(dot(a, a))[on > 0]) for a in (Pu, Pv))      # a cell, in cm
    weight = on * (0.02 + free)

    def spread(a, cm):
        """a, evened out over so many cm; what is pressed in under a flap counts for little."""
        w = gaussian_filter(weight, (cm / v, cm / u), mode="nearest") + 1e-4      # noqa: F821
        return gaussian_filter((a.T * weight.T).T, (cm / v, cm / u, 0)[:a.ndim], mode="nearest") / w.reshape(w.shape + (1,) * (a.ndim - 2))      # noqa: F821
    soft, body = unit(spread(N, 0.30)), unit(spread(N, 2.6))         # noqa: F821
    over = lambda cm: dot(P - spread(P, cm), body) if off is None else off - spread(off, cm)
    high, low = over(2.4), over(1.0)
    high = high - spread(high, 5.0)                                  # the body's own round
    Nu, Nv = np.gradient(soft, axis=1), np.gradient(soft, axis=0)
    E, F, G = dot(Pu, Pu), dot(Pu, Pv), dot(Pv, Pv)
    bend = np.clip((dot(Nu, Pu) * G - (dot(Nu, Pv) + dot(Nv, Pu)) * F + dot(Nv, Pv) * E) / np.maximum(E * G - F * F, (0.3 * u * v) ** 2), -3, 3)
    quiet = free * smooth(0.2, 1.4, distance_transform_edt(np.pad(on, 1), sampling=(v, u))[1:-1, 1:-1])      # noqa: F821
    there = smooth(*FOLDED, np.sqrt(spread(high ** 2, 1.1))) * quiet      # noqa: F821
    wall = np.sqrt(spread(dot(soft - body, soft - body), 0.7))
    bend = (bend - spread(bend, 0.9)) * smooth(0.0, 0.07, low) * quiet      # noqa: F821
    if arm:                                                          # an arm's creases run round it: thin light lines along them looked like rings in water
        bend = spread(np.maximum(bend, 0), 0.45)
    f = np.stack([high * quiet, bend, (soft - body)[..., 1] * quiet, there, wall * quiet], -1)
    return f[:, n:-n] if arm else f


def deep(P, s, hollow, under, edge, most, rest):
    """The folds as the game's coats have them painted, each from its real depth: a hollow dark by how deep it is, a side that leans down a little more, a
    thin light line where an edge stands out. Cloth that only lies lower than a roll beside it, with no steep side near, is no hollow. Where it is smooth
    nothing is painted, and of the broad paint of the large forms only `rest` stays there. Painted from how the cloth bends, as the common file does,
    low ripples got dark rings and shallow hollows got stains. hollow, under, edge: how much each of these does; most: what all shade takes away at
    most."""
    p = s.p
    high, bend, lean, there, wall = on_grid(heights(p), s.tx.rc[s.m]).T      # noqa: F821
    quiet = shine = 1.0
    if p.name.startswith("front"):                                  # cloth that hangs opens more and more, and light falls into its folds: the shade dies away towards the hem
        x, y, _ = s.tx.P[s.m].T
        quiet = 1 - 0.65 * smooth(84, 71, y)                         # noqa: F821
        # below the front end of his left flap the cloth lies in one wide hollow, too low to be seen as a fold: its two sides were two short dark
        # strokes, a stain. There it keeps the soft shade of its lower side alone
        wall = wall * (1 - smooth(9.5, 11, x) * smooth(77, 82, y) * smooth(93, 91, y))      # noqa: F821
    if p.name.startswith("sleeve"):
        from sleeves import place
        cm, angle, _, _ = place(s.tx.P[s.m], p.side)
        quiet = smooth(44, 41, cm) * smooth(0.5, 4, cm)              # noqa: F821  (the hem and the armhole have their own shade)
        crook = smooth(14, 19, cm) * smooth(33, 27, cm) * smooth(5, 50, angle) * smooth(180, 150, angle)      # noqa: F821
        quiet = quiet * (1 - 0.15 * crook)                           # there every fold lies across the light, which makes it dark and light by itself
        shine = 1 - 0.5 * crook
    dark = (hollow * smooth(0.02, 0.44, -high) * smooth(0.08, 0.24, wall) + under * np.clip(-lean / 0.45, 0, 1) * there) * quiet      # noqa: F821
    P.dark[s.m] += most * np.tanh(dark / most)
    P.lit[s.m] += edge * np.clip(bend / 0.35, 0, 1) ** 1.2 * there * quiet * shine
    P.folded[s.m] = rest + (1 - rest) * there * quiet
    print("%s: %.0f %% of it has folds; hollows %.2f cm deep, edges %.2f high, leaning %.2f down and %.2f up; paint takes %.2f, gives %.2f" % (
        p.name, 100 * (there > 0.5).mean(), *np.abs(np.percentile(high, (2, 98))), *np.abs(np.percentile(lean, (2, 98))), np.percentile(P.dark[s.m], 98), np.percentile(P.lit[s.m], 98)))


def limbs(tx, common=limbs):                                         # noqa: F821
    """The sleeves are painted by `deep` alone; the trousers as the common file does it."""
    f, on = common(tx)
    f[np.isin(tx.piece, [i for i, p in enumerate(tx.pieces) if p.name.startswith("sleeve")])] = 0
    return f, on


class Paint(Paint):                                                  # noqa: F821
    """The common brush, with a wide soft shade along the seams. (From the Zhongshan suit.)"""

    def __init__(self, tx):
        super().__init__(tx)
        self.wide, self.folded = np.zeros(len(tx.t)), np.ones(len(tx.t))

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


def finer(path, img):
    """The normal map's blocks once more, for smooth cloth. Its x stands in green, which has 64 steps, 1.8 degrees each: where the cloth turns slowly all of a
    block got one step, and the arm had contour lines like a map or a fingerprint. Here a block's two colours are always the steps below and above
    what it holds, so that the two between them are there to choose from, and a faint grain hides the rest."""
    raw, at, rng = bytearray(Path(path).read_bytes()), 128, np.random.default_rng(11)
    img = np.asarray(img, np.float64)
    while True:
        h, w = img.shape[:2]
        size = max(h // 4, 1) * max(w // 4, 1) * 16
        if min(h, w) >= 4:
            px = files._blocks(img)
            grain = rng.random(px.shape[:2]) - 0.5
            x = np.clip(px[..., 1], 0, 255) * 63 / 255
            lo = np.minimum(np.floor(x.min(1)), 62)
            hi = np.maximum(np.ceil(x.max(1)), lo + 1)
            step = (hi - lo)[:, None] / 3
            k = np.clip(np.rint((hi[:, None] - x + grain * np.minimum(step, 0.5)) / step), 0, 3).astype(int)
            five = lambda g: np.rint(g * 31 / 63).astype(np.uint16) << 11      # red follows, though nothing reads it
            out = np.zeros(len(px), dtype=[("c0", "<u2"), ("c1", "<u2"), ("i", "<u4")])
            out["c0"], out["c1"] = (five(g) | (g.astype(np.uint16) << 5) for g in (hi, lo))
            out["i"] = (np.array([0, 2, 3, 1], np.uint32)[k] << (2 * np.arange(16, dtype=np.uint32))).sum(1)
            y = np.clip(np.rint(px[..., 3] + grain[:, ::-1]), 0, 255)
            raw[at:at + size] = np.concatenate([files._alpha_blocks(y), np.frombuffer(out.tobytes(), np.uint8).reshape(-1, 8)], 1).tobytes()
        at += size
        if h == 1 and w == 1:
            break
        img = (img[0:-1:2] + img[1::2]) / 2 if h > 1 else img
        img = (img[:, 0:-1:2] + img[:, 1::2]) / 2 if w > 1 else img
    assert at == len(raw)
    Path(path).write_bytes(raw)


def save(path, img, fmt):
    """The common one. In the mask's small levels wool, shirt, tie and lining are mixed, and a thin edge seen from its side takes its colour from
    them: on dark cloth a small portrait had light specks down the fronts. There all is wool but what is wholly shirt or tie."""
    files.save(path, img, fmt)
    if path.endswith("_normal.dds"):
        finer(path, img)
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
