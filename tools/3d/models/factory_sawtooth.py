"""The model factory_sawtooth, built by tools/3d/factories.py, which also paints its texture."""
from factories import *

# The pieces below may be used by the other factories: p is a factories.Part, p.level the level of detail. Where no
# strip is named they take what the sheet has, so they work with cwp_factory_01 and cwp_factory_02.
# A skin is the name of a strip or (strip, repeat, offset[, rows]).


def pick(p, *names):
    """The first of these strips that the sheet has."""
    return next(n for n in names if n in p.sheet.strips)


def paint(p):
    return pick(p, "accent", "steel")


def dark(p):
    """Skin for tyres and openings."""
    return ("docks", 0.008, 267 / 1024, (0.2, 0.8)) if "docks" in p.sheet.strips else ("doors", 0.04, 940 / 1024, (0.5, 0.9))


def cell(strip, k, n, mirror=False, rows=(0.0, 1.0)):
    """Skin with picture k of n."""
    return (strip, -0.98 / n, (k + 0.99) / n, rows) if mirror else (strip, 0.98 / n, (k + 0.01) / n, rows)


# ---------------------------------------------------------------- lines and boxes

def along(a, b, f):
    return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f


def beside(a, b, d):
    """The line a-b (a on the left, seen from outside) moved outwards by d."""
    k = d / math.dist(a, b)
    dx, dy = (b[1] - a[1]) * k, (a[0] - b[0]) * k
    return (a[0] + dx, a[1] + dy), (b[0] + dx, b[1] + dy)


