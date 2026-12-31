"""The model manor_asia, built by tools/3d/villages.py, which also paints its texture."""
from villages import *
from models.village_asia_mid import bamboo, power_pole
from models.village_asia_rich import PALE, corners, grown_box

HALL = (-0.420, 0.200, 0.300, 0.500)  # what the great roof covers; its front wall stands back behind the posts
PORCH, FLOOR, EAVE = 0.055, 0.020, 0.122
WINGS = (-0.560, -0.420, -0.400, 0.110), (0.280, -0.420, 0.440, 0.110)
GATE = (-0.180, -0.745, 0.060, -0.615)
AXIS = -0.060
X0, Y0, X1, Y1 = -0.640, -0.680, 0.520, 0.640  # the wall round it all
OFFICE = (0.640, 0.050, 1.030, 0.215)
COURT = (0.620, -0.440, 0.990, -0.030)
RED = ("coats", 0.030, 0.25 / 16, (0.3, 0.7))


# ---------------------------------------------------------------- roofs and walls

def swept(p, box, eave, mid, ridge, lip=0.030, lift=0.022, inset=0.27, turn=False):
    """Hipped below and gabled above, its corners turned up, under pale ridges; the corners rise at level 1 too, since they
    are the mark of the whole house."""
    at, long, deep = (lambda u, v, w: (box[0] + u, box[1] + v, w)), box[2] - box[0], box[3] - box[1]
    if turn:
        at, long, deep = (lambda u, v, w: (box[2] - v, box[1] + u, w)), deep, long
    L, d, m = p.level, deep * inset, deep / 2
    lift = lift if L < 2 else lift * 0.4
    dense = p.sheet.strips["kawara"][1] / p.sheet.size / 0.11

    def spot(flip, u, v, w):
        return at(long - u, deep - v, w) if flip else at(u, v, w)

    for flip in (False, True):
        for end in (False, True):
            a = deep if end else long
            e = d + (a - 2 * d) * 0.16
            outer = [-lip, e, a - e, a + lip] if L < 2 else [-lip, a + lip]
            inner = [d, e, a - e, a - d] if L < 2 else [d, a - d]
            for k in range(len(outer) - 1):
                z = [eave + lift * (q in (-lip, a + lip)) for q in outer[k:k + 2]]
                o = [(outer[k], -lip, z[0]), (outer[k + 1], -lip, z[1]), (inner[k + 1], d, mid), (inner[k], d, mid)]
                q = [spot(flip, long - v, u, w) if end else spot(flip, u, v, w) for u, v, w in o]
                uv = [p.sheet.uv("kawara", 0.13 * end + dense * u, 1.0 if i < 2 else 0.05) for i, (u, _, _) in enumerate(o)]
                # A turned-up corner is not flat: tiles and soffit are folded along the same line, or one would cut through the other.
                fold = ((0, 1, 3), (1, 2, 3)) if z[0] > z[1] else ((0, 1, 2), (0, 2, 3)) if z[1] > z[0] else ((0, 1, 2, 3),)
                for n in fold:
                    p.face([q[i] for i in n], [uv[i] for i in n])
                    if L == 0:
                        p.face([(*q[i][:2], q[i][2] - 0.004) for i in n[::-1]], [p.sheet.uv("wood", 0.2 + o[i][0] * 0.3, 0.9 - 0.6 * (i > 1)) for i in n[::-1]])
        v = 0.012 if L < 2 else 0.0
        o = [(d - v, d, mid), (long - d + v, d, mid), (long - d + v, m, ridge), (d - v, m, ridge)]
        p.face([spot(flip, *q) for q in o], [p.sheet.uv("kawara", 0.4 + dense * q[0], 1.0 if i < 2 else 0.0) for i, q in enumerate(o)])
        triangle(p, [spot(flip, long - d, d, mid), spot(flip, long - d, deep - d, mid), spot(flip, long - d, m, ridge)], "limewash")
        if L == 0:  # underside of the verges
            for b, c, z, t in ((d, m, mid, ridge), (m, deep - d, ridge, mid)):
                skinned(p, [spot(flip, long - d, c, t - 0.001), spot(flip, long - d + v, c, t - 0.001), spot(flip, long - d + v, b, z - 0.001), spot(flip, long - d, b, z - 0.001)], ("wood", 0.05, 0.3))
        if L < 2:
            for u, w in ((-lip, d), (long + lip, long - d)):
                rod(p, spot(flip, u, -lip, eave + lift + 0.002), spot(flip, w, d, mid + 0.003), 0.009, "concrete")
    if L < 2:
        w, h = 0.0055, 0.011 if deep > 0.2 else 0.008
        crate(p, d - 0.014, -w, long - d + 0.014, w, ridge - 0.006, ridge + h, PALE, PALE, at=lambda u, v, z: at(u, m + v, z))
        for u in (d - 0.020, long - d + 0.004) if L == 0 else ():  # its ends stand up
            crate(p, u, -w, u + 0.016, w, ridge - 0.004, ridge + h * 1.9, PALE, PALE, at=lambda u, v, z: at(u, m + v, z))


