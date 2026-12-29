"""The model train_steam, built by tools/3d/rolling_stock.py, which also paints its texture."""
from rolling_stock import *
from models.train_diesel import bogie, grab_iron
from models.car_saloon import turned
from models.truck_lorry import skin

REACH = 0.998
AXIS, BOARD = 0.350, 0.240  # middle of the boiler, top of the running boards
FRONT, CHIMNEY = -0.925, -0.825  # smokebox door; the lamp of STEAM_LAMP stands 0.125 ahead of the chimney
DRIVERS, CRANK, WHEEL = (-0.460, -0.275, -0.090, 0.095), (0.012, 0.050), 0.088  # axles; crank pin: ahead of the axle, height
CAB, BACK = 0.135, 0.355
T0, T1 = 0.400, 0.955  # tender body
ROOF = ((0.182, 0.505), (0.160, 0.536), (0.090, 0.558), (0, 0.566))


def boiler(p, level):
    sides = (14, 10, 6)[level]
    r = 0.130
    stations = [(FRONT, r - 0.004, AXIS), (-0.70, r - 0.004, AXIS), (-0.699, r, AXIS), (0.0, r + 0.010, AXIS), (CAB + 0.01, r + 0.010, AXIS)]
    skip = {14: (6, 7), 10: (4, 5), 6: ()}[sides]
    barrel(p, stations if level == 0 else [stations[0], stations[2], stations[4]] if level == 1 else [stations[0], stations[4]], ("steam", 0, 0, 0.545, 1), sides, skip=skip)
    door = ((0.126, 0), (0.118, 0.012), (0.050, 0.028)) if level == 0 else ((0.126, 0), (0.100, 0.018)) if level == 1 else ((0.126, 0),)
    roundel(p, (0, FRONT, AXIS), 1, -1, door, 1, sides, start=math.pi)
    top = AXIS + r
    sides = (10, 8, 5)[level]
    if level < 2:
        revolve(p, 0, CHIMNEY, ((0.056, top - 0.020), (0.040, top + 0.012), (0.037, 0.584), (0.046, 0.588), (0.046, 0.600), (0.034, 0.600), (0.034, 0.580)), sides, "dark", "black")
    else:
        revolve(p, 0, CHIMNEY, ((0.044, top - 0.020), (0.044, 0.600)), sides, "dark", "black")
    casing(p, level, top)
    if level == 2:
        return
    x, y, z = STEAM_LAMP[1]
    p.box(-0.014, y + 0.004, 0.014, y + 0.030, AXIS + 0.10, z, "dark")
    head_lamp(p, x, y, z, (8, 5)[level])
    for way in (-1, 1):  # smoke deflectors
        a, b = sorted((way * 0.166, way * 0.173))
        if level == 0:
            prism(p, a, b, [(-0.930, BOARD), (-0.700, BOARD), (-0.700, 0.440), (-0.735, 0.490), (-0.915, 0.490), (-0.930, 0.470)], "enamel", "chrome")
            for z in (0.31, 0.43):
                rod(p, (way * 0.168, -0.80, z), (way * 0.120, -0.80, z), 0.010, "dark")
        else:
            block(p, a, -0.925, b, -0.710, BOARD, 0.485, ("steam", 0.905, 0.1, 0.995, 0.8))
    for way in (-1, 1):
        rod(p, (way * 0.128, -0.90, 0.408), (way * 0.140, CAB, 0.408), 0.007, "chrome")  # handrail
        rod(p, (way * 0.090, -0.760, 0.420), (way * 0.155, -0.740, BOARD), 0.034, "enamel")  # steam pipe to the cylinder
    if level:
        return
    for x in (-0.024, 0.024):  # safety valves and whistle
        revolve(p, x, 0.035, ((0.011, top), (0.011, top + 0.036)), 6, "chrome")
    rod(p, (0.05, 0.105, top - 0.02), (0.05, 0.105, top + 0.045), 0.009, "chrome")
    for way in (-1, 1):
        rod(p, (way * 0.056, -0.330, top + 0.004), (way * 0.116, -0.450, 0.415), 0.012, "enamel")  # steam and sand pipes
        rod(p, (way * 0.116, -0.450, 0.415), (way * 0.120, -0.70, 0.415), 0.012, "enamel")
        for y in (-0.545,):
            rod(p, (way * 0.054, y, top + 0.012), (way * 0.105, y + 0.01, AXIS + 0.099), 0.007, "dark")
            rod(p, (way * 0.105, y + 0.01, AXIS + 0.099), (way * 0.138, y + 0.02, AXIS + 0.02), 0.007, "dark")
            rod(p, (way * 0.138, y + 0.02, AXIS + 0.02), (way * 0.140, y + 0.02, BOARD), 0.007, "dark")
        rod(p, (way * 0.148, -0.03, 0.258), (way * 0.148, 0.11, 0.258), 0.034, "tank")
    # pump on the left, air pump on the right
    for x, y in ((-0.152, -0.44), (0.152, -0.60)):
        revolve(p, x, y, ((0.020, BOARD), (0.020, BOARD + 0.034), (0.012, BOARD + 0.038), (0.019, BOARD + 0.054), (0.019, BOARD + 0.088)), 6, "tank")


