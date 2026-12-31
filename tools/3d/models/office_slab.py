"""The model office_slab, built by tools/3d/offices.py, which also paints its texture."""
from town_fittings import *
from models.centre_tower import Heights

X0, Y0, X1, Y1 = -0.72, 0.10, 0.44, 0.34  # the slab
FOOT, STEP, FLOORS = 0.165, 0.094, 8
TOP = FOOT + STEP * FLOORS
BACK = 0.302  # front of the podium behind the slab
DOOR = X0 + 0.145 * 5.5  # middle of the entrance
RED, CREAM, GREEN = ((k * 1024 / 6 + 5 + 12 * i) / 1024 for k, i in ((3, 2), (3, 1), (0, 2)))  # single stripes of the painted awnings


def plate(p, a, b, z0, z1, out, strip, repeat=None, d=0.0):
    """Ledge on the wall a-b: front, top and underside."""
    (c, e), (a, b), long = beside(a, b, d + out), beside(a, b, d), repeat or math.dist(a, b)
    p.quad([(*c, z0), (*e, z0), (*e, z1), (*c, z1)], strip, long)
    p.quad([(*c, z1), (*e, z1), (*b, z1), (*a, z1)], strip, long)
    if p.level == 0:
        p.quad([(*a, z0), (*b, z0), (*e, z0), (*c, z0)], strip, long)


def pole(p, x, y, z0, z1, r=0.005, strip="metal", sides=3):
    p.lathe(x, y, [(r, z0), (r * 0.8, z1)], sides, strip, 0.04)


def ground(p):
    """Paving, lawn, drive and car park in one layer, cut along one grid."""
    L = p.level
    xs = [-0.90, -0.75, -0.50, -0.25, 0.0, 0.125, 0.25, 0.50, 0.75, 0.85, 0.90]
    ys = [-0.90, -0.85, -0.75, -0.61, -0.50, -0.39, -0.25, 0.0, 0.25, 0.50, 0.75, 0.90]
    if L == 2:
        xs, ys = ([v for v in vs if abs(v) == 0.9 or v * 4 % 1 == 0] for vs in (xs, ys))
    bays = {-0.75: (0.5, 0.03), -0.61: (0.5, 1.0), -0.50: (0.03, 0.5), -0.39: (0.5, 0.03), -0.25: (0.5, 1.0)}
    for j, (c, d) in enumerate(zip(ys, ys[1:])):
        for a, b in zip(xs, xs[1:]):
            if c == 0.5 and -0.75 <= a < 0.75 or c == 0.25 and -0.5 <= a < 0.25:
                continue  # wholly below a building
            low = [(a, c, 0.012), (b, c, 0.012), (b, d, 0.012), (a, d, 0.012)]
            if 0.25 <= a < 0.85 and d in bays and (d > -0.75 or L < 2):
                p.quad(low, "asphalt", (b - a) * 0.625, a * 0.625, bays[d])
            elif a == 0.125 and d <= -0.25:
                p.quad(low[1:] + low[:1], "asphalt", (d - c) * 0.625, c * 0.625, (0.5, 1.0))
            elif -0.25 <= a < 0.125 and -0.85 <= c and d <= -0.25 or d == -0.75 and -0.75 <= a < -0.25:
                p.quad(low, "grass", (b - a) * 0.6, a * 0.6 + j * 0.2, (0.04, 0.46))
            else:
                p.quad(low, "paving", (b - a) * 0.625, a * 0.625 + j * 0.375)
    for line in ([(x, -0.90) for x in xs], [(0.90, y) for y in ys], [(x, 0.90) for x in xs[::-1]], [(-0.90, y) for y in ys[::-1]]):
        for a, b in zip(line, line[1:]) if L == 0 else [(line[0], line[-1])]:
            p.wall(a, b, -0.12, 0.012, "concrete", 0.25)


