"""The model mine_process, built by tools/3d/extraction.py, which also paints its texture."""
from extraction import *

MILL = (-1.02, -0.40, 0.60, 4)  # left side, front, width, number of steps
STEP, CLIMB, TALL = 0.255, 0.105, 0.200  # depth of a step, rise from one to the next, height of its front wall
SHAFT = (-0.02, 1.02)
THICKENERS = ((0.36, -0.42, 0.29, 35), (0.98, -0.58, 0.25, 160), (0.44, -1.03, 0.22, 200))
LAGOON = (0.80, 0.48, 0.56, 0.52)


def hill(p):
    """The slope the mill is built on. The game lays the model on the terrain, so it brings its own."""
    L, (x, y, wide, n) = p.level, MILL
    deep = n * STEP
    x0, x1, foot, top, back = x - 0.07, x + wide + 0.07, y - 0.02, y + deep + 0.12, y + deep + 0.40
    high = CLIMB * n + 0.02
    rows = [(foot, EDGE), (y + deep * 0.5, high * 0.5), (top, high)] if L < 2 else [(foot, EDGE), (top, high)]
    for (ya, za), (yb, zb) in zip(rows, rows[1:]):
        skinned(p, [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], ("slope", 0.2, ya, (0.0, 0.5)))
        for s, q in ((-1, x0), (1, x1)):
            a, b, c, d = (q + s * max(za, 0) * 0.68, ya, -0.06), (q + s * zb * 0.68, yb, -0.06), (q, yb, zb), (q, ya, za)
            skinned(p, [a, b, c, d] if s > 0 else [b, a, d, c], ("slope", 0.12, ya * 0.3, (0.0, 1.0)))
    s = high * 0.68
    skinned(p, [(x1 + s * 0.6, back, -0.06), (x0 - s * 0.6, back, -0.06), (x0, top, high), (x1, top, high)], ("slope", 0.2, 0.3, (0.0, 1.0)))
    for q, w in ((x1, 1), (x0, -1)):
        corner = [(q + w * s, top, -0.06), (q + w * s * 0.6, back, -0.06), (q, top, high)][::w]
        p.face(corner, [p.sheet.uv("slope", *t) for t in ((0.1, 1.0), (0.2, 1.0), (0.15, 0.0))])


def mill(p):
    """Stepped mill: the ore enters at the top and falls from floor to floor."""
    L, (x, y, wide, n) = p.level, MILL
    x1 = x + wide
    steps = range(n) if L < 2 else (0, 2)
    for i in steps:
        ya, yb = y + STEP * i, y + STEP * (i + (1 if L < 2 else 2))
        base, front = CLIMB * i, CLIMB * i + TALL
        top = front + 0.070 * (1 if L < 2 else 2)
        low = DEEP if i == 0 else CLIMB * (i - 1) + TALL + 0.02
        wall = "cladwin" if i else "clad"
        if i == 0 and L < 2:
            plinth(p, [(x, ya), (x1, ya), (x1, yb), (x, yb)])
            low = 0.022
        p.side((x, ya), (x1, ya), low, front, wall)
        for a, b, za, zb in (((x1, ya), (x1, yb), front, top), ((x, yb), (x, ya), top, front)):
            foot = low if i == 0 else base - 0.10  # the first step stands on its plinth
            rep = p.fit("clad", STEP, TALL)
            t = (max(za, zb) - foot)
            p.face([(*a, foot), (*b, foot), (*b, zb), (*a, za)], [p.sheet.uv("clad", s, v) for s, v in ((0, 1), (rep, 1), (rep, 1 - (zb - foot) / t), (0, 1 - (za - foot) / t))])
        d = 0.012 if L == 0 else 0
        p.quad([(x - d, ya - d, front - d * 0.3), (x1 + d, ya - d, front - d * 0.3), (x1 + d, yb, top), (x - d, yb, top)], "roof", p.fit("roof", wide, 0.2), 0.21 * i)
        if L == 0:
            for q in (x + 0.13, x + 0.30, x + 0.47):
                if i % 2 == (q > x + 0.2):
                    roof_vent(p, q, ya + 0.12, front + 0.030, 0.022, 0.05, ("box", "cowl")[i % 2], 0.02)
    yb = y + STEP * n
    back = CLIMB * (n - 1) + TALL + 0.070
    p.side((x1, yb), (x, yb), CLIMB * n - 0.10, back, "clad")
    # Ore bin above the topmost floor.
    block(p, x + 0.16, yb - 0.15, x + 0.44, yb + 0.07, CLIMB * n - 0.12, 0.800, "clad", 2)
    if L < 2:
        door(p, (x + 0.08, y), (x + 0.22, y), 0.130, 2)
        door(p, (x + 0.36, y), (x + 0.46, y), 0.120, 0)
        for i in range(1, n):  # doors on the terraces
            door(p, (x1, y + STEP * i + 0.08), (x1, y + STEP * i + 0.16), CLIMB * i + 0.10, 3, CLIMB * i - 0.01)
    if L == 0:
        stairs(p, (x1 + 0.040, y + 0.03, 0.012), (x1 + 0.040, y + STEP * n, CLIMB * n + 0.024), 0.032)


