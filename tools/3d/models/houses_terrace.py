"""The model houses_terrace, built by tools/3d/houses.py, which also paints its texture."""
from houses import *
from models.flats_slab_01 import cloth, crate, finish, lathe, level, rod, tree, upright
from models.houses_close import DARK, GREY, RED, TAR, Close, aerial, bay, car, chimney, door, dormer, gate, lamp, pane, slope

EDGE, SIDE = 0.465, 0.458  # half of the plot, along y and x
OVER = 0.009  # eaves
# Bands of ground from the front to the back: upper limit, strip, repeat, rows.
BANDS = ((-0.376, "road", 1.0, (0, 1)), (-0.318, "path", 1.6, (0, 1)), (-0.196, None, 0, 0), (-0.055, "path", 1.3, (0, 1)),
         (0.0, "tile_grey", 1.6, (0.85, 0.15)), (0.110, "path", 1.3, (1, 0)), (0.226, None, 0, 0),
         (0.336, "road", 1.0, (0, 1)), (EDGE, "path", 1.5, (0, 1)))
FAR = ((-0.318, "road", 1.0, (0, 1)), (-0.250, None, 0, 0), (0.0, "path", 1.3, (0, 1)), (0.226, "path", 1.3, (0, 1)), *BANDS[-2:])  # level 2
# Pairs of houses that share a chimney: ends, eaves, ridge, tiles, fronts (a kind of wall or a cell of the strip plain),
# shift of the painted doors, pots, whether there is a back addition, back wall. In the frame of the row, which faces -y.
ROW_A = ((-0.340, -0.118, 0.166, 0.232, (GREY, GREY), ("brick", 3), 0.0, 3, True, "brick"),
         (-0.118, 0.104, 0.158, 0.224, (GREY, RED), ("brick", 0), 0.5, 2, True, "brick"),
         (0.234, 0.456, 0.150, 0.216, (GREY, GREY), ("render", "brick"), 0.0, 3, True, "render"))
ROW_B = ((-0.456, -0.228, 0.150, 0.214, (RED, RED), ("brick", "render"), 0.5, 2, True, "brick"),
         (-0.228, 0.0, 0.157, 0.221, (RED, GREY), ("brick", 5), 0.0, 3, True, "render"),
         (0.0, 0.228, 0.164, 0.228, (GREY, GREY), ("brick", "render"), 0.0, 3, True, "brick"),
         (0.228, 0.456, 0.171, 0.235, (RED, RED), ("brick", "brick"), 0.5, 3, True, "brick"))
ROW_C = ((-0.456, -0.234, 0.152, 0.212, (GREY, GREY), ("brick", 4), 0.0, 2, False, "brick"),
         (-0.234, -0.012, 0.160, 0.220, (RED, GREY), (7, "brick"), 0.5, 2, False, "render"))


def front(p, lod, a, b, eaves, kind, right, shift):
    """Street front of one house. The door is on the right, or on the left if right is set, next to that of the neighbour."""
    foot = -0.004 if lod == 0 else -0.05
    if lod or isinstance(kind, str):
        kind = kind if isinstance(kind, str) else "render"
        for i, storey in enumerate(("_low", "_up")):
            upright(p, (a, 0), (b, 0), eaves / 2 * i or foot, eaves / 2 * (i + 1), kind + storey, 0.5, 0.25 * right + shift)
        return
    upright(p, (a, 0), (b, 0), foot, eaves, "plain", 0.11, kind / 8 + 0.007)
    m, w = (a + b) / 2, (b - a) / 4 * (1 if right else -1)
    for x, z in ((m + w, 0.026), (m + w, 0.103), (m - w, 0.103)):
        upright(p, (x - 0.017, -0.003), (x + 0.017, -0.003), z, z + 0.038, "window", 1 / 8 - 0.004, 2 / 8 + 0.002)
    s, wide, rows = (170, 44, (0.30, 1)) if kind % 2 else (34, 60, (0.08, 1))  # red door, or green with a white frame
    upright(p, (m - w - 0.014, -0.003), (m - w + 0.014, -0.003), 0.0, 0.060, "entrance", wide / 1024, s / 1024, rows)


