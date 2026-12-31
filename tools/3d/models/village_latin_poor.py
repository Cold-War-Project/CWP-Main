"""The models village_latin_poor 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *


# ---------------------------------------------------------------- plants

def maize(p, places, high=0.050):
    """Single maize plants: a stalk with hanging leaves and a pale tassel."""
    if p.level == 2:
        return
    for i, (x, y) in enumerate(places if p.level == 0 else [q for i, q in enumerate(places) if i % 3 != i // 3 % 3]):
        turn, tall = i * 2.4 + x * 9, high * (0.86 + 0.09 * (i * 5 % 4))
        if p.level == 0:
            lathe(p, x, y, [(0.0035, -0.02), (0, tall * 1.18)], 3, "hay", 0.02, i * 0.1, turn=turn)
        for k in range(i % 2, (5, 3)[p.level]):
            a = turn + k * (1.75 if p.level == 0 else 2.1)
            z, out, up, w = (tall * (0.10 + 0.15 * k), 0.026 - 0.002 * k, tall * 0.30, 0.0060) if p.level == 0 else (-0.01, 0.022 - 0.006 * k, tall * (0.80 + 0.18 * k), 0.0120)
            c, d = math.cos(a), math.sin(a)
            o = [(x - d * w, y + c * w, z), (x + d * w, y - c * w, z), (x + c * out, y + d * out, z + up)]
            uv = [p.sheet.uv("palm", 0.1 * k + u, t) for u, t in ((0, 0.8), (0.01, 0.8), (0.005, 0.1))]
            p.face(o, uv)
            # A hair apart: finish() drops a face that has all its corners in common with another.
            p.face([(q[0] + c * 0.0005, q[1] + d * 0.0005, q[2]) for q in o[::-1]], uv[::-1])


def banana(p, x, y, high=0.060, size=0.056, n=7):
    """Banana plant: a thick green stem under broad leaves that rise and then hang over."""
    if p.level == 2:
        return
    L, turn = p.level, x * 31 + y * 17
    lathe(p, x, y, [(0.0085, -0.03), (0.0050, high)], 3, "palm", 0.02, 0.2, turn=turn)
    n = n if L == 0 else 5
    for k in range(n):
        a = turn + 2 * math.pi * k / n
        long = size * (0.84 + 0.10 * (k * 3 % 4))
        c, d, w = math.cos(a), math.sin(a), size * (0.20 if L == 0 else 0.26)
        lift = high * (0.30 + 0.12 * (k % 3))

        def spot(u, v, z):
            return x + c * u - d * v, y + d * u + c * v, z

        root, tip = spot(0.002, 0, high * 0.94), spot(long, 0, high + lift * 0.15 - long * 0.16)
        left, right = spot(long * 0.52, w, high + lift), spot(long * 0.52, -w, high + lift)
        s = 0.07 * k
        uv = [p.sheet.uv("palm", s + u, t) for u, t in ((0, 0.45), (0.025, 0.85), (0.05, 0.45), (0.025, 0.05))]
        for i, j, m in ((0, 1, 3), (1, 2, 3)):  # the leaf breaks over at its widest place
            o, t = [(root, right, tip, left)[q] for q in (i, j, m)], [uv[q] for q in (i, j, m)]
            p.face(o, t)
            if L == 0:
                p.face([(q[0], q[1], q[2] - 0.0006) for q in o[::-1]], t[::-1])


def agave(p, x, y, r=0.020, high=0.026):
    if p.level:
        return
    for k in range(7):
        a, b = x * 40 + k * 0.898, 0.36
        o = [(x + r * 0.35 * math.cos(a - b), y + r * 0.35 * math.sin(a - b), -0.004), (x + r * 0.35 * math.cos(a + b), y + r * 0.35 * math.sin(a + b), -0.004),
             (x + r * math.cos(a), y + r * math.sin(a), high * (0.75 + 0.25 * (k % 2)))]
        uv = [p.sheet.uv("conifer", 0.1 * k + u, t) for u, t in ((0, 0.6), (0.01, 0.6), (0.005, 0.05))]
        p.face(o, uv)
        p.face([(q[0] - 0.0005 * math.cos(a), q[1] - 0.0005 * math.sin(a), q[2]) for q in o[::-1]], uv[::-1])


def nopal(p, x, y, turn=0.0):
    """Prickly pear: flat pads that grow out of one another."""
    if p.level == 2:
        return
    # Sideways, height of the middle, size, lean.
    pads = ((0.000, 0.014, 0.017, 0), (-0.015, 0.038, 0.015, 35), (0.014, 0.040, 0.014, -30), (-0.027, 0.060, 0.011, 40), (0.000, 0.062, 0.012, -5), (0.027, 0.060, 0.010, -40))
    for i, (u, z, r, lean) in enumerate(pads if p.level == 0 else ((0, 0.018, 0.021, 0), (-0.014, 0.050, 0.018, 30), (0.013, 0.050, 0.016, -30))):
        at, b = stand(x, y, turn + (i % 3 - 1) * 14), math.radians(lean)
        ring = [(math.cos(math.pi * (k + 0.5) / 3), math.sin(math.pi * (k + 0.5) / 3)) for k in range(6)]
        for side in (1, -1):
            p.face([at(u + r * (0.8 * c * math.cos(b) - 1.15 * d * math.sin(b)), -0.0007 * side, z + r * (1.15 * d * math.cos(b) + 0.8 * c * math.sin(b))) for c, d in ring[::side]],
                   [p.sheet.uv("leaves", 0.13 * i + 0.012 * c, 0.42 - 0.38 * d) for c, d in ring[::side]])


# ---------------------------------------------------------------- yard

def sticks(p, points, high=0.036, seed=1):
    """Fence of sticks set side by side in the ground, their tops uneven, held by one lying rail."""
    if p.level == 2:
        return
    rng, L = np.random.default_rng(seed), p.level
    for a, b in zip(points, points[1:]):
        long = math.dist(a, b)
        n = max(1, round(long / (0.021, 0.085)[L]))
        for i in range(n):
            c, d = along(a, b, i / n), along(a, b, (i + 1) / n)
            tops = [high * rng.uniform(0.74, 1.16) for _ in range(2)] if L == 0 else (high * 0.92, high * 0.92)
            strip, _, s, rows = plain(p, "planks", 0.03, high)
            s += rng.uniform(0, 0.030)
            wide = 0.020 if L == 0 else 0.055
            s = min(s, 15 / 16 - wide)
            for (u, v), (e, f) in ((beside(c, d, 0.0006), tops), (beside(d, c, 0.0006), tops[::-1])):
                skinned(p, [(*u, -0.03), (*v, -0.03), (*v, f), (*u, e)], (strip, wide, s, rows))
        if L == 0:
            for u, v in (beside(a, b, 0.0022), beside(b, a, 0.0022)):
                upright(p, u, v, high * 0.60, high * 0.60 + 0.005, ("wood", 0.2, 0.3, (0.1, 0.4)))


def oven(p, x, y, turn=0.0, r=0.026):
    """Clay oven on a plinth of adobe, its mouth black with soot."""
    if p.level == 2:
        return
    at, L, n = stand(x, y, turn), p.level, (8, 5)[p.level]
    top, k = 0.018, p.sheet.walls["lime"][3]
    d = r + 0.004
    adobe = plain(p, "adobe", 2 * d, 0.03)
    crate(p, -d, -d - 0.006, d, d, -0.03, top, adobe, adobe, at=at)
    profile = [(r, top), (r * 0.92, top + r * 0.62), (r * 0.52, top + r * 1.12), (0, top + r * 1.26)] if L == 0 else [(r, top), (r * 0.80, top + r * 0.85), (0, top + r * 1.26)]
    lathe(p, x, y, profile, n, "plain", 0.94 / 16, (k + 0.03) / 16, turn=math.radians(turn - 90) + math.pi / n)
    v = -r * math.cos(math.pi / n) - 0.002
    skinned(p, [at(-0.011, v, top), at(0.011, v, top), at(0.010, v + 0.001, top + 0.017), at(-0.010, v + 0.001, top + 0.017)], ("arches", 0.60 / 8, 5.20 / 8, (0.22, 0.98)))
    if L == 0:
        rod(p, at(r + 0.012, -d, -0.01), at(r + 0.004, 0.004, 0.066), 0.004, "wood")  # the peel leans on it


def stove(p, box, high=0.022):
    """Cooking bench with two pots."""
    if p.level:
        return
    x0, y0, x1, y1 = box
    crate(p, *box, -0.03, high, plain(p, "adobe", 0.04, high), dark(p))
    for f in (0.28, 0.72):
        lathe(p, x0 + (x1 - x0) * f, (y0 + y1) / 2, [(0.006, high), (0.008, high + 0.010)], 5, "coats", 0.05, 6.2 / 16, cap="steel")


def canoe(p, x, y, turn, long=0.105, wide=0.018, high=0.013):
    """Dugout drawn up on land."""
    if p.level == 2:
        return
    at, m, h = stand(x, y, turn), long / 2, wide / 2
    rim = [(-m, 0), (-m * 0.55, -h), (m * 0.55, -h), (m, 0), (m * 0.55, h), (-m * 0.55, h)]
    keel = [(-m * 0.8, 0), (-m * 0.55, -h * 0.5), (m * 0.55, -h * 0.5), (m * 0.8, 0), (m * 0.55, h * 0.5), (-m * 0.55, h * 0.5)]
    for i in range(6):
        j = (i + 1) % 6
        skinned(p, [at(*keel[i], -0.003), at(*keel[j], -0.003), at(*rim[j], high), at(*rim[i], high)], ("bark", 0.10, 0.1 + i * 0.12, (0.1, 0.7)))
    p.face([at(*q, high) for q in rim], [p.sheet.uv("wood", 0.4 + q[0] * 0.8, 0.7 + q[1] * 12) for q in rim])
    if p.level < 2:
        inner = [(u * 0.84, v * 0.66) for u, v in rim]
        p.face([at(*q, high + 0.0006) for q in inner], [p.sheet.uv("doors", 940 / 1024 + 0.01 + q[0] * 0.1, 0.7 + q[1] * 10) for q in inner])


def hammock(p, a, b, z, drop=0.018, wide=0.020, k=9):
    """Hangs between two posts, seen from above and below."""
    if p.level == 2:
        return
    n = 4 if p.level == 0 else 2
    strip, repeat, s, _ = cell("cloth", k, 16)

    def spot(f, way):
        q = along(a, b, f)
        c, _ = beside(a, b, way * wide / 2 * math.sin(math.pi * min(max(f, 0.06), 0.94)))
        o = c[0] - a[0], c[1] - a[1]
        return q[0] + o[0], q[1] + o[1], z - drop * (1 - (2 * f - 1) ** 2)

    for i in range(n):
        f, g = i / n, (i + 1) / n
        slab(p, [spot(f, 1), spot(g, 1), spot(g, -1), spot(f, -1)], (strip, repeat / n, s + repeat * f))


# ---------------------------------------------------------------- the adobe house

def old_roof(p, box, eave, ridge, cover, wall, sag=0.011, lip=0.012):
    """Gabled roof along x whose beams have given way: ridge and eaves hang through in the middle."""
    if p.level == 2:
        return gable_roof(p, box, eave, ridge, cover, wall)
    x0, y0, x1, y1 = box
    m, xm, slope = (y0 + y1) / 2, x0 + (x1 - x0) * 0.56, (ridge - eave) / (y1 - y0) * 2
    low = eave - slope * lip
    stops = ((x0 - lip, 0.0), (xm, 1.0), (x1 + lip, 0.0))
    for (a, u), (b, v) in zip(stops, stops[1:]):
        covered(p, [(a, y0 - lip, low - u * 0.002), (b, y0 - lip, low - v * 0.002), (b, m, ridge - v * sag), (a, m, ridge - u * sag)], cover)
        covered(p, [(b, y1 + lip, low - v * 0.002), (a, y1 + lip, low - u * 0.002), (a, m, ridge - u * sag), (b, m, ridge - v * sag)], cover)
        for s in (1, -1) if p.level == 0 else ():  # tiles laid along the ridge
            c, d = ((a, u), (b, v)) if s > 0 else ((b, v), (a, u))
            covered(p, [(c[0], m - s * 0.007, ridge - c[1] * sag - 0.002), (d[0], m - s * 0.007, ridge - d[1] * sag - 0.002), (d[0], m, ridge - d[1] * sag + 0.005), (c[0], m, ridge - c[1] * sag + 0.005)], "oldtile", (0.0, 0.25))
    triangle(p, [(x1, y0, eave), (x1, y1, eave), (x1, m, ridge)], wall)
    triangle(p, [(x0, y1, eave), (x0, y0, eave), (x0, m, ridge)], wall)
    if p.level == 0:  # underside of the verges
        for a, b in ((x0 - lip, x0), (x1, x1 + lip)):
            for c, d, z, w in ((y0 - lip, m, low, ridge), (m, y1 + lip, ridge, low)):
                skinned(p, [(a, d, w - 0.001), (b, d, w - 0.001), (b, c, z - 0.001), (a, c, z - 0.001)], ("wood", 0.05, 0.3))


def adobe_house(p):
    """Adobe under old clay tiles, a whitewashed room built on to the front, open kitchen at the end, oven, maize and a stick fence."""
    L = p.level
    main, room = (-0.200, 0.010, 0.060, 0.120), (-0.193, -0.105, -0.105, 0.046)
    patch(p, [(-0.24, -0.20), (0.02, -0.23), (0.20, -0.21), (0.285, -0.06), (0.29, 0.17), (0.16, 0.215), (-0.12, 0.205), (-0.24, 0.15), (-0.265, -0.03)], "earth", turn=True)
    eave, ridge = 0.060, 0.108
    if L == 0:
        crate(p, *main, DEEP, 0.0, "concrete")
    walls(p, main, 0.0 if L == 0 else -0.03, eave, "adobe", blank="r")
    old_roof(p, main, eave, ridge, "oldtile", "adobe")
    house(p, room, "lime", "tile", turn=True, rise=0.42, high=0.054, blank="frbl")
    door(p, main, "f", 0.60, 3)
    door(p, main, "f", 0.88, 9, high=0.046)
    window(p, room, "f", 0.5, 0.018, 7, 0.028, 0.026)
    window(p, room, "l", 0.70, 0.018, 13, 0.030, 0.026)
    picture(p, room, "r", 0.36, 0.0, 0.028, 0.044, cell("entries", 2, 16))
    # Kitchen: posts, rusty sheets, a wall of sticks to the weather side.
    kitchen = (0.060, 0.022, 0.142, 0.112)
    if L < 2:
        leanto(p, kitchen, "r", 0.048, 0.068, None, "rust", open=True)
        for a, b in (((0.140, 0.110), (0.060, 0.110)), ((0.060, 0.109), (0.140, 0.109))):
            upright(p, a, b, -0.03, 0.050, plain(p, "planks", 0.08))
    else:
        leanto(p, kitchen, "r", 0.048, 0.060, "planks", "rust", blank="r")
    stove(p, (0.070, 0.076, 0.112, 0.100))
    oven(p, 0.080, -0.088, -28, 0.030)
    woodpile(p, (0.122, -0.070, 0.176, -0.050), 0.024)
    # Maize between the kitchen and the fence.
    beds(p, (0.172, -0.020, 0.268, 0.160), (2,))
    maize(p, [(0.190 + 0.030 * i + 0.005 * (j % 2), -0.006 + 0.030 * j) for j in range(6) for i in range(3)])
    sticks(p, [(-0.240, -0.180), (-0.070, -0.205)], seed=2)
    sticks(p, [(0.010, -0.212), (0.190, -0.192), (0.274, -0.055), (0.280, 0.165)], seed=5)
    tree(p, -0.165, 0.172, 0.062, 1)
    nopal(p, -0.222, -0.140, -40)
    agave(p, -0.045, -0.188)
    agave(p, 0.248, -0.052)
    laundry(p, (-0.075, -0.120), (0.020, -0.150), seed=5)
    if L == 1:  # poles for the washing, or the cloths hang on nothing
        for q in ((-0.075, -0.120), (0.020, -0.150)):
            rod(p, (*q, -0.03), (*q, 0.036), 0.006, "wood")
    if L == 0:
        lathe(p, -0.084, -0.014, [(0.006, -0.01), (0.010, 0.012), (0.005, 0.023)], 5, "hide", 0.05, 0.05, cap="steel")  # water jar
        with grown(p, (0.185, -0.140), f=0.62):  # a goat
            herd(p, 0.183, -0.142, 0.187, -0.138, 1, 2, 2)
    outhouse(p, 0.030, 0.172, 160)


# ---------------------------------------------------------------- the plank house

def plank_house(p):
    """Painted boards on low posts for the wet lowlands: gable and porch to the front, kitchen at the side, bananas about it."""
    L, floor, eave = p.level, 0.034, 0.094
    main, porch, kitchen = (-0.115, -0.060, 0.035, 0.120), (-0.115, -0.128, 0.035, -0.060), (0.035, 0.020, 0.112, 0.112)
    patch(p, [(-0.19, -0.22), (0.02, -0.25), (0.20, -0.20), (0.255, -0.05), (0.24, 0.13), (0.10, 0.20), (-0.14, 0.20), (-0.245, 0.09), (-0.26, -0.09)], "earth", turn=True)
    patch(p, [(0.10, -0.175), (0.20, -0.18), (0.235, -0.04), (0.22, 0.115), (0.13, 0.115)], "pasture", 0.002, edge=False)
    ridge = eave + 0.066
    walls(p, main, floor, eave, "paintplanks", blank="b")
    gable_roof(p, main, eave, ridge, "tin", "paintplanks", True, 0.014)
    wood = ("wood", 0.1, 0.2)
    if L == 2:
        crate(p, *main, -0.03, floor, ("bark", 0.12, 0.1, (0.6, 0.95)))  # the shade under the floor
        leanto(p, porch, "f", 0.080, eave, "planks", "rust", blank="f")
        return leanto(p, kitchen, "r", 0.076, 0.090, "planks", "rust")
    # One floor under house and porch, its edge a beam.
    deck = (porch[0], porch[1], main[2], main[3])
    crate(p, *deck, floor - 0.006, floor, ("wood", 0.3, 0.1, (0.1, 0.5)), under=wood)
    skinned(p, [(porch[0], porch[1], floor), (porch[2], porch[1], floor), (porch[2], porch[3], floor), (porch[0], porch[3], floor)], ("planks", 0.12, 0.02, (0.72, 0.96)))
    ys = (-0.123, -0.057, 0.030, 0.115) if L == 0 else (-0.123, 0.115)
    for x in (-0.110, -0.040, 0.030) if L == 0 else (-0.110, 0.030):
        for y in ys:
            rod(p, (x, y, -0.03), (x, y, floor - 0.005), 0.010, "bark")
    # Porch: its roof leans on the gable wall.
    low, high = 0.078, 0.094
    o = [(porch[0] - 0.010, porch[1] - 0.010, low - 0.002), (porch[2] + 0.010, porch[1] - 0.010, low - 0.002), (porch[2] + 0.010, porch[3], high), (porch[0] - 0.010, porch[3], high)]
    covered(p, o, "rust")
    skinned(p, [(q[0], q[1], q[2] - 0.001) for q in (o[1], o[0], o[3], o[2])], wood)
    for x in (-0.111, -0.012, 0.031) if L == 0 else (-0.111, 0.031):
        rod(p, (x, porch[1] + 0.005, floor), (x, porch[1] + 0.005, low), 0.008, "wood")
    picture(p, main, "f", 0.66, floor, 0.030, 0.046, cell("entries", 3, 16))
    window(p, main, "f", 0.5, ridge - 0.050, 14, 0.026, 0.018)
    # Two boards for steps.
    if L == 0:
        for k in range(3):
            z = floor * (k + 1) / 4
            crate(p, -0.034, porch[1] - 0.034 + k * 0.011, 0.000, porch[1] - 0.020 + k * 0.011, z - 0.005, z, "wood", "wood", under="wood")
        for x in (-0.034, 0.000):
            rod(p, (x, porch[1] - 0.036, -0.01), (x, porch[1], floor - 0.002), 0.007, "wood")
    else:
        crate(p, -0.034, porch[1] - 0.024, 0.000, porch[1], -0.03, floor * 0.5, "wood", "wood", "b")
    # Kitchen on posts of its own, bare boards.
    x0, y0, x1, y1 = kitchen
    a, b = 0.078, 0.090
    skinned(p, [(x1, y0, floor - 0.004), (x1, y1, floor - 0.004), (x1, y1, a), (x1, y0, a)], ("planks", 1 / 16, 2 / 16))
    for y, way in ((y0, 1), (y1, -1)):
        q = [(x0, y, floor - 0.004), (x1, y, floor - 0.004), (x1, y, a), (x0, y, b)]
        strip, repeat, s, (t0, t1) = plain(p, "planks", x1 - x0, 0.06)
        uv = [p.sheet.uv(strip, *c) for c in ((s, t1), (s + repeat, t1), (s + repeat, t0 + 0.15), (s, t0))]
        p.face(q[::way], uv[::way])
    skinned(p, [(x0, y1, floor - 0.004), (x1, y1, floor - 0.004), (x1, y0, floor - 0.004), (x0, y0, floor - 0.004)], wood)
    o = [(x1 + 0.010, y0 - 0.008, a - 0.002), (x1 + 0.010, y1 + 0.008, a - 0.002), (x0, y1 + 0.008, b), (x0, y0 - 0.008, b)]
    covered(p, o, "rust")
    if L == 0:
        skinned(p, [(q[0], q[1], q[2] - 0.001) for q in (o[1], o[0], o[3], o[2])], wood)
    for y in (y0 + 0.005, y1 - 0.005):
        rod(p, (x1 - 0.005, y, -0.03), (x1 - 0.005, y, floor - 0.003), 0.010, "bark")
    picture(p, kitchen, "f", 0.45, floor + 0.014, 0.030, 0.022, cell("panes", 10, 16))
    stack(p, 0.092, 0.092, 0.070, 0.116, "stone", 0.005)
    # Newer and older sheets on the main roof.
    m, slope = (main[0] + main[2]) / 2, (ridge - eave) / (main[2] - main[0]) * 2

    def sheet_(x_, u, v, y, w, cover="rust"):
        s = 1 if x_ > m else -1
        q = [(m + s * u, y, ridge - u * slope + 0.0014), (m + s * u, w, ridge - u * slope + 0.0014), (m + s * v, w, ridge - v * slope + 0.0014), (m + s * v, y, ridge - v * slope + 0.0014)]
        covered(p, q if s > 0 else [q[1], q[0], q[3], q[2]], cover)

    sheet_(-1, 0.086, 0.030, 0.012, 0.062)
    sheet_(1, 0.086, 0.004, -0.050, 0.000)
    sheet_(1, 0.050, 0.006, 0.064, 0.112)
    # Rain barrel under the gutter, with the pipe that fills it.
    if L == 0:
        x = main[0] - 0.017
        rod(p, (x, main[1] - 0.010, 0.080), (x, main[3] + 0.010, 0.082), 0.006, "silo")
        rod(p, (x, 0.010, 0.080), (x - 0.006, 0.010, 0.040), 0.005, "silo")
    tank(p, -0.144, 0.010, -0.01, "drum", 0.014, 0.046)
    canoe(p, -0.185, -0.120, 65)
    # Bananas in clumps, a coconut palm, cassava.
    for x, y, tall, size in ((0.165, -0.080, 0.072, 0.062), (0.205, -0.030, 0.058, 0.054), (0.150, -0.140, 0.048, 0.050), (-0.175, 0.150, 0.066, 0.058), (-0.215, 0.120, 0.046, 0.046), (0.232, -0.085, 0.044, 0.044))[:6 if L == 0 else 3]:
        banana(p, x, y, tall, size)
    palm_tree(p, -0.195, 0.070, 0.185, 0.078)
    rod(p, (-0.205, -0.046, -0.03), (-0.205, -0.046, 0.052), 0.008, "wood")
    hammock(p, (-0.197, 0.066), (-0.205, -0.044), 0.046, 0.024, 0.030)
    beds(p, (0.135, 0.030, 0.225, 0.110), (1, 6, 1))
    tree(p, 0.075, 0.172, 0.060, 4)  # mango
    if L == 0:
        # On the porch a rail beside the steps and a bench against the wall.
        for u, v in (((0.002, porch[1] + 0.004), (0.031, porch[1] + 0.004)), ((0.031, porch[1] + 0.005), (0.002, porch[1] + 0.005))):
            upright(p, u, v, floor + 0.016, floor + 0.020, ("wood", 0.1, 0.3, (0.1, 0.4)))
        crate(p, -0.105, porch[3] - 0.014, -0.045, porch[3] - 0.003, floor, floor + 0.013, "wood", "wood", "b")
        woodpile(p, (0.050, -0.030, 0.100, -0.012), 0.022)
        laundry(p, (-0.110, 0.165), (0.010, 0.165), seed=2)
        shrub(p, 0.060, -0.185, 0.018)


def build(variant):
    """Smallholders' and labourers' homes from Mexico to the Paraná, 1946 to about 1990: adobe for the dry uplands, boards for the hot lowlands."""
    def one(sheet, level):
        p = Part(sheet, level)
        (adobe_house, plank_house)[variant - 1](p)
        return p.done()
    return one
