"""The head as the glasses meet it: any combination of sliders and any frame of a clip, moved back to where the plain head stands,
and the distance from a point to the skin (minus = under it). Everything in cm.

    s = Skin({"nose_size": 1});  s.gap(points);  s.bone["head_mid"]      # that bone's movement away from the plain head, 4 x 4
"""
import numba as nb
import numpy as np

from headview import Head, gv, pieces, read_mesh, sex_root          # headview first: it finds the common tools

LOW, HIGH, REAR = 40.0, 53.0, 4.5                                    # only this much of the head is near glasses (a man's; hers is lower)
DROP = {"male": 0.0, "female": -2.9}
_rest = {}


def rest(sex="male"):
    """{bone: matrix} of the plain head as it was modelled."""
    if sex not in _rest:
        m = {}
        for path in sex_root(sex)[::-1]:
            q = read_mesh(path + ".mesh")[0]
            for name, back in zip(q.bones, gv.inverse_bind(q.skeleton)):
                m[name] = np.linalg.inv(back)
        _rest[sex] = m
    return _rest[sex]


class Plain(Head):
    """The head in its modelled pose, neither turned nor blinking."""

    def __init__(self, sex="male", **more):
        super().__init__({}, sex=sex, matrices=rest(sex), **more)


class Skin:
    def __init__(self, sliders=None, clip=None, frame=0, sex="male", head=None):
        c = self.head = head or (Head(sliders, clip or "idle1_1", frame, sex=sex) if sliders or clip else Plain(sex))
        B = rest(sex)
        L = self.back = B["bn_h_head"] @ np.linalg.inv(c.m["bn_h_head"])
        self.bone = {b[5:]: L @ c.m[b] @ np.linalg.inv(B[b]) for b in B if b.startswith("bn_h_") and b in c.m}
        P, N, T, o = [], [], [], 0
        p, n, m = c.head_mesh()
        for p, n, t in [(p, n, m.tri)] + [(*c.mesh(m, moved)[:2], m.tri) for m, moved, *_ in pieces(c, sex + "_eyes_entity")]:
            P.append(p), N.append(n), T.append(t + o)
            o += len(p)
        P, N, T = np.concatenate(P) @ L[:3, :3].T + L[:3, 3], np.concatenate(N) @ L[:3, :3].T, np.concatenate(T)
        self.p, self.n, self.tri = P, N, T
        y, z = P[T][..., 1] - DROP[sex], P[T][..., 2]
        T = T[(y.min(1) < HIGH) & (y.max(1) > LOW) & (z.min(1) < REAR)]
        self.near = np.ascontiguousarray(P[T]), np.ascontiguousarray(N[T])
        self.whole = bunches(P[self.tri])                            # inside or outside only the whole head can tell

    def ray(self, start, way):
        """First place where a ray meets the skin, and the skin's direction there; None if it does not."""
        T, N = self.near
        a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
        h = np.cross(way, e2)
        k = (e1 * h).sum(1)
        k = np.where(np.abs(k) < 1e-12, np.inf, k)
        s = start - a
        u = (s * h).sum(1) / k
        q = np.cross(s, e1)
        v, t = (q @ way) / k, (e2 * q).sum(1) / k
        t = np.where((u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0), t, np.inf)
        i = t.argmin()
        if not np.isfinite(t[i]):
            return None
        n = N[i, 0] * (1 - u[i] - v[i]) + N[i, 1] * u[i] + N[i, 2] * v[i]
        return start + way * t[i], n / np.linalg.norm(n)

    def gap(self, q, more=False):
        """Distance of points from the skin; more: also the nearest places on it and the skin's direction there."""
        d, c, n = _nearest(np.ascontiguousarray(q, dtype=np.float64), *self.near, *self.whole)
        return (d, c, n) if more else d

    def grid(self, box, step):
        """Distances on a grid: box = lowest and highest corner."""
        lo, hi = np.asarray(box, float)
        T, N = self.near
        k = (T.max(1) > lo - 1.5).all(1) & (T.min(1) < hi + 1.5).all(1)
        return _grid(lo, step, np.round((hi - lo) / step).astype(np.int64) + 1, np.ascontiguousarray(T[k]), np.ascontiguousarray(N[k]), *self.whole)


def bunches(T, size=32):
    """Triangles in an order that keeps neighbours together, where each bunch of them begins, its middle and reach, and the sum of
    its triangles' areas as vectors: from afar a bunch counts as one."""
    c, sets = T.mean(1), [np.arange(len(T))]
    while len(sets[0]) > size:
        sets = [h for g in sets for h in np.array_split(g[np.argsort(c[g][:, np.ptp(c[g], axis=0).argmax()], kind="stable")], 2)]
    first = np.r_[0, np.cumsum([len(g) for g in sets])]
    T = np.ascontiguousarray(T[np.concatenate(sets)])
    way = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) / 2
    middle = np.add.reduceat(T.mean(1), first[:-1]) / np.diff(first)[:, None]
    far = np.linalg.norm(T - np.repeat(middle, np.diff(first), axis=0)[:, None], axis=2).max(1)
    return T, first, middle, np.maximum.reduceat(far, first[:-1]), np.add.reduceat(way, first[:-1])


