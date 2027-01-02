"""The safari suit's textures: the suit's step with the seams, stitched edges, pockets and buttons of a light cotton jacket. Step 6.

Everything is painted undyed. The masks say which cloth is where, and the game lays them over each other in this order: red = the suit's own,
everywhere, so that no rim is left without; green = buttons; blue = the cloth's other side, which one sees inside the collar; alpha = the inside of
the skirt. dyes.py has their colours. (After the Zhongshan suit's.)
"""
import sys

import numpy as np

from form import BUTTONS, TURN
from garment import common
from suit_parts import AT_FLAP, R_FRONT, R_SMALL, ROWS

# How much of the light from above is painted on the large forms of trunk and pockets, 2 to 6 cm wide. The real light does that as well, but a plain
# front has little else to show, and the game's own coats and tunics have it painted.
FORM = 0.10

common(globals(), INSIDE=(0, 0), SOFT=0.26,                          # a plain front bears more painted depth than one with lapels and a tie
       PLAIN=[((9.2, 79, -0.5), (11.0, 46, 1.6), 5.7, 4.8), ((-9.2, 79, -0.5), (-11.0, 46, 1.6), 5.7, 4.8), ((-4.5, 91, -1), (4.5, 91, -1), 7.5, 7.5),
              ((0, 96, -4), (0, 122, -4.2), 9.6, 9.8), ((0, 134, -1.5), (0, 156, -4.6), 5.0, 5.0), ((0, 164, -4), (0, 171, -3), 8.4, 8.2)],
       lines=[
    ("    mask = np.c_[P.wool * (1 - P.button) * ~(shirt | tie | button), tie, shirt, square]      # the fourth slot is white in every variation\n",
     "    inside = np.isin(tx.piece, [i for i, p in enumerate(tx.pieces) if p.name == 'inner'])\n    mask = np.c_[np.ones(len(n)), button, inside, lining]\n    mask[np.isin(tx.piece, [i for i, p in enumerate(tx.pieces) if p.name == 'throat'])] = 0      # undyed, whatever the cloth\n"),
    ("    v = np.clip(WOOL * shade + (0.16 * ridge + P.lit) * (0.35 + 0.65 * near), 0.02, 0.98)\n",
     "    v = np.clip(WOOL * shade + (0.16 * ridge * (1 - 0.85 * P.edge) * np.where(trunk, 0.75, 1) + P.lit) * (0.35 + 0.65 * near), 0.02, 0.98)\n"
     "    v = level(tx, v)\n"),
    # deeper shade than on the lounge suits, as the game's own uniforms have it, with a wide soft part along the seams
    ("    shade = (0.16 + 0.84 * far ** 1.25) * (0.42 + 0.58 * near ** 1.1) * (1 - 0.42 * np.clip(valley, 0, 1)) * (1 + 0.10 * crown) * (1 + 0.42 * lit) * (1 - inner) * dark * hand\n",
     "    hand = hand + 0.018 * noise(tx, rng, 75 * px)\n"
     "    on = np.isin(tx.piece, [i for i, p in enumerate(tx.pieces) if p.name.startswith((\"front\", \"back\", \"bag\"))])\n"
     "    form = np.where(on, (tx.level(N, 34 * px) - tx.level(N, 110 * px)) @ unit(np.array([0, 0.85, -0.50])), 0)\n"
     "    hand = hand * (1 + FORM * np.tanh(form / 0.35))\n"
     "    P.near = np.maximum(notch(tx), hem_corner(tx))\n    valley, lit = valley * (1 - 0.75 * P.near), np.maximum(lit, -0.25 * P.near - 1.0 * (1 - P.near))\n"
     "    far, near = np.maximum(far, 0.75 * P.near), np.maximum(near, 0.75 * P.near)\n"
     "    rear = tx.piece == [p.name for p in tx.pieces].index('back')      # seen in the shade, where only paint shows its folds\n"
     "    most = 0.42                                                      # beside the armpit and on the upper arm steep folds shone as if wet\n"
     "    lit = np.where(lit > 0, most * np.tanh(lit / most), lit)\n"
     "    shade = (0.22 + 0.78 * far ** 1.1) * (0.37 + 0.63 * near ** 1.25) * (1 - np.where(rear, 0.48, 0.29) * np.clip(valley, 0, 1)) * (1 + 0.12 * crown) * (1 + 0.24 * lit) * (1 - inner) * (1 - np.clip(P.wide, 0, 0.5)) * dark * hand\n"),
    ("    col = v[:, None] * (1 + dusk * np.array([0.05, -0.05, 0.08]))\n", "    col = v[:, None] * (1 + dusk * np.array([0.03, -0.02, 0.04]))\n"),
    ("    col = np.where(button[:, None], horn, col)\n",
     "    see = np.isin(tx.piece, [i for i, p in enumerate(tx.pieces) if p.name == 'inner'])      # never quite black\n"
     "    col = np.where(see[:, None], np.maximum(col, (0.50 * WOOL + 0.45 * v)[:, None]), col)\n"
     "    col = np.where(np.isin(tx.piece, [i for i, p in enumerate(tx.pieces) if p.name == 'throat'])[:, None], [[0.74, 0.43, 0.31]], col)\n"
     "    b = np.clip(WOOL * (0.34 + 0.66 * far) * (0.50 + 0.50 * near) * (1 - 0.35 * np.clip(valley, 0, 1)) * dark + 0.10 * ridge + 0.05 * P.thread, 0.02, 0.98)\n"
     "    col = np.where(button[:, None], b[:, None], col)\n"),
    ("    col = np.where(lining[:, None], SATIN * (0.35 + 0.65 * v / WOOL)[:, None], col)\n", "    col = np.where(lining[:, None], (0.25 * WOOL + 0.75 * v)[:, None], col)\n"),
    # what the left front covers of the right one comes out from under it on a heavy man: no black there
    ("    # the trousers: a hard black edge under the jacket would stay where it is while both move, so its shadow is only faint\n",
     "    fast = ['button_%d' % i for i in range(4)]\n"
     "    out = laps(tx, names, kind, V, T, coarse, out, (\"front_r\",), [\"front_l\"] + fast, 5.0, 0.85, 0.55)\n"
     "    # a button is stiff, the cloth under it is not: on a stout man its black came out all round the button\n"
     "    out = laps(tx, names, kind, V, T, coarse, out, (\"front_l\",), fast, 1.6, 0.25, 0.72)\n"
     "    for k in ('breast', 'side'):\n"
     "        for s in 'lr':\n"
     "            out = laps(tx, names, kind, V, T, coarse, out, ('flap_%s_%s' % (k, s),), ['button_%s_%s' % (k, s)], 1.6, 0.25, 0.72)\n"),
    ("(1 - 0.7 * smooth(0.55, 0.85, far[m]))", "(1 - 0.35 * smooth(0.55, 0.85, far[m]))"),      # a plain front wants more of the wide soft shade
    # calmer grain, and what is sewn on is not quite flat
    ("(0.010 * noise(tx, rng, 9 * px) + 0.012 * noise(tx, rng, 22 * px)) * (1 - P.button), 0)\n",
     "0.004 * noise(tx, rng, 9 * px) + 0.007 * noise(tx, rng, 22 * px) + 0.014 * noise(tx, rng, 60 * px), 0)\n"
     "    net(tx, P, kind, px)\n"
     "    P.h += np.isin(tx.piece, [i for i, p in enumerate(pieces) if p.name.startswith((\"flap\", \"bag\", \"collar\"))]) * 0.016 * noise(tx, rng, 26 * px)\n")])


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


