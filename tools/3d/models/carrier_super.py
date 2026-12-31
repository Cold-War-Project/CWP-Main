"""The model carrier_super, built by tools/3d/warships.py, which also paints its texture."""
from carrier_fittings import *

TOP, LOW, SILL = 1.02, 0.93, 0.46  # flight deck, its underside, hangar deck
# Hull from stern to bow: y at the deck and at the water, half breadth at the deck and at the water
SHELL = ((7.72, 7.55, 0.82, 0.64), (7.30, 7.20, 0.90, 0.74), (6.20, 6.15, 0.95, 0.87), (4.90, 4.90, 0.97, 0.96), (-3.80, -3.80, 0.97, 0.955), (-4.80, -4.66, 0.95, 0.77),
         (-5.60, -5.38, 0.885, 0.57), (-6.30, -5.98, 0.78, 0.40), (-6.90, -6.50, 0.645, 0.26), (-7.35, -6.88, 0.49, 0.155), (-7.65, -7.12, 0.32, 0.08), (-7.82, -7.26, 0.16, 0.03), (-7.90, -7.32, 0.025, 0.012))
SKIN = ((0.07, 0, 0), (0.27, 0.10, 0.25), (SILL, 0.28, 0.48), (0.70, 0.58, 0.74), (LOW, 1, 1))  # rows of plating: height, share of the flare, share of the rake
# Edges of the flight deck from bow to stern (y, distance from the middle); the notches take the lifts
EDGE = {-1: ((-8.05, 0.66), (-7.90, 0.70), (-5.60, 0.92), (-4.10, 1.30), (-3.80, 1.36), (-3.80, 1.02), (-2.66, 1.02), (-2.66, 1.44), (-1.46, 1.44), (-1.46, 1.02), (-0.32, 1.02),
             (-0.32, 1.45), (2.34, 1.45), (2.34, 1.02), (3.48, 1.02), (3.48, 1.44), (4.90, 1.42), (5.90, 1.08), (6.20, 1.04), (7.75, 0.98), (8.05, 0.96)),
        1: ((-8.05, 0.68), (-7.90, 0.72), (-5.60, 0.96), (-4.60, 1.16), (-3.20, 1.78), (-1.75, 1.78), (-1.55, 1.90), (1.60, 1.90), (3.00, 1.70), (3.52, 1.62), (3.52, 1.04), (4.66, 1.04),
            (4.66, 1.50), (5.60, 1.38), (7.75, 1.28), (8.05, 1.26))}
LIFTS = ((-1, -3.80, -2.66, TOP), (-1, -1.46, -0.32, TOP), (-1, 2.34, 3.48, SILL + 0.02), (1, 3.52, 4.66, TOP))  # side, y, height of the platform
# Overhanging galleries between hull and deck edge: y, breadth, lower edge outside and at the hull
GALLERY = {-1: (((-5.60, 0.89, 0.90, 0.80), (-4.70, 1.07, 0.84, 0.62), (-3.80, 1.30, 0.78, 0.52)), ((-2.66, 1.38, 0.74, 0.46), (-1.46, 1.38, 0.74, 0.46)),
                ((-0.32, 1.40, 0.74, 0.42), (2.34, 1.40, 0.74, 0.42)), ((3.48, 1.38, 0.74, 0.46), (4.90, 1.36, 0.76, 0.50), (5.90, 1.03, 0.86, 0.74))),
           1: (((-5.60, 0.92, 0.90, 0.80), (-4.60, 1.10, 0.84, 0.58), (-3.20, 1.70, 0.74, 0.34), (-1.75, 1.70, 0.72, 0.30), (-1.55, 1.83, 0.72, 0.30), (1.60, 1.83, 0.72, 0.32),
                (3.00, 1.63, 0.74, 0.40), (3.52, 1.55, 0.74, 0.46)), ((4.66, 1.43, 0.74, 0.46), (5.28, 1.36, 0.78, 0.54), (5.62, 1.06, 0.87, 0.76)))}
WALKS = {-1: ((-7.0, -5.0), (-4.45, -3.84), (-2.62, -1.50), (-0.28, 2.30), (3.52, 5.95)), 1: ((-7.0, -5.40), (-4.80, -2.75), (-1.52, 2.82), (3.26, 3.48), (4.70, 6.05))}
# The landing area: y and x of its ends, half breadth
RUN, HALF = ((7.75, 0.02), (-3.10, 1.32)), 0.42
SKEW = math.degrees(math.atan2(1.30, 10.85))
CATS = ((-0.42, -3.95, -0.36, -7.85, 0.52), (0.42, -3.95, 0.37, -7.85, 0.52), (0.555, 1.95, 1.14, -3.05, 0.48), (1.21, 0.75, 1.62, -3.05, 0.46))  # start, end, breadth of the deflector
# Aircraft: x, y, turn, kind, wings folded
PARK = ((-0.42, -4.40, 0, "fighter", 0), (0.42, -4.40, 0, "attack", 0), (1.25, 0.32, SKEW, "fighter", 0),
        (-1.10, -2.42, 64, "fighter", 1), (-1.10, -1.94, 64, "fighter", 1), (-1.08, -1.44, 62, "fighter", 1), (-1.06, -0.90, 66, "light", 1),
        (-1.08, 3.78, 66, "fighter", 1), (-1.08, 4.27, 64, "fighter", 1), (-1.06, 4.76, 66, "attack", 1), (-0.98, 5.27, 72, "attack", 1), (-0.70, 5.80, 90, "light", 1),
        (-0.66, 6.32, 92, "attack", 1), (-0.62, 6.84, 90, "fighter", 1), (-0.36, 2.72, 62, "fighter", 1), (-0.38, 3.22, 62, "fighter", 1), (-0.42, 3.72, 64, "light", 1),
        (1.40, 4.10, -92, "fighter", 1), (1.12, 5.02, -74, "attack", 1), (1.08, 5.52, -76, "light", 1), (1.04, 6.02, -78, "light", 1), (1.50, 1.80, -64, "fighter", 1), (1.47, 2.27, -64, "fighter", 1),
        (0.00, -2.35, 24, "attack", 0), (0.02, -0.92, -10, "light", 0))

# Deck crew by the colour of their jerseys
CREW = [(x, y, shirt) for shirt, spots in (("yellow", ((-0.02, -4.75), (0.85, -4.72), (0.86, -0.10), (0.20, 0.98), (-0.55, -1.72), (-0.25, 4.45))),
                                           ("red", ((-0.70, -2.05), (-0.62, -2.10), (-0.47, 4.95), (0.95, -3.40), (-0.66, 0.30))),
                                           ("white", ((-0.86, -4.30), (0.02, -3.95), (1.66, 0.55), (1.44, 6.40), (1.50, 6.48), (0.98, 3.30))),
                                           ("raft", ((-0.05, -5.05), (0.92, 0.65), (-0.68, 1.12), (0.86, 5.30), (-0.45, -0.62)))) for x, y in spots]


