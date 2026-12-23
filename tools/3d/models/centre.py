"""The model centre, built by tools/3d/offices.py, which also paints its texture."""
from town_fittings import *


def ground(p):
    """Paving, a street from side to side and parking bays: all in one layer, so nothing can fight."""
    L = p.level
    rows = [(-0.95, -0.85), (-0.85, -0.75), (-0.75, -0.5), (-0.5, -0.39), (-0.39, -0.25), (-0.25, -0.15),
            (-0.15, 0.0), (0.0, 0.125), (0.125, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, 0.95)]
    if L:
        rows = [(-0.95, -0.75), (-0.75, -0.5), (-0.5, -0.39), (-0.39, -0.25), (-0.25, 0.0), (0.0, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, 0.95)]
    if L == 2:
        rows[2:4] = [(-0.5, -0.25)]
    xs = p.cuts(-0.95, 0.95)
    for j, (c, d) in enumerate(rows):
        for a, b in zip(xs, xs[1:]):
            strip, repeat, part = "paving", 0.6, (0.0, 1.0)
            if d == -0.25:
                strip, part = "asphalt", (0.5, 1.0)
            elif d == -0.15 and -0.26 < a < 0.24:
                strip, part = "asphalt", (0.03, 0.5)
            p.quad([(a, c, 0.012), (b, c, 0.012), (b, d, 0.012), (a, d, 0.012)], strip, (b - a) * 0.625, a * 0.625 + (j * 0.375 if strip == "paving" else 0), part)
    ys = p.cuts(-0.95, 0.95)
    for line in ([(x, -0.95) for x in xs], [(0.95, y) for y in ys], [(x, 0.95) for x in xs[::-1]], [(-0.95, y) for y in ys[::-1]]):
        for a, b in zip(line, line[1:]) if L == 0 else [(line[0], line[-1])]:
            p.wall(a, b, -0.12, 0.012, "concrete", 0.25)


def headquarters(p):
    """Office slab on a podium, back left: the tallest building."""
    L = p.level
    podium, x0, y0, x1, y1 = rect(-0.92, 0.44, -0.08, 0.92), -0.80, 0.56, -0.20, 0.78
    slab, foot, z = rect(x0, y0, x1, y1), 0.27, 0.27 + 9 * 0.105
    p.base(podium, 0.105, "shop", 1, awnings=False)
    p.storeys(podium, 0.105, 0.195, "glass", 1, 3)
    p.top(podium, 0.195, 0.014)
    p.band(podium, 0.098, 0.112, 0.022, "metal", True)
    if L < 2:
        p.storeys(rect(x0 + 0.035, y0 + 0.035, x1 - 0.035, y1 - 0.035), 0.195, foot, "glass", 1)
        p.lid(slab, foot, "concrete", up=False)
        for k in range(5 if L == 0 else 0):  # the slab stands on columns
            x = x0 + 0.02 + k * (x1 - x0 - 0.04) / 4
            for y in (y0 + 0.015, y1 - 0.015) if k in (0, 4) else (y0 + 0.015,):
                p.walls(rect(x - 0.009, y - 0.009, x + 0.009, y + 0.009), 0.195, foot, "concrete")
    p.storeys(slab, foot if L < 2 else 0.195, z, "curtain", 9, 2, (1, 3))
    for a, b in ((slab[1], slab[2]), (slab[3], slab[0])):  # stone ends with a lit staircase
        n = (4, 4, 2)[L]
        p.wall(a, b, foot if L < 2 else 0.195, z, "plain", 0.25, n, shift=0.375)
        if L == 0:
            a, b = along(a, b, 0.36), along(a, b, 0.64)
            c, d = beside(a, b, 0.009)
            for k in range(9):
                low, high = foot + 0.105 * k, foot + 0.105 * (k + 1)
                p.quad([(*c, low), (*d, low), (*d, high), (*c, high)], "glass", 1 / 12, (k * 5 % 12) / 12)
            for e, f in ((a, c), (d, b)):
                p.wall(e, f, foot, z, "metal", 0.02)
    p.top(slab, z)
    if L < 2:
        p.fins(slab[0], slab[1], foot, z, 6, 0.024, 0.013, ends=True)
        p.fins(slab[2], slab[3], foot, z, 2, 0.018, 0.012, ends=True)
        low = foot + 6 * 0.105
        for a, b in ((slab[0], slab[1]), (slab[2], slab[3])):  # plant floor
            c, d = beside(a, b, 0.030)
            p.quad([(*c, low), (*d, low), (*d, low + 0.045), (*c, low + 0.045)], "plant", 1 / 4, 1 / 4)
            p.quad([(*c, low + 0.045), (*d, low + 0.045), (*b, low + 0.045), (*a, low + 0.045)], "metal", 0.6)
    # Roof: lift house behind louvres, cooling, tank, aerials.
    house = rect(x0 + 0.13, y0 + 0.05, x1 - 0.17, y1 - 0.045)
    p.walls(house, z, z + 0.085, "metal")
    p.lid(house, z + 0.085, "roof")
    if L < 2:
        p.band(house, z + 0.075, z + 0.090, 0.014, "concrete", True, 1)
        p.crate(x1 - 0.14, y0 + 0.04, x1 - 0.08, y0 + 0.10, z, z + 0.055, side=5)
        p.crate(x0 + 0.03, y0 + 0.05, x0 + 0.10, y0 + 0.12, z, z + 0.05, side=6, top=1)
    if L == 0:
        for k in range(2):
            x = x0 + 0.17 + k * 0.12
            p.crate(x, y0 + 0.075, x + 0.055, y0 + 0.135, z + 0.085, z + 0.112, side=4 + k, top=k)
        p.lathe(x0 + 0.065, y1 - 0.06, [(0.030, z), (0.030, z + 0.07), (0, z + 0.085)], 8, "metal", 0.4)
        for d, h in ((0.026, 0.13), (0.018, 0.165)):
            p.beam((-0.30 - d, 0.70, z + h), (-0.30 + d, 0.70, z + h), 0.007, "metal", 0.05)
        # Entrance under a canopy.
        p.picture((-0.61, 0.44), (-0.39, 0.44), 0.012, 0.096, "entrance", 8, 1)
        p.box(-0.64, 0.345, -0.36, 0.44, 0.100, 0.118, "sign", "canopy", bottom=True)
        for x in (-0.625, -0.375):
            p.lathe(x, 0.36, [(0.006, 0.01), (0.006, 0.10)], 4, "metal", 0.05)
    if L < 2:
        p.lathe(-0.30, 0.70, [(0.011, z), (0.008, z + 0.1), (0.004, z + 0.2)], 4 - L, "mast", 0.1)


