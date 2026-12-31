"""The shapes of the officers' caps: a western peaked cap, a Soviet one, a French general's kepi. Every part is a surface given by two
numbers, so that the game mesh, the texture and the close-up all come from the same function. A cap may have further versions: meshes
of their own on the same textures, in another form or with other pieces.

Positions are centimetres in the space of the game's head mesh: x to the wearer's left, y up, z to the back; `HEAD_AT` (stand.py)
puts them on the figure. A cap is thought out in its own frame, level with the lower edge of its band: x, h (up from that edge),
d (to the back). `Cap.out` tilts it onto the head.
"""
from dataclasses import dataclass, replace

import numpy as np

from stand import step
from surface import grid_normals, unit


@dataclass
class Cap:
    name: str
    key: str = ""
    cloths: tuple = ()                                               # its colourings (colours.py)
    # the band's lower edge: half width, front, back (d), its middle on the head (y, z) and by how much its front stands higher (degrees)
    half: float = 9.30
    front: float = -11.7
    back: float = 11.5
    seat: tuple = (49.3, -0.55)
    tilt: float = 7.5
    band: float = 4.4                                                # height of the band
    lean: float = 0.20                                               # how far it widens to its top
    # the rim, the widest line, where side and top are sewn together with a welt: half width, front, back, heights at front, side
    # and back, how round the outline is (2 = ellipse)
    rim: tuple = (12.6, -14.4, 13.0)
    rise: tuple = (9.1, 7.5, 7.2)
    round: float = 2.0
    stand: tuple = (0.95, 0.75, 0.80)                                # how steeply the side starts from the band: front, side, back
    roll: tuple = (0.75, 0.95, 0.85)                                 # how far it has turned upright again where it reaches the rim
    crest: tuple = (1.55, 1.45, 1.25)                                # how high the top swells over the rim before it runs level
    swell: float = 2.6                                               # within how many cm of the rim it has swollen to that; a kepi's top sinks in instead (crest below 0)
    middle: float = 10.2                                             # height of the middle of the top: it has to clear skull and hair
    dip: float = 0.12                                                # how far the top sinks between edge and middle
    hoop: float = 0.45                                               # how far everything is rounded
    welt: float = 0.17                                               # radius of the piping round the rim
    # the peak: half angle at the band, length in front, slope below the level (degrees), curl
    peak: tuple = (63.0, 5.0, 41.0, 0.50)
    strap: tuple = (81.0, 0.35, 1.30, 0.17)                          # chin strap: angle of its buttons, height of its lower edge, width, thickness
    button: float = 0.82                                             # radius of those buttons
    loose: float = 1.0                                               # how uneven the crown's cloth lies
    rings: tuple = (9.6, 6.0, 2.6, 1.15, 0.42)                       # where the game mesh of the top has its rings, cm in from the rim; without the innermost it showed a whirl
    badge: tuple = (6.0, 1.95, 2.35)                                 # height of its middle, half width, half height
    wings: tuple = ()                                                # the same of the wings on the crown, where there are any
    versions: tuple = ()                                             # Version, ...

    piped: bool = False                                              # coloured piping on rim and band
    corded: bool = False                                             # a twisted cord instead of a flat strap
    embroidered: bool = False                                        # a general's kepi: oak leaves on the band, gold braid on the crown, a strap of gold lace

    # ---- frame
    def out(self, x, h, d):
        a = np.radians(self.tilt)
        x, h, d = np.broadcast_arrays(np.asarray(x, float), h, d)
        return np.stack([x, self.seat[0] + h * np.cos(a) - d * np.sin(a), self.seat[1] + h * np.sin(a) + d * np.cos(a)], -1)

    def level(self, P):
        """The other way round: x, h, d of points on the head."""
        a = np.radians(self.tilt)
        y, z = P[..., 1] - self.seat[0], P[..., 2] - self.seat[1]
        return P[..., 0], y * np.cos(a) + z * np.sin(a), z * np.cos(a) - y * np.sin(a)

    def oval(self, t, half, front, back, k=2.0):
        """Outline round the head; t: angle from the front to the wearer's left."""
        s, c = np.sin(t), np.cos(t)
        s, c = np.sign(s) * np.abs(s) ** (2 / k), np.sign(c) * np.abs(c) ** (2 / k)
        mid, deep = (front + back) / 2, (back - front) / 2
        return half * s * (1 - 0.035 * c), mid - deep * c            # a head is a little narrower in front

    def three(self, t, v):
        """A value given for front, side and back, smooth in between."""
        c = np.cos(t)
        f, s, b = v
        return s + (f - b) / 2 * c + ((f + b) / 2 - s) * c * c

    # ---- surfaces: t = angle, v = 0..1
    def band_at(self, t, v, off=0.0):
        k = 1 + self.lean / self.half * np.asarray(v, float)
        x, d = self.oval(t, self.half + off, self.front - off, self.back + off, 2.1)
        return self.out(x * k, self.band * v, d * k)

    def profile(self, turns=361, side=70, top=130):
        """The crown as one sheet from the top of the band over the rim to the middle. From the band the side curves outwards and stands
        upright again at the rim; there the top begins, swells over the hoop and runs as a flat dome to the middle."""
        if not hasattr(self, "_sheet"):
            t = np.linspace(0, 2 * np.pi, turns)[:, None]
            x0, d0 = self.oval(t, self.half + self.lean, self.front - self.lean, self.back + self.lean, 2.1)
            x1, d1 = self.oval(t, *self.rim, self.round)
            h1 = self.three(t, self.rise)
            v = np.linspace(0, 1, side)[None]
            up = h1 - self.band
            # a cubic curve with a given direction at either end, sideways (0..1 of the way out) and upwards (cm)
            f0, f1, s0, s1 = 2 * v ** 3 - 3 * v ** 2 + 1, 3 * v ** 2 - 2 * v ** 3, v ** 3 - 2 * v ** 2 + v, v ** 3 - v ** 2
            a, b = self.three(t, self.stand), self.three(t, self.roll)
            out = f1 + s0 * 1.5 * (1 - a) + s1 * 1.5 * (1 - b)
            high = self.band * f0 + h1 * f1 + s0 * up * (0.6 + a) + s1 * up * (0.9 + b)
            A = np.stack([x0 + (x1 - x0) * out, high, d0 + (d1 - d0) * out], -1)
            r = np.linspace(1, 0, top)[None]
            mid = (self.rim[1] + self.rim[2]) / 2
            far = (1 - r) * self.rim[0]                              # cm in from the rim
            crest = self.three(t, self.crest)
            h = self.middle + (h1 + crest - self.middle) * r ** 2.2 - crest * (1 - np.sqrt(np.clip(1 - np.clip(1 - far / self.swell, 0, 1) ** 2, 0, 1)))
            h = h - self.dip * np.sin(np.pi * np.clip((1 - r - 0.15) / 0.7, 0, 1)) ** 2
            B = np.stack([x1 * r, h, mid + (d1 - mid) * r], -1)
            P = np.concatenate([A, B[:, 1:]], 1)
            # the same steps in cm everywhere, then smoothed along the profile
            a = np.c_[np.zeros(turns), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)]
            m, edge = P.shape[1], a[:, side - 1]
            k = np.r_[np.linspace(0, 1, side), 1 + np.linspace(0, 1, top)[1:]]
            goal = np.where(k[None] <= 1, k[None] * edge[:, None], edge[:, None] + (k[None] - 1) * (a[:, -1:] - edge[:, None]))
            P = np.stack([[np.interp(g, q, p) for g, q, p in zip(goal, a, P[..., i])] for i in range(3)], -1)
            from scipy.ndimage import gaussian_filter1d
            cm = np.median(np.diff(goal, axis=1))
            Q = gaussian_filter1d(P, self.hoop / cm, axis=1, mode="nearest")
            keep = np.exp(-(np.r_[np.arange(m)] * cm / 0.6) ** 2)[None, :, None]      # it stays sewn to the band
            self._sheet, self._side = P * keep + Q * (1 - keep), side
        return self._sheet, self._side

    def on_sheet(self, t, i):
        from scipy.ndimage import map_coordinates
        S, _ = self.profile()
        t, i = np.broadcast_arrays(np.mod(t, 2 * np.pi) / (2 * np.pi) * (len(S) - 1), np.asarray(i, float))
        wide = np.concatenate([S[-9:-1], S, S[1:9]])
        return self.out(*(map_coordinates(wide[..., k], [t + 8, i], order=3, mode="nearest") for k in range(3)))

    def side_at(self, t, v):
        """From the top of the band (0) out to the rim (1)."""
        return self.on_sheet(t, np.asarray(v, float) * (self.profile()[1] - 1))

    def top_at(self, t, v):
        """From the rim (0) to the middle (1)."""
        S, side = self.profile()
        return self.on_sheet(t, side - 1 + np.asarray(v, float) * (S.shape[1] - side))

    def peak_at(self, u, v, below=0.0):
        """u: -1..1 along the band, v: 0 at the band to 1 at its edge; below: thickness downwards. It hangs lowest in front and
        rises to its ends, so that its edge is a curve from the front as well as from above."""
        a, long, slope, curl = self.peak
        u, v = np.asarray(u, float), np.asarray(v, float)
        t = np.radians(a) * u
        x, d = self.oval(t, self.half + 0.06, self.front - 0.06, self.back, 2.1)
        run = long * np.clip(1 - np.abs(u) ** 2.3, 0, 1) ** 0.70 * v
        way = unit(np.stack(np.broadcast_arrays(np.sin(t) * 0.45, -np.cos(t)), -1))
        s = np.radians(slope * (1 - 0.30 * u * u) + 26 * curl * (v - 0.5) * 2)      # it bends down towards its edge
        out, fall = run * np.cos(s), run * np.sin(s)
        return self.out(x + way[..., 0] * (out - below * np.sin(s)), 0.30 - fall - below * np.cos(s), d + way[..., 1] * (out - below * np.sin(s)))

    def strap_at(self, u, v, off):
        """Chin strap over the peak: u -1..1 from button to button, v 0..1 up."""
        a, low, wide, _ = self.strap
        t = np.radians(a) * np.asarray(u, float)
        sag = 0.16 * (1 - np.asarray(u, float) ** 2)
        h = low + wide * np.asarray(v, float) - sag + 0.55 * np.abs(u) ** 4
        x, d = self.oval(t, self.half + off, self.front - off, self.back + off, 2.1)
        k = 1 + self.lean / self.half * h / self.band
        return self.out(x * k, h, d * k)


    # ---- the cloth is never quite smooth
    def slack(self, t, v, front=True):
        """Unevenness of the crown's side in cm; v: 0 at the band, 1 at the rim."""
        q = sum(a * np.sin(n * t + p + b * v) for n, a, p, b in ((3, 0.35, 0.4, 1.0), (5, 0.55, 2.1, -1.6), (8, 0.45, 4.0, 2.2), (13, 0.30, 1.2, -2.5), (21, 0.16, 5.2, 1.0)))
        return 0.075 * self.loose * q * np.sin(np.pi * np.clip(v, 0, 1)) ** 0.8 * (1 - 0.55 * np.cos(t))

    def slack_top(self, t, q):
        """The same for its top; q: 0 at the rim, 1 in the middle. It hangs a little between the hoop and the stiff front, in waves that
        run straight to the middle: turned with q they made a whirl."""
        w = sum(a * np.sin(n * t + p) for n, a, p in ((2, 0.5, 0.8), (3, 0.5, 2.6), (5, 0.4, 4.4), (9, 0.16, 0.9)))
        return 0.08 * self.loose * w * np.sin(np.pi * np.clip(q, 0, 1)) ** 2

    # ---- badge
    def surface(self, x, h):
        """How far in front (d) the outside of band and crown lies at x to the side and h up."""
        from scipy.interpolate import griddata
        if not hasattr(self, "_front"):
            t = np.radians(np.linspace(-40, 40, 61))
            P = np.concatenate([self.band_at(*np.meshgrid(t, np.linspace(0, 1, 15)), 0.05).reshape(-1, 3), self.side_at(*np.meshgrid(t, np.linspace(0.02, 1, 40))).reshape(-1, 3)])
            a, y, z = np.radians(self.tilt), P[:, 1] - self.seat[0], P[:, 2] - self.seat[1]
            self._front = np.c_[P[:, 0], y * np.cos(a) + z * np.sin(a)], -y * np.sin(a) + z * np.cos(a)
        return griddata(self._front[0], self._front[1], (x, h), method="linear")

    def plate(self, relief, wide, high, up, outline=lambda a: 1.0, rings=40, spokes=161, stand=0.05, sink=0.25):
        """A pressed badge on the front as a grid of (ring, spoke), stiff and only half as curved as the cap under it.
        relief(x, y): its height in cm at x, y in cm from its middle."""
        a = np.linspace(0, 2 * np.pi, spokes)
        q = np.linspace(0, 1, rings)[:, None]
        k = outline(a) * np.ones(spokes)
        x, y = q * k * wide * np.cos(a), q * k * high * np.sin(a)
        on = self.surface(x, up + y)
        c = np.c_[np.ones(x.size), x.ravel(), y.ravel()]
        flat = (c @ np.linalg.lstsq(c, on.ravel(), rcond=None)[0]).reshape(x.shape)
        d = 0.5 * on + 0.5 * flat
        d = d - np.max(d - on) - stand
        z = relief(x, y)
        self.relief = z
        slope = np.gradient(self.surface(np.zeros(3), up + np.array([-0.5, 0, 0.5])), 0.5)[1]      # the front leans: push out along its normal
        n = np.array([-1.0, slope]) / np.hypot(1, slope)
        d, h = d + n[0] * z, up + y - n[1] * z * -1
        edge = [(x[-1] * f, h[-1], np.maximum(d[-1], on[-1] + s)) for f, s in ((1.0, 0.0), (0.985, sink))]
        P = np.stack([np.r_[x, [e[0] for e in edge]], np.r_[h, [e[1] for e in edge]], np.r_[d, [e[2] for e in edge]]], -1)
        return self.out(P[..., 0], P[..., 1], P[..., 2]), (x, y)

    def badges(self, sheet):
        return BADGES[self.key](self, sheet) if self.key in BADGES else []