def stand(x, y, turn=0.0, z=0.0):
    """Frame of a piece that stands at x, y, turned by degrees; its front is -y."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return lambda u, v, w: (x + c * u - s * v, y + s * u + c * v, z + w)


def skinned(p, points, skin):
    """Four-sided face: bottom left, bottom right, top right, top left."""
    if isinstance(skin, str):
        long, high = math.dist(points[0], points[1]), max(math.dist(points[1], points[2]), 1e-4)
        skin = (skin, min(long / high * p.sheet.strips[skin][1] / p.sheet.size, long * 2.5), points[0][0] * 0.7 + points[0][1] * 0.9)
    p.quad(points, *skin)


def upright(p, a, b, z0, z1, skin):
    skinned(p, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], skin)


def crate(p, x0, y0, x1, y1, z0, z1, side, top=None, skip="", at=None, under=None, **sides):
    """Box. skip leaves out walls f(ront), r, b, l; f=, r=, b=, l= give one wall its own skin; at is a frame of stand()."""
    at = at or (lambda *q: q)
    o = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i, key in enumerate("frbl"):
        if key not in skip:
            a, b = o[i], o[(i + 1) % 4]
            skinned(p, [at(*a, z0), at(*b, z0), at(*b, z1), at(*a, z1)], sides.get(key, side))
    if top:
        skinned(p, [at(*q, z1) for q in o], top)
    if under:
        skinned(p, [at(*q, z0) for q in o[::-1]], under)


def pipe(p, points, r, sides=5, strip=None, rows=(0.3, 0.6)):
    """Pipe through any points with mitred bends; 2 * sides triangles for each length. sides=3 makes a thin rod."""
    strip = strip or paint(p)
    points = [np.array(q, float) for q in points]
    ways = [(b - a) / np.linalg.norm(b - a) for a, b in zip(points, points[1:])]
    d = ways[0]
    u = np.cross(d, (0, 0, 1.0) if abs(d[2]) < 0.9 else (0, 1.0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    turns = [2 * math.pi * (k + 0.5) / sides for k in range(sides)]
    off = [r * (math.cos(a) * u + math.sin(a) * v) for a in turns]
    ring = [points[0] + o for o in off]
    for i, (q, d) in enumerate(zip(points[1:], ways)):
        n = d + (ways[i + 1] if i + 1 < len(ways) else d)
        after = [q + o - d * (o @ n) / (d @ n) for o in off]
        long = np.linalg.norm(q - points[i])
        for k in range(sides):
            j = (k + 1) % sides
            p.quad([after[k], ring[k], ring[j], after[j]], strip, long * 1.2, 0.02 + i * 0.3, rows)
        ring = after
        if i + 1 < len(ways):
            e = ways[i + 1]
            off = [o - e * (o @ e) for o in (c - q for c in after)]


def rod(p, a, b, w=0.007, strip=None):
    """6 triangles."""
    pipe(p, (a, b), w * 0.6, 3, strip)


def lathe(p, x, y, profile, sides, strip, wide=None, s=0.0, rows=(0.0, 1.0), turn=0.0, cap=None):
    """Round body through (radius, height) pairs, from the outside of the foot over the top; rows follow the way along it."""
    way = [0.0]
    for a, b in zip(profile, profile[1:]):
        way.append(way[-1] + math.dist(a, b))
    wide = wide or max(r for r, _ in profile) * 6.3 * p.sheet.strips[strip][1] / p.sheet.size / way[-1]
    ring = [(math.cos(turn + 2 * math.pi * k / sides), math.sin(turn + 2 * math.pi * k / sides)) for k in range(sides + 1)]
    for (r0, z0), (r1, z1), w0, w1 in zip(profile, profile[1:], way, way[1:]):
        t0, t1 = (rows[1] + (rows[0] - rows[1]) * w / way[-1] for w in (w0, w1))
        spots = [(r0, z0, 0, t0), (r0, z0, 1, t0), (r1, z1, 1, t1), (r1, z1, 0, t1)]
        spots = spots[1:] if r0 < 1e-6 else spots[:3] if r1 < 1e-6 else spots
        for k in range(sides):
            p.face([(x + r * ring[k + i][0], y + r * ring[k + i][1], z) for r, z, i, t in spots],
                   [p.sheet.uv(strip, s + (k + i) * wide / sides, t) for r, z, i, t in spots])
    if cap:
        r, z = profile[-1]
        p.face([(x + r * c, y + r * d, z) for c, d in ring[:-1]], [p.sheet.uv(cap, 0.262 + 0.004 * c, 0.5 + 0.2 * d) for c, d in ring[:-1]])


def pitched(p, x0, y0, x1, y1, eave, ridge, roof="roof", gable=None, lip=0.010):
    """Roof with its ridge along y and gables. 6 triangles."""
    gable = gable or pick(p, "brick", "control")
    m, z = (x0 + x1) / 2, eave - lip * (ridge - eave) / (x1 - x0) * 2
    skinned(p, [(x0 - lip, y1 + lip, z), (x0 - lip, y0 - lip, z), (m, y0 - lip, ridge), (m, y1 + lip, ridge)], roof)
    skinned(p, [(x1 + lip, y0 - lip, z), (x1 + lip, y1 + lip, z), (m, y1 + lip, ridge), (m, y0 - lip, ridge)], roof)
    for a, b, y in ((x0, x1, y0), (x1, x0, y1)):
        p.face([(a, y, eave), (b, y, eave), (m, y, ridge)], [p.sheet.uv(gable, *q) for q in ((0.03, 0.8), (0.11, 0.8), (0.07, 0.25))])


def parapet(p, x0, y0, x1, y1, z, high=0.022, wide=0.014, strip="concrete", roof="roof"):
    """Flat roof at z inside a wall. 26 triangles, 10 at levels 1 and 2."""
    o, i = ([(x0 + d, y0 + d), (x1 - d, y0 + d), (x1 - d, y1 - d), (x0 + d, y1 - d)] for d in (0, wide))
    for k in range(4):
        n = (k + 1) % 4
        upright(p, o[k], o[n], z, z + high, strip)
        if p.level == 0:
            skinned(p, [(*o[k], z + high), (*o[n], z + high), (*i[n], z + high), (*i[k], z + high)], strip)
            upright(p, i[n], i[k], z + 0.002, z + high, strip)
    a, c, top = (o[0], o[2], z + high) if p.level else (i[0], i[2], z + 0.002)
    p.quad([(*a, top), (c[0], a[1], top), (*c, top), (a[0], c[1], top)], roof, p.fit(roof, x1 - x0, 0.2), x0)


# ---------------------------------------------------------------- walls

def pier(p, a, b, f, z0, z1, wide=0.022, out=0.010, steps=1):
    """Brick pier at fraction f of a wall. 4 + 2 * steps triangles."""
    half = wide / 2 / math.dist(a, b)
    c, d = along(a, b, f - half), along(a, b, f + half)
    e, g = beside(c, d, out)
    skin = (pick(p, "brick", "control"), 12 / 1024, 3 / 1024, (0.25, 0.92))
    for i in range(steps):
        upright(p, e, g, z0 + (z1 - z0) * i / steps, z0 + (z1 - z0) * (i + 1) / steps, skin)
    upright(p, c, e, z0, z1, skin)
    upright(p, g, d, z0, z1, skin)


def bays(p, a, b, levels, n, first=0, wide=0.022, out=0.010, steps=1, skip=()):
    """Mill wall: tall steel windows between brick piers, a storey between every two heights in levels. 2 triangles
    a window and 4 + 2 * steps a pier; at levels 1 and 2 only 2 a storey. skip: bays without windows."""
    for i, (z0, z1) in enumerate(zip(levels, levels[1:])):
        if p.level:
            upright(p, a, b, z0, z1, ("brickwin", n / 8, (first + i) / 8))
            continue
        half = wide / 2 / math.dist(a, b)
        for k in range(n):
            if k not in skip:
                upright(p, along(a, b, k / n + half), along(a, b, (k + 1) / n - half), z0, z1,
                        ("brickwin", 100 / 1024, ((first + k + 3 * i) % 8 * 128 + 24) / 1024, (6 / 90, 71 / 90)))
    for k in range(1, n if p.level == 0 else 0):
        pier(p, a, b, k / n, levels[0], levels[-1], wide, out, steps)


def corners(p, x0, y0, x1, y1, z0, z1, wide=0.036, out=0.012, cap=True):
    """Corner piers with stone caps. 72 triangles."""
    for x in (x0 - out, x1 + out - wide):
        for y in (y0 - out, y1 + out - wide):
            crate(p, x, y, x + wide, y + wide, z0, z1, (pick(p, "brick", "control"), 14 / 1024, 2 / 1024, (0.25, 0.92)))
            if cap:
                crate(p, x - 0.004, y - 0.004, x + wide + 0.004, y + wide + 0.004, z1, z1 + 0.012, "concrete", "concrete")


# ---------------------------------------------------------------- pieces of a works

def ladder(p, a, b, face, wide=0.022, step=0.036):
    """Ladder from a up to b, seen from the compass angle face (degrees). 12 triangles and 2 a rung."""
    c, s = math.cos(math.radians(face)), math.sin(math.radians(face))
    side = np.array((-s, c, 0)) * wide / 2
    a, b = np.array(a, float), np.array(b, float)
    for d in (-side, side):
        rod(p, a + d, b + d, 0.006)
    n = int((b - a)[2] / step)
    for k in range(1, n):
        q = a + (b - a) * k / n
        p.quad([q - side - (0, 0, 0.003), q + side - (0, 0, 0.003), q + side + (0, 0, 0.003), q - side + (0, 0, 0.003)], paint(p), 0.02, 0.1, (0.4, 0.7))


def chimney(p, x, y, z0, z1, r0, r1, hoops=5, plinth=0.16, face=-120, strip="stack"):
    """Round brick chimney with iron hoops, corbelled crown, open mouth at z1, square plinth and a ladder on the side of the
    compass angle face; plinth is the height of its foot, 0 for none. 596 triangles with 5 hoops and a ladder, 128 at level 1, 23 at level 2."""
    L, sides = p.level, (12, 8, 5)[p.level]
    turn, foot, neck = math.radians(face or 0), z0 + plinth, z1 - 0.075

    def radius(z):
        return r0 + (r1 - r0) * (z - foot) / (neck - foot)

    if plinth:
        h = r0 * 1.22
        crate(p, x - h, y - h, x + h, y + h, z0, foot - 0.012, pick(p, "brick", "control"), None if L == 0 else "concrete")
        if L == 0:
            crate(p, x - h - 0.008, y - h - 0.008, x + h + 0.008, y + h + 0.008, foot - 0.012, foot + 0.004, "concrete", "concrete")
    if L == 2:
        return lathe(p, x, y, [(r0, foot), (r1 * 1.1, z1)], sides, strip, 1, cap=dark(p)[0])
    rows = hoops
    for i in range(rows):  # every row shows one painted hoop, just below its middle; the real one covers it
        low, high = (foot + (neck - foot) * f / rows for f in (i, i + 1))
        lathe(p, x, y, [(radius(low), low), (radius(high), high)], sides, strip, 0.25, 0.05 + 0.02 * i, (0.2, 0.6), turn)
        z = low + (high - low) * 0.52
        r = radius(z)
        if L == 0:
            lathe(p, x, y, [(r - 0.001, z - 0.012), (r + 0.006, z), (r - 0.001, z + 0.012)], sides, dark(p)[0], 0.006, dark(p)[2], (0.3, 0.7), turn)
    r = r1
    crown = [(r, neck), (r + 0.012, neck + 0.006), (r + 0.012, neck + 0.030), (r + 0.004, neck + 0.035), (r + 0.004, z1), (r - 0.012, z1), (r - 0.012, z1 - 0.03)]
    lathe(p, x, y, crown if L == 0 else [crown[0], crown[1], crown[4]], sides, "concrete", 0.4, turn=turn, cap=dark(p)[0])
    if L == 0 and face is not None:
        c, s = math.cos(math.radians(face)), math.sin(math.radians(face))
        a, b = (radius(z) + 0.012 for z in (foot, neck))
        ladder(p, (x + a * c, y + a * s, foot), (x + (b + 0.006) * c, y + (b + 0.006) * s, z1 - 0.02), face)


def roof_vent(p, x, y, z, r=0.018, high=0.04, kind="box", foot=0.03):
    """Ventilator: "box" with louvres and a hipped lid (12 triangles), "cowl" a round pipe with a hat (16), "fan" a flat
    machine (10). foot is how far it reaches below z into a sloping roof."""
    if p.level:
        crate(p, x - r, y - r * 1.2, x + r, y + r * 1.2, z - foot, z + high, ("louvre", 0.06, 0.005), paint(p))
    elif kind == "cowl":
        lathe(p, x, y, [(r * 0.6, z - foot), (r * 0.6, z + high * 0.7)], 5, pick(p, "duct", "column"), 0.05, 0.02)
        lathe(p, x, y, [(r * 0.55, z + high * 0.64), (r * 1.1, z + high * 0.62), (0, z + high)][1:], 6, paint(p), 0.1)
    elif kind == "fan":
        crate(p, x - r, y - r, x + r, y + r, z - foot, z + high, cell("machines", 5, 16), cell("machines", int(abs(x + y) * 40) % 4, 16, rows=(0.05, 0.95)))
    else:
        crate(p, x - r, y - r * 1.3, x + r, y + r * 1.3, z - foot, z + high * 0.7, ("louvre", 0.06, 0.005))
        low = [(x - r * 1.4, y - r * 1.7), (x + r * 1.4, y - r * 1.7), (x + r * 1.4, y + r * 1.7), (x - r * 1.4, y + r * 1.7)]
        for k in range(4):
            a, b = low[k], low[(k + 1) % 4]
            p.face([(*a, z + high * 0.68), (*b, z + high * 0.68), (x, y, z + high * 1.15)], [p.sheet.uv(paint(p), u, t) for u, t in ((0.02, 0.9), (0.06, 0.9), (0.04, 0.4))])


def sawtooth_bay(p, x0, x1, y0, y1, eave, rise, vents=(), kinds=("box",), open_=(), lean=0.028, glass=None, roof="roof", gable=None, back=True):
    """One tooth of a weaving shed roof: glass on its left (-x) side, ridge along y. vents: places along y, open_: numbers of
    bays with an open pane. About 50 triangles, 12 for a box vent, 4 for an open pane; 30 at level 1, 6 at level 2."""
    L, w, top = p.level, x1 - x0, eave + rise
    glass, gable = glass or pick(p, "north", "monitor"), gable or pick(p, "brick", "control")
    rep = p.fit(glass, y1 - y0, rise)

    def slope(f, y, out=0.0):
        return x0 + lean * f - out, y, eave + rise * f + out * 0.2

    p.quad([slope(0, y1), slope(0, y0), slope(1, y0), slope(1, y1)], glass, rep, x0 * 1.875)
    p.quad([(x1, y0, eave), (x1, y1, eave), (x0 + lean, y1, top), (x0 + lean, y0, top)], roof, p.fit(roof, y1 - y0, w * 0.8), x0 * 0.625)
    for a, b, y in ((x0, x1, y0), (x1, x0, y1))[:2 if back else 1]:
        p.poly([(a, y, eave), (b, y, eave), (x0 + lean, y, top)], gable, 0, (a, b), eave - 0.03, top + 0.06, 0.125)
    for i, y in enumerate(vents if L < 2 else ()):
        f = 0.52
        roof_vent(p, x0 + lean + (w - lean) * f, y, top - rise * f, kind=kinds[i % len(kinds)])
    if L == 2:
        return
    ends = (y0, y1) if back else (y0,)
    pipe(p, ((x0 + lean, y0 - 0.010, top), (x0 + lean, y1 + 0.010 * back, top)), 0.011, 4, "concrete")
    for y in ends:
        pipe(p, ((x0 + lean, y, top), (x1 - 0.003, y, eave + 0.004)), 0.010, 4, "concrete")
    if L:
        return
    # Gutter in the valley, bars on the glass, open panes.
    p.quad([(x1 - 0.026, y0, eave + 0.020), (x1 + 0.004, y0, eave + 0.020), (x1 + 0.004, y1, eave + 0.020), (x1 - 0.026, y1, eave + 0.020)], pick(p, "duct", "steel"), 0.03, 0.02)
    n = round(rep * BAYS[glass])
    for k in range(1, n):
        y = y0 + (y1 - y0) * k / n
        rod(p, slope(0, y, 0.001), slope(1, y, 0.001), 0.007, "concrete")
    for k in open_:
        a, b = (y0 + (y1 - y0) * (k + f) / n for f in (0.12, 0.88))
        f0, f1, out = 0.36, 0.86, 0.030
        s = k / 16 + 0.008
        p.quad([slope(f0, b, out), slope(f0, a, out), slope(f1, a, 0.002), slope(f1, b, 0.002)], glass, 0.047, s, (0.10, 0.75))
        for points in ([slope(f0, a, out), slope(f0, a), slope(f1, a)], [slope(f0, b), slope(f0, b, out), slope(f1, b)]):
            p.face(points, [p.sheet.uv(dark(p)[0], dark(p)[2] + u, t) for u, t in ((0, 0.8), (0.004, 0.8), (0.002, 0.3))])


def tank(p, x, y, z0, z1, high, r, sides=10, strip=None, legs=4, access=True):
    """Water tank on braced legs from z0 to z1, its drum high above that. 144 triangles with a ladder and a pipe,
    45 at level 1, 20 at level 2."""
    L, strip = p.level, strip or pick(p, "tank", "accent")
    sides = (sides, 7, 4)[L]
    lathe(p, x, y, [(r, z1), (r, z1 + high), (r * 1.06, z1 + high), (0, z1 + high + r * 0.45)][:4 if L == 0 else 2] + [(0, z1 + high + r * 0.45)] * (L > 0), sides, strip, 0.5, 0.1, (0.05, 1))
    if L == 2:
        return crate(p, x - r * 0.5, y - r * 0.5, x + r * 0.5, y + r * 0.5, z0, z1, dark(p))
    spots = [(x + r * 0.82 * math.cos(2 * math.pi * (k + 0.5) / legs), y + r * 0.82 * math.sin(2 * math.pi * (k + 0.5) / legs)) for k in range(legs)]
    for k, a in enumerate(spots):
        b = spots[(k + 1) % legs]
        rod(p, (*a, z0), (*a, z1 + 0.002), 0.011)
        if L == 0:
            zs = z0 + (z1 - z0) * 0.12, z0 + (z1 - z0) * 0.88
            rod(p, (*a, zs[k % 2]), (*b, zs[1 - k % 2]), 0.006)
    if L == 0:
        lathe(p, x, y, [(0, z1), (r, z1)], sides, dark(p)[0], 0.004, 0.262)
        if access:
            pipe(p, ((x, y, z0), (x, y, z1)), 0.008, 4)
            ladder(p, (x + r + 0.012, y, z0), (x + r + 0.012, y, z1 + high), 0)


def cyclone(p, x, y, z0, z1, r, inlet=None):
    """Dust cyclone on legs, its cone ending above z0, the outlet at z1; inlet: point the duct comes from, at any height.
    116 triangles, 140 with a duct; 47 or 63 at level 1, 18 at level 2."""
    L, strip, sides = p.level, pick(p, "duct", "column"), (9, 7, 4)[p.level]
    h = z1 - z0
    low, eave, top = z0 + h * 0.22, z0 + h * 0.55, z0 + h * 0.82
    lathe(p, x, y, [(r * 0.22, low), (r, eave), (r, top), (r * 0.35, top + h * 0.05)][:4 if L < 2 else 3], sides, strip, 0.35, 0.02, (0.1, 0.8), cap=strip)
    if L == 0:
        lathe(p, x, y, [(r * 0.35, top), (r * 0.35, z1 - h * 0.05)], 6, strip, 0.1, 0.02)
        lathe(p, x, y, [(r * 0.62, z1 - h * 0.06), (0, z1)], 6, paint(p), 0.1)
        for k in range(4):
            a = math.pi * (k + 0.5) / 2
            c, s = r * 1.02 * math.cos(a), r * 1.02 * math.sin(a)
            rod(p, (x + c, y + s, z0), (x + c, y + s, top - h * 0.05), 0.008)
        lathe(p, x, y, [(r * 0.5, z0), (r * 0.42, low + 0.004)], 5, paint(p), 0.1, cap=strip)  # bin
    if inlet and L < 2:
        z = top - h * 0.09
        pipe(p, (inlet, (inlet[0], inlet[1], z), (x, y, z)) if abs(inlet[2] - z) > 0.01 else (inlet, (x, y, z)), r * 0.30, 6 if L == 0 else 4, strip, (0.1, 0.5))


def heap(p, x, y, rx, ry, high, strip="coal", sides=10, ground=0.002, seed=1):
    """Uneven heap of coal, ore or scrap. 5 * sides triangles."""
    rng = np.random.default_rng(seed)
    sides = (sides, 6, 5)[p.level]
    rings = []
    for f, z in ((1.0, ground), (0.66, high * 0.55), (0.25, high * 0.95))[:3 if p.level == 0 else 2]:
        ring = [(f * rng.uniform(0.86, 1.1), 2 * math.pi * (k + rng.uniform(-0.2, 0.2)) / sides) for k in range(sides)]
        rings.append([(x + rx * q * math.cos(a), y + ry * q * math.sin(a), z if z == ground else z * rng.uniform(0.85, 1.12)) for q, a in ring])
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for k in range(sides):
            j = (k + 1) % sides
            p.quad([a[k], a[j], b[j], b[k]], strip, 0.045, k * 0.045 + i * 0.3, (0.1, 0.9))
    for k in range(sides):
        p.face([rings[-1][k], rings[-1][(k + 1) % sides], (x, y, high)], [p.sheet.uv(strip, k * 0.05 + u, t) for u, t in ((0, 0.8), (0.03, 0.8), (0.015, 0.2))])


def conveyor(p, a, b, wide=0.04, high=0.04, legs=(0.35, 0.7), ground=0.0, strip="gallery"):
    """Covered gallery with its floor from a up to b, on trestles at these fractions of the way. 14 triangles and 18 a trestle."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    side = np.array((-d[1], d[0], 0)) / math.hypot(d[0], d[1]) * wide / 2
    up, long = np.array((0, 0, high)), np.linalg.norm(d)
    rep = max(1, round(long * p.sheet.strips[strip][1] / p.sheet.size / high * 16)) / 16
    p.quad([a - side, b - side, b - side + up, a - side + up], strip, rep)
    p.quad([b + side, a + side, a + side + up, b + side + up], strip, rep)
    ridge = up * 1.25
    p.quad([a - side + up, b - side + up, b + ridge, a + ridge], "roof", long)
    p.quad([b + side + up, a + side + up, a + ridge, b + ridge], "roof", long)
    for q, s in ((a, side), (b, -side)):
        p.quad([q + s, q - s, q - s + up, q + s + up], *dark(p))
    if p.level == 0:
        p.quad([a + side, b + side, b - side, a - side], paint(p), long, 0, (0.3, 1))
        for f in legs:
            q = a + d * f
            for s in (side, -side):
                rod(p, (q[0] + s[0] * 1.6, q[1] + s[1] * 1.6, ground), q + s, 0.009)
            z = (0, 0, (q[2] - ground) * 0.45)
            rod(p, q + side * 1.25 - z, q - side * 1.25 - z, 0.007)


