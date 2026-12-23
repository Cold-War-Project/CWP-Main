"""The model houses_close, built by tools/3d/houses.py, which also paints its texture."""
import contextlib
import math

from houses import *
from models.flats_slab_01 import along, beside, cloth, crate, finish, hedge, lathe, level, rod, tree, upright

EDGE = 0.465  # half of the plot
CIRCLE, ROAD, KERB = (0.0, 0.045), 0.112, 0.133  # turning circle: centre, radius of the road and of the pavement
STOREY = 0.079
RED, GREY = "tile_red", "tile_grey"
WATER = ("cars", 0.034, 0.306, (0.2, 0.8))
TAR = ("road", 0.025, 0.047, (0.17, 0.80))  # between two pieces of the painted line
STEEL = ("plain", 0.03, 6 / 8 + 0.03)
DARK = ("cars", 0.02, 4 / 8 + 0.060, (0.3, 0.7))
BOARDS, PICKETS, WIRE = 2, 0, 6  # cells of the strip fence


class Close(kit.Part):
    """Part with a movable frame, so that every house and garden is built with its front to -y."""
    frame = (0.0, 0.0, 1.0, 0.0)

    @contextlib.contextmanager
    def at(self, x, y, turn=0.0):
        old, a = self.frame, math.radians(turn)
        u, v, c, s = old
        c1, s1 = math.cos(a), math.sin(a)
        self.frame = (u + c * x - s * y, v + s * x + c * y, c * c1 - s * s1, s * c1 + c * s1)
        yield
        self.frame = old

    def face(self, points, uvs):
        u, v, c, s = self.frame
        super().face([(u + c * x - s * y, v + s * x + c * y, z) for x, y, z in points], uvs)


def slope(p, points, strip, s=0.0, scale=1.0, rows=(0.0, 1.0)):
    """Roof plane; the first two points are its lower edge, seen from outside."""
    a, b = points[0], points[1]
    k = math.dist(a[:2], b[:2])
    low, high = a[2], max(q[2] for q in points)
    p.face(points, [p.sheet.uv(strip, s + scale * ((q[0] - a[0]) * (b[0] - a[0]) + (q[1] - a[1]) * (b[1] - a[1])) / k,
                               rows[1] + (rows[0] - rows[1]) * (q[2] - low) / (high - low)) for q in points])


def triangle(p, points, strip, s=0.002, wide=0.044, rows=(0.02, 0.88)):
    p.face(points, [p.sheet.uv(strip, s + u * wide, rows[1 - v]) for u, v in ((0, 0), (1, 0), (0.5, 1))])


# The house

def shell(p, lod, x0, y0, x1, y1, strips, front=(0.5, 0.0), back=(0.5, 0.5)):
    """Walls, one strip a storey. front and back: repeat and offset; the ends get one window a storey. Returns the height."""
    o, high = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], STOREY * len(strips)
    step = high / len(strips)
    for i, strip in enumerate(strips):
        end = (0.37, 0.45) if strip.endswith("low") else (0.305, 0.475)
        if strip == "dormer":  # pictures of 1/8, boarded
            front, back, end = (3 / 8, 0), (3 / 8, 1 / 8), (1 / 8, 2 / 8)
        for k, cut in enumerate((front, end, back, end)):
            upright(p, o[k], o[(k + 1) % 4], i * step if i else -0.004 if lod == 0 else -0.05, (i + 1) * step, strip, *cut)
    return high


def roof(p, lod, x0, y0, x1, y1, eaves, top, strip, hips=(1, 1), wall=None, over=0.012):
    """Roof with its ridge along x. hips: how far the left and right ends slope back, 0 is a gable of the strip wall.
    strip may be a pair, one for each half. Returns the front slope for pane() and dormer()."""
    m, half = (y0 + y1) / 2, (y1 - y0) / 2 + over
    z = eaves - over * (top - eaves) / (half - over)
    a, b, c, d = x0 - over, x1 + over, y0 - over, y1 + over
    r0, r1 = (a + half * hips[0], m, top), (b - half * hips[1], m, top)
    left, right = strip if isinstance(strip, tuple) else (strip, None)
    if right:
        n = (a + b) / 2
        for u, v, e, f, tile in ((a, n, r0, (n, m, top), left), (n, b, (n, m, top), r1, right)):
            slope(p, [(u, c, z), (v, c, z), f, e], tile)
            slope(p, [(v, d, z), (u, d, z), e, f], tile, 0.4)
    else:
        slope(p, [(a, c, z), (b, c, z), r1, r0], left)
        slope(p, [(b, d, z), (a, d, z), r0, r1], left, 0.4)
    lip = 0.007
    sides = [((a, c), (b, c)), ((b, d), (a, d))]
    for x, wx, r, h, y in ((b, x1, r1, hips[1], (c, d)), (a, x0, r0, hips[0], (d, c))):
        if h:
            slope(p, [(x, y[0], z), (x, y[1], z), r], right or left if x == b else left, 0.7)
            sides.append(((x, y[0]), (x, y[1])))
            continue
        w0, w1 = (y0, y1) if x == b else (y1, y0)
        triangle(p, [(wx, w0, eaves), (wx, w1, eaves), (wx, m, top - 0.004)], wall or "plain", 0.002, 0.012 if wall == "dormer" else 0.044)
        if lod == 0:
            for u, v in (((y[0], z), (m, top)), ((m, top), (y[1], z))):  # verge boards
                p.quad([(x, u[0], u[1] - lip), (x, v[0], v[1] - lip), (x, *v), (x, *u)], "trim", 0.1, 0.1, (0, 0.3))
    for u, v in sides if lod == 0 else ():
        upright(p, u, v, z - lip, z, "trim", 0.15, 0.3, (0, 0.3))
    return c, z, m, top


