"""The model battlecruiser, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *
from models.cruiser_gun import searchlight
from models.frigate_gun import cowl

STERN, STEM, WIDE, BREAK, LOW, STEP = 6.80, -7.00, 1.72, 0.2412, 0.55, 0.17
UNDER = (0.24, 0.20)
# Half breadth: 0 stern to 1 bow, share of the full breadth on deck and on the water. The forecastle starts at BREAK
FINE = ((0, 0.20, 0.08), (0.007, 0.34, 0.18), (0.025, 0.50, 0.33), (0.06, 0.67, 0.53), (0.11, 0.81, 0.74), (0.17, 0.90, 0.88), (BREAK, 0.965, 0.96),
        (0.34, 1, 1), (0.56, 1, 0.99), (0.64, 0.955, 0.90), (0.71, 0.87, 0.755), (0.77, 0.76, 0.585), (0.82, 0.64, 0.43), (0.87, 0.49, 0.285),
        (0.91, 0.355, 0.18), (0.945, 0.225, 0.10), (0.975, 0.105, 0.042), (0.992, 0.038, 0.016), (1, 0.014, 0.010))
HULLS = (FINE, tuple(FINE[i] for i in (0, 2, 3, 5, 6, 7, 8, 10, 12, 14, 15, 16, 18)), tuple(FINE[i] for i in (0, 3, 6, 8, 11, 14, 18)))
# Rows of plating: share of the height up to the main deck, of the overhang at stern and stem, of the flare
AFT = ((0, 0, 0, 0), (0.45, 0.62, 0, 0.35), (1, 1, 1, 1))
FORE = ((0, 0, 0, 0), (0.42, 0, 0.34, 0.20), (1, 0, 0.80, 0.66), (2, 0, 1, 1))


def build(sheet, level):
    """European battlecruiser, rebuilt before 1940: four twin turrets, block bridge, two upright funnels with the catapult deck between."""
    p = docks.Part(sheet)
    near = level == 0
    n = (5, 4, 2)[level]
    d = long_hull(p, level)
    f = d + STEP  # forecastle deck amidships
    l1, l2 = f + 0.24, f + 0.46
    lip = 0.03 if level < 2 else 0

    def deck(y):
        return d + p.rise(y)
    for y in (-3.05, 3.05):
        p.cylinder(0, y, deck(y) - 0.04, deck(y) + 0.28, 0.27, 0.27, (16, 10, 6)[level], "house_plain", 0.8, cap="deck")
    for y in (-4.15, 4.15) if level < 2 else ():
        p.cylinder(0, y, deck(y) - 0.04, deck(y) + 0.016, 0.30, 0.30, (16, 10)[level], "steel", 0.8, cap="deck")

    # Shelter decks: the walls step in where the side turrets stand, the roof runs on above them
    for walls, roof in ((((-2.50, 0.30), (-2.42, 0.46), (-2.20, 0.54), (-1.53, 0.54), (-1.53, 0.38), (-0.52, 0.38)), rounded(-2.53, -0.50, 1.14, 0.30, 0, n)),
                        (((0.44, 0.38), (2.08, 0.38), (2.08, 0.46), (2.34, 0.46), (2.46, 0.32)), rounded(0.43, 2.49, 1.06, 0, 0.22, n))):
        if level == 2:
            storey(p, roof, f, l1, lip=0)
            continue
        ring = [(-x, y) for y, x in walls] + [(x, y) for y, x in walls[::-1]]
        loft(p, [(*q, f - 0.01) for q in ring], [(*q, l1 - 0.02) for q in ring], "house")
        slab(p, roof, l1 - 0.022, l1, "deck", "steel")
        if near:
            railing(p, [(*q, l1) for q in grow(roof, -0.014)], 0.075, 0.42, 1, True)

    tower_bridge(p, level, n, l1, l2, lip)

    # Hangars beside the after funnel, boats on their roofs
    for s in (-1, 1):
        a, b = sorted((s * 0.235, s * 0.625))
        if level < 2:
            p.box(a, 0.42, b, 1.10, f - 0.01, f + 0.36, "house_plain", "deck")
        else:
            p.box(a, 0.42, b, 1.10, f, f + 0.40, "house_plain", "white")
        if near:
            p.box(a - 0.015, 0.40, b + 0.015, 1.115, f + 0.345, f + 0.368, "steel", "deck")
            x0, x1 = sorted((s * 0.27, s * 0.59))  # roller shutter in its frame
            p.panel([(x0, 0.408, f + 0.04), (x1, 0.408, f + 0.04), (x1, 0.408, f + 0.30), (x0, 0.408, f + 0.30)], "grille")
            for x in (x0 - 0.008, x1 + 0.008):
                p.bar((x, 0.408, f), (x, 0.408, f + 0.32), 0.020, "steel")
            p.bar((x0 - 0.02, 0.402, f + 0.315), (x1 + 0.02, 0.402, f + 0.315), 0.034, "steel", caps=True)
            for y in (0.62, 0.86):
                p.box(a + 0.02, y - 0.015, b - 0.02, y + 0.015, f + 0.36, f + 0.395, "dark")
        for x, long, wide, cover in ((0.335, 0.50, 0.14, "white"), (0.52, 0.46, 0.12, "house_plain")) if level < 2 else ():
            launch(p, s * x, 0.745, f + 0.385, long, wide, cover)

    # After control position
    house = storey(p, rounded(1.58, 2.06, 0.42, 0.06, 0.14, n), l1, l2 + 0.06, lip=lip)
    big_director(p, level, 0, 1.84, l2 + 0.06, 0.80, False)
    if near:
        shield(p, house, l2 + 0.06, 0.06)

    # Funnels
    for y in (-0.80, 0.74):
        if level < 2:
            p.cylinder(0, y, l1 - 0.005, l1 + 0.07, 0.245, 0.245, (14, 8)[level], "house_plain", 0.6, cap="deck")
        upright_funnel(p, level, y, 0.41, 0.47, l1, f + 1.38)
    if near:
        for y, way in ((-0.80, 1), (0.74, -1)):  # searchlight platforms facing the catapult deck
            z, v = f + 0.84, y + way * 0.31
            ring = rounded(v - 0.10, v + 0.10, 0.66, 0.03, 0.03, 2)
            slab(p, ring, z, z + 0.02, "deck", "steel")
            shield(p, ring, z + 0.02, 0.035, strip="steel")
            for s in (-1, 1):
                p.bar((s * 0.25, v + way * 0.05, z), (s * 0.12, y + way * 0.20, z - 0.24), 0.024, "steel")
                searchlight(p, s * 0.225, v, z + 0.02, s)
    elif level == 1:
        for y in (-0.49, 0.43):
            p.box(-0.32, y - 0.09, 0.32, y + 0.09, f + 0.84, f + 0.92, "house_plain", "dark")

    masts(p, level, n, l1, l2)
    aircraft(p, level, f)

    # Guns
    for s in (-1, 1):
        for y in (-1.28, -0.81, 1.36, 1.83):
            side_turret(p, level, s * 0.60, y, f, 90 * s)
        for x, y, z in ((0.41, -0.80, l1 + 0.17), (0.40, 1.62, l1 + 0.10)):
            pom_pom(p, level, s * x, y, z, l1, 90 * s)
    pom_pom(p, level, 0, 2.27, l1 + 0.05, l1, 180)

    if near:
        gear(p, deck, f, l1, l2)
        forecastle(p, deck)
        quarterdeck(p, deck, f)
    elif level == 1:
        h = deck(-5.30)
        block(p, -5.42, -5.18, 0.74, h - 0.03, h + 0.08, side="house_plain", top="steel")
        for s in (-1, 1):
            launch(p, s * 0.84, 2.36, f + 0.10, 0.50, 0.12)
        for x, y, w, l, high in ((0, -5.90, 0.17, 0.08, 0.08), (0, 5.05, 0.12, 0.16, 0.06), (0, 5.62, 0.09, 0.12, 0.07)):
            p.box(x - w, y - l, x + w, y + l, deck(y) - 0.02, deck(y) + high, "house_plain", "steel")
    return p, {"gun_fore": (0, -4.15, d + 0.03), "gun_fore_high": (0, -3.05, d + 0.29), "gun_aft_high": (0, 3.05, d + 0.29, 180), "gun_aft": (0, 4.15, d + 0.03, 180)}


# Hull

def main_deck(s):
    """Height of the main deck's edge; the forecastle lies STEP above it."""
    return LOW + 0.04 * max(0, 1 - s / 0.2) ** 1.5 + 0.21 * max(0, (s - 0.5) / 0.5) ** 1.6