def casing(p, level, top):
    """One long cover over the domes and the pipes between them, sloped at both ends."""
    foot = top - 0.024
    shape = ((0.062, 0), (0.056, 0.60), (0.036, 0.92), (0, 1)) if level == 0 else ((0.062, 0), (0.050, 0.75), (0, 1))
    stations = ((-0.725, 0.45), (-0.670, 1), (-0.170, 1), (-0.110, 0.45))
    rings = [[(x, y, foot + 0.080 * high * z) for x, z in shape] for y, high in stations]
    skin(p, [(0.3 + ring[0][1], ring) for ring in rings], [("enamel", 0.95, 0.6), ("enamel", 0.6, 0.3), ("enamel", 0.3, 0.1)][:len(shape) - 1])
    for ring, way in ((rings[0], -1), (rings[-1], 1)):
        points = [(-way * x, y, z) for x, y, z in ring] + [(way * x, y, z) for x, y, z in ring[-2::-1]]
        p.face(points, [p.sheet.uv("enamel", 0.5 + x, 0.9 - (z - foot) * 8) for x, _, z in points])


def head_lamp(p, x, y, z, sides):
    """Round head lamp facing forward, lit at night."""
    turned(p, (x, y, z), 1, -1, ((0.010, -0.034, "chrome"), (0.026, -0.012, "chrome"), (0.021, -0.002, None)) if sides > 6 else ((0.010, -0.034, "chrome"), (0.026, 0, None)), 6, sides)


def gear(p, level):
    """Frame, running boards, wheels, cylinders and rods."""
    p.box(-0.095, -0.94, 0.095, CAB + 0.02, 0.060, 0.235, "dark")
    p.box(-0.110, CAB + 0.02, 0.110, 0.37, 0.080, 0.165, "dark")
    for way in (-1, 1):
        a, b = sorted((way * 0.100, way * 0.180))
        p.box(a, -0.93, b, CAB, BOARD - 0.012, BOARD, "enamel", "louvres")
        if level == 0:
            p.box(min(way * 0.178, way * 0.182), -0.934, max(way * 0.178, way * 0.182), CAB + 0.004, BOARD - 0.024, BOARD + 0.002, "chrome")
    outer, r = 0.140, WHEEL
    sides = (12, 9, 6)[level]
    for way in (-1, 1):
        for y in DRIVERS:
            roundel(p, (way * outer, y, r), 0, way, ((r, 0),), 0, sides, (0.024, "buffer") if level == 0 else None)
        for y, small in ((-0.805, 0.046), (-0.635, 0.046), (0.262, 0.056)):
            roundel(p, (way * (outer - 0.004), y, small), 0, way, ((small, 0),), 7, (9, 7, 5)[level], (0.020, "buffer") if level == 0 else None)
        if level == 2:
            block(p, min(way * 0.110, way * 0.182), -0.79, max(way * 0.110, way * 0.182), -0.65, 0.070, 0.205, ("steam", 0.905, 0.1, 0.995, 0.8))
            p.box(min(way * 0.142, way * 0.154), DRIVERS[0], max(way * 0.142, way * 0.154), DRIVERS[-1], 0.042, 0.058, "chrome")
            continue
        n = (8, 6)[level]
        for z, x, radius, y0, y1 in ((0.104, 0.156, 0.040, -0.790, -0.650), (0.176, 0.152, 0.026, -0.805, -0.635)):  # cylinder and valve chest
            barrel(p, [(y0, radius, z), (y1, radius, z)], ("steam", 0.905, 0.05, 0.995, 0.88), n, way * x)
            for y, face in ((y0, -1), (y1, 1)):
                roundel(p, (way * x, y, z), 1, face, ((radius, 0),) if level else ((radius, 0), (radius * 0.6, 0.010)), 1, n, start=math.pi)
        block(p, min(way * 0.090, way * 0.186), -0.785, max(way * 0.090, way * 0.186), -0.655, 0.120, BOARD - 0.010, ("steam", 0.905, 0.1, 0.995, 0.8), "t")
        dy, pin = CRANK
        x = way * 0.151
        p.bar((x, DRIVERS[0] - 0.016 + dy, pin), (x, DRIVERS[-1] + 0.016 + dy, pin), 0.008, "chrome", 0.016)
        x = way * 0.162
        p.bar((x, -0.570, 0.104), (x, DRIVERS[2] + dy, pin), 0.008, "chrome", 0.017)
        rod(p, (way * 0.156, -0.650, 0.104), (way * 0.156, -0.570, 0.104), 0.012, "chrome")
        if level:
            continue
        for y in DRIVERS:
            turned(p, (way * 0.148, y + dy, pin), 0, way, ((0.014, 0.010, None),), 8, 6)
        p.box(way * 0.156 - 0.012, -0.585, way * 0.156 + 0.012, -0.550, 0.086, 0.122, "buffer")  # crosshead and its slide
        for a, b in (((-0.635, 0.176), (-0.500, 0.176)), ((-0.500, 0.205), (-0.500, 0.128)), ((-0.345, 0.205), (-0.345, 0.125)),
                     ((-0.345, 0.125), (DRIVERS[2] + 0.03, 0.090)), ((DRIVERS[2] + 0.03, 0.090), (DRIVERS[2] + dy, pin)), ((-0.568, 0.095), (-0.500, 0.128))):  # valve gear
            rod(p, (way * 0.172, *a), (way * 0.172, *b), 0.009, "chrome")


