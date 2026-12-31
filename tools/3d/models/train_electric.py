"""The model train_electric, built by tools/3d/vehicles.py, which also paints its texture."""
from vehicles import *
from models.car_saloon import both, turned
from models.truck_lorry import skin
from models.train_diesel import bogie, coupling, grab_iron, rail_buffer, rod, roof_fan, steps

HALF, FOOT, SILL, BELT, BAND, EAVE = 0.180, 0.112, 0.150, 0.290, 0.403, 0.440
# Section from the skirt to the centre line: x, z
PROFILE = ((0.175, FOOT), (HALF, SILL), (HALF, BELT), (HALF, BAND), (HALF, EAVE), (0.160, 0.474), (0.105, 0.500), (0.050, 0.512), (0, 0.515))
# Cab front: centre line, edge of the flat part and corner, each at the foot, sill, belt and brow
FRONT = (((0, -0.886, FOOT), (0, -0.896, SILL), (0, -0.896, BELT), (0, -0.846, 0.473)),
         ((0.120, -0.878, FOOT), (0.122, -0.888, SILL), (0.122, -0.888, BELT), (0.122, -0.838, 0.462)),
         ((0.175, -0.828, FOOT), (HALF, -0.835, SILL), (HALF, -0.835, BELT), (HALF, -0.795, EAVE)))
BOGIE, AXLES, WHEEL, FRAME = 0.52, (-0.115, 0.115), 0.058, 0.150
MIDDLE = 0.55  # the engine room with its grilles lies between -y and y
GRILLES, PORTS = (-0.438, -0.146, 0.146, 0.438), (-0.292, 0, 0.292)
BEAM = -0.900  # face of the buffer beam


def between(a, b, k):
    return tuple(p + (q - p) * k for p, q in zip(a, b))


def along(y):
    """Place on the painted side."""
    return (y + 0.9) / 1.8


def row(z):
    return 1 - 0.14 * (z - FOOT) / (SILL - FOOT) if z < SILL else max(0.86 * (EAVE - z) / (EAVE - SILL), 0)


def roof_at(x):
    return float(kit.np.interp(abs(x), [q[0] for q in PROFILE[:3:-1]], [q[1] for q in PROFILE[:3:-1]]))


def post(p, a, b, r, sides, strip="insul", cap=None):
    """Round bar from a to b; insulators get a shed every 0.007."""
    np = kit.np
    a, b = np.array(a, float), np.array(b, float)
    long = np.linalg.norm(b - a)
    w = (b - a) / long
    u = np.cross((1, 0, 0) if abs(w[0]) < 0.9 else (0, 1, 0), w)
    u /= np.linalg.norm(u)
    v = np.cross(w, u)
    ring = [(u * math.cos(t) + v * math.sin(t)) * r for t in (2 * math.pi * k / sides for k in range(sides))]
    for c, d in zip(ring, ring[1:] + ring[:1]):
        p.quad([a + d, b + d, b + c, a + c], strip, long / 0.007 / 128 if strip == "insul" else 0.05)
    if cap:
        p.face([b + q for q in ring], [p.sheet.uv(cap, 0.01 + q[0], 0.5 + 20 * q[1]) for q in ring])


# Body

