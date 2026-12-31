"""The model carrier_escort, built by tools/3d/warships.py, which also paints its texture."""
from carrier_fittings import *
from light_fittings import drum, float_ring, pair_gun, true_deck
from models.frigate_gun import cowl

TOP = 0.92  # flight deck
LOW = TOP - 0.08  # its underside
# Merchant hull: 0 stern to 1 bow, share of the full breadth on deck and on the water
FULL = ((0, 0.50, 0.22), (0.006, 0.62, 0.36), (0.018, 0.74, 0.50), (0.04, 0.84, 0.64), (0.08, 0.93, 0.80), (0.13, 0.98, 0.92), (0.18, 1, 0.98),
        (0.32, 1, 1), (0.60, 1, 1), (0.70, 1, 0.96), (0.76, 0.985, 0.86), (0.82, 0.93, 0.68), (0.87, 0.83, 0.48), (0.91, 0.69, 0.31),
        (0.945, 0.51, 0.17), (0.975, 0.30, 0.07), (0.992, 0.13, 0.025), (1, 0.035, 0.012))
STERN, STEM, BEAM, UNDER = 5.50, -5.50, 1.18, (0.20, 0.55)
SIDE, HANGAR = 0.575, (-2.52, 3.50)  # hangar walls, almost flush with the ship's side
EDGE = 0.70
# Flight deck: y, half breadth, height
PLAN = ((-4.80, 0.52, TOP - 0.030), (-4.70, 0.56, TOP), (-4.15, 0.68, TOP), (-3.95, EDGE, TOP), (4.45, EDGE, TOP), (4.70, EDGE, TOP - 0.022), (4.88, 0.68, TOP - 0.075))
WELL, LIFT = (-2.36, -1.74), (2.50, 3.12)  # fore lift on its way down, after lift level with the deck
X, SPONSON = -0.80, (-1.42, 1.24)  # island
TUBS = {1: (-3.60, -1.45, 0.62, 3.72), -1: (-3.60, -2.12, 3.72)}
STACKS = (1.66, 1.88)
BOATS = {1: (-0.72, 2.62), -1: (2.62,)}
PARK = [(x + 0.03 * (-1) ** i, 2.46 + 0.62 * i + 0.05 * (k == 1), (6, -5, 8)[(i + k) % 3], i > 1) for i in range(4) for k, x in enumerate((-0.42, 0, 0.42)) if (i, k) != (0, 0)]