def spot_on(s, row, fore):
    """Point of the port side at station s on a row (share of height, stern overhang, stem overhang, flare)."""
    k, back, front, flare = row
    top, water = (np.interp(s, [q[0] for q in FINE], [q[i] for q in FINE]) for i in (1, 2))
    y = STERN - s * (STERN - STEM) - UNDER[0] * (1 - back) * max(0, 1 - s / BREAK) * (not fore) + UNDER[1] * (1 - front) * max(0, 2 * s - 1)
    return (WIDE / 2 * (water + (top - water) * flare), y, 0.07 + (main_deck(s) + STEP * (k > 1) - 0.07) * min(k, 1))


def on_side(s, share):
    """Point on the port bow at station s; share of the height up to the main deck."""
    return np.array(spot_on(s, [share] + [float(np.interp(share, [r[0] for r in FORE], [r[i] for r in FORE])) for i in (1, 2, 3)], True))


def long_hull(p, level):
    """Hull with a forecastle deck over two thirds of its length. Sets p.rise, p.back and p.fore (the two deck edges); returns the low deck's height."""
    uv, low = p.sheet.uv, 0.035
    lines, ends = [s for s, *_ in HULLS[level]], []
    for fore in (False, True):
        table = (FORE if fore else AFT) if level < 2 else ((FORE[0], FORE[3]) if fore else (AFT[0], AFT[2]))
        ribs = []
        for s in lines:
            if (s >= BREAK) if fore else (s <= BREAK):
                rows = [spot_on(s, row, fore) for row in table]
                x, y, _ = rows[0]
                x *= 0.95
                high = main_deck(s) + STEP  # the plates run on past the break
                ribs.append(([(0, y * 0.985, -0.06 - 0.30 * x), (x, y * 0.985, -0.06)] + rows, [1, 0.5] + [1 - (q[2] - 0.07) / (high - 0.07) for q in rows]))
        ends.append([q[-1] for q, _ in ribs])

        def skin(quad, marks, row):
            strip, flat = "side" if row > 1 else "boot", abs(quad[0][1] - quad[1][1]) < 1e-6
            p.face(quad, [uv(strip, -(q[1] + q[0] * flat) * 0.1226, v if row != 1 or v == 0.5 else 0) for q, v in zip(quad, marks)])
        for (a, m), (b, n) in zip(ribs, ribs[1:]):  # b lies nearer the bow
            for i in range(len(a) - 1):
                skin([b[i], a[i], a[i + 1], b[i + 1]], [n[i], m[i], m[i + 1], n[i + 1]], i)
                skin([(-x, y, z) for x, y, z in (a[i], b[i], b[i + 1], a[i + 1])], [m[i], n[i], n[i + 1], m[i + 1]], i)
            (wa, ya, za), (wb, yb, zb) = a[-1], b[-1]
            ia, ib = max(wa - 0.03, 0.004), max(wb - 0.03, 0.004)
            for s in (1, -1):  # waterway
                p.panel([(s * wb, yb, zb), (s * wa, ya, za), (s * ia, ya, za - low), (s * ib, yb, zb - low)][::s], "steel")
            wooden = (ya + yb) / 2 > -5.45
            lane = 0.36 if wooden and level < 2 else 2.4
            for k in range(-3, 4) if lane < 1 else (0,):
                x0, x1 = (k - 0.5) * lane, (k + 0.5) * lane
                ring = clip(clip([(-ib, yb), (ib, yb), (ia, ya), (-ia, ya)], x0, 1), x1, -1)
                if len(ring) > 2:
                    p.face([(x, y, zb - low + (za - zb) * (y - yb) / (ya - yb)) for x, y in ring],
                           [uv("teak", y * 0.065, (x - x0) / lane) if wooden else uv("deck", y * 0.056, 0.5 + x / 1.0) for x, y in ring])
        q, m = ribs[-1 if fore else 0]
        for i in range(1, len(q) - 1):  # stem or stern
            ring, marks = [q[i], (-q[i][0], *q[i][1:]), (-q[i + 1][0], *q[i + 1][1:]), q[i + 1]], [m[i], m[i], m[i + 1], m[i + 1]]
            order = (1, 0, 3, 2) if fore else (0, 1, 2, 3)
            skin([ring[j] for j in order], [marks[j] for j in order], i)
    p.back, p.fore = ends
    x, y, z = p.fore[0]
    foot = p.back[-1][2] - low - 0.005
    ring = [(x, foot), (-x, foot), (-x, z), (0.03 - x, z - low), (x - 0.03, z - low), (x, z)]  # wall at the break
    p.face([(u, y, w) for u, w in ring], [uv("house", 0.06 - u * 0.40, (z - w) / (z - foot)) for u, w in ring])
    if level < 2:
        for s in (-1, 1):  # bulwark that eases the step
            thin(p, [(s * (x - 0.004), y - 0.002, p.back[-1][2] - 0.01), (s * (x - 0.012), y + 0.30, LOW - 0.01), (s * (x - 0.012), y + 0.30, LOW + 0.006), (s * (x - 0.004), y - 0.002, z)], "house_plain")
        belt = [s for s in lines if BREAK <= s <= 0.78]  # bulge along the waterline, tapering out at both ends
        rings = []
        for s in belt:
            out = 0.0 if s in (belt[0], belt[-1]) else 0.045
            x = spot_on(s, FORE[0], True)[0]
            y = STERN - s * (STERN - STEM) + UNDER[1] * max(0, 2 * s - 1)
            rings.append([(x - 0.02, y, -0.05), (x + out - 0.004, y, -0.02), (x + out - 0.002, y, 0.12), (x + out * 0.1 - 0.006, y, 0.20)])
        for a, b in zip(rings, rings[1:]):
            for i, (strip, t0, t1) in enumerate((("boot", 0.6, 0.3), ("boot", 0.3, 0.0), ("side", 0.80, 0.70))):
                for s in (1, -1):
                    quad = [(s * q[0], *q[1:]) for q in (b[i], a[i], a[i + 1], b[i + 1])]
                    marks = [uv(strip, -q[1] * 0.1226, t) for q, t in zip(quad, (t0, t0, t1, t1))]
                    p.face(quad[::s], marks[::s])

    def rise(v):
        edge = p.back if v > p.fore[0][1] else p.fore
        return float(np.interp(-v, [-q[1] for q in edge], [q[2] for q in edge])) - LOW
    p.rise = rise
    return LOW - low