def on(r, f, up=0.0):
    """Place on a slope at the fraction f of its height: y, z."""
    return r[0] + (r[2] - r[0]) * f, r[1] + (r[3] - r[1]) * f + up


def pane(p, r, x, f, wide=0.022, high=0.24):
    """Window lying in the roof. 4 triangles."""
    for d, up, cut in ((0.003, 0.003, ("trim", 0.02, 0.1)), (0.0, 0.006, ("cars", 0.008, 4 / 8 + 0.041, (0.2, 0.8)))):
        (y0, z0), (y1, z1) = on(r, f, up), on(r, f + high, up)
        w = wide / 2 + d
        p.quad([(x - w, y0 - d, z0 - d), (x + w, y0 - d, z0 - d), (x + w, y1 + d, z1 + d), (x - w, y1 + d, z1 + d)], *cut)


def dormer(p, r, x, wide, high, k, strip, f=0.12, peak=0.022, over=0.005):
    """Window k of the strip dormer standing in the slope r, with a gable, or a flat roof if peak is 0. 9 or 8 triangles."""
    grade = (r[3] - r[1]) / (r[2] - r[0])
    y0, z0 = on(r, f)
    z1, a, b = z0 + high, x - wide / 2, x + wide / 2
    y1 = y0 + high / grade
    upright(p, (a, y0), (b, y0), z0 - 0.002, z1, "dormer", 1 / 8 - 0.004, k / 8 + 0.002)
    s = 0.002 + k // 4 * 0.5
    for q in ([(b, y0, z0), (b, y1, z1), (b, y0, z1)], [(a, y1, z1), (a, y0, z0), (a, y0, z1)]):
        p.face(q, [p.sheet.uv("dormer", s + u, t) for u, t in ((0, 0.9), (0.012, 0.3), (0, 0.3))])
    if peak:
        return nose(p, a - over, b + over, y0 - over, y1, y1 + peak / grade, z1, z1 + peak, strip, ("dormer", s, 0.012, (0.3, 0.9)), over)
    upright(p, (a - over, y0 - over), (b + over, y0 - over), z1 - 0.003, z1 + 0.004, "trim", 0.1, 0.2, (0, 0.3))
    p.quad([(a - over, y0 - over, z1 + 0.004), (b + over, y0 - over, z1 + 0.004), (b + over, y1 + 0.012, z1 + 0.008), (a - over, y1 + 0.012, z1 + 0.008)], *TAR)


def nose(p, x0, x1, y0, y1, y2, z, top, strip, gable, over=0.0, verge=False):
    """Small roof with its ridge along y and a gable to the front. y1, y2: back ends of the eaves and of the ridge."""
    m = (x0 + x1) / 2
    slope(p, [(x0, y1, z), (x0, y0, z), (m, y0, top), (m, y2, top)], strip, 0.2)
    slope(p, [(x1, y0, z), (x1, y1, z), (m, y2, top), (m, y0, top)], strip, 0.6)
    name, *cut = gable
    triangle(p, [(x0 + over, y0 + over, z), (x1 - over, y0 + over, z), (m, y0 + over, top - 0.002)], name, *cut)
    if verge:
        for u, v in (((x0, z), (m, top)), ((m, top), (x1, z))):
            p.quad([(u[0], y0, u[1] - 0.007), (v[0], y0, v[1] - 0.007), (v[0], y0, v[1]), (u[0], y0, u[1])], "trim", 0.1, 0.1, (0, 0.3))


def chimney(p, lod, x, y, z0, z1, wide=0.030, deep=0.022, strip="bond", pots=2):
    """Stack with a wider head and clay pots. 18 triangles and 7 for each pot."""
    a, b, c, d = x - wide / 2, x + wide / 2, y - deep / 2, y + deep / 2
    crate(p, a, c, b, d, z0, z1, (strip, 0.04, 0.1), ("path", 0.03, 0.2) if lod else None)
    if lod == 0:
        e = 0.0035
        crate(p, a - e, c - e, b + e, d + e, z1 - 0.004, z1 + 0.006, ("pots", 0.05, 0.1, (0, 0.4)), ("pots", 0.05, 0.1, (0.6, 1)))
        for k in range(pots):
            q = (x + (k - (pots - 1) / 2) * 0.014, y) if wide > deep else (x, y + (k - (pots - 1) / 2) * 0.014)
            lathe(p, *q, [(0.0055, z1 + 0.006), (0.0045, z1 + 0.022)], 3, RED, 0.05, 0.1, (0.3, 0.9), cap="pots")


