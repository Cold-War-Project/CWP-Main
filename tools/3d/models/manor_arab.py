"""The model manor_arab, built by tools/3d/villages.py, which also paints its texture."""
from villages import *
from models.manor_africa import balusters, rover, shade

MAIN, WING = (-0.300, 0.080, 0.220, 0.330), (0.220, 0.120, 0.420, 0.330)
HIGH, LOW = 0.078, 0.060  # a storey of the old house and of the concrete wing
DEPTH = 0.070  # of the loggia
SAND = 2  # picture of the strip arches that matches the wall sandvilla
YARD = [(-0.560, -0.480), (0.720, -0.480), (0.740, 0.600), (-0.560, 0.620)]  # the four corners of the estate wall
WATER = ("coats", 0.030, 2.25 / 16, (0.62, 0.95))
GATE = 0.060, 0.200  # its pillars stand at these x


def arched(p, box, side, z0, z1, n, k):
    """arcade() that is still there far away, where one arch stands for two."""
    at, a, _ = facing(box, side)
    n = max(1, n // 2) if p.level == 2 else n
    for i in range(n):
        u, v = a * i / n, a * (i + 1) / n
        skinned(p, [at(u, -0.003, z0), at(v, -0.003, z0), at(v, -0.003, z1), at(u, -0.003, z1)], cell("arches", k, 8))


def along_wall(p, points, wall, high):
    """Estate wall in lengths short enough to follow the ground."""
    line = [points[0]]
    for a, b in zip(points, points[1:]):
        n = max(1, round(math.dist(a, b) / (0.5, 0.7, 0.7)[p.level]))
        line += [along(a, b, (k + 1) / n) for k in range(n)]
    court(p, line, wall, high)


def date(p, x, y, high=0.20, r=0.085):
    """palm_tree that is still there far away: palms are what one knows this estate by."""
    if p.level < 2:
        return palm_tree(p, x, y, high, r)
    rod(p, (x, y, -0.03), (x, y, high), 0.012, "bark")
    lathe(p, x, y, [(r * 0.75, high - 0.022), (0, high + 0.014)], 4, "palm", 0.1, turn=x * 9)


# ---------------------------------------------------------------- the house

def residence(p):
    """Two storeys with round-headed windows, an arcade before the lower one that carries a terrace, a smaller arcade above."""
    L = p.level
    x0, y0, x1, y1 = MAIN
    top = block(p, MAIN, "sandvilla", 2, high=HIGH, parapet=0.018)
    porch = x0 + 0.030, y0 - DEPTH, x1 - 0.030, y0
    foot = DEEP if L == 0 else -0.03
    if L < 2:
        crate(p, *porch, foot, 0.004, "concrete", skip="b")
    for side, n in (("f", 6), ("r", 1), ("l", 1)):
        arched(p, porch, side, 0.0, HIGH, n, SAND)
    skinned(p, [(porch[0], porch[1], HIGH), (porch[2], porch[1], HIGH), (porch[2], y0, HIGH), (porch[0], y0, HIGH)], cover_skin(p, "screed", 0.46, 0.07))
    if L < 2:
        a, b, c, d = (porch[0], y0), (porch[0], porch[1]), (porch[2], porch[1]), (porch[2], y0)
        for u, v in ((a, b), (b, c), (c, d)):
            balusters(p, u, v, HIGH)
    # Upper arcade in the middle, standing out a little under a cornice.
    bay = -0.150, y0 - 0.022, 0.070, y0
    arched(p, bay, "f", HIGH, 2 * HIGH - 0.006, 4, SAND)
    for side in "rl" if L < 2 else "":
        at, a, _ = facing(bay, side)
        skinned(p, [at(0, 0, HIGH), at(a, 0, HIGH), at(a, 0, 2 * HIGH), at(0, 0, 2 * HIGH)], plain(p, "sandvilla", a, HIGH))
    crate(p, bay[0] - 0.006, bay[1] - 0.008, bay[2] + 0.006, y0, 2 * HIGH - 0.006, 2 * HIGH + 0.020, plain(p, "sandvilla", 0.2, 0.03), "concrete", skip="b",
          under="concrete" if L == 0 else None)
    # Way up to the roof, and what stands there.
    hut_ = (-0.280, 0.230, -0.180, 0.320)
    block(p, hut_, "sandvilla", z=top, high=0.056, blank="frbl", parapet=0.008)
    picture(p, hut_, "r", 0.4, top, 0.028, 0.044, cell("entries", 3, 16))
    window(p, hut_, "f", 0.5, top + 0.020, 9, 0.026, 0.022)
    if L < 2:
        shelter = 0.030, 0.200, 0.190, 0.310
        a, b, c, d = shelter
        slab(p, [(a, b, top + 0.046), (c, b, top + 0.046), (c, d, top + 0.050), (a, d, top + 0.050)], ("mats", 0.16, 0.1))
        for x, y in ((a + 0.005, b + 0.005), (c - 0.005, b + 0.005), (c - 0.005, d - 0.005), (a + 0.005, d - 0.005))[:4 - 2 * L]:
            rod(p, (x, y, top), (x, y, top + 0.048), 0.007, "wood")
    tank(p, -0.110, 0.290, top, "steel", 0.021, 0.034, legs=0.018)
    door(p, MAIN, "b", 0.5, 6, 0.048, 0.056)
    if L == 0:
        crate(p, 0.060, 0.225, 0.100, 0.290, top, top + 0.007, cell("cloth", 14, 16), cell("cloth", 14, 16))
        crate(p, 0.120, 0.225, 0.160, 0.290, top, top + 0.007, cell("cloth", 9, 16), cell("cloth", 9, 16))
        laundry(p, (-0.170, 0.130), (-0.030, 0.130), top, 0.038, 1)
        aerial(p, -0.230, 0.275, top + 0.058, 0.055)
        for k in range(3):  # steps to the loggia
            crate(p, -0.090, porch[1] - 0.010 * (3 - k), 0.010, porch[1] - 0.010 * (2 - k), -0.03, 0.001 + 0.0015 * k, "concrete", "concrete", skip="b")
        crate(p, 0.110, y0 - 0.046, 0.134, y0 - 0.024, HIGH, HIGH + 0.013, "wood", "wood")  # table and chairs on the terrace
        for x in (0.094, 0.150):
            crate(p, x - 0.006, y0 - 0.042, x + 0.006, y0 - 0.028, HIGH, HIGH + 0.009, coat(10), coat(10))
        for x in (-0.235, -0.160, 0.080, 0.150):
            shrub(p, x, porch[1] - 0.018, 0.013)


def annexe(p):
    """Concrete wing of the 1960s with sliding windows, and the columns of a storey that never came."""
    L = p.level
    x0, y0, x1, y1 = WING
    top = block(p, WING, "cement", 2, high=LOW, blank="l")
    for z in (LOW, 2 * LOW)[:2 - L]:  # sun ledges
        crate(p, x0, y0 - 0.020, x1 + 0.012, y0, z - 0.005, z, "concrete", "concrete", skip="bl", under="concrete" if L == 0 else None)
    balcony(p, WING, "r", 0.12, 0.88, LOW, 0.034)
    picture(p, WING, "r", 0.5, LOW, 0.048, 0.050, cell("entries", 8, 16))
    door(p, WING, "f", joint(p, WING, "f", "cement", 1), 12)
    stub(p, [(x1 - 0.012, y0 + 0.012), (x1 - 0.012, y1 - 0.012), (x0 + 0.095, y1 - 0.012), (x0 + 0.095, y0 + 0.012)][:4 - 3 * L], top + 0.012)
    solar(p, 0.275, 0.185, top, 0, 0.060)
    tank(p, 0.350, 0.270, top, "black", 0.019, 0.034, legs=0.012)
    dish(p, 0.355, 0.170, top, 25, 0.021)


# ---------------------------------------------------------------- the farm

def ground(p):
    """Drive and yard; what is left inside the wall is garden."""
    patch(p, [(0.105, -1.110), (0.165, -1.110), (0.185, -0.440), (0.075, -0.440)], "earth", 0.001, far=True)
    patch(p, [(-0.240, -0.180), (-0.140, -0.330), (0.060, -0.445), (0.400, -0.420), (0.560, -0.330), (0.560, 0.080), (0.420, 0.100), (-0.240, 0.010)], "earth", 0.002, far=True)
    patch(p, [(0.440, 0.060), (0.570, 0.060), (0.580, 0.480), (0.450, 0.420)], "earth", 0.003, edge=False)
    if p.level == 0:
        patch(p, [(-0.380, 0.400), (0.560, 0.370), (0.560, 0.500), (-0.380, 0.500)], "earth", 0.004, edge=False)


def enclosure(p):
    """Wall round house and yard, with a gatehouse on the drive."""
    a, b, c, d = YARD
    y = a[1]
    along_wall(p, [(GATE[0], y), a, d, c, b, (GATE[1], y)][::-1], "sandrender", 0.044)
    bare = plain(p, "sandrender", 0.04, 0.09)
    for x in GATE:
        crate(p, x - 0.018, y - 0.022, x + 0.018, y + 0.022, -0.03, 0.082, bare)
    crate(p, GATE[0] - 0.026, y - 0.028, GATE[1] + 0.026, y + 0.028, 0.080, 0.096, ("concrete", 0.2, 0.1, (0.1, 0.6)), "concrete", under="wood" if p.level < 2 else None)
    if p.level < 2:  # both leaves stand open
        for x in (GATE[0] + 0.020, GATE[1] - 0.020):
            for u, v in (((x, y + 0.075), (x, y + 0.020)), ((x + 0.0008, y + 0.020), (x + 0.0008, y + 0.075))):
                upright(p, u, v, 0.0, 0.056, ("wide", 0.4 / 8, 6.06 / 8))


def stores(p):
    """Flat-roofed stores along the right wall, workers' rooms along the back one."""
    L = p.level
    for box, wall, cover, high, doors in (((0.600, -0.440, 0.720, -0.200), "sandrender", "screed", 0.086, (5, 6)),
                                          ((0.610, -0.200, 0.722, 0.120), "mud", "earth", 0.062, (1, 7, 1)),
                                          ((0.590, 0.120, 0.726, 0.300), "laterite", "earth", 0.074, (6,))):
        block(p, box, wall, cover=cover, high=high, blank="lrb" if wall != "laterite" else "lb", parapet=0.010)
        for i, k in enumerate(doors):
            picture(p, box, "l", (i + 0.5) / len(doors), 0.0, 0.074, min(0.058, high - 0.010), cell("wide", k, 8))
    shed_ = (0.500, 0.310, 0.728, 0.460)
    open_shed(p, *shed_, 0.080, 0.064, 3, cover_skin(p, "rust", 0.24, 0.15), "concrete")
    rooms = [((-0.550, 0.505, -0.250, 0.610), "ochre", 0.058), ((-0.250, 0.515, 0.030, 0.612), "limewash", 0.062), ((0.030, 0.510, 0.250, 0.608), "infill", 0.058)]
    if L == 2:
        rooms = [((-0.550, 0.505, 0.250, 0.594), "ochre", 0.058)]
    for i, (box, wall, high) in enumerate(rooms):
        block(p, box, wall, cover="earth" if i < 2 else "screed", high=high, blank="brl", parapet=0.008)
        n = bays(p, box, "f", wall)
        for k in range(1, n, 2):
            door(p, box, "f", k / n, (4, 3, 10)[(i + k // 2) % 3], 0.030, 0.045)
    awning(p, rooms[0][0], "f", 0.45, 0.95, 0.052, 0.050, 15)
    awning(p, rooms[-1][0], "f", 0.10, 0.60, 0.052, 0.050, 11)
    lorry(p, 0.500, -0.290, 8, 6, load=("goods", 0.98 / 16, 1.01 / 16))
    tractor(p, 0.665, 0.370, 6, 0)
    tank(p, 0.200, 0.560, 0.066, "blue", 0.018, 0.030)
    straw(p, 0.330, 0.560, 0.046, 0.058)
    if L < 2:
        pile(p, 0.545, -0.130, 0.595, -0.060, 0.032, 1)
    if L == 0:
        herd(p, 0.400, 0.505, 0.690, 0.560, 4, 0, 5)
        outhouse(p, -0.420, 0.440, 0, "cement", "rust")
        well(p, -0.340, 0.330)
        trailer(p, 0.560, 0.200, 200, "hay")
        stub(p, [(0.045, 0.525), (0.235, 0.525)], 0.066)
        tank(p, 0.560, 0.020, 0.0, "drum", 0.012, 0.022)
        tank(p, 0.572, 0.050, 0.0, "drum", 0.012, 0.022)
        laundry(p, (-0.200, 0.450), (-0.040, 0.440), seed=3)
        woodpile(p, (0.420, 0.560, 0.480, 0.590), 0.026)
        pile(p, 0.690, -0.420, 0.712, -0.340, 0.106, 0, 0.086)


def water(p):
    """Pump house on a tube well, its pipe, the basin it fills and the channel to the trees."""
    L = p.level
    house_ = (-0.990, 0.200, -0.870, 0.300)
    top = block(p, house_, "redbrick", cover="screed", high=0.066, blank="frbl", parapet=0.006)
    door(p, house_, "f", 0.30, 15, 0.034, 0.048)
    picture(p, house_, "l", 0.5, 0.022, 0.040, 0.026, cell("panes", 14, 16))
    x0, y0, x1, y1 = basin = (-0.960, -0.060, -0.740, 0.120)
    rim, high = 0.012, 0.036
    crate(p, *basin, -0.03, high, plain(p, "cement", 0.22, 0.05), None)
    pool = [(x0 + rim, y0 + rim), (x1 - rim, y0 + rim), (x1 - rim, y1 - rim), (x0 + rim, y1 - rim)]
    edge = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i in range(4):
        j = (i + 1) % 4
        skinned(p, [(*edge[i], high), (*edge[j], high), (*pool[j], high), (*pool[i], high)], ("concrete", 0.2, 0.1, (0.1, 0.5)))
        if L == 0:
            upright(p, pool[j], pool[i], high - 0.010, high, ("concrete", 0.2, 0.3, (0.5, 0.9)))
    skinned(p, [(*q, high - 0.010 * (L == 0)) for q in pool], WATER)
    if L == 2:
        return
    x = -0.850
    pipe(p, [(-0.872, 0.250, 0.030), (x, 0.250, 0.030), (x, 0.160, 0.030), (x, 0.140, 0.056), (x, 0.090, 0.056)][:: 1 if L == 0 else 2], 0.0070, 5 if L == 0 else 3, "silo")
    # Channel out of the basin, between the rows of the orchard.
    for a, b in (((-0.755, -0.060), (-0.755, -0.860)),):
        n = 3 - L
        for k in range(n):
            u, v = along(a, b, k / n), along(a, b, (k + 1) / n)
            crate(p, u[0] - 0.012, v[1], u[0] + 0.012, u[1], -0.03, 0.010, "concrete", "concrete", skip="b")
            skinned(p, [(u[0] - 0.007, v[1], 0.0112), (u[0] + 0.007, v[1], 0.0112), (u[0] + 0.007, u[1], 0.0112), (u[0] - 0.007, u[1], 0.0112)], WATER)
    if L == 0:
        rod(p, (-0.890, 0.330, -0.03), (-0.890, 0.330, 0.130), 0.008, "bark")
        rod(p, (-0.904, 0.330, 0.122), (-0.876, 0.330, 0.122), 0.004, "wood")
        rod(p, (-0.890, 0.330, 0.122), (-0.930, 0.260, top), 0.0024, "steel")
        rod(p, (-0.890, 0.330, 0.122), (-0.550, 0.560, 0.070), 0.0024, "steel")
        tank(p, -1.020, 0.170, 0.0, "drum", 0.012, 0.022)
        shrub(p, -0.720, -0.040, 0.016)


def fruit(p, x, y, size, seed):
    """Low round fruit tree, 25 triangles, 10 and 4."""
    turn, n = x * 7 + y * 13, (5, 5, 4)[p.level]
    if p.level:
        return lathe(p, x, y, [(size * 1.3, -0.03), (0, size * 1.6)] if p.level == 2 else [(size * 0.66, -0.02), (size * 1.00, size * 0.9), (0, size * 1.8)], n, "leaves", 0.12, seed * 0.17 % 1, turn=turn)
    lathe(p, x, y, [(size * 0.14, -0.03), (size * 0.10, size * 0.6)], 3, "bark", 0.02)
    lathe(p, x, y, [(size * 0.45, size * 0.35), (size, size * 0.9), (size * 0.72, size * 1.5), (0, size * 1.85)], n, "leaves", 0.14, seed * 0.17 % 1, turn=turn)


def planting(p):
    L = p.level
    k = 0
    for i, x in enumerate((-0.960, -0.850, -0.660)):
        for j in range(5):
            k += 1
            if k not in (4, 12) and (L != 1 or k not in (7, 14)):  # some died
                fruit(p, x + 0.012 * math.sin(k * 5), -0.170 - 0.150 * j + 0.012 * math.cos(k * 3), 0.040 + 0.004 * (k * 7 % 3), k)
    for i, y in enumerate((-0.980, -0.800, -0.620)):  # avenue
        if L < 2 or i == 1:
            date(p, 0.030, y, 0.185 + 0.015 * (i % 2), 0.080)
        if L < 2 or i != 1:
            date(p, 0.240, y + 0.03, 0.200 - 0.015 * (i % 2), 0.080)
    for x, y, high in ((-0.420, -0.380, 0.230), (-0.290, -0.420, 0.190), (-0.460, 0.130, 0.240), (-0.420, 0.260, 0.200), (0.440, 0.540, 0.210), (-0.660, 0.380, 0.220))[:6 if L < 2 else 5]:
        date(p, x, y, high, 0.088)
    shade(p, -0.160, -0.390, 0.062)
    if L < 2:
        shade(p, 0.330, -0.140, 0.055)
    shade(p, -0.720, 0.560, 0.080)
    # Garden between wall and yard.
    beds(p, (-0.530, -0.250, -0.300, -0.030), (4, 6, 0, 5))
    if L == 0:
        for x, y in ((-0.300, 0.030), (-0.340, -0.440), (-0.240, -0.440), (0.300, -0.450), (0.420, -0.450), (-0.510, -0.420)):
            shrub(p, x, y, 0.017 + 0.05 * (abs(x) * 7 % 0.1))
        for k in range(5):  # onions and lettuce between the trees
            beds(p, (-0.945, -0.265 - 0.150 * k, -0.870, -0.225 - 0.150 * k), (7, 4)[k % 2:][:1])
        hedge(p, (-0.290, -0.210), (-0.190, -0.330), 0.022, 0.018)


def build(sheet, level):
    """Walled estate from North Africa to the Ganges, 1946 to about 2000: the old house, what was added in concrete, and the farm."""
    p = Part(sheet, level)
    ground(p)
    with grown(p, (0.0, 0.330), f=1.12):  # high rooms
        residence(p)
        annexe(p)
    for piece in (enclosure, stores, water, planting):
        piece(p)
    car(p, -0.060, -0.130, 80, 7)
    rover(p, 0.300, -0.030, 12)
    return p.done()
