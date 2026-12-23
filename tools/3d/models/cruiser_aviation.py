"""The model cruiser_aviation, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """Missile cruiser forward, wide helicopter deck aft."""
    p = docks.Part(sheet)
    d = hull(p, 13.4, 1.56, 0.58, LEANER[level], 0.34)
    z = d + 0.34
    slab(p, [(-0.92, 0.55), (0.92, 0.55), (1.08, 1.5), (1.08, 5.2), (0.86, 6.75), (-0.86, 6.75), (-1.08, 5.2), (-1.08, 1.5)], z - 0.07, z, "flight", "side")
    p.box(-0.66, 0.60, 0.66, 6.0, d, z - 0.06, "house_plain", "dark")
    block(p, -2.60, 0.75, 1.14, d, d + 0.30, 1.10)
    block(p, -2.45, 0.60, 0.96, d + 0.30, d + 0.56, 0.90, 0.10, 0.02)
    block(p, -2.20, -1.20, 0.84, d + 0.56, d + 0.76, 0.80, 0.05, 0.02, "bridge")
    lattice(p, level, -1.02, d + 0.56, d + 1.72, 0.40, 0.14)
    air_search(p, level, -1.02, d + 1.70, 0.62, 0.26)
    funnel(p, level, 0.00, 0.62, 0.78, d + 0.56, d + 1.18, 0.10)
    pole(p, level, 0.30, d + 1.0, d + 1.65)
    for y in (-1.92, -1.56):
        director(p, level, 0, y, d + 0.76)
    for s in (-1, 1):
        close_in(p, level, s * 0.46, -0.65, d + 0.56, 90 * s)
        rafts(p, level, s * 0.50, -1.8, -1.2, d + 0.30)
    for y in (2.0, 3.3, 4.6, 5.9):
        landing_spot(p, level, y, z, 0.32, False)
    for x, y, t in ((0, 1.95, 180), (0.05, 3.3, 170), (0, 4.6, 180)):
        helicopter(p, level, x, y, z, t, 0.70)
    return p, {"gun_fore": (0, -5.05, d + 0.08), "missile_fore": (0, -3.95, d + 0.05), "missile_fore_2": (0, -3.05, d + 0.02)}
