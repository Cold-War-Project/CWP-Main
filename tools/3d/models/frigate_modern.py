"""The model frigate_modern, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *
from models.carrier_super import box_launcher, corners, deck_helicopter
from models.destroyer_missile import chaff_launcher, clipper_hull, mirrored_ring, raft_drums, whip
from models.destroyer_modern import (boat_recess, cell_block, closed_mast, cut_wall, landing_pad, leaning_house, louvres, on_wall, plate, raise_deck, recess,
                                     roller_door, ship_missiles, side_nets, tucked)

STERN, STEM, WIDE, DECK, UNDER = 4.20, -4.42, 0.98, 0.48, (0.05, 0.42)
# y, share of the full breadth on deck and on the water
RIBS = ((4.20, 0.86, 0.70), (3.70, 0.885, 0.735), (3.20, 0.91, 0.77), (2.55, 0.945, 0.81), (1.75, 1, 0.835), (0.90, 1, 0.84), (-0.60, 1, 0.80), (-1.15, 0.995, 0.73),
        (-1.72, 0.97, 0.63), (-2.20, 0.925, 0.52), (-2.70, 0.85, 0.39), (-3.15, 0.745, 0.275), (-3.55, 0.60, 0.175), (-3.87, 0.44, 0.10), (-4.13, 0.27, 0.052),
        (-4.32, 0.12, 0.025), (-4.42, 0.03, 0.012))
FULL = tuple(((STERN - y) / (STERN - STEM), top, water) for y, top, water in RIBS)
LINES = (FULL, tuple(FULL[i] for i in range(17) if i not in (1, 2, 7)), tuple(FULL[i] for i in (0, 3, 4, 6, 8, 10, 12, 14, 16)))
LEAN = 0.17  # how much the sides of the houses fall inwards for each unit of height
L1, L2, L3, AFT = DECK + 0.36, DECK + 0.64, DECK + 0.785, DECK + 0.42  # roofs: funnel house, bridge house, bridge, hangar
# Ends of the houses in the side view: y at the height of the deck and how far they lean aft for each unit of height
NOSE, BRIDGE, TOWER, WAIST, SHED, DOOR = (-1.72, 0.22), (-1.02, -0.12), (-0.60, -0.12), (0.28, 0), (0.88, 0), (2.55, -0.07)
BOATS, TORPEDOES = (-0.46, 0.13), (1.06, 1.40)  # openings in the side, from y to y


def build(sheet, level):
    """General purpose ship of 2000 to 2046: one leaning side from the knuckle at the main deck up to the roofs, enclosed foredeck, ball radar on a slim mast."""
    p = docks.Part(sheet)
    near, mid = level == 0, level < 2
    d = clipper_hull(p, level, STERN, STEM, WIDE, DECK, 0.22, LINES[level], UNDER, "side_plain")
    raise_deck(p)
    forecastle(p, level)

    # Bridge house: front, cut corners and sides are planes from the deck to the roof of the bridge
    front = [(0.30 - 0.05 * (z - DECK), -1.90 + 0.30 * (z - DECK), z) for z in (d + p.rise(-1.90) - 0.01, L1, L2, L3)]
    nose = [edge_at(p, NOSE)] + [side_at(p, NOSE, z) for z in (L1, L2, L3)]
    for k, strip, dense in ((0, "house_plain", 1), (1, "house_plain", 1), (2, "bridge", 1.35)):
        a, b, u, v = front[k], front[k + 1], nose[k], nose[k + 1]
        s = dense * p.sheet.strips[strip][1] / 2048 / (b[2] - a[2])
        p.face([(-a[0], *a[1:]), a, b, (-b[0], *b[1:])], [p.sheet.uv(strip, x * s, t) for x, t in ((-a[0], 1), (a[0], 1), (b[0], 0), (-b[0], 0))])
        both(p, [a, u, v, b], [p.sheet.uv(strip, x * s, t) for x, t in ((a[0], 1), (a[0] + math.dist(a, u), 1), (b[0] + math.dist(b, v), 0), (b[0], 0))])
    belt(p, NOSE, (-0.60, 0), None, L1)
    belt(p, NOSE, TOWER, L1, L2)
    belt(p, NOSE, BRIDGE, L2, L3, "bridge", 1.35)
    across(p, BRIDGE, L2, L3, "bridge", 1.35)
    across(p, TOWER, L1, L2)
    roof(p, L3, [front[3][:2]], NOSE, BRIDGE)
    roof(p, L2, [], BRIDGE, TOWER)

    # Funnel house, waist and hangar
    roof(p, L1, [], TOWER, WAIST)
    roof(p, AFT, [], SHED, DOOR)
    walls = [bulkhead(p, WAIST, L1, d, 1), bulkhead(p, SHED, AFT, d, -1), bulkhead(p, DOOR, AFT, d, 1, mid)]
    if mid:
        for s in (-1, 1):
            openings(p, level, s)
        hole = (-0.29, 0.29, 0.012, 0.345)
        cut_wall(p, walls[2], [hole])
        recess(p, walls[2], hole, 0.55, back="house" if near else "dark")
        roller_door(p, level, walls[2], hole, 0.34, 9)
        belt(p, (1.75, 0), DOOR, None, AFT)
    else:
        belt(p, (-0.60, 0), WAIST, None, L1)
        belt(p, SHED, DOOR, None, AFT)
        p.panel([(0.29, 2.563, d), (-0.29, 2.563, d), (-0.29, 2.541, d + 0.32), (0.29, 2.541, d + 0.32)], "dark")
    belt(p, WAIST, SHED, None, DECK + 0.14)  # screen before the missiles
    lining(p, [WAIST[0], SHED[0]], [DECK + 0.14] * 2)
    for y, s in ((0.445, 1), (0.715, -1)):
        ship_missiles(p, level, -s * 0.03, y, d, 90 * s, 0.52)

    # Masts, funnel, sensors
    y = closed_mast(p, level, 0, -0.82, L2 - 0.005, 1.645, (0.30, 0.34), (0.135, 0.15), 0.04, "composite" if mid else "house_plain")
    if mid:
        slab(p, corners(y - 0.10, y + 0.10, 0.19, 0.055, 0), 1.640, 1.656, "deck", "steel")
        p.cylinder(0, y, 1.65, 1.69, 0.075, 0.085, (10, 6)[level], "steel", 0.3)
    ball(p, 0, y, 1.775, 0.132, (12, 8, 5)[level], (6, 4, 3)[level])
    slim_stack(p, level, -0.13, L1 - 0.005, L1 + 0.38)
    tower(p, level, 1.22, AFT - 0.005)
    if mid:
        p.bar((0, y, 1.90), (0, y, 2.005), 0.022, "steel", width_b=0.014)
        box_launcher(p, level, 0, 2.20, pedestal(p, level, 0, 2.20, AFT, 0.10, 0.10), 180)
        dome(p, 1, 0, -1.40, pedestal(p, level, 0, -1.40, L3, 0.05, 0.05), 0.058)  # fire control
        for s in (-1, 1):
            dome(p, level or 1, s * 0.27, 1.60, AFT - 0.005, 0.062)
            dome(p, level or 1, s * 0.25, -0.98, L2 - 0.005, 0.052)
    if mid:
        h = d + p.rise(-3.25)
        p.cylinder(0, -3.25, h - 0.03, h + 0.032, 0.165, 0.160, (16, 8)[level], "steel", 0.4, cap="deck")
        landing_pad(p, level, 2.64, 4.00, 0.420, 0.385, d, 3.30, 0.27)
    cell_block(p, level, -0.18, -2.76, 0.18, -2.36, d + p.rise(-2.76), 2)
    deck_helicopter(p, level, 0, 3.27, d + (0.006 if mid else 0), 0, size=0.72)
    if level == 1:
        for s in (-1, 1):
            p.bar((s * 0.345, 1.18, AFT + 0.030), (s * 0.345, 1.46, AFT + 0.030), 0.065, "white", caps=True)
            p.bar((s * 0.05, -0.79, 1.53), (s * 0.27, -0.76, 1.55), 0.034, "house_plain", caps=True)
        p.box(-0.381, 0.13, -0.309, 0.216, L1 - 0.005, L1 + 0.13, "crane")
        p.bar((-0.345, 0.14, L1 + 0.115), (-0.345, -0.23, L1 + 0.14), 0.042, "crane", caps=True)
    if mid:
        ports(p, level)
    if near:
        mast_gear(p, y)
        roof_gear(p, d)
        wall_gear(p, walls)
        deck_gear(p, d)
    return p, {"gun_fore": (0, -3.25, d + 0.032), "missile_fore": (0.132, -2.586, d + 0.015)}


# The leaning side. A column is (y at the height of the deck, how far it leans aft for each unit of height)

def edge_at(p, column):
    """Point of the knuckle, port side, where a column begins."""
    def on(y):
        return tuple(float(np.interp(-y, [-q[1] for q in p.edge], [q[i] for q in p.edge])) for i in (0, 2))
    y = column[0] + column[1] * (on(column[0])[1] - DECK)
    x, z = on(y)
    return x, y, z


def side_at(p, column, z):
    """Point of the leaning side, port, on a column at the height z."""
    y = column[0] + column[1] * (z - DECK)
    x, _, h = edge_at(p, (y, 0))
    return x - LEAN * (z - h), y, z


def both(p, ring, marks):
    """Face on the port side and its mirror image."""
    p.face(ring, marks)
    p.face([(-x, y, z) for x, y, z in ring[::-1]], marks[::-1])


def belt(p, a, b, z0, z1, strip="house_plain", dense=1.0):
    """Both sides between two columns, from z0 (None: the knuckle) to z1, bent where the hull bends."""
    bends = [q[1] for q in p.edge if max(a[0], a[0] + a[1] * (z1 - DECK)) + 0.02 < q[1] < min(b[0], b[0] + b[1] * (z1 - DECK)) - 0.02]
    low, high = [], []
    for column in [a] + [(y, 0) for y in sorted(bends)] + [b]:
        low.append(edge_at(p, column) if z0 is None else side_at(p, column, z0))
        high.append(side_at(p, column, z1))
    foot = DECK if z0 is None else z0
    scale = dense * p.sheet.strips[strip][1] / p.sheet.size / (z1 - foot if strip == "bridge" else 0.36)
    for i in range(len(low) - 1):
        ring = [low[i], low[i + 1], high[i + 1], high[i]]
        both(p, ring, [p.sheet.uv(strip, q[1] * scale, t) for q, t in zip(ring, (1, 1, 0, 0) if z1 - foot > 0.13 else (1, 1, 0.65, 0.65))])


def lining(p, ys, tops, thick=0.016):
    """Inside and upper edge of a side that stands free above the deck, through the y's with the heights tops."""
    for (y0, t0), (y1, t1) in zip(zip(ys, tops), zip(ys[1:], tops[1:])):
        a, b, c, e = edge_at(p, (y0, 0)), edge_at(p, (y1, 0)), side_at(p, (y1, 0), t1), side_at(p, (y0, 0), t0)

        def inner(q, drop=0.0):
            return max(q[0] - thick, 0.003), q[1], q[2] - drop
        for ring, strip, rows in (([inner(b, 0.02), inner(a, 0.02), inner(e), inner(c)], "house_plain", (0.95, 0.95, 0.5, 0.5)), ([e, c, inner(c), inner(e)], "steel", (0.8, 0.8, 0.2, 0.2))):
            both(p, ring, [p.sheet.uv(strip, q[1] * 0.11, t) for q, t in zip(ring, rows)])


