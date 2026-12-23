"""The model office_slab, built by tools/3d/offices.py, which also paints its texture."""
from offices import *


def build(sheet, level):
    p = Town(sheet, level)
    L = level
    p.slab(-0.90, -0.90, 0.90, 0.90, 0.012, "paving")
    # Low podium with the slab standing on a recessed lobby.
    p.block(rect(-0.84, -0.12, 0.84, 0.80), 0, 0.1, "stone", low=0.13, lip=0.02)
    x0, y0, x1, y1 = -0.66, 0.16, 0.42, 0.48
    p.box(x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05, 0.13, 0.23, "shop")
    if L < 2:
        p.lid(rect(x0, y0, x1, y1), 0.23, "concrete", up=False)
        for k in range(7):
            x = x0 + 0.02 + (x1 - x0 - 0.04) * k / 6
            for y in (y0 + 0.02, y1 - 0.02):
                p.cylinder(x, y, 0.13, 0.23, 0.012, 0.012, 4, "concrete", 0.1)
    z = 0.23 + 7 * 0.11
    p.walls(rect(x0, y0, x1, y1), 0.23, z, "curtain", 7)
    p.top(rect(x0, y0, x1, y1), z)
    if L < 2:
        for a, b in (((x0, y0), (x1, y0)), ((x1, y1), (x0, y1))):
            p.fins(a, b, 0.23, z + 0.02, 10, 0.018, 0.012, ends=True)
    p.box(x0 + 0.2, y0 + 0.07, x1 - 0.2, y1 - 0.07, z, z + 0.10, "metal", "roof")
    # A darker, lower block across the end.
    dark = rect(0.50, -0.02, 0.80, 0.74)
    p.walls(dark, 0.13, 0.13 + 4 * 0.105, "glass", 4)
    p.top(dark, 0.55, edge="copper")
    if L == 0:
        p.box(0.56, 0.42, 0.74, 0.62, 0.55, 0.63, "metal", "roof")
    # Banking hall: stone columns under a deep flat roof.
    hall = rect(-0.80, -0.62, -0.22, -0.20)
    p.walls(grow(hall, -0.05), -0.12, 0.22, "shop" if L == 2 else "glass", 2)
    if L < 2:
        p.walls(hall, -0.12, 0.03, "plain")
        p.ring(hall, grow(hall, -0.05), 0.03, "plain")
        for i, a in enumerate(hall):
            b = hall[(i + 1) % 4]
            n = 7 if i % 2 == 0 else 5
            for k in range(n):
                t = k / n
                x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                x, y = min(max(x, -0.785), -0.235), min(max(y, -0.605), -0.215)
                p.box(x - 0.014, y - 0.014, x + 0.014, y + 0.014, 0.03, 0.22, "concrete")
        p.lid(grow(hall, 0.02), 0.22, "concrete", up=False)
    p.walls(grow(hall, 0.02), 0.22, 0.275, "plain")
    p.lid(grow(hall, 0.02), 0.275, "copper")
    if L < 2:
        p.hip(-0.70, -0.54, -0.32, -0.28, 0.275, 0.32, 0.03, "glass")
    p.pool(0.18, -0.46, 0.16)
    if L < 2:  # abstract sculpture
        p.beam((0.14, -0.46, 0.03), (0.22, -0.44, 0.24), 0.022, "copper")
        p.beam((0.22, -0.48, 0.03), (0.13, -0.45, 0.18), 0.022, "copper")
    p.lawn(0.46, -0.82, 0.82, -0.22)
    for x, y in ((0.55, -0.72), (0.72, -0.62), (0.56, -0.48), (0.73, -0.36), (-0.66, -0.77), (-0.46, -0.77), (-0.26, -0.77)):
        p.tree(x, y, 0.055, 0.03 if x > 0.4 else 0.012)
    return [p.finish("bank%d" % level)]
