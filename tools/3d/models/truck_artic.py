"""The model truck_artic, built by tools/3d/vehicles.py, which also paints its texture."""
from vehicles import *
from models.car_saloon import both, turned
from models.truck_lorry import chassis, fuel_tank, skin

RADIUS, STEER, DRIVE, TRAILER = 0.085, -0.915, -0.330, (0.520, 0.705, 0.890)  # wheels and axles
# Cab: rows of (z, plan from the front round the right side to the back); the front between them is flat
CAB = ((0.190, ((0.140, -1.120), (0.178, -1.104), (0.194, -1.066), (0.194, -0.826), (0.184, -0.814))),
       (0.342, ((0.140, -1.120), (0.178, -1.104), (0.194, -1.066), (0.194, -0.826), (0.184, -0.814))),
       (0.485, ((0.134, -1.096), (0.170, -1.081), (0.184, -1.048), (0.184, -0.828), (0.175, -0.817))),
       (0.522, ((0.127, -1.076), (0.159, -1.063), (0.172, -1.034), (0.172, -0.834), (0.164, -0.824))),
       (0.540, ((0.112, -1.044), (0.135, -1.034), (0.145, -1.012), (0.145, -0.852), (0.138, -0.842))))
BUMPER = ((0, -1.146), (0.150, -1.143), (0.186, -1.124), (0.200, -1.085), (0.200, -1.014))
SPOILER = ((-1.028, 0.552), (-0.985, 0.592), (-0.930, 0.630), (-0.865, 0.655), (-0.828, 0.660))  # y, z of the roof deflector
# Box body: plan of the wall and, further out, of the rails; heights of floor, lower rail, upper rail, edge, roof
WALL = ((0, -0.712), (0.180, -0.712), (0.200, -0.703), (0.207, -0.682), (0.207, 1.108))
RAILS = ((0, -0.720), (0.183, -0.720), (0.207, -0.709), (0.215, -0.682), (0.215, 1.112))
FLOOR, LOW, HIGH, EDGE, ROOF = 0.185, 0.225, 0.622, 0.655, 0.665
BACK, RATE = 1.112, 0.25 / 1.794  # rear end; share of the "cargo" strip for one unit of length: six bays


def mirrored(p, x0, x1, y0, y1, z0, z1, strip, top=None, skip=""):
    """Box on both sides of the vehicle; skip as open_sides, with i for the wall that faces the middle."""
    for side in (-1, 1):
        a, b = sorted((side * x0, side * x1))
        p.box(a, y0, b, y1, z0, z1, strip, top, open_sides=skip.replace("i", "l" if side > 0 else "r"))


def road_wheel(p, level, side, x, y, wide, cell, hub=()):
    """Wheel with a dished disc; x is the outer face. hub: more (share of the radius, distance outwards)."""
    r = RADIUS
    dish = tuple((r * f, out, None) for f, out in ((0.58, -0.014 if cell == 3 else -0.005),) + (hub if level == 0 else ())) if level < 2 else ()
    turned(p, (side * x, y, r), 0, side, ((r, -wide, "tyre"), (r, 0, None)) + dish, cell, (13, 10, 6)[level])


def pane(p, corners, strip, out, s0, s1, t0=0.0, t1=1.0, mirror=True):
    """Flat piece of a strip laid at a distance on the wall that the four corners (bottom left first) span."""
    np = kit.np
    c = [np.array(q, float) for q in corners]
    n = np.cross(c[1] - c[0], c[3] - c[0])
    c = [tuple(q + n * out / np.linalg.norm(n)) for q in c]
    tex = [p.sheet.uv(strip, *q) for q in ((s0, t1), (s1, t1), (s1, t0), (s0, t0))]
    both(p, c, tex) if mirror else p.face(c, tex)


def between(rows, a, b, u0, u1, v0, v1):
    """Corners of a field between the plan points a and b of the two rows; u and v are shares."""
    np = kit.np
    (z0, low), (z1, high) = rows
    spot = lambda q, z: np.array((*q, z), float)
    c = [spot(low[a], z0), spot(low[b], z0), spot(high[b], z1), spot(high[a], z1)]
    return [(c[0] * (1 - u) + c[1] * u) * (1 - v) + (c[3] * (1 - u) + c[2] * u) * v for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]


