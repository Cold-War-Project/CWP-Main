"""The model mine_coal, built by tools/3d/extraction.py, which also paints its texture."""
from extraction import *

CHIMNEY = (-0.62, 1.02, 1.00)
SHAFT = (-0.40, 0.34)
WINDER = (-1.28, 0.16, -0.90, 0.52)
WASHERY = (0.04, -0.56, 0.62, -0.10)
TIP = (0.77, 0.79, 0.58, 0.56, 0.54)
HEAP = (0.96, -0.90)
RAILS = (-0.44, -0.32)


def shaft(p):
    """Headgear over the shaft house, ropes to the winding house on the left."""
    L, (x, y), (x0, y0, x1, y1) = p.level, SHAFT, WINDER
    headframe(p, x, y, -90, 0.82, 0.090, 0.058, 0.090, 0.34, (abs(x1 - x) + 0.02, 0.235))
    barn(p, corner_ring(x - 0.20, y - 0.15, x + 0.24, y + 0.15), 0.180, 0.245, "clad")
    barn(p, corner_ring(*WINDER), 0.200, 0.300, "control")
    if L == 2:
        return
    door(p, (x - 0.12, y - 0.15), (x + 0.02, y - 0.15), 0.125, 1)
    door(p, (x0 + 0.13, y0), (x0 + 0.23, y0), 0.120, 7)
    if L:
        return
    roof_vent(p, x0 + 0.10, (y0 + y1) / 2, 0.300, 0.024, 0.055, "box", 0.02)
    roof_vent(p, x0 + 0.26, (y0 + y1) / 2, 0.300, 0.024, 0.055, "box", 0.02)
    door(p, (x0, y1 - 0.12), (x0, y0 + 0.12), 0.130, 2)
    crate(p, x + 0.06, y - 0.24, x + 0.20, y - 0.15, DEEP, 0.110, "control", "roof", "b")


def washery(p):
    """Tall washery that stands over the sidings, so that wagons are loaded below it."""
    L, (x0, y0, x1, y1), foot = p.level, WASHERY, 0.150
    m, mid, top = x0 + 0.27, 0.480, 0.640
    if L == 2:
        crate(p, x0 + 0.04, y0 + 0.04, x1 - 0.04, y1 - 0.04, DEEP, foot, dark(p))
    else:
        for x in (x0 + 0.014, m, x1 - 0.014)[::1 + L]:
            for y in (y0 + 0.014, -0.38, y1 - 0.014)[::1 + L]:
                crate(p, x - 0.013, y - 0.013, x + 0.013, y + 0.013, -0.05, foot, "concrete")
    block(p, x0, y0, m, y1, foot, top, "cladwin", 3, under=L < 2)
    barn(p, corner_ring(m, y0, x1, y1, 1), mid, mid + 0.075, "cladwin", z0=foot, storeys=2, skip="2")
    if L < 2:
        p.quad([(m, y1, foot), (x1, y1, foot), (x1, y0, foot), (m, y0, foot)], "steel", 0.3)
    if L:
        return
    for x in (m + 0.09, x1 - 0.09):  # chutes over both tracks
        for y in RAILS:
            lathe(p, x, y, [(0.018, foot - 0.045), (0.040, foot)], 4, "steel", 0.1, turn=math.pi / 4)
    crate(p, x0 + 0.05, y0 + 0.12, m - 0.05, y1 - 0.12, top, top + 0.055, ("louvre", 0.2, 0), "roof")
    roof_vent(p, m + 0.155, y0 + 0.13, mid + 0.075, 0.022, 0.06, "cowl", 0.02)
    roof_vent(p, m + 0.155, y1 - 0.13, mid + 0.075, 0.022, 0.06, "cowl", 0.02)
    deck(p, x0 - 0.045, y0 + 0.06, x0, y1 - 0.06, 0.320, "fbl", 3)
    stairs(p, (x0 - 0.024, y1 + 0.20, -0.005), (x0 - 0.024, y1 - 0.05, 0.316))


def belts(p):
    """Raw coal up to the washery, waste to the tip, small coal to the heap."""
    x0, y0, x1, y1 = WASHERY
    belt(p, (SHAFT[0] + 0.22, SHAFT[1], 0.110), (x0 + 0.12, y1 - 0.01, 0.540), 0.054, 0.050, (0.38, 0.70))
    belt(p, (x1 - 0.14, y1 - 0.01, 0.300), (TIP[0], TIP[1] - 0.09, TIP[4] + 0.015), 0.048, 0.044, (0.30, 0.55))
    belt(p, (x1 - 0.12, y0 + 0.01, 0.220), (HEAP[0] - 0.02, HEAP[1] + 0.03, 0.255), 0.048, 0.044, (0.35, 0.62))


