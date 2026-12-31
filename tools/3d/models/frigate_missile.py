"""The model frigate_missile, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *
from models.carrier_super import corners, deck_helicopter
from models.destroyer_missile import chaff_launcher, guidance_dish, mirrored_ring, raft_drums, rocket_box, tilted, triple_tubes, whip
from models.destroyer_modern import closed_mast, cut_wall, landing_pad, leaning_house, louvres, plate, recess, roller_door, side_nets

STERN, STEM, WIDE, BOOT, SUNK = 4.20, -4.42, 0.92, 0.07, 0.035
DECK, BREAK, SLOPE, RAIL, WELL = 0.46, 3.52, 3.66, 0.345, 0.235  # forecastle deck to BREAK, then the sonar well at WELL inside sides of height RAIL
# y, share of the full breadth on deck and on the water
RIBS = ((STERN, 0.74, 0.58), (3.92, 0.785, 0.645), (SLOPE, 0.815, 0.69), (BREAK, 0.835, 0.72), (3.0, 0.89, 0.81), (2.3, 0.95, 0.92), (1.4, 0.99, 0.985), (0.5, 1, 1),
        (-0.6, 1, 0.96), (-1.35, 0.975, 0.85), (-1.95, 0.93, 0.70), (-2.45, 0.86, 0.54), (-2.95, 0.755, 0.38), (-3.38, 0.625, 0.25), (-3.73, 0.475, 0.15),
        (-4.02, 0.31, 0.078), (-4.26, 0.145, 0.03), (STEM, 0.025, 0.012))
LINES = (RIBS, tuple(RIBS[i] for i in range(18) if i not in (1, 5, 7, 12)), tuple(RIBS[i] for i in (0, 2, 3, 6, 8, 10, 12, 14, 16, 17)))
# Rows of plating: share of the height, of the overhang at stern and stem, of the flare at stern and bow
PLATES = ((0, 0, 0, 0, 0), (0.36, 0.55, 0.20, 0.30, 0.09), (0.72, 0.85, 0.52, 0.72, 0.38), (1, 1, 1, 1, 1))
AIR = 1.46  # platform of the air search radar


def build(sheet, level):
    """Anti-submarine escort, about 1970: long forecastle deck, egg-shaped radome over a glazed bridge, plated mast, one slab funnel, hangar, sonar well."""
    p = docks.Part(sheet)
    near, mid = level == 0, level < 2
    d = well_hull(p, level)
    l1, l2, l3, aft = d + 0.20, d + 0.39, d + 0.575, d + 0.42
    lip = 0.022 if mid else 0

    # Deckhouse, bridge with windows that lean outwards, wings
    storey(p, mirrored_ring((0.23, -1.76), (0.33, -1.64), (0.33, 1.02)), d - 0.02 * (level == 2), l1, lip=lip)
    storey(p, mirrored_ring((0.21, -1.16), (0.30, -1.07), (0.30, -0.40)), l1, l2, lip=0)
    bridge = mirrored_ring((0.17, -1.24), (0.31, -1.12), (0.31, -0.62))
    if mid:
        slab(p, grow(bridge, 0.018), l2 - 0.012, l2 + 0.008, "deck", "steel")
    roof = storey(p, bridge, l2 + 0.008 * mid, l3, "bridge", lip, -0.022 if mid else 0, dense=1.3)
    if mid:
        for s in (-1, 1):
            wing = [(s * 0.29, -0.98), (s * 0.41, -0.98), (s * 0.45, -0.94), (s * 0.45, -0.76), (s * 0.41, -0.72), (s * 0.29, -0.72)][::s]
            slab(p, wing, l2 - 0.022, l2 + 0.004, "deck", "steel")
            shield(p, wing, l2 + 0.004, 0.085, (5,))
    egg(p, level, -0.90, l3 - 0.004, 0.150)

    # Mast, funnel
    head = closed_mast(p, level, 0, -0.17, l1 - 0.005, AIR, (0.30, 0.34), (0.095, 0.105), 0.03)
    masthead(p, level, head, near)
    slab_funnel(p, level, 0.62, 0.36, 0.64, l1 - 0.005, 1.235)
    rocket_box(p, level, 0, -1.47, l1, 0)

    # Hangar
    outline = [(-0.33, 1.02), (0.33, 1.02), (0.31, 1.12), (0.31, 2.26), (-0.31, 2.26), (-0.31, 1.12)] if mid else [(-0.32, 1.02), (0.32, 1.02), (0.32, 2.26), (-0.32, 2.26)]
    door = 3 if mid else -1
    _, walls = leaning_house(p, outline, d - 0.02 * (level == 2), aft, 0.012, skip=(door,))
    if mid:
        hole = (-0.225, 0.225, 0.012, 0.325)
        cut_wall(p, walls[door], [hole])
        recess(p, walls[door], hole, 0.55, back="house" if near else "dark")
        roller_door(p, level, walls[door], hole, 0.30, 9)
    else:
        p.panel([(0.225, 2.262, d), (-0.225, 2.262, d), (-0.225, 2.256, d + 0.31), (0.225, 2.256, d + 0.31)], "dark")
    short_launcher(p, level, 0, 1.98, aft, 180)
    guidance_dish(p, level, 0, 1.30, director_foot(p, level, 1.30, aft), 0.082, 180, 10)

    # Decks
    if mid:
        for y, r, high in ((-3.05, 0.158, 0.045), (-2.10, 0.172, 0.008)):  # rings under gun and launcher
            h = d + p.rise(y)
            p.cylinder(0, y, h - 0.03, h + high, r, r, (14, 8)[level], "steel", 0.4, cap="deck")
        landing_pad(p, level, 2.34, 3.44, 0.385, 0.345, d, 2.92, 0.27)
        for s in (-1, 1):
            triple_tubes(p, level, s * 0.380, 1.56, d, s * 2)
            if not near:
                p.box(s * 0.380 - 0.035, 1.44, s * 0.380 + 0.035, 1.68, d - 0.005, d + 0.045, "dark")
            if near:
                davits(p, s * 0.315, 0.12, l1, s, 0.52, 0.25)
            else:
                launch(p, s * 0.375, 0.12, l1 + 0.07, 0.52, 0.13)
                p.box(s * 0.325 - 0.025, -0.02, s * 0.325 + 0.025, 0.26, l1 - 0.005, l1 + 0.075, "steel")
    if mid:
        deck_helicopter(p, level, 0, 2.86, d + (0.018 if near else 0.006), 0, True, 0.74)
    else:
        block(p, 2.58, 3.02, 0.13, d - 0.01, d + 0.155, 0.08, 0.10, 0.04, "house_plain", "steel")
        p.box(-0.02, 3.00, 0.02, 3.28, d + 0.06, d + 0.12, "house_plain")
    sonar(p, level)
    if near:
        roof_gear(p, l1, l2, l3, aft, roof)
        wall_gear(p, walls, d)
        deck_gear(p, d, l1)
    elif mid:
        h = d + p.rise(-3.60)
        block(p, -3.66, -3.57, 0.40, h - 0.03, h + 0.07, side="house_plain", top="steel")
        for s in (-1, 1):
            dome(p, 1, s * 0.215, 1.62, aft - 0.004, 0.055)
            p.box(s * 0.285 - 0.03, 0.42, s * 0.285 + 0.03, 0.88, l1 - 0.005, l1 + 0.07, "raft")
    return p, {"gun_fore": (0, -3.05, d + 0.045), "missile_fore": (0, -2.10, d + 0.008)}


# Hull

def sheer(y):
    """Height of the forecastle deck's edge."""
    s = (STERN - y) / (STERN - STEM)
    return DECK + 0.24 * max(0, (s - 0.5) / 0.5) ** 1.7


