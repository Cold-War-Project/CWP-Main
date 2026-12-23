"""The model frigate_gun, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *

STERN, STEM, WIDE, BREAK, LOW, STEP = 4.20, -4.42, 0.94, 0.354, 0.36, 0.17
UNDER = (0.12, 0.46)
# Half breadth: 0 stern to 1 bow, share of the full breadth on deck and on the water. The forecastle starts at BREAK
FULL = ((0, 0.50, 0.30), (0.012, 0.60, 0.40), (0.045, 0.72, 0.55), (0.10, 0.84, 0.74), (0.18, 0.94, 0.90), (0.27, 0.99, 0.985), (BREAK, 1, 1),
        (0.56, 1, 0.98), (0.64, 0.97, 0.89), (0.71, 0.925, 0.75), (0.77, 0.855, 0.59), (0.82, 0.77, 0.44), (0.865, 0.66, 0.31), (0.905, 0.53, 0.20),
        (0.94, 0.385, 0.12), (0.97, 0.22, 0.055), (0.99, 0.09, 0.022), (1, 0.02, 0.012))
HULLS = (FULL, tuple(FULL[i] for i in (0, 2, 3, 5, 6, 7, 9, 11, 13, 14, 15, 17)), tuple(FULL[i] for i in (0, 3, 6, 7, 9, 12, 14, 17)))
# Rows of plating: share of the height up to the main deck, of the overhang at stern and stem, of the flare
AFT = ((0, 0, 0, 0), (0.40, 0.55, 0, 0.25), (0.75, 0.90, 0, 0.60), (1, 1, 1, 1))
FORE = ((0, 0, 0, 0), (0.36, 0, 0.17, 0.09), (0.72, 0, 0.40, 0.28), (1, 0, 0.64, 0.54))


def build(sheet, level):
    """Wartime escort, about 1945: raised forecastle, square open bridge, lattice mast, one funnel, anti-submarine gear aft."""
    p = docks.Part(sheet)
    near = level == 0
    d = stepped_hull(p, level)
    f = d + STEP
    l1, l2, l3 = f + 0.19, f + 0.37, f + 0.53
    lip = 0.03 if level < 2 else 0

    def on_deck(y):
        return d + p.rise(y)

    # Deckhouses and bridge
    storey(p, chamfer(-1.72, 1.02, 0.56, 0.08), f, l1, lip=lip * 0.8)
    storey(p, chamfer(-1.60, -0.78, 0.49, 0.05), l1, l2, lip=lip)
    storey(p, chamfer(-1.54, -1.04, 0.43, 0.05), l2, l3 - 0.02 * (level < 2), "bridge", 0, dense=1.2)
    if level < 2:
        half = [(0.20, -1.62), (0.26, -1.56), (0.26, -1.36), (0.44, -1.34), (0.44, -1.13), (0.26, -1.13), (0.26, -0.98)]
        top = half + [(-x, y) for x, y in half[::-1]]
        slab(p, top, l3 - 0.022, l3, "deck", "steel")
        shield(p, top, l3, 0.095, (6,) if near else ())
    else:
        p.box(-0.42, -1.34, 0.42, -1.13, l3, l3 + 0.08, "house_plain", "dark")
        p.box(-0.25, -1.60, 0.25, -0.98, l3 - 0.01, l3 + 0.09, "house_plain", "dark")

    mast(p, level, -0.50, l1, l2)
    stack(p, level, 0.20, 0.27, 0.33, l1 - 0.01, 1.19, 0.0)

    # Platforms of the main guns
    for y, r, high in ((-2.55, 0.19, 0.036), (1.95, 0.21, 0.066)):
        p.cylinder(0, y, on_deck(y) - 0.02, on_deck(y) + high, r, r, (14, 8, 6)[level], "house_plain", 0.6, cap="deck")

    # Light guns
    for s in (-1, 1):
        for y, z, turn in ((-0.94, l2, 35), (0.68, l1, 120)):
            if level < 2:
                tub(p, level, s * 0.35, y, z + 0.004, 0.115, 0.14, 0.075)
            else:
                p.box(s * 0.35 - 0.11, y - 0.11, s * 0.35 + 0.11, y + 0.11, z - 0.04, z + 0.08, "house_plain", "dark")
            if near:
                light_gun(p, s * 0.35, y, z + 0.012, turn * s)
                p.bar((s * 0.235, y, z - 0.13), (s * 0.33, y, z - 0.10), 0.030, "steel")
    if level < 2:
        tub(p, level, 0, 0.855, l1 + 0.045, 0.155, 0, 0.075)
        p.cylinder(0, 0.855, l1 - 0.005, l1 + 0.045, 0.145, 0.155, (8, 6)[level], "house_plain", 0.3)
        pair_gun(p, level, 0, 0.855, l1 + 0.055, 180)
    else:
        p.box(-0.13, 0.73, 0.13, 0.98, l1, l1 + 0.12, "house_plain", "dark")

    for s in (-1, 1):
        # Boats and life rafts
        if near:
            davits(p, s * 0.345, 0.18, f, s, 0.50, 0.29)
        else:
            launch(p, s * 0.40, 0.18, f + 0.08, 0.50, 0.12)
        for y in (-0.28, -0.52, 0.95) if level < 2 else ():
            sloping_raft(p, level, s * 0.375, y, f, s)
    submarine_gear(p, level, on_deck, f)
    if near:
        bridge_gear(p, l1, l2, l3)
        deck_gear(p, on_deck, d, f, l1, l2)
    elif level == 1:
        h = on_deck(-3.30)
        block(p, -3.36, -3.26, 0.46, h - 0.03, h + 0.07, side="house_plain", top="steel")
        for x, y, z, w, l, high in ((0, -3.56, on_deck(-3.56), 0.13, 0.05, 0.08), (0, 2.70, on_deck(2.70), 0.16, 0.06, 0.11), (0, -1.485, l3, 0.075, 0.065, 0.125), (0, -1.11, l3, 0.11, 0.035, 0.13),
                                    (0, 0.51, l1, 0.08, 0.07, 0.06), (-0.36, 1.98, d, 0.035, 0.20, 0.07), (0.36, 1.98, d, 0.035, 0.20, 0.07), (0, 3.10, on_deck(3.10), 0.11, 0.12, 0.06)):
            p.box(x - w, y - l, x + w, y + l, z - 0.02, z + high, "house_plain", "steel")
        for s in (-1, 1):
            for y in (-0.02, 0.41):
                cowl(p, s * 0.205, y, l1, 0.14, 0.044)
            for y, z, turn in ((-0.94, l2, 35), (0.68, l1, 120)):
                p.at(s * 0.35, y, z, turn * s)
                p.bar((0, 0.05, 0.08), (0, -0.13, 0.14), 0.035, "dark", 0.02)
            p.at()
    return p, {"gun_fore": (0, -2.55, d + 0.04), "gun_aft": (0, 1.95, d + 0.07, 180)}


# Hull

def main_deck(s):
    """Height of the main deck's edge; the forecastle lies STEP above it."""
    return LOW + 0.05 * max(0, 1 - s / 0.2) ** 1.5 + 0.24 * max(0, (s - 0.56) / 0.44) ** 1.6


