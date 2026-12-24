"""The model airliner_jet, built by tools/3d/airliner_jet.py, which also paints its texture."""
from airliner_jet import *

START = -LENGTH / 2
# Wing: distance out, leading edge y, height, chord, thickness. The first station lies inside the hull.
WING = [(0.02, -0.39, -0.078, 0.68, 0.085), (0.24, -0.234, -0.058, 0.544, 0.066), (0.50, -0.05, -0.035, 0.40, 0.050),
        (0.95, 0.27, 0.010, 0.27, 0.032), (1.39, 0.579, 0.057, 0.158, 0.018), (1.42, 0.612, 0.061, 0.118, 0.007)]
FIN = [(0.08, 0.90, 0, 0.50, 0.050), (0.32, 1.095, 0, 0.355, 0.036), (0.545, 1.278, 0, 0.219, 0.023), (0.56, 1.305, 0, 0.180, 0.010)]
TAIL = [(0.02, 1.10, 0.055, 0.30, 0.030), (0.505, 1.41, 0.094, 0.135, 0.015), (0.52, 1.428, 0.095, 0.105, 0.007)]
ENGINES = ((0.46, -0.28, -0.140), (0.90, 0.035, -0.100))  # out, lip of the inlet, height
# Engine outline: distance from the lip, radius, texture s
COWL = [(0.0, 0.0465, 0.0), (0.010, 0.0535, 0.05), (0.060, 0.0570, 0.20), (0.150, 0.0555, 0.50), (0.192, 0.0500, 0.66),
        (0.194, 0.0400, 0.70), (0.270, 0.0340, 0.86), (0.330, 0.0255, 1.0)]


def wing_at(out, share, thick=0.0):
    """Height and y of the wing at a share of its chord; thick as in the aerofoil tables."""
    lead, height, chord, depth = (float(np.interp(out, [w[0] for w in WING], column)) for column in list(zip(*WING))[1:])
    return lead + share * chord, height + thick * depth


def ellipse(section, turn):
    """Point on a hull section; turn runs from -90 degrees (belly) to 90 (spine) and on."""
    share, wide, middle, above, below = section
    rise = math.sin(turn)
    return wide * math.cos(turn), START + share * LENGTH, middle + rise * (above if rise > 0 else below)


def hull_top(y):
    share = (y - START) / LENGTH
    return float(np.interp(share, [h[0] for h in HULL], [h[2] + h[3] for h in HULL]))


def fuselage(level):
    sides = (24, 18, 10)[level]
    sections = [HULL[i] for i in (range(17), (0, 1, 2, 3, 4, 5, 6, 8, 9, 11, 13, 15, 16), (0, 2, 4, 6, 8, 9, 12, 16))[level]]
    b = Builder()
    turns = [2 * math.pi * k / sides - math.pi / 2 for k in range(sides + 1)]
    for fore, aft in zip(sections, sections[1:]):
        for k in range(sides):
            ends = ((fore, k), (fore, k + 1), (aft, k + 1), (aft, k))
            b.face([ellipse(h, turns[i]) for h, i in ends],
                   [hull_place(h[0], 1 - abs(2 * i / sides - 1), fore[0] >= 0.5) for h, i in ends])
    for end in (sections[0], sections[-1]):
        b.face([ellipse(end, turn) for turn in turns[:-1]], [hull_place(end[0], 1 - abs(2 * k / sides - 1), end[0] > 0.5) for k in range(sides)])
    return b.finish("hull%d" % level)


