"""Cloth that lies on a body and on itself: mass and springs (XPBD, many short steps).

The suit's solvers hold the cloth near its design, which keeps worsted calm. Cotton that is gathered by a cord and pushed
together on the arms needs more freedom: here the cloth only has its lengths, its weight and a small stiffness, the body is
a distance field, the lower arms are cones that bend, and layers of cloth keep clear of each other.
Units: centimetres, grams, seconds.
"""
import math

import numba as nb
import numpy as np

FAST = dict(cache=True, fastmath=True)


# ---------------------------------------------------------------- the body
def body_field(P, N, lo, hi, cell=0.5, far=3.0, smooth=0.6):
    """Signed distance to a surface given by many points with normals, on a grid: (values, origin, cell). Beyond `far` it stays at that."""
    from scipy.spatial import cKDTree
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    shape = np.ceil((hi - lo) / cell).astype(int) + 1
    at = np.stack(np.meshgrid(*(lo[i] + cell * np.arange(shape[i]) for i in range(3)), indexing="ij"), -1).reshape(-1, 3)
    d, i = cKDTree(P).query(at, distance_upper_bound=far, workers=4)
    near = np.isfinite(d)
    phi = np.full(len(at), far)
    e = at[near] - P[i[near]]
    side = np.sign((e * N[i[near]]).sum(1))
    phi[near] = np.where(side < 0, -1, 1) * d[near]
    # what is further than `far` inside the body: fill from the sign of the nearest known cell
    phi = phi.reshape(shape)
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    k = near.reshape(shape)
    j = distance_transform_edt(~k, return_indices=True)[1]
    phi = np.where(k, phi, np.where(phi[tuple(j)] < 0, -far, far))
    return gaussian_filter(phi, smooth / cell).astype(np.float64), lo, cell


def sampled(V, T, step=0.3, seed=1):
    """Points spread evenly over a mesh, with its normals."""
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    n = np.cross(b - a, c - a)
    area = np.linalg.norm(n, axis=1) / 2
    n = n / np.maximum(2 * area[:, None], 1e-12)
    rng = np.random.default_rng(seed)
    many = np.maximum(np.ceil(area / step ** 2), 1).astype(int)
    t = np.repeat(np.arange(len(T)), many)
    u, v = rng.random(len(t)), rng.random(len(t))
    over = u + v > 1
    u[over], v[over] = 1 - u[over], 1 - v[over]
    # normals smooth over the mesh, so that the field has no steps
    m = np.zeros_like(V)
    for i in range(3):
        np.add.at(m, T[:, i], n * area[:, None])
    m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-12)
    w = np.stack([1 - u - v, u, v], 1)[..., None]
    p, q = (V[T[t]] * w).sum(1), (m[T[t]] * w).sum(1)
    return p, q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-12)


@nb.njit(**FAST)
def _field(phi, o, inv, x, y, z):
    """Distance and its slope at a point (trilinear)."""
    u, v, w = (x - o[0]) * inv, (y - o[1]) * inv, (z - o[2]) * inv
    i, j, k = int(math.floor(u)), int(math.floor(v)), int(math.floor(w))
    if i < 0 or j < 0 or k < 0 or i >= phi.shape[0] - 1 or j >= phi.shape[1] - 1 or k >= phi.shape[2] - 1:
        return 9.0, 0.0, 0.0, 0.0
    a, b, c = u - i, v - j, w - k
    p000, p001, p010, p011 = phi[i, j, k], phi[i, j, k + 1], phi[i, j + 1, k], phi[i, j + 1, k + 1]
    p100, p101, p110, p111 = phi[i + 1, j, k], phi[i + 1, j, k + 1], phi[i + 1, j + 1, k], phi[i + 1, j + 1, k + 1]
    q00, q01, q10, q11 = p000 * (1 - c) + p001 * c, p010 * (1 - c) + p011 * c, p100 * (1 - c) + p101 * c, p110 * (1 - c) + p111 * c
    d = (q00 * (1 - b) + q01 * b) * (1 - a) + (q10 * (1 - b) + q11 * b) * a
    gx = ((q10 - q00) * (1 - b) + (q11 - q01) * b) * inv
    gy = ((q01 - q00) * (1 - a) + (q11 - q10) * a) * inv
    gz = (((p001 - p000) * (1 - b) + (p011 - p010) * b) * (1 - a) + ((p101 - p100) * (1 - b) + (p111 - p110) * b) * a) * inv
    return d, gx, gy, gz


