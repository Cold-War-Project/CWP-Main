"""The model truck_lorry, built by tools/3d/vehicles.py, which also paints its texture."""
from vehicles import *
from models.car_saloon import both, turned

FRONT, REAR, RADIUS = -0.52, 0.36, 0.088  # axles and wheels
RAIL = (0.125, 0.165)  # chassis frame, bottom and top
BED, SIDE, HEAD, TAIL = 0.190, 0.284, -0.155, 0.715  # floor and top edge of the drop sides, ends of the body
# Bonnet, front to back: y, half width, shoulder z, centre line z
BONNET = ((-0.702, 0.057, 0.262, 0.290), (-0.688, 0.066, 0.271, 0.301), (-0.600, 0.084, 0.279, 0.311), (-0.445, 0.112, 0.286, 0.317))
# Cab: rows of (z, plan from the middle of the front round to the middle of the back)
CAB = ((0.112, ((0, -0.462), (0.138, -0.440), (0.165, -0.405), (0.165, -0.245), (0.150, -0.228), (0, -0.228))),
       (0.312, ((0, -0.462), (0.138, -0.440), (0.165, -0.405), (0.165, -0.245), (0.150, -0.228), (0, -0.228))),
       (0.425, ((0, -0.442), (0.128, -0.421), (0.153, -0.389), (0.153, -0.245), (0.139, -0.230), (0, -0.230))),
       (0.447, ((0, -0.428), (0.112, -0.408), (0.134, -0.382), (0.134, -0.253), (0.122, -0.241), (0, -0.241))),
       (0.459, ((0, -0.395), (0.068, -0.385), (0.080, -0.365), (0.080, -0.275), (0.068, -0.265), (0, -0.265))))
WING = ((-0.684, 0.136), (-0.676, 0.178), (-0.644, 0.212), (-0.585, 0.231), (-0.520, 0.232), (-0.458, 0.212), (-0.414, 0.168), (-0.388, 0.112))
# Canvas over a hoop: x, z, how far both sag between the hoops, texture row
TILT = ((0.198, 0.268, 0, 0, 1), (0.202, 0.360, 0.006, 0, 0.62), (0.199, 0.450, 0.008, 0.003, 0.32),
        (0.170, 0.508, 0.006, 0.010, 0.20), (0.095, 0.541, 0.002, 0.014, 0.10), (0, 0.550, 0, 0.015, 0))
BAYS = 6


def skin(p, columns, strips, over=None, flip=False):
    """Skin on both sides of the centre line. columns run from the front round the right side to the back, each
    (s, [points from bottom to top]); strips: (name, row at the lower edge, row at the upper edge) for each step
    upwards; over = {interval: strips} for intervals that differ."""
    uv = p.sheet.uv
    for n, ((sb, b), (sa, a)) in enumerate(zip(columns, columns[1:])):
        for i, (name, low, high) in enumerate((over or {}).get(n, strips)):
            both(p, [b[i], a[i], a[i + 1], b[i + 1]], [uv(name, sb, low), uv(name, sa, low), uv(name, sa, high), uv(name, sb, high)], flip)


def lorry_wheel(p, centre, side, r, wide, sides, twin=False, axis=0):
    """Disc wheel; centre is the middle of its outer face, side (1 or -1) the way that faces. twin adds the
    second tyre behind it and dishes the outer one. axis 1 stands it across the vehicle, as a spare."""
    uv, cell = p.sheet.uv, 3 if twin else 2
    ring = [(r * math.sin(2 * math.pi * k / sides), -r * math.cos(2 * math.pi * k / sides)) for k in range(sides + 1)]
    for shift in (0, wide + 0.008) if twin else (0,):
        for (a, b), (c, d) in zip(ring, ring[1:]):
            points = []
            for v, z, out in ((a, b, -shift - wide), (c, d, -shift - wide), (c, d, -shift), (a, b, -shift)):
                x, y = (side * out, side * v) if axis == 0 else (-side * v, side * out)
                points.append((centre[0] + x, centre[1] + y, centre[2] + z))
            p.face(points, [uv("tyre", s, t) for s, t in ((0, 1), (0.02, 1), (0.02, 0), (0, 0))])
        if shift:
            place = list(centre)
            place[axis] -= side * shift
            turned(p, place, axis, side, ((r, 0, None),), cell, sides)
    dish = ((0.58, -0.003), (0.46, -0.018), (0.26, 0.002)) if twin else ((0.58, -0.004), (0.26, 0.007))
    turned(p, centre, axis, side, ((r, 0, None),) + (tuple((r * f, out, None) for f, out in dish) if sides > 9 else ()), cell, sides)


