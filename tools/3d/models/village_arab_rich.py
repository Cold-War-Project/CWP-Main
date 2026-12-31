"""The models village_arab_rich 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *
from models import village_latin_rich
from models.village_asia_rich import SOFFIT, corners, grown_box, skirt
from models.village_latin_mid import bougainvillea, pot, yard_wall

STONE = ("concrete", 0.10, 0.1, (0.3, 0.8))


# ---------------------------------------------------------------- pieces

def foot(p, box, skip=""):
    """Concrete base of a house that is not made by block()."""
    if p.level == 0:
        crate(p, *box, DEEP, 0.0, "concrete", skip=skip)


def arches(p, a, b, z0, z1, n, wall):
    """Open round arches; painted ones of the same colour from further away."""
    if p.level == 0:
        return village_latin_rich.arches(p, a, b, z0, z1, n, wall, 0.78, 0.50)
    for k in range(n):
        upright(p, along(a, b, k / n), along(a, b, (k + 1) / n), z0, z1, sunk(cell("arches", 1, 8), z0, z1))


def pierced(p, a, b, z0, z1, courses=4, both=True):
    """Screen of pierced blocks from a to b, a on the left seen from outside."""
    if p.level == 2:
        return
    n = courses if p.level == 0 else max(1, courses // 2)
    step = (z1 - z0) / n
    repeat = min(math.dist(a, b) / step * p.sheet.strips["screen"][1] / p.sheet.size, 0.98)
    for i, (c, d) in enumerate((beside(a, b, 0.002), beside(b, a, 0.002))[:1 + both]):
        for k in range(n):
            upright(p, c, d, z0 + k * step, z0 + (k + 1) * step, ("screen", repeat, 0.25 * i))
    if p.level == 0 and both:
        (c, d), (e, f) = beside(a, b, 0.002), beside(b, a, 0.002)
        skinned(p, [(*q, z1) for q in (c, d, e, f)], STONE)
        upright(p, d, e, z0, z1, STONE)
        upright(p, f, c, z0, z1, STONE)


def plate(p, box, z0, z1, top="screed", skip="", edge=STONE):
    """Floor or roof of concrete that reaches out over the walls."""
    crate(p, *box, z0, z1, edge, None, skip=skip)
    covered(p, corners(box, z1), top)
    if p.level == 0:
        x0, y0, x1, y1 = box
        skinned(p, [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)], SOFFIT)


def paving(p, box, z=0.003):
    """Drive or path inside the yard."""
    if p.level < 2:
        x0, y0, x1, y1 = box
        o = corners(box, z)
        skinned(p, o[1:] + o[:1] if y1 - y0 > x1 - x0 else o, ("concrete", 0.6 * max(x1 - x0, y1 - y0), 0.1, (0.3, 0.9)))


# ---------------------------------------------------------------- the villa

def villa(p):
    """Two storeys of plastered brick: an arched loggia under a terrace, beside it a taller wing with a collar of tiles below its
    parapet; garden with palms and a drive inside a wall."""
    L, top = p.level, 2 * STOREY
    main, wing, porch = (-0.165, -0.030, 0.045, 0.115), (0.045, -0.085, 0.145, 0.115), (-0.165, -0.085, 0.045, -0.030)
    z0 = 0.0 if L == 0 else -0.03
    patch(p, [(-0.236, -0.250), (0.233, -0.250), (0.254, -0.226), (0.250, 0.120), (0.190, 0.180), (-0.190, 0.185), (-0.250, 0.120), (-0.257, -0.226)], "earth")
    foot(p, main, "r")
    walls(p, main, z0, top, "sandvilla", 2, skip="r")
    flat_top(p, main, top, "sandvilla", "screed", 0.016)
    foot(p, wing)
    high = top + 0.024
    walls(p, wing, z0, STOREY, "sandvilla", blank="l" if L < 2 else "lb")
    walls(p, wing, STOREY, high, "sandvilla", blank="l" if L < 2 else "lb")
    flat_top(p, wing, high, "sandvilla", "screed", 0.016)
    skirt(p, grown_box(wing, 0.015), high - 0.006, grown_box(wing, 0.001 if L < 2 else 0), high + (0.009 if L < 2 else 0), "tile", rows=(0.35, 1.0), board=False, under="frl")
    # Loggia: arches on two sides, a terrace over it.
    deck = STOREY + 0.004
    if L < 2:
        arches(p, (porch[0], porch[1]), (porch[2], porch[1]), 0.006 if L == 0 else -0.03, deck, 4, "sandvilla")
        arches(p, (porch[0], porch[3]), (porch[0], porch[1]), 0.006 if L == 0 else -0.03, deck, 1, "sandvilla")
        plate(p, (porch[0] - 0.004, porch[1] - 0.004, porch[2], porch[3]), deck, deck + 0.005, "tile", "rb")
        a, b, c = (porch[0], porch[1]), (porch[2], porch[1]), (porch[0], porch[3])
        for u, v in ((a, b), (c, a)):
            for q, r in (beside(u, v, 0.001), beside(v, u, 0.001))[:2 - L]:
                upright(p, q, r, deck + 0.005, deck + 0.027, ("rail", math.dist(u, v) * 0.9, 0.1))
        for x, y in ((porch[0], porch[1]), (-0.095, porch[1]), (-0.025, porch[1])) if L == 0 else ((porch[0], porch[1]),):
            crate(p, x - 0.005, y - 0.005, x + 0.005, y + 0.005, deck + 0.005, deck + 0.032, plain(p, "sandvilla", 0.01, 0.03), STONE)
        if L == 0:
            crate(p, *porch, DEEP, 0.006, "concrete", ("tile", 0.2, 0.1, (0.1, 0.5)), skip="br")
            door(p, main, "f", 0.5, 11, 0.040, 0.054)
        picture(p, main, "f", 0.5, deck + 0.005, 0.040, 0.046, cell("entries", 11, 16))
    else:
        arches(p, (porch[0], porch[1]), (porch[2], porch[1]), -0.03, deck, 4, "sandvilla")
        arches(p, (porch[0], porch[3]), (porch[0], porch[1]), -0.03, deck, 1, "sandvilla")
        covered(p, corners(porch, deck), "tile")
    # A tall bay window lights the stair in the wing; a balcony over the drive.
    for z, h in ((0.012, 0.040), (STOREY + 0.020, 0.044)):
        window(p, wing, "f", 0.5, z, 8, 0.052, h)
    balcony(p, wing, "f", 0.18, 0.82, STOREY + 0.018, 0.022)
    # On the roof: head of the stair, tank, heater, dish.
    head = (-0.155, 0.045, -0.090, 0.105)
    block(p, head, "sandvilla", z=top, high=0.044, blank="fbrl", parapet=0.008)
    picture(p, head, "r", 0.5, top, 0.026, 0.040, cell("entries", 0, 16))
    tank(p, 0.105, 0.080, high, "black", 0.017, 0.030)
    solar(p, -0.040, 0.075, top, 0, 0.056)
    if L == 0:
        dish(p, -0.010, 0.010, top, 20, 0.018)
    # Garden: wall with a gate for the car and a small one for people, palms, flowers.
    wide = 0.092
    yard_wall(p, [(-0.235, 0.110), (-0.235, -0.228), (0.232, -0.228), (0.232, 0.100)], "sandvilla", 0.036,
              ((1, 0.79, wide - 0.022, cell("wide", 6, 8)), (1, 0.38, 0.030, cell("entries", 3, 16)))[:2 - L])
    paving(p, (0.090, -0.222, 0.178, -0.085))
    paving(p, (-0.072, -0.222, -0.042, -0.085))
    car(p, 0.134, -0.140, 4, 10)
    palm_tree(p, -0.195, 0.145, 0.165, 0.075)
    palm_tree(p, 0.195, 0.090, 0.200, 0.078)
    if L == 0:
        palm_tree(p, 0.030, -0.190, 0.095, 0.050)
        beds(p, (-0.160, -0.118, -0.085, -0.100), (5,), turn=True)
        beds(p, (-0.030, -0.118, 0.040, -0.100), (5,), turn=True)
        bougainvillea(p, -0.235, -0.030, 0.038, 0.034, 0.017)
        shrub(p, -0.205, 0.060, 0.020)
        shrub(p, -0.120, -0.195, 0.017)
        shrub(p, 0.205, -0.050, 0.020)


# ---------------------------------------------------------------- the modern house

def modern(p):
    """Concrete house of about 1970 in three steps: garage and living rooms, a floor behind deep balconies, a pavilion under a
    wide slab on the roof. A brick stair tower with a strip of pierced blocks ties them together."""
    L = p.level
    z0 = 0.0 if L == 0 else -0.03
    f1, u0, u1, r1 = 0.058, 0.066, 0.126, 0.134
    ground, upper = (-0.150, -0.060, 0.185, 0.100), (-0.150, -0.050, 0.070, 0.100)
    tower = (0.030, -0.088, 0.078, 0.000)
    patch(p, [(-0.234, -0.252), (0.205, -0.252), (0.262, -0.190), (0.258, 0.100), (0.200, 0.180), (-0.170, 0.180), (-0.250, 0.110), (-0.256, -0.228)], "earth")
    foot(p, ground)
    walls(p, ground, z0, f1, "cement", blank="f" if L < 2 else "fb")
    walls(p, upper, u0 if L < 2 else f1, u1, "tilepink", blank="b" if L == 2 else "")
    front = -0.112
    # The slab over the ground floor is terrace on the right and balcony in front.
    plate(p, (-0.158, front, 0.030, 0.104) if L < 2 else (-0.150, front, 0.030, 0.100), f1, u0, skip="" if L < 2 else "b")
    plate(p, (0.030, -0.066, 0.191, 0.104), f1, u0, skip="l")
    plate(p, (-0.158, front + 0.004, 0.074, 0.106), u1, r1)
    if L < 2:
        # Balcony: a parapet in colour, a screen of blocks at its left end that keeps off the evening sun.
        a, b = (-0.110, front + 0.003), (0.030, front + 0.003)
        for q, r in (beside(a, b, 0.0012), beside(b, a, 0.0012)):
            upright(p, q, r, u0, u0 + 0.022, plain(p, "ochre", 0.14, 0.022))
        pierced(p, (-0.155, front + 0.003), (-0.110, front + 0.003), u0, u1, 4)
        pierced(p, (-0.155, -0.050), (-0.155, front + 0.003), u0, u1, 4, L == 0)
        # Parapet of the terrace, half of it blocks.
        c, d, e = (0.078, -0.063), (0.188, -0.063), (0.188, 0.101)
        pierced(p, c, d, u0, u0 + 0.022, 1)
        pierced(p, d, e, u0, u0 + 0.022, 1)
        pierced(p, e, (0.070, 0.101), u0, u0 + 0.022, 1, L == 0)
        picture(p, upper, "f", 0.30, u0, 0.080, 0.050, cell("wide", 3, 8))
        picture(p, upper, "f", 0.67, u0, 0.060, 0.050, cell("wide", 3, 8))
        picture(p, upper, "r", 0.72, u0, 0.040, 0.048, cell("entries", 8, 16))
        # Ground floor: garage, windows in shade.
        picture(p, ground, "f", 0.845, 0.0, 0.082, 0.050, cell("wide", 0, 8))
        picture(p, ground, "f", 0.18, 0.012, 0.074, 0.038, cell("panes", 12, 16))
        picture(p, ground, "f", 0.42, 0.0, 0.040, 0.050, cell("entries", 5, 16))
        for x in (-0.152, -0.066, 0.020) if L == 0 else ():
            crate(p, x - 0.004, front + 0.004, x + 0.004, front + 0.012, -0.03, f1, STONE)
    # Stair tower.
    crest = 0.196
    walls(p, tower, z0, crest / 2, "redbrick", blank="frbl")
    walls(p, tower, crest / 2, crest, "redbrick", blank="frbl")
    foot(p, tower)
    if L == 2:
        covered(p, corners(tower, crest), "screed")
    else:
        plate(p, grown_box(tower, 0.004), crest, crest + 0.006)
        x0, x1, y = tower[0] + 0.013, tower[2] - 0.013, tower[1] - 0.001
        pierced(p, (x0, y), (x1, y), 0.056, crest - 0.012, 8, False)
        door(p, tower, "f", 0.5, 6, 0.030, 0.048)
        picture(p, tower, "l", 0.35, r1, 0.026, 0.044, cell("entries", 0, 16))
    # Pavilion on the roof: a room, and before it shade under the same slab.
    room = (-0.096, 0.022, 0.024, 0.094)
    walls(p, room, r1, 0.183, "ochre", blank="b" if L < 2 else "frbl")
    plate(p, (-0.132, -0.050, 0.030, 0.098) if L < 2 else (-0.120, -0.040, 0.030, 0.098), 0.183, 0.193, edge=plain(p, "ochre", 0.15, 0.012))
    if L < 2:
        for x, y in ((-0.126, -0.044), (0.022, -0.044), (-0.126, 0.090))[:3 if L == 0 else 1]:
            rod(p, (x, y, r1), (x, y, 0.183), 0.007, "concrete")
        a, b, c = (-0.156, 0.103), (-0.156, front + 0.007), (0.030, front + 0.007)
        for u, v in ((a, b), (b, c)):  # railing of the roof
            for q, r in (beside(u, v, 0.001), beside(v, u, 0.001)):
                upright(p, q, r, r1, r1 + 0.018, ("rail", math.dist(u, v) * 0.9, 0.0))
        for x, y in ((-0.140, 0.080), (-0.140, -0.060), (-0.050, -0.090)) if L == 0 else ():
            pot(p, x, y, r1, 0)
    # Tanks stand on the pavilion, a heater on the terrace roof.
    tank(p, -0.020, 0.066, 0.193, "steel", 0.018, 0.030)
    tank(p, -0.066, 0.066, 0.193, "steel" if L else "blue", 0.016, 0.026)
    if L == 0:
        solar(p, 0.130, 0.065, u0, 0, 0.056)
    # Yard.
    paving(p, (0.088, -0.232, 0.182, -0.060))
    paving(p, (0.034, -0.232, 0.066, -0.088))
    car(p, 0.137, -0.142, -3, 9)
    yard_wall(p, [(-0.232, 0.090), (-0.232, -0.228), (0.030, -0.230)], "cement", 0.026)
    hedge(p, (0.238, -0.215), (0.236, 0.060), 0.030, 0.022)
    tree(p, -0.195, 0.128, 0.058, 1)
    palm_tree(p, 0.208, -0.120, 0.170, 0.072)
    if L == 0:
        beds(p, (-0.140, -0.150, 0.010, -0.126), (5,), turn=True)
        shrub(p, -0.200, -0.180, 0.022)
        shrub(p, -0.190, -0.020, 0.018)
        shrub(p, -0.080, -0.195, 0.018)
        shrub(p, -0.015, -0.200, 0.014)
        aerial(p, 0.054, -0.030, crest + 0.006, 0.040)
        laundry(p, (0.095, 0.015), (0.175, 0.015), u0, 0.034, 1)
        for x in (-0.095, -0.050, 0.010):  # plants along the balcony
            shrub(p, x, front + 0.012, 0.007)
            p.verts[-6:] = [(a, b, c + u0 + 0.012) for a, b, c in p.verts[-6:]]


def build(variant):
    """Homes of merchants, officials and returned emigrants, from Morocco to the Punjab: the villa with arches and the modern house."""
    def one(sheet, level):
        p = Part(sheet, level)
        (villa, modern)[variant - 1](p)
        return p.done()
    return one