def slab(p):
    """Eight storeys between blank stone ends, on columns: mullions and blinds in front, a concrete grid behind."""
    L = p.level
    front, back = ((X0, Y0), (X1, Y0)), ((X1, Y1), (X0, Y1))
    for (a, b), strip, bays, low in ((front, "curtain", 10 / 8, FOOT), (back, "glass" if L < 2 else "ribbon", 14 / 12, 0.13)):
        for k in range(FLOORS):
            z0, z1 = FOOT + STEP * k if k else low, FOOT + STEP * (k + 1)
            p.quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], strip, bays, (k * 5 % 8) / (8 if strip == "curtain" else 12))
    p.top(rect(X0, Y0, X1, Y1), TOP, 0.010, 0.030)
    for x in (X0 - 0.024, X1):
        end = rect(x, Y0 - 0.032, x + 0.024, Y1 + 0.042)
        for i, a in enumerate(end):
            b = end[(i + 1) % 4]
            p.wall(a, b, -0.12, TOP + 0.045, "plain", 0.22 if i % 2 else 0.03, (5, 3, 2)[L], shift=0.375)
        p.lid(end, TOP + 0.045, "concrete")
    # Lobby behind the columns.
    lobby, n = Y0 + 0.075, (8, 4, 1)[L]
    if L:
        p.wall((X0, lobby), (X1, lobby), -0.12, FOOT, "glass", 14 / 12)
    for k in range(n if L == 0 else 0):
        a, b = X0 + 0.145 * k, X0 + 0.145 * (k + 1)
        p.quad([(a, lobby, 0.0), (b, lobby, 0.0), (b, lobby, FOOT), (a, lobby, FOOT)], "entrance", 1 / 8, 1 / 8 if k != 5 else 4 / 8)
    p.quad([(X0, lobby + 0.002, FOOT), (X1, lobby + 0.002, FOOT), (X1, Y0, FOOT), (X0, Y0, FOOT)], "concrete", 1.0)
    if L == 2:
        return
    for k in range(9 if L == 0 else 5):
        x = X0 + 0.03 + k * (X1 - X0 - 0.06) / (8 if L == 0 else 4)
        p.lathe(x, Y0 + 0.018, [(0.011, 0.0), (0.011, FOOT)], 6 - 2 * L, "concrete", 0.1)
    # Front.
    p.ribs(*front, FOOT - 0.006, TOP + 0.002, 20, 0.017, 0.007 if L == 0 else 0.010)
    p.ribs(*back, FOOT, TOP + 0.002, 14, 0.036, 0.016, "concrete")
    for k in range(FLOORS + 1):
        z = FOOT + STEP * k
        if L == 0:
            plate(p, *front, z - 0.004, z + 0.004, 0.011, "metal")
        plate(p, *back, z - 0.008, z + 0.008, 0.031, "concrete")
    wide = (X1 - X0) / 20
    for k in range(FLOORS):  # canvas blinds, let down where somebody sits in the sun
        for i in range(20):
            if (i * 7 + k * 11 + i * k) % 9 < 3:
                a, b, z = X0 + wide * i + 0.005, X0 + wide * (i + 1) - 0.005, FOOT + STEP * (k + 1) - 0.005
                low = z - (0.034, 0.046, 0.026)[(i + k) % 3]
                p.quad([(a, Y0 - 0.023, low), (b, Y0 - 0.023, low), (b, Y0 - 0.011, z), (a, Y0 - 0.011, z)], "shop", 9 / 1024, (CREAM, CREAM, RED)[(i * k + i) % 3], (0.2, 0.38))