def build(sheet, level):
    """Angled-deck supercarrier of about 1960 to 2010: four deck-edge lifts, four catapults, island to starboard, jets on deck."""
    p = docks.Part(sheet)
    near, mid = level == 0, level < 2
    p.rise = lambda y: 0
    shell(p, level)
    for s in (1, -1):
        for path in GALLERY[s]:
            gallery(p, s, path)
    flight_deck(p, level)
    markings(p, level)
    for lift in LIFTS:
        lift_at(p, level, *lift)
    tower(p, level, -1.17, TOP)

    # Launcher platforms, guns and gear along the edges
    ledge(p, 1, -2.64, -1.76, 1.50, 2.30, TOP - 0.31, 0.11, "nonskid", 0.03)
    ledge(p, -1, 6.16, 7.04, 0.88, 1.68, TOP - 0.31, 0.24, "nonskid", 0.03)
    if mid:
        for s, y0, y1, x0, x1 in ((1, -5.36, -4.86, 0.93, 1.36), (-1, 7.18, 7.64, 0.84, 1.28), (1, 7.10, 7.60, 0.84, 1.54), (-1, -4.98, -4.48, 0.95, 1.46)):
            ledge(p, s, y0, y1, x0, x1, 0.86, 0.22, "nonskid", 0.03, 0.05 if near else 0)
        for x, y, turn in ((1.24, -5.11, 40), (-1.15, 7.41, -140), (1.43, 7.35, 130)):
            point_gun(p, level, x, y, 0.86, turn)
        box_launcher(p, level, -1.34, -4.73, 0.86, -50)
        for s in (1, -1):
            for y0, y1 in WALKS[s]:
                walkway(p, level, s, y0, y1)
    if near:
        edge_gear(p)
        ends(p)

    # Aircraft and deck vehicles
    for x, y, turn, kind, folded in PARK if mid else PARK[:-2]:
        deck_jet(p, level, x, y, TOP, turn, kind, folded)
    deck_jet(p, level, -1.30, 2.91, SILL + 0.02, 90, "fighter", True)
    radar_plane(p, level, 0.60, 1.50, TOP, SKEW)
    if mid:
        radar_plane(p, level, -0.52, 1.96, TOP, 58, folded=True)
    deck_helicopter(p, level, 1.05, -4.10, TOP, 22, folded=True)
    deck_helicopter(p, level, -0.62, -0.02, TOP, 14)
    if near:
        for x, y, turn in ((-0.62, 0.72, 10), (-0.45, -1.30, 70), (-0.30, 4.28, 200), (-0.78, 0.98, 90), (0.80, 3.05, 30), (-0.10, -3.05, -30)):
            tractor(p, x, y, TOP, turn)
        crash_crane(p, -0.76, 1.42, TOP, -18)
        crash_truck(p, -0.80, -0.50, TOP, 5)
        for x, y, turn in ((-0.62, -2.28, 60), (-0.40, 4.75, 75), (0.86, -3.52, 10), (-0.72, 0.42, 0)):
            bomb_cart(p, x, y, TOP, turn)
        for x, y, shirt in CREW:
            p.bar((x, y, TOP), (x, y, TOP + 0.045), 0.022, "dark")
            p.bar((x, y, TOP + 0.043), (x, y, TOP + 0.092), 0.032, shirt, 0.024, width_b=0.022, caps=True)
    return p, {"missile_fore": (2.09, -2.2, TOP - 0.31), "missile_aft": (-1.41, 6.6, TOP - 0.31)}


def bomb_cart(p, x, y, z, turn):
    """Low trolley with three bombs."""
    p.at(x, y, z, turn)
    p.box(-0.040, -0.075, 0.040, 0.075, 0.015, 0.032, "dark", "yellow")
    for u in (-0.026, 0, 0.026):
        p.bar((u, 0.07, 0.043), (u, -0.08, 0.043), 0.021, "missile", width_b=0.012, caps=True)
    p.at()


# Hull and flight deck

def shell_at(y, z):
    """Point of the port side: y counts at the deck."""
    q = [np.interp(-y, [-r[0] for r in SHELL], [r[i] for r in SHELL]) for i in (1, 2, 3)]
    flare, rake = (np.interp(z, [r[0] for r in SKIN], [r[i] for r in SKIN]) for i in (1, 2))
    return q[2] + (q[1] - q[2]) * flare, q[0] + (y - q[0]) * rake, z


def shell(p, level):
    """Hull up to the flight deck, open where the lifts are, with the gallery in the stern."""
    uv = p.sheet.uv
    rows = [r[0] for r in (SKIN, SKIN[::2] , SKIN[::2])[level]]
    ys = [r[0] for r in SHELL][::2 if level == 2 else 1]
    for s in (1, -1):
        gaps = [q[1:3] for q in LIFTS if q[0] == s]
        cuts = sorted({*ys, *(v for g in gaps for v in g)}, reverse=True)
        for a, b in zip(cuts, cuts[1:]):  # b lies nearer the bow
            low = [(q[0] * 0.95, q[1], -0.06) for q in (shell_at(a, 0.07), shell_at(b, 0.07))]
            quads = [([(0, low[1][1], -0.40), (0, low[0][1], -0.40), low[0], low[1]], "boot", (1, 1, 0.5, 0.5)), ([low[1], low[0], shell_at(a, 0.07), shell_at(b, 0.07)], "boot", (0.5, 0.5, 0, 0))]
            for z0, z1 in zip(rows, rows[1:]):
                if z0 < SILL or not any(g[0] < (a + b) / 2 < g[1] for g in gaps):
                    t0, t1 = 1 - (z0 - 0.07) / 0.86, 1 - (z1 - 0.07) / 0.86
                    quads.append(([shell_at(b, z0), shell_at(a, z0), shell_at(a, z1), shell_at(b, z1)], "side", (t0, t0, t1, t1)))
            for quad, strip, marks in quads:
                ring = [((s * x, y, z), uv(strip, -y * 0.1 + s * 0.13, t)) for (x, y, z), t in zip(quad, marks)][::s]
                p.face([q[0] for q in ring], [q[1] for q in ring])
        for y0, y1 in gaps:
            hangar_side(p, level, s, 0.965, y0, y1, SILL, LOW, [(y0 + 0.10, y1 - 0.10)], (0,))
            mirrored(p, s, [(0.80, y0, SILL + 0.003), (0.97, y0, SILL + 0.003), (0.97, y1, SILL + 0.003), (0.80, y1, SILL + 0.003)], "nonskid")
    y = SHELL[0][0]
    (a, u, _), (b, v, _), (c, w, _) = (shell_at(y, z) for z in (0.07, SILL, LOW))
    p.panel([(a, u, 0.07), (-a, u, 0.07), (-b, v, SILL), (b, v, SILL)], "side", rows=(0.45, 1))
    p.panel([(a, u, -0.06), (-a, u, -0.06), (-a, u, 0.07), (a, u, 0.07)], "boot", rows=(0, 0.5))
    for z0, z1 in zip([-0.06] + rows, rows):  # stem
        (a0, u0, _), (a1, u1, _) = shell_at(SHELL[-1][0], z0), shell_at(SHELL[-1][0], z1)
        p.panel([(-a0, u0, z0), (a0, u0, z0), (a1, u1, z1), (-a1, u1, z1)], "side" if z0 > 0 else "boot", rows=(0.1, 0.5) if z0 > 0 else (0, 0.5))
    if level == 2:
        return p.panel([(b, v, SILL), (-b, v, SILL), (-c, w, LOW), (c, w, LOW)], "house")
    half, head, deep = 0.60, 0.80, 7.36  # gallery
    d, e = shell_at(y, head)[:2]
    p.panel([(d, e, head), (-d, e, head), (-c, w, LOW), (c, w, LOW)], "house_plain")
    for s in (1, -1):
        p.panel([(b, v, SILL), (half, v, SILL), (half, e, head), (d, e, head)] if s > 0 else [(-half, v, SILL), (-b, v, SILL), (-d, e, head), (-half, e, head)], "house_plain")
        mirrored(p, -s, [(-half, deep, SILL), (-half, v, SILL), (-half, e, head), (-half, deep, head)], "house_plain")
    p.panel([(half, deep, SILL), (-half, deep, SILL), (-half, deep, head), (half, deep, head)], "house")
    p.flat(-half, deep, half, v, SILL, "nonskid")
    p.panel([(half, deep, head), (-half, deep, head), (-half, e, head), (half, e, head)][::-1], "dark")


