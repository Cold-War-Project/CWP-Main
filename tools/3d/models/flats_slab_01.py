"""The model flats_slab_01, built by tools/3d/flats.py, which also paints its texture."""
from flats import *
import math

PLINTH, STOREY = 0.050, 0.112
EDGE = 0.472  # half of the plot
# Balcony fronts: strip, repeat, offset, rows.
RAIL, CORRUGATED, BARS, FLOWERS, BICYCLE, DISH = (("rail", 0.20, 0.0, (0, 1)),) + tuple(("balcony", 0.118, k / 8 + 0.003, (0.55, 0.91)) for k in (4, 0, 2, 7, 6))
OCHRE, WHITE, PINK, GREEN = (("plain", 0.115, k / 8 + 0.005, (0, 1)) for k in (3, 2, 4, 5))


# Lines and boxes

def along(a, b, f):
    return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f


def beside(a, b, d):
    """The line a-b (a on the left, seen from outside) moved outwards by d."""
    k = d / math.dist(a, b)
    dx, dy = (b[1] - a[1]) * k, (a[0] - b[0]) * k
    return (a[0] + dx, a[1] + dy), (b[0] + dx, b[1] + dy)


def upright(p, a, b, z0, z1, strip, wide=0.1, s=0.0, rows=(0.0, 1.0)):
    """Wall from a to b with a cut of a strip on it."""
    p.quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], strip, wide, s, rows)


def tall(p, a, b, z0, z1, strip="gable", wide=1.0, s=0.0):
    """Narrow wall with the strip running up it."""
    p.quad([(*b, z0), (*b, z1), (*a, z1), (*a, z0)], strip, wide, s)


def level(p, x0, y0, x1, y1, z, strip, wide=0.1, s=0.0, rows=(0.0, 1.0)):
    p.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], strip, wide, s, rows)


def crate(p, x0, y0, x1, y1, z0, z1, side, top=None, skip=""):
    """Box without a floor. side and top: (strip, repeat, offset[, rows]); skip leaves out f(ront), r, b, l."""
    o = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i, key in enumerate("frbl"):
        if key not in skip:
            upright(p, o[i], o[(i + 1) % 4], z0, z1, *side)
    if top:
        level(p, x0, y0, x1, y1, z1, *top)


