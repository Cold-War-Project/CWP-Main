"""The other blouse's neck: a soft band round the neck, tied in front to a bow with two loops and two short ends.

Band and knot are drawn. Loops and ends are strips of cloth, gathered into the knot and let hang: a small simulation with the
cloth's real weight and stiffness lays them on blouse and lapels, and the folds come by themselves. Units: cm, g, s.
"""
import math

import threads  # before numba
import numba as nb
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d

from occlusion import cast
from surface import grid_normals, refine, unit

FAST = dict(cache=True, fastmath=True)
CELL = 0.20                                                          # from one point of a strip to the next
WEIGHT, STIFF = 0.013, 70.0                                          # doubled crepe: g for each cm2, bending stiffness in dyn cm
THICK = 0.17                                                         # layers keep so far apart
KNOT = np.array([0.0, 132.75, -11.05])                               # its middle
KNOT_SIZE = np.array([1.18, 1.18, 1.08])                             # against the shape drawn below, about 2 x 2 x 1.5 cm
# The band round the neck: its lower edge and its fold, from the knot to the centre back. At the sides it reaches out to the
# jacket's collar: through a slit between the two one saw her neck when she turned her head.
BAND_LOW = [(-0.3, 132.1, -10.0), (2.8, 133.2, -9.2), (5.6, 134.4, -6.4), (6.8, 135.65, -2.6), (5.8, 136.1, 0.95), (3.1, 136.3, 2.85), (0, 136.4, 3.35)]
BAND_TOP = [(-0.25, 134.0, -10.05), (2.45, 135.3, -8.95), (5.0, 137.3, -5.85), (5.9, 138.4, -2.65), (5.0, 139.15, 0.15), (2.7, 139.65, 1.75), (0, 139.8, 2.2)]


@nb.njit(**FAST)
def pairs(x, home, cell, near, far2, out):
    """Pairs of points closer than `near` that are not neighbours on their strip (home: strip, place on it)."""
    lo = np.array([x[:, 0].min(), x[:, 1].min(), x[:, 2].min()])
    n = np.array([int((x[:, c].max() - lo[c]) / cell) + 1 for c in range(3)])
    head = -np.ones(n[0] * n[1] * n[2], np.int64)
    follow = np.empty(len(x), np.int64)
    at = np.empty((len(x), 3), np.int64)
    for i in range(len(x)):
        for c in range(3):
            at[i, c] = int((x[i, c] - lo[c]) / cell)
        k = (at[i, 0] * n[1] + at[i, 1]) * n[2] + at[i, 2]
        follow[i] = head[k]
        head[k] = i
    m = 0
    for i in range(len(x)):
        for a in range(max(at[i, 0] - 1, 0), min(at[i, 0] + 2, n[0])):
            for b in range(max(at[i, 1] - 1, 0), min(at[i, 1] + 2, n[1])):
                for c in range(max(at[i, 2] - 1, 0), min(at[i, 2] + 2, n[2])):
                    j = head[(a * n[1] + b) * n[2] + c]
                    while j >= 0:
                        if j > i and m < len(out):
                            d = (x[i, 0] - x[j, 0]) ** 2 + (x[i, 1] - x[j, 1]) ** 2 + (x[i, 2] - x[j, 2]) ** 2
                            if d < near * near and (home[i, 0] != home[j, 0] or (home[i, 1] - home[j, 1]) ** 2 + (home[i, 2] - home[j, 2]) ** 2 > far2):
                                out[m, 0], out[m, 1] = i, j
                                m += 1
                        j = follow[j]
    return m