# Pieces

def tower_bridge(p, level, n, l1, l2, lip):
    """Flat-sided block with rows of small windows, wings, an open compass platform and the main director."""
    top = l2 + 0.80
    storey(p, rounded(-2.38, -1.06, 0.74, 0.20, 0, n), l1, l2, lip=lip)
    ring = rounded(-2.14, -1.40, 0.62, 0.09, 0, n, power=0.6)
    if level == 2:
        for a, b, strip in ((0, 0.52, "house_plain"), (0.52, 0.68, "bridge"), (0.68, 0.88, "house_plain")):
            loft(p, [(*q, l2 + a) for q in ring], [(*q, l2 + b) for q in ring], strip)
        slab_top(p, ring, top + 0.08, "dark")
        p.box(-0.56, -1.95, 0.56, -1.40, l2 + 0.30, l2 + 0.46, "house_plain", "dark")
        return big_director(p, level, 0, -1.62, top + 0.06, 0.95)
    for a, b, strip, dense in ((0, 0.20, "house", 1), (0.20, 0.34, "bridge", 1.7), (0.34, 0.54, "house_plain", 1), (0.54, 0.68, "bridge", 1.7), (0.68, 0.80, "house_plain", 1)):
        loft(p, [(*q, l2 + a) for q in ring], [(*q, l2 + b) for q in ring], strip, dense=dense)
    platform = grow(ring, 0.05)
    slab(p, platform, top - 0.022, top, "deck", "steel")
    p.cylinder(0, -1.62, top - 0.005, top + 0.16, 0.17, 0.15, (12, 8)[level], "house_plain", 0.5, cap="deck")
    big_director(p, level, 0, -1.62, top + 0.16, 0.84)
    for s in (-1, 1):  # wings with the anti-aircraft directors
        z = l2 + 0.36
        wing = [(s * 0.29, -2.06), (s * 0.55, -2.01), (s * 0.61, -1.90), (s * 0.61, -1.42), (s * 0.29, -1.40)][::s]
        slab(p, wing, z - 0.022, z, "deck", "steel")
        if level:
            p.box(min(s * 0.30, s * 0.60), -2.0, max(s * 0.30, s * 0.60), -1.44, z, z + 0.07, "house_plain", "dark", open_sides="r" if s < 0 else "l")
        else:
            shield(p, wing, z, 0.085, (4,))
            for y in (-1.96, -1.72):
                p.bar((s * 0.31, y, z - 0.20), (s * 0.55, y, z - 0.02), 0.026, "steel")
            p.cylinder(s * 0.52, -1.92, z, z + 0.075, 0.014, 0.014, 5, "steel", 0.1)
            drum(p, (s * 0.49, -1.92, z + 0.105), (s * 0.56, -1.92, z + 0.105), 0.034, "steel", "lamp")
        p.cylinder(s * 0.46, -1.56, l2 - 0.01 if level == 0 else l1, z - 0.015, 0.060, 0.085, 6, "house_plain", 0.3)
        p.cylinder(s * 0.46, -1.56, z - 0.005, z + 0.06, 0.09, 0.09, (8, 6)[level], "house_plain", 0.3, cap="steel")
        side_director(p, level, s * 0.46, -1.56, z + 0.055, 90 * s)
    if level:
        return p.cylinder(0, -2.25, l2, l2 + 0.13, 0.12, 0.12, 6, "gun", 0.4, cap="steel")
    for z in (l2 + 0.20, l2 + 0.54, l2 + 0.68):  # ledges above and below the window rows
        slab(p, grow(ring, 0.016), z - 0.008, z + 0.008, "steel", "steel")
    shield(p, platform, top, 0.075, [i for i in range(len(platform)) if max(platform[i][1], platform[(i + 1) % len(platform)][1]) > -1.45])
    front = [q for q in platform if q[1] < -1.95]
    for a, b in zip(front, front[1:]):  # wind screen
        thin(p, [(*a, top + 0.072), (*b, top + 0.072), (b[0] * 0.97, b[1] + 0.02, top + 0.125), (a[0] * 0.97, a[1] + 0.02, top + 0.125)], "glass")
    p.cylinder(0, -2.02, top, top + 0.085, 0.022, 0.028, 6, "steel", 0.1, cap="glass")  # compass
    for s in (-1, 1):
        p.box(s * 0.21 - 0.05, -1.93, s * 0.21 + 0.05, -1.83, top - 0.004, top + 0.075, "house_plain", "steel")  # chart tables
        p.bar((s * 0.27, -1.60, top), (s * 0.27, -1.60, top + 0.09), 0.030, "steel")  # lookouts' glasses
        p.bar((s * 0.24, -1.60, top + 0.10), (s * 0.31, -1.60, top + 0.10), 0.026, "dark", caps=True)
        p.box(s * 0.33 - 0.06, -1.36, s * 0.33 + 0.02, -1.24, l2 - 0.005, l2 + 0.08, "net", "raft")  # flag lockers
    p.cylinder(0, -2.25, l2 - 0.005, l2 + 0.13, 0.13, 0.125, 12, "gun", 0.5, cap="steel")  # conning tower
    p.cylinder(0, -2.25, l2 + 0.075, l2 + 0.095, 0.134, 0.134, 12, "dark", 0.2)


