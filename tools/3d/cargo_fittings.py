"""Hull with form, superstructure and deck gear shared by the detailed merchant ships in models/."""
import math

import numpy as np

from ships import *


# Shapes that other merchant ships can use

def tube(p, a, b, r, strip, n=3, r1=None, cap=False, s0=0.0):
    """Round bar from a to b, the strip running along it; three sides do for wires and rails."""
    a, b = np.array(a, float), np.array(b, float)
    long = np.linalg.norm(b - a)
    along = (b - a) / long
    u = np.cross(along, (0, 0, 1) if abs(along[2]) < 0.95 else (0, 1, 0))
    u /= np.linalg.norm(u)
    v = np.cross(along, u)
    r1 = r if r1 is None else r1
    s1 = s0 + min(0.78, long * p.sheet.strips[strip][1] / (p.sheet.size * 2 * math.pi * r))
    turn = [math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * v for k in range(n)]
    uv = p.sheet.uv
    for k in range(n):
        c, d, t0, t1 = turn[k], turn[(k + 1) % n], k / n, (k + 1) / n
        p.face([a + r * c, a + r * d, b + r1 * d, b + r1 * c], [uv(strip, s0, t0), uv(strip, s0, t1), uv(strip, s1, t1), uv(strip, s1, t0)])
    if cap:
        p.face([b + r1 * c for c in turn], [uv(strip, 0.03 + 0.01 * c[0], 0.5 + 0.3 * c[1]) for c in turn])


def circle(centre, r, n, tilt=0):
    """Ring of points; tilt 0 looks up, 90 looks to the bow."""
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    x, y, z = centre
    return [(x + r * math.cos(a), y + r * math.sin(a) * c, z + r * math.sin(a) * s) for a in (2 * math.pi * k / n for k in range(n))]


def loft(p, rings, strips, rows=(1.0, 0.0), caps=(None, None), repeat=1.0):
    """Skin over rings of equally many points, anticlockwise as seen from the last ring. strips: a name, or one for each side."""
    uv, n = p.sheet.uv, len(rings[0])
    names = [strips] * n if isinstance(strips, str) else strips
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        t0, t1 = (rows[0] + (rows[1] - rows[0]) * (i + j) / (len(rings) - 1) for j in (0, 1))
        for k in range(n):
            m, s0, s1 = (k + 1) % n, repeat * k / n, repeat * (k + 1) / n
            p.face([a[k], a[m], b[m], b[k]], [uv(names[k], s0, t0), uv(names[k], s1, t0), uv(names[k], s1, t1), uv(names[k], s0, t1)])
    for ring, strip in ((rings[0][::-1], caps[0]), (rings[-1], caps[1])):
        if strip:
            p.face(ring, [uv(strip, 0.03 + 0.015 * math.cos(2 * math.pi * k / n), 0.5 + 0.4 * math.sin(2 * math.pi * k / n)) for k in range(n)])


# z share between boot top and rail (None: fixed height), stern: length and power of the curve, bow: the same, breadth, cut back at stern and bow
LINES = ((KEEL, None, 1.6, 1.20, 2.2, 1.45, 0.80, 0.42, 0.34),
         (BOOT, None, 1.3, 0.80, 2.3, 1.20, 1.0, 0.26, 0.24), (None, 0.5, 0.95, 0.55, 2.0, 1.08, 1.0, 0.05, 0.15),
         (None, 1.0, 0.8, 0.50, 1.55, 0.86, 1.0, 0.0, 0.06), (None, 2.0, 0.8, 0.50, 1.35, 0.68, 1.0, 0.0, 0.0))


