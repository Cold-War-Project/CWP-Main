"""The model carrier_ultra, built by tools/3d/warships.py, which also paints its texture."""
from carrier_fittings import *
from light_fittings import drum
from models.arsenal import beam_weapon
from models.carrier_super import bomb_cart, box_launcher, corners, deck_helicopter, glazing, point_gun, radar_plane, tube_body
from models.destroyer_modern import closed_mast, cut_wall, leaning_house, louvres, plate, radar_panel, recess, rigid_boat, roller_door
from models.frigate_modern import door

TOP, LOW, SILL, SHELF = 1.05, 0.95, 0.47, 0.74  # flight deck, its underside, hangar deck, launcher platforms
# Hull from stern to bow: y at the deck and at the water, half breadth at the deck and at the water
SHELL = ((7.80, 7.60, 0.90, 0.72), (7.35, 7.25, 0.97, 0.82), (6.20, 6.15, 1.01, 0.93), (4.90, 4.90, 1.02, 1.0), (-3.90, -3.90, 1.02, 0.99), (-4.90, -4.72, 1.01, 0.80),
         (-5.70, -5.42, 0.965, 0.58), (-6.40, -6.02, 0.87, 0.39), (-7.00, -6.54, 0.73, 0.245), (-7.45, -6.92, 0.565, 0.14), (-7.75, -7.16, 0.38, 0.072), (-7.93, -7.30, 0.19, 0.03), (-8.00, -7.36, 0.035, 0.012))
SKIN = ((0.07, 0, 0), (0.27, 0.08, 0.22), (SILL, 0.24, 0.44), (0.70, 0.54, 0.70), (LOW, 1, 1))  # rows of plating: height, share of the flare, share of the rake
# Edges of the flight deck from bow to stern (y, distance from the middle); the notches take the lifts
EDGE = {-1: ((-8.10, 0.78), (-7.92, 0.84), (-5.60, 1.08), (-4.40, 1.44), (-3.75, 1.60), (-3.75, 1.12), (-2.35, 1.12), (-2.35, 1.66), (-0.15, 1.66), (-0.15, 1.12), (1.25, 1.12),
             (1.25, 1.68), (4.55, 1.68), (5.50, 1.36), (6.10, 1.24), (7.85, 1.14), (8.10, 1.10)),
        1: ((-8.10, 0.80), (-7.92, 0.86), (-5.70, 1.12), (-4.70, 1.36), (-3.30, 1.82), (-1.88, 1.82), (-1.66, 2.04), (2.60, 2.04), (3.40, 1.88), (3.95, 1.82), (3.95, 1.12),
            (5.35, 1.12), (5.35, 1.66), (6.20, 1.44), (7.85, 1.30), (8.10, 1.26))}
LIFTS = ((-1, -3.75, -2.35, TOP, 1.70), (-1, -0.15, 1.25, SILL + 0.02, 1.74), (1, 3.95, 5.35, TOP, 1.88))  # side, y, height of the platform, its outer edge
WALKS = {-1: ((-7.20, -5.62), (-4.92, -3.79), (-2.31, -0.19), (1.29, 6.08)), 1: ((-7.20, -5.96), (-5.14, -2.92), (-1.62, 3.42), (5.39, 6.95))}
# The landing area: y and x of its ends, half breadth
RUN, HALF = ((7.80, 0.06), (-3.20, 1.22)), 0.42
SKEW = math.degrees(math.atan2(1.16, 11.0))
CATS = ((-0.48, -4.00, -0.40, -7.90, 1), (0.48, -4.00, 0.40, -7.90, 0), (0.72, 1.85, 1.13, -3.10, 1), (1.44, 1.05, 1.73, -2.95, 0))  # start, end, deflector raised
# Air wing: x, y, turn, wings folded
FIGHTERS = ((-0.48, -4.42, 0, 0), (0.76, 1.42, 6, 0), (-0.34, -2.62, 24, 0), (-0.12, 1.12, 14, 0),
            (-1.24, -3.32, 64, 1), (-1.24, -2.82, 64, 1), (-1.24, -2.02, 64, 1), (-1.24, -1.52, 64, 1), (-1.24, -1.02, 64, 1), (-1.24, -0.52, 64, 1),
            (-1.26, 1.58, 64, 1), (-1.26, 2.06, 64, 1), (-1.24, 4.20, 64, 1), (-1.18, 4.69, 66, 1), (-1.02, 5.18, 68, 1), (-0.90, 5.67, 72, 1), (-0.82, 6.16, 78, 1), (-0.78, 6.65, 82, 1),
            (-0.76, 7.13, 86, 1), (1.58, 2.42, -64, 1), (1.56, 2.91, -64, 1), (1.46, 4.40, -66, 1), (1.46, 4.90, -66, 1))
WINGS = ((0.48, -4.36, 0, 0), (1.45, 0.72, 4, 0), (-0.40, 4.02, 60, 1), (-0.42, 4.50, 60, 1), (-0.44, 4.98, 62, 1), (-1.14, -4.30, 30, 1), (-0.98, -4.84, 24, 1))
TANKERS = ((0.34, -2.85, 16, 1), (1.48, 3.44, -66, 1), (1.12, 7.10, -60, 1))
CREW = [(x, y, shirt) for shirt, spots in (("yellow", ((-0.04, -4.62), (0.92, -4.70), (0.02, -2.20), (-0.60, 0.92))), ("red", ((-0.84, -2.25), (-0.80, -2.18), (-0.66, 3.90))),
                                           ("white", ((-0.90, -3.86), (0.10, -3.80), (1.40, 6.92))), ("raft", ((0.0, -5.0), (0.62, 0.78), (-0.72, 1.36)))) for x, y in spots]


