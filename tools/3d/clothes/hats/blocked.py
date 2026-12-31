"""The shape of a blocked hat (felt or straw): crown, dents, brim, bound edge, ribbon with bow, sweatband.

Everything is drawn in real centimetres in the hat's own frame: x to the wearer's left, y up from the line where crown and
brim meet, z to the back. An angle runs round the hat: 0 in front, a quarter turn at the wearer's left. A Hat holds only
numbers; pieces() turns them into fine grids of points, from which both the game's mesh and its normal map are taken.
"""
from dataclasses import dataclass

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates

TURN = 2 * np.pi
FINE = 288                                                           # columns of a fine grid, once round


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def soft(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def around(v):
    """A smooth function of the angle, the same on both sides: v are its values at equal steps from the front to the back."""
    v = np.atleast_1d(np.asarray(v, float))
    n = len(v) - 1
    c = np.linalg.solve(np.cos(np.outer(np.linspace(0, np.pi, n + 1), np.arange(n + 1))), v) if n else v
    return lambda t: sum(k * np.cos(i * np.asarray(t)) for i, k in enumerate(c))


@dataclass
class Hat:
    long: float = 10.30                                              # half the length and width of the crown at its foot, outside
    wide: float = 8.68
    high: tuple = (11.0, 11.4, 10.8)                                 # height of the crown in front, in the middle, behind
    lean: tuple = (1.2, 1.0, 1.5)                                    # how far its wall leans in up to the top: front, side, back
    box: float = 4.0                                                 # its section: 2 = a dome, 6 = steep sides and a clear edge at the top; or three: front, side, back
    taper: float = 0.0                                               # share by which the top is narrower at the front
    dent: tuple = (3.0, 4.0)                                         # the dent along the middle: depth and half its width
    dent_z: tuple = (-7.0, 1.0, 4.5, 8.5)                            # along it: begins to deepen, is whole, begins to end, is gone
    dent_ends: tuple = (0.2, 0.0)                                    # share of its depth at the front edge and at the back edge of the top
    pinch: tuple = ()                                                # the two hollows in front: depth, x, y, z, size along, size up
    brim: tuple = (5.8, 5.6, 5.4, 5.5, 5.6)                          # width in front, at 45, 90, 135 degrees, behind
    foot: tuple = (0.0, 0.0, 0.0)                                    # height of the line crown and brim share: front, side, back
    start: tuple = (0, 2, 5, 5, 4)                                   # slope of the brim in degrees where it leaves the crown (up +) ...
    end: tuple = (-16, -6, 18, 34, 38)                               # ... and at its edge
    curl: float = 0.2                                                # where along it the bend begins (0 = at the crown)
    curve: float = 1.35                                              # how the bend grows (1 = evenly, as a rolled edge does)
    thick: float = 0.22
    bound: float = 0.0                                               # width of the ribbon that binds the edge, 0 = a cut edge
    band: float = 4.0                                                # height of the ribbon round the crown
    pleats: int = 0                                                  # folds that run round it (a cloth band)
    bow: tuple = (97.0, 3.4, 3.2, "tail")                            # angle of its knot in degrees, length of the wing in front of it and of what is behind it
                                                                     # ("loop": half the width of the loop, and how much wider it is at its ends)
    lift: tuple = ()                                                 # where one takes it to put it on the brim stands higher: angle in degrees, by how much near the crown,
                                                                     # half its reach in degrees, share left at the edge
    wave: float = 0.08                                               # by how much a hat shaped by hand is out of true (cm)
    seed: int = 1


# ---------------------------------------------------------------- a fine grid with everything the rest needs to know
class Piece:
    """P (rows, columns, 3) with the side one sees turned to the normals n. closed: the columns run round (the first is repeated as
    the last). kind: its material. Which side is outside: up (+1 or -1), or away from the hat's middle axis, or from the point at height
    `axis` on it; inwards turns that round. like: the normals its first row should have, for a sheet that goes round an edge."""

    def __init__(self, name, kind, P, closed=True, up=None, axis=None, inwards=False, like=None):
        self.name, self.kind, self.P, self.closed = name, kind, np.asarray(P, float), closed
        n = self.normals()
        if like is not None:
            s = np.sign((n[1] * like).sum())
        elif up is not None:
            s = np.sign(n[..., 1].sum()) * up
        else:
            m = np.array([0, 0 if axis is None else axis, 0])
            s = np.sign(((self.P - m) * n * ([1, 0, 1] if axis is None else [1, 1, 1])).sum()) * (-1 if inwards else 1)
        self.n = n * (s or 1)

    def normals(self):
        P = self.P
        if self.closed:
            Q = np.concatenate([P[:, -4:-1], P, P[:, 1:4]], 1)
            u, v = np.gradient(Q, axis=1)[:, 3:-3], np.gradient(P, axis=0)
        else:
            u, v = np.gradient(P, axis=1), np.gradient(P, axis=0)
        n = np.cross(v, u)
        bad = np.linalg.norm(n, axis=-1) < 1e-10
        n = unit(n)
        for i in np.nonzero(bad.all(1))[0]:                          # the middle of a crown, where all columns meet
            n[i] = unit(n[i - 1 if i else 1][:-1].mean(0))
        return n


# ---------------------------------------------------------------- crown
def oval(h, t):
    """The foot of the crown (…, 2: x, z). A head is a little fuller behind than an ellipse, and so is a hat."""
    s, c = np.sin(t), np.cos(t)
    full = 1 + 0.034 * np.cos(2 * (np.abs(((np.asarray(t) + np.pi) % TURN) - np.pi) - np.radians(135))) * (np.cos(t) < 0)
    return np.stack([h.wide * s * full, -h.long * c * full], -1)


def crown(h, rows=170, cols=FINE):
    """The blocked crown from the foot (first row) to the middle of its top (last row)."""
    t = np.linspace(0, TURN, cols + 1)
    lean, o, box = around(h.lean)(t), oval(h, t), around(h.box)(t)
    r = np.linalg.norm(o, axis=-1)

    def surface(a):
        """a: 0 at the foot, a quarter turn at the top; one row for each."""
        c, s = np.cos(a)[:, None] ** (2 / box), np.sin(a)[:, None] ** (2 / box)
        k = c * (1 - s ** 1.15 * lean / r)
        x, z = o[:, 0] * k, o[:, 1] * k
        x = x * (1 - h.taper * soft(1.0, -h.long, z) * soft(0.1, 1.0, s))
        q = z / h.long
        high = h.high[1] + np.where(q < 0, h.high[0] - h.high[1], h.high[2] - h.high[1]) * q ** 2
        foot = around(h.foot)(t)
        return np.stack([x, foot + (high - foot) * s, z], -1)

    a = np.linspace(0, 1, 1200)
    a = (a - 0.12 * np.sin(4 * np.pi * a) / (4 * np.pi)) * np.pi / 2
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(surface(a), axis=0), axis=-1).mean(1))]
    P = surface(np.interp(np.linspace(0, d[-1], rows + 1), d, a))
    P[-1] = P[-1].mean(0)
    P = by_hand(h, dented(h, P))
    P[:, -1] = P[:, 0]
    return P


