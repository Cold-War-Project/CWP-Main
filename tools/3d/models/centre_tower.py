"""The model centre_tower, built by tools/3d/offices.py, which also paints its texture."""
from town_fittings import *


class Heights(City):
    """City whose pieces can stand on roofs: up lifts all that follows."""
    up = 0.0

    def face(self, points, uvs):
        super().face([(x, y, z + self.up) for x, y, z in points], uvs)

    def hedge(self, x0, y0, x1, y1, z0, z1):
        o, long = rect(x0, y0, x1, y1), x1 - x0 > y1 - y0
        for i in range(4):
            a, b = o[i], o[(i + 1) % 4]
            self.quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], "leaves", math.dist(a, b), i * 0.2, (0.2, 1.0))
        o = o if long else o[1:] + o[:1]
        self.quad([(*q, z1) for q in o], "leaves", math.dist(o[0], o[1]), 0.1, (0.0, 0.7))

    def ribs(self, a, b, z0, z1, count, deep, wide, strip="metal", ends=False):
        """fins() without the caps on top, which nobody would see."""
        level, self.level = self.level, 1
        self.fins(a, b, z0, z1, 2 * count, deep, wide, strip, ends)
        self.level = level

    def cut_wall(self, a, b, z0, za, zb, strip, step, seed=0):
        """Wall from a to b under a sloping edge, za high at a and zb at b, one picture for each storey."""
        density, bays = SCALE[strip]
        repeat = max(1, round(math.dist(a, b) * density * bays)) / bays
        for k in range(math.ceil((max(za, zb) - z0) / step - 1e-6)):
            low, out = z0 + k * step, []
            field = [(0, low), (1, low), (1, low + step), (0, low + step)]
            for (u, z), (v, w) in zip(field, field[1:] + field[:1]):
                f, g = za + (zb - za) * u - z, za + (zb - za) * v - w
                if f >= 0:
                    out.append((u, z))
                if f * g < 0:
                    out.append((u + (v - u) * f / (f - g), z + (w - z) * f / (f - g)))
            if len(out) > 2:
                self.face([(*along(a, b, u), z) for u, z in out],
                          [self.sheet.uv(strip, (k * 5 + seed) % bays / bays + u * repeat, 1 - (z - low) / step) for u, z in out])

    def ring(self, outer, inner, z, strip, up=True):
        if up:  # nobody sees the underside of a parapet
            super().ring(outer, inner, z, strip, up)

    def bar(self, a, b, wide, normal, strip, repeat=0.4, offset=0.0, rows=(0.0, 1.0)):
        """Beam that is half sunk into a wall or slope: only its front and sides."""
        a, b, n = (np.array(v, float) for v in (a, b, normal))
        n *= wide / 2 / np.linalg.norm(n)
        u = np.cross(b - a, n)
        u *= wide / 2 / np.linalg.norm(u)
        for c, d in ((-u - n, n - u), (n - u, u + n), (u + n, u - n)) if self.level == 0 else ((n - u, u + n),):
            self.quad([a + d, b + d, b + c, a + c], strip, repeat, offset, rows)

    def warning_lamp(self, x, y, z, r=0.012):
        self.lathe(x, y, [(0, z - r), (r, z), (0, z + r)], 4, "neon", 0.1, 0.01, (0.35, 0.65))