def shaft(p):
    """Small headframe behind; a belt carries the ore to the bin on top of the mill."""
    L, (x, y) = p.level, SHAFT
    headframe(p, x, y, 90, 0.560, 0.066, 0.042, 0.062, 0.22, (0.36, 0.150), 2)
    barn(p, corner_ring(x - 0.13, y - 0.11, x + 0.13, y + 0.11), 0.130, 0.180, "clad")
    if L < 2:
        barn(p, corner_ring(x + 0.34, y - 0.09, x + 0.56, y + 0.09), 0.130, 0.185, "control")
    belt(p, (x - 0.12, y, 0.09), (MILL[0] + 0.43, MILL[1] + STEP * MILL[3] - 0.04, 0.700), 0.044, 0.042, (0.4,), 0.0)


def tanks(p):
    """Thickeners, two rows of leach tanks and the pipes between them."""
    L = p.level
    for x, y, r, turn in THICKENERS[:3 - L // 2]:
        thickener(p, x, y, r, 0.080, turn)
    xs, ys, r, h, n = (-0.94, -0.74, -0.54), (-0.86, -0.66), 0.088, 0.170, (10, 7, 5)[L]
    for i, x in enumerate(xs if L < 2 else xs[::2]):
        for y in ys[:2 - L // 2]:
            lathe(p, x, y, [(r, DEEP), (r, h)], n, ("tank", "column")[(i + (y > -0.7)) % 2], 0.5, x)
            disc(p, x, y, h, r, 4, n, 0.3)
    if L:
        return
    y = sum(ys) / 2
    beam(p, (xs[0] - 0.08, y, h), (xs[2] + 0.08, y, h), 0.036, 0.010, YELLOW, "steel", None, YELLOW)
    for v in (-0.016, 0.016):
        rail(p, (xs[0] - 0.08, y + v, h + 0.010), (xs[2] + 0.08, y + v, h + 0.010), 4)
    stairs(p, (xs[2] + 0.240, y, -0.005), (xs[2] + 0.075, y, h + 0.005))
    for x in xs:
        for y in ys:
            rod(p, (x, y, h), (x, y, h + 0.050), 0.026, "column")
    pipe_bridge(p, (-0.42, -0.24), (0.12, -0.30), 0.110, ((-0.014, 0.012, "pipe"), (0.014, 0.010, "tank")), 3, 0.052, drop=(0, 0.08))
    pipe(p, ((0.60, -0.24, 0.02), (0.72, -0.02, 0.02), (0.78, 0.02, 0.150)), 0.013, 5, "tank", WHITE)
    crate(p, 0.62, -0.20, 0.76, -0.10, DEEP, 0.075, "control", "roof")


def tailings(p):
    """Tailings pond behind its dam, the pale silt fallen dry round the edges."""
    x, y, rx, ry = LAGOON
    pond(p, x, y, rx, ry, 0.130, beach="sand", seed=11, sides=(15, 9, 6), level=0.62)
    if p.level == 0:
        beam(p, (x - 0.42, y - 0.08, 0.128), (x - 0.18, y - 0.02, 0.110), 0.030, 0.008, YELLOW, "steel", None, YELLOW)
        crate(p, x - 0.20, y - 0.045, x - 0.14, y + 0.015, 0.05, 0.125, "column", "steel")


def yard(p):
    """Stocks of concentrate, gatehouse, vehicles, fence."""
    L = p.level
    heap(p, -0.18, -0.78, 0.17, 0.15, 0.130, "sand", 9, seed=4)
    heap(p, -0.10, -1.08, 0.22, 0.18, 0.165, "sand", 10, seed=5)
    if L == 2:
        return
    barn(p, corner_ring(-0.80, -1.26, -0.42, -1.06), 0.120, 0.175, "clad")
    door(p, (-0.70, -1.26), (-0.58, -1.26), 0.095, 2)
    road(p, ((-1.36, -1.00), (-0.40, -0.99), (-0.30, -0.60), (-0.26, -0.50)), 0.110)
    lorry(p, -0.95, -1.01, 90, 1, 0.19)
    block(p, -1.30, -0.92, -1.17, -0.80, None, 0.075, "control", 1, edge=0.010)
    if L:
        return
    lorry(p, -0.36, -0.86, 170, 3, 0.19)
    pickup(p, -1.12, -0.86, 0)
    pickup(p, -0.32, -1.20, 180)
    crate(p, -1.225, -1.075, -1.210, -0.930, 0.060, 0.070, ("hazard", 0.3, 0), "hazard")
    crate(p, -1.232, -0.945, -1.206, -0.925, -0.03, 0.075, "steel", "steel")
    wire(p, ((-1.22, -1.08), (-1.22, -1.32), (0.72, -1.32), (1.32, -1.08), (1.32, -0.20)), 0.040)
    wire(p, ((-1.32, -0.76), (-1.32, 0.60)), 0.040)
    for x, y, turn in ((-0.30, -0.44, 30), (0.10, -0.86, 0), (0.70, -0.88, 90)):
        mast(p, x, y, 0.240, turn)


def stores(p):
    """Reagent store with its two silos between mill and pond, and the tailings pipe that passes it."""
    L = p.level
    if L == 2:
        return
    barn(p, corner_ring(-0.12, 0.18, 0.08, 0.48, 1), 0.120, 0.175, "control", "clad")
    door(p, (-0.07, 0.18), (0.03, 0.18), 0.095, 1)
    for k, y in enumerate((0.25, 0.39)):
        lathe(p, 0.145, y, [(0.040, DEEP), (0.040, 0.175), (0, 0.200)], (9, 6)[L], ("tank", "column")[k], 0.4, 0.3 * k)
    duct(p, cut(((-0.30, -0.10, 0.030), (0.16, -0.06, 0.030), (0.30, 0.30, 0.030), (0.33, 0.34, 0.120)), 0.35), 0.013, (4, 3)[L], "steel", 0.3)
    if L == 0:
        roof_vent(p, -0.02, 0.33, 0.175, 0.022, 0.05, "cowl", 0.02)


def trees(p):
    for x, y, size, fir in ((-1.27, 1.10, 0.060, 1), (-1.16, 1.24, 0.070, 1), (-0.98, 1.27, 0.055, 1), (0.30, 1.24, 0.060, 1), (0.52, 1.28, 0.070, 1),
                            (1.28, 1.10, 0.065, 1), (1.16, 1.24, 0.055, 1), (1.24, -1.24, 0.060, 0), (1.10, -1.16, 0.070, 0))[::1 + p.level]:
        tree(p, x, y, size, 0.0, fir)


def build(sheet, level):
    """Concentrator: mill in steps on a slope, headframe, thickeners, leach tanks, tailings pond, gatehouse."""
    p = Part(sheet, level)
    for piece in (hill, mill, shaft, tanks, tailings, yard, stores, trees):
        piece(p)
    return p.done(), None