def hotel(p):
    """The old grand hotel, back right: arcade, round corner towers with domes, slate roofs."""
    L = p.level
    x0, y0, x1, y1 = 0.04, 0.57, 0.885, 0.92
    body, low, z = rect(x0, y0, x1, y1), 0.115, 0.59
    p.base(body, low, "arcade")
    p.storeys(body, low, z, "stone", 5, 2)
    p.band(body, z - 0.012, z + 0.020, 0.028, "cornice", False, 1)
    eaves = grow(body, 0.012 if L < 2 else 0.0)
    roof = p.slope(eaves, 0.055, z + (0.018 if L < 2 else 0), 0.715, "slate" if L == 0 else "mansard", 8.1)
    top = p.slope(roof, 0.10, 0.715, 0.760, "slate")
    p.lid(top, 0.760, "lead")
    if L == 0:
        face = y0 + 0.006
        for x in (0.155, 0.235, 0.315, 0.605, 0.685, 0.765):
            p.dormer((x, face), (x + 0.05, face), z + 0.02, z + 0.078, 0.036)
        for k in range(2):
            y = y0 + 0.13 + k * 0.10
            p.dormer((x1 - 0.006, y), (x1 - 0.006, y + 0.05), z + 0.02, z + 0.078, 0.036)
            p.dormer((x0 + 0.006, y + 0.05), (x0 + 0.006, y), z + 0.02, z + 0.078, 0.036)
    for x in (0.17, 0.33, 0.63, 0.77):
        p.chimney(x, 0.80, 0.68, 0.815)
    # Middle pavilion with a steep roof.
    a, b, front = 0.355, 0.585, y0 - 0.035
    wing, high = rect(a, front, b, y0 + 0.13), z + 0.075
    p.base(wing, low, "arcade", 1, (2,))
    p.storeys(wing, low, z, "stone", 5, 1, (2,))
    p.storeys(wing, z, high, "stone", 1, 3)
    p.band(wing, low - 0.004, low + 0.010, 0.014, "concrete", skip=(2,))
    p.band(wing, high - 0.010, high + 0.018, 0.022, "cornice", False, 1)
    crown = p.slope(grow(wing, 0.008), 0.052, high + (0.016 if L < 2 else 0), high + 0.145, "slate")
    p.lid(crown, high + 0.145, "lead")
    if L == 0:
        mid = (a + b) / 2  # clock in a gable
        p.crate(mid - 0.036, front + 0.002, mid + 0.036, front + 0.075, high + 0.016, high + 0.092, "concrete", 16, 2, 2, lid="lead")
        turns = [2 * math.pi * k / 10 for k in range(10)]
        p.face([(mid + 0.032 * math.cos(t), front - 0.002, high + 0.054 + 0.032 * math.sin(t)) for t in turns],
               [p.sheet.uv("discs", 0.5 / 16 + 0.029 * math.cos(t), 0.5 - 0.46 * math.sin(t)) for t in turns])
        for k in (1, 3):  # balconies
            for x in (a + 0.018, mid + 0.012):
                p.balcony((x, front), (x + 0.085, front), low + 0.095 * k + 0.004)
        p.picture((mid - 0.062, front), (mid + 0.062, front), 0.022, 0.108, "entrance", 8, 0)
        for k in range(2):
            d = 0.052 - k * 0.020
            p.box(mid - 0.05 - d, front - d, mid + 0.05 + d, front - 0.002, 0.0, 0.018 + k * 0.006, "concrete", "concrete")
        p.quad([(mid - 0.07, front - 0.055, 0.112), (mid + 0.07, front - 0.055, 0.112), (mid + 0.07, front, 0.128), (mid - 0.07, front, 0.128)], "canopy", 0.12)
        p.quad([(mid + 0.07, front - 0.055, 0.109), (mid - 0.07, front - 0.055, 0.109), (mid - 0.07, front, 0.125), (mid + 0.07, front, 0.125)], "canopy", 0.12)
        for c, d in ((x0 + 0.075, a), (b, x1 - 0.085)):  # the arcade stands forward, with a terrace on it
            f = y0 - 0.026
            p.quad([(c, f, 0.0), (d, f, 0.0), (d, f, low), (c, f, low)], "arcade", 0.5 if d - c > 0.23 else 1 / 3)
            p.quad([(c, f, low), (d, f, low), (d, f, low + 0.030), (c, f, low + 0.030)], "parapet", 0.25)
            p.quad([(d, f + 0.002, low), (c, f + 0.002, low), (c, f + 0.002, low + 0.030), (d, f + 0.002, low + 0.030)], "parapet", 0.25)
            p.quad([(c, f, low + 0.011), (d, f, low + 0.011), (d, y0, low + 0.011), (c, y0, low + 0.011)], "paving", 0.2)
    # Corner towers.
    sides, tip = (10, 7, 5)[L], 0.695
    for x in (x0 + 0.015, x1 - 0.015):
        y, r, turn = y0 + 0.012, 0.070, math.pi / sides
        buried = lambda u, v: x0 < u < x1 and v > y0
        if L == 2:
            p.lathe(x, y, [(r, -0.12), (r, tip)], sides, "stone", 4 / 6, turn=turn, hide=buried)
            p.lathe(x, y, [(r + 0.01, tip), (0, tip + 0.13)], sides, "copper", 0.5, turn=turn)
            continue
        p.lathe(x, y, [(r, -0.12 * L), (r, low)], sides, "arcade", 4 / 6, turn=turn, hide=buried)
        p.lathe(x, y, [(r, low + (z - low) * k / 5) for k in range(6)], sides, "stone", 4 / 6, 1 / 6, turn=turn, hide=buried)
        p.lathe(x, y, [(r, z), (r, tip)], sides, "stone", 4 / 6, turn=turn)
        p.lathe(x, y, [(r, tip - 0.014), (r + 0.015, tip), (r + 0.015, tip + 0.010), (r - 0.004, tip + 0.012)][2 * L:], sides, "concrete", 0.4, turn=turn)
        dome = [(r - 0.002, tip + 0.010), (r - 0.007, tip + 0.045), (r * 0.62, tip + 0.080), (r * 0.22, tip + 0.100)]
        p.lathe(x, y, dome if L == 0 else [dome[0], (r * 0.75, tip + 0.07), (0, tip + 0.12)], sides, "copper", 0.5, rows=(0, 1), turn=turn)
        if L == 0:
            p.lathe(x, y, [(0.016, tip + 0.098), (0.014, tip + 0.122), (0, tip + 0.150)], 5, "copper", 0.2)
            p.lathe(x, y, [(0.004, tip + 0.135), (0.003, tip + 0.185)], 3, "bronze", 0.05)


