"""The model arsenal, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """Low hull filled with launch cells, hardly any superstructure."""
    p = docks.Part(sheet)
    d = hull(p, 13.4, 1.62, 0.50, LEANER[level], 0.16)
    for y in (-3.2, -2.15, -1.10, -0.05, 1.0):
        for s in (-1, 1):
            cells(p, s * 0.36 - 0.27, y, s * 0.36 + 0.27, y + 0.88, d)
    block(p, 2.30, 4.30, 1.20, d, d + 0.40, 0.92, 0.22, 0.10, "house_plain")
    block(p, 2.62, 3.90, 0.88, d + 0.40, d + 0.66, 0.66, 0.12, 0.10, ("bridge", "array", "house_plain", "array"))
    block(p, 2.95, 3.55, 0.44, d + 0.66, d + 1.12, 0.18, 0.16, 0.12, ("array",) * 4, "dark")
    pole(p, level, 3.28, d + 1.08, d + 1.45, 0, 1)
    close_in(p, level, 0.42, 2.10, d, 45)
    close_in(p, level, -0.42, 2.10, d, -45)
    landing_spot(p, level, 5.35, d)
    helicopter(p, level, 0, 5.30, d, 180, 0.62)
    return p, {"missile_fore": (0.36, -2.75, d + 0.02), "missile_mid": (-0.36, -0.65, d + 0.02), "missile_aft": (0.36, 1.45, d + 0.02)}