def pipe_bridge(p, a, b, z, pipes=((-0.012, 0.009, None), (0.012, 0.012, None)), posts=3, wide=0.05, ground=0.0, drop=(0, 0)):
    """Pipes from a to b at height z on trestles. pipes: (offset, radius, strip) each; drop: how far the pipes run down at
    either end. 10 triangles a pipe, 10 more for each drop, 18 a trestle; at level 1 one square pipe a pipe, no trestles."""
    u, v = beside(a, b, 1)
    n = np.array((u[0] - a[0], u[1] - a[1], 0))
    if p.level == 2:
        return
    for off, r, strip in pipes:
        c, d = (np.array((*q, z + r)) + n * off for q in (a, b))
        line = [c - (0, 0, drop[0])] * bool(drop[0]) + [c, d] + [d - (0, 0, drop[1])] * bool(drop[1])
        pipe(p, line, r, 5 if p.level == 0 else 3, strip or pick(p, "duct", "pipe"), (0.1, 0.6))
    for k in range(posts if p.level == 0 else 0):
        q = np.array((*along(a, b, (k + 0.5) / posts), 0))
        s = n * wide / 2
        for e in (s, -s):
            rod(p, q + e + (0, 0, ground), q + e + (0, 0, z), 0.009)
        rod(p, q + s * 1.2 + (0, 0, z - 0.003), q - s * 1.2 + (0, 0, z - 0.003), 0.009)