def fairing(level):
    """Swelling under the wing roots; it wears the belly's texture."""
    ring = [(0.92, 0.045), (1.0, 0.0), (0.88, -0.50), (0.50, -0.90), (0, -1.0)] if level == 0 else [(0.92, 0.045), (1.0, -0.1), (0.62, -0.88)]
    ring += [(-x, z) for x, z in ring[::-1] if x]
    stations = [(-0.56, 0.100, 0.080), (-0.42, 0.136, 0.104), (-0.28, 0.147, 0.110), (0, 0.147, 0.110), (0.26, 0.147, 0.110), (0.40, 0.134, 0.103), (0.54, 0.100, 0.080)]
    stations = stations if level == 0 else [stations[i] for i in (0, 2, 3, 4, 6)]  # one at y = 0, where the hull's texture changes rows
    b = Builder()

    def spot(st, p):
        y, wide, deep = st
        return (p[0] * wide, y, -0.042 + (p[1] if p[1] > 0 else p[1] * deep))
    for fore, aft in zip(stations, stations[1:]):
        for p, q in zip(ring, ring[1:]):
            points = [spot(fore, q), spot(fore, p), spot(aft, p), spot(aft, q)]
            rear = (fore[0] + aft[0]) / 2 > 0
            uv = [hull_place((y - START) / LENGTH, 0.02 + 0.44 * (z + 0.152) / 0.155, rear) for _, y, z in points]
            b.face(points[::-1], uv[::-1])
    return b.finish("fairing%d" % level, closed=False)


def pod(parts, level, x, y, z):
    sides = (14, 10, 7)[level]
    b = Builder()
    outline = [COWL[i] for i in (range(8), (0, 2, 4, 5, 7), (0, 2, 7))[level]]
    ring = lambda out, radius: [(x + radius * math.cos(2 * math.pi * k / sides - math.pi / 2), y + out,
                                 z + radius * math.sin(2 * math.pi * k / sides - math.pi / 2)) for k in range(sides + 1)]

    def loft(fore, aft, uv):
        for k in range(sides):
            b.face([fore[k], fore[k + 1], aft[k + 1], aft[k]], uv(k / sides, (k + 1) / sides))
    for (o0, r0, s0), (o1, r1, s1) in zip(outline, outline[1:]):
        loft(ring(o0, r0), ring(o1, r1), lambda t0, t1: [place(R_POD, s, t) for s, t in ((s0, t0), (s0, t1), (s1, t1), (s1, t0))])
    deep, narrow = (0.030, 0.041) if level == 0 else (0, 0.0465)
    if level == 0:  # inner lip, duct, and the hollow jet pipe
        loft(ring(0.008, 0.0415), ring(0, 0.0465), lambda t0, t1: [swatch("metal")] * 4)
        loft(ring(deep, narrow), ring(0.008, 0.0415), lambda t0, t1: [swatch("black")] * 4)
        loft(ring(0.330, 0.0255), ring(0.312, 0.0215), lambda t0, t1: [swatch("black")] * 4)
    disc(b, x, y + deep, z, narrow, sides, R_FAN)
    disc(b, x, y + (0.312 if level == 0 else 0.330), z, 0.0215 if level == 0 else 0.0255, sides, R_EXHAUST)
    parts.append(b.finish("pod%d" % level))
    if level == 0:  # hub of the fan and cone in the jet pipe
        b = Builder()
        for base, tip, radius, name in ((deep + 0.002, 0.012, 0.012, "metal"), (0.310, 0.343, 0.011, "hot")):
            for k in range(6):
                p, q = ((x + radius * math.cos(math.pi * i / 3), y + base, z + radius * math.sin(math.pi * i / 3)) for i in (k, k + 1))
                b.face([p, q, (x, y + tip, z)] if tip < base else [q, p, (x, y + tip, z)], [place(R_POD, 0.8, 0.5) if name == "hot" else swatch(name)] * 3)
        parts.append(b.finish("hub", closed=False))

    # Pylon: sharp in front and behind, from the cowling over the leading edge into the wing.
    out = abs(x)
    nose_y, nose_z = wing_at(out, 0.0)
    top_y, top_z = wing_at(out, 0.12, 0.44)
    low_y, low_z = wing_at(out, 0.60, -0.15)
    columns = [((y + 0.035, z + 0.050), (y + 0.045, z + 0.060), 0.0), ((nose_y - 0.02, z + 0.042), (nose_y - 0.015, nose_z + 0.012), 0.011),
               ((top_y + 0.05, z + 0.030), (top_y, top_z + 0.001), 0.012), ((low_y, low_z - 0.012), (low_y + 0.01, low_z + 0.002), 0.0)]
    if level:
        columns = [columns[i] for i in (0, 2, 3)]
    b = Builder()
    uv = lambda c, t: place(R_PYLON, (c[0] - y) / 0.55, t)
    for (a0, a1, aw), (c0, c1, cw) in zip(columns, columns[1:]):
        for side in (-1, 1):
            face = [((x + side * aw, *a0), uv(a0, 1)), ((x + side * cw, *c0), uv(c0, 1)), ((x + side * cw, *c1), uv(c1, 0)), ((x + side * aw, *a1), uv(a1, 0))]
            b.face(*zip(*face[::side]))
        for p, q, way in ((a1, c1, 1), (a0, c0, -1)):  # closed above and below
            lid = [(x - aw, *p), (x + aw, *p), (x + cw, *q), (x - cw, *q)]
            lid = [c for i, c in enumerate(lid) if c not in lid[:i]][::way]
            b.face(lid, [place(R_PYLON, 0.45, 0.4 + 8 * (c[0] - x)) for c in lid])
    parts.append(b.finish("pylon%d" % level, closed=False))