def gallery(p, s, path):
    """Overhang between hull and deck edge: slanting underside, upright face, closed ends."""
    def at(y, out, z1, z0):
        return (shell_at(y, z0)[0] - 0.02, y, z0), (out, y, z1), (out, y, LOW), (0.90, y, LOW)
    for a, b in zip(path, path[1:]):
        (ia, oa, ta, _), (ib, ob, tb, _) = at(*a), at(*b)
        mirrored(p, s, [ia, ib, ob, oa], "house_plain")
        mirrored(p, s, [oa, ob, tb, ta], "house")
    for q, way in ((path[0], s), (path[-1], -s)):
        ring = [(s * x, y, z) for x, y, z in at(*q)][::way]
        p.face(ring, [p.sheet.uv("house_plain", abs(x) * 0.25, (LOW - z) / 0.6) for x, y, z in ring][::1])


def edge_at(s, y, way=0):
    """Distance of the deck edge from the middle, just before (-1) or behind (1) a notch."""
    return float(np.interp(y + way * 1e-6, [q[0] for q in EDGE[s]], [q[1] for q in EDGE[s]]))


def middle(y):
    """x of the centre line of the landing area."""
    return RUN[0][1] + (RUN[0][0] - y) * (RUN[1][1] - RUN[0][1]) / (RUN[0][0] - RUN[1][0])


def level_of(y):
    """Height of the flight deck, rounded down at both ends."""
    return TOP - 0.03 * max(0, (-7.90 - y) / 0.15) - 0.07 * max(0, (y - 7.75) / 0.30)


def flight_deck(p, level):
    """Steel deck in bands across the ship; the coating of the landing area runs along its own axis."""
    uv = p.sheet.uv
    ys = sorted({q[0] for s in EDGE for q in EDGE[s]} | {RUN[1][0]})
    for a, b in zip(ys, ys[1:]):
        rim = [(-edge_at(-1, a, 1), a), (edge_at(1, a, 1), a), (edge_at(1, b, -1), b), (-edge_at(-1, b, -1), b)]
        under = level_of(a) - TOP, level_of(b) - TOP
        if level < 2:
            p.panel([(x, y, LOW + under[y == b]) for x, y in rim[::-1]], "dark")
        cuts = [[rim[0][0], rim[3][0]], [rim[1][0], rim[2][0]]]
        aft = a >= RUN[1][0] and level < 2
        cuts[1:1] = [[middle(a) - HALF, middle(b) - HALF], [middle(a) + HALF, middle(b) + HALF]] if aft else [[0, 0]] * (level < 2)
        for i, ((xa, xb), (va, vb)) in enumerate(zip(cuts, cuts[1:])):
            def mark(x, y):
                if aft and i == 1:
                    return uv("flight", y * 0.0604, 0.5 + (x - middle(y)) / HALF * 0.25)
                if level == 2:
                    return uv("flight", y * 0.029, (x + 1.55) / 3.5)
                return uv("flight", y * 0.0406 + 0.37 * i, (x + (0.2 if i else 1.6)) / 2.5)
            ring = [(xa, a), (va, a), (vb, b), (xb, b)]
            p.face([(x, y, level_of(y)) for x, y in ring], [mark(*q) for q in ring])
    for s in (1, -1):
        for (a, u), (b, v) in zip(EDGE[s], EDGE[s][1:]):
            mirrored(p, s, [(u, a, level_of(a) - 0.09), (v, b, level_of(b) - 0.09), (v, b, level_of(b)), (u, a, level_of(a))], "steel")
    for i, way in ((0, 1), (-1, -1)):
        (y, u), (_, v) = EDGE[1][i], EDGE[-1][i]
        x0, x1 = (-v, u)[::way]
        p.panel([(x0, y, level_of(y) - 0.09), (x1, y, level_of(y) - 0.09), (x1, y, level_of(y)), (x0, y, level_of(y))], "steel")


def markings(p, level):
    near, z = level == 0, TOP + (0.007 if level == 0 else 0.010)
    a, b = np.array(RUN[0][::-1]), np.array(RUN[1][::-1])
    along = (b - a) / np.linalg.norm(b - a)
    side = np.array((-along[1], along[0]))  # to port
    wide = 0.034 if level < 2 else 0.05
    for s in (-1, 1):
        line(p, a + side * s * HALF, b + side * s * HALF, z, wide)
    line(p, a - side * HALF, a + side * HALF, z, 0.06)
    if level == 2:
        return
    line(p, a + along * 0.2, b, z, 0.034, "yellow", 0.30 if near else 0.9)
    foul = -side * (HALF + 0.075)
    line(p, a + foul, b + foul, z, 0.026, "red")
    for x0, y0, x1, y1, w in CATS:
        line(p, (x0, y0), (x1, y1), z, 0.075, "steel")
        if not near:
            continue
        line(p, (x0, y0 - 0.04), (x1, y1 + 0.04), z + 0.009, 0.018, "dark")
        turn = SKEW if y0 > 0 else 0
        p.at(x0, y0 + 0.40, TOP, turn)  # raised blast deflector over its pit
        p.flat(-w / 2 - 0.02, -0.06, w / 2 + 0.02, 0.22, 0.007, "dark")
        for k in range(3):
            u, v = (k / 3 - 0.5) * w + 0.006, ((k + 1) / 3 - 0.5) * w - 0.006
            thin(p, [(u, -0.04, 0.008), (v, -0.04, 0.008), (v, 0.10, 0.20), (u, 0.10, 0.20)], "steel")
            p.bar(((u + v) / 2, 0.19, 0.0), ((u + v) / 2, 0.07, 0.145), 0.024, "white")
        p.at()
    for s in (-1, 1):  # safe parking lines at the bow
        line(p, (s * 0.80, -4.6 if s < 0 else -5.1), (s * 0.66, -7.80), z, 0.026)
    if near:
        for k in range(4):  # arrester wires with their sheaves
            q = a + along * (1.75 + 0.36 * k)
            line(p, q - side * (HALF + 0.03), q + side * (HALF + 0.03), z + 0.012, 0.015, "dark")
            for s in (-1, 1):
                x, y = q + side * s * (HALF + 0.05)
                p.box(x - 0.028, y - 0.035, x + 0.028, y + 0.035, TOP, TOP + 0.022, "yellow")
        for s, y0, y1, _ in LIFTS:
            for u, v in (((1.03, y0 + 0.02), (1.54, y0 + 0.02)), ((1.54, y1 - 0.02), (1.03, y1 - 0.02)), ((0.99, y1), (0.99, y0))):
                h = TOP + 0.012 if u[0] < 1 or _ == TOP else _ + 0.012
                line(p, (s * u[0], u[1]), (s * v[0], v[1]), h, 0.024, "yellow")