def rod(p, a, b, w, strip="metal", s=0.05, under=True):
    """Three-sided bar. under=False leaves out the lower side of a level one."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, (0, 0, 1.0) if abs(d[2]) < 0.9 else (0, 1.0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(u, d)
    r, t, l = u * w / 2 - v * w * 0.4, v * w * 0.6, -u * w / 2 - v * w * 0.4
    for c, e in ((r, t), (t, l), (l, r))[:3 if under else 2]:
        p.quad([a + c, b + c, b + e, a + e], strip, 0.03, s, (0.3, 0.7))


def lathe(p, x, y, profile, sides, strip, wide=0.1, s=0.0, rows=(0.0, 1.0), turn=0.0, cap=None):
    """Round body through (radius, height) pairs, bottom to top; rows are spread over the whole of it."""
    low, high = profile[0][1], profile[-1][1]
    ring = [(math.cos(turn + 2 * math.pi * k / sides), math.sin(turn + 2 * math.pi * k / sides)) for k in range(sides + 1)]
    for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
        t0, t1 = (rows[1] + (rows[0] - rows[1]) * (z - low) / (high - low) for z in (z0, z1))
        for k in range(sides):
            corners = [(r0, z0, k, t0), (r0, z0, k + 1, t0), (r1, z1, k + 1, t1), (r1, z1, k, t1)]
            if not r1:
                del corners[3]
            p.face([(x + r * ring[n][0], y + r * ring[n][1], z) for r, z, n, t in corners],
                   [p.sheet.uv(strip, s + n * wide / sides, t) for r, z, n, t in corners])
    if cap:
        r, z = profile[-1]
        p.face([(x + r * c, y + r * d, z) for c, d in ring[:-1]], [p.sheet.uv(cap, 0.05 + 0.02 * c, 0.5 + 0.3 * d) for c, d in ring[:-1]])


def disc(p, x, y, z, r, k, sides=8):
    """Level round picture k of the strip discs."""
    ring = [2 * math.pi * i / sides for i in range(sides)]
    p.face([(x + r * math.cos(a), y + r * math.sin(a), z) for a in ring],
           [p.sheet.uv("discs", (k + 0.5) / 16 + 0.028 * math.cos(a), 0.5 - 0.45 * math.sin(a)) for a in ring])


# On the walls

def balcony(p, a, b, z, front=RAIL, deep=0.036, storey=STOREY, lod=0):
    """Open balcony on the wall line a-b (a on the left, seen from outside) of the storey that begins at z.
    front: strip, repeat, offset, rows. 14 triangles; a closed box of 8 at lod 1."""
    (c, d), high = beside(a, b, deep), z + storey * 0.41
    strip, wide, s, rows = front
    for e, f, part in ((c, d, 1), (a, c, 0.35), (d, b, 0.35)):
        upright(p, e, f, z, high, strip, wide * part, s, rows)
    if lod:
        return p.quad([(*c, high), (*d, high), (*b, high), (*a, high)], "roof", 0.08, 0.3)
    # The floor lies high enough to hide the balcony painted on the wall. Opposite faces may not share corners.
    e, f = beside(along(a, b, 0.03), along(a, b, 0.97), deep - 0.003)
    g, h = along(a, b, 0.03), along(a, b, 0.97)
    for u, v in ((f, e), (e, g), (h, f)):
        upright(p, u, v, z + 0.014, high, "plain", 0.06, 0.02)
    p.quad([(*c, z + 0.016), (*d, z + 0.016), (*b, z + 0.016), (*a, z + 0.016)], "edge", 0.08, 0.02)


def glazed(p, a, b, z, deep=0.036, storey=STOREY, lod=0):
    """Balcony closed with windows. 8 triangles."""
    c, d = beside(a, b, deep)
    upright(p, c, d, z, z + storey, "balcony", 0.123, 3 / 8 + 0.001, (0, 1))
    for e, f in ((a, c), (d, b)):
        upright(p, e, f, z, z + storey, "balcony", 0.034, 3 / 8 + 0.034, (0, 1))
    p.quad([(*c, z + storey), (*d, z + storey), (*b, z + storey), (*a, z + storey)], "edge", 0.08, 0.3)


def cloth(p, a, b, z0, z1, k, cells=4):
    """Washing between a and b, seen from both sides: cells pictures from k on."""
    upright(p, a, b, z0, z1, "washing", cells / 32, k / 32)
    c, d = beside(a, b, -0.003)
    upright(p, d, c, z0, z1, "washing", cells / 32, k / 32)


def entrance(p, a, b, k, high=0.076, deep=0.040, lod=0):
    """Front door k (cell of the strip entrance) on the wall line a-b, with a canopy and a step. 18 triangles."""
    e, f = beside(a, b, 0.003)
    upright(p, e, f, 0.004, high, "entrance", 1 / 8 - 0.004, k / 8 + 0.002)
    g, h = along(a, b, -0.12), along(a, b, 1.12)
    c, d = beside(g, h, deep)
    for z0, z1, strip, rows in ((high, high + 0.011, "edge", (0, 0.4)), (0.004, 0.016, "paving", (0, 0.5)))[:1 if lod else 2]:
        for u, v, wide in ((c, d, 0.1), (g, c, 0.04), (d, h, 0.04))[:1 if lod else 3]:
            upright(p, u, v, z0, z1, strip, wide, 0.02, rows)
        p.quad([(*c, z1), (*d, z1), (*h, z1), (*g, z1)], strip, 0.1, 0.02)


# On the roof

def parapet(p, x0, y0, x1, y1, z, high=0.024, wide=0.012, lod=0, skip=""):
    """Flat roof at z with a wall round it. 26 triangles; lod 1 a plain lid of 10. skip leaves out outer walls: f(ront), r, b, l."""
    o, i = ([(x0 + d, y0 + d), (x1 - d, y0 + d), (x1 - d, y1 - d), (x0 + d, y1 - d)] for d in (0, wide))
    for k in range(4):
        n = (k + 1) % 4
        if "frbl"[k] not in skip:
            upright(p, o[k], o[n], z, z + high, "edge", math.dist(o[k], o[n]), k * 0.2)
        if not lod:
            p.quad([(*o[k], z + high), (*o[n], z + high), (*i[n], z + high), (*i[k], z + high)], "edge", math.dist(o[k], o[n]), 0.1, (0, 0.4))
            upright(p, i[n], i[k], z + 0.002, z + high, "edge", 0.2, 0.3)
    a, c = (o[0], o[2]) if lod else (i[0], i[2])
    level(p, *a, *c, z + (high if lod else 0.002), "roof", 0.36, x0)


def lift_house(p, x0, y0, x1, y1, z0, z1, k=12):
    """Head of a lift or stairs, with a cabinet door (cell k of the strip machines) and a lid that stands out. 20 triangles."""
    crate(p, x0, y0, x1, y1, z0, z1 - 0.008, ("edge", 0.12, 0.13))
    crate(p, x0 - 0.006, y0 - 0.006, x1 + 0.006, y1 + 0.006, z1 - 0.008, z1, ("edge", 0.12, 0.5, (0, 0.3)), ("roof", 0.10, 0.6))
    m = x0 + (x1 - x0) * 0.3
    upright(p, (m - 0.014, y0 - 0.003), (m + 0.014, y0 - 0.003), z0, z1 - 0.012, "machines", 1 / 16, k / 16)


def vent(p, x, y, z, k=0, r=0.015, high=0.026):
    """Ventilator: 0 to 3 fan, 4 to 7 louvres. 10 triangles."""
    crate(p, x - r, y - r, x + r, y + r, z, z + high, ("machines", 1 / 16, (4 + k % 4) / 16), ("machines", 0.036, k / 16 + 0.002))


def tank(p, x, y, z, r=0.026, high=0.045, sides=6):
    """Water tank on a stand. 26 triangles."""
    lathe(p, x, y, [(r * 0.55, z), (r * 0.55, z + 0.016)], 4, "shed", 0.1, 0.02, turn=0.78)
    lathe(p, x, y, [(r, z + 0.014), (r, z + high), (0, z + high * 1.25)], sides, "metal", 0.15, 0.1)


def aerial(p, x, y, z0, z1, turn=0.0, kind=0, w=0.0065):
    """Mast with a television aerial: 0 a boom with three rods, 1 two rods, one above the other. 22 or 14 triangles."""
    c, s = math.cos(turn), math.sin(turn)
    lathe(p, x, y, [(w * 0.6, z0), (w * 0.5, z1)], 3, "metal", 0.03, 0.05, (0.3, 0.7), turn)
    rods = [(0, z1 - 0.007, 0.030), (0, z1 - 0.028, 0.022)] if kind else [(-0.022, z1 - 0.004, 0.026), (0, z1 - 0.004, 0.021), (0.022, z1 - 0.004, 0.016)]
    if not kind:
        rod(p, (x - 0.026 * c, y - 0.026 * s, z1 - 0.004), (x + 0.026 * c, y + 0.026 * s, z1 - 0.004), w, under=False)
    for away, z, half in rods:
        m, n = x + away * c, y + away * s
        rod(p, (m + half * s, n - half * c, z), (m - half * s, n + half * c, z), w, under=False)


def dish(p, x, y, z, r=0.022, turn=0.0, tilt=0.6):
    """Dish aerial on a post, looking towards turn. 18 triangles."""
    c, s = math.cos(turn), math.sin(turn)
    lathe(p, x, y, [(0.004, z), (0.004, z + r * 1.1)], 3, "metal", 0.03, 0.3)
    ring = [2 * math.pi * k / 8 for k in range(8)]
    for out, way in ((0.006, 1), (0.002, -1)):
        points = []
        for a in ring[::way]:
            u, v = r * math.cos(a), r * math.sin(a)
            f = out - v * math.sin(tilt)
            points.append((x + f * c - u * s, y + f * s + u * c, z + r * 1.1 + v * math.cos(tilt)))
        p.face(points, [p.sheet.uv("discs", 0.5 / 16 + 0.028 * math.cos(a), 0.5 - 0.45 * math.sin(a)) for a in ring[::way]])


# On the ground

def tree(p, x, y, size=0.05, ground=0.004, lod=0, crowns=2):
    """Trunk and leaning, overlapping crowns, about 2.1 times size high. 36 triangles, 21 with one crown, 9 or 4 at lod 1 or 2."""
    turn = (x * 7 + y * 13) % 6
    if lod:
        z, n = ground + size * 0.35, 3 if lod == 1 else 4
        body = [(size * 0.6, ground), (size * 0.95, z + size * 0.4), (0, z + size * 1.6)] if lod == 1 else [(size, ground), (0, z + size * 1.7)]
        return lathe(p, x, y, body, n, "leaves", 0.08, turn=turn)
    lathe(p, x, y, [(0.007, ground), (0.005, ground + size)], 3, "plain", 0.04, 0.9)
    for k, (away, low, r, high) in enumerate(((0.22, 0.45, 0.86, 1.25), (0.42, 1.00, 0.62, 1.0))[:crowns]):
        a, z, r, high = turn + k * 2.9, ground + size * low, r * size, high * size
        lathe(p, x + away * size * math.cos(a), y + away * size * math.sin(a),
              [(r * 0.92, z), (r * 0.80, z + high * 0.6), (0, z + high)], 5, "leaves", 0.10, k * 0.3, turn=a)


def hedge(p, x0, y0, x1, y1, high=0.024, ground=0.002):
    """10 triangles."""
    wide = max(x1 - x0, y1 - y0) * 0.6
    crate(p, x0, y0, x1, y1, ground, high, ("hedge", wide, x0, (0.2, 1)), ("hedge", wide, 0.3, (0, 0.35)))


def car(p, x, y, k, turn=0, ground=0.004, lod=0, size=1.0):
    """Car k (bay of the strip cars; 4, 6, 12, 19 and others are empty), its nose to the back, turned by degrees. 20 triangles, 10 at lod 1."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    s0, s1 = (k + 0.19) / 32, 0.60 / 32

    def ring(w, y0, y1, z):
        return [(x + size * (c * u - s * v), y + size * (s * u + c * v), ground + size * z) for u, v in ((-w, y0), (w, y0), (w, y1), (-w, y1))]

    def shell(low, high, side, top):
        for i in range(4):
            j = (i + 1) % 4
            p.quad([low[i], low[j], high[j], high[i]], "cars", s1, s0, side)
        p.quad(high, "cars", s1, s0, top)

    shell(ring(0.018, -0.042, 0.042, 0.003), ring(0.018, -0.041, 0.040, 0.019), (0.10, 0.19), (0.07, 0.59))
    if not lod:
        shell(ring(0.017, -0.034, 0.018, 0.019), ring(0.013, -0.023, 0.006, 0.032), (0.23, 0.29), (0.34, 0.47))