def canoe(b, side, out):
    """Flap track fairing: a slim keel under the trailing edge, ending behind it."""
    rings = []
    for share, wide, deep in ((0.60, 0, 0), (0.72, 0.0085, 0.015), (0.93, 0.0085, 0.017), (1.13, 0, 0)):
        y, z = wing_at(out, min(share, 1.0), -0.16 if share < 0.9 else -0.02)
        y += max(share - 1, 0) * 0.27
        rings.append([(side * out + dx * wide, y, z + dz * deep + 0.003) for dx, dz in ((-1, 0), (-0.55, -0.9), (0.55, -0.9), (1, 0))])
    for i, (fore, aft) in enumerate(zip(rings, rings[1:])):
        for k in range(3 + (i > 0)):  # closed on top where it clears the wing
            points = [fore[k], fore[(k + 1) % 4], aft[(k + 1) % 4], aft[k]]
            points = [p for j, p in enumerate(points) if p not in points[:j]]
            b.face(points[::-1], [place(R_PYLON, 0.8, 0.2 + 0.2 * k)] * len(points))


def spindle(b, centre, wide, long, name, high=None):
    """Small lamp glass: six-sided, pointed in front and behind."""
    x, y, z = centre
    ring = [(x + wide * math.cos(math.pi * k / 3), y, z + (high or wide) * math.sin(math.pi * k / 3)) for k in range(6)]
    for k in range(6):
        p, q = ring[k], ring[(k + 1) % 6]
        b.face([p, q, (x, y - long, z)], [swatch(name)] * 3)
        b.face([q, p, (x, y + long, z)], [swatch(name)] * 3)


