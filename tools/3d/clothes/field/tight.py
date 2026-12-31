"""Packs the pieces on the texture: the same search as the common layout.py, but the square is kept as rows of bits, so that a
place for a piece is found in well under a millisecond and thousands of orders can be tried."""
from multiprocessing import Pool

import numpy as np
from numba import njit

from layout import cross2, fill, turned


@njit(cache=True)
def _bits(m):
    """Rows of a mask as 64-bit words, one word of room at the end for shifting."""
    h, w = m.shape
    out = np.zeros((h, w // 64 + 2), np.uint64)
    for y in range(h):
        for x in range(w):
            if m[y, x]:
                out[y, x >> 6] |= np.uint64(1) << np.uint64(x & 63)
    return out


@njit(cache=True)
def _clear(taken, b, y, x):
    """Whether the piece's bits meet none that are taken, with its corner at (y, x)."""
    q, s = x >> 6, np.uint64(x & 63)
    back = np.uint64(63) - s
    for r in range(b.shape[0]):
        last = np.uint64(0)
        for j in range(b.shape[1]):
            v = b[r, j]
            if ((v << s) | ((last >> back) >> np.uint64(1))) & taken[y + r, q + j]:
                return False
            last = v
    return True


@njit(cache=True)
def _find(taken, b, h, w, cells):
    """The free place with the least height, further left if equal: (cost, y, x); cost < 0: none."""
    best, by, bx = -1.0, 0, 0
    for y in range(cells - h):
        if best >= 0 and y >= best:
            break
        for x in range(cells - w):
            c = y + 0.02 * x
            if best >= 0 and c >= best:
                break
            if _clear(taken, b, y, x):
                best, by, bx = c, y, x
                break
    return best, by, bx


@njit(cache=True)
def _take(taken, b, y, x):
    q, s = x >> 6, np.uint64(x & 63)
    back = np.uint64(63) - s
    for r in range(b.shape[0]):
        last = np.uint64(0)
        for j in range(b.shape[1]):
            v = b[r, j]
            taken[y + r, q + j] |= (v << s) | ((last >> back) >> np.uint64(1))
            last = v


class Square:
    def __init__(self, charts, tris):
        self.tris, self.turned, self.masks = tris, [[turned(c, k) for k in range(4)] for c in charts], {}

    def mask(self, i, k, scale, cells, gap):
        key = i, k, scale, cells
        if key not in self.masks:
            p = self.turned[i][k]
            lo = p.min(0)
            q = (p - lo) * scale * cells + 1 + gap
            w, h = np.ceil(q.max(0)).astype(int) + 2 + gap
            if w >= cells or h >= cells:
                self.masks[key] = None
            else:
                m = fill(np.zeros((h, w), bool), q[self.tris[i]])
                grown = m.copy()
                for _ in range(gap):
                    grown[1:] |= grown[:-1].copy()
                    grown[:-1] |= grown[1:].copy()
                    grown[:, 1:] |= grown[:, :-1].copy()
                    grown[:, :-1] |= grown[:, 1:].copy()
                self.masks[key] = _bits(m), _bits(grown), h, w, lo
        return self.masks[key]

    def attempt(self, scale, order, turns, cells=512, gap=1):
        """Places all pieces in this order, or returns None."""
        if len(self.masks) > 4000:
            self.masks.clear()
        taken = np.zeros((cells, cells // 64 + 3), np.uint64)
        place = [None] * len(order)
        for i in order:
            best = None
            for k in turns[i]:
                m = self.mask(i, k, scale, cells, gap)
                if m is None:
                    continue
                c, y, x = _find(taken, m[1], m[2], m[3], cells)
                if c >= 0 and (best is None or c + m[2] < best[0]):
                    best = c + m[2], k, y, x, m
            if best is None:
                return None
            _, k, y, x, m = best
            _take(taken, m[0], y, x)
            place[i] = k, np.array([x + 1 + gap, y + 1 + gap]) / cells - m[4] * scale
        return place


def other(order, turns, rng):
    """The order with one or two pieces moved, and perhaps one laid as it would not choose itself, or freed again."""
    a, t = list(order), list(turns)
    for _ in range(1 + (rng.random() < 0.3)):
        i = a.pop(int(rng.random() ** 1.5 * len(a)))
        a.insert(int(rng.random() * (len(a) + 1)), i)
    if rng.random() < 0.6:
        t[a[int(rng.random() ** 1.5 * len(a))]] = [(0, 1, 2, 3), (0,), (1,), (2,), (3,)][rng.integers(5)]
    return a, t


def packed(charts, tris, seed, tries, fine, cells=512, gap=1):
    """Returns the scale and (quarter turns, offset) of each piece on the unit square. tries, fine: how many other orders and
    turns are tried on a square three times as coarse, and then on the true one."""
    q = Square(charts, tris)
    area = sum(0.5 * abs(cross2(c[t[:, 1]] - c[t[:, 0]], c[t[:, 2]] - c[t[:, 0]])).sum() for c, t in zip(charts, tris))
    order = [int(i) for i in np.argsort([-np.ptp(c, 0).max() * np.sqrt(np.ptp(c, 0).prod()) for c in charts])]
    turns, rng = [(0, 1, 2, 3)] * len(charts), np.random.default_rng(seed)
    s, best = 0.6 / np.sqrt(area), None
    for grid, times, up in (((cells // 3, 0), tries, 1.004), ((cells, gap), fine, 1.002)):
        best = q.attempt(s, order, turns, *grid)
        while best is None:
            s *= 0.985
            best = q.attempt(s, order, turns, *grid)
        for i in range(times + 1):
            a, t = other(order, turns, rng) if i else (order, turns)
            new = q.attempt(s, a, t, *grid)
            if new is None:
                continue
            order, turns, best = a, t, new                           # as good will do: it leads on
            while (new := q.attempt(s * up, a, t, *grid)) is not None:
                s, best = s * up, new
    return s, best


def pack(charts, tris, tries=1500, fine=100, seeds=4):
    """The best of several searches side by side: each gets stuck somewhere else."""
    with Pool(seeds) as pool:
        return max(pool.starmap(packed, [(charts, tris, s, tries, fine) for s in range(seeds)], 1), key=lambda a: a[0])
