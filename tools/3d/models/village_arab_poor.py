"""The models village_arab_poor 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *
from rural import cow
from models.village_africa_poor import jars, mud_wall


def room(p, box, high, storeys=1, wall="mud", blank="", shift=0, rim=0.010, seed=0):
    """Flat-roofed room of mud brick: its walls lean in a little and end in an uneven rim, all of the same mud.
    34 triangles, 18 and 10; returns the height of its roof."""
    L = p.level
    rng = np.random.default_rng(seed + 11)
    lean, top = (0.005, high) if L < 2 else (0.0, high + rim)
    crest = [high + rim + (rng.uniform(-0.003, 0.004) if L < 2 else 0) for _ in range(4)]
    strip, first, count, _ = p.sheet.walls[wall]
    if L == 0:
        crate(p, *box, DEEP, 0.0, "earth")
    for i, side in enumerate("frbl"):
        at, wide, _ = facing(box, side)
        n = bays(p, box, side, wall)

        def spot(f, w, last):
            """Point at share f of the wall; the last row of points is the rim."""
            d = lean * min(max(w, 0) / high, 1)
            return at(d + (wide - 2 * d) * f, d, crest[i] + (crest[(i + 1) % 4] - crest[i]) * f if last else w)

        for j in range(storeys):
            last = j == storeys - 1
            low, up = high * j / storeys if j else (0.0 if L == 0 else -0.03), high * (j + 1) / storeys + rim * last
            bare = side in blank
            m = max(1, round(wide / 0.14)) if bare and L == 0 else 1
            for k in range(m):
                skin = (strip, min(n, count) / 16, (first + (shift + i + j) % (count - min(n, count) + 1)) / 16)
                if bare:
                    skin = plain(p, wall, wide / m, up - max(low, 0))
                a, b = k / m, (k + 1) / m
                skinned(p, [spot(a, low, False), spot(b, low, False), spot(b, up, last), spot(a, up, last)], sunk(skin, low, up))
        if L < 2:
            d = lean + (0.009 if L == 0 else 0.0004)
            q, r = at(d, d, top), at(wide - d, d, top)
            c, e = (*q[:2], crest[i]), (*r[:2], crest[(i + 1) % 4])
            skinned(p, [r, q, c, e], plain(p, wall, wide, 0.03))
            if L == 0:
                skinned(p, [spot(0, high, True), spot(1, high, True), e, c], plain(p, wall, wide, 0.02))
    x0, y0, x1, y1 = box
    d = lean + (0.009 if L == 0 else 0.0004) if L < 2 else 0
    covered(p, [(x0 + d, y0 + d, top), (x1 - d, y0 + d, top), (x1 - d, y1 - d, top), (x0 + d, y1 - d, top)], "earth")
    return top


def poles(p, box, side, z, n, f0=0.1, f1=0.9):
    """Ends of the roof poles, sticking out under the roof."""
    if p.level == 2:
        return
    at, wide, _ = facing(box, side)
    n = n if p.level == 0 else max(2, n // 2)
    for k in range(n):
        u = wide * (f0 + (f1 - f0) * k / (n - 1))
        out = 0.012 + 0.003 * (k * 5 % 3)
        w = 0.0042 if p.level == 0 else 0.0055
        # A flat-topped pole with a face at its end; its foot in the wall is not drawn.
        o = [(u - w, z + w), (u + w, z + w), (u, z - w)]
        for (a, b), (c, d) in ((o[1], o[0]), (o[0], o[2]), (o[2], o[1])):
            skinned(p, [at(a, 0.006, b), at(c, 0.006, d), at(c, -out, d), at(a, -out, b)], ("wood", 0.03, 0.2 + 0.1 * k, (0.3, 0.6)))
        p.face([at(o[i][0], -out, o[i][1]) for i in (2, 1, 0)], [p.sheet.uv("wood", 0.3 + 0.01 * i, 0.4) for i in range(3)])


def framed_door(p, box, side, f, k, wide=0.028, high=0.044):
    """Door in a whitewashed surround."""
    picture(p, box, side, f, 0.0, wide + 0.012, high + 0.006, plain(p, "limewash", 0.03, 0.05), 0.003)
    door(p, box, side, f, k, wide, high)


def mud_stair(p, x, y, turn, long, high, wide=0.030, steps=5):
    """Outside stair of mud brick, climbing to +y before the turn."""
    if p.level == 2:
        return
    at, h = stand(x, y, turn), wide / 2
    if p.level:
        for s, way in ((h, 1), (-h, -1)):
            o = [at(s, 0, -0.03), at(s, long, -0.03), at(s, long, high), at(s, 0, 0.0)]
            skinned(p, o if way > 0 else [o[1], o[0], o[3], o[2]], plain(p, "mud", long, high))
        return skinned(p, [at(-h, 0, 0.0), at(h, 0, 0.0), at(h, long, high), at(-h, long, high)], cover_skin(p, "earth", wide, long))
    for k in range(steps):
        z = high * (k + 1) / steps
        crate(p, -h, long * k / steps, h, long * (k + 1) / steps, -0.03, z, plain(p, "mud", 0.03, max(z, 0.02)),
              cover_skin(p, "earth", 0.03, 0.03, k * 0.1), "b", at=at)


def fodder(p, x0, y0, x1, y1, z, high):
    """Stalks heaped on a roof, where the goats do not reach them."""
    if p.level < 2:
        hip_roof(p, (x0, y0, x1, y1), z, z + high, "thatch", turn=y1 - y0 > x1 - x0, lip=0, hip=0.7)


def yard_wall(p, points, high):
    """Mud wall round a corner: each length runs on a little, so that no hole is left between two of them."""
    for i, (a, b) in enumerate(zip(points, points[1:])):
        f = 0.0036 / math.dist(a, b)
        mud_wall(p, along(a, b, -f), along(a, b, 1 + f), high + 0.0006 * (i % 2))


def buffalo(p, x, y, turn):
    """Water buffalo, 0.062 long. 38 triangles, 18 at level 1."""
    if p.level == 2:
        return
    at, skin = stand(x, y, turn), ("coats", 0.05, 6.1 / 16)
    crate(p, -0.0105, -0.024, 0.0105, 0.028, 0.012 if p.level == 0 else 0.008, 0.035, skin, skin, at=at)
    crate(p, -0.006, -0.040, 0.006, -0.022, 0.021, 0.036, skin, skin, "b", at=at)
    if p.level == 0:
        for v in (-0.021, 0.019):
            crate(p, -0.009, v, 0.009, v + 0.006, -0.01, 0.012, skin, at=at)
        # Horns, swept back flat.
        slab(p, [at(-0.005, -0.033, 0.0365), at(0.005, -0.033, 0.0365), at(0.013, -0.024, 0.037), at(-0.013, -0.024, 0.037)], ("concrete", 0.03, 0.2))


def heap(p, x, y, r, high):
    """The straw heap of villages.py, round-headed at level 1 too."""
    if p.level != 1:
        return straw(p, x, y, r, high)
    lathe(p, x, y, [(r, -0.02), (r * 0.72, high * 0.6), (0, high)], 5, "hay", 0.2, (x + y) % 1, turn=x * 9)


def bin_(p, x, y, r=0.016, high=0.044):
    """Clay grain bin with a lid."""
    if p.level < 2:
        o = [(r * 0.8, -0.02), (r, high * 0.45), (r * 0.62, high)] if p.level == 0 else [(r, -0.02), (r * 0.7, high)]
        lathe(p, x, y, o, 7 if p.level == 0 else 5, "plain", 0.94 / 16, 12.03 / 16, cap="earth")


def bed(p, x, y, z, turn=0):
    """Rope bed, which stands on the roof in the hot months."""
    if p.level:
        return
    at = stand(x, y, turn)
    slab(p, [at(-0.012, -0.025, z + 0.011), at(0.012, -0.025, z + 0.011), at(0.012, 0.025, z + 0.011), at(-0.012, 0.025, z + 0.011)], ("mats", 0.1, 0.3))
    for u in (-0.012, 0.012):
        crate(p, u - 0.002, -0.027, u + 0.002, 0.027, z + 0.008, z + 0.013, "wood", "wood", at=at)
        for v in (-0.025, 0.025):
            rod(p, at(u, v, z), at(u, v, z + 0.010), 0.004, "wood")


def oven(p, x, y, turn=0, r=0.021):
    """Clay bread oven, its mouth black with soot."""
    if p.level == 2:
        return
    n, high = (8, 5)[p.level], r * 1.45
    profile = [(r, -0.02), (r * 0.95, high * 0.55), (r * 0.5, high * 0.95), (0, high)] if p.level == 0 else [(r, -0.02), (r * 0.8, high * 0.7), (0, high)]
    lathe(p, x, y, profile, n, "plain", 0.94 / 16, 12.03 / 16, turn=math.radians(turn - 90) + math.pi / n)
    if p.level == 0:
        at, v = stand(x, y, turn), -r * math.cos(math.pi / n) - 0.0015
        skinned(p, [at(-0.007, v, 0.003), at(0.007, v, 0.003), at(0.005, v + 0.001, 0.015), at(-0.005, v + 0.001, 0.015)], dark(p))
        crate(p, -0.014, v - 0.014, 0.014, v + 0.004, -0.02, 0.003, "earth", "earth", at=at)


def pump(p, x, y, turn=0):
    """Hand pump on its slab, with a bucket."""
    if p.level == 2:
        return
    at, blue = stand(x, y, turn), ("coats", 0.05, 2.1 / 16)
    patch(p, [at(u, v, 0)[:2] for u, v in ((-0.022, -0.030), (0.022, -0.030), (0.022, 0.018), (-0.022, 0.018))], "concrete", 0.002, edge=False)
    lathe(p, x, y, [(0.006, -0.01), (0.005, 0.036)], 4, *blue, cap="steel")
    if p.level == 0:
        rod(p, at(0, 0, 0.026), at(0, -0.016, 0.021), 0.005, "steel")
        rod(p, at(0, -0.006, 0.040), at(0, 0.030, 0.026), 0.004, "steel")
        q = at(0, -0.018, 0)
        lathe(p, q[0], q[1], [(0.004, 0.002), (0.006, 0.012)], 5, "silo", 0.1, cap=dark(p)[0])


def cakes(p, box, side, places):
    """Dung cakes slapped on a wall to dry."""
    if p.level:
        return
    at, wide, _ = facing(box, side)
    for i, (f, z) in enumerate(places):
        r = 0.0062 + 0.0006 * (i % 3)
        ring = [(math.cos(1.047 * k + i), math.sin(1.047 * k + i)) for k in range(6)]
        p.face([at(wide * f + r * c, -0.0035, z + r * s) for c, s in ring], [p.sheet.uv("bark", 0.2 + i * 0.05 + 0.01 * c, 0.5 + 0.3 * s) for c, s in ring])


def cake_stack(p, x, y, r=0.026, high=0.046):
    """Fuel cakes stacked in courses, plastered to a point against the rain."""
    if p.level == 2:
        return
    if p.level:
        return lathe(p, x, y, [(r, -0.02), (r * 0.9, high * 0.6), (0, high)], 6, "bark", 0.2)
    profile = [(r, -0.02)]
    for k in range(3):  # each course stands back from the one below
        z, w = high * 0.24 * (k + 1), r * (1 - 0.09 * k)
        profile += [(w, z), (w * 0.88, z)]
    lathe(p, x, y, profile + [(0, high)], 7, "bark", 0.2)


def cart(p, x, y, turn=0):
    """Two-wheeled ox cart, tipped forward on its shafts."""
    if p.level == 2:
        return
    at = stand(x, y, turn)
    crate(p, -0.017, -0.026, 0.017, 0.026, 0.015, 0.023, "wood", "wood", at=at, under="wood" if p.level == 0 else None)
    n, r = (8, 5)[p.level], 0.0155
    for u in (-0.021, 0.021):
        for way in (1, -1) if p.level == 0 else (1 if u > 0 else -1,):
            ring = [(r * math.cos(2 * math.pi * k / n * way), r * math.sin(2 * math.pi * k / n * way)) for k in range(n)]
            p.face([at(u + 0.0004 * way, c, r - 0.001 + s) for c, s in ring], [p.sheet.uv("wood", 0.4 + c * 1.5, 0.5 + s * 20) for c, s in ring])
    if p.level == 0:
        for u in (-0.012, 0.012):
            rod(p, at(u, -0.024, 0.018), at(u * 0.6, -0.066, 0.003), 0.005, "wood")
        fodder_ = [at(u, v, 0.023) for u, v in ((-0.015, -0.022), (0.015, -0.022), (0.015, 0.022), (-0.015, 0.022))]
        peak = at(0, 0, 0.041)
        for a, b in zip(fodder_, fodder_[1:] + fodder_[:1]):
            p.face([a, b, peak], [p.sheet.uv("hay", *q) for q in ((0.1, 0.9), (0.2, 0.9), (0.15, 0.1))])


def cluster(p):
    """Rooms added one to another as the family grew: a tall one, low ones round it, a stair to the roof, a goat pen."""
    L = p.level
    tall, left, right, store = (-0.075, 0.030, 0.065, 0.165), (-0.215, 0.010, -0.068, 0.140), (0.058, -0.045, 0.200, 0.125), (-0.215, -0.085, -0.130, 0.016)
    patch(p, [(-0.23, -0.19), (-0.06, -0.235), (0.16, -0.225), (0.235, -0.14), (0.24, 0.12), (0.13, 0.20), (-0.16, 0.20), (-0.245, 0.10)], "earth")
    top = room(p, tall, 0.104, 2, blank="bl", seed=1)
    low = room(p, left, 0.052, blank="r", seed=2)
    side = room(p, right, 0.047, 1, "sandrender", blank="frbl", seed=3)
    if L < 2:
        window(p, right, "r", 0.35, 0.020, 10, 0.024, 0.020)
        window(p, right, "f", 0.68, 0.020, 10, 0.024, 0.020)
    room(p, store, 0.041, blank="frl", seed=4)
    poles(p, tall, "f", top - 0.007, 6)
    poles(p, tall, "l", top - 0.007, 4)
    if L == 0:
        poles(p, right, "r", side - 0.006, 5)
        poles(p, store, "f", 0.036, 3)
    poles(p, left, "l", low - 0.006, 5)
    # The stair leads to the roof of the left room, and from there a door into the tall one.
    mud_stair(p, -0.112, -0.088, 0, 0.103, low + 0.004)
    picture(p, tall, "l", 0.5, low, 0.026, 0.040, cell("entries", 3, 16), 0.001)
    framed_door(p, tall, "f", 0.5, 3, 0.036)  # covers the painted window
    framed_door(p, right, "l", 0.78, 2)
    door(p, store, "f", 0.5, 2, 0.026, 0.034)
    awning(p, tall, "f", 0.10, 0.80, 0.052, 0.052, ("mats", 0.12, 0.1))
    fodder(p, 0.110, 0.030, 0.180, 0.105, side, 0.026)
    # Pen against the right room.
    pen = [(0.196, -0.050), (0.206, -0.175), (0.078, -0.190), (0.072, -0.095)]
    yard_wall(p, pen, 0.026)
    with grown(p, (0.14, -0.115), f=0.72):
        for x, y, turn, kind in ((0.112, -0.090, 70, 1), (0.176, -0.105, 200, 2), (0.140, -0.160, -60, 0))[L:]:
            cow(p, x, y, turn, kind)
    heap(p, -0.165, -0.150, 0.044, 0.056)
    if L == 0:
        bin_(p, 0.036, 0.006)
        bed(p, -0.165, 0.095, low, 80)
        laundry(p, (-0.050, 0.060), (0.045, 0.060), top, 0.032, 3)
        jars(p, ((-0.055, 0.005), (-0.040, 0.000), (-0.085, -0.012)))
    palm_tree(p, -0.200, 0.180, 0.150, 0.070)
    tree(p, 0.125, 0.170, 0.054, 1)


def long_house(p):
    """One row of rooms under a long roof, tin on posts before it; a thatched byre and a wall close the court."""
    L = p.level
    main, byre, porch = (-0.225, 0.065, 0.128, 0.165), (0.125, -0.085, 0.220, 0.150), (-0.135, 0.012, 0.055, 0.068)
    patch(p, [(-0.24, -0.19), (0.00, -0.235), (0.20, -0.240), (0.25, -0.12), (0.245, 0.15), (0.12, 0.20), (-0.20, 0.20), (-0.255, 0.09)], "earth")
    top = room(p, main, 0.052, blank="bl", seed=6)
    poles(p, main, "f", top - 0.006, 4, 0.03, 0.22)
    poles(p, main, "b", top - 0.006, 8)
    house(p, byre, "mud", "thatch", turn=True, rise=0.52, blank="frb", high=0.042, lip=0.014, foot=L == 0)
    for f in (0.42, 0.75) if L == 0 else (0.58,):
        picture(p, byre, "l", f, 0.0, 0.056 if L == 0 else 0.11, 0.036, cell("arches", 5, 8))
    leanto(p, porch, "f", 0.040, 0.051, None, "rust", open=True)
    for f, k in ((0.06, 2), (0.34, 3), (0.66, 2)):
        framed_door(p, main, "f", f, k, high=0.040)
    fodder(p, 0.010, 0.085, 0.100, 0.145, top, 0.026)
    # Court wall with a gate between two pillars.
    west, east = (-0.052, -0.186), (0.010, -0.188)
    line = [(-0.221, 0.066), (-0.224, -0.172), west], [east, (0.214, -0.178), (0.214, -0.082)]
    for way in line:
        if L < 2:
            yard_wall(p, way, 0.034)
        else:
            court(p, way, "mud", 0.034)
    if L < 2:
        for x, y in (west, east):
            crate(p, x - 0.008, y - 0.008, x + 0.008, y + 0.008, -0.03, 0.048, plain(p, "mud", 0.016, 0.048), "earth")
        gate = cell("entries", 3, 16)
        for a, b in ((west, east), (east, west)):  # one leaf shut, seen from both sides
            m = along(a, b, 0.5)
            u, v = (along(a, b, 0.12), m) if a is west else (m, along(a, b, 0.88))
            upright(p, *beside(u, v, 0.0006), -0.02, 0.040, gate)
    oven(p, -0.180, 0.020, 35)
    pump(p, -0.020, -0.060, -20)
    buffalo(p, 0.070, -0.095, 115)
    if L == 0:
        buffalo(p, 0.070, -0.030, 80)
        with grown(p, (-0.16, -0.05), f=0.68):
            cow(p, -0.150, -0.055, 30, 2)
        crate(p, 0.092, -0.066, 0.106, -0.012, -0.02, 0.009, "earth", "hay")  # manger
        cake_stack(p, -0.130, -0.150, 0.019, 0.044)
        jars(p, ((-0.148, 0.050), (0.000, -0.080)))
        cakes(p, (-0.228, -0.172, 0.0, 0.066), "l", [(0.12 + 0.105 * k, 0.012 + 0.013 * (k % 2)) for k in range(8)])
    cake_stack(p, -0.185, -0.135, 0.024, 0.058)
    cart(p, 0.110, -0.215, 78)
    tree(p, -0.140, 0.205, 0.064, 4)


def build(variant):
    """Country people's homes of mud brick from North Africa to the Ganges, from the end of the war to about 1990."""
    def one(sheet, level):
        p = Part(sheet, level)
        (cluster, long_house)[variant - 1](p)
        return p.done()
    return one