def cab(p, level):
    """Shell with its windows, bumper and wheel arches."""
    uv, plain = p.sheet.uv, "plain_cab"
    around = ((0, 1, 2, 3, 4), (0, 2, 3, 4), (0, 2, 3))[level]
    rows = CAB if level < 2 else [CAB[i] for i in (0, 1, 2, 4)]
    s = (0.02, 0.05, 0.03, 0.95, 0.98)
    for part, scale, over in ((rows[:3], 1, {around.index(2): [("cab", 0.89, 0.51), ("cab", 0.30, 0)]}), (rows[2:], 0.05, None)):
        skin(p, [(s[k] * scale, [(*plan[k], z) for z, plan in part]) for k in around], [(plain, 1, 0)] * (len(part) - 1), over)
    for k, way in ((0, 1), (around[-1], -1)):  # flat front and back
        for (z0, low), (z1, high) in zip(rows, rows[1:]):
            (a, b), (c, d) = low[k], high[k]
            p.face([(-way * a, b, z0), (way * a, b, z0), (way * c, d, z1), (-way * c, d, z1)], [uv(plain, *q) for q in ((0, 1), (0.1, 1), (0.1, 0), (0, 0))])
    z, plan = rows[-1]
    top = [plan[k] for k in around]
    top += [(-x, y) for x, y in top[::-1]]
    p.face([(x, y, z) for x, y in top], [uv(plain, 0.3 + x, 0.5 + y / 9) for x, y in top])
    # windscreen: rubber, then glass that runs round the corner
    glass = CAB[1:3]
    for strip, out, low, high, end in (("black", 0.003, 0.05, 0.98, 0.72), ("glass", 0.006, 0.11, 0.93, 0.62))[1 if level else 0:]:
        a, _, _, d = between(glass, 0, 1, 0, 1, low, high)
        t = (0.5, 0.6) if strip == "black" else (0, 1)
        pane(p, [(-a[0], *a[1:]), a, d, (-d[0], *d[1:])], strip, out, 0.006, 0.066, *t, mirror=False)
        if level == 0:
            pane(p, between(glass, 0, 1, 0, end, low, high), strip, out, 0.066, 0.076, *t)
    pane(p, between(glass, 2, 3, 0.10, 0.84, 0.08, 0.90), "glass", 0.004, *((0.25, 0.47) if level < 2 else (0.03, 0.22)))
    # bumper with a step
    path = [BUMPER[i] for i in ((0, 1, 2, 3, 4), (0, 1, 3, 4), (0, 1, 4))[level]]
    if level == 0:
        columns = [(0.1 * n, [(x, y, 0.066), (x, y, 0.146), (x * 0.97, y + 0.024 * (n < 3), 0.151), (x * 0.97, y + 0.024 * (n < 3), 0.191)]) for n, (x, y) in enumerate(path)]
        skin(p, columns, [("plain_fast", 1, 0), ("plain_fast", 0.5, 0.4), ("dark", 0.8, 0.2)])
    else:
        skin(p, [(0.1 * n, [(x, y, 0.066), (x, y, 0.146), (x * 0.97, y + 0.024 * (n < 2), 0.191)]) for n, (x, y) in enumerate(path)], [("plain_fast", 1, 0), ("dark", 0.8, 0.2)])
    x, y = path[-1]
    both(p, [(x, y, 0.066), (0.10, y, 0.066), (0.10, y, 0.191), (x, y, 0.191)], [uv("dark", *q) for q in ((0, 1), (0.05, 1), (0.05, 0), (0, 0))])
    lamps = ((0.082, 0.143, "headlamp", 0.06), (0.150, 0.170, "amber", 0.02))
    for x0, x1, strip, wide in lamps[:1] if level else lamps:
        front = lambda x: -1.1455 if x < 0.15 else -1.143 + (x - 0.15) * 0.53
        corners = [(x, front(x), z) for x, z in ((x0, 0.088), (x1, 0.088), (x1, 0.134), (x0, 0.134))]
        if level == 0:
            grown = [(x + dx, front(x + dx), z + dz) for (x, _, z), (dx, dz) in zip(corners, ((-0.004, -0.004), (0.004, -0.004), (0.004, 0.004), (-0.004, 0.004)))]
            pane(p, grown, "black", 0.003, 0, 0.05, 0.5, 0.7)
        pane(p, corners, strip, 0.0065 if level == 0 else 0.005, 0, wide)
    # grille
    for z0, z1 in ((0.206, 0.252), (0.262, 0.308)) if level == 0 else ((0.206, 0.308),):
        pane(p, [(-0.128, -1.120, z0), (0.128, -1.120, z0), (0.128, -1.120, z1), (-0.128, -1.120, z1)], "louvres", 0.004, 0.0045, 0.0605, mirror=False)
    if level < 2:  # wheel arch: a panel with a round cut, and the lining
        turns = [math.radians(a) for a in ((-172, -145, -118, -90, -62, -35, -8) if level == 0 else (-172, -130, -90, -50, -8))]
        arc = [(STEER + 0.100 * math.cos(a), 0.083 - 0.100 * math.sin(a)) for a in turns]
        for (a, b), (c, d) in zip(arc, arc[1:]):
            both(p, [(0.194, a, b), (0.194, c, d), (0.194, c, 0.190), (0.194, a, 0.190)], [uv(plain, *q) for q in ((0, 0.9), (0.03, 0.9), (0.03, 0.4), (0, 0.4))])
            if level == 0:
                both(p, [(0.194, a, b), (0.194, c, d), (0.120, c, d), (0.120, a, b)], [uv("dark", *q) for q in ((0, 0.9), (0.03, 0.9), (0.03, 0.4), (0, 0.4))], True)


