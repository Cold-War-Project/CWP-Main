"""The model manor_africa, built by tools/3d/villages.py, which also paints its texture."""
from villages import *

MAIN, WING = (-0.420, -0.020, 0.100, 0.240), (0.100, -0.060, 0.320, 0.260)
HIGH, PITCH, DEPTH = 0.080, 0.62, 0.075  # a storey, the rise of the roofs, the depth of the veranda
LOW, TOP, FLOOR = 0.061, 0.077, 0.012  # veranda: eaves, where its roof meets the wall, floor
DOOR = -0.160
WHITE = ("concrete", 0.03, 0.2, (0.05, 0.4))


# ---------------------------------------------------------------- roofs

def sheeting(p, o, cover, under=False, start=None):
    """Roof slope of three or four corners, bottom left first. The ribs run straight up it whatever its outline, and are as wide on
    a narrow veranda as on the great roof. start: place on the strip, else by chance."""
    long = math.dist(o[0], o[1])
    side = [(b - a) / long for a, b in zip(o[0], o[1])]
    foot = [sum((c - a) * s for a, c, s in zip(o[0], q, side)) for q in o]
    rise = [math.dist(q, [a + s * f for a, s in zip(o[0], side)]) for q, f in zip(o, foot)]
    strip, lo, hi = p.sheet.covers[cover]
    dense = min(0.38, (hi - lo) * 0.98 / (max(foot) - min(foot)))
    s = lo + (abs(o[0][0] * 3.7 + o[0][1] * 5.3) % 1) * (hi - lo - dense * (max(foot) - min(foot))) - dense * min(foot)
    s = s if start is None else start - dense * min(foot)
    p.face(o, [p.sheet.uv(strip, s + dense * f, 1 - min(r / max(0.14, max(rise)), 1)) for f, r in zip(foot, rise)])
    if under and p.level == 0:
        skin = p.sheet.uv("wood", 0.1, 0.2), p.sheet.uv("wood", 0.1 + long * 0.4, 0.2), p.sheet.uv("wood", 0.1 + long * 0.4, 0.9), p.sheet.uv("wood", 0.1, 0.9)
        p.face([(q[0], q[1], q[2] - 0.001) for q in o[::-1]], skin[:len(o)][::-1])


def hipped(p, box, eave, cover, turn=False, lip=0.014, into=None):
    """Hipped roof with capped ridges. into: how far past the box its far end runs, straight, into a higher house; returns the ridge."""
    at, long, deep = _frame(box, turn)
    lip = 0 if p.level == 2 else lip
    m, low = deep / 2, eave - PITCH * lip
    top = low + PITCH * (m + lip)
    a, b, end = m, long - m if into is None else long + into, long + lip if into is None else long + into
    sheeting(p, [at(-lip, -lip, low), at(end, -lip, low), at(b, m, top), at(a, m, top)], cover)
    sheeting(p, [at(end, deep + lip, low), at(-lip, deep + lip, low), at(a, m, top), at(b, m, top)], cover)
    sheeting(p, [at(-lip, deep + lip, low), at(-lip, -lip, low), at(a, m, top)], cover, start=0.87)  # where the strip is red with rust
    caps = [(at(a, m, top), at(b, m, top)), (at(-lip, -lip, low), at(a, m, top)), (at(-lip, deep + lip, low), at(a, m, top))]
    if into is None:
        sheeting(p, [at(end, -lip, low), at(end, deep + lip, low), at(b, m, top)], cover)
        caps += [(at(end, -lip, low), at(b, m, top)), (at(end, deep + lip, low), at(b, m, top))]
    if p.level < 2:
        for q, r in caps:
            rod(p, q, r, 0.0055, "silo")
    return top


def _frame(box, turn):
    x0, y0, x1, y1 = box
    if turn:
        return (lambda u, v, w: (x1 - v, y0 + u, w)), y1 - y0, x1 - x0
    return (lambda u, v, w: (x0 + u, y0 + v, w)), x1 - x0, y1 - y0


# ---------------------------------------------------------------- the house

