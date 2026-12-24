"""The model corvette_gun, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *
from models.frigate_gun import chamfer, cowl, sloping_raft

STERN, STEM, WIDE, BREAK, LOW, STEP, LIP = 2.20, -2.42, 0.655, 0.541, 0.25, 0.12, 0.035
UNDER = (0.035, 0.36)
# Half breadth: 0 stern to 1 bow, share of the full breadth on deck and on the water. The forecastle starts at BREAK
FULL = ((0, 0.13, 0.08), (0.007, 0.35, 0.25), (0.022, 0.55, 0.42), (0.05, 0.73, 0.59), (0.095, 0.87, 0.76), (0.18, 0.975, 0.92),
        (BREAK, 1, 1), (0.64, 0.985, 0.94), (0.71, 0.95, 0.82), (0.77, 0.89, 0.665), (0.825, 0.80, 0.49), (0.875, 0.68, 0.335), (0.915, 0.545, 0.22),
        (0.95, 0.395, 0.13), (0.98, 0.215, 0.06), (1, 0.03, 0.014))
HULLS = (FULL, tuple(FULL[i] for i in (0, 2, 3, 5, 6, 8, 10, 12, 13, 14, 15)), tuple(FULL[i] for i in (0, 3, 5, 6, 8, 11, 13, 15)))
# Rows of plating: share of the height up to the main deck, of the overhang at stern and stem, of the flare
AFT = ((0, 0, 0, 0), (0.36, 0.85, 0, 0.55), (0.72, 1, 0, 0.95), (1, 0.70, 0, 1))
FORE = ((0, 0, 0, 0), (0.40, 0, 0.20, 0.07), (0.75, 0, 0.42, 0.24), (1, 0, 0.60, 0.44), (2, 0, 1, 1))
MAST, CASING = -0.43, 0.355


def build(sheet, level):
    """Wartime corvette, about 1945, on the lines of a whale catcher: short forecastle, open bridge, pole mast, tall funnel."""
    p = docks.Part(sheet)
    near = level == 0
    d = whaler_hull(p, level)
    l0, l1, l2 = 0.33, 0.51, 0.65
    lip = 0.018 if level < 2 else 0

    def on_deck(y):
        return d + p.rise(y)

    # Bridge: chart house, wheelhouse, open top behind canvas
    storey(p, chamfer(-0.95, -0.36, 0.41, 0.05), l0, l1, lip=lip)
    storey(p, chamfer(-0.93, -0.60, 0.33, 0.04), l1, l2 - 0.02 * (level < 2), "bridge", 0, dense=1.1)
    if level < 2:
        top = chamfer(-0.965, -0.575, 0.40, 0.045)
        slab(p, top, l2 - 0.022, l2, "deck", "steel")
        shield(p, top, l2, 0.088, (4,) if near else (), "white")
    else:
        p.box(-0.20, -0.965, 0.20, -0.575, l2 - 0.01, l2 + 0.085, "white", "dark")
    mast(p, level, l1, d)

    # Engine casing with the funnel, bandstand on its after end
    if level < 2:
        storey(p, chamfer(-0.20, 0.90, 0.26, 0.04), d - 0.01, CASING, lip=lip)
    else:
        p.box(-0.13, -0.20, 0.13, 0.90, d - 0.01, CASING, "house", "deck")
    stack(p, level, 0.12, 0.165, 0.19, CASING - 0.01, 0.89, 0.02)
    if level < 2:
        p.cylinder(0, 0.72, CASING - 0.01, CASING + 0.075, 0.075, 0.075, 8 - 2 * level, "house_plain", 0.4)
        tub(p, level, 0, 0.72, CASING + 0.105, 0.135, 0.04, 0.07)
        pom_pom(p, level, 0, 0.72, CASING + 0.11, 180)
    else:
        p.box(-0.11, 0.61, 0.11, 0.83, CASING, CASING + 0.17, "house_plain", "dark")

    p.cylinder(0, -1.25, on_deck(-1.25) - 0.03, on_deck(-1.25) + 0.036, 0.165, 0.165, (12, 8, 4)[level], "house_plain", 0.6, cap="deck")
    for s in (-1, 1):
        if level < 2:
            tub(p, level, s * 0.225, -0.495, l1 + 0.004, 0.088, 0.10, 0.065)
        else:
            p.box(s * 0.225 - 0.08, -0.57, s * 0.225 + 0.08, -0.42, l1 - 0.04, l1 + 0.07, "house_plain", "dark")
        if near:
            light_gun(p, s * 0.225, -0.495, l1 + 0.01, 30 * s)
            launch(p, s * 0.255, 0.12, d + 0.09, 0.42, 0.105)
            for y in (-0.01, 0.25):
                davit(p, s, 0.180, y, d, 0.27, 0.095)
                p.bar((s * 0.255, y, d + 0.16), (s * 0.255, y, d + 0.26), 0.012, "dark")
        elif level == 1:
            launch(p, s * 0.255, 0.12, d + 0.08, 0.42, 0.105)
        else:
            p.box(s * 0.255 - 0.05, -0.08, s * 0.255 + 0.05, 0.32, d + 0.07, d + 0.16, "white")
        if level == 1:
            p.at(s * 0.225, -0.495, l1, 30 * s)
            p.bar((0, 0.04, 0.08), (0, -0.13, 0.14), 0.032, "dark", 0.02)
            p.at()
        if level < 2:
            sloping_raft(p, level, s * 0.225, 0.62, on_deck(0.62), s)
            for y, high in ((-0.11, 0.15), (0.33, 0.12)):
                cowl(p, s * 0.088, y, CASING, high, 0.040)
    submarine_gear(p, level, on_deck)
    if near:
        bridge_gear(p, on_deck, l1, l2)
        deck_gear(p, on_deck, d)
    elif level == 1:
        for x, y, z, w, l, high in ((0, -1.93, on_deck(-1.93), 0.12, 0.045, 0.075), (0, 1.13, on_deck(1.13), 0.14, 0.055, 0.10), (-0.07, -0.87, l2, 0.055, 0.05, 0.13),
                                    (0, 0.49, CASING, 0.06, 0.06, 0.05), (0, 1.45, on_deck(1.45), 0.07, 0.13, 0.05)):
            p.box(x - w, y - l, x + w, y + l, z - 0.02, z + high, "house_plain", "steel")
    return p, {"gun_fore": (0, -1.25, d + 0.04)}


# Hull

def main_deck(s):
    """Height of the main deck's edge; the forecastle lies STEP above it."""
    return LOW + 0.075 * max(0, 1 - s / 0.3) ** 1.5 + 0.26 * max(0, (s - 0.45) / 0.55) ** 1.7


