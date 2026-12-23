"""The model battlecruiser, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """Older capital ship as it looked in 1945: four twin turrets, spotting top on a tripod."""
    p = docks.Part(sheet)
    d = hull(p, 13.6, 1.72, 0.66, LEANER[level], 0.36)
    barbette(p, level, -3.05, d, d + 0.28, 0.32)
    barbette(p, level, 3.05, d, d + 0.28, 0.32)
    block(p, -2.35, 2.35, 1.06, d, d + 0.24, 1.04)
    block(p, -2.20, 0.95, 0.84, d + 0.24, d + 0.46, 0.82)
    block(p, -2.15, -1.25, 0.66, d + 0.46, d + 0.72, 0.64)
    block(p, -2.05, -1.35, 0.54, d + 0.72, d + 0.90, 0.52, 0.03, 0.0, "bridge")
    gun_director(p, level, 0, -1.82, d + 0.90, 0.85)
    tripod(p, level, -1.40, d + 0.46, d + 2.10, 0.22)
    block(p, -1.52, -1.28, 0.26, d + 1.42, d + 1.58, 0.28, -0.02, -0.02, "bridge")
    air_search(p, level, -1.40, d + 2.06, 0.32, 0.18)
    funnel(p, level, -0.62, 0.46, 0.62, d + 0.46, d + 1.36, 0.03)
    funnel(p, level, 0.42, 0.46, 0.58, d + 0.46, d + 1.32, 0.03)
    block(p, 1.35, 2.05, 0.50, d + 0.24, d + 0.62, 0.46)
    tripod(p, level, 1.18, d + 0.24, d + 1.80, 0.18)
    gun_director(p, level, 0, 1.76, d + 0.62, 0.85)
    for s in (-1, 1):
        for y in (-1.45, -0.55, 0.35, 1.25):
            small_guns(p, level, s * 0.67, y, d, s)
        for y in (-1.00, -0.10, 0.80):
            light_guns(p, level, s * 0.70, y, d + 0.01, s)
        light_guns(p, level, s * 0.40, 2.20, d + 0.24, s)
        boat(p, level, s * 0.40, 1.12, d + 0.25)
        rafts(p, level, s * 0.44, -0.12, 0.10, d + 0.46)
    return p, {"gun_fore": (0, -4.15, d + 0.03), "gun_fore_high": (0, -3.05, d + 0.29), "gun_aft_high": (0, 3.05, d + 0.29, 180), "gun_aft": (0, 4.15, d + 0.03, 180)}