class Shell:
    """Hull with form: round counter stern, raked and flared bow, sheer, bulwarks, raised islands.

    stations  y of the sections from stern to bow; the ends of islands must be among them
    half, deck  half breadth, height of the main deck amidships; sheer = (rise at bow, at stern)
    islands   (y nearer the bow, y nearer the stern, height above the main deck)
    lines     which of LINES to use; the last must be the island's edge, the one before the rail
    Afterwards deck(y), edge(y) and skin(y, z) tell where things stand.
    """

    def __init__(self, p, stations, half, deck, side, floor, sheer=(0.22, 0.10), islands=(), rail=0.055, lines=LINES, inside=True):
        self.stern, self.bow, self.base, self.sheer, self.islands = stations[0], stations[-1], deck, sheer, islands
        self.rows = [[self._point(line, y, half, rail) for y in stations] for line in lines]
        uv, top = p.sheet.uv, self.rows[-1]
        arc = np.concatenate([[0], np.cumsum([math.dist(a[:2], b[:2]) for a, b in zip(top, top[1:])])])
        for i, (ya, yb) in enumerate(zip(stations, stations[1:])):  # b lies nearer the bow
            raised = self._island((ya + yb) / 2)
            for j, (low, high) in enumerate(zip(self.rows, self.rows[1:])):
                island = j == len(self.rows) - 2
                if island and not raised:
                    continue
                zl, zh = lines[j], lines[j + 1]
                if island:
                    strip, ts = side, (0.42, 0.02)
                    s = [0.04 + (arc[i + k] if ya > 0 else arc[-1] - arc[i + k]) / 4.3 for k in (0, 1)]
                else:
                    strip = "boot" if zh[0] is not None else side
                    ts = [(BOOT - q[0]) / (BOOT - KEEL) if strip == "boot" else 1 - (q[1] or 0) for q in (zl, zh)]
                    s = [arc[i + k] / arc[-1] * (3.0 if strip == "boot" else 1.5) for k in (0, 1)]
                quad = [low[i + 1], low[i], high[i], high[i + 1]]
                maps = [uv(strip, s[1], ts[0]), uv(strip, s[0], ts[0]), uv(strip, s[0], ts[1]), uv(strip, s[1], ts[1])]
                p.face(quad, maps)
                # starts at the same corner as its twin, so that both sides split along the same diagonal
                p.face([(-quad[k][0], *quad[k][1:]) for k in (0, 3, 2, 1)], [maps[k] for k in (0, 3, 2, 1)])
                for at, end in ((0, ya), (-1, yb)):  # narrow plates that close stern post and stem
                    if end == (self.stern, self.bow)[at]:
                        (x0, y0, z0), (x1, y1, z1) = low[at], high[at]
                        s0 = 1 if at else -1
                        p.panel([(-s0 * x0, y0, z0), (s0 * x0, y0, z0), (s0 * x1, y1, z1), (-s0 * x1, y1, z1)], strip)
            (wa, _, za), (wb, _, zb) = (self.rows[-1 if raised else -2][k] for k in (i, i + 1))
            fa, fb = self.deck(ya, raised), self.deck(yb, raised)
            ia, ib = (max(self.skin(y, f) - 0.022, 0.004) if inside else w for w, y, f in ((wa, ya, fa), (wb, yb, fb)))
            ta, tb = max(wa - 0.016, 0.004), max(wb - 0.016, 0.004)
            if not inside:
                fa, fb = za, zb
            ga, gb = ya, yb
            if inside and yb < self.bow + 0.2:  # the stem leans: at deck height it lies farther aft
                stem = [(row[-1][2], row[-1][1]) for row in self.rows]
                ga, gb = (max(y, np.interp(f, *zip(*stem)) + 0.012) for y, f in ((ya, fa), (yb, fb)))
                ia, ib = (max(self.skin(y, f) - 0.022, 0.004) for y, f in ((ga, fa), (gb, fb)))
            ring = [(ib, gb, fb), (ia, ga, fa), (-ia, ga, fa), (-ib, gb, fb)]
            p.face(ring, [uv(floor, y * 108 / 2048 / half / 2, 0.5 + x / half / 2) for x, y, _ in ring])
            if inside:
                for q in (1, -1):
                    for quad in ([(wb, yb, zb), (wa, ya, za), (ta, ya, za), (tb, yb, zb)], [(tb, yb, zb), (ta, ya, za), (ia, ga, fa), (ib, gb, fb)]):
                        quad = [(q * x, y, z) for x, y, z in quad]
                        p.panel(quad if q > 0 else quad[::-1], "white")
        for a, b, _ in islands:  # bulkheads at the breaks
            for y, way in ((a, -1), (b, 1)):
                if y not in (self.stern, self.bow):
                    low, (w, high), (v, knee) = self.deck(y, 0) - 0.01, self._at(-1, y), self._at(-2, y)
                    part, scale = (high - knee) / (high - low), 64 / 2048 / (high - low)
                    for x0, z0, x1, z1, rows in ((self.skin(y, low), low, v, knee, (part, 1)), (v, knee, w, high - 0.002, (0, part))):
                        x0, x1 = (x0 - 0.002) * way, (x1 - 0.002) * way
                        p.face([(x0, y, z0), (-x0, y, z0), (-x1, y, z1), (x1, y, z1)],
                               [uv("bulkhead", 0.5 - x * way * scale, rows[k]) for x, k in ((x0, 1), (-x0, 1), (-x1, 0), (x1, 0))])

    def _island(self, y):
        return next((h for a, b, h in self.islands if a < y < b), 0)

    def deck(self, y, rise=None):
        """Height of the deck; rise is found from y unless given."""
        lift = self.sheer[0] * max(0, (-y - 0.6) / (-self.bow - 0.6)) ** 2 + self.sheer[1] * max(0, (y - 0.6) / (self.stern - 0.6)) ** 2
        return self.base + lift + (self._island(y) if rise is None else rise)

    def _point(self, line, y, half, rail):
        fixed, share, sl, sp, bl, bp, wide, cut_s, cut_b = line
        s, b = self.stern - y, y - self.bow
        w = min((1 - (1 - min(s / sl, 1)) ** 2) ** sp, (1 - (1 - min(b / bl, 1)) ** 2) ** bp)
        near = self._island(y + (0.01 if y > 0 else -0.01)) or self._island(y - 0.01 if y > 0 else y + 0.01)
        if fixed is not None:
            z = fixed
        elif share == 2:  # the edge of an island; at the stem it rises into a bulwark
            z = self.deck(y, near) + 0.012 + 0.055 * min(max((0.75 - b) / 0.3, 0), 1)
        else:
            z = BOOT + (self.deck(y, 0) + rail - BOOT) * share
        return max(w * wide * half, 0.012), y - cut_s * max(0, 1 - s / 0.9) ** 1.5 + cut_b * max(0, 1 - b / 0.9) ** 1.5, z

    def _at(self, row, y):
        points = self.rows[row][::-1]
        ys = [q[1] for q in points]
        return np.interp(y, ys, [q[0] for q in points]), np.interp(y, ys, [q[2] for q in points])

    def edge(self, y):
        return float(self._at(-1 if self._island(y) else -2, y)[0])

    def skin(self, y, z):
        """Half breadth of the hull at height z."""
        found = [self._at(k, y) for k in range(len(self.rows))]
        return float(np.interp(z, [q[1] for q in found], [q[0] for q in found]))


