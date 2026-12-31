"""The model airliner_prop, built by tools/3d/airliner_prop.py, which also paints its texture."""
from airliner_prop import *

START = -LENGTH / 2
# Fuselage: share of length from the nose, s on the texture, half width, height of the widest line, reach above and below it.
HULL = [(0.0, 0.0, 0.007, -0.054, 0.007, 0.007), (0.006, 0.004, 0.026, -0.052, 0.025, 0.026), (0.018, 0.012, 0.046, -0.049, 0.041, 0.044),
        (0.046, 0.0315, 0.074, -0.039, 0.056, 0.070), (0.0665, 0.0510, 0.089, -0.031, 0.096, 0.084), (0.092, 0.071, 0.102, -0.022, 0.110, 0.097),
        (0.13, 0.104, 0.114, -0.012, 0.119, 0.111), (0.19, 0.154, 0.123, -0.002, 0.125, 0.123), (0.28, 0.230, 0.125, 0.004, 0.126, 0.125),
        (0.45, 0.372, 0.125, 0.006, 0.125, 0.126), (0.602, 0.5, 0.123, 0.007, 0.121, 0.123), (0.70, 0.749, 0.115, 0.014, 0.113, 0.115),
        (0.78, 0.816, 0.101, 0.024, 0.099, 0.101), (0.86, 0.883, 0.079, 0.038, 0.077, 0.079), (0.93, 0.941, 0.052, 0.051, 0.051, 0.052),
        (0.975, 0.979, 0.029, 0.061, 0.028, 0.029), (1.0, 1.0, 0.006, 0.067, 0.006, 0.006)]
CUT, RESUME = 0.602, 0.6665  # here a piece of the jet's longer cabin is left out, so that the windows keep their shape
# Wings and tail: distance out (or height), leading edge y, height, chord, thickness.
WING = [(0.0, -0.28, -0.080, 0.46, 0.085), (0.46, -0.24, -0.050, 0.38, 0.062), (0.90, -0.19, -0.008, 0.28, 0.042),
        (1.20, -0.149, 0.022, 0.192, 0.026), (1.285, -0.125, 0.031, 0.140, 0.017), (1.32, -0.085, 0.034, 0.068, 0.006)]
TAIL = [(0.02, 0.86, 0.050, 0.27, 0.032), (0.40, 0.92, 0.063, 0.185, 0.020), (0.475, 0.942, 0.065, 0.142, 0.014), (0.50, 0.972, 0.066, 0.078, 0.005)]
FIN = [(0.05, 0.835, 0, 0.300, 0.036), (0.25, 0.880, 0, 0.250, 0.027), (0.39, 0.922, 0, 0.198, 0.018), (0.44, 0.955, 0, 0.145, 0.012),
       (0.46, 0.997, 0, 0.068, 0.005)]
SIDE_FIN = [(-0.050, 0.975, 0, 0.060, 0.005), (-0.025, 0.935, 0, 0.135, 0.014), (0.055, 0.905, 0, 0.200, 0.024), (0.17, 0.915, 0, 0.187, 0.021),
            (0.255, 0.945, 0, 0.140, 0.014), (0.285, 0.980, 0, 0.070, 0.005)]
# Engines: out, y of the cowling's lip, height, turn of the propeller, outline of the nacelle behind the cowling
ENGINES = [(0.42, -0.41, -0.052, 0.72, [(0.112, 0.046), (0.20, 0.0475), (0.34, 0.043), (0.50, 0.026), (0.62, 0.0)]),
           (0.80, -0.37, -0.016, 1.20, [(0.112, 0.046), (0.19, 0.0465), (0.30, 0.039), (0.42, 0.022), (0.50, 0.0)])]
COWL = [(0.0, 0.0415, 0.0), (0.007, 0.0485, 0.03), (0.024, 0.0525, 0.075), (0.085, 0.0530, 0.195)]  # distance back, radius, s
BLADE = [(0.012, 0.0050, 60), (0.050, 0.0100, 48), (0.115, 0.0130, 30), (0.135, 0.0065, 26)]  # radius, half width, pitch

GLASS = jet.hull_place(0.042, 0.975, False)
HOT = jet.place(jet.R_POD, 0.79, 0.5)
TIP = jet.place(jet.R_FIN, 0.48, 0.16)  # the livery's thin stripe
METAL, BLACK = jet.swatch("metal"), jet.swatch("black")