def spot_on(s, row, fore):
    """Point of the port side at station s on a row (share of height, stern overhang, stem overhang, flare)."""
    k, back, front, flare = row
    top, water = (np.interp(s, [q[0] for q in FULL], [q[i] for q in FULL]) for i in (1, 2))
    y = STERN - s * (STERN - STEM) - UNDER[0] * (1 - back) * max(0, 1 - s / 0.3) * (not fore) + UNDER[1] * (1 - front) * max(0, 2 * s - 1)
    return (WIDE / 2 * (water + (top - water) * flare), y, 0.07 + (main_deck(s) + STEP * (k > 1) - 0.07) * min(k, 1))


def on_side(y, share):
    """Point on the port bow at y; share of the height up to the main deck."""
    row = [share] + [float(np.interp(share, [r[0] for r in FORE], [r[i] for r in FORE])) for i in (1, 2, 3)]
    cut = UNDER[1] * (1 - row[2])
    return spot_on((STERN - y - cut) / (STERN - STEM - 2 * cut), row, True)


def stepped_hull(p, level):
    """Hull with a raised forecastle. Sets p.rise, p.back and p.fore (points of the two deck edges); returns the low deck's height."""
    uv, low, long = p.sheet.uv, 0.035, STERN - STEM
    lines = [s for s, *_ in HULLS[level]]
    ends = []
    for fore in (False, True):
        table = (FORE + ((2, 0, 1, 1),) if fore else AFT) if level < 2 else ((FORE[0], FORE[3], (2, 0, 1, 1)) if fore else (AFT[0], AFT[3]))
        ribs = []
        for s in lines:
            if (s >= BREAK) if fore else (s <= BREAK):
                rows = [spot_on(s, row, fore) for row in table]
                x, y, _ = rows[0]
                x *= 0.95
                high = main_deck(s) + STEP if fore else 0.07 + (main_deck(s) - 0.07) / 0.60  # plates run on past the break, portholes end there
                ribs.append(([(0, y * 0.985, -0.06 - 0.33 * x / 0.45), (x, y * 0.985, -0.06)] + rows, [1, 0.5] + [1 - (q[2] - 0.07) / (high - 0.07) for q in rows]))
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
                rim = [(s * wb, yb, zb), (s * wa, ya, za), (s * ia, ya, za - low), (s * ib, yb, zb - low)]
                p.panel(rim[::s], "steel")
            p.face([(-ib, yb, zb - low), (ib, yb, zb - low), (ia, ya, za - low), (-ia, ya, za - low)],
                   [uv("deck", y * 0.056, 0.5 + x / 0.98) for x, y in ((-ib, yb), (ib, yb), (ia, ya), (-ia, ya))])
        q, m = ribs[-1 if fore else 0]
        for i in range(1, len(q) - 1):  # stem or stern
            ring, marks = [q[i], (-q[i][0], *q[i][1:]), (-q[i + 1][0], *q[i + 1][1:]), q[i + 1]], [m[i], m[i], m[i + 1], m[i + 1]]
            order = (1, 0, 3, 2) if fore else (0, 1, 2, 3)
            skin([ring[j] for j in order], [marks[j] for j in order], i)
    p.back, p.fore = ends
    x, y, z = p.fore[0]
    foot = p.back[-1][2] - low - 0.005
    ring = [(x, foot), (-x, foot), (-x, z), (0.03 - x, z - low), (x - 0.03, z - low), (x, z)]  # wall at the break
    p.face([(u, y, w) for u, w in ring], [uv("house", 0.06 - u * 0.34, (z - w) / (z - foot)) for u, w in ring])
    if level < 2:
        for s in (-1, 1):
            thin(p, [(s * (x - 0.003), y - 0.002, p.back[-1][2] - 0.01), (s * (x - 0.003), y + 0.24, LOW - 0.01), (s * (x - 0.003), y + 0.24, LOW + 0.006), (s * (x - 0.003), y - 0.002, z)], "house_plain")

    def rise(v):
        edge = p.back if v > y else p.fore
        return float(np.interp(-v, [-q[1] for q in edge], [q[2] for q in edge])) - LOW
    p.rise = rise
    return LOW - low