def notch(tx, full=2.6, gone=4.2):
    """How near every point of the collar lies to one of its two notches: 1 to 0; on the turned edges less than on the outer face."""
    i = [p.name for p in tx.pieces].index("collar")
    p, m, k = tx.pieces[i], tx.piece == i, np.zeros(len(tx.t))
    (nr, nw), at, c = p.core, ROWS[0] * p.K, tx.rc[m, 1]
    outer = smooth(p.c0 + 1, p.c0 + 4, c) * (1 - 0.35 * smooth(p.c0 + nw, p.c0 + nw + 3, c))      # noqa: F821
    far = np.min([np.linalg.norm(tx.P[m] - p.P[p.r0 + r, p.c0 + nw - 1], axis=1) for r in (at, nr - 1 - at)], 0)
    k[m] = outer * smooth(gone, full, far)                           # noqa: F821
    return k


def hem_corner(tx):
    """The same for the turned front edge of the left front at the hem, which shows when the skirt swings open there."""
    i = [p.name for p in tx.pieces].index("front_l")
    p, m = tx.pieces[i], tx.piece == i
    k = np.zeros(len(tx.t))
    k[m] = smooth(p.c0 + 3, p.c0 + 1, tx.rc[m, 1]) * smooth(86, 79, tx.P[m, 1])      # noqa: F821
    return k