def well_hull(p, level):
    """Hull with a flush forecastle deck to BREAK and an open well for the sonar behind it. Sets p.rise, p.edge and
    p.side(y, share of height, out), a point on the port side; returns the height of the forecastle deck."""
    uv, lines, rows = p.sheet.uv, LINES[level], PLATES if level < 2 else PLATES[::3]

    def edge(y):
        return sheer(y) if y <= BREAK else float(np.interp(y, (BREAK, SLOPE), (DECK, RAIL)))

    def spot(rib, row):
        (y, top, water), (k, back, front, flat, bow) = rib, row
        s = (STERN - y) / (STERN - STEM)
        flare = flat + (bow - flat) * min(max((s - 0.45) / 0.25, 0), 1)
        v = y - 0.06 * (1 - back) * max(0, 1 - s / 0.3) + 0.44 * (1 - front) * max(0, 2 * s - 1)
        return np.array((WIDE / 2 * (water + (top - water) * flare), v, BOOT + (edge(y) - BOOT) * k))

    def side(y, share, out=0.0):
        row = [float(np.interp(share, [r[0] for r in PLATES], [r[i] for r in PLATES])) for i in range(5)]
        line = [spot([float(np.interp(-v, [-r[0] for r in RIBS], [r[i] for r in RIBS])) for i in range(3)], row) for v in np.linspace(STERN, STEM, 120)]
        x, z = (float(np.interp(-y, [-q[1] for q in line], [q[i] for q in line])) for i in (0, 2))
        return np.array((x + out, y, z))
    p.side = side

    def skin(quad, marks, row):
        flat = abs(quad[0][1] - quad[1][1]) < 1e-6
        p.face(quad, [uv("side" if row > 1 else "boot", -(q[1] + q[0] * flat) * 0.1226, v if row != 1 or v == 0.5 else 0) for q, v in zip(quad, marks)])

    def both(quad, strip):
        p.panel(quad, strip)
        p.panel([(-x, y, z) for x, y, z in (quad[i] for i in (1, 0, 3, 2))], strip)
    ribs = []
    for rib in lines:
        q = [spot(rib, row) for row in rows]
        x, y, _ = q[0]
        ribs.append(([np.array((0, y * 0.985, -0.06 - 0.30 * x / 0.46 * 0.8)), np.array((x * 0.95, y * 0.985, -0.06))] + q,
                     [1, 0.5] + [1 - (v[2] - BOOT) / (sheer(rib[0]) - BOOT) for v in q]))
    p.edge = [tuple(q[-1]) for q, _ in ribs]
    p.rise = lambda y: float(np.interp(-y, [-q[1] for q in p.edge], [q[2] for q in p.edge])) - DECK

    for (a, m), (b, n) in zip(ribs, ribs[1:]):  # b lies nearer the bow
        for i in range(len(a) - 1):
            quad, marks = [b[i], a[i], a[i + 1], b[i + 1]], [n[i], m[i], m[i + 1], n[i + 1]]
            skin(quad, marks, i)
            skin([quad[j] * (-1, 1, 1) for j in (1, 0, 3, 2)], [marks[j] for j in (1, 0, 3, 2)], i)
        ends = []
        for x, y, z in (b[-1], a[-1]):
            if a[-1][1] > BREAK + 0.01:  # well: rim, floor, lining
                floor = float(side(y, (WELL - BOOT) / (z - BOOT))[0])
                ends.append(((x, y, z), (x - 0.02, y, z), (min(floor, x) - 0.022, y, WELL)))
            else:
                ends.append(((x, y, z), (max(x - 0.055, 0.004), y, z - SUNK * min(1, (y - STEM) / 0.7))))
        both([ends[0][0], ends[1][0], ends[1][1], ends[0][1]], "steel")
        if len(ends[0]) > 2:
            both([ends[1][2], ends[0][2], ends[0][1], ends[1][1]], "house_plain")
        (ib, yb, zb), (ia, ya, za) = ends[0][-1], ends[1][-1]
        p.face([(-ib, yb, zb), (ib, yb, zb), (ia, ya, za), (-ia, ya, za)], [uv("deck", y * 0.056, 0.5 + x / WIDE * 0.98) for x, y in ((-ib, yb), (ib, yb), (ia, ya), (-ia, ya))])
        if yb == BREAK:  # wall below the end of the forecastle deck
            u, w = ends[0][1][0], ends[0][2][0]
            ring = [(w, WELL), (-w, WELL), (0.03 - b[-1][0], DECK - SUNK), (b[-1][0] - 0.03, DECK - SUNK)]
            p.face([(x, BREAK, z) for x, z in ring], [uv("house", 0.445 - x * 0.35, (DECK - SUNK - z) / (DECK - SUNK - WELL)) for x, z in ring])
        if ya == STERN:  # inside of the transom
            w, u = ends[1][2][0], ends[1][1][0]
            p.panel([(-w, STERN - 0.02, WELL), (w, STERN - 0.02, WELL), (u, STERN - 0.02, RAIL), (-u, STERN - 0.02, RAIL)], "house_plain")
            p.panel([(-u, STERN - 0.02, RAIL), (u, STERN - 0.02, RAIL), (u, STERN, RAIL), (-u, STERN, RAIL)], "steel")
    for (q, m), order in ((ribs[0], (0, 1, 2, 3)), (ribs[-1], (1, 0, 3, 2))):  # transom and stem
        for i in range(1, len(q) - 1):
            ring, marks = [q[i], q[i] * (-1, 1, 1), q[i + 1] * (-1, 1, 1), q[i + 1]], [m[i], m[i], m[i + 1], m[i + 1]]
            skin([ring[j] for j in order], [marks[j] for j in order], i)
    return DECK - SUNK


