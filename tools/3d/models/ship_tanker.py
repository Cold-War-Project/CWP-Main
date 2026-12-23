"""The model ship_tanker, built by tools/3d/ships.py, which also paints its texture."""
from ships import *


def build(sheet, level):
    p = docks.Part(sheet)
    d = hull(p, 7.8, 1.04, 0.34, "side_black", "deck_green", (FINE, MIDDLE, FAR)[level], 0.26)
    smoke = deckhouse(p, level, 1.95, 3.15, 0.84, d, 2, (2.62, 0.14, 0.46))
    deckhouse(p, level, -0.90, -0.30, 0.74, d, 2)
    p.box(-0.035, -0.30, 0.035, 1.95, d + 0.17, d + 0.20, "pipe", "yellow")  # catwalk between the houses
    p.box(-0.035, -2.75, 0.035, -0.90, d + 0.17, d + 0.20, "pipe", "yellow")
    if level < 2:
        for y in (-2.4, -1.9, -1.4, 0.2, 0.7, 1.2, 1.7):
            p.bar((0, y, d), (0, y, d + 0.17), 0.03, "pipe")
        for x in ((-0.17, -0.11, 0.11, 0.17) if level == 0 else (-0.14, 0.14)):
            p.bar((x, -2.55, d + 0.05), (x, -0.95, d + 0.05), 0.035, "pipe")
            p.bar((x, -0.25, d + 0.05), (x, 1.90, d + 0.05), 0.035, "pipe")
    if level == 0:
        for y in (0.62, 0.74, 0.86):  # loading manifold
            p.bar((-0.44, y, d + 0.08), (0.44, y, d + 0.08), 0.04, "boot")
        for s in (-1, 1):
            for y in (-2.2, -1.75, -1.3, 0.1, 0.45, 1.15, 1.6):
                p.cylinder(s * 0.32, y, d, d + 0.06, 0.05, 0.05, 6, "pipe", 1, cap="yellow")
            p.bar((s * 0.24, 0.74, d), (s * 0.24, 0.74, d + 0.62), 0.045, "buff", width_b=0.03)
            p.bar((s * 0.24, 0.72, d + 0.12), (s * 0.30, 0.18, d + 0.42), 0.028, "buff")
        p.bar((0, -2.75, d), (0, -2.75, d + 0.72), 0.045, "buff", width_b=0.025)
    return p, {"funnel": smoke}
