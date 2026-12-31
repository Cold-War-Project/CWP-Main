"""The model flats_tower, built by tools/3d/flats.py, which also paints its texture."""
from flats import *
from models.flats_slab_02 import *

STAR, ARM, HALF, NOTCH, HIGH = (-0.160, 0.135), 0.250, 0.062, 0.084, 18  # three arms: length, half width, depth of the balconies between them
SQUARE, SIDE, CORNER, LOW = (0.265, -0.115), 0.118, 0.052, 10  # half a side, width of the corner balconies
WATER = ("rail", 0.002, 0.507, (0.50, 0.53))


def spot(c, r, turn):
    return c[0] + r * math.cos(math.radians(turn)), c[1] + r * math.sin(math.radians(turn))


def ring(outline, d, closed=True):
    """Corners of a line moved to its right (outwards, if it runs anticlockwise) by d."""
    n, out = len(outline), []
    for i, q in enumerate(outline):
        u, v = outline[i - 1] if i or closed else None, outline[(i + 1) % n] if i < n - 1 or closed else None
        sides = [((b[1] - a[1]) / math.dist(a, b), (a[0] - b[0]) / math.dist(a, b)) for a, b in ((u, q), (q, v)) if a and b]
        x, y = (sum(s[k] for s in sides) for k in (0, 1))
        k = d * len(sides) / (x * x + y * y)
        out.append((q[0] + x * k, q[1] + y * k))
    return out


def star():
    """Outline of the tower with three arms: two corners of an arm, then the corner towards the next."""
    points = []
    for turn in (270, 30, 150):
        end = spot(STAR, ARM, turn)
        points += [spot(end, HALF, turn - 90), spot(end, HALF, turn + 90), spot(STAR, HALF / math.sin(math.pi / 3), turn + 60)]
    return points