def across(p, column, z0, z1, strip="house_plain", dense=1.0):
    """After wall on a roof, from side to side."""
    a, b = side_at(p, column, z0), side_at(p, column, z1)
    s = dense * p.sheet.strips[strip][1] / p.sheet.size / (z1 - z0)
    p.face([a, (-a[0], *a[1:]), (-b[0], *b[1:]), b], [p.sheet.uv(strip, x * s, t) for x, t in ((-a[0], 1), (a[0], 1), (b[0], 0), (-b[0], 0))])


def bulkhead(p, column, z1, d, way, hollow=False):
    """Wall from the sunk deck up to a roof, facing aft (way 1) or forward (-1); hollow leaves the middle for cut_wall. Returns the wall."""
    e, c = edge_at(p, column), side_at(p, column, z1)
    a = (e[0] - 0.03, column[0] + column[1] * (d - DECK), d)
    s = 80 / 2048 / (z1 - d)

    def put(ring):
        p.face(ring, [p.sheet.uv("house_plain", -way * q[0] * s, (z1 - q[2]) / (z1 - d)) for q in ring])
    wall = [(way * a[0], *a[1:]), (-way * a[0], *a[1:]), (-way * c[0], *c[1:]), (way * c[0], *c[1:])]
    if not hollow:
        put(wall)
    for w in (way, -way):
        ring = [(w * q[0], *q[1:]) for q in (e, a, c)]
        put(ring if w == way else ring[::-1])
    return wall


