"""The locks: loose strips of hair laid over the cap along the combing direction, each hugging the hair's outside.

    LOCKS of the cut: one line for each kind,
      name, row of the texture, wide cm, long (share of the cut's length), level (lowest, highest share of the hair's height),
      seg and cols, roots (functions), and how it lies: bury and early (root), tuck, thin and slim (ends), tilt, arch, round,
      stray and free (cm it leaves the others sideways and upwards), lift (cm above them all along)
"""
import numpy as np
from scipy.spatial import cKDTree

from hairform import PACE
from skull import C, radius, surface, unit


def scatter(f, gap, where, rng, tries=26000):
    """Roots at about even distances `gap` (cm) inside `where` (function of form and directions)."""
    lo, hi = f.edge.min(0), f.edge.max(0)
    d = f.round(rng.uniform(lo, hi, (tries, 2)))
    d = d[(f.inside(d) > 0.05)]
    d = d[where(f, d)]
    p = f.shell(d, f.high(d) * 0.8)
    keep, cell = [], {}
    g = gap
    for i, q in enumerate(p):
        k = tuple(np.floor(q / g).astype(int))
        near = [cell.get((k[0] + a, k[1] + b, k[2] + c), ()) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)]
        if all(((q - p[j]) ** 2).sum() > g * g for n in near for j in n):
            cell.setdefault(k, []).append(i)
            keep.append(i)
    return d[keep]


def along(line, f, gap, inwards, rng):
    """Roots along a line (directions), `inwards` cm to the inner side given as a function."""
    p = f.shell(line)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = np.arange(gap / 2, s[-1], gap)
    t = np.clip(t + rng.uniform(-.45, .45, len(t)) * gap, 0, s[-1])
    i = np.searchsorted(s, t).clip(0, len(line) - 1)
    return inwards(line[i])


def strips(f, roots, kind, rng):
    """Points, normals, triangles and texture positions (across 0..1, along 0..1) of the locks that start at roots."""
    n, seg = len(roots), kind["seg"]
    L = f.long(roots) * rng.uniform(0.85, 1.12, n) * kind.get("long", 1.0)
    W = kind["wide"] * rng.uniform(0.82, 1.2, n)
    level = rng.uniform(*kind["level"], n)
    steps = int(np.ceil(L.max() / PACE)) + 1
    way = f.walk(roots, steps)
    # a lock ends soon after it has left the hair, so that none hangs over an ear or down the neck
    out = f.inside(way) < -kind.get("over", 0.35)
    first = np.where(out.any(1), out.argmax(1), steps) * PACE
    L = np.maximum(np.minimum(L, first), 0.8)
    # rows, closer together at the root where the hair climbs
    u = np.linspace(0, 1, seg + 1) ** kind.get("early", 1.25)
    at = u[None] * L[:, None] / PACE
    i = np.floor(at).astype(int).clip(0, steps - 1)
    w = (at - i)[..., None]
    row = np.arange(n)[:, None]
    mid = unit(way[row, i] * (1 - w) + way[row, i + 1] * w)
    ahead = unit(way[row, i + 1] - way[row, i])
    # roots under the cap (bury), or open at the skin
    buried = kind.get("bury", 0.35)
    rise = np.clip(u / 0.28, 0, 1)
    rise = rise * rise * (3 - 2 * rise)
    share = level[:, None] * (buried + (1 - buried) * rise[None])
    tail = np.clip((u - 0.72) / 0.28, 0, 1)
    share = share * (1 - kind.get("tuck", 0.16) * tail[None] ** 1.5)
    cols = kind.get("cols", 1) + 1
    x = np.linspace(-1, 1, cols)
    tilt = rng.normal(0, kind.get("tilt", 0.05), n)
    slim = 1 - kind.get("slim", 0.25) * (1 - rise) - kind.get("thin", 0.12) * np.clip((u - 0.45) / 0.55, 0, 1) ** 1.6
    M = f.shell(mid, f.high(mid) * share + 0.03 + kind.get("lift", 0) * rise)
    S = f.shell_normal(mid, 0.9)
    if kind.get("stray"):                                    # leaves the combing direction, to and fro
        side = unit(np.cross(S, unit(np.gradient(M, axis=1))))
        bow = rng.normal(0, 1, n)[:, None] * u ** 1.5 + 0.5 * rng.normal(0, 1, n)[:, None] * np.sin(np.pi * u)
        M = M + side * (bow * kind["stray"])[..., None]
        M = M + S * (kind.get("free", 0) * rng.uniform(0.2, 1, n)[:, None] * np.sin(np.pi * np.clip(u * 1.15, 0, 1)))[..., None]
    for _ in range(kind.get("calm", 2)):                     # over the crest in a bow, not with a kink
        M[:, 1:-1] = M[:, 1:-1] * 0.5 + (M[:, :-2] + M[:, 2:]) * 0.25
        S[:, 1:-1] = unit(S[:, 1:-1] * 0.5 + (S[:, :-2] + S[:, 2:]) * 0.25)
    run = unit(np.gradient(M, axis=1))
    across = unit(np.cross(S, run))
    S = unit(np.cross(run, across))
    half = W[:, None] / 2 * slim
    P, N = [], []
    for c in x:
        lift = (1 - c * c) * kind.get("arch", 0.08) * half * 2 + c * tilt[:, None] * half * 2 - c * c * half ** 2 / 19
        P.append(M + across * (c * half)[..., None] + S * lift[..., None])
        N.append(unit(S + across * c * kind.get("round", 0.38)))
    P, N = np.stack(P, 2), np.stack(N, 2)                    # lock, row, column, xyz
    # no end stands off: what is higher than the hair's outside comes back to it
    d = unit(P - C)
    most = np.maximum(f.high(d), 0.12) + 0.10 + kind.get("free", 0) + kind.get("lift", 0) - 0.22 * np.clip((u - 0.5) / 0.5, 0, 1)[None, :, None]
    away = np.linalg.norm(P - C, axis=-1) - radius(d) - most
    P = P - d * (np.clip(away, 0, None) * np.clip((u - 0.3) / 0.3, 0, 1)[None, :, None])[..., None]
    v = np.broadcast_to(u[None, :, None], P.shape[:3])
    q = np.broadcast_to(x[None, None] / 2 + 0.5, P.shape[:3])
    flip = rng.random(n) < 0.5
    q = np.where(flip[:, None, None], 1 - q, q)
    a = np.arange(seg)[:, None] * cols + np.arange(cols - 1)[None]
    a = a.ravel()
    one = np.concatenate([np.stack([a, a + 1, a + cols], 1), np.stack([a + 1, a + cols + 1, a + cols], 1)])
    size = (seg + 1) * cols
    T = (one[None] + np.arange(n)[:, None, None] * size).reshape(-1, 3)
    P, N = P.reshape(-1, 3), N.reshape(-1, 3)
    face = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    turn = (face * N[T].mean(1)).sum(1) < 0
    T[turn] = T[turn][:, ::-1]                               # all one way round: the cross product points outwards
    return dict(p=P, n=N, tri=T, x=q.reshape(-1), y=v.reshape(-1), lock=np.repeat(np.arange(n), size), count=n,
                d=np.stack([mid] * cols, 2).reshape(-1, 3), length=L, width=W)


