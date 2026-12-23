"""The model destroyer_gun, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """War-built: open gun mounts in pairs, two narrow funnels, tripod mast."""
    p = docks.Part(sheet)
    d = hull(p, 9.4, 0.94, 0.44, LEANER[level], 0.28)
    block(p, -2.35, -1.02, 0.56, d, d + 0.20, 0.55)
    block(p, -1.72, -1.05, 0.48, d + 0.20, d + 0.40, 0.47)
    block(p, -1.62, -1.12, 0.44, d + 0.40, d + 0.55, 0.43, 0.02, 0, "bridge")
    p.box(-0.10, -1.42, 0.10, -1.22, d + 0.55, d + 0.67, "steel")  # gunnery director
    p.bar((0, -0.82, d), (0, -0.82, d + 1.30), 0.05, "steel", width_b=0.02)
    if level < 2:
        for s in (-1, 1):
            p.bar((s * 0.17, -0.55, d), (0, -0.82, d + 0.95), 0.025, "steel")
        air_search(p, level, -0.82, d + 1.24, 0.24, 0.12)
    for y in (-0.42, 0.62):
        block(p, y - 0.24, y + 0.24, 0.44, d, d + 0.12, 0.42)
        p.cylinder(0, y, d + 0.10, d + 0.74, 0.115, 0.105, (10, 6, 4)[level], "funnel", 0.6, cap="dark")
    if level < 2:
        for y, t in ((0.12, 12), (1.12, -8)):  # torpedo tubes on the centreline
            p.at(0, y, d + 0.05, t)
            for x in ((-0.10, -0.05, 0, 0.05, 0.10) if level == 0 else (0,)):
                p.bar((x, -0.27, 0.05), (x, 0.27, 0.05), 0.044 if level == 0 else 0.24, "steel", 0.05, caps=True)
            p.at()
    block(p, 1.50, 2.62, 0.50, d, d + 0.20, 0.49)
    for s in (-1, 1):
        for y in (-0.95, 1.75):
            if level == 0:
                p.box(s * 0.32 - 0.05, y - 0.07, s * 0.32 + 0.05, y + 0.07, d, d + 0.13, "steel")
                p.bar((s * 0.32, y, d + 0.13), (s * 0.44, y - 0.05, d + 0.22), 0.018, "dark")
        rafts(p, level, s * 0.30, -0.20, 0.05, d)
    if level == 0:
        for s in (-1, 1):  # depth charge racks
            p.box(s * 0.16 - 0.04, 4.10, s * 0.16 + 0.04, 4.55, d, d + 0.09, "dark", "steel")
    return p, {"gun_fore": (0, -3.02, d + 0.04), "gun_fore_high": (0, -2.05, d + 0.20), "gun_aft_high": (0, 2.32, d + 0.20, 180), "gun_aft": (0, 3.15, d, 180)}
