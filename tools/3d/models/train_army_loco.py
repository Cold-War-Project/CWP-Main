"""The model train_army_loco, built by tools/3d/rolling_stock.py, which also paints its texture."""
from rolling_stock import *
from models.car_saloon import turned
from models.train_diesel import bogie, grab_iron, raised, roof_fan, steps
from models.truck_lorry import skin

REACH = 0.998
FLOOR, END = 0.150, 0.955  # running boards all round, and their ends
NOSE, CAB, HOOD = (-0.925, -0.600), (-0.600, -0.320), (-0.320, 0.915)  # short bonnet, cab, engine bonnet
HALF, CREST = 0.112, 0.470  # engine bonnet
CABIN = ((0.176, FLOOR), (0.176, 0.440), (0.162, 0.486), (0.100, 0.514), (0, 0.522))
AREA = ("army", 0.602, 0.0, 0.998, 1.0)


def bonnet(p, level, y0, y1, half, top, area):
    """Casing with rounded shoulders; its doors are painted."""
    uv, strip = p.sheet.uv, "olive"
    shoulder = top - 0.034
    side(p, [(half, y0, FLOOR), (half, y1, FLOOR), (half, y1, shoulder), (half, y0, shoulder)], area, y0, y1, FLOOR, shoulder)
    ring = [(half, shoulder), (half - 0.014, top - 0.010), (half - 0.044, top), (0, top)] if level < 2 else [(half, shoulder), (half - 0.030, top), (0, top)]
    skin(p, [(y * 0.5 + 0.5, [(x, y, z) for x, z in ring]) for y in (y0, y1)], [(strip, 0.3, 0.1)] + [(strip, 0.6, 0.3)] * (len(ring) - 2))
    ring = [(half, FLOOR)] + ring
    outline = [(-x, z) for x, z in ring] + [q for q in ring[::-1] if q[0] > 0]
    for y, way in ((y0, -1), (y1, 1)):
        p.face([(x, y, z) for x, z in outline[::way]], [uv(strip, 0.5 + x * way, 0.9 - 0.8 * (z - FLOOR) / (top - FLOOR)) for x, z in outline[::way]])


def cab(p, level):
    uv = p.sheet.uv
    y0, y1 = CAB
    ring = CABIN if level < 2 else (CABIN[0], CABIN[1], CABIN[3], CABIN[4])
    skin(p, [(y, [(x, y, z) for x, z in ring]) for y in (y0, y1)], [("olive", 0.95, 0.1)] + [("olive", 0.5, 0.2)] * (len(ring) - 2))
    outline = [(-x, z) for x, z in ring] + [q for q in ring[::-1] if q[0] > 0]
    for y, way in ((y0, -1), (y1, 1)):
        p.face([(x, y, z) for x, z in outline[::way]], [uv("olive", 0.5 + x, 0.95 - 0.8 * (z - FLOOR) / 0.38) for x, z in outline[::way]])
    glass = [uv("glass", *q) for q in ((0.47, 1), (0.60, 1), (0.60, 0), (0.47, 0))]
    for a, b in ((-0.575, -0.475), (-0.455, -0.345)):  # side windows
        both(p, [(0.1775, a, 0.355), (0.1775, b, 0.355), (0.1775, b, 0.440), (0.1775, a, 0.440)], glass)
    for y, way, low in ((y0 - 0.002, -1, 0.385), (y1 + 0.002, 1, 0.400)):  # windscreens above the bonnets
        for x0, x1 in ((-0.150, -0.012), (0.012, 0.150)) if way < 0 else ((-0.166, -0.118), (0.118, 0.166)):
            a, b = (x0, x1) if way < 0 else (x1, x0)
            p.face([(a, y, low), (b, y, low), (b, y, 0.468 if way < 0 else 0.455), (a, y, 0.468 if way < 0 else 0.455)], glass)
    if level:
        return
    for a, b, z0, z1 in ((-0.575, -0.475, 0.355, 0.440), (-0.455, -0.345, 0.355, 0.440)):  # frames
        for c, d, e, f in ((a - 0.005, b + 0.005, z0 - 0.006, z0), (a - 0.005, b + 0.005, z1, z1 + 0.006), (a - 0.005, a, z0, z1), (b, b + 0.005, z0, z1)):
            for way in (-1, 1):
                x0, x1 = sorted((way * 0.175, way * 0.182))
                p.box(x0, c, x1, d, e, f, "olive", open_sides="l" if way > 0 else "r")
    p.box(-0.168, y0 - 0.022, 0.168, y0 + 0.01, 0.472, 0.479, "olive")  # peak over the windscreen
    for way in (-1, 1):
        rod(p, (way * 0.050, y0 - 0.006, 0.386), (way * 0.090, y0 - 0.006, 0.440), 0.006, "black")
        turned(p, (way * 0.050, y0 - 0.020, 0.530), 1, -1, ((0.004, -0.060, "chrome"), (0.014, 0, None)), 8, 6)  # horns
        for y in (-0.330, -0.592):
            grab_iron(p, (way * 0.176, y, 0.190), (way * 0.176, y, 0.330), (way * 0.010, 0, 0))
    p.box(-0.060, -0.52, 0.060, -0.40, 0.514, 0.532, "equip")


