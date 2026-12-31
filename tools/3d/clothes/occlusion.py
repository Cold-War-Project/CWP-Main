"""How much light reaches a point: rays over the hemisphere against a box tree of triangles (numba, four cores)."""
import threads  # before numba
import numpy as np
from numba import njit, prange


@njit(cache=True)
def _build(lo, hi, leaf):
    n = len(lo)
    mid = (lo + hi) / 2
    order = np.arange(n)
    boxes, link = np.empty((2 * n + 1, 6)), np.zeros((2 * n + 1, 2), np.int64)
    todo = np.empty((128, 4), np.int64)
    todo[0] = 0, n, -1, 0
    top, count = 1, 0
    while top:
        top -= 1
        i, j, parent, side = todo[top]
        k = count
        count += 1
        o = order[i:j]
        for a in range(3):
            boxes[k, a], boxes[k, a + 3] = lo[o, a].min(), hi[o, a].max()
        if parent >= 0:
            link[parent, side] = k
        if j - i <= leaf:
            link[k, 0], link[k, 1] = -(i + 1), j - i
            continue
        axis, wide = 0, -1.0
        for a in range(3):
            q = mid[o, a]
            if q.max() - q.min() > wide:
                axis, wide = a, q.max() - q.min()
        m = (j - i) // 2
        order[i:j] = o[np.argsort(mid[o, axis])]
        todo[top], todo[top + 1] = (i, i + m, k, 0), (i + m, j, k, 1)
        top += 2
    return boxes[:count], link[:count], order


def tree(V, T, leaf=4):
    """Box tree over triangles: (boxes (n, 6), children/first (n, 2), triangles as corner + two edges)."""
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    boxes, link, order = _build(np.minimum(np.minimum(a, b), c), np.maximum(np.maximum(a, b), c), leaf)
    return boxes, link, np.c_[a, b - a, c - a][order]


@njit(cache=True, fastmath=True)
def hit(boxes, link, t, o, d, far):
    stack = np.empty(64, np.int64)
    n = 1
    stack[0] = 0
    ix, iy, iz = 1 / (d[0] + 1e-12), 1 / (d[1] + 1e-12), 1 / (d[2] + 1e-12)
    while n:
        n -= 1
        k = stack[n]
        b = boxes[k]
        x0, x1 = (b[0] - o[0]) * ix, (b[3] - o[0]) * ix
        y0, y1 = (b[1] - o[1]) * iy, (b[4] - o[1]) * iy
        z0, z1 = (b[2] - o[2]) * iz, (b[5] - o[2]) * iz
        near = max(min(x0, x1), min(y0, y1), min(z0, z1), 0.0)
        end = min(max(x0, x1), max(y0, y1), max(z0, z1), far)
        if near > end:
            continue
        if link[k, 0] < 0:
            s = -link[k, 0] - 1
            for i in range(s, s + link[k, 1]):
                q = t[i]
                px = d[1] * q[8] - d[2] * q[7]
                py = d[2] * q[6] - d[0] * q[8]
                pz = d[0] * q[7] - d[1] * q[6]
                det = q[3] * px + q[4] * py + q[5] * pz
                if abs(det) < 1e-12:
                    continue
                f = 1 / det
                sx, sy, sz = o[0] - q[0], o[1] - q[1], o[2] - q[2]
                u = (sx * px + sy * py + sz * pz) * f
                if u < 0 or u > 1:
                    continue
                qx = sy * q[5] - sz * q[4]
                qy = sz * q[3] - sx * q[5]
                qz = sx * q[4] - sy * q[3]
                v = (d[0] * qx + d[1] * qy + d[2] * qz) * f
                if v < 0 or u + v > 1:
                    continue
                w = (q[6] * qx + q[7] * qy + q[8] * qz) * f
                if 1e-4 < w < far:
                    return True
        else:
            stack[n], stack[n + 1] = link[k, 0], link[k, 1]
            n += 2
    return False


