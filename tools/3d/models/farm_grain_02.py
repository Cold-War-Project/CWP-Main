"""The model farm_grain_02, built by tools/3d/rural.py, which also paints its texture."""
from rural import *

CANAL = (-1.5, -0.25, 1.5, -0.125)
PADDIES = ((0.25, -1.0, 1.0, -0.5), (0.25, -1.5, 1.25, -1.0))


def bund(p, points, closed=True, wide=0.030, high=0.020):
    """Low mud bank along a line, mitred at its corners."""
    step, n = 0.25 if p.level == 0 else 0.5, len(points)
    ways = [(np.array(points[(i + 1) % n]) - points[i]) / math.dist(points[i], points[(i + 1) % n]) for i in range(n)]

    def foot(i, way):
        """Where the foot of the bank turns the corner i."""
        u, v = (ways[i - 1], ways[i]) if closed else (ways[0], ways[0])
        a, b = np.array((u[1], -u[0])), np.array((v[1], -v[0]))
        return np.array(points[i]) + way * wide * (a + b) / (1 + a @ b)

    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        m = max(1, round(math.dist(points[i], points[j]) / step))
        for k in range(m):
            c, d = (along(points[i], points[j], q / m) for q in (k, k + 1))
            for way in (1, -1):
                e, f = (along(foot(i, way), foot(j, way), q / m) for q in (k, k + 1))
                o = [(*e, -0.02), (*f, -0.02), (*d, high), (*c, high)]
                p.quad(o if way > 0 else [o[1], o[0], o[3], o[2]], "earth", 0.05, c[0] + c[1], (0.05, 0.3))


def fields(p):
    """Small plots, two of them under water."""
    L = p.level
    for i, (x0, y0, x1, y1) in enumerate(PADDIES):
        field(p, x0, y0, x1, y1, "paddy", 0.0, seed=i, edge=False)
    if L < 2:  # one bank round both, one between them
        bund(p, [(0.25, -1.5), (1.25, -1.5), (1.25, -1.0), (1.0, -1.0), (1.0, -0.5), (0.25, -0.5)])
        bund(p, [(0.25, -1.0), (1.0, -1.0)], False)
    for i, (x0, y0, x1, y1, strip, high, turn) in enumerate((
            (-1.5, -1.0, -1.0, -0.375, "green", 0.010, True), (-1.0, -1.0, -0.5, -0.375, "ripe", 0.018, True),
            (-0.5, -1.0, 0.0, -0.5, "plough", 0.002, False), (-1.25, -1.5, -0.5, -1.0, "plough", 0.002, True),
            (-0.5, -1.5, 0.0, -1.0, "green", 0.010, False), (0.75, 0.0, 1.5, 0.5, "ripe", 0.018, False),
            (1.0, 0.5, 1.5, 1.0, "green", 0.010, True), (-1.5, 0.0, -1.0, 0.5, "green", 0.010, False),
            (-1.25, 1.0, -0.5, 1.5, "ripe", 0.018, True), (-0.25, 1.0, 0.75, 1.5, "plough", 0.002, False))):
        field(p, x0, y0, x1, y1, strip, high, turn, i, edge=L == 0 or strip == "ripe")


def canal(p):
    """Concrete channel with a sluice, a pump house and a bridge."""
    L, (x0, y0, x1, y1) = p.level, CANAL
    if L == 2:
        return field(p, x0, y0, x1, y1, "water", edge=False)
    # Up to the brim at level 1, which has no inner walls.
    field(p, x0, y0 + 0.022, x1, y1 - 0.022, "water", 0.018 if L else -0.006, edge=False)
    stops = spread(x0, x1, 0.25 if L == 0 else 0.5)
    for a, b in zip(stops, stops[1:]):
        for y, way in ((y0 + 0.01, 1), (y1 - 0.01, -1)):  # the two banks
            for v, w, z0, z1 in ((-0.045, -0.010, -0.03, 0.018), (-0.010, 0.012, 0.018, 0.018), (0.012, 0.024, 0.018, -0.012))[:3 - L]:
                o = [(a, y + v * way, z0), (b, y + v * way, z0), (b, y + w * way, z1), (a, y + w * way, z1)]
                p.quad(o if way > 0 else [o[1], o[0], o[3], o[2]], "concrete" if z0 > 0 else "earth", 0.10, a * 0.4, (0.1, 0.5))
    for x in (x0, x1 - 0.02):  # headwalls
        crate(p, x, y0 - 0.035, x + 0.02, y1 + 0.035, -0.04, 0.024, "concrete", "concrete")
    x = 0.10
    crate(p, x - 0.050, y0 - 0.03, x + 0.050, y1 + 0.03, -0.01, 0.026, "concrete", "concrete")  # bridge
    crate(p, 0.300, y0 - 0.01, 0.330, y1 + 0.01, -0.01, 0.030, "concrete", "concrete")  # sluice
    for y in (y0 + 0.01, y1 - 0.01) if L == 0 else ():
        crate(p, 0.303, y - 0.008, 0.327, y + 0.008, 0.02, 0.085, "concrete", "concrete")
    crate(p, 0.310, y0 + 0.01, 0.320, y1 - 0.01, 0.028, 0.055, coat(2), "steel")
    if L == 0:
        crate(p, 0.300, y0, 0.330, y1, 0.080, 0.088, "concrete", "concrete", under="concrete")
        rod(p, (0.315, -0.1875, 0.05), (0.315, -0.1875, 0.112), 0.007, "steel")
        lathe(p, 0.315, -0.1875, [(0.018, 0.106), (0.018, 0.110), (0, 0.112)], 6, "coats", 0.02, 0.01)
    with grown(p, (0.48, 0.0)):
        pump_house(p)