def post(p, x, y, z0, z1, w=0.0045):
    if p.level == 0:
        crate(p, x - w, y - w, x + w, y + w, z0, z1, WHITE)
    else:
        rod(p, (x, y, z0), (x, y, z1), 0.009, "concrete")


def balusters(p, a, b, z):
    """Balustrade seen from both sides."""
    for u, v in (beside(a, b, 0.001), beside(b, a, 0.001)):
        upright(p, u, v, z, z + 0.022, ("rail", math.dist(a, b) * 0.9, 0.0))


def homestead(p):
    """One storey under a great hipped roof, a veranda round three sides, and across its end a later wing of two storeys with a balcony."""
    L, base = p.level, 0.0 if p.level == 0 else -0.03
    if L == 0:
        for box, skip in ((MAIN, "r"), (WING, "")):
            crate(p, *box, DEEP, 0.0, "concrete", skip=skip)
    walls(p, MAIN, base, HIGH, "colonial", skip="r")
    walls(p, WING, base, 2 * HIGH, "colonial", 2, blank="l")
    ridge = hipped(p, MAIN, HIGH, "rust", into=0.040)
    top = hipped(p, WING, 2 * HIGH, "rust", True)
    x0, y0, x1, y1 = MAIN
    a, b = x0 - DEPTH, y0 - DEPTH
    # Veranda round the front and the left end; the back has a plain one.
    sheeting(p, [(a - 0.006, b - 0.006, LOW), (x1, b - 0.006, LOW), (x1, y0, TOP), (x0, y0, TOP)], "tin", True)
    sheeting(p, [(a - 0.006, y1, LOW), (a - 0.006, b - 0.006, LOW), (x0, y0, TOP), (x0, y1, TOP)], "tin", True)
    veranda(p, (x0, y1, x1, y1 + 0.055), "b", 0.056, TOP, "tin", 6, FLOOR)
    # Balcony and porch of the wing.
    u0, v0, u1, _ = WING
    v = v0 - 0.055
    balcony(p, WING, "f", 0.0, 1.0, HIGH, 0.055)
    sheeting(p, [(u0 - 0.008, v - 0.008, 0.136), (u1 + 0.008, v - 0.008, 0.136), (u1 + 0.008, v0, 0.151), (u0 - 0.008, v0, 0.151)], "tin", True)
    door(p, MAIN, "f", (DOOR - x0) / (x1 - x0), 7, 0.052, 0.058)
    picture(p, WING, "b", 0.5, 0.0, 0.048, 0.056, cell("entries", 0, 16))
    picture(p, MAIN, "b", 0.5, 0.0, 0.048, 0.056, cell("entries", 13, 16))
    for f in (0.86, 0.10):  # over the roof of the old house
        picture(p, WING, "l", f, 0.106, 0.026, 0.038, cell("panes", 0, 16))
    stack(p, -0.270, 0.110, ridge - 0.035, ridge + 0.034, "redbrick", 0.014)
    stack(p, 0.210, 0.170, top - 0.035, top + 0.034, "redbrick", 0.013)
    if L == 2:
        return
    foot = DEEP if L == 0 else -0.03
    crate(p, a, b, x1, y0, foot, FLOOR, "concrete", "concrete", skip="b")
    crate(p, a, y0, x0, y1, foot, FLOOR, "concrete", "concrete", skip="fr")
    crate(p, u0, v, u1, v0, foot, FLOOR, "concrete", "concrete", skip="b")
    n, m = (9, 5) if L == 0 else (5, 3)
    for k in range(n):
        post(p, a + 0.006 + (x1 - a - 0.012) * k / (n - 1), b + 0.005, FLOOR, LOW + 0.001)
    for k in range(1, m):
        post(p, a + 0.006, b + (y1 - b - 0.006) * k / (m - 1), FLOOR, LOW + 0.001)
    for k in range(4 - L):
        post(p, u0 + 0.006 + (u1 - u0 - 0.012) * k / (3 - L), v - 0.004, FLOOR, 0.136)
    balusters(p, (a, b), (DOOR - 0.042, b), FLOOR)
    balusters(p, (DOOR + 0.042, b), (x1, b), FLOOR)
    balusters(p, (a, y1), (a, b), FLOOR)
    # Gable over the steps.
    porch = DOOR - 0.042, b - 0.040, DOOR + 0.042, y0 - 0.006
    gable_roof(p, porch, 0.063, 0.096, "rust", "limewash", True, 0.008)
    for x in (porch[0] + 0.005, porch[2] - 0.005):
        post(p, x, porch[1] + 0.005, -0.03, 0.064, 0.0055)
    crate(p, porch[0], porch[1], porch[2], b, -0.03, 0.007, "concrete", "concrete", skip="b")
    # Kitchen, apart from the house for the smoke.
    kitchen = (-0.250, 0.365, -0.070, 0.470)
    house(p, kitchen, "limewash", "rust", rise=0.45, high=0.056, blank="lr", chimney=0.82)
    door(p, kitchen, "f", 0.5, 3, 0.048, 0.044)
    crate(p, -0.180, 0.290, -0.130, 0.358, 0.050, 0.053, "steel", cover_skin(p, "tin", 0.05, 0.05), under="wood" if L == 0 else None)
    if L == 0:
        aerial(p, 0.210, 0.090, top - 0.004, 0.065)
        for x in (-0.390, -0.310, -0.080, 0.020):  # chairs and a table on the veranda, pots at its foot
            crate(p, x - 0.008, -0.062, x + 0.008, -0.046, FLOOR, FLOOR + 0.012, "wood", "wood")
        for x in (-0.440, -0.330, -0.240, -0.075, 0.050):
            shrub(p, x, b - 0.018, 0.012)
        for x, y in ((0.340, 0.140), (0.336, 0.020)):
            shrub(p, x, y, 0.014)
        beds(p, (0.110, v - 0.030, 0.310, v - 0.012), (5,), turn=True)
        woodpile(p, (-0.300, 0.400, -0.254, 0.440), 0.026)
        for k in range(4):  # slabs from the kitchen to the yard
            crate(p, -0.050 + 0.030 * k, 0.400 + 0.006 * (k % 2), -0.030 + 0.030 * k, 0.420 + 0.006 * (k % 2), -0.02, 0.004, "concrete", "concrete")
        for x in (x0 - 0.02, x1 - 0.004):  # rain-water tanks at the corners of the back
            tank(p, x, y1 + 0.075, -0.02, "steel", 0.016, 0.055)


