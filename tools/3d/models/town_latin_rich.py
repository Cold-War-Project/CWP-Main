"""The models town_latin_rich 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *
from models.village_latin_mid import glazed
from models.village_latin_rich import arches

WHITE = ("concrete", 0.10, 0.1, (0.05, 0.4))
WATER = ("coats", 0.030, 14.25 / 16, (0.0, 0.45))
GLASS = cell("wide", 3, 8)
SITE = [(-0.40, -0.43), (0.40, -0.43), (0.43, -0.40), (0.43, 0.40), (0.40, 0.43), (-0.40, 0.43), (-0.43, 0.40), (-0.43, -0.40)]


# ---------------------------------------------------------------- pieces

def corners(box):
    x0, y0, x1, y1 = box
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def flat(p, box, z, skin):
    skinned(p, [(*q, z) for q in corners(box)], skin)


def below(p, box, z, skin="concrete"):
    skinned(p, [(*q, z) for q in corners(box)[::-1]], skin)


def lawn(p, points, z=0.003, strip="pasture", far=False):
    patch(p, points if isinstance(points, list) else corners(points), strip, z, edge=False, far=far)


def oval(x, y, a, b, turn=0.0, n=8):
    at = stand(x, y, turn)
    return [at(a * math.cos(2 * math.pi * k / n), b * math.sin(2 * math.pi * k / n), 0)[:2] for k in range(n)]


def paving(p, box, cover, z=0.003):
    """Tiles or asphalt, laid in bands between the grid lines that finish() cuts along anyway."""
    if p.level == 2:
        return
    lines = spread(box[1], box[3], 0.25)
    for a, b in zip(lines, lines[1:]):
        o = [(*q, z) for q in corners((box[0], a, box[2], b))]
        covered(p, o if box[2] - box[0] > b - a else o[1:] + o[:1], cover)


def plate(p, box, z0, z1, top=WHITE):
    """Thin concrete roof that stands out on all sides."""
    crate(p, *box, z0, z1, WHITE, top, under="concrete" if p.level == 0 else None)


def ledge(p, box, z0, z1, out):
    """Cornice or string course round a house."""
    x0, y0, x1, y1 = box
    crate(p, x0 - out, y0 - out, x1 + out, y1 + out, z0, z1, WHITE, WHITE, under="concrete" if p.level == 0 else None)


def balustrade(p, points, z, high=0.020, both=True):
    """Balusters along a line whose outside is on its right, seen from both sides."""
    if p.level == 2:
        return
    for a, b in zip(points, points[1:]):
        skin = "rail", math.dist(a, b) * 0.9, 0.0
        upright(p, a, b, z, z + high, skin)
        if both or p.level == 0:
            upright(p, *beside(b, a, 0.003), z, z + high, skin)
        if p.level == 0:
            c, d = beside(b, a, 0.003)
            skinned(p, [(*q, z + high) for q in (a, b, c, d)], WHITE)


def bush(p, x, y, z, r=0.012, high=0.026, flower=False):
    """Plant in a roof garden or on a balcony."""
    if p.level < 2:
        skin = ("cloth", 0.05, 6.1 / 16) if flower else ("leaves", 0.08, (x * 5 + y) % 1)
        lathe(p, x, y, [(r * 0.8, z), (r, z + high * 0.5), (0, z + high)] if p.level == 0 else [(r, z), (0, z + high)], 5, *skin, turn=x * 90)


def railing(p, a, b, high=0.036):
    """Iron railing on a low wall, one length."""
    if p.level == 2:
        return
    long = math.dist(a, b)
    if p.level:  # far away the bars close up to a dark band over the wall
        for c, d in ((a, b), beside(b, a, 0.0008)):
            upright(p, c, d, -0.03, 0.012, plain(p, "grey", long, 0.031))
            upright(p, c, d, 0.012, high * 0.86, ("steel", long * 0.5, 0.1, (0.3, 0.9)))
        return
    court(p, [a, b], "grey", 0.010)
    rod(p, (*a, high - 0.005), (*b, high - 0.005), 0.0035, "steel")
    n = max(2, round(long / 0.031))
    w = 0.0013 / long
    for k in range(n):
        c, d = along(a, b, (k + 0.5) / n - w), along(a, b, (k + 0.5) / n + w)
        upright(p, c, d, 0.009, high, ("steel", 0.01, 0.1))
        upright(p, *beside(d, c, 0.0005), 0.009, high, ("steel", 0.01, 0.1))


def tiled_hip(p, box, eave, ridge, lip):
    """Hipped roof in two courses, or the tiles of so deep a slope come out as large as paving."""
    if p.level == 2:
        return hip_roof(p, box, eave, ridge, "tile", lip=0)
    x0, y0, x1, y1 = box
    m = (y1 - y0) / 2
    low = eave - (ridge - eave) / m * lip

    def ring(f):
        d = -lip + (m + lip) * f
        return [(*q, low + (ridge - low) * f) for q in corners((x0 + d, y0 + d, x1 - d, y1 - d))]

    a, b, c = ring(0), ring(0.5), ring(1)
    for k in range(4):
        j = (k + 1) % 4
        covered(p, [a[k], a[j], b[j], b[k]], "tile")
        if k % 2 == 0:
            covered(p, [b[k], b[j], c[j], c[k]], "tile")
        else:
            strip, repeat, s = cover_skin(p, "tile", math.dist(b[k], b[j]), math.dist(b[k], c[k]), k * 0.3)
            p.face([b[k], b[j], c[k]], [p.sheet.uv(strip, *q) for q in ((s, 1), (s + repeat, 1), (s + repeat / 2, 0))])


def pier(p, x, y, high=0.042, w=0.007):
    if p.level < 2:
        crate(p, x - w, y - w, x + w, y + w, -0.03, high, plain(p, "cream", 2 * w, high), WHITE)


# ---------------------------------------------------------------- the block of flats

def wave(p, x0, x1, y0, y1, z, n=3):
    """Entrance canopy of thin concrete shells, side by side."""
    if p.level == 2:
        return
    steps = 3 if p.level == 0 else 2
    line = [(x0 + (x1 - x0) * k / (n * steps), z + 0.017 * math.sin(math.pi * (k % steps) / steps)) for k in range(n * steps + 1)]
    for (a, u), (b, v) in zip(line, line[1:]):
        skinned(p, [(a, y0, u), (b, y0, v), (b, y1, v), (a, y1, u)], WHITE)
        skinned(p, [(b, y0, v - 0.004), (a, y0, u - 0.004), (a, y1, u - 0.004), (b, y1, v - 0.004)], WHITE)
        if p.level == 0:
            skinned(p, [(a, y0, u - 0.004), (b, y0, v - 0.004), (b, y0, v), (a, y0, u)], WHITE)
    for k in range(n + 1) if p.level == 0 else ():
        x = x0 + (x1 - x0) * k / n
        rod(p, (x, y0 + 0.012, -0.03), (x, y0 + 0.012, z), 0.006, "concrete")


def flats(p):
    """Seven storeys on V-shaped columns between two coloured end walls, a balcony along the whole front of every one; a flat
    with a garden on the roof; beside it the garage, the pool on top of it."""
    L = p.level
    x0, x1, front, glass, back = -0.315, 0.095, -0.020, 0.022, 0.215
    foot, step, n = 0.062, 0.058, 7
    top, thick = foot + step * n, 0.009
    main = (x0 - thick, front - 0.004, x1 + thick, back)
    patch(p, SITE, "concrete", far=True)
    # End walls: one colour from the columns to the roof, a file of bathroom windows in each.
    rim = top + 0.018
    for side in "lr":
        at, a, _ = facing(main, side)
        rows = (n, 4, 2)[L]
        for k in range(rows):
            z, high = foot + k * (rim - foot) / rows, (rim - foot) / rows
            for i in range(2 if L == 0 else 1):
                m = 2 if L == 0 else 1
                skinned(p, [at(a * i / m, 0, z), at(a * (i + 1) / m, 0, z), at(a * (i + 1) / m, 0, z + high), at(a * i / m, 0, z + high)], plain(p, "sage", a / m, high))
        for k in range(n) if L == 0 else (0, 2, 4, 6):
            picture(p, main, side, 0.62 if side == "r" else 0.38, foot + k * step + 0.012, 0.034, 0.034, cell("panes", 6, 16), 0.002)
    for k in range(n):  # kitchens and bedrooms: ribbon windows
        glazed(p, (main[2], back), (main[0], back), foot + k * step, foot + (k + 1) * step, "annexe", 4)
    upright(p, (main[2], back), (main[0], back), top, rim, WHITE)
    below(p, main, foot)
    # Front: the panels of the balconies change their colour from floor to floor.
    tones = ("yellow", None, "turquoise"), (None, "turquoise", "yellow"), ("turquoise", "yellow", None)
    for k in range(n):
        z = foot + k * step
        if L == 2:
            upright(p, (main[0], main[1]), (main[2], main[1]), z, z + 0.024, plain(p, ("yellow", "grey", "turquoise")[k % 3], 0.2, 0.024))
            upright(p, (main[0], main[1]), (main[2], main[1]), z + 0.024, z + step, GLASS)
            continue
        m = x0 + (x1 - x0) * (0.5 if k % 2 else 0.42)
        if L == 0:
            a, b = (GLASS, ("render", 3 / 16, (4 + k % 2) / 16))[::1 if k % 2 else -1]
            upright(p, (x0, glass), (m, glass), z, z + step, a)
            upright(p, (m, glass), (x1, glass), z, z + step, b)
        else:
            upright(p, (x0, glass), (x1, glass), z, z + step, ("render", 4 / 16, 4 / 16) if k % 2 else GLASS)
        slot = (x0, front, x1, glass)
        crate(p, *slot, z - (0.004 if k else 0), z + 0.004, WHITE, WHITE if L == 0 or not k else None, skip="rbl", under="concrete" if L == 0 and k else None)
        cuts = ((0, 0.30, 0.64, 1), (0, 0.38, 0.72, 1), (0, 0.42, 1), (0, 0.58, 1))[2 * L + 1 - k % 2]
        for i in range(3 - L):
            c, d = (x0 + (x1 - x0) * cuts[i + j] for j in (0, 1))
            tone = tones[k % 3][i]
            skin = plain(p, tone, d - c, 0.022) if tone else ("rail", (d - c) * 0.9, 0.0)
            upright(p, (c, front + 0.003), (d, front + 0.003), z + 0.004, z + 0.026, skin)
        if L == 0:
            flat(p, (x0, front + 0.003, x1, front + 0.006), z + 0.026, WHITE)
            crate(p, m - 0.003, front + 0.006, m + 0.003, glass, z + 0.004, z + step - 0.004, WHITE, skip="b")  # between two flats
            if k in (2, 5):
                bush(p, x0 + 0.03 + 0.045 * (k % 4), front + 0.018, z + 0.004, 0.009, 0.034)
            if k in (1, 4):
                awning(p, (x0, glass, x1, back), "f", 0.60, 0.92, z + step - 0.006, 0.036, (10, 8)[k == 4], poles=False)
    if L < 2:  # the end walls frame the balconies
        for a, b, x, way in ((main[0], x0, x0, 1), (x1, main[2], x1, -1)):
            upright(p, (a, main[1]), (b, main[1]), foot, rim, WHITE)
            q, r = (x, main[1]), (x, glass)
            upright(p, *((q, r) if way > 0 else (r, q))[::1], foot, rim, WHITE)
        crate(p, x0, main[1], x1, glass, top - 0.004, rim, WHITE, skip="rbl", under="concrete")
    # Roof with its garden.
    if L < 2:
        t = 0.007
        inner = (main[0] + t, main[1] + t, main[2] - t, main[3] - t)
        for a, b in zip(corners(inner), corners(inner)[1:] + corners(inner)[:1]):
            upright(p, b, a, top, rim, WHITE)
        o, i_ = corners(main), corners(inner)
        for k in range(4):
            j = (k + 1) % 4
            skinned(p, [(*o[k], rim), (*o[j], rim), (*i_[j], rim), (*i_[k], rim)], WHITE)
        flat(p, inner, top, (p.sheet.covers["terrace"][0], 0.04, 0.6))
        for g in ((-0.045, -0.005, 0.085, 0.035), (0.045, 0.035, 0.085, 0.190)):  # planted beds
            crate(p, *g, top, top + 0.008, WHITE, ("pasture", 0.10, g[0]), skip="" if L == 0 else "frbl")
        for x, y, r, h in ((0.010, 0.018, 0.016, 0.040), (0.062, 0.012, 0.018, 0.050), (0.064, 0.115, 0.018, 0.046), (0.066, 0.165, 0.015, 0.032)):
            bush(p, x, y, top + 0.007, r, h, flower=x in (0.010, 0.066))
        # Pergola over the terrace.
        for x in (-0.040, 0.034) if L == 0 else ():
            for y in (0.055, 0.165):
                rod(p, (x, y, top), (x, y, top + 0.042), 0.006, "wood")
            crate(p, x - 0.003, 0.045, x + 0.003, 0.175, top + 0.042, top + 0.047, "wood", "wood")
        for k in range(5 if L == 0 else 0):
            y = 0.052 + 0.029 * k
            crate(p, -0.052, y - 0.003, 0.046, y + 0.003, top + 0.047, top + 0.051, "wood", "wood", under="wood", skip="lr")
    else:
        flat(p, main, rim, ("pasture", 0.4, 0.1))
        upright(p, (main[0], main[1]), (main[2], main[1]), top, rim, WHITE)
    room = (-0.285, 0.020, -0.075, 0.180)
    high = 0.046
    crate(p, *room, top, top + high, GLASS, b=plain(p, "grey", 0.2, high))
    plate(p, (-0.305, -0.008, -0.058, 0.195), top + high, top + high + 0.007, WHITE if L else "gravel")
    # Stair and lifts in a shaft of their own behind the block.
    shaft = (-0.150, back, -0.062, back + 0.052)
    peak = 0.532
    for a, b in ((shaft[2], shaft[1]), (shaft[2], shaft[3])), ((shaft[2], shaft[3]), (shaft[0], shaft[3])), ((shaft[0], shaft[3]), (shaft[0], shaft[1])):
        m = (5, 2, 2)[L]
        for k in range(m):
            z, zz = (peak * j / m for j in (k, k + 1))
            upright(p, a, b, z if k else -0.03 if L else DEEP, zz, plain(p, "orange", math.dist(a, b), 0.064))
    upright(p, (shaft[0], shaft[1]), (shaft[2], shaft[1]), top, peak, plain(p, "orange", 0.09, 0.064))
    flat(p, shaft, peak, WHITE)
    for k in range(n) if L == 0 else ():
        picture(p, shaft, "b", 0.5, foot + k * step + 0.004, 0.030, 0.046, cell("panes", 5, 16), 0.002)
    if L == 0:
        for k in range(n):  # drying places behind blocks with holes
            for j in range(2):
                z = foot + (k + j / 2) * step + 0.003
                upright(p, (-0.010, back + 0.003), (-0.060, back + 0.003), z, z + step / 2 - 0.001, ("rail", 0.05 / step * 2 / 128, 0.1 + j / 256, (0.12, 0.88)))
        for k in (0, 3, 4):
            u = 0.24 + 0.09 * (k % 2)
            at, _, _ = facing(main, "b")
            crate(p, u * 0.4, -0.010, u * 0.4 + 0.018, 0, foot + k * step + 0.005, foot + k * step + 0.017, cell("panes", 14, 16), "concrete", skip="b", at=at)
    # Columns and the hall between them.
    if L < 2:
        for y in (front + 0.022, back - 0.022):
            for k in range(4):
                x = x0 + 0.045 + (x1 - x0 - 0.090) * k / 3
                if y > 0.1 and (L or k in (1, 2)):
                    continue
                if L:
                    rod(p, (x, y, -0.03), (x, y, foot), 0.022, "concrete")
                    continue
                for s in (-0.030, 0.030):
                    rod(p, (x, y, -0.03), (x + s, y, foot), 0.013, "concrete")
    hall = (-0.225, 0.052, -0.030, back - 0.001)
    crate(p, *hall, -0.03, foot, plain(p, "whitestone", 0.17, foot), f=GLASS, skip="b")
    if L == 0:
        paving(p, (x0, -0.012, x1, back), "terrace")
    wave(p, -0.215, -0.065, -0.150, 0.010, 0.040)
    # Garage, half in the ground, the pool on top.
    deck, dz = (0.150, -0.140, 0.415, 0.350), 0.063  # higher than what finish() cuts along the grid
    if L == 0:
        crate(p, *deck, DEEP, 0.0, "concrete")
    crate(p, *deck, 0.0 if L == 0 else -0.03, dz, plain(p, "whitestone", 0.3, dz), None if L < 2 else (p.sheet.covers["terrace"][0], 0.2, 0.55))
    if L < 2:
        paving(p, deck, "terrace", dz)
        balustrade(p, corners(deck) + corners(deck)[:1], dz)
    pool = oval(0.268, 0.085, 0.070, 0.120, 8, (10, 8, 6)[L])
    if L < 2:
        lay = dz + 0.004
        if L:  # the kerb is one piece under the water
            p.face([(*along((0.268, 0.085), q, 1.13), dz + 0.0012) for q in pool], [p.sheet.uv("concrete", q[0] * 0.3, 0.2) for q in pool])
        ring = [] if L else [(q, along((0.268, 0.085), q, 1.13)) for q in pool]
        for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
            skinned(p, [(*b, lay), (*d, lay), (*c, lay), (*a, lay)], WHITE)
    # Water in one piece, a paler middle over it.
    for q, z, tone in ((pool, dz + 0.0025, 14.5), (oval(0.262, 0.070, 0.044, 0.080, 8), dz + 0.0038, 10.5))[:2 if L == 0 else 1]:
        p.face([(*c, z) for c in q], [p.sheet.uv("coats", tone / 16 + 0.02 * math.cos(i), 0.22 + 0.15 * math.sin(i)) for i in range(len(q))])
    cabin = (0.310, 0.265, 0.405, 0.335)
    if L < 2:
        crate(p, *cabin, dz, dz + 0.042, plain(p, "yellow", 0.08, 0.042), f=GLASS)
        plate(p, (0.290, 0.225, 0.413, 0.343), dz + 0.042, dz + 0.048)
        if L == 0:
            rod(p, (0.297, 0.232, dz), (0.297, 0.232, dz + 0.042), 0.005, "steel")
    for k, (x, y, tone) in enumerate(((0.378, 0.010, 5), (0.378, 0.140, 2))):
        if L == 2:
            break
        s = 7 if L == 0 else 5
        lathe(p, x, y, [(0.030, dz + 0.032), (0, dz + 0.045)], s, "cloth", 0.05, (tone + 0.1) / 16)
        if L == 0:
            lathe(p, x, y, [(0, dz + 0.0445), (0.030, dz + 0.0315)], s, "cloth", 0.05, 0.1 / 16)
            rod(p, (x, y, dz), (x, y, dz + 0.040), 0.004, "wood")
            for d in (-0.016, 0.016):
                crate(p, x - 0.018, y + d - 0.005, x + 0.018, y + d + 0.005, dz, dz + 0.007, WHITE, cell("cloth", 0, 16))
    # Ramp: the drive between two walls that rise with the garage.
    lane = (0.215, -0.43, 0.325, -0.140)
    paving(p, lane, "felt", 0.003)
    picture(p, deck, "f", 0.445, 0.0, 0.100, 0.052, cell("wide", 0, 8), 0.003)
    if L < 2:
        for x in (lane[0], lane[2]):
            a, b, u, v = x - 0.005, x + 0.005, -0.330, -0.140
            skin = plain(p, "grey", 0.19, dz)
            for w, way in ((b, 1), (a, -1)):
                o = [(w, u, -0.03), (w, v, -0.03), (w, v, dz), (w, u, 0.010)]
                skinned(p, o if way > 0 else [o[1], o[0], o[3], o[2]], skin)
            skinned(p, [(a, u, 0.010), (b, u, 0.010), (b, v, dz), (a, v, dz)], WHITE)
            upright(p, (a, u), (b, u), -0.03, 0.010, WHITE)
    car(p, 0.270, -0.235, 180, 6)
    # Porter's lodge, front garden in curves.
    if L < 2:
        crate(p, 0.140, -0.400, 0.190, -0.350, -0.03, 0.042, plain(p, "grey", 0.05, 0.042), r=cell("panes", 12, 16), f=cell("panes", 12, 16), top=WHITE if L else None)
        if L == 0:
            plate(p, (0.130, -0.412, 0.202, -0.340), 0.042, 0.047)
    paving(p, (-0.175, -0.43, -0.105, -0.012), "terrace", 0.0025)
    lawn(p, oval(-0.290, -0.215, 0.105, 0.165, -12, 8 if L == 0 else 6), far=True)
    lawn(p, oval(0.035, -0.225, 0.090, 0.150, 14, 8 if L == 0 else 6), far=True)
    if L == 0:
        for x, y, a, b, w, strip in ((-0.300, -0.265, 0.055, 0.045, 20, "leaves"), (0.045, -0.170, 0.050, 0.055, 0, "leaves")):
            q = oval(x, y, a, b, w, 7)
            p.face([(*c, 0.007) for c in q], [p.sheet.uv(strip, (c[0] - x) * 0.5, 0.5 + (c[1] - y) * 4) for c in q])
    for x, y, h in ((-0.325, -0.150, 0.215), (-0.265, -0.300, 0.180), (0.055, -0.265, 0.205), (0.367, -0.250, 0.190))[:4 if L == 0 else 3]:
        palm_tree(p, x, y, h, 0.072)
    if L == 0:
        for x, y, s in ((-0.320, -0.270, 0.018), (0.050, -0.180, 0.019)):
            shrub(p, x, y, s)
    hedge(p, (-0.415, -0.418), (-0.185, -0.418), 0.024)
    hedge(p, (-0.095, -0.418), (0.130, -0.418), 0.024)
    hedge(p, (-0.418, 0.400), (-0.418, -0.400), 0.024)
    # Yard behind.
    paving(p, (-0.400, 0.300, 0.130, 0.410), "felt")
    for x, k in ((-0.330, 7), (0.020, 0)) if L == 0 else ():
        car(p, x, 0.350, 180 * (k % 2), k)
    if L == 0:
        tree(p, 0.110, 0.300, 0.060, 1)
    tree(p, -0.385, 0.265, 0.055, 4)


# ---------------------------------------------------------------- the two mansions

def loggia_house(p):
    """The older of the two: cream stucco under a hipped tile roof, arches before the door, a lookout over the back corner."""
    L = p.level
    main, storey = (-0.390, -0.100, -0.060, 0.170), 0.068
    top, rise = storey * 3, 0.36
    if L == 0:
        crate(p, *main, DEEP, 0.0, "concrete")
    walls(p, main, 0.0 if L == 0 else -0.03, top, "stucco", 3)
    lip, deep = 0.018, main[3] - main[1]
    tiled_hip(p, main, top, top + rise * deep, lip)
    if L == 0:
        ledge(p, main, top - rise * 2 * lip - 0.007, top - rise * 2 * lip + 0.0005, lip - 0.003)
        ledge(p, main, storey - 0.003, storey + 0.003, 0.005)
    if L == 0:  # ridge tiles
        a, b = main[0] + deep / 2, main[2] - deep / 2
        y, z, low = main[1] + deep / 2, top + rise * deep, top - rise * 2 * lip
        for q, r in (((a, y, z), (b, y, z)), ((main[0] - lip, main[1] - lip, low), (a, y, z)), ((main[2] + lip, main[1] - lip, low), (b, y, z)), ((main[2] + lip, main[3] + lip, low), (b, y, z))):
            rod(p, q, r, 0.0065, "tile")
    # Lookout.
    tower, peak = (-0.402, 0.085, -0.300, 0.187), 0.288
    walls(p, tower, -0.03, top, "stucco", 3, skip="fr")  # two sides stand in the house, but for a narrow strip
    for a, b in (((tower[0], tower[1]), (main[0], tower[1])), ((tower[2], main[3]), (tower[2], tower[3]))):
        upright(p, a, b, -0.03, top, plain(p, "cream", 0.015, 0.064))
    for a, b in zip(corners(tower), corners(tower)[1:] + corners(tower)[:1]):
        upright(p, a, b, top, top + 0.030, plain(p, "cream", 0.1, 0.05))
        m = 2 if L == 0 else 1
        for k in range(m):
            upright(p, along(a, b, k / m), along(a, b, (k + 1) / m), top + 0.030, peak, cell("arches", 1, 8))
    hip_roof(p, tower, peak, peak + 0.040, "tile", lip=0.014)
    if L < 2:
        ledge(p, tower, peak - 0.016, peak - 0.0095, 0.012)
        ledge(p, tower, top + 0.026, top + 0.031, 0.006) if L == 0 else None
    # Arches with a terrace on them.
    porch, z = (-0.335, -0.155, -0.115, -0.100), 0.066
    if L < 2:
        a, b, c, d = corners(porch)
        arches(p, a, b, 0.006 if L == 0 else -0.03, z, 3, "cream", steps=3)
        for q, t in ((b, c), (d, a)):
            upright(p, q, t, -0.03, z, sunk(cell("arches", 1, 8), -0.03, z))
        plate(p, (porch[0] - 0.004, porch[1] - 0.004, porch[2] + 0.004, porch[3]), z, z + 0.004, (p.sheet.covers["terrace"][0], 0.1, 0.6))
        balustrade(p, [d, a, b, c], z + 0.004, both=False)
        for f in (0.30, 0.50, 0.70):
            picture(p, main, "f", f, z + 0.005, 0.036, 0.052, GLASS)
        if L == 0:
            crate(p, *porch, DEEP, 0.006, "concrete", ("tile", 0.2, 0.1, (0.1, 0.5)), skip="b")
            door(p, main, "f", 0.5, 11, 0.044, 0.056)
            crate(p, -0.262, -0.170, -0.188, -0.155, DEEP, 0.004, WHITE, WHITE, skip="b")
    else:
        crate(p, *porch, -0.03, z + 0.012, cell("arches", 7, 8), ("concrete", 0.3, 0.1), skip="b", r=cell("arches", 1, 8), l=cell("arches", 1, 8))
    for f in (0.125, 0.875) if L == 0 else ():
        balcony(p, main, "f", f - 0.075, f + 0.075, storey + 0.004, 0.020)
    balcony(p, main, "f", 0.29, 0.71, storey * 2 + 0.003, 0.022)
    stack(p, -0.135, 0.075, top + 0.060, top + 0.122, "cream", 0.010)
    # Kitchen and maids' rooms behind.
    wing = (-0.225, 0.170, -0.070, 0.370)
    walls(p, wing, 0.0 if L == 0 else -0.03, 0.124, "pink", 2, skip="f")
    hip_roof(p, wing, 0.124, 0.160, "oldtile", turn=True)
    door(p, wing, "l", 0.4, 15)


def crowned_house(p):
    """Brick and stone, a bay window over two storeys; in the 1970s the heirs set a storey of glass on its tile roof."""
    L = p.level
    main, storey = (0.050, -0.080, 0.395, 0.170), 0.070
    top = storey * 3
    if L == 0:
        crate(p, *main, DEEP, 0.0, "concrete")
    walls(p, main, 0.0 if L == 0 else -0.03, top, "estate", 3)
    # What is left of the old roof: a skirt of tiles round the new storey.
    lip, inn, low, rim = 0.014 if L < 2 else 0.0, 0.036, top - 0.004, top + 0.030
    o, i_ = corners((main[0] - lip, main[1] - lip, main[2] + lip, main[3] + lip)), corners((main[0] + inn, main[1] + inn, main[2] - inn, main[3] - inn))
    for k in range(4):
        j = (k + 1) % 4
        covered(p, [(*o[k], low), (*o[j], low), (*i_[j], rim), (*i_[k], rim)], "tile")
        if L == 0:
            rod(p, (*o[k], low), (*i_[k], rim), 0.006, "tile")
    if L == 0:
        ledge(p, main, low - 0.008, low + 0.0005, lip - 0.002)
        ledge(p, main, storey - 0.003, storey + 0.003, 0.005)
    crown = (*i_[0], *i_[2])
    z0, z1 = rim - 0.004, rim + 0.056
    a, b, c, d = i_
    m = along(a, b, 0.5)
    for q, r in ((a, m), (m, b), (b, c), (d, a)):
        upright(p, q, r, z0, z1, GLASS)
    glazed(p, c, d, z0, z1, "annexe", 3)
    eaves = (crown[0] - 0.024, crown[1] - 0.030, crown[2] + 0.024, crown[3] + 0.016)
    plate(p, eaves, z1, z1 + 0.008, WHITE if L == 0 else ("flat", 0.3, 0.05))
    if L == 0:
        flat(p, (eaves[0] + 0.006, eaves[1] + 0.006, eaves[2] - 0.006, eaves[3] - 0.006), z1 + 0.009, ("flat", 0.3, 0.05))
        for x in (crown[0] - 0.018, (crown[0] + crown[2]) / 2, crown[2] + 0.018):
            rod(p, (x, crown[1] - 0.022, low + 0.006), (x, crown[1] - 0.022, z1), 0.004, "steel")
        crate(p, 0.150, 0.060, 0.185, 0.090, z1 + 0.008, z1 + 0.024, cell("panes", 14, 16), "steel")
    tank(p, 0.300, 0.085, z1 + 0.008, "concrete", 0.020, 0.026)
    # Bay window with a balcony on it.
    bay, zb = [(0.085, main[1]), (0.108, -0.125), (0.197, -0.125), (0.220, main[1])], storey * 2
    for k in range(2):
        z = k * storey if k else 0.0 if L == 0 else -0.03
        for (q, r), n in zip(zip(bay, bay[1:]), (1, 2, 1)):
            glazed(p, q, r, z, (k + 1) * storey, "estate", n, k)
    if L == 0:
        for q, r in zip(bay, bay[1:]):
            upright(p, q, r, DEEP, 0.0, "concrete")
    p.face([(*q, zb) for q in bay], [p.sheet.uv("concrete", q[0], 0.5 + q[1] * 2) for q in bay])
    balustrade(p, bay, zb, both=False)
    picture(p, main, "f", (0.1525 - main[0]) / (main[2] - main[0]), zb + 0.002, 0.050, 0.056, GLASS)
    # Porch on four columns.
    porch, z = (0.262, -0.140, 0.362, main[1]), 0.060
    if L < 2:
        plate(p, porch, z, z + 0.009, (p.sheet.covers["terrace"][0], 0.1, 0.6))
        c, d, e, f = corners((porch[0] + 0.003, porch[1] + 0.003, porch[2] - 0.003, porch[3]))
        balustrade(p, [f, c, d, e], z + 0.009, both=False)
        for x in (porch[0] + 0.010, porch[2] - 0.010) if L else (porch[0] + 0.010, porch[0] + 0.032, porch[2] - 0.032, porch[2] - 0.010):
            lathe(p, x, porch[1] + 0.011, [(0.0065, -0.02), (0.0055, z)], 5 if L == 0 else 3, "concrete", 0.1, 0.2)
        picture(p, main, "f", (0.312 - main[0]) / (main[2] - main[0]), 0.004, 0.046, 0.054, cell("entries", 6, 16))
        picture(p, main, "f", (0.312 - main[0]) / (main[2] - main[0]), z + 0.010, 0.040, 0.050, GLASS)
        if L == 0:
            crate(p, porch[0], porch[1], porch[2], porch[3], DEEP, 0.005, WHITE, WHITE, skip="b")
            crate(p, porch[0] + 0.016, porch[1] - 0.014, porch[2] - 0.016, porch[1], DEEP, 0.0025, WHITE, WHITE, skip="b")
    balcony(p, main, "f", 0.64, 0.88, storey * 2 + 0.003, 0.020)
    # Garage and terrace behind.
    wing = (0.175, 0.170, 0.385, 0.330)
    if L == 0:
        block(p, wing, "cream", 1, cover="terrace", high=0.066, blank="r")
    else:
        walls(p, wing, -0.03, 0.078, "cream", blank="r", skip="f")
        flat(p, wing, 0.078, (p.sheet.covers["terrace"][0], 0.2, 0.6))
    picture(p, wing, "l", 0.5, 0.0, 0.100, 0.050, cell("wide", 1, 8))


def mansions(p):
    L = p.level
    patch(p, SITE, "concrete", far=True)
    loggia_house(p)
    crowned_house(p)
    # Front gardens behind the railing, a drive between the houses.
    y = -0.405
    lawn(p, (-0.415, -0.392, -0.262, -0.165), far=True)
    lawn(p, (-0.188, -0.392, -0.062, -0.165), far=True)
    lawn(p, (0.062, -0.392, 0.275, -0.135), far=True)
    lawn(p, (0.350, -0.392, 0.415, -0.150), far=True)
    paving(p, (-0.258, -0.43, -0.192, -0.155), "terrace")
    paving(p, (0.279, -0.43, 0.346, -0.140), "terrace")
    paving(p, (-0.050, -0.43, 0.040, 0.400), "felt")
    for a, b in ((-0.425, -0.262), (-0.188, -0.057), (0.047, 0.275), (0.350, 0.425)):
        railing(p, (a, y), (b, y))
    for x in (-0.262, -0.188, -0.053, 0.043, 0.275, 0.350) if L == 0 else ():
        pier(p, x, y)
    if L < 2:  # garden walls
        for a, b, high in (((-0.428, 0.420), (-0.428, y), 0.030), ((0.428, y), (0.428, 0.420), 0.030), ((0.424, 0.420), (-0.424, 0.420), 0.036)):
            if L == 0:
                court(p, [a, b], "cream", high)
                continue
            for c, d in (beside(a, b, 0.002), beside(b, a, 0.002)):
                upright(p, c, d, -0.03, high, plain(p, "cream", 0.14, high))
    hedge(p, (-0.062, -0.385), (-0.062, -0.120), 0.024, 0.014)
    if L == 0:
        hedge(p, (0.056, -0.135), (0.056, -0.385), 0.024, 0.014)
    if L == 0:  # fountain
        x, y = 0.165, -0.265
        n = 8
        lathe(p, x, y, [(0.036, -0.02), (0.036, 0.012)], n, "stone", 0.2, 0.1)
        lathe(p, x, y, [(0.036, 0.012), (0, 0.0122)], n, *WATER[:3], rows=(0.1, 0.4))
        lathe(p, x, y, [(0.004, 0.010), (0.015, 0.032), (0, 0.033)], 5, "concrete", 0.1)
    if L == 0:
        beds(p, (-0.410, -0.190, -0.345, -0.168), (5,), turn=True)
    if L == 0:
        beds(p, (0.075, -0.158, 0.225, -0.138), (5,), turn=True)
    if L == 0:
        beds(p, (0.110, -0.385, 0.225, -0.362), (5,), turn=True)
    for x, v, h in ((-0.355, -0.290, 0.235), (-0.125, -0.290, 0.225), (0.365, -0.255, 0.210)):
        palm_tree(p, x, v, h, 0.074)
    tree(p, -0.330, 0.300, 0.072, 3)
    tree(p, 0.105, 0.340, 0.066, 2)
    if L == 0:
        lawn(p, (-0.415, 0.215, -0.240, 0.405))
    if L == 0:
        lawn(p, (0.050, 0.190, 0.165, 0.405))
    car(p, -0.006, -0.245, 0, 6)
    if L == 0:
        for x, v, s in ((-0.285, -0.200, 0.016), (-0.170, -0.200, 0.016)):
            shrub(p, x, v, s)


def build(variant):
    """Homes of the city's rich from Mexico to Buenos Aires, 1946 to about 2000: the modern block and the two old mansions."""
    def one(sheet, level):
        p = Part(sheet, level)
        (flats, mansions)[variant - 1](p)
        return p.done()
    return one
