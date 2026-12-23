"""The model factory_heavy, built by tools/3d/factories.py, which also paints its texture."""
from models.factory_sawtooth import *

HALL = (-0.90, -0.28, 0.30, 0.34, 0.44, 0.53)  # x0, y0, x1, y1, eave, ridge
ROLLING = (-0.90, -0.62, 0.12, -0.28, 0.24, 0.315)
FURNACE = (0.62, -0.42)
FLOOR = 0.10  # casting floor
CATCHER = (0.84, -0.12)
HOLDER = (0.62, 0.62)
STACKS = {"locator_chimney": (-0.62, 0.56, 1.22), "locator_chimney_2": (-0.16, 0.56, 1.10)}
POST = ("steel", 0.03, 0.01, (0.1, 0.9))
RAIL = ("pipe", 0.04, 0.012, (0.3, 0.6))


# ---------------------------------------------------------------- pieces

def beam(p, a, b, wide, high, side, top="steel", under=None, ends=None):
    """Straight box from a to b, level across; a and b lie in the middle of its underside. 6 to 12 triangles."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    s = np.array((-d[1], d[0], 0)) / math.hypot(d[0], d[1]) * wide / 2
    up = np.array((0, 0, high))
    skinned(p, [a - s, b - s, b - s + up, a - s + up], side)
    skinned(p, [b + s, a + s, a + s + up, b + s + up], side)
    skinned(p, [a - s + up, b - s + up, b + s + up, a + s + up], top)
    if under:
        skinned(p, [a + s, b + s, b - s, a - s], under)
    if ends:
        skinned(p, [a + s, a - s, a - s + up, a + s + up], ends)
        skinned(p, [b - s, b + s, b + s + up, b - s + up], ends)


def railing(p, a, b, z, posts=2, high=0.030):
    """Handrail on real posts. 6 triangles and 6 a post."""
    line(p, (*a, z + high), (*b, z + high), 0.007)
    for k in range(posts):
        q = along(a, b, (k + 0.5) / posts)
        line(p, (*q, z), (*q, z + high), 0.007)


def line(p, a, b, w):
    """Thin yellow rod, 6 triangles."""
    duct(p, (a, b), w * 0.6, 3, "pipe", 0.0)


def duct(p, points, r, sides, strip="rust", stretch=0.15):
    """pipe() with its strip stretched along it, so that ribs and flanges do not crowd; 0 for a plain colour."""
    n = len(p.uvs)
    pipe(p, points, r, sides, strip)
    p.uvs[n:] = [(u * stretch + 0.035, v) for u, v in p.uvs[n:]]


def deck(p, x0, y0, x1, y1, z, rails="frbl", posts=2, thick=0.012):
    """Railed platform with its floor at z. 12 triangles and 6 + 6 * posts a rail."""
    crate(p, x0, y0, x1, y1, z - thick, z, "steel", "steel", under="steel")
    o, d = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0.004
    o = [(x + (d if x == x0 else -d), y + (d if y == y0 else -d)) for x, y in o]
    for i, key in enumerate("frbl"):
        if key in rails and p.level == 0:
            railing(p, o[i], o[(i + 1) % 4], z, posts)


def stairs(p, a, b, wide=0.026):
    """Flight of steps from a up to b with handrails. 20 triangles."""
    beam(p, a, b, wide, 0.007, "steel", ("louvre", 0.05, 0.006), "steel")
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    s = np.array((-d[1], d[0], 0)) / math.hypot(d[0], d[1]) * wide / 2
    for q in (s, -s):
        line(p, a + q + (0, 0, 0.034), b + q + (0, 0, 0.034), 0.007)


def gateway(p, a, b, high, skin, deep=0.022):
    """Door in a wall a-b (a on the left) with a steel frame that stands out. 20 triangles, 2 at level 1."""
    upright(p, *beside(a, b, 0.011), -0.03, high, skin)
    if p.level:
        return
    out = beside(a, b, deep)
    w = 0.012 / math.dist(a, b)
    for f, g in ((-w, 0), (1, 1 + w)):
        c, d, e, h = along(a, b, f), along(a, b, g), along(*out, f), along(*out, g)
        for u, v in ((c, e), (e, h), (h, d)):
            upright(p, u, v, -0.03, high, POST)
    c, d, e, h = along(a, b, -w), along(a, b, 1 + w), along(*out, -w), along(*out, 1 + w)
    upright(p, e, h, high, high + 0.014, ("hazard", 0.3, 0))
    p.quad([(*e, high + 0.014), (*h, high + 0.014), (*d, high + 0.014), (*c, high + 0.014)], *POST)


def skylights(p, box, places, wide, f0=0.18, f1=0.72, back=True):
    """Glazed strips on both slopes of a gabled hall. 4 triangles for each place."""
    x0, y0, x1, y1, eave, ridge = box
    m = (y0 + y1) / 2
    for x in places:
        for a, b, u, v in ((y0, m, x, x + wide), (y1, m, x + wide, x))[:2 if back else 1]:
            rows = [(a + (b - a) * f, eave + (ridge - eave) * f + 0.005) for f in (f0, f1)]
            p.quad([(u, *rows[0]), (v, *rows[0]), (v, *rows[1]), (u, *rows[1])], "monitor", wide * 1.2, abs(x) * 1.7)


def hall(p, box, walls, storeys, monitor, skip=""):
    """Steel hall with its ridge along x and a glazed monitor (x0, x1, half width, foot, eave, ridge) on it."""
    x0, y0, x1, y1, eave, ridge = box
    if "f" not in skip:
        p.side((x0, y0), (x1, y0), 0.05, eave, walls, storeys)
    if "b" not in skip:
        p.side((x1, y1), (x0, y1), 0.05, eave, walls, storeys)
    if "r" not in skip:
        p.side((x1, y0), (x1, y1), 0.05, eave, "clad", storeys)
    p.side((x0, y1), (x0, y0), 0.05, eave, "clad", storeys)
    d = 0.008 if p.level == 0 else 0
    crate(p, x0 - d, y0 - d, x1 + d, y1 + d, DEEP, 0.05, "concrete", "concrete" if d else None, skip="r" if "r" in skip else "")
    p.gabled(x0, y0, x1, y1, eave, ridge, "roof", "clad")
    a, b, half, foot, top, peak = monitor
    m = (y0 + y1) / 2
    p.box(a, m - half, b, m + half, foot, top, "monitor", ends="clad")
    lip = 0.014 if p.level == 0 else 0
    if p.level < 2:
        p.gabled(a - lip, m - half - lip, b + lip, m + half + lip, top, peak, "roof", "clad")
    else:
        p.quad([(a, m - half, top), (b, m - half, top), (b, m + half, top), (a, m + half, top)], "roof")
    if p.level == 0:  # gutters, ridge
        for y in (y0 - 0.006, y1 + 0.006)["f" in skip:2 - ("b" in skip)]:
            pipe(p, ((x0 - 0.01, y, eave), (x1 + 0.01, y, eave)), 0.009, 4)
        pipe(p, ((a - lip, m, peak), (b + lip, m, peak)), 0.008, 4)


# ---------------------------------------------------------------- halls

def melting_shop(p):
    """The tall hall with a tower for the converters at its right end."""
    L, (x0, y0, x1, y1, eave, ridge) = p.level, HALL
    hall(p, HALL, "cladwin", 2, (-0.80, 0.06, 0.085, 0.47, 0.575, 0.612))
    a, c, b, d, top = 0.095, -0.150, 0.285, 0.210, 0.690
    p.box(a, c, b, d, 0.45, top, "clad", back="cladwin", ends="clad")
    parapet(p, a, c, b, d, top, 0.018, 0.012, "steel")
    if L == 2:
        return
    for x, y in ((0.145, 0.10), (0.235, 0.10)):  # hoods over the converters
        lathe(p, x, y, [(0.030, top), (0.030, top + 0.055), (0.018, top + 0.075), (0.018, top + 0.085)][:2 if L else 4], (6, 5)[L], "column", 0.2, cap="coal")
    skylights(p, HALL, (-0.75, -0.55, -0.35, -0.15)[::1 + L], 0.07, 0.10, 0.62)
    gateway(p, (x0, 0.125), (x0, -0.045), 0.175, cell("doors", 0, 8))
    if L:
        return
    for k in range(6):  # steel frame outside the cladding
        x = x0 + 0.012 + k * (x1 - x0 - 0.024) / 5
        crate(p, x - 0.010, y1, x + 0.010, y1 + 0.018, -0.03, eave, POST, skip="f")
        crate(p, x - 0.010, y0 - 0.014, x + 0.010, y0, 0.255, eave, POST, skip="b")
    for x, s in ((x0, -1), (x1, 1)):
        for y in (y0 + 0.012, -0.10, 0.18, y1 - 0.012):
            u, v = sorted((x, x + 0.014 * s))
            crate(p, u, y - 0.010, v, y + 0.010, -0.03, eave + 0.02 * (abs(y - 0.04) < 0.2), POST, skip="r" if s < 0 else "l")
    for x in (-0.70, -0.50, -0.30, -0.10):
        roof_vent(p, x, 0.03, 0.612, 0.022, 0.055, "cowl" if x in (-0.70, -0.30) else "box", 0.02)
    crate(p, 0.19, -0.13, 0.27, -0.07, top + 0.002, top + 0.045, cell("machines", 5, 16), cell("machines", 1, 16))
    deck(p, a - 0.045, c - 0.03, b, c, 0.565, "fl", 2)


def rolling_mill(p):
    """Lower hall in front, its right end open: glowing steel inside, a craneway leading out of it."""
    L, (x0, y0, x1, y1, eave, ridge) = p.level, ROLLING
    hall(p, ROLLING, "cladwin", 1, (-0.80, 0.02, 0.055, 0.28, 0.350, 0.378), "br")
    m = (y0 + y1) / 2
    if L == 2:
        return upright(p, (x1, y0), (x1, y1), DEEP, eave, "clad")
    # Open end.
    a, b, back, head = y0 + 0.022, y1 - 0.022, x1 - 0.085, 0.195
    upright(p, (x1, y0), (x1, a), DEEP, eave, POST)
    upright(p, (x1, b), (x1, y1), DEEP, eave, POST)
    upright(p, (x1, a), (x1, b), head, eave, ("clad", 0.6, 0, (0.05, 0.4)))
    upright(p, (back, a), (back, b), -0.03, head, ("glow", 0.35, 0.1))
    upright(p, (x1, a), (back, a), -0.03, head, "rust")
    upright(p, (back, b), (x1, b), -0.03, head, "rust")
    skinned(p, [(back, a, 0.002), (x1, a, 0.002), (x1, b, 0.002), (back, b, 0.002)], "concrete")
    skinned(p, [(back, b, head), (x1, b, head), (x1, a, head), (back, a, head)], "steel")
    for x, k in ((-0.76, 6), (-0.36, 0), (-0.06, 2)):
        gateway(p, (x - 0.062, y0), (x + 0.062, y0), 0.135, cell("doors", k, 8))
    gateway(p, (x0, m + 0.07), (x0, m - 0.07), 0.140, cell("doors", 1, 8))
    skylights(p, ROLLING, (-0.75, -0.55, -0.35, -0.15)[::1 + L], 0.07, 0.10, 0.70, L == 0)
    # Craneway with a travelling crane, slabs below.
    top, end = 0.190, 0.322
    for y in (y0 + 0.030, y1 - 0.030):
        beam(p, (back + 0.02, y, top - 0.018), (end, y, top - 0.018), 0.014, 0.018, "steel", under="steel" if L == 0 else None, ends="steel")
        for x in (0.215, 0.310) if L == 0 else (0.300,):
            crate(p, x - 0.008, y - 0.008, x + 0.008, y + 0.008, -0.03, top - 0.018, POST)
    x = 0.245
    beam(p, (x, y0 + 0.02, top), (x, y1 - 0.02, top), 0.034, 0.024, ("hazard", 0.6, 0), "steel", "steel", "steel")
    if L:
        return crate(p, 0.150, -0.52, 0.235, -0.37, 0, 0.04, "rust", "rust")
    crate(p, x - 0.022, m - 0.03, x + 0.022, m + 0.015, top + 0.024, top + 0.044, "pipe", "steel")
    crate(p, x + 0.017, y0 + 0.05, x + 0.050, y0 + 0.085, top - 0.022, top + 0.014, cell("machines", 13, 16), "steel", "l", under="steel")
    rod(p, (x, m, 0.095), (x, m, top), 0.007)
    crate(p, x - 0.008, m - 0.05, x + 0.008, m + 0.05, 0.083, 0.097, "steel", "steel", under="steel")
    crate(p, x - 0.030, m - 0.055, x + 0.030, m + 0.055, 0.069, 0.083, ("glow", 0.1, 0.1, (0.6, 0.95)), ("glow", 0.1, 0.1, (0.6, 0.95)), under="steel")
    for y, w, high, skin in ((-0.545, 0.030, 0.036, "rust"), (-0.350, 0.028, 0.030, "rust")):
        crate(p, 0.145, y - w, 0.285, y + w, -0.01, high, skin, skin)
    for y in (-0.44, -0.40):  # hot ingots on their way out
        crate(p, 0.050, y - 0.012, 0.150, y + 0.012, 0.0, 0.024, ("glow", 0.1, 0.1, (0.5, 0.9)), ("glow", 0.1, 0.1, (0.6, 0.95)))


# ---------------------------------------------------------------- blast furnace

def furnace(p):
    L, (x, y), sides = p.level, FURNACE, (10, 7, 6)[p.level]
    crate(p, 0.42, -0.62, 0.84, -0.22, DEEP, FLOOR, "concrete", "concrete")
    if L == 2:
        lathe(p, x, y, [(0.125, FLOOR), (0.140, 0.30), (0.085, 0.68), (0.040, 0.80)], sides, "furnace", 1)
        crate(p, x - 0.125, y - 0.125, x + 0.125, y + 0.125, 0.685, 0.705, "steel", "steel", under="steel")
        lathe(p, x, y, [(0.060, 0.76), (0.030, 0.960)], 4, "rust", 0.2, cap="rust")
        duct(p, ((x, y, 0.935), (*CATCHER, 0.42)), 0.034, 3)
        return
    body = [(0.112, FLOOR), (0.112, 0.205), (0.136, 0.285)]
    lathe(p, x, y, body, sides, "rust", 1, rows=(0.1, 0.9))
    lathe(p, x, y, [(0.136, 0.285), (0.110, 0.480)], sides, "furnace", 1)
    lathe(p, x, y, [(0.110, 0.480), (0.084, 0.675)], sides, "furnace", 1, 0.1)
    lathe(p, x, y, [(0.090, 0.675), (0.090, 0.695), (0.048, 0.765), (0.036, 0.785), (0.062, 0.835), (0.062, 0.848), (0.040, 0.835)][:None if L == 0 else 5], (8, 6)[L], "steel", 1, cap="coal")
    # Hot blast ring.
    r, z = 0.017, 0.245
    ring = [(0.163 + r * c, z + r * s) for c, s in ((0, -1), (1, 0), (0, 1), (-1, 0), (0, -1))]
    lathe(p, x, y, ring[:4] if L == 0 else ring[1:3], sides, "pipe", 1, rows=(0.3, 0.6))
    # Uptakes, bleeders and the downcomer to the dust catcher.
    top = 0.945
    for s in (-1, 1):
        for t in (-1, 1):
            duct(p, ((x + 0.062 * s, y + 0.045 * t, 0.715), (x + 0.062 * s, y + 0.045 * t, 0.870), (x + 0.004 * s, y + 0.045 * t, top)), 0.015, (5, 3)[L])
    duct(p, ((x, y - 0.066, top), (x, y + 0.040, top), (*CATCHER, 0.435)), 0.024, (6, 4)[L])
    # Frame with railed galleries.
    h = 0.152
    decks = ((0.365, 0.178), (0.530, 0.170), (0.700, 0.165))
    for s in (-1, 1):
        for t in (-1, 1):
            crate(p, x + s * h - 0.009, y + t * h - 0.009, x + s * h + 0.009, y + t * h + 0.009, FLOOR - 0.01, 0.695, POST)
    for z, w in decks:
        deck(p, x - w, y - w, x + w, y + w, z, posts=1)
    if L:
        return
    for t in (-1, 1):  # bleeder pipes with their valves
        q = (x, y - 0.013 + 0.040 * t)
        duct(p, ((*q, top), (*q, 1.045)), 0.010, 5)
        lathe(p, *q, [(0.010, 1.036), (0.017, 1.046), (0, 1.062)], 6, "steel", 0.1)
    p.face([(x - 0.024 * c, y - 0.066, top + 0.024 * s) for c, s in ((math.cos(math.pi * (k + 0.5) / 4), math.sin(math.pi * (k + 0.5) / 4)) for k in range(8))][::-1],
           [p.sheet.uv("rust", 0.01 + 0.002 * k, 0.5) for k in range(8)])
    zs = [FLOOR] + [z - 0.012 for z, _ in decks]
    for i, (a, b) in enumerate(zip(zs, zs[1:])):  # bracing
        for q, w in (((-h, -h), (h, -h)), ((h, -h), (h, h)), ((h, h), (-h, h)), ((-h, h), (-h, -h))):
            if q == (-h, h):
                continue
            rod(p, (x + q[0], y + q[1], a if i % 2 else b), (x + w[0], y + w[1], b if i % 2 else a), 0.009)
    for i, (a, b) in enumerate(zip([FLOOR] + [z for z, _ in decks], [z for z, _ in decks])):  # stairs on the right
        u, v = (y - 0.13, y + 0.10) if i % 2 == 0 else (y + 0.13, y - 0.10)
        stairs(p, (x + 0.193, u, a - 0.005), (x + 0.193, v, b - 0.005))
    railing(p, (0.836, -0.616), (0.836, -0.224), FLOOR, 3)


def cast_house(p):
    """Shed over the casting floor on the left of the furnace, open to the front, iron running down to a ladle."""
    L, x0, x1, y0, y1, eave = p.level, 0.350, 0.490, -0.605, -0.240, 0.250
    crate(p, x0, y0, 0.42, y1, DEEP, FLOOR, "concrete", "concrete", "r")
    p.side((x1, y1), (x0, y1), FLOOR, eave, "clad")
    p.side((x0, y1), (x0, y0), FLOOR, eave, "cladwin")
    if L == 2:
        p.side((x0, y0), (x1, y0), FLOOR, eave, "glow")
        p.side((x1, y0), (x1, y1), FLOOR, eave, "clad")
        return pitched(p, x0, y0, x1, y1, eave, eave + 0.05, "rust", "clad", 0)
    p.side((x1, y0), (x1, y1), 0.200, eave, "rust")
    upright(p, (x0, y0 + 0.05), (x1, y0 + 0.05), FLOOR, eave, ("glow", 0.2, 0.3))
    upright(p, (x0, y0), (x1, y0), 0.215, eave, POST)
    upright(p, (x0 + 0.002, y0 + 0.05), (x0 + 0.002, y0), FLOOR, eave, "rust")
    pitched(p, x0, y0, x1, y1, eave, eave + 0.050, "rust", "clad", 0.012)
    m = (x0 + x1) / 2
    crate(p, m - 0.022, y0 + 0.05, m + 0.022, y1 - 0.05, eave + 0.03, eave + 0.068, ("louvre", 0.3, 0), "roof")
    if L:
        return
    for x in (x0 + 0.006, x1 - 0.006):
        crate(p, x - 0.007, y0 - 0.004, x + 0.007, y0 + 0.010, -0.03 if x < 0.42 else FLOOR, eave, POST)
    beam(p, (0.420, y0 + 0.05, FLOOR + 0.002), (0.420, -0.675, 0.088), 0.026, 0.010, "steel", ("glow", 0.1, 0.1, (0.7, 1)), "steel", "steel")


def hoist(p):
    """Inclined skip hoist, its engine house, and the row of bunkers it is filled from."""
    L, x = p.level, FURNACE[0]
    foot, top = (x, -0.800, 0.010), (x, -0.480, 0.850)
    beam(p, foot, top, 0.050, 0.034, "truss" if L < 2 else "steel", ("track", 0.5, 0) if L < 2 else "steel", "steel" if L < 2 else None, "steel")
    x0, x1, y0, y1, high = 0.390, 0.900, -0.925, -0.800, 0.125
    for k in range(4):  # bunkers
        a, b = (x0 + (x1 - x0) * f / 4 for f in (k, k + 1))
        if L == 0:
            parapet(p, a, y0, b, y1, high - 0.03, 0.03, 0.010, "concrete", ("coal", "ore")[k % 2])
            m, n = (a + b) / 2, (y0 + y1) / 2
            o = [(a + 0.010, y0 + 0.010), (b - 0.010, y0 + 0.010), (b - 0.010, y1 - 0.010), (a + 0.010, y1 - 0.010)]
            for i in range(4):
                p.face([(*o[i], high - 0.026), (*o[(i + 1) % 4], high - 0.026), (m, n, high + 0.022)], [p.sheet.uv(("coal", "ore")[k % 2], s, t) for s, t in ((0.1 * i, 0.9), (0.1 * i + 0.08, 0.9), (0.1 * i + 0.04, 0.1))])
    if L:
        crate(p, x0, y0, x1, y1, DEEP, high, "concrete", "ore")
    else:
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            upright(p, a, b, DEEP, high - 0.03, "concrete")
    if L == 2:
        return
    # Engine house on legs beneath the bridge.
    crate(p, x - 0.055, -0.650, x + 0.055, -0.575, 0.165, 0.255, ("control", 0.125, 0.0), "roof", under="steel")
    if L:
        return
    for s in (-1, 1):
        for y in (-0.643, -0.582):
            rod(p, (x + 0.048 * s, y, -0.03 if y < -0.62 else FLOOR), (x + 0.048 * s, y, 0.168), 0.014)
        rod(p, (x + 0.018 * s, -0.60, 0.250), (x + 0.018 * s, -0.505, 0.865), 0.007)
    d = (np.array(top) - foot) / np.linalg.norm(np.array(top) - foot)
    for s, f in ((-0.012, 0.22), (0.012, 0.86)):  # skips
        q = np.array(foot) + (np.array(top) - foot) * f + (s, 0, 0.034)
        beam(p, q, q + d * 0.050, 0.020, 0.040, "rust", "ore", ends="steel")
    crate(p, x - 0.030, -0.500, x + 0.030, -0.470, 0.868, 0.900, "steel", "steel", under="steel")


def stoves(p):
    """Four domed stoves with their pipes, gallery and chimney; dust catcher."""
    L, y, r = p.level, 0.180, 0.055
    places, sides = [0.430 + 0.130 * k for k in range(4)], (9, 6, 4)[L]
    for x in places:
        dome = [(r, DEEP), (r, 0.495), (r * 0.86, 0.523), (r * 0.52, 0.543), (0, 0.550)]
        if L == 0:
            lathe(p, x, y, dome[:2], sides, "tank", 1, x * 3, turn=0.3)
            lathe(p, x, y, [(r + 0.003, 0.484)] + dome[2:], sides, "steel", 1, x, turn=0.3)
        else:
            lathe(p, x, y, dome[:2], sides, "tank", 1)
            lathe(p, x, y, [dome[1], (r * 0.7, 0.540), dome[4]][::1 + (L == 2)], sides, "steel", 1)
    cx, cy = CATCHER
    if L == 2:
        lathe(p, cx, cy, [(0.055, DEEP), (0.055, 0.36), (0.020, 0.46)], 5, "furnace", 1, cap="rust")
        return lathe(p, 0.362, 0.305, [(0.034, DEEP), (0.026, 0.86)], 4, "stack", 0.2, 0, (0.47, 0.57), cap="coal")
    # Hot blast main, flue to the chimney.
    main = 0.200
    pipe(p, ((places[0] - 0.03, 0.095, main), (0.885, 0.095, main)), 0.019, (6, 4)[L], "pipe")
    pipe(p, ((FURNACE[0], 0.095, main), (FURNACE[0], -0.200, main), (FURNACE[0], -0.262, 0.245)), 0.018, (5, 4)[L], "pipe")
    crate(p, 0.340, 0.262, 0.850, 0.300, -0.03, 0.050, "concrete", "concrete")
    # Dust catcher on legs.
    lathe(p, cx, cy, [(0.016, 0.075), (0.055, 0.165), (0.055, 0.345), (0.022, 0.440)], (9, 7)[L], "furnace", 1, cap="rust")
    gas = ((cx, cy, 0.290), (0.903, cy, 0.290), (0.903, HOLDER[1], 0.290), (0.903, HOLDER[1], 0.060), (0.780, HOLDER[1], 0.060))
    duct(p, gas, 0.014, (5, 3)[L])
    if L:
        return lathe(p, 0.362, 0.305, [(0.034, DEEP), (0.026, 0.86)], 6, "stack", 0.2, 0, (0.47, 0.57), cap="coal")
    for k in range(2):
        a, b = -0.03 + 0.42 * k, 0.39 + 0.42 * k
        lathe(p, 0.362, 0.305, [(0.034 - 0.010 * (a + 0.03), a), (0.034 - 0.010 * (b + 0.03), b)], 7, "stack", 0.25, 0.05 + 0.06 * k, (0.47, 0.57))
    lathe(p, 0.362, 0.305, [(0.025, 0.808), (0.034, 0.820), (0.032, 0.860), (0.020, 0.855)], 7, "concrete", 0.2, cap="coal")
    for k in range(4):
        a = math.pi * (k + 0.5) / 2
        q = cx + 0.056 * math.cos(a), cy + 0.056 * math.sin(a)
        rod(p, (*q, -0.03), (*q, 0.230), 0.012)
    crate(p, cx - 0.020, cy - 0.020, cx + 0.020, cy + 0.020, -0.03, 0.078, "rust", "steel")
    for x in places:
        pipe(p, ((x, 0.095, main), (x, 0.140, main)), 0.014, 4, "pipe")
    deck(p, places[0] - 0.05, 0.080, places[3] + 0.05, 0.150, 0.440, "frl", 2)
    for x in (places[0] - 0.045, 0.625, places[3] + 0.045):
        rod(p, (x, 0.085, -0.03), (x, 0.085, 0.432), 0.010)
    ladder(p, (0.750, 0.072, 0.0), (0.750, 0.072, 0.470), -90, 0.022, 0.120)
    for y in (0.36, 0.47):
        rod(p, (0.903, y, -0.03), (0.903, y, 0.280), 0.010)
    rod(p, (0.903, 0.02, -0.03), (0.903, 0.02, 0.280), 0.010)


# ---------------------------------------------------------------- the back

def stacks(p):
    """The two tall chimneys, fed by a flue behind the melting shop."""
    L, sides = p.level, (10, 8, 5)[p.level]
    for i, (x, y, top) in enumerate(STACKS.values()):
        def radius(z):
            return 0.068 - 0.022 * z / top
        if L == 2:
            lathe(p, x, y, [(0.068, DEEP), (radius(top * 0.7), top * 0.7)], sides, "concrete", 1)
            lathe(p, x, y, [(radius(top * 0.7), top * 0.7), (radius(top), top)], sides, "signal", 1, cap="coal")
            continue
        zs = [DEEP if L else 0.03, top * 0.70, top * 0.85, top]
        for k, (a, b) in enumerate(zip(zs, zs[1:])):
            lathe(p, x, y, [(radius(a), a), (radius(b), b)], sides, "signal" if k else "concrete", 1, k * 0.13)
        r = radius(top)
        lathe(p, x, y, [(r + 0.005, top - 0.030), (r + 0.005, top), (r - 0.010, top), (r - 0.010, top - 0.030)][L > 0:], sides, "steel", 0.2, cap="coal")
        if L:
            continue
        crate(p, x - 0.082, y - 0.082, x + 0.082, y + 0.082, DEEP, 0.035, "concrete", "concrete")
        z = top * 0.70  # gallery
        r = radius(z)
        lathe(p, x, y, [(r - 0.002, z - 0.010), (r + 0.017, z), (r + 0.017, z + 0.012), (r - 0.002, z + 0.014)], sides, "steel", 0.4, rows=(0.2, 0.8))
        for s in (-0.008, 0.008):  # ladder
            rod(p, (x + radius(0) + 0.004, y + s, 0.03), (x + radius(top) + 0.007, y + s, top - 0.01), 0.007)
    y, z = 0.425, 0.250
    if L == 2:
        return duct(p, ((-0.800, y, z), (0.060, y, z)), 0.034, 3)
    duct(p, ((-0.785, HALL[3] - 0.01, z), (-0.785, y, z), (0.045, y, z), (0.045, HALL[3] - 0.01, z)), 0.032, (7, 4)[L])
    for x, _, _ in STACKS.values():
        duct(p, ((x, y, z), (x, 0.52, z)), 0.028, (6, 4)[L])
    if L == 0:
        for x in (-0.72, -0.39, -0.04):
            for s in (-1, 1):
                rod(p, (x, y + 0.036 * s, -0.03), (x, y + 0.026 * s, z - 0.018), 0.011)


def power_house(p):
    """Brick boiler and turbine house with its coal."""
    L, x0, y0, x1, y1 = p.level, -0.500, 0.475, -0.275, 0.760
    p.box(x0, y0, x1, y1, DEEP, 0.030, "concrete")
    p.box(x0, y0, x1, y1, 0.030, 0.190, "control")
    p.box(x0, 0.585, x1, y1, 0.190, 0.320, "control")
    d = 0.008 if L == 0 else 0
    parapet(p, x0 - d, 0.585 - d, x1 + d, y1 + d, 0.320, 0.020, 0.012)
    p.quad([(x0, y0, 0.190), (x1, y0, 0.190), (x1, 0.585, 0.190), (x0, 0.585, 0.190)], "roof", 0.5)
    heap(p, -0.800, 0.685, 0.108, 0.112, 0.105, "coal", 10)
    if L == 2:
        return
    conveyor(p, (-0.760, 0.705, 0.050), (-0.495, 0.705, 0.255), 0.038, 0.036, (0.70,))
    if L:
        return
    for x, kind in ((-0.44, "cowl"), (-0.335, "cowl")):
        roof_vent(p, x, 0.640, 0.322, 0.024, 0.075, kind, 0)
    crate(p, -0.430, 0.695, -0.340, 0.735, 0.322, 0.352, ("louvre", 0.1, 0.005), cell("machines", 2, 16))
    gateway(p, (x1, 0.610), (x1, 0.690), 0.085, cell("doors", 2, 8))
    upright(p, (-0.335, y1 + 0.004), (-0.435, y1 + 0.004), 0.0, 0.070, cell("doors", 5, 8))


def gas_holder(p):
    """Two lifts of plate inside a guide frame."""
    L, (x, y), n = p.level, HOLDER, (10, 8, 6)[p.level]
    if L == 2:
        return lathe(p, x, y, [(0.190, DEEP), (0.185, 0.270), (0, 0.310)], n, "tank", 1)
    lathe(p, x, y, [(0.186, DEEP), (0.186, 0.150)], n, "tank", 1)
    lathe(p, x, y, [(0.186, 0.150), (0.174, 0.152)], n, "steel", 1)
    lathe(p, x, y, [(0.174, 0.152), (0.174, 0.275)], n, "tank", 1, 0.2)
    lathe(p, x, y, [(0.174, 0.275), (0.100, 0.300), (0, 0.308)][::1 + L], n, "column", 1, rows=(0.55, 0.95))
    if L:
        return
    ring = [(x + 0.196 * math.cos(2 * math.pi * k / n), y + 0.196 * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for k, a in enumerate(ring):
        b = ring[(k + 1) % n]
        rod(p, (*a, -0.03), (*a, 0.365), 0.012)
        for z in (0.205, 0.360):
            rod(p, (*a, z), (*b, z), 0.010)


# ---------------------------------------------------------------- yard

def ladle(p, x, y, hot=True):
    """Slag ladle on a railway carriage along x."""
    at, L = stand(x, y, 90, 0.006), p.level
    crate(p, -0.026, -0.050, 0.026, 0.050, 0.016 if L == 0 else 0, 0.026, "steel", "steel", at=at)
    lathe(p, x, y, [(0.016, 0.030), (0.034, 0.055), (0.036, 0.088), (0.029, 0.080)][:None if L == 0 else 3], (8, 6)[L > 0], "rust", 0.3, cap="glow" if hot else "ore")
    if L == 0:
        for v in (-0.044, 0.044):
            crate(p, -0.010, v - 0.005, 0.010, v + 0.005, 0.026, 0.066, "steel", "steel", at=at)
        for v in (-0.033, 0.033):  # bogies
            crate(p, -0.024, v - 0.013, 0.024, v + 0.013, 0.0, 0.016, dark(p), at=at)


def shunter(p, x, y):
    """Small diesel engine on the rails along x, bonnet to the right."""
    at, L = stand(x, y, 90, 0.006), p.level
    crate(p, -0.032, -0.085, 0.032, 0.085, 0.012 if L == 0 else 0, 0.034, ("hazard", 0.3, 0), "steel", at=at)
    crate(p, -0.022, -0.078, 0.022, 0.020, 0.034, 0.072, ("lorry", 0.05, 0.505, (0.1, 0.9)), ("lorry", 0.01, 0.58, (0.1, 0.4)), at=at)
    crate(p, -0.031, 0.020, 0.031, 0.070, 0.034, 0.098, ("lorry", 0.110, 5.008 / 8, (0.0, 0.75)), "steel", at=at)
    if L == 0:
        crate(p, -0.026, -0.075, 0.026, 0.075, 0.0, 0.012, dark(p), at=at)


def ore_yard(p):
    """Heaps between walls, a grab crane that spans them, a conveyor to the bunkers."""
    L, y0, y1 = p.level, -0.922, -0.775
    m = (y0 + y1) / 2
    for i, (x, kind) in enumerate(((-0.795, "ore"), (-0.560, "coal"), (-0.325, "ore"))):
        heap(p, x, m, 0.105, 0.066, (0.085, 0.070, 0.095)[i], kind, 7, seed=3 + i)
    if L == 2:
        return
    track(p, (-0.900, -0.700), (0.880, -0.700), 0.080, stop=False)
    for x, y, hot in ((0.420, -0.700, True), (0.285, -0.700, True)):
        ladle(p, x, y, hot)
    shunter(p, 0.140, -0.700)
    wagon(p, -0.660, -0.700, 90, "coal", 0.22)
    conveyor(p, (-0.120, m, 0.020), (0.420, m, 0.150), 0.040, 0.038, (0.40, 0.75))
    # Crane.
    x, z = -0.440, 0.185
    beam(p, (x, y0 - 0.005, z), (x, -0.655, z), 0.034, 0.030, "truss", "steel", "steel", "steel")
    for y in (y0 + 0.004, y1 + 0.020):
        for s in (-1, 1):
            rod(p, (x + 0.055 * s, y, 0.0), (x + 0.012 * s, y, z + 0.004), 0.015)
    if L:
        return
    crate(p, x - 0.020, m - 0.028, x + 0.020, m + 0.028, z + 0.030, z + 0.056, cell("machines", 13, 16), "roof")
    crate(p, x + 0.018, m + 0.030, x + 0.050, m + 0.062, z - 0.030, z + 0.010, ("control", 0.09, 0.02, (0.2, 0.75)), "steel", under="steel")
    rod(p, (x, m, 0.110), (x, m, z + 0.002), 0.007)
    lathe(p, x, m, [(0, 0.080), (0.020, 0.095), (0.014, 0.114)], 6, "steel", 0.2, cap="rust")
    for x in (-0.678, -0.200):
        crate(p, x - 0.006, y0, x + 0.006, y1, -0.03, 0.058, "concrete", "concrete")
    crate(p, -0.905, y0 - 0.008, -0.200, y0 + 0.004, -0.03, 0.036, "concrete", "concrete")


def yard(p):
    """Pipe bridge, scrap, vehicles behind and beside the halls."""
    L = p.level
    if L == 2:
        return
    heap(p, 0.140, 0.600, 0.125, 0.085, 0.080, "scrap", 8, seed=8)
    pipe_bridge(p, (0.298, 0.015), (0.890, 0.015), 0.125, ((-0.014, 0.010, "pipe"), (0.012, 0.013, "column")), 2, 0.052)
    track(p, (-0.240, 0.765), (0.395, 0.765), 0.080, stop=False)
    wagon(p, 0.060, 0.765, 90, "coal", 0.22)
    lorry(p, 0.885, -0.450, 0, 3, 0.19, cab=4)
    if L == 0:
        crate(p, 0.020, 0.435, 0.100, 0.475, -0.005, 0.036, "rust", "scrap")


def build(sheet, level):
    """Integrated steelworks: ore yard, blast furnace, melting shop and rolling mill, power house and gas holder."""
    p = Part(sheet, level)
    for piece in (melting_shop, rolling_mill, furnace, cast_house, hoist, stoves, stacks, power_house, gas_holder, ore_yard, yard):
        piece(p)
    return p.done(), dict(STACKS)
