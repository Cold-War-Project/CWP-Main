"""The model barracks, built by tools/3d/civic.py, which also paints its texture."""
from civic import *

SAND, TILE = "barrack", "tile"
NET = ("camo", 0.35, 0.1)


# ---------------------------------------------------------------- pieces

def tank(p, x, y, turn, k=0):
    """Battle tank, gun to -y before the turn. About 60 triangles, 26 at level 1."""
    if p.level == 2:
        return
    at, skin, top = stand(x, y, turn, LOW), tone("drab"), tone("olive")
    if p.level:
        crate(p, -0.029, -0.050, 0.029, 0.052, 0.0, 0.020, ("trucks", 0.055, 0.940, (0.1, 1)), at=at)
    for s in (-1, 1) if p.level == 0 else ():  # tracks
        a, b = sorted((s * 0.017, s * 0.029))
        crate(p, a, -0.050, b, 0.052, 0.0, 0.020, ("trucks", 0.055, 0.940, (0.1, 1)), tone("drab"), at=at)
    o = [(-0.029, -0.052, 0.016), (0.029, -0.052, 0.016), (0.029, 0.054, 0.018), (-0.029, 0.054, 0.018)]
    q = [(-0.024, -0.034, 0.031), (0.024, -0.034, 0.031), (0.026, 0.050, 0.031), (-0.026, 0.050, 0.031)]
    for i in range(4):
        j = (i + 1) % 4
        skinned(p, [at(*o[i]), at(*o[j]), at(*q[j]), at(*q[i])], skin)
    skinned(p, [at(*c) for c in q], top)
    n = 7 if p.level == 0 else 5
    low, high = ([at(r * math.cos(2 * math.pi * i / n), 0.004 + r * 1.15 * math.sin(2 * math.pi * i / n), z) for i in range(n)] for r, z in ((0.022, 0.030), (0.013, 0.046)))
    for i in range(n):
        j = (i + 1) % n
        skinned(p, [low[i], low[j], high[j], high[i]], skin)
    p.face(high, [p.sheet.uv("tones", top[2] + 0.002 * i, 0.5) for i in range(n)])
    if p.level == 0:  # hatch, stowage, engine grille
        crate(p, -0.013, 0.000, -0.002, 0.012, 0.045, 0.050, skin, tone("moss"), at=at)
        crate(p, -0.015, 0.026, 0.015, 0.036, 0.032, 0.043, tone("sand") if k % 3 == 1 else tone("olive"), tone("moss"), at=at)
        crate(p, -0.018, 0.038, 0.018, 0.050, 0.030, 0.033, skin, ("machines", 1 / 16, 4 / 16), at=at)
    bar(p, at(0, -0.012, 0.039), at(0, -0.088, 0.043), 0.0065, tone("drab"), 3, 0.005)


def field_gun(p, x, y, turn):
    if p.level:
        return
    at = stand(x, y, turn, LOW)
    skinned(p, [at(-0.018, -0.004, 0.004), at(0.018, -0.004, 0.004), at(0.018, 0.002, 0.034), at(-0.018, 0.002, 0.034)], tone("olive"))
    skinned(p, [at(0.018, -0.003, 0.004), at(-0.018, -0.003, 0.004), at(-0.018, 0.003, 0.034), at(0.018, 0.003, 0.034)], tone("olive"))
    bar(p, at(0, 0.010, 0.020), at(0, -0.075, 0.034), 0.007, tone("drab"), 3, 0.005)
    for s in (-1, 1):
        bar(p, at(0, 0.0, 0.012), at(0.018 * s, 0.055, 0.002), 0.006, tone("olive"))
        bar(p, at(0.019 * s, 0, 0.011), at(0.025 * s, 0, 0.011), 0.024, tone("tyre"), 5, caps=True) if s > 0 else bar(p, at(-0.019, 0, 0.011), at(-0.025, 0, 0.011), 0.024, tone("tyre"), 5, caps=True)


