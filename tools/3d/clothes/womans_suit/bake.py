"""The textures of the woman's suit: her own seams, darts, pockets, buttons and blouse; light, paint and files as the common bake.py."""
import sys

import numpy as np

from hers import hers

# The skirt stands where the men's trousers do: its shadow under the jacket stays faint, and it has no inside of a leg to darken.
hers(globals(), main=False,
     swap=[('legs = np.char.startswith(names, "trousers")', 'legs = np.char.startswith(names, "skirt")'),
           ('if p.name.startswith("trousers")])', 'if p.name.startswith("skirt")])'),
           ("v = tx.rc[:, 1] / (trousers.PANEL * trousers.FINE)", "v = np.full(len(tx.t), 2.0)"),
           # the hollows of the sleeves less dark: with crossed arms they looked like stains. The cloth less uneven, for the same reason on
           # light colours. The blouse less white, with more painted light and shade on its folds: white cloth burns out in the game's
           # light, and only what is well below white still shows a form
           ("k = np.where(legs, 0.48, 1.05)", "k = np.where(legs, 0.48, 0.80)"),
           ("(0.010 * noise(tx, rng, 9 * px) + 0.012 * noise(tx, rng, 22 * px))", "(0.007 * noise(tx, rng, 9 * px) + 0.004 * noise(tx, rng, 22 * px))"),
           ("np.clip(-c3 / 0.35, 0, 1) * 0.30", "np.clip(-c3 / 0.35, 0, 1) * 0.20"), ("(0.16 * ridge + P.lit)", "(0.19 * ridge + P.lit)"),
           ("(1 - 0.40 * valley) * (1 + 0.45 * lit) * dark, 0, 1.05)", "(1 - 0.62 * valley) * (1 + 0.85 * lit + 0.10 * ridge) * dark, 0, 2.0)"),
           ("white = LINEN * w", "white = LINEN * soft(w)"), ("N = tx.bend(tx.N, P.h)", "N = facing(tx, tx.bend(tx.N, P.h))"),
           ('dds.save(str(out / (NAME + "_masks.dds")), tx.spread(tx.image(mask)) * 255, "DXT5")', 'save_mask(out / (NAME + "_masks.dds"), tx.spread(tx.image(mask)))'),
           ("(np.array([1.0, 0.99, 0.965])", "(np.array([1.0, 0.976, 0.957])"), ("np.array([0.0, 0.05, 0.13])", "np.array([0.0, 0.065, 0.075])")],
     DART=[(7.6, 113.6), (7.8, 103.6), (8.3, 93.4)],                 # from under the bust over the waist into the pocket flap
     CUFF_BUTTONS=3,
     # her body for the shading, inside the clothes: thighs, hips, waist to chest, neck, head
     PLAIN=[((8.6, 76, -0.6), (8.4, 38, 0.6), 7.4, 5.6), ((-8.6, 76, -0.6), (-8.4, 38, 0.6), 7.4, 5.6), ((-6.0, 84, -1.4), (6.0, 84, -1.4), 8.6, 8.6),
            ((-3.0, 97, -4.6), (-3.6, 119, -5.0), 7.4, 7.8), ((3.0, 97, -4.6), (3.6, 119, -5.0), 7.4, 7.8), ((0, 131, -3.2), (0, 146, -5.2), 4.4, 4.4),
            ((0, 154, -6.2), (0, 161, -5.0), 7.6, 7.6)])
from scipy.ndimage import label                                      # noqa: E402

from folds import blouse_folds                                       # noqa: E402
from form import BREAK_Y, BUTTONS, swing                             # noqa: E402

HOLE = 2.1                                                           # length of a buttonhole
PEARLS = 131.0, 3.3                                                  # the blouse's highest button, from one to the next
shading_common = shading