def wheels(p, at, half, places, r, deep=0.012):
    """Six-sided wheels on both sides of a vehicle. 24 triangles an axle."""
    skin = dark(p)
    ring = [(r * math.cos(math.pi * k / 3), r + r * math.sin(math.pi * k / 3) * 1.1) for k in range(6)]
    for v in places:
        for way in (1, -1):
            u, i = half * way, (half - deep) * way
            p.face([at(u, v + c, w) for c, w in ring[::way]], [p.sheet.uv(skin[0], skin[2] + 0.004 + c / r * 0.003, 0.5) for c, w in ring[::way]])
            for k in (0, 2, 3, 5):
                (c, w), (d, x) = ring[k], ring[(k + 1) % 6]
                points = [at(u, v + c, w), at(i, v + c, w), at(i, v + d, x), at(u, v + d, x)]
                p.quad(points if way == 1 else [points[1], points[0], points[3], points[2]], *skin)


def lorry(p, x, y, turn=0.0, kind=0, long=0.20, ground=0.0, cab=None):
    """Lorry with a bonnet, nose to -y before the turn. kind: picture of the strip lorry on its body: 0 box, 1 tarpaulin,
    2 tank, 3 open planks with crates (cwp_factory_02: four tanks). cab: picture of its cab, 4 or 5. 82 triangles (92 with crates), 28 at level 1, 10 at level 2."""
    at, L, old = stand(x, y, turn, ground), p.level, "docks" in p.sheet.strips
    side, front, back = (cab or 4 + kind % 2, 6, 7) if old else (4, 5, 6)
    v0, v1, h, high = -long / 2, long / 2, 0.033, 0.062 if old and kind == 3 else 0.092
    nose, seat = v0 + 0.030, v0 + 0.066
    skin, mirror = cell("lorry", kind, 8), cell("lorry", kind, 8, True)
    end = cell("lorry", back, 8)
    lid = ("lorry", 0.10, kind / 8 + 0.01, (0.1, 0.5))
    if L == 2:
        return crate(p, -h, v0, h, v1, 0.0, high, skin, lid, at=at)
    if old and kind == 3:
        crate(p, -h, seat + 0.004, h, v1, 0.026, high, skin, dark(p), at=at, f=dark(p), b=skin, l=mirror)
        if L == 0:
            crate(p, -h + 0.006, seat + 0.012, h - 0.006, v1 - 0.03, 0.05, 0.088, cell("goods", 1, 16), cell("goods", 2, 16), at=at)
    else:
        crate(p, -h, seat + 0.004, h, v1, 0.026, high, skin, lid, at=at, f=end, b=end, l=mirror)
    c, cf = side / 8, cell("lorry", front, 8, rows=(0.02, 0.5))
    tone = ("lorry", 0.02, c + 0.095, (0.1, 0.5))
    crate(p, -0.030, nose, 0.030, seat, 0.020, 0.074, ("lorry", 0.052, c + 0.012, (0.0, 0.65)), tone, at=at, f=cf, b=dark(p), l=("lorry", -0.052, c + 0.064, (0.0, 0.65)))
    crate(p, -0.022, v0, 0.022, nose, 0.018, 0.048, tone, tone, "b", at=at, f=cell("lorry", front, 8, rows=(0.5, 1.0)))
    if L == 0:
        crate(p, -0.022, v0 + 0.01, 0.022, v1 - 0.004, 0.012, 0.027, dark(p), at=at, skip="f")
        wheels(p, at, 0.034, (v0 + 0.022, v1 - 0.038), 0.015)


def wagon(p, x, y, turn=0.0, kind="van", long=0.25, ground=0.006):
    """Railway wagon along y: "van" with sliding doors and a rounded roof, "coal" open and loaded (cwp_factory_02: ore).
    96 or 88 triangles, 10 at levels 1 and 2."""
    at, L, old = stand(x, y, turn, ground), p.level, "goods" in p.sheet.strips
    h, v, floor = 0.038, long / 2, 0.030
    side = cell("lorry", 3 if old else 7, 8)
    high = 0.105 if kind == "van" else 0.075
    end = (side[0], side[1] * 0.3, side[2], side[3])
    crate(p, -h, -v, h, v, floor if L == 0 else 0.0, high, side, "roof" if L else None, at=at, f=end, b=end)
    if L:
        return
    if kind == "van":
        for u, w, u1, w1 in ((-h - 0.004, high, -h * 0.4, high + 0.013), (-h * 0.4, high + 0.013, h * 0.4, high + 0.013), (h * 0.4, high + 0.013, h + 0.004, high)):
            p.quad([at(u, v + 0.004, w), at(u, -v - 0.004, w), at(u1, -v - 0.004, w1), at(u1, v + 0.004, w1)], "roof", 0.3, 0.05, (0.2, 0.6))
        for w, s in ((-v, 1), (v, -1)):
            p.quad([at(-h * s, w, high), at(h * s, w, high), at(h * 0.4 * s, w, high + 0.013), at(-h * 0.4 * s, w, high + 0.013)], *end)
        for u in (h + 0.003, -h - 0.003):
            s = 1 if u > 0 else -1
            p.quad([at(u, -0.035 * s, floor), at(u, 0.035 * s, floor), at(u, 0.035 * s, high - 0.004), at(u, -0.035 * s, high - 0.004)], "accent" if old else "rust", 0.06, 0.03, (0.3, 1))
    else:
        coal, m = "coal" if old else "ore", high + 0.018
        for s in (1, -1):
            p.quad([at(h * s, -v * s, high - 0.004), at(h * s, v * s, high - 0.004), at(0, v * 0.6 * s, m), at(0, -v * 0.6 * s, m)], coal, 0.12, 0.2)
            p.face([at(-h * s, -v * s, high - 0.004), at(h * s, -v * s, high - 0.004), at(0, -v * 0.6 * s, m)], [p.sheet.uv(coal, *q) for q in ((0, 0.9), (0.04, 0.9), (0.02, 0.1))])
    crate(p, -h * 0.85, -v, h * 0.85, v, 0.018, floor, paint(p), at=at)
    wheels(p, at, 0.030, (-v * 0.6, v * 0.6), 0.013, 0.008)
    for u, w, e in ((-0.022, -v, -v - 0.010), (0.022, -v, -v - 0.010), (0, v, v + 0.010)):  # buffers, coupling
        rod(p, at(u, w, 0.024), at(u, e, 0.024), 0.009)


