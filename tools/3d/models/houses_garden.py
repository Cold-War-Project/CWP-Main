"""The model houses_garden, built by tools/3d/houses.py, which also paints its texture."""
import math

from houses import *
from models.flats_slab_01 import cloth, crate, finish, hedge, lathe, level, rod, tree, upright
from models.houses_close import DARK, RED, WATER, Close, bed, blossom, car, chimney, hut, lamp, on, round_, shell, slope, tent

EX, EY = 0.46, 0.44  # half of the plot
PLINTH, STOREY, OVER = 0.015, 0.080, 0.012
WHITE, CREAM, SAND, PINK, GREEN, BLUE, GREY, OCHRE = range(8)  # cells of the strip plain
GRAVEL = ("plain", 0.10, SAND / 8 + 0.012)
COPPER = ("cars", 0.034, 3 / 8 + 0.056, (0.2, 0.8))
AXIS = 0.06  # x of the gateway and of the path that leads to it


def tone(k, wide=0.110):
    return "plain", wide, k / 8 + 0.007


def shutters(k):
    """Window k (0 to 3) between green shutters, cut out of the painted storey; 0 and 3 have a flower box. 1.4 : 1."""
    return "render_up", 196 / 1024, k % 4 / 4 + 30 / 1024, (16 / 76, 60 / 76)


def cell(strip, k):
    return strip, 1 / 8 - 0.004, k / 8 + 0.002


SASH = cell("window", 2)


def picture(p, x, z, wide, high, cut, out=0.003):
    """Picture on the front wall, y = 0. 2 triangles."""
    upright(p, (x - wide / 2, -out), (x + wide / 2, -out), z, z + high, *cut)


def windows(p, xs, storeys, seed=0, top=None):
    """Windows on the front wall: shutters, on the storey top plain sashes."""
    for i in storeys:
        for n, x in enumerate(xs):
            z = PLINTH + i * STOREY + 0.023
            picture(p, x, z, *((0.032, 0.036, SASH) if i == top else (0.054, 0.039, shutters(n * 3 + i + seed))))


def door(p, lod, x, k, shift=0.0, w=0.028):
    """Front door with a sloping hood, shift from its middle. 7 triangles; w = 0 leaves the hood out."""
    picture(p, x, 0.0, 0.044, 0.062, cell("entrance", k))
    if lod == 0 and w:
        x, y, z0, z1 = x + shift, -0.024, 0.062, 0.076
        slope(p, [(x - w, y, z0), (x + w, y, z0), (x + w, 0, z1), (x - w, 0, z1)], RED, 0.1, 0.15, (0.4, 1))
        for ring in ([(x - w, 0, z0), (x - w, y, z0), (x - w, 0, z1)], [(x + w, y, z0), (x + w, 0, z0), (x + w, 0, z1)]):
            p.face(ring, [p.sheet.uv("trim", 0.1 + s, 0.2) for s in (0, 0.01, 0.02)])


# Houses, each in a frame of its own: the front is y = 0, the left end x = 0

def walls(p, lod, long, deep, high, colours, skip=""):
    """Plaster walls on a grey foot; several colours are houses in a row. skip: f, r, b, l."""
    foot, low = (-0.004, PLINTH) if lod == 0 else (-0.05, -0.05)
    if lod == 0:
        crate(p, 0, 0, long, deep, foot, low, tone(GREY), None, skip)
    n = len(colours)
    for k, colour in enumerate(colours):
        a, b = long * k / n, long * (k + 1) / n
        crate(p, a, 0, b, deep, low, high, tone(colour), None, skip + "r" * (k < n - 1) + "l" * (k > 0))


