"""The models town_europe_poor 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *
from models.town_latin_poor import LOW, pole, wire
from models.village_europe_poor import pump

SOOT = ("coats", 0.04, 6.1 / 16)  # coal


# ---------------------------------------------------------------- shared pieces

def ribbon(p, a, b, w, skin="steel"):
    """Flat bar between two points in space, w high, seen from both sides. 4 triangles."""
    for u, v in ((a, b), (b, a)):
        q, r = beside(u[:2], v[:2], 0.0006)
        skinned(p, [(*q, u[2] - w / 2), (*r, v[2] - w / 2), (*r, v[2] + w / 2), (*q, u[2] + w / 2)], skin)


def flue(p, x, y, z0, z1, wide, deep, pots=2, wall="brick", far=False):
    """Broad chimney with a row of clay pots along its longer side. far: also at level 2."""
    if p.level == 2 and not far:
        return
    u, v = wide / 2, deep / 2
    crate(p, x - u, y - v, x + u, y + v, z0, z1, plain(p, wall, max(wide, deep), z1 - z0), dark(p) if p.level else ("concrete", 0.03, 0.1))
    if p.level:
        return
    crate(p, x - u - 0.003, y - v - 0.003, x + u + 0.003, y + v + 0.003, z1 - 0.012, z1 - 0.006, ("concrete", 0.06, 0.2), ("concrete", 0.06, 0.2), under=("concrete", 0.06, 0.2))
    for k in range(pots):
        d = (k + 0.5) / pots - 0.5
        a, b = (x + wide * d, y) if wide > deep else (x, y + deep * d)
        lathe(p, a, b, [(0.0065, z1 - 0.001), (0.0050, z1 + 0.016)], 4, "tile", 0.03, 0.2, cap="bark")


def escape(p, box, side, f0, f1, floors, deep=0.034, skin="steel"):
    """Outside stair: a landing at every height in floors, flights slanting between them in turn, bars along the open sides."""
    if p.level == 2:
        return
    at, a, _ = facing(box, side)
    u0, u1, L = a * f0, a * f1, p.level
    for k, z in enumerate(floors):
        slab(p, [at(u0, -deep, z), at(u1, -deep, z), at(u1, 0, z), at(u0, 0, z)], ("steel", 0.15, 0.1 * k) if skin == "steel" else ("wood", 0.2, 0.1 * k))
        v = -deep + 0.002
        if L:
            ribbon(p, at(u0, v, z + 0.012), at(u1, v, z + 0.012), 0.018, skin)
        else:
            for w in (0.012, 0.024):
                ribbon(p, at(u0, v, z + w), at(u1, v, z + w), 0.0035, skin)
            for u in (u0 + 0.002, u1 - 0.002):
                ribbon(p, at(u, v, z + 0.024), at(u, 0, z + 0.024), 0.0035, skin)
        for u in (u0 + 0.002, u1 - 0.002) if L == 0 else ():  # posts reach from landing to landing
            rod(p, at(u, v, floors[k - 1] if k else LOW), at(u, v, z + 0.025), 0.004, skin)
        # The flight that comes up to this landing lies along the wall, below it.
        low = floors[k - 1] if k else 0.0
        c, d = (u0 + 0.012, u1 - 0.016) if k % 2 == 0 else (u1 - 0.012, u0 + 0.016)
        near, far = -deep + 0.005, -deep + 0.021
        q = [at(c, near, low), at(d, near, z), at(d, far, z), at(c, far, low)]
        slab(p, q if d > c else [q[1], q[0], q[3], q[2]], (skin, 0.15, 0.3, (0.1, 0.9)))
        if L == 0:
            ribbon(p, at(c, near, low + 0.022), at(d, near, z + 0.022), 0.003, skin)


def line(p, a, b, z, seed, high=0.036):
    """Washing hung high across the yard, between a wall and a post."""
    if p.level == 2:
        return
    n = 6 if p.level == 0 else 3
    for k in range(n):
        f, w = (k + 0.6) / (n + 0.2), (0.40 if p.level == 0 else 0.30) / n
        c, d = along(a, b, f - w), along(a, b, f + w)
        low = z - high * (0.95, 0.6, 0.8)[(k + seed) % 3]
        skin = cell("cloth", (3, 1, 0, 0, 6, 8, 2, 1)[(k * 3 + seed) % 8], 16)
        upright(p, c, d, low, z, skin)
        upright(p, *beside(d, c, 0.0008), low, z, skin)
    wire(p, (*a, z), (*b, z), 0.0)


def steep_roof(p, box, eave, ridge, cover, wall, lip=0.012):
    """gable_roof along x for a deep house: each slope takes the picture of the tiles twice, or they would be as large as doors."""
    if p.level == 2:
        return gable_roof(p, box, eave, ridge, cover, wall)
    x0, y0, x1, y1 = box
    m = (y0 + y1) / 2
    low = eave - (ridge - eave) / (m - y0) * lip
    for foot, a, b in ((y0 - lip, x0 - lip, x1 + lip), (y1 + lip, x1 + lip, x0 - lip)):
        y, z = (foot + m) / 2, (low + ridge) / 2
        covered(p, [(a, foot, low), (b, foot, low), (b, y, z), (a, y, z)], cover)
        covered(p, [(a, y, z), (b, y, z), (b, m, ridge), (a, m, ridge)], cover)
        for u, v in ((x0 - lip, x0), (x1, x1 + lip)) if p.level == 0 else ():  # underside of the verges
            u, v = (u, v) if a < b else (v, u)
            skinned(p, [(v, foot, low - 0.001), (u, foot, low - 0.001), (u, m, ridge - 0.001), (v, m, ridge - 0.001)], ("wood", 0.05, 0.3))
    triangle(p, [(x1, y0, eave), (x1, y1, eave), (x1, m, ridge)], wall)
    triangle(p, [(x0, y1, eave), (x0, y0, eave), (x0, m, ridge)], wall)


def footing(p, box, skip=""):
    """Close up a house on a slope stands on concrete, not on a stretched picture of its wall."""
    if p.level == 0:
        crate(p, box[0] - 0.002, box[1] - 0.002, box[2] + 0.002, box[3] + 0.002, LOW, 0.005, "concrete", None, skip)


# ---------------------------------------------------------------- 01: the tenement

def storeys(p, box, high, ground, wall, n, blank="", skip="", shift=0):
    """Ground floor of one wall, n - 1 floors of another; returns the height of the eaves."""
    walls(p, box, LOW, high, ground, 1, blank, skip, shift)
    walls(p, box, high, high * n, wall, n - 1, blank, skip, shift + 1)
    return high * n


def tenement(p):
    """Four storeys on the street, a wing and a back house round a narrow yard. The neighbour was bombed or pulled down: its
    wallpaper still hangs on the fire wall, and its plot holds coal sheds and washing."""
    L = p.level
    main, side = (-0.440, -0.405, -0.090, -0.200), (-0.090, -0.405, 0.180, -0.200)
    wing, back = (-0.440, -0.200, -0.250, 0.425), (-0.250, 0.255, 0.030, 0.425)
    top = storeys(p, main, 0.064, "brick", "brick", 4, skip="fr")
    walls(p, main, LOW, 0.064, "grey", skip="rbl")  # shops, plastered over
    walls(p, main, 0.064, top, "brick", 3, skip="rbl", shift=1)
    ridge = top + 0.078
    steep_roof(p, main, top, ridge, "slate", "brick")
    low = storeys(p, side, 0.059, "brick", "cream", 4, blank="r", skip="l")
    peak = low + 0.072
    steep_roof(p, side, low, peak, "oldtile", "brick")
    x = main[2]
    skinned(p, [(x, main[1], low - 0.01), (x, main[3], low - 0.01), (x, main[3], top), (x, main[1], top)], plain(p, "brick", 0.2, 0.03))
    c = storeys(p, wing, 0.060, "brick", "brick", 4, skip="f", shift=2)
    crest = c + 0.056
    gable_roof(p, (wing[0], wing[1] - 0.052, wing[2], wing[3]), c, crest, "felt", "brick", True, 0.008)
    d = storeys(p, back, 0.060, "stone", "grey", 3, skip="l")
    gable_roof(p, back, d, d + 0.050, "rust", "grey", lip=0.008)

    for box, skip in ((main, "rb"), (side, "l"), (wing, "f"), (back, "l")):
        footing(p, box, skip)

    # Chimneys: the more hearths, the poorer the house.
    m = (main[1] + main[3]) / 2
    flue(p, main[0] + 0.020, m, ridge - 0.045, ridge + 0.040, 0.026, 0.074, 3, far=True)
    flue(p, -0.268, m, ridge - 0.045, ridge + 0.040, 0.026, 0.074, 3)
    flue(p, -0.090, m, peak - 0.030, ridge + 0.040, 0.028, 0.080, 4, far=True)
    flue(p, side[2] - 0.016, m, peak - 0.045, peak + 0.040, 0.026, 0.060, 2, far=True)
    for y in (0.050, 0.240, 0.405):
        flue(p, -0.345, y, crest - 0.035, crest + 0.036, 0.056, 0.024, 2, far=y > 0.4)
    flue(p, -0.080, 0.340, d + 0.02, d + 0.086, 0.044, 0.024, 2)
    for x in (-0.355, -0.180):
        dormer(p, stand(x, main[1] + 0.018, 0, top + 0.014), 0.036, 0.028, 0.76, "slate", "brick")
    dormer(p, stand(0.045, side[1] + 0.018, 0, low + 0.013), 0.036, 0.028, 0.70, "oldtile", "brick")

    # Street front: string course, passage to the yard, shops, doors.
    for box, z, wide in ((main, 0.0625, 0.350), (side, 0.0575, 0.270)):
        picture(p, box, "f", 0.5, z, wide, 0.006, ("concrete", 0.4, 0.1, (0.1, 0.4)), 0.005)
    picture(p, main, "f", 0.125, LOW, 0.074, 0.056 - LOW, cell("wide", 4, 8, rows=(0.0, 1.0 + 0.03 / 0.056)))
    picture(p, main, "f", 0.375, 0.0, 0.032, 0.052, cell("entries", 1, 16))
    picture(p, main, "f", 0.875, 0.0, 0.074, 0.056, cell("wide", 5, 8))
    picture(p, side, "f", 0.170, 0.0, 0.072, 0.056, cell("arches", 3, 8))
    picture(p, side, "f", 0.500, 0.0, 0.032, 0.050, cell("entries", 0, 16))
    awning(p, main, "f", 0.01, 0.24, 0.060, 0.034, 9, False)
    for f, k in ((0.5, 10), (0.833, 13)):
        window(p, side, "f", f, 0.059 * (2 if k == 10 else 1) + 0.016, k, 0.032, 0.030)

    # The fire wall: one square of old paint or paper for every lost room, the line of the stairs, two raking shores.
    papers = ("turquoise", "pink", "sage", "yellow", "white", "orange", "pink", "turquoise")
    for k, name in enumerate(papers):
        i, j = k % 2, k // 2
        if (i, j) != (1, 3):
            picture(p, side, "r", 0.27 + 0.46 * i, 0.059 * j + 0.005, 0.082, 0.046, plain(p, name, 0.082, 0.046), 0.0015)
    at, wide, _ = facing(side, "r")
    if L < 2:
        skinned(p, [at(wide * 0.47, -0.003, LOW), at(wide * 0.55, -0.003, LOW), at(wide * 0.55, -0.003, low + 0.03), at(wide * 0.47, -0.003, low + 0.03)], ("bark", 0.02, 0.1))
        for f in (0.16, 0.84):  # shores
            rod(p, at(wide * f, -0.105, LOW), at(wide * f, -0.001, 0.150), 0.012, "wood")
            if L == 0:
                rod(p, at(wide * f, -0.105, LOW), at(wide * f, -0.001, 0.085), 0.009, "wood")
    # Iron stairs: on the street front, and as the only way up from the yard.
    escape(p, side, "f", 0.64, 0.97, (0.059, 0.118, 0.177), 0.032)
    escape(p, side, "b", 0.06, 0.62, (0.059, 0.118, 0.177), 0.038)
    for j in range(4):
        picture(p, side, "b", 0.50 if j % 2 else 0.17, 0.059 * j, 0.030, 0.046, cell("entries", (2, 1, 13, 1)[j], 16))
    # Sheet-iron closets stuck to the wing, one on each landing.
    if L < 2:
        crate(p, wing[2], -0.015, wing[2] + 0.030, 0.030, LOW, 0.205, plain(p, "planks", 0.04, 0.06), None, "l")
        covered(p, [(wing[2] + 0.036, -0.019, 0.203), (wing[2] + 0.036, 0.034, 0.203), (wing[2], 0.034, 0.216), (wing[2], -0.019, 0.216)], "rust")
        for z in (0.0, 0.060, 0.120):
            skinned(p, [(wing[2] + 0.032, -0.004, z + 0.004), (wing[2] + 0.032, 0.020, z + 0.004), (wing[2] + 0.032, 0.020, z + 0.048), (wing[2] + 0.032, -0.004, z + 0.048)], cell("entries", 14, 16))
    door(p, wing, "r", 0.60, 2, hood="tin")
    door(p, back, "f", 0.35, 3, hood="tin")
    picture(p, back, "f", 0.80, 0.0, 0.070, 0.050, cell("wide", 1, 8))

    # The empty plot: hoarding of old boards on the street, coal sheds along the far side, washing, rubble.
    court(p, [(0.182, -0.396), (0.440, -0.396), (0.440, -0.060)], "planks", 0.050, ((0, 0.62, 0.070, cell("wide", 6, 8)),), 0.005)
    sheds = (0.355, -0.055, 0.440, 0.405)
    leanto(p, sheds, "l", 0.044, 0.060, "planks", "tin", blank="l", back=True)
    for k in range(6):
        picture(p, sheds, "l", (k + 0.5) / 6, 0.0, 0.028, 0.040, cell("entries", (2, 14, 3, 2, 9, 2)[k], 16))
    if L < 2:
        rubble = "plain", 0.05, 2 / 16 + 0.004
        for x, y, r, high, skin in ((0.322, 0.250, 0.026, 0.022, SOOT), (0.262, -0.300, 0.050, 0.036, rubble), (0.312, -0.262, 0.036, 0.026, rubble), (0.250, -0.240, 0.026, 0.016, rubble)):
            lathe(p, x, y, [(r, -0.02), (r * 0.5, high * 0.75), (0, high)] if L == 0 else [(r, -0.02), (0, high)], 5 if L == 0 else 4, *skin, turn=x * 9)
        for k, (x, y, z) in enumerate(((0.300, -0.315, 0.010), (0.238, -0.268, 0.012), (0.340, -0.225, 0.004), (0.285, -0.215, 0.002)) if L == 0 else ()):
            crate(p, -0.010, -0.006, 0.010, 0.006, -0.01, z + 0.006, ("plain", 0.04, 0.004), ("plain", 0.04, 0.004), at=stand(x, y, 50 * k))
        if L == 0:  # beams of the lost floors
            rod(p, (0.215, -0.335, 0.004), (0.300, -0.255, 0.040), 0.008, "wood")
            rod(p, (0.225, -0.245, 0.004), (0.315, -0.300, 0.034), 0.008, "wood")
    line(p, (-0.250, 0.110), (0.100, 0.150), 0.120, 0)
    line(p, (-0.250, 0.190), (0.100, 0.155), 0.165, 3)
    pole(p, 0.102, 0.152, 0.180)
    laundry(p, (0.115, 0.060), (0.325, 0.020), 0, 0.046, 2)
    laundry(p, (0.110, 0.330), (0.320, 0.370), 0, 0.046, 5)
    outhouse(p, 0.080, 0.270, 0, "planks", "rust")
    tree(p, 0.230, -0.120, 0.060, 1)
    if L == 0:
        at = stand(0.200, 0.200, 40)  # coal cart
        crate(p, -0.014, -0.026, 0.014, 0.026, 0.010, 0.022, "wood", SOOT, at=at, under="wood")
        for s in (-1, 1):
            rod(p, at(s * 0.011, 0.020, 0.013), at(s * 0.011, 0.056, 0.002), 0.004, "wood")
            wheel(p, at, s * 0.017, -0.004, 0.012, 0)
        for x, y in ((0.040, -0.150), (0.058, -0.158)):  # dustbins
            lathe(p, x, y, [(0.008, LOW), (0.008, 0.018)], 6, "silo", 0.1, cap="steel")
        aerial(p, -0.220, m, ridge - 0.004, 0.050)
        aerial(p, -0.345, 0.150, crest - 0.004, 0.050)
        aerial(p, 0.100, m, peak - 0.004, 0.050)
        p.deepen(DEEP)
    patch(p, [(-0.445, -0.440), (0.440, -0.440), (0.440, 0.425), (-0.445, 0.425)], "gravel", edge=False, far=True)
    patch(p, [(0.185, -0.390), (0.435, -0.390), (0.435, -0.060), (0.350, 0.400), (0.185, 0.400)], "earth", 0.002, True, edge=False)
    if L < 2:
        kerb = ("concrete", 0.6, 0.1)
        crate(p, -0.445, -0.442, 0.442, -0.4385, LOW, 0.003, kerb, kerb)


# ---------------------------------------------------------------- 02: the emergency estate

def prefab(p, x, y, wall, cover, turn, k):
    """Bungalow out of a factory: low roof, wide window, porch, stove pipe."""
    box = (x - 0.085, y - 0.072, x + 0.085, y + 0.072) if not turn else (x - 0.072, y - 0.080, x + 0.072, y + 0.080)
    top = 0.054
    walls(p, box, LOW, top, wall, 1, shift=k)
    ridge = top + 0.030
    gable_roof(p, box, top, ridge, cover, wall, turn, 0.010)
    if p.level < 2:
        crate(p, box[0] - 0.002, box[1] - 0.002, box[2] + 0.002, box[3] + 0.002, LOW, 0.007, "concrete", None)
    door(p, box, "f", 0.50, (12, 3, 0, 1)[k % 4], 0.028, 0.040, hood=cover)
    if p.level < 2:
        at = stand(x + 0.030, y + 0.020)
        rod(p, at(0, 0, 0.060), at(0, 0, 0.112), 0.010, "steel")


def nissen(p, box, r, k):
    """Half-round hut of corrugated iron on a low wall, its ends boarded up. The ridge runs along x."""
    x0, y0, x1, y1 = box
    n, m, half = (8, 6, 4)[p.level], (y0 + y1) / 2, (y1 - y0) / 2
    ring = [(m - half * math.cos(math.pi * i / n), 0.010 + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    lip = 0.006 if p.level == 0 else 0
    for i, ((a, b), (c, d)) in enumerate(zip(ring, ring[1:])):  # one seed for all, so that the corrugations run on over the hut
        skin = cover_skin(p, "rust" if i in (1, n - 2) and p.level < 2 else "tin", x1 - x0, math.pi * r, 0.02)
        skinned(p, [(x0 - lip, a, b), (x1 + lip, a, b), (x1 + lip, c, d), (x0 - lip, c, d)], (*skin, (1 - (i + 1) / n, 1 - i / n)))
    crate(p, *box, LOW, 0.010, "concrete")
    strip, repeat, s, (t0, t1) = plain(p, "paintplanks", 2 * half, r)
    for x, way in ((x1, 1), (x0, -1)):
        o = [ring[0], *ring[:0:-1]][::way]
        p.face([(x, *q) for q in o], [p.sheet.uv(strip, s + repeat * (q[0] - y0) / (2 * half), t1 + (t0 - t1) * q[1] / (r + 0.01)) for q in o])
    for side in "lr":
        picture(p, box, side, 0.5, 0.0, 0.028, 0.046, cell("entries", k, 16))
        for f in (0.22, 0.78) if p.level == 0 else ():
            window(p, box, side, f, 0.016, 0, 0.024, 0.022)
    if p.level < 2:
        rod(p, (x0 + 0.06, m + 0.012, r - 0.006), (x0 + 0.06, m + 0.012, r + 0.046), 0.010, "steel")


def estate(p):
    """Wooden barrack of two floors and, before it, factory-made bungalows and an iron hut; one pump and one allotment for all."""
    L = p.level
    main, porch = (-0.425, 0.215, 0.425, 0.405), (-0.075, 0.130, 0.075, 0.215)
    top, ridge = 0.134, 0.206
    walls(p, main, LOW, top, "planks", 2)
    gable_roof(p, main, top, ridge, "felt", "planks")
    walls(p, porch, LOW, top, "planks", 2, blank="frl" if L < 2 else "", skip="b")
    gable_roof(p, (porch[0], porch[1], porch[2], 0.310), top, ridge - 0.012, "felt", "paintplanks", True, 0.010)
    if L < 2:  # rubble footing and a pale band between the floors
        crate(p, main[0] - 0.003, main[1] - 0.003, main[2] + 0.003, main[3] + 0.003, LOW, 0.012, "stone", None)
        for j in range(2):
            z = 0.018 + 0.066 * j
            for side in "fblr":  # casements over the painted holes, which the far level keeps
                n = bays(p, main, side, "planks")
                for k in range(n):
                    if side != "f" or k not in (3, 4):  # the porch stands there
                        window(p, main, side, (k + 0.5) / n, z, 13 if (j * 3 + k) % 7 == 2 else 0, 0.040, 0.034)
        window(p, porch, "f", 0.5, 0.084, 12, 0.050, 0.032)
        for f in (0.33, 0.67):  # shutters stand open beside the lit stair window
            picture(p, porch, "f", 0.5 + (f - 0.5) * 1.5, 0.084, 0.018, 0.032, cell("panes", 14, 16))
    door(p, porch, "f", 0.5, 6, 0.042, 0.052, hood="tin")
    # Gallery and stair to the upper rooms, one half of the house only.
    escape(p, main, "f", 0.60, 0.98, (0.066,), 0.040, "wood")
    for f in (0.750, 0.875):
        picture(p, main, "f", f, 0.067, 0.028, 0.046, cell("entries", 2 if f < 0.8 else 3, 16), 0.005)
    m = (main[1] + main[3]) / 2
    for i, x in enumerate((-0.330, -0.165, 0.165, 0.330)):
        flue(p, x, m, ridge - 0.030, ridge + 0.044, 0.036, 0.026, 2, far=i in (0, 3))
    # Patches on the tar paper.
    for x0, x1, f, g, cover in ((-0.27, -0.21, 0.05, 0.62, "rust"), (0.22, 0.29, 0.30, 0.92, "tin")):
        if L < 2:
            q = [(x, main[1] + 0.095 * t, top + (ridge - top) * t + 0.002) for x, t in ((x0, f), (x1, f), (x1, g), (x0, g))]
            covered(p, q, cover)

    # Bungalows along the street, each of another make.
    for k, (x, y, wall, cover, turn) in enumerate(((-0.342, -0.330, "cream", "felt", False), (-0.128, -0.322, "sage", "rust", True),
                                                  (0.090, -0.330, "grey", "tin", False), (0.330, -0.322, "paintplanks", "cement", True))):
        prefab(p, x, y, wall, cover, turn, k)
    nissen(p, (-0.425, -0.170, -0.165, -0.020), 0.078, 3)
    nissen(p, (-0.425, 0.030, -0.215, 0.160), 0.066, 2)

    pump(p, -0.045, -0.050, 15)
    if L < 2:
        crate(p, -0.085, -0.105, -0.005, -0.015, LOW, 0.003, "concrete", ("concrete", 0.1, 0.1))
    beds(p, (0.110, -0.185, 0.415, -0.085), (0, 7, 1, 4, 3, 0))
    beds(p, (0.110, -0.055, 0.300, 0.045), (1, 0, 2, 6))
    fence(p, [(0.095, -0.205), (0.430, -0.205), (0.430, 0.080)], 0.026)
    leanto(p, (0.325, -0.045, 0.415, 0.030), "f", 0.040, 0.052, "planks", "rust", blank="f", back=True)
    picture(p, (0.325, -0.045, 0.415, 0.030), "f", 0.5, 0.0, 0.026, 0.036, cell("entries", 3, 16))
    outhouse(p, -0.120, 0.080, 0)
    outhouse(p, -0.155, 0.080, 0, "paintplanks", "rust")
    laundry(p, (0.105, 0.105), (0.290, 0.095), 0, 0.046, 1)
    laundry(p, (-0.250, -0.215), (-0.045, -0.205), 0, 0.042, 4)
    woodpile(p, (0.330, 0.090, 0.415, 0.115), 0.032, "tin")
    tree(p, 0.030, 0.060, 0.058, 3)
    pole(p, -0.018, -0.420, 0.150)
    pole(p, 0.092, 0.150, 0.170)
    a, b = (-0.018, -0.420, 0.140), (0.092, 0.150, 0.160)
    wire(p, a, b, 0.030, True)
    if L == 0:
        for q in ((-0.128, -0.330, 0.082), (0.090, -0.330, 0.082)):
            wire(p, a, q)
        for q in ((0.060, 0.126, 0.135), (0.300, 0.198, 0.122)):
            wire(p, b, q)
        for x, y in ((0.015, -0.062), (0.005, -0.045)):
            lathe(p, x, y, [(0.005, -0.01), (0.007, 0.012)], 5, "silo", 0.1, cap="steel")
        aerial(p, 0.250, m, ridge - 0.004, 0.050)
        aerial(p, 0.090, -0.330, 0.080, 0.045)
        lathe(p, 0.230, 0.150, [(0.028, -0.02), (0.016, 0.014), (0, 0.020)], 6, *SOOT)
        p.deepen(DEEP)
    patch(p, [(-0.440, -0.435), (0.440, -0.435), (0.440, 0.420), (-0.440, 0.420)], "earth", edge=L == 0, far=True)
    patch(p, [(-0.440, -0.435), (0.440, -0.435), (0.440, -0.412), (-0.440, -0.412)], "gravel", 0.002, edge=False)


def build(variant):
    """Homes of the city's poor from Glasgow and the Bronx to Magnitogorsk, 1946 to about 1990: the old tenement, and the huts
    put up for a few years that stood for forty."""
    def one(sheet, level):
        p = Part(sheet, level)
        (tenement, estate)[variant - 1](p)
        return p.done()
    return one