def roof(p, lod, a, b, deep, eaves, ridge, tiles, hips=(0, 0)):
    """Two slopes without gables; hips: how far the ends slope back. Returns the front slope for pane() and dormer()."""
    m = deep / 2
    z = eaves - OVER * (ridge - eaves) / m
    cuts = [(a, b, tiles[0])] if tiles[0] == tiles[1] else [(a, (a + b) / 2, tiles[0]), ((a + b) / 2, b, tiles[1])]
    for x0, x1, tile in cuts:
        r0, r1 = ((x0 + hips[0], m, ridge), (x1 - hips[1], m, ridge)) if len(cuts) == 1 else ((x0, m, ridge), (x1, m, ridge))
        s = (x1 - x0) * 3
        slope(p, [(x0, -OVER, z), (x1, -OVER, z), r1, r0], tile, a, s)
        slope(p, [(x1, deep + OVER, z), (x0, deep + OVER, z), r0, r1], tile, b, s)
    if hips[0]:
        slope(p, [(a, deep + OVER, z), (a, -OVER, z), (a + hips[0], m, ridge)], tiles[0], 0.1, 0.4)
    if hips[1]:
        slope(p, [(b, -OVER, z), (b, deep + OVER, z), (b - hips[1], m, ridge)], tiles[0], 0.1, 0.4)
    if lod == 0:
        upright(p, (a, -OVER), (b, -OVER), z - 0.008, z, "trim", 0.2, a, (0, 0.3))
    return -OVER, z, m, ridge


def party(p, lod, x, deep, sides, up=0.011, half=0.005):
    """Wall between two houses, standing up through the roof, with a coping. sides: eaves and ridge of the neighbours.
    14 triangles; at lod 1 its ends are pointed: 8."""
    eaves, ridge = max(sides, key=lambda q: q[1])
    grade = (ridge - eaves) / (deep / 2)
    y0, y1, m = -OVER - 0.003, deep + OVER + 0.003, deep / 2
    low, high, top = min(q[0] for q in sides) - 0.018, eaves + y0 * grade + up, ridge + up
    for e, ends in ((half, (y0, y1)), (-half, (y1, y0))):
        ring = [(ends[0], low), (ends[1], low), (ends[1], high), (m, top), (ends[0], high)]
        p.face([(x if lod and z == high else x + e, y, z) for y, z in ring], [p.sheet.uv("bond", 0.3 + y, 0.95 - 0.9 * (z - low) / (top - low)) for y, z in ring])
    a, b = x - half, x + half
    if lod:
        for q in ([(x, y0, high), (b, m, top), (a, m, top)], [(x, y1, high), (a, m, top), (b, m, top)]):
            p.face(q, [p.sheet.uv("path", s, t) for s, t in ((0.11, 0.45), (0.12, 0.05), (0.10, 0.05))])
    else:
        for q in ([(a, y0, high), (b, y0, high), (b, m, top), (a, m, top)], [(b, y1, high), (a, y1, high), (a, m, top), (b, m, top)]):
            p.quad(q, "path", 0.02, 0.1, (0.05, 0.45))
        upright(p, (a, y0), (b, y0), low, high, "path", 0.02, 0.1, (0.05, 0.45))
        upright(p, (b, y1), (a, y1), low, high, "path", 0.02, 0.1, (0.05, 0.45))


def gable(p, lod, a, b, high):
    """Blind end wall below the eaves."""
    for i in range(2 if lod == 0 else 1):
        n = 2 if lod == 0 else 1
        upright(p, a, b, high * i / n or (-0.004 if lod == 0 else -0.05), high * (i + 1) / n, "bond", 0.13, 0.2 * i)


def blind(p, x, u, v):
    """Small window in an end wall."""
    upright(p, (x, u), (x, v), 0.096, 0.132, "window", 1 / 8 - 0.004, 2 / 8 + 0.002)


