"""The model power_coal, built by tools/3d/factories.py, which also paints its texture."""
from models.factory_heavy import *

UNITS = (-0.38, -0.08, 0.22)  # one boiler, one dust filter and one stack each
HALL = (-0.53, -0.21, 0.37, 0.01, 0.225, 0.265)  # turbine hall: x0, y0, x1, y1, eave, ridge
BUNKER = (-0.53, 0.01, 0.37, 0.10, 0.550)  # coal bunkers between turbines and boilers
BOILER = (-0.51, 0.10, 0.35, 0.37, 0.330, 0.470)  # brick up to the first height, sheet up to the second
STACKS = {"locator_chimney": (UNITS[0], 0.68, 0.95), "locator_chimney_2": (UNITS[1], 0.68, 0.95), "locator_chimney_3": (UNITS[2], 0.68, 0.95)}
TOWER = (0.690, 0.610)  # square cooling tower
SHAPE = ((0.225, 0.055), (0.186, 0.230), (0.166, 0.400), (0.172, 0.520))  # its half width at each height
TRANSFER = (-0.82, 0.055)  # where the two coal galleries meet
RAILS = -0.875
SILOS = (0.510, 0.650, 0.790)
BRICK = ("control", 0.012, 0.115, (0.10, 0.94))  # plain brick between two painted windows
GREY = ("steel", 0.05, 0.01, (0.3, 0.7))
PLAIN = ("concrete", 0.3, 0.02, (0.15, 0.75))
YELLOW = ("pipe", 0.04, 0.012, (0.3, 0.6))


# ---------------------------------------------------------------- pieces

def brick(p, a, b, z0, z1):
    """Plain brick wall: rows of the low part of the strip control, below its windows."""
    n, long = max(1, round((z1 - z0) / (0.06, 0.12, 1)[p.level])), math.dist(a, b)
    for k in range(n):
        low, high = (z0 + (z1 - z0) * f / n for f in (k, k + 1))
        p.quad([(*a, low), (*b, low), (*b, high), (*a, high)], "control", long * 0.8, a[0] + k * 0.31, (0.80, 0.96))


def glazed(p, a, b, z0, z1, g0, g1, n, rows=1, out=0.012):
    """Brick wall a-b with a tall glazed band from g0 to g1, cut into n windows by piers that stand out."""
    brick(p, a, b, z0, g0)
    brick(p, a, b, g1, z1)
    p.side(a, b, g0, g1, "monitor", rows)
    if p.level == 2:
        return
    if p.level:  # fewer, except in front
        n = n if n == 10 else 5 if n > 5 else 1
    wide = 0.032 / math.dist(a, b)
    for k in range(n + 1):
        f = k * (1 - wide) / n
        c, d = along(a, b, f), along(a, b, f + wide)
        e, h = beside(c, d, out)
        top = g1 + 0.012
        for u, v in ((c, e), (e, h), (h, d)):
            upright(p, u, v, -0.03, top, BRICK)
        p.quad([(*e, top), (*h, top), (*d, top), (*c, top)], *PLAIN)


def coping(p, x0, y0, x1, y1, z, high=0.018):
    """Flat roof with a concrete parapet that stands a little proud."""
    if p.level == 2:
        return p.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], "roof", 0.4)
    d = 0.006
    parapet(p, x0 - d, y0 - d, x1 + d, y1 + d, z, high, 0.012)
    if p.level == 0:  # shadow gap below it
        skinned(p, [(x0 - d, y0, z), (x0 - d, y0 - d, z), (x1 + d, y0 - d, z), (x1 + d, y0, z)][::-1], GREY)


def mouth(p, x, y, r, z, sides):
    """Dark opening of a stack."""
    ring = [(math.cos(2 * math.pi * k / sides), math.sin(2 * math.pi * k / sides)) for k in range(sides)]
    strip, _, s, _ = dark(p)
    p.face([(x + r * c, y + r * d, z) for c, d in ring], [p.sheet.uv(strip, s + 0.02 + 0.015 * c, 0.7 + 0.15 * d) for c, d in ring])


