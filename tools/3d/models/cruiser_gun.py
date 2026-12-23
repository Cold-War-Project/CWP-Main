"""The model cruiser_gun, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """War-built cruiser: three triple turrets, two funnels, floatplane catapults at the stern."""
    p = docks.Part(sheet)
    d = hull(p, 13.4, 1.36, 0.60, LEANER[level], 0.34)
    barbette(p, level, -3.20, d, d + 0.24, 0.26)
    block(p, -2.50, 2.35, 0.86, d, d + 0.24, 0.84)
    block(p, -2.40, -0.95, 0.68, d + 0.24, d + 0.46, 0.66)
    block(p, -2.30, -1.45, 0.56, d + 0.46, d + 0.66, 0.54)
    block(p, -2.24, -1.55, 0.48, d + 0.66, d + 0.82, 0.46, 0.03, 0.0, "bridge")
    gun_director(p, level, 0, -1.86, d + 0.82, 0.80)
    tripod(p, level, -1.30, d + 0.46, d + 2.00, 0.18)
    air_search(p, level, -1.30, d + 1.96, 0.38, 0.22)
    funnel(p, level, -0.55, 0.34, 0.48, d + 0.24, d + 1.12, 0.08)
    block(p, -0.10, 0.35, 0.44, d + 0.24, d + 0.42, 0.42)
    funnel(p, level, 0.75, 0.34, 0.46, d + 0.24, d + 1.08, 0.08)
    tripod(p, level, 1.20, d + 0.24, d + 1.62, 0.16)
    air_search(p, level, 1.20, d + 1.58, 0.28, 0.14, 0, -25)
    block(p, 1.42, 2.10, 0.50, d + 0.24, d + 0.52, 0.48)
    gun_director(p, level, 0, 1.80, d + 0.52, 0.75)
    for s in (-1, 1):
        for y in (-1.05, 0.10, 1.30):
            small_guns(p, level, s * 0.54, y, d, s)
        for y in (-0.48, 0.70):
            light_guns(p, level, s * 0.55, y, d + 0.01, s)
        light_guns(p, level, s * 0.30, 2.24, d + 0.24, s)
        light_guns(p, level, s * 0.28, -2.72, d + 0.01, s)
        boat(p, level, s * 0.29, 0.12, d + 0.24)
        if level < 2:  # catapult
            p.bar((s * 0.36, 4.95, d + 0.055), (s * 0.36, 6.05, d + 0.075), 0.075, "lattice", 0.06)
    if level == 0:
        jet(p, level, 0.36, 5.45, d + 0.13, 180, 0.62, "navy", False)
        for x in (0.28, 0.44):  # floats
            p.bar((x, 5.12, d + 0.125), (x, 5.72, d + 0.125), 0.045, "navy", 0.05, caps=True)
        p.bar((0, 6.35, d), (0, 6.35, d + 0.34), 0.035, "steel")
        p.bar((0, 6.35, d + 0.34), (0, 5.95, d + 0.62), 0.028, "steel")
    return p, {"gun_fore": (0, -4.15, d + 0.02), "gun_fore_high": (0, -3.20, d + 0.25), "gun_aft": (0, 3.10, d + 0.02, 180)}