def shell(p, level):
    """Sides and roof from corner to corner; cab_end() closes them."""
    pick = range(9) if level < 2 else (0, 2, 4, 5, 8)
    centre, edge, corner = FRONT
    brow = [between(edge[3], centre[3], k) for k in (0, 0.34, 0.67, 1)]
    first = [*corner[:3], between(corner[2], corner[3], (BAND - BELT) / (EAVE - BELT)), corner[3], *brow]
    columns = [(along(corner[3][1]), [first[i] for i in pick])]
    for y in (-0.70, -MIDDLE, MIDDLE, 0.70) if level < 2 else (-0.70, 0.70):
        columns.append((along(y), [(PROFILE[i][0], y, PROFILE[i][1]) for i in pick]))
    columns.append((along(-corner[3][1]), [(first[i][0], -first[i][1], first[i][2]) for i in pick]))
    if level == 2:
        wall, crown = [("side_electric", 1, row(BELT)), ("side_electric", row(BELT), 0)], [("roof", 0.5, 0), ("roof", 1, 0.74)]
    else:
        wall = [("side_electric", row(a), row(b)) for a, b in zip((FOOT, SILL, BELT, BAND), (SILL, BELT, BAND, EAVE))]
        crown = [("roof", 0.5, 0), ("roof", 1, 0.90), ("roof", 0.90, 0.82), ("roof", 0.82, 0.74)]
    cab = wall + [("plain_electric", 0.9, 0.1)] * len(crown)
    over = {0: cab, len(columns) - 2: cab}
    if level < 2:
        over[2] = wall[:2] + [("plain_electric", 0.9, 0.1)] + wall[3:] + crown
    strips = wall + crown
    for n, ((_, b), (_, a)) in enumerate(zip(columns, columns[1:])):  # as skin(), but the leaning corners keep the picture upright
        for i, (name, low, high) in enumerate(over.get(n, strips)):
            points = [b[i], a[i], a[i + 1], b[i + 1]]
            both(p, points, [p.sheet.uv(name, along(q[1]), t) for q, t in zip(points, (low, low, high, high))])
    p.panel([(-0.17, -0.82, FOOT + 0.002), (-0.17, 0.82, FOOT + 0.002), (0.17, 0.82, FOOT + 0.002), (0.17, -0.82, FOOT + 0.002)], "dark")


def front_at(x):
    """Foremost y of the flat part of the cab front, between sill and belt."""
    return -0.896 + 0.008 * abs(x) / 0.122