def bay(p, x, y, wide, out, z0, z1, high, strip, cell=None, slant=0.2, glass=0.10):
    """Bay window below a sloping roof, or with cell None a conservatory of glass. 10 triangles."""
    a, b, c, d = (x - wide / 2, y), (x - wide * (0.5 - slant), y - out), (x + wide * (0.5 - slant), y - out), (x + wide / 2, y)
    for u, v, w, s in ((a, b, 1 / 32, 0.0), (b, c, 2 / 32, 1 / 32), (c, d, 1 / 32, 3 / 32)):
        cut = ("glass", math.dist(u, v) * 2.4, s) if cell is None else ("window", w, cell / 8 + s)
        upright(p, u, v, z0, z1, *cut)
    e, f = (x - wide * 0.26, y, z1 + high), (x + wide * 0.26, y, z1 + high)
    a, b, c, d = ((u + (0.004 if u > x else -0.004), v - 0.004 * (v < y), z1) for u, v in (a, b, c, d))
    rows, scale = ((0.08, 0.72), 2.4) if cell is None else ((0, 1), 1)
    for q in ([a, b, e], [b, c, f, e], [c, d, f]):
        slope(p, q, strip, 0.1, scale, rows)


def door(p, x, y, k, wide=0.048, high=0.060):
    """Picture k of the strip entrance on a wall."""
    upright(p, (x - wide / 2, y - 0.003), (x + wide / 2, y - 0.003), 0.0, high, "entrance", 1 / 8 - 0.004, k / 8 + 0.002)


def porch(p, x, y, wide, out, strip, z=0.058, peak=0.024):
    """Gabled hood on two posts. 13 triangles and the posts."""
    nose(p, x - wide / 2, x + wide / 2, y - out, y, y, z, z + peak, strip, ("plain", 0.01, 0.04, (0.1, 0.9)), 0.004, True)
    for e in (x - wide / 2 + 0.006, x + wide / 2 - 0.006):
        lathe(p, e, y - out + 0.008, [(0.0035, 0.0), (0.0035, z)], 3, "trim", 0.03, 0.1)


def flat(p, lod, x0, y0, x1, y1, high, side, front, skip="b"):
    """Garage or extension under a flat roof with a white edge. front: (strip, repeat, offset). 14 triangles, 8 at lod 1."""
    foot, lip = -0.004 if lod == 0 else -0.05, 0.010 if lod == 0 else 0
    crate(p, x0, y0, x1, y1, foot, high - lip, side, None, "f" + skip)
    upright(p, (x0, y0), (x1, y0), foot, high - lip, *front)
    e = 0.004 if lod == 0 else 0
    if lod == 0:
        crate(p, x0 - e, y0 - e, x1 + e, y1, high - lip, high, ("trim", 0.1, 0.4, (0, 0.4)), None, skip)
    level(p, x0 - e, y0 - e, x1 + e, y1, high, *TAR)


def gate(k):
    return "gate", 1 / 8 - 0.004, k / 8 + 0.002


# What stands around it

def tent(p, points, high, k, tall=1.0):
    """Fence of cells k and k + 1 along a line, seen from both sides. 4 triangles a piece."""
    for a, b in zip(points, points[1:]):
        wide = min(math.dist(a, b) * 1.2, 0.245)
        for u, v in ((a, b), (b, a)):
            c, d = beside(u, v, 0.002)
            p.quad([(*c, 0.0), (*d, 0.0), (*v, high), (*u, high)], "fence", wide, k / 8 + 0.002)


def hut(p, x, y, w, d, high, peak, front, side, tile, turn=0):
    """Shed or greenhouse with its ridge along y. 14 triangles."""
    with p.at(x, y, turn):
        w, d = w / 2, d / 2
        crate(p, -w, -d, w, d, 0.0, high, side, None, "f")
        upright(p, (-w, -d), (w, -d), 0.0, high, *front)
        nose(p, -w - 0.004, w + 0.004, -d - 0.004, d + 0.004, d + 0.004, high, high + peak, tile, (side[0], side[2], 0.02, (0.1, 0.6)), 0.004)
        triangle(p, [(w, d, high), (-w, d, high), (0, d, high + peak - 0.002)], side[0], side[2], 0.02, (0.1, 0.6))


def car(p, x, y, k, turn=0, ground=0.003, lod=0):
    """Car k (0 to 7, colours of the strip cars), its nose to the front. 20 triangles, 10 at lod 1."""
    with p.at(x, y, turn + 90):  # its nose to -x
        s, z = k / 8, ground

        def body(low, high, side, top):
            for i in range(4):
                j = (i + 1) % 4
                p.quad([low[i], low[j], high[j], high[i]], "cars", *side)
            p.quad([high[3], high[2], high[1], high[0]][::-1], "cars", *top)

        def ring(x0, x1, w, h):
            return [(x0, -w, z + h), (x1, -w, z + h), (x1, w, z + h), (x0, w, z + h)]

        body(ring(-0.040, 0.040, 0.0175, 0.002), ring(-0.039, 0.039, 0.0165, 0.019), (0.02, s + 0.010, (0.30, 0.66)), (1 / 8, s))
        if lod == 0:
            body(ring(-0.018, 0.029, 0.0155, 0.019), ring(-0.007, 0.022, 0.0120, 0.031), (0.008, s + 0.041, (0.2, 0.8)), (0.034, s + 0.056, (0.2, 0.8)))