def lift_at(p, level, s, y0, y1, z):
    """Deck-edge lift: platform on girders, guide rails on the hull."""
    a, b = y0 + 0.015, y1 - 0.015
    slab(p, [(s * 1.035, a), (s * 1.56, a), (s * 1.56, b), (s * 1.035, b)], z - 0.055, z, "nonskid", "steel")
    if level:
        return
    for y in (y0 + 0.20, y1 - 0.20):
        p.bar((s * 1.00, y, 0.30), (s * 1.00, y, LOW), 0.065, "mast", 0.05)
        p.panel([(s * 1.03, y, z - 0.14), (s * 1.54, y, z - 0.075), (s * 1.54, y, z - 0.05), (s * 1.03, y, z - 0.05)][::s], "steel")
        p.panel([(s * 1.03, y + 0.03 * s, z - 0.14), (s * 1.54, y + 0.03 * s, z - 0.075), (s * 1.54, y + 0.03 * s, z - 0.05), (s * 1.03, y + 0.03 * s, z - 0.05)][::-s], "steel")
        p.panel([(s * 1.03, y, z - 0.14), (s * 1.03, y + 0.03, z - 0.14), (s * 1.54, y + 0.03, z - 0.075), (s * 1.54, y, z - 0.075)][::s], "steel")


def walkway(p, level, s, y0, y1):
    """Catwalk along the deck edge with the safety net outside it."""
    ys = [y0] + [q[0] for q in EDGE[s] if y0 < q[0] < y1] + [y1]
    z = LOW + 0.02
    for a, b in zip(ys, ys[1:]):
        u, v = edge_at(s, a), edge_at(s, b)
        mirrored(p, s, [(u, a, z), (u + 0.09, a, z), (v + 0.09, b, z), (v, b, z)][::1], "nonskid")
        mirrored(p, s, [(u + 0.09, a, z - 0.035), (v + 0.09, b, z - 0.035), (v + 0.09, b, z + 0.012), (u + 0.09, a, z + 0.012)], "steel")
        mirrored(p, s, [(u - 0.08, a, z - 0.035), (v - 0.08, b, z - 0.035), (v + 0.09, b, z - 0.035), (u + 0.09, a, z - 0.035)], "dark")
        if level == 0:
            quad = [(s * (u + 0.09), a, z), (s * (v + 0.09), b, z), (s * (v + 0.165), b, z + 0.055), (s * (u + 0.165), a, z + 0.055)]
            thin(p, quad, "net")
    if level == 0:
        for y, way in ((y0, -s), (y1, s)):
            x = edge_at(s, y)
            p.panel([(s * x, y, z - 0.035), (s * (x + 0.09), y, z - 0.035), (s * (x + 0.09), y, z + 0.012), (s * x, y, z + 0.012)][::-way], "steel")


def edge_gear(p):
    """Rafts, aerials, landing lights, signal officers' platform, boats, struts."""
    for s, y0, y1 in ((-1, -2.50, -1.70), (-1, 0.0, 0.7), (-1, 1.2, 1.9), (-1, 3.7, 4.6), (1, -4.2, -3.5), (1, -1.3, -0.5), (1, 0.2, 1.0), (1, 4.72, 5.24)):
        out = np.interp((y0, y1), *zip(*[(q[0], q[1]) for path in GALLERY[s] for q in path]))  # raft drums under the walkway
        p.bar((s * (out[0] + 0.035), y0, 0.845), (s * (out[1] + 0.035), y1, 0.845), 0.075, "canister", caps=True)
    for s, y in ((-1, -5.9), (-1, -5.3), (-1, -4.0), (-1, 5.2), (1, -6.0), (1, 1.75), (1, 5.95)):
        x = edge_at(s, y) + 0.05
        p.bar((s * x, y, LOW), (s * (x + 0.06), y, LOW + 0.62), 0.020, "steel", width_b=0.012)
    # Landing light system
    x, y = 1.78, 3.04
    slab(p, [(1.60, 2.84), (1.96, 2.84), (1.96, 3.24), (1.60, 3.24)], LOW - 0.02, LOW + 0.02, "nonskid", "steel")
    p.box(x - 0.045, y - 0.05, x + 0.045, y + 0.04, LOW + 0.02, LOW + 0.27, "dark", "steel")
    p.panel([(x + 0.03, y + 0.043, LOW + 0.05), (x - 0.03, y + 0.043, LOW + 0.05), (x - 0.03, y + 0.043, LOW + 0.25), (x + 0.03, y + 0.043, LOW + 0.25)], "lamp")
    p.box(x - 0.17, y, x + 0.17, y + 0.02, LOW + 0.13, LOW + 0.165, "steel")
    for u in (-0.115, 0.115):
        p.panel([(x + u + 0.045, y + 0.023, LOW + 0.137), (x + u - 0.045, y + 0.023, LOW + 0.137), (x + u - 0.045, y + 0.023, LOW + 0.158), (x + u + 0.045, y + 0.023, LOW + 0.158)], "lamp")
    slab(p, [(1.32, 6.25), (1.58, 6.25), (1.58, 6.62), (1.32, 6.62)], LOW + 0.01, LOW + 0.04, "nonskid", "steel")
    thin(p, [(1.33, 6.25, LOW + 0.04), (1.58, 6.25, LOW + 0.04), (1.58, 6.25, LOW + 0.24), (1.33, 6.25, LOW + 0.24)], "net")
    for s, spans in ((1, ((-7.95, -7.05), (6.65, 7.05))), (-1, ((-7.95, -7.05),))):  # nets without a walkway
        for a, b in spans:
            u, v, z0, z1 = edge_at(s, a), edge_at(s, b), level_of(a) - 0.05, level_of(b) - 0.05
            thin(p, [(s * u, a, z0), (s * v, b, z1), (s * (v + 0.12), b, z1 + 0.03), (s * (u + 0.12), a, z0 + 0.03)], "net")
    for s, y, x0, z0, x1 in ((1, -2.50, 1.30, 0.44, 2.18), (1, -1.90, 1.30, 0.44, 2.18), (-1, 6.36, 0.90, 0.30, 1.55), (-1, 6.84, 0.88, 0.30, 1.55)):  # brackets of the launchers
        p.bar((s * x0, y, z0), (s * x1, y, TOP - 0.335), 0.05, "steel")
    for s, spans in ((1, ((-2.9, -2.72), (-1.36, -1.10), (1.12, 1.42), (2.10, 2.60))), (-1, ((-2.62, -2.52), (0.78, 1.10), (2.00, 2.26)))):  # openings of the gallery deck
        for a, b in spans:
            u, v = (np.interp(y, *zip(*[(q[0], q[1]) for path in GALLERY[s] for q in path])) + 0.010 for y in (a, b))
            mirrored(p, s, [(u, a, 0.765), (v, b, 0.765), (v, b, 0.885), (u, a, 0.885)], "grille")
    for y in (6.00, 6.68):  # boats under the overhang
        launch(p, 1.08, y + 0.02, 0.60, 0.62, 0.17, turn=0)
        for v in (-0.2, 0.2):
            p.bar((1.08, y + v, 0.70), (1.08, y + v, LOW), 0.022, "steel")
    for s in (1, -1):
        for y in (-7.45, -6.9, -6.3, *((7.62,) if s < 0 else (7.05, 7.62))):  # struts under the ends of the deck
            q = shell_at(y, 0.72)
            p.bar((s * (q[0] - 0.02), q[1], 0.72), (s * (edge_at(s, y) - 0.03), y, LOW + 0.01), 0.035, "steel")


