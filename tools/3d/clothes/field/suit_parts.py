"""What is sewn on the field jacket and worn under it: collar, band over the fastening, pockets, shoulder straps, cuff tabs,
undershirt. Step 2, writes parts.pkl.

Every part is a grid of points (rows, columns, xyz) in centimetres round the standing figure. What is sewn on lies where it
was sewn on the cut (form.py), so it goes along with the folds of the jacket, but is stiffer: it bridges the small ones."""
import pickle

import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import gaussian_filter, gaussian_filter1d

from body import WORK
from clay import normals
from common import common
from form import BAND, CORD_Y, HEM_Y, OPEN_Y, POCKETS, pocket_at, triangles
from stand import matrices, step
from suit_drape import CORD
from surface import Fair, Skin, grid_normals, refine, unit

suit = common("suit_parts")
button, to_centre, jacket_skin, lay_leaf = suit.button, suit.to_centre, suit.jacket_skin, suit.lay_leaf
BAND_DEEP, LOW_BUTTON_Y, SQUARE = suit.BAND_DEEP, suit.LOW_BUTTON_Y, suit.SQUARE      # (the common pieces.py asks for them)

# The collar, open at the neck. Its fold from the front end round to the centre back, and its edge: first the point.
CREST = [(3.5, 142.3, -12.1), (5.5, 144.1, -10.0), (7.3, 146.6, -6.3), (8.35, 148.5, -2.6), (8.3, 149.7, 0.7), (6.8, 150.4, 3.7), (3.9, 150.7, 5.6), (0, 150.7, 6.3)]
POINTS = (9.0, 136.5), (8.7, 136.2)                        # left, right
EDGE = [(11.2, 140.4), (12.2, 145.3, -4.6), (12.0, 146.4, -0.8), (11.0, 146.9, 2.8), (8.4, 146.4, 6.2), (4.7, 145.3, 8.2), (0, 144.8, 8.9)]
FLAPS = dict(chest=(4.7, 1.0, 1.0), skirt=(4.9, 0.9, 1.0))       # height at the ends, how much longer in the middle, radius of the corners
STRAP = 20.8, 9.6, 5.0, 4.2, 1.5                           # from x to x, width at the sleeve, width at the neck, length of the point
CAUGHT = 0.35                                              # cm of its outer end inside the seam of the sleeve
BUTTON = 26                                                # its button: on this one of its 41 rows, just clear of the collar
SEWN = 0.10                                                # cm that a button's rim lies in the cloth: that is bent, the rim is not
TAB = 8.6, 2.7, 1.75                                       # length, width, its middle from the sleeve's edge
# Creases across the band at the cord: how far above it, height (hollows negative), width, how much the free edge's end is lower
CREASES = [(0.0, -0.10, 0.9, 0.5), (1.55, 0.20, 0.55, 0.9), (2.7, -0.08, 0.5, 1.1), (-1.5, 0.15, 0.50, -0.7), (-2.6, -0.06, 0.5, -0.9)]
NECK_RING = 140.4, 145.9, 147.4                            # height of the undershirt's neck in front, at the sides, behind


class Cloth:
    """The draped jacket, looked up by the places of the cut."""

    def __init__(self, d):
        J, X = d["jacket"], d["laid"]
        self.J, self.X = J, X
        self.N = normals(X, triangles(J.quads()))
        a, y = J.flat()
        self.of = {}
        for s in (1, -1):
            k = np.unique(np.r_[J.g[s]["low"].ravel(), J.g[s]["front"].ravel()])
            self.of[s] = LinearNDInterpolator(np.c_[a[k], y[k]], np.c_[X[k], self.N[k]])
        e = J.g[1]["front"][:, 0]
        self.edge = X[e], self.N[e], J.X[e]

    def at(self, s, a, y):
        """Points and normals at a cm round from the centre front (negative: on the other side), height y on the cut."""
        a, y = np.broadcast_arrays(np.asarray(a, float), np.asarray(y, float))
        q = np.where((a >= 0)[..., None], self.of[s](np.abs(a), y), self.of[-s](np.abs(a), y))
        assert np.isfinite(q).all(), "outside the cut"
        return q[..., :3], unit(q[..., 3:])


