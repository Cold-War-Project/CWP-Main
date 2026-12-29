"""The model mine_centre, built by tools/3d/extraction.py, which also paints its texture."""
from extraction import *

CHIMNEY = (-0.98, 1.00, 1.24)
TOWER = (-0.62, 0.06, -0.34, 0.32)
PLANT = (0.22, 0.02, 1.04, 0.52)
RAILS = (-0.44, -0.32)
BUNKER = (0.34, -0.51, 0.90, -0.25)
STOCK = (0.94, -0.94)


def winding_tower(p):
    """Concrete tower with the winders in its head, the shaft hall at its foot."""
    L, (x0, y0, x1, y1) = p.level, TOWER
    neck, top = 0.920, 1.200
    d = 0.045
    o = corner_ring(x0, y0, x1, y1)
    foot = plinth(p, o, 0.03)
    n = (6, 4, 1)[L]
    for i in range(4):
        p.side(o[i], o[(i + 1) % 4], foot, neck, "tower", n)
    if L < 2:  # pilasters
        for x in (x0, x1):
            for y in (y0, y1):
                crate(p, x - 0.012, y - 0.012, x + 0.012, y + 0.012, 0.0, neck, "concrete")
        if L == 0:
            crate(p, (x0 + x1) / 2 - 0.012, y0 - 0.012, (x0 + x1) / 2 + 0.012, y0, 0.0, neck, "concrete", None, "b")
    a, b, c, e = x0 - d, y0 - d, x1 + d, y1 + d
    if L < 2:
        block(p, a, b, c, e, neck, top - 0.05, "cladwin", 2, edge=0.026, under=True)
        crate(p, x0 + 0.03, y0 + 0.05, x1 - 0.05, y1 - 0.05, top - 0.05, top + 0.02, "clad", "roof")
        crate(p, x1 - 0.040, y1 - 0.09, x1, y1 - 0.02, top - 0.05, top + 0.05, ("louvre", 0.05, 0), "roof")
    else:
        crate(p, a, b, c, e, neck, top - 0.03, ("cladwin", 2 / 8, 0), "roof", under="steel")
    barn(p, corner_ring(x0 - 0.12, y0 - 0.10, x1 + 0.22, y1 + 0.10), 0.200, 0.275, "clad", "cladwin")
    if L:
        return
    rail(p, (a + 0.01, b + 0.01, top - 0.024), (c - 0.01, b + 0.01, top - 0.024), 5, 0.034)
    rod(p, (x0 + 0.05, y1 - 0.06, top), (x0 + 0.05, y1 - 0.06, top + 0.14), 0.010, "signal")
    ladder(p, (x1 + 0.018, y0 + 0.06, 0.24), (x1 + 0.018, y0 + 0.06, neck), 0, 0.022, 0.09)
    door(p, (x0 - 0.02, y0 - 0.10), (x0 + 0.12, y0 - 0.10), 0.140, 1)
    door(p, (x0 + 0.22, y0 - 0.10), (x0 + 0.34, y0 - 0.10), 0.130, 2)


def second_shaft(p):
    """Older steel headgear that serves the ventilation shaft."""
    x, y = -0.98, 0.20
    headframe(p, x, y, 180, 0.620, 0.078, 0.050, 0.076, 0.26, (0.36, 0.180), 3)
    barn(p, corner_ring(x - 0.15, y - 0.12, x + 0.15, y + 0.12), 0.140, 0.195, "clad")
    barn(p, corner_ring(x - 0.15, y + 0.34, x + 0.17, y + 0.58), 0.160, 0.235, "control")
    if p.level == 0:
        door(p, (x - 0.15, y + 0.52), (x - 0.15, y + 0.40), 0.110, 7)
        door(p, (x - 0.06, y - 0.12), (x + 0.06, y - 0.12), 0.110, 1)
        lathe(p, x - 0.25, y + 0.02, [(0.052, DEEP), (0.052, 0.100), (0.034, 0.170), (0.044, 0.230)], 9, "concrete", 0.4, cap="coal")  # fan


