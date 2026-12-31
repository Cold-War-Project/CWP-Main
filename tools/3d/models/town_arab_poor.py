"""The models town_arab_poor 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *
from models.town_latin_poor import LOW, Home, cistern, hidden, merged, pole, settle, wire
from models.village_arab_poor import bed, bin_, cart, fodder, oven

RIM = 0.011  # of a mud roof


# ---------------------------------------------------------------- pieces of both

def steps(p, x, y, turn, wide, long, z0, z1, n):
    """Lane of trodden steps that climbs to +y before the turn; its sides stand against the houses and are closed only where they may show."""
    at, h = stand(x, y, turn), wide / 2
    n = (n, max(2, n // 3), 1)[p.level]
    if n == 1:
        return skinned(p, [at(-h, 0, z0), at(h, 0, z0), at(h, long, z1), at(-h, long, z1)], cover_skin(p, "earth", wide, long))
    for k in range(n):
        a, b, c, d = long * k / n, long * (k + 1) / n, z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
        skinned(p, [at(-h, a, c - 0.003 if k else LOW), at(h, a, c - 0.003 if k else LOW), at(h, a, d), at(-h, a, d)], ("concrete", 0.05, 0.1 * k, (0.6, 0.9)))
        skinned(p, [at(-h, a, d), at(h, a, d), at(h, b, d), at(-h, b, d)], cover_skin(p, "earth", wide, long / n * 2, k * 0.21))


def sheet_room(p, x, y, turn, wide, deep, low, high, skin, cover, z=0.0, door_=None, f=0.5, far=True):
    """Room of whatever was at hand: walls of any skin, a loose roof that falls to the front. 14 triangles, 10 far away."""
    if p.level == 2 and not far:
        return
    at, h, foot = stand(x, y, turn), wide / 2, z or LOW
    skins = skin if isinstance(skin, list) else [skin] * 4
    o = [(-h, 0, low), (h, 0, low), (h, deep, high), (-h, deep, high)]
    for i, s in enumerate(skins):
        a, b = o[i], o[(i + 1) % 4]
        skinned(p, [at(*a[:2], foot), at(*b[:2], foot), at(*b[:2], z + b[2]), at(*a[:2], z + a[2])], s)
    lip = (0.007, 0.004, 0.0)[p.level]
    drop = (high - low) / deep * lip
    top = [at(-h - lip, -lip, z + low - drop + 0.001), at(h + lip, -lip, z + low - drop + 0.001),
           at(h + lip, deep + lip, z + high + drop + 0.001), at(-h - lip, deep + lip, z + high + drop + 0.001)]
    if isinstance(cover, str):
        covered(p, top, cover)
    else:
        skinned(p, top, cover)
    if p.level == 0:
        skinned(p, [(q[0], q[1], q[2] - 0.0012) for q in (top[1], top[0], top[3], top[2])], ("wood", 0.1, 0.2))
    if door_ is not None and p.level < 2:
        u, w, t = -h + wide * f, 0.013, min(low - 0.003, 0.042)
        skinned(p, [at(u - w, -0.002, z), at(u + w, -0.002, z), at(u + w, -0.002, z + t), at(u - w, -0.002, z + t)], cell("entries", door_, 16))


TIN, RUST = ("roof", 0.10, 0.12), ("roof", 0.10, 0.78)
BLUE, CANVAS, SACK, REED = (cell("cloth", k, 16) for k in (12, 11, 13, 15))
BOARDS = ("wood", 0.12, 0.3)


# ---------------------------------------------------------------- 01: the stepped alley

def cubes(p, homes, rims, pairs=(), deep=()):
    """Flat-roofed cubes that lean on each other. rims: those whose roof lies behind a rim at level 1 too; pairs: neighbours that are one at level 2;
    deep: those whose footing is buried among the others, the first two without a rim."""
    L = p.level
    if L == 2:
        homes = merged(homes, pairs)
        for h in homes:
            n = max(1, round(h.top / 0.110))
            h.base, h.names, h.high = 0, (h.names * n)[-n:], h.top / n
    for i, h in enumerate(homes):
        rim = RIM + 0.004 * (i % 3) / 2 if (L == 0 and i not in deep[:2]) or (L == 1 and i in rims) else 0
        if h.base:
            skip = hidden(homes, h, h.base)
            for side in "frbl":
                if side not in skip and (L == 0 or i not in deep):
                    at, a, _ = facing(h.box, side)
                    skinned(p, [at(0, 0, LOW), at(a, 0, LOW), at(a, 0, h.base), at(0, 0, h.base)], sunk(plain(p, "mud", a, 0.05), LOW, h.base))
        last = len(h.names) - 1
        for j, name in enumerate(h.names):
            z = h.base + j * h.high
            up = z + h.high + (rim if j == last else 0)
            skip = hidden(homes, h, up, (0.001, 0.008, 0.012)[L])
            walls(p, h.box, z or LOW, up, name, 1, h.blank, skip, shift=i + j)
        x0, y0, x1, y1 = h.box
        cover = h.roof if h.roof != "slab" else "earth"
        if not rim:
            covered(p, [(x0, y0, h.top), (x1, y0, h.top), (x1, y1, h.top), (x0, y1, h.top)], cover)
            continue
        # The rim runs along the free sides only; a higher neighbour closes the others.
        w = 0.009 if L == 0 else 0.0005
        free = [s for s in "frbl" if s not in skip]
        d = {s: w if s in free else 0 for s in "frbl"}
        for side in free:
            at, a, _ = facing(h.box, side)
            left, right = d["frbl"["frbl".index(side) - 1]], d["frbl"[("frbl".index(side) + 1) % 4]]
            z = h.top + rim
            skinned(p, [at(a - right, w, h.top), at(left, w, h.top), at(left, w, z), at(a - right, w, z)], plain(p, h.names[-1], a, 0.03))
            if L == 0:
                skinned(p, [at(0, 0, z), at(a, 0, z), at(a - right, w, z), at(left, w, z)], plain(p, h.names[-1], a, 0.02))
        a, b, c, e = x0 + d["l"], y0 + d["f"], x1 - d["r"], y1 - d["b"]
        covered(p, [(a, b, h.top), (c, b, h.top), (c, e, h.top), (a, e, h.top)], cover)


def dovecote(p, x, y, z, high, r):
    """Tapering pigeon tower of mud with nest holes, perches and a flat head."""
    n = (8, 5, 4)[p.level]
    foot = z or LOW
    cut = z + high * 0.5
    r1, r2 = r * 0.80, r * 0.60
    if p.level == 2:
        return lathe(p, x, y, [(r, foot), (r2, z + high)], 3, "mud", 0.45, 0.02, cap="earth")
    for a, b, za, zb, s in ((r, r1, foot, cut, 0.03), (r1, r2, cut, z + high, 0.09)) if p.level == 0 else ((r, r2, foot, z + high, 0.03),):
        lathe(p, x, y, [(a, za), (b, zb)], n, "mud", 0.375 if p.level else 0.5, s)
    lathe(p, x, y, [(r2, z + high), (r2 * 1.22, z + high * 1.05), (r2 * 1.22, z + high * 1.13)] if p.level == 0 else [(r2 * 1.2, z + high), (r2 * 1.2, z + high * 1.1)],
          n, "plain", 0.05, 12.03 / 16, cap="earth")
    if p.level == 0:
        for k, t in enumerate((0.38, 0.72)):
            w, a = r * 1.15, 0.5 + 0.9 * k
            rod(p, (x - w * math.cos(a), y - w * math.sin(a), z + high * t), (x + w * math.cos(a), y + w * math.sin(a), z + high * t), 0.004, "wood")


def loft(p, x, y, z, wide=0.058, high=0.062):
    """Pigeon loft of laths on legs, wider at the top, with a landing board: the pride of the quarter."""
    h, low = wide / 2, z + high * 0.36
    top = z + high
    slats = cell("panes", 9, 16)
    foot, head = [(-h * 0.8, -h * 0.8), (h * 0.8, -h * 0.8), (h * 0.8, h * 0.8), (-h * 0.8, h * 0.8)], [(-h, -h), (h, -h), (h, h), (-h, h)]
    if p.level:
        low = z
    for i in range(4):
        (a, b), (c, d), (e, f), (g, k) = foot[i], foot[(i + 1) % 4], head[(i + 1) % 4], head[i]
        skinned(p, [(x + a, y + b, low), (x + c, y + d, low), (x + e, y + f, top), (x + g, y + k, top)], slats if i % 2 == 0 else ("wood", 0.08, 0.2 * i))
    skinned(p, [(x + a * 1.15, y + b * 1.15, top) for a, b in head], ("coats", 0.05, 4.1 / 16))
    if p.level:
        return
    skinned(p, [(x + a * 1.15, y + b * 1.15, top - 0.001) for a, b in head[::-1]], "wood")
    slab(p, [(x + a * 1.45, y + b * 1.45, low) for a, b in head], ("wood", 0.08, 0.5))
    for a, b in foot:
        rod(p, (x + a, y + b, z), (x + a, y + b, low), 0.007, "wood")


def alley(p):
    """Cubes of mud and cement round a stepped lane: up from the street, under a room that bridges it, to a small square, and down to the left."""
    L = p.level
    H = Home
    homes = [
        # Left of the lane, from the street up.
        H(-0.405, -0.395, -0.250, -0.255, 0, "mud", high=0.058),
        H(-0.255, -0.420, -0.100, -0.265, 0, "cement mud", high=0.060, roof="screed"),
        H(-0.105, -0.395, 0.055, -0.250, 0, "mud", high=0.066),
        H(-0.420, -0.260, -0.280, -0.115, 0.012, "mud mud", high=0.057),
        H(-0.285, -0.270, -0.130, -0.120, 0.030, "sandrender", high=0.060),
        H(-0.135, -0.255, 0.055, -0.115, 0.034, "limewash mud", high=0.062),
        H(-0.395, -0.120, -0.250, 0.000, 0.022, "mud", high=0.056),
        H(-0.255, -0.125, -0.100, 0.000, 0.046, "mud cement", high=0.060, roof="screed"),
        H(-0.105, -0.120, 0.055, -0.020, 0.064, "mud", high=0.058),
        # Right of it.
        H(0.125, -0.415, 0.275, -0.265, 0, "mud mud", high=0.058),
        H(0.270, -0.390, 0.410, -0.245, 0, "infill", high=0.060, roof="screed"),
        H(0.125, -0.270, 0.260, -0.125, 0.032, "mud ochre", high=0.060),
        H(0.255, -0.250, 0.420, -0.105, 0.018, "mud mud", high=0.055),
        H(0.165, -0.130, 0.300, 0.025, 0.060, "cement", high=0.060, roof="screed"),
        H(0.295, -0.110, 0.410, 0.040, 0.020, "mud", high=0.060),
        # Behind the square, the tallest.
        H(-0.050, 0.080, 0.110, 0.240, 0.070, "mud mud sandrender", high=0.059),
        H(0.105, 0.070, 0.250, 0.210, 0.058, "sky mud", high=0.058),
        H(0.245, 0.030, 0.400, 0.180, 0.020, "mud mud", high=0.058),
        H(0.100, 0.205, 0.250, 0.360, 0.016, "mud cement", high=0.058, roof="screed"),
        H(0.245, 0.175, 0.385, 0.320, 0, "mud", high=0.060),
        H(-0.060, 0.235, 0.105, 0.385, 0.016, "mud mud", high=0.057),
        # Beyond the lane to the left.
        H(-0.420, 0.070, -0.280, 0.210, 0.010, "mud mud", high=0.060),
        H(-0.285, 0.075, -0.165, 0.220, 0.036, "ochre", high=0.060),
        H(-0.170, 0.070, -0.045, 0.240, 0.058, "mud mud", high=0.060),
        H(-0.395, 0.205, -0.235, 0.340, 0, "mud", high=0.058),
        H(-0.240, 0.215, -0.055, 0.370, 0, "mud infill", high=0.060, roof="screed"),
    ]
    cubes(p, homes, (1, 5, 15), ((0, 4), (2, 8), (6, 7), (10, 14), (11, 13), (18, 19), (16, 17), (22, 24), (23, 25)), (8, 22, 4, 7, 13, 16, 23))
    # The lane and the square.
    steps(p, 0.090, -0.398, 0, 0.072, 0.378, 0.0, 0.092, 13)
    skinned(p, [(-0.105, -0.021, 0.092), (0.166, -0.021, 0.092), (0.166, 0.081, 0.092), (-0.105, 0.081, 0.092)], cover_skin(p, "earth", 0.27, 0.10))
    steps(p, -0.388, 0.036, -90, 0.074, 0.285, 0.0, 0.092, 11)
    # The room over the lane.
    over = (0.054, -0.235, 0.126, -0.140)
    if L < 2:
        z, top = 0.104, 0.151
        walls(p, over, z, top, "cement", skip="rl", blank="b")
        covered(p, [(over[0], over[1], top), (over[2], over[1], top), (over[2], over[3], top), (over[0], over[3], top)], "earth")
        skinned(p, [(over[0], over[3], z), (over[2], over[3], z), (over[2], over[1], z), (over[0], over[1], z)], "wood")

    def on(i, u, v):
        h = homes[i]
        return h.box[0] + (h.box[2] - h.box[0]) * u, h.box[1] + (h.box[3] - h.box[1]) * v, h.top

    # Doors to the street, the lane and the back.
    doors = ((0, "f", 0.42, 3), (1, "f", 0.30, 5), (2, "f", 0.60, 2), (9, "f", 0.66, 4), (10, "f", 0.50, 10), (15, "f", 0.40, 3), (17, "r", 0.5, 4), (19, "b", 0.4, 2),
             (20, "b", 0.6, 3), (25, "b", 0.35, 4), (24, "b", 0.6, 10), (21, "l", 0.6, 3), (3, "l", 0.35, 4), (12, "r", 0.5, 2), (16, "f", 0.25, 6))
    for i, side, f, k in doors[:15 if L == 0 else 3]:
        h = homes[i]
        z = 0.092 if i in (15, 16) else h.base
        if L == 0 and i not in (10, 15, 16):
            picture(p, h.box, side, f, z, 0.040, 0.050, plain(p, "limewash", 0.03, 0.05), 0.003)
        picture(p, h.box, side, f, z, 0.028, 0.044, cell("entries", k, 16))
    if L < 2:
        picture(p, homes[1].box, "f", 0.70, 0, 0.054, 0.044, cell("wide", 4, 8))  # shop in a front room
        awning(p, homes[1].box, "f", 0.46, 0.98, 0.052, 0.040, SACK, poles=False)
    if L == 0:
        awning(p, homes[9].box, "f", 0.10, 0.48, 0.050, 0.036, REED, poles=False)
    # On the roofs: stores, the loft and the dovecote, washing, fodder, beds, water.
    loft(p, *on(15, 0.62, 0.55))
    dovecote(p, *on(24, 0.40, 0.55), 0.115, 0.042)
    for i, u, v, turn, wide, deep, skin, cover, k in ((3, 0.62, 0.35, 0, 0.066, 0.070, plain(p, "mud", 0.07, 0.05), "earth", 2), (17, 0.60, 0.40, 90, 0.070, 0.060, TIN, "rust", 3),
                                                      (12, 0.42, 0.50, 0, 0.070, 0.056, BOARDS, "tin", None), (25, 0.72, 0.40, 0, 0.062, 0.070, plain(p, "infill", 0.06, 0.05), "tin", 10),
                                                      (7, 0.30, 0.45, 0, 0.060, 0.056, REED, "thatch", None), (9, 0.72, 0.50, -90, 0.066, 0.050, plain(p, "cement", 0.07, 0.05), "earth", 2)):
        if L == 1 and i in (7, 9):
            continue
        x, y, z = on(i, u, v)
        sheet_room(p, x, y, turn, wide, deep, 0.037, 0.046, skin, cover, z, k, 0.35, far=i == 17)
    for i, a, b, seed in ((5, (0.10, 0.30), (0.90, 0.30), 1), (1, (0.12, 0.62), (0.88, 0.62), 3), (18, (0.2, 0.2), (0.2, 0.9), 6), (20, (0.12, 0.45), (0.88, 0.60), 2), (21, (0.15, 0.30), (0.85, 0.30), 4),
                          (23, (0.5, 0.1), (0.5, 0.9), 5))[:6 if L == 0 else 2]:
        q, r = on(i, *a), on(i, *b)
        laundry(p, q[:2], r[:2], q[2], 0.036, seed)
    for i, a, b in ((14, (0.2, 0.45), (0.8, 0.88)), (0, (0.15, 0.4), (0.62, 0.86)), (22, (0.2, 0.4), (0.8, 0.86)))[:3 if L == 0 else 0]:
        q, r = on(i, *a), on(i, *b)
        fodder(p, *q[:2], *r[:2], q[2], 0.024)
    cistern(p, *on(13, 0.70, 0.70), "blue", 0.017, 0.030)
    if L == 0:
        cistern(p, *on(7, 0.80, 0.25), "drum", 0.013, 0.030)
    if L == 0:
        cistern(p, *on(10, 0.75, 0.70), "black", 0.017, 0.030)
        bed(p, *on(6, 0.45, 0.5), 10)
        aerial(p, *on(16, 0.7, 0.6), 0.050)
        dish(p, *on(1, 0.2, 0.25), 20, 0.015)
    if L == 0:
        pole(p, 0.120, -0.424, 0.150)
    wire(p, (0.120, -0.424, 0.142), (0.150, 0.080, 0.190), 0.020)
    wire(p, (0.120, -0.424, 0.142), (-0.110, -0.415, 0.118))
    settle(p, lambda x, y: (x + 0.020 * math.sin(5.5 * y - 0.5), y + 0.020 * math.sin(6 * x + 2.2)))
    patch(p, [(-0.42, -0.42), (0.10, -0.435), (0.42, -0.41), (0.43, 0.10), (0.38, 0.35), (0.06, 0.42), (-0.36, 0.38), (-0.43, 0.10)], "earth", edge=L == 0)


# ---------------------------------------------------------------- 02: the frame

HIGH, SLAB = 0.065, 0.007


def deck(p, x0, y0, x1, y1, z, dusty=True, lip=0.007):
    """Concrete floor with its underside; dusty: trodden and covered with sand."""
    crate(p, x0 - lip, y0 - lip, x1 + lip, y1 + lip, z - SLAB, z, ("concrete", 0.3, 0.1, (0.1, 0.5)), cover_skin(p, "earth" if dusty else "screed", x1 - x0, y1 - y0), under=("concrete", 0.3, 0.3) if p.level < 2 else None)


def column(p, x, y, z0, z1, w=0.0065, rods=False):
    """rods: iron that waits for the next floor."""
    crate(p, x - w, y - w, x + w, y + w, z0, z1, ("concrete", 0.03, 0.2), "concrete" if rods else None)
    if rods and p.level == 0:
        for d in (-0.004, 0.004):
            rod(p, (x + d, y - d, z1 - 0.002), (x + d * 1.6, y - d, z1 + 0.026), 0.0032, "steel")


def bricks(p, x0, y0, x1, y1, high, z=0.0):
    """Stack of hollow bricks."""
    if p.level == 0:
        crate(p, x0, y0, x1, y1, z or LOW, z + high, plain(p, "redbrick", 0.05, 0.04), plain(p, "redbrick", 0.05, 0.03))


def frame_house(p):
    """Four storeys of columns and floors. Families have bricked in the lower two, half of the third is let behind blankets, the fourth is a skeleton;
    round its foot stand rooms of tin, boards and tarpaulin."""
    L = p.level
    x0, y0, x1, y1 = main = (-0.250, -0.110, 0.110, 0.250)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    lines = (x0 + 0.007, xm, x1 - 0.007), (y0 + 0.007, ym, y1 - 0.007)
    # Lower two storeys: brick between the columns.
    inner = (x0 + 0.003, y0 + 0.003, x1 - 0.003, y1 - 0.003)
    for k in range(2):
        z = k * HIGH
        walls(p, inner, z or LOW, z + HIGH - SLAB * (L < 2), "infill", blank="rl" if k else "rlb", shift=k * 3)
    # Third: the left half is closed, the right one open but for a low wall.
    third = (inner[0], inner[1], xm, inner[3])
    z = 2 * HIGH
    walls(p, third, z, z + HIGH - SLAB * (L < 2), "infill", blank="lr", shift=2)
    # Fourth: one room at the back.
    fourth = (inner[0], ym + 0.02, xm - 0.03, inner[3])
    walls(p, fourth, 3 * HIGH, 4 * HIGH - SLAB * (L < 2), "infill", blank="lr", shift=5)
    for k in range(1, 4):
        if L == 2 and k == 1:
            continue
        deck(p, *main, k * HIGH)
    deck(p, x0, ym - 0.008, x1, y1, 4 * HIGH, False)
    # Columns: whole ones where the floor is open, faces of them where brick fills the frame.
    for i, x in enumerate(lines[0]):
        for j, y in enumerate(lines[1]):
            if i == 2 and (L < 2 or j != 1):
                column(p, x, y, 2 * HIGH, 3 * HIGH - SLAB)
            back = j > 0
            if back and i == 0:
                continue
            if L == 2 and (i == 1 or j == 1):
                continue
            column(p, x, y, 3 * HIGH, 4 * HIGH - SLAB if back else 4 * HIGH - 0.002, rods=not back)
    if L < 2:  # beams of the floor that was never poured
        z = 4 * HIGH - SLAB
        beam = ("concrete", 0.2, 0.1)
        crate(p, x0 + 0.013, y0 + 0.002, xm, y0 + 0.012, z - 0.012, z, beam, beam, "rl", under=beam)
        for x in (x0, xm - 0.005):
            crate(p, x + 0.002, y0 + 0.012, x + 0.012, ym - 0.012, z - 0.012, z, beam, beam, "fb", under=beam)
    column(p, lines[0][0], lines[1][1], 3 * HIGH, 4 * HIGH - SLAB) if L < 2 else None
    if L < 2:
        for side in "frbl":
            at, a, _ = facing(main, side)
            for f in (0, 0.5, 1):
                u = (a - 0.014) * f
                top = (3 if side == "l" or (side in "fb" and f != (1 if side == "f" else 0)) else 2) * HIGH - SLAB
                if L == 0 or f == 0.5 or side in "fl":
                    skinned(p, [at(u, 0, LOW), at(u + 0.014, 0, LOW), at(u + 0.014, 0, top), at(u, 0, top)], ("concrete", 0.05, 0.1))
        stub(p, [(x, y) for x in (lines[0] if L == 0 else lines[0][::2]) for y in ((lines[1][2], lines[1][1]) if L == 0 else (lines[1][2],))], 4 * HIGH, 0.026)
    # Openings in the bare sides: holes, a glazed one, a bricked-up frame.
    for side, f, k, w in (("l", 0.25, 0, 10), ("l", 0.74, 0, 7), ("l", 0.25, 1, 0), ("l", 0.74, 1, 10), ("l", 0.28, 2, 6), ("l", 0.74, 2, 10),
                          ("r", 0.26, 1, 7), ("r", 0.74, 1, 10), ("r", 0.74, 0, 0))[:9 if L == 0 else 4]:
        window(p, main, side, f, k * HIGH + 0.018, w, 0.030, 0.030)
    door(p, main, "f", 0.42, 10, 0.034)
    door(p, main, "b", 0.30, 4)
    # The open floor: a brick breastwork, blankets, a mat wall, washing.
    z = 2 * HIGH
    if L < 2:
        for a, b, w, high, skin in (((xm + 0.008, y0 + 0.004), (x1 - 0.014, y0 + 0.004), 0.006, 0.022, "b"), ((x1 - 0.004, y0 + 0.016), (x1 - 0.004, ym - 0.008), 0.006, 0.054, 3),
                                    ((x1 - 0.004, ym + 0.008), (x1 - 0.004, y1 - 0.055), 0.006, 0.050, 9), ((x1 - 0.014, y1 - 0.004), (xm + 0.050, y1 - 0.004), 0.006, 0.054, 13)):
            s = plain(p, "redbrick", 0.12, 0.03) if skin == "b" else cell("cloth", skin, 16)
            low = z if skin == "b" else z + 0.008
            upright(p, a, b, low, z + high, s)
            upright(p, *beside(b, a, w if skin == "b" else 0.001), low, z + high, s)
            if skin == "b":
                (c, d) = beside(b, a, w)
                skinned(p, [(*a, z + high), (*b, z + high), (*c, z + high), (*d, z + high)], s)
    laundry(p, (x1 - 0.010, y0 - 0.002), (xm + 0.010, y0 - 0.002), z + 0.012, 0.042, 3)
    # Top floor: a tarpaulin tent room, bricks for better times, water.
    z = 3 * HIGH
    sheet_room(p, 0.040, 0.090, 0, 0.100, 0.110, 0.038, 0.048, BLUE, BLUE, z, None, far=False)
    bricks(p, -0.225, -0.080, -0.180, -0.045, 0.024, z)
    laundry(p, (-0.235, -0.010), (-0.080, -0.010), z, 0.042, 6)
    if L == 0:
        cistern(p, -0.030, 0.000, z, "drum", 0.014, 0.032)
    cistern(p, -0.190, 0.190, 4 * HIGH, "black", 0.021, 0.034)
    if L < 2:
        balcony(p, main, "f", 0.03, 0.40, HIGH, 0.030, plain(p, "infill", 0.12, 0.024))
        awning(p, main, "f", 0.55, 0.97, HIGH + 0.056, 0.034, 8, poles=False)
    if L == 0:
        cistern(p, -0.130, 0.205, 4 * HIGH, "blue", 0.017, 0.030)
        aerial(p, -0.070, 0.170, 4 * HIGH, 0.042)
        dish(p, 0.060, 0.090, 4 * HIGH, 20, 0.017)
        stair(p, -0.280, 0.075, 0, 0.150, HIGH, 0.034)
    # The rooms at its foot. x and y are the middle of the front.
    rooms = [
        # Along the street.
        (-0.340, -0.405, 4, 0.120, 0.100, TIN, "rust", 3, 0.3, 0.046),
        (-0.215, -0.420, -3, 0.110, 0.105, BOARDS, BLUE, 10, 0.6, 0.044),
        (-0.105, -0.400, 6, 0.090, 0.095, RUST, "tin", 2, 0.4, 0.050),
        (0.085, -0.415, -5, 0.115, 0.110, BOARDS, "tin", 3, 0.7, 0.046),
        (0.205, -0.400, 4, 0.110, 0.100, plain(p, "cement", 0.1, 0.05), "rust", 4, 0.3, 0.050),
        (0.330, -0.410, -6, 0.120, 0.115, SACK, BLUE, 10, 0.5, 0.042),
        # Second row, against the house and beside it.
        (-0.345, -0.285, -5, 0.115, 0.110, REED, "thatch", 9, 0.6, 0.044),
        (0.345, -0.270, 5, 0.115, 0.105, TIN, "tin", 3, 0.3, 0.050),
        (0.225, -0.255, -7, 0.095, 0.100, CANVAS, CANVAS, None, 0.5, 0.042),
        (-0.345, -0.150, 3, 0.110, 0.105, plain(p, "mud", 0.1, 0.05), "rust", 2, 0.4, 0.050),
        # Right side, turned to the path along the house.
        (0.205, -0.060, -86, 0.115, 0.110, RUST, "rust", 3, 0.3, 0.048),
        (0.205, 0.065, -94, 0.110, 0.120, BOARDS, "tin", 10, 0.6, 0.044),
        (0.200, 0.185, -88, 0.105, 0.105, TIN, BLUE, 2, 0.4, 0.046),
        (0.320, -0.060, -84, 0.100, 0.090, SACK, "tin", None, 0.5, 0.042),
        # Behind.
        (0.120, 0.385, 176, 0.120, 0.095, plain(p, "redbrick", 0.1, 0.05), "rust", 4, 0.5, 0.050),
        (-0.010, 0.390, 184, 0.110, 0.100, TIN, "tin", 3, 0.3, 0.046),
    ]
    for i, (x, y, turn, wide, deep, skin, cover, k, f, low) in enumerate(rooms):
        if L == 1 and i == 13:
            continue
        sheet_room(p, x, y, turn, wide, deep, low - 0.002, low + 0.012, skin, cover, 0.0, None if L and i in (2, 10) else k, f, far=i not in (1, 8, 13, 4, 11, 2, 15))
    if L == 0:  # stones and tyres hold the sheets down
        for x, y, z in ((-0.36, -0.37, 0.052), (0.21, -0.35, 0.058), (0.36, -0.22, 0.056), (0.25, -0.05, 0.056), (0.10, 0.33, 0.059), (0.09, -0.36, 0.053)):
            lathe(p, x, y, [(0.009, z - 0.002), (0.0, z + 0.008)], 4, "concrete", 0.05, x)
    # Between them: washing, bricks and sand of the building site, drums, a cart, an oven, a tree.
    laundry(p, (-0.230, -0.205), (-0.040, -0.215), 0, 0.050, 2)
    bricks(p, -0.180, 0.300, -0.110, 0.345, 0.036)
    bricks(p, -0.235, 0.310, -0.195, 0.350, 0.022)
    if L == 0:
        laundry(p, (0.000, -0.250), (0.150, -0.150), 0, 0.050, 5)
        straw(p, -0.310, 0.290, 0.045, 0.034, "earth")
        cart(p, -0.335, 0.185, 20)
        oven(p, -0.050, -0.270, -30)
        cistern(p, 0.030, -0.300, 0, "blue", 0.013, 0.032)
        cistern(p, 0.150, 0.300, 0, "drum", 0.013, 0.034)
        cistern(p, -0.010, -0.385, 0, "drum", 0.012, 0.032)
        bin_(p, -0.270, -0.190)
    tree(p, -0.350, 0.080, 0.056, 2)
    pole(p, 0.010, -0.425, 0.160, True)
    wire(p, (0.010, -0.425, 0.150), (0.105, -0.105, 0.125), 0.014)
    wire(p, (0.010, -0.425, 0.150), (-0.250, -0.108, 0.190), 0.020)
    wire(p, (0.010, -0.425, 0.150), (0.200, -0.330, 0.060))
    wire(p, (0.010, -0.425, 0.150), (-0.210, -0.350, 0.056))
    settle(p, lambda x, y: (x, y))
    patch(p, [(-0.42, -0.43), (0.41, -0.43), (0.43, -0.20), (0.41, 0.24), (0.20, 0.42), (-0.25, 0.40), (-0.41, 0.28), (-0.43, -0.10)], "earth", edge=L == 0)


def build(variant):
    """Homes of the city's poor from Casablanca to Karachi, 1946 to about 2000: the old quarter of mud, and the frame that never got its last floor."""
    def one(sheet, level):
        p = Part(sheet, level)
        (alley, frame_house)[variant - 1](p)
        return p.done()
    return one