# Pieces

def chamfer(y0, y1, w, c):
    """Outline of a square house with the front corners cut off."""
    w /= 2
    return [(-w, y0 + c), (c - w, y0), (w - c, y0), (w, y0 + c), (w, y1), (-w, y1)]


def mast(p, level, y, z, flags):
    """Lattice mast with the radar lantern, yards and a direction finder on the topmast."""
    head, foot, tip = 1.40, 0.125, 0.052
    if level:
        p.bar((0, y, z), (0, y, head), foot * 1.7, "lattice", width_b=tip * 1.9)
    else:
        def corner(k, t):
            r = foot + (tip - foot) * t
            return np.array((r * (1, 1, -1, -1)[k % 4], y + r * (-1, 1, 1, -1)[k % 4], z + (head - z) * t))
        for k in range(4):
            p.bar(corner(k, 0), corner(k, 1), 0.024, "steel", width_b=0.018)
            stops = (0, 0.24, 0.45, 0.63, 0.79, 0.92)
            for i, (a, b) in enumerate(zip(stops, stops[1:])):
                wire(p, corner(k + i % 2, a), corner(k + 1 - i % 2, b), 0.014)
                thin(p, [corner(k, b) - (0, 0, 0.007), corner(k + 1, b) - (0, 0, 0.007), corner(k + 1, b) + (0, 0, 0.007), corner(k, b) + (0, 0, 0.007)], "steel")
        p.bar((0, y, z), (0, y, head), 0.022, "mast")  # cable trunk
    n = (8, 6, 4)[level]
    p.box(-0.10, y - 0.09, 0.10, y + 0.12, head - 0.004, head + 0.012, "steel", "steel")
    p.cylinder(0, y - 0.01, head + 0.01, head + 0.13, 0.066, 0.066, n, "canopy", n / 32)
    p.cylinder(0, y - 0.01, head + 0.13, head + 0.165, 0.076, 0.030, n, "house_plain", 0.1, cap="steel")
    p.bar((0, y + 0.10, head - 0.10 * (level == 0)), (0, y + 0.10, 1.784 - 0.08 * (level == 0)), 0.032, "steel", width_b=0.020)
    if level:
        for z, half in ((1.24, 0.30), (1.35, 0.18)) if level == 1 else ():
            p.bar((-half, y - 0.06, z), (half, y - 0.06, z), 0.032, "steel")
        return
    p.panel([(-0.10, y + 0.12, head - 0.004), (0.10, y + 0.12, head - 0.004), (0.10, y - 0.09, head - 0.004), (-0.10, y - 0.09, head - 0.004)], "dark")
    for a in range(4):  # cage of the direction finder
        c, s = 0.045 * math.cos(math.pi * (a / 2 + 0.25)), 0.045 * math.sin(math.pi * (a / 2 + 0.25))
        p.bar((c, y + 0.10 + s, 1.700), (c, y + 0.10 + s, 1.784), 0.013, "steel")
        for h in (1.712, 1.775):
            wire(p, (0, y + 0.10, h), (c, y + 0.10 + s, h), 0.013)
    yard(p, y - 0.075, 1.24, 0.32, back=0.03)
    yard(p, y - 0.060, 1.35, 0.19, back=0.02)
    yard(p, y + 0.10, 1.63, 0.12)
    p.bar((0, 0.62, z), (0, 0.62, 1.16), 0.030, "steel", width_b=0.018)  # aerial post behind the funnel
    yard(p, 0.62, 1.12, 0.12)
    for s in (-1, 1):
        wire(p, (s * 0.10, y + 0.10, 1.63), (s * 0.10, 0.62, 1.12), 0.012, "dark")
        wire(p, (s * 0.29, y - 0.050, 1.24), (s * 0.20, -0.80, flags + 0.05), 0.012, "dark")
        wire(p, (s * 0.20, y - 0.055, 1.24), (s * 0.13, -0.80, flags + 0.05), 0.012, "dark")
        p.bar((s * 0.17, y - 0.045, 1.35), (s * 0.17, y - 0.045, 1.46), 0.013, "steel")
    wire(p, (0, y + 0.10, 1.69), (0, -1.02, 1.05), 0.012, "dark")


