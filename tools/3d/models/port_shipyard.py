"""The model port_shipyard, built by tools/3d/docks.py, which also paints its texture.

From left to right: yard with stocks and paint shed, building dock below the travelling gantry, crane quay, and a
basin with a ship fitting out; halls and offices stand at the landward end. A piece resets the frame of p.
"""
from docks import *
from models.port_docks import (slab, lane, picture_box, roll, strut, disc, pitched, plain_roof, bollard, fender, quay_ladder, light_mast, ventilator,
                               quay_crane, lorry_1950, barrels, small_boat, shaped_hull)

LONG, HEAD = 2.05, -0.54  # sea end and landward end of the dock
DOCK, KAI, X = (-0.29, 0.05), 0.305, 0.50  # sides of the dock, edge of the basin, half the plot
MID, FLOOR = -0.12, 0.018  # the dock stands dry, so its floor lies above the sea
RAILS = (-0.319, 0.079)  # of the gantry
PRIMER, RED, PALE, WHITE = (0.77, 1.0), (0.43, 0.58), (0.70, 0.77), (0.58, 0.67)  # bands of plates, hull_red, house


def both(p, points, strip, offset=0.0, rows=(0, 1)):
    """Face drawn at +x and mirrored at -x."""
    p.panel(points, strip, offset, rows)
    p.panel([(-x, y, z) for x, y, z in (points[1], points[0], points[3], points[2])], strip, offset, rows)


def railing(p, a, b, z, posts, high=0.026, strip="ochre"):
    """One rail on posts from a to b."""
    a, b = np.array((*a, z), float), np.array((*b, z), float)
    up = np.array((0, 0, high))
    strut(p, a + up, b + up, 0.007, strip)
    for k in range(posts):
        c = a + (b - a) * (k + 0.03) / (posts - 0.94)
        strut(p, c, c + up, 0.007, strip)


# The ship in the dock. Stern to the sea; every block towards the bow is less finished than the one before.

FORM = np.array(((-1.96, 0.066, 0.010, 0.125), (-1.88, 0.086, 0.034, 0.085), (-1.76, 0.102, 0.074, 0.045), (-1.58, 0.107, 0.094, 0.045),
                 (-0.96, 0.107, 0.094, 0.045), (-0.86, 0.093, 0.066, 0.045), (-0.75, 0.058, 0.022, 0.045), (-0.655, 0.012, 0.004, 0.050)))  # y, half deck, half bottom, keel
TOP, STRAKE, TANK = 0.235, 0.145, 0.088


def half(y, z):
    """Half breadth of the hull."""
    deck, low, keel = (np.interp(y, FORM[:, 0], FORM[:, k]) for k in (1, 2, 3))
    bilge = low + (deck - low) * 0.75
    if z < keel + 0.035:
        return low + (bilge - low) * (z - keel) / 0.035
    return bilge + (deck - bilge) * min((z - keel - 0.035) / (TOP - keel - 0.035), 1.1)


def edge(y):
    """Height of the deck edge, which rises to the bow."""
    return TOP + 0.022 * max(0, (y + 0.96) / 0.3) ** 2


def shell(p, ys, top, inside=False, strakes=None):
    """Plating of both sides up to top; inside also draws the frames on its inner face."""
    for a, b in zip(ys, ys[1:]):
        rows = []
        for y in (a, b):
            keel = np.interp(y, FORM[:, 0], FORM[:, 3])
            rows.append([z for z in (keel, keel + 0.035, max(STRAKE, keel + 0.04), TOP) if z < top - 0.002] + [top])
        for k in range(min(map(len, rows)) - 1):
            ring = [(y, r[k + d]) for y, r, d in ((a, rows[0], 0), (b, rows[1], 0), (b, rows[1], 1), (a, rows[0], 1))]
            both(p, [(half(y, z), y, z) for y, z in ring], "plates", a * 1.7 + k * 0.3, PRIMER if k < 2 else strakes or (0.0, 0.5))
        if inside:
            e = 0.008
            z = TANK - 0.004
            both(p, [(half(b, z) - e, b, z), (half(a, z) - e, a, z), (half(a, top) - e, a, top), (half(b, top) - e, b, top)], "box_red", a, (0.12, 0.86))
            both(p, [(half(a, top), a, top), (half(b, top), b, top), (half(b, top) - e, b, top), (half(a, top) - e, a, top)], "ochre", a, (0.2, 0.5))


def step(p, y, z0, z1):
    """Cut edge of the plating, where a block ends."""
    e = 0.008
    both(p, [(half(y, z0), y, z0), (half(y, z0) - e, y, z0), (half(y, z1) - e, y, z1), (half(y, z1), y, z1)], "ochre", 0, (0.2, 0.5))


def bulkhead(p, y, z1, strip="box_red", w=0.099):
    slab(p, -w, y - 0.004, w, y + 0.004, TANK, z1, strip, "ochre", (0.12, 0.86), "fb")