# Pieces

def egg(p, level, y, z, r):
    """Egg-shaped radome of a combined search and gunnery radar on its drum."""
    n = (12, 9, 6)[level]
    p.cylinder(0, y, z, z + 0.055, r * 0.86, r * 0.74, n, "house_plain", 0.5, cap="steel")
    shape = ((0.66, 0), (0.88, 0.32), (1.0, 0.78), (0.97, 1.22), (0.80, 1.70), (0.48, 2.08), (0, 2.28))
    shape = [shape[i] for i in ((0, 1, 2, 3, 4, 5, 6), (0, 1, 2, 3, 4, 5, 6), (0, 2, 4, 5, 6))[level]]
    rings = [[(r * f * math.cos(t), y + r * f * math.sin(t), z + 0.05 + r * h) for t in (2 * math.pi * k / n for k in range(n))] for f, h in shape[:-1]]
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        loft(p, a, b, "white", (0.9 - 0.13 * i, 0.77 - 0.13 * i))
    tip = (0, y, z + 0.05 + r * shape[-1][1])
    for a, b in zip(rings[-1], rings[-1][1:] + rings[-1][:1]):
        p.face([a, b, tip], [p.sheet.uv("white", 0.1 * q[0], 0.15) for q in (a, b, tip)])


def oval_radar(p, level, y, z, wide, high, turn):
    """Air search radar on z: dished oval mesh reflector, its horn held in front on a boom, balance weights behind."""
    p.at(0, y, z, turn)
    n, uv, mid = (8, 5, 3)[level], p.sheet.uv, 0.055 + high / 2
    turns = [math.pi * k / n for k in range(n + 1)]
    columns = [(-wide / 2 * math.cos(t), high / 2 * (0.30 + 0.70 * math.sin(t))) for t in turns]

    def at(x, h):
        return (x, -0.75 * x * x / wide - 0.5 * h * h / wide, mid + h)
    for (a, ha), (b, hb) in zip(columns, columns[1:]):
        for low, top in ((-1, 0), (0, 1)) if level == 0 else ((-1, 1),):
            ring = [(a, ha * low), (b, hb * low), (b, hb * top), (a, ha * top)]
            marks = [uv("lattice", x * 0.11, 0.5 - h / high * 0.9) for x, h in ring]
            p.face([at(*q) for q in ring], marks)
            p.face([np.add(at(*ring[i]), (0, 0.007, 0)) for i in (1, 0, 3, 2)], [marks[i] for i in (1, 0, 3, 2)])
        if level == 0:
            for way in (-1, 1):
                p.bar(at(a, ha * way), at(b, hb * way), 0.016, "steel")
    p.bar((0, 0.02, -0.01), (0, 0.02, mid), 0.052, "steel", width_b=0.036)
    if level == 0:
        p.bar((0, 0.02, 0.035), (0, -0.40 * wide, 0.050), 0.024, "steel")
        p.bar((0, -0.40 * wide, 0.040), (0, -0.40 * wide, mid + 0.02), 0.022, "steel")
        p.bar((0, -0.42 * wide, mid + 0.01), (0, -0.34 * wide, mid + 0.01), 0.030, "dark", 0.042, width_b=0.055, caps=True)
        for s in (-1, 1):
            p.bar((0, 0.02, mid - 0.02), at(s * wide * 0.33, 0) + np.array((0, 0.010, 0)), 0.018, "steel")
    p.at()


