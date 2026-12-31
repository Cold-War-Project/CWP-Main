"""The model wagon_steel, built by tools/3d/rolling_stock.py, which also paints its texture."""
from rolling_stock import *
from models.train_diesel import bogie

REACH = 0.799
COILS = ((-0.625, 0.086), (-0.430, 0.080), (-0.245, 0.074))  # place, radius
COIL, EDGES, PLATE, PRIMER = (("steel", s + 0.004, 0.06, s + 0.246, 0.94) for s in (0, 0.25, 0.5, 0.75))


def coils(p, level):
    """Coils lying across the wagon in cradles."""
    uv, sides = p.sheet.uv, (16, 9, 6)[level]
    for y, r in COILS:
        z, half = DECK + r + 0.006, 0.118 if r > 0.08 else 0.105
        for k in range(sides):
            a, b = (2 * math.pi * (k + i) / sides - math.pi / 2 for i in (0, 1))
            if level == 0 or math.sin((a + b) / 2) > -0.8:
                ring = [(x, y + r * math.cos(t), z + r * math.sin(t)) for x, t in ((-half, a), (-half, b), (half, b), (half, a))]
                p.face(ring, [uv("steel", 0.004 + 0.24 * s, 0.1 + 0.8 * t) for s, t in ((0, 0), (0, 1), (1, 1), (1, 0))])
        for way in (-1, 1):
            rings = ((r, 0), (r * 0.44, 0), (r * 0.42, -0.030)) if level == 0 else ((r, 0),)
            roundel(p, (way * half, y, z), 0, way, rings, 2, sides)
        for way in (-1, 1) if level < 2 else ():
            wedge = [(y + way * r * 0.45, DECK), (y + way * (r + 0.012), DECK), (y + way * (r + 0.012), DECK + 0.045), (y + way * r * 0.80, DECK + 0.040)]
            prism(p, -0.145, 0.145, wedge if way > 0 else wedge[::-1], "planks", skip=(0,) if way > 0 else (2,))
        if level == 0:
            for x in (-0.06, 0.06):  # chain over the coil
                points = [(x, y - r - 0.03, DECK), (x, y - r * 0.72, z + r * 0.74), (x, y, z + r + 0.005), (x, y + r * 0.72, z + r * 0.74), (x, y + r + 0.03, DECK)]
                for a, b in zip(points, points[1:]):
                    rod(p, a, b, 0.008, "dark")


def girders(p, level):
    """Rolled beams on a stack of plates."""
    y0, y1 = -0.115, 0.735
    for y in (0.02, 0.30, 0.58) if level < 2 else ():
        p.box(-0.160, y - 0.014, 0.160, y + 0.014, DECK, DECK + 0.014, "planks", open_sides="" if level == 0 else "lr")
    z = DECK + 0.014
    block(p, -0.150, y0 + 0.02, 0.150, y1 - 0.05, z if level < 2 else DECK, z + 0.036, EDGES, "t")
    block(p, -0.150, y0 + 0.02, 0.150, y1 - 0.05, z, z + 0.036, PLATE, "fblr")
    z += 0.036
    if level == 2:
        for x in (-0.102, 0, 0.102):
            block(p, x - 0.042, y0, x + 0.042, y1, z, z + 0.075, PRIMER)
        return
    for y in (0.06, 0.32, 0.56):
        p.box(-0.150, y - 0.012, 0.150, y + 0.012, z, z + 0.012, "planks", open_sides="" if level == 0 else "lr")
    z += 0.012
    rng = np.random.default_rng(3)
    count, high = 5, 0.066
    for k in range(count):
        x, a, b = -0.118 + 0.236 * k / (count - 1), y0 + rng.uniform(0, 0.03), y1 - rng.uniform(0, 0.04)
        if level:  # flange, and one dark side below it
            block(p, x - 0.025, a, x + 0.025, b, z + high - 0.010, z + high, PRIMER)
            block(p, x - 0.012, a + 0.002, x + 0.012, b - 0.002, z, z + high - 0.010, PRIMER, "t")
            continue
        block(p, x - 0.025, a, x + 0.025, b, z + high - 0.010, z + high, PRIMER)
        block(p, x - 0.005, a + 0.001, x + 0.005, b - 0.001, z + 0.008, z + high - 0.010, PRIMER, "t")
        block(p, x - 0.025, a, x + 0.025, b, z, z + 0.009, PRIMER)
    if level == 0:
        for y in (0.13, 0.50):  # chains, with their tighteners
            for way in (-1, 1):
                rod(p, (way * 0.182, y, DECK), (way * 0.147, y, z + high + 0.003), 0.008, "dark")
            rod(p, (-0.147, y, z + high + 0.003), (0.147, y, z + high + 0.003), 0.008, "dark")


def build(sheet, level):
    """Flat wagon with coils in front and girders on plates behind."""
    p = docks.Part(sheet)
    flat(p, level, REACH, pockets=8)
    coils(p, level)
    girders(p, level)
    for way in (-1, 1) if level == 0 else ():  # short stakes beside the girders
        for y in (-0.06, 0.22, 0.42, 0.70):
            p.box(way * 0.172 - 0.008, y - 0.009, way * 0.172 + 0.008, y + 0.009, DECK, DECK + 0.125, "dark")
    for y in (-0.545, 0.545):
        bogie(p, level, y, (-0.095, 0.095), 0.050, 0.160, 0.108, sides=(9, 7, 5)[level])
    return p