def pane(p, level, a, b, c, d, u0, u1, v0, v1):
    """Window on the right half and its mirror image, in the patch a b c d (from bottom left)."""
    np, uv = kit.np, p.sheet.uv
    a, b, c, d = (np.array(q) for q in (a, b, c, d))
    n = np.cross(b - a, d - a)
    n /= np.linalg.norm(n)

    def on(u, v, out):
        return tuple((a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v + n * out)
    corners = ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
    glass = [on(*q, 0.007 if level == 0 else 0.005) for q in corners]
    s0, s1 = (0.47, 0.69) if level == 0 else (0.03, 0.22)
    both(p, glass, [uv("glass", *q) for q in ((s0, 1), (s1, 1), (s1, 0), (s0, 0))])
    if level == 0:
        du, dv = 0.005 / np.linalg.norm(b - a), 0.005 / np.linalg.norm(d - a)
        foot = [on(u + su * du, v + sv * dv, -0.001) for (u, v), (su, sv) in zip(corners, ((-1, -1), (1, -1), (1, 1), (-1, 1)))]
        for i in range(4):
            k = (i + 1) % 4
            both(p, [foot[i], foot[k], glass[k], glass[i]], [uv("black", s, t) for s, t in ((0, 0.9), (0.02, 0.9), (0.02, 0.5), (0, 0.5))])
    return on


def cab_end(p, level):
    """Front, windscreens, lamps, beam and plough; the back is the same end turned round."""
    uv, (centre, edge, corner) = p.sheet.uv, FRONT
    rows = (0, 1, 2, 3) if level < 2 else (0, 2, 3)
    strips = [("side_electric", 1, 0.86), ("side_electric", 0.86, row(BELT)), ("plain_electric", 0.9, 0.1)]
    strips = strips if level < 2 else [("side_electric", 1, row(BELT)), strips[2]]
    skin(p, [(s, [column[i] for i in rows]) for s, column in zip((0.015, 0.055, 0.073), FRONT)], strips)
    on = pane(p, level, centre[2], edge[2], edge[3], centre[3], 0.06, 0.94, 0.10, 0.84)
    pane(p, level, edge[2], corner[2], corner[3], edge[3], 0.14, 0.84, 0.10, 0.80)
    p.box(-0.155, BEAM, 0.155, -0.80, 0.078, 0.122, "dark", open_sides="b")
    blade = [(0.1, [(0, -0.918, 0.018), (0, -0.898, 0.050), (0, -0.892, 0.079)]), (0.2, [(0.150, -0.872, 0.018), (0.150, -0.856, 0.050), (0.150, -0.850, 0.079)])]
    skin(p, blade, [("buffer", 0.9, 0.2), ("plain_red", 0.9, 0.1)])
    if level == 2:
        for x in (-0.108, 0.060):
            p.panel([(q, -0.900, z) for q, z in ((x, 0.194), (x + 0.048, 0.194), (x + 0.048, 0.240), (x, 0.240))], "headlamp")
        return
    skin(p, [(s, [(x, y + 0.005, z) for x, y, z in points[::2]]) for s, points in blade], [("dark", 0.9, 0.1)], flip=True)
    lamps = ((0.067, 0.212, 0.0150), (0.101, 0.212, 0.0150), (0.084, 0.2375, 0.0105))
    for side in (-1, 1):
        rail_buffer(p, side * 0.108, BEAM, 0.099, -1, r=0.023, reach=0.026, sides=(7, 6)[level])
        for x, z, r in lamps if level == 0 else ((0.084, 0.217, 0.024),):  # three lamps on one plate
            turned(p, (side * x, front_at(x), z), 1, -1, ((r * 1.18, -0.001, "chrome"), (r * 1.08, 0.013 if level == 0 else 0.010, None)), 6, 6)
        if level == 0:
            x0, x1 = sorted((side * 0.046, side * 0.1205))
            p.panel([(x, front_at(x) - 0.004, z) for x, z in ((x0, 0.190), (x1, 0.190), (x1, 0.2535), (x0, 0.2535))], "black")
            turned(p, (side * 0.104, front_at(0.104), 0.170), 1, -1, ((0.0115, -0.001, "chrome"), (0.0105, 0.009, None)), 7, 6)
    if level:
        return
    coupling(p, BEAM, 0.100, -1, (0.052,))
    p.panel([(x, front_at(0) - 0.004, z) for x, z in ((-0.030, 0.206), (0.030, 0.206), (0.030, 0.226), (-0.030, 0.226))], "plate")
    turned(p, (0, -0.835, 0.487), 1, -1, ((0.0165, -0.045, "plain_electric"), (0.0185, 0.004, None)), 6, 8)  # lamp above the screens
    lip = [on(0.02, 0.90, 0), on(0.98, 0.90, 0), on(0.98, 0.86, 0.018), on(0.02, 0.86, 0.018)]  # sun shade
    both(p, lip[::-1], [uv("plain_electric", 0.1, t) for t in (0.8, 0.8, 0.2, 0.2)])
    both(p, lip, [uv("black", 0.1, 0.8)] * 4)
    for side in (-1, 1):
        mirror = lambda q: (side * q[0], q[1], q[2])
        rod(p, mirror(on(0.60, 0.04, 0.010)), mirror(on(0.34, 0.62, 0.011)), 0.006, "black")  # wiper
        turned(p, (side * 0.062, -0.790, 0.522), 1, -1, ((0.0045, -0.050, "chrome"), (0.013, 0, None)), 8, 6)  # horns
        rod(p, (side * 0.062, -0.764, 0.478), (side * 0.062, -0.764, 0.520), 0.010, "dark")


def body_side(p, level):
    """Grilles, round windows and ribs of the engine room; frames, rails and steps of the cab doors."""
    uv = p.sheet.uv
    low, high, wide = 0.300, 0.394, 0.095
    out = HALF + 0.004
    for y in GRILLES:
        a, b = y - wide, y + wide
        inset = 0.006 if level == 0 else 0
        both(p, [(out, a + inset, low + inset), (out, b - inset, low + inset), (out, b - inset, high - inset), (out, a + inset, high - inset)],
             [uv(*(("black", s, 0.8) if level == 0 else ("louvres", s * 6, t))) for s, t in ((0, 1), (0.02, 1), (0.02, 0), (0, 0))])
        if level:
            continue
        frame(p, a, b, low, high, 0.008, "chrome", 0.009)
        for i in range(4):  # slats
            z = low + 0.013 + i * 0.019
            both(p, [(HALF + 0.010, a + 0.007, z), (HALF + 0.010, b - 0.007, z), (HALF + 0.0045, b - 0.007, z + 0.012), (HALF + 0.0045, a + 0.007, z + 0.012)],
                 [uv("plain_electric", s, t) for s, t in ((0, 0.9), (0.1, 0.9), (0.1, 0.1), (0, 0.1))])
    for y in PORTS:
        for side in (-1, 1):
            turned(p, (side * HALF, y, 0.347), 0, side, ((0.032, 0, "chrome"), (0.029, 0.007, None)), 10, (8, 6)[level])
    if level:
        return
    for z in (0.246, 0.260, 0.274):  # pressed ribs
        for z0, x0, z1, x1, t in ((z - 0.005, 0, z, 0.006, 0.9), (z, 0.006, z + 0.005, 0, 0.3)):
            both(p, [(HALF + x0, -MIDDLE, z0), (HALF + x0, MIDDLE, z0), (HALF + x1, MIDDLE, z1), (HALF + x1, -MIDDLE, z1)],
                 [uv("plain_electric", s, v) for s, v in ((0, t), (1, t), (1, t - 0.2), (0, t - 0.2))])
    height = lambda t: EAVE - (EAVE - SILL) * t / 0.86
    for s0, s1 in ((0.143, 0.172), (0.822, 0.851)):
        a, b = s0 * 1.8 - 0.9, s1 * 1.8 - 0.9
        for y in (a - 0.008, b + 0.008):
            for side in (-1, 1):
                grab_iron(p, (side * HALF, y, height(0.80)), (side * HALF, y, height(0.30)), (side * 0.007, 0, 0))
        steps(p, a, b, 0.187, FOOT + 0.01, (0.090, 0.054))
    for x0, z0, x1, z1, t in ((0, EAVE - 0.006, 0.007, EAVE, 0.7), (0.007, EAVE, -0.002, EAVE + 0.003, 0.2)):  # gutter
        both(p, [(HALF + x0, -0.778, z0), (HALF + x0, 0.778, z0), (HALF + x1, 0.778, z1), (HALF + x1, -0.778, z1)],
             [uv("dark", s, v) for s, v in ((0, t + 0.2), (1, t + 0.2), (1, t - 0.1), (0, t - 0.1))])


def frame(p, y0, y1, z0, z1, wide, strip, out):
    """Bevelled frame on both sides."""
    outer, inner = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], [(y0 + wide, z0 + wide), (y1 - wide, z0 + wide), (y1 - wide, z1 - wide), (y0 + wide, z1 - wide)]
    for i in range(4):
        k = (i + 1) % 4
        both(p, [(HALF, *outer[i]), (HALF, *outer[k]), (HALF + out, *inner[k]), (HALF + out, *inner[i])],
             [p.sheet.uv(strip, s, t) for s, t in ((0, 0.8), (0.03, 0.8), (0.03, 0.2), (0, 0.2))])


