"""The model mine_ore, built by tools/3d/extraction.py, which also paints its texture."""
from extraction import *

CUT = (0.16, -0.06)  # middle of the floor of the cut
# The hillside round the cut, seen from there: angle, how far its foot is, how far the lip of the cut, height of the lip,
# width of the upper and of the lower bench. Between the last angle and the first the cut is open.
HILL = np.array([
    (-22, 1.16, 0.84, 0.00, 0.10, 0.12),
    (0, 1.20, 0.82, 0.07, 0.10, 0.13),
    (22, 1.26, 0.80, 0.17, 0.12, 0.12),
    (42, 1.52, 0.90, 0.27, 0.15, 0.13),
    (57, 1.64, 0.97, 0.31, 0.18, 0.20),
    (74, 1.45, 0.83, 0.33, 0.12, 0.21),
    (92, 1.40, 0.70, 0.34, 0.12, 0.19),
    (114, 1.44, 0.72, 0.32, 0.14, 0.17),
    (138, 1.38, 0.78, 0.25, 0.18, 0.15),
    (160, 1.18, 0.74, 0.16, 0.15, 0.12),
    (180, 0.98, 0.70, 0.08, 0.11, 0.12),
    (200, 0.86, 0.66, 0.00, 0.10, 0.12)])
FACE = 0.038  # how far a rock face leans back
FOOT, LIP, UPPER, LOWER, FLOOR = 0, 3, 4, 6, 8  # rows of profile(); a bench runs from its row to the next
# Haul road from the floor to the upper bench: angle, row of profile() its outer edge follows. It crosses the lower bench.
RAMP = ((-2, 8.0), (12, 7.55), (25, 7.0), (43, 6.0), (56, 5.65), (69, 5.32), (82, 5.0), (100, 4.1))
CRUSHER = (0.60, -1.02)


def profile(angle):
    """The hillside at this angle as (distance, height) from the foot of the hill over the lip down to the floor of the cut."""
    foot, lip, high, upper, lower = (np.interp(angle, HILL[:, 0], v) for v in HILL.T[1:])
    a = math.radians(angle)
    foot *= 1 + 0.018 * math.sin(7 * a)
    out = [(foot, 0.0), (lip + 0.60 * (foot - lip), high * (0.37 + 0.08 * math.sin(5 * a + 2.0))),
           (lip + 0.24 * (foot - lip), high * (0.82 + 0.05 * math.sin(8 * a))), (lip, high)]
    r = lip
    for level, wide in ((0.67, upper), (0.34, lower), (0.0, 0)):
        r -= FACE
        out.append((r, high * level))
        r -= wide
        out.append((r, high * level * 0.98))
    return out[:-1]


def spot(angle, row, inwards=0.0):
    """Place on the hillside: angle in degrees and row of profile(), halves lying between two rows."""
    rows, i = profile(angle), min(int(row), FLOOR - 1)
    (r0, h0), (r1, h1) = rows[i], rows[i + 1]
    a, r = math.radians(angle), r0 + (r1 - r0) * (row - i) - inwards
    return CUT[0] + r * math.cos(a), CUT[1] + r * math.sin(a), h0 + (h1 - h0) * (row - i)


def under(angle, r):
    """Height of the hillside at this distance."""
    rows = profile(angle)[::-1]
    return float(np.interp(r, [q for q, _ in rows], [h for _, h in rows]))


