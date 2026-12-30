"""The common texture layout with a faster search. The common one tests all places of a chart at once with Fourier transforms;
this one walks along the rows and stops at the first free place, which finds the same layouts in a fraction of the time."""
import numpy as np
from numba import njit

from garment import common

common(globals())


@njit(cache=True)
def _first(taken, py, px, h, w, best):
    """The free place with the lowest y + 0.02 x (below `best`) for a shape given as cells (py, px)."""
    cells = taken.shape[0]
    bx = by = -1
    for y in range(cells - h):
        if y >= best:
            break
        for x in range(cells - w):
            if y + 0.02 * x >= best:
                break
            free = True
            for k in range(len(py)):
                if taken[y + py[k], x + px[k]]:
                    free = False
                    break
            if free:
                best, bx, by = y + 0.02 * x, x, y
                break
    return best, bx, by


def _shape(chart, tri, k, scale, cells, gap):
    p = turned(chart, k)                                             # noqa: F821
    lo = p.min(0)
    q = (p - lo) * scale * cells + 1 + gap
    w, h = np.ceil(q.max(0)).astype(int) + 2 + gap
    if w >= cells or h >= cells:
        return None
    m = fill(np.zeros((h, w), bool), q[tri])                         # noqa: F821
    grown = m.copy()
    for _ in range(gap):
        grown[1:] |= grown[:-1].copy()
        grown[:-1] |= grown[1:].copy()
        grown[:, 1:] |= grown[:, :-1].copy()
        grown[:, :-1] |= grown[:, 1:].copy()
    y, x = np.nonzero(grown)
    o = np.random.default_rng(0).permutation(len(y))                 # in no order: a place that is not free shows it at once
    return m, y[o], x[o], h, w, lo


def packed(charts, tris, seed, cells=512, gap=1, tries=900):
    """As the common one: scale, and (quarter turns, offset) of each chart."""
    known = {}

    def shape(i, k, scale, cells, gap):
        key = i, k, scale, cells
        if key not in known:
            known[key] = _shape(charts[i], tris[i], k, scale, cells, gap)
        return known[key]

    def attempt(scale, order, turns, cells=cells, gap=gap):
        taken = np.zeros((cells, cells), bool)
        taken[-1], taken[:, -1] = True, True
        place = [None] * len(charts)
        for i in order:
            best = None
            for k in turns[i]:
                s = shape(i, k, scale, cells, gap)
                if s is None:
                    continue
                m, py, px, h, w, lo = s
                cost, x, y = _first(taken, py, px, h, w, 1e9 if best is None else best[0] - h)
                if x >= 0:
                    best = cost + h, k, x, y, m, lo
            if best is None:
                return None
            _, k, x, y, m, lo = best
            taken[y:y + m.shape[0], x:x + m.shape[1]] |= m
            place[i] = (k, np.array([x + 1 + gap, y + 1 + gap]) / cells - lo * scale)
        return place

    area = sum(0.5 * abs(cross2(c[t[:, 1]] - c[t[:, 0]], c[t[:, 2]] - c[t[:, 0]])).sum() for c, t in zip(charts, tris))      # noqa: F821
    hi = 1 / np.sqrt(area)
    order = np.argsort([-np.ptp(c, 0).max() * np.sqrt(np.ptp(c, 0).prod()) for c in charts])
    turns = [(0, 1, 2, 3)] * len(charts)
    rng, rough = np.random.default_rng(seed), (cells // 3, 0)
    s = 0.6 * hi
    while attempt(s * 1.004, order, turns, *rough):
        s *= 1.004
        known.clear()
    for _ in range(tries):
        a, t = list(order), list(turns)
        i = a.pop(int(rng.random() ** 1.5 * len(a)))
        a.insert(int(rng.random() * (len(a) + 1)), i)
        if rng.random() < 0.6:
            t[a[int(rng.random() ** 1.5 * len(a))]] = [(0, 1, 2, 3), (0,), (1,), (2,), (3,)][rng.integers(5)]
        if attempt(s, a, t, *rough):
            order, turns = a, t
            while attempt(s * 1.002, a, t, *rough):
                s *= 1.002
                known.clear()
    known.clear()
    lo, best = 0.6 * hi, None
    while best is None:
        best = attempt(lo, order, turns)
        if best is None:
            lo *= 0.92
    good = lo
    for _ in range(7):
        mid = (good + hi) / 2
        a = attempt(mid, order, turns)
        if a is None:
            hi = mid
        else:
            good, best = mid, a
    return good, best