def masthead(p, level, y, near):
    """Air search radar on the mast, a pole with crossed direction finder loops behind it, platforms on lattice brackets, yards."""
    if level < 2:
        slab(p, corners(y - 0.13, y + 0.19, 0.20, 0.05, 0), AIR - 0.005, AIR + 0.012, "deck", "steel")
    oval_radar(p, level, y - 0.04, AIR + 0.012, 0.50, 0.185, 12)
    v = y + 0.15 if level < 2 else y + 0.045
    p.bar((0, v, AIR - 0.02 * (level == 2)), (0, v, 1.765 if level < 2 else 1.845), 0.034, "steel", width_b=0.020)
    if level:
        if level == 1:
            p.bar((-0.30, y - 0.02, 1.33), (0.30, y - 0.02, 1.33), 0.034, "steel")
            p.box(-0.09, y - 0.30, 0.09, y - 0.05, 1.155, 1.175, "steel", "deck")
            p.box(-0.12, y - 0.24, 0.12, y - 0.20, 1.17, 1.25, "radar")
            p.bar((0, v, 1.75), (0, v, 1.845), 0.09, "steel", 0.02)
        return
    turns = [2 * math.pi * k / 8 for k in range(9)]
    for c, s in ((1, 0), (0, 1)):  # crossed loops
        for t, u in zip(turns, turns[1:]):
            thin(p, [(r * math.cos(q) * c, v + r * math.cos(q) * s, 1.800 + r * math.sin(q)) for r, q in ((0.030, t), (0.045, t), (0.045, u), (0.030, u))], "white")
    yard(p, v, 1.700, 0.11)
    for s in (-1, 1):
        p.bar((s * 0.10, v, 1.695), (s * 0.10, v, 1.765), 0.014, "steel")

    # Forward platform with the surface search radar, side platforms with warning receivers, each on a lattice bracket
    slab(p, corners(y - 0.33, y - 0.05, 0.19, 0.04, 0), 1.155, 1.172, "deck", "steel")
    p.cylinder(0, y - 0.22, 1.168, 1.215, 0.034, 0.026, 6, "steel", 0.1, cap="dark")
    p.bar((-0.155, y - 0.245, 1.240), (0.155, y - 0.195, 1.240), 0.036, "radar", 0.052, caps=True)
    for s in (-1, 1):
        wire(p, (s * 0.07, y - 0.31, 1.157), (s * 0.065, y - 0.135, 0.985), 0.020)
        wire(p, (s * 0.07, y - 0.21, 1.157), (s * 0.065, y - 0.125, 1.065), 0.016)
        wire(p, (s * 0.07, y - 0.21, 1.157), (s * 0.07, y - 0.235, 1.085), 0.016)
        x = s * 0.165
        slab(p, [(x - 0.075, y - 0.06), (x + 0.075, y - 0.06), (x + 0.075, y + 0.07), (x - 0.075, y + 0.07)], 1.285, 1.300, "deck", "steel")
        for w in (-0.045, 0.055):
            wire(p, (s * 0.23, y + w, 1.287), (s * 0.085, y + w, 1.130), 0.018)
            wire(p, (s * 0.155, y + w, 1.287), (s * 0.155, y + w, 1.205), 0.014)
        p.cylinder(s * 0.185, y + 0.005, 1.295, 1.365, 0.034, 0.028, 7, "white", 0.1, cap="white")
        p.bar((s * 0.23, y + 0.03, 1.293), (s * 0.40, y + 0.05, 1.300), 0.024, "steel", width_b=0.014)  # yard
        p.bar((s * 0.38, y + 0.047, 1.29), (s * 0.38, y + 0.047, 1.39), 0.014, "steel")
        wire(p, (s * 0.37, y + 0.045, 1.297), (s * 0.27, -0.46, 0.82), 0.012, "dark")  # signal halyards
    p.bar((0, 0.012, 0.64), (0, y + 0.062, AIR), 0.055, "mast", 0.014)  # ladder


