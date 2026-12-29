"""The model company_hq, built by tools/3d/civic.py, which also paints its texture."""
from civic import *

X, Y = -0.06, 0.36  # middle of the tower
HALF, DEEPEST, TIP, FLAT = 0.33, 0.115, 0.045, 0.13  # its half length, half depth in the middle and at the ends, half of the straight part
FOOT, TOP, FLOORS = 0.215, 1.10, 17
PLAZA = 0.052  # the raised terrace
BRONZE = tone("bronze")


def lens(d=0.0):
    """Outline of the tower: a slab that narrows to both ends, moved outwards by d. The short sides are 2 and 5."""
    a, b, c, e = HALF + d, DEEPEST + d, TIP + d * 0.7, FLAT
    return [(X + u, Y + v) for u, v in ((-e, -b), (e, -b), (a, -c), (a, c), (e, b), (-e, b), (-a, c), (-a, -c))]


def tower(p):
    """Curtain wall of bronze and brown glass between two split stone ends."""
    L, o = p.level, lens()
    if L == 2:
        for k in (0, 1, 3, 4, 5, 7):  # four storeys to a course
            a, b = o[k], o[(k + 1) % 8]
            for j in range(4):
                z0, z1 = (0.10 + (TOP - 0.10) * f / 4 for f in (j, j + 1))
                p.quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], "far", round(math.dist(a, b) / 0.0145) / 64, 0.37 * j + 0.2 * k)
    else:
        p.ring(o, FOOT, TOP, "bronze", FLOORS, skip=(2, 6), group=1 + L)
    for s in (-1, 1):  # stone ends that stand out, a slit of glass between them
        for t in (-1, 1):
            u0, u1 = sorted((X + s * (HALF - 0.045), X + s * (HALF + 0.022)))
            v0, v1 = sorted((Y + t * 0.010, Y + t * (TIP + 0.016)))
            if L == 2 and t == 1:
                continue
            if L == 2:
                v0, v1 = Y - TIP - 0.01, Y + TIP + 0.01
            for k in range((4, 2, 1)[L]):
                z0, z1 = (0.0 + (TOP + 0.045) * f / (4, 2, 1)[L] for f in (k, k + 1))
                crate(p, u0, v0, u1, v1, z0, z1, "marble", "concrete" if k == (4, 2, 1)[L] - 1 else None)
    if L == 2:
        return p.lid(lens(), TOP)
    for k in (2, 6):  # glass at the bottom of the slit
        upright(p, lens()[k], lens()[k + 1], FOOT, TOP, tone("glass"))
    # Open ground floor: columns, the lift core, a soffit.
    p.lid(lens(0.004), FOOT, "marble", down=True)
    p.lid(lens(-0.004), TOP - 0.010, "roof")
    outer, inner = lens(0.012), lens(-0.010)
    for k in range(8):
        a, b, c, d = outer[k], outer[(k + 1) % 8], inner[(k + 1) % 8], inner[k]
        upright(p, a, b, TOP - 0.004, TOP + 0.030, BRONZE)
        skinned(p, [(*a, TOP + 0.030), (*b, TOP + 0.030), (*c, TOP + 0.030), (*d, TOP + 0.030)], BRONZE)
        if L == 0:
            upright(p, c, d, TOP - 0.010, TOP + 0.030, BRONZE)
            upright(p, a, b, FOOT - 0.012, FOOT + 0.006, BRONZE)
            skinned(p, [(*a, FOOT + 0.006), (*b, FOOT + 0.006), (*c, FOOT + 0.012), (*d, FOOT + 0.012)], BRONZE)
            skinned(p, [(*d, FOOT - 0.012), (*c, FOOT - 0.012), (*b, FOOT - 0.012), (*a, FOOT - 0.012)], BRONZE)
    for f in (-0.9, -0.3, 0.3, 0.9)[:: 1 if L == 0 else 3]:
        for t in (-1, 1):
            u = X + f * 0.21
            v = Y + t * (DEEPEST - 0.02 - 0.05 * max(abs(f) - 0.62, 0))
            crate(p, u - 0.012, v - 0.010, u + 0.012, v + 0.010, 0.10, FOOT, "marble")
    if L == 0:  # strong mullions that catch the light
        for k in (0, 1, 7, 3, 4, 5):
            a, b = o[k], o[(k + 1) % 8]
            n = 5 if k in (0, 4) else 3
            for j in range(n + (k in (0, 4))):
                q = along(a, b, j / n)
                bar(p, (*q, FOOT), (*q, TOP), 0.016, BRONZE)