@nb.njit(**FAST)
def hang(x, im, e, rest, ke, b, kb, bent, home, grids, puff, ground, gx, gy, gd, gap, thick, knot, steps, dt, drag, grip, g, cling):
    """Lets the strips fall and settle. x: points, im: inverse masses (0 = held), e, rest, ke: springs with their stiffness, b, kb:
    bending triples, bent: how far each is bent at rest, which keeps gathers and pressed folds, grids: (first point, rows, columns)
    of each strip, puff: pressure on its outer side, ground: depth z of what
    lies under the bow, on a grid of x and y from (gx, gy) in steps gd; the front is towards -z. thick: how far layers keep apart,
    but not in the knot, where they are pressed together. cling: how strongly each point is drawn to what lies under it."""
    n = len(x)
    v, old = np.zeros_like(x), np.empty_like(x)
    push = np.zeros_like(x)
    near = np.empty((60 * n, 2), np.int64)
    m, i2 = 0, 1.0 / (dt * dt)
    for s in range(steps):
        if s % 12 == 0:
            m = pairs(x, home, 1.6 * thick, 1.5 * thick, (3.0 * thick) ** 2, near)
            push[:] = 0
            for k in range(len(grids)):
                o, R, C = grids[k]
                for r in range(1, R - 1):
                    for c in range(1, C - 1):
                        i = o + r * C + c
                        a, d = x[i + C] - x[i - C], x[i + 1] - x[i - 1]
                        push[i] = np.array([a[1] * d[2] - a[2] * d[1], a[2] * d[0] - a[0] * d[2], a[0] * d[1] - a[1] * d[0]]) * 0.25 * puff[k]
        calm = max(0.0, 1 - s * dt / 0.5)                            # at first the strips lie crossed: let them part slowly
        fade, keep = max(0.0, 1 - (drag + 120 * calm) * dt), thick * (1 - calm)
        for i in range(n):
            for c in range(3):
                old[i, c] = x[i, c]
            if im[i] > 0:
                for c in range(3):
                    v[i, c] = v[i, c] * fade + push[i, c] * im[i] * dt
                v[i, 1] -= g * dt
                v[i, 2] += cling[i] * dt
                for c in range(3):
                    x[i, c] += v[i, c] * dt
        for q_ in range(len(e)):
            q = q_ if s % 2 == 0 else len(e) - 1 - q_
            i, j = e[q]
            w = im[i] + im[j]
            if w == 0:
                continue
            dx, dy, dz = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1], x[i, 2] - x[j, 2]
            L = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
            la = -(L - rest[q]) / (w + i2 / ke[q]) / L
            for c, d in ((0, dx), (1, dy), (2, dz)):
                x[i, c] += im[i] * la * d
                x[j, c] -= im[j] * la * d
        for q in range(len(b)):
            i, j, k = b[q]
            S = im[i] + 4 * im[j] + im[k]
            if S == 0:
                continue
            dx, dy, dz = x[i, 0] - 2 * x[j, 0] + x[k, 0], x[i, 1] - 2 * x[j, 1] + x[k, 1], x[i, 2] - 2 * x[j, 2] + x[k, 2]
            L = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
            f = (L - bent[q]) / L / (S + i2 / kb[q])
            for c, d in ((0, dx), (1, dy), (2, dz)):
                la = -d * f
                x[i, c] += im[i] * la
                x[j, c] -= 2 * im[j] * la
                x[k, c] += im[k] * la
        for q in range(m):
            i, j = near[q]
            w = im[i] + im[j]
            if w == 0:
                continue
            dx, dy, dz = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1], x[i, 2] - x[j, 2]
            L = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
            far = math.sqrt((x[i, 0] - knot[0]) ** 2 + (x[i, 1] - knot[1]) ** 2 + (x[i, 2] - knot[2]) ** 2)
            room = keep * min(max((far - 1.3) / 1.2, 0.0), 1.0)
            if L < room:
                la = 0.5 * (room - L) / w / L
                for c, d in ((0, dx), (1, dy), (2, dz)):
                    x[i, c] += im[i] * la * d
                    x[j, c] -= im[j] * la * d
        for i in range(n):
            if im[i] == 0:
                continue
            a, d = (x[i, 0] - gx) / gd, (x[i, 1] - gy) / gd
            r, c = int(d), int(a)
            if 0 <= r < ground.shape[0] - 1 and 0 <= c < ground.shape[1] - 1:
                fr, fc = d - r, a - c
                z00, z01, z10, z11 = ground[r, c], ground[r, c + 1], ground[r + 1, c], ground[r + 1, c + 1]
                z = (z00 * (1 - fc) + z01 * fc) * (1 - fr) + (z10 * (1 - fc) + z11 * fc) * fr
                sx = ((z01 - z00) * (1 - fr) + (z11 - z10) * fr) / gd
                sy = ((z10 - z00) * (1 - fc) + (z11 - z01) * fc) / gd
                N = math.sqrt(sx * sx + sy * sy + 1)
                deep = (x[i, 2] - z) / N + gap
                if deep > 0:
                    nx, ny, nz = sx / N, sy / N, -1 / N
                    x[i, 0] += deep * nx
                    x[i, 1] += deep * ny
                    x[i, 2] += deep * nz
                    mx, my, mz = x[i, 0] - old[i, 0], x[i, 1] - old[i, 1], x[i, 2] - old[i, 2]
                    q0 = mx * nx + my * ny + mz * nz
                    x[i, 0] -= grip * (mx - q0 * nx)
                    x[i, 1] -= grip * (my - q0 * ny)
                    x[i, 2] -= grip * (mz - q0 * nz)
        for i in range(n):
            for c in range(3):
                v[i, c] = (x[i, c] - old[i, c]) / dt
    return x