# ---------------------------------------------------------------- trees and vehicles

def acacia(p, x, y, size, high):
    """Umbrella thorn: a flat crown on a leaning, forked trunk. 73 triangles, 24 at level 1, 20 at level 2."""
    L, turn = p.level, (x * 7 + y * 13) % 6.28
    if L == 2:
        return lathe(p, x, y, [(size * 0.10, -0.03), (size * 0.10, high * 0.60), (size, high * 0.78), (0, high)], 4, "leaves", 0.2, turn=turn)
    n = 8 if L == 0 else 6
    s = (x * 3 + y) % 1
    crown = [(size * 0.12, high * 0.62), (size * 0.96, high * 0.78), (size * 0.70, high * 0.94), (0, high)]
    lathe(p, x, y, crown if L == 0 else crown[:2] + crown[3:], n, "leaves", 0.3, s, turn=turn)
    rod(p, (x + 0.012, y, -0.03), (x, y, high * 0.70), 0.013, "bark")
    if L == 0:
        c, d = size * 0.55 * math.cos(turn), size * 0.55 * math.sin(turn)
        lathe(p, x + c, y + d, [(size * 0.1, high * 0.78), (size * 0.56, high * 0.92), (0, high * 1.12)], 7, "leaves", 0.2, s + 0.4, turn=turn)
        rod(p, (x + 0.008, y, high * 0.25), (x + c, y + d, high * 0.84), 0.009, "bark")


