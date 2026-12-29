"""The model train_army_flat_truck, built by tools/3d/rolling_stock.py, which also paints its texture."""
from rolling_stock import *
from models.car_saloon import turned
from models.train_diesel import bogie
from models.truck_lorry import lorry_wheel, skin

REACH = 0.699
WIDE_CAB, WHEEL = 0.118, 0.044
AXLES = (-0.205, 0.110, 0.212)


def cab(p, level):
    """Bonnet, wings and cab with a canvas roof."""
    uv = p.sheet.uv
    bonnet = [(-0.300, 0.066), (-0.170, 0.066), (-0.170, 0.158), (-0.290, 0.146), (-0.300, 0.134)]
    prism(p, -0.062, 0.062, bonnet, "olive", skip=(0, 1))
    if level < 2:
        p.box(-0.118, -0.312, 0.118, -0.298, 0.050, 0.074, "olive")  # bumper
        p.panel([(-0.044, -0.3015, 0.078), (0.044, -0.3015, 0.078), (0.044, -0.3015, 0.130), (-0.044, -0.3015, 0.130)], "vents")
    if level == 2:
        p.box(-0.122, -0.296, 0.122, -0.140, 0.074, 0.110, "olive")
    for way in (-1, 1) if level < 2 else ():  # wings
        a, b = sorted((way * 0.062, way * 0.122))
        wing = [(-0.292, 0.074), (-0.272, 0.102), (-0.150, 0.102), (-0.130, 0.070), (-0.130, 0.080), (-0.142, 0.110), (-0.280, 0.110), (-0.300, 0.080)]
        if level == 0:
            prism(p, a, b, wing, "olive", skip=(1, "l" if way > 0 else "r"))
        else:
            p.box(a, -0.296, b, -0.140, 0.098, 0.110, "olive")
        turned(p, (way * 0.088, -0.297, 0.124), 1, -1, ((0.006, -0.018, "olive"), (0.015, 0, None)), 6, (6, 5)[level])
    body = [(-0.170, 0.066), (-0.060, 0.066), (-0.060, 0.240), (-0.140, 0.240), (-0.166, 0.160)]
    prism(p, -WIDE_CAB, WIDE_CAB, body, "olive", skip=(0,) if level < 2 else (0, 1))
    glass = [uv("glass", *q) for q in ((0.47, 1), (0.60, 1), (0.60, 0), (0.47, 0))]
    p.face([(-0.104, -0.1665, 0.170), (0.104, -0.1665, 0.170), (0.104, -0.1445, 0.232), (-0.104, -0.1445, 0.232)], glass)
    if level == 2:
        return
    both(p, [(WIDE_CAB + 0.002, -0.150, 0.168), (WIDE_CAB + 0.002, -0.076, 0.168), (WIDE_CAB + 0.002, -0.076, 0.226), (WIDE_CAB + 0.002, -0.132, 0.226)], glass)
    if level:
        return
    p.box(-0.004, -0.170, 0.004, -0.140, 0.168, 0.236, "olive")
    p.box(-0.122, -0.150, 0.122, -0.056, 0.236, 0.246, "tilt")
    for way in (-1, 1):
        x = way * (WIDE_CAB + 0.003)
        for y in (-0.158, -0.066):
            rod(p, (x, y, 0.072), (x, y, 0.160), 0.005, "black")
        rod(p, (way * 0.116, -0.150, 0.180), (way * 0.140, -0.168, 0.196), 0.005, "black")
        p.box(way * 0.140 - 0.008, -0.172, way * 0.140 + 0.008, -0.165, 0.186, 0.214, "black")
        p.box(way * 0.110 - 0.012, -0.130, way * 0.110 + 0.012, -0.056, 0.058, 0.066, "dark")


