"""The model factory_light, built by tools/3d/factories.py, which also paints its texture."""
from models.factory_sawtooth import *

HALL = (-0.90, 0.02, 0.34, 0.70, 0.235)  # x0, y0, x1, y1, roof
LAB = (0.46, 0.04, 0.86, 0.69, 0.396)
ADMIN = (-0.24, -0.42, 0.30, -0.19, 0.354)
STAIR = (0.30, -0.44, 0.42, -0.24, 0.425)
FOOT = 0.030
LAWN, LINE = 0.008, 0.007  # heights of what lies on the asphalt
# Plain cuts of the strips.
GREEN = ("dock", 50 / 1024, 905 / 1024, (0.57, 0.82))  # the dullest green of the sheet; its slats make a mown lawn
WATER = ("white", 0.026, 308 / 1024, (0.42, 0.66))
LEAVES = ("dock", 40 / 1024, 830 / 1024, (0.82, 0.97))
PALE = ("accent", 0.05, 0.01, (0.05, 0.16))
PANEL = (0.78, 0.97)  # rows of strip white below its windows
GLASS = (18 / 68, 50 / 68)  # and its windows alone
CLEAR = ("sheet", 0.040, 200 / 1024, (0.06, 0.42))
SOLAR = ("white", 126 / 1024, 257 / 1024, GLASS)


# ---------------------------------------------------------------- pieces

def ribbon(p, a, b, z0, z1, panes, first=0, rows=(0.0, 1.0)):
    """Wall with this many panes of the strip white, or its windows alone (rows=GLASS)."""
    upright(p, a, b, z0, z1, ("white", panes / 24, first / 24 + 1 / 1024, rows))


def deck(p, x0, y0, x1, y1, z, lanes=3, strip="concrete"):
    """Pale roof skin laid in lanes."""
    for k in range(lanes):
        a, b = (y0 + (y1 - y0) * f / lanes for f in (k, k + 1))
        p.quad([(x0, a, z), (x1, a, z), (x1, b, z), (x0, b, z)], strip, (x1 - x0) * 0.42, 0.013 + 0.37 * k)


def roof_edge(p, x0, y0, x1, y1, z, high, strip, lanes=3, lip=0.010):
    """Roof with a coping of painted steel that stands proud of the walls."""
    d = lip if p.level == 0 else 0
    x0, y0, x1, y1 = x0 - d, y0 - d, x1 + d, y1 + d
    crate(p, x0, y0, x1, y1, z, z + high, strip)
    if p.level:
        return deck(p, x0, y0, x1, y1, z + high, 1 if p.level == 2 else lanes)
    p.quad([(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z)], "concrete", 0.3)
    w = 0.013
    o, i = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(x0 + w, y0 + w), (x1 - w, y0 + w), (x1 - w, y1 - w), (x0 + w, y1 - w)]
    for k in range(4):
        n = (k + 1) % 4
        skinned(p, [(*o[k], z + high), (*o[n], z + high), (*i[n], z + high), (*i[k], z + high)], PALE)
        upright(p, i[n], i[k], z + 0.002, z + high, "concrete")
    deck(p, *i[0], *i[2], z + 0.002, lanes)


def disc(p, x, y, z, r, sides=8, k=0):
    """Fan seen from above."""
    ring = [2 * math.pi * i / sides for i in range(sides)]
    p.face([(x + r * math.cos(a), y + r * math.sin(a), z) for a in ring], [p.sheet.uv("machines", (24 + 64 * k + 18 * math.cos(a)) / 1024, 0.5 + 0.38 * math.sin(a)) for a in ring])


def fan(p, x, y, z, r, high=0.016, sides=8, k=0):
    """Fan in a low ring. 3 * sides - 2 triangles."""
    lathe(p, x, y, [(r, z), (r * 0.94, z + high)], sides, "duct", 0.1, 0.02, (0.1, 0.5))
    disc(p, x, y, z + high - 0.0005, r * 0.94, sides, k)