def front(p, level):
    """Platform, plough, buffers and lamps at the front."""
    p.box(-0.160, -0.966, 0.160, -0.880, 0.110, 0.128, "dark", "louvres")
    ends(p, level, REACH, "oxide", (180,))
    if level == 2:
        return
    prism(p, -0.130, 0.130, [(-0.968, 0.030), (-0.900, 0.030), (-0.900, 0.080), (-0.945, 0.080)], "dark")
    for way in (-1, 1):  # sloping plates from the platform up to the running boards
        a, b = sorted((way * 0.100, way * 0.178))
        p.panel([(a, -0.965, 0.127), (b, -0.965, 0.127), (b, -0.930, BOARD), (a, -0.930, BOARD)], "enamel")
        if level == 0:
            turned(p, (way * 0.140, -0.968, 0.146), 1, -1, ((0.013, -0.022, "chrome"), (0.013, 0, None)), 6, 6)
            grab_iron(p, (way * 0.090, -0.955, 0.128), (way * 0.090, -0.955, 0.190), (0, -0.006, 0))
            for z in (0.055,):
                p.box(way * 0.166 - 0.012, -0.925, way * 0.166 + 0.012, -0.880, z - 0.005, z, "dark", "louvres")
            rod(p, (way * 0.168, -0.900, 0.05), (way * 0.168, -0.900, 0.112), 0.008, "dark")


def cab(p, level):
    uv = p.sheet.uv
    crown = ROOF if level < 2 else (ROOF[0], ROOF[2], ROOF[3])
    side(p, [(0.182, CAB, 0.160), (0.182, BACK, 0.160), (0.182, BACK, 0.505), (0.182, CAB, 0.505)], ("steam", 0.802, 0.02, 0.898, 0.99), CAB, BACK, 0.160, 0.505)
    skin(p, [(s, [(x + 0.006 * (i == 0), y, z) for i, (x, z) in enumerate(crown)]) for s, y in ((0.1, CAB - 0.012), (0.3, BACK + 0.035))], [("dark", 0.9, 0.5), ("dark", 0.5, 0.2), ("dark", 0.2, 0.05)][:len(crown) - 1])
    for y, way, z0 in ((CAB, 1, 0.160), (BACK, -1, 0.160), (CAB - 0.012, 1, 0.505), (BACK + 0.035, -1, 0.505)):  # front, back, and the two gables of the roof
        ring = ([(0.182, z0)] if z0 < 0.5 else []) + [(x + 0.006 * (i == 0 and z0 > 0.5), z) for i, (x, z) in enumerate(crown)]
        if z0 > 0.5 and level == 2:
            continue
        ring = [(-x, z) for x, z in ring] + [q for q in ring[::-1] if q[0] > 0]
        ring = ring if way < 0 else ring[::-1]
        p.face([(x, y, z) for x, z in ring], [uv("enamel" if way > 0 else "dark", x, 0.5 - z * 0.3) for x, z in ring])
    if level == 2:
        return
    for way in (-1, 1):  # windows beside the boiler, doorway at the back
        a, b = sorted((way * 0.148, way * 0.174))
        p.panel([(a, CAB - 0.003, 0.405), (b, CAB - 0.003, 0.405), (b, CAB - 0.003, 0.495), (a, CAB - 0.003, 0.495)], "glass")
        a, b = sorted((way * 0.030, way * 0.120))
        p.panel([(b, BACK + 0.003, 0.390), (a, BACK + 0.003, 0.390), (a, BACK + 0.003, 0.490), (b, BACK + 0.003, 0.490)], "glass")
    p.box(-0.140, BACK - 0.01, 0.140, T0 + 0.02, 0.130, 0.152, "dark", "louvres")  # plate over the joint
    if level:
        return
    p.box(-0.050, 0.180, 0.050, 0.300, 0.555, 0.574, "dark")  # hatch in the roof
    for way in (-1, 1):
        a, b = sorted((way * 0.182, way * 0.192))
        p.box(a, 0.190, b, 0.330, 0.352, 0.360, "chrome", open_sides="l" if way > 0 else "r")
        p.box(a, 0.186, b, 0.335, 0.470, 0.476, "enamel", open_sides="l" if way > 0 else "r")
        rod(p, (way * 0.188, BACK + 0.012, 0.165), (way * 0.188, BACK + 0.012, 0.350), 0.007, "chrome")
        for z in (0.125, 0.085):
            p.box(way * 0.172 - 0.012, BACK - 0.040, way * 0.172 + 0.012, BACK + 0.012, z - 0.005, z, "dark", "louvres")
        rod(p, (way * 0.174, BACK - 0.014, 0.080), (way * 0.174, BACK - 0.014, 0.165), 0.008, "dark")