def cab_fittings(p):
    """Mirrors, visor, wipers, handles, steps, roof deflector, lamps and horns of the nearest level."""
    uv = p.sheet.uv
    lip, root = ((0, -1.128, 0.466), (0.136, -1.126, 0.466), (0.180, -1.102, 0.466)), ((0, -1.090, 0.494), (0.131, -1.090, 0.494), (0.166, -1.076, 0.494))
    for a, b, c, d in zip(lip, lip[1:], root, root[1:]):  # sun visor
        for flip in (False, True):
            both(p, [a, b, d, c], [uv("black", 0.1, t) for t in (0.8, 0.8, 0.5, 0.5)], flip)
    for x in (-0.115, 0.025):  # wipers
        p.bar((x, -1.128, 0.350), (x + 0.082, -1.118, 0.408), 0.006, "black")
    for side in (-1, 1):
        p.bar((side * 0.182, -1.060, 0.462), (side * 0.206, -1.090, 0.470), 0.007, "black")  # mirror arms
        p.bar((side * 0.190, -1.066, 0.362), (side * 0.206, -1.090, 0.378), 0.007, "black")
        p.bar((side * 0.198, -0.838, 0.235), (side * 0.198, -0.838, 0.335), 0.007, "chrome")  # grab rails
        a, b = sorted((side * 0.192, side * 0.220))
        p.panel([(b, -1.084, 0.376), (a, -1.084, 0.376), (a, -1.084, 0.470), (b, -1.084, 0.470)], "chrome", rows=(0.05, 0.4))
        turned(p, (side * 0.130, -1.020, 0.556), 1, -1, ((0.005, -0.085, "chrome"), (0.006, -0.022, "chrome"), (0.015, 0, None)), 8, 6)  # horns
        p.bar((side * 0.130, -0.985, 0.538), (side * 0.130, -0.985, 0.552), 0.008, "dark")
    mirrored(p, 0.192, 0.220, -1.100, -1.084, 0.372, 0.474, "black", skip="b")
    mirrored(p, 0.192, 0.200, -0.892, -0.862, 0.300, 0.309, "chrome", skip="i")  # door handles
    for z in (0.082, 0.128):  # steps in the bumper's side
        both(p, [(0.2035, -1.078, z), (0.2035, -1.022, z), (0.2035, -1.022, z + 0.030), (0.2035, -1.078, z + 0.030)], [uv("black", *q) for q in ((0, 0.9), (0.05, 0.9), (0.05, 0.6), (0, 0.6))])
        mirrored(p, 0.198, 0.210, -1.078, -1.022, z - 0.004, z + 0.003, "chrome", skip="i")
    p.box(-0.044, -1.1485, 0.044, -1.1400, 0.090, 0.124, "black", open_sides="lrb")
    p.panel([(-0.040, -1.1520, 0.094), (0.040, -1.1520, 0.094), (0.040, -1.1520, 0.120), (-0.040, -1.1520, 0.120)], "plate")
    columns = []
    for n, (y, z) in enumerate(SPOILER):
        w = 0.098 + 0.006 * n
        columns.append((0.05 * n, [(w + 0.006, y, 0.537), (w, y, z - 0.012), (w - 0.022, y, z), (0, y, z + 0.003)]))
    skin(p, columns, [("plain_cab", 1, 0)] * 3)
    for (_, ring), way, strip in ((columns[0], 1, "plain_cab"), (columns[-1], -1, "black")):
        ring = [(way * x, y, z) for x, y, z in ring] + [(-way * x, y, z) for x, y, z in ring[-2::-1]]
        p.face(ring, [uv(strip, 0.2 + x, 0.8) for x, _, _ in ring])
    for x in (-0.070, -0.035, 0, 0.035, 0.070):  # marker lamps
        p.box(x - 0.009, -1.026, x + 0.009, -0.990, 0.566, 0.582, "amber", open_sides="b")


