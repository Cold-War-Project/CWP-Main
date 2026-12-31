"""Folds added where a worn jacket always has them and the simulation of the whole jacket leaves the cloth too calm:
round the closed button, under the arms, in the small of the back, over the hips. The large soft ones are drawn by
hand (`trunk`), the finer creases between them come from a sheet of cloth with a little too much length (`creases`).

A drawn fold is a line drawn on the cloth with a height that swells and dies along it, steep on one side and soft on the
other. Positions: (cm from the front edge round the body, height above the ground) for the trunk.
"""
import numpy as np

from form import BUTTON_Y
from surface import grid_normals, spline, unit


def beside(q, p):
    """Where points q (n, 2) lie beside the line through points p: distance, side (1 or -1), share of its length up to there."""
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    a, d = p[:-1], np.diff(p, axis=0)
    t = np.clip(((q[:, None] - a[None]) * d[None]).sum(-1) / np.maximum((d * d).sum(-1), 1e-12)[None], 0, 1)
    e = q[:, None] - a[None] - t[..., None] * d[None]
    r2 = (e * e).sum(-1)
    k, i = r2.argmin(1), np.arange(len(q))
    return np.sqrt(r2[i, k]), np.sign(d[k, 0] * e[i, k, 1] - d[k, 1] * e[i, k, 0]), (L[k] + t[i, k] * (L[k + 1] - L[k])) / L[-1]


def fold(q, path, height, steep=0.6, soft=1.6, grow=0.35, die=0.6):
    """Height of one fold at points q (n, 2). steep, soft: widths (cm) on the left and right of the line's direction."""
    p = spline(np.asarray(path, float), 60)
    out = np.zeros(len(q))
    wide = 6 * max(steep, soft)                                      # beyond that nothing is left of it
    lo, hi = p.min(0) - wide, p.max(0) + wide
    m = ((q > lo) & (q < hi)).all(1)
    if not m.any():
        return out
    dist, side, s = beside(q[m], p)
    w = np.where(side > 0, steep, soft) * (0.55 + 0.9 * s)
    env = np.clip(s / grow, 0, 1) ** 0.8 * np.clip((1 - s) / die, 0, 1) ** 1.3
    z = dist / w
    out[m] = height * env * (np.exp(-z ** 2) - 0.35 * np.exp(-((z - 1.7) / 0.9) ** 2))
    return out


def ledge(x, y, line, high, flat=3.0, steep=0.9, dip=0.5, out=2.2):
    """Height of a fold as sleeves and trousers have them, at places x cm round and y cm down (rows, columns): from above a
    flat slope up to a bowed line through three points (in the order of rising x), an edge, a steep fall into a hollow
    and the way out of it. flat, steep, out: their widths (cm); dip: the hollow's depth as a share. Both ends die away."""
    a, b, c = np.asarray(line, float)
    s = np.linspace(0, 1, 49)[:, None]
    p = a * (2 * s - 1) * (s - 1) + b * 4 * s * (1 - s) + c * s * (2 * s - 1)
    lo, hi = p.min(0) - flat - 2.5, p.max(0) + flat + 2.5
    near = (x > lo[0]) & (x < hi[0]) & (y > lo[1]) & (y < hi[1])
    h = np.zeros(x.shape)
    if not near.any():
        return h
    dist, side, s = beside(np.stack([x[near], y[near]], 1), p)
    z = np.abs(2 * s - 1)                                            # 0 in the middle, 1 at the ends
    high = high * (1 - z * z) ** 0.9
    flat, steep, below = flat * (1 - 0.25 * z), steep * (1 + 0.8 * z), np.where(side < 0, -dist, dist)
    form = np.where(below < 0, np.clip(1 + below / flat, 0, 1), np.where(below < steep, 1 - (1 + dip) * below / steep, np.clip(-dip * (1 - (below - steep) / out), -dip, 0)))
    h[near] = high * form
    return h


def pulled(*path):
    """A fold that starts at the closed button: drawn for a button at 107.4, it goes up and down with it."""
    return [(x, y + (BUTTON_Y - 107.4)) for x, y in path]


# How high the drawn folds are, as a share of the heights below, and the fine creases between them: greatest height (cm) and how
# lively. In full they looked like stains round the button on light cloth in a hard light.
HIGH = 0.7
FINE = 0.14, 1.0