def roof(p, z, first, a, b):
    """Deck between two columns; first holds points in front of them, port side."""
    bends = [q[1] for q in p.edge if a[0] + a[1] * (z - DECK) + 0.02 < q[1] < b[0] + b[1] * (z - DECK) - 0.02]
    slab_top(p, mirrored_ring(*first, *[side_at(p, column, z)[:2] for column in [a] + [(y, 0) for y in sorted(bends)] + [b]]), z, "deck")


def forecastle(p, level):
    """High bulwark round the foredeck: the leaning side carried on from the bridge house to the stem."""
    ys = [q[1] for q in p.edge if q[1] < -1.80 and abs(q[1] + 2.70) > 0.06][::-1]
    ys = sorted(ys + [-2.62])
    high = [0.085 if y < -2.6 else 0.085 + 0.20 * (y + 2.62) / 0.90 for y in ys]
    tops = [edge_at(p, (y, 0))[2] + h for y, h in zip(ys, high)]
    last = edge_at(p, NOSE)
    end = side_at(p, NOSE, last[2] + 0.285)
    low = [edge_at(p, (y, 0)) for y in ys] + [last]
    top = [side_at(p, (y, 0), t) for y, t in zip(ys, tops)] + [end]
    top = [(max(x, 0.006), y, z) for x, y, z in top]
    for i in range(len(low) - 1):
        ring = [low[i], low[i + 1], top[i + 1], top[i]]
        both(p, ring, [p.sheet.uv("house_plain", q[1] * 0.1085, 1 - (q[2] - e[2]) / 0.36) for q, e in zip(ring, (low[i], low[i + 1], low[i + 1], low[i]))])
    lining(p, ys + [end[1]], tops + [end[2]])
    (x, y, z), (u, _, t) = low[0], top[0]
    p.panel([(-x, y, z), (x, y, z), (u, y, t), (-u, y, t)], "steel")  # stem
    p.bar((0, y + 0.024, z - 0.055), (0, y + 0.010, z + 0.004), 2 * x + 0.006, "steel", 0.044, caps=True)
    p.panel([(-u, y, t + 0.001), (u, y, t + 0.001), (0.018, y + 0.10, t - 0.001), (-0.018, y + 0.10, t - 0.001)], "steel")


