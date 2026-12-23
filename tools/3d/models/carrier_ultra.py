"""The model carrier_ultra, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    p = docks.Part(sheet)
    z = 1.05
    outline = [(-0.80, -8.10), (0.80, -8.10), (1.10, -5.6), (1.94, -3.4), (1.98, 2.2), (1.56, 5.0), (1.36, 8.10), (-1.10, 8.10), (-1.56, 5.6), (-1.60, -3.9), (-1.06, -5.3)]
    flat_top(p, level, 16.2, outline, z, ((0.14, 7.95), (1.52, -3.0), 0.42), ((-1.57, -3.4, -1.04, -2.3), (-1.57, 0.4, -1.04, 1.5)), 1.80)
    if level < 2:
        for x in (-0.38, 0.38):
            line(p, (x, -8.0), (x * 1.1, -4.1), z + 0.006, 0.030)
    top = z
    for a, b, w, high in ((2.55, 3.65, 0.46, 0.42), (2.66, 3.50, 0.40, 0.36)):  # small island far aft, with flat radars
        block(p, a, b, w, top, top + high, w - 0.07, 0.06, 0.06, ("bridge", "array", "bridge", "array") if top > z + 0.1 else "house", "deck", -1.20)
        top += high
    block(p, 2.86, 3.30, 0.28, top, top + 0.42, 0.14, 0.08, 0.08, "house_plain", "dark", -1.20)
    pole(p, level, 3.08, top + 0.40, top + 0.95, -1.20)
    for x, y, t in ((-1.24, -1.70, 65), (-1.26, -1.05, 65), (-1.26, -0.40, 65), (-1.24, 1.95, 65), (-0.55, -3.9, 40), (-0.66, 6.9, 100), (-0.76, 6.1, 100), (1.46, 2.6, -70), (1.42, 3.3, -70)):
        jet(p, level, x, y, z, t, 0.80, "jet")
    for x, y, t in ((-1.30, 4.20, 65), (-1.28, 4.70, 65), (0.70, -4.2, -15), (1.40, 4.0, -70)):  # drones: a bare wing
        if level < 2:
            p.at(x, y, z + 0.06, t)
            blade(p, [(0, -0.28, 0), (0.42, 0.12, 0), (0.0, 0.10, 0.0), (-0.42, 0.12, 0)], "dark")
            p.bar((0, -0.18, 0.01), (0, 0.10, 0.01), 0.09, "dark", 0.07, width_b=0.04)
            p.at()
    for x, y, t in ((1.46, 5.2, 90), (-1.46, 5.9, -90), (1.06, -5.2, 60)):
        close_in(p, level, x, y, z - 0.10, t)
    return p, {"missile_fore": sponson(p, 2.14, -2.4, z), "missile_aft": sponson(p, -1.58, 6.6, z)}
