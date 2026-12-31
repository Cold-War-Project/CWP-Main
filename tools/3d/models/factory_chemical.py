"""The model factory_chemical, built by tools/3d/factories.py, which also paints its texture."""
from models.factory_heavy import *

FLARE = (0.80, 0.80, 1.13)  # x, y, mouth of the flare stack; the flame stands above it
RACK = (-0.585, 0.895, -0.10, 0.08)  # x0, x1, y0, y1
LOW, HIGH = 0.165, 0.245  # decks of the pipe rack
OVER = 0.213  # branches cross between the two decks
FRAME = (-0.365, 0.270, -0.100, 0.600)
DECKS = (0.170, 0.320, 0.470)
BUND = (-0.030, 0.165, 0.910, 0.655)
YELLOW = ("pipe", 0.03, 0.012, (0.3, 0.6))
WHITE, BRIGHT = (0.2, 0.6), (0.6, 0.9)  # plain rows of the strips tank and column


# ---------------------------------------------------------------- pieces

def vessel(p, a, b, r, strip="tank", sides=8, bulge=0.5, round_=True):
    """Lying drum from a to b with domed ends; the strip hangs down on both sides from its top. 8 * sides triangles,
    4 * sides without round_."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    side, up = np.cross(d, (0, 0, 1.0)), np.array((0, 0, 1.0))
    ring = [side * math.sin(2 * math.pi * k / sides) + up * math.cos(2 * math.pi * k / sides) for k in range(sides + 1)]
    fold = [0.03 + 0.94 * (1 - abs(1 - 2 * k / sides)) for k in range(sides + 1)]
    dense = p.sheet.strips[strip][1] / p.sheet.size / (math.pi * r)
    s0, uv = a[0] * 1.3 + a[1], p.sheet.uv
    s1 = s0 + np.linalg.norm(b - a) * dense
    ends = [(1, 0), (0.74, bulge * 0.68), (0, bulge)] if round_ else [(1, 0), (0, bulge)]
    for k in range(sides):
        u, v, t0, t1 = ring[k], ring[k + 1], fold[k], fold[k + 1]
        p.face([a + v * r, b + v * r, b + u * r, a + u * r], [uv(strip, s, t) for s, t in ((s0, t1), (s1, t1), (s1, t0), (s0, t0))])
        for q, way, s in ((b, 1, s1), (a, -1, s0)):
            for (r0, h0), (r1, h1) in zip(ends, ends[1:]):
                c, e = q + d * h0 * r * way, q + d * h1 * r * way
                w0, w1 = s + h0 * r * dense * way, s + h1 * r * dense * way
                points = [c + u * r0 * r, c + v * r0 * r, e + v * r1 * r, e + u * r1 * r]
                spots = [uv(strip, w0, t0), uv(strip, w0, t1), uv(strip, w1, 0.5 + (t1 - 0.5) * r1), uv(strip, w1, 0.5 + (t0 - 0.5) * r1)]
                if r1 == 0:
                    points, spots = points[:3], spots[:3]
                p.face(points[::way], spots[::way])


def rail(p, a, b, posts=2, high=0.030):
    """Handrail from a to b, points on the floor. 6 triangles and 4 a post."""
    a, b = np.array(a, float), np.array(b, float)
    up = np.array((0, 0, high))
    d = (b - a) / math.hypot(*(b - a)[:2]) * 0.0035
    out = np.array((d[1], -d[0], 0)) * 0.5
    line(p, a + up, b + up, 0.007)
    for k in range(posts):
        q = a + (b - a) * (0.5 if posts == 1 else 0.02 + 0.96 * k / (posts - 1))
        for s in (1, -1):
            skinned(p, [q - d * s + out * s, q + d * s + out * s, q + d * s + out * s + up, q - d * s + out * s + up], YELLOW)


def floor(p, x0, y0, x1, y1, z, rails="", posts=2, thick=0.012):
    """Steel deck with rails along the sides f, r, b, l."""
    crate(p, x0, y0, x1, y1, z - thick, z, "steel", "steel", under="steel")
    d = 0.004
    o = [(x0 + d, y0 + d, z), (x1 - d, y0 + d, z), (x1 - d, y1 - d, z), (x0 + d, y1 - d, z)]
    for i, key in enumerate("frbl"):
        if key in rails and p.level == 0:
            rail(p, o[i], o[(i + 1) % 4], posts)


def winding(p, x, y, a0, a1, path, n, wide=0.026, posts=1, high=0.032):
    """Railed walk round something round, from angle a0 to a1 (degrees, a0 < a1); path(f) gives its inner radius and height at
    fraction f, so it may climb. Only seen from above. 6 * n triangles and 4 for each post."""
    def spot(f, out, up):
        r, z = path(f)
        a = math.radians(a0 + (a1 - a0) * f)
        return x + (r + out) * math.cos(a), y + (r + out) * math.sin(a), z + up

    for k in range(n):
        f, g = k / n, (k + 1) / n
        skinned(p, [spot(f, 0, 0), spot(f, wide, 0), spot(g, wide, 0), spot(g, 0, 0)], ("steel", 0.04, 0.1 + 0.05 * k, (0.2, 0.7)))
        for i, (u, v) in enumerate(((f, g), (g, f))):
            w = wide - 0.004 * i
            skinned(p, [spot(u, w, high - 0.008), spot(v, w, high - 0.008), spot(v, w, high), spot(u, w, high)], YELLOW)
    e = 0.0035 / (math.radians(a1 - a0) * (path(0.5)[0] + wide))
    for k in sorted({*range(0, n, posts), n}):
        f = min(max(k / n, e), 1 - e)
        for i, s in enumerate((-e, e)):
            w = wide - 0.001 - 0.003 * i
            skinned(p, [spot(f + s, w, 0), spot(f - s, w, 0), spot(f - s, w, high), spot(f + s, w, high)], YELLOW)


def gallery(p, x, y, r, z, a0=-60, a1=120, wide=0.030):
    """Platform on the side of a column; a plain ring at level 1."""
    if p.level == 0:
        winding(p, x, y, a0, a1, lambda f: (r - 0.003, z), max(3, round((a1 - a0) / 45)), wide, 2)
    elif p.level == 1:
        lathe(p, x, y, [(r - 0.004, z - 0.012), (r + wide - 0.004, z - 0.002), (r - 0.004, z + 0.010)], 6, "steel", 0.3)


def round_top(p, x, y, z, r, n, strip="machines"):
    """Disc: a fan seen from above, or plain steel."""
    ring = [2 * math.pi * k / n for k in range(n)]
    p.face([(x + r * math.cos(a), y + r * math.sin(a), z) for a in ring], [p.sheet.uv(strip, (24 + 19 * math.cos(a)) / 1024, 0.5 + 0.36 * math.sin(a)) for a in ring])


def main_pipe(p, points, r, sides, strip):
    """pipe() with plain rows of the pale strips and few flanges on the others."""
    if strip in ("pipe", "rust"):
        duct(p, points, r, sides, strip, 0.3)
    else:
        pipe(p, points, r, sides, strip, BRIGHT if strip == "column" else WHITE)


# ---------------------------------------------------------------- distillation

def column(p, x, y, profile, skirt, galleries=(), pipe_to=None, side=-90, ladders=90, r_pipe=0.013, first=0):
    """Column through (radius, height) pairs with a domed head. galleries: (height, first, last angle); pipe_to: overhead line
    from the head down its side to this height and on through more points; first: where the ladder begins."""
    L, n = p.level, (9, 7, 5)[p.level]
    foot, (r, z) = profile[0][0], profile[-1]
    if L == 0:
        lathe(p, x, y, [(foot * 1.25, -0.03), (foot, skirt)], n, "concrete", 0.5)
        profile = [(foot, skirt), *profile[1:]]
    else:
        profile = [(foot, DEEP), *profile[1:]]
    if L == 2:
        profile = [(max(q for q, _ in profile), DEEP), (r, z)]
    for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
        rows = max(1, round((z1 - z0) / (0.23, 0.32, 9)[L]))
        for k in range(rows):
            f, g = k / rows, (k + 1) / rows
            lathe(p, x, y, [(r0 + (r1 - r0) * f, z0 + (z1 - z0) * f), (r0 + (r1 - r0) * g, z0 + (z1 - z0) * g)], n, "column", 0.5, 0.13 * k + x)
    lathe(p, x, y, [(r, z), (r * 0.72, z + r * 0.48), (0, z + r * 0.65)][::1 if L == 0 else 2], n, "tank", 0.5, x)

    def radius(h):
        return next((r0 + (r1 - r0) * (h - z0) / (z1 - z0) for (r0, z0), (r1, z1) in zip(profile, profile[1:]) if z0 <= h <= z1), r)

    for h, a0, a1 in galleries if L == 0 else galleries[-1:]:
        gallery(p, x, y, radius(h), h, a0, a1)
    if pipe_to and L < 2:
        c, s, out = math.cos(math.radians(side)), math.sin(math.radians(side)), max(q for q, _ in profile) + r_pipe + 0.006
        top, (low, *way) = z + r * 0.65 - r_pipe * 0.8, pipe_to
        pipe(p, [(x, y, top), (x + c * out, y + s * out, top), (x + c * out, y + s * out, low), *way][:None if L == 0 else 3], r_pipe, (4, 3)[L], "tank", WHITE)
    if L == 0 and galleries:
        c, s = math.cos(math.radians(ladders)), math.sin(math.radians(ladders))
        a, b = (radius(h) + 0.012 for h in (skirt + 0.01, galleries[-1][0]))
        a = max(a, foot + 0.018)
        ladder(p, (x + c * a, y + s * a, first), (x + c * b, y + s * b, galleries[-1][0] + 0.03), ladders, 0.020, 0.13)


def columns(p):
    """Crude and vacuum columns, and two stabilisers on one slab."""
    if p.level < 2:
        crate(p, -0.885, 0.250, -0.400, 0.635, DEEP, 0.025, "concrete", "concrete")
    column(p, -0.790, 0.500, [(0.066, 0), (0.066, 0.640), (0.050, 0.690), (0.050, 0.985)], 0.090,
           ((0.300, 20, 190), (0.600, 20, 190), (0.920, -50, 130)), (0.150, (-0.790, 0.180, 0.150), (-0.790, 0.180, 0.0)))
    column(p, -0.605, 0.500, [(0.054, 0), (0.054, 0.260), (0.088, 0.320), (0.088, 0.590), (0.054, 0.650), (0.054, 0.745)], 0.110,
           ((0.400, -10, 125), (0.690, 20, 200)), (0.0,), r_pipe=0.017, first=0.02)
    column(p, -0.455, 0.560, [(0.040, 0), (0.040, 0.880)], 0.080, ((0.830, -30, 150),), (0.500, (-0.340, 0.488, 0.500)), side=-50, first=0.02)
    column(p, -0.455, 0.335, [(0.048, 0), (0.048, 0.560)], 0.070, ((0.500, -40, 140),), (OVER, (-0.455, 0.040, LOW + 0.02)))


def heater(p):
    """Box furnace over its burners, the sloping breeching and one stack."""
    L, x0, y0, x1, y1, z0, z1 = p.level, -0.875, -0.115, -0.630, 0.105, 0.045, 0.230
    a, b, c, d, z2 = -0.800, -0.060, -0.705, 0.050, 0.285
    x, y = (a + c) / 2, (b + d) / 2
    crate(p, x0, y0, x1, y1, z0 if L < 2 else DEEP, z1, "furnace")
    low, up = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(a, b), (c, b), (c, d), (a, d)]
    for k in range(4):
        n = (k + 1) % 4
        skinned(p, [(*low[k], z1), (*low[n], z1), (*up[n], z2), (*up[k], z2)], ("steel", 0.2, 0.2 * k))
    if L == 2:
        return lathe(p, x, y, [(0.078, z2 - 0.002), (0.044, 0.400), (0.044, 0.690)], 4, "steel", 0.3, turn=math.pi / 4, cap="coal")
    crate(p, a, b, c, d, z2, 0.345, "furnace", "steel")
    lathe(p, x, y, ([(0.052, 0.345), (0.034, 0.395), (0.034, 0.690)], [(0.036, 0.345), (0.036, 0.690)])[L], (8, 7)[L], "steel", 0.3, cap="coal")
    crate(p, x0 + 0.02, y0 + 0.02, x1 - 0.02, y1 - 0.02, DEEP, z0, ("glow", 0.2, 0.1, (0.3, 0.9)))
    if L:
        return
    lathe(p, x, y, [(0.041, 0.660), (0.041, 0.692)], 8, "column", 0.2, cap="coal")
    gallery(p, x, y, 0.034, 0.530, 30, 170, 0.026)
    for k in range(4):  # buckstays that run down as legs
        q = x0 + 0.012 + k * (x1 - x0 - 0.024) / 3
        for s, v in ((-1, y0), (1, y1))[:1 + (k == 3)]:
            crate(p, q - 0.008, min(v, v + s * 0.014), q + 0.008, max(v, v + s * 0.014), -0.03, z1 + 0.004, POST, skip="b" if s < 0 else "f")
    for k in range(3):  # peep doors, two of them open
        q = x0 + 0.049 + k * (x1 - x0 - 0.024) / 3
        upright(p, (q - 0.012, y0 - 0.004), (q + 0.012, y0 - 0.004), 0.090, 0.118, ("glow", 0.03, 0.2, (0.5, 1)) if k != 1 else ("rust", 0.02, 0.1))
    # Transfer line to the crude column, feed from the rack.
    pipe(p, ((-0.840, y1 - 0.01, 0.185), (-0.840, 0.330, 0.185), (-0.840, 0.420, 0.300), (-0.815, 0.470, 0.300)), 0.017, 5, "column", BRIGHT)
    duct(p, ((c - 0.01, y, 0.315), (-0.600, y, 0.315), (-0.600, y, LOW - 0.01)), 0.012, 4, "rust")


def process_frame(p):
    """Steel frame with drums, exchangers and pumps on its decks."""
    L, (x0, y0, x1, y1) = p.level, FRAME
    if L == 2:
        crate(p, x0, y0, x1, y1, DECKS[2] - 0.02, DECKS[2], "steel", "steel")
        return crate(p, x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05, DEEP, 0.60, "column", "tank")
    crate(p, x0 - 0.015, y0 - 0.015, x1 + 0.015, y1 + 0.015, DEEP, 0.020, "concrete", "concrete")
    m, top = (y0 + y1) / 2, DECKS[-1] + 0.110
    for x in (x0, x1):
        for y in (y0, m, y1)[::1 + L]:
            crate(p, x - 0.008, y - 0.008, x + 0.008, y + 0.008, 0.01, top if y > 0.4 else DECKS[-1] - 0.01, POST)
    for z, rails in zip(DECKS, ("f", "f", "fr")):
        floor(p, x0 - 0.012, y0 - 0.012, x1 + 0.012, y1 + 0.012, z, rails)
    if L == 0:
        for y in (m, y1):
            beam(p, (x0 - 0.02, y, top), (x1 + 0.02, y, top), 0.016, 0.014, "pipe", "steel", None, "steel")
        zs = (0.02,) + DECKS
        for i, (a, b) in enumerate(zip(zs, zs[1:])):
            u, v = (y0, m) if i % 2 else (m, y1)
            if i:
                rod(p, (x0, u, a), (x0, v, b - 0.01), 0.010)
            rod(p, (x0 if i % 2 else x1, y1, a), (x1 if i % 2 else x0, y1, b - 0.01), 0.010)
            q, w = (y0 + 0.03, y0 + 0.20) if i % 2 == 0 else (y0 + 0.23, y0 + 0.06)
            stairs(p, (x1 + 0.028, q, a - 0.005), (x1 + 0.028, w, b - 0.005))
    for x, z, r, s, strip in ((-0.300, DECKS[0], 0.030, 0.0, "rust"), (-0.300, DECKS[1], 0.036, 0.03, "tank"), (-0.280, DECKS[2], 0.046, 0.02, "column"))[::1 + L]:
        vessel(p, (x, y0 + 0.035 + s, z + r - 0.003), (x, y1 - 0.055 - s, z + r - 0.003), r, strip, (8, 5)[L], 0.5, L == 0 and r > 0.04)
    for x, y, a, b, r in ((-0.155, 0.345, DECKS[1], 0.600, 0.032), (-0.155, 0.500, DECKS[2], 0.605, 0.038)):
        lathe(p, x, y, [(r, a), (r, b), (0, b + r * 0.6)], (8, 5)[L], "tank", 0.5, x + y)
    if L:
        return
    pipe(p, ((-0.155, 0.345, 0.61), (-0.155, 0.345, 0.645), (-0.280, 0.420, 0.645), (-0.280, 0.420, DECKS[2] + 0.08)), 0.009, 4, "tank", WHITE)
    pipe(p, ((-0.300, y0 + 0.05, 0.352), (-0.300, y0 - 0.030, 0.352), (-0.300, y0 - 0.030, OVER), (-0.300, 0.012, OVER), (-0.300, 0.012, LOW + 0.02)), 0.010, 4, "column", BRIGHT)
    for x in (-0.315, -0.225):  # pumps
        crate(p, x - 0.012, y0 - 0.002, x + 0.012, y0 + 0.060, 0.020, 0.050, ("doors", 0.03, 0.70), "pipe")


# ---------------------------------------------------------------- pipes

def rack(p):
    """Two decks of pipes along the whole plant, air coolers on its left part, branches to everything."""
    L, (x0, x1, y0, y1) = p.level, RACK
    f0, f1 = -0.590, -0.050
    if L == 2:
        crate(p, x0, y0, x1, y1, LOW - 0.02, HIGH + 0.03, ("rack", 1, 0), skip="l", r=("rack", 1 / 8, 0))
        p.quad([(x0, y0, HIGH + 0.03), (x1, y0, HIGH + 0.03), (x1, y1, HIGH + 0.03), (x0, y1, HIGH + 0.03)], "rack", 1)
        for x in (0.1, 0.86):
            crate(p, x - 0.012, y0 + 0.01, x + 0.012, y1 - 0.01, DEEP, LOW - 0.02, "steel")
        return crate(p, f0, y0, f1, y1, HIGH + 0.035, HIGH + 0.075, ("steel", 0.5, 0), ("machines", 4 / 16, 0))
    count = (5, 4)[L]
    for k in range(count):
        x = x0 + 0.035 + k * (x1 - x0 - 0.110) / (count - 1)
        for y in (y0, y1):
            crate(p, x - 0.008, y - 0.008, x + 0.008, y + 0.008, -0.03, HIGH, POST)
        for z in (LOW, HIGH)[L:]:
            beam(p, (x, y0 - 0.008, z - 0.014), (x, y1 + 0.008, z - 0.014), 0.014, 0.014, "steel")
    # y, radius, strip, bends at the left and the right end
    for y, r, strip, left, right in ((-0.075, 0.013, "pipe", -0.575, 0.885), (-0.032, 0.016, "tank", -0.568, 0.865), (0.012, 0.013, "rust", -0.575, 0.885), (0.055, 0.016, "column", -0.568, 0.850)):
        z = LOW + r
        ends = [(left, y, z), (right, y, z)]
        main_pipe(p, [(left, y, -0.02), *ends, (right, y, -0.02)] if L == 0 else ends, r, 4 if L == 0 else 3, strip)
    for y, r, strip, b in ((-0.060, 0.019, "column", 0.840), (-0.005, 0.013, "pipe", 0.870), (0.048, 0.015, "tank", 0.840)):
        z, out = HIGH + r, y + (0.05 if y > 0 else -0.06)
        line = [(f1 - 0.01, y, z), (b, y, z), (b, out, z), (b, out, -0.02)] if strip != "pipe" else [(f1 - 0.01, y, z), (b, y, z), (b, y, LOW + 0.02)]
        main_pipe(p, line if L == 0 else line[:2], r, (7, 4)[L] if strip == "column" else (5, 3)[L], strip)
    # Air coolers.
    z, n = HIGH - 0.001, (3, 1)[L]
    step = (f1 - f0) / n
    for k in range(n):
        a = f0 + k * step
        crate(p, a, y0 - 0.012, a + step - 0.008, y1 + 0.012, z, z + 0.036, ("louvre", 0.15 * (1 + 3 * L), 0.005), ("machines", 4 / 16, 0) if L else "steel", under="steel" if L == 0 else None)
        for y in (-0.057, 0.037) if L == 0 else ():
            c, r = a + step / 2 - 0.004, 0.044
            lathe(p, c, y, [(r, z + 0.036), (r * 0.94, z + 0.056)], 7, "tank", 0.2, 0.1)
            round_top(p, c, y, z + 0.0555, r * 0.94, 7)
    if L:
        return
    rail(p, (f0, y0 - 0.008, z + 0.036), (f1, y0 - 0.008, z + 0.036), 4)
    # Branches: from the lower deck up, across, down, on.
    for x, y, r, strip, way in (
            (0.205, 0.055, 0.013, "column", ((0.205, 0.205, OVER), (0.205, 0.205, 0.045), (0.205, 0.260, 0.045))),
            (0.640, 0.012, 0.013, "rust", ((0.640, 0.205, OVER), (0.640, 0.205, 0.045), (0.640, 0.255, 0.045))),
            (0.335, -0.075, 0.012, "tank", ((0.335, -0.150, OVER), (0.335, -0.150, 0.045), (0.335, -0.335, 0.090))),
            (0.665, -0.075, 0.012, "tank", ((0.665, -0.150, OVER), (0.665, -0.150, 0.045), (0.665, -0.335, 0.090))),
            (0.165, -0.032, 0.013, "rust", ((0.165, -0.595, OVER), (0.165, -0.595, 0.120)))):
        main_pipe(p, ((x, y, OVER - 0.001), *way), r, 4, strip)


# ---------------------------------------------------------------- tanks

def basin(p, x0, y0, x1, y1, high):
    """Concrete floor inside a wall."""
    crate(p, x0, y0, x1, y1, DEEP, 0.006, "concrete")
    parapet(p, x0, y0, x1, y1, 0.006, high - 0.006, 0.014, "concrete", "concrete")


def tank_farm(p):
    """A floating roof and a cone roof tank with stairs winding round them in a bund; four small tanks behind."""
    L, (x0, y0, x1, y1), n = p.level, BUND, (14, 9, 7)[p.level]
    foot = 0.0 if L == 0 else 0.03 if L == 1 else DEEP
    if L < 2:
        basin(p, x0, y0, x1, y1, 0.064)
    if L == 0:
        crate(p, 0.418, y0 + 0.014, 0.430, y1 - 0.014, 0.0, 0.063, "concrete", "concrete", "fb")
    x, y, r, h, roof = 0.200, 0.420, 0.172, 0.215, 0.165  # floating roof
    lathe(p, x, y, [(r, foot), (r, h)], n, "tank", 1)
    if L == 0:
        lathe(p, x, y, [(r, h), (r - 0.009, h), (r - 0.009, roof)], n, "rust", 1, rows=(0.1, 0.6))
        lathe(p, x, y, [(r - 0.009, roof), (0, roof - 0.004)], n, "tank", 1, 0.3)
        winding(p, x, y, 200, 330, lambda f: (r + 0.001, 0.010 + (h - 0.010) * f), 6, 0.024, 2)
        beam(p, (x + 0.140, y - 0.055, h), (x - 0.030, y + 0.010, roof + 0.002), 0.020, 0.006, YELLOW, "steel")  # rolling ladder
    else:
        lathe(p, x, y, [(r, h), (0, h - 0.020)], n, "tank", 1, 0.3)
    x, r, h = 0.665, 0.182, 0.225  # cone roof
    lathe(p, x, y, [(r, foot), (r, h)], n, "tank", 1, 0.4)
    lathe(p, x, y, [(r + 0.004, h - 0.002), (0, h + 0.048)], n, "tank", 1, 0.1)
    if L == 0:
        winding(p, x, y, 20, 150, lambda f: (r + 0.001, 0.010 + (h - 0.006) * f), 6, 0.024, 2)
        rail(p, (x - r * 0.80, y + r * 0.46, h + 0.001), (x - 0.03, y + 0.017, h + 0.040), 2, 0.024)
        lathe(p, x, y, [(0.018, h + 0.040), (0.018, h + 0.064), (0, h + 0.072)], 6, "steel", 0.1)
    # Small tanks in a bund of their own, a gangway from roof to roof.
    a, b, c, d = -0.030, 0.695, 0.520, 0.865
    if L < 2:
        basin(p, a, b, c, d, 0.064)
    m = (b + d) / 2 + 0.005
    for k in range(4 if L < 2 else 2):
        strip, r, h = (("column", 0.055, 0.205), ("tank", 0.060, 0.190))[k % 2]
        x = a + 0.072 + k * (0.135 if L < 2 else 0.270)
        n = (8, 5, 4)[L]
        lathe(p, x, m, [(r, foot), (r, h)], n, strip, 0.5, x)
        lathe(p, x, m, [(r + 0.002, h), (0, h + 0.022 + 0.012 * (k % 2 == 0))], n, "tank", 0.5, x)
    if L == 0:
        y = b + 0.027
        beam(p, (a + 0.03, y, 0.203), (c - 0.03, y, 0.203), 0.028, 0.009, YELLOW, "steel", None, YELLOW)
        rail(p, (a + 0.03, y - 0.011, 0.212), (c - 0.03, y - 0.011, 0.212), 4)
        stairs(p, (c + 0.110, y, -0.005), (c - 0.030, y, 0.207), 0.024)


def spheres(p):
    """Two pressure spheres on legs; stairs wind up round the left one, a gangway joins their crowns."""
    L, y, z, r = p.level, -0.335, 0.212, 0.138
    n, rings = ((11, 5), (8, 4), (5, 4))[L]
    for x in (0.335, 0.665):
        profile = [(r * math.sin(math.pi * k / rings), z - r * math.cos(math.pi * k / rings)) for k in range(rings + 1)]
        profile[0], profile[-1] = (0, z - r), (0, z + r)
        lathe(p, x, y, profile, n, "tank", 1, x)
        if L == 2:
            crate(p, x - 0.08, y - 0.08, x + 0.08, y + 0.08, DEEP, z - 0.05, "steel")
            continue
        legs = (6, 4)[L]
        feet = [(x + r * 0.98 * math.cos(2 * math.pi * (k + 0.5) / legs), y + r * 0.98 * math.sin(2 * math.pi * (k + 0.5) / legs)) for k in range(legs)]
        for k, q in enumerate(feet):
            duct(p, ((*q, -0.03), (*q, z + 0.012)), 0.011, 3, "steel", 0.1)
            if L == 0 and k % 2:
                rod(p, (*q, 0.02), (*feet[(k + 1) % legs], 0.17), 0.009)
        if L == 0:
            lathe(p, x, y, [(0.040, z + r - 0.010), (0.040, z + r + 0.005)], 6, "pipe", 0.1, 0.02, cap="steel")
    if L:
        return
    x = 0.335
    spots = [(r + 0.012, 0.004), (r + 0.012, 0.075), (r + 0.012, 0.145), (r + 0.006, 0.212)] + [(r * math.cos(a) + 0.004, z + r * math.sin(a) + 0.004) for a in map(math.radians, (26, 50, 72))]

    def path(f):
        i = min(int(f * 6 + 1e-6), 5)
        (r0, z0), (r1, z1) = spots[i], spots[i + 1]
        return r0 + (r1 - r0) * (f * 6 - i), z0 + (z1 - z0) * (f * 6 - i)

    winding(p, x, y, 100, 350, path, 6, 0.024, 2)
    beam(p, (0.365, y, z + r - 0.004), (0.635, y, z + r - 0.004), 0.026, 0.009, YELLOW, "steel")
    rail(p, (0.365, y - 0.011, z + r + 0.005), (0.635, y - 0.011, z + r + 0.005), 3)


def bullets(p):
    """Lying pressure tanks on concrete saddles, a gangway across them."""
    L, z, r = p.level, 0.088, 0.047
    for k in range(3 if L < 2 else 2):
        y = -0.225 - 0.110 * k * (1 if L < 2 else 1.6)
        vessel(p, (-0.230, y, z), (0.085, y, z), r, "tank", (9, 5, 4)[L], 0.6, False)
        for x in (-0.170, 0.025) if L == 0 else ():
            crate(p, x - 0.012, y - 0.038, x + 0.012, y + 0.038, -0.03, z - 0.028, "concrete", skip="fb")
    if L:
        return
    x, h = -0.115, z + r
    beam(p, (x, -0.500, h - 0.002), (x, -0.190, h - 0.002), 0.026, 0.008, YELLOW, "steel", None, YELLOW)
    rail(p, (x - 0.011, -0.500, h + 0.006), (x - 0.011, -0.190, h + 0.006), 3)
    ladder(p, (x, -0.503, 0.0), (x, -0.503, h + 0.006), -90, 0.022, 0.036)


# ---------------------------------------------------------------- utilities

def cooling_towers(p):
    """Three cells of a cooling tower: water falling behind the slats, a fan in a stack on each."""
    L, x0, y0, x1, y1, z, mid = p.level, -0.880, 0.710, -0.460, 0.850, 0.145, 0.095
    if L < 2:
        crate(p, x0, y0, x1, y1, DEEP, 0.012, "concrete")
    walls = (((x0, y0), (x1, y0), -0.018), ((x1, y0), (x1, y1), 0), ((x1, y1), (x0, y1), 0.018), ((x0, y1), (x0, y0), 0))
    for a, b, lean in walls:  # long sides lean out; the ends follow them
        def spot(q, h):
            return q[0], q[1] + (0.018 if q[1] > 0.8 else -0.018) * (h - 0.012) / (z - 0.012), h
        for u, v, skin in ((0.012, mid, ("legs", 9 / 32, 0)), (mid, z, ("louvre", 0.4, 0))) if lean and L < 2 else ((0.012, z, ("clad", 2 / 8, 0)) if L < 2 else (DEEP, z, ("shell", 0.4, 0)),):
            skinned(p, [spot(a, u), spot(b, u), spot(b, v), spot(a, v)], skin)
    p.quad([(x0, y0 - 0.018, z), (x1, y0 - 0.018, z), (x1, y1 + 0.018, z), (x0, y1 + 0.018, z)], "roof", 0.4)
    w, y = (x1 - x0) / 3, (y0 + y1) / 2
    for k in range(3):
        x, r, n = x0 + w * (k + 0.5), 0.060, (8, 7, 4)[L]
        lathe(p, x, y, [(r, z), (r * 0.92, z + 0.050)], n, "shell", 0.4, 0.2 * k)
        if L == 0:
            lathe(p, x, y, [(r * 0.92, z + 0.050), (r * 0.82, z + 0.026)], n, "steel", 0.3)
        round_top(p, x, y, z + (0.027 if L == 0 else 0.0495), r * (0.825 if L == 0 else 0.92), n)
    if L:
        return
    for k in range(1, 3):  # walls between the cells
        x = x0 + w * k
        crate(p, x - 0.005, y0 - 0.022, x + 0.005, y0 + 0.004, 0.0, z + 0.006, "concrete", skip="b")
        crate(p, x - 0.005, y1 - 0.004, x + 0.005, y1 + 0.022, 0.0, z + 0.006, "concrete", skip="f")
    rail(p, (x0 + 0.01, y0 - 0.012, z), (x1 - 0.01, y0 - 0.012, z), 3)
    rail(p, (x1 - 0.01, y1 + 0.012, z), (x0 + 0.01, y1 + 0.012, z), 3)
    stairs(p, (x1 + 0.018, y1 - 0.01, -0.005), (x1 + 0.018, y0 + 0.01, z - 0.005))


def pump_house(p):
    """Brick switch house and pump house behind the frame."""
    L, x0, y0, x1, y1, h = p.level, -0.345, 0.690, -0.110, 0.850, 0.120
    crate(p, x0, y0, x1, y1, DEEP if L < 2 else -0.040, h, ("control", 3 / 8, 0))
    if L == 2:
        return p.quad([(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], "roof", 0.3)
    d = 0.006 * (L == 0)
    parapet(p, x0 - d, y0 - d, x1 + d, y1 + d, h, 0.016, 0.012)
    if L == 0:
        roof_vent(p, -0.225, 0.775, h + 0.002, 0.020, 0.036, "box", 0)
        upright(p, (x1 + 0.003, y0 + 0.045), (x1 + 0.003, y0 + 0.115), 0.0, 0.080, cell("doors", 5, 8))


def flare(p):
    """Guyed stack, lit at its tip and burning."""
    L, (x, y, top) = p.level, FLARE
    n, r, zs = (7, 5, 4)[L], (0.020, 0.022, 0.030)[L], ((-0.03, 0.40, 0.80, 1.075), (DEEP, 0.80, 1.075), (DEEP, 0.80, 1.075))[L]
    for a, b in zip(zs, zs[1:]):
        lathe(p, x, y, [(r, a), (r, b)], n, "signal" if a > 0.7 else "column", 0.2, a, (0.0, 1.0) if a > 0.7 else (0.55, 0.95))
    lathe(p, x, y, [(r, 1.075), (r * 1.5, 1.092), (r * 1.5, top)][:None if L == 0 else 2], n, "steel", 0.2, cap="glow")
    m, low = len(p.verts), top - 0.004 if L == 0 else 1.090
    lathe(p, x, y, [(r, low), (0.035, top + 0.032), (0, top + 0.092)], (6, 5, 3)[L], "flare", 0.3, rows=(0.02, 0.98))
    p.verts[m:] = [(q[0] + 0.30 * (q[2] - low), q[1] - 0.10 * (q[2] - low), q[2]) for q in p.verts[m:]]  # wind
    if L:
        return
    crate(p, x - 0.036, y - 0.036, x + 0.036, y + 0.036, DEEP, 0.030, "concrete", "concrete")
    ladder(p, (x - 0.027, y, 0.03), (x - 0.027, y, 1.060), 180, 0.020, 0.15)
    for a, b in ((0.900, 0.866), (0.895, 0.695), (0.610, 0.800)):
        crate(p, a - 0.012, b - 0.012, a + 0.012, b + 0.012, -0.03, 0.030, "concrete", "concrete", "b")
        for z in (0.55, 0.92):
            rod(p, (a, b, 0.024), (x + (a - x) * 0.12, y + (b - y) * 0.12, z), 0.0075)


def control_building(p):
    """Two storeys of brick with a glazed control room on the roof."""
    L, x0, y0, x1, y1, h = p.level, -0.860, -0.640, -0.390, -0.350, 0.230
    if L < 2:
        crate(p, x0, y0, x1, y1, DEEP, 0.020, "concrete")
        p.box(x0, y0, x1, y1, 0.020, h, "control", storeys=2)
    else:
        crate(p, x0, y0, x1, y1, -0.040, h, ("control", 3 / 8, 0))
    d = 0.012 if L == 0 else 0
    if L == 0:
        p.quad([(x0 - d, y1 + d, h), (x1 + d, y1 + d, h), (x1 + d, y0 - d, h), (x0 - d, y0 - d, h)], "concrete", 0.4)
    parapet(p, x0 - d, y0 - d, x1 + d, y1 + d, h, 0.030)
    a, b, c, e, z = -0.830, -0.590, -0.640, -0.400, h + (0.002 if L == 0 else 0.030)
    crate(p, a, b, c, e, z, z + 0.080, ("control", 2 / 8, 0, (0.0, 0.8)), "roof" if L else None)
    if L:
        return
    crate(p, a - d, b - d, c + d, e + d, z + 0.080, z + 0.094, "concrete", "roof", under="concrete")
    crate(p, -0.590, -0.560, -0.500, -0.480, z, z + 0.050, ("louvre", 0.1, 0.005), cell("machines", 1, 16))
    roof_vent(p, -0.440, -0.410, z, 0.018, 0.045, "box", 0)
    rod(p, (-0.660, -0.420, z + 0.090), (-0.660, -0.420, z + 0.250), 0.010)
    upright(p, (-0.655, y0 - 0.003), (-0.595, y0 - 0.003), 0.0, 0.080, cell("doors", 3, 8))
    crate(p, -0.670, y0 - 0.050, -0.580, y0, 0.090, 0.099, "concrete", "concrete", "b", under="concrete")
    stairs(p, (x1 + 0.016, y1 - 0.03, -0.005), (x1 + 0.016, y0 + 0.09, 0.120))
    floor(p, x1, y0 + 0.030, x1 + 0.032, y0 + 0.090, 0.125, "f", 1)
    upright(p, (x1 + 0.003, y0 + 0.035), (x1 + 0.003, y0 + 0.085), 0.125, 0.200, cell("doors", 3, 8))


# ---------------------------------------------------------------- loading

def tank_wagon(p, x, y, long=0.215, strip="tank"):
    """Railway tank wagon along x."""
    at, L, v = stand(x, y, 90, 0.006), p.level, long / 2
    vessel(p, at(0, -v + 0.020, 0.068), at(0, v - 0.020, 0.068), 0.036, strip, (7, 5)[L], 0.4, False)
    crate(p, -0.028, -v, 0.028, v, 0.022 if L == 0 else 0, 0.034, "steel", "steel", at=at)
    if L:
        return
    lathe(p, x, y, [(0.013, 0.105), (0.013, 0.120)], 5, "steel", 0.05, cap="steel")
    for w in (-v + 0.045, v - 0.045):  # bogies
        crate(p, -0.024, w - 0.030, 0.024, w + 0.030, 0.0, 0.022, dark(p), at=at)


def road_tanker(p, x, y, turn, strip):
    """Tank lorry, nose to -y before the turn."""
    at, L = stand(x, y, turn), p.level
    crate(p, -0.029, -0.100, 0.029, -0.062, 0.014 if L == 0 else 0, 0.074, cell("lorry", 4, 8), ("lorry", 0.02, 0.6, (0.1, 0.4)), at=at, f=cell("lorry", 5, 8), l=cell("lorry", 4, 8, True), b=dark(p))
    vessel(p, at(0, -0.046, 0.062), at(0, 0.092, 0.062), 0.031, strip, (7, 5)[L], 0.35, False)
    crate(p, -0.025, -0.090, 0.025, 0.098, 0.006 if L == 0 else 0, 0.034, dark(p), at=at)
    for v in (-0.080, 0.066) if L == 0 else ():
        for s in (1, -1):
            ring = [(0.015 * math.cos(math.pi * k / 3), 0.015 + 0.016 * math.sin(math.pi * k / 3)) for k in range(6)][::s]
            p.face([at(0.0305 * s, v + c, w) for c, w in ring], [p.sheet.uv("steel", 0.02 + c * 0.3, 0.45 + (w - 0.015) * 8) for c, w in ring])


def loading(p):
    """Tank wagons and road tankers on either side of a gantry with loading arms."""
    L, y = p.level, -0.655
    if L == 2:
        return crate(p, 0.015, y - 0.030, 0.675, y + 0.030, 0, 0.095, "tank", "tank")
    for k, x in enumerate((0.120, 0.345, 0.570)):
        tank_wagon(p, x, y, strip=("tank", "column", "tank")[k])
    track(p, (-0.249, y), (0.905, y), 0.086, stop=False)
    road_tanker(p, 0.280, -0.532, 90, "column")
    road_tanker(p, -0.315, -0.330, 0, "tank")
    if L:
        return crate(p, 0.030, -0.610, 0.660, -0.582, 0.120, 0.132, "steel", "steel")
    x0, x1, y0, y1, z = 0.030, 0.660, -0.612, -0.578, 0.130
    floor(p, x0, y0, x1, y1, z, "f", 5)
    for x in (x0 + 0.015, 0.345, x1 - 0.015):
        crate(p, x - 0.007, -0.602, x + 0.007, -0.588, -0.03, z - 0.012, POST)
    stairs(p, (x0 - 0.150, -0.595, -0.005), (x0, -0.595, z - 0.005))
    for x, s in ((0.120, -1), (0.345, -1), (0.570, -1)):  # arms
        a = -0.595 + 0.012 * s
        pipe(p, ((x, a, z), (x, a, z + 0.062), (x, -0.595 + 0.060 * s, z + 0.062), (x, -0.595 + 0.060 * s, 0.104)), 0.007, 3)


def yard(p):
    if p.level == 0:
        for points in (((0.908, -0.705), (0.908, 0.120)), ((-0.345, -0.705), (0.908, -0.705)), ((-0.880, 0.215), (-0.880, -0.700), (-0.440, -0.700))):
            fence(p, points, 0.040)


def build(sheet, level):
    """Refinery and chemical works: distillation, process frame, pipe rack, tank farm, spheres, cooling towers, flare, loading."""
    p = Part(sheet, level)
    for piece in (columns, heater, process_frame, rack, tank_farm, spheres, bullets, cooling_towers, pump_house, flare, control_building, loading, yard):
        piece(p)
    return p.done(), {"locator_chimney": FLARE}