def build(sheet, level):
    """Escort carrier of 1943 to 1950 on a merchant hull: short flight deck on pillars, tiny island, exhausts at the deck edge."""
    p = docks.Part(sheet)
    near, mid = level == 0, level < 2
    lines = (FULL, tuple(FULL[i] for i in (0, 1, 3, 4, 6, 9, 11, 12, 13, 14, 15, 17)), tuple(FULL[i] for i in (0, 3, 6, 9, 11, 13, 15, 17)))[level]
    d = shaped_hull(p, level, STERN, STEM, BEAM, 0.52, 0.12, lines, UNDER, wood=(9, 9))
    true_deck(p, BEAM)
    lift_bow(p)

    # Hangar
    doors = {1: [(-2.30, -1.85), (-0.30, 0.25), (0.95, 1.40), (2.20, 2.65)], -1: [(-1.95, -1.50), (0.15, 0.70), (2.75, 3.25)]}
    for s in (1, -1):
        hangar_side(p, level, s, SIDE, *HANGAR, d, LOW + 0.004, doors[s], open_doors=(1, 3) if s > 0 else (0, 2))
    for s, y in ((1, HANGAR[0]), (-1, HANGAR[1])):
        p.panel([(-SIDE * s, y, d), (SIDE * s, y, d), (SIDE * s, y, LOW + 0.002), (-SIDE * s, y, LOW + 0.002)], "house")
        if mid:
            v = y - s * 0.012
            p.panel([(-0.24 * s, v, d), (0.24 * s, v, d), (0.24 * s, v, LOW - 0.09), (-0.24 * s, v, LOW - 0.09)], "grille")
    pillars(p, level, d)

    # Flight deck
    planked_deck(p, level, PLAN, [(-0.32, 0.32, *WELL), (-0.32, 0.32, *LIFT)] if mid else [])
    if mid:
        lift_well(p, 0.32, *WELL, TOP, 0.20)
        p.flat(-0.32, LIFT[0], 0.32, LIFT[1], TOP - 0.004, "nonskid")
        piston_plane(p, level, 0, -2.06, TOP - 0.20, 0, 0.58, folded=True)
        for s in (-1, 1):
            line(p, (s * 0.58, 4.40), (s * 0.58, -3.95), TOP + 0.008, 0.028)
        line(p, (0.33, -2.75), (0.33, -4.62), TOP + 0.009, 0.075, "steel")  # the only catapult
    else:
        for y0, y1 in (WELL, LIFT):
            p.flat(-0.32, y0, 0.32, y1, TOP + 0.015, "nonskid")
    if near:
        deck_marks(p)
    for x, y, turn, heavy in PARK:
        piston_plane(p, level, x, y, TOP, turn, 0.63 if heavy else 0.58, folded=True, heavy=heavy)
    for x, y, turn in ((0.33, -4.02, 0), (-0.27, -3.30, -4)):
        piston_plane(p, level, x, y, TOP + 0.008, turn, 0.58)

    # Edges of the deck
    ledge(p, -1, *SPONSON, SIDE, 0.95, TOP - 0.04, 0.36, "steel", face=0.07)
    for y in (-1.147, 0.962):  # rings of the twin mounts
        p.cylinder(X, y, TOP - 0.05, TOP, 0.136, 0.132, (12, 8, 4)[level], "house_plain", 0.4, cap="steel")
    if mid:
        galleries(p, level)
    for s in (-1, 1):
        for y in STACKS if mid else (np.mean(STACKS),):
            exhaust(p, level, s, y)
        for y in BOATS[s] if mid else ():  # boats slung under the overhang
            launch(p, s * 0.665, y, 0.60, 0.52, 0.125)
            for v in (-0.17, 0.17) if near else ():
                p.bar((s * 0.665, y + v, 0.67), (s * 0.665, y + v, LOW + 0.004), 0.016, "dark")
                p.bar((s * (SIDE - 0.01), y + v, LOW - 0.025), (s * 0.695, y + v, LOW - 0.025), 0.026, "steel", caps=True)
    small_island(p, level, TOP - 0.04)
    ends(p, level, d)
    if near:
        tractor(p, -0.44, 0.62, TOP, 160)
        tractor(p, 0.50, 2.10, TOP, 20)
        crash_crane(p, -0.46, -0.05, TOP, 0)
    return p, {"gun_fore": (X, -1.147, TOP), "gun_aft": (X, 0.962, TOP, 180)}


def lift_bow(p):
    """Raise the forecastle deck towards the stem, where the strong flare would let its sunken edge show through the plating."""
    def more(y):
        return float(np.interp((STERN - y) / (STERN - STEM), (0.76, 0.87, 0.98, 1), (0, 0.023, 0.025, 0.031)))
    for i, (x, y, z) in enumerate(p.verts):
        if any(abs(y - v) + abs(z - h + 0.035) < 1e-6 for _, v, h in p.edge):
            p.verts[i] = (x, y, z + more(y))
    level_deck = p.rise
    p.rise = lambda y: level_deck(y) + more(y)