def slab_funnel(p, level, y, w, long, z0, z1):
    """Single broad funnel with flat sides, cooling fins round its upper half and a dark raked cap. Fills p.smoke."""
    p.smoke = getattr(p, "smoke", []) + [(0, y + 0.10, z1 + 0.05)]
    base = corners(y - long / 2, y + long / 2, w, 0.055, 0) if level < 2 else [(-w / 2, y - long / 2), (w / 2, y - long / 2), (w / 2, y + long / 2), (-w / 2, y + long / 2)]
    front, back = y - long / 2, y + long / 2

    def ring(f, out=0.0, lift=0.0):
        """Outline at the share f of the height; the front leans aft, the top slopes down towards the back."""
        k = 1 - 0.10 * f
        return [(q[0] * k, q[1] + f * (0.13 * (back - q[1]) / long + 0.035), z0 + (z1 - z0) * f + lift - 0.045 * f * (q[1] - front) / long) for q in (grow(base, out) if out else base)]
    loft(p, ring(0), ring(0.80), "funnel", (1, 0.24))
    if level == 2:
        loft(p, ring(0.80), ring(1), "funnel", (0.21, 0))
        return p.face(ring(1), [p.sheet.uv("dark", 0.01 * i, 0.5) for i in range(4)])
    loft(p, ring(0.80), ring(0.80, 0.022), "dark")
    loft(p, ring(0.80, 0.022), ring(1, 0.012), "funnel", (0.21, 0))
    loft(p, ring(1, 0.012), ring(1, -0.016), "steel")
    loft(p, ring(1, -0.016), ring(0.94, -0.020), "dark")
    floor = ring(0.94, -0.020)
    p.face(floor, [p.sheet.uv("dark", q[1] * 0.1, 0.5 + q[0]) for q in floor])
    for v, deep in ((y - 0.07, 0.17), (y + 0.16, 0.17)):  # uptakes
        flue = corners(v - deep / 2 + 0.07, v + deep / 2 + 0.07, w * 0.52, 0.04, 0) if level == 0 else [(-w * 0.26, v - 0.015), (w * 0.26, v - 0.015), (w * 0.26, v + 0.155), (-w * 0.26, v + 0.155)]
        loft(p, [(*q, z1 - 0.09) for q in flue], [(*q, z1 + 0.035) for q in flue], "steel" if level == 0 else "dark")
        if level == 0:
            lip = grow(flue, -0.013)
            loft(p, [(*q, z1 + 0.035) for q in flue], [(*q, z1 + 0.035) for q in lip], "dark")
            loft(p, [(*q, z1 + 0.035) for q in lip], [(*q, z1 - 0.005) for q in lip], "dark")
            flue = lip
        slab_top(p, flue, z1 + (0.035 if level else -0.005), "dark")
    for f in (0.45, 0.535, 0.62, 0.705) if level == 0 else (0.47, 0.65):  # cooling fins
        loft(p, ring(f), ring(f, 0.026, 0.004), "dark")
        loft(p, ring(f, 0.026, 0.004), ring(f, 0.0, 0.014), "steel")
    if level:
        return
    wall = ring(0), ring(0.80)
    for i, s in ((2, 1), (6, -1)):
        flank = [wall[0][i], wall[0][(i + 1) % 8], wall[1][(i + 1) % 8], wall[1][i]]
        louvres(p, flank, -s * 0.12, 0.055, 0.20, 0.115)
        plate(p, flank, s * 0.13, 0.03, 0.075, 0.150, "gun", 0.009)
    for s in (-1, 1):
        p.bar((s * 0.09, back + 0.012, z0), (s * 0.085, back + 0.055, z1 + 0.02), 0.026, "steel", caps=True)