# trunk: front edge at 0, side seam to the back at about 27, centre back at about 51 (cm round the body)
FRONT = [
    # the closed button pulls: soft folds to the chest, the side and the hip
    dict(path=pulled((4.6, 111.4), (7.6, 115.0), (11.0, 119.5), (13.4, 124.5)), height=0.24, steep=0.9, soft=2.2, grow=0.30, die=0.75),
    dict(path=pulled((4.4, 107.8), (9.0, 109.4), (14.5, 112.6), (19.5, 117.4)), height=0.30, steep=0.8, soft=2.1, grow=0.26, die=0.7),
    dict(path=pulled((4.8, 104.0), (9.0, 100.8), (14.0, 98.0), (20.0, 96.6)), height=0.27, steep=1.9, soft=0.8, grow=0.28, die=0.7),
    dict(path=pulled((3.4, 101.5), (5.4, 97.0), (7.0, 92.0), (7.8, 86.0)), height=0.14, steep=1.8, soft=1.0, grow=0.3, die=0.7),
    # drape in front of the arm
    dict(path=[(16.6, 129.5), (18.4, 122.0), (19.6, 114.5), (19.2, 107.0)], height=0.34, steep=2.8, soft=1.7, grow=0.3, die=0.75),
    # creases at the side of the waist
    dict(path=[(14.0, 104.6), (19.5, 103.4), (25.5, 104.0), (31.5, 106.4)], height=0.27, steep=0.55, soft=1.4, grow=0.45, die=0.5),
    dict(path=[(18.5, 100.2), (23.5, 98.9), (28.5, 99.3), (34.0, 101.4)], height=0.20, steep=0.6, soft=1.3, grow=0.45, die=0.5),
    # skirt: these run past the hem
    dict(path=[(21.0, 94.5), (21.2, 87.0), (20.8, 79.0), (20.0, 63.0)], height=0.34, steep=2.6, soft=2.4, grow=0.5, die=0.1),
    dict(path=[(28.5, 96.0), (29.4, 88.0), (29.8, 79.0), (29.4, 62.0)], height=0.38, steep=2.6, soft=2.0, grow=0.5, die=0.1),
]
BACK = [
    # small of the back
    dict(path=[(29.0, 107.8), (35.0, 105.6), (41.0, 104.6), (47.0, 105.0)], height=0.30, steep=0.7, soft=1.8, grow=0.5, die=0.5),
    dict(path=[(33.0, 102.4), (38.0, 100.4), (43.5, 99.8), (49.0, 100.6)], height=0.22, steep=0.7, soft=1.7, grow=0.5, die=0.5),
    # drape behind the arm
    dict(path=[(31.5, 132.0), (32.8, 125.0), (34.6, 118.0), (38.0, 110.5)], height=0.38, steep=1.1, soft=2.3, grow=0.25, die=0.75),
    dict(path=[(36.0, 135.5), (37.4, 128.0), (39.6, 121.0), (42.6, 114.5)], height=0.20, steep=1.2, soft=2.4, grow=0.3, die=0.7),
    # skirt
    dict(path=[(37.0, 95.5), (38.0, 88.0), (38.6, 79.0), (38.5, 62.0)], height=0.32, steep=2.6, soft=2.4, grow=0.5, die=0.1),
]


def round_the_body(J, X, skirt=92.0):
    """For every point of the trunk: cm from the front edge along its row; in the skirt, whose front is cut away in a
    curve, counted from the side seam instead."""
    S = np.zeros(J.count)
    seam = J.h.nf + J.h.ns
    run = lambda g: np.c_[np.zeros(len(g)), np.cumsum(np.linalg.norm(np.diff(X[g], axis=1), axis=2), 1)]
    for s in (1, -1):
        low, front, back = (J.g[s][k] for k in ("low", "front", "back"))
        r = run(low)
        k = np.abs(X[low[:, seam], 1] - skirt).argmin()
        r[:k] += (r[k, seam] - r[:k, seam])[:, None]
        S[front] = run(front)
        S[back] = run(back) + np.median(r[-6:, seam])
        S[low] = r
    return S


def trunk(q, side, seed=11, waist=1.0):
    """All folds of one half; both halves differ a little, as they do on a person. waist: how much of those that
    `creases` makes livelier."""
    shape = q.shape[:-1]
    q = q.reshape(-1, 2)
    rng = np.random.default_rng(seed + (0 if side > 0 else 50))
    h = np.zeros(len(q))
    for f in FRONT + BACK:
        p = np.asarray(f["path"], float)
        p = p + rng.normal(0, 0.55, 2) + np.outer(np.linspace(0, 1, len(p)), rng.normal(0, 0.9, 2))
        k = dict(f, path=p)
        k["height"] = f["height"] * rng.uniform(0.65, 1.15) * (waist if np.asarray(f["path"])[:, 1].mean() > 92 else 1) * HIGH
        h += fold(q, **k)
    return h.reshape(shape)


