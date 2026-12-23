"""The model landing, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """Landing ship with a flight deck aft and a dock gate in the stern."""
    p = docks.Part(sheet)
    d = hull(p, 10.2, 1.50, 0.66, BLUFFER[level], 0.24)
    block(p, -2.60, 0.70, 1.34, d, d + 0.36, 1.30)
    block(p, -2.45, -0.20, 1.18, d + 0.36, d + 0.66, 1.12)
    block(p, -2.36, -1.40, 1.10, d + 0.66, d + 0.88, 1.06, 0.03, 0, "bridge")
    lattice(p, level, -1.05, d + 0.66, d + 1.62, 0.28, 0.10)
    air_search(p, level, -1.05, d + 1.60, 0.46, 0.18)
    for s in (-1, 1):
        funnel(p, level, 0.10, 0.24, 0.44, d + 0.36, d + 0.92, 0.05, s * 0.44)
        boat(p, level, s * 0.60, -0.35, d + 0.67)
        close_in(p, level, s * 0.50, -2.85, d + rise(p, -2.85), 0)
    if level < 2:
        p.bar((0.36, 0.45, d + 0.36), (0.36, 0.45, d + 0.80), 0.06, "steel")
        p.bar((0.36, 0.45, d + 0.78), (0.10, 1.35, d + 0.98), 0.045, "yellow")
        p.box(-0.55, 5.08, 0.55, 5.115, 0.10, 0.56, "dark")
    for y in (2.0, 3.8):
        landing_spot(p, level, y, d, 0.40)
    helicopter(p, level, 0.02, 3.75, d, 180, 0.78)
    helicopter(p, level, 0.02, 1.95, d, 180, 0.78)
    return p, {"gun_fore": (0, -3.65, d + 0.04)}