# ---------------------------------------------------------------- strips before they fall
def zigzag(v, tight, wave, turn=0.0):
    """Cloth gathered to the share `tight` of its width: (across, in depth) for places v across it, its length kept."""
    slope = np.sqrt(np.maximum(1 - tight ** 2, 0))
    t = (v / wave + turn) % 1.0
    return v * tight, slope * wave * (np.abs(t - 0.5) - 0.25)


def strip(path, wide, tight, wave, across, turn=0.0, cut=None):
    """A strip laid along a path (n, 3) in even steps: tight(share of the way) says how gathered it is there; across: direction of
    its width, one for each point of the path; cut: how wide the cloth is cut there, as a share of `wide`. Returns the points and
    where they lie on the flat cloth."""
    n = len(path)
    cut = np.ones(n) if cut is None else cut
    v = np.linspace(-wide / 2, wide / 2, int(round(wide / CELL)) + 1)
    way = unit(np.gradient(path, axis=0))
    across = unit(across - (across * way).sum(1, keepdims=True) * way)
    out = np.cross(way, across)
    P = np.empty((n, len(v), 3))
    for i in range(n):
        a, d = zigzag(v, tight[i], wave, turn)
        P[i] = path[i] + cut[i] * (a[:, None] * across[i] + d[:, None] * out[i])
    return P, np.stack(np.broadcast_arrays(np.arange(n)[:, None] * CELL, v * cut[:, None]), -1)


def even(points, step=CELL):
    """Points in even steps along a smooth curve."""
    from surface import spline
    d = spline(points, 2001)
    L = np.linalg.norm(np.diff(d, axis=0), axis=1).sum()
    return spline(points, int(round(L / step)) + 1)


def loop(s, long, wide, droop, turn, lean, tip, full=0.36):
    """A loop before it falls: from the front of the knot out, round and back behind it. s: side; long: how far out it goes; lean:
    degrees by which its upper edge leans to the front, so that one looks into it; tip: how wide the cloth is cut where it turns
    back, as a share of its width, for a round outline; full: up to where, as a share of its length, it keeps all its width. Inside
    the knot the gathers lie pressed together: they may not be higher or deeper than its opening at the side."""
    a = np.radians(droop)
    way, up = np.array([s * np.cos(a), -np.sin(a), 0]), np.array([s * np.sin(a), np.cos(a), 0])
    on = lambda t, z: KNOT + way * t + [0, 0, z]
    path = even([on(0.35, -0.24), on(1.35, -0.32), on(2.7, -1.0), on(4.2, -1.15), on(long - 0.55, -0.98), on(long - 0.12, -0.72), on(long, -0.38), on(long - 0.12, -0.05),
                 on(long - 0.55, 0.18), on(4.0, 0.28), on(2.6, 0.30), on(1.35, 0.24), on(0.35, 0.24)])
    t = np.minimum(np.arange(len(path)), np.arange(len(path))[::-1]) * CELL
    tight = 0.27 + 0.71 * np.clip((t - 1.0) / 2.5, 0, 1) ** 0.8
    b = np.radians(lean) * np.clip((t - 0.9) / 2.0, 0, 1)[:, None]
    up = up * np.cos(b) + np.array([0, 0, -1.0]) * np.sin(b)
    q = np.clip(t / t.max() - full, 0, None) / (1 - full)
    cut = np.sqrt(1 - (1 - tip ** 2) * gaussian_filter1d(q, 1.5, mode="nearest") ** 2)
    return strip(path, wide, tight, 1.15, up, turn, cut)