def pair(p, lod, deep, data):
    """Two houses under one roof."""
    a, b, eaves, ridge, tiles, fronts, shift, pots, rear, back = data
    m = (a + b) / 2
    for k, kind in enumerate(fronts if lod == 0 or fronts[0] != fronts[1] else ()):
        front(p, lod, (a, m)[k], (m, b)[k], eaves, kind, k, shift)
    foot = -0.004 if lod == 0 else -0.05
    for i, storey in enumerate(("_low", "_up")):
        upright(p, (b, deep), (a, deep), eaves / 2 * i or foot, eaves / 2 * (i + 1), back + storey, 1.0, 0.75)
        if lod and fronts[0] == fronts[1]:
            upright(p, (a, 0), (b, 0), eaves / 2 * i or foot, eaves / 2 * (i + 1), fronts[0] + storey, 1.0)
    r = roof(p, lod, a, b, deep, eaves, ridge, tiles)
    chimney(p, lod, m, deep / 2, ridge - 0.045, ridge + 0.043, 0.027, 0.019 + 0.0135 * pots, "bond_pale" if shift else "bond", pots)
    if rear:  # kitchens and wash-houses under a lean-to roof
        x0, x1, y, z0, z1 = m - 0.050, m + 0.050, deep + 0.052, 0.074, 0.106
        upright(p, (x1, y), (x0, y), foot, z0, "brick_low", 0.5, 0.25 + shift)
        for q in ([(x1, deep, foot), (x1, y, foot), (x1, y, z0), (x1, deep, z1)], [(x0, y, foot), (x0, deep, foot), (x0, deep, z1), (x0, y, z0)]):
            p.quad(q, "bond", 0.06, 0.3)
        e = 0.005 if lod == 0 else 0
        slope(p, [(x1 + e, y + e, z0 - e * 0.6), (x0 - e, y + e, z0 - e * 0.6), (x0 - e, deep, z1), (x1 + e, deep, z1)], tiles[0], 0.2, 0.3, (0.3, 1))
    return r


def row(p, lod, deep, pairs, others=()):
    """Pairs of houses and the walls between them; others: (left, right, eaves, ridge) of different houses in the row."""
    slopes = [pair(p, lod, deep, data) for data in pairs]
    units = sorted([q[:4] for q in pairs] + list(others))
    for x in sorted({q[0] for q in units} | {q[1] for q in units}):
        near = [q[2:] for q in units if x in q[:2]]
        if len(near) == 2 or not any(x in q[:2] for q in others):
            party(p, lod, x, deep, near)
        if len(near) == 1 and x in {q for data in pairs for q in data[:2]}:
            left = any(x == q[0] for q in units)
            gable(p, lod, *(((x, deep), (x, 0)) if left else ((x, 0), (x, deep))), near[0][0])
    return slopes


def shop(p, lod, deep, a, b, eaves, ridge):
    """Corner shop with a hipped roof, two show fronts and awnings."""
    low, foot = eaves * 0.47, -0.004 if lod == 0 else -0.05
    for u, v, n in (((a, 0), (b, 0), 1), ((a, deep), (a, 0), 1), ((b, deep), (a, deep), 0)):
        upright(p, u, v, foot, low, *(("window", 1 / 8 - 0.004, 3 / 8 + 0.002) if n else ("brick_low", 0.5, 0.25)))
        upright(p, u, v, low, eaves, "render_up", 0.5, 0.25)
    roof(p, lod, a - OVER, b, deep, eaves, ridge, (RED, RED), (deep / 2 + OVER, 0))
    if lod:
        return
    for (x, y, turn, wide, out) in ((a + 0.036, 0, 0, 0.072, 0.034), (a, deep / 2, -90, 0.110, 0.022)):
        with p.at(x, y, turn):
            w, y1, z0, z1 = wide / 2, -out, 0.052, 0.074
            cut = ("washing", 1 / 32 - 0.002, 5 / 32 + 0.001)
            p.quad([(-w, y1, z0), (w, y1, z0), (w, -0.002, z1), (-w, -0.002, z1)], *cut)
            upright(p, (-w, y1), (w, y1), z0 - 0.008, z0, *cut)
            for q in ([(-w, 0, z0), (-w, y1, z0), (-w, 0, z1)], [(w, y1, z0), (w, 0, z0), (w, 0, z1)]):
                p.face(q, [p.sheet.uv("washing", 5 / 32 + s, 0.5) for s in (0.004, 0.006, 0.005)])