def roof(p):
    """Plant behind louvres and a landing pad on a trumpet-shaped stem."""
    L, z = p.level, TOP - 0.010
    if L == 2:
        crate(p, X - 0.20, Y - 0.06, X + 0.02, Y + 0.06, TOP, TOP + 0.07, "machines", "roof")
        return lathe(p, X + 0.13, Y, [(0.05, TOP), (0.13, TOP + 0.11)], 6, "marble", 0.5, cap="roof")
    crate(p, X - 0.235, Y - 0.058, X - 0.015, Y + 0.058, z, z + 0.085, ("machines", 4 / 16, 4 / 16), "roof")
    if L == 0:
        for k in range(4):
            fan(p, X - 0.205 + 0.053 * k, Y + 0.002, z + 0.085, 0.044, 0.016, k)
        crate(p, X - 0.10, Y - 0.035, X - 0.045, Y + 0.035, z + 0.085, z + 0.125, "marble", "roof")
    mast(p, X - 0.245, Y, z, 0.27, 0.012, "red", ((0.55, 0.030), (0.72, 0.022)))
    x, y, n = X + 0.125, Y, (14, 9)[L]
    lathe(p, x, y, [(0.050, z), (0.040, z + 0.045), (0.130, z + 0.112), (0.135, z + 0.124)], n, "marble", 1)
    p.disc(x, y, z + 0.124, 0.135, 2, n)
    if L == 0:
        for k in range(7):
            a = 2 * math.pi * (k + 0.5) / 7
            lathe(p, x + 0.128 * math.cos(a), y + 0.128 * math.sin(a), [(0.005, z + 0.123), (0, z + 0.132)], 3, "tones", 0.004, tone("beacon")[2], (0.3, 0.7))
        bar(p, (x - 0.02, y - 0.085, z + 0.05), (x + 0.02, y - 0.085, z + 0.112), 0.006, tone("white"))


def podium(p):
    """Low wing below the tower, lit all round, with a roof garden."""
    L, x0, y0, x1, y1, z = p.level, -0.50, 0.12, 0.38, 0.62, 0.115
    p.box(x0, y0, x1, y1, -0.03, z - 0.012, "lobby")
    slab(p, x0 - 0.035, y0 - 0.040, x1 + 0.035, y1 + 0.030, z - 0.014, z + 0.012, "marble", "plaza" if L < 2 else "marble", L == 0)
    if L == 2:
        return
    crate(p, -0.17, 0.045, 0.05, 0.10, 0.082, 0.094, BRONZE, "canopy", under=BRONZE)
    crate(p, X - 0.10, Y - 0.055, X + 0.10, Y + 0.055, z, FOOT, ("lobby", 2 / 8, 0.0))
    for a, b, c, d in ((-0.50, 0.14, -0.41, 0.58), (0.29, 0.14, 0.38, 0.58)):
        hedge(p, a, b, c, d, 0.018, z + 0.012)
        if L == 0:
            for v in (0.20, 0.52):
                tree(p, (a + c) / 2, v, 0.036, z + 0.022)
    if L == 0:
        for u in (-0.16, 0.04):
            bar(p, (u, 0.055, PLAZA), (u, 0.055, 0.084), 0.009, BRONZE, 4)


