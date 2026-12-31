"""The models tractor (red with straw bales, blue with sacks, churns and crates), built by tools/3d/road_vehicles.py."""
from road_vehicles import *
from models.car_saloon import both
from models.truck_lorry import headlamp

REAR, BIG = -0.285, 0.150  # rear axle and radius of its wheels
FRONT, SMALL = -0.690, 0.080
# Bonnet, front to back: y, half width, shoulder z, centre line z
BONNET = ((-0.782, 0.052, 0.250, 0.268), (-0.768, 0.062, 0.264, 0.284), (-0.600, 0.066, 0.272, 0.294), (-0.425, 0.070, 0.278, 0.300))
SILL = 0.168  # lower edge of the bonnet
# Trailer: half width, ends, floor, top edge of the sides, axle and radius of the wheels
BODY, HEAD, TAIL, FLOOR, EDGE, AXLE, WHEEL = 0.168, 0.085, 0.790, 0.130, 0.198, 0.470, 0.084


def bonnet(p, colour, level):
    uv, coat = p.sheet.uv, "coat_" + colour
    columns = []
    for y, w, side, top in [BONNET[i] for i in ((0, 1, 2, 3), (0, 1, 3), (0, 3))[level]]:
        ring = [(w * 0.97, y, SILL), (w, y, side), (w * 0.72, y, side + (top - side) * 0.75), (0, y, top)]
        columns.append((0.125 * (y - BONNET[0][0]) / (BONNET[-1][0] - BONNET[0][0]), ring if level == 0 else [ring[0], ring[1], ring[3]]))
    skin(p, columns, [(coat, 1, 0.10), (coat, 0.10, 0.02), (coat, 0.02, 0)] if level == 0 else [(coat, 1, 0.10), (coat, 0.10, 0)])
    ring = columns[0][1]
    ring = ring + [(-x, y, z) for x, y, z in ring[-2::-1]]
    cell, low, high, wide = ("red", "blue").index(colour), SILL, BONNET[0][3], BONNET[0][1]
    p.face(ring, [uv("front", (cell + 0.5 + 0.47 * x / wide) / 16, 1 - (z - low) / (high - low)) for x, _, z in ring])
    if colour == "blue":  # the cab hides the rest
        return
    y = BONNET[-1][0]
    picture(p, [(0.070, y, 0.190), (-0.070, y, 0.190), (-0.070, y, 0.288), (0.070, y, 0.288)], 2)
    if level < 2:
        p.face([(x, y, z) for x, z in ((0.070, 0.278), (0.070, 0.288), (0, 0.300), (-0.070, 0.288), (-0.070, 0.278))], [uv("black", s, 0.5) for s in (0, 0.02, 0.05, 0.08, 0.1)])


def drive(p, colour, level):
    """Engine, gearbox, axles, hitch and what stands under the driver's feet."""
    uv = p.sheet.uv
    y0, y1 = -0.745, -0.180
    low, half = 0.092, 0.040
    for side in (1, -1):
        x = side * half
        ring = [(x, y0, low), (x, y1, low), (x, y1, SILL + 0.012), (x, y0, SILL + 0.012)][::side]
        p.face(ring, [uv("engine", 0.25 * (y - y0) / (y1 - y0), 1 - (z - low) / (SILL + 0.012 - low)) for _, y, z in ring])
    p.wall_of((-half, y0), (half, y0), low, SILL, "steel")
    if level == 2:
        if colour == "red":
            return p.box(-0.094, -0.375, 0.094, y1, 0.082, 0.200, "steel")
        for a, b in (((0.094, -0.375), (0.094, y1)), ((0.094, y1), (-0.094, y1)), ((-0.094, y1), (-0.094, -0.375))):  # the cab covers it
            p.wall_of(a, b, 0.082, 0.200, "steel")
        return
    picture(p, [(0.056, y1, 0.082), (-0.056, y1, 0.082), (-0.056, y1, 0.200), (0.056, y1, 0.200)], 4)
    p.box(-0.056, -0.375, 0.056, y1, 0.082, 0.200, "steel", open_sides="b")
    p.bar((-0.125, REAR, BIG), (0.125, REAR, BIG), 0.044, "steel")
    p.bar((-0.118, FRONT, SMALL + 0.012), (0.118, FRONT, SMALL + 0.012), 0.020, "steel")
    if colour == "red":
        p.box(-0.105, -0.440, 0.105, -0.330, 0.150, 0.158, "steel", "louvres")  # footboards


