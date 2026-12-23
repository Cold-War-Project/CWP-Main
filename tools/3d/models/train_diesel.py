"""The model train_diesel, built by tools/3d/vehicles.py, which also paints its texture."""
from vehicles import *
from models.car_saloon import both, turned
from models.truck_lorry import skin

HALF, FOOT, SILL, EAVE = 0.185, 0.115, 0.150, 0.425  # body: half width, lower edge, top of the skirt, gutter
SHELL, REAR = -0.755, 1.02  # where the nose meets the cab, and the flat back
# Section from the skirt to the centre line: x, z
PROFILE = ((0.179, FOOT), (HALF, SILL), (HALF, EAVE), (0.178, 0.452), (0.150, 0.482), (0.100, 0.504), (0.050, 0.515), (0, 0.519))
# Nose, bottom to top: half width, foremost y, height there, height at the cab
NOSE = ((0.179, -0.985, FOOT, FOOT), (0.185, -1.004, SILL, SILL), (0.185, -1.020, 0.215, 0.225), (0.185, -1.014, 0.268, 0.290),
        (0.177, -0.992, 0.316, 0.335), (0.150, -0.955, 0.343, 0.360), (0.095, -0.905, 0.360, 0.376), (0, -0.850, 0.372, 0.384))
# Cab front from the centre line to the corner: foot (sunk into the nose) and brow
SCREEN = (((0, -0.838, 0.370), (0, -0.788, 0.500)), ((0.055, -0.824, 0.368), (0.050, -0.781, 0.497)), ((0.112, -0.808, 0.358), (0.100, -0.774, 0.488)),
          ((0.160, -0.792, 0.335), (0.150, -0.765, 0.468)), ((0.180, -0.772, 0.300), (0.178, -0.758, 0.443)), ((HALF, SHELL, 0.290), (HALF, SHELL, EAVE)))
BOGIE, AXLES, WHEEL = 0.62, (-0.145, 0, 0.145), 0.055


# Pieces for all rail vehicles

def rod(p, a, b, width, strip):
    """Three-sided bar for pipes, rails and hoses; 6 triangles."""
    np = kit.np
    a, b = np.array(a, float), np.array(b, float)
    u = np.cross(b - a, (0, 0, 1) if abs(b[2] - a[2]) < 0.9 * np.linalg.norm(b - a) else (0, 1, 0))
    u *= width * 0.58 / np.linalg.norm(u)
    v = np.cross(b - a, u) / np.linalg.norm(b - a)
    ring = [u * math.cos(t) + v * math.sin(t) for t in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]
    for c, d in zip(ring, ring[1:] + ring[:1]):
        p.quad([a + c, a + d, b + d, b + c], strip, 0.05)


def grab_iron(p, a, b, out, width=0.006, strip="chrome"):
    """Handrail from a to b, held off the wall by the vector out."""
    c, d = (tuple(q + o for q, o in zip(end, out)) for end in (a, b))
    for start, end in ((a, c), (c, d), (d, b)):
        rod(p, start, end, width, strip)


def raised(p, points, out, face, edge, rows=(0.0, 1.0)):
    """Plate that stands off the four points (anticlockwise from bottom left) by out, with rims down to them."""
    np = kit.np
    foot = [np.array(q, float) for q in points]
    n = np.cross(foot[1] - foot[0], foot[3] - foot[0])
    top = [q + n * out / np.linalg.norm(n) for q in foot]
    p.panel(top, face, rows=rows)
    for i in range(4):
        k = (i + 1) % 4
        p.quad([foot[i], foot[k], top[k], top[i]], edge, 0.02)


def upright(p, centre, rings, cell, sides):
    """Round piece that faces up; rings (radius, height, strip up to the next ring) as in turned()."""
    uv, big = p.sheet.uv, max([r for r, _, strip in rings if strip is None])

    def spot(k, ring):
        a = 2 * math.pi * k / sides
        x, y = ring[0] * math.cos(a), ring[0] * math.sin(a)
        return (centre[0] + x, centre[1] + y, centre[2] + ring[1]), uv("discs", (cell + 0.5) / 32 + 0.0142 * x / big, 0.5 - 0.46 * y / big)
    for near, far in zip(rings, rings[1:]):
        for k in range(sides):
            points = [spot(k, near), spot(k + 1, near), spot(k + 1, far), spot(k, far)]
            tex = [t for _, t in points] if near[2] is None else [uv(near[2], s, t) for s, t in ((0, 0.9), (0.02, 0.9), (0.02, 0.1), (0, 0.1))]
            p.face([q for q, _ in points], tex)
    cap = [spot(k, rings[-1]) for k in range(sides)]
    p.face([q for q, _ in cap], [t for _, t in cap])