def tractor(p):
    """Frame and everything behind the cab."""
    p.box(-0.122, -1.030, 0.122, -0.812, 0.060, 0.188, "dark", open_sides="f")
    chassis(p, -0.815, -0.215, 0.075, (-0.60, -0.222), (0.110, 0.150))
    p.box(-0.180, -0.812, 0.180, -0.738, 0.146, 0.154, "dark", "louvres")  # catwalk
    p.box(-0.085, -0.450, 0.085, -0.290, 0.150, 0.182, "buffer")  # fifth wheel
    p.bar((-0.15, DRIVE, RADIUS), (0.15, DRIVE, RADIUS), 0.030, "dark")
    p.cylinder(0.160, -0.775, 0.100, 0.400, 0.022, 0.022, 8, "chrome", cap="dark")  # silencer and stack
    p.cylinder(0.160, -0.775, 0.398, 0.590, 0.011, 0.011, 6, "buffer")
    p.bar((0.160, -0.775, 0.588), (0.160, -0.750, 0.620), 0.019, "buffer", caps=True)
    p.bar((-0.160, -0.780, 0.150), (-0.160, -0.780, 0.480), 0.034, "black")  # air intake
    p.box(-0.186, -0.806, -0.132, -0.754, 0.478, 0.560, "vents", "dark")
    fuel_tank(p, 0.092, 0.190, -0.715, -0.450, 0.056, 0.146)
    fuel_tank(p, -0.190, -0.092, -0.630, -0.450, 0.056, 0.146)
    p.box(-0.186, -0.720, -0.092, -0.645, 0.066, 0.146, "equip", "dark", open_sides="r")  # batteries
    for x, strip in ((-0.030, "plain_red"), (0.030, "plain_blue"), (0.055, "black")):  # air and power lines
        spots = ((x, -0.812, 0.330), (x * 1.2, -0.768, 0.250), (x, -0.716, 0.300))
        for a, b in zip(spots, spots[1:]):
            p.bar(a, b, 0.008, strip)
    mirrored(p, 0.112, 0.205, DRIVE + 0.100, DRIVE + 0.106, 0.036, 0.165, "flaps", skip="i")
    for turn in (18, 48):  # quarter guards in front of the drive wheels
        a, b = (((DRIVE - 0.096 * math.cos(math.radians(t))), RADIUS + 0.096 * math.sin(math.radians(t))) for t in (turn, turn + 30))
        for flip in (False, True):
            both(p, [(0.112, *a), (0.205, *a), (0.205, *b), (0.112, *b)], [p.sheet.uv("dark", *q) for q in ((0, 0.8), (0.1, 0.8), (0.1, 0.2), (0, 0.2))], flip)