def hillside(p):
    """A cut worked into a low hill, open to the front. The game lays the model on the terrain, so the hill comes with it."""
    L, n = p.level, (22, 12, 8)[p.level]
    first, last = HILL[0, 0], HILL[-1, 0]
    angles = [first + (last - first) * k / n for k in range(n + 1)]
    rng = np.random.default_rng(12)
    rows = [[] for _ in range(FLOOR + 1)]
    for k, angle in enumerate(angles):
        end = k in (0, n)
        shift = 0 if end else rng.uniform(-0.022, 0.022)
        for i, row in enumerate(rows):
            x, y, z = spot(angle, i, shift if i >= LIP else 0)
            row.append((x, y, -0.021 if i == FOOT else EDGE if end else max(z, 0.004)))
    # Grass outside: the mapping swings to and fro over the green part of the strip and just into the bare ground beside it.
    turf = [0.475 + 0.20 * math.sin(8.5 * k / n + 0.6) for k in range(n + 1)]
    outer = rows[:LIP + 1] if L == 0 else [rows[0], rows[1], rows[3]] if L == 1 else [rows[0], rows[3]]
    sides = (0.95, 0.35, 0.95, 0.60) if L == 0 else (0.95, 0.35, 0.95)
    for i, (a, b) in enumerate(zip(outer, outer[1:])):
        for k in range(n):
            p.face([a[k], a[k + 1], b[k + 1], b[k]], [p.sheet.uv("slope", s, t) for s, t in (
                (turf[k], sides[i]), (turf[k + 1], sides[i]), (turf[k + 1], sides[i + 1]), (turf[k], sides[i + 1]))])
    wide = 1.7 / n
    down, way = ("rock", wide, (1.0, 0.0)), ("dirt", wide, (0.08, 0.92))
    if L < 2:
        terrace(p, rows[LIP:], [down, way, down, way, down], closed=False)
    else:
        terrace(p, [rows[LIP], rows[UPPER], rows[UPPER + 1], rows[FLOOR]], [down, way, down], closed=False)
    # The floor runs out to the front, where its edge dips below the ground.
    front = [(-0.37, -0.36), (-0.27, -0.40), (-0.24, -0.50), (-0.08, -0.50), (0.02, -0.60), (0.16, -0.62), (0.26, -0.53), (0.42, -0.55), (0.52, -0.46)]
    rim = rows[FLOOR] + [(*q, EDGE) for q in front[::1 + L]]
    p.face(rim, [p.sheet.uv("bench", q[0] * 0.09, 0.5 - 0.45 * (q[1] + 0.05) / 0.75) for q in rim])
    if L < 2:
        sump = oval(-0.12, 0.10, 0.11, 0.08, 0.010, (9, 6)[L], 0.12, 3)
        p.face(sump, [p.sheet.uv("water", q[0], 0.5 + 3 * (q[1] - 0.10)) for q in sump])


def ramp(p):
    """The haul road climbs on a bank of its own along the faces and slantwise over the lower bench."""
    if p.level == 2:
        return
    ways = np.array(RAMP)
    angles = np.linspace(ways[0, 0], ways[-1, 0], 13) if p.level == 0 else (-2, 25, 43, 56, 74, 87, 100)
    wide, rows = 0.115, []
    for angle in angles:
        row = float(np.interp(angle, *ways.T))
        x, y, z = spot(angle, row, -0.012)
        last = angle == angles[-1]
        z += -0.020 if last else 0.006  # it ends by dipping into the upper bench
        a, r = math.radians(angle), math.hypot(x - CUT[0], y - CUT[1])
        foot = r - wide
        for _ in range(8):  # the bank falls steeply until it meets the ground
            foot = r - wide - 0.4 * max(z - under(angle, foot), 0)
        rows.append([(CUT[0] + q * math.cos(a), CUT[1] + q * math.sin(a), h) for q, h in ((r, z), (r - wide, z), (foot - 0.01, under(angle, foot) - (0.10 if last else 0.012)))])
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        p.quad([a[0], b[0], b[1], a[1]], "dirt", 0.05, 0.05 * k, (0.05, 0.95))
        p.quad([a[1], b[1], b[2], a[2]], "rock", 0.10, 0.10 * k, (1.0, 0.3))