def openings(p, level, s):
    """Sides of the funnel house and of the hangar with boat bay, torpedo port and what lies between."""
    for y0, y1, z1, (v0, v1), low, high in ((-0.60, WAIST[0], L1, BOATS, 0.050, 0.265), (SHED[0], 1.75, AFT, TORPEDOES, 0.115, 0.245)):
        wall = [edge_at(p, (y0, 0)), edge_at(p, (y1, 0)), side_at(p, (y1, 0), z1), side_at(p, (y0, 0), z1)]
        if s < 0:
            wall = [(-x, y, z) for x, y, z in (wall[i] for i in (1, 0, 3, 2))]
        middle = (y0 + y1) / 2
        a, b = sorted((s * (v0 - middle), s * (v1 - middle)))
        hole = (a, b, low, high)
        cut_wall(p, wall, [hole])
        if low < 0.1:
            boat_recess(p, level, wall, hole, 0.19, 0.18 if s > 0 else 0.26)
        else:
            inside = recess(p, wall, hole, 0.13, back="dark")
            roller_door(p, level, wall, hole, 0.38, 4)
            for k in (-1, 1) if level == 0 else ():
                drum(p, inside((a + b) / 2 + s * 0.13, low + 0.034, 0.075 + k * 0.028), inside((a + b) / 2 - s * 0.14, low + 0.034, 0.030 + k * 0.028), 0.025, "house_plain", "dark")
        if level:
            continue
        for z in (low - 0.012, high):  # frame
            plate(p, wall, (a + b) / 2, z, b - a + 0.024, 0.012, "steel")
        for q in (a - 0.006, b + 0.006):
            plate(p, wall, q, low, 0.012, high - low, "steel")
        if low > 0.1:
            door(p, wall, s * (0.965 - middle))
            louvres(p, wall, s * (1.58 - middle), 0.17, 0.22, 0.13)
        else:
            door(p, wall, s * (0.205 - middle))
    if level == 0:
        a, b = edge_at(p, (1.75, 0)), edge_at(p, DOOR)
        wall = [a, b, side_at(p, DOOR, AFT), side_at(p, (1.75, 0), AFT)]
        if s < 0:
            wall = [(-x, y, z) for x, y, z in (wall[i] for i in (1, 0, 3, 2))]
        door(p, wall, s * 0.27)
        plate(p, wall, s * -0.05, 0.20, 0.10, 0.09, "steel", 0.007)
        a, b = edge_at(p, (-1.15, 0)), edge_at(p, (-0.60, 0))
        wall = [a, b, side_at(p, (-0.60, 0), L1), side_at(p, (-1.15, 0), L1)]
        if s < 0:
            wall = [(-x, y, z) for x, y, z in (wall[i] for i in (1, 0, 3, 2))]
        door(p, wall, s * -0.12)
        louvres(p, wall, s * 0.10, 0.17, 0.20, 0.13)


