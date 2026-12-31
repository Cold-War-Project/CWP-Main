"""The models village_africa_mid 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *


def tint(k, wide=0.05):
    """Skin of one plain colour of the strip cloth."""
    return "cloth", min(wide, 0.04), (k + 0.2) / 16


def rooms(p, box, wall, cover, high, rise, turn=False, blank="", skip="", front=0.0):
    """villages.house for a wing: leaves out the walls that stand inside the other part; front: how far the roof stops behind the
    front wall. Returns the height of the ridge."""
    if p.level == 0:
        crate(p, *box, DEEP, 0.0, "concrete", skip=skip)
    walls(p, box, 0.0 if p.level == 0 else -0.03, high, wall, blank=blank, skip=skip)
    ridge = high + rise * (box[2] - box[0] if turn else box[3] - box[1])
    gable_roof(p, (box[0], box[1] + front, *box[2:]), high, ridge, cover, wall, turn)
    return ridge


def mend(p, box, ridge, rise, places, turn=False):
    """Sheets of another age on a pitched roof. places: (from, to along the ridge, from, to down the slope 0..1, front or back, cover)."""
    if p.level == 2:
        return
    x0, y0, x1, y1 = box
    m, half = ((x0 + x1) / 2, (x1 - x0) / 2) if turn else ((y0 + y1) / 2, (y1 - y0) / 2)
    for a, b, high, low, way, cover in places if p.level == 0 else places[:2]:
        z = [ridge - f * half * 2 * rise + 0.0014 for f in (low, high)]
        v = [m - way * f * half for f in (low, high)]
        if turn:  # way 1 is the slope to the left
            o = [(v[0], b, z[0]), (v[0], a, z[0]), (v[1], a, z[1]), (v[1], b, z[1])]
        else:
            o = [(a, v[0], z[0]), (b, v[0], z[0]), (b, v[1], z[1]), (a, v[1], z[1])]
        covered(p, o if way > 0 else [o[1], o[0], o[3], o[2]], cover)


def low_wall(p, a, b, z, high=0.022, skin="screen"):
    """Pierced blocks between the posts of a veranda, with a coping."""
    if p.level == 2:
        return
    c, d, e, f = *beside(a, b, 0.0025), *beside(b, a, 0.0025)
    for u, v in ((c, d), (e, f)):
        upright(p, u, v, z, z + high, (skin, math.dist(a, b) * 1.0, 0.0))
    skinned(p, [(*q, z + high) for q in (c, d, e, f)], ("concrete", 0.1, 0.1, (0.05, 0.4)))


def posts(p, places, z0, z1, w=0.008, strip="wood"):
    for x, y in places:
        rod(p, (x, y, z0), (x, y, z1), w, strip)


def mango(p, x, y, size=0.06, fruit=True):
    """Broad, dense crown in several domes on a short trunk; fruit hangs at its hem."""
    if p.level == 2:
        return
    a, L = (x * 9 + y * 4) % 6.28, p.level
    domes = ((0.0, 0.0, 1.0, 0.0), (0.62, 0.0, 0.72, -0.10), (0.58, 2.4, 0.66, 0.02))[:3 - L]
    if L == 0:
        lathe(p, x, y, [(size * 0.16, -0.03), (size * 0.12, size * 0.85)], 4, "bark", 0.03)
    else:  # upright, because Part.done runs its edges on down into the ground
        lathe(p, x, y, [(size * 0.15, -0.03), (size * 0.15, size * 0.7)], 3, "bark", 0.03)
    for i, (out, way, r, lift) in enumerate(domes):
        r *= size
        c, d = x + size * out * math.cos(a + way), y + size * out * math.sin(a + way)
        z = size * (0.55 + lift)
        shape = [(r * 0.55, z), (r, z + r * 0.45), (r * 0.72, z + r * 1.0), (0, z + r * 1.28)]
        if L and i:
            shape = [(0, z), (r, z + r * 0.5), (0, z + r * 1.2)]
        elif L:
            shape[0] = 0, z
        lathe(p, c, d, shape, (7 if i == 0 else 6) if L == 0 else 5, "leaves", 0.14, (x + i * 0.31) % 1, turn=a + i)
    for k in range(6 if fruit and L == 0 else 0):
        # On the largest dome, on the side away from the other two.
        w, t = a + 2.6 + k * 0.72, (0.15, 0.7, 0.4)[k % 3]
        r = size * (0.99 - 0.24 * t)
        f, g, z = x + r * math.cos(w), y + r * math.sin(w), size * (1.0 + 0.55 * t) - 0.006
        lathe(p, f, g, [(0.0022, z), (0.0046, z + 0.0035), (0.0024, z + 0.0085)], 5, *tint(5 if k % 4 else 2), cap="leaves")


def bicycle(p, x, y, turn=0, lean=0.16):
    """Black roadster with a carrier, 0.034 long, leaning to its back."""
    if p.level:
        return
    base = stand(x, y, turn)
    at = lambda u, w: base(u, w * lean, w)
    r, n = 0.0088, 9
    for u in (-0.0115, 0.0115):
        ring = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n + 1)]
        for (a, b), (c, d) in zip(ring, ring[1:]):
            o = [at(u + a * r, r + b * r), at(u + c * r, r + d * r), at(u + c * r * 0.74, r + d * r * 0.74), at(u + a * r * 0.74, r + b * r * 0.74)]
            skinned(p, o, dark(p))
            skinned(p, [o[1], o[0], o[3], o[2]], dark(p))
    hub, crank, saddle, head, front = at(-0.0115, r), at(-0.002, 0.008), at(-0.0045, 0.0205), at(0.0080, 0.0205), at(0.0115, r)
    for a, b in ((hub, saddle), (saddle, crank), (crank, head), (saddle, head), (head, front), (hub, crank)):
        rod(p, a, b, 0.0026, "steel")
    rod(p, base(0.0075, -0.0035, 0.0235), base(0.0060, 0.0110, 0.0235), 0.0024, "steel")
    crate(p, -0.0085, 0.0015, -0.0015, 0.0055, 0.0205, 0.0230, tint(7), tint(7), at=base)
    crate(p, -0.0190, 0.0010, -0.0085, 0.0060, 0.0180, 0.0195, "wood", "wood", at=base)


def cart(p, x, y, turn=0):
    """Two-wheeled cart for a donkey or a man, its shafts on the ground, laden with sacks."""
    if p.level == 2:
        return
    at, L = stand(x, y, turn), p.level
    crate(p, -0.017, -0.026, 0.017, 0.028, 0.012, 0.022, tint(3), "wood", at=at)
    if L == 0:
        for i, (u, v) in enumerate(((-0.008, 0.017), (0.008, 0.015), (0.0, -0.002))):
            crate(p, u - 0.0075, v - 0.010, u + 0.0075, v + 0.010, 0.022, 0.030 - i * 0.001, tint(1 if i else 13), tint(1 if i else 13), at=at)
    else:
        crate(p, -0.013, -0.010, 0.013, 0.025, 0.022, 0.030, tint(1), tint(1), at=at)
    for s in (-1, 1):
        wheel(p, at, s * 0.021, 0.004, 0.012, 0.003 if L == 0 else 0)
        rod(p, at(s * 0.011, -0.024, 0.015), at(s * 0.009, -0.068, 0.002), 0.004, "wood")


def drums(p, places):
    """Oil drums for rain water, open and full, or with a board over them."""
    for i, (x, y, kind) in enumerate(places):
        if p.level == 2:
            return
        strip, wide_, s = TANKS[kind]
        n, r, high = (8, 5)[p.level], 0.0105, 0.031
        lathe(p, x, y, [(r, -0.03), (r, high)], n, strip, wide_, s)
        ring = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)]
        lid = "wood" if i % 2 else "coats"
        p.face([(x + c * r, y + d * r, high) for c, d in ring], [p.sheet.uv(lid, 0.17 + 0.004 * c, 0.5 + 0.2 * d) for c, d in ring])
        if p.level == 0:  # the two hoops
            for z in (0.010, 0.020):
                lathe(p, x, y, [(r + 0.0009, z - 0.0008), (r + 0.0009, z + 0.0008)], n, "steel", 0.1)


def pump(p, x, y, turn=0):
    """Village hand pump on a round concrete apron, with a drain and two buckets."""
    if p.level == 2:
        return
    L, at = p.level, stand(x, y, turn)
    n = (9, 6)[L]
    lathe(p, x, y, [(0.036, -0.02), (0.033, 0.0055)], n, "concrete", 0.3, cap="concrete")
    if L == 0:
        lathe(p, x, y, [(0.0055, 0.004), (0.0045, 0.030)], 6, *tint(3))
        crate(p, -0.004, -0.007, 0.004, 0.009, 0.030, 0.039, tint(3), tint(3), at=at)
        rod(p, at(0, -0.004, 0.024), at(0, -0.018, 0.021), 0.0050, "steel")
    else:
        crate(p, -0.0055, -0.0055, 0.0055, 0.0065, 0.0, 0.039, tint(3), tint(3), at=at)
    rod(p, at(0, 0.004, 0.036), at(0, 0.036, 0.046 if L == 0 else 0.042), 0.0042, "steel")
    if L == 0:
        crate(p, -0.006, -0.072, 0.006, -0.032, -0.02, 0.003, "concrete", "concrete", at=at)
        for u, v, k in ((0.0, -0.019, 5), (0.017, -0.010, 2)):
            q = at(u, v, 0)
            lathe(p, q[0], q[1], [(0.0040, 0.005), (0.0056, 0.0145)], 6, *tint(k), cap="steel")


def stall(p, box, low=0.046, high=0.058):
    """Market table under a sheet of tin, its front to -y: heaps of fruit on a counter of boards."""
    if p.level == 2:
        return
    x0, y0, x1, y1 = box
    L = p.level
    slab(p, [(x0 - 0.008, y0 - 0.012, high), (x1 + 0.008, y0 - 0.012, high), (x1 + 0.008, y1 + 0.006, low), (x0 - 0.008, y1 + 0.006, low)],
         cover_skin(p, "rust", x1 - x0 + 0.016, y1 - y0 + 0.018))
    slope = (high - low) / (y1 - y0 + 0.018)
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))[:4 if L == 0 else 2]:
        rod(p, (x, y, -0.03), (x, y, high - (y - y0 + 0.012) * slope), 0.006, "wood")
    m = y0 + (y1 - y0) * 0.55
    crate(p, x0 + 0.003, y0 - 0.006, x1 - 0.003, m, -0.02, 0.019, "wood", "wood" if L == 0 else cell("cloth", 9, 16))
    if L == 0:
        for k in range(5):
            x = x0 + (x1 - x0) * (k + 0.5) / 5
            lathe(p, x, (y0 + m) / 2 - 0.004 + 0.006 * (k % 2), [(0.0068, 0.019), (0.0050, 0.0235), (0, 0.0275)], 5, *tint((5, 2, 4, 5, 6)[k]))


def false_front(p, x0, x1, y, high, step, name="ochre"):
    """Shop front carried up before the roof, its middle higher, with a painted board that has lost its writing."""
    deep = 0.007
    z = -0.03 if p.level else DEEP
    m, h = (x0 + x1) / 2, (x1 - x0) * 0.29
    wall = plain(p, name, x1 - x0, high)
    crate(p, x0, y, x1, y + deep, z, high, sunk(wall, z, high), ("concrete", 0.1, 0.1, (0.05, 0.4)))
    crate(p, m - h, y, m + h, y + deep, high, high + step, plain(p, name, 2 * h, step), ("concrete", 0.1, 0.1, (0.05, 0.4)))
    if p.level == 2:  # what is left of the shop from afar
        a, b = (x0, y - 0.003), (x1, y - 0.003)
        upright(p, along(a, b, 0.12), along(a, b, 0.90), 0.0, 0.050, cell("wide", 5, 8))
        covered(p, [(x0, y - 0.036, 0.052), (x1, y - 0.036, 0.052), (x1, y, 0.066), (x0, y, 0.066)], "tin")


def smoke_kitchen(p, box):
    """Kitchen apart from the house, of bare blocks under old tin, a slot below the roof lets the smoke out; firewood under its eaves."""
    x0, y0, x1, y1 = box
    leanto(p, box, "l", 0.042, 0.056, "cement", "rust", blank="l", back=True)
    picture(p, box, "l", 0.60, 0.0, 0.026, 0.040, cell("entries", 9, 16))
    picture(p, box, "f", 0.5, 0.022, 0.026, 0.014, cell("panes", 14, 16))
    if p.level == 0:
        picture(p, box, "r", 0.5, 0.040, 0.050, 0.010, dark(p))
        woodpile(p, (x0 + 0.006, y1, x1 - 0.006, y1 + 0.014), 0.024)


def long_house(p):
    """A row of rooms behind one long veranda, rendered and painted, rust on its roof; kitchen apart, drums, a cart and a bicycle."""
    L = p.level
    main, porch = (-0.250, 0.020, 0.190, 0.128), (-0.250, -0.026, 0.190, 0.020)
    patch(p, [(-0.285, -0.075), (-0.150, -0.190), (0.080, -0.215), (0.235, -0.180), (0.280, -0.050), (0.260, 0.120), (0.160, 0.190), (-0.200, 0.205), (-0.292, 0.080)], "earth")
    high, rise = 0.072, 0.34
    ridge = house(p, main, "ochre", "rust", rise=rise, high=high, blank="lr")
    mend(p, main, ridge, rise, ((-0.120, -0.040, 0.0, 1.0, 1, "tin"), (0.040, 0.110, 0.0, 1.0, -1, "tin"), (0.095, 0.150, 0.45, 1.0, 1, "tin"), (-0.210, -0.150, 0.4, 1.0, -1, "tin")))
    for k, leaf_ in ((1, 3), (3, 2), (4, 3)):
        door(p, main, "f", joint(p, main, "f", "ochre", k), leaf_, 0.032, 0.052)
    door(p, main, "b", joint(p, main, "b", "ochre", 2), 2)
    for side in "lr":
        window(p, main, side, 0.5, 0.030, 13, 0.030, 0.026)
        picture(p, main, side, 0.5, high + 0.006, 0.020, 0.012, cell("panes", 14, 16))
    veranda(p, porch, "f", 0.050, 0.063, "rust", 7 if L == 0 else 2)
    span = [porch[0] + 0.005 + 0.430 * k / 6 for k in range(7)]
    y = porch[1] + 0.005
    if L == 1:
        posts(p, [(span[2], y), (span[4], y)], 0.0, 0.050)
    for a, b in ((0, 1), (2, 3), (3, 4), (5, 6)) if L == 0 else ((0, 1), (2, 4), (5, 6)):
        low_wall(p, (span[a], y), (span[b], y), 0.010)
    drums(p, ((-0.266, -0.014, "blue"), (-0.265, 0.012, "drum"), (-0.267, 0.038, "drum")))
    if L == 0:  # gutter and downpipe
        rod(p, (-0.262, -0.036, 0.0475), (0.198, -0.036, 0.0485), 0.005, "steel")
        rod(p, (-0.262, -0.036, 0.0475), (-0.266, -0.014, 0.033), 0.004, "steel")
        bicycle(p, 0.082, -0.037, 4)
        bench = (0.008, 0.004, 0.050, 0.014)
        crate(p, *bench, 0.010, 0.021, "wood", "wood")
        laundry(p, (-0.030, -0.180), (0.090, -0.170), seed=2)
        shrub(p, -0.190, -0.050, 0.013)
        shrub(p, -0.030, -0.048, 0.012)
    smoke_kitchen(p, (0.165, -0.160, 0.240, -0.085))
    cart(p, -0.065, -0.110, -55)
    mango(p, 0.215, 0.165, 0.058, False)
    palm_tree(p, 0.272, -0.070, 0.060, 0.050)  # bananas by the kitchen drain
    if L == 0:
        palm_tree(p, 0.262, -0.030, 0.046, 0.042)
    beds(p, (-0.215, 0.148, -0.030, 0.198), (0, 4), turn=True)
    hedge(p, (-0.262, -0.100), (-0.160, -0.192), 0.024, 0.022)


def shop_corner(p):
    """House with a shop built out to the road: false front, open shutters, tin over the door; market stall, hand pump, mango tree."""
    L = p.level
    main, wing = (-0.210, 0.045, 0.195, 0.155), (0.062, -0.140, 0.177, 0.045)
    patch(p, [(-0.240, -0.110), (-0.150, -0.200), (0.050, -0.235), (0.220, -0.215), (0.262, -0.090), (0.250, 0.150), (0.080, 0.195), (-0.180, 0.200), (-0.265, 0.080)], "earth")
    high, rise = 0.068, 0.34
    ridge = rooms(p, main, "limewash", "tin", high, rise, blank="r")
    m = (main[1] + main[3]) / 2
    # The ridge of the shop ends where it meets the slope of the house.
    low = high + 0.30 * (wing[2] - wing[0])
    back = m - (ridge - low) / (2 * rise) - (0.012 if L < 2 else 0)
    rooms(p, (*wing[:3], back), "limewash", "rust", high, 0.30, True, blank="fr", skip="b", front=0.012 if L < 2 else 0.0)
    mend(p, main, ridge, rise, ((-0.140, -0.070, 0.0, 1.0, 1, "rust"), (-0.080, 0.030, 0.0, 1.0, -1, "rust"), (0.110, 0.170, 0.35, 1.0, -1, "rust")))
    mend(p, wing, low, 0.30, ((-0.080, -0.030, 0.0, 1.0, 1, "tin"), (-0.060, 0.000, 0.0, 1.0, -1, "tin")), True)
    front = (wing[0] - 0.014, wing[1] - 0.007, wing[2] + 0.014, wing[1])
    false_front(p, front[0], front[2], front[1], 0.094, 0.020)
    picture(p, front, "f", 0.5, 0.074, 0.106, 0.019, ("plain", 0.05, (p.sheet.walls["sky"][3] + 0.05) / 16, (0.1, 0.6)), 0.003)
    picture(p, front, "f", 0.36, 0.0, 0.062, 0.052, cell("wide", 4, 8))
    picture(p, front, "f", 0.80, 0.0, 0.032, 0.052, cell("entries", 3, 16))
    awning(p, front, "f", 0.03, 0.97, 0.067, 0.040, cover_skin(p, "tin", 0.13, 0.04))
    if L == 0:  # the shutters of the shop stand open on both sides
        for f in (0.065, 0.655):
            picture(p, front, "f", f, 0.006, 0.017, 0.044, ("panes", 0.45 / 16, 13.05 / 16), 0.006)
    # Dwelling: doors to the court under a short veranda.
    n = lambda k: joint(p, main, "f", "limewash", k)
    door(p, main, "f", n(1), 3, 0.032, 0.050)
    door(p, main, "f", n(2), 13, 0.032, 0.050)
    door(p, main, "b", joint(p, main, "b", "limewash", 2), 3)
    door(p, wing, "l", joint(p, wing, "l", "limewash", 1), 3)
    veranda(p, (-0.180, 0.003, 0.030, 0.045), "f", 0.048, 0.060, "rust", 4)
    low_wall(p, (-0.175, 0.008), (-0.108, 0.008), 0.010)
    low_wall(p, (-0.042, 0.008), (0.025, 0.008), 0.010)
    stall(p, (-0.062, -0.190, 0.010, -0.145))
    pump(p, -0.155, -0.105, 35)
    mango(p, -0.120, 0.215, 0.066)
    if L == 0:
        aerial(p, -0.020, m, ridge - 0.002, 0.050)
        pile(p, 0.196, -0.130, 0.222, -0.090, 0.024, 6)
        pile(p, 0.040, -0.125, 0.059, -0.090, 0.018, 1)
        crate(p, 0.142, -0.168, 0.176, -0.159, -0.02, 0.011, "wood", "wood")
        laundry(p, (0.030, 0.185), (0.150, 0.180), seed=3)
        shrub(p, -0.225, 0.030, 0.016)
    drums(p, ((0.200, 0.025, "blue"),))
    hedge(p, (-0.250, -0.080), (-0.262, 0.020), 0.024, 0.022)


def build(variant):
    """Homes of people with a wage or a trade south of the Sahara, 1950s to about 1990: rendered blocks under tin."""
    def one(sheet, level):
        p = Part(sheet, level)
        (long_house, shop_corner)[variant - 1](p)
        return p.done()
    return one
