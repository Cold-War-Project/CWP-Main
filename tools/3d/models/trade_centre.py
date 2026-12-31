"""The model trade_centre, built by tools/3d/civic.py, which also paints its texture."""
from civic import *

HALL = (-0.30, 0.26, 0.56, 0.52)  # middle and half sizes of the shell
CROWN, FLARE = 0.30, 0.13  # height of the shell in the middle, and what its edges rise above that


# ---------------------------------------------------------------- the hall

def shell(u, v):
    """Height of the shell over u, v (-1..1): two barrels that cross, and whose arches rise towards the open."""
    a, b = max(abs(u), abs(v)), min(abs(u), abs(v))
    return 0.022 + (CROWN - 0.022) * (1 - b * b) * (1 + FLARE / CROWN * a ** 2.5)


def hall(p):
    """Exhibition hall: a groined concrete shell that stands on its four corners, glazed below its arches."""
    L, (x, y, w, h) = p.level, HALL
    n, rows = (12, 8, 4)[L], ((0.0, 0.45, 0.8, 1.0), (0.0, 0.6, 1.0), (0.0, 1.0))[L]
    thick, uv = 0.020, p.sheet.uv

    def sector(side, a, b):
        """Point at share a of the way out and b (-1..1) across, for the arch on one of four sides."""
        c, s = ((0, -1), (1, 0), (0, 1), (-1, 0))[side]
        u, v = (a * b, a * s) if c == 0 else (a * c, a * b)
        if side in (2, 3):  # so that b grows anticlockwise on every side
            u, v = (-u, v) if c == 0 else (u, -v)
        return u, v

    # The glass stands back from the edge. Its head follows the roof as drawn, which at the feet is lower than shell():
    # else it would stick out there. Seen from afar the glass is flush, as nothing closes the eaves from below.
    back = 0.88 if L < 2 else 1.0

    def head(side, b):
        u, v = sector(side, back, b)
        below = [shell(*sector(side, a, b)) for a in rows]
        return x + w * u, y + h * v, min(shell(u, v), float(np.interp(back, rows, below)))

    for side in range(4):
        for k in range(n):
            b0, b1 = 2 * k / n - 1, 2 * (k + 1) / n - 1
            for r0, r1 in zip(rows, rows[1:]):
                spots = [(r1, b0), (r1, b1), (r0, b1), (r0, b0)][: 3 if r0 == 0 else 4]
                points, uvs = [], []
                for a, b in spots:
                    u, v = sector(side, a, b)
                    points.append((x + w * u, y + h * v, shell(u, v) + thick))
                    uvs.append(uv("shell", (b * a + 1) / 2 * n / 16 + side * 0.25, 0.05 + 0.9 * abs(b) * a))
                p.face(points, uvs)
            # Edge, underside of the eaves, and the glass set back below them.
            q = [sector(side, 1.0, b) for b in (b0, b1)]
            q = [(x + w * u, y + h * v, shell(u, v)) for u, v in q]
            i = [head(side, b) for b in (b0, b1)]
            skinned(p, [(*q[0][:2], q[0][2] - 0.004), (*q[1][:2], q[1][2] - 0.004), (*q[1][:2], q[1][2] + thick), (*q[0][:2], q[0][2] + thick)], tone("white"))
            if L < 2:
                skinned(p, [i[0], i[1], (*q[1][:2], q[1][2] - 0.004), (*q[0][:2], q[0][2] - 0.004)], tone("stone"))
            high = CROWN + FLARE
            p.face([(*i[0][:2], -0.03), (*i[1][:2], -0.03), i[1], i[0]],
                   [uv("hall", (b0 + 1) / 2, 1), uv("hall", (b1 + 1) / 2, 1), uv("hall", (b1 + 1) / 2, 1 - i[1][2] / high), uv("hall", (b0 + 1) / 2, 1 - i[0][2] / high)])
    if L == 2:
        return
    for s in (-1, 1):  # buttresses at the four feet
        for t in (-1, 1):
            q = stand(x + s * w * 0.985, y + t * h * 0.985, math.degrees(math.atan2(t, s)))
            o = [q(-0.060, -0.035, 0.075), q(0.045, -0.028, 0.0), q(0.045, 0.028, 0.0), q(-0.060, 0.035, 0.075)]
            skinned(p, o, "concrete")
            for a, b, c in ((-0.060, 0.045, -1), (0.045, -0.060, 1)):
                p.face([q(a, 0.035 * c if a < 0 else 0.028 * c, -0.02), q(b, 0.035 * c if b < 0 else 0.028 * c, -0.02), q(-0.060, 0.035 * c, 0.075)], [uv("concrete", *g) for g in ((0, 1), (0.1, 1), (0.05, 0))])
    # Glazed strips along the crossing lines, a lantern in the middle.
    lathe(p, x, y, [(0.075, CROWN - 0.01), (0.075, CROWN + 0.050), (0, CROWN + 0.078)], (12, 8)[L], "canopy", 1)
    for a, b, z in ((0, -1, 0), (-1, 0, 0)):  # entrances under flat canopies
        c = stand(x + a * w * 0.88, y + b * h * 0.88, 0 if a == 0 else -90)
        crate(p, -0.15, -0.095, 0.15, 0.0, 0.070, 0.082, tone("white"), "canopy", at=c, under=tone("stone"))
        crate(p, -0.13, -0.022, 0.13, 0.0, -0.02, 0.070, ("lobby", 2 / 8, 1 / 8), at=c)
        if L == 0:
            for u in (-0.135, 0.135):
                bar(p, c(u, -0.085, 0), c(u, -0.085, 0.071), 0.008, tone("white"), 4)