def dented(h, P):
    """Pushes the dents in, as a hand does it: the felt gives way and rises a little beside them."""
    P = P.copy()
    top = h.high[1]
    if h.dent[0]:
        x, y, z = P[..., 0], P[..., 1], P[..., 2]
        (deep, half), (a, b, c, d), (e0, e1) = h.dent, h.dent_z, h.dent_ends
        k = (e0 + (1 - e0) * soft(a, b, z)) * (e1 + (1 - e1) * soft(d, c, z)) * soft(0.45 * top, 0.88 * top, y)
        w = half * (0.80 + 0.20 * soft(a, c, z))                     # narrower in front
        q = np.abs(x) / w
        trough = np.where(q < 1, np.cos(np.minimum(q, 1) * np.pi / 2) ** 1.6, 0)
        P[..., 1] = y - deep * k * trough + 0.09 * deep * k * np.exp(-(((q - 1.10) / 0.33) ** 2))
    if h.pinch:
        deep, px, py, pz, along, up = h.pinch
        for side in (1, -1):
            way = unit(np.array([-side * 0.90, -0.10, 0.36]))        # towards the middle and a little back
            across = unit(np.array([side * 0.36, 0.0, 0.90]))        # along the wall
            q = P - [side * px, py, pz]
            u, v, w = q @ across, q[..., 1], q @ way
            r = ((u + 0.30 * v) / along) ** 2 + (v / up) ** 2 + (w / 4.5) ** 2     # it leans back as it goes down
            P = P + (deep * np.exp(-r))[..., None] * way
    return P