def ends(p):
    """Anchors, mooring ports and jackstaff at the bow, pillars and rails at the stern."""
    for s in (1, -1):
        flip = np.array((s, 1, 1))
        def on(y, z, off):
            return (np.array(shell_at(y, z)) + (off, 0, 0)) * flip
        p.bar(on(-7.05, 0.66, 0.012), on(-7.02, 0.47, 0.022), 0.040, "dark", caps=True)
        for w in (-1, 1):
            p.bar(on(-7.02, 0.475, 0.024), on(-7.02 + w * 0.085, 0.56, 0.03), 0.042, "dark", width_b=0.02, caps=True)
        for y0, y1, z0, z1 in ((-7.46, -7.30, 0.72, 0.80), (-6.72, -6.50, 0.72, 0.80), (-6.15, -5.80, 0.70, 0.80)):
            quad = [on(y0, z0, 0.012), on(y1, z0, 0.012), on(y1, z1, 0.012), on(y0, z1, 0.012)]
            p.panel(quad if s > 0 else [quad[i] for i in (1, 0, 3, 2)], "dark")
    y = shell_at(SHELL[0][0], SILL)[1] - 0.02
    railing(p, [(0.60, y, SILL), (-0.60, y, SILL)], 0.08, 0.3, 2)
    for x in (-0.22, 0.22):
        p.bar((x, y - 0.02, SILL), (x, y + 0.03, 0.80), 0.04, "steel")
    for x in (-0.42, 0.42):
        bollards(p, x, y - 0.12, SILL)


# Island and weapons

def corners(y0, y1, w, cut, x):
    """Outline of a deckhouse with cut corners."""
    a, b = x - w / 2, x + w / 2
    return [(a + cut, y0), (b - cut, y0), (b, y0 + cut), (b, y1 - cut), (b - cut, y1), (a + cut, y1), (a, y1 - cut), (a, y0 + cut)]


def tower(p, level, x, z):
    """Island: narrow foot, overhanging glazed bridges, flight control on the deck side, funnel, two masts."""
    near, mid = level == 0, level < 2
    if not mid:
        block(p, -0.08, 1.60, 0.42, z, z + 0.40, x=x)
        block(p, -0.28, 0.90, 0.52, z + 0.40, z + 0.71, 0.56, side="bridge", x=x)
        block(p, 0.98, 1.50, 0.30, z + 0.40, z + 0.86, side="funnel", top="dark", x=x)
        block(p, 0.22, 0.58, 0.24, z + 0.71, z + 1.12, 0.12, 0.08, 0.08, "house_plain", x=x)
        p.bar((x, 0.40, z + 1.1), (x, 0.40, z + 1.55), 0.06, "steel")
        p.bar((x - 0.04, 1.98, z), (x - 0.04, 1.98, z + 1.0), 0.16, "lattice", width_b=0.10)
        return p.box(x - 0.28, 1.94, x + 0.20, 1.98, z + 1.0, z + 1.24, "radar", "steel")
    a, b, c, d, e = (z + h for h in (0.22, 0.40, 0.55, 0.71, 0.85))
    storey(p, corners(-0.08, 1.62, 0.42, 0.05, x), z, a, lip=0)
    second = storey(p, corners(-0.08, 1.56, 0.41, 0.05, x), a, b, lip=0.03)
    for ring, z0, z1 in ((corners(-0.24, 0.96, 0.46, 0.10, x), b, c), (corners(-0.30, 0.74, 0.50, 0.13, x), c, d), (corners(0.86, 1.34, 0.26, 0.06, x + 0.22), b + 0.004, c + 0.02)):
        slab(p, grow(ring, 0.025), z0 - 0.018, z0 + 0.010, "deck", "steel")  # floor of the overhang
        roof = storey(p, ring, z0, z1, "bridge", 0.03, -0.03, dense=1.3)
        if near and z1 != c:
            railing(p, [(*q, z1) for q in grow(roof, -0.015)], 0.065, 0.45, 1, True)
    storey(p, corners(0.10, 0.66, 0.32, 0.07, x), d, e, "bridge", 0.03, 0.0, dense=1.3)
    block(p, 0.99, 1.50, 0.30, b, z + 0.90, 0.25, 0.04, -0.05, "funnel", "dark", x - 0.05)
    # Main mast: closed foot, platforms, pole
    y, top = 0.42, z + 1.55
    block(p, y - 0.16, y + 0.16, 0.22, e, z + 1.10, 0.12, 0.08, 0.08, "house_plain", "deck", x)
    p.bar((x, y, z + 1.09), (x, y, top), 0.060, "mast", width_b=0.024)
    bedspring(p, level, x, -0.04, d, 0.32, 0.27, 24)
    lattice(p, level, 1.98, z, z + 1.00, 0.28, 0.13, x - 0.04)
    slab(p, corners(1.86, 2.10, 0.24, 0.05, x - 0.04), z + 0.99, z + 1.01, "deck", "steel")
    bedspring(p, level, x - 0.04, 1.98, z + 1.01, 0.56, 0.20, 152)
    if not near:
        return
    for k in (-1, 0, 1):  # uptakes
        p.cylinder(x - 0.05, 1.29 + k * 0.15, z + 0.89, z + 0.955, 0.06, 0.055, 6, "dark", 0.2, cap="dark")
    for h, w in ((1.10, 0.26), (1.29, 0.19)):
        ring = corners(y - w / 2, y + w / 2, w, 0.05, x)
        slab(p, ring, z + h, z + h + 0.016, "deck", "steel")
        railing(p, [(*q, z + h + 0.016) for q in grow(ring, -0.01)], 0.05, 0.3, 1, True)
    for h, half in ((1.225, 0.34), (1.38, 0.24)):
        yard(p, y, z + h, half, x, 0.03)
        for s in (-1, 1):
            p.cylinder(x + s * half * 0.78, y + 0.02, z + h, z + h + 0.06, 0.026, 0.018, 5, "white", 0.1, cap="white")
            wire(p, (x + s * half * 0.9, y + 0.03, z + h), (x + s * 0.13, y + 0.10, e), 0.012, "dark")
    p.box(x - 0.14, y - 0.10, x + 0.14, y - 0.075, z + 1.13, z + 1.19, "radar", "steel")  # navigation radar
    dome(p, 1, x + 0.10, 0.15, e, 0.055)
    dome(p, 1, x - 0.15, 0.62, d, 0.06)
    dome(p, 1, x + 0.15, 0.62, d, 0.06)
    dome(p, 1, x + 0.10, 1.48, b, 0.055)
    for s in (-1, 1):
        aa_director(p, 1, x + s * 0.16, -0.10, d, s * 25, 0.55)
        p.bar((x + s * 0.13, 0.20, e), (x + s * 0.17, 0.20, e + 0.36), 0.016, "steel", width_b=0.012)
    for v in (0.62, 1.15):
        rafts_on(p, x + 0.21, v, z + 0.05, 1, 1)
    p.box(x + 0.21, 0.10, x + 0.235, 0.24, z + 0.02, z + 0.15, "red", "steel")  # fire station
    ladder(p, (x + 0.245, 0.98, z), (x + 0.245, 0.70, a))
    ladder(p, (x + 0.02, 1.80, z), (x + 0.02, 1.58, b))
    railing(p, [(q[0], q[1], b) for q in (grow(second, -0.012)[i] for i in (4, 5, 6))], 0.065, 0.4, 1)
    p.box(x - 0.16, 1.70, x + 0.12, 1.84, z, z + 0.14, "house_plain", "steel")  # lockers at the foot of the after mast
    p.bar((x - 0.04, 1.92, z + 0.70), (x + 0.20, 1.92, z + 0.70), 0.03, "steel")
    dome(p, 1, x + 0.18, 1.92, z + 0.71, 0.045)


