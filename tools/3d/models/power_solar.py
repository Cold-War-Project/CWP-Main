"""The model power_solar, built by tools/3d/villages.py, which also paints its texture."""
from villages import *

LOW, HIGH, DEEP_ROW = 0.020, 0.084, 0.104  # height of the front and the back edge of a table, and its depth on the ground
PITCH = 0.190
ROWS = [-0.420 + PITCH * k for k in range(7)]  # front edges of the full rows
TRACK = (0.000, 0.110)
MODULE = 0.050  # width of one solar module; the strip holds 16
BACK = ("steel", 0.20, 0.10, (0.3, 0.7))
GREY = ("steel", 0.05, 0.01, (0.3, 0.7))
RUST = ("coats", 0.02, 8.3 / 16, (0.2, 0.8))
YARD = (0.250, -0.850, 0.850, -0.480)  # the substation
OUTLINE = [(-0.900, -0.720), (-0.780, -0.915), (0.880, -0.915), (0.925, -0.500), (0.925, 0.780), (0.700, 0.910), (-0.640, 0.910), (-0.925, 0.640)]


# ---------------------------------------------------------------- pieces

def glass(p, a, b, c, d, seed=0):
    """Sheet of modules, bottom left first: two tiers close up, one from afar, and its steel back."""
    long = math.dist(a, b)
    turn, wide = seed * 5 % 16 / 16, round(long / MODULE) / 16
    tiers = ((0.0, 0.5), (0.5, 1.0)) if p.level == 0 else ((0.0, 1.0),)
    for f, g in tiers:
        q = [tuple(u + (v - u) * w for u, v in zip(s, t)) for s, t, w in ((a, d, f), (b, c, f), (b, c, g), (a, d, g))]
        skinned(p, q, ("panels", wide, turn))
    n = np.cross(np.subtract(b, a), np.subtract(d, a))
    n = n / np.linalg.norm(n) * 0.0012
    skinned(p, [tuple(np.subtract(q, n)) for q in (b, a, d, c)], BACK)


def table(p, x0, x1, y, seed=0):
    """One table of a row. None is longer than a grid cell and each stands on its own feet, so that the row steps along with a slope."""
    glass(p, (x0, y, LOW), (x1, y, LOW), (x1, y + DEEP_ROW, HIGH), (x0, y + DEEP_ROW, HIGH), seed)
    if p.level == 2:
        return
    def under(v):
        return LOW + (HIGH - LOW) * v / DEEP_ROW - 0.002
    long = x1 - x0
    v = y + 0.082
    if p.level:  # only its back shows: the glass hides it from the front
        x = x0 + long / 2
        return upright(p, (x + 0.005, v), (x - 0.005, v), -0.04, under(0.082), GREY)
    for f in (0.18, 0.82):
        x = x0 + long * f
        rod(p, (x, v, -0.04), (x, v, under(0.082)), 0.007, "steel")
        if f > 0.5:  # one brace to the front edge
            rod(p, (x, v, -0.015), (x, y + 0.022, under(0.022)), 0.005, "steel")


def row(p, x0, x1, y, seed=0):
    """Tables of a quarter cell; at level 2 of half a cell."""
    n = max(1, round((x1 - x0) / (0.25 if p.level < 2 else 0.45)))
    gap = 0.005 if p.level < 2 else 0.0
    for k in range(n):
        a, b = (x0 + (x1 - x0) * f / n for f in (k, k + 1))
        table(p, a + gap, b - gap, y, seed + k)


def tracker(p, x, y, face, tilt=42, high=0.150, wide=0.200, deep=0.150):
    """Large panel on one post that follows the sun. 41 triangles, 10 at levels 1 and 2."""
    at, c, s, h = stand(x, y, face), math.cos(math.radians(tilt)) * deep / 2, math.sin(math.radians(tilt)) * deep / 2, wide / 2
    glass(p, at(-h, -c, high - s), at(h, -c, high - s), at(h, c, high + s), at(-h, c, high + s), int(x * 50))
    top = at(0, 0.008, high - 0.004)
    lathe(p, x, y, [(0.008, -0.04), (0.006, high - 0.004)], 5 if p.level == 0 else 3, "silo", 0.1)
    if p.level == 0:
        lathe(p, x, y, [(0.020, -0.04), (0.020, 0.008)], 5, "concrete", 0.1, cap="concrete")
        for u in (-1, 1):
            rod(p, top, at(h * 0.75 * u, 0.006, high - 0.003), 0.007, "steel")