# Roof

def current_collector(p, level, y, up):
    """Diamond pantograph on four insulators, raised or folded."""
    base, x = 0.547, 0.072
    pivot, knee, head = (0.030, 0.125, 0.014) if up else (0.030, 0.168, 0.012)
    middle, top = (0.655, 0.764) if up else (base + 0.012, base + 0.026)
    thick = (0.008, 0.013, 0.016)[level]
    if level == 2:
        if up:
            for way in (-1, 1):
                p.bar((0, y + way * pivot, 0.505), (0, y + way * knee, middle), thick, "dark")
                p.bar((0, y + way * knee, middle), (0, y + way * head, top), thick, "dark")
            p.box(-0.13, y - 0.018, 0.13, y + 0.018, top, 0.780, "chrome")
        return
    if level == 0:
        for side in (-1, 1):
            for way in (-1, 1):
                post(p, (side * x, y + way * 0.085, roof_at(x) - 0.004), (side * x, y + way * 0.085, base - 0.004), 0.011, 5)
            p.bar((side * x, y - 0.105, base), (side * x, y + 0.105, base), 0.010, "dark")
        for way in (-1, 1):
            rod(p, (-x, y + way * 0.085, base), (x, y + way * 0.085, base), 0.010, "dark")
            rod(p, (-x, y + way * pivot, base + 0.006), (x, y + way * pivot, base + 0.006), 0.012, "buffer")  # shafts
            rod(p, (-0.056, y + way * knee, middle), (0.056, y + way * knee, middle), 0.007, "buffer")
    else:
        p.box(-x, y - 0.09, x, y + 0.09, 0.502, base, "dark")
    for way in (-1, 1):
        for side in (-1, 1):
            lower = ((side * 0.060, y + way * pivot, base + 0.004), (side * 0.054, y + way * knee, middle))
            upper = (lower[1], (side * 0.078, y + way * head, top))
            for a, b in (lower, upper):
                rod(p, a, b, thick, "buffer" if level == 0 else "dark")
        if level == 0 and up:  # bracing across the upper frame
            rod(p, (-0.054, y + way * knee, middle), (0.078, y + way * head, top), 0.006, "buffer")
    if level:
        p.box(-0.125, y - 0.020, 0.125, y + 0.020, top - 0.002, top + 0.016, "chrome")
        return
    for way in (-1, 1):  # two contact strips with their horns
        c = y + way * 0.020
        p.box(-0.085, c - 0.005, 0.085, c + 0.005, top + 0.004, top + 0.014, "black", "chrome")
        for side in (-1, 1):
            rod(p, (side * 0.083, c, top + 0.010), (side * 0.132, c, top - 0.014), 0.009, "chrome")
    for side in (-1, 1):
        rod(p, (side * 0.078, y - 0.025, top + 0.002), (side * 0.078, y + 0.025, top + 0.002), 0.009, "dark")