def upright(f, roots, kind, rng):
    """Locks that stand on the skull like brushes, for hair that is cut short and brushed up. Same result as strips().
    kind: wide, over (cm above the hair's outside: lowest, highest), seg, yaw (degrees out of facing outwards), splay, foot (share of the height)"""
    n, seg = len(roots), kind.get("seg", 2)
    W = kind["wide"] * rng.uniform(0.8, 1.2, n)
    h = f.high(roots) + rng.uniform(*kind["over"], n)
    foot = kind.get("foot", 0.0)
    up = unit(f.lean(roots) + rng.normal(0, kind.get("splay", 0.06), (n, 3)))
    out = unit(roots * [1, 0.15, 1])                         # faces away from the head
    a = np.radians(rng.normal(0, kind.get("yaw", 25), n))
    out = unit(out * np.cos(a)[:, None] + np.cross([0, 1.0, 0], out) * np.sin(a)[:, None])
    out = unit(out - up * (out * up).sum(1, keepdims=True))
    side = np.cross(up, out)
    u = np.linspace(0, 1, seg + 1)
    base = surface(roots)
    M = base[:, None] + up[:, None] * (h[:, None] * (foot + (1 - foot) * u))[..., None]
    P = np.stack([M + side[:, None] * (c * W[:, None] / 2 * (1 - kind.get("thin", 0.0) * u))[..., None] for c in (-1, 1)], 2)
    S = f.shell_normal(roots)
    N = np.stack([np.stack([unit(out * (1.0 - 0.5 * t) + S * (0.4 + 0.8 * t) + side * c * 0.3) for t in u], 1) for c in (-1, 1)], 2)
    a = np.arange(seg) * 2
    one = np.concatenate([np.stack([a, a + 1, a + 2], 1), np.stack([a + 1, a + 3, a + 2], 1)])
    size = (seg + 1) * 2
    T = (one[None] + np.arange(n)[:, None, None] * size).reshape(-1, 3)
    P, N = P.reshape(-1, 3), N.reshape(-1, 3)
    face = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    turn = (face * N[T].mean(1)).sum(1) < 0
    T[turn] = T[turn][:, ::-1]
    flip = rng.random(n) < 0.5
    q = np.tile([0.0, 1.0], (n, seg + 1))
    q = np.where(flip[:, None], 1 - q, q)
    return dict(p=P, n=N, tri=T, x=q.reshape(-1), y=np.tile(np.repeat(u, 2), n), lock=np.repeat(np.arange(n), size), count=n,
                d=np.repeat(roots, size, 0), length=h, width=W)