_shading = shading                                                   # noqa: F821


def shading(tx, pieces):
    """The common one. Where lapel and collar nearly touch, each took the other's shade: a black smear on both sides of the notch, the darkest thing on
    a light jacket. There they keep most of the light; the seam's own thin line is drawn elsewhere."""
    out = _shading(tx, pieces)
    for k, least in ((notch(tx), 0.85), (hem_corner(tx), 0.80)):
        out = np.maximum(out, k * least)
    return out


_drawn = drawn                                                       # noqa: F821


def drawn(p, P, rc, n):
    """The common one takes the sleeve's end for a turned edge, worn light; without a cuff inside it draws in towards the wrist over several
    centimetres, and all of those were light."""
    from sleeves import place
    f = _drawn(p, P, rc, n)
    f[:, 0] *= 1 - 0.9 * smooth(40.0, 43.5, place(P, p.side)[0])     # noqa: F821
    return f


def level(tx, v, far=2.5, fade=14.0):
    """The lower legs lie smaller on the texture, so their grain comes out a little lighter: below the knee, where they begin, they take the tone of
    the cloth above and lose it again further down."""
    v, y = v.copy(), tx.P[:, 1]
    for tag in "lr":
        up, low = (np.isin(tx.piece, [i for i, p in enumerate(tx.pieces) if p.name in names]) for names in
                   (("trousers_front_" + tag, "trousers_back_" + tag), ("trousers_low_" + tag,)))
        r = tx.rc[low, 0]
        edge = y[low][r < r.min() + 1].mean()
        k = v[up & (np.abs(y - edge) < far)].mean() / v[low & (np.abs(y - edge) < far)].mean()
        print("  the %s lower leg's tone at its upper end: times %.3f" % (tag, k))
        v[low] *= 1 + (k - 1) * smooth(edge - fade, edge, y[low])    # noqa: F821
    return v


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
    """The common brush, with a wide soft shade along seams and with stitched edges."""

    def __init__(self, tx):
        super().__init__(tx)
        self.wide, self.edge = np.zeros(len(tx.t)), np.zeros(len(tx.t))

    def groove(self, s, line, width=0.10, depth=0.05, dark=0.35, flat=False, part=None):
        d, a = super().groove(s, line, width, depth, dark, flat, part)
        k = 1 if part is None else smooth(part[0], part[0] + part[2], a) * smooth(part[1], part[1] - part[2], a)      # noqa: F821
        self.wide[s.m] += k * 0.40 * dark * bump(d, 0.85)            # noqa: F821
        self.lit[s.m] += k * 0.10 * dark * bump(d - width * 3.4, width * 1.6)      # noqa: F821
        return d, a

    def rim(self, s, line, seed, gap=0.5, much=1.0):
        """A turned edge sewn down with one row of stitches: thicker up to them, beyond them a dark channel. It is worn lighter at the very edge,
        in one place more than in another: an even light band looked like a ribbon sewn on. The thread has drawn the cloth in: it lies in faint
        ripples across the seam."""
        d, a = self.stitches(s, line, gap, 0.36, 0.024)
        rng = np.random.default_rng(seed)
        waves = lambda lo, hi: sum(np.sin(2 * np.pi * a / L + f) * k for L, f, k in zip(rng.uniform(lo, hi, 6), rng.uniform(0, 2 * np.pi, 6), rng.uniform(0.6, 1.0, 6))) / 2.2
        w, rubbed = waves(0.9, 2.6), np.clip(0.75 + 0.50 * waves(2.5, 11.0), 0.05, 1.6)
        self.h[s.m] += 0.026 * smooth(gap + 0.06, gap - 0.18, d)     # noqa: F821
        self.edge[s.m] = np.maximum(self.edge[s.m], smooth(gap, 0.5 * gap, d))      # noqa: F821
        self.lit[s.m] += 0.068 * much * rubbed * bump(d, 0.17)       # noqa: F821
        self.dark[s.m] += 0.10 * much * bump(d - gap, 0.10)          # noqa: F821
        self.wide[s.m] += 0.07 * much * bump(np.maximum(d - gap, 0), 0.75) * smooth(gap - 0.12, gap + 0.02, d)      # noqa: F821
        self.dark[s.m] += 0.035 * much * smooth(gap, 0.6 * gap, d)   # noqa: F821
        self.h[s.m] += 0.014 * much * w * bump(np.clip(d - 0.1, 0, None), 0.8)      # noqa: F821
        return d, a