def pile(p, x, y, rx, ry, high, seed, sides=11):
    """Tipped ore: steep below, rounded above, with an uneven crest. 7 * sides triangles, 40 and 15 at levels 1 and 2. Its foot
    lies below the ground, or the ground would show as a dark line."""
    L, rng = p.level, np.random.default_rng(seed)
    n = (sides, 7, 5)[L]
    shape = ((1.0, -0.05), (0.70, 0.46), (0.42, 0.84), (0.17, 0.98))
    shape = shape if L == 0 else (shape[0], (0.60, 0.62), (0.24, 0.96)) if L == 1 else (shape[0], (0.38, 0.90))
    rows = []
    for i, (f, h) in enumerate(shape):
        ring = oval(x, y, rx * f, ry * f, 0, n, 0.07, seed + i, 0.3)
        rows.append([(a, b, high * h * rng.uniform(0.90, 1.08) if i else h) for a, b, _ in ring])
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        for k in range(n):
            j = (k + 1) % n
            p.quad([a[k], a[j], b[j], b[k]], "ore", 0.5 / n, 0.5 * k / n + 0.05 * i, (0.05, 0.9) if i % 2 else (0.9, 0.05))
    for k in range(n):
        q = rows[-1][k], rows[-1][(k + 1) % n], (x, y, high * 0.97)
        p.face(q, [p.sheet.uv("ore", (a - x) * 0.4 + 0.5, 0.5 + (b - y) / ry * 0.8) for a, b, _ in q])


def plant(p):
    """Trucks tip into the crusher from a ramp; a belt carries the broken ore to the heaps."""
    L, (x, y) = p.level, CRUSHER
    block(p, x - 0.12, y - 0.13, x + 0.08, y + 0.13, None, 0.360, "cladwin", 2)
    ramp = 0.170
    o = [(x + 0.08, y - 0.10), (x + 0.36, y - 0.10), (x + 0.72, y - 0.10)], [(x + 0.08, y + 0.10), (x + 0.36, y + 0.10), (x + 0.72, y + 0.10)]
    h = (ramp, ramp, 0.0)
    for i in (0, 1):
        (a, b), (c, d) = o[0][i:i + 2], o[1][i:i + 2]
        skinned(p, [(*a, h[i]), (*b, h[i + 1]), (*d, h[i + 1]), (*c, h[i])], ("dirt", 0.10, 0.3 * i, (0.1, 0.9)))
        for u, v, m, n in ((a, b, h[i], h[i + 1]), (d, c, h[i + 1], h[i])):
            out = -0.05 if u in o[0] else 0.05
            skinned(p, [(u[0], u[1] + out, -0.06), (v[0], v[1] + out, -0.06), (*v, n), (*u, m)], ("slope", 0.09, 0.2 * i, (0.0, 1.0)))
    haul_truck(p, x + 0.24, y, 90, ramp)
    belt(p, (x - 0.10, y + 0.02, 0.150), (-0.10, -1.04, 0.300), 0.052, 0.046, (0.35, 0.66))
    pile(p, -0.18, -1.05, 0.31, 0.26, 0.250, 3)
    pile(p, -0.72, -1.08, 0.25, 0.20, 0.165, 9, 10)
    if L:
        return
    belt(p, (-0.36, -1.06, 0.020), (-0.68, -1.08, 0.205), 0.040, 0.036, (0.60,))
    crate(p, x + 0.072, y - 0.105, x + 0.090, y + 0.105, ramp, ramp + 0.018, ("hazard", 0.3, 0), "hazard")
    crate(p, x - 0.08, y - 0.06, x + 0.02, y + 0.06, 0.360, 0.400, ("louvre", 0.1, 0.005), cell("machines", 1, 16))
    stairs(p, (x - 0.10, y - 0.300, -0.005), (x - 0.10, y - 0.137, 0.180))


def machines(p):
    """Shovel loading on the floor of the cut, trucks on their way, drills on the benches."""
    x, y = CUT
    ladle_shovel(p, x + 0.06, y + 0.08, -165)
    haul_truck(p, x - 0.20, y - 0.10, 75, 0.0)
    haul_truck(p, x + 0.20, y - 0.52, 15, 0.0, None)
    if p.level == 2:
        return
    u, v, w = spot(126, UPPER + 0.5)
    haul_truck(p, u, v, 126, w)
    drill_rig(p, *spot(57, UPPER + 0.6)[:2], 40, spot(57, UPPER + 0.6)[2])
    if p.level:
        return
    drill_rig(p, *spot(108, LOWER + 0.5)[:2], 200, spot(108, LOWER + 0.5)[2])
    u, v, w = spot(150, LOWER + 0.5)
    pickup(p, u, v, 160, w)
    for angle, size in ((76, 0.10), (96, 0.12), (134, 0.10)):  # muck below the faces
        heap(p, *spot(angle, FLOOR, 0.03)[:2], size, size * 0.8, size * 0.6, "ore", 6, seed=angle)


