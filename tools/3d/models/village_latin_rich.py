"""The models village_latin_rich 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *
from models.manor_africa import sheeting
from models.village_latin_mid import bare, pot, tiled_wall, yard_wall
from models.village_latin_poor import agave

WHITE = ("concrete", 0.10, 0.1, (0.05, 0.4))


# ---------------------------------------------------------------- pieces

def paved(p, box, z=0.003, cover=None):
    """Path or terrace, level 0 and 1: concrete, or a cover."""
    if p.level == 2:
        return
    x0, y0, x1, y1 = box
    o = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    if cover:
        return covered(p, o, cover)
    turn = y1 - y0 > x1 - x0  # the picture runs along the path
    skinned(p, o[1:] + o[:1] if turn else o, ("concrete", 0.7 * max(x1 - x0, y1 - y0), 0.1, (0.3, 0.9)))


def arches(p, a, b, z0, z1, n, wall, open_=0.76, spring=0.52, steps=4):
    """Wall with n round-headed openings from a to b, a on the left seen from outside, and its back; 36 an arch. At level 1 painted."""
    if p.level:
        for k in range(n):
            upright(p, along(a, b, k / n), along(a, b, (k + 1) / n), z0, z1, cell("arches", 0, 8))
        return
    long = math.dist(a, b)
    strip, repeat, s, (t0, t1) = plain(p, wall, long / n, z1 - z0)
    thick = 0.007
    c, d = beside(a, b, -thick)
    half, bay = long / n * open_ / 2, long / n
    foot, rise = z0 + (z1 - z0) * spring, min((z1 - z0) * (1 - spring) - 0.006, half)

    def front(u, z):
        return *along(a, b, u / long), z

    def back(u, z):
        return *along(c, d, u / long), z

    def lay(at, o, flip):
        o = o[::-1] if flip else o
        p.face([at(*q) for q in o], [p.sheet.uv(strip, s + repeat * (u / bay % 1.0001), t1 + (t0 - t1) * (z - z0) / (z1 - z0)) for u, z in o])

    for k in range(n):
        m = bay * (k + 0.5)
        curve = [(m - half * math.cos(math.pi * i / steps), foot + rise * math.sin(math.pi * i / steps)) for i in range(steps + 1)]
        for at, flip in ((front, False), (back, True)):
            lay(at, [(m - bay / 2, z0), (m - half, z0), (m - half, z1), (m - bay / 2, z1)], flip)
            lay(at, [(m + half, z0), (m + bay / 2 - 1e-5, z0), (m + bay / 2 - 1e-5, z1), (m + half, z1)], flip)
            for q, r in zip(curve, curve[1:]):
                lay(at, [q, r, (r[0], z1), (q[0], z1)], flip)
        way = [(m - half, z0), *curve, (m + half, z0)]
        for q, r in zip(way, way[1:]):
            skinned(p, [front(*r), front(*q), back(*q), back(*r)], WHITE)


def pierced(p, a, b, z0, z1, rows=6, both=True):
    """Screen of pierced cement blocks, seen from both sides or, far away, from the front: the gaps of the painted balustrade, laid in courses."""
    for i, (c, d) in enumerate((beside(a, b, 0.0025), beside(b, a, 0.0025))[:1 + (both and p.level < 2 or p.level == 0)]):
        n = rows if p.level == 0 else (3, 1)[i]
        step = (z1 - z0) / n
        for k in range(n):
            upright(p, c, d, z0 + k * step, z0 + (k + 1) * step, ("rail", math.dist(a, b) / step / 128, 0.1 * i + (k % 2) / 256, (0.12, 0.88)))
    if p.level == 0:
        (c, d), (e, f) = beside(a, b, 0.0025), beside(b, a, 0.0025)
        skinned(p, [(*q, z1) for q in (c, d, e, f)], WHITE)
        upright(p, d, e, z0, z1, WHITE)
        upright(p, f, c, z0, z1, WHITE)


def hips(p, box, wing, eave, pitch, cover, lip=0.014):
    """Hipped roof over box, a lower one of the same pitch over wing, which stands forward at its left end; returns the ridge."""
    lip = 0 if p.level == 2 else lip
    x0, y0, x1, y1 = box[0] - lip, box[1] - lip, box[2] + lip, box[3] + lip
    low, m = eave - pitch * lip, (y1 - y0) / 2
    top = low + pitch * m
    a, b = (x0 + m, y0 + m, top), (x1 - m, y0 + m, top)
    sheeting(p, [(x0, y0, low), (x1, y0, low), b, a], cover, True)
    sheeting(p, [(x1, y1, low), (x0, y1, low), a, b], cover)
    sheeting(p, [(x1, y0, low), (x1, y1, low), b], cover)
    sheeting(p, [(x0, y1, low), (x0, y0, low), a], cover)
    v, w = wing[2] + lip, wing[1] - lip
    h = (v - x0) / 2
    c, d = (x0 + h, w + h, low + pitch * h), (x0 + h, y0 + h, low + pitch * h)
    sheeting(p, [(x0, w, low), (v, w, low), c], cover)
    sheeting(p, [(v, w, low), (v, y0, low), d, c], cover)
    sheeting(p, [(x0, y0, low), (x0, w, low), c, d], cover)
    if p.level == 0:  # ridge tiles
        for q, r in ((a, b), (c, d), (d, a), ((x0, y1, low), a), ((x1, y1, low), b), ((x1, y0, low), b), ((x0, w, low), c), ((v, w, low), c)):
            rod(p, q, r, 0.0060, "tile")
    return top


def shuttered(p, box, side, f, wide=0.054):
    """Window with green shutters, at every level: without them the house would change its colours far away."""
    at, a, _ = facing(box, side)
    u, v = a * f - wide / 2, a * f + wide / 2
    skinned(p, [at(u, -0.004, 0.018), at(v, -0.004, 0.018), at(v, -0.004, 0.054), at(u, -0.004, 0.054)], cell("panes", 1, 16))


def climber(p, x, y, z):
    """Climbing shrub in flower that hangs over a wall which runs along y."""
    if p.level == 2:
        return
    n = 7 if p.level == 0 else 5
    for v, r, w, skin in ((0.012, 0.017, 0.004, ("leaves", 0.1, 0.3)), (-0.014, 0.021, 0.0, cell("garden", 5, 8))):
        lathe(p, x - 0.003, y + v, [(r * 0.5, z + w - r * 1.2), (r, z + w - r * 0.3), (r * 0.72, z + w + r * 0.45), (0, z + w + r * 0.75)], n, *skin[:3], turn=v * 90)


def coach_lamp(p, x, y, high=0.034):
    if p.level == 0:
        crate(p, x - 0.003, y - 0.003, x + 0.003, y + 0.003, high, high + 0.007, ("panes", 0.01, 11.3 / 16, (0.4, 0.5)), "steel")


def piers(p, places, high=0.036, w=0.006):
    """Gate posts."""
    if p.level == 2:
        return
    for x, y in places:
        crate(p, x - w, y - w, x + w, y + w, -0.03, high, plain(p, "white", 2 * w, high), WHITE)
        coach_lamp(p, x, y, high)


# ---------------------------------------------------------------- the bungalow

def bungalow(p):
    """Bungalow in the colonial taste under a low hipped roof: one room stands forward, beside it a porch with arches; carport,
    lawn with palms before it and a walled patio behind."""
    L = p.level
    z0, high = 0.0 if L == 0 else -0.03, 0.070
    whole, wing = (-0.190, -0.080, 0.130, 0.110), (-0.190, -0.150, -0.075, 0.110)
    room, porch = (-0.075, -0.030, 0.130, 0.110), (-0.075, -0.080, 0.130, -0.030)
    patch(p, [(-0.215, -0.250), (0.236, -0.252), (0.249, -0.235), (0.249, 0.130), (0.190, 0.248), (-0.190, 0.250), (-0.249, 0.185), (-0.249, -0.210)], "pasture", turn=True)
    wall_top = high - (0.0015 if L < 2 else 0)  # a hair lower than the roof, which would else share its edge with them
    for box, skip, blank in ((wing, "", "frbl"), (room if L < 2 else (-0.075, -0.080, 0.130, 0.110), "l" if L < 2 else "lf", "frb")):
        if L == 0:
            crate(p, *box, DEEP, 0.0, "concrete", skip=skip)
        walls(p, box, z0, wall_top, "white", skip=skip, blank=blank)
    ridge = hips(p, whole, wing, high, 0.44, "tile")
    base = 0.006 if L == 0 else -0.03
    arches(p, (porch[0], porch[1]), (porch[2], porch[1]), base, wall_top, 3, "white")
    if L < 2:
        arches(p, (porch[2], porch[1]), (porch[2], porch[3]), base, wall_top, 1, "white")
    if L == 0:
        crate(p, *porch, DEEP, 0.006, "concrete", ("tile", 0.2, 0.1, (0.1, 0.5)), skip="bl")
        door(p, room, "f", 0.50, 11, 0.040, 0.052)
        for f in (0.17, 0.83):
            window(p, room, "f", f, 0.018, 7, 0.036, 0.032)
        pot(p, -0.012, -0.092, 0.0, 1)
    shuttered(p, wing, "f", 0.5, 0.062)
    for box, side, f in ((wing, "l", 0.36), (wing, "l", 0.60), (wing, "l", 0.86), (room, "b", 0.18), (room, "b", 0.80), (wing, "b", 0.5)):
        shuttered(p, box, side, f)
    door(p, room, "b", 0.5, 8, 0.052, 0.050)
    stack(p, 0.085, 0.060, ridge - 0.045, ridge + 0.018, "white", 0.010)
    # Carport, its car half out of it.
    port = (0.130, -0.055, 0.238, 0.075)
    leanto(p, port, "r", 0.049, 0.060, None, "oldtile", open=True)
    paved(p, (0.155, -0.250, 0.222, 0.070), 0.0025)
    car(p, 0.187, -0.092, 2, 10)
    # Patio.
    tiled_wall(p, [(0.130, 0.105), (0.128, 0.225), (-0.188, 0.228), (-0.188, 0.105)], "white", 0.040)
    paved(p, (-0.140, 0.112, 0.090, 0.180), 0.003, "terrace")
    if L == 0:
        lathe(p, -0.030, 0.172, [(0.024, -0.02), (0.024, 0.010)], 7, "stone", 0.15, 0.1)
        lathe(p, -0.030, 0.172, [(0.024, 0.010), (0, 0.0101)], 7, "vehicles", 0.02, 5.3 / 16, (0.3, 0.7))
        lathe(p, -0.030, 0.172, [(0.003, 0.008), (0.010, 0.024), (0.010, 0.0242)], 5, "stone", 0.05, 0.1, cap="vehicles")
        for x in (0.030, 0.062):  # chairs round a table
            crate(p, x - 0.006, 0.146, x + 0.006, 0.158, 0.003, 0.014, "wood", cell("cloth", 0, 16))
        for k, x in enumerate((-0.120, -0.090)):
            pot(p, x, 0.119, 0.003, k)
        aerial(p, -0.020, 0.018, ridge - 0.004, 0.050)
    palm_tree(p, 0.085, 0.195, 0.165, 0.075)
    # Front garden.
    palm_tree(p, -0.212, -0.185, 0.150, 0.075)
    paved(p, (0.014, -0.250, 0.040, -0.080))
    hedge(p, (-0.225, -0.236), (0.000, -0.240), 0.022, 0.018)
    hedge(p, (0.054, -0.240), (0.138, -0.241), 0.022, 0.018)
    piers(p, ((0.007, -0.240), (0.047, -0.240)))
    beds(p, (-0.185, -0.172, -0.080, -0.154), (5,), turn=True)
    beds(p, (0.046, -0.104, 0.128, -0.088), (5,), turn=True)
    climber(p, -0.190, 0.165, 0.036)
    if L == 0:
        shrub(p, -0.050, -0.205, 0.016)
        shrub(p, 0.112, -0.195, 0.020)
        agave(p, -0.110, -0.205)


# ---------------------------------------------------------------- the modern house

def slabs(p, box, z0, z1, top="concrete", under=True):
    """Thin plate of concrete that reaches out over the walls, its left end against the wall of stones."""
    crate(p, *box, z0, z1, WHITE, top, skip="l", under="concrete" if under and p.level == 0 else None)


def modern(p):
    """House of about 1960: the upper floor a box between two plates, open to a balcony as wide as itself, held by a wall of
    field stones; garage and entrance under it, a screen of pierced blocks, the tank behind a parapet."""
    L = p.level
    z0 = 0.0 if L == 0 else -0.03
    f1, u0, u1, r1 = 0.060, 0.068, 0.130, 0.139  # top of the ground floor, foot and top of the upper one, top of the roof plate
    x0, x1, back, front = -0.140, 0.120, 0.085, -0.112
    patch(p, [(-0.225, -0.245), (0.210, -0.245), (0.249, -0.205), (0.249, 0.160), (0.195, 0.225), (-0.195, 0.225), (-0.249, 0.175), (-0.249, -0.215)], "pasture", turn=True)
    ground, upper = (x0, -0.072, x1, back), (x0, -0.082, x1, back)
    if L == 0:
        crate(p, *ground, DEEP, 0.0, "concrete", skip="l")
    walls(p, ground, z0, f1, "grey", blank="f", skip="l")
    walls(p, upper, u0, u1, "newbrick", skip="lf" if L < 2 else "l")
    # Stone wall from the garden to above the roof.
    fin = (x0 - 0.013, -0.128, x0, back + 0.012)
    top = 0.156
    for a, b in (((fin[0], fin[3]), (fin[0], fin[1])), ((fin[2], fin[1]), (fin[2], fin[3]))):
        if L < 2:
            bare(p, a, b, z0 if L else -0.05, top / 2, "whitestone")
            bare(p, a, b, top / 2, top, "whitestone")
        else:
            upright(p, a, b, z0, top, plain(p, "whitestone", 0.23, 0.064))
    upright(p, (fin[0], fin[1]), (fin[2], fin[1]), -0.03, top, plain(p, "whitestone", 0.013, 0.064))
    upright(p, (fin[2], fin[3]), (fin[0], fin[3]), -0.03, top, plain(p, "whitestone", 0.013, 0.064))
    skinned(p, [(fin[0], fin[1], top), (fin[2], fin[1], top), (fin[2], fin[3], top), (fin[0], fin[3], top)], WHITE)
    # Plates, balcony and what stands between them.
    slabs(p, (x0, front, x1 + 0.004, back + 0.002), f1, u0)
    slabs(p, (x0, front - 0.004, x1 + 0.012, back + 0.010), u1, r1, WHITE if L < 2 else "gravel")
    for y, v in (((front + 0.006, -0.012), (-0.012, back)), ((front + 0.006, back),), ())[L]:  # gravel on the roofing felt
        skinned(p, [(x0 + 0.004, y, r1 + 0.001), (x1 + 0.002, y, r1 + 0.001), (x1 + 0.002, v, r1 + 0.001), (x0 + 0.004, v, r1 + 0.001)], ("gravel", 0.05, 0.2 + y))
    split = 0.052
    pierced(p, (split, front + 0.003), (x1, front + 0.003), u0, u1, 7)
    upright(p, *beside((x0, front + 0.003), (split, front + 0.003), 0.001), u0, u0 + 0.021, plain(p, "yellow", 0.19, 0.021))
    if L < 2:
        for k in range(3):
            a, b = along((x0, -0.082), (x1, -0.082), k / 3), along((x0, -0.082), (x1, -0.082), (k + 1) / 3)
            upright(p, a, b, u0, u1, cell("wide", 3, 8, mirror=k == 1))
        upright(p, *beside((split, front + 0.003), (x0, front + 0.003), 0.001), u0, u0 + 0.021, plain(p, "yellow", 0.19, 0.021))
        for x in (split, x1 - 0.004) if L == 0 else (x1 - 0.004,):
            rod(p, (x, front + 0.006, -0.03), (x, front + 0.006, f1), 0.009, "concrete")
        # Ground floor.
        picture(p, ground, "f", 0.80, 0.0, 0.086, 0.052, cell("wide", 0, 8))
        picture(p, ground, "f", 0.47, 0.0, 0.044, 0.052, cell("entries", 12, 16))
        pierced(p, (x0, front + 0.012), (-0.060, front + 0.012), 0.0, f1, 7, False)
        if L == 0:
            window(p, ground, "f", 0.17, 0.018, 12, 0.060, 0.032)
    # Service wing with a terrace on it, reached from the upper floor.
    low = (-0.050, back, x1, 0.170)
    block(p, low, "grey", high=f1 - 0.006, blank="f", parapet=0.012, cover="terrace")
    picture(p, upper, "b", 0.40, f1 - 0.005, 0.046, 0.060, cell("entries", 8, 16), 0.005)
    if L == 0:
        door(p, low, "l", 0.5, 0)
    # Head of the stair, over it the tank between parapets.
    head = (0.040, 0.010, 0.112, 0.082)
    crate(p, *head, r1, 0.168 if L < 2 else 0.180, plain(p, "yellow", 0.072, 0.039), None if L < 2 else "concrete")
    if L < 2:
        flat_top(p, head, 0.168, "yellow", "felt", 0.012, 0.006)
        tank(p, 0.076, 0.046, 0.168, "concrete", 0.021, 0.026)
    # Garden.
    paved(p, (0.030, -0.245, 0.112, -0.072), 0.003)
    paved(p, (-0.030, -0.160, 0.030, -0.072), 0.003)
    car(p, 0.070, -0.168, 3, 4)
    yard_wall(p, [(-0.236, 0.030), (-0.236, -0.225), (0.020, -0.228)], "stone", 0.020)
    hedge(p, (0.234, -0.215), (0.236, 0.130), 0.028, 0.020)
    palm_tree(p, -0.200, -0.165, 0.175, 0.078)
    palm_tree(p, 0.195, -0.125, 0.130, 0.068)
    beds(p, (-0.130, -0.160, -0.040, -0.138), (5,), turn=True)
    tree(p, -0.195, 0.150, 0.060, 1)
    if L == 0:
        shrub(p, -0.172, -0.070, 0.020)
        shrub(p, -0.170, 0.010, 0.016)
        shrub(p, 0.150, -0.200, 0.017)
        shrub(p, -0.060, -0.200, 0.018)
        agave(p, -0.120, -0.195)
        agave(p, 0.180, 0.020)
        aerial(p, -0.090, 0.050, r1, 0.060)
        crate(p, -0.065, -0.060, -0.035, -0.030, r1, r1 + 0.007, "concrete", ("vehicles", 0.02, 5.3 / 16, (0.3, 0.7)))  # skylight
        # Parasol, table and chairs on the lawn.
        x, y = -0.205, -0.050
        rod(p, (x, y, -0.02), (x, y, 0.046), 0.004, "wood")
        lathe(p, x, y, [(0.032, 0.036), (0, 0.050)], 8, "cloth", 0.98 / 8, 8.01 / 16)
        lathe(p, x, y, [(0.032, 0.0355), (0.031, 0.0354), (0, 0.049)][::-1], 8, "cloth", 0.05, 0.3 / 16)
        for u, v in ((-0.026, 0.004), (0.024, -0.010)):
            crate(p, x + u - 0.006, y + v - 0.006, x + u + 0.006, y + v + 0.006, -0.01, 0.012, cell("cloth", 0, 16), cell("cloth", 0, 16))
        for u in (-0.120, -0.040, 0.030):  # plants on the balcony
            lathe(p, u, front + 0.013, [(0.006, u0), (0.009, u0 + 0.020), (0, u0 + 0.032)], 5, "leaves", 0.05, u)
        laundry(p, (-0.030, 0.135), (0.095, 0.140), f1 - 0.006, 0.034, 1)


def build(variant):
    """Homes of doctors, ranchers and mill owners, 1946 to about 2000: the bungalow with arches and the modern house."""
    def one(sheet, level):
        p = Part(sheet, level)
        (bungalow, modern)[variant - 1](p)
        return p.done()
    return one