def housing(p, level, y0, y1, half, top, slope=0.012):
    """Cooling or resistor housing with mesh along its leaning sides."""
    low, foot = roof_at(half) - 0.006, [(half, y0), (half, y1), (-half, y1), (-half, y0)]
    head = [(x - math.copysign(slope, x), y + (slope if y == y0 else -slope)) for x, y in foot]
    for i, strip in enumerate(("vents", "equip", "vents", "equip")):
        k = (i + 1) % 4
        p.panel([(*foot[i], low), (*foot[k], low), (*head[k], top), (*head[i], top)], strip)
    p.flat(-half + slope, y0 + slope, half - slope, y1 - slope, top, "equip")


def roof(p, level):
    """Pantographs, the back one raised; between them housings, main switch and bus bar."""
    current_collector(p, level, -BOGIE, False)
    current_collector(p, level, BOGIE, True)
    if level == 2:
        p.box(-0.09, -0.31, 0.09, 0.02, 0.49, 0.555, "equip", "dark")
        p.box(-0.08, 0.17, 0.08, 0.32, 0.49, 0.540, "equip")
        return
    housing(p, level, -0.315, 0.010, 0.092, 0.556)
    housing(p, level, 0.200, 0.325, 0.080, 0.542)
    for y in (-0.235, -0.070):
        roof_fan(p, 0, y, 0.556, 0.050, (9, 6)[level], 0.009, "dark")
    if level:
        return
    p.box(-0.055, 0.040, 0.055, 0.170, 0.500, 0.520, "dark", "equip")  # main switch
    for y in (0.070, 0.140):
        post(p, (0, y, 0.518), (0, y, 0.556), 0.010, 6)
    post(p, (0, 0.048, 0.562), (0, 0.112, 0.562), 0.012, 7, cap="buffer")
    p.box(-0.013, 0.112, 0.013, 0.160, 0.550, 0.574, "equip")
    post(p, (-0.036, 0.075, 0.518), (-0.036, 0.075, 0.575), 0.008, 5, cap="buffer")  # surge arrester
    bar, places = 0.122, (-0.420, -0.170, 0.105, 0.265, 0.420)
    z = 0.541
    for y in places:
        post(p, (bar, y, roof_at(bar) - 0.004), (bar, y, z), 0.009, 4)
    rod(p, (bar, places[0] - 0.012, z), (bar, places[-1] + 0.012, z), 0.008, "plain_red")
    for a, b in (((bar, 0.105, z), (0.010, 0.070, 0.566)), ((bar, places[0], z), (0.072, -0.440, 0.549)), ((bar, places[-1], z), (0.072, 0.440, 0.549))):
        rod(p, a, b, 0.007, "plain_red")
    p.box(-0.150, -0.42, -0.112, 0.42, 0.474, 0.503, "dark", "planks")  # walkway on the other side
    for way in (-1, 1):  # aerial foot and hatch over each cab
        p.box(-0.030, way * 0.725 - 0.022, 0.030, way * 0.725 + 0.022, 0.490, 0.519, "equip")