def pillars(p, level, d):
    """Columns and girders that carry the ends of the flight deck above forecastle and quarterdeck."""
    rows = ((-4.62, 0.27, 0.53), (-4.10, 0.40, 0.66), (-3.55, 0.49, 0.67), (-3.02, 0.52, 0.67), (4.02, 0.53, 0.67), (4.62, 0.45, 0.67))
    for y, x, half in rows if level < 2 else (rows[0], rows[2], rows[5]):
        foot = d + rise(p, y) - 0.012
        for s in (-1, 1):
            p.bar((s * x, y, foot), (s * x, y, LOW), (0.042, 0.055, 0.08)[level], "steel")
            if level == 0:
                p.cylinder(s * x, y, foot, foot + 0.030, 0.042, 0.036, 6, "steel", 0.1, cap="steel")
                p.bar((s * (x - 0.01), y, LOW - 0.10), (s * (half - 0.02), y, LOW - 0.004), 0.030, "steel")
                p.bar((s * x, y, LOW - 0.13), (s * (x - 0.13), y, LOW - 0.02), 0.026, "steel")
        if level == 0:
            thin(p, [(-half, y, LOW - 0.075), (half, y, LOW - 0.075), (half, y, LOW + 0.002), (-half, y, LOW + 0.002)], "lattice")
    if level == 0:
        for y0, y1 in ((-4.74, HANGAR[0]), (HANGAR[1], 4.80)):
            for x in (-0.27, 0.27):
                thin(p, [(x, y0, LOW - 0.055), (x, y1, LOW - 0.055), (x, y1, LOW - 0.02 * (y1 > 0)), (x, y0, LOW - 0.02 * (y0 < -4.7))], "steel")
        for s in (-1, 1):  # crossed stays between two pairs of columns
            for (ya, xa, _), (yb, xb, _) in ((rows[1], rows[2]), (rows[4], rows[5])):
                a, b = d + rise(p, ya) + 0.03, d + rise(p, yb) + 0.03
                wire(p, (s * xa, ya, a), (s * xb, yb, LOW - 0.08), 0.016, "steel")
                wire(p, (s * xa, ya, LOW - 0.08), (s * xb, yb, b), 0.016, "steel")


def deck_marks(p):
    for y0, y1, w, v in ((*LIFT, 0.32, 0), (*WELL, 0.35, 0.03)):
        for a, b in (((-w, y0 - v), (w, y0 - v)), ((w, y0 - v), (w, y1 + v)), ((w, y1 + v), (-w, y1 + v)), ((-w, y1 + v), (-w, y0 - v))):
            line(p, a, b, TOP + 0.008, 0.020, "yellow")
    for a, b in ((4.42, LIFT[1] + 0.1), (LIFT[0] - 0.1, WELL[1] + 0.12), (WELL[0] - 0.12, -4.62)):
        line(p, (0, a), (0, b), TOP + 0.008, 0.032, "white", 0.22)
    line(p, (0.33, -2.77), (0.33, -4.60), TOP + 0.018, 0.018, "dark")
    for y in np.arange(1.98, 4.4, 0.30):  # arrester wires
        line(p, (-0.62, y), (0.62, y), TOP + 0.016, 0.014, "dark")
        for s in (-1, 1):
            p.box(s * 0.64 - 0.022, y - 0.022, s * 0.64 + 0.022, y + 0.022, TOP - 0.002, TOP + 0.022, "dark", "steel")
    for y in (1.46, 1.70):
        barrier(p, y, 0.60, TOP)


def exhaust(p, level, s, y):
    """Uptake that leaves the hangar side, climbs past the deck edge and bends outboard."""
    n, r = (8, 6, 4)[level], 0.048 if level < 2 else 0.09
    path = ((0.560, 0.640, 62, 0.95), (0.690, 0.700, 45, 0.80), (0.752, 0.790, 0, 0.70), (0.752, TOP + 0.050, 0, 0.30), (0.775, TOP + 0.102, 45, 0.16), (0.862, TOP + 0.128, 82, 0.03))
    rings = []
    for x, z, lean, row in path if level < 2 else (path[2], path[4]):
        c, e = math.cos(math.radians(lean if level < 2 else 0)), math.sin(math.radians(lean if level < 2 else 0))
        turns = [2 * math.pi * (k + 0.5) / n * s for k in range(n)]
        rings.append(([(s * (x + r * math.cos(t) * c), y + r * math.sin(t), z - r * math.cos(t) * e) for t in turns], row))
    for (a, u), (b, v) in zip(rings, rings[1:]):
        loft(p, a, b, "funnel", (u, v))
    p.face(rings[-1][0], [p.sheet.uv("dark", 0.01 * k, 0.5) for k in range(n)])
    if level == 0:
        p.box(min(s * 0.695, s * 0.812), y - 0.060, max(s * 0.695, s * 0.812), y + 0.060, TOP - 0.052, TOP - 0.030, "steel")  # collar
        p.bar((s * 0.752, y - 0.056, 0.80), (s * 0.752, y - 0.056, TOP + 0.10), 0.014, "steel")