# ---------------------------------------------------------------- cloth on cloth
@nb.njit(**FAST)
def _pairs(x, home, reach, apart, out):
    """Points closer than `reach` that are not neighbours on the cut (further than `apart` from each other there)."""
    n, size, inv = len(x), 1 << 18, 1.0 / reach
    head, link = np.full(size, -1, np.int64), np.empty(n, np.int64)
    m = 0
    for i in range(n):
        a, b, c = int(math.floor(x[i, 0] * inv)), int(math.floor(x[i, 1] * inv)), int(math.floor(x[i, 2] * inv))
        for p in range(a - 1, a + 2):
            for q in range(b - 1, b + 2):
                for r in range(c - 1, c + 2):
                    j = head[((p * 73856093) ^ (q * 19349663) ^ (r * 83492791)) & (size - 1)]
                    while j >= 0:
                        d = (x[i, 0] - x[j, 0]) ** 2 + (x[i, 1] - x[j, 1]) ** 2 + (x[i, 2] - x[j, 2]) ** 2
                        if d < reach * reach:
                            e = (home[i, 0] - home[j, 0]) ** 2 + (home[i, 1] - home[j, 1]) ** 2 + (home[i, 2] - home[j, 2]) ** 2
                            if e > apart * apart and m < len(out):
                                out[m, 0], out[m, 1] = j, i
                                m += 1
                        j = link[j]
        h = ((a * 73856093) ^ (b * 19349663) ^ (c * 83492791)) & (size - 1)
        link[i], head[h] = head[h], i
    return m


@nb.njit(**FAST)
def _normals(x, tri, out):
    out[:] = 0
    for t in range(len(tri)):
        a, b, c = tri[t]
        ux, uy, uz = x[b, 0] - x[a, 0], x[b, 1] - x[a, 1], x[b, 2] - x[a, 2]
        vx, vy, vz = x[c, 0] - x[a, 0], x[c, 1] - x[a, 1], x[c, 2] - x[a, 2]
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        for i in (a, b, c):
            out[i, 0] += nx
            out[i, 1] += ny
            out[i, 2] += nz
    for i in range(len(out)):
        L = math.sqrt(out[i, 0] ** 2 + out[i, 1] ** 2 + out[i, 2] ** 2) + 1e-12
        out[i, 0] /= L
        out[i, 1] /= L
        out[i, 2] /= L