def by_hand(h, P):
    """Long shallow waves of about a millimetre: nothing shaped by hand and worn is quite true. The foot stays as it is."""
    rng = np.random.default_rng(h.seed)
    k = h.wave * soft(0.5, 5.0, P[..., 1])
    for _ in range(5):
        f, w = rng.normal(size=3) * 0.32, unit(rng.normal(size=3))
        P = P + (k * 0.55 * np.sin(P @ f + rng.uniform(0, TURN)))[..., None] * w
    return P


# ---------------------------------------------------------------- brim
def brim(h, rows=80, cols=FINE):
    """The top side of the brim from the crown's foot (first row) to its edge, laid out by its slope: so it is as wide as the felt it
    is cut from, however it is curled."""
    t = np.linspace(0, TURN, cols + 1)
    rng = np.random.default_rng(h.seed)
    f = lambda k, much: sum(much * rng.normal() / i * np.cos(i * t + rng.uniform(0, TURN)) for i in range(1, k))
    wide = around(h.brim)(t) + f(4, 0.4 * h.wave)
    a, b = np.radians(around(h.start)(t)), np.radians(around(h.end)(t)) + f(5, 0.12 * h.wave)
    s = np.linspace(0, 1, rows + 1)[:, None]
    slope = a + (b - a) * np.clip((s - h.curl) / (1 - h.curl), 0, 1) ** h.curve
    ds, mid = wide / rows, (slope[1:] + slope[:-1]) / 2
    r, y = (np.r_[np.zeros((1, cols + 1)), np.cumsum(g(mid) * ds, 0)] for g in (np.cos, np.sin))
    if h.lift:                                                       # also makes room for a tuft of vanilla's male_hair_european_03
        at, much, reach, edge = h.lift
        x = np.linspace(0, 1.6, 50)
        rise = x, (soft(-0.8, 1.6, x) - soft(-0.8, 1.6, 0)) / (1 - soft(-0.8, 1.6, 0))      # at once, and level again after 1.6 cm
        y = y + much * np.exp(-(((np.degrees(t) - at + 180) % 360 - 180) / reach) ** 2) * np.interp(r, *rise) * (1 - (1 - edge) * soft(0.3, 1.0, s))
        flat = np.cos(mid) * ds                                      # as wide as before; a rolled edge goes back the way it came
        r = np.r_[r[:1], np.cumsum(np.sign(flat) * np.sqrt(np.clip(ds ** 2 - np.diff(y, axis=0) ** 2, np.minimum(0.1 * ds ** 2, flat ** 2), None)), 0)]
    y = y + around(h.foot)(t) + s * f(4, h.wave)
    o = oval(h, t)
    out = unit(np.stack([np.sin(t) / h.wide, -np.cos(t) / h.long], -1))      # straight out of the oval
    P = np.stack([o[:, 0] + out[:, 0] * r, y, o[:, 1] + out[:, 1] * r], -1)
    P[:, -1] = P[:, 0]
    return P