def star_tower(p, lod):
    """Rendered tower with balconies between its arms, loggias on the front arm and glazed stairs in the others."""
    o, top = star(), PLINTH + HIGH * STOREY
    foot, rows = -0.012 if lod == 0 else -0.05, (HIGH, HIGH, 3)[lod]
    step = (top - PLINTH) / rows
    for i, a in enumerate(o):
        b = o[(i + 1) % 9]
        low = PLINTH if lod < 2 and (i % 3 or lod == 0) else foot
        if low > foot:
            upright(p, a, b, foot, PLINTH, "edge", 0.2, i * 0.1)
        if i % 3:
            for k in range(rows):
                upright(p, a, b, PLINTH + k * step if k else low, PLINTH + (k + 1) * step, "render", 1.0, (k * 3 + i) % 4 / 4)
        elif i == 0 or lod == 2:
            tall(p, a, b, low, top, *tone(BLUE if i else YELLOW, 0.1))
        else:
            c, d = along(a, b, 0.33), along(a, b, 0.67)
            for u, v in ((a, c), (d, b)):
                upright(p, u, v, low, top, *tone(BLUE, 0.05))
            for k in range(6 if lod == 0 else 3):
                high = STOREY * (3 if lod == 0 else 6)
                upright(p, c, d, PLINTH + k * high if k else low, PLINTH + (k + 1) * high, "stairs", 60 / 1024, 354 / 1024)
    if lod < 2:
        loggias(p, lod, along(o[0], o[1], 0.13), along(o[0], o[1], 0.87), HIGH, YELLOW, 1, top)
    for n in range(3):  # balconies between the arms
        k = o[n * 3 + 2]
        a, b = along(k, o[n * 3 + 1], NOTCH / math.dist(k, o[n * 3 + 1])), along(k, o[(n * 3 + 3) % 9], NOTCH / math.dist(k, o[(n * 3 + 3) % 9]))
        for i in range((HIGH, 6 if n == 1 else 9, 3)[lod]):
            z = PLINTH + i * STOREY
            if lod or n == 1:  # painted on the back, which is seldom seen
                high = STOREY * (1, 3 if n == 1 else 2, 6)[lod]
                cell = 3 if i % 3 == 2 else 4 if n == 1 else 6
                upright(p, a, b, PLINTH + i * high if i or lod < 2 else -0.05, PLINTH + (i + 1) * high, "balcony", 0.078 if cell == 6 else 0.117, cell / 8 + 0.004)
                continue
            upright(p, a, b, z, z + STOREY * 0.42, *tone(YELLOW if i % 3 == n else PALE))
            p.face([(*k, z + 0.010), (*a, z + 0.010), (*b, z + 0.010)], [p.sheet.uv("edge", s, t) for s, t in ((0.05, 0.1), (0.02, 0.8), (0.08, 0.8))])
        if lod == 0:
            a, b = beside(a, b, 0.004)
            upright(p, a, b, top - 0.010, top + 0.012, "edge", 0.15, 0.2)
        z = top if lod else top + 0.012
        p.face([(*k, z), (*a, z), (*b, z)], [p.sheet.uv("roof", s, t) for s, t in ((0.05, 0.1), (0.02, 0.8), (0.08, 0.8))])
    # Roof
    outer, inner, rim = ring(o, 0.005) if lod < 2 else o, ring(o, -0.008), top + 0.022
    for i in range(9 if lod < 2 else 0):
        j = (i + 1) % 9
        upright(p, outer[i], outer[j], top - 0.004, rim, "edge", 0.2, i * 0.13)
        if lod == 0:
            p.quad([(*outer[i], rim), (*outer[j], rim), (*inner[j], rim), (*inner[i], rim)], "edge", 0.2, 0.1, (0, 0.4))
            upright(p, inner[j], inner[i], top + 0.002, rim, "edge", 0.2, 0.3)
    q, z = (inner, top + 0.002) if lod == 0 else (outer, rim if lod == 1 else top)
    for n in range(3):
        p.quad([(*q[s], z) for s in (n * 3, n * 3 + 1, n * 3 + 2, n * 3 - 1)], "roof", 0.12, n * 0.3 + 0.02)
    p.face([(*q[s], z) for s in (2, 5, 8)], [p.sheet.uv("roof", s, t) for s, t in ((0.02, 0.9), (0.10, 0.9), (0.06, 0.1))])
    lathe(p, *STAR, [(0.056, top), (0.056, top + 0.085)], 5 if lod == 1 else 6, *tone(BLUE, 0.1), turn=math.pi / 6, cap=None if lod == 0 else "roof")
    if lod == 0:
        lathe(p, *STAR, [(0.063, top + 0.085), (0.063, top + 0.095)], 6, "edge", 0.2, turn=math.pi / 6, cap="roof")


def square_tower(p, lod):
    """Tower with brick piers and a balcony cut out of every corner."""
    (x, y), r, top = SQUARE, SIDE, PLINTH + LOW * STOREY
    foot, rows = -0.012 if lod == 0 else -0.05, (LOW, LOW, 2)[lod]
    step = (top - PLINTH) / rows
    o = [(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)]
    brick = lambda a, b, z0, z1: tall(p, a, b, z0, z1, "brick", 0.6, 0.1)
    for i, a in enumerate(o):
        b, z = o[(i + 1) % 4], o[i - 1]
        c, d = along(a, b, CORNER / r / 2), along(a, b, 1 - CORNER / r / 2)
        upright(p, a, b, foot, PLINTH, "edge", 0.25, i * 0.2)
        for k in range(rows):
            upright(p, c, d, PLINTH + k * step, PLINTH + (k + 1) * step, "stairs", 0.5, 0.25 if i == 0 else 0.5)
        if lod:
            for u, v in ((a, c), (d, b)):
                brick(u, v, PLINTH, top)
            continue
        brick(*beside(along(c, d, 0.42), along(c, d, 0.58), 0.004), PLINTH, top)
        # The corner at a: its inner walls, then rail and floor or windows on every storey.
        e = along(a, z, CORNER / r / 2)
        m = (c[0] + e[0] - a[0], c[1] + e[1] - a[1])
        for u, v in ((e, m), (m, c)):
            brick(u, v, PLINTH, top)
        for k in range(LOW):
            z0 = PLINTH + k * STOREY
            if i == 2 or (k * 7 + i * 4) % 11 in (1, 3, 5, 8):
                for u, v in ((e, a), (a, c)):
                    upright(p, u, v, z0, z0 + STOREY, "balcony", 0.060, 3 / 8 + 0.004)
                continue
            for u, v in ((e, a), (a, c)):
                upright(p, u, v, z0, z0 + STOREY * 0.42, *tone(PALE, 0.05))
            p.quad([(*e, z0 + 0.010), (*a, z0 + 0.010), (*c, z0 + 0.010), (*m, z0 + 0.010)], "edge", 0.05, 0.02)
    lip = 0.006 if lod < 2 else 0
    parapet(p, x - r - lip, y - r - lip, x + r + lip, y + r + lip, top, 0.020 if lod < 2 else 0.0, 0.012, min(lod, 1))


