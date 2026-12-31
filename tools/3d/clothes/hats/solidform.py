"""Soft solid forms from distance fields: pads of fur that press against each other, turned into a net of points.

A field gives for every place its distance from the surface (minus = inside). It need not be exact, only smooth and with
the right zero: the net's points are moved onto the zero line and their normals are the field's own slope.
"""
import numpy as np


def join(a, b, r):
    """Both together, the crease between them rounded by r."""
    h = np.clip(0.5 + 0.5 * (b - a) / r, 0, 1)
    return b + (a - b) * h - r * h * (1 - h)


def cut(a, b, r):
    """What both have in common, its edge rounded by r."""
    return -join(-a, -b, r)


def slope(field, p, e=0.05):
    """Direction in which the field grows fastest."""
    k = np.eye(3) * e
    g = np.stack([field(p + k[i]) - field(p - k[i]) for i in range(3)], -1)
    return g / np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-12)


def drop(field, p, times=6, e=0.05):
    """Moves points onto the surface."""
    p = np.array(p, float)
    k = np.eye(3) * e
    for _ in range(times):
        d = field(p)
        g = np.stack([field(p + k[i]) - field(p - k[i]) for i in range(3)], -1) / (2 * e)
        p -= (np.clip(d, -0.5, 0.5) / np.maximum((g * g).sum(-1), 0.05))[..., None] * g
    return p


def net(field, lo, hi, step):
    """Triangles over the zero line of a field inside a box (surface nets: one point for each cell the surface runs through)."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    n = np.ceil((hi - lo) / step).astype(int) + 1
    ax = [lo[i] + step * np.arange(n[i]) for i in range(3)]
    F = field(np.stack(np.meshgrid(*ax, indexing="ij"), -1))
    inside = F < 0
    c = [inside[i : n[0] - 1 + i, j : n[1] - 1 + j, k : n[2] - 1 + k] for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    s = sum(x.astype(int) for x in c)
    on = (s > 0) & (s < 8)
    num = np.full(on.shape, -1)
    num[on] = np.arange(on.sum())
    p = lo + (np.argwhere(on) + 0.5) * step
    tri = []
    for a in range(3):                                               # an edge of the grid that crosses the surface: a square of the four cells round it
        b, d = (a + 1) % 3, (a + 2) % 3
        i0, i1 = [slice(None)] * 3, [slice(None)] * 3
        i0[a], i1[a] = slice(0, -1), slice(1, None)
        x = inside[tuple(i0)] != inside[tuple(i1)]
        for e in (b, d):                                             # not on the box's own sides
            q = [slice(None)] * 3
            q[e] = 0
            x[tuple(q)] = False
            q[e] = -1
            x[tuple(q)] = False
        at = np.argwhere(x)
        ub, ud = np.eye(3, dtype=int)[b], np.eye(3, dtype=int)[d]
        v = [num[tuple((at - o).T)] for o in (0 * ub, ub, ub + ud, ud)]
        out = inside[tuple(i0)][tuple(at.T)]
        q = np.stack(v, 1)
        q[~out] = q[~out][:, ::-1]
        tri += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    return drop(field, p), np.concatenate(tri)