def soft(a, b, x):
    return step((x - a) / (b - a))


def leaf(x, y, cx, cy, turn, long, wide):
    """A leaf's height, 0..1: arched, with a rib along its middle."""
    u, v = (x - cx) * np.cos(turn) + (y - cy) * np.sin(turn), -(x - cx) * np.sin(turn) + (y - cy) * np.cos(turn)
    w = wide * np.sqrt(np.clip(1 - (u / long) ** 2, 0, 1)) * (1 - 0.25 * u / long)
    q = np.abs(v) / np.maximum(w, 1e-3)
    return np.where((np.abs(u) < long) & (q < 1), (1 - q ** 2.5) * (0.80 + 0.20 * np.exp(-(v / (0.14 * wide)) ** 2)), 0)


def wreath(x, y, rx, ry, n=9, size=1.0, gap=16):
    """Two branches from the bottom up to both sides, open at the top."""
    h = np.zeros(np.shape(x))
    for s in (1, -1):
        for i in range(n):
            a = np.radians(-90 + 8 + (180 - 8 - gap) * i / (n - 1))
            along = np.arctan2(ry * np.cos(a), -rx * np.sin(a)) if s > 0 else np.pi - np.arctan2(ry * np.cos(a), -rx * np.sin(a))
            for out, lean, k in ((0.13, -0.55, 1.0), (-0.13, 0.55, 0.9)):
                r = 1 + out
                h = np.maximum(h, k * leaf(x, y, s * rx * r * np.cos(a), ry * r * np.sin(a), along + s * lean, 0.44 * size, 0.185 * size))
        a = np.radians(np.linspace(-90, 90 - gap - 4, 60))
        d = np.min([np.hypot(x - s * rx * np.cos(b), y - ry * np.sin(b)) for b in a], 0)
        h = np.maximum(h, 0.75 * np.exp(-(d / (0.06 * size)) ** 2))
    return h


