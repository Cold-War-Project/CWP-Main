"""The model frigate_gun, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """War-built escort: one funnel, a gun at each end, depth charges aft."""
    p = docks.Part(sheet)
    d = hull(p, 8.4, 0.92, 0.42, LEANER[level], 0.28)
    block(p, -1.90, 1.15, 0.56, d, d + 0.20, 0.55)
    block(p, -1.60, -0.72, 0.50, d + 0.20, d + 0.40, 0.49)
    block(p, -1.52, -0.86, 0.46, d + 0.40, d + 0.56, 0.45, 0.02, 0, "bridge")
    lattice(p, level, -0.52, d + 0.20, d + 1.32, 0.20, 0.07)
    dome(p, level, 0, -0.52, d + 1.30, 0.06)
    p.cylinder(0, 0.30, d + 0.18, d + 0.78, 0.15, 0.14, (10, 6, 4)[level], "funnel", 0.6, cap="dark")
    for s in (-1, 1):
        boat(p, level, s * 0.33, 0.30, d + 0.06)
        rafts(p, level, s * 0.20, 0.62, 1.0, d + 0.20)
        if level == 0:
            for y in (-0.55, 0.95):
                p.box(s * 0.36 - 0.05, y - 0.07, s * 0.36 + 0.05, y + 0.07, d, d + 0.13, "steel")
                p.bar((s * 0.36, y, d + 0.13), (s * 0.48, y - 0.05, d + 0.22), 0.018, "dark")
            for y in (2.75, 3.0, 3.25):  # depth charge throwers, then the racks
                p.box(s * 0.27 - 0.04, y - 0.05, s * 0.27 + 0.04, y + 0.05, d, d + 0.10, "dark")
            p.box(s * 0.16 - 0.04, 3.55, s * 0.16 + 0.04, 4.0, d, d + 0.09, "dark", "steel")
    return p, {"gun_fore": (0, -2.55, d + 0.03), "gun_aft": (0, 1.95, d, 180)}
