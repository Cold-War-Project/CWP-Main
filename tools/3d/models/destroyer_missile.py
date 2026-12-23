"""The model destroyer_missile, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """Around 1965: two raked funnels with masts through them, a launcher aft."""
    p = docks.Part(sheet)
    d = hull(p, 9.4, 1.02, 0.48, LEANER[level], 0.28)
    block(p, -1.85, 2.35, 0.78, d, d + 0.22, 0.76)
    block(p, -1.75, -0.55, 0.68, d + 0.22, d + 0.42, 0.66)
    block(p, -1.68, -0.95, 0.60, d + 0.42, d + 0.60, 0.58, 0.03, 0, "bridge")
    director(p, level, 0, -1.25, d + 0.60)
    funnel(p, level, -0.10, 0.34, 0.46, d + 0.22, d + 0.82, 0.10)
    lattice(p, level, -0.48, d + 0.42, d + 1.42, 0.24, 0.09)
    air_search(p, level, -0.48, d + 1.41, 0.42, 0.18)
    funnel(p, level, 1.05, 0.34, 0.46, d + 0.22, d + 0.76, 0.10)
    pole(p, level, 0.72, d + 0.22, d + 1.32)
    air_search(p, level, 1.52, d + 0.50, 0.36, 0.26, 0, -25)
    block(p, 1.42, 2.15, 0.52, d + 0.22, d + 0.50, 0.50)
    director(p, level, 0, 1.92, d + 0.50, 180)
    p.box(-0.17, 0.32, 0.17, 0.62, d + 0.22, d + 0.40, "raft", "house_plain")  # box launcher against submarines
    for s in (-1, 1):
        boat(p, level, s * 0.33, 0.28, d + 0.23)
        rafts(p, level, s * 0.34, -0.55, -0.1, d + 0.22)
        if level < 2:
            p.bar((s * 0.40, 1.55, d + 0.06), (s * 0.40, 2.05, d + 0.06), 0.09, "steel", caps=True)  # torpedo tubes
    return p, {"gun_fore": (0, -2.75, d + 0.04), "gun_aft": (0, 2.80, d, 180), "missile_aft": (0, 3.60, d, 180)}