def cowl(p, x, y, z, high, r, turn=0):
    """Ventilator with a bell mouth towards local -y."""
    p.at(x, y, z, turn)
    turns = [math.pi * 0.4 * k for k in range(5)]
    rings = []
    for size, back, up, lean in ((0.62, 0, -0.01 / r, 0), (0.62, 0, high / r, 0), (0.80, 0.10, high / r + 0.75, 50), (1.12, -0.85, high / r + 0.95, 80)):
        c, s = math.cos(math.radians(lean)), math.sin(math.radians(lean))
        rings.append([(r * size * math.cos(t), r * (back + size * math.sin(t) * c), r * (up + size * math.sin(t) * s)) for t in turns])
    for a, b in zip(rings, rings[1:]):
        loft(p, a, b, "house_plain", (0.8, 0.3))
    p.face(rings[3], [p.sheet.uv("dark", 0.01 * k, 0.5) for k in range(5)])
    p.at()


def sloping_raft(p, level, x, y, z, side):
    """Life float on a rack that lets it slide over the side."""
    c, s = 0.77, 0.64
    long, wide = 0.21, 0.135
    slope, up, mid = np.array((side * c, 0, -s)), np.array((side * s, 0, c)), np.array((x, y, z + 0.085))
    turns = [math.pi * (k + 0.5) / (4 - level) * side for k in range(8 - 2 * level)]
    rings = [[tuple(mid + slope * wide / 2 * size * math.cos(t) + np.array((0, long / 2 * size * math.sin(t), 0)) + up * out) for t in turns]
             for out, size in ((0, 1.0), (0.030, 0.92), (0.020, 0.52))]
    loft(p, rings[0], rings[1], "raft", (0.7, 0.3))
    if level == 0:
        loft(p, rings[1], rings[2], "raft", (0.7, 0.3))
    p.face(rings[2 - level], [p.sheet.uv("net" if level == 0 else "raft", q[1] * 0.5, 0.5 + 3 * (q[0] - x)) for q in rings[2 - level]])
    for v in (-0.06, 0.06) if level == 0 else ():
        a, b = (mid + slope * k + (0, v, 0) for k in (-0.058, 0.070))
        thin(p, [(a[0], a[1], z - 0.005), (b[0] - side * 0.02, b[1], z - 0.005), b, a], "steel")


