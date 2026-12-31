"""The models town_africa_mid 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *
from villages import _bare
from models.village_africa_mid import drums, mango, mend, stall

FLOOR = 0.066  # a storey in town
EDGE = ("concrete", 0.1, 0.1, (0.05, 0.4))


# ---------------------------------------------------------------- walls and roofs along any line

def line(a, b):
    """Frame of a wall from a to b, a on the left seen from outside: at(u along it, v inwards, w up), and its length."""
    long = math.dist(a, b)
    c, s = (b[0] - a[0]) / long, (b[1] - a[1]) / long
    return (lambda u, v, w: (a[0] + c * u - s * v, a[1] + s * u + c * v, w)), long


def wall(p, a, b, z0, z1, name, n=None, shift=0):
    """One storey from a to b with n painted windows, 0 for a bare wall. A wall that starts at 0 gets its foot in the ground."""
    at, long = line(a, b)
    if z0 == 0 and p.level == 0:
        upright(p, a, b, DEEP, 0.0, "concrete")
    elif z0 == 0:
        z0 = -0.03
    n = round(long / 0.093) if n is None else n
    if not n:
        return _bare(p, at, 0, long, z0, z1, name)
    strip, first, count, _ = p.sheet.walls[name]
    done = 0
    while done < n:
        m = min(count, n - done)
        u, v = long * done / n, long * (done + m) / n
        start = first + (shift + done) % (count - m + 1)
        skinned(p, [at(u, 0, z0), at(v, 0, z0), at(v, 0, z1), at(u, 0, z1)], sunk((strip, m / 16, start / 16), z0, z1))
        done += m


def on(p, a, b, u, z, wide, high, skin, out=0.004):
    """Picture on the wall a-b, its middle u from a; unlike villages.picture it also shows at level 2."""
    at, _ = line(a, b)
    u -= wide / 2
    skinned(p, [at(u, -out, z), at(u + wide, -out, z), at(u + wide, -out, z + high), at(u, -out, z + high)], skin)


def slope(p, points, cover):
    """Roof face of any convex outline; its first two points are the eaves."""
    a, b = (np.array(q, float) for q in points[:2])
    way = (b - a) / np.linalg.norm(b - a)
    us = [float(np.dot(np.array(q) - a, way)) for q in points]
    vs = [float(np.linalg.norm(np.array(q) - a - way * u)) for q, u in zip(points, us)]
    long, deep = max(us) - min(us), max(vs)
    strip, repeat, s = cover_skin(p, cover, long, deep, abs(points[0][0] + points[0][1] * 1.7))
    p.face(points, [p.sheet.uv(strip, s + repeat * (u - min(us)) / long, 1 - v / deep) for u, v in zip(us, vs)])


def both(p, a, b, z0, z1, skin, thick=0.0012):
    """Thin upright sheet, seen from both sides."""
    upright(p, a, b, z0, z1, skin)
    upright(p, *beside(b, a, thick), z0, z1, skin)


def ledge(p, x0, y0, x1, y1, z, thick=0.006):
    """Concrete slab that sticks out of a wall to -y."""
    crate(p, x0, y0, x1, y1, z - thick, z, EDGE, EDGE, skip="b", under=EDGE if p.level < 2 else None)


# ---------------------------------------------------------------- 01: the corner with the shops

def corner_shops(p):
    """Two wings on a street corner under one tin roof: shops behind an arcade, a long balcony before the rooms above it, the
    corner cut off and carried up as a stepped front. Kitchen, stair, tank and washing in the yard."""
    L = p.level
    x0, x1, xm, y0, y1, ym = -0.335, 0.375, -0.115, -0.265, 0.375, -0.045
    cut, top, out = 0.075, 2 * FLOOR + 0.004, -0.345
    s, t = (x0, y0 + cut), (x0 + cut, y0)  # the cut corner
    patch(p, [(-0.425, -0.425), (0.425, -0.425), (0.425, 0.425), (-0.425, 0.425)], "earth", far=True)
    if L < 2:
        kerb = [(x0 - 0.074, y0 + 0.010), (x0 + 0.010, out - 0.014), (x1 + 0.008, out - 0.014), (x1 + 0.008, y0), t, s, (x0, y1), (x0 - 0.074, y1)]
        for a, b in ((7, 0), (0, 1), (1, 2), (2, 3), (6, 7)):
            upright(p, kerb[a], kerb[b], -0.03, 0.006, "concrete")
        for o in ((1, 2, 3, 4), (0, 1, 4, 5), (7, 0, 5, 6)):
            skinned(p, [(*kerb[k], 0.006) for k in o], "concrete")
    # Walls, shop floor in one colour and rooms in another.
    outline = ((s, t, 0, 1), (t, (x1, y0), 0, 7), ((x1, y0), (x1, ym), 0, 2), ((x1, ym), (xm, ym), 5, 5), ((xm, ym), (xm, y1), 4, 4),
               ((xm, y1), (x0, y1), 0, 2), ((x0, y1), s, 0, 6))
    for i, (a, b, low, high) in enumerate(outline):
        wall(p, a, b, 0, FLOOR, "ochre", low, i)
        wall(p, a, b, FLOOR, top, "limewash" if i else "ochre", high, i)
    # Roof over both wings; its corner is cut like the walls.
    d = 0.012 if L < 2 else 0.0
    rise = 0.062
    low, ridge = top - d * rise / 0.11, top + rise
    R, P, Q = ((x0 + xm) / 2, (y0 + ym) / 2, ridge), (x1 - 0.06, (y0 + ym) / 2, ridge), ((x0 + xm) / 2, y1 - 0.06, ridge)
    A, B = (x0 - d, y0 + cut, low), (x0 + cut, y0 - d, low)
    C, D, E = (x1 + d, y0 - d, low), (x1 + d, ym + d, low), (xm + d, ym + d, low)
    F, G = (xm + d, y1 + d, low), (x0 - d, y1 + d, low)
    for face_, cover in (((B, C, P, R), "tin"), ((G, A, R, Q), "rust"), ((D, E, R, P), "rust"), ((E, F, Q, R), "tin"), ((A, B, R), "tin"),
                         ((C, D, P), "tin"), ((F, G, Q), "rust")):
        slope(p, list(face_), cover)
    pitch = rise / 0.22
    mend(p, (x0, y0, xm, y1), ridge, pitch, ((0.100, 0.165, 0.35, 1.0, 1, "tin"), (0.060, 0.130, 0.0, 1.0, -1, "rust"), (0.250, 0.290, 0.0, 0.7, 1, "tin")), True)
    mend(p, (x0, y0, x1, ym), ridge, pitch, ((0.020, 0.090, 0.0, 1.0, -1, "tin"), (0.060, 0.120, 0.05, 0.9, 1, "rust"), (0.200, 0.250, 0.2, 1.0, -1, "tin")))
    # The stepped front on the corner, with a blank painted board.
    at, wide_ = line(s, t)
    for u, v, z, h in ((0.0, wide_, top - 0.004, 0.022), (wide_ * 0.2, wide_ * 0.8, top + 0.018, 0.018)):
        a, b = at(u, -0.013, 0)[:2], at(v, -0.013, 0)[:2]
        c, e = at(v, -0.003, 0)[:2], at(u, -0.003, 0)[:2]
        o = [a, b, c, e]
        for k in range(4 if L < 2 else 1):
            upright(p, o[k], o[(k + 1) % 4], z, z + h, plain(p, "ochre", math.dist(o[k], o[(k + 1) % 4]), h))
        if L == 2:
            upright(p, c, e, z, z + h, plain(p, "ochre", v - u, h))
        skinned(p, [(*q, z + h) for q in o], EDGE)
    if L < 2:
        on(p, s, t, wide_ / 2, top + 0.002, 0.070, 0.017, ("plain", 0.05, (p.sheet.walls["sky"][3] + 0.05) / 16, (0.1, 0.6)), 0.0145)
    on(p, s, t, wide_ / 2, 0.006, 0.066, 0.046, cell("wide", 4, 8))
    if L < 2:
        q = [at(-0.004, -0.050, 0.048), at(wide_ + 0.004, -0.050, 0.048), at(wide_, 0, 0.060), at(0, 0, 0.060)]
        slab(p, q, cell("cloth", 9, 16))
    # Shops along both streets.
    a, b = t, (x1, y0)
    if L == 2:
        for u in (0.11, 0.31, 0.51):
            on(p, a, b, u, 0.0, 0.16, 0.050, cell("wide", 4 + (u == 0.31), 8), 0.002)
    else:
        for i in range(6):
            on(p, a, b, 0.056 + i * 0.105, 0.006, 0.066, 0.045, cell("wide", (4, 5, 4, 4, 5, 4)[i], 8))
            if L == 0 and i < 5:
                on(p, a, b, 0.108 + i * 0.105, 0.006, 0.024, 0.045, cell("entries", (3, 10, 4, 9, 5)[i], 16))
    a, b = (x0, y1), s
    for i in range(5 if L < 2 else 2):
        u = 0.060 + i * (0.110 if L < 2 else 0.22)
        k = (5, 4, 5, 4, 4)[i]
        on(p, a, b, u, 0.0, 0.066, 0.048, cell("wide", k, 8))
    # Balcony on pillars along the main street, its tin roof carried on by the great roof.
    u0, u1, z = x0 + cut + 0.012, x1, FLOOR + 0.004
    ledge(p, u0, out, u1, y0, z, 0.008)
    n = 8
    for k in range(n if L < 2 else 0):
        x = u0 + 0.006 + (u1 - u0 - 0.012) * k / (n - 1)
        crate(p, x - 0.0065, out + 0.001, x + 0.0065, out + 0.014, -0.03, z - 0.008, plain(p, "ochre", 0.013, FLOOR), skip="" if L == 0 else "b")
        if L == 0 or k % 2 or k == 0:
            rod(p, (x, out + 0.005, z), (x, out + 0.005, top - 0.013), 0.007, "wood")
    for i, (a, b) in enumerate((((u0, out), (u1, out)), ((u1, out), (u1, y0)), ((u0, y0), (u0, out)))):
        both(p, a, b, z, z + 0.023, ("screen", math.dist(a, b) * 0.9, i * 0.3))
    roof = [(u0 - 0.006, out - 0.010, top - 0.016), (u1 + 0.010, out - 0.010, top - 0.016), (u1 + 0.010, y0, top - 0.001), (u0 - 0.006, y0, top - 0.001)]
    slab(p, roof, cover_skin(p, "rust", u1 - u0, 0.09))
    if L == 0:  # doors of the rooms stand on the balcony, wares and a bench below it
        for u in (0.099, 0.297, 0.495):
            on(p, t, (x1, y0), u, z, 0.026, 0.048, cell("entries", 15, 16))
        for x, k in ((-0.170, 1), (0.040, 6), (0.255, 0)):
            pile(p, x, y0 - 0.034, x + 0.030, y0 - 0.010, 0.018, k)
        crate(p, 0.135, y0 - 0.026, 0.185, y0 - 0.014, 0.006, 0.020, "wood", "wood")
    # Tin over the pavement of the side street.
    a, b = y0 + cut + 0.012, y1 - 0.030
    tin = [(x0 - 0.066, b, 0.046), (x0 - 0.066, a, 0.046), (x0, a, 0.060), (x0, b, 0.060)]
    slab(p, tin, cover_skin(p, "tin", b - a, 0.068))
    for k in range((6, 4, 0)[L]):
        y = a + 0.004 + (b - a - 0.008) * k / (5 if L == 0 else 3)
        rod(p, (x0 - 0.060, y, -0.03), (x0 - 0.060, y, 0.047), 0.007, "wood")
    if L < 2:  # painted boards on the blind ground floor of both ends
        paint_ = ("plain", 0.05, (p.sheet.walls["sky"][3] + 0.05) / 16, (0.1, 0.6))
        on(p, (x1, y0), (x1, ym), 0.110, 0.028, 0.080, 0.022, paint_)
        on(p, (xm, y1), (x0, y1), 0.110, 0.028, 0.080, 0.022, paint_)
        stall(p, (0.135, -0.410, 0.200, -0.375), 0.044, 0.054)
        car(p, -0.080, -0.395, 90, 5)
    if L == 0:
        stall(p, (0.245, -0.410, 0.300, -0.375), 0.042, 0.050)
        for x, y in ((x1 + 0.003, y0 + 0.006), (xm + 0.004, ym + 0.006)):  # downpipes
            rod(p, (x, y, -0.03), (x, y, top - 0.004), 0.005, "steel")
    corner_yard(p, xm, ym, x1, y1, z)


def corner_yard(p, xm, ym, x1, y1, z):
    """What stands behind the shops."""
    L = p.level
    leanto(p, (0.060, y1 - 0.095, x1, y1), "f", 0.046, 0.064, "cement", "rust", back=True)
    if L == 2:
        return
    court(p, [(x1 - 0.004, ym), (x1 - 0.004, y1 - 0.095)], "cement", 0.040, ((0, 0.45, 0.080, cell("wide", 6, 8)),))
    court(p, [(0.060, y1 - 0.004), (xm, y1 - 0.004)], "cement", 0.040)
    # Outside stair to a landing before the rooms.
    stair(p, 0.150, ym + 0.022, 90, 0.120, z, 0.036, "ochre")
    crate(p, -0.030, ym, 0.030, ym + 0.040, -0.03, z, plain(p, "ochre", 0.06, z), EDGE, skip="f")
    on(p, (x1, ym), (xm, ym), x1, z, 0.030, 0.050, cell("entries", 3, 16))
    x, y, z = 0.005, 0.205, 0.100
    tank(p, x, y, z if L else 0.0, "black", 0.028, 0.042, 0.0 if L else z)
    if L:  # villages.tank stands on a block of wood at this level, which looks like a tower
        slab(p, [(x - 0.028, y - 0.028, z), (x + 0.028, y - 0.028, z), (x + 0.028, y + 0.028, z), (x - 0.028, y + 0.028, z)], "wood")
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            rod(p, (x + a * 0.021, y + b * 0.021, -0.03), (x + a * 0.021, y + b * 0.021, z), 0.007, "steel")
    mango(p, 0.215, 0.135, 0.062, False)
    laundry(p, (-0.070, 0.090), (-0.070, 0.300), seed=1)
    if L == 0:
        aerial(p, -0.225, 0.150, 2 * FLOOR + 0.062, 0.055)
        aerial(p, 0.200, -0.155, 2 * FLOOR + 0.062, 0.045)
        drums(p, ((0.040, 0.262, "blue"), (0.066, 0.262, "drum")))
        pile(p, 0.320, 0.225, 0.350, 0.265, 0.022, 6)
        car(p, 0.315, 0.080, 90, 3)


# ---------------------------------------------------------------- 02: the walk-up flats

def flats(p, box, name, band, n, cover, screens, rise=0.17):
    """Three storeys of flats, front to -y: balconies as deep as a room between cross walls, painted parapets, screens of pierced
    blocks against the sun, and a low tin roof over it all. screens: (storey, bay). Returns the height of the ridge."""
    x0, y0, x1, y1 = box
    L, back, top = p.level, y0 + 0.056, 3 * FLOOR
    step = (x1 - x0) / n
    for j in range(3):
        z0, z1 = j * FLOOR, (j + 1) * FLOOR
        wall(p, (x0, back), (x1, back), z0, z1, name, n, j)
        wall(p, (x1, y1), (x0, y1), z0, z1, name, n, j + 1)
        # The parapet; at level 2 it is one solid block with the slab.
        low, high = z0 - 0.006 if j else -0.03, z0 + 0.025
        paint_ = plain(p, band, x1 - x0, 0.031)
        if L == 2:
            crate(p, x0, y0, x1, back, low, high, paint_, dark(p), skip="brl")
            continue
        if L == 0:
            for k in range(n):
                upright(p, (x0 + k * step, y0), (x0 + (k + 1) * step, y0), low, high, plain(p, band, step, 0.031))
        else:
            upright(p, (x0, y0), (x1, y0), low, high, paint_)
        upright(p, (x1, y0 + 0.004), (x0, y0 + 0.004), z0, high, paint_)
        skinned(p, [(x0, y0, high), (x1, y0, high), (x1, y0 + 0.004, high), (x0, y0 + 0.004, high)], EDGE)
        skinned(p, [(x0, y0, z0 + 0.001), (x1, y0, z0 + 0.001), (x1, back, z0 + 0.001), (x0, back, z0 + 0.001)], EDGE)
        if j:
            skinned(p, [(x0, back, low), (x1, back, low), (x1, y0, low), (x0, y0, low)], EDGE)
    for a, b in (((x1, y0), (x1, y1)), ((x0, y1), (x0, y0))):
        wall(p, a, b, 0, top, name, 0)
    if L < 2:
        for x, way in ((x0 + 0.0005, 1), (x1 - 0.0005, -1)):  # inner faces of the two end walls
            a, b = (x, y0), (x, back)
            upright(p, *((a, b) if way > 0 else (b, a)), 0, top, plain(p, name, 0.056, top))
        for k in range(1, n):
            x = x0 + k * step
            crate(p, x - 0.0035, y0 - 0.004, x + 0.0035, back, -0.03, top, plain(p, name, 0.03, top), skip="b", f=EDGE)
    for j, k in screens:
        a, b = x0 + k * step + 0.0035, x0 + (k + 1) * step - 0.0035
        z = j * FLOOR + 0.025
        if L == 2:
            upright(p, (a, y0 + 0.002), (b, y0 + 0.002), z, z + FLOOR - 0.031, ("screen", 0.09, k * 0.1))
            continue
        for i in range(2 if L == 0 else 1):  # two courses of blocks close up, so that they keep their size
            m = 2 if L == 0 else 1
            h = (FLOOR - 0.031) / m
            both(p, (a, y0 + 0.002), (b, y0 + 0.002), z + i * h, z + (i + 1) * h, ("screen", 0.075 * m / 1.5, k * 0.1), 0.002)
    if L == 0:  # soil pipes on the back wall
        for k in range(1, n, 2):
            x = x0 + k * step
            rod(p, (x, y1 + 0.003, -0.03), (x, y1 + 0.003, top - 0.004), 0.006, "steel")
    ridge = top + rise * (y1 - y0)
    gable_roof(p, box, top, ridge, cover, name, lip=0.016)
    return ridge


def stair_tower(p, x0, y0, x1, y1):
    """Open stair between the two blocks: flights that turn at the back, landings with parapets, a tank on its roof."""
    L, top, m = p.level, 3 * FLOOR + 0.040, (x0 + x1) / 2
    if L == 2:
        for j in range(3):  # a storey each, or the blocks are drawn out into stripes
            z = top if j == 2 else (j + 1) * FLOOR
            upright(p, (x0, y0 + 0.02), (x1, y0 + 0.02), j * FLOOR if j else -0.03, z, ("screen", 0.05, 0.2 + j * 0.1))
        upright(p, (x1, y0 + 0.02), (x1, y1), -0.03, top, plain(p, "ochre", 0.1, top))
        upright(p, (x1, y1), (x0, y1), -0.03, top, plain(p, "ochre", 0.1, top))
        upright(p, (x0, y1), (x0, y0 + 0.02), -0.03, top, plain(p, "ochre", 0.1, top))
        skinned(p, [(x0, y0, top), (x1, y0, top), (x1, y1, top), (x0, y1, top)], EDGE)
        return lathe(p, m, (y0 + y1) / 2 + 0.02, [(0.030, top), (0.030, top + 0.045)], 4, "coats", 0.05, 6.1 / 16, cap="steel")
    front, rear = y0 + 0.034, y1 - 0.034
    # Back and right side closed, the front open; two posts carry the roof.
    crate(p, x0, y1 - 0.005, x1, y1, -0.03, top, plain(p, "ochre", x1 - x0, top))
    for j in range(3):  # light falls in through pierced blocks
        on(p, (x1, y1), (x0, y1), m - x0, j * FLOOR + 0.030, 0.050, 0.028, ("screen", 0.075, 0.1), 0.002)
    for x in (x0 + 0.004, x1 - 0.004):
        crate(p, x - 0.004, y0, x + 0.004, y0 + 0.008, -0.03, top, plain(p, "ochre", 0.008, top))
    if L == 0:
        crate(p, m - 0.002, front, m + 0.002, rear, -0.03, top, plain(p, "ochre", 0.1, top))
    for j in range(3):
        z = j * FLOOR
        if j:
            crate(p, x0, y0, x1, front, z - 0.006, z, EDGE, EDGE, under=EDGE)
            both(p, (x0, y0 - 0.001), (x1, y0 - 0.001), z - 0.006, z + 0.024, plain(p, "sky", x1 - x0, 0.03), 0.004)
        both(p, (x1, y0), (x1, y1), z + (0.0 if j else -0.03), z + 0.026, plain(p, "sky", y1 - y0, 0.03), 0.002)
        if j == 2:
            break
        h = z + FLOOR / 2
        slab(p, [(x0, front, z), (m, front, z), (m, rear, h), (x0, rear, h)], EDGE)
        slab(p, [(x1, rear, h), (m, rear, h), (m, front, z + FLOOR), (x1, front, z + FLOOR)], EDGE)
        slab(p, [(x0, rear, h), (x1, rear, h), (x1, y1, h), (x0, y1, h)], EDGE)
    crate(p, x0 - 0.006, y0 - 0.008, x1 + 0.006, y1 + 0.004, top, top + 0.007, EDGE, EDGE, under=EDGE)
    tank(p, m, (y0 + y1) / 2 + 0.025, top + 0.007, "black", 0.028, 0.044)


def walk_up(p):
    """Flats for clerks and teachers: two blocks, one stepped back behind the other, an open stair between them; maisonettes behind."""
    L = p.level
    west, east = (-0.405, -0.345, -0.020, -0.105), (0.065, -0.205, 0.405, 0.035)
    patch(p, [(-0.425, -0.425), (0.425, -0.425), (0.425, 0.425), (-0.425, 0.425)], "earth", far=True)
    ridge_w = flats(p, west, "cement", "sky", 4, "tin", ((0, 3), (1, 0), (2, 0), (2, 2)) if L else ((0, 3), (1, 0), (1, 1), (2, 0), (2, 2)))
    ridge = flats(p, east, "ochre", "limewash", 4, "rust", ((1, 1), (2, 3), (0, 2)) if L else ((1, 1), (2, 3), (0, 2), (2, 1)))
    stair_tower(p, -0.018, -0.315, 0.063, -0.110)
    rows = (-0.400, 0.215, -0.040, 0.350)
    if L < 2:  # stairs of light in the blind ends, a low wall and a kiosk on the street
        for (x0, y0, x1, y1), side in ((west, "l"), (east, "r")):
            a, b = ((x0, y1), (x0, y0)) if side == "l" else ((x1, y0), (x1, y1))
            u = 0.095 if side == "l" else 0.145
            if L == 0:
                on(p, a, b, u, 0.026, 0.026, 0.150, ("concrete", 0.05, 0.1))
            for k in range(5 if L == 0 else 3):
                on(p, a, b, u, *((0.028 + k * 0.030, 0.022, 0.026) if L == 0 else (0.024 + k * FLOOR, 0.026, 0.028)), ("screen", 0.035, 0.1), 0.0045)
    if L == 0:
        mend(p, west, ridge_w, 0.17, ((-0.330, -0.260, 0.2, 1.0, 1, "rust"), (-0.200, -0.140, 0.0, 0.8, -1, "rust"), (-0.090, -0.040, 0.3, 1.0, 1, "rust")))
        mend(p, east, ridge, 0.17, ((0.110, 0.170, 0.0, 1.0, 1, "tin"), (0.250, 0.320, 0.2, 1.0, -1, "tin")))
    if L < 2:
        court(p, [(0.110, -0.395), (0.405, -0.395)], "sky", 0.026)
    leanto(p, (0.330, -0.385, 0.400, -0.330), "l", 0.044, 0.054, "sky", "tin", blank="l", back=True)
    picture(p, (0.330, -0.385, 0.400, -0.330), "l", 0.5, 0.004, 0.044, 0.036, cell("wide", 4, 8))
    top = house(p, rows, "limewash", "rust", 2, rise=0.26, high=0.060, blank="lr")
    if L == 2:
        return
    for k in (1, 3):
        door(p, rows, "f", joint(p, rows, "f", "limewash", k), 4, 0.030, 0.048)
    veranda(p, (rows[0], rows[1] - 0.042, rows[2], rows[1]), "f", 0.048, 0.060, "tin", 5)
    court(p, [(0.400, 0.035), (0.400, 0.390), (-0.040, 0.390)], "cement", 0.038, ((1, 0.45, 0.080, cell("wide", 6, 8)),))
    # Garages, let as workshops.
    shop = (0.215, 0.255, 0.392, 0.345)
    leanto(p, shop, "f", 0.046, 0.056, "cement", "tin", blank="f", back=True)
    for f, k in ((0.25, 5), (0.75, 4)):
        picture(p, shop, "f", f, 0.0, 0.068, 0.042, cell("wide", k, 8))
    mango(p, 0.065, 0.190, 0.070, False)
    laundry(p, (-0.360, 0.010), (-0.120, 0.010), seed=3)
    car(p, 0.180, -0.320, 80, 3)
    if L == 0:
        car(p, 0.325, 0.170, 95, 5)
        laundry(p, (0.120, 0.080), (0.300, 0.080), seed=0)
        aerial(p, -0.300, -0.225, ridge_w - 0.002, 0.050)
        aerial(p, 0.330, -0.085, ridge - 0.002, 0.045)
        aerial(p, -0.110, 0.282, top - 0.002, 0.045)
        stall(p, (0.255, -0.375, 0.305, -0.340), 0.042, 0.050)
        shrub(p, 0.120, -0.235, 0.016)
        shrub(p, 0.390, -0.235, 0.018)
        drums(p, ((-0.022, 0.235, "blue"), (-0.022, 0.262, "drum")))


def build(variant):
    """Homes of clerks, teachers and traders in the cities south of the Sahara, 1946 to about 2000."""
    def one(sheet, level):
        p = Part(sheet, level)
        (corner_shops, walk_up)[variant - 1](p)
        return p.done()
    return one
