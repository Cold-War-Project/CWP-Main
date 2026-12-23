"""The model office_government, built by tools/3d/offices.py, which also paints its texture."""
from town_fittings import *
from models.centre_tower import Heights

# Drawn in the units of the map, like the other models; offices.py makes the result MINISTRY_SCALE times larger.
FLOOR, STEP, CORNICE, EAVES, RIDGE = 0.150, 0.110, 0.480, 0.590, 0.690
X, WING, BAR, Y0, Y1 = 0.74, 0.56, -0.25, -0.29, 0.42  # half the width, inner side of the wings, front, ends
OUTER = [(-X, Y0), (-WING, Y0), (-WING, BAR), (-0.26, BAR), (0.26, BAR), (WING, BAR), (WING, Y0), (X, Y0), (X, Y1), (-X, Y1)]
COURTS = [rect(a, -0.07, b, 0.28)[::-1] for a, b in ((-WING, -0.16), (0.16, WING))]
PORTICO, JOGS = 3, (1, 5)
PLAIN = (0.0, 0.05)  # brick well clear of the windows below it
BLACK = ("glass", 0.055, 0.018, (0.86, 0.97))


class Ministry(Heights):
    def finish(self, name):
        self.verts = [tuple(v / MINISTRY_SCALE for v in point) for point in self.verts]
        cut = kit.split_ground
        kit.split_ground = lambda mesh: cut(mesh, step=9)  # offices.py cuts along the grid once the size is right
        try:
            return super().finish(name)
        finally:
            kit.split_ground = cut

    def floors(self, outline, z0, z1, n, seed=0, skip=()):
        """Storeys of the stone strip with somewhat narrower bays than storeys() has."""
        for i, a in enumerate(outline):
            b = outline[(i + 1) % len(outline)]
            if i in skip:
                continue
            bays = self.bays(a, b)
            for k in range(n):
                low, high = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
                self.quad([(*a, low), (*b, low), (*b, high), (*a, high)], "stone", bays / 6, (k * 5 + i * 3 + seed) % 6 / 6)

    @staticmethod
    def bays(a, b):
        return max(1, round(math.dist(a, b) * 8.8))

    def flat(self, x0, y0, x1, y1, z, strip, repeat=0.3, offset=0.0, rows=(0.0, 1.0)):
        self.quad([(*q, z) for q in rect(x0, y0, x1, y1)], strip, repeat, offset, rows)

    def clock(self, x, y, z, nx, ny, r, k=0, sides=12):
        """Round picture on an upright wall that faces (nx, ny)."""
        turns = [2 * math.pi * i / sides for i in range(sides)]
        self.face([(x - ny * r * math.cos(t), y + nx * r * math.cos(t), z + r * math.sin(t)) for t in turns],
                  [self.sheet.uv("discs", (k + 0.5) / 16 + 0.029 * math.cos(t), 0.5 - 0.46 * math.sin(t)) for t in turns])

    def dish(self, x, y, z, r, way, lift=0.6, sides=10):
        """Dish aerial on a post, turned to way and tilted up by lift."""
        n = np.array((math.cos(way) * math.cos(lift), math.sin(way) * math.cos(lift), math.sin(lift)))
        u = np.array((-math.sin(way), math.cos(way), 0))
        v, c = np.cross(n, u), np.array((x, y, z + r * 0.95))
        turns = [2 * math.pi * k / sides for k in range(sides)]
        rim = [c + r * (u * math.cos(t) + v * math.sin(t)) for t in turns]
        self.face(rim, [self.sheet.uv("discs", 4.5 / 16 + 0.028 * math.cos(t), 0.5 - 0.45 * math.sin(t)) for t in turns])
        for k in range(sides):
            self.face([rim[(k + 1) % sides] - n * 0.003, rim[k] - n * 0.003, c - n * r * 0.45], [self.sheet.uv("metal", *q) for q in ((0.02, 0.2), (0.0, 0.2), (0.01, 0.8))])
        self.lathe(x - n[0] * r * 0.25, y - n[1] * r * 0.25, [(0.009, z), (0.006, z + r * 0.8)], 3, "metal", 0.05)

    def lantern(self, x0, y0, x1, y1, z, curb, rise):
        """Glazed roof light with a ridge along its longer side."""
        self.walls(rect(x0, y0, x1, y1), z, z + curb, "metal")
        o, z = rect(x0, y0, x1, y1), z + curb
        o = o if x1 - x0 > y1 - y0 else o[1:] + o[:1]
        a, b = along(o[3], o[0], 0.5), along(o[1], o[2], 0.5)
        long = round(math.dist(a, b) * 45) / 32
        self.quad([(*o[0], z), (*o[1], z), (*b, z + rise), (*a, z + rise)], "canopy", long)
        self.quad([(*o[2], z), (*o[3], z), (*a, z + rise), (*b, z + rise)], "canopy", long, 0.4)
        for c, d, e in ((o[1], o[2], b), (o[3], o[0], a)):
            self.face([(*c, z), (*d, z), (*e, z + rise)], [self.sheet.uv("canopy", s, t) for s, t in ((0, 1), (0.08, 1), (0.04, 0))])

    def chimney(self, x, y, z0, z1, wide, deep):
        o = rect(x - wide / 2, y - deep / 2, x + wide / 2, y + deep / 2)
        self.walls(o, z0, z1, "brick", rows=PLAIN)
        self.lid(o, z1, "concrete")
        for d in (-0.012, 0.012):
            self.lathe(x + d, y, [(0.009, z1), (0.007, z1 + 0.018)], 3, "tile", 0.1)

    def black_car(self, x, y, turn=False, way=1):
        a, b, c, d = sorted(way * v for v in (-0.032, 0.018)) + sorted(way * v for v in (-0.022, 0.007))
        self.ride(x, y, 0.037, [(-0.045, 0.045, -0.043, 0.043, 0.002, 0.016, 0.034, BLACK, BLACK),
                                (a, b, c, d, 0.005, 0.034, 0.048, ("glass", 0.055, 0.185, (0.2, 0.7)), BLACK)], turn)


