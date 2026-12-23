"""The model cruiser_aviation, built by tools/3d/warships.py, which also paints its texture."""
from carrier_fittings import *
from models.carrier_super import box_launcher, corners, glazing, point_gun, tube_body
from models.cruiser_modern import crane, door
from models.destroyer_missile import clipper_hull, guidance_dish, height_radar, lattice_mast, mirrored_ring, search_radar, tilted, whip
from models.destroyer_modern import closed_mast, cut_wall, leaning_house, louvres, plate, raise_deck, recess

STERN, STEM, WIDE, DECK, UNDER = 6.70, -6.92, 1.56, 0.58, (0.10, 0.62)
# Half breadth: 0 stern to 1 bow, share of the full breadth on deck and on the water
FULL = ((0, 0.90, 0.68), (0.03, 0.92, 0.74), (0.08, 0.95, 0.82), (0.17, 1, 0.92), (0.30, 1, 0.98), (0.50, 1, 0.97), (0.65, 1, 0.84), (0.72, 0.975, 0.70), (0.78, 0.925, 0.55),
        (0.84, 0.825, 0.385), (0.885, 0.70, 0.255), (0.925, 0.54, 0.15), (0.957, 0.355, 0.078), (0.982, 0.175, 0.034), (1, 0.03, 0.012))
LINES = (tuple(FULL[i] for i in range(15) if i not in (1, 4)), tuple(FULL[i] for i in range(15) if i not in (1, 4, 7, 9)), tuple(FULL[i] for i in (0, 3, 6, 8, 10, 12, 14)))
TOP, LOW = 0.885, 0.81  # flight deck and its underside
FRONT, BACK, KINK, SIDE, TAIL = -2.0, 6.58, 4.40, 0.755, 0.675  # hangar: ends, where its sides begin to close in, half breadth there and at the stern
# Edges of the flight deck from bow to stern (y, x); starboard it runs forward under the island
EDGE = {-1: ((-2.30, -0.96), (-2.0, -1.06), (2.30, -1.06), (2.75, -0.90), (5.0, -0.86), (6.0, -0.80), (6.55, -0.756), (6.75, -0.74)),
        1: ((-2.30, -0.34), (-2.0, -0.34), (-2.0, 0.90), (-1.85, 0.99), (-1.2, 1.06), (1.6, 1.06), (4.6, 0.90), (6.0, 0.80), (6.55, 0.756), (6.75, 0.74))}
# Galleries under the overhang: y, breadth, lower edge outside and at the hangar
GALLERY = {-1: ((-2.30, 0.92, 0.77, 0.66), (-1.95, 1.00, 0.74, 0.60), (2.22, 1.00, 0.74, 0.60), (2.66, 0.86, 0.79, 0.72)),
           1: ((-1.95, 0.93, 0.78, 0.68), (-1.2, 1.01, 0.75, 0.60), (0.35, 1.01, 0.75, 0.60), (0.60, 0.97, 0.79, 0.72))}
RUN, HALF = ((6.6, -0.05), (-2.0, 0.628)), 0.31  # middle of the angled deck (y, x), half breadth
SKEW = math.degrees(math.atan2(0.678, 8.6))
SPOTS = (-1.30, 0.10, 1.50, 2.90, 4.30, 5.70)
LIFTS = ((-0.31, 0.07, -0.30, 0.48, 0.004), (-0.74, -0.28, 2.88, 3.68, 0.20))  # x, y, how far the platform is down
BOATS = {1: ((0.80, 1.55), (2.20, 2.95)), -1: ((2.92, 3.67),)}  # openings in the ship's side
X = -0.66  # middle of the island
TUBES = ((0.450, -4.10), (0.535, -3.14))  # pairs of big missile tubes on each side
JETS = ((0.565, -1.24, SKEW, 0), (-0.52, 4.10, 66, 1), (-0.52, 4.52, 66, 1), (-0.51, 4.94, 68, 1), (-0.49, 5.36, 68, 1))
HELICOPTERS = ((0.13, 4.28, SKEW, 0), (-0.56, 2.38, 3, 1), (-0.03, 5.80, SKEW, 0))