def laid(P, n, gap, skin, least=0.12, stiff=0.10, edge=4.0, rounds=3):
    """Cloth lying `gap` over the points P of the jacket, stiff enough to bridge its small folds, and never in it."""
    w = np.array(np.broadcast_to(np.asarray(stiff, float), P.shape[:2]))
    w[0] = w[-1] = w[:, 0] = w[:, -1] = edge
    Q = T = P + n * np.broadcast_to(gap, P.shape[:2])[..., None]
    f = Fair(P, w)
    for _ in range(rounds):
        Q = f(T)
        h, m = skin.height(Q.reshape(-1, 3))
        up = np.maximum(least - h, 0).reshape(P.shape[:2])
        T = T + m.reshape(P.shape) * gaussian_filter(up, 1.0)[..., None] * 1.5
    h, m = skin.height(Q.reshape(-1, 3))
    return Q + (m * np.maximum(least - h, 0)[:, None]).reshape(P.shape)


def joined(*skins):
    return Skin(np.concatenate([k.p for k in skins]), np.concatenate([k.n for k in skins]))


def as_skin(P, like):
    """A part as something to lay the next one on."""
    Q = refine(P, 2)
    n = grid_normals(Q)
    h = (n.reshape(-1, 3) * like.height(Q.reshape(-1, 3))[1]).sum()
    return Skin(Q, n if h > 0 else -n)


# ---------------------------------------------------------------- pockets
def full(name, U, V):
    """How far a pocket's bag stands off the jacket at the shares U, V of its width and height."""
    return 0.26 + (0.55 if name == "chest" else 0.75) * (1 - np.abs(2 * np.clip(U, 0, 1) - 1) ** 3.2) * np.sin(np.pi * np.clip(V, 0, 1) ** 1.35) ** 0.6


def bag(c, s, name, skin):
    """A patch pocket: rows down from the mouth, columns outwards. It stands off the jacket, most near its lower end."""
    _, wide, high, _ = POCKETS[name]
    v, u = np.linspace(0, 1, 49), np.linspace(0, 1, 45)
    V, U = np.meshgrid(v, u, indexing="ij")
    r = 0.9                                                            # its lower corners are a little rounded
    ins = np.where(V * high > high - r, r - np.sqrt(np.clip(r * r - (V * high - high + r) ** 2, 0, None)), 0)
    A, Y = pocket_at(name, ins + U * (wide - 2 * ins), V * high)
    P, n = c.at(s, A, Y)
    return laid(P, n, full(name, U, V), skin)


def flap(c, s, name, skin):
    """Its flap: rows down from the seam above the mouth, columns outwards; the lower edge runs to a blunt point."""
    _, wide, deep, _ = POCKETS[name]
    end, more, r = FLAPS[name]
    v, u = np.linspace(0, 1, 27), np.linspace(0, 1, 49)
    V, U = np.meshgrid(v, u, indexing="ij")
    w = wide + 0.7
    high = 1.0 + end + more * (1 - np.abs(2 * U - 1))
    x = U * w
    side = np.minimum(x, w - x)
    high = high - np.where(side < r, r - np.sqrt(np.clip(r * r - (r - side) ** 2, 0, None)), 0)
    A, Y = pocket_at(name, x - 0.35, V * high - 1.0)
    P, n = c.at(s, A, Y)
    v = V * high - 1.0
    under = gaussian_filter(np.where(v > 0, full(name, (x - 0.35) / wide, v / deep), 0.0), 2.0, mode="nearest")
    curl = 0.10 * V + 0.16 * V ** 3 * np.abs(2 * U - 1) ** 2
    return laid(P, n, 0.24 + under + curl, skin, least=0.20, stiff=0.25)