def box_body(p, level):
    """Trailer body with round front corners, rails, posts and a coloured band."""
    uv = p.sheet.uv
    if level == 2:
        p.box(-0.213, RAILS[0][1], 0.213, BACK, FLOOR, ROOF, "cargo", "roof", open_sides="b")
    else:
        pick = (0, 1, 2, 3, 4) if level == 0 else (0, 1, 3, 4)
        along = (-0.215, -0.030, -0.018, 0.0, 1.794)
        lower = lambda k, z: (*RAILS[k], z)
        edge = lambda k: (RAILS[k][0] * 0.955, RAILS[k][1] + 0.009 * (k < 4), ROOF)
        if level == 0:
            skin(p, [(along[k] * RATE, [lower(k, FLOOR), lower(k, LOW), (*WALL[k], LOW), (*WALL[k], HIGH)]) for k in pick],
                 [("cargo", 1, 0.875), ("cargo", 0.90, 0.875), ("cargo", 0.855, 0.10)])
            skin(p, [(along[k] * RATE, [lower(k, HIGH), lower(k, EDGE), edge(k)]) for k in pick], [("cargo", 0.075, 0.01), ("cargo", 0.05, 0.02)])
            for k in range(1, 6):  # posts
                mirrored(p, 0.206, 0.2142, WALL[3][1] + 0.299 * k - 0.008, WALL[3][1] + 0.299 * k + 0.008, LOW, HIGH, "plain_fast", skip="i")
        else:
            skin(p, [(along[k] * RATE, [lower(k, FLOOR), lower(k, EDGE), edge(k)]) for k in pick], [("cargo", 1, 0.02), ("cargo", 0.05, 0.02)])
        top = [edge(k) for k in pick]
        both(p, top + [(0, BACK, ROOF + 0.002)], [uv("roof", 0.02 + 0.078 * (y + 0.72), 0.5 + 0.45 * x / 0.206) for x, y, _ in top + [(0, BACK, 0)]])
    grow = (0.0038, 0.012, 0.005)[level]
    path = ((0.180, -0.712 - grow), (0.200 + grow * 0.7, -0.703 - grow * 0.7), (0.207 + grow, -0.682), (0.207 + grow, 1.106))
    path = path if level == 0 else [path[0], *path[2:]] if level == 1 else ((0.217, -0.700), (0.217, 1.106))
    for z0, z1 in ((0.375, 0.470), (0.345, 0.360))[:1 if level else 2]:
        skin(p, [(y / 2, [(x, y, z0), (x, y, z1)]) for x, y in path], [("plain_cab", 0.9, 0.1)])


def rear(p, level):
    """Doors, bumper and lamps."""
    uv, half, slope = p.sheet.uv, *((0.215, 0.955) if level < 2 else (0.213, 0.999))
    p.face([(half, BACK, FLOOR), (-half, BACK, FLOOR), (-half, BACK, EDGE), (-half * slope, BACK, ROOF), (half * slope, BACK, ROOF), (half, BACK, EDGE)],
           [uv("ends", (1.5 - 0.5 * x) / 16, t) for x, t in ((1, 0.99), (-1, 0.99), (-1, 0.03), (-slope, 0.01), (slope, 0.01), (1, 0.03))])
    p.box(-0.205, BACK - 0.050, 0.205, BACK + 0.004, 0.148, FLOOR + 0.001, "dark")
    for side in (-1, 1):
        for x0, x1, strip in ((0.150, 0.195, "tail"), (0.128, 0.147, "amber"))[:1 if level else 2]:
            a, b = sorted((side * x0, side * x1))
            p.panel([(b, BACK + 0.008, 0.153), (a, BACK + 0.008, 0.153), (a, BACK + 0.008, 0.180), (b, BACK + 0.008, 0.180)], strip)
    if level:
        return
    p.panel([(0.040, BACK + 0.008, 0.154), (-0.040, BACK + 0.008, 0.154), (-0.040, BACK + 0.008, 0.180), (0.040, BACK + 0.008, 0.180)], "plate")
    for x in (0.131, 0.049, -0.067, -0.149):  # locking bars and their handles
        p.bar((x, BACK + 0.007, 0.192), (x, BACK + 0.007, 0.650), 0.009, "chrome")
        p.box(x - 0.040, BACK + 0.006, x + 0.002, BACK + 0.016, 0.394, 0.404, "buffer", open_sides="f")
        for z in (0.215, 0.615):
            p.box(x - 0.010, BACK, x + 0.010, BACK + 0.0135, z, z + 0.014, "dark", open_sides="f")
    for z in (0.240, 0.360, 0.480, 0.590):
        mirrored(p, 0.182, 0.214, BACK - 0.001, BACK + 0.006, z, z + 0.014, "buffer", skip="fi")  # hinges
    p.box(-0.200, BACK - 0.024, 0.200, BACK - 0.004, 0.082, 0.106, "plain_fast")  # underrun bar
    for x in (-0.105, 0.105):
        p.bar((x, BACK - 0.014, 0.104), (x, BACK - 0.014, 0.150), 0.018, "dark")