def crumple(q, use, extra, reach, steps=1500, bend=160.0, give=0.10, seed=3):
    """Heights of the creases that a flat sheet of cloth gets when it has more length than room.
    q: (rows, columns, 2) places on the sheet in cm; use: which of them exist, their border is held fast;
    extra: (rows, columns, 3) added length as a strain: along x, along y, and sheared; reach: greatest height (cm)."""
    import drape
    from scipy.ndimage import gaussian_filter
    R, C = use.shape
    g = np.full((R, C), -1)
    g[use] = np.arange(use.sum())
    full = np.pad(use, 1)
    edge = use & ~(full[:-2, 1:-1] & full[2:, 1:-1] & full[1:-1, :-2] & full[1:-1, 2:])
    x, up = np.c_[q[use], np.zeros(use.sum())], np.tile([0, 0, 1.0], (use.sum(), 1))
    pick = lambda *a: np.stack([b.ravel() for b in a], 1)[np.all([b.ravel() >= 0 for b in a], 0)]
    E = [pick(g[:, :-1], g[:, 1:]), pick(g[:-1], g[1:]), pick(g[:-1, :-1], g[1:, 1:]), pick(g[:-1, 1:], g[1:, :-1])]
    kind = np.repeat([0, 1, 2, 2], [len(e) for e in E])
    E = np.concatenate(E)
    e = extra[use][E].mean(1)
    d = x[E[:, 1]] - x[E[:, 0]]
    L0 = np.linalg.norm(d, axis=1)
    cx, cy = (d[:, :2] / L0[:, None]).T
    rest = L0 * (1 + e[:, 0] * cx * cx + e[:, 1] * cy * cy + 2 * e[:, 2] * cx * cy)
    ke = np.where(kind == 2, 2e4, 6e4) * np.median(L0) / L0
    B = np.r_[pick(g[:, :-2], g[:, 1:-1], g[:, 2:]), pick(g[:-2], g[1:-1], g[2:])]
    h1, h2 = (np.linalg.norm(x[B[:, i]] - x[B[:, 1]], axis=1) for i in (0, 2))
    im = np.full(len(x), 1 / (0.030 * np.median(L0) ** 2))
    im[edge[use]] = 0
    hi = np.maximum(reach, 1e-3)[use]
    nz = gaussian_filter(np.random.default_rng(seed).standard_normal((R, C)), 5.0, mode="nearest")
    start = x + up * (np.clip(nz / nz.std() * 0.3, -1, 1)[use] * hi)[:, None]
    out = drape.run(start, im, E.astype(np.int64), rest, ke, B.astype(np.int64), np.full(len(B), bend), np.stack([1 / h1, 1 / h2], 1), x[None], up[None], -hi, hi,
                    np.full(len(x), 1.0), np.zeros((1, 1, 8)), np.zeros((len(x), 2), int), np.zeros((2, 2)), np.zeros(len(x)), 0.0, 0.0, 1.0, steps, 1 / 1200, 6.0, 0.0, 0.0,
                    np.full(len(B), give))
    h = np.zeros((R, C))
    h[use] = out[:, 2]
    return h


def creases(q, use, quiet, side, reach=FINE[0], much=FINE[1], back=False, cell=0.25, **how):
    """Heights of the finer creases of one front (side 1 or -1) or of the back (side 0): the cloth gets a little more
    length than room round the closed button, under the arms, at the waist and in the small of the back.
    The sheet is simulated on an even grid of its own and laid back on the piece."""
    from scipy.ndimage import map_coordinates
    from scipy.spatial import cKDTree
    p = q[use]
    lo = p.min(0) - cell
    n = np.ceil((p.max(0) + cell - lo) / cell).astype(int) + 1
    y, at = np.meshgrid(lo[1] + np.arange(n[1]) * cell, lo[0] + np.arange(n[0]) * cell, indexing="ij")
    far, k = cKDTree(p).query(np.stack([at, y], -1), k=4)
    on = far[..., 0] < 0.8 * cell
    w = 1 / (far + 0.02) ** 2
    quiet = (quiet[use][k] * w).sum(-1) / w.sum(-1) * np.clip((136 - y) / 8, 0, 1) * on
    bump = lambda a, m, s: np.exp(-((a - m) / s) ** 2)
    base = 0.001 + 0.002 * np.clip((y - 86) / 10, 0, 1)              # the skirt hangs smooth
    if back:                                                         # x runs from side seam to side seam, 51 is the middle
        both = lambda m, s: bump(at, m, s) + bump(at, 102 - m, s)
        across = base + 0.020 * both(34, 5) * bump(y, 121, 9)
        upright = base + 0.022 * bump(at, 51, 15) * bump(y, 104, 6) + 0.014 * both(31, 7) * bump(y, 102, 6)
        slant = np.zeros_like(at)
    else:
        across = base + 0.020 * (bump(at, 18, 5) * bump(y, 119, 9) + bump(at, 30, 5) * bump(y, 119, 8))
        upright = base + 0.025 * bump(at, 24, 8) * bump(y, 103, 6)
        dx, dy = at - 1.9, y - BUTTON_Y                              # from the closed button: length round it, so that folds run out from it
        r = np.hypot(dx, dy) + 1e-6
        pull = 0.03 * bump(r, 7, 6)
        across, upright, slant = across + pull * (dy / r) ** 2, upright + pull * (dx / r) ** 2, -pull * dx * dy / r ** 2
    extra = np.stack([across, upright, slant], -1) * much * quiet[..., None]
    how = dict(dict(bend=80.0, seed=3 + (side < 0) * 4 + back * 9), **how)
    h = crumple(np.stack([at, y], -1), on, extra, reach * quiet, **how)
    r, c = (np.where(use, q[..., 1], lo[1]) - lo[1]) / cell, (np.where(use, q[..., 0], lo[0]) - lo[0]) / cell
    return map_coordinates(h, [r, c], order=3, mode="nearest") * use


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
