"""Thins a fine tube of cloth out to a small number of triangles that lie along its folds.

Points are taken away one by one, always the one whose loss moves the surface least (quadric error), so flat cloth
ends up with a few large triangles and creases keep their edges. Every point that stays is a point of the fine grid,
which is all the texture bake needs to know.
"""
import heapq

import threads  # before numba
import numpy as np
from numba import njit


@njit(cache=True)
def _others(c, tri):
    t, i = c // 3, c % 3
    return tri[t, (i + 1) % 3], tri[t, (i + 2) % 3]


@njit(cache=True)
def _run(V, rc, period, tri, mask, fixed, weight, target, slim):
    n, m = len(V), len(tri)
    alive = np.ones(m, np.bool_)
    head, nxt = np.full(n, -1), np.full(3 * m, -1)
    Q = np.zeros((n, 10))
    for t in range(m):
        a, b, c = V[tri[t, 0]], V[tri[t, 1]], V[tri[t, 2]]
        k = np.cross(b - a, c - a)
        L = np.sqrt((k * k).sum())
        if L > 1e-12:
            k = k / L
            d = -(k * a).sum()
            p = (k[0], k[1], k[2], d)
            w = L / 2 * (weight[tri[t, 0]] + weight[tri[t, 1]] + weight[tri[t, 2]]) / 3
            j = 0
            for x in range(4):
                for y in range(x, 4):
                    for i in range(3):
                        Q[tri[t, i], j] += w * p[x] * p[y]
                    j += 1
        for i in range(3):
            nxt[3 * t + i] = head[tri[t, i]]
            head[tri[t, i]] = 3 * t + i
    stamp = np.zeros(n, np.int64)
    gone = np.zeros(n, np.bool_)

    def cost(u, v):
        if mask[u] & 6:                                              # points on an end that nothing joins go first
            return -1.0
        q = Q[u] + Q[v]
        x, y, z = V[v]
        e = (q[0] * x * x + 2 * q[1] * x * y + 2 * q[2] * x * z + 2 * q[3] * x + q[4] * y * y + 2 * q[5] * y * z + 2 * q[6] * y
             + q[7] * z * z + 2 * q[8] * z + q[9])
        d = V[u] - V[v]
        return e + slim * (d * d).sum()

    heap = [(0.0, 0, 0, np.int64(0), np.int64(0)) for _ in range(0)]
    for t in range(m):
        for i in range(3):
            u, v = tri[t, i], tri[t, (i + 1) % 3]
            for a, b in ((u, v), (v, u)):
                if not fixed[a] and (mask[a] & mask[b]) == mask[a]:
                    heap.append((cost(a, b), a, b, stamp[a], stamp[b]))
    heapq.heapify(heap)
    left = m
    while left > target and heap:
        e, u, v, su, sv = heapq.heappop(heap)
        if gone[u] or gone[v] or stamp[u] != su or stamp[v] != sv:
            continue
        # the two points may share only the points opposite their common edge
        ring, shared, dead = [0 for _ in range(0)], 0, 0
        c = head[u]
        while c >= 0:
            if alive[c // 3]:
                a, b = _others(c, tri)
                ring.append(a)
                ring.append(b)
                if a == v or b == v:
                    dead += 1
            c = nxt[c]
        far = [0 for _ in range(0)]
        c = head[v]
        while c >= 0:
            if alive[c // 3]:
                a, b = _others(c, tri)
                for x in (a, b):
                    if x != u and x in ring and x not in far:
                        far.append(x)
                        shared += 1
            c = nxt[c]
        if shared != dead or dead == 0:
            continue
        # no triangle may turn over, on the cloth or in the flat
        ok = True
        c = head[u]
        while c >= 0 and ok:
            if alive[c // 3]:
                a, b = _others(c, tri)
                if a != v and b != v:
                    k0, k1 = np.cross(V[a] - V[u], V[b] - V[u]), np.cross(V[a] - V[v], V[b] - V[v])
                    l0, l1 = np.sqrt((k0 * k0).sum()), np.sqrt((k1 * k1).sum())
                    edge = max(((V[a] - V[v]) ** 2).sum(), ((V[b] - V[v]) ** 2).sum(), ((V[a] - V[b]) ** 2).sum())
                    if (k0 * k1).sum() < 0.35 * l0 * l1 or (l1 < 0.10 * edge and not mask[u] & 6):
                        ok = False
                    r1, c1, r2, c2 = rc[a, 0] - rc[v, 0], rc[a, 1] - rc[v, 1], rc[b, 0] - rc[v, 0], rc[b, 1] - rc[v, 1]
                    c1, c2 = c1 - period * np.round(c1 / period), c2 - period * np.round(c2 / period)
                    r3, c3, r4, c4 = rc[a, 0] - rc[u, 0], rc[a, 1] - rc[u, 1], rc[b, 0] - rc[u, 0], rc[b, 1] - rc[u, 1]
                    c3, c4 = c3 - period * np.round(c3 / period), c4 - period * np.round(c4 / period)
                    if (r1 * c2 - r2 * c1) * (r3 * c4 - r4 * c3) <= 0:
                        ok = False
            c = nxt[c]
        if not ok:
            continue
        # u goes to v
        last, c = -1, head[u]
        while c >= 0:
            t = c // 3
            if alive[t]:
                a, b = _others(c, tri)
                if a == v or b == v:
                    alive[t] = False
                    left -= 1
                else:
                    tri[t, c % 3] = v
            last, c = c, nxt[c]
        nxt[last] = head[v]
        head[v] = head[u]
        gone[u] = True
        Q[v] += Q[u]
        stamp[v] += 1
        seen = [0 for _ in range(0)]
        c = head[v]
        while c >= 0:
            if alive[c // 3]:
                for x in _others(c, tri):
                    if x not in seen:
                        seen.append(x)
                        for a, b in ((x, v), (v, x)):
                            if not fixed[a] and (mask[a] & mask[b]) == mask[a]:
                                heapq.heappush(heap, (cost(a, b), a, b, stamp[a], stamp[b]))
            c = nxt[c]
    return tri, alive


def net(V, rc, period, tri, mask, fixed, weight, target, slim=2e-4):
    """Thin out any net of points V. rc: a flat place for each, on which no triangle may turn over; its columns repeat after
    `period`. mask: bits of the lines a point lies on (2 and 4: ends that nothing joins); it goes only along all of them.
    Returns the triangles, changed in place, and which of them are left."""
    return _run(np.ascontiguousarray(V, float), np.ascontiguousarray(rc, float), float(period), np.array(tri), mask, fixed, weight, int(target), float(slim))


def tube(P, target, top, bottom, seam=True, weight=None, slim=2e-4):
    """Thin out a grid (rows, columns, 3) whose columns run round (first column = last column).
    top, bottom: columns that stay in the first and last row, where other cloth is joined; every other point of these
    rows goes. Returns (row, column) of the points and the triangles; the first column's points are doubled at the last."""
    P = np.asarray(P, float)
    R, C = P.shape[0], P.shape[1] - 1
    V = P[:, :C].reshape(-1, 3)
    g = np.arange(R * C).reshape(R, C)
    gc = np.c_[g, g[:, :1]]
    q = np.stack([gc[:-1, :-1], gc[1:, :-1], gc[1:, 1:], gc[:-1, 1:]], -1).reshape(-1, 4)
    tri = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    mask, fixed = np.zeros((R, C), np.int64), np.zeros((R, C), bool)
    if seam:
        mask[:, 0] |= 1
    mask[0] |= 2
    mask[-1] |= 4
    fixed[0, np.asarray(top, int) % C] = fixed[-1, np.asarray(bottom, int) % C] = True
    fixed[[0, -1], 0] = True
    rc = np.stack(np.meshgrid(np.arange(R), np.arange(C), indexing="ij"), -1).reshape(-1, 2).astype(float)
    w = np.ones(R * C) if weight is None else np.asarray(weight, float)[:, :C].ravel()
    T, left = net(V, rc, C, tri, mask.ravel(), fixed.ravel(), w, target, slim)
    T = T[left]
    fix = fixed.ravel()
    for v in np.unique(T[(mask.ravel()[T] >= 2) & ~fix[T]]):         # one that could not go leaves a slit there: it joins a neighbour in its row
        at = T[(T == v).any(1)]
        way = [b for b in np.unique(at) if b != v and rc[b, 0] == rc[v, 0]]
        old = np.cross(V[at[:, 1]] - V[at[:, 0]], V[at[:, 2]] - V[at[:, 0]])

        def turned(b):
            t = np.where(at == v, b, at)
            new, ok = np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]), (at != b).all(1)
            return ((new * old).sum(1) / np.maximum(np.linalg.norm(new, axis=1) * np.linalg.norm(old, axis=1), 1e-12))[ok].min()
        T = np.where(T == v, max(way, key=turned), T)
        T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
    # cut the tube open along its seam: triangles that reach it from the other side get the last column
    c = rc[T][:, :, 1]
    far = (c.max(1) > C / 2)[:, None] & (c == 0)
    key = T + far * R * C
    keep, inv = np.unique(key, return_inverse=True)
    out = rc[keep % (R * C)].copy()
    out[keep >= R * C, 1] = C
    return out, inv.reshape(-1, 3)