def fittings():
    """Aerials, lamps, probes and flap track fairings."""
    b = Builder()
    for side in (-1, 1):
        for out in (0.30, 0.62, 0.79, 1.03):
            canoe(b, side, out)
        y, z = wing_at(1.405, 0.12)
        spindle(b, (side * 1.408, y, z), 0.009, 0.022, "red" if side > 0 else "green")
        x, y, z = ellipse(HULL[3], -0.35)  # pitot heads beside the nose
        for j in range(3):
            foot = [(side * (x - 0.002) + 0.0045 * math.cos(a), y + 0.012, z + 0.0045 * math.sin(a)) for a in (2 * math.pi * j / 3, 2 * math.pi * (j + 1) / 3)]
            b.face([*foot, (side * (x + 0.010), y - 0.020, z)], [swatch("metal")] * 3)
    spindle(b, (0, START + LENGTH - 0.004, HULL[-1][2]), 0.008, 0.014, "white")
    for y, way in ((0.10, 1), (-0.18, -1)):  # beacons on the back and the belly
        z = hull_top(y) if way > 0 else -0.152
        spindle(b, (0, y, z + way * 0.002), 0.011, 0.016, "beacon", 0.012)
    for y, high, way in ((-0.92, 0.020, 1), (-0.38, 0.024, 1), (0.42, 0.018, 1), (-0.95, 0.020, -1), (0.72, 0.018, -1)):  # blade aerials
        share = (y - START) / LENGTH
        z = hull_top(y) if way > 0 else float(np.interp(share, [h[0] for h in HULL], [h[2] - h[4] for h in HULL]))
        foot = [(0, y - 0.018), (0.0045, y), (0, y + 0.020), (-0.0045, y)]
        top = [(0, y + 0.006), (0.003, y + 0.013), (0, y + 0.022), (-0.003, y + 0.013)]
        for k in range(4):
            i = (k + 1) % 4
            points = [(*foot[k], z - way * 0.004), (*foot[i], z - way * 0.004), (*top[i], z + way * high), (*top[k], z + way * high)]
            b.face(points[::way], [swatch("metal")] * 4)
        b.face([(*p, z + way * high) for p in top[::way]], [swatch("metal")] * 4)
    # Long-range radio probe at the head of the fin
    base, tip = (0, 1.325, 0.535), (0, 1.170, 0.540)
    for k in range(4):
        a0, a1 = (math.pi / 2 * i for i in (k, k + 1))
        ring = [(0.0065 * math.cos(a), base[1], base[2] + 0.0065 * math.sin(a)) for a in (a0, a1)]
        b.face([*ring, tip], [swatch("metal")] * 3)
    return b.finish("fittings", closed=False)


def fillet(level):
    """Dorsal fin: a rising ridge from the back into the leading edge of the fin."""
    rows = [(0.58, 0, -0.004), (0.78, 0.010, 0.012), (0.93, 0.017, 0.038), (1.02, 0.018, 0.092)]  # y, half width, height of the ridge
    rows = rows if level == 0 else [rows[0], rows[3]]
    b = Builder()
    for (y0, w0, h0), (y1, w1, h1) in zip(rows, rows[1:]):
        for side in (-1, 1):
            z0, z1 = hull_top(y0), hull_top(y1)
            points = [(side * w0, y0, z0 - 0.008), (side * w1, y1, z1 - 0.008), (0, y1, z1 + h1), (0, y0, z0 + h0)]
            points = points if w0 else [points[0], points[1], points[2]]
            b.face(points[::side], [place(R_FIN, 0.05 + 0.5 * max(p[2] - 0.10, 0), 0.15) for p in points[::side]])
    return b.finish("fillet%d" % level, closed=False)


def build(level):
    """All parts of one level of detail."""
    foil = (FOIL_FINE, FOIL, FOIL_FAR)[level]
    pick = lambda table, *few: table if level == 0 else [table[i] for i in few]
    parts = [fuselage(level), surface("fin%d" % level, pick(FIN, 0, 3), foil if level != 1 else FOIL_FAR, R_FIN, R_FIN, upright=True), fillet(level)]
    if level < 2:
        parts.append(fairing(level))
    for side in (-1, 1):
        wing = pick(WING, *((0, 2, 3, 5) if level == 1 else (0, 2, 5)))
        parts.append(surface("wing%d_%d" % (level, side), wing, foil, R_WING_TOP, R_WING_LOW, side))
        parts.append(surface("tail%d_%d" % (level, side), pick(TAIL, 0, 2), foil if level != 1 else FOIL_FAR, R_TAIL, R_TAIL, side))
        for out, lead, height in ENGINES:
            pod(parts, level, side * out, lead, height)
    if level == 0:
        parts.append(fittings())
    return parts