def railing(p, path, high=0.066, gap=0.23, rails=(1.0, 0.52), strip="white"):
    """Two rails and stanchions along a line of points on the deck."""
    for a, b in zip(path, path[1:]):
        a, b = np.array(a, float), np.array(b, float)
        for f in rails:
            tube(p, a + (0, 0, high * f), b + (0, 0, high * f), 0.0075, strip)
        count = max(round(np.linalg.norm(b - a) / gap), 1)
        for k in range(count + (b == np.array(path[-1])).all()):
            foot = a + (b - a) * k / count
            tube(p, foot - (0, 0, 0.004), foot + (0, 0, high), 0.0075, strip)


def davit_boat(p, x, y, z, long=0.32, fine=True):
    """Lifeboat under canvas on its chocks, hung from two davits that stand inboard. The side follows from x."""
    side = 1 if x > 0 else -1
    keel, rings = z + 0.030, []
    for f, w, up in ((-0.5, 0.10, 0.030), (-0.30, 0.80, 0.006), (0.26, 0.86, 0.004), (0.5, 0.36, 0.020)):
        w *= 0.058
        q = y + f * long
        rings.append([(x, q, keel + 0.086), (x + w, q, keel + 0.068 + up / 2), (x + w * 0.72, q, keel + 0.022 + up), (x, q, keel + up),
                      (x - w * 0.72, q, keel + 0.022 + up), (x - w, q, keel + 0.068 + up / 2)])
    loft(p, rings, ["tarpaulin", "white", "white", "white", "white", "tarpaulin"], caps=("white", "white"), repeat=0.5)
    p.box(x - 0.012, y - 0.10, x + 0.012, y + 0.09, z - 0.004, keel + 0.012, "rusty")
    for f in (-0.30, 0.30):
        q = y + f * long
        if fine:
            q = y + f * long * 1.25
            knee, head = (x - side * 0.070, q, z + 0.135), (x + side * 0.004, q, z + 0.178)
            p.bar((x - side * 0.078, q, z - 0.004), knee, 0.016, "buff", width_b=0.014)
            p.bar(knee, head, 0.014, "buff")
            tube(p, head, (x, q, keel + 0.075), 0.0065, "rope")
        else:
            p.bar((x - side * 0.075, q, z), (x, q, z + 0.175), 0.018, "buff")


def round_funnel(p, y, z0, z1, r, n, rake=0.03, pipes=True):
    """Funnel with foot ring, flared cap and pipes; returns the point where the smoke starts."""
    loft(p, [circle((0, y, z0), r, n), circle((0, y + rake, z1 - 0.015), r * 0.94, n)], "funnel")
    top = y + rake
    if pipes:
        loft(p, [circle((0, y, z0), r * 1.13, n), circle((0, y, z0 + 0.022), r * 1.13, n), circle((0, y, z0 + 0.024), r * 0.98, n)], "dark")
        loft(p, [circle((0, top, z1 - 0.030), r * 0.94, n), circle((0, top, z1 - 0.014), r * 1.07, n), circle((0, top, z1), r * 1.07, n),
                 circle((0, top, z1), r * 0.90, n), circle((0, top, z1 - 0.035), r * 0.88, n)], "dark", caps=(None, "dark"))
        for x, q, h in ((-0.045, 0.01, 0.030), (0.04, -0.03, 0.022), (0.03, 0.05, 0.036)):
            tube(p, (x, top + q, z1 - 0.04), (x, top + q, z1 + h), 0.017, "pipe", 6, cap=True)
        tube(p, (0, y + r + 0.012, z0), (0, top + r + 0.008, z1 + 0.03), 0.013, "pipe", 6, cap=True)  # waste steam
        tube(p, (0, y - r + 0.05, z0 + (z1 - z0) * 0.6), (0, y - r - 0.03, z0 + (z1 - z0) * 0.6), 0.010, "pipe")  # whistle
        tube(p, (0, y - r - 0.028, z0 + (z1 - z0) * 0.58), (0, y - r - 0.028, z0 + (z1 - z0) * 0.78), 0.011, "yellow", 5, cap=True)
    else:
        loft(p, [circle((0, top, z1 - 0.015), r * 1.02, n), circle((0, top, z1), r * 1.02, n)], "dark", caps=(None, "dark"))
    return (0, top, z1)