def entrance(p):
    """Wavy concrete canopy on slanting posts, steps and flagpoles."""
    L = p.level
    half, y0, y1, thick, n = 0.17, -0.17, Y0 + 0.012, 0.012, (12, 6, 2)[L]
    if L == 2:
        return p.box(DOOR - half, y0, DOOR + half, y1, 0.125, 0.140, "concrete", "concrete", bottom=True)
    height = lambda u: 0.134 + 0.013 * math.cos(2 * math.pi * u)
    for k in range(n):
        u, v = -1 + 2 * k / n, -1 + 2 * (k + 1) / n
        a, b, c, d = DOOR + half * u, DOOR + half * v, height(u), height(v)
        p.quad([(a, y0, c), (b, y0, d), (b, y1, d), (a, y1, c)], "concrete", 0.06, k * 0.0625)
        p.quad([(a, y0, c - thick), (b, y0, d - thick), (b, y0, d), (a, y0, c)], "concrete", 0.05, 0.02, (0.0, 0.2))
        if L < 2:
            p.quad([(b, y0, d - thick), (a, y0, c - thick), (a, y1, c - thick), (b, y1, d - thick)], "concrete", 0.05, 0.3)
    for x, z, turn in ((DOOR - half, height(-1), -1), (DOOR + half, height(1), 1)):
        side = [(x, y0, z - thick), (x, y1, z - thick), (x, y1, z), (x, y0, z)]
        p.quad(side if turn > 0 else [side[1], side[0], side[3], side[2]], "concrete", 0.2, 0, (0.0, 0.2))
    if L:
        return
    for x in (-0.105, 0.105):
        for lean in (-0.03, 0.03):
            p.beam((DOOR + x, y0 + 0.045, 0.008), (DOOR + x + lean, y0 + 0.045, height((x + lean) / half) - 0.006), 0.009, "metal", 0.05)
    p.crate(DOOR - 0.10, Y0 + 0.012, DOOR + 0.10, Y0 + 0.074, 0.0, 0.020, "concrete", 8, 1, 1)
    for k in range(4):
        x = -0.20 + k * 0.075
        p.lathe(x, -0.275, [(0.0055, 0.008), (0.0035, 0.33)], 3, "metal", 0.03)
        p.lathe(x, -0.275, [(0, 0.325), (0.008, 0.333), (0, 0.342)], 4, "neon", 0.05, 2 / 8 + 0.02, (0.35, 0.65))
        p.crate(x - 0.012, -0.287, x + 0.012, -0.263, 0.0, 0.020, "concrete", 32, 3, 3)


