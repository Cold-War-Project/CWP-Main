"""The model factory_heavy, built by tools/3d/factories.py, which also paints its texture."""
from factories import *


def build(sheet, level):
    p = Part(sheet, level)
    # Melting shop: the tall hall, a glazed monitor along its ridge, and a lower bay in front.
    x0, x1, y0, y1, eave, ridge = -0.91, 0.30, -0.28, 0.34, 0.44, 0.53
    p.box(x0, y0, x1, y1, DEEP, 0.06, "concrete")
    p.box(x0, y0, x1, y1, 0.06, eave, "cladwin", ends="clad", storeys=2)
    p.gabled(x0, y0, x1, y1, eave, ridge, "roof", "clad")
    m0, m1, my = x0 + 0.09, x1 - 0.09, 0.03
    p.box(m0, my - 0.10, m1, my + 0.10, 0.48, 0.59, "monitor", ends="clad")
    if level < 2:
        p.gabled(m0, my - 0.115, m1, my + 0.115, 0.59, 0.63, "roof", "clad")
    else:
        p.quad([(m0, my - 0.10, 0.59), (m1, my - 0.10, 0.59), (m1, my + 0.10, 0.59), (m0, my + 0.10, 0.59)], "roof")
    p.box(x0, -0.62, 0.12, y0, DEEP, 0.02, "concrete")
    p.box(x0, -0.62, 0.12, y0, 0.02, 0.24, "cladwin", ends="clad")
    ax, ay, bx = x0, -0.62, 0.12  # lean-to roof
    p.quad([(ax, ay, 0.24), (bx, ay, 0.24), (bx, y0, 0.33), (ax, y0, 0.33)], "rust", 1.5)
    p.poly([(bx, ay, 0.24), (bx, y0, 0.24), (bx, y0, 0.33)], "rust", 1, (ay, y0), 0.1, 0.4, 0.25)
    p.poly([(ax, y0, 0.24), (ax, ay, 0.24), (ax, y0, 0.33)], "rust", 1, (ay, y0), 0.1, 0.4, 0.25)
    if level < 2:
        for x in (-0.72, -0.28):  # doors with the glow of the furnaces
            p.box(x - 0.075, -0.632, x + 0.075, -0.62, DEEP, 0.17, "steel", top="steel")
            p.box(x - 0.055, -0.640, x + 0.055, -0.632, DEEP, 0.145, "glow", ends="steel", top="steel")
    if level == 0:
        for k in range(8):  # steel frame outside the cladding
            x = x0 + 0.02 + k * (x1 - x0 - 0.04) / 7
            p.box(x - 0.011, y1, x + 0.011, y1 + 0.02, DEEP, eave, "steel", top="steel")
            p.box(x - 0.011, y0 - 0.02, x + 0.011, y0, 0.24, eave, "steel", top="steel")
        for k in range(5):
            x = m0 + 0.12 + k * (m1 - m0 - 0.24) / 4
            p.drum(x, my, 0.60, 0.675, 0.028, "steel", cap="steel", sides=6)
        p.tube((x0, y0 - 0.01, eave), (x1, y0 - 0.01, eave), 0.012, "steel", caps="steel")
        p.tube((x0, y1 + 0.01, eave), (x1, y1 + 0.01, eave), 0.012, "steel", caps="steel")
    # Two stacks behind the hall.
    spots = {}
    for name, x, top in (("locator_chimney", -0.62, 1.22), ("locator_chimney_2", -0.16, 1.10)):
        y = 0.56
        p.drum(x, y, DEEP, top * 0.70, 0.068, "concrete", 0.052, sides=(12, 8, 5)[level])
        p.drum(x, y, top * 0.70, top, 0.052, "signal", 0.046, cap="steel", rows=2 if level < 2 else 1, sides=(12, 8, 5)[level])
        if level < 2:
            p.tube((x, y, 0.30), (x, y1 - 0.02, 0.30), 0.040, "rust", (6, 4)[level])
        spots[name] = (x, y, top)
    # Blast furnace.
    fx, fy = 0.62, -0.42
    p.box(0.42, -0.62, 0.84, -0.22, DEEP, 0.10, "concrete", top="concrete")
    if level < 2:
        p.box(0.40, -0.635, 0.60, -0.50, 0.0, 0.075, "glow", ends="steel", top="steel")
    if level < 2:
        p.drum(fx, fy, 0.10, 0.24, 0.125, "furnace")
    p.drum(fx, fy, 0.24 if level < 2 else 0.10, 0.32, 0.125, "rust" if level < 2 else "furnace", 0.150)
    p.drum(fx, fy, 0.32, 0.66, 0.150, "furnace", 0.085, rows=2 if level < 2 else 1)
    if level < 2:
        p.drum(fx, fy, 0.66, 0.78, 0.095, "steel", 0.060, cap="steel")
    else:
        p.cone(fx, fy, 0.62, 0.82, 0.130, "steel")
    if level < 2:
        for z, r in ((0.30, 0.185), (0.50, 0.165), (0.66, 0.150)):  # platforms round the shaft
            p.drum(fx, fy, z, z + 0.012, r, "pipe", cap="steel")
            p.face([(fx + r * math.cos(-2 * math.pi * k / p.round), fy + r * math.sin(-2 * math.pi * k / p.round), z)
                    for k in range(p.round)], [sheet.uv("steel", 0.5, 0.5)] * p.round)
    if level == 0:
        for a in (45, 135, 225, 315):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.tube((fx + 0.165 * c, fy + 0.165 * s, 0.10), (fx + 0.155 * c, fy + 0.155 * s, 0.67), 0.009, "steel")
        for c in (-1, 1):
            p.tube((fx + 0.055 * c, fy, 0.74), (fx + 0.055 * c, fy, 0.94), 0.016, "rust", 6)
    if level < 2:
        p.tube((fx - 0.07, fy, 0.94), (fx + 0.07, fy, 0.94), 0.026, "rust", (6, 4)[level], "rust")
    else:
        p.tube((fx, fy, 0.76), (fx, fy, 0.96), 0.045, "rust", 3, "rust")
    dx, dy = 0.86, -0.13  # downcomer to the dust catcher
    p.tube((fx + 0.05, fy, 0.94), (dx, dy, 0.44), 0.028, "rust", (6, 6, 4)[level])
    p.drum(dx, dy, 0.12 if level < 2 else DEEP, 0.38, 0.058, "furnace", sides=(10, 8, 5)[level])
    p.cone(dx, dy, 0.38, 0.49, 0.058, "rust", (10, 8, 5)[level])
    if level < 2:
        p.drum(dx, dy, DEEP, 0.12, 0.025, "steel", 0.058, sides=(10, 8)[level])
    p.tube((0.62, -0.92, 0.0), (0.62, fy - 0.06, 0.82), 0.026, "steel", (4, 4, 3)[level])  # skip hoist
    if level < 2:
        p.tube((0.62, -0.78, DEEP), (0.62, -0.78, 0.22), 0.012, "steel")
        p.box(0.565, -0.93, 0.675, -0.84, DEEP, 0.10, "concrete", top="roof")
    # Hot blast stoves in a row.
    for k in range(3):
        x = 0.46 + k * 0.165
        p.drum(x, 0.18, DEEP, 0.50, 0.066, "tank", rows=2 if level < 2 else 1, sides=(12, 8, 5)[level])
        if level < 2:
            p.dome(x, 0.18, 0.50, 0.066, 0.06, "steel")
        else:
            p.cone(x, 0.18, 0.50, 0.56, 0.066, "steel", 5)
    if level < 2:
        p.tube((0.40, 0.085, 0.16), (0.86, 0.085, 0.16), 0.024, "pipe", (6, 4)[level], "pipe")
        p.tube((fx, 0.085, 0.16), (fx, fy + 0.13, 0.20), 0.024, "pipe", (6, 4)[level])
    # Ore and coke heaps, gas holder at the back.
    p.drum(0.62, 0.62, DEEP, 0.26, 0.20, "tank", sides=(14, 9, 5)[level])
    p.cone(0.62, 0.62, 0.26, 0.31, 0.20, "tank", (14, 9, 5)[level])
    if level < 2:
        for x, y, r, h in ((0.30, -0.77, 0.11, 0.09), (0.12, -0.79, 0.09, 0.07), (0.81, -0.78, 0.08, 0.07)):
            p.cone(x, y, -0.05, h, r * 1.4, ("roof", "steel")[x < 0.2])
    return p.done(), spots