def build(sheet, level):
    """Electric carrier of about 2015 to 2046: broad angled deck, four electromagnetic catapults, faceted island far aft with
    fixed radar faces, three deck-edge lifts, stealth fighters and tailless drones."""
    p = docks.Part(sheet)
    near, mid = level == 0, level < 2
    p.rise = lambda y: 0
    shell(p, level)
    stern(p, level)
    for s in (1, -1):
        for path in galleries(s):
            gallery(p, s, path)
    flight_deck(p, level)
    markings(p, level)
    for lift in LIFTS:
        lift_at(p, level, *lift)
    citadel(p, level, -1.29)

    # Launcher platforms, weapons and gear along the edges
    ledge(p, 1, -2.86, -1.94, 1.55, 2.34, SHELF, 0.26, "nonskid", 0.05)
    ledge(p, -1, 6.12, 7.08, 0.95, 1.76, SHELF, 0.30, "nonskid", 0.05)
    if mid:
        for s, y0, y1, x0, x1 in ((-1, -5.56, -4.98, 0.94, 1.52), (1, -5.90, -5.20, 0.92, 1.56), (1, 7.02, 7.62, 0.90, 1.66), (-1, 7.24, 7.74, 0.86, 1.42)):
            ledge(p, s, y0, y1, x0, x1, 0.86, 0.26, "nonskid", 0.04, 0.05 if near else 0)
        beam_weapon(p, level, -1.36, -5.27, 0.862, -50)
        beam_weapon(p, level, 1.50, 7.32, 0.862, 125)
        box_launcher(p, level, 1.40, -5.55, 0.86, 45)
        point_gun(p, level, -1.29, 7.49, 0.86, -140)
        for s in (1, -1):
            for span in WALKS[s]:
                walkway(p, level, s, *span)
    if near:
        edge_gear(p)
        hull_gear(p)

    # Air wing
    for x, y, turn, folded in FIGHTERS if mid else FIGHTERS[:4] + FIGHTERS[5::2]:
        stealth_jet(p, level, x, y, TOP, turn, folded)
    for y in (0.24, 0.86):  # on the lowered lift, half inside the hangar
        stealth_jet(p, level, -1.33, y, SILL + 0.02, 90, True)
    for x, y, turn, folded in WINGS if mid else WINGS[:-1]:
        wing_drone(p, level, x, y, TOP, turn, folded)
    for x, y, turn, folded in TANKERS if near else TANKERS[:mid]:
        tanker_drone(p, level, x, y, TOP, turn, folded)
    radar_plane(p, level, -0.10, -1.42, TOP, 18)
    tiltrotor(p, level, -0.26, 0.05, TOP, 12)
    if mid:
        radar_plane(p, level, -0.52, 1.98, TOP, 52, folded=True)
        tiltrotor(p, level, 1.10, 6.05, TOP, -20)
        deck_helicopter(p, level, 1.16, -4.22, TOP, -26, folded=True)
    if near:
        deck_helicopter(p, level, -0.72, 2.80, TOP, 10, folded=True)
        for x, y, turn in ((-0.62, 0.70, 10), (-0.52, -2.02, 70), (-0.12, 4.28, 200), (-0.78, 3.34, 90), (1.12, 3.78, 30)):
            tractor(p, x, y, TOP, turn)
        crash_crane(p, -0.44, 3.42, TOP, 32)
        crash_truck(p, -0.80, 0.30, TOP, 0)
        for x, y, turn in ((-0.76, -1.78, 60), (-0.80, 3.78, 75), (0.94, -3.62, 10)):
            bomb_cart(p, x, y, TOP, turn)
        for x, y, shirt in CREW:
            p.box(x - 0.011, y - 0.011, x + 0.011, y + 0.011, TOP, TOP + 0.045, "dark")
            p.box(x - 0.017, y - 0.013, x + 0.017, y + 0.013, TOP + 0.044, TOP + 0.092, shirt)
    return p, {"missile_fore": (2.14, -2.4, SHELF), "missile_aft": (-1.58, 6.6, SHELF)}


# Hull and flight deck

def shell_at(y, z):
    """Point of the port side: y counts at the deck."""
    q = [np.interp(-y, [-r[0] for r in SHELL], [r[i] for r in SHELL]) for i in (1, 2, 3)]
    flare, rake = (np.interp(z, [r[0] for r in SKIN], [r[i] for r in SKIN]) for i in (1, 2))
    return q[2] + (q[1] - q[2]) * flare, q[0] + (y - q[0]) * rake, z


def shell(p, level):
    """Smooth hull in two strakes up to the flight deck, open to the hangar at the lifts, with a bulb under the stem."""
    uv, rows = p.sheet.uv, [r[0] for r in SKIN[::2 if level else 1]]
    ys = [r[0] for r in SHELL][::2 if level == 2 else 1]

    def mark(z, upper):
        return 0.88 - (z - SILL) / (LOW - SILL) * 0.85 if upper else 1 - (z - 0.07) / (SILL - 0.07) * 0.95
    for s in (1, -1):
        gaps = [q[1:3] for q in LIFTS if q[0] == s]
        cuts = sorted({*ys, *(v for g in gaps for v in g)}, reverse=True)
        for a, b in zip(cuts, cuts[1:]):  # b lies nearer the bow
            low = [(q[0] * 0.95, q[1], -0.06) for q in (shell_at(a, 0.07), shell_at(b, 0.07))]
            quads = [([(0, low[1][1], -0.40), (0, low[0][1], -0.40), low[0], low[1]], "boot", (1, 1, 0.5, 0.5))] * (level < 2)
            quads += [([low[1], low[0], shell_at(a, 0.07), shell_at(b, 0.07)], "boot", (0.5, 0.5, 0, 0))]
            for z0, z1 in zip(rows, rows[1:]):
                if z0 < SILL or not any(g[0] < (a + b) / 2 < g[1] for g in gaps):
                    t0, t1 = mark(z0, z0 >= SILL), mark(z1, z0 >= SILL)
                    quads.append(([shell_at(b, z0), shell_at(a, z0), shell_at(a, z1), shell_at(b, z1)], "side_plain", (t0, t0, t1, t1)))
            for quad, strip, marks in quads:
                ring = [((s * x, y, z), uv(strip, -y * 0.075 + s * 0.13, t)) for (x, y, z), t in zip(quad, marks)][::s]
                p.face([q[0] for q in ring], [q[1] for q in ring])
        for y0, y1 in gaps:
            hangar_mouth(p, level, s, y0, y1)
    for z0, z1 in zip([-0.06] + rows, rows):  # stem
        (a, u, _), (b, v, _) = shell_at(SHELL[-1][0], z0), shell_at(SHELL[-1][0], z1)
        p.panel([(-a, u, z0), (a, u, z0), (b, v, z1), (-b, v, z1)], "side_plain" if z0 > 0 else "boot", rows=(0.1, 0.5) if z0 > 0 else (0, 0.5))
    if level < 2:
        hoops = [[(r * math.cos(a), v, r * math.sin(a) - 0.075) for a in (math.pi * k / 4 for k in range(8))] for v, r in ((-7.10, 0.115), (-7.52, 0.105), (-7.66, 0.055))]
        for a, b in zip(hoops, hoops[1:]):
            loft(p, a, b, "antifoul")
        p.face(hoops[-1], [uv("antifoul", 0.01 * k, 0.5) for k in range(8)])


