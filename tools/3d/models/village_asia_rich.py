"""The models village_asia_rich 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *

PALE = ("concrete", 0.25, 0.1, (0.1, 0.5))
SOFFIT = ("concrete", 0.2, 0.3, (0.4, 0.9))


def grown_box(box, d):
    return box[0] - d, box[1] - d, box[2] + d, box[3] + d


def corners(box, z):
    x0, y0, x1, y1 = box
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]


def skirt(p, outer, low, inner, high, cover, sides="frbl", rows=(0.0, 1.0), board=True, under=""):
    """Slopes of tile from the box outer up to the box inner, mitred at the corners. board: a fascia below the eaves;
    under: sides whose underside can be looked at."""
    a, b = corners(outer, low), corners(inner, high)
    strip = p.sheet.covers[cover][0]
    for i, side in enumerate("frbl"):
        if side not in sides:
            continue
        j = (i + 1) % 4
        long, short, slope = math.dist(a[i], a[j]), math.dist(b[i], b[j]), math.dist(a[i], b[i]) * 0.75
        _, repeat, s = cover_skin(p, cover, long, slope / (rows[1] - rows[0]), i * 0.13)
        f = (1 - short / long) / 2
        p.face([a[i], a[j], b[j], b[i]], [p.sheet.uv(strip, *q) for q in ((s, rows[1]), (s + repeat, rows[1]), (s + repeat * (1 - f), rows[0]), (s + repeat * f, rows[0]))])
        if p.level == 0:
            if board:
                skinned(p, [(*a[i][:2], low - 0.004), (*a[j][:2], low - 0.004), a[j], a[i]], ("wood", 0.3, 0.1))
            if side in under:
                skinned(p, [(q[0], q[1], q[2] - 0.002) for q in (a[j], a[i], b[i], b[j])], ("wood", 0.3, 0.2))


def irimoya(p, box, eave, mid, ridge, cover, wall, lip=0.015, inset=0.27):
    """Hipped below, gabled above, under heavy pale ridges; the ridge runs along x."""
    x0, y0, x1, y1 = box
    L, m, d = p.level, (y0 + y1) / 2, (y1 - y0) * inset
    lip = lip if L < 2 else 0.008
    low, outer = eave - (mid - eave) / d * lip * 0.6, grown_box(box, lip)
    skirt(p, outer, low, grown_box(box, -d), mid, cover, rows=(0.45, 1.0))
    v = 0.009 if L < 2 else 0
    a, b = x0 + d - v, x1 - d + v
    covered(p, [(a, y0 + d, mid), (b, y0 + d, mid), (b, m, ridge), (a, m, ridge)], cover, (0.0, 0.6))
    covered(p, [(b, y1 - d, mid), (a, y1 - d, mid), (a, m, ridge), (b, m, ridge)], cover, (0.0, 0.6))
    triangle(p, [(x1 - d, y0 + d, mid), (x1 - d, y1 - d, mid), (x1 - d, m, ridge)], wall)
    triangle(p, [(x0 + d, y1 - d, mid), (x0 + d, y0 + d, mid), (x0 + d, m, ridge)], wall)
    if L == 2:
        return
    crate(p, a - 0.004, m - 0.005, b + 0.004, m + 0.005, ridge - 0.005, ridge + 0.008, PALE, PALE)
    if L == 0:
        for u, w in ((a, x0 + d), (x1 - d, b)):  # underside of the verges
            for c, e, z, t in ((y0 + d, m, mid, ridge), (m, y1 - d, ridge, mid)):
                skinned(p, [(u, e, t - 0.001), (w, e, t - 0.001), (w, c, z - 0.001), (u, c, z - 0.001)], ("wood", 0.05, 0.3))
        for q, r in zip(corners(outer, low), corners(grown_box(box, -d), mid)):
            rod(p, (*q[:2], low + 0.001), (*r[:2], mid + 0.002), 0.008, "concrete")


def minitruck(p, x, y, turn, k=10):
    """Small truck with its cab over the front wheels, nose to -y before the turn, 0.070 long."""
    if p.level == 2:
        return
    at, c, L = stand(x, y, turn), coat(k), p.level
    low, h = (0.006 if L == 0 else -0.01), 0.0155
    if L:
        crate(p, -h, -0.035, h, 0.035, low, 0.020, c, c, at=at)
    else:
        crate(p, -h, -0.035, h, -0.011, low, 0.020, c, at=at)
    foot, top = [(-h, -0.035), (h, -0.035), (h, -0.011), (-h, -0.011)], [(-0.013, -0.028), (0.013, -0.028), (0.013, -0.012), (-0.013, -0.012)]
    for i in range(4):
        j = (i + 1) % 4
        p.quad([at(*foot[i], 0.020), at(*foot[j], 0.020), at(*top[j], 0.036), at(*top[i], 0.036)], "vehicles", 0.05, 5.1 / 16, (0.15, 0.8))
    skinned(p, [at(*q, 0.036) for q in top], c)
    load = cell("goods", 4, 16)
    if L:
        return skinned(p, [at(-0.012, -0.006, 0.021), at(0.012, -0.006, 0.021), at(0.012, 0.032, 0.021), at(-0.012, 0.032, 0.021)], load)
    crate(p, -h, -0.009, h, 0.035, 0.010, 0.020, c, at=at, under=dark(p))
    skinned(p, [at(-h, -0.009, 0.014), at(h, -0.009, 0.014), at(h, 0.035, 0.014), at(-h, 0.035, 0.014)], coat(5))
    e = h - 0.001
    for u, v in (((e, 0.034), (e, -0.008)), ((-e, -0.008), (-e, 0.034)), ((-e, 0.034), (e, 0.034)), ((e, -0.008), (-e, -0.008))):  # inside of the boards
        skinned(p, [at(*u, 0.014), at(*v, 0.014), at(*v, 0.020), at(*u, 0.020)], c)
    crate(p, -0.011, 0.000, 0.009, 0.020, 0.014, 0.026, load, load, at=at)
    for s in (-1, 1):
        for v in (-0.024, 0.022):
            wheel(p, at, s * 0.0165, v, 0.0075, 0)


def moped(p, x, y, turn, k=0):
    """Step-through moped, nose to -y before the turn."""
    if p.level:
        return
    at, paint = stand(x, y, turn), coat(k)
    for v in (-0.013, 0.013):
        for s in (0.0012, -0.0012):
            wheel(p, at, s, v, 0.0065, 0)
    crate(p, -0.003, 0.001, 0.003, 0.018, 0.010, 0.017, paint, dark(p), at=at)
    crate(p, -0.002, -0.009, 0.002, 0.004, 0.006, 0.009, paint, dark(p), at=at)
    rod(p, at(-0.008, -0.009, 0.023), at(0.008, -0.009, 0.023), 0.003, "steel")
    crate(p, -0.004, -0.011, 0.004, -0.008, 0.007, 0.022, paint, paint, at=at)


def cloud_pine(p, x, y, size=0.05, turn=0):
    """Garden pine trained for years: flat pads of green on a bent trunk."""
    if p.level == 2:
        return
    L, at = p.level, stand(x, y, turn)
    if L == 0:
        pipe(p, [at(0, 0, -0.03), at(size * 0.25, 0, size * 0.9), at(-size * 0.1, 0, size * 1.9)], size * 0.07, 3, "bark")
    else:
        rod(p, at(0, 0, -0.03), at(0, 0, size * 1.7), size * 0.16, "bark")
    for u, v, w, r in ((0.55, 0.1, 0.85, 0.62), (-0.50, -0.1, 1.20, 0.58), (0.02, 0.05, 1.80, 0.60)):
        a, b, z = at(u * size, v * size, w * size)
        r *= size
        profile = [(r * 0.35, z - r * 0.12), (r, z + r * 0.12), (0, z + r * 0.75)] if L == 0 else [(r, z - r * 0.05), (0, z + r * 0.75)]
        lathe(p, a, b, profile, 6 if L == 0 else 5, "leaves", 0.12, u + 0.6, (0.1, 0.9), turn=u * 9)


def posts(p, places, z0, z1, w, skin):
    for x, y in places:
        crate(p, x - w, y - w, x + w, y + w, z0, z1, skin)


def annexe(p, box, high, blank):
    """Flat-roofed concrete outbuilding; its parapet is left out where nobody comes close enough to see it."""
    if p.level == 0:
        return block(p, box, "cement", cover="screed", high=high, blank=blank, parapet=0.011)
    walls(p, box, -0.03, high + 0.008, "cement", blank=blank)
    covered(p, corners(box, high + 0.008), "screed")
    return high + 0.008


def tiled_house(p):
    """Two storeys of concrete behind a tiled front: a loggia across it, green glazed eaves round the flat roof, and up there a stair
    head, water heater and tank. A walled yard with a roofed gate."""
    L, top = p.level, 2 * STOREY
    main, roof = (-0.190, -0.055, 0.080, 0.090), (-0.190, -0.098, 0.080, 0.090)
    foot = -0.03 if L else 0.0
    patch(p, [(-0.20, -0.246), (0.195, -0.246), (0.245, -0.10), (0.235, 0.13), (0.12, 0.225), (-0.16, 0.225), (-0.245, 0.12), (-0.25, -0.12)], "earth")
    if L < 2:
        walls(p, main, foot, top, "tilepink", 2)
        if L == 0:
            crate(p, *main, DEEP, 0.0, "concrete")
        crate(p, roof[0], roof[1], roof[2], main[1], DEEP if L == 0 else -0.03, 0.008, "concrete", "concrete", "b")
        balcony(p, main, "f", 0.0, 1.0, STOREY + 0.002, main[1] - roof[1])
        x0, x1, y = roof[0] + 0.004, roof[2] - 0.004, roof[1] + 0.004  # they stand proud of the railing
        posts(p, [(x0 + (x1 - x0) * k / 3, y) for k in range(4)], 0.008, top, 0.006 if L == 0 else 0.005, plain(p, "tilepink", 0.012, STOREY))
        if L == 0:
            skinned(p, [(roof[2], roof[1], top - 0.003), (roof[0], roof[1], top - 0.003), (roof[0], main[1], top - 0.003), (roof[2], main[1], top - 0.003)], SOFFIT)
    else:
        walls(p, roof, -0.03, top, "tilepink", 2)
    flat_top(p, roof, top, "tilepink", "screed", 0.016)
    skirt(p, grown_box(roof, 0.013), top - 0.006, grown_box(roof, 0.001), top + (0.012 if L < 2 else 0.0), "glazed", "frbl", (0.35, 1.0), False, "f" if L == 0 else "")
    door(p, main, "f", 1 / 3, 6, 0.040, 0.050)
    picture(p, main, "f", 2 / 3, STOREY + 0.003, 0.034, 0.046, cell("entries", 8, 16))
    # Stair head under its own little hipped roof.
    head = (0.005, 0.018, 0.070, 0.082)
    walls(p, head, top, top + 0.046, "tilepink", blank="frbl")
    hip_roof(p, head, top + 0.046, top + 0.072, "glazed", lip=0.010, hip=0.75)
    picture(p, head, "l", 0.5, top, 0.028, 0.040, cell("entries", 3, 16))
    window(p, head, "f", 0.5, top + 0.018, 6, 0.030, 0.018)
    solar(p, -0.145, 0.040, top, 0, 0.056)
    if L == 0:
        solar(p, -0.078, 0.040, top, 0, 0.056)
    tank(p, -0.026, 0.058, top, "steel", 0.016, 0.030, 0.014 if L == 0 else 0.0)
    dish(p, -0.165, -0.070, top, 20, 0.018)
    laundry(p, (-0.120, -0.045), (-0.010, -0.045), top, 0.034, 1)
    # Kitchen wing; its roof is the terrace on which grain is dried.
    wing = (0.080, -0.030, 0.190, 0.090)
    low = annexe(p, wing, 0.056, "b")
    door(p, wing, "f", 0.5, 5, 0.048 if L else 0.034, 0.046)
    patch(p, [(0.100, -0.012), (0.166, -0.012), (0.166, 0.040), (0.100, 0.040)], "thatch", low + 0.002, edge=False)
    stack(p, 0.165, 0.068, low - 0.005, low + 0.050, "tilepink", 0.009)
    if L == 0:
        for z in (0.030, 0.094):  # air conditioners
            crate(p, -0.200, 0.067, -0.190, 0.087, z - 0.006, z + 0.008, coat(5), coat(5), "r")
        tank(p, 0.170, 0.045, low, "blue", 0.010, 0.020)
    # The yard: concrete, a wall, the gate under green tiles.
    patch(p, [(-0.195, -0.228), (0.190, -0.228), (0.190, -0.090), (-0.195, -0.090)], "concrete", 0.003, edge=False)
    gate = (-0.105, -0.240, -0.025, -0.222)
    court(p, [(-0.200, -0.098), (-0.200, -0.232), (0.196, -0.232), (0.196, -0.030)], "cement", 0.034, wide=0.008 if L == 0 else 0.004)  # a thin wall leaves no notch at its corners
    if L < 2:
        crate(p, *gate, -0.04, 0.056, plain(p, "tilepink", 0.02, 0.056), f=cell("entries", 6, 16), b=cell("entries", 6, 16))
        gable_roof(p, gate, 0.056, 0.070, "glazed", "tilepink", lip=0.008)
        for x in (gate[0], gate[2]) if L == 0 else ():
            crate(p, x - 0.007, gate[1] - 0.003, x + 0.007, gate[3] + 0.003, -0.04, 0.060, plain(p, "tilepink", 0.014, 0.06), "concrete")
    car(p, 0.120, -0.150, 62, 9)
    moped(p, -0.150, -0.130, 60, 2)
    moped(p, -0.150, -0.152, 66, 0)
    if L == 0:
        shrub(p, -0.178, -0.205, 0.015)
        for x in (0.020, 0.045, 0.066):
            shrub(p, x, -0.108, 0.008)
    beds(p, (-0.150, 0.118, -0.010, 0.195), (0, 6, 4), turn=True)
    tree(p, 0.080, 0.155, 0.056, 2)
    tree(p, 0.225, 0.040, 0.040, 1)


def farmhouse(p):
    """A landed farmer's house, broad and low under two tiers of dark tile, with a veranda to its clipped garden, a white storehouse
    and a concrete garage."""
    L = p.level
    main, upper = (-0.160, -0.060, 0.120, 0.100), (-0.128, -0.028, 0.088, 0.068)
    first, second = 0.054, 0.118
    patch(p, [(-0.24, -0.245), (0.10, -0.265), (0.27, -0.225), (0.305, -0.04), (0.27, 0.10), (0.12, 0.205), (-0.14, 0.215), (-0.29, 0.08)], "earth")
    if L == 0:
        crate(p, *main, DEEP, 0.0, "concrete")
    walls(p, main, 0.0 if L == 0 else -0.03, first, "framed")
    skirt(p, grown_box(main, 0.030 if L < 2 else 0.012), first - 0.008, upper, 0.080 if L < 2 else second, "kawara", under="f")
    if L < 2:
        walls(p, upper, 0.080, second, "limewash", blank="frbl")
    irimoya(p, upper, second, second + 0.026, second + 0.076, "kawara", "limewash")
    for f in (0.2, 0.5, 0.8):
        window(p, upper, "f", f, 0.083, 9, 0.044, 0.022)
    # Veranda under the lower eaves, with glass doors to the garden.
    if L < 2:
        crate(p, -0.160, -0.086, 0.036, -0.060, DEEP if L == 0 else -0.03, 0.010, "wood", ("wood", 0.4, 0.1), "b")
        for f in (0.19, 0.51):
            picture(p, main, "f", f, 0.010, 0.084, 0.036, cell("wide", 3, 8))
        for k in range(4 if L == 0 else 0):
            x = -0.156 + 0.188 * k / 3
            rod(p, (x, -0.083, 0.010), (x, -0.083, first - 0.007), 0.007, "wood")
    # Entrance under a gable of its own.
    porch = (0.040, -0.112, 0.110, -0.050)
    if L < 2:
        house(p, porch, "framed", "kawara", turn=True, rise=0.50, high=0.054, blank="frbl", lip=0.012)
    door(p, porch, "f", 0.5, 8, 0.046, 0.044)
    if L == 0:
        crate(p, 0.071, -0.126, 0.079, -0.050, 0.086, 0.094, PALE, PALE)
        crate(p, 0.050, -0.128, 0.100, -0.112, -0.03, 0.005, "concrete", "concrete")
    # Storehouse: thick white walls, small windows, a dark foot.
    store = (-0.262, -0.020, -0.196, 0.085)
    ridge = house(p, store, "limewash", "kawara", turn=True, rise=0.50, high=0.082, blank="frbl", lip=0.010)
    if L < 2:
        crate(p, store[0] - 0.002, store[1] - 0.002, store[2] + 0.002, store[3] + 0.002, -0.03, 0.026, plain(p, "greybrick", 0.08, 0.03), skip="" if L == 0 else "r")
        picture(p, store, "f", 0.5, 0.0, 0.026, 0.040, cell("entries", 5, 16), 0.005)
        window(p, store, "f", 0.5, 0.060, 7, 0.022, 0.018)
        window(p, store, "l", 0.5, 0.050, 7, 0.022, 0.018)
    if L == 0:
        crate(p, -0.233, -0.032, -0.225, 0.097, ridge - 0.004, ridge + 0.005, PALE, PALE)
    # Garage for two, one door up on the family's car, and the small truck of the farm before it.
    garage = (0.158, -0.070, 0.284, 0.030)
    flat = annexe(p, garage, 0.056, "frbl")
    for f, k in ((0.26, 2), (0.74, 0)):
        picture(p, garage, "f", f, 0.0, 0.054, 0.044, cell("wide", k, 8))
    if L == 0:
        window(p, garage, "b", 0.5, 0.024, 6, 0.040, 0.020)
    patch(p, [(0.150, -0.222), (0.268, -0.205), (0.284, -0.070), (0.158, -0.070)], "concrete", 0.003, edge=False)
    minitruck(p, 0.244, -0.128, 8)
    # Garden: moss, a trained pine, clipped round bushes and stones, stepping stones to the door, all inside a hedge.
    patch(p, [(-0.250, -0.215), (0.030, -0.232), (0.036, -0.095), (-0.190, -0.095), (-0.258, -0.050)], "leaves", 0.003, edge=False)
    cloud_pine(p, -0.160, -0.160, 0.050, 20)
    for x, y, r in ((-0.065, -0.180, 0.024), (-0.215, -0.105, 0.020), (-0.085, -0.130, 0.018), (0.005, -0.120, 0.014))[:(4, 2, 0)[L]]:
        if L == 0:
            lathe(p, x, y, [(r, -0.01), (r * 0.95, r * 0.7), (r * 0.5, r * 1.3), (0, r * 1.45)], 5, "leaves", 0.1, x)
        else:
            lathe(p, x, y, [(r, -0.01), (r * 0.75, r * 1.1)], 4, "leaves", 0.1, x, turn=x * 30, cap="leaves")
    if L == 0:
        for x, y, r in ((-0.108, -0.172, 0.011), (-0.096, -0.185, 0.007)):
            lathe(p, x, y, [(r, -0.01), (r * 0.7, r * 0.9), (0, r * 1.2)], 5, "concrete", 0.05, x, turn=x * 90)
        for k in range(4):
            x, y = 0.078 + 0.008 * math.sin(k * 2), -0.150 - k * 0.026
            skinned(p, corners((x - 0.012, y - 0.008, x + 0.012, y + 0.008), 0.004), PALE)
    for a, b in (((-0.262, -0.225), (0.040, -0.243)), ((-0.272, -0.050), (-0.259, -0.232))):
        hedge(p, a, b, 0.026 if a[1] < -0.1 else 0.0265, 0.018)  # not quite level, as their tops cross at the corner
    # Behind: kitchen garden, trees, heater on the garage roof.
    beds(p, (-0.120, 0.140, 0.020, 0.195), (0, 7, 6)[:3 if L == 0 else 2], turn=True)
    tree(p, 0.150, 0.110, 0.060, 1)
    if L == 0:
        tree(p, -0.200, 0.140, 0.052, 3)
    solar(p, 0.222, -0.015, flat, 0, 0.056)
    aerial(p, 0.040, 0.020, second + 0.076, 0.045)


def build(variant):
    """Homes of families that have done well: a tiled concrete house of the 1980s, and an old landed farm kept up to date."""
    def one(sheet, level):
        p = Part(sheet, level)
        (tiled_house, farmhouse)[variant - 1](p)
        return p.done()
    return one