def plant_floor(p):
    """Machines behind louvres, lift houses, sign frame, cooling, terrace and mast on the roof of the slab."""
    L = p.level
    x0, y0, x1, y1 = -0.50, Y0 + 0.060, 0.16, Y1 - 0.045
    z, o = TOP + (0.008 if L == 0 else 0.0 if L == 2 else 0.030), rect(x0, y0, x1, y1)
    roof = TOP + 0.078
    for i in range(4):
        a, b, n = o[i], o[(i + 1) % 4], 2 if i % 2 == 0 and L < 2 else 1
        for k in range(n):
            c, d = along(a, b, k / n), along(a, b, (k + 1) / n)
            p.quad([(*c, z), (*d, z), (*d, roof), (*c, roof)], "plant", (4 if i % 2 == 0 else 2) / 16, 4 / 16)
    if L == 2:
        p.lid(o, roof, "roof")
        p.lathe(0.30, Y1 - 0.055, [(0.010, TOP), (0.004, 1.128)], 3, "mast", 0.1)
        return p.crate(-0.36, y0 + 0.03, -0.14, y1 - 0.02, roof, roof + 0.045, "concrete", 8, 1, lid="roof")
    p.band(o, roof - 0.010, roof + 0.008, 0.020, "concrete", True, 1)
    p.lid(o, roof + (0.004 if L == 0 else 0.008), "roof")
    for a, b in ((-0.42, -0.28), (-0.06, 0.06)):  # lift houses
        p.crate(a, y0 + 0.050, b, y1 - 0.012, roof, roof + 0.050, "concrete", 8, 1, lid="lead")
    p.lathe(0.30, Y1 - 0.055, [(0.009, TOP), (0.007, TOP + 0.11), (0.0035, 1.128)], 4 - L, "mast", 0.1)
    for k in range(2):
        x = 0.205 + k * 0.095
        p.crate(x, Y0 + 0.035, x + 0.075, Y0 + 0.105, z, TOP + 0.060, "plant", 16, 4 + k, k)
    if L:
        return
    for h, d in ((0.105, 0.040), (0.135, 0.030), (0.165, 0.020)):
        p.beam((0.30 - d, Y1 - 0.055, TOP + h), (0.30 + d, Y1 - 0.055, TOP + h), 0.006, "metal", 0.05)
    p.warning_lamp(0.30, Y1 - 0.055, 1.122, 0.008)
    p.lathe(0.395, Y1 - 0.060, [(0.032, z), (0.032, TOP + 0.055), (0, TOP + 0.068)], 8, "metal", 0.4)
    p.crate(0.19, Y1 - 0.085, 0.26, Y1 - 0.030, z, TOP + 0.040, "plant", 16, 13, 12)
    for x in (-0.20, -0.125):
        p.crate(x, y0 + 0.055, x + 0.050, y0 + 0.105, roof, roof + 0.026, "plant", 16, 5, 1)
    p.crate(-0.26, y1 - 0.030, -0.08, y1 - 0.010, roof, roof + 0.022, "plant", 8, 4, 4)
    p.crate(0.075, y0 + 0.055, 0.145, y1 - 0.025, roof, roof + 0.018, "metal", 16, 2, lid="canopy")
    # Frame for a sign, with nothing on it.
    a, b, y, low, high = -0.46, 0.02, y0 + 0.008, roof + 0.022, roof + 0.092
    for h in (low, (low + high) / 2, high):
        p.beam((a, y, h), (b, y, h), 0.007, "metal", 0.4)
    for k in range(5):
        x = a + (b - a) * k / 4
        p.beam((x, y + 0.001, roof), (x, y + 0.001, high), 0.006, "metal", 0.08)
        if k % 2 == 0:
            p.beam((x, y + 0.040, roof), (x, y + 0.002, high - 0.015), 0.006, "metal", 0.08)
    # Cradle of the window cleaners.
    a, y = 0.265, Y0 - 0.040
    for x in (a, a + 0.080):
        p.crate(x - 0.004, y - 0.006, x + 0.004, Y0 + 0.022, TOP + 0.036, TOP + 0.045, "mast", 32, 2, 2, (0.05, 0.4))
        p.beam((x, y, TOP - 0.21), (x, y, TOP + 0.038), 0.005, "roof", 0.02)
    p.box(a - 0.012, y - 0.014, a + 0.092, y + 0.014, TOP - 0.232, TOP - 0.200, "metal", "roof", bottom=True)
    # Directors' terrace.
    x, deck = X0 + 0.015, TOP + 0.013
    p.quad([(x, Y0 + 0.012, deck), (x0 - 0.03, Y0 + 0.012, deck), (x0 - 0.03, Y1 - 0.012, deck), (x, Y1 - 0.012, deck)], "paving", 0.15, 0.1)
    p.hedge(x + 0.004, Y0 + 0.018, x0 - 0.045, Y0 + 0.036, deck, TOP + 0.042)
    p.hedge(x + 0.004, Y1 - 0.036, x0 - 0.045, Y1 - 0.018, deck, TOP + 0.042)
    for k in range(5):  # pergola
        y = Y0 + 0.065 + k * 0.026
        p.crate(x + 0.02, y, x0 - 0.055, y + 0.007, TOP + 0.064, TOP + 0.072, "scaffold", 16, 1, 1, (0.86, 1.0))
    for u, v in ((x + 0.03, Y0 + 0.068), (x0 - 0.065, Y0 + 0.068), (x + 0.03, Y0 + 0.173), (x0 - 0.065, Y0 + 0.173)):
        pole(p, u, v, deck, TOP + 0.066, 0.004, "bronze")