def point_gun(p, level, x, y, z, turn):
    """Rotary gun against missiles under its white radar drum, pointing to local -y."""
    p.at(x, y, z, turn)
    p.box(-0.055, -0.05, 0.055, 0.055, 0, 0.055, "steel")
    p.cylinder(0, 0.005, 0.105, 0.195, 0.038, 0.036, 6, "white", 0.2)
    p.cylinder(0, 0.005, 0.195, 0.225, 0.036, 0.016, 6, "white", 0.2, cap="white")
    if level == 1:
        p.box(-0.030, -0.025, 0.030, 0.035, 0.054, 0.108, "house_plain")
    if level == 0:
        for s in (-1, 1):
            p.box(s * 0.045 - 0.010, -0.03, s * 0.045 + 0.010, 0.04, 0.054, 0.135, "house_plain")
        p.bar((0, 0.06, 0.075), (0, -0.05, 0.088), 0.060, "steel", caps=True)
        p.bar((0, -0.05, 0.088), (0, -0.17, 0.102), 0.024, "dark", width_b=0.018, caps=True)
    p.at()


def box_launcher(p, level, x, y, z, turn):
    """Eight-cell launcher for short range missiles, pointing to local -y."""
    p.at(x, y, z, turn)
    p.cylinder(0, 0, 0, 0.06, 0.07, 0.055, 6, "steel", 0.2, cap="steel")
    for s in (-1, 1):
        p.bar((s * 0.060, 0.12, 0.105), (s * 0.060, -0.13, 0.155), 0.098, "house_plain", 0.105, caps=level > 0)
        if level == 0:
            p.panel([(s * 0.060 - 0.049, -0.140, 0.106), (s * 0.060 + 0.049, -0.140, 0.106), (s * 0.060 + 0.049, -0.120, 0.209), (s * 0.060 - 0.049, -0.120, 0.209)], "grille")
            p.panel([(s * 0.060 + 0.049, 0.130, 0.052), (s * 0.060 - 0.049, 0.130, 0.052), (s * 0.060 - 0.049, 0.110, 0.157), (s * 0.060 + 0.049, 0.110, 0.157)], "steel")
    p.at()


# Aircraft other ships could use. Nose to local -y, wheels on z; size is the length; level 0, 1 and 2 as for the ships

def tube_body(p, at, rings, strip, sides=6, tail=None, belly=0.5):
    """Round body through rings (v, half width, half height, middle height), the first one shrinking to a point."""
    uv = p.sheet.uv
    turn = [2 * math.pi * k / sides for k in range(sides)]
    hoops = [[at(w * math.cos(a), v, c + h * math.sin(a)) for a in turn] for v, w, h, c in rings]
    for i, (a, b) in enumerate(zip(hoops, hoops[1:])):
        for k in range(sides):
            j = (k + 1) % sides
            t0, t1 = (0.45 - belly * math.sin(turn[q]) for q in (k, j))
            if i == 0:
                p.face([at(0, rings[0][0], rings[0][3]), b[k], b[j]], [uv(strip, 0, (t0 + t1) / 2), uv(strip, 0.06, t0), uv(strip, 0.06, t1)])
            else:
                p.face([a[j], a[k], b[k], b[j]], [uv(strip, 0.06 * i, t1), uv(strip, 0.06 * i, t0), uv(strip, 0.06 * i + 0.06, t0), uv(strip, 0.06 * i + 0.06, t1)])
    if tail:
        p.face(hoops[-1][::-1], [uv(tail, 0.01 * k, 0.5) for k in range(sides)])


def glazing(p, at, front, wide, top, back):
    """Canopy of four faces: front and back point (v, height), widest place (half width, v, height), top (v, height)."""
    f, b, t = at(0, *front), at(0, *back), at(0, *top)
    r, l = at(wide[0], *wide[1:]), at(-wide[0], *wide[1:])
    uv = p.sheet.uv
    for tri in ((f, r, t), (l, f, t), (r, b, t), (b, l, t)):
        p.face(tri, [uv("canopy", 0.004, 0.9), uv("canopy", 0.026, 0.9), uv("canopy", 0.015, 0.2)])


# kind: wing (root front, hinge front, tip front, tip back, hinge back, root back as (x, v)), its height, tailplane, fins (foot x, tip x), fin outline (v, height)
JETS = {"fighter": (((0.045, -0.20), (0.20, 0.03), (0.37, 0.13), (0.37, 0.215), (0.20, 0.235), (0.07, 0.235)), 0.142, ((0.05, 0.34), (0.20, 0.44), (0.20, 0.51), (0.05, 0.47)),
                    ((-0.060, -0.105), (0.060, 0.105)), ((0.20, 0.155), (0.44, 0.155), (0.46, 0.335), (0.37, 0.335))),
        "light": (((0.045, -0.14), (0.20, 0.03), (0.35, 0.17), (0.35, 0.245), (0.20, 0.20), (0.06, 0.18)), 0.165, ((0.04, 0.33), (0.18, 0.46), (0.18, 0.52), (0.04, 0.45)),
                  ((0, 0),), ((0.18, 0.165), (0.46, 0.165), (0.50, 0.385), (0.40, 0.385))),
        "attack": (((0.045, -0.13), (0.22, -0.05), (0.45, 0.05), (0.45, 0.12), (0.22, 0.085), (0.045, 0.09)), 0.150, ((0.02, 0.34), (0.19, 0.42), (0.19, 0.48), (0.02, 0.45)),
                   ((0, 0),), ((0.26, 0.17), (0.47, 0.17), (0.50, 0.36), (0.42, 0.36)))}