def swing(p, x, y, half=0.040, high=0.050, ground=0.008):
    """Frame along x with two seats. 38 triangles."""
    for e in (-half, half):
        for f in (-0.016, 0.016):
            rod(p, (x + e, y + f, ground), (x + e, y, ground + high), 0.0065, "discs", 3.5 / 16)
    rod(p, (x - half, y, ground + high), (x + half, y, ground + high), 0.0065, "discs", 3.5 / 16)
    for e in (-0.017, 0.017):
        cloth(p, (x + e - 0.007, y), (x + e + 0.007, y), ground + 0.012, ground + high, 20, 1)


def slide(p, x, y, ground=0.008, high=0.034):
    """Tower with a chute towards +x. 14 triangles."""
    crate(p, x - 0.013, y - 0.013, x + 0.013, y + 0.013, ground, ground + high, ("plain", 0.03, 6 / 8 + 0.02), ("plain", 0.03, 3 / 8 + 0.02))
    a, b, z = x + 0.013, x + 0.068, ground + high
    p.quad([(b, y - 0.009, ground + 0.004), (b, y + 0.009, ground + 0.004), (a, y + 0.009, z), (a, y - 0.009, z)], "metal", 0.03, 0.1, (0.1, 0.4))
    for points in ([(a, y - 0.009, ground), (b, y - 0.009, ground + 0.004), (a, y - 0.009, z)], [(b, y + 0.009, ground + 0.004), (a, y + 0.009, ground), (a, y + 0.009, z)]):
        p.face(points, [p.sheet.uv("plain", 0.40 + u, v) for u, v in ((0, 0.9), (0.03, 0.9), (0, 0.1))])