def terrace(p):
    """Raised plaza with a sunken garden, a sculpture in a mirror of water, steps to the street."""
    L, x0, x1, y0, y1 = p.level, -0.88, 0.30, -0.80, 0.09
    a, b, c, d = -0.80, -0.36, -0.68, -0.16  # the sunken garden
    top = lambda *q, **more: floor(p, *q, "plaza", PLAZA, step=0.125 if L < 2 else 0.25, **more)
    if L == 2:
        top(x0, y0, x1, -0.25)  # split on the grid of kit.split_ground, which saves a row
        top(x0, -0.25, x1, y1)
        skinned(p, [(a, c, PLAZA + 0.005), (b, c, PLAZA + 0.005), (b, d, PLAZA + 0.005), (a, d, PLAZA + 0.005)], ("grass", 0.3, 0))
    else:
        for q in ((x0, y0, x1, c), (x0, c, a, d), (b, c, x1, d), (x0, d, x1, y1)):
            top(*q)
        floor(p, a, c, b, d, "grass", MID)
        for u, v in (((b, c), (a, c)), ((b, d), (b, c)), ((a, d), (b, d)), ((a, c), (a, d))):
            upright(p, u, v, 0.0, PLAZA, "marble")
    for u, v in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x0, y1), (x0, y0))):
        upright(p, u, v, -0.05, PLAZA, "marble")
    x, y = 0.02, -0.38
    if L == 2:
        return ring_sculpture(p, x, y)
    # Garden below: pool, trees, a stair.
    crate(p, a + 0.06, c + 0.12, a + 0.23, d - 0.08, 0.0, 0.024, "marble", ("water", 0.2, 0))
    for u, v, s in ((a + 0.31, c + 0.08, 0.05), (a + 0.36, d - 0.10, 0.056), (a + 0.33, c + 0.25, 0.044), (a + 0.09, c + 0.06, 0.044))[:: 1 + L]:
        tree(p, u, v, s)
    for k in range(3 if L == 0 else 0):
        crate(p, b - 0.066 + 0.022 * k, -0.40, b - 0.044 + 0.022 * k, -0.30, -0.01, 0.024 + 0.010 * k, "marble", "marble", "r")
        crate(p, -0.32, y0 - 0.060 + 0.020 * k, 0.16, y0 - 0.040 + 0.020 * k, -0.01, 0.022 + 0.010 * k, "marble", "marble", "b")
    if L:
        crate(p, -0.32, y0 - 0.030, 0.16, y0, -0.02, 0.032, "marble", "marble", "b")
    # Mirror of water around the sculpture.
    crate(p, x - 0.155, y - 0.125, x + 0.155, y + 0.125, PLAZA - 0.01, PLAZA + 0.012, "marble", "marble")
    skinned(p, [(x - 0.140, y - 0.110, PLAZA + 0.0170), (x + 0.140, y - 0.110, PLAZA + 0.0170), (x + 0.140, y + 0.110, PLAZA + 0.0170), (x - 0.140, y + 0.110, PLAZA + 0.0170)], ("water", 0.3, 0))
    ring_sculpture(p, x, y)
    if L == 0:
        for u, v in ((-0.27, -0.66), (-0.12, -0.66), (0.20, -0.66), (0.20, -0.12), (-0.27, -0.10)):  # planters
            crate(p, u - 0.036, v - 0.036, u + 0.036, v + 0.036, PLAZA, PLAZA + 0.022, "marble", ("flowers", 0.08, u))
            tree(p, u, v, 0.032, PLAZA + 0.018)
        for q in ((-0.33, -0.74), (0.25, -0.74), (0.25, -0.04), (-0.33, -0.04), (-0.84, -0.74)):
            lamp(p, *q, 0.10, PLAZA)


def ring_sculpture(p, x, y):
    """Two open rings of bronze, leaning into each other."""
    L, z = p.level, PLAZA + 0.012
    for turn, r, lean, s0, s1 in ((25, 0.085, 0.35, -0.42, 1.30), (120, 0.058, -0.45, -0.55, 1.15))[: 1 if L == 2 else 2]:
        n, w = (11, 6, 3)[L], 0.020
        at = stand(x + (0.022 if r < 0.07 else -0.015), y, turn, z)
        ring = []
        for k in range(n + 1):
            t = math.pi * (s0 + (s1 - s0) * k / n)
            wide = w * (0.55 + 0.75 * math.sin(math.pi * k / n))
            hub = np.array((r * math.cos(t), 0, r * math.sin(t) + r * 0.92))
            out = np.array((math.cos(t), 0, math.sin(t))) * wide * 0.45
            side = np.array((0, wide * 0.7, 0))
            ring.append([hub + out - side, hub + out + side, hub - out + side, hub - out - side])
        place = lambda q: at(q[0], q[1] + lean * q[2], q[2])
        for k, (a, b) in enumerate(zip(ring, ring[1:])):
            for i in range(4):
                j = (i + 1) % 4
                p.quad([place(a[i]), place(a[j]), place(b[j]), place(b[i])], "sculpture", 0.05, k * 0.05 + i * 0.2)
        for q, way in ((ring[0], -1), (ring[-1], 1)):
            p.face([place(c) for c in q][::way], [p.sheet.uv("sculpture", 0.02 * i, 0.5) for i in range(4)])