def spot_on(s, row):
    """Point of the port side at station s on a row of plating."""
    k, back, front, flare = row
    top, water = (np.interp(s, [q[0] for q in FULL], [q[i] for q in FULL]) for i in (1, 2))
    y = STERN - s * (STERN - STEM) - UNDER[0] * (1 - back) * max(0, 1 - s / 0.3) + UNDER[1] * (1 - front) * max(0, s - BREAK) / (1 - BREAK)
    return (WIDE / 2 * (water + (top - water) * flare), y, 0.07 + (main_deck(s) + STEP * (k > 1) - 0.07) * min(k, 1))


def on_side(y, share):
    """Point on the port bow at y; share of the height up to the main deck."""
    row = [share] + [float(np.interp(share, [r[0] for r in FORE], [r[i] for r in FORE])) for i in (1, 2, 3)]
    cut = UNDER[1] * (1 - row[2]) / (1 - BREAK)
    return spot_on((STERN - y - cut * BREAK) / (STERN - STEM - cut), row)


def whaler_hull(p, level):
    """Hull with short raised forecastle and round cruiser stern. Sets p.rise, p.back and p.fore (points of the deck edges); returns the main deck's height."""
    uv, ends, beds = p.sheet.uv, [], []

    def floor(rib):
        """Where the deck meets the plating, LIP below the edge."""
        (x, y, z), (v, w, h) = rib[-1], rib[-2]
        k = LIP / (z - h)
        return (max(x + (v - x) * k - 0.024, 0.004), y + (w - y) * k, z - LIP)
    for fore in (False, True):
        table = FORE if fore else AFT
        table = table if level < 2 else (table[0], table[3], table[4]) if fore else (table[0], table[2], table[3])
        ribs = []
        for s in [q[0] for q in HULLS[level] if (q[0] >= BREAK if fore else q[0] <= BREAK)]:
            rows = [spot_on(s, row) for row in table]
            x, y, _ = rows[0]
            high = main_deck(s) + STEP * fore + (main_deck(s) - 0.07) * 0.45 * (not fore)
            ribs.append(([(0, y * 0.99, -0.06 - 0.80 * x), (x * 0.96, y * 0.994, -0.06)] + rows, [1, 0.5] + [1 - (q[2] - 0.07) / (high - 0.07) for q in rows]))
        ends.append([q[-1] for q, _ in ribs])

        def skin(quad, marks, row):
            strip, flat = "side" if row > 1 else "boot", abs(quad[0][1] - quad[1][1]) < 1e-6
            p.face(quad, [uv(strip, -(q[1] + q[0] * flat) * 0.17, v if row != 1 or v == 0.5 else 0) for q, v in zip(quad, marks)])
        for (a, m), (b, n) in zip(ribs, ribs[1:]):  # b lies nearer the bow
            for i in range(len(a) - 1):
                skin([b[i], a[i], a[i + 1], b[i + 1]], [n[i], m[i], m[i + 1], n[i + 1]], i)
                skin([(-x, y, z) for x, y, z in (a[i], b[i], b[i + 1], a[i + 1])], [m[i], n[i], n[i + 1], m[i + 1]], i)
            for s in (1, -1):  # waterway
                p.panel([(s * x, y, z) for x, y, z in (b[-1], a[-1], floor(a), floor(b))][::s], "steel")
            (wa, ya, za), (wb, yb, zb) = floor(a), floor(b)
            ring = [(-wb, yb, zb), (wb, yb, zb), (wa, ya, za), (-wa, ya, za)]
            p.face(ring, [uv("deck", y * 0.080, 0.5 + x / 0.70) for x, y, _ in ring])
        beds.append([floor(q) for q, _ in ribs])
        q, m = ribs[-1 if fore else 0]
        for i in range(1, len(q) - 1):  # stem or stern
            ring, marks = [q[i], (-q[i][0], *q[i][1:]), (-q[i + 1][0], *q[i + 1][1:]), q[i + 1]], [m[i], m[i], m[i + 1], m[i + 1]]
            order = (1, 0, 3, 2) if fore else (0, 1, 2, 3)
            skin([ring[j] for j in order], [marks[j] for j in order], i)
        if level < 2:  # plating inside the ends
            (x, y, z), (v, w, h) = q[-1], floor(q)
            p.panel([(x, y, z), (-x, y, z), (-v, w, h), (v, w, h)][::1 if fore else -1], "steel")
    p.back, p.fore = ends
    x, y, z = p.fore[0]
    foot = p.back[-1][2] - LIP - 0.005
    ring = [(x, foot), (-x, foot), (-x, z), (-beds[1][0][0], z - LIP), (beds[1][0][0], z - LIP), (x, z)]  # wall at the break
    p.face([(u, y, w) for u, w in ring], [uv("house", 0.06 - u * 0.45, (z - w) / (z - foot)) for u, w in ring])
    if level < 2:
        for s in (-1, 1):  # the bulwark slopes down to the main deck
            thin(p, [(s * (x - 0.003), v, w) for v, w in ((y - 0.002, p.back[-1][2] - 0.01), (y + 0.17, LOW - 0.01), (y + 0.17, LOW + 0.006), (y - 0.002, z))], "house_plain")

    def rise(v):
        edge = beds[v <= y]
        return float(np.interp(-v, [-q[1] for q in edge], [q[2] for q in edge])) - LOW + LIP
    p.rise = rise
    return LOW - LIP