def director_foot(p, level, y, z):
    """Plated foot of the missile director; returns the height of its top."""
    if level == 2:
        return z
    leaning_house(p, corners(y - 0.11, y + 0.11, 0.22, 0.04, 0), z - 0.004, z + 0.075, 0.018)
    return z + 0.075


def short_launcher(p, level, x, y, z, turn):
    """Trainable launcher with four small missiles in the open, pointing to local -y."""
    p.at(x, y, z, turn)
    if level == 2:
        p.box(-0.10, -0.10, 0.10, 0.10, 0, 0.17, "house_plain")
        return p.at()
    at, h = tilted(p, 18), 0.150
    p.cylinder(0, 0, -0.005, 0.035, 0.115, 0.105, (12, 6)[level], "steel", 0.4, cap="dark")
    p.cylinder(0, 0, 0.030, 0.105, 0.050, 0.042, (8, 5)[level], "house_plain", 0.2, cap="steel")
    p.bar(at(0, 0.075, 0, h), at(0, -0.075, 0, h), 0.085, "gun", 0.100, caps=True)
    for s in (-1, 1):
        if level:
            p.bar(at(s * 0.088, 0.11, 0, h), at(s * 0.088, -0.15, 0, h), 0.050, "white", 0.11, caps=True)
            continue
        for w in (-0.043, 0.043):
            u = s * 0.090
            p.bar(at(s * 0.03, 0, w * 0.8, h), at(u - s * 0.012, 0, w * 0.8, h), 0.075, "steel", 0.014)
            drum(p, at(u, 0.105, w, h), at(u, -0.105, w, h), 0.0185, "missile", "dark")
            p.bar(at(u, -0.100, w, h), at(u, -0.170, w, h), 0.032, "white", width_b=0.006)
            for a, b in ((-0.042, -0.042), (-0.042, 0.042)):  # wings
                thin(p, [at(u + a, 0.045, w + b, h), at(u - a, 0.045, w - b, h), at(u - a * 0.5, -0.045, w - b * 0.5, h), at(u + a * 0.5, -0.045, w + b * 0.5, h)], "white")
    p.at()