def pavilion(p):
    """Research pavilion: glass walls between dark steel, four glass pyramids on top."""
    L, x0, y0, x1, y1, z = p.level, 0.50, -0.02, 0.88, 0.70, 0.135
    p.box(x0, y0, x1, y1, -0.03, z, "hall")
    if L == 2:
        slab(p, x0 - 0.02, y0 - 0.02, x1 + 0.02, y1 + 0.02, z, z + 0.018, tone("dark"), "roof", False)
    else:
        slab(p, x0 - 0.035, y0 - 0.035, x1 + 0.035, y1 + 0.035, z, z + 0.018, tone("dark"), "roof", L == 0)
    for k in range(3):
        m, c, e = (x0 + x1) / 2, y0 + 0.12 + 0.24 * k, 0.100
        o = [(m - e * 1.35, c - e), (m + e * 1.35, c - e), (m + e * 1.35, c + e), (m - e * 1.35, c + e)]
        for i in range(4):
            a, b = o[i], o[(i + 1) % 4]
            p.face([(*a, z + 0.018), (*b, z + 0.018), (m, c, z + 0.115)], [p.sheet.uv("canopy", *q) for q in ((0, 1), (6 / 32, 1), (3 / 32, 0))])
    if L == 2:
        return
    n = 7 if L == 0 else 4
    for k in range(n):
        y = y0 - 0.028 + (y1 - y0 + 0.056) * k / (n - 1)
        for x in (x0 - 0.028, x1 + 0.028):
            bar(p, (x, y, 0), (x, y, z), 0.012, tone("dark"), (4, 3)[L])
    crate(p, x0 - 0.006, 0.13, x0 + 0.02, 0.27, 0, 0.082, ("lobby", 1 / 8, 2 / 8), l=("lobby", 1 / 8, 2 / 8), skip="fbr")
    if L == 0:  # covered way to the podium
        crate(p, 0.41, 0.15, 0.475, 0.25, 0.086, 0.095, tone("white"), "canopy", under=tone("white"))
        for a in (0.42, 0.465):
            for b in (0.158, 0.242):
                bar(p, (a, b, 0), (a, b, 0.088), 0.006, tone("white"))


def car_park(p):
    L = p.level
    if L == 2:
        return
    for j, (y, turn) in enumerate(((-0.255, 180), (-0.455, 0), (-0.535, 180), (-0.735, 0))):
        for k in range(j % 2 * L, 11, 1 + L):
            if (k * 5 + j * 7) % 6 > (1 if L == 0 else 0):
                motor(p, 0.405 + 0.0463 * k, y, (k * 7 + j * 9) % 28, turn, MID)
    hedge(p, 0.35, -0.895, 0.905, -0.865)
    hedge(p, 0.905, -0.895, 0.930, -0.10)
    for k in range(4 if L == 0 else 2):
        tree(p, 0.45 + 0.13 * k * (1 + L), -0.83, 0.044)
    if L == 0:
        for y in (-0.36, -0.64):
            lamp(p, 0.90, y, 0.14)
    for k in range(5):  # screen of poplars along the back
        poplar(p, -0.84 + 0.10 * k, 0.86, 0.036)
        if k < 4:
            poplar(p, -0.86, 0.74 - 0.13 * k, 0.034)
    # Service way behind the tower.
    lorry(p, 0.05, 0.80, 90, 0, 1)
    if L == 0:
        lorry(p, 0.31, 0.80, 90, 1, 1, 0.13)
        for k in range(3):
            motor(p, -0.66, 0.66 - 0.06 * k, 4 + 6 * k, 90, LOW)


def build(sheet, level):
    p = Part(sheet, level)
    plot(p)
    floor(p, 0.34, -0.86, 0.90, -0.70, "asphalt", MID, (0.5, 0.04), 0.16)
    if level == 0:
        floor(p, 0.34, -0.57, 0.90, -0.42, "asphalt", MID, (0.04, 0.5), 0.15)
    for a, b in ((-0.70, -0.57), (-0.42, -0.15)) if level == 0 else ((-0.70, -0.15),):
        floor(p, 0.34, a, 0.90, b, "asphalt", MID, (0.52, 0.72), 0.14)
    floor(p, -0.60, 0.72, EDGE, 0.86, "asphalt", MID, (0.52, 1.0), 0.14)
    if level < 2:
        floor(p, -0.90, 0.13, -0.60, 0.90, "grass", MID)
    terrace(p)
    podium(p)
    tower(p)
    roof(p)
    pavilion(p)
    car_park(p)
    return p.done(42)