def playground(p, x0, y0, x1, y1, ground=0.004, lod=0):
    """Sanded yard with swings, slide, sand pit and hopping squares; about 0.28 by 0.16. About 65 triangles."""
    level(p, x0, y0, x1, y1, ground, "play", 0.004, 0.0125, (0.4, 0.6))
    if lod:
        return
    m, n = x1 - x0, y1 - y0
    swing(p, x0 + m * 0.24, y0 + n * 0.72, ground=ground)
    slide(p, x0 + m * 0.62, y0 + n * 0.74, ground)
    disc(p, x0 + m * 0.20, y0 + n * 0.26, ground + 0.004, n * 0.20, 2)
    level(p, x0 + m * 0.44, y0 + n * 0.16, x0 + m * 0.76, y0 + n * 0.40, ground + 0.004, "play", 0.105, 0.511, (0.15, 0.85))


def garages(p, x0, y0, x1, y1, high, count, ground=0.002):
    """Row of garages with their doors to the front (-y). 10 triangles."""
    crate(p, x0, y0, x1, y1, ground - 0.012, high, ("plain", 0.06, 0.03), ("roof", 0.5, 0.1), "f")
    upright(p, (x0, y0), (x1, y0), ground, high, "garage", count / 8)


def chimney(p, x, y, z0, z1, r=0.020, sides=6):
    """Brick chimney with a pale ring at the top."""
    lathe(p, x, y, [(r, z0), (r * 0.72, z1 - 0.03)], sides, "plain", 0.11, 7 / 8 + 0.005)
    lathe(p, x, y, [(r * 0.86, z1 - 0.03), (r * 0.80, z1)], sides, "plain", 0.11, 2 / 8 + 0.005, cap="roof")