def hangar_mouth(p, level, s, y0, y1):
    """Opening from the hangar to a lift: frame, folding doors pushed aside, the lit hangar behind."""
    x, v, head, a, b = 1.02, 0.45, LOW - 0.075, y0 + 0.07, y1 - 0.07
    if level == 2:
        return mirrored(p, s, [(x, y0, SILL), (x, y1, SILL), (x, y1, LOW), (x, y0, LOW)], "dark")
    mirrored(p, s, [(x, y0, head), (x, y1, head), (x, y1, LOW), (x, y0, LOW)], "steel")
    for u, w in ((y0, a), (b, y1)):
        mirrored(p, s, [(x, u, SILL), (x, w, SILL), (x, w, head), (x, u, head)], "steel")
    for u, w in ((a, a + 0.12), (b - 0.12, b)) if level == 0 else ():  # folded leaves of the door
        mirrored(p, s, [(x - 0.05, u, SILL), (x - 0.05, w, SILL), (x - 0.05, w, head), (x - 0.05, u, head)], "grille")
    mirrored(p, s, [(x, a, SILL), (v, a, SILL), (v, a, head), (x, a, head)], "house_plain")
    mirrored(p, s, [(v, b, SILL), (x, b, SILL), (x, b, head), (v, b, head)], "house_plain")
    mirrored(p, s, [(v, a, SILL), (v, b, SILL), (v, b, head), (v, a, head)], "house")
    mirrored(p, s, [(v, y0, SILL + 0.003), (1.03, y0, SILL + 0.003), (1.03, y1, SILL + 0.003), (v, y1, SILL + 0.003)], "nonskid")
    mirrored(p, s, [(x, a, head), (v, a, head), (v, b, head), (x, b, head)], "dark")


def stern(p, level):
    """Transom in two storeys with the mooring deck, engine test bay and boat door."""
    def wall(z0, z1):
        (a, u, _), (b, v, _) = shell_at(SHELL[0][0], z0), shell_at(SHELL[0][0], z1)
        return [(a, u, z0), (-a, u, z0), (-b, v, z1), (b, v, z1)]
    p.panel(wall(-0.06, 0.07), "boot", rows=(0, 0.5))
    low, high = wall(0.07, SILL), wall(SILL, LOW)
    if level == 2:
        p.panel(low, "side_plain")
        p.panel(high, "house_plain")
        return p.panel([(0.6, 7.74, 0.56), (-0.6, 7.74, 0.56), (-0.6, 7.79, 0.84), (0.6, 7.79, 0.84)], "dark")
    holes = [(-0.76, -0.40, 0.09, 0.34), (-0.32, 0.32, 0.03, 0.38), (0.40, 0.76, 0.09, 0.34)]
    cut_wall(p, high, holes)
    for hole in holes:
        recess(p, high, hole, 0.34, back="house" if level == 0 else "dark")
    holes = [(-0.55, -0.20, 0.06, 0.30), (0.02, 0.56, 0.05, 0.32)]
    cut_wall(p, low, holes)
    for hole, down in zip(holes, (0.25, 0.85)):
        recess(p, low, hole, 0.24, back="dark")
        roller_door(p, level, low, hole, down, 6)
    if level:
        return
    for x0, x1, z0, z1 in ((-0.76, -0.40, 0.09, 0.34), (0.40, 0.76, 0.09, 0.34)):
        for z in (z0 - 0.014, z1):
            plate(p, high, (x0 + x1) / 2, z, x1 - x0 + 0.028, 0.014, "steel")
    y = shell_at(SHELL[0][0], SILL)[1] - 0.02
    railing(p, [(0.31, y, SILL + 0.03), (-0.31, y, SILL + 0.03)], 0.08, 0.21, 2)
    for x in (-0.56, 0.56):
        bollards(p, x, y - 0.09, SILL + 0.10)
    drum(p, (-0.10, y - 0.05, SILL + 0.13), (-0.10, y - 0.29, SILL + 0.13), 0.055, "steel", "dark", 8)  # engine on its test stand
    p.box(-0.15, y - 0.27, -0.05, y - 0.07, SILL + 0.028, SILL + 0.085, "crane", "steel")


def galleries(s):
    """Overhang under the deck edge as (y, breadth, lower edge outside and at the hull), broken by the lifts."""
    paths = [[]]
    for y, x in EDGE[s]:
        if paths[-1] and x < 1.13 and paths[-1][-1][0] == y or x < 1.13 and abs(y) < 5.5:
            paths += [[]] * bool(paths[-1])
        elif -5.8 < y < 6.3:
            out = min(max((x - 1.10) / 0.5, 0), 1)
            paths[-1].append((y, x - 0.07, 0.89 - 0.17 * out, 0.86 - 0.50 * min(max(x - 1.06, 0) / 0.9, 1)))
    return [path for path in paths if len(path) > 1]


def gallery(p, s, path):
    """Slanting underside, upright face, closed ends."""
    def at(y, out, z1, z0):
        return (shell_at(y, z0)[0] - 0.02, y, z0), (out, y, z1), (out, y, LOW), (0.92, y, LOW)
    for a, b in zip(path, path[1:]):
        (ia, oa, ta, _), (ib, ob, tb, _) = at(*a), at(*b)
        mirrored(p, s, [ia, ib, ob, oa], "house_plain")
        mirrored(p, s, [oa, ob, tb, ta], "house_plain")
    for q, way in ((path[0], s), (path[-1], -s)):
        ring = [(s * x, y, z) for x, y, z in at(*q)][::way]
        p.face(ring, [p.sheet.uv("house_plain", abs(x) * 0.25, (LOW - z) / 0.6) for x, y, z in ring])


def edge_at(s, y, way=0):
    """Distance of the deck edge from the middle, just before (-1) or behind (1) a notch."""
    return float(np.interp(y + way * 1e-6, [q[0] for q in EDGE[s]], [q[1] for q in EDGE[s]]))


def middle(y):
    """x of the centre line of the landing area."""
    return RUN[0][1] + (RUN[0][0] - y) * (RUN[1][1] - RUN[0][1]) / (RUN[0][0] - RUN[1][0])


def level_of(y):
    """Height of the flight deck, rounded down at both ends."""
    return TOP - 0.03 * max(0, (-7.92 - y) / 0.18) - 0.06 * max(0, (y - 7.85) / 0.25)