def galleries(p, level):
    """Walkways, 40 mm tubs, 20 mm guns, nets, rafts and aerials below the edge of the flight deck."""
    near, z = level == 0, TOP - 0.07
    for s in (1, -1):
        for y in TUBS[s]:
            tub(p, level, s * 0.825, y, z - 0.03, 0.128, 0.17)
            pair_gun(p, level, s * 0.825, y, z - 0.018 if near else z - 0.03, s * 30 if y < 0 else 180 - s * 30)
            if near:
                for v in (-0.05, 0.05):
                    p.bar((s * (SIDE - 0.03 - 0.02 * (y < -3)), y + v, 0.62), (s * 0.815, y + v, z - 0.17), 0.030, "steel")
        taken = sorted([(y - 0.13, y + 0.13) for y in TUBS[s]] + [(STACKS[0] - 0.09, STACKS[1] + 0.09)] + [SPONSON] * (s < 0))
        edges = [-3.95] + [v for pair in taken for v in pair] + [4.45]
        for y0, y1 in zip(edges[::2], edges[1::2]):
            if y1 - y0 > 0.12:
                catwalk(p, level, s, y0, y1, EDGE, z, 0.10, 0.34)
                if near and y1 - y0 > 0.9:  # life floats lashed outside the shield
                    rafts_on(p, s * 0.799, y0 + 0.13, z - 0.055, s, 2)
                    float_ring(p, s * 0.806, y1 - 0.16, z, s)
                    p.box(min(s * 0.798, s * 0.845), (y0 + y1) / 2 - 0.10, max(s * 0.798, s * 0.845), (y0 + y1) / 2 + 0.10, z - 0.03, z + 0.035, "net")  # basket of a floater net
                    p.box(min(s * 0.798, s * 0.843), (y0 + y1) / 2 - 0.10, max(s * 0.798, s * 0.843), (y0 + y1) / 2 + 0.10, z - 0.045, z - 0.03, "steel")
        if near:
            for (ya, wa, za), (yb, wb, zb) in zip(PLAN, PLAN[1:]):
                if za == zb and yb < -3.9:
                    thin(p, [(s * wa, ya, TOP - 0.05), (s * wb, yb, TOP - 0.05), (s * (wb + 0.12), yb, TOP - 0.02), (s * (wa + 0.12), ya, TOP - 0.02)], "net")
            for y in (-3.1, -2.75, -1.0, -0.1, 0.35, 1.2, 2.1, 3.3):  # brackets below the overhang
                if (s > 0 or not -1.45 < y < 1.3) and all(abs(y - v) > 0.3 for v in BOATS[s]):
                    p.bar((s * (SIDE - 0.02), y, 0.70), (s * 0.77, y, z - 0.004), 0.028, "steel")
            for y in (-1.10, 3.05) if s > 0 else (-2.38, 1.42):
                float_ring(p, s * SIDE, y, 0.70, s)
    for y in (-1.24, -0.80, -0.35, 0.10, 0.55, 1.06) if near else ():  # ribs below the overhang of the island
        p.bar((-SIDE, y, TOP - 0.408), (-0.945, y, TOP - 0.118), 0.026, "steel")
    for y in (-2.75, -2.20):  # folding wireless masts
        p.bar((0.775, y, z), (0.775, y, TOP + 0.46), 0.060, "lattice", width_b=0.030)
    edge_crane(p, level, -0.765, 2.26, z, 1)
    if near:
        for x in (0.762, 0.788):
            wire(p, (x, -2.75, TOP + 0.45), (x, -2.20, TOP + 0.45), 0.012, "dark")
        slab(p, [(0.69, 4.46), (0.93, 4.46), (0.93, 4.70), (0.69, 4.70)], TOP - 0.062, TOP - 0.042, "nonskid", "steel")  # signal officer's platform
        thin(p, [(0.71, 4.465, TOP - 0.042), (0.93, 4.465, TOP - 0.042), (0.93, 4.465, TOP + 0.11), (0.71, 4.465, TOP + 0.11)], "net")
        p.bar((0.57, 4.62, 0.72), (0.90, 4.58, TOP - 0.06), 0.026, "steel")


def bevelled(y0, y1, w, c):
    """Outline of the island: square house whose front corners are cut off."""
    w /= 2
    return [(X - w, y0 + c), (X + c - w, y0), (X + w - c, y0), (X + w, y0 + c), (X + w, y1), (X - w, y1)]