def new_ship(p, level):
    p.at(MID)
    ends = [y for y in FORM[:, 0]]
    if level == 2:
        shell(p, (-1.96, -1.76, -1.36), TOP)
        shell(p, (-1.36, -0.96), STRAKE)
        shell(p, (-0.96, -0.655), 0.10)
        for a, b, z, strip in ((-1.96, -1.76, TOP, "stained"), (-1.76, -1.36, TOP, "stained"), (-1.36, -0.96, STRAKE, "box_red"), (-0.96, -0.655, 0.10, "box_red")):
            p.panel([(half(b, z), b, z), (-half(b, z), b, z), (-half(a, z), a, z), (half(a, z), a, z)], strip)
        for y, z0, z1 in ((-1.36, STRAKE, TOP), (-0.96, 0.10, STRAKE)):
            p.panel([(half(y, z0), y, z0), (-half(y, z0), y, z0), (-half(y, z1), y, z1), (half(y, z1), y, z1)], "box_red", 0, (0.12, 0.86))
        slab(p, -0.075, -1.86, 0.075, -1.68, TOP, 0.31, "plates", rows=PRIMER)
        slab(p, -0.066, -1.9605, 0.066, -1.94, 0.125, TOP - 0.002, "plates", "", PRIMER, "f")
        return p.at()
    near = level == 0
    aft = ends[:4] + [-1.36]
    shell(p, aft, TOP)
    for c, d, rows in ((0.125, 0.160, PRIMER), (0.160, TOP, (0.0, 0.5))):  # transom
        p.panel([(-half(-1.96, c), -1.96, c), (half(-1.96, c), -1.96, c), (half(-1.96, d), -1.96, d), (-half(-1.96, d), -1.96, d)], "plates", 0.3, rows)
    for a, b in zip(aft, aft[1:]):
        w, v = half(a, TOP) - 0.001, half(b, TOP) - 0.001
        p.panel([(v, b, TOP - 0.002), (-v, b, TOP - 0.002), (-w, a, TOP - 0.002), (w, a, TOP - 0.002)], "plates", a, (0.0, 0.5))
    shell(p, (-1.36, -1.16), TOP, True)  # hold without a deck
    shell(p, (-1.16, -0.96), STRAKE, True)  # lower half of the sides
    fore = ends[4:]
    shell(p, fore, 0.104, True)  # bottom of the bow
    step(p, -1.16, STRAKE, TOP)
    step(p, -0.96, 0.104, STRAKE)
    floor = [-1.36, -0.96] + fore[1:]
    for a, b in zip(floor, floor[1:]):  # tank top
        w, v = max(half(a, TANK) - 0.007, 0.003), max(half(b, TANK) - 0.007, 0.003)
        p.panel([(v, b, TANK), (-v, b, TANK), (-w, a, TANK), (w, a, TANK)], "plates", a, (0.5, 1))
    p.panel([(0.099, -1.359, TANK), (-0.099, -1.359, TANK), (-0.099, -1.359, TOP), (0.099, -1.359, TOP)], "box_ochre", 0, (0.12, 0.86))
    bulkhead(p, -1.165, TOP - 0.004, "box_red")
    bulkhead(p, -0.965, 0.185, "box_ochre")
    slab(p, -0.075, -1.86, 0.075, -1.66, TOP - 0.003, TOP + 0.045, "plates", "plates", PRIMER)  # deckhouse
    slab(p, -0.060, -1.58, 0.060, -1.44, TOP - 0.003, TOP + 0.013, "box_red", "ochre", (0.12, 0.86))  # hatch
    lane(p, -0.054, -1.574, 0.054, -1.446, TOP + (0.0135 if near else 0.017), "dark")
    if near:
        lane(p, -0.074, -1.859, 0.074, -1.661, TOP + 0.0455, "stained")
    # frames, beams and the stem
    marks = np.linspace(-1.12, -0.70, 10) if near else (-1.12, -1.03, -0.92, -0.84, -0.76)
    for k, y in enumerate(marks):
        z0 = STRAKE - 0.01 if y < -0.96 else 0.095
        for s in (-1, 1):
            strut(p, (s * (half(y, z0) - 0.005), y, z0), (s * (half(y, TOP) - 0.004), y, edge(y)), 0.010 if near else 0.014, "box_red")
        if k % 2 == 0 and near or k in (0, 2) and not near:
            strut(p, (-half(y, TOP), y, edge(y) - 0.004), (half(y, TOP), y, edge(y) - 0.004), 0.009, "box_red")
    if near:
        rail = [-1.16, -0.96, -0.86, -0.75, -0.655]
        for a, b in zip(rail, rail[1:]):
            for s in (-1, 1):
                strut(p, (s * (half(a, TOP) - 0.003), a, edge(a)), (s * (half(b, TOP) - 0.003), b, edge(b)), 0.009, "box_red")
                if a > -1:
                    strut(p, (s * (half(a, 0.17) - 0.002), a, 0.17), (s * (half(b, 0.17) - 0.002), b, 0.17), 0.008, "box_red")
        for y in (-1.30, -1.23):  # beams over the open hold, with a strip of deck along the sides
            strut(p, (-0.102, y, TOP - 0.006), (0.102, y, TOP - 0.006), 0.010, "box_red")
        for x0, x1 in ((-0.100, -0.066), (0.066, 0.100)):
            lane(p, x0, -1.36, x1, -1.169, TOP - 0.001, "plates", (0.0, 0.5), 0.2)
        slab(p, -0.004, -1.155, 0.004, -0.72, TANK, TANK + 0.022, "box_red", "ochre", (0.12, 0.86), "rl")
        for y in (-1.06, -0.90, -0.82):  # floors on the tank top
            w = half(y, TANK) - 0.010
            slab(p, -w, y - 0.003, w, y + 0.003, TANK, TANK + 0.014, "box_red", "ochre", (0.12, 0.86), "fb")
        # second tier of the house: posts and beams only, plated at its after end
        z, h = TOP + 0.045, TOP + 0.090
        slab(p, -0.058, -1.855, 0.058, -1.80, z, h, "plates", "stained", (0.0, 0.5))
        for y in (-1.745, -1.685):
            for s in (-1, 1):
                strut(p, (s * 0.056, y, z), (s * 0.056, y, h), 0.009, "box_red")
            strut(p, (-0.060, y, h - 0.004), (0.060, y, h - 0.004), 0.009, "box_red")
        for s in (-1, 1):
            strut(p, (s * 0.056, -1.80, h - 0.004), (s * 0.056, -1.680, h - 0.004), 0.009, "box_red")
        lane(p, -0.054, -1.574, 0.054, -1.535, TOP + 0.0175, "stained")
        railing(p, (0.099, -1.62), (0.103, -1.37), TOP - 0.003, 4)
        railing(p, (-0.103, -1.37), (-0.099, -1.62), TOP - 0.003, 4)
        roll(p, (0, -1.885, 0.088), (0, -1.915, 0.088), 0.011, 5, "ochre", 0.006)  # screw and rudder
        for k in range(4):
            c, s = math.cos(k * math.pi / 2 + 0.5), math.sin(k * math.pi / 2 + 0.5)
            ring = [(c * r - s * w, -1.905 + d, 0.088 + s * r + c * w) for r, w, d in ((0.008, -0.006, 0.004), (0.036, -0.014, 0.007), (0.036, 0.014, -0.007), (0.008, 0.006, -0.004))]
            p.panel(ring, "ochre")
            p.panel(ring[::-1], "ochre")
        slab(p, -0.004, -1.962, 0.004, -1.930, 0.050, 0.150, "plates", rows=PRIMER)
        slab(p, 0.034, -0.876, 0.046, -0.864, TANK, TANK + 0.014, "glow")  # welder at work
    strut(p, (0, -0.660, 0.052), (0, -0.648, edge(-0.655) + 0.004), 0.013, "box_red")
    for k in range(9 if near else 0):  # keel blocks
        y = -1.72 + k * 0.122
        w = max(half(y, 0.05), 0.045)
        slab(p, -w, y - 0.012, w, y + 0.012, FLOOR, 0.045, "timber")
    p.at()


def staging(p, level):
    """Scaffolding on the floor of the dock along both sides of the ship."""
    p.at(MID)
    y0, y1 = -1.80, -0.93
    for s in (-1, 1):
        a, b = sorted((s * 0.112, s * 0.142))
        for i, z in enumerate((0.105, 0.170) if level == 0 else (0.165,)):
            slab(p, a, y0, b, y1 - 0.22 * i, z - 0.006, z, "timber", rows=(0.2, 0.9))
        if level:
            continue
        n = 7
        for k in range(n):
            y = y0 + 0.01 + (y1 - y0 - 0.02) * k / (n - 1)
            high = 0.205 if k < 5 else 0.135
            strut(p, (s * 0.140, y, FLOOR), (s * 0.140, y, high), 0.008, "steel")
            if k in (0, 2, 4):
                strut(p, (s * 0.142, y, FLOOR + 0.01), (s * 0.142, y + 0.142, 0.165), 0.007, "steel")
        strut(p, (s * 0.140, y0, 0.200), (s * 0.140, y1 - 0.22, 0.200), 0.007, "ochre")
        strut(p, (s * 0.140, y1 - 0.24, 0.133), (s * 0.140, y1, 0.133), 0.007, "ochre")
    p.at()