def cowl(p, x, y, z, r=0.022, high=0.10, turn=0, n=6):
    """Ventilator with a bent head; its mouth looks to the bow unless turned."""
    p.at(x, y, z, turn)
    loft(p, [circle((0, 0, -0.01), r, n), circle((0, 0, high), r, n), circle((0, -0.3 * r, high + 1.2 * r), 1.35 * r, n, 40),
             circle((0, -1.5 * r, high + 1.5 * r), 1.6 * r, n, 90)], "white", caps=(None, "boot"), repeat=0.3)
    p.at()


def winch(p, x, y, z, turn=0):
    """Cargo winch: drum with wire between two cheeks, motor."""
    p.at(x, y, z, turn)
    tube(p, (-0.034, 0, 0.034), (0.022, 0, 0.034), 0.022, "rope", 6)
    for a in (-0.040, 0.022):
        p.box(a, -0.028, a + 0.012, 0.028, -0.004, 0.062, "box_green")
    p.box(0.034, -0.020, 0.056, 0.020, -0.004, 0.048, "rusty")
    p.at()


def bollards(p, x, y, z, turn=0, n=5):
    """Pair of bitts, one behind the other."""
    p.at(x, y, z, turn)
    for a in (-0.026, 0.026):
        tube(p, (0, a, -0.012), (0, a, 0.046), 0.011, "dark", n, 0.014, cap=True)
    p.at()


def tier(p, half, y0, y1, z0, z1, strip, front=None, cut=0.0, top="deck", overhang=None, windows=None):
    """One storey of a superstructure, front corners cut off. overhang: (half, y0, y1) of the deck on top of it.
    windows: width of one of the 32 pictures on the front strip, where the natural one does not suit."""
    outline = [(-half + cut, y0), (half - cut, y0), (half, y0 + cut), (half, y1), (-half, y1), (-half, y0 + cut)]
    s = 0.0
    for k in range(6):
        a, b = outline[k], outline[(k + 1) % 6]
        long = math.dist(a, b)
        if long < 1e-6:
            continue
        name = front if front and k in (0, 1, 5) else strip
        ring = [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]
        if windows and name == front:
            p.quad(ring, name, max(round(long / windows), 1) / 32, k / 8)
        else:
            p.panel(ring, name, s)
        s += 0.28
    if overhang:
        w, a, b = overhang
        p.box(-w, a, w, b, z1 - 0.014, z1 + 0.004, "white", top)
    else:
        p.flat(-half, y0, half, y1, z1, top)


def hatch(p, y0, y1, half, z, high=0.062, fine=True, load=False):
    """Hatch with coaming and either tarpaulin, battens and locking bars, or cargo in the open hold."""
    p.box(-half, y0, half, y1, z - 0.03, z + high, "pipe", "dark" if load else "tarpaulin")
    if not fine:
        return
    if not load:
        w, a, b, top = half + 0.008, y0 - 0.008, y1 + 0.008, z + high + 0.004
        for m, n in (((-w, a), (w, a)), ((w, a), (w, b)), ((w, b), (-w, b)), ((-w, b), (-w, a))):
            p.wall_of(m, n, top - 0.026, top, "tarpaulin", 0.1)
        for m, n in ((0, 1), (-1, 0)):  # cambered cover
            ring = [(m * w, a, top + 0.014 * (m == 0)), (n * w, a, top + 0.014 * (n == 0)), (n * w, b, top + 0.014 * (n == 0)), (m * w, b, top + 0.014 * (m == 0))]
            p.panel(ring[1:] + ring[:1], "tarpaulin")
        for q, m in ((a, w), (b, -w)):
            p.face([(-m, q, top), (m, q, top), (0, q, top + 0.014)], [p.sheet.uv("tarpaulin", s, 0.5) for s in (0, 0.02, 0.01)])
        count = max(round((y1 - y0) / 0.17), 2)
        for k in range(count):  # locking bars
            q = y0 + (y1 - y0) * (k + 0.5) / count
            for m, n in ((-1, 0), (0, 1)):
                ring = [(m * w, q - 0.007), (n * w, q - 0.007), (n * w, q + 0.007), (m * w, q + 0.007)]
                p.panel([(x, v, top + (0.018 if x == 0 else 0.004)) for x, v in ring], "rusty")
        return
    top = z + high
    rim = 0.018
    for a, b, c, d in ((-half, y0, half, y0 + rim), (-half, y1 - rim, half, y1), (-half, y0 + rim, rim - half, y1 - rim), (half - rim, y0 + rim, half, y1 - rim)):
        p.box(a, b, c, d, top, top + 0.034, "pipe")
    nx, ny = 4, max(round((y1 - y0) / 0.13), 2)
    for i in range(nx):
        for j in range(ny):
            k = (i * 5 + j * 3 + i * j) % 32
            if (i * 3 + j) % 7 == 3:
                continue
            w, l = (2 * half - 2 * rim) / nx, (y1 - y0 - 2 * rim) / ny
            a, b, h = -half + rim + i * w + 0.004, y0 + rim + j * l + 0.004, top + (0.012, 0.022, 0.028)[(i + 2 * j) % 3]
            crate(p, a, b, a + w - 0.008, b + l - 0.008, top, h, k)


