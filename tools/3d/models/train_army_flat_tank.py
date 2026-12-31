"""The model train_army_flat_tank, built by tools/3d/rolling_stock.py, which also paints its texture."""
from rolling_stock import *
from models.car_saloon import turned
from models.train_diesel import bogie

REACH = 0.699
OUTER, INNER = 0.164, 0.108  # tracks
WHEELS = [-0.245 + 0.105 * k for k in range(6)]
TURRET = [(-0.050, -0.165), (0.050, -0.165), (0.112, -0.080), (0.118, 0.030), (0.092, 0.120), (0.050, 0.150), (-0.050, 0.150), (-0.092, 0.120), (-0.118, 0.030), (-0.112, -0.080)]


def gun_tube(p, y0, y1, r, z, sides, strip="olive"):
    barrel(p, [(y0, r * 0.92, z), (y1, r, z)], (strip, 0.1, 0.1, 0.4, 0.9), sides)


def battle_tank(p, level):
    """Main battle tank of the 1960s with a cast turret; faces -y, tracks on z = 0."""
    uv = p.sheet.uv
    track = [(-0.290, 0.0), (0.300, 0.0), (0.350, 0.055), (0.340, 0.096), (-0.335, 0.096), (-0.350, 0.062)]
    for way in (-1, 1):
        a, b = sorted((way * OUTER, way * INNER))
        prism(p, a, b, track, "black", "track", skip=(0, 3 if level < 2 else 0, "l" if way > 0 else "r"))
        if level < 2:
            for y in WHEELS:
                roundel(p, (way * (OUTER + 0.001), y, 0.046), 0, way, ((0.040, 0.004 if level == 0 else 0),), 6, (10, 6)[level], (0.004, "track") if level == 0 else None)
            for y in (-0.318, 0.322):
                roundel(p, (way * (OUTER + 0.001), y, 0.064), 0, way, ((0.028, 0.003),), 6, (8, 5)[level])
            p.box(a - 0.004 * (way < 0), -0.355, b + 0.004 * (way > 0), 0.360, 0.092, 0.100, "olive")  # mudguard
        else:
            p.panel([(way * (OUTER + 0.002), -way * 0.28, 0.02), (way * (OUTER + 0.002), way * 0.28, 0.02), (way * (OUTER + 0.002), way * 0.28, 0.08), (way * (OUTER + 0.002), -way * 0.28, 0.08)], "armour")
    hull = [(-0.300, 0.028), (0.330, 0.028), (0.352, 0.080), (0.342, 0.132), (-0.184, 0.132), (-0.372, 0.080)]
    prism(p, -INNER, INNER, hull, "armour", skip=(0,))
    upper = [(-0.262, 0.098), (0.345, 0.098), (0.335, 0.139), (-0.178, 0.139)]
    prism(p, -0.158, 0.158, upper, "armour", skip=(0,))
    rows = [(0.138, 0.94), (0.168, 1.0), (0.206, 0.72)] if level < 2 else [(0.138, 1.0), (0.206, 0.76)]
    plan = TURRET if level < 2 else [TURRET[k] for k in (0, 1, 3, 5, 6, 8)]
    for (z0, f0), (z1, f1) in zip(rows, rows[1:]):
        for k, (a, b) in enumerate(zip(plan, plan[1:] + plan[:1])):
            p.panel([(a[0] * f0, a[1] * f0, z0), (b[0] * f0, b[1] * f0, z0), (b[0] * f1, b[1] * f1, z1), (a[0] * f1, a[1] * f1, z1)], "armour", 0.07 * k)
    z, f = rows[-1]
    p.face([(x * f, y * f, z) for x, y in plan], [uv("armour", 0.3 + x, 0.5 + y * 2) for x, y in plan])
    p.box(-0.034, -0.190, 0.034, -0.130, 0.150, 0.196, "tilt")  # canvas over the mantlet
    gun_tube(p, -0.520, -0.180, 0.0115, 0.174, (8, 5, 3)[level])
    if level == 2:
        return
    sides = (9, 6)[level]
    gun_tube(p, -0.400, -0.330, 0.0165, 0.174, sides)  # fume extractor
    for y, way, r in ((-0.520, -1, 0.0105), (-0.400, -1, 0.0155), (-0.330, 1, 0.0165)) if level == 0 else ((-0.520, -1, 0.0105),):
        ring = [(r * math.cos(2 * math.pi * k / sides), 0.174 + r * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
        p.face([(x, y, z) for x, z in (ring if way < 0 else ring[::-1])], [uv("black", 0.1, 0.8)] * sides)
    for x, y, r, high in ((-0.046, 0.020, 0.032, 0.020), (0.044, 0.010, 0.027, 0.010)):  # cupola and hatch
        revolve(p, x, y, ((r, 0.200), (r, 0.206 + high), (r * 0.8, 0.210 + high)), sides, "olive")
    p.box(-0.135, 0.110, 0.135, 0.175, 0.150, 0.186, "tilt")  # rolled canvas on the bustle
    p.box(-0.090, 0.215, 0.090, 0.310, 0.136, 0.146, "olive", "vents")
    if level:
        return
    for way in (-1, 1):
        for y, long in ((-0.150, 0.110), (0.020, 0.140), (0.190, 0.120)):  # stowage on the mudguards
            a, b = sorted((way * 0.120, way * 0.166))
            p.box(a, y, b, y + long, 0.100, 0.146 if y < 0.1 else 0.150, "olive")
        turned(p, (way * 0.070, -0.345, 0.120), 1, -1, ((0.004, -0.016, "olive"), (0.012, 0, None)), 6, 7)
        rod(p, (way * 0.060, 0.352, 0.108), (way * 0.060, 0.362, 0.075), 0.012, "buffer")
        barrel(p, [(0.352, 0.022, 0.118), (0.392, 0.022, 0.118)], ("olive", 0.1, 0.1, 0.3, 0.9), 8, way * 0.090)  # fuel drums behind
        roundel(p, (way * 0.090, 0.392, 0.118), 1, 1, ((0.022, 0),), 3, 8)
    p.box(0.052, -0.158, 0.092, -0.128, 0.182, 0.218, "olive")  # searchlight
    p.panel([(0.055, -0.1595, 0.185), (0.089, -0.1595, 0.185), (0.089, -0.1595, 0.215), (0.055, -0.1595, 0.215)], "black")
    rod(p, (-0.046, -0.010, 0.232), (-0.046, -0.095, 0.246), 0.009, "black")  # machine gun
    rod(p, (0.070, 0.090, 0.200), (0.076, 0.100, 0.330), 0.005, "black")  # aerial


def build(sheet, level):
    """Flat wagon with a battle tank held by chocks and chains, and stores behind it."""
    p = docks.Part(sheet)
    flat(p, level, REACH, "olive", pockets=7)
    p.at(0, -0.080, DECK)
    battle_tank(p, level)
    p.at()
    if level < 2:
        for way in (-1, 1):
            for y, turn in ((-0.405, 1), (0.255, -1)):  # chocks
                ring = [(y, DECK), (y + turn * 0.050, DECK), (y + turn * 0.050, DECK + 0.034)]
                prism(p, *sorted((way * 0.105, way * 0.172)), ring if turn > 0 else ring[::-1], "planks")
    for x0, y0, x1, y1, high, strip in ((-0.150, 0.360, -0.010, 0.500, 0.085, "olive"), (0.010, 0.345, 0.150, 0.480, 0.062, "planks"), (-0.150, 0.520, 0.150, 0.630, 0.070, "tilt")):
        p.box(x0, y0, x1, y1, DECK, DECK + high, strip)
    if level == 0:
        for way in (-1, 1):
            for a, b in (((0.090, -0.440, 0.215), (0.176, -0.560, DECK)), ((0.090, 0.270, 0.235), (0.176, 0.345, DECK))):
                rod(p, (way * a[0], *a[1:]), (way * b[0], *b[1:]), 0.009, "buffer")
            rod(p, (way * 0.155, 0.545, DECK + 0.074), (way * 0.180, 0.545, DECK), 0.007, "chrome")
        p.box(-0.140, 0.372, -0.020, 0.388, DECK + 0.085, DECK + 0.091, "dark")
        p.box(-0.140, 0.472, -0.020, 0.488, DECK + 0.085, DECK + 0.091, "dark")
        rod(p, (-0.158, 0.545, DECK + 0.074), (0.158, 0.545, DECK + 0.074), 0.007, "chrome")
        rod(p, (-0.158, 0.605, DECK + 0.074), (0.158, 0.605, DECK + 0.074), 0.007, "chrome")
    for y in (-0.450, 0.450):
        bogie(p, level, y, (-0.092, 0.092), 0.050, 0.160, 0.108, sides=(8, 6, 5)[level])
    return p