def layer(P, up, gap):
    """A second sheet `gap` from a grid, on the side that looks up (or down) at its foot."""
    q = Piece("", "", P, up=1)
    s = np.sign(q.n[0, :, 1].sum()) * up
    return P + s * q.n * np.asarray(gap)[..., None]


def section(P, L, bulge):
    """The cut edge between the last rows of two sheets, rounded: rows from the first one's to the second one's."""
    a, b = P[-1], L[-1]
    out = unit(P[-1] - P[-3])
    v = np.linspace(0, np.pi, 9)[:, None, None]
    return a * (1 + np.cos(v)) / 2 + b * (1 - np.cos(v)) / 2 + out * bulge * np.sin(v)


# ---------------------------------------------------------------- what lies on the crown
class Wall:
    """The side of a crown C (a grid from its foot up) as places by angle and height above the foot."""

    def __init__(self, C, up, rows=48):
        self.up, half = up, C[: int(len(C) * 0.6)]
        y = half[..., 1] - C[:1, :, 1]
        lines = np.linspace(0, up, rows + 1)
        self.P = np.stack([np.stack([np.interp(lines, np.maximum.accumulate(y[:, j]), half[:, j, i]) for i in range(3)], -1) for j in range(C.shape[1])], 1)
        self.n = unit(Piece("", "", self.P).n * [1, 0.5, 1])         # what lies on it stands up straighter than the felt does
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.P[0], axis=0), axis=-1))]
        self.long, self.d, self.t = d[-1], d, np.linspace(0, TURN, C.shape[1])

    def at(self, t, y, gap=0.0):
        """Points `gap` before the wall at angles t and heights y."""
        t, y, gap = np.broadcast_arrays(np.asarray(t, float), np.asarray(y, float), np.asarray(gap, float))
        c, r = (t / TURN % 1) * (self.P.shape[1] - 1), np.clip(y / self.up * (len(self.P) - 1), 0, len(self.P) - 1)
        pick = lambda A: np.stack([map_coordinates(A[..., i], [r, c], order=1, mode="nearest") for i in range(3)], -1)
        return pick(self.P) + unit(pick(self.n)) * gap[..., None]

    def along(self, t0, s):
        """Angles of the places s cm along the foot from the angle t0."""
        return np.interp((np.interp(t0 % TURN, self.t, self.d) + s) % self.long, self.d, self.t)


def ribbon(h, wall, gap=0.09, rows=40):
    """A strip round the foot of the crown, a little before the felt; its edges turn in to it. Pleats: a cloth folded lengthwise."""
    v = np.linspace(0, 1, rows + 1)[:, None]
    out = gap + 0.04 * np.sin(v * np.pi)
    if h.pleats:                                                     # each fold laps over the one below it
        f = v * h.pleats
        out = 0.12 + 0.17 * (1 - (f - np.floor(f - 1e-9)) ** 1.6) + 0.03 * np.sin(v * np.pi)
    return wall.at(wall.t[None], v * h.band, out + 0 * wall.t)


