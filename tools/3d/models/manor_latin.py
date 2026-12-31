"""The model manor_latin, built by tools/3d/villages.py, which also paints its texture."""
from villages import *
from models.manor_africa import sheeting
from models.village_latin_mid import bougainvillea, pot
from models.village_latin_poor import agave
from models.village_latin_rich import arches

OUTER = -0.620, -0.360, 0.240, 0.420  # outer walls of the four ranges round the court
RANGE, WALK = 0.150, 0.060  # depth of a range, and of the walk along the court
EAVE, RIDGE, INNER = 0.090, 0.132, 0.070  # heights of the one roof over both
TRIM = ("concrete", 0.05, 0.2, (0.05, 0.4))


def inside(d):
    """OUTER moved inwards by d, as corners from the front left, anticlockwise."""
    x0, y0, x1, y1 = OUTER
    return [(x0 + d, y0 + d), (x1 - d, y0 + d), (x1 - d, y1 - d), (x0 + d, y1 - d)]


# ---------------------------------------------------------------- the house

def ring_roof(p):
    """Tile roof over the four ranges; its inner slope runs on over the walk. 16 triangles without the caps."""
    lip = 0.014 if p.level < 2 else 0
    pitch = (RIDGE - EAVE) / (RANGE / 2)
    out, top, low = inside(-lip), inside(RANGE / 2), inside(RANGE + WALK + lip * 0.4)
    for k in range(4):
        j = (k + 1) % 4
        cover = "tile" if k != 3 else "oldtile"  # one range was roofed later
        sheeting(p, [(*out[k], EAVE - pitch * lip), (*out[j], EAVE - pitch * lip), (*top[j], RIDGE), (*top[k], RIDGE)], cover)
        sheeting(p, [(*low[j], INNER), (*low[k], INNER), (*top[k], RIDGE), (*top[j], RIDGE)], cover)
        if p.level == 0:
            rod(p, (*top[k], RIDGE), (*top[j], RIDGE), 0.0065, "tile")
            rod(p, (*out[k], EAVE - pitch * lip), (*top[k], RIDGE), 0.0060, "tile")


def ranges(p):
    L, base = p.level, 0.0 if p.level == 0 else -0.03
    if L == 0:
        crate(p, *OUTER, DEEP, 0.0, "concrete")
    walls(p, OUTER, base, EAVE, "hacienda")
    ring_roof(p)
    (a, b), _, (c, d), _ = inside(RANGE)
    x0, y0, x1, y1 = OUTER
    if L == 0:  # the rooms behind the arches
        for box, skip in (((a, y0, c, b), "frl"), ((a, d, c, y1), "rbl"), ((x0, b, a, d), "fbl"), ((c, b, x1, d), "frb")):
            walls(p, box, 0.0, INNER + 0.030, "orange", skip=skip)
            side = next(s for s in "frbl" if s not in skip)
            for f, k in ((0.25, 6), (0.75, 13)):
                door(p, box, side, f, k, 0.048, 0.052)
    ring = inside(RANGE + WALK)
    for k in range(4):
        q, r = ring[k], ring[(k + 1) % 4]
        arches(p, r, q, 0.0 if L < 2 else -0.03, INNER + 0.001, 5 if k % 2 == 0 else 4, "hacienda", steps=3)
        if L == 0:
            o = inside(RANGE)
            s, t = o[k], o[(k + 1) % 4]
            skinned(p, [(*s, 0.008), (*t, 0.008), (*r, 0.008), (*q, 0.008)], ("tile", 0.3, 0.5 + 0.1 * k, (0.1, 0.6)))
            upright(p, r, q, -0.02, 0.008, TRIM)
    # Portal along the front, between the gatehouse and the corner.
    u0, u1, v = -0.110, x1, y0 - 0.062
    arches(p, (u0, v), (u1, v), 0.0, 0.066, 5, "hacienda", steps=3)
    sheeting(p, [(u0 - 0.004, v - 0.010, 0.063), (u1 + 0.010, v - 0.010, 0.063), (u1 + 0.010, y0, 0.084), (u0 - 0.004, y0, 0.084)], "tile", True)
    if L < 2:
        arches(p, (u1, v), (u1, y0), 0.0, 0.066, 1, "hacienda", steps=3)
        crate(p, u0, v - 0.012, u1 + 0.004, y0, -0.03, 0.006, "concrete", ("tile", 0.4, 0.5, (0.1, 0.6)), skip="b")
    for f in (0.30, 0.66):
        door(p, (u0, y0, u1, y1), "f", f, 6, 0.048, 0.054)
    picture(p, OUTER, "l", 0.22, 0.0, 0.080, 0.070, cell("wide", 7, 8))
    for f in (0.30, 0.70):
        door(p, OUTER, "b", f, 6, 0.048, 0.054)
    door(p, OUTER, "r", 0.60, 1, 0.048, 0.054)
    for x, y, high in ((-0.545, 0.250, 0.040), (0.165, 0.180, 0.044)):  # kitchen and hall
        stack(p, x, y, RIDGE - 0.030, RIDGE + high, "white", 0.013)


