"""The model town_block_02, built by tools/3d/offices.py, which also paints its texture."""
from town_fittings import *
from models.town_block_01 import Block, BAY, SHOPS, LIP

O, W, N, S = 0.43, -0.215, 0.21, -0.21  # street fronts; yard side of the left row, of the back row, of the front row
WINDOW = (12.8, 2.70)  # the window alone in the strip mansard, for picture()


class Quarter(Block):
    """Plain houses: a-b is the street front of each, a on the left seen from outside."""

    def pitch(self, a, b, c, d, z0, z1, roof, seed=0.0):
        """Slope from the eaves a-b up to d-c. Brown tiles are the boards of a painted door, turned by a quarter."""
        n = 1 if self.level else 3 if roof == "brown" else 2
        for k in range(n):
            f, g = k / n, (k + 1) / n
            points = [(*along(p, q, h), z0 + (z1 - z0) * h) for p, q, h in ((a, d, f), (b, c, f), (b, c, g), (a, d, g))]
            if roof == "brown":
                uvs = [((413 + 21 * s) / 1024, t) for s, t in ((0, 0.52), (0, 0.94), (1, 0.94), (1, 0.52))]
                self.face(points, [self.sheet.uv("entrance", *uv) for uv in uvs])
            else:
                self.quad(points, roof, math.dist(a, b) * 0.8, seed, (0.0 if g == 1 else 0.1, 1.0))

    def plain(self, points):
        """Upright brick face without windows, painted with a pier between two of them; the first point is bottom left."""
        x, y, z = points[0]
        wide, high = (max(v) for v in zip(*((math.dist((x, y), p[:2]), p[2] - z) for p in points)))
        if wide > 0.25:
            uvs = [(math.dist((x, y), p[:2]) * 1.2, 0.06 - 0.4 * (p[2] - z)) for p in points]
        else:
            uvs = [((149 + 37 * math.dist((x, y), p[:2]) / wide) / 1024, (54 - 45 * (p[2] - z) / max(high, 0.08)) / 60) for p in points]
        self.face(points, [self.sheet.uv("brick", *uv) for uv in uvs])

    def stack(self, x, y, wide, deep, z0, z1, pots=2):
        """Chimney with pots in a row."""
        o = rect(x - wide / 2, y - deep / 2, x + wide / 2, y + deep / 2)
        for a, b in zip(o, o[1:] + o[:1]):
            self.plain([(*a, z0), (*b, z0), (*b, z1), (*a, z1)])
        self.lid(o, z1, "concrete")
        for k in range(pots if self.level == 0 else 0):
            f = (k + 0.5) / pots - 0.5
            self.lathe(x + f * wide * (wide > deep), y + f * deep * (deep > wide), [(0.009, z1), (0.006, z1 + 0.020)], 3, "tile", 0.1)

    def front(self, a, b, eaves, floors, wall, base, seed):
        if self.level == 2:
            return self.rows(a, b, [-0.05, eaves / 2, eaves] if eaves > 0.33 else [-0.05, eaves], wall, seed)
        n = floors if self.level == 0 else 1 if floors < 3 else 2
        self.rows(a, b, [-0.012, SHOPS], base, seed, 0.105 if base == "shop" else BAY)
        self.rows(a, b, [SHOPS + (eaves - SHOPS) * k / n for k in range(n + 1)], wall, seed + 2)

    def back(self, a, b, eaves, floors, seed):
        n = (floors + 1, 2, 1)[self.level]
        low = -0.012 if self.level < 2 else -0.05
        self.rows(a, b, [low] + [eaves * k / n for k in range(1, n + 1)], "brick", seed + 1)

    def home(self, a, b, deep, eaves, ridge, roof, floors, wall="brick", base="brick", ends=(None, None), seed=0):
        """House with its eaves to the street. ends: height from which each end wall shows; 0 gives it windows."""
        L, lip = self.level, LIP if self.level < 2 else 0.0
        (c, d), (e, f), (g, h) = beside(a, b, lip), beside(a, b, -deep / 2), beside(a, b, -deep)
        k, j = beside(a, b, -deep - lip)
        if base != "gate" or L == 2:
            self.front(a, b, eaves, floors, wall, base if base != "gate" else "brick", seed)
        self.back(h, g, eaves, floors, seed)
        self.pitch(c, d, f, e, eaves, ridge, roof, seed * 0.17)
        self.pitch(j, k, e, f, eaves, ridge, roof, seed * 0.23)
        if L == 0:
            self.quad([(*c, eaves - 0.016), (*d, eaves - 0.016), (*d, eaves), (*c, eaves)], "cornice", math.dist(a, b) * 0.6)
            self.quad([(*j, eaves - 0.010), (*k, eaves - 0.010), (*k, eaves), (*j, eaves)], "lead", 0.1)
        z = eaves + (ridge - eaves) * lip / (deep / 2 + lip)
        for low, p, m, q in ((ends[0], g, e, a), (ends[1], b, f, h)):
            if low is None:
                continue
            if L == 0:  # ends of the gutters
                up = 0.012 if low == 0 else 0
                for u in (q, p):
                    o = along(u, m, -2 * lip / deep)
                    face = [(*o, eaves - 0.016), (*u, eaves - 0.016), (*u, z + up), (*o, eaves + up / 2)]
                    self.quad(face if u == p else [face[1], face[0], face[3], face[2]], "concrete", 0.02)
            if low == 0:
                self.back(p, q, z, floors, seed + 2)
                self.plain([(*p, z), (*q, z), (*m, ridge)])
                if L == 0:  # coping
                    for u, v, y, w in ((q, m, z, ridge), (m, p, ridge, z)):
                        r, s = (tuple(i + n for i, n in zip(o, x)) for o, x in ((u, self.inward(p, q)), (v, self.inward(p, q))))
                        self.quad([(*u, y), (*v, w), (*v, w + 0.012), (*u, y + 0.012)], "concrete", 0.1)
                        self.quad([(*u, y + 0.012), (*v, w + 0.012), (*s, w), (*r, y)], "concrete", 0.1, 0.2)
            else:
                self.plain([(*p, low), (*q, low), (*q, z), (*m, ridge), (*p, z)])

    @staticmethod
    def inward(p, q, d=0.016):
        (x, y), _ = beside(p, q, -d)
        return x - p[0], y - p[1]

    def gabled(self, a, b, deep, eaves, ridge, roof, floors, wall="brick", base="brick", ends=(None, None), steps=0, seed=0):
        """Narrow house with its gable to the street."""
        L, d, c = self.level, *beside(a, b, -deep)
        m, n = along(a, b, 0.5), along(d, c, 0.5)
        self.front(a, b, eaves, floors, wall, base, seed)
        if L < 2:
            self.back(c, d, eaves, floors, seed)
        if L == 2 and eaves > 0.3:  # the wall below serves the whole row, see yard()
            self.plain([(*c, 0.245), (*d, 0.245), (*d, eaves), (*n, ridge), (*c, eaves)])
        else:
            self.plain([(*c, eaves), (*d, eaves), (*n, ridge)])
        self.pitch(d, a, m, n, eaves, ridge, roof, seed * 0.17)
        self.pitch(b, c, n, m, eaves, ridge, roof, seed * 0.23)
        for low, p, q in ((ends[0], d, a), (ends[1], b, c)):
            if low is not None:
                self.plain([(*p, low), (*q, low), (*q, eaves), (*p, eaves)])
        if L:
            return self.plain([(*a, eaves), (*b, eaves), (*m, ridge)])
        r, s = beside(a, b, -0.016)
        if steps:
            low = eaves
            for k in range(steps):
                f, g = 0.5 * k / steps, 0.5 * (k + 1) / steps
                high = eaves + (ridge - eaves) * (k + 1) / steps + 0.016
                t, u, v, w = (along(*line, h) for line, h in (((a, b), f), ((a, b), 1 - f), ((r, s), 1 - f), ((r, s), f)))
                self.plain([(*t, low), (*u, low), (*u, high), (*t, high)])
                for p, q in ((u, v), (v, w), (w, t)):
                    self.quad([(*p, low - 0.016 * (k > 0)), (*q, low - 0.016 * (k > 0)), (*q, high), (*p, high)], "concrete", 0.08)
                self.quad([(*x, high) for x in (t, u, v, w)], "concrete", 0.08)
                low = high
        else:
            up, x, y = 0.014, *(along(r, s, h) for h in (0, 0.5))
            self.plain([(*a, eaves), (*b, eaves), (*b, eaves + up), (*m, ridge + up), (*a, eaves + up)])
            for p, q, t, u, v, w in ((m, a, x, y, ridge, eaves), (b, m, y, s, eaves, ridge)):
                self.quad([(*p, v + up), (*q, w + up), (*t, w + up), (*u, v + up)], "concrete", 0.1)
                self.quad([(*u, v + up), (*t, w + up), (*t, w - 0.004), (*u, v - 0.004)], "concrete", 0.1)
        self.picture(along(a, b, 0.30), along(a, b, 0.70), eaves + 0.006, eaves + 0.062, "mansard", *WINDOW)

    def shed(self, a, b, deep, low, high, roof="lead", rows=False, strip="brick"):
        """Lean-to: a-b is its low front."""
        d, c = beside(a, b, -deep)
        foot = -0.012 if self.level < 2 else -0.05
        if rows:
            self.rows(a, b, [foot, low] if rows == 1 else [foot, low / 2, low], strip, 1)
        else:
            self.plain([(*a, foot), (*b, foot), (*b, low), (*a, low)])
        self.plain([(*b, foot), (*c, foot), (*c, high), (*b, low)])
        if self.level < 2:
            self.plain([(*d, foot), (*a, foot), (*a, low), (*d, high)])
        (e, f), z = beside(a, b, 0.008 if self.level == 0 else 0), low - (0.004 if self.level == 0 else 0)
        if roof == "brown":
            self.pitch(e, f, c, d, z, high, roof)
        else:
            self.quad([(*e, z), (*f, z), (*c, high), (*d, high)], roof, math.dist(a, b) * 0.6, 0.02)

    def door(self, a, b, f, kind=0):
        """Front door at fraction f of a wall: green, or brown with panes."""
        half = 0.021 / math.dist(a, b)
        c, d = beside(along(a, b, f - half), along(a, b, f + half), 0.004)
        s, wide, rows = ((936 / 1024, 48 / 1024, (0.30, 1.0)), (38 / 1024, 52 / 1024, (0.35, 0.95)))[kind]
        self.quad([(*c, 0.0), (*d, 0.0), (*d, 0.074), (*c, 0.074)], "entrance", wide, s, rows)


