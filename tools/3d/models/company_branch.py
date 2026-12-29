"""The model company_branch, built by tools/3d/civic.py, which also paints its texture."""
from civic import *

X0, X1, Y0, Y1 = -0.80, -0.06, 0.26, 0.48  # the office block
FOOT, STEP, FLOORS = 0.105, 0.072, 7
TOP = FOOT + STEP * FLOORS
PALE = "concrete"


def office(p):
    """Seven storeys on columns behind a deep concrete grid that keeps the sun out."""
    L, d = p.level, 0.042
    if L == 2:
        for k in range(FLOORS + 1):  # the glass of the strip without its coloured panels, which shout from afar
            z0, z1 = (TOP * f / (FLOORS + 1) for f in (k, k + 1))
            p.quad([(X0, Y0 - d, z0), (X1, Y0 - d, z0), (X1, Y0 - d, z1), (X0, Y0 - d, z1)], "breaker", 5 / 8, (k * 5 % 8) / 8, (0.0, 0.68))
        p.storeys((X1, Y1), (X0, Y1), 0.0, TOP, "back", FLOORS + 1, group=1)
        for k in range(1, FLOORS + 1):  # the shelves of the sunbreaker, as pale bands
            z = TOP * k / (FLOORS + 1)
            upright(p, (X0, Y0 - d - 0.006), (X1, Y0 - d - 0.006), z - 0.012, z + 0.012, tone("stone"))
        for k in range(6):
            x = X0 + (X1 - X0) * k / 5
            crate(p, x - 0.008, Y0 - d - 0.014, x + 0.008, Y0 - d, 0.0, TOP + 0.02, tone("white"), tone("white"), "b")
        upright(p, (X1, Y0 - d), (X1, Y1), 0, TOP, PALE)
        upright(p, (X0, Y1), (X0, Y0 - d), 0, TOP, "brick")
        return skinned(p, [(X0, Y0 - d, TOP), (X1, Y0 - d, TOP), (X1, Y1, TOP), (X0, Y1, TOP)], "roof")
    p.storeys((X0, Y0), (X1, Y0), FOOT, TOP, "breaker", FLOORS)
    p.storeys((X1, Y1), (X0, Y1), FOOT, TOP, "back", FLOORS)
    for a, b in (((X0, Y1), (X0, Y0)), ((X1, Y0), (X1, Y1))):  # blank ends, brick panel in a concrete frame
        for k in range(3 if L == 0 else 1):
            n = 3 if L == 0 else 1
            upright(p, a, b, FOOT + (TOP - FOOT) * k / n, FOOT + (TOP - FOOT) * (k + 1) / n, "brick")
    p.lid([(X0, Y0 - d), (X1, Y0 - d), (X1, Y1), (X0, Y1)], FOOT, PALE, down=True)
    # The grid: one shelf a storey, uprights across them.
    n = 10 if L == 0 else 5
    for k in range(FLOORS + 1) if L == 0 else (0, 2, 4, 6, 7):
        z = FOOT + STEP * k
        slab(p, X0 - 0.012, Y0 - d, X1 + 0.012, Y0, z - 0.006, z + 0.006, tone("stone"), tone("white"), L == 0)
    for k in range(n + 1):
        x = X0 + (X1 - X0) * k / n
        crate(p, x - 0.006, Y0 - d - 0.004, x + 0.006, Y0, FOOT - 0.006, TOP + 0.030, tone("white"), tone("white"), "b")
    for x, s in ((X0, -1), (X1, 1)):
        for y in (Y0, Y1):
            u, v = sorted((x, x + 0.018 * s))
            crate(p, u, y - 0.015, v, y + 0.015, 0.0, TOP + 0.034, tone("stone"), tone("white"))
    flat_roof(p, X0 - 0.012, Y0 - 0.006, X1 + 0.012, Y1 + 0.010, TOP, PALE, 0.028)
    # Lobby set back behind columns.
    p.box(X0 + 0.05, Y0 + 0.035, X1 - 0.02, Y1 - 0.03, -0.02, FOOT, "lobby")
    m = 6 if L == 0 else 3
    for k in range(m):
        x = X0 + 0.02 + (X1 - X0 - 0.04) * k / (m - 1)
        for y in (Y0 - 0.02, Y1 - 0.012):
            bar(p, (x, y, 0), (x, y, FOOT), 0.020, tone("stone"), (5, 3)[L], 0.026)
    # Roof: canopy on splayed posts over a terrace, plant.
    z = TOP + 0.003
    if L == 0:
        w = 5
        for k in range(w):  # a waving slab
            a, b = (X0 + 0.05 + 0.32 * f / w for f in (k, k + 1))
            za, zb = (z + 0.075 + 0.016 * math.sin(f / w * 2 * math.pi) for f in (k, k + 1))
            for s in (0, 1):
                q = [(a, Y0 + 0.02, za), (b, Y0 + 0.02, zb), (b, Y1 - 0.03, zb), (a, Y1 - 0.03, za)]
                q = [(u, v, h + 0.010 * s) for u, v, h in (q if s else q[::-1])]
                skinned(p, q, tone("white"))
            for y, turn in ((Y0 + 0.02, 1), (Y1 - 0.03, -1)):
                q = [(a, y, za), (b, y, zb), (b, y, zb + 0.010), (a, y, za + 0.010)]
                skinned(p, q if turn == 1 else [q[1], q[0], q[3], q[2]], tone("cream"))
        for x in (X0 + 0.10, X0 + 0.21, X0 + 0.32):
            for y in (Y0 + 0.05, Y1 - 0.06):
                bar(p, (x, y, z), (x, y, z + 0.085), 0.007, tone("grey"))
        for k in range(3):
            crate(p, X0 + 0.09 + 0.09 * k, Y0 + 0.08, X0 + 0.13 + 0.09 * k, Y0 + 0.12, z, z + 0.018, tone("orange"), tone("orange"))
    else:
        slab(p, X0 + 0.05, Y0 + 0.02, X0 + 0.37, Y1 - 0.03, z + 0.070, z + 0.085, tone("cream"), tone("white"), False)
        crate(p, X0 + 0.08, Y0 + 0.05, X0 + 0.34, Y1 - 0.06, z, z + 0.070, "lobby")
    for k in range(3):
        fan(p, -0.36 + 0.075 * k, 0.33, z, 0.055, 0.040, k)
    crate(p, -0.39, 0.385, -0.17, 0.445, z, z + 0.048, ("machines", 4 / 16, 8 / 16), tone("silver"))


