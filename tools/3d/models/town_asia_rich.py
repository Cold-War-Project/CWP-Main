"""The models town_asia_rich 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *
from models.town_asia_mid import cooler, pane, planter, pole
from models.village_asia_rich import SOFFIT, cloud_pine, corners

PALE = ("concrete", 0.25, 0.1, (0.1, 0.5))
WATER = ("coats", 0.030, 10.25 / 16, (0.2, 0.7))
LAWN = ("leaves", 0.35, 0.1)


# ---------------------------------------------------------------- pieces. at is a frame of facing(): u along the front, v inwards, w up

def flat(p, box, z, skin):
    skinned(p, corners(box, z), skin)


def bay_stack(p, at, u0, u1, z0, sh, n, k=2, out=0.024, wall="tilewhite", seed=0):
    """Bay windows one above the other over n storeys, k windows wide, with slanting cheeks."""
    strip, first, count, _ = p.sheet.walls[wall]
    c, top = out * 0.8, z0 + sh * n
    for j in range(n):
        z, y = z0 + sh * j, z0 + sh * (j + 1)
        s = (first + (j * 3 + seed) % (count - k + 1)) / 16
        skinned(p, [at(u0 + c, -out, z), at(u1 - c, -out, z), at(u1 - c, -out, y), at(u0 + c, -out, y)], (strip, k / 16, s))
        if p.level == 0:
            for a, b in (((u0, 0), (u0 + c, -out)), ((u1 - c, -out), (u1, 0))):
                skinned(p, [at(*a, z), at(*b, z), at(*b, y), at(*a, y)], (strip, 1 / 16, (first + (j + seed) % count) / 16))
    if p.level:
        for a, b in (((u0, 0), (u0 + c, -out)), ((u1 - c, -out), (u1, 0))):
            skinned(p, [at(*a, z0), at(*b, z0), at(*b, top), at(*a, top)], plain(p, "cement", out, sh))  # as dark as windows and tiles together
    skinned(p, [at(u0 + c, -out, top), at(u1 - c, -out, top), at(u1, 0, top), at(u0, 0, top)], PALE)
    if p.level == 0:
        skinned(p, [at(u0, 0, z0), at(u1, 0, z0), at(u1 - c, -out, z0), at(u0 + c, -out, z0)], SOFFIT)


def terrace(p, at, u0, u1, z, deep, skin, high=0.022, skip="b"):
    """Balcony behind a sheet of tinted glass or a tiled parapet, green from further away too."""
    if p.level == 2:
        return
    crate(p, u0, -deep, u1, 0, z - 0.005, z + high, skin, None, skip, at, SOFFIT if p.level == 0 else None)
    if p.level:
        return skinned(p, [at(u0, -deep, z + high), at(u1, -deep, z + high), at(u1, 0, z + high * 0.5), at(u0, 0, z + high * 0.5)], "concrete")
    skinned(p, [at(u0, -deep, z), at(u1, -deep, z), at(u1, 0, z), at(u0, 0, z)], ("concrete", 0.1, 0.1))
    d = 0.0015 - deep
    skinned(p, [at(u1, d, z), at(u0, d, z), at(u0, d, z + high), at(u1, d, z + high)], skin)
    for u, way in ((u0 + 0.0015, 1), (u1 - 0.0015, -1)):
        if ("l" if way > 0 else "r") not in skip:
            o = [at(u, -deep, z), at(u, 0, z), at(u, 0, z + high), at(u, -deep, z + high)]
            skinned(p, o if way > 0 else [o[1], o[0], o[3], o[2]], skin)


def fin(p, x0, y0, x1, y1, z0, z1, wall, skip=""):
    """Tiled pier; close up in lengths, or its tiles would be drawn out."""
    n = 5 if p.level == 0 else 1
    for k in range(n):
        a, b = (z0 + (z1 - z0) * f / n for f in (k, k + 1))
        crate(p, x0, y0, x1, y1, a, b, plain(p, wall, max(x1 - x0, y1 - y0), b - a), PALE if k == n - 1 else None, skip)


def pergola(p, box, z, high=0.036):
    """Slatted roof on four posts over a seat in a roof garden."""
    if p.level == 2:
        return
    x0, y0, x1, y1 = box
    if p.level == 0:
        for x in (x0 + 0.004, x1 - 0.004):
            for y in (y0 + 0.004, y1 - 0.004):
                rod(p, (x, y, z), (x, y, z + high), 0.007, "wood")
    slab(p, corners(box, z + high), ("wood", 0.12, 0.2))


def shop(p, box, f, wide_, skin, sign, high=0.050):
    """Shop window under a coloured board without a word on it."""
    picture(p, box, "f", f, 0.0, wide_, high, skin)
    if p.level == 0:
        at, a, _ = facing(box, "f")
        crate(p, a * f - wide_ / 2, -0.007, a * f + wide_ / 2, 0, high + 0.001, high + 0.013, coat(sign), coat(sign), "b", at, SOFFIT)


# ---------------------------------------------------------------- 01: apartment tower

def tower(p):
    """Ten storeys: a podium of dark stone with shops, a garage and a garden on its roof, a slim tower of rose tiles on it with
    white bay windows, glass balconies on both sides of a red pier that ends above the roof, and a second garden up there."""
    L, sh, n, low = p.level, 0.049, 9, 0.075
    foot = 0.0 if L == 0 else -0.03
    patch(p, [(-0.425, -0.425), (0.425, -0.425), (0.425, 0.425), (-0.425, 0.425)], "concrete")
    base, body = (-0.420, -0.320, 0.420, 0.390), (-0.320, -0.265, 0.060, 0.005)
    top = low + sh * n
    # Podium.
    if L == 0:
        crate(p, *base, DEEP, 0.0, "concrete")
    walls(p, base, foot, low, "greybrick", blank="frbl")
    flat_top(p, base, low, "greybrick", "screed", 0.012)
    for k, (skin, sign) in enumerate(((cell("wide", 4, 8), 9), (cell("wide", 3, 8), 14), (cell("entries", 8, 16), 6), (cell("wide", 3, 8), 3), (cell("wide", 4, 8), 2))):
        shop(p, base, 0.085 + k * 0.158, 0.118 if k != 2 else 0.070, skin, sign)
    picture(p, base, "f", 0.905, 0.0, 0.110, 0.054, cell("doors", 7, 8))
    front, a, _ = facing(base, "f")
    if L < 2:  # canopy over the pavement
        crate(p, 0.010, -0.040, 0.690, 0, 0.066, 0.071, PALE, PALE, "b", front, SOFFIT if L == 0 else None)
    for side in "rlb":
        for f in (0.2, 0.5, 0.8):
            picture(p, base, side, f, 0.030, 0.090, 0.026, cell("panes", 14, 16))
    # Tower.
    wall = "tilepink"
    for side, m in zip("frbl", (6, 4, 6, 4)):
        at, a, _ = facing(body, side)
        for j in range(n):
            pane(p, at, 0, a, 0, low + sh * j, low + sh * (j + 1), wall, m, j * 3)
    flat_top(p, body, top, wall, "screed", 0.012)
    at, a, _ = facing(body, "f")
    bay_stack(p, at, 0.004, 0.123, low, sh, n)
    bay_stack(p, at, a - 0.123, a - 0.004, low, sh, n, seed=2)
    m = a / 2
    for j in range(1, n):
        terrace(p, at, 0.127, m - 0.008, low + sh * j, 0.030, coat(14), skip="br")
        terrace(p, at, m + 0.008, a - 0.127, low + sh * j, 0.030, coat(14), skip="bl")
    x = body[0] + m
    fin(p, x - 0.008, body[1] - 0.042, x + 0.008, body[1] + 0.02, low, top + 0.034, "redbrick")
    if L < 2:
        for side, seed in (("r", 1), ("l", 4)):
            out, b, _ = facing(body, side)
            bay_stack(p, out, 0.062, b - 0.062, low, sh, n, seed=seed)
    back, a, _ = facing(body, "b")
    if L < 2:  # kitchens: tiled balconies up the middle, washing and air conditioners beside them
        for j in range(1, n):
            z = low + sh * j
            terrace(p, back, 0.128, a - 0.128, z, 0.022, plain(p, "tilewhite", 0.13, 0.027))
            cooler(p, back, 0.070, z + 0.002)
            cooler(p, back, a - 0.070, z + 0.002)
            if j % 3 == 1 and L == 0:
                pole(p, back, 0.110 if j % 2 else a - 0.110, z + 0.040, j)
    # Garden on the roof of the tower, round the stair head.
    x0, y0, x1, y1 = body
    head = (x0 + 0.150, y0 + 0.140, x0 + 0.260, y0 + 0.240)
    crate(p, *head, top, top + 0.038, plain(p, "tilewhite", 0.13, 0.038), PALE)
    if L < 2:
        flat(p, (x0 + 0.015, y0 + 0.030, x0 + 0.135, y1 - 0.030), top + 0.002, LAWN)
        plan = lambda u, v, w: (u, v, w)
        for u0, u1 in ((x0 + 0.012, x0 + 0.190), (x0 + 0.230, x1 - 0.012)):
            planter(p, plan, u0, u1, y0 + 0.010, top, 0.024)
    pergola(p, (x1 - 0.110, y0 + 0.036, x1 - 0.020, y0 + 0.126), top)
    if L == 0:
        tank(p, x1 - 0.050, y1 - 0.045, top, "steel", 0.022, 0.032)
    picture(p, head, "f", 0.5, top, 0.034, 0.032, cell("entries", 8, 16))
    # Garden on the podium: lawn, pool, trees.
    flat(p, (0.115, -0.290, 0.400, -0.110), low + 0.002, LAWN)
    pool = (0.150, -0.070, 0.370, 0.040)
    if L < 2:
        crate(p, pool[0] - 0.012, pool[1] - 0.012, pool[2] + 0.012, pool[3] + 0.012, low, low + 0.005, PALE, PALE)
    flat(p, pool, low + 0.006, WATER)
    flat(p, (-0.400, 0.230, 0.400, 0.370), low + 0.002, LAWN)
    skinned(p, [(-0.350, -0.290, low + 0.002), (-0.350, 0.190, low + 0.002), (-0.405, 0.190, low + 0.002), (-0.405, -0.290, low + 0.002)], LAWN)
    raised(p, tree, 0.170, -0.240, low, 0.050, 1)
    raised(p, tree, 0.350, -0.180, low, 0.056, 2)
    raised(p, tree, -0.340, 0.300, low, 0.056, 3)
    raised(p, tree, -0.100, 0.310, low, 0.048, 4)
    pergola(p, (0.180, 0.110, 0.360, 0.200), low, 0.040)
    if L == 0:
        raised(p, tree, 0.330, 0.310, low, 0.050, 5)
        for k in range(2):  # loungers
            crate(p, 0.160 + k * 0.055, 0.062, 0.182 + k * 0.055, 0.092, low, low + 0.007, ("cloth", 0.06, 0.02), cell("cloth", (0, 8)[k], 16))
    # The street.
    car(p, 0.330, -0.385, 90, 6)
    if L == 0:
        car(p, -0.180, -0.395, 90, 7)
        tree(p, -0.360, -0.400, 0.036, 6)


def raised(p, piece, x, y, z, *args):
    """A piece that stands on the ground by itself, set on a roof."""
    k = len(p.verts)
    piece(p, x, y, *args)
    p.verts[k:] = [(a, b, max(c, 0) + z) for a, b, c in p.verts[k:]]


# ---------------------------------------------------------------- 02: villa and block

def villa(p):
    """House of the 1950s: two storeys under green glazed tiles, a wing of three with a half-round stair front, a terrace over the
    porch, in a garden with a pond behind a wall."""
    L, sh = p.level, 0.064
    foot = 0.0 if L == 0 else -0.03
    main, wing = (-0.390, 0.040, -0.050, 0.260), (-0.394, -0.090, -0.250, 0.110)
    for box in (main, wing) if L == 0 else ():
        crate(p, *box, DEEP, 0.0, "concrete")
    walls(p, main, foot, 2 * sh, "villa", 2)
    hip_roof(p, main, 2 * sh, 2 * sh + 0.070, "glazed", hip=0.8, lip=0.018)
    if L == 0:  # eaves board, soffit and ridge
        flat_down(p, grown_by(main, 0.018), 2 * sh - 0.013, ("wood", 0.3, 0.2))
        crate(p, -0.306, 0.145, -0.134, 0.155, 2 * sh + 0.062, 2 * sh + 0.076, PALE, PALE)
    walls(p, wing, foot, 3 * sh, "villa", 3, skip="" if L == 0 else "b")
    flat_top(p, wing, 3 * sh, "villa", "screed", 0.012)
    if L:
        walls(p, wing, 2 * sh, 3 * sh, "villa", 1, skip="frl")
    # Half-round stair front, a tall window in every facet.
    x, y, r, high = -0.320, wing[1], 0.052, 3 * sh + 0.026
    n = (6, 4, 3)[L]
    ring = [(x - r * math.cos(math.pi * k / n), y - r * math.sin(math.pi * k / n)) for k in range(n + 1)]
    for k, (a, b) in enumerate(zip(ring, ring[1:])):
        for j in range(3):
            z0, z1 = sh * j if j else foot, sh * (j + 1)
            skinned(p, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], sunk(("villa", 1 / 16, (k + j) % 8 / 16), z0, z1))
        skinned(p, [(*a, 3 * sh), (*b, 3 * sh), (*b, high), (*a, high)], plain(p, "villa", 0.03, 0.03))
        if L == 0:
            skinned(p, [(*a, DEEP), (*b, DEEP), (*b, 0), (*a, 0)], "concrete")
    p.face([(*q, high) for q in ring], [p.sheet.uv("concrete", 0.3 + q[0] * 0.2, 0.5 + q[1]) for q in ring])
    upright(p, ring[-1], ring[0], 3 * sh, high, plain(p, "villa", 0.1, 0.03))
    if L < 2:
        pergola(p, (-0.375, -0.050, -0.265, 0.060), 3 * sh, 0.038)
        # Porch with a terrace on it.
        porch = (-0.250, -0.030, -0.070, 0.040)
        crate(p, *porch, 0.060, 0.066, PALE, PALE, "bl", under=SOFFIT if L == 0 else None)
        for a, b in (((-0.250, -0.029), (-0.071, -0.029)), ((-0.071, -0.029), (-0.071, 0.040))):
            for c, d in ((a, b), (b, a)):
                upright(p, *beside(c, d, 0.0004), 0.066, 0.086, ("rail", math.dist(a, b) * 0.9, 0.0))
        for q in (-0.078, -0.165) if L == 0 else (-0.078,):
            crate(p, q - 0.006, -0.026, q + 0.006, -0.014, -0.03, 0.060, PALE)
    picture(p, main, "f", 0.63, 0.0, 0.060, 0.050, cell("wide", 3, 8))
    picture(p, main, "f", 0.63, sh, 0.044, 0.048, cell("entries", 12, 16), 0.005)
    # Garden.
    court(p, [(-0.435, 0.320), (-0.435, -0.410), (0.030, -0.410)], "ochre", 0.040, ((1, 0.80, 0.086, cell("wide", 6, 8)), (1, 0.63, 0.026, cell("entries", 4, 16))))
    court(p, [(0.050, 0.320), (-0.435, 0.320)], "ochre", 0.040)
    patch(p, [(-0.425, -0.395), (-0.105, -0.395), (-0.105, -0.120), (-0.425, -0.120)], "leaves", 0.003, edge=False, far=True)
    if L < 2:
        pond = [(-0.200 + 0.052 * math.cos(q), -0.215 + 0.038 * math.sin(q)) for q in (math.tau * k / 7 for k in range(7))]
        p.face([(*q, 0.006) for q in pond], [p.sheet.uv("coats", 10.5 / 16 + (q[0] + 0.2) * 0.2, 0.5 + q[1] + 0.215) for q in pond])
    cloud_pine(p, -0.330, -0.250, 0.052, 20)
    tree(p, -0.385, -0.345, 0.060, 1)
    tree(p, -0.175, -0.335, 0.050, 3)
    car(p, -0.055, -0.240, 0, 9)
    if L == 0:
        shrub(p, -0.250, -0.240, 0.018)
        shrub(p, -0.150, -0.150, 0.020)
        tree(p, -0.010, 0.270, 0.045, 2)


def grown_by(box, d):
    return box[0] - d, box[1] - d, box[2] + d, box[3] + d


def flat_down(p, box, z, skin):
    skinned(p, corners(box, z)[::-1], skin)


def glass_block(p):
    """Six storeys of brown tiles, cut open to the street by a front of glass in a pale frame; terraces look down on the
    villa's garden, the top flat stands back behind its own."""
    L, sh, low, n = p.level, 0.056, 0.066, 4
    box, wall = (0.080, -0.330, 0.420, 0.340), "redbrick"
    x0, y0, x1, y1 = box
    top, foot = low + sh * n, 0.0 if L == 0 else -0.03
    if L == 0:
        crate(p, *box, DEEP, 0.0, "concrete")
    # Ground floor of dark stone: glass hall, shop, garage.
    walls(p, box, foot, low, "greybrick", blank="frbl")
    for side, m in zip("rbl", (7, 4, 7)):
        at, a, _ = facing(box, side)
        for j in range(n):
            pane(p, at, 0, a, 0, low + sh * j, low + sh * (j + 1), wall, m, j * 3)
    # The glass: tall sliding panes; far away the windows of the tiled wall without most of the wall.
    at, a, _ = facing(box, "f")
    for j in range(n):
        z = low + sh * j
        if L == 2:
            skinned(p, [at(0, 0, z), at(a, 0, z), at(a, 0, z + sh), at(0, 0, z + sh)], ("tiled", 5 / 16, (j * 2 % 4) / 16, (0.20, 0.76)))
            continue
        m = 5 - 2 * L
        for k in range(m):
            u, v = a * k / m, a * (k + 1) / m
            skinned(p, [at(u, 0, z), at(v, 0, z), at(v, 0, z + sh), at(u, 0, z + sh)], ("entries", 0.86 / 16, 8.07 / 16, (0.12, 0.96)))
    flat_top(p, box, top, wall, "screed", 0.014)
    if L < 2:
        for u0, u1 in ((0, 0.018), (a - 0.018, a)):
            crate(p, u0, -0.032, u1, 0, low - 0.006, top + 0.014, plain(p, "tilewhite", 0.03, 0.06), PALE, "b", at, PALE)
        for j in range(n + 1):
            z = low + sh * j
            deep = 0.032 if j in (0, n) else 0.020
            crate(p, 0.018, -deep, a - 0.018, 0, z - 0.006, z + (0.004 if j < n else 0.014), PALE, PALE, "brl", at, SOFFIT if L == 0 else None)
        crate(p, a * 0.60, -0.024, a * 0.60 + 0.014, 0, low, top, plain(p, "redbrick", 0.03, 0.06), None, "b", at)
    for f, w, skin in ((0.20, 0.110, cell("wide", 3, 8)), (0.52, 0.060, cell("entries", 8, 16)), (0.82, 0.104, cell("doors", 3, 8))):
        picture(p, box, "f", f, 0.0, w, 0.052, skin)
    # Terraces towards the garden, tiled bay windows on the street side.
    out, b, _ = facing(box, "l")
    for j in range(n):
        z = low + sh * j
        for u0, u1 in ((b * 3 / 7 + 0.006, b - 0.010), (0.010, b * 2 / 7 - 0.006)) if L == 0 else ((b * 3 / 7, b - 0.010),):
            terrace(p, out, u0, u1, z + 0.004, 0.028, coat(14))
            if L == 0:
                planter(p, out, u0 + 0.020, u0 + 0.090, -0.025, z + 0.004, 0.029)
    side, b, _ = facing(box, "r")
    if L < 2:
        for k in (1, 4):
            bay_stack(p, side, b * k / 7 + 0.002, b * (k + 2) / 7 - 0.002, low, sh, n, seed=k)
    back, c, _ = facing(box, "b")
    for j in range(n):
        for k in (1, 3):
            cooler(p, back, c * k / 4, low + sh * j + 0.004)
    # Top flat with a roof that stands out, garden before it.
    flat_ = (x0 + 0.040, y0 + 0.290, x1 - 0.030, y1 - 0.050)
    roof = top + 0.052
    for s, m in zip("frbl", (4, 4, 4, 4)):
        at_, d, _ = facing(flat_, s)
        skinned(p, [at_(0, 0, top), at_(d, 0, top), at_(d, 0, roof), at_(0, 0, roof)], ("tiled", m / 16, 1 / 16, (0.16, 0.80)))
    e = 0.022 if L < 2 else 0
    crate(p, *grown_by(flat_, e), roof, roof + 0.007, PALE, "concrete", under=SOFFIT if L == 0 else None)
    crate(p, x0 + 0.180, y0 + 0.400, x0 + 0.280, y0 + 0.520, roof + 0.007, roof + 0.044, plain(p, wall, 0.1, 0.037), PALE)
    flat(p, (x0 + 0.020, y0 + 0.020, x1 - 0.020, y0 + 0.150), top + 0.003, LAWN)
    if L < 2:
        plan = lambda u, v, w: (u, v, w)
        planter(p, plan, x0 + 0.014, x1 - 0.014, y0 + 0.012, top, 0.026)
        raised(p, tree, x0 + 0.070, y0 + 0.080, top, 0.036, 2)
        pergola(p, (x0 + 0.180, y0 + 0.160, x0 + 0.310, y0 + 0.250), top)
    if L == 0:
        raised(p, tree, x1 - 0.060, y0 + 0.085, top, 0.030, 4)
        solar(p, x0 + 0.110, y0 + 0.400, roof + 0.007)
        aerial(p, x0 + 0.200, y0 + 0.420, roof + 0.044, 0.040)


def villa_and_block(p):
    patch(p, [(-0.425, -0.425), (0.425, -0.425), (0.425, 0.425), (-0.425, 0.425)], "concrete")
    villa(p)
    glass_block(p)
    car(p, 0.340, -0.395, 90, 6)
    if p.level == 0:
        car(p, 0.180, 0.385, 90, 10)


def build(variant):
    """Homes of the rich in an East or Southeast Asian city: the tower with everything in it, or the villa and its new neighbour."""
    def one(sheet, level):
        p = Part(sheet, level)
        (tower, villa_and_block)[variant - 1](p)
        return p.done()
    return one