def load(p, level):
    """Drop sides and canvas on hoops."""
    uv = p.sheet.uv
    y0, y1 = -0.050, 0.300
    p.box(-0.122, y0, 0.122, y1, 0.088, 0.152, "olive", open_sides="f" if level == 2 else "")
    ring = [(0.120, 0.150), (0.120, 0.226), (0.100, 0.256), (0.052, 0.270), (0, 0.273)] if level == 0 else [(0.120, 0.150), (0.120, 0.226), (0.080, 0.266), (0, 0.273)] if level == 1 else [(0.120, 0.150), (0.120, 0.228), (0, 0.273)]
    rows = {5: (0.98, 0.5, 0.3, 0.12, 0), 4: (0.98, 0.5, 0.2, 0), 3: (0.98, 0.5, 0)}[len(ring)]
    steps = 8 if level == 0 else 1
    columns = []
    for n in range(steps + 1):
        sag = 0.007 * (n % 2)
        columns.append((0.33 * n / 8 if steps > 1 else 0.33 * n, [(x - (sag if 0 < i < 4 and x else 0), y0 + (y1 - y0) * n / steps, z - (sag if i > 1 else 0)) for i, (x, z) in enumerate(ring)]))
    skin(p, columns, [("tilt", a, b) for a, b in zip(rows, rows[1:])])
    outline = [(-x, z) for x, z in ring] + [q for q in ring[::-1] if q[0] > 0]
    p.face([(x, y0, z) for x, z in outline[::-1]], [uv("tilt", 0.05 + x * 0.3, 0.7 - 5 * (z - 0.150)) for x, z in outline[::-1]])
    p.face([(x, y1, z) for x, z in outline], [uv("ends", (3.5 - 3.6 * x) / 16, 0.05 + 0.62 * (0.273 - z) / 0.123) for x, z in outline])
    if level == 0:
        for k in range(5):
            for way in (-1, 1):
                y = y0 + 0.012 + (y1 - y0 - 0.024) * k / 4
                p.box(way * 0.125 - 0.004, y - 0.005, way * 0.125 + 0.004, y + 0.005, 0.086, 0.158, "dark", open_sides="l" if way > 0 else "r")
        for way in (-1, 1):
            turned(p, (way * 0.095, y1 + 0.001, 0.078), 1, 1, ((0.009, 0.004, None),), 7, 6)


def lorry(p, level):
    """Six-wheeled army lorry facing -y."""
    cab(p, level)
    load(p, level)
    if level < 2:
        p.box(-0.050, -0.295, 0.050, 0.295, 0.058, 0.090, "dark")
    for y in AXLES if level < 2 else (AXLES[0], (AXLES[1] + AXLES[2]) / 2):
        for way in (-1, 1):
            x = way * (0.121 if level == 2 else 0.116)
            if level == 2:
                long = 0.040 if y < 0 else 0.092
                block(p, min(x, x - way * 0.03), y - long, max(x, x - way * 0.03), y + long, 0.0, 0.090, ("tyre", 0.0, 0.1, 0.05, 0.9), ("tl" if way > 0 else "tr") + "f" * (y > 0))
            else:
                lorry_wheel(p, (x, y, WHEEL), way, WHEEL, 0.030, (8, 7)[level])
    if level == 0:
        p.box(0.052, -0.040, 0.108, 0.050, 0.046, 0.088, "tank")
        p.box(-0.108, -0.040, -0.052, 0.030, 0.046, 0.088, "olive")


def build(sheet, level):
    """Flat wagon with two army lorries, chocked and lashed."""
    p = docks.Part(sheet)
    flat(p, level, REACH, "olive", pockets=7)
    for y in (-0.330, 0.330):
        p.at(0, y, DECK)
        lorry(p, level)
        if level == 0:
            for way in (-1, 1):
                for axle, turn in ((AXLES[0], -1), (AXLES[2], 1)):
                    a, b = axle + turn * 0.030, axle + turn * 0.066
                    ring = [(a, 0), (b, 0), (a, 0.024)] if turn > 0 else [(b, 0), (a, 0), (a, 0.024)]
                    prism(p, *sorted((way * 0.082, way * 0.122)), ring, "planks", skip=(0,))
                for y0, y1 in ((-0.300, -0.318), (0.296, 0.322)):
                    rod(p, (way * 0.060, y0, 0.074), (way * 0.172, y1, 0.0), 0.007, "buffer")
        p.at()
    for y in (-0.450, 0.450):
        bogie(p, level, y, (-0.092, 0.092), 0.050, 0.160, 0.108, sides=(7, 6, 4)[level])
    return p