def stairs(p):
    """Rounded stair tower of brick with a ribbon of glass, taller than the block, an aerial mast on top."""
    L, x, y, r, top = p.level, 0.005, 0.37, 0.085, TOP + 0.13
    n = (14, 8, 5)[L]
    k_ = (4, 2, 1)[L]
    for k in range(k_):
        lathe(p, x, y, [(r, -0.03 + (top + 0.03) * k / k_), (r, -0.03 + (top + 0.03) * (k + 1) / k_)], n, "brick", 0.6)
    if L == 2:
        lathe(p, x, y, [(r, top), (0, top + 0.01)], n, PALE, 0.3)
        return bar(p, (x, y, top), (x, y, top + 0.30), 0.020, tone("red"), 3, 0.010)
    lathe(p, x, y, [(r + 0.012, top - 0.004), (r + 0.012, top + 0.024), (0, top + 0.026)], n, PALE, 0.5)
    lathe(p, x, y, [(0, top - 0.004), (r + 0.012, top - 0.004)], n, PALE, 0.2) if L == 0 else None
    for a in (-2.2, -0.9):  # glazed slots
        c, s = math.cos(a), math.sin(a)
        for k in range(5 if L == 0 else 3):
            m = 5 if L == 0 else 3
            z0, z1 = (0.05 + (top - 0.10) * f / m for f in (k, k + 1))
            u, v = x + c * (r + 0.004), y + s * (r + 0.004)
            upright(p, (u + s * 0.017, v - c * 0.017), (u - s * 0.017, v + c * 0.017), z0, z1 - 0.012, ("hall", 1 / 16, k / 16))
    for k in range(3 if L == 0 else 1):  # lattice mast
        m = 3 if L == 0 else 1
        w = 0.030 - 0.007 * k
        for i in range(3 if L == 0 else 1):
            a, b = 2 * math.pi * i / 3, 2 * math.pi * (i + 1) / 3
            z0, z1 = top + 0.24 * k / m, top + 0.24 * (k + 1) / m
            if L:
                bar(p, (x, y, z0), (x, y, z1), 0.022, tone("red"), 3, 0.012)
                break
            f, g = (x + w * math.cos(a), y + w * math.sin(a)), (x + w * 0.8 * math.cos(a), y + w * 0.8 * math.sin(a))
            h = (x + w * 0.8 * math.cos(b), y + w * 0.8 * math.sin(b))
            bar(p, (*f, z0), (*g, z1), 0.007, tone("white" if k % 2 else "red"))
            bar(p, (*f, z0), (*h, z1), 0.004, tone("white" if k % 2 else "red"))
    bar(p, (x, y, top + 0.22), (x, y, top + 0.35), 0.008, tone("white"), 3, 0.004)
    dish(p, x + 0.045, y - 0.035, top + 0.025, 0.034, -1.0, 0.4)