# Pieces

def mast(p, level, z, d):
    """Pole mast with crow's nest, radar lantern, yard and shrouds."""
    y, n, tip = MAST, 8 - 2 * level, 1.112
    p.bar((0, y, z - 0.01), (0, y, tip), 0.044, "mast", width_b=0.022)
    if level == 2:
        p.box(-0.04, y + 0.005, 0.04, y + 0.10, 0.945, 1.04, "canopy", "steel")
        return p.box(-0.04, y - 0.10, 0.04, y - 0.010, 0.785, 0.86, "house_plain", "dark")
    p.cylinder(0, y + 0.058, 0.952, 1.018, 0.044, 0.044, n, "canopy", n / 32)
    p.cylinder(0, y + 0.058, 1.018, 1.045, 0.050, 0.018, n, "house_plain", 0.1, cap="steel")
    p.cylinder(0, y - 0.055, 0.785, 0.860, 0.034, 0.044, n, "house_plain", 0.2, cap="dark")
    p.box(-0.055, y - 0.02, 0.055, y + 0.112, 0.940, 0.953, "steel")
    if level:
        return p.bar((-0.20, y - 0.03, 0.915), (0.20, y - 0.03, 0.915), 0.028, "steel")
    p.panel([(-0.055, y + 0.112, 0.940), (0.055, y + 0.112, 0.940), (0.055, y - 0.02, 0.940), (-0.055, y - 0.02, 0.940)], "dark")
    p.bar((0, y + 0.010, 0.86), (0, y + 0.095, 0.942), 0.018, "steel")
    p.face([(0.034 * math.cos(a), y - 0.055 + 0.034 * math.sin(a), 0.785) for a in [-math.pi * k / 4 for k in range(8)]], [p.sheet.uv("dark", 0.01 * k, 0.5) for k in range(8)])
    yard(p, y - 0.022, 0.915, 0.21, back=0.02)
    p.bar((-0.075, y, 1.085), (0.075, y, 1.085), 0.020, "steel", caps=True)
    p.bar((0, 0.50, CASING - 0.01), (0, 0.50, 0.85), 0.026, "steel", width_b=0.016)  # aerial post
    p.bar((-0.075, 0.50, 0.825), (0.075, 0.50, 0.825), 0.020, "steel", caps=True)
    for s in (-1, 1):
        feet = [(s * 0.300, -0.325, d + STEP), (s * 0.312, -0.13, d - 0.005)]
        head = np.array((s * 0.012, y + 0.012, 0.90))
        for foot in feet:
            p.bar(foot, head, 0.012, "dark")
        for t in (0.20, 0.38, 0.56):  # ratlines
            a, b = (np.array(q) + (head - q) * t for q in feet)
            wire(p, a, b, 0.012, "dark")
        wire(p, (s * 0.065, y, 1.085), (s * 0.065, 0.50, 0.825), 0.012, "dark")