def hopper(p, x, y, long=0.200):
    """Coal wagon along x. 74 triangles, 14 at level 1."""
    at, L, h, v = stand(x, y, 90, 0.006), p.level, 0.037, long / 2
    crate(p, -h, -v, h, v, 0.028 if L == 0 else 0, 0.076, ("rust", 0.18, 0.1 + abs(x) * 0.7, (0.05, 0.5)), at=at)
    for s in (1, -1):
        p.quad([at(h * s, -v * s, 0.072), at(h * s, v * s, 0.072), at(0, v * 0.65 * s, 0.092), at(0, -v * 0.65 * s, 0.092)], "coal", 0.12, 0.2)
        p.face([at(-h * s, -v * s, 0.072), at(h * s, -v * s, 0.072), at(0, -v * 0.65 * s, 0.092)], [p.sheet.uv("coal", *q) for q in ((0, 0.9), (0.04, 0.9), (0.02, 0.1))])
    if L:
        return
    crate(p, -h * 0.8, -v - 0.008, h * 0.8, v + 0.008, 0.016, 0.028, GREY, at=at)
    wheels(p, at, 0.030, (-v * 0.65, v * 0.65), 0.013, 0.008)


# ---------------------------------------------------------------- the main block

def turbine_hall(p):
    """Long brick hall in front: tall windows between piers, a glazed ridge."""
    L, (x0, y0, x1, y1, eave, ridge) = p.level, HALL
    glazed(p, (x0, y0), (x1, y0), DEEP, eave, 0.062, 0.182, 10, 2)
    glazed(p, (x1, y0), (x1, y1), DEEP, eave, 0.062, 0.182, 3, 2)
    glazed(p, (x0, y1), (x0, y0), DEEP, eave, 0.062, 0.182, 3, 2)
    d = 0.010 if L < 2 else 0
    if L < 2:
        crate(p, x0 - d, y0 - d, x1 + d, y1, eave, eave + 0.014, PLAIN, "roof", "b")
    m = (y0 + y1) / 2
    p.gabled(x0, y0 + d, x1, y1, eave + d, ridge, "roof", "rust")
    a, b, w, top = x0 + 0.05, x1 - 0.05, 0.032, ridge + 0.030
    p.side((a, m - w), (b, m - w), ridge - 0.018, top, "monitor")
    if L < 2:
        p.side((b, m - w), (b, m + w), ridge - 0.018, top, "steel")
        p.side((a, m + w), (a, m - w), ridge - 0.018, top, "steel")
        p.side((b, m + w), (a, m + w), ridge - 0.018, top, "monitor")
        p.gabled(a - 0.008, m - w - 0.008, b + 0.008, m + w + 0.008, top, top + 0.018, "roof", "steel")
    else:
        p.quad([(a, m - w, top), (b, m - w, top), (b, m + w, top), (a, m + w, top)], "roof", 0.5)
    if L:
        return
    for x in (-0.455, 0.080):
        gateway(p, (x - 0.040, y0 - 0.004), (x + 0.040, y0 - 0.004), 0.100, cell("doors", 1 if x < 0 else 2, 8), 0.018)
    for k, x in enumerate(UNITS):
        roof_vent(p, x, -0.055, ridge - 0.012, 0.018, 0.034, "cowl", 0.02)


def bunker_bay(p):
    """The highest part: a brick slab with a band of windows below its concrete crown."""
    L, (x0, y0, x1, y1, top) = p.level, BUNKER
    low = HALL[4] if L else 0.24
    brick(p, (x0, y0), (x1, y0), low, top)
    brick(p, (x1, y0), (x1, y1), DEEP, top)
    brick(p, (x1, y1), (x0, y1), BOILER[5] - 0.01, top)
    brick(p, (x0, y1), (x0, y0), DEEP, top)
    coping(p, x0, y0, x1, y1, top)
    if L == 2:
        return upright(p, *beside((x0 + 0.03, y0), (x1 - 0.03, y0), 0.003), 0.34, 0.49, ("monitor", 0.9, 0))
    for x in UNITS:  # three groups of three tall slots
        for k in range(3) if L == 0 else (1,):
            w = 0.026 if L == 0 else 0.095
            c = x + (k - 1) * 0.068
            upright(p, (c - w, y0 - 0.003), (c + w, y0 - 0.003), 0.325, 0.490, ("monitor", 0.125 if L == 0 else 0.375, k * 0.125 + abs(x)))
            if L == 0:
                crate(p, c - w - 0.004, y0 - 0.010, c + w + 0.004, y0, 0.315, 0.325, PLAIN, PLAIN, "b")
    for x in (x0 + 0.006, -0.23, 0.07, x1 - 0.034):  # buttresses between them
        crate(p, x - 0.006 * (x > x0 + 0.01), y0 - 0.014, x + 0.028, y0, low, top - 0.03, BRICK, PLAIN, "b")
    if L:
        return
    for x in (-0.44, -0.23, 0.07, 0.28):
        roof_vent(p, x, 0.055, top + 0.004, 0.016, 0.036, "box", 0)