def running_gear(p):
    """Trailer frame, axles, landing legs, spare wheel, side guards."""
    p.panel([(-0.206, -0.700, FLOOR + 0.002), (-0.206, BACK, FLOOR + 0.002), (0.206, BACK, FLOOR + 0.002), (0.206, -0.700, FLOOR + 0.002)], "dark")
    mirrored(p, 0.070, 0.095, -0.200, BACK - 0.040, 0.118, FLOOR, "dark")
    for y in TRAILER:
        p.bar((-0.15, y, RADIUS), (0.15, y, RADIUS), 0.026, "dark")
    mirrored(p, 0.118, 0.205, TRAILER[2] + 0.104, TRAILER[2] + 0.110, 0.036, FLOOR, "flaps", skip="i")
    p.bar((-0.150, -0.135, 0.130), (0.150, -0.135, 0.130), 0.014, "dark")
    p.cylinder(0.105, 0.080, 0.080, 0.118, 0.080, 0.080, 12, "tyre", 0.24)
    p.bar((0.105, 0.080, 0.074), (0.105, 0.080, FLOOR), 0.020, "dark", caps=True)
    p.box(-0.192, -0.030, -0.100, 0.150, 0.085, 0.170, "equip", "dark", open_sides="r")  # tool locker
    for side in (-1, 1):
        x = side * 0.165
        p.bar((x, -0.135, 0.050), (x, -0.135, FLOOR), 0.026, "buffer")  # landing legs
        p.bar((x, -0.135, 0.100), (x, -0.135, FLOOR), 0.034, "dark")
        p.box(x - 0.024, -0.160, x + 0.024, -0.110, 0.036, 0.052, "dark")
        for z in (0.080, 0.130):  # side guards
            p.bar((side * 0.205, -0.055, z), (side * 0.205, 0.415, z), 0.008, "plain_fast", 0.022, caps=True)
        for y in (-0.030, 0.180, 0.390):
            p.bar((side * 0.196, y, 0.068), (side * 0.196, y, FLOOR), 0.012, "dark")


def build(sheet, level):
    p = docks.Part(sheet)
    cab(p, level)
    box_body(p, level)
    rear(p, level)
    for side in (-1, 1):
        road_wheel(p, level, side, 0.190, STEER, 0.048, 2, ((0.26, 0.007),))
        road_wheel(p, level, side, 0.203, DRIVE, 0.036 if level == 0 else 0.080, 3)
        if level == 0:
            turned(p, (side * 0.159, DRIVE, RADIUS), 0, side, ((RADIUS, -0.036, "tyre"), (RADIUS, 0, None)), 3, 13)
        for y in TRAILER:
            road_wheel(p, level, side, 0.203, y, 0.060, 3)
    if level == 0:
        cab_fittings(p)
        tractor(p)
        running_gear(p)
        p.box(-0.118, -0.758, 0.118, -0.711, 0.430, 0.630, "equip", open_sides="b")  # cooling unit
        p.panel([(-0.105, -0.762, 0.450), (0.105, -0.762, 0.450), (0.105, -0.762, 0.560), (-0.105, -0.762, 0.560)], "vents")
        return p
    # deflector, frame and boxes between the axles as plain blocks
    uv = p.sheet.uv
    (y0, z0), (ym, zm), (y1, z1) = SPOILER[0], SPOILER[2], SPOILER[4]
    ridge = [(y0, 0.538), (ym, zm), (y1, z1)]
    for (a, b), (c, d) in zip(ridge, ridge[1:]):
        p.face([(-0.110, a, b), (0.110, a, b), (0.110, c, d), (-0.110, c, d)], [uv("plain_cab", *q) for q in ((0, 1), (0.1, 1), (0.1, 0), (0, 0))])
    both(p, [(0.110, y0, 0.538), (0.110, y1, 0.538), (0.110, y1, z1), (0.110, ym, zm)], [uv("plain_cab", 0.1, 0.5)] * 4)
    p.face([(0.110, y1, 0.538), (-0.110, y1, 0.538), (-0.110, y1, z1), (0.110, y1, z1)], [uv("black", 0.1, 0.8)] * 4)
    p.box(-0.110, -1.020, 0.110, BACK - 0.050, 0.075 if level == 2 else 0.100, 0.184, "dark", open_sides="f")
    if level == 1:
        mirrored(p, 0.090, 0.190, -0.715, -0.450, 0.056, 0.146, "tank", skip="i")
        mirrored(p, 0.108, 0.208, -0.055, 0.415, 0.070, 0.140, "plain_fast", skip="i")
        mirrored(p, 0.150, 0.182, -0.150, -0.118, 0.036, FLOOR, "dark", skip="i")
        mirrored(p, 0.150, 0.219, -1.100, -1.080, 0.372, 0.474, "black", skip="i")
        p.box(0.140, -0.795, 0.180, -0.755, 0.100, 0.590, "buffer")
        p.box(-0.180, -0.795, -0.140, -0.755, 0.150, 0.560, "black")
        p.box(-0.118, -0.758, 0.118, -0.719, 0.430, 0.630, "equip", open_sides="b")
    return p
