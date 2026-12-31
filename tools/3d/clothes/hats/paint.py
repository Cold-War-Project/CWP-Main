"""Paints a hat's textures from its fine shape: relief, contact shadow, seams and stitches, wear, and the mask that says where the game
lays felt or ribbon.

  diffuse     how light each place is (the colour comes from the palette of patterns.py), contact shadow in it; leather has its own colour
  normal      x in green, y negated in alpha
  properties  green specular, blue metalness, alpha roughness; only leather uses them, for a pattern brings its own
  masks       red felt or straw, green ribbon
"""
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

from blocked import soft, unit
from lowpoly import lengths
from export import tangents
from occlusion import light
from texels import _raster
import dds

FELT, RIBBON, VELVET, STRAW = 0.80, 0.80, 0.42, 0.97                 # how light they are painted (sRGB); patterns.py divides by it. Straw and
                                                                     # its cloth are so light that no palette could lift them from less
LEATHER = (0.30, 0.205, 0.145)
bump = lambda d, w: np.exp(-((np.asarray(d) / w) ** 2))


class Mesh:
    """All parts as one mesh in the hat's own frame: p, n, uv, grain, tri, ta and the part of each triangle."""

    def __init__(self, parts, uvs):
        first = np.r_[0, np.cumsum([len(q.p) for q in parts])]
        self.parts, self.first = parts, first
        self.p, self.n, self.grain = (np.concatenate([getattr(q, k) for q in parts]) for k in ("p", "n", "grain"))
        self.uv, self.tri = np.concatenate(uvs), np.concatenate([q.tri + a for q, a in zip(parts, first)])
        self.of = np.repeat(np.arange(len(parts)), [len(q.tri) for q in parts])
        self.ta = tangents(self.p, self.n, self.uv, self.tri)