def roof(p, lod, long, deep, eaves, ridge, hips=(1, 1)):
    """Hipped roof along x with a gutter; hips: slope of the ends, 0 where the roof runs into another house.
    Returns the front slope for the dormers."""
    half = deep / 2 + OVER
    z = eaves - OVER * (ridge - eaves) / (deep / 2)
    a, b, c, d, m = -OVER * bool(hips[0]), long + OVER * bool(hips[1]), -OVER, deep + OVER, deep / 2
    r0, r1 = (a + half * hips[0], m, ridge), (b - half * hips[1], m, ridge)
    sides = [((a, c), (b, c), (r1, r0)), ((b, d), (a, d), (r0, r1))]
    sides += [((b, c), (b, d), (r1,))] * bool(hips[1]) + [((a, d), (a, c), (r0,))] * bool(hips[0])
    for k, (u, v, top) in enumerate(sides):
        slope(p, [(*u, z), (*v, z), *top], RED, 0.37 * k + long, math.dist(u, v) * 2.2)
        if lod == 0:
            upright(p, u, v, z - 0.007, z, "trim", 0.15, 0.3, (0, 0.3))
    return c, z, m, ridge


def hood(p, x0, x1, y0, y1, y2, z, top):
    """Small hipped roof that runs back into a larger one; y1, y2: back ends of the eaves and of the ridge. 5 triangles."""
    m, y = (x0 + x1) / 2, y0 + (x1 - x0) * 0.45
    slope(p, [(x0, y0, z), (x1, y0, z), (m, y, top)], RED, 0.1, 0.15, (0.2, 1))
    slope(p, [(x0, y1, z), (x0, y0, z), (m, y, top), (m, y2, top)], RED, 0.3, 0.15, (0.2, 1))
    slope(p, [(x1, y0, z), (x1, y1, z), (m, y2, top), (m, y, top)], RED, 0.6, 0.15, (0.2, 1))


def dormer(p, lod, r, x, k, wide=0.044, high=0.034, f=0.16):
    """Dormer with a hipped roof. 9 triangles."""
    grade = (r[3] - r[1]) / (r[2] - r[0])
    y, z = on(r, f)
    a, b, o, back = x - wide / 2, x + wide / 2, 0.006, y + high / grade
    upright(p, (a, y), (b, y), z - 0.002, z + high, *cell("dormer", k))
    for ring in ([(b, y, z), (b, back, z + high), (b, y, z + high)], [(a, back, z + high), (a, y, z), (a, y, z + high)]):
        p.face(ring, [p.sheet.uv("dormer", 0.002 + s, t) for s, t in ((0, 0.9), (0.012, 0.3), (0, 0.3))])
    hood(p, a - o, b + o, y - o, back, back + 0.020 / grade, z + high, z + high + 0.020)


def eyebrow(p, r, x, wide=0.070, high=0.024, f=0.22):
    """Low curved dormer. 9 triangles."""
    grade = (r[3] - r[1]) / (r[2] - r[0])
    y, z = on(r, f)
    arc = [(math.cos(a), math.sin(a)) for a in (math.pi * k / 4 for k in range(5))]
    front = [(x + wide / 2 * c, y - 0.004, z + high * s) for c, s in arc]
    p.face(front, [p.sheet.uv("window", (6 * 128 + 64 + 42 * c) / 1024, 0.48 - 0.36 * s) for c, s in arc])
    edge = [(q[0], q[1] - 0.003, q[2] + 0.002) for q in front[::-1]]
    back = [(q[0], y + (q[2] - z) / grade, q[2]) for q in edge]
    for k in range(4):
        ring = [edge[k], edge[k + 1], back[k + 1], back[k]]
        s = [0.1 + 0.02 * k, 0.12 + 0.02 * k]
        uvs = [p.sheet.uv(RED, u, t) for u, t in ((s[0], 0.98), (s[1], 0.98), (s[1], 0.3), (s[0], 0.3))]
        drop = {0: 3, 3: 2}.get(k)  # the ends lie on the roof
        p.face([q for i, q in enumerate(ring) if i != drop], [q for i, q in enumerate(uvs) if i != drop])