def finish(p, name):
    """Part.finish(), and crowns that are round whatever the angle between their faces."""
    obj = p.finish(name)
    top, pixels = p.sheet.strips["leaves"]
    low, high = 1 - (top + pixels) / p.sheet.size, 1 - top / p.sheet.size
    uv, soft = obj.data.uv_layers[0].data, set()
    for f in obj.data.polygons:
        if all(low < uv[k].uv[1] < high for k in f.loop_indices):
            soft.update(f.edge_keys)
    for edge in obj.data.edges:
        if edge.key in soft:
            edge.use_edge_sharp = False
    return obj


# The model

BAY = 0.92 / 9
# Sections: left end, front, storeys, first bay of the strip (1 and 3 have balconies), fronts of the balconies.
SECTIONS = ((-0.46, -0.130, 5, 0, (RAIL, BARS)), (-0.46 + 3 * BAY, -0.110, 5, 1, (OCHRE, FLOWERS)), (-0.46 + 6 * BAY, -0.130, 6, 1, (RAIL, CORRUGATED)))
DEEP = 0.260
GLAZED = {(0, 1, 2), (1, 0, 3), (1, 2, 1), (2, 0, 1), (2, 0, 2), (2, 2, 4)}  # section, bay, storey
WASHING = {(0, 1, 3): 0, (1, 0, 1): 7, (1, 2, 3): 13, (2, 2, 2): 3, (2, 0, 4): 18}


