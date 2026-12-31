"""The field jacket's cut: a straight, roomy jacket of the 1950s to 1980s as it lies on the table, before the drawcord is pulled.

The fronts are one surface: from the hem up to OPEN_Y both halves share the centre line, because the covered fastening is
closed there and its band is sewn on top (suit_parts.py). Above that they part, and the front edge runs on as the neckline to
the shoulder seam. Everything else is the common form.py with other numbers."""
import numpy as np

from run import like

TIP = np.array([21.0, 142.3, -1.7])
FRONT = np.array([(16.9, 126.1, -7.0), (17.3, 129.6, -9.7), (18.3, 133.9, -10.4), (19.6, 138.0, -8.8), (20.6, 141.0, -5.2), TIP])
BACK = np.array([(17.6, 126.1, 4.0), (18.1, 129.9, 7.0), (19.05, 134.5, 7.8), (20.05, 138.6, 6.5), (20.75, 141.3, 3.0), TIP])
like(globals(),
     #                  y     a     zs     f      b    nf   nb
     SECTION=np.array([(69.0, 19.7, -1.0, -15.6, 13.2, 2.30, 2.35),
                       (80.0, 19.5, -1.2, -16.1, 13.1, 2.30, 2.35),
                       (88.0, 19.2, -1.4, -16.6, 12.7, 2.28, 2.35),
                       (94.0, 18.9, -1.7, -17.0, 12.0, 2.26, 2.35),
                       (100.0, 18.6, -2.1, -17.4, 11.2, 2.24, 2.35),
                       (106.0, 18.4, -2.4, -17.6, 10.4, 2.24, 2.40),
                       (112.0, 18.2, -2.5, -17.7, 9.8, 2.26, 2.45),
                       (118.0, 18.0, -2.3, -17.5, 9.2, 2.30, 2.55),
                       (125.0, 17.8, -1.6, -16.9, 8.7, 2.38, 2.75),
                       (130.0, 17.8, -0.8, -15.9, 8.5, 2.50, 2.90)]),
     TIP=TIP, ARMHOLE_FRONT=FRONT, ARMHOLE_BACK=BACK,
     ARMHOLE_LOW=np.array([FRONT[0], (17.1, 124.9, -4.1), (17.3, 124.7, -1.3), (17.5, 125.0, 1.6), BACK[0]]),
     EDGE_X=0.0, BREAK_Y=131.0, BUTTON_Y=104.0, HEM_Y=74.6, SWING=(0.0, 0.0), CORNER=0.01,
     CAP=np.array([(22.9, 140.1, -1.6), (22.1, 138.3, -6.8), (20.6, 133.5, -9.9), (18.8, 127.4, -8.6), (17.0, 122.4, -1.2),
                   (18.6, 127.2, 6.6), (20.6, 133.5, 8.4), (22.2, 138.3, 5.0)]),
     #         centre             half width across, along, lean of the ring
     SLEEVE=[((21.9, 122.0, 0.4), 6.20, 6.65, (-0.13, 1, 0.02)),
             ((23.7, 115.0, 1.3), 6.10, 6.35, (-0.17, 1, 0.0)),
             ((25.1, 107.5, 0.8), 5.75, 6.10, (-0.14, 1, 0.15)),
             ((26.2, 99.0, -2.2), 5.20, 5.75, (-0.09, 1, 0.33)),
             ((27.05, 89.2, -5.85), 4.35, 4.90, (-0.08, 1, 0.36))])

OPEN_Y = 131.0                               # up to here the fastening is closed
# From there the front edge goes on outwards to the collar's front end, then as the neckline round to the shoulder seam.
COLLAR_AT = np.array([3.1, 141.3, -12.0])
OPENING = np.array([(0.0, OPEN_Y, -16.0), (0.9, 134.4, -15.3), (2.0, 138.0, -13.8), COLLAR_AT])
NECKLINE = np.array([COLLAR_AT, (5.0, 142.1, -10.6), (6.9, 144.2, -7.4), (7.9, 146.3, -3.8), NECK])
CORD_Y = 104.6                               # the drawcord

# Where things are sewn on, measured on the cut lying flat: cm round from the centre front, and height.
BAND = 2.15                                  # half width of the band over the fastening
# Pockets: inner end of the mouth, width, height, by how many degrees the outer end is higher.
POCKETS = dict(chest=((5.0, 127.2), 13.4, 15.6, 7.0), skirt=((5.7, 95.4), 17.2, 17.4, -1.0))


def pocket_at(name, u, v):
    """A place on a pocket (u: cm along its mouth, outwards; v: cm down from it) as cm round from the centre front, and height."""
    (a, y), _, _, tilt = POCKETS[name]
    c, s = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
    return a + u * c + v * s, y + u * s - v * c


def on_pocket(name, a, y):
    """The other way round."""
    (a0, y0), _, _, tilt = POCKETS[name]
    c, s = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
    return (a - a0) * c + (y - y0) * s, (a - a0) * s - (y - y0) * c