def save_mask(path, img, coarse=4):
    """The mask with its smaller levels. A thin edge seen from its side takes its colour from a very small one, in which wool, blouse
    and lining are mixed: that shows as light specks on dark cloth. So from level `coarse` on, all is wool but what is wholly blouse."""
    dds.save(str(path), img * 255, "DXT5")
    raw, at, level = bytearray(path.read_bytes()), 128, 0
    while True:
        h, w = img.shape[:2]
        size = max(h // 4, 1) * max(w // 4, 1) * 16
        if level >= coarse:
            blouse = np.clip(img[..., 2] / 0.4 - 1.5, 0, 1)
            raw[at:at + size] = dds.encode(np.stack([1 - blouse, 0 * blouse, blouse, 0 * blouse], -1) * 255.0, "DXT5")
        at, level = at + size, level + 1
        if max(h, w) == 1:
            break
        img = (img[::2, ::2] + img[1::2, ::2] + img[::2, 1::2] + img[1::2, 1::2]) / 4
    assert at == len(raw)
    path.write_bytes(raw)


def soft(w):
    """How light white cloth is painted: rises ever more slowly, so that a fold in full light still has its lighter and darker side."""
    return np.minimum(0.84 * w / (1 + w / 4), 1.0)


def facing(tx, N, free=50, most=75):
    """N, but on the loops of the bow no direction is more than `most` degrees off that of the triangle one sees it on. The few
    triangles cut across tight folds, and there a strip of the far side lay on the near one, black and jagged like a tear."""
    A = tx.G["stand"][tx.T]
    F = unit(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]))
    on = np.isin(tx.piece, [i for i, p in enumerate(tx.pieces) if hasattr(p, "edges")])
    F *= np.sign((F * N)[on].sum())
    c = np.clip((F * N).sum(1), -1, 1)
    a = np.degrees(np.arccos(c))
    b = np.radians(free + (most - free) * np.tanh((a - free) / (most - free)))
    m = on & (a > free)
    N[m] = np.cos(b)[m, None] * F[m] + np.sin(b)[m, None] * unit(N - c[:, None] * F)[m]
    return N


def shading(tx, pieces):
    """The common one, once with each blouse: what only the bow has takes no light from the collar, and nothing that both share
    has the shadow of the bow. The band inside the collar cannot shade its outside: where it touches the fold it left a dark rim."""
    import copy
    has, name = (np.array([getattr(p, k, "") for p in pieces])[tx.piece] for k in ("only", "name"))
    leaf = np.char.startswith(name, "shirt_collar")
    out = np.ones((2, len(tx.t)))
    for hidden, within, m in (("bow", "", (has != "bow") & ~leaf), ("bow", "stand", leaf), ("collar", "", has == "bow")):
        some = copy.copy(tx)
        some.t, some.P, some.N, some.x, some.y, some.piece = (a[m] for a in (tx.t, tx.P, tx.N, tx.x, tx.y, tx.piece))
        there = []
        for p in pieces:
            p = copy.copy(p)
            p.use = p.use & (getattr(p, "only", "") != hidden) & (p.name != within)
            there.append(p)
        out[:, m] = shading_common(some, there)
    # the inside of a white collar is lit by the white cloth opposite; without that it was nearly black. The round collar's lies
    # deeper in the shade than the band's, and the game darkens it once more: at the fold it is painted as light as the outside, and
    # it goes without the close shadow of the leaf that it touches
    row = tx.rc[:, 0] - np.array([getattr(p, "r0", 0) for p in pieces])[tx.piece]
    within, stand = (name == "bow_band") & (row > 15), name == "stand"
    out[:, within] = 0.5 + 0.5 * out[:, within]
    out[0, stand], out[1, stand] = 0.65 + 0.5 * out[0, stand], 0.9
    # its front edge turns in at the throat: when she bends forward, that shows over the fold of the other half as a black speck
    edge = np.where(leaf, smooth(9, 1, row), 0)
    out[0], out[1] = out[0] + edge * (0.65 - 0.5 * out[0]), out[1] + edge * (0.9 - out[1])
    # the front lies flat and deep between the lapels: painted with its plain share of the light it looked like grey cloth under a white collar
    front = np.char.startswith(name, "shirt_front") | np.char.startswith(name, "shirt_yoke")
    out[:, front] = 1.27 * np.clip(out[:, front], 0, 1) ** 0.42
    return out