def roof_fan(p, x, y, z, r, sides=12, high=0.018, strip="equip"):
    """Fan in a round frame on the roof; z is the roof there."""
    rings = ((r * 1.08, -0.012, strip), (r * 1.04, high, strip), (r * 0.90, high - 0.006, None))
    upright(p, (x, y, z), rings if sides > 8 else (rings[0], (r * 1.04, high, None)), 5, sides)


def rail_wheel(p, x, y, r, sides=12, wide=0.022):
    """Wheel standing on z = 0; x is its outer face and its sign the side. The tread is left out above, where the bogie hides it."""
    side, uv = (1 if x > 0 else -1), p.sheet.uv
    turned(p, (x, y, r), 0, side, ((r, 0, None),), 4, sides)
    for k in range(sides if wide else 0):
        a, b = (2 * math.pi * (k + i) / sides - math.pi / 2 for i in (0, 1))
        if math.sin((a + b) / 2) < 0.6:
            ring = [(x - side * back, y + side * r * math.cos(t), r + r * math.sin(t)) for back, t in ((wide, a), (wide, b), (0, b), (0, a))]
            p.face(ring, [uv("buffer", s, t) for s, t in ((0, 0.9), (0.02, 0.9), (0.02, 0.1), (0, 0.1))])


def bogie(p, level, y, axles=AXLES, r=WHEEL, half=0.166, top=0.110, sides=0):
    """Bogie round y: side frames (outer faces at half, upper edge at top) on equaliser bars and coil springs, axle
    boxes, brake cylinders, and wheels of radius r at the given places. sides: corners of the wheels, if not the usual."""
    ends = (y + axles[0] - r * 1.25, y + axles[-1] + r * 1.25)
    p.box(-half + 0.045, ends[0] + 0.02, half - 0.045, ends[1] - 0.02, r * 0.6, top - 0.012, "dark")
    for side in (-1, 1):
        for a in axles:
            rail_wheel(p, side * (half - 0.034), y + a, r, sides or (10, 8, 6)[level], 0.022 if level < 2 else 0)
        inside = "l" if side > 0 else "r"

        def block(x0, x1, y0, y1, z0, z1, strip, **more):  # x counts from the outer face outwards
            a, b = sorted((side * (half + x0), side * (half + x1)))
            p.box(a, y0, b, y1, z0, z1, strip, open_sides=inside, **more)
        beam = r * 1.36
        block(-0.022, 0, *ends, beam, top, "buffer" if level == 0 else "dark")
        if level:
            continue
        for a in axles:
            block(-0.016, 0.004, y + a - r * 0.46, y + a + r * 0.46, r * 0.72, beam + 0.012, "dark")  # guides and axle box
            block(0.004, 0.014, y + a - r * 0.27, y + a + r * 0.27, r * 0.66, r * 1.36, "buffer")
        for a, b in zip(axles, axles[1:]):
            a, b, low = y + a + r * 0.46, y + b - r * 0.46, r * 0.62
            block(-0.016, -0.004, a, b, low - 0.010, low, "buffer")
            for k in (0.27, 0.73):  # springs, painted in the strip of the old bogie
                c, x, s = a + (b - a) * k, side * (half - 0.004), (116 / 2048, 138 / 2048)
                ring = [(x - side * 0.012, c - side * 0.012), (x, c), (x - side * 0.012, c + side * 0.012)]
                for (xa, ya), (xb, yb) in zip(ring, ring[1:]):
                    p.quad([(xa, ya, low), (xb, yb, low), (xb, yb, beam), (xa, ya, beam)], "bogie", s[1] - s[0], s[0], (0.375, 0.6875))
        c = y + (axles[0] + axles[1]) / 2 + 0.024  # brake cylinder with its rod
        turned(p, (side * (half + 0.008), c, top - 0.014), 1, 1, ((0.013, -0.055, "tank"), (0.013, 0, None)), 11, 6)
        rod(p, (side * (half + 0.008), c, top - 0.014), (side * (half + 0.004), c + 0.045, r * 1.30), 0.007, "chrome")