def submarine_gear(p, level, on_deck, f):
    """Hedgehog, depth charge racks, throwers and spare charges."""
    h = on_deck(-2.05)
    if level == 0:
        p.box(-0.15, -2.16, 0.15, -1.93, h - 0.02, h + 0.022, "dark", "steel")
        for i in range(4):
            v = -2.125 + 0.054 * i
            p.bar((-0.135, v, h + 0.032), (0.135, v, h + 0.032), 0.020, "dark", 0.028)
            for k in range(6):
                u = -0.115 + 0.046 * k
                p.bar((u, v, h + 0.04), (u * 1.05, v - 0.030, h + 0.150), 0.017, "steel", width_b=0.031)
                p.panel([(u * 1.05 + a * 0.0155, v - 0.030 + b * 0.015, h + 0.150 + b * 0.004) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "raft")
        for s in (-1, 1):
            thin(p, [(s * 0.175, -2.18, h - 0.01), (s * 0.175, -1.92, h - 0.01), (s * 0.175, -1.92, h + 0.13), (s * 0.175, -2.13, h + 0.13)], "gun")
            p.bar((s * 0.17, -1.99, h + 0.03), (s * 0.14, -1.99, h + 0.03), 0.02, "steel")
    else:
        p.box(-0.15, -2.16, 0.15, -1.92, h - 0.02, h + 0.12, "steel", "dark")
    for s in (-1, 1):
        a, b = on_deck(3.50), on_deck(4.10)
        if level:
            p.box(s * 0.165 - 0.06, 3.50, s * 0.165 + 0.06, 4.10, a - 0.02, b + 0.09, "dark", "steel")
            for y in (2.62, 2.92, 3.22) if level == 1 else ():
                p.box(s * 0.31 - 0.05, y - 0.05, s * 0.31 + 0.05, y + 0.05, on_deck(y) - 0.01, on_deck(y) + 0.10, "dark", "steel")
            continue
        for k in range(6):
            y = 3.555 + 0.095 * k
            drum(p, (s * 0.118, y, on_deck(y) + 0.064), (s * 0.212, y, on_deck(y) + 0.064), 0.041, "steel")
        for x in (0.103, 0.227):
            for up in (0.022, 0.118):
                p.bar((s * x, 3.50, a + up), (s * x, 4.12, b + up - 0.012), 0.016, "steel")
            for y in (3.51, 3.80, 4.09):
                h = on_deck(y)
                thin(p, [(s * x, y - 0.009, h - 0.01), (s * x, y + 0.009, h - 0.01), (s * x, y + 0.009, h + 0.118), (s * x, y - 0.009, h + 0.118)], "steel")
        for y in (2.58, 2.84, 3.10, 3.36):  # throwers, each with charges ready to load
            x, h = s * (0.365 - 0.05 * (y > 3.3)), on_deck(y)
            p.box(x - 0.026, y - 0.026, x + 0.026, y + 0.026, h - 0.01, h + 0.03, "dark")
            p.bar((x, y, h + 0.02), (x + s * 0.022, y, h + 0.078), 0.028, "steel")
            drum(p, (x + s * 0.026, y - 0.044, h + 0.102), (x + s * 0.026, y + 0.044, h + 0.102), 0.034, "steel")
        for y in (2.62, 2.725, 2.83, 2.935, 3.04):
            h = on_deck(y)
            p.cylinder(s * 0.255, y, h + 0.008, h + 0.092, 0.036, 0.036, 6, "steel", 0.2, cap="dark")
        p.box(s * 0.255 - 0.045, 2.57, s * 0.255 + 0.045, 3.12, on_deck(2.8) - 0.01, on_deck(2.8) + 0.012, "steel")
        p.bar((s * 0.212, 2.57, on_deck(2.8) + 0.055), (s * 0.212, 3.12, on_deck(2.8) + 0.055), 0.014, "steel")


def bridge_gear(p, l1, l2, l3):
    """What stands on the open bridge and the signal deck behind it."""
    for a, b in (((-0.20, -1.62), (0.20, -1.62)), ((0.20, -1.62), (0.26, -1.56)), ((-0.26, -1.56), (-0.20, -1.62))):  # wind screen
        thin(p, [(*a, l3 + 0.09), (*b, l3 + 0.09), (b[0] * 0.97, b[1] + 0.015, l3 + 0.135), (a[0] * 0.97, a[1] + 0.015, l3 + 0.135)], "glass")
    p.box(-0.075, -1.555, 0.075, -1.42, l3, l3 + 0.125, "house_plain", "steel")  # sonar hut
    p.bar((0, -1.48, l3 + 0.12), (0, -1.48, l3 + 0.165), 0.018, "steel")
    turns = [math.pi * k / 4 for k in range(9)]
    for t, u in zip(turns, turns[1:]):  # loop of the direction finder
        thin(p, [(r * math.cos(v), -1.48, l3 + 0.215 + r * math.sin(v)) for r, v in ((0.040, t), (0.056, t), (0.056, u), (0.040, u))], "white")
    p.cylinder(0, -1.32, l3, l3 + 0.075, 0.020, 0.026, 6, "steel", 0.1, cap="glass")  # compass
    p.cylinder(0, -1.11, l3, l3 + 0.075, 0.045, 0.038, 8, "house_plain", 0.2, cap="steel")  # range finder
    p.box(-0.045, -1.15, 0.045, -1.07, l3 + 0.075, l3 + 0.135, "gun", "steel")
    p.bar((-0.12, -1.115, l3 + 0.112), (0.12, -1.115, l3 + 0.112), 0.032, "steel", caps=True)
    p.box(-0.21, -1.545, -0.12, -1.47, l3, l3 + 0.07, "house_plain", "steel")  # chart table
    for s in (-1, 1):
        p.cylinder(s * 0.375, -1.235, l3, l3 + 0.075, 0.015, 0.015, 5, "steel", 0.1)  # signal projector
        drum(p, (s * 0.375, -1.205, l3 + 0.105), (s * 0.375, -1.275, l3 + 0.105), 0.036, "steel", "lamp", 7)
        for y in (-1.31, -1.16):
            p.bar((s * 0.24, y, l2 + 0.01), (s * 0.41, y, l3 - 0.02), 0.022, "steel")
        p.box(s * 0.165 - 0.05, -0.87, s * 0.165 + 0.05, -0.80, l2 - 0.005, l2 + 0.075, "net", "raft")  # flag lockers
        p.bar((s * 0.14, -0.86, l2), (s * 0.14, -1.00, l3), 0.055, "mast", 0.014)
        p.bar((s * 0.19, -0.62, l1), (s * 0.19, -0.77, l2), 0.055, "mast", 0.014)
        railing(p, [(s * 0.235, -0.825, l2), (s * 0.235, -0.755, l2), (s * 0.235 - s * 0.09, -0.755, l2)], 0.075, 0.12)


def deck_gear(p, on_deck, d, f, l1, l2):
    for s in (-1, 1):
        flip = np.array((s, 1, 1))
        # Anchor, chain, windlass, breakwater
        a, b = np.array(on_side(-3.86, 0.96)) + (0.020, 0, 0), np.array(on_side(-3.86, 0.70)) + (0.022, 0, 0)
        p.bar(a * flip, b * flip, 0.028, "dark", caps=True)
        for w in (-1, 1):
            tip = np.array(on_side(-3.86 + w * 0.075, 0.84)) + (0.022, 0, 0)
            p.bar(b * flip, tip * flip, 0.032, "dark", width_b=0.014, caps=True)
        points = [(s * x, y, on_deck(y) + 0.008) for x, y in ((0.075, -3.56), (0.045, -3.70), (0.06, -3.98))]
        for a, b in zip(points, points[1:]):
            p.bar(a, b, 0.028, "mast", 0.016)
        a, b = on_deck(-3.36) - 0.01, on_deck(-3.18) - 0.01
        thin(p, [(0, -3.36, a), (s * 0.27, -3.18, b), (s * 0.27, -3.205, b + 0.09), (0, -3.395, a + 0.10)], "house_plain")
        for x, y in ((0.08, -3.307), (0.21, -3.22)):
            p.bar((s * x, y + 0.09, on_deck(y + 0.09) - 0.005), (s * x, y - 0.012, on_deck(y) + 0.07), 0.014, "steel")
        h = on_deck(-3.56)
        drum(p, (s * 0.045, -3.56, h + 0.045), (s * 0.115, -3.56, h + 0.045), 0.040, "dark", n=8)
        drum(p, (s * 0.115, -3.56, h + 0.045), (s * 0.160, -3.56, h + 0.045), 0.024, "steel", n=6)
        # Bollards, ventilators, lockers, hatches
        for x, y in ((0.118, -3.70), (0.40, 1.37)):
            bollards(p, s * x, y, on_deck(y))
        for x, y, z, high, r, turn in ((0.205, -0.02, l1, 0.15, 0.044, 0), (0.205, 0.41, l1, 0.13, 0.044, 0), (0.09, 0.47, l1, 0.17, 0.040, 180), (0.24, -2.93, on_deck(-2.93), 0.055, 0.034, 0)):
            cowl(p, s * x, y, z, high, r, turn)
        for x, y, r in ((0.13, -3.05, 0.034), (0.10, 2.48, 0.034)):
            ventilator(p, s * x, y, on_deck(y), 0.05, r)
        for x, y, w, l, high in ((0.30, -2.33, 0.035, 0.07, 0.07), (0.33, -1.60, 0.03, 0.08, 0.08), (0.36, 1.86, 0.035, 0.08, 0.07), (0.36, 2.10, 0.035, 0.08, 0.07)):
            h = on_deck(y)
            p.box(s * x - w, y - l, s * x + w, y + l, h - 0.012, h + high, "house_plain", "steel")
        # Paravanes on their chocks
        h = on_deck(3.10)
        p.bar((s * 0.085, 2.96, h + 0.045), (s * 0.085, 3.22, h + 0.045), 0.052, "antifoul", width_b=0.026, caps=True)
        thin(p, [(s * 0.030, 3.01, h + 0.052), (s * 0.030, 3.07, h + 0.052), (s * 0.150, 3.07, h + 0.052), (s * 0.150, 3.01, h + 0.052)], "steel")
        thin(p, [(s * 0.085, 3.18, h + 0.02), (s * 0.085, 3.25, h + 0.02), (s * 0.085, 3.25, h + 0.10), (s * 0.085, 3.20, h + 0.10)], "steel")
        for y in (3.0, 3.15):
            p.box(s * 0.085 - 0.03, y - 0.01, s * 0.085 + 0.03, y + 0.01, h - 0.01, h + 0.03, "dark")
        # Davits for the sweeps, winch
        h, x = on_deck(3.72), 0.285
        for a, b in (((x, 3.72, h - 0.01), (x, 3.72, h + 0.19)), ((x, 3.72, h + 0.18), (x + 0.03, 3.76, h + 0.24)), ((x + 0.028, 3.755, h + 0.237), (x + 0.085, 3.84, h + 0.24))):
            p.bar(a * flip, b * flip, 0.024, "steel")
        h = on_deck(2.70)
        drum(p, (s * 0.018, 2.70, h + 0.065), (s * 0.112, 2.70, h + 0.065), 0.036, "mast")
        for x, r in ((0.012, 0.054), (0.112, 0.054)):
            drum(p, (s * x, 2.70, h + 0.065), (s * (x + 0.012), 2.70, h + 0.065), r, "steel", "steel")
        drum(p, (s * 0.124, 2.70, h + 0.065), (s * 0.170, 2.70, h + 0.065), 0.022, "steel")
        # Stairs and rails
        for a, b in (((0.33, 1.31, d), (0.33, 1.155, f)), ((0.12, 1.130, f), (0.12, 1.035, l1))):
            p.bar((s * a[0], *a[1:]), (s * b[0], *b[1:]), 0.058, "mast", 0.014)
        railing(p, [(s * (x - 0.012), y, z - 0.004) for x, y, z in p.fore[:-1]], 0.085, 0.55)
        railing(p, [(s * (x - 0.012), y, z - 0.004) for x, y, z in p.back[:-1]] + [(s * 0.458, 1.40, LOW)], 0.085, 0.55)
    h = on_deck(2.70)
    p.box(-0.12, 2.64, 0.12, 2.76, h - 0.01, h + 0.018, "dark", "steel")
    p.box(-0.055, 2.755, 0.055, 2.83, h - 0.01, h + 0.075, "house_plain", "steel")
    h = on_deck(-3.56)
    p.box(-0.044, -3.61, 0.044, -3.49, h - 0.02, h + 0.085, "house_plain", "steel")
    p.box(-0.06, -2.98, 0.06, -2.86, on_deck(-2.92) - 0.02, on_deck(-2.92) + 0.03, "steel", "house_plain")  # hatches
    p.box(-0.07, 3.36, 0.07, 3.50, on_deck(3.4) - 0.02, on_deck(3.4) + 0.045, "house_plain", "steel")
    p.gable(-0.085, 0.445, 0.085, 0.585, l1 - 0.005, l1 + 0.035, l1 + 0.075, "house_plain", "canopy")  # skylight
    h = on_deck(-4.20)
    p.bar((0, -4.20, h - 0.01), (0, -4.24, h + 0.24), 0.018, "steel", width_b=0.012)  # jackstaff