def bow(h, wall, rows=20, cols=36):
    """The flat bow over the ribbon's join: a folded wing in front of the knot, behind it another one or the ribbon's end, cut to a notch.
    A cloth band ("loop") has only a strip of the same cloth wound once round it, slanting and in folds."""
    mid, (front, back, kind) = np.radians(h.bow[0]), h.bow[1:]
    if kind == "loop":
        v, s, half = np.linspace(-1, 1, rows + 1)[:, None], np.linspace(-1, 1, 17)[None], h.band / 2
        rim = np.clip(1 - np.abs(s) ** 3.5, 0, 1) * np.clip(1 - np.abs(v) ** 12, 0, 1)
        g = np.where(rim < 1e-3, 0.08, 0.24 + 0.32 * np.sqrt(rim) + 0.050 * np.cos(s * 7.6 + 0.8 * v) * (1 - 0.5 * np.abs(v)))
        wide = (front + back * v ** 2) * (1 - 0.10 * np.abs(v) ** 9)      # round at its corners
        return {"knot": wall.at(wall.along(mid, s * wide - 0.30 * v), half + v * half * (1.03 - 0.04 * np.abs(s) ** 5), g)}
    v, half, out = np.linspace(-1, 1, rows + 1)[:, None], h.band / 2, []
    for way, long in ((-1, front), (1, back)):
        tail = way > 0 and kind == "tail"
        s = np.linspace(0, 1, cols + 1)[None]
        end = long * (1 - (0.30 * (1 - np.abs(v)) if tail else 0.05 * np.abs(v) ** 6))
        fan = 0.42 + (0.54 if tail else 0.46) * soft(-0.15, 0.80, s)
        y = half + v * half * fan * 0.97 + (0.04 * half + 0.10 * half * s ** 1.5 if tail else 0)
        swell = (0.17 if tail else 0.30) * np.sin(np.pi * s ** 0.62) ** 0.9 * (1 - 0.45 * v ** 2)      # fullest beside the knot
        crease = 0.035 * np.exp(-(((s - 0.10) / 0.28) ** 2)) * np.cos(v * 9.0)                         # they run out from the knot
        rim = np.clip(np.minimum(1 - np.abs(v), 1 - s) / 0.10, 0, 1)
        g = 0.13 + (0.10 + swell + crease) * np.sqrt(rim)
        out.append(wall.at(wall.along(mid, way * s * end), y, np.where(rim < 1e-3, 0.05, g)))
    v, s = np.linspace(-1, 1, rows + 1)[:, None], np.linspace(-1, 1, 17)[None]
    g = 0.10 + 0.46 * np.sqrt(np.clip(1 - np.abs(s) ** 3.2, 0, 1) * np.clip(1 - np.abs(v) ** 7, 0, 1)) - 0.03 * np.cos(s * 9)
    g = np.where((np.abs(v) > 0.999) | (np.abs(s) > 0.999), 0.08, g)
    return {"wing": out[0], "tail": out[1], "knot": wall.at(wall.along(mid, s * 0.58), half + v * half * 0.52, g)}


def leaning(n, much=1.0):
    """Normals (rows, once round the hat, 3) of an edge, those that look straight up leant outwards. The game's second light stands behind his left
    shoulder, hardly higher than his head: seen from his right it glances off every such edge, and that is a white line, broken where it
    gets thinner than a pixel."""
    t = np.linspace(0, TURN, n.shape[1])
    return unit(n + much * soft(0.35, 0.95, n[..., 1:2]) * np.stack([np.sin(t), 0 * t, -np.cos(t)], -1))


def sweatband(h, U):
    """The leather inside, seen from below: down round the opening and up into the hat, and then in to the head, so that no light shows
    between hat and head."""
    f = U[0] - [0, h.thick, 0]
    ring = lambda k, y: f * [1 - k / h.wide, 1, 1 - k / h.long] + [0, y, 0]
    k = np.array([(0.02, 0.0), (0.10, -0.05), (0.22, 0.03), (0.30, 0.45), (0.36, 1.2), (0.55, 1.75), (1.2, 2.0), (2.1, 2.1)])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(k, axis=0), axis=1))]
    return np.stack([ring(*x) for x in PchipInterpolator(d, k)(np.linspace(0, d[-1], 31))])


def bound_from(h, U):
    """The row of the brim where the ribbon round its edge begins; there it lies flat on the felt, on both sides."""
    w = np.linalg.norm(np.diff(U, axis=0), axis=-1).sum(0).mean()
    return int(np.searchsorted(np.linspace(0, w, len(U)), w - h.bound))