def rail_buffer(p, x, y, z, way, r=0.022, reach=0.034, sides=8):
    """Side buffer on a beam whose face is at y; way -1 faces the front."""
    turned(p, (x, y, z), 1, way, ((r * 0.62, -0.002, "dark"), (r * 0.48, reach - 0.009, "buffer"), (r, reach, None)), 8, sides)


def coupling(p, y, z, way, hoses=(0.045, 0.062)):
    """Draw hook with a hanging screw link, and brake hoses beside it, on a beam whose face is at y."""
    a, b = sorted((y - way * 0.002, y + way * 0.022))
    p.box(-0.007, a, 0.007, b, z - 0.008, z + 0.010, "buffer")
    for x in (-0.010, 0.010):
        rod(p, (x, y + way * 0.016, z), (x * 0.8, y + way * 0.020, z - 0.046), 0.006, "buffer")
    p.bar((-0.012, y + way * 0.020, z - 0.046), (0.012, y + way * 0.020, z - 0.046), 0.008, "buffer")
    for side in (-1, 1):
        for x in hoses:
            low = (side * (x + 0.004), y + way * 0.020, z - 0.034)
            rod(p, (side * x, y - way * 0.002, z), low, 0.007, "black")
            rod(p, low, (side * (x + 0.006), y + way * 0.004, z - 0.056), 0.007, "black")


def steps(p, y0, y1, x, top, heights):
    """Footsteps below a door on both sides, hung from the height top; x is their outer edge."""
    for side in (-1, 1):
        a, b = sorted((side * x, side * (x - 0.024)))
        for z in heights:
            p.box(a, y0, b, y1, z - 0.005, z, "dark", "louvres", open_sides="fb")
        for y in (y0, y1):
            rod(p, (side * (x - 0.004), y, top), (side * (x - 0.004), y, heights[-1] - 0.005), 0.006, "buffer")


# The locomotive

def along(y):
    """Place on the painted side: cab window and door stand close behind the windscreen."""
    return float(kit.np.interp(y, (SHELL - 0.02, -0.51, REAR), (0.155, 0.285, 1)))


def place(s):
    return float(kit.np.interp(s, (0.155, 0.285, 1), (SHELL - 0.02, -0.51, REAR)))


def nose(v, angle):
    """Point on the nose: v counts the rows of NOSE, angle runs from the front (0) to the side (90)."""
    w, y, low, high = (float(kit.np.interp(v, range(len(NOSE)), column)) for column in zip(*NOSE))
    c, s = max(math.cos(math.radians(angle)), 0) ** 0.8, math.sin(math.radians(angle)) ** 0.8
    c = 0 if angle == 90 else c
    return w * s, SHELL + (y - SHELL) * c, high + (low - high) * c


def paint_row(v):
    z = float(kit.np.interp(v, range(len(NOSE)), [row[3] for row in NOSE]))
    return 1 - 0.14 * (z - FOOT) / (SILL - FOOT) if z < SILL else 0.86 * (EAVE - z) / (EAVE - SILL)