def small_island(p, level, z):
    """One house with the bridge on top, open lookout deck and a lattice mast with the search radar."""
    near, mid = level == 0, level < 2
    a, b, lip = TOP + 0.155, TOP + 0.295, 0.022 if mid else 0
    storey(p, bevelled(-0.60, 0.42, 0.25, 0.05), z, a, lip=lip)
    bridge = storey(p, bevelled(-0.55, -0.15, 0.25, 0.06), a, b, "bridge", lip * 1.4, dense=1.2)
    y, head = 0.02, 1.515
    if mid:
        shield(p, bridge, b, 0.075, (4,) if near else ())
    lattice_mast(p, level, y, a, head)
    n = (8, 6, 4)[level]
    ring = [(X + 0.095 * math.cos(2 * math.pi * (k + 0.5) / n), y + 0.095 * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
    slab(p, ring, head - 0.002, head + 0.016, "deck", "steel")
    if not mid:
        return p.box(X - 0.13, y - 0.05, X + 0.13, y - 0.01, head, head + 0.30, "radar", "steel")
    bedspring(p, level, X, y, head + 0.014, 0.32, 0.235, -38)
    p.cylinder(X, 0.29, a, a + 0.055, 0.075, 0.085, (8, 6)[level], "house_plain", 0.2, cap="deck")  # after gun platform
    if not near:
        return
    light_gun(p, X, 0.29, a + 0.052, 180)
    p.cylinder(X, -0.44, b - 0.002, b + 0.075, 0.018, 0.024, 6, "steel", 0.1, cap="glass")  # compass
    p.cylinder(X, -0.29, b - 0.002, b + 0.065, 0.050, 0.042, 8, "house_plain", 0.2, cap="steel")  # range finder
    p.box(X - 0.04, -0.325, X + 0.04, -0.255, b + 0.064, b + 0.120, "gun", "steel")
    p.bar((X - 0.11, -0.29, b + 0.095), (X + 0.11, -0.29, b + 0.095), 0.030, "steel", caps=True)
    for s in (-1, 1):
        p.cylinder(X + s * 0.105, -0.21, b - 0.002, b + 0.085, 0.013, 0.013, 5, "steel", 0.1)  # signal lamps
        drum(p, (X + s * 0.105, -0.18, b + 0.115), (X + s * 0.105, -0.245, b + 0.115), 0.032, "steel", "lamp", 7)
        p.box(X + s * 0.075 - 0.035, -0.135, X + s * 0.075 + 0.035, -0.085, a - 0.002, a + 0.075, "net", "raft")  # flag lockers
        p.bar((X + s * 0.105, 0.16, a - 0.005), (X + s * 0.105, 0.16, a + 0.42), 0.015, "steel", width_b=0.012)
        wire(p, (X + s * 0.150, y - 0.01, 1.335), (X + s * 0.075, -0.11, a + 0.07), 0.012, "dark")
        railing(p, [(X + s * 0.137, 0.43, a), (X + s * 0.137, -0.13, a)], 0.070, 0.28)
    railing(p, [(X - 0.137, 0.43, a), (X + 0.137, 0.43, a)], 0.070, 0.14)
    ladder(p, (X + 0.080, 0.56, z), (X + 0.080, 0.43, a), 0.055)
    ladder(p, (X - 0.085, -0.03, a), (X - 0.085, -0.13, b), 0.050)
    for v in (-0.42, 0.10):
        rafts_on(p, X - 0.125, v, z + 0.025, -1, 1)
    for v, w in ((-0.80, 0.06), (0.60, 0.05)):  # ready-use lockers
        p.box(X - 0.12, v - w, X - 0.02, v + w, z - 0.002, z + 0.075, "house_plain", "steel")
    for y0, y1 in ((-0.92, -0.62), (0.44, 0.73)):
        railing(p, [(-0.942, y0, z), (-0.942, y1, z)], 0.075, 0.34)


def lattice_mast(p, level, y, z, head):
    foot, tip = 0.080, 0.042
    if level:
        return p.bar((X, y, z), (X, y, head), foot * 1.9, "lattice", width_b=tip * 2)

    def corner(k, t):
        r = foot + (tip - foot) * t
        return np.array((X + r * (1, 1, -1, -1)[k % 4], y + r * (-1, 1, 1, -1)[k % 4], z + (head - z) * t))
    stops = (0, 0.27, 0.51, 0.72, 0.90)
    for k in range(4):
        p.bar(corner(k, 0), corner(k, 1), 0.020, "steel", width_b=0.016)
        for i, (a, b) in enumerate(zip(stops, stops[1:])):
            wire(p, corner(k + i % 2, a), corner(k + 1 - i % 2, b), 0.013)
            thin(p, [corner(k, b) - (0, 0, 0.007), corner(k + 1, b) - (0, 0, 0.007), corner(k + 1, b) + (0, 0, 0.007), corner(k, b) + (0, 0, 0.007)], "steel")
    p.bar((X, y, z), (X, y, head), 0.020, "mast")
    for h, half in ((1.335, 0.160), (1.440, 0.110)):
        yard(p, y - 0.055, h, half, X, 0.02)
    p.box(X - 0.05, y + 0.045, X + 0.05, y + 0.125, 1.375, 1.390, "steel")  # small radar behind the mast
    dish_radar(p, 1, X, y + 0.095, 1.385, 0.045, 150)
    p.bar((X + 0.07, y + 0.05, head + 0.01), (X + 0.07, y + 0.05, head + 0.22), 0.015, "steel", width_b=0.012)


def on_bow(y, share, p, out=0.0):
    """Point on the port side of the bow at y and share of the height, out of the plating."""
    edge, s = np.array(p.edge), np.array([q[0] for q in FULL])
    flare, lean = (np.interp(share, [r[0] for r in ROWS], [r[i] for r in ROWS]) for i in (3, 2))
    water = np.array([q[2] for q in FULL]) * BEAM / 2
    ys = edge[:, 1] + UNDER[1] * s * (1 - lean)
    x, top = (float(np.interp(-y, -ys, v)) for v in (water + (edge[:, 0] - water) * flare, edge[:, 2]))
    return x + out, y, 0.07 + (top - 0.07) * share


def stern_gun(p, level, y, z):
    """Open 5-inch gun on its pedestal, pointing aft."""
    if level:
        return open_gun(p, level, 0, y, z, 180)
    p.at(0, y, z, 180)
    p.cylinder(0, 0, 0, 0.055, 0.095, 0.080, 10, "steel", 0.3, cap="deck")
    for s in (-1, 1):  # cheeks, seats and hand wheels of layer and trainer
        p.box(s * 0.045 - 0.012, -0.075, s * 0.045 + 0.012, 0.060, 0.050, 0.145, "gun", "steel")
        p.box(s * 0.095 - 0.020, 0.010, s * 0.095 + 0.020, 0.050, 0.060, 0.072, "steel")
        p.bar((s * 0.055, 0.030, 0.045), (s * 0.095, 0.030, 0.062), 0.016, "steel")
        drum(p, (s * 0.056, -0.045, 0.110), (s * 0.072, -0.045, 0.110), 0.024, "dark", "steel")
    up = 0.13
    for a, b, r, lift, strip in ((0.125, 0.045, 0.034, 0, "steel"), (0.045, -0.100, 0.026, 0, "house_plain"), (-0.100, -0.210, 0.019, 0, "steel"), (-0.210, -0.345, 0.014, 0, "steel"), (0.030, -0.120, 0.013, 0.034, "steel")):
        drum(p, (0, a, 0.125 + lift - a * up), (0, b, 0.125 + lift - b * up), r, strip, "dark", 8 if r > 0.015 else 6)
    p.at()


def ends(p, level, d):
    """Open forecastle with the ground tackle, quarterdeck with the stern gun."""
    near = level == 0

    def on_deck(y):
        return d + rise(p, y)
    y = 5.00
    h = on_deck(y)
    p.cylinder(0, y, h - 0.01, h + 0.030, 0.17, 0.17, (12, 8, 4)[level], "steel", 0.4, cap="nonskid")
    stern_gun(p, level, y, h + 0.028)
    if level == 2:
        return
    for s in (-1, 1):  # light guns in the eyes of the ship
        tub(p, level, s * 0.135, -4.98, on_deck(-4.98) + 0.005, 0.105, 0, 0.075)
    if not near:
        return p.box(-0.14, -4.56, 0.14, -4.36, on_deck(-4.4) - 0.03, on_deck(-4.4) + 0.08, "house_plain", "steel")
    for s in (-1, 1):
        flip = np.array((s, 1, 1))
        light_gun(p, s * 0.135, -4.98, on_deck(-4.98) + 0.015, s * 25)
        for a, b, w, v in (((-4.78, 0.86), (-4.78, 0.62), 0.030, 0.030), ((-4.85, 0.61), (-4.71, 0.61), 0.036, 0.036), ((-4.85, 0.61), (-4.87, 0.74), 0.036, 0.016), ((-4.71, 0.61), (-4.69, 0.74), 0.036, 0.016)):  # anchor
            p.bar(on_bow(*a, p, 0.016) * flip, on_bow(*b, p, 0.016) * flip, w, "dark", width_b=v, caps=True)
        h = on_deck(-4.46)  # windlass and chain
        drum(p, (s * 0.05, -4.46, h + 0.055), (s * 0.13, -4.46, h + 0.055), 0.048, "dark", n=8)
        drum(p, (s * 0.13, -4.46, h + 0.055), (s * 0.185, -4.46, h + 0.055), 0.028, "steel")
        p.bar((s * 0.09, -4.50, h + 0.03), (s * 0.025, -4.80, on_deck(-4.80) + 0.012), 0.030, "mast", 0.020)
        p.bar((s * 0.025, -4.80, on_deck(-4.80) + 0.012), (s * 0.04, -5.18, on_deck(-5.18) + 0.012), 0.030, "mast", 0.020, caps=True)
        p.cylinder(s * 0.04, -5.20, on_deck(-5.20) - 0.01, on_deck(-5.20) + 0.022, 0.034, 0.030, 7, "steel", 0.1, cap="dark")  # chain pipe
        for x, y in ((0.32, -4.36), (0.44, -3.80), (0.38, 4.86), (0.47, 4.30)):
            bollards(p, s * x, y, on_deck(y))
        for x, y in ((0.22, -3.95), (0.20, 4.28)):
            cowl(p, s * x, y, on_deck(y), 0.12, 0.042, 0 if y < 0 else 180)
        for x, y in ((0.13, -3.70), (0.30, 4.66)):
            ventilator(p, s * x, y, on_deck(y), 0.06, 0.036)
        h = on_deck(5.18)  # smoke floats and ready ammunition beside the gun
        p.box(s * 0.255 - 0.035, 4.98, s * 0.255 + 0.035, 5.14, h - 0.02, h + 0.065, "house_plain", "steel")
        ladder(p, (s * 0.35, HANGAR[0] - 0.33, on_deck(-2.85)), (s * 0.35, HANGAR[0] - 0.02, LOW), 0.060)
        rail = [(s * (x - 0.014), y, z - 0.004) for x, y, z in p.edge[:-1] if y < -2.7 or y > 3.6]
        aft = [q for q in rail if q[1] > 0]
        for path in ([q for q in rail if q[1] < 0], [(0, *aft[0][1:])] + aft):
            railing(p, path, 0.085, 0.42)
    p.box(-0.055, -4.52, 0.055, -4.40, on_deck(-4.46) - 0.02, on_deck(-4.46) + 0.10, "house_plain", "steel")
    for y, w, l in ((-3.30, 0.17, 0.20), (4.36, 0.12, 0.12)):  # cargo hatch of the old merchantman, companion
        p.box(-w, y - l, w, y + l, on_deck(y) - 0.02, on_deck(y) + 0.045, "steel", "house_plain")
    drum(p, (-0.10, 4.70, on_deck(4.70) + 0.05), (0.10, 4.70, on_deck(4.70) + 0.05), 0.045, "mast", n=8)  # winch
    for x in (-0.115, 0.115):
        p.box(x - 0.016, 4.65, x + 0.016, 4.75, on_deck(4.70) - 0.01, on_deck(4.70) + 0.10, "steel")
    (xa, ya, za), (xb, yb, zb) = p.edge[-2:]
    p.panel([(-xb, yb, zb + 0.003), (xb, yb, zb + 0.003), (xa, ya, za + 0.003), (-xa, ya, za + 0.003)], "steel")  # breasthook
    h = on_deck(-5.30)
    p.bar((0, -5.30, h - 0.01), (0, -5.35, h + 0.27), 0.019, "steel", width_b=0.013)  # jackstaff
