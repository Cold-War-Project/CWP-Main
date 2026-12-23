"""The model train_fast, built by tools/3d/vehicles.py, which also paints its texture."""
from vehicles import *
from models.car_saloon import both, turned
from models.truck_lorry import skin
from models.train_diesel import bogie, grab_iron, rod, roof_fan
from models.train_electric import post

HALF, SILL, EAVE, TOP = 0.190, 0.130, 0.370, 0.500
START, LONG, REAR = -0.42, 0.62, 0.985  # end of the nose, its length, back wall (the bellows reach 1.0)
# Nose from the tip (0) to the full section (1): share of the length, height of the roof, of the band's upper edge, of the sill, of the foot
NOSE = ((0, 0.188, 0.150, 0.105, 0.062), (0.012, 0.208, 0.153, 0.106, 0.060), (0.04, 0.231, 0.160, 0.108, 0.057), (0.09, 0.257, 0.172, 0.111, 0.054),
        (0.16, 0.286, 0.190, 0.115, 0.051), (0.25, 0.317, 0.214, 0.120, 0.048), (0.36, 0.352, 0.243, 0.125, 0.048), (0.48, 0.389, 0.275, 0.129, 0.048),
        (0.60, 0.424, 0.306, SILL, 0.048), (0.72, 0.455, 0.334, SILL, 0.048), (0.84, 0.481, 0.356, SILL, 0.048), (0.93, 0.4945, 0.367, SILL, 0.048), (1, TOP, EAVE, SILL, 0.048))
KNOTS = [row[0] for row in NOSE]
WIDTH = [HALF * (1 - (1 - d) ** 2.4) ** 0.5 for d in KNOTS]
TIP = (-0.995, -1.030, -1.040, -1.030)  # foremost y at the foot, sill, band and roof
CROWN = ((0, 11, 23, 35, 48, 63.4, 77, 90), (0, 18, 38, 63.4, 90), (0, 45, 90))  # corners of the round shoulder in degrees
WELL = (0.30, 0.86, 0.100, 0.452)  # pantograph trough: y from and to, half width, floor
BOGIES, CUT = (-0.50, 0.62), 0.088  # skirt height over the bogies
DOORS = ((-0.380, -0.335, -0.3895, -0.3300), (0.890, 0.959, 0.8810, 0.9684))  # from, to, and the hand rails beside them
INTAKES = (-0.250, -0.087, 0.076, 0.500, 0.663)  # middles of the grilles
# Painted side behind the nose: y and place in the strip from there on
SIDE = ((START, 0.304, 0.3435), (-0.3315, 0.4175, 0.4975), (-0.1685, 0.4175, 0.4975), (-0.0055, 0.4175, 0.4975), (0.1575, 0.500, 0.508),
        (0.174, 0.12, 0.238), (0.4025, 0.500, 0.508), (0.4185, 0.4175, 0.4975), (0.5815, 0.4175, 0.4975), (0.7445, 0.500, 0.508), (0.7605, 0.20, 0.249), (0.860, 0.930, 0.993), (REAR, 0, 0))


def surf(d, q, out=0.0):
    """Point on the right half of the shell. d runs from the tip (0) over the end of the nose (1) to the back; q from the
    foot (0) over the sill (1) and the edge of the band (2) to the centre line (3). out lifts it off the skin."""
    np = kit.np
    if out:
        e = 0.004
        n = np.cross(np.subtract(surf(d + e, q), surf(max(d - e, 0), q)), np.subtract(surf(d, min(q + e, 3)), surf(d, q - e)))
        return tuple(np.array(surf(d, q)) + n * out / np.linalg.norm(n))
    wide = float(np.interp(d, KNOTS, WIDTH))
    top, eave, sill, foot = (float(np.interp(d, KNOTS, [row[k] for row in NOSE])) for k in (1, 2, 3, 4))
    tip = float(np.interp(q, range(4), TIP))
    y = tip + d * (START - tip) if d < 1 else START + (d - 1) * LONG
    if q <= 2:
        return wide * min(0.95 + 0.05 * q, 1), y, float(np.interp(q, (0, 1, 2), (foot, sill, eave)))
    a = math.radians((q - 2) * 90)
    return wide * max(math.cos(a), 0) ** 0.8 if q < 3 else 0, y, eave + (top - eave) * math.sin(a) ** 0.8