def boilers(p):
    """Boiler house: brick below, grey sheet above, one roof house for each boiler."""
    L, (x0, y0, x1, y1, mid, top) = p.level, BOILER
    for a, b, n in (((x1, y0), (x1, y1), 3), ((x1, y1), (x0, y1), 9), ((x0, y1), (x0, y0), 3)):
        glazed(p, a, b, DEEP, mid, 0.090, 0.270, n, 3)
        p.side(a, b, mid, top, "column")
    coping(p, x0, y0, x1, y1, top, 0.014)
    for k, x in enumerate(UNITS):
        crate(p, x - 0.075, 0.150, x + 0.075, 0.290, top, top + 0.062, ("column", 0.14, 0.02 + 0.125 * k), "roof")
        if L == 0:
            for y in (0.185, 0.255):  # safety valves with their silencers
                lathe(p, x - 0.030, y, [(0.012, top + 0.06), (0.012, top + 0.095), (0.007, top + 0.105)], 6, "steel", 0.1, cap="coal")
            roof_vent(p, x + 0.035, 0.220, top + 0.062, 0.022, 0.024, "fan", 0)
            rod(p, (x - 0.12, 0.315, top), (x - 0.12, 0.315, top + 0.085), 0.008, "rust")
    if L == 0:
        ladder(p, (x1 + 0.016, 0.350, 0.0), (x1 + 0.016, 0.350, top + 0.03), 0, 0.022, 0.060)


def office(p):
    """Control room and offices at the left end, brick with bands of windows."""
    L, x0, y0, x1, y1, top = p.level, -0.690, -0.190, -0.545, -0.030, 0.160
    p.box(x0, y0, x1, y1, DEEP if L == 2 else 0.0, top, "control", storeys=2 if L < 2 else 1)
    if L < 2:
        crate(p, x0, y0, x1, y1, DEEP, 0.0, "concrete")
    coping(p, x0, y0, x1, y1, top, 0.014)
    if L == 0:
        crate(p, x0 + 0.045, y0 - 0.030, x1 - 0.045, y0, 0.050, 0.058, PLAIN, PLAIN, "b", under=PLAIN)
        upright(p, (x0 + 0.055, y0 - 0.003), (x1 - 0.055, y0 - 0.003), 0, 0.050, cell("doors", 3, 8))
        roof_vent(p, x0 + 0.045, y1 - 0.045, top + 0.002, 0.020, 0.026, "fan", 0)
        rod(p, (x1 - 0.03, y0 + 0.04, top), (x1 - 0.03, y0 + 0.04, top + 0.12), 0.007)


# ---------------------------------------------------------------- behind it

