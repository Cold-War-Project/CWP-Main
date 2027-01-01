"""The skull under the hair: a smooth surface without ears, as distance from a centre in every direction.

Everything about a haircut is given in angles round that centre: az 0 is the front, +90 the wearer's left,
180 behind; el 90 is the top. Centimetres, the head in its bind pose, looking at -z.
The head is read from the game (CWP_PORTRAITS) and never copied.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [p for p in (str(HERE), str(HERE.parent / "clothes"), str(HERE.parent)) if p not in sys.path]

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

import gamerender as gr
from body import WORK
from gameview import HEAD

C = np.array([0.0, 49.0, 1.0])          # centre of the skull
STEP = 1.0                              # degrees of a cell of the map
EAR = dict(az=(72, 122), el=(-38, 14))  # window round each ear, filled in from its border


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def direction(az, el):
    a, e = np.radians(az), np.radians(el)
    return np.stack([np.sin(a) * np.cos(e), np.sin(e), -np.cos(a) * np.cos(e)], -1)


def angles(d):
    d = unit(d)
    return np.degrees(np.arctan2(d[..., 0], -d[..., 2])), np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))


def _cast(d):
    """Outermost hit of the head's surface along every direction from the centre."""
    p, t = HEAD.p - C, HEAD.tri
    a, e1, e2 = p[t[:, 0]], p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]
    out = np.zeros(len(d))
    for i in range(0, len(d), 512):
        q = d[i:i + 512, None]
        h = np.cross(q, e2)
        det = (e1 * h).sum(-1)
        det = np.where(np.abs(det) < 1e-9, 1e-9, det)
        u = (-a * h).sum(-1) / det
        g = np.cross(-a, e1)
        v = (q * g).sum(-1) / det
        r = (e2 * g).sum(-1) / det
        ok = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (r > 0) & (r < 25)
        out[i:i + 512] = np.where(ok, r, 0).max(1)
    return out


def _build():
    az, el = np.arange(-180, 180, STEP), np.arange(-90, 90 + STEP, STEP)
    A, E = np.meshgrid(az, el)
    r = _cast(direction(A, E).reshape(-1, 3)).reshape(A.shape)
    hole = r <= 0
    ear = (np.abs(A) > EAR["az"][0]) & (np.abs(A) < EAR["az"][1]) & (E > EAR["el"][0]) & (E < EAR["el"][1])
    bad = hole | ear
    r[bad] = 8.5
    for _ in range(3000):                 # membrane over the window
        n = (np.roll(r, 1, 1) + np.roll(r, -1, 1) + np.r_[r[:1], r[:-1]] + np.r_[r[1:], r[-1:]]) / 4
        r[bad] = n[bad]
    return gaussian_filter(r, 1.2, mode=("nearest", "wrap"))


_file = None


def radius(d):
    """Distance of the skull's surface from C in the directions d."""
    global _file
    if _file is None:
        kept = Path(WORK) / "skull.npy"           # delete it if the head's mesh changes
        if not kept.exists():
            np.save(kept, _build())
        _file = np.load(kept)
        _file = np.c_[_file, _file[:, :1]]
    az, el = angles(d)
    x, y = (az + 180) / STEP, (el + 90) / STEP
    return map_coordinates(_file, [np.ravel(y), np.ravel(x)], order=1, mode="nearest").reshape(np.shape(az))


def surface(d, high=0.0):
    d = unit(d)
    return C + d * (radius(d) + high)[..., None]


def normal(d, f=None, e=0.02):
    """Normal of the surface radius + f(d)."""
    d = unit(np.asarray(d, float))
    a = unit(np.cross(d, np.where(np.abs(d[..., 1:2]) < 0.9, [0, 1.0, 0], [1.0, 0, 0])))
    b = np.cross(d, a)
    q = lambda v: C + unit(v) * (radius(v) + (f(unit(v)) if f else 0))[..., None]
    n = unit(np.cross(q(d + e * a) - q(d - e * a), q(d + e * b) - q(d - e * b)))
    return n * np.sign((n * d).sum(-1, keepdims=True))


