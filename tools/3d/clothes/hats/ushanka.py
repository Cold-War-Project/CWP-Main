"""The shape of the ushanka: a cloth crown, on it a front flap and the ear flaps, which run round the back as one piece, are turned up
and tied together on top. All flaps are pads of fur with round edges.

Real centimetres in the hat's own frame, as in blocked.py: x to the wearer's left, y up, z to the back, angles from the front.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, grey_closing, map_coordinates
from scipy.spatial import cKDTree

from blocked import TURN, Piece, around, soft, unit

WIDE, LONG, HIGH = 9.45, 10.7, 12.5                                  # the cloth crown: half its width and length, its height
FOOT = (0.30, -0.35, -0.10)                                          # height of its lower edge: front, side, back
ROUND, OVAL = 3.0, 2.25                                              # how square it is seen from the side and from above
THICK = 1.65                                                         # the pads of fur
TAPE = (0.35, -2.6)                                                  # where the knot sits on the top: x, z


class Noise:
    """Smooth random functions of a place, the same for every run."""

    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)

    def __call__(self, P, size, n=28):
        out = np.zeros(np.shape(P)[:-1])
        for _ in range(n):
            out += np.sin(np.asarray(P, float) @ (self.rng.normal(size=3) * 2.2 / size) + self.rng.uniform(0, TURN))
        return out / np.sqrt(n / 2)


# ---------------------------------------------------------------- the crown the flaps lie on
def _level(P):
    x, y, z = np.abs(P[..., 0]) / WIDE, np.maximum(P[..., 1], 0) / HIGH, np.abs(P[..., 2]) / LONG
    return ((x ** OVAL + z ** OVAL) ** (ROUND / OVAL) + y ** ROUND) ** (1 / ROUND)


def body(P):
    """Moves points to the surface of the crown along its own slope; returns them and which way is out."""
    P, e = np.array(P, float), 1e-3
    g = None
    for _ in range(5):
        f = _level(P)
        g = np.stack([(_level(P + d) - _level(P - d)) / (2 * e) for d in np.eye(3) * e], -1)
        P = P - ((f - 1) / np.maximum((g * g).sum(-1), 1e-9))[..., None] * g
    return P, unit(g)


def foot(t):
    k = (np.abs(np.sin(t)) ** OVAL + np.abs(np.cos(t)) ** OVAL) ** (-1 / OVAL)
    return np.stack([WIDE * k * np.sin(t), around(FOOT)(t), -LONG * k * np.cos(t)], -1)


def pillow(d, r, thick):
    """Height of a pad at the distance d from its outline, its edge a quarter circle."""
    return thick * np.sqrt(np.maximum(1 - np.clip(1 - np.asarray(d) / r, 0, 1) ** 2, 0))


# ---------------------------------------------------------------- ear flaps and back
def meridian(t, rows=200):
    """For each angle the way from the foot up the crown to the middle line of its top, evenly spaced; and its length."""
    F = foot(t)
    side = np.abs(((t + np.pi) % TURN) - np.pi)
    to = np.stack([0 * t, np.full(t.shape, HIGH), -4.7 + 9.0 * soft(np.radians(40), np.pi, side)], -1)
    a = np.linspace(0, np.pi / 2, rows)[:, None]
    c, s = np.cos(a) ** (2 / ROUND), np.sin(a) ** (2 / ROUND)
    P = np.stack([to[:, 0] + (F[:, 0] - to[:, 0]) * c, F[:, 1] + (to[:, 1] - F[:, 1]) * s, to[:, 2] + (F[:, 2] - to[:, 2]) * c], -1)
    keep = P[..., 1:2].copy()
    P, _ = body(P)
    P[..., 1:2] = np.where(keep < 0.3, keep, P[..., 1:2])
    d = np.r_[np.zeros((1, len(t))), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1), 0)]
    q = np.linspace(0, 1, rows)
    return np.stack([np.stack([np.interp(q * d[-1, j], d[:, j], P[:, j, i]) for i in range(3)], -1) for j in range(len(t))], 1), d[-1]


def reach(side, full):
    """How far up each angle the flap goes: to the middle of the top where it is tied, lower at the back and beside the front flap."""
    up = soft(np.radians(47), np.radians(74), side) * soft(np.radians(150), np.radians(118), side)
    low = 8.6 + 1.0 * soft(np.radians(100), np.pi, side)
    return low + (full - 0.05 - low) * up


def flaps(noise, rows=110, cols=420):
    t = np.radians(np.linspace(32, 328, cols + 1))                  # they begin under the front flap
    side = np.minimum(t, TURN - t)
    M, full = meridian(t)
    F = foot(t)
    x = np.r_[0, np.cumsum(np.linalg.norm(np.diff(F, axis=0), axis=1))]
    L = reach(side, full)
    k = np.linspace(0, 1, rows + 1)
    r = (0.5 - 0.5 * np.cos(np.pi * k)) * 0.75 + 0.25 * k           # closer together at the edges, which are round
    l = r[:, None] * L
    q = np.clip(l / full, 0, 1) * (len(M) - 1)
    i, f = np.minimum(q.astype(int), len(M) - 2), (q - np.minimum(q.astype(int), len(M) - 2))[..., None]
    j = np.arange(cols + 1)[None]
    S = M[i, j] * (1 - f) + M[i + 1, j] * f
    _, n = body(np.where(S[..., 1:2] < 0.3, S * [1, 0, 1] + [0, 0.3, 0], S))
    flat = np.stack([np.broadcast_to(x, l.shape), l], -1)
    low, high = np.stack([x, 0 * x], -1), np.stack([x, L], -1)
    dl, dh = l, cKDTree(np.stack([np.interp(np.linspace(0, x[-1], 6000), x, high[:, i]) for i in (0, 1)], -1)).query(flat)[0]
    e = np.hypot(np.clip(1 - dl / 1.7, 0, 1), np.clip(1 - dh / 1.5, 0, 1))
    thick = 0.55 + (THICK - 0.55) * soft(np.radians(46), np.radians(66), side)
    h = thick * np.sqrt(np.maximum(1 - np.minimum(e, 1) ** 2, 0))
    P = S + n * (0.10 + h * (1 + 0.10 * noise(S, 4.5) + 0.02 * noise(S, 1.8)))[..., None]
    back = [S[-1] + n[-1] * (0.10 - 0.5 * a) + (M[np.clip((q[-1] - 6 * a).astype(int), 0, len(M) - 1), j[0]] - S[-1]) for a in (0.5, 1.0)]
    P = np.concatenate([P, np.stack(back)])
    way = np.r_[np.zeros((1, cols + 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1), 0)]
    return Piece("flaps", "fur", P, closed=False, axis=4.0), np.stack([np.broadcast_to(x, way.shape), way], -1)


# ---------------------------------------------------------------- front flap
def front(noise, rings=70, spokes=300):
    """A rounded oblong pad that stands a little off the crown."""
    t = np.linspace(0, TURN, spokes + 1)
    m, a, b0, b = 3.2, 10.3, 4.65, 5.10
    c, s = np.sin(t), -np.cos(t)
    k = (np.abs(c) ** m + np.abs(s) ** m) ** (-1 / m)
    O = np.stack([a * k * c * (1 + 0.03 * s), b0 + b * k * s + 0.25 * c], -1)      # hand-made: one corner stands higher
    mid = np.array([0, b0])
    rho = 1 - (1 - np.linspace(0, 1, rings + 1)) ** 1.8
    flat = mid + rho[:, None, None] * (O - mid)
    d = cKDTree(O).query(flat)[0]
    h = pillow(d, 1.9, 1.40) + 0.35 * (1 - rho[:, None] ** 2)            # swollen in the middle
    tt = np.radians(np.linspace(-75, 75, 601))
    w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(foot(tt), axis=0), axis=1))]
    w -= np.interp(0, tt, w)

    def sheet(f):
        g = np.interp(f[..., 0], w, tt)
        F, y = foot(g), f[..., 1]
        out = unit(np.stack([np.sin(g) / WIDE, 0 * g, -np.cos(g) / LONG], -1))
        lean = 0.55 + 0.07 * y - 0.0200 * np.maximum(y, 0) ** 2.05     # upright below, then leaning to the crown
        return F + out * lean[..., None] + np.stack([0 * y, y, 0 * y], -1), unit(out + [0, 0.10, 0] + np.stack([0 * y, 0.5 * soft(5, 11, y), 0 * y], -1))

    S, n = sheet(flat)
    P = S + n * (h * (1 + 0.10 * noise(S, 4.5) + 0.02 * noise(S, 1.8)))[..., None]
    back = []
    for q in np.linspace(0, 1, 9)[1:]:                               # round the edge and in behind it
        B, nb = sheet(mid + (1 - 0.13 * q) * (O - mid))
        back.append(B - nb * 1.3 * np.sin(q * np.pi / 2))
    P[0] = P[0].mean(0)
    P = np.concatenate([P, np.stack(back)])
    way = np.r_[np.zeros((1, spokes + 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1), 0)]
    out = Piece("front", "fur", P, axis=4.0)
    ray = unit(O - mid)

    def place(f):
        """Row and column of a flat place."""
        c = np.interp(np.arctan2(f[:, 0], -f[:, 1]) % TURN, np.unwrap(np.arctan2(ray[:, 0], -ray[:, 1])) % (TURN + 1e-9), np.arange(spokes + 1), period=None)
        i = np.minimum(c.astype(int), spokes - 1)
        k = (c - i)[:, None]
        w = way[:, i].T * (1 - k) + way[:, i + 1].T * k
        d = np.linalg.norm(f, axis=1)
        j = np.clip((w < d[:, None]).sum(1) - 1, 0, len(way) - 2)
        a, b = w[np.arange(len(f)), j], w[np.arange(len(f)), j + 1]
        return np.clip(j + (d - a) / np.maximum(b - a, 1e-9), 0, len(way) - 1), c

    out.place = place
    return out, ray * way[..., None]


# ---------------------------------------------------------------- crown, lining, tape
def top(noise, rows=60, cols=288):
    """What shows of the crown between the flaps: short fur too."""
    t = np.linspace(0, TURN, cols + 1)
    a = np.linspace(np.radians(13), np.pi / 2, rows + 1)[:, None]
    F = foot(t)
    c, s = np.cos(a) ** (2 / ROUND), np.sin(a) ** (2 / ROUND)
    S, n = body(np.stack([F[:, 0] * c, HIGH * s + 0 * F[:, 0], F[:, 2] * c], -1))
    P = S + n * (0.55 + 0.07 * noise(S, 3.0))[..., None]
    P[-1] = P[-1].mean(0)
    P[:, -1] = P[:, 0]
    return Piece("top", "fur", P, axis=4.0)


def lining(cols=288):
    """From under the pads round the lower edge and up inside, then in to the head so that no light shows between them."""
    t = np.linspace(0, TURN, cols + 1)
    F = foot(t)
    k = np.array([(-0.12, 0.45), (-0.02, 0.10), (0.20, -0.06), (0.55, 0.05), (0.78, 0.5), (0.90, 1.6), (1.05, 2.8), (1.8, 3.2), (2.9, 3.3)])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(k, axis=0), axis=1))]
    k = PchipInterpolator(d, k)(np.linspace(0, d[-1], 33))
    P = np.stack([F * [1 - x / WIDE, 1, 1 - x / LONG] + [0, y, 0] for x, y in k])
    return Piece("lining", "lining", P, inwards=True)


def fur_top(tris, step=0.05):
    """How high the fur stands at a place of the top (x, z), as a soft tape feels it: it hangs over the groove between the flaps."""
    lo, size = np.array([-4.6, -6.6]), (184, 150)
    H = np.full(size, -9.0)
    for T in tris:
        q = (T[:, [0, 2]] - lo) / step
        a, b = np.maximum(np.floor(q.min(0)).astype(int), 0), np.minimum(np.ceil(q.max(0)).astype(int) + 1, size)
        D = np.stack([q[1] - q[0], q[2] - q[0]], -1)
        if (a >= b).any() or abs(np.linalg.det(D)) < 1e-9:
            continue
        g = np.stack(np.meshgrid(np.arange(a[0], b[0]), np.arange(a[1], b[1]), indexing="ij"), -1)
        k = (g - q[0]) @ np.linalg.inv(D).T
        y = np.where((k.min(-1) > -1e-6) & (k.sum(-1) < 1 + 1e-6), T[0, 1] + k @ (T[1:, 1] - T[0, 1]), -9.0)
        H[a[0] : b[0], a[1] : b[1]] = np.maximum(H[a[0] : b[0], a[1] : b[1]], y)
    r = np.arange(-4, 5)
    H = np.maximum(H, gaussian_filter(grey_closing(H, footprint=np.add.outer(r * r, r * r) <= 16), 4))
    return lambda x, z: map_coordinates(H, [(x - lo[0]) / step, (z - lo[1]) / step], order=1, mode="nearest")


def tape(under):
    """The flat tape that holds the ear flaps together: a knot in the groove between them and two ends that lie on their edges.
    under: the pieces it lies on."""
    tris = []
    for q in under:                                                  # only what is up there and looks up
        P, ok = q.P[::2, ::2], (q.P[..., 1] > 9)[::2, ::2]
        for T in ((P[:-1, :-1], P[1:, :-1], P[1:, 1:]), (P[:-1, :-1], P[1:, 1:], P[:-1, 1:])):
            tris.append(np.stack(T, -2)[ok[:-1, :-1] & ok[1:, 1:]])
    top, (x0, z0) = fur_top(np.concatenate(tris)), TAPE
    u, out = np.linspace(0, 1, 13), []
    for way, long, turned in ((1, 2.5, -0.45), (-1, 2.1, 0.30)):
        d = np.array([way * np.cos(turned), 0, np.sin(turned)])
        across = np.array([-d[2], 0, d[0]]) * way
        half = 0.40 * (0.55 + 0.45 * soft(0, 0.35, u))
        P = np.array([x0, 0, z0]) + d * (u * long)[:, None] + across * (half * np.linspace(-1, 1, 7)[:, None])[..., None]
        out.append((P, 0.07 + 0.10 * soft(0.45, 0.1, u) + 0 * P[..., 1]))
    a, b = np.meshgrid(np.linspace(-1, 1, 13), np.linspace(-1, 1, 13), indexing="ij")
    P = np.stack([x0 + 0.50 * b, 0 * a, z0 + 0.46 * a], -1)
    out.append((P, 1.28 * np.sqrt(np.clip((1 - np.abs(a) ** 4) * (1 - np.abs(b) ** 4), 0, 1)) - 0.90))      # its sides fill the groove
    for name, (P, over) in zip(("end1", "end2", "tie"), out):
        P[..., 1] = top(P[..., 0], P[..., 2]) + over
        q = Piece(name, "tape", P, closed=False, up=1)
        q.over = over                                                # fur.settled() needs it
        yield q


def pieces(seed=6):
    """front and flaps carry their own flat places (.flat, cm)."""
    noise = Noise(seed)
    f, f_flat = front(noise)
    e, e_flat = flaps(noise)
    f.flat, e.flat = f_flat, e_flat
    t = top(noise)
    return [f, e, t, lining(), *tape((e, t))]


def shell(cols=288, rows=120):
    """For seat.py: the crown under the fur, from its foot up, and the lower side of the pads."""
    t = np.linspace(0, TURN, cols + 1)
    a = np.linspace(0, np.pi / 2, rows + 1)[:, None]
    F = foot(t)
    c, s = np.cos(a) ** (2 / ROUND), np.sin(a) ** (2 / ROUND)
    P, n = body(np.stack([F[:, 0] * c, HIGH * s + 0 * F[:, 0], F[:, 2] * c], -1))
    P[0] = F
    P = P + n * 0.5
    P[-1] = P[-1].mean(0)
    P[:, -1] = P[:, 0]
    under = np.stack([F * [1 + x / WIDE, 1, 1 + x / LONG] - [0, 0.2, 0] for x in np.linspace(0.5, 1.7, 7)])
    return Piece("crown", "fur", P, axis=4.0), Piece("under", "fur", under, up=-1)