def heaps(p):
    tip(p, *TIP, seed=4, sides=(13, 9, 5))
    heap(p, *HEAP, 0.34, 0.29, 0.225, "coal", 11, seed=6)
    pond(p, -0.93, -0.92, 0.42, 0.36, 0.080, sides=(12, 8, 5))


def sidings(p):
    if p.level < 2:
        for y in RAILS:
            track(p, (-1.36, y), (1.36, y), 0.088, stop=False)
    for x, y in ((0.18, 0), (0.41, 0), (0.64, 0), (0.87, 0), (1.10, 0), (-0.52, 1), (-0.75, 1), (-0.98, 1), (0.30, 1))[::1 + 4 * (p.level == 2)]:
        hopper(p, x, RAILS[y], 90, 0 if (x * 100) % 3 else 1)
    if p.level < 2:
        shunter(p, -0.12, RAILS[0])


def boilers(p):
    """Boiler house with its chimney at the back."""
    L, (x, y, top) = p.level, CHIMNEY
    flue(p, x, y, top, 0.062, 0.040)
    barn(p, corner_ring(x + 0.10, y - 0.17, x + 0.48, y + 0.13), 0.170, 0.240, "control")
    if L < 2:
        crate(p, x, y - 0.03, x + 0.10, y + 0.03, DEEP, 0.075, "control", "concrete", "rl")
        heap(p, x + 0.60, y - 0.02, 0.10, 0.12, 0.080, "coal", 7, seed=2)
    if L == 0:
        roof_vent(p, x + 0.22, y - 0.02, 0.240, 0.024, 0.06, "cowl", 0.02)
        roof_vent(p, x + 0.36, y - 0.02, 0.240, 0.024, 0.06, "cowl", 0.02)
        door(p, (x + 0.24, y - 0.17), (x + 0.34, y - 0.17), 0.110, 2)


def baths(p):
    """Pithead baths and offices in front, with a yard for vehicles."""
    x0, y0, x1, y1 = -0.40, -1.14, 0.30, -0.95
    block(p, x0, y0, x1, y1, None, 0.160, "control", 2)
    if p.level == 2:
        return
    block(p, x0 + 0.24, y0 - 0.06, x0 + 0.40, y0 + 0.01, None, 0.205, "tower", 1)
    road(p, ((-1.36, -0.64), (-0.44, -0.64), (0.20, -0.74), (0.52, -0.82), (0.52, -1.36))[:5 - p.level], 0.115)
    lorry(p, 0.02, -0.71, 80, 3, 0.19)
    if p.level == 0:
        lorry(p, -0.80, -0.60, 90, 0, 0.19)
    for x in (-0.30, -0.22, 0.08)[:3 - 3 * p.level]:
        pickup(p, x, -0.86, 0)
    door(p, (x0 + 0.27, y0 - 0.06), (x0 + 0.37, y0 - 0.06), 0.080, 6)
    for x, y, turn in ((-0.50, -0.54, 0), (0.86, -0.54, 0), (-0.62, 0.02, 90), (0.40, -0.90, 60)):
        mast(p, x, y, 0.250, turn)
    if p.level == 0:
        wire(p, ((0.60, -1.30), (1.32, -1.30), (1.32, -0.55)), 0.040)
        roof_vent(p, x0 + 0.12, -1.045, 0.162, 0.02, 0.04, "fan", 0)
        roof_vent(p, x1 - 0.12, -1.045, 0.162, 0.02, 0.04, "box", 0)


def trees(p):
    for x, y, size in ((-1.28, -0.24, 0.075), (-1.16, -0.10, 0.060), (-1.30, 0.78, 0.080), (-1.14, 0.96, 0.066), (-1.26, 1.14, 0.075),
                       (0.18, 1.22, 0.070), (0.02, 1.10, 0.060), (-0.52, -1.27, 0.060), (0.42, -1.28, 0.055), (0.12, 0.62, 0.06))[::1 + p.level]:
        tree(p, x, y, size)


def build(sheet, level):
    """Deep coal mine: headgear and winding house, washery over the sidings, waste tip, stock heap, lagoon, boilers and baths."""
    p = Part(sheet, level)
    for piece in (shaft, washery, belts, heaps, sidings, boilers, baths, trees):
        piece(p)
    return p.done(), {"locator_chimney": CHIMNEY}
