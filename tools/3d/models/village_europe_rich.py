"""The models village_europe_rich 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *
from models.manor_africa import sheeting
from models.village_latin_rich import WHITE, paved


# ---------------------------------------------------------------- pieces

def bay_window(p, x, y, wide, out, storeys, wall, pitch, cover):
    """Canted bay as high as the house, its own hipped roof running into the main one of the same pitch; y: the wall it stands on."""
    if p.level == 2:
        return
    h, k = wide / 2, out * 0.75
    o = [(x - h, y), (x - h + k, y - out), (x + h - k, y - out), (x + h, y)]
    for j in range(storeys):
        z = j * STOREY
        for i, (a, b) in enumerate(zip(o, o[1:])):
            upright(p, a, b, z if j else -0.03, z + 0.018, plain(p, wall[j], math.dist(a, b), 0.018))
            skin = cell("panes", 12, 16) if i == 1 else ("panes", 0.45 / 16, (0.05 if i else 0.5) / 16)
            upright(p, a, b, z + 0.018, z + STOREY - (0.010 if p.level == 0 else 0), skin)
            if p.level == 0:
                upright(p, a, b, z + STOREY - 0.010, z + STOREY, plain(p, wall[j], math.dist(a, b), 0.018))
    lip = 0.010
    r, low, f = h + lip, STOREY * storeys - pitch * lip, y - out - lip
    top = low + pitch * r
    c, d = (x, f + r, top), (x, y - lip + r, top)
    sheeting(p, [(x - r, f, low), (x + r, f, low), c], cover, True)
    sheeting(p, [(x + r, f, low), (x + r, y - lip, low), d, c], cover, True)
    sheeting(p, [(x - r, y - lip, low), (x - r, f, low), c, d], cover, True)
    ridges(p, ((c, d), ((x - r, f, low), c), ((x + r, f, low), c)))


def ridges(p, lines, r=0.006):
    for a, b in lines if p.level == 0 else ():
        rod(p, a, b, r, "tile")


def trimmed(p, points, high=0.030, wide=0.022):
    """Garden hedge in lengths that are not all of one height, with a bush at each corner."""
    n = 0
    for a, b in zip(points, points[1:]):
        m = max(1, round(math.dist(a, b) / 0.09)) if p.level == 0 else 1
        for k in range(m):
            f = (0.0, 0.16, -0.10, 0.08)[n % 4]
            hedge(p, along(a, b, (k - 0.04) / m), along(a, b, (k + 1.04) / m), high * (1 + f), wide * (1 - f / 2))
            n += 1
    for x, y in points if p.level == 0 else ():
        shrub(p, x, y, high * 0.62)


def parasol(p, x, y, k):
    """Sunshade with a table and two chairs."""
    if p.level == 2:
        return
    n = 8 if p.level == 0 else 5
    lathe(p, x, y, [(0.030, 0.036), (0, 0.049)], n, "cloth", 0.98 / 16, (k + 0.01) / 16)
    if p.level:
        return
    lathe(p, x, y, [(0.030, 0.0355), (0.029, 0.0354), (0, 0.048)][::-1], n, "cloth", 0.05, (k + 0.3) / 16)
    rod(p, (x, y, -0.02), (x, y, 0.046), 0.004, "wood")
    for u, v in ((-0.026, 0.006), (0.024, -0.012)):
        crate(p, x + u - 0.006, y + v - 0.006, x + u + 0.006, y + v + 0.006, -0.01, 0.012, cell("cloth", 0, 16), cell("cloth", 0, 16))


# ---------------------------------------------------------------- the house of about 1955

def detached(p):
    """Two storeys, brick below and render above, under a steep hipped roof; a bay up its whole front, garage beside it,
    clipped hedges, lawn and flower beds."""
    L, box, rise = p.level, (-0.155, -0.070, 0.035, 0.075), 0.42
    eave, x0, y0, x1, y1 = 2 * STOREY, *box
    patch(p, [(-0.262, -0.200), (-0.225, -0.240), (0.130, -0.250), (0.165, -0.215), (0.180, 0.170), (0.120, 0.250), (-0.200, 0.255), (-0.265, 0.190)], "pasture", turn=True)
    if L == 0:
        crate(p, *box, DEEP, 0.0, "concrete")
    walls(p, box, 0.0 if L == 0 else -0.03, STOREY, "brick", blank="f" if L < 2 else "")
    walls(p, box, STOREY, eave, "cream", blank="f" if L < 2 else "")
    ridge = eave + rise * (y1 - y0)
    hip_roof(p, box, eave, ridge, "tile", hip=0.9)
    m, lip, low = (y1 - y0) / 2, 0.012, eave - rise * 2 * 0.012
    a, b = (x0 + m * 0.9, y0 + m, ridge), (x1 - m * 0.9, y0 + m, ridge)
    ridges(p, [(a, b)] + [((x, y, low), q) for x, q in ((x0 - lip, a), (x1 + lip, b)) for y in (y0 - lip, y1 + lip)])
    if L == 0:  # soffit, and a string course where the brick ends
        for side in "frbl":
            at, w, _ = facing(box, side)
            skinned(p, [at(-lip, 0, low), at(w + lip, 0, low), at(w + lip, -lip, low), at(-lip, -lip, low)], WHITE)
            skinned(p, [at(0, -0.002, STOREY - 0.003), at(w, -0.002, STOREY - 0.003), at(w, -0.002, STOREY + 0.002), at(0, -0.002, STOREY + 0.002)], WHITE)
    bay_window(p, -0.098, y0, 0.082, 0.030, 2, ("brick", "cream"), rise * 2, "tile")
    door(p, box, "f", 0.80, 1, 0.032, 0.050, hood="tile")
    window(p, box, "f", 0.80, STOREY + 0.018, 0, 0.038, 0.034)
    stack(p, x0 + 0.010, 0.030, eave - 0.01, ridge + 0.020, "brick", 0.013)
    # Garage under a roof that falls away from the house.
    garage = (x1, -0.045, 0.112, 0.065)
    leanto(p, garage, "r", 0.046, 0.072, "brick", "tile", blank="r", back=True)
    picture(p, garage, "f", 0.48, 0.0, 0.056, 0.042, cell("wide", 0, 8))
    window(p, garage, "b", 0.5, 0.018, 0, 0.036, 0.028)
    paved(p, (0.044, -0.248, 0.100, -0.045), 0.003)
    paved(p, (-0.014, -0.246, 0.010, -0.070), 0.0025, "terrace")
    car(p, 0.072, -0.120, 3, 3)
    # Garden side.
    picture(p, box, "b", 0.70, 0.0, 0.066, 0.050, cell("wide", 3, 8))
    paved(p, (-0.150, 0.075, -0.020, 0.130), 0.003, "terrace")
    parasol(p, -0.060, 0.106, 9)
    trimmed(p, [(-0.024, -0.234), (-0.216, -0.226), (-0.248, -0.190), (-0.250, 0.170)], 0.030)
    trimmed(p, [(0.128, -0.225), (0.150, 0.150)], 0.026, 0.020)
    beds(p, (-0.205, -0.128, -0.048, -0.110), (5,), turn=True)
    beds(p, (0.020, 0.165, 0.115, 0.225), (0, 6, 4), turn=True)
    tree(p, -0.190, 0.205, 0.062, 1)
    tree(p, -0.212, 0.085, 0.036, 2)  # clear of the bay, seen from the south-west
    for x, y, s in ((-0.175, -0.055, 0.016), (0.026, -0.090, 0.014), (-0.030, -0.088, 0.012), (-0.172, 0.040, 0.017), (0.020, 0.095, 0.017), (-0.120, -0.180, 0.018)):
        shrub(p, x, y, s)
    if L == 0:
        aerial(p, -0.030, 0.0025, ridge - 0.004, 0.050)
        laundry(p, (-0.110, 0.180), (-0.010, 0.200), seed=2)
        crate(p, x1 + 0.004, -0.085, x1 + 0.007, -0.070, -0.02, 0.020, "wood")


# ---------------------------------------------------------------- the bungalow of about 1970

def split_level(p):
    """Living rooms on one floor in brick; half a storey up beside them, over the double garage, bedrooms behind boards. Low
    grey roofs, wide eaves, a broad chimney and a big window to the street."""
    L = p.level
    low, tall = (-0.205, -0.045, 0.040, 0.070), (0.040, -0.070, 0.190, 0.080)
    h0, f1, h1 = 0.056, 0.048, 0.104
    patch(p, [(-0.248, -0.150), (-0.200, -0.205), (0.190, -0.238), (0.248, -0.190), (0.249, 0.130), (0.180, 0.208), (-0.200, 0.232), (-0.249, 0.170)], "pasture", turn=True)
    lip = 0.018
    if L == 0:
        crate(p, *low, DEEP, 0.0, "concrete", skip="r")
        crate(p, *tall, DEEP, 0.0, "concrete")
    z0 = 0.0 if L == 0 else -0.03
    walls(p, low, z0, h0, "newbrick", skip="r", blank="f" if L < 2 else "")
    gable_roof(p, low, h0, h0 + 0.30 * 0.115, "slate", "planks", lip=lip)
    if L < 2:
        upper = (tall[0], tall[1] - 0.012, tall[2], tall[3])  # bedrooms stand out over the garage doors
        walls(p, tall, z0, f1, "newbrick", blank="frbl")
        walls(p, upper, f1, h1, "paintplanks", blank="fbl")
        if L == 0:
            skinned(p, [(tall[0], tall[1], f1), (tall[2], tall[1], f1), (tall[2], upper[1], f1), (tall[0], upper[1], f1)], "wood")
    else:
        upper = tall
        walls(p, tall, z0, f1, "newbrick", blank="rbl", skip="f")
        upright(p, tall[:2], (tall[2], tall[1]), z0, f1, sunk(cell("wide", 0, 8), z0, f1))  # the garage doors are the wall
        walls(p, tall, f1, h1, "paintplanks")
    gable_roof(p, upper, h1, h1 + 0.25 * 0.150, "slate", "paintplanks", turn=True, lip=lip)
    # White barge boards: they draw the outline of the roofs.
    if L < 2:
        def board(*o, deep=0.006):
            """Along a verge, from foot to top to foot, left to right seen from outside."""
            for a, b in zip(o, o[1:]):
                skinned(p, [(*a[:2], a[2] - deep), (*b[:2], b[2] - deep), (*b[:2], b[2] + 0.001), (*a[:2], a[2] + 0.001)], WHITE)

        x0, x1, m, r, e = tall[0] - lip, tall[2] + lip, 0.115, h1 + 0.25 * 0.150, h1 - 0.5 * lip
        y = upper[1] - lip - 0.001
        board((x0, y, e), (m, y, r), (x1, y, e))
        y = upper[3] + lip + 0.001
        board((x1, y, e), (m, y, r), (x0, y, e))
        x, e = low[0] - lip - 0.001, h0 - 0.6 * lip
        if L == 0:  # gutters, thin enough to leave the windows free
            board((x, low[1] - lip - 0.001, e), (tall[0], low[1] - lip - 0.001, e), deep=0.002)
            board((tall[0], low[3] + lip + 0.001, e), (x, low[3] + lip + 0.001, e), deep=0.002)
            for q, way in ((x1 + 0.001, 1), (x0 - 0.001, -1)):
                board(*((q, v, h1 - 0.5 * lip) for v in (upper[1] - lip, upper[3] + lip)[::way]), deep=0.002)
        board((x, low[3] + lip, e), (x, 0.0125, h0 + 0.30 * 0.115), (x, low[1] - lip, e))
    # Street front.
    for f in (0.27, 0.73):
        picture(p, tall, "f", f, 0.0, 0.062, 0.043, cell("wide", 0, 8))
        window(p, upper, "f", f, f1 + 0.016, 6, 0.046, 0.026)
    picture(p, low, "f", 0.42, 0.010, 0.088, 0.036, cell("panes", 12, 16))
    window(p, low, "f", 0.12, 0.020, 6, 0.036, 0.024)
    if L < 2:  # boards beside the door
        picture(p, low, "f", 0.80, 0.0, 0.076, 0.050, plain(p, "planks", 0.076), 0.002)
    door(p, low, "f", 0.80, 12, 0.036, 0.046)
    if L < 2:
        w = 0.021
        crate(p, -0.075 - w, 0.026, -0.075 + w, 0.046, h0 + 0.01, 0.118, plain(p, "newbrick", 0.042, 0.05), WHITE)
    # Garden front.
    picture(p, low, "b", 0.50, 0.0, 0.080, 0.046, cell("wide", 3, 8))
    for f in (0.28, 0.72):
        window(p, upper, "b", f, f1 + 0.014, 6, 0.040, 0.028)
    paved(p, (-0.160, 0.070, 0.036, 0.150), 0.003, "terrace")
    parasol(p, -0.030, 0.118, 5)
    # Drive and front garden.
    paved(p, (0.050, -0.228, 0.180, -0.070), 0.003)
    paved(p, (0.012, -0.086, 0.050, -0.062), 0.0028)
    paved(p, (-0.012, -0.208, 0.012, -0.045), 0.0028)  # lies on the seam of the lawn
    car(p, 0.083, -0.140, -3, 9)
    car(p, 0.150, -0.172, 4, 2)
    fir(p, -0.232, 0.094, 0.056)
    fir(p, 0.218, 0.140, 0.044)
    tree(p, -0.135, 0.195, 0.044, 3)
    beds(p, (-0.150, -0.068, -0.045, -0.050), (5,), turn=True)
    trimmed(p, [(-0.060, 0.205), (0.150, 0.190)], 0.026)
    for x, y, s in ((-0.188, -0.066, 0.015), (-0.196, -0.140, 0.021), (-0.166, -0.158, 0.014), (0.031, -0.110, 0.013), (0.030, -0.190, 0.015), (0.212, -0.060, 0.016), (0.212, 0.020, 0.019)):
        shrub(p, x, y, s)
    if L < 2:
        court(p, [(-0.190, -0.186), (-0.018, -0.200)], "whitestone", 0.013)
    if L == 0:
        aerial(p, 0.115, 0.050, h1 + 0.034, 0.045)
        crate(p, -0.140, 0.128, -0.120, 0.142, 0.0, 0.016, plain(p, "newbrick", 0.02, 0.016), dark(p))  # barbecue
        for y in (0.088, 0.106):  # sun beds
            crate(p, -0.150, y, -0.118, y + 0.011, 0.003, 0.010, cell("cloth", 0, 16), cell("cloth", 8, 16))


def build(variant):
    """Homes of people who did well, Europe and North America, 1946 to about 2000: the detached house and the split-level bungalow."""
    def one(sheet, level):
        p = Part(sheet, level)
        (detached, split_level)[variant - 1](p)
        return p.done()
    return one