def shade(p, x, y, size):
    """rural.tree that is still there far away: these stand taller than the house."""
    if p.level == 2:
        return lathe(p, x, y, [(size * 0.5, -0.03), (size * 0.94, size * 1.1), (0, size * 2.1)], 4, "leaves", 0.1, (x + y) % 1, turn=x * 9)
    tree(p, x, y, size, 1)


def rover(p, x, y, turn=0, k=1):
    """Square field car with a white roof and the spare wheel on its bonnet, nose to -y before the turn, 0.076 long."""
    if p.level == 2:
        return
    at, c, L = stand(x, y, turn), coat(k), p.level
    crate(p, -0.017, -0.038, 0.017, 0.038, 0.008 if L == 0 else -0.01, 0.027, c, c, at=at)
    crate(p, -0.016, -0.012, 0.016, 0.037, 0.027, 0.045, ("vehicles", 0.05, 5.1 / 16, (0.1, 0.9)), coat(7), at=at)
    if L:
        return
    crate(p, -0.017, -0.014, 0.017, 0.038, 0.043, 0.046, coat(7), at=at)
    crate(p, -0.0165, 0.012, 0.0165, 0.0375, 0.027, 0.034, c, at=at)
    crate(p, -0.007, -0.034, 0.007, -0.020, 0.027, 0.031, dark(p), dark(p), at=at)
    for s in (-1, 1):
        for v in (-0.024, 0.024):
            wheel(p, at, s * 0.018, v, 0.0095, 0.004)


# ---------------------------------------------------------------- the farm

def ground(p):
    """Drive, turning place before the steps, and the yard behind; between them the grass of the map."""
    patch(p, [(0.225, -1.120), (0.345, -1.120), (0.350, -0.420), (0.230, -0.380)], "earth", 0.001, far=True)
    patch(p, [(-0.330, -0.330), (-0.260, -0.440), (-0.080, -0.480), (0.300, -0.460), (0.440, -0.340), (0.440, -0.220), (0.120, -0.160), (-0.260, -0.170)],
          "earth", 0.002, far=True)
    patch(p, [(0.350, -0.300), (0.440, -0.330), (0.560, 0.080), (0.540, 0.300), (0.350, 0.300)], "earth", 0.003, far=True)
    patch(p, [(-0.040, 0.420), (0.350, 0.290), (0.550, 0.290), (0.600, 0.620), (0.420, 0.680), (-0.060, 0.640)], "earth", 0.004, far=True)


def garden_(p):
    L = p.level
    x, y = DOOR, -0.325
    if L < 2:  # round bed with a kerb
        lathe(p, x, y, [(0.074, -0.02), (0.074, 0.008)], 9 - 2 * L, "concrete", 0.3)
        lathe(p, x, y, [(0.074, 0.008), (0, 0.022)], 9 - 2 * L, "garden", 0.98 / 8, 5.01 / 8)
    palm_tree(p, x, y, 0.150, 0.078)
    for a, b in (((-0.560, -0.550), (-0.240, -0.590)), ((-0.200, -0.592), (0.170, -0.560)), ((-0.565, -0.220), (-0.570, -0.530))):
        hedge(p, a, b, 0.028, 0.022)
    for q in ((-0.300, -0.520), (0.080, -0.520)) if L == 0 else ():
        beds(p, (q[0] - 0.080, q[1] - 0.012, q[0] + 0.080, q[1] + 0.012), (5,), turn=True)
    for x, y in ((-0.500, -0.500), (-0.420, -0.525), (-0.140, -0.545), (-0.030, -0.535), (0.480, -0.300), (0.500, -0.400)) if L == 0 else ():
        shrub(p, x, y, 0.018 + 0.05 * (x * 7 % 0.1))
    if L < 2:  # gate to the road
        for s, x in ((-1, 0.205), (1, 0.365)):
            crate(p, x - 0.012, -1.072, x + 0.012, -1.048, -0.03, 0.052, WHITE, WHITE)
            u, v = sorted((x + s * 0.012, x + s * 0.100))
            court(p, [(u, -1.060), (v, -1.060)], "limewash", 0.030, wide=0.010)
    for i, y in enumerate((-0.950, -0.780, -0.610)):  # avenue
        shade(p, 0.165, y, 0.058 + 0.004 * (i % 2))
        shade(p, 0.415, y - 0.04, 0.062 - 0.004 * (i % 2))