def infill(p, lod, deep, a, b, eaves, ridge):
    """House of about 1960 in a repaired gap: boards, wide windows, a garage and a low roof."""
    low, foot, m = 0.074, -0.004 if lod == 0 else -0.05, a + (b - a) * 0.52
    upright(p, (a, 0), (b, 0), foot, low, *(("garage", 0.4, 0.2) if lod else ("bond_pale", 0.13, 0.3)))
    upright(p, (a, 0), (b, 0), low, eaves, "dormer", 2 / 8, 0)
    upright(p, (b, deep), (a, deep), foot, low, "render_low", 0.5, 0.0)
    upright(p, (b, deep), (a, deep), low, eaves, "dormer", 2 / 8, 1 / 8)
    r = roof(p, lod, a, b, deep, eaves, ridge, (RED, RED))
    if lod:
        return
    upright(p, (a + 0.010, -0.003), (m - 0.004, -0.003), 0.0, 0.056, *gate(3))
    door(p, m + 0.030, 0, 3, 0.052, 0.062)
    crate(p, a + 0.008, -0.026, b - 0.008, 0, 0.063, 0.070, ("trim", 0.1, 0.1, (0, 0.3)), TAR, "b")
    pane(p, r, m, 0.35, 0.030, 0.34)


def pub(p, lod, a, b, deep):
    """Public house at the corner: tiled ground floor with coloured glass, hipped roof, tall chimneys, a hanging sign."""
    low, eaves, ridge, foot = 0.084, 0.176, 0.246, -0.004 if lod == 0 else -0.05
    o = [(a, 0), (b, 0), (b, deep), (a, deep)]
    for i, (n, wide) in enumerate(((1.0, 0.11), (0.5, 0.11), (1.0, 0.11), (0.5, 0.11))):
        u, v = o[i], o[(i + 1) % 4]
        upright(p, u, v, foot, low, *(("plain", wide, 4 / 8 + 0.007) if i != 2 else ("brick_low", 1.0, 0.0)))
        upright(p, u, v, low, eaves, "brick_up", n, 0.25 * i)
    roof(p, lod, a - OVER, b + OVER, deep, eaves, ridge, (GREY, GREY), (deep * 0.55, deep * 0.55))
    chimney(p, lod, a + 0.070, deep / 2, ridge - 0.03, ridge + 0.050, 0.050, 0.028, pots=3)
    if lod:
        return
    m = (a + b) / 2
    for x in (m - 0.070, m + 0.070):
        upright(p, (x - 0.032, -0.003), (x + 0.032, -0.003), 0.022, 0.070, "window", 1 / 8 - 0.004, 4 / 8 + 0.002)
    upright(p, (b + 0.003, deep / 2 - 0.030), (b + 0.003, deep / 2 + 0.030), 0.022, 0.070, "window", 1 / 8 - 0.004, 4 / 8 + 0.002)
    upright(p, (a - 0.003, deep / 2 + 0.030), (a - 0.003, deep / 2 - 0.030), 0.022, 0.070, "window", 1 / 8 - 0.004, 4 / 8 + 0.002)
    door(p, m, 0, 4, 0.056, 0.074)
    crate(p, a - 0.007, -0.007, b + 0.007, deep, low - 0.005, low + 0.004, ("plain", 0.1, 7 / 8 + 0.01, (0, 0.5)), ("path", 0.1, 0.1), "b")  # cornice
    rod(p, (m + 0.034, -0.030, 0.128), (m + 0.034, 0, 0.128), 0.006, DARK[0], DARK[2], False)
    crate(p, m + 0.032, -0.030, m + 0.037, -0.006, 0.098, 0.124, ("plain", 0.02, 7 / 8 + 0.03), None)


def wall(p, x0, y0, x1, y1, high, skip=""):
    """Brick wall with a coping."""
    wide = max(x1 - x0, y1 - y0)
    crate(p, x0, y0, x1, y1, 0.0, high, ("bond", wide * 0.9, x0 + y0, (0, 0.6)), ("path", wide, 0.1, (0.05, 0.45)), skip)