def along(r, c, n=80):
    """A line in (row, column): each a number, or some along the way."""
    t = np.linspace(0, 1, n)
    f = lambda a: np.interp(t, np.linspace(0, 1, np.size(a)), np.ravel(a).astype(float)) if np.size(a) > 1 else np.full(n, float(np.ravel(a)[0]))
    return np.stack([f(r), f(c)], 1)


def tailor(P, J):
    """Seams, stitched edges, buttonholes of the tunic."""
    h = J.h
    nf, ns, nl, nu, na = h.nf * K, h.ns * K, h.nl * K, h.nu * K, h.na * K      # noqa: F821
    for i, (tag, s) in enumerate((("l", 1), ("r", -1))):
        f = P.sheet["front_" + tag]
        r0, c0, up = f.p.r0, f.p.c0, f.p.up
        # borders of the piece: seam to the back, armhole, shoulder
        P.groove(f, along([r0, up], c0 + nf + ns))
        P.groove(f, np.r_[along(up, [c0 + nf + ns, c0 + nf], 40), along([up, up + nu], c0 + nf, 60)], 0.11, 0.07, 0.5)
        P.groove(f, along(up + nu, [c0, c0 + nf]), 0.10, 0.05, 0.3)
        # the edge, stitched from the collar down to the hem, and the hem, whose turned-up cloth shows as a faint ridge
        P.rim(f, along([up + TURN * K, r0], c0, 160), 10 + i)        # noqa: F821
        d, _, _ = f.line(along(r0, [c0, c0 + nf + ns], 120))
        turned(P, f, d)
    f = P.sheet["front_l"]
    for y in BUTTONS:                                                # the closed button sits at the front end of its hole
        buttonhole(P, f, f.at_xyz(-0.3, y), f.at_xyz(1.95, y - 0.04))      # noqa: F821
    b = P.sheet["back"]                                              # a yoke over the shoulders, a half belt in the waist, both sewn down
    r0, up, wide = b.p.r0, b.p.up, b.p.P.shape[1] - 1
    for side in (0, wide):
        P.groove(b, along([r0, up], side))
    d, _, _ = b.line(along(r0, [0, wide], 120))
    turned(P, b, d)
    yoke_and_belt(P, b)
    for tag in "lr":
        v = P.sheet["sleeve_" + tag]
        W = v.p.P.shape[1] - 1
        d, _, _ = v.line(along(0, [0, W], 160))                      # armhole: the sleeve's head swells over the seam
        P.h[v.m] += -0.07 * bump(d, 0.13) + 0.05 * bump(d - 0.9, 0.7)      # noqa: F821
        P.dark[v.m] += 0.5 * bump(d, 0.14)                           # noqa: F821
        P.groove(v, along([0, na], 0), 0.09, 0.045, 0.28)
        P.groove(v, along([0, na], W), 0.09, 0.045, 0.28)
        d, _, _ = v.line(along(na, [0, W], 100))
        P.h[v.m] += 0.024 * smooth(3.5, 2.9, d)                      # noqa: F821
        P.lit[v.m] += 0.03 * bump(d, 0.22)                           # noqa: F821
        P.dark[v.m] += 0.55 * smooth(0.5, 2.2, v.rc[:, 0] - na)      # noqa: F821  (what is turned in lies in the shade: as light as the outside it looked like a thick ring)
    s = P.sheet["collar"]
    e = edges(s)                                                     # noqa: F821
    (nr, _), at, last = s.p.core, ROWS[0] * s.p.K, s.p.c0 + s.p.core[1] - 1      # the seam between lapel and collar, from the notch to the fold
    for row in (at, nr - 1 - at):
        P.groove(s, along(s.p.r0 + row, [s.p.c0 - 2, last - 1]), 0.09, 0.05, 0.45)
    P.rim(s, np.r_[e["top"], e["last"], e["bottom"][::-1]], 20)
    for i, tag in enumerate("lr"):
        for j, kind in enumerate(("breast", "side")):
            s = P.sheet["bag_%s_%s" % (kind, tag)]
            e = edges(s)                                             # noqa: F821
            P.rim(s, np.r_[e["first"], e["bottom"], e["last"][::-1]], 30 + 4 * i + j)
            s = P.sheet["flap_%s_%s" % (kind, tag)]
            e = edges(s)                                             # noqa: F821
            P.rim(s, np.r_[e["first"], e["bottom"], e["last"][::-1]], 40 + 4 * i + j)
            P.groove(s, e["top"], 0.10, 0.05, 0.42)
            c, r, at = s.p.c0 + (s.p.core[1] - 1) / 2, lambda q: s.p.r0 + q * (s.p.core[0] - 1), AT_FLAP[kind]
            buttonhole(P, s, (r(at + 0.04), c), (r(at - 0.24), c), 0.10)      # noqa: F821
            holes(P, P.sheet["button_%s_%s" % (kind, tag)], R_SMALL)      # noqa: F821
    for i in range(len(BUTTONS)):
        holes(P, P.sheet["button_%d" % i], R_FRONT)                  # noqa: F821
    drape(P, P.sheet["back"], 0.24, 0.20, 0.22, 0.40)
    for tag in "lr":
        drape(P, P.sheet["front_" + tag], 0.10, 0.04, 0.03, 0.12)
        drape(P, P.sheet["sleeve_" + tag], 0.07, 0.085, 0.06, 0.14)      # on crossed arms the light from above leaves the folds outside flat
    pen_slot(P, P.sheet["flap_breast_l"])
    worn(P)


