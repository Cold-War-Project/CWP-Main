"""The model destroyer_modern, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    p = docks.Part(sheet)
    d, k = sharp_ship(p, level, 9.4, 1.12, 0.52, 0)
    helicopter(p, level, 0, 3.55, d, 180, 0.62)
    return p, {"gun_fore": (0, -3.55, d + 0.03), "missile_fore": (0.12, -2.80, d + 0.015), "missile_aft": (0.10, 2.00, d + 0.385)}