def track(p, a, b, wide=0.10, high=0.006, stop=True):
    """Siding from a to b with a buffer stop at b. 28 triangles, 2 without the stop (more where split_ground cuts it)."""
    c, d = beside(a, b, wide / 2)
    e, f = beside(a, b, -wide / 2)
    rep = math.dist(a, b) / (wide * 40)
    p.quad([(*c, high), (*d, high), (*f, high), (*e, high)], "track", rep)
    if p.level == 0 and stop:
        u = np.array((d[0] - f[0], d[1] - f[1], 0)) / wide
        w = np.array((b[0] - a[0], b[1] - a[1], 0)) / math.dist(a, b)
        m = np.array((*b, high)) - w * 0.03
        for s in (-0.022, 0.022):
            rod(p, m + u * s, m + u * s + (0, 0, 0.045), 0.010)
            rod(p, m + u * s + w * 0.028, m + u * s + (0, 0, 0.04), 0.009)
        q = m - w * 0.006 + (0, 0, 0.026)
        side = u * 0.034
        p.quad([q + side, q - side, q - side + (0, 0, 0.018), q + side + (0, 0, 0.018)], "hazard", 0.09)


def canopy(p, x0, x1, y, deep, z, ties=5, posts=0, ground=0.0, strip=None):
    """Sloping canopy before a wall at y that faces -y, hung on rods or standing on posts. 10 triangles, 6 a rod or post."""
    strip = strip or paint(p)
    f, high = y - deep, 0.012
    low = z - deep * 0.12
    p.quad([(x0, f, low), (x1, f, low), (x1, f, low + high), (x0, f, low + high)], strip, (x1 - x0) * 1.5, 0, (0.0, 0.6))
    p.quad([(x0, f, low + high), (x1, f, low + high), (x1, y, z + high), (x0, y, z + high)], pick(p, "sheet", "roof"), (x1 - x0) * 0.8)
    p.quad([(x0, y, z), (x1, y, z), (x1, f, low), (x0, f, low)], strip, x1 - x0, 0, (0.4, 1))
    for a, b, x in ((y, f, x0), (f, y, x1)):
        za, zb = (z if q == y else low for q in (a, b))
        p.quad([(x, a, za), (x, b, zb), (x, b, zb + high), (x, a, za + high)], strip, 0.1, 0, (0.0, 0.6))
    for k in range(ties if p.level == 0 else 0):
        x = x0 + (x1 - x0) * (k + 0.5) / ties
        rod(p, (x, f + 0.012, low + high), (x, y, z + high + deep * 0.42), 0.007)
    for k in range(posts if p.level == 0 else 0):
        x = x0 + 0.008 + (x1 - x0 - 0.016) * k / max(posts - 1, 1)
        rod(p, (x, f + 0.010, ground), (x, f + 0.010, low + 0.003), 0.010)


def loading_dock(p, x0, x1, y, pictures, deep=0.09, floor=0.036, high=0.150, strip=None, deep_roof=0.15, ties=None):
    """Platform with doors (pictures of the strip docks, or doors in cwp_factory_02) in a wall at y that faces -y, steps, bumpers
    and a canopy. 106 triangles with 4 doors, 26 at level 1, 18 at level 2."""
    n, strip = len(pictures), strip or pick(p, "docks", "doors")
    crate(p, x0, y - deep, x1, y, DEEP if p.level < 2 else 0, floor, "concrete", "concrete", "b")
    for k, i in enumerate(pictures if p.level < 2 else ()):
        a, b = ((x0 + (x1 - x0) * f, y - 0.004) for f in (k / n, (k + 1) / n))
        upright(p, a, b, floor, high, cell(strip, i, 8))
        if p.level == 0:
            m = (a[0] + b[0]) / 2
            crate(p, m - 0.028, y - deep - 0.006, m + 0.028, y - deep, 0.018, 0.032, dark(p), dark(p), "b")
    canopy(p, x0 - 0.015, x1 + 0.015, y, deep_roof, high + 0.004, n + 1 if ties is None else ties)
    if p.level == 0:
        for k in range(3):
            crate(p, x1 + k * 0.012, y - 0.06, x1 + (k + 1) * 0.012, y - 0.004, 0.0, floor * (3 - k) / 4, "concrete", "concrete", "bl")


def fence(p, points, high=0.045, kind="fence", ground=0.0, posts=0.0):
    """Works fence through (x, y) points: "fence" railings, "brick" a wall with a stone coping. posts: distance of real posts.
    4 triangles a length for railings, 6 for a wall, 10 a post."""
    if p.level == 2:
        return
    thick = 0.007 if kind == "fence" else 0.014
    for a, b in zip(points, points[1:]):
        c, d = beside(a, b, thick / 2)
        e, f = beside(a, b, -thick / 2)
        long = math.dist(a, b)
        skin = (pick(p, "fence", "truss"), long * 1.1, 0) if kind == "fence" else (pick(p, "brick", "control"), max(1, round(long / high * 0.42)) / 8, 0, (0.22, 1))
        low = ground - 0.005 if p.level == 0 else -0.05
        upright(p, c, d, low, ground + high, skin)
        upright(p, f, e, low, ground + high, skin)
        if kind != "fence":
            z = ground + high
            c, d = beside(a, b, thick / 2 + 0.003)
            e, f = beside(a, b, -thick / 2 - 0.003)
            p.quad([(*c, z), (*d, z), (*f, z), (*e, z)], "concrete", long)
        n = max(round(long / posts), 1) if posts and p.level == 0 else 0
        for k in range(n + 1 if n else 0):
            x, y = along(a, b, k / n)
            crate(p, x - 0.008, y - 0.008, x + 0.008, y + 0.008, ground - 0.005, ground + high + 0.008, "concrete", "concrete")


def barrel(p, x, y, z=0.0, k=0, r=0.0095, high=0.026):
    """Oil drum. 16 triangles."""
    skin = ("goods", 14 / 1024, (513 + 16 * k) / 1024) if "goods" in p.sheet.strips else ("pipe", 0.05, 0.02)
    lathe(p, x, y, [(r, z), (r, z + high)], 6, *skin, cap=skin[0])
    top = p.uvs[-6:]
    p.uvs[-6:] = [(skin[2] + 5 / 1024 + 0.002 * i / 6, top[i][1]) for i in range(6)]


def goods(p, x, y, k, z=0.0, wide=0.05, deep=0.035, high=0.032, turn=0.0):
    """Stack: k 0..3 crates, 4..7 sacks or bales, 8..11 drums, 12..15 timber. 10 triangles."""
    crate(p, -wide / 2, -deep / 2, wide / 2, deep / 2, 0, high, cell("goods", k, 16), cell("goods", k, 16, rows=(0.05, 0.6)), at=stand(x, y, turn, z))