def yoke_and_belt(P, b, yoke=132.5, belt=(98.6, 103.0), ends=(0.17, 0.83)):
    """On the back: the seam of the yoke, which dips a little in the middle, and the half belt, a strip of double cloth."""
    p, n = b.p, b.p.P.shape[1] - 1
    u = np.linspace(0, 1, 90)
    rows = np.arange(p.r0, p.P.shape[0])

    def level(y, u):
        return np.array([(np.interp(v, *(lambda a: (a[:, 1], rows))(p.P[p.r0:, int(round(q * n))])), q * n) for v, q in zip(np.broadcast_to(y, u.shape), u)])
    d, _, side = b.line(level(yoke - 1.6 * np.sin(np.pi * u) ** 2, u))
    below = np.sign(side[np.argmin(np.abs(b.P[:, 1] - 120))]) * np.sign(side)      # +1 under the seam
    d = d * below
    P.h[b.m] += 0.05 * smooth(0.10, -0.05, d) * smooth(-3.0, 0, d) + 0.03 * bump(d - 1.1, 0.8)      # noqa: F821
    P.dark[b.m] += 0.34 * bump(d - 0.05, 0.10) + 0.14 * bump(d + 0.55, 0.06)      # noqa: F821
    P.wide[b.m] += 0.16 * bump(np.maximum(d, 0), 1.1) * smooth(-0.1, 0.1, d)      # noqa: F821
    P.lit[b.m] += 0.05 * bump(d + 0.22, 0.14)                        # noqa: F821
    v = np.linspace(*ends, 70)
    low, high = level(belt[0], v), level(belt[1], v)
    ring = np.r_[low, high[::-1], low[:1]]
    d = np.abs(b.line(ring)[0])
    a, _, _ = b.line(low)
    c, _, _ = b.line(high)
    wide = belt[1] - belt[0]
    inside = (a < wide + 0.3) & (c < wide + 0.3) & (np.abs(a + c - wide) < 0.5)
    d = np.where(inside, d, -d)
    P.h[b.m] += 0.12 * smooth(-0.06, 0.06, d)                        # noqa: F821
    P.dark[b.m] += 0.55 * bump(d + 0.08, 0.13) + 0.20 * bump(d - 0.5, 0.06)      # noqa: F821
    P.wide[b.m] += 0.34 * bump(np.minimum(d, 0), 1.0) * smooth(0.1, -0.1, d)      # noqa: F821
    P.lit[b.m] += 0.11 * bump(d - 0.16, 0.14)                        # noqa: F821