def gatehouse(p):
    """Two-storey gateway with a look-out room under a roof of its own."""
    box, high = (-0.275, -0.385, -0.110, -0.205), 0.172
    walls(p, box, 0.0 if p.level == 0 else -0.03, high, "hacienda", 2)
    hip_roof(p, box, high, high + 0.056, "tile", lip=0.018)
    picture(p, box, "f", 0.5, 0.0, 0.112, 0.082, cell("wide", 7, 8), 0.006)
    if p.level == 0:
        balcony(p, box, "f", 0.18, 0.82, 0.096, 0.024)
        window(p, box, "f", 0.5, 0.097, 11, 0.034, 0.052)
        for x in (box[0] - 0.004, box[2] - 0.006):  # quoins
            crate(p, x, box[1] - 0.004, x + 0.010, box[1] + 0.006, -0.03, high - 0.010, TRIM, skip="b")
        crate(p, box[0] - 0.004, box[1] - 0.005, box[2] + 0.004, box[1], 0.086, 0.091, TRIM, TRIM)


def chapel(p):
    """Small chapel at the corner: a plain front that rises over the roof in shoulders, and a bell in it."""
    L, x0, y0, x1, y1 = p.level, -0.810, -0.440, -0.630, -0.060
    house(p, (x0, y0, x1, y1), "yellow", "tile", turn=True, rise=0.42, high=0.128, blank="fb")
    m, y, h = (x0 + x1) / 2, y0 - 0.006, 0.007 if L < 2 else 0.0005
    steps = [(-0.03, 0.102), (0.140, 0.102), (0.170, 0.066), (0.206, 0.050), (0.222, 0.034)]
    steps = steps if L < 2 else [steps[0], steps[1], (0.245, 0.030)]
    strip, repeat, s, (t0, t1) = plain(p, "yellow", 0.20, 0.12)

    def spot(u, z):
        return p.sheet.uv(strip, s + repeat * (u + 0.102) / 0.204, t1 + (t0 - t1) * max(z, 0) / 0.23)

    for (z, u), (w, v) in zip(steps, steps[1:]):
        o = [(-u, z), (u, z), (v, w), (-v, w)]
        p.face([(m + a, y - h, b) for a, b in o], [spot(*q) for q in o])
        p.face([(m - a, y + h, b) for a, b in o], [spot(*q) for q in o])
        if L < 2:  # coping
            skinned(p, [(m + u, y - h, z), (m + u, y + h, z), (m + v, y + h, w), (m + v, y - h, w)], TRIM)
            skinned(p, [(m - u, y + h, z), (m - u, y - h, z), (m - v, y - h, w), (m - v, y + h, w)], TRIM)
    if L == 2:
        return
    z = steps[-1][0]
    for a, b in ((-0.034, -0.017), (0.017, 0.034)):
        crate(p, m + a, y - h, m + b, y + h, z, z + 0.036, plain(p, "yellow", 0.017, 0.036))
    skinned(p, [(m - 0.017, y - h, z), (m + 0.017, y - h, z), (m + 0.017, y + h, z), (m - 0.017, y + h, z)], TRIM)
    crate(p, m - 0.040, y - h - 0.003, m + 0.040, y + h + 0.003, z + 0.036, z + 0.042, TRIM, None if L == 0 else TRIM)
    if L == 0:
        gable_roof(p, (m - 0.040, y - h - 0.003, m + 0.040, y + h + 0.003), z + 0.042, z + 0.060, "tile", "yellow", True, 0.002)
        lathe(p, m, y, [(0.011, z + 0.010), (0.006, z + 0.026), (0, z + 0.030)], 6, "steel", 0.1)
        for u in (-0.090, 0.090):
            crate(p, m + u - 0.010, y - h - 0.004, m + u + 0.010, y - h, -0.03, 0.140, TRIM, TRIM, skip="b")
        crate(p, m - 0.030, y - h - 0.022, m + 0.030, y - h, -0.03, 0.006, "concrete", "concrete", skip="b")
    front = (m - 0.1, y - h, m + 0.1, y)
    picture(p, front, "f", 0.5, 0.0, 0.050, 0.074, cell("entries", 11, 16))
    picture(p, front, "f", 0.5, 0.122, 0.034, 0.034, cell("panes", 3, 16))