def section(p, lod, n, x0, y0, storeys, first, fronts):
    """Three bays of the slab with their stairs at the back."""
    if lod == 2:
        y0 = -0.120  # all flush
    x1, y1, top = x0 + 3 * BAY, y0 + DEEP, PLINTH + storeys * STOREY
    a, b, c, d = (x0, y0), (x1, y0), (x1, y1), (x0, y1)
    foot = -0.012 if lod == 0 else -0.05
    for u, v in ((a, b), (c, d)):
        if lod:
            upright(p, u, v, foot, PLINTH, "edge", 0.3, 0.1)
        for k in range(3 if lod == 0 else 0):  # the cellar windows between the painted doors
            if (n, k, u) != (0, 0, a) and (k, u) != (1, c):  # behind the shops and the stairs
                upright(p, along(u, v, k / 3), along(u, v, (k + 1) / 3), foot, PLINTH, "base", 118 / 1024, 196 / 1024)
    for u, v, strip, rows in ((a, b, "panel", (storeys, storeys, 3)[lod]), (c, d, "stairs", (storeys, storeys, 2)[lod])):
        step = (top - PLINTH) / rows
        for i in range(rows):
            upright(p, u, v, PLINTH + i * step, PLINTH + (i + 1) * step, strip, 0.75, (first + 2 * i) / 4 if u == a else 0.5)
    # Ends of the block, the steps between the sections, and the storey that rises above its neighbour.
    if n != 1:
        u, v = (d, a) if n == 0 else (b, c)
        rows, low = (storeys, 3, 2)[lod], PLINTH if lod < 2 else foot
        step = (top - low) / rows
        if lod < 2:
            upright(p, u, v, foot, PLINTH, "edge", 0.26)
        for i in range(rows):
            upright(p, u, v, low + i * step, low + (i + 1) * step, "gable", 2 / 3, i / 3)
    if n == 2:
        upright(p, d, a, top - STOREY, top, "gable", 2 / 3, 1 / 3)
    if lod < 2:
        for u, v, high in (((b, (x1, y0 + 0.020), top),), (((x1, y1 - 0.020), c, top), (d, (x0, y1 - 0.020), top)), (((x0, y0 + 0.020), a, top - STOREY),))[n]:
            tall(p, u, v, foot, high, "edge", 0.8)
    lip = 0.008 if lod < 2 else 0
    parapet(p, x0 - lip * (n == 0), y0 - lip, x1 + lip * (n == 2), y1 + lip, top, lod=min(lod, 1), skip={0: "r", 1: "l"}.get(n, "") if lod == 2 else "")
    # Stairs, rising through the roof.
    m, w, out, head = (x0 + x1) / 2, 0.036, y1 + 0.035, top + 0.062
    s = [(m + w, out), (m - w, out)]
    if lod == 2:
        upright(p, *s, foot, head, "stairs", 132 / 1024, 318 / 1024)
    else:
        rows = storeys if lod == 0 else 3
        low = PLINTH if lod == 0 else foot
        step = (top - low) / rows
        if lod == 0:
            upright(p, *s, foot, PLINTH, "edge", 0.1, 0.3)
        for i in range(rows):
            upright(p, *s, low + i * step, low + (i + 1) * step, "stairs", 132 / 1024, 318 / 1024)
        upright(p, *s, top, head, "edge", 0.1, 0.3)
    for u, v in ((s[1], (m - w, y1 - 0.055)), ((m + w, y1 - 0.055), s[0])):
        tall(p, u, v, foot, head, "gable", storeys / 3)
    upright(p, (m - w, y1 - 0.055), (m + w, y1 - 0.055), top, head, "edge", 0.1, 0.6)
    level(p, m - w, y1 - 0.055, m + w, out, head, "roof", 0.1, 0.4)
    if lod == 2:
        return
    entrance(p, *(along(*s, f) for f in (0.02, 0.98)), (2, 0, 1)[n], lod=lod)
    for k in range(3):
        if (first + k) % 2:
            for i in range(storeys):
                z = PLINTH + i * STOREY
                u, v = (x0 + (k + 0.09) * BAY, y0), (x0 + (k + 0.94) * BAY, y0)
                if (n, k, i) in GLAZED:
                    glazed(p, u, v, z, lod=lod)
                    continue
                balcony(p, u, v, z, DISH if (n + k + i) % 7 == 5 else BICYCLE if (n + k + i) % 7 == 3 else fronts[k // 2 if n else i % 2], lod=lod)
                if (n, k, i) in WASHING and lod == 0:
                    e, f = beside(along(u, v, 0.08), along(u, v, 0.92), 0.030)
                    cloth(p, e, f, z + 0.050, z + 0.086, WASHING[n, k, i], 6)


def shops(p, lod, x0, y0, x1, y1, high=0.142):
    """Low wing in front of the left end: glass below a canopy, a coloured wall above."""
    foot, glass = -0.012 if lod == 0 else -0.05, 0.090
    if lod == 2:
        return crate(p, x0, y0, x1, y1, foot, high, ("plain", 0.1, 3 / 8 + 0.01), ("roof", 0.2, 0.3), "b")
    o = [(x0, y1), (x0, y0), (x1, y0), (x1, y1)]
    for a, b, cells in zip(o, o[1:], ((4, 1, 5), (1,), (1, 4, 1))):
        n = len(cells)
        for k, cell in enumerate(cells):
            upright(p, along(a, b, k / n), along(a, b, (k + 1) / n), foot, glass, "entrance", 0.117, cell / 8 + 0.004)
    crate(p, x0, y0, x1, y1, glass, high - 0.014, ("plain", 0.115, 3 / 8 + 0.005), None, "b")
    lip = 0.010
    crate(p, x0 - 0.008, y0 - lip, x1 + lip, y1, high - 0.014, high, ("edge", 0.3, 0.1), ("roof", 0.3, 0.3), "b")
    if lod == 0:
        crate(p, x0 - 0.010, y0 - 0.030, x1 + 0.030, y1 - 0.012, glass, glass + 0.009, ("edge", 0.3, 0.4, (0, 0.4)), ("edge", 0.3, 0.1))
        vent(p, x0 + 0.05, y0 + 0.07, high, 1, 0.017, 0.020)
        vent(p, x0 + 0.05, y0 + 0.17, high, 5, 0.013, 0.024)


def grounds(p, lod):
    """Lawns in front, a road with garages and the boiler house at the back."""
    E = EDGE
    for k, (y0, y1) in enumerate(((-E, -0.250), (-0.250, 0), (0, 0.250))):
        level(p, -E, y0, E, y1, 0.0, "lawn", 0.2, k * 0.37)
    level(p, -E, 0.250, E, E, 0.0, "roof", 0.8, 0.1)
    crate(p, -E, -E, E, E, -0.12, 0.0, ("edge", 1, 0))
    boiler = (0.315, 0.345, 0.455, 0.455)
    crate(p, *boiler, -0.012, 0.100, ("plain", 0.115, 7 / 8 + 0.005), ("roof", 0.2, 0.2))
    garages(p, -0.445, 0.392, 0.045, 0.460, 0.056, 8)
    if lod == 2:
        lathe(p, 0.345, 0.425, [(0.018, 0.05), (0.014, 0.50)], 3, "plain", 0.11, 7 / 8 + 0.005)
        for x, y, size in ((0.30, -0.36, 0.062),):
            tree(p, x, y, size, 0, 2)
        return
    chimney(p, 0.345, 0.425, 0.090, 0.500, sides=6 if lod == 0 else 3)
    for x0, y0, x1, y1 in ((-0.350, -0.460, -0.262, -0.140), (0.110, -E + 0.002, 0.145, -0.225)):  # slabs along y
        p.quad([(x1, y0, 0.004), (x1, y1, 0.004), (x0, y1, 0.004), (x0, y0, 0.004)], "paving", 0.3)
    level(p, -0.262, -0.225, E - 0.004, -0.190, 0.004, "paving", 0.8)
    playground(p, -0.215, -0.425, 0.065, -0.262, 0.004, lod)
    for x, k in ((-0.30667, 0), (0, 1), (0.30667, 2))[:3 if lod == 0 else 0]:
        level(p, x - 0.030, 0.130, x + 0.030, 0.252, 0.004, "paving", 0.1, k * 0.2)
    cars = ((-0.415, 0.283, 1, 90), (-0.190, 0.283, 29, 90), (-0.085, 0.283, 11, -90), (0.115, 0.283, 7, 90), (0.405, 0.283, 25, 90), (-0.100, 0.345, 24, 90), (0.180, 0.405, 20, 0))
    for x, y, k, turn in cars[:7 if lod == 0 else 2]:
        car(p, x, y, k, turn, 0.002, lod)
    trees = ((0.210, -0.330, 0.050, 2), (0.400, -0.405, 0.058, 2), (0.170, 0.212, 0.044, 1), (-0.120, 0.215, 0.040, 1), (0.425, 0.205, 0.038, 1), (0.066, -0.440, 0.034, 1), (-0.240, -0.440, 0.036, 1))
    for x, y, size, crowns in trees[:7 if lod == 0 else 3]:
        tree(p, x, y, size, 0.0, lod, crowns)
    if lod:
        return
    crate(p, 0.090, 0.415, 0.150, 0.458, 0.0, 0.038, ("shed", 0.1, 0.51), ("edge", 0.1, 0.2))  # refuse store
    upright(p, (0.340, 0.342), (0.430, 0.342), 0.0, 0.070, "entrance", 0.117, 7 / 8 + 0.004)
    vent(p, 0.415, 0.400, 0.100, 5)
    for box in ((0.155, -0.462, 0.455, -0.446), (-0.250, -0.462, 0.100, -0.446)):
        hedge(p, *box)
    # Washing on the green.
    for x in (0.275, 0.365):
        lathe(p, x, -0.290, [(0.004, 0.0), (0.0035, 0.056)], 3, "metal", 0.03, 0.1)
    cloth(p, (0.279, -0.290), (0.361, -0.290), 0.018, 0.054, 9, 7)


def build(sheet, lod):
    """Estate of about 1960: a slab of three sections, shops, garages and a boiler house between lawns."""
    p = kit.Part(sheet)
    for n, (x0, y0, storeys, first, fronts) in enumerate(SECTIONS):
        section(p, lod, n, x0, y0, storeys, first, fronts)
    shops(p, lod, -0.460, -0.445, -0.356, -0.130)
    grounds(p, lod)
    low, high = (PLINTH + n * STOREY + 0.002 for n in (5, 6))
    if lod == 0:
        tank(p, -0.060, -0.040, low)
        for x, y, z, k in ((-0.410, -0.060, low, 0), (-0.215, 0.010, low, 5), (0.085, 0.040, low, 2), (0.225, -0.060, high, 1), (0.410, 0.000, high, 6)):
            vent(p, x, y, z, k)
        for x, y, z, top, turn, kind in ((-0.385, 0.060, low, 0.770, 0.4, 0), (-0.310, -0.085, low, 0.735, 1.2, 1), (-0.185, -0.060, low, 0.785, 2.2, 0),
                                         (0.045, -0.060, low, 0.760, 0.2, 0), (0.200, 0.070, high, 0.838, 1.0, 1), (0.300, -0.075, high, 0.832, 2.6, 0), (0.400, 0.085, high, 0.826, 0.3, 1)):
            aerial(p, x, y, z, top, turn, kind)
        for x, y, z, turn in ((-0.255, -0.095, low, -1.2), (0.115, -0.050, low, -0.7), (0.360, -0.090, high, -1.4)):
            dish(p, x, y, z, turn=turn)
    return [finish(p, "slab%d" % lod)]
