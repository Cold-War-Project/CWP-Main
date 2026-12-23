"""The model factory_vehicle, built by tools/3d/factories.py, which also paints its texture."""
from models.factory_light import *

HALL = (-0.79, -0.06, 0.27, 0.74)  # x0, y0, x1, y1 of the assembly hall
BAY, EAVE, RISE = 0.265, 0.190, 0.080
PRESS = (0.50, 0.34, 0.91, 0.74, 0.245, 0.325)  # and eave, ridge
PAINT = (0.50, 0.02, 0.91, 0.34, 0.200)  # and roof
FLOOR = 0.002
OVAL = (0.535, -0.565, 0.088)  # centre, half of the straight
ARMY = ("cars", 0.004, 12.5 / 32, (0.11, 0.17))  # bonnet of the green car
STEEL = ("accent", 0.05, 0.01, (0.35, 0.90))
LAMP = ("dock", 0.03, 0.115, (0.10, 0.13))
FELT = ("roof", 0.10, 0.02, (0.1, 0.5))
NEW = (0, 1, 3, 5, 6, 7, 9, 10, 11, 12, 14, 16, 20, 26, 31)  # bays of the strip cars that hold one


# ---------------------------------------------------------------- pieces

def frustum(p, at, low, high, side, top):
    """Block that tapers; low and high are (half width, v0, v1, z). 10 triangles."""
    a, b = ([at(u, v, z) for u, v in ((-w, v0), (w, v0), (w, v1), (-w, v1))] for w, v0, v1, z in (low, high))
    for i in range(4):
        j = (i + 1) % 4
        skinned(p, [a[i], a[j], b[j], b[i]], side)
    skinned(p, b, top)


def armour(p, x, y, turn=0.0):
    """Tank under a tarpaulin, gun to -y before the turn. 34 triangles."""
    at = stand(x, y, turn, FLOOR)
    if p.level:
        return frustum(p, at, (0.034, -0.065, 0.065, 0.0), (0.022, -0.04, 0.05, 0.052), ARMY, ARMY)
    crate(p, -0.033, -0.066, 0.033, 0.066, 0.0, 0.016, dark(p), at=at)
    frustum(p, at, (0.036, -0.072, 0.070, 0.012), (0.031, -0.052, 0.064, 0.034), ARMY, ARMY)
    frustum(p, at, (0.026, -0.036, 0.038, 0.033), (0.017, -0.020, 0.026, 0.056), ARMY, ARMY)
    pipe(p, (at(0, -0.026, 0.045), at(0, -0.118, 0.047)), 0.0045, 4, "accent", (0.4, 0.8))


def truck(p, x, y, turn=0.0, body=None, long=0.19):
    """Lorry, nose to -y before the turn; without a body picture an army one under canvas. About 45 triangles."""
    at, v = stand(x, y, turn, FLOOR), long / 2
    tone, glass = (("lorry", 0.02, 0.720, (0.1, 0.5)), 5) if body is None else (("lorry", 0.02, 0.595, (0.1, 0.5)), 4)
    if p.level:
        crate(p, -0.032, -v + 0.066, 0.032, v, 0.0, 0.088, body or ARMY, ("lorry", 0.10, 0.01, (0.1, 0.5)) if body else ARMY, at=at)
        return crate(p, -0.029, -v + 0.010, 0.029, -v + 0.066, 0.0, 0.064, tone, tone, "b", at=at)
    crate(p, -0.030, -v + 0.008, 0.030, v - 0.004, 0.014, 0.027, dark(p), at=at)
    crate(p, -0.029, -v + 0.028, 0.029, -v + 0.066, 0.026, 0.072, ("lorry", 0.052, glass / 8 + 0.012, (0.0, 0.65)), tone, at=at, l=("lorry", -0.052, glass / 8 + 0.064, (0.0, 0.65)))
    crate(p, -0.024, -v, 0.024, -v + 0.028, 0.018, 0.047, tone, tone, "b", at=at, f=cell("lorry", 6, 8, rows=(0.5, 1.0)) if body else dark(p))
    if body:
        crate(p, -0.033, -v + 0.070, 0.033, v, 0.027, 0.090, body, ("lorry", 0.10, 0.01, (0.1, 0.5)), at=at, b=cell("lorry", 7, 8))
    else:
        crate(p, -0.033, -v + 0.070, 0.033, v, 0.027, 0.052, tone, None, at=at)
        frustum(p, at, (0.033, -v + 0.070, v, 0.052), (0.022, -v + 0.072, v - 0.002, 0.088), ARMY, ARMY)
    tyres(p, at, 0.034, (-v + 0.024, v - 0.040))


def tyres(p, at, half, places):
    """Flat wheels before a dark chassis. 8 triangles an axle."""
    for w in places:
        for s in (-1, 1):
            a = half * s
            points = [at(a, w - 0.018 * s, 0.006), at(a, w - 0.010 * s, 0.0), at(a, w + 0.010 * s, 0.0), at(a, w + 0.018 * s, 0.006), at(a, w + 0.018 * s, 0.022), at(a, w - 0.018 * s, 0.022)]
            p.face(points, [p.sheet.uv(dark(p)[0], dark(p)[2] + 0.002 * i, 0.5) for i in range(6)])


