"""The suit's trousers: one grid for each leg, cut as a tailor does, from the middle of the front round the outside to the
middle of the back. Down to the fork the front edge follows the seam at the front of the body, then the curve of the crotch
seam to the fork point under it; the back edge comes the same way from behind; from there down both edges run together as
the inside seam. So the two legs share the whole crotch seam and nothing is open but waist and hem.
Pressed creases front and back, a fly on the wearer's left, a slight break over the shoe. The game never shows feet (its
lowest camera sees 53 cm above the ground), so there are no shoes.
"""
import numpy as np

import folds
from stand import BODY_W, BONES, figure, step
from surface import grid_normals, unit

TOP, CURVE, FORK, HEM = 97.5, 84.0, 76.2, 4.0             # waist; where the crotch seam leaves the vertical; its lowest point; hem
FLY = 3.6                                                  # width of the fly's stitched flap
#        height  inside  outside  front   back     (cm on the standing figure; inside counts below the fork)
CUT = np.array([(102, 0, 12.4, -14.0, 3.6), (97, 0, 13.4, -14.4, 5.6), (93.5, 0, 14.6, -13.7, 8.2), (89, 0, 16.0, -12.7, 10.8), (84, 0, 17.2, -12.0, 11.6),
                (76.2, 0, 18.0, -11.4, 11.0), (72, 0.35, 18.1, -10.7, 10.2), (60, 2.6, 18.2, -8.6, 9.6), (45, 5.0, 18.4, -6.2, 10.4),
                (30, 6.6, 18.2, -4.4, 11.1), (15, 7.0, 17.9, -3.8, 11.3), (4, 7.2, 17.7, -4.6, 11.0)], float)[::-1]
# soft folds: (cm from the front crease, outwards positive; height above the ground). The cloth is pulled at the fork: folds
# run out from there over the thigh, the lowest ones droop.
FOLDS = [
    dict(path=[(-7.5, 79.5), (-4.0, 81.5), (0.5, 84.0), (5.0, 87.5)], height=0.40, steep=1.7, soft=0.8, grow=0.15, die=0.8),
    dict(path=[(-7.8, 77.6), (-3.6, 78.2), (1.5, 79.4), (7.0, 82.0)], height=0.56, steep=1.6, soft=0.7, grow=0.12, die=0.8),
    dict(path=[(-7.8, 75.2), (-3.6, 74.6), (0.8, 74.8), (5.5, 76.0)], height=0.60, steep=1.6, soft=0.7, grow=0.15, die=0.75),
    dict(path=[(-7.8, 72.4), (-4.6, 70.8), (-1.0, 70.2), (2.5, 70.6)], height=0.48, steep=1.5, soft=0.7, grow=0.2, die=0.7),
    dict(path=[(-7.5, 69.6), (-5.2, 66.8), (-3.0, 64.4), (-1.4, 61.0)], height=0.26, steep=1.4, soft=0.8, grow=0.2, die=0.75),
    dict(path=[(4.5, 72.5), (8.0, 73.4), (11.0, 75.6), (13.0, 79.0)], height=0.26, steep=1.3, soft=0.8, grow=0.4, die=0.6),
    dict(path=[(11.0, 72.0), (12.0, 64.0), (11.0, 56.0), (8.0, 50.0)], height=0.35, steep=1.4, soft=2.8, grow=0.4, die=0.6),
    dict(path=[(-9.0, 52.0), (-4.0, 49.5), (1.0, 49.0), (6.0, 50.5)], height=0.40, steep=0.9, soft=2.2, grow=0.35, die=0.6),
    dict(path=[(9.0, 46.0), (4.0, 44.0), (-2.0, 43.0), (-7.0, 44.5)], height=0.35, steep=0.9, soft=2.2, grow=0.35, die=0.6),
    dict(path=[(-8.0, 13.0), (-2.0, 10.5), (4.0, 11.0), (9.0, 13.5)], height=0.50, steep=0.9, soft=2.0, grow=0.35, die=0.5),
]


def oval(t, half, front, back, n=2.35):
    """Point at angle t (0 = front, pi = back) of a rounded square."""
    s, c = np.sin(t), np.cos(t)
    r = (np.abs(s) ** n + np.abs(c) ** n) ** (-1 / n)
    return half * s * r, np.where(c > 0, front, back) * -c * r


def heights(rows=241):
    """Height of every row at the leg's outside."""
    return np.linspace(TOP, HEM, rows)


def fore(k):
    """Column (0..1) of the pressed crease in front; k: 0 above the fork, 1 where the leg is a closed tube."""
    return 0.17 + 0.08 * k


