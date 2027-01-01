"""The waistcoat: two fronts, the left one over the right, six buttons of which the lowest stays open, points at the hem, four welted pockets.
Nobody sees its back or its sides: each front ends a hand's breadth behind the jacket's edge.

It is the only layer between shirt and jacket, so it is made before both: a smooth surface round the man as he stands in shirt, tie and trousers,
at least so far off each of them as GAP says. The jacket is then laid over it (suit_drape.py). A place on it is (s, y): cm round the body from
the middle of the front, to the wearer's left more, and the height."""
import threads  # noqa: F401  before numpy

import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator, RegularGridInterpolator
from scipy.ndimage import gaussian_filter, maximum_filter

from stand import step
from surface import grid_normals

AXIS = -3.0                                                          # z of the line that it is seen from
Y, A = np.arange(82, 148.1, 0.5), np.radians(np.arange(-116, 117, 2.0))
GAP = dict(body=0.75, shirt=0.30, tie=0.34, trousers=0.60)
#                    y      a     zs     f    b    nf                  its cut, as form.py has the jacket's: a finger's breadth inside that
SECTION = np.array([(82.0, 17.0, -0.6, -13.7, 9, 2.15), (88.0, 16.6, -0.8, -14.7, 9, 2.15), (94.0, 16.1, -1.6, -15.8, 9, 2.15), (100.0, 15.7, -2.4, -16.7, 8, 2.18),
                    (106.0, 15.4, -2.9, -17.0, 7, 2.20), (112.0, 15.4, -2.9, -17.15, 7, 2.22), (118.0, 15.8, -2.4, -17.05, 7, 2.25), (125.0, 16.2, -1.6, -16.4, 7, 2.35), (131.0, 16.5, -0.8, -15.2, 7, 2.50)])
CHEST = 1.15                                                         # above that it follows the jacket's chest, so far behind it
SPAN = 0.55                                                          # by this share it goes straight from the chest to the belly instead of sinking in between
LAPS = 1.35                                                          # so far each front goes past the middle
OVER, UNDER = 0.13, -0.12                                            # and so far the left one lies over the surface there, the right one under it
# The outline of the left front: its edge from the point at the hem up to the shoulder, and beside each of its places where the same row ends outside.
EDGE = np.array([(3.7, 86.9), (2.5, 89.6), (1.0, 92.7), (-0.5, 95.3), (-LAPS, 97.6), (-LAPS, 104.0), (-LAPS, 111.0), (-LAPS, 118.0), (-0.9, 120.1),
                 (0.6, 123.6), (2.3, 128.0), (4.0, 133.2), (5.5, 138.2), (6.9, 143.0)])
SIDE = np.array([(16.0, 91.4), (16.0, 93.1), (16.0, 95.1), (16.0, 96.9), (16.0, 98.8), (16.0, 104.2), (16.0, 111.0), (15.8, 118.0), (15.4, 120.3),
                 (14.4, 124.0), (13.2, 128.4), (12.3, 133.5), (11.8, 138.3), (11.6, 143.0)])
BUTTONS = [(0.0, y) for y in (117.0, 112.5, 108.0, 103.5, 99.0)] + [(-2.35, 94.5)]      # the last one is open: it shows on the right front
R_BUTTON = 0.78
# The pockets' welts: the lower corner next to the middle, the one further out, how high; on both sides.
WELTS = ((3.3, 96.9), (12.6, 98.2), 2.0), ((3.5, 112.3), (11.2, 113.3), 1.9)
# What a worn waistcoat shows: short pulls from button to button, a soft bow over the belly where he sits down, the cloth's fall from the arm.
FOLDS = [dict(path=[(0.9, 112.2), (3.6, 113.4), (7.4, 115.4), (11.8, 118.6)], height=0.43, steep=0.7, soft=1.5, grow=0.22, die=0.7),
         dict(path=[(1.0, 107.8), (4.2, 107.3), (8.4, 107.9), (13.0, 110.0)], height=0.17, steep=0.6, soft=1.4, grow=0.22, die=0.7),
         dict(path=[(0.9, 103.2), (3.8, 102.0), (7.6, 101.6), (12.4, 102.6)], height=0.53, steep=0.6, soft=1.3, grow=0.22, die=0.7),
         dict(path=[(0.9, 98.8), (3.2, 97.2), (6.2, 94.9), (9.6, 93.0)], height=0.18, steep=0.6, soft=1.4, grow=0.25, die=0.7),
         dict(path=[(-1.9, 116.6), (-4.4, 118.3), (-7.4, 121.2), (-10.4, 125.2)], height=0.38, steep=1.5, soft=0.7, grow=0.25, die=0.7),
         dict(path=[(-1.9, 107.6), (-4.8, 108.8), (-8.6, 109.3), (-13.0, 108.6)], height=0.17, steep=1.3, soft=0.6, grow=0.25, die=0.7),
         dict(path=[(-1.9, 103.0), (-4.6, 101.4), (-8.4, 100.5), (-13.0, 101.0)], height=0.52, steep=0.6, soft=1.4, grow=0.22, die=0.7),
         dict(path=[(-1.9, 98.6), (-4.4, 98.0), (-7.8, 96.4), (-11.0, 94.0)], height=0.24, steep=0.6, soft=1.4, grow=0.25, die=0.7),
         dict(path=[(2.6, 127.0), (4.6, 122.4), (6.6, 118.4), (8.2, 114.8)], height=0.35, steep=0.8, soft=1.7, grow=0.35, die=0.65),
         dict(path=[(-3.2, 129.0), (-5.0, 124.6), (-6.2, 120.2), (-6.9, 116.0)], height=0.29, steep=1.7, soft=0.8, grow=0.35, die=0.65),
         # short ones between the buttons, and from under the arm
         dict(path=[(1.0, 110.4), (2.8, 109.8), (5.0, 110.2), (7.2, 111.4)], height=0.11, steep=0.5, soft=0.9, grow=0.25, die=0.7),
         dict(path=[(1.0, 101.2), (3.0, 100.0), (5.4, 99.2), (8.0, 99.2)], height=0.28, steep=0.5, soft=1.0, grow=0.25, die=0.7),
         dict(path=[(-1.9, 112.2), (-3.8, 112.9), (-6.0, 114.4), (-8.4, 117.0)], height=0.30, steep=1.0, soft=0.5, grow=0.25, die=0.7),
         dict(path=[(-1.9, 105.4), (-3.6, 104.9), (-5.8, 105.2), (-8.6, 106.0)], height=0.07, steep=0.5, soft=0.9, grow=0.25, die=0.7)]