def department_store(p):
    """Banded floors, a set-back top storey and a glazed round tower on the corner to the square."""
    L = p.level
    x0, y0, x1, y1, c = 0.46, -0.14, 0.90, 0.42, 0.11
    body, z = [(x0, y0 + c), (x0 + c, y0), (x1, y0), (x1, y1), (x0, y1)], 0.415
    p.base(body, 0.105, "shop", 2, (0,), awnings=False)
    p.storeys(body, 0.105, z, "ribbon", 3, 1, (0,))
    p.band(body, 0.096, 0.112, 0.042, "metal", True, 1)
    for k in (1, 2):
        p.band(body, 0.105 + k * 0.1033 - 0.006, 0.105 + k * 0.1033 + 0.006, 0.013, skip=(0, 2, 3))
    p.top(body, z, 0.014, 0.034)
    upper, high = rect(x0 + 0.055, y0 + 0.06, x1 - 0.03, y1 - 0.05), 0.505
    p.storeys(upper, z, high, "glass", 1, 4)
    p.lid(upper, high, "lead")
    p.band(upper, high - 0.010, high + 0.004, 0.024, "concrete", True)
    # Tower.
    x, y, r, sides, top = x0 + c, y0 + c, 0.120, (10, 7, 6)[L], 0.70
    buried = lambda u, v: u > x0 + 0.03 and v > y0 + 0.03
    n, low = (3, 2, 1)[L], 0.105 if L < 2 else -0.12
    if L < 2:
        p.lathe(x, y, [(r, -0.12 * L), (r, 0.105)], sides, "shop", 5 / 6, 1 / 6, hide=buried)
    p.lathe(x, y, [(r, low + (z - low) * k / n) for k in range(n + 1)], sides, "curtain", 0.75, hide=buried)
    p.lathe(x, y, [(r, z + (top - z) * k / n) for k in range(n + 1)], sides, "curtain", 0.75, 0.25)
    if L < 2:
        p.lathe(x, y, [(r, top - 0.006), (r + 0.024, top), (r + 0.024, top + 0.014), (r - 0.024, top + 0.016)][L:], sides, "concrete", 0.6)
        p.lathe(x, y, [(r - 0.022, top + 0.014), (r - 0.022, top + 0.040)], sides, "neon", 0.10, 4 / 8 + 0.01)
        p.lathe(x, y, [(r - 0.012, top + 0.040), (0.02, top + 0.066), (0, top + 0.068)], sides, "lead", 1.0, rows=(0, 1))
    else:
        p.lathe(x, y, [(r, top), (0, top + 0.06)], sides, "lead", 1.0)
    if L == 0:
        p.lathe(x, y, [(r + 0.006, 0.600), (r + 0.006, 0.610), (r - 0.002, 0.611)], sides, "metal", 0.6)
        p.lathe(x, y, [(r + 0.040, 0.098), (r + 0.040, 0.113), (r, 0.114)], sides, "metal", 0.6, hide=lambda u, v: u > x0 + 0.02 and v > y0 + 0.02)
        p.lathe(x, y, [(0.007, top + 0.06), (0.004, top + 0.19)], 4, "mast", 0.1)
        # Roof light over the escalators, machines, lit board towards the square.
        a, b, c, d, h = 0.66, 0.02, 0.76, 0.24, high + 0.004
        p.walls(rect(a, b, c, d), high, h + 0.016, "metal")
        mid, h = (a + c) / 2, h + 0.016
        p.quad([(c, b, h), (c, d, h), (mid, d, h + 0.035), (mid, b, h + 0.035)], "canopy", 0.35)
        p.quad([(a, d, h), (a, b, h), (mid, b, h + 0.035), (mid, d, h + 0.035)], "canopy", 0.35)
        for tri in ([(a, b, h), (c, b, h), (mid, b, h + 0.035)], [(c, d, h), (a, d, h), (mid, d, h + 0.035)]):
            p.face(tri, [p.sheet.uv("canopy", s, t) for s, t in ((0, 1), (0.1, 1), (0.05, 0))])
        p.crate(0.79, -0.04, 0.85, 0.03, high, high + 0.045, side=4, top=1)
        p.crate(0.79, 0.06, 0.85, 0.13, high, high + 0.045, side=5, top=2)
        p.crate(0.545, 0.10, 0.561, 0.33, high + 0.022, high + 0.092, "sign", 4, 1, 1)
        for y in (0.14, 0.29):
            p.crate(0.549, y - 0.005, 0.557, y + 0.005, high, high + 0.022, "metal", 32)
    if L < 2:
        p.crate(0.76, 0.27, 0.85, 0.35, high, high + 0.075, side=6, top=12)


