"""The model landing, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *
from carrier_fittings import crash_truck, mirrored, tractor
from models.carrier_super import corners
from models.destroyer_missile import mirrored_ring, raft_drums, search_radar, whip
from models.frigate_gun import cowl

STERN, STEM, WIDE, BOOT, SUNK = 5.08, -5.20, 1.50, 0.07, 0.035
DECK, LOW, FLIGHT = 0.70, 0.58, 0.725  # edge of the main deck, top of the dock's side walls, flight deck
FRONT, BREAK = 0.98, 3.95  # the flight deck lies between them; behind BREAK the dock is open to the sky
INNER, FLOOR, ROOF, HEAD, LEDGE = 0.53, -0.05, 0.56, 2.30, 0.33  # dock: half breadth, floor, roof under the flight deck, inner end, walkways
# y, share of the full breadth on deck and on the water
RIBS = ((STERN, 0.97, 0.95), (BREAK, 1, 1), (FRONT, 1, 1), (-1.0, 1, 1), (-2.0, 0.985, 0.95), (-2.7, 0.945, 0.83), (-3.3, 0.87, 0.66), (-3.8, 0.76, 0.47),
        (-4.2, 0.63, 0.32), (-4.55, 0.47, 0.19), (-4.85, 0.29, 0.09), (-5.06, 0.13, 0.035), (STEM, 0.022, 0.012))
LINES = (RIBS, tuple(RIBS[i] for i in (0, 1, 2, 3, 5, 6, 8, 9, 10, 12)), tuple(RIBS[i] for i in (0, 1, 2, 3, 6, 8, 10, 12)))
# Rows of plating: share of the height, of the overhang of the stem, of the flare
PLATES = ((0, 0, 0), (0.36, 0.22, 0.12), (0.72, 0.56, 0.45), (1, 1, 1))


def build(sheet, level):
    """Landing ship dock: block of bridges forward, boats and vehicles amidships, flight deck, and a dock open at the stern with its gate down."""
    p = docks.Part(sheet)
    near, mid = level == 0, level < 2
    d = dock_hull(p, level)
    dock(p, level)
    flight_deck(p, level)
    l1, l2, l3, l4 = (d + h for h in (0.27, 0.50, 0.70, 0.90))
    lip = 0.026 if mid else 0

    # Superstructure
    first = storey(p, mirrored_ring((0.46, -2.78), (0.64, -2.62), (0.64, -0.95)), d - 0.01, l1, lip=lip)
    second = storey(p, mirrored_ring((0.34, -2.66), (0.50, -2.52), (0.50, -1.36)), l1, l2, lip=lip)
    storey(p, mirrored_ring((0.30, -2.62), (0.49, -2.44), (0.49, -1.70)), l2, l3, "bridge", lip, dense=1.2)
    fourth = storey(p, mirrored_ring((0.30, -2.56), (0.47, -2.40), (0.47, -1.86)), l3, l4, "bridge", lip * 1.3, -0.02 if mid else 0, dense=1.2)
    if mid:
        for s in (-1, 1):
            wing = [(s * x, y) for x, y in ((0.45, -2.36), (0.66, -2.36), (0.71, -2.30), (0.71, -2.08), (0.66, -2.02), (0.45, -2.02))][::s]
            slab(p, wing, l3 - 0.030, l3 + 0.003, "deck", "steel")
            shield(p, wing, l3 + 0.003, 0.085, (5, 4) if s > 0 else (5, 0))
    aa_director(p, level, 0, -2.18, l4, 0, 0.95)
    tripod_mast(p, level, l1, l2, d)

    # Boats, cranes and vehicles amidships
    for s in (-1, 1):
        deck_funnel(p, level, s * 0.605, -0.68, 0.22, 0.44, d - 0.005, d + 1.0)
        boat_crane(p, level, s * 0.375, -0.32, d - 0.005)
        for y in (-0.08, 0.60):
            stacked_boats(p, level, s * 0.605, y, d, s)
        craft(p, level, s * 0.155, -0.52, d + (0.04 if mid else 0), 0, 0.72, 0.27, 0.15)
        if near:
            for v in (-0.62, -0.32):
                p.box(s * 0.155 - 0.11, v - 0.02, s * 0.155 + 0.11, v + 0.02, d - 0.005, d + 0.042, "dark")  # cradles
    for x, y, turn, kind in PARK:
        kind(p, level, x, y, d, turn)

    # Guns
    h = d + p.rise(-3.65)
    if mid:
        p.cylinder(0, -3.65, h - 0.04, h + 0.045, 0.165, 0.158, (14, 8)[level], "steel", 0.4, cap="deck")
        for s in (-1, 1):
            for x, y, z, turn, r in ((0.50, -2.955, d + p.rise(-2.95) + 0.07, s * 25, 0.13), (0.515, -1.13, l1 + 0.05, 180 - s * 35, 0.12)):
                p.cylinder(s * x, y, z - 0.09, z + 0.002, r * 0.7, r * 0.7, (8, 6)[level], "house_plain", 0.2)
                tub(p, level, s * x, y, z, r, 0, 0.075)
                pair_gun(p, level, s * x, y, z + 0.012 * near, turn)
            if near:
                davits(p, s * 0.565, -1.98, l1, s, 0.44, 0.24)
            else:
                launch(p, s * 0.625, -1.98, l1 + 0.06, 0.44, 0.11)
    tandem(p, level, 0, 3.12, FLIGHT, 0, 0.86)
    tandem(p, level, 0.03, 1.74, FLIGHT, 3, 0.86, True)
    if mid:
        side_gear(p, level)
    if near:
        bridge_gear(p, d, l1, l2, l3, l4, first, second, fourth)
        deck_gear(p, d)
    elif mid:
        h = d + p.rise(-4.50)
        p.box(-0.16, -4.58, 0.16, -4.42, h - 0.04, h + 0.09, "house_plain", "steel")
    return p, {"gun_fore": (0, -3.65, d + 0.045)}


# Hull and dock

def edge(y):
    """Height of the deck edge forward of the open dock."""
    return DECK + 0.26 * max(0, 2 * (STERN - y) / (STERN - STEM) - 1) ** 1.7


def spot(rib, row, top):
    (y, wide, water), (k, front, flare) = rib, row
    v = y + 0.38 * (1 - front) * max(0, 2 * (STERN - y) / (STERN - STEM) - 1) ** 1.5
    return np.array((WIDE / 2 * (water + (wide - water) * flare), v, BOOT + (top - BOOT) * k))


def on_side(y, share, out=0.0):
    """Point on the port side at y and a share of the height up to the deck edge."""
    row = [float(np.interp(share, [r[0] for r in PLATES], [r[i] for r in PLATES])) for i in range(3)]
    line = [spot([float(np.interp(-v, [-r[0] for r in RIBS], [r[i] for r in RIBS])) for i in range(3)], row, edge(v)) for v in np.linspace(STERN, STEM, 160)]
    x, z = (float(np.interp(-y, [-q[1] for q in line], [q[i] for q in line])) for i in (0, 2))
    return np.array((x + out, y, z))


def dock_hull(p, level):
    """Slab-sided hull whose after part consists of the two side walls of the dock. Sets p.rise and p.edge; returns the height of the deck."""
    uv, rows = p.sheet.uv, PLATES if level < 2 else PLATES[::3]

    def skin(quad, marks, row):
        flat = abs(quad[0][1] - quad[1][1]) < 1e-6
        p.face(quad, [uv("side" if row > 1 else "boot", -(q[1] + q[0] * flat) * 0.128, v if row != 1 or v == 0.5 else 0) for q, v in zip(quad, marks)])
    ribs = []
    for rib in LINES[level]:
        for low in (True,) if rib[0] > BREAK else (True, False) if rib[0] == BREAK else (False,):
            q = [spot(rib, row, LOW if low else edge(rib[0])) for row in rows]
            x, y, _ = q[0]
            ribs.append(([np.array((0, y, -0.06 - 0.36 * x)), np.array((x * 0.96, y, -0.06))] + q, [1, 0.5] + [1 - (v[2] - BOOT) / (edge(rib[0]) - BOOT) for v in q]))
    p.edge = [tuple(q[-1]) for q, _ in ribs]
    p.rise = lambda y: float(np.interp(-y, [-q[1] for q in p.edge[2:]], [q[2] for q in p.edge[2:]])) - DECK
    for (a, m), (b, n) in zip(ribs, ribs[1:]):  # b lies nearer the bow
        ya, yb = a[-1][1], b[-1][1]
        if ya == yb:
            continue
        for i in range(len(a) - 1):
            quad, marks = [b[i], a[i], a[i + 1], b[i + 1]], [n[i], m[i], m[i + 1], n[i + 1]]
            skin(quad, marks, i)
            skin([quad[j] * (-1, 1, 1) for j in (1, 0, 3, 2)], [marks[j] for j in (1, 0, 3, 2)], i)
        if ya == STERN:
            for s in (1, -1):
                mirrored(p, s, [b[-1], (INNER, yb, LOW), (INNER, ya, LOW), a[-1]][::-1], "deck")
            continue
        ends = [(max(q[0] - 0.03, 0.004), q[1], q[2] - SUNK * min(1, (q[1] - STEM) / 0.7)) for q in (b[-1], a[-1])]
        for s in (1, -1):
            mirrored(p, s, [b[-1], a[-1], ends[1], ends[0]], "steel")
        if ya <= FRONT:
            ring = [(-ends[0][0], *ends[0][1:]), ends[0], ends[1], (-ends[1][0], *ends[1][1:])]
            p.face(ring, [uv("deck", q[1] * 0.036, 0.5 + q[0] / WIDE * 0.98) for q in ring])
    q, m = ribs[0]
    p.face([q[1], q[1] * (-1, 1, 1), q[0]], [uv("boot", v, 0.7) for v in (0, 0.2, 0.1)])
    p.panel([q[1], q[1] * (-1, 1, 1), (-q[1][0], STERN, FLOOR), (q[1][0], STERN, FLOOR)], "boot")
    for i in range(1, len(q) - 1):  # after ends of the side walls
        for s in (1, -1):
            low, high = max(q[i][2], FLOOR), q[i + 1][2]
            ring = [(q[i][0], STERN, low), (INNER, STERN, low), (INNER, STERN, high), (q[i + 1][0], STERN, high)]
            skin([(x * s, y, z) for x, y, z in ring[::s]], [m[i], m[i], m[i + 1], m[i + 1]][::s], i)
    q, m = ribs[-1]
    for i in range(1, len(q) - 1):  # stem
        skin([q[i] * (-1, 1, 1), q[i], q[i + 1], q[i + 1] * (-1, 1, 1)], [m[i], m[i], m[i + 1], m[i + 1]], i)
    return DECK - SUNK


def dock(p, level):
    """The flooded dock with its walkways, lowered gate, control cab over the entrance and two landing craft."""
    near, mid = level == 0, level < 2
    p.flat(-INNER, HEAD, INNER, STERN, FLOOR, "nonskid")
    for s in (1, -1):
        for z0, z1, strip in ((FLOOR, 0.09, "boot"), (0.09, LOW, "house_plain")) if mid else ((FLOOR, LOW, "house_plain"),):
            mirrored(p, s, [(INNER, STERN, z0), (INNER, HEAD, z0), (INNER, HEAD, z1), (INNER, STERN, z1)], strip)
    p.panel([(INNER, HEAD, FLOOR), (-INNER, HEAD, FLOOR), (-INNER, HEAD, ROOF), (INNER, HEAD, ROOF)], "house" if near else "dark")
    p.panel([(-INNER, BREAK, ROOF), (INNER, BREAK, ROOF), (INNER, HEAD, ROOF), (-INNER, HEAD, ROOF)], "house_plain" if mid else "dark")
    p.box(-0.50, STERN + 0.006, 0.50, 5.40, -0.06, 0.012, "steel", "grille" if near else "nonskid")  # gate, awash
    beam = 5.02
    if mid:
        for s in (-1, 1):
            p.box(min(s * 0.50, s * 0.47), STERN + 0.03, max(s * 0.50, s * 0.47), 5.385, 0.01, 0.045, "hazard")
            p.box(s * 0.62 - 0.035, beam - 0.035, s * 0.62 + 0.035, beam + 0.035, LOW - 0.005, 0.70, "house_plain")  # feet of the bridge over the entrance
            low, far = LEDGE - 0.02, INNER - 0.075
            mirrored(p, s, [(INNER, BREAK - 0.6, LEDGE), (INNER, STERN - 0.02, LEDGE), (far, STERN - 0.02, LEDGE), (far, BREAK - 0.6, LEDGE)], "nonskid")
            mirrored(p, s, [(far, STERN - 0.02, low), (far, BREAK - 0.6, low), (far, BREAK - 0.6, LEDGE), (far, STERN - 0.02, LEDGE)], "steel")
        p.box(-0.66, beam - 0.045, 0.66, beam + 0.045, 0.695, 0.735, "steel", "nonskid")
        p.panel([(-0.66, beam + 0.045, 0.695), (0.66, beam + 0.045, 0.695), (0.66, beam - 0.045, 0.695), (-0.66, beam - 0.045, 0.695)], "dark")
        p.box(-0.10, beam - 0.055, 0.10, beam + 0.055, 0.44, 0.76, "house_plain", "steel")  # dock master's cab
        p.panel([(-0.10, beam + 0.055, 0.44), (0.10, beam + 0.055, 0.44), (0.10, beam - 0.055, 0.44), (-0.10, beam - 0.055, 0.44)], "dark")
        for k in (1, -1):
            y = beam + k * 0.060
            p.panel([(k * 0.085, y, 0.53), (-k * 0.085, y, 0.53), (-k * 0.085, y, 0.63), (k * 0.085, y, 0.63)], "bridge")
    else:
        p.box(-0.66, beam - 0.05, 0.66, beam + 0.05, LOW - 0.02, 0.72, "steel")
    craft(p, level, 0.20, 4.98, 0.014, 0, 0.92, 0.36, 0.18, big=True)
    craft(p, level, -0.24, 4.24, 0, 0, 0.76, 0.27, 0.15)
    if near:
        tank(p, 0, 0.20, 4.80, 0.014 + 0.054, 180, 0.85)
        jeep(p, 0, -0.24, 4.14, 0.045, 180)
        for s in (-1, 1):
            for z in (0.15, 0.235):  # timber fenders
                p.box(min(s * INNER, s * 0.505), 3.3, max(s * INNER, s * 0.505), STERN - 0.01, z, z + 0.035, "teak")
            wire(p, (s * 0.52, STERN + 0.004, 0.50), (s * 0.485, 5.36, 0.045), 0.020, "dark")  # gate chains
            p.box(s * 0.60 - 0.05, STERN, s * 0.60 + 0.05, STERN + 0.035, 0.44, 0.53, "gun", "steel")
            railing(p, [(s * (INNER - 0.068), 3.40, LEDGE), (s * (INNER - 0.068), STERN - 0.03, LEDGE)], 0.075, 0.33, 1)
            for v in (3.5, 3.95, 4.4, 4.85):
                p.bar((s * (INNER - 0.065), v, LEDGE - 0.018), (s * (INNER + 0.005), v, LEDGE - 0.085), 0.020, "steel")
            p.box(min(s * (INNER + 0.01), s * 0.512), 4.15, max(s * (INNER + 0.01), s * 0.512), 4.25, 0.475, 0.505, "lamp")
            ladder(p, (s * 0.495, 4.62, LEDGE), (s * 0.525, 4.44, LOW + 0.01), 0.055)
            railing(p, [(s * 0.65, beam - 0.035, 0.735), (s * 0.10, beam - 0.035, 0.735)], 0.075, 0.28, 1)
            railing(p, [(s * 0.65, beam + 0.035, 0.735), (s * 0.10, beam + 0.035, 0.735)], 0.075, 0.28, 1)
            p.bar((s * 0.62, beam - 0.03, 0.70), (s * 0.62, beam - 0.30, LOW), 0.03, "steel")


def flight_deck(p, level):
    half, uv = 0.735, p.sheet.uv
    ring = [(-half, FRONT), (half, FRONT), (half, BREAK), (-half, BREAK)]
    for a, b in zip(ring[:2] + ring[3:], ring[1:3] + ring[:1]):
        p.wall_of(a, b, DECK - SUNK - 0.002, FLIGHT, "steel")
    p.face([(*q, FLIGHT) for q in ring], [uv("flight", y * 0.069, 0.5 + x / half / 2) for x, y in ring])
    p.panel([(WIDE / 2, BREAK, ROOF), (-WIDE / 2, BREAK, ROOF), (-WIDE / 2, BREAK, DECK), (WIDE / 2, BREAK, DECK)], "house_plain")
    p.panel([(half, BREAK, DECK), (-half, BREAK, DECK), (-half, BREAK, FLIGHT), (half, BREAK, FLIGHT)], "steel")
    for y in (1.74, 3.12) if level < 2 else ():
        n, r, z = (18, 10)[level], 0.43, FLIGHT + 0.010
        turns = [2 * math.pi * k / n for k in range(n + 1)]
        for a, b in zip(turns, turns[1:]):
            p.panel([(q * math.cos(t), y + q * math.sin(t), z) for q, t in ((r, a), (r, b), (r - 0.028, b), (r - 0.028, a))], "white")
        if level == 0:
            for s in (-1, 1):
                line(p, (s * 0.52, y - 0.12), (s * 0.52, y + 0.12), z, 0.022)
                line(p, (s * 0.45, y), (s * 0.60, y), z + 0.001, 0.022)
    z = FLIGHT + 0.009
    if level:
        for s in (-1, 1) if level == 1 else ():
            line(p, (s * 0.69, FRONT + 0.03), (s * 0.69, BREAK - 0.03), z, 0.030)
        return
    for a, b in ((FRONT + 0.05, 1.30), (2.19, 2.67), (3.57, BREAK - 0.05)):
        line(p, (0, a), (0, b), z, 0.024, "yellow")
    for y in (FRONT + 0.04, BREAK - 0.04):
        line(p, (-0.69, y), (0.69, y), z, 0.022)
    for s in (-1, 1):
        line(p, (s * 0.70, FRONT + 0.03), (s * 0.70, BREAK - 0.03), z, 0.022)
        fields = np.linspace(FRONT + 0.05, BREAK - 0.03, 7)
        for a, b in zip(fields, fields[1:]):  # nets, turned up a little
            thin(p, [(s * 0.733, a + 0.02, FLIGHT - 0.012), (s * 0.733, b - 0.02, FLIGHT - 0.012), (s * 0.772, b - 0.02, FLIGHT + 0.040), (s * 0.772, a + 0.02, FLIGHT + 0.040)], "net")
    crash_truck(p, 0.61, 1.16, FLIGHT, 12)
    tractor(p, -0.61, 1.12, FLIGHT, -8)
    for x in (-0.40, 0.40):  # landing lights over the dock
        p.box(x - 0.05, BREAK, x + 0.05, BREAK + 0.03, 0.665, 0.695, "lamp")


# Craft, vehicles, aircraft. Their bows point to local -y

def craft(p, level, x, y, z, turn, long, wide, high, big=False, house=True):
    """Open landing craft with a bow ramp, keel on z; about 40 triangles, 20 and 10 in the lower levels."""
    p.at(x, y, z, turn)
    w, v, bow, rear, thick = wide / 2, wide * 0.44, -long / 2, long / 2, 0.016

    def top(u):
        return high * (0.95 - 0.20 * u / long)
    foot, hold, stern = -0.27 * long, 0.17 * long, high * 0.80
    side = "side_plain"
    for s in (1, -1):
        mirrored(p, s, [(v, foot, 0), (v, rear, 0), (w, rear, top(rear)), (w, bow, top(bow))], side)
    p.panel([(-v, foot, 0), (v, foot, 0), (w, bow, top(bow)), (-w, bow, top(bow))], "gun" if level == 0 else "house_plain")
    p.panel([(v, rear, 0), (-v, rear, 0), (-w, rear, top(rear)), (w, rear, top(rear))], side)
    if level == 2:
        p.panel([(-w, bow, top(bow)), (w, bow, top(bow)), (w, rear, top(rear)), (-w, rear, top(rear))], "dark")
        return p.at()
    u, floor, lip = w - thick, high * 0.30, bow + 0.03 * long
    sill = bow + 0.20 * long
    for s in (1, -1):
        mirrored(p, s, [(w, bow, top(bow)), (w, rear, top(rear)), (u, rear, top(rear)), (u, bow, top(bow))], "steel")
        mirrored(p, s, [(u, rear, floor), (u, sill, floor), (u, lip, top(bow)), (u, rear, top(rear))], "house_plain")
    p.panel([(-u, sill, floor), (u, sill, floor), (u, hold, floor), (-u, hold, floor)], "dark" if level else "nonskid" if house else "teak")
    p.panel([(-u, lip, top(bow)), (u, lip, top(bow)), (u, sill, floor), (-u, sill, floor)], "steel")
    p.panel([(-w, bow, top(bow)), (w, bow, top(bow)), (u, lip, top(bow)), (-u, lip, top(bow))], "steel")
    p.panel([(-u, hold, floor), (u, hold, floor), (u, hold, stern), (-u, hold, stern)], "house_plain")
    p.panel([(-u, hold, stern), (u, hold, stern), (u, rear, stern), (-u, rear, stern)], "deck")
    if house:
        a, b = hold + 0.05 * long, hold + (0.17 if big else 0.15) * long
        p.box(-0.26 * wide, a, 0.26 * wide, b, stern, high * 1.42, "bridge", "steel")
    if big and level == 0:
        for s in (-1, 1):
            p.bar((s * w, foot * 1.35, high * 0.62), (s * w, rear, high * 0.50), 0.020, "dark", 0.026)  # fender
            p.box(s * 0.30 * wide - 0.03, rear - 0.12, s * 0.30 * wide + 0.03, rear - 0.04, stern - 0.002, high * 1.05, "gun", "steel")
            wire(p, (s * u, lip + 0.02, top(bow)), (s * u, -0.10 * long, top(0) + 0.002), 0.014, "dark")
        p.bar((0, b - 0.02, high * 1.41), (0, b - 0.02, high * 2.2), 0.018, "steel", width_b=0.012)
        p.bar((-0.05, b - 0.02, high * 1.95), (0.05, b - 0.02, high * 1.95), 0.014, "steel")
    p.at()


def wheels(p, half, rows, r):
    for v in rows:
        p.box(-half, v - r, half, v + r, 0, 1.8 * r, "dark")


def lorry(p, level, x, y, z, turn, long=0.36):
    """Army lorry: bonnet, cab, canvas tilt over hoops."""
    p.at(x, y, z, turn)
    a = -long / 2
    if level == 2:
        p.box(-0.06, a, 0.06, -a, 0, 0.13, "gun", "raft")
        return p.at()
    if level:
        p.box(-0.055, a, 0.055, a + 0.13, 0, 0.115, "gun")
        p.box(-0.062, a + 0.14, 0.062, -a, 0, 0.165, "raft")
        return p.at()
    wheels(p, 0.060, (a + 0.045, -a - 0.055, -a - 0.115), 0.026)
    p.box(-0.040, a, 0.040, a + 0.075, 0.035, 0.090, "gun", "steel")
    p.box(-0.054, a + 0.070, 0.054, a + 0.130, 0.035, 0.128, "gun", "raft")
    p.panel([(-0.046, a + 0.068, 0.092), (0.046, a + 0.068, 0.092), (0.046, a + 0.068, 0.122), (-0.046, a + 0.068, 0.122)], "glass")
    p.box(-0.060, a + 0.138, 0.060, -a, 0.045, 0.085, "gun", "dark")
    ring = [(0.060, 0.084), (0.060, 0.145), (0.034, 0.172), (-0.034, 0.172), (-0.060, 0.145), (-0.060, 0.084)]
    for (u, h), (v, k) in zip(ring, ring[1:]):
        p.panel([(u, a + 0.140, h), (u, -a - 0.002, h), (v, -a - 0.002, k), (v, a + 0.140, k)], "raft")
    for v, way in ((a + 0.140, -1), (-a - 0.002, 1)):
        p.face([(u, v, h) for u, h in ring[::way * -1]][::-1], [p.sheet.uv("raft", 0.02 + u * 0.1, 0.5) for u, h in ring])
    p.at()


def tank(p, level, x, y, z, turn, size=1.0):
    """Medium tank with a rounded turret."""
    if level == 2:
        return
    p.at(x, y, z, turn)
    k = size
    if level:
        p.box(-0.075 * k, -0.15 * k, 0.075 * k, 0.15 * k, 0, 0.075 * k, "dark", "gun")
        if level == 1:
            p.box(-0.045 * k, -0.07 * k, 0.045 * k, 0.06 * k, 0.07 * k, 0.125 * k, "gun")
        return p.at()
    for s in (-1, 1):
        a, b = sorted((s * 0.080 * k, s * 0.050 * k))
        track = [(v * k, h * k) for v, h in ((-0.15, 0.03), (-0.115, 0), (0.115, 0), (0.15, 0.03), (0.145, 0.062), (-0.145, 0.062))]
        for u, way in ((b, 1), (a, -1)):
            p.face([(u, v, h) for v, h in track[::way]], [p.sheet.uv("dark", v, 1 - h * 8) for v, h in track[::way]])
        for (v, h), (w, g) in zip(track[3:] + track[:1], track[4:] + track[:2]):
            p.panel([(b, v, h), (a, v, h), (a, w, g), (b, w, g)], "mast")
    block(p, -0.150 * k, 0.140 * k, 0.108 * k, 0.03 * k, 0.082 * k, 0.108 * k, 0.05 * k, 0.01, "gun", "gun")
    n = 7
    low, high = ([(r * k * math.cos(t), (0.006 + r * 1.2 * math.sin(t)) * k, h * k) for t in (2 * math.pi * i / n for i in range(n))] for r, h in ((0.052, 0.080), (0.034, 0.122)))
    loft(p, low, high, "gun")
    slab_top(p, [q[:2] for q in high], 0.122 * k, "gun")
    p.bar((0, -0.05 * k, 0.102 * k), (0, -0.21 * k, 0.108 * k), 0.018, "steel", width_b=0.014, caps=True)
    p.at()


def jeep(p, level, x, y, z, turn):
    """Small car under a canvas hood."""
    if level == 2:
        return
    p.at(x, y, z, turn)
    if level:
        p.box(-0.040, -0.085, 0.040, 0.085, 0, 0.075, "gun")
        return p.at()
    wheels(p, 0.042, (-0.052, 0.055), 0.021)
    p.box(-0.034, -0.088, 0.034, 0.088, 0.024, 0.055, "gun", "steel")
    block(p, -0.022, 0.082, 0.070, 0.054, 0.098, 0.056, 0.022, 0.004, ("glass", "raft", "raft", "raft"), "raft")
    p.at()


PARK = ((0, 0.12, 0, tank), (0.27, 0.16, 0, lorry), (-0.27, 0.14, 2, lorry), (0.27, 0.62, 0, lorry), (-0.27, 0.60, 0, lorry), (0, 0.50, 180, tank), (-0.075, 0.83, 90, jeep), (0.22, 0.90, 80, jeep))


def tandem(p, level, x, y, z, turn, size, folded=False):
    """Transport helicopter with two rotors, nose to local -y; folded lays the blades along the body."""
    p.at(x, y, z, turn)
    uv, k = p.sheet.uv, size
    if level == 2:
        block(p, -0.44 * k, 0.44 * k, 0.15 * k, 0, 0.21 * k, 0.12 * k, 0.05, 0.02, "house_plain", "steel")
        p.box(-0.03 * k, 0.28 * k, 0.03 * k, 0.45 * k, 0.20 * k, 0.36 * k, "house_plain")
        return p.at()
    shape = ((-0.475, 0.030, 0.090, 0.135), (-0.425, 0.062, 0.058, 0.172), (-0.345, 0.078, 0.045, 0.212), (0.200, 0.080, 0.045, 0.215), (0.390, 0.062, 0.110, 0.222), (0.470, 0.022, 0.165, 0.222))
    if level:
        shape = shape[0:1] + shape[2:]
    rings = []
    for v, w, a, b in shape:
        h = b - a
        half = [(0.55 * w, a), (w, a + 0.28 * h), (w, a + 0.76 * h), (0.55 * w, b)] if level == 0 else [(w, a), (w, b)]
        rings.append([(u * k, v * k, g * k) for u, g in half + [(-u, g) for u, g in half[::-1]]])
    n = len(rings[0])
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for m in range(n):
            j = (m + 1) % n
            glass = i < 2 and level == 0 and m in (2, 3, 4) or level == 1 and i == 0 and m == 1
            quad = [a[m], b[m], b[j], a[j]]
            p.face(quad, [uv("canopy" if glass else "helo", (q[1] / k + 0.36) * 0.105 + 0.125 * (m > n / 2), min(max((0.215 - q[2] / k) / 0.17, 0), 1)) for q in quad])
    p.face(rings[0], [uv("canopy", 0.01 * m, 0.5) for m in range(n)])
    p.face(rings[-1][::-1], [uv("helo", 0.08 + 0.004 * m, 0.5) for m in range(n)])
    block(p, -0.42 * k, -0.24 * k, 0.085 * k, 0.195 * k, 0.262 * k, 0.050 * k, 0.045 * k, 0.05 * k, "house_plain", "steel")
    block(p, 0.225 * k, 0.462 * k, 0.075 * k, 0.205 * k, 0.375 * k, 0.040 * k, 0.095 * k, 0.015 * k, "house_plain", "steel")
    for s in (-1, 1):
        p.box(min(s * 0.070, s * 0.112) * k, 0.12 * k, max(s * 0.070, s * 0.112) * k, 0.33 * k, 0.052 * k, 0.098 * k, "house_plain")
        if level == 0:
            p.box((s * 0.092 - 0.012) * k, 0.225 * k, (s * 0.092 + 0.012) * k, 0.285 * k, 0, 0.055 * k, "dark")
            drum(p, (s * 0.048 * k, 0.30 * k, 0.245 * k), (s * 0.048 * k, 0.40 * k, 0.245 * k), 0.022 * k, "dark", "dark", 5)
    if level:
        for v, h in ((-0.33, 0.285), (0.38, 0.40)) if not folded else ():
            for s in (-1, 1):
                p.panel([(s * 0.30 * k, (v - 0.25) * k, h * k), (s * 0.33 * k, (v - 0.21) * k, h * k), (-s * 0.30 * k, (v + 0.25) * k, h * k), (-s * 0.33 * k, (v + 0.21) * k, h * k)][::s], "dark")
        return p.at()
    p.box(-0.022 * k, -0.375 * k, 0.022 * k, -0.325 * k, 0, 0.065 * k, "dark")
    for v, h, way, first in ((-0.33, 0.262, 1, 0.35), (0.385, 0.375, -1, 0.95)):
        p.cylinder(0, v * k, (h - 0.01) * k, (h + 0.034) * k, 0.024 * k, 0.018 * k, 6, "steel", 0.1, cap="dark")
        for m in range(3):
            t = first + 2 * math.pi * m / 3 if not folded else way * math.pi / 2 + (m - 1) * 0.13
            c, e, r = math.cos(t), math.sin(t), 0.40 if not folded else 0.46
            g = (h + 0.022) * k
            thin(p, [((c * q - e * w) * k, (v + e * q + c * w) * k, g - 0.012 * k * (q > 0.1)) for q, w in ((0.015, -0.020), (r, -0.020), (r, 0.020), (0.015, 0.020))], "dark")
    p.at()


# Upper works

def stacked_boats(p, level, x, y, z, side):
    """Two assault boats one above the other in heavy davits."""
    for h in (0.055, 0.235):
        craft(p, level, x, y, z + h, 0, 0.56, 0.155, 0.125, house=False)
    if level:
        return p.box(min(x - side * 0.115, x - side * 0.085), y - 0.20, max(x - side * 0.115, x - side * 0.085), y + 0.20, z - 0.005, z + 0.40, "steel")
    post = x - side * 0.105
    for v in (y - 0.17, y + 0.19):
        p.box(post - 0.020, v - 0.024, post + 0.020, v + 0.024, z - 0.005, z + 0.405, "house_plain", "steel")
        p.bar((post, v, z + 0.39), (x + side * 0.015, v, z + 0.475), 0.036, "house_plain")
        p.bar((x + side * 0.005, v, z + 0.472), (x + side * 0.085, v, z + 0.445), 0.034, "house_plain", caps=True)
        for h in (0.040, 0.220):
            p.bar((post, v, z + h), (x + side * 0.072, v, z + h), 0.026, "steel", caps=True)
        p.bar((x + side * 0.066, v, z + 0.45), (x + side * 0.066, v, z + 0.325), 0.013, "dark")
    p.box(min(post - 0.03, post + 0.03), y - 0.05, max(post - 0.03, post + 0.03), y + 0.07, z - 0.005, z + 0.085, "gun", "steel")  # winch


def boat_crane(p, level, x, y, z):
    """Heavy crane with its lattice jib laid aft over boats and vehicles."""
    n, tip = (10, 6, 4)[level], np.array((x, y + 1.10, z + 0.74))
    p.cylinder(x, y, z, z + 0.42, 0.058, 0.050, n, "house_plain", 0.3, cap="steel")
    foot = (x, y + 0.03, z + 0.50)
    p.bar(foot, tip, 0.085, "lattice" if level < 2 else "steel", 0.075, width_b=0.045, caps=True)
    if level == 2:
        return p.bar((x, y, z + 0.4), (x, y, z + 0.75), 0.06, "steel")
    p.box(x - 0.060, y - 0.10, x + 0.060, y + 0.075, z + 0.415, z + 0.56, "house_plain", "steel")
    peak = (x, y - 0.05, z + 0.92)
    if level:
        return p.bar((x, y - 0.03, z + 0.55), peak, 0.05, "steel", width_b=0.03)
    p.panel([(x + 0.045, y + 0.079, z + 0.485), (x - 0.045, y + 0.079, z + 0.485), (x - 0.045, y + 0.079, z + 0.545), (x + 0.045, y + 0.079, z + 0.545)], "glass")
    for s in (-1, 1):
        p.bar((x + s * 0.045, y + 0.04, z + 0.55), (x + s * 0.012, y - 0.05, z + 0.92), 0.022, "steel")
        p.bar((x + s * 0.045, y - 0.09, z + 0.55), (x + s * 0.012, y - 0.05, z + 0.92), 0.018, "steel")
        wire(p, (x + s * 0.014, y - 0.05, z + 0.915), tip + (s * 0.014, -0.03, 0.035), 0.013, "dark")
    p.bar((x - 0.03, peak[1], peak[2]), (x + 0.03, peak[1], peak[2]), 0.034, "dark", caps=True)
    p.bar(tip + (0, -0.02, -0.02), tip + (0, -0.02, -0.17), 0.014, "dark")
    p.box(x - 0.022, tip[1] - 0.045, x + 0.022, tip[1] + 0.005, tip[2] - 0.225, tip[2] - 0.165, "hazard", "steel")


def deck_funnel(p, level, x, y, w, long, z0, z1):
    """Tall narrow funnel at the deck edge with a dark cap and two pipes. Fills p.smoke."""
    p.smoke = getattr(p, "smoke", []) + [(x, y + 0.05, z1 + 0.04)]

    def ring(f, out=0.0, lift=0.0):
        v, half = y + 0.05 * f, long / 2 * (1 - 0.08 * f) + out
        if level == 2:
            return [(x + a * w / 2, v + b * half, z0 + (z1 - z0) * f + lift) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        c, u = 0.055, w / 2 + out
        half_ring = [(u - c, -half), (u, c - half), (u, half - c), (u - c, half)]
        return [(x + a, v + b, z0 + (z1 - z0) * f + lift) for a, b in [(-u + c, -half)] + half_ring + [(-u + c, half), (-u, half - c), (-u, c - half)]]
    if level == 2:
        loft(p, ring(0), ring(1), "funnel")
        return slab_top(p, [q[:2] for q in ring(1)], z1, "dark")
    loft(p, ring(0), ring(0.82), "funnel", (1, 0.24))
    loft(p, ring(0.82), ring(0.82, 0.014), "dark")
    loft(p, ring(0.82, 0.014), ring(1, 0.008), "funnel", (0.21, 0))
    loft(p, ring(1, 0.008), ring(0.955, -0.016), "dark")
    slab_top(p, [q[:2] for q in ring(0.955, -0.016)], z0 + (z1 - z0) * 0.955, "dark")
    if level:
        return
    loft(p, ring(0.50), ring(0.50, 0.016, 0.006), "dark")
    loft(p, ring(0.50, 0.016, 0.006), ring(0.50, 0, 0.020), "steel")
    for v in (y - 0.07, y + 0.14):
        p.cylinder(x, v, z1 - 0.06, z1 + 0.045, 0.062, 0.056, 7, "steel", 0.2, cap="dark")
    for s in (-1, 1):
        q = [(x + s * (w / 2 + 0.006), y + a, z0 + b) for a, b in ((-0.13, 0.12), (0.13, 0.12), (0.13, 0.26), (-0.13, 0.26))]
        p.panel(q if s > 0 else [q[i] for i in (1, 0, 3, 2)], "grille")
        p.bar((x + s * 0.05, y + long / 2 + 0.010, z0), (x + s * 0.05, y + long / 2 + 0.048, z1 + 0.02), 0.024, "steel", caps=True)


def tripod_mast(p, level, l1, l2, d):
    """Tall tripod with two platforms, yards and the air search radar on top."""
    y, top, low = -1.56, d + 1.54, d + 1.14
    p.bar((0, y, l2 - 0.005), (0, y, top), (0.085, 0.095, 0.11)[level], "mast" if level == 0 else "steel", width_b=(0.048, 0.06, 0.09)[level])
    for s in (-1, 1) if level < 2 else ():
        p.bar((s * 0.27, -1.24, l1 - 0.005), (s * 0.015, y + 0.03, low + 0.06), 0.052, "steel", width_b=0.036)
    if level == 2:
        return p.box(-0.26, y - 0.03, 0.26, y + 0.03, top - 0.01, top + 0.23, "lattice", "steel")
    slab(p, corners(y - 0.11, y + 0.11, 0.24, 0.05, 0), top - 0.014, top + 0.003, "deck", "steel")
    search_radar(p, level, 0, y, top + 0.003, 0.56, 0.18, 16)
    slab(p, corners(y - 0.34, y + 0.08, 0.26, 0.06, 0), low - 0.016, low, "deck", "steel")
    if level:
        p.bar((-0.34, y, low + 0.22), (0.34, y, low + 0.22), 0.034, "steel")
        return p.box(-0.13, y - 0.24, 0.13, y - 0.20, low, low + 0.08, "radar")
    p.cylinder(0, y - 0.22, low - 0.004, low + 0.045, 0.036, 0.026, 6, "steel", 0.1, cap="dark")  # surface search radar
    p.bar((-0.16, y - 0.24, low + 0.075), (0.16, y - 0.20, low + 0.075), 0.036, "radar", 0.060, caps=True)
    for a, b in (((0.22, -1.30, l1 + 0.18), (-0.22, -1.30, l1 + 0.18)), ((0.13, -1.41, d + 0.75), (-0.13, -1.41, d + 0.75))):
        p.bar(a, b, 0.022, "steel")
    for s in (-1, 1):
        wire(p, (s * 0.10, y - 0.30, low - 0.012), (0, y - 0.03, low - 0.20), 0.022)
        wire(p, (s * 0.22, -1.30, l1 + 0.18), (-s * 0.13, -1.41, d + 0.75), 0.016)
        wire(p, (s * 0.38, y, low + 0.215), (s * 0.40, -1.84, d + 0.92), 0.012, "dark")  # signal halyards
        p.cylinder(s * 0.36, y, low + 0.225, low + 0.30, 0.026, 0.020, 6, "white", 0.1, cap="white")
        wire(p, (s * 0.22, y + 0.01, low + 0.33), (s * 0.58, -0.62, d + 1.02), 0.012, "dark")  # wireless aerials to the funnels
    for h, half in ((0.215, 0.42), (0.33, 0.26)):
        yard(p, y, low + h, half)
    railing(p, [(*q, low) for q in corners(y - 0.33, y + 0.07, 0.24, 0.06, 0)], 0.06, 0.4, 1, True)


# Small gear

def bridge_gear(p, d, l1, l2, l3, l4, first, second, fourth):
    """Rails, stairs, lamps, aerials, rafts and ventilators on the superstructure."""
    for ring, z, high in ((second, l2, 0.075), (fourth, l4, 0.06)):
        railing(p, [(*q, z) for q in grow(ring, -0.012)], high, 0.55, 1, True)
    rail = grow(first, -0.012)
    railing(p, [(*q, l1) for q in rail[2:] + rail[:3]], 0.075, 0.42, 1)
    p.bar((0, -2.47, l4 - 0.005), (0, -2.47, l4 + 0.085), 0.032, "steel", caps=True)  # compass
    for s in (-1, 1):
        whip(p, s * 0.40, -1.90, l4, 0.52, (s * 0.10, 0.06))
        dome(p, 0, s * 0.30, -1.96, l4 - 0.004, 0.062)
        p.cylinder(s * 0.665, -2.19, l3, l3 + 0.10, 0.014, 0.014, 5, "steel", 0.1)  # signal lamps
        drum(p, (s * 0.665, -2.155, l3 + 0.125), (s * 0.665, -2.225, l3 + 0.125), 0.034, "steel", "lamp", 7)
        for y in (-2.32, -2.06):
            wire(p, (s * 0.66, y, l3 - 0.028), (s * 0.488, y, l2 + 0.05), 0.024)
        p.box(s * 0.26 - 0.07, -1.83, s * 0.26 + 0.07, -1.74, l3 - 0.004, l3 + 0.08, "net", "raft")  # flag lockers
        ladder(p, (s * 0.40, -0.78, d), (s * 0.40, -0.93, l1), 0.06)
        ladder(p, (s * 0.38, -1.18, l1), (s * 0.38, -1.34, l2), 0.06)
        ladder(p, (s * 0.38, -1.48, l2), (s * 0.38, -1.67, l3), 0.055)
        raft_drums(p, s * 0.585, -1.58, l1, s, 2)
        rafts_on(p, s * 0.64, -1.62, d + 0.09, s, 2)
        float_ring(p, s * 0.64, -2.30, d + 0.15, s)
        cowl(p, s * 0.13, -1.06, l1, 0.12, 0.045, 180)
        ventilator(p, s * 0.42, -1.58, l2, 0.06, 0.036)
        p.box(s * 0.20 - 0.05, -1.49, s * 0.20 + 0.05, -1.41, l2 - 0.004, l2 + 0.09, "gun", "steel")


def side_gear(p, level):
    """Fender strake, side doors and embarkation nets on the slab sides."""
    x = WIDE / 2
    for s in (-1, 1):
        if level == 0:
            out, z0, z1 = 0.016, 0.155, 0.185
            mirrored(p, s, [(x + out, -1.0, z0), (x + out, BREAK, z0), (x + out, BREAK, z1), (x + out, -1.0, z1)], "steel")
            mirrored(p, s, [(x, -1.0, z1 + 0.012), (x + out, -1.0, z1), (x + out, BREAK, z1), (x, BREAK, z1 + 0.012)], "steel")
            mirrored(p, s, [(x + out, -1.0, z0), (x, -1.0, z0 - 0.012), (x, BREAK, z0 - 0.012), (x + out, BREAK, z0)], "dark")
            mirrored(p, s, [(x - 0.004, -1.0, z0 - 0.012), (x + out, -1.0, z0), (x + out, -1.0, z1), (x - 0.004, -1.0, z1 + 0.012)], "steel")
            mirrored(p, s, [(x + out, BREAK, z0), (x - 0.004, BREAK, z0 - 0.012), (x - 0.004, BREAK, z1 + 0.012), (x + out, BREAK, z1)], "steel")
        a, b, low, high = 1.42, 2.02, 0.225, 0.60  # ramp door for vehicles
        for y0, y1, z0, z1, out, strip in ((a, b, low, high, 0.010, "steel"), (a + 0.03, b - 0.03, low + 0.025, high - 0.025, 0.015, "composite"))[level:]:
            u, w = sorted((s * (x - 0.01), s * (x + out)))
            p.box(u, y0, w, y1, z0, z1, strip, "steel")
        for v in (a + 0.13, b - 0.13) if level == 0 else ():
            u, w = sorted((s * x, s * (x + 0.022)))
            p.box(u, v - 0.012, w, v + 0.012, low - 0.01, high - 0.05, "steel")
        mirrored(p, s, [(x + 0.018, a + 0.18, high - 0.075), (x + 0.018, b - 0.18, high - 0.075), (x + 0.018, b - 0.18, high - 0.040), (x + 0.018, a + 0.18, high - 0.040)], "hazard")
        for y in (-0.42, 0.26, 2.55, 3.20):  # embarkation nets, rolled out over the side
            for k in range(3):
                z = DECK - 0.15 * k
                mirrored(p, s, [(x + 0.020, y - 0.17, z - 0.15), (x + 0.020, y + 0.17, z - 0.15), (x + 0.020 - 0.012 * (k == 0), y + 0.17, z), (x + 0.020 - 0.012 * (k == 0), y - 0.17, z)], "net")
            if level == 0:
                p.bar((s * (x + 0.006), y - 0.18, DECK + 0.004), (s * (x + 0.006), y + 0.18, DECK + 0.004), 0.032, "teak")


def deck_gear(p, d):
    """Ground tackle, breakwater, bollards and rails."""
    def on_deck(y):
        return d + p.rise(y)
    for s in (-1, 1):
        flip = np.array((s, 1, 1))
        for a, b, w, v in (((-4.42, 0.86), (-4.42, 0.60), 0.034, 0.034), ((-4.50, 0.59), (-4.34, 0.59), 0.040, 0.040), ((-4.50, 0.59), (-4.52, 0.74), 0.040, 0.018), ((-4.34, 0.59), (-4.32, 0.74), 0.040, 0.018)):  # anchor
            p.bar(on_side(*a, 0.016) * flip, on_side(*b, 0.016) * flip, w, "dark", width_b=v, caps=True)
        h = on_deck(-4.50)  # windlass and chain
        drum(p, (s * 0.055, -4.50, h + 0.062), (s * 0.145, -4.50, h + 0.062), 0.054, "dark", n=8)
        drum(p, (s * 0.145, -4.50, h + 0.062), (s * 0.205, -4.50, h + 0.062), 0.032, "steel")
        p.bar((s * 0.10, -4.545, h + 0.035), (s * 0.055, -4.80, on_deck(-4.80) + 0.010), 0.030, "mast", 0.020)
        p.cylinder(s * 0.055, -4.81, on_deck(-4.81) - 0.015, on_deck(-4.81) + 0.024, 0.036, 0.032, 7, "steel", 0.1, cap="dark")
        a, b = on_deck(-4.34) - 0.02, on_deck(-4.20) - 0.02  # breakwater
        thin(p, [(0, -4.34, a), (s * 0.36, -4.20, b), (s * 0.36, -4.225, b + 0.10), (0, -4.375, a + 0.115)], "house_plain")
        for x, y in ((0.17, -4.68), (0.53, -3.60)):
            bollards(p, s * x, y, on_deck(y))
        for x, y in ((0.27, -3.12), (0.36, -4.05)):
            ventilator(p, s * x, y, on_deck(y), 0.07, 0.042)
        bollards(p, s * 0.665, 4.82, LOW)
        p.cylinder(s * 0.62, 4.62, LOW - 0.01, LOW + 0.07, 0.036, 0.046, 7, "dark", 0.2, cap="steel")  # capstans
        p.box(s * 0.63 - 0.05, 3.955, s * 0.63 + 0.05, 4.03, LOW - 0.005, LOW + 0.10, "gun", "steel")
        light_gun(p, s * 0.635, 4.42, LOW, 180 - s * 40)
        bow = [(s * (x - 0.014), y, z - 0.004) for x, y, z in p.edge if -5.1 < y < -2.6]
        railing(p, bow, 0.085, 0.42)
        railing(p, [(s * 0.732, y, LOW) for y in (BREAK + 0.02, 4.98)], 0.080, 0.34)
        railing(p, [(s * (INNER + 0.012), y, LOW) for y in (BREAK + 0.02, 4.98)], 0.080, 0.34)
    h = on_deck(-3.10)
    p.box(-0.15, -3.10, 0.15, -2.90, h - 0.02, h + 0.045, "steel", "house_plain")  # stores hatch
    h = on_deck(-4.50)
    p.box(-0.050, -4.56, 0.050, -4.42, h - 0.03, h + 0.11, "house_plain", "steel")
    h = on_deck(-5.02)
    p.bar((0, -5.02, h - 0.01), (0, -5.07, h + 0.28), 0.019, "steel", width_b=0.013)  # jackstaff