def preparation(p):
    """Preparation plant: two tall blocks and a lower one, thickeners behind."""
    L, (x0, y0, x1, y1) = p.level, PLANT
    m, k = x0 + 0.34, x0 + 0.60
    block(p, x0, y0, m, y1, None, 0.720, "cladwin", 5)
    block(p, m, y0 + 0.05, k, y1 - 0.02, None, 0.560, "clad", 3)
    barn(p, corner_ring(k, y0, x1, y1, 1), 0.360, 0.450, "cladwin", storeys=3)
    if L == 2:
        return disc(p, 0.86, 0.82, 0.085, 0.215, 6, 7)
    crate(p, x0 + 0.06, y0 + 0.08, x0 + 0.24, y1 - 0.12, 0.718, 0.790, "clad", "roof")
    for x, y, r in ((0.40, 0.84, 0.185), (0.86, 0.82, 0.215)):
        thickener(p, x, y, r, 0.085, 70 if x < 0.5 else 200, 6)
    if L:
        return
    for q in (y0 + 0.13, y0 + 0.30):
        roof_vent(p, k + 0.11, q, 0.450, 0.026, 0.065, "cowl", 0.02)
    for x in (m + 0.07, m + 0.18):
        crate(p, x - 0.04, y0 + 0.14, x + 0.04, y0 + 0.24, 0.560, 0.600, cell("machines", 5, 16), cell("machines", 1, 16))
        lathe(p, x, y1 - 0.10, [(0.022, 0.560), (0.022, 0.680)], 7, "column", 0.1, cap="coal")
    door(p, (x0 + 0.06, y0), (x0 + 0.18, y0), 0.130, 2, 0.02)
    door(p, (k + 0.05, y0), (k + 0.17, y0), 0.130, 0, 0.02)
    for i, z in enumerate((0.14, 0.29, 0.44)):  # stairs on the left end
        u, v = (y0 + 0.10, y1 - 0.14) if i % 2 == 0 else (y1 - 0.14, y0 + 0.10)
        stairs(p, (x0 - 0.028, u, z - 0.145 if i else -0.005), (x0 - 0.028, v, z - 0.005))
        deck(p, x0 - 0.048, v - 0.03 if i % 2 else v, x0, v if i % 2 else v + 0.05, z, "l", 2)
    pipe(p, ((0.52, y1, 0.110), (0.46, 0.70, 0.110)), 0.014, 5, "tank", WHITE)


def bunker(p):
    """Loading bunker: concrete silos on a portal over both sidings, a train below."""
    L, (x0, y0, x1, y1) = p.level, BUNKER
    foot, high, r = 0.145, 0.470, 0.092
    if L < 2:
        for x in (x0 + 0.015, (x0 + x1) / 2, x1 - 0.015)[::1 + L]:
            for y in (y0 + 0.012, y1 - 0.012):
                crate(p, x - 0.016, y - 0.013, x + 0.016, y + 0.013, -0.05, foot, "concrete")
        crate(p, x0 - 0.01, y0 - 0.01, x1 + 0.01, y1 + 0.01, foot - 0.004, foot + 0.030, "concrete", "concrete", under="steel")
        for k in range(3):
            lathe(p, x0 + 0.093 + 0.187 * k, (y0 + y1) / 2, [(r, foot + 0.028), (r, high)], (12, 8)[L], "concrete", 1.0, 0.2 * k)
    else:
        crate(p, x0, y0, x1, y1, DEEP, high, "tower")
    o = corner_ring(x0 - 0.01, y0 + 0.02, x1 + 0.01, y1 - 0.02)
    barn(p, o, high + 0.085, high + 0.135, "cladwin", z0=high)
    if L < 2:
        p.quad([(*q, high) for q in o[::-1]], "steel", 0.3)
        for y in RAILS:
            track(p, (-1.38, y), (1.38, y), 0.088, stop=False)
    wagons = [(-0.52 - 0.225 * k, 0) for k in range(4)] + [(0.02 + 0.225 * k, 1) for k in range(6)] + [(0.38, 0), (0.61, 0)]
    for k, (x, n) in enumerate(wagons):
        hopper(p, x, RAILS[n], 90, 1 if k in (2, 7) else 0)
    if L < 2:
        shunter(p, -0.24, RAILS[1])
    if L == 0:
        shunter(p, -0.28, RAILS[0])
        ladder(p, (x0 - 0.024, y1 - 0.04, 0.0), (x0 - 0.024, y1 - 0.04, high + 0.03), 180, 0.022, 0.05)


def bridges(p):
    """Conveyor bridges between shaft, plant, bunker and stock heap."""
    x0, y0, x1, y1 = PLANT
    belt(p, (TOWER[2] + 0.18, 0.20, 0.140), (x0 + 0.02, 0.30, 0.600), 0.062, 0.056, (0.35, 0.70))
    belt(p, (x1 - 0.12, y0 + 0.01, 0.270), (BUNKER[2] - 0.10, BUNKER[3] - 0.03, 0.495), 0.056, 0.050, ())
    belt(p, (BUNKER[2] - 0.05, BUNKER[1] + 0.04, 0.480), (STOCK[0] + 0.01, STOCK[1] + 0.02, 0.300), 0.052, 0.048, (0.5, 0.8))
    heap(p, *STOCK, 0.36, 0.31, 0.270, "coal", 12, seed=6)
    heap(p, 0.42, -1.02, 0.24, 0.20, 0.150, "coal", 9, seed=8)
    if p.level == 0:  # small crawler loader at the heap
        crate(p, 0.60, -0.80, 0.70, -0.72, 0.004, 0.030, dark(p), "steel")
        crate(p, 0.615, -0.790, 0.665, -0.730, 0.030, 0.066, ("lorry", 0.026, 2 / 8 + 0.064, (0.04, 0.60)), MACHINE)
        beam(p, (0.68, -0.76, 0.030), (0.735, -0.76, 0.050), 0.060, 0.018, MACHINE, MACHINE, MACHINE, MACHINE)