def porch(p, a, b, k):
    """Entrance under a slab on two columns. 30 triangles."""
    entrance(p, a, b, k, 0.056, 0.050)
    c, d = beside(a, b, 0.045)
    for q in (c, d):
        lathe(p, *q, [(0.004, 0.0), (0.004, 0.058)], 3, *tone(PALE, 0.03))


def shop(p, lod, x0=0.130, y0=-0.440, x1=0.450, y1=-0.345, high=0.066, folds=4):
    """Low shop under a folded roof."""
    foot, wide = -0.012 if lod == 0 else -0.05, (x1 - x0) / folds
    crate(p, x0, y0, x1, y1, foot, high, tone(YELLOW), ("roof", 0.3, 0.2) if lod == 2 else None, "f" if lod < 2 else "")
    if lod == 2:
        return
    for k, cell in enumerate((1, 4, 1)):
        upright(p, along((x0, y0), (x1, y0), k / 3), along((x0, y0), (x1, y0), (k + 1) / 3), foot, high, "entrance", 0.117, cell / 8 + 0.004)
    f, g, peak = y0 - 0.022, y1 + 0.008, high + 0.026
    if lod:
        folds, wide = 2, wide * 2
    for k in range(folds):
        a, b = x0 + k * wide, x0 + (k + 1) * wide
        m = (a + b) / 2
        p.quad([(a, g, high), (a, f, high), (m, f, peak), (m, g, peak)], *tone(GREY))
        p.quad([(b, f, high), (b, g, high), (m, g, peak), (m, f, peak)], *tone(GREY))
        for q in ([(a, f, high), (b, f, high), (m, f, peak)], [(b, g, high), (a, g, high), (m, g, peak)]):
            p.face(q, [p.sheet.uv("plain", BLUE / 8 + s, t) for s, t in ((0.01, 0.9), (0.10, 0.9), (0.05, 0.1))])


def path(p, points, wide, z=0.004):
    """Paving along a line of points."""
    a, b = ring(points, wide / 2, False), ring(points, -wide / 2, False)
    for i in range(len(points) - 1):
        p.quad([(*a[i], z), (*a[i + 1], z), (*b[i + 1], z), (*b[i], z)], "paving", math.dist(points[i], points[i + 1]) * 0.9, i * 0.2)


def pond(p, x, y, r, lod):
    """Pond with a stone rim and a fountain."""
    sides = 7 - lod
    turns = [2 * math.pi * k / sides for k in range(sides)]
    edge = lambda f: [(x + r * f * math.cos(a) * (1.25 + 0.2 * math.sin(2 * a)), y + r * f * math.sin(a)) for a in turns]
    if lod == 0:
        p.face([(*q, 0.004) for q in edge(1.12)], [p.sheet.uv("paving", 0.1 + 0.09 * math.cos(a), 0.5 + 0.45 * math.sin(a)) for a in turns])
    strip, wide, s, rows = WATER
    p.face([(*q, 0.008) for q in edge(1.0)], [p.sheet.uv(strip, s + wide * (0.5 + 0.5 * math.cos(a)), rows[0] + 0.015 * (1 + math.sin(a))) for a in turns])
    if lod == 0:
        lathe(p, x, y, [(0.012, 0.004), (0.004, 0.030), (0.010, 0.050)], 3, *tone(PALE, 0.03))