def van(p, x, y):
    """Covered railway wagon along y. 34 triangles."""
    at, h, v = stand(x, y, 0, 0.006), 0.037, 0.125
    side = cell("lorry", 3, 8)
    crate(p, -h, -v, h, v, 0.026 if p.level == 0 else 0.0, 0.100, side, "roof" if p.level else None, at=at, f=(side[0], 0.04, side[2]), b=(side[0], 0.04, side[2]))
    if p.level:
        return
    crate(p, -0.028, -v + 0.010, 0.028, v - 0.010, 0.0, 0.027, dark(p), at=at)
    o = [(-h - 0.004, 0.099), (-h * 0.4, 0.114), (h * 0.4, 0.114), (h + 0.004, 0.099)]
    for (a, b), (c, d) in zip(o, o[1:]):
        p.quad([at(a, v + 0.004, b), at(a, -v - 0.004, b), at(c, -v - 0.004, d), at(c, v + 0.004, d)], "roof", 0.3, 0.05, (0.2, 0.6))
    for w, s in ((-v, 1), (v, -1)):
        p.quad([at(o[0][0] * s, w, 0.099), at(o[3][0] * s, w, 0.099), at(o[2][0] * s, w, 0.114), at(o[1][0] * s, w, 0.114)], *PALE)
    for s in (1, -1):
        upright(p, (x + (h + 0.003) * s, y - 0.035 * s), (x + (h + 0.003) * s, y + 0.035 * s), 0.034, 0.102, ("accent", 0.06, 0.03, (0.3, 1)))


def edge(p, x, y, sx, sy, z1, out=0.010, wide=0.026):
    """Brick pier on the outer corner at x, y; sx, sy point outwards. 8 triangles."""
    a, b = sorted((x + sx * out, x + sx * (out - wide)))
    c, d = sorted((y + sy * out, y + sy * (out - wide)))
    crate(p, a, c, b, d, 0.0, z1, ("brick", 14 / 1024, 2 / 1024, (0.25, 0.92)))


def new_car(p, x, y, k, turn, sides):
    """Car in a close row: without the flanks that its neighbours hide, unless it stands at the end. 16 or 20 triangles."""
    if sides or p.level:
        return car(p, x, y, k, turn, FLOOR)
    q = Part(p.sheet, 0)
    car(q, x, y, k, turn, FLOOR)
    for i in range(len(q.faces)):
        if i not in (1, 3):  # the flanks of the body
            p.face(q.verts[4 * i:4 * i + 4], q.uvs[4 * i:4 * i + 4])


def bus(p, x, y, turn=0.0, k=0):
    """20 triangles."""
    at, h, v = stand(x, y, turn, FLOOR), 0.027, 0.088
    low = ("lorry", 0.02, (4 + k % 2) / 8 + 0.095, (0.1, 0.5))
    if p.level == 0:
        crate(p, -h + 0.003, -v + 0.012, h - 0.003, v - 0.012, 0.0, 0.012, dark(p), at=at)
    crate(p, -h, -v, h, v, 0.010 * (p.level == 0), 0.034, low, at=at)
    crate(p, -h, -v, h, v, 0.034, 0.064, ("white", 0.25, 0.25 * k + 1 / 1024, (0.27, 0.70)), PALE, at=at, f=cell("lorry", 6, 8, rows=(0.10, 0.44)), b=("white", 0.04, 0.02, (0.27, 0.70)))


def tier(p, at, half, v0, v1, floors, cars, ends=(0, 0)):
    """Two decks on posts with cars on both: carrier wagons and transporters. ends: slope of the upper deck."""
    low, high = floors
    crate(p, -half, v0, half, v1, low - 0.012, low, STEEL, FELT, at=at)
    z0, z1 = high + ends[0], high + ends[1]
    for s in (1, -1):  # the sides of the upper deck
        q = [at(half * s, v, z - 0.008) for v, z in ((v0, z0), (v1, z1))[::s]]
        skinned(p, q + [np.array(q[1]) + (0, 0, 0.014), np.array(q[0]) + (0, 0, 0.014)], "accent")
    deck_ = [at(-half, v0, z0), at(half, v0, z0), at(half, v1, z1), at(-half, v1, z1)]
    skinned(p, deck_, FELT)
    skinned(p, [np.array(q) - (0, 0, 0.004) for q in deck_[::-1]], dark(p))
    n = len(cars) // 2
    for i, k in enumerate(cars):
        f = (i % n + 0.5) / n
        v, up = v0 + (v1 - v0) * f, i >= n
        z = (z0 + (z1 - z0) * f if up else low) + 0.001
        q = at(0, v, z)
        turn = math.degrees(math.atan2(*(np.array(at(1, 0, 0)) - at(0, 0, 0))[1::-1]))
        if up:
            car(p, q[0], q[1], k, turn, q[2], 1.0)
        elif p.level == 0:  # hardly seen
            crate(p, -0.018, v - 0.040, 0.018, v + 0.040, low, low + 0.024, ("cars", 0.016, (k + 0.2) / 32, (0.12, 0.2)), dark(p), at=at)
    for f in (0.02, 0.98) if p.level == 0 else ():
        v = v0 + (v1 - v0) * f
        for u in (half - 0.002, 0.002 - half):
            pipe(p, (at(u, v, low - 0.004), at(u, v, z0 + (z1 - z0) * f)), 0.0045, 3)