# Cranes

def goliath(p, level, y, paint="box_blue"):
    """Travelling gantry over the dock: a stiff pair of legs on the left, a hinged frame on the right, two trolleys."""
    a, b = RAILS
    low, high, near, rows = 0.570, 0.628, level == 0, (0.14, 0.86)
    p.at(0, y)

    def beam(c, d, wide, tall, wide_b=None, caps=False):
        p.bar(c, d, wide, paint, tall, wide_b, caps)

    x0, x1 = a - 0.085, b + 0.060
    if level == 2:
        slab(p, x0, -0.055, x1, 0.055, low, high, paint, "steel", rows)
        for s in (-1, 1):
            beam((a, s * 0.11, QUAY), (a, s * 0.045, low), 0.030, 0.034)
            beam((b, s * 0.10, QUAY), (b, s * 0.015, low), 0.022, 0.024)
        slab(p, a + 0.05, -0.05, a + 0.13, 0.05, high, high + 0.04, "ochre", "steel")
        return p.at()
    for s in (-1, 1):
        slab(p, x0, s * 0.043 - 0.015, x1, s * 0.043 + 0.015, low, high, paint, "steel", rows)
        p.panel([(x0, s * 0.043 + 0.015, low), (x1, s * 0.043 + 0.015, low), (x1, s * 0.043 - 0.015, low), (x0, s * 0.043 - 0.015, low)], "dark")
        # legs: the stiff ones widen to the girder
        p.bar((a, s * 0.115, QUAY + 0.045), (a, s * 0.043, low), 0.024, paint, 0.024, 0.042)
        p.bar((b, s * 0.105, QUAY + 0.045), (b, s * 0.014, low - 0.018), 0.022, paint, 0.022, 0.018)
    slab(p, x0 - 0.002, -0.028, x0 + 0.016, 0.028, low + 0.006, high - 0.004, paint, "steel", rows)
    slab(p, x1 - 0.016, -0.028, x1 + 0.002, 0.028, low + 0.006, high - 0.004, paint, "steel", rows)
    slab(p, b - 0.017, -0.052, b + 0.017, 0.052, low - 0.022, low, "ochre")
    for x in (a, b):
        slab(p, x - 0.013, -0.150, x + 0.013, 0.150, QUAY + 0.026 * near, QUAY + 0.052, paint, "steel", rows)
        z = QUAY + 0.24
        w = 0.115 - 0.072 * 0.43 if x == a else 0.105 - 0.091 * 0.45
        p.bar((x, -w, z), (x, w, z), 0.018, paint, 0.022)
    if not near:
        slab(p, a + 0.05, -0.05, a + 0.13, 0.05, high, high + 0.038, "ochre", "steel")
        p.bar((MID, 0, low), (MID, 0, 0.375), 0.012, "dark")
        return p.at()
    for x in (a, b):
        for c in (-0.108, 0.108):
            slab(p, x - 0.009, c - 0.038, x + 0.009, c + 0.038, QUAY + 0.003, QUAY + 0.027, "tyres", "")
        for s in (-1, 1):
            slab(p, x - 0.010, s * 0.155 - 0.005, x + 0.010, s * 0.155 + 0.005, QUAY + 0.012, QUAY + 0.040, "hazard")
    flights = [(a - 0.022 - 0.002 * k, -0.115 + 0.0133 * k + 0.018 * (-1) ** k, QUAY + 0.052 + 0.0876 * k) for k in range(6)]
    for c, d in zip(flights, flights[1:]):  # stairs up the stiff leg
        strut(p, c, d, 0.011, "steel")
    for s in (-1, 1):  # crab rails and walkways
        strut(p, (x0, s * 0.056, high + 0.020), (x1, s * 0.056, high + 0.020), 0.007, "ochre")
        for k in range(4):
            x = x0 + 0.006 + (x1 - x0 - 0.012) * k / 3
            strut(p, (x, s * 0.056, high), (x, s * 0.056, high + 0.020), 0.007, "ochre")
    # upper trolley carries the block, the lower one stands aside
    t = MID
    slab(p, t - 0.052, -0.050, t + 0.052, 0.050, high + 0.004, high + 0.014, "dark", "steel")
    slab(p, t - 0.040, -0.030, t + 0.026, 0.030, high + 0.014, high + 0.044, "ochre", "")
    pitched(p, t - 0.040, -0.030, t + 0.026, 0.030, high + 0.044, high + 0.054, "roof_grey", "iron", 0.003, plain=True)
    slab(p, t + 0.032, -0.020, t + 0.048, 0.020, high + 0.014, high + 0.026, "hazard", "steel")
    slab(p, a + 0.030, -0.026, a + 0.085, 0.026, low - 0.020, low - 0.002, "ochre", "dark")
    strut(p, (a + 0.057, 0, low - 0.02), (a + 0.057, 0, low - 0.115), 0.007, "dark")
    slab(p, a + 0.050, -0.010, a + 0.064, 0.010, low - 0.135, low - 0.112, "hazard")
    picture_box(p, a + 0.022, 0.060, a + 0.052, 0.086, low - 0.022, low + 0.012, "cab", 32, 9, "steel")  # cab
    for k, x in enumerate((-0.23, 0.0)):  # floodlights
        slab(p, x - 0.015, -0.064, x + 0.015, -0.058, low + 0.004, low + 0.016, "lamp")
        slab(p, x - 0.015, 0.058, x + 0.015, 0.064, low + 0.004, low + 0.016, "lamp")
    strut(p, (b + 0.03, 0.043, high), (b + 0.03, 0.043, 0.733), 0.009, "hull_red", 0.007)
    for x in (-0.048, 0.048):  # ropes and spreader; the block itself comes from build()
        for c in (-0.040, 0.040):
            strut(p, (t + x, c, high), (t + x, c, 0.408), 0.0065, "dark")
        slab(p, t + x - 0.007, -0.056, t + x + 0.007, 0.056, 0.396, 0.408, "hazard", "ochre")
    p.at()


