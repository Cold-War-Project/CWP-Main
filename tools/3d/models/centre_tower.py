"""The model centre_tower, built by tools/3d/offices.py, which also paints its texture."""
from offices import *


def build(sheet, level):
    p = Town(sheet, level)
    L = level
    p.slab(-0.95, -0.95, 0.95, 0.95, 0.012, "paving")
    p.block(rect(-0.42, -0.42, 0.42, 0.42), 2, 0.1125, "stone", lip=0.016)
    # A dark core with lighter shafts of different heights around it: x0, y0, x1, y1, top.
    base, floor = 0.33, 0.112
    shafts = [(-0.17, -0.22, 0.17, 0.22, 3.02, "glass"), (-0.33, -0.17, -0.165, 0.21, 2.46, "curtain"),
              (0.165, -0.21, 0.33, 0.17, 1.90, "curtain"), (-0.12, -0.33, 0.12, -0.215, 1.34, "curtain"),
              (-0.12, 0.215, 0.12, 0.33, 2.12, "curtain")]
    for i, (x0, y0, x1, y1, high, strip) in enumerate(shafts):
        outline = rect(x0, y0, x1, y1)
        p.walls(outline, base, high, strip, round((high - base) / floor), seed=i, skip=(None, 1, 3, 2, 0)[i])
        p.top(outline, high, edge="metal" if i else "concrete")
        if L == 2:
            continue
        for low in (1.18, 2.30) if L == 0 else ():  # plant floors
            if low + 0.1 < high:
                p.walls(grow(outline, 0.007), low, low + 0.06, "metal")
                p.ring(grow(outline, 0.007), outline, low + 0.06, "metal")
        if i:
            wide = x1 - x0 > y1 - y0
            a, b = {1: ((x0, y1), (x0, y0)), 2: ((x1, y0), (x1, y1)), 3: ((x0, y0), (x1, y0)), 4: ((x1, y1), (x0, y1))}[i]
            p.fins(a, b, base, high + 0.03, 4 if wide else 6, 0.022, 0.012, "metal", ends=True)
    p.box(-0.12, -0.16, 0.12, 0.16, 3.02, 3.13, "metal", "roof")
    p.box(-0.07, -0.09, 0.07, 0.09, 3.13, 3.21, "glass", "copper", seed=1)
    p.cylinder(0, 0, 3.21, 3.55, 0.014, 0.004, 4 if L < 2 else 3, "mast", 0.1, rows=(4, 2, 1)[L])
    offices(p, -0.90, 0.56, -0.12, 0.90, 4, "stone")
    offices(p, 0.12, 0.60, 0.90, 0.90, 3, "ribbon", copper=False)
    store(p, 0.54, -0.30, 0.36, 0.62)
    cinema(p, -0.92, -0.06)
    offices(p, -0.90, -0.90, -0.54, -0.30, 3, "brick", copper=False, seed=2)
    offices(p, 0.56, -0.90, 0.90, -0.46, 4, "brick", copper=False, seed=4)
    if L < 2:
        p.box(-0.16, -0.52, 0.16, -0.42, 0.105, 0.125, "metal", "metal", bottom=True)
    p.pool(0, -0.74, 0.13)
    if L < 2:
        p.cylinder(0, -0.74, 0.0, 0.17, 0.018, 0.05, 6, "copper", cap="copper")
    for side in (-1, 1):
        a, b = sorted((side * 0.18, side * 0.44))
        p.lawn(a, -0.88, b, -0.58)
        for x in (0.24, 0.38):
            p.tree(side * x, -0.80, 0.05, 0.03)
            p.tree(side * x, -0.66, 0.05, 0.03)
    return [p.finish("skyscraper%d" % level)]