def picture_house(p):
    """Cinema on the left: curved hall, stepped front, marquee and a neon fin."""
    L = p.level
    x0, y0, y1, f = -0.92, -0.18, 0.28, -0.46
    hall = rect(x0, y0 + 0.03, f - 0.08, y1 - 0.03)
    p.walls(hall, -0.12, 0.25, "brick", rows=BRICK)
    p.barrel(x0, y0 + 0.03, f - 0.08, y1 - 0.03, 0.25, 0.12, "copper", "plain")
    front, core = rect(f - 0.10, y0, f, y1), rect(f - 0.12, y0 + 0.10, f + 0.014, y1 - 0.10)
    p.walls(front, -0.12, 0.40, "plain", 3)
    p.walls(core, -0.12, 0.50, "plain", 4)
    for o, h in ((front, 0.40), (core, 0.50)):
        p.lid(o, h, "roof")
        p.band(o, h - 0.018, h + 0.004, 0.011, upto=1)
    face, mid = f + 0.014, (y0 + y1) / 2
    marquee = [(face, y0 + 0.05), (face + 0.095, y0 + 0.085), (face + 0.095, y1 - 0.085), (face, y1 - 0.05)]
    p.walls(marquee, 0.108, 0.150, "sign")
    p.lid(marquee, 0.150, "roof")
    if L < 2:
        p.lid(marquee, 0.108, "canopy", up=False)
        p.crate(f + 0.001, y0 + 0.052, f + 0.070, y0 + 0.072, 0.15, 0.56, "neon", 8, 0, 1)
    if L:
        return
    p.band(hall, 0.238, 0.256, 0.010, "concrete", skip=(1,))
    p.fins(hall[0], hall[1], 0.0, 0.238, 6, 0.018, 0.022, "concrete")
    p.crate(x0 + 0.13, mid - 0.020, x0 + 0.19, mid + 0.020, 0.355, 0.394, side=5, top=12)
    p.crate(f + 0.070, y0 + 0.055, f + 0.080, y0 + 0.069, 0.15, 0.60, "neon", 8, 2, 2)  # lit edge of the fin
    p.crate(f + 0.020, y0 + 0.055, f + 0.070, y0 + 0.069, 0.56, 0.585, "neon", 8, 1, 1)
    p.band(marquee, 0.146, 0.155, 0.006, "metal", skip=(3,))
    for k in range(4):  # tall windows between ribs
        y = y0 + 0.118 + k * 0.0565
        for j in range(3):
            p.picture((face, y), (face, y + 0.054), 0.19 + j * 0.085, 0.19 + (j + 1) * 0.085, "glass", 12, (k * 5 + j * 7) % 12, 0.003)
    for k in range(5):
        y = y0 + 0.117 + k * 0.0565
        p.crate(face - 0.001, y - 0.005, face + 0.018, y + 0.005, 0.155, 0.475, "concrete", 16, k, k)
    for k, y in enumerate((y0 + 0.105, mid - 0.043, y1 - 0.191)):
        p.picture((face, y), (face, y + 0.086), 0.012, 0.100, "entrance", 8, (5, 4, 5)[k])
    for y in (y0 + 0.012, y1 - 0.082):  # posters
        p.crate(f - 0.002, y, f + 0.006, y + 0.066, 0.03, 0.095, "sign", 16, 3, 3)
    p.box(face - 0.001, y0 + 0.10, face + 0.05, y1 - 0.10, 0.0, 0.019, "concrete", "concrete")