def cantilever(p, level, x, y, turn, colour="ochre", front=0.44, back=0.19):
    """Hammerhead crane of the fitting-out quay: lattice tower, level jib to local -y with a trolley."""
    z, near = 0.560, level == 0
    p.at(x, y)
    if level:
        p.bar((0, 0, QUAY), (0, 0, z), 0.094, "lattice" if level == 1 else colour, width_b=0.066)
    else:
        def corner(k, f):
            r = 0.056 - 0.024 * f
            return ((1, 1, -1, -1)[k % 4] * r, (-1, 1, 1, -1)[k % 4] * r, QUAY + 0.012 + (z - QUAY - 0.012) * f)

        marks = (0.0, 0.30, 0.56, 0.79, 1.0)
        for k in range(4):
            p.bar(corner(k, 0), corner(k, 1), 0.013, colour)
            c = corner(k, 0)
            slab(p, c[0] - 0.012, c[1] - 0.012, c[0] + 0.012, c[1] + 0.012, QUAY, QUAY + 0.016, "deck", rows=(0.1, 0.3))
            for i, (f, g) in enumerate(zip(marks, marks[1:])):
                strut(p, corner(k + (i % 2), f), corner(k + 1 - (i % 2), g), 0.008, colour)
                if i < 3:
                    strut(p, corner(k, g), corner(k + 1, g), 0.008, colour)
    p.at(x, y, 0, turn)
    slab(p, -0.042, -0.042, 0.042, 0.042, z, z + 0.018, "dark", "steel")
    low, w, h = z + 0.024, 0.028, 0.046
    if level:
        slab(p, -w, -front, w, back, low, low + h, "lattice" if level == 1 else colour, colour)
        slab(p, -0.034, back - 0.07, 0.034, back + 0.008, low - 0.035, low + h + 0.02, "stained", "steel")
        for end in (-front * 0.72, back - 0.05) if level == 1 else ():
            strut(p, (0, 0, 0.730), (0, end, low + h), 0.012, colour)
        if level == 1:
            strut(p, (0, 0, low + h), (0, 0, 0.733), 0.016, colour)
        return p.at()
    ys = np.linspace(back, -front, 9)
    for s in (-1, 1):
        for c, g in ((low, 0), (low + h, 0.02)):
            strut(p, (s * w, back, c), (s * w, -front + g, c if g == 0 else c - 0.012), 0.010, colour)
        for k, (a, b) in enumerate(zip(ys, ys[1:])):
            strut(p, (s * w, a, low + h * (k % 2)), (s * w, b, low + (h - 0.010) * (1 - k % 2)), 0.0075, colour)
    for k, a in enumerate(ys[1:]):
        strut(p, (-w, a, low), (w, a, low), 0.0075, colour)
        if k in (1, 7):
            strut(p, (-w, a, low + h - 0.006 * (k > 5)), (w, a, low + h - 0.006 * (k > 5)), 0.0075, colour)
    lane(p, -0.012, -front + 0.02, 0.012, back, low + 0.006, "steel")
    slab(p, -0.034, back - 0.075, 0.034, back - 0.010, low + h, low + h + 0.034, "stained", "")  # winch house
    pitched(p, -0.034, back - 0.075, 0.034, back - 0.010, low + h + 0.034, low + h + 0.046, "roof_grey", "iron", 0.003, plain=True)
    slab(p, -0.024, back - 0.055, 0.024, back + 0.008, low - 0.045, low + 0.004, "deck", rows=(0.1, 0.4))  # counterweight
    peak = 0.732
    for s in (-1, 1):
        for a in (-0.034, 0.034):
            strut(p, (s * w, a, low + h), (0, 0, peak), 0.009, colour)
        strut(p, (0, 0, peak - 0.004), (s * w, -front * 0.70, low + h - 0.004), 0.007, colour)
    strut(p, (0, 0, peak - 0.004), (0, back - 0.075, low + h + 0.044), 0.007, colour)
    picture_box(p, 0.030, -0.080, 0.054, -0.046, low - 0.026, low + 0.006, "cab", 32, 4, "steel")
    t = -front * 0.72
    slab(p, -0.022, t - 0.022, 0.022, t + 0.022, low - 0.014, low - 0.002, "dark")
    for a in (-0.012, 0.012):
        strut(p, (0, t + a, low - 0.010), (0, t + a, 0.330), 0.0065, "dark")
    slab(p, -0.009, t - 0.016, 0.009, t + 0.016, 0.312, 0.332, "hazard")
    p.at()


# Yard

def block(p, level, x, y, z, w, d, h, turn=0, webs=2, stand=0.014, strip="box_red"):
    """Prefabricated piece of a hull, open at the top, on timber trestles."""
    p.at(x, y, z, turn)
    a, b = w / 2, d / 2
    if level == 2:
        slab(p, -a, -b, a, b, 0, stand + h, "plates", "", PRIMER)
        lane(p, -a, -b, a, b, stand + h, strip, (0.12, 0.86))
        return p.at()
    if level:
        stand, h, webs = 0, stand + h, 0
    if stand:
        for s in (-1, 1):
            slab(p, -a * 0.92, s * b * 0.6 - 0.009, a * 0.92, s * b * 0.6 + 0.009, 0, stand, "timber", "")
    z0, z1, e, floor = stand, stand + h, 0.007, stand + h * 0.3
    slab(p, -a, -b, a, b, z0, z1, "plates", "", PRIMER)
    a1, b1 = a - e, b - e
    ring = ((-a1, -b1), (-a1, b1), (a1, b1), (a1, -b1))
    for k in range(4):
        c, f = ring[k], ring[(k + 1) % 4]
        p.panel([(*c, floor), (*f, floor), (*f, z1), (*c, z1)], strip, k * 0.3, (0.12, 0.86))
    for box in ((-a, -b, a, -b1), (-a, b1, a, b), (-a, -b1, -a1, b1), (a1, -b1, a, b1)):
        lane(p, *box, z1, "ochre", (0.2, 0.5))
    lane(p, -a1, -b1, a1, b1, floor, "plates", (0.5, 1))
    for k in range(webs):
        c = -b1 + 2 * b1 * (k + 1) / (webs + 1)
        slab(p, -a1, c - 0.0035, a1, c + 0.0035, floor, z1 - 0.005, strip, "ochre", (0.12, 0.86), "fb")
    p.at()


def carrier(p, level, x, y, turn=0):
    """Self-propelled block carrier on many wheels, cab at -y; the load comes on top at QUAY + 0.034."""
    p.at(x, y, QUAY, turn)
    slab(p, -0.056, -0.120, 0.056, 0.120, 0.018 if level == 0 else 0, 0.034, "ochre", "steel")
    if level == 0:
        for s in (-1, 1):
            slab(p, s * 0.040 - 0.012, -0.112, s * 0.040 + 0.012, 0.112, 0, 0.020, "tyres", "")
        slab(p, -0.054, 0.120, 0.054, 0.123, 0.020, 0.033, "hazard", sides="b")
        picture_box(p, 0.014, -0.146, 0.052, -0.121, 0.016, 0.044, "cab", 32, 3, "ochre")
        slab(p, -0.050, -0.142, 0.006, -0.121, 0.012, 0.030, "ochre")
    p.at()


def plate_stack(p, level, x, y, w, d, layers, turn=0):
    """Steel plates on battens, every layer laid a little askew."""
    p.at(x, y, QUAY)
    for k in range(layers if level == 0 else 1):
        p.at(x, y, QUAY, turn + (0, 3, -2, 1)[k % 4])
        z = 0.011 * k
        f = 1 - 0.07 * k
        slab(p, -w / 2 * f, -d / 2 * f, w / 2 * f, d / 2 * f, z, z + 0.011 if level == 0 else 0.011 * layers, ("stained", "box_grey", "hull_red")[k % 3], ("stained", "steel", "plates")[(k + layers) % 3] if level == 0 else "plates", (0.45, 0.58) if k % 3 == 2 else (0, 1))
    p.at()


