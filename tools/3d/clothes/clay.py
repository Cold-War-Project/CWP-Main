"""Quick pictures of a model while it is being shaped: grey clay, three lights, soft contact shadows."""
import threads  # before numpy
import math

import numpy as np
from PIL import Image

import gamerender as gr


def normals(v, t):
    f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    n = np.zeros_like(v)
    for i in range(3):
        np.add.at(n, t[:, i], f)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def clay(parts, turn=0.0, lift=0.0, at=(0, 120, -4), height=75.0, size=(700, 900), ss=2, wire=False, bg=(0.23, 0.26, 0.28), gloss=0.12):
    """parts: (vertices, triangles, colour[, normals]); turn: degrees round the figure, 0 = from the front."""
    V, T, N, C, W, n = [], [], [], [], [], 0
    for p in parts:
        v, t, c = np.asarray(p[0], float), np.asarray(p[1]), p[2]
        V.append(v)
        N.append(p[3] if len(p) > 3 and p[3] is not None else normals(v, t))
        T.append(t + n)
        C.append(np.broadcast_to(np.asarray(c, float), (len(v), 3)))
        W.append(np.full(len(t), len(W)))
        n += len(v)
    V, T, N, C, W = np.concatenate(V), np.concatenate(T), np.concatenate(N), np.concatenate(C), np.concatenate(W)
    T2 = np.concatenate([T, T[:, ::-1]])
    a, l, at = math.radians(turn), math.radians(lift), np.asarray(at, float)
    R = 335.0
    eye = at + R * np.array([math.sin(a) * math.cos(l), math.sin(l), -math.cos(a) * math.cos(l)])
    f = (at - eye) / R
    r = np.cross([0, 1.0, 0], f)
    r /= np.linalg.norm(r)
    u = np.cross(f, r)
    q = (V - eye) @ np.stack([r, u, f], 1)
    w, h = size[0] * ss, size[1] * ss
    s = h / height * R
    sx, sy, iw = w / 2 + s * q[:, 0] / q[:, 2], h / 2 - s * q[:, 1] / q[:, 2], 1 / q[:, 2]
    z4, o4 = np.zeros(4, np.float32), np.zeros((1, 14), np.int64)
    ids, zb, b0, b1 = gr.raster(sx, sy, iw, T2, np.zeros(len(T2), np.int64), np.array([-1]), np.zeros((len(V), 2)), z4, o4, np.ones((1, 3), np.int64), w, h, 16, 0.0)
    hit = ids >= 0
    t = T2[np.where(hit, ids, 0)]
    bb = np.stack([b0, b1, 1 - b0 - b1], -1)[..., None]
    n_ = (N[t] * bb).sum(-2)
    n_ /= np.maximum(np.linalg.norm(n_, axis=-1, keepdims=True), 1e-9)
    c_ = (C[t] * bb).sum(-2)
    back = (n_ @ f) > 0
    n_[back] *= -1
    x, y, z = n_ @ r, n_ @ u, -(n_ @ f)
    unit = lambda *k: np.array(k) / np.linalg.norm(k)
    k1, k2, k3 = unit(-0.55, 0.65, 0.55), unit(0.9, 0.1, 0.25), unit(0.3, 0.9, -0.5)
    d = lambda k: np.clip(x * k[0] + y * k[1] + z * k[2], 0, None)
    sp = lambda k, p: d(unit(*(k + np.array([0, 0, 1])))) ** p
    lit = 0.95 * d(k1) + 0.22 * d(k2) + 0.35 * d(k3) + 0.16 + 0.12 * y
    col = c_ * lit[..., None] + gloss * (sp(k1, 24) + 0.4 * sp(k2, 24))[..., None]
    dep = np.where(hit, 1 / np.maximum(zb, 1e-9), 1e9).astype(np.float32)
    down = lambda A: A.reshape(size[1], ss, size[0], ss, -1).mean((1, 3))
    cov = down(hit[..., None].astype(float))
    img = down(np.where(hit[..., None], col, 0)) / np.maximum(cov, 1e-6)
    img = np.clip(img, 0, None) ** (1 / 2.2)
    ds = dep[ss // 2::ss, ss // 2::ss]
    k = height / 75.0
    ao = gr.ssao(ds, 2.2 * k * size[1] / 900, 6.0, 1.0, 10.0, 0.3, 2.2, 32)
    from scipy.ndimage import gaussian_filter
    fg = (ds < 1e8).astype(np.float32)
    ao = gaussian_filter(ao * fg, 1.0) / np.maximum(gaussian_filter(fg, 1.0), 1e-3)
    img = img * (0.35 + 0.65 * np.clip(ao, 0, 1))[..., None]
    if wire:
        e = np.zeros(ids.shape, bool)
        g = np.where(hit, ids % len(T), -1)
        e[:, 1:] |= g[:, 1:] != g[:, :-1]
        e[1:] |= g[1:] != g[:-1]
        m = down(e[..., None].astype(float))
        img = img * (1 - 0.8 * m) + 0.8 * m * np.array([0.1, 0.12, 0.15])
    img = img * cov + np.asarray(bg) * (1 - cov)
    return Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8))