def flight_deck(p, level):
    """Steel deck in bands across the ship; the coating of the landing area runs along its own axis."""
    uv = p.sheet.uv
    ys = sorted({q[0] for s in EDGE for q in EDGE[s]} | {RUN[1][0]})
    for a, b in zip(ys, ys[1:]):
        rim = [(-edge_at(-1, a, 1), a), (edge_at(1, a, 1), a), (edge_at(1, b, -1), b), (-edge_at(-1, b, -1), b)]
        if level < 2:
            p.panel([(x, y, LOW + level_of(y) - TOP) for x, y in rim[::-1]], "dark")
        aft = a >= RUN[1][0] and level < 2
        cuts = [[rim[0][0], rim[3][0]], [rim[1][0], rim[2][0]]]
        cuts[1:1] = [[middle(a) - HALF, middle(b) - HALF], [middle(a) + HALF, middle(b) + HALF]] if aft else [[0, 0]] * (level < 2)
        for i, ((xa, xb), (va, vb)) in enumerate(zip(cuts, cuts[1:])):
            ring = [(xa, a), (va, a), (vb, b), (xb, b)]
            if aft and i == 1:
                marks = [uv("flight", y * 0.0604, 0.5 + (x - middle(y)) / HALF * 0.25) for x, y in ring]
            else:
                marks = [uv("flight", y * 0.029, (x + 1.7) / 3.8) if level == 2 else uv("flight", y * 0.0406 + 0.41 * i, (x + (0.1 if i else 1.75)) / 2.5) for x, y in ring]
            p.face([(x, y, level_of(y)) for x, y in ring], marks)
    for s in (1, -1):
        for (a, u), (b, v) in zip(EDGE[s], EDGE[s][1:]):
            mirrored(p, s, [(u, a, level_of(a) - 0.10), (v, b, level_of(b) - 0.10), (v, b, level_of(b)), (u, a, level_of(a))], "steel")
    for i, way in ((0, 1), (-1, -1)):
        (y, u), (_, v) = EDGE[1][i], EDGE[-1][i]
        x0, x1 = (-v, u)[::way]
        p.panel([(x0, y, level_of(y) - 0.10), (x1, y, level_of(y) - 0.10), (x1, y, level_of(y)), (x0, y, level_of(y))], "steel")


def markings(p, level):
    near, z = level == 0, TOP + (0.007 if level == 0 else 0.010)
    a, b = np.array(RUN[0][::-1]), np.array(RUN[1][::-1])
    along = (b - a) / np.linalg.norm(b - a)
    side = np.array((-along[1], along[0]))  # to port
    for s in (-1, 1):
        line(p, a + side * s * HALF, b + side * s * HALF, z, 0.034 if level < 2 else 0.05)
    line(p, a - side * HALF, a + side * HALF, z, 0.06)
    if level == 2:
        return
    line(p, a + along * 0.2, a + along * 5.2, z, 0.034, "yellow", 0.30 if near else 0.9)
    for off, strip, dash in ((0.075, "red", 0), (0.115, "white", 0.12)):
        if near or strip == "red":
            line(p, a - side * (HALF + off), b - side * (HALF + off), z, 0.024, strip, dash)
    for x0, y0, x1, y1, up in CATS:
        line(p, (x0, y0 + 0.10), (x1, y1), z, 0.110, "steel")  # trough of the linear motor
        turn = SKEW * 0.6 if y0 > 0 else 0
        if near:
            line(p, (x0, y0 + 0.06), (x1, y1 + 0.04), z + 0.008, 0.022, "dark")
            for w in (-0.075, 0.075):
                line(p, (x0 + w, y0 + 0.10), (x1 + w, y1), z, 0.014, "yellow")
            p.box(x0 - 0.024, y0 - 0.05, x0 + 0.024, y0 + 0.03, TOP + 0.014, TOP + 0.034, "steel")  # shuttle
        p.at(x0, y0 + 0.42, TOP, turn)
        deflector(p, level, up)
        p.at()
    for s in (-1, 1):  # safe parking lines at the bow
        line(p, (s * 0.88, -5.0), (s * 0.74, -7.85), z, 0.026)
    if not near:
        return
    for k in range(3):  # arrester wires with their sheaves
        q = a + along * (1.70 + 0.46 * k)
        line(p, q - side * (HALF + 0.03), q + side * (HALF + 0.03), z + 0.012, 0.015, "dark")
        for s in (-1, 1):
            x, y = q + side * s * (HALF + 0.05)
            p.box(x - 0.028, y - 0.035, x + 0.028, y + 0.035, TOP, TOP + 0.022, "yellow")
    for s, y0, y1, h, out in LIFTS:
        for u, v in (((1.14, y0 + 0.03), (out - 0.02, y0 + 0.03)), ((out - 0.02, y1 - 0.03), (1.14, y1 - 0.03)), ((1.09, y1), (1.09, y0))):
            line(p, (s * u[0], u[1]), (s * v[0], v[1]), (TOP if u[0] < 1.1 else h) + 0.012, 0.024, "yellow")
    for x, y in ((-0.72, 1.58), (-0.72, -0.62), (0.10, -3.98)):  # weapons lifts: steel hatches in a striped frame
        p.flat(x - 0.125, y - 0.155, x + 0.125, y + 0.155, TOP + 0.006, "hazard")
        for w in (-0.052, 0.052):
            p.box(x + w - 0.049, y - 0.130, x + w + 0.049, y + 0.130, TOP + 0.005, TOP + 0.014, "steel", "house_plain")
    for x, y in ((-0.26, 0.05), (1.10, 6.05)):  # spots of the tiltrotors
        turns = [math.pi * k / 7 for k in range(15)]
        for t, u in zip(turns, turns[1:]):
            p.panel([(x + q * math.cos(w), y + q * math.sin(w), TOP + 0.010) for q, w in ((0.30, t), (0.30, u), (0.275, u), (0.275, t))], "white")


def deflector(p, level, up, w=0.54):
    """Blast deflector behind a catapult, raised over its pit or level with the deck."""
    if not up:
        p.flat(-w / 2 - 0.02, -0.12, w / 2 + 0.02, 0.17, 0.006, "hazard" if level == 0 else "steel")
        for k in range(4 if level == 0 else 0):
            u = (k / 4 - 0.5) * w
            p.flat(u + 0.006, -0.10, u + w / 4 - 0.006, 0.15, 0.011, "steel")
        return
    if level:
        return blade(p, [(-w / 2, -0.04, 0.008), (w / 2, -0.04, 0.008), (w / 2, 0.10, 0.20), (-w / 2, 0.10, 0.20)], "steel")
    p.flat(-w / 2 - 0.02, -0.06, w / 2 + 0.02, 0.22, 0.007, "dark")
    for k in range(4):
        u, v = (k / 4 - 0.5) * w + 0.006, ((k + 1) / 4 - 0.5) * w - 0.006
        thin(p, [(u, -0.04, 0.008), (v, -0.04, 0.008), (v, 0.10, 0.20), (u, 0.10, 0.20)], "steel")
        p.bar(((u + v) / 2, 0.19, 0.0), ((u + v) / 2, 0.07, 0.145), 0.024, "white")


def lift_at(p, level, s, y0, y1, z, out):
    """Deck-edge lift: broad platform on two girders, guide rails on the hull."""
    a, b, c = y0 + 0.02, y1 - 0.02, 0.10
    slab(p, [(s * x, y) for x, y in ((1.13, a), (out - c, a), (out, a + c), (out, b - c), (out - c, b), (1.13, b))], z - 0.055, z, "nonskid", "steel")
    if level:
        return
    for y in (y0 + 0.24, y1 - 0.24):
        p.bar((s * 1.05, y, 0.28), (s * 1.05, y, LOW), 0.070, "mast", 0.05)
        p.bar((s * 1.04, y, z - 0.105), (s * (out - 0.10), y, z - 0.080), 0.05, "steel", 0.10, width_b=0.03)