def far(y):
    """d of a place behind the nose."""
    return 1 + (y - START) / LONG


def roof_at(x):
    return EAVE + (TOP - EAVE) * (1 - (abs(x) / HALF) ** 2.5) ** 0.4


def along(y):
    return (y + 1.04) / 2.04


def paint_row(q):
    """Row of the painted side; the shoulder and roof share the plain rows above the band."""
    return float(kit.np.interp(q, (0, 1, 2, 2.7), (1, 0.86, 0.10, 0.035)))


def height(t):
    return SILL + (EAVE - SILL) * (0.86 - t) / 0.76


# Shapes that follow the skin; all on both sides

def cover(p, rows, steps, strip, rim=0.0, out=0.004, s=(0.48, 0.68), t=(0.92, 0.10)):
    """Pane or panel. rows: (q, front d, back d) upwards; a last row at q 3 joins the other half. rim: width of its rubber."""
    uv = p.sheet.uv
    grid = [[(d0 + (d1 - d0) * k / steps, q) for k in range(steps + 1)] for q, d0, d1 in rows]
    first, last = min(r[1] for r in rows), max(r[2] for r in rows)
    pos = [[surf(*c, out) for c in line] for line in grid]
    wide = max(q[0] for line in pos for q in line)
    for side in (1, -1):  # the picture runs across the whole pane when it reaches the centre line
        def tex(c, point):
            if rows[-1][0] == 3:
                return uv(strip, s[0] + (s[1] - s[0]) * (0.5 + 0.5 * side * point[0] / wide), t[0] + (t[1] - t[0]) * (c[0] - first) / (last - first))
            return uv(strip, s[0] + (s[1] - s[0]) * (c[0] - first) / (last - first), t[0] + (t[1] - t[0]) * (c[1] - rows[0][0]) / (rows[-1][0] - rows[0][0]))
        for j in range(len(rows) - 1):
            for k in range(steps):
                cells = ((j, k), (j, k + 1), (j + 1, k + 1), (j + 1, k))
                points = [(side * pos[a][b][0], *pos[a][b][1:]) for a, b in cells]
                p.face(points[::side], [tex(grid[a][b], pos[a][b]) for a, b in cells][::side])
    if not rim:
        return
    n, m, open_top = len(rows) - 1, steps, rows[-1][0] == 3
    loop = [(0, k) for k in range(m + 1)] + [(j, m) for j in range(1, n + 1)]
    loop += [] if open_top else [(n, k) for k in range(m - 1, -1, -1)]
    loop += [(j, 0) for j in range(n if open_top else n - 1, 0, -1)]
    np = kit.np
    middle = (first + last) / 2, (rows[0][0] + rows[-1][0]) / 2
    scale = np.array((LONG, np.linalg.norm(np.subtract(surf(middle[0], middle[1] + 0.1), surf(middle[0], middle[1] - 0.1))) / 0.2))
    flat = [np.array(grid[j][k]) * scale for j, k in loop]
    edge = []
    for i, (j, k) in enumerate(loop):
        a, b, c = flat[i - 1], flat[i], flat[(i + 1) % len(flat)]
        if open_top and j == n:  # carry on over the centre line
            a, c = (a, b + (0, 1)) if k else (b + (0, 1), c)
        ways = [np.array((v[1], -v[0])) / np.linalg.norm(v) for v in (b - a, c - b)]
        way = (ways[0] + ways[1]) / max(1 + ways[0] @ ways[1], 0.6)
        d, q = (b + way * rim) / scale
        edge.append((surf(d, 3 if open_top and j == n else min(q, 3), 0.0015), pos[j][k], open_top and j == n and k))
    for a, b in zip(edge, edge[1:] + edge[:1]):
        if not a[2]:
            both(p, [a[0], b[0], b[1], a[1]], [uv("black", i, h) for i, h in ((0, 0.9), (0.02, 0.9), (0.02, 0.3), (0, 0.3))])