def mudguards(p, colour, level):
    """Shell mudguards over the rear wheels: crown, lip, and the wall towards the driver."""
    uv, coat = p.sheet.uv, "coat_" + colour
    # Few corners cut inwards between them; far away they match the corners of the wheel, which would stick out.
    r, angles = BIG + (0.016 if level < 2 else 0.005), ((186, 152, 120, 88, 56, 22), (178, 137, 96, 55, 13), (167, 116, 64, 13))[level]
    path = [(REAR + r * math.cos(math.radians(a)), BIG + r * math.sin(math.radians(a))) for a in angles]
    inner, outer = 0.094, 0.186
    for n, ((ya, za), (yb, zb)) in enumerate(zip(path, path[1:])):
        s0, s1 = 0.3 + 0.03 * n, 0.33 + 0.03 * n
        both(p, [(outer, ya, za), (outer, yb, zb), (inner, yb, zb), (inner, ya, za)], [uv(coat, *q) for q in ((s0, 0.9), (s1, 0.9), (s1, 0.05), (s0, 0.05))])
        if level == 0:
            lip = [(outer, y, z) for y, z in ((ya, za), (yb, zb))]
            drop = [(outer, REAR + (y - REAR) * 0.93, BIG + (z - BIG) * 0.93) for _, y, z in lip]
            both(p, [drop[0], drop[1], lip[1], lip[0]], [uv(coat, *q) for q in ((s0, 1), (s1, 1), (s1, 0.9), (s0, 0.9))])
            both(p, [drop[0], drop[1], lip[1], lip[0]], [uv("black", s0, 0.6)] * 4, True)
        if level < 2:
            under = [(REAR + (y - REAR) * 0.996, BIG + (z - BIG) * 0.996) for y, z in ((ya, za), (yb, zb))]
            both(p, [(outer, *under[0]), (outer, *under[1]), (inner, *under[1]), (inner, *under[0])], [uv("dark", s, t) for s, t in ((s0, 0.8), (s1, 0.8), (s1, 0.3), (s0, 0.3))], True)
    wall = [(inner, y, z) for y, z in path]
    look = [uv(coat, 0.45 + 0.3 * y, 0.88 - 2.4 * (z - 0.1)) for _, y, z in wall]
    if colour == "red":  # hidden by the cab on the other
        both(p, wall, look)
    if colour == "blue" or level < 2:
        both(p, wall, look, True)


def cockpit(p, colour, level):
    """Seat, steering wheel, levers."""
    if level == 2:
        return p.box(-0.045, -0.255, 0.045, -0.190, 0.190, 0.285, "seat")
    p.box(-0.046, -0.285, 0.046, -0.205, 0.215, 0.238, "seat", open_sides="b")
    picture(p, [(-0.046, -0.285, 0.2385), (0.046, -0.285, 0.2385), (0.046, -0.215, 0.2385), (-0.046, -0.215, 0.2385)], 3)
    p.box(-0.046, -0.215, 0.046, -0.200, 0.215, 0.300, "seat")
    centre, r, n = (0, -0.372, 0.312), 0.040, (8, 4)[level]
    lean = lambda k, q: (centre[0] + q * math.sin(2 * math.pi * k / n), centre[1] + q * 0.85 * math.cos(2 * math.pi * k / n), centre[2] - q * 0.5 * math.cos(2 * math.pi * k / n))
    for k in range(n):  # rim of the steering wheel, from both sides
        ring = [lean(k, r), lean(k, r * 0.74), lean(k + 1, r * 0.74), lean(k + 1, r)]
        for way in (1, -1):
            p.face(ring[::way], [p.sheet.uv("black", 0.1, 0.3)] * 4)
    p.bar((0, -0.425, 0.235), centre, 0.010, "black")
    if level == 0:
        p.bar((0, centre[1], centre[2] - 0.001), lean(0, r * 0.8), 0.007, "black")
        for turn in (n / 3, 2 * n / 3):
            p.bar(centre, lean(turn, r * 0.8), 0.006, "black", 0.003)
        for x, y in ((0.030, -0.330), (-0.022, -0.345)):
            p.bar((x, y, 0.195), (x, y - 0.012, 0.262), 0.006, "chrome")


