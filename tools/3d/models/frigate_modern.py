"""The model frigate_modern, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    p = docks.Part(sheet)
    d, k = sharp_ship(p, level, 8.4, 0.98, 0.48, 0, False, 0.36)
    helicopter(p, level, 0, 3.20, d, 180, 0.60)
    return p, {"gun_fore": (0, -3.25, d + 0.03), "missile_fore": (0.10, -2.56, d + 0.015)}