def seam(p, path, wide=0.006, steps=3, strip="dark"):
    """Joint between panels along the places (d, q)."""
    np, uv = kit.np, p.sheet.uv
    fine = [tuple(a + (b - a) * k / steps for a, b in zip(c, e)) for c, e in zip(path, path[1:]) for k in range(steps)] + [path[-1]]
    middle = [np.array(surf(*c, 0.0022)) for c in fine]
    normal = [np.array(surf(*c, 0.0122)) - m for c, m in zip(fine, middle)]
    pairs = []
    for k, (m, n) in enumerate(zip(middle, normal)):
        way = np.cross(n, middle[min(k + 1, len(middle) - 1)] - middle[max(k - 1, 0)])
        way *= wide / 2 / np.linalg.norm(way)
        if fine[k][1] == 3:
            way[0] = 0
        pairs.append((tuple(m - way), tuple(m + way)))
    for (a, b), (c, d) in zip(pairs, pairs[1:]):
        both(p, [a, c, d, b], [uv(strip, i, h) for i, h in ((0, 0.9), (0.02, 0.9), (0.02, 0.6), (0, 0.6))])


def lens(p, d, q, r, out, cell, sides):
    """Round lamp lying in the skin."""
    np = kit.np
    c = np.array(surf(d, q, out))
    n = c - np.array(surf(d, q))
    n /= np.linalg.norm(n)
    u = np.cross((0, 0, 1), n)
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    ring = [(math.cos(2 * math.pi * k / sides), math.sin(2 * math.pi * k / sides)) for k in range(sides)]
    both(p, [tuple(c + (u * a + v * b) * r) for a, b in ring], [p.sheet.uv("discs", (cell + 0.5) / 32 + 0.0142 * a, 0.5 - 0.46 * b) for a, b in ring])