def door(p, wall, x, z=0.026):
    """Watertight door in its frame, with a lamp above it."""
    plate(p, wall, x, z, 0.080, 0.150, "steel", 0.006)
    plate(p, wall, x, z + 0.006, 0.066, 0.138, "gun", 0.011)
    plate(p, wall, x, z + 0.165, 0.030, 0.014, "lamp", 0.010)


# Masts, funnel, radars

def ball(p, x, y, z, r, n, rings, strip="white"):
    """Faceted radome."""
    turns = [2 * math.pi * k / n for k in range(n)]
    hoops = [[(x + r * math.sin(t) * math.cos(a), y + r * math.sin(t) * math.sin(a), z - r * math.cos(t)) for a in turns]
             for t in (math.pi * (0.14 + 0.86 * k / rings) for k in range(rings))]
    for i, (a, b) in enumerate(zip(hoops, hoops[1:])):
        loft(p, a, b, strip, (0.95 - 0.85 * i / rings, 0.95 - 0.85 * (i + 1) / rings))
    for i in range(n):
        p.face([hoops[-1][i], hoops[-1][(i + 1) % n], (x, y, z + r)], [p.sheet.uv(strip, 0.01 * k, 0.1) for k in (i, i + 1, i)])


def pedestal(p, level, x, y, z, r, high):
    """Eight-sided foot of a sensor or launcher; returns the height of its top."""
    p.cylinder(x, y, z - 0.005, z + high, r, r * 0.82, (8, 6)[level], "house_plain", 0.4, cap="deck")
    return z + high


def slim_stack(p, level, y, z0, z1):
    """Narrow raked casing with two uptakes one behind the other, between low intake houses. Adds one place to p.smoke."""
    w, long, tall = 0.27, 0.56, z1 - z0
    p.smoke = getattr(p, "smoke", []) + [(0, y + 0.06, z1 + 0.10)]
    low = [(-0.17, y - 0.38), (0.17, y - 0.38), (0.255, y - 0.29), (0.255, y + 0.20), (0.20, y + 0.25), (-0.20, y + 0.25), (-0.255, y + 0.20), (-0.255, y - 0.29)]
    _, sides = leaning_house(p, low if level < 2 else [low[i] for i in (0, 1, 4, 5)], z0, z0 + 0.155, 0.030)
    ring = corners(y - long / 2, y + long / 2, w, 0.055, 0) if level < 2 else [(-w / 2, y - long / 2), (w / 2, y - long / 2), (w / 2, y + long / 2), (-w / 2, y + long / 2)]
    lean = [0.13, 0.085, 0.030, 0.005, -0.05, 0.005, 0.030, 0.085] if level < 2 else [0.13, 0.030, -0.05, 0.030]
    neck = z0 + tall * 0.84
    high, walls = leaning_house(p, ring, z0, neck, lean, top=None)
    rim, _ = leaning_house(p, high, neck, z1, [v * 0.19 for v in lean], "dark", "dark")
    for k in (-1, 1):
        c = y + 0.045 + k * 0.105
        flue = corners(c - 0.085, c + 0.085, 0.150, 0.045, 0) if level == 0 else [(-0.075, c - 0.085), (0.075, c - 0.085), (0.075, c + 0.085), (-0.075, c + 0.085)]
        top = [(u, v + 0.030, z1 + 0.075) for u, v in flue]
        loft(p, [(*q, z1 - 0.004) for q in flue], top, "steel" if level < 2 else "dark")
        if level:
            slab_top(p, [q[:2] for q in top], z1 + 0.075, "dark")
            continue
        lip = tucked([q[:2] for q in top], 0.013)
        loft(p, top, [(*q, z1 + 0.075) for q in lip], "dark")
        loft(p, [(*q, z1 + 0.075) for q in lip], [(*q, z1 + 0.035) for q in lip], "dark")
        slab_top(p, lip, z1 + 0.035, "dark")
    if level == 0:
        for i, s in ((2, 1), (6, -1)):
            for v in (-0.12, 0.12):
                louvres(p, sides[i], v, 0.030, 0.17, 0.090)
            louvres(p, walls[i], 0.0, tall * 0.52, 0.28, tall * 0.18, 1)
        louvres(p, sides[0], 0, 0.030, 0.23, 0.090)
        plate(p, walls[4], 0, 0.02, 0.055, tall * 0.76, "mast", 0.006)  # ladder up the back
    elif level == 1:
        for i in (2, 6):
            plate(p, sides[i], 0, 0.030, 0.38, 0.090, "grille", 0.012)


