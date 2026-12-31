"""What is sewn on the tunic and worn under it. Lapels, collar, side flaps, shirt and tie are the suit's with a tunic's outlines;
its own are the breast pockets with pleat and flap, the shoulder straps, ribbons, badges and buttons. Step 2.

Every part is a grid of points (rows, columns, xyz) in centimetres round the standing figure, as in the common file.
"""
import pickle
import sys

import numpy as np

from base import common
from form import BREAK_Y, BUTTONS, EDGE_X
from officer_parts import dome, star

TIP_OF_LAPEL = 11.9, 135.6
common(globals(), GORGE=np.array([4.8, 140.1]), NOTCH=np.array([8.4, 136.8]), POINT=np.array(TIP_OF_LAPEL), TIP2=np.array([10.9, 139.4]),
       LAPEL_EDGE=np.array([(EDGE_X, BREAK_Y - 0.4), (-0.6, 122.0), (3.1, 125.6), (7.5, 130.2), (10.6, 133.7), TIP_OF_LAPEL]),
       COLLAR_FRONT=(11.5, 142.0), FLAP=(7.4, 94.4, 15.4, 6.2, 0.3), SHIRT=(9.6, 3.0, 0.55, None))

# Breast pocket: its inner upper corner (cm round from the centre front, height), width, height, width of the box pleat; its flap:
# height at the sides, how far the point in its middle hangs below that, how far it stands over at each side.
POCKET = 5.2, 126.3, 12.4, 14.6, 3.5
PFLAP = 4.5, 1.0, 0.25
# Shoulder strap: from the sleeve's seam to its point near the collar (distance from the middle, centre line's depth), half widths.
# It lies a little before the shoulder's crest: from the front one sees rank only on what faces forward.
STRAP = (20.4, -4.3), (11.3, -3.6), 2.95, 2.35
STARS = 0.22, 0.47                                                   # where on it, as shares of its length
# Ribbon rows from the bottom up: how many ribbons of 3.4 x 1 cm; they end at the same line near the arm.
RIBBONS, RIBBON_END, RIBBON_FOOT = (3, 3, 2, 2), 16.2, 127.25
BADGE = 7.5, 132.3                                                   # on the lapel (front view)
R_FRONT, R_SMALL = 1.18, 0.80                                        # radius of the front buttons, of those on pockets and straps
# Tab on the collar: half width, its middle line from the collar's outer edge, length from the front edge, where on it its button sits
TAB = 1.60, 2.10, 7.9, 6.5


class Chest:
    """Places on one front by cm round from the centre front and height, as far as one sees it from the front."""

    def __init__(self, d, s):
        from scipy.interpolate import RectBivariateSpline
        sk = jacket_skin(d, s)                                       # noqa: F821
        self.s, self.skin = s, sk
        x, y = np.linspace(-1.5, 18.5, 201), np.arange(108, 136.1, 0.5)
        X, Y = np.meshgrid(x, y)
        Z = sk.drop(X.ravel() * s, Y.ravel())[:, 2].reshape(X.shape)
        a = np.c_[np.zeros(len(y)), np.cumsum(np.hypot(np.diff(X, axis=1), np.diff(Z, axis=1)), 1)]
        a -= np.array([np.interp(0, x, r) for r in a])[:, None]
        t = np.linspace(-1.2, 19.0, 203)
        at = lambda Q: RectBivariateSpline(y, t, np.array([np.interp(t, r, q) for r, q in zip(a, Q)]), kx=3, ky=3, s=0.02)
        self.x, self.z = at(X), at(Z)

    def place(self, a, y):
        P = np.stack([self.x(y, a, grid=False) * self.s, np.broadcast_to(np.asarray(y, float), np.shape(a)), self.z(y, a, grid=False)], -1)
        return P, self.skin.height(P.reshape(-1, 3))[1].reshape(P.shape)


def rounded(low, high, r):
    """How far a side draws in towards a lower corner of radius r."""
    return np.where(low > high - r, r - np.sqrt(np.clip(r * r - (low - high + r) ** 2, 0, None)), 0)