def balcony(p, lod, x, i, k, wide=0.058, deep=0.027):
    """Balcony of storey i with a railing, a flower box and a French window. 18 triangles, 8 at lod 1."""
    z, a, b = PLINTH + i * STOREY, x - wide / 2, x + wide / 2
    high = z + 0.030
    rail = ("fence", 0.11, 4 / 8 + 0.004)
    crate(p, a, -deep, b, 0, z - 0.004, high, rail, None, "b")
    if lod:
        return level(p, a, -deep, b, 0, high - 0.012, *tone(GREY, 0.05))
    e = 0.003
    picture(p, x, z + 0.004, 0.040, 0.060, cell("entrance", 6))
    level(p, a, -deep, b, 0, z + 0.004, *tone(GREY, 0.05))
    for u, v in (((a + e, -deep + e), (a + e, 0)), ((b - e, 0), (b - e, -deep + e))):
        upright(p, u, v, z + 0.004, high, *rail)
    crate(p, a + 0.004, -deep - 0.003, b - 0.004, -deep + 0.004, high - 0.008, high + 0.004, ("flowers", 0.06, k / 8 + 0.01), ("flowers", 0.06, k / 8 + 0.03), "rbl")


def tower(p, lod, x, r, k, wide=0.054, out=0.026, high=0.288):
    """Stair tower with a tall window and the front door. r: slope of the main roof."""
    a, b, foot, top = x - wide / 2, x + wide / 2, -0.004 if lod == 0 else -0.05, high + 0.034
    grade = (r[3] - r[1]) / (r[2] - r[0])
    behind = [r[0] + (z - r[1]) / grade for z in (high, top)]
    crate(p, a, -out, b, behind[0], foot, high, tone(CREAM, 0.05), None, "b")
    o = 0.007
    hood(p, a - o, b + o, -out - o, *behind, high, top)
    with p.at(0, -out):
        w, z0, z1 = 0.014, 0.086, 0.258
        p.quad([(x + w, -0.003, z0), (x + w, -0.003, z1), (x - w, -0.003, z1), (x - w, -0.003, z0)], "glass", 8 / 32 + 0.004, 0.0, (0.0, 0.79))  # panes one above the other
        door(p, lod, x, k)
    if lod == 0:
        for u, v in (((a - o, -out - o), (b + o, -out - o)), ((b + o, -out - o), (b + o, 0.02)), ((a - o, 0.02), (a - o, -out - o))):
            upright(p, u, v, high - 0.006, high, "trim", 0.1, 0.3, (0, 0.3))


def gateway(p, lod, wide=0.140, deep=0.158, high=0.286, ridge=0.384, half=0.036, spring=0.048):
    """Gatehouse with an arched passage and a ridge turret; the frame has its middle at x = 0."""
    w, foot, n = wide / 2, -0.004 if lod == 0 else -0.05, (4, 3)[lod]
    arc = [(half * math.cos(math.pi * k / n), spring + half * math.sin(math.pi * k / n)) for k in range(n + 1)]

    def plaster(points):
        p.face(points, [p.sheet.uv("plain", CREAM / 8 + 0.06 + q[0] * 0.6, 0.95 - 0.9 * q[2] / high) for q in points])

    for y, turn in ((0, 0), (deep, 180)):
        with p.at(0, y, turn):
            for a, b in ((-w, -half), (half, w)):
                plaster([(a, 0, foot), (b, 0, foot), (b, 0, high), (a, 0, high)])
            for (x1, z1), (x0, z0) in zip(arc, arc[1:]):
                plaster([(x0, 0, z0), (x1, 0, z1), (x1, 0, high), (x0, 0, high)])
            windows(p, (-0.034, 0.034), (1, 2)[lod:], 0, 2)
            if lod == 0:  # stone frame of the arch
                line, k = [(half, 0.0), *arc, (-half, 0.0)], 1.24
                outer = [(x * k, spring + (z - spring) * k if z > spring else z) for x, z in line]
                for i in range(len(line) - 1):
                    (a, b), (c, d) = line[i:i + 2], outer[i:i + 2]
                    p.quad([(d[0], -0.004, d[1]), (b[0], -0.004, b[1]), (a[0], -0.004, a[1]), (c[0], -0.004, c[1])], "trim", 0.03, 0.1 * i, (0.05, 0.3))
    # Passage and side walls.
    for a, b in zip([(half, foot), *arc], [*arc, (-half, foot)]):
        p.quad([(a[0], deep, a[1]), (a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], deep, b[1])], *tone(WHITE, 0.08))
    crate(p, -w, 0, w, deep, foot, high, tone(CREAM), None, "fb")
    with p.at(w, 0, 90):
        roof(p, lod, deep, wide, high, ridge)
    m, e = deep / 2, 0.016
    crate(p, -e, m - e, e, m + e, ridge - 0.024, 0.420, cell("window", 7))
    lathe(p, 0, m, [(0.030, 0.418), (0.013, 0.434), (0, 0.458)] if lod == 0 else [(0.030, 0.418), (0, 0.456)], 4, *COPPER, turn=math.pi / 4)
    if lod == 0:
        lathe(p, 0, m, [(0.0035, 0.446), (0.0035, 0.466)], 3, *DARK)