def crate(p, x0, y0, x1, y1, z0, z1, k):
    """Case, sacks or bale: picture k of the strip on every side."""
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        p.quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], "crates", 1 / 32, k % 32 / 32)
    p.quad([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], "crates", 1 / 32, k % 32 / 32)


def stair(p, x, y0, z0, y1, z1, wide=0.05):
    """Steep ladder with handrails, foot at y0."""
    way = 1 if y1 > y0 else -1
    a, b = x - way * wide / 2, x + way * wide / 2
    p.quad([(b, y0, z0), (b, y1, z1), (a, y1, z1), (a, y0, z0)], "ladder", 0.10)
    p.quad([(a, y0, z0), (a, y1, z1), (b, y1, z1), (b, y0, z0)], "ladder", 0.10)
    for q in (a, b):
        tube(p, (q, y0, z0 + 0.05), (q, y1, z1 + 0.05), 0.0065, "white")


# The ship

STATIONS = ((3.6, 3.57, 3.49, 3.34, 3.08, 2.72, 2.1, 1.3, 0.3, -0.8, -1.5, -2.0, -2.4, -2.72, -3.0, -3.25, -3.48, -3.66, -3.77, -3.82),
            (3.6, 3.57, 3.45, 3.2, 2.72, 1.6, 0.0, -1.2, -2.0, -2.72, -3.1, -3.45, -3.7, -3.82), (3.6, 3.54, 3.3, 2.72, 0.0, -1.7, -2.72, -3.25, -3.6, -3.82))
HATCHES = ((-2.60, -2.16, 0.20), (-1.80, -1.24, 0.26), (-0.98, -0.69, 0.26), (0.62, 0.88, 0.26), (1.10, 1.70, 0.26), (2.02, 2.56, 0.25))
OPEN = 1
MASTS, POSTS = (-1.98, 1.86), (-1.11, 0.99)
TOP = 1.535


def boom(p, level, heel, head, lift):
    """Derrick with its topping lift."""
    if level:
        p.bar(heel, head, 0.028, "buff", caps=True)
    else:
        tube(p, heel, head, 0.017, "buff", 5, 0.012, cap=True)
        tube(p, head, lift, 0.0065, "dark")


def cargo_mast(p, level, hull, y, reach, raised=0):
    """Mast on its house with four derricks; those on the side raised (-1 bow, 1 stern) are at work."""
    z = hull.deck(y)
    roof, table = z + 0.13, z + 0.80
    p.box(-0.30, y - 0.115, 0.30, y + 0.115, z - 0.02, roof, "bulkhead", "deck_green")
    n = (10, 8, 4)[level]
    tube(p, (0, y, roof - 0.01), (0, y, table), 0.036, "buff", n, 0.027, s0=0.0)
    tube(p, (0, y, table), (0, y, TOP), 0.018, "buff", max(n - 4, 3), 0.010, cap=True)
    p.bar((-0.21, y, table), (0.21, y, table), 0.055, "buff", 0.032, caps=True)
    if level == 2:
        return
    for way, long in zip((-1, 1), reach):
        for side in (-1, 1):
            heel = np.array((side * 0.13, y + way * 0.085, roof + 0.035))
            if way == raised:
                head = heel + ((0.06 if side < 0 else 0.30) * side, way * long * 0.72, long * 0.80)
            else:
                head = np.array((side * 0.13, y + way * long, hull.deck(y + way * long) + 0.165))
            boom(p, level, heel, head, (side * 0.18, y, table))
            if level == 0:
                tube(p, heel - (0, 0, 0.04), heel, 0.014, "dark", 4)
                winch(p, side * 0.225, y + way * 0.062, roof, 0 if way < 0 else 180)
                if way == raised:
                    hook = (-0.02, y + way * long * 0.72, z + 0.36)
                    tube(p, head, hook, 0.0065, "dark")
        if level == 0 and way != raised:  # crutch for the stowed booms
            q = y + way * (long - 0.02)
            foot = hull.deck(q)
            for side in (-1, 1):
                tube(p, (side * 0.13, q, foot + 0.05), (side * 0.13, q, foot + 0.150), 0.010, "buff", 4)
            p.bar((-0.16, q, foot + 0.146), (0.16, q, foot + 0.146), 0.014, "buff", caps=True)
    if level == 0:
        if raised:  # sling of cargo on the hook of both runners
            x, q, h = hook
            crate(p, x - 0.055, q - 0.045, x + 0.055, q + 0.045, h - 0.13, h - 0.065, 1)
            for a, b in ((-1, -1), (1, 1)):
                tube(p, (x + a * 0.053, q + b * 0.043, h - 0.068), hook, 0.006, "rope")
        for side in (-1, 1):
            for way in (-1, 1):  # shrouds
                q = y + way * 0.15
                tube(p, (side * (hull.edge(q) - 0.012), q, hull.deck(q) + 0.05), (side * 0.20, y, table), 0.0065, "dark")
        p.box(-0.02, y - 0.036, 0.02, y - 0.008, TOP - 0.14, TOP - 0.105, "lamp", "dark")