def inlay(p, d0, d1, q0, q1, places, strip, tex):
    """Patch on one flat face of the simplest shell, between the given lines; places (along, up) run from 0 to 1."""
    np = kit.np
    a, b, c, d = (np.array(surf(*corner)) for corner in ((d0, q0), (d1, q0), (d1, q1), (d0, q1)))
    n = np.cross(c - a, d - b)
    n *= 0.004 / np.linalg.norm(n)
    points = [((a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v + n) * (0 if v == 1 and q1 == 3 else 1, 1, 1) for u, v in places]
    both(p, [tuple(q) for q in points], [p.sheet.uv(strip, *q) for q in tex])


# Body

def shell(p, level):
    """Nose, sides, skirt, roof with the trough, and the back wall."""
    uv = p.sheet.uv
    knots = [KNOTS[i] for i in (range(13), (0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12), (0, 2, 5, 6, 9, 12))[level]]
    crown = [2 + a / 90 for a in CROWN[level]]
    low = 1 if level < 2 else 0
    upper = ([low] if level < 2 else [0]) + crown

    def patch(corners, places=None):
        points = [surf(*c) for c in corners]
        if points[0] == points[3]:
            return
        both(p, points, [uv("side_fast", s, paint_row(c[1])) for s, c in zip(places or [along(q[1]) for q in points], corners)])
    line = [upper[0], 1.36] + crown if level < 2 else upper  # a row on the red line keeps it straight
    for a, b in zip(knots, knots[1:]):
        for q0, q1 in zip(line, line[1:]):
            patch([(a, q0), (b, q0), (b, q1), (a, q1)])
    for (y0, s0, s1), (y1, _, _) in zip(SIDE, SIDE[1:]):
        patch([(far(y0), low), (far(y1), low), (far(y1), 2), (far(y0), 2)], (s0, s1, s1, s0))
    stops = (START, WELL[0], WELL[1], REAR) if level == 0 else (START, REAR)
    for y0, y1 in zip(stops, stops[1:]):
        for q0, q1 in zip(crown, crown[1:]):
            if not (y0 == WELL[0] and q0 > 2.7):
                patch([(far(y0), q0), (far(y1), q0), (far(y1), q1), (far(y0), q1)], (0.12, 0.30, 0.30, 0.12))
    if level < 2:  # skirt, higher over the bogies
        edge = {d: 0 for d in knots}
        for c in BOGIES:
            for y, up in ((-0.215, 0), (-0.185, 1), (0.185, 1), (0.215, 0)):
                d = (c + y - TIP[0]) / (START - TIP[0]) if c + y < START else far(c + y)
                edge[d] = (CUT - 0.048) / (SILL - 0.048) * up
        edge[far(REAR)] = 0
        inside = lambda d: any(abs(surf(d, 0)[1] - c) < 0.18 for c in BOGIES)
        line = [(d, (CUT - 0.048) / (SILL - 0.048) if inside(d) else q) for d, q in sorted(edge.items())]
        for (a, qa), (b, qb) in zip(line, line[1:]):
            patch([(a, qa), (b, qb), (b, 1), (a, 1)])
    ring = [surf(far(REAR), q) for q in sorted({0, *upper})]
    back = [(-x, y, z) for x, y, z in ring] + ring[-2::-1]
    p.face(back, [uv("ends", (2.5 - x / HALF * 0.48) / 16, 0.03 + 0.94 * (TOP - z) / (TOP - 0.048)) for x, _, z in back])
    floor = [(0.17, REAR), (0.17, -0.42), (0.145, -0.70), (0.080, -0.90), (0, -0.96)]
    p.face([(-x, y, 0.104) for x, y in floor] + [(x, y, 0.104) for x, y in floor[-2::-1]], [uv("dark", 0.5 * y, 0.5 + 2 * x) for x, y in [(-x, y) for x, y in floor] + floor[-2::-1]])


def front(p, level):
    """Windscreen, side windows, lamps, coupler hatch and plough."""
    screen = ((2.38, 0.58, 0.675), (2.42, 0.53, 0.695), (2.50, 0.475, 0.70), (2.63, 0.435, 0.695), (2.80, 0.412, 0.685), (3, 0.40, 0.68))
    if level == 2:
        inlay(p, 0.36, 0.72, 2.5, 3, ((0.22, 0.08), (0.90, 0.08), (0.90, 1), (0.08, 1)), "glass", ((0.03, 0.9), (0.03, 0.1), (0.12, 0.1), (0.12, 0.9)))
        inlay(p, 0.04, 0.25, 2, 2.5, ((0.55, 0.15), (0.95, 0.15), (0.75, 0.75), (0.35, 0.75)), "headlamp", ((0, 0.8), (0.02, 0.8), (0.02, 0.2), (0, 0.2)))
        return
    cover(p, [screen[i] for i in ((0, 1, 2, 3, 4, 5), (0, 2, 3, 4, 5))[level]], (4, 2)[level], "glass", 0.010, (0.004, 0.005)[level], (0.485, 0.68) if level == 0 else (0.03, 0.22))
    blade = [(0.1, [(0, -0.985, 0.014), (0, -0.955, 0.075)]), (0.2, [(0.070, -0.950, 0.014), (0.066, -0.915, 0.075)]), (0.3, [(0.118, -0.890, 0.014), (0.112, -0.855, 0.075)])]
    skin(p, blade, [("buffer", 0.9, 0.2)])
    skin(p, [(s, [(x, y + 0.005, z) for x, y, z in points]) for s, points in blade], [("dark", 0.9, 0.1)], flip=True)
    lamps = ((2.08, 0.175, 0.275), (2.20, 0.125, 0.250), (2.36, 0.100, 0.200), (2.50, 0.090, 0.140))
    if level:
        cover(p, lamps, 3, "black", 0, 0.004, (0, 0.05))
        lens(p, 0.17, 2.24, 0.021, 0.008, 6, 6)
        return
    cover(p, lamps, 3, "black", 0.007, 0.003, (0, 0.05))
    for d, q, r, cell in ((0.208, 2.155, 0.0145, 6), (0.150, 2.285, 0.0145, 6), (0.118, 2.415, 0.0095, 7)):
        lens(p, d, q, r, 0.0055, cell, 9)
    cover(p, ((1.52, 0.755, 0.885), (1.62, 0.725, 0.893), (1.86, 0.765, 0.893), (1.93, 0.795, 0.885)), 2, "glass", 0.007, 0.003, (0.70, 0.86))  # side window
    seam(p, [(0.082, 1.02), (0.082, 2.0), (0.070, 2.35), (0.055, 2.7), (0.050, 3)], steps=2)  # coupler hatch
    seam(p, [(0.38, 1.02), (0.38, 2.0), (0.345, 2.5), (0.33, 3)], 0.005)  # nose cone
    np = kit.np
    for side in (-1, 1):  # wipers
        foot, tip = (np.array(surf(*c, 0.009)) for c in ((0.405, 2.90), (0.615, 2.66)))
        middle = np.array(surf(0.51, 2.76, 0.011))
        for a, b in ((foot, middle), (middle, tip)):
            rod(p, *((side * q[0], q[1], q[2]) for q in (a, b)), 0.007, "black")
    for side in (-1, 1):  # horns above the cab
        d = 0.80
        z = surf(d, 3)[2]
        y = surf(d, 3)[1]
        turned(p, (side * 0.026, y, z + 0.012), 1, -1, ((0.005, -0.050, "chrome"), (0.012, 0, None)), 8, 7)
        rod(p, (side * 0.026, y + 0.030, z - 0.004), (side * 0.026, y + 0.030, z + 0.014), 0.010, "dark")


def frame(p, y0, y1, z0, z1, wide, strip, out):
    """Bevelled frame on both sides."""
    outer, inner = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], [(y0 + wide, z0 + wide), (y1 - wide, z0 + wide), (y1 - wide, z1 - wide), (y0 + wide, z1 - wide)]
    for i in range(4):
        k = (i + 1) % 4
        both(p, [(HALF, *outer[i]), (HALF, *outer[k]), (HALF + out, *inner[k]), (HALF + out, *inner[i])], [p.sheet.uv(strip, s, t) for s, t in ((0, 0.8), (0.03, 0.8), (0.03, 0.2), (0, 0.2))])