def pocket(chest):
    """Patch pocket: rows downwards, columns towards the arm; a little fuller below, with a box pleat down its middle."""
    a0, y0, wide, high, pleat = POCKET
    U, V = np.meshgrid(np.linspace(0, 1, 63), np.linspace(0, 1, 31))
    ins = rounded(V * high, high, 1.5)
    A = a0 + ins + U * (wide - 2 * ins)
    P, n = chest.place(A, y0 - V * high)
    mid = np.abs(A - a0 - wide / 2)
    full = np.sin(np.pi * U) ** 0.8 * step((V - 0.15) / 0.5) * (1 - 0.7 * V ** 6)      # noqa: F821
    return P + n * (0.30 + 0.26 * full + 0.15 * step((pleat / 2 + 0.09 - mid) / 0.18))[..., None]      # noqa: F821


def pocket_flap(chest):
    """Its flap: rows downwards, columns towards the arm; the lower edge swings up from the corners and down to a point."""
    a0, y0, wide, high, _ = POCKET
    side, point, over = PFLAP
    U, V = np.meshgrid(np.linspace(-1, 1, 57), np.linspace(0, 1, 17))
    u = np.abs(U)
    long = side + point * np.exp(-(u / 0.34) ** 1.7) + 0.30 * step((u - 0.45) / 0.45)      # noqa: F821
    low = V * long
    A = a0 + wide / 2 + U * (wide / 2 + over - rounded(low, long, 0.9))
    P, n = chest.place(A, y0 + 0.65 - low)
    return P + n * (0.34 + 0.52 * step(V / 0.42) + 0.10 * V * u ** 3)[..., None]      # noqa: F821


def strap(d, s):
    """Shoulder strap: rows from the sleeve's seam to the point at the collar, columns from front to back. Stiff: it bridges the
    hollow of the shoulder."""
    from scipy.ndimage import gaussian_filter
    skin = jacket_skin(d, s)                                         # noqa: F821
    (x0, z0), (x1, z1), h0, h1 = STRAP
    u, w = np.linspace(0, 1, 41), np.linspace(-1, 1, 25)
    half = (h0 + (h1 - h0) * u) * np.where(u > 0.84, np.sqrt(np.clip(1 - (np.maximum(u - 0.84, 0) / 0.165) ** 1.6, 0.012, 1)), 1)
    X, Z = np.broadcast_to((x0 + (x1 - x0) * u)[:, None], (41, 25)), (z0 + (z1 - z0) * u)[:, None] + half[:, None] * w
    P = np.stack([X * s, np.interp(X, [8, 21.4], [147.4, 143.4]), Z], -1)
    q = P.reshape(-1, 3)
    for _ in range(8):                                               # straight up or down until it lies on the cloth
        h, n = skin.height(q)
        q = q - np.outer(h / np.maximum(n[:, 1], 0.5), [0, 1.0, 0])
    y = q[:, 1].reshape(X.shape)
    flat = gaussian_filter(y, (5, 6), mode="nearest")
    for _ in range(12):
        flat = gaussian_filter(np.maximum(flat, y), (2.0, 2.5), mode="nearest")
    y = np.maximum(flat, y) + 0.34 - 0.60 * step((0.07 - u) / 0.07)[:, None]      # noqa: F821
    return np.stack([P[..., 0], y, P[..., 2]], -1)


def middle_of(P, r, c):
    """A point of a grid at shares of its rows and columns, the way out of it, and the way along its rows."""
    i, j = int(round(r * (len(P) - 1))), int(round(c * (P.shape[1] - 1)))
    n = grid_normals(P)[i, j]                                        # noqa: F821
    along = P[min(i + 2, len(P) - 1), j] - P[max(i - 2, 0), j]
    return P[i, j], n, along / np.linalg.norm(along)