def kingposts(p, level, hull, y, ways):
    """Pair of posts, which are ventilators too, with a tie beam; ways: (direction, length) of the derricks."""
    z = hull.deck(y)
    top = z + 0.86
    for side in (-1, 1):
        x = side * 0.33
        tube(p, (x, y, z - 0.01), (x, y, top), 0.030, "buff", (10, 5, 4)[level], 0.024, cap=level > 0)
        if level == 0:
            loft(p, [circle((x, y, top - 0.012), 0.024, 6), circle((x, y, top - 0.004), 0.044, 6), circle((x, y, top + 0.014), 0.026, 6)], "white", caps=(None, "white"))
            winch(p, side * 0.19, y, z + 0.004, 180 if ways[0][0] > 0 else 0)
        if level < 2:
            for way, long in ways:
                heel = (x - side * 0.01, y + way * 0.045, z + 0.13)
                head = (side * 0.30, y + way * long, hull.deck(y + way * long) + 0.150)
                boom(p, level, heel, head, (x, y + way * 0.02, top - 0.04))
                if level == 0:
                    tube(p, (head[0], head[1] - way * 0.02, head[2] - 0.175), (head[0], head[1] - way * 0.02, head[2] - 0.012), 0.010, "buff", 4)
    p.bar((-0.33, y, top - 0.08), (0.33, y, top - 0.08), 0.034, "buff", 0.044)