def side_director(p, level, x, y, z, turn):
    """Anti-aircraft director: open-topped box with a long range finder, facing local -y."""
    p.at(x, y, z, turn)
    if level:
        p.box(-0.10, -0.09, 0.10, 0.09, 0, 0.13, "house_plain", "steel")
        return p.at()
    ring = [(-0.075, -0.10), (0.075, -0.10), (0.105, -0.05), (0.105, 0.09), (-0.105, 0.09), (-0.105, -0.05)]
    loft(p, [(*q, 0) for q in ring], [(*q, 0.10) for q in ring], "gun")
    slab_top(p, ring, 0.10, "dark")
    p.bar((-0.18, -0.02, 0.125), (0.18, -0.02, 0.125), 0.045, "steel", caps=True)
    p.box(-0.055, 0.0, 0.055, 0.07, 0.095, 0.150, "gun", "steel")
    p.bar((-0.13, -0.075, 0.165), (0.13, -0.075, 0.165), 0.018, "radar", 0.045, caps=True)
    p.bar((0, -0.075, 0.150), (0, 0.02, 0.135), 0.02, "steel")
    p.at()


def upright_funnel(p, level, y, w, long, z0, z1):
    """Straight oval funnel with a black top, a thin rim, steam pipes all round and a cage. Adds one place to p.smoke."""
    p.smoke = getattr(p, "smoke", []) + [(0, y, z1 + 0.03)]
    n = (14, 10, 6)[level]
    turns = [2 * math.pi * (k + 0.5) / n for k in range(n)]

    def ring(t, size, lift=0.0):
        return [(w / 2 * size * math.cos(a), y + long / 2 * size * math.sin(a), z0 + (z1 - z0) * t + lift) for a in turns]
    loft(p, ring(0, 1), ring(0.85, 0.98), "funnel", (1, 0.24))
    if level:
        loft(p, ring(0.85, 0.98), ring(1, 0.98), "dark")
        return slab_top(p, [q[:2] for q in ring(1, 0.98)], z1, "dark")
    loft(p, ring(0.85, 0.98), ring(0.975, 0.98), "funnel", (0.20, 0.03))
    for a, b, strip in (((0.965, 0.98), (1, 1.05), "steel"), ((1, 1.05), (1, 0.93), "steel"), ((1, 0.93), (0.93, 0.92), "dark"),
                        ((0.44, 0.985), (0.44, 1.045, 0.014), "dark"), ((0.44, 1.045, 0.014), (0.44, 0.98, 0.022), "steel")):
        loft(p, ring(*a), ring(*b), strip)
    slab_top(p, [q[:2] for q in ring(0.93, 0.92)], z0 + (z1 - z0) * 0.93, "dark")
    for k in (-1, 0, 1):  # cage
        v, u = y + k * long * 0.24, w * 0.46 * math.sqrt(1 - (k * 0.48) ** 2)
        p.bar((-u, v, z1 - 0.004), (0, v, z1 + 0.035), 0.014, "steel")
        p.bar((0, v, z1 + 0.035), (u, v, z1 - 0.004), 0.014, "steel")
    p.bar((0, y - long * 0.46, z1), (0, y + long * 0.46, z1 + 0.002), 0.014, "steel")
    for a, up, r in ((-105, 0.07, 0.032), (-75, 0.03, 0.032), (75, 0.06, 0.032), (105, 0.02, 0.036)):
        c, s = 0.54 * math.cos(math.radians(a)), 0.54 * math.sin(math.radians(a))
        p.bar((w * c, y + long * s, z0), (w * c, y + long * s, z1 + up), r, "steel", caps=True)
    p.bar((-0.05, y - long * 0.62, z0 + (z1 - z0) * 0.70), (0.05, y - long * 0.62, z0 + (z1 - z0) * 0.70), 0.05, "steel", caps=True)  # siren
    p.bar((0, y - long * 0.48, z0 + (z1 - z0) * 0.68), (0, y - long * 0.64, z0 + (z1 - z0) * 0.68), 0.028, "steel")