def shield(x, y, w, h):
    """Distance (cm, inside positive) to the edge of a plain shield, about."""
    side = w * np.where(y > 0, 1.0, np.sqrt(np.clip(1 - (y / -h) ** 2, 0, 1)) ** 0.9)
    return np.minimum(side - np.abs(x), h * 0.82 - y)


def star_form(x, y, r, inner=0.40, points=5):
    """(distance to the edge, inside positive; height 1 in the middle to 0 at the edge) of a star with ridges to its tips."""
    a = np.arctan2(x, y)
    k = np.pi / points
    a = np.abs((a + k) % (2 * k) - k)
    d = np.hypot(x, y)
    u, v = d * np.cos(a), d * np.sin(a)
    p, q = np.array([r, 0.0]), np.array([r * inner * np.cos(k), r * inner * np.sin(k)])
    e = (q - p) / np.linalg.norm(q - p)
    far = (u - p[0]) * e[1] - (v - p[1]) * e[0]
    most = -p[0] * e[1]
    return far * np.sign(most), np.clip(far / most, 0, 1)


def sword(x, y, turn, long, wide):
    """Height, 0..1, of a sword through the middle, its point up at this angle (radians from the upright)."""
    u, v = x * np.sin(turn) + y * np.cos(turn), x * np.cos(turn) - y * np.sin(turn)
    blade = np.clip(1 - np.abs(v) / np.maximum(wide * soft(long, long - 0.45, u), 1e-6), 0, 1) ** 0.6 * (u > -0.60 * long) * (u < long)
    grip = np.sqrt(np.clip(1 - (v / (0.75 * wide)) ** 2, 0, 1)) * (u <= -0.60 * long) * (u > -0.95 * long)
    guard = np.sqrt(np.clip(1 - ((u + 0.60 * long) / (0.75 * wide)) ** 2, 0, 1)) * (np.abs(v) < 0.24 * long)
    ball = np.sqrt(np.clip(1 - np.hypot(u + 0.97 * long, v) ** 2 / wide ** 2, 0, 1))
    return np.maximum(np.maximum(blade, grip), np.maximum(guard, ball))