def build(sheet, level):
    """Aviation cruiser of 1965 to 2000: missiles and guns on the forecastle, a large island to starboard, an angled flight deck from amidships to the stern."""
    p = docks.Part(sheet)
    near, mid = level == 0, level < 2
    d = clipper_hull(p, level, STERN, STEM, WIDE, DECK, 0.34, LINES[level], UNDER)
    raise_deck(p)

    # After half: hangar, flight deck, what hangs from its edges
    hangar_walls(p, level, d)
    for s in (1, -1):
        gallery(p, s, GALLERY[s])
    flight_deck(p, level)
    markings(p, level)
    leaning_house(p, mirrored_ring((0.56, -2.60), (0.71, -2.45), (0.71, -1.99)), d - 0.02, 0.80, [0.03, 0.03, 0.01, 0, 0.01, 0.03], "house", skip=(3,))
    if mid:
        for s, y0, y1, x0, x1 in ((1, 5.95, 6.45, 0.66, 1.06), (-1, 5.95, 6.45, 0.66, 1.06), (1, -2.50, -2.06, 0.66, 1.04)):
            ledge(p, s, y0, y1, x0, x1, 0.806, 0.20, "nonskid", 0.03, 0.05 if near else 0)
        for x, y, turn in ((0.93, 6.20, 120), (-0.93, 6.20, -120), (0.90, -2.28, 40)):
            point_gun(p, level, x, y, 0.804, turn)
        ledge(p, 1, 5.02, 5.60, 0.68, 1.09, 0.80, 0.20, "nonskid", 0.03)
        box_launcher(p, level, 0.965, 5.31, 0.80, 100)

    # Fore half
    for s in (-1, 1):
        for x, y in TUBES if mid else ((0.49, -3.62),):
            missile_tubes(p, level, s * x, y, d)
    for y, h, r in ((-3.95, 0.15, 0.185), (-3.05, 0.25, 0.185)):  # launchers one above the other
        z = d + p.rise(y)
        p.cylinder(0, y, z - 0.05, z + h, r + 0.03, r, (16, 8, 6)[level], "house_plain", 0.7, cap="deck")
    if mid:
        z = d + p.rise(-5.05)
        p.cylinder(0, -5.05, z - 0.04, z + 0.032, 0.18, 0.172, (16, 8)[level], "steel", 0.4, cap="deck")
        for s in (-1, 1):
            rocket_mortar(p, level, s * 0.185, -5.80, d + p.rise(-5.80) - 0.01, s * 8)

    island(p, level)
    for x, y, turn, folded in JETS:
        jump_jet(p, level, x, y, TOP, turn, folded)
    for x, y, turn, folded in HELICOPTERS:
        rotor_twin(p, level, x, y, TOP, turn, folded)
    if mid:
        rotor_twin(p, level, -0.51, 3.30, TOP - LIFTS[1][4], 0, True)
        crane(p, level, -0.945, 2.10, TOP, 180, 0.62)
    if mid:
        p.box(-0.030, BACK - 0.01, 0.030, 6.725, 0.655, 0.690, "steel")  # foot of the ensign staff
    if near:
        deck_gear(p, d)
        side_gear(p, d)
        for x, y, turn in ((-0.20, 2.35, 30), (-0.22, 4.72, -60)):
            tractor(p, x, y, TOP, turn)
        crash_crane(p, -0.17, -0.92, TOP, 8)
        for x, y, shirt in ((0.32, -0.75, "yellow"), (-0.18, 3.10, "red")):
            p.bar((x, y, TOP), (x, y, TOP + 0.045), 0.022, "dark")
            p.bar((x, y, TOP + 0.043), (x, y, TOP + 0.092), 0.032, shirt, 0.024, width_b=0.022, caps=True)
    return p, {"gun_fore": (0, -5.05, d + 0.032), "missile_fore": (0, -3.95, d + 0.15), "missile_fore_2": (0, -3.05, d + 0.25)}


# Hangar and flight deck

def hangar_walls(p, level, d):
    """Sides and stern of the hangar on the hull: boats in recesses, mooring ports, louvres, doors."""
    z0 = d - 0.012
    p.panel([(-SIDE, FRONT, z0), (SIDE, FRONT, z0), (SIDE, FRONT, LOW + 0.002), (-SIDE, FRONT, LOW + 0.002)], "house_plain")
    for s in (1, -1):
        fore = [(s * SIDE, FRONT, z0), (s * SIDE, KINK, z0), (s * SIDE, KINK, LOW + 0.002), (s * SIDE, FRONT, LOW + 0.002)]
        aft = [(s * SIDE, KINK, z0), (s * TAIL, BACK, z0), (s * TAIL, BACK, LOW + 0.002), (s * SIDE, KINK, LOW + 0.002)]
        fore, aft = ([w[i] for i in ((0, 1, 2, 3) if s > 0 else (1, 0, 3, 2))] for w in (fore, aft))
        if level == 2:
            p.panel(fore, "house_plain")
            p.panel(aft, "house_plain")
            continue
        middle = (FRONT + KINK) / 2
        holes = sorted((*sorted((s * (a - middle), s * (b - middle))), 0.030, 0.232) for a, b in BOATS[s])
        cut_wall(p, fore, holes)
        cut_wall(p, aft, [])
        for hole in holes:
            inside = recess(p, fore, hole, 0.30, back="dark")
            x, y, z = inside((hole[0] + hole[1]) / 2, hole[2], 0.09)
            if level:
                p.box(x - 0.07, y - 0.25, x + 0.07, y + 0.25, z + 0.02, z + 0.14, "house_plain", "orange" if hole is holes[0] else "white")
            else:
                launch(p, x, y, z + 0.022, 0.56, 0.155, "orange" if hole is holes[0] else "white")
            for t in (-0.18, 0.18) if level == 0 else ():
                u = (hole[0] + hole[1]) / 2 + t
                p.bar(inside(u, hole[2] + 0.014, 0.01), inside(u, hole[2] + 0.014, 0.19), 0.026, "yellow")
        if level == 0:
            for hole in holes:
                for z in (hole[2] - 0.014, hole[3]):
                    plate(p, fore, (hole[0] + hole[1]) / 2, z, hole[1] - hole[0] + 0.028, 0.014, "steel")
            for y in (-1.55, 3.85) if s > 0 else (4.05,):
                door(p, fore, s * (y - middle))
            for y in (3.35, 4.12) if s > 0 else (3.86,):
                louvres(p, fore, s * (y - middle), 0.075, 0.26, 0.12, 1)
            for y in (4.95, 5.45):
                louvres(p, aft, s * (y - (KINK + BACK) / 2), 0.060, 0.30, 0.13, 1)
    wall = [(TAIL, BACK, z0), (-TAIL, BACK, z0), (-TAIL, BACK, LOW + 0.002), (TAIL, BACK, LOW + 0.002)]
    if level == 2:
        return p.panel(wall, "house_plain")
    holes = [(-0.58, -0.24, 0.035, 0.205), (-0.13, 0.13, 0.035, 0.205), (0.24, 0.58, 0.035, 0.205)]
    cut_wall(p, wall, holes)
    for hole in holes:
        recess(p, wall, hole, 0.22, back="dark" if hole[0] + hole[1] else "grille")
        if level == 0:
            for z in (hole[2] - 0.014, hole[3]):
                plate(p, wall, (hole[0] + hole[1]) / 2, z, hole[1] - hole[0] + 0.02, 0.014, "steel")


def gallery(p, s, path):
    """Overhang between hangar and deck edge: slanting underside, upright face, closed ends."""
    def at(y, out, low, wall):
        return (SIDE - 0.02, y, wall), (out, y, low), (out, y, LOW + 0.002), (SIDE - 0.02, y, LOW + 0.002)
    for a, b in zip(path, path[1:]):
        a, b = at(*a), at(*b)
        mirrored(p, s, [a[0], b[0], b[1], a[1]], "house_plain")
        mirrored(p, s, [a[1], b[1], b[2], a[2]], "house_plain")
    for q, way in ((path[0], -s), (path[-1], s)):
        ring = [(s * x, y, z) for x, y, z in at(*q)][::way]
        p.face(ring, [p.sheet.uv("house_plain", abs(x) * 0.25, (LOW - z) / 0.4) for x, y, z in ring])