def pieces(h):
    """All parts of a hat, each a fine grid."""
    C, U = crown(h), brim(h)
    wall = Wall(C, h.band + 1.0)
    L = layer(U, -1, np.full(U.shape[:2], h.thick))
    out = [Piece("crown", "felt", C, axis=4.0), Piece("brim", "felt", U, up=1), Piece("under", "felt", L, up=-1)]
    if h.bound:                                                      # a ribbon folded over the edge
        k = bound_from(h, U)
        g = np.pad(np.full((len(U) - k - 1, U.shape[1]), 0.05), ((k + 1, 0), (0, 0)))
        A, B = layer(U, 1, g)[k:], layer(U, -1, g + h.thick)[k:]
        out.append(Piece("binding", "ribbon", np.concatenate([A[:-1], section(A, B, 0.06 + h.thick / 2), B[-2::-1]]), like=out[1].n[k + 1]))
    else:
        out.append(Piece("edge", "felt", section(U, L, 0.45 * h.thick), like=out[1].n[-1]))
    out[-1].n = leaning(out[-1].n)
    lip = np.linspace(0, 1, 7)[1:, None] * [[1.0]]                   # its top edge turns in to the felt
    lip = wall.at(wall.t[None], h.band + 0.02 * np.sin(lip * np.pi), (0.13 if h.pleats else 0.09) * (1 - lip) - 0.05 * lip + 0 * wall.t)
    out.append(Piece("ribbon", "ribbon", np.concatenate([ribbon(h, wall), lip])))
    out[-1].n = leaning(out[-1].n, 2.0)
    for name, P in bow(h, wall).items():
        out.append(Piece(name, "ribbon", P, closed=False))
    out.append(Piece("sweatband", "leather", sweatband(h, U), inwards=True))
    return out


# ---------------------------------------------------------------- the three hats
HOMBURG = Hat(wide=8.76, high=(12.4, 12.4, 12.1), lean=(0.45, 0.75, 0.9), box=8.0, dent=(2.4, 4.4), dent_z=(-8.0, 0.0, 4.5, 9.2), dent_ends=(0.46, 0.42),
              brim=(5.4, 5.7, 6.0, 5.7, 5.6), foot=(-0.45, 0.45, -0.45), start=(-6, 8, 18, 8, -6), end=(100, 124, 150, 124, 100), curl=0.40, curve=1.0, thick=0.26,
              bound=1.1, band=4.9, bow=(97.0, 3.6, 3.6, "bow"), lift=(-100.0, 0.8, 45.0, 0.4), seed=3)
# In front the brim of the next two first rises a little and turns down only towards its edge: snapped down, and yet the eyes keep more light
# than under vanilla's bowler.
FEDORA = Hat(high=(12.6, 12.6, 11.3), lean=(1.2, 1.5, 1.8), box=(5.5, 3.3, 3.4), taper=0.15, dent=(2.7, 3.7), dent_z=(-7.4, -1.0, 3.2, 7.4), dent_ends=(0.25, 0.0),
             pinch=(2.3, 6.8, 9.9, -6.2, 3.6, 4.4), brim=(5.1, 5.4, 5.5, 5.6, 5.7), foot=(0.0, 0.55, -0.10), start=(21, 16, 15, 15, 12), end=(-32, 2, 44, 62, 66),
             curl=0.12, curve=1.3, band=3.6, bow=(99.0, 4.2, 3.9, "tail"), lift=(-100.0, 0.8, 45.0, 0.4), seed=5)
PANAMA = Hat(high=(12.0, 12.4, 11.8), lean=(1.1, 1.25, 2.0), box=3.3, taper=0.05, dent=(2.85, 4.2), dent_z=(-7.0, -1.8, 2.4, 7.2), dent_ends=(0.35, 0.10),
             pinch=(1.8, 7.2, 9.0, -4.6, 4.6, 3.6), brim=(5.4, 5.7, 6.0, 6.0, 6.1), foot=(-0.05, 0.65, -0.20), start=(20, 17, 17, 14, 9), end=(-15, -1, 9, 22, 27),
             curl=0.10, curve=1.2, thick=0.17, bound=0.75, band=4.0, pleats=3, bow=(100.0, 0.72, 0.20, "loop"), lift=(-100.0, 0.8, 45.0, 0.4), wave=0.10, seed=8)