# ---------------------------------------------------------------- the band over the fastening
def band(c, skin):
    """Rows up from the hem, columns from its free edge (on the wearer's right) to its seam. Where the jacket opens it goes
    on along the left edge and turns with it."""
    y = np.r_[np.linspace(HEM_Y + 0.35, OPEN_Y - 2.0, 112), np.linspace(OPEN_Y - 2.0, 141.0, 26)[1:]]
    u = np.linspace(0, 1, 17)
    X, N, cut = c.edge
    e = np.interp(y, cut[:, 1], cut[:, 0])                             # the opened edge on the cut
    t = step((y - OPEN_Y + 2.0) / 7.0)
    a0, a1 = -BAND * (1 - t) + (e - 0.30) * t, BAND * (1 - t) + (e + 2 * BAND - 0.3) * t
    A = a0[:, None] + (a1 - a0)[:, None] * u
    Y = np.repeat(y[:, None], len(u), 1)
    on = (A >= e[:, None]) | (Y <= OPEN_Y - 1.0)
    P, n = np.zeros(A.shape + (3,)), np.zeros(A.shape + (3,))
    P[on], n[on] = c.at(1, A[on], Y[on])
    for i in np.where(~on.all(1))[0]:                                  # what stands over the edge goes straight on from it
        k = np.where(on[i])[0]
        j0, j1 = k[0], k[2]
        way = (P[i, j0] - P[i, j1]) / (A[i, j0] - A[i, j1])
        P[i, ~on[i]] = P[i, j0] + (A[i, ~on[i]] - A[i, j0])[:, None] * way
        n[i, ~on[i]] = n[i, j0]
    # It is three layers thick, but soft: where the cord draws the waist in, it dips and creases with it. Between its press
    # studs the free edge stands off a little.
    waist = np.exp(-((y - CORD_Y + CORD["low"]) / 5.0) ** 2)[:, None]
    gap = 0.30 + 0.08 * np.sin(np.pi * u)[None] ** 0.5 + 0.10 * (1 - u)[None] ** 2 * np.sin(np.pi * ((y - HEM_Y - 1.5) / 14.0) % np.pi)[:, None] ** 2 * (y < OPEN_Y)[:, None]
    for at, high, wide, lean in CREASES:
        gap = gap + high * np.exp(-((y[:, None] - CORD_Y + CORD["low"] - at - lean * (u - 0.5)[None]) / wide) ** 2)
    return laid(P, n, gap, skin, least=0.14, stiff=0.03 + 0.50 * waist, edge=0.12)


# ---------------------------------------------------------------- shoulders and cuffs
def strap(c, s, skin):
    """Shoulder strap: rows from the seam of the sleeve to its point at the neck, columns from the front to the back."""
    x0, x1, w0, w1, tip = STRAP
    p = np.linspace(0, 1, 41)
    x = x0 + (x1 - x0) * p
    t = np.linspace(-1, 1, 15)
    half = (w0 + (w1 - w0) * p) / 2
    long = (x0 - x) * 1.05
    left = long[-1] - long
    half = half * np.where(left < tip, 0.16 + 0.84 * (left / tip), 1) if tip else half
    z = np.interp(x, [9, 13, 17, 21], [-2.6, -2.9, -3.1, -3.2])[:, None] + half[:, None] * t
    x = np.repeat(x[:, None], len(t), 1)
    g = refine(c.X[c.J.g[s]["sleeve"][:40]], 2, True)
    top = Skin(np.r_[skin.p, g.reshape(-1, 3)], np.r_[skin.n, unit(refine(c.N[c.J.g[s]["sleeve"][:40]], 2, True)).reshape(-1, 3)])
    m = (top.n[:, 1] > 0.12) & (top.p[:, 1] > 132)
    top = Skin(top.p[m], top.n[m])
    _, i = Skin(top.p * [1, 0, 1], top.n).tree.query(np.stack([x * s, 0 * x, z], -1).reshape(-1, 3), 8)
    d = np.linalg.norm((top.p[i] - np.stack([x * s, 0 * x, z], -1).reshape(-1, 1, 3)) * [1, 0, 1], axis=2)
    w = 1 / (d ** 2 + 0.02)
    P = np.stack([(x * s).ravel(), (top.p[i][..., 1] * w).sum(1) / w.sum(1), z.ravel()], 1).reshape(x.shape + (3,))
    # there the shoulder drops off steeply: the strap goes on down it to the seam, and a finger's breadth of it into the sleeve
    seam = c.X[c.J.hole[s]]
    seam = seam[seam[:, 1] > 137]
    seam = seam[np.argsort(seam[:, 2])]
    end = np.stack([np.interp(P[0, :, 2], seam[:, 2], seam[:, k]) for k in range(3)], 1)
    down = P[0] + (end - P[0]) * np.linspace(1, 0, 9)[:-1, None, None]
    down = top.press(down.reshape(-1, 3), 0.0).reshape(down.shape)
    down[0] = end
    past = end + unit(end - down[1]) * CAUGHT
    P = np.r_[top.press(past, 0.0)[None], down, P]
    a = np.r_[np.zeros((1, len(t))), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]
    P = np.stack([np.stack([np.interp(p * a[-1, k], a[:, k], P[:, k, q]) for q in range(3)], 1) for k in range(len(t))], 1)
    n = top.height(P.reshape(-1, 3))[1].reshape(P.shape)
    a = p[:, None] * a[-1]                                           # cm from its outer end
    gap = np.interp(a, [0, 1.6, 4.0, a[-1].max()], [0.15, 0.27, 0.33, 0.28]) - 0.03 * t ** 2      # close to the cloth at the seam, but over it: its dark edge must not show
    Q = laid(P, n, gap, top, stiff=0.4, edge=1.0)
    return Q - n * (0.62 * step(1 - a / 0.3))[..., None]           # the seam has caught it: just past it the end goes down through the cloth


