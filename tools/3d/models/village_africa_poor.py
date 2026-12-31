"""The models village_africa_poor 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *


def thatched(p, x, y, r, eave, top, sides, turn, seed=0.0, plain_=False):
    """Cone of thatch laid in courses: each course stands a little out over the one below, the lowest hem hangs unevenly.
    plain_: a small roof, without the courses at level 1 and without its underside at level 0."""
    rise = top - eave
    if p.level == 2 or p.level == 1 and plain_:
        return lathe(p, x, y, [(r, eave), (0, top)], sides, "thatch", 0.42, seed % 0.5, turn=turn)
    rng = np.random.default_rng(int(seed * 97) + 5)
    hem = [(1 + rng.uniform(-0.035, 0.035), rng.uniform(-0.0035, 0.0035)) for _ in range(sides)]
    ring = [(math.cos(turn + 2 * math.pi * k / sides), math.sin(turn + 2 * math.pi * k / sides)) for k in range(sides)]

    def spot(k, share, z, free=0.0):
        f, w = hem[k % sides]
        c, d = ring[k % sides]
        f = 1 + (f - 1) * free
        return x + r * share * f * c, y + r * share * f * d, z + w * free

    # (radius and height at the foot, at the head) of the courses, as shares of the whole
    courses = ((1.0, 0.0, 0.60, 0.44, 0.52), (0.655, 0.405, 0.0, 1.0, 0.0))
    for i, (r0, z0, r1, z1, t0) in enumerate(courses):
        rows = (1.0, 0.5) if i == 0 else (0.62, 0.0)
        for k in range(sides):
            o = [spot(k, r0, eave + rise * z0, 1.0 - i * 0.6), spot(k + 1, r0, eave + rise * z0, 1.0 - i * 0.6),
                 spot(k + 1, r1, eave + rise * z1), spot(k, r1, eave + rise * z1)]
            s = [seed % 0.4 + 0.42 * (k + e) / sides + i * 0.13 for e in (0, 1, 1, 0)]
            n = 3 if r1 == 0 else 4
            p.face(o[:n], [p.sheet.uv("thatch", s[j], rows[j // 2]) for j in range(n)])
    if p.level:
        return
    # The bound tuft at the top, and the hem seen from below.
    lathe(p, x, y, [(r * 0.11, top - rise * 0.10), (0, top + 0.012)], 5, "hay", 0.05)
    if not plain_:
        lathe(p, x, y, [(r * 0.70, eave + rise * 0.12), (r * 0.985, eave - 0.001)], sides, "wood", 0.3, rows=(0.1, 0.3), turn=turn)


def round_hut(p, x, y, r=0.080, wall="mud", high=0.050, top=0.150, face=0, k=9):
    """Round house of mud with a deep thatch; face turns its door, 0 to the front."""
    L = p.level
    sides = (12, 7, 5)[L]
    turn = math.radians(face - 90) + math.pi / sides
    n = p.sheet.walls[wall][3]
    lathe(p, x, y, [(r, DEEP if L == 0 else -0.03), (r * 0.985, high)], sides, "plain", 0.94 / 16, (n + 0.03) / 16, turn=turn)
    out = r * (0.34 if L < 2 else 0.24)
    thatched(p, x, y, r + out, high - out * 0.50, top, sides, turn, abs(x * 3 + y * 5))
    if L == 2:
        return
    at, v = stand(x, y, face), -r * math.cos(math.pi / sides) - 0.003
    tall = high - 0.007
    skinned(p, [at(-0.015, v, 0.0), at(0.015, v, 0.0), at(0.015, v, tall), at(-0.015, v, tall)], cell("entries", k, 16))
    if L == 0:  # a mud step to sit on
        crate(p, -0.024, v - 0.012, 0.024, v + 0.006, -0.03, 0.006, "earth", "earth", at=at)


def store(p, x, y, r=0.030, wall="mats", foot=0.022, high=0.078, top=0.124):
    """Grain store on legs, woven or of mud, under a cap of thatch."""
    L, n = p.level, (8, 5, 4)[p.level]
    skin = dict(strip="mats", wide=0.22) if wall == "mats" else dict(strip="plain", wide=0.94 / 16, s=(p.sheet.walls[wall][3] + 0.03) / 16)
    if L:
        lathe(p, x, y, [(r * 0.85, -0.03), (r, high)], n, **skin)
    else:
        lathe(p, x, y, [(0, foot), (r * 0.78, foot), (r, high)], n, **skin)
        for k in range(4):
            a = math.pi * (k + 0.5) / 2
            q = x + r * 0.8 * math.cos(a), y + r * 0.8 * math.sin(a)
            rod(p, (*q, -0.03), (*q, foot + 0.003), 0.010, "wood")
    thatched(p, x, y, r * 1.5, high - 0.009, top, n, x * 9, abs(x * 4 + y * 7) + 0.1, True)


def thorns(p, points, high=0.026, wide=0.026, seed=3):
    """Fence of cut thorn bush heaped in a line: a low bank of brush with branches sticking out of it."""
    if p.level == 2:
        return
    rng, L = np.random.default_rng(seed), p.level
    way = []
    for a, b in zip(points, points[1:]):
        n = max(1, round(math.dist(a, b) / (0.050, 0.075)[L]))
        way += [along(a, b, k / n) for k in range(n)]
    way.append(points[-1])
    last = len(way) - 1
    tops = [high * (0.5 if i in (0, last) else rng.uniform(1.0, 1.25) if i % 2 else rng.uniform(0.62, 0.85)) for i in range(last + 1)]
    # The foot lines share their corners, so that the bank does not gape at a bend.
    sides = []
    for d in (1, -1):
        line = []
        for i, q in enumerate(way):
            a, b = way[max(i - 1, 0)], way[min(i + 1, last)]
            w = wide / 2 * rng.uniform(0.8, 1.2) * d / math.dist(a, b)
            line.append((q[0] + (b[1] - a[1]) * w, q[1] - (b[0] - a[0]) * w))
        sides.append(line)
    for i in range(last):
        a, b, long = way[i], way[i + 1], math.dist(way[i], way[i + 1]) * 1.2
        for (u, v), (e, f), s in (((sides[0][i], sides[0][i + 1]), (i, i + 1), 0.0), ((sides[1][i + 1], sides[1][i]), (i + 1, i), 0.43)):
            skinned(p, [(*u, -0.030), (*v, -0.030), (*way[f], tops[f]), (*way[e], tops[e])], ("thatch", long, s + 0.137 * i, (0.35, 1.0)))
        if L:
            continue
        # A branch, a thin blade with two sides.
        q, turn = along(a, b, rng.uniform(0.2, 0.8)), rng.uniform(0, 6.28)
        c, d = math.cos(turn), math.sin(turn)
        o = [(q[0] - d * 0.004, q[1] + c * 0.004, high * 0.4), (q[0] + d * 0.004, q[1] - c * 0.004, high * 0.4),
             (q[0] + c * wide * 0.7, q[1] + d * wide * 0.7, high * rng.uniform(1.25, 1.6))]
        uv = [p.sheet.uv("bark", 0.3 + e, t) for e, t in ((0, 0.9), (0.01, 0.9), (0.005, 0.2))]
        p.face(o, uv)
        p.face(o[::-1], uv[::-1])
    for i, u, v in ((0, 1, 0), (last, 0, 1)):  # its two ends
        p.face([(*sides[u][i], -0.030), (*sides[v][i], -0.030), (*way[i], tops[i])], [p.sheet.uv("thatch", 0.3 + e, t) for e, t in ((0, 1), (0.03, 1), (0.015, 0.4))])


def mud_wall(p, a, b, high=0.030, wide=0.012):
    """Low yard wall of mud, thinner at the top."""
    if p.level == 2:
        return
    c, d, e, f = *beside(a, b, wide / 2), *beside(b, a, wide / 2)
    g, h, i, j = *beside(a, b, wide * 0.3), *beside(b, a, wide * 0.3)
    foot, long = -0.05 if p.level == 0 else -0.03, math.dist(a, b)
    for (u, v), (w, x), size in (((c, d), (g, h), long), ((e, f), (i, j), long), ((d, e), (h, i), wide), ((f, c), (j, g), wide)):
        skinned(p, [(*u, foot), (*v, foot), (*x, high), (*w, high)], plain(p, "mud", size, high))
    skinned(p, [(*q, high) for q in (g, h, i, j)], plain(p, "mud", long, wide))


def acacia(p, x, y, high=0.135, r=0.085):
    """Flat-topped thorn tree."""
    if p.level == 2:
        return
    L, a = p.level, (x * 11 + y * 5) % 6.28
    c, d = math.cos(a), math.sin(a)
    if L:
        rod(p, (x, y, -0.03), (x + c * 0.012, y + d * 0.012, high * 0.85), 0.011, "bark")
        return lathe(p, x + c * 0.012, y + d * 0.012, [(0, high * 0.76), (r, high * 0.88), (0, high * 1.08)], 6, "leaves", 0.16, x % 1, turn=a)
    fork = x + c * 0.004, y + d * 0.004, high * 0.42
    rod(p, (x, y, -0.03), fork, 0.012, "bark")
    for s in (1, -1):
        rod(p, fork, (x + c * r * 0.45 * s, y + d * r * 0.45 * s, high * 0.84), 0.007, "bark")
    for s, size, z, n in ((0.42, 0.78, 0.0, 6), (-0.48, 0.64, -0.010, 6)):
        w = high * 0.82 + z
        lathe(p, x + c * r * s, y + d * r * s, [(0, w), (r * size, w + 0.010), (r * size * 0.70, w + 0.028), (0, w + 0.036)], n, "leaves", 0.14, x % 1 + s, turn=a * 3 + s)


def stones(p, at, places, r=0.0065):
    """Stones that hold the tin down; at gives the point of the roof for (u, v)."""
    if p.level == 2:
        return
    for i, q in enumerate(places if p.level == 0 else places[::2]):
        x, y, z = at(*q)
        size = r * (0.85 + 0.13 * (i * 5 % 4)) * (1 if p.level == 0 else 1.3)
        lathe(p, x, y, [(size, z - 0.003), (size * 0.7, z + size * 0.85)], 4, "concrete", 0.03, 0.1 + i * 0.17, turn=i * 1.3, cap="concrete")


def hearth(p, x, y, r=0.012):
    """Three stones and a blackened pot."""
    if p.level:
        return
    for k in range(3):
        a = 2.1 * k + 0.4
        lathe(p, x + r * math.cos(a), y + r * math.sin(a), [(0.006, -0.01), (0, 0.010)], 4, "concrete", 0.03, k * 0.2)
    lathe(p, x, y, [(0.006, 0.006), (0.011, 0.014), (0.008, 0.022)], 5, "coats", 0.05, 6.2 / 16, cap="steel")


def jars(p, places, r=0.008):
    for i, (x, y) in enumerate(places if p.level == 0 else ()):
        lathe(p, x, y, [(r * 0.6, -0.01), (r, 0.010), (r * 0.5, 0.019)], 5, "hide", 0.05, 0.05 + i * 0.09, cap="steel")


def mortar(p, x, y):
    """Wooden mortar with its pestle."""
    if p.level:
        return
    lathe(p, x, y, [(0.005, -0.01), (0.008, 0.018)], 5, "bark", 0.04, cap="wood")
    rod(p, (x, y, 0.012), (x + 0.008, y + 0.004, 0.050), 0.005, "wood")


def homestead(p):
    """Three round houses of one family about a swept yard, grain stores on legs, goats behind a thorn fence."""
    L = p.level
    patch(p, [(-0.14, -0.25), (0.11, -0.26), (0.24, -0.17), (0.27, 0.06), (0.20, 0.22), (-0.02, 0.26), (-0.21, 0.21), (-0.27, 0.02), (-0.24, -0.15)], "earth")
    round_hut(p, -0.115, 0.105, 0.084, "mud", 0.054, 0.176, 22)
    round_hut(p, 0.125, 0.115, 0.068, "limewash", 0.050, 0.150, -28)
    round_hut(p, 0.165, -0.085, 0.050, "mud", 0.044, 0.116, -80, 10)
    store(p, 0.015, 0.045, 0.030)
    store(p, -0.205, -0.030, 0.026, "laterite", top=0.112, high=0.070)
    # A low mud wall joins the two large houses, thorn bush closes the rest; the way in is at the front.
    mud_wall(p, (-0.030, 0.165), (0.062, 0.168), 0.030)
    thorns(p, [(0.205, -0.035), (0.225, 0.010), (0.205, 0.060)], seed=6)
    thorns(p, [(0.150, -0.150), (0.085, -0.205), (0.030, -0.215)], seed=4)
    kraal = [(-0.040, -0.100), (-0.045, -0.205), (-0.130, -0.225), (-0.205, -0.170), (-0.205, -0.085), (-0.120, -0.068)]
    thorns(p, kraal, seed=8)
    with grown(p, (-0.125, -0.145), f=0.72):
        herd(p, -0.175, -0.175, -0.135, -0.115, 1, 2, 5)
        herd(p, -0.110, -0.190, -0.075, -0.110, 2 if L == 0 else 1, 0, 9)
    acacia(p, 0.252, 0.020, 0.165, 0.076)
    hearth(p, 0.070, -0.030)
    mortar(p, 0.030, -0.015)
    jars(p, ((0.092, -0.052), (0.098, -0.032)))
    if L == 0:
        patch(p, [(-0.055, -0.040), (0.005, -0.050), (0.012, -0.005), (-0.048, 0.005)], "mats", 0.003, edge=False)
        woodpile(p, (-0.020, 0.140, 0.040, 0.158), 0.020)


def tin_house(p):
    """Mud-brick house with a room added on, its tin held down with stones; open kitchen, a round store, maize and a mango tree."""
    L = p.level
    main, room = (-0.205, 0.015, 0.060, 0.125), (-0.205, -0.085, -0.115, 0.015)
    patch(p, [(-0.21, -0.20), (-0.08, -0.23), (0.05, -0.21), (0.24, -0.07), (0.26, 0.06), (0.20, 0.18), (-0.04, 0.20), (-0.20, 0.17), (-0.25, 0.05), (-0.25, -0.12)], "earth")
    eave, rise = 0.058, 0.30
    ridge = house(p, main, "laterite", "rust", rise=rise, high=eave, lip=0.014)
    leanto(p, room, "f", 0.044, eave, "mud", "tin", blank="f")
    door(p, main, "f", 0.52, 3)
    door(p, main, "f", 0.84, 9, high=0.044)
    picture(p, room, "f", 0.5, 0.0, 0.028, 0.040, cell("entries", 2, 16))
    window(p, main, "f", 0.68, 0.022, 13, 0.024, 0.022)
    m = (main[1] + main[3]) / 2

    def roof(x, y):
        return x, y, ridge - abs(y - m) * rise * 2 + 0.0015

    def sheet_(x0, x1, y0, y1, cover):
        """A newer or older sheet laid over the roof."""
        if L < 2:
            o = [roof(x0, y0), roof(x1, y0), roof(x1, y1), roof(x0, y1)]
            covered(p, o if y0 < m else o[2:] + o[:2], cover)

    sheet_(-0.060, 0.000, 0.004, 0.055, "tin")
    sheet_(-0.150, -0.085, 0.078, 0.130, "tin")
    stones(p, roof, [(-0.190, 0.020), (-0.120, 0.034), (-0.055, 0.012), (0.005, 0.030), (0.055, 0.014), (-0.160, 0.058), (-0.030, 0.060), (0.040, 0.056),
                     (0.050, 0.120), (-0.020, 0.104), (-0.090, 0.124), (-0.180, 0.110)])
    stones(p, lambda x, y: (x, y, 0.044 + (y - room[1]) * 0.14 + 0.001), [(-0.195, -0.070), (-0.125, -0.074), (-0.160, -0.030)])
    # Kitchen: a roof of old thatch on crooked posts, mud wall on the weather side.
    kitchen = (0.115, -0.045, 0.215, 0.040)
    shelter(p, kitchen, 0.046, 0.082)
    hearth(p, 0.150, 0.000, 0.013)
    woodpile(p, (0.170, 0.012, 0.208, 0.028), 0.022)
    round_hut(p, 0.150, 0.130, 0.038, "mud", 0.052, 0.112, -20, 14)
    # Yard: a water drum, mortar, washing, grain drying on a mat.
    if L == 0:
        tank(p, 0.083, 0.010, -0.02, "blue", 0.010, 0.044)
    jars(p, ((0.128, -0.022), (0.198, -0.026)))
    mortar(p, 0.092, -0.030)
    laundry(p, (-0.085, -0.050), (0.040, -0.085), seed=1)
    patch(p, [(-0.075, -0.150), (0.000, -0.160), (0.006, -0.110), (-0.069, -0.100)], "hay", 0.003, edge=False)
    beds(p, (0.060, -0.205, 0.205, -0.095), (3, 1, 3), turn=True)
    thorns(p, [(0.052, -0.222), (0.215, -0.222), (0.226, -0.090)], 0.020, 0.022)
    tree(p, -0.165, -0.160, 0.062, 2)
    if L == 1:  # a second bough, or the crown is a mere gem
        lathe(p, -0.132, -0.176, [(0.030, 0.048), (0.036, 0.082), (0, 0.112)], 5, "leaves", 0.1, 0.4)
    if L == 0:
        shrub(p, -0.235, 0.040, 0.020)
        with grown(p, (0.0, 0.17), f=0.7):
            herd(p, -0.120, 0.160, -0.020, 0.190, 2, 0, 3)
        palm_tree(p, 0.045, 0.165, 0.050, 0.046)  # bananas behind the house
        palm_tree(p, 0.078, 0.150, 0.040, 0.040)


def shelter(p, box, low, high):
    """Open hut for cooking: four posts under a hipped thatch, a low mud wall at the back."""
    x0, y0, x1, y1 = box
    if p.level == 2:
        crate(p, x0 + 0.01, y0 + 0.01, x1 - 0.01, y1 - 0.01, -0.03, low, "earth")
        return hip_roof(p, box, low, high, "thatch", hip=0.8)
    hip_roof(p, box, low, high, "thatch", lip=0.012, hip=0.8)
    z, d = low - (high - low) / (y1 - y0) * 2 * 0.012 - 0.0005, 0.012
    skinned(p, [(x0 - d, y1 + d, z), (x1 + d, y1 + d, z), (x1 + d, y0 - d, z), (x0 - d, y0 - d, z)], ("wood", 0.1, 0.2))
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        rod(p, (x, y, -0.03), (x + 0.002, y, z), 0.009, "wood")
    mud_wall(p, (x0, y1 - 0.004), (x1, y1 - 0.004), 0.022)


def build(variant):
    """Country people's homes south of the Sahara, from the end of the war to about 1990: the old homestead, then tin on mud brick."""
    def one(sheet, level):
        p = Part(sheet, level)
        (homestead, tin_house)[variant - 1](p)
        return p.done()
    return one