def rampart(p, points, high=0.056, wall="limewash"):
    """Yard wall along a line under a little roof of tiles of its own."""
    L = p.level
    h, out, step = (0.006, 0.012, 0.25) if L == 0 else (0.005, 0.012, 0.8) if L == 1 else (0.004, 0.010, 9)
    for i, (a, b) in enumerate(zip(points, points[1:])):
        n = max(1, round(math.dist(a, b) / step))
        top = high + 0.0006 * (i % 2)
        for k in range(n):
            u, v = along(a, b, k / n), along(a, b, (k + 1) / n)
            for q, r in ((u, v), (v, u)):
                upright(p, *beside(q, r, h), -0.03, top, sunk(plain(p, wall, math.dist(u, v), high), -0.03, high))
                (c, d), long = beside(q, r, out), math.dist(u, v)
                skinned(p, [(*c, top - 0.003), (*d, top - 0.003), (*r, top + 0.014), (*q, top + 0.014)], ("kawara", long * 0.5, 0.1 * k, (0.5, 1.0)))
                if L == 0:
                    skinned(p, [(*d, top - 0.004), (*c, top - 0.004), (*q, top - 0.001), (*r, top - 0.001)], ("wood", 0.1, 0.3))
        if L < 2:
            for q, r in ((a, b), (b, a)):  # gable at each end
                c, d = beside(q, r, h)[0], beside(r, q, h)[1]
                p.face([(*d, -0.03), (*c, -0.03), (*c, top), (*q, top + 0.013), (*d, top)],
                       [p.sheet.uv(plain(p, wall)[0], plain(p, wall)[2] + s, t) for s, t in ((0, 1), (0.01, 1), (0.01, 0.2), (0.005, 0.1), (0, 0.2))])


def old_tree(p, x, y, size=0.09, seed=0):
    """Broad old tree with several crowns on a forked trunk."""
    L, t = p.level, (x * 7 + y * 13 + seed) % 6.28
    s = (x * 3.1 + y * 1.7) % 1
    if L == 2:
        return lathe(p, x, y, [(size * 0.35, -0.03), (size * 1.10, size * 0.95), (0, size * 1.85)], 6, "leaves", 0.12, s, turn=t)
    crowns = ((0.10, 0, 1.02, 0.75), (0.68, 0.4, 0.70, 0.62), (0.70, 2.5, 0.74, 0.80), (0.62, 4.4, 0.66, 0.55))
    for i, (r, a, w, z) in enumerate(crowns if L == 0 else crowns[:3]):
        c, d = x + size * r * math.cos(t + a), y + size * r * math.sin(t + a)
        w, z = w * size, z * size
        profile = [(w * 0.55, z), (w, z + w * 0.42), (w * 0.66, z + w * 0.98), (0, z + w * 1.22)] if L == 0 else [(w * 0.55, z - w * 0.1), (w, z + w * 0.45), (0, z + w * 1.25)]
        lathe(p, c, d, profile, 6 if L == 0 else 5, "leaves", 0.14, s + i * 0.23, turn=t + i)
        if L == 0 and i:
            rod(p, (x, y, size * 0.35), (c, d, z + w * 0.2), size * 0.10, "bark")
    if L == 0:
        lathe(p, x, y, [(size * 0.17, -0.03), (size * 0.11, size * 0.9)], 5, "bark", 0.03)
    else:
        rod(p, (x, y, -0.03), (x, y, size * 0.8), size * 0.2, "bark")