def davit(p, side, x, y, z, high, reach, aft=0.0):
    """Post with an arm over the side."""
    p.bar((side * x, y, z - 0.01), (side * x, y, z + high * 0.80), 0.022, "steel")
    p.bar((side * (x - 0.008), y - aft * 0.1, z + high * 0.76), (side * (x + reach), y + aft, z + high), 0.022, "steel", caps=True)


def pom_pom(p, level, x, y, z, turn):
    """Single heavy automatic gun behind a shield, pointing to local -y."""
    p.at(x, y, z, turn)
    if level:
        p.bar((0, 0.05, 0.06), (0, -0.20, 0.15), 0.055, "dark", 0.03)
        return p.at()
    p.bar((0, 0, 0), (0, 0, 0.055), 0.065, "steel", width_b=0.05)
    p.box(-0.030, -0.045, 0.030, 0.060, 0.050, 0.100, "gun", "steel")
    for s in (-1, 1):
        thin(p, [(s * 0.016, -0.050, 0.03), (s * 0.075, -0.040, 0.03), (s * 0.075, -0.050, 0.135), (s * 0.016, -0.062, 0.135)], "gun")
    p.box(-0.058, -0.02, -0.030, 0.035, 0.055, 0.105, "dark", "raft")  # belt box
    p.bar((0, -0.04, 0.085), (0, -0.125, 0.115), 0.034, "dark", caps=True)  # water jacket
    p.bar((0, -0.12, 0.113), (0, -0.215, 0.147), 0.018, "dark", width_b=0.022, caps=True)
    p.at()