def carrier(p, y, cars, x=-0.855):
    """Railway wagon for cars."""
    at = stand(x, y, 0, 0.006)
    tier(p, at, 0.034, -0.145, 0.145, (0.036, 0.086), cars)
    for v in (-0.10, 0.10) if p.level == 0 else ():
        crate(p, -0.026, v - 0.026, 0.026, v + 0.026, 0.0, 0.025, dark(p), at=at)


def transporter(p, x, y, turn, cars):
    """Lorry with a trailer for cars, nose to -y before the turn."""
    at = stand(x, y, turn, FLOOR)
    front = cell("lorry", 6, 8, rows=(0.02, 1.0))
    crate(p, -0.031, -0.185, 0.031, -0.128, 0.012, 0.076, ("lorry", 0.052, 4 / 8 + 0.012, (0.0, 0.75)), ("lorry", 0.02, 0.595, (0.1, 0.5)), at=at, f=front, b=dark(p), l=("lorry", -0.052, 4 / 8 + 0.064, (0.0, 0.75)))
    tier(p, at, 0.034, -0.115, 0.165, (0.030, 0.082), cars, (0.010, -0.006))
    if p.level == 0:
        crate(p, -0.026, -0.180, 0.026, -0.05, 0.004, 0.014, dark(p), at=at)
        crate(p, -0.026, 0.085, 0.026, 0.135, 0.004, 0.022, dark(p), at=at)
        tyres(p, at, 0.034, (-0.152, 0.092, 0.128))


def stack(p, x, y, z0, z1, r, strip="duct", sides=6):
    """Steel chimney with a rim and a dark mouth."""
    sides = (sides, 5, 4)[p.level]
    rim = [(r, z1 - 0.022), (r * 1.22, z1 - 0.018), (r * 1.22, z1)] if p.level == 0 else [(r, z1)]
    lathe(p, x, y, [(r * 1.12, z0)] + rim, sides, strip, 0.12, 0.02, (0.1, 0.8), cap=dark(p)[0])


# ---------------------------------------------------------------- buildings