def pump_house(p):
    L = p.level
    p.box(0.42, -0.10, 0.54, 0.0, -0.03, 0.085, "block", top="flat")
    pipe(p, ((0.48, -0.09, 0.030), (0.48, -0.150, 0.030), (0.48, -0.180, -0.01)), 0.012, 6 if L == 0 else 4, "steel")
    if L == 0:
        crate(p, 0.415, -0.105, 0.545, 0.005, 0.085, 0.093, "concrete", "flat")
        upright(p, (0.415, -0.03), (0.415, -0.075), 0.0, 0.055, cell("doors", 2, 8))


def flat_house(p, x0, y0, x1, y1, storeys=1, door="f", stairs=False):
    """Rendered house with a flat roof one can sleep on."""
    top = 0.064 * storeys
    p.box(x0, y0, x1, y1, -0.03 if p.level == 2 else 0.0, top, "block", storeys=storeys if p.level < 2 else 1)
    if p.level == 2:
        return p.quad([(x0, y0, top), (x1, y0, top), (x1, y1, top), (x0, y1, top)], "flat", 0.3, x0)
    crate(p, x0, y0, x1, y1, -0.03, 0.0, ("block", 0.2, 0, (0.9, 1.0)))
    if p.level:
        return crate(p, x0, y0, x1, y1, top, top + 0.012, "flat", "flat")
    o, i = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(x0 + 0.008, y0 + 0.008), (x1 - 0.008, y0 + 0.008), (x1 - 0.008, y1 - 0.008), (x0 + 0.008, y1 - 0.008)]
    for k in range(4):
        n = (k + 1) % 4
        upright(p, o[k], o[n], top, top + 0.014, "flat")
        skinned(p, [(*o[k], top + 0.014), (*o[n], top + 0.014), (*i[n], top + 0.014), (*i[k], top + 0.014)], "flat")
        upright(p, i[n], i[k], top + 0.002, top + 0.014, "flat")
    p.quad([(*q, top + 0.002) for q in i], "flat", 0.3, x0)
    a, b = o["frbl".index(door)], o[("frbl".index(door) + 1) % 4]
    c, d = beside(along(a, b, 0.34), along(a, b, 0.34 + 0.04 / math.dist(a, b)), 0.005)
    upright(p, c, d, 0.0, 0.048, cell("doors", 2, 8))
    if stairs:
        for k in range(5):
            crate(p, x1, y0 + 0.012 * k, x1 + 0.024, y1 - 0.010, 0.0 if k == 0 else top * k / 5, top * (k + 1) / 5, "flat", "flat", skip="lb")