def air_unit(p, x, y, z, turn=0.0, long=0.15, k=0):
    """Air handling unit along x before the turn: casing, two fans, a sloping intake hood. 52 triangles."""
    at, h, w, top = stand(x, y, turn, z), long / 2, 0.034, 0.058
    if p.level:
        return crate(p, -h, -w, h, w, 0, top, cell("machines", 5, 16), cell("machines", k, 16), at=at)
    side = ("machines", 126 / 1024, (12 + 2 * (k % 2)) / 16 + 1 / 1024, (0.05, 0.95))
    crate(p, -h, -w, h, w, 0, top, side, "duct", at=at, r=cell("machines", 5, 16), l=dark(p))
    for u in (-0.2, 0.22):
        q = at(long * u, 0, top)
        fan(p, *q, 0.026, 0.012, 7, k % 4)
    skinned(p, [at(-h - 0.024, w, 0.024), at(-h - 0.024, -w, 0.024), at(-h, -w, top), at(-h, w, top)], PALE)
    for s in (1, -1):
        points = [at(-h - 0.024, -w * s, 0.024), at(-h, -w * s, 0.024), at(-h, -w * s, top)][::s]
        p.face(points, [p.sheet.uv("accent", *q) for q in ((0.02, 0.15), (0.03, 0.15), (0.03, 0.06))])


def skylight(p, x, y, z, r=0.024):
    """Clear dome on a curb. 18 triangles, 10 at level 1."""
    if p.level:
        return crate(p, x - r, y - r, x + r, y + r, z, z + 0.020, CLEAR, CLEAR)
    crate(p, x - r, y - r, x + r, y + r, z, z + 0.012, "concrete")
    low, high = ([(x - d, y - d, h), (x + d, y - d, h), (x + d, y + d, h), (x - d, y + d, h)] for d, h in ((r, z + 0.012), (r * 0.55, z + 0.028)))
    for k in range(4):
        n = (k + 1) % 4
        skinned(p, [low[k], low[n], high[n], high[k]], CLEAR)
    skinned(p, high, CLEAR)


def rail(p, a, b, posts=3, high=0.026):
    """Handrail from a to b, points on the floor. 6 triangles and 4 a post."""
    a, b = np.array(a, float), np.array(b, float)
    up, d = np.array((0, 0, high)), (b - a) / math.dist(a, b) * 0.0032
    out = np.array((d[1], -d[0], 0)) * 0.5
    pipe(p, (a + up, b + up), 0.004, 3, "accent", (0.05, 0.16))
    for k in range(posts):
        q = a + (b - a) * (0.02 + 0.96 * k / (posts - 1))
        for s in (1, -1):
            skinned(p, [q - d * s + out * s, q + d * s + out * s, q + d * s + out * s + up, q - d * s + out * s + up], PALE)


def slat(k):
    """Rows of a single slat of the green shutter: plain colour, darker for a larger k (6 to 15)."""
    return (16.6 + 3 * k) / 66, (17.6 + 3 * k) / 66


def tree(p, x, y, size=0.06, crowns=2):
    """Trunk and leaning, uneven crowns. 46 triangles, 31 with one crown, 20 and 4 at levels 1 and 2."""
    z, rng = LAWN - 0.002, np.random.default_rng(int(abs(x * 700 + y * 1300)))
    if p.level == 2:
        return lathe(p, x, y, [(size, z), (0, z + size * 1.9)], 4, *LEAVES[:3], slat(11))
    if p.level == 0:
        lathe(p, x, y, [(0.008, z), (0.006, z + size * 0.7)], 3, "goods", 0.01, 0.77)
    turn = rng.uniform(0, 6)
    for k, (away, low, r, high) in enumerate(((0.14, 0.32, 0.84, 1.45), (0.40, 0.85, 0.60, 1.15))[:crowns if p.level == 0 else 1]):
        a, foot, r, high = turn + k * 2.9, z + size * low * (p.level == 0), r * size, (high + low * p.level) * size
        u, v = x + away * size * math.cos(a), y + away * size * math.sin(a)
        rings = [[(u + r * f * q * math.cos(b), v + r * f * q * math.sin(b), foot + high * (h + rng.uniform(-0.09, 0.09)) * (f < 1 or p.level == 0))
                  for b, q in ((a + 2 * math.pi * (i + rng.uniform(-0.2, 0.2)) / 5, rng.uniform(0.84, 1.16)) for i in range(5))]
                 for f, h in ((0.66, 0.06), (1.0, 0.36), (0.70, 0.78))[1 if k or p.level else 0:]]
        for j, (low_, high_) in enumerate(zip(rings, rings[1:])):
            for i in range(5):
                n = (i + 1) % 5
                p.quad([low_[i], low_[n], high_[n], high_[i]], LEAVES[0], 9 / 1024, LEAVES[2] + (i * 6 + j * 3) / 1024, slat(15 - 3 * j - i % 2 - 2 * k))
        for i in range(5):
            p.face([rings[-1][i], rings[-1][(i + 1) % 5], (u, v, foot + high)], [p.sheet.uv(LEAVES[0], LEAVES[2] + (i * 6 + s) / 1024, q) for s, q in zip((0, 6, 3), slat(8 - i % 2)[::-1] + slat(8 - i % 2)[:1])])