def starfish(p, level, n, y, z, w, long):
    """Mast platform carried by brackets that spread like a star."""
    ring = rounded(y - long / 2, y + long / 2, w, long * 0.3, long * 0.3, n)
    slab(p, ring, z, z + 0.02, "deck", "steel")
    if level:
        return
    shield(p, ring, z + 0.02, 0.05)
    for k in range(4):
        c, s = math.cos(math.pi * (k + 0.5) / 2), math.sin(math.pi * (k + 0.5) / 2)
        thin(p, [(0.02 * c, y + 0.02 * s, z - 0.10), (0.46 * w * c, y + 0.46 * long * s, z - 0.012), (0.46 * w * c, y + 0.46 * long * s, z + 0.002), (0.02 * c, y + 0.02 * s, z + 0.002)], "steel")


def masts(p, level, n, l1, l2):
    """Two tripods with starfish platforms, yards and rigging."""
    fore, main = -1.28, 1.24
    if level == 2:
        p.bar((0, fore, l2), (0, fore, 2.94), 0.085, "mast", width_b=0.05)
        return p.bar((0, main, l1), (0, main, 2.62), 0.075, "mast", width_b=0.045)
    for y, foot, back, x, join, head, thick in ((fore, l2, -1.09, 0.24, 2.30, 2.50, 0.070), (main, l1, 1.49, 0.15, 1.92, 2.20, 0.062)):
        p.bar((0, y, foot), (0, y, head), thick, "mast", width_b=thick * 0.75)
        for s in (-1, 1):
            p.bar((s * x, back, foot - 0.005), (0, y, join), 0.042, "steel", width_b=0.032)
    starfish(p, level, n, fore, 2.44, 0.34, 0.30)
    starfish(p, level, n, main, 2.06, 0.32, 0.30)
    p.cylinder(0, main - 0.03, 2.075, 2.20, 0.070, 0.070, (8, 6)[level], "canopy", 0.25)  # radar lantern
    p.cylinder(0, main - 0.03, 2.20, 2.235, 0.080, 0.030, (8, 6)[level], "house_plain", 0.1, cap="steel")
    p.bar((0, fore + 0.09, 2.36), (0, fore + 0.09, 2.90), 0.036, "steel", width_b=0.020)
    p.bar((0, main + 0.09, 1.98), (0, main + 0.09, 2.62), 0.034, "steel", width_b=0.020)
    if level:
        for y, z, half in ((fore, 2.60, 0.30), (main, 2.32, 0.24)):
            p.bar((-half, y + 0.09, z), (half, y + 0.09, z), 0.032, "steel")
        p.box(-0.15, fore + 0.075, 0.15, fore + 0.105, 2.84, 2.95, "lattice")
        return
    for y, z in ((fore, 2.88), (main, 2.60)):  # air search aerials: frames of dipoles
        p.at(0, y + 0.09, z, 25)
        for h in (0, 0.055):
            p.bar((-0.16, 0, h), (0.16, 0, h), 0.014, "steel")
        for u in (-0.155, -0.055, 0.055, 0.155):
            p.bar((u, -0.02, -0.025), (u, -0.02, 0.08), 0.013, "steel", caps=True)
        p.at()
    for y, z, half, back in ((fore + 0.09, 2.62, 0.40, 0.05), (fore + 0.09, 2.74, 0.22, 0.03), (fore, 2.20, 0.46, 0.08), (main + 0.09, 2.36, 0.32, 0.04), (main + 0.09, 2.48, 0.18, 0.02)):
        yard(p, y, z, half, back=back)
    p.cylinder(0, fore - 0.05, 2.45, 2.56, 0.045, 0.040, 6, "house_plain", 0.2, cap="steel")  # lookout's hood
    p.box(-0.12, fore - 0.115, 0.12, fore - 0.085, 2.51, 2.58, "radar", "steel")
    for s in (-1, 1):
        for a, b in (((0.30, fore + 0.125, 2.62), (0.24, main + 0.12, 2.36)), ((0.40, fore + 0.07, 2.20), (0.34, -1.12, l2 + 0.01)), ((0.30, fore + 0.05, 2.20), (0.27, -1.12, l2 + 0.01)),
                     ((0.02, main + 0.09, 2.36), (0.46, 1.98, l1 + 0.01)), ((0.02, fore + 0.09, 2.60), (0.50, -0.55, l1 + 0.01))):
            wire(p, (s * a[0], *a[1:]), (s * b[0], *b[1:]), 0.012, "dark")
        p.bar((s * 0.40, fore + 0.07, 2.20), (s * 0.40, fore + 0.07, 2.28), 0.014, "steel")
    wire(p, (0, fore + 0.09, 2.82), (0, main + 0.09, 2.55), 0.012, "dark")