class Texels:
    """Every texel of the hat, with a rim of `pad` around each part, as a place on the fine surface."""

    def __init__(self, m, S, pad=6):
        self.m, self.S = m, S
        ids = _raster(m.uv, m.tri, S)
        dist, near = distance_transform_edt(ids < 0, return_indices=True)
        self.on = dist <= pad
        self.y, self.x = np.nonzero(self.on)
        t = ids[tuple(near)][self.on]
        T = self.T = m.tri[t]
        self.part = m.of[t]
        a, b, c = (m.uv[T[:, i]] * S for i in range(3))
        p = np.stack([self.x + 0.5, self.y + 0.5], 1)
        cross = lambda u, v: u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
        d = cross(b - a, c - a)
        u, v = cross(p - a, c - a) / d, cross(b - a, p - a) / d
        self.w = np.clip(np.stack([1 - u - v, u, v], 1), -2, 3)
        self.surface()
        A = m.p
        e1, e2, d1, d2 = A[T[:, 1]] - A[T[:, 0]], A[T[:, 2]] - A[T[:, 0]], b - a, c - a
        d = cross(d1, d2)[:, None]
        J = np.stack([(e1 * d2[:, 1:] - e2 * d1[:, 1:]) / d, (e2 * d1[:, :1] - e1 * d2[:, :1]) / d], 1)      # how the place moves from texel to texel
        self.J = np.linalg.pinv(J).transpose(0, 2, 1)
        N, X = unit(self.mix(m.n)), unit(self.mix(m.ta[:, :3]))
        self.basis = np.stack([X, unit(np.cross(self.mix(m.n), self.mix(m.ta[:, :3]))) * m.ta[T[:, 0], 3:], N], 1)

    def mix(self, a):
        return (a[self.T] * self.w[..., None]).sum(1)

    def surface(self):
        """The fine place and normal, and where it lies on its part: row and column of the fine grid (not on a crown), grain in cm."""
        n = len(self.x)
        low = self.mix(self.m.p)
        self.P, self.N, self.r, self.c = np.zeros((n, 3)), np.zeros((n, 3)), np.zeros(n), np.zeros(n)
        self.grain = self.mix(self.m.grain)
        for i, q in enumerate(self.m.parts):
            k = self.part == i
            f = q.piece
            if q.name == "crown":
                d, j = cKDTree(f.P.reshape(-1, 3)).query(low[k], 5)
                w = 1 / (d ** 2 + 1e-4)
                w /= w.sum(1, keepdims=True)
                self.P[k], self.N[k] = (f.P.reshape(-1, 3)[j] * w[..., None]).sum(1), unit((f.n.reshape(-1, 3)[j] * w[..., None]).sum(1))
                self.r[k] = ((j // f.P.shape[1]) * w).sum(1)
                continue
            rc = np.zeros((len(self.m.p), 2))
            rc[self.m.first[i] : self.m.first[i + 1]] = q.rc
            T, C = self.T[k], f.P.shape[1] - 1
            col = rc[T][..., 1]
            if f.closed:                                             # triangles over the place where a ring closes
                col = np.where((np.ptp(col, axis=1) > C / 2)[:, None] & (col < C / 2), col + C, col)
            r, c = (rc[T][..., 0] * self.w[k]).sum(1), (col * self.w[k]).sum(1)
            if hasattr(f, "place"):                                  # a disc: its middle has no column of its own
                r, c = f.place(self.grain[k])
            pick = lambda A: np.stack([map_coordinates(A[:, :C] if f.closed else A, [r, c], order=1, mode="grid-wrap" if f.closed else "nearest") for A in np.moveaxis(A, -1, 0)], -1)
            self.r[k], self.c[k] = np.clip(r, 0, len(f.P) - 1), c
            rows = np.clip(r, 0, len(f.P) - 1)
            r = rows
            self.P[k], self.N[k] = pick(f.P), unit(pick(f.n))

    # ---- lists <-> pictures
    def image(self, a, fill=0.0):
        im = np.full((self.S, self.S) + np.shape(a)[1:], fill, np.float32)
        im[self.y, self.x] = a
        return im

    def spread(self, a):
        """A picture whose empty places take the nearest texel's value, for the smaller sizes the game makes of it."""
        im = self.image(np.asarray(a, np.float32))
        return im[tuple(distance_transform_edt(~self.on, return_indices=True)[1])]

    def blur(self, a, s):
        """Gaussian blur in texels that keeps to a part."""
        out = np.zeros(len(self.x))
        for i in np.unique(self.part):
            k = self.part == i
            y0, y1, x0, x1 = self.y[k].min(), self.y[k].max() + 1, self.x[k].min(), self.x[k].max() + 1
            im, w = np.zeros((y1 - y0, x1 - x0)), np.zeros((y1 - y0, x1 - x0))
            im[self.y[k] - y0, self.x[k] - x0], w[self.y[k] - y0, self.x[k] - x0] = np.asarray(a)[k], 1
            out[k] = (gaussian_filter(im, s) / np.maximum(gaussian_filter(w, s), 1e-4))[self.y[k] - y0, self.x[k] - x0]
        return out

    def bend(self, h):
        """Normals of the fine surface raised by h (cm)."""
        im, own = self.image(h, np.nan), self.image(self.part + 1.0)
        g = []
        for ax in (1, 0):
            fwd, back = np.roll(im, -1, ax), np.roll(im, 1, ax)
            fwd, back = np.where(np.roll(own, -1, ax) == own, fwd, im), np.where(np.roll(own, 1, ax) == own, back, im)
            n = np.isfinite(fwd - im) * (np.roll(own, -1, ax) == own) + np.isfinite(im - back) * (np.roll(own, 1, ax) == own)
            g.append((np.nan_to_num(fwd - back) / np.maximum(n, 1))[self.y, self.x])
        return unit(self.N - self.J[:, 0] * g[0][:, None] - self.J[:, 1] * g[1][:, None])

    def tangent(self, N):
        """Directions as the game's shader reads them from the normal map."""
        return unit(np.linalg.solve(self.basis.transpose(0, 2, 1), N[..., None])[..., 0])


class Noise:
    """Smooth random functions of a place in space, the same for every run."""

    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)

    def __call__(self, P, size, stretch=(1, 1, 1), n=28):
        out = np.zeros(len(P))
        Q = np.asarray(P, float) / np.asarray(stretch, float)
        for _ in range(n):
            out += np.sin(Q @ (self.rng.normal(size=3) * 2.2 / size) + self.rng.uniform(0, 6.2832))
        return out / np.sqrt(n / 2)


def stitches(d, along, long=0.30, wide=0.045):
    """A row of stitches at distance d from its line: thread that dips into the felt at its ends. Height and how much thread shows."""
    s = np.abs((along / long) % 1 - 0.5) * 2
    on = soft(0.86, 0.70, s) * bump(d, wide)
    return 0.016 * on - 0.020 * bump(d, wide * 1.6) * soft(0.80, 1.0, s) - 0.006 * bump(d, wide * 2.5), on


def sheet_scene(pieces, head=None):
    """Triangles of the whole hat and of the head in it, for the contact shadows."""
    from lowpoly import cells
    V, T, o = [], [], 0
    for q in pieces:
        P = q.P[:: 1 if len(q.P) < 30 else 2, :: 3 if q.P.shape[1] > 100 else 1]
        V.append(P.reshape(-1, 3)), T.append(cells(*P.shape[:2]) + o)
        o += V[-1].shape[0]
    if head is not None:
        V.append(head[0]), T.append(head[1] + o)
    V, T = np.concatenate(V), np.concatenate(T)
    k = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    return V, T[np.linalg.norm(k, axis=1) > 1e-9]


def shadow(tx, scene, rays=48, near=0.35, far=9.0, half=True):
    """Share of the sky each texel sees; worked out for every other texel both ways and spread."""
    if not half:
        return light(tx.P, tx.N, *scene, rays=rays, near=near, far=far, lift=0.035)
    k = (tx.x % 2 == 0) & (tx.y % 2 == 0)
    a = light(tx.P[k], tx.N[k], *scene, rays=rays, near=near, far=far, lift=0.035)
    out = np.zeros(len(tx.x))
    for i in np.unique(tx.part):
        m = tx.part == i
        if (k & m).any():
            d, j = cKDTree(np.c_[tx.x, tx.y][k & m]).query(np.c_[tx.x, tx.y][m], 4)
            w = 1 / (d ** 2 + 0.3)
            out[m] = (a[m[k]][j] * w).sum(1) / w.sum(1)
    return tx.blur(out, 1.2)


def smaller(a, k):
    """Averages squares of k x k texels."""
    return a.reshape(a.shape[0] // k, k, a.shape[1] // k, k, -1).mean((1, 3))


def save(tx, stem, shade, h, felt, ribbon, own=None, props=None, N=None, coarse=4):
    """shade: lightness (sRGB) of each texel; own: (colour, share) of what has its own colour; props: specular, metalness, roughness.
    Mask and properties hold no more than one value for each part, so `coarse` times smaller pictures do for them."""
    n = len(tx.x)
    rgb = np.repeat(np.asarray(shade, float)[:, None], 3, 1)
    if own is not None:
        rgb = rgb * (1 - own[1][:, None]) + own[0] * own[1][:, None]
    t = tx.tangent(tx.bend(h) if N is None else N)
    t[:, 2] = np.maximum(t[:, 2], 0.05)
    t = unit(t)
    dds.save("%s_diffuse.dds" % stem, tx.spread(np.clip(rgb, 0, 1)) * 255, "DXT1")
    x, y = (tx.spread(t[:, i] * 0.5 + 0.5) for i in (0, 1))
    dds.save("%s_normal.dds" % stem, np.stack([x, x, np.ones_like(x), 1 - y], -1) * 255, "DXT5")
    p = np.tile([0.0, 0.0, 0.92], (n, 1)) if props is None else props
    dds.save("%s_properties.dds" % stem, smaller(tx.spread(np.c_[np.ones(n), p]), coarse) * 255, "DXT5")
    dds.save("%s_masks.dds" % stem, smaller(tx.spread(np.c_[felt, ribbon, np.zeros(n), np.zeros(n)]), coarse) * 255, "DXT5")      # alpha is a fourth pattern
