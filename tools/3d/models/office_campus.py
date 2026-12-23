"""The model office_campus, built by tools/3d/offices.py, which also paints its texture."""
from offices import *


def build(sheet, level):
    p = Town(sheet, level)
    L = level
    p.slab(-0.90, -0.90, 0.90, 0.90, 0.012, "paving")
    # Long teaching block, glass stairs at one end.
    z = p.block(rect(-0.40, 0.46, 0.84, 0.72), 5, 0.1, "ribbon", low=0.1)
    p.box(-0.50, 0.50, -0.40, 0.68, -0.12, 0.72, "curtain", "roof", storeys=7)
    if L < 2:
        p.box(0.10, 0.52, 0.50, 0.66, z, z + 0.075, "metal", "roof")
        p.fins((-0.40, 0.46), (0.84, 0.46), 0.1, z, 10, 0.012, 0.014, "concrete", ends=True)
        p.fins((0.84, 0.72), (-0.40, 0.72), 0.1, z, 10, 0.012, 0.014, "concrete", ends=True)
    # Laboratories in brick around a court.
    offices(p, 0.52, -0.30, 0.84, 0.36, 3, "brick", copper=False)
    p.block(rect(0.10, 0.12, 0.52, 0.34), 1, 0.095, "brick", low=0.095, seed=2)
    # Lecture hall: a fan that rises towards the back, stone sides and a copper roof.
    front, back = 0.13, 0.36
    fan = [(-0.26, -0.44), (0.14, -0.44), (0.28, 0.00), (-0.40, 0.00)]
    heights = (front, front, back, back)
    for i in range(4):
        j = (i + 1) % 4
        a, b = fan[i], fan[j]
        p.quad([(*a, -0.12), (*b, -0.12), (*b, heights[j]), (*a, heights[i])], "shop" if i == 0 else "plain", 0.5, rows=(0, 1))
    roof = [(*q, h) for q, h in zip(grow(fan, 0.025), heights)]
    p.face([(a, b, h + 0.02) for a, b, h in roof], [sheet.uv("copper", a, 1 - (b + 0.47) * 2) for a, b, h in roof])
    if L < 2:
        p.quad([roof[i] for i in (1, 0, 3, 2)], "concrete", 0.6)
        for i in range(4):
            a, b = roof[i], roof[(i + 1) % 4]
            p.quad([a, b, (b[0], b[1], b[2] + 0.02), (a[0], a[1], a[2] + 0.02)], "concrete", 0.5)
        for k in (0.25, 0.5, 0.75):  # ribs of the side walls
            for (ax, ay), (bx, by), sign in ((fan[1], fan[2], 1), (fan[0], fan[3], -1)):
                x, y = ax + (bx - ax) * k, ay + (by - ay) * k
                h = front + (back - front) * k
                p.box(x - 0.013 + sign * 0.013, y - 0.012, x + 0.013 + sign * 0.013, y + 0.012, -0.12, h, "concrete")
    # Broadcasting studio with an observatory dome, and its mast.
    p.block(rect(-0.84, 0.02, -0.52, 0.38), 1, 0.1, "stone", low=0.1, seed=1)
    p.cylinder(-0.68, 0.21, 0.2, 0.28, 0.115, 0.115, (12, 8, 6)[L], "plain", 0.7)
    p.dome(-0.68, 0.21, 0.28, 0.115, "copper")
    mast(p, -0.72, 0.66, 1.15)
    p.lawn(-0.84, -0.84, -0.46, -0.10)
    p.lawn(-0.36, -0.84, 0.30, -0.54)
    p.lawn(0.42, -0.84, 0.84, -0.40)
    for x, y in ((-0.74, -0.74), (-0.56, -0.60), (-0.74, -0.42), (-0.57, -0.24), (-0.22, -0.70), (0.16, -0.70),
                 (0.52, -0.74), (0.74, -0.74), (0.74, -0.52)):
        p.tree(x, y, 0.058, 0.03)
    return [p.finish("campus%d" % level)]