def ribbons(chest, wide=3.4, high=1.0):
    """The rows of medal ribbons, in one or two blocks: rows downwards, columns towards the arm."""
    out, foot, k = {}, 0, 0
    while foot < len(RIBBONS):
        n = sum(1 for i in range(foot, len(RIBBONS)) if RIBBONS[i] == RIBBONS[foot])
        U, V = np.meshgrid(np.linspace(0, 1, 12 * RIBBONS[foot] + 1), np.linspace(0, 1, 8 * n + 1))
        P, m = chest.place(RIBBON_END - wide * RIBBONS[foot] * (1 - U), RIBBON_FOOT + high * (foot + n * (1 - V)))
        out["ribbons_%d" % k] = P + m * 0.36
        foot, k = foot + n, k + 1
    return out


def on_top(P, xy, s):
    """Where a point of a grid seen from the front lies, and the way out of the grid there."""
    k = np.unravel_index(((P[..., :2] - np.array(xy) * [s, 1]) ** 2).sum(-1)[2:-2, 2:-2].argmin(), np.subtract(P.shape[:2], 4))
    k = k[0] + 2, k[1] + 2
    n = grid_normals(P)[k]                                           # noqa: F821
    return P[k], n * (-1 if n[2] > 0 else 1)


def patch(C, middle, wide):
    """One end of the collar C as a smooth surface: its points, and the ways out of the cloth, at T cm from the front edge and W cm from the
    outer one. T is measured along the line that lies `middle` from the outer edge; wide: how far in it is wanted."""
    from scipy.interpolate import RectBivariateSpline
    n = grid_normals(C)                                              # noqa: F821
    n = n * np.sign((n * (C - [0, 143, -4])).sum())
    a = np.c_[np.zeros(len(C)), np.cumsum(np.linalg.norm(np.diff(C[:, ::-1], axis=1), axis=2), 1)]      # cm from the collar's outer edge
    w = np.linspace(0, wide, 43)
    S, N = (np.array([[np.interp(w, r, q[::-1]) for q in row.T] for r, row in zip(a, x)]) for x in (C, n))      # row of the collar, xyz, w
    line = np.array([[np.interp(middle, w, q) for q in row] for row in S])
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]      # cm from its front edge
    on = lambda x: lambda T, W: np.stack([RectBivariateSpline(t, w, x[:, i], s=0.02)(T, W, grid=False) for i in range(3)], -1)      # noqa: E731
    return on(S), on(N)


def tab(C, rows=49, across=17):
    """The coloured tab sewn on one end of the collar: rows from the collar's front edge to the tab's point, columns across it. Also
    the place of its button and the way out of the cloth there."""
    half, middle, long, at = TAB
    S, N = patch(C, middle, middle + half + 0.4)
    T, U = np.meshgrid(np.linspace(0.28, long, rows), np.linspace(-1, 1, across), indexing="ij")
    W = middle + U * np.minimum(half, (long - T) * 0.93 + 0.02)
    button = [np.array(q, float) for q in (at, middle)]
    return S(T, W) + unit(N(T, W)) * 0.07, S(*button) + unit(N(*button)) * 0.05, unit(N(*button))      # noqa: F821


def tie_blade(top=141.2, long=25.5):
    """The suit's blade, but its lower part is behind the closed front: it is left out and what is seen lies deeper."""
    from scipy.ndimage import gaussian_filter1d
    v, u = np.linspace(0, 1, 73), np.linspace(-1, 1, 33)
    y = top - long * v
    dist = top - y
    half = gaussian_filter1d(np.interp(dist, *zip(*BLADE[1])), 4, mode="nearest")      # noqa: F821
    sway = 0.25 * np.sin(dist / 33 * np.pi) - 0.05
    X = sway[:, None] + half[:, None] * u[None]
    Z = np.interp(y, *zip((115, -14.2), (118, -15.0), (121, -15.9), (125, -16.15), (131, -15.55), (136, -14.70), (138.4, -14.15), (139.6, -13.70), (140.4, -13.30), (141.2, -12.80)))
    Z = gaussian_filter1d(Z, 3, mode="nearest")[:, None] + 0.028 * X ** 2 + 0.22 * np.clip((np.abs(u) - 0.82) / 0.18, 0, 1) ** 2
    beside = X - sway[:, None]
    Z = Z + (np.exp(-(dist / 6.5) ** 1.5) * 0.62)[:, None] * np.exp(-((beside - 0.05) / (0.34 + 0.05 * dist[:, None])) ** 2)      # the dimple
    for k, amp, spread in ((0.52, 0.20, 0.16), (-0.55, 0.17, 0.15)):
        Z -= amp * step((dist[:, None] - 0.5) / 1.8) * np.exp(-(dist[:, None] / 8.5) ** 1.6) * np.exp(-((u[None] - k) / spread) ** 2)      # noqa: F821
    return np.stack([X, np.repeat(y[:, None], 33, 1), Z], -1)