def walkway(p, level, s, y0, y1):
    """Catwalk along the deck edge with the safety net outside it."""
    ys, z = [y0] + [q[0] for q in EDGE[s] if y0 < q[0] < y1] + [y1], LOW + 0.02
    for a, b in zip(ys, ys[1:]):
        u, v = edge_at(s, a), edge_at(s, b)
        mirrored(p, s, [(u, a, z), (u + 0.09, a, z), (v + 0.09, b, z), (v, b, z)], "nonskid")
        mirrored(p, s, [(u + 0.09, a, z - 0.035), (v + 0.09, b, z - 0.035), (v + 0.09, b, z + 0.012), (u + 0.09, a, z + 0.012)], "steel")
        mirrored(p, s, [(u - 0.08, a, z - 0.035), (v - 0.08, b, z - 0.035), (v + 0.09, b, z - 0.035), (u + 0.09, a, z - 0.035)], "dark")
        if level == 0:
            thin(p, [(s * (u + 0.09), a, z), (s * (v + 0.09), b, z), (s * (v + 0.165), b, z + 0.055), (s * (u + 0.165), a, z + 0.055)], "net")
    for y, way in ((y0, -s), (y1, s)) if level == 0 else ():
        x = edge_at(s, y)
        p.panel([(s * x, y, z - 0.035), (s * (x + 0.09), y, z - 0.035), (s * (x + 0.09), y, z + 0.012), (s * x, y, z + 0.012)][::-way], "steel")


# Island

def citadel(p, level, x):
    """Small island: leaning base, overhanging flight control, navigation bridge, diamond-shaped radar tower, closed mast."""
    near, mid = level == 0, level < 2
    z = [TOP, 1.42, 1.57, 1.71, 2.10, 2.52]
    if not mid:
        block(p, 2.52, 3.74, 0.50, z[0], z[1], 0.46, 0.02, 0.02, "house_plain", x=x)
        block(p, 2.44, 3.50, 0.56, z[1], z[3], 0.52, 0.02, 0.05, "bridge", x=x + 0.02)
        leaning_house(p, [(x, 2.52), (x + 0.24, 2.90), (x, 3.28), (x - 0.24, 2.90)], z[3], z[4], 0.04, "array")
        return closed_mast(p, level, x, 2.90, z[4], 2.74, (0.20, 0.22), (0.07, 0.07), 0.04)
    _, base = leaning_house(p, corners(2.52, 3.76, 0.50, 0.10, x), z[0] - 0.01, z[1], 0.022)
    for y0, y1, w, cut, dx, a, b in ((2.42, 3.54, 0.56, 0.16, 0.025, z[1], z[2]), (2.50, 3.34, 0.49, 0.15, 0, z[2], z[3])):
        ring = corners(y0, y1, w, cut, x + dx)
        slab(p, grow(ring, 0.006), a - 0.020, a + 0.008, "deck", "steel")
        roof = storey(p, ring, a, b, "bridge", 0.018, -0.022, dense=1.3)
        if near and b == z[2]:
            railing(p, [(*q, b) for q in [grow(roof, -0.012)[i] for i in (3, 4, 5, 6)]], 0.06, 0.4, 1)
    _, walls = leaning_house(p, corners(2.54, 3.26, 0.47, 0.195, x), z[3] - 0.01, z[4], 0.040)
    for i, k in ((1, 0), (3, 1), (5, 2), (7, 3)):
        radar_panel(p, level, walls[i], 0, 0.215, 0.195, 0.275, k)
    y = closed_mast(p, level, x, 2.92, z[4] - 0.005, z[5], (0.23, 0.27), (0.11, 0.12), 0.05, "composite")
    slab(p, corners(y - 0.085, y + 0.085, 0.17, 0.05, x), z[5] - 0.004, z[5] + 0.012, "deck", "steel")
    p.cylinder(x, y, z[5] + 0.010, z[5] + 0.090, 0.062, 0.062, (10, 6)[level], "white", 0.2)
    p.cylinder(x, y, z[5] + 0.090, z[5] + 0.135, 0.062, 0.025, (10, 6)[level], "white", 0.2, cap="white")
    p.bar((x, y, z[5] + 0.13), (x, y, 2.78), 0.024, "steel", width_b=0.014)
    leaning_house(p, corners(3.70, 4.00, 0.36, 0.08, x), z[0] - 0.01, 1.27, 0.018)  # after house
    dome(p, level, x + 0.09, 3.65, z[1] - 0.004, 0.070)
    dome(p, level, x - 0.12, 3.66, z[1] - 0.004, 0.050)
    if not near:
        for i in (2, 6):
            plate(p, base[i], 0.2, 0.17, 0.42, 0.12, "grille", 0.012)
        return
    # Yards, sensors, landing radar
    slab(p, corners(2.78, 3.12, 0.33, 0.10, x), 2.235, 2.250, "deck", "steel")
    for s in (-1, 1):
        p.bar((x + s * 0.04, y - 0.01, 2.44), (x + s * 0.27, y + 0.05, 2.47), 0.034, "house_plain", 0.026, width_b=0.018, caps=True)
        p.cylinder(x + s * 0.255, y + 0.045, 2.475, 2.545, 0.022, 0.015, 6, "white", 0.1, cap="white")
        dome(p, 1, x + s * 0.120, 2.99, 2.248, 0.032)
        dome(p, 1, x + s * 0.165, 3.27, z[3] - 0.002, 0.036)
        p.box(x + s * 0.17 - 0.030, 2.545, x + s * 0.17 + 0.030, 2.605, z[3] - 0.002, z[3] + 0.05, "gun", "dark")  # sights
        wire(p, (x + s * 0.24, y + 0.04, 2.455), (x + s * 0.17, y + 0.16, z[4] - 0.36), 0.012, "dark")
    p.bar((x, 2.80, 2.245), (x, 2.80, 2.285), 0.030, "dark")  # navigation radar
    p.bar((x - 0.115, 2.79, 2.300), (x + 0.115, 2.81, 2.300), 0.030, "white", 0.032, caps=True)
    dish_radar(p, 1, x + 0.02, 3.43, z[2] - 0.004, 0.075, 180, "white")
    for u, v in ((-0.17, 3.88), (0.10, 3.88)):
        p.box(x + u - 0.05 * (u > 0), v - 0.05, x + u + 0.05, v + 0.05, 1.265, 1.31, "gun", "steel")
    # Walls of the base: doors, intakes, smooth panels
    deck, sea = base[2], base[6]
    for q in (-0.42, 0.10, 0.44):
        door(p, deck, q)
    for q, w in ((-0.18, 0.26), (0.27, 0.16)):
        louvres(p, deck, q, 0.18, w, 0.12)
    plate(p, deck, -0.03, 0.05, 0.075, 0.095, "red", 0.012)
    for q, w in ((-0.30, 0.34), (0.22, 0.34)):
        louvres(p, sea, q, 0.18, w, 0.12)
        plate(p, sea, q, 0.03, w, 0.10, "composite", 0.008)
    door(p, base[0], 0)
    door(p, base[4], 0.02)
    for i in (1, 3, 5, 7):
        plate(p, base[i], 0, 0.20, 0.085, 0.10, "radar", 0.010)
    ladder(p, (x + 0.285, 3.66, z[0]), (x + 0.285, 3.30, z[1] - 0.02), 0.06)


