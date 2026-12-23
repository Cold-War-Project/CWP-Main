"""The model battleship, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """Fast battleship of the 1940s: three triple turrets, tower foremast, two funnels."""
    p = docks.Part(sheet)
    d = hull(p, 16.8, 2.30, 0.78, LEANER[level], 0.42)
    barbette(p, level, -3.55, d, d + 0.36, 0.42)
    block(p, -2.60, 2.75, 1.42, d, d + 0.28, 1.40)
    block(p, -2.35, 2.45, 1.12, d + 0.28, d + 0.52, 1.10)
    block(p, -2.30, -1.10, 0.86, d + 0.52, d + 0.76, 0.84)
    block(p, -2.22, -1.25, 0.70, d + 0.76, d + 0.98, 0.68, 0.03, 0.0, "bridge")
    block(p, -1.98, -1.32, 0.50, d + 0.98, d + 1.42, 0.42, 0.05, 0.05)
    block(p, -1.94, -1.36, 0.48, d + 1.42, d + 1.58, 0.46, 0.0, 0.0, "bridge")
    gun_director(p, level, 0, -1.66, d + 1.58, 1.15)
    gun_director(p, level, 0, -2.02, d + 0.98, 0.8)
    tripod(p, level, -1.12, d + 0.52, d + 2.65, 0.14)
    air_search(p, level, -1.12, d + 2.30, 0.46, 0.30)
    funnel(p, level, -0.38, 0.52, 0.72, d + 0.52, d + 1.62, 0.10)
    block(p, 0.12, 0.62, 0.58, d + 0.52, d + 0.78, 0.56)
    funnel(p, level, 1.08, 0.52, 0.68, d + 0.52, d + 1.50, 0.10)
    tripod(p, level, 1.52, d + 0.52, d + 2.15)
    air_search(p, level, 1.52, d + 2.10, 0.34, 0.16, 0, -25)
    block(p, 1.72, 2.32, 0.52, d + 0.52, d + 0.92, 0.46, 0.03, 0.03)
    gun_director(p, level, 0, 2.02, d + 0.92, 1.05)
    for s in (-1, 1):
        for y in (-1.75, -0.65, 0.45, 1.55):
            small_guns(p, level, s * 0.90, y, d, s)
        for y in (-1.20, -0.10, 1.00):
            small_guns(p, level, s * 0.60, y, d + 0.28, s)
            light_guns(p, level, s * 0.94, y, d + 0.01, s)
        light_guns(p, level, s * 0.55, 2.55, d + 0.28, s)
        light_guns(p, level, s * 0.42, -2.92, d + 0.01, s)
        light_guns(p, level, s * 0.40, 6.60, d + 0.01, s)
        light_guns(p, level, s * 0.30, -6.55, d + rise(p, -6.55) + 0.01, s)
        boat(p, level, s * 0.42, 0.37, d + 0.52)
        rafts(p, level, s * 1.02, 2.95, 3.40, d)
    return p, {"gun_fore": (0, -4.95, d + 0.03), "gun_fore_high": (0, -3.55, d + 0.37), "gun_aft": (0, 4.05, d + 0.03, 180)}