def podium(p):
    """Low block behind the slab: roof lights, planting, cooling towers, loading bay."""
    L = p.level
    o, low = rect(-0.84, BACK, 0.84, 0.80), 0.125
    p.storeys(o, -0.12 * (L > 0), low, "glass", 1, 2)
    if L == 0:
        p.walls(o, -0.12, 0.0, "plain")
    p.top(o, low, 0.024 if L == 0 else 0.018, 0.026)
    z = low + 0.004 if L == 0 else low + 0.026 if L == 1 else low
    # Two big cooling towers.
    for x in (0.575, 0.735):
        if L == 2:
            p.crate(x - 0.065, 0.60, x + 0.065, 0.74, z, 0.255, side=5, top=1)
            continue
        p.crate(x - 0.065, 0.60, x + 0.065, 0.74, z, 0.235, side=5, top=8, lid="metal")
        p.lathe(x, 0.67, [(0.052, 0.235), (0.044, 0.262)], 10 - 4 * L, "metal", 0.4)
        p.disc(x, 0.67, 0.258 if L == 0 else 0.262, 0.045, 2, 10 - 4 * L)
    if L == 2:
        return
    for k in range(5 if L == 0 else 0):  # glazed pyramids over the typing pool
        x = -0.66 + k * 0.155
        p.box(x, 0.56, x + 0.10, 0.66, z, z + 0.016, "metal")
        p.pyramid(rect(x, 0.56, x + 0.10, 0.66), z + 0.016, z + 0.058, "canopy", 0.12)
    if L:
        return p.box(-0.66, 0.56, 0.06, 0.66, z, z + 0.030, "metal", "canopy")
    p.quad([(-0.80, 0.42, z + 0.004), (0.44, 0.42, z + 0.004), (0.44, 0.50, z + 0.004), (-0.80, 0.50, z + 0.004)], "paving", 0.8)
    for a, b in ((-0.78, -0.50), (-0.42, -0.14), (-0.06, 0.22)):
        p.hedge(a, 0.505, b, 0.527, z, z + 0.034)
    p.hedge(-0.70, 0.735, 0.10, 0.760, z, z + 0.030)
    p.ribs((0.26, 0.80), (-0.84, 0.80), 0.0, low, 13, 0.014, 0.010, "concrete", ends=True)
    p.ribs((-0.84, 0.80), (-0.84, 0.31), 0.0, low, 6, 0.014, 0.010, "concrete")
    for x in (-0.46, -0.10, 0.27):
        p.crate(x - 0.028, 0.488, x + 0.028, 0.544, z, z + 0.024, "concrete", 16, 1, 1)
        p.tree(x, 0.516, 0.036, z + 0.024)
    for x in (-0.64, -0.28, 0.08):
        p.crate(x - 0.035, 0.468, x + 0.035, 0.482, z, z + 0.018, "scaffold", 16, 1, 1, (0.86, 1.0))
    p.crate(0.20, 0.57, 0.36, 0.72, z, 0.205, "concrete", 8, 1, lid="roof")
    p.crate(0.225, 0.60, 0.28, 0.66, 0.205, 0.235, side=6, top=2)
    p.crate(0.36, 0.63, 0.511, 0.66, z + 0.02, z + 0.050, side=9, top=10)
    # Goods entrance at the back.
    for k in range(3):
        a = 0.62 - k * 0.12
        p.picture((a, 0.80), (a - 0.11, 0.80), 0.006, 0.108, "entrance", 8, 6 if k < 2 else 7)
    p.crate(0.36, 0.804, 0.64, 0.845, 0.0, 0.030, "concrete", 8, 1, 1)
    p.crate(0.36, 0.80, 0.64, 0.85, 0.112, 0.122, "metal", 8, 1, 1)
    p.ride(0.50, 0.866, 0.044, [(-0.070, 0.030, -0.070, 0.030, 0.001, 0.016, 0.082, ("metal", 0.15, 0.1, (0.0, 1.0)), ("metal", 0.1, 0.1, (0.0, 1.0))),
                                (0.032, 0.066, 0.032, 0.054, 0.003, 0.016, 0.060, ("traffic", 0.05, 3 / 8 + 0.03, (0.5, 1.0)), ("traffic", 0.015, 3 / 8 + 0.03, (0.12, 0.42)))])
    p.car(-0.30, 0.862, 1)
    p.car(-0.12, 0.862, 3, False, -1)