def arc(xa, n, lift=0.0):
    """Outline of one roof bay."""
    return [(xa + BAY * i / n, EAVE + lift + RISE * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]


def assembly(p):
    """Four curved bays with rooflights along the crowns; the right one open, the line inside."""
    L, (x0, y0, x1, y1) = p.level, HALL
    n = (6, 4, 3)[L]
    crate(p, x0, y0, x1, y1, DEEP, 0.0, "concrete", skip=("", "f", "fl")[L])
    bays(p, (x0, y1), (x0, y0), (0.0, EAVE), 5, 1, out=0.009)
    bays(p, (x1, y0), (x1, y1), (0.0, EAVE), 5, 4, out=0.009)
    bays(p, (x1, y1), (x0, y1), (0.0, EAVE), 4, 0, wide=0.034, out=0.012)
    for k in range(4):
        a, b = x0 + k * BAY, x0 + (k + 1) * BAY
        line = arc(a, n)
        for i, ((u, z), (v, w)) in enumerate(zip(line, line[1:])):
            p.quad([(u, y1, z), (u, y0, z), (v, y0, w), (v, y1, w)], "sheet", 0.375, 0.29 * k + 0.41 * i, (0.0, 0.5) if (i + k) % 2 else (0.5, 1.0))
        rim = [line[0]] + line[:0:-1]
        p.poly([(x, y0, z) for x, z in rim], "north", 0, (a, b), EAVE - 0.01, EAVE + RISE * 1.04, 0.375)
        rim = [line[-1]] + line[:-1]
        p.poly([(x, y1, z) for x, z in rim], "brick", 0, (a, b), EAVE - 0.05, EAVE + RISE + 0.03, 0.25)
        m, top = (a + b) / 2, EAVE + RISE
        # Rooflight on the crown, in two lengths at level 0.
        for c, d in ((y0 + 0.035, 0.31), (0.38, y1 - 0.035)) if L == 0 else ((y0 + 0.035, y1 - 0.035),):
            w, foot, eave, peak = 0.044, top - 0.022, top + 0.010, top + 0.034
            if L < 2:
                for u, v, x in ((c, d, m + w), (d, c, m - w)):
                    upright(p, (x, u), (x, v), foot, eave, PALE)
                for u, y in ((-w, c), (w, d)):
                    p.face([(m + u, y, foot), (m - u, y, foot), (m - u, y, eave), (m, y, peak), (m + u, y, eave)], [p.sheet.uv("accent", *q) for q in ((0.01, 0.9), (0.05, 0.9), (0.05, 0.6), (0.03, 0.4), (0.01, 0.6))])
            else:
                for s, y in ((1, c), (-1, d)):
                    p.face([(m - w * s, y, top - 0.01), (m + w * s, y, top - 0.01), (m, y, peak)], [p.sheet.uv("accent", *q) for q in ((0.01, 0.9), (0.05, 0.9), (0.03, 0.4))])
            rep = round((d - c) / 0.03) / 16
            z = eave if L < 2 else top - 0.01
            p.quad([(m - w, d, z), (m - w, c, z), (m, c, peak), (m, d, peak)], "north", rep, 0.3 * k)
            p.quad([(m + w, c, z), (m + w, d, z), (m, d, peak), (m, c, peak)], "north", rep, 0.3 * k + 0.5)
        if L:
            continue
        for y, y_, lift in ((y0 - 0.012, y0 + 0.016, 0.014), (y1 - 0.016, y1 + 0.010, 0.014)):  # verges
            high = arc(a, n, lift)
            for (c, d), (e, f), (g, h), (i, j) in zip(line, line[1:], high, high[1:]):
                p.quad([(c, y, d - 0.004), (e, y, f - 0.004), (i, y, j), (g, y, h)], "concrete", 0.05, c)
                if y < y0:
                    p.quad([(e, y_, f - 0.004), (c, y_, d - 0.004), (g, y_, h), (i, y_, j)], "concrete", 0.05, c)
                p.quad([(g, y, h), (i, y, j), (i, y_, j), (g, y_, h)], "concrete", 0.05, c, (0.1, 0.6))
        for i in (1, 4):  # clear panes in both flanks
            (u, z), (v, w) = line[i], line[i + 1]
            for y in (0.06, 0.26, 0.46):
                p.quad([(u, y + 0.12, z + 0.004), (u, y, z + 0.004), (v, y, w + 0.004), (v, y + 0.12, w + 0.004)], "north", 0.25, y + 0.2 * k)
        roof_vent(p, m, 0.345, top, 0.017, 0.044, "box", 0.02)
        for y in (0.01 if k % 2 else 0.65,):
            roof_vent(p, m + 0.082 * (1 if k % 2 else -1), y, EAVE + RISE * 0.6, 0.012, 0.034, "cowl", 0.02)
    for k in range(5 if L == 0 else 0):  # valley gutters
        x = x0 + k * BAY
        p.quad([(x - 0.014, y0, EAVE + 0.011), (x + 0.014, y0, EAVE + 0.011), (x + 0.014, y1, EAVE + 0.011), (x - 0.014, y1, EAVE + 0.011)], "duct", 0.06, 0.02)
    # Doors on their rail.
    for k in range(5 if L < 2 else 0):
        x = x0 + k * BAY
        crate(p, max(x - 0.020, x0 - 0.010), y0 - 0.020, min(x + 0.020, x1 + 0.010), y0 + (0.014 if k % 4 == 0 else 0.001), -0.03, EAVE + 0.012, "concrete", "concrete", "" if k % 4 == 0 else "b")
    if L < 2:
        crate(p, x0, y0 - 0.016, x1, y0, 0.158, EAVE + 0.002, "accent", "concrete", "brl", under=PALE)
    for k in range(4 if L else 3):
        a, b = x0 + k * BAY + 0.018 * (L < 2), x0 + (k + 1) * BAY - 0.018 * (L < 2)
        if k == 3:
            upright(p, (a, y0), (b, y0), 0.0, 0.16 if L < 2 else EAVE, ("docks", 80 / 1024, 152 / 1024, (0.3, 0.86)))
        else:
            upright(p, (a, y0 - 0.006), (b, y0 - 0.006), 0.0, 0.160 if L < 2 else EAVE, ("hangar", 0.25, k * 0.25))
    if L:
        return
    for x, s in ((x0, -1), (x1, 1)):
        edge(p, x, y1, s, 1, EAVE + 0.002)
    crate(p, x0 - 0.012, y1, x1 + 0.012, y1 + 0.014, EAVE - 0.004, EAVE + 0.006, "concrete", "concrete", "f", under="concrete")
    a, b, back = x0 + 3 * BAY + 0.018, x1 - 0.018, 0.30
    p.quad([(a, y0 - 0.02, 0.003), (b, y0 - 0.02, 0.003), (b, back, 0.003), (a, back, 0.003)], "concrete", 0.3, 0.1, (0.1, 0.6))
    for u, v, skin in (((a, back), (b, back), ("docks", 80 / 1024, 152 / 1024, (0.1, 0.86))), ((a, y0), (a, back), ("machines", 0.25, 0.75)), ((b, back), (b, y0), ("machines", 0.25, 0.75))):
        upright(p, u, v, 0.0, 0.160, skin)
    p.quad([(a, back, 0.160), (b, back, 0.160), (b, y0, 0.160), (a, y0, 0.160)], "roof", 0.2)
    for x in (a + 0.065, b - 0.065):  # lamps and conveyor rails over the two lines
        crate(p, x - 0.008, y0 + 0.02, x + 0.008, back, 0.148, 0.156, LAMP, skip="rbl", under=LAMP)
        for i, y in enumerate((-0.025, 0.085, 0.195)):
            if i < 2:
                car(p, x, y, NEW[(i * 4 + int(x * 90)) % 15], 180, 0.004)
        p.quad([(x - 0.030, y0 - 0.02, 0.005), (x - 0.026, y0 - 0.02, 0.005), (x - 0.026, back, 0.005), (x - 0.030, back, 0.005)], *PALE)
    for x, s in ((a + 0.001, 1), (b - 0.001, -1)):  # leaves folded back
        for i in range(2):
            u = x + s * i * 0.014
            crate(p, min(u, u + s * 0.009), y0 - 0.062, max(u, u + s * 0.009), y0 - 0.002 - 0.018 * i, 0.002, 0.156, ("hangar", 0.12, 0.004), "accent")


def press_shop(p):
    """Press shop and foundry: tall gabled hall with a glazed monitor and small stacks."""
    L, (x0, y0, x1, y1, eave, ridge) = p.level, PRESS
    m = (x0 + x1) / 2
    crate(p, x0, y0, x1, y1, DEEP, 0.0, "concrete", skip="f")
    zs = (0.0, eave) if L else (0.0, 0.125, eave)
    bays(p, (x1, y0), (x1, y1), zs, 3, 2)
    bays(p, (x1, y1), (x0, y1), zs, 3, 5)
    bays(p, (x0, y1), (x0, y0), zs, 3, 0)
    upright(p, (x0, y0), (x1, y0), PAINT[4], eave, ("brick", 0.5, 0, (0.3, 0.9)))
    pitched(p, x0, y0, x1, y1, eave, ridge, "roof", "brick", 0.012 if L == 0 else 0)
    a, b, c, d = m - 0.052, y0 + 0.05, m + 0.052, y1 - 0.05
    crate(p, a, b, c, d, ridge - 0.026, ridge + 0.030, "north")
    pitched(p, a, b, c, d, ridge + 0.030, ridge + 0.056, "sheet", "accent", 0.010 if L == 0 else 0)
    for x, y, high in ((x1 - 0.07, 0.43, 0.50), (x1 - 0.07, 0.54, 0.50), (x1 - 0.07, 0.65, 0.46))[:3 if L < 2 else 1]:
        stack(p, x, y, eave + 0.01, high, 0.017)
    if L:
        return
    for y in (0.485, 0.595):
        rod(p, (x1 - 0.07, y - 0.055, 0.42), (x1 - 0.07, y + 0.055, 0.42), 0.007)
    for x, y, sx, sy in ((x0, y0 + 0.012, -1, -1), (x1, y0 + 0.012, 1, -1), (x1, y1, 1, 1), (x0, y1, -1, 1)):
        edge(p, x, y, sx, sy, eave - 0.004)
    for y in (0.45, 0.64):
        roof_vent(p, x0 + 0.075, y, eave + 0.028, 0.017, 0.044, "box", 0.02)
    upright(p, (m + 0.055, y1 + 0.013), (m - 0.055, y1 + 0.013), 0.0, 0.112, cell("docks", 3, 8))
    crate(p, m - 0.062, y1, m + 0.062, y1 + 0.012, 0.0, 0.120, "concrete", "concrete", "f")
    upright(p, (x1 + 0.012, 0.50), (x1 + 0.012, 0.58), 0.0, 0.10, cell("docks", 1, 8))
    crate(p, x1, 0.492, x1 + 0.011, 0.588, 0.0, 0.108, "concrete", "concrete", "l")
    # Dust filter of the foundry between the halls.
    lathe(p, 0.445, 0.44, [(0.008, 0.045), (0.034, 0.105), (0.034, 0.185), (0.010, 0.205)], 7, "duct", 0.25, 0.02, cap="duct")
    pipe(p, ((0.445, 0.44, 0.195), (0.445, 0.44, 0.270), (0.52, 0.44, 0.270)), 0.011, 5, "duct", (0.1, 0.5))
    crate(p, 0.418, 0.413, 0.472, 0.467, 0.0, 0.055, STEEL, dark(p))


def paint_shop(p):
    """Body store and paint shop: white panels, exhaust stacks on a trunk, air units."""
    L, (x0, y0, x1, y1, top) = p.level, PAINT
    crate(p, x0, y0, x1, y1, DEEP, 0.0, "concrete", skip="b")
    for a, b, panes, k in (((x0, y0), (x1, y0), 12, 0), ((x1, y0), (x1, y1), 9, 6), ((x0, y1), (x0, y0), 9, 12)):
        ribbon(p, a, b, 0.0, top, panes, k)
    d = 0.010 if L == 0 else 0  # the back edge stays clear of the press shop
    crate(p, x0 - d, y0 - d, x1 + d, y1, top, top + 0.022, "accent", None if L == 0 else "concrete", "b", under=PALE if L == 0 else None)
    z = top + (0.004 if L == 0 else 0.022)
    if L == 0:
        w = 0.004
        for box in ((x0 - d, y0 - d, x1 + d, y0 - d + 0.013), (x0 - d, y0 - d + 0.013, x0 - d + 0.013, y1), (x1 + d - 0.013, y0 - d + 0.013, x1 + d, y1)):
            a, b, c, e = box
            p.quad([(a, b, top + 0.022), (c, b, top + 0.022), (c, e, top + 0.022), (a, e, top + 0.022)], *PALE)
        upright(p, (x1, y0 + w), (x0, y0 + w), z, top + 0.022, "concrete")
        upright(p, (x0 + w, y0 + w), (x0 + w, y1), z, top + 0.022, "concrete")
        upright(p, (x1 - w, y1), (x1 - w, y0 + w), z, top + 0.022, "concrete")
        p.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], "concrete", 0.3, 0.05)
    if L == 2:
        return crate(p, 0.56, 0.20, 0.86, 0.27, z, z + 0.07, "machines", "duct")
    crate(p, 0.545, 0.245, 0.875, 0.285, z, z + 0.036, "duct", "duct")
    for k in range(5):
        x = 0.565 + 0.072 * k
        if L == 0:
            lathe(p, x, 0.265, [(0.0145, z + 0.036), (0.0145, z + 0.106), (0.020, z + 0.126)], 5, "duct", 0.05, 0.02, cap=dark(p)[0])
        elif k % 2 == 0:
            crate(p, x - 0.014, 0.251, x + 0.014, 0.279, z + 0.036, z + 0.12, "duct", dark(p))
    for k, x in enumerate((0.625, 0.805)):
        air_unit(p, x, 0.135, z, 0, 0.15, k + 1)
        if L == 0:
            crate(p, x + 0.02, 0.168, x + 0.05, 0.246, z + 0.004, z + 0.032, "duct", "duct", "fb")
    if L:
        return
    for x in (0.555, 0.865):
        roof_vent(p, x, 0.055, z, 0.015, 0.024, "fan", 0)
    for x, k in ((0.555, 0), (0.645, 1)):
        upright(p, (x - 0.042, y0 - 0.004), (x + 0.042, y0 - 0.004), 0.002, 0.098, cell("docks", k, 8))
    crate(p, 0.505, y0 - 0.070, 0.695, y0, 0.104, 0.116, "accent", "concrete", "b", under=PALE)


