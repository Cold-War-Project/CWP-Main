"""The model truck_army, a six-wheeled army lorry of 1945 to 1970, built by tools/3d/road_vehicles.py."""
from road_vehicles import *
from models.car_saloon import both, turned
from models.truck_lorry import chassis, front_wings, fuel_tank, headlamp, leaf_spring, lorry_cab

FRONT, REAR, RADIUS = -0.495, (0.265, 0.490), 0.106  # axles and wheels
RAIL = (0.172, 0.212)  # chassis frame, well above the axles
BED, SIDE, HEAD, TAIL = 0.236, 0.322, -0.050, 0.665  # floor and top edge of the drop sides, ends of the body
HALF = 0.206  # half width of the body
NOSE, CAB_FRONT = -0.655, -0.335
# Bonnet, front to back: y, half width, height of the edge
BONNET = ((NOSE, 0.084, 0.318), (CAB_FRONT + 0.012, 0.106, 0.336))
WING = ((-0.668, 0.176), (-0.660, 0.226), (-0.628, 0.250), (-0.560, 0.254), (-0.445, 0.254), (-0.402, 0.246), (-0.362, 0.196), (-0.330, 0.146))


def plan(front, wide, back, corner=0.012):
    return (0, front), (wide - corner, front + 0.002), (wide, front + 0.002 + corner), (wide, back - corner), (wide - corner, back), (0, back)


# Upright, flat-sided cab: rows as in CAB of truck_lorry.py
CAB = ((0.146, plan(CAB_FRONT, 0.180, -0.120)), (0.338, plan(CAB_FRONT, 0.180, -0.120)), (0.456, plan(-0.314, 0.170, -0.122)),
       (0.472, plan(-0.306, 0.162, -0.128)), (0.480, plan(-0.280, 0.130, -0.146)))
# Canvas over a hoop: x, z, how far both sag between the hoops, texture row
TILT = ((0.210, 0.296, 0, 0, 1), (0.213, 0.400, 0.007, 0, 0.60), (0.209, 0.492, 0.010, 0.003, 0.30),
        (0.182, 0.550, 0.008, 0.012, 0.18), (0.100, 0.578, 0.002, 0.018, 0.09), (0, 0.584, 0, 0.019, 0))
BAYS = 5


def bonnet_half(y):
    return float(np.interp(y, [b[0] for b in BONNET], [b[1] for b in BONNET]))