def ring(x, y, z, radius, sides, turn=-math.pi / 2):
    angles = [turn + 2 * math.pi * k / sides for k in range(sides)]
    return [(x + radius * math.cos(a), y, z + radius * math.sin(a)) for a in angles]


def loft(b, fore, aft, uv, shut=True):
    """Skin between two rows of points that run anticlockwise seen from the front. uv: one place, or a function
    of end (0 or 1) and share along the row."""
    n = len(fore)
    for k in range(n if shut else n - 1):
        i = (k + 1) % n
        points = [fore[k], aft[k], aft[i], fore[i]]
        places = [uv(e, j / n) for e, j in ((0, k), (1, k), (1, k + 1), (0, k + 1))] if callable(uv) else [uv] * 4
        keep = [j for j, p in enumerate(points) if p not in points[:j]]
        b.face([points[j] for j in keep], [places[j] for j in keep])


def rod(b, p, q, radius, uv, sides=3, end=None):
    """Thin round bar from p to q; end: radius at q."""
    p, q = Vector(p), Vector(q)
    along = (q - p).normalized()
    u = along.orthogonal().normalized()
    v = along.cross(u)
    turns = [2 * math.pi * k / sides for k in range(sides)]
    a, c = ([tuple(at + r * (math.cos(t) * u + math.sin(t) * v)) for t in turns] for at, r in ((p, radius), (q, radius if end is None else end)))
    for k in range(sides):
        i = (k + 1) % sides
        b.face([a[k], a[i], c[i], c[k]], [uv] * 4)
    b.face(c, [uv] * sides)


def lamp(b, x, y, z, wide, long, name, high=None):
    """Lamp glass: six-sided, pointed in front and behind."""
    around = [(x + wide * math.cos(math.pi * k / 3), y, z + (high or wide) * math.sin(math.pi * k / 3)) for k in range(6)]
    for k in range(6):
        p, q = around[k], around[(k + 1) % 6]
        b.face([p, q, (x, y - long, z)], [jet.swatch(name)] * 3)
        b.face([q, p, (x, y + long, z)], [jet.swatch(name)] * 3)


def edge_of(y, way):
    """Height of the spine (way 1) or keel (way -1)."""
    return float(np.interp((y - START) / LENGTH, [h[0] for h in HULL], [h[3] + (h[4] if way > 0 else -h[5]) for h in HULL]))


def fuselage(level):
    sides = (18, 14, 8)[level]
    rows = [HULL[i] for i in (range(17), (0, 2, 3, 4, 6, 8, 10, 12, 14, 16), (0, 2, 4, 7, 10, 13, 16))[level]]
    b = jet.Builder()

    def spot(h, k, rear):
        turn = 2 * math.pi * k / sides - math.pi / 2
        rise = math.sin(turn)
        point = (h[2] * math.cos(turn), START + h[0] * LENGTH, h[3] + rise * (h[4] if rise > 0 else h[5]))
        return point, jet.hull_place(RESUME if rear and h[0] == CUT else h[1], 1 - abs(2 * k / sides - 1), rear)
    for fore, aft in zip(rows, rows[1:]):
        for k in range(sides):
            b.face(*zip(*(spot(h, i, fore[0] >= CUT) for h, i in ((fore, k), (aft, k), (aft, k + 1), (fore, k + 1)))))
    for h in (rows[0], rows[-1]):
        b.face(*zip(*(spot(h, k, h[0] > CUT) for k in range(sides))))
    return b.finish("hull%d" % level)