def submarine_gear(p, level, on_deck):
    """Depth charges in two racks over the stern, throwers and spare charges."""
    for s in (-1, 1):
        a, b = on_deck(1.55), on_deck(2.02)
        if level:
            p.box(s * 0.115 - 0.048, 1.55, s * 0.115 + 0.048, 2.02, a - 0.02, b + 0.075, "dark", "steel")
            for y in (1.06, 1.33) if level == 1 else ():
                p.box(s * 0.245 - 0.04, y - 0.045, s * 0.245 + 0.04, y + 0.045, on_deck(y) - 0.01, on_deck(y) + 0.09, "dark", "steel")
            continue
        for k in range(5):
            y = 1.600 + 0.094 * k
            drum(p, (s * 0.076, y, on_deck(y) + 0.052), (s * 0.154, y, on_deck(y) + 0.052), 0.036, "steel")
        for x in (0.064, 0.166):
            for up in (0.018, 0.098):
                p.bar((s * x, 1.55, a + up), (s * x, 2.03, b + up), 0.014, "steel")
            for y in (1.558, 2.02):
                h = on_deck(y)
                thin(p, [(s * x, y - 0.008, h - 0.01), (s * x, y + 0.008, h - 0.01), (s * x, y + 0.008, h + 0.098), (s * x, y - 0.008, h + 0.098)], "steel")
        for y in (1.03, 1.36):
            x, h = s * 0.262, on_deck(y)
            p.box(x - 0.024, y - 0.024, x + 0.024, y + 0.024, h - 0.01, h + 0.025, "dark")
            p.bar((x, y, h + 0.015), (x + s * 0.020, y, h + 0.068), 0.025, "steel")
            drum(p, (x + s * 0.022, y - 0.040, h + 0.088), (x + s * 0.022, y + 0.040, h + 0.088), 0.031, "steel")
        for y in (1.145, 1.245):
            p.cylinder(s * 0.255, y, on_deck(y) - 0.005, on_deck(y) + 0.080, 0.032, 0.032, 6, "steel", 0.2, cap="dark")


def bridge_gear(p, on_deck, l1, l2):
    """What stands on the open bridge and round its foot."""
    p.box(-0.125, -0.925, -0.015, -0.82, l2, l2 + 0.120, "house_plain", "steel")  # sonar hut
    thin(p, [(-0.115, -0.929, l2 + 0.092), (-0.025, -0.929, l2 + 0.092), (-0.025, -0.929, l2 + 0.114), (-0.115, -0.929, l2 + 0.114)], "glass")
    p.bar((-0.07, -0.85, l2 + 0.11), (-0.07, -0.85, l2 + 0.150), 0.016, "steel")
    turns = [math.pi * k / 3 for k in range(7)]
    for t, u in zip(turns, turns[1:]):  # loop of the direction finder
        thin(p, [(-0.07 + r * math.cos(v), -0.85, l2 + 0.180 + r * math.sin(v)) for r, v in ((0.026, t), (0.040, t), (0.040, u), (0.026, u))], "white")
    p.box(0.10, -0.90, 0.17, -0.78, l2, l2 + 0.06, "house_plain", "raft")  # chart table
    for s in (-1, 1):
        p.cylinder(s * 0.135, -0.64, l2, l2 + 0.080, 0.013, 0.013, 5, "steel", 0.1)  # signal projector
        drum(p, (s * 0.135, -0.615, l2 + 0.105), (s * 0.135, -0.675, l2 + 0.105), 0.031, "steel", "lamp")
        for y in (-0.88, -0.76, -0.64):  # splinter mats over the canvas
            p.box(s * 0.2085 - 0.0075, y - 0.050, s * 0.2085 + 0.0075, y + 0.050, l2 + 0.012, l2 + 0.080, "raft")
        float_ring(p, s * 0.205, -0.75, 0.445, s, 0.19, 0.095)
        h = on_deck(-0.985)
        p.box(s * 0.13 - 0.045, -0.985, s * 0.13 + 0.045, -0.945, h - 0.02, h + 0.065, "house_plain", "steel")  # ready ammunition
    p.bar((0, -0.485, l1), (0, -0.575, l2), 0.052, "mast", 0.014)