def gateway(p, a, b, deep, eaves, seed):
    """Lower floors of the coach house, with a way through to the yard."""
    x0, x1, high = -0.150, -0.055, 0.082
    y0, y1 = a[1], a[1] + deep
    if p.level:
        p.front(a, b, eaves, 2, "brick", "brick", seed)
        return p.picture((x0, y0), (x1, y0), 0.0, high, "entrance", 8, 3)
    p.rows(a, b, [SHOPS, (SHOPS + eaves) / 2, eaves], "brick", seed)
    p.rows(a, (x0, y0), [-0.012, SHOPS], "brick", seed)
    p.plain([(x1, y0, -0.012), (*b, -0.012), (*b, SHOPS), (x1, y0, SHOPS)])
    for y, s in ((y0, 1), (y1 + 0.002, -1)):  # arch, on both sides
        c, d = (x0, x1)[::s]
        cut = 0.026 * s
        p.quad([(c, y, high), (d, y, high), (d, y, SHOPS), (c, y, SHOPS)], "concrete", 0.1)
        p.face([(c, y, high - 0.022), (c + cut, y, high), (c, y, high)], [p.sheet.uv("concrete", t, 0.5) for t in (0, 0.02, 0.01)])
        p.face([(d, y, high - 0.022), (d, y, high), (d - cut, y, high)], [p.sheet.uv("concrete", t, 0.5) for t in (0, 0.02, 0.01)])
    p.plain([(x0, y0, -0.012), (x0, y1, -0.012), (x0, y1, high), (x0, y0, high)])
    p.plain([(x1, y1, -0.012), (x1, y0, -0.012), (x1, y0, high), (x1, y1, high)])
    p.quad([(x0, y1, high), (x1, y1, high), (x1, y0, high), (x0, y0, high)], "roof", 0.05, 0.04)