def pipes(p, level, x, y, long, turn=0):
    p.at(x, y, QUAY, turn)
    if level:
        slab(p, -0.036, -long / 2, 0.036, long / 2, 0, 0.024, "stained")
    else:
        for k, (a, z) in enumerate(((-0.024, 0.011), (0, 0.011), (0.024, 0.011), (-0.012, 0.031), (0.012, 0.031))):
            roll(p, (a, -long / 2 + 0.006 * (k % 3), z), (a, long / 2 - 0.007 * (k % 2), z), 0.0112, 6, ("stained", "green", "steel")[k % 3], caps="ab", cap="dark")
    p.at()


def screw(p, x, y):
    """Bronze propeller lying on a cradle."""
    p.at(x, y, QUAY)
    slab(p, -0.018, -0.018, 0.018, 0.018, 0, 0.014, "timber")
    roll(p, (0, 0, 0.014), (0, 0, 0.034), 0.012, 6, "ochre", 0.008)
    for k in range(5):
        a = 2 * math.pi * k / 5
        c, s = math.cos(a), math.sin(a)
        ring = [(c * r - s * w, s * r + c * w, z) for r, w, z in ((0.009, -0.008, 0.018), (0.036, -0.018, 0.016), (0.052, 0.002, 0.021), (0.034, 0.017, 0.027), (0.009, 0.008, 0.028))]
        for points in (ring, ring[::-1]):
            p.face(points, [p.sheet.uv("ochre", 0.03 + q[0] * 0.2, 0.4 + q[1] * 2) for q in points])
    p.at()


def bottles(p, x, y, turn=0):
    """Gas bottles in a rack."""
    p.at(x, y, QUAY, turn)
    slab(p, -0.034, -0.012, 0.034, 0.012, 0, 0.005, "steel")
    for k in range(5):
        a = -0.026 + 0.013 * k
        roll(p, (a, 0, 0.005), (a, 0, 0.036), 0.0062, 5, ("hull_blue", "box_ochre", "hull_red")[k % 3], 0.0045, rows=(0.45, 0.57))
    strut(p, (-0.034, -0.010, 0.022), (0.034, -0.010, 0.022), 0.0065, "steel")
    for s in (-1, 1):
        strut(p, (s * 0.034, -0.010, 0.004), (s * 0.034, -0.010, 0.030), 0.0065, "steel")
    p.at()


# Buildings

def bay(p, level, x0, x1, y0, y1, high, rise, inner=()):
    """Bay of the fabrication hall with its ridge along y; inner names the sides (l, r) that a neighbour hides up to a height."""
    z, m = QUAY, (x0 + x1) / 2
    eave, ridge = z + high, z + high + rise
    hidden = dict(inner)
    for key, a, b in (("r", (x1, y0), (x1, y1)), ("b", (x1, y1), (x0, y1)), ("l", (x0, y1), (x0, y0))):
        if key in hidden:
            if hidden[key] < high:
                p.panel([(*a, z + hidden[key]), (*b, z + hidden[key]), (*b, eave), (*a, eave)], "iron")
        else:
            p.wall_of(a, b, z, eave, "shed")
    pitched(p, x0, y0, x1, y1, eave, ridge, "roof_grey", "iron", 0.004, over=0.010, plain=level < 2)

    def slope(x):
        return ridge - rise * abs(x - m) / (m - x0)

    if level == 2:
        return
    slab(p, m - 0.014, y0 + 0.03, m + 0.014, y1 - 0.03, ridge - 0.010, ridge + 0.014, "iron", "steel")  # vent along the ridge
    a, b = (x1 - m) * 0.30, (x1 - m) * 0.72
    spans = ((y0 + 0.03, m * 0 + (y0 + y1) / 2 - 0.012), ((y0 + y1) / 2 + 0.012, y1 - 0.03)) if level == 0 else ((y0 + 0.03, y1 - 0.03),)
    for c, d in spans:
        for s in (-1, 1):
            ring = [(m + s * b, c, slope(m + s * b) + 0.008), (m + s * b, d, slope(m + s * b) + 0.008), (m + s * a, d, slope(m + s * a) + 0.008), (m + s * a, c, slope(m + s * a) + 0.008)]
            ring = ring if s > 0 else [ring[1], ring[0], ring[3], ring[2]]
            p.panel(ring, "glass")
            if level == 0:
                for i in range(4):
                    g, h = ring[i], ring[(i + 1) % 4]
                    p.panel([(*g[:2], g[2] - 0.012), (*h[:2], h[2] - 0.012), h, g], "steel")


def hall(p, level):
    """Fabrication hall: three bays with great doors to the dock. The middle one stands open, with a block on its way out."""
    p.at()
    xs, y0, y1 = (-0.490, -0.235, 0.020, 0.275), -0.405, -0.030
    heights = (0.165, 0.215, 0.165)
    for k in range(3):
        inner = [(key, heights[j] if 0 <= j < 3 else 0) for key, j in (("l", k - 1), ("r", k + 1)) if 0 <= j < 3]
        bay(p, level, xs[k], xs[k + 1], y0, y1, heights[k], 0.055, inner)
    for k in (0, 2) if level < 2 else (0, 1, 2):
        p.wall_of((xs[k], y0), (xs[k + 1], y0), QUAY, QUAY + heights[k], "shed", 0.8 * (k > 0))
    if level == 2:
        return
    for k, strip in ((0, "box_ochre"), (2, "box_ochre")):
        m = (xs[k] + xs[k + 1]) / 2
        for i, (a, b, d) in enumerate(((-0.088, 0.002, 0.007), (-0.002, 0.088, 0.011)) if level == 0 else ((-0.088, 0.088, 0.007),)):
            slab(p, m + a, y0 - d, m + b, y0 - 0.001, QUAY, QUAY + 0.112, strip, "steel", (0.12, 0.86), "frl")
        if level == 0:
            slab(p, m - 0.100, y0 - 0.016, m + 0.100, y0, QUAY + 0.110, QUAY + 0.117, "dark", "steel", sides="frl")
            slab(p, m - 0.018, y0 - 0.018, m + 0.018, y0, QUAY + 0.128, QUAY + 0.134, "lamp", "steel", sides="frl")
    # the open bay
    a, b, c, d = xs[1], xs[1] + 0.040, xs[2] - 0.040, xs[2]
    z, top, eave = QUAY, QUAY + 0.150, QUAY + heights[1]
    for e, f in ((a, b), (c, d)):
        p.panel([(e, y0, z), (f, y0, z), (f, y0, top), (e, y0, top)], "iron")
    p.quad([(a, y0, top), (d, y0, top), (d, y0, eave), (a, y0, eave)], "shed", 0.19, 0.005, (0.0, 0.34))
    back = y0 + 0.16
    lane(p, b, y0, c, back, z + 0.003, "deck", (0.1, 0.45))
    p.panel([(b, back, z), (c, back, z), (c, back, top), (b, back, top)], "dark")
    p.panel([(b, y0, z), (b, back, z), (b, back, top), (b, y0, top)], "iron")
    p.panel([(c, back, z), (c, y0, z), (c, y0, top), (c, back, top)], "iron")
    if level:
        return
    for x0, x1 in ((a - 0.030, b), (c, d + 0.030)):  # leaves slid aside
        slab(p, x0, y0 - 0.020, x1, y0 - 0.013, z, top + 0.002, "box_blue", "steel", (0.12, 0.86))
    slab(p, a - 0.034, y0 - 0.026, d + 0.034, y0 - 0.008, top + 0.002, top + 0.010, "dark", "steel")
    p.panel([(b + 0.02, back - 0.004, top - 0.035), (c - 0.02, back - 0.004, top - 0.035), (c - 0.02, back - 0.004, top - 0.020), (b + 0.02, back - 0.004, top - 0.020)], "lamp")
    for x, h in ((b + 0.022, 0.060), (c - 0.030, 0.030)):  # welding
        slab(p, x, back - 0.05, x + 0.012, back - 0.04, z + h, z + h + 0.010, "glow")
    for x, h in ((xs[0] - 0.003, 0.165), (xs[3] + 0.003, 0.165)):  # downpipes, ventilators
        strut(p, (x, y0 + 0.012, z), (x, y0 + 0.012, z + h - 0.004), 0.008, "steel")