def warehouse(p):
    """Store with three barrel roofs, doors to the service yard."""
    L, x0, x1, y0, y1, z = p.level, 0.22, 0.89, 0.18, 0.86, 0.165
    for k in range(3):
        a, b = x0 + (x1 - x0) * k / 3, x0 + (x1 - x0) * (k + 1) / 3
        vault(p, a, y0, b, y1, z, 0.080, "shell", "hall", 0.014)
        if L < 2:
            m = (a + b) / 2
            c = 0.030
            for s in (-1, 1):  # roof light along the ridge
                q = [(m + s * c, y0 + 0.06), (m + s * c, y1 - 0.06)][::s]
                skinned(p, [(*q[0], z + 0.074), (*q[1], z + 0.074), (m, q[1][1], z + 0.094), (m, q[0][1], z + 0.094)], ("canopy", 18 / 32, 0))
            if L == 0:
                for y, w in ((y0 + 0.06, 1), (y1 - 0.06, -1)):
                    p.face([(m - c * w, y, z + 0.070), (m + c * w, y, z + 0.070), (m, y, z + 0.094)], [p.sheet.uv("canopy", *q) for q in ((0, 1), (0.05, 1), (0.02, 0))])
    p.box(x0, y0, x1, y1, -0.03, z, "clad")
    if L == 2:
        return
    for k in range(5):
        a = x0 + 0.030 + 0.125 * k
        upright(p, (a, y0 - 0.005), (a + 0.105, y0 - 0.005), 0.0, 0.100, cell("doors", (1, 6, 1, 5, 1)[k], 8))
    slab(p, x0 - 0.005, y0 - 0.075, x1 + 0.005, y0, 0.108, 0.120, tone("white"), "canopy", L == 0)
    if L == 0:
        for k in range(4):
            bar(p, (x0 + 0.02 + 0.21 * k, y0 - 0.065, 0), (x0 + 0.02 + 0.21 * k, y0 - 0.065, 0.109), 0.008, tone("white"))
        for y in (0.36, 0.52, 0.68):
            fan(p, x1 + 0.024, y, 0.012, 0.045, 0.050, 4)


def canteen(p):
    """Round staff canteen below a folded, star-shaped roof."""
    L, x, y, r = p.level, -0.62, -0.17, 0.150
    n = (16, 10, 6)[L]
    lathe(p, x, y, [(r * 0.86, -0.03), (r * 0.86, 0.086)], n, "lobby", 1)
    if L == 2:
        return lathe(p, x, y, [(r, 0.080), (r * 0.2, 0.140)], n, "shell", 1, cap="canopy")
    ring = []
    for k in range(n * 2 if L == 0 else n):
        m = n * 2 if L == 0 else n
        a, up = 2 * math.pi * k / m, k % 2
        ring.append((x + r * (1.10 if up else 0.96) * math.cos(a), y + r * (1.10 if up else 0.96) * math.sin(a), 0.112 if up else 0.076))
    m = len(ring)
    for k in range(m):
        a, b = ring[k], ring[(k + 1) % m]
        ca, cb = (((q[0] - x) * 0.22 + x, (q[1] - y) * 0.22 + y, 0.142) for q in (a, b))
        skinned(p, [a, b, cb, ca], ("shell", 1 / 16, k / 16))
        if L == 0:
            skinned(p, [(b[0], b[1], b[2] - 0.001), (a[0], a[1], a[2] - 0.001), (x + (a[0] - x) * 0.8, y + (a[1] - y) * 0.8, 0.084), (x + (b[0] - x) * 0.8, y + (b[1] - y) * 0.8, 0.084)], tone("stone"))
    lathe(p, x, y, [(r * 0.22, 0.138), (r * 0.22, 0.160), (0, 0.178)], (8, 6)[L], "canopy", 0.5)
    if L == 0:  # terrace with parasols
        for k, (u, v) in enumerate(((-0.40, -0.09), (-0.36, -0.20), (-0.41, -0.30), (-0.82, -0.32), (-0.50, -0.36))):
            bar(p, (u, v, 0), (u, v, 0.052), 0.004, tone("white"))
            lathe(p, u, v, [(0.034, 0.044), (0, 0.060)], 6, *tone(("orange", "white", "teal")[k % 3])[:3], rows=(0.3, 0.7))
            lathe(p, u, v, [(0, 0.059), (0.034, 0.043)], 6, *tone("stone")[:3], rows=(0.3, 0.7))