def island(p, level, d):
    """Superstructure amidships; returns where the smoke starts."""
    z = [d - 0.01, d + 0.155, d + 0.310, d + 0.465, d + 0.600]
    tier(p, 0.40, -0.60, 0.50, z[0], z[1], "house", "bulkhead", 0, "deck", (0.476, -0.635, 0.575))
    tier(p, 0.34, -0.565, 0.44, z[1], z[2], "house", None, 0.05 if level < 2 else 0, "deck", (0.470, -0.60, 0.53))
    tier(p, 0.27, -0.535, -0.13, z[2], z[3], "house", None, 0.05 if level < 2 else 0, "deck_green", (0.295, -0.56, -0.10))
    tier(p, 0.21, -0.515, -0.28, z[3], z[4], "bridge", "bridge", 0.05 if level < 2 else 0, "deck_green", (0.235, -0.545, -0.255), 0.052)
    p.box(-0.17, -0.07, 0.17, 0.42, z[2], z[2] + 0.085, "bulkhead", "deck_green")  # engine casing
    smoke = round_funnel(p, 0.09, z[2] + 0.080, d + 0.845, 0.125, (16, 14, 7)[level], pipes=level == 0)
    for side in (-1, 1):  # bridge wings with their bulwark
        x0, x1 = sorted((side * 0.290, side * 0.488))
        p.box(x0, -0.545, x1, -0.345, z[3] - 0.012, z[3] + 0.006, "white", "deck_green")
        if level == 2:
            p.box(side * 0.41 - 0.045, -0.12, side * 0.41 + 0.045, 0.50, z[2], z[2] + 0.10, "white", "tarpaulin")
            continue
        x0, x1 = sorted((side * 0.205, side * 0.492))
        p.box(x0, -0.549, x1, -0.537, z[3] + 0.006, z[3] + 0.078, "white")
        x0, x1 = sorted((side * 0.480, side * 0.492))
        p.box(x0, -0.537, x1, -0.345, z[3] + 0.006, z[3] + 0.078, "white")
        for y in (0.02, 0.37):
            davit_boat(p, side * 0.410, y, z[2] + 0.004, 0.32, level == 0)
    if level:
        if level == 1:
            tube(p, (0, -0.31, z[4]), (0, -0.31, z[4] + 0.34), 0.014, "white", 4)
            p.gable(-0.10, 0.265, 0.10, 0.40, z[2] + 0.08, z[2] + 0.105, z[2] + 0.140, "white", "glass")
            for side in (-1, 1):
                cowl(p, side * 0.235, -0.055, z[2], 0.027, 0.13, n=5)
        return smoke
    # signal mast, compass, canvas round the upper bridge
    tube(p, (0, -0.31, z[4]), (0, -0.31, z[4] + 0.36), 0.013, "white", 6, 0.009, True)
    p.bar((-0.15, -0.31, z[4] + 0.24), (0.15, -0.31, z[4] + 0.24), 0.014, "white", caps=True)
    p.bar((-0.055, -0.335, z[4] + 0.155), (0.055, -0.335, z[4] + 0.155), 0.012, "dark", 0.026, caps=True)  # radar
    p.box(-0.022, -0.34, 0.022, -0.30, z[4] + 0.125, z[4] + 0.144, "white")
    tube(p, (0, -0.45, z[4]), (0, -0.45, z[4] + 0.055), 0.014, "buff", 6, 0.017, True)
    for a, b in (((-0.225, -0.535), (0.225, -0.535)), ((0.225, -0.535), (0.225, -0.265)), ((0.225, -0.265), (-0.225, -0.265)), ((-0.225, -0.265), (-0.225, -0.535))):
        p.wall_of(a, b, z[4] + 0.004, z[4] + 0.056, "white")
        p.wall_of(b, a, z[4] + 0.004, z[4] + 0.056, "white")
    p.gable(-0.10, 0.265, 0.10, 0.40, z[2] + 0.08, z[2] + 0.105, z[2] + 0.140, "white", "glass")  # skylight
    for side in (-1, 1):
        cowl(p, side * 0.235, -0.055, z[2], 0.027, 0.13)
        cowl(p, side * 0.235, 0.215, z[2], 0.024, 0.10)
        tube(p, (side * 0.40, -0.46, z[2]), (side * 0.47, -0.46, z[3] - 0.01), 0.010, "white")  # wing prop
        x0, x1 = sorted((side * 0.478, side * 0.500))  # side lights in their screens
        p.box(x0, -0.50, x1, -0.43, z[3] + 0.022, z[3] + 0.056, "box_red" if side < 0 else "box_green", "dark")
        tube(p, (side * 0.43, -0.42, z[3]), (side * 0.43, -0.42, z[3] + 0.055), 0.009, "white", 4)
        p.box(side * 0.43 - 0.018, -0.440, side * 0.43 + 0.018, -0.404, z[3] + 0.055, z[3] + 0.092, "pipe", "dark")  # signal lamp
        for y in (-0.62, -0.32, -0.02, 0.28, 0.565):
            tube(p, (side * 0.466, y, d + 0.045), (side * 0.466, y, z[1] - 0.012), 0.008, "white")
        for y in (-0.585, -0.22, 0.15, 0.515):
            tube(p, (side * 0.460, y, z[1]), (side * 0.460, y, z[2] - 0.012), 0.008, "white")
        railing(p, [(side * 0.466, -0.625, z[1]), (side * 0.466, 0.565, z[1]), (side * 0.20, 0.565, z[1])], gap=0.24)
        railing(p, [(side * 0.460, -0.19, z[2]), (side * 0.460, -0.59, z[2]), (side * 0.27, -0.59, z[2])], gap=0.24)
        railing(p, [(side * 0.480, -0.345, z[3]), (side * 0.285, -0.345, z[3]), (side * 0.285, -0.11, z[3])], gap=0.24)
        stair(p, side * 0.17, 0.655, d, 0.575, z[1])
        stair(p, side * 0.10, 0.60, z[1], 0.53, z[2])
        stair(p, side * 0.40, -0.23, z[2], -0.345, z[3])
    railing(p, [(-0.460, 0.52, z[2]), (0.460, 0.52, z[2])], gap=0.24)
    railing(p, [(-0.285, -0.11, z[3]), (0.285, -0.11, z[3])], gap=0.24)
    return smoke


