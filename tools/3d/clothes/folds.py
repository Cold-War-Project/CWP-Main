"""Folds put in by hand where a worn jacket always has them and the simulation leaves the cloth too calm:
round the closed button, under the arms, in the small of the back, over the hips.

A fold is a line drawn on the cloth with a height that swells and dies along it, steep on one side and soft on the
other. Positions: (cm from the front edge round the body, height above the ground) for the trunk.
"""
import numpy as np

from surface import grid_normals, spline, unit


def fold(q, path, height, steep=0.6, soft=1.6, grow=0.35, die=0.6):
    """Height of one fold at points q (n, 2). steep, soft: widths (cm) on the left and right of the line's direction."""
    p = spline(np.asarray(path, float), 60)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    a, b = p[:-1], p[1:]
    out = np.zeros(len(q))
    lo, hi = p.min(0) - 3.5 * soft, p.max(0) + 3.5 * soft
    m = ((q > lo) & (q < hi)).all(1)
    if not m.any():
        return out
    x = q[m]
    d = b - a
    t = np.clip(((x[:, None] - a[None]) * d[None]).sum(-1) / np.maximum((d * d).sum(-1), 1e-12)[None], 0, 1)
    e = x[:, None] - a[None] - t[..., None] * d[None]
    r2 = (e * e).sum(-1)
    k = r2.argmin(1)
    i = np.arange(len(x))
    dist = np.sqrt(r2[i, k])
    side = np.sign(d[k, 0] * e[i, k, 1] - d[k, 1] * e[i, k, 0])
    s = (L[k] + t[i, k] * (L[k + 1] - L[k])) / L[-1]
    w = np.where(side > 0, steep, soft) * (0.55 + 0.9 * s)
    env = np.clip(s / grow, 0, 1) ** 0.8 * np.clip((1 - s) / die, 0, 1) ** 1.3
    z = dist / w
    out[m] = height * env * (np.exp(-z ** 2) - 0.35 * np.exp(-((z - 1.7) / 0.9) ** 2))
    return out


# trunk: front edge at 0, side seam to the back at about 27, centre back at about 51 (cm round the body)
FRONT = [
    # the closed button pulls: soft folds to the chest, the side and the hip
    dict(path=[(4.6, 111.4), (7.6, 115.0), (11.0, 119.5), (13.4, 124.5)], height=0.24, steep=0.9, soft=2.2, grow=0.30, die=0.75),
    dict(path=[(4.4, 107.8), (9.0, 109.4), (14.5, 112.6), (19.5, 117.4)], height=0.30, steep=0.8, soft=2.1, grow=0.26, die=0.7),
    dict(path=[(4.8, 104.0), (9.0, 100.8), (14.0, 98.0), (20.0, 96.6)], height=0.27, steep=1.9, soft=0.8, grow=0.28, die=0.7),
    dict(path=[(3.4, 101.5), (5.4, 97.0), (7.0, 92.0), (7.8, 86.0)], height=0.14, steep=1.8, soft=1.0, grow=0.3, die=0.7),
    # drape in front of the arm
    dict(path=[(16.6, 129.5), (18.4, 122.0), (19.6, 114.5), (19.2, 107.0)], height=0.34, steep=2.8, soft=1.7, grow=0.3, die=0.75),
    # creases at the side of the waist
    dict(path=[(14.0, 104.6), (19.5, 103.4), (25.5, 104.0), (31.5, 106.4)], height=0.27, steep=0.55, soft=1.4, grow=0.45, die=0.5),
    dict(path=[(18.5, 100.2), (23.5, 98.9), (28.5, 99.3), (34.0, 101.4)], height=0.20, steep=0.6, soft=1.3, grow=0.45, die=0.5),
    # skirt
    dict(path=[(21.0, 94.5), (21.2, 87.0), (20.8, 80.0), (20.0, 72.0)], height=0.34, steep=2.6, soft=2.4, grow=0.5, die=0.1),
    dict(path=[(28.5, 96.0), (29.4, 88.0), (29.8, 80.0), (29.4, 71.0)], height=0.38, steep=2.6, soft=2.0, grow=0.5, die=0.1),
]
BACK = [
    # small of the back
    dict(path=[(29.0, 107.8), (35.0, 105.6), (41.0, 104.6), (47.0, 105.0)], height=0.30, steep=0.7, soft=1.8, grow=0.5, die=0.5),
    dict(path=[(33.0, 102.4), (38.0, 100.4), (43.5, 99.8), (49.0, 100.6)], height=0.22, steep=0.7, soft=1.7, grow=0.5, die=0.5),
    # drape behind the arm
    dict(path=[(31.5, 132.0), (32.8, 125.0), (34.6, 118.0), (38.0, 110.5)], height=0.38, steep=1.1, soft=2.3, grow=0.25, die=0.75),
    dict(path=[(36.0, 135.5), (37.4, 128.0), (39.6, 121.0), (42.6, 114.5)], height=0.20, steep=1.2, soft=2.4, grow=0.3, die=0.7),
    # skirt
    dict(path=[(37.0, 95.5), (38.0, 88.0), (38.6, 80.0), (38.5, 71.0)], height=0.32, steep=2.6, soft=2.4, grow=0.5, die=0.1),
]