def inverter(p, x, y, k=11):
    """Steel cabin with louvred doors on a concrete base, long side to the track."""
    L, w, d, top = p.level, 0.030, 0.062, 0.062
    body = ("coats", 0.030, (k + 0.25) / 16, (0.25, 0.75))
    crate(p, x - w, y - d, x + w, y + d, 0.004 if L == 0 else -0.03, top, body)
    e = 0.004 if L < 2 else 0
    skinned(p, [(x - w - e, y - d - e, top), (x + w + e, y - d - e, top), (x + w + e, y + d + e, top), (x - w - e, y + d + e, top)], ("silo", 0.1, 0.2))
    if L == 2:
        return
    box = x - w, y - d, x + w, y + d
    for f in (0.27, 0.73) if L == 0 else (0.5,):
        picture(p, box, "l", f, 0.008, 0.040 if L == 0 else 0.095, 0.046, cell("entries", 15, 16), 0.002)
    if L == 0:
        picture(p, box, "f", 0.5, 0.008, 0.034, 0.046, cell("entries", 2, 16), 0.002)
        crate(p, x - w - 0.008, y - d - 0.008, x + w + 0.008, y + d + 0.008, -0.05, 0.004, "concrete", "concrete")
        crate(p, x - 0.012, y + 0.016, x + 0.012, y + 0.044, top, top + 0.010, GREY, dark(p))


def sheep(p, x, y, turn, k=0):
    """Fleece with a dark head. 18 triangles, 10 at level 1."""
    if p.level == 2:
        return
    at, wool = stand(x, y, turn), ("concrete", 0.02, 0.1 + 0.2 * k, (0.1, 0.8))
    crate(p, -0.008, -0.013, 0.008, 0.015, 0.006 if p.level == 0 else -0.002, 0.025, wool, ("concrete", 0.02, 0.3, (0.1, 0.4)), at=at)
    if p.level == 0:
        crate(p, -0.004, -0.022, 0.004, -0.012, 0.014, 0.026, dark(p), dark(p), "b", at=at)


def netting(p, points, high=0.044, close=False):
    """Security fence: steel posts and two rails, seen from both sides; one broad rail at level 1."""
    if p.level == 2:
        return
    for a, b in zip(points, points[1:] + (points[:1] if close else [])):
        n = max(1, round(math.dist(a, b) / (0.30 if p.level == 0 else 0.62)))
        for i in range(n):
            c, d = along(a, b, i / n), along(a, b, (i + 1) / n)
            for z, w in ((high * 0.92, 0.0045), (high * 0.45, 0.0035)) if p.level == 0 else ((high * 0.8, 0.007),):
                for u, v in (beside(c, d, 0.0005), beside(d, c, 0.0005)):
                    upright(p, u, v, z - w / 2, z + w / 2, GREY)
            if p.level == 0:
                rod(p, (*c, -0.04), (*c, high), 0.007, "steel")
            else:
                e = along(c, d, 0.010 / math.dist(c, d))
                for u, v in (beside(c, e, 0.0006), beside(e, c, 0.0006)):
                    upright(p, u, v, -0.04, high, GREY)


# ---------------------------------------------------------------- the substation

def transformer(p, x, y):
    """Tank between two radiators, oil drum and three bushings."""
    L, grey = p.level, ("coats", 0.030, 5.25 / 16, (0.2, 0.9))
    crate(p, x - 0.046, y - 0.030, x + 0.046, y + 0.030, 0.006 if L == 0 else -0.03, 0.078, grey, grey)
    if L == 2:
        return
    for s in (-1, 1):
        for k in range(3) if L == 0 else (1,):
            w = 0.004 if L == 0 else 0.014
            u = x + s * (0.052 + 0.010 * k)
            crate(p, u - w, y - 0.027, u + w, y + 0.027, 0.014, 0.070, GREY, GREY)
    if L == 0:
        crate(p, x - 0.085, y - 0.045, x + 0.085, y + 0.045, -0.05, 0.006, "concrete", "gravel")
        pipe(p, ((x - 0.040, y + 0.018, 0.096), (x + 0.040, y + 0.018, 0.096)), 0.011, 6, "silo")
    for k in (-1, 0, 1) if L == 0 else (-1, 1):
        lathe(p, x + 0.028 * k, y - 0.012, [(0.007, 0.078), (0.004, 0.118)], 4 if L == 0 else 3, *RUST[:3])


def gantry(p, x, y0, y1, high):
    """Steel portal across y that carries the three lines on hanging insulators."""
    if p.level == 2:
        return rod(p, (x, (y0 + y1) / 2, -0.05), (x, (y0 + y1) / 2, high), 0.016, "steel")
    for y in (y0, y1):
        if p.level == 0:
            for s in (-0.022, 0.022):
                rod(p, (x + s, y, -0.05), (x, y, high), 0.009, "steel")
            rod(p, (x - 0.012, y, high * 0.45), (x + 0.012, y, high * 0.45), 0.006, "steel")
        else:
            rod(p, (x, y, -0.05), (x, y, high), 0.014, "steel")
    rod(p, (x, y0 - 0.012, high - 0.004), (x, y1 + 0.012, high - 0.004), 0.014, "steel")