def wing(p):
    """Canteen of two storeys with a roof terrace, right."""
    L = p.level
    x0, y0, x1, z = 0.52, -0.12, 0.84, 0.215
    o = rect(x0, y0, x1, BACK)
    if L < 2:
        p.base(o, 0.105, "glass", 1, (2,))
        p.storeys(o, 0.105, z, "ribbon", 1, 2)
        p.band(o, 0.099, 0.113, 0.022, "concrete", True, 1, (2,))
        p.top(o, z, 0.014, 0.026, roof="paving")
    else:
        p.storeys(o, -0.12, z, "ribbon", 2)
        p.lid(o, z, "paving")
    if L == 2:
        return
    deck = z + (0.004 if L == 0 else 0.026)
    p.crate(x1 - 0.14, 0.20, x1 - 0.02, 0.29, deck, z + 0.085, "concrete", 8, 1, lid="roof")
    p.hedge(x0 + 0.014, y0 + 0.014, x1 - 0.014, y0 + 0.034, deck, z + 0.044)
    p.hedge(x0 + 0.014, y0 + 0.050, x0 + 0.034, 0.28, deck, z + 0.044)
    for k, (x, y) in enumerate(((0.61, -0.035), (0.70, -0.045), (0.785, -0.025), (0.62, 0.065), (0.72, 0.050), (0.61, 0.165))):
        p.lathe(x, y, [(0.036, z + 0.044), (0, z + 0.062)], 6 - 2 * L, "shop", 9 / 1024, (RED, CREAM, GREEN)[k % 3], (0.2, 0.38))
        if L == 0:
            pole(p, x, y, deck, z + 0.052, 0.003)
            p.lathe(x, y, [(0.014, z + 0.022), (0, z + 0.024)], 4, "concrete", 0.05)
    if L:
        return
    p.picture((x1 - 0.14, 0.27), (x1 - 0.14, 0.21), deck, z + 0.070, "entrance", 8, 7)
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, BACK))):
        p.ribs(a, b, 0.113, z, 8, 0.012, 0.007)
    p.crate(0.775, 0.08, 0.80, 0.18, deck, z + 0.020, "concrete", 16, 1, lid="flowers")
    p.picture((x0 + 0.10, y0), (x0 + 0.21, y0), 0.008, 0.098, "entrance", 8, 1)


def pavilion(p):
    """Conference hall under a folded roof, with a glazed passage to the house."""
    L = p.level
    x0, y0, x1, y1 = -0.84, -0.69, -0.30, -0.25
    n, over, side, low, high = (6, 6, 3)[L], 0.045 if L < 2 else 0.02, 0.020, 0.150, 0.208
    o = rect(x0, y0, x1, y1)
    for i, strip in enumerate(("glass", "plain", "glass", "plain")):
        p.wall(o[i], o[(i + 1) % 4], 0.0 if L == 0 else -0.12, low, strip, 0.5)
    a, b, c, d = x0 - side, x1 + side, y0 - over, y1 + over
    xs = [a + (b - a) * k / (2 * n) for k in range(2 * n + 1)]
    zs = [low + (0.012 if L < 2 else 0) + (high - low) * (k % 2) for k in range(2 * n + 1)]
    for k in range(2 * n):
        (u, e), (v, f) = (xs[k], zs[k]), (xs[k + 1], zs[k + 1])
        uv = p.sheet.uv
        rows = (1.0, 0.0) if f > e else (0.0, 1.0)
        p.face([(u, c, e), (v, c, f), (v, d, f), (u, d, e)], [uv("copper", s, t) for s, t in ((0.80, rows[0]), (0.80, rows[1]), (1.22, rows[1]), (1.22, rows[0]))])
        if L == 2:
            continue
        t = 0.014
        p.quad([(u, c, e - t), (v, c, f - t), (v, c, f), (u, c, e)], "concrete", 0.05, k * 0.05, (0.0, 0.25))
        p.quad([(v, d, f - t), (u, d, e - t), (u, d, e), (v, d, f)], "concrete", 0.05, k * 0.05, (0.0, 0.25))
        if L == 0:
            for g, h in ((c, y0), (y1, d)):
                p.quad([(u, g, e - t), (u, h, e - t), (v, h, f - t), (v, g, f - t)], "concrete", 0.05, 0.3)
    for k in range(n):  # glass in the gables of the folds
        u, m, v, e, f = xs[2 * k], xs[2 * k + 1], xs[2 * k + 2], zs[0] - 0.013 * (L < 2), zs[1] - 0.013
        for y, tri in ((y0, [(u, e), (v, e), (m, f)]), (y1, [(v, e), (u, e), (m, f)])):
            p.face([(x, y, z) for x, z in tri], [p.sheet.uv("glass", s, t) for s, t in ((0.01, 0.75), (0.075, 0.75), (0.04, 0.15))])
    for x, turn in ((a, -1), (b, 1)):  # eaves of the outer folds
        edge = [(x, c, zs[0] - 0.014), (x, d, zs[0] - 0.014), (x, d, zs[0]), (x, c, zs[0])]
        if L < 2:
            p.quad(edge if turn > 0 else [edge[1], edge[0], edge[3], edge[2]], "concrete", 0.4, 0, (0.0, 0.25))
    # Passage.
    q = rect(x0, y1, x0 + 0.075, BACK)
    for i in (1, 3):
        p.wall(q[i], q[(i + 1) % 4], 0.0 if L == 0 else -0.12, 0.100, "glass", 7 / 12)
    p.lid(q, 0.100 if L else 0.112, "lead")
    if L:
        return
    p.band(q, 0.098, 0.112, 0.012, "concrete", True, skip=(0, 2))
    p.walls(grow(o, 0.030), -0.12, 0.022, "concrete")
    p.ring(grow(o, 0.030), o, 0.022, "paving")
    for k in range(1, n):  # props below the valleys
        for y, out in ((y0, -1), (y1, 1)):
            p.beam((xs[2 * k], y + out * 0.004, 0.018), (xs[2 * k], y + out * 0.034, low + 0.002), 0.011, "concrete", 0.05)
    for k in (2, 3):
        x = xs[2 * k]
        p.picture((x + 0.010, y0), (x + 0.086, y0), 0.022, 0.100, "entrance", 8, 2)


