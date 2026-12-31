"""Every texel of the garment's textures as a place on the fine surface: position, normal, tangents, distances."""
import threads  # before numba
import numpy as np
from numba import njit, prange
from scipy.ndimage import distance_transform_edt, gaussian_filter

from gameview import Character
from surface import unit
from stand import BONES, REST, matrices
from suit_drape import FLEX


@njit(cache=True)
def _raster(uv, tri, S):
    ids = np.full((S, S), -1, np.int32)
    for t in range(len(tri)):
        a, b, c = uv[tri[t, 0]] * S, uv[tri[t, 1]] * S, uv[tri[t, 2]] * S
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9:
            continue
        x0, x1 = int(max(min(a[0], b[0], c[0]), 0)), int(min(max(a[0], b[0], c[0]) + 1, S - 1))
        y0, y1 = int(max(min(a[1], b[1], c[1]), 0)), int(min(max(a[1], b[1], c[1]) + 1, S - 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                p, q = x + 0.5, y + 0.5
                u = ((p - a[0]) * (c[1] - a[1]) - (q - a[1]) * (c[0] - a[0])) / d
                v = ((b[0] - a[0]) * (q - a[1]) - (b[1] - a[1]) * (p - a[0])) / d
                if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6:
                    ids[y, x] = t
    return ids


@njit(parallel=True, cache=True)
def _segments(q, a, b, start, big):
    """Nearest point of a line of segments: distance, length along it, side (+1 left of the line's direction)."""
    n = len(q)
    out = np.empty((n, 3), np.float32)
    for i in prange(n):
        best, along, side = big * big, 0.0, 1.0
        for k in range(len(a)):
            dx, dy = b[k, 0] - a[k, 0], b[k, 1] - a[k, 1]
            L = dx * dx + dy * dy
            ux, uy = q[i, 0] - a[k, 0], q[i, 1] - a[k, 1]
            t = min(max((ux * dx + uy * dy) / (L + 1e-12), 0.0), 1.0)
            ex, ey = ux - t * dx, uy - t * dy
            d = ex * ex + ey * ey
            if d < best:
                best, along = d, start[k] + t * np.sqrt(L)
                side = 1.0 if dx * uy - dy * ux > 0 else -1.0
        out[i, 0], out[i, 1], out[i, 2] = np.sqrt(best), along, side
    return out


class Texels:
    """All texels that belong to the garment (plus a rim of `pad` texels), as flat arrays."""

    def __init__(self, G, pieces, size, pad=5):
        self.G, self.pieces, self.S = G, pieces, size
        ids = _raster(G["uv"], G["tri"], size)
        dist, near = distance_transform_edt(ids < 0, return_indices=True)
        self.inside = ids >= 0
        ids = ids[tuple(near)]
        self.near = near
        self.on = dist <= pad
        self.y, self.x = np.nonzero(self.on)
        self.t = ids[self.on]
        T = G["tri"][self.t]
        a, b, c = (G["uv"][T[:, i]] * size for i in range(3))
        p = np.stack([self.x + 0.5, self.y + 0.5], 1)
        d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
        u = ((p[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (p[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / d
        v = ((b[:, 0] - a[:, 0]) * (p[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (p[:, 0] - a[:, 0])) / d
        self.w = np.clip(np.stack([1 - u - v, u, v], 1), -3, 4)
        self.T = T
        self.piece = G["piece"][T[:, 0]]
        self.q = self.mix(G["flat"])
        self.rc = self.mix(G["rc"])
        self.surface()
        self.frames()

    def mix(self, a):
        return (a[self.T] * self.w[..., None]).sum(1)

    def surface(self):
        """Fine points and normals."""
        n = len(self.t)
        self.P, self.N = np.zeros((n, 3)), np.zeros((n, 3))
        for i, p in enumerate(self.pieces):
            m = self.piece == i
            bad = ~(p.use & np.isfinite(p.P).all(-1) & np.isfinite(p.n).all(-1))
            at = tuple(distance_transform_edt(bad, return_indices=True)[1])
            P, N = p.P[at], p.n[at]
            r, c = self.rc[m].T
            self.P[m], self.N[m] = p.at(P, r, c), unit(p.at(N, r, c))

    def frames(self):
        """The basis the game's shader will use (from the skinned mesh), and the surface's own directions along u and v."""
        from export import tangents
        from gamefiles import Mesh
        G = self.G
        m = Mesh.__new__(Mesh)
        m.p, m.n, m.ta, m.tri = G["p"], G["n"], tangents(G["p"], G["n"], G["uv"], G["tri"]), G["tri"]
        m.ix, m.w, m.bones, m.uv = G["ix"], G["w"], BONES, [G["uv"], G["uv1"]]
        from gameview import BODY
        m.skeleton = BODY.skeleton
        M = matrices(**FLEX)
        c = Character(bare=True, matrices={b: M[i] @ REST[b] for i, b in enumerate(BONES)})
        P, N, T, B = c.mesh(m, [])
        self.off = np.linalg.norm(P - G["stand"], axis=1).max(), np.degrees(np.arccos(np.clip((N * G["stand_n"]).sum(1), -1, 1))).max()
        self.basis = np.stack([unit(self.mix(T)), unit(self.mix(B)), unit(self.mix(N))], 1)
        t = G["tri"]
        A = G["stand"]
        e1, e2 = A[t[:, 1]] - A[t[:, 0]], A[t[:, 2]] - A[t[:, 0]]
        d1, d2 = (G["uv"][t[:, 1]] - G["uv"][t[:, 0]]) * self.S, (G["uv"][t[:, 2]] - G["uv"][t[:, 0]]) * self.S
        det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
        det = np.where(np.abs(det) < 1e-9, 1e-9, det)[:, None]
        Pu, Pv = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det, (e2 * d1[:, :1] - e1 * d2[:, :1]) / det
        self.Pu = (Pu / np.maximum((Pu ** 2).sum(1, keepdims=True), 1e-9))[self.t]
        self.Pv = (Pv / np.maximum((Pv ** 2).sum(1, keepdims=True), 1e-9))[self.t]

    # ---- pictures <-> lists
    def image(self, a, fill=0.0):
        """A list of values as a square picture; texels off the garment get the nearest value."""
        a = np.asarray(a)
        im = np.full((self.S, self.S) + a.shape[1:], fill, np.float32)
        im[self.y, self.x] = a
        return im

    def spread(self, im):
        """Fill what is not garment with the nearest garment texel (for the smaller mip levels)."""
        off = ~self.on
        at = distance_transform_edt(off, return_indices=True)[1]
        return im[tuple(at)]

    def patches(self):
        """Of each piece its texels, their places in a picture of its own, and that picture's size."""
        for i in range(len(self.pieces)):
            m = np.nonzero(self.piece == i)[0]
            if len(m):
                y, x = self.y[m] - self.y[m].min(), self.x[m] - self.x[m].min()
                yield m, (y, x), (y.max() + 1, x.max() + 1)

    def blur(self, a, sigma):
        """Gaussian blur in texels, of each piece by itself: what lies beside it on the texture is another part of the suit, and mixed in it
        made the painted light along seams up to a fifth too light or too dark."""
        out = np.zeros(a.shape, np.float32)
        for m, at, size in self.patches():
            im, w = np.zeros(size + a.shape[1:], np.float32), np.zeros(size, np.float32)
            im[at], w[at] = a[m], 1
            k = gaussian_filter(w, sigma, mode="constant")[at]
            out[m] = gaussian_filter(im, (sigma, sigma) + (0,) * (a.ndim - 1), mode="constant")[at] / k.reshape((-1,) + (1,) * (a.ndim - 1))
        return out

    def level(self, a, sigma):
        """The large form of `a` (n, 3) alone. At a border there is only one side to go by: a plain blur is off by half the turn of the
        surface there, and two pieces would meet at a seam in a step. So the slope is taken into account."""
        out = np.zeros(a.shape, np.float32)
        for m, at, size in self.patches():
            y, x = (c / sigma for c in at)
            def soft(v):
                im = np.zeros(size + v.shape[1:])
                im[at] = v
                return gaussian_filter(im, (sigma, sigma) + (0,) * (v.ndim - 1), mode="constant")[at]
            w, wx, wy = soft(np.ones(len(m))), soft(x), soft(y)
            xx, yy, xy = soft(x * x) - 2 * x * wx + x * x * w, soft(y * y) - 2 * y * wy + y * y * w, soft(x * y) - x * wy - y * wx + x * y * w
            wx, wy = wx - x * w, wy - y * w
            xx, yy = xx + 0.12 * w, yy + 0.12 * w                     # a narrow strip with turned edges says little about the slope across it
            b = soft(a[m])
            bx, by = soft(a[m] * x[:, None]) - x[:, None] * b, soft(a[m] * y[:, None]) - y[:, None] * b
            k = xx * yy - xy ** 2, xy * wy - wx * yy, wx * xy - xx * wy
            out[m] = (k[0][:, None] * b + k[1][:, None] * bx + k[2][:, None] * by) / (w * k[0] + wx * k[1] + wy * k[2])[:, None]
        return out

    def bend(self, N, h):
        """Normals after raising the surface by h (cm)."""
        im = self.image(h, np.nan)
        def slope(ax):
            a = np.full(im.shape, np.nan, np.float32)
            f, b = np.diff(im, axis=ax), np.diff(im, axis=ax)
            s0, s1 = [slice(None)] * 2, [slice(None)] * 2
            s0[ax], s1[ax] = slice(0, -1), slice(1, None)
            A, B = np.full(im.shape, np.nan, np.float32), np.full(im.shape, np.nan, np.float32)
            A[tuple(s0)], B[tuple(s1)] = f, b
            n = np.isfinite(A).astype(np.float32) + np.isfinite(B)
            return ((np.nan_to_num(A) + np.nan_to_num(B)) / np.maximum(n, 1))[self.y, self.x]
        return unit(N - self.Pu * slope(1)[:, None] - self.Pv * slope(0)[:, None])

    def tangent(self, N):
        """World normals in the shader's basis: x, y, z."""
        x = np.linalg.solve(self.basis.transpose(0, 2, 1), N[..., None])[..., 0]
        return unit(x)


class Sheet:
    """The texels of one piece, with lines drawn on it."""

    def __init__(self, tx, i):
        self.tx, self.p, self.i = tx, tx.pieces[i], i
        self.m = np.nonzero(tx.piece == i)[0]
        self.q, self.rc = tx.q[self.m], tx.rc[self.m]
        self.r, self.c = self.rc.T
        self.P, self.N = tx.P[self.m], tx.N[self.m]
        self.k = tx.G["px"][i] * tx.S / 2048

    def place(self, rc):
        """Flat coordinates of points given by (row, column) of the fine grid."""
        from scipy.spatial import cKDTree
        G = self.tx.G
        if not hasattr(self, "_t"):
            t = G["tri"][G["piece"][G["tri"][:, 0]] == self.i]
            self._t = t
            self._mid = cKDTree(G["rc"][t].mean(1))
        rc = np.atleast_2d(np.asarray(rc, float))
        best = np.full(len(rc), -1e9)
        out = np.zeros((len(rc), 2))
        _, near = self._mid.query(rc, min(80, len(self._t)))
        for j in range(near.shape[1]):
            T = self._t[near[:, j]]
            a, b, c = (G["rc"][T[:, i]] for i in range(3))
            d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
            d = np.where(np.abs(d) < 1e-9, 1e-9, d)
            u = ((rc[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (rc[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / d
            v = ((b[:, 0] - a[:, 0]) * (rc[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (rc[:, 0] - a[:, 0])) / d
            w = np.stack([1 - u - v, u, v], 1)
            s = w.min(1)
            m = s > best
            best[m] = s[m]
            out[m] = (G["flat"][T[m]] * w[m][..., None]).sum(1)
        return out

    def line(self, pts, flat=False, big=6.0):
        """Distance (cm), length along (cm) and side of a line given in (row, column), or in flat cm."""
        q = np.asarray(pts, float) if flat else self.place(pts)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        d = _segments(self.q, q[:-1], q[1:], L, big)
        return d[:, 0], d[:, 1], d[:, 2]

    def at_xyz(self, x, y, z=None):
        """(row, column) of the visible point at front-view position x, y."""
        d = (self.P[:, 0] - x) ** 2 + (self.P[:, 1] - y) ** 2 + (0 if z is None else (self.P[:, 2] - z) ** 2)
        return self.rc[np.argmin(d)]