def soften(p, obj):
    """Crowns are round whatever the angle between their faces."""
    top, pixels = p.sheet.strips[LEAVES[0]]
    low, high = 1 - (top + pixels) / p.sheet.size, 1 - top / p.sheet.size
    uv, soft = obj.data.uv_layers[0].data, set()
    for f in obj.data.polygons:
        if all(low < uv[k].uv[1] < high and 829 < uv[k].uv[0] * 1024 < 895 for k in f.loop_indices):
            soft.update(f.edge_keys)
    for edge in obj.data.edges:
        if edge.key in soft:
            edge.use_edge_sharp = False


def dock(p, x0, x1, y, pictures, deep=0.05, floor=0.036, high=0.140):
    """Platform with doors in a wall at y that faces -y, bumpers, a flat canopy over the tails of the lorries."""
    crate(p, x0, y - deep, x1, y, -0.03, floor, "concrete", "concrete", "b")
    step = (x1 - x0) / len(pictures)
    for k, i in enumerate(pictures):
        a = x0 + k * step
        upright(p, (a, y - 0.004), (a + step, y - 0.004), floor, high, cell("docks", i, 8))
        if p.level == 0:
            crate(p, a + step / 2 - 0.030, y - deep - 0.006, a + step / 2 + 0.030, y - deep, 0.018, 0.033, dark(p), dark(p), "b")
    crate(p, x0 - 0.015, y - 0.095, x1 + 0.015, y, high + 0.002, high + 0.020, "accent", "concrete", "b", under=PALE)


def hedge(p, x0, y0, x1, y1, high=0.030):
    crate(p, x0, y0, x1, y1, 0.0, high, ("dock", 50 / 1024, 905 / 1024, (0.80, 0.98)), GREEN)


def slab(p, x0, y0, x1, y1, z, top, kerb="concrete"):
    crate(p, x0, y0, x1, y1, -0.03, z, kerb, top)


def bridge(p, a, b, wide, z0, z1, panes, legs=()):
    """Covered link of glass between two walls, from a to b."""
    (c, d), (e, f) = beside(a, b, wide / 2), beside(a, b, -wide / 2)
    ribbon(p, c, d, z0, z1, panes, 6)
    ribbon(p, f, e, z0, z1, panes, 1)
    p.quad([(*f, z0), (*d, z0), (*c, z0), (*e, z0)], "concrete", 0.1)
    (c, d), (e, f) = beside(a, b, wide / 2 + 0.006), beside(a, b, -wide / 2 - 0.006)
    high = z1 + 0.014
    p.quad([(*c, high), (*d, high), (*f, high), (*e, high)], "concrete", 0.2)
    for u, v in ((c, d), (f, e)):
        upright(p, u, v, z1, high, "accent")
    for t in legs if p.level == 0 else ():
        for q in (along(c, d, t), along(e, f, t)):
            rod(p, (*q, 0.0), (*q, z0 + 0.004), 0.012, "concrete")


# ---------------------------------------------------------------- buildings

