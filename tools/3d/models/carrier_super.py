"""The model carrier_super, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    p = docks.Part(sheet)
    z = 1.02
    outline = [(-0.70, -8.05), (0.72, -8.05), (0.98, -5.4), (1.82, -3.0), (1.90, 1.6), (1.50, 4.6), (1.34, 8.05), (-1.02, 8.05), (-1.16, 5.9), (-1.52, 4.9), (-1.52, -3.6), (-0.98, -4.9)]
    flat_top(p, level, 16.2, outline, z, ((0.12, 7.9), (1.42, -2.6), 0.42), ((-1.50, -3.2, -0.98, -2.1), (-1.50, 2.5, -0.98, 3.6)), 1.75)
    if level < 2:
        for x in (-0.36, 0.36):  # catapults
            line(p, (x, -7.95), (x * 1.1, -4.0), z + 0.006, 0.030)
    top = island(p, level, -1.16, -0.75, 1.05, 0.46, z, 4)
    lattice(p, level, 0.42, top, top + 0.75, 0.26, 0.09, -1.16)
    pole(p, level, 0.05, top, top + 0.55, -1.16)
    air_search(p, level, -0.22, top, 0.42, 0.16, -1.16)
    funnel(p, level, 0.72, 0.30, 0.36, top - 0.20, top + 0.16, 0.04, -1.16)
    if level == 0:
        dome(p, 0, -1.02, 0.28, top, 0.07)
    for x, y, t in ((-1.20, -1.55, 65), (-1.22, -2.15, 65), (-1.20, 2.10, 65), (-1.20, 4.15, 65), (-1.18, 4.75, 65), (-0.55, -3.7, 40), (0.62, -3.6, -20), (-0.62, 6.9, 100), (-0.70, 6.0, 100), (-0.72, 5.2, 100), (1.42, 1.9, -70), (1.40, 2.6, -70)):
        jet(p, level, x, y, z, t)
    jet(p, level, -0.36, -5.2, z, 0)
    helicopter(p, level, -1.12, 1.62, z, 20)
    for x, y, t in ((1.40, 4.75, 90), (-1.30, 5.30, -90), (0.96, -4.9, 60)):
        close_in(p, level, x, y, z - 0.10, t)
    return p, {"missile_fore": sponson(p, 2.06, -2.2, z), "missile_aft": sponson(p, -1.40, 6.6, z)}
