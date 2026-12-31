"""Folds from slack: a net of cloth that is cut longer than the room it has, settled on its design surface.

The design is smooth. Where a worn garment has too much length, or is dragged askew, the net's springs are made longer
by that share, and the cloth has to lay itself into folds: ridges that part and meet again round hollows. How deep they
may get is set point by point, so the cut stays. Settle a coarse net first and refine it: the coarse one finds the big
folds, the fine one gives them their edges. Units: centimetres, grams, seconds.
"""
import math

import threads  # before numba
import numba as nb
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

from surface import grid_normals, unit

FAST = dict(cache=True, fastmath=True)


class Net:
    """Grids of points sewn together. grids: numbers of the points, (rows, columns) each; a point that two grids share, or
    that a grid shares with itself round a tube, has one number. beyond: for each grid the columns of points that go on
    from its first and its last column."""

    def __init__(self, grids, beyond):
        self.grids, self.n = grids, max(g.max() for g in grids) + 1
        E, B, own, self.near = [], [], [], np.zeros((self.n, 4), np.int64)
        for s, (g, (a, b)) in enumerate(zip(grids, beyond)):
            x = np.c_[a, g, b]
            for i, j in ((g[:, :-1], g[:, 1:]), (g[:-1], g[1:]), (g[:-1, :-1], g[1:, 1:]), (g[:-1, 1:], g[1:, :-1])):
                E.append(np.c_[i.ravel(), j.ravel()])
                own.append(np.full(i.size, len(own)))
            for t in ((x[:, :-2], g, x[:, 2:]), (g[:-2], g[1:-1], g[2:]), (x[:-2, :-2], g[1:-1], x[2:, 2:]), (x[:-2, 2:], g[1:-1], x[2:, :-2])):
                B.append(np.stack(t, -1).reshape(-1, 3))
            r = np.arange(len(g))
            self.near[g.ravel()] = np.stack([g[np.maximum(r - 1, 0)], g[np.minimum(r + 1, r[-1])], x[:, :-2], x[:, 2:]], -1).reshape(-1, 4)
        E, own = np.concatenate(E), np.concatenate(own)
        i = np.sort(np.unique(np.sort(E, 1), axis=0, return_index=True)[1])      # a seam's springs count once
        self.E, self.slant, self.of = E[i].astype(np.int64), own[i] % 4 > 1, own[i] // 4
        kind = np.repeat(np.arange(len(B)) % 4 > 1, [len(b) for b in B])
        B = np.concatenate(B)
        ok = (B[:, 0] != B[:, 1]) & (B[:, 1] != B[:, 2]) & (B[:, 0] != B[:, 2])
        B, kind = B[ok], kind[ok]
        i = np.sort(np.unique(np.c_[B.min(1), B[:, 1], B.max(1)], axis=0, return_index=True)[1])
        self.B, self.askew = B[i].astype(np.int64), kind[i]

    def gather(self, parts):
        """One list from a value for every point of every grid; points of a seam get the mean."""
        parts = [np.asarray(a, float) for a in parts]
        out, m = np.zeros((self.n,) + parts[0].shape[2:]), np.zeros(self.n)
        for g, a in zip(self.grids, parts):
            np.add.at(out, g.ravel(), a.reshape((-1,) + a.shape[2:]))
            np.add.at(m, g.ravel(), 1)
        return out / m.reshape((-1,) + (1,) * (out.ndim - 1))

    def spread(self, x):
        return [x[g] for g in self.grids]


def noise(shape, size, rng, cells=(95, 57), round_=False):
    """Smooth random field with spread one, the same at every fineness of a grid; size: in cells of the coarse field."""
    z = gaussian_filter(rng.standard_normal(cells), size, mode=("nearest", "wrap" if round_ else "nearest"))
    if round_:
        z = np.c_[z, z[:, :1]]
    at = np.meshgrid(*(np.linspace(0, n - 1, m) for n, m in zip(z.shape, shape)), indexing="ij")
    return map_coordinates(z / z.std(), at, order=3, mode="nearest")


def longer(P, Q, tube=False):
    """How much longer cloth of the form Q is than on P, as a strain (rows, columns, 3): round, down, askew. tube: the
    columns run round."""
    shut = (lambda a: np.concatenate([a[:, -1:], a, a[:, :1]], 1)) if tube else lambda a: a
    part = lambda a, i: np.gradient(shut(a), axis=i)[:, 1:-1] if tube else np.gradient(a, axis=i)
    au, av, pu, pv = (part(a, i) for a in (Q, P) for i in (1, 0))
    dot = lambda a, b: (a * b).sum(-1)
    # P's grid in its own right-angled frame, then Q's lengths in that
    L = np.sqrt(np.maximum(dot(pu, pu), 1e-12))
    h = dot(pv, pu) / L
    w = np.sqrt(np.maximum(dot(pv, pv) - h * h, 1e-6))
    u, v = au / L[..., None], (av - (h / L)[..., None] * au) / w[..., None]
    return np.stack([(dot(u, u) - 1) / 2, (dot(v, v) - 1) / 2, dot(u, v) / 2], -1)


