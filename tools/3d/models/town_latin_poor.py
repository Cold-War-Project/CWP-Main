"""The models town_latin_poor 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *

LOW = -0.03  # foot of every wall; settle() runs them down into the ground


# ---------------------------------------------------------------- houses that lean on one another

class Home:
    """One house of a heap. The boxes may run into each other: only walls that show are built.
    base: height of the footing it stands on; walls: one name for each storey; roof: slab, tin, rust, mixed or none;
    low: the side to which a tin roof falls; blank: sides without windows."""

    def __init__(self, x0, y0, x1, y1, base, names, roof="slab", low="f", blank="", high=STOREY, rise=0.018):
        self.box, self.base, self.names, self.roof = (x0, y0, x1, y1), base, names.split(), roof
        self.low, self.blank, self.high, self.rise = low, blank, high, rise
        self.top = base + high * len(self.names)


def hidden(homes, me, z, slack=0.001):
    """Sides of a house that stand inside its neighbours up to height z."""
    out = ""
    for side in "frbl":
        at, a, _ = facing(me.box, side)
        spots = [at(a * f, -0.001, 0) for f in (0.01, 0.25, 0.5, 0.75, 0.99)]
        if all(any(h is not me and h.top > z - slack and h.box[0] < x < h.box[2] and h.box[1] < y < h.box[3] for h in homes) for x, y, _ in spots):
            out += side
    return out


def merged(homes, pairs):
    """For the far level: each pair of neighbours becomes one house over the ground of both, as high as the mean."""
    out = [h for i, h in enumerate(homes) if not any(i in q for q in pairs)]
    for a, b in ((homes[i], homes[j]) for i, j in pairs):
        c, d = a.box, b.box
        one = Home(min(c[0], d[0]), min(c[1], d[1]), max(c[2], d[2]), max(c[3], d[3]), 0, " ".join(a.names), a.roof, a.low, a.blank)
        one.top = (a.top + b.top) / 2
        out.append(one)
    return out


def heap(p, homes, pairs=()):
    """pairs: neighbours that are one house at level 2."""
    if p.level == 2:  # far away the footing goes into slightly taller storeys
        homes = merged(homes, pairs)
        for h in homes:
            n = max(1, round(h.top / 0.090))
            h.base, h.names, h.high = 0, (h.names * n)[-n:], h.top / n
    for i, h in enumerate(homes):
        if h.base:
            skip = hidden(homes, h, h.base)
            for side in "frbl":
                if side not in skip:
                    at, a, _ = facing(h.box, side)
                    skinned(p, [at(0, 0, LOW), at(a, 0, LOW), at(a, 0, h.base), at(0, 0, h.base)], sunk(plain(p, ("stone", "grey")[i % 2], a, h.base), LOW, h.base))
        for j, name in enumerate(h.names):
            z = h.base + j * h.high
            skip = hidden(homes, h, z + h.high, 0.012 if p.level == 2 else 0.001)
            walls(p, h.box, z or LOW, z + h.high, name, 1, h.blank, skip, shift=i + j)
            if p.level == 0 and z:  # the edge of the concrete floor shows in the brickwork
                for side in "frbl":
                    if side not in skip:
                        at, a, _ = facing(h.box, side)
                        skinned(p, [at(-0.002, -0.002, z - 0.005), at(a + 0.002, -0.002, z - 0.005), at(a + 0.002, -0.002, z + 0.003), at(-0.002, -0.002, z + 0.003)], ("concrete", a * 0.8, i * 0.13, (0.1, 0.35)))
        if h.roof == "slab":
            flat_slab(p, h, i)
        elif h.roof != "none":
            sheets(p, h, i)


def flat_slab(p, h, i):
    """Bare concrete deck, one day the floor of the next storey."""
    x0, y0, x1, y1 = h.box
    skin = cover_skin(p, ("felt", "terrace")[i % 9 == 0], x1 - x0, y1 - y0, i * 0.3)
    if p.level:
        return skinned(p, [(x0, y0, h.top), (x1, y0, h.top), (x1, y1, h.top), (x0, y1, h.top)], skin)
    d = 0.006
    crate(p, x0 - d, y0 - d, x1 + d, y1 + d, h.top - 0.001, h.top + 0.007, ("concrete", 0.12, i * 0.17, (0.1, 0.35)), skin)


def sheets(p, h, i):
    """Corrugated sheets with a slight fall, loose enough to need stones on them."""
    at, a, d = facing(h.box, h.low)
    top, rise = h.top, h.rise if p.level < 2 else 0
    wall = h.names[-1]
    lip = (0.009, 0.0, 0.0)[p.level]
    drop = rise / d * lip
    if rise:
        skinned(p, [at(a, d, top), at(0, d, top), at(0, d, top + rise), at(a, d, top + rise)], plain(p, wall, a, 0.03))
        triangle_(p, [at(a, 0, top), at(a, d, top), at(a, d, top + rise)], wall)
        triangle_(p, [at(0, d, top), at(0, 0, top), at(0, d, top + rise)], wall, True)
    parts = ((0, 0.55, "tin"), (0.55, 1, "rust")) if h.roof == "mixed" and p.level < 2 else ((0, 1, "tin" if h.roof == "mixed" else h.roof),)
    for f, g, cover in parts:
        u, v = a * f - lip * (f == 0), a * g + lip * (g == 1)
        covered(p, [at(u, -lip, top - drop), at(v, -lip, top - drop), at(v, d + lip, top + rise + drop), at(u, d + lip, top + rise + drop)], cover)
    if p.level == 0:
        o = [at(-lip, -lip, top - drop - 0.001), at(a + lip, -lip, top - drop - 0.001), at(a + lip, d + lip, top + rise + drop - 0.001), at(-lip, d + lip, top + rise + drop - 0.001)]
        skinned(p, [o[1], o[0], o[3], o[2]], ("wood", 0.1, 0.2))
        for k in range(3):  # stones
            f, g = 0.16 + 0.32 * k, (0.2, 0.8, 0.35, 0.72)[(k + i) % 4]
            x, y, z = at(a * f, d * g, top + rise * g)
            lathe(p, x, y, [(0.008, z - 0.001), (0.0, z + 0.008)], 4, "concrete", 0.05, 0.1 * k, turn=k + i)


def triangle_(p, points, wall, tall_last=False):
    """Bare gable whose tall side is upright."""
    strip, repeat, s, (t0, t1) = plain(p, wall, 0.12, 0.03)
    p.face(points, [p.sheet.uv(strip, s + repeat * u, t) for u, t in ((0, t1), (1, t1), (0 if tall_last else 1, t0))])


# ---------------------------------------------------------------- things between and on the houses

def flight(p, x0, x1, y0, y1, z0, z1, steps):
    """Concrete steps that climb to +y, with solid sides."""
    n = (steps, max(2, steps // 3), 1)[p.level]
    up = (z1 - z0) / n if n > 1 else 0  # the sides reach the front edge of every step
    for a, b, way in (((x1, y0), (x1, y1), 1), ((x0, y0), (x0, y1), -1)):
        o = [(*a, LOW), (*b, LOW), (*b, z1 + up), (*a, z0 + up)]
        uv = [p.sheet.uv("concrete", 0.3 + 0.3 * u, t) for u, t in ((0, 0.9), (1, 0.9), (1, 0.1), (0, 0.6))]
        p.face(o[::way], uv[::way])
    if n == 1:
        return skinned(p, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], ("concrete", 0.05, 0.1))
    for k in range(n):
        a, b = y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * (k + 1) / n
        c, d = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
        foot = c - 0.004 if k else LOW
        skinned(p, [(x0, a, foot), (x1, a, foot), (x1, a, d), (x0, a, d)], ("concrete", 0.04, 0.1, (0.75, 0.95)))
        skinned(p, [(x0, a, d), (x1, a, d), (x1, b, d), (x0, b, d)], ("concrete", 0.04, 0.3, (0.05, 0.25)))


def cistern(p, x, y, z, kind, r=0.017, high=0.028):
    """Plastic water tank with a domed lid; fewer sides than tank(), since there are many."""
    if p.level == 2:
        return
    strip, wide, s = TANKS[kind]
    foot = z - 0.03 * (z <= 0)
    if p.level:
        return lathe(p, x, y, [(r, foot), (r, z + high), (0, z + high * 1.15)], 4, strip, wide, s, turn=0.5)
    lathe(p, x, y, [(r, foot), (r, z + high), (0, z + high * 1.26)], 7, strip, wide, s)


def tyre(p, x, y, z, r=0.011):
    """Old tyre that weighs down a roof."""
    if p.level == 0:
        lathe(p, x, y, [(r, z), (r, z + 0.006), (r * 0.5, z + 0.006), (r * 0.5, z + 0.001)], 6, "coats", 0.04, 6.1 / 16)


def wire(p, a, b, sag=0.012, far=False):
    """Slack cable, a ribbon seen from both sides; far: also at level 1."""
    if p.level > far:
        return
    m = tuple((u + v) / 2 for u, v in zip(a, b))
    m = m[0], m[1], m[2] - sag
    for c, d in ((a, m), (m, b)):
        for u, v in ((c, d), (d, c)):
            (q, r) = beside(u[:2], v[:2], 0.0004)
            skinned(p, [(*q, u[2] - 0.0012), (*r, v[2] - 0.0012), (*r, v[2] + 0.0012), (*q, u[2] + 0.0012)], dark(p))


def pole(p, x, y, high, box=False):
    """Light pole with a crossbar; box: with a transformer."""
    if p.level == 2:
        return
    rod(p, (x, y, LOW), (x, y, high), 0.007 if p.level == 0 else 0.009, "wood")
    if p.level == 0:
        rod(p, (x - 0.022, y, high - 0.010), (x + 0.022, y, high - 0.010), 0.004, "wood")
        if box:
            lathe(p, x + 0.010, y, [(0.007, high - 0.045), (0.007, high - 0.022)], 5, "steel", 0.05, cap="steel")


def settle(p, warp):
    """Runs the walls down into the ground, then bends the plan a little: nobody measured these plots."""
    if p.level == 0:
        p.deepen(DEEP)
    p.verts = [(*warp(x, y), z) for x, y, z in p.verts]


# ---------------------------------------------------------------- 01: the hillside

def hillside(p):
    """Brick and render cubes heaped to a summit behind the middle, a stair climbing between them."""
    L = p.level
    homes = [
        # Along the lane.
        Home(-0.405, -0.405, -0.275, -0.260, 0, "brick", "tin"),
        Home(-0.280, -0.425, -0.140, -0.270, 0, "turquoise newbrick", "slab", blank="r"),
        Home(-0.145, -0.395, -0.015, -0.260, 0, "grey", "slab", blank="r"),
        Home(0.035, -0.420, 0.165, -0.265, 0, "pink brick", "mixed", "r", blank="l"),
        Home(0.160, -0.385, 0.300, -0.255, 0, "brick", "slab"),
        Home(0.295, -0.405, 0.415, -0.250, 0, "yellow", "rust"),
        # Second terrace.
        Home(-0.425, -0.270, -0.295, -0.120, 0.026, "newbrick brick", "slab"),
        Home(-0.300, -0.280, -0.165, -0.125, 0.048, "brick brick", "tin", "l"),
        Home(-0.170, -0.268, -0.015, -0.130, 0.040, "orange", "slab", blank="r"),
        Home(0.035, -0.275, 0.185, -0.125, 0.036, "brick brick", "slab", blank="l"),
        Home(0.180, -0.262, 0.312, -0.110, 0.050, "white", "tin", "r"),
        Home(0.307, -0.258, 0.430, -0.105, 0.020, "brick newbrick", "slab"),
        # Third terrace.
        Home(-0.405, -0.128, -0.265, 0.040, 0.054, "brick", "rust", "l"),
        Home(-0.270, -0.135, -0.120, 0.050, 0.070, "newbrick brick", "slab"),
        Home(-0.125, -0.085, 0.045, 0.060, 0.092, "sage brick", "mixed"),
        Home(0.080, -0.135, 0.225, 0.045, 0.074, "yellow brick", "slab"),
        Home(0.220, -0.118, 0.370, 0.035, 0.044, "brick", "slab"),
        # The summit and what hangs on it.
        Home(-0.385, 0.030, -0.245, 0.190, 0.040, "brick turquoise", "slab"),
        Home(-0.250, 0.040, -0.095, 0.210, 0.056, "brick brick newbrick", "slab"),
        Home(-0.100, 0.050, 0.065, 0.205, 0.082, "pink brick", "tin", "r"),
        Home(0.060, 0.035, 0.200, 0.195, 0.050, "newbrick brick", "rust", "b"),
        Home(0.195, 0.025, 0.340, 0.180, 0.018, "grey brick", "mixed", "r"),
        # Down the far side.
        Home(-0.350, 0.180, -0.205, 0.345, 0, "brick grey", "tin", "b"),
        Home(-0.210, 0.200, -0.060, 0.390, 0.024, "newbrick brick", "slab"),
        Home(-0.065, 0.195, 0.090, 0.370, 0, "white brick", "slab"),
        Home(0.085, 0.185, 0.230, 0.330, 0, "turquoise", "rust", "b"),
        Home(0.225, 0.170, 0.360, 0.315, 0, "brick", "tin", "b"),
    ]
    heap(p, homes, ((4, 5), (6, 7), (9, 15), (10, 11), (17, 12), (19, 14), (20, 21), (22, 23), (25, 26)))
    # The stair: up from the lane, a landing, on to the third terrace.
    flight(p, -0.017, 0.037, -0.430, -0.235, 0.0, 0.074, 9)
    if L == 2:
        flight(p, -0.017, 0.037, -0.235, -0.083, 0.074, 0.120, 1)
    else:
        crate(p, -0.017, -0.235, 0.037, -0.190, LOW, 0.074, ("concrete", 0.05, 0.1), ("concrete", 0.05, 0.4), "frbl")
        flight(p, -0.017, 0.082, -0.190, -0.083, 0.074, 0.120, 5)
        crate(p, 0.043, -0.084, 0.082, 0.052, LOW, 0.120, ("concrete", 0.05, 0.1), ("concrete", 0.05, 0.6), "fb")
    # Doors.
    for i, side, f, z, k in ((0, "f", 0.30, 0, 3), (1, "f", 0.72, 0, 4), (2, "f", 0.30, 0, 0), (3, "f", 0.30, 0, 1), (4, "f", 0.70, 0, 9), (5, "f", 0.30, 0, 5),
                             (14, "f", 0.42, 0.120 - 0.028, 3), (24, "b", 0.25, 0, 4), (25, "b", 0.30, 0, 2), (26, "b", 0.65, 0, 0), (22, "b", 0.70, 0, 10), (21, "r", 0.30, 0.018, 3))[:12 if L == 0 else 5]:
        picture(p, homes[i].box, side, f, z, 0.030, 0.048, cell("entries", k, 16))
    if L < 2:
        picture(p, homes[4].box, "f", 0.28, 0, 0.052, 0.046, cell("wide", 4, 8))  # a shop in the front room

    def on(i, u, v):
        h = homes[i]
        return h.box[0] + (h.box[2] - h.box[0]) * u, h.box[1] + (h.box[3] - h.box[1]) * v, h.top + (0.006 if L == 0 else 0)

    for i, u, v, kind in ((18, 0.30, 0.66, "blue"), (2, 0.72, 0.60, "black"), (9, 0.74, 0.70, "blue"), (6, 0.30, 0.66, "blue"), (15, 0.70, 0.30, "black"),
                          (23, 0.30, 0.74, "black"), (11, 0.62, 0.70, "blue"), (17, 0.26, 0.70, "black"))[:8 if L == 0 else 5]:
        cistern(p, *on(i, u, v), kind)
    # Columns that wait for the next storey.
    if L == 0:
        for i, spots in ((1, ((0.06, 0.06), (0.94, 0.06), (0.06, 0.8), (0.94, 0.8))), (13, ((0.06, 0.06), (0.94, 0.06))), (24, ((0.06, 0.94), (0.94, 0.94)))):
            for u, v in spots:
                x, y, z = on(i, u, v)
                crate(p, x - 0.004, y - 0.004, x + 0.004, y + 0.004, z, z + 0.024, ("concrete", 0.02, 0.2), "concrete")
    for i, a, b, seed in ((13, (0.12, 0.25), (0.88, 0.25), 1), (16, (0.15, 0.4), (0.85, 0.7), 4)):
        q, r = on(i, *a), on(i, *b)
        if L == 0 or i == 13:
            laundry(p, q[:2], r[:2], q[2], 0.032, seed)
    if L == 0:
        dish(p, *on(18, 0.8, 0.2), 20, 0.014)
    aerial(p, *on(19, 0.3, 0.6), 0.045)
    # Poles and their tangle.
    pole(p, -0.040, -0.428, 0.165, True)
    pole(p, 0.074, -0.068, 0.262)
    a, b = (-0.040, -0.428, 0.155), (0.074, -0.068, 0.252)
    wire(p, a, b, 0.020, True)
    wire(p, (a[0] + 0.018, a[1], a[2]), (b[0] + 0.018, b[1], b[2]), 0.028)
    for q in ((-0.270, -0.424, 0.125), (0.150, -0.418, 0.125), (-0.100, -0.394, 0.064)):
        wire(p, a, q)
    for q in ((-0.120, 0.045, 0.245), (0.215, -0.130, 0.200), (-0.02, -0.080, 0.215)):
        wire(p, b, q)
    settle(p, lambda x, y: (x + 0.016 * math.sin(6 * y + 0.6), y + 0.018 * math.sin(6.5 * x + 1.0)))
    patch(p, [(-0.425, -0.435), (0.42, -0.435), (0.43, -0.10), (0.38, 0.33), (0.10, 0.40), (-0.22, 0.41), (-0.39, 0.33), (-0.43, -0.10)], "earth", edge=L == 0)


# ---------------------------------------------------------------- 02: the court

def court_rooms(p):
    """Low rooms of boards and sheets, wall to wall about a yard with the only tap; one family has built in brick and gone up."""
    L = p.level
    tall = Home(0.120, 0.110, 0.300, 0.290, 0, "newbrick brick brick", "slab")
    homes = [
        # Street side, with the way in.
        Home(-0.410, -0.400, -0.290, -0.270, 0, "planks", "rust", "f", high=0.052),
        Home(-0.295, -0.420, -0.185, -0.265, 0, "paintplanks", "tin", "f", high=0.056),
        Home(-0.190, -0.395, -0.070, -0.275, 0, "pink paintplanks", "rust", "l", high=0.056),
        Home(0.000, -0.410, 0.115, -0.270, 0, "planks", "tin", "f", high=0.050),
        Home(0.110, -0.395, 0.235, -0.260, 0, "turquoise", "rust", "r", high=0.060),
        Home(0.230, -0.415, 0.330, -0.265, 0, "planks", "mixed", "f", high=0.052),
        Home(0.325, -0.390, 0.420, -0.250, 0, "brick", "tin", "r", high=0.056),
        # Left side.
        Home(-0.425, -0.275, -0.300, -0.155, 0, "paintplanks", "tin", "l", high=0.050),
        Home(-0.405, -0.160, -0.270, -0.040, 0, "planks", "mixed", "l", high=0.058),
        Home(-0.420, -0.045, -0.285, 0.085, 0, "planks", "rust", "r", high=0.052),
        Home(-0.400, 0.080, -0.265, 0.200, 0, "white", "tin", "l", high=0.060),
        # Right side.
        Home(0.300, -0.255, 0.425, -0.130, 0, "brick planks", "rust", "r", high=0.056),
        Home(0.285, -0.135, 0.405, -0.005, 0, "paintplanks", "mixed", "r", high=0.050),
        Home(0.295, -0.010, 0.420, 0.120, 0, "planks", "tin", "l", high=0.056),
        Home(0.290, 0.115, 0.410, 0.245, 0, "orange", "rust", "r", high=0.060),
        # Back.
        Home(-0.385, 0.195, -0.255, 0.345, 0, "planks", "rust", "b", high=0.054),
        Home(-0.260, 0.215, -0.135, 0.375, 0, "paintplanks", "mixed", "b", high=0.050),
        Home(-0.140, 0.200, -0.010, 0.355, 0, "planks planks", "mixed", "b", high=0.056),
        Home(-0.015, 0.220, 0.125, 0.380, 0, "grey", "rust", "f", high=0.060),
        tall,
        Home(0.120, 0.285, 0.250, 0.395, 0, "planks", "tin", "b", high=0.050),
        Home(0.245, 0.280, 0.370, 0.375, 0, "paintplanks", "rust", "b", high=0.056),
        # Rooms that have crept into the yard.
        Home(-0.180, -0.020, -0.050, 0.095, 0, "planks", "mixed", "f", high=0.052),
        Home(0.110, -0.150, 0.215, -0.040, 0, "paintplanks", "rust", "l", high=0.050),
        Home(-0.240, -0.215, -0.150, -0.110, 0, "planks", "rust", "r", high=0.048),
    ]
    heap(p, homes, ((0, 1), (3, 4), (5, 6), (7, 8), (9, 10), (11, 12), (13, 14), (15, 16), (20, 21)))
    doors = ((22, "f", 0.30, 3), (1, "f", 0.70, 2), (3, "f", 0.30, 3), (4, "f", 0.30, 6), (0, "f", 0.35, 10), (5, "f", 0.65, 0), (8, "r", 0.35, 2), (12, "l", 0.60, 3),
             (17, "f", 0.40, 10), (19, "f", 0.28, 5), (23, "f", 0.6, 9), (9, "r", 0.7, 9), (16, "b", 0.3, 3), (18, "b", 0.6, 2), (21, "b", 0.4, 0), (14, "r", 0.3, 4), (24, "r", 0.4, 10))
    for i, side, f, k in doors[:17 if L == 0 else 7]:
        picture(p, homes[i].box, side, f, 0, 0.029, 0.045, cell("entries", k, 16))
    for i, u, v in ((1, 0.35, 0.5), (9, 0.5, 0.4), (18, 0.4, 0.6)):
        h = homes[i]
        if L == 0:
            a, b, c, d = h.box
            fall = {"f": v, "b": 1 - v, "l": u, "r": 1 - u}[h.low]
            tyre(p, a + (c - a) * u, b + (d - b) * v, h.top + h.rise * fall)
    aerial(p, 0.180, -0.330, 0.066, 0.045)
    # The brick house: deck, columns, tank, stair up its side.
    x0, y0, x1, y1 = tall.box
    z = tall.top + (0.006 if L == 0 else 0)
    cistern(p, x1 - 0.045, y1 - 0.045, z, "blue", 0.020, 0.032)
    laundry(p, (x0 + 0.02, y0 + 0.05), (x1 - 0.02, y0 + 0.06), z, 0.032, 3)
    if L == 0:
        for x, y in ((x0 + 0.008, y0 + 0.008), (x1 - 0.008, y0 + 0.008), (x0 + 0.008, y1 - 0.008)):
            crate(p, x - 0.004, y - 0.004, x + 0.004, y + 0.004, z, z + 0.026, ("concrete", 0.02, 0.2), "concrete")
        dish(p, x0 + 0.04, y1 - 0.04, z, 10, 0.014)
    balcony(p, tall.box, "f", 0.45, 0.95, 2 * STOREY, 0.026)
    if L < 2:
        flight(p, 0.080, 0.121, 0.090, 0.225, 0.0, 0.064, 7)
        picture(p, tall.box, "l", 0.44, STOREY, 0.030, 0.046, cell("entries", 4, 16))
    # The tap: slab, pipe, basin, buckets and a queue of drums.
    if L < 2:
        crate(p, 0.010, -0.150, 0.070, -0.095, LOW, 0.004, "concrete", ("concrete", 0.05, 0.1))
        rod(p, (0.047, -0.098, 0.0), (0.047, -0.098, 0.040), 0.006 if L == 0 else 0.009, "steel")
    if L == 0:
        crate(p, 0.030, -0.120, 0.064, -0.100, 0.004, 0.018, ("concrete", 0.04, 0.2), dark(p))
        rod(p, (0.047, -0.098, 0.038), (0.047, -0.112, 0.036), 0.005, "steel")
        for k, (x, y) in enumerate(((0.016, -0.142), (0.020, -0.126), (0.006, -0.165), (0.060, -0.140))):
            lathe(p, x, y, [(0.004, 0.003), (0.006, 0.013)], 5, "coats", 0.05, (2.1, 1.1, 2.1, 6.1)[k] / 16, cap="steel")
    cistern(p, -0.225, 0.150, 0, "drum", 0.013, 0.034)
    cistern(p, 0.245, -0.075, 0, "blue", 0.013, 0.034)
    outhouse(p, -0.030, 0.150, 0)
    laundry(p, (-0.265, -0.075), (-0.060, -0.060), 0, 0.044, 1)
    if L == 0:
        laundry(p, (-0.235, 0.040), (-0.190, 0.190), 0, 0.044, 5)
    laundry(p, (0.080, 0.020), (0.270, 0.050), 0, 0.044, 2)
    tree(p, -0.060, -0.200, 0.052, 2)
    pole(p, -0.052, -0.415, 0.150, True)
    pole(p, 0.075, 0.075, 0.160)
    a, b = (-0.052, -0.415, 0.140), (0.075, 0.075, 0.150)
    wire(p, a, b, 0.030, True)
    wire(p, (a[0] + 0.018, a[1], a[2]), (b[0] + 0.018, b[1], b[2]), 0.040)
    for q in ((-0.240, -0.340, 0.066), (0.060, -0.340, 0.064), (0.170, -0.330, 0.072)):
        wire(p, a, q)
    for q in ((0.122, 0.112, 0.185), (-0.115, 0.040, 0.062), (0.290, -0.070, 0.066), (0.050, 0.300, 0.072)):
        wire(p, b, q)
    settle(p, lambda x, y: (x + 0.020 * math.sin(6.5 * y + 0.4), y + 0.020 * math.sin(7 * x - 0.5)))
    patch(p, [(-0.43, -0.435), (0.42, -0.43), (0.43, -0.10), (0.41, 0.34), (0.20, 0.42), (-0.22, 0.41), (-0.41, 0.35), (-0.43, -0.10)], "earth", edge=L == 0)


def build(variant):
    """Homes of the city's poor from Mexico to Buenos Aires, 1946 to about 2000: what they built themselves on the slopes, and the rooms let by the week round a yard."""
    def one(sheet, level):
        p = Part(sheet, level)
        (hillside, court_rooms)[variant - 1](p)
        return p.done()
    return one
