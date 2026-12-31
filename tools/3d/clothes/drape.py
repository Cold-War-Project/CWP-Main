"""Cloth: a small mass-and-spring simulation (XPBD, many short steps) that lays the design surface into folds.

Units are centimetres, grams, seconds. The design is the cloth's rest shape, with extra length where a worn
suit has it; every point may move only a set distance off the design, so the cut stays and the folds are free.
"""
import math

import threads  # before numba
import numba as nb
import numpy as np

FAST = dict(cache=True, fastmath=True)


@nb.njit(**FAST)
def run(x, im, e, rest, ke, b, kb, bw, goal, gn, lo, hi, kt, caps, capv, rows, side, sy0, sz0, sd, steps, dt, drag, grip, g, give):
    """x: points; im: inverse mass; e, rest, ke: springs; b, bw, kb: bending triples and weights;
    goal, gn: keyframes (k, n, 3) of the design and its normals; lo, hi: allowed distance off it; kt: pull along it;
    caps: keyframes (k, c, 8) of rounded cones a, b, ra, rb; capv: which cones a point meets (first, last);
    side: +1 / -1 for sleeve points that must stay outside the body table rows[y, z], else 0;
    give: angle (radians) from which a bending triple gives way, so that folds get an edge; 0 = never."""
    n = len(x)
    v = np.zeros_like(x)
    old = np.empty_like(x)
    K = goal.shape[0]
    i2 = 1.0 / (dt * dt)
    for s in range(steps):
        f = min(s / (0.55 * steps), 1.0) * (K - 1)
        k0 = min(int(f), K - 2) if K > 1 else 0
        f = f - k0 if K > 1 else 0.0
        k1 = min(k0 + 1, K - 1)
        d = max(0.0, 1.0 - drag * dt)
        for i in range(n):
            for c in range(3):
                old[i, c] = x[i, c]
                v[i, c] *= d
            if im[i] > 0:
                v[i, 1] -= g * dt
            for c in range(3):
                x[i, c] += v[i, c] * dt
        # springs, forwards and backwards in turn
        m = len(e)
        for r in range(m):
            q = r if s % 2 == 0 else m - 1 - r
            i, j = e[q, 0], e[q, 1]
            dx, dy, dz = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1], x[i, 2] - x[j, 2]
            L = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
            w = im[i] + im[j]
            if w == 0:
                continue
            la = -(L - rest[q]) / (w + i2 / ke[q]) / L
            x[i, 0] += im[i] * la * dx
            x[i, 1] += im[i] * la * dy
            x[i, 2] += im[i] * la * dz
            x[j, 0] -= im[j] * la * dx
            x[j, 1] -= im[j] * la * dy
            x[j, 2] -= im[j] * la * dz
        for q in range(len(b)):
            i, j, k = b[q, 0], b[q, 1], b[q, 2]
            wa, wc = bw[q, 0], bw[q, 1]
            wb = -wa - wc
            S = im[i] * wa * wa + im[j] * wb * wb + im[k] * wc * wc
            if S == 0:
                continue
            soft = i2 / kb[q]
            if give[q] > 0:
                a2 = 0.0
                for c in range(3):
                    a2 += (wa * x[i, c] + wb * x[j, c] + wc * x[k, c]) ** 2
                soft *= 1.0 + a2 / (give[q] * give[q])
            q_ = 1.0 / (S + soft)
            for c in range(3):
                la = -(wa * x[i, c] + wb * x[j, c] + wc * x[k, c]) * q_
                x[i, c] += im[i] * wa * la
                x[j, c] += im[j] * wb * la
                x[k, c] += im[k] * wc * la
        for i in range(n):
            if im[i] == 0:
                for c in range(3):
                    x[i, c] = goal[k0, i, c] * (1 - f) + goal[k1, i, c] * f
                continue
            gx, gy, gz = (goal[k0, i, 0] * (1 - f) + goal[k1, i, 0] * f, goal[k0, i, 1] * (1 - f) + goal[k1, i, 1] * f, goal[k0, i, 2] * (1 - f) + goal[k1, i, 2] * f)
            nx, ny, nz = (gn[k0, i, 0] * (1 - f) + gn[k1, i, 0] * f, gn[k0, i, 1] * (1 - f) + gn[k1, i, 1] * f, gn[k0, i, 2] * (1 - f) + gn[k1, i, 2] * f)
            dx, dy, dz = x[i, 0] - gx, x[i, 1] - gy, x[i, 2] - gz
            h = dx * nx + dy * ny + dz * nz
            tx, ty, tz = dx - h * nx, dy - h * ny, dz - h * nz
            a = im[i] / (im[i] + i2 / kt[i]) if kt[i] > 0 else 0.0
            h2 = min(max(h, lo[i]), hi[i])
            x[i, 0] = gx + tx * (1 - a) + h2 * nx
            x[i, 1] = gy + ty * (1 - a) + h2 * ny
            x[i, 2] = gz + tz * (1 - a) + h2 * nz
            # the arm inside the sleeve
            if capv[i, 1] > capv[i, 0]:
                best, bx, by, bz = 1e9, 0.0, 0.0, 0.0
                for c in range(capv[i, 0], capv[i, 1]):
                    ax, ay, az = (caps[k0, c, 0] * (1 - f) + caps[k1, c, 0] * f, caps[k0, c, 1] * (1 - f) + caps[k1, c, 1] * f, caps[k0, c, 2] * (1 - f) + caps[k1, c, 2] * f)
                    ex, ey, ez = (caps[k0, c, 3] * (1 - f) + caps[k1, c, 3] * f - ax, caps[k0, c, 4] * (1 - f) + caps[k1, c, 4] * f - ay, caps[k0, c, 5] * (1 - f) + caps[k1, c, 5] * f - az)
                    px, py, pz = x[i, 0] - ax, x[i, 1] - ay, x[i, 2] - az
                    t = min(max((px * ex + py * ey + pz * ez) / (ex * ex + ey * ey + ez * ez), 0.0), 1.0)
                    px, py, pz = px - t * ex, py - t * ey, pz - t * ez
                    D = math.sqrt(px * px + py * py + pz * pz) + 1e-9
                    r = caps[k0, c, 6] * (1 - t) + caps[k0, c, 7] * t
                    if D - r < best:
                        best, bx, by, bz = D - r, px / D, py / D, pz / D
                if best < 0:
                    x[i, 0] -= best * bx
                    x[i, 1] -= best * by
                    x[i, 2] -= best * bz
                    # grip: lose part of the slide along the arm
                    mx, my, mz = x[i, 0] - old[i, 0], x[i, 1] - old[i, 1], x[i, 2] - old[i, 2]
                    q0 = mx * bx + my * by + mz * bz
                    x[i, 0] -= grip * (mx - q0 * bx)
                    x[i, 1] -= grip * (my - q0 * by)
                    x[i, 2] -= grip * (mz - q0 * bz)
            if side[i] != 0:
                u, w = (x[i, 1] - sy0) / sd, (x[i, 2] - sz0) / sd
                a0, b0 = int(math.floor(u)), int(math.floor(w))
                if 0 <= a0 < rows.shape[0] - 1 and 0 <= b0 < rows.shape[1] - 1:
                    fu, fw = u - a0, w - b0
                    lim = (rows[a0, b0] * (1 - fu) * (1 - fw) + rows[a0 + 1, b0] * fu * (1 - fw) + rows[a0, b0 + 1] * (1 - fu) * fw + rows[a0 + 1, b0 + 1] * fu * fw)
                    if side[i] * x[i, 0] < lim:
                        x[i, 0] = side[i] * lim
        for i in range(n):
            for c in range(3):
                v[i, c] = (x[i, c] - old[i, c]) / dt
    return x
