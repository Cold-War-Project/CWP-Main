"""Felt that settles on a head: springs, and a stiffness that acts only across its surface (XPBD, many short steps).

As ../cloth.py, but smaller: the points lie on rings, where cloth that bends freely in its own plane would be wrong, and the
weight can pull to one side, as the hand does that shapes a beret. Units: centimetres, grams, seconds."""
import math

import numba as nb
import numpy as np

from cloth import FAST, _field, _normals, _pairs


@nb.njit(**FAST)
def _settle(x, im, tri, e, rest, ke, soft, b, bw, kb, give, bent, goal, kt, home, phi, org, cell, gap, pull, thick, apart, steps, dt, drag, grip, calm, every, pairs):
    n = len(x)
    v, old, nor = np.zeros_like(x), np.empty_like(x), np.empty_like(x)
    i2, inv, m = 1.0 / (dt * dt), 1.0 / cell, 0
    keep = max(0.0, 1.0 - drag * dt)
    for s in range(steps):
        if s % every == 0:
            m = _pairs(x, home, thick * 1.6 + 0.12, apart, pairs)
            _normals(x, tri, nor)
        for i in range(n):
            for c in range(3):
                old[i, c] = x[i, c]
                v[i, c] = v[i, c] * keep + (pull[i, c] * dt if im[i] > 0 else 0.0)
            speed = math.sqrt(v[i, 0] ** 2 + v[i, 1] ** 2 + v[i, 2] ** 2)
            h = dt if speed < calm else dt * calm / speed
            for c in range(3):
                x[i, c] += v[i, c] * h
        for r in range(len(e)):
            q = r if s % 2 == 0 else len(e) - 1 - r
            i, j = e[q, 0], e[q, 1]
            w = im[i] + im[j]
            if w == 0:
                continue
            dx, dy, dz = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1], x[i, 2] - x[j, 2]
            L = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
            k = ke[q] if L > rest[q] else ke[q] * soft[q]
            la = -(L - rest[q]) / (w + i2 / k) / L
            x[i, 0] += im[i] * la * dx
            x[i, 1] += im[i] * la * dy
            x[i, 2] += im[i] * la * dz
            x[j, 0] -= im[j] * la * dx
            x[j, 1] -= im[j] * la * dy
            x[j, 2] -= im[j] * la * dz
        for r in range(len(b)):
            q = r if s % 2 == 0 else len(b) - 1 - r
            i, j, k = b[q, 0], b[q, 1], b[q, 2]
            wa, wc = bw[q, 0], bw[q, 1]
            wb = -wa - wc
            S = im[i] * wa * wa + im[j] * wb * wb + im[k] * wc * wc
            if S == 0:
                continue
            nx, ny, nz = nor[j, 0], nor[j, 1], nor[j, 2]
            C = (wa * x[i, 0] + wb * x[j, 0] + wc * x[k, 0]) * nx + (wa * x[i, 1] + wb * x[j, 1] + wc * x[k, 1]) * ny + (wa * x[i, 2] + wb * x[j, 2] + wc * x[k, 2]) * nz - bent[q]
            la = -C / (S + i2 / kb[q] * (1.0 + C * C / (give[q] * give[q])))  # a sharp fold gives way: felt keeps the crease it is pressed into
            for t, w in ((i, wa), (j, wb), (k, wc)):
                x[t, 0] += im[t] * w * la * nx
                x[t, 1] += im[t] * w * la * ny
                x[t, 2] += im[t] * w * la * nz
        for q in range(m):                                           # felt on felt
            i, j = pairs[q, 0], pairs[q, 1]
            w = im[i] + im[j]
            dx, dy, dz = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1], x[i, 2] - x[j, 2]
            L = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
            if L < thick and w > 0:
                la = (thick - L) / w / L
                x[i, 0] += im[i] * la * dx
                x[i, 1] += im[i] * la * dy
                x[i, 2] += im[i] * la * dz
                x[j, 0] -= im[j] * la * dx
                x[j, 1] -= im[j] * la * dy
                x[j, 2] -= im[j] * la * dz
        for i in range(n):
            if im[i] == 0:
                x[i, 0], x[i, 1], x[i, 2] = goal[i, 0], goal[i, 1], goal[i, 2]
                continue
            if kt[i] > 0:
                a = im[i] / (im[i] + i2 / kt[i])
                for c in range(3):
                    x[i, c] += a * (goal[i, c] - x[i, c])
            h, nx, ny, nz = _field(phi, org, inv, x[i, 0], x[i, 1], x[i, 2])
            h -= gap[i]
            if h < 0:
                L = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
                nx, ny, nz = nx / L, ny / L, nz / L
                x[i, 0] -= h * nx
                x[i, 1] -= h * ny
                x[i, 2] -= h * nz
                mx, my, mz = x[i, 0] - old[i, 0], x[i, 1] - old[i, 1], x[i, 2] - old[i, 2]
                q0 = mx * nx + my * ny + mz * nz
                x[i, 0] -= grip * (mx - q0 * nx)                     # it loses part of its slide where it rests on the hair
                x[i, 1] -= grip * (my - q0 * ny)
                x[i, 2] -= grip * (mz - q0 * nz)
        for i in range(n):
            for c in range(3):
                v[i, c] = (x[i, c] - old[i, c]) / dt
    return x, v


def settle(x, mass, tri, e, rest, ke, b, h, kb, body, gap, pull, *, held=None, goal=None, kt=None, home=None, soft=0.5, give=0.5, bent=0.0, thick=0.35, apart=1.6,
           steps=3000, dt=1 / 1500, drag=5.0, grip=0.15, calm=80.0, every=10):
    """x: points; e, rest, ke: springs, lengths, strength; soft: the share of it left against being pushed together; b: runs of three points, h: their two distances laid flat, kb: stiffness, give: at which bend it
    begins to crease, bent: the bend it has at rest; body: from body_field; gap: how far off it each point stays; pull: the acceleration, one for all or for each point; held: points that lie on their goal; home: places laid flat."""
    A = lambda a: np.ascontiguousarray(a, float)
    n = len(x)
    im = 1 / np.maximum(mass, 1e-5)
    im = np.where(held, 0, im) if held is not None else im
    phi, org, cell = body
    x, v = _settle(A(x).copy(), A(im), np.asarray(tri, np.int64), np.asarray(e, np.int64), A(rest), A(ke), A(np.broadcast_to(soft, len(e))), np.asarray(b, np.int64), A(1 / np.asarray(h)), A(kb), A(np.broadcast_to(give, len(b))), A(np.broadcast_to(bent, len(b))),
                   A(x if goal is None else goal), A(np.zeros(n) if kt is None else kt), A(x if home is None else home), A(phi), A(org), cell, A(np.broadcast_to(gap, n)),
                   A(np.broadcast_to(pull, (n, 3))), thick, apart, steps, dt, drag, grip, calm, every, np.zeros((8 * n, 2), np.int64))
    assert np.isfinite(x).all()
    s = np.sqrt((v ** 2).sum(1))
    print("  felt of %d points: %d steps, still moving %.1f cm/s (worst %.0f)" % (n, steps, s.mean(), s.max()))
    return x


def bends(x, tri, b, h):
    """How far the felt is bent at each run of three points."""
    n = np.empty_like(x)
    _normals(np.ascontiguousarray(x), np.asarray(tri, np.int64), n)
    c = (x[b[:, 0]] - x[b[:, 1]]) / h[:, :1] + (x[b[:, 2]] - x[b[:, 1]]) / h[:, 1:]
    return (c * n[b[:, 1]]).sum(1)
