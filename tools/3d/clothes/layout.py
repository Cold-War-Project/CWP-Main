"""Texture layout: lays each piece flat with as little stretching as possible and packs the pieces on a square."""
from multiprocessing import Pool

from threads import THREADS
import numpy as np
import scipy.sparse as sp
from numba import njit
from scipy.sparse.linalg import factorized


def cross2(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def flatten(V, tri, uv, times=60):
    """Lay a patch of triangles flat, as rigidly as possible (local/global iterations), from the start layout uv."""
    V, uv = np.asarray(V, float), np.array(uv, float)
    a, b, c = V[tri[:, 0]], V[tri[:, 1]], V[tri[:, 2]]
    e1 = b - a
    l1 = np.linalg.norm(e1, axis=1)
    x = e1 / np.maximum(l1, 1e-9)[:, None]
    n = np.cross(e1, c - a)
    area2 = np.linalg.norm(n, axis=1)
    n = n / np.maximum(area2, 1e-9)[:, None]
    y = np.cross(n, x)
    flat = np.stack([np.zeros((len(tri), 2)), np.c_[l1, 0 * l1], np.c_[((c - a) * x).sum(1), ((c - a) * y).sum(1)]], 1)
    # does the start layout keep the triangles' sense?
    s = uv[tri]
    turn = np.sign((cross2(s[:, 1] - s[:, 0], s[:, 2] - s[:, 0]) * area2).sum())
    if turn < 0:
        flat[..., 1] *= -1
    I, J, W, H = [], [], [], []
    for k in range(3):
        i, j, o = tri[:, (k + 1) % 3], tri[:, (k + 2) % 3], tri[:, k]
        u, v = V[i] - V[o], V[j] - V[o]
        cot = (u * v).sum(1) / np.maximum(np.linalg.norm(np.cross(u, v), axis=1), 1e-9)
        w = np.clip(cot, 0.02, 20) * 0.5
        I.append(i), J.append(j), W.append(w), H.append(flat[:, (k + 1) % 3] - flat[:, (k + 2) % 3])
    m = len(V)
    i, j, w = np.concatenate(I), np.concatenate(J), np.concatenate(W)
    L = sp.coo_matrix((np.r_[w, w, -w, -w], (np.r_[i, j, i, j], np.r_[i, j, j, i])), (m, m)).tocsc()
    solve = factorized((L + sp.coo_matrix(([1.0], ([0], [0])), (m, m))).tocsc())
    f = len(tri)
    for _ in range(times):
        S = np.zeros((f, 2, 2))
        for k in range(3):
            d = uv[I[k]] - uv[J[k]]
            S += (W[k][:, None] * d)[:, :, None] * H[k][:, None, :]
        A, _, Bt = np.linalg.svd(S)
        d = np.sign(np.linalg.det(A @ Bt))
        A[:, :, 1] *= d[:, None]
        R = A @ Bt
        rhs = np.zeros((m, 2))
        for k in range(3):
            q = W[k][:, None] * np.einsum("fij,fj->fi", R, H[k])
            np.add.at(rhs, I[k], q)
            np.add.at(rhs, J[k], -q)
        rhs[0] += uv[0]
        uv = np.stack([solve(rhs[:, 0]), solve(rhs[:, 1])], 1)
    return uv


def stretch(V, tri, uv):
    """Largest and smallest scale of each triangle in the layout (1, 1 = true size), and the triangles' areas."""
    a, b, c = V[tri[:, 0]], V[tri[:, 1]], V[tri[:, 2]]
    x = (b - a) / np.maximum(np.linalg.norm(b - a, axis=1), 1e-9)[:, None]
    n = np.cross(b - a, c - a)
    A = np.linalg.norm(n, axis=1)
    y = np.cross(n / np.maximum(A, 1e-9)[:, None], x)
    P = np.stack([np.c_[((b - a) * x).sum(1), ((c - a) * x).sum(1)], np.c_[((b - a) * y).sum(1), ((c - a) * y).sum(1)]], 1)
    s = uv[tri]
    U = np.stack([s[:, 1] - s[:, 0], s[:, 2] - s[:, 0]], -1)
    J = U @ np.linalg.inv(P + np.eye(2) * 1e-9)
    v = np.linalg.svd(J, compute_uv=False)
    return v[:, 0], v[:, 1], A / 2


@njit(cache=True)
def fill(mask, tris):
    """Draw triangles (n, 3, 2) given in cells into a mask, generously: every touched cell counts."""
    H, W = mask.shape
    for t in tris:
        d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[1, 1] - t[0, 1]) * (t[2, 0] - t[0, 0])
        if abs(d) < 1e-9:
            continue
        for y in range(max(int(np.floor(t[:, 1].min())) - 1, 0), min(int(np.ceil(t[:, 1].max())) + 1, H)):
            for x in range(max(int(np.floor(t[:, 0].min())) - 1, 0), min(int(np.ceil(t[:, 0].max())) + 1, W)):
                hit = True
                for k in range(3):
                    p, q = t[k], t[(k + 1) % 3]
                    ex, ey = (q[0] - p[0]) * np.sign(d), (q[1] - p[1]) * np.sign(d)
                    if (ex * (y + 0.5 - p[1]) - ey * (x + 0.5 - p[0])) / max(np.hypot(ex, ey), 1e-9) <= -0.75:
                        hit = False
                        break
                if hit:
                    mask[y, x] = True
    return mask