def grounds(p, lod):
    """Park with a pond in front of the star, playground behind the square tower, parking along the back."""
    E = EDGE
    crate(p, -E, -E, E, E, -0.12, 0.0, ("edge", 1, 0))
    if lod == 2:
        level(p, -E, -E, E, 0.345, 0.0, "lawn", 0.3)
    for y0, y1 in ((-E, -0.250), (-0.250, 0), (0, 0.250), (0.250, 0.345))[:4 if lod < 2 else 0]:
        level(p, -E, y0, E, y1, 0.0, "lawn", 0.2, y0)
    level(p, -E, 0.345, E, E, 0.0, "roof", 0.8, 0.1)
    trees = ((-0.385, -0.345, 0.060, 2), (-0.400, -0.075, 0.054, 2), (0.425, 0.285, 0.050, 2), (0.440, -0.235, 0.036, 1))
    for x, y, size, crowns in trees[:(4, 2, 1)[lod]]:
        tree(p, x, y, size, 0.0, lod, crowns)
    shop(p, lod)
    if lod == 2:
        return
    pond(p, -0.128, -0.315, 0.080, lod)
    if lod == 0:
        path(p, [(0.050, -E + 0.004), (0.050, 0.080), (0.113, 0.190), (0.113, 0.345)], 0.036)
        path(p, [(0.030, -0.190), (-0.200, -0.180), (-0.290, -0.240), (-0.300, -0.340), (-0.230, -0.468)], 0.026)
        path(p, [(0.070, -0.290), (E - 0.004, -0.290)], 0.030)
    if lod:
        return
    playground(p, 0.150, 0.055, 0.430, 0.215, 0.004)
    for x, y, k, turn in ((-0.400, 0.410, 1, 0), (-0.320, 0.410, 29, 180), (0.190, 0.410, 24, 0), (0.390, 0.410, 11, 180)):
        car(p, x, y, k, turn, 0.003)
    for x, y, dx in ((0.022, -0.330, -0.03), (0.085, 0.075, -0.03)):
        lamp(p, x, y, dx)
    crate(p, -0.176, -0.219, -0.124, -0.207, 0.0, 0.016, tone(BROWN, 0.05), tone(BROWN, 0.05))  # bench
    hedge(p, -0.205, -0.462, 0.010, -0.446, 0.022)


def build(sheet, lod):
    """Estate of about 1970: a tower with three arms and a lower square one in a park, with a shop and a playground."""
    p = kit.Part(sheet)
    star_tower(p, lod)
    square_tower(p, lod)
    grounds(p, lod)
    if lod == 0:
        (x, y), (u, v), high, low = STAR, SQUARE, PLINTH + HIGH * STOREY + 0.002, PLINTH + LOW * STOREY + 0.002
        o = star()
        entrance(p, along(o[1], o[2], 0.08), along(o[1], o[2], 0.34), 4, 0.056)
        porch(p, (u - 0.055, v - SIDE - 0.004), (u + 0.005, v - SIDE - 0.004), 1)
        lathe(p, x, y, [(0.007, high + 0.090), (0.0035, 1.440)], 3, "metal", 0.03, 0.1)
        for z in (1.330, 1.390):
            rod(p, (x - 0.026, y, z), (x + 0.026, y, z), 0.008, under=False)
        crate(p, x - 0.030, y - 0.215, x + 0.030, y - 0.140, high, high + 0.045, tone(YELLOW, 0.06), ("roof", 0.1, 0.2))  # washing room
        lift_house(p, u - 0.035, v - 0.010, u + 0.045, v + 0.070, low, low + 0.070)
        tank(p, *spot(STAR, 0.140, 30), high, sides=5)
        for q, z, k in ((spot(STAR, 0.200, 150), high, 1), (spot(STAR, 0.210, 30), high, 2), ((u + 0.070, v - 0.070), low, 0)):
            vent(p, *q, z, k, 0.014, 0.024)
        aerial(p, u - 0.075, v - 0.070, low, 0.780, 0.4, 1)
        dish(p, u, v - 0.075, low, 0.020, -1.2)
    return [finish(p, "tower%d" % lod)]
