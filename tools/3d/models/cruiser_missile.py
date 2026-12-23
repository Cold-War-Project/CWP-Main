"""The model cruiser_missile, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """Around 1965: big aerials on lattice masts, twin-arm launchers at both ends."""
    p = docks.Part(sheet)
    d = hull(p, 13.4, 1.42, 0.62, LEANER[level], 0.34)
    block(p, -2.70, 3.10, 1.12, d, d + 0.26, 1.10)
    block(p, -2.55, -0.55, 0.92, d + 0.26, d + 0.50, 0.90)
    block(p, -2.45, -1.10, 0.80, d + 0.50, d + 0.72, 0.78, 0.04, 0.0, "house")
    block(p, -2.38, -1.60, 0.72, d + 0.72, d + 0.90, 0.70, 0.02, 0.0, "bridge")
    lattice(p, level, -0.80, d + 0.50, d + 1.85, 0.38, 0.12)
    air_search(p, level, -0.80, d + 1.84, 0.62, 0.24)
    funnel(p, level, -0.12, 0.46, 0.56, d + 0.26, d + 1.05, 0.10)
    lattice(p, level, 0.85, d + 0.26, d + 1.60, 0.38, 0.12)
    air_search(p, level, 0.85, d + 1.59, 0.50, 0.30, 0, -30)
    funnel(p, level, 1.52, 0.46, 0.52, d + 0.26, d + 0.98, 0.10)
    block(p, 2.10, 2.95, 0.80, d + 0.26, d + 0.52, 0.78)
    for y, z, t in ((-1.95, d + 0.90, 0), (-1.68, d + 0.90, 0), (2.35, d + 0.52, 180), (2.72, d + 0.52, 180)):
        director(p, level, 0, y, z, t)
    for s in (-1, 1):
        boat(p, level, s * 0.50, 0.5, d + 0.27)
        rafts(p, level, s * 0.52, -0.3, 0.2, d + 0.26)
        tubes(p, level, s * 0.40, 1.95, d + 0.27, s, 3)
        close_in(p, level, s * 0.44, -0.75, d + 0.50, 90 * s)
    landing_spot(p, level, 5.55, d)
    return p, {"gun_fore": (0, -4.55, d + 0.05), "missile_fore": (0, -3.45, d + 0.02), "missile_aft": (0, 3.75, d, 180)}