def net(p, x0, y0, x1, y1, high, seed=1):
    """Camouflage net sagging between poles, its edges near the ground; seen from above only."""
    if p.level == 2:
        return skinned(p, [(x0, y0, 0.05), (x1, y0, 0.05), (x1, y1, 0.05), (x0, y1, 0.05)], NET)
    rng, n, m = np.random.default_rng(seed), *((5, 4) if p.level == 0 else (3, 2))
    spots = {}
    for i in range(n + 1):
        for j in range(m + 1):
            rim = i in (0, n) or j in (0, m)
            z = 0.023 if rim else high * (1.0 if (i + j) % 2 else 0.74)
            pull = 0.012 * rng.uniform(-1, 1)
            spots[i, j] = (x0 + (x1 - x0) * i / n + pull, y0 + (y1 - y0) * j / m - pull, z)
    for i in range(n):
        for j in range(m):
            p.quad([spots[i, j], spots[i + 1, j], spots[i + 1, j + 1], spots[i, j + 1]], "camo", 0.12, 0.12 * i + 0.31 * j)


def watchtower(p, x, y, turn, high=0.21):
    """Cabin on four braced legs with a searchlight."""
    at, L, r = stand(x, y, turn, 0), p.level, 0.030
    if L == 2:
        return
    if L:
        girder(p, (x, y, -0.02), (x, y, high), 0.052, "truss")
    for a in (-1, 1) if L == 0 else ():
        for b in (-1, 1):
            bar(p, at(a * r * 1.25, b * r * 1.25, -0.02), at(a * r, b * r, high), 0.008, tone("brown"))
    if L == 0:
        for a, b, c, d in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
            bar(p, at(a * r * 1.2, b * r * 1.2, 0.03), at(c * r, d * r, high * 0.92), 0.004, tone("brown"))
    c = 0.040
    crate(p, -c, -c, c, c, high, high + 0.030, ("boards", 0.2, 0.1), None, at=at, under=("boards", 0.2, 0.3))
    crate(p, -c + 0.004, -c + 0.004, c - 0.004, c - 0.004, high + 0.030, high + 0.058, tone("glass"), at=at)
    e, top = c + 0.012, high + 0.088
    o = [(-e, -e), (e, -e), (e, e), (-e, e)]
    for i in range(4):
        p.face([at(*o[i], high + 0.056), at(*o[(i + 1) % 4], high + 0.056), at(0, 0, top)], [p.sheet.uv("corr", *q) for q in ((0.1, 0.9), (0.2, 0.9), (0.15, 0.2))])
    if L == 0:
        p.face([at(*q, high + 0.056) for q in o[::-1]], [p.sheet.uv("corr", 0.1, 0.9)] * 4)
        bar(p, at(0, -c, high + 0.036), at(0, -c - 0.018, high + 0.030), 0.018, tone("lamp"), 5, caps=True)


# ---------------------------------------------------------------- the camp

def squad(p, x, y, ranks, files, turn=0):
    """Soldiers drawn up in ranks."""
    if p.level:
        return
    at = stand(x, y, turn, HIGH - 0.004)
    for i in range(files):
        for j in range(ranks):
            u, v = 0.021 * (i - (files - 1) / 2), 0.026 * (j - (ranks - 1) / 2)
            bar(p, at(u, v, 0), at(u, v, 0.024), 0.009, tone("olive"), 3, 0.012, True)
            bar(p, at(u, v, 0.024), at(u, v, 0.032), 0.007, tone("wood"), 3, 0.007, True)


def grounds(p):
    plot(p, "earth")
    floor(p, -0.45, -0.52, 0.36, 0.17, "asphalt", MID, (0.55, 0.68), 0.23)  # parade ground
    floor(p, 0.03, -EDGE, 0.17, -0.52, "asphalt", MID, (0.52, 1.0), 0.14, True)
    floor(p, 0.36, -0.52, 0.66, 0.17, "concrete", MID, (0.1, 0.8), 0.17)
    if p.level < 2:
        floor(p, -0.45, -0.89, 0.00, -0.56, "grass", MID)
        floor(p, 0.20, -0.89, 0.46, -0.56, "grass", MID)
        floor(p, -0.89, -0.89, -0.47, 0.90, "grass", MID, turn=True)
    marks(p, -0.41, -0.47, 0.32, 0.03, 2, z=HIGH)
    marks(p, -0.41, -0.47, 0.32, 0.03, 2, z=HIGH, turn=True)
    for x in (-0.31, -0.13, 0.05):
        squad(p, x, -0.27, 3, 4)
    squad(p, -0.045, -0.02, 1, 3)
    squad(p, -0.30, -0.02, 2, 6)