def tail(s, long, wide, lean, turn, ground):
    """One of the ends, hanging from under the knot."""
    a = np.radians(lean)
    way = np.array([s * np.sin(a), -np.cos(a), 0])
    p = KNOT + [s * 0.30, -0.55, 0.45] + way * np.linspace(0, long, int(round(long / CELL)) + 1)[:, None]
    z = np.array([ground(*q[:2]) for q in p]) - 0.45
    k = np.clip((np.arange(len(p)) * CELL - 0.6) / 1.6, 0, 1)
    p[:, 2] = p[:, 2] * (1 - k) + z * k
    p[:, 2] = gaussian_filter1d(p[:, 2], 3, mode="nearest")
    t = np.arange(len(p)) * CELL
    tight = 0.42 + 0.58 * np.clip((t - 0.8) / 3.2, 0, 1) ** 0.8
    return strip(p, wide, tight, 1.0, np.tile([1.0 * np.cos(a), s * np.sin(a), 0], (len(p), 1)), turn)


def fall(strips, held, ground, corner, step, puff, seconds=1.4, dt=1 / 3200, gap=0.15, weight=WEIGHT, stiff=STIFF, shear=2.5e4, grip=0.6, memory=0.9, hem=(1.4, 12.0), root=(2.2, 6.0), cling=(600.0, 1200.0)):
    """Lets the strips (points, and their places on the flat cloth) hang; held: for each, how many rows at its start and end stay
    in the knot. hem: a strip with a free end is sewn shut there, which makes it stiffer: on how many cm, how many times. root: the
    same next to the knot, where the gathers are pressed together: this is what holds the loops out. cling: soft cloth keeps to the
    blouse under it; without this (in cm/s2) the free ends turn their edges to the front."""
    X, E, R, K, B, Q, H, G, home, im, to, n = [], [], [], [], [], [], [], [], [], [], [], 0
    for k, (P, flat) in enumerate(strips):
        r, c = P.shape[:2]
        g = np.arange(r * c).reshape(r, c) + n
        for i, j, hard in ((g[:-1], g[1:], 4e5), (g[:, :-1], g[:, 1:], 4e5), (g[:-1, :-1], g[1:, 1:], shear), (g[1:, :-1], g[:-1, 1:], shear)):
            E.append(np.stack([i.ravel(), j.ravel()], 1))
            R.append(np.linalg.norm(flat.reshape(-1, 2)[i.ravel() - n] - flat.reshape(-1, 2)[j.ravel() - n], axis=1))
            K.append(np.full(i.size, hard))
        far = np.arange(r)[::-1] * CELL                              # from the strip's other end
        near = np.minimum(np.arange(r) * CELL, far if held[k][1] else 99)
        end = 1 + (0 if held[k][1] else hem[1] - 1) * np.clip(1.5 - far / hem[0], 0, 1) + (root[1] - 1) * np.clip(1.5 - near / root[0], 0, 1)
        for q, a, i, j, rows in ((P[:-2] - 2 * P[1:-1] + P[2:], g[:-2], g[1:-1], g[2:], end[1:-1]), (P[:, :-2] - 2 * P[:, 1:-1] + P[:, 2:], g[:, :-2], g[:, 1:-1], g[:, 2:], end)):
            B.append(np.stack([a.ravel(), i.ravel(), j.ravel()], 1))
            Q.append(memory * np.linalg.norm(q, axis=-1).ravel())
            H.append(np.repeat(rows, q.shape[1]) * stiff / CELL ** 2)
        m = np.full((r, c), 1 / (weight * CELL ** 2))
        m[:, [0, -1]] *= 1.6                                         # half a cell hangs on the points of an edge, but it is folded over
        m[:held[k][0]] = 0
        if held[k][1]:
            m[-held[k][1]:] = 0
        im.append(m.ravel())
        to.append(np.full(r * c, cling[0 if held[k][1] else 1]))
        i, j = np.meshgrid(np.arange(r), np.arange(c), indexing="ij")
        home.append(np.stack([np.full(r * c, k), i.ravel() * CELL, j.ravel() * CELL], 1))
        X.append(P.reshape(-1, 3))
        G.append((n, r, c))
        n += r * c
    E, R, K, B, Q, H = (np.concatenate(a) for a in (E, R, K, B, Q, H))
    rng = np.random.default_rng(4)
    o, q = rng.permutation(len(E)), rng.permutation(len(B))
    x = hang(np.concatenate(X).copy(), np.concatenate(im), E[o], R[o], K[o], B[q], H[q], Q[q], np.concatenate(home).astype(float), np.array(G), np.array(puff, float),
             ground, corner[0], corner[1], step, gap, THICK, KNOT, int(seconds / dt), dt, 5.0, grip, 981.0, np.concatenate(to))
    return [x[a:a + r * c].reshape(r, c, 3) for a, r, c in G]


