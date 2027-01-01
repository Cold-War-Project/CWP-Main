"""What is sewn on the Zhongshan tunic: the turn-down collar, the band it stands on and the strip of white linen inside it; four patch
pockets with their flaps; nine plain buttons. Step 2; with `again` the trousers of the last run are kept.

Every part is a grid of points (rows, columns, xyz) in centimetres round the standing figure, as in the common file.
"""
import pickle
import sys

import numpy as np
from scipy.interpolate import RectBivariateSpline
from scipy.ndimage import gaussian_filter, gaussian_filter1d

from form import BUTTONS, EDGE_X, TURN
from garment import common

common(globals())

# The collar from the middle in front to the middle behind: its fold, and the edge of what is turned down, which begins with the point
# and lies on the cloth (the first two: front view).
CREST = [(0.20, 146.1, -11.75), (3.0, 147.15, -10.7), (5.6, 149.0, -7.3), (6.65, 150.9, -2.9), (6.05, 151.65, 0.3), (3.6, 152.05, 2.4), (0, 152.15, 3.05)]
POINT = 2.70, 141.0
EDGE = [(5.5, 142.0), (8.0, 144.3, -8.9), (8.95, 146.8, -4.3), (8.75, 147.7, 0.2), (7.0, 147.7, 3.5), (3.9, 147.3, 5.3), (0, 147.1, 5.8)]
TIP = 0.6                                                            # its points are a little rounded: the radius
LINER = 0.22                                                         # how far the white linen looks out above the fold
BAND = 4.0                                                           # the band is seen between the collar's ends only: so far to each side (5.2 came out through a child's collar)

# Pockets. The bag: its inner upper corner (cm round from the centre front, height), width, height, radius of the lower corners, how much
# it widens downwards on each side, how far it stands off at its edges and how much more in its middle. The flap: how far it begins above
# the bag's mouth, stands over at each side, how high it is at the sides, and the radius of its corners.
BREAST = dict(at=(5.3, 127.7), wide=11.4, high=14.3, round=1.7, spread=0.0, off=(0.30, 0.34), flap=(0.9, 0.20, 4.0, 0.7))
SIDE = dict(at=(6.5, 95.0), wide=16.2, high=18.9, round=2.0, spread=0.5, off=(0.75, 1.0), flap=(1.0, 0.25, 5.9, 1.3))
TILT = 0.018                                                         # the side pockets hang a little lower towards the back
PEAK = 1.45, 0.42                                                    # the breast flap's edge comes to a point in the middle: how far down, and how much the corners hang
R_FRONT, R_SMALL = 1.05, 0.82                                        # radius of the front buttons, of those on the flaps
AT_FLAP = dict(breast=0.65, side=0.70)                               # where on the flap's middle line its button sits: cloth all round it


# ---------------------------------------------------------------- places on the cloth
class Front:
    """Places on one front by cm round from the centre front, and height."""

    def __init__(self, d, s):
        self.s, self.skin = s, jacket_skin(d, s)                     # noqa: F821
        self.low = self.table(d, np.arange(72.0, 124.6, 0.5), 27.5)
        x, y = np.linspace(-1.5, 18.5, 201), np.arange(108, 136.1, 0.5)      # the chest: as one sees it from the front
        X, Y = np.meshgrid(x, y)
        Z = self.skin.drop(X.ravel() * s, Y.ravel())[:, 2].reshape(X.shape)
        a = np.c_[np.zeros(len(y)), np.cumsum(np.hypot(np.diff(X, axis=1), np.diff(Z, axis=1)), 1)]
        a -= np.array([np.interp(0, x, r) for r in a])[:, None]
        self.high = self.even(y, a, X, Z, 19.0)

    @staticmethod
    def even(y, a, X, Z, far):
        t = np.linspace(-1.2, far, 203)
        return [RectBivariateSpline(y, t, np.array([np.interp(t, r, q) for r, q in zip(a, Q)]), kx=3, ky=3, s=0.02) for Q in (X, Z)]

    def table(self, d, y, far):
        g = refine(d["laid"][d["jacket"].g[self.s]["low"]], 2)       # noqa: F821
        X, Z = (np.stack([np.interp(y, g[:, j, 1], g[:, j, k]) for j in range(g.shape[1])], 1) for k in (0, 2))
        X = X * self.s
        a = np.c_[np.zeros(len(y)), np.cumsum(np.hypot(np.diff(X, axis=1), np.diff(Z, axis=1)), 1)]
        a -= np.array([np.interp(0, x[:40], r[:40]) for x, r in zip(X, a)])[:, None]
        return self.even(y, a, X, Z, far)

    def place(self, a, y):
        """Points of the cloth and the way out of it."""
        a, y = np.broadcast_arrays(np.asarray(a, float), np.asarray(y, float))
        x, z = self.low if y.mean() < 108 else self.high
        P = np.stack([x(y, a, grid=False) * self.s, y, z(y, a, grid=False)], -1)
        return P, self.skin.height(P.reshape(-1, 3))[1].reshape(P.shape)