def yard(p):
    """Ground, workshop, garden and what stands about."""
    L = p.level
    if L == 2:
        for x0, x1, y in ((0.0, 0.25, N), (0.25, O, 0.0)):
            p.quad([(x0, -0.25, 0.004), (x1, -0.25, 0.004), (x1, y, 0.004), (x0, y, 0.004)], "roof", 0.12, 0.02)
        p.quad([(0.25, -O, 0.004), (O, -O, 0.004), (O, -0.25, 0.004), (0.25, -0.25, 0.004)], "grass", 0.12, 0, (0.04, 0.46))
        p.rows((W, S), (W, N), [-0.05, 0.245], "brick")  # backs of the left row
        return p.shed((0.240, 0.0), (0.425, 0.0), N, 0.075, 0.130)
    ys = p.cuts(-0.46, 0.46)
    for k, (s, n) in enumerate(zip(ys, ys[1:])):
        p.quad([(-0.46, s, 0.010), (0.46, s, 0.010), (0.46, n, 0.010), (-0.46, n, 0.010)], "paving", 0.6, k * 0.375)
    p.walls(rect(-0.46, -0.46, 0.46, 0.46), -0.12, 0.010, "concrete")
    p.quad([(W, S, 0.018), (O, S, 0.018), (O, N, 0.018), (W, N, 0.018)], "roof", 0.12, 0.02)
    p.quad([(0.185, -0.42, 0.024), (0.42, -0.42, 0.024), (0.42, -0.10, 0.024), (0.185, -0.10, 0.024)], "grass", 0.15, 0, (0.04, 0.46))
    a, b = (0.240, 0.045), (0.425, 0.045)
    p.shed(a, b, 0.165, 0.080, 0.130, "roof" if L == 0 else "lead")
    p.tree(0.105, -0.095, 0.066, 0.018)
    # Garden wall, open towards the workshop.
    outer, w = [(0.16, -O), (O, -O), (O, -0.075)], 0.012
    inner = [(0.16, w - O), (O - w, w - O), (O - w, -0.075)]
    for c, d, e, f in zip(outer, outer[1:], inner, inner[1:]):
        for u, v, z in ((c, d, 0.050), (f, e, 0.0495)):
            p.plain([(*u, 0.0), (*v, 0.0), (*v, z), (*u, z)])
        p.quad([(*c, 0.050), (*d, 0.050), (*f, 0.050), (*e, 0.050)], "concrete", 0.2)
    if L:
        return
    p.quad([(O, -0.075, 0.0), (O - 0.012, -0.075, 0.0), (O - 0.012, -0.075, 0.050), (O, -0.075, 0.050)], "concrete", 0.02)
    p.picture(along(a, b, 0.04), along(a, b, 0.48), 0.0, 0.074, "entrance", 8, 3)
    p.picture(along(a, b, 0.54), along(a, b, 0.96), 0.0, 0.074, "entrance", 8, 6)
    p.crate(0.285, 0.090, 0.375, 0.155, 0.085, 0.128, "canopy", 16, 0, 2)  # skylight
    for k in range(5):  # beds
        x = 0.215 + k * 0.040
        low, high = -0.395 + 0.03 * (k == 0), -0.205
        strip, rows = (("flowers", (0, 1)), ("leaves", (0, 0.6)), ("grass", (0.6, 0.9)))[k % 3]
        for e, s, n in ((x - 0.014, high, low), (x + 0.014, low, high)):
            p.quad([(e, s, 0.024), (e, n, 0.024), (x, n, 0.042), (x, s, 0.042)], strip, 0.25, k * 0.13, rows)
        p.face([(x - 0.014, low, 0.024), (x + 0.014, low, 0.024), (x, low, 0.042)], [p.sheet.uv(strip, s, rows[1]) for s in (0, 0.02, 0.01)])
    p.shed((0.225, -0.165), (0.300, -0.165), 0.040, 0.034, 0.048, "canopy")  # cold frame
    p.tree(0.385, -0.140, 0.036, 0.024)
    # Washing on a line, and crates.
    y, posts = -0.02, (-0.105, 0.045)
    for x in posts:
        p.lathe(x, y, [(0.005, 0.010), (0.004, 0.092)], 3, "scaffold", 0.02, rows=(0.9, 1))
    p.beam((posts[0], y, 0.088), (posts[1], y, 0.088), 0.005, "concrete", 0.1)
    for x, wide, long, strip, s in ((-0.092, 0.040, 0.046, "concrete", 0.1), (-0.044, 0.026, 0.034, "shop", 0.504), (-0.010, 0.044, 0.050, "concrete", 0.4)):
        for x0, x1, d in ((x, x + wide, -0.0035), (x + wide, x, 0.0035)):
            p.quad([(x0, y + d, 0.088 - long), (x1, y + d, 0.088 - long), (x1, y + d, 0.090), (x0, y + d, 0.090)], strip, 0.04, s, (0.19, 0.36))
    for x, y, r, z0, z1 in ((0.190, 0.095, 0.014, 0.010, 0.046), (0.190, 0.130, 0.014, 0.010, 0.046), (0.190, 0.112, 0.013, 0.046, 0.078)):
        p.crate(x - r, y - r, x + r, y + r, z0, z1, "scaffold", 32, 1, 2, (0.86, 1.0))