def conveyor_bridge(p):
    """Open bridge on which painted bodies ride from the paint shop to the assembly hall."""
    L, a, b, y, z = p.level, HALL[2], PAINT[0], 0.175, 0.108
    if L == 2:
        return
    h = 0.032
    crate(p, a - 0.002, y - h, b + 0.002, y + h, z - 0.012, z, "accent", FELT, "rl", under=STEEL)
    for x, k in ((a + 0.062, 1), (a + 0.170, 11)):
        car(p, x, y, k, 90, z + 0.010 * (L == 0), 1.05)
    if L:
        return
    for s in (-1, 1):  # lattice girders and frames
        v = y + s * h
        ends = ((a, v), (b, v))[::-s]
        upright(p, *ends, z, z + 0.018, ("gallery", 0.25, 0, (0.74, 1)))
        upright(p, *beside(*ends[::-1], 0.003), z, z + 0.018, ("gallery", 0.25, 0, (0.74, 1)))
        for x in (a + 0.014, (a + b) / 2, b - 0.014):
            rod(p, (x, v, z - 0.004), (x, v, z + 0.074), 0.008)
        rod(p, ((a + b) / 2, v, 0.0), ((a + b) / 2, v, z), 0.011)
    for x in (a + 0.014, (a + b) / 2, b - 0.014):
        rod(p, (x, y - h, z + 0.072), (x, y + h, z + 0.072), 0.008)
    pipe(p, ((a, y, z + 0.068), (b, y, z + 0.068)), 0.007, 4, "hazard", (0.0, 0.4))
    for x in (a + 0.062, a + 0.170):
        rod(p, (x, y, z + 0.040), (x, y, z + 0.066), 0.007)


