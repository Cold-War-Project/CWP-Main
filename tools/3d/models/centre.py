"""The model centre, built by tools/3d/offices.py, which also paints its texture."""
from offices import *


def build(sheet, level):
    p = Town(sheet, level)
    L = level
    p.slab(-0.95, -0.95, 0.95, 0.95, 0.012, "paving")
    # Headquarters slab on a podium.
    p.block(rect(-0.92, 0.44, -0.08, 0.92), 1, 0.09, "stone", seed=3)
    x0, y0, x1, y1 = -0.80, 0.56, -0.20, 0.78
    p.box(x0 + 0.02, y0 + 0.02, x1 - 0.02, y1 - 0.02, 0.19, 0.27, "shop")
    z = 0.27 + 9 * 0.105
    if L < 2:
        p.lid(rect(x0, y0, x1, y1), 0.27, "concrete", up=False)
    # Glass to the front and back, stone at the ends.
    for a, b, strip in (((x0, y0), (x1, y0), "curtain"), ((x1, y1), (x0, y1), "curtain"), ((x1, y0), (x1, y1), "plain"), ((x0, y1), (x0, y0), "plain")):
        n = (9, 5, 2)[L]
        for k in range(n):
            low, high = 0.27 + (z - 0.27) * k / n, 0.27 + (z - 0.27) * (k + 1) / n
            p.quad([(*a, low), (*b, low), (*b, high), (*a, high)], strip, 0.75 if strip == "curtain" else 0.25, k * 0.375)
    p.top(rect(x0, y0, x1, y1), z)
    if L < 2:
        for a, b in (((x0, y0), (x1, y0)), ((x1, y1), (x0, y1))):
            p.fins(a, b, 0.27, z, 6, 0.016, 0.012, ends=True)
        p.box(x0 + 0.14, y0 + 0.05, x1 - 0.14, y1 - 0.05, z, z + 0.095, "metal", "roof")
    if L == 0:
        p.beam((-0.30, 0.67, z), (-0.30, 0.67, z + 0.2), 0.010, "mast")
    offices(p, 0.06, 0.60, 0.90, 0.90, 6, "stone")
    store(p, 0.46, -0.14)
    cinema(p, -0.92, -0.16)
    offices(p, -0.90, -0.90, -0.46, -0.38, 4, "brick", copper=False, seed=2)
    offices(p, 0.50, -0.90, 0.90, -0.40, 5, "ribbon", copper=False, seed=1)
    monument(p, 0.0, 0.02)
    for side in (-1, 1):
        a, b = sorted((side * 0.10, side * 0.36))
        p.lawn(a, -0.84, b, -0.36)
        for y in (-0.76, -0.60, -0.44):
            p.tree(side * 0.23, y, 0.055, 0.03)
        for y in (0.30,):
            p.tree(side * 0.30, y, 0.05)
    return [p.finish("centre%d" % level)]
