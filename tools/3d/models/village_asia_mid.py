"""The models village_asia_mid 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *

LIME = ("concrete", 0.25, 0.1)


def fire_wall(p, x, y0, y1, eave, ridge, foot, w=0.012, wall="limewash", up=0.011, out=0.016):
    """Gable wall that rises above the tiles on both sides of it, with a coping: the mark of a row of separate homes."""
    if p.level == 2:
        return
    a, b, m, h = y0 - out, y1 + out, (y0 + y1) / 2, w / 2
    low = eave - (ridge - eave) / (m - y0) * out + up
    top, high = ridge + up, ridge + up - foot
    strip, repeat, s, (t0, t1) = plain(p, wall, b - a, STOREY)
    shape = [(a, foot), (b, foot), (b, low), (m, top), (a, low)]
    for u, way in ((x + h, 1), (x - h, -1)):
        o = [((u, y, z), p.sheet.uv(strip, s + repeat * (y - a) / (b - a), t1 + (t0 - t1) * (z - foot) / high)) for y, z in shape][::way]
        p.face([q for q, _ in o], [q for _, q in o])
    skinned(p, [(x - h, a, foot), (x + h, a, foot), (x + h, a, low), (x - h, a, low)], plain(p, wall, w, STOREY))
    skinned(p, [(x + h, b, foot), (x - h, b, foot), (x - h, b, low), (x + h, b, low)], plain(p, wall, w, STOREY))
    c = h + 0.002 if p.level == 0 else h
    skinned(p, [(x - c, a, low), (x + c, a, low), (x + c, m, top), (x - c, m, top)], LIME)
    skinned(p, [(x + c, b, low), (x - c, b, low), (x - c, m, top), (x + c, m, top)], LIME)


def walking_tractor(p, x, y, turn, k=0):
    """Two-wheeled tractor with its trailer, nose to -y before the turn, 0.10 long: the lorry of the village."""
    if p.level == 2:
        return
    at, L, paint = stand(x, y, turn), p.level, coat(k)
    z = 0.012 if L == 0 else -0.01
    crate(p, -0.017, 0.000, 0.017, 0.048, z, 0.028, coat(2), None if L == 0 else cell("goods", 1, 16), at=at)
    crate(p, -0.007, -0.048, 0.007, -0.022, 0.010 if L == 0 else -0.01, 0.024, paint, paint, at=at)
    if L:
        return rod(p, at(0, -0.024, 0.018), at(0, 0.002, 0.024), 0.006, "steel")
    skinned(p, [at(-0.017, 0.0, 0.020), at(0.017, 0.0, 0.020), at(0.017, 0.048, 0.020), at(-0.017, 0.048, 0.020)], cell("goods", 1, 16))
    for s, way in ((0.0165, 1), (-0.0165, -1)):  # inside of the boards
        o = [at(s, 0.048, 0.020), at(s, 0.0, 0.020), at(s, 0.0, 0.028), at(s, 0.048, 0.028)]
        skinned(p, o if way > 0 else [o[1], o[0], o[3], o[2]], coat(2))
    for s in (-1, 1):
        rod(p, at(s * 0.006, -0.026, 0.020), at(s * 0.009, 0.004, 0.030), 0.003, "steel")
        wheel(p, at, s * 0.013, -0.030, 0.010, 0.005)
        wheel(p, at, s * 0.019, 0.026, 0.008, 0)


def power_pole(p, x, y, high=0.165):
    """Concrete pole with its cross-arm: electric light has come to the village."""
    if p.level == 2:
        return
    rod(p, (x, y, -0.03), (x, y, high), 0.007, "concrete")
    rod(p, (x - 0.020, y, high - 0.014), (x + 0.020, y, high - 0.014), 0.005, "wood")
    if p.level == 0:
        crate(p, x - 0.006, y - 0.013, x + 0.006, y - 0.003, high - 0.055, high - 0.036, coat(5), coat(5), under=coat(5))


def bamboo(p, x, y, high=0.135):
    """Clump of bamboo, its tops leaning out."""
    if p.level == 2:
        return
    for k in range(5 if p.level == 0 else 2):
        a, h = k * 2.5 + 0.6, high * (1 - 0.13 * (k % 3))
        u, v = x + 0.017 * math.cos(a), y + 0.017 * math.sin(a)
        # A foot below -0.012 would be run on down by Part.deepen(), past the point where this narrow stem turns inside out.
        lathe(p, u, v, [(0.007, -0.011), (0.024, h * 0.68), (0, h)], 5 if p.level == 0 else 4, "leaves", 0.12, k * 0.12, (0.0, 0.7), turn=k)


def commune_row(p):
    """Two brick homes under one tiled roof between limewashed fire walls; a kitchen wing each, one with a flat roof to dry
    grain on, and the concrete yard between them."""
    L, eave = p.level, STOREY
    main, left, right = (-0.225, 0.000, 0.225, 0.125), (-0.221, -0.125, -0.141, 0.040), (0.145, -0.125, 0.225, 0.000)
    patch(p, [(-0.24, -0.20), (0.05, -0.245), (0.25, -0.20), (0.285, -0.02), (0.25, 0.20), (0.04, 0.235), (-0.22, 0.21), (-0.27, 0.02)], "earth")
    ridge = eave + 0.52 * 0.125
    if L == 2:
        walls(p, main, -0.03, eave, "redbrick", skip="rl")
        walls(p, main, -0.03, eave, "limewash", blank="rl", skip="fb")
        gable_roof(p, main, eave, ridge, "kawara", "limewash")
    else:
        if L == 0:
            crate(p, *main, DEEP, 0.0, "concrete", skip="rl")
        walls(p, main, 0.0 if L == 0 else -0.03, eave, "redbrick", skip="rl")
        d, drop = 0.013, 0.013 * 1.04
        for s in (1, -1):
            # Laid in two halves, so that the ridge line is not one long smear of the same picture.
            for a, b in ((-0.225, 0.0), (0.0, 0.225)):
                a, b = (a, b) if s > 0 else (b, a)
                y = 0.0625 - s * (0.0625 + d)
                o = [(a, y, eave - drop), (b, y, eave - drop), (b, 0.0625, ridge), (a, 0.0625, ridge)]
                covered(p, o, "kawara")
        crate(p, -0.220, 0.0585, 0.220, 0.0665, ridge - 0.004, ridge + 0.006, LIME, LIME, "rl")
        for x in (-0.228, 0.228):
            fire_wall(p, x, 0.0, 0.125, eave, ridge, DEEP if L == 0 else -0.03)
        fire_wall(p, 0.0, 0.0, 0.125, eave, ridge, eave - 0.012)
        for side, f in (("l", 0.36), ("r", 0.5)):  # lattice windows high in the end walls
            picture(p, main, side, f, 0.046, 0.026, 0.024, cell("panes", 9, 16), 0.0105)
    house(p, left, "redbrick", "kawara", turn=True, rise=0.52, high=0.050, blank="lb", lip=0.010)
    top = block(p, right, "redbrick", cover="screed", high=0.054, blank="rb", parapet=0.008)
    n = bays(p, main, "f", "redbrick")
    for k, leaf_ in ((n // 3, 4), (n - n // 3, 6)):
        door(p, main, "f", k / n, leaf_, hood="kawara")
    door(p, left, "r", joint(p, left, "r", "redbrick", 1), 2, high=0.044)
    door(p, right, "l", 0.5, 3, wide=0.048 if L else 0.030, high=0.044)
    stack(p, -0.185, -0.020, 0.080, 0.118, "redbrick", 0.009)
    stack(p, 0.165, -0.014, top - 0.01, top + 0.044, "redbrick", 0.009)
    if L == 0:
        stack(p, 0.115, 0.0625, ridge - 0.02, ridge + 0.024, "redbrick", 0.009)
    # The flat roof: grain on a mat, the tank, the way up.
    stair(p, 0.240, -0.122, 0, 0.105, top, 0.026)
    patch(p, [(0.160, -0.110), (0.210, -0.110), (0.210, -0.060), (0.160, -0.060)], "thatch", top + 0.002, edge=False)
    tank(p, 0.203, -0.028, top, "steel", 0.015, 0.026)
    # The yard: one home has laid its half in concrete to dry grain on, the other makes do with trodden earth.
    patch(p, [(0.0, -0.140), (0.125, -0.132), (0.145, -0.110), (0.145, 0.0), (0.0, 0.0)], "concrete", 0.003, edge=False)
    patch(p, [(0.035, -0.112), (0.090, -0.116), (0.094, -0.062), (0.040, -0.058)], "thatch", 0.005, edge=False)
    if L < 2:
        court(p, [(0.0, -0.016), (0.0, -0.140)], "redbrick", 0.024)
    if L == 0:
        for f, k in ((0.215, 5), (0.235, 2), (0.625, 5), (0.785, 5)):  # maize and peppers hung up to dry
            picture(p, main, "f", f, 0.024, 0.008, 0.028, cell("cloth", k, 16), 0.005)
        laundry(p, (-0.120, -0.052), (-0.025, -0.052), seed=1)
        well(p, -0.040, -0.115)
        pile(p, 0.108, -0.045, 0.135, -0.020, 0.020, 0)
    walking_tractor(p, -0.070, -0.185, 78)
    # Behind: pigsties, vegetables, a persimmon tree.
    for x, cover in ((-0.128, "rust"), (0.085, "tin")):
        sty = (x - 0.040, 0.165, x + 0.040, 0.210)
        leanto(p, sty, "f", 0.034, 0.046, "cement", cover, blank="f", back=True)
        picture(p, sty, "f", 0.5, 0.0, 0.024, 0.028, cell("panes", 10, 16))
    beds(p, (-0.085, 0.155, 0.025, 0.215), (0, 7, 4), turn=True)
    tree(p, 0.185, 0.185, 0.052, 1)
    bamboo(p, -0.208, 0.186)
    aerial(p, -0.110, 0.0625, ridge, 0.055)
    if L == 0:
        power_pole(p, 0.120, -0.205)


def hip_gable(p, box, eave, mid, ridge, cover, wall, lip=0.018, inset=0.20):
    """Hipped below, gabled above, as from Japan to Vietnam; the ridge runs along x. The gables stand inset (share of the depth) in."""
    x0, y0, x1, y1 = box
    m, half = (y0 + y1) / 2, (y1 - y0) / 2
    lip = lip if p.level < 2 else 0.006
    d = (y1 - y0) * inset
    low = eave - (mid - eave) / d * lip * 0.7
    outer = [(x0 - lip, y0 - lip), (x1 + lip, y0 - lip), (x1 + lip, y1 + lip), (x0 - lip, y1 + lip)]
    inner = [(x0 + d, y0 + d), (x1 - d, y0 + d), (x1 - d, y1 - d), (x0 + d, y1 - d)]
    strip = p.sheet.covers[cover][0]
    for i in range(4):
        j = (i + 1) % 4
        long, short = math.dist(outer[i], outer[j]), math.dist(inner[i], inner[j])
        slope = math.hypot(d + lip, mid - low)
        _, repeat, s = cover_skin(p, cover, long, slope * 2, i * 0.13)
        f = (1 - short / long) / 2
        p.face([(*outer[i], low), (*outer[j], low), (*inner[j], mid), (*inner[i], mid)],
               [p.sheet.uv(strip, *q) for q in ((s, 1), (s + repeat, 1), (s + repeat * (1 - f), 0.5), (s + repeat * f, 0.5))])
        if p.level == 0:  # eaves board
            skinned(p, [(*outer[i], low - 0.004), (*outer[j], low - 0.004), (*outer[j], low), (*outer[i], low)], ("wood", 0.3, 0.1))
    v = 0.007 if p.level < 2 else 0
    a, b = x0 + d - v, x1 - d + v
    covered(p, [(a, y0 + d, mid), (b, y0 + d, mid), (b, m, ridge), (a, m, ridge)], cover, (0.0, 0.5))
    covered(p, [(b, y1 - d, mid), (a, y1 - d, mid), (a, m, ridge), (b, m, ridge)], cover, (0.0, 0.5))
    triangle(p, [(x1 - d, y0 + d, mid), (x1 - d, y1 - d, mid), (x1 - d, m, ridge)], wall)
    triangle(p, [(x0 + d, y1 - d, mid), (x0 + d, y0 + d, mid), (x0 + d, m, ridge)], wall)
    if p.level == 0:
        for u, w in ((a, x0 + d), (x1 - d, b)):
            for c, e, z, t in ((y0 + d, m, mid, ridge), (m, y1 - d, ridge, mid)):
                skinned(p, [(u, e, t - 0.001), (w, e, t - 0.001), (w, c, z - 0.001), (u, c, z - 0.001)], ("wood", 0.05, 0.3))
    if p.level < 2:
        crate(p, a - 0.003, m - 0.005, b + 0.003, m + 0.005, ridge - 0.005, ridge + 0.007, ("tile", 0.2, 0.1, (0.5, 0.9)), ("tile", 0.2, 0.1, (0.1, 0.5)))


def moped(p, x, y, turn, k=0):
    """Step-through moped, nose to -y before the turn, 0.036 long."""
    if p.level:
        return
    at, paint, d = stand(x, y, turn), coat(k), dark(p)
    for v in (-0.013, 0.013):
        for s in (0.0012, -0.0012):
            wheel(p, at, s, v, 0.0065, 0)
    crate(p, -0.003, 0.000, 0.003, 0.018, 0.009, 0.016, paint, d, at=at)
    crate(p, -0.004, -0.011, 0.004, -0.008, 0.007, 0.022, paint, paint, at=at)
    crate(p, -0.002, -0.008, 0.002, 0.000, 0.006, 0.009, paint, d, at=at)
    rod(p, at(-0.009, -0.008, 0.024), at(0.009, -0.008, 0.024), 0.003, "steel")


def handcart(p, x, y, turn):
    """Two-wheeled cart with a load of crates, its shafts to -y before the turn."""
    if p.level == 2:
        return
    at, L = stand(x, y, turn), p.level
    crate(p, -0.014, -0.020, 0.014, 0.024, 0.012 if L == 0 else -0.01, 0.018, "wood", "wood", at=at)
    crate(p, -0.011, -0.014, 0.011, 0.018, 0.018, 0.032, cell("goods", 4, 16), cell("goods", 4, 16), at=at)
    if L == 0:
        for s in (-1, 1):
            rod(p, at(s * 0.010, -0.020, 0.015), at(s * 0.008, -0.048, 0.003), 0.004, "wood")
            wheel(p, at, s * 0.017, 0.004, 0.012, 0)


def timber_shop(p):
    """Timber house of two storeys with a hipped and gabled tile roof and a tin veranda; a shop with a board over it at its side."""
    L = p.level
    main, shop = (-0.170, -0.050, 0.050, 0.105), (0.050, -0.105, 0.165, 0.070)
    patch(p, [(-0.21, -0.19), (0.02, -0.235), (0.20, -0.215), (0.255, -0.08), (0.23, 0.13), (0.10, 0.22), (-0.14, 0.215), (-0.24, 0.08)], "earth")
    first, second = 0.062, 0.128
    upper = (-0.160, -0.042, 0.040, 0.097) if L < 2 else main
    if L == 0:
        crate(p, *main, DEEP, 0.0, "concrete")
    walls(p, main, 0.0 if L == 0 else -0.03, first, "timber", blank="l")
    # The upper storey stands back behind a skirt of tin all round.
    if L < 2:
        rim = [(main[i], main[j]) for i, j in ((0, 1), (2, 1), (2, 3), (0, 3))]
        core = [(upper[i], upper[j]) for i, j in ((0, 1), (2, 1), (2, 3), (0, 3))]
        for i in (1, 2, 3):
            j = (i + 1) % 4
            out = [(q[0] + 0.010 * (1 if q[0] > -0.06 else -1), q[1] + 0.010 * (1 if q[1] > 0.02 else -1)) for q in (rim[i], rim[j])]
            covered(p, [(*out[0], first - 0.004), (*out[1], first - 0.004), (*core[j], first + 0.010), (*core[i], first + 0.010)], "tin")
    walls(p, upper, first, second, "framed", blank="l")
    hip_gable(p, upper, second, second + 0.030, second + 0.082, "tile", "timber")
    porch = (-0.170, -0.112, 0.050, -0.050)
    veranda(p, porch, "f", 0.050, 0.072, "tin", 5, 0.008)
    if L < 2:  # the tin runs on to the upper wall
        covered(p, [(-0.178, -0.050, 0.072), (0.050, -0.050, 0.072), (0.050, -0.042, 0.075), (-0.178, -0.042, 0.075)], "tin", (0.0, 0.2))
    door(p, main, "f", 0.5, 8, wide=0.048)
    window(p, main, "l", 0.35, 0.020, 9, 0.034, 0.028)
    window(p, upper, "l", 0.5, first + 0.020, 9, 0.040, 0.030)
    if L < 2:
        balcony(p, upper, "r", 0.12, 0.62, first + 0.010, 0.026, ("wood", 0.1, 0.2))
    # The shop: open to the road, its gable behind a painted board without a word on it.
    house(p, shop, "timber", "rust", turn=True, rise=0.34, high=0.058, blank="fb", lip=0.006)
    picture(p, shop, "f", 0.5, 0.0, 0.096, 0.050, cell("wide", 4, 8))
    if L < 2:
        crate(p, 0.048, -0.114, 0.167, -0.108, 0.056, 0.092, coat(14), coat(14), under=coat(14) if L == 0 else None)
        picture(p, (0.048, -0.114, 0.167, -0.108), "f", 0.5, 0.062, 0.104, 0.024, cell("cloth", 1, 16), 0.001)
    awning(p, (0.050, -0.114, 0.165, 0.070), "f", 0.02, 0.98, 0.060, 0.034, 9)
    if L < 2:
        crate(p, 0.056, -0.146, 0.092, -0.124, -0.02, 0.016, cell("goods", 3, 16), cell("goods", 5, 16))
    if L == 0:
        for f, k in ((0.20, 0), (0.62, 3), (0.72, 6)):  # bedding hung out to air
            picture(p, upper, "f", f, first + 0.012, 0.018, 0.022, cell("cloth", k, 16), 0.005)
        for x in (-0.150, -0.128):
            tank(p, x, -0.066, 0.004, "concrete", 0.009, 0.022)
        crate(p, 0.122, -0.142, 0.158, -0.124, -0.02, 0.014, cell("goods", 4, 16), cell("goods", 4, 16))
        moped(p, 0.030, -0.150, 25, 0)
        moped(p, 0.008, -0.153, 32, 10)
    handcart(p, 0.200, -0.130, 20)
    # Bath and kitchen at the back with a stove pipe, water butt, garden.
    bath = (-0.140, 0.105, -0.050, 0.165)
    leanto(p, bath, "b", 0.044, 0.060, "cement", "rust", blank="b")
    door(p, bath, "r", 0.5, 2, high=0.040, wide=0.026)
    if L == 0:
        rod(p, (-0.125, 0.140, 0.040), (-0.125, 0.140, 0.095), 0.007, "steel")
    tank(p, -0.020, 0.130, 0.0, "blue", 0.013, 0.026, legs=0.022 if L == 0 else 0.0)
    beds(p, (0.010, 0.120, 0.120, 0.195), (0, 6, 1), turn=True)
    tree(p, 0.185, 0.105, 0.056, 2)
    tree(p, -0.215, 0.000, 0.046, 1)
    hedge(p, (-0.210, -0.165), (-0.085, -0.195), 0.018)
    aerial(p, -0.090, 0.0275, second + 0.082, 0.050)
    power_pole(p, 0.195, -0.180)
    if L == 0:
        laundry(p, (-0.215, 0.070), (-0.150, 0.190), seed=3)


def build(variant):
    """Country homes of the 1950s to 1980s with something to spare: a commune's brick row, and a timber house that keeps a shop."""
    def one(sheet, level):
        p = Part(sheet, level)
        (commune_row, timber_shop)[variant - 1](p)
        return p.done()
    return one
