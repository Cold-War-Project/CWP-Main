"""The common light calculation with its box tree built by compiled code: the same tree in a hundredth of the time."""
import numpy as np
from numba import njit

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