# Gear

def edge_gear(p):
    """Raft drums, folded aerials, landing aid, platform of the landing officers, openings, brackets, boats."""
    for s, y0, y1 in ((-1, -2.10, -1.40), (-1, -1.10, -0.50), (-1, 1.60, 2.40), (-1, 2.90, 3.70), (1, -1.30, -0.50), (1, 0.10, 0.90)):
        u, v = edge_at(s, y0) - 0.03, edge_at(s, y1) - 0.03
        p.bar((s * u, y0, 0.855), (s * v, y1, 0.855), 0.078, "canister", caps=True)
    for s, y in ((-1, -7.0), (-1, -6.4), (-1, -4.6), (-1, 5.9), (-1, -5.8), (1, -6.9), (1, -6.3), (1, -4.9), (1, 5.7), (1, 6.5)):  # aerials turned down over the side
        x = edge_at(s, y) + 0.05
        p.bar((s * x, y, LOW + 0.01), (s * (x + 0.40), y - 0.05, LOW + 0.20), 0.020, "steel", width_b=0.012)
    # Landing light system: a cross of lamps on its own platform
    x, y = 1.98, 3.66
    slab(p, [(1.76, 3.48), (2.14, 3.52), (2.14, 3.80), (1.76, 3.86)], LOW - 0.02, LOW + 0.02, "nonskid", "steel")
    p.box(x - 0.04, y - 0.05, x + 0.04, y + 0.04, LOW + 0.02, LOW + 0.29, "dark", "steel")
    p.box(x - 0.15, y, x + 0.15, y + 0.02, LOW + 0.14, LOW + 0.18, "steel")
    for u, w, h0, h1 in ((0, 0.026, 0.05, 0.27), (-0.095, 0.045, 0.147, 0.173), (0.095, 0.045, 0.147, 0.173)):
        p.panel([(x + u + w, y + 0.044, LOW + h0), (x + u - w, y + 0.044, LOW + h0), (x + u - w, y + 0.044, LOW + h1), (x + u + w, y + 0.044, LOW + h1)], "lamp")
    slab(p, [(1.34, 6.52), (1.62, 6.52), (1.62, 6.92), (1.34, 6.92)], LOW + 0.03, LOW + 0.06, "nonskid", "steel")
    thin(p, [(1.36, 6.52, LOW + 0.06), (1.62, 6.52, LOW + 0.06), (1.62, 6.52, LOW + 0.25), (1.36, 6.52, LOW + 0.25)], "net")
    for s in (1, -1):  # nets without a walkway
        for a, b in ((-8.0, -7.25),):
            u, v, z0, z1 = edge_at(s, a), edge_at(s, b), level_of(a) - 0.05, level_of(b) - 0.05
            thin(p, [(s * u, a, z0), (s * v, b, z1), (s * (v + 0.12), b, z1 + 0.03), (s * (u + 0.12), a, z0 + 0.03)], "net")
        for y in (-7.5, -6.9, -6.3):  # struts under the bow
            q = shell_at(y, 0.74)
            p.bar((s * (q[0] - 0.02), q[1], 0.74), (s * (edge_at(s, y) - 0.03), y, LOW + 0.01), 0.035, "steel")
    for s, y, x0, z0, x1 in ((1, -2.70, 1.30, 0.36, 2.22), (1, -2.10, 1.30, 0.36, 2.22), (-1, 6.36, 0.94, 0.30, 1.64), (-1, 6.84, 0.92, 0.30, 1.64)):  # brackets of the launchers
        p.bar((s * x0, y, z0), (s * x1, y, SHELF - 0.045), 0.05, "steel")
    for s, spans in ((1, ((-3.24, -2.92), (-0.36, 0.0), (1.02, 1.40), (2.66, 3.30), (5.45, 6.10))), (-1, ((-4.30, -3.86), (-1.34, -1.14), (1.30, 1.55), (2.48, 2.82), (3.80, 4.46)))):  # openings of the gallery deck
        for i, (a, b) in enumerate(spans):
            u, v = edge_at(s, a) - 0.060, edge_at(s, b) - 0.060
            mirrored(p, s, [(u, a, 0.765), (v, b, 0.765), (v, b, 0.885), (u, a, 0.885)], ("dark", "grille")[i % 2])


def hull_gear(p):
    """Doors of the refuelling stations, pilots and boats in the side, anchors, mooring ports, draught marks."""
    for s in (1, -1):
        flip = np.array((s, 1, 1))

        def on(y, z, off=0.0):
            return (np.array(shell_at(y, z)) + (off, 0, 0)) * flip

        def panel(y0, y1, z0, z1, strip, off):
            quad = [on(y0, z0, off), on(y1, z0, off), on(y1, z1, off), on(y0, z1, off)]
            p.panel(quad if s > 0 else [quad[i] for i in (1, 0, 3, 2)], strip)
        for y0, y1, z0, z1, strip in ((-3.62, -3.24, 0.16, 0.40, "grille"), (-1.60, -1.20, 0.14, 0.38, "dark"), (-0.62, -0.46, 0.12, 0.32, "gun"), (1.70, 2.10, 0.14, 0.38, "dark"), (2.60, 2.76, 0.12, 0.32, "gun"),
                                      (4.05, 4.45, 0.14, 0.38, "composite"), (5.60, 5.98, 0.18, 0.42, "composite"), (-5.02, -4.72, 0.20, 0.42, "composite")):
            panel(y0 - 0.02, y1 + 0.02, z0 - 0.02, z1 + 0.02, "steel", 0.008)
            panel(y0, y1, z0, z1, strip, 0.014)
            if strip == "dark":  # hose rig swung out of its door
                y = (y0 + y1) / 2
                p.bar(on(y, z1 - 0.03), on(y, z1 + 0.03, 0.20), 0.030, "crane", caps=True)
                p.bar(on(y, z1 + 0.02, 0.18), on(y, z0 + 0.02, 0.03), 0.018, "dark")
        p.bar(on(-7.15, 0.70, 0.012), on(-7.12, 0.50, 0.022), 0.045, "dark", caps=True)  # anchor
        for w in (-1, 1):
            p.bar(on(-7.12, 0.505, 0.024), on(-7.12 + w * 0.09, 0.60, 0.03), 0.046, "dark", width_b=0.02, caps=True)
        for y0, y1 in ((-7.62, -7.42), (-6.80, -6.52), (-6.20, -5.94)):
            panel(y0 - 0.015, y1 + 0.015, 0.735, 0.865, "steel", 0.010)
            panel(y0, y1, 0.75, 0.85, "dark", 0.018)
        for y in (-7.86, 7.62):
            for z in (0.12, 0.18, 0.24, 0.30):
                panel(y, y + 0.05, z, z + 0.015, "white", 0.008)
    for y in (6.05, 7.18):  # fast boats under the port quarter and the starboard one
        s = 1 if y < 7 else -1
        rigid_boat(p, 0, s * 1.14, y, 0.66, 0.46)
        for v in (-0.15, 0.15):
            p.bar((s * 1.14, y + v, 0.70), (s * 1.14, y + v, LOW), 0.020, "steel")