# Underframe

def under(p, level):
    """Transformer with its cooling ribs, battery boxes and air tanks between the bogies."""
    p.box(-0.145, -0.150, 0.145, 0.150, 0.030, FOOT + 0.003, "tank" if level == 0 else "dark")
    if level == 2:
        return
    for side in (-1, 1):
        a, b = sorted((side * 0.168, side * 0.06))
        p.box(a, -0.305, b, -0.185, 0.046, FOOT + 0.003, "equip")
        if level:
            p.box(a, 0.185, b, 0.305, 0.050, FOOT + 0.003, "tank")
            continue
        a, b = sorted((side * 0.170, side * 0.144))
        for k in range(6):
            y = -0.125 + k * 0.050
            for u, v in (((a, y - 0.006), (b, y - 0.006)), ((b, y - 0.006), (b, y + 0.006)), ((b, y + 0.006), (a, y + 0.006)), ((a, y + 0.006), (a, y - 0.006))):
                if not u[0] == v[0] == (a if side > 0 else b):
                    p.wall_of(u, v, 0.038, FOOT + 0.003, "buffer")
        for way in (-1, 1):
            turned(p, (side * 0.140, 0.245 + way * 0.064, 0.072), 1, way, ((0.029, -0.064, "tank"), (0.029, 0, None)), 11, 8)
        for y in (0.205, 0.285):
            rod(p, (side * 0.152, y, 0.040), (side * 0.172, y, FOOT + 0.004), 0.007, "buffer")


def sand_boxes(p, y):
    """Sand boxes at the outer end of a bogie, with pipes to the rails."""
    for way in (1 if y > 0 else -1,):
        end = y + way * 0.186
        for side in (-1, 1):
            a, b = sorted((side * (FRAME + 0.012), side * (FRAME - 0.030)))
            c, d = sorted((end - way * 0.004, end + way * 0.030))
            p.box(a, c, b, d, 0.062, FOOT + 0.003, "equip", open_sides="l" if side > 0 else "r")
            rod(p, (side * (FRAME - 0.022), end + way * 0.012, 0.064), (side * (FRAME - 0.044), end - way * 0.012, 0.010), 0.007, "black")


def build(sheet, level):
    """Box-shaped electric locomotive with a cab at each end."""
    p = docks.Part(sheet)
    shell(p, level)
    for turn in (0, 180):
        p.at(turn=turn)
        cab_end(p, level)
    p.at()
    roof(p, level)
    under(p, level)
    for y in (-BOGIE, BOGIE):
        bogie(p, level, y, AXLES, WHEEL, FRAME, 0.108, sides=(9, 8, 6)[level])
        if level == 0:
            sand_boxes(p, y)
    if level < 2:
        body_side(p, level)
    return p