def filters(p):
    """Dust filters on legs behind each boiler, with hoppers below and flues to the stacks."""
    L, y0, y1, low, high = p.level, 0.425, 0.560, 0.120, 0.285
    if L == 2:
        crate(p, UNITS[0] - 0.09, y0, UNITS[2] + 0.09, y1, DEEP, high, ("tank", 0.8, 0.05), "roof")
        return
    for k, x in enumerate(UNITS):
        a, b = x - 0.100, x + 0.100
        crate(p, a, y0, b, y1, low, high, ("tank", 0.25, 0.30 * k), "roof")
        crate(p, x - 0.055, 0.350, x + 0.055, y0, 0.195, 0.265, ("rust", 0.10, 0.2 * k), ("rust", 0.1, 0.1), "fb", under=None if L else ("rust", 0.1, 0.5))
        crate(p, x - 0.034, y1, x + 0.034, 0.665, 0.170, 0.245, ("rust", 0.10, 0.3 + 0.1 * k), ("rust", 0.1, 0.1), "fb", under=None if L else ("rust", 0.1, 0.5))
        if L:
            crate(p, a, y0, b, y1, DEEP, low, dark(p))
            continue
        for s in (0, 1):  # hoppers
            c, d = (a, x) if s == 0 else (x, b)
            o = [(c, y0), (d, y0), (d, y1), (c, y1)]
            m = ((c + d) / 2, (y0 + y1) / 2, 0.045)
            for i in range(4):
                p.face([(*o[(i + 1) % 4], low), (*o[i], low), m], [p.sheet.uv("steel", u, t) for u, t in ((0.06, 0.2), (0.01, 0.2), (0.035, 0.8))])
        for q in ((a, y0), (b, y0), (b, y1), (a, y1)):
            rod(p, (*q, -0.03), (*q, low + 0.01), 0.014)
        for i in range(3):  # transformers on the roof
            crate(p, a + 0.02 + i * 0.06, y0 + 0.045, a + 0.055 + i * 0.06, y0 + 0.09, high, high + 0.026, cell("machines", 2, 16), "steel")


def stacks(p):
    """Three slim concrete stacks in a row, sooty at the mouth, with one red band."""
    L, sides = p.level, (9, 7, 4)[p.level]
    for x, y, top in STACKS.values():
        def radius(z):
            return 0.056 - 0.020 * z / top
        if L == 2:
            lathe(p, x, y, [(0.056, DEEP), (radius(top * 0.87), top * 0.87)], sides, "shell", 1)
            lathe(p, x, y, [(radius(top * 0.87), top * 0.87), (radius(top), top)], sides, "signal", 0.5, rows=(0, 0.45))
            mouth(p, x, y, radius(top), top, sides)
            continue
        cuts = [(0.0 if L == 0 else DEEP, 0.45, "shell", (0.1, 1)), (0.45, 0.785, "shell", (0.1, 1)), (0.785, 0.865, "signal", (0.02, 0.45)), (0.865, top - 0.035, "shell", (0.1, 0.9))]
        if L:
            cuts[:2] = [(DEEP, 0.785, "shell", (0.1, 1))]
        for a, b, strip, rows in cuts:
            lathe(p, x, y, [(radius(a), a), (radius(b), b)], sides, strip, 0.6, x + a, rows)
        r = radius(top)
        crown = [(r + 0.001, top - 0.035), (r + 0.006, top - 0.030), (r + 0.006, top), (r - 0.010, top), (r - 0.010, top - 0.04)]
        crown = crown if L == 0 else crown[1:3]
        lathe(p, x, y, crown, sides, "furnace", 0.3)
        mouth(p, x, y, *crown[-1], sides)
        if L:
            continue
        crate(p, x - 0.068, y - 0.068, x + 0.068, y + 0.068, DEEP, 0.030, "concrete", "concrete")
        z = 0.785
        r = radius(z)
        lathe(p, x, y, [(r - 0.002, z - 0.010), (r + 0.016, z), (r + 0.016, z + 0.010), (r - 0.002, z + 0.012)], sides, "steel", 0.4, rows=(0.2, 0.8))
        rod(p, (x, y + radius(0) + 0.004, 0.03), (x, y + radius(top) + 0.008, top - 0.01), 0.009)