def leg(s, front, rows=241, columns=97, seed=31):
    """(rows from the waist down, columns, 3) of one leg. front(x, y): the inner face of the jacket's front."""
    from scipy.ndimage import gaussian_filter
    y = heights(rows)[:, None]
    u = np.linspace(0, 1, columns)[None]
    i, o, f, b = (np.interp(y, CUT[:, 0], CUT[:, k]) for k in (1, 2, 3, 4))
    i, o, f, b = (gaussian_filter(a, (6, 0), mode="nearest") for a in (i, o, f, b))
    i[:(y > FORK).sum() + 1] = 0                                     # down to the fork point both legs share their edge
    z0 = (f + b) / 2
    # above the fork half of the body's outline, below it the whole of the leg's
    x1, z1 = oval(np.pi * u, o, z0 - f, b - z0)
    x2, z2 = oval(2 * np.pi * u - np.pi / 2, (o - i) / 2, z0 - f, b - z0)
    t = np.clip((CURVE - y) / (CURVE - FORK), 0, 1)                  # way along the crotch seam
    k = step((CURVE + 2 - y) / (CURVE - FORK + 5))
    e = np.exp(-(np.minimum(u, 1 - u) / 0.07) ** 2)                  # near the edges
    k_ = k * (1 - e) + (1 - np.cos(np.pi / 2 * t)) * e
    x, z = x1 * (1 - k_) + (x2 + (o + i) / 2) * k_, z0 + z1 * (1 - k_) + z2 * k_
    P = np.stack([x, y - (CURVE - FORK) * (np.sin(np.pi / 2 * t) - t) * e, z], -1)
    P[:, 0, 0] = P[:, -1, 0] = i[:, 0]
    # creases, folds
    along = np.c_[np.zeros(rows), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)]
    n = normals(P, y[:, 0], -1)
    at = lambda uc: np.array([np.interp(c, u[0], a) for c, a in zip(uc[:, 0], along)])[:, None]
    fold, aft = along - at(fore(k)), along - at(0.86 - 0.11 * k)
    h = 0.50 * np.exp(-np.abs(fold) / 0.9) * step((90 - y) / 10) + 0.40 * np.exp(-np.abs(aft) / 1.1) * step((90 - y) / 14)
    rng = np.random.default_rng(seed + (0 if s > 0 else 50))
    q = np.stack([fold, P[..., 1]], -1).reshape(-1, 2)
    for w in FOLDS:
        p = np.asarray(w["path"]) + rng.normal(0, 0.6, 2)
        h += folds.fold(q, **dict(w, path=p, height=w["height"] * rng.uniform(0.8, 1.3))).reshape(h.shape)
    h *= step(np.minimum(u, 1 - u) / 0.05)                           # the edges have to meet
    P += n * h[..., None]
    # behind the jacket where that hangs over it
    zf = front(P[..., 0], P[..., 1])
    here = (P[..., 2] < -3) & (P[..., 1] > 80) & (P[..., 0] < 13)
    lift = np.where(here, np.clip(zf + 1.0 - P[..., 2], 0, 2.5) * step((P[..., 1] - 80) / 8), 0)
    P[..., 2] += gaussian_filter(lift, 1.5)
    P[:, -1][y[:, 0] <= FORK] = P[:, 0][y[:, 0] <= FORK]
    P[:, :, 0] *= s
    return P


def normals(P, y, flip):
    """Normals of a leg, smooth over the crotch seam (the other leg is its mirror) and over the inside seam."""
    m = [-1, 1, 1]
    top = (y > FORK)[:, None, None]
    a = np.where(top, P[:, 3:0:-1] * m, P[:, -4:-1])
    b = np.where(top, P[:, -2:-5:-1] * m, P[:, 1:4])
    n = grid_normals(np.concatenate([a, P, b], 1), flip)[:, 3:-3]
    for j in (0, -1):
        n[top[:, 0, 0], j, 0] = 0
    n[~top[:, 0, 0], 0] = n[~top[:, 0, 0], -1] = (n[~top[:, 0, 0], 0] + n[~top[:, 0, 0], -1]) / 2
    return unit(n)


def weights(q, s):
    """Bone weights as the leg inside has them, smoothed."""
    from scipy.spatial import cKDTree
    v = figure()[0][0]
    use = np.array([not any(k in b for k in ("deltoid", "shoulder", "elbow", "forearm", "wrist", "_fi_", "clavicle", "prop")) for b in BONES])
    m = (BODY_W[:, use].sum(1) > 0.98) & (v[:, 1] < 112) & (v[:, 0] * s > -1)
    d, i = cKDTree(v[m]).query(q, 60)
    w = np.exp(-(d ** 2 - d[:, :1] ** 2) / (2 * (2.0 + 0.3 * d[:, :1]) ** 2))
    W = (BODY_W[m][i] * w[..., None]).sum(1)
    other = [BONES.index(b) for b in BONES if b.startswith("bn_%s_" % ("r" if s > 0 else "l"))]
    W[:, BONES.index("body_root")] += W[:, other].sum(1)
    W[:, other] = 0
    # both halves meet in the middle: there they move with the hips
    mid = (1 - step(np.abs(q[:, 0]) / 3.2)) * step((q[:, 1] - 75) / 8)
    legs = [BONES.index(b) for b in BONES if b.startswith("bn_%s_" % ("l" if s > 0 else "r"))]
    W[:, BONES.index("body_root")] += W[:, legs].sum(1) * mid
    W[:, legs] *= (1 - mid)[:, None]
    return W / W.sum(1, keepdims=True)