def west_badge(cap, sheet):
    """Crossed swords and a small shield with a star in a laurel wreath: no one country's."""
    up, wide, high = cap.badge
    def relief(x, y):
        w = wreath(x, y, 0.80 * wide, 0.84 * high)
        a = 0.62
        one, two = sword(x, y - 0.12, a, 0.80 * high, 0.17), sword(x, y - 0.12, -a, 0.80 * high, 0.17)
        cross = np.where(one > 0.05, 0.16 + 0.05 * one, np.where(two > 0.05, 0.11 + 0.05 * two, 0))
        s = shield(x, y + 0.02, 0.62, 0.86)
        body = np.where(s > -0.03, 0.17 + 0.09 * soft(-0.03, 0.07, s) - 0.05 * soft(0.10, 0.17, s), 0)
        e, m = star_form(x, y, 0.42)
        body = np.where(e > 0, np.maximum(body, 0.22 + 0.09 * m), body)
        return np.maximum(np.maximum(0.04 + 0.18 * w, cross), body)
    P, xy = cap.plate(relief, wide * 1.04, high * 1.04, up)
    return [sheet("badge", "badge", P, [0, 14, 26, 37, 39, 41], np.linspace(0, 160, 21), out=[0, 0, -1], dense=2.2, disc=np.array([0, 0, -1.0]), xy=xy, relief=cap.relief)]