@nb.njit(**FAST)
def _normals(x, near, out):
    for i in range(len(x)):
        a, b, c, d = near[i]
        ux, uy, uz = x[b, 0] - x[a, 0], x[b, 1] - x[a, 1], x[b, 2] - x[a, 2]
        vx, vy, vz = x[d, 0] - x[c, 0], x[d, 1] - x[c, 1], x[d, 2] - x[c, 2]
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        L = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-12
        out[i, 0], out[i, 1], out[i, 2] = nx / L, ny / L, nz / L


@nb.njit(**FAST)
def _run(x, im, e, rest, ke, b, bw, kb, arch, flat, near, out, goal, gn, lo, hi, kt, aim, firm, steps, dt, drag, g, give, calm):
    """XPBD with many short steps. arch: bend that the design itself has, along the normal; flat: and within the cloth."""
    n = len(x)
    v, old, nor = np.zeros_like(x), np.empty_like(x), np.empty_like(x)
    i2 = 1.0 / (dt * dt)
    for s in range(steps):
        _normals(x, near, nor)
        d = max(0.0, 1.0 - drag * dt)
        for i in range(n):
            for c in range(3):
                old[i, c] = x[i, c]
                v[i, c] *= d
            if im[i] > 0:
                v[i, 1] -= g * dt
            speed = math.sqrt(v[i, 0] ** 2 + v[i, 1] ** 2 + v[i, 2] ** 2)
            f = dt if speed < calm else dt * calm / speed
            for c in range(3):
                x[i, c] += v[i, c] * f
        m = len(e)
        for r in range(m):                                           # forwards and backwards in turn
            q = r if s % 2 == 0 else m - 1 - r
            i, j = e[q, 0], e[q, 1]
            w = im[i] + im[j]
            if w == 0:
                continue
            dx, dy, dz = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1], x[i, 2] - x[j, 2]
            L = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
            la = -(L - rest[q]) / (w + i2 / ke[q]) / L
            x[i, 0] += im[i] * la * dx
            x[i, 1] += im[i] * la * dy
            x[i, 2] += im[i] * la * dz
            x[j, 0] -= im[j] * la * dx
            x[j, 1] -= im[j] * la * dy
            x[j, 2] -= im[j] * la * dz
        m = len(b)
        for r in range(m):
            q = r if s % 2 == 0 else m - 1 - r
            i, j, k = b[q, 0], b[q, 1], b[q, 2]
            wa, wc = bw[q, 0], bw[q, 1]
            wb = -wa - wc
            S = im[i] * wa * wa + im[j] * wb * wb + im[k] * wc * wc
            if S == 0:
                continue
            a = arch[q] * out[j]
            c0 = wa * x[i, 0] + wb * x[j, 0] + wc * x[k, 0] - a * nor[j, 0] - flat[q, 0]
            c1 = wa * x[i, 1] + wb * x[j, 1] + wc * x[k, 1] - a * nor[j, 1] - flat[q, 1]
            c2 = wa * x[i, 2] + wb * x[j, 2] + wc * x[k, 2] - a * nor[j, 2] - flat[q, 2]
            soft = i2 / kb[q]
            if give > 0:
                soft *= 1.0 + (c0 * c0 + c1 * c1 + c2 * c2) / (give * give)
            la = -1.0 / (S + soft)
            c0, c1, c2 = c0 * la, c1 * la, c2 * la
            x[i, 0] += im[i] * wa * c0
            x[i, 1] += im[i] * wa * c1
            x[i, 2] += im[i] * wa * c2
            x[j, 0] += im[j] * wb * c0
            x[j, 1] += im[j] * wb * c1
            x[j, 2] += im[j] * wb * c2
            x[k, 0] += im[k] * wc * c0
            x[k, 1] += im[k] * wc * c1
            x[k, 2] += im[k] * wc * c2
        for i in range(n):
            if im[i] == 0:
                for c in range(3):
                    x[i, c] = goal[i, c]
            else:
                dx, dy, dz = x[i, 0] - goal[i, 0], x[i, 1] - goal[i, 1], x[i, 2] - goal[i, 2]
                nx, ny, nz = gn[i, 0], gn[i, 1], gn[i, 2]
                h = dx * nx + dy * ny + dz * nz
                a = 1 - im[i] / (im[i] + i2 / kt[i])
                up = h
                if firm > 0:
                    up = aim[i] + (h - aim[i]) * (1 - im[i] / (im[i] + i2 / firm))
                k2 = min(max(up, lo[i]), hi[i]) - h * a
                x[i, 0] = goal[i, 0] + dx * a + k2 * nx
                x[i, 1] = goal[i, 1] + dy * a + k2 * ny
                x[i, 2] = goal[i, 2] + dz * a + k2 * nz
            for c in range(3):
                v[i, c] = (x[i, c] - old[i, c]) / dt
    return x