# ---------------------------------------------------------------- what is drawn
def neckband(to_centre, to_skin, rows=15, n=57):
    """The band: rows from its lower edge outside over the fold, down again inside and in to the skin, columns from the left of the
    knot round the neck to its right. The folds run out of the knot and die away towards the back."""
    lo, hi = to_centre(BAND_LOW, n), to_centre(BAND_TOP, n)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff((lo + hi) / 2, axis=0), axis=1))]
    w = np.linspace(0, 1, rows)[:, None]
    halves = []
    for side in (1, -1):
        P = lo[None] * (1 - w[..., None]) + hi[None] * w[..., None]
        out = unit((P - [0, 0, -3.4]) * [1, 0, 1])
        h = 0.36 * np.sin(np.pi * w ** 0.85) ** 0.8 * (1 - 0.35 * np.exp(-s / 2.0))
        for k, (at, to, high, thin, far) in enumerate(((0.36, 0.30, 0.17, 0.10, 9.0), (0.66, 0.74, 0.15, 0.09, 6.0), (0.52, 0.50, 0.10, 0.07, 3.0))):
            c = at + (to - at) * np.clip(s / 9, 0, 1) + 0.05 * np.sin(s / 2.3 + 1.7 * k + side)
            fade = np.exp(-(s / far) ** 1.5) + (0.30 if k < 2 else 0)
            h = h - high * fade * np.exp(-((w - c) / thin) ** 2)     # a groove between two rolls of cloth
        halves.append((P + h[..., None] * out + [0, 0, 0.05 * side]) * [side, 1, 1])      # they cross under the knot
    P = np.concatenate([halves[0], halves[1][:, -2::-1]], 1)
    P[:, n - 1, 0] = 0
    P[:, n - 6:n + 5] = gaussian_filter1d(P[:, n - 11:n + 10], 2.5, axis=1, mode="nearest")[:, 5:-5]      # both halves are one cloth behind
    top = P[-1]
    inward = -unit((top - [0, 0, -3.4]) * [1, 0, 1])
    turn = [top + inward * 0.17 * (1 - np.cos(a)) + np.array([0, 0.17, 0]) * np.sin(a) for a in np.radians([40, 90, 140, 180])]
    down = [turn[-1] - [0, d, 0] + inward * 0.06 * d for d in (0.6, 1.4, 2.4)]
    return np.concatenate([P, np.array(turn), np.array(down), to_skin(down[-1], (0.5, 1.0))])


def knot(nr=53, nc=41):
    """The knot: one turn of the band over the gathers. Rows run with its cloth, from behind over the top and the front to behind
    again below; columns from the wearer's right to the left, both edges turned in round what comes out there."""
    a, u = np.radians(np.linspace(140, -140, nr))[:, None], np.linspace(-1.36, 1.36, nc)[None]
    psi = u * np.pi / 2
    e = lambda q, n: np.sign(q) * np.abs(q) ** (2 / n)
    round_ = np.where(np.abs(u) < 1, 0.66 + 0.34 * e(np.clip(np.cos(psi), 0, 1), 2.6), 0.66 + 0.55 * np.cos(psi))
    X = 1.04 * e(np.sin(psi), 2.4) * (1 - 0.07 * np.cos(a)) + 0.10 * np.sin(a)      # a little narrower in front, and it leans
    h = np.zeros((nr, nc))
    for at, lean, high, thin, mid, wide in ((-0.50, 0.26, 0.15, 0.13, 0.45, 1.05), (0.02, -0.30, 0.17, 0.14, -0.15, 1.2), (0.52, 0.20, 0.13, 0.12, 0.25, 0.9), (0.30, -0.10, 0.07, 0.09, -0.75, 0.6)):
        h -= high * np.exp(-((u - at - lean * np.sin(a)) / thin) ** 2) * np.exp(-((a - mid) / wide) ** 4)      # creases that run with the cloth
    h += 0.05 * np.exp(-((u + 0.24 - 0.05 * np.sin(a)) / 0.16) ** 2) + 0.05 * np.exp(-((u - 0.27) / 0.15) ** 2)
    r = round_ + h
    return np.stack([X, 1.12 * r * np.sin(a), -1.0 * r * np.cos(a)], -1) * KNOT_SIZE + KNOT