def cooling_tower(p):
    """Square concrete tower drawn in at the waist, open at the top, water falling behind its legs."""
    L, (x, y), k = p.level, TOWER, math.sqrt(2)
    turn = math.pi / 4
    h, z = SHAPE[0]
    crate(p, x - h - 0.02, y - h - 0.02, x + h + 0.02, y + h + 0.02, DEEP, 0.012, "concrete", "concrete")
    crate(p, x - h + 0.006, y - h + 0.006, x + h - 0.006, y + h - 0.006, 0.010, z + 0.003, ("legs", 0.375, 0))
    shape = [SHAPE[i] for i in ((0, 1, 2, 3), (0, 1, 2, 3), (0, 2, 3))[L]]
    lathe(p, x, y, [(a * k, b) for a, b in shape], 4, "shell", 2, turn=turn)
    r, top = SHAPE[-1]
    if L == 2:
        o = [(x - r, y - r, top), (x + r, y - r, top), (x + r, y + r, top), (x - r, y + r, top)]
        return p.quad(o, *dark(p))
    rim = [(r + 0.008, top - 0.022), (r + 0.008, top), (r - 0.012, top), (r - 0.030, top - 0.110)]
    lathe(p, x, y, [(a * k, b) for a, b in rim[:3]], 4, "concrete", 1.5, turn=turn)
    lathe(p, x, y, [(a * k, b) for a, b in rim[2:]], 4, "shell", 1.5, turn=turn, rows=(0.5, 1))
    a, b = rim[-1]
    p.quad([(x - a, y - a, b), (x + a, y - a, b), (x + a, y + a, b), (x - a, y + a, b)], *dark(p))
    if L:
        return
    for s, t, turned in ((0, -1, 0), (1, 0, 90), (-1, 0, -90), (0, 1, 180)):  # two ribs on every side
        at = stand(x, y, turned)
        for u in (-0.36, 0.36):
            for (a, b), (c, d) in zip(SHAPE, SHAPE[1:]):
                e = 0.012
                skinned(p, [at(u * a - 0.008, -a - e, b), at(u * a + 0.008, -a - e, b), at(u * c + 0.008, -c - e, d), at(u * c - 0.008, -c - e, d)], PLAIN)
                skinned(p, [at(u * a + 0.008, -a - e, b), at(u * a + 0.008, -a, b), at(u * c + 0.008, -c, d), at(u * c + 0.008, -c - e, d)], PLAIN)
                skinned(p, [at(u * a - 0.008, -a, b), at(u * a - 0.008, -a - e, b), at(u * c - 0.008, -c - e, d), at(u * c - 0.008, -c, d)], PLAIN)