def court_(p):
    """Paved court with a fountain and orange trees."""
    (a, b), _, (c, d), _ = inside(RANGE + WALK)
    for v, w in ((b, (b + d) / 2), ((b + d) / 2, d)) if p.level < 2 else ((b, d),):
        covered(p, [(a, v, 0.002), (c, v, 0.002), (c, w, 0.002), (a, w, 0.002)], "terrace")
    x, y, L = (a + c) / 2, (b + d) / 2, p.level
    if L == 2:
        return
    n = 8 if L == 0 else 6
    lathe(p, x, y, [(0.042, -0.02), (0.042, 0.016)], n, "concrete", 0.3)
    lathe(p, x, y, [(0.042, 0.016), (0, 0.0155)], n, "coats", 0.05, 2.1 / 16)
    if L == 0:
        lathe(p, x, y, [(0.007, 0.010), (0.005, 0.030), (0.018, 0.036), (0, 0.040)], 6, "concrete", 0.1)
    for i, (u, v) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        q = x + u * 0.135, y + v * 0.105
        if L == 0:
            u, v = [(q[0] + s * 0.034, q[1] + w * 0.026, 0.004) for s, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))], ("garden", 0.98 / 8, 5.01 / 8)
            skinned(p, u, v)
        orange(p, *q, 0.034 + 0.003 * (i % 2))
    if L == 0:
        for k in range(3):
            pot(p, a + 0.088 + k * (c - a - 0.176) / 2, d - 0.012, 0.0, k)


# ---------------------------------------------------------------- trees

def ceiba(p, x, y, size, high):
    """Great shade tree: a wide crown in heaps on a stout trunk with buttresses."""
    L, turn, s = p.level, (x * 7 + y * 13) % 6.28, (x * 3 + y) % 1
    n = (9, 7, 5)[L]
    crown = [(size * 0.30, high * 0.46), (size, high * 0.62), (size * 0.74, high * 0.88), (0, high)]
    lathe(p, x, y, crown if L < 2 else [crown[0], crown[1], (0, high)], n, "leaves", 0.3, s, turn=turn)
    lathe(p, x, y, [(0.034, -0.03), (0.016, high * 0.22), (0.015, high * 0.56)] if L == 0 else [(0.024, -0.03), (0.016, high * 0.56)], (7, 4, 3)[L], "bark", 0.1)
    if L == 0:
        for k, (r, up) in enumerate(((0.62, 1.06), (0.54, 0.96))):
            a = turn + 2.6 * k
            lathe(p, x + size * 0.56 * math.cos(a), y + size * 0.56 * math.sin(a),
                  [(size * r * 0.5, high * (up - 0.44)), (size * r, high * (up - 0.26)), (size * r * 0.6, high * (up - 0.08)), (0, high * up)], 7, "leaves", 0.2, s + 0.3 * k, turn=a)


