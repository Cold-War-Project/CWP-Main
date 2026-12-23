"""The model truck_artic, built by tools/3d/vehicles.py, which also paints its texture."""
from vehicles import *


def build(sheet, level):
    p = docks.Part(sheet)
    cabin(p, level, -1.12, -0.80, 0.205, 0.115, 0.60)
    p.box(-0.10, -1.10, 0.10, -0.25, 0.085, 0.130, "dark")
    p.box(-0.215, -0.74, 0.215, 1.12, 0.185, 0.665, "cargo", "roof")
    p.box(-0.11, -0.70, 0.11, 1.10, 0.125, 0.186, "dark")
    wheels(p, level, (-0.94, -0.46, -0.28, 0.66, 0.85), 0.210, 0.085, 0.07)
    if level < 2:
        for s in (-1, 1):
            p.box(s * 0.17 - 0.025, 1.11, s * 0.17 + 0.025, 1.128, 0.195, 0.225, "tail")
            p.box(s * 0.15 - 0.012, -0.36, s * 0.15 + 0.012, -0.32, 0.02, 0.185, "dark")
    return p