def star_outline(a, inner=0.40):
    """How far the edge of such a star lies from its middle in the direction a (from x to y), its tips at 1."""
    k = np.pi / 5
    f = np.abs((np.pi / 2 - a + k) % (2 * k) - k)
    return inner * np.sin(k) / (np.sin(f) * (1 - inner * np.cos(k)) + np.cos(f) * inner * np.sin(k))


def tools(x, y, r):
    """Hammer and sickle, height 0..1, r: half their size."""
    x, y = x / r, y / r
    bar = lambda ax, ay, bx, by, w: (lambda t: np.clip(1 - np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)) / w, 0, 1))(
        np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1))
    a = np.degrees(np.arctan2(y - 0.08, x - 0.02))
    along = np.where(a < -135, a + 360, a)                           # from the grip, lower left, round the right to the tip, upper left
    blade = np.clip(1 - np.abs(np.hypot(x - 0.02, y - 0.08) - 0.74) / (0.05 + 0.15 * np.clip((125 - along) / 200, 0, 1)), 0, 1) * (along < 125)
    parts = blade, bar(-0.52, -0.46, -0.86, -0.80, 0.17), bar(0.78, -0.82, -0.36, 0.32, 0.13), bar(-0.66, 0.08, -0.12, 0.60, 0.22)
    return np.max(parts, 0) ** 0.5


def star_badge(cap, sheet):
    """The plain star that all ranks wore up to 1955: red enamel between brass edges, hammer and sickle in brass."""
    up, wide, high = cap.badge
    def relief(x, y):
        e, m = star_form(x, y, wide)
        return 0.04 + 0.11 * m + 0.05 * soft(0.0, 0.05, e) * soft(0.16, 0.10, e) + 0.06 * tools(x, y + 0.05, 0.38) * (e > 0.1)
    P, xy = cap.plate(relief, wide, high, up, star_outline)
    return [sheet("badge", "badge", P, [0, 16, 30, 39, 41], np.linspace(0, 160, 21), out=[0, 0, -1], dense=2.1, disc=np.array([0, 0, -1.0]), xy=xy, relief=cap.relief, stripe="star")]