def farmyard(p):
    """Brick store with a cart shed along it, workshop, generator house, staff row."""
    L = p.level
    barn = (0.680, 0.120, 0.920, 0.500)
    house(p, barn, "redbrick", "tin", turn=True, rise=0.42, high=0.105, blank="frbl", lip=0.014)
    for side, f, k in (("f", 0.5, 1), ("b", 0.5, 1), ("r", 0.5, 1)):
        picture(p, barn, side, f, 0.0, 0.088, 0.078, cell("wide", k, 8))
    window(p, barn, "f", 0.5, 0.118, 14, 0.036, 0.028)
    for f in (0.17, 0.83):
        window(p, barn, "r", f, 0.040, 7, 0.036, 0.032)
    lean = (0.585, 0.150, 0.680, 0.470)
    leanto(p, lean, "l", 0.068, 0.094, None, "rust", open=True)
    picture(p, barn, "l", 0.30, 0.0, 0.070, 0.062, cell("wide", 1, 8))
    pile(p, 0.615, 0.360, 0.670, 0.450, 0.034, 1)
    tractor(p, 0.630, 0.210, -90, 0)
    lorry(p, 0.475, 0.140, 6, 6, load=("goods", 0.98 / 16, 1.01 / 16))
    # Workshop, open to the yard.
    x0, y0, x1, y1 = shop = (-0.020, 0.690, 0.340, 0.850)
    open_shed(p, *shop, 0.092, 0.068, 4, cover_skin(p, "tin", 0.36, 0.16), "concrete")
    pickup(p, 0.205, 0.745, 180, 4)
    if L == 0:
        trailer(p, 0.115, 0.770, 0, "hay")
        for k in range(5):  # disc harrow beside the shed
            crate(p, -0.105 + 0.014 * k, 0.745, -0.102 + 0.014 * k, 0.767, -0.01, 0.018, "steel")
        rod(p, (-0.110, 0.756, 0.018), (-0.040, 0.756, 0.018), 0.006, "coats")
        rod(p, (-0.075, 0.756, 0.018), (-0.075, 0.700, 0.010), 0.005, "coats")
        crate(p, x1 - 0.075, y1 - 0.045, x1 - 0.015, y1 - 0.020, -0.03, 0.020, "wood", "wood")
        pile(p, x0 + 0.020, y1 - 0.060, x0 + 0.065, y1 - 0.020, 0.030, 7)
    # Generator house with its fuel, and the line to the house.
    gen = (0.440, 0.720, 0.550, 0.810)
    house(p, gen, "cement", "rust", rise=0.42, high=0.058, blank="frbl")
    door(p, gen, "f", 0.30, 15, 0.034, 0.046)
    picture(p, gen, "l", 0.5, 0.018, 0.040, 0.030, cell("panes", 14, 16))
    if L < 2:
        rod(p, (0.525, 0.790, 0.060), (0.525, 0.790, 0.115), 0.010, "steel")
        tank(p, 0.595, 0.765, 0.0, "drum", 0.018, 0.034, 0.030)
        poles = (0.405, 0.700, 0.120), (0.385, 0.420, 0.120)
        for x, y, z in poles:
            rod(p, (x, y, -0.03), (x, y, z), 0.007, "bark")
        if L == 0:
            ends = (*poles, (0.320, 0.200, 0.135))
            for a, b in zip(ends, ends[1:]):
                rod(p, (*a[:2], a[2] - 0.006), (*b[:2], b[2] - 0.006), 0.0024, "steel")
            for x, y, z in poles:
                rod(p, (x - 0.014, y, z - 0.006), (x + 0.014, y, z - 0.006), 0.004, "wood")
            pile(p, 0.560, 0.690, 0.620, 0.720, 0.026, 6)
    # Staff row.
    row = (-0.960, 0.600, -0.380, 0.690)
    house(p, row, "sandrender", "rust", rise=0.46, high=0.058, blank="lr")
    veranda(p, (row[0], 0.555, row[2], row[1]), "f", 0.043, 0.055, "tin", 7, 0.006)
    n = bays(p, row, "f", "sandrender")
    for k in range(1, n, 2):
        door(p, row, "f", k / n, (3, 2, 4)[k // 2 % 3], 0.030, 0.043)
    outhouse(p, -1.010, 0.760, 0, "cement", "rust")
    if L == 0:
        outhouse(p, -0.330, 0.790, 0, "cement", "rust")
        laundry(p, (-0.840, 0.480), (-0.660, 0.460), seed=2)
        laundry(p, (-0.520, 0.760), (-0.400, 0.790), seed=5)
        woodpile(p, (-0.460, 0.700, -0.400, 0.722), 0.028)
        beds(p, (-0.880, 0.760, -0.620, 0.860), (3, 0, 1), turn=True)


def water(p):
    """High tank between house and staff row, wind pump and trough in the cattle pen."""
    x, y, r, high = -0.690, 0.370, 0.050, 0.290
    water_tower(p, x, y, high, r)
    if p.level == 1:  # two of its legs stand one behind the other as the camera sees them
        for s in (-1, 1):
            rod(p, (x + s * r, y - s * r, -0.03), (x + s * r * 0.8, y - s * r * 0.8, high - 0.060), 0.009, "steel")
    windpump(p, -0.700, -0.080, 0.235)
    if p.level < 2:
        crate(p, -0.770, -0.200, -0.690, -0.180, -0.03, 0.014, "concrete", coat(10))
    pen = [(-1.080, -0.640), (-0.660, -0.700), (-0.640, -0.150), (-1.060, -0.120), (-1.080, -0.640)]
    fence(p, pen, 0.036, 0.14)
    if p.level == 1:  # posts, which carry the rail of fence()
        for a, b in zip(pen, pen[1:]):
            for q in (a, along(a, b, 0.5)):
                upright(p, (q[0] - 0.005, q[1]), (q[0] + 0.005, q[1]), -0.03, 0.034, "wood")
                upright(p, (q[0] + 0.005, q[1]), (q[0] - 0.005, q[1]), -0.03, 0.034, "wood")
    patch(p, [(-0.960, -0.440), (-0.840, -0.500), (-0.700, -0.420), (-0.680, -0.200), (-0.800, -0.160), (-0.950, -0.240)], "earth", 0.001)
    herd(p, -1.030, -0.610, -0.720, -0.380, (6, 3, 0)[p.level], 2, 4)
    herd(p, -1.000, -0.310, -0.740, -0.230, (3, 1, 0)[p.level], 0, 7)


def build(sheet, level):
    """Estate house south of the Sahara, 1946 to about 2000: a farmhouse of the colonial era with its verandas, and the farm behind it."""
    p = Part(sheet, level)
    ground(p)
    with grown(p, (-0.050, 0.100), f=1.12):  # high rooms, and the house should rule over its yard
        homestead(p)
    for piece in (garden_, farmyard, water):
        piece(p)
    acacia(p, -0.440, -0.840, 0.150, 0.210)
    acacia(p, 0.690, -0.190, 0.160, 0.230)
    acacia(p, -0.330, 0.930, 0.150, 0.220)
    shade(p, 0.170, 0.480, 0.082)
    shade(p, -0.880, 0.340, 0.078)
    shade(p, 0.800, 0.680, 0.090)
    if level < 2:
        beds(p, (0.560, -0.560, 0.920, -0.370), (0, 1, 3, 6, 4, 3))
    if level == 0:
        fence(p, [(0.535, -0.340), (0.535, -0.585), (0.945, -0.585), (0.945, -0.340)], 0.026)
    rover(p, 0.030, -0.290, 78)
    car(p, 0.425, -0.110, 14, 7)
    return p.done()