def sonar(p, level):
    """Towed sonar in the well: gantry over the stern, body on its cradle, winch."""
    y, z = 3.86, WELL + 0.115
    if level == 2:
        p.box(-0.06, 3.72, 0.06, 4.02, WELL, WELL + 0.15, "yellow")
        for s in (-1, 1):
            p.bar((s * 0.17, 4.05, WELL), (s * 0.13, 3.90, 0.60), 0.045, "crane")
        return p.bar((-0.15, 3.90, 0.60), (0.15, 3.90, 0.60), 0.045, "crane", caps=True)
    n = (8, 5)[level]
    rings = [[(r * math.cos(t), y + v, z + 0.9 * r * math.sin(t)) for t in (2 * math.pi * (k + 0.5) / n for k in range(n))]
             for v, r in ((0.17, 0.018), (0.06, 0.050), (-0.08, 0.060), (-0.135, 0.046), (-0.155, 0.016))]
    if level:
        rings = rings[0:1] + rings[2:]
    for a, b in zip(rings, rings[1:]):
        loft(p, a, b, "yellow")
    for q in (rings[0][::-1], rings[-1]):
        p.face(q, [p.sheet.uv("yellow", 0.01 * k, 0.5) for k in range(n)])
    for s in (-1, 1):
        for a, b, w in (((s * 0.185, 4.07, WELL - 0.005), (s * 0.140, 3.90, 0.615), 0.036), ((s * 0.180, 3.72, WELL - 0.005), (s * 0.155, 3.955, 0.470), 0.026)):
            p.bar(a, b, w, "crane")
        for v in (-0.09, 0.07) if level == 0 else ():  # cradle
            p.bar((s * 0.055, y + v, WELL - 0.004), (s * 0.040, y + v, z - 0.030), 0.022, "steel")
    p.bar((-0.165, 3.90, 0.612), (0.165, 3.90, 0.612), 0.042, "crane", caps=True)
    if level:
        p.box(-0.035, 3.76, 0.035, 3.95, WELL - 0.005, z - 0.030, "dark")
        return p.box(-0.10, 3.57, 0.10, 3.67, WELL, WELL + 0.12, "dark", "steel")
    for a in (-0.6, 0.6):  # fins
        thin(p, [(0.07 * math.sin(a) * k, y + v, z + 0.07 * math.cos(a) * k) for v, k in ((0.09, -1), (0.17, -1.1), (0.17, 1.1), (0.09, 1))], "yellow")
    drum(p, (-0.018, 3.90, 0.565), (0.018, 3.90, 0.565), 0.040, "steel", "dark")  # sheave
    p.bar((0, 3.885, 0.545), (0, 3.85, z + 0.045), 0.016, "dark")
    p.bar((0, 3.895, 0.600), (0, 3.625, WELL + 0.10), 0.014, "dark")
    drum(p, (-0.085, 3.615, WELL + 0.065), (0.085, 3.615, WELL + 0.065), 0.045, "mast", "dark")
    for s in (-1, 1):
        drum(p, (s * 0.085, 3.615, WELL + 0.065), (s * 0.103, 3.615, WELL + 0.065), 0.062, "steel", "steel", 8)
        bollards(p, s * 0.265, 4.02, WELL)
    p.box(0.14, 3.575, 0.21, 3.66, WELL - 0.005, WELL + 0.10, "gun", "steel")


# Small gear

def roof_gear(p, l1, l2, l3, aft, roof):
    """Aerials, decoy launchers, rafts, domes, lamps and rails on the houses."""
    for s in (-1, 1):
        for x, y, z, high, lean in ((0.27, -0.46, l2, 0.60, (0.06, 0.05)), (0.285, 2.18, aft, 0.56, (0.11, 0.07))):
            whip(p, s * x, y, z, high, (s * lean[0], lean[1]))
        chaff_launcher(p, s * 0.235, 1.80, aft, -s * 75)
        raft_drums(p, s * 0.285, 0.47, l1, s, 2)
        raft_drums(p, s * 0.255, 1.36, aft, s, 2)
        dome(p, 1, s * 0.225, 1.65, aft - 0.004, 0.050)
        dome(p, 1, s * 0.225, -0.70, l3 - 0.004, 0.040)
        p.cylinder(s * 0.405, -0.87, l2, l2 + 0.095, 0.014, 0.014, 5, "steel", 0.1)  # signal lamps
        drum(p, (s * 0.405, -0.835, l2 + 0.118), (s * 0.405, -0.905, l2 + 0.118), 0.032, "steel", "lamp", 7)
        for y in (-0.94, -0.76):  # struts under the wings
            wire(p, (s * 0.43, y, l2 - 0.020), (s * 0.298, y, l1 + 0.06), 0.022)
        p.box(s * 0.12 - 0.05, -0.50, s * 0.12 + 0.05, -0.42, l2 - 0.005, l2 + 0.075, "net", "raft")  # flag lockers
        ladder(p, (s * 0.25, -0.24, l1), (s * 0.25, -0.40, l2), 0.055)
        railing(p, [(s * x, y, l1) for x, y in ((0.335, -0.95), (0.335, -0.22))], 0.075, 0.24, 1)
        railing(p, [(s * x, y, l1) for x, y in ((0.225, -1.75), (0.335, -1.63), (0.335, -0.95))], 0.075, 0.30, 1)
        railing(p, [(s * 0.335, 0.42, l1), (s * 0.335, 1.00, l1)], 0.075, 0.29, 2)
        railing(p, [(s * 0.292, 1.30, aft), (s * 0.292, 2.235, aft), (0, 2.235, aft)], 0.070, 0.31, 1)
    railing(p, [(-0.225, -1.75, l1), (0.225, -1.75, l1)], 0.075, 0.22, 1)
    railing(p, [(*q, l3) for q in grow(roof, -0.014)], 0.055, 0.30, 1, True)
    p.bar((0, -1.16, l3 - 0.005), (0, -1.16, l3 + 0.060), 0.032, "steel", caps=True)  # compass
    p.box(-0.075, 0.13, 0.075, 0.24, l1 - 0.005, l1 + 0.085, "house_plain", "steel")  # boiler room fan
    leaning_house(p, [(0.12, 2.10), (0.25, 2.10), (0.25, 2.22), (0.12, 2.22)], aft - 0.004, aft + 0.095, 0.008, "bridge", dense=1.5)  # landing control


