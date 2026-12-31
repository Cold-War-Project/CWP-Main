"""The common light calculation with its box tree built by compiled code: the same tree in a hundredth of the time. Every point also turns
its rays by chance; turned by its number in the picture, they drew a herringbone on a curved collar."""
import numpy as np
from numba import njit, prange

from garment import common

common(globals())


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
    """As the common one: (boxes, children/first, triangles as corner + two edges)."""
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    boxes, link, order = _build(np.minimum(np.minimum(a, b), c), np.maximum(np.maximum(a, b), c), leaf)
    return boxes, link, np.c_[a, b - a, c - a][order]


@njit(parallel=True, cache=True, fastmath=True)
def _light(P, N, boxes, link, t, rays, far, lift):
    out = np.zeros(len(P), np.float32)
    m = len(rays)
    for i in prange(len(P)):
        n = N[i]
        a = np.array([1.0, 0, 0]) if abs(n[0]) < 0.8 else np.array([0, 1.0, 0])
        x = np.array([n[1] * a[2] - n[2] * a[1], n[2] * a[0] - n[0] * a[2], n[0] * a[1] - n[1] * a[0]])
        x /= np.sqrt((x * x).sum()) + 1e-12
        y = np.array([n[1] * x[2] - n[2] * x[1], n[2] * x[0] - n[0] * x[2], n[0] * x[1] - n[1] * x[0]])
        o = P[i] + n * lift
        h = np.sin(P[i, 0] * 129.898 + P[i, 1] * 782.33 + P[i, 2] * 377.19) * 43758.5453
        turn = (h - np.floor(h)) * 6.283185307179586
        c, s = np.cos(turn), np.sin(turn)
        free = 0
        for k in range(m):
            u, v = rays[k, 0] * c - rays[k, 1] * s, rays[k, 0] * s + rays[k, 1] * c
            if not hit(boxes, link, t, o, x * u + y * v + n * rays[k, 2], far[k]):      # noqa: F821
                free += 1
        out[i] = free / m
    return out


common_light = light                                                 # noqa: F821


def light(P, N, V, T, rays=64, near=1.0, far=22.0, lift=0.06):
    """As the common one, with twice the rays for what is close: by chance alone they are rougher."""
    return common_light(P, N, V, T, 2 * rays if far < 5 else rays, near, far, lift)