# one wing: its upper edge from the star over the shoulder to the tip, its lower edge along the ends of the feathers; share of half width and height
OVER = np.array([(0.08, 0.10), (0.18, 0.50), (0.31, 0.78), (0.46, 0.88), (0.70, 0.80), (1.00, 0.56)])
UNDER = np.array([(0.08, -0.40), (0.22, -0.66), (0.38, -0.62), (0.55, -0.42), (0.74, -0.12), (0.90, 0.20), (1.00, 0.56)])


def wings_badge(cap, sheet):
    """Spread wings with a small star between them, pressed from sheet brass: the air force wears it on the crown."""
    up, wide, high = cap.wings
    star = 0.58                                                      # radius of the star, cm
    edges = lambda x: (np.interp(np.abs(x) / wide, *OVER.T) * high, np.interp(np.abs(x) / wide, *UNDER.T) * high)
    def reach(a):
        """The outline of wings and star in the direction a of the plate's ellipse."""
        k = np.linspace(0, 1.2, 601)[:, None]
        x, y = k * wide * np.cos(a), k * high * np.sin(a)
        over, under = edges(x)
        inside = (np.abs(x) > 0.08 * wide) & (np.abs(x) < wide) & (y < over) & (y > under) | (star_form(x, y, star * 1.10)[0] > 0)
        return np.where(inside, k, 0).max(0)
    def feathers(x, y):
        """(from the lower edge -1 to the upper 1, height of a feather 0..1, how dark: 1 in the gaps between them)"""
        over, under = edges(x)
        t = np.clip((y - (over + under) / 2) / np.maximum((over - under) / 2, 0.05), -1, 1)
        u, v = np.abs(x) - 0.08 * wide, y - 0.80 * high              # they fan out from the shoulder: long ones, over them a row of short ones
        f, far = np.arctan2(v, u), np.hypot(u, v * 1.2)
        row = far < 0.46 * wide
        s = np.abs(np.sin(f * 9 + 1.5 * row))
        gap = np.exp(-(s / 9 * far / (0.035 + 0.06 * soft(-0.3, -1.0, t))) ** 2)
        return t, s ** 0.6, np.maximum(gap, 0.8 * np.exp(-((far - 0.46 * wide) / 0.05) ** 2)) * (far > 0.35)
    def relief(x, y):
        t, s, gap = feathers(x, y)
        wing = 0.03 + 0.20 * np.sqrt(1 - t * t) + 0.05 * s
        e, m = star_form(x, y, star)
        return np.where(e > 0, 0.20 + 0.16 * m, wing * (0.3 + 0.7 * soft(0.02, 0.16, -e)))
    P, xy = cap.plate(relief, wide, high, up, reach)
    x, y = xy
    lines = 1 - 0.75 * feathers(x, y)[2] * (star_form(x, y, star)[0] < 0)
    return [sheet("wings", "badge", P, [0, 21, 39, 41], np.linspace(0, 160, 29), out=[0, 0, -1], dense=1.6, disc=np.array([0, 0, -1.0]), xy=xy, relief=cap.relief, lines=lines)]


def soviet_badge(cap, sheet):
    """Oval of gilt rays round a white field with a red star."""
    up, wide, high = cap.badge
    def relief(x, y):
        q, a = np.hypot(x / wide, y / high), np.arctan2(y / high, x / wide)
        rays = (0.75 + 0.25 * np.cos(a * 40)) * soft(0.60, 0.68, q)
        field = 0.10 * soft(0.62, 0.56, q)
        e, m = star_form(x, y - 0.02, 0.98 * wide * 0.62)
        return 0.08 + 0.13 * rays * (1 - 0.5 * soft(0.7, 1.0, q)) + field + np.where(e > 0, 0.03 + 0.07 * m, 0)
    P, xy = cap.plate(relief, wide, high, up)
    return [sheet("badge", "badge", P, [0, 14, 25, 32, 39, 41], np.linspace(0, 160, 21), out=[0, 0, -1], dense=2.4, disc=np.array([0, 0, -1.0]), xy=xy, relief=cap.relief, enamel="cockade")] + (wings_badge(cap, sheet) if cap.wings else [])


@dataclass
class Version:
    """A further mesh of a cap on the same textures: its form, the colourings that wear it, the pieces it has for itself and those of
    the first mesh that they take the place of."""
    tag: str
    form: Cap
    cloths: tuple
    own: tuple
    instead: tuple = ()