def orange(p, x, y, size):
    """Small clipped tree. 31 triangles, 15 at level 1."""
    if p.level == 2:
        return
    turn, s = x * 40 + y * 13, (x * 3.1 + y * 1.7) % 1
    if p.level == 0:
        rod(p, (x, y, -0.03), (x, y, size), 0.008, "bark")
    crown = [(size * 0.55, size * 0.55), (size, size * 1.15), (size * 0.70, size * 1.80), (0, size * 2.05)]
    lathe(p, x, y, crown if p.level == 0 else [(size * 0.6, -0.02), (size, size * 1.2), (0, size * 2.1)], 5, "leaves", 0.12, s, turn=turn)


def shade(p, x, y, size):
    """rural.tree that keeps a round crown at level 1 and is still there far away. 46 triangles, 31, 12."""
    if p.level == 0:
        return tree(p, x, y, size, 1)
    crown = [(size * 0.45, size * 0.55), (size * 0.96, size * 1.05), (size * 0.72, size * 1.70), (0, size * 2.15)]
    if p.level == 2:
        return lathe(p, x, y, [(size * 0.5, -0.03), crown[1], crown[3]], 4, "leaves", 0.1, (x + y) % 1, turn=x * 9)
    rod(p, (x, y, -0.03), (x, y, size * 0.8), 0.014, "bark")
    lathe(p, x, y, crown, 5, "leaves", 0.12, (x + y) % 1, turn=x * 9)


def royal(p, x, y, high, r=0.070):
    """Palm that is still there far away."""
    if p.level < 2:
        return palm_tree(p, x, y, high, r)
    rod(p, (x, y, -0.03), (x, y, high), 0.012, "bark")
    lathe(p, x, y, [(r * 0.8, high - 0.022), (0, high + 0.012)], 4, "palm", 0.1, turn=x * 9)


# ---------------------------------------------------------------- the farm

def stables(p):
    """Stables whose stalls are garages now."""
    box = (0.640, -0.080, 0.820, 0.480)
    house(p, box, "lime", "oldtile", turn=True, rise=0.34, high=0.078, blank="frbl", lip=0.016)
    for k, f in ((2, 0.10), (1, 0.30), (2, 0.50), (0, 0.70), (1, 0.90)):
        picture(p, box, "l", f, 0.0, 0.088, 0.066, cell("wide", k, 8))
    picture(p, box, "f", 0.5, 0.0, 0.080, 0.070, cell("wide", 1, 8))
    for f in (0.2, 0.5, 0.8):
        window(p, box, "r", f, 0.030, 7, 0.036, 0.030)
    if p.level == 0:
        window(p, box, "f", 0.5, 0.084, 15, 0.026, 0.028)
        pile(p, 0.590, 0.028, 0.632, 0.062, 0.022, 6)
    if p.level == 2:
        upright(p, (0.637, 0.460), (0.637, -0.060), 0.0, 0.066, ("wide", 2.98 / 8, 0.01 / 8))
    tractor(p, 0.590, 0.200, -90, 0)
    trailer(p, 0.500, 0.215, -86, "hay")
    pickup(p, 0.560, -0.030, -72, 3)


