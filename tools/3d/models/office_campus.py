"""The model office_campus, built by tools/3d/offices.py, which also paints its texture."""
from town_fittings import *
from models.centre_tower import Heights
from models.office_government import Ministry

CX, CY, R_OUT, R_IN = -0.22, 0.20, 0.42, 0.25  # the round main building
WHITE = ("mast", 0.06, (0.62, 0.92))
LAWN = ("grass", 0.07, (0.04, 0.46))
SOLAR = ("slate", 0.10, (0.15, 0.95))
GLASSROOF = ("canopy", 3 / 32, (0.0, 1.0))


class Campus(Heights):
    flat, dish = Ministry.flat, Ministry.dish

    def sweep(self, x, y, profile, ks, n, ends=None):
        """Round body over the sectors ks of n. profile: (radius, height, what covers the way to the next point), anticlockwise
        seen with the outside on the right; covers are (strip, repeat for one sector, rows). ends: strip that closes both ends."""
        at = lambda r, z, k: (x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n), z)
        for i, ((r, z, cover), (s, w, _)) in enumerate(zip(profile, profile[1:])):
            for k in ks if cover else ():
                strip, repeat, rows = cover
                self.quad([at(r, z, k), at(r, z, k + 1), at(s, w, k + 1), at(s, w, k)], strip, repeat, (k + i * 3) * repeat, rows)
        if ends:
            for k, turn in ((ks[0], 1), (ks[-1] + 1, -1)):
                self.face([at(r, z, k) for r, z, _ in profile][::turn], [self.sheet.uv(ends, r * 0.4, 0.7 - z) for r, z, _ in profile][::turn])

    def way(self, points, wide, n, strip="paving", z=0.0162, rows=(0.02, 0.60)):
        """Winding path through the points."""
        q = [np.array(v, float) for v in (points[0], *points, points[-1])]
        line = []
        for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
            line += [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in np.arange(n) / n]
        line.append(q[-1])
        side = []
        for i, v in enumerate(line):
            u = line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]
            side.append(np.array((-u[1], u[0])) / np.linalg.norm(u) * wide / 2)
        for i in range(len(line) - 1):
            a, b, c, d = line[i] - side[i], line[i + 1] - side[i + 1], line[i + 1] + side[i + 1], line[i] + side[i]
            self.quad([(*v, z) for v in (a, b, c, d)], strip, math.dist(line[i], line[i + 1]) * 0.6, i * 0.07, rows)

    def link(self, a, b, z0, z1, wide, strip="curtain", roof=WHITE):
        """Bridge from a to b; strip on both sides, roof in between (or the deck, if it is open)."""
        c, d = beside(a, b, wide / 2)
        f, e = beside(a, b, -wide / 2)
        long, density = math.dist(a, b), SCALE.get(strip, (1.0,))[0]
        for (g, h) in ((c, d), (e, f)):
            self.quad([(*g, z0), (*h, z0), (*h, z1), (*g, z1)], strip, long * density)
        self.quad([(*c, z1), (*d, z1), (*e, z1), (*f, z1)], roof[0], long, 0, roof[2])
        if self.level < 2:
            self.quad([(*d, z0), (*c, z0), (*f, z0), (*e, z0)], "concrete", long)

    def slanted(self, x0, y0, x1, y1, z0, z1, thick=0.006):
        """Roof of solar panels, z0 high in front and z1 at the back."""
        o = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)]
        self.quad(o, "slate", (x1 - x0) * 0.8, x0, (0.15, 0.95))
        if self.level < 2:
            low = [(x, y, z - thick) for x, y, z in o]
            self.quad(low[::-1], "metal", 0.3)
            for i in range(4):
                j = (i + 1) % 4
                self.quad([low[i], low[j], o[j], o[i]], WHITE[0], 0.2, 0, WHITE[2])

    def rim(self, outline, z0, z1, d):
        """White edge of a roof."""
        outer = grow(outline, d)
        for i in range(len(outer)):
            j = (i + 1) % len(outer)
            a, b, c, e = outer[i], outer[j], outline[j], outline[i]
            self.quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], WHITE[0], math.dist(a, b) * 0.8, i * 0.3, WHITE[2])
            self.quad([(*a, z1), (*b, z1), (*c, z1), (*e, z1)], WHITE[0], math.dist(a, b) * 0.8, i * 0.3, WHITE[2])

    def tree(self, x, y, size=0.05, ground=0.012):
        """Trunk and two leaning clumps of leaves, the smaller one with four sides."""
        if self.level:
            return super().tree(x, y, size, ground)
        turn = (x * 7 + y * 13) % 6
        self.lathe(x, y, [(0.007, ground - 0.008), (0.005, ground + size)], 3, "roof", 0.02)
        for sides, away, low, r, tall in ((5, 0.22, 0.55, 0.90, 1.25), (4, 0.42, 1.05, 0.68, 1.05)):
            a, z, r, tall = turn + sides * 2.9, ground + size * low, r * size, tall * size
            self.lathe(x + away * size * math.cos(a), y + away * size * math.sin(a), [(r * 0.92, z + tall * 0.12), (r * 0.80, z + tall * 0.66), (0, z + tall)],
                       sides, "leaves", 0.10, rows=(0, 1), turn=a)

    def poplar(self, x, y, size, ground=0.012):
        if self.level == 0:
            self.lathe(x, y, [(0.006, ground - 0.008), (0.005, ground + size * 0.6)], 3, "roof", 0.02)
            self.lathe(x, y, [(size * 0.42, ground + size * 0.4), (size * 0.52, ground + size * 1.3), (0, ground + size * 2.7)], 5, "leaves", 0.10, x, (0, 1), y * 9)
        elif self.level == 1:
            self.lathe(x, y, [(size * 0.55, ground + size * 0.4), (0, ground + size * 2.7)], 4, "leaves", 0.10, x, (0, 1), y * 9)