def build(sheet, level):
    """Old town block, plain brick houses of about 1880 round a yard open to the front right. Fills one cell of the city grid."""
    p, L = Quarter(sheet, level), level
    # Corner house with the pub.
    c = 0.075 if L < 2 else 0
    corner = [(-O, -O + c), (-O + c, -O)] if c else [(-O, -O)]
    outline, eaves = [(-O, S), *corner, (W, -O), (W, S)], 0.325
    for k, (a, b) in enumerate(zip(outline[:-1], outline[1:-1])):
        p.front(a, b, eaves, 3, "brick", "shop", (3, 4, 0)[k])
    for a, b in ((outline[-2], outline[-1]), (outline[-1], outline[0])):
        p.plain([(*a, 0.20), (*b, 0.20), (*b, eaves), (*a, eaves)])
    if L < 2:
        low, high = grow(outline, LIP), grow(outline, -0.045)
        for k, a in enumerate(low):
            j = (k + 1) % len(low)
            p.pitch(a, low[j], high[j], high[k], eaves, 0.382, "tile", k * 0.2)
        p.pyramid(high, 0.382, 0.435, "tile", 0.10)
    else:
        p.pyramid(outline, eaves, 0.435, "tile", 0.18)
    # Corner house with the flat roof.
    flat, top = [(-O, N), (W, N), (W, O), (-O, O)], 0.345
    p.front(flat[2], flat[3], top, 3, "brick", "brick", 1)
    p.front(flat[3], flat[0], top, 3, "brick", "brick", 4)
    for a, b in (flat[:2], flat[1:3]):
        p.plain([(*a, 0.22), (*b, 0.22), (*b, top), (*a, top)])
    p.top(flat, top, 0.007, 0.026)
    # Left row, from the back to the front: gables.
    ys = (N, 0.070, -0.070, S)
    p.gabled((-O, ys[0]), (-O, ys[1]), O + W, 0.245, 0.340, "brown", 2, ends=(None, None), seed=1)
    p.gabled((-O, ys[1]), (-O, ys[2]), O + W, 0.320, 0.415, "tile", 3, "stone", "shop", (0.23, 0.23), 3, 2)
    p.gabled((-O, ys[2]), (-O, ys[3]), O + W, 0.245, 0.345, "brown", 2, ends=(None, None), seed=5)
    # Back row, seen from the street from left to right.
    xs = (O, 0.205, 0.010, W)
    p.home((xs[0], O), (xs[1], O), O - N, 0.250, 0.360, "brown", 2, ends=(0, None), seed=3)
    p.home((xs[1], O), (xs[2], O), O - N, 0.350, 0.470, "slate", 3, base="shop", ends=(0.24, 0.31), seed=0)
    p.home((xs[2], O), (xs[3], O), O - N, 0.320, 0.430, "tile", 3, "stone", ends=(None, 0.32), seed=4)
    # Front row: coach gateway and a taller house at the end.
    g, h, e = (W, -O), (-0.015, -O), (0.160, -O)
    p.home(g, h, O + S, 0.245, 0.355 if L < 2 else 0.325, "brown", 2, base="gate", ends=(0.22 if L < 2 else None, None), seed=2)
    if L < 2:
        gateway(p, g, h, O + S, 0.245, 2)
    p.home(h, e, O + S, 0.325, 0.435, "tile", 3, ends=(0.23, 0), seed=5)
    yard(p)
    if L == 2:
        return [p.finish("town_block2")]
    stacks = [(0.010, 0.320, 0.028, 0.080, 0.38, 0.525), (0.205, 0.320, 0.028, 0.080, 0.30, 0.525), (0.410, 0.320, 0.028, 0.070, 0.30, 0.420),
              (-0.015, -0.320, 0.028, 0.080, 0.30, 0.500), (-0.300, -0.070, 0.080, 0.028, 0.24, 0.460), (-0.300, 0.070, 0.080, 0.028, 0.24, 0.460),
              (-0.245, S - 0.016, 0.055, 0.028, 0.32, 0.480)]
    for s in stacks if L == 0 else stacks[:6]:
        p.stack(*s)
    # Back extensions.
    for a, b, deep, low, high, roof, rows in (((-0.150, -0.175), (-0.150, -0.075), 0.065, 0.135, 0.170, "lead", 2), ((-0.140, 0.080), (-0.140, 0.195), 0.075, 0.085, 0.120, "brown", 1),
                                              ((0.030, 0.130), (0.130, 0.130), 0.080, 0.165, 0.210, "tile", 2)):
        p.shed(a, b, deep, low, high, roof, rows)
    # Water tank.
    x, y = -0.345, 0.335
    p.lathe(x, y, [(0.036, 0.385), (0.036, 0.445), (0, 0.465)] if L == 0 else [(0.036, 0.35), (0.036, 0.445), (0, 0.465)], 8 if L == 0 else 5, "metal", 0.4)
    if L:
        return [p.finish("town_block1")]
    p.lid(p.circle(x, y, 0.036, 8), 0.385, "metal", up=False)
    for i in (-1, 1):
        for j in (-1, 1):
            p.lathe(x + i * 0.022, y + j * 0.022, [(0.004, 0.345), (0.004, 0.388)], 3, "bronze", 0.02)
    p.crate(-0.285, 0.255, -0.235, 0.300, 0.340, 0.392, "brick", 24, 0, 0, BRICK, "roof")  # head of the stairs
    for a, b, eaves, count in (((xs[2], O), (xs[3], O), 0.320, 2), ((xs[1], O), (xs[2], O), 0.350, 1), ((W, N), (xs[2], N), 0.320, 2), (h, e, 0.325, 2), ((0.160, S), (-0.015, S), 0.325, 1)):
        p.windows(a, b, eaves, count, False)
    for a, b, f, kind in (((-O, N), (-O, 0.07), 0.25, 0), ((-O, -0.07), (-O, S), 0.75, 1), (h, e, 0.5, 0), ((xs[0], O), (xs[1], O), 0.5, 1), ((xs[2], O), (xs[3], O), 0.5, 0), ((W, O), (-O, O), 0.5, 1), (g, h, 0.875, 1)):
        p.door(a, b, f, kind)
    for a, b, n, j, bay in ((outline[0], outline[1], 1, 0, 3), (outline[2], outline[3], 1, 0, 0), ((xs[1], O), (xs[2], O), 2, 0, 0), ((-O, 0.07), (-O, -0.07), 1, 0, 3)):
        p.awning(along(a, b, (j + 0.04) / n), along(a, b, (j + 0.96) / n), SHOPS * 0.86, SHOPS * 0.60, 0.022, bay)
    p.bay((0.040, -O), (0.125, -O), [SHOPS + (0.325 - SHOPS) * k / 3 for k in range(3)], "stone", 0)
    x = -O + c / 2  # sign of the pub, across the corner
    for s in (1, -1):
        a, b = ((x - 0.022 + 0.001 * s, x - 0.022 - 0.001 * s), (x + 0.001 * s, x - 0.001 * s))[::s]
        p.quad([(*a, 0.112), (*b, 0.112), (*b, 0.150), (*a, 0.150)], "sign", 0.03, 0.1)
    obj = p.finish("town_block0")
    # Crowns are round, whatever the angle between their faces.
    top, pixels = sheet.strips["leaves"]
    low, high = 1 - (top + pixels) / sheet.size, 1 - top / sheet.size
    uv, soft = obj.data.uv_layers[0].data, set()
    for f in obj.data.polygons:
        if all(low < uv[k].uv[1] < high for k in f.loop_indices):
            soft.update(f.edge_keys)
    for edge in obj.data.edges:
        if edge.key in soft:
            edge.use_edge_sharp = False
    return [obj]