def middle(y):
    """x of the middle of the angled deck."""
    return RUN[0][1] + (RUN[0][0] - y) * (RUN[1][1] - RUN[0][1]) / (RUN[0][0] - RUN[1][0])


def edge_at(s, y, way=0):
    """x of the deck edge just before (-1) or behind (1) y."""
    return float(np.interp(y + way * 1e-6, [q[0] for q in EDGE[s]], [q[1] for q in EDGE[s]]))


def level_of(y):
    return TOP - 0.035 * max(0, (y - 6.55) / 0.20)


def flight_deck(p, level):
    """Steel deck in bands across the ship, the coating of the angled part along its own axis, open over the lowered lift."""
    uv = p.sheet.uv
    wells = LIFTS if level < 2 else ()
    ys = sorted({q[0] for s in EDGE for q in EDGE[s]} | {v for w in wells for v in w[2:4]})
    for a, b in zip(ys, ys[1:]):
        ra, rb = edge_at(-1, a, 1), edge_at(-1, b, -1)
        la, lb = edge_at(1, a, 1), edge_at(1, b, -1)
        if level < 2:
            hole = LIFTS[1] if LIFTS[1][2] <= a < LIFTS[1][3] else None
            for xa, xb, ua, ub in [(ra, rb, hole[0], hole[0]), (hole[1], hole[1], la, lb)] if hole else [(ra, rb, la, lb)]:
                p.panel([(ua, a, level_of(a) - 0.075), (xa, a, level_of(a) - 0.075), (xb, b, level_of(b) - 0.075), (ub, b, level_of(b) - 0.075)], "dark")
        angled = a >= FRONT and level < 2
        cuts = [(ra, rb), (la, lb)]
        if angled:
            cuts[1:1] = [(middle(a) - HALF, middle(b) - HALF), (middle(a) + HALF, middle(b) + HALF)]
            cuts[1:1] = [(w[i], w[i]) for w in wells if w[2] <= a < w[3] for i in (0, 1)]
        at = len(cuts) - 3  # the band of the angled deck
        for i, ((xa, xb), (va, vb)) in enumerate(zip(cuts, cuts[1:])):
            if angled and len(cuts) > 4 and i == 1:
                continue

            def mark(x, y):
                if angled and i == at:
                    return uv("flight", y * 0.0604, 0.5 + (x - middle(y)) / HALF * 0.25)
                return uv("flight", y * 0.046 + 0.37 * (i > at), (x + 1.06) / 2.2)
            ring = [(xa, a), (va, a), (vb, b), (xb, b)]
            p.face([(x, y, level_of(y)) for x, y in ring], [mark(*q) for q in ring])
    for s in (1, -1):
        for (a, u), (b, v) in zip(EDGE[s], EDGE[s][1:]):
            quad = [(u, a, level_of(a) - 0.075), (v, b, level_of(b) - 0.075), (v, b, level_of(b)), (u, a, level_of(a))]
            p.panel(quad if s > 0 else [quad[i] for i in (1, 0, 3, 2)], "steel")
    for y, way in ((EDGE[1][0][0], 1), (EDGE[1][-1][0], -1)):
        x0, x1 = (edge_at(-1, y), edge_at(1, y))[::way]
        p.panel([(x0, y, level_of(y) - 0.075), (x1, y, level_of(y) - 0.075), (x1, y, level_of(y)), (x0, y, level_of(y))], "steel")
    for x0, x1, y0, y1, deep in wells:
        low = TOP - deep
        p.flat(x0, y0, x1, y1, low, "nonskid")
        if deep > 0.1:
            for u, v in (((x0, y1), (x1, y1)), ((x1, y1), (x1, y0)), ((x1, y0), (x0, y0)), ((x0, y0), (x0, y1))):
                p.wall_of(u, v, low, TOP, "house_plain")


def markings(p, level):
    """Lines of the angled deck, landing spots on heat-proof plates burnt by the jets, frames of the lifts."""
    near, z = level == 0, TOP + (0.007 if level == 0 else 0.010)
    a, b = np.array(RUN[0][::-1]) - (0.004, 0), np.array(RUN[1][::-1]) + (-0.008, 0.10)
    along = (b - a) / np.linalg.norm(b - a)
    side = np.array((-along[1], along[0]))
    side = side if side[0] > 0 else -side  # to port
    for s in (-1, 1):
        line(p, a + side * s * HALF, b + side * s * HALF, z, 0.030 if level < 2 else 0.05)
    if level == 2:
        return
    line(p, a - side * HALF, a + side * HALF, z, 0.045)
    n = (10, 8)[level]
    for i, y in enumerate(SPOTS):
        x, r = middle(y), 0.20
        p.at(x, y, 0, SKEW)
        if near:
            p.flat(-0.235, -0.235, 0.235, 0.235, z, "composite")
            blot = [(math.cos(t) * q, math.sin(t) * q * 1.35 + 0.03) for t, q in ((2 * math.pi * k / 9, (0.15, 0.11, 0.17, 0.12, 0.14, 0.16, 0.10, 0.16, 0.12)[(k + 2 * i) % 9]) for k in range(9))]
            p.face([(*q, z + 0.004) for q in blot], [p.sheet.uv("nonskid", 0.3 + u * 0.05, 0.5 + v) for u, v in blot])
        turns = [2 * math.pi * k / n for k in range(n + 1)]
        for t, e in zip(turns, turns[1:]):
            p.panel([(q * math.cos(v), q * math.sin(v), z + 0.008) for q, v in ((r, t), (r, e), (r - 0.024, e), (r - 0.024, t))], "white")
        if near:
            for u, v in ((-0.055, 0), (0.055, 0)):
                line(p, (u, -0.075), (u, 0.075), z + 0.008, 0.020)
            line(p, (-0.046, 0), (0.046, 0), z + 0.008, 0.020)
        p.at()
    for (x0, x1, y0, y1, deep), w in zip(LIFTS, (0.014, 0.022)):
        for u, v in (((x0 - w, y0 - w), (x1 + w, y0 - w)), ((x1 + w, y0 - w), (x1 + w, y1 + w)), ((x1 + w, y1 + w), (x0 - w, y1 + w)), ((x0 - w, y1 + w), (x0 - w, y0 - w))):
            line(p, u, v, z, 0.024, "yellow")
    if not near:
        return
    for y0, y1 in zip((6.5,) + SPOTS[::-1], SPOTS[::-1] + (-1.75,)):  # broken centre line between the spots
        q, r = y0 - 0.26 * (y0 < 6.4), y1 + 0.26 * (y1 > -1.7)
        if q - r > 0.1:
            line(p, (middle(q), q), (middle(r), r), z + 0.001, 0.026, "yellow", 0.14)
    foul = -side * (HALF + 0.055)
    line(p, a + foul, (middle(-1.9) - HALF - 0.055, -1.9), z + 0.002, 0.020, "red", 0.30)
    line(p, (-0.83, 5.9), (-0.86, 3.85), z, 0.018)
    line(p, (-0.30, 5.75), (-0.27, 3.85), z, 0.018, "white", 0.10)