def wall_gear(p, walls, d):
    """Frame of the hangar door, doors and louvres beside it."""
    after = walls[3]
    for x in (-0.225, 0.225):
        plate(p, after, x, 0.012, 0.018, 0.322, "steel", 0.008)
    plate(p, after, 0, 0.325, 0.468, 0.018, "hazard", 0.010)
    plate(p, after, 0, 0.365, 0.28, 0.018, "lamp", 0.010)
    plate(p, after, -0.265, 0.10, 0.036, 0.07, "red", 0.012)
    for i, s in ((2, 1), (4, -1)):
        louvres(p, walls[i], s * 0.40, 0.22, 0.20, 0.12)
        for x in (-0.42, 0.22):
            plate(p, walls[i], s * x, 0.026, 0.080, 0.150, "steel", 0.006)
            plate(p, walls[i], s * x, 0.032, 0.066, 0.138, "gun", 0.011)
            plate(p, walls[i], s * x, 0.192, 0.030, 0.014, "lamp", 0.010)
        plate(p, walls[i], s * -0.10, 0.24, 0.13, 0.08, "steel", 0.007)
        rafts_on(p, s * 0.303, 1.86, d + 0.20, s, 1)


def deck_gear(p, d, l1):
    """Anchors, capstan, breakwater, bollards, hatches, nets, rails."""
    def on_deck(y):
        return d + p.rise(y)
    for s in (-1, 1):
        flip = np.array((s, 1, 1))
        a, b = p.side(-3.86, 0.90, 0.010), p.side(-3.86, 0.68, 0.014)  # anchor
        p.bar(a * flip, b * flip, 0.028, "dark", caps=True)
        for w in (-1, 1):
            p.bar(b * flip, p.side(-3.86 + w * 0.070, 0.78, 0.016) * flip, 0.032, "dark", width_b=0.015, caps=True)
        points = [(s * x, y, on_deck(y) + 0.008) for x, y in ((0.070, -3.74), (0.075, -4.00))]  # chain
        for a, b in zip(points, points[1:]):
            p.bar(a, b, 0.026, "mast", 0.016)
        h = on_deck(-3.76)
        p.cylinder(s * 0.085, -3.76, h - 0.01, h + 0.018, 0.048, 0.048, 8, "steel", 0.2, cap="steel")
        p.cylinder(s * 0.085, -3.76, h + 0.018, h + 0.070, 0.026, 0.036, 8, "dark", 0.2, cap="steel")
        a, b = on_deck(-3.66) - 0.01, on_deck(-3.52) - 0.01  # breakwater
        thin(p, [(0, -3.66, a), (s * 0.235, -3.52, b), (s * 0.235, -3.545, b + 0.080), (0, -3.695, a + 0.090)], "house_plain")
        for x, y in ((0.125, -3.93), (0.355, -2.48)):
            bollards(p, s * x, y, on_deck(y))
        for x, y, w, l in ((0.24, -2.66, 0.045, 0.06), (0.12, -3.42, 0.04, 0.05)):  # hatches
            h = on_deck(y)
            p.box(s * x - w, y - l, s * x + w, y + l, h - 0.016, h + 0.026, "steel", "house_plain")
        ladder(p, (s * 0.375, -0.42, d), (s * 0.375, -0.27, l1), 0.055)
        ladder(p, (s * 0.255, 3.675, WELL), (s * 0.255, 3.53, d), 0.055)
        side_nets(p, 2.36, 3.42, s, 3, 0.026)
        edge = [(float(np.interp(-y, [-q[1] for q in p.edge], [q[0] for q in p.edge])) - 0.012, y, DECK + p.rise(y) - 0.004) for y in (2.24, 1.4, 0.5, -0.6, -1.35, -1.95, -2.45, -2.95, -3.38, -3.73, -4.02, -4.26)]
        railing(p, [(s * x, y, z) for x, y, z in edge], 0.085, 0.62)
    railing(p, [(-0.352, 3.505, d), (0.352, 3.505, d)], 0.070, 0.235, 1)
    h = p.edge[-1][2]
    p.bar((0, -4.36, h - 0.016), (0, -4.424, h), 0.040, "steel", 0.034, caps=True)  # chock over the stem
    h = on_deck(-4.29)
    p.bar((0, -4.29, h - 0.01), (0, -4.33, h + 0.24), 0.018, "steel", width_b=0.012)  # jackstaff