def brick_corner(p):
    """Brick shops and offices, front left, with fire escape and water tank; a lower town house behind."""
    L = p.level
    x0, y0, x1, y1, m = -0.90, -0.90, -0.46, -0.42, -0.61
    body, z = rect(x0, y0, x1, m), 0.515
    p.base(body, 0.105, "shop", 2, (2,))
    p.storeys(body, 0.105, z, "brick", 4, 2)
    p.band(body, 0.099, 0.112, 0.012, "concrete", skip=(2,))
    p.top(body, z, 0.006, 0.040)
    p.band(body, z - 0.024, z + 0.008, 0.026, "cornice", False, 1)
    house, high = rect(x0, m, x1, y1), 0.375
    p.base(house, 0.105, "arcade", 4, (0,))
    p.storeys(house, 0.105, high, "stone", 3, 4, (0,))
    p.band(house, high - 0.012, high + 0.014, 0.020, "cornice", False, 1, skip=(0,))
    # Tiled roof with a gable to the brick wall, hipped to the street.
    e, w, s, n = x1 + 0.012, x0 - 0.012, m, y1 + 0.012
    ridge, zr, ze = y1 - 0.085, high + 0.105, high + (0.012 if L < 2 else 0)
    a, b = (x0 + 0.07, ridge, zr), (x1 - 0.07, ridge, zr)
    p.quad([(e, n, ze), (w, n, ze), a, b], "tile", 0.45)
    p.quad([(w, s, ze), (e, s, ze), b, a], "tile", 0.45)
    for tri in ([(e, s, ze), (e, n, ze), b], [(w, n, ze), (w, s, ze), a]):
        p.face(tri, [p.sheet.uv("tile", u, t) for u, t in ((0, 1), (0.2, 1), (0.1, 0))])
    p.chimney(x1 - 0.10, ridge - 0.02, high + 0.06, zr + 0.05)
    p.chimney(x0 + 0.12, ridge - 0.02, high + 0.06, zr + 0.05)
    # Roof of the brick building.
    x, y, r, sides = x0 + 0.10, m - 0.085, 0.044, (10, 7, 5)[L]
    p.lathe(x, y, [(r, z + (0 if L else 0.065)), (r, z + 0.150), (0, z + 0.182)], sides, "bronze", 0.5)
    if L < 2:
        p.crate(x1 - 0.13, m - 0.13, x1 - 0.05, m - 0.04, z, z + 0.085, "brick", 6, 1, 1, BRICK, lid="roof")
    if L:
        return
    p.lid(p.circle(x, y, r, sides), z + 0.065, "roof", up=False)
    for k in range(4):
        dx, dy = (r * 0.72 * math.cos(math.pi * (k + 0.5) / 2), r * 0.72 * math.sin(math.pi * (k + 0.5) / 2))
        p.lathe(x + dx, y + dy, [(0.006, z), (0.006, z + 0.066)], 3, "metal", 0.05)
    p.lathe(x, y, [(r + 0.002, z + 0.106), (r + 0.002, z + 0.113)], sides, "metal", 0.2)
    p.picture((x1 - 0.105, m - 0.13), (x1 - 0.075, m - 0.13), z + 0.008, z + 0.068, "entrance", 8, 7)
    p.crate(-0.70, m - 0.12, -0.63, m - 0.06, z, z + 0.026, "metal", 16, 2, lid="canopy")
    p.crate(-0.76, y0 + 0.05, -0.71, y0 + 0.10, z, z + 0.038, side=5, top=1)
    p.chimney(-0.86, y0 + 0.06, z, z + 0.115)
    board = x1 - 0.045  # lit board over the square
    p.crate(board - 0.012, y0 + 0.03, board, y0 + 0.16, z + 0.050, z + 0.135, "sign", 6, 2, 2)
    for y in (y0 + 0.05, y0 + 0.14):
        p.crate(board - 0.010, y - 0.004, board - 0.002, y + 0.004, z, z + 0.050, "metal", 32)
    a, b = -0.665, -0.575  # raised middle of the parapet
    p.crate(a, y0 - 0.008, b, y0 + 0.012, z + 0.036, z + 0.066, "concrete", 8, 2, 2)
    # Fire escape on the front: landings with railings, flights between them.
    a, b = -0.855, -0.735
    for k in range(4):
        h = 0.120 + 0.1025 * k
        p.balcony((a, y0), (b, y0), h, 0.034, 0.030, "scaffold", 0.0, 0.125, (0.36, 0.74))
        if k:
            u, v = (a + 0.02, b - 0.02) if k % 2 else (b - 0.02, a + 0.02)
            for y, turn in ((y0 - 0.022, 1), (y0 - 0.020, -1)):
                flight = [(u, y, h - 0.1025), (u, y, h - 0.088), (v, y, h + 0.014), (v, y, h)]
                p.quad(flight[::turn * (1 if u > v else -1)], "bronze", 0.2)