def aircraft(p, level, f):
    """Catapult across the ship with its scout, and the two cranes that also serve the boats."""
    p.box(-0.74, -0.44, 0.74, 0.37, f - 0.01, f + 0.035, "steel", "deck")
    if level == 2:
        return p.box(-0.72, -0.08, 0.72, 0.04, f + 0.03, f + 0.12, "lattice", "steel")
    p.bar((-0.80, -0.03, f + 0.088), (0.80, -0.03, f + 0.088), 0.12, "lattice", 0.075, caps=True)
    near = level == 0
    if near:
        for x in (-0.45, 0.45):
            p.box(x - 0.02, -0.12, x + 0.02, 0.06, f + 0.03, f + 0.055, "dark")
        for y in (-0.055, -0.005):  # rails
            p.bar((-0.79, y, f + 0.130), (0.79, y, f + 0.130), 0.012, "steel")
        for x, y in ((-0.62, -0.30), (0.62, -0.30)):
            p.box(x - 0.06, y - 0.06, x + 0.06, y + 0.06, f + 0.03, f + 0.10, "house_plain", "steel")
        floatplane(p, 0.04, -0.03, f + 0.130, 90)
        for s in (-1, 1):  # rails from the hangar doors
            for x in (0.35, 0.51):
                p.bar((s * x, 0.10, f + 0.040), (s * x, 0.40, f + 0.040), 0.016, "steel")
    else:
        p.bar((-0.26, -0.03, f + 0.235), (0.26, -0.03, f + 0.235), 0.07, "navy", 0.23, caps=True)
        blade(p, [(0.04, -0.40, f + 0.28), (0.20, -0.40, f + 0.28), (0.20, 0.34, f + 0.28), (0.04, 0.34, f + 0.28)], "navy")
    for s, tip, z in ((1, (0.60, 1.24), f + 0.66), (-1, (-0.40, -0.30), f + 0.98)):
        x, y = s * 0.70, 0.30
        head, heel, end = (x, y, f + 0.84), (x + (tip[0] - x) * 0.05, y + (tip[1] - y) * 0.05, f + 0.24), (*tip, z)
        p.cylinder(x, y, f + 0.03, f + 0.16, 0.075, 0.062, (8, 6)[level], "steel", 0.3, cap="steel")
        p.bar((x, y, f + 0.15), head, 0.075, "steel", width_b=0.045, caps=True)
        p.bar(heel, end, 0.085, "lattice", 0.09, width_b=0.036, caps=True)
        if near:
            mid = np.add(heel, end) / 2
            wire(p, np.subtract(head, (0, 0, 0.02)), np.add(end, (0, 0, 0.012)), 0.016, "dark")
            wire(p, np.subtract(head, (0, 0, 0.02)), mid + (0, 0, 0.03), 0.014, "dark")
            low = 0.12 if s > 0 else 0.30
            p.bar(end, (*tip, z - low), 0.013, "dark")
            p.box(tip[0] - 0.02, tip[1] - 0.02, tip[0] + 0.02, tip[1] + 0.02, z - low - 0.05, z - low, "crane")
            p.box(x - 0.055, y - 0.17, x + 0.055, y - 0.075, f + 0.03, f + 0.14, "house_plain", "steel")  # winch


def side_turret(p, level, x, y, z, turn):
    """Low, rounded twin 4.5-inch turret pointing to local -y."""
    p.at(x, y, z, turn)
    if level == 2:
        p.box(-0.12, -0.13, 0.12, 0.13, 0, 0.18, "house_plain")
        return p.at()
    half = [(0.055, -0.155), (0.105, -0.115), (0.125, -0.03), (0.125, 0.07), (0.075, 0.145)]
    if level:
        half = half[::2]
    ring = [(-u, v) for u, v in half] + half[::-1]
    roof = [(u * 0.84, v * 0.78 + 0.018, 0.185 - 0.020 * (v < -0.1)) for u, v in ring]
    p.cylinder(0, 0, -0.01, 0.03, 0.130, 0.130, (8, 6)[level], "steel", 0.3)
    loft(p, [(*q, 0.025) for q in ring], [(*q, 0.115) for q in ring], "gun", (1, 0.4))
    loft(p, [(*q, 0.115) for q in ring], roof, "gun", (0.4, 0))
    p.face(roof, [p.sheet.uv("steel", v * 0.3, 0.5 + u) for u, v, _ in roof])
    if level:
        p.bar((0, -0.12, 0.10), (0, -0.38, 0.15), 0.06, "steel", 0.022)
        return p.at()
    for u in (-0.036, 0.036):
        p.bar((u, -0.12, 0.103), (u, -0.185, 0.114), 0.042, "dark", 0.046)
        p.bar((u, -0.18, 0.113), (u, -0.385, 0.150), 0.026, "steel", width_b=0.018)
    p.box(0.030, 0.0, 0.075, 0.05, 0.178, 0.205, "steel", "house_plain")
    p.at()