def body_side(p):
    """Frames and slats of the intakes, hatches, door rails, steps, and slots in the skirt."""
    uv = p.sheet.uv
    low, high = height(0.515), height(0.155)
    for y in INTAKES:
        a, b = y - 0.076, y + 0.076
        frame(p, a, b, low, high, 0.006, "chrome", 0.005)
        for i in range(4):
            z = low + 0.012 + i * (high - low - 0.014) / 4
            both(p, [(HALF + 0.006, a + 0.006, z), (HALF + 0.006, b - 0.006, z), (HALF + 0.001, b - 0.006, z + 0.011), (HALF + 0.001, a + 0.006, z + 0.011)],
                 [uv("tank", s, t) for s, t in ((0, 0.6), (0.005, 0.6), (0.005, 0.15), (0, 0.15))])
    for _, _, *rails in DOORS:
        for y in rails:
            for side in (-1, 1):
                grab_iron(p, (side * HALF, y, height(0.80)), (side * HALF, y, height(0.30)), (side * 0.003, 0, 0))
    slope = lambda z: HALF * (0.95 + 0.05 * (z - 0.048) / (SILL - 0.048)) + 0.003

    def plate(y0, y1, z0, z1, strip, long, out=0.0):
        both(p, [(slope(z0) + out, y0, z0), (slope(z0) + out, y1, z0), (slope(z1) + out, y1, z1), (slope(z1) + out, y0, z1)], [uv(strip, s, t) for s, t in ((0, 1), (long, 1), (long, 0), (0, 0))])
    for c in BOGIES:
        for y in (-0.150, -0.075, 0, 0.075) if c > 0 else (0.044,):
            plate(c + y, c + y + 0.062, 0.096, 0.123, "louvres", 0.06)
    for d in (0.575, 0.70, 0.825):  # the same slots where the nose begins to narrow
        both(p, [surf(*c, 0.003) for c in ((d, 0.59), (d + 0.105, 0.59), (d + 0.105, 0.91), (d, 0.91))], [uv("louvres", s, t) for s, t in ((0, 1), (0.06, 1), (0.06, 0), (0, 0))])
    for a, b, *_ in DOORS:  # step let into the skirt
        plate(a, b, 0.098, 0.120, "black", 0.02, 0.001)
        for side in (-1, 1):
            x0, x1 = sorted((side * (HALF - 0.004), side * (HALF + 0.005)))
            p.box(x0, a, x1, b, 0.096, 0.101, "chrome", "louvres", open_sides="l" if side > 0 else "r")
    for y0, y1 in ((-0.24, -0.10), (-0.08, 0.06), (0.08, 0.22), (0.24, 0.38)):  # doors of the equipment boxes
        for a in (y0, y1 - 0.006):
            plate(a, a + 0.006, 0.054, 0.122, "dark", 0.02)
        plate(y0 + 0.030, y1 - 0.030, 0.076, 0.098, "louvres", 0.0625)