def growth(p):
    """Trees, scrub and boulders on the hill and round the yard."""
    L = p.level
    for angle, row, size in ((66, 1.3, 0.070), (80, 0.7, 0.085), (88, 1.7, 0.060), (104, 1.1, 0.080), (122, 0.6, 0.070), (129, 1.5, 0.062),
                             (150, 0.9, 0.075), (30, 0.8, 0.065))[::1 + 2 * L]:
        x, y, z = spot(angle, row)
        tree(p, x, y, size, z - 0.012)
    for x, y, size in ((-1.18, 0.86, 0.075), (-1.04, 1.08, 0.085), (-1.28, 0.62, 0.060), (-1.30, -1.24, 0.060), (1.24, -0.62, 0.065))[::1 + L]:
        tree(p, x, y, size)
    if L:
        return
    rng = np.random.default_rng(8)
    for k in range(14):
        rock = k % 2
        angle, row = rng.uniform(5, 185), rng.uniform(0.3, 2.8)
        if k in (1, 3, 5):  # a few fell onto the benches
            row = rng.choice((UPPER + 0.2, LOWER + 0.2))
        x, y, z = spot(angle, row)
        size = rng.uniform(0.016, 0.036)
        lathe(p, x, y, [(size, z - 0.015), (size * 0.8, z + size * 0.7), (0, z + size)], 4, "rock" if rock else "leaves", 0.05, rng.random(), (0.3, 0.7), rng.random())


def works(p):
    """Workshop for the trucks, fuel tanks, office and the line to the shovel."""
    L = p.level
    x0, y0, x1, y1 = -1.33, -0.62, -1.00, -0.08
    barn(p, corner_ring(x0, y0, x1, y1, 1), 0.185, 0.255, "clad", "cladwin")
    if L == 2:
        return
    for k, y in enumerate((y0 + 0.10, y0 + 0.27, y0 + 0.44)):
        door(p, (x1, y - 0.065), (x1, y + 0.065), 0.135, (0, 2, 1)[k])
    block(p, -1.33, -1.02, -1.08, -0.86, None, 0.080, "control", 1, edge=0.012)
    haul_truck(p, -0.84, -0.42, 100, 0.0, None)
    road(p, ((0.16, -0.36), (0.02, -0.72), (-0.42, -0.78), (-0.90, -0.70), (-1.36, -0.74)), 0.15)
    for y in (0.10, 0.24):
        vessel(p, (-1.25, y, 0.060), (-1.04, y, 0.060), 0.042, "tank", (7, 4)[L], 0.5, L == 0)
    if L:
        return
    for x in (-1.20, -1.10):
        crate(p, x - 0.01, 0.05, x + 0.01, 0.29, DEEP, 0.034, "concrete")
    for x, y in ((-1.17, -0.80), (-1.06, -0.80)):
        pickup(p, x, y, 180)
    poles = ((-1.02, 0.42, 0.0), (-0.70, -0.52, 0.0), (0.02, -0.30, 0.0))
    for q, r in zip(poles, (*poles[1:], None)):
        rod(p, (*q[:2], -0.03), (*q[:2], 0.20), 0.011, "stack")
        crate(p, q[0] - 0.026, q[1] - 0.004, q[0] + 0.026, q[1] + 0.004, 0.182, 0.190, "steel", "steel")
        if r:
            rod(p, (*q[:2], 0.193), (*r[:2], 0.193), 0.005, "coal")
    mast(p, -0.92, -0.86, 0.240, 40)
    mast(p, 0.36, -0.80, 0.240, 0)
    roof_vent(p, (x0 + x1) / 2, y0 + 0.16, 0.255, 0.024, 0.05, "box", 0.02)
    roof_vent(p, (x0 + x1) / 2, y1 - 0.16, 0.255, 0.024, 0.05, "box", 0.02)


def build(sheet, level):
    """Open-cast mine: benches cut into a hillside, with shovel, haul trucks and drills, crusher with ore heaps, workshop."""
    p = Part(sheet, level)
    for piece in (hillside, ramp, plant, machines, works, growth):
        piece(p)
    return p.done(), None