def ribbon_house(p):
    """Offices of the fifties, front right: banded floors, two storeys set back behind a terrace."""
    L = p.level
    x0, y0, x1, y1 = 0.50, -0.90, 0.90, -0.42
    body, z = rect(x0, y0, x1, y1), 0.405
    p.base(body, 0.105, "shop", 1)
    p.storeys(body, 0.105, z, "ribbon", 3, 1)
    p.band(body, 0.098, 0.113, 0.016, "concrete", True)
    for k in (1, 2):
        p.band(body, 0.105 + 0.1 * k - 0.007, 0.105 + 0.1 * k + 0.005, 0.014, skip=(2,))
    p.top(body, z, 0.012, 0.032)
    upper, high = rect(x0 + 0.075, y0 + 0.075, x1 - 0.018, y1 - 0.018), 0.605
    p.storeys(upper, z, high, "curtain", 2, 2)
    p.top(upper, high, 0.022, 0.022)
    u0, v0, u1, v1 = *upper[0], *upper[2]
    if L < 2:
        p.crate(u1 - 0.13, v1 - 0.16, u1 - 0.04, v1 - 0.05, high, high + 0.080, "concrete", 8, 1, lid="roof")
        p.crate(u0 + 0.05, v0 + 0.05, u0 + 0.12, v0 + 0.12, high, high + 0.050, side=5, top=1)
    if L:
        return
    p.fins(upper[0], upper[1], z + 0.012, high, 5, 0.014, 0.009)
    p.fins(upper[3], upper[0], z + 0.012, high, 6, 0.014, 0.009)
    p.crate(u0 + 0.05, v0 + 0.15, u0 + 0.12, v0 + 0.22, high, high + 0.050, side=4, top=2)
    p.crate(u0 + 0.12, v0 + 0.07, u0 + 0.23, v0 + 0.10, high, high + 0.028, side=9, top=10)
    p.lathe(u1 - 0.07, v0 + 0.07, [(0.034, high), (0.034, high + 0.055), (0, high + 0.068)], 7, "metal", 0.4)
    p.lathe(u1 - 0.06, v1 - 0.07, [(0.005, high + 0.08), (0.003, high + 0.20)], 3, "mast", 0.05)
    for x, y, w, d in ((x0 + 0.13, y0 + 0.018, 0.20, 0.022), (x0 + 0.018, y0 + 0.13, 0.022, 0.24)):  # terrace
        p.crate(x, y, x + w, y + d, z, z + 0.044, "leaves", 4, 0, 1)
    door = -0.66
    p.picture((x0, door + 0.055), (x0, door - 0.055), 0.012, 0.096, "entrance", 8, 1)
    p.box(x0 - 0.050, door - 0.075, x0, door + 0.075, 0.100, 0.116, "sign", "canopy", bottom=True)
    p.box(x0 - 0.030, door - 0.060, x0 - 0.001, door + 0.060, 0.0, 0.020, "concrete", "concrete")