# ---------------------------------------------------------------- the old house

def hall(p):
    L = p.level
    x0, y0, x1, y1 = HALL
    room = (x0 + 0.012, y0 + PORCH, x1 - 0.012, y1 - 0.012)
    if L < 2:
        crate(p, x0 - 0.012, y0 - 0.012, x1 + 0.012, y1, DEEP if L == 0 else -0.03, FLOOR, "concrete", "concrete")
        for k in range(3 if L == 0 else 1):  # steps
            crate(p, AXIS - 0.070, y0 - 0.050 + 0.012 * k, AXIS + 0.070, y0 - 0.012, -0.03, 0.006 + 0.006 * k if L == 0 else 0.012, "concrete", "concrete", "b")
        for k in range(8 if L == 0 else 6):
            x = x0 + 0.010 + (x1 - x0 - 0.020) * k / (7 if L == 0 else 5)
            crate(p, x - 0.006, y0 + 0.004, x + 0.006, y0 + 0.016, FLOOR, EAVE + 0.012, RED, skip="" if L == 0 else "b")
        if L == 0:
            crate(p, x0 + 0.004, y0 + 0.006, x1 - 0.004, y0 + 0.014, EAVE - 0.012, EAVE + 0.004, RED, RED, under=RED)
    walls(p, room, FLOOR if L < 2 else -0.03, EAVE + 0.012, "hall", blank="rbl")
    swept(p, HALL, EAVE, EAVE + 0.062, EAVE + 0.166, 0.040, 0.030, 0.27)
    for f in (0.2, 0.5, 0.8):
        window(p, room, "b", f, 0.060, 9, 0.050, 0.032)
    for side in "lr":
        window(p, room, side, 0.5, 0.060, 9, 0.050, 0.032)


def wing(p, box, inner):
    """Side house along the court; inner: the side with its lattice doors."""
    L = p.level
    outer, high = "l" if inner == "r" else "r", 0.074
    if L == 0:
        crate(p, *grown_box(box, 0.006), DEEP, 0.006, "concrete", "concrete")
    walls(p, box, 0.0 if L == 0 else -0.03, high, "hall", skip="fb" + outer)
    walls(p, box, 0.0 if L == 0 else -0.03, high, "greybrick", skip=inner, blank="fb")
    ridge = high + 0.090
    sweeping(p, box, high, ridge, "kawara", "greybrick", True, 0.020, 0.014)
    window(p, box, "f", 0.5, 0.030, 9, 0.044, 0.030)
    window(p, box, "f", 0.5, 0.100, 14, 0.026, 0.024)
    if L == 1:
        m = (box[0] + box[2]) / 2
        crate(p, m - 0.005, box[1] - 0.014, m + 0.005, box[3] + 0.014, ridge - 0.006, ridge + 0.008, PALE, PALE)
    x = box[0] + 0.040 if outer == "l" else box[2] - 0.040
    stack(p, x, box[3] - 0.110, high + 0.030, ridge + 0.024, "greybrick", 0.011)