def car(p, x, y, k, turn=0, ground=0.0, size=1.12):
    """Car k (bay of the strip cars; 2, 8, 13, 17, 23 to 25, 27 to 29 are empty), its nose to the back. 20 triangles, 10 at level 1."""
    at = stand(x, y, turn, ground)
    s0, s1 = (k + 0.19) / 32, 0.60 / 32

    def shell(low, high, side, top):
        a, b = ([at(size * u, size * v, size * z) for u, v in ((-w, y0), (w, y0), (w, y1), (-w, y1))] for w, y0, y1, z in (low, high))
        for i in range(4):
            j = (i + 1) % 4
            p.quad([a[i], a[j], b[j], b[i]], "cars", s1, s0, side)
        p.quad(b, "cars", s1, s0, top)

    shell((0.018, -0.042, 0.042, 0.003), (0.018, -0.041, 0.040, 0.019), (0.10, 0.19), (0.07, 0.59))
    if p.level == 0:
        shell((0.017, -0.034, 0.018, 0.019), (0.013, -0.023, 0.006, 0.032), (0.23, 0.29), (0.34, 0.47))


# ---------------------------------------------------------------- the model

MILL = (-0.88, 0.30, 0.20, 0.580)
SHED = (-0.90, -0.42, 0.30, 0.30)
FLOORS = (0.030, 0.155, 0.280, 0.405, 0.530)
TOWER = (-0.905, 0.205, -0.725, 0.385)


def mill(p):
    """Four storeys with corner piers, cornice, roof lantern, fire escape and pipes at the back."""
    L, (x0, y0, x1, y1), top = p.level, MILL, FLOORS[-1]
    crate(p, x0, y0, x1, y1, DEEP, FLOORS[0], "concrete", skip="f")
    zs = FLOORS if L < 2 else (FLOORS[0], FLOORS[2], FLOORS[4])
    upper = FLOORS[1:] if L < 2 else zs
    bays(p, (x0, y0), (x1, y0), upper, 8, 0, steps=2)
    bays(p, (x1, y1), (x0, y1), zs, 8, 3, steps=2)
    bays(p, (x0, y1), (x0, y0), zs, 2, 1, steps=2)
    bays(p, (x1, y0), (x1, y1), upper, 2, 5, steps=2)
    lip = 0.018 if L < 2 else 0
    if L < 2:
        crate(p, x0 - lip, y0 - lip, x1 + lip, y1 + lip, top, top + 0.018, "concrete", "concrete", under="concrete")
        corners(p, x0, y0, x1, y1, FLOORS[0], top + 0.056)
    parapet(p, x0 - lip / 2, y0 - lip / 2, x1 + lip / 2, y1 + lip / 2, top + (0.018 if L < 2 else 0), 0.024 if L < 2 else 0.042)
    if L == 2:
        return
    # Lantern on the roof and what stands beside it.
    z = top + (0.020 if L == 0 else 0.042)
    a, b, c, d = -0.62, 0.385, 0.02, 0.495
    crate(p, a, b, c, d, z, z + 0.030, ("north", 0.6, 0))
    m = (b + d) / 2
    for u, v, w in (((a, b), (c, b), 0.0), ((c, d), (a, d), 0.3)):
        p.quad([(*u, z + 0.030), (*v, z + 0.030), (v[0], m, z + 0.070), (u[0], m, z + 0.070)], "north", 0.625, w)
    for x, u, v in ((c, b, d), (a, d, b)):
        p.face([(x, u, z + 0.030), (x, v, z + 0.030), (x, m, z + 0.070)], [p.sheet.uv("brick", *q) for q in ((0.03, 0.8), (0.11, 0.8), (0.07, 0.3))])
    crate(p, 0.085, 0.40, 0.165, 0.50, z, z + 0.075, "brick", "roof")  # lift house
    for x, y, kind in ((-0.66, 0.355, "cowl"), (-0.34, 0.345, "cowl"), (-0.03, 0.345, "cowl"), (-0.55, 0.535, "box"), (-0.30, 0.535, "fan"), (-0.10, 0.535, "box")):
        roof_vent(p, x, y, z, 0.019, 0.045, kind, 0.0)
    if L:
        return
    pipe(p, ((a - 0.008, m, z + 0.070), (c + 0.008, m, z + 0.070)), 0.008, 4, "concrete")
    upright(p, (0.105, 0.398), (0.145, 0.398), z, z + 0.055, cell("machines", 13, 16))
    # Fire escape and doors.
    a, b, out = -0.4525, -0.2175, y1 + 0.040
    for i, z in enumerate(FLOORS[1:4]):
        for u, v in ((b - 0.05, b), (a, a + 0.05)):
            crate(p, u, y1, v, out, z - 0.004, z + 0.004, paint(p), paint(p), "f", under=paint(p))
            upright(p, (v, out), (u, out), z + 0.004, z + 0.042, ("fence", 0.07, 0, (0, 0.7)))
        u, v = (a + 0.05, b - 0.05) if i % 2 else (b - 0.05, a + 0.05)
        w = FLOORS[i] if i else 0.0
        for y, s in ((out, 1), (out - 0.022, -1)):
            line = [(u, y, w), (v, y, z), (v, y, z + 0.012), (u, y, w + 0.012)]
            p.quad(line if (u > v) == (s > 0) else [line[1], line[0], line[3], line[2]], paint(p), 0.15, 0, (0.3, 0.9))
        line = [(u, out - 0.022, w + 0.010), (u, out, w + 0.010), (v, out, z + 0.010), (v, out - 0.022, z + 0.010)]
        p.quad(line if u < v else [line[1], line[0], line[3], line[2]], paint(p), 0.1, 0.1, (0.3, 0.9))
        rod(p, (u, out, w + 0.045), (v, out, z + 0.045), 0.006)
    for u in (a + 0.004, b - 0.004):
        rod(p, (u, out - 0.004, -0.01), (u, out - 0.004, FLOORS[3]), 0.007)
    for x, k in ((-0.8125, 5), (-0.1375, 0)):
        upright(p, (x + 0.055, y1 + 0.004), (x - 0.055, y1 + 0.004), 0.0, 0.095, cell("docks", k, 8))
    # Steam pipes on brackets along the back.
    for z, r, end in ((0.158, 0.010, -0.150), (0.134, 0.008, 0.020)):
        y = y1 + 0.028
        pipe(p, ((0.42, y, z), (end, y, z), (end, y1 - 0.01, z)), r, 5, "duct", (0.1, 0.6))
    for x in (0.10, 0.23, 0.33):
        crate(p, x - 0.004, y1 - 0.01, x + 0.004, y1 + 0.040, 0.118, 0.126, paint(p), paint(p), "f")
    for x in (x0 + 0.27, x1 - 0.135):
        rod(p, (x, y1 + 0.014, 0.0), (x, y1 + 0.014, top), 0.010)


def tower(p):
    """Stairs and water tower with a pyramid roof."""
    L, (x0, y0, x1, y1) = p.level, TOWER
    o, body, top = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0.64, 0.775
    crate(p, x0, y0, x1, y1, DEEP, FLOORS[0], "concrete")
    m, tip = ((x0 + x1) / 2, (y0 + y1) / 2), 0.92
    for k in range(4):
        a, b = o[k], o[(k + 1) % 4]
        steps = 5 if L == 0 else 2
        for i in range(steps):  # a tall window on every landing
            z0, z1 = (FLOORS[0] + (body - FLOORS[0]) * f / steps for f in (i, i + 1))
            seen = k in (0, 3) or i >= steps * 0.75
            upright(p, a, b, z0, z1, ("front", 100 / 1024, 270 / 1024, (0.02, 0.98)) if seen else ("brick", 1 / 8, k / 8, (0.25, 0.9)))
        c, d = beside(a, b, 0.010 if L == 0 else 0)
        upright(p, a, b, body, top, ("front", 126 / 1024, 129 / 1024, (0.0, 0.62)) if L == 0 else ("brick", 1 / 8, 0))
    if L < 2:
        corners(p, x0, y0, x1, y1, FLOORS[0], top + 0.030, 0.030, 0.008)
    if L == 0:
        for z, d in ((body, 0.013), (top, 0.016)):
            crate(p, x0 - d, y0 - d, x1 + d, y1 + d, z - 0.010, z + 0.010, "concrete", "concrete", under="concrete")
    for k in range(4):
        a, b = (along(m, q, 1.0 if L else 0.94) for q in (o[k], o[(k + 1) % 4]))
        z = top + (0.010 if L == 0 else 0)
        p.face([(*a, z), (*b, z), (*m, tip)], [p.sheet.uv("accent", *q) for q in ((0.0, 0.95), (0.12, 0.95), (0.06, 0.3))])
    if L == 0:
        lathe(p, *m, [(0.010, tip - 0.02), (0.012, tip + 0.012), (0, tip + 0.035)], 4, "concrete", 0.05)
        rod(p, (*m, tip + 0.02), (*m, tip + 0.075), 0.007)