def camp(p):
    L = p.level
    for x in (-0.79, -0.565):  # barrack blocks on the left
        house(p, x, -0.17, -90, 1.10, 0.145, 0.150, 0.215, SAND, 2, TILE)
    house(p, -0.32, 0.755, 0, 0.86, 0.150, 0.150, 0.215, SAND, 2, TILE)
    if L < 2:
        for x in (-0.79, -0.565):
            for y in (-0.50, 0.16):  # porches and chimneys
                crate(p, x - 0.098, y - 0.030, x - 0.070, y + 0.030, 0, 0.066, "concrete", "concrete", "r", l=cell("doors", 3, 8))
                if L == 0:
                    crate(p, x + 0.015, y + 0.09, x + 0.040, y + 0.12, 0.17, 0.245, tone("maroon"), tone("dark"))
        for x in (-0.60, -0.04):
            crate(p, x - 0.030, 0.655, x + 0.030, 0.685, 0, 0.066, "concrete", "concrete", "b", f=cell("doors", 3, 8))
            if L == 0:
                crate(p, x + 0.09, 0.765, x + 0.12, 0.790, 0.17, 0.245, tone("maroon"), tone("dark"))

    # Headquarters: brick, a taller middle with a porch.
    house(p, -0.05, 0.40, 0, 0.74, 0.17, 0.165, 0.235, "brickwin", 2, TILE, hip=0.08)
    crate(p, -0.155, 0.275, 0.055, 0.50, -0.03, 0.03, "concrete", "concrete")
    p.box(-0.145, 0.285, 0.045, 0.49, 0.0, 0.255, "brickwin", storeys=(3, 3, 1)[L])
    flat_roof(p, -0.155, 0.275, 0.055, 0.50, 0.255, "plaster", 0.026)
    if L < 2:
        slab(p, -0.115, 0.225, 0.015, 0.285, 0.078, 0.092, "plaster", "plaster", L == 0)
        for x in (-0.105, 0.005):
            bar(p, (x, 0.235, 0), (x, 0.235, 0.080), 0.012, tone("white"), 4)
        upright(p, (-0.10, 0.280), (0.0, 0.280), 0.0, 0.066, cell("doors", 2, 8))
        lathe(p, -0.05, 0.38, [(0.045, 0.275), (0.045, 0.315), (0, 0.345)], 6, "plaster", 0.3)
        if L == 0:
            fan(p, -0.115, 0.45, 0.258, 0.04)
        mast(p, 0.02, 0.46, 0.255, 0.17, 0.007, "silver", ((0.6, 0.030), (0.8, 0.020)))

    # Vehicle sheds on the right, their doors to the apron.
    shed(p, 0.775, -0.17, -90, 0.74, 0.21, 0.125, 0.175, 7, "corr", "corr", 0)
    if L == 0:
        for y in (-0.42, -0.17, 0.08):
            lathe(p, 0.775, y, [(0.016, 0.165), (0.016, 0.195), (0, 0.207)], 5, "steel", 0.1)

    # Half-round huts in the corner behind.
    for k, x in enumerate((0.47, 0.64, 0.81)):
        hut(p, x, 0.66, 90, 0.40, 0.135, 0.085, "corr", "timber", 3)
    hut(p, 0.60, 0.33, 0, 0.42, 0.15, 0.092, "camo" if L < 2 else "corr", "timber", 0)


