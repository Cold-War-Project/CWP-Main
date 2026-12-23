"""The model arsenal, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *
from models.destroyer_missile import mirrored_ring
from models.destroyer_modern import boat_recess, cut_wall, landing_pad, leaning_house, on_wall, plate, recess, roller_door, tucked

HALF, DECK, SHEER = 0.81, 0.50, 0.07
# y on the water, half breadth as a share of the full one
RIBS = ((6.70, 0.86), (5.90, 0.91), (4.90, 0.96), (3.60, 1), (2.75, 1), (0.20, 1), (-1.30, 0.985), (-2.60, 0.965), (-3.60, 0.925), (-4.50, 0.825),
        (-5.30, 0.665), (-5.95, 0.465), (-6.45, 0.25), (-6.80, 0.075), (-6.92, 0.016))
LINES = (RIBS, tuple(RIBS[i] for i in range(15) if i not in (1, 6, 13)), tuple(RIBS[i] for i in (0, 2, 5, 7, 9, 11, 12, 14)))
# Rows of plating from the bilge up: height, share of the breadth, how far the stem lies behind its foot
ROWS = ((-0.06, 0.95, 0.04), (0.07, 0.985, 0.0), (0.17, 1, 0.13), (0.475, 0.815, 0.73), (DECK, 0.778, 0.77))
BOATS = (2.75, 3.60)  # plating with the boat door, from y to y
PITCH, LID = (0.112, 0.16), (0.048, 0.071)  # distance of the hatches across and along the ship, half size of a lid
EDGE, HIGH, THICK = 0.080, 0.040, 0.010  # inner edge of the fields, height of their armour, thickness of a lid
# Fields of hatches on each side: first y, columns, rows
FIELDS = ((-4.90, 2, 3), (-4.27, 3, 6)) + tuple((-3.18 + 1.09 * k, 4, 6) for k in range(5))
OPEN = {(1, 1, 1, 4), (-1, 2, 3, 2), (1, 3, 2, 3), (1, 3, 3, 3), (-1, 5, 1, 4), (1, 5, 0, 1), (-1, 6, 2, 1), (-1, 0, 0, 1)}  # side, field, column, row
BASE, TOWER = DECK + 0.36, DECK + 0.86  # roofs


def build(sheet, level):
    """Arsenal ship of 2020 to 2046: sides that lean inwards, a bow that cuts through the waves, a flat deck full of launch cells
    in armoured fields, one faceted house aft and a deck for drones."""
    p = docks.Part(sheet)
    near, mid = level == 0, level < 2
    piercing_hull(p, level)
    for s in (-1, 1):
        if level == 2:
            hatches(p, level, s, 1, FIELDS[1][0], 3, 6)
            hatches(p, level, s, 2, FIELDS[2][0], 4, 33)
        else:
            for k, field in enumerate(FIELDS):
                hatches(p, level, s, k, *field)

    # House, tower, mast
    ring = mirrored_ring((0.20, 2.36), (0.56, 2.68), (0.56, 4.08), (0.46, 4.42))
    _, base = leaning_house(p, ring, DECK - 0.01, BASE, [0.20, 0.17, 0.145, 0.12, 0.04, 0.12, 0.145, 0.17], skip=(4,) if mid else ())
    ring = mirrored_ring((0.13, 2.80), (0.35, 3.06), (0.35, 3.50), (0.20, 3.74))
    _, tower = leaning_house(p, ring, BASE - 0.005, TOWER, [0.20, 0.17, 0.13, 0.14, 0.10, 0.14, 0.13, 0.17])
    ring = mirrored_ring((0.05, 3.09), (0.155, 3.23), (0.155, 3.39), (0.05, 3.53))
    top, mast = leaning_house(p, ring, TOWER - 0.005, 1.70, [0.10, 0.08, 0.065, 0.06, 0.05, 0.06, 0.065, 0.08], "composite" if mid else "house_plain", dense=2.5)
    y = (top[0][1] + top[3][1]) / 2
    p.cylinder(0, y + 0.02, 1.695, 1.745, 0.050, 0.030, (8, 6, 4)[level], "white", 0.2, cap="white")
    p.bar((0, y + 0.02, 1.74), (0, y + 0.02, 1.905), 0.024 if mid else 0.05, "steel", width_b=0.014)
    aerials(p, level, base, tower, mast)
    if mid:
        door = (-0.31, 0.31, 0.012, 0.290)
        cut_wall(p, base[4], [door])
        recess(p, base[4], door, 0.55, back="house" if near else "dark")
        roller_door(p, level, base[4], door, 0.30, 9)
        landing_pad(p, level, 4.60, 6.44, 0.530, 0.480, DECK, 5.52, 0.32)
        drone(p, level, 0, 5.50, DECK + 0.006, 8)
        beam_weapon(p, level, 0, 2.69, BASE, 0)
        for s in (-1, 1):
            wedge_gun(p, level, s * 0.27, 4.16, BASE, 180 - s * 35)
        breakwater(p, level)
    else:
        p.flat(-0.50, 4.60, 0.50, 6.44, DECK + 0.010, "nonskid")
    exhaust(p, level, 3.80, 4.04, 0.17, BASE)
    if level == 1:
        for i, s in ((2, 1), (6, -1)):
            for x in (-0.30, 0.12):
                flush(p, base[i], [(s * x - 0.16, 0.17), (s * x + 0.16, 0.17), (s * x + 0.13, 0.30), (s * x - 0.13, 0.30)], "grille", 0, 1, 0.008)
        for x in (-0.13, 0.13):
            for y in (3.13, 3.52):
                dome(p, 1, x, y, TOWER - 0.005, 0.040)
    if near:
        house_gear(p, base, tower)
        side_gear(p)
        deck_gear(p)
        drone(p, 1, 0.02, 4.30, DECK + 0.005, 0, 0.8)
    x = EDGE + 2.5 * PITCH[0]
    return p, {"missile_fore": (x, -2.78 - 0.026, DECK + 0.05), "missile_mid": (-x, -0.60 - 0.026, DECK + 0.05), "missile_aft": (x, 1.42 - 0.026, DECK + 0.05)}


# Hull

def lift(y):
    return SHEER * max(0, (-3.3 - y) / 2.85) ** 1.5


def spot(y, share, row):
    """Point of the port side on a rib (y on the water, share of the breadth), on a row of the plating."""
    z, wide, back = row
    s = (RIBS[0][0] - y) / (RIBS[0][0] - RIBS[-1][0])
    v = y + back * max(0, 2 * s - 1) ** 1.5 - 0.04 * max(0, 1 - s / 0.05) * max(z, 0) / DECK
    return np.array((HALF * share * wide, v, z + lift(v) * max(z - 0.17, 0) / 0.33))


def piercing_hull(p, level):
    """Hull that is broadest just above the water and leans in from there; the stem runs aft as it rises. Sets p.rise, p.edge
    (edge of the flat deck, port side) and p.side(y, share of the leaning side, out)."""
    uv = p.sheet.uv
    ribs = [[spot(y, w, row) for row in ROWS] for y, w in LINES[level]]
    for rib in ribs:
        rib.insert(0, rib[0] * (0, 1, 0) + (0, 0, -0.06 - 0.30 * rib[0][0]))
    marks = [1, 0.5, 1, 0.80, 0.02, 0.0]

    def skin(quad, i, ends):
        name = "boot" if i < 2 else "side_plain" if i < 4 else "steel"
        t = [marks[k] if i != 1 or k == 1 else 0 for k in ends]
        p.face(quad, [uv(name, -q[1] * 0.1226 - q[0] * 0.1226 * (abs(quad[0][1] - quad[1][1]) < 1e-6), v if i < 4 else 0.2 + 0.6 * (k == 5)) for q, v, k in zip(quad, t, ends)])
    flip = np.array((-1, 1, 1))
    for a, b in zip(ribs, ribs[1:]):  # b lies nearer the bow
        for i in range(5):
            crisp = np.array((4e-5, 0, 0)) * (i in (3, 4))  # keeps chine and deck edge sharp
            quad = [b[i] + crisp, a[i] + crisp, a[i + 1], b[i + 1]]
            if i == 3 and level < 2 and abs(a[3][1] - BOATS[1]) < 0.01:
                boat_door(p, level, quad, uv)
                continue
            skin(quad, i, (i, i, i + 1, i + 1))
            skin([quad[j] * flip for j in (1, 0, 3, 2)], i, (i, i, i + 1, i + 1))
        q = [b[5] * flip, b[5], a[5], a[5] * flip]
        p.face(q, [uv("deck", v[1] * 0.056, 0.5 + v[0] / 1.30) for v in q])
    for rib, way in ((ribs[0], 1), (ribs[-1], -1)):
        for i in range(1, 5):
            quad = [rib[i], rib[i] * flip, rib[i + 1] * flip, rib[i + 1]]
            skin(quad if way > 0 else [quad[j] for j in (1, 0, 3, 2)], i, (i, i, i + 1, i + 1))
    p.edge = [tuple(rib[5]) for rib in ribs]
    p.rise = lift
    fine = [[spot(y, w, ROWS[k]) for y, w in RIBS] for k in (2, 3)]

    def side(y, share, out=0.0):
        low, high = ([float(np.interp(-y, [-q[1] for q in row], [q[i] for q in row])) for i in (0, 2)] for row in fine)
        return np.array((low[0] + (high[0] - low[0]) * share + out, y, low[1] + (high[1] - low[1]) * share))
    p.side = side


def boat_door(p, level, quad, uv):
    """Both plates with the boat bay behind a roller door, port one nearly shut."""
    for s in (1, -1):
        wall = quad if s > 0 else [q * (-1, 1, 1) for q in (quad[i] for i in (1, 0, 3, 2))]
        at, half, tall = on_wall(wall), (BOATS[1] - BOATS[0]) / 2, math.dist(quad[1], quad[2])
        a, b, c, e = hole = (-0.30, 0.30, 0.060, 0.265)
        for x0, x1, z0, z1 in ((-half, a, 0, tall), (b, half, 0, tall), (a, b, 0, c), (a, b, e, tall)):
            ring = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
            p.face([at(*q) for q in ring], [uv("side_plain", -((BOATS[0] + BOATS[1]) / 2 + s * x) * 0.1226, 0.80 - 0.78 * z / tall) for x, z in ring])
        boat_recess(p, level, wall, hole, 0.20, 0.62 if s > 0 else 0.24)
        if level == 0:
            for z in (c - 0.012, e):
                plate(p, wall, 0, z, b - a + 0.024, 0.012, "steel", 0.006)
            for x in (a - 0.006, b + 0.006):
                plate(p, wall, x, c, 0.012, e - c, "steel", 0.006)


# Missile deck

def hatches(p, level, s, field, y0, cols, rows):
    """Armoured field on the side s with rows x cols hatches, some of them open. Tells the export where the hatches lie."""
    y1, wide = y0 + rows * PITCH[1], cols * PITCH[0]
    x0, x1 = sorted((s * EDGE, s * (EDGE + wide)))

    def top(y, up=0.0):
        return DECK + lift(y0) + (lift(y1) - lift(y0)) * (y - y0) / (y1 - y0) + HIGH + up
    p.plates = getattr(p, "plates", []) + [(x0, y0, x1, y1, top(y0, THICK))]
    out = 0.034 if level < 2 else 0.02
    foot = [(x0 - out * (s < 0 or 0.5), y0 - out), (x1 + out * (s > 0 or 0.5), y0 - out), (x1 + out * (s > 0 or 0.5), y1 + out), (x0 - out * (s < 0 or 0.5), y1 + out)]
    head = [(x0 - 0.008, y0 - 0.008), (x1 + 0.008, y0 - 0.008), (x1 + 0.008, y1 + 0.008), (x0 - 0.008, y1 + 0.008)]
    loft(p, [(*q, top(q[1]) - HIGH - 0.01) for q in foot], [(*q, top(q[1])) for q in head], "house_plain", (0.6, 0.4))
    p.panel([(*head[i], top(head[i][1])) for i in (1, 2, 3, 0)], "dark")
    uv = p.sheet.uv
    if level:
        for i, j in ((i, j) for u, v, i, j in OPEN if (u, v, level) == (s, field, 1)):  # raised lids
            x, y = s * (EDGE + (i + 0.5) * PITCH[0]), y0 + (j + 0.5) * PITCH[1]
            p.box(x - 0.040, y - 0.055, x + 0.040, y + 0.055, top(y), top(y, 0.030), "yellow", "dark")
            p.bar((x - s * 0.044, y, top(y)), (x - s * 0.062, y, top(y, 0.112)), 0.142, "house_plain", 0.024, caps=True)
        lanes = [2] * (cols // 2) + [1] * (cols % 2)
        x = x0
        for k in lanes:
            a, b, n, t = x + 0.004, x + k * PITCH[0] - 0.004, min(rows, 32) / 32, k / 2
            p.face([(b, y0, top(y0, 0.010)), (b, y1, top(y1, 0.010)), (a, y1, top(y1, 0.010)), (a, y0, top(y0, 0.010))], [uv("cells", *q) for q in ((0, t), (n, t), (n, 0), (0, 0))])
            x += k * PITCH[0]
        return
    for j in range(rows):
        for i in range(cols):
            x, y = s * (EDGE + (i + 0.5) * PITCH[0]), y0 + (j + 0.5) * PITCH[1]
            if (s, field, i, j) in OPEN:
                open_hatch(p, x, y, top(y))
                continue
            low = [(x + u * LID[0], y + v * LID[1]) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            high = [(x + u * (LID[0] - 0.006), y + v * (LID[1] - 0.006)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            loft(p, [(*q, top(q[1])) for q in low], [(*q, top(q[1], THICK)) for q in high], "gun", (0.7, 0.5))
            k, row = (i * 7 + j * 5 + field * 11 + s * 3) % 32, 40 * ((i + j) % 2)
            p.face([(*high[n], top(high[n][1], THICK)) for n in (1, 2, 3, 0)],
                   [uv("cells", (k * 64 + u) / 2048, (row + v) / 80) for u, v in ((6, 36), (56, 36), (56, 5), (6, 5))])
            if (i + j) % 2:  # lifting eye
                a, h = x + s * 0.030, top(y, THICK) - 0.001
                thin(p, [(a, y - 0.014, h), (a, y + 0.014, h), (a, y + 0.010, h + 0.016), (a, y - 0.010, h + 0.016)], "steel")


def open_hatch(p, x, y, z):
    """Cell with its lid raised towards the middle of the ship and the nose of a missile in it."""
    s = 1 if x > 0 else -1
    ring = [(x + u * LID[0], y + v * LID[1]) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    inner = tucked(ring, 0.010)
    h = z + 0.020
    loft(p, [(*q, z) for q in ring], [(*q, h) for q in ring], "steel")
    loft(p, [(*q, h) for q in ring], [(*q, h) for q in inner], "yellow")
    loft(p, [(*q, h) for q in inner], [(*q, z + 0.004) for q in inner], "dark")
    p.flat(*inner[0], *inner[2], z + 0.004, "dark")
    hoops = [[(x + r * math.cos(math.pi * k / 3), y + r * math.sin(math.pi * k / 3), z + v) for k in range(6)] for r, v in ((0.030, 0.004), (0.030, 0.022), (0.018, 0.042))]
    loft(p, hoops[0], hoops[1], "steel")
    loft(p, hoops[1], hoops[2], "white")
    for a, b in zip(hoops[2], hoops[2][1:] + hoops[2][:1]):
        p.face([a, b, (x, y, z + 0.052)], [p.sheet.uv("white", 0.01 * k, 0.4) for k in range(3)])
    hinge = x - s * (LID[0] - 0.004)
    p.bar((hinge, y, z + 0.016), (hinge - s * 0.020, y, z + 0.112), 2 * LID[1], "house_plain", 0.012, caps=True)
    p.bar((x, y + LID[1] - 0.006, h), (hinge - s * 0.004, y + LID[1] - 0.006, z + 0.080), 0.012, "steel")


def breakwater(p, level):
    """Low armoured wedge that turns the sea away from the hatches."""
    h = [DECK + lift(y) for y in (-5.32, -5.12)]
    for s in (1, -1):
        a, b, c = (0, -5.36, h[0] - 0.01), (s * 0.245, -5.09, h[1] - 0.01), (s * 0.245, -5.02, h[1] - 0.01)
        ridge = (0, -5.27, h[0] + 0.085), (s * 0.235, -5.03, h[1] + 0.055)
        p.panel([a, b, ridge[1], ridge[0]] if s > 0 else [b, a, ridge[0], ridge[1]], "house_plain")
        back = [c, (0, -5.24, h[0] - 0.01), ridge[0], ridge[1]]
        p.panel(back if s > 0 else [back[i] for i in (1, 0, 3, 2)], "steel")
        end = [b, c, ridge[1]]
        p.face(end if s > 0 else end[::-1], [p.sheet.uv("steel", 0.01 * k, 0.5) for k in range(3)])


# House

def flush(p, wall, shape, strip, k=0, level=0, out=0.004):
    """Panel let into a wall, shape as points (x, z) from the middle of the wall's foot; a dark seam runs round it.
    The strip array shows a face of small aerial elements."""
    at, uv = on_wall(wall), p.sheet.uv
    xs, zs = [q[0] for q in shape], [q[1] for q in shape]
    if level == 0:
        p.face([at(*q, out) for q in grow(shape, 0.010)], [uv("dark", q[0] * 0.05, 0.5) for q in shape])
    for_array = [uv("array", 1 / 16 + k / 8 + ((x - min(xs)) / (max(xs) - min(xs)) - 0.5) * 76 / 2048, 0.18 + 0.62 * (max(zs) - z) / (max(zs) - min(zs))) for x, z in shape]
    p.face([at(*q, out + 0.005) for q in shape], for_array if strip == "array" else [uv(strip, x * 0.12 + 0.07 * k, 0.05 + 0.9 * (max(zs) - z) / (max(zs) - min(zs))) for x, z in shape])


def across(wall, z0, z1, gap):
    """Four corners of a band on a wall between two heights, gap away from its edges."""
    at = on_wall(wall)
    foot, along = at(0, 0), at(1, 0) - at(0, 0)
    tall = float((np.array(wall[3]) - wall[0]) @ (at(0, 1) - at(0, 0)))
    ends = [[float((np.array(wall[i]) - foot) @ along) for i in pair] for pair in ((0, 3), (1, 2))]

    def x(i, z):
        return ends[i][0] + (ends[i][1] - ends[i][0]) * z / tall
    return [(x(0, z0) + gap, z0), (x(1, z0) - gap, z0), (x(1, z1) - gap, z1), (x(0, z1) + gap, z1)]


def aerials(p, level, base, tower, mast):
    """Radar faces and the slit of windows, flush with the walls."""
    if level == 2:
        for i in (7, 0, 1):
            flush(p, tower[i], across(tower[i], 0.33, 0.41, 0.0), "dark", 0, level)
        return
    for i, k in ((1, 0), (7, 1), (3, 2), (5, 3)):
        flush(p, tower[i], across(tower[i], 0.055, 0.29, 0.035), "array", k, level)
    for i in (7, 0, 1, 2, 6):
        band = across(tower[i], 0.375, 0.420, 0.012)
        if i in (2, 6):
            band = [(x * 0.62 + (0.05 if i == 6 else -0.05), z) for x, z in band]
        flush(p, tower[i], band, "canopy", i, level)
    for i, k in ((1, 4), (7, 5), (3, 6), (5, 7)):
        flush(p, mast[i], across(mast[i], 0.045, 0.19, 0.022), "array", k, level)


def exhaust(p, level, y0, y1, half, z):
    """Cooled outlet hidden in the roof: a low faceted rim round a dark slot with baffles."""
    ring = [(-half, y0), (half, y0), (half, y1), (-half, y1)]
    top, _ = leaning_house(p, ring, z - 0.005, z + 0.055, 0.030, top="dark" if level else None)
    if level:
        return
    inner = tucked(top, 0.014)
    loft(p, [(*q, z + 0.055) for q in top], [(*q, z + 0.055) for q in inner], "steel")
    loft(p, [(*q, z + 0.055) for q in inner], [(*q, z + 0.008) for q in inner], "dark")
    p.flat(*inner[0], *inner[2], z + 0.008, "dark")
    for x in (-0.075, -0.025, 0.025, 0.075):
        p.panel([(x - 0.012, inner[0][1], z + 0.028), (x + 0.012, inner[0][1], z + 0.048), (x + 0.012, inner[2][1], z + 0.048), (x - 0.012, inner[2][1], z + 0.028)], "steel")


def beam_weapon(p, level, x, y, z, turn):
    """Laser: faceted drum with a big lens between two cheeks, pointing to local -y."""
    p.at(x, y, z, turn)
    if level:
        block(p, -0.05, 0.06, 0.15, -0.005, 0.145, 0.10, 0.01, 0.03, "house_plain", "steel")
        return p.at()
    p.cylinder(0, 0, -0.005, 0.028, 0.090, 0.075, 10, "steel", 0.3, cap="house_plain")
    for s in (-1, 1):
        extrude(p, [(-0.045, 0.027), (0.055, 0.027), (0.040, 0.125), (-0.025, 0.125)], 0.010, "gun", s * 0.062)
    drum(p, (0, 0.055, 0.098), (0, -0.052, 0.108), 0.048, "house_plain", "steel", 10)
    drum(p, (0, -0.050, 0.1078), (0, -0.066, 0.1093), 0.040, "dark", "glass", 10)
    p.bar((0, 0.040, 0.155), (0, -0.040, 0.163), 0.032, "gun", 0.026, caps=True)  # finder
    p.at()


def wedge_gun(p, level, x, y, z, turn):
    """Light gun in a faceted cover, pointing to local -y."""
    p.at(x, y, z, turn)
    ring = [(-0.030, -0.085), (0.030, -0.085), (0.062, -0.010), (0.050, 0.070), (-0.050, 0.070), (-0.062, -0.010)]
    if level:
        block(p, -0.085, 0.07, 0.11, -0.005, 0.105, 0.075, 0.055, 0.016, "house_plain", "steel")
        p.bar((0, -0.05, 0.068), (0, -0.185, 0.080), 0.030, "dark", caps=True)
        return p.at()
    p.cylinder(0, 0, -0.005, 0.022, 0.062, 0.058, 8, "steel", 0.3)
    leaning_house(p, ring, 0.020, 0.105, [0.055, 0.022, 0.016, 0.016, 0.016, 0.022], "gun", "house_plain")
    p.bar((0, -0.050, 0.068), (0, -0.185, 0.080), 0.020, "dark", width_b=0.015, caps=True)
    p.at()


def drone(p, level, x, y, z, turn, size=1.0):
    """Flying wing with a lift fan in its body, nose to local -y, wheels on z; 0.56 broad."""
    p.at(x, y, z, turn)
    half = ((0.0, -0.22), (0.085, -0.115), (0.28, 0.085), (0.28, 0.130), (0.105, 0.090), (0.0, 0.165))
    ring = [(u * size, v * size) for u, v in half] + [(-u * size, v * size) for u, v in half[4:0:-1]]
    h, top = 0.048 * size, [(u * 0.36, v * 0.55 - 0.012 * size) for u, v in ring]
    loft(p, [(*q, h) for q in ring], [(*q, h + 0.012 * size) for q in ring], "jet", (0.75, 0.7))
    loft(p, [(*q, h + 0.012 * size) for q in ring], [(*q, h + 0.050 * size) for q in top], "jet", (0.7, 0.1))
    p.face([(*q, h + 0.050 * size) for q in top], [p.sheet.uv("jet", q[1] * 0.12, 0.4 + q[0]) for q in top])
    p.face([(*q, h) for q in ring[::-1]], [p.sheet.uv("dark", q[1] * 0.02, 0.5 + q[0]) for q in ring[::-1]])
    for u, v in ((0, -0.13), (-0.075, 0.05), (0.075, 0.05)):
        p.box((u - 0.010) * size, (v - 0.018) * size, (u + 0.010) * size, (v + 0.018) * size, 0, h, "dark")
    if level == 0:
        turns = [2 * math.pi * k / 10 for k in range(10)]
        for r, w, strip in ((0.036, 0.004, "steel"), (0.030, 0.008, "dark")):
            p.face([(r * math.cos(a), r * math.sin(a) - 0.005, h + 0.050 + w) for a in turns], [p.sheet.uv(strip, 0.01 * math.cos(a), 0.5 + 0.4 * math.sin(a)) for a in turns])
        p.bar((-0.030, -0.005, h + 0.060), (0.030, -0.005, h + 0.060), 0.012, "steel", 0.004)
        for s in (-1, 1):  # panels of the control surfaces
            line(p, (s * 0.135, 0.078), (s * 0.255, 0.108), h + 0.026, 0.012, "dark")
    p.at()


# Gear

def slab_hatch(p, x, y, z, w, l, strip="house_plain"):
    """Access hatch nearly level with the deck, half size w x l, in a dark seam."""
    p.flat(x - w - 0.010, y - l - 0.010, x + w + 0.010, y + l + 0.010, z + 0.005, "dark")
    p.box(x - w, y - l, x + w, y + l, z, z + 0.012, "steel", strip)


def house_gear(p, base, tower):
    """Doors, air intakes and seams level with the walls, sensors on the roofs."""
    for i, s in ((2, 1), (6, -1)):
        wall = base[i]
        for x, w in ((-0.30, 0.34), (0.12, 0.34)):  # air intakes
            flush(p, wall, [(s * x - w / 2, 0.17), (s * x + w / 2, 0.17), (s * x + w / 2 - 0.03, 0.30), (s * x - w / 2 + 0.03, 0.30)], "grille")
        for x in (-0.58, 0.48):
            flush(p, wall, [(s * x - 0.038, 0.030), (s * x + 0.038, 0.030), (s * x + 0.038, 0.180), (s * x - 0.038, 0.180)], "gun")
            plate(p, wall, s * x, 0.205, 0.030, 0.014, "lamp", 0.010)
    for i in (1, 7):
        flush(p, base[i], across(base[i], 0.10, 0.31, 0.06), "composite", i)
    flush(p, base[0], across(base[0], 0.06, 0.21, 0.08), "composite", 3)
    for i in (3, 5):
        flush(p, base[i], across(base[i], 0.20, 0.31, 0.05), "radar", i)
    plate(p, base[4], 0, 0.292, 0.66, 0.016, "hazard", 0.010)
    plate(p, base[4], 0, 0.322, 0.34, 0.016, "lamp", 0.010)
    flush(p, tower[4], [(-0.038, 0.012), (0.038, 0.012), (0.038, 0.160), (-0.038, 0.160)], "gun")
    flush(p, tower[4], across(tower[4], 0.24, 0.42, 0.05), "grille")
    for s in (-1, 1):
        dome(p, 1, s * 0.145, 3.13, TOWER - 0.005, 0.036)  # sights and satellite aerials
        dome(p, 1, s * 0.120, 3.52, TOWER - 0.005, 0.042)
        slab_hatch(p, s * 0.32, 3.88, BASE, 0.040, 0.055)
        slab_hatch(p, s * 0.22, 2.80, BASE, 0.034, 0.045)
        p.bar((s * 0.382, 3.02, BASE + 0.012), (s * 0.382, 3.60, BASE + 0.012), 0.022, "steel", 0.030)  # aerial lying flat
        p.box(s * 0.10 - 0.030, 4.22, s * 0.10 + 0.030, 4.30, BASE - 0.005, BASE + 0.030, "gun", "steel")


def side_wall(p, y0, y1, s):
    """The leaning side of the hull between two y as a wall for plate() and flush()."""
    flip = np.array((s, 1, 1))
    y0, y1 = (y0, y1) if s > 0 else (y1, y0)
    return [p.side(y0, 0) * flip, p.side(y1, 0) * flip, p.side(y1, 1) * flip, p.side(y0, 1) * flip]


def side_gear(p):
    """Doors in the plating: moorings, pilots, stores, torpedoes; anchor pocket; marks at stem and stern."""
    for s in (-1, 1):
        for y, w, z0, z1, strip in ((5.95, 0.26, 0.13, 0.25, "composite"), (4.62, 0.11, 0.08, 0.24, "gun"), (2.30, 0.46, 0.14, 0.24, "composite"), (1.10, 0.11, 0.08, 0.24, "gun"),
                                    (-0.40, 0.30, 0.10, 0.24, "composite"), (-2.10, 0.11, 0.08, 0.24, "gun"), (-3.60, 0.22, 0.14, 0.26, "composite"), (-4.45, 0.24, 0.14, 0.26, "composite")):
            wall = side_wall(p, y - w * 0.7, y + w * 0.7, s)
            flush(p, wall, [(-w / 2, z0), (w / 2, z0), (w / 2, z1), (-w / 2, z1)], strip, 1, 0, 0.005)
        for y in (5.3, 3.9, 1.75, 0.35, -1.25, -2.85):  # overflow slots with their stain
            wall = side_wall(p, y - 0.1, y + 0.1, s)
            plate(p, wall, 0, 0.055, 0.075, 0.020, "dark", 0.006)
        for y in (6.45, -5.75):
            wall = side_wall(p, y - 0.05, y + 0.05, s)
            for z in (0.03, 0.08, 0.13, 0.18):
                plate(p, wall, 0, z, 0.035, 0.013, "white", 0.007)
        wall = side_wall(p, -5.28, -5.02, s)  # anchor, let into the side
        flush(p, wall, [(-0.075, 0.09), (0.075, 0.09), (0.055, 0.23), (-0.055, 0.23)], "dark", 0, 0, 0.012)
        at = on_wall(wall)
        p.bar(at(0, 0.22, 0.020), at(0, 0.105, 0.020), 0.022, "steel")
        p.bar(at(-0.055, 0.13, 0.022), at(0, 0.10, 0.022), 0.024, "steel")
        p.bar(at(0, 0.10, 0.022), at(0.055, 0.13, 0.022), 0.024, "steel")
    low, high = (spot(*RIBS[0], row) for row in ROWS[2:4])
    wall = [low, low * (-1, 1, 1), high * (-1, 1, 1), high]
    for x, w, z1 in ((0, 0.44, 0.24), (-0.42, 0.16, 0.18), (0.42, 0.16, 0.18)):  # transom: stern gate and moorings
        flush(p, wall, [(x - w / 2, 0.05), (x + w / 2, 0.05), (x + w / 2, z1), (x - w / 2, z1)], "composite", 2, 0, 0.004)


def rim(p, y):
    return float(np.interp(-y, [-q[1] for q in p.edge], [q[0] for q in p.edge]))


def deck_gear(p):
    """Walkways, rails lying flat, sunk bollards, hatches, capstans under covers."""
    def on(y):
        return DECK + lift(y)
    p.flat(-0.030, -4.27, 0.030, 2.14, DECK + 0.008, "nonskid")  # walkway down the middle
    for y0, _, rows in FIELDS[1:]:  # cross walks behind the fields
        y = y0 + rows * PITCH[1] + 0.065
        for s in (-1, 1):
            line(p, (s * 0.10, y), (s * (rim(p, y) - 0.03), y), on(y) + 0.008, 0.022, "yellow", 0.05)
    for s in (-1, 1):
        ys = [2.22 - 0.62 * k for k in range(9)]
        for a, b in zip(ys, ys[1:]):  # folded rails: two wires and their stanchions
            a, b = a - 0.03, b + 0.03
            xa, xb = rim(p, a) - 0.012, rim(p, b) - 0.012
            for w in (0, 0.046):
                line(p, (s * (xa - w), a), (s * (xb - w), b), max(on(a), on(b)) + 0.012, 0.013, "steel")
            for t in (0.0, 0.5, 1.0):
                y, x = a + (b - a) * t, xa + (xb - xa) * t
                line(p, (s * (x + 0.004), y), (s * (x - 0.056), y), max(on(a), on(b)) + 0.016, 0.015, "steel")
        for x, y in ((0.10, -5.62), (0.565, 2.30), (0.50, 6.52), (0.565, 4.50)):  # bollards in their pits
            x, z = min(x, rim(p, y) - 0.05), on(y)
            p.box(x * s - 0.040, y - 0.080, x * s + 0.040, y + 0.080, z - 0.01, z + 0.007, "steel")
            p.flat(x * s - 0.030, y - 0.070, x * s + 0.030, y + 0.070, z + 0.012, "dark")
            for v in (-0.036, 0.036):
                p.cylinder(x * s, y + v, z + 0.010, z + 0.026, 0.017, 0.021, 6, "steel", 0.1, cap="steel")
        for x, y, w, l in ((0.40, 2.33, 0.055, 0.070), (0.09, -5.84, 0.030, 0.050), (0.39, -4.60, 0.040, 0.055)):
            slab_hatch(p, s * min(x, rim(p, y) - w - 0.03), y, on(y), w, l)
        for k in range(4):  # lights along the deck of the drones
            y = 4.75 + 0.50 * k
            p.box(s * (rim(p, y) - 0.022) - 0.010, y - 0.016, s * (rim(p, y) - 0.022) + 0.010, y + 0.016, DECK - 0.005, DECK + 0.014, "lamp")
    p.box(0.375, 4.70, 0.465, 4.86, DECK + 0.024, DECK + 0.060, "crane", "steel")  # tug
    p.box(0.385, 4.78, 0.455, 4.85, DECK + 0.059, DECK + 0.085, "crane", "dark")
    p.box(0.383, 4.715, 0.457, 4.845, DECK, DECK + 0.025, "dark")
    p.bar((0.42, 4.86, DECK + 0.030), (0.42, 4.95, DECK + 0.022), 0.014, "steel")
    slab_hatch(p, 0, -5.56, on(-5.56), 0.045, 0.075, "composite")
    slab_hatch(p, 0, 2.27, DECK, 0.060, 0.045)
    p.bar((0, -5.98, on(-5.98) + 0.012), (0, -5.70, on(-5.70) + 0.014), 0.018, "steel")  # jackstaff laid down