@nb.njit(cache=True, fastmath=True)
def _inside(x, y, z, T, first, middle, reach, way):
    """Whether a point lies in the head. The surface seen from it covers the whole sky from within and, one side against the other,
    nothing from without (the winding number). The direction of the nearest skin is no sure sign: behind the ear, at the lids and
    in creases the nearest triangle often looks the wrong way."""
    s = 0.0
    for g in range(len(middle)):
        px, py, pz = middle[g, 0] - x, middle[g, 1] - y, middle[g, 2] - z
        d = px * px + py * py + pz * pz
        if d > 6.25 * reach[g] * reach[g]:
            s += (px * way[g, 0] + py * way[g, 1] + pz * way[g, 2]) / (d * d**0.5)
            continue
        for t in range(first[g], first[g + 1]):
            ax, ay, az = T[t, 0, 0] - x, T[t, 0, 1] - y, T[t, 0, 2] - z
            bx, by, bz = T[t, 1, 0] - x, T[t, 1, 1] - y, T[t, 1, 2] - z
            cx, cy, cz = T[t, 2, 0] - x, T[t, 2, 1] - y, T[t, 2, 2] - z
            la, lb, lc = (ax * ax + ay * ay + az * az) ** 0.5, (bx * bx + by * by + bz * bz) ** 0.5, (cx * cx + cy * cy + cz * cz) ** 0.5
            up = ax * (by * cz - bz * cy) + ay * (bz * cx - bx * cz) + az * (bx * cy - by * cx)
            s += 2 * np.arctan2(up, la * lb * lc + (ax * bx + ay * by + az * bz) * lc + (bx * cx + by * cy + bz * cz) * la + (cx * ax + cy * ay + cz * az) * lb)
    return abs(s) > 2 * np.pi


@nb.njit(cache=True, fastmath=True)
def _one(x, y, z, T, N, best):
    """Nearest triangle of a point, looking no farther than the square root of `best`: distance, place, direction."""
    cx0 = cy0 = cz0 = fx = fy = fz = 0.0
    for t in range(len(T)):
        ax, ay, az = T[t, 0]
        # skip what cannot be nearer: the triangle's first corner and its longest reach
        abx, aby, abz = T[t, 1, 0] - ax, T[t, 1, 1] - ay, T[t, 1, 2] - az
        acx, acy, acz = T[t, 2, 0] - ax, T[t, 2, 1] - ay, T[t, 2, 2] - az
        px, py, pz = x - ax, y - ay, z - az
        r = max(abx * abx + aby * aby + abz * abz, acx * acx + acy * acy + acz * acz)
        d = px * px + py * py + pz * pz
        if d > 2 * (best + r) + 1e-9:
            continue
        d1, d2 = abx * px + aby * py + abz * pz, acx * px + acy * py + acz * pz
        bx, by, bz = px - abx, py - aby, pz - abz
        d3, d4 = abx * bx + aby * by + abz * bz, acx * bx + acy * by + acz * bz
        cx, cy, cz = px - acx, py - acy, pz - acz
        d5, d6 = abx * cx + aby * cy + abz * cz, acx * cx + acy * cy + acz * cz
        if d1 <= 0 and d2 <= 0:
            v, w = 0.0, 0.0
        elif d3 >= 0 and d4 <= d3:
            v, w = 1.0, 0.0
        elif d6 >= 0 and d5 <= d6:
            v, w = 0.0, 1.0
        else:
            vc, vb, va = d1 * d4 - d3 * d2, d5 * d2 - d1 * d6, d3 * d6 - d5 * d4
            if vc <= 0 and d1 >= 0 and d3 <= 0:
                v, w = d1 / (d1 - d3), 0.0
            elif vb <= 0 and d2 >= 0 and d6 <= 0:
                v, w = 0.0, d2 / (d2 - d6)
            elif va <= 0 and d4 - d3 >= 0 and d5 - d6 >= 0:
                w = (d4 - d3) / ((d4 - d3) + (d5 - d6))
                v = 1 - w
            else:
                k = 1 / (va + vb + vc)
                v, w = vb * k, vc * k
        ex, ey, ez = px - v * abx - w * acx, py - v * aby - w * acy, pz - v * abz - w * acz
        d = ex * ex + ey * ey + ez * ez
        if d < best:
            best = d
            u = 1 - v - w
            nx = u * N[t, 0, 0] + v * N[t, 1, 0] + w * N[t, 2, 0]
            ny = u * N[t, 0, 1] + v * N[t, 1, 1] + w * N[t, 2, 1]
            nz = u * N[t, 0, 2] + v * N[t, 1, 2] + w * N[t, 2, 2]
            k = 1 / max((nx * nx + ny * ny + nz * nz) ** 0.5, 1e-12)
            cx0, cy0, cz0, fx, fy, fz = x - ex, y - ey, z - ez, nx * k, ny * k, nz * k
    return best**0.5, cx0, cy0, cz0, fx, fy, fz


