"""The model corvette_gun, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """Small patrol ship of the 1940s."""
    p = docks.Part(sheet)
    d = hull(p, 4.4, 0.64, 0.28, LEANER[level], 0.20)
    block(p, -0.80, 0.80, 0.36, d, d + 0.15, 0.35)
    block(p, -0.70, -0.25, 0.32, d + 0.15, d + 0.29, 0.31, 0.01, 0, "bridge")
    pole(p, level, -0.12, d + 0.15, d + 0.85, 0, 2)
    p.cylinder(0, 0.28, d + 0.13, d + 0.48, 0.095, 0.09, (8, 6, 4)[level], "funnel", 0.6, cap="dark")
    if level == 0:
        for s in (-1, 1):
            p.box(s * 0.22 - 0.03, 0.05, s * 0.22 + 0.03, 0.40, d + 0.05, d + 0.10, "raft", "dark")
            p.box(s * 0.12 - 0.03, 1.75, s * 0.12 + 0.03, 2.05, d, d + 0.07, "dark", "steel")
        p.box(-0.05, 0.62, 0.05, 0.74, d + 0.15, d + 0.24, "steel")
        p.bar((0, 0.68, d + 0.23), (0, 0.88, d + 0.33), 0.02, "dark")
    return p, {"gun_fore": (0, -1.25, d + 0.03)}