def tab(c, s):
    """Tab on the cuff: rows round the wrist to its point, columns towards the hand."""
    g = c.J.g[s]["sleeve"]
    P, N = refine(c.X[g], 2, True)[:, :-1], unit(refine(c.N[g], 2, True))[:, :-1]
    k = P.shape[1]
    ring = np.linalg.norm(np.diff(P[-9], axis=0), axis=1).mean()
    up = np.linalg.norm(np.diff(P[-30:, 0], axis=0), axis=1).mean()
    long, wide, mid = TAB
    r = np.linspace(0, 1, 25)
    t = np.linspace(-1, 1, 11)
    left = (1 - r) * long
    half = wide / 2 * np.where(left < 1.3, 0.15 + 0.85 * left / 1.3, 1)
    # it starts at the seam behind the arm and points forwards over the outside
    start = (c.J.h.nu + c.J.h.ns + 18) * 2
    col = start + r * long / ring
    row = len(P) - 1 - (mid + half[:, None] * t) / up
    col = np.repeat(col[:, None], len(t), 1)
    i, j = np.floor(row).astype(int), np.floor(col).astype(int)
    f, h = (row - i)[..., None], (col - j)[..., None]
    at = lambda a: (a[i, j % k] * (1 - f) + a[np.minimum(i + 1, len(a) - 1), j % k] * f) * (1 - h) + (a[i, (j + 1) % k] * (1 - f) + a[np.minimum(i + 1, len(a) - 1), (j + 1) % k] * f) * h
    q, n = at(P), unit(at(N))
    on = Skin(P, N)
    Q = laid(q, n, 0.30, on, least=0.2, stiff=0.05, edge=0.2)
    # stiff as it is, its ends would stand off the round cuff: one is caught in the seam, the other buttoned down
    h, m = (k.reshape(Q.shape[:2] + (-1,)) for k in on.height(Q.reshape(-1, 3)))
    first, last = step((1.2 - r * long) / 1.2)[:, None, None], step((2.2 - left) / 1.6)[:, None, None]
    return Q - m * (first * (h + 0.15) + last * (h - 0.20))