def v_edge(y):
    """How far from the middle the edge of the opening for shirt and tie lies at height y; below it the fronts are closed: 0."""
    k = EDGE[:, 1] > 118.5
    return np.interp(y, np.r_[118.0, EDGE[k, 1]], np.r_[0, np.maximum(EDGE[k, 0], 0)])


def inner():
    """What the waistcoat is worn over, as triangles on the standing figure: {name: (points, triangles)}."""
    import trousers
    from body import ROOT
    from form import chest_z, quads, triangles
    from gamefiles import read_mesh
    from stand import BODY, BODY_W, matrices, posed
    from suit_drape import ARMS, FLEX
    from suit_parts import shirt_front, tie_blade
    p = BODY.p + sum(read_mesh(ROOT + "male_body/blendshapes/male_body_bs_shrink_%s.mesh" % k)[0].p - BODY.p for k in ("arms", "chest", "belly"))
    arm = BODY_W[:, ARMS].sum(1)[BODY.tri].mean(1)
    out = dict(body=(posed(p, BODY_W, matrices(**FLEX)), BODY.tri[arm < 0.5]))
    for name, g in (("shirt", shirt_front()), ("tie", tie_blade())):
        out[name] = g.reshape(-1, 3), triangles(quads(np.arange(g.size // 3).reshape(g.shape[:2])))
    y, a = np.arange(82, 131.1, 1.0)[:, None], np.radians(np.arange(-100, 101, 4.0))
    w, zs, f, _, n = (CubicSpline(SECTION[:, 0], SECTION[:, k], bc_type="natural")(y) for k in range(1, 6))
    g = np.stack([w * np.abs(np.sin(a)) ** (2 / n) * np.sign(a), y + 0 * a, np.where(np.abs(a) < np.pi / 2, zs + (f - zs) * np.abs(np.cos(a)) ** (2 / n), zs - 6 * np.cos(a))], -1)
    x, y = np.arange(-15, 15.1, 1.0), np.arange(131, 147, 1.0)
    h = np.stack([*np.broadcast_arrays(x, y[:, None]), chest_z(y[:, None], np.abs(x), grid=False) + CHEST], -1)
    for name, g in (("cut", g), ("chest", h)):
        out[name] = g.reshape(-1, 3), triangles(quads(np.arange(g.size // 3).reshape(g.shape[:2])))
    q = trousers.outline(np.arange(80, 97.6, 0.5), trousers.CUT)[0][:, ::8]
    q = np.concatenate([q * [-1, 1, 1], q[:, ::-1]], 1)
    out["trousers"] = q.reshape(-1, 3), triangles(quads(np.arange(q.size // 3).reshape(q.shape[:2])))
    return out


_store = {}


def surface():
    """How far the waistcoat's surface lies from the axis, for heights Y and angles A."""
    if "R" not in _store:
        from occlusion import cast
        way = np.stack([np.sin(A), 0 * A, -np.cos(A)], 1)
        o = np.stack(np.broadcast_arrays(0.0, Y[:, None], AXIS), -1) + 45 * way[None]
        o = np.broadcast_to(o, (len(Y), len(A), 3))
        need = np.full(o.shape[:2], 5.0)
        for name, (V, T) in inner().items():
            r = 45 - cast(o.reshape(-1, 3), np.broadcast_to(-way, o.shape).reshape(-1, 3), V, T, 44.0).reshape(need.shape)
            need = np.maximum(need, np.where(r > 1.5, r + GAP.get(name, 0), 0))
        # cloth does not follow every hollow: straight down from the fullest place of the chest to the belly
        k = np.where((Y > 88) & (Y < 132))[0]
        for j in range(len(A)):
            h = k[0] + np.array(_hull(Y[k], need[k, j]))
            line = np.interp(Y[k], Y[h], need[h, j])
            f = SPAN * step((Y[k] - 88) / 6) * step((132 - Y[k]) / 8)
            need[k, j] += (line - need[k, j]) * f
        R = maximum_filter(need, (5, 5), mode="nearest")
        for _ in range(12):
            R = np.maximum(gaussian_filter(R, (3.0, 2.6), mode="nearest"), need)
        _store["R"] = gaussian_filter(R, (2.2, 2.0), mode="nearest")
        X = np.stack([_store["R"] * np.sin(A), np.broadcast_to(Y[:, None], need.shape), AXIS - _store["R"] * np.cos(A)], -1)
        run = np.c_[np.zeros(len(Y)), np.cumsum(np.linalg.norm(np.diff(X, axis=1), axis=2), 1)]
        _store["S"], _store["X"] = run - run[:, [len(A) // 2]], X
    return _store["R"]


def _hull(x, y):
    """Numbers of the points of the upper hull of a curve."""
    h = []
    for i in range(len(x)):
        while len(h) > 1 and (y[h[-1]] - y[h[-2]]) * (x[i] - x[h[-1]]) <= (y[i] - y[h[-1]]) * (x[h[-1]] - x[h[-2]]):
            h.pop()
        h.append(i)
    return h


def at(s, y):
    """The point of the surface s cm round from the middle at height y."""
    surface()
    s, y = np.broadcast_arrays(np.asarray(s, float), np.asarray(y, float))
    f = np.clip((y.ravel() - Y[0]) / (Y[1] - Y[0]), 0, len(Y) - 1.001)
    i, f = f.astype(int), f % 1
    n, u = np.arange(len(A)), np.empty(len(i))
    for k in np.unique(i):
        m = i == k
        u[m] = (1 - f[m]) * np.interp(s.ravel()[m], _store["S"][k], n) + f[m] * np.interp(s.ravel()[m], _store["S"][k + 1], n)
    g = RegularGridInterpolator((np.arange(len(Y)), n), _store["X"])
    return g(np.c_[i + f, u]).reshape(s.shape + (3,))


def front(side, rows=300, columns=96):
    """One front: its points (rows from the hem up, columns from the edge outwards), and the places (s, y) that these have."""
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(EDGE, axis=0), axis=1))]
    v, u = np.linspace(0, t[-1], rows), np.linspace(0, 1, columns)[None, :, None]
    a, b = (PchipInterpolator(t, q)(v)[:, None] for q in (EDGE, SIDE))
    q = (a * (1 - u) + b * u) * [side, 1]
    P = at(q[..., 0], q[..., 1])
    n = grid_normals(P)
    n *= np.sign((n * (P - [0, 0, AXIS]) * [1, 0, 1]).sum(-1).mean())
    off = OVER if side > 0 else UNDER                                # both lie on their own side of the surface where they overlap, evenly on it further out
    P = P + n * (off * (1 - step((np.abs(q[..., 0]) - 2.5) / 5)))[..., None]
    return P, q


def solid():
    """Both fronts as triangles, for what is laid over them."""
    from form import quads, triangles
    V, T, n = [], [], 0
    for side in (1, -1):
        P = front(side)[0][::3, ::3]
        V.append(P.reshape(-1, 3))
        T.append(triangles(quads(np.arange(P.size // 3).reshape(P.shape[:2]))) + n)
        n += P.size // 3
    return np.concatenate(V), np.concatenate(T)


def welt(q):
    """How far places q = (s, y) lie inside a pocket's welt, in cm (below 0: outside), and for the nearest one their place along it and up it."""
    best = np.full(q.shape[:-1], -99.0)
    along, up = np.zeros_like(best), np.zeros_like(best)
    s, y = np.abs(q[..., 0]), q[..., 1]
    for (a, c), (b, d), high in WELTS:
        u, v = (s - a) / (b - a), y - c - (d - c) * (s - a) / (b - a)
        x = (s - a) * np.hypot(b - a, d - c) / (b - a)
        inside = np.minimum.reduce([x, (b - a) - x, v, high - v])
        m = inside > best
        best[m], along[m], up[m] = inside[m], u[m], v[m]
    return best, along, up