class Texels(Texels):
    """Blurs every patch of the texture by itself. The common one takes in whatever lies near in the layout; at the width of the
    painted light that made whole pieces up to a tenth lighter or darker with every new layout, one half of a collar unlike the other."""

    def blur(self, a, sigma):
        a, extra = np.asarray(a, np.float32), (1,) * (np.ndim(a) - 1)
        out = np.empty_like(a)
        for k, x, y in self.patches():
            im, on = np.zeros((y.max() + 1, x.max() + 1) + a.shape[1:], np.float32), np.zeros((y.max() + 1, x.max() + 1), np.float32)
            im[y, x], on[y, x] = a[k], 1
            im, on = gaussian_filter(im, (sigma, sigma) + (0,) * len(extra), mode="constant"), gaussian_filter(on, sigma, mode="constant")
            out[k] = im[y, x] / np.maximum(on[y, x], 1e-4).reshape((-1,) + extra)
        return out

    def patches(self):
        """For each patch: its texels, and where they lie in its own small picture."""
        if not hasattr(self, "_patches"):
            self._patches = []
            for i in np.unique(self.piece):
                k = np.nonzero(self.piece == i)[0]
                x, y = self.x[k] - self.x[k].min(), self.y[k] - self.y[k].min()
                on = np.zeros((y.max() + 1, x.max() + 1), bool)
                on[y, x] = True
                part = label(on, np.ones((3, 3)))[0][y, x]
                self._patches += [(k[m], x[m] - x[m].min(), y[m] - y[m].min()) for m in (part == j for j in np.unique(part))]
        return self._patches


class Paint(Paint):
    """Edges and seams as the game's clothes have them: a light line where the cloth is pressed over an edge and beside each seam."""

    def groove(self, s, line, width=0.10, depth=0.05, dark=0.35, flat=False, part=None):
        d, a = super().groove(s, line, width, depth, dark, flat, part)
        k = 1 if part is None else smooth(part[0], part[0] + part[2], a) * smooth(part[1], part[1] - part[2], a)
        self.lit[s.m] += 0.055 * k * bump(d - 3.0 * width, 1.7 * width)
        return d, a

    def stitches(self, s, line, gap=0.55, spacing=0.42, depth=0.018, flat=False):
        d, a = super().stitches(s, line, gap, spacing, depth, flat)
        self.lit[s.m] += 0.13 * bump(d - 0.10, 0.15)
        self.dark[s.m] += 0.07 * bump(d - gap, 0.10)
        return d, a


def path(r, c, n=80):
    """A line on a piece from (row, column) values given at even steps."""
    t = np.linspace(0, 1, n)
    f = lambda v: np.interp(t, np.linspace(0, 1, len(v)), v) if len(v) > 1 else np.full(n, v[0])
    return np.stack([f(np.atleast_1d(np.asarray(r, float))), f(np.atleast_1d(np.asarray(c, float)))], 1)