def forecastle(p, level, hull):
    z = hull.deck
    if level == 0:
        y = -3.10
        p.box(-0.12, y - 0.045, 0.12, y + 0.050, z(y) - 0.012, z(y) + 0.014, "dark")  # windlass
        tube(p, (-0.17, y, z(y) + 0.050), (0.17, y, z(y) + 0.050), 0.020, "rusty", 6, cap=True)
        for x in (-0.085, 0.045):
            tube(p, (x, y, z(y) + 0.050), (x + 0.040, y, z(y) + 0.050), 0.040, "rusty", 8, cap=True)
            tube(p, (x + 0.001, y, z(y) + 0.050), (x, y, z(y) + 0.050), 0.040, "rusty", 8, cap=True)
        p.box(-0.045, y + 0.010, 0.040, y + 0.075, z(y), z(y) + 0.075, "box_green")
        for side in (-1, 1):
            q = -3.36
            a, b = (side * 0.065, y - 0.03, z(y) + 0.060), (side * 0.09, q, z(q) + 0.010)
            p.panel([(v[0] + e, *v[1:]) for v, e in ((b, 0.011), (a, 0.011), (a, -0.011), (b, -0.011))], "chain")
            tube(p, (side * 0.09, q - 0.015, z(q) - 0.01), (side * 0.09, q - 0.015, z(q) + 0.016), 0.020, "dark", 6, cap=True)
            # anchor in its hawse
            q, h = -3.40, 0.46
            x = hull.skin(q, h)
            tube(p, (side * (x - 0.03), q, h + 0.03), (side * (x + 0.016), q, h + 0.03), 0.030, "dark", 8, cap=True)
            low = h - 0.075
            foot = hull.skin(q, low) + 0.016
            p.bar((side * (x + 0.020), q, h + 0.03), (side * foot, q, low), 0.018, "rusty")
            p.bar((side * foot, q - 0.042, low), (side * foot, q + 0.042, low), 0.026, "rusty", caps=True)
            for way in (-1, 1):
                p.bar((side * foot, q + way * 0.036, low), (side * (foot + 0.016), q + way * 0.046, low + 0.062), 0.024, "rusty", width_b=0.008)
            path = [(side * (hull.edge(q) - 0.018), q, z(q) + 0.010) for q in (-3.08, -2.735)]
            railing(p, path + [(side * 0.24, -2.735, z(-2.735) + 0.002)])
            bollards(p, side * (hull.edge(-2.90) - 0.055), -2.90, z(-2.90))
            bollards(p, side * (hull.edge(-3.42) - 0.050), -3.42, z(-3.42), side * -22)
            stair(p, side * 0.20, -2.645, z(-2.645), -2.725, z(-2.725))
            cowl(p, side * 0.19, -2.82, z(-2.82), 0.020, 0.075)
        railing(p, [(-0.17, -2.735, z(-2.735) + 0.002), (0.17, -2.735, z(-2.735) + 0.002)])
        p.box(-0.055, -2.88, 0.055, -2.78, z(-2.83) - 0.01, z(-2.83) + 0.065, "white", "dark")  # companion
        tube(p, (0, -3.72, z(-3.70)), (0, -3.76, z(-3.70) + 0.24), 0.008, "white", 4)
    elif level == 1:
        p.box(-0.13, -3.15, 0.13, -3.04, z(-3.1) - 0.01, z(-3.1) + 0.07, "rusty")


def poop(p, level, hull):
    z = hull.deck
    y0, y1 = 2.84, 3.20
    foot = z(3.02)
    tier(p, 0.25, y0, y1, foot - 0.02, foot + 0.13, "house", None, 0.03 if level < 2 else 0, "deck_green", (0.275, y0 - 0.025, y1 + 0.025))
    if level:
        return
    railing(p, [(hull.edge(q) * s - s * 0.018, q, z(q) + 0.010) for s, q in
                [(1, q) for q in (2.735, 3.08, 3.34, 3.48)] + [(1, 3.575), (-1, 3.575)] + [(-1, q) for q in (3.48, 3.34, 3.08, 2.735)]])
    railing(p, [(-0.24, 2.735, z(2.735) + 0.002), (0.24, 2.735, z(2.735) + 0.002)])
    roof = foot + 0.134
    railing(p, [(0.265, y0 - 0.015, roof), (0.265, y1 + 0.015, roof), (-0.265, y1 + 0.015, roof), (-0.265, y0 - 0.015, roof), (0.265, y0 - 0.015, roof)], 0.055, 0.27, (1.0,))
    for side in (-1, 1):
        cowl(p, side * 0.16, y0 + 0.07, roof, 0.022, 0.06, 180)
        bollards(p, side * (hull.edge(2.88) - 0.055), 2.88, z(2.88))
        bollards(p, side * (hull.edge(3.36) - 0.060), 3.36, z(3.36), side * 24)
        stair(p, side * 0.30, 2.645, z(2.645), 2.725, z(2.725))
    p.box(-0.075, 3.00, 0.075, 3.12, roof - 0.004, roof + 0.045, "crates", "tarpaulin")  # locker under canvas
    winch(p, 0, 3.32, z(3.32) + 0.004, 180)
    for x, r in ((-0.15, 0.036), (0.15, 0.030)):  # coils of hawser
        p.cylinder(x, 3.32, z(3.32) - 0.005, z(3.32) + 0.028, r, r * 0.9, 8, "rope", 0.3, cap="rope")
    tube(p, (0, 3.545, z(3.54)), (0, 3.60, z(3.54) + 0.26), 0.008, "white", 4)