def towers(p):
    """Water tower and radio mast: the tall pieces."""
    L, x, y, r = p.level, 0.28, 0.72, 0.050
    legs, top = (4, 4, 3)[L], 0.355
    for k in range(legs):
        a = 2 * math.pi * (k + 0.5) / legs
        bar(p, (x + 0.064 * math.cos(a), y + 0.064 * math.sin(a), -0.02), (x + r * math.cos(a), y + r * math.sin(a), top), 0.013, tone("grey"), 4 if L == 0 else 3)
        b = 2 * math.pi * (k + 1.5) / legs
        if L == 0:
            for z0, z1 in ((0.03, 0.18), (0.18, 0.33)):
                bar(p, (x + 0.062 * math.cos(a), y + 0.062 * math.sin(a), z0), (x + 0.054 * math.cos(b), y + 0.054 * math.sin(b), z1), 0.005, tone("grey"))
    bar(p, (x, y, 0), (x, y, top), 0.016, tone("silver"), 3)
    lathe(p, x, y, [(0.012, top - 0.030), (0.072, top + 0.012), (0.076, top + 0.095), (0, top + 0.140)], (10, 7, 5)[L], "silo", 1)
    if L == 0:
        lathe(p, x, y, [(0.070, top + 0.004), (0.092, top + 0.008), (0.092, top + 0.026)], 10, "steel", 0.4)
        lathe(p, x, y, [(0.090, top + 0.026), (0.090, top + 0.009), (0.070, top + 0.009)], 10, "steel", 0.4)
    # The mast stands between the blocks and the headquarters.
    x, y, high = -0.44, 0.52, 0.86
    if L == 2:
        return bar(p, (x, y, 0), (x, y, high), 0.030, tone("red"), 3, 0.012)
    crate(p, x - 0.035, y - 0.035, x + 0.035, y + 0.035, 0, 0.022, "concrete", "concrete")
    for k in range(4):
        z0, z1 = high * k / 4 * 0.92, high * (k + 1) / 4 * 0.92
        girder(p, (x, y, z0), (x, y, z1), 0.036 - 0.006 * k, "truss")
    bar(p, (x, y, high * 0.9), (x, y, high), 0.006, tone("beacon"))
    if L == 0:
        for z, w in ((0.52, 0.07), (0.62, 0.05), (0.72, 0.04)):
            bar(p, (x - w, y, z), (x + w, y, z), 0.005, tone("silver"))
        for a in (0.6, 2.7, 4.8):
            for z in (0.45, 0.78):
                bar(p, (x + 0.12 * math.cos(a), y + 0.12 * math.sin(a), 0), (x, y, z), 0.0025, tone("dark"))


def vehicles(p):
    for k in range(6):
        tank(p, 0.575, -0.46 + 0.105 * k, -90, k)
    for k in range(4):
        lorry(p, 0.40 + 0.075 * k, -0.67 - 0.0 * k, 0 if k < 3 else 0, 2, 2)
    lorry(p, 0.10, -0.63, 180, 2, 2)
    for k, y in enumerate((-0.30, -0.10)):
        lorry(p, 0.30, y, -90 + 180 * k, 2 + k, 2)
    if p.level < 2:
        net(p, 0.70, -0.90, 0.90, -0.62, 0.085, 3)
        net(p, 0.24, -0.88, 0.42, -0.77, 0.055, 5)
    for x in (-0.30, -0.22, -0.14):
        field_gun(p, x, -0.60, 0)


def rim(p):
    e = 0.915
    wire(p, [(0.02, -e), (-e, -e), (-e, e), (e, e), (e, -e), (0.24, -e)], 0.052, 0.62)
    watchtower(p, -0.87, -0.87, -45)
    watchtower(p, 0.86, 0.87, 135)
    watchtower(p, -0.87, 0.87, -135)
    watchtower(p, 0.865, -0.53, 45)
    gatehouse(p, -0.02, -0.80, 0, 0.14, "timber")
    if p.level == 2:
        return
    bar(p, (-0.045, 0.10, 0), (-0.045, 0.10, 0.36), 0.009, tone("white"), 4 if p.level == 0 else 3, 0.005)
    for k in range(6 if p.level == 0 else 2):
        tree(p, -0.40 + 0.075 * k, -0.735 - 0.05 * (k % 2), 0.042)
    for y in (-0.62, -0.38, -0.14, 0.10, 0.34):
        tree(p, -0.675, y, 0.034)
    for x, y in ((-0.70, 0.56), (-0.58, 0.62), (0.13, 0.62), (0.40, 0.42), (0.25, -0.62)):
        tree(p, x, y, 0.046)
    if p.level == 0:
        for q in ((-0.45, -0.52), (0.36, 0.19), (-0.45, 0.19), (0.36, -0.54)):
            lamp(p, *q, 0.13)
        crate(p, -0.105, 0.145, 0.015, 0.185, LOW, LOW + 0.022, "concrete", "concrete")
        stock(p, 0.50, 0.215, 1)
        stock(p, 0.57, 0.215, 9)
        stock(p, 0.42, 0.24, 0, turn=90)
        for k in range(6):  # sandbags before the gate
            crate(p, 0.185, -0.86 + 0.016 * k, 0.215, -0.846 + 0.016 * k, 0, 0.030, tone("sand"), tone("sand"))


def build(sheet, level):
    p = Part(sheet, level)
    grounds(p)
    camp(p)
    towers(p)
    vehicles(p)
    rim(p)
    return p.done()