def tower(p, level, y, z):
    """Second mast: a thick low tower that carries the drum of the volume search radar."""
    n, top = (16, 10, 6)[level], z + 0.235
    closed_mast(p, level, 0, y, z, top, (0.40, 0.44), (0.27, 0.29), 0.02)
    y += 0.02
    p.cylinder(0, y, top - 0.005, top + 0.045, 0.105, 0.120, n, "steel", 0.4)
    if level < 2:
        p.cylinder(0, y, top + 0.045, top + 0.060, 0.120, 0.150, n, "dark", 0.4)
    p.cylinder(0, y, top + 0.060 * (level < 2) + 0.045 * (level == 2), top + 0.215, 0.150, 0.146, n, "house_plain", 0.6)
    p.cylinder(0, y, top + 0.215, top + 0.245, 0.146, 0.095, n, "house_plain", 0.6, cap="house_plain")
    if level == 0:
        p.cylinder(0, y, top + 0.085, top + 0.190, 0.1535, 0.1525, n, "radar", 1.2)  # aerials


# Gear

def ports(p, level):
    """Openings of the enclosed mooring decks in bow and quarter, drawn as dark holes with frames."""
    ys = [q[1] for q in p.edge]
    for y0, y1 in ((-4.06, -3.90), (-3.80, -3.60), (-3.50, -3.24), (3.76, 4.00)):
        cuts = [y0] + sorted(y for y in ys if y0 + 0.01 < y < y1 - 0.01) + [y1]
        for a, b in zip(cuts, cuts[1:]):
            both(p, [p.side(a, 0.79, 0.006), p.side(b, 0.79, 0.006), p.side(b, 0.94, 0.006), p.side(a, 0.94, 0.006)], [p.sheet.uv("dark", *q) for q in ((0, 0.8), (0.02, 0.8), (0.02, 0.2), (0, 0.2))])
            if level == 0:
                for s in (-1, 1):
                    flip = np.array((s, 1, 1))
                    for k in (0.79, 0.94):
                        p.bar(p.side(a, k, 0.004) * flip, p.side(b, k, 0.004) * flip, 0.016, "steel")
        if level == 0:
            for s in (-1, 1):
                flip = np.array((s, 1, 1))
                for y in (y0, y1):
                    p.bar(p.side(y, 0.77, 0.004) * flip, p.side(y, 0.96, 0.004) * flip, 0.016, "steel")
                for t in (0.38, 0.62):  # fairlead rollers
                    y = y0 + (y1 - y0) * t
                    p.bar(p.side(y, 0.79, 0.002) * flip, p.side(y, 0.94, 0.002) * flip, 0.020, "steel")


