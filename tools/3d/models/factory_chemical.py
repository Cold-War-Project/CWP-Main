"""The model factory_chemical, built by tools/3d/factories.py, which also paints its texture."""
from factories import *


def build(sheet, level):
    p = Part(sheet, level)
    n = (12, 8, 5)[level]

    def column(x, y, top, r, floors):
        if level == 0:
            p.drum(x, y, DEEP, 0.10, r * 1.15, "concrete")
            p.drum(x, y, 0.10, top, r, "column", rows=max(1, round(top / 0.2)))
            p.dome(x, y, top, r, r * 0.8, "tank")
        else:
            p.drum(x, y, 0.0 if level < 2 else DEEP, top, r, "column", rows=3 - level, sides=n)
            p.cone(x, y, top, top + r * 0.7, r, "tank", n)
        if level < 2:
            for z in floors[-1:] if level else floors:
                p.drum(x, y, z, z + 0.012, r + 0.032, "pipe", cap="steel")
                if level:
                    continue
                p.face([(x + (r + 0.032) * math.cos(-2 * math.pi * k / n), y + (r + 0.032) * math.sin(-2 * math.pi * k / n), z)
                        for k in range(n)], [sheet.uv("steel", 0.5, 0.5)] * n)
        if level == 0:  # overhead line down the side
            p.tube((x + r + 0.018, y, 0.12), (x + r + 0.018, y, top + 0.02), 0.012, "pipe")
            p.tube((x, y, top + 0.06), (x + r + 0.024, y, top + 0.02), 0.012, "pipe")

    if level < 2:
        p.box(-0.86, 0.22, -0.06, 0.62, DEEP, 0.025, "concrete", top="concrete")
    column(-0.72, 0.44, 0.98, 0.066, (0.34, 0.60, 0.86))
    column(-0.50, 0.44, 0.74, 0.080, (0.30, 0.56))
    column(-0.29, 0.46, 0.86, 0.050, (0.40, 0.70))
    column(-0.13, 0.46, 0.56, 0.058, (0.36,))
    # Process heater: a steel box with a short stack of its own.
    p.box(-0.88, -0.10, -0.62, 0.10, DEEP, 0.24, "furnace", top="roof")
    if level < 2:
        p.drum(-0.75, 0.0, 0.24, 0.34, 0.085, "furnace", 0.040)
    p.drum(-0.75, 0.0, 0.34 if level < 2 else 0.24, 0.66, 0.040, "steel", 0.034, cap="steel", sides=(10, 8, 4)[level])
    # Pipe rack along the whole plant.
    ry0, ry1, rz = -0.10, 0.08, 0.17
    rack0, rack1 = -0.56, 0.90
    if level < 2:
        count = (7, 4)[level]
        for k in range(count):
            x = rack0 + 0.02 + k * (rack1 - rack0 - 0.04) / (count - 1)
            for y in (ry0, ry1):
                p.tube((x, y, DEEP), (x, y, rz + 0.055), 0.009, "steel", 4 - level)
            for z in ((rz - 0.02, rz + 0.055) if level == 0 else (rz - 0.02,)):
                p.tube((x, ry0 - 0.01, z), (x, ry1 + 0.01, z), 0.009, "steel", caps="steel")
        for k, strip in enumerate(("pipe", "tank", "rust", "pipe")):
            y = ry0 + 0.025 + k * 0.044
            p.tube((rack0, y, rz + 0.004), (rack1, y, rz + 0.004), 0.015, strip, caps=strip)
        for k, strip in enumerate(("tank", "steel")):
            y = ry0 + 0.05 + k * 0.075
            p.tube((rack0, y, rz + 0.082), (rack1, y, rz + 0.082), 0.019, strip, (6, 4)[level], strip)
    else:
        p.box(rack0, ry0, rack1, ry1, rz - 0.02, rz + 0.08, "steel", top="tank")
        for x in (rack0 + 0.08, rack1 - 0.08):
            p.tube((x, 0, DEEP), (x, 0, rz), 0.03, "steel", 3)
    if level == 0:
        for x in (-0.50, -0.29, -0.13):  # branches to the columns
            p.tube((x, 0.02, rz + 0.03), (x, 0.40, rz + 0.03), 0.013, "pipe")
        for x in (0.20, 0.62):
            p.tube((x, 0.02, rz + 0.03), (x, 0.36, rz + 0.03), 0.013, "rust")
            p.tube((x, -0.02, rz + 0.03), (x, -0.45, rz + 0.03), 0.013, "tank")
    # Tank farm behind a low wall.
    bx0, bx1, by0, by1 = 0.02, 0.91, 0.17, 0.66
    if level < 2:
        p.box(bx0, by0, bx1, by1, DEEP, 0.030, "concrete", top="concrete")
    for x, r, h in ((0.245, 0.195, 0.23), (0.685, 0.195, 0.23)):
        p.drum(x, 0.42, DEEP if level == 2 else 0.02, h, r, "tank", sides=(18, 10, 6)[level], repeat=2)
        p.cone(x, 0.42, h, h + 0.045, r, "tank", (18, 10, 6)[level])
        if level == 0:
            p.tube((x - r - 0.012, 0.42, 0.02), (x - r - 0.012, 0.42, h + 0.02), 0.010, "pipe")
    # Gas spheres on legs.
    for x in (0.34, 0.70):
        y, r, z = -0.52, 0.145, 0.215
        p.ball(x, y, z, r, "tank")
        legs = (6, 4, 0)[level]
        if level == 1:
            r *= 1.02  # fewer sides look smaller
        for k in range(legs):
            a = 2 * math.pi * (k + 0.5) / legs
            c, s = math.cos(a) * r * 0.93, math.sin(a) * r * 0.93
            p.tube((x + c, y + s, DEEP), (x + c, y + s, z + 0.02), 0.010, "steel", 4 - level)
        if level == 0:
            p.drum(x, y, z + r - 0.012, z + r + 0.012, 0.035, "pipe", cap="steel", sides=6)
        elif level == 2:
            p.drum(x, y, DEEP, z - 0.08, 0.05, "steel", sides=3)
    # Bullet tanks.
    for k in range(2 if level < 2 else 1):
        y = -0.36 - k * 0.13
        if level < 2:
            p.tube((-0.22, y, 0.085), (0.10, y, 0.085), 0.050, "tank", (10, 5)[level], "tank")
            for x in (-0.15, 0.03) if level == 0 else (-0.06,):
                p.box(x - 0.012, y - 0.04, x + 0.012, y + 0.04, DEEP, 0.055, "concrete")
        else:
            p.box(-0.22, y - 0.17, 0.10, y + 0.04, DEEP, 0.12, "tank", top="tank")
    # Control building.
    p.box(-0.86, -0.66, -0.36, -0.36, DEEP, 0.015, "concrete")
    p.box(-0.86, -0.66, -0.36, -0.36, 0.015, 0.245, "control", storeys=2)
    p.flat(-0.86, -0.66, -0.36, -0.36, 0.245, "concrete")
    if level == 0:
        p.box(-0.78, -0.56, -0.66, -0.46, 0.27, 0.32, "steel", top="roof")
        p.box(-0.66, -0.71, -0.56, -0.66, 0.085, 0.098, "concrete", top="concrete", below=True)
        p.tube((-0.42, -0.42, 0.27), (-0.42, -0.42, 0.44), 0.005, "steel")
    # Flare stack on a braced frame.
    fx, fy, top = 0.80, 0.82, 1.20
    p.drum(fx, fy, DEEP, top - 0.12, 0.022 if level < 2 else 0.060, "steel", 0.018, sides=(8, 6, 3)[level])
    p.drum(fx, fy, top - 0.30, top - 0.04 if level < 2 else top, 0.026, "signal", cap=None if level < 2 else "glow", sides=(8, 6, 3)[level])
    if level < 2:
        p.drum(fx, fy, top - 0.04, top, 0.026, "glow", 0.036, cap="glow", sides=(8, 6)[level])
    if level < 2:
        feet = [(fx + 0.085 * math.cos(a), fy + 0.085 * math.sin(a)) for a in (0.5, 0.5 + 2.094, 0.5 + 4.189)]
        for x, y in feet:
            p.tube((x, y, DEEP), (fx + (x - fx) * 0.25, fy + (y - fy) * 0.25, 0.92), 0.008, "steel", (4, 3)[level])
        if level == 0:
            for i, (z0, z1) in enumerate(((0.0, 0.3), (0.3, 0.6), (0.6, 0.88))):
                f0, f1 = 1 - 0.75 * (z0 + 0.12) / 1.04, 1 - 0.75 * (z1 + 0.12) / 1.04
                for k in range(3):
                    a, b = feet[k], feet[(k + 1) % 3]
                    p.tube((fx + (a[0] - fx) * f0, fy + (a[1] - fy) * f0, z0), (fx + (b[0] - fx) * f1, fy + (b[1] - fy) * f1, z1), 0.005, "steel", 3)
    return p.done(), {"locator_chimney": (fx, fy, top)}