def deck_gear(p, on_deck, d):
    for s in (-1, 1):
        flip = np.array((s, 1, 1))
        # Anchor, chain, windlass, breakwater
        a, b = np.array(on_side(-2.00, 1.0)) + (0.016, 0, 0.01), np.array(on_side(-2.00, 0.70)) + (0.018, 0, 0)
        p.bar(a * flip, b * flip, 0.024, "dark", caps=True)
        for w in (-1, 1):
            tip = np.array(on_side(-2.00 + w * 0.062, 0.84)) + (0.018, 0, 0)
            p.bar(b * flip, tip * flip, 0.028, "dark", width_b=0.013, caps=True)
        points = [(s * x, y, on_deck(y) + 0.006) for x, y in ((0.060, -1.93), (0.040, -2.02), (0.075, -2.12))]
        for a, b in zip(points, points[1:]):
            p.bar(a, b, 0.024, "mast", 0.014)
        a, b = on_deck(-1.77) - 0.01, on_deck(-1.66) - 0.01
        thin(p, [(0, -1.77, a), (s * 0.195, -1.67, b), (s * 0.195, -1.69, b + 0.070), (0, -1.795, a + 0.075)], "house_plain")
        h = on_deck(-1.93)
        drum(p, (s * 0.035, -1.93, h + 0.040), (s * 0.095, -1.93, h + 0.040), 0.036, "dark")
        # Bollards, ventilators, lockers
        for x, y in ((0.145, -1.80), (0.262, 0.93)):
            h = on_deck(y)
            p.box(s * x - 0.024, y - 0.066, s * x + 0.024, y + 0.066, h - 0.012, h + 0.010, "steel")
            for v in (-0.038, 0.038):
                p.cylinder(s * x, y + v, h + 0.008, h + 0.052, 0.016, 0.020, 5, "dark", 0.1, cap="steel")
        # Scrambling net, half of it rolled up on the rail
        x, y0, y1, h = WIDE / 2, 0.42, 0.84, LOW
        drum(p, (s * (x - 0.020), y0, h + 0.016), (s * (x - 0.020), y1, h + 0.016), 0.020, "net")
        for k in range(3):
            a, b = 0.105 + 0.052 * k, 0.157 + 0.052 * k
            thin(p, [(s * (x + 0.003), v, w) for v, w in ((y0 + 0.02, a), (y1 - 0.02, a), (y1 - 0.02, b), (y0 + 0.02, b))], "net")
        # Sweep floats on their chocks, stern davits
        h = on_deck(1.42)
        p.bar((s * 0.062, 1.30, h + 0.045), (s * 0.062, 1.52, h + 0.045), 0.050, "antifoul", width_b=0.024, caps=True)
        thin(p, [(s * 0.062, 1.48, h + 0.045), (s * 0.062, 1.54, h + 0.045), (s * 0.062, 1.54, h + 0.105), (s * 0.062, 1.50, h + 0.105)], "steel")
        for y in (1.335, 1.45):
            p.box(s * 0.062 - 0.028, y - 0.009, s * 0.062 + 0.028, y + 0.009, h - 0.01, h + 0.028, "dark")
        davit(p, s, 0.232, 1.74, on_deck(1.74), 0.20, 0.040, 0.10)
        h = on_deck(1.13)
        drum(p, (s * 0.090, 1.13, h + 0.058), (s * 0.104, 1.13, h + 0.058), 0.049, "steel", "steel")
        # Stairs and rails
        p.bar((s * 0.225, -0.185, d), (s * 0.225, -0.305, d + 0.135), 0.052, "mast", 0.014)
        railing(p, [(s * (x - 0.010), y, z - 0.004) for x, y, z in p.fore[:1] + p.fore[1:9:2] + p.fore[8:9]], 0.075, 0.40)
        rail = [(s * (x - 0.010), y, z - 0.004) for x, y, z in p.back if y > 0.9]
        railing(p, rail + [(s * (WIDE / 2 - 0.010), 0.88, LOW - 0.004)], 0.075, 0.40)
    h = on_deck(1.13)
    drum(p, (-0.090, 1.13, h + 0.058), (0.090, 1.13, h + 0.058), 0.032, "mast")  # winch
    drum(p, (-0.140, 1.13, h + 0.058), (0.140, 1.13, h + 0.058), 0.018, "steel")
    p.box(-0.10, 1.08, 0.10, 1.18, h - 0.01, h + 0.016, "dark", "steel")
    p.box(-0.045, 1.175, 0.045, 1.235, h - 0.01, h + 0.065, "house_plain", "steel")
    h = on_deck(-1.93)
    drum(p, (-0.130, -1.93, h + 0.040), (0.130, -1.93, h + 0.040), 0.020, "steel")
    p.box(-0.034, -1.97, 0.034, -1.88, h - 0.02, h + 0.075, "house_plain", "steel")
    h = on_deck(-1.55)
    p.box(-0.055, -1.605, 0.055, -1.495, h - 0.02, h + 0.030, "steel", "house_plain")  # hatch
    p.gable(-0.044, 0.265, 0.044, 0.385, CASING - 0.005, CASING + 0.025, CASING + 0.055, "house_plain", "canopy")  # skylight
    h = on_deck(-2.30)
    p.bar((0, -2.30, h - 0.01), (0, -2.33, h + 0.19), 0.016, "steel", width_b=0.012)  # jackstaff
