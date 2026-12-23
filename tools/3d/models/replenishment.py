"""The model replenishment, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *
from carrier_fittings import mirrored
from models.carrier_super import corners, deck_helicopter, point_gun
from models.destroyer_missile import landing_deck, lattice_mast, mirrored_ring, search_radar, whip
from models.landing import tandem

STERN, STEM, WIDE, BOOT = 5.10, -5.24, 1.42, 0.07
WELL, HIGH = 0.52, 0.67  # edge of the cargo deck; edge of forecastle and poop at their breaks
FORE, POOP = -1.95, 1.98  # breaks; the cargo deck lies between them
SUNK = 0.025
# y, share of the full breadth on deck and on the water
RIBS = ((STERN, 0.80, 0.50), (4.96, 0.84, 0.60), (4.60, 0.905, 0.80), (4.05, 0.965, 0.94), (3.30, 1, 1), (POOP, 1, 1), (FORE, 1, 1), (-2.55, 0.985, 0.93),
        (-3.05, 0.945, 0.80), (-3.50, 0.87, 0.63), (-3.90, 0.76, 0.46), (-4.25, 0.62, 0.31), (-4.55, 0.465, 0.19), (-4.84, 0.30, 0.10), (-5.07, 0.15, 0.045), (STEM, 0.022, 0.012))
LINES = (RIBS, tuple(RIBS[i] for i in (0, 2, 4, 5, 6, 8, 10, 12, 13, 15)), tuple(RIBS[i] for i in (0, 3, 5, 6, 9, 12, 15)))
# Rows of plating: share of the height, of the overhang at the ends, of the flare
PLATES = ((0, 0, 0), (0.36, 0.22, 0.13), (0.72, 0.57, 0.47), (1, 1, 1))
STATIONS = ((-1.46, "fuel"), (-0.49, "stores"), (0.49, "fuel"), (1.46, "stores"))  # goalposts
POST, TOP = 0.41, 0.97  # their legs stand at x = POST and reach TOP above the cargo deck


def build(sheet, level):
    """Fast fleet replenishment ship: bridge forward, four goalposts over a well deck full of stores, funnel, hangar and helicopter deck aft."""
    p = docks.Part(sheet)
    near, mid = level == 0, level < 2
    d = well_hull(p, level)
    f, g = d + p.rise(-2.5) - 0.02, HIGH
    for i, (y, kind) in enumerate(STATIONS):
        goalpost(p, level, y, d, kind, i)
    cargo_deck(p, level, d)
    bridge_house(p, level, f)
    after_house(p, level, g)
    landing_deck(p, level, 3.80, 4.98, 0.645, 0.56, g + 0.016, g)
    if mid:
        h = d + p.rise(-3.70)
        p.cylinder(0, -3.70, h - 0.03, h + 0.04, 0.17, 0.165, (14, 8)[level], "steel", 0.4, cap="deck")
        side_gear(p, level)
        tandem(p, level, 0.03, 4.42, g + 0.016, 176, 0.72)
    if near:
        forecastle(p, d)
        rails(p, d, g)
    elif mid:
        h = d + p.rise(-4.50)
        p.box(-0.16, -4.58, 0.16, -4.44, h - 0.04, h + 0.08, "house_plain", "steel")
    return p, {"gun_fore": (0, -3.70, d + 0.04)}


# Hull

def edge(y, part):
    """Height of the deck edge in the poop (0), along the well (1) and on the forecastle (2)."""
    return (HIGH, WELL, HIGH + 0.21 * max(0, (FORE - y) / (FORE - STEM)) ** 1.7)[part]


def spot(rib, row, top):
    (y, wide, water), (k, out, flare) = rib, row
    v = y + 0.40 * (1 - out) * max(0, -y / -STEM) ** 3 - 0.09 * (1 - out) * max(0, (y - 3.9) / (STERN - 3.9)) ** 1.5
    return np.array((WIDE / 2 * (water + (wide - water) * flare), v, BOOT + (top - BOOT) * k))


def on_side(y, share, out=0.0):
    """Point on the port side of the forecastle at y and a share of the height."""
    row = [float(np.interp(share, [r[0] for r in PLATES], [r[i] for r in PLATES])) for i in range(3)]
    line = [spot([float(np.interp(-v, [-r[0] for r in RIBS], [r[i] for r in RIBS])) for i in range(3)], row, edge(v, 2)) for v in np.linspace(FORE, STEM, 120)]
    x, z = (float(np.interp(-y, [-q[1] for q in line], [q[i] for q in line])) for i in (0, 2))
    return np.array((x + out, y, z))


def well_hull(p, level):
    """Full hull with raised ends. Sets p.rise and p.edges (deck edges of poop, well, forecastle); returns the height of the cargo deck."""
    uv, rows, tall = p.sheet.uv, PLATES if level < 2 else PLATES[::3], HIGH - BOOT
    p.edges = []

    def skin(quad, marks, row, strip):
        flat = abs(quad[0][1] - quad[1][1]) < 1e-6
        p.face(quad, [uv(strip if row > 1 else "boot", -(q[1] + q[0] * flat) * 0.128, v if row != 1 or v == 0.5 else 0) for q, v in zip(quad, marks)])
    for part, (a0, b0, sunk) in enumerate(((STERN, POOP, 0), (POOP, FORE, SUNK), (FORE, STEM, SUNK))):
        ribs = []
        for rib in LINES[level]:
            if b0 <= rib[0] <= a0:
                top = edge(rib[0], part)
                q = [spot(rib, row, top) for row in (rows[::len(rows) - 1] if part == 1 else rows)]  # the middle body is flat
                x, y, _ = q[0]
                # marks keep their height past the breaks, so that plates and boot line run through
                ribs.append(([np.array((0, y, -0.06 - 0.36 * x)), np.array((x * 0.96, y, -0.06))] + q, [1, 0.5] + [1 - (v[2] - BOOT) / max(tall, top - BOOT) for v in q]))
        p.edges.append([tuple(q[-1]) for q, _ in ribs])
        strip = "side_plain" if part == 1 else "side"
        inner = [(max(q[-1][0] - 0.03, 0.004) if sunk else q[-1][0], q[-1][1], q[-1][2] - sunk * min(1, (q[-1][1] - STEM) / 0.7)) for q, _ in ribs]
        for (a, m), (b, n), ia, ib in zip(ribs, ribs[1:], inner, inner[1:]):  # b lies nearer the bow
            for i in range(len(a) - 1):
                quad, marks = [b[i], a[i], a[i + 1], b[i + 1]], [n[i], m[i], m[i + 1], n[i + 1]]
                skin(quad, marks, i, strip)
                skin([quad[j] * (-1, 1, 1) for j in (1, 0, 3, 2)], [marks[j] for j in (1, 0, 3, 2)], i, strip)
            for s in (1, -1) if sunk else ():
                mirrored(p, s, [b[-1], a[-1], ia, ib], "steel")
            ring = [(-ib[0], *ib[1:]), ib, ia, (-ia[0], *ia[1:])]
            p.face(ring, [uv("deck", q[1] * 0.0385, 0.5 + q[0] / WIDE * 0.98) for q in ring])
        if part != 1:
            q, m = ribs[0 if part == 0 else -1]
            for i in range(1, len(q) - 1):  # transom and stem
                ring, marks = [q[i], q[i] * (-1, 1, 1), q[i + 1] * (-1, 1, 1), q[i + 1]], [m[i], m[i], m[i + 1], m[i + 1]]
                order = (0, 1, 2, 3) if part == 0 else (1, 0, 3, 2)
                skin([ring[j] for j in order], [marks[j] for j in order], i, "side")
            if part == 0:
                p.face([q[1], q[0], q[1] * (-1, 1, 1)], [uv("boot", v, 0.7) for v in (0, 0.1, 0.2)])
    x, foot = WIDE / 2, WELL - SUNK - 0.005
    for y, way, low in ((FORE, 1, SUNK), (POOP, -1, 0)):  # bulkheads at the breaks
        ring = [(x, foot), (-x, foot), (-x, HIGH)] + ([(0.03 - x, HIGH - low), (x - 0.03, HIGH - low)] if low else []) + [(x, HIGH)]
        p.face([(u * way, y, z) for u, z in ring], [uv("house", 0.31 - u * 0.40, (HIGH - z) / (HIGH - foot)) for u, z in ring])
        for s in (-1, 1) if level < 2 else ():  # bulwark that slopes down to the well
            thin(p, [(s * (x - 0.003), y + way * v, z) for v, z in ((0.002, WELL - 0.01), (0.26, WELL - 0.01), (0.26, WELL + 0.006), (0.002, HIGH))], "house_plain")

    def rise(y):
        side = p.edges[0 if y >= POOP else 2 if y <= FORE else 1]
        return float(np.interp(-y, [-q[1] for q in side], [q[2] for q in side])) - WELL + (SUNK if y >= POOP else 0)
    p.rise = rise
    return WELL - SUNK


def side_gear(p, level):
    """Rubbing strake, and fenders hung over the side for ships that come alongside."""
    x = WIDE / 2
    for s in (-1, 1):
        y0, y1, z, out = -2.0, 3.3, 0.265, 0.016
        mirrored(p, s, [(x + out, y0, z), (x + out, y1, z), (x + out, y1, z + 0.030), (x + out, y0, z + 0.030)], "steel")
        mirrored(p, s, [(x - 0.002, y0 - 0.05, z + 0.042), (x + out, y0, z + 0.030), (x + out, y1, z + 0.030), (x - 0.002, y1 + 0.05, z + 0.042)], "steel")
        mirrored(p, s, [(x + out, y0, z), (x - 0.002, y0 - 0.05, z - 0.012), (x - 0.002, y1 + 0.05, z - 0.012), (x + out, y1, z)], "dark")
        mirrored(p, s, [(x - 0.002, y0 - 0.05, z - 0.012), (x + out, y0, z), (x + out, y0, z + 0.030), (x - 0.002, y0 - 0.05, z + 0.042)], "steel")
        mirrored(p, s, [(x + out, y1, z), (x - 0.002, y1 + 0.05, z - 0.012), (x - 0.002, y1 + 0.05, z + 0.042), (x + out, y1, z + 0.030)], "steel")
        for y in (-1.70, 0.0, 1.72):
            if level:
                p.box(min(s * x, s * (x + 0.07)), y - 0.04, max(s * x, s * (x + 0.07)), y + 0.04, 0.14, 0.40, "dark")
                continue
            u = s * (x + 0.050)
            p.cylinder(u, y, 0.14, 0.365, 0.026, 0.036, 6, "dark", 0.2)
            p.cylinder(u, y, 0.365, 0.41, 0.036, 0.012, 6, "dark", 0.1)
            wire(p, (u, y, 0.405), (s * (x - 0.02), y, WELL + 0.002), 0.014, "net")


# Transfer stations

def hose(p, points, r, strip="dark"):
    """Round hose through points that lie in one plane across the ship."""
    q, rings = [np.array(v, float) for v in points], []
    for i, v in enumerate(q):
        t = q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]
        t /= np.linalg.norm(t)
        n = np.array((t[2], 0, -t[0]))
        b = np.cross(t, n)
        rings.append([tuple(v + r * (n * math.cos(a) + b * math.sin(a))) for a in (math.pi * (k + 0.5) / 2 for k in range(4))])
    for a, b in zip(rings, rings[1:]):
        loft(p, a, b, strip)


LOOPS = ((0.485, 0.05), (0.485, 0.63), (0.500, 0.668), (0.534, 0.668), (0.550, 0.63), (0.550, 0.44), (0.567, 0.405), (0.603, 0.405), (0.620, 0.44),
         (0.620, 0.65), (0.638, 0.695), (0.672, 0.695), (0.690, 0.65), (0.690, 0.49), (0.707, 0.455), (0.740, 0.455), (0.757, 0.49), (0.757, 0.66))


def goalpost(p, level, y, d, kind, number):
    """Two tall legs under a cross beam, an arm out over either side; between the legs a winch house. Four of these are the mark of the ship."""
    near, mid, top = level == 0, level < 2, d + TOP
    fuel, wall = kind == "fuel", "house_plain"
    p.bar((-POST - 0.03, y, top - 0.055), (POST + 0.03, y, top - 0.055), (0.056, 0.056, 0.075)[level], wall, 0.085, caps=mid)
    if mid:
        p.box(-0.325, y - 0.125, 0.325, y + 0.125, d - 0.005, d + 0.17, "house" if near else wall, "deck")
        p.bar((-POST, y, top - 0.31), (POST, y, top - 0.31), 0.040, "steel" if fuel else "lattice", 0.045 if fuel else 0.10)
    for s in (-1, 1):
        head, tip = (s * POST, y, top + 0.13), (s * 0.775, y, top - 0.035)
        p.bar((s * POST, y, d - 0.005), (s * POST, y, top), 0.105, wall, width_b=0.075)
        p.bar((s * (POST + 0.02), y, top - 0.11), tip, 0.060, wall, 0.075, width_b=0.042, caps=True)
        if mid:
            p.bar((s * POST, y, top - 0.01), head, 0.077, wall, width_b=0.040, caps=True)
        if not near:
            if mid and fuel:
                p.bar((s * POST, y, d + 0.68), (s * 0.78, y, d + 0.68), 0.040, "steel", caps=True)
                for x, low in ((0.485, 0), (0.585, 0.40), (0.725, 0.45)):
                    p.box(s * x - 0.030, y - 0.030, s * x + 0.030, y + 0.030, d + low, d + 0.70, "dark")
            continue
        wire(p, (s * POST, y, top + 0.12), (tip[0] - s * 0.02, y, top - 0.018), 0.016)
        p.bar((s * (POST + 0.03), y, top - 0.36), (s * 0.62, y, top - 0.095), 0.030, "steel")
        p.box(s * 0.752 - 0.024, y - 0.036, s * 0.752 + 0.024, y + 0.036, top - 0.130, top - 0.050, "dark")  # head block
        wire(p, (s * 0.735, y + 0.03, top - 0.10), (s * (POST + 0.02), y + 0.058, top - 0.17), 0.012, "dark")
        wire(p, (s * (POST + 0.02), y + 0.058, top - 0.17), (s * 0.235, y + 0.045, d + 0.21), 0.012, "dark")
        winch(p, s * 0.235, y, d + 0.17)
        if fuel:
            hose(p, [(s * a, y, d + b) for a, b in LOOPS], 0.028)
            p.bar((s * 0.757, y, d + 0.70), (s * 0.757, y, d + 0.55), 0.064, "crane", width_b=0.036, caps=True)  # probe
            p.bar((s * 0.485, y + 0.10, d + 0.055), (s * 0.485, y - 0.03, d + 0.055), 0.060, "white", caps=True)
            p.bar((s * 0.32, y + 0.10, d + 0.055), (s * 0.516, y + 0.10, d + 0.055), 0.052, "white", caps=True)  # branch from the main
            p.cylinder(s * 0.575, y, d - 0.005, d + 0.075, 0.034, 0.030, 6, "red", 0.1, cap="steel")  # stop valve
            for u, h in ((0.517, 0.645), (0.655, 0.672)):  # saddles
                p.bar((s * u, y - 0.055, d + h - 0.014), (s * u, y + 0.055, d + h - 0.014), 0.022, "steel", 0.034, caps=True)
                wire(p, (s * u, y, d + h + 0.045), (s * u, y, top - 0.09), 0.014, "dark")
        else:
            p.bar((s * (POST + 0.03), y, d + 0.46), (s * 0.59, y, d + 0.46), 0.034, "yellow", width_b=0.070)  # receiver for a probe
            p.panel([(s * 0.592, y - s * 0.030, d + 0.430), (s * 0.592, y + s * 0.030, d + 0.430), (s * 0.592, y + s * 0.030, d + 0.490), (s * 0.592, y - s * 0.030, d + 0.490)], "dark")
            hook = np.array((s * 0.685, y, top - 0.22))
            p.box(hook[0] - 0.035, y - 0.030, hook[0] + 0.035, y + 0.030, top - 0.215, top - 0.150, "hazard", "steel")  # traveller
            p.box(hook[0] - 0.008, y - 0.008, hook[0] + 0.008, y + 0.008, top - 0.152, top - 0.085, "dark")
            if (s > 0) == (number == 1):  # a load on its way over
                wire(p, hook, hook - (0, 0, 0.10), 0.014, "dark")
                pallet(p, hook[0], y, hook[2] - 0.34, 1, sling=hook - (0, 0, 0.09))
            else:
                wire(p, hook, hook - (0, 0, 0.20), 0.014, "dark")
                p.box(hook[0] - 0.014, y - 0.014, hook[0] + 0.014, y + 0.014, hook[2] - 0.25, hook[2] - 0.195, "crane")
    if near:
        x = 0.06 * (-1) ** number
        block(p, y - 0.095, y + 0.095, 0.20, d + 0.165, d + 0.325, 0.215, -0.012, 0, "bridge", "steel", x)  # winchmen's cabin
        p.box(x - 0.118, y - 0.118, x + 0.118, y + 0.108, d + 0.322, d + 0.336, "steel", "deck")
    elif mid:
        p.box(-0.10, y - 0.095, 0.10, y + 0.095, d + 0.165, d + 0.33, "bridge", "deck")


def winch(p, x, y, z):
    """Drum with wire between two cheeks."""
    drum(p, (x - 0.046, y + 0.02, z + 0.050), (x + 0.046, y + 0.02, z + 0.050), 0.040, "net", "dark", 6)
    for u in (-0.048, 0.048):
        thin(p, [(x + u, y - 0.025, z - 0.004), (x + u, y + 0.065, z - 0.004), (x + u, y + 0.050, z + 0.105), (x + u, y - 0.010, z + 0.105)], "gun")


# Cargo deck

def pallet(p, x, y, z, kind, turn=0, sling=None):
    """Loaded pallet: crates, a load under a net, drums of paint, canisters, sacks."""
    p.at(x, y, z, turn)
    p.box(-0.072, -0.060, 0.072, 0.060, 0, 0.014, "teak")
    if kind == 0:
        p.box(-0.066, -0.054, 0.066, 0.054, 0.013, 0.070, "teak")
        p.box(-0.058, -0.050, 0.010, 0.046, 0.069, 0.115, "teak")
    elif kind == 1:
        block(p, -0.054, 0.054, 0.130, 0.013, 0.108, 0.110, 0.008, 0.008, "net", "net")
    elif kind == 2:
        for a, b in ((-0.036, -0.028), (0.036, -0.028), (-0.036, 0.028), (0.036, 0.028)):
            p.cylinder(a, b, 0.013, 0.085, 0.027, 0.027, 5, ("steel", "orange")[a * b > 0], 0.1, cap="dark")
    elif kind == 3:
        p.box(-0.062, -0.050, 0.062, 0.050, 0.013, 0.085, "canister", "canister")
    else:
        block(p, -0.056, 0.056, 0.136, 0.013, 0.095, 0.124, 0.006, 0.006, "raft", "raft")
    p.at()
    if sling is not None:
        for a in (-0.055, 0.055):
            for b in (-0.045, 0.045):
                wire(p, (x + a, y + b, z + 0.10), sling, 0.012, "dark")


def fork_lift(p, x, y, z, turn, load=None):
    """Fork lift truck, forks to local -y."""
    p.at(x, y, z, turn)
    for v in (-0.045, 0.050):
        p.box(-0.040, v - 0.019, 0.040, v + 0.019, 0, 0.038, "dark")
    p.box(-0.034, -0.066, 0.034, 0.080, 0.020, 0.052, "crane")
    p.box(-0.030, 0.010, 0.030, 0.082, 0.050, 0.080, "crane", "dark")
    for u in (-0.028, 0.028):
        thin(p, [(u, -0.082, 0.008), (u, -0.068, 0.008), (u, -0.068, 0.150), (u, -0.082, 0.150)], "steel")
        thin(p, [(u, 0.034, 0.075), (u, 0.048, 0.075), (u, 0.026, 0.128), (u, 0.012, 0.128)], "steel")
        p.panel([(u - 0.009, -0.155, 0.022), (u + 0.009, -0.155, 0.022), (u + 0.009, -0.070, 0.022), (u - 0.009, -0.070, 0.022)], "steel")
    p.box(-0.036, -0.066, 0.036, 0.026, 0.126, 0.135, "crane", "dark")
    p.at()
    if load is not None:
        a = math.radians(turn)
        pallet(p, x + 0.142 * math.sin(a), y - 0.142 * math.cos(a), z + 0.022, load, turn + 90)


def missile_cases(p, level, x, y, z, long=0.56):
    """Long containers of missiles, stacked three, then two."""
    rows = [(k * 0.112 - 0.112, 0) for k in range(3)] + [(k * 0.112 - 0.056, 1) for k in range(2)]
    if level:
        return p.box(x - 0.165, y - long / 2, x + 0.165, y + long / 2, z - 0.005, z + (0.19 if level == 1 else 0.13), "house_plain", "raft")
    p.box(x - 0.168, y - 0.20, x + 0.168, y + 0.20, z - 0.005, z + 0.020, "teak")
    for u, up in rows:
        h = z + 0.019 + up * 0.098
        p.box(x + u - 0.050, y - long / 2, x + u + 0.050, y + long / 2, h, h + 0.092, "white" if up else "gun", "canister")
        p.box(x + u - 0.053, y - long / 2 + 0.05, x + u + 0.053, y - long / 2 + 0.075, h + 0.002, h + 0.0965, "yellow")


def stores_crane(p, level, x, y, z, turn, long=0.62):
    """Slewing crane between the goalposts, its lattice jib to local +y."""
    p.at(x, y, z, turn)
    n, tip = (8, 6, 4)[level], np.array((0, long, 0.70))
    p.cylinder(0, 0, -0.005, 0.36, 0.062, 0.052, n, "house_plain", 0.3, cap="steel")
    if level == 2:
        p.bar((0, -0.05, 0.42), tip, 0.09, "steel", 0.12, caps=True)
        return p.at()
    if level == 0:
        p.cylinder(0, 0, 0.355, 0.375, 0.078, 0.078, 8, "steel", 0.3, cap="dark")
    p.box(-0.070, -0.115, 0.070, 0.055, 0.372, 0.500, "crane", "steel")
    p.bar((0, 0.02, 0.475), tip, 0.060, "lattice", 0.060, width_b=0.036, caps=True)
    if level == 0:
        p.box(0.069, -0.030, 0.118, 0.060, 0.385, 0.505, "crane", "steel")  # driver's cab
        p.panel([(0.073, 0.0615, 0.43), (0.114, 0.0615, 0.43), (0.114, 0.0615, 0.49), (0.073, 0.0615, 0.49)][::-1], "glass")
        p.panel([(0.1195, -0.022, 0.43), (0.1195, 0.052, 0.43), (0.1195, 0.052, 0.49), (0.1195, -0.022, 0.49)], "glass")
        for s in (-1, 1):
            p.bar((s * 0.045, -0.02, 0.495), (s * 0.010, -0.06, 0.690), 0.020, "crane")
            wire(p, (s * 0.012, -0.06, 0.685), tip + (s * 0.012, -0.02, 0.022), 0.012, "dark")
        p.bar((-0.022, -0.06, 0.690), (0.022, -0.06, 0.690), 0.030, "dark", caps=True)
        wire(p, (0, -0.062, 0.690), (0, -0.108, 0.500), 0.016, "dark")
        wire(p, tip + (0, -0.012, -0.01), tip + (0, -0.012, -0.24), 0.013, "dark")
        p.box(-0.018, tip[1] - 0.030, 0.018, tip[1] + 0.006, tip[2] - 0.285, tip[2] - 0.235, "hazard", "steel")
    p.at()


def cargo_deck(p, level, d):
    """Oil mains, tank hatches, cranes, stores and trucks between the goalposts."""
    near = level == 0
    missile_cases(p, level, 0, 0.0, d)
    for y, turn in ((-0.975, -5), (0.975, 186)):
        stores_crane(p, level, 0.0, y, d, turn, 0.58)
    if level == 2:
        for y in (-1.70, 1.72):
            p.box(-0.22, y - 0.12, 0.22, y + 0.12, d - 0.005, d + 0.11, "net")
        return
    for s in (-1, 1):
        for x, w, strip in ((0.265, 0.046, "white"), (0.318, 0.036, "steel")) if near else ((0.29, 0.08, "steel"),):  # mains
            p.bar((s * x, FORE - 0.01, d + 0.050), (s * x, POOP + 0.01, d + 0.050), w, strip)
    if not near:
        for y in (-1.72, -0.80, 0.80, 1.74):
            for s in (-1, 1):
                p.box(s * 0.15 - 0.09, y - 0.07, s * 0.15 + 0.09, y + 0.07, d - 0.005, d + 0.11, "teak" if s * y > 0 else "net")
        for s in (-1, 1):
            p.box(s * 0.58 - 0.05, -0.12, s * 0.58 + 0.05, 0.12, d - 0.005, d + 0.10, "raft")
        return
    for x, y, kind, turn in ((-0.13, -1.79, 0, 2), (-0.15, -1.17, 2, 90), (-0.16, -0.76, 3, 0), (-0.16, 0.76, 1, 4),
                             (0.155, 0.75, 0, 90), (-0.13, 1.73, 1, -4),
                             (0.60, -0.88, 0, 90), (-0.60, -0.74, 3, 90), (0.60, 1.05, 4, 90)):
        pallet(p, x, y, d - 0.002, kind, turn)
    fork_lift(p, 0.58, -0.06, d, 8, 1)
    fork_lift(p, -0.59, 0.16, d, 176, 0)
    for s in (-1, 1):
        for y in (-1.14, -0.22, 0.80):  # hatches of the oil tanks
            p.cylinder(s * 0.45, y, d - 0.005, d + 0.050, 0.046, 0.046, 7, "steel", 0.2)
            p.cylinder(s * 0.45, y, d + 0.050, d + 0.064, 0.046, 0.030, 7, "red", 0.1, cap="house_plain")
        for y in (-1.02, 1.00):  # valves
            p.box(s * 0.265 - 0.032, y - 0.030, s * 0.265 + 0.032, y + 0.030, d + 0.020, d + 0.082, "steel")
            p.cylinder(s * 0.265, y, d + 0.080, d + 0.112, 0.014, 0.030, 6, "red", 0.1, cap="red")
        for y, _ in STATIONS:  # standing places marked on the deck
            for v in (-0.20, 0.20):
                line(p, (s * 0.45, y + v), (s * 0.67, y + v), d + 0.008, 0.018, "yellow")
        line(p, (s * 0.665, FORE + 0.28), (s * 0.665, POOP - 0.28), d + 0.007, 0.014, "yellow")


# Houses

def bridge_house(p, level, f):
    """Tall square block on the forecastle with wings over the full breadth and a lattice mast behind the wheelhouse."""
    near, mid, lip = level == 0, level < 2, 0.028 if level < 2 else 0
    l1, l2, l3 = f + 0.235, f + 0.445, f + 0.655
    first = storey(p, mirrored_ring((0.50, -3.00), (0.58, -2.90), (0.58, -2.05)), f - 0.02, l1, lip=lip)
    second = storey(p, mirrored_ring((0.47, -2.93), (0.54, -2.85), (0.54, -2.18)), l1, l2, lip=lip)
    wheel = storey(p, mirrored_ring((0.50, -2.94), (0.50, -2.48)), l2, l3, "bridge", lip, -0.02 if mid else 0, dense=1.15)
    top = f + 1.10
    if not mid:
        p.bar((0, -2.34, l2 - 0.01), (0, -2.34, top), 0.13, "lattice", width_b=0.09)
        return p.box(-0.20, -2.37, 0.20, -2.31, top - 0.01, top + 0.14, "lattice", "steel")
    storey(p, corners(-2.485, -2.22, 0.52, 0.03, 0), l2 - 0.005, l3 - 0.045, "house_plain", 0)
    for s in (-1, 1):
        wing = [(s * x, y) for x, y in ((0.48, -2.90), (0.72, -2.90), (0.745, -2.87), (0.745, -2.62), (0.72, -2.58), (0.48, -2.58))][::s]
        slab(p, wing, l2 - 0.026, l2 + 0.004, "deck", "steel")
        shield(p, wing, l2 + 0.004, 0.085, (5, 4) if s > 0 else (5, 0))
    lattice_mast(p, level, 0, -2.34, l3 - 0.05, top, 0.20, 0.11, 3)
    search_radar(p, level, 0, -2.34, top + 0.002, 0.44, 0.125, 24)
    if not near:
        return
    yard(p, -2.34, top - 0.16, 0.36)
    p.bar((0, -2.38, top - 0.27), (0, -2.52, top - 0.27), 0.055, "steel", 0.018, caps=True)  # surface search radar on its bracket
    p.bar((-0.13, -2.50, top - 0.225), (0.13, -2.48, top - 0.225), 0.030, "white", 0.045, caps=True)
    p.bar((0, -2.49, top - 0.265), (0, -2.49, top - 0.24), 0.030, "dark")
    railing(p, [(*q, l3) for q in grow(wheel, -0.012)], 0.06, 0.5, 1, True)
    p.bar((0, -2.80, l3 - 0.005), (0, -2.80, l3 + 0.085), 0.032, "steel", caps=True)  # compass
    railing(p, [(-0.52, -2.20, l2), (0.52, -2.20, l2)], 0.075, 0.5)
    ring = grow(first, -0.012)
    railing(p, [(*q, l1) for q in ring[2:5]], 0.075, 0.45)
    railing(p, [(*q, l1) for q in ring[5:] + ring[:1]], 0.075, 0.45)
    for s in (-1, 1):
        whip(p, s * 0.42, -2.55, l3, 0.48, (s * 0.10, 0.05))
        wire(p, (s * 0.34, -2.34, top - 0.165), (s * 0.40, -2.30, l2 + 0.01), 0.012, "dark")  # signal halyards
        wire(p, (s * 0.26, -2.34, top - 0.165), (s * 0.30, -2.24, l2 + 0.01), 0.012, "dark")
        p.box(s * 0.38 - 0.06, -2.42, s * 0.38 + 0.06, -2.34, l2 - 0.004, l2 + 0.08, "net", "raft")  # flag lockers
        p.cylinder(s * 0.69, -2.74, l2, l2 + 0.10, 0.014, 0.014, 5, "steel", 0.1)  # signal lamps
        drum(p, (s * 0.69, -2.705, l2 + 0.125), (s * 0.69, -2.775, l2 + 0.125), 0.034, "steel", "lamp", 7)
        for y in (-2.86, -2.62):
            wire(p, (s * 0.70, y, l2 - 0.022), (s * 0.535, y, l1 + 0.07), 0.024)
        rafts_on(p, s * 0.58, -2.46, f + 0.06, s, 2)
        ladder(p, (s * 0.44, -1.88, f + 0.015), (s * 0.44, -2.025, l1), 0.06)
        ladder(p, (s * 0.22, -2.05, l1), (s * 0.22, -2.165, l2), 0.06)
    dome(p, 0, 0.32, -2.62, l3 - 0.004, 0.062)



def after_house(p, level, g):
    """Quarters with boats and funnel, then the hangar, open to the helicopter deck."""
    near, mid, lip = level == 0, level < 2, 0.028 if level < 2 else 0
    l1, l2, hang = g + 0.22, g + 0.42, g + 0.37
    y0, y1, w = 3.04, 3.76, 0.58
    storey(p, mirrored_ring((0.53, 2.08), (0.59, 2.15), (0.59, y0 + 0.02)), g - 0.01, l1, lip=lip)
    second = storey(p, corners(2.24, 2.98, 0.70, 0.05, 0) if mid else mirrored_ring((0.35, 2.24), (0.35, 2.98)), l1, l2, lip=lip)
    piped_funnel(p, level, 2.62, 0.36, 0.54, l2 - 0.005, 1.69, 0.07)
    # Hangar: side walls, roof, after wall with two openings
    for s in (-1, 1):
        mirrored(p, s, [(w, y0, g - 0.01), (w, y1, g - 0.01), (w, y1, hang), (w, y0, hang)], "house")
    p.wall_of((-w, y0), (w, y0), l1 - 0.03, hang, "house_plain")
    roof = [(-w - lip, y0 - lip), (w + lip, y0 - lip), (w + lip, y1 + lip), (-w - lip, y1 + lip)]
    if mid:
        slab(p, roof, hang - 0.018, hang + 0.006, "deck", "steel")
    else:
        slab_top(p, roof, hang, "deck")
    lintel = g + 0.295
    if not mid:
        p.panel([(w, y1, g), (-w, y1, g), (-w, y1, hang), (w, y1, hang)], "dark")
    else:
        for a, b, z0, z1 in ((w, 0.50, g, hang), (0.035, -0.035, g, lintel), (-0.50, -w, g, hang), (0.50, -0.50, lintel, hang)):
            p.panel([(a, y1, z0), (b, y1, z0), (b, y1, z1), (a, y1, z1)], "house_plain")
        # port bay shut, starboard bay open
        for k in range(5 if near else 1):
            a, b = (g + (lintel - g) * v / (5 if near else 1) for v in (k, k + 1))
            p.panel([(0.50, y1 - 0.020, a), (0.035, y1 - 0.020, a), (0.035, y1 - 0.020, b), (0.50, y1 - 0.020, b)], "composite")
        x0, x1, back = -0.50, -0.035, 3.12
        p.panel([(x1, back, g), (x0, back, g), (x0, back, lintel), (x1, back, lintel)], "house_plain")
        p.panel([(x0, y1, g + 0.004), (x0, back, g + 0.004), (x1, back, g + 0.004), (x1, y1, g + 0.004)][::-1], "nonskid")
        p.panel([(x0, back, g), (x0, y1, g), (x0, y1, lintel), (x0, back, lintel)], "house_plain")
        p.panel([(x1, y1, g), (x1, back, g), (x1, back, lintel), (x1, y1, lintel)], "house_plain")
        p.panel([(x0, back, lintel), (x0, y1, lintel), (x1, y1, lintel), (x1, back, lintel)], "dark")
        deck_helicopter(p, 1, (x0 + x1) / 2, 3.40, g + 0.005, 180, folded=True, size=0.62)
        for s in (-1, 1):
            point_gun(p, level, s * 0.47, 3.58, hang + 0.005, 180 - s * 25)
            tub(p, level, s * 0.44, 2.17, l1 + 0.05, 0.115, 0, 0.07)
            p.cylinder(s * 0.44, 2.17, l1 - 0.005, l1 + 0.052, 0.085, 0.085, (8, 6)[level], "house_plain", 0.2)
            pair_gun(p, level, s * 0.44, 2.17, l1 + 0.05 + 0.012 * near, s * 40)
        block(p, 3.44, 3.70, 0.24, hang, hang + 0.13, 0.22, 0.01, -0.015, ("house_plain", "bridge", "bridge", "bridge"), "deck")  # flying control
    for s in (-1, 1) if mid else ():
        if near:
            davits(p, s * 0.485, 2.66, l1, s, 0.50, 0.26)
        else:
            launch(p, s * 0.545, 2.66, l1 + 0.05, 0.50, 0.125)
    if not near:
        return
    for a, b in (((0.505, g), (0.505, lintel)), ((0.505, lintel + 0.008), (-0.505, lintel + 0.008)), ((0.0, g), (0.0, lintel)), ((-0.505, g), (-0.505, lintel))):  # door frames
        p.bar((a[0], y1 + 0.004, a[1]), (b[0], y1 + 0.004, b[1]), 0.024, "hazard")
    for x in (-0.27, 0.27):
        p.box(x - 0.05, y1, x + 0.05, y1 + 0.028, lintel + 0.028, lintel + 0.052, "lamp", "steel")
    railing(p, [(0.55, y0, hang + 0.006), (-0.55, y0, hang + 0.006)], 0.07, 0.5, 1)
    for s in (-1, 1):
        railing(p, [(s * 0.605, y, l1) for y in (2.94, 2.32)], 0.07, 0.35)
        railing(p, [(s * 0.595, y, hang + 0.006) for y in (3.03, 3.42)], 0.07, 0.4, 1)
        ladder(p, (s * 0.30, 1.86, WELL - SUNK), (s * 0.30, 2.0, g), 0.06)
        ladder(p, (s * 0.24, 1.985, g), (s * 0.24, 2.075, l1), 0.06)
        ladder(p, (s * 0.20, 2.13, l1), (s * 0.20, 2.235, l2), 0.06)
        rafts_on(p, s * 0.59, 2.46, g + 0.05, s, 2)
    whip(p, 0.53, 3.74, hang, 0.55, (0.10, 0.08))
    # Loads made up for the helicopter
    for x, y, kind in ((0.50, 3.92, 1), (-0.50, 4.10, 4)):
        pallet(p, x, y, g + 0.020, kind, 90)


def piped_funnel(p, level, y, w, long, z0, z1, rake):
    """Oval funnel closed by a grating, with air intakes and steam pipes up its after side."""
    round_funnel(p, max(level, 1), y, w, long, z0, z1, rake)
    if level:
        return
    for k in (-1, 0, 1):
        v, u = y + rake + k * long * 0.23, w * 0.45 * math.sqrt(1 - (k * 0.46) ** 2)
        p.bar((-u, v, z1 - 0.004), (u, v, z1 - 0.004), 0.018, "steel")
    for x, up in ((-0.055, 0.05), (0.0, 0.09), (0.055, 0.03)):
        p.bar((x, y + long * 0.52, z0), (x, y + long * 0.53 + rake, z1 + up), 0.034, "steel", caps=True)
    for s in (-1, 1):
        a, b = sorted((s * w * 0.40, s * (w * 0.5 + 0.012)))
        p.box(a, y - 0.09, b, y + 0.11, z0 + 0.06, z0 + 0.19, "grille", "steel")


# Small gear

def forecastle(p, d):
    """Ground tackle, breakwater, bollards and stores hatch."""
    def on_deck(y):
        return d + p.rise(y)
    for s in (-1, 1):
        flip = np.array((s, 1, 1))
        for a, b, w, v in (((-4.36, 0.84), (-4.36, 0.60), 0.034, 0.034), ((-4.44, 0.59), (-4.28, 0.59), 0.040, 0.040), ((-4.44, 0.59), (-4.46, 0.73), 0.040, 0.018), ((-4.28, 0.59), (-4.26, 0.73), 0.040, 0.018)):  # anchor
            p.bar(on_side(*a, 0.016) * flip, on_side(*b, 0.016) * flip, w, "dark", width_b=v)
        h = on_deck(-4.48)
        drum(p, (s * 0.050, -4.48, h + 0.062), (s * 0.155, -4.48, h + 0.062), 0.054, "dark", n=8)  # windlass and chain
        p.bar((s * 0.10, -4.525, h + 0.035), (s * 0.060, -4.74, on_deck(-4.74) + 0.010), 0.030, "mast", 0.020)
        p.cylinder(s * 0.060, -4.75, on_deck(-4.75) - 0.015, on_deck(-4.75) + 0.024, 0.036, 0.032, 7, "steel", 0.1, cap="dark")
        a, b = on_deck(-4.30) - 0.02, on_deck(-4.17) - 0.02  # breakwater
        thin(p, [(0, -4.30, a), (s * 0.40, -4.17, b), (s * 0.40, -4.195, b + 0.085), (0, -4.335, a + 0.10)], "house_plain")
        bollards(p, s * 0.30, -4.44, on_deck(-4.44))
    h = on_deck(-3.12)
    p.box(-0.13, -3.22, 0.13, -3.05, h - 0.02, h + 0.035, "steel", "house_plain")
    h = on_deck(-4.48)
    p.box(-0.050, -4.54, 0.050, -4.40, h - 0.03, h + 0.11, "house_plain", "steel")
    h = on_deck(-4.90)
    p.bar((0, -4.90, h - 0.01), (0, -4.96, h + 0.26), 0.019, "steel", width_b=0.013)  # jackstaff


def rails(p, d, g):
    well, x = d + SUNK, WIDE / 2 - 0.014
    for s in (-1, 1):
        railing(p, [(s * (q[0] - 0.014), q[1], q[2] - 0.004) for q in p.edges[2][:-1:2]], 0.085, 0.42)
        for a, b in ((-1.24, -0.71), (-0.27, 0.27), (0.71, 1.24)):
            railing(p, [(s * x, a, well - 0.004), (s * x, b, well - 0.004)], 0.085, 0.42)
            q = s * x
            thin(p, [(q, b - 0.007, well - 0.004), (q, b + 0.007, well - 0.004), (q, b + 0.007, well + 0.082), (q, b - 0.007, well + 0.082)], "steel")
        railing(p, [(s * x, y, g - 0.004) for y in (POOP + 0.01, 3.72)], 0.085, 0.42)
        railing(p, [(s * x, POOP + 0.012, g - 0.002), (s * 0.34, POOP + 0.012, g - 0.002)], 0.085, 0.4)
        railing(p, [(s * x, FORE - 0.012, d + p.rise(FORE)), (s * 0.50, FORE - 0.012, d + p.rise(FORE))], 0.085, 0.4)
    railing(p, [(-0.38, FORE - 0.012, d + p.rise(FORE)), (0.38, FORE - 0.012, d + p.rise(FORE))], 0.085, 0.4)
    railing(p, [(-0.54, 5.06, g), (0.54, 5.06, g)], 0.075, 0.36, 1)