def depth_map(parts, x=(-10, 10), y=(119, 138), d=0.1):
    """Depth of everything under the bow, seen from the front: a grid (heights, places across) and its first place."""
    V, T, n = [], [], 0
    for P in parts:
        r, c = P.shape[:2]
        g = np.arange(r * c).reshape(r, c) + n
        q = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4)
        ok = np.isfinite(P).all(-1).ravel()[q - n].all(1)
        T += [q[ok][:, [0, 1, 2]], q[ok][:, [0, 2, 3]]]
        V.append(np.nan_to_num(P.reshape(-1, 3)))
        n += r * c
    X, Y = np.meshgrid(np.arange(x[0], x[1], d), np.arange(y[0], y[1], d))
    q = np.stack([X.ravel(), Y.ravel(), np.full(X.size, -30.0)], 1)
    z = -30.0 + cast(q, np.tile([0, 0, 1.0], (X.size, 1)), np.concatenate(V), np.concatenate(T), 60.0).reshape(X.shape)
    z = np.where(z > 20, 2.0, z)
    return gaussian_filter(np.minimum(z, gaussian_filter(z, 1.0)), 1.0), (x[0], y[0]), d


def tied(blouse, jacket, loops=((7.6, 5.0, 4, 0.0, 28, 0.2), (7.6, 5.0, 4, 0.0, 28, 0.2)), ends=((7.8, 3.4, 12, 0.1), (7.0, 3.4, 15, 0.35)), slant=(0.25, -0.25), puff=8.0, **cloth):
    """Loops and ends as they come to rest: {name: grid}, along the cloth and across it. The ends hang on the blouse and run in under
    the lapels, as they do when the jacket is put on last; the loops lie on top of everything. blouse, jacket: the grids of what lies
    below. The outer side of a loop is the one away from its hollow."""
    soft = lambda P: gaussian_filter(P, (0.6, 0.6, 0), mode="nearest")
    ground, corner, d = depth_map(blouse)
    at = lambda x, y: ground[int((y - corner[1]) / d), int((x - corner[0]) / d)]
    a, b = fall([tail(1, *ends[0], at), tail(-1, *ends[1], at)], [(3, 0), (3, 0)], ground, corner, d, [0, 0], **cloth)
    out = dict(bow_end_l=cut_off(soft(a), slant[0]), bow_end_r=cut_off(soft(b), slant[1]))
    ground = depth_map([*blouse, *jacket, *out.values()])[0]
    a, b = fall([loop(1, *loops[0]), loop(-1, *loops[1])], [(5, 5), (5, 5)], ground, corner, d, [puff, -puff], **cloth)
    return dict(out, bow_loop_l=soft(a), bow_loop_r=soft(b))


def cut_off(P, slope):
    """An end of the bow with a clean cut: seen from the front its lower edge is one straight line that falls by `slope` cm for each
    cm to the wearer's left. As little as possible is cut away."""
    r, c = P.shape[:2]
    high = P[..., 1] + slope * P[..., 0]
    line = np.sort(high[-1])[-2] + 0.05
    end = np.array([np.interp(-line, -np.minimum.accumulate(high[r // 2:, j]), np.arange(r // 2, r)) for j in range(c)])
    at = np.linspace(0, 1, r)[:, None] * gaussian_filter1d(end, 0.8, mode="nearest")
    i = np.minimum(at.astype(int), r - 2)
    f, j = (at - i)[..., None], np.arange(c)[None]
    return P[i, j] * (1 - f) + P[i + 1, j] * f