def lamp(p, x, y, dx, dy, high=0.120):
    """Street lamp. 12 triangles."""
    lathe(p, x, y, [(0.0040, 0.0), (0.0030, high)], 3, *DARK)
    rod(p, (x, y, high - 0.003), (x + dx, y + dy, high + 0.004), 0.009, "trim", 0.1)


def aerial(p, x, y, z0, z1, turn, w=0.0058):
    """Mast with a television aerial. 14 triangles."""
    with p.at(x, y, turn):
        lathe(p, 0, 0, [(w * 0.55, z0), (w * 0.5, z1)], 3, *DARK)
        for z, half in ((z1 - 0.004, 0.022), (z1 - 0.018, 0.016)):
            rod(p, (-half, 0, z), (half, 0, z), w, DARK[0], DARK[2], under=False)


def dish(p, x, y, z, r=0.014):
    """Dish aerial looking to the front. 12 triangles."""
    for back, way in ((0.0, 1), (0.003, -1)):
        ring = [2 * math.pi * i / 8 for i in range(8)][::way]
        p.face([(x + r * math.cos(a), y + back + 0.4 * r * math.sin(a), z + r * math.sin(a)) for a in ring],
               [p.sheet.uv("trim", 0.1 + 0.01 * math.cos(a), 0.2 + 0.1 * math.sin(a)) for a in ring])


def round_(p, x, y, z, r, strip, s, wide, rows, sides=8, start=0.0):
    """Level round face."""
    ring = [start + 2 * math.pi * i / sides for i in range(sides)]
    p.face([(x + r * math.cos(a), y + r * math.sin(a), z) for a in ring],
           [p.sheet.uv(strip, s + wide * (0.5 + 0.5 * math.cos(a)), rows[0] + (rows[1] - rows[0]) * (0.5 + 0.5 * math.sin(a))) for a in ring])


def parasol(p, x, y, k):
    """Table under a parasol. 13 triangles."""
    lathe(p, x, y, [(0.003, 0.003), (0.003, 0.036)], 3, "trim", 0.03)
    for i in range(6):  # panels in two colours
        a, b = (2 * math.pi * (i + e) / 6 for e in (0, 1))
        p.face([(x + 0.026 * math.cos(a), y + 0.026 * math.sin(a), 0.032), (x + 0.026 * math.cos(b), y + 0.026 * math.sin(b), 0.032), (x, y, 0.045)],
               [p.sheet.uv("washing", (k if i % 2 else 0) / 32 + u, t) for u, t in ((0.004, 0.9), (0.026, 0.9), (0.015, 0.1))])


def trampoline(p, x, y, r=0.034, high=0.016):
    """20 triangles."""
    lathe(p, x, y, [(r * 0.92, 0.0), (r, high)], 6, "road", 0.1, 0.1, (0.2, 0.4))
    round_(p, x, y, high, r, *WATER[:1], 0.306, 0.034, (0.2, 0.8), 6)
    round_(p, x, y, high + 0.003, r * 0.74, "cars", 4 / 8 + 0.056, 0.03, (0.2, 0.8), 6)


def fir(p, x, y, r, high):
    """Conifer. 15 triangles."""
    lathe(p, x, y, [(r, 0.004), (r * 0.62, high * 0.45), (0, high)], 5, "hedge", 0.15, x, (0, 1), y * 9)


def bed(p, x0, y0, x1, y1, k, strip="flowers", z=0.005):
    """Flower bed or vegetable patch, rows along its longer side."""
    if x1 - x0 >= y1 - y0:
        return level(p, x0, y0, x1, y1, z, strip, 0.115, k / 8 + 0.004)
    p.quad([(x1, y0, z), (x1, y1, z), (x0, y1, z), (x0, y0, z)], strip, 0.115, k / 8 + 0.004)


def ground(p, points, strip, wide=0.1, s=0.0, rows=(0.0, 1.0), z=0.003):
    """Paving with four corners."""
    p.quad([(*q, z) for q in points], strip, wide, s, rows)


def swing(p, x, y, half=0.028, high=0.046):
    """24 triangles."""
    with p.at(x, y, 90):
        for e in (-half, half):
            for f in (-0.015, 0.015):
                rod(p, (e, f, 0.0), (e, 0, high), 0.006, "cars", 0.060, False)
        rod(p, (-half, 0, high), (half, 0, high), 0.006, "cars", 0.060, False)
        cloth(p, (-0.008, 0), (0.008, 0), 0.012, high, 6, 1)


# The model