# Aircraft. Nose to local -y, wheels on z; size is the length

# Sections of the fighter: v, chine (half breadth, height), top, bottom
STEALTH = ((-0.33, 0.050, 0.122, 0.018, 0.156, 0.026, 0.090), (-0.15, 0.108, 0.140, 0.040, 0.188, 0.074, 0.076), (0.16, 0.122, 0.142, 0.056, 0.190, 0.088, 0.076), (0.46, 0.078, 0.140, 0.046, 0.166, 0.056, 0.106))


def stealth_jet(p, level, x, y, z, turn, folded=False, size=0.80, strip="composite"):
    """Fighter with a chined body, clipped wings and two canted tails. About 94, 32 and 8 triangles."""
    p.at(x, y, z, turn)
    uv = p.sheet.uv

    def at(u, v, w):
        return u * size, v * size, w * size
    rows = (STEALTH, (STEALTH[1], STEALTH[3]), (STEALTH[1], STEALTH[3]))[level]
    hoops = [[at(a, v, b) for a, b in ((c, ch), (t, th), (-t, th), (-c, ch), (-l, lh), (l, lh))] for v, c, ch, t, th, l, lh in rows]
    marks, sides, tip = (0.50, 0.25, 0.25, 0.50, 0.90, 0.90), (6, 3, 3)[level], at(0, -0.50, 0.112)
    for i, ring in enumerate(hoops):
        for k in range(sides):
            j = (k + 1) % 6
            if i == 0:
                p.face([tip, ring[k], ring[j]], [uv(strip, 0, 0.5), uv(strip, 0.03, marks[k]), uv(strip, 0.03, marks[j])])
            else:
                a = hoops[i - 1]
                p.face([a[j], a[k], ring[k], ring[j]], [uv(strip, 0.05 * i, marks[j]), uv(strip, 0.05 * i, marks[k]), uv(strip, 0.05 * i + 0.05, marks[k]), uv(strip, 0.05 * i + 0.05, marks[j])])
    if level == 2:
        w = 0.21 if folded else 0.36
        p.panel([at(-w, 0.05, 0.150), at(w, 0.05, 0.150), at(w, 0.24, 0.150), at(-w, 0.24, 0.150)], strip)
        return p.at()
    p.face(hoops[-1][::-1], [uv("dark", 0.01 * k, 0.5) for k in range(6)])
    glazing(p, at, (-0.40, 0.142), (0.032, -0.25, 0.176), (-0.25, 0.226), (-0.07, 0.194))
    for s in (-1, 1):
        root, hinge = [at(s * 0.09, -0.13, 0.141), at(s * 0.09, 0.27, 0.141)], [at(s * 0.215, 0.255, 0.141), at(s * 0.215, 0.005, 0.141)]
        if folded:
            blade(p, [root[0], root[1], *hinge], strip)
            blade(p, [hinge[1], hinge[0], at(s * 0.185, 0.215, 0.285), at(s * 0.185, 0.135, 0.285)], strip)
        else:
            blade(p, [root[0], root[1], at(s * 0.37, 0.21, 0.141), at(s * 0.37, 0.145, 0.141)], strip)
        blade(p, [at(s * 0.062, 0.17, 0.175), at(s * 0.062, 0.41, 0.165), at(s * 0.150, 0.46, 0.300), at(s * 0.150, 0.355, 0.300)], strip)
        if level == 0:
            blade(p, [at(s * 0.07, 0.31, 0.135), at(s * 0.07, 0.49, 0.135), at(s * 0.21, 0.50, 0.135), at(s * 0.21, 0.43, 0.135)], strip)
            a, b = np.array(STEALTH[0]), np.array(STEALTH[1])  # intake below the chine
            f, g = a + (b - a) * 0.62, a + (b - a) * 0.98
            quad = [at(s * (q[i] + 0.006), q[0], q[i + 1] - 0.004 * (i < 5)) for q, i in ((f, 5), (g, 5), (g, 1), (f, 1))]
            p.panel(quad if s > 0 else [quad[i] for i in (1, 0, 3, 2)], "dark")
            blade(p, [at(s * 0.075, q, h) for q, h in ((0.10, 0), (0.15, 0), (0.14, 0.09), (0.11, 0.09))], "dark")
    if level == 0:
        blade(p, [at(0, q, h) for q, h in ((-0.27, 0), (-0.22, 0), (-0.23, 0.10), (-0.26, 0.10))], "dark")
    p.at()