def offices(p, level, x0, y0, x1, y1, z=QUAY, storey=0.058):
    """Two storeys of brick below a glazed drawing office."""
    p.at()
    top = z + 2 * storey
    for i in range(2):
        a, b = z + i * storey, z + (i + 1) * storey
        for k, (c, d, n) in enumerate((((x0, y0), (x1, y0), 3), ((x1, y0), (x1, y1), 3), ((x1, y1), (x0, y1), 3), ((x0, y1), (x0, y0), 3))):
            p.quad([(*c, a), (*d, a), (*d, b), (*c, b)], "brick", n / 16, (i * 5 + k * 3) / 16)
    if level < 2:
        slab(p, x0 - 0.006, y0 - 0.006, x1 + 0.006, y1 + 0.006, top - 0.003, top + 0.006, "house", "deck", PALE)
        e = 0.008
        slab(p, x0 + e, y0 + e, x1 - e, y1 - e, top + 0.006, top + 0.042, "glass", "")
        top, x0, y0, x1, y1 = top + 0.042, x0 + e, y0 + e, x1 - e, y1 - e
    pitched(p, x0, y0, x1, y1, top, top + 0.026, "roof_grey", "iron", 0.008, plain=True)
    if level == 0:
        m = (x0 + x1) / 2
        slab(p, m - 0.017, y0 - 0.012, m + 0.017, y0 - 0.002, z, z + 0.042, "render", "steel", offset=1 / 24 + 0.008, sides="frl")
        slab(p, m - 0.026, y0 - 0.034, m + 0.026, y0 - 0.002, z + 0.042, z + 0.048, "house", "steel", PALE)
        slab(p, m - 0.026, y0 - 0.036, m + 0.026, y0 - 0.008, z, z + 0.005, "deck", rows=(0.1, 0.3))
        ventilator(p, m, y1 - 0.05, top + 0.018, 0.020, 0.008)


def boiler_house(p, level):
    p.at()
    x0, y0, x1, y1, z = 0.318, -0.165, 0.486, -0.030, QUAY
    for a, b, n in (((x0, y0), (x1, y0), 3), ((x1, y0), (x1, y1), 2), ((x1, y1), (x0, y1), 3), ((x0, y1), (x0, y0), 2)):
        p.quad([(*a, z), (*b, z), (*b, z + 0.075), (*a, z + 0.075)], "brick", n / 16, 0.4)
    pitched(p, x0, y0, x1, y1, z + 0.075, z + 0.110, "roof", "iron", 0.006, plain=True)
    n = (8, 5, 4)[level]
    x, y = 0.350, -0.070
    roll(p, (x, y, z + 0.06), (x, y, z + 0.330), 0.019, n, "roof", 0.0125, around=0.25, rows=(0.76, 0.96), caps="")
    if level == 0:
        for h in (0.250, 0.322):
            roll(p, (x, y, z + h), (x, y, z + h + 0.012), 0.0165, n, "hull_red" if h < 0.3 else "dark", around=0.2, rows=RED if h < 0.3 else (0, 1), cap="dark")


def paint_shed(p, level, x0, y0, x1, y1):
    """Hall in which blocks are painted: pale, closed, with great ventilators and a stained apron."""
    p.at()
    z, eave, ridge, m = QUAY, QUAY + 0.105, QUAY + 0.137, (x0 + x1) / 2
    slab(p, x0, y0, x1, y1, z, eave, "stained", "")
    pitched(p, x0, y0, x1, y1, eave, ridge, "roof", "iron", 0.005, plain=True)
    if level == 2:
        return
    slab(p, m - 0.046, y1, m + 0.046, y1 + 0.007, z, z + 0.086, "box_blue", "steel", (0.12, 0.86), "frbl"[1:])
    if level == 0:
        for k in range(3):
            ventilator(p, m, y0 + 0.05 + k * 0.075, ridge - 0.006, 0.022, 0.010)
        slab(p, x0 - 0.0, y0 - 0.026, x0 + 0.044, y0, z, z + 0.050, "stained", "steel", sides="frl")  # filter
        roll(p, (x0 + 0.022, y0 - 0.013, z + 0.05), (x0 + 0.022, y0 - 0.013, z + 0.165), 0.008, 6, "steel", caps="b", cap="dark", around=0.1)
        slab(p, m - 0.016, y1, m + 0.016, y1 + 0.016, z + 0.092, z + 0.098, "lamp", "steel", sides="rbl")


# The ship in the basin

BULKER = ((0, 0.72, 0.012, 0.40), (0.05, 0.92, 0.07, 0.76), (0.15, 1, 0.18, 0.98), (0.80, 1, 0.79, 0.97), (0.90, 0.82, 0.875, 0.56), (0.965, 0.42, 0.93, 0.18), (1, 0.010, 0.965, 0.006))


