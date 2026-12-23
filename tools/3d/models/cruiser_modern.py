"""The model cruiser_modern, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    p = docks.Part(sheet)
    d, k = sharp_ship(p, level, 13.4, 1.50, 0.66, 0, True, 0.62)
    helicopter(p, level, 0.06, 5.10, d, 180, 0.66)
    return p, {"gun_fore": (0, -5.05, d + 0.05), "missile_fore": (0.15, -3.95, d + 0.015), "missile_aft": (0.12, 2.86, d + 0.36 * k + 0.025)}