def deck(p, level):
    """Running boards with sills, railings, steps, tank and ends."""
    p.box(-0.182, -END, 0.182, END, FLOOR - 0.034, FLOOR, "olive", "louvres")
    ends(p, level, REACH, "olive")
    x, y0, y1 = 0.166, -0.300, 0.170
    ring = [(-x + 0.028, 0.034), (x - 0.028, 0.034), (x, 0.060), (x, 0.118), (-x, 0.118), (-x, 0.060)]
    for i in (1, 2, 4, 5):
        (a, b), (c, d) = ring[i], ring[(i + 1) % 6]
        p.panel([(a, y0, b), (a, y1, b), (c, y1, d), (c, y0, d)], "tank")
    for y, way in ((y0, 1), (y1, -1)):
        p.face([(u, y, v) for u, v in ring[::way]], [p.sheet.uv("tank", 0.02 + 0.05 * u, 0.9 - 7 * (v - 0.034)) for u, v in ring[::way]])
    if level == 2:
        return
    for turn in (0, 180):  # plough under the buffer beam
        p.at(turn=turn)
        p.panel([(0.150, END + 0.020, 0.028), (-0.150, END + 0.020, 0.028), (-0.150, END + 0.004, 0.080), (0.150, END + 0.004, 0.080)], "olive")
        p.panel([(-0.150, END + 0.016, 0.028), (0.150, END + 0.016, 0.028), (0.150, END, 0.080), (-0.150, END, 0.080)], "dark")
        for way in (-1, 1):
            turned(p, (way * 0.150, END, FLOOR + 0.004), 1, 1, ((0.015, -0.014, "chrome"), (0.013, 0.006, None)), 6 if turn else 7, (7, 5)[level])
    p.at()
    top = 0.082
    for way in (-1, 1):
        for path in ([(way * 0.176, y, FLOOR) for y in ((-0.300, 0.0, 0.300, 0.600, 0.900) if level == 0 else (-0.300, 0.300, 0.900))], [(way * 0.176, y, FLOOR) for y in (-0.900, -0.620)]):
            if level == 0:
                railing(p, path, top, "chrome")
            else:
                rod(p, (path[0][0], path[0][1], FLOOR + top), (path[-1][0], path[-1][1], FLOOR + top), 0.009, "chrome")
                for a, b, c in path:
                    rod(p, (a, b, c), (a, b, c + top), 0.009, "chrome")
    for turn in (0, 180) if level else ():
        p.at(turn=turn)
        for way in (-1, 1):
            for x in (0.176, 0.050):
                rod(p, (way * x, 0.948, FLOOR), (way * x, 0.948, FLOOR + top), 0.009, "chrome")
            rod(p, (way * 0.176, 0.948, FLOOR + top), (way * 0.050, 0.948, FLOOR + top), 0.009, "chrome")
    p.at()
    if level:
        return
    for turn in (0, 180):
        p.at(turn=turn)
        for way in (-1, 1):
            railing(p, [(way * 0.176, 0.948, FLOOR), (way * 0.050, 0.948, FLOOR)], top)
    p.at()
    for y in (-0.945, 0.900):
        steps(p, y, y + 0.045, 0.188, FLOOR - 0.02, (0.092, 0.056))
    for way in (-1, 1):
        for y in (0.205, -0.335):
            a, b = sorted((way * 0.168, way * 0.080))
            p.box(a, y, b, y + 0.030 + 0.06 * (y > 0), 0.062, 0.118, "equip")