def pen_slot(P, s, at=(0.60, 0.86)):
    """In the seam of the left breast flap a finger's breadth is left open for the pen, with a bar of thread at each end."""
    top = lambda u, r=0.0: (s.p.r0 + r, s.p.c0 + u * (s.p.core[1] - 1))
    q = s.place([top(u) for u in np.linspace(*at, 12)])
    d, a, _ = s.line(q, flat=True)
    L = np.linalg.norm(q[-1] - q[0])
    P.dark[s.m] += 0.55 * bump(d, 0.10) * smooth(0, 0.15, a) * smooth(L, L - 0.15, a)      # noqa: F821
    for u in at:
        d, a, _ = s.line(s.place([top(u), top(u, 3.2)]), flat=True)
        P.h[s.m] += 0.030 * bump(d, 0.07)                            # noqa: F821
        P.dark[s.m] += 0.12 * bump(d - 0.11, 0.06)                   # noqa: F821


def turned(P, s, d, wide=4.0):
    """The hem's turned-up cloth, which shows as a faint ridge, and the seam along its upper edge."""
    P.h[s.m] += 0.028 * smooth(wide + 0.4, wide - 0.3, d)            # noqa: F821
    P.dark[s.m] += 0.06 * bump(d - wide - 0.1, 0.13)                 # noqa: F821
    P.wide[s.m] += 0.05 * bump(np.maximum(d - wide, 0), 0.9) * smooth(wide - 0.2, wide, d)      # noqa: F821