BADGES = dict(west=west_badge, soviet=soviet_badge, early=star_badge)
WEST = Cap("cwp_male_cap_officer_west_01", "west", ("army_green", "olive_drab", "khaki", "khaki_red", "tropical", "tropical_red", "stone", "air_force", "white"))
SOVIET = Cap("cwp_male_cap_officer_soviet_01", "soviet", ("army", "parade", "white"), rim=(13.2, -14.7, 13.3), rise=(11.0, 8.9, 7.4), stand=(1.0, 0.8, 0.8), crest=(1.2, 1.3, 1.2),
             middle=10.3, dip=0.07, peak=(63.0, 4.9, 45.0, 0.45), badge=(4.9, 1.65, 2.0), piped=True, corded=True)
# up to 1955: a small round crown, low in front, the plain star, a black strap; the air force's caps of later years: with wings
SOVIET.versions = (Version("early", replace(SOVIET, key="early", rim=(12.4, -13.7, 12.7), rise=(9.3, 7.8, 7.0), crest=(1.45, 1.4, 1.2), middle=10.2, badge=(3.05, 1.62, 1.62), corded=False, strap=(81.0, 0.30, 1.25, 0.15), peak=(63.0, 5.3, 46.0, 0.35)),
                           ("army_early", "air_force_early"), ("strap", "badge"), ("strap", "badge")),
                   Version("wings", replace(SOVIET, wings=(8.75, 3.5, 1.25)), ("air_force", "parade_air_force"), ("wings",)))
# straight sides that lean in a little, a flat top sunk between them, a short flat peak
KEPI = Cap("cwp_male_kepi_officer_01", "kepi", ("general",), band=4.9, lean=-0.16, rim=(8.75, -10.9, 10.7), rise=(10.3, 10.6, 11.4), stand=(0.36, 0.36, 0.36), roll=(0.25, 0.25, 0.25),
           crest=(-0.75, -0.75, -0.75), swell=0.55, middle=10.2, dip=0.0, hoop=0.18, welt=0.12, peak=(58.0, 4.1, 29.0, 0.30), strap=(62.0, 0.30, 1.05, 0.12), button=0.62, loose=0.35, rings=(4.5, 1.35, 0.95, 0.30), embroidered=True)
CAPS = dict(west=WEST, soviet=SOVIET, kepi=KEPI)


def grid(f, a, b, *more):
    A, B = np.meshgrid(a, b, indexing="ij")
    return f(B, A, *more)


def bare(cap, n=128):
    """The plain shapes as grids (rows, columns, xyz), for a first look."""
    t = np.linspace(0, 2 * np.pi, n + 1)
    u = np.linspace(-1, 1, 65)
    parts = dict(crown_side=grid(cap.side_at, np.linspace(0, 1, 24), t), crown_top=grid(cap.top_at, np.linspace(0, 1, 32), t), band=grid(cap.band_at, np.linspace(0, 1, 12), t),
                 peak=grid(cap.peak_at, np.linspace(0, 1, 16), u), peak_under=grid(cap.peak_at, np.linspace(0, 1, 16), u, 0.28), strap=grid(cap.strap_at, np.linspace(0, 1, 6), u, 0.32))
    rim = cap.side_at(t, 1.0)
    parts["welt"] = tube(rim, cap.welt)
    from officer_parts import dome
    for s, k in ((1, "l"), (-1, "r")):
        a = np.radians(cap.strap[0]) * s
        c = cap.strap_at(np.array([float(s)]), 0.5, 0.40)[0]
        parts["button_" + k] = dome(c, unit(np.array([np.sin(a), 0, -np.cos(a)])), cap.button, 0.40 * cap.button / 0.82)
    for P in cap.badges(lambda name, kind, P, *a, **k: P):
        parts["badge"] = P
    return parts


def tube(line, r, k=9):
    """A closed cord along a closed line."""
    d = unit(np.roll(line[:-1], -1, 0) - np.roll(line[:-1], 1, 0))
    up = np.array([0, 1.0, 0])
    a = unit(np.cross(d, up))
    b = np.cross(a, d)
    t = np.linspace(0, 2 * np.pi, k)
    P = line[:-1, None] + r * (np.cos(t)[None, :, None] * a[:, None] + np.sin(t)[None, :, None] * b[:, None])
    return np.r_[P, P[:1]].transpose(1, 0, 2)