def laid(P, n, gap, skin, least=0.14, stiff=0.12, edge=4.0, rounds=3):
    """Cloth lying `gap` over the points P of the tunic, stiff enough to bridge its small folds, and never in it (as on the field jacket)."""
    w = np.array(np.broadcast_to(np.asarray(stiff, float), P.shape[:2]))
    w[0] = w[-1] = w[:, 0] = w[:, -1] = edge
    T = P + n * np.broadcast_to(gap, P.shape[:2])[..., None]
    f = Fair(P, w)                                                   # noqa: F821
    for _ in range(rounds):
        Q = f(T)
        h, m = skin.height(Q.reshape(-1, 3))
        T = T + m.reshape(P.shape) * gaussian_filter(np.maximum(least - h, 0).reshape(P.shape[:2]), 1.0)[..., None] * 1.5
    h, m = skin.height(Q.reshape(-1, 3))
    return Q + (m * np.maximum(least - h, 0)[:, None]).reshape(P.shape)


# ---------------------------------------------------------------- pockets
def rounded(low, high, r):
    """How far a side draws in towards a lower corner of radius r."""
    return np.where(low > high - r, r - np.sqrt(np.clip(r * r - (low - high + r) ** 2, 0, None)), 0)


def down(high, r, n):
    """Shares of a height at which the rows lie: even ones, and round a lower corner of radius r even steps along its arc."""
    return np.r_[np.linspace(0, 1 - r / high, n), 1 - r / high * (1 - np.sin(np.linspace(0, np.pi / 2, 9)[1:]))]


def full(k, U, V):
    """How far a bag stands off the tunic, at shares U, V of its width and height: at its edges by the thickness of its seams, less at its
    mouth, where the flap goes over it, most in the middle of its lower half."""
    rim, more = k["off"]
    U, V = np.clip(U, 0, 1), np.clip(V, 0, 1)
    drag = 1 + 0.24 * np.sin(2 * np.pi * (1.35 * U + 0.60 * V - 0.12))      # it never hangs quite flat
    return rim * (0.3 + 0.7 * step(V * k["high"] / 1.6)) + more * drag * (1 - np.abs(2 * U - 1) ** 2.6) * np.sin(np.pi * V ** 1.4) ** 0.8      # noqa: F821


def bag(front, k):
    """A patch pocket: rows down from its mouth, columns towards the arm."""
    (a0, y0), wide, high = k["at"], k["wide"], k["high"]
    V, U = np.meshgrid(down(high, k["round"], 40), np.linspace(0, 1, 61), indexing="ij")
    ins, more = rounded(V * high, high, k["round"]), k["spread"] * V
    A = a0 - more + ins + U * (wide + 2 * more - 2 * ins)
    P, n = front.place(A, y0 - V * high - TILT * (A - a0) * (k is SIDE))
    return laid(P, n, full(k, U, V), front.skin)


def flap(front, k):
    """Its flap: rows down from its seam, columns towards the arm. On the breast the lower edge swings up from the corners and down to a
    point like a bracket, below it is straight."""
    (a0, y0), wide, (over, beside, side, r) = k["at"], k["wide"], k["flap"]
    V, U = np.meshgrid(down(side, r, 20), np.linspace(-1, 1, 65), indexing="ij")
    u = np.abs(U)
    long = side + (PEAK[0] * np.exp(-(u / 0.36) ** 1.6) + PEAK[1] * step((u - 0.45) / 0.45) if k is BREAST else 0.22 * (1 - u ** 2))      # noqa: F821
    low = V * long
    A = a0 + wide / 2 + U * (wide / 2 + beside - rounded(low, long, r))
    P, n = front.place(A, y0 + over - low - TILT * (A - a0) * (k is SIDE))
    v = low - over                                                   # cm below the bag's mouth
    under = gaussian_filter(np.where(v > 0, full(k, (A - a0) / wide, np.maximum(v, 0) / k["high"]), 0), (1.5, 1.0), mode="nearest")
    gap = 0.20 + 0.10 * step(low / 0.8) + under * step((v + 0.8) / 1.0) + 0.16 * V + 0.12 * V ** 3 * u ** 4      # noqa: F821
    return laid(P, n, gap, front.skin, least=0.18, stiff=0.5)