def hipped(p, lod):
    """Detached brick house with a hipped roof, bay windows over two storeys, a garage and a conservatory."""
    w, d = 0.084, 0.060
    top = shell(p, lod, -w, -d, w, d, ("brick_low", "brick_up"), (0.5, 0.0), (0.5, 0.75))
    r = roof(p, lod, -w, -d, w, d, top, top + 0.076, RED)
    if lod == 2:
        return
    for k, half in enumerate((0.026, 0.021) if lod == 0 else ()):  # the stack stands outside the wall
        crate(p, -w - 0.020, 0.012 - half, -w, 0.012 + half, k * 0.070 - 0.004, k * 0.070 + 0.066, ("bond", 0.06, 0.1), ("path", 0.03, 0.2), "r")
    chimney(p, lod, -w - 0.009, 0.012, 0.136 if lod == 0 else 0, 0.268, 0.022, 0.034)
    flat(p, lod, w, -d + 0.022, w + 0.066, d - 0.010, 0.068, ("bond", 0.1, 0.2), gate(1), "l")
    with p.at(0, d, 180):
        bay(p, 0.030, 0, 0.088, 0.044, 0.0, 0.052, 0.022, "glass", None, 0.0)
    if lod:
        return
    bay(p, -w * 0.5, -d, 0.070, 0.018, 0.0, 0.066, 0.016, RED, 1)
    porch(p, w * 0.5, -d, 0.062, 0.026, RED)
    aerial(p, -w - 0.009, 0.012, 0.270, 0.322, 30)
    pane(p, r, 0.0, 0.42)


def cottage(p, lod):
    """Boarded house whose upper rooms are in the steep roof, with dormers."""
    w, d = 0.090, 0.060
    top = shell(p, lod, -w, -d, w, d, ("wood_low",), (0.75, 0.0), (0.5, 0.5))
    r = roof(p, lod, -w, -d, w, d, top, 0.205, GREY, (0, 0), "wood_low")
    if lod == 2:
        return
    chimney(p, lod, w - 0.024, 0.0, 0.180, 0.246, strip="bond_pale")
    x = -w - 0.052
    crate(p, x - 0.036, -d + 0.010, x + 0.036, d - 0.012, -0.004 if lod == 0 else -0.05, 0.052, ("wood_low", 0.045, 0.0, (0.0, 0.2)), None, "f")
    upright(p, (x - 0.036, -d + 0.010), (x + 0.036, -d + 0.010), -0.004, 0.052, *gate(0))
    nose(p, x - 0.042, x + 0.042, -d + 0.004, d - 0.006, d - 0.006, 0.050, 0.092, GREY, ("wood_low", 0.0, 0.045, (0.0, 0.2)), 0.006, lod == 0)
    triangle(p, [(x + 0.036, d - 0.012, 0.052), (x - 0.036, d - 0.012, 0.052), (x, d - 0.012, 0.088)], "wood_low")
    for k, e in enumerate((-0.045, 0.045)):
        dormer(p, r, e, 0.044, 0.044, k + 1, GREY)
    if lod:
        return
    crate(p, -0.034, -d - 0.024, 0.034, -d, 0.056, 0.062, ("trim", 0.06, 0.1, (0, 0.3)), ("path", 0.1, 0.1), "b")
    for e in (-0.030, 0.030):
        lathe(p, e, -d - 0.019, [(0.0035, 0.0), (0.0035, 0.056)], 3, "trim", 0.03, 0.1)
    with p.at(0, 0, 180):
        dormer(p, r, 0.0, 0.110, 0.040, 0, GREY, 0.14, 0)


def pair(p, lod):
    """Two houses under one roof, one half with new tiles; bay windows and porches of their own."""
    w, d = 0.118, 0.056
    top = shell(p, lod, -w, -d, w, d, ("render_low", "render_up"), (1.0, 0.0), (1.0, 0.25))
    r = roof(p, lod, -w, -d, w, d, top, top + 0.070, (RED, GREY))
    if lod == 2:
        return
    chimney(p, lod, 0, 0.0, top + 0.040, 0.268, 0.050, 0.024, pots=3)
    # Gabled bays at the outer ends, over two storeys; they cover painted windows and doors.
    for k, e in ((1, -1), (0, 1)):
        x, out, tile = e * 0.084, -d - 0.020, (RED, GREY)[e > 0]
        a, b = x - 0.032, x + 0.032
        upright(p, (a, out), (b, out), 0.0, STOREY, "window", 1 / 8, k / 8)
        upright(p, (a, out), (b, out), STOREY, top - 0.006, "dormer", 1 / 8, (4 + k) / 8)
        for u, v in (((a, -d), (a, out)), ((b, out), (b, -d))):
            upright(p, u, v, 0.0, top - 0.006, "plain", 0.03, 1 / 8 + 0.02)
        nose(p, a - 0.006, b + 0.006, out - 0.006, -d + 0.012, -d + 0.040, top - 0.006, top + 0.034, tile, ("dormer", 0.5, 0.012, (0.3, 0.9)), 0.006, lod == 0)
        if lod == 0:
            door(p, e * 0.028, -d, (5, 1)[e > 0], 0.046)
    if lod:
        return
    pane(p, r, 0.040, 0.30)
    dish(p, 0.0, -d - 0.008, 0.128)
    aerial(p, 0.0, 0.0, 0.274, 0.325, -20)