def garden(p):
    """Long pool with a red steel sculpture, trees, flower beds, benches."""
    L = p.level
    o, z = rect(-0.66, -0.155, -0.14, -0.005), 0.036
    if L == 2:
        p.quad([(*q, 0.026) for q in o], "water", 0.5)
    else:
        outer = grow(o, 0.018)
        p.walls(outer, 0.0, z, "concrete")
        p.ring(outer, o, z, "concrete")
        p.quad([(*q, z - 0.010 if L == 0 else z) for q in o], "water", 0.5)
    for x, y, r in ((-0.17, -0.74, 0.060), (0.04, -0.52, 0.056), (-0.17, -0.42, 0.054), (-0.60, -0.80, 0.048), (-0.36, -0.80, 0.048), (0.36, -0.18, 0.048)) if L == 2 else ():
        p.lathe(x, y, [(r * 0.8, 0.02), (r, 0.075), (0, 0.13)], 4, "leaves", 0.1, rows=(0, 1), turn=x * 9)
    if L < 2:  # plates of painted steel that lean on each other
        x, y, tip = -0.27, -0.08, 0.215
        for (a, b), (c, d), (e, f) in (((-0.095, -0.020), (-0.020, -0.050), (0.012, 0.0)), ((0.015, -0.052), (0.095, -0.005), (0.0, 0.010)), ((0.050, 0.045), (-0.045, 0.052), (-0.006, -0.006))):
            foot, side, top = (np.array(v) for v in ((x + a, y + b, 0.022), (x + c, y + d, 0.022), (x + e, y + f, tip)))
            normal = np.cross(side - foot, top - foot)
            normal *= 0.005 / np.linalg.norm(normal)
            belly = (foot + side) / 2 * 0.76 + top * 0.24  # the foot is cut out in a curve
            for turn in (1, -1):
                r, s, t, m = (v + normal * turn for v in (foot, side, top, belly))
                for tri in ([r, m, t], [m, s, t]):
                    p.face(tri if turn > 0 else tri[::-1], [p.sheet.uv("mast", u, v) for u, v in ((0.0, 0.4), (0.04, 0.4), (0.02, 0.1))])
            for r, s, out in ((foot, top, -1), (side, top, 1)):
                e = [r + normal, r - normal, s - normal, s + normal]
                p.quad(e if out > 0 else e[::-1], "mast", 0.05, 0, (0.1, 0.4))
    for k, (tx, ty, size) in enumerate(((-0.17, -0.78, 0.070), (-0.02, -0.71, 0.058), (-0.19, -0.55, 0.062), (0.06, -0.52, 0.062), (-0.16, -0.38, 0.055), (-0.075, -0.815, 0.050),
                                        (-0.69, -0.80, 0.055), (-0.51, -0.80, 0.058), (-0.33, -0.80, 0.055), (0.30, -0.18, 0.050), (0.43, -0.18, 0.050),
                                        (-0.60, 0.85, 0.045), (0.02, 0.85, 0.045), (0.76, 0.85, 0.045))):
        if L == 0 or k not in (5, 7, 11, 12, 13):
            p.tree(tx, ty, size)
    if L:
        return
    for x in (-0.60, -0.52, -0.44):
        p.lathe(x, -0.08, [(0.013, 0.024), (0.005, 0.062), (0, 0.084)], 4, "fountain", 0.1, rows=(0, 1))
    for a, b, c, d in ((0.080, -0.248, 0.120, 0.0), (-0.24, -0.655, 0.120, -0.625)):  # paths
        p.quad([(a, b, 0.017), (c, b, 0.018), (c, d - 0.03 * (d == 0), 0.018), (a, d - 0.03 * (d == 0), 0.018)], "concrete", 0.3)
    p.disc(-0.055, -0.44, 0.022, 0.058, 6, 12)
    p.lathe(-0.055, -0.44, [(0.060, 0.0), (0.058, 0.022)], 12, "concrete", 0.4)
    p.crate(0.265, -0.215, 0.47, -0.145, 0.0, 0.024, "concrete", 6, 1, lid="grass")
    for x, y in ((-0.56, -0.195), (-0.38, -0.195)):
        p.bench(x, y)
    for x, y in ((-0.10, -0.20), (0.10, -0.60), (0.10, -0.30), (-0.27, -0.72), (0.49, -0.20)):
        p.lamp(x, y, 0.135)


