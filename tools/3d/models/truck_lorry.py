"""The model truck_lorry, built by tools/3d/vehicles.py, which also paints its texture."""
from vehicles import *


def build(sheet, level):
    p = docks.Part(sheet)
    cabin(p, level, -0.50, -0.24, 0.185, 0.115, 0.46, 0.20)
    p.box(-0.10, -0.66, 0.10, 0.70, 0.085, 0.125, "dark")
    w, foot, eave = 0.205, 0.165, 0.46
    side = [(w, foot), (w, eave), (w * 0.72, eave + 0.07), (0, eave + 0.09)]
    p.box(-w, -0.20, w, 0.72, 0.125, 0.166, "dark")
    loft(p, [(-0.20, side), (0.72, side)], [("tilt", 0, 1), ("tilt", 0, 0.3), ("tilt", 0, 0.2)], "tilt", "tilt")
    wheels(p, level, (-0.52, 0.34, 0.52), 0.200, 0.085, 0.06)
    if level < 2:
        for s in (-1, 1):
            p.box(s * 0.16 - 0.02, 0.70, s * 0.16 + 0.02, 0.728, 0.13, 0.16, "tail")
    return p