def gatehouse(p):
    L, high = p.level, 0.088
    x0, y0, x1, y1 = GATE
    walls(p, GATE, 0.0 if L == 0 else -0.03, high, "greybrick", blank="frbl")
    if L < 2:
        crate(p, x0 - 0.010, y0 - 0.014, x1 + 0.010, y1 + 0.014, DEEP if L == 0 else -0.03, 0.006, "concrete", "concrete")
    swept(p, GATE, high - 0.004, high + 0.030, high + 0.084, 0.024, 0.020, 0.26)
    if L == 2:
        x, y = AXIS, y0 - 0.003
        upright(p, (x - 0.039, y), (x + 0.039, y), -0.03, 0.072, cell("entries", 6, 16))
    for side in "fb":
        picture(p, GATE, side, 0.5, 0.006, 0.078, 0.066, cell("entries", 6, 16), 0.006)
        if L == 0:
            for f in (0.5 - 0.19, 0.5 + 0.19):
                at, a, _ = facing(GATE, side)
                crate(p, a * f - 0.005, -0.012, a * f + 0.005, 0, 0.0, high - 0.004, RED, at=at)
            for f in (0.12, 0.88):
                window(p, GATE, side, f, 0.034, 9, 0.026, 0.026)
    if L == 0:
        for x in (AXIS - 0.058, AXIS + 0.058):  # drum stones beside the door
            crate(p, x - 0.006, y0 - 0.030, x + 0.006, y0 - 0.014, -0.01, 0.020, PALE, PALE)


def compound(p):
    L = p.level
    gx0, gx1, gy = GATE[0], GATE[2], Y0
    rampart(p, [(gx0, gy), (X0, gy), (X0, Y1), (X1, Y1), (X1, -0.470)])
    rampart(p, [(X1, -0.590), (X1, gy), (gx1, gy)])
    if L < 2:
        for y in (-0.470, -0.590):  # side gate to the new yard, broken through and never hung again
            crate(p, X1 - 0.012, y - 0.012, X1 + 0.012, y + 0.012, -0.03, 0.074, ("concrete", 0.05, 0.3), ("concrete", 0.05, 0.3))
        for a, b in (((HALL[0], 0.300), (X0, 0.300)), ((X1, 0.300), (HALL[2], 0.300))) if L == 0 else ():  # wall off the private garden
            rampart(p, [a, b], 0.048)
            q = along(a, b, 0.5)
            for s in (1, -1):
                skinned(p, [(q[0] - s * 0.014, q[1] - s * 0.008, 0.0), (q[0] + s * 0.014, q[1] - s * 0.008, 0.0), (q[0] + s * 0.014, q[1] - s * 0.008, 0.042), (q[0] - s * 0.014, q[1] - s * 0.008, 0.042)], cell("entries", 2, 16))
        rampart(p, [(AXIS - 0.070, -0.520), (AXIS + 0.070, -0.520)], 0.050)  # screen that hides the court from the gate
    # Court: beaten earth, flagged paths crossing in it.
    patch(p, [(-0.392, -0.605), (0.272, -0.605), (0.272, 0.185), (-0.392, 0.185)], "earth", 0.001, far=True)
    if L < 2:
        for box in ((AXIS - 0.040, -0.490, AXIS + 0.040, 0.150), (-0.390, -0.247, AXIS - 0.040, -0.190), (AXIS + 0.040, -0.247, 0.270, -0.190)):
            q = [(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])]
            patch(p, q, "concrete", 0.003, turn=box[3] - box[1] > 0.1, edge=False)
    old_tree(p, 0.120, -0.090, 0.074)
    tree(p, -0.250, -0.110, 0.050, 1)
    if L == 0:
        for x, y in ((-0.130, 0.120), (0.010, 0.120), (-0.130, -0.440), (0.010, -0.440)):  # great jars
            lathe(p, x, y, [(0.009, -0.01), (0.014, 0.012), (0.009, 0.022)], 6, "bark", 0.05, cap="leaves")
        well(p, -0.300, -0.360)
        laundry(p, (0.180, -0.420), (0.180, -0.540), seed=2)
        for y in (-0.380, -0.352):
            crate(p, 0.236, y, 0.262, y + 0.020, -0.01, 0.018, cell("goods", 0, 16), cell("goods", 1, 16))
    # Garden behind.
    if L < 2:
        beds(p, (-0.330, 0.545, 0.040, 0.615), (0, 7, 4, 6, 1))
    old_tree(p, -0.545, 0.470, 0.096)
    old_tree(p, 0.420, 0.480, 0.104, 2)
    if L == 0:
        outhouse(p, 0.160, 0.590, 0, "greybrick", "kawara")