# The blocks

def back(p, lod):
    """Three storeys across the back of the court, with the gateway."""
    deep, eaves, ridge = 0.130, PLINTH + 3 * STOREY, 0.340
    # Left end and length, slopes of the ends, bays on the court and behind, stairs, balconies, dormers, chimneys.
    for x, long, hips, fronts, backs, stair, out, low, stacks in (
            (-0.440, 0.430, (1, 0), (0.150, 0.212, 0.400), (0.045, 0.130, 0.215, 0.300, 0.385), 0.277, 0.340, (0.110, 0.200, 0.352), (0.200,)),
            (0.130, 0.310, (0, 1), (0.036, 0.222, 0.280), (0.045, 0.155, 0.265), 0.160, 0.095, (0.090, 0.222), (0.200,))):
        with p.at(x, 0.235):
            walls(p, lod, long, deep, eaves, (OCHRE,), "r" if hips[0] else "l")
            with p.at(0 if hips[0] else -0.050, 0):  # into the roof of the gatehouse
                r = roof(p, lod, long + 0.050, deep, eaves, ridge, hips)
            windows(p, fronts, range(3), 0, 2)
            for i in (1, 2):
                balcony(p, lod, out, i, i + 2 * (x > 0))
            picture(p, out, PLINTH + 0.023, 0.054, 0.039, shutters(1))
            tower(p, lod, stair, r, 4 if x < 0 else 0)
            for e in low if lod == 0 else ():
                eyebrow(p, r, e)
            for e in stacks:
                chimney(p, lod, e, deep / 2 + 0.012, ridge - 0.030, ridge + 0.050, 0.042, 0.024, "bond_pale", 2)
            if lod == 0:
                upright(p, (0, -0.003), (long, -0.003), PLINTH + STOREY - 0.002, PLINTH + STOREY + 0.004, "trim", 0.3, 0.1, (0, 0.25))
            with p.at(long, deep, 180):
                windows(p, backs if lod == 0 else backs[::2], range(3), 1, 2)
                if lod == 0 and x < 0:
                    eyebrow(p, r, long / 2)
            if lod == 0:
                with p.at(*((0, deep, -90) if hips[0] else (long, 0, 90))):
                    windows(p, (deep / 2,), range(3), 2, 2)
    with p.at(AXIS, 0.221):
        gateway(p, lod)


def wing(p, lod):
    """Two storeys along the left side, running into the back block."""
    long, deep, eaves, ridge = 0.335, 0.115, PLINTH + 2 * STOREY, 0.250
    walls(p, lod, long, deep, eaves, (GREEN,), "r")
    r = roof(p, lod, long, deep, eaves, ridge, (1, 0))
    windows(p, (0.040, 0.170, 0.300), (0,), 1)
    windows(p, (0.040, 0.105, 0.170, 0.235, 0.300)[::1 if lod == 0 else 2], (1,))
    for k, x in enumerate((0.105, 0.235)):
        door(p, lod, x, (0, 2)[k] if lod else (1, 5)[k])
        chimney(p, lod, x, deep / 2, ridge - 0.030, ridge + 0.046, 0.034, 0.022, "bond", 1)
    with p.at(long, deep, 180):
        windows(p, (0.050, 0.130, 0.210, 0.290), (0, 1), 2)
    if lod == 0:
        for x in (0.090, 0.215):
            dormer(p, lod, r, x, 1 + (x > 0.1))
        with p.at(0, deep, -90):
            windows(p, (deep / 2,), (0, 1), 3)