def power_house(p):
    """Boiler house at the back with the tall chimney."""
    L, (x, y, top) = p.level, CHIMNEY
    flue(p, x, y, top, 0.074, 0.046)
    barn(p, corner_ring(x + 0.13, y - 0.17, x + 0.60, y + 0.17), 0.210, 0.300, "control", storeys=1)
    if L == 2:
        return
    block(p, x + 0.60, y - 0.13, x + 0.86, y + 0.15, None, 0.150, "control", 1)
    crate(p, x, y - 0.035, x + 0.13, y + 0.035, DEEP, 0.090, "control", "concrete", "rl")
    for k in range(3 if L < 2 else 0):
        roof_vent(p, x + 0.23 + 0.135 * k, y, 0.300, 0.026, 0.065, "cowl", 0.02)
    if L:
        return
    door(p, (x + 0.30, y - 0.17), (x + 0.42, y - 0.17), 0.130, 2)
    for k in range(3):  # transformers
        q = x + 0.65 + 0.08 * k
        crate(p, q, y - 0.26, q + 0.05, y - 0.20, 0.0, 0.055, ("louvre", 0.05, 0.005), "steel")
        rod(p, (q + 0.025, y - 0.23, 0.05), (q + 0.025, y - 0.23, 0.085), 0.012, "tank")


def baths(p):
    """Pithead baths and offices in front: a long brick wing, a taller white block, the lamp room, cars."""
    L = p.level
    block(p, -1.24, -0.82, -0.44, -0.66, None, 0.170, "control", 2, edge=0.020)
    block(p, -1.24, -1.22, -1.06, -0.82, None, 0.170, "control", 2, edge=0.020)
    block(p, -0.44, -0.90, -0.26, -0.64, None, 0.320, "tower", 3, edge=0.022)
    if L == 2:
        return
    road(p, ((-1.38, -0.56), (-0.18, -0.56), (0.02, -0.72), (0.06, -1.00), (0.04, -1.38)), 0.120)
    road(p, ((0.06, -1.02), (-0.96, -1.06)), 0.120)
    lorry(p, 0.045, -0.88, 8, 3, 0.19)
    door(p, (-0.40, -0.90), (-0.30, -0.90), 0.090, 6, 0.01)
    for k, x in enumerate((-0.92, -0.85, -0.78, -0.64, -0.57, -0.43)):
        pickup(p, x, -0.94, 180 * (k % 2))
    if L:
        return
    lorry(p, -0.90, -0.555, 90, 0, 0.19)
    crate(p, -0.43, -0.955, -0.27, -0.90, 0.092, 0.102, "concrete", "concrete", "b", under="concrete")
    for x in (-0.42, -0.28):
        rod(p, (x, -0.948, -0.02), (x, -0.948, 0.094), 0.009, "concrete")
    pickup(p, -0.30, -1.075, 84)
    for x in (-1.05, -0.75):
        roof_vent(p, x, -0.74, 0.172, 0.022, 0.045, "box", 0)
    roof_vent(p, -1.15, -1.02, 0.172, 0.022, 0.05, "fan", 0)
    door(p, (-0.98, -0.82), (-0.90, -0.82), 0.080, 3)


def grounds(p):
    for x, y, turn in ((-0.14, -0.22, 0), (-0.70, -0.24, 0), (1.16, -0.22, 0), (0.18, -0.62, 40), (-0.16, -1.02, 0), (0.12, 0.62, 70)):
        mast(p, x, y, 0.300, turn)
    for x, y, size in ((-0.94, -1.20, 0.070), (-0.76, -1.24, 0.060), (-0.56, -1.20, 0.075), (-0.36, -1.25, 0.062), (-0.16, -1.22, 0.070), (-1.32, -0.68, 0.06),
                       (-1.30, 0.72, 0.075), (-1.28, 1.22, 0.080), (0.06, 1.24, 0.075), (0.24, 1.28, 0.060), (1.28, 0.62, 0.070), (1.26, 1.16, 0.080), (-0.20, 0.62, 0.065)):
        tree(p, x, y, size)
    if p.level == 0:
        wire(p, ((0.14, -1.33), (1.34, -1.33), (1.34, -0.56)), 0.040)
        wire(p, ((1.34, -0.20), (1.34, 0.50)), 0.040)
        wire(p, ((-1.34, -0.24), (-1.34, 0.60)), 0.040)


def build(sheet, level):
    """Centre of a mining region: winding tower, second shaft, preparation plant, rail bunker, power house, baths."""
    p = Part(sheet, level)
    for piece in (winding_tower, second_shaft, preparation, bunker, bridges, power_house, baths, grounds):
        piece(p)
    return p.done(), {"locator_chimney": CHIMNEY}