# sleeve: turns round the arm (0 outside, .25 front, .5 inside, .75 back), cm from the elbow along the arm
SLEEVE = [
    # the crook of the elbow, both ways round
    dict(path=[(0.36, -4.5), (0.24, -6.5), (0.12, -9.5), (0.00, -13.5)], height=0.16, steep=0.75, soft=1.7, grow=0.2, die=0.75),
    dict(path=[(0.34, -1.6), (0.22, -2.6), (0.10, -4.6), (-0.02, -7.5)], height=0.36, steep=0.65, soft=1.5, grow=0.18, die=0.7),
    dict(path=[(0.33, 1.4), (0.21, 1.6), (0.09, 2.4), (-0.01, 3.8)], height=0.32, steep=1.4, soft=0.6, grow=0.18, die=0.7),
    dict(path=[(0.35, 4.2), (0.23, 5.8), (0.12, 8.8), (0.02, 13.0)], height=0.30, steep=1.6, soft=0.7, grow=0.2, die=0.75),
    dict(path=[(0.38, -3.0), (0.50, -4.6), (0.62, -7.4), (0.72, -11.0)], height=0.30, steep=1.5, soft=0.7, grow=0.2, die=0.75),
    dict(path=[(0.38, 0.2), (0.50, 0.6), (0.62, 1.2), (0.74, 1.8)], height=0.28, steep=1.2, soft=0.6, grow=0.2, die=0.7),
    dict(path=[(0.38, 3.0), (0.50, 4.8), (0.61, 7.6), (0.70, 11.5)], height=0.28, steep=0.7, soft=1.5, grow=0.2, die=0.75),
    # along the forearm
    dict(path=[(0.92, 5.0), (1.02, 10.0), (1.10, 14.5), (1.18, 19.5)], height=0.22, steep=1.7, soft=0.9, grow=0.35, die=0.6),
    dict(path=[(0.70, 8.0), (0.80, 12.5), (0.90, 17.0), (1.00, 21.0)], height=0.18, steep=0.9, soft=1.8, grow=0.35, die=0.6),
    dict(path=[(0.12, 17.0), (0.24, 19.0), (0.36, 20.0), (0.48, 20.5)], height=0.20, steep=0.6, soft=1.4, grow=0.45, die=0.5),
]


def sleeve(turn, along, girth, side, seed=23):
    """Folds of a sleeve. turn: turns round the arm, along: cm from the elbow, girth: cm round the arm there."""
    shape = turn.shape
    rng = np.random.default_rng(seed + (0 if side > 0 else 50))
    h = np.zeros(turn.size)
    for f in SLEEVE:
        p = np.asarray(f["path"], float) * [34.0, 1]
        p = p + rng.normal(0, [0.9, 0.7]) + np.outer(np.linspace(0, 1, len(p)), rng.normal(0, [1.4, 1.1]))
        k = dict(f, path=p)
        k["height"] = f["height"] * rng.uniform(0.7, 1.2)
        for wrap in (-1, 0, 1):
            h += fold(np.stack([(turn.ravel() + wrap) * 34.0, along.ravel()], -1), **k)
    return h.reshape(shape)


def round_the_body(J, X):
    """For every point of the trunk: cm from the front edge, along its row."""
    S = np.zeros(J.count)
    nf, ns = J.h.nf, J.h.ns
    run = lambda g: np.c_[np.zeros(len(g)), np.cumsum(np.linalg.norm(np.diff(X[g], axis=1), axis=2), 1)]
    for s in (1, -1):
        low, front, back = (J.g[s][k] for k in ("low", "front", "back"))
        S[front] = run(front)
        S[back] = run(back) + np.median(run(low)[-6:, nf + ns])
        S[low] = run(low)
    return S


def trunk(q, side, seed=11):
    """All folds of one half; both halves differ a little, as they do on a person."""
    shape = q.shape[:-1]
    q = q.reshape(-1, 2)
    rng = np.random.default_rng(seed + (0 if side > 0 else 50))
    h = np.zeros(len(q))
    for f in FRONT + BACK:
        p = np.asarray(f["path"], float)
        p = p + rng.normal(0, 0.55, 2) + np.outer(np.linspace(0, 1, len(p)), rng.normal(0, 0.9, 2))
        k = dict(f, path=p)
        k["height"] = f["height"] * rng.uniform(0.65, 1.15)
        h += fold(q, **k)
    return h.reshape(shape)


def calm(P, parts, near=0.8, far=2.6):
    """0 under pockets, lapels and buttons, 1 away from them: what lies on the jacket must not be pierced."""
    from scipy.spatial import cKDTree
    t = cKDTree(np.concatenate([p.reshape(-1, 3) for p in parts]))
    d, _ = t.query(P.reshape(-1, 3), distance_upper_bound=far)
    t = np.clip((np.minimum(d, far) - near) / (far - near), 0, 1)
    return (t * t * (3 - 2 * t)).reshape(P.shape[:-1])


def press(P, n, h, flip):
    """Raise a grid by h along n and give it new normals (kept smooth over the grid's borders)."""
    Q = P + n * h[..., None]
    m = unit(n + grid_normals(Q, flip) - grid_normals(P, flip))
    return Q, m