def ground(p):
    """Paving, lawns, drive and yard in one layer."""
    L = p.level
    xs = [-0.81, -0.75, -0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 0.81]
    ys = [-0.81, -0.75, -0.5, -0.42, -0.25, 0.0, 0.25, 0.5, 0.75, 0.81]
    for j, (c, d) in enumerate(zip(ys, ys[1:])):
        for a, b in zip(xs, xs[1:]):
            inside = -0.75 <= a and b <= 0.75
            if inside and -0.25 <= c < 0.25:
                continue  # below the building
            strip, rows = "paving", (0.0, 1.0)
            if inside and c == -0.75 and not -0.25 <= a < 0.25:
                strip, rows = "grass", (0.04, 0.46)
            elif c == -0.5:
                strip, rows = "asphalt", (0.5, 1.0)
            elif a >= 0.25 and c in (0.25, 0.5):
                strip, rows = "asphalt", (0.52, 0.72)
            p.flat(a, c, b, d, 0.012, strip, (b - a) * 0.625, a * 0.625 + (j * 0.375 if strip == "paving" else 0), rows)
    for line in ([(x, ys[0]) for x in xs], [(xs[-1], y) for y in ys], [(x, ys[-1]) for x in xs[::-1]], [(xs[0], y) for y in ys[::-1]]):
        for a, b in zip(line, line[1:]) if L == 0 else [(line[0], line[-1])]:
            p.wall(a, b, -0.216, 0.012, "concrete", 0.25)