# ---------------------------------------------------------------- the cooperative's side

def office(p):
    """Two storeys of raw concrete put up by the cooperative, with a stair head and a tank on the roof."""
    L, high = p.level, 0.068
    x0, y0, x1, y1 = OFFICE
    top = block(p, OFFICE, "cement", 2, "screed", high=high, parapet=0.016)
    door(p, OFFICE, "f", 0.5, 7, 0.044, 0.052)
    if L == 2:
        return
    if L == 0:
        for z in (high, 2 * high):  # floor slabs stand out
            crate(p, x0 - 0.006, y0 - 0.006, x1 + 0.006, y1 + 0.006, z - 0.004, z + 0.004, PALE, PALE, under=PALE)
        for k in range(5):
            x = x0 + 0.004 + (x1 - x0 - 0.008) * k / 4
            if k != 2:
                crate(p, x - 0.005, y0 - 0.005, x + 0.005, y0, -0.03, 2 * high, PALE, skip="b")
    m = (x0 + x1) / 2
    crate(p, m - 0.055, y0 - 0.050, m + 0.055, y0, 0.056, 0.063, PALE, PALE, "b", under=PALE)
    for x in (m - 0.048, m + 0.048):
        rod(p, (x, y0 - 0.044, -0.03), (x, y0 - 0.044, 0.057), 0.009, "concrete")
    crate(p, m - 0.060, y0 - 0.056, m + 0.060, y0, -0.03, 0.007, "concrete", "concrete", "b")
    head = (m - 0.040, y1 - 0.075, m + 0.040, y1 - 0.008)
    walls(p, head, top, top + 0.046, "cement", blank="frbl")
    covered(p, corners(grown_box(head, 0.005), top + 0.047), "screed")
    picture(p, head, "f", 0.5, top, 0.026, 0.040, cell("entries", 3, 16))
    tank(p, x1 - 0.050, y1 - 0.045, top, "concrete" if L else "steel", 0.022, 0.034, 0.018 if L == 0 else 0)
    if L == 0:
        aerial(p, x0 + 0.050, y1 - 0.040, top, 0.075)
        laundry(p, (x0 + 0.030, y0 + 0.045), (x0 + 0.130, y0 + 0.045), top, 0.032, 4)
        for f, z in ((0.0, 0.026), (0.0, 0.094)):  # air conditioners on the end wall
            crate(p, x0 - 0.011, y0 + 0.030, x0, y0 + 0.052, z, z + 0.015, coat(5), coat(5), "r")
        crate(p, x0 + 0.020, y0 - 0.034, x0 + 0.074, y0 - 0.029, 0.014, 0.042, RED, "wood")  # notice boards
        for x in (x0 + 0.024, x0 + 0.070):
            rod(p, (x, y0 - 0.0315, -0.03), (x, y0 - 0.0315, 0.016), 0.004, "wood")