def edge_curve(n):
    """The front edge above the armhole line, then the neckline: n points at equal steps, and the number of the collar's end."""
    z0 = float(section(125.0, 0.0)[2])
    a = curve([(0.0, 125.0, z0), (0.0, 128.0, (z0 - 16.0) / 2 - 0.15), *OPENING], 400)
    a[a[:, 1] <= OPEN_Y, 0] = 0
    b = curve(NECKLINE, 400)
    p = np.r_[a, b[1:]]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    corner = int(round(s[399] / s[-1] * (n - 1)))                    # the collar's end lies on a grid line
    t = np.r_[np.linspace(0, s[399], corner + 1), np.linspace(s[399], s[-1], n - corner)[1:]]
    return np.stack([np.interp(t, s, p[:, i]) for i in range(3)], -1), corner


_Half, _Jacket = Half, Jacket


class Half(_Half):
    """Left half; its chest runs from the centre line and the neckline to the armhole."""

    def design(self):
        super().design()
        X, nf, nu = self.X, self.nf, self.nu
        left, self.corner = edge_curve(nu + 1)
        self.split = int(np.argmax(left[:, 0] > 0)) - 1           # last row of the chest whose edge is on the centre line
        low, right, top = X[self.front[0]], X[self.front[:, -1]].copy(), X[self.front[-1]].copy()
        left[0], left[-1] = low[0], top[0]
        u, v = np.linspace(0, 1, nf + 1)[None, :, None], np.linspace(0, 1, nu + 1)[:, None, None]
        P = (1 - u) * left[:, None] + u * right[:, None] + (1 - v) * low[None] + v * top[None]
        P -= (1 - u) * (1 - v) * low[0] + u * (1 - v) * low[-1] + (1 - u) * v * top[0] + u * v * top[-1]
        # inside, the depth is the chest's
        z = chest_z(np.clip(P[..., 1], 125, 142), np.clip(P[..., 0], 1.5, 20.5), grid=False)
        inner = (np.minimum(np.minimum(u, 1 - u) * nf, np.minimum(v, 1 - v) * nu)[..., 0] / (0.16 * nf)).clip(0, 1)
        inner *= np.clip((144 - P[..., 1]) / 4, 0, 1)
        P[..., 2] += (z - P[..., 2]) * inner * inner * (3 - 2 * inner)
        X[self.front[1:, :]] = P[1:]

    def middle(self):
        """Points of the closed front, on the centre line."""
        return np.unique(np.r_[self.low[:, 0], self.front[:self.split + 1, 0]])


class Jacket(_Jacket):
    """Both halves in one mesh, sharing the centre back and the closed part of the front."""

    def __init__(self, half, X):
        h, n = half, half.count
        self.h = h
        mid = np.union1d(np.unique(np.r_[h.low[:, -1], h.back[:, -1]]), h.middle())
        X = X.copy()
        X[mid, 0] = 0
        other = np.setdiff1d(np.arange(n), mid)
        to = np.empty(n, int)
        to[mid], to[other] = mid, n + np.arange(len(other))
        self.to = {1: np.arange(n), -1: to}
        self.X = np.r_[X, X[other] * [-1, 1, 1]]
        self.count = len(self.X)
        self.g = {s: {k: self.to[s][getattr(h, k)] for k in ("low", "front", "back", "sleeve")} for s in (1, -1)}
        self.hole = {s: self.to[s][h.hole] for s in (1, -1)}
        self.side = np.r_[np.ones(n), -np.ones(len(other))].astype(int)
        self.home = np.r_[np.arange(n), other]

    def flat(self):
        """Each point's place on the cut: cm round from the centre front (the same on both sides), height. NaN: sleeve, upper back."""
        a, h = np.full(self.count, np.nan), self.h
        for s in (1, -1):
            low, front = self.g[s]["low"], self.g[s]["front"]
            p = self.X[low]
            w = np.c_[np.zeros(len(low)), np.cumsum(np.linalg.norm(np.diff(p, axis=1), axis=2), axis=1)]
            a[low] = w
            a[front[1:]] = np.interp(np.abs(self.X[front[1:], 0]), np.abs(p[-1, :h.nf + 1, 0]), w[-1, :h.nf + 1])
        return a, np.where(np.isfinite(a), self.X[:, 1], np.nan)

    def sewn(self, soft=1.2):
        """1 where a pocket or the band over the fastening is sewn on, 0 on the free cloth, soft in between."""
        a, y = self.flat()
        out = np.zeros(self.count)
        for name, (_, wide, high, _) in POCKETS.items():
            u, v = on_pocket(name, a, y)
            d = np.maximum(np.maximum(-u, u - wide), np.maximum(-1.0 - v, v - high))
            out = np.maximum(out, np.nan_to_num(np.clip(1 - d / soft, 0, 1)))
        cord = 0.8 * np.exp(-((y - CORD_Y) / 2.4) ** 4)                 # and its casing: the gathers stay wide
        return np.maximum(out, np.nan_to_num(np.maximum(np.clip(1 - (a - BAND) / soft, 0, 1), cord)))

    def lines(self):
        out = [super().lines()]
        k = self.h.split + 1
        for name, rows in (("low", slice(None)), ("front", slice(0, k))):
            a, b = self.g[1][name][rows], self.g[-1][name][rows]
            out.append(np.stack([a[:, 1], a[:, 0], b[:, 1]], 1))
        return np.unique(np.concatenate(out), axis=0)