# ---------------------------------------------------------------- the tower

def tower(p):
    """Exchange tower with cut corners and pale ribs that end above its roof; the dealing hall at its foot."""
    L, x, y, r, top, n = p.level, 0.63, 0.63, 0.135, 0.70, 11
    c = 0.045
    o = [(x - r + c, y - r), (x + r - c, y - r), (x + r, y - r + c), (x + r, y + r - c), (x + r - c, y + r), (x - r + c, y + r), (x - r, y + r - c), (x - r, y - r + c)]
    if L < 2:
        p.ring(o, 0.10, top, "ribs", n, group=1 + L)
    for k, a in enumerate(o if L == 2 else ()):  # taller windows between as many ribs, up to the crown
        b = o[(k + 1) % 8]
        for j in range(3):
            z0, z1 = (0.10 + (top - 0.02) * f / 3 for f in (j, j + 1))
            p.quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], "ribs", (4, 2)[k % 2] / 16, 0.25 * j + k / 8)
        for f in (0.10, 0.90) if k % 2 == 0 else ():  # and the outer ribs of the wide sides
            d = beside(a, b, 0.006)
            upright(p, along(*d, f - 0.045), along(*d, f + 0.045), 0.10, top + 0.08, tone("white"))
    p.lid(o, top if L < 2 else top + 0.08, "roof")
    if L == 2:
        bar(p, (x, y, top + 0.08), (x, y, top + 0.31), 0.018, tone("red"), 3, 0.006)
    if L < 2:
        for k, a in enumerate(o):  # open crown
            b = o[(k + 1) % 8]
            m = (4, 2)[L]
            for j in range(m + 1 if k % 2 == 0 else 0):
                q = along(a, b, j / m)
                d = beside(a, b, 0.006)
                bar(p, (*along(*d, j / m), 0.10), (*along(*d, j / m), top + 0.060), 0.016, tone("white"), (4, 3)[L])
        e = [(x + (u - x) * 1.05, y + (v - y) * 1.05) for u, v in o]
        for k in range(8):
            f, g = e[k], e[(k + 1) % 8]
            upright(p, f, g, top + 0.050, top + 0.074, tone("white"))
            upright(p, *beside(g, f, 0.012), top + 0.050, top + 0.074, tone("stone"))
            i, j = beside(g, f, 0.012)
            skinned(p, [(*f, top + 0.074), (*g, top + 0.074), (*i, top + 0.074), (*j, top + 0.074)], tone("white"))
        crate(p, x - 0.060, y - 0.045, x + 0.060, y + 0.060, top, top + 0.090, cell("machines", 5, 16), "roof")
        for k in range(2 if L == 0 else 0):
            fan(p, x - 0.075 + 0.115 * k, y - 0.085, top, 0.05, 0.035, 1 + k)
        mast(p, x + 0.03, y + 0.02, top + 0.09, 0.22, 0.010, "red", ((0.35, 0.030), (0.6, 0.020)))
    # Dealing hall.
    a, b, c, d = 0.42, 0.90, 0.42, 0.90
    p.box(a, c, b, d, -0.03, 0.10, "lobby")
    if L == 2:
        return skinned(p, [(a, c, 0.10), (b, c, 0.10), (b, d, 0.10), (a, d, 0.10)], "roof")
    flat_roof(p, a - 0.015, c - 0.015, b + 0.015, d + 0.015, 0.10, "shell", 0.024)
    fan(p, 0.46, 0.86, 0.10, 0.05, 0.03, 0)
    fan(p, 0.85, 0.47, 0.10, 0.05, 0.03, 4) if L == 0 else None