def sewn_on(c, n, r, thick, lift, into=0.20):
    """A button, its lower rim in the cloth: where that bends under it, one saw between the two and in at the button's back."""
    P = button(c + n * lift, n, r, thick)                            # noqa: F821
    P[-1] -= n * (lift + into)
    return P


def on_middle(P, share):
    """A point on a flap's middle line, and the way out of it there."""
    j = P.shape[1] // 2
    i = int(round(share * (len(P) - 1)))
    n = grid_normals(P)[i, j]                                        # noqa: F821
    return P[i, j], n * (-1 if n[2] > 0 else 1)


# ---------------------------------------------------------------- the collar
def neck_line(d, s, n=241):
    """Where the collar is sewn on, on one side: from the middle in front round to the middle behind."""
    J, X = d["jacket"], d["laid"]
    p = np.r_[X[J.g[s]["front"][TURN:, 0]], X[J.g[s]["back"][-1, J.h.nf + 1:]]] * [s, 1, 1]
    k = np.argmax(p[:, 0] > 0)
    a = p[k - 1] + (p[k] - p[k - 1]) * (0 - p[k - 1, 0]) / (p[k, 0] - p[k - 1, 0])
    return to_centre(np.r_[a[None], p[k:]], n)                       # noqa: F821


def outer_skin(d):
    """Both fronts and the back as one lays something on them: where the left front covers the right one, only the left one counts."""
    a, b = jacket_skin(d, 1), jacket_skin(d, -1)                     # noqa: F821
    free = (b.p[:, 0] < EDGE_X - 0.1) | (b.p[:, 2] > 0)
    return Skin(np.r_[a.p, b.p[free]], np.r_[a.n, b.n[free]])        # noqa: F821


def collar(d, half=65, across=23):
    """What is turned down, in one piece: rows from the end at the wearer's left round the back to the other end, columns from the fold to
    the edge. It stands off the band in a soft curve and lies on the tunic below the seam."""
    skin = outer_skin(d)
    crest, edge = to_centre(CREST, half), []                         # noqa: F821
    for s in (1, -1):
        m = np.array([s, 1.0, 1.0])
        on = Skin(skin.p * m, skin.n * m)                            # noqa: F821
        front = on.press(on.drop(*np.array([POINT, EDGE[0]]).T), 0.40)
        side = on.press(np.array(EDGE[1:]), 0.40)
        side[-1, 0] = 0
        e = to_centre(np.r_[front, side], half)                      # noqa: F821
        e[1:] = on.press(e[1:], 0.38, lift_only=True)
        e[-1, 0] = 0
        edge.append(e)
    even = (edge[0] + edge[1]) / 2                                   # both halves alike, though one front lies on the other
    k = np.arange(half)
    calm = np.stack([gaussian_filter1d(even[:, i], 2.5, mode="nearest") for i in range(3)], 1)      # a cut edge is a clean line
    even = calm + (even - calm) * np.exp(-(k / 2.5) ** 2)[:, None]
    even[-1, 0] = 0
    both = lambda a: np.r_[a, a[-2::-1] * [-1, 1, 1]]
    P = lay_leaf(skin, both(crest), both(even), across, 0.38, 0.40, reach=1.5, rounds=8)      # noqa: F821
    w = np.linspace(0, 1, across)
    n = grid_normals(P)                                              # noqa: F821
    n = n * np.sign((n * (P - [0, 146, -4])).sum())
    P = P + n * (0.16 * np.sin(np.pi * w ** 0.8))[None, :, None]     # pressed cloth over canvas, but not ironed flat
    P = (P + P[::-1] * [-1, 1, 1]) / 2
    for Q in (P, P[::-1]):                                           # its points: each column begins the later, the closer it is to the edge
        off = np.linalg.norm(Q[0, ::-1] - Q[0, -1], axis=1)[::-1]    # cm from the edge
        for j in np.where(off < TIP)[0]:
            a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q[:, j], axis=0), axis=1))]
            to = a + rounded(-off[j], 0, TIP) * (1 - step(a / 3.0))   # noqa: F821
            Q[:, j] = np.stack([np.interp(to, a, Q[:, j, i]) for i in range(3)], 1)
    return P