# ---------------------------------------------------------------- plain views, for measuring and for bare shapes
def ortho(meshes, turn=0.0, tilt=0.0, size=(560, 640), span=32.0, at=(0, 48.5, 1.0), grid=False, ss=2, lines=()):
    """meshes: (points, triangles, colour). turn: camera round the head, 90 = from the wearer's left. lines: (points, colour)."""
    w, h = size[0] * ss, size[1] * ss
    a, t = np.radians(turn), np.radians(tilt)
    f = -np.array([np.sin(a) * np.cos(t), np.sin(t), -np.cos(a) * np.cos(t)])
    r = unit(np.cross([0, 1.0, 0], f)) if abs(tilt) < 89 else np.array([np.cos(a), 0, np.sin(a)])
    u = np.cross(f, r)
    P = np.concatenate([m[0] for m in meshes])
    o, T, M = 0, [], []
    for k, m in enumerate(meshes):
        T.append(m[1] + o)
        M.append(np.full(len(m[1]), k))
        o += len(m[0])
    T, M = np.concatenate(T), np.concatenate(M)
    s = h / span
    place = lambda p: ((p - at) @ r * s + w / 2, h / 2 - (p - at) @ u * s, (p - at) @ f)
    sx, sy, z = place(P)
    no = np.full(len(meshes), 0, np.int64)
    one = np.ones(4, np.float32)
    ids, zb, b0, b1 = gr.raster(sx, sy, 1 / (z + 1000), T, M, no, np.zeros((len(P), 2)), one, np.zeros((1, 14), np.int64), np.array([[1, 1, 1]]), w, h, 8, 0.0)
    N = np.zeros_like(P)
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    for i in range(3):
        np.add.at(N, T[:, i], fn)
    N = unit(N)
    ok = ids >= 0
    t3, c = T[ids[ok]], np.c_[b0[ok], b1[ok], 1 - b0[ok] - b1[ok]][..., None]
    n, p = unit((N[t3] * c).sum(1)), (P[t3] * c).sum(1)
    n *= -np.sign((n @ f))[:, None]
    key = unit(-f + 0.7 * u - 0.6 * r)
    col = np.array([m[2] for m in meshes], float)[M[ids[ok]]] * (0.28 + 0.72 * np.clip(n @ key, 0, 1))[:, None]
    if grid:
        az, el = angles(p - C)
        for v, st, tint in ((az, 10, (0.9, 0.2, 0.1)), (el, 10, (0.1, 0.3, 0.9))):
            k = np.abs((v + st / 2) % st - st / 2) < 0.35
            col[k] = np.array(tint) * (1.0 if not np.any(np.abs(v[k]) > 1e9) else 1)
            k = np.abs((v + 15) % 30 - 15) < 0.8
            col[k] = tint
    img = np.full((h, w, 3), (0.16, 0.18, 0.2), np.float32)
    img[ok] = col
    depth = np.where(ok, 1 / np.maximum(zb, 1e-9) - 1000, 1e9)
    for pts, tint in lines:
        q = np.concatenate([np.linspace(pts[i], pts[i + 1], 14, endpoint=False) for i in range(len(pts) - 1)])
        x, y, z = place(q)
        x, y = np.round(x).astype(int), np.round(y).astype(int)
        k = (x > 0) & (x < w - 1) & (y > 0) & (y < h - 1)
        x, y, z = x[k], y[k], z[k]
        k = z < depth[y, x] + 0.12
        for dx in (0, 1):
            img[y[k], x[k] + dx] = tint
    from PIL import Image
    img = img.reshape(size[1], ss, size[0], ss, 3).mean((1, 3))
    return Image.fromarray((np.clip(img, 0, 1) ** (1 / 1.6) * 255).astype(np.uint8))


if __name__ == "__main__":
    from gameview import sheet
    skin = (HEAD.p, HEAD.tri, (0.8, 0.62, 0.5))
    sheet([ortho([skin], a, t, grid=True) for a, t in ((0, 0), (90, 0), (180, 0), (0, 90))], 4).save(sys.argv[1])