ROW = (PINK, CREAM, PINK, SAND)


def row(p, lod):
    """Four row houses along the right side, each with a dormer."""
    long, deep, eaves, ridge, wide = 0.460, 0.115, PLINTH + 2 * STOREY, 0.250, 0.115
    walls(p, lod, long, deep, eaves, ROW)
    r = roof(p, lod, long, deep, eaves, ridge)
    for n in range(4):
        x, side = (n + 0.5) * wide, 1 if n % 2 else -1  # doors of neighbours side by side
        picture(p, x + 0.026 * side, PLINTH + 0.023, 0.054, 0.039, shutters(n))
        windows(p, (x - 0.027, x + 0.027) if lod == 0 else (x,), (1,), n)
        door(p, lod, x - 0.028 * side, (0, 5, 1, 4)[n], 0.0295, 0.058 * (n % 2 == 0))
        with p.at(long, deep, 180):
            windows(p, (x,), (0, 1)[lod:], n + 1)
        if lod == 0:
            dormer(p, lod, r, x, n % 4)
        if n:
            chimney(p, lod, n * wide, deep / 2, ridge - 0.030, ridge + 0.046, 0.022, 0.036, "bond", 1)
    if lod == 0:
        for x, y, turn in ((0, deep, -90), (long, 0, 90)):
            with p.at(x, y, turn):
                windows(p, (deep / 2,), (0, 1))


def lodge(p, lod):
    """Small block at the street, painted storeys."""
    long, deep = 0.290, 0.110
    eaves = shell(p, lod, 0, 0, long, deep, ("render_low", "render_up"), (1.0, 0.0), (1.0, 0.25))
    r = roof(p, lod, long, deep, eaves, eaves + 0.076)
    chimney(p, lod, long / 2, deep / 2, eaves + 0.040, eaves + 0.118, 0.034, 0.022, "bond_pale", 2)
    if lod == 0:
        for x in (0.080, 0.210):
            eyebrow(p, r, x)


BLOCKS = ((wing, -0.325, -0.100, 90), (row, 0.325, 0.130, -90), (lodge, -0.400, -0.325, 0))


# The court

def strip_y(p, x0, y0, x1, y1, z, strip, wide=0.1, s=0.0, rows=(0.0, 1.0)):
    """Level face whose strip runs along y."""
    p.quad([(x1, y0, z), (x1, y1, z), (x0, y1, z), (x0, y0, z)], strip, wide, s, rows)


def grounds(p, lod):
    crate(p, -EX, -EY, EX, EY, -0.12, 0.0, ("lawn", 1, 0))
    for k, (y0, y1) in enumerate(((-EY, -0.25), (-0.25, 0), (0, 0.25), (0.25, EY))):
        level(p, -EX, y0, EX, y1, 0.0, "lawn", 0.35, k * 0.37)
    level(p, -EX, -EY, EX, -0.380, 0.004, "road", 0.9)
    if lod < 2:
        level(p, -EX, -0.380, EX, -0.345, 0.005, "path", 1.2)
    strip_y(p, AXIS - 0.030, -0.345 if lod < 2 else -0.380, AXIS + 0.030, EY, 0.004, *GRAVEL)
    if lod == 2:
        return
    level(p, -0.325, 0.180, 0.460, 0.212, 0.002, *GRAVEL)
    strip_y(p, -0.312, -0.200, -0.286, 0.180, 0.002, *GRAVEL)
    strip_y(p, 0.246, -0.345, 0.266, 0.180, 0.002, *GRAVEL)
    round_(p, AXIS, -0.030, 0.006, 0.060, *GRAVEL[:1], GRAVEL[2], 0.09, (0.05, 0.95), 8 if lod == 0 else 6, 0.39)