def band(d, rows=9, across=33):
    """The band that the collar stands on, as far as one sees it between the collar's ends: rows down from behind the fold to its foot
    and on into the tunic, columns from the wearer's left to the right."""
    half = (across + 1) // 2
    foot = (neck_line(d, 1) + neck_line(d, -1)) / 2
    top = to_centre(CREST, 241)                                      # noqa: F821
    far = lambda a: np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]
    t = np.linspace(0, BAND, half)
    foot, top = (np.stack([np.interp(t, far(a), a[:, i]) for i in range(3)], 1) for a in (foot, top))
    top[:, 0] = foot[:, 0] * top[-1, 0] / foot[-1, 0]                # it closes in the middle
    in_ = -unit((foot - [0, 0, -3.5]) * [1, 0, 1])                   # noqa: F821
    line = [top + in_ * 0.06 - [0, 0.25, 0], top + (foot - top) * 0.5 + in_ * 0.10, foot + in_ * 0.12, foot + in_ * 0.30 - [0, 0.9, 0]]
    P = np.array([spline(np.array(q), rows) for q in zip(*line)]).transpose(1, 0, 2)      # noqa: F821
    return np.concatenate([P[:, ::-1], P[:, 1:] * [-1, 1, 1]], 1)


def liner(d, half=97):
    """The strip of white linen inside the collar: rows from behind the fold over its edge and down inside, then on to the neck, so that one
    does not look down into the tunic. A closed ring, its seam in front."""
    top = to_centre(CREST, half)                                     # noqa: F821
    top[:, 0] = np.maximum(top[:, 0] - 0.20 * np.exp(-(np.arange(half) / 6.0) ** 2), 0)      # the collar's ends part a little, the linen does not
    foot = (neck_line(d, 1, half) + neck_line(d, -1, half)) / 2
    up = unit(top - foot)                                            # noqa: F821
    into = -unit((top - [0, 0, -3.5]) * [1, 0, 1])                   # noqa: F821
    line = [(0.30, -1.3), (0.27, -0.5), (0.25, LINER - 0.10), (0.29, LINER), (0.37, LINER), (0.43, LINER - 0.12), (0.50, -0.6), (0.56, -1.4), (0.64, -2.2), (1.5, -2.75), (3.4, -3.0)]
    P = np.stack([top + into * a + up * b for a, b in line])
    P[-1] = P[-2] + (P[-1] - P[-2]) * np.clip(np.linalg.norm((P[-2] - [0, 0, -3.5]) * [1, 0, 1], axis=1) / 5.4, 0.6, 1)[:, None]
    return np.concatenate([P, P[:, -2::-1] * [-1, 1, 1]], 1)


def main():
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))                # noqa: F821
    parts = dict(collar=collar(d), band=band(d), liner=liner(d))
    for s, t in ((1, "l"), (-1, "r")):
        front = Front(d, s)
        for kind, name in ((BREAST, "breast"), (SIDE, "side")):
            parts["bag_%s_%s" % (name, t)] = bag(front, kind)
            parts["flap_%s_%s" % (name, t)] = P = flap(front, kind)
            c, n = on_middle(P, AT_FLAP[name])
            parts["button_%s_%s" % (name, t)] = sewn_on(c, n, R_SMALL, 0.30, 0.05)
        if s > 0:
            for i, y in enumerate(BUTTONS):
                c = front.skin.drop(np.array([0.0]), np.array([y]))
                n = front.skin.height(c)[1]
                parts["button_%d" % i] = sewn_on(c[0], n[0], R_FRONT, 0.36, 0.08)
    store = WORK + "/parts.pkl"                                      # noqa: F821
    if "again" in sys.argv:                                          # same tunic: the trousers of the last run still fit under it
        last = pickle.load(open(store, "rb"))
        legs = {t: last["trousers_" + t] for t in "lr"}
    else:
        legs = trouser_legs(d)                                       # noqa: F821
    parts.update({"trousers_" + t: leg for t, leg in legs.items()})
    pickle.dump(parts, open(store, "wb"))


if __name__ == "__main__":
    main()