def leaf_spring(p, x, y, long, top, sag, leaves=3):
    """Leaf spring under a chassis rail: ends at height top, the middle lower by sag."""
    for k in range(leaves):
        half, z = long / 2 * (1 - 0.3 * k), top - sag - 0.007 * k
        for way in (-1, 1):
            p.bar((x, y, z), (x, y + way * half, z + sag * (1 - 0.3 * k)), 0.014, "buffer" if k % 2 else "dark", 0.007)


def chassis(p, y0, y1, x, members, z=RAIL):
    """Two rails with their outer faces at x, and cross members at the given places."""
    for side in (-1, 1):
        a, b = sorted((side * x, side * (x - 0.018)))
        p.box(a, y0, b, y1, *z, "dark")
    for y in members:
        p.bar((-x, y, sum(z) / 2), (x, y, sum(z) / 2), 0.022, "dark", (z[1] - z[0]) * 0.7)


def fuel_tank(p, x0, x1, y0, y1, z0, z1):
    """Tank along the frame with rounded edges, straps and a filler cap."""
    uv, c = p.sheet.uv, (z1 - z0) * 0.25
    ring = [(x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c), (x0 + c, z0)]
    row = lambda z: 1 - (z - z0) / (z1 - z0)
    for (a, b), (d, e) in zip(ring, ring[1:]):
        p.face([(a, y0, b), (a, y1, b), (d, y1, e), (d, y0, e)], [uv("tank", s, row(z)) for s, z in ((0, b), (0.13, b), (0.13, e), (0, e))])
    for y, points in ((y0, ring), (y1, ring[::-1])):
        p.face([(x, y, z) for x, z in points], [uv("discs", (11.5 + 0.8 * ((x - x0) / (x1 - x0) - 0.5)) / 32, 0.1 + 0.8 * row(z)) for x, z in points])
    p.box((x0 + x1) / 2 - 0.008, y0 + 0.025, (x0 + x1) / 2 + 0.008, y0 + 0.041, z1 - 0.002, z1 + 0.007, "chrome")