def chalet(p, lod):
    """Bungalow with a gable to the road, a wide flat dormer and a kitchen built on."""
    w, d = 0.094, 0.062
    top = shell(p, lod, -w, -d, w, d, ("brick_low",), (0.5, 0.25), (0.5, 0.0))
    r = roof(p, lod, -w, -d, w, d, top, 0.162, RED, (0.45, 0.45))
    if lod == 2:
        return
    chimney(p, lod, 0.050, 0.014, 0.130, 0.205, 0.024, 0.030)
    flat(p, lod, -w - 0.064, -d + 0.018, -w, d - 0.012, 0.066, ("bond", 0.1, 0.2), gate(2), "r")
    # Front gable with a wide window.
    a, b, out = 0.010, 0.082, -d - 0.024
    upright(p, (a, out), (b, out), 0.0, 0.020, "bond", 0.07, 0.3)
    upright(p, (a, out), (b, out), 0.020, top - 0.008, "window", 1 / 8, 5 / 8)
    for u, v in (((a, -d), (a, out)), ((b, out), (b, -d))):
        upright(p, u, v, 0.0, top - 0.008, "bond", 0.03, 0.3)
    nose(p, a - 0.007, b + 0.007, out - 0.007, -d, -d + 0.034, top - 0.008, top + 0.040, RED, ("dormer", 0.0, 0.012, (0.3, 0.9)), 0.007, lod == 0)
    if lod:
        return
    with p.at(0, 0, 180):
        dormer(p, r, 0.0, 0.100, 0.036, 5, RED, 0.10, 0)
        flat(p, lod, -0.090, -d - 0.040, -0.030, -d, 0.068, ("plain", 0.05, 0.02), ("entrance", 1 / 8 - 0.004, 6 / 8 + 0.002))
        level(p, -0.074, -d - 0.030, -0.046, -d - 0.012, 0.073, "glass", 0.12, 0.0, (0.1, 0.7))
    pane(p, r, -0.050, 0.30, 0.030)


def modern(p, lod):
    """House of about 1965: white boards over brick, low gabled roof, wing towards the road, garage below a terrace."""
    w, d = 0.086, 0.058
    top = shell(p, lod, -w, -d, w, d, ("brick_low", "dormer"), (0.5, 0.75), (0.5, 0.5))
    r = roof(p, lod, -w, -d, w, d, top, top + 0.050, GREY, (0, 0), "dormer", 0.014)
    if lod == 2:
        return
    chimney(p, lod, -0.040, 0.012, top + 0.020, 0.254, 0.026, 0.026, pots=1)
    flat(p, lod, w, -d + 0.004, w + 0.072, d - 0.020, 0.070, ("bond", 0.1, 0.2), gate(3), "l")
    a, b, out = 0.012, 0.080, -d - 0.036
    upright(p, (a, out), (b, out), 0.0, 0.020, "bond", 0.07, 0.3)
    upright(p, (a, out), (b, out), 0.020, STOREY, "window", 1 / 8, 5 / 8)
    upright(p, (a, out), (b, out), STOREY, top - 0.008, "dormer", 1 / 8, 3 / 8)
    for u, v in (((a, -d), (a, out)), ((b, out), (b, -d))):
        upright(p, u, v, 0.0, STOREY, "bond", 0.03, 0.3)
        upright(p, u, v, STOREY, top - 0.008, "dormer", 0.013, 0.001)
    nose(p, a - 0.010, b + 0.010, out - 0.010, -d, -d + 0.044, top - 0.008, top + 0.034, GREY, ("dormer", 0.0, 0.012, (0.3, 0.9)), 0.010, lod == 0)
    if lod:
        return
    crate(p, -0.068, -d - 0.026, a, -d, 0.056, 0.063, ("trim", 0.06, 0.1, (0, 0.3)), TAR, "br")
    lathe(p, -0.062, -d - 0.020, [(0.0035, 0.0), (0.0035, 0.056)], 3, "trim", 0.03, 0.1)
    for x in (-0.060, 0.050):
        with p.at(0, 0, 180):
            pane(p, r, x, 0.35, 0.026, 0.30)


# House, place, turn, how much of its plot is paved as a drive (corners in its own frame) and with what.
TURN = math.degrees(math.atan2(0.264, 0.146))
HOUSES = ((hipped, -0.236, -0.292, 90, ((0.090, -0.176), (0.146, -0.176), (0.146, -0.036), (0.090, -0.036)), ("path", 0.2, 0.1)),
          (cottage, -0.264, 0.191, TURN, ((-0.128, -0.188), (-0.068, -0.170), (-0.108, -0.048), (-0.178, -0.048)), ("plain", 0.10, 2 / 8 + 0.01)),
          (pair, 0.0, 0.288, 0, ((0.038, -0.130), (0.112, -0.130), (0.112, -0.056), (0.050, -0.056)), TAR),
          (chalet, 0.246, -0.300, -90, ((-0.154, -0.186), (-0.098, -0.186), (-0.098, -0.040), (-0.154, -0.040)), ("path", 0.2, 0.4)),
          (modern, 0.264, 0.191, -TURN, ((0.068, -0.170), (0.128, -0.188), (0.156, -0.052), (0.090, -0.052)), TAR))