PLOTS = (-0.310, -0.190, -0.070, 0.050)  # front ends of the allotments
TREES = ((-0.225, -0.030, 0.050, 1), (-0.150, 0.050, 0.056, 2), (-0.232, 0.090, 0.042, 1), (0.170, -0.362, 0.036, 1),
         (0.300, -0.362, 0.033, 1), (-0.435, -0.362, 0.033, 1))


def court(p, lod):
    for x, y, size, crowns in TREES[:(6, 4, 1)[lod]]:
        tree(p, x, y, size, 0.002, lod, crowns)
    if lod == 2:
        return
    for n, y in enumerate(PLOTS):
        bed(p, 0.126 if n == 2 else 0.098, y, 0.162, y + 0.100, n * 2, "vegetables")
        if lod == 0 and n < 3:
            hut(p, 0.212, y + 0.030, 0.042, 0.040, 0.032, 0.016, ("shed", 0.12, (n % 3) / 8 + 0.002), ("shed", 0.06, 3 / 8 + 0.02), "road" if n % 2 else RED, 180 * (n % 2))
    for x, y, k, turn in ((-0.270, -0.398, 2, 90), (0.235, -0.422, 1, -90))[:2 - lod]:
        car(p, x, y, k, turn, 0.004, lod)
    hedges = ((-0.110, -0.342, 0.030, -0.328), (0.090, -0.342, 0.244, -0.328), (-EX + 0.004, 0.422, 0.020, 0.436), (0.100, 0.422, EX - 0.004, 0.436), (-0.455, -0.205, -0.441, 0.230))
    for box in hedges[:5 if lod == 0 else 1]:
        hedge(p, *box, 0.024, 0.0)
    if lod:
        return lathe(p, AXIS, -0.030, [(0.040, 0.050), (0, 0.084)], 4, RED, 0.3)
    # Well under a tiled roof.
    x, y = AXIS, -0.030
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        lathe(p, x + 0.030 * math.cos(a), y + 0.030 * math.sin(a), [(0.0035, 0.009), (0.0035, 0.056)], 3, "shed", 0.02, 0.40)
    lathe(p, x, y, [(0.044, 0.052), (0, 0.086)], 6, RED, 0.4, 0.1, (0.1, 1))
    lathe(p, x, y, [(0.016, 0.009), (0.016, 0.026)], 6, "path", 0.12, 0.1)
    round_(p, x, y, 0.026, 0.016, WATER[0], WATER[2], WATER[1], WATER[3], 6)
    # Allotments: bean rows, a second bed, a fence to the path.
    for n, y in enumerate(PLOTS):
        a, b, h = (0.176, y + 0.062), (0.238, y + 0.062), 0.034
        for u, v, e in ((a, b, -0.009), (b, a, 0.009)):
            p.quad([(u[0], u[1] + e, 0.0), (v[0], v[1] + e, 0.0), (*v, h), (*u, h)], "leaves", 0.12, 0.2 * n)
        bed(p, 0.176, y + 0.080, 0.238, y + 0.098, n + 1, ("flowers", "vegetables")[n % 2])
    tent(p, [(0.092, -0.310), (0.092, -0.100)], 0.018, 2)
    tent(p, [(0.092, 0.040), (0.092, 0.170)], 0.018, 2)
    # Lawn: sandpit, frame for beating carpets, washing, a bench.
    crate(p, -0.062, 0.085, 0.008, 0.150, 0.0, 0.010, ("shed", 0.1, 0.40, (0.2, 0.5)), ("shed", 0.1, 0.40, (0.2, 0.5)))
    level(p, -0.056, 0.091, 0.002, 0.144, 0.012, *tone(CREAM, 0.06))
    for x in (-0.095, -0.045):
        rod(p, (x, -0.080, 0.0), (x, -0.080, 0.040), 0.006, DARK[0], DARK[2])
    rod(p, (-0.099, -0.080, 0.040), (-0.041, -0.080, 0.040), 0.006, DARK[0], DARK[2], False)
    cloth(p, (-0.088, -0.080), (-0.060, -0.080), 0.012, 0.040, 1, 1)
    for x in (-0.250, -0.165, -0.080):
        lathe(p, x, -0.165, [(0.0038, 0.0), (0.0035, 0.046)], 3, "trim", 0.03, 0.1)
    cloth(p, (-0.246, -0.165), (-0.169, -0.165), 0.016, 0.044, 8, 6)
    cloth(p, (-0.161, -0.165), (-0.084, -0.165), 0.018, 0.044, 18, 5)
    crate(p, -0.132, 0.159, -0.088, 0.171, 0.0, 0.013, ("shed", 0.05, 0.40), ("shed", 0.05, 0.40))
    # Front gardens of the row, beds along the walls.
    for n in range(4):
        y = 0.130 - 0.115 * n
        strip_y(p, 0.274, y - 0.108, 0.286, y - 0.008, 0.004, "flowers", 0.115, n / 8 + 0.004)
        if n % 2:
            hedge(p, 0.270, y - 0.006, 0.322, y + 0.006, 0.020, 0.0)
    bed(p, -0.310, 0.216, -0.200, 0.230, 0)
    bed(p, 0.330, 0.216, 0.430, 0.230, 1)
    blossom(p, -0.415, -0.165, 0.026, 2)
    crate(p, -0.385, -0.150, -0.330, -0.122, 0.0, 0.030, cell("shed", 4), ("road", 0.05, 0.047, (0.2, 0.8)))  # bicycles
    lamp(p, -0.110, -0.352, 0, -0.024, 0.110)


