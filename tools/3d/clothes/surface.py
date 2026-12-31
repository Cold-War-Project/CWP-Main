"""Grids of points as smooth surfaces: refining, dropping points onto cloth, laying one layer on another."""
import numpy as np
from scipy.interpolate import RectBivariateSpline
from scipy.spatial import cKDTree
import scipy.sparse as sp
from scipy.sparse.linalg import factorized


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def refine(P, k, closed=False):
    """Bicubic refinement of a (rows, columns, 3) grid by a whole factor; closed: columns run round."""
    P = np.asarray(P, float)
    if closed:
        P = np.concatenate([P[:, -4:], P, P[:, :5]], 1)
    r, c = P.shape[:2]
    a, b = np.arange((r - 1) * k + 1) / k, np.arange((c - 1) * k + 1) / k
    if closed:
        b = b[4 * k:-4 * k]
    return np.stack([RectBivariateSpline(np.arange(r), np.arange(c), P[..., i], kx=min(3, r - 1), ky=min(3, c - 1))(a, b) for i in range(P.shape[2])], -1)


def grid_normals(P, flip=1):
    """Unit normals of a (rows, columns, 3) grid, by central differences."""
    n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)) * flip
    return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)


class Skin:
    """A cloud of surface points with normals: height above it, points on it."""

    def __init__(self, p, n):
        self.p, self.n = p.reshape(-1, 3), n.reshape(-1, 3)
        self.tree = cKDTree(self.p)

    def height(self, q, k=6):
        d, i = self.tree.query(q, k)
        w = 1 / (d ** 2 + 0.05)
        w /= w.sum(1, keepdims=True)
        n = (self.n[i] * w[..., None]).sum(1)
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        h = (((q[:, None] - self.p[i]) * self.n[i]).sum(-1) * w).sum(1)
        return h, n

    def press(self, q, gap, lift_only=False, times=4):
        """Move points along the normal until they lie gap above the surface."""
        q = q.copy()
        for _ in range(times):
            h, n = self.height(q)
            m = gap - h
            if lift_only:
                m = np.maximum(m, 0)
            q += n * m[:, None]
        return q

    def drop(self, x, y, axis=2, facing=-1):
        """Point of the surface seen at (x, y) from the front (facing -1) or back (+1)."""
        m = self.n[:, 2] * facing > 0.05
        p, n = self.p[m], self.n[m]
        t = cKDTree(p[:, :2])
        q = np.stack([x, y], -1)
        for _ in range(1):
            d, i = t.query(q, 8)
            w = 1 / (d ** 2 + 0.02)
            w /= w.sum(1, keepdims=True)
            z = p[i][..., 2] - ((q[:, None] - p[i][..., :2]) * n[i][..., :2]).sum(-1) / np.where(np.abs(n[i][..., 2]) < 0.2, 0.2 * facing, n[i][..., 2])
        return np.c_[q, (z * w).sum(1)]


def spline(points, n=None, t=None, power=0.5):
    """Smooth curve through points; n samples at equal arc length or at arc fractions t."""
    from scipy.interpolate import CubicSpline
    p = np.asarray(points, float)
    k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1) ** power)]
    s = CubicSpline(k, p) if len(p) > 2 else (lambda u: p[0] + (p[1] - p[0]) * (np.asarray(u) / k[-1])[:, None])
    d = s(np.linspace(0, k[-1], 3001))
    a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
    t = np.linspace(0, 1, n) if t is None else np.asarray(t, float)
    return np.stack([np.interp(t * a[-1], a, d[:, i]) for i in range(p.shape[1])], -1)


class Fair:
    """Thin-plate smoothing on a rectangular grid (free edges), with a pull to a target for each point."""

    def __init__(self, P, weight):
        r, c = P.shape[:2]
        n = r * c
        g = np.arange(n).reshape(r, c)
        T = np.r_[np.stack([g[:, :-2], g[:, 1:-1], g[:, 2:]], -1).reshape(-1, 3), np.stack([g[:-2], g[1:-1], g[2:]], -1).reshape(-1, 3)]
        X = P.reshape(-1, 3)
        h1, h2 = (np.linalg.norm(X[T[:, i]] - X[T[:, 1]], axis=1) + 1e-3 for i in (0, 2))
        k = 1 / np.sqrt((h1 + h2) / 2)
        m = np.arange(len(T))
        D = sp.csr_matrix((np.r_[k / h1, -k / h1 - k / h2, k / h2], (np.r_[m, m, m], T.T.ravel())), (len(T), n))
        self.w = np.asarray(weight, float).ravel()
        self.solve = factorized((D.T @ D + sp.diags(self.w)).tocsc())
        self.shape = P.shape

    def __call__(self, P):
        X = P.reshape(-1, 3)
        return np.stack([self.solve(self.w * X[:, i]) for i in range(3)], -1).reshape(self.shape)