# ---------------------------------------------------------------- goods side and forecourt

def market(p):
    """Wholesale market with a loading platform, lorries at its doors, crates and pallets opposite."""
    L, x0, x1, y0, y1, z = p.level, 0.33, 0.90, 0.03, 0.27, 0.115
    for k in range(3 if L < 2 else 1):
        a, b = (x0 + (x1 - x0) * f / 3 for f in ((k, k + 1) if L < 2 else (0, 3)))
        vault(p, a, y0, b, y1, z, 0.060, "shell", "hall", 0.014)
    p.box(x0, y0, x1, y1, -0.03, z, "clad")
    if L == 2:
        return
    slab(p, x0, y0 - 0.055, x1, y0, -0.03, 0.028, "concrete", "concrete", False)
    slab(p, x0 - 0.01, y0 - 0.085, x1 + 0.01, y0, 0.092, 0.102, tone("white"), "canopy", L == 0)
    for k in range(6):
        a = x0 + 0.012 + 0.0935 * k
        upright(p, (a, y0 - 0.005), (a + 0.078, y0 - 0.005), 0.026, 0.088, cell("doors", (6, 1, 6, 1, 1, 6)[k], 8))
    for k, (load, cab) in enumerate(((0, 0), (1, 1), (0, 3), (2, 1))):
        lorry(p, 0.385 + 0.0935 * (k + (k > 1)), -0.145, 0, load, cab, 0.17)
    lorry(p, 0.42, -0.375, 90, 2, 0)
    for k, cab in enumerate((3, 1)):
        lorry(p, 0.575 + 0.075 * k, -0.385, 180, 2, cab, 0.16)
    for i in range(3):  # stacks on pallets, lower to the front
        for j in range(3 if L == 0 else 1):
            k = (0, 4, 8, 2, 12, 6, 9, 1, 5)[3 * i + j]
            y, deep, high = (-0.345 - 0.055 * j, 0.046, (0.062, 0.046, 0.034)[(i + j) % 3]) if L == 0 else (-0.40, 0.150, 0.046)
            stock(p, 0.725 + 0.068 * i, y, k, wide=0.056, deep=deep, high=high)
            if L == 0 and (i + j) % 3 == 0:
                stock(p, 0.725 + 0.068 * i, y, k + 1, LOW + high, 0.046, 0.038, 0.026)
    if L == 0:
        for k in range(5):
            stock(p, 0.36 + 0.11 * k, y0 - 0.028, (8, 5, 9, 1, 10)[k], 0.028, 0.045, 0.030, 0.028)