def mast_gear(p, y):
    """Platforms, warning receivers, navigation radars, short yards."""
    slab(p, corners(-0.99, -0.68, 0.33, 0.09, 0), 1.375, 1.390, "deck", "steel")
    for s in (-1, 1):
        for h, x, r in ((1.39, 0.125, 0.030),):
            p.cylinder(s * x, -0.86, h, h + 0.07, r, r * 0.8, 8, "white", 0.1, cap="white")
        p.bar((s * 0.05, -0.79, 1.525), (s * 0.27, -0.76, 1.545), 0.034, "house_plain", 0.026, width_b=0.020, caps=True)  # yard
        p.cylinder(s * 0.255, -0.762, 1.55, 1.62, 0.022, 0.016, 6, "white", 0.1, cap="white")
        p.bar((s * 0.17, -0.774, 1.50), (s * 0.17, -0.774, 1.44), 0.022, "dark", caps=True)
        wire(p, (s * 0.25, -0.762, 1.535), (s * 0.20, -0.70, L2), 0.012, "dark")
        p.box(s * 0.135 - 0.030, -0.865, s * 0.135 + 0.030, -0.775, 1.215, 1.300, "house_plain", "steel")  # jammers
        p.panel([(s * 0.1665, -0.820 + s * v, h) for v, h in ((-0.032, 1.228), (0.032, 1.228), (0.032, 1.288), (-0.032, 1.288))], "radar")
    p.bar((0, -0.622, L2), (0, -0.690, 1.60), 0.050, "mast", 0.014)  # ladder
    p.box(-0.055, -1.08, 0.055, -0.90, 1.255, 1.270, "steel", "deck")  # navigation radars
    p.bar((0, -1.03, 1.265), (0, -1.03, 1.305), 0.030, "dark")
    p.bar((-0.125, -1.022, 1.320), (0.125, -1.038, 1.320), 0.032, "white", 0.034, caps=True)
    p.bar((0, -0.955, 1.388), (0, -0.955, 1.430), 0.026, "dark")
    p.bar((-0.080, -0.945, 1.440), (0.080, -0.965, 1.440), 0.024, "white", 0.026, caps=True)


def light_mount(p, x, y, z, turn):
    """Remotely laid light gun, pointing to local -y."""
    p.at(x, y, z, turn)
    p.cylinder(0, 0, -0.005, 0.050, 0.036, 0.028, 8, "steel", 0.1, cap="steel")
    p.bar((0, 0.050, 0.075), (0, -0.045, 0.080), 0.058, "house_plain", 0.052, width_b=0.042, caps=True)
    p.bar((0, -0.04, 0.080), (0, -0.15, 0.092), 0.017, "dark", caps=True)
    p.box(0.028, -0.020, 0.052, 0.022, 0.060, 0.105, "gun", "dark")
    p.at()


def roof_gear(p, d):
    """Decoy launchers, rafts, crane, aerials, cab and rails."""
    for s in (-1, 1):
        chaff_launcher(p, s * 0.345, -0.525, L1, -s * 75)
        chaff_launcher(p, s * 0.310, 1.02, AFT, -s * 75)
        light_mount(p, s * 0.325, 1.90, AFT, -s * 90)
        raft_drums(p, s * 0.345, 1.24, AFT, s, 2)
        whip(p, s * 0.30, -0.70, L2, 0.52, (s * 0.10, 0.05))
        whip(p, s * 0.36, 2.10, AFT, 0.55, (s * 0.13, 0.05))
        whip(p, s * 0.27, -1.10, L3, 0.36, (s * 0.05, 0.05))
        dome(p, 1, s * 0.245, -1.42, L3 - 0.004, 0.034)  # sights
        p.box(s * 0.13 - 0.035, -1.18, s * 0.13 + 0.035, -1.10, L3 - 0.004, L3 + 0.035, "gun", "steel")
        railing(p, [(s * 0.352, 2.30, AFT), (s * 0.349, 2.50, AFT), (0.0, 2.50, AFT)], 0.068, 0.24, 1)
        p.box(s * 0.16 - 0.045, 1.78, s * 0.16 + 0.045, 1.88, AFT - 0.005, AFT + 0.022, "steel", "house_plain")  # hatch
        p.box(s * 0.30 - 0.05, -0.86, s * 0.30 + 0.05, -0.77, L2 - 0.005, L2 + 0.055, "gun", "steel")
        ventilator(p, s * 0.15, 0.225, L1, 0.06, 0.034)
    _, sides = leaning_house(p, corners(1.54, 1.72, 0.20, 0.035, 0), AFT - 0.005, AFT + 0.115, 0.012)  # hangar ventilation
    for i in (0, 2, 4, 6):
        louvres(p, sides[i], 0, 0.035, 0.075, 0.055, 1)
    raft_drums(p, 0.355, -0.02, L1, 1, 2)
    leaning_house(p, [(0.17, 2.36), (0.33, 2.36), (0.33, 2.49), (0.17, 2.49)], AFT - 0.004, AFT + 0.095, 0.010, "bridge", dense=1.5)  # landing control
    # Boat crane folded along the roof
    x, y, z = -0.345, 0.17, L1
    p.cylinder(x, y, z - 0.005, z + 0.085, 0.036, 0.030, 8, "steel", 0.1, cap="steel")
    p.box(x - 0.036, y - 0.040, x + 0.036, y + 0.046, z + 0.085, z + 0.135, "crane", "crane")
    p.bar((x, y, z + 0.125), (x, y - 0.40, z + 0.150), 0.036, "crane", 0.042, width_b=0.026, caps=True)
    p.bar((x, y - 0.385, z + 0.128), (x, y - 0.13, z + 0.070), 0.024, "crane", caps=True)
    p.bar((x, y - 0.05, z + 0.095), (x, y - 0.20, z + 0.122), 0.018, "steel")