def power_house(p):
    """Brick boiler house with a tall chimney."""
    L, x0, y0, x1, y1, eave, ridge = p.level, 0.745, -0.205, 0.91, -0.030, 0.150, 0.200
    for a, b, k in (((x0, y0), (x1, y0), 270), ((x1, y0), (x1, y1), 270), ((x1, y1), (x0, y1), 270), ((x0, y1), (x0, y0), 129)):
        n = 2 if k == 270 and L < 2 else 1
        for i in range(n):
            upright(p, along(a, b, i / n), along(a, b, (i + 1) / n), 0.0, eave, ("front", (100 if k == 270 else 126) / 1024, k / 1024))
    pitched(p, x0, y0, x1, y1, eave, ridge, "roof", "brick", 0.010 if L == 0 else 0)
    x, y = 0.690, -0.120
    if L == 0:
        crate(p, x - 0.036, y - 0.036, x + 0.036, y + 0.036, -0.02, 0.095, "brick", "concrete")
        crate(p, x + 0.03, y - 0.014, x0, y + 0.014, 0.03, 0.070, "brick", "concrete", "rl")
        zs = (0.095, 0.27, 0.44, 0.600)
        for i, (a, b) in enumerate(zip(zs, zs[1:])):
            r, s = (0.029 - 0.009 * (z - 0.095) / 0.505 for z in (a, b))
            lathe(p, x, y, [(r, a), (s, b)], 8, "stack", 0.25, 0.05 + 0.1 * i, (0.17, 0.33))
            if i:
                lathe(p, x, y, [(r + 0.003, a - 0.005), (r + 0.003, a + 0.005)], 8, dark(p)[0], 0.006, dark(p)[2], (0.3, 0.7))
        lathe(p, x, y, [(0.020, 0.598), (0.026, 0.608), (0.026, 0.632)], 8, "concrete", 0.2, cap=dark(p)[0])
        roof_vent(p, (x0 + x1) / 2, -0.12, ridge, 0.018, 0.040, "box", 0.02)
    else:
        lathe(p, x, y, [(0.034, 0.0), (0.022, 0.630)], 6 if L == 1 else 4, "stack", 0.3, 0.05, (0.17, 0.33), cap=dark(p)[0])


