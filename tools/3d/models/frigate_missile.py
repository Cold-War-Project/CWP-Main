"""The model frigate_missile, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    p = docks.Part(sheet)
    d = hull(p, 8.4, 0.92, 0.44, LEANER[level], 0.26)
    block(p, -1.60, 2.05, 0.76, d, d + 0.24, 0.72)
    block(p, -1.50, -0.45, 0.62, d + 0.24, d + 0.44, 0.60)
    block(p, -1.42, -0.80, 0.56, d + 0.44, d + 0.61, 0.54, 0.03, 0, "bridge")
    dome(p, level, 0, -1.02, d + 0.61, 0.10)
    lattice(p, level, -0.32, d + 0.44, d + 1.25, 0.22, 0.08)
    air_search(p, level, -0.32, d + 1.24, 0.42, 0.14)
    funnel(p, level, 0.66, 0.38, 0.52, d + 0.24, d + 0.66, 0.06)
    block(p, 1.18, 2.00, 0.66, d + 0.24, d + 0.52, 0.62, 0, 0.02, "house_plain")
    close_in(p, level, 0, 1.62, d + 0.52, 180)
    for s in (-1, 1):
        tubes(p, level, s * 0.16, 0.10, d + 0.24, s, 4, 0.26)
        rafts(p, level, s * 0.32, -0.40, -0.05, d + 0.24)
        boat(p, level, s * 0.33, 0.95, d + 0.25)
    landing_spot(p, level, 3.00, d, 0.25)
    helicopter(p, level, 0, 2.92, d, 180, 0.60)
    return p, {"gun_fore": (0, -3.05, d + 0.06), "missile_fore": (0, -2.10, d + 0.01)}