def wing(name, stations, foil, top, low, side=1, upright=False, x=0.0, boot=True):
    """Loft a wing or fin with its rubber de-icing boot along the leading edge."""
    b = jet.Builder()
    first, last = stations[0][0], stations[-1][0]
    half = [share for share, _ in foil].index(1.0)

    def point(st, f):
        out, lead, height, chord, depth = st
        y = lead + f[0] * chord
        return (x + f[1] * depth, y, out) if upright else (side * out, y, height + f[1] * depth)
    for n, (a, c) in enumerate(zip(stations, stations[1:])):
        for k, f0 in enumerate(foil):
            f1 = foil[(k + 1) % len(foil)]
            region = top if k < half else low
            rubber = boot and max(f0[0], f1[0]) < 0.09 and n < len(stations) - 2
            b.face([point(a, f0), point(a, f1), point(c, f1), point(c, f0)],
                   [BLACK if rubber else jet.place(region, (st[0] - first) / (last - first), f[0]) for st, f in ((a, f0), (a, f1), (c, f1), (c, f0))])
    for st in (stations[0], stations[-1]) if upright and x else (stations[-1],):
        b.face([point(st, f) for f in foil], [jet.place(top, 0.0 if st is stations[0] else 1.0, f[0]) for f in foil])
    return b.finish(name)


def fairing(level):
    """Fillets of the wing roots and the shallow belly between them; it wears a plain piece of the belly's texture."""
    half = [(0.0, -1.0), (0.52, -0.90), (0.88, -0.52), (1.0, 0.0), (0.86, 0.035)] if level == 0 else [(0.0, -1.0), (0.70, -0.80), (1.0, 0.0), (0.86, 0.035)]
    outline = [(-x, z) for x, z in half[:0:-1]] + half
    rows = [(-0.38, 0.098, 0.066), (-0.27, 0.133, 0.086), (-0.12, 0.139, 0.092), (0.12, 0.139, 0.092), (0.27, 0.131, 0.085), (0.42, 0.084, 0.040)]
    rows = rows if level == 0 else [rows[i] for i in (0, 2, 3, 5)]
    b = jet.Builder()
    for (y0, w0, d0), (y1, w1, d1) in zip(rows, rows[1:]):
        fore, aft = ([(x * w, y, -0.045 + (z if z > 0 else z * d)) for x, z in outline] for y, w, d in ((y0, w0, d0), (y1, w1, d1)))
        for k in range(len(outline) - 1):
            points = [fore[k], aft[k], aft[k + 1], fore[k + 1]]
            b.face(points, [jet.hull_place(0.30 + 0.09 * y, 0.02 + 0.44 * (z + 0.137) / 0.137, False) for _, y, z in points])
    return b.finish("fairing%d" % level, closed=False)


def scoop(b, x, y, z, way, rows):
    """Air intake on (way 1) or under (-1) a cowling. rows: distance back, half width, outer radius."""
    lines = [[(x + way * dx, y + back, z + way * r) for dx, r in ((half, 0.043), (half, out - 0.004), (half * 0.6, out), (-half * 0.6, out), (-half, out - 0.004), (-half, 0.043))]
             for back, half, out in rows]
    for fore, aft in zip(lines, lines[1:]):
        loft(b, fore, aft, jet.place(jet.R_PYLON, 0.45, 0.4), shut=False)
    b.face(lines[0], [BLACK] * 6)