# Roof

def trough(p):
    """Recess of the pantograph with fairings along its edges."""
    uv, (y0, y1, x, low) = p.sheet.uv, WELL
    edge = roof_at(x)
    p.flat(-x, y0, x, y1, low, "roof")
    for y, way in ((y0, 1), (y1, -1)):
        ring = [(x, y, low), (-x, y, low), (-x, y, edge), (0, y, TOP), (x, y, edge)][::way]
        p.face(ring, [uv("dark", 0.5 * q[0], 0.9 - 10 * (q[2] - low)) for q in ring])
    line = ((y0 - 0.05, 0), (y0 + 0.06, 0.028), (y1 - 0.06, 0.028), (y1 + 0.05, 0))
    both(p, [(x, y1, low), (x, y0, low), (x, y0, edge), (x, y1, edge)], [uv("dark", s, t) for s, t in ((0, 0.9), (0.3, 0.9), (0.3, 0.2), (0, 0.2))])
    for (a, ha), (b, hb) in zip(line, line[1:]):
        base = edge - 0.002
        both(p, [(x, b, base), (x, a, base), (x + 0.005, a, base + ha), (x + 0.005, b, base + hb)], [uv("plain_fast", s, 0.8) for s in (0, 0.1, 0.1, 0)])
        both(p, [(x + 0.026, a, roof_at(x + 0.026) - 0.002), (x + 0.026, b, roof_at(x + 0.026) - 0.002), (x + 0.005, b, base + hb), (x + 0.005, a, base + ha)], [uv("plain_fast", s, 0.3) for s in (0, 0.1, 0.1, 0)])