def hall(p):
    """Production hall: panels, a ribbon of windows below the roof, precast ribs, loading bays."""
    L, (x0, y0, x1, y1, top) = p.level, HALL
    o = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    crate(p, x0, y0, x1, y1, DEEP, FOOT, "concrete")
    for i, panes in enumerate((24, 12, 24, 12)):
        a, b = o[i], o[(i + 1) % 4]
        if L == 2:
            ribbon(p, a, b, FOOT, top, panes // 2, i * 5)
            continue
        ribbon(p, a, b, FOOT, 0.145, panes, i * 5, PANEL)
        ribbon(p, a, b, 0.145, top, panes, i * 5, (0.10, 0.80))
        n = panes // (3 if i == 0 else 4)
        for k in range(n + 1 if L == 0 and i != 1 else 0):
            f = min(max(k / n, 0.006), 0.994)
            if i == 0 and k in (1, 2, 3):
                continue  # doors
            c, d = along(a, b, f - 0.007 * 12 / panes), along(a, b, f + 0.007 * 12 / panes)
            e, g = beside(c, d, 0.008)
            for u, v in ((c, e), (e, g), (g, d)):
                upright(p, u, v, FOOT - 0.01, top, ("white", 0.012, 0.03, (0.80, 0.95)))
    roof_edge(p, x0, y0, x1, y1, top, 0.026, "accent", 4, 0.012)
    if L < 2:
        dock(p, -0.86, -0.40, y0, (0, 1, 2, 0))


def hall_roof(p):
    """Air handling units feeding ducts, domes, fans, a screened cooling plant, pipes to the laboratory."""
    L, z = p.level, HALL[4] + (0.002 if p.level == 0 else 0.026)
    units = (-0.77, -0.51, -0.25)
    if L == 2:
        for x in units:
            crate(p, x - 0.075, 0.33, x + 0.075, 0.40, z, z + 0.058, cell("machines", 5, 16), cell("machines", 0, 16))
        return crate(p, 0.03, 0.16, 0.29, 0.52, z, z + 0.075, "louvre", "concrete")
    for k, x in enumerate(units):
        air_unit(p, x, 0.365, z, 0, 0.15, k)
        crate(p, x + 0.055, 0.265, x + 0.085, 0.332, z + 0.010, z + 0.040, "duct", "duct", "fb")
    crate(p, -0.84, 0.235, -0.06, 0.270, z + 0.004, z + 0.044, "duct", "duct")  # trunk
    for x in (-0.80, -0.62, -0.38, -0.12) if L == 0 else ():
        crate(p, x - 0.014, 0.150, x + 0.014, 0.236, z + 0.008, z + 0.034, "duct", "duct", "b")
    for y in (0.625, 0.545):
        for k in range(8):
            skylight(p, -0.83 + k * 0.105, y, z)
    # Cooling plant behind slats.
    a, b, c, d, high = 0.03, 0.16, 0.29, 0.52, z + 0.072
    crate(p, a, b, c, d, z, high, ("louvre", 0.35, 0))
    p.quad([(a, b, high - 0.006 * (L == 0)), (c, b, high - 0.006 * (L == 0)), (c, d, high - 0.006 * (L == 0)), (a, d, high - 0.006 * (L == 0))], "roof", 0.3)
    for k in range(6):
        fan(p, a + 0.068 + (k % 2) * 0.124, b + 0.066 + (k // 2) * 0.114, high - 0.006, 0.045, 0.020, 8 if L == 0 else 5, k % 4)
    if L:
        return
    for q, r in (((a, b), (c, b)), ((c, b), (c, d)), ((c, d), (a, d)), ((a, d), (a, b))):  # rim of the screen
        u, v = beside(q, r, 0.004)
        upright(p, u, v, high - 0.012, high + 0.004, PALE)
        q, r = beside(r, q, 0.004)
        upright(p, q, r, high - 0.006, high + 0.004, PALE)
    for y, r, strip in ((0.445, 0.009, "duct"), (0.470, 0.006, "accent")):
        end = 0.0 if r > 0.008 else -0.03
        pipe(p, ((-0.85, y, z + 0.018), (end, y, z + 0.018), (end, 0.60, z + 0.018), (LAB[0] + 0.005, 0.60, z + 0.018)), r, 5, strip, (0.1, 0.4) if strip == "duct" else (0.4, 0.8))
    for x in (-0.80, -0.44, -0.07):
        crate(p, x - 0.006, 0.430, x + 0.006, 0.482, z, z + 0.011, "concrete", "concrete")
    for k, (x, y) in enumerate(((-0.86, 0.10), (-0.71, 0.075), (-0.50, 0.075), (-0.25, 0.10), (-0.10, 0.075), (0.10, 0.085), (0.12, 0.655), (0.22, 0.655))):
        roof_vent(p, x, y, z, 0.017, 0.040, ("cowl", "box", "fan")[k % 3], 0)
    crate(p, -0.005, 0.625, 0.055, 0.680, z, z + 0.062, "concrete", "roof")  # stairs
    upright(p, (0.008, 0.622), (0.040, 0.622), z, z + 0.052, ("docks", 36 / 1024, 683 / 1024, (0.2, 0.88)))


def laboratory(p):
    """Three clean room storeys: curtain wall in front, ribbon windows, exhaust ducts up the side to scrubbers and stacks."""
    L, (x0, y0, x1, y1, top) = p.level, LAB
    o, n = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (3, 3, 2)[L]
    crate(p, x0, y0, x1, y1, DEEP, FOOT, "concrete")
    step = (top - FOOT) / n
    for k in range(n):
        z = FOOT + k * step
        ribbon(p, o[0], o[1], z, z + step, 9, k * 7 + 6, GLASS)
        for i, panes in ((1, 9), (2, 6), (3, 9)):
            ribbon(p, o[i], o[(i + 1) % 4], z, z + step, panes, k * 7 + i * 3)
    roof_edge(p, x0, y0, x1, y1, top, 0.030, "accent")
    if L == 0:
        for k in range(7):  # fins before the glass
            x = x0 + 0.006 + (x1 - x0 - 0.012) * k / 6
            crate(p, x - 0.005, y0 - 0.014, x + 0.005, y0, 0.0, top, ("white", 0.01, 0.03, (0.80, 0.95)), skip="b")
        for k in (1, 2):
            z = FOOT + k * step
            crate(p, x0, y0 - 0.006, x1, y0, z - 0.008, z + 0.008, PALE, PALE, "b", under=PALE)
    z = top + (0.002 if L == 0 else 0.030)
    # Scrubbers with their stacks; the tallest gives the model its height.
    for k, (y, high) in enumerate(((0.17, 0.760), (0.31, 0.760), (0.45, 0.660))):
        x, r = 0.775, 0.034
        if L == 2:
            if k != 1:
                crate(p, x - 0.016, y - 0.016, x + 0.016, y + 0.016, z, high, PALE, dark(p))
            continue
        s = (8, 5)[L]
        lathe(p, x, y, [(r, z), (r, z + 0.100), (0.014, z + 0.135), (0.014, high)], s, "white", 0.1, 0.01, (0.80, 0.95), cap=dark(p)[0])
        if L == 0:
            for h in (0.022, 0.076):
                lathe(p, x, y, [(r + 0.003, z + h), (r + 0.003, z + h + 0.010)], s, "accent", 0.1, 0.02, (0.5, 0.8))
            lathe(p, x, y, [(0.014, high - 0.045), (0.0165, high - 0.043), (0.0165, high - 0.022), (0.014, high - 0.020)], s, "accent", 0.1, 0.02, (0.5, 0.8))
            pipe(p, ((x1 + 0.022, y, 0.03), (x1 + 0.022, y, top + 0.055), (x + r - 0.004, y, top + 0.055)), 0.017, 6, "duct", (0.1, 0.45))
            crate(p, x1, y - 0.006, x1 + 0.012, y + 0.006, 0.20, 0.21, "accent", "accent", "l")
    if L == 0:
        for h in (0.60, 0.70):
            rod(p, (0.775, 0.17, h), (0.775, 0.31, h), 0.008, "accent")
        rod(p, (0.775, 0.31, 0.60), (0.775, 0.45, 0.60), 0.008, "accent")
    # Plant room with fans, an air unit, a gangway.
    a, b, c, d, high = 0.500, 0.390, 0.670, 0.650, z + 0.075
    crate(p, a, b, c, d, z, high, ("louvre", 0.3, 0), "concrete")
    if L == 2:
        return
    for y in (0.455, 0.585):
        fan(p, 0.585, y, high, 0.050, 0.022, 10 if L == 0 else 6, 1)
    if L:
        return air_unit(p, 0.585, 0.200, z, 90, 0.15, 1)
    air_unit(p, 0.525, 0.200, z, 90, 0.17, 1)
    air_unit(p, 0.640, 0.200, z, 90, 0.17, 2)
    for x in (0.525, 0.640):
        crate(p, x - 0.018, 0.284, x + 0.018, 0.391, z + 0.008, z + 0.046, "duct", "duct", "fb")
    crate(p, 0.700, 0.545, 0.830, 0.655, z, z + 0.055, cell("machines", 13, 16), "roof")
    roof_vent(p, 0.735, 0.600, z + 0.055, 0.016, 0.040, "cowl", 0)
    roof_vent(p, 0.795, 0.600, z + 0.055, 0.016, 0.034, "box", 0)
    rail(p, (a, b + 0.004, high), (c, b + 0.004, high), 4)


def offices(p):
    """Administration: three storeys with ledges, a glazed stair hall, entrance with canopy, solar panels on the roof."""
    L, (x0, y0, x1, y1, top) = p.level, ADMIN
    o, n = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (3, 3, 2)[L]
    step = (top - FOOT) / n
    crate(p, x0, y0, x1, y1, DEEP, FOOT, "concrete")
    for k in range(n):
        z = FOOT + k * step
        for i, panes in ((0, 12), (2, 12), (3, 5)):
            ribbon(p, o[i], o[(i + 1) % 4], z, z + step, panes, k * 5 + i * 4 + 13)
        ribbon(p, (x1, STAIR[3]), (x1, y1), z, z + step, 1, 7, PANEL)  # beside the stair hall
        if L == 0:  # sun shades
            for a, b, skip in ((y0 - 0.016, y0, "b"), (y1, y1 + 0.016, "f")):
                h = z + step * 0.76
                crate(p, x0, a, x1, b, h, h + 0.007, PALE, PALE, skip, under=PALE)
    roof_edge(p, x0, y0, x1, y1, top, 0.022, "accent", 2)
    a, b, c, d, high = STAIR
    crate(p, a, b, c, d, DEEP, FOOT, "concrete")
    o = [(a, b), (c, b), (c, d), (a, d)]
    for k in range(n + 1 if L < 2 else 2):
        s = (high - FOOT) / (n + 1 if L < 2 else 2)
        z = FOOT + k * s
        for i, panes in enumerate((3, 5, 3, 5)):
            ribbon(p, o[i], o[(i + 1) % 4], z, z + s, panes, 6 + i * 2 + k, GLASS)
    crate(p, a - 0.010, b - 0.010, c + 0.010, d + 0.010, high, high + 0.016, PALE, "concrete", under="concrete" if L == 0 else None)
    if L == 2:
        return
    z = top + (0.002 if L == 0 else 0.022)
    rows, count = ((-0.365, -0.305, -0.245), 4) if L == 0 else ((-0.345, -0.265), 1)
    wide = 0.36 / count
    for y in rows:  # solar panels, facing the front
        for k in range(count):
            u, v = -0.215 + k * wide, -0.215 + (k + 1) * wide - 0.008
            p.quad([(u, y - 0.022, z + 0.006), (v, y - 0.022, z + 0.006), (v, y + 0.018, z + 0.030), (u, y + 0.018, z + 0.030)], *(SOLAR if L == 0 else ("white", 0.5, 0.25, GLASS)))
            p.quad([(v, y + 0.019, z), (u, y + 0.019, z), (u, y + 0.018, z + 0.030), (v, y + 0.018, z + 0.030)], *PALE)
    # Entrance.
    m = 0.03
    if L == 0:
        upright(p, (m - 0.085, y0 - 0.004), (m + 0.085, y0 - 0.004), 0.004, 0.094, ("entrance", 204 / 1024, 26 / 1024, (0.08, 1)))
        slab(p, m - 0.10, y0 - 0.050, m + 0.10, y0 - 0.001, 0.010, "concrete")
        for x in (m - 0.095, m + 0.095):
            rod(p, (x, y0 - 0.068, 0.0), (x, y0 - 0.068, 0.102), 0.010, "concrete")
    crate(p, m - 0.12, y0 - 0.080, m + 0.12, y0, 0.100, 0.114, "accent", "concrete", "b", under=PALE)
    if L:
        return
    crate(p, 0.180, -0.300, 0.270, -0.215, z, z + 0.055, "concrete", "roof")
    air_unit(p, 0.225, -0.365, z, 0, 0.09, 3)
    # Board without letters on the stair hall, a mast beside it.
    zz = high + 0.016
    crate(p, a + 0.012, b + 0.020, c - 0.012, b + 0.032, zz + 0.012, zz + 0.062, ("accent", 0.1, 0.52, (0.3, 0.9)), PALE, under=PALE)
    for x in (a + 0.025, c - 0.025):
        rod(p, (x, b + 0.026, zz), (x, b + 0.026, zz + 0.014), 0.009, "accent")
    rod(p, (0.36, -0.275, zz), (0.36, -0.275, zz + 0.110), 0.008, "accent")


# ---------------------------------------------------------------- grounds

def gases(p):
    """Nitrogen tanks, evaporators and cooling units on a slab behind a fence."""
    L = p.level
    x0, y0, x1, y1 = 0.545, -0.350, 0.895, -0.055
    slab(p, x0, y0, x1, y1, LAWN, "concrete")
    for x, y, r, high in ((0.615, -0.135, 0.040, 0.300), (0.725, -0.135, 0.040, 0.300), (0.825, -0.130, 0.032, 0.215))[:3 if L < 2 else 2]:
        s, foot = (8, 6, 4)[L], 0.030 if L == 0 else 0.0
        lathe(p, x, y, [(r * 0.7, 0.0), (r * 0.7, foot - 0.008), (r, foot), (r, high), (r * 0.62, high + r * 0.42), (0, high + r * 0.55)] if L == 0 else [(r, foot), (r, high), (0, high + r * 0.5)],
              s, "white", 0.2, 0.01, (0.80, 0.95))
        if L == 0:
            lathe(p, x, y, [(r + 0.0015, high * 0.62), (r + 0.0015, high * 0.74)], s, "accent", 0.1, 0.02, (0.4, 0.9))
    if L == 2:
        return
    if L == 0:
        pipe(p, ((0.615, -0.150, 0.03), (0.615, -0.205, 0.03), (0.825, -0.205, 0.03), (0.825, -0.150, 0.03)), 0.006, 4, "duct", (0.1, 0.4))
        for k in range(3):  # evaporators
            x = 0.600 + k * 0.040
            crate(p, x - 0.012, -0.285, x + 0.012, -0.235, LAWN, 0.115, cell("machines", 6, 16), PALE)
        fence(p, ((x0 + 0.005, y1), (x0 + 0.005, y0 + 0.005), (x1 - 0.005, y0 + 0.005), (x1 - 0.005, y1)), 0.046)
    for x in (0.770, 0.850):
        crate(p, x - 0.030, -0.310, x + 0.030, -0.235, LAWN, 0.066, cell("machines", 5, 16), "duct")
        if L == 0:
            fan(p, x, -0.272, 0.066, 0.027, 0.012, 8, 2)


LAWNS = ((-0.900, -0.885, -0.430, -0.515), (-0.130, -0.885, 0.345, -0.535), (-0.225, -0.165, 0.290, -0.020))
TREES = ((-0.830, -0.815, 0.070, 2), (-0.680, -0.810, 0.060, 2), (-0.530, -0.825, 0.064, 2), (-0.825, -0.600, 0.066, 2), (-0.655, -0.590, 0.054, 1), (-0.500, -0.575, 0.060, 2),
         (0.285, -0.815, 0.062, 2), (0.275, -0.605, 0.052, 1), (-0.070, -0.600, 0.056, 2), (0.190, -0.092, 0.052, 2))
CARS = "1 0 9 . 11 3 14 20 5 ; 24 . 10 12 . 1 16 6 . ; 7 . . 26 9 . . 0 31"


def grounds(p):
    """Asphalt, lawns, pond, trees, car park, gate."""
    L = p.level
    crate(p, -0.910, -0.910, 0.910, HALL[1] + 0.03, DEEP if L else -0.03, 0.002, "concrete", "roof")
    for box in LAWNS:
        slab(p, *box, LAWN, GREEN)
    for x, y, size, crowns in TREES if L == 0 else TREES if L == 1 else TREES[:8:2] + TREES[1:8:6]:
        tree(p, x, y, size, crowns)
    if L == 2:
        return
    # Pond with a rim of stone.
    pond = [(0.085 + 0.125 * c * (1 + 0.12 * math.sin(3 * a)), -0.705 + 0.080 * s) for a, c, s in ((a, math.cos(a), math.sin(a)) for a in (2 * math.pi * k / 12 for k in range(12)))]
    if L == 0:
        rim = [(0.085 + (x - 0.085) * 1.10, -0.705 + (y + 0.705) * 1.14) for x, y in pond]
        for k in range(12):
            n = (k + 1) % 12
            skinned(p, [(*rim[k], LAWN + 0.001), (*rim[n], LAWN + 0.001), (*pond[n], LAWN + 0.005), (*pond[k], LAWN + 0.005)], PALE)
    p.face([(*q, LAWN + 0.005) for q in pond], [p.sheet.uv("white", 0.300 + 0.013 * (1 + (x - 0.085) / 0.15), 0.54 - (y + 0.705) * 1.3) for x, y in pond])
    # Car park.
    x0, pitch = 0.420, 0.054
    for row, (line, y, turn) in enumerate(zip(CARS.split(";"), (-0.830, -0.650, -0.548), (180, 0, 180))):
        for k, car_ in enumerate(line.split()):
            if car_ != "." and (L == 0 or (k + row) % 4):
                car(p, x0 + pitch * k, y, int(car_), turn, 0.002)
        for k in range(10 if L == 0 else 0):
            x = x0 + pitch * (k - 0.5)
            p.quad([(x - 0.003, y - 0.048, LINE), (x + 0.003, y - 0.048, LINE), (x + 0.003, y + 0.048, LINE), (x - 0.003, y + 0.048, LINE)], *PALE)
    for x, kind in ((-0.8025, 0), (-0.5725, 1)):
        lorry(p, x, -0.145, 0, kind, 0.23, cab=4)
    if L:
        return
    lorry(p, -0.330, -0.660, 180, 0, 0.21, cab=4)
    for x in (-0.86, -0.745, -0.63, -0.515, -0.40):  # bays of the loading yard
        p.quad([(x - 0.004, -0.30, LINE), (x + 0.004, -0.30, LINE), (x + 0.004, -0.04, LINE), (x - 0.004, -0.04, LINE)], *PALE)
    for box in ((0.375, -0.892, 0.895, -0.876), (-0.895, -0.505, -0.440, -0.490), (0.350, -0.870, 0.366, -0.480)):
        hedge(p, *box)
    crate(p, -0.105, -0.800, -0.045, -0.660, 0.0, 0.018, "concrete")  # flowers in rows
    p.quad([(-0.045, -0.800, 0.018), (-0.045, -0.660, 0.018), (-0.105, -0.660, 0.018), (-0.105, -0.800, 0.018)], "goods", 0.125, 0.5, (0.1, 0.85))
    crate(p, -0.257, -0.500, -0.233, -0.476, 0.0, 0.020, "concrete", ("goods", 0.03, 0.53, (0.1, 0.8)))
    fence(p, ((-0.905, -0.480), (-0.905, -0.900), (-0.420, -0.900)), 0.040)
    fence(p, ((-0.135, -0.900), (0.905, -0.900), (0.905, -0.440)), 0.040)
    for k, x in enumerate((-0.010, 0.060, 0.130)):  # plain flags
        rod(p, (x, -0.560, 0.0), (x, -0.560, 0.260), 0.0075, "concrete")
        skin = (("lorry", 0.02, 0.578, (0.2, 0.6)), ("lorry", 0.03, 0.885, (0.3, 0.7)), ("accent", 0.03, 0.02, (0.4, 0.9)))[k]
        a, b, c, d = (x + 0.004, -0.560, 0.215), (x + 0.058, -0.572, 0.208), (x + 0.058, -0.572, 0.248), (x + 0.004, -0.560, 0.256)
        skinned(p, [a, b, c, d], skin)
        skinned(p, [tuple(np.array(q) + (0, 0.003, 0)) for q in (b, a, d, c)], skin)
    # Gate house, barriers, sign without letters.
    a, b, c, d = -0.235, -0.875, -0.155, -0.775
    crate(p, a, b, c, d, 0.0, 0.074, ("white", 3 / 24, 6 / 24, (0.05, 0.98)))
    crate(p, a - 0.014, b - 0.012, c + 0.014, d + 0.012, 0.074, 0.086, "accent", "concrete", under=PALE)
    crate(p, a - 0.020, -0.838, a - 0.006, -0.824, 0.0, 0.042, "accent", "accent")
    crate(p, -0.415, -0.834, a - 0.010, -0.828, 0.030, 0.039, ("hazard", 0.25, 0), ("hazard", 0.25, 0))
    crate(p, -0.560, -0.700, -0.450, -0.686, 0.026, 0.088, ("accent", 0.1, 0.52, (0.3, 0.9)), PALE, under=PALE)
    for x in (-0.545, -0.465):
        crate(p, x - 0.006, -0.698, x + 0.006, -0.688, 0.0, 0.027, "concrete")
    # Bicycles beside the stair hall.
    u, v, y = 0.425, 0.535, -0.255
    upright(p, (u, y), (v, y), 0.0, 0.046, cell("front", 5, 8, rows=(0.14, 1)))
    upright(p, (v, y + 0.003), (u, y + 0.003), 0.0, 0.046, "accent")
    crate(p, u, y - 0.046, v + 0.004, y + 0.006, 0.048, 0.057, "accent", "concrete", under=PALE)
    for x in (u + 0.010, v - 0.006):
        rod(p, (x, y - 0.038, 0.0), (x, y - 0.038, 0.049), 0.009, "concrete")
    for x, y, s in ((-0.415, -0.400, -1), (0.375, -0.740, 1)):  # lamps
        rod(p, (x, y, 0.0), (x, y, 0.140), 0.009, "concrete")
        crate(p, min(x, x + 0.036 * s), y - 0.006, max(x, x + 0.036 * s), y + 0.006, 0.138, 0.145, PALE, PALE, under=("dock", 0.03, 0.115, (0.1, 0.13)))


def build(sheet, level):
    """Clean industry of 1960 to today: low production hall, clean room block, administration, gas tanks, car park and lawns."""
    p = Part(sheet, level)
    for piece in (hall, hall_roof, laboratory, offices, gases, grounds):
        piece(p)
    if level < 2:
        bridge(p, (HALL[2], 0.33), (LAB[0], 0.33), 0.070, 0.115, 0.205, 3, (0.5,))
        bridge(p, (0.03, ADMIN[3] + 0.002), (0.03, HALL[1]), 0.070, 0.115, 0.205, 5, (0.5,))
    objects = p.done()
    soften(p, objects[0])
    return objects, None