def fitting_out(p, level, x, y):
    """Bulk carrier that wants only her last fittings: staging about the funnel, one hatch open, a gangway to the quay."""
    p.at(x, y)
    long, wide, high = 1.29, 0.164, 0.112
    shaped_hull(p, level, long, wide, high, "hull_blue", "hull_red" if level == 2 else "stained", BULKER, 0.030, 0.014, (3, 5) if level == 0 else (99, 0), draught=-0.09)
    deck = high - 0.002
    a, b = 0.395, 0.530  # house
    if level == 2:
        slab(p, -0.066, a, 0.066, b, deck, 0.245, "house", "steel")
        slab(p, -0.050, -0.42, 0.050, 0.34, deck, 0.135, "box_green")
        return p.at()
    hatches = (-0.420, -0.262, -0.104, 0.054, 0.212)
    for k, c in enumerate(hatches):
        slab(p, -0.054, c, 0.054, c + 0.122, deck - 0.003, deck + 0.017, "box_red", "box_green" if k != 2 else "dark", (0.12, 0.86))
        if level == 0 and k != 2:
            slab(p, -0.057, c - 0.003, 0.057, c + 0.125, deck + 0.017, deck + 0.025, "green", "box_green")
        if level == 0 and k == 2:  # cover folded up at the end of the hatch
            slab(p, -0.055, c + 0.108, 0.055, c + 0.124, deck + 0.017, deck + 0.058, "box_green", "steel", (0.12, 0.86))
    tiers = 3
    for k in range(tiers):
        w, z = (0.072, 0.066, 0.062)[k], deck + k * 0.036
        slab(p, -w, a + 0.006 * k, w, b - 0.012 * k, z - 0.003, z + 0.036, "house", "steel", offset=0.15 * k)
    z = deck + tiers * 0.036
    slab(p, -0.081, a + 0.006, 0.081, a + 0.034, z - 0.002, z + 0.010, "house", "steel", WHITE)
    slab(p, -0.052, a + 0.010, 0.052, a + 0.055, z, z + 0.028, "cab" if level == 0 else "house", "steel")
    slab(p, -0.024, b - 0.052, 0.024, b - 0.004, z - 0.04, z + 0.058, "hull_red", "dark", RED)  # funnel, primed only
    if level:
        return p.at()
    slab(p, -0.056, a + 0.006, 0.056, a + 0.059, z + 0.028, z + 0.033, "house", "steel", PALE)
    strut(p, (0, a + 0.035, z + 0.03), (0, a + 0.035, z + 0.085), 0.009, "ochre", 0.007)
    strut(p, (-0.020, a + 0.035, z + 0.066), (0.020, a + 0.035, z + 0.066), 0.008, "house")
    for s in (-1, 1):  # staging about the funnel
        for c in (b - 0.062, b + 0.004):
            strut(p, (s * 0.034, c, z - 0.040 if c > b else z), (s * 0.034, c, z + 0.074), 0.007, "steel")
        lo, hi = sorted((s * 0.026, s * 0.037))
        slab(p, lo, b - 0.064, hi, b + 0.007, z + 0.026, z + 0.031, "timber")
    slab(p, -0.037, b - 0.001, 0.037, b + 0.010, z + 0.026, z + 0.031, "timber")
    strut(p, (-0.034, b + 0.004, z + 0.052), (0.034, b + 0.004, z + 0.052), 0.007, "ochre")
    for s in (-1, 1):
        small_boat(p, s * 0.072, b - 0.045, deck + 0.072, 0.056, 0.017, 0.016, "hull_red")
    for c in (-0.281, 0.035):  # deck cranes
        roll(p, (0, c, deck - 0.002), (0, c, deck + 0.075), 0.010, 6, "ochre", around=0.3, caps="")
        slab(p, -0.014, c - 0.012, 0.014, c + 0.012, deck + 0.074, deck + 0.098, "ochre", "steel")
        strut(p, (0, c - 0.010, deck + 0.080), (0.004, c - 0.150, deck + 0.052), 0.012, "ochre", 0.008)
        strut(p, (0, c, deck + 0.098), (0.004, c - 0.140, deck + 0.058), 0.006, "dark")
    slab(p, -0.020, -0.545, 0.020, -0.515, deck - 0.004, deck + 0.024, "dark")  # windlass, foremast
    strut(p, (0, -0.495, deck - 0.004), (0, -0.495, deck + 0.105), 0.009, "ochre", 0.007)
    # patches of primer in the side, gangway, hawsers
    side = -wide / 2 - 0.002
    for c, d, h in ((-0.05, 0.10, 0.045), (0.20, 0.07, 0.060)):
        p.panel([(side, c + d, h), (side, c, h), (side, c, h + 0.034), (side, c + d, h + 0.034)], "hull_red", 0, RED)
    c, w = 0.360, 0.015
    ring = [(KAI - x - 0.040, c - w, QUAY + 0.006), (KAI - x - 0.040, c + w, QUAY + 0.006), (side + 0.02, c + w, deck + 0.012), (side + 0.02, c - w, deck + 0.012)]
    p.panel(ring[::-1], "timber")
    for d in (-w, w):
        slab(p, KAI - x - 0.040, c + d - 0.002, KAI - x - 0.034, c + d + 0.002, QUAY, QUAY + 0.030, "steel")
        strut(p, (KAI - x - 0.038, c + d, QUAY + 0.030), (side + 0.02, c + d, deck + 0.036), 0.007, "steel")
    for c, d, e, h in ((-0.525, -0.365, -0.063, 0.130), (0.600, 0.625, -0.070, 0.119)):
        strut(p, (KAI - x - 0.009, d, QUAY + 0.016), (e, c, h), 0.0065, "rope")
    p.at()


# The ground

def rail(p, x, y0, y1, z):
    lane(p, x - 0.007, y0, x + 0.007, y1, z + 0.003, "dark")
    slab(p, x - 0.003, y0, x + 0.003, y1, z + 0.003, z + 0.007, "steel", sides="rl")