def pantograph_arm(p, level):
    """Single-arm pantograph, raised, its knee to the front."""
    foot = 0.478 if level == 0 else TOP
    pivot, knee, head = (0, 0.700, foot + 0.012), (0, 0.440, 0.628), (0, 0.640, 0.754)
    if level:
        wide = (0, 0.014, 0.018)[level]
        p.bar(pivot, knee, wide, "dark")
        p.bar(knee, head, wide, "dark")
        p.box(-0.13, 0.620, 0.13, 0.660, 0.752, 0.772, "chrome")
        if level == 1:
            p.box(-0.07, 0.52, 0.07, 0.78, 0.49, 0.515, "dark")
        return
    for side in (-1, 1):
        for y in (0.550, 0.760):
            post(p, (side * 0.062, y, WELL[3] - 0.002), (side * 0.062, y, foot - 0.003), 0.011, 6)
        p.bar((side * 0.062, 0.530, foot), (side * 0.062, 0.780, foot), 0.010, "dark")
        rod(p, (side * 0.026, knee[1], knee[2]), (side * 0.060, head[1], head[2]), 0.008, "buffer")  # upper arm
    for y in (0.550, 0.700, 0.760):
        rod(p, (-0.062, y, foot + 0.004), (0.062, y, foot + 0.004), 0.011, "dark")
    p.bar(pivot, knee, 0.016, "buffer", width_b=0.012)
    rod(p, (0.022, 0.665, foot + 0.004), (0.014, 0.428, 0.614), 0.007, "chrome")  # guide rod
    rod(p, (-0.030, knee[1], knee[2]), (0.030, knee[1], knee[2]), 0.012, "dark")
    rod(p, (-0.043, 0.540, 0.691), (0.043, 0.540, 0.691), 0.007, "buffer")
    turned(p, (0.026, 0.600, foot + 0.012), 1, -1, ((0.011, -0.085, "tank"), (0.011, 0, None)), 11, 6)  # raising cylinder
    rod(p, (-0.066, head[1], head[2]), (0.066, head[1], head[2]), 0.009, "dark")
    for way in (-1, 1):  # contact strips with their horns
        y = head[1] + way * 0.020
        p.box(-0.088, y - 0.005, 0.088, y + 0.005, 0.762, 0.773, "black", "chrome")
        for side in (-1, 1):
            rod(p, (side * 0.086, y, 0.768), (side * 0.132, y, 0.744), 0.008, "chrome")
    for side in (-1, 1):
        rod(p, (side * 0.066, head[1] - 0.026, 0.760), (side * 0.066, head[1] + 0.026, 0.760), 0.009, "dark")