@njit(parallel=True, cache=True, fastmath=True)
def _light(P, N, boxes, link, t, rays, far, lift, turns):
    out = np.zeros(len(P), np.float32)
    m = len(rays)
    for i in prange(len(P)):
        n = N[i]
        a = np.array([1.0, 0, 0]) if abs(n[0]) < 0.8 else np.array([0, 1.0, 0])
        x = np.array([n[1] * a[2] - n[2] * a[1], n[2] * a[0] - n[0] * a[2], n[0] * a[1] - n[1] * a[0]])
        x /= np.sqrt((x * x).sum()) + 1e-12
        y = np.array([n[1] * x[2] - n[2] * x[1], n[2] * x[0] - n[0] * x[2], n[0] * x[1] - n[1] * x[0]])
        o = P[i] + n * lift
        turn = turns[i] * 6.283185307179586
        c, s = np.cos(turn), np.sin(turn)
        free = 0
        for k in range(m):
            u, v = rays[k, 0] * c - rays[k, 1] * s, rays[k, 0] * s + rays[k, 1] * c
            d = x * u + y * v + n * rays[k, 2]
            if not hit(boxes, link, t, o, d, far[k]):
                free += 1
        out[i] = free / m
    return out


def light(P, N, V, T, rays=64, near=1.0, far=22.0, lift=0.06, at=None):
    """Share of the sky each point sees (cosine-weighted). Rays have different lengths, so that near things count most.
    at: column and row of each point in the texture. Each point turns its rays by another angle, which leaves a fine grain that the
    bake smooths out; with the turn taken from the place, neighbours differ in both directions. By the points' order alone it would
    beat with the length of the rows and leave waves."""
    k = np.arange(rays) + 0.5
    r, a = np.sqrt(k / rays), k * 2.399963229728653
    d = np.c_[r * np.cos(a), r * np.sin(a), np.sqrt(1 - r * r)]
    L = near * (far / near) ** ((k * 0.6180339887498949) % 1.0)
    x, y = at if at is not None else (np.arange(len(P)), 0)
    turns = np.asarray(x * 0.7548776662466927 + y * 0.5698402909980532, float) % 1.0
    return _light(np.ascontiguousarray(P, float), np.ascontiguousarray(N, float), *tree(V, T), d, L, lift, turns)


@njit(parallel=True, cache=True, fastmath=True)
def _cast(P, D, boxes, link, t, far):
    out = np.full(len(P), 1e9)
    for i in prange(len(P)):
        if not hit(boxes, link, t, P[i], D[i], far):
            continue
        a, b = 0.0, far                                              # halve the ray until the nearest hit is pinned down
        for _ in range(16):
            m = (a + b) / 2
            if hit(boxes, link, t, P[i], D[i], m):
                b = m
            else:
                a = m
        out[i] = b
    return out


def cast(P, D, V, T, far=10.0):
    """Distance from points P along unit directions D to the nearest triangle (1e9: none within `far`)."""
    return _cast(np.ascontiguousarray(P, float), np.ascontiguousarray(D, float), *tree(V, T), far)


def capsule(a, b, ra, rb, n=20, m=10):
    """A plain rounded cylinder: stands in for neck, head and trunk."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    z = (b - a) / np.linalg.norm(b - a)
    x = np.cross(z, [1.0, 0, 0] if abs(z[0]) < 0.8 else [0, 1.0, 0])
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    rows = [(a, ra, t) for t in np.linspace(-np.pi / 2, 0, m)] + [(b, rb, t) for t in np.linspace(0, np.pi / 2, m)]
    f = np.linspace(0, 2 * np.pi, n, endpoint=False)
    V = np.concatenate([c + np.outer(np.cos(f), x) * r * np.cos(t) + np.outer(np.sin(f), y) * r * np.cos(t) + z * r * np.sin(t) for c, r, t in rows])
    g = np.arange(len(V)).reshape(len(rows), n)
    q = np.stack([g[:-1], g[1:], np.roll(g, -1, 1)[1:], np.roll(g, -1, 1)[:-1]], -1).reshape(-1, 4)
    return V, np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