def ground(p):
    """Paving and the street along the front, in one layer."""
    L = p.level
    rows = [-0.95, -0.90][L // 2:] + p.cuts(-0.75, 0.95)
    if L == 2:
        rows[0] = -0.95
    xs = p.cuts(-0.95, 0.95)
    covered = {(-0.75, 0.5), (0.5, 0.5), (-0.75, -0.25), (0.5, -0.25), (-0.25, 0.0), (0.0, 0.0)}  # cells wholly below a building
    for j, (c, d) in enumerate(zip(rows, rows[1:])):
        for a, b in zip(xs, xs[1:]):
            road = d == -0.75
            if (a, c) in covered:
                continue
            p.quad([(a, c, 0.012), (b, c, 0.012), (b, d, 0.012), (a, d, 0.012)], "asphalt" if road else "paving",
                   (b - a) * 0.625, a * 0.625 + (0 if road else j * 0.375), (0.5, 1.0) if road else (0.7, 1.0) if d == -0.90 else (0.0, 1.0))
    ys = p.cuts(-0.95, 0.95)
    for line in ([(x, -0.95) for x in xs], [(0.95, y) for y in ys], [(x, 0.95) for x in xs[::-1]], [(-0.95, y) for y in ys[::-1]]):
        for a, b in zip(line, line[1:]) if L == 0 else [(line[0], line[-1])]:
            p.wall(a, b, -0.12, 0.012, "concrete", 0.25)
    if L == 0:  # crossing
        for k in range(6):
            y = -0.894 + k * 0.0245
            p.quad([(0.05, y, 0.018), (0.14, y, 0.018), (0.14, y + 0.013, 0.018), (0.05, y + 0.013, 0.018)], "concrete", 0.03, 0.3, (0.0, 0.3))


def glass_tower(p):
    """The tallest: slim curtain wall with mullions, two slanting crowns with lit edges, mast at the locator."""
    L = p.level
    podium, body = rect(-0.29, -0.24, 0.29, 0.34), rect(-0.18, -0.14, 0.18, 0.22)
    foot, step, top = 0.26, 0.124, 0.26 + 18 * 0.124
    if L < 2:
        p.base(podium, 0.13, "glass", 2)
        p.storeys(podium, 0.13, foot, "glass", 1, 5)
    else:
        p.storeys(podium, -0.12, foot, "glass", 1)
    p.top(podium, foot, 0.020, 0.026)
    p.storeys(body, foot, top, "curtain", (18, 9, 9)[L], 2)
    (x0, y0), (x1, y1) = body[0], body[2]
    high = step * (1, 2, 4)[L]
    left, right = (top + 0.10, top + 0.62), (top + 0.02, top + 0.32)  # heights in front and at the back
    p.cut_wall((x0, y0), (0, y0), top, left[0], left[0], "curtain", high, 1)
    p.cut_wall((0, y0), (x1, y0), top, right[0], right[0], "curtain", high, 5)
    p.cut_wall((x1, y0), (x1, y1), top, right[0], right[1], "curtain", high, 3)
    p.cut_wall((x1, y1), (0, y1), top, right[1], right[1], "curtain", high, 6)
    p.cut_wall((0, y1), (x0, y1), top, left[1], left[1], "curtain", high, 2)
    p.cut_wall((x0, y1), (x0, y0), top, left[1], left[0], "curtain", high, 4)
    for a, b, (za, zb), n in ((x0, 0, left, 5), (0, x1, right, 4)):  # glazed slopes
        n = n if L == 0 else 2 if L == 1 else 1
        for k in range(n):
            (c, u), (d, v) = ((y0 + (y1 - y0) * f, za + (zb - za) * f) for f in (k / n, (k + 1) / n))
            p.quad([(a, c, u), (b, c, u), (b, d, v), (a, d, v)], "canopy", 6 / 32, k * 7 / 32)
    p.quad([(0, y0, right[0]), (0, y1, right[1]), (0, y1, left[1]), (0, y0, left[0])], "metal", 0.5)
    p.lathe(0, 0, [(0.022, top + 0.10), (0.018, 3.20), (0.004, 3.545)], 5 - L, "mast", 0.1)
    if L == 2:
        return
    lit = ("neon", 0.1, 7 / 8 + 0.01, (0.3, 0.7))
    for a, b, (za, zb), sides in ((x0, 0, left, (x0, 0)), (0, x1, right, (x1,))):  # lit edges
        up = (0, za - zb, y1 - y0)
        for x in sides:
            p.bar((x, y0, za), (x, y1, zb), 0.018, up, *lit)
        p.bar((a, y0, za), (b, y0, za), 0.018, up, *lit)
        p.bar((a, y1, zb), (b, y1, zb), 0.018, up, *lit)
    for i, n in enumerate((6, 6, 3, 6)):
        p.ribs(body[i], body[(i + 1) % 4], foot, (top + 0.02, top + 0.02, top + 0.30, top + 0.10)[i], n if L == 0 else 3, 0.020, 0.011, ends=i % 2 == 0)
    for z in (foot + 6 * step, foot + 12 * step)[:2 - L]:  # plant floors
        p.band(body, z, z + 0.055, 0.024, "metal", False, 1)
    if L:
        return
    p.warning_lamp(0, 0, 3.545)
    # Entrance: steps, doors, a glass canopy on masts.
    for k in range(2):
        d = 0.095 - k * 0.040
        p.crate(-0.17 - d * 0.3, -0.24 - d, 0.17 + d * 0.3, -0.24, 0.006, 0.022 + k * 0.012, "concrete", 4, k, k)
    p.picture((-0.13, -0.24), (0.0, -0.24), 0.036, 0.128, "entrance", 8, 1)
    p.picture((0.0, -0.24), (0.13, -0.24), 0.036, 0.128, "entrance", 8, 4)
    p.quad([(-0.17, -0.36, 0.165), (0.17, -0.36, 0.165), (0.17, -0.24, 0.142), (-0.17, -0.24, 0.142)], "canopy", 10 / 32)
    p.quad([(0.17, -0.36, 0.158), (-0.17, -0.36, 0.158), (-0.17, -0.24, 0.135), (0.17, -0.24, 0.135)], "canopy", 10 / 32)
    p.quad([(-0.17, -0.361, 0.155), (0.17, -0.361, 0.155), (0.17, -0.361, 0.168), (-0.17, -0.361, 0.168)], "neon", 0.1, 7 / 8 + 0.01, (0.3, 0.7))
    for x in (-0.15, 0.15):
        p.lathe(x, -0.345, [(0.007, 0.01), (0.005, 0.160)], 4, "metal", 0.05)
    # Podium roof: planting, a skylight, cooling.
    z = foot + 0.004
    for a, b, c, d in ((-0.27, -0.215, -0.10, -0.175), (0.10, -0.215, 0.27, -0.175), (0.225, -0.13, 0.262, 0.10)):
        p.hedge(a, b, c, d, z, z + 0.040)
    p.crate(0.215, 0.16, 0.265, 0.22, z, z + 0.045, side=4, top=1)
    p.crate(-0.14, 0.255, 0.14, 0.305, z, z + 0.030, "metal", 8, 2, lid="canopy")


def stone_tower(p):
    """Deep piers of stone, a set-back top and a landing pad for helicopters."""
    L = p.level
    podium, x0, y0, x1, y1 = rect(-0.92, 0.26, -0.36, 0.90), -0.84, 0.36, -0.44, 0.76
    body, foot, step, z = rect(x0, y0, x1, y1), 0.215, 0.125, 0.215 + 15 * 0.125
    p.base(podium, 0.105, "shop", 0)
    p.storeys(podium, 0.105, foot, "ribbon", 1, 2)
    p.band(podium, 0.100, 0.113, 0.018, "concrete", False, 1)
    p.top(podium, foot, 0.012)
    p.storeys(body, foot, z, "stone" if L == 2 else "glass", (15, 8, 9)[L], 1)
    p.top(body, z, 0.034, 0.045, "plain")
    if L < 2:
        for i in range(4):
            p.ribs(body[i], body[(i + 1) % 4], foot, z, 5 if L == 0 else 3, 0.030, 0.026, "concrete")
        for x, y in body:
            d = 0.031
            p.walls(rect(x - d, y - d, x + d, y + d), foot, z + 0.075, "concrete")
            p.lid(rect(x - d, y - d, x + d, y + d), z + 0.075, "concrete")
        for h in (foot + 5 * step, foot + 10 * step):  # belts
            p.band(body, h, h + 0.050, 0.020, "plain", False, 0)
    attic, roof = grow(body, -0.055), z + 0.125
    p.storeys(attic, z, roof, "glass", 1, 3)
    p.top(attic, roof, 0.012, 0.018)
    # Landing pad.
    x, y, pad, sides = (x0 + x1) / 2, (y0 + y1) / 2, roof + 0.055, (12, 8, 6)[L]
    p.lathe(x, y, [(0.080, roof), (0.158, pad - 0.012), (0.158, pad)][L // 2:], sides, "concrete", 0.6)
    disc = p.circle(x, y, 0.158, sides)
    p.face([(*q, pad) for q in disc], [p.sheet.uv("roof", 0.08 + (q[0] - x) * 0.3, 0.5 - (q[1] - y) * 2.5) for q in disc])
    if L == 0:
        p.ring(p.circle(x, y, 0.136, sides), p.circle(x, y, 0.122, sides), pad + 0.005, "concrete")
        for a, b, c, d in ((-0.052, -0.062, -0.030, 0.062), (0.030, -0.062, 0.052, 0.062), (-0.030, -0.011, 0.030, 0.011)):
            p.quad([(x + u, y + v, pad + 0.005) for u, v in rect(a, b, c, d)], "concrete", 0.03, 0.3, (0.0, 0.3))
        p.crate(-0.90, 0.80, -0.82, 0.87, foot, foot + 0.055, side=5, top=1)
        p.crate(-0.78, 0.80, -0.70, 0.87, foot, foot + 0.055, side=5, top=2)
        p.hedge(-0.86, 0.275, -0.45, 0.305, foot, foot + 0.038)


def round_tower(p):
    """Round flats with a garden in a two-storey recess and a pool on the roof."""
    L = p.level
    podium, x, y, r = rect(0.36, 0.26, 0.92, 0.90), 0.63, 0.57, 0.235
    foot, step, sides = 0.215, 0.114, (12, 8, 6)[L]
    garden, above = foot + 7 * step, foot + 9 * step
    top = above + 4 * step
    p.base(podium, 0.105, "shop", 3)
    p.storeys(podium, 0.105, foot, "curtain", 1, 1)
    p.band(podium, 0.100, 0.113, 0.018, "metal", False, 1)
    p.top(podium, foot, 0.012)
    for low, n in ((foot, 7), (above, 4)):
        n, h = ((n, step), ((n + 1) // 2, n * step / ((n + 1) // 2)), ((n + 1) // 4, n * step / ((n + 1) // 4)))[L]
        for k in range(n):
            p.lathe(x, y, [(r, low + k * h), (r, low + (k + 1) * h)], sides, "ribbon", 1.5, (k * 3 % 4) / 4)
    # The recess.
    outer, core = p.circle(x, y, r, sides), 0.125
    p.lid(outer, garden, "grass" if L == 2 else "paving")
    p.lathe(x, y, [(core, garden), (core, above)], 8 - 2 * (L // 2), "glass", 0.75)
    p.lid(outer, above, "concrete", up=False)
    # Roof.
    p.lid(outer, top, "paving")
    if L < 2:
        rim = [(r, top - 0.024), (r + 0.026, top + 0.026), (r + 0.008, top + 0.026), (r + 0.008, top)]
        p.lathe(x, y, rim[:4 - L], sides, "concrete", 1.0)
    p.crate(x - 0.03, y + 0.05, x + 0.13, y + 0.16, top, top + 0.095, "curtain", 8, 3, 3, lid="roof")
    if L == 2:
        return
    a, b, c, d = x - 0.15, y - 0.12, x + 0.04, y - 0.03  # pool
    p.crate(a - 0.015, b - 0.015, c + 0.015, d + 0.015, top, top + 0.020, "concrete", 8, 1, 1)
    p.quad([(a, b, top + 0.024), (c, b, top + 0.024), (c, d, top + 0.024), (a, d, top + 0.024)], "water", 0.2)
    p.hedge(x - 0.185, y - 0.005, x - 0.135, y + 0.10, top, top + 0.035)
    if L:
        return
    for z in (foot + 3 * step, garden, above, above + 2 * step):  # floors standing out
        p.lathe(x, y, [(r, z - 0.012), (r + 0.020, z), (r, z + 0.012)], sides, "concrete", 1.0)
    for k in range(6):  # columns and trees by turns
        a = 2 * math.pi * k / 6
        p.lathe(x + 0.215 * math.cos(a), y + 0.215 * math.sin(a), [(0.010, garden), (0.010, above)], 3, "concrete", 0.05)
        a += math.pi / 6
        u, v = x + 0.180 * math.cos(a), y + 0.180 * math.sin(a)
        p.lathe(u, v, [(0.034, garden + 0.012), (0.044, garden + 0.060), (0, garden + 0.105)], 5, "leaves", 0.1, k / 6, (0, 1), a)
    p.crate(x + 0.02, y + 0.07, x + 0.08, y + 0.13, top + 0.095, top + 0.125, side=4, top=0)
    p.lathe(x + 0.10, y + 0.14, [(0.005, top + 0.095), (0.003, top + 0.22)], 3, "mast", 0.05)
    for k in range(4):  # pergola
        u = x + 0.075 + k * 0.029
        p.crate(u, y - 0.10, u + 0.008, y + 0.02, top + 0.050, top + 0.058, "scaffold", 16, 1, 1, (0.86, 1.0))
    for u, v in ((0.079, -0.095), (0.167, -0.095), (0.079, 0.015), (0.167, 0.015)):
        p.lathe(x + u, y + v, [(0.004, top), (0.004, top + 0.050)], 3, "bronze", 0.03)
    p.hedge(0.375, 0.28, 0.55, 0.31, foot, foot + 0.038)
    p.crate(0.82, 0.80, 0.90, 0.87, foot, foot + 0.055, side=6, top=1)


def braced_tower(p):
    """Dark tapering tower with steel braces, a crane for the window cleaners and two aerials."""
    L = p.level
    base, foot, top, inset, n = rect(-0.90, -0.28, -0.50, 0.14), 0.13, 1.42, 0.062, 12
    at = lambda z: grow(base, -inset * max(z, 0) / top)
    p.base(base, foot, "glass", 1)
    steps = (n, 6, 3)[L]
    low = foot if L < 2 else -0.12
    zs = [low + (top - low) * k / steps for k in range(steps + 1)]
    for k, (z0, z1) in enumerate(zip(zs, zs[1:])):
        a, b = at(z0), at(z1)
        for i in range(4):
            j = (i + 1) % 4
            p.quad([(*a[i], z0), (*a[j], z0), (*b[j], z1), (*b[i], z1)], "glass", 5 / 12, (k * 5 + i * 3) % 12 / 12)
    roof = at(top)
    p.top(roof, top, 0.010, 0.036, "metal")
    if L < 2:
        sections = [foot + (top - foot) * k / 3 for k in range(4)]
        for z0, z1 in zip(sections, sections[1:]):
            a, b = at(z0), at(z1)
            for i in range(4):
                j = (i + 1) % 4
                side = (a[j][1] - a[i][1], a[i][0] - a[j][0], 0.02)
                p.bar((*a[i], z0), (*b[j], z1), 0.018, side, "metal")
                p.bar((*a[j], z0), (*b[i], z1), 0.018, side, "metal")
        for z in sections[:3]:
            p.band(at(z), z - 0.012, z + 0.012, 0.012, "metal")
    (x0, y0), (x1, y1) = roof[0], roof[2]
    z = top + 0.014
    house = (x0 + 0.04, y1 - 0.13, x1 - 0.08, y1 - 0.03)
    p.crate(*house, z, z + 0.075, "plant", 4, 1, 1, lid="lead")
    for k, h in enumerate((0.36, 0.28)[:2 - L // 2]):
        x = x0 + 0.075 + k * 0.075
        p.lathe(x, y1 - 0.08, [(0.010, z + 0.075), (0.003, z + 0.075 + h)], 4 - L, "mast", 0.1)
        if L == 0:
            p.warning_lamp(x, y1 - 0.08, z + 0.075 + h, 0.009)
    if L == 2:
        return
    p.crate(x0 + 0.03, y0 + 0.05, x0 + 0.10, y0 + 0.12, z, z + 0.05, side=4, top=0)
    p.crate(x0 + 0.115, y0 + 0.05, x0 + 0.185, y0 + 0.12, z, z + 0.05, side=5, top=1)
    if L:
        return
    # Crane: carriage on its track, mast, jib over the edge, cradle on two ropes.
    x, y = x1 - 0.045, y0 + 0.13
    p.quad([(x - 0.022, y0 + 0.02, z + 0.004), (x + 0.022, y0 + 0.02, z + 0.004), (x + 0.022, y1 - 0.03, z + 0.004), (x - 0.022, y1 - 0.03, z + 0.004)], "metal", 0.05)
    p.crate(x - 0.026, y - 0.032, x + 0.026, y + 0.032, z + 0.003, z + 0.040, "mast", 16, 1, 1, (0.0, 0.4))
    p.beam((x, y, z + 0.035), (x, y, z + 0.100), 0.016, "metal", 0.05)
    p.crate(x - 0.05, y - 0.007, x1 + 0.075, y + 0.007, z + 0.094, z + 0.108, "mast", 16, 2, 2, (0.0, 0.4))
    for v in (y - 0.03, y + 0.03):
        p.beam((x1 + 0.055, v, z - 0.34), (x1 + 0.055, v, z + 0.108), 0.005, "roof", 0.02)
    p.beam((x1 + 0.055, y - 0.032, z + 0.108), (x1 + 0.055, y + 0.032, z + 0.108), 0.009, "metal", 0.03)
    p.box(x1 + 0.040, y - 0.045, x1 + 0.070, y + 0.045, z - 0.36, z - 0.325, "metal", "roof", bottom=True)
    door = -0.07
    p.picture((-0.50, door - 0.07), (-0.50, door + 0.07), 0.012, 0.108, "entrance", 8, 4)
    p.box(-0.505, door - 0.085, -0.435, door + 0.085, 0.112, 0.126, "metal", "canopy", bottom=True)


def bridge(p):
    """Glazed passage between the braced and the glass tower."""
    if p.level == 2:
        return p.box(-0.545, -0.11, -0.175, -0.03, 0.66, 0.775, "curtain", "lead")
    p.box(-0.545, -0.11, -0.175, -0.03, 0.66, 0.775, "curtain", "lead", bottom=True)
    if p.level == 0:
        for y, side in ((-0.11, -1), (-0.03, 1)):
            for z in (0.664, 0.772):
                p.bar((-0.545, y, z), (-0.175, y, z), 0.014, (0, side, 0), "metal", 0.3)


def arcade_hall(p):
    """Shops around a hall with a glass vault, front left."""
    L = p.level
    x0, y0, x1, y1 = -0.92, -0.70, -0.46, -0.34
    body, z = rect(x0, y0, x1, y1), 0.225
    p.base(body, 0.110, "shop", 3)
    p.storeys(body, 0.110, z, "ribbon", 1, 1)
    p.band(body, 0.105, 0.118, 0.016, "concrete", False, 1)
    p.top(body, z, 0.014)
    p.barrel(x0 + 0.05, y0 + 0.095, x1 + 0.012, y1 - 0.095, z + (0.030 if L < 2 else 0), 0.10, "canopy", "canopy")
    if L == 2:
        return
    p.walls(rect(x0 + 0.05, y0 + 0.095, x1 + 0.012, y1 - 0.095), z - 0.05, z + 0.030, "metal")
    if L:
        return
    mid, face = (y0 + y1) / 2, x1 + 0.012
    for k in range(3):  # ribs of the vault
        x = x0 + 0.055 + k * (face - x0 - 0.06) / 2
        for i in range(4):
            u, v = math.pi * i / 4, math.pi * (i + 1) / 4
            c, d = ((x, mid - 0.086 * math.cos(w), z + 0.030 + 0.101 * math.sin(w)) for w in (u, v))
            p.bar(c, d, 0.012, (0, -math.cos((u + v) / 2), math.sin((u + v) / 2)), "metal", 0.05)
    p.picture((x1, mid - 0.075), (x1, mid + 0.075), 0.012, 0.100, "entrance", 8, 5, 0.013)
    p.crate(x0 + 0.06, y0 + 0.02, x0 + 0.12, y0 + 0.075, z, z + 0.050, side=4, top=1)
    p.crate(x0 + 0.14, y0 + 0.02, x0 + 0.20, y0 + 0.075, z, z + 0.050, side=5, top=2)
    # Lit board on the corner to the street.
    p.crate(x1 - 0.15, y0 + 0.012, x1 - 0.02, y0 + 0.026, z + 0.045, z + 0.135, "sign", 6, 2, 2)
    for x in (x1 - 0.13, x1 - 0.04):
        p.crate(x - 0.005, y0 + 0.014, x + 0.005, y0 + 0.024, z, z + 0.045, "metal", 32)


def garden_terraces(p):
    """Offices that step back floor by floor behind planting, with solar panels on top, front right."""
    L = p.level
    x0, y0, x1, y1, n, h = 0.48, -0.70, 0.92, -0.36, 5, 0.105
    p.base(rect(x0, y0, x1, y1), h, "shop", 5)
    for k in range(1, n):
        a, b = x0 + 0.045 * (k - 1), y0 + 0.045 * (k - 1)
        o, z = rect(a, b, x1, y1), h * k
        p.storeys(o, z if L < 2 or k > 1 else -0.12, z + h, "curtain", 1, k * 3)
        if L < 2:
            p.band(o, z - 0.010, z + 0.010, 0.020, skip=(2,))
        p.lid(o, z + h, "paving" if k < n - 1 else "roof")
        if k == n - 1 or L == 2:
            continue
        p.hedge(a + 0.004, b + 0.004, x1 - 0.004, b + 0.022, z + h, z + h + 0.030)
        p.hedge(a + 0.004, b + 0.026, a + 0.022, y1 - 0.004, z + h, z + h + 0.030)
    a, b, z = x0 + 0.045 * (n - 2), y0 + 0.045 * (n - 2), h * n
    if L == 2:
        return
    p.crate(x1 - 0.09, y1 - 0.09, x1 - 0.02, y1 - 0.02, z, z + 0.070, "concrete", 8, 1, lid="roof")
    p.band(rect(a, b, x1, y1), z - 0.010, z + 0.012, 0.018, "concrete", False, 1)
    for k in range(3 if L == 0 else 0):
        v = b + 0.025 + k * 0.048
        u, w = a + 0.03, x1 - 0.11
        p.quad([(u, v, z + 0.006), (w, v, z + 0.006), (w, v + 0.034, z + 0.030), (u, v + 0.034, z + 0.030)], "slate", 0.6, k * 0.25, (0.2, 0.9))
        p.quad([(w, v + 0.036, z), (u, v + 0.036, z), (u, v + 0.036, z + 0.030), (w, v + 0.036, z + 0.030)], "metal", 0.2)
        for i, s in ((u, 1), (w, -1)):
            tri = [(i, v + 0.036, z), (i, v, z), (i, v + 0.036, z + 0.030)]
            p.face(tri if s > 0 else [tri[1], tri[0], tri[2]], [p.sheet.uv("metal", *q) for q in ((0, 1), (0.03, 1), (0, 0))])


def car_park(p):
    """Four open decks with cars on the top one and a stair tower."""
    L = p.level
    x0, y0, x1, y1, h, n = 0.48, -0.28, 0.90, 0.16, 0.085, 4
    body, z = rect(x0, y0, x1, y1), 0.345
    if L == 2:
        p.storeys(body, -0.12, z, "ribbon", 3)
    else:
        p.walls(body, -0.12, z - 0.02, "slate")
        for k in range(n):
            low = 0.075 + k * h
            p.band(body, low - 0.012, low + 0.030 if k < n - 1 else z + 0.022, 0.028, "concrete", L == 0 and k > 1, 1)
    if L == 0:
        d = 0.018
        for i, a in enumerate(body):
            b = body[(i + 1) % 4]
            for k in range(5):  # columns
                c, e = beside(along(a, b, k / 5 + 0.02), along(a, b, k / 5 + 0.055), d)
                p.quad([(*c, 0), (*e, 0), (*e, z - 0.02), (*c, z - 0.02)], "concrete", 0.03)
            for k in range(1, n if i in (0, 3) else 1):  # lamps under the decks
                low = 0.075 + k * h - 0.012
                c, e = beside(a, b, 0.003)
                p.quad([(*c, low - 0.010), (*e, low - 0.010), (*e, low - 0.002), (*c, low - 0.002)], "neon", 0.1, 7 / 8 + 0.01, (0.35, 0.65))
        inner = body[::-1]
        for a, b in zip(inner, inner[1:] + inner[:1]):  # inside of the parapet
            p.quad([(*a, z), (*b, z), (*b, z + 0.022), (*a, z + 0.022)], "concrete", 0.4)
    m0, m1 = y0 + 0.115, y1 - 0.115
    for c, d, rows in ((y0, m0, (0.5, 0.03)), (m0, m1, (0.52, 0.98)), (m1, y1, (0.03, 0.5))):
        p.quad([(x0, c, z), (x1, c, z), (x1, d, z), (x0, d, z)], "asphalt", 9 / 32, 0, rows)
    tower = (x0 + 0.015, y0 + 0.015)
    p.lathe(*tower, [(0.062, -0.12), (0.062, z + 0.11), (0, z + 0.135)], (10, 7, 5)[L], "plain", 0.4)
    if L == 0:
        for k in range(3):
            p.lathe(*tower, [(0.065, 0.115 + k * 0.11), (0.065, 0.150 + k * 0.11)], 10, "glass", 0.5, k / 4, (0.2, 0.7))
        p.picture((x0 - 0.028, y0 + 0.17), (x0 - 0.028, y0 + 0.29), 0.0125, 0.060, "asphalt", 8, 1)
        p.up = z - 0.013
        bay = (x1 - x0) / 9
        for k, front, colour in ((2, 1, 0), (3, 1, 3), (6, 1, 1), (0, 0, 2), (1, 0, 1), (7, 0, 0)):
            p.car(x0 + (k + 0.53) * bay, y0 + 0.066 if front else y1 - 0.066, colour, True, 1 if k % 2 else -1)
        p.car(x0 + 0.21, (y0 + y1) / 2 - 0.02, 2)
        p.up = 0.0


def court(p):
    """Glazed hall that joins the two podiums at the back."""
    L = p.level
    x0, y0, x1, y1, z, ridge = -0.36, 0.52, 0.36, 0.80, 0.16, 0.25
    mid, n = (y0 + y1) / 2, (4, 2, 1)[L]
    for a, b in (((x0, y0), (x1, y0)), ((x1, y1), (x0, y1))):
        p.wall(a, b, -0.12, 0.012, "concrete", 0.5)
        p.wall(a, b, 0.012, z, "glass", 8 / 12)
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        p.quad([(a, y0 - 0.01, z), (b, y0 - 0.01, z), (b, mid, ridge), (a, mid, ridge)], "canopy", (b - a) * 0.6, k * 0.21)
        p.quad([(b, y1 + 0.01, z), (a, y1 + 0.01, z), (a, mid, ridge), (b, mid, ridge)], "canopy", (b - a) * 0.6, k * 0.13)
        if k and L == 0:
            for y in (y0 - 0.01, y1 + 0.01):
                p.bar((a, y, z), (a, mid, ridge), 0.014, (0, y - mid, 0.3), "metal", 0.1)
    if L < 2:
        p.beam((x0, mid, ridge), (x1, mid, ridge), 0.018, "metal", 0.5)
    p.tree(-0.20, 0.43, 0.045)


def plaza(p):
    """Basin with jets and a ring of steel, trees in beds, underground entrance, street."""
    L = p.level
    a, b, c, d = -0.13, -0.66, 0.13, -0.44
    if L == 2:
        p.quad([(a, b, 0.024), (c, b, 0.024), (c, d, 0.024), (a, d, 0.024)], "water", 0.3)
        return
    o = rect(a, b, c, d)
    p.walls(grow(o, 0.022), 0.0, 0.036, "concrete")
    p.ring(grow(o, 0.022), o, 0.036, "concrete")
    p.quad([(*q, 0.030 if L == 0 else 0.036) for q in o], "water", 0.3)
    # Ring standing on a block.
    x, y, r, sides, z = 0.0, -0.55, 0.072, (10, 6)[L], 0.128
    p.crate(x - 0.030, y - 0.022, x + 0.030, y + 0.022, 0.028, 0.062, "concrete", 8, 2, 2)
    tube = [(0.012, 0.016), (-0.014, 0), (0.012, -0.016)]
    for k in range(sides):
        for i in range(3):
            (e, f), (g, h) = tube[i], tube[(i + 1) % 3]
            s, t = 2 * math.pi * k / sides, 2 * math.pi * (k + 1) / sides
            spot = lambda ang, out, side: (x + (r + out) * math.cos(ang), y + side, z + (r + out) * math.sin(ang))
            p.quad([spot(s, e, f), spot(s, g, h), spot(t, g, h), spot(t, e, f)], "metal", 0.03, k * 0.05, (0.2, 0.7))
    for side in (-1, 1):  # beds with trees
        u, v = sorted((side * 0.20, side * 0.37))
        if L == 0:
            p.crate(u, -0.70, v, -0.64, 0.0, 0.032, "concrete", 6, 1, lid="grass")
            p.crate(u, -0.45, v, -0.39, 0.0, 0.032, "concrete", 6, 1, lid="grass")
        for tx, ty in ((0.24, -0.67), (0.33, -0.67), (0.285, -0.42)):
            p.tree(side * tx, ty, 0.050, 0.030)
    if L:
        return
    for u, v in ((-0.085, -0.62), (0.085, -0.62), (-0.085, -0.48), (0.085, -0.48)):
        p.lathe(u, v, [(0.012, 0.028), (0.005, 0.062), (0, 0.080)], 3, "fountain", 0.1, rows=(0, 1))
    for side in (-1, 1):
        p.bench(side * 0.175, -0.55, True)
        for u, v in ((0.175, -0.37), (0.43, -0.725)):
            p.lamp(side * u, v, 0.13)
    # Underground: stairs under a rounded glass hood.
    a, b, c, d = 0.25, -0.575, 0.39, -0.510
    p.crate(a, b, c, d, 0.0, 0.040, "concrete", 8, 1, lid="bronze", top=0)
    p.quad([(a, d - 0.001, 0.088), (a, b, 0.088), (c, b, 0.088), (c, d - 0.001, 0.088)], "canopy", 0.2)
    p.barrel(a, b, c, d, 0.090, 0.030, "canopy", "metal")
    for u, v in ((a + 0.006, b + 0.006), (c - 0.006, b + 0.006)):
        p.lathe(u, v, [(0.005, 0.036), (0.005, 0.090)], 3, "metal", 0.05)
    p.lathe(a - 0.025, b, [(0.004, 0.01), (0.004, 0.125)], 3, "metal", 0.05)
    p.crate(a - 0.044, b - 0.006, a - 0.006, b + 0.006, 0.125, 0.155, "neon", 8, 5, 5)
    # Street: bus at its shelter, cars.
    p.bus(-0.30, -0.788, 1, 0.23)
    p.quad([(-0.40, -0.742, 0.074), (-0.22, -0.742, 0.074), (-0.22, -0.706, 0.080), (-0.40, -0.706, 0.080)], "canopy", 0.15)
    p.quad([(-0.22, -0.742, 0.070), (-0.40, -0.742, 0.070), (-0.40, -0.706, 0.076), (-0.22, -0.706, 0.076)], "canopy", 0.15)
    p.crate(-0.395, -0.711, -0.225, -0.707, 0.010, 0.074, "canopy", 6, 1, 1)
    for x, y, k, way in ((-0.70, -0.862, 0, 1), (-0.12, -0.862, 3, 1), (0.31, -0.788, 2, -1), (0.66, -0.862, 1, 1)):
        p.car(x, y, k, False, way)


def build(sheet, level):
    p = Heights(sheet, level)
    for part in (ground, glass_tower, stone_tower, round_tower, braced_tower, bridge, arcade_hall, garden_terraces, car_park, court, plaza):
        part(p)
    obj = p.finish("skyscraper%d" % level)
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