# ---------------------------------------------------------------- the collar
def collar(c, skin):
    """Rows from the left point round the neck to the right one, columns from the fold to the edge."""
    nc, nw = 57, 23
    crest, edge = [], []
    for s, point in zip((1, -1), POINTS):
        m = np.array([s, 1.0, 1.0])
        base = Skin(skin.p * m, skin.n * m)
        front = base.press(base.drop(*np.array([point, EDGE[0]]).T), 0.45)
        front[1] = base.press(front[1:], 0.75)
        side = base.press(np.array(EDGE[1:]), 0.45)
        side[-1, 0] = 0
        o = to_centre(np.r_[front, side], nc)
        o[1:] = base.press(o[1:], 0.40, lift_only=True)
        o[-1, 0] = 0
        crest.append(to_centre(CREST, nc) * m)
        edge.append(o * m)
    mid = (edge[0][-1] + edge[1][-1]) / 2
    f = step((np.arange(nc) / (nc - 1) - 0.6) / 0.4)[:, None]
    edge = [e + (mid - e[-1]) * f for e in edge]
    crest, edge = (np.r_[a, b[-2::-1]] for a, b in (crest, edge))
    # a cut edge is a clean line: it does not follow every hollow of the jacket under it. The points stay sharp.
    k = np.arange(len(edge))
    calm = np.stack([gaussian_filter1d(edge[:, i], 5.0, mode="nearest") for i in range(3)], 1)
    ends = np.minimum(k, k[::-1])[:, None]
    edge = calm + (edge - calm) * np.exp(-(ends / 4.0) ** 2)
    P = lay_leaf(skin, crest, edge, nw, 0.45, 0.55, reach=1.8)
    w = np.linspace(0, 1, nw)
    n = grid_normals(P)
    n *= np.sign((n * skin.height(P.reshape(-1, 3))[1].reshape(P.shape)).sum())
    at = np.abs(np.linspace(-1, 1, len(P)))
    soft = 0.18 * np.sin(np.pi * w ** 0.8)[None] * (0.8 + 0.2 * np.cos(9 * at)[:, None])      # soft cloth, never ironed: it bows
    dent = -0.07 * np.exp(-((at[:, None] - 0.80 + 0.10 * w) / 0.05) ** 2) * np.sin(np.pi * w) - 0.06 * np.exp(-((at[:, None] - 0.55 - 0.06 * w) / 0.06) ** 2) * np.sin(np.pi * w)
    return P + n * (soft + dent)[..., None]


def stand(c, P, deep=0.35):
    """The inside of the collar, from the fold down to the seam at the neck: rows like the collar's, columns downwards."""
    J, X = c.J, c.X
    h = J.h
    e = np.r_[J.g[1]["front"][h.corner:, 0], J.g[1]["back"][-1, h.nf + 1:]]
    o = np.r_[J.g[-1]["front"][h.corner:, 0], J.g[-1]["back"][-1, h.nf + 1:]]
    low = np.r_[X[e], X[o][-2::-1]]
    a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(low, axis=0), axis=1))]
    b = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, 0], axis=0), axis=1))]
    low = np.stack([np.interp(b / b[-1] * a[-1], a, low[:, i]) for i in range(3)], 1)
    to = unit((np.array([0, 0, -4.0]) - low) * [1, 0, 1])
    foot, top = low + to * deep - [0, 0.5, 0], P[:, 0] + to * 0.12
    w = np.linspace(0, 1, 11)[None, :, None]
    return top[:, None] * (1 - w) + foot[:, None] * w + (to * 0.18)[:, None] * np.sin(np.pi * w)


# ---------------------------------------------------------------- the undershirt
def chest(X, Y):
    """Depth of the body as it is, seen from the front."""
    from occlusion import cast
    from suit_drape import FLEX, body_under
    V, T, _ = body_under(matrices(**FLEX), ())
    q = np.stack([X.ravel(), Y.ravel(), np.full(X.size, -25.0)], 1)
    z = -25.0 + cast(q, np.tile([0, 0, 1.0], (X.size, 1)), V, T, 40.0)
    return np.where(z < 5, z, 5.0).reshape(X.shape)