def wing_drone(p, level, x, y, z, turn, folded=False, size=1.0, strip="steel"):
    """Tailless strike drone: a cranked wing around a humped body, 0.5 long and 0.8 broad. About 66, 18 and 8 triangles."""
    p.at(x, y, z, turn)
    uv, h = p.sheet.uv, 0.075 * size
    half = [(0, -0.27), (0.10, -0.10), (0.20, -0.03), (0.20, 0.125), (0.12, 0.115), (0.055, 0.21)] if folded else [(0, -0.27), (0.10, -0.10), (0.41, 0.115), (0.41, 0.165), (0.12, 0.115), (0.055, 0.21)]
    ring = [(u * size, v * size) for u, v in half] + [(-u * size, v * size) for u, v in half[:0:-1]]

    def mark(q, t):
        return uv(strip, q[1] * 0.1 + q[0] * 0.05, t)
    if level:
        top = (0, 0, h + 0.055 * size)
        for a, b in zip(ring, ring[1:] + ring[:1]):
            p.face([(*a, h), (*b, h), top], [mark(a, 0.8), mark(b, 0.8), mark((0, 0), 0.3)])
        if level == 1:
            p.face([(*q, h) for q in ring[::-1]], [uv("dark", 0.01 * k, 0.5) for k in range(len(ring))])
    else:
        top = [(max(min(u * 0.42, 0.055 * size), -0.055 * size), v * 0.66) for u, v in ring]
        loft(p, [(*q, h) for q in ring], [(*q, h + (0.060 - 0.02 * (q[1] > 0.1)) * size) for q in top], strip, (0.9, 0.3))
        p.face([(*q, h + (0.060 - 0.02 * (q[1] > 0.1)) * size) for q in top], [mark(q, 0.3 + q[0]) for q in top])
        p.face([(*q, h) for q in ring[::-1]], [uv("dark", q[1] * 0.02, 0.5) for q in ring[::-1]])
        s = size
        p.face([(-0.026 * s, -0.135 * s, h + 0.058 * s), (0.026 * s, -0.135 * s, h + 0.058 * s), (0.040 * s, -0.055 * s, h + 0.066 * s), (0, -0.030 * s, h + 0.068 * s), (-0.040 * s, -0.055 * s, h + 0.066 * s)], [uv("dark", 0.01 * k, 0.5) for k in range(5)])  # intake
        for u, v in ((0, -0.16), (-0.08, 0.06), (0.08, 0.06)):
            blade(p, [(u * s, (v + q) * s, w) for q, w in ((-0.022, 0), (0.022, 0), (0.014, h), (-0.014, h))], "steel")
    if folded and level < 2:
        for s in (-1, 1):
            blade(p, [(s * 0.198 * size, -0.03 * size, h), (s * 0.198 * size, 0.125 * size, h), (s * 0.160 * size, 0.140 * size, h + 0.20 * size), (s * 0.160 * size, 0.095 * size, h + 0.20 * size)], strip)
    p.at()


def tanker_drone(p, level, x, y, z, turn, folded=False, size=0.72, strip="jet"):
    """Refuelling drone: slender body, long wings with a pod under one of them, spread tail. About 82 and 26 triangles."""
    p.at(x, y, z, turn)

    def at(u, v, w):
        return u * size, v * size, w * size
    if level:
        p.bar(at(0, 0.44, 0.15), at(0, -0.50, 0.125), 0.13 * size, strip, 0.10 * size, width_b=0.04 * size)
    else:
        tube_body(p, at, ((-0.50, 0, 0, 0.115), (-0.38, 0.050, 0.036, 0.122), (0.10, 0.068, 0.058, 0.135), (0.46, 0.026, 0.026, 0.155)), strip, tail="dark")
        p.panel([at(-0.030, -0.12, 0.186), at(0.030, -0.12, 0.186), at(0.022, -0.02, 0.197), at(-0.022, -0.02, 0.197)], "dark")  # flush intake
        p.bar(at(0.16, 0.16, 0.095), at(0.16, -0.06, 0.095), 0.045 * size, "white", caps=True)
        for u, v in ((0, -0.30), (-0.06, 0.08), (0.06, 0.08)):
            blade(p, [at(u, v + q, w) for q, w in ((-0.025, 0), (0.025, 0), (0.015, 0.10), (-0.015, 0.10))], "dark")
    for s in (-1, 1):
        inner = [at(s * 0.04, -0.07, 0.140), at(s * 0.04, 0.12, 0.140), at(s * 0.26, 0.14, 0.140), at(s * 0.26, 0.01, 0.140)]
        if folded:
            blade(p, inner, strip)
            blade(p, [inner[3], inner[2], at(s * 0.22, 0.17, 0.40), at(s * 0.22, 0.09, 0.40)], strip)
        else:
            blade(p, inner[:2] + [at(s * 0.60, 0.17, 0.145), at(s * 0.60, 0.10, 0.145)], strip)
        blade(p, [at(s * 0.02, 0.28, 0.165), at(s * 0.02, 0.42, 0.165), at(s * 0.16, 0.49, 0.29), at(s * 0.16, 0.42, 0.29)], strip)
    p.at()


def tiltrotor(p, level, x, y, z, turn, size=0.84, strip="jet"):
    """Transport with its two engine pods turned up. About 134, 48 and 14 triangles."""
    p.at(x, y, z, turn)

    def at(u, v, w):
        return u * size, v * size, w * size
    if level:
        p.bar(at(0, 0.44, 0.17), at(0, -0.46, 0.12), 0.12 * size, strip, 0.14 * size, width_b=0.08 * size, caps=level == 1)
    else:
        tube_body(p, at, ((-0.48, 0, 0, 0.105), (-0.40, 0.050, 0.046, 0.115), (-0.27, 0.066, 0.076, 0.130), (0.14, 0.066, 0.076, 0.130), (0.46, 0.020, 0.026, 0.185)), strip)
        glazing(p, at, (-0.44, 0.135), (0.046, -0.34, 0.170), (-0.36, 0.206), (-0.20, 0.196))
        blade(p, [at(0, v, h) for v, h in ((-0.33, 0), (-0.27, 0), (-0.28, 0.08), (-0.32, 0.08))], "dark")
    p.panel([at(-0.36, -0.07, 0.225), at(0.36, -0.07, 0.225), at(0.36, 0.05, 0.225), at(-0.36, 0.05, 0.225)], strip)
    if level < 2:
        p.panel([at(-0.36, -0.07, 0.205), at(-0.36, 0.05, 0.205), at(0.36, 0.05, 0.205), at(0.36, -0.07, 0.205)], strip)
        p.panel([at(-0.36, -0.07, 0.205), at(0.36, -0.07, 0.205), at(0.36, -0.07, 0.225), at(-0.36, -0.07, 0.225)], strip)
        blade(p, [at(-0.17, 0.40, 0.200), at(0.17, 0.40, 0.200), at(0.17, 0.48, 0.200), at(-0.17, 0.48, 0.200)], strip)
    for s in (-1, 1) if level < 2 else ():
        p.bar(at(s * 0.37, 0, 0.13), at(s * 0.37, -0.02, 0.33), 0.085 * size, "steel", 0.10 * size, width_b=0.045 * size, caps=True)
        blade(p, [at(s * 0.17, 0.38, 0.165), at(s * 0.17, 0.50, 0.165), at(s * 0.17, 0.50, 0.300), at(s * 0.17, 0.43, 0.300)], strip)
        for k in range(3 if level == 0 else 0):
            a = math.radians(120 * k + 50 + 20 * s)
            c, e, r = math.cos(a), math.sin(a), 0.27
            blade(p, [at(s * 0.37 + c * u - e * w, -0.02 + e * u + c * w, 0.335) for u, w in ((0, -0.014), (r, -0.020), (r, 0.014), (0, 0.014))], "dark")
        if level == 0:
            p.bar(at(s * 0.075, 0.12, 0.075), at(s * 0.075, -0.10, 0.075), 0.045 * size, strip, 0.055 * size, caps=True)
            blade(p, [at(s * 0.080, v, h) for v, h in ((-0.01, 0), (0.05, 0), (0.04, 0.06), (0, 0.06))], "dark")
    p.at()