def front_end(p, level):
    """Square bonnet, slotted nose, lamps on the wings, channel bumper and winch."""
    columns = [(0.2 + y, [(w, y, 0.180), (w, y, z), (w - 0.010, y, z + 0.009), (0, y, z + 0.013)]) for y, w, z in BONNET]
    if level == 2:
        columns = [(s, [ring[0], ring[1], ring[3]]) for s, ring in columns]
    skin(p, columns, [("plain_cab", 1, 0)] * (len(columns[0][1]) - 1))
    ring = columns[0][1]
    ring = ring + [(-x, y, z) for x, y, z in ring[-2::-1]]
    wide, low, high = BONNET[0][1], 0.180, ring[len(ring) // 2][2]
    p.face(ring, [p.sheet.uv("front", (11.5 + 0.47 * x / wide) / 16, 0.98 - 0.96 * (z - low) / (high - low)) for x, _, z in ring])
    p.box(-0.205, -0.712, 0.205, -0.694, 0.146, 0.190, "plain_cab")
    if level == 2:
        for side in (-1, 1):
            x = side * 0.150
            p.box(x - 0.017, -0.662, x + 0.017, -0.630, 0.248, 0.286, "lamp")
        return
    p.panel([(-0.205, -0.712, 0.146), (-0.205, -0.694, 0.146), (0.205, -0.694, 0.146), (0.205, -0.712, 0.146)], "dark")
    p.box(-0.080, -0.694, 0.080, NOSE, 0.150, 0.182, "dark", open_sides="fb")
    for side in (-1, 1):
        headlamp(p, side * 0.150, -0.636, 0.285, 0.027, (6, 9)[level == 0])
        louvres = [(bonnet_half(y) + 0.002, y, z) for y, z in ((-0.600, 0.268), (-0.400, 0.268), (-0.400, 0.312), (-0.600, 0.304))]
        p.panel([(side * x, y, z) for x, y, z in (louvres if side > 0 else [louvres[i] for i in (1, 0, 3, 2)])], "louvres")
    if level:
        return
    p.bar((-0.060, -0.676, 0.196), (0.060, -0.676, 0.196), 0.026, "steel")  # winch
    for side in (-1, 1):
        for x in (0.128, 0.172):  # guard in front of the lamp
            p.bar((side * x, -0.652, 0.250), (side * x, -0.652, 0.314), 0.006, "plain_cab")
        p.bar((side * 0.120, -0.652, 0.314), (side * 0.180, -0.652, 0.314), 0.006, "plain_cab")
        p.box(side * 0.066 - 0.008, -0.694, side * 0.066 + 0.008, -0.660, 0.182, 0.212, "dark")
        p.box(side * 0.110 - 0.011, -0.728, side * 0.110 + 0.011, -0.712, 0.156, 0.178, "buffer", open_sides="b")  # shackles
        p.box(side * 0.194 - 0.005, -0.640, side * 0.194 + 0.005, -0.628, 0.248, 0.264, "lamp")  # side lamps


def cab_fittings(p):
    lip = ((-0.166, -0.334, 0.446), (0.166, -0.334, 0.446), (0.166, -0.312, 0.462), (-0.166, -0.312, 0.462))  # peak over the windscreen
    p.panel(lip, "plain_cab")
    p.panel([lip[i] for i in (1, 0, 3, 2)], "black")
    p.panel([(0.075, -0.1195, 0.366), (-0.075, -0.1195, 0.366), (-0.075, -0.1205, 0.430), (0.075, -0.1205, 0.430)], "glass")
    for side in (-1, 1):
        p.bar((side * 0.050, -0.322, 0.436), (side * 0.085, -0.336, 0.362), 0.005, "black")  # wipers
        p.bar((side * 0.178, -0.318, 0.345), (side * 0.216, -0.332, 0.372), 0.006, "black")
        a, b = sorted((side * 0.200, side * 0.226))
        p.box(a, -0.340, b, -0.330, 0.362, 0.410, "black")
    p.flat(-0.040, -0.245, 0.040, -0.175, 0.4815, "plain_cab")
    p.box(-0.040, -0.245, 0.040, -0.175, 0.478, 0.487, "plain_cab")  # hatch


def tilt(p, level):
    """Canvas on hoops, open at the back, with its curtain rolled up under the last hoop."""
    uv = p.sheet.uv
    ring = [TILT[i] for i in ((0, 1, 2, 3, 4, 5), (0, 1, 2, 3, 4, 5), (0, 2, 3, 5))[level]]
    steps = 2 * BAYS if level < 2 else 1
    y0, y1 = HEAD + 0.004, TAIL - 0.002
    columns = []
    for n in range(steps + 1):
        sag = n % 2 if level < 2 else 0
        columns.append((n / steps * BAYS / 12, [(x - dx * sag, y0 + (y1 - y0) * n / steps, z - dz * sag) for x, z, dx, dz, _ in ring]))
    skin(p, columns, [("tilt", a[4], b[4]) for a, b in zip(ring, ring[1:])])
    half = [(x, z) for x, z, *_ in ring]
    outline = half + [(-x, z) for x, z in half[-2::-1]]
    low, high = half[0][1], half[-1][1]
    p.face([(x, y0, z) for x, z in outline], [uv("tilt", 0.0417 + 0.09 * x, 0.72 * (high - z) / (high - low)) for x, z in outline])
    row = lambda z: 0.02 + 0.96 * (high - z) / (high - BED)
    if level == 2:
        back = [(HALF, BED)] + outline + [(-HALF, BED)]
        return p.face([(x, y1, z) for x, z in back[::-1]], [uv("inside", 0.55 + 0.2 * x, row(z)) for x, z in back[::-1]])
    inner = [(x * 0.945, low + (z - low) * 0.91) for x, z in half]  # clear of the sag
    for a, b, c, d in zip(half, half[1:], inner[1:], inner):  # hem round the opening
        both(p, [(d[0], y1, d[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (c[0], y1, c[1])], [uv("tilt", *q) for q in ((0.03, 0.5), (0.03, 0.42), (0.05, 0.42), (0.05, 0.5))], True)
    skin(p, [(s, [(x, y, z) for x, z in inner]) for s, y in ((0.02, y0 + 0.004), (0.98, y1))], [("inside", row(a[1]), row(b[1])) for a, b in zip(inner, inner[1:])], flip=True)
    wall = [(HALF - 0.010, BED)] + inner + [(-x, z) for x, z in inner[-2::-1]] + [(-HALF + 0.010, BED)]
    p.face([(x, y0 + 0.004, z) for x, z in wall[::-1]], [uv("inside", 0.06 + 0.1 * x, row(z)) for x, z in wall[::-1]])
    n, r = (6, 4)[level], 0.016
    roll = [(y1 - 0.006 + r * math.cos(2 * math.pi * (k + 0.5) / n), 0.530 + r * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n + 1)]
    for k, ((a, b), (c, d)) in enumerate(zip(roll, roll[1:])):
        p.face([(0.150, a, b), (-0.150, a, b), (-0.150, c, d), (0.150, c, d)], [uv("tilt", *q) for q in ((0.15, 0.45), (0, 0.45), (0, 0.55), (0.15, 0.55))])
    for side in (-1, 1):
        p.face([(side * 0.150, a, b) for a, b in roll[:-1]][::side], [uv("tilt", 0.02, 0.5)] * n)
    if level:
        return
    for x in (-0.090, 0.090):  # straps round the roll
        p.bar((x, y1 - 0.006, 0.5145), (x, y1 - 0.006, 0.5455), 0.032, "rope", 0.006)
    for k in range(BAYS + 1):  # ropes from the hoops down to the drop sides
        y = y0 + (y1 - y0) * k / BAYS
        way = -1 if k == BAYS else 1
        for side in (-1, 1):
            p.bar((side * 0.2145, y + way * 0.004, 0.350), (side * 0.2125, y + way * 0.045, 0.282), 0.005, "rope")


def body(p, level):
    """Drop sides, tailgate, and two benches for the men."""
    if level == 2:
        p.box(-HALF, HEAD, HALF, TAIL, BED - 0.016, SIDE, "army", open_sides="b")
        return picture(p, [(HALF, TAIL, BED - 0.016), (-HALF, TAIL, BED - 0.016), (-HALF, TAIL, SIDE), (HALF, TAIL, SIDE)], 6)
    tray(p, -HALF, HEAD, HALF, TAIL, BED - 0.012, SIDE, "army", level, tail=6)
    for side in (-1, 1):  # benches on the wheel boxes
        a, b = sorted((side * 0.124, side * 0.196))
        p.box(a, HEAD + 0.012, b, TAIL - 0.014, BED - 0.008, 0.306, "planks", open_sides="f" + ("r" if side > 0 else "l"))
    if level:
        return
    for side in (-1, 1):
        inside = "l" if side > 0 else "r"
        a, b = sorted((side * 0.186, side * 0.196))
        p.box(a, HEAD + 0.02, b, TAIL - 0.010, 0.372, 0.400, "planks", open_sides="r" if side > 0 else "l")  # back rest
        a, b = sorted((side * (HALF - 0.004), side * (HALF + 0.007)))
        for y in (HEAD + 0.002, 0.170, 0.415, TAIL - 0.014):
            p.box(a, y, b, y + 0.013, BED - 0.024, SIDE + 0.004, "plain_cab", open_sides=inside)  # stakes
        p.bar((side * 0.192, TAIL + 0.004, SIDE + 0.004), (side * 0.140, TAIL + 0.004, 0.262), 0.006, "buffer")  # chain
    p.box(-0.060, 0.330, 0.050, 0.500, BED - 0.008, 0.300, "army")  # case on the floor


def under(p, level):
    """Frame, axles, springs, tank, fuel can, spare wheel, hook."""
    if level == 2:
        p.box(-0.090, -0.690, 0.090, TAIL - 0.010, *RAIL, "dark")
        spare(p, level)
        return p.box(-0.182, -0.060, 0.182, 0.130, 0.110, BED - 0.016, "dark", open_sides="fb")
    if level == 1:
        p.box(-0.082, -0.690, 0.082, TAIL - 0.006, *RAIL, "dark")
    else:
        chassis(p, -0.690, TAIL - 0.006, 0.080, (0.140, 0.380), RAIL)
        p.bar((0, -0.300, 0.160), (0, REAR[1], RADIUS + 0.010), 0.018, "dark")
    for y in (FRONT, *REAR):
        p.bar((-0.150, y, RADIUS), (0.150, y, RADIUS), 0.026, "dark")
        if level == 0:
            p.box(-0.034, y - 0.034, 0.034, y + 0.034, RADIUS - 0.028, RADIUS + 0.032, "dark")  # differential
    spare(p, level)
    # fuel tank and can on the right
    if level == 0:
        fuel_tank(p, 0.100, 0.196, -0.062, 0.058, 0.118, 0.208)
        for side in (-1, 1):
            a, b = sorted((side * 0.142, side * 0.200))
            p.box(a, 0.068, b, 0.146, 0.118, 0.124, "dark")
        for side in (-1, 1):
            leaf_spring(p, side * 0.105, sum(REAR) / 2, 0.230, 0.128, -0.050, 2)
            a, b = sorted((side * 0.120, side * 0.204))
            p.box(a, 0.612, b, 0.618, 0.070, BED - 0.012, "flaps")
    else:
        p.box(0.100, -0.062, 0.196, 0.058, 0.118, 0.208, "tank")
    p.box(-0.196, -0.040, -0.100, 0.058, 0.118, 0.214, "army", open_sides="r")  # tool locker
    fuel_can(p, 0.158, 0.074, 0.124)
    p.at(0, 0.216, 0, 180)
    fuel_can(p, 0.158, 0.074, 0.124)
    p.at()
    for side in (-1, 1):
        a, b = sorted((side * 0.150, side * 0.206))
        p.box(a, CAB_FRONT + 0.004, b, -0.115, 0.136, 0.148, "dark", "louvres")  # running board
        x = side * 0.150
        p.box(x - 0.018, TAIL - 0.004, x + 0.018, TAIL + 0.008, 0.180, 0.208, "tail")
    p.box(-0.110, TAIL - 0.014, 0.110, TAIL + 0.004, RAIL[0], RAIL[1], "dark")
    p.box(-0.022, TAIL + 0.004, 0.022, TAIL + 0.016, 0.176, 0.208, "buffer", open_sides="f")  # towing hook
    if level == 0:
        for a, b in (((0, TAIL + 0.014, 0.186), (0, TAIL + 0.040, 0.182)), ((0, TAIL + 0.038, 0.178), (0, TAIL + 0.038, 0.206)), ((0, TAIL + 0.040, 0.204), (0, TAIL + 0.022, 0.208))):
            p.bar(a, b, 0.011, "buffer", caps=True)


def fuel_can(p, x, y, z, wide=0.036, long=0.068, high=0.088):
    """Can with its broad side to the right; the body covers the other."""
    x1, y1, z1 = x + wide, y + long, z + high
    for a, b in (((x, y), (x1, y)), ((x1, y1), (x, y1))):
        p.wall_of(a, b, z, z1, "plain_cab")
    picture(p, [(x1, y, z), (x1, y1, z), (x1, y1, z1), (x1, y, z1)], 12)
    p.flat(x, y, x1, y1, z1, "plain_cab")


def spare(p, level):
    """Spare wheel upright between cab and body, standing out to the left. Under the body it looked like a fourth axle."""
    p.at(-0.112, -0.084, 0.232, 90)
    tractor_wheel(p, -0.026, 0, 0.100, 0.052, 6, (12, 7, 6)[level], inside=level < 2)
    p.at()
    if level < 2:
        p.box(-0.200, -0.112, 0.120, -0.056, 0.212, 0.226, "dark")


def build(sheet, level):
    p = docks.Part(sheet)
    lorry_cab(p, level, CAB)
    front_end(p, level)
    front_wings(p, level, WING, lambda y: bonnet_half(y) - 0.003, 0.214)
    body(p, level)
    tilt(p, level)
    under(p, level)
    for side in (-1, 1):
        for n, y in enumerate((FRONT, *REAR)):
            dish = ((0.60, 0), (0.46, -0.020 if n else 0.006)) if level == 0 else ()
            tractor_wheel(p, side * (0.208 if n else 0.204), y, RADIUS, 0.074 if n else 0.050, 5, (15, 10, 7)[level], "lug", dish,
                          inside=level < 2)
    if level == 0:
        cab_fittings(p)
    return p