def sheds(p):
    L, (x0, y0, x1, y1) = p.level, SHED
    eave, rise, w = 0.225, 0.130, (x1 - x0) / 6
    crate(p, x0, y0, x1, y1, DEEP, 0.030, "concrete", skip="b")
    opened = ((0, 2), (1,), (3, 0), (2,), (1, 3), (2,))
    for k in range(6):
        sawtooth_bay(p, x0 + k * w, x0 + (k + 1) * w, y0, y1, eave, rise, (-0.32, -0.08, 0.16), ("box", "cowl", "box") if k % 2 else ("cowl", "box", "cowl"), opened[k], back=False)
    wall = (0.030, eave)
    if L == 0:
        bays(p, (x0, y0), (x1, y0), wall, 6, 0, skip=(1, 2, 3, 4), out=0.008)
        upright(p, (x0 + w, y0), (x1 - w, y0), 0.148, eave, ("brick", 0.5, 0, (0.18, 0.95)))
    else:
        bays(p, (x0, y0), (x1, y0), wall, 6)
    bays(p, (x0, y1), (x0, y0), wall, 5, 2, out=0.008)
    bays(p, (x1, y0), (x1, y1), wall, 5, 4, out=0.008)
    if L < 2:
        crate(p, x0 - 0.010, y0 - 0.010, x1 + 0.010, y1, eave - 0.008, eave + 0.004, "concrete", "concrete", "b", under="concrete")
        for x, y in ((x0 + 0.0135, y0 - 0.0135), (x1 - 0.0135, y0 - 0.0135)):
            crate(p, x - 0.020, y - 0.006, x + 0.020, y + 0.034, 0.028, eave + 0.018, ("brick", 14 / 1024, 2 / 1024, (0.25, 0.92)), "concrete")
    loading_dock(p, x0 + w, x1 - w, y0, (0, 1, 3, 1))


def power(p):
    """Engine house, boiler house with its chimney, coal and conveyor."""
    L = p.level
    x0, y0, x1, y1, eave = 0.20, 0.285, 0.365, 0.585, 0.255
    crate(p, x0, y0, x1, y1, DEEP, 0.03, "concrete", skip="l")
    m = (x0 + x1) / 2
    if L == 0:  # arched door between tall windows
        upright(p, (x0, y0), (x1, y0), 0.03, eave, ("front", 126 / 1024, 129 / 1024))
        for a, b in (((x1, y1), (x0, y1)),):
            for f, g, s in ((0, 0.5, 270), (0.5, 1, 270)):
                upright(p, along(a, b, f), along(a, b, g), 0.03, eave, ("front", 100 / 1024, s / 1024))
        upright(p, (x1, y0), (x1, y1), 0.03, eave, "brick")
    else:
        crate(p, x0, y0, x1, y1, 0.03, eave, ("brickwin", 1 / 8, 0), skip="l")
    pitched(p, x0, y0, x1, y1, eave, eave + 0.085, "roof", "brick", 0.012 if L == 0 else 0)
    if L == 0:
        pipe(p, ((m, y0 - 0.014, eave + 0.087), (m, y1 + 0.014, eave + 0.087)), 0.008, 4, "concrete")
    for y in (0.37, 0.50) if L < 2 else ():
        roof_vent(p, m, y, eave + 0.085, 0.020, 0.045, "box", 0.02)
    # Boiler house.
    x0, y0, x1, y1, top = 0.395, 0.27, 0.640, 0.60, 0.240
    crate(p, x0, y0, x1, y1, DEEP, 0.03, "concrete")
    bays(p, (x0, y0), (x1, y0), (0.03, top), 2, 2)
    bays(p, (x1, y0), (x1, y1), (0.03, top), 2, 5)
    bays(p, (x1, y1), (x0, y1), (0.03, top), 2, 0)
    bays(p, (x0, y1), (x0, y0), (0.03, top), 2, 4)
    if L < 2:
        corners(p, x0, y0, x1, y1, 0.03, top + 0.004, 0.030, 0.010, False)
    d = 0.014 if L == 0 else 0
    parapet(p, x0 - d, y0 - d, x1 + d, y1 + d, top, 0.026)
    z = top + (0.002 if L == 0 else 0.026)
    if L < 2:  # louvred ridge over the boilers
        crate(p, 0.445, 0.36, 0.530, 0.56, z, z + 0.036, ("louvre", 0.25, 0))
        pitched(p, 0.445, 0.36, 0.530, 0.56, z + 0.036, z + 0.062, "sheet", "accent", 0.008)
    if L == 0:
        for y in (0.40, 0.52):
            lathe(p, 0.590, y, [(0.015, z), (0.015, z + 0.110), (0.018, z + 0.110), (0.018, z + 0.118)], 7, "duct", 0.1, 0.01, cap=dark(p)[0])
        crate(p, 0.560, 0.585, 0.600, 0.606, 0.0, 0.10, cell("docks", 7, 8), "concrete", "f")
    # Flue to the chimney.
    cx, cy, high = 0.735, 0.44, 1.18
    crate(p, x1 - 0.01, cy - 0.032, cx - 0.05, cy + 0.032, 0.0 if L == 0 else -0.05, 0.105, "brick", "concrete", "lr")
    chimney(p, cx, cy, DEEP if L else -0.012, high, 0.066, 0.043, plinth=0.17 + (0.0 if L else 0.012) + (0.12 if L else 0))
    if L == 0:
        crate(p, cx - 0.082, cy - 0.082, cx + 0.082, cy + 0.082, DEEP, 0.022, "concrete", "concrete")
    # Coal: bunker walls, heap, conveyor to the bunkers, barrow run.
    heap(p, 0.690, 0.070, 0.105, 0.130, 0.095)
    conveyor(p, (0.672, 0.045, 0.060), (0.560, 0.340, 0.268), 0.042, 0.040, (0.36, 0.66))
    if L == 0:
        for box in ((0.585, 0.208, 0.800, 0.222), (0.585, -0.080, 0.800, -0.066)):
            crate(p, *box, -0.012, 0.052, "concrete", "concrete")
        heap(p, 0.560, 0.120, 0.035, 0.030, 0.026, "coal", 6, seed=4)
        crate(p, 0.500, 0.225, 0.545, 0.262, 0.002, 0.045, dark(p), "scrap", "b")  # ash bin
    return cx, cy, high