def ground(p):
    """Lawn, road, car park and yards in one layer."""
    L = p.level
    xs = [-0.90, -0.75, -0.50, -0.25, 0.0, 0.25, 0.375, 0.50, 0.75, 0.90]
    ys = [-0.90, -0.75, -0.625, -0.50, -0.25, 0.0, 0.25, 0.50, 0.75, 0.90]
    bays = {-0.90: (0.5, 0.03), -0.75: (0.5, 1.0), -0.625: (0.03, 0.5)}
    for j, (c, d) in enumerate(zip(ys, ys[1:])):
        for a, b in zip(xs, xs[1:]):
            low = [(a, c, 0.012), (b, c, 0.012), (b, d, 0.012), (a, d, 0.012)]
            if a == 0.25 and c < 0.5:
                p.quad(low[1:] + low[:1], "asphalt", (d - c) * 0.625, c * 0.625, (0.5, 1.0))
            elif a >= 0.375 and c in bays:
                p.quad(low, "asphalt", (b - a) * 0.625, a * 0.625, bays[c])
            elif a >= 0.375 and c >= -0.25 or a >= 0.0 and c >= 0.5:
                if (a, c) != (0.5, 0.5):  # below the laboratories
                    p.quad(low, "paving", (b - a) * 0.625, a * 0.625 + j * 0.375)
            else:
                p.quad(low, "grass", (b - a) * 0.6, a * 0.6 + j * 0.2, (0.04, 0.46))
    for line in ([(x, -0.90) for x in xs], [(0.90, y) for y in ys], [(x, 0.90) for x in xs[::-1]], [(-0.90, y) for y in ys[::-1]]):
        for a, b in zip(line, line[1:]) if L == 0 else [(line[0], line[-1])]:
            p.wall(a, b, -0.12, 0.012, "concrete", 0.25)
    if L < 2:
        n = (4, 2)[L]
        p.flat(-0.40, -0.585, 0.25, -0.465, 0.0205, "paving", 0.40)
        p.way([(-0.36, -0.52), (-0.42, -0.36), (-0.62, -0.30), (-0.745, -0.112)], 0.036, n)
        p.way([(-0.665, 0.10), (-0.70, 0.30), (-0.62, 0.50), (-0.60, 0.74)], 0.032, n)
        p.way([(-0.10, -0.58), (-0.06, -0.70), (-0.20, -0.82), (-0.40, -0.84), (-0.47, -0.90)], 0.032, n)
    if L == 0:
        p.way([(0.24, -0.02), (0.21, -0.20), (0.10, -0.30), (0.06, -0.47)], 0.032, 3)
        for k in range(5):  # crossing
            x = 0.258 + k * 0.023
            p.flat(x, -0.555, x + 0.013, -0.495, 0.018, "concrete", 0.03, 0.3, (0.0, 0.3))