def square(p):
    L = p.level
    # Fountain with a column on steps.
    x, y = 0.0, 0.14
    if L == 2:
        p.lid(p.circle(x, y, 0.15, 6), 0.022, "water")
        p.lathe(x, y, [(0.040, 0.0), (0, 0.46)], 4, "concrete", 0.3)
    else:
        sides, thin = (12, 8)[L], (6, 4)[L]
        rim = [(0.190, 0.0), (0.190, 0.022), (0.150, 0.026), (0.146, 0.060), (0.126, 0.060), (0.126, 0.046)]
        p.lathe(x, y, rim if L == 0 else [rim[0], rim[3], rim[5]], sides, "concrete", 1.0, rows=(0.1, 0.8))
        p.lid(p.circle(x, y, 0.126, sides), 0.046, "water")
        p.lathe(x, y, [(0.044, 0.04), (0.040, 0.13), (0.054, 0.145), (0.026, 0.155)][L:], thin, "plain", 0.3, rows=(0, 1))
        p.lathe(x, y, [(0.021, 0.14), (0.017, 0.39), (0.032, 0.405), (0, 0.417)], thin, "concrete", 0.2, rows=(0, 1))
        p.lathe(x, y, [(0.008, 0.408), (0.026, 0.438), (0, 0.468)], thin, "copper", 0.3, rows=(0, 1))
    if L == 0:  # water falling from the foot of the column
        p.lathe(x, y, [(0.082, 0.045), (0.058, 0.080), (0.040, 0.092)], 6, "fountain", 0.12, rows=(0, 1))
    # Gardens in front of the street.
    for side in (-1, 1):
        a, b = sorted((side * 0.105, side * 0.385))
        if L < 2:
            p.slab(a, -0.88, b, -0.46, 0.028, "grass", 0.25, (0.04, 0.46))
        else:
            p.quad([(a, -0.88, 0.022), (b, -0.88, 0.022), (b, -0.46, 0.022), (a, -0.46, 0.022)], "grass", 0.2, 0, (0.04, 0.46))
        for tx, ty, size in ((0.17, -0.81, 0.062), (0.32, -0.77, 0.070), (0.20, -0.53, 0.068)):
            p.tree(side * tx, ty, size, 0.028)
        for tx, ty in ((0.26, 0.31), (0.35, 0.44)) if side > 0 else ((0.27, 0.33),):
            p.tree(side * tx, ty, 0.055)
        if L == 0:
            p.quad([(a + 0.09, -0.70, 0.036), (b - 0.09, -0.70, 0.036), (b - 0.09, -0.63, 0.036), (a + 0.09, -0.63, 0.036)], "flowers", 0.06, 0.14 if side > 0 else 0.015)
            p.bench(side * 0.088, -0.56, True)
            for lx, ly in ((0.088, -0.435), (0.23, 0.20)):
                p.lamp(side * lx, ly)
    if L < 2:
        p.lathe(0, -0.67, [(0.075, 0.0), (0.072, 0.036)], 12 - 4 * L, "concrete", 0.5)
        p.disc(0, -0.67, 0.036, 0.072, 6, 12 - 4 * L)
    if L == 0:
        p.lathe(-0.245, -0.06, [(0.030, 0.0), (0.030, 0.070)], 6, "shop", 0.5, 0.5)  # kiosk
        p.lathe(-0.245, -0.06, [(0.046, 0.068), (0.030, 0.092), (0, 0.110)], 6, "copper", 0.4, rows=(0, 1))
        p.lathe(0, -0.67, [(0.016, 0.034), (0.010, 0.075), (0.022, 0.088), (0, 0.098)], 5, "bronze", 0.2, rows=(0, 1))
        # Underground: stairs between parapets under a glass roof, with a lit sign.
        a, b, c, d = 0.16, -0.100, 0.29, -0.035
        p.crate(a, b, c, d, 0.0, 0.040, "concrete", 8, 1, lid="asphalt")
        p.quad([(a + 0.006, b + 0.006, 0.045), (c - 0.006, b + 0.006, 0.045), (c - 0.006, d - 0.006, 0.045), (a + 0.006, d - 0.006, 0.045)], "bronze", 0.01, 0.012, (0.42, 0.46))
        for u in (a + 0.01, c - 0.01):
            p.lathe(u, b + 0.008, [(0.004, 0.036), (0.004, 0.088)], 3, "metal", 0.05)
        p.box(a - 0.008, b - 0.008, c + 0.008, d + 0.008, 0.086, 0.094, "metal", "canopy", bottom=True)
        p.lathe(a - 0.025, b + 0.01, [(0.004, 0.01), (0.004, 0.12)], 3, "metal", 0.05)
        p.crate(a - 0.042, b + 0.005, a - 0.008, b + 0.015, 0.115, 0.143, "neon", 8, 5, 5)
    # Traffic keeps to the right.
    p.bus(-0.62, -0.352, 0)
    p.bus(0.115, -0.287, 5, 0.25)
    p.bus(0.62, -0.352, 2)
    for k, x in enumerate((-0.225, -0.175, -0.075, 0.025, 0.125)):
        p.car(x, -0.196, (3, 1, 2, 0, 3)[k], True, 1 if k % 3 else -1)
    for x, y, k, way in ((0.31, -0.352, 1, 1), (-0.36, -0.287, 0, -1)):
        p.car(x, y, k, False, way)


def build(sheet, level):
    p = City(sheet, level)
    for part in (ground, headquarters, hotel, department_store, picture_house, brick_corner, ribbon_house, square):
        part(p)
    obj = p.finish("centre%d" % level)
    # Crowns are round, whatever the angle between their faces.
    top, pixels = sheet.strips["leaves"]
    low, high = 1 - (top + pixels) / sheet.size, 1 - top / sheet.size
    uv, soft = obj.data.uv_layers[0].data, set()
    for f in obj.data.polygons:
        if all(low < uv[i].uv[1] < high for i in f.loop_indices):
            soft.update(f.edge_keys)
    for e in obj.data.edges:
        if e.key in soft:
            e.use_edge_sharp = False
    return [obj]
