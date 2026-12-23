"""The model corvette_modern, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    p = docks.Part(sheet)
    d = hull(p, 4.5, 0.66, 0.28, LEANER[level], 0.12)
    block(p, -1.05, 0.95, 0.56, d, d + 0.24, 0.42, 0.14, 0.05, "house_plain")
    block(p, -0.80, 0.05, 0.40, d + 0.24, d + 0.37, 0.32, 0.07, 0.04, "bridge")
    block(p, -0.42, -0.08, 0.17, d + 0.37, d + 0.78, 0.08, 0.05, 0.03, ("array",) * 4, "dark")
    pole(p, level, -0.24, d + 0.75, d + 1.02, 0, 1)
    funnel(p, level, 0.48, 0.24, 0.30, d + 0.24, d + 0.36, 0.03)
    cells(p, -0.13, 0.98, 0.13, 1.22, d)
    landing_spot(p, level, 1.68, d, 0.18)
    return p, {"gun_fore": (0, -1.42, d + 0.01), "missile_aft": (0, 1.10, d + 0.02)}