def shell(p, level):
    """Nose, cab front, sides, roof and back."""
    uv = p.sheet.uv
    rows = (range(8), range(8), (0, 3, 5, 7))[level]
    angles = ((0, 14, 32, 50, 70, 90), (0, 20, 45, 68, 90), (0, 45, 90))[level]
    skin(p, [(0.02 + 0.125 * a / 90, [nose(v, a) for v in rows]) for a in angles], [("side_diesel", paint_row(a), paint_row(b)) for a, b in zip(rows, rows[1:])])

    pick = (range(8), range(8), (0, 2, 4, 7))[level]
    front = [(x, SHELL, z) for x, z in PROFILE[:2]] + [top for _, top in SCREEN[::-1]]
    stations = [(SHELL, front), (-0.70, None), (-0.51, None)] + ([(1.008, None), (REAR, None)] if level == 0 else [(REAR, None)])
    columns = []
    for y, points in stations if level < 2 else stations[:2] + stations[3:]:
        inset = 0.008 if level == 0 and y == REAR else 0
        points = points or [(max(x - inset, 0), y, z - (inset if z > 0.44 else 0)) for x, z in PROFILE]
        columns.append((along(y), [points[i] for i in pick]))
    if level < 2:
        roof = [("roof", 0.5, 0.25), ("roof", 0.25, 0), ("roof", 1, 0.92), ("roof", 0.92, 0.82), ("roof", 0.82, 0.74)]
        strips = [("side_diesel", 1, 0.86), ("side_diesel", 0.86, 0)] + roof
    else:
        strips = [("side_diesel", 1, 0), ("roof", 0.5, 0), ("roof", 1, 0.74)]
    sides = 2 if level < 2 else 1
    skin(p, columns, strips, {0: strips[:sides] + [("plain_diesel", 0.9, 0.1)] * (len(strips) - sides)})
    screen = [SCREEN[i] for i in ((0, 1, 2, 3, 4, 5) if level < 2 else (0, 3, 5))]
    skin(p, [(0.3 + 0.2 * low[0], [low, top]) for low, top in screen], [("plain_diesel", 0.9, 0.1)])
    back = columns[-1][1]
    back = [(-x, y, z) for x, y, z in back] + back[-2::-1]
    p.face(back, [uv("ends", (2.5 - x / HALF * 0.48) / 16, 0.03 + 0.94 * (0.519 - z) / (0.519 - FOOT)) for x, _, z in back])
    p.panel([(-0.17, SHELL, FOOT + 0.002), (-0.17, REAR - 0.01, FOOT + 0.002), (0.17, REAR - 0.01, FOOT + 0.002), (0.17, SHELL, FOOT + 0.002)], "dark")

    # windscreen halves in the shallow V
    np = kit.np
    a, d, b, c = (np.array(q) for q in (*SCREEN[0], *SCREEN[3]))
    n = np.cross(b - a, d - a)
    n *= 0.009 / np.linalg.norm(n)
    on = lambda u, v, out=1: tuple((a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v + n * out)
    glass = [on(u, v) for u, v in ((0.05, 0.26), (0.93, 0.30), (0.93, 0.86), (0.05, 0.86))]
    s0, s1 = (0.47, 0.69) if level == 0 else (0.03, 0.22)
    both(p, glass, [uv("glass", *q) for q in ((s0, 1), (s1, 1), (s1, 0), (s0, 0))])
    if level == 0:
        foot = [on(u, v, -1) for u, v in ((0.03, 0.24), (0.95, 0.28), (0.95, 0.88), (0.03, 0.88))]
        for i in range(4):  # rubber round the glass
            k = (i + 1) % 4
            both(p, [foot[i], foot[k], glass[k], glass[i]], [uv("black", s, t) for s, t in ((0, 0.9), (0.02, 0.9), (0.02, 0.5), (0, 0.5))])
        lip = [on(0.02, 0.90, 0), on(0.97, 0.90, 0), on(0.97, 0.84, 4), on(0.02, 0.84, 4)]  # sun visor
        both(p, lip[::-1], [uv("plain_diesel", 0.1, t) for t in (0.8, 0.8, 0.2, 0.2)])
        both(p, lip, [uv("black", 0.1, 0.8)] * 4)
        for side in (-1, 1):
            rod(p, *((side * q[0], q[1], q[2]) for q in (on(0.62, 0.24, 1.8), on(0.36, 0.72, 1.8))), 0.006, "black")  # wiper


def front_end(p, level):
    """Lamps, nose door, number boards, buffer beam and snow plough."""
    uv = p.sheet.uv
    x, y, z = nose(4.1, 0)
    lamp = ((0.026, 0.030, "chrome"), (0.032, 0.040, "chrome"), (0.027, 0.036, None))
    turned(p, (0, y + 0.012, z + 0.004), 1, -1, [(r, out - 0.012, strip) for r, out, strip in lamp] if level == 0 else ((0.030, -0.03, "chrome"), (0.030, 0.026, None)), 6, (10, 8, 5)[level])
    angles, rows = ((0, 14, 32, 50, 62), (0, 32, 62), (0, 62))[level], ((0.9, 0.080, 0), (0.90, 0.050, 0.004), (0.93, 0.018, 0.030))
    columns = []
    for a in angles:  # plough
        x, y, _ = nose(0, a)
        columns.append((0.1 + a / 900, [(x * k, y + 0.03 - out * math.cos(math.radians(a)), z) for k, z, out in rows[::-1]]))
    skin(p, columns, [("buffer", 0.9, 0.2), ("plain_diesel", 0.9, 0.1)])
    p.box(-0.150, -1.004, 0.150, -0.90, 0.078, 0.120, "plain_diesel", open_sides="b")
    if level == 2:
        return
    for side in (-1, 1):
        rail_buffer(p, side * 0.108, -1.004, 0.099, -1, sides=(8, 6)[level])
        x, y, z = nose(2.95, 44)
        turned(p, (side * x, y, z), 1, -1, ((0.017, -0.025, "chrome"), (0.016, 0.008, None)), 6, (7, 5)[level])
    if level:
        return
    coupling(p, -1.004, 0.100, -1)
    grid = [[(x, y - 0.005, z) for x, y, z in (nose(v, 0), nose(v, 13))] for v in (1.15, 2, 3, 3.55)]
    for low, high, v0, v1 in zip(grid, grid[1:], (1.15, 2, 3), (2, 3, 3.55)):  # nose door
        both(p, [low[0], low[1], high[1], high[0]], [uv("side_diesel", s, paint_row(v)) for s, v in ((0.02, v0), (0.03, v0), (0.03, v1), (0.02, v1))])
        both(p, [low[1], (low[1][0] + 0.001, low[1][1] + 0.008, low[1][2]), (high[1][0] + 0.001, high[1][1] + 0.008, high[1][2]), high[1]],
             [uv("black", s, t) for s, t in ((0, 0.5), (0, 0.9), (0.02, 0.9), (0.02, 0.5))])
    top = grid[-1]
    both(p, [top[0], top[1], (top[1][0], top[1][1] + 0.012, top[1][2] + 0.002), (0, top[0][1] + 0.012, top[0][2] + 0.002)], [uv("black", 0.1, 0.8)] * 4)
    x, y, z = nose(2.4, 9)  # handle of the door, number boards, rails to climb the nose
    grab_iron(p, (-x, y - 0.004, z - 0.02), (-x, y - 0.004, z + 0.02), (0, -0.010, 0))
    for side in (-1, 1):
        board = [nose(v, a) for v, a in ((4.05, 36), (4.05, 66), (4.75, 66), (4.75, 36))]
        board = [(side * x, y, z) for x, y, z in (board if side > 0 else [board[i] for i in (1, 0, 3, 2)])]
        raised(p, board, 0.010, "plate", "black")
        mirror = lambda q: (side * q[0], q[1], q[2])
        grab_iron(p, mirror(nose(1.6, 24)), mirror(nose(3.3, 24)), (side * 0.004, -0.012, 0))


def body_side(p, level):
    """Frames of the engine-room intakes, portholes, windows, doors, rails and steps."""
    uv = p.sheet.uv
    high = lambda t: EAVE - (EAVE - SILL) * t / 0.86
    intakes = (0.30, 0.42, 0.54, 0.66, 0.78)
    if level:
        for k in intakes:
            both(p, [(HALF + 0.004, place(s), high(t)) for s, t in ((k + 0.004, 0.38), (k + 0.076, 0.38), (k + 0.076, 0.12), (k + 0.004, 0.12))],
                 [uv("louvres", s, t) for s, t in ((0.005, 1), (0.124, 1), (0.124, 0), (0.005, 0))])
        return

    def frame(s0, s1, t0, t1, wide, strip, out=0.006):
        outer = [(place(s0), high(t1)), (place(s1), high(t1)), (place(s1), high(t0)), (place(s0), high(t0))]
        inner = [(y + dy * wide, z + dz * wide) for (y, z), (dy, dz) in zip(outer, ((1, 1), (-1, 1), (-1, -1), (1, -1)))]
        for i in range(4):
            k = (i + 1) % 4
            both(p, [(HALF, *outer[i]), (HALF, *outer[k]), (HALF + out, *inner[k]), (HALF + out, *inner[i])], [uv(strip, s, t) for s, t in ((0, 0.8), (0.03, 0.8), (0.03, 0.2), (0, 0.2))])
    for k in intakes:
        frame(k + 0.002, k + 0.078, 0.10, 0.40, 0.007, "chrome")
        y0, y1 = place(k + 0.007), place(k + 0.073)
        for i in range(3):  # slats
            z = high(0.18 + 0.075 * i)
            both(p, [(HALF + 0.006, y0, z - 0.010), (HALF + 0.006, y1, z - 0.010), (HALF, y1, z + 0.004), (HALF, y0, z + 0.004)], [uv("buffer", s, t) for s, t in ((0, 0.9), (0.05, 0.9), (0.05, 0.1), (0, 0.1))])
    frame(0.189, 0.226, 0.10, 0.41, 0.006, "chrome", 0.005)
    for side in (-1, 1):
        for k in (0.40, 0.52, 0.64, 0.76):
            turned(p, (side * HALF, place(k), high(0.5)), 0, side, ((0.028, 0, "chrome"), (0.025, 0.006, None)), 10, 8)
        x = side * HALF
        for a, b in ((0.240, 0.268), (0.900, 0.928)):
            for s in (a - 0.0044, b + 0.0046):
                grab_iron(p, (x, place(s), high(0.80)), (x, place(s), high(0.30)), (side * 0.011, 0, 0))
    for a, b in ((0.240, 0.268), (0.900, 0.928)):
        steps(p, place(a), place(b), 0.190, FOOT + 0.01, (0.096, 0.062))
    y0, y1 = -0.70, REAR - 0.012  # gutter
    both(p, [(HALF, y0, EAVE - 0.006), (HALF, y1, EAVE - 0.006), (HALF + 0.007, y1, EAVE), (HALF + 0.007, y0, EAVE)], [uv("dark", s, t) for s, t in ((0, 0.9), (1, 0.9), (1, 0.5), (0, 0.5))])
    both(p, [(HALF + 0.007, y0, EAVE), (HALF + 0.007, y1, EAVE), (HALF - 0.002, y1, EAVE + 0.007), (HALF - 0.002, y0, EAVE + 0.007)], [uv("dark", s, t) for s, t in ((0, 0.3), (1, 0.3), (1, 0.05), (0, 0.05))])


def roof(p, level):
    """Radiator fans, dynamic brake blister, exhaust stacks, hatches and horns."""
    uv, top = p.sheet.uv, PROFILE[-1][1]
    ends = ((-0.40, 0.92, -0.020), (-0.375, 1, 0), (-0.115, 1, 0), (-0.09, 0.92, -0.020)) if level == 0 else ((-0.39, 1, 0), (-0.10, 1, 0))
    ring = ((0.118, 0.492), (0.100, 0.536), (0.050, 0.543), (0, 0.545))
    columns = [(y + 0.5, [(x * k, y, z + (drop if i else 0)) for i, (x, z) in enumerate(ring)]) for y, k, drop in ends]
    if level < 2:
        skin(p, columns, [("vents", 0.95, 0.05), ("equip", 0.10, 0.06), ("equip", 0.06, 0.02)])
    for points, way in ((columns[0][1], 1), (columns[-1][1], -1)) if level < 2 else ():
        face = points + [(-x, y, z) for x, y, z in points[-2::-1]]
        p.face(face[::way], [uv("dark", x, 0.5) for x, _, _ in face[::way]])
    if level == 2:
        p.box(-0.10, -0.39, 0.10, -0.10, 0.49, 0.542, "dark", "equip")
        p.box(-0.055, 0.42, 0.055, 0.88, 0.50, 0.535, "equip", "dark")
        return
    sides = (10, 7)[level]
    roof_fan(p, 0, -0.245, 0.545, 0.050, sides, 0.010)
    for k in range(4):
        roof_fan(p, 0, 0.475 + 0.125 * k, top, 0.054, sides)
    for y in (0.03, 0.26):  # exhaust stacks
        p.box(-0.034, y - 0.045, 0.034, y + 0.045, top - 0.012, top + 0.012, "dark")
        p.box(-0.018, y - 0.032, 0.018, y + 0.032, top + 0.012, top + 0.030, "buffer", "black")
    if level:
        return
    for y0, y1, x in ((0.090, 0.200, 0.062), (0.320, 0.395, 0.062), (0.930, 0.990, 0.050), (-0.500, -0.425, 0.055)):
        p.box(-x, y0, x, y1, top - 0.012, top + 0.007, "equip", "plain_diesel" if y0 < -0.4 else "roof")
    for side in (-1, 1):  # horns on a foot, rails to hold on to
        turned(p, (side * 0.020, -0.735, top + 0.012), 1, -1, ((0.004, -0.060, "chrome"), (0.014, 0, None)), 8, 7)
        grab_iron(p, (side * 0.105, 0.89, 0.501), (side * 0.105, 0.95, 0.501), (side * 0.005, 0, 0.012))
    p.box(-0.026, -0.710, 0.026, -0.690, top - 0.014, top + 0.008, "dark")


def under(p, level):
    """Fuel tank, battery boxes and air tanks between the bogies."""
    y0, y1, x, low = -0.30, 0.10, 0.168, 0.030
    ring = [(x - 0.030, low), (x, low + 0.030), (x, FOOT + 0.003)]
    for a, b, rows in zip(ring, ring[1:], ((1, 0.7), (0.7, 0))):
        for side in (1, -1):
            points = [(side * a[0], y0, a[1]), (side * a[0], y1, a[1]), (side * b[0], y1, b[1]), (side * b[0], y0, b[1])]
            p.panel(points if side > 0 else [points[i] for i in (1, 0, 3, 2)], "tank", rows=rows[::-1])
    for y, way in ((y0, 1), (y1, -1)):
        face = ([(-q, y, z) for q, z in ring[::-1]] + [(q, y, z) for q, z in ring])[::way]
        p.face(face, [p.sheet.uv("tank", 0.01 + (q + x) * 0.05, 0.9 - 7 * (z - low)) for q, _, z in face])
    for side in (-1, 1):
        a, b = sorted((side * 0.168, side * 0.05))
        p.box(a, 0.125, b, 0.225, 0.048, FOOT + 0.003, "dark" if level else "equip")
        if level == 0:
            p.box(a, -0.375, b, -0.320, 0.060, FOOT + 0.003, "equip")
            for z, x in ((0.088, 0.148), (0.050, 0.128)):  # air tanks
                for way in (-1, 1):
                    turned(p, (side * x, 0.308 + way * 0.070, z), 1, way, ((0.021, -0.070, "tank"), (0.021, 0, None)), 11, 7)
            for y in (0.27, 0.35):
                rod(p, (side * 0.152, y, 0.030), (side * 0.172, y, FOOT + 0.004), 0.007, "buffer")
            turned(p, (side * 0.166, -0.20, 0.095), 0, side, ((0.013, 0, "chrome"), (0.010, 0.012, None)), 11, 6)  # filler


def rear_end(p, level):
    """Buffer beam, gangway frame, lamps and rails of the flat back."""
    p.box(-0.150, 0.98, 0.150, REAR + 0.003, 0.078, 0.122, "plain_diesel", open_sides="f")
    if level == 2:
        return
    for side in (-1, 1):
        rail_buffer(p, side * 0.108, REAR + 0.003, 0.099, 1, reach=0.026, sides=(8, 6)[level])
        turned(p, (side * 0.145, REAR, 0.180), 1, 1, ((0.015, -0.01, "chrome"), (0.013, 0.008, None)), 7, (8, 5)[level])
        if level == 0:
            p.box(side * 0.064 - 0.008, REAR - 0.002, side * 0.064 + 0.008, REAR + 0.016, 0.125, 0.452, "black", open_sides="f")
            grab_iron(p, (side * 0.150, REAR, 0.23), (side * 0.150, REAR, 0.37), (0, 0.012, 0))
    if level == 0:
        p.box(-0.072, REAR - 0.002, 0.072, REAR + 0.016, 0.446, 0.462, "black", open_sides="f")
        p.box(-0.060, REAR - 0.002, 0.060, REAR + 0.020, 0.122, 0.130, "dark", "louvres", open_sides="f")
        coupling(p, REAR + 0.003, 0.100, 1, (0.050,))


def build(sheet, level):
    """Streamlined diesel with a raised nose cab."""
    p = docks.Part(sheet)
    shell(p, level)
    front_end(p, level)
    rear_end(p, level)
    roof(p, level)
    under(p, level)
    for y in (-BOGIE, BOGIE):
        bogie(p, level, y)
    body_side(p, level)
    return p