# ---------------------------------------------------------------- the solver
@nb.njit(**FAST)
def _run(x, im, tri, e, rest0, rest1, ke, soft, b, bw, kb, give, goal, kt, kn, gn, part, home, phi, org, cell, gap, caps, capv, capgap,
         thick, apart, steps, moving, ramp, dt, drag, g, grip, calm, every, pairs):
    n = len(x)
    v, old, nor = np.zeros_like(x), np.empty_like(x), np.empty_like(x)
    i2, inv, K, m = 1.0 / (dt * dt), 1.0 / cell, goal.shape[0], 0
    most = 0
    for s in range(steps):
        f = min(s / max(moving * steps, 1.0), 1.0) * (K - 1)
        k0 = min(int(f), K - 2) if K > 1 else 0
        f = f - k0 if K > 1 else 0.0
        k1 = min(k0 + 1, K - 1)
        r1 = min(s / max(ramp * steps, 1.0), 1.0)
        r1 = r1 * r1 * (3 - 2 * r1)
        d = max(0.0, 1.0 - drag * dt)
        for i in range(n):
            for c in range(3):
                old[i, c] = x[i, c]
                v[i, c] *= d
            if im[i] > 0:
                v[i, 1] -= g * dt
            speed = math.sqrt(v[i, 0] ** 2 + v[i, 1] ** 2 + v[i, 2] ** 2)
            h = dt if speed < calm else dt * calm / speed
            for c in range(3):
                x[i, c] += v[i, c] * h
        # springs: hard to stretch, softer to push together, forwards and backwards in turn
        q_ = len(e)
        for r in range(q_):
            q = r if s % 2 == 0 else q_ - 1 - r
            i, j = e[q, 0], e[q, 1]
            w = im[i] + im[j]
            if w == 0:
                continue
            dx, dy, dz = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1], x[i, 2] - x[j, 2]
            L = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
            rest = rest0[q] + (rest1[q] - rest0[q]) * r1
            k = ke[q] if L > rest else ke[q] * soft
            la = -(L - rest) / (w + i2 / k) / L
            x[i, 0] += im[i] * la * dx
            x[i, 1] += im[i] * la * dy
            x[i, 2] += im[i] * la * dz
            x[j, 0] -= im[j] * la * dx
            x[j, 1] -= im[j] * la * dy
            x[j, 2] -= im[j] * la * dz
        q_ = len(b)
        for r in range(q_):
            q = r if s % 2 == 0 else q_ - 1 - r
            i, j, k = b[q, 0], b[q, 1], b[q, 2]
            wa, wc = bw[q, 0], bw[q, 1]
            wb = -wa - wc
            S = im[i] * wa * wa + im[j] * wb * wb + im[k] * wc * wc
            if S == 0:
                continue
            c0 = wa * x[i, 0] + wb * x[j, 0] + wc * x[k, 0]
            c1 = wa * x[i, 1] + wb * x[j, 1] + wc * x[k, 1]
            c2 = wa * x[i, 2] + wb * x[j, 2] + wc * x[k, 2]
            a = i2 / kb[q]
            if give > 0:                                              # a sharp fold gives way: cotton creases
                a *= 1.0 + (c0 * c0 + c1 * c1 + c2 * c2) / (give * give)
            la = -1.0 / (S + a)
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
        # cloth on cloth
        if every > 0:
            if s % every == 0:
                m = _pairs(x, home, thick * 1.6 + 0.12, apart, pairs)
                most = max(most, m)
                _normals(x, tri, nor)
            for q in range(m):
                i, j = pairs[q, 0], pairs[q, 1]
                w = im[i] + im[j]
                if w == 0:
                    continue
                dx, dy, dz = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1], x[i, 2] - x[j, 2]
                if part[i] != part[j]:                               # a sleeve stays outside the trunk
                    if part[i] == 2 or part[j] == 2:
                        continue
                    t, sign = (j, 1.0) if part[j] == 0 else (i, -1.0)
                    h = sign * (dx * nor[t, 0] + dy * nor[t, 1] + dz * nor[t, 2])
                    if h < thick:
                        la = min(0.3 * (thick - h), 0.02) / w * sign
                        x[i, 0] += im[i] * la * nor[t, 0]
                        x[i, 1] += im[i] * la * nor[t, 1]
                        x[i, 2] += im[i] * la * nor[t, 2]
                        x[j, 0] -= im[j] * la * nor[t, 0]
                        x[j, 1] -= im[j] * la * nor[t, 1]
                        x[j, 2] -= im[j] * la * nor[t, 2]
                else:
                    L = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
                    if L < thick:
                        la = (thick - L) / w / L
                        x[i, 0] += im[i] * la * dx
                        x[i, 1] += im[i] * la * dy
                        x[i, 2] += im[i] * la * dz
                        x[j, 0] -= im[j] * la * dx
                        x[j, 1] -= im[j] * la * dy
                        x[j, 2] -= im[j] * la * dz
        for i in range(n):
            gx, gy, gz = (goal[k0, i, 0] * (1 - f) + goal[k1, i, 0] * f, goal[k0, i, 1] * (1 - f) + goal[k1, i, 1] * f, goal[k0, i, 2] * (1 - f) + goal[k1, i, 2] * f)
            if im[i] == 0:
                x[i, 0], x[i, 1], x[i, 2] = gx, gy, gz
                continue
            if kt[i] > 0 or kn[i] > 0:
                dx, dy, dz = gx - x[i, 0], gy - x[i, 1], gz - x[i, 2]
                h = dx * gn[i, 0] + dy * gn[i, 1] + dz * gn[i, 2]
                a = im[i] / (im[i] + i2 / (kt[i] + 1e-9))
                h *= im[i] / (im[i] + i2 / (kn[i] + 1e-9)) - a
                x[i, 0] += a * dx + h * gn[i, 0]
                x[i, 1] += a * dy + h * gn[i, 1]
                x[i, 2] += a * dz + h * gn[i, 2]
            # the body
            h, nx, ny, nz = _field(phi, org, inv, x[i, 0], x[i, 1], x[i, 2])
            touch = h - gap[i]
            if touch < 0:
                L = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
                nx, ny, nz = nx / L, ny / L, nz / L
                x[i, 0] -= touch * nx
                x[i, 1] -= touch * ny
                x[i, 2] -= touch * nz
            else:
                touch = 0.0
            # the lower arm inside the sleeve
            if capv[i, 1] > capv[i, 0]:
                best, bx, by, bz = 1e9, 0.0, 0.0, 0.0
                for c in range(capv[i, 0], capv[i, 1]):
                    ax, ay, az = (caps[k0, c, 0] * (1 - f) + caps[k1, c, 0] * f, caps[k0, c, 1] * (1 - f) + caps[k1, c, 1] * f, caps[k0, c, 2] * (1 - f) + caps[k1, c, 2] * f)
                    ex, ey, ez = (caps[k0, c, 3] * (1 - f) + caps[k1, c, 3] * f - ax, caps[k0, c, 4] * (1 - f) + caps[k1, c, 4] * f - ay, caps[k0, c, 5] * (1 - f) + caps[k1, c, 5] * f - az)
                    px, py, pz = x[i, 0] - ax, x[i, 1] - ay, x[i, 2] - az
                    t = min(max((px * ex + py * ey + pz * ez) / (ex * ex + ey * ey + ez * ez), 0.0), 1.0)
                    px, py, pz = px - t * ex, py - t * ey, pz - t * ez
                    D = math.sqrt(px * px + py * py + pz * pz) + 1e-9
                    r = caps[k0, c, 6] * (1 - t) + caps[k0, c, 7] * t + capgap
                    if D - r < best:
                        best, bx, by, bz = D - r, px / D, py / D, pz / D
                if best < 0:
                    x[i, 0] -= best * bx
                    x[i, 1] -= best * by
                    x[i, 2] -= best * bz
                    if best < touch:
                        touch, nx, ny, nz = best, bx, by, bz
            if touch < 0:                                            # cloth that rests on something loses part of its slide
                mx, my, mz = x[i, 0] - old[i, 0], x[i, 1] - old[i, 1], x[i, 2] - old[i, 2]
                q0 = mx * nx + my * ny + mz * nz
                x[i, 0] -= grip * (mx - q0 * nx)
                x[i, 1] -= grip * (my - q0 * ny)
                x[i, 2] -= grip * (mz - q0 * nz)
        for i in range(n):
            for c in range(3):
                v[i, c] = (x[i, c] - old[i, c]) / dt
    return x, v, most