def sports(p):
    """Concrete court: basketball in the evening, grain spread to dry at harvest."""
    L = p.level
    x0, y0, x1, y1 = COURT
    patch(p, [(0.560, -0.640), (0.660, -0.660), (1.030, -0.470), (1.060, -0.020), (1.050, 0.090), (0.560, 0.090)], "earth", 0.001, far=True)
    patch(p, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "concrete", 0.004, turn=True, edge=False, far=True)
    if L == 2:
        return
    m = (x0 + x1) / 2
    for box, k in (((x0 + 0.020, y0 + 0.030, x0 + 0.150, y0 + 0.170), 0), ((x0 + 0.170, y0 + 0.030, x0 + 0.330, y0 + 0.110), 1)):
        skinned(p, corners(box, 0.007), ("hay", 0.12, 0.1 + 0.4 * k))
    for y, s in ((y0 + 0.012, 1), (y1 - 0.012, -1)):
        rod(p, (m, y, -0.02), (m, y, 0.066), 0.007, "steel")
        b = y + s * 0.012
        for t in (1, -1):
            skinned(p, [(m - t * 0.021, b - t * 0.001, 0.056), (m + t * 0.021, b - t * 0.001, 0.056), (m + t * 0.021, b - t * 0.001, 0.084), (m - t * 0.021, b - t * 0.001, 0.084)], cell("cloth", 0, 16))
        if L == 0:
            rod(p, (m, y, 0.064), (m, b, 0.068), 0.005, "steel")
            crate(p, m - 0.006, min(b, b + s * 0.013), m + 0.006, max(b, b + s * 0.013), 0.060, 0.062, RED, RED, under=RED)
    if L == 0:
        w, white = 0.0025, ("cloth", 0.3 / 16, 0.3 / 16, (0.3, 0.6))
        for box in ((x0 + 0.03, y1 - 0.200, x1 - 0.03, y1 - 0.200 + 2 * w), (m - 0.050, y1 - 0.090, m + 0.050, y1 - 0.090 + 2 * w),
                    (m - 0.050, y1 - 0.088, m - 0.050 + 2 * w, y1 - 0.016), (m + 0.045, y1 - 0.088, m + 0.045 + 2 * w, y1 - 0.016),
                    (x0 + 0.03, y1 - 0.200, x0 + 0.03 + 2 * w, y1 - 0.016), (x1 - 0.03, y1 - 0.200, x1 - 0.03 + 2 * w, y1 - 0.016)):
            skinned(p, corners(box, 0.0065), white)