def works(p):
    """Mill for coffee or cane: a brick shed with a tin roof and a raised vent, its boiler house and chimney."""
    L, brick = p.level, ("plain", 0.9 / 16, 0.03 / 16)
    box = x0, y0, x1, y1 = -0.240, 0.680, 0.320, 0.900
    ridge = house(p, box, "brick", "tin", rise=0.36, high=0.118, blank="lr", lip=0.016)
    for f, k in ((0.22, 1), (0.72, 2)):
        picture(p, box, "f", f, 0.0, 0.092, 0.082, cell("wide", k, 8), 0.006)
    picture(p, box, "l", 0.5, 0.0, 0.092, 0.086, cell("wide", 1, 8), 0.006)
    if L < 2:
        m = (y0 + y1) / 2
        vent = x0 + 0.10, m - 0.026, x1 - 0.10, m + 0.026
        crate(p, *vent, ridge - 0.024, ridge + 0.012, ("doors", 0.10, 5.1 / 8, (0.1, 0.4)))
        gable_roof(p, vent, ridge + 0.012, ridge + 0.030, "rust", "planks", lip=0.008)
    if L < 2:
        leanto(p, (0.020, 0.610, 0.160, 0.680), "f", 0.066, 0.092, None, "rust", open=True)
    boiler = (0.320, 0.740, 0.420, 0.880)
    leanto(p, boiler, "r", 0.066, 0.094, "brick", "rust", blank="r")
    x, y, high = 0.465, 0.840, 0.390
    if L == 2:
        lathe(p, x, y, [(0.026, -0.03), (0.016, high)], 4, *brick, cap="steel")
    else:
        lathe(p, x, y, [(0.032, -0.03), (0.030, 0.060)], 8 if L == 0 else 6, *brick)
        cuts = (0.060, 0.170, 0.280, high) if L == 0 else (0.060, high)
        for a, b in zip(cuts, cuts[1:]):
            q, r = (0.024 - 0.010 * (z - 0.060) / (high - 0.060) for z in (a, b))
            lathe(p, x, y, [(q, a), (r, b)], 8 if L == 0 else 6, *brick, cap="coats" if b == high else None)
        if L == 0:
            lathe(p, x, y, [(0.030, 0.060), (0.024, 0.066)], 8, "concrete", 0.2)
            lathe(p, x, y, [(0.014, high - 0.022), (0.019, high - 0.018), (0.019, high - 0.006), (0.014, high - 0.004)], 8, *brick)
            pile(p, 0.028, 0.632, 0.082, 0.672, 0.032, 1)
            tank(p, 0.370, 0.700, -0.02, "steel", 0.020, 0.050)
    lorry(p, 0.330, 0.560, 74, 6, load=("goods", 0.98 / 16, 1.01 / 16))
    # Beans raked out to dry.
    if L == 0:
        crate(p, -0.566, 0.694, -0.300, 0.876, -0.02, 0.0045, "concrete", "concrete")
    for k in range(3) if L < 2 else ():
        a = -0.560 + 0.090 * k
        skinned(p, [(a + 0.074, 0.700, 0.005), (a + 0.074, 0.870, 0.005), (a, 0.870, 0.005), (a, 0.700, 0.005)], ("earth", 0.3, 0.2 * k) if k == 1 else ("garden", 0.98 / 8, 2.01 / 8))


def corral(p):
    """Field-stone pen with cattle, a trough and a loading ramp."""
    L = p.level
    pen = [(-1.100, 0.130), (-0.760, 0.090), (-0.720, 0.560), (-1.060, 0.620), (-1.100, 0.130)]
    court(p, pen, "stone", 0.034, [(1, 0.35, 0.070, cell("wide", 6, 8))] if L == 0 else (), wide=0.014)
    patch(p, [(-1.070, 0.150), (-0.780, 0.120), (-0.740, 0.540), (-1.040, 0.590)], "earth", 0.001, edge=False, far=True)
    herd(p, -1.040, 0.190, -0.800, 0.520, (7, 4, 0)[L], 1, 5)
    if L < 2:
        crate(p, -0.970, 0.545, -0.880, 0.565, -0.03, 0.014, "concrete", coat(10))
        leanto(p, (-0.900, 0.110, -0.780, 0.170), "b", 0.046, 0.060, None, "rust", open=True)


def cottage(p):
    """Foreman's house by the road, with its plot."""
    box = (-0.900, -0.800, -0.720, -0.690)
    house(p, box, "turquoise", "rust", rise=0.42, high=0.062, blank="l")
    veranda(p, (-0.900, -0.840, -0.720, -0.800), "f", 0.046, 0.058, "tin", 4, 0.006)
    door(p, box, "f", 0.5, 3, 0.040, 0.046)
    if p.level < 2:
        beds(p, (-0.900, -0.640, -0.720, -0.540), (3, 0, 1))
    if p.level == 0:
        laundry(p, (-0.690, -0.700), (-0.600, -0.780), seed=2)
        outhouse(p, -0.960, -0.640, 0, "planks", "rust")
        tank(p, -0.695, -0.720, -0.02, "blue", 0.014, 0.036)