def body(p):
    """Wings and bars round two courtyards: rusticated base, giant pilasters, attic, slate roofs with lead on top."""
    L = p.level
    for k, o in enumerate([OUTER] + COURTS):
        skip = (PORTICO,) if k == 0 else ()
        if L == 2:
            p.floors(o, -0.12 if k == 0 else 0.25, EAVES, 3 if k == 0 else 1, k, skip)
        else:
            if k == 0:
                for i, a in enumerate(o):
                    if i not in skip:
                        p.wall(a, o[(i + 1) % len(o)], -0.10, FLOOR, "plain", math.dist(a, o[(i + 1) % len(o)]) * 1.1)
            else:
                p.floors(o, 0.0, FLOOR, 1, 3)
            p.floors(o, FLOOR, CORNICE, 3, k, skip)
            p.floors(o, CORNICE, EAVES, 1, k + 2, skip)
            p.band(o, CORNICE - 0.010, CORNICE + 0.012, 0.020, "cornice", False, 1 if k == 0 else 0, skip)
            p.band(o, EAVES - 0.012, EAVES + 0.012, 0.022, "concrete", False, 1 if k == 0 else 0, skip)
        out = 0.020 if L < 2 else 0.0
        p.slope(grow(o, out), 0.055 + out, EAVES + (0.010 if L < 2 else 0.0), RIDGE, "slate", 5)
    d = 0.055
    for x0, y0, x1, y1 in ((-X + d, Y0 + d, -WING - d, Y1 - d), (WING + d, Y0 + d, X - d, Y1 - d), (-WING - d, BAR + d, WING + d, -0.07 - d),
                           (-WING - d, 0.28 + d, WING + d, Y1 - d), (-0.16 + d, -0.07 - d, 0.16 - d, 0.28 + d)):
        p.flat(x0, y0, x1, y1, RIDGE, "lead", max(x1 - x0, 0.1))
    if L == 2:
        return
    p.band(OUTER, FLOOR - 0.008, FLOOR + 0.006, 0.014, "concrete", False, 1, (PORTICO,))
    for i, a in enumerate(OUTER):
        b = OUTER[(i + 1) % len(OUTER)]
        if i == PORTICO or i in JOGS:
            continue
        n, rear = p.bays(a, b), i == 8
        p.ribs(a, b, FLOOR, CORNICE - 0.004, max(n // (2 - (L == 0) + 2 * rear), 2), 0.013, 0.020 if L == 0 else 0.026, "concrete")
        for k in range(0 if L else n // 2 if rear else n):  # windows of the ground floor; the annex hides some
            c, e = beside(along(a, b, (k + 0.16) / n), along(a, b, (k + 0.84) / n), 0.004)
            bay = (0, 2, 3, 5)[(k * 3 + i) % 4]
            p.quad([(*c, 0.040), (*e, 0.040), (*e, 0.136), (*c, 0.136)], "stone", 119 / 1024, bay / 6 + 26 / 1024, (6 / 70, 60 / 70))
    if L:
        return
    p.band(OUTER, -0.09, 0.028, 0.012, "concrete", skip=(PORTICO,))
    z0, z1, deep = 0.622, 0.666, 0.050  # dormers
    for side in (-1, 1):
        for x in (0.325, 0.425):
            p.dormer((side * x - 0.023, BAR), (side * x + 0.023, BAR), z0, z1, deep)
        for k in range(4):
            y = -0.045 + k * 0.118
            c, e = (side * X, y - side * 0.023), (side * X, y + side * 0.023)
            p.dormer(c, e, z0, z1, deep)
        for y in (0.03, 0.18):
            c, e = (side * WING, y + side * 0.023), (side * WING, y - side * 0.023)
            p.dormer(c, e, z0, z1, deep)
    for k in range(8):
        x = 0.553 - k * 0.158
        p.dormer((x + 0.023, Y1), (x - 0.023, Y1), z0, z1, deep)
    for side in (-1, 1):
        for x, y in ((0.470, -0.160), (0.650, 0.010), (0.650, 0.300), (0.330, 0.350)):
            p.chimney(side * x, y, RIDGE, RIDGE + 0.075, 0.052, 0.030)
        p.lantern(side * 0.65 - 0.024, 0.050, side * 0.65 + 0.024, 0.250, RIDGE, 0.008, 0.020)
        p.crate(side * 0.33 - 0.05, -0.180, side * 0.33 + 0.05, -0.142, RIDGE, RIDGE + 0.014, "metal", 12, 3, lid="canopy")
        p.crate(side * 0.65 - 0.018, 0.330, side * 0.65 + 0.018, 0.360, RIDGE, RIDGE + 0.030, "plant", 16, 5, 1)
    p.lantern(-0.045, 0.165, 0.045, 0.320, RIDGE, 0.010, 0.032)


def pavilions(p):
    """Raised ends of the front with copper roofs."""
    L = p.level
    for side in (-1, 1):
        a, b = sorted((side * WING, side * X))
        o, low, high = rect(a, Y0, b, -0.105), EAVES + 0.010 if L < 2 else EAVES, 0.705
        if L == 2:
            p.walls(o, low, high, "plain")
        else:
            p.floors(o, low, high, 1, 1 + side)
        if L < 2:
            p.band(o, high - 0.012, high + 0.010, 0.020, "cornice", False, 1)
        top = p.slope(grow(o, 0.016 if L < 2 else 0), 0.070, high + (0.008 if L < 2 else 0), 0.780, "copper")
        p.lid(top, 0.780, "lead")
        if L == 0:
            x, y = (a + b) / 2, (Y0 - 0.105) / 2
            p.lathe(x, y, [(0.022, 0.778), (0.018, 0.800), (0, 0.825)], 6, "copper", 0.2)
            for dx, dy in ((-1, -1), (1, -1)):  # urns
                p.lathe(x + dx * 0.094, y + dy * 0.0965, [(0.007, 0.712), (0.013, 0.735), (0, 0.750)], 4, "concrete", 0.05)


def centre(p):
    """Portico of giant columns on broad steps, a heavy attic, and the stepped tower with clocks and a shallow dome."""
    L = p.level
    deck, beam, mid = 0.100, 0.540, 0.600
    block = rect(-0.27, -0.34, 0.27, -0.075)
    porch = rect(-0.27, -0.34, 0.27, BAR)
    for i in (3, 0, 1):
        p.wall(porch[i], porch[(i + 1) % 4], -0.10, deck, "plain", 0.5 if i == 0 else 0.1)
    p.flat(-0.27, -0.34, 0.27, BAR, deck, "paving", 0.35)
    back = [(-0.26, BAR), (0.26, BAR)]
    doors = deck + 0.110
    p.wall(*back, doors if L == 0 else deck, beam, "stone", 5 / 6, 3 if L < 2 else 2, shift=2 / 6)
    if L == 0:
        for k, kind in enumerate((2, 2, 3, 2, 2)):
            a, b = along(*back, k / 5), along(*back, (k + 1) / 5)
            p.quad([(*a, deck), (*b, deck), (*b, doors), (*a, doors)], "entrance", 1 / 8, kind / 8)
    n, sides = (8, 8, 5)[L], (10, 6, 3)[L]
    for k in range(n):
        x, y = -0.240 + 0.480 * k / (n - 1), -0.315
        p.lathe(x, y, [(0.0175, deck), (0.0135, beam - 0.010 * (L == 0))], sides, "concrete", 0.12, k * 0.1, turn=math.pi / 2)
        if L == 0:
            p.walls(rect(x - 0.020, y - 0.020, x + 0.020, y + 0.020), beam - 0.014, beam, "concrete")
    # Entablature and attic.
    p.walls(block, beam, mid, "concrete")
    if L < 2:
        p.quad([(-0.27, BAR, beam), (0.27, BAR, beam), (0.27, -0.34, beam), (-0.27, -0.34, beam)], "concrete", 0.5)
        p.band(block, mid - 0.016, mid + 0.010, 0.024, "cornice", False, 1)
    attic, top = grow(block, -0.012), 0.730
    p.floors(attic, mid, top, 1, 2)
    p.top(attic, top, 0.014, 0.030)
    if L == 0:
        p.ribs(attic[0], attic[1], mid + 0.010, top, 5, 0.010, 0.022, "concrete", ends=True)
        z = top + 0.008
        for side in (-1, 1):
            p.lantern(side * 0.125 - 0.065, -0.285, side * 0.125 + 0.065, -0.215, z, 0.014, 0.026)
            p.crate(side * 0.205 - 0.025, -0.170, side * 0.205 + 0.025, -0.110, z, z + 0.040, "plant", 16, 5, 1)
    # Tower: square, set-back square with clocks, eight-sided lantern, dome, staff.
    first, second = 0.860, 0.970
    a, b = 0.145, 0.112
    one, two = rect(-a, -a, a, a), rect(-b, -b, b, b)
    p.walls(one, 0.660, first, "plain")
    p.lid(one, first, "lead")
    p.walls(two, first, second, "plain")
    p.lid(two, second, "lead")
    if L < 2:
        p.band(one, first - 0.016, first + 0.010, 0.018, "cornice", False, 1)
        p.band(two, second - 0.012, second + 0.010, 0.016, "cornice" if L == 0 else "concrete", False, 1)
    for i, (nx, ny) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
        if L < 2:
            p.clock(nx * (b + 0.004), ny * (b + 0.004), (first + second) / 2 + 0.002, nx, ny, 0.043, 0, 12 if L == 0 else 8)
        if L == 0:
            c, d = one[i], one[(i + 1) % 4]
            for k in range(3):  # windows
                e, f = beside(along(c, d, 0.14 + 0.25 * k), along(c, d, 0.36 + 0.25 * k), 0.004)
                p.quad([(*e, 0.760), (*f, 0.760), (*f, 0.836), (*e, 0.836)], "stone", 119 / 1024, (0, 3, 5)[(k + i) % 3] / 6 + 26 / 1024, (6 / 70, 60 / 70))
    sides, turn, drum = (12, 8, 6)[L], math.pi / (12, 8, 6)[L], 1.042
    p.lathe(0, 0, [(0.082, second), (0.082, drum)], sides, "glass", sides / 12, turn=turn)
    if L < 2:
        p.lathe(0, 0, [(0.082, drum - 0.006), (0.098, drum), (0.098, drum + 0.008), (0.088, drum + 0.010)][L:], sides, "concrete", 0.6, turn=turn)
    dome = [(0.090, drum + 0.008), (0.080, drum + 0.040), (0.052, drum + 0.066), (0.018, drum + 0.078)]
    p.lathe(0, 0, dome if L == 0 else [dome[0], dome[2], (0, drum + 0.080)] if L == 1 else [(0.090, drum), (0, drum + 0.075)], sides, "copper", 1.0, rows=(0, 1), turn=turn)
    p.lathe(0, 0, [(0.0065, drum + 0.070), (0.0045, 1.332)], 4 - (L > 0), "metal", 0.04)
    if L == 0:
        for k in range(sides // 2):  # piers of the lantern
            t = turn + 4 * math.pi * k / sides
            p.lathe(0.086 * math.cos(t), 0.086 * math.sin(t), [(0.010, second), (0.010, drum)], 4, "concrete", 0.05, turn=t)
        p.lathe(0, 0, [(0.020, drum + 0.074), (0.018, drum + 0.098), (0.024, drum + 0.100), (0, drum + 0.118)], 6, "copper", 0.2)
        p.lathe(0, 0, [(0, 1.318), (0.010, 1.325), (0, 1.332)], 4, "neon", 0.05, 2 / 8 + 0.02, (0.35, 0.65))
        for x, y in one:
            x, y = x * 0.90, y * 0.90
            p.crate(x - 0.011, y - 0.011, x + 0.011, y + 0.011, first, first + 0.035, "concrete", 24, 1)
            p.pyramid(rect(x - 0.011, y - 0.011, x + 0.011, y + 0.011), first + 0.035, first + 0.055, "concrete", 0.05)
    # Steps between two blocks with lamps.
    n = (6, 2, 1)[L]
    y0, y1 = -0.425, -0.341
    for k in range(n):
        y, z = y0 + (y1 - y0) * k / n, deck * k / n
        if L == 2:
            p.quad([(-0.23, y0, 0.0), (0.23, y0, 0.0), (0.23, y1, deck), (-0.23, y1, deck)], "concrete", 0.4)
            break
        p.quad([(-0.20, y, z), (0.20, y, z), (0.20, y, z + deck / n), (-0.20, y, z + deck / n)], "concrete", 0.4, k * 0.1, (0.3, 1.0))
        p.flat(-0.20, y, 0.20, y + (y1 - y0) / n, z + deck / n, "concrete", 0.4, k * 0.13, (0.0, 0.6))
    for side in (-1, 1) if L < 2 else ():
        x = side * 0.222
        p.crate(x - 0.024, y0 - 0.006, x + 0.024, y1 + 0.003, 0.0, 0.055, "concrete", 12, 1, 2)
        p.crate(x - 0.024, y0 + 0.040, x + 0.024, y1 + 0.003, 0.055, 0.108, "concrete", 12, 3, 4)
        if L == 0:
            p.lathe(x, y0 + 0.016, [(0.010, 0.055), (0.006, 0.075), (0.006, 0.115)], 4, "bronze", 0.05)
            p.lathe(x, y0 + 0.016, [(0.008, 0.115), (0.015, 0.130), (0, 0.148)], 5, "neon", 0.1, 7 / 8 + 0.01, (0.3, 0.7))


def courtyards(p):
    """A garden on the left, a low conference hall with a glass roof on the right."""
    L = p.level
    p.flat(-WING, -0.07, -0.16, 0.28, 0.012 if L < 2 else 0.25, "grass", 0.25, 0, (0.04, 0.46))
    if L == 2:
        return p.flat(0.16, -0.07, WING, 0.28, 0.38, "lead")
    p.flat(0.16, -0.07, WING, 0.28, 0.012, "paving", 0.25)
    hall, z = rect(0.205, -0.030, 0.515, 0.240), 0.430
    p.floors(hall, 0.0, z, 3)
    p.band(hall, z - 0.012, z + 0.010, 0.012, "concrete", False, 1)
    roof = p.slope(hall, 0.065, z + 0.004, z + 0.045, "copper")
    p.lid(roof, z + 0.045, "canopy" if L else "lead")
    if L == 0:
        p.lantern(0.280, 0.045, 0.440, 0.165, z + 0.045, 0.010, 0.040)


def annex(p):
    """Plain offices of the sixties at the back, joined by a bridge, with aerials and cooling on the flat roof."""
    L = p.level
    x0, y0, x1, y1, z = -0.66, 0.505, 0.22, 0.745, 0.450
    o = rect(x0, y0, x1, y1)
    n = (4, 4, 2)[L]
    for i, a in enumerate(o):
        b = o[(i + 1) % 4]
        for k in range(n):
            low, high = z * k / n if k else -0.10, z * (k + 1) / n
            strip = "ribbon" if i % 2 == 0 else "plain"
            p.quad([(*a, low), (*b, low), (*b, high), (*a, high)], strip, round(math.dist(a, b) * 4) / 4 * (1 if i % 2 == 0 else 0.6), (k * 3 + i) % 4 / 4)
    p.top(o, z, 0.012, 0.028)
    deck = z + (0.006 if L == 0 else 0.028 if L == 1 else 0)
    p.crate(x0 - 0.045, y0 + 0.070, x0 + 0.070, y1 - 0.060, -0.10, z + 0.085, "concrete", 8, 1, lid="roof")  # stairs
    p.crate(-0.20, y1 - 0.120, -0.03, y1 - 0.030, deck, z + 0.090, "plant" if L < 2 else "concrete", 8, 2, lid="roof")  # lift and machines
    mast = (0.150, y1 - 0.055)
    p.lathe(*mast, [(0.010, deck), (0.008, z + 0.15), (0.0035, z + 0.36)], 4 - (L > 0), "mast", 0.1, rows=(0.0, 1.0) if L == 0 else None)
    if L < 2:
        p.crate(-0.36, Y1 - 0.002, -0.27, y0 + 0.002, 0.225, 0.330, "curtain", 8, 2, lid="lead")
        p.quad([(-0.27, Y1, 0.225), (-0.36, Y1, 0.225), (-0.36, y0, 0.225), (-0.27, y0, 0.225)][::-1], "concrete", 0.1)
        for k, x in enumerate((-0.56, -0.47)):
            p.crate(x, y0 + 0.040, x + 0.070, y0 + 0.110, deck, z + 0.062, side=4 + k, top=k)
        for x, y, r, way, lift in ((0.085, y0 + 0.075, 0.052, -2.0, 0.60), (-0.055, y0 + 0.070, 0.038, -1.3, 0.75), (-0.27, y1 - 0.065, 0.036, -2.4, 0.45))[:3 - L]:
            p.dish(x, y, deck, r, way, lift, 10 - 3 * L)
    if L:
        return
    for h, d in ((0.20, 0.034), (0.235, 0.026), (0.27, 0.018)):
        p.beam((mast[0] - d, mast[1], z + h), (mast[0] + d, mast[1], z + h), 0.006, "metal", 0.05)
    p.warning_lamp(*mast, z + 0.36, 0.008)
    p.crate(-0.555, y1 - 0.105, -0.355, y1 - 0.045, deck, z + 0.030, "metal", 8, 2, lid="canopy")
    p.crate(-0.36, y0 + 0.060, -0.17, y0 + 0.086, deck, z + 0.034, side=9, top=10)
    p.crate(-0.36, y0 + 0.086, -0.31, y0 + 0.130, deck, z + 0.052, side=13, top=12)
    p.lathe(-0.115, y1 - 0.075, [(0.026, z + 0.090), (0.026, z + 0.125), (0, z + 0.138)], 7, "metal", 0.3)
    p.ribs((x1, y1), (x0 + 0.03, y1), 0.0, z, 10, 0.014, 0.012, "concrete")
    p.picture((x1, y0 + 0.07), (x1, y0 + 0.19), 0.008, 0.102, "entrance", 8, 5)
    p.crate(x1 + 0.001, y0 + 0.055, x1 + 0.050, y0 + 0.205, 0.108, 0.118, "metal", 8, 1, 1)


def yard(p):
    """Boiler house with its stack, cooling units and vans, back right."""
    L = p.level
    x0, y0, x1, y1, z = 0.52, 0.600, 0.745, 0.745, 0.130
    p.crate(x0, y0, x1, y1, -0.05, z, "brick", 1, 0, 0, BRICK, lid="roof")
    p.lathe(0.700, 0.690, [(0.027, z), (0.018, 0.560)], (8, 6, 3)[L], "brick", 0.2, rows=PLAIN)
    if L == 2:
        return
    p.lathe(0.700, 0.690, [(0.024, 0.545), (0.024, 0.565), (0, 0.566)], (8, 6)[L], "concrete", 0.2)
    for k in range(2):
        p.crate(0.545 + k * 0.062, 0.645, 0.598 + k * 0.062, 0.710, z, z + 0.050, side=5, top=2 + k)
    if L:
        return
    p.band(rect(x0, y0, x1, y1), z - 0.010, z + 0.008, 0.008, "concrete")
    p.picture((x0 + 0.02, y0), (x0 + 0.12, y0), 0.010, 0.098, "entrance", 8, 6)
    p.picture((x0 + 0.14, y0), (x0 + 0.21, y0), 0.010, 0.098, "entrance", 8, 7)
    p.crate(0.300, 0.665, 0.380, 0.725, 0.008, 0.075, side=6, top=12)
    p.crate(0.395, 0.665, 0.455, 0.725, 0.008, 0.066, side=4, top=1)
    for x, y, k in ((0.330, 0.555, 1), (0.330, 0.615, 3)):  # vans
        p.ride(x, y, 0.040, [(-0.050, 0.030, -0.049, 0.026, 0.003, 0.014, 0.066, ("metal", 0.10, 0.1, (0.0, 1.0)), ("metal", 0.1, 0.1, (0.0, 1.0))),
                             (0.030, 0.052, 0.027, 0.044, 0.003, 0.014, 0.046, ("traffic", 0.05, k / 8 + 0.03, (0.5, 1.0)), ("traffic", 0.015, k / 8 + 0.03, (0.12, 0.42)))])
    for x, k in ((0.50, 0), (0.62, 1)):
        p.car(x, 0.500, k, False, 1 if k else -1)


def forecourt(p):
    """Obelisk on the parade square, lawns with fountains, clipped hedges, flagpoles, fence, gate and black cars."""
    L = p.level
    y = -0.640
    steps = ((0.075, 0.0, 0.018), (0.056, 0.018, 0.034)) if L == 0 else ((0.070, 0.0, 0.034),)
    for r, z0, z1 in steps if L < 2 else ():
        p.crate(-r, y - r, r, y + r, z0, z1, "concrete", 6, 1, 2)
    if L < 2:
        p.crate(-0.030, y - 0.030, 0.030, y + 0.030, 0.034, 0.090, "plain", 12, 1)
        if L == 0:
            p.band(rect(-0.030, y - 0.030, 0.030, y + 0.030), 0.082, 0.092, 0.006, "concrete")
    p.lathe(0, y, [(0.030, 0.088 if L < 2 else 0.0), (0.018, 0.330), (0, 0.362)], 4, "concrete", 0.2, turn=math.pi / 4)
    for side in (-1, 1):
        x, y = side * 0.50, -0.625
        if L == 2:
            a, b = sorted((side * 0.27, side * 0.73))
            p.crate(a, -0.738, b, -0.720, 0.0, 0.046, "leaves", 2, 0, 0)
            continue
        for a, b in ((0.262, 0.462), (0.538, 0.738)):  # hedges round four beds
            a, b = sorted((side * a, side * b))
            for v in (-0.738, -0.530):
                p.hedge(a, v, b, v + 0.018, 0.008, 0.036)
            if L == 0:
                p.flat(a + 0.040, -0.700, b - 0.040, -0.665, 0.019, "flowers", 0.12, (0.13 if side > 0 else 0.0) + a)
                p.flat(a + 0.040, -0.585, b - 0.040, -0.550, 0.019, "flowers", 0.12, (0.13 if side > 0 else 0.0) + a)
        p.lathe(x, y, [(0.062, 0.0), (0.062, 0.030), (0.050, 0.030), (0.050, 0.022)][:4 - 2 * L], 10 - 2 * L, "concrete", 0.6, rows=(0.1, 0.8))
        p.disc(x, y, 0.022 if L == 0 else 0.030, 0.051 if L == 0 else 0.062, 5, 10 - 2 * L)
        # Fence: a low wall with iron railings between stone piers.
        for (ax, ay), (bx, by), n in (((0.165, -0.788), (0.788, -0.788), 5), ((0.788, -0.788), (0.788, -0.330), 3)):
            a, b = ((side * ax, ay), (side * bx, by))
            along_x = ay == by
            h = 0.004
            lo, hi = (min(a[0], b[0]), min(a[1], b[1])), (max(a[0], b[0]), max(a[1], b[1]))
            box = (lo[0], lo[1] - h, hi[0], hi[1] + h) if along_x else (lo[0] - h, lo[1], hi[0] + h, hi[1])
            o = rect(*box)
            for i in (0, 2) if along_x else (1, 3):
                p.wall(o[i], o[(i + 1) % 4], 0.0, 0.020, "concrete", 0.4)
                p.wall(o[i], o[(i + 1) % 4], 0.020, 0.062, "balcony", round(math.dist(a, b) * 96) / 128)
            p.flat(*box, 0.062, "balcony", 0.3, 0, (0.0, 0.12))
            if L == 0:
                for k in range(1, n + 1):
                    u, v = along(a, b, k / n)
                    if along_x or k < n:
                        p.crate(u - 0.009, v - 0.009, u + 0.009, v + 0.009, 0.0, 0.072, "concrete", 32, 3, 3)
        # Gate pier and guard house.
        x = side * 0.150
        p.crate(x - 0.016, -0.804, x + 0.016, -0.772, 0.0, 0.110, "plain", 16, 1, lid="concrete")
        g = side * 0.205
        p.crate(g - 0.026, -0.770, g + 0.026, -0.718, 0.0, 0.082, "plain", 16, 3)
        p.pyramid(rect(g - 0.032, -0.776, g + 0.032, -0.712), 0.082, 0.112, "copper", 0.12)
    if L == 2:
        return
    for side in (-1, 1):
        for x, y, size in ((0.690, -0.665, 0.056), (0.690, -0.575, 0.050)):
            p.tree(side * x, y, size)
    p.tree(0.35, 0.462, 0.040)
    if L:
        for a, b in ((-0.62, -0.36), (0.36, 0.62)):
            p.crate(a, -0.390, b, -0.315, 0.010, 0.042, "glass", 18, 0.33, 0.33, BLACK[3])
        return
    for side in (-1, 1):
        x = side * 0.150
        p.lathe(x, -0.788, [(0.008, 0.110), (0.017, 0.126), (0, 0.145)], 5, "neon", 0.1, 7 / 8 + 0.01, (0.3, 0.7))
        p.picture((side * 0.205 - 0.018, -0.770), (side * 0.205 + 0.018, -0.770), 0.010, 0.074, "entrance", 8, 7)
        x = side * 0.50
        p.lathe(x, -0.625, [(0.016, 0.020), (0.006, 0.062), (0, 0.092)], 5, "fountain", 0.1, rows=(0, 1))
        for u in (0.285, 0.440, 0.560):  # clipped cones
            for v in (-0.682, -0.568):
                p.lathe(side * u - side * 0.004, v, [(0.015, 0.008), (0, 0.062)], 5, "leaves", 0.08, u, turn=u * 9)
        for k in range(4):  # flagpoles along the square, bare
            v = -0.715 + k * 0.060
            p.lathe(side * 0.232, v, [(0.0050, 0.008), (0.0032, 0.290)], 3, "metal", 0.03)
            p.lathe(side * 0.232, v, [(0.0075, 0.288), (0, 0.302)], 4, "neon", 0.05, 2 / 8 + 0.02, (0.35, 0.65))
        for u, v in ((0.262, -0.512), (0.500, -0.512), (0.738, -0.512)):
            p.lamp(side * u, v, 0.105)
        p.bench(side * 0.385, -0.625)
        for k in range(5):  # drawn up before the wings
            if (k + side) % 5 != 3:
                p.black_car(side * (0.315 + k * 0.052), -0.350, True, -1 if k % 3 else 1)
    p.black_car(-0.045, -0.452)
    p.black_car(-0.170, -0.452)
    p.black_car(0.060, -0.755, True)
    p.car(0.480, -0.462, 1, False, -1)
    p.crate(-0.128, -0.794, -0.020, -0.786, 0.040, 0.049, "mast", 16, 2, 2)  # barrier, one half up
    p.crate(-0.134, -0.798, -0.122, -0.782, 0.0, 0.050, "metal", 32)
    p.crate(0.122, -0.798, 0.134, -0.782, 0.0, 0.050, "metal", 32)
    p.beam((0.126, -0.790, 0.045), (0.080, -0.790, 0.145), 0.008, "mast", 0.1)


def build(sheet, level):
    p = Ministry(sheet, level)
    for part in (ground, body, pavilions, centre, courtyards, annex, yard, forecourt):
        part(p)
    obj = p.finish("ministry%d" % level)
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