def roll_bar(p, colour, level):
    thick, top = 0.013, 0.470
    if level == 2:  # flat, seen from both sides
        for ring in (((-0.092, 0.2), (-0.072, 0.2), (-0.072, top - 0.02), (-0.092, top - 0.02)), ((0.072, 0.2), (0.092, 0.2), (0.092, top - 0.02), (0.072, top - 0.02)), ((-0.092, top - 0.02), (0.092, top - 0.02), (0.092, top), (-0.092, top))):
            for way in (1, -1):
                p.panel([(way * x, -0.182 - 0.001 * way, z) for x, z in ring], "plain_" + colour)
        return
    for side in (-1, 1):
        p.bar((side * 0.088, -0.182, 0.200), (side * 0.082, -0.182, top), thick, "plain_" + colour)
        if level == 0:
            p.bar((side * 0.086, -0.186, 0.360), (side * 0.088, -0.120, 0.225), 0.009, "plain_" + colour)
    p.bar((-0.090, -0.182, top), (0.090, -0.182, top), thick * 1.2, "plain_" + colour, caps=True)


def cab(p, colour, level):
    """Simple sheet cab: windows all round and a pale roof."""
    uv, coat = p.sheet.uv, "coat_" + colour
    y0, y1, low, belt, top = -0.428, -0.160, 0.200, 0.282, 0.440
    plan = [(0, y0), (0.076, y0), (0.092, y0 + 0.020), (0.092, y1), (0, y1)] if level == 0 else [(0, y0), (0.092, y0), (0.092, y1), (0, y1)]
    rows = [(low, 1.0), (belt, 1.0), (top, 0.93)]
    middle = (y0 + y1) / 2
    columns = [(0.4 + 0.03 * k, [(x * f, middle + (y - middle) * f, z) for z, f in rows]) for k, (x, y) in enumerate(plan)]
    skin(p, columns, [(coat, 0.9, 0.1), ("plain_" + colour, 1, 0) if level < 2 else ("glass", 1, 0)])

    def pane(a, b, s0, s1, u0=0.08, u1=0.92, v0=0.04, v1=0.94):
        q = [np.array(columns[i][1][j]) for i, j in ((a, 1), (b, 1), (b, 2), (a, 2))]
        out = np.cross(q[1] - q[0], q[3] - q[0])
        out *= 0.003 / np.linalg.norm(out)
        spots = [(q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[3] * (1 - u) + q[2] * u) * v + out for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        both(p, [tuple(c) for c in spots], [uv("glass", *c) for c in ((s0, 1), (s1, 1), (s1, 0), (s0, 0))])
    if level == 2:
        return p.box(-0.102, y0 - 0.022, 0.102, y1 + 0.018, top, top + 0.018, "plain_cream")
    pane(0, 1, 0.48, 0.67, 0.03, 0.92)
    side = len(plan) - 3
    if level == 0:
        pane(side, side + 1, 0.26, 0.36, 0.06, 0.50)
        pane(side, side + 1, 0.36, 0.45, 0.56, 0.95)
    else:
        pane(side, side + 1, 0.26, 0.45)
    pane(side + 1, side + 2, 0.71, 0.89, 0.10, 0.95)
    roof = "plain_cream"
    a, b, c, d = -0.102, y0 - 0.022, 0.102, y1 + 0.018
    p.panel([(a, b, top), (a, d, top), (c, d, top), (c, b, top)], roof)
    for k, (q, r) in enumerate(zip(((a, b), (c, b), (c, d), (a, d)), ((c, b), (c, d), (a, d), (a, b)))):  # domed: edge, then a slope
        p.wall_of(q, r, top, top + 0.012, roof)
        f, m = 0.80, (b + d) / 2
        p.panel([(*q, top + 0.012), (*r, top + 0.012), (r[0] * f, m + (r[1] - m) * f, top + 0.030), (q[0] * f, m + (q[1] - m) * f, top + 0.030)], roof)
    p.flat(a * 0.80, m + (b - m) * 0.80, c * 0.80, m + (d - m) * 0.80, top + 0.030, roof)
    if level == 0:
        for side in (-1, 1):
            u, v = sorted((side * 0.090, side * 0.134))
            p.box(u, y0 - 0.008, v, y0 - 0.001, 0.345, 0.388, "black", open_sides="l" if side > 0 else "r")
        p.bar((0.010, y0 - 0.002, 0.425), (0.046, y0 - 0.006, 0.330), 0.005, "black")


def tractor(p, colour, level):
    bonnet(p, colour, level)
    drive(p, colour, level)
    mudguards(p, colour, level)
    k = 2 * ("red", "blue").index(colour)
    for side in (-1, 1):
        tractor_wheel(p, side * 0.184, REAR, BIG, 0.074, k, (16, 14, 7)[level], dish=((0.62, 0), (0.50, -0.020), (0.22, -0.006)) if level == 0 else (), covered=0.42)
        tractor_wheel(p, side * 0.150, FRONT, SMALL, 0.040, k + 1, (11, 8, 5)[level], "tyre", ((0.50, -0.008),) if level == 0 else (), inside=level < 2 or colour == "red")
    if colour == "red":
        cockpit(p, colour, level)
        roll_bar(p, colour, level)
    else:
        cab(p, colour, level)
    if level == 2:
        return
    p.bar((0.040, -0.640, 0.285), (0.040, -0.640, 0.420), 0.014 if level else 0.010, "black")  # exhaust
    p.box(-0.046, -0.806, 0.046, -0.745, 0.118, SILL + 0.002, "plain_" + colour)  # front casting with weights
    for side in (-1, 1):
        if level:
            p.box(side * 0.078 - 0.016, -0.766, side * 0.078 + 0.016, -0.740, 0.230, 0.262, "lamp")
        else:
            headlamp(p, side * 0.080, -0.752, 0.246, 0.017, 7)
    if level:
        return
    p.bar((0.040, -0.640, 0.330), (0.040, -0.640, 0.385), 0.020, "steel", caps=True)
    p.bar((-0.036, -0.560, 0.288), (-0.036, -0.560, 0.340), 0.012, "black")
    p.bar((-0.036, -0.560, 0.340), (-0.036, -0.560, 0.352), 0.022, "black", caps=True)  # air cleaner
    p.bar((0.050, -0.395, 0.110), (0.115, FRONT + 0.020, SMALL + 0.014), 0.009, "steel")  # drag link
    for x in (-0.030, 0, 0.030):
        p.box(x - 0.012, -0.818, x + 0.012, -0.806, 0.112, 0.158, "steel", open_sides="b")
    for side in (-1, 1):  # lower arms of the hitch, tail lamps
        p.bar((side * 0.045, -0.190, 0.115), (side * 0.060, -0.085, 0.100), 0.011, "steel")
        x = side * 0.140
        y, z = REAR + 0.166 * math.cos(math.radians(40)), BIG + 0.166 * math.sin(math.radians(40))
        p.box(x - 0.012, y, x + 0.012, y + 0.014, z - 0.004, z + 0.014, "tail")


def trailer(p, load, level):
    """Two-wheeled trailer with drop sides and a drawbar in the shape of an A."""
    tray(p, -BODY, HEAD, BODY, TAIL, FLOOR, EDGE, "body", level, tail=5, boards="planks" if level < 2 else load, full=load == "bales")
    if level == 2:
        p.panel([(-0.012, -0.170, 0.115), (0.012, -0.170, 0.115), (0.012, HEAD, 0.128), (-0.012, HEAD, 0.128)], "steel")
    else:
        for side in (-1, 1):
            p.bar((side * 0.004, -0.120, 0.106), (side * 0.100, HEAD + 0.010, 0.120), 0.014, "steel")
        p.bar((0, -0.180, 0.104), (0, -0.095, 0.106), 0.018, "steel", caps=level == 0)
        p.bar((-0.170, AXLE, WHEEL), (0.170, AXLE, WHEEL), 0.024, "dark")
    for side in (-1, 1):
        tractor_wheel(p, side * 0.222, AXLE, WHEEL, 0.046, 4, (12, 8, 5)[level], "tyre", ((0.50, -0.010),) if level == 0 else (), inside=level < 2)
    if level:
        return
    p.bar((0, -0.020, 0.040), (0, -0.020, 0.150), 0.011, "steel")  # prop
    p.box(-0.016, -0.036, 0.016, -0.004, 0.034, 0.040, "steel")
    for side in (-1, 1):
        for y in (HEAD + 0.004, TAIL - 0.012):
            a, b = sorted((side * (BODY - 0.004), side * (BODY + 0.006)))
            p.box(a, y, b, y + 0.010, FLOOR - 0.010, EDGE + 0.010, "dark", open_sides="l" if side > 0 else "r")
        x = side * 0.130
        p.box(x - 0.014, TAIL, x + 0.014, TAIL + 0.008, FLOOR - 0.026, FLOOR - 0.006, "tail", open_sides="f")


def straw(p, level):
    """Bales stacked in bond, roped down. The lowest layer lies out of sight behind the sides."""
    y0, y1, high = HEAD + 0.012, TAIL - 0.012, 0.066
    z = EDGE - 0.004
    if level == 2:
        bales(p, -0.162, y0, 0.162, y1, z, z + 2 * high, 2, 7, tops=2)
        return bales(p, -0.085, y0 + 0.09, 0.085, y1 - 0.09, z + 2 * high, z + 3 * high, 1, 5, shift=2, tops=2)
    if level == 1:
        bales(p, -0.166, y0 - 0.004, 0.162, y1 + 0.004, z, z + high, 4, 4, False, 1)
        bales(p, -0.158, y0 + 0.004, 0.164, y1 - 0.010, z + high, z + 2 * high, 2, 7, shift=2)
        return bales(p, -0.088, y0 + 0.085, 0.082, y1 - 0.100, z + 2 * high, z + 3 * high, 1, 5, shift=3)
    third = (y1 - y0) / 3
    for k, (a, b) in enumerate(((-0.168, 0.158), (-0.160, 0.166), (-0.166, 0.160))):  # lengthwise
        bales(p, a, y0 + third * k + 0.002, b, y0 + third * (k + 1) - 0.003, z, z + high - 0.002 * (k % 2), 4, 1, False, k + 1)
    for k, (a, b) in enumerate(((-0.156, 0.002), (0.005, 0.164))):  # across, in two halves
        bales(p, a, y0 + 0.006 * k, b, y1 - 0.012 + 0.010 * k, z + high, z + 2 * high + 0.003 * k, 1, 7, shift=k + 2)
    z += 2 * high
    for k, (y, x, turn) in enumerate(((0.120, -0.006, 2), (0.225, 0.008, -3), (0.322, -0.004, 1), (0.440, 0.004, 4), (0.545, -0.010, -2))):
        p.at(x, y0 + y, 0, turn)
        bales(p, -0.084, -0.047, 0.084, 0.047, z + 0.001, z + high, 1, 1, shift=k)
    p.at()
    for y in (y0 + 0.225, y0 + 0.440):  # ropes
        path = ((0.176, EDGE - 0.030), (0.172, z + 0.001), (0.092, z + high + 0.004))
        for side in (-1, 1):
            for (a, b), (c, d) in zip(path, path[1:]):
                p.bar((side * a, y, b), (side * c, y, d), 0.005, "rope")
        p.bar((-0.092, y, z + high + 0.004), (0.092, y, z + high + 0.004), 0.005, "rope")


def goods(p, level):
    """Sacks in front, crates in the middle, milk churns at the tail. The lowest layer shows only from above."""
    z = FLOOR + 0.004
    if level == 2:
        p.box(-0.140, HEAD + 0.02, 0.140, 0.345, EDGE - 0.004, z + 0.112, "sacks", open_sides="b")
        p.box(-0.146, 0.345, 0.146, 0.550, EDGE - 0.004, z + 0.110, "planks", open_sides="f")
        picture(p, [(-0.146, 0.345, z + 0.112), (0.146, 0.345, z + 0.112), (0.146, 0.550, z + 0.112), (-0.146, 0.550, z + 0.112)], 7)
        return p.box(-0.120, 0.549, 0.120, 0.640, EDGE - 0.004, z + 0.120, "churn", open_sides="f")
    p.flat(-0.158, HEAD + 0.012, 0.158, 0.345, z + 0.050, "sacks")
    layers = ((0.044, ((-0.078, 0), (-0.076, 0.082), (-0.080, 0.166), (0.078, 0.004), (0.080, 0.086), (0.076, 0.170))), (0.094, ((-0.072, 0.040), (0.074, 0.050), (0.002, 0.128))))
    for up, places in layers if level == 0 else ((0.040, ((-0.078, 0.010), (-0.078, 0.130), (0.078, 0.020), (0.078, 0.140))),):
        for n, (x, y) in enumerate(places):
            p.at(x, HEAD + 0.056 + y, z + up, 180 * (x > 0) + (-6, 5, 9)[n % 3])
            jute_sack(p, 0, 0, 0, 0.152, 0.088 if level == 0 else 0.120, 0.062 if level == 0 else 0.085, n, level == 0)
    p.at()
    for x, y, top in ((-0.078, 0.402, 7), (0.078, 0.402, 8), (-0.078, 0.504, 8), (0.078, 0.504, 10)):
        picture(p, [(x - 0.074, y - 0.049, z + 0.058), (x + 0.074, y - 0.049, z + 0.058), (x + 0.074, y + 0.049, z + 0.058), (x - 0.074, y + 0.049, z + 0.058)], top)
    for x, y, top in ((-0.076, 0.404, 7), (0.074, 0.500, 7), (0.076, 0.402, 10))[:3 - level]:
        crate(p, x - 0.072, y - 0.047, x + 0.072, y + 0.047, z + 0.058, z + 0.122, top)
    for x, y in ((-0.115, 0.612), (-0.032, 0.606), (0.062, 0.616), (-0.090, 0.706), (0.004, 0.700), (0.104, 0.708)) if level == 0 else ((-0.108, 0.620), (-0.030, 0.705), (0.034, 0.615), (0.108, 0.700)):
        milk_churn(p, x, y, z, 0.036, 0.130, 5, level == 0)


def build(colour):
    def shape(sheet, level):
        p = docks.Part(sheet)
        tractor(p, colour, level)
        trailer(p, "bales" if colour == "red" else "sacks", level)
        (straw if colour == "red" else goods)(p, level)
        return p
    return shape