def deck_jet(p, level, x, y, z, turn, kind="fighter", folded=False, size=0.80, strip="jet"):
    """Carrier jet: "fighter" with two engines and twin tails, "light" with one tail, "attack" with a round nose and
    engines at the flanks. About 115, 40 and 6 triangles."""
    p.at(x, y, z, turn)

    def at(u, v, w):
        return u * size, v * size, w * size
    wing, high, plane, fins, fin = JETS[kind]
    if level == 2:
        roof = at(0, -0.10, 0.20), at(0, 0.44, 0.17)
        for s in (1, -1):
            quad = [at(s * 0.02, -0.48, 0.10), at(s * 0.09, 0.46, 0.09), roof[1], roof[0]]
            p.panel(quad if s > 0 else [quad[i] for i in (1, 0, 3, 2)], strip)
        w = 0.20 if folded else 0.37
        p.panel([at(-w, 0.02, high), at(w, 0.02, high), at(w, 0.23, high), at(-w, 0.23, high)], strip)
        return p.at()
    if level:
        p.bar(at(0, 0.46, 0.125), at(0, -0.12, 0.13), 0.15 * size, strip, 0.08 * size, caps=True)
        p.bar(at(0, -0.12, 0.14), at(0, -0.50, 0.125), 0.10 * size, strip, 0.11 * size, width_b=0.015 * size)
        blade(p, [at(0, *q) for q in fin], strip)
    elif kind == "attack":
        tube_body(p, at, ((-0.50, 0, 0, 0.135), (-0.44, 0.045, 0.048, 0.140), (-0.24, 0.056, 0.070, 0.150), (0.10, 0.046, 0.055, 0.155), (0.49, 0.010, 0.018, 0.168)), strip)
        for s in (-1, 1):
            p.bar(at(s * 0.060, -0.27, 0.115), at(s * 0.052, 0.16, 0.120), 0.060 * size, strip, 0.080 * size, width_b=0.045 * size)
            p.panel([at(s * 0.060 + u, -0.271, 0.115 + v) for u, v in ((-0.03, -0.04), (0.03, -0.04), (0.03, 0.04), (-0.03, 0.04))], "dark")
        glazing(p, at, (-0.38, 0.190), (0.042, -0.24, 0.200), (-0.25, 0.258), (-0.04, 0.205))
    else:
        w = 1 if kind == "fighter" else 0.72
        tube_body(p, at, ((-0.50, 0, 0, 0.120), (-0.36, 0.034, 0.036, 0.130), (-0.20, 0.046, 0.052, 0.140), (0.06, 0.040, 0.044, 0.148)), strip)
        hoops = [[at(a * w * u, v, q) for a, q in ((1, low), (1, top), (-1, top), (-1, low))] for v, u, low, top in ((-0.13, 0.092, 0.088, 0.160), (0.18, 0.092, 0.085, 0.170), (0.45, 0.068, 0.105, 0.160))]
        for a, b in zip(hoops, hoops[1:]):  # engines behind their intakes
            for k in range(4):
                j = (k + 1) % 4
                p.panel([a[k], b[k], b[j], a[j]] , strip)
        p.panel([hoops[0][i] for i in (3, 0, 1, 2)], "dark")
        p.panel([hoops[-1][i] for i in (0, 3, 2, 1)], "dark")
        glazing(p, at, (-0.35, 0.158), (0.034, -0.23, 0.175), (-0.24, 0.232), (-0.03, 0.182))
    for s in (-1, 1):
        flat = [at(s * u, v, high) for u, v in wing]
        if not folded:
            blade(p, flat[:1] + flat[2:4] + flat[5:] if level else flat, strip)
        else:
            blade(p, [flat[i] for i in (0, 1, 4, 5)], strip)
            tip = [at(s * (wing[1][0] - 0.04), v, high + wing[2][0] - wing[1][0]) for v in (wing[2][1], wing[3][1])]
            blade(p, [flat[1], flat[4], tip[1], tip[0]], strip)
        if level == 0:
            blade(p, [at(s * u, v, 0.135 if kind == "fighter" else 0.150) for u, v in plane], strip)
            u, v = 0.155, wing[1][1] + 0.08  # store under the wing
            p.bar(at(s * u, v - 0.13, high - 0.042), at(s * u, v + 0.12, high - 0.042), 0.038 * size, "white" if kind == "light" else strip, width_b=0.020 * size)
            blade(p, [at(s * 0.065, q, h) for q, h in ((0.10, 0), (0.15, 0), (0.14, 0.10), (0.11, 0.10))], "dark")
    if level == 0:
        for u, v in fins:
            blade(p, [at(v if h > 0.2 else u, q, h) for q, h in fin], strip)
        blade(p, [at(0, q, h) for q, h in ((-0.27, 0), (-0.22, 0), (-0.23, 0.10), (-0.26, 0.10))], "dark")
    p.at()