def pom_pom(p, level, x, y, z, foot, turn):
    """Eight-barrelled 2-pounder in a round bandstand whose floor lies at z, on a drum from foot."""
    if level == 2:
        return p.box(x - 0.13, y - 0.13, x + 0.13, y + 0.13, foot, z + 0.10, "house_plain", "dark")
    p.cylinder(x, y, foot - 0.005, z - 0.02, 0.10, 0.12, (8, 6)[level], "house_plain", 0.4)
    tub(p, level, x, y, z, 0.165, 0.04, 0.075)
    p.at(x, y, z + 0.01, turn)
    if level:
        p.bar((0, 0.05, 0.09), (0, -0.20, 0.17), 0.13, "dark", 0.055)
        return p.at()
    p.cylinder(0, 0, 0, 0.045, 0.085, 0.085, 6, "steel", 0.2)
    for s in (-1, 1):  # cheeks with the ammunition trays
        p.box(s * 0.085 - 0.022, -0.045, s * 0.085 + 0.022, 0.07, 0.04, 0.150, "gun", "steel")
    p.box(-0.064, -0.020, 0.064, 0.055, 0.045, 0.145, "dark", "steel")
    for u in (-0.048, -0.016, 0.016, 0.048):
        for h in (0.082, 0.125):
            p.bar((u, -0.015, h), (u, -0.198, h + 0.071), 0.014, "dark", width_b=0.021)  # wider at the flash guard
    p.at()


# Deck gear

def gear(p, deck, f, l1, l2):
    """Cutters, floats, ventilators, stairs, paravanes and light guns along the forecastle deck."""
    for s in (-1, 1):
        davits(p, s * 0.775, 2.42, f, s, 0.50)
        for x, y, z, high in ((0.545, -2.02, f + 0.13, 0.13), (0.545, -1.76, f + 0.13, 0.13), (0.630, 0.62, f + 0.17, 0.15), (0.630, 0.90, f + 0.17, 0.15)):
            float_ring(p, s * x, y, z, s, 0.23, high)
        for x, y, z, high, r, turn in ((0.30, -0.60, l1, 0.13, 0.040, 180), (0.30, 1.22, l1, 0.14, 0.042, 0), (0.70, -2.32, deck(-2.32), 0.10, 0.036, 0)):
            cowl(p, s * x, y, z - 0.004, high, r, turn)
        for a, b in (((0.62, -2.28, f), (0.55, -2.12, l1)), ((0.46, 2.72, f), (0.40, 2.50, l1)), ((0.42, -0.98, l1), (0.34, -1.10, l2)), ((0.30, -1.20, l2), (0.30, -1.38, l2 + 0.36)), ((0.24, 2.14, l1), (0.17, 2.00, l2 + 0.06))):
            ladder(p, (s * a[0], *a[1:]), (s * b[0], *b[1:]), 0.065)
        # Paravanes in their chocks
        x, h = s * 0.70, f + 0.055
        p.bar((x, -2.02, h), (x, -1.72, h), 0.065, "antifoul", width_b=0.032, caps=True)
        thin(p, [(x - 0.075, -1.96, h + 0.01), (x + 0.075, -1.96, h + 0.01), (x + 0.075, -1.89, h + 0.01), (x - 0.075, -1.89, h + 0.01)], "steel")
        thin(p, [(x, -1.78, h - 0.045), (x, -1.70, h - 0.045), (x, -1.70, h + 0.065), (x, -1.75, h + 0.065)], "steel")
        for y in (-1.98, -1.80):
            p.box(x - 0.035, y - 0.012, x + 0.035, y + 0.012, f - 0.005, f + 0.035, "dark")
        for x, y, turn in ((0.76, -1.54, 80), (0.77, 1.12, 90), (0.72, -2.62, 60), (0.72, 2.92, 110)):
            light_gun(p, s * x, y, deck(y) - 0.002, turn * s)
        for x, y, w, l, high in ((0.45, -1.045, 0.045, 0.07, 0.10), (0.45, 1.595, 0.045, 0.07, 0.10), (0.55, 2.20, 0.05, 0.10, 0.10)):  # ready-use lockers
            p.box(s * x - w, y - l, s * x + w, y + l, f - 0.005, f + high, "house_plain", "steel")
        rail = [(s * max(x - 0.012, 0), y, z - 0.004) for x, y, z in p.fore]
        railing(p, rail, 0.085, 0.68)
        # Degaussing cable, halfway up the strake below the deck edge
        cable = [np.add(spot_on(v, FORE[2], True), spot_on(v, FORE[3], True)) / 2 + (0.005, 0, 0) for v, *_ in FINE if v >= BREAK][:-2]
        for a, b in zip(cable, cable[1:]):
            q, r = a * (s, 1, 1), b * (s, 1, 1)
            p.panel([r - (0, 0, 0.012), q - (0, 0, 0.012), q + (0, 0, 0.012), r + (0, 0, 0.012)][::s], "steel")