# Fine creases of wearing, each from one place to another, for the wearer's left; the right side has the same a little shifted.
# Fronts: as one sees them, (x, y); sleeves: (angle, cm down); back: (share of its width, y); pockets, flaps, collar: shares of height and width.
WORN = dict(
    front=[((18.4, 131.2), (12.8, 133.6)), ((18.7, 134.0), (14.2, 137.6)), ((10.6, 139.0), (6.6, 143.0)), ((18.9, 121.6), (17.5, 115.0)), ((18.0, 113.4), (12.4, 110.6)),
           ((1.7, 128.8), (4.9, 127.4)), ((1.7, 119.1), (5.0, 120.4)), ((1.7, 108.4), (6.6, 110.4)), ((1.8, 107.5), (7.4, 105.6)), ((1.7, 98.0), (5.9, 100.8)),
           ((19.2, 104.9), (12.6, 101.7)), ((18.6, 108.8), (11.6, 106.9)), ((1.0, 88.4), (5.6, 89.9)), ((0.9, 83.4), (5.2, 83.9))],
    sleeve=[((60, 21.4), (112, 23.3)), ((84, 19.2), (128, 20.4)), ((-60, 27.4), (-14, 29.6)), ((18, 9.2), (58, 13.6)), ((-34, 12.6), (8, 9.6)), ((-70, 16.4), (-30, 18.8))],      # none near its end, where the cloth hangs smooth and each would stand alone
    back=[((0.08, 127.6), (0.20, 120.4)), ((0.13, 131.0), (0.27, 123.0)), ((0.07, 105.6), (0.29, 102.4)), ((0.16, 99.2), (0.41, 100.8)), ((0.24, 107.6), (0.46, 105.2))],
    bag=[((0.36, 0.05), (0.66, 0.34)), ((0.37, 0.95), (0.62, 0.72))],
    flap=[((0.62, 0.44), (0.20, 0.14)), ((0.60, 0.57), (0.24, 0.80))],
    collar=[((0.20, 0.30), (0.25, 0.86)), ((0.36, 0.22), (0.33, 0.80))])
# Soft folds where a sewn-on part is slack, in the same way, with their height and width in cm: an even pocket looked like a plate.
SLACK = dict(bag_side=([((0.30, 0.09), (0.84, 0.40)), ((0.33, 0.90), (0.90, 0.66)), ((0.97, 0.24), (0.66, 0.16))], 0.14, 0.80),
             bag_breast=([((0.40, 0.10), (0.80, 0.40)), ((0.42, 0.91), (0.86, 0.70))], 0.085, 0.62),
             flap=([((0.80, 0.50), (0.10, 0.30)), ((0.84, 0.54), (0.16, 0.74))], 0.036, 0.55),
             collar=([((0.10, 0.17), (0.90, 0.13)), ((0.05, 0.33), (0.85, 0.37))], 0.036, 0.70))


def net(tx, P, kind, px):
    """Cloth that was worn for years is never smooth: a faint net of creases with soft cloth between them, in one place more than in another.
    They have round backs; with sharp ones the light draws bright scratches."""
    rng = np.random.default_rng(23)
    f = lambda s: noise(tx, rng, s * px)                             # noqa: F821
    line = lambda s, w: (1 - np.clip(f(s) / w, -1, 1) ** 2) ** 2     # where a soft noise is near naught: closed lines, like creases
    where = np.clip(0.55 + 0.45 * f(110), 0.1, 1.5)
    fine = line(62, 0.085) * np.clip(0.3 + 0.8 * f(90), 0, 1.3)
    for i, p in enumerate(tx.pieces):                                # fainter toward a sleeve's end, where the cloth hangs smooth and each would stand alone
        if p.name.startswith("sleeve"):
            m = tx.piece == i
            far = smooth(0.80, 0.66, tx.rc[m, 0] / tx.rc[m, 0].max())      # noqa: F821
            fine[m], where[m] = fine[m] * far, where[m] * (0.3 + 0.7 * far)
    P.h += np.where(kind == "wool", (0.009 * sum(k * line(s, 0.42) for s, k in ((17, 0.7), (26, 1.0), (44, 0.9))) * where - 0.007 * fine) * (1 - P.button), 0)
    P.dark += np.where(kind == "wool", 0.045 * fine, 0)