def lay(net, P, n, slack, lo, hi, start, held=None, stiff=None, pull=400.0, aim=None, firm=0.0, bend=40.0, give=0.0, steps=1800, dt=1 / 1000, drag=5.0, g=981.0):
    """Let the net settle; returns how far each point of each grid has moved. All of these are lists, one entry a grid:
    P, n: the design's points and normals (rows, columns, 3); slack: added length as a strain (rows, columns, 3): round
    (along the rows), down (along the columns), askew; lo, hi: how far a point may leave the design along the normal;
    start: heights to begin with (rows, columns) or displacements (rows, columns, 3); held: True where it stays put;
    stiff: how much stiffer than the rest it bends; aim: heights (rows, columns) it is drawn to. pull: towards its place on
    the design, along the surface, for each cm2; firm: the same towards `aim`, along the normal.
    bend: stiffness; give: bend per cm (1/cm times cell) from which a crease gives way and gets an edge, 0 = never."""
    goal, gn = net.gather(P), unit(net.gather(n))
    nor = np.empty_like(goal)
    _normals(goal, net.near, nor)
    out = np.sign((nor * gn).sum(1))
    # springs: the design's lengths and what the slack adds in their direction
    d = goal[net.E[:, 1]] - goal[net.E[:, 0]]
    L = np.linalg.norm(d, axis=1)
    rest = L.copy()
    for s, (g_, p, e) in enumerate(zip(net.grids, P, slack)):
        u = unit(np.gradient(p, axis=1))
        v = np.gradient(p, axis=0)
        v = unit(v - (v * u).sum(-1, keepdims=True) * u)
        at = np.full(net.n, -1)
        at[g_.ravel()] = np.arange(g_.size)
        m = net.of == s
        w = d[m] / L[m][:, None]
        for i in (0, 1):
            k = at[net.E[m][:, i]]
            cu, cv = (w * u.reshape(-1, 3)[k]).sum(1), (w * v.reshape(-1, 3)[k]).sum(1)
            a, b, c = e.reshape(-1, 3)[k].T
            rest[m] += L[m] / 2 * (a * cu ** 2 + b * cv ** 2 + 2 * c * cu * cv)
    cell = np.median(L[~net.slant])
    ke = np.where(net.slant, 3e4, 6e4) * np.median(L) / L
    B = net.B
    d1, d2 = goal[B[:, 0]] - goal[B[:, 1]], goal[B[:, 2]] - goal[B[:, 1]]
    h1, h2 = np.linalg.norm(d1, axis=1), np.linalg.norm(d2, axis=1)
    turn = d1 / h1[:, None] + d2 / h2[:, None]
    arch = (turn * gn[B[:, 1]]).sum(1)
    flat = turn - arch[:, None] * gn[B[:, 1]]
    kb = np.where(net.askew, 0.5, 1.0) * bend
    if stiff is not None:
        kb = kb * net.gather(stiff)[B[:, 1]]
    mass = np.zeros(net.n)
    for g_, p in zip(net.grids, P):
        a = np.linalg.norm(np.cross(p[1:, 1:] - p[:-1, :-1], p[1:, :-1] - p[:-1, 1:]), axis=-1) / 2 * 0.030 / 4
        for q in (g_[:-1, :-1], g_[1:, :-1], g_[:-1, 1:], g_[1:, 1:]):
            np.add.at(mass, q.ravel(), a.ravel())
    im = 1 / np.maximum(mass, 1e-5)
    if held is not None:
        im[net.gather(held) > 0] = 0
    lo, hi = np.minimum(net.gather(lo), -0.02), np.maximum(net.gather(hi), 0.02)
    x = net.gather(start)
    x = goal + (x if x.ndim == 2 else gn * np.clip(x, 0.9 * lo, 0.9 * hi)[:, None])
    x = _run(x, im, net.E, rest, ke, B, np.stack([1 / h1, 1 / h2], 1), kb, arch, flat, net.near, out, goal, gn, lo, hi,
             np.full(net.n, pull * cell ** 2), np.zeros(net.n) if aim is None else net.gather(aim), firm * cell ** 2, steps, dt, drag, g, give, 60.0)
    assert np.isfinite(x).all()
    h = ((x - goal) * gn).sum(1)
    _normals(x, net.near, nor)
    over = ((nor * gn).sum(1) * out < -0.2).sum()
    if over:
        print("  warning: the cloth lies folded over at %d points (another seed or less slack)" % over)
    print("  net of %d points: folds %.2f to %.2f cm, spread %.2f" % (net.n, h.min(), h.max(), h.std()))
    return net.spread(x - goal)