# Weapons

def missile_tubes(p, level, x, y, d, long=0.94, r=0.068, up=14):
    """Pair of big anti-ship missile tubes, mouths forward, on sloping bearers with a blast plate behind; 0.31 broad."""
    z, k = d + p.rise(y), 1
    if level == 2:  # one body for both pairs
        up, k = 8, 2
    fall = d + p.rise(y + long * 0.4) - z, d + p.rise(y - long * 0.4) - z
    p.at(x, y, z)
    c, at, h = r * 1.10, tilted(p, up), r + 0.055 + long / 2 * k * math.sin(math.radians(up))
    if level:
        p.bar(at(0, long / 2 * k, 0, h), at(0, -long / 2 * k, 0, h), 4.2 * r, "house_plain", 2.0 * r, caps=True)
        p.panel([at(u * 1.9 * r, -long / 2 * k - 0.006, w * 0.9 * r, h) for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "white")
        p.box(-1.8 * c, -0.34 * long * k, 1.8 * c, 0.36 * long * k, -0.05, h - 0.06, "steel")
        return p.at()
    turns = [2 * math.pi * (k + 0.5) / 8 for k in range(8)]
    for u in (-c, c):
        def ring(v, k):
            return [at(u + r * k * math.cos(a), -v * long, r * k * math.sin(a), h) for a in turns]
        rows = ((-0.5, 1), (0.42, 1), (0.42, 1.16), (0.50, 1.16))
        for (a, b), strip in zip(zip(rows, rows[1:]), ("house_plain", "steel", "steel")):
            loft(p, ring(*a), ring(*b), strip)
        p.face(ring(-0.5, 1)[::-1], [p.sheet.uv("dark", 0.01 * k, 0.5) for k in range(8)])
        p.face(ring(0.50, 1.16), [p.sheet.uv("white", 0.01 * math.cos(a), 0.5 + 0.4 * math.sin(a)) for a in turns])
    for v, foot in zip((0.30, -0.33), fall):  # bearers
        top = at(0, v * long, -r * 0.86, h)
        p.box(-2.0 * c, top[1] - 0.022, 2.0 * c, top[1] + 0.022, foot - 0.03, top[2] + 0.025, "house_plain", "steel")
    thin(p, [(-2.1 * c, long * 0.50, fall[0] - 0.02), (2.1 * c, long * 0.50, fall[0] - 0.02), (2.1 * c, long * 0.56, 0.20), (-2.1 * c, long * 0.56, 0.20)], "steel")
    p.at()


def rocket_mortar(p, level, x, y, z, turn):
    """Anti-submarine rocket launcher: nine barrels in a horseshoe on a pedestal, pointing to local -y."""
    p.at(x, y, z, turn)
    at, h = tilted(p, 18), 0.145
    if level:
        p.box(-0.04, -0.04, 0.04, 0.04, 0, 0.10, "steel")
        p.bar(at(0, 0.10, 0, h), at(0, -0.13, 0, h), 0.17, "steel", 0.13, caps=True)
        return p.at()
    p.cylinder(0, 0, -0.01, 0.022, 0.095, 0.090, 8, "steel", 0.3, cap="steel")
    p.cylinder(0, 0, 0.02, 0.11, 0.055, 0.040, 6, "house_plain", 0.2)
    p.bar(at(0, 0.05, 0, h), at(0, -0.06, 0, h), 0.085, "gun", 0.075, caps=True)
    for k in range(9):
        a = math.radians(-48 + 276 * k / 8)
        u, w = 0.082 * math.cos(a), 0.072 * math.sin(a)
        p.bar(at(u, 0.11, w, h), at(u, -0.14, w, h), 0.026, "steel")
        p.panel([at(u + i, -0.14, w + j, h) for i, j in ((-0.013, -0.013), (0.013, -0.013), (0.013, 0.013), (-0.013, 0.013))], "dark")
    p.at()


# Island

def island(p, level):
    """Cruiser's superstructure pushed to starboard: three stepped decks, two rows of bridge windows, plated pyramid mast grown
    into a broad funnel, radars on both, illuminators and a twin gun."""
    near, mid = level == 0, level < 2
    a, b, c, e = TOP + 0.22, TOP + 0.42, TOP + 0.575, TOP + 0.725
    lip = 0.022 if mid else 0

    def ring(y0, y1, w, cut, x=X):
        return corners(y0, y1, w, cut, x) if mid else [(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y1), (x - w / 2, y1)]
    first = storey(p, ring(-2.24, 1.96, 0.60, 0.07), 0.80, a, lip=lip)
    storey(p, ring(-2.12, 1.34, 0.53, 0.07), a, b, lip=lip)
    storey(p, ring(-2.17, -1.16, 0.62, 0.14), b, c, "bridge", lip * 1.4, -0.02 if mid else 0, dense=1.35)
    storey(p, ring(-1.14, 1.10, 0.47, 0.06), b, c - 0.006 * mid, lip=lip)
    storey(p, ring(-2.06, -1.28, 0.50, 0.12), c, e, "bridge", lip * 1.2, dense=1.35)
    # Mast and funnel in one mass
    y = closed_mast(p, level, X, -0.72, c - 0.005, 2.08, (0.44, 0.66), (0.15, 0.19), 0.06)
    broad_funnel(p, level, X, 0.14, 0.40, 0.92, c - 0.005, 2.02, 0.10)
    if mid:  # the web that joins them
        leaning_house(p, ring(-0.62, -0.10, 0.25, 0.03), c - 0.005, 1.84, [0.03, 0, 0.02, 0, -0.10, 0, 0.02, 0])
    height_radar(p, level, X, y, 2.08, 0.40, 24)
    lattice_mast(p, level, X, 0.94, c, 1.93, 0.24, 0.13, 2)
    search_radar(p, level, X, 0.94, 1.93, 0.58, 0.21, 150)
    # Illuminators and the gun aft
    p.cylinder(X, -1.72, e - 0.005, e + 0.05, 0.13, 0.12, (12, 8, 5)[level], "house_plain", 0.5, cap="deck")
    guidance_dish(p, level, X, -1.72, e + 0.05, 0.115, 0, 10)
    p.cylinder(X, 1.18, b - 0.005, b + 0.10, 0.115, 0.105, (8, 8, 5)[level], "house_plain", 0.5, cap="deck")
    guidance_dish(p, (1, 2, 2)[level], X, 1.18, b + 0.10, 0.105, 180, 10)
    if mid:
        twin_mount(p, level, X, 1.66, a, 180)
        for s in (-1, 1):
            dome(p, level or 1, X + s * 0.27, -0.78, 1.700, 0.070)
            slab(p, [(X + s * u, v) for u, v in ((0.05, -0.90), (0.34, -0.88), (0.34, -0.68), (0.05, -0.66))], 1.682, 1.702, "deck", "steel")
        leaning_house(p, ring(0.62, 1.06, 0.18, 0.04, X + 0.30), b - 0.02, c + 0.02, -0.012, "bridge", dense=1.35)  # flight control over the deck
        slab(p, grow(ring(0.62, 1.06, 0.18, 0.04, X + 0.30), 0.014), b - 0.040, b - 0.018, "deck", "steel")
        point_gun(p, level, X - 0.18, -1.00, c, -90) if near else None
    if near:
        island_gear(p, y, a, b, c, e, first)


def broad_funnel(p, level, x, y, w, long, z0, z1, rake):
    """Broad casing whose top falls off aft, with a black cap and four uptakes. Adds one place to p.smoke."""
    p.smoke = getattr(p, "smoke", []) + [(x, y + rake, z1 + 0.05)]
    fall = 0.07

    def ring(f, size, lift=0.0):
        flat = corners(y - long / 2 * size, y + long / 2 * size, w * size, 0.10 * size, x) if level < 2 else [(x - w / 2 * size, y - long / 2 * size), (x + w / 2 * size, y - long / 2 * size), (x + w / 2 * size, y + long / 2 * size), (x - w / 2 * size, y + long / 2 * size)]
        return [(u, v + rake * f, z0 + (z1 - z0) * f - fall * f * (v - y + long / 2) / long + lift) for u, v in flat]

    def lid(points, strip):
        p.face(points, [p.sheet.uv(strip, q[1] * 0.05, 0.5 + (q[0] - x) / w * 0.9) for q in points])
    if level == 2:
        loft(p, ring(0, 1), ring(1, 0.86), "funnel")
        return lid(ring(1, 0.86), "dark")
    loft(p, ring(0, 1), ring(0.78, 0.89), "funnel", (1, 0.24))
    loft(p, ring(0.78, 0.89), ring(0.78, 0.94), "dark")
    loft(p, ring(0.78, 0.94), ring(1, 0.90), "funnel", (0.21, 0))
    loft(p, ring(1, 0.90), ring(1, 0.82), "steel")
    loft(p, ring(1, 0.82), ring(1, 0.80, -0.035), "dark")
    lid(ring(1, 0.80, -0.035), "dark")
    for k in range(4):
        v = y + rake + (k - 1.5) * long * 0.185
        top = z1 - fall * (v - y - rake + long / 2) / long
        p.box(x - w * 0.27, v - long * 0.066, x + w * 0.27, v + long * 0.066, top - 0.04, top + 0.030, "steel" if level == 0 else "dark", "dark")
    if level:
        return
    for s in (-1, 1):
        flank = [(x + s * w / 2, y - long / 2 + 0.1, z0), (x + s * w / 2, y + long / 2 - 0.1, z0), (x + s * w / 2 * 0.89, y + long / 2 * 0.89 + rake * 0.78 - 0.09, z0 + (z1 - z0) * 0.78 - 0.05), (x + s * w / 2 * 0.89, y - long / 2 * 0.89 + rake * 0.78 + 0.09, z0 + (z1 - z0) * 0.78)]
        flank = flank if s > 0 else [flank[i] for i in (1, 0, 3, 2)]
        louvres(p, flank, s * 0.02, 0.06, 0.52, 0.12, 2)
        louvres(p, flank, s * 0.10, 0.29, 0.40, 0.09, 1)
        p.bar((x + s * 0.10, y + long * 0.505, z0), (x + s * 0.09, y + long * 0.445 + rake, z1 - 0.03), 0.030, "steel", caps=True)


def island_gear(p, y, a, b, c, e, first):
    """Mast platforms, yards, aerials, rafts, decoys, rails and ladders."""
    for h, w, long in ((1.86, 0.30, 0.34), (2.076, 0.24, 0.27)):
        slab(p, corners(y - 0.02 - long / 2, y - 0.02 + long / 2, w, 0.06, X), h, h + 0.016, "deck", "steel")
    slab(p, [(X - 0.10, y - 0.42), (X + 0.10, y - 0.42), (X + 0.10, y - 0.10), (X - 0.10, y - 0.10)], 1.775, 1.790, "deck", "steel")  # navigation radar
    p.bar((X, y - 0.33, 1.785), (X, y - 0.33, 1.835), 0.034, "dark")
    p.bar((X - 0.16, y - 0.32, 1.855), (X + 0.16, y - 0.34, 1.855), 0.036, "white", caps=True)
    for h, half, back in ((1.955, 0.40, 0.05), (1.80, 0.30, 0.04)):
        yard(p, y + 0.02, h, half, X, back)
        for s in (-1, 1):
            p.cylinder(X + s * half * 0.9, y + 0.02 + back * 0.9, h, h + 0.08, 0.026, 0.020, 6, "white", 0.1, cap="white")
            p.bar((X + s * half * 0.6, y + 0.04, h), (X + s * half * 0.6, y + 0.04, h + 0.12), 0.015, "steel")
            wire(p, (X + s * half * 0.95, y + 0.06, h), (X + s * 0.21, y - 0.30, c + 0.01), 0.012, "dark")
    yard(p, 0.94, 1.80, 0.30, X, 0.04)
    for s in (-1, 1):  # jammers on the flanks of the mast
        for v in (-0.88, -0.62):
            p.box(X + s * 0.165 - 0.055, v - 0.050, X + s * 0.165 + 0.055, v + 0.050, 1.565, 1.665, "gun", "steel")
        # wings of the bridge
        wing = [(X + s * u, v) for u, v in ((0.28, -1.95), (0.40, -1.92), (0.40, -1.68), (0.28, -1.62))][::s]
        slab(p, wing, b - 0.018, b + 0.006, "deck", "steel")
        shield(p, wing, b + 0.006, 0.075, (3,))
        p.bar((X + s * 0.355, -1.84, b + 0.095), (X + s * 0.355, -1.76, b + 0.095), 0.050, "lamp", caps=True)
        whip(p, X + s * 0.20, -1.24, c + 0.15, 0.52, (s * 0.07, 0.05))
        whip(p, X + s * 0.24, 1.88, a, 0.62, (s * 0.10, 0.10))
        dome(p, 1, X + s * 0.17, -1.98, e - 0.002, 0.040)
    for v in (-0.62, -0.17, 0.28):  # rafts in drums on the walk outside the second deck, floats on the deck side
        p.bar((X - 0.288, v - 0.06, a + 0.030), (X - 0.288, v + 0.23, a + 0.030), 0.064, "canister", caps=True)
    p.bar((X + 0.288, -0.80, a + 0.030), (X + 0.288, -0.36, a + 0.030), 0.064, "canister", caps=True)
    for ring, z, high in ((first, a, 0.075),):
        railing(p, [(*q, z) for q in grow(ring, -0.012)], high, 0.52, 1, True)
    ladder(p, (X + 0.335, 1.90, TOP), (X + 0.335, 1.68, a))
    ladder(p, (X - 0.335, -1.20, TOP), (X - 0.335, -0.98, a))
    ladder(p, (X + 0.05, 1.56, a), (X + 0.05, 1.34, b))
    x = X + 0.30
    wall = [(x, -2.17, 0.80), (x, 1.89, 0.80), (x, 1.89, a), (x, -2.17, a)]
    for v, w in ((-1.45, 0.40), (0.20, 0.30)):  # roller doors of the workshops towards the flight deck
        plate(p, wall, v + 0.14, TOP - 0.80, w + 0.03, 0.175, "steel", 0.007)
        plate(p, wall, v + 0.14, TOP - 0.80, w, 0.160, "composite", 0.012, 4)
    p.box(x, 0.98, x + 0.030, 1.12, TOP + 0.02, TOP + 0.15, "red", "steel")  # fire station
    p.box(x, -0.42, x + 0.055, -0.24, TOP - 0.002, TOP + 0.09, "house_plain", "steel")


# Aircraft. Nose to local -y, wheels on z; size is the length

def jump_jet(p, level, x, y, z, turn, folded=False, size=0.66, strip="jet"):
    """Vertical take-off fighter: fat middle with an intake on each side, short drooping wings that fold up, one fin. About 120, 38 and 6 triangles."""
    p.at(x, y, z, turn)

    def at(u, v, w):
        return u * size, v * size, w * size
    wing, high = ((0.055, -0.06), (0.175, 0.04), (0.30, 0.14), (0.30, 0.20), (0.175, 0.18), (0.055, 0.17)), 0.185
    if level == 2:
        roof = at(0, -0.10, 0.23), at(0, 0.44, 0.19)
        for s in (1, -1):
            quad = [at(s * 0.03, -0.48, 0.10), at(s * 0.08, 0.46, 0.10), roof[1], roof[0]]
            p.panel(quad if s > 0 else [quad[i] for i in (1, 0, 3, 2)], strip)
        w = 0.17 if folded else 0.30
        p.panel([at(-w, -0.02, high), at(w, -0.02, high), at(w, 0.18, high), at(-w, 0.18, high)], strip)
        return p.at()
    if level:
        p.bar(at(0, 0.46, 0.165), at(0, -0.20, 0.145), 0.10 * size, strip, 0.09 * size, width_b=0.15 * size, caps=True)
        p.bar(at(0, -0.20, 0.150), at(0, -0.50, 0.130), 0.11 * size, strip, 0.12 * size, width_b=0.02 * size)
    else:
        tube_body(p, at, ((-0.50, 0, 0, 0.130), (-0.40, 0.030, 0.034, 0.138), (-0.24, 0.046, 0.058, 0.148), (0.02, 0.060, 0.064, 0.150), (0.24, 0.046, 0.050, 0.158), (0.48, 0.012, 0.020, 0.178)), strip)
        glazing(p, at, (-0.41, 0.168), (0.036, -0.30, 0.182), (-0.31, 0.240), (-0.14, 0.208))
    for s in (-1, 1):
        if level == 0:
            p.bar(at(s * 0.072, -0.20, 0.145), at(s * 0.050, 0.16, 0.150), 0.056 * size, strip, 0.092 * size, width_b=0.030 * size)
            p.panel([at(s * 0.072 + u, -0.202, 0.145 + v) for u, v in ((-0.026, -0.044), (0.026, -0.044), (0.026, 0.044), (-0.026, 0.044))], "dark")
            blade(p, [at(s * 0.03, 0.33, 0.170), at(s * 0.150, 0.43, 0.150), at(s * 0.150, 0.49, 0.150), at(s * 0.02, 0.47, 0.170)], strip)
            blade(p, [at(s * 0.055, v, h) for v, h in ((0.09, 0), (0.15, 0), (0.14, 0.11), (0.10, 0.11))], "dark")
        flat = [at(s * u, v, high - 0.10 * (u - 0.055)) for u, v in wing]
        if folded:
            blade(p, [flat[i] for i in (0, 1, 4, 5)], strip)
            tip = [at(s * 0.165, v, high + 0.125) for v in (0.14, 0.20)]
            blade(p, [flat[1], flat[4], tip[1], tip[0]], strip)
        else:
            blade(p, flat[:1] + flat[2:4] + flat[5:], strip)
            if level == 0:
                p.bar(at(s * 0.18, 0.02, 0.135), at(s * 0.18, 0.21, 0.135), 0.030 * size, "white", width_b=0.018 * size)
    blade(p, [at(0, v, h) for v, h in ((0.24, 0.19), (0.46, 0.185), (0.50, 0.34), (0.42, 0.34))], strip)
    if level == 0:
        blade(p, [at(0, v, h) for v, h in ((-0.30, 0), (-0.25, 0), (-0.26, 0.10), (-0.29, 0.10))], "dark")
    p.at()


def rotor_twin(p, level, x, y, z, turn, folded=False, size=0.58, strip="helo"):
    """Stubby anti-submarine helicopter with two rotors on one mast, a radar under its nose and three fins; folded lays the blades aft.
    About 125, 40 and 8 triangles."""
    p.at(x, y, z, turn)

    def at(u, v, w):
        return u * size, v * size, w * size
    if level:
        p.bar(at(0, 0.18, 0.16), at(0, -0.44, 0.14), 0.18 * size, "house_plain", 0.20 * size, width_b=0.13 * size, caps=True)
        if level == 1:
            p.bar(at(0, 0.18, 0.20), at(0, 0.52, 0.20), 0.08 * size, "house_plain", caps=True)
            p.bar(at(0, -0.18, 0.28), at(0, 0.10, 0.28), 0.09 * size, "steel", 0.06 * size, caps=True)
            blade(p, [at(-0.16, 0.44, 0.22), at(0.16, 0.44, 0.22), at(0.16, 0.52, 0.22), at(-0.16, 0.52, 0.22)], "jet")
        return p.at()
    hoops = [[at(a * w, v, h) for a, h in ((1, low), (1, top), (0.62, roof), (-0.62, roof), (-1, top), (-1, low))]
             for v, w, low, top, roof in ((-0.46, 0.052, 0.080, 0.130, 0.150), (-0.32, 0.096, 0.060, 0.170, 0.245), (0.16, 0.096, 0.060, 0.190, 0.265), (0.50, 0.024, 0.165, 0.205, 0.225))]
    uv = p.sheet.uv
    for i, (a, b) in enumerate(zip(hoops, hoops[1:])):
        for k in range(6):
            j, (s0, s1) = (k + 1) % 6, ((0.065, 0.12), (0, 0.0625), (0.07, 0.12))[i]
            t = (0.95, 0.1) if k == 0 else (0.1, 0.95) if k == 4 else (0.05, 0.12)
            p.face([a[k], b[k], b[j], a[j]], [uv("canopy" if i == 0 and k in (1, 2, 3) else strip, u, v) for u, v in ((s0, t[0]), (s1, t[0]), (s1, t[1]), (s0, t[1]))])
    p.panel([hoops[0][i] for i in (5, 0, 1, 4)], "canopy")
    p.panel([hoops[0][i] for i in (4, 1, 2, 3)], "canopy")
    p.cylinder(0, -0.30 * size, 0.020 * size, 0.066 * size, 0.050 * size, 0.062 * size, 6, "white", 0.1)
    p.bar(at(0, -0.22, 0.285), at(0, 0.12, 0.275), 0.105 * size, "house_plain", 0.060 * size, width_b=0.060 * size, caps=True)
    p.bar(at(0, -0.07, 0.30), at(0, -0.07, 0.445), 0.030 * size, "dark")
    for h, first in ((0.355, 30), (0.430, 90)):
        for k in range(3):
            a = math.radians((78, 90, 102)[k] + (first - 60) * 0.06 if folded else first + 120 * k)
            c, e, r = math.cos(a), math.sin(a), 0.56
            blade(p, [at(c * u - e * w, -0.07 + e * u + c * w, h - (0.03 if u > 0.1 else 0)) for u, w in ((0, -0.014), (r, -0.017), (r, 0.017), (0, 0.014))], "dark")
    blade(p, [at(-0.17, 0.43, 0.205), at(0.17, 0.43, 0.205), at(0.17, 0.51, 0.205), at(-0.17, 0.51, 0.205)], "jet")
    for s in (-1, 1):
        blade(p, [at(s * 0.17, v, h) for v, h in ((0.40, 0.13), (0.52, 0.13), (0.55, 0.33), (0.46, 0.33))], "jet")
        for v, u in ((-0.36, 0.055), (0.10, 0.115)):
            blade(p, [at(s * u, v + q, h) for q, h in ((-0.03, 0), (0.03, 0), (0.03, 0.09), (-0.03, 0.09))], "dark")
    p.at()


# Gear

def deck_gear(p, d):
    """Forecastle: anchors, capstans, breakwater, bollards, hatches, ventilators, rails."""
    def on_deck(y):
        return d + p.rise(y)

    def rim(y):
        return float(np.interp(-y, [-q[1] for q in p.edge], [q[0] for q in p.edge])) - 0.016
    for s in (-1, 1):
        flip = np.array((s, 1, 1))
        a, b = p.side(-5.95, 0.84, 0.012), p.side(-5.95, 0.64, 0.018)  # anchor
        p.bar(a * flip, b * flip, 0.040, "dark", caps=True)
        for w in (-1, 1):
            p.bar(b * flip, p.side(-5.95 + w * 0.090, 0.73, 0.022) * flip, 0.044, "dark", width_b=0.020, caps=True)
        h = on_deck(-6.10)
        p.cylinder(s * 0.115, -6.10, h - 0.02, h + 0.070, 0.040, 0.050, 8, "dark", 0.2, cap="steel")  # capstan
        q = [(s * u, v, on_deck(v) + 0.010) for u, v in ((0.115, -6.14), (0.15, -6.34))]
        p.bar(*q, 0.030, "mast", 0.018, caps=True)
        a, b = on_deck(-5.60) - 0.015, on_deck(-5.46) - 0.015  # breakwater
        thin(p, [(0, -5.60, a), (s * 0.43, -5.46, b), (s * 0.43, -5.485, b + 0.070), (0, -5.635, a + 0.080)], "house_plain")
        for x, y in ((0.20, -6.24),):
            bollards(p, s * x, y, on_deck(y))
        for x, y, w, l in ((0.31, -4.86, 0.055, 0.07),):  # hatches
            p.box(s * x - w, y - l, s * x + w, y + l, on_deck(y) - 0.03, on_deck(y) + 0.030, "steel", "house_plain")
        railing(p, [(s * rim(y), float(y), DECK + p.rise(y) - 0.006) for y in (-6.86, -6.45, -5.8, -4.9, -2.64)], 0.085, 0.56)
        ladder(p, (s * 0.20, -2.80, d + 0.05), (s * 0.20, -2.585, 0.80))
    h = p.edge[-1][2]
    p.bar((0, -6.80, on_deck(-6.80) - 0.01), (0, -6.84, h + 0.24), 0.020, "steel", width_b=0.013)  # jackstaff
    p.box(-0.34, -2.40, 0.30, -2.12, 0.79, 0.835, "steel", "nonskid")  # reloading hatch
    thin(p, [(-0.33, -1.985, TOP), (0.88, -1.985, TOP), (0.88, -2.03, TOP + 0.075), (-0.33, -2.03, TOP + 0.075)], "house_plain")  # wind screen before the flight deck


def side_gear(p, d):
    """Nets and struts along the flight deck, raft drums under its edge, landing lights, whips."""
    for s, y0, y1, fields in ((1, -1.80, -1.22, 1), (1, -1.18, 1.58, 3), (1, 1.62, 4.56, 3), (-1, 2.78, 4.96, 3), (-1, 5.02, 5.90, 1)):
        for k in range(fields):
            a, b = (y0 + (y1 - y0) * (k + t) / fields for t in (0.02, 0.98))
            quad = [(edge_at(s, a) - s * 0.004, a, TOP - 0.045), (edge_at(s, b) - s * 0.004, b, TOP - 0.045), (edge_at(s, b) + s * 0.075, b, TOP - 0.012), (edge_at(s, a) + s * 0.075, a, TOP - 0.012)]
            thin(p, quad, "net")
            p.bar(quad[3], quad[2], 0.016, "steel")
    for s, ys in ((1, (0.68, 1.66, 2.08, 3.08, 3.62, 4.24)), (-1, (2.80, 3.78, 4.30))):  # frames that carry the overhang
        for y in ys:
            p.bar((s * (SIDE - 0.01), y, d + 0.05), (edge_at(s, y) - s * 0.05, y, LOW - 0.002), 0.034, "steel")
    for s, y0, y1 in ((1, -1.05, -0.55), (1, -0.30, 0.20), (-1, -1.75, -1.25), (-1, -0.90, -0.40), (-1, 0.10, 0.60), (-1, 1.30, 1.80)):
        x = s * ((1.01 if s > 0 else 1.00) + 0.020)
        p.bar((x + s * 0.018, y0, 0.775), (x + s * 0.018, y1, 0.775), 0.066, "canister", caps=True)
    y = 2.62  # landing lights on their stage
    slab(p, [(0.94, y - 0.16), (1.13, y - 0.16), (1.13, y + 0.14), (0.94, y + 0.14)], TOP - 0.070, TOP - 0.048, "nonskid", "steel")
    p.box(1.035, y - 0.03, 1.115, y + 0.03, TOP - 0.05, TOP + 0.10, "dark", "steel")
    p.panel([(1.105, y + 0.033, TOP - 0.02), (1.045, y + 0.033, TOP - 0.02), (1.045, y + 0.033, TOP + 0.09), (1.105, y + 0.033, TOP + 0.09)], "lamp")
    for s, y in ((1, -1.55), (1, 1.85), (1, 3.60), (-1, 5.70)):  # whips folded outwards
        x = edge_at(s, y)
        p.bar((x - s * 0.004, y, TOP - 0.04), (x + s * 0.06, y, TOP + 0.50), 0.018, "steel", width_b=0.012)
    for s in (-1, 1):
        for y in (0.30, 3.30):  # ports for pilots and stores in the hull
            flip = np.array((s, 1, 1))
            wall = [p.side(v, k) * flip for v, k in ((y - s * 0.2, 0.42), (y + s * 0.2, 0.42), (y + s * 0.2, 0.73), (y - s * 0.2, 0.73))]
            plate(p, wall, 0, 0.014, 0.170, 0.130, "steel", 0.006)
            plate(p, wall, 0, 0.022, 0.152, 0.114, "house_plain", 0.011)