def offices(p):
    """Administration at the street: three storeys, a taller middle with the clock, a board without letters on the roof."""
    L, x0, y0, x1, y1, foot, floor = p.level, -0.72, -0.850, -0.26, -0.730, 0.018, 0.088
    n, m, top = 3 if L < 2 else 2, (x0 + x1) / 2, foot + 3 * floor
    floor = (top - foot) / n
    crate(p, x0, y0, x1, y1, -0.01, foot, "concrete")
    for i in range(n):
        z = foot + i * floor
        for k, (a, b, w) in enumerate((((x0, y0), (x1, y0), 4), ((x1, y0), (x1, y1), 1), ((x1, y1), (x0, y1), 4), ((x0, y1), (x0, y0), 1))):
            upright(p, a, b, z, z + floor, ("office", w / 8, ((i * 3 + k * 2) % 8) / 8))
    d = 0.010 if L == 0 else 0
    parapet(p, x0 - d, y0 - d, x1 + d, y1 + d, top, 0.020)
    a, b, out, high = m - 0.052, m + 0.052, y0 - 0.018, top + 0.048
    if L == 2:
        return crate(p, a, out, b, y1 + 0.01, 0.0, high, ("office", 0.25, 0), "concrete")
    crate(p, a, out, b, y0 + 0.055, top, high, "brick", "concrete", f=cell("front", 4, 8, rows=(0.0, 0.48)))
    crate(p, a, out, b, y0, 0.0, top, "brick", None, "b", f=("front", 68 / 1024, 286 / 1024, (0.02, 0.98)))
    if L:
        return
    upright(p, (m - 0.045, out - 0.003), (m + 0.045, out - 0.003), 0.004, 0.088, cell("front", 0, 8))
    crate(p, m - 0.060, out - 0.008, m + 0.060, out, 0.088, 0.100, "accent", "concrete", "b", under=PALE)
    crate(p, a - 0.006, out - 0.006, b + 0.006, y0 + 0.061, high, high + 0.010, "concrete", "concrete", under="concrete")
    z = top + 0.020
    crate(p, x0 + 0.02, y0 + 0.030, m - 0.075, y0 + 0.040, z + 0.004, z + 0.052, ("accent", 0.1, 0.52, (0.3, 0.9)), PALE, under=PALE)
    for x in (x0 + 0.04, m - 0.095):
        rod(p, (x, y0 + 0.035, top), (x, y0 + 0.035, z + 0.006), 0.009)
    roof_vent(p, m + 0.10, y0 + 0.055, top + 0.002, 0.018, 0.028, "fan", 0)
    crate(p, m + 0.145, y0 + 0.035, m + 0.20, y0 + 0.095, top + 0.002, top + 0.048, "brick", "roof")
    rod(p, (m, y0 + 0.02, high + 0.008), (m, y0 + 0.02, high + 0.085), 0.008)


# ---------------------------------------------------------------- grounds

def test_track(p):
    """Oval of concrete with banked ends, two cars at speed, army vehicles under canvas inside it."""
    L, (cx, cy, s) = p.level, OVAL
    half = (8, 5, 3)[L]
    spots = [(cx + s * way, math.radians(-90 + (0 if way > 0 else 180) + 180 * i / half)) for way in (1, -1) for i in range(half + 1)]

    def ring(r, z, bank=0.0):
        return [(x + r * math.cos(a), cy + r * math.sin(a), z + bank * abs(math.cos(a)) ** 0.7) for x, a in spots]

    lines = [ring(0.180, 0.007), ring(0.222, 0.007), ring(0.266, 0.008, 0.040), ring(0.274, 0.008, 0.040), ring(0.284, 0.0)]
    skins = (("concrete", 0.05, 0.1, (0.15, 0.55)), ("concrete", 0.05, 0.4, (0.5, 0.9)), PALE, ("dock", 0.02, 910 / 1024, slat(11)))
    if L == 2:
        lines, skins = [lines[0], lines[2], lines[4]], (skins[0], skins[3])
    elif L == 1:
        lines, skins = lines[:3] + lines[4:], skins[:2] + skins[3:]
    n = len(spots)
    for low, high, skin in zip(lines, lines[1:], skins):
        for k in range(n):
            j = (k + 1) % n
            p.quad([high[k], high[j], low[j], low[k]], *skin)
    p.face([(x, y, 0.007) for x, y, _ in lines[0]], [p.sheet.uv(GREEN[0], GREEN[2] + (x - cx + 0.28) / 0.56 * GREEN[1], 0.6 + (y - cy + 0.18) * 0.55) for x, y, _ in lines[0]])
    if L == 0:
        p.quad([(cx - 0.235, cy - 0.105, 0.010), (cx + 0.235, cy - 0.105, 0.010), (cx + 0.235, cy + 0.108, 0.010), (cx - 0.235, cy + 0.108, 0.010)], "roof", 0.3)
    for k, x in enumerate((-0.185, -0.095, 0.0, 0.095, 0.19)[:5 if L < 2 else 0]):
        if k < 3:
            armour(p, cx + x, cy + 0.015)
        else:
            truck(p, cx + x, cy)
    if L:
        return
    for x, y, k, turn in ((cx - 0.05, cy - 0.200, 14, 90), (cx + 0.09, cy + 0.200, 6, -90)):
        car(p, x, y, k, turn, 0.008)


ROWS = ((-0.155, 180), (-0.300, 0), (-0.405, 180))  # y and turn of the rows of new cars
COLOURS = (0, 0, 0, 10, 10, 10, 5, 5, 5, 5, 11, 11, 11, 3, 3, 3, 3, 14, 14, 14, 6, 6, 6, 6, 16, 16, 9, 9, 9, 12, 12, 12, 20, 20, 7, 7, 7, 1, 1, 1)
STAFF = (12, 3, None, 16, 0, 9, None, 20)


