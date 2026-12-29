"""The suit's trousers: one grid for each leg, cut as a tailor does, from the middle of the front round the outside to the
middle of the back; below the fork both edges meet at the inside leg. Pressed creases front and back, a slight break
over the shoe. The game never shows feet (its lowest camera sees 53 cm above the ground), so there are no shoes.
"""
import numpy as np

import folds
from stand import BODY_W, BONES, figure, step
from surface import unit

TOP, FORK, CLOSED, HEM = 97.5, 79.5, 71.0, 4.0
#        height  inside  outside  front   back     (cm on the standing figure; inside counts below the fork)
CUT = np.array([(102, 1.0, 12.4, -14.0, 3.6), (97, 1.0, 13.4, -14.4, 5.6), (93.5, 1.0, 14.6, -13.7, 8.2), (89, 1.0, 16.0, -12.5, 10.8), (84, 0.3, 17.2, -11.0, 11.6),
                (78, 0.3, 18.0, -10.7, 11.0), (72, 0.35, 18.1, -10.4, 10.2), (60, 2.6, 18.2, -8.6, 9.6), (45, 5.0, 18.4, -6.2, 10.4),
                (30, 6.6, 18.2, -4.4, 11.1), (15, 7.0, 17.9, -3.8, 11.3), (4, 7.2, 17.7, -4.6, 11.0)], float)[::-1]
# soft folds: (cm from the front crease, outwards positive; height above the ground)
FOLDS = [
    dict(path=[(-9.0, 80.0), (-4.0, 77.0), (2.0, 75.5), (8.0, 76.5)], height=0.45, steep=1.0, soft=2.4, grow=0.2, die=0.7),
    dict(path=[(-9.5, 75.0), (-5.0, 71.0), (0.0, 68.5), (5.0, 68.0)], height=0.40, steep=1.0, soft=2.4, grow=0.2, die=0.7),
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


def leg(s, front, rows=161, columns=73, seed=31):
    """(rows from the waist down, columns, 3) of one leg. front(x, y): the inner face of the jacket's front."""
    from scipy.ndimage import gaussian_filter
    y = np.linspace(TOP, HEM, rows)[:, None]
    u = np.linspace(0, 1, columns)[None]
    i, o, f, b = (np.interp(y, CUT[:, 0], CUT[:, k]) for k in (1, 2, 3, 4))
    i, o, f, b = (gaussian_filter(a, (4, 0), mode="nearest") for a in (i, o, f, b))
    z0 = (f + b) / 2
    # above the fork half of the body's outline, below it the whole of the leg's
    x1, z1 = oval(np.pi * u, o, z0 - f, b - z0)
    x2, z2 = oval(2 * np.pi * u - np.pi / 2, (o - i) / 2, z0 - f, b - z0)
    k = step((FORK - y) / (FORK - CLOSED))
    x, z = x1 * (1 - k) + (x2 + (o + i) / 2) * k, z0 + z1 * (1 - k) + z2 * k
    P = np.stack([x, np.broadcast_to(y, x.shape), z], -1)
    # creases, folds
    along = np.c_[np.zeros(rows), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)]
    n = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))
    n = unit(n)
    n *= np.sign((n * (P - np.stack([np.broadcast_to((o + i) / 2 * k, x.shape), P[..., 1], np.broadcast_to(z0, x.shape)], -1))).sum())
    at = lambda uc: np.array([np.interp(c, u[0], a) for c, a in zip(uc[:, 0], along)])[:, None]
    fore, aft = along - at(0.17 + 0.08 * k), along - at(0.86 - 0.11 * k)
    h = 0.55 * np.exp(-np.abs(fore) / 1.1) * step((96 - y) / 14) + 0.40 * np.exp(-np.abs(aft) / 1.1) * step((90 - y) / 14)
    rng = np.random.default_rng(seed + (0 if s > 0 else 50))
    q = np.stack([fore, np.broadcast_to(y, fore.shape)], -1).reshape(-1, 2)
    for w in FOLDS:
        p = np.asarray(w["path"]) + rng.normal(0, 0.8, 2)
        h += folds.fold(q, **dict(w, path=p, height=w["height"] * rng.uniform(0.8, 1.3))).reshape(h.shape)
    ends = step(np.minimum(u, 1 - u) / 0.06)                         # the two edges have to meet
    P += n * (h * ends)[..., None]
    P[:, 0, 0][y[:, 0] > FORK] = P[:, -1, 0][y[:, 0] > FORK] = 0
    # behind the jacket where that hangs over it
    zf = front(P[..., 0], P[..., 1])
    here = (P[..., 2] < -3) & (P[..., 1] > 80) & (P[..., 0] < 13)
    lift = np.where(here, np.clip(zf + 1.0 - P[..., 2], 0, 2.5) * step((P[..., 1] - 80) / 8), 0)
    P[..., 2] += gaussian_filter(lift, 1.5)
    P[:, :, 0] *= s
    return P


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
    mid = (1 - step(np.abs(q[:, 0]) / 5)) * step((q[:, 1] - 72) / 8)
    legs = [BONES.index(b) for b in BONES if b.startswith("bn_%s_" % ("l" if s > 0 else "r"))]
    W[:, BONES.index("body_root")] += W[:, legs].sum(1) * mid
    W[:, legs] *= (1 - mid)[:, None]
    return W / W.sum(1, keepdims=True)