def street(p, lod):
    """Lawns, and the road that ends in a turning circle."""
    E, (x, y) = EDGE, CIRCLE
    crate(p, -E, -E, E, E, -0.12, 0.0, ("lawn", 1, 0))
    for k, (y0, y1) in enumerate(((-E, -0.25), (-0.25, 0), (0, 0.25), (0.25, E))):
        level(p, -E, y0, E, y1, 0.0, "lawn", 0.35, k * 0.37)
    n = (11, 7, 5)[lod]
    for r, half, z, strip, s, wide, rows in ((KERB, 0.062, 0.006, "path", 0.1, 0.3, (0, 1)), (ROAD, 0.044, 0.010, "road", 0.047, 0.025, (0.17, 0.80)))[1 if lod == 2 else 0:]:
        gap = math.asin(half / r)  # one face: circle and road
        turns = [-math.pi / 2 + gap + (2 * math.pi - 2 * gap) * i / n for i in range(n + 1)]
        points = [(x + r * math.cos(a), y + r * math.sin(a)) for a in turns] + [(-half, -E + 0.001), (half, -E + 0.001)]
        p.face([(*q, z) for q in points], [p.sheet.uv(strip, s + wide * (q[1] + E) / 0.7, rows[0] + (rows[1] - rows[0]) * (q[0] / r + 1) / 2) for q in points])


def blossom(p, x, y, r, k):
    """Small tree or bush in flower. 21 or 15 triangles."""
    if r > 0.02:
        lathe(p, x, y, [(0.004, 0.0), (0.004, r * 1.2)], 3, "plain", 0.04, 0.9)
    z = r if r > 0.02 else 0.002
    lathe(p, x, y, [(r * 0.8, z), (r, z + r * 0.8), (0, z + r * 1.7)], 5, "flowers", 0.11, k / 8 + 0.006, turn=x * 30)