def yard(p):
    L = p.level
    if L == 2:
        return
    for k, (load, cab) in enumerate(((0, 0), (0, 3), (1, 1), (0, 0))):  # vans before the store
        lorry(p, 0.30 + 0.125 * k, 0.045 - 0.01 * (k % 2), 0, load, cab, 0.115, high=0.062)
    for k in range(3):
        lorry(p, 0.84, -0.12 - 0.075 * k, 90, 0, (1, 0, 3)[k], 0.115, high=0.062)
    lorry(p, 0.42, -0.25, 90, 1, 0, 0.18, high=0.076)
    for j, (y, turn) in enumerate(((-0.515, 0), (-0.785, 180))):
        for k in range(j * L, 17, 1 + L):
            if (k * 7 + j * 3) % 5 > (0 if L == 0 else -1):
                motor(p, 0.06 + 0.0515 * k, y, (k * 9 + j * 4) % 28, 180 - turn, MID)
    for k, (x, y, s) in enumerate(((-0.84, -0.80, 0.06), (-0.70, -0.70, 0.052), (-0.50, -0.82, 0.058), (-0.36, -0.68, 0.05), (-0.22, -0.82, 0.055), (-0.84, -0.52, 0.055),
                                   (-0.56, -0.56, 0.046), (-0.13, -0.60, 0.05), (-0.84, 0.10, 0.05), (-0.84, 0.66, 0.06), (-0.66, 0.74, 0.055), (-0.44, 0.68, 0.06), (-0.22, 0.76, 0.055))):
        if L == 0 or k % 2 == 0:
            tree(p, x, y, s)
    hedge(p, 0.02, -0.900, 0.92, -0.872)
    wire(p, [(0.175, 0.16), (0.175, 0.90), (0.915, 0.90), (0.915, -0.34)], 0.045, 0.75)
    gatehouse(p, 0.165, -0.36, 0, 0.14, "marble")
    for k in range(4):
        x = -0.60 + 0.055 * k
        bar(p, (x, -0.47, 0), (x, -0.47, 0.20), 0.008, tone("white"), 3, 0.005)
    if L:
        return
    crate(p, -0.40, 0.105, -0.20, 0.215, 0.082, 0.094, PALE, "roof", under=PALE)
    for x in (-0.385, -0.215):
        bar(p, (x, 0.12, 0), (x, 0.12, 0.083), 0.012, tone("orange"), 4)
    for q in ((-0.02, -0.40), (0.04, -0.65), (0.50, -0.65), (0.90, -0.65), (-0.48, 0.12), (0.55, -0.32)):
        lamp(p, *q, 0.13)
    for k in range(5):
        stock(p, 0.60 + 0.055 * k, -0.34, (0, 5, 13, 9, 1)[k], wide=0.05)
    crate(p, -0.44, -0.62, -0.26, -0.56, 0, 0.022, "marble", ("flowers", 0.2, 0.1))
    crate(p, 0.60, -0.29, 0.75, -0.275, 0, 0.055, "brick", "concrete")


def build(sheet, level):
    p = Part(sheet, level)
    plot(p)
    floor(p, -0.90, -0.90, -0.05, -0.45, "grass", MID)
    if level < 2:
        floor(p, -0.90, 0.52, 0.12, 0.90, "grass", MID)
        floor(p, -0.48, -0.42, -0.08, 0.20, "plaza", MID, step=0.12)
    floor(p, 0.00, -0.86, 0.92, -0.72, "asphalt", MID, (0.5, 0.04), 0.16)
    floor(p, 0.00, -0.58, 0.92, -0.44, "asphalt", MID, (0.04, 0.5), 0.15)
    floor(p, 0.00, -0.72, 0.92, -0.58, "asphalt", MID, (0.52, 0.98), 0.14)
    floor(p, 0.20, -0.42, 0.92, 0.18, "concrete", MID, (0.1, 0.9), 0.2)
    office(p)
    stairs(p)
    warehouse(p)
    canteen(p)
    yard(p)
    return p.done(42)