@nb.njit(parallel=True, cache=True, fastmath=True)
def _nearest(Q, T, N, *whole):
    m = len(Q)
    out, close, facing = np.empty(m), np.empty((m, 3)), np.empty((m, 3))
    for i in nb.prange(m):
        out[i], close[i, 0], close[i, 1], close[i, 2], facing[i, 0], facing[i, 1], facing[i, 2] = _one(Q[i, 0], Q[i, 1], Q[i, 2], T, N, 1e9)
        if _inside(Q[i, 0], Q[i, 1], Q[i, 2], *whole):
            out[i] = -out[i]
    return out, close, facing


@nb.njit(parallel=True, cache=True, fastmath=True)
def _grid(lo, step, n, T, N, *whole):
    out = np.empty((n[0], n[1], n[2]), np.float32)
    for i in nb.prange(n[0]):
        for j in range(n[1]):
            far, last, under = 1e9, 0.0, False
            for k in range(n[2]):                                    # the neighbour's distance bounds the next one's
                x, y, z = lo[0] + i * step, lo[1] + j * step, lo[2] + k * step
                d = _one(x, y, z, T, N, far)[0]
                if last <= step * 1.001:                             # no skin can lie between it and a neighbour that is farther from it than that
                    under = _inside(x, y, z, *whole)
                out[i, j, k] = -d if under else d
                far, last = (d + step * 1.001) ** 2, d
    return out


@nb.njit(parallel=True, cache=True, fastmath=True)
def look_up(G, lo, step, Q):
    """Values of grids at points: G (heads, x, y, z), Q (heads, points, 3)."""
    h, m = Q.shape[:2]
    out = np.empty((h, m), np.float64)
    nx, ny, nz = G.shape[1:]
    for a in nb.prange(h):
        for b in range(m):
            x, y, z = (Q[a, b, 0] - lo[0]) / step, (Q[a, b, 1] - lo[1]) / step, (Q[a, b, 2] - lo[2]) / step
            i, j, k = min(max(int(np.floor(x)), 0), nx - 2), min(max(int(np.floor(y)), 0), ny - 2), min(max(int(np.floor(z)), 0), nz - 2)
            u, v, w = x - i, y - j, z - k                            # beyond the grid it goes on straight
            s = 0.0
            for di in (0, 1):
                for dj in (0, 1):
                    for dk in (0, 1):
                        s += G[a, i + di, j + dj, k + dk] * (u if di else 1 - u) * (v if dj else 1 - v) * (w if dk else 1 - w)
            out[a, b] = s
    return out


# where glasses rest on a man's plain head: the front of his left pupil, the top of the groove between ear and head, the skull behind the ear
MARKS = {"eye": (3.42, 46.70, -9.525), "ear": (8.13, 47.68, 1.0), "behind": (7.72, 44.9, 2.6)}
SCALE = {"male": 0.107, "female": 0.1015}                            # cm of the head for a millimetre: 64 mm between his pupils, and between hers


def landmarks(sex="male"):
    """What frames.py has to know of a head. A woman's has the same points in the same order, so his places are found on hers."""
    his, own = Skin(), Skin(sex=sex)
    n, out = len(his.head.head_mesh()[0]), {"mm": SCALE[sex], "sex": sex}
    for name, q in MARKS.items():
        # the eye is a mesh of its own, behind the head's in the list
        a, b = (his.p[n:], own.p[n:]) if name == "eye" else (his.p[:n], own.p[:n])
        d = ((a - q) ** 2).sum(1)
        i = np.argsort(d)[:10]
        w = np.exp(-d[i] / 0.36)
        out[name] = tuple(np.round(np.array(q) + (w / w.sum()) @ (b[i] - a[i]), 4).tolist())

    def nose(y, z):
        """Place on the left side of the nose at a height and a depth, and the way out of it, taken over a few millimetres."""
        ray = lambda y, z: own.ray(np.array([6.0, y, z]), np.array([-1.0, 0, 0]))
        around = [ray(y + a, z + b) for a in (-0.25, 0, 0.25) for b in (-0.2, 0, 0.2)]
        way = np.mean([r[1] for r in around if r], 0)
        return ray(y, z)[0], way / np.linalg.norm(way)

    out["nose"] = nose
    return out