def radar_plane(p, level, x, y, z, turn, folded=False, size=0.86, strip="jet"):
    """Twin-propeller early warning aircraft with the radar dish on its back. About 170, 38 and 16 triangles."""
    p.at(x, y, z, turn)

    def at(u, v, w):
        return u * size, v * size, w * size

    def disc(n, r, c, low, high):  # dish of two flat cones
        uv, rim = p.sheet.uv, [at(r * math.cos(2 * math.pi * k / n), c + r * math.sin(2 * math.pi * k / n), (low + high) / 2) for k in range(n)]
        for k in range(n):
            a, b = rim[k], rim[(k + 1) % n]
            p.face([a, b, at(0, c, high)], [uv(strip, 0.02, 0.6), uv(strip, 0.06, 0.6), uv(strip, 0.04, 0.2)])
            if level < 2:
                p.face([b, a, at(0, c, low)], [uv(strip, 0.02, 0.9), uv(strip, 0.06, 0.9), uv(strip, 0.04, 0.95)])
    disc((12, 8, 6)[level], 0.215, 0.06, 0.275, 0.325)
    half = 0.17 if folded else 0.68
    if level:
        p.bar(at(0, 0.46, 0.16), at(0, -0.46, 0.13), 0.11 * size, strip, width_b=0.09 * size, caps=level == 1)
        p.panel([at(-half, -0.13, 0.195), at(half, -0.13, 0.195), at(half, 0.06, 0.195), at(-half, 0.06, 0.195)], strip)
        if level == 1:
            p.bar(at(-0.20, 0.44, 0.18), at(0.20, 0.44, 0.18), 0.09 * size, strip, 0.015 * size)
        return p.at()
    tube_body(p, at, ((-0.48, 0, 0, 0.115), (-0.42, 0.044, 0.044, 0.125), (-0.26, 0.060, 0.072, 0.135), (0.14, 0.056, 0.068, 0.140), (0.47, 0.012, 0.024, 0.175)), strip)
    glazing(p, at, (-0.43, 0.160), (0.045, -0.34, 0.180), (-0.35, 0.222), (-0.20, 0.200))
    p.bar(at(0, 0.02, 0.19), at(0, 0.05, 0.285), 0.035 * size, "steel", 0.10 * size)
    for s in (-1, 1):
        inner = [at(s * 0.03, -0.15, 0.195), at(s * 0.19, -0.14, 0.195), at(s * 0.19, 0.05, 0.195), at(s * 0.03, 0.06, 0.195)]
        blade(p, inner, strip)
        if folded:  # outer wings turned back along the body
            blade(p, [at(s * 0.20, -0.03, 0.245), at(s * 0.21, 0.42, 0.225), at(s * 0.21, 0.42, 0.125), at(s * 0.20, -0.03, 0.075)], strip)
        else:
            blade(p, [inner[1], at(s * 0.68, -0.09, 0.215), at(s * 0.68, 0.02, 0.215), inner[2]], strip)
        p.bar(at(s * 0.165, 0.10, 0.160), at(s * 0.165, -0.26, 0.150), 0.060 * size, strip, 0.080 * size, width_b=0.045 * size, caps=True)
        for a in (0.4, 0.4 + math.pi / 2):  # propeller
            c, e = math.cos(a), math.sin(a)
            blade(p, [at(s * 0.165 + c * u - e * w, -0.275, 0.150 + e * u + c * w) for u, w in ((-0.105, -0.011), (0.105, -0.011), (0.105, 0.011), (-0.105, 0.011))], "dark")
        blade(p, [at(s * 0.01, 0.38, 0.185), at(s * 0.21, 0.39, 0.205), at(s * 0.21, 0.47, 0.205), at(s * 0.01, 0.47, 0.185)], strip)
        for u in (0.09, 0.21):
            blade(p, [at(s * u, 0.37, 0.155), at(s * u, 0.49, 0.155), at(s * u, 0.49, 0.275), at(s * u, 0.42, 0.275)], strip)
        blade(p, [at(s * 0.165, v, h) for v, h in ((-0.05, 0), (0.01, 0), (0, 0.13), (-0.04, 0.13))], "dark")
    blade(p, [at(0, v, h) for v, h in ((-0.38, 0), (-0.32, 0), (-0.33, 0.09), (-0.37, 0.09))], "dark")
    p.at()


def deck_helicopter(p, level, x, y, z, turn, folded=False, size=0.80, strip="helo"):
    """Naval helicopter with a sloping tail; folded lays the rotor blades back. About 102, 48 and 8 triangles."""
    p.at(x, y, z, turn)

    def at(u, v, w):
        return u * size, v * size, (w if level == 0 else w - 0.045) * size  # without wheels it sits on its belly
    if level:
        p.bar(at(0, 0.12, 0.13), at(0, -0.38, 0.11), 0.15 * size, "house_plain", 0.16 * size, width_b=0.10 * size, caps=True)
        if level == 1:
            p.bar(at(0, 0.12, 0.16), at(0, 0.50, 0.16), 0.08 * size, "house_plain", width_b=0.03 * size)
            blade(p, [at(0, 0.40, 0.15), at(0, 0.48, 0.15), at(0, 0.56, 0.30), at(0, 0.50, 0.30)], "jet")
            p.bar(at(0, -0.17, 0.225), at(0, 0.12, 0.225), 0.080 * size, "steel", 0.050 * size, caps=True)
            p.bar(at(0, -0.40, 0.115), at(0, -0.36, 0.115), 0.075 * size, "canopy", 0.10 * size, caps=True)
        return p.at()
    hoops = [[at(a * w, v, h) for a, h in ((1, low), (1, top), (0.62, roof), (-0.62, roof), (-1, top), (-1, low))]
             for v, w, low, top, roof in ((-0.40, 0.040, 0.065, 0.100, 0.115), (-0.27, 0.074, 0.045, 0.140, 0.195), (0.12, 0.074, 0.045, 0.160, 0.215), (0.48, 0.016, 0.135, 0.165, 0.180))]
    uv = p.sheet.uv
    for i, (a, b) in enumerate(zip(hoops, hoops[1:])):
        for k in range(6):
            j = (k + 1) % 6
            s0, s1 = ((0.065, 0.12), (0, 0.0625), (0.07, 0.12))[i]
            glass = i == 0 and k in (1, 2, 3)
            t = (0.95, 0.1) if k == 0 else (0.1, 0.95) if k == 4 else (0.05, 0.12)
            p.face([a[k], b[k], b[j], a[j]], [uv("canopy" if glass else strip, u, v) for u, v in ((s0, t[0]), (s1, t[0]), (s1, t[1]), (s0, t[1]))])
    p.panel([hoops[0][5], hoops[0][0], hoops[0][1], hoops[0][4]], "jet")
    p.bar(at(0, -0.17, 0.225), at(0, 0.12, 0.225), 0.080 * size, "steel", 0.050 * size, width_b=0.055 * size, caps=True)
    blade(p, [at(0, 0.38, 0.15), at(0, 0.48, 0.14), at(0, 0.58, 0.32), at(0, 0.52, 0.32)], "jet")
    blade(p, [at(-0.11, 0.42, 0.155), at(0.11, 0.42, 0.155), at(0.11, 0.48, 0.155), at(-0.11, 0.48, 0.155)], "jet")
    p.bar(at(0, -0.06, 0.24), at(0, -0.06, 0.30), 0.040 * size, "dark")
    for k in range(4):  # rotor
        a = math.radians((68, 82, 98, 112)[k] if folded else 40 + 90 * k)
        c, e, r = math.cos(a), math.sin(a), 0.46
        blade(p, [at(c * u - e * w, -0.06 + e * u + c * w, 0.292 - (0.02 if u > 0.1 else 0)) for u, w in ((0, -0.012), (r, -0.014), (r, 0.014), (0, 0.012))], "dark")
    for a in (0.3, 0.3 + math.pi / 2):  # tail rotor
        c, e = math.cos(a) * 0.085, math.sin(a) * 0.085
        thin(p, [at(0.02, 0.53 + u, 0.27 + v) for u, v in ((-c, -e), (-c + 0.012, -e - 0.012), (c + 0.012, e - 0.012), (c, e))], "dark")
    for s in (-1, 1):
        blade(p, [at(s * 0.085, v, h) for v, h in ((-0.23, 0), (-0.17, 0), (-0.17, 0.09), (-0.23, 0.09))], "dark")
    blade(p, [at(0, v, h) for v, h in ((0.22, 0), (0.27, 0), (0.27, 0.11), (0.23, 0.11))], "dark")
    p.at()