def gardens(p, lod):
    E = EDGE - 0.004
    # Boundaries: hedges, then fences.
    hedges = ((-E, -E, -0.075, -E + 0.018), (-E, -E + 0.018, -E + 0.018, -0.075), (-E, -0.075, -0.150, -0.057), (0.150, -0.066, E, -0.048), (E - 0.018, -0.048, E, E))
    for box in hedges[:(5, 4, 2)[lod]]:
        hedge(p, *box, 0.028, 0.0)
    fences = (([(-E, -0.050), (-E, E), (-0.150, E)], 0.030, BOARDS), ([(-0.150, E), (-0.134, 0.215)], 0.026, BOARDS), ([(0.0, 0.346), (0.0, E)], 0.024, BOARDS),
              ([(-0.150, E), (0.152, E)], 0.026, WIRE), ([(0.152, E), (0.134, 0.215)], 0.026, BOARDS), ([(0.152, E), (E - 0.018, E)], 0.030, BOARDS),
              ([(0.068, -E), (E, -E), (E, -0.066)], 0.026, BOARDS), ([(0.068, -E), (0.068, -0.206)], 0.020, PICKETS), ([(0.068, -0.140), (0.068, -0.090)], 0.020, PICKETS))
    for points, high, k in fences if lod == 0 else (fences[0], fences[3], fences[5], fences[6])[:4 if lod == 1 else 0]:
        tent(p, points, high, k)
    if lod:
        for x, y, size in ((-0.405, 0.395, 0.056), (0.395, 0.020, 0.050), (-0.130, -0.405, 0.040), (0.405, 0.400, 0.044), (0.420, -0.110, 0.040))[:5 if lod == 1 else 1]:
            tree(p, x, y, size, 0.0, lod)
        if lod == 1:
            level(p, -0.440, -0.405, -0.352, -0.262, 0.004, "bond_pale", 0.06)
            level(p, -0.428, -0.392, -0.364, -0.275, 0.008, *WATER)
            tree(p, *CIRCLE, 0.046, 0.012, 1)
            for x, y, k, turn in ((-0.108, -0.174, 0, 90), (0.120, -0.174, 5, -90), (-0.226, 0.033, 2, 81), (0.076, 0.196, 3, 0)):
                car(p, x, y, k, turn, 0.004, 1)
        return
    # Front left: pool behind the house.
    level(p, -0.440, -0.405, -0.352, -0.262, 0.004, "bond_pale", 0.06)
    level(p, -0.428, -0.392, -0.364, -0.275, 0.008, *WATER)
    ground(p, ((-0.352, -0.330), (-0.296, -0.330), (-0.296, -0.255), (-0.352, -0.255)), "path", 0.08, 0.2)
    parasol(p, -0.325, -0.385, 1)
    for y in (-0.405, -0.430):
        level(p, -0.420, y - 0.009, -0.378, y + 0.007, 0.009, "washing", 1 / 32, 3 / 32)
    bed(p, -0.168, -0.386, -0.158, -0.300, 0)
    ground(p, ((-0.150, -0.260), (-0.062, -0.260), (-0.062, -0.244), (-0.150, -0.244)), "path", 0.08, 0.2)
    # Back left: trampoline, shed, vegetables, washing.
    trampoline(p, -0.415, 0.205)
    hut(p, -0.200, 0.425, 0.056, 0.046, 0.036, 0.018, ("shed", 0.12, 2 / 8 + 0.002), ("shed", 0.06, 3 / 8 + 0.02), "road")
    bed(p, -0.370, 0.375, -0.258, 0.440, 0, "vegetables")
    for x in (-0.445, -0.365):
        lathe(p, x, 0.300, [(0.004, 0.0), (0.0035, 0.046)], 3, *STEEL)
    cloth(p, (-0.441, 0.300), (-0.369, 0.300), 0.016, 0.044, 9, 7)
    # Back: two narrow gardens.
    level(p, -0.112, 0.346, -0.020, 0.376, 0.004, "path", 0.1, 0.3)
    bed(p, -0.140, 0.440, -0.010, 0.456, 3)
    level(p, 0.020, 0.346, 0.112, 0.385, 0.004, "bond_pale", 0.05, 0.3)
    hut(p, 0.110, 0.425, 0.044, 0.050, 0.030, 0.018, ("glass", 0.12, 0.0), ("glass", 0.12, 0.2, (0, 1)), "glass")
    bed(p, 0.012, 0.396, 0.026, 0.450, 1)
    parasol(p, 0.060, 0.366, 9)
    # Back right: terrace and large trees.
    ground(p, ((0.296, 0.262), (0.340, 0.180), (0.392, 0.208), (0.348, 0.290)), "bond_pale", 0.05, 0.5)
    parasol(p, 0.348, 0.240, 3)
    bed(p, 0.175, 0.436, 0.300, 0.454, 2)
    level(p, 0.386, 0.050, 0.442, 0.142, 0.005, "plain", 0.05, 1 / 8 + 0.02)
    swing(p, 0.415, 0.096)
    # Front right: vegetables, shed, beds behind the pickets.
    bed(p, 0.350, -0.440, 0.440, -0.380, 2, "vegetables")
    hut(p, 0.415, -0.095, 0.050, 0.044, 0.034, 0.018, ("shed", 0.12, 0.002), ("shed", 0.06, 3 / 8 + 0.02), RED, 0)
    bed(p, 0.076, -0.440, 0.090, -0.270, 1)
    ground(p, ((0.072, -0.262), (0.186, -0.262), (0.186, -0.246), (0.072, -0.246)), "path", 0.1, 0.2)
    # Front gardens.
    hedge(p, -0.082, -0.392, -0.070, -0.268, 0.020, 0.0)
    ground(p, ((-0.104, 0.162), (-0.038, 0.176), (-0.040, 0.232), (-0.112, 0.232)), *TAR)
    for x, y, r, k in ((0.224, -0.020, 0.028, 3), (-0.150, 0.128, 0.013, 0), (-0.120, 0.186, 0.011, 3), (0.125, -0.350, 0.013, 1)):
        blossom(p, x, y, r, k)
    bed(p, -0.168, -0.262, -0.158, -0.216, 1)
    # The street.
    round_(p, *CIRCLE, 0.014, 0.040, "lawn", 0.1, 0.03, (0.1, 0.4), 8)
    tree(p, *CIRCLE, 0.046, 0.012)
    for x, y, size, crowns in ((-0.405, 0.400, 0.054, 2), (0.405, 0.395, 0.046, 2), (0.425, 0.010, 0.042, 1), (-0.120, -0.415, 0.036, 1), (-0.380, 0.015, 0.034, 1), (0.290, 0.370, 0.034, 1)):
        tree(p, x, y, size, 0.0, 0, crowns)
    fir(p, -0.415, -0.130, 0.030, 0.105)
    fir(p, 0.155, -0.425, 0.024, 0.080)
    for x, y, k, turn in ((-0.108, -0.174, 0, 90), (0.120, -0.174, 5, -90), (-0.226, 0.033, 2, 81), (0.076, 0.196, 3, 0), (-0.076, 0.196, 7, 4), (0.214, 0.037, 1, -81), (-0.026, -0.345, 6, 0)):
        car(p, x, y, k, turn, 0.004 if abs(x) > 0.05 else 0.010)
    lamp(p, -0.054, -0.235, 0.026, 0)
    lamp(p, 0.112, 0.112, -0.022, -0.014)
    lathe(p, 0.054, -0.115, [(0.007, 0.006), (0.007, 0.028), (0, 0.033)], 4, "cars", 0.02, 0.058, (0.3, 0.7))  # pillar box


def build(sheet, lod):
    """Suburban close of about 1950 to 2000: four detached houses and a pair round a turning circle, each with its garden."""
    p = Close(sheet)
    street(p, lod)
    for house, x, y, turn, drive, paving in HOUSES:
        with p.at(x, y, turn):
            house(p, lod)
            if lod < 2:
                ground(p, drive, *paving)
    gardens(p, lod)
    return [finish(p, "close%d" % lod)]