def neck_ring(t, down=0.0):
    """The undershirt's neck: t: degrees round, 0 in front; down: cm below it on the body."""
    from occlusion import cast
    from suit_drape import FLEX, body_under
    V, T, _ = body_under(matrices(**FLEX), ())
    f, s, b = NECK_RING
    k = np.abs(t) / 90
    y = np.where(k < 1, f + (s - f) * step(k * 0.5) * 2, s + (b - s) * np.sin(np.pi / 2 * np.clip(k - 1, 0, 1))) - down
    way = np.stack([np.sin(np.radians(t)), 0 * t, -np.cos(np.radians(t))], 1)
    o = np.stack([0 * t, y, np.full(len(t), -4.0)], 1)
    r = cast(o + way * 20, -way, V, T, 20.0)
    r = gaussian_filter1d(20 - r, 2.0, mode="nearest")
    return o + way * r[:, None], way


def undershirt():
    """Its front, and the ribbed band round the neck."""
    t = np.linspace(-125, 125, 101)
    top, way = neck_ring(t)
    rib = np.stack([neck_ring(t, d)[0] + way * g for d, g in ((0, 0.22), (0.5, 0.40), (1.1, 0.42), (1.7, 0.40), (2.2, 0.26))], 0)
    low = rib[-1]
    u, v = np.meshgrid(np.linspace(-1, 1, 81), np.linspace(0, 1, 70))
    X = 7.6 * u
    k = (t >= 0) & (t < 88)
    y1 = np.interp(np.abs(X[0]), low[k, 0], np.minimum(low[k, 1], 142.6)) + 0.25
    y1 = np.where(np.abs(X[0]) > 7.2, y1.max() - 0.35 * (np.abs(X[0]) - 7.2), y1)
    Y = 127.0 + v * (y1 - 127.0)
    Z = gaussian_filter(np.minimum(chest(X, Y), -8.0), (3, 3), mode="nearest") - 0.35
    for x0, x1, h, w in ((2.4, 1.2, 0.22, 0.8), (-3.4, -1.6, 0.25, 0.9), (5.2, 3.6, 0.2, 1.0), (-0.4, -0.3, 0.12, 0.7)):      # it hangs in soft folds from the band
        Z -= h * v ** 0.6 * np.exp(-((X - (x1 + (x0 - x1) * v)) / w) ** 2)
    return np.stack([X, Y, Z], -1), rib


def main():
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))
    c = Cloth(d)
    both, parts = jacket_skin(d, 0), {}
    for s, t in ((1, "l"), (-1, "r")):
        skin = jacket_skin(d, s)
        for name in POCKETS:
            parts["%s_bag_%s" % (name, t)] = b = bag(c, s, name, skin)
            parts["%s_flap_%s" % (name, t)] = flap(c, s, name, joined(skin, as_skin(b, skin)))
        parts["strap_" + t] = e = strap(c, s, skin)
        n = unit(np.cross(e[BUTTON, 9] - e[BUTTON, 5], e[BUTTON + 3, 7] - e[BUTTON - 3, 7]))
        n *= np.sign(n[1])
        parts["button_strap_" + t] = button(e[BUTTON, 7] - n * SEWN, n, 0.85, 0.30 + SEWN)
        parts["tab_" + t] = e = tab(c, s)
        ends = [c.X[c.J.g[s]["sleeve"][i]].mean(0) for i in (-12, -1)]
        parts["cuff_axis_" + t] = np.array([ends[1], unit(ends[1] - ends[0])])
        n = unit(np.cross(e[-6, 7] - e[-6, 3], e[-3, 5] - e[-9, 5]))
        n *= np.sign((n * (e[-6, 5] - c.X[c.J.g[s]["sleeve"][-9]].mean(0))).sum())
        parts["button_tab_" + t] = button(e[-6, 5] - n * SEWN, n, 0.75, 0.28 + SEWN)
    parts["band"] = band(c, both)
    parts["collar"] = p = collar(c, joined(both, *(as_skin(parts[k], both) for k in ("band", "strap_l", "strap_r"))))
    parts["stand"] = stand(c, p)
    parts["shirt_front"], parts["rib"] = undershirt()
    for t, leg in suit.trouser_legs(d).items():
        parts["trousers_" + t] = leg
    pickle.dump(parts, open(WORK + "/parts.pkl", "wb"))
    print("%d parts" % len(parts))


if __name__ == "__main__":
    main()