def worn(P, high=0.014):
    """Where the cloth was pressed together once it does not come quite flat again: soft lines, a ridge with a hollow beside it, which run out."""
    from sleeves import place
    rng = np.random.default_rng(71)
    for s in P.sheet.values():                                       # first the soft folds
        kind = next((k for k in SLACK if s.p.name.startswith(k)), None)
        if kind is None:
            continue
        few, k, wide = SLACK[kind]
        turn = [((a, 1 - b), (c, 1 - d)) for (a, b), (c, d) in few]  # the right pockets are the left ones' mirror, the collar has both
        for a, b in few + turn if kind == "collar" else few if s.p.name.endswith("l") else turn:
            q = s.place([(s.p.r0 + v * (s.p.core[0] - 1), s.p.c0 + u * (s.p.core[1] - 1)) for v, u in (a, b)]) + rng.normal(0, 0.5, (2, 2))
            t, v = np.linspace(0, 1, 30)[:, None], q[1] - q[0]
            L = np.linalg.norm(v)
            d, u, side = s.line(q[0] + v * t + np.array([-v[1], v[0]]) * rng.normal(0, 0.12) * t * (1 - t) * 4, flat=True)
            d, w = d * np.sign(side), wide * (0.6 + 0.7 * u / L)     # wider and lower the further it runs
            P.h[s.m] += k * rng.uniform(0.8, 1.2) * smooth(-0.1 * L, 0.3 * L, u) * smooth(L, 0.3 * L, u) * (bump(d, w) - 0.7 * bump(d - 1.9 * w, 1.3 * w))      # noqa: F821
    for s in P.sheet.values():
        p = s.p
        kind = next((k for k in WORN if p.name.startswith(k)), None)
        if kind is None:
            continue
        if kind == "sleeve":
            cm, angle = place(s.P, p.side)[:2]
            at = lambda a, c: s.rc[np.argmin((cm - c) ** 2 + (((angle - a + 180) % 360 - 180) * 0.1) ** 2)]
        elif kind == "front":
            at = lambda x, y: s.at_xyz(x * p.side, y)
        elif kind == "back":
            at = lambda u, y: (float(np.interp(y, p.P[p.r0:, p.P.shape[1] // 2, 1], np.arange(p.r0, p.P.shape[0]))), u * (p.P.shape[1] - 1))
        else:
            at = lambda v, u: (p.r0 + v * (p.core[0] - 1), p.c0 + u * (p.core[1] - 1))
        few = WORN[kind] + [((1 - a, b), (1 - c, d)) for (a, b), (c, d) in WORN[kind]] * (kind in ("back", "collar"))
        wide = max(0.13, 1.3 / s.k)                                  # no finer than a texel
        for a, b in few:
            q = s.place([at(*a), at(*b)]) + rng.normal(0, 0.45 if kind in ("front", "sleeve", "back") else 0.25, (2, 2))
            t, v = np.linspace(0, 1, 30)[:, None], q[1] - q[0]
            L, n = np.linalg.norm(v), np.array([-v[1], v[0]])
            q = q[0] + v * t + n * rng.normal(0, 0.10) * t * (1 - t) * 4
            d, u, side = s.line(q, flat=True)
            d = d * np.sign(side) * rng.choice([-1, 1])
            k = high * rng.uniform(0.6, 1.25) * smooth(0, 0.25 * L, u) * smooth(L, 0.25 * L, u)      # noqa: F821
            P.h[s.m] += k * (bump(d, wide) - 0.75 * bump(d - 2.3 * wide, 1.7 * wide))      # noqa: F821
            P.lit[s.m] += 1.0 * k * bump(d, wide)                    # noqa: F821
            P.dark[s.m] += 2.4 * k * bump(d - 2.0 * wide, 1.5 * wide)      # noqa: F821


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2048, "again" in sys.argv)      # noqa: F821