def yards(p, lod, deep, pairs, length, kinds):
    """Back yards in the frame of a row: walls, gates to the lane, coal sheds and what grows there."""
    y0, y1 = deep, deep + length
    ends = [pairs[0][0], pairs[-1][1]]
    if lod:
        return
    wall(p, ends[0], y1 - 0.007, ends[1], y1, 0.034, "rl")
    for n, (a, b, *_) in enumerate(pairs):
        m, kind = (a + b) / 2, kinds[n]
        for x in {a, b} if n == 0 or pairs[n - 1][1] != a else {b}:
            e = 0.0035 * (1 if x == ends[0] else -1 if x == ends[1] else 0)
            wall(p, x + e - 0.0035, y0, x + e + 0.0035, y1 - 0.007, 0.034, "fb")
        if kind:
            wall(p, m - 0.0035, y0 + 0.052, m + 0.0035, y1 - 0.007, 0.034, "fb")
        for x in (m - 0.028, m + 0.028):
            upright(p, (x + 0.021, y1 + 0.003), (x - 0.021, y1 + 0.003), 0.0, 0.037, *gate(5 if kind else 4))
        for side in (-1, 1):  # coal sheds in the outer corners
            if (kind + side) % 3 == 1:
                x = b - 0.022 if side > 0 else a + 0.022
                x0, x1, y = x - 0.019, x + 0.019, y1 - 0.038
                upright(p, (x0, y), (x1, y), 0.0, 0.050, "shed", 1 / 8 - 0.004, 0.002)
                for q in ([(x1, y, 0), (x1, y1 - 0.004, 0), (x1, y1 - 0.004, 0.038), (x1, y, 0.050)], [(x0, y1 - 0.004, 0), (x0, y, 0), (x0, y, 0.050), (x0, y1 - 0.004, 0.038)]):
                    p.quad(q, "bond", 0.04, 0.3)
                p.quad([(x1, y1, 0.0375), (x0, y1, 0.0375), (x0, y - 0.003, 0.051), (x1, y - 0.003, 0.051)], *TAR)
            elif (kind + side) % 3 == 2:  # a patch of grass or cabbages
                x0, x1 = (m + 0.012, b - 0.010) if side > 0 else (a + 0.010, m - 0.012)
                level(p, x0, y0 + 0.060, x1, y1 - 0.012, 0.007, "vegetables" if kind % 2 else "lawn", 0.1, 0.1 * n)


def van(p, x, y, k, turn):
    """Delivery van in colour k of the strip plain. 22 triangles."""
    with p.at(x, y, turn + 90):  # its nose to -x
        paint_, w = ("plain", 0.06, k / 8 + 0.02), 0.019
        crate(p, -0.024, -w, 0.046, w, 0.005, 0.050, paint_, ("plain", 0.06, k / 8 + 0.04, (0.2, 0.4)))
        crate(p, -0.046, -w, -0.024, w, 0.005, 0.024, paint_, None, "r")
        p.quad([(-0.046, w, 0.024), (-0.046, -w, 0.024), (-0.024, -w, 0.046), (-0.024, w, 0.046)], *DARK)


def ground(p, lod):
    E, y0 = EDGE, -EDGE
    if lod < 2:
        level(p, -SIDE, -0.318, -0.438, -0.196, 0.003, "path", 0.05)  # beside the shop
    crate(p, -SIDE, -E, SIDE, E, -0.12, 0.003, ("path", 1, 0))
    for y1, strip, wide, rows in FAR if lod == 2 else BANDS:
        if strip:
            level(p, -SIDE, y0, SIDE, y1, 0.003, strip, wide, 0.0, rows)
        y0 = y1


def simple(p):
    """Level 2: three long rows."""
    for y, turn, deep, a, b, eaves, ridge, strip, tile in ((-0.318, 0, 0.122, -0.456, 0.456, 0.160, 0.228, "brick", GREY), (0.226, 180, 0.116, -0.456, 0.456, 0.160, 0.226, "brick", RED),
                                                           (0.354, 0, 0.106, -0.456, -0.012, 0.157, 0.218, "render", GREY), (0.350, 0, 0.110, 0.196, 0.456, 0.176, 0.246, "brick", GREY)):
        with p.at(0, y, turn):
            n = round((b - a) / 0.11) / 2
            for i, storey in enumerate(("_low", "_up")):
                for u, v in (((a, 0), (b, 0)), ((b, deep), (a, deep))):
                    upright(p, u, v, eaves / 2 * i or -0.05, eaves / 2 * (i + 1), strip + storey, n)
            for x, u, v in ((a, deep, 0), (b, 0, deep)):
                ring = [(u, -0.05), (v, -0.05), (v, eaves), (deep / 2, ridge), (u, eaves)]
                p.face([(x, *q) for q in ring], [p.sheet.uv("bond", 0.3 + q[0], 0.9 - q[1] * 3) for q in ring])
            roof(p, 2, a, b, deep, eaves, ridge, (tile, tile))
            count = 2 if n > 3 else 1
            for k in range(count):
                x = a + (b - a) * (k + 0.5) / count
                crate(p, x - 0.015, deep / 2 - 0.032, x + 0.015, deep / 2 + 0.032, ridge - 0.04, ridge + 0.060, ("bond", 0.05, 0.1), ("path", 0.03, 0.2))