def curve(pts, n=80):
    """A smooth line through points (row, column)."""
    from scipy.interpolate import PchipInterpolator
    p = np.asarray(pts, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return PchipInterpolator(s, p)(np.linspace(0, s[-1], n))


def turned_up(P, s, line, wide=3.6):
    """The hem's turned-up cloth inside shows as a faint ridge."""
    d = s.line(line)[0]
    P.h[s.m] += 0.016 * smooth(wide, wide - 1.0, d)
    P.lit[s.m] += 0.09 * bump(d - 0.10, 0.15)


def tailor(P, J):
    """Seams, stitching, darts, pockets, buttons and buttonholes of jacket and blouse."""
    h = J.h
    nf, ns, nu, na = h.nf * K, h.ns * K, h.nu * K, h.na * K
    for tag, s in (("l", 1), ("r", -1)):
        f = P.sheet["front_" + tag]
        r0, c0, up = f.p.r0, f.p.c0, f.p.up
        # the piece's borders: side seam, armhole, shoulder
        P.groove(f, path([r0, up], [c0 + nf + ns]))
        P.groove(f, np.r_[path([up], [c0 + nf + ns, c0 + nf], 40), path([up, up + nu], [c0 + nf], 60)], 0.11, 0.07, 0.5)
        P.groove(f, path([up + nu], [c0, c0 + nf]), 0.10, 0.05, 0.3)
        # the front's own side panel, from the armhole down
        P.groove(f, path([up, 0.62 * up, r0], [c0 + nf + 0.30 * ns, c0 + nf + 0.10 * ns, c0 + nf + 0.02 * ns]), 0.09, 0.045, 0.30)
        dart = curve([f.at_xyz(x * s, y) for x, y in DART])
        L = f.line(dart)[1].max()
        P.groove(f, dart, 0.08, 0.045, 0.32, part=(0.0, L, 3.5))
        # stitching inside the front edge, from the lapel round the corner
        rb = r0 + np.abs(f.p.P[r0:up, c0, 1] - (BREAK_Y - 0.6)).argmin()
        P.stitches(f, path([rb, r0], [c0], 120), 0.45)
        turned_up(P, f, path([r0], [c0, c0 + nf + ns], 120))
    # back: a seam in the middle, one on each side from the armhole over the waist to the hem
    b = P.sheet["back"]
    r0, up, wide = b.p.r0, b.p.up, b.p.P.shape[1] - 1
    for side in (0, wide):
        P.groove(b, path([r0, up], [side]))
    P.groove(b, path([r0, up + nu], [wide / 2]), 0.09, 0.05, 0.32)
    for s, side in ((1, 0), (-1, wide)):
        at = [(up + np.abs(b.p.P[up:up + nu, side, 1] - 123.5).argmin(), side)]
        at += [b.at_xyz(x * s, y, z) for x, y, z in ((11.0, 116.5, 4), (7.4, 108.5, 2), (6.3, 103.0, 1.5), (7.4, 95.0, 5), (9.4, 79.2, 11))]
        P.groove(b, curve(at, 120), 0.09, 0.05, 0.32)
    turned_up(P, b, path([r0], [0, wide], 120))
    for tag in "lr":
        v = P.sheet["sleeve_" + tag]
        W = v.p.P.shape[1] - 1
        # armhole: the sleeve's head swells over the seam
        d = v.line(path([0], [0, W], 160))[0]
        P.h[v.m] += -0.07 * bump(d, 0.13) + 0.045 * bump(d - 0.9, 0.7)
        P.dark[v.m] += 0.5 * bump(d, 0.14)
        for c in (0, W):                                             # the seam along the elbow is the piece's border
            P.groove(v, path([0, na], [c]), 0.09, 0.045, 0.28)
        turned_up(P, v, path([na], [0, W], 100), 3.0)
        cuff_buttons(P, v, W, na, 1 if tag == "l" else -1)
        s = P.sheet["lapel_" + tag]
        e, k = edges(s), int(s.p.kw / (s.p.core[1] - 1) * 40)
        P.stitches(s, e["last"], 0.45)
        P.stitches(s, e["bottom"][k:], 0.45)
        P.groove(s, e["bottom"][:k + 1], 0.10, 0.07, 0.55)
        pocket(P, P.sheet["flap_" + tag], P.sheet["front_" + tag])
    s = P.sheet["collar"]
    e, k = edges(s), int(s.p.kw / (s.p.core[1] - 1) * 40)
    P.stitches(s, e["last"], 0.45)
    for side in ("top", "bottom"):
        P.stitches(s, e[side][k:], 0.45)
        P.groove(s, e[side][:k + 1], 0.10, 0.07, 0.55)
    f = P.sheet["front_l"]
    for i, y in enumerate(BUTTONS):                                  # each button sits at the front end of its hole
        x = float(swing(y))
        buttonhole(P, f, f.at_xyz(x - 0.2, y), f.at_xyz(x + HOLE, y - 0.04))
        holes(P, P.sheet["button_%d" % i], 1.1)
    blouse(P, na)
    skirt_seams(P)


def pocket(P, s, f):
    """A flap with its stitching, and the jet of the pocket's mouth above it on the front."""
    e = edges(s)
    P.stitches(s, np.r_[e["first"], e["bottom"], e["last"][::-1]], 0.45)
    top = np.array([s.p.P[int(r), int(c)] for r, c in e["top"][::3]])
    d, u, _ = f.line(np.array([f.at_xyz(*q) for q in top]))
    o = np.argsort(np.abs(top[:, 0]))
    above = f.P[:, 1] > np.interp(np.abs(f.P[:, 0]), np.abs(top[o, 0]), top[o, 1]) - 0.4
    L = u.max()
    k = smooth(0, 0.2, u) * smooth(L, L - 0.2, u) * above
    P.h[f.m] += k * (0.045 * smooth(0.55, 0.43, d) - 0.05 * bump(d - 0.55, 0.07))
    P.dark[f.m] += k * 0.40 * bump(d - 0.55, 0.09) + 0.35 * above * bump(d, 0.12)


def cuff_buttons(P, v, W, na, s):
    """Small buttons beside the seam at the back of the wrist, and the slit that they close."""
    ring = v.p.P[na - 9, :W]
    step = np.linalg.norm(np.diff(ring[:3], axis=0), axis=1).mean()
    n = int(1.5 / step)
    col = (lambda cm: cm / step) if (ring[n, 0] - ring[-n, 0]) * s > 0 else (lambda cm: W - cm / step)
    down = np.linalg.norm(np.diff(v.p.P[na - 60:na + 1, int(col(1.2)) % W], axis=0), axis=1).mean()
    for i in range(CUFF_BUTTONS):
        button(P, v, (na - (2.4 + 1.45 * i) / down, col(1.15)), 0.58, 0.13)
    d, u, _ = v.line(path([na - 7.6 / down, na], [col(0.12)]))
    P.dark[v.m] += 0.45 * bump(d, 0.10)
    P.h[v.m] += 0.05 * smooth(0.0, 0.12, d) * smooth(3.0, 0.4, d) * smooth(0, 0.6, u)


def blouse(P, na):
    """Its opening in front, a plain edge with small covered buttons; the stitching of collar and cuffs. Under a bow it has none."""
    for name in ("shirt_front", "shirt_front_bow"):
        s = P.sheet[name]
        P.h[s.m] += 0.8 * blouse_folds(s.P)                          # its thin cloth folds more sharply than the mesh can show
        off = -0.85 - s.P[:, 0]                                      # her left half lies on top, its edge a little past the buttons
        P.h[s.m] += 0.035 * smooth(0.06, -0.06, off) * smooth(-3.5, -0.5, off)
        P.dark[s.m] += 0.20 * bump(np.clip(off, 0, None), 0.10) * smooth(-0.11, 0.03, off)      # over two texels: a hard start showed as a staircase
    s = P.sheet["shirt_front"]
    for y in np.arange(PEARLS[0], 119, -PEARLS[1]):
        covered(P, s, s.at_xyz(0, y))
    for tag in "lr":
        s = P.sheet["shirt_collar_" + tag]
        P.stitches(s, edges(s)["last"], 0.40, 0.22, 0.012)
        c = P.sheet["cuff_" + tag]
        nr, nw = c.p.P.shape[0] - 5, c.p.P.shape[1] - 1
        P.stitches(c, path([nr - 1], [0, nw]), 0.5, 0.22, 0.012)


def covered(P, s, at, r=0.44):
    """A small button covered with the blouse's own cloth: a dome, its shadow, a slight pull of the cloth round it."""
    d = np.hypot(*(s.q - s.place(at)[0]).T)
    P.h[s.m] += 0.20 * np.sqrt(np.clip(1 - (d / (r + 0.03)) ** 2, 0, 1)) - 0.012 * bump(d - r - 0.20, 0.16)
    P.dark[s.m] += 0.32 * bump(np.clip(d - r, 0, None), 0.11) * smooth(r - 0.10, r + 0.04, d)
    P.lit[s.m] += 0.05 * smooth(r, 0.4 * r, d)


def skirt_seams(P):
    """Side seams, the seam behind with its pleat, the hem."""
    s = P.sheet["skirt"]
    R, C = s.p.P.shape[0] - 1, s.p.P.shape[1] - 1
    for c in (C / 4, 3 * C / 4):
        P.groove(s, path([0, R], [c], 120), 0.09, 0.05, 0.32)
    for c in (0, C):                                                 # the back's middle is the piece's border
        P.groove(s, path([0, R], [c], 120), 0.09, 0.05, 0.32)
    cm = np.linalg.norm(np.diff(s.p.P[:, 6], axis=0), axis=1).mean()
    top = R - 17.0 / cm
    d, u, _ = s.line(path([top, R], [0.3]))                          # the pleat: one side laps over the other
    P.h[s.m] += 0.09 * smooth(0.0, 0.10, d) * smooth(5.0, 0.4, d) * smooth(0, 1.5, u) * (s.c < C / 2)
    P.dark[s.m] += 0.40 * bump(d, 0.13) * smooth(0, 1.0, u)
    turned_up(P, s, path([R], [0, C], 160), 4.2)


def legwork(P):
    """No trousers here."""


def limbs(tx):
    """The folds of the sleeves for each of their texels, and which texels those are."""
    out, on, n = np.zeros((len(tx.t), 5), np.float32), np.zeros(len(tx.t), bool), 30
    for i, p in enumerate(tx.pieces):
        if p.name.startswith("sleeve"):
            f = bends(*(np.concatenate([x[:, -n - 1:-1], x, x[:, 1:n + 1]], 1) for x in (p.P, p.n)))
            m = tx.piece == i
            at = [np.clip(x, 0, k - 1) for x, k in zip(tx.rc[m].T, f.shape)]
            out[m] = np.stack([map_coordinates(f[..., c], at, order=1) for c in range(5)], 1)
            on |= m
    return out, on


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2048, "again" in sys.argv)