def on_top(p, level):
    """Fans, exhaust, camouflage net on the bonnet, stowage on the short one."""
    sides = (10, 7)[level] if level < 2 else 0
    if level == 2:
        p.box(-0.060, 0.55, 0.060, 0.88, CREST - 0.004, CREST + 0.014, "equip", "dark")
        p.box(-0.022, 0.02, 0.022, 0.13, CREST - 0.004, CREST + 0.034, "dark")
        p.box(-0.080, -0.26, 0.080, -0.06, CREST - 0.004, CREST + 0.030, "tilt")
        return
    for y in (0.590, 0.720, 0.850):
        roof_fan(p, 0, y, CREST, 0.056, sides, 0.012)
    p.box(-0.032, 0.010, 0.032, 0.150, CREST - 0.004, CREST + 0.012, "dark")
    for y in (0.045, 0.115):
        p.box(-0.018, y - 0.022, 0.018, y + 0.022, CREST + 0.012, CREST + 0.038, "buffer", "black")
    p.box(-0.040, 0.240, 0.040, 0.480, CREST - 0.004, CREST + 0.014, "equip", "vents")
    # rolled net under straps
    for x, z in ((-0.045, 0.020), (0.045, 0.020)):
        barrel(p, [(-0.285, 0.026, CREST + z), (-0.060, 0.026, CREST + z)], ("tilt", 0.0, 0.05, 0.25, 0.5), (8, 5)[level], x)
        for y, way in ((-0.285, -1), (-0.060, 1)):
            ring = [(x + 0.026 * math.sin(2 * math.pi * k / 8), CREST + z + 0.026 * math.cos(2 * math.pi * k / 8)) for k in range(8)] if level == 0 else [(x + a * 0.026, CREST + z + b * 0.026) for a, b in ((0, 1), (0.95, 0.3), (0.6, -0.8), (-0.6, -0.8), (-0.95, 0.3))]
            p.face([(a, y, b) for a, b in ring[::way]], [p.sheet.uv("tilt", 0.1 + a, 0.5) for a, _ in ring[::way]])
    if level:
        return
    for y in (-0.240, -0.105):
        rod(p, (-0.080, y, CREST + 0.048), (0.080, y, CREST + 0.048), 0.008, "black")
        for way in (-1, 1):
            rod(p, (way * 0.080, y, CREST + 0.046), (way * 0.100, y, CREST - 0.010), 0.008, "black")
    p.box(-0.070, -0.850, 0.070, -0.690, 0.372, 0.392, "tilt")
    for y in (0.200, 0.520):
        for way in (-1, 1):
            grab_iron(p, (way * 0.070, y - 0.02, CREST - 0.002), (way * 0.070, y + 0.02, CREST - 0.002), (0, 0, 0.014))


def nose(p, level):
    """Lamp, door and grab rails of the short bonnet."""
    x, y, z = ARMY_LAMP[1]
    sides = (10, 7, 5)[level]
    turned(p, (x, y, z), 1, -1, ((0.028, -0.020, "chrome"), (0.030, 0.004, "chrome"), (0.025, 0, None)) if level == 0 else ((0.029, -0.020, "chrome"), (0.029, 0, None)), 6, sides)
    turned(p, (x, HOOD[1] + 0.012, 0.400), 1, 1, ((0.024, -0.014, "chrome"), (0.024, 0, None)), 6, sides)
    if level == 2:
        return
    y1 = HOOD[1]
    raised(p, [(0.080, y1, 0.175), (-0.080, y1, 0.175), (-0.080, y1, 0.350), (0.080, y1, 0.350)], 0.006, "vents", "olive")
    raised(p, [(-0.045, NOSE[0], 0.165), (0.045, NOSE[0], 0.165), (0.045, NOSE[0], 0.285), (-0.045, NOSE[0], 0.285)], 0.005, "olive", "dark")
    if level:
        return
    for way in (-1, 1):
        grab_iron(p, (way * 0.080, NOSE[0], 0.180), (way * 0.080, NOSE[0], 0.300), (0, -0.012, 0))


def build(sheet, level):
    """Olive road switcher with a low nose, railings and stowed camouflage nets."""
    p = docks.Part(sheet)
    bonnet(p, level, *NOSE, 0.112, 0.372, ("army", 0.604, 0.0, 0.70, 1.0))
    bonnet(p, level, *HOOD, HALF, CREST, AREA)
    cab(p, level)
    deck(p, level)
    on_top(p, level)
    nose(p, level)
    for y in (-0.610, 0.610):
        bogie(p, level, y, (-0.145, 0, 0.145), 0.055, 0.166, 0.110, sides=(9, 6, 5)[level])
    return p