def substation(p):
    L, (x0, y0, x1, y1) = p.level, YARD
    patch(p, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "gravel", 0.004, edge=False, far=True)
    house_box = (0.290, -0.800, 0.450, -0.700)
    block(p, house_box, "newbrick", blank="l" if L < 2 else "")
    door(p, house_box, "f", 0.5, 5, 0.036)
    if L == 0:
        door(p, house_box, "l", 0.5, 15, 0.034)
    m = -0.610
    for x in (0.440, 0.640):
        transformer(p, x, m)
    gantry(p, 0.540, m - 0.080, m + 0.080, 0.190)
    gantry(p, 0.780, m - 0.080, m + 0.080, 0.230)
    for k in (-1, 0, 1) if L == 0 else ():  # lines from gantry to gantry, and down to the bushings
        y = m + 0.055 * k
        rod(p, (0.540, y, 0.176), (0.780, y, 0.214), 0.0035, "steel")
        rod(p, (0.540, y, 0.186), (0.540, y, 0.160), 0.008, "coats")
        rod(p, (0.780, y, 0.226), (0.780, y, 0.200), 0.008, "coats")
        for x in (0.440, 0.640):
            rod(p, (0.540, y, 0.176), (x + 0.028 * k, m - 0.012, 0.117), 0.003, "steel")
    for k in range(3) if L == 0 else ():  # switches on their stands
        x = 0.560 + 0.060 * k
        rod(p, (x, -0.770, -0.04), (x, -0.770, 0.050), 0.009, "steel")
        lathe(p, x, -0.770, [(0.007, 0.050), (0.004, 0.084)], 4, *RUST[:3])
    if L == 0:
        rod(p, (0.560, -0.770, 0.083), (0.680, -0.770, 0.083), 0.004, "steel")
    if L == 0:
        netting(p, [(x0, y0 + 0.130), (x0, y1), (x1, y1), (x1, y0), (x0, y0)], 0.050)


# ---------------------------------------------------------------- the field

def ground(p):
    """Pasture on both sides of the track: two pieces, so that the track needs no layer above them."""
    t0, t1 = TRACK
    patch(p, [(-0.900, -0.720), (-0.780, -0.900), (t0, -0.900), (t0, 0.900), (-0.640, 0.900), (-0.910, 0.640)], "pasture", far=True)
    patch(p, [(t1, -0.900), (0.870, -0.900), (0.910, -0.500), (0.910, 0.780), (0.700, 0.900), (t1, 0.900)], "pasture", far=True)
    patch(p, [(t0, -0.940), (t1, -0.940), (t1, 0.860), (t0, 0.860)], "gravel", 0.002, turn=True, edge=False, far=True)
    if p.level < 2:
        patch(p, [(t1, -0.835), (YARD[0], -0.835), (YARD[0], -0.735), (t1, -0.735)], "gravel", 0.003, edge=False)


def build(sheet, level):
    """Solar power station of the 2000s: rows of tilted panels grazed by sheep, a few trackers, inverters, substation."""
    p = Part(sheet, level)
    ground(p)
    t0, t1 = TRACK
    left, right = t0 - 0.025, t1 + 0.030
    # Left block, its outer edge following the slanting fence; right block with the inverters at the track.
    for k, y in enumerate(ROWS):
        ends = (-0.775, -0.900, -0.900, -0.900, -0.900, -0.900, -0.775)[k]
        row(p, ends, left, y, k)
        hut_here = k in (1, 4)
        row(p, right + (0.110 if hut_here else 0.0), (0.890, 0.890, 0.890, 0.890, 0.890, 0.890, 0.765)[k], y, k + 3)
        if hut_here:
            inverter(p, right + 0.040, y + 0.055)
    for i, x in enumerate((-0.700, -0.440, -0.180)):
        tracker(p, x, -0.720 + 0.050 * (i % 2), -14)
    row(p, -0.650, left, -0.610, 9)
    substation(p)
    netting(p, [(t0 - 0.010, -0.915), OUTLINE[1], OUTLINE[0], *OUTLINE[:1:-1], (t1 + 0.010, -0.915)])
    # Most of the flock is where the rows do not hide it.
    for i, (x, y, turn) in enumerate(((-0.61, -0.845, 70), (-0.56, -0.815, 110), (-0.33, -0.830, 60), (0.175, -0.480, 200), (0.200, -0.560, 95), (-0.27, -0.850, 250),
                                      (-0.52, -0.275, 80), (0.42, -0.085, 100), (0.60, 0.300, 260), (-0.40, 0.490, 70))):
        if level == 0 or i < 4:
            sheep(p, x, y, turn, i % 3)
    pickup(p, 0.056, -0.640, 4, 7)
    trees(p, [(-0.800, 0.840), (0.850, 0.880)], 0.055)
    return p.done()
