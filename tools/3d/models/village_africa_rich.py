"""The models village_africa_rich 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *

TRIM = ("concrete", 0.1, 0.1, (0.05, 0.4))


def painted(p, o):
    """Slope of faded green sheets: bottom left, bottom right, top right, and top left unless it ends in a point. The ribs are those of
    the green yard gate, which cannot repeat, so the slope is cut into bands."""
    long = math.dist(o[0], o[1])
    side = [(b - a) / long for a, b in zip(o[0], o[1])]
    foot = [sum((c - a) * s for a, c, s in zip(o[0], q, side)) for q in o]
    up = [c - a - s * foot[-1] for a, c, s in zip(o[0], o[-1], side)]
    whole = list(zip(foot, (0, 0, 1, 1)))
    start, end = min(foot), max(foot)  # beside a valley the top reaches further than the foot
    n = max(1, round((end - start) / (0.1 if p.level < 2 else 0.2)))
    step = (end - start) / n
    for k in range(n):
        shape = whole
        for value, way in ((start + step * k, 1), (start + step * (k + 1), -1)):
            out = []
            for (a, b), (c, d) in zip(shape, shape[1:] + shape[:1]):
                u, v = (a - value) * way, (c - value) * way
                if u >= -1e-7:
                    out.append((a, b))
                if u * v < -1e-12:
                    f = u / (u - v)
                    out.append((value, b + (d - b) * f))
            shape = out
        if len(shape) > 2:
            place = lambda u: (6.068 + 0.446 * (k % 2) + 0.42 * ((u - start) / step - k)) / 8  # one leaf of the gate to a band
            p.face([tuple(a + s * u + r * v for a, s, r in zip(o[0], side, up)) for u, v in shape],
                   [p.sheet.uv("wide", place(u), 0.84 - 0.68 * v) for u, v in shape])


def hips(p, box, bay, eave, pitch, lip=0.012):
    """Hipped roof over box with a lower one over bay, the room that stands forward at its right end, both of one pitch."""
    lip = 0 if p.level == 2 else lip
    x0, y0, x1, y1 = box[0] - lip, box[1] - lip, box[2] + lip, box[3] + lip
    low, m = eave - pitch * lip, (y1 - y0) / 2
    top = low + pitch * m
    a, b = (x0 + m, y0 + m, top), (x1 - m, y0 + m, top)
    painted(p, [(x0, y0, low), (x1, y0, low), b, a])
    painted(p, [(x1, y1, low), (x0, y1, low), a, b])
    painted(p, [(x1, y0, low), (x1, y1, low), b])
    painted(p, [(x0, y1, low), (x0, y0, low), a])
    u, v = bay[0] - lip, bay[1] - lip
    h = (x1 - u) / 2
    c, d = (u + h, v + h, low + pitch * h), (u + h, y0 + h, low + pitch * h)
    painted(p, [(u, v, low), (x1, v, low), c])
    painted(p, [(x1, v, low), (x1, y0, low), d, c])
    painted(p, [(u, y0, low), (u, v, low), c, d])
    if p.level == 0:  # caps on ridges and hips
        for q, r in ((a, b), (c, d), ((x0, y0, low), a), ((x0, y1, low), a), ((x1, y1, low), b), (d, b), ((u, v, low), c), ((x1, v, low), c)):
            rod(p, q, r, 0.0045, "silo")
        rod(p, (x0, y0, low - 0.002), (u, y0, low - 0.002), 0.005, "silo")
    return top


def pierced(p, a, b, z, high=0.020):
    """Low wall of pierced blocks, seen from both sides."""
    if p.level == 2:
        return
    c, d, e, f = *beside(a, b, 0.0025), *beside(b, a, 0.0025)
    for u, v in ((c, d), (e, f)):
        upright(p, u, v, z, z + high, ("screen", math.dist(a, b), 0.0))
    skinned(p, [(*q, z + high) for q in (c, d, e, f)], TRIM)


def column(p, x, y, z0, z1, w=0.005):
    crate(p, x - w, y - w, x + w, y + w, z0, z1, ("concrete", 0.03, 0.2), skip="" if p.level == 0 else "br")


def tracks(p, x, y0, y1, gap=0.013, wide=0.011):
    """Two strips of concrete for the wheels of a car."""
    if p.level < 2:
        for s in (-gap, gap):
            skinned(p, [(x + s - wide / 2, y0, 0.003), (x + s + wide / 2, y0, 0.003), (x + s + wide / 2, y1, 0.003), (x + s - wide / 2, y1, 0.003)],
                    ("concrete", 0.05, 0.1, (0.5, 0.9)))


def bungalow(p):
    """Bungalow under a hipped roof of painted tin, its corner cut out for a veranda; carport, water tower, clipped hedge."""
    L = p.level
    rear, bay, porch = (-0.200, 0.020, 0.020, 0.140), (0.020, -0.120, 0.160, 0.140), (-0.200, -0.080, 0.020, 0.020)
    patch(p, [(-0.285, -0.170), (-0.180, -0.205), (0.235, -0.215), (0.285, -0.150), (0.285, 0.090), (0.225, 0.215), (0.110, 0.255), (-0.190, 0.255), (-0.295, 0.150)], "earth")
    high = 0.068
    for box, skip, blank in ((rear, "r", ""), (bay, "", "l")):
        if L == 0:
            crate(p, *box, DEEP, 0.0, "concrete", skip=skip)
        # A hair lower than the roof, which would else share its edge with them.
        walls(p, box, 0.0 if L == 0 else -0.03, high - (0.0015 if L < 2 else 0), "sandrender", skip=skip, blank=blank)
    ridge = hips(p, (-0.200, -0.080, 0.160, 0.140), bay, high, 0.60)
    if L < 2:
        crate(p, *porch, DEEP if L == 0 else -0.03, 0.010, "concrete", "concrete", skip="br")
        x, y = porch[0] + 0.006, porch[1] + 0.006
        for u, v in ((x, y), (-0.095, y), (x, 0.012))[:3 if L == 0 else 2]:
            column(p, u, v, 0.010, high)
        pierced(p, (x, y), (-0.095, y), 0.010)
        pierced(p, (x, 0.016), (x, y), 0.010)
    door(p, rear, "f", 0.62, 1, 0.048, 0.052)
    window(p, bay, "l", 0.70, 0.020, 12, 0.044, 0.030)
    door(p, rear, "b", joint(p, rear, "b", "sandrender", 1), 0)
    # Carport.
    roof = (0.172, -0.070, 0.268, 0.060)
    crate(p, *roof, 0.054, 0.0585, TRIM, cover_skin(p, "tin", 0.13, 0.10), skip="" if L < 2 else "lb", under="concrete" if L == 0 else None)
    if L < 2:
        for x, y in ((0.262, -0.064), (0.262, 0.054), (0.178, 0.054))[:3 - L]:
            rod(p, (x, y, -0.03), (x, y, 0.055), 0.008, "silo")
    tracks(p, 0.220, -0.200, 0.055)
    pickup(p, 0.220, -0.098, 0, 0)
    water_tower(p, -0.255, 0.085, 0.125, 0.025)
    if L == 1:  # it has two legs there, one behind the other as the camera sees them
        for s in (-1, 1):
            rod(p, (-0.255 + s * 0.025, 0.085 - s * 0.025, -0.03), (-0.255 + s * 0.020, 0.085 - s * 0.020, 0.065), 0.008, "steel")
    # Garden.
    for a, b in (((-0.272, -0.165), (-0.110, -0.190)), ((-0.050, -0.192), (0.170, -0.197)), ((-0.278, 0.030), (-0.274, -0.150))):
        hedge(p, a, b, 0.026, 0.020)
    if L < 2:
        skinned(p, [(-0.090, -0.200, 0.003), (-0.066, -0.200, 0.003), (-0.045, -0.080, 0.003), (-0.069, -0.080, 0.003)], ("concrete", 0.05, 0.1))
    beds(p, (-0.195, -0.108, -0.085, -0.090), (5,), turn=True)
    tree(p, -0.170, 0.225, 0.060, 1)
    # Room of the servants behind the house.
    quarters = (0.045, 0.190, 0.150, 0.245)
    leanto(p, quarters, "b", 0.040, 0.050, "sandrender", "rust", back=True)
    picture(p, (quarters[0], quarters[1], quarters[2], quarters[3]), "l", 0.5, 0.0, 0.024, 0.036, cell("entries", 3, 16))
    if L == 0:
        beds(p, (0.030, -0.146, 0.150, -0.128), (5,), turn=True)
        aerial(p, 0.010, 0.030, ridge - 0.004, 0.050)
        rod(p, (-0.255, 0.085, 0.066), (-0.200, 0.085, 0.060), 0.004, "steel")
        laundry(p, (-0.085, 0.215), (0.020, 0.210), seed=3)
        for x in (-0.102, -0.054):  # posts of the garden gate
            crate(p, x - 0.005, -0.198, x + 0.005, -0.188, -0.03, 0.032, ("concrete", 0.03, 0.2), "concrete")
        tree(p, 0.250, 0.150, 0.044, 2)
        lathe(p, -0.206, -0.070, [(0.017, -0.01), (0.015, 0.017), (0, 0.030)], 6, "garden", 0.98 / 8, 5.01 / 8)  # a bush in flower
        shrub(p, -0.215, -0.140, 0.015)
        shrub(p, 0.000, -0.150, 0.014)


def trader(p):
    """Two storeys of concrete with a loggia between tall columns, tank over the head of the stair; walled yard with a generator shed."""
    L = p.level
    main, wing = (-0.140, -0.010, 0.080, 0.140), (0.080, 0.020, 0.200, 0.140)
    patch(p, [(-0.245, -0.215), (-0.215, -0.240), (0.225, -0.240), (0.255, -0.210), (0.255, 0.140), (0.215, 0.175), (-0.205, 0.175), (-0.245, 0.140)], "earth")
    first = 0.066
    top = block(p, main, "sky", 2, high=first, parapet=0.012)
    low = block(p, wing, "cement", high=0.062, blank="l", parapet=0.010)
    # Loggia: balcony under a slab that reaches out from the roof.
    front = main[1] - 0.042
    balcony(p, main, "f", 0.0, 1.0, first, 0.038, "rail")
    eave = 2 * first - 0.002  # block() counts the parapet to its roof at level 2
    crate(p, main[0] - 0.008, front - 0.006, main[2] + 0.008, main[1] - 0.0005, eave, eave + 0.014, TRIM, "concrete", skip="b" if L else "",
          under="concrete" if L == 0 else None)
    for k in range(4 - L):
        x = main[0] + 0.004 + 0.212 * k / (3 - L)
        column(p, x, front, -0.03, eave, 0.0045)
    if L < 2:
        crate(p, main[0], front - 0.004, main[2], main[1], -0.03, 0.007, TRIM, "concrete", skip="b")
    f = joint(p, main, "f", "sky", 1)
    door(p, main, "f", f, 5, 0.034, 0.050)
    picture(p, main, "f", f, first, 0.046, 0.048, cell("entries", 8, 16))
    door(p, wing, "f", 0.5, 0, 0.048, 0.050)
    # Head of the stair with the tank on it.
    head = (0.005, 0.062, 0.072, 0.132)
    block(p, head, "limewash", z=top, high=0.046, blank="frbl", parapet=0.005)
    picture(p, head, "l", 0.5, top, 0.026, 0.040, cell("entries", 4, 16))
    tank(p, 0.038, 0.097, top + 0.046, "black", 0.022, 0.034, legs=0.010)
    if L == 0:
        aerial(p, -0.115, 0.115, top, 0.080)
    elif L == 1:
        rod(p, (-0.115, 0.115, top), (-0.115, 0.115, top + 0.080), 0.004, "steel")
        rod(p, (-0.137, 0.115, top + 0.073), (-0.093, 0.115, top + 0.073), 0.004, "steel")
    dish(p, -0.060, 0.090, top, 20, 0.020)
    laundry(p, (0.105, 0.085), (0.185, 0.085), low, 0.034, 1)
    # Yard.
    court(p, [(-0.225, 0.150), (-0.225, -0.215), (0.235, -0.215), (0.235, 0.150)], "sandrender", 0.036,
          ((1, 0.66, 0.072, cell("wide", 6, 8)), (1, 0.32, 0.032, cell("entries", 4, 16))))
    tracks(p, 0.079, -0.210, -0.070)
    car(p, 0.079, -0.115, 0, 4)
    shed_ = (0.160, -0.195, 0.222, -0.125)
    leanto(p, shed_, "l", 0.040, 0.050, "cement", "rust", blank="l", back=True)
    picture(p, shed_, "l", 0.5, 0.0, 0.030, 0.036, cell("entries", 15, 16))
    if L == 0:
        rod(p, (0.205, -0.140, 0.044), (0.205, -0.140, 0.072), 0.006, "steel")
        rod(p, (0.205, -0.140, 0.070), (0.205, -0.128, 0.076), 0.006, "steel")
        tank(p, 0.146, -0.180, 0.0, "drum", 0.0095, 0.026)
        crate(p, -0.148, 0.060, -0.140, 0.082, first + 0.010, first + 0.024, cell("coats", 5, 16), cell("coats", 5, 16))
        shrub(p, -0.200, -0.080, 0.016)
        shrub(p, -0.020, -0.195, 0.014)
        tree(p, -0.195, 0.120, 0.046, 3)
        beds(p, (-0.205, -0.055, -0.170, 0.060), (0, 4))
    palm_tree(p, -0.180, -0.150, 0.120, 0.066)
    beds(p, (-0.135, -0.082, -0.060, -0.062), (5,), turn=True)


def build(variant):
    """Homes of traders, officials and big farmers south of the Sahara, 1950s to about 2000."""
    def one(sheet, level):
        p = Part(sheet, level)
        (bungalow, trader)[variant - 1](p)
        return p.done()
    return one