def engine(level, x, y, z, turn, body):
    """Radial engine in its cowling with flaps, collectors and scoops, the nacelle behind it and the propeller."""
    sides = (12, 8, 6)[level]
    b = jet.Builder()
    around = lambda back, radius, n=sides: ring(x, y + back, z, radius, n)
    skin = lambda s0, s1: lambda end, t: jet.place(jet.R_POD, s1 if end else s0, t)
    if level:
        tail = body[-1][0]
        rows = [(0.0, 0.043, 0.0), (0.024, 0.0525, 0.075), (0.105, 0.055, 0.195), (0.125, 0.0465, 0.22), (body[2][0], body[2][1], 0.36), (tail, 0.0, 0.5)]
        rows = rows if level == 1 else [rows[i] for i in (0, 2, 4, 5)]
        for (o0, r0, s0), (o1, r1, s1) in zip(rows, rows[1:]):
            loft(b, around(o0, r0), around(o1, r1), skin(s0, s1))
        jet.disc(b, x, y, z, 0.043, sides, jet.R_DARK)
    else:
        for (o0, r0, s0), (o1, r1, s1) in zip(COWL, COWL[1:]):
            loft(b, around(o0, r0), around(o1, r1), skin(s0, s1))
        loft(b, around(0.020, 0.039), around(0.0, 0.0415), BLACK)
        jet.disc(b, x, y + 0.020, z, 0.039, sides, jet.R_DARK)
        loft(b, around(0.085, 0.0528), around(0.112, 0.046), BLACK)
        hinge, tips = around(0.085, 0.0530), around(0.113, 0.0585)
        for k in range(sides):  # cowl flaps, standing a little open
            i = (k + 1) % sides
            p, q = Vector(tips[k]), Vector(tips[i])
            b.face([hinge[k], tuple(p.lerp(q, 0.09)), tuple(p.lerp(q, 0.91)), hinge[i]],
                   [jet.place(jet.R_POD, s, t) for s, t in ((0.21, 0.2), (0.33, 0.2), (0.33, 0.27), (0.21, 0.27))])
        last = body[-1][0]
        for (o0, r0), (o1, r1) in zip(body, body[1:]):
            loft(b, around(o0, r0, 10), around(o1, r1, 10), skin(*(0.21 + 0.29 * (o - 0.112) / (last - 0.112) for o in (o0, o1))))
        for side in (-1, 1):  # exhaust collectors
            px, pz = x + side * 0.0475, z + 0.016
            fore, aft = ring(px, y + 0.095, pz, 0.0085, 5), ring(px + side * 0.005, y + 0.178, pz, 0.0085, 5)
            loft(b, fore, aft, HOT)
            b.face(aft[::-1], [BLACK] * 5)
        scoop(b, x, y, z, 1, ((0.020, 0.0100, 0.0625), (0.100, 0.0110, 0.0675), (0.215, 0.0050, 0.0450)))
        scoop(b, x, y, z, -1, ((0.012, 0.0170, 0.0650), (0.100, 0.0190, 0.0710), (0.200, 0.0060, 0.0450)))
    if level < 2:
        hub = [(-0.042, 0.0), (-0.032, 0.0095), (-0.006, 0.0145), (0.020, 0.0145)] if level == 0 else [(-0.040, 0.0), (0.0, 0.014)]
        rows = [ring(x, y + back, z, radius, 7 if level == 0 else 5) for back, radius in hub]
        for fore, aft in zip(rows, rows[1:]):
            loft(b, fore, aft, METAL)
        stations = BLADE if level == 0 else [BLADE[0], BLADE[2]]
        for k in range(4):
            a = math.pi / 2 * k + turn
            out, across = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))

            def spot(st, way, back):
                pitch = math.radians(st[2])
                return tuple(Vector((x, y - 0.018 + back, z)) + st[0] * out + way * st[1] * (math.cos(pitch) * across + Vector((0, math.sin(pitch), 0))))
            for n, (c, d) in enumerate(zip(stations, stations[1:])):
                for back, colour in ((0.0, METAL), (0.0025, BLACK)):
                    points = [spot(c, -1, back), spot(d, -1, back), spot(d, 1, back), spot(c, 1, back)]
                    b.face(points[::-1] if back else points, [TIP if n == 2 else colour] * 4)
    return b.finish("engine%d" % level, closed=False)