def grounds(p):
    L = p.level
    if L == 2:
        crate(p, HALL[0] - 0.020, -0.880, 0.915, HALL[1], DEEP, FLOOR, "concrete", "roof", "b")
    else:
        crate(p, HALL[0] - 0.020, -0.880, 0.915, HALL[1] + 0.03, DEEP if L else -0.03, FLOOR, "concrete", "roof")
        crate(p, HALL[2], HALL[1] + 0.03, PRESS[0], 0.74, DEEP, FLOOR - 0.001, "concrete", "concrete", "frl")
    count, x0, pitch = 12, -0.724, 0.050  # no car lies across a line where split_ground cuts
    for r, (y, turn) in enumerate(ROWS):
        if L == 2:
            a, b = x0 - 0.02, x0 + pitch * 11.4
            p.quad([(a, y - 0.042, 0.010), (b, y - 0.042, 0.010), (b, y + 0.042, 0.010), (a, y + 0.042, 0.010)], "cars", 12 / 32, r * 9 / 32, (0.05, 0.60))
            continue
        for k in range(count):
            new_car(p, x0 + pitch * k, y, COLOURS[(r * count + k) % len(COLOURS)], turn, k in (0, count - 1))
    for y in (-0.205, -0.3525) if L == 0 else ():  # lines between the rows
        p.quad([(x0 - 0.03, y - 0.002, 0.007), (x0 + pitch * 11.6, y - 0.002, 0.007), (x0 + pitch * 11.6, y + 0.002, 0.007), (x0 - 0.03, y + 0.002, 0.007)], *PALE)
    track(p, (-0.855, -0.880), (-0.855, 0.735), 0.090)
    if L == 2:
        a, b = -0.240, 0.645
        crate(p, -0.89, a, -0.82, b, 0.0, 0.095, "accent")
        return p.quad([(-0.82, a, 0.095), (-0.82, b, 0.095), (-0.89, b, 0.095), (-0.89, a, 0.095)], "cars", 18 / 32, 0.25, (0.05, 0.60))
    # Railway, transporter, buses, staff.
    carrier(p, 0.215, (1, 5, 11, 0, 14, 6))
    carrier(p, -0.095, (3, 7, 9, 10, 1, 12))
    van(p, -0.855, 0.520)
    transporter(p, 0.105, -0.350, 0, (5, 11, 0, 16))
    for k, x in enumerate((-0.195, -0.120, -0.045)):
        bus(p, x, -0.590, 0, k)
    for k, c in enumerate(STAFF):
        if c is not None and (L == 0 or k % 2):
            car(p, x0 + 0.050 * k, -0.625, c, 180, FLOOR)
    truck(p, 0.555, -0.115, 0, cell("lorry", 0, 8))
    fence(p, ((-0.812, -0.872), (-0.225, -0.872)), 0.040)
    fence(p, ((0.085, -0.872), (0.912, -0.872), (0.912, -0.215)), 0.040)
    a, b, c, d = -0.215, -0.872, -0.145, -0.800
    crate(p, a, b, c, d, 0.0, 0.070, ("white", 3 / 24, 6 / 24, (0.05, 0.98)), "concrete")
    # Stillages, crates and bodies between the halls.
    for x, y, k, z, turn in ((0.325, 0.045, 0, 0, 0), (0.325, 0.045, 2, 0.032, 3), (0.390, 0.050, 1, 0, 90), (0.450, 0.045, 10, 0, 0), (0.325, 0.275, 9, 0, 90), (0.370, 0.275, 3, 0, 88), (0.325, 0.345, 12, 0, 90),
                             (0.325, 0.430, 13, 0, 90))[:8 if L == 0 else 4]:
        goods(p, x, y, k, z, turn=turn)
    if L:
        return
    crate(p, a - 0.012, b - 0.004, c + 0.012, d + 0.012, 0.070, 0.082, "accent", "concrete", under=PALE)
    crate(p, c + 0.004, -0.842, c + 0.018, -0.828, 0.0, 0.042, "accent", "accent")
    crate(p, c + 0.010, -0.838, 0.070, -0.832, 0.030, 0.038, ("hazard", 0.25, 0), ("hazard", 0.25, 0))
    for x, y, s in ((-0.500, -0.500, 1), (-0.100, -0.455, -1), (0.130, -0.800, 1)):  # lamps
        rod(p, (x, y, 0.0), (x, y, 0.140), 0.009, "concrete")
        crate(p, min(x, x + 0.036 * s), y - 0.006, max(x, x + 0.036 * s), y + 0.006, 0.138, 0.145, PALE, PALE, under=LAMP)


def build(sheet, level):
    """Car, tank and aircraft works: curved assembly halls, press and paint shops, test track, rows of new cars, siding."""
    p = Part(sheet, level)
    for piece in (assembly, press_shop, paint_shop, conveyor_bridge, power_house, offices, test_track, grounds):
        piece(p)
    if level == 2:
        lathe(p, 0.390, 0.620, [(0.056, 0.550), (0.056, 0.650), (0, 0.675)], 4, "accent", 0.5, 0.1, (0.3, 1))
        crate(p, 0.375, 0.605, 0.405, 0.635, 0.0, 0.550, STEEL)
        return p.done(), None
    tank(p, 0.390, 0.620, 0.0, 0.555, 0.095, 0.058, 9, access=False)
    if level == 0:
        pipe(p, ((0.390, 0.620, 0.0), (0.390, 0.620, 0.555)), 0.009, 4)
    return p.done(), None