def lorry_cab(p, level, rows=CAB, colour="cab"):
    """Rounded cab with a split windscreen in a shallow V, side windows and doors. rows as in CAB."""
    np, uv, plain = kit.np, p.sheet.uv, "plain_" + colour
    around = ((0, 1, 2, 3, 4, 5), (0, 1, 2, 3, 5), (0, 2, 3, 5))[level]
    rows = rows if level == 0 else [row for i, row in enumerate(rows) if i != 3]
    s = (0.02, 0.06, 0.03, 0.95, 0.98, 1)
    door = [(colour, 0.89, 0.51), (colour, 0.30, 0)] + [(plain, 1, 0)] * (len(rows) - 3)
    skin(p, [(s[k], [(*plan[k], z) for z, plan in rows]) for k in around], [(plain, 1, 0)] * (len(rows) - 1), {around.index(2): door})
    z, plan = rows[-1]
    top = [plan[k] for k in around]
    top += [(-x, y) for x, y in top[-2:0:-1]]
    p.face([(x, y, z) for x, y in top], [uv(plain, 0.3 + x, 0.5 + y) for x, y in top])

    def pane(a, b, u0, u1, v0, v1, s0, s1):
        """Glass on the wall between the plan points a and b above the belt; u and v are shares of that field."""
        (z0, low), (z1, high) = rows[1], rows[2]
        corner = [np.array((*q, h)) for q, h in ((low[a], z0), (low[b], z0), (high[b], z1), (high[a], z1))]
        out = np.cross(corner[1] - corner[0], corner[3] - corner[0])
        out *= 0.004 / np.linalg.norm(out)
        spots = [(corner[0] * (1 - u) + corner[1] * u) * (1 - v) + (corner[3] * (1 - u) + corner[2] * u) * v + out
                 for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        both(p, spots, [uv("glass", *q) for q in ((s0, 1), (s1, 1), (s1, 0), (s0, 0))])
    pane(0, around[1], *((0.05, 0.95) if level < 2 else (0, 0.85)), 0.09, 0.92, *((0.47, 0.69) if level == 0 else (0.03, 0.22)))
    pane(2, 3, 0.13, 0.87, 0.08, 0.90, *((0.25, 0.47) if level < 2 else (0.03, 0.22)))


def front_wings(p, level, path=WING, inner=lambda y: 0.10, outer=0.199):
    """Pressed wings over the front wheels along path (y, z); inner(y) is where they meet the bonnet."""
    path = [path[i] for i in ((0, 1, 2, 3, 4, 5, 6, 7), (0, 2, 4, 5, 7), (0, 2, 5, 7))[level]]
    crown, under = [], []
    for n, (y, z) in enumerate(path):
        (a, b), (c, d) = path[max(n - 1, 0)], path[min(n + 1, len(path) - 1)]
        long = math.hypot(c - a, d - b)
        ring = ((outer, -0.020), (outer - 0.010, -0.002), (outer - 0.040, 0.007), (inner(y), 0.008))
        points = [(x, y - (d - b) / long * o, z + (c - a) / long * o) for x, o in (ring if level == 0 else ring[:1] + ring[2:])]
        crown.append((0.1 * n, points))
        under.append((0.05 * n, [points[0], (inner(y), *points[0][1:])]))
    skin(p, crown, [("plain_cab", 1, 0.5)] * (len(points) - 1))
    if level == 0:
        skin(p, under, [("dark", 0.2, 0.8)], flip=True)


def headlamp(p, x, y, z, r, sides):
    """Chrome bowl with a lens that faces the front."""
    turned(p, (x, y, z), 1, -1, ((r * 0.08, -r * 1.5, "chrome"), (r, -r * 0.35, "chrome"), (r * 0.88, 0.003, None)), 6, sides, 0.8)


def front_end(p, level):
    """Bonnet, radiator, lamps and bumper."""
    uv = p.sheet.uv
    columns = []
    for y, w, zs, top in [BONNET[i] for i in ((0, 1, 2, 3), (0, 1, 3), (0, 3))[level]]:
        ring = [(w, y, 0.14), (w, y, zs), (w * 0.86, y, zs + (top - zs) * 0.62), (w * 0.48, y, top - 0.003), (0, y, top)]
        columns.append((y + 1, ring if level < 2 else [ring[i] for i in (0, 1, 3, 4)]))
    skin(p, columns, [("plain_cab", 1, 0)] * (len(columns[0][1]) - 1))
    ring = columns[0][1]
    ring = ring + [(-x, y, z) for x, y, z in ring[-2::-1]]
    p.face(ring, [uv("plain_cab", 0.5 + x, 0.5) for x, _, _ in ring])
    # grille in a chrome shell
    half = [(0.048, 0.152), (0.056, 0.166), (0.056, 0.252), (0.044, 0.274), (0.018, 0.286)] if level == 0 else [(0.054, 0.152), (0.054, 0.254), (0.030, 0.280)]
    outer = half + [(-x, z) for x, z in half[::-1]]
    inner = [(x * 0.84, 0.219 + (z - 0.219) * 0.88) for x, z in outer]
    y = BONNET[0][0]
    p.face([(x, y - 0.007, z) for x, z in inner], [uv("grille", 0.2 + x * 0.42, 0.86 - 0.72 * (z - 0.160) / 0.117) for x, z in inner])
    if level < 2:
        for a, b, c, d in zip(outer, outer[1:] + outer[:1], inner[1:] + inner[:1], inner):
            p.face([(a[0], y + 0.002, a[1]), (b[0], y + 0.002, b[1]), (c[0], y - 0.010, c[1]), (d[0], y - 0.010, d[1])],
                   [uv("chrome", s, t) for s, t in ((0, 0.40), (0.02, 0.40), (0.02, 0.05), (0, 0.05))])
    p.box(-0.066, -0.693, 0.066, -0.60, 0.112, 0.150, "plain_cab", open_sides="b")
    path = (((0, -0.727), (0.120, -0.724), (0.176, -0.712), (0.200, -0.684)), ((0, -0.727), (0.150, -0.722), (0.200, -0.690)), ((0, -0.727), (0.200, -0.700)))[level]
    for (a, b), (c, d) in zip(path, path[1:]):  # bumper: face, upper edge and back
        both(p, [(a, b + 0.012, 0.100), (c, d + 0.012, 0.100), (c, d + 0.012, 0.138), (a, b + 0.012, 0.138)], [uv("dark", s, t) for s, t in ((a, 0.9), (c, 0.9), (c, 0.1), (a, 0.1))], True)
        for low, high, back, t0, t1 in ((0.100, 0.138, 0, 0.95, 0.05), (0.138, 0.138, 0.014, 0.3, 0.1)):
            both(p, [(a, b, low), (c, d, low), (c, d + back, high), (a, b + back, high)],
                 [uv("chrome", a, t0), uv("chrome", c, t0), uv("chrome", c, t1), uv("chrome", a, t1)])
    for side in (-1, 1):
        x = side * 0.112
        if level == 2:
            p.box(x - 0.025, -0.690, x + 0.025, -0.610, 0.190, 0.268, "plain_cab")
            p.panel([(x - 0.022, -0.694, 0.216), (x + 0.022, -0.694, 0.216), (x + 0.022, -0.694, 0.264), (x - 0.022, -0.694, 0.264)], "lamp")
        elif level == 1:
            headlamp(p, x, -0.676, 0.236, 0.031, 6)
        else:
            headlamp(p, x, -0.692, 0.246, 0.031, 10)
            p.bar((x, -0.655, 0.190), (x, -0.668, 0.224), 0.014, "dark")
            p.bar((side * 0.069, -0.720, 0.128), (side * 0.069, -0.690, 0.132), 0.018, "dark")
            turned(p, (side * 0.176, -0.648, 0.226), 1, -1, ((0.003, -0.020, "chrome"), (0.010, 0, None)), 6, 6, 0.8)  # side lamps


def cab_fittings(p):
    """Small parts of the cab that only the nearest level has."""
    uv = p.sheet.uv
    for (ya, _, _, a), (yb, _, _, b) in zip(BONNET[1:], BONNET[2:]):  # hinge along the bonnet
        both(p, [(0.004, ya, a - 0.001), (0.004, yb, b - 0.001), (0, yb, b + 0.005), (0, ya, a + 0.005)],
             [uv("chrome", s, t) for s, t in ((0, 0.4), (0.05, 0.4), (0.05, 0.05), (0, 0.05))])
    turned(p, (0, -0.694, 0.297), 1, -1, ((0.010, -0.010, "chrome"), (0.007, 0.004, None)), 8, 6)  # radiator cap
    wide = lambda y: 0.087 + 0.028 * (y + 0.600) / 0.155
    both(p, [(wide(y), y, z) for y, z in ((-0.590, 0.244), (-0.476, 0.244), (-0.476, 0.276), (-0.590, 0.274))],
         [uv("louvres", s, t) for s, t in ((0.002, 1), (0.124, 1), (0.124, 0), (0.002, 0))])
    lip = ((0, -0.462, 0.420), (0.130, -0.441, 0.420), (0.156, -0.400, 0.421))  # peak over the windscreen
    root = ((0, -0.440, 0.430), (0.126, -0.419, 0.430), (0.150, -0.388, 0.430))
    for a, b, c, d in zip(lip, lip[1:], root, root[1:]):
        both(p, [a, b, d, c], [uv("plain_cab", 0.1, t) for t in (0.8, 0.8, 0.2, 0.2)])
        both(p, [a, b, d, c], [uv("black", 0.1, 0.8)] * 4, True)
    for side in (-1, 1):
        inside = "l" if side > 0 else "r"
        p.bar((side * 0.052, -0.4465, 0.418), (side * 0.076, -0.4585, 0.348), 0.005, "black")  # wipers
        a, b = sorted((side * 0.160, side * 0.173))
        p.box(a, -0.282, b, -0.256, 0.283, 0.291, "chrome", open_sides=inside)  # door handles
        p.bar((side * 0.158, -0.408, 0.322), (side * 0.196, -0.424, 0.352), 0.006, "black")  # mirrors
        a, b = sorted((side * 0.184, side * 0.208))
        p.box(a, -0.431, b, -0.421, 0.342, 0.386, "black", open_sides="b")
        p.panel([(b, -0.421, 0.342), (a, -0.421, 0.342), (a, -0.421, 0.386), (b, -0.421, 0.386)], "chrome", rows=(0.05, 0.4))
    p.panel([(0.060, -0.224, 0.345), (-0.060, -0.224, 0.345), (-0.060, -0.225, 0.400), (0.060, -0.225, 0.400)], "glass")
    p.panel([(-0.036, -0.7285, 0.108), (0.036, -0.7285, 0.108), (0.036, -0.7285, 0.130), (-0.036, -0.7285, 0.130)], "plate")


def sack(p, x, y, z, wide, deep, high):
    """Full sack lying across the vehicle; z is its underside."""
    uv = p.sheet.uv
    ring = ((-0.5, -0.1), (-0.3, -0.45), (0.3, -0.45), (0.5, -0.1), (0.33, 0.35), (0, 0.5), (-0.33, 0.35))
    rows = [[(x + dx * wide, y + dy * deep * k, z + high * (0.5 + dz * k)) for dy, dz in ring] for dx, k in ((-0.5, 0.5), (-0.25, 1), (0.25, 1), (0.5, 0.5))]
    tex = [uv("plain_cream", 0.3, 0.5)]
    for a, b in zip(rows, rows[1:]):
        for i in range(2, 6):
            p.face([a[i], a[i + 1], b[i + 1], b[i]], tex * 4)
    p.face(rows[0][::-1], tex * 7)
    p.face(rows[-1], tex * 7)


def tilt(p, level):
    """Canvas on hoops; the laced curtain at the back is tied open below."""
    uv = p.sheet.uv
    ring = [TILT[i] for i in (range(6) if level < 2 else (0, 2, 3, 5))]
    steps = 2 * BAYS if level < 2 else 1
    y0, y1 = HEAD + 0.004, TAIL - 0.004
    columns = []
    for n in range(steps + 1):
        sag = n % 2 if level < 2 else 0
        columns.append((n / steps * BAYS / 12, [(x - dx * sag, y0 + (y1 - y0) * n / steps, z - dz * sag) for x, z, dx, dz, _ in ring]))
    skin(p, columns, [("tilt", a[4], b[4]) for a, b in zip(ring, ring[1:])])
    half = [(x, z) for x, z, *_ in ring]
    outline = half + [(-x, z) for x, z in half[-2::-1]]
    p.face([(x, y0, z) for x, z in outline], [uv("tilt", 0.0417 + 0.09 * x, 0.72 * (0.55 - z) / 0.282) for x, z in outline])
    cloth = lambda x, z: uv("ends", (3.5 - 2.35 * x) / 16, 0.05 + 0.60 * (0.55 - z) / 0.282)
    if level:
        p.face([(x, y1, z) for x, z in outline[::-1]], [cloth(x, z) for x, z in outline[::-1]])
        p.face([(0.150, y1 + 0.005, SIDE), (-0.100, y1 + 0.005, SIDE), (0, y1 + 0.005, 0.515)], [uv("black", s, 0.8) for s in (0.1, 0.2, 0.15)])  # opening
        return
    for way, knee, foot in ((1, 0.120, 0.150), (-1, 0.072, 0.100)):  # the two halves of the curtain
        low = [(foot, y1 + 0.004, 0.268), (0.198, y1, 0.268), (0.202, y1, 0.360), (knee, y1 + 0.012, 0.370)]
        high = [(knee, y1 + 0.012, 0.370), (0.202, y1, 0.360), (0.199, y1, 0.450), (0.170, y1, 0.508), (0.095, y1, 0.541), (0, y1, 0.550), (0, y1 + 0.003, 0.515)]
        for points in (low, high):
            points = [(way * x, y, z) for x, y, z in points][::-way]
            p.face(points, [cloth(x, z) for x, _, z in points])
        p.bar((way * (knee - 0.004), y1 + 0.013, 0.372), (way * 0.200, y1 + 0.003, 0.385), 0.007, "plain_cream")  # tie
    # inside: walls, dark depth and the load
    deep, room = y1 - 0.130, [(0.186, BED), (0.186, 0.440), (0.080, 0.520), (0, 0.524)]
    skin(p, [(0.35 + 0.01 * n, [(x, y, z) for x, z in room]) for n, y in enumerate((deep, y1))], [("tilt", 0.6, 0.4), ("black", 0.5, 0.8), ("black", 0.5, 0.8)], flip=True)
    room = room[::-1] + [(-x, z) for x, z in room[:-1]]
    p.face([(x, deep, z) for x, z in room], [uv("black", 0.3 + x, 0.8) for x, _ in room])
    for x0, x1, a, b, z0, z1 in ((-0.150, -0.030, 0.100, 0.020, BED, 0.300), (-0.130, -0.022, 0.095, 0.030, 0.300, 0.385), (-0.020, 0.052, 0.110, 0.015, BED, 0.330)):
        p.box(x0, y1 - a, x1, y1 - b, z0, z1, "planks", open_sides="f")
    for x, y, z in ((0.120, 0.055, 0.236), (0.120, 0.060, 0.285), (0.030, 0.062, 0.325)):
        sack(p, x, y1 - y, z, 0.125, 0.085, 0.054)


def body(p, level):
    """Wooden body with drop sides, stakes, chains and tailgate."""
    p.box(-0.198, HEAD, 0.198, TAIL, BED - 0.012, BED, "dark", "planks")
    p.panel([(-0.198, HEAD, BED - 0.012), (-0.198, TAIL, BED - 0.012), (0.198, TAIL, BED - 0.012), (0.198, HEAD, BED - 0.012)], "planks")
    if level:
        p.box(-0.195, HEAD + 0.001, 0.195, TAIL - 0.001, BED, SIDE, "planks")
        return
    y0, y1 = HEAD + 0.001, TAIL - 0.001
    for a, b in (((-0.195, y0), (0.195, y0)), ((0.195, y0), (0.195, y1)), ((-0.195, y1), (-0.195, y0))):
        p.wall_of(a, b, BED, SIDE, "planks")
    p.box(-0.195, y1 - 0.010, 0.195, y1, BED, SIDE, "planks", open_sides="lr")
    places = [HEAD + 0.008 + (TAIL - HEAD - 0.016) * k / 4 for k in range(5)]
    for side in (-1, 1):
        inside = "l" if side > 0 else "r"
        a, b = sorted((side * 0.193, side * 0.2035))
        for y in places[:4]:
            p.box(a, y - 0.007, b, y + 0.007, BED - 0.022, 0.272, "dark", open_sides=inside)  # stakes, then hinges
            for hinge in (0.055, 0.155):
                strap = [(side * 0.2005, y + hinge + way * side * 0.005, z) for way, z in ((-1, BED - 0.008), (1, BED - 0.008), (1, BED + 0.050), (-1, BED + 0.050))]
                p.panel(strap, "dark")
        a, b = sorted((side * 0.176, side * 0.200))
        p.box(a, y1 - 0.002, b, TAIL + 0.008, BED - 0.010, 0.300, "dark", open_sides="f")  # corner post
        p.bar((side * 0.186, TAIL + 0.010, 0.292), (side * 0.118, TAIL + 0.004, 0.236), 0.007, "buffer")  # tailgate chain
        p.box(side * 0.085 - 0.006, y1 - 0.001, side * 0.085 + 0.006, TAIL + 0.005, BED - 0.008, SIDE - 0.004, "dark", open_sides="f")
    for k in range(5):  # cross-bearers
        y = HEAD + 0.03 + k * 0.200
        p.bar((-0.188, y, 0.1715), (0.188, y, 0.1715), 0.020, "planks", 0.013, caps=True)


def under(p):
    """Frame, axles, springs, tank, exhaust, spare wheel and the tail."""
    chassis(p, -0.712, TAIL - 0.004, 0.078, (-0.66, 0.54))
    p.box(-0.150, TAIL - 0.012, 0.150, TAIL + 0.002, 0.128, 0.166, "dark")
    p.bar((-0.15, FRONT, RADIUS), (0.15, FRONT, RADIUS), 0.018, "dark")
    p.bar((-0.12, REAR, RADIUS), (0.12, REAR, RADIUS), 0.026, "dark")
    turned(p, (0, REAR + 0.030, RADIUS), 1, 1, ((0.034, -0.050, "dark"), (0.036, -0.020, "dark"), (0.018, 0, None)), 11, 6)
    for side in (-1, 1):
        leaf_spring(p, side * 0.092, REAR, 0.250, 0.140, 0.030, 2)
        a, b = sorted((side * 0.112, side * 0.200))
        p.box(a, REAR + 0.112, b, REAR + 0.118, 0.045, BED - 0.010, "flaps")
        a, b = sorted((side * 0.150, side * 0.199))
        p.box(a, -0.396, b, -0.222, 0.100, 0.114, "dark", "louvres")  # running board
        p.bar((side * 0.07, -0.30, 0.130), (side * 0.16, -0.30, 0.106), 0.014, "dark")
        turned(p, (side * 0.122, TAIL + 0.009, 0.148), 1, 1, ((0.017, -0.010, "chrome"), (0.017, 0, None)), 7, 8, 0.8)
    fuel_tank(p, 0.096, 0.182, -0.150, 0.030, 0.078, 0.160)
    p.box(-0.180, -0.150, -0.080, -0.040, 0.090, 0.160, "dark", "louvres", open_sides="r")  # battery box
    p.bar((-0.115, 0.000, 0.110), (-0.115, 0.150, 0.110), 0.036, "buffer", caps=True)  # silencer and tail pipe
    p.bar((-0.115, 0.150, 0.110), (-0.115, 0.225, 0.120), 0.014, "buffer")
    p.bar((-0.115, 0.222, 0.120), (-0.192, 0.240, 0.104), 0.014, "buffer", caps=True)
    lorry_wheel(p, (-0.045, -0.166, RAIL[1] + 0.080), 1, 0.082, 0.040, 10, axis=1)
    p.bar((-0.045, -0.212, 0.160), (-0.045, -0.212, 0.330), 0.014, "dark")
    p.box(-0.040, TAIL, 0.040, TAIL + 0.006, 0.134, 0.162, "black", open_sides="f")
    p.panel([(0.036, TAIL + 0.0095, 0.137), (-0.036, TAIL + 0.0095, 0.137), (-0.036, TAIL + 0.0095, 0.159), (0.036, TAIL + 0.0095, 0.159)], "plate")


def build(sheet, level):
    p = docks.Part(sheet)
    lorry_cab(p, level)
    front_end(p, level)
    front_wings(p, level, inner=lambda y: float(kit.np.interp(y, [b[0] for b in BONNET], [b[1] - 0.004 for b in BONNET])))
    body(p, level)
    tilt(p, level)
    sides = (14, 9, 6)[level]
    for side in (-1, 1):
        lorry_wheel(p, (side * 0.188, FRONT, RADIUS), side, RADIUS, 0.042, sides)
        lorry_wheel(p, (side * 0.199, REAR, RADIUS), side, RADIUS, 0.036 if level == 0 else 0.080, sides, level == 0)
    if level == 0:
        cab_fittings(p)
        under(p)
        return p
    p.box(-0.078, -0.70, 0.078, TAIL - 0.012, *RAIL, "dark")
    p.box(-0.150, TAIL - 0.012, 0.150, TAIL, 0.128, 0.168, "dark")
    if level == 1:
        p.box(-0.198, -0.396, 0.198, -0.222, 0.098, 0.114, "dark")
        p.box(0.09, -0.150, 0.182, 0.030, 0.078, 0.160, "tank")
        p.box(-0.182, -0.150, -0.09, 0.030, 0.090, 0.160, "dark")
    for side in (-1, 1):
        a, b = side * 0.122 + 0.018, side * 0.122 - 0.018
        p.panel([(a, TAIL + 0.004, 0.134), (b, TAIL + 0.004, 0.134), (b, TAIL + 0.004, 0.164), (a, TAIL + 0.004, 0.164)], "tail")
    return p