def forecastle(p, deck):
    """Ground tackle, breakwater, hatches and mooring gear forward."""
    y = -5.88
    for s in (-1, 1):
        flip, low = np.array((s, 1, 1)), deck(y)
        p.cylinder(s * 0.13, y, low - 0.01, low + 0.028, 0.072, 0.072, 8, "steel", 0.2, cap="steel")  # capstans
        p.cylinder(s * 0.13, y, low + 0.028, low + 0.10, 0.036, 0.052, 8, "dark", 0.2, cap="steel")
        points = [(s * x, v, deck(v) + 0.012) for x, v in ((0.12, -5.62), (0.072, -5.90), (0.095, -6.24))]
        for a, b in zip(points, points[1:]):
            p.bar(a, b, 0.038, "mast", 0.022)
        for x, v, h in (points[0], points[-1]):  # chain pipe and hawse
            p.cylinder(x, v, h - 0.02, h + 0.016, 0.042, 0.034, 8, "dark", 0.1, cap="dark")
        for at in (0.925, 0.890) if s < 0 else (0.925,):  # anchors, the spare one to starboard
            a, b = on_side(at, 1.02) + (0.014, 0, 0), on_side(at, 0.76) + (0.018, 0, 0)
            p.bar(a * flip, b * flip, 0.032, "dark", caps=True)
            for w in (-1, 1):
                p.bar(b * flip, (on_side(at + w * 0.0072, 0.88) + (0.022, 0, 0)) * flip, 0.038, "dark", width_b=0.016, caps=True)
        y1, y2 = -5.42, -5.18  # breakwater
        wall = [(0, y1, deck(y1) - 0.01), (s * 0.40, y2, deck(y2) - 0.01), (s * 0.40, y2 - 0.025, deck(y2) + 0.09), (0, y1 - 0.035, deck(y1) + 0.115)]
        for off, strip in ((0, "house_plain"), (0.014, "steel")):
            q = [(x, v + off, h) for x, v, h in wall]
            p.panel(q if (s > 0) == (off == 0) else [q[1], q[0], q[3], q[2]], strip)
        p.panel([(x, v + o, h) for (x, v, h), o in ((wall[3], 0), (wall[2], 0), (wall[2], 0.014), (wall[3], 0.014))][::s], "steel")
        for x in (0.12, 0.29):
            v = y1 + (y2 - y1) * x / 0.40
            p.bar((s * x, v + 0.12, deck(v) - 0.01), (s * x, v, deck(v) + 0.085), 0.017, "steel")
        for x, v in ((0.225, -5.92), (0.66, -3.62)):
            bollards(p, s * x, v, deck(v))
        for x, v in ((0.44, -2.74),):
            ventilator(p, s * x, v, deck(v))
        for x, v, w, l in ((0.17, -4.98, 0.07, 0.09), (0.50, -3.72, 0.07, 0.10)):
            p.box(s * x - w, v - l, s * x + w, v + l, deck(v) - 0.015, deck(v) + 0.035, "steel", "house_plain")
        v, h = -4.86, deck(-4.86)  # hawser reels
        p.bar((s * 0.40 - 0.06, v, h + 0.055), (s * 0.40 + 0.06, v, h + 0.055), 0.07, "raft")
        for u in (-0.066, 0.066):
            p.box(s * 0.40 + u - 0.007, v - 0.048, s * 0.40 + u + 0.007, v + 0.048, h - 0.01, h + 0.10, "steel")
    h = deck(-6.78)
    p.bar((0, -6.78, h - 0.01), (0, -6.82, h + 0.30), 0.020, "steel", width_b=0.013)  # jackstaff


def quarterdeck(p, deck, f):
    """The low deck aft: stairs down, hatches, skylights, capstan, light guns behind a shield."""
    for s in (-1, 1):
        ladder(p, (s * 0.58, 3.74, deck(3.74)), (s * 0.58, 3.53, f), 0.08)
        fence = [(s * 0.64, 4.92), (s * 0.60, 5.30), (s * 0.34, 5.30), (s * 0.34, 4.92)][::s]
        shield(p, fence, deck(5.1) - 0.006, 0.075, (2,) if s > 0 else (0,))
        for x, y in ((0.50, 5.02), (0.48, 5.20)):
            light_gun(p, s * x, y, deck(y) - 0.002, 100 * s)
        for x, y in ((0.62, 4.50), (0.36, 6.18)):
            bollards(p, s * x, y, deck(y))
        for x, y in ((0.27, 5.72),):
            ventilator(p, s * x, y, deck(y))
        p.box(s * 0.33 - 0.06, 5.86, s * 0.33 + 0.06, 6.02, deck(5.9) - 0.01, deck(5.9) + 0.035, "steel", "house_plain")
        p.box(s * 0.44 - 0.075, 5.60, s * 0.44 + 0.055, 5.80, deck(5.7) - 0.01, deck(5.7) + 0.08, "raft")  # stacked floats
        rail = [(s * (x - 0.012), y, z - 0.004) for x, y, z in p.back]
        railing(p, rail[:-1] + [(s * 0.814, 3.62, LOW - 0.004)], 0.085, 0.52)
    x, y, z = p.back[0]
    railing(p, [(0.012 - x, y - 0.012, z - 0.004), (x - 0.012, y - 0.012, z - 0.004)], 0.085)
    h = deck(5.05)
    p.gable(-0.12, 4.92, 0.12, 5.20, h - 0.01, h + 0.045, h + 0.09, "house_plain", "canopy")  # skylight
    p.box(-0.08, 5.52, 0.08, 5.76, deck(5.6) - 0.01, deck(5.6) + 0.085, "house_plain", "steel")  # companion hatch
    h = deck(6.10)
    p.cylinder(0, 6.10, h - 0.01, h + 0.028, 0.080, 0.080, 8, "steel", 0.2, cap="steel")  # after capstan
    p.cylinder(0, 6.10, h + 0.028, h + 0.10, 0.038, 0.054, 8, "dark", 0.2, cap="steel")