def approach(p):
    """Gate on the road, palm avenue and forecourt."""
    L, m = p.level, -0.192
    patch(p, [(m - 0.052, -1.130), (m + 0.052, -1.130), (m + 0.052, -0.560), (m - 0.052, -0.560)], "earth", 0.001)
    patch(p, [(-0.560, -0.480), (-0.420, -0.590), (0.080, -0.590), (0.330, -0.500), (0.420, -0.360), (0.420, -0.300), (-0.560, -0.350)], "earth", 0.002, far=True)
    patch(p, [(0.200, -0.340), (0.420, -0.340), (0.600, -0.100), (0.600, 0.460), (0.420, 0.640), (0.200, 0.640)], "earth", 0.003, far=True)
    patch(p, [(-0.600, 0.380), (0.440, 0.380), (0.500, 0.560), (0.440, 0.720), (-0.240, 0.910), (-0.580, 0.920), (-0.660, 0.640)], "earth", 0.004, far=True)
    for i, y in enumerate((-0.960, -0.800, -0.650) if L < 2 else (-0.920, -0.690)):
        for s in (-1, 1):
            royal(p, m + s * 0.100, y - 0.02 * s, 0.170 + 0.016 * ((i + (s > 0)) % 3), 0.066)
    # Gateway: two piers and a lintel under tiles.
    for s in (-1, 1):
        if L < 2:
            crate(p, m + s * 0.066 - 0.013, -1.052, m + s * 0.066 + 0.013, -1.026, -0.03, 0.090, plain(p, "yellow", 0.026, 0.09))
        u, v = sorted((m + s * 0.079, m + s * 0.330))
        court(p, [(u, -1.039), (v, -1.039)], "lime", 0.034, wide=0.012)
    if L < 2:
        beam = m - 0.082, -1.054, m + 0.082, -1.024
        crate(p, *beam, 0.090, 0.104, TRIM, under="wood")
        gable_roof(p, beam, 0.104, 0.124, "tile", "yellow", lip=0.005)
    pickup(p, 0.060, -0.505, 82, 7)
    car(p, -0.400, -0.500, -70, 2)
    if L == 0:
        for x, y in ((-0.560, -0.385), (-0.420, -0.383)):
            shrub(p, x, y, 0.013)
        for q in ((-0.440, -1.000), (0.030, -0.990), (-0.850, -0.480)):
            agave(p, *q, 0.030, 0.036)
        bougainvillea(p, 0.246, -0.200, 0.072, 0.030, 0.020)
        bougainvillea(p, -0.626, 0.120, 0.072, 0.034, 0.022)


def build(sheet, level):
    """Hacienda of Latin America, 1946 to about 2000: four low ranges round a court with arches, a chapel, and the farm it still runs."""
    p = Part(sheet, level)
    for piece in (approach, ranges, gatehouse, chapel, court_, stables, works, corral, cottage):
        piece(p)
    x, y, r, high = 0.420, 0.400, 0.052, 0.330
    if level == 2:  # thinner below than that of the family, which would stand here like a pillar
        lathe(p, x, y, [(0.022, -0.03), (0.018, high - 0.060)], 3, "steel", 0.1)
        lathe(p, x, y, [(r, high - 0.060), (r, high), (0, high + r * 0.5)], 5, "silo", 0.5)
    else:
        water_tower(p, x, y, high, r)
    if level == 1:  # two of its legs stand one behind the other as the camera sees them
        for s in (-1, 1):
            rod(p, (x + s * r, y - s * r, -0.03), (x + s * r * 0.8, y - s * r * 0.8, high - 0.060), 0.009, "steel")
    ceiba(p, 0.560, -0.520, 0.180, 0.290)
    for q in ((-0.460, 0.560, 0.080), (-0.980, -0.150, 0.088), (0.720, 0.640, 0.084)):
        shade(p, *q)
    for k in range(6):  # citrus
        orange(p, 0.840 + 0.120 * (k % 2) + 0.008 * (k % 3), -0.760 + 0.140 * (k // 2), 0.040 + 0.003 * (k * 5 % 4))
    return p.done()