def silos(p):
    """Three ash silos on legs, a lorry being filled below."""
    L, y, r, low, high = p.level, 0.170, 0.058, 0.115, 0.325
    n = (9, 6, 4)[L]
    for k, x in enumerate(SILOS):
        if L == 2:
            lathe(p, x, y, [(r, DEEP), (r, high), (0, high + 0.03)], n, "column", 0.5)
            continue
        lathe(p, x, y, [(0.014, low - 0.050), (r, low), (r, high)], n, "column", 0.6, k * 0.13)
        lathe(p, x, y, [(r + 0.003, high), (0, high + 0.028)], n, "steel", 0.3)
        spots = [(x + s * 0.045, y + t * 0.045) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for q in spots:
            rod(p, (*q, -0.03), (*q, low + 0.03), 0.013 if L == 0 else 0.018, "steel")
    if L == 2:
        return
    z = high + 0.024
    crate(p, SILOS[0] - 0.02, y - 0.020, SILOS[2] + 0.02, y + 0.020, z, z + 0.010, YELLOW, GREY, under=GREY)
    if L == 0:
        pipe(p, ((0.330, 0.500, 0.200), (0.425, 0.500, 0.200), (0.425, y, 0.200), (0.425, y, z + 0.02), (SILOS[0] + 0.01, y, z + 0.02)), 0.010, 5, "pipe")
    lorry(p, SILOS[1], y - 0.030, 0, 2, 0.17, cab=4)
    if L == 0:
        railing(p, (SILOS[0] - 0.02, y - 0.018), (SILOS[2] + 0.02, y - 0.018), z + 0.010, 3)
        railing(p, (SILOS[2] + 0.02, y + 0.018), (SILOS[0] - 0.02, y + 0.018), z + 0.010, 3)
        ladder(p, (SILOS[2] + r + 0.012, y, 0), (SILOS[2] + r + 0.012, y, high), 0, 0.022, 0.050)


def water_works(p):
    """Two water tanks and a workshop in the back left corner."""
    L = p.level
    for x, y, r, high in ((-0.780, 0.690, 0.100, 0.130), (-0.610, 0.830, 0.066, 0.105)):
        lathe(p, x, y, [(r, DEEP), (r, high), (0, high + r * 0.22)], (12, 8, 5)[L], "tank", 1, x)
        if L == 0:
            lathe(p, x, y, [(r + 0.005, high - 0.008), (r + 0.005, high + 0.002), (r - 0.004, high + 0.003)], 12, "steel", 0.5)
            ladder(p, (x + (r + 0.012) * 0.7, y - (r + 0.012) * 0.7, 0), (x + (r + 0.012) * 0.7, y - (r + 0.012) * 0.7, high), -45, 0.022, 0.04)
    x0, y0, x1, y1, eave = -0.910, 0.290, -0.650, 0.460, 0.105
    p.box(x0, y0, x1, y1, DEEP if L == 2 else 0.0, eave, "control")
    if L < 2:
        crate(p, x0, y0, x1, y1, DEEP, 0.0, "concrete")
    p.gabled(x0 - 0.008, y0 - 0.008, x1 + 0.008, y1 + 0.008, eave, eave + 0.050, "roof", "rust")
    if L == 0:
        gateway(p, (x1, 0.330), (x1, 0.410), 0.080, cell("doors", 2, 8), 0.014)
        pipe(p, ((-0.700, 0.640, 0.040), (-0.560, 0.640, 0.040), (-0.560, 0.330, 0.040), (-0.500, 0.330, 0.040)), 0.012, 5, "pipe")
        crate(p, -0.605, 0.500, -0.515, 0.540, -0.005, 0.028, "rust", "scrap")


# ---------------------------------------------------------------- coal

def coal_yard(p):
    """A long heap, the stacker that builds it, two covered galleries up to the bunkers."""
    L = p.level
    y = -0.640
    heap(p, -0.560, y, 0.330, 0.125, 0.120, "coal", 14, seed=5)
    heap(p, -0.170, y - 0.010, 0.135, 0.105, 0.085, "coal", 9, seed=9)
    x, t = TRANSFER
    # Galleries: from a hopper at the heap to the transfer tower, then to the top of the bunkers.
    conveyor(p, (x, -0.560, 0.030), (x, t - 0.035, 0.285), 0.052, 0.048, (0.30, 0.55, 0.80))
    conveyor(p, (x + 0.045, t, 0.310), (BUNKER[0] + 0.01, t, 0.478), 0.052, 0.048, (0.45,))
    crate(p, x - 0.050, t - 0.050, x + 0.050, t + 0.050, DEEP if L == 2 else 0.0, 0.385, ("clad", 0.125, 0.25), "roof", b=("clad", 0.125, 0.5), l=("clad", 0.125, 0.75))
    if L == 2:
        beam(p, (-0.36, -0.44, 0.10), (-0.36, -0.79, 0.215), 0.045, 0.030, "pipe", "pipe", "pipe", "pipe")
        crate(p, -0.395, -0.475, -0.325, -0.405, DEEP, 0.115, YELLOW, GREY)
        return
    crate(p, x - 0.055, t - 0.055, x + 0.055, t + 0.055, DEEP, 0.030, "concrete", "concrete")
    # Stacker: a carriage on rails, a mast, a boom over the heap with its counterweight.
    x, y = -0.360, -0.440
    track(p, (-0.900, y), (-0.030, y), 0.080, stop=False)
    crate(p, x - 0.055, y - 0.035, x + 0.055, y + 0.035, 0.008, 0.040, YELLOW, GREY)
    crate(p, x - 0.026, y - 0.026, x + 0.026, y + 0.026, 0.040, 0.105, YELLOW, GREY)
    tip, back, mast = (x, -0.800, 0.225), (x, -0.330, 0.088), (x, y - 0.010, 0.255)
    beam(p, back, tip, 0.034, 0.022, "pipe", ("coal", 0.5, 0), GREY, GREY)
    crate(p, x - 0.028, -0.345, x + 0.028, -0.300, 0.070, 0.115, PLAIN, PLAIN, under=PLAIN)
    for s in (-1, 1):
        rod(p, (x + 0.020 * s, y - 0.010, 0.10), mast, 0.012, "pipe")
    if L:
        return
    for q in ((x, -0.720, 0.222), (x, -0.325, 0.112)):
        rod(p, mast, q, 0.008, "steel")
    crate(p, x + 0.018, y - 0.060, x + 0.050, y - 0.020, 0.115, 0.155, ("control", 0.09, 0.02, (0.2, 0.75)), "steel", under="steel")
    for s in (-1, 1):  # loose coal along the rails
        crate(p, x + 0.046 * s - 0.012, y - 0.040, x + 0.046 * s + 0.012, y + 0.040, 0.004, 0.018, dark(p))
    crate(p, -0.850, -0.605, -0.790, -0.545, -0.03, 0.035, "concrete", "coal")
    for a, b in ((-0.90, -0.65), (-0.62, -0.42), (-0.30, -0.06)):  # low wall towards the rails
        crate(p, a, -0.795, b, -0.783, -0.03, 0.030, "concrete", "concrete")


def railway(p):
    """The coal train on the front track, passing through the unloading shed."""
    L = p.level
    if L == 2:
        return crate(p, -0.700, RAILS - 0.034, 0.420, RAILS + 0.034, 0, 0.078, ("rust", 0.8, 0.1, (0.05, 0.5)), "coal")
    track(p, (-0.940, RAILS), (0.940, RAILS), 0.090, stop=False)
    for x in (-0.700, -0.480, -0.260, 0.230, 0.450):
        hopper(p, x, RAILS)
    shunter(p, 0.670, RAILS)
    x0, x1, y0, y1, eave = -0.115, 0.095, RAILS - 0.062, RAILS + 0.062, 0.130
    for y, a, b in ((y0, x0, x1), (y1, x1, x0)):
        p.side((a, y), (b, y), -0.05, eave, "clad")
    for a, b in (((x1, y0), (x1, y1)), ((x0, y1), (x0, y0))):
        upright(p, a, b, -0.05, eave, ("clad", 0.12, 0.02))
        upright(p, *beside(along(a, b, 0.13), along(a, b, 0.87), 0.003), 0.0, 0.108, dark(p))
    p.gabled(x0 - 0.008, y0 - 0.008, x1 + 0.008, y1 + 0.008, eave, eave + 0.035, "roof", "clad")


# ---------------------------------------------------------------- electricity

def transformer(p, x, y):
    """Tank with cooling ribs, oil drum and three bushings. 80 triangles, 20 at level 1."""
    L = p.level
    crate(p, x - 0.036, y - 0.026, x + 0.036, y + 0.026, 0.004, 0.066, GREY, GREY)
    for s in (-1, 1):
        u, v = sorted((x + 0.036 * s, x + 0.056 * s))
        crate(p, u, y - 0.024, v, y + 0.024, 0.014, 0.058, ("louvre", 0.05, 0.01), GREY, "l" if s > 0 else "r")
    if L:
        return
    duct(p, ((x - 0.034, y + 0.016, 0.080), (x + 0.034, y + 0.016, 0.080)), 0.010, 5, "column", 0.1)
    for k in (-1, 0, 1):
        lathe(p, x + 0.022 * k, y - 0.012, [(0.005, 0.066), (0.003, 0.098)], 4, "rust", 0.03, cap="steel")


def portal(p, x0, x1, y, z):
    """Steel gantry that carries the lines: lattice posts and girder."""
    w = 0.010
    crate(p, x0 - 0.02, y - w, x1 + 0.02, y + w, z - 0.018, z, ("truss", (x1 - x0) * 1.6, 0), GREY, under=GREY)
    n = 3 if p.level == 0 else 2
    for k in range(n):
        x = x0 + (x1 - x0) * k / (n - 1)
        crate(p, x - w, y - w, x + w, y + w, -0.03, z - 0.018, ("truss", 0.03, 0.01), None)
        if p.level == 0:
            p.face([(x + w, y - w, z), (x + w, y + w, z), (x, y, z + 0.045)], [p.sheet.uv("steel", *q) for q in ((0, 0.8), (0.02, 0.8), (0.01, 0.2))])
            p.face([(x - w, y + w, z), (x - w, y - w, z), (x, y, z + 0.045)], [p.sheet.uv("steel", *q) for q in ((0, 0.8), (0.02, 0.8), (0.01, 0.2))])
            p.face([(x - w, y - w, z), (x + w, y - w, z), (x, y, z + 0.045)], [p.sheet.uv("steel", *q) for q in ((0, 0.8), (0.02, 0.8), (0.01, 0.2))])
            p.face([(x + w, y + w, z), (x - w, y + w, z), (x, y, z + 0.045)], [p.sheet.uv("steel", *q) for q in ((0, 0.8), (0.02, 0.8), (0.01, 0.2))])


def pylon(p, x, y, high):
    """Lattice mast, narrow at the top, three pairs of arms along y."""
    L = p.level
    r0, r1 = 0.046, 0.010
    waist = high * 0.55
    rows = ((r0, -0.03, r1 * 1.7, waist), (r1 * 1.7, waist, r1, high)) if L < 2 else ((r0, -0.03, r1, high),)
    for a, z0, b, z1 in rows:
        for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            def q(r, z, t):
                return x + r * (c - s * t), y + r * (s + c * t), z
            skinned(p, [q(a, z0, -1), q(a, z0, 1), q(b, z1, 1), q(b, z1, -1)], ("truss", 0.09, 0))
    for z, w in ((high * 0.62, 0.075), (high * 0.76, 0.060), (high * 0.90, 0.045)) if L < 2 else ():
        for s in (-1, 1):
            tip = (x, y + w * s, z)
            m = r1 * 1.3
            foot = [(x - m, y + m * s, z - 0.004), (x + m, y + m * s, z - 0.004), (x, y + m * s, z + 0.018)][::-s]
            for i in range(3):
                p.face([foot[i], foot[(i + 1) % 3], tip], [p.sheet.uv("steel", *u) for u in ((0, 0.7), (0.02, 0.7), (0.01, 0.3))])
            if L == 0:
                rod(p, tip, (tip[0], tip[1], z - 0.026), 0.007, "rust")


def switchyard(p):
    """Gravel yard in front on the right: three transformers, gantries with lines, a switch house, a pylon."""
    L, x0, y0, x1, y1 = p.level, 0.110, -0.700, 0.930, -0.300
    if L < 2:
        p.quad([(x0, y0, 0.004), (x1, y0, 0.004), (x1, y1, 0.004), (x0, y1, 0.004)], "concrete", 0.8, 0.1, (0.25, 0.85))
    pylon(p, 0.840, -0.560, 0.460)
    a, b, c, d, top = 0.500, -0.200, 0.900, -0.060, 0.095
    p.box(a, b, c, d, DEEP if L == 2 else 0.0, top, "control")
    if L < 2:
        crate(p, a, b, c, d, DEEP, 0.0, "concrete")
    coping(p, a, b, c, d, top, 0.012)
    if L == 2:
        for x in (0.22, 0.46):
            crate(p, x - 0.07, -0.42, x + 0.07, -0.34, -0.03, 0.075, "steel", "steel")
        return
    for x in (0.210, 0.395, 0.580):
        transformer(p, x, -0.345)
        if L == 0:
            crate(p, x + 0.082, -0.395, x + 0.096, -0.300, -0.03, 0.090, PLAIN, PLAIN)  # fire wall
    for y, z in ((-0.450, 0.165), (-0.640, 0.165)):
        portal(p, 0.170, 0.690, y, z)
    if L:
        return
    for k in range(6):  # lines sag a little between the gantries, then rise to the pylon
        x = 0.215 + k * 0.086
        pipe(p, ((x, -0.450, 0.150), (x, -0.545, 0.138), (x, -0.640, 0.150)), 0.0028, 3, "steel")
    for k, (z, w) in enumerate(((0.26, 0.075), (0.32, 0.060), (0.39, 0.045))):
        for s in (-1, 1):
            pipe(p, ((0.690 - 0.05 * k, -0.450 if s > 0 else -0.640, 0.165), (0.840, -0.560 + w * s, z)), 0.0026, 3, "steel")
    for k in range(6):  # breakers under the lines
        x = 0.215 + k * 0.086
        lathe(p, x, -0.545, [(0.010, 0.0), (0.005, 0.085)], 4, "column", 0.05, 0.02, cap="steel")
    fence(p, [(x0, -0.710), (0.940, -0.710), (0.940, -0.290)], 0.040)
    roof_vent(p, 0.60, -0.13, top + 0.002, 0.020, 0.024, "fan", 0)
    roof_vent(p, 0.80, -0.13, top + 0.002, 0.020, 0.024, "fan", 0)


def build(sheet, level):
    """Coal-fired power station of about 1955: turbine hall, bunkers and boilers in brick, three stacks, square cooling tower."""
    p = Part(sheet, level)
    for piece in (turbine_hall, bunker_bay, boilers, office, filters, stacks, cooling_tower, silos, water_works, coal_yard, railway, switchyard):
        piece(p)
    return p.done(), dict(STACKS)
