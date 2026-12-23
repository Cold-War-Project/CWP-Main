"""The model office_government, built by tools/3d/offices.py, which also paints its texture."""
from offices import *


def build(sheet, level):
    p = Town(sheet, level)
    L = level
    p.slab(-0.45, -0.45, 0.45, 0.45, 0.012, "paving")
    wing = 0.055 + 3 * 0.088
    for side in (-1, 1):
        a, b = sorted((side * 0.16, side * 0.34))
        p.block(rect(a, -0.12, b, 0.16), 3, 0.088, "stone", base="plain", low=0.055, seed=side)
        a, b = sorted((side * 0.30, side * 0.43))  # end pavilions reach forward and back
        z = p.block(rect(a, -0.22, b, 0.38), 3, 0.093, "stone", base="plain", low=0.06, seed=2 + side)
        p.hip(a + 0.02, -0.20, b - 0.02, 0.36, z, z + 0.055, 0.03, "copper")
    if L < 2:
        p.block(rect(-0.30, 0.28, 0.30, 0.38), 2, 0.088, "stone", base="plain", low=0.055)
    # Centre: tall pilasters before dark glass, a heavy attic above.
    p.box(-0.175, -0.20, 0.175, 0.20, -0.12, 0.07, "plain")
    p.walls(rect(-0.165, -0.19, 0.165, 0.19), 0.07, 0.37, "glass", 3)
    if L < 2:
        p.ring(rect(-0.175, -0.20, 0.175, 0.20), rect(-0.165, -0.19, 0.165, 0.19), 0.07, "plain")
        p.fins((-0.153, -0.19), (0.153, -0.19), 0.07, 0.372, 7, 0.045, 0.024, "concrete", ends=True)
        p.fins((0.153, 0.19), (-0.153, 0.19), 0.07, 0.372, 7, 0.02, 0.024, "concrete", ends=True)
        for x in (-0.165, 0.165):
            a, b = ((x, 0.19), (x, -0.19)) if x < 0 else ((x, -0.19), (x, 0.19))
            p.fins(a, b, 0.07, 0.372, 7, 0.01, 0.024, "concrete")
    attic = rect(-0.185, -0.245, 0.185, 0.215)
    if L < 2:
        p.lid(attic, 0.37, "concrete", up=False)
    p.walls(attic, 0.37, 0.425, "plain")
    p.top(attic, 0.425, 0.01, 0.022)
    p.box(-0.13, -0.14, 0.13, 0.14, 0.43, 0.475, "plain", "roof")
    p.hip(-0.12, -0.13, 0.12, 0.13, 0.475, 0.525, 0.06, "copper")
    # Steps up to the doors.
    for k in range(3 if L == 0 else 1):
        d = 0.03 * k
        p.box(-0.15 + d / 3, -0.32 + d, 0.15 - d / 3, -0.20, -0.12 if k == 0 else 0.0, 0.028 + 0.016 * k, "concrete", "concrete")
    p.cylinder(0, 0, 0.525, 0.74, 0.006, 0.004, 4 if L < 2 else 3, "metal", 0.05)
    flag = [(0.004, 0, 0.655), (0.105, 0.012, 0.648), (0.105, 0.012, 0.718), (0.004, 0, 0.725)]
    p.quad(flag, "water", 0.1)
    back = [(x, y + 0.002, z) for x, y, z in flag]  # apart from the front, or the exporter merges them
    p.quad([back[1], back[0], back[3], back[2]], "water", 0.1)
    for side in (-1, 1):
        a, b = sorted((side * 0.185, side * 0.42))
        p.lawn(a, -0.42, b, -0.26)
        p.tree(side * 0.25, -0.34, 0.036, 0.03)
        p.tree(side * 0.36, -0.34, 0.036, 0.03)
    return [p.finish("ministry%d" % level)]