def round_house(p):
    """Two storeys round a garden under a planted roof, a third one with solar panels over the rear half."""
    L = p.level
    n = (24, 12, 8)[L]
    f, a, b = 24 // n, R_OUT, R_IN
    out, inside, green = ("curtain", f / 8, (0, 1)), ("glass", f / 12, (0, 1)), (LAWN[0], LAWN[1] * f, LAWN[2])
    if L == 0:
        low = [(a, -0.02, out), (a, 0.090, None), (a + 0.016, 0.090, WHITE), (a + 0.016, 0.108, WHITE), (a, 0.112, out), (a, 0.192, None),
               (a + 0.018, 0.190, WHITE), (a + 0.018, 0.214, WHITE), (a - 0.012, 0.204, green), (b + 0.012, 0.204, WHITE), (b - 0.014, 0.214, WHITE),
               (b - 0.014, 0.190, None), (b, 0.192, inside), (b, 0.100, inside), (b, -0.02, None)]
        c, d = a - 0.030, b + 0.030
        high = [(c, 0.200, out), (c, 0.277, None), (c + 0.016, 0.275, WHITE), (c + 0.016, 0.297, WHITE), (c - 0.010, 0.290, ("roof", 0.02, (0, 1))),
                (d + 0.010, 0.290, WHITE), (d - 0.016, 0.297, WHITE), (d - 0.016, 0.275, None), (d, 0.277, inside), (d, 0.200, None)]
    elif L == 1:
        low = [(a, -0.10, out), (a, 0.100, out), (a, 0.190, None), (a + 0.018, 0.188, WHITE), (a + 0.018, 0.212, WHITE), (a - 0.014, 0.206, green),
               (b, 0.206, inside), (b, -0.05, None)]
        high = [(a - 0.03, 0.200, out), (a - 0.03, 0.277, None), (a - 0.014, 0.275, WHITE), (a - 0.014, 0.297, ("roof", 0.04, (0, 1))), (b + 0.014, 0.297, inside), (b + 0.014, 0.200, None)]
    else:
        out = ("ribbon", 1 / 4, (0, 1))  # its pale bands stand for the white ledges
        low = [(a + 0.015, -0.12, out), (a + 0.015, 0.105, out), (a + 0.015, 0.210, green), (b, 0.210, inside), (b, 0.0, None)]
        high = [(a - 0.02, 0.210, out), (a - 0.02, 0.297, SOLAR), (b + 0.02, 0.297, inside), (b + 0.02, 0.210, None)]
    p.sweep(CX, CY, low, range(n), n)
    p.sweep(CX, CY, high, range(n // 2), n, "concrete")
    if L == 2:
        return
    for r in (0.380, 0.330):  # solar panels
        row = [(r, 0.288, None), (r, 0.294, SOLAR), (r - 0.036, 0.310, ("metal", 0.03, (0, 1))), (r - 0.036, 0.288, None)]
        for ks in (range(1, 5), range(6, 11)) if L == 0 else (range(1, 5),):
            p.sweep(CX, CY, row, ks, n, "metal")
    for ks in (range(13, 17), range(19, 23)) if L == 0 else (range(7, 11),):  # roof lights
        p.sweep(CX, CY, [(0.362, 0.203, GLASSROOF), (0.335, 0.232, GLASSROOF), (0.308, 0.203, None)], ks, n, "canopy")
    if L == 0:
        for k in range(3):  # machines in the middle of the panels
            t = 2 * math.pi * (5.2 + 0.32 * k) / 24
            x, y = CX + (0.300 + 0.034 * k) * math.cos(t), CY + (0.300 + 0.034 * k) * math.sin(t)
            p.crate(x - 0.016, y - 0.014, x + 0.016, y + 0.014, 0.288, 0.315, side=4 + k, top=k)
        p.sweep(CX, CY, [(0.200, 0.018, ("paving", 0.03, (0.02, 0.6))), (0.170, 0.018, None)], range(10), 10)
    sides = (12, 8)[L]
    pond = p.circle(CX, CY, 0.085, sides)
    p.lathe(CX, CY, [(0.100, 0.0), (0.100, 0.030), (0.085, 0.030)], sides, "concrete", 0.6)
    p.lid(pond, 0.028 if L == 0 else 0.030, "water")
    if L == 0:
        p.lathe(CX, CY, [(0.016, 0.026), (0.006, 0.075), (0, 0.105)], 5, "fountain", 0.1, rows=(0, 1))
        for k in range(2):
            t = math.pi / 4 + math.pi * k
            p.disc(CX + 0.135 * math.cos(t), CY + 0.135 * math.sin(t), 0.019, 0.024, 6, 8)


def atrium(p):
    """Entrance hall under a glass vault in white ribs."""
    L = p.level
    x0, x1, y0, y1, z, rise = -0.335, -0.105, -0.475, -0.190, 0.080, 0.106
    mid, half, n = (x0 + x1) / 2, (x1 - x0) / 2, (8, 6, 3)[L]
    arch = [(mid + half * math.cos(math.pi * k / n), z + rise * math.sin(math.pi * k / n)) for k in range(n + 1)]
    for a, b in (((x1, y0), (x1, y1)), ((x0, y1), (x0, y0))):
        p.wall(a, b, -0.02 if L == 0 else -0.12, z, "glass", 4 / 12)
    for i, ((a, u), (b, v)) in enumerate(zip(arch, arch[1:])):
        p.quad([(a, y0, u), (a, y1, u), (b, y1, v), (b, y0, v)], "canopy", 9 / 32, i * 5 / 32)
    if L:
        p.wall((x0, y0), (x1, y0), -0.12, z, "glass", 3 / 12)
    p.face([(x, y0, h) for x, h in arch], [p.sheet.uv("canopy", (x - x0) * 1.1, 1 - (h - z) / rise) for x, h in arch])
    if L == 2:
        return
    for y in (y0, -0.340) if L == 0 else (y0,):
        for (a, u), (b, v) in zip(arch, arch[1:]):
            p.bar((a, y, u), (b, y, v), 0.014 if y == y0 else 0.009, ((a + b) / 2 - mid, 0, (u + v) / 2 - z), WHITE[0], WHITE[1], 0, WHITE[2])
    if L:
        return
    for k, kind in enumerate((1, 4)):
        a = x0 + half * k
        p.quad([(a, y0, 0.0), (a + half, y0, 0.0), (a + half, y0, z), (a, y0, z)], "entrance", 1 / 8, kind / 8)
    p.crate(mid - 0.080, y0 - 0.050, mid + 0.080, y0 + 0.004, 0.082, 0.091, WHITE[0], 12, 1, 2, WHITE[2])
    for x in (mid - 0.070, mid + 0.070):
        p.lathe(x, y0 - 0.042, [(0.005, 0.012), (0.005, 0.084)], 3, "metal", 0.03)


def laboratories(p):
    """Three storeys served by towers with stacks, ducts and pipes on the roof, gas tanks at the side."""
    L = p.level
    x0, y0, x1, y1, z = 0.40, 0.46, 0.80, 0.80, 0.312
    o = rect(x0, y0, x1, y1)
    p.storeys(o, -0.02 if L == 0 else -0.12, z, "ribbon", 3, 1)
    p.top(o, z, 0.012, 0.024)
    deck = z + (0.002 if L == 0 else 0.024 if L == 1 else 0)
    towers = [(x, y0 - 0.050, y0 + 0.012) for x in (0.425, 0.565, 0.705)] + [(x, y1 - 0.012, y1 + 0.050) for x in (0.495, 0.635)]
    for i, (x, c, d) in enumerate(towers if L < 2 else towers[:3]):
        p.crate(x, c, x + 0.070, d, -0.02 if L == 0 else -0.12, 0.390, "concrete", 12, i, 2)
        if L == 0:
            p.quad([(x + 0.027, c - 0.003, 0.02), (x + 0.043, c - 0.003, 0.02), (x + 0.043, c - 0.003, 0.370), (x + 0.027, c - 0.003, 0.370)], "glass", 1 / 12, i / 12, (0.15, 0.7))
        for u in (0.020, 0.050) if L == 0 else (0.035,) if L == 1 else ():
            p.lathe(x + u, (c + d) / 2, [(0.011, 0.388), (0.010, 0.460 + 0.02 * (i % 2)), (0, 0.455)], 4 - L, "metal", 0.1)
    if L == 2:
        return p.crate(0.47, 0.57, 0.73, 0.70, z, z + 0.060, "plant", 8, 2, lid="roof")
    p.crate(0.455, 0.595, 0.585, 0.695, deck, z + 0.066, "plant", 8, 2, lid="lead")
    p.crate(0.640, 0.595, 0.740, 0.695, deck, z + 0.052, "plant", 8, 2, lid="metal")
    if L == 0:
        for k in range(3):  # ducts from the machines to the towers
            x = (0.460, 0.600, 0.740)[k]
            p.crate(x - 0.012, y0 + 0.010, x + 0.012, 0.597, deck, z + 0.032, side=8, top=9)
        p.crate(0.583, 0.630, 0.642, 0.660, deck, z + 0.040, side=9, top=10)
        for k in range(4):
            p.lathe(0.655 + 0.018 * k, 0.725, [(0.0065, deck), (0.0055, z + 0.115)], 4, "metal", 0.1)
        p.crate(0.647, 0.715, 0.735, 0.735, deck, z + 0.020, "concrete", 12, 1, 1)
        for x, y in ((0.490, 0.645), (0.548, 0.645), (0.690, 0.645)):
            p.disc(x, y, z + (0.068 if x < 0.6 else 0.054) + 0.002, 0.024, 2, 8)
        p.crate(0.430, 0.725, 0.560, 0.770, deck, z + 0.018, "metal", 12, 3, lid="canopy")
    for y in (0.500, 0.590):  # tanks
        p.lathe(0.850, y, [(0.030, 0.0), (0.030, 0.185), (0.018, 0.205), (0, 0.210)][:4 - L] if L == 0 else [(0.030, 0.0), (0.030, 0.190), (0, 0.210)], 8 - 2 * L, WHITE[0], 0.2, rows=(0.55, 0.98))
        if L == 0:
            p.beam((0.850, y, 0.150), (x1, y, 0.150), 0.009, "metal", 0.05)
    if L == 0:
        for y in (0.665, 0.690, 0.715):  # pipes down the wall
            p.beam((x1 + 0.008, y, 0.0), (x1 + 0.008, y, z + 0.030), 0.010, ("mast", "metal", "copper")[int(y * 40) % 3], 0.05)
        p.picture((x0, 0.70), (x0, 0.60), 0.012, 0.094, "entrance", 8, 5)
        p.crate(0.828, 0.670, 0.880, 0.740, 0.0, 0.070, side=13, top=12)


def workshop(p):
    """Trial hall with a saw-tooth roof behind the round house."""
    L = p.level
    x0, y0, x1, y1, low, high, n = 0.0, 0.645, 0.32, 0.86, 0.110, 0.172, (4, 4, 2)[L]
    o = rect(x0, y0, x1, y1)
    for i, a in enumerate(o):
        p.wall(a, o[(i + 1) % 4], -0.02 if L == 0 else -0.12, low, "ribbon" if i % 2 == 0 else "concrete", 0.5)
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        p.quad([(a, y1, low), (a, y0, low), (a, y0, high), (a, y1, high)], "canopy", 7 / 32, k * 0.2)
        p.quad([(a, y0, high), (b, y0, low), (b, y1, low), (a, y1, high)][1:] + [(a, y0, high)], "slate" if k % 2 else "lead", 0.2)
        for tri in ([(a, y0, low), (b, y0, low), (a, y0, high)], [(b, y1, low), (a, y1, low), (a, y1, high)]):
            p.face(tri, [p.sheet.uv("concrete", *q) for q in ((0, 1), (0.06, 1), (0, 0))])
    if L == 0:
        p.rim(o, low - 0.012, low + 0.004, 0.008)
        p.picture((0.10, y0), (0.21, y0), 0.010, 0.094, "entrance", 8, 6, 0.004)
        p.crate(0.225, 0.590, 0.300, 0.640, 0.0, 0.050, "plant", 16, 14, 12)
    p.link((x1 - 0.002, 0.735), (0.402, 0.735), 0.012 if L == 0 else 0.0, 0.092, 0.060, "glass")


def data_centre(p):
    """Closed box with a lit line, rows of cooling units on the roof, generators in front."""
    L = p.level
    x0, y0, x1, y1, z = 0.46, -0.17, 0.86, 0.24, 0.175
    o = rect(x0, y0, x1, y1)
    p.walls(o, -0.02 if L == 0 else -0.12, z, "concrete")
    if L == 2:
        p.lid(o, z, "roof")
        for y in (-0.10, 0.06):
            p.crate(0.50, y, 0.82, y + 0.09, z, z + 0.046, "plant", 4, 1, 0)
        return
    p.rim(o, z - 0.020, z + 0.014, 0.010)
    p.lid(o, z + 0.014, "roof")
    top = z + 0.014
    if L == 0:
        for i in (0, 1, 3):  # lit line and wall panels standing out
            a, b = beside(o[i], o[(i + 1) % 4], 0.004)
            p.quad([(*a, 0.128), (*b, 0.128), (*b, 0.137), (*a, 0.137)], "neon", 0.1, 5 / 8 + 0.01, (0.3, 0.7))
        p.ribs(o[0], o[1], 0.0, 0.122, 5, 0.012, 0.010, "metal")
        p.ribs(o[3], o[0], 0.0, 0.122, 5, 0.012, 0.010, "metal")
    for j, y in enumerate((-0.145, -0.025, 0.095)):
        if L:
            p.crate(0.485, y, 0.835, y + 0.072, top, top + 0.044, "plant", 4, 1, 0)
            continue
        for k in range(5):
            x = 0.485 + 0.073 * k
            if (j, k) != (2, 4):
                p.crate(x, y, x + 0.058, y + 0.072, top, top + 0.044, side=4 + (j + k) % 4, top=(j * 3 + k) % 4)
        if j < 2:
            p.crate(0.480, y + 0.086, 0.845, y + 0.102, top, top + 0.016, "plant", 4, 2, 2)
    p.crate(0.775, 0.105, 0.840, 0.215, top, top + 0.066, "concrete", 12, 1, lid="lead")
    for k in range(3):  # generators
        x = 0.500 + 0.118 * k
        p.crate(x, -0.262, x + 0.098, -0.212, 0.0, 0.062, "plant", 16, 12 + k, 13)
        if L == 0:
            p.lathe(x + 0.080, -0.237, [(0.007, 0.060), (0.006, 0.105)], 4, "metal", 0.05)
            p.disc(x + 0.035, -0.237, 0.064, 0.020, 2, 8)
    if L == 0:
        p.picture((x0, 0.17), (x0, 0.06), 0.010, 0.098, "entrance", 8, 1)
        p.crate(x0 - 0.045, 0.050, x0 + 0.001, 0.180, 0.104, 0.113, WHITE[0], 12, 1, 2, WHITE[2])


def bridges(p):
    """Glazed footbridge from the round house over the road to the laboratories, an open one to the data centre."""
    L = p.level
    p.link((0.128, 0.345), (0.402, 0.555), 0.112, 0.186, 0.056)
    if L == 0:
        a, b = (0.128, 0.345), (0.402, 0.555)
        for side in (1, -1):  # white edges
            c, d = beside(a, b, side * 0.028)
            p.bar((*c, 0.186), (*d, 0.186), 0.012, (c[0] - a[0], c[1] - a[1], 0), *WHITE[:2], 0, WHITE[2])
            p.bar((*c, 0.114), (*d, 0.114), 0.012, (c[0] - a[0], c[1] - a[1], 0), *WHITE[:2], 0, WHITE[2])
        for f in (0.36, 0.76):
            x, y = along(a, b, f)
            p.lathe(x, y, [(0.011, 0.0), (0.011, 0.113)], 4, "concrete", 0.1)
    if L < 2:
        x, y0, y1, z = 0.670, 0.238, 0.462, 0.125
        p.crate(x - 0.021, y0, x + 0.021, y1, z - 0.012, z, "concrete", 6, 1, 1)
        if L == 0:
            for d in (-0.021, 0.021):
                p.crate(x + d - 0.003, y0, x + d + 0.003, y1, z, z + 0.026, "balcony", 5, 1, 1)
            p.lathe(x, 0.345, [(0.010, 0.0), (0.010, z - 0.010)], 4, "concrete", 0.1)


def lake(p):
    """Lake with fountains, a jetty and reeds."""
    L = p.level
    n = (18, 12, 7)[L]
    o = []
    for k in range(n):
        t = 2 * math.pi * k / n
        f = 1 + 0.13 * math.cos(2 * t + 0.5) + 0.09 * math.cos(3 * t - 1.2)
        o.append((-0.640 + 0.200 * f * math.cos(t), -0.590 + 0.190 * f * math.sin(t)))
    p.lid(o, 0.022, "water")
    if L == 2:
        return
    p.ring(grow(o, 0.018), o, 0.024, "concrete")
    if L:
        return
    p.crate(-0.580, -0.558, -0.395, -0.528, 0.020, 0.038, "scaffold", 6, 1, 1, (0.86, 1.0))
    p.crate(-0.610, -0.590, -0.560, -0.496, 0.020, 0.0385, "scaffold", 10, 3, 3, (0.86, 1.0))
    p.crate(-0.606, -0.500, -0.570, -0.496, 0.038, 0.060, "balcony", 24, 1, 1)
    for x, y, h in ((-0.70, -0.620, 0.130), (-0.735, -0.590, 0.085), (-0.665, -0.655, 0.085)):
        p.lathe(x, y, [(0.012, 0.020), (0.005, 0.02 + h * 0.6), (0, 0.02 + h)], 4, "fountain", 0.1, rows=(0, 1))
    p.ride(-0.560, -0.632, 0.026, [(-0.026, 0.026, -0.034, 0.034, -0.004, 0.022, 0.036, ("traffic", 0.03, 0.04, (0.90, 1.0)), ("scaffold", 0.05, 0.02, (0.86, 1.0)))])  # rowing boat
    for x, y, r in ((-0.815, -0.660, 0.020), (-0.790, -0.480, 0.018), (-0.560, -0.742, 0.020)):  # reeds
        p.lathe(x, y, [(r, 0.016), (0, 0.055)], 4, "leaves", 0.1, x)


def car_park(p):
    """Bays under solar roofs, gate with lodge and barrier, shuttle at its stop, bicycle shed."""
    L = p.level
    roofs = [(0.420, -0.612, 0.625, -0.515), (0.645, -0.612, 0.850, -0.515), (0.645, -0.862, 0.850, -0.775)]
    for x0, y0, x1, y1 in roofs:
        if L == 2:
            p.crate(x0, y0, x1, y1, 0.0, 0.090, "slate", 8, 1, 1, SOLAR[2])
            continue
        p.slanted(x0, y0, x1, y1, 0.076, 0.108)
        for x in (x0 + 0.020, x1 - 0.028) if L == 0 else ():
            p.lathe(x, y1 - 0.020, [(0.006, 0.0), (0.006, 0.098)], 3, "metal", 0.03)
    if L == 2:
        return
    p.hedge(0.385, -0.898, 0.890, -0.876, 0.0, 0.040)
    p.hedge(0.872, -0.870, 0.896, -0.500, 0.0, 0.040)
    p.hedge(0.390, -0.497, 0.896, -0.475, 0.0, 0.036)
    if L:
        p.crate(0.41, -0.86, 0.60, -0.79, 0.012, 0.042, "traffic", 8, 3, 3, (0.12, 0.42))
        return p.crate(0.180, -0.850, 0.236, -0.785, 0.0, 0.080, "glass", 12, 2, lid="concrete")
    for y, row in ((-0.822, "12.30..2.0"), (-0.572, "3..02.13.")):
        for k, colour in enumerate(row):
            if colour != ".":
                p.car(0.400 + 0.05 * k, y, int(colour), True, 1 if (k + int(colour)) % 3 else -1)
    p.car(0.520, -0.690, 2)
    p.car(0.345, -0.300, 0, True)
    # Gate.
    p.crate(0.180, -0.850, 0.236, -0.785, 0.0, 0.078, "glass", 12, 2)
    p.crate(0.168, -0.865, 0.255, -0.772, 0.078, 0.088, WHITE[0], 16, 1, 2, WHITE[2])
    p.crate(0.238, -0.823, 0.250, -0.809, 0.0, 0.046, "metal", 32)
    p.crate(0.240, -0.820, 0.368, -0.812, 0.040, 0.049, "mast", 16, 2, 2)
    # Shuttle bus and its shelter.
    p.ride(0.285, -0.390, 0.046, [(-0.078, 0.078, -0.075, 0.074, 0.003, 0.014, 0.070, ("traffic", 1 / 8, 1 / 8, (0.5, 1.0)), ("traffic", 1 / 8, 1 / 8, (0.0, 0.48)))], True)
    p.crate(0.178, -0.440, 0.232, -0.350, 0.068, 0.075, WHITE[0], 16, 1, 1, WHITE[2], lid="canopy")
    p.crate(0.180, -0.438, 0.185, -0.352, 0.010, 0.068, "canopy", 10, 1)
    # Bicycles under a glass roof.
    p.crate(0.400, -0.405, 0.408, -0.285, 0.0, 0.060, "metal", 8)
    p.crate(0.400, -0.410, 0.455, -0.280, 0.060, 0.067, WHITE[0], 16, 1, 1, WHITE[2], lid="canopy")
    for k in range(3):
        y = -0.385 + 0.040 * k
        p.crate(0.412, y, 0.448, y + 0.007, 0.012, 0.036, "balcony", 28, k, k)


def court(p):
    """Tennis court on the left."""
    L = p.level
    a, b, c, d = -0.880, -0.110, -0.690, 0.190
    clear = lambda x0, y0, x1, y1, z: p.flat(x0, y0, x1, y1, z, WHITE[0], 0.05, 0.1, WHITE[2])
    p.flat(a, b, c, d, 0.018, "traffic", 0.004, 2 / 8 + 0.053, (0.20, 0.30))
    if L == 2:
        return
    x0, y0, x1, y1 = a + 0.035, b + 0.035, c - 0.035, d - 0.035
    p.flat(x0, y0, x1, y1, 0.023, "brick", 0.2, 0, BRICK)
    if L:
        return
    w = 0.006
    for q in ((x0, y0, x0 + w, y1), (x1 - w, y0, x1, y1), (x0 + w, y0, x1 - w, y0 + w), (x0 + w, y1 - w, x1 - w, y1), (x0 + w, y0 + 0.058, x1 - w, y0 + 0.058 + w), (x0 + w, y1 - 0.064, x1 - w, y1 - 0.058)):
        clear(*q, 0.028)
    y = (y0 + y1) / 2
    p.crate(x0 - 0.010, y - 0.002, x1 + 0.010, y + 0.002, 0.020, 0.044, "balcony", 10, 1, 1)
    for q in ((a, b), (c, d)):
        p.lamp(*q, 0.140)


def aerials(p):
    """Radio mast, dishes and a white dome in the corner at the back."""
    L = p.level
    x, y = -0.72, 0.66
    if L < 2:
        p.flat(-0.885, 0.545, -0.555, 0.885, 0.0205, "paving", 0.2)
    p.lathe(x, y, [(0.026, 0.0), (0.017, 0.620), (0.010, 0.840), (0.010, 0.845), (0.004, 1.150)][::(1, 1, 2)[L]], (6, 4, 3)[L], "mast", 0.1, rows=(0.0, 1.0))
    if L < 2:
        for z, r in ((0.620, 0.050), (0.830, 0.036)):  # platforms
            p.lathe(x, y, [(0.016, z - 0.018), (r, z), (r, z + 0.012), (0.008, z + 0.012)][L:], 6 - L, WHITE[0], 0.2, rows=(0.55, 0.95))
    # Dome.
    u, v, r, n = -0.785, 0.400, 0.078, (4, 3, 2)[L]
    p.lathe(u, v, [(0.062, 0.0), (0.062, 0.061)], (10, 7, 5)[L], "concrete", 0.4)
    ball = [(r * math.sin(t), 0.108 - r * math.cos(t)) for t in (0.9 + (math.pi - 0.9) * k / n for k in range(n + 1))]
    ball[-1] = (0, 0.108 + r)
    p.lathe(u, v, ball, (10, 7, 5)[L], WHITE[0], 0.5, rows=(0.55, 0.98))
    for a, b, r, way in ((-0.625, 0.800, 0.085, -1.9), (-0.820, 0.800, 0.055, -2.3), (-0.835, 0.590, 0.050, -2.2), (-0.610, 0.625, 0.045, -1.7))[:(4, 2, 0)[L]]:
        p.dish(a, b, 0.012, r, way, 0.75, 10 - 3 * L)
    if L == 0:
        for z, r, way in ((0.700, 0.026, -1.4), (0.755, 0.022, -2.9)):
            p.dish(x + 0.030 * math.cos(way), y + 0.030 * math.sin(way), z, r, way, 0.05, 6)
        p.crate(-0.765, 0.700, -0.690, 0.760, 0.0, 0.060, "plain", 12, 1, lid="lead")
        p.warning_lamp(x, y, 1.142, 0.008)


ROUND = [(-0.36, 0.17, 0.052), (-0.08, 0.24, 0.050), (-0.25, 0.36, 0.050),  # in the court
         (-0.84, -0.80, 0.062), (-0.83, -0.32, 0.062), (-0.36, -0.72, 0.058), (-0.28, -0.63, 0.048), (-0.20, -0.73, 0.056),
         (0.02, -0.78, 0.064), (0.10, -0.69, 0.054), (0.70, -0.38, 0.062), (0.80, -0.34, 0.052), (0.02, -0.36, 0.050)]
SLIM = [(-0.45, 0.70, 0.050), (-0.38, 0.75, 0.056), (-0.30, 0.79, 0.050), (-0.21, 0.80, 0.056), (0.50, -0.34, 0.046),
        (-0.52, -0.23, 0.042), (-0.07, -0.855, 0.044), (0.10, -0.86, 0.044)]


def park(p):
    """Trees in groups, benches, lamps."""
    L = p.level
    for k, (x, y, size) in enumerate(ROUND):
        if L == 2:
            if k in (4, 6, 9):
                p.lathe(x, y, [(size, 0.03), (0, 0.15)], 4, "leaves", 0.1, rows=(0, 1), turn=x * 9)
        elif L == 0 or k % 3 != 2:
            p.tree(x, y, size)
    for x, y, size in SLIM:
        p.poplar(x, y, size)
    if L:
        return
    for x, y, turn in ((-0.52, -0.355, False), (-0.02, -0.480, False), (0.17, -0.480, False), (-0.13, -0.615, False), (-0.665, 0.30, True)):
        p.bench(x, y, turn)
    for x, y in ((-0.40, -0.445), (0.235, -0.600), (-0.03, -0.600), (0.235, -0.330), (0.390, -0.100), (0.390, 0.300), (-0.34, -0.835)):
        p.lamp(x, y, 0.125)
    p.flat(-0.080, -0.460, 0.030, -0.425, 0.018, "flowers", 0.10, 0.02)
    p.flat(-0.020, -0.640, 0.200, -0.610, 0.018, "flowers", 0.12, 0.25)


def build(sheet, level):
    p = Campus(sheet, level)
    for part in (ground, round_house, atrium, laboratories, workshop, data_centre, bridges, lake, car_park, court, aerials, park):
        part(p)
    obj = p.finish("campus%d" % level)
    # Crowns are round, whatever the angle between their faces; hedges are not.
    top, pixels = sheet.strips["leaves"]
    low, high = 1 - (top + pixels) / sheet.size, 1 - top / sheet.size
    uv, soft = obj.data.uv_layers[0].data, set()
    for f in obj.data.polygons:
        if abs(f.normal.x) + abs(f.normal.y) > 0.05 < abs(f.normal.z) and all(low < uv[i].uv[1] < high for i in f.loop_indices):
            soft.update(f.edge_keys)
    for e in obj.data.edges:
        if e.key in soft:
            e.use_edge_sharp = False
    return [obj]
