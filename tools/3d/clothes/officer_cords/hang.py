"""Where the gold cords of the right shoulder hang: chains of points that sag between their two ends and rest on the western tunic's game
mesh, that is, on what the game really draws. Standing figure, centimetres; the wearer's right is -x, the front is -z.

They come out from under the shoulder strap, front and back, and meet on the edge of the right lapel, where a slide holds them and two metal
tips hang down. The one from behind passes under the arm.
"""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

from occlusion import cast
from surface import unit

TRUNK = ("front", "back", "lapel", "collar", "pocket", "pflap", "flap", "strap", "button", "badge", "ribbons")
MEET = (-4.6, 126.0)                                                 # x, y of the slide
# name: from where (x, z on the strap's edge), length over the straight way, half its width, half its height, points
FRONT, BEHIND = -7.0, -1.4


def skin(G, near=0.16):
    """The tunic's outside round the right breast, shoulder and flank as points with their way out."""
    name = np.array(G["names"])[G["piece"]].astype(str)
    of = np.any([np.char.startswith(name, k) for k in TRUNK], 0)
    V, T = G["stand"], G["tri"]
    T = T[of[T].all(1)]
    c = V[T].mean(1)
    here = T[(c[:, 0] < 4) & (c[:, 1] > 98)]
    a, b, c = (V[here[:, i]] for i in range(3))
    n = np.cross(b - a, c - a)
    area = np.linalg.norm(n, axis=1) / 2
    out = (np.stack([G["stand_n"][here[:, i]] for i in range(3)]).mean(0) * n).sum(1)
    n = unit(n) * np.sign(out)[:, None]
    k = np.repeat(np.arange(len(here)), np.maximum((area / near ** 2).astype(int), 3))
    r = np.random.default_rng(1).random((len(k), 2))
    r = np.where(r.sum(1, keepdims=True) > 1, 1 - r, r)
    P, N = a[k] + r[:, :1] * (b - a)[k] + r[:, 1:] * (c - a)[k], n[k]
    free = cast(P + N * 0.02, N, V, T, 3.0) >= 2.99                  # nothing of the coat over it
    return P[free], N[free]


class Skin:
    def __init__(self, G):
        self.P, self.N = skin(G)
        self.tree = cKDTree(self.P)

    def out(self, X, k=12):
        """How far X lies outside and which way is out, evened over a few points."""
        d, i = self.tree.query(X, k=k)
        w = 1 / (d + 0.05) ** 2
        w /= w.sum(1, keepdims=True)
        n = unit((self.N[i] * w[..., None]).sum(1))
        return ((X - (self.P[i] * w[..., None]).sum(1)) * n).sum(1), n


def chain(S, way, length, high, rounds=700):
    """A cord along the points `way` (first guess), `length` cm long, whose middle stays `high` over the cloth."""
    n = max(int(length / 0.9), 12)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))]
    X = np.stack([np.interp(np.linspace(0, s[-1], n), s, way[:, i]) for i in range(3)], 1)
    a, b, step, was = X[0].copy(), X[-1].copy(), length / (n - 1), X.copy()
    for k in range(rounds):
        X, was = X + 0.94 * (X - was) + [0, -0.012, 0], X
        for _ in range(12):
            for odd in (0, 1):
                d = X[1 + odd::2] - X[odd:-1:2]
                m = np.linalg.norm(d, axis=1, keepdims=True)
                d *= (m - step) / np.maximum(m, 1e-6) / 2
                X[odd:-1:2] += d
                X[1 + odd::2] -= d
            X[0], X[-1] = a, b
        X[1:-1] += 0.12 * ((X[:-2] + X[2:]) / 2 - X[1:-1])           # stiff
        far, n_ = S.out(X)
        X[1:-1] += (n_ * (np.maximum(high - far, 0) - 0.05 * np.maximum(far - high, 0))[:, None])[1:-1]
    X[1:-1] = gaussian_filter1d(X, 0.8, axis=0, mode="nearest")[1:-1]
    return X


def dense(X, step=0.1):
    from scipy.interpolate import CubicSpline
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    f = CubicSpline(s, X)
    t = np.linspace(0, s[-1], int(s[-1] / step) + 1)
    return f(t), t


def on(S, x, y, z, up, high):
    """The place `high` over the cloth nearest to (x, y, z), looked for along `up`."""
    X = np.array([[x, y, z]], float)
    for _ in range(30):
        far, n = S.out(X)
        X += np.asarray(up, float) * (high - far)[:, None] * 0.7
    return X[0]


def cords(S):
    """name: (middle line, half its width, half its height). a and c are plaited, b1 and b2 plain, d1 and d2 carry the tips."""
    meet = on(S, *MEET, -18, (0, 0, -1), 0.85)
    front = lambda x: on(S, x, 143.3, -7.4, (0, 0, -1), 0.15)        # noqa: E731
    back = lambda x: on(S, x, 144.0, 0.0, (0, 0.3, 1), 0.15)         # noqa: E731
    arc = lambda a, b, low: np.array([a, (a * 2 + b) / 3 + [0, low, -2], (a + b * 2) / 3 + [0, low, -2], b])      # noqa: E731
    out = {}
    for k, a, length, w, h in (("a", front(-16.4), 29.6, 1.02, 0.60), ("b1", front(-14.6), 25.4, 0.37, 0.37), ("b2", front(-18.2), 38.0, 0.37, 0.37)):
        out[k] = chain(S, arc(a, meet, -4.0), length, h), w, h
    way = np.array([back(-16.2), [-15.5, 137, 6], [-15, 129, 9], [-16.5, 120, 5], [-17.5, 116, -3], [-14, 113, -13], [-8, 114, -18], meet])
    out["c"] = chain(S, way, 65.0, 0.60), 1.02, 0.60
    return out