def run(x, mass, tri, e, rest, ke, b, kb, goal, body, gap, caps, capv, *, held=None, start=None, soft=0.3, give=0.0, kt=None, kn=None, gn=None, part=None, home=None,
        thick=0.4, apart=1.2, steps=2000, moving=0.5, ramp=0.4, dt=1 / 1200, drag=4.0, g=981.0, grip=0.2, calm=90.0, every=12, capgap=0.35):
    """Lets the cloth settle. x: points to begin with; mass: grams a point; tri: triangles (outwards); e, rest, ke: springs, their
    lengths in the end (start: in the beginning) and strength; b, kb: runs of three points and how stiff they bend; goal:
    (keyframes, points, 3), kt how hard each point is drawn there, kn the same across the surface, whose normals are gn (None: as
    kt); held: points that lie exactly there; body: from body_field; gap: how far each point stays off it; caps, capv: the arms, as in drape.py;
    part: 0 trunk, 1 and -1 sleeves, 2 the seam between them; home: places on the cut, to tell neighbours; thick: distance of two layers of cloth."""
    n = len(x)
    zero = np.zeros(n)
    im = 1 / np.maximum(mass, 1e-5)
    if held is not None:
        im = np.where(held, 0, im)
    goal = np.asarray(goal, float)
    goal = goal[None] if goal.ndim == 2 else goal
    home = np.asarray(goal[0] if home is None else home, float)
    h1, h2 = (np.linalg.norm(home[b[:, i]] - home[b[:, 1]], axis=1) for i in (0, 2))
    phi, org, cell = body
    A = lambda a: np.ascontiguousarray(a, float)
    x, v, most = _run(A(x).copy(), A(im), np.asarray(tri, np.int64), np.asarray(e, np.int64), A(rest if start is None else start), A(rest), A(ke), soft, np.asarray(b, np.int64),
                      np.stack([1 / h1, 1 / h2], 1), A(kb), give, goal, A(zero if kt is None else kt), A((zero if kt is None else kt) if kn is None else kn), A(np.zeros((n, 3)) if gn is None else gn),
                      np.zeros(n, np.int64) if part is None else np.asarray(part, np.int64), home, A(phi), A(org), cell, A(np.broadcast_to(gap, n)), A(caps), np.asarray(capv, np.int64),
                      capgap, thick, apart, steps, moving, ramp, dt, drag, g, grip, calm, every, np.zeros((6 * n, 2), np.int64))
    assert np.isfinite(x).all()
    print("  cloth of %d points: %d steps, still moving %.1f cm/s (worst %.0f), %d contacts watched" % (n, steps, np.sqrt((v ** 2).sum(1)).mean(), np.sqrt((v ** 2).sum(1)).max(), most))
    return x