def main():
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))                # noqa: F821
    parts = {}
    for s, t in ((1, "l"), (-1, "r")):
        sk, chest = jacket_skin(d, s), Chest(d, s)                   # noqa: F821
        parts["lapel_" + t], parts["collar_" + t] = lapel_and_collar(d, s)      # noqa: F821
        parts["flap_" + t] = flap(d, s, sk)                          # noqa: F821
        parts["shirt_collar_" + t], parts["cuff_" + t] = shirt_collar(s), cuff(d, s)      # noqa: F821
        parts["pocket_" + t], parts["pflap_" + t], parts["strap_" + t] = pocket(chest), pocket_flap(chest), strap(d, s)
        # pressed buttons on flap and strap, stars on the strap, a badge on the lapel
        c, n, _ = middle_of(parts["pflap_" + t], 0.78, 0.5)
        parts["button_flap_" + t] = dome(c, n * (-1 if n[2] > 0 else 1), R_SMALL, 0.34)
        c, n, way = middle_of(parts["strap_" + t], 0.86, 0.5)
        parts["button_strap_" + t] = dome(c, n * np.sign(n[1]), R_SMALL, 0.34)
        for i, at in enumerate(STARS):
            c, n, way = middle_of(parts["strap_" + t], at, 0.5)
            parts["star_%d_%s" % (i, t)] = star(c + 0.02 * n * np.sign(n[1]), n * np.sign(n[1]), way, 1.15, 0.30)
        parts["tab_" + t], c, n = tab(parts["collar_" + t])          # only the British cloths wear it (export.py)
        parts["button_tab_" + t] = dome(c, n, 0.62, 0.26)
        parts["badge_" + t] = dome(*on_top(parts["lapel_" + t], BADGE, s), 0.95, 0.22)
        if s > 0:
            parts.update(ribbons(chest))
            for i, y in enumerate(BUTTONS):
                c = sk.drop(np.array([0.0]), np.array([y]))
                m = sk.height(c)[1]
                parts["button_%d" % i] = dome(c[0] + m[0] * 0.06, m[0], R_FRONT, 0.46)
    middle = (parts["collar_l"][-1] + parts["collar_r"][-1]) / 2     # the two halves of the collar are one piece of cloth
    parts["collar_l"], parts["collar_r"] = (blend_row(parts["collar_" + t], -1, middle, 14) for t in "lr")      # noqa: F821
    a, b = np.linalg.norm(NOTCH - GORGE), np.linalg.norm(POINT - NOTCH)      # noqa: F821
    parts["marks"] = (tuple(GORGE), float(a / (a + b)), tuple(POINT))      # noqa: F821
    parts["shirt_front"], parts["stand"] = shirt_front(d), stand_band()      # noqa: F821
    parts["tie_blade"], parts["tie_knot"] = tie_blade(), tie_knot()  # noqa: F821
    store = WORK + "/parts.pkl"                                      # noqa: F821
    if "again" in sys.argv:                                          # same jacket: the trousers of the last run still fit under it
        last = pickle.load(open(store, "rb"))
        legs = {t: last["trousers_" + t] for t in "lr"}
    else:
        legs = trouser_legs(d)                                       # noqa: F821
    parts.update({"trousers_" + t: leg for t, leg in legs.items()})
    pickle.dump(parts, open(store, "wb"))


if __name__ == "__main__":
    main()