def wall_gear(p, walls):
    """Doors and lockers in the waist and round the hangar door."""
    for wall, x in ((walls[0], 0.22), (walls[1], -0.24), (walls[2], 0.35)):
        door(p, wall, x)
    louvres(p, walls[0], -0.18, 0.17, 0.26, 0.14)
    louvres(p, walls[1], 0.12, 0.19, 0.26, 0.14)
    after = walls[2]
    for x in (-0.29, 0.29):
        plate(p, after, x, 0.012, 0.018, 0.340, "steel", 0.008)
    plate(p, after, 0, 0.345, 0.60, 0.018, "hazard", 0.010)
    plate(p, after, 0, 0.385, 0.34, 0.018, "lamp", 0.010)
    plate(p, after, -0.36, 0.10, 0.045, 0.07, "red", 0.012)


def deck_gear(p, d):
    """Anchor, breakwater, hatches, transom doors, nets and the few rails."""
    def on_deck(y):
        return d + p.rise(y)
    for s in (-1, 1):
        flip = np.array((s, 1, 1))
        a, b = p.side(-3.90, 0.68, 0.010), p.side(-3.90, 0.50, 0.016)  # anchor
        p.bar(a * flip, b * flip, 0.028, "dark", caps=True)
        for w in (-1, 1):
            p.bar(b * flip, p.side(-3.90 + w * 0.062, 0.58, 0.018) * flip, 0.030, "dark", width_b=0.015, caps=True)
        a, b = on_deck(-3.68) - 0.01, on_deck(-3.60) - 0.01  # breakwater
        thin(p, [(0, -3.68, a), (s * 0.235, -3.60, b), (s * 0.235, -3.62, b + 0.055), (0, -3.71, a + 0.060)], "house_plain")
        for x, y, w, l in ((0.075, -3.92, 0.035, 0.05), (0.30, -2.88, 0.045, 0.055), (0.31, -2.20, 0.05, 0.06), (0.10, -2.12, 0.04, 0.05)):  # hatches
            h = on_deck(y)
            p.box(s * x - w, y - l, s * x + w, y + l, h - 0.02, h + 0.020, "steel", "house_plain")
        ventilator(p, s * 0.27, -2.50, on_deck(-2.50), 0.05, 0.032)
        bollards(p, s * 0.345, 4.09, d)
        railing(p, [(s * 0.413, 4.03, DECK - 0.006), (s * 0.411, 4.18, DECK - 0.006), (0, 4.18, DECK - 0.03)], 0.072, 0.21)
        side_nets(p, 2.68, 3.98, s, out=0.034)
        for y in (0.55, 2.10):  # doors for pilots and stores in the hull
            wall = [p.side(v, k) * flip for v, k in ((y - s * 0.2, 0.40), (y + s * 0.2, 0.40), (y + s * 0.2, 0.73), (y - s * 0.2, 0.73))]
            plate(p, wall, 0, 0.012, 0.128, 0.108, "steel", 0.006)
            plate(p, wall, 0, 0.018, 0.114, 0.096, "house_plain", 0.011)
    wall = [(0.34, 4.18, 0.226), (-0.34, 4.18, 0.226), (-0.36, 4.195, 0.373), (0.36, 4.195, 0.373)]
    for x, w in ((0, 0.20), (-0.235, 0.13), (0.235, 0.13)):  # sonar and mooring ports in the transom
        plate(p, wall, x, 0.018, w + 0.024, 0.112, "steel", 0.006)
        plate(p, wall, x, 0.030, w, 0.088, "dark" if x else "composite", 0.012)
    h = p.edge[-1][2] + 0.07
    p.bar((0, -4.30, on_deck(-4.30) - 0.01), (0, -4.34, h + 0.17), 0.018, "steel", width_b=0.012)  # jackstaff