def pack(charts, tris, seeds=range(8)):
    """The best of several searches, side by side: each gets stuck somewhere else."""
    with Pool(min(len(seeds), THREADS)) as pool:              # no more than there is work for: on Windows each loads everything anew
        return max(pool.starmap(packed, [(charts, tris, s) for s in seeds], 1), key=lambda a: a[0])


def packed(charts, tris, seed, cells=512, gap=1, tries=900):
    """Place charts (lists of points, true size) on a unit square; returns scale and (quarter turns, offset) of each.
    tries: that many other orders and turns are tried on a coarser square first (fixed seed)."""
    def attempt(scale, order, turns, cells=cells, gap=gap):
        size = 2 * cells
        taken = np.zeros((size, size), np.float32)
        taken[cells - 1:, :] = 1
        taken[:, cells - 1:] = 1
        place = [None] * len(charts)
        F = np.fft.rfft2(taken)
        for i in order:
            best = None
            for k in turns[i]:
                p = turned(charts[i], k)
                lo = p.min(0)
                q = (p - lo) * scale * cells + 1 + gap
                w, h = np.ceil(q.max(0)).astype(int) + 2 + gap
                if w >= cells or h >= cells:
                    continue
                m = fill(np.zeros((h, w), bool), q[tris[i]])
                grown = m.copy()
                for _ in range(gap):
                    grown[1:] |= grown[:-1].copy()
                    grown[:-1] |= grown[1:].copy()
                    grown[:, 1:] |= grown[:, :-1].copy()
                    grown[:, :-1] |= grown[:, 1:].copy()
                K = np.zeros((size, size), np.float32)
                K[:h, :w] = grown
                hit = np.fft.irfft2(F * np.conj(np.fft.rfft2(K)), s=(size, size))
                free = hit[:cells - h, :cells - w] < 0.5
                if not free.any():
                    continue
                y, x = np.nonzero(free)
                cost = (y + h) * 1.0 + 0.02 * x
                b = np.argmin(cost)
                if best is None or cost[b] < best[0]:
                    best = (cost[b], k, x[b], y[b], m, lo)
            if best is None:
                return None
            _, k, x, y, m, lo = best
            taken[y:y + m.shape[0], x:x + m.shape[1]] += m
            F = np.fft.rfft2(taken)
            place[i] = (k, np.array([x + 1 + gap, y + 1 + gap]) / cells - lo * scale)
        return place

    area = sum(0.5 * abs(cross2(c[t[:, 1]] - c[t[:, 0]], c[t[:, 2]] - c[t[:, 0]])).sum() for c, t in zip(charts, tris))
    hi = 1 / np.sqrt(area)
    order = np.argsort([-np.ptp(c, 0).max() * np.sqrt(np.ptp(c, 0).prod()) for c in charts])
    turns = [(0, 1, 2, 3)] * len(charts)
    rng, rough = np.random.default_rng(seed), (cells // 3, 0)
    s = 0.6 * hi
    while attempt(s * 1.004, order, turns, *rough):
        s *= 1.004
    for _ in range(tries):
        a, t = list(order), list(turns)
        i = a.pop(int(rng.random() ** 1.5 * len(a)))
        a.insert(int(rng.random() * (len(a) + 1)), i)
        if rng.random() < 0.6:                                       # one laid as it would not choose itself, or freed again
            t[a[int(rng.random() ** 1.5 * len(a))]] = [(0, 1, 2, 3), (0,), (1,), (2,), (3,)][rng.integers(5)]
        if attempt(s, a, t, *rough):                                 # as good will do: it leads on
            order, turns = a, t
            while attempt(s * 1.002, a, t, *rough):
                s *= 1.002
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


def turned(p, k):
    """Turn points by k quarter turns."""
    for _ in range(k % 4):
        p = np.stack([-p[:, 1], p[:, 0]], 1)
    return p