def fittings():
    """Aerials, astrodome, lamps and probes."""
    b = jet.Builder()
    for side in (-1, 1):
        lamp(b, side * 1.306, -0.088, 0.034, 0.010, 0.022, "red" if side > 0 else "green")
        rod(b, (side * 0.045, -1.055, edge_of(-1.055, -1) + 0.012), (side * 0.046, -1.062, edge_of(-1.055, -1) - 0.008), 0.005, METAL)  # pitot heads
        rod(b, (side * 0.046, -1.052, edge_of(-1.055, -1) - 0.008), (side * 0.046, -1.100, edge_of(-1.055, -1) - 0.008), 0.004, METAL, 4, 0.002)
    lamp(b, 0, 1.166, 0.067, 0.008, 0.014, "white")
    for y, way in ((0.10, 1), (-0.45, -1)):
        lamp(b, 0, y, edge_of(y, way) + way * 0.002, 0.011, 0.016, "beacon", 0.012)
    y = -0.80  # astrodome
    level = lambda radius, high: [(radius * math.cos(math.pi * k / 4), y + radius * math.sin(math.pi * k / 4), edge_of(y, 1) + high) for k in range(8)]
    rows = [level(0.026, -0.006), level(0.025, 0.004), level(0.020, 0.013), level(0.010, 0.019)]
    for low, high, uv in zip(rows, rows[1:], (METAL, GLASS, GLASS)):
        for k in range(8):
            i = (k + 1) % 8
            b.face([low[k], low[i], high[i], high[k]], [uv] * 4)
    b.face(rows[-1], [GLASS] * 8)
    # Housing of the direction finder's loop: a drop on the spine
    drop = [[(wide * math.cos(math.pi * k / 4), y, edge_of(y, 1) - 0.004 + high * math.sin(math.pi * k / 4)) for k in range(5)]
            for y, wide, high in ((-0.62, 0.001, 0.001), (-0.595, 0.015, 0.021), (-0.565, 0.018, 0.025), (-0.49, 0.001, 0.001))]
    for fore, aft in zip(drop, drop[1:]):
        loft(b, fore, aft, jet.swatch("upper"), shut=False)
    masts = []
    for y, high, way in ((-0.69, 0.052, 1), (0.30, 0.030, 1), (-0.70, 0.030, -1), (0.55, 0.026, -1)):
        z = edge_of(y, way)
        foot, top = ([(0, y + a), (0.0045, y + (a + c) / 2), (0, y + c), (-0.0045, y + (a + c) / 2)] for a, c in ((-0.014, 0.014), (0.004, 0.017)))
        for k in range(4):
            i = (k + 1) % 4
            b.face([(*p, h) for p, h in ((foot[k], z - way * 0.004), (foot[i], z - way * 0.004), (top[i], z + way * high), (top[k], z + way * high))][::way], [METAL] * 4)
        b.face([(*p, z + way * high) for p in top[::way]], [METAL] * 4)
        masts.append((0, y + 0.010, z + way * high - 0.003))
    rod(b, masts[0], (0, 0.925, 0.385), 0.0030, BLACK)  # wire aerial to the fin
    return b.finish("fittings", sharp=55, closed=False)


def ridge():
    """Dorsal fin: rises from the back into the leading edge of the middle fin."""
    rows = [(0.60, 0.0, -0.003), (0.75, 0.009, 0.014), (0.87, 0.015, 0.075)]  # y, half width, height
    b = jet.Builder()
    for (y0, w0, h0), (y1, w1, h1) in zip(rows, rows[1:]):
        for side in (-1, 1):
            z0, z1 = edge_of(y0, 1), edge_of(y1, 1)
            points = [(side * w0, y0, z0 - 0.008), (side * w1, y1, z1 - 0.008), (0, y1, z1 + h1), (0, y0, z0 + h0)][:4 if w0 else 3]
            b.face(points[::side], [jet.place(jet.R_FIN, 0.05 + 0.5 * max(p[2] - 0.10, 0), 0.15) for p in points[::side]])
    return b.finish("ridge", closed=False)


def build(level):
    """All parts of one level of detail."""
    fine, plain = ((jet.FOIL_FINE, jet.FOIL), (jet.FOIL, jet.FOIL_FAR), (jet.FOIL_FAR, jet.FOIL_FAR))[level]
    pick = lambda table, *few: [table[i] for i in few] if level else table
    boot = level < 2
    parts = [fuselage(level), wing("fin%d" % level, pick(FIN, 0, 2, 4), plain, jet.R_FIN, jet.R_FIN, upright=True, boot=boot)]
    for side in (-1, 1):
        parts.append(wing("wing%d_%d" % (level, side), pick(WING, *((0, 1, 3, 5) if level == 1 else (0, 3, 5))), fine, jet.R_WING_TOP, jet.R_WING_LOW, side, boot=boot))
        parts.append(wing("tail%d_%d" % (level, side), pick(TAIL, *((0, 2, 3) if level == 1 else (0, 3))), plain, jet.R_TAIL, jet.R_TAIL, side, boot=boot))
        parts.append(wing("side%d_%d" % (level, side), pick(SIDE_FIN, *((0, 2, 3, 5) if level == 1 else (0, 2, 4, 5))), jet.FOIL_FAR, jet.R_FIN, jet.R_FIN,
                          upright=True, x=side * 0.40, boot=False))
        for out, *rest in ENGINES:
            parts.append(engine(level, side * out, *rest))
    if level < 2:
        parts.append(fairing(level))
    if level == 0:
        parts += [ridge(), fittings()]
    return parts