def car_park(p):
    """Three rows of cars behind hedges, gate with a barrier and a porter's lodge."""
    L = p.level
    if L == 2:
        for a, b, k in ((0.30, 0.50, 0), (0.60, 0.80, 3)):
            p.crate(a, -0.72, b, -0.63, 0.012, 0.042, "traffic", 8, k, k, (0.12, 0.42))
        return
    p.hedge(0.27, -0.888, 0.85, -0.862, 0.0, 0.046)
    p.hedge(0.862, -0.888, 0.886, -0.16, 0.0, 0.046)
    if L:
        for a, b, y, k in ((0.31, 0.44, -0.80, 0), (0.51, 0.74, -0.80, 3), (0.26, 0.49, -0.50, 1), (0.56, 0.79, -0.50, 2)):
            p.crate(a, y - 0.038, b, y + 0.038, 0.012, 0.042, "traffic", 8, k, k, (0.12, 0.42))
        return
    cars = {-0.803: "0.12.3301.2", -0.552: "13.0221.03.1", -0.444: ".201.13.0132"}
    for y, row in cars.items():
        for k, colour in enumerate(row):
            if colour != ".":
                p.car(0.275 + 0.05 * k, y, int(colour), True, 1 if (k + int(colour)) % 3 else -1)
    p.car(0.46, -0.355, 2, False, -1)
    p.car(0.218, -0.44, 0, True)
    for k in range(5):  # crossing
        y = -0.375 + k * 0.024
        p.quad([(0.555, y, 0.018), (0.625, y, 0.018), (0.625, y + 0.013, 0.018), (0.555, y + 0.013, 0.018)], "concrete", 0.03, 0.3, (0.0, 0.3))
    for x in (0.113, 0.262):  # gate
        p.crate(x - 0.011, -0.889, x + 0.011, -0.867, 0.0, 0.080, "plain", 24, 1, lid="concrete")
    p.crate(0.128, -0.832, 0.140, -0.818, 0.0, 0.046, "metal", 32)
    p.crate(0.128, -0.829, 0.245, -0.821, 0.040, 0.049, "mast", 16, 2, 2)
    p.crate(0.065, -0.862, 0.113, -0.805, 0.0, 0.074, "glass", 12, 2)
    p.crate(0.057, -0.872, 0.121, -0.795, 0.074, 0.084, "concrete", 16, 1, 1)
    for x in (0.40, 0.70):  # tall lamps between the rows
        pole(p, x, -0.498, 0.0, 0.190, 0.005)
        p.beam((x, -0.545, 0.188), (x, -0.451, 0.188), 0.006, "metal", 0.05)
        for y in (-0.545, -0.451):
            p.crate(x - 0.006, y - 0.014, x + 0.006, y + 0.014, 0.180, 0.189, "neon", 32, 29, 29, (0.35, 0.65))


def build(sheet, level):
    p = Heights(sheet, level)
    for part in (ground, slab, entrance, plant_floor, podium, wing, pavilion, garden, car_park):
        part(p)
    obj = p.finish("bank%d" % level)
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