def roof(p, level):
    """Pantograph in its trough, cable, fan housing and aerials."""
    pantograph_arm(p, level)
    if level == 0:
        trough(p)
    if level == 2:
        return
    half, y0, y1, z = 0.082, -0.300, 0.215, TOP + 0.010
    low = roof_at(half + 0.014) - 0.003
    if level == 0:  # smooth housing over the coolers
        foot, head = ((-half - 0.014, y0 - 0.050), (half + 0.014, y1 + 0.040)), ((-half, y0), (half, y1))
        ring = lambda c, h: [(c[0][0], c[0][1], h), (c[1][0], c[0][1], h), (c[1][0], c[1][1], h), (c[0][0], c[1][1], h)]
        a, b = ring(foot, low), ring(head, z)
        for i, strip in enumerate(("plain_fast", "vents", "plain_fast", "vents")):
            k = (i + 1) % 4
            p.panel([a[i], a[k], b[k], b[i]], strip)
        p.flat(-half, y0, half, y1, z, "plain_fast")
    else:
        p.box(-half, y0, half, y1, 0.485, z, "vents", "plain_fast")
    for k in range(4):
        roof_fan(p, 0, y0 + 0.065 + 0.1285 * k, z, 0.052, (10, 6)[level], 0.007, "dark")
    if level:
        return
    p.box(-0.050, 0.330, 0.050, 0.400, WELL[3] - 0.002, 0.484, "equip")  # main switch, arrester and cable
    for x in (-0.030, 0.030):
        post(p, (x, 0.365, 0.483), (x, 0.365, 0.520), 0.009, 6, cap="buffer")
    rod(p, (-0.030, 0.365, 0.520), (0.030, 0.365, 0.520), 0.007, "plain_red")
    rod(p, (0.030, 0.365, 0.520), (0.062, 0.535, 0.482), 0.007, "plain_red")
    for y in (0.800, 0.935):
        post(p, (-0.050, y, (WELL[3] if y < WELL[1] else roof_at(0.05)) - 0.003), (-0.050, y, 0.522), 0.009, 6, cap="buffer")
    for a, b in (((-0.062, 0.775, 0.482), (-0.050, 0.800, 0.520)), ((-0.050, 0.800, 0.520), (-0.050, 0.935, 0.520)), ((-0.050, 0.935, 0.520), (-0.030, 0.985, 0.496))):
        rod(p, a, b, 0.008, "plain_red")
    for y, long, wide, high in ((-0.420, 0.030, 0.014, 0.026), (0.925, 0.028, 0.022, 0.014)):  # aerial pods
        x = 0 if y < 0 else 0.045
        base, top = roof_at(x) - 0.003, roof_at(x) + high
        a = [(x + i * wide, y + j * long, base) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        b = [(x + i * wide * 0.45, y + j * long + 0.010, top) for i, j in ((-1, -0.3), (1, -0.3), (1, 0.55), (-1, 0.55))]
        for i in range(4):
            k = (i + 1) % 4
            p.panel([a[i], a[k], b[k], b[i]], "plain_fast")
        p.panel(b, "plain_fast")


# Tail and underframe

def tail(p, level):
    """Rubber gangway bellows, lamps, coupler and hoses."""
    uv = p.sheet.uv
    if level:
        p.box(-0.078, REAR - 0.002, 0.078, 1.0, 0.110, 0.435, "black", open_sides="f")
        return
    folds = ((REAR - 0.001, 0.076), (0.989, 0.086), (0.993, 0.077), (0.997, 0.087), (1.0, 0.082))
    shape = lambda y, w: [(w, y, 0.108), (w, y, 0.360 + w), (w - 0.020, y, 0.360 + w + 0.012), (0, y, 0.360 + w + 0.014)]
    for n, (a, b) in enumerate(zip(folds, folds[1:])):
        c, d = shape(*a), shape(*b)
        for i in range(3):
            both(p, [c[i], d[i], d[i + 1], c[i + 1]], [uv("black", s, (0.9, 0.3)[n % 2]) for s in (0, 0.01, 0.1, 0.11)])
    mouth = shape(1.0, 0.082)
    inner = [(0.060, 1.0, 0.108), (0.060, 1.0, 0.420), (0.050, 1.0, 0.430), (0, 1.0, 0.432)]
    for i in range(3):
        both(p, [mouth[i], inner[i], inner[i + 1], mouth[i + 1]], [uv("black", s, 0.2) for s in (0, 0.01, 0.1, 0.11)])
    door = [(x, 0.988, z) for x, _, z in inner]
    for i in range(3):
        both(p, [inner[i], door[i], door[i + 1], inner[i + 1]], [uv("black", s, 0.9) for s in (0, 0.01, 0.1, 0.11)])
    panel = [(-x, y, z) for x, y, z in door] + door[-2::-1]
    p.face(panel, [uv("ends", (2.5 - x / 0.060 * 0.12) / 16, 0.18 + 0.76 * (0.432 - z) / 0.324) for x, _, z in panel])
    for side in (-1, 1):
        for z, cell, r in ((0.175, 7, 0.014), (0.208, 6, 0.011)):
            turned(p, (side * 0.145, REAR, z), 1, 1, ((r * 1.15, -0.002, "chrome"), (r, 0.007, None)), cell, 8)
        for x in (0.098, 0.116):  # hoses
            rod(p, (side * x, REAR - 0.002, 0.108), (side * x, 0.996, 0.066), 0.007, "black")
    p.box(-0.022, REAR - 0.03, 0.022, 1.0, 0.066, 0.098, "buffer", open_sides="f")
    rod(p, (-0.120, 0.990, 0.120), (0.120, 0.990, 0.120), 0.009, "buffer")


def under(p, level):
    p.box(-0.160, -0.265, 0.160, 0.385, 0.036, 0.106, "dark")
    for y in BOGIES:
        bogie(p, level, y, (-0.120, 0.120), 0.055, 0.160 if level < 2 else 0.140, 0.100, sides=(12, 8, 6)[level])
        if level:
            continue
        for side in (-1, 1):  # yaw damper along the frame
            way = 1 if y < 0 else -1
            x = side * 0.172
            c = y - way * 0.015
            turned(p, (x, c, 0.066), 1, way, ((0.0085, -0.055, "tank"), (0.0085, 0, None)), 11, 6)
            rod(p, (x, c, 0.066), (x, c + way * 0.050, 0.066), 0.008, "chrome")


def build(sheet, level):
    """High-speed power car with a long nose."""
    p = docks.Part(sheet)
    shell(p, level)
    front(p, level)
    roof(p, level)
    tail(p, level)
    under(p, level)
    if level == 0:
        body_side(p)
    return p