def simple(p):
    """Level 2: plain blocks with bands of windows."""
    for x, y, turn, long, deep, storeys, ridge, colour in ((-0.440, 0.235, 0, 0.880, 0.130, 3, 0.340, OCHRE), (-0.325, -0.100, 90, 0.335, 0.115, 2, 0.250, GREEN),
                                                           (0.325, 0.130, -90, 0.460, 0.115, 2, 0.250, PINK), (-0.400, -0.325, 0, 0.290, 0.110, 2, 0.235, CREAM)):
        with p.at(x, y, turn):
            joined = colour == GREEN
            walls(p, 2, long, deep, PLINTH + storeys * STOREY, (colour,), "r" * joined)
            roof(p, 2, long, deep, PLINTH + storeys * STOREY, ridge, (1, 0 if joined else 1))
            for u, v, w in ((0, 0, 0), (long, deep, 180)):
                with p.at(u, v, w):
                    for i in range(storeys):
                        picture(p, long / 2, PLINTH + i * STOREY + 0.018, long - 0.02, 0.046, ("render_up", round(long / 0.07) / 4, 0.25 * i, (0.18, 0.80)), 0.005)
            for e in {OCHRE: (0.25, 0.75), PINK: (0.5,)}.get(colour, ()):
                crate(p, long * e - 0.020, deep / 2 - 0.014, long * e + 0.020, deep / 2 + 0.014, ridge - 0.03, ridge + 0.050, ("bond_pale", 0.04, 0.1), None)
    with p.at(AXIS, 0.221):
        crate(p, -0.070, 0, 0.070, 0.158, -0.05, 0.286, tone(CREAM), None)
        picture(p, 0, 0.0, 0.066, 0.080, DARK, 0.005)
        with p.at(0.070, 0, 90):
            roof(p, 2, 0.158, 0.140, 0.286, 0.384)
        lathe(p, 0, 0.079, [(0.030, 0.350), (0, 0.458)], 4, *COPPER, turn=math.pi / 4)


def build(sheet, lod):
    """Garden-city estate of about 1920 to 1960: plastered blocks and row houses under hipped roofs round a green court with
    allotments, entered through an arched gateway."""
    p = Close(sheet)
    grounds(p, lod)
    court(p, lod)
    if lod == 2:
        simple(p)
    else:
        back(p, lod)
        for block, x, y, turn in BLOCKS:
            with p.at(x, y, turn):
                block(p, lod)
    return [finish(p, "garden%d" % lod)]