def stores(p):
    """Granary, two round grain bins, machine shed, vehicles."""
    L = p.level
    patch(p, [(-0.860, -0.560), (-0.700, -0.620), (-0.670, -0.300), (-0.670, 0.200), (-0.720, 0.330), (-0.860, 0.330)], "earth", 0.001, far=True)
    barn = (-1.030, -0.270, -0.860, 0.300)
    ridge = house(p, barn, "redbrick", "kawara", turn=True, rise=0.46, high=0.096, blank="frbl", lip=0.014)
    for f in (0.24, 0.76):
        picture(p, barn, "r", f, 0.0, 0.066, 0.064, cell("wide", 5, 8))
    picture(p, barn, "f", 0.5, 0.0, 0.066, 0.064, cell("wide", 1, 8))
    for f in (0.12, 0.31, 0.50, 0.69, 0.88):
        window(p, barn, "l", f, 0.058, 7, 0.036, 0.026)
    window(p, barn, "f", 0.5, 0.108, 14, 0.030, 0.028)
    if L < 2:
        m = (barn[0] + barn[2]) / 2
        for y, h in ((-0.130, 0.026), (0.015, 0.026), (0.160, 0.026)) if L == 0 else ((0.015, 0.120),):  # ventilators on the ridge
            box = (m - 0.018, y - h, m + 0.018, y + h)
            crate(p, *box, ridge - 0.018, ridge + 0.012, ("wood", 0.05, 0.1))
            gable_roof(p, box, ridge + 0.012, ridge + 0.028, "kawara", "timber", True, 0.007 if L == 0 else 0.004)
    for x, y in ((-0.950, -0.400), (-0.935, -0.570)):
        n = (10, 7, 5)[L]
        lathe(p, x, y, [(0.066, DEEP if L == 0 else -0.03), (0.066, 0.108)], n, "plain", 0.94 / 16, 12.03 / 16)  # rammed earth
        lathe(p, x, y, [(0.082, 0.100), (0, 0.166)], n, "thatch", 0.5)
        if L == 0:
            lathe(p, x, y, [(0.013, 0.154), (0, 0.178)], 5, "hay", 0.05)
        if L < 2:
            at = stand(x, y, 60)
            v = -0.0675
            skinned(p, [at(-0.014, v, 0.040), at(0.014, v, 0.040), at(0.014, v, 0.072), at(-0.014, v, 0.072)], cell("panes", 15, 16))
    lorry(p, -0.755, -0.030, 4, 6, load=cell("goods", 0, 16))
    tractor(p, 0.600, -0.330, 10, 0)
    trailer(p, 0.588, -0.245, 10, "hay")
    shed_ = (0.680, 0.420, 1.030, 0.560)
    open_shed(p, *shed_, 0.086, 0.064, 4, cover_skin(p, "rust", 0.35, 0.14), "concrete")
    patch(p, [(0.600, 0.260), (1.040, 0.260), (1.040, 0.420), (0.640, 0.420)], "earth", 0.001)
    if L == 0:
        tractor(p, 0.770, 0.440, 0, 2)
    if L < 2:
        pile(p, 0.880, 0.480, 0.990, 0.540, 0.036, 1)
        straw(p, -0.740, 0.440, 0.056, 0.080)
    if L == 0:
        straw(p, -0.810, 0.520, 0.040, 0.058)
        pile(p, -0.850, 0.090, -0.815, 0.180, 0.030, 0)
        pile(p, 0.590, 0.500, 0.640, 0.550, 0.026, 6)


def surroundings(p):
    L = p.level
    patch(p, [(-0.130, -1.080), (0.010, -1.080), (0.060, -0.900), (0.160, -0.780), (0.140, -0.700), (-0.260, -0.700), (-0.280, -0.780), (-0.180, -0.900)], "earth", 0.001, far=True)
    old_tree(p, -0.420, -0.840, 0.106, 1)
    old_tree(p, 0.300, -0.850, 0.094, 4)
    tree(p, 0.900, -0.590, 0.062, 1)
    tree(p, 1.020, 0.330, 0.056, 3)
    tree(p, -0.920, 0.420, 0.066, 2)
    for x, y in ((-0.180, 0.760), (0.030, 0.750), (-0.080, 0.790))[:3 - L]:
        bamboo(p, x, y, 0.170)
    if L < 2:
        poles = (0.560, -0.700), (0.585, 0.020), (0.585, 0.640)
        if L == 0:
            for x, y in poles:
                power_pole(p, x, y, 0.190)
            for a, b in zip(poles, poles[1:]):
                for s in (-0.016, 0.016):
                    rod(p, (a[0] + s, a[1], 0.178), (b[0] + s, b[1], 0.178), 0.002, "steel")
            for t in (-1, 1):  # loudspeakers
                crate(p, 0.585 + 0.010 * t - 0.007, -0.002, 0.585 + 0.010 * t + 0.007, 0.012, 0.140, 0.154, coat(5), coat(5), under=coat(5))
        beds(p, (0.080, -1.040, 0.440, -0.960), (0, 1, 7, 4, 6))


def build(sheet, level):
    """Old landowner's compound of East and Southeast Asia, 1946 to about 2000: hall, wings and gatehouse behind a wall, and beside it what
    the cooperative that took it over has built."""
    p = Part(sheet, level)
    for piece in (compound, gatehouse, hall, office, sports, stores, surroundings):
        piece(p)
    wing(p, WINGS[0], "r")
    wing(p, WINGS[1], "l")
    return p.done()