def build(sheet, lod):
    """Working-class quarter of about 1900 to 1960: three brick terraces along two streets and a back lane, with yards, a corner
    shop, a public house and a newer house in a gap."""
    p = Close(sheet)
    ground(p, lod)
    if lod == 2:
        simple(p)
        return [finish(p, "terrace2")]
    with p.at(0, -0.318):
        deep, corner, newer = 0.122, (-0.438, -0.340, 0.174, 0.240), (0.104, 0.234, 0.146, 0.188)
        slopes = row(p, lod, deep, ROW_A, (corner, newer))
        shop(p, lod, deep, *corner)
        infill(p, lod, deep, *newer)
        yards(p, lod, deep, ROW_A, 0.141, (1, 3, 2))
        if lod == 0:
            for a, b, *_ in ROW_A:  # doorsteps, bay windows and low garden walls
                q, m = (b - a) / 8, (a + b) / 2
                c, d, e, f = (m - 0.046, -0.016, 0.003), (m + 0.046, -0.016, 0.003), (m + 0.040, 0, 0.011), (m - 0.040, 0, 0.011)
                p.quad([c, d, e, f], "path", 0.12, 0.1, (0.05, 0.45))
                for ring in ([(m - 0.046, 0, 0.003), c, f], [d, (m + 0.046, 0, 0.003), e]):
                    p.face(ring, [p.sheet.uv("path", s, 0.2) for s in (0.10, 0.11, 0.12)])
                for x, edge in ((a + q, a), (b - q, b)):
                    bay(p, x, 0, 0.050, 0.015, 0.0, 0.066, 0.013, GREY, 1)
                    x0, x1 = sorted((edge, m + (0.026 if edge == b else -0.026)))
                    crate(p, x0, -0.034, x1, -0.028, 0.0, 0.014, ("bond", 0.09, 0.1, (0, 0.4)), ("path", 0.1, 0.1, (0.05, 0.45)), "rb" if edge == b else "bl")
            dormer(p, slopes[0], ROW_A[0][0] + 0.054, 0.036, 0.034, 1, GREY, 0.18, 0.016)
            dormer(p, slopes[0], ROW_A[0][1] - 0.054, 0.036, 0.034, 2, GREY, 0.18, 0.016)
            pane(p, slopes[1], 0.050, 0.40)
            pane(p, slopes[2], 0.290, 0.40)
    with p.at(0, 0.226, 180):
        row(p, lod, 0.116, ROW_B)
        yards(p, lod, 0.116, ROW_B, 0.110, (2, 1, 0, 1))
        if lod == 0:
            blind(p, 0.459, 0.044, 0.074)
    with p.at(0, 0.354):
        row(p, lod, 0.106, ROW_C)
        if lod == 0:
            blind(p, -0.459, 0.068, 0.038)
    with p.at(0, 0.350):
        pub(p, lod, 0.196, 0.456, 0.110)
    # Small green between the third row and the public house.
    level(p, 0.006, 0.372, 0.180, 0.455, 0.007, "lawn", 0.2)
    tree(p, 0.120, 0.415, 0.062, 0.004, lod)
    for x, y, k, turn in ((-0.190, -0.396, 2, 90), (0.060, -0.396, 0, 90), (0.375, -0.444, 1, -90), (-0.330, 0.258, 3, -90)):
        if lod == 0 or k < 2:
            car(p, x, y, k, turn, 0.004, lod)
    if lod:
        return [finish(p, "terrace1")]
    van(p, -0.400, -0.396, 5, 90)
    for x, y, dy in ((-0.118, -0.371, -0.024), (0.040, 0.341, -0.024)):
        lamp(p, x, y, 0, dy, 0.125)
    for x, k in ((-0.285, 5), (0.110, 12)):  # washing across the lane
        for y in (-0.059, 0.004):
            lathe(p, x, y, [(0.0035, 0.030), (0.0035, 0.066)], 3, "trim", 0.03, 0.1)
        cloth(p, (x, -0.057), (x, 0.002), 0.036, 0.064, k, 5)
    for x, y, z, turn in ((-0.229, -0.257, 0.281, 20), (0.114, 0.168, 0.277, -30)):
        aerial(p, x, y, z, z + 0.040, turn)
    return [finish(p, "terrace0")]