def tender(p, level):
    uv = p.sheet.uv
    low, deck, high, wall = 0.138, 0.450, 0.492, 0.735  # foot, top of the tank, top of the bunker and its back end
    outline = [(T0, low), (T1, low), (T1, deck), (wall + 0.030, deck), (wall, high), (T0, high)]
    side(p, [(0.182, y, z) for y, z in outline], ("steam", 0.553, 0.02, 0.797, 0.99), T0, T1, low, high)
    tex = [uv("steam", *q) for q in ((0.56, 0.99), (0.70, 0.99), (0.70, 0.02), (0.56, 0.02))]
    p.face([(-0.182, T0, low), (0.182, T0, low), (0.182, T0, high), (-0.182, T0, high)], tex)
    p.face([(0.182, T1, low), (-0.182, T1, low), (-0.182, T1, deck), (0.182, T1, deck)], tex)
    p.panel([(0.182, wall + 0.030, deck), (0.182, T1, deck), (-0.182, T1, deck), (-0.182, wall + 0.030, deck)], "enamel")
    p.panel([(0.182, wall + 0.030, deck), (-0.182, wall + 0.030, deck), (-0.182, wall, high), (0.182, wall, high)], "enamel")
    heap(p, "coal", 0.166, T0 + 0.016, wall - 0.012, high - 0.004, 0.058, *((6, 6, 1), (4, 4, 1), (2, 2, 1))[level])
    for x0, y0, x1, y1 in ((-0.184, T0 - 0.002, -0.162, wall), (0.162, T0 - 0.002, 0.184, wall), (-0.162, T0 - 0.002, 0.162, T0 + 0.020), (-0.162, wall - 0.016, 0.162, wall)):
        block(p, x0, y0, x1, y1, high - 0.010, high + 0.004, ("steam", 0.57, 0.03, 0.70, 0.12))
    p.box(-0.110, T0 + 0.02, 0.110, 0.94, 0.075, low + 0.002, "dark")
    ends(p, level, REACH, "oxide", (0,))
    if level == 2:
        return
    p.box(-0.070, 0.82, 0.070, 0.90, deck, deck + 0.024, "enamel")  # water hatch
    if level:
        return
    for x in (-0.120, 0.120):
        revolve(p, x, 0.80, ((0.016, deck), (0.016, deck + 0.030)), 6, "dark")
    turned(p, (0, T1 - 0.004, deck + 0.026), 1, 1, ((0.008, -0.030, "chrome"), (0.020, 0, None)), 6, 8)
    ladder(p, (0.140, T1 + 0.010, 0.130), (0.140, T1 + 0.010, deck + 0.020), (-0.048, 0, 0), 5)
    grab_iron(p, (-0.060, T1, 0.36), (-0.150, T1, 0.36), (0, 0.012, 0))
    for way in (-1, 1):
        turned(p, (way * 0.155, T1, 0.200), 1, 1, ((0.013, -0.002, "chrome"), (0.011, 0.010, None)), 7, 6)
        grab_iron(p, (way * 0.182, T0 + 0.012, 0.19), (way * 0.182, T0 + 0.012, 0.36), (way * 0.010, 0, 0))
        railing(p, [(way * 0.172, 0.790, deck), (way * 0.172, 0.940, deck)], 0.034)


def build(sheet, level):
    """Large steam engine with four coupled axles, smoke deflectors and a bogie tender."""
    p = docks.Part(sheet)
    boiler(p, level)
    gear(p, level)
    front(p, level)
    cab(p, level)
    tender(p, level)
    for y in (0.535, 0.812):
        bogie(p, level, y, (-0.066, 0.066), 0.050, 0.160, 0.112, sides=(6, 6, 5)[level])
    return p