def office(p):
    L = p.level
    x0, y0, x1, y1, floor = 0.420, -0.600, 0.765, -0.235, 0.108
    top = 0.03 + 3 * floor
    crate(p, x0, y0, x1, y1, DEEP, 0.03, "concrete")
    for i in range(3):
        z = 0.03 + i * floor
        for k, (a, b, n) in enumerate((((x0, y0), (x1, y0), 3), ((x1, y0), (x1, y1), 3), ((x1, y1), (x0, y1), 3), ((x0, y1), (x0, y0), 3))):
            upright(p, a, b, z, z + floor, ("office", n / 8, ((i * 3 + k * 2) % 8) / 8))
    d = 0.014 if L < 2 else 0
    if L == 0:
        crate(p, x0 - d, y0 - d, x1 + d, y1 + d, top, top + 0.012, "concrete", under="concrete")
    parapet(p, x0 - d, y0 - d, x1 + d, y1 + d, top + (0.012 if L == 0 else 0), 0.022)
    if L == 2:
        return
    # Middle bay with the entrance, the clock on top of it.
    m, out, high = (x0 + x1) / 2, y0 - 0.022, top + 0.050
    a, b = m - 0.056, m + 0.056
    face = ("office", 100 / 1024, (2 * 128 + 14) / 1024)
    crate(p, a, out, b, y0, DEEP, 0.03, "concrete", skip="b")
    for i in range(3):
        z = 0.03 + i * floor
        crate(p, a, out, b, y0, z, z + floor, ("office", 0.02, 0.0), f=("office", face[1], (i * 2 % 8 * 128 + 14) / 1024) if i else cell("front", 0, 8), skip="b")
    crate(p, a, out, b, y0 + 0.02, top, high, ("office", 0.03, 0, (0.8, 0.98)), "concrete")
    c = high + 0.062
    clock = ("front", 36 / 1024, (512 + 46) / 1024, (0.0, 0.44))
    crate(p, m - 0.034, out + 0.004, m + 0.034, out + 0.060, high, c, "brick", f=clock, r=clock, l=clock)
    o = [(m - 0.040, out - 0.002), (m + 0.040, out - 0.002), (m + 0.040, out + 0.066), (m - 0.040, out + 0.066)]
    for k in range(4):
        p.face([(*o[k], c), (*o[(k + 1) % 4], c), (m, out + 0.032, c + 0.042)], [p.sheet.uv("accent", *q) for q in ((0, 0.9), (0.05, 0.9), (0.025, 0.3))])
    if L:
        return
    canopy(p, m - 0.075, m + 0.075, out, 0.055, 0.098, 0, 2)
    for i in range(2):
        crate(p, m - 0.05 - 0.012 * (1 - i), out - 0.030 + 0.014 * i, m + 0.05 + 0.012 * (1 - i), out, 0.0, 0.010 + 0.010 * i, "concrete", "concrete", "b")
    z = top + 0.014
    crate(p, 0.640, -0.33, 0.735, -0.27, z, z + 0.060, ("concrete", 0.2, 0.1), "roof")
    roof_vent(p, 0.480, -0.30, z, 0.020, 0.030, "fan", 0)
    roof_vent(p, 0.480, -0.47, z, 0.016, 0.045, "cowl", 0)
    roof_vent(p, 0.700, -0.45, z, 0.020, 0.034, "fan", 0)
    for x in (0.545, 0.575):  # chimneys of the caretaker
        crate(p, x, -0.262, x + 0.022, -0.232, top, top + 0.085, ("brick", 0.02, 0.003, (0.3, 0.9)), dark(p))


def yard(p):
    """Siding, vehicles, stores, gate."""
    L = p.level
    track(p, (0.872, -0.855), (0.872, 0.620))
    wagon(p, 0.872, 0.075, kind="coal")
    wagon(p, 0.872, -0.200, kind="coal")
    wagon(p, 0.872, -0.560, kind="van")
    for x, kind in ((-0.60, 0), (-0.40, 1), (0.00, 3)):
        lorry(p, x, -0.622, 0, kind)
    if L < 2:
        lorry(p, 0.215, -0.52, 174, 1, 0.19)
    tank(p, 0.375, -0.075, 0.0, 0.27, 0.085, 0.052)
    cyclone(p, 0.372, 0.115, 0.0, 0.345, 0.042, (0.295, 0.115, 0.255))
    pipe_bridge(p, (0.450, 0.275), (0.450, -0.240), 0.170, posts=2)
    front, z = -0.850, 0.036  # z: height of the platform
    stock = ((-0.700 + 0.03, -0.470, 1, z, 4), (-0.300, -0.470, 2, z, -6), (-0.235, -0.462, 6, z, 3), (-0.170, -0.468, 0, z, 0), (0.075, -0.465, 7, z, 5),
             (-0.850, -0.480, 12, 0, 90), (-0.850, -0.560, 13, 0, 90), (-0.795, -0.500, 14, 0, 88), (-0.850, -0.700, 4, 0, 90), (-0.800, -0.700, 6, 0, 86), (-0.825, -0.700, 5, 0.032, 90),
             (-0.260, -0.800, 3, 0, 0), (-0.200, -0.800, 1, 0, 5), (-0.232, -0.800, 2, 0.032, -4))
    for x, y, k, w, turn in (stock, stock[6:], ())[L]:
        goods(p, x, y, k, w or -0.006, turn=turn)
    fence(p, ((-0.920, SHED[1] + 0.005), (-0.920, front), (0.120, front)), 0.052, "brick")
    fence(p, ((0.385, front), (0.815, front)), 0.050, "fence", posts=0.215)
    # Gate house with the barrier beside it.
    a, b = 0.130, 0.225
    crate(p, a, front, b, front + 0.085, -0.012, 0.078, ("front", 126 / 1024, 385 / 1024), "roof", l="brick", r=("front", 0.05, 0.455))
    if L:
        if L == 1:
            for x, y, k, turn in ((0.47, -0.72, 0, 0), (0.62, -0.72, 6, 0)):
                car(p, x, y, k, turn)
        return
    crate(p, a - 0.012, front - 0.010, b + 0.012, front + 0.097, 0.078, 0.088, "concrete", "roof", under="concrete")
    crate(p, 0.150, front + 0.05, 0.170, front + 0.07, 0.086, 0.115, ("brick", 0.02, 0.003, (0.3, 0.9)), dark(p))
    for x in (0.240, 0.375):
        crate(p, x - 0.011, front - 0.011, x + 0.011, front + 0.011, -0.012, 0.074, ("brick", 14 / 1024, 2 / 1024, (0.25, 0.92)))
        crate(p, x - 0.014, front - 0.014, x + 0.014, front + 0.014, 0.074, 0.082, "concrete", "concrete")
    crate(p, 0.252, front - 0.003, 0.366, front + 0.003, 0.034, 0.043, ("hazard", 0.25, 0), ("hazard", 0.25, 0))
    # Bicycle shed.
    x0, x1, y = 0.580, 0.795, -0.800
    upright(p, (x0, y + 0.003), (x1, y + 0.003), 0.0, 0.048, cell("front", 5, 8, rows=(0.12, 1)))
    upright(p, (x1, y), (x0, y), 0.0, 0.048, "sheet")
    canopy(p, x0 - 0.008, x1 + 0.008, y + 0.008, 0.045, 0.054, 0, 4)
    for x, y, k, turn in ((0.440, -0.715, 0, 0), (0.500, -0.712, 5, 0), (0.560, -0.717, 10, 180), (0.680, -0.715, 6, 0)):
        car(p, x, y, k, turn)
    for i, (x, y, w) in enumerate(((-0.10, -0.810, 0), (-0.078, -0.806, 0), (-0.056, -0.811, 0), (-0.089, -0.788, 0), (-0.245, -0.600, 0))):
        barrel(p, x, y, w or -0.006, i % 4, high=0.026 + 0.006 * (not w))
    for x in (-0.50, 0.02):  # lamps
        rod(p, (x, front + 0.02, 0.0), (x, front + 0.02, 0.135), 0.009)
        crate(p, x - 0.006, front + 0.016, x + 0.006, front + 0.050, 0.133, 0.140, paint(p), paint(p), under=("dock", 0.03, 0.115, (0.1, 0.13)))


def build(sheet, level):
    """Textile mill of the usual kind: spinning mill with its tower, weaving sheds, boiler house, offices and a siding."""
    p = Part(sheet, level)
    mill(p)
    tower(p)
    sheds(p)
    mouth = power(p)
    office(p)
    yard(p)
    return p.done(), {"locator_chimney": mouth}