def village(p):
    """Farmstead between a mud wall and the threshing yard."""
    L = p.level
    flat_house(p, -0.68, 0.46, -0.44, 0.62, 1, "f", True)
    flat_house(p, -0.68, 0.10, -0.54, 0.32, 1, "r")
    flat_house(p, -0.30, 0.54, -0.12, 0.70, 2, "f")
    house(p, 0.02, 0.54, 0.24, 0.67, "block", "roof", rise=0.28, chimney=False)
    if L == 0:
        flat_house(p, -0.414, 0.47, -0.334, 0.60, 1, "f")
        flat_house(p, -0.52, 0.06, -0.38, 0.17, 1, "f", True)
        for x, y, r in ((-0.25, 0.42, 0.045), (-0.16, 0.47, 0.034), (0.44, 0.33, 0.040)):  # straw stacks
            lathe(p, x, y, [(r, -0.03), (r * 1.08, r * 0.9), (0, r * 2.1)], 7, "ripe", 0.12, x)
    if L == 2:
        return
    # Open store of poles and tin, sacks under it.
    x0, y0, x1, y1 = 0.30, 0.42, 0.46, 0.70
    for z, way in ((0.085, 1), (0.083, -1)):
        o = [(x0, y0, z), (x1, y0, z - 0.012), (x1, y1, z - 0.012), (x0, y1, z)]
        skinned(p, o if way > 0 else [o[1], o[0], o[3], o[2]], "roof")
    if L == 0:
        for x in (x0 + 0.01, x1 - 0.01):
            for y in (y0 + 0.01, (y0 + y1) / 2, y1 - 0.01):
                rod(p, (x, y, -0.03), (x, y, 0.075), 0.009, "wood")
    pile(p, x0 + 0.03, y0 + 0.05, x1 - 0.03, y0 + 0.14, 0.040, 0)
    # Mud wall towards the road.
    crate(p, -0.745, 0.005, -0.20, 0.017, -0.03, 0.032, "flat", "flat")
    crate(p, -0.745, 0.017, -0.733, 0.72, -0.03, 0.032, "flat", "flat")


def threshing(p):
    """Round floor of beaten clay with heaps of grain, sacks, and a tractor with its trailer."""
    L = p.level
    if L == 2:
        return
    x, y, n = 0.02, 0.27, 12 if L == 0 else 8
    p.face([(x + 0.150 * math.cos(2 * math.pi * k / n), y + 0.150 * math.sin(2 * math.pi * k / n), 0.007) for k in range(n)],
           [p.sheet.uv("flat", 0.052 + 0.04 * math.cos(2 * math.pi * k / n), 0.5 - 0.4 * math.sin(2 * math.pi * k / n)) for k in range(n)])
    heap(p, x - 0.04, y + 0.03, 0.060, 0.050, 0.050, "ripe", 8, 0.004)
    if L == 0:
        heap(p, x + 0.07, y - 0.05, 0.045, 0.040, 0.034, "ripe", 7, 0.004, 4)
    pile(p, -0.26, 0.17, -0.19, 0.31, 0.045, 1)
    tractor(p, 0.33, 0.14, 100, 0)
    trailer(p, 0.215, 0.120, 100, "ripe")
    if L == 0:
        pile(p, 0.10, 0.40, 0.17, 0.44, 0.026, 2)
        pile(p, -0.42, 0.40, -0.35, 0.44, 0.030, 15)


def water_tower(p):
    x, y = 0.62, 0.60
    if p.level == 2:
        lathe(p, x, y, [(0.022, DEEP), (0.022, 0.24)], 4, "concrete", 0.2)
        return lathe(p, x, y, [(0.066, 0.24), (0.066, 0.33), (0, 0.35)], 5, "concrete", 0.4)
    sides = (10, 7)[p.level]
    lathe(p, x, y, [(0.026, DEEP), (0.020, 0.235)], (8, 5)[p.level], "concrete", 0.3)
    lathe(p, x, y, [(0.020, 0.215), (0.068, 0.252), (0.068, 0.325), (0.074, 0.325), (0, 0.350)][:: 1], sides, "concrete", 0.6)
    if p.level == 0:
        ladder(p, (x - 0.030, y, 0.0), (x - 0.030, y, 0.235), 180, 0.018, 0.05)


def palms(p):
    places = ((-0.97, 0.56), (-0.97, 0.22), (-0.45, 0.97), (0.69, 0.13), (0.68, -0.32), (1.12, -0.62), (1.18, -0.80), (-0.10, -0.34), (0.50, 0.97), (-1.02, 0.66), (-0.62, 0.96),
              (0.70, 0.02), (1.16, -0.36))
    for i, (x, y) in enumerate(places[:len(places) if p.level == 0 else 4]):
        palm_tree(p, x, y, 0.155 + 0.030 * (i % 3), 0.090)
    trees(p, ((-0.60, 0.29), (0.90, 1.12), (-1.15, 0.70))[:3 - 2 * p.level], 0.066)


def build(sheet, level):
    """Farm on irrigated land in a warm or dry country, with threshing going on."""
    p = Part(sheet, level)
    fields(p)
    canal(p)
    field(p, -0.95, 0.0, 0.625, 0.9375, "earth", 0.001, seed=3, edge=level == 0)
    with grown(p):
        village(p)
        threshing(p)
    if level == 0:
        with grown(p, (-0.20, -0.72)):
            tractor(p, -0.20, -0.72, 90, 2)
            crate(p, -0.150, -0.76, -0.125, -0.68, 0.0, 0.014, "steel", "steel")
    with grown(p, (0.62, 0.60), (0.82, 0.72)):
        water_tower(p)
    palms(p)
    return p.done()