def forecourt(p):
    L = p.level
    x, y, r = -0.30, -0.56, 0.115
    if L < 2:
        n = (16, 9)[L]
        lathe(p, x, y, [(r + 0.02, 0.0), (r + 0.02, 0.034), (r, 0.034), (r, 0.022)][:: 1 if L == 0 else 1], n, "marble", 1)
        p.disc(x, y, 0.024, r + 0.004, 5, n)
        for k in range(8 if L == 0 else 0):
            a = 2 * math.pi * k / 8
            q = (x + 0.072 * math.cos(a), y + 0.072 * math.sin(a))
            bar(p, (*q, 0.02), (x + 0.045 * math.cos(a), y + 0.045 * math.sin(a), 0.060), 0.010, ("fountain", 0.05, 0.1 * k), 3, 0.004)
        lathe(p, x, y, [(0.016, 0.02), (0.010, 0.10), (0, 0.125)], (6, 4)[L], "fountain", 0.3)
        for k in range(12 if L == 0 else 6):  # bare flagpoles along the street
            a = (-0.80 + 0.085 * k) if L == 0 else (-0.80 + 0.17 * k)
            bar(p, (a, -0.835, 0), (a, -0.835, 0.235), 0.0085, tone("white"), 3, 0.005)
        for k in range(5 if L == 0 else 3):  # taxis
            motor(p, -0.62 + 0.10 * k, -0.765, 28 + k % 4, 90, MID)
    else:
        lathe(p, x, y, [(r, 0.0), (r, 0.034)], 6, "marble", 1, cap="water")
    for k, (a, b) in enumerate(((-0.84, -0.42), (-0.84, -0.62), (-0.70, -0.38), (-0.60, -0.62), (0.00, -0.62), (0.04, -0.40), (0.14, 0.86), (0.23, 0.86))):
        if L == 0 or k in (0, 2):
            tree(p, a, b, 0.052)
    if L == 0:
        for a, b in ((-0.52, -0.40), (-0.08, -0.40), (-0.52, -0.70), (-0.08, -0.70)):
            crate(p, a - 0.045, b - 0.018, a + 0.045, b + 0.018, 0, 0.024, "marble", ("flowers", 0.1, a))
        for k in range(7):  # coffee tables by the hall
            a, b = -0.78 + 0.062 * k, -0.315 - 0.045 * (k % 2)
            bar(p, (a, b, 0), (a, b, 0.050), 0.004, tone("white"))
            lathe(p, a, b, [(0.030, 0.042), (0, 0.057)], 6, *tone(("red", "white", "ochre")[k % 3])[:3], rows=(0.3, 0.7))
            lathe(p, a, b, [(0, 0.056), (0.030, 0.041)], 6, *tone("stone")[:3], rows=(0.3, 0.7))
        for k, c in enumerate(("cream", "teal", "red")):  # new tractors shown on the left of the hall
            tractor(p, -0.895, -0.17 + 0.30 * k, 0, c)
        for k in range(9):  # crates and baskets along the platform's side
            stock(p, 0.345 + 0.062 * k, 0.30, (8, 9, 4, 10, 0, 11, 6, 8, 2)[k], wide=0.052, high=0.034)
        for q in ((-0.86, -0.73), (-0.44, -0.73), (0.02, -0.73), (0.27, -0.46), (0.60, -0.60), (0.90, -0.46)):
            lamp(p, *q, 0.12)
    # Car park.
    step = 1 + L
    for j, y_ in enumerate((-0.59, -0.825)) if L < 2 else ():
        for k in range(0, 14, step):
            if (k * 7 + j * 5) % 5:
                motor(p, 0.325 + 0.0425 * k, y_, (k * 5 + j * 11) % 28, 180 * j, MID)


def tractor(p, x, y, turn, skin):
    """Farm tractor on a low stand. About 110 triangles."""
    at = stand(x, y, turn, 0.020)
    crate(p, -0.036, -0.055, 0.036, 0.055, -0.02, 0.0, "marble", "marble", at=at)
    crate(p, -0.010, -0.042, 0.010, 0.006, 0.012, 0.032, tone(skin), tone(skin), at=at, f=tone("dark"))
    crate(p, -0.017, 0.006, 0.017, 0.034, 0.014, 0.034, tone(skin), tone(skin), at=at)
    crate(p, -0.015, 0.006, 0.015, 0.032, 0.034, 0.056, tone("glass"), tone(skin), at=at)
    for s in (-1, 1):
        bar(p, at(0.014 * s, 0.022, 0.018), at(0.025 * s, 0.022, 0.018), 0.030, tone("tyre"), 7, caps=True)
        bar(p, at(0.010 * s, -0.032, 0.009), at(0.018 * s, -0.032, 0.009), 0.014, tone("tyre"), 5, caps=True)


def build(sheet, level):
    p = Part(sheet, level)
    plot(p)
    floor(p, -0.90, -0.72, 0.14, -0.27, "plaza", MID, step=0.12)
    floor(p, -EDGE, -0.815, 0.29, -0.72, "asphalt", MID, (0.52, 0.72), 0.12)
    floor(p, 0.16, -0.72, 0.29, 0.94, "asphalt", MID, (0.52, 1.0), 0.13, True)
    floor(p, 0.29, -0.66, 0.90, -0.50, "asphalt", MID, (0.04, 0.5), 0.16)
    floor(p, 0.29, -0.76, 0.90, -0.66, "asphalt", MID, (0.52, 0.72), 0.12)
    floor(p, 0.29, -0.90, 0.90, -0.76, "asphalt", MID, (0.04, 0.5), 0.16)
    floor(p, 0.29, -0.48, 0.92, -0.03, "concrete", MID, (0.1, 0.9), 0.23)
    hall(p)
    tower(p)
    market(p)
    forecourt(p)
    return p.done(38)