def yard(p, level):
    """Two arms with the dock between them, the ground at the head, and the dock gate."""
    p.at()
    a, b = DOCK
    low, e = -0.03, 0.012
    outer = [((-X, -LONG), (a, -LONG)), ((b, -LONG), (KAI, -LONG)), ((KAI, -LONG), (KAI, HEAD)), ((KAI, HEAD), (X, HEAD)), ((X, HEAD), (X, 0)), ((X, 0), (-X, 0)), ((-X, 0), (-X, -LONG))]
    for c, d in outer:
        p.wall_of(c, d, low, QUAY, "quay")
        p.wall_of(c, d, DEEP, low, "deck")
    # inside of the dock
    for c, d in (((a, -LONG), (a, HEAD)), ((a, HEAD), (b, HEAD)), ((b, HEAD), (b, -LONG))):
        p.panel([(*c, FLOOR), (*d, FLOOR), (*d, QUAY), (*c, QUAY)], "quay", 0, (0.0, 0.5))
    if level < 2:
        for k in range(2):
            lane(p, a + 0.17 * k, -LONG, a + 0.17 * (k + 1), HEAD, FLOOR, "deck", ((0.02, 0.48), (0.52, 0.98))[k], k * 0.3)
    else:
        lane(p, a, -LONG, b, HEAD, FLOOR, "deck")
    # paving
    if level == 2:
        for box in ((-X, -LONG, a, HEAD), (b, -LONG, KAI, HEAD), (-X, HEAD, X, 0)):
            lane(p, *box, QUAY, "deck")
    else:
        lanes = ((-X + e, -0.418, "deck", (0.1, 0.48)), (-0.418, -0.342, "asphalt", (0.15, 1)), (-0.342, a - 0.010, "deck", (0.52, 0.8)), (b + 0.010, 0.106, "deck", (0.52, 0.8)), (0.106, 0.206, "deck", (0.1, 0.49)), (0.206, KAI - e, "deck", (0.51, 0.9)))
        for k, (c, d, strip, rows) in enumerate(lanes):
            lane(p, c, -LONG + e, d, HEAD + 0.010, QUAY, strip, rows, k * 0.17)
        for k, (c, d, strip, rows) in enumerate(((HEAD + 0.010, -0.478, "asphalt", (0.15, 1)), (-0.478, -0.430, "rail", (0, 1)), (-0.430, -0.210, "deck", (0.05, 0.95)), (-0.210, -e, "deck", (0.05, 0.95)))):
            lane(p, -X + e, c, X - e, d, QUAY, strip, rows, k * 0.21)
        kerb = QUAY + (0.005 if level == 0 else 0)
        for box in ((-X, -LONG, a, -LONG + e), (b, -LONG, KAI, -LONG + e), (-X, -LONG + e, -X + e, 0), (KAI - e, -LONG + e, KAI, HEAD), (X - e, HEAD, X, 0), (-X + e, -e, X - e, 0),
                    (a - 0.010, -LONG + e, a, HEAD), (b, -LONG + e, b + 0.010, HEAD), (a - 0.010, HEAD, b + 0.010, HEAD + 0.010), (KAI, HEAD, X - e, HEAD + 0.010)):
            slab(p, *box, QUAY, kerb, "quay", None, (0, 0.15), "frbl" if level == 0 else "")
    # gate: a steel box with a walkway
    y0, y1, top = -LONG + 0.004, -LONG + 0.040, 0.112
    slab(p, a, y0, b, y1, DEEP, 0.0, "hull_red", "", (0.7, 1), "f")
    slab(p, a, y0, b, y1, 0.0, top, "box_green", "timber", (0.10, 0.90), "fb")
    for x, face in ((a, "l"), (b, "r")):
        slab(p, x - 0.001, y0, x + 0.001, y1, QUAY, top, "box_green", "", (0.10, 0.90), face)
    if level:
        return
    slab(p, a, y0 - 0.004, b, y0, 0.030, 0.040, "steel", sides="f")
    for k in range(5):  # stiffeners
        x = a + 0.034 + k * 0.068
        slab(p, x - 0.005, y0 - 0.009, x + 0.005, y0, -0.05, top - 0.004, "green", sides="frl")
    for y in (y0 + 0.004, y1 - 0.004):
        railing(p, (a + 0.004, y), (b - 0.004, y), top, 5)
    for x in (a + 0.10, b - 0.10):
        roll(p, (x, y0 + 0.018, top), (x, y0 + 0.018, top + 0.020), 0.006, 5, "hull_red", 0.011, rows=RED)
    for x in RAILS:
        rail(p, x, -LONG + 0.03, HEAD + 0.02, QUAY)
        slab(p, x - 0.010, -LONG + 0.022, x + 0.010, -LONG + 0.032, QUAY, QUAY + 0.026, "hazard")
    for x in (0.135, 0.275):
        rail(p, x, -1.30, HEAD + 0.02, QUAY)
        slab(p, x - 0.009, -1.312, x + 0.009, -1.300, QUAY, QUAY + 0.024, "hazard")


def build(sheet, level):
    p, q = Part(sheet), Part(sheet)
    near = level == 0
    yard(p, level)
    hall(p, level)
    offices(p, level, 0.330, -0.385, 0.476, -0.215)
    boiler_house(p, level)
    paint_shed(p, level, -0.482, -2.000, -0.356, -1.770)
    new_ship(p, level)
    if level < 2:
        staging(p, level)
    goliath(p, level, -1.060)
    block(p, level, MID, -1.060, 0.318, 0.150, 0.130, 0.074, 0, 2, 0.0)
    cantilever(p, level, 0.185, -1.560, 28)
    quay_crane(p, level, 0.205, -0.790, -76, "green", 58, 0.40, 0.25, None, 0.070)

    # stocks on the left arm
    carrier(p, level, -0.420, -0.985)
    block(p, level, -0.420, -0.985, QUAY + 0.034, 0.118, 0.190, 0.062, 0, 3, 0.006)
    block(p, level, -0.424, -0.690, QUAY, 0.110, 0.150, 0.050, 0, 2)
    block(p, level, -0.426, -1.610, QUAY, 0.108, 0.140, 0.066, 0, 2, strip="box_ochre")
    if level < 2:
        block(p, level, -0.108, -0.445, QUAY, 0.130, 0.110, 0.070, 0, 1)
        for x, y, w, d, n, turn in ((-0.450, -1.215, 0.062, 0.140, 4, 0), (-0.378, -1.235, 0.056, 0.120, 3, 0), (0.205, -1.830, 0.100, 0.150, 3, 0)):
            plate_stack(p, level, x, y, w, d, n, turn)
        pipes(p, level, -0.432, -1.425, 0.160)
    for x, y, turn, strip, load in ((-0.372, -0.508, 82, "box_green", "crate"), (0.205, -1.250, 4, "box_blue", None)):
        lorry_1950(p, level, x, y, turn, strip, load)
    for x, y, turn in ((-0.352, -1.700, 0), (0.108, -1.940, 0), (0.290, -0.640, 90)):
        light_mast(p, level, x, y, 0.27, turn)
    if near:
        screw(p, 0.215, -1.975)
        bottles(p, -0.365, -1.420, 90)
        barrels(p, level, -0.366, -1.735, 0, ((0, 0), (0.024, 0.002), (0.012, 0.022)), "hull_red", 0.0105, 0.028)
        barrels(p, level, 0.130, -0.615, 0, ((0, 0), (0.024, 0.004)), "ochre", 0.0105, 0.028)
        for x, c in ((DOCK[0] - 0.005, -1.0), (DOCK[1] + 0.005, 1.0)):
            for a, b in ((-1.97, -1.30), (-0.86, -0.55)):
                railing(p, (x, a), (x, b), QUAY + 0.004, 5 if a < -1 else 3)
        railing(p, (DOCK[0] + 0.01, HEAD + 0.005), (DOCK[1] - 0.01, HEAD + 0.005), QUAY + 0.004, 4)
        for k in range(5):
            y = -1.970 + k * 0.330
            bollard(p, level, KAI - 0.009, y, QUAY + 0.004, 0.0075)
            fender(p, KAI, y + 0.09, "r", 0.026)
        for x, y, face in ((KAI, -1.40, "r"), (-X, -1.20, "l"), (0.40, HEAD, "f")):
            quay_ladder(p, x, y, face)
        quay_ladder(p, DOCK[0], -0.62, "r", z0=FLOOR)
    fitting_out(q, level, 0.402, -1.275)
    return p, q
