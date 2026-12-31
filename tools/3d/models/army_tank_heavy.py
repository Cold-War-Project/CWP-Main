"""The model army_tank_heavy, the main battle tank of the heavy armoured brigades, 1980 to 2010, built by tools/3d/army.py.

Western school, no type in particular: wedge-shaped armour modules on a long angular turret, thick skirts over the
front half of the tracks, sleeved smooth-bore gun, and the crew's kit in a rack round the bustle. Desert paint."""
from army import *

GUN = 0.90  # height of the bore
MUZZLE = -2.36
DECK = 0.70
SIDE = 0.80  # outer face of the thick skirts
SPOTS = {"loc_cannon": (0.0, MUZZLE - 0.03, GUN)}
WHEELS = [-1.02 + 0.335 * k for k in range(7)]
# side view of a track, (y, z), anticlockwise seen from the right
TRACK = [(-1.08, 0.0), (1.06, 0.0), (1.38, 0.17), (1.47, 0.34), (1.38, 0.49), (-1.30, 0.49), (-1.44, 0.38), (-1.38, 0.22)]


class Tank(Part):
    """Plates keep hard edges; what is round goes to a second part, smoothed as everywhere else."""

    def __init__(self, sheet, level):
        super().__init__(sheet, level)
        self.soft = Part(sheet, level)
        self.soft.moves = self.moves  # p.at() moves both

    def drum(self, *args, **more):
        self.soft.drum(*args, **more)

    def tube(self, *args, **more):
        self.soft.tube(*args, **more)

    def done(self):
        keep, kit.split_ground = kit.split_ground, lambda mesh: None  # as in Part.close: no cuts for city ground
        try:
            plates = self.finish("plates%d" % self.level, sharp=12)
        finally:
            kit.split_ground = keep
        return [plates] + self.soft.done()[0], []


# ---------------------------------------------------------------- plates
def plate(p, points, strip="sand", rows=(0.12, 0.80), shift=0.0):
    """Flat polygon, anticlockwise from outside, its texture upright and to one scale whatever its slope."""
    q = np.array(points, float)
    n = sum(np.cross(a, b) for a, b in zip(q, np.roll(q, -1, 0)))
    n /= max(np.linalg.norm(n), 1e-9)
    up = np.array((0, 1.0, 0)) if abs(n[2]) > 0.95 else np.array((0, 0, 1.0))
    up = up - n * (up @ n)
    up /= np.linalg.norm(up)
    s, t = q @ np.cross(up, n), q @ up
    pixels = p.sheet.strips[strip][1]
    long = 0.42 * 1024 / pixels  # a strip is 0.42 high
    high = max((t.max() - t.min()) / 0.42, 1e-6)
    k = min(1.0, (rows[1] - rows[0]) / high)
    p.face([tuple(a) for a in q], [p.sheet.uv(strip, a / long + shift, rows[0] + (t.max() - b) / 0.42 * k) for a, b in zip(s, t)])


def pair(p, points, strip="sand", rows=(0.12, 0.80), shift=0.0):
    """The same plate on the right and, mirrored, on the left."""
    plate(p, points, strip, rows, shift)
    plate(p, [(-x, y, z) for x, y, z in reversed(points)], strip, rows, shift + 0.37)


def prism(p, x0, x1, ring, strip="sand", ends="lr", skip=(), rows=(0.12, 0.80)):
    """A (y, z) outline, anticlockwise seen from the right, drawn from x0 to x1."""
    for k, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        if k not in skip:
            plate(p, [(x0, *a), (x0, *b), (x1, *b), (x1, *a)], strip, rows, 0.13 * k)
    if "r" in ends:
        plate(p, [(x1, *q) for q in ring], strip, rows)
    if "l" in ends:
        plate(p, [(x0, *q) for q in reversed(ring)], strip, rows)


def block(p, x0, y0, x1, y1, z0, z1, strip="sand", top=None, bevel=0.0, below=False, shift=0.0):
    """Box with a bevelled lid."""
    b = bevel
    low = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    high = [(x0 + b, y0 + b), (x1 - b, y0 + b), (x1 - b, y1 - b), (x0 + b, y1 - b)]
    for k in range(4):
        j = (k + 1) % 4
        plate(p, [(*low[k], z0), (*low[j], z0), (*high[j], z1), (*high[k], z1)], strip, shift=shift + 0.21 * k)
    plate(p, [(*q, z1) for q in high], top or strip, (0.2, 0.6), shift)
    if below:
        plate(p, [(*q, z0) for q in reversed(low)], "dark")


def disc(p, x, y, z, r, way, strip, n, t=0.5, inner=None, deep=0.0):
    """Upright disc or ring facing way * x; inner = radius of its hole, lying deep further in."""
    ring = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)][::way]
    spot = lambda a, b, f: p.sheet.uv(strip, 0.3 + 0.012 * a * f, t + 0.3 * b * f)
    if inner is None:
        p.face([(x, y + r * a, z + r * b) for a, b in ring], [spot(a, b, 1) for a, b in ring])
        return
    f = inner / r
    for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
        p.face([(x, y + r * a, z + r * b), (x, y + r * c, z + r * d), (x - way * deep, y + inner * c, z + inner * d), (x - way * deep, y + inner * a, z + inner * b)],
               [spot(a, b, 1), spot(c, d, 1), spot(c, d, f), spot(a, b, f)])


def barrel(tank, stations, sides, strip="sand"):
    """Round tube along y through (y, radius) pairs from the muzzle backwards."""
    p = tank.soft
    ring = [(math.cos(2 * math.pi * (k + 0.5) / sides), math.sin(2 * math.pi * (k + 0.5) / sides)) for k in range(sides)]
    for i, ((y0, r0), (y1, r1)) in enumerate(zip(stations, stations[1:])):
        for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
            tone = lambda h: 0.45 - 0.33 * h  # lit above, dusty below
            uv = lambda y, h: p.sheet.uv(strip, 0.11 + y / 9, tone(h))
            p.face([(r0 * a, y0, GUN + r0 * b), (r1 * a, y1, GUN + r1 * b), (r1 * c, y1, GUN + r1 * d), (r0 * c, y0, GUN + r0 * d)],
                   [uv(y0, b), uv(y1, b), uv(y1, d), uv(y0, d)])


# ---------------------------------------------------------------- hull
def glacis(y):
    return 0.50 + (y + 1.46) * 0.20 / 0.74


def grille(p, x0, x1, a, b, bars):
    """Dark opening with slats along x, from (y, z) a up to b."""
    a, b = np.array(a), np.array(b)
    n = np.array((-(b - a)[1], (b - a)[0])) / np.linalg.norm(b - a)
    if x1 < x0:  # looking backwards
        n = -n
    n = n if n[1] > 0.5 or x1 < x0 else -n
    at = lambda f, lift: a + (b - a) * f + n * lift
    row = lambda f, g, lift: [(x0, *at(f, lift)), (x1, *at(f, lift)), (x1, *at(g, lift)), (x0, *at(g, lift))]
    plate(p, row(0, 1, 0), "dark")
    for k in range(bars):
        f = (k + 0.25) / bars
        plate(p, row(f, f + 0.5 / bars, 0.006), rows=(0.25, 0.5), shift=0.03 * k)


def running(p):
    """Tracks, and at level 0 the wheels between them."""
    fine = p.level == 0
    ring = TRACK if p.level < 2 else [TRACK[k] for k in (0, 1, 3, 4, 5, 6)]
    for way in (-1, 1):
        x0, x1 = sorted((way * 0.46, way * 0.73))
        run = 0.0
        for k, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
            step = math.dist(a, b) / 1.75
            if not (a[1] == b[1] == 0.49) and not (a[1] == b[1] == 0.0 and p.level):  # neither under the skirts nor on the ground
                p.quad([(x1, *a), (x1, *b), (x0, *b), (x0, *a)][::-1], "track", step, run)
            run += step
        x = way * 0.725
        if p.level < 2:
            plate(p, [(way * 0.46, *q) for q in TRACK][::-way], "dark")  # seen under the nose
        if not fine:  # no `run` strip: its wheels are green and eight, and its square ends would stand out from the track
            plate(p, [(x, *q) for q in ring][::way], "dark")
            if p.level == 1:
                for a, b in ((TRACK[0], TRACK[1]), (TRACK[1], TRACK[2]), (TRACK[7], TRACK[0])):
                    p.quad([(x + way * 0.003, y, z) for y, z in (a, b, (b[0] * 0.97, b[1] + 0.045), (a[0] * 0.97, a[1] + 0.045))][::way], "track", math.dist(a, b) / 1.75 * way, 0, (0.0, 0.25))
                for y in (-1.27, 1.30):
                    disc(p, x + way * 0.004, y, 0.33, 0.12, way, "steel", 7, 0.6)
            for y in WHEELS:
                if p.level == 1:
                    disc(p, x + way * 0.005, y, 0.195, 0.155, way, "rubber", 8)
                    disc(p, x + way * 0.013, y, 0.195, 0.045, way, "steel", 5, 0.3)
                disc(p, x + way * 0.009, y, 0.195, 0.112, way, "sand", (8, 6)[p.level - 1], 0.5)
            continue
        inner = way * 0.60
        plate(p, [(inner, *q) for q in TRACK][::way], "dark")
        for a, b in zip(TRACK, TRACK[1:] + TRACK[:1]):  # edge of the links
            if a[1] == b[1] == 0.49:
                continue
            c = np.array((0.02, 0.25))
            up = [tuple(np.array(q) + (c - np.array(q)) * np.array((0.028, 0.17))) for q in (a, b)]
            p.quad([(x, *a), (x, *b), (x, *up[1]), (x, *up[0])][::way], "track", math.dist(a, b) / 1.75 * way, 0, (0.0, 0.25))
            p.quad([(x, *up[0]), (x, *up[1]), (inner, *up[1]), (inner, *up[0])][::way], "dark", 0.2)  # inside of the links
        for y in WHEELS:
            disc(p, x, y, 0.195, 0.158, way, "rubber", 12, inner=0.118)
            disc(p, x, y, 0.195, 0.118, way, "sand", 12, 0.45, 0.05, 0.035)
            disc(p, x + way * 0.002, y, 0.195, 0.052, way, "steel", 6, 0.3)
        for y, z, r in ((-1.27, 0.33, 0.13), (1.31, 0.33, 0.14)):  # idler and sprocket
            disc(p, x, y, z, r, way, "steel", 10, 0.6, 0.075, 0.03)
            disc(p, x - way * 0.02, y, z, 0.078, way, "sand", 8, 0.4)


def skirts(p):
    """Thick armour over the front wheels, thin steel behind; the joints between them stay open."""
    if p.level == 2:
        pair(p, [(SIDE, -1.36, 0.29), (SIDE, 0.0, 0.29), (SIDE, 0.0, 0.70), (SIDE, -0.72, 0.70), (SIDE, -1.36, 0.55)])
        pair(p, [(0.765, 0.0, 0.31), (0.765, 1.38, 0.31), (0.765, 1.38, 0.70), (0.765, 0.0, 0.70)], shift=0.4)
        for a, b, c, d, x in ((-1.36, 0.55, -0.72, 0.70, SIDE), (-0.72, 0.70, 0.0, 0.70, SIDE), (0.0, 0.70, 1.38, 0.70, 0.765)):
            pair(p, [(0.66, a, b), (x, a, b), (x, c, d), (0.66, c, d)], rows=(0.2, 0.4))
        pair(p, [(0.6, -1.36, 0.29), (SIDE, -1.36, 0.29), (SIDE, -1.36, 0.55), (0.6, -1.36, 0.55)])
        return
    rim = lambda y: min(0.70, glacis(y) + 0.035)
    edges = [-1.38, -1.02, -0.68, -0.34, 0.0]
    for k, (a, b) in enumerate(zip(edges, edges[1:])):
        b -= 0.018
        low = 0.36 if k == 0 else 0.29
        front, rear = ([(0.70, low), (SIDE - 0.012, low), (SIDE, low + 0.04), (SIDE, h - 0.045), (SIDE - 0.03, h), (0.70, h)] for h in (rim(a), rim(b)))
        for i in range(5 if k > 1 else 6):  # the first two stand above the mudguard, so they need an inner side
            if i == 0 and p.level:
                continue
            j = (i + 1) % 6
            pair(p, [(front[i][0], a, front[i][1]), (rear[i][0], b, rear[i][1]), (rear[j][0], b, rear[j][1]), (front[j][0], a, front[j][1])],
                 rows=(0.10, 0.86) if i == 2 else (0.2, 0.5), shift=0.09 * k)
        pair(p, [(x, a, z) for x, z in front])
        pair(p, [(x, b, z) for x, z in rear[::-1]], rows=(0.6, 0.9))
        if p.level == 0:
            for y in (a + 0.09, b - 0.09):  # bolted straps
                for way in (-1, 1):
                    block(p, *sorted((way * SIDE, way * (SIDE + 0.012)))[:1], y - 0.02, max(way * SIDE, way * (SIDE + 0.012)), y + 0.02, rim(y) - 0.14, rim(y) - 0.08, "steel")
    edges = [0.0, 0.46, 0.92, 1.36]
    for k, (a, b) in enumerate(zip(edges, edges[1:])):
        b -= 0.014
        cut = 0.10 if k == 2 else 0.0  # the last one is cut away for the sprocket
        pair(p, [(0.765, a, 0.31), (0.765, b, 0.31 + cut), (0.765, b, 0.69), (0.765, a, 0.69)], rows=(0.10, 0.92), shift=0.3 + 0.12 * k)
        pair(p, [(0.765, a, 0.69), (0.765, b, 0.69), (0.70, b, 0.70), (0.70, a, 0.70)], rows=(0.2, 0.4))
        if k == 2:
            pair(p, [(0.765, b, 0.41), (0.70, b, 0.41), (0.70, b, 0.69), (0.765, b, 0.69)])


def hull(p):
    fine, shown = p.level == 0, p.level < 2
    lower = [(-1.16, 0.17), (1.40, 0.17), (1.56, 0.42), (-1.50, 0.42)]
    prism(p, -0.46, 0.46, lower, ends="", skip=(2,) if not shown else (0, 2) if not fine else (2,), rows=(0.3, 0.95))
    upper = [(-1.50, 0.42), (1.56, 0.42), (1.54, DECK), (-0.72, DECK), (-1.46, 0.50)]
    prism(p, -0.46, 0.46, upper, ends="", skip=(0,))
    # Over the tracks the front is a mudguard that runs down with the glacis.
    pair(p, [(0.46, -1.46, 0.50), (0.74, -1.42, 0.50), (0.74, -0.72, DECK), (0.46, -0.72, DECK)], shift=0.2)
    pair(p, [(0.46, -0.72, DECK), (0.74, -0.72, DECK), (0.74, 1.50, DECK), (0.46, 1.54, DECK)], shift=0.6)
    pair(p, [(0.74, 1.50, 0.42), (0.46, 1.56, 0.42), (0.46, 1.54, DECK), (0.74, 1.50, DECK)])
    pair(p, [(0.74, 1.30, 0.42), (0.74, 1.50, 0.42), (0.74, 1.50, DECK), (0.74, 1.30, DECK)])  # behind the last skirt
    if not shown:
        grille(p, 0.42, -0.42, (1.566, 0.46), (1.556, 0.66), 2)
        grille(p, -0.50, 0.50, (1.08, DECK + 0.004), (1.46, DECK + 0.004), 3)
        return
    pair(p, [(0.46, -1.46, 0.42), (0.74, -1.42, 0.40), (0.74, -1.42, 0.50), (0.46, -1.46, 0.50)], "rubber")
    # Engine deck: raised, two fans and a grille.
    block(p, -0.60, 0.98, 0.60, 1.50, DECK, DECK + 0.035, bevel=0.02)
    z = DECK + 0.040
    for x in (-0.30, 0.30):
        grille(p, x - 0.25, x + 0.25, (1.05, z), (1.43, z), 8 if fine else 4)
    # Tail: exhaust grilles, lights, tow hooks, spare links.
    for x in (-0.27, 0.27):
        grille(p, x + 0.19, x - 0.19, (1.566, 0.46), (1.556, 0.66), 5 if fine else 3)
    for way in (-1, 1):
        x = way * 0.60
        p.pic([(x + 0.07, 1.545, 0.56), (x - 0.07, 1.545, 0.56), (x - 0.07, 1.535, 0.64), (x + 0.07, 1.535, 0.64)], "tail")
        block(p, x - 0.09, 1.50, x + 0.09, 1.57, 0.36, 0.52, "rubber")
        # Lamps on the glacis, in a guard.
        block(p, way * 0.60 - 0.07, -1.30, way * 0.60 + 0.07, -1.20, 0.53, 0.645, bevel=0.012)
        p.pic([(way * 0.60 - 0.055, -1.304, 0.555), (way * 0.60 + 0.055, -1.304, 0.555), (way * 0.60 + 0.055, -1.296, 0.635), (way * 0.60 - 0.055, -1.296, 0.635)], "headlamp")
    # Driver's hatch with its periscopes, left of the middle line, and a row of spare links across the glacis.
    block(p, -0.34, -0.84, -0.04, -0.66, glacis(-0.84), DECK + 0.035, bevel=0.015)
    p.quad([(-0.30, -0.832, DECK - 0.02), (-0.08, -0.832, DECK - 0.02), (-0.08, -0.824, DECK + 0.028), (-0.30, -0.824, DECK + 0.028)], "canopy", 0.25)
    for k in range(5):
        x = -0.30 + 0.15 * k
        y0, y1 = -1.24, -1.10
        plate(p, [(x - 0.062, y0, glacis(y0) + 0.025), (x + 0.062, y0, glacis(y0) + 0.025), (x + 0.062, y1, glacis(y1) + 0.025), (x - 0.062, y1, glacis(y1) + 0.025)], "steel", (0.1, 0.9))
        plate(p, [(x - 0.062, y0, glacis(y0) - 0.01), (x + 0.062, y0, glacis(y0) - 0.01), (x + 0.062, y0, glacis(y0) + 0.025), (x - 0.062, y0, glacis(y0) + 0.025)], "dark")
    for way in (-1, 1):  # tow hooks, front and rear
        block(p, way * 0.34 - 0.03, -1.55, way * 0.34 + 0.03, -1.46, 0.36, 0.44, "steel")
    if not fine:
        return
    for way in (-1, 1):
        block(p, way * 0.34 - 0.03, 1.55, way * 0.34 + 0.03, 1.62, 0.34, 0.41, "steel")
        rope = [(way * 0.36, -1.44, 0.53), (way * 0.52, -1.10, 0.625), (way * 0.52, -0.80, 0.705), (way * 0.66, -0.55, 0.72), (way * 0.67, 0.60, 0.72)]
        for a, b in zip(rope, rope[1:]):  # towing cable
            p.tube(a, b, 0.013, "steel", 5)
        p.tube((way * 0.70, 0.70, 0.725), (way * 0.70, 1.30, 0.725), 0.011, "dark", 4)  # crowbar, shovel
        block(p, way * 0.70 - 0.03, 1.30, way * 0.70 + 0.03, 1.44, DECK, 0.735, "steel")
        block(p, way * 0.58 - 0.02, -1.12, way * 0.58 + 0.02, -0.95, 0.58, 0.625, "steel")
    p.tube((-0.22, 1.60, 0.36), (0.22, 1.60, 0.36), 0.035, "steel", 6, "dark")


# ---------------------------------------------------------------- turret
def shell(p, low, high, skip=(), **more):
    for k in range(len(low)):
        j = (k + 1) % len(low)
        if k not in skip:
            plate(p, [low[k], low[j], high[j], high[k]], shift=0.17 * k, **more)


def turret(p):
    fine, shown = p.level == 0, p.level < 2
    mirror = lambda half: half + [(-x, y, z) for x, y, z in reversed(half)]
    # Core and bustle.
    low = mirror([(0.16, -0.50, 0.74), (0.58, -0.28, 0.74), (0.60, 0.42, 0.74), (0.52, 1.00, 0.82)])
    top = mirror([(0.16, -0.46, 1.09), (0.56, -0.26, 1.09), (0.56, 0.42, 1.09), (0.47, 0.98, 1.09)])
    shell(p, low, top, () if shown else (0, 6))
    plate(p, top, rows=(0.15, 0.65))
    plate(p, [low[k] for k in (5, 4, 3, 2)], "dark")
    # Wedge modules either side of the gun: undercut below the ridge, long slope above it.
    foot = [(0.16, -0.80, 0.735), (0.28, -0.78, 0.735), (0.62, -0.36, 0.735), (0.62, 0.00, 0.735)]
    ridge = [(0.16, -1.02, 0.88), (0.27, -1.00, 0.88), (0.70, -0.48, 0.88), (0.70, 0.00, 0.88)]
    crest = [(0.16, -0.62, 1.05), (0.25, -0.60, 1.05), (0.63, -0.26, 1.075), (0.63, 0.00, 1.085)]
    for k in range(3):
        if shown:
            pair(p, [foot[k], foot[k + 1], ridge[k + 1], ridge[k]], rows=(0.55, 0.95), shift=0.05 * k)
        pair(p, [ridge[k], ridge[k + 1], crest[k + 1], crest[k]], rows=(0.10, 0.75), shift=0.31 + 0.11 * k)
    pair(p, crest + [(0.16, 0.00, 1.085)], rows=(0.12, 0.6))
    pair(p, [foot[0], ridge[0], crest[0], (0.16, -0.46, 1.062), (0.16, -0.46, 0.735)], "dark" if not shown else "sand", rows=(0.5, 0.95))
    if shown:
        pair(p, [ridge[3], (0.56, 0.0, 0.88), (0.56, 0.0, 1.085), crest[3]])
    # Flat module behind them, an open joint between.
    a, b = (0.025, 0.46)
    pair(p, [(0.61, a, 0.75), (0.63, b, 0.75), (0.685, b, 0.88), (0.685, a, 0.88)], rows=(0.6, 0.95))
    pair(p, [(0.685, a, 0.88), (0.685, b, 0.88), (0.62, b, 1.085), (0.62, a, 1.085)], rows=(0.10, 0.8), shift=0.44)
    pair(p, [(0.62, a, 1.085), (0.62, b, 1.085), (0.50, b, 1.085), (0.50, a, 1.085)], rows=(0.2, 0.5))
    if shown:
        pair(p, [(0.685, b, 0.88), (0.63, b, 0.75), (0.50, b, 0.75), (0.50, b, 1.085), (0.62, b, 1.085)])
        p.drum(0, 0.05, DECK - 0.01, 0.76, 0.50, "dark")

    gun(p)
    kit_rack(p)
    roof(p)


def gun(p):
    fine, shown = p.level == 0, p.level < 2
    sides = (12, 8, 5)[p.level]
    # Mantlet: a square shield with a chamfered nose.
    y = -0.84
    prism(p, -0.145, 0.145, [(y + 0.05, 0.76), (-0.40, 0.76), (-0.40, 1.055), (y + 0.10, 1.03), (y, 0.95), (y, 0.83)], ends="lr" if shown else "", skip=(1,) if fine else (0, 1))
    r = 0.047
    if not shown:
        barrel(p, [(MUZZLE, r), (y, r * 1.2)], sides)
        barrel(p, [(-1.74, r), (-1.72, 0.072), (-1.44, 0.072), (-1.42, r)], sides)
        block(p, -0.03, MUZZLE + 0.004, 0.03, MUZZLE + 0.05, GUN - 0.03, GUN + 0.03, "dark")
        return
    # Thermal sleeve in lengths with clamps between, fume extractor beyond the middle.
    line = [(MUZZLE, r * 0.94), (-1.80, r), (-1.77, 0.074), (-1.47, 0.074), (-1.43, r * 1.08), (-1.02, r * 1.12), (-1.01, 0.074), (y, 0.080)]
    if fine:
        line = [(MUZZLE, r * 1.08), (MUZZLE + 0.06, r * 1.08), (MUZZLE + 0.062, r * 0.90), (-2.10, r * 0.95), (-2.098, r * 1.14), (-2.07, r * 1.14), (-2.068, r * 0.98),
                (-1.82, r), (-1.77, 0.074), (-1.47, 0.074), (-1.42, r * 1.06), (-1.24, r * 1.06), (-1.238, r * 1.24), (-1.21, r * 1.24), (-1.208, r * 1.12), (-1.02, r * 1.12), (-1.01, 0.080), (y, 0.086)]
    barrel(p, line, sides)
    ring = [(math.cos(2 * math.pi * (k + 0.5) / sides), math.sin(2 * math.pi * (k + 0.5) / sides)) for k in range(sides)]
    for y1, r1, strip in ((MUZZLE, r * 1.08 if fine else r * 0.94, "steel"), (MUZZLE - 0.001, 0.030, "dark")):
        p.face([(r1 * a, y1, GUN + r1 * b) for a, b in ring], [p.sheet.uv(strip, 0.2 + 0.01 * a, 0.5 + 0.2 * b) for a, b in ring])
    block(p, -0.018, MUZZLE + 0.01, 0.018, MUZZLE + 0.055, GUN + 0.04, GUN + 0.082, "steel")  # muzzle reference mirror
    if fine:
        p.tube((0.105, y - 0.05, 0.92), (0.105, y, 0.92), 0.016, "dark", 6, "dark")  # coaxial machine gun


def kit_rack(p):
    """Rack round the bustle with the crew's belongings."""
    fine, shown = p.level == 0, p.level < 2
    y0, y1, z0, z1 = 1.00, 1.27, 0.84, 1.06
    if not shown:
        block(p, -0.50, y0, 0.50, y1, z0, z1 + 0.03, "tarp")
        for way in (-1, 1):
            block(p, *sorted((way * 0.50, way * 0.64))[:1], 0.50, max(way * 0.50, way * 0.64), 0.96, 0.82, 1.04)
        return
    for x0, x1, high, strip in ((-0.50, -0.20, 1.10, "tarp"), (-0.18, 0.12, 1.03, "net"), (0.14, 0.50, 1.12, "tarp")):
        block(p, x0, y0 + 0.01, x1, y1 - 0.03, z0 + 0.02, high, strip, bevel=0.035, below=fine)
    p.tube((-0.46, 1.10, 1.14), (0.10, 1.10, 1.09), 0.062, "tarp", 7 if fine else 5, "tarp")  # rolled canvas on top
    r, sides = 0.011, 4 if fine else 3
    for z in (z0, 0.95, z1) if fine else (z0, z1):
        p.tube((-0.54, y1, z), (0.54, y1, z), r, "steel", sides)
        for way in (-1, 1):
            p.tube((way * 0.54, y1, z), (way * 0.52, y0 - 0.02, z), r, "steel", sides)
    for x in (-0.54, -0.27, 0.0, 0.27, 0.54) if fine else (-0.54, 0.0, 0.54):
        p.tube((x, y1, z0), (x, y1, z1), r, "steel", sides)
    for way in (-1, 1):
        # Stowage boxes on the flanks of the bustle, and what hangs on them.
        x0, x1 = sorted((way * 0.49, way * 0.645))
        block(p, x0, 0.50, x1, 0.80, 0.80, 1.045, bevel=0.012, below=True)
        for y in (0.865, 0.965):
            p.jerry(way * 0.585, y, 0, 0.83)
        if fine:
            x = way * 0.647
            for y in (0.57, 0.73):  # catches
                block(p, *sorted((x, x + way * 0.010))[:1], y - 0.015, max(x, x + way * 0.010), y + 0.015, 0.98, 1.02, "steel")
            p.tube((way * 0.62, 0.82, 0.93), (way * 0.62, 1.02, 0.93), 0.009, "steel", 4)
    if fine:
        for x in (-0.36, 0.32):  # rucksacks hung outside the rack
            block(p, x - 0.09, y1 + 0.012, x + 0.09, y1 + 0.09, 0.86, 1.04, "tarp", bevel=0.02, below=True)


def roof(p):
    fine, shown = p.level == 0, p.level < 2
    z = 1.09
    n = (12, 8, 6)[p.level]
    if not shown:
        p.drum(0.28, 0.18, z, 1.17, 0.13, "sand", cap="sand")
        block(p, 0.02, -0.14, 0.18, 0.02, z, 1.33)
        block(p, -0.32, -0.20, -0.26, 0.24, z, 1.19, "dark")
        return
    # Blow-off panels over the ammunition in the bustle.
    for x in (-0.225, 0.225):
        block(p, x - 0.20, 0.52, x + 0.20, 0.93, z, z + 0.022, bevel=0.012, shift=0.4 + x)
        if fine:
            block(p, x - 0.13, 0.59, x + 0.13, 0.86, z + 0.022, z + 0.034, bevel=0.01, shift=0.1 + x)
            for a in (-0.17, 0.17):
                for b in (0.56, 0.725, 0.89):
                    block(p, x + a - 0.012, b - 0.012, x + a + 0.012, b + 0.012, z + 0.02, z + 0.034, "steel")
    # Commander's cupola on the right: ring of vision blocks, lid.
    x, y = 0.30, 0.20
    p.drum(x, y, z, z + 0.05, 0.150, "sand", 0.142, sides=n)
    p.drum(x, y, z + 0.05, z + 0.085, 0.135, "canopy", 0.120, sides=n, cap="sand")
    p.drum(x, y + 0.01, z + 0.085, z + 0.105, 0.105, "sand", 0.092, sides=n, cap="sand")
    # Panoramic sight in front of it: armoured head on a neck, window forward.
    x, y = 0.10, -0.06
    p.drum(x, y, z, z + 0.07, 0.085, "sand", 0.075, sides=n, cap="sand")
    block(p, x - 0.080, y - 0.075, x + 0.080, y + 0.085, z + 0.07, z + 0.245, bevel=0.016)
    f = y - 0.079
    p.quad([(x - 0.055, f, z + 0.095), (x + 0.055, f, z + 0.095), (x + 0.055, f + 0.011, z + 0.215), (x - 0.055, f + 0.011, z + 0.215)], "canopy", 0.11, 0.01)
    if fine:
        block(p, x - 0.088, y - 0.10, x + 0.088, y + 0.03, z + 0.243, z + 0.255, "sand", below=True)
    # Gunner's sight, set in the right-hand module, its doors open.
    x, y = 0.38, -0.36
    block(p, x - 0.10, y - 0.10, x + 0.10, y + 0.17, 1.04, 1.155, bevel=0.012)
    p.quad([(x - 0.078, y - 0.103, 1.065), (x + 0.078, y - 0.103, 1.065), (x + 0.078, y - 0.093, 1.142), (x - 0.078, y - 0.093, 1.142)], "canopy", 0.115, 0.007)
    if fine:
        for way in (-1, 1):
            block(p, x + way * 0.115 - 0.008, y - 0.19, x + way * 0.115 + 0.008, y - 0.09, 1.045, 1.15)
    # Loader's hatch on the left with the machine gun on its ring.
    x, y = -0.29, 0.20
    p.drum(x, y, z, z + 0.035, 0.150, "steel", 0.140, sides=n, cap="sand")
    block(p, x - 0.10, y + 0.04, x + 0.10, y + 0.14, z + 0.03, z + 0.06, bevel=0.012)
    top = z + 0.165
    p.tube((x, y - 0.13, z), (x, y - 0.13, top), 0.018, "steel", 5 if fine else 3)
    block(p, x - 0.026, y - 0.19, x + 0.026, y + 0.04, top - 0.01, top + 0.045, "dark", below=fine)
    p.tube((x, y - 0.19, top + 0.02), (x, y - 0.50, top + 0.03), 0.013, "dark", 6 if fine else 3, "dark")
    block(p, x + 0.028, y - 0.14, x + 0.10, y - 0.03, top - 0.05, top + 0.035, "olive")
    if fine:
        p.tube((x, y - 0.19, top + 0.02), (x, y - 0.33, top + 0.025), 0.019, "steel", 6)
        for way in (-1, 1):
            p.tube((x + way * 0.02, y + 0.04, top + 0.02), (x + way * 0.02, y + 0.085, top + 0.035), 0.008, "dark", 4)
        p.sheet2([(x - 0.13, y - 0.22, top - 0.04), (x - 0.035, y - 0.24, top - 0.04), (x - 0.035, y - 0.24, top + 0.10), (x - 0.13, y - 0.22, top + 0.10)], "sand", 0.03)  # shield
        p.sheet2([(x + 0.035, y - 0.24, top - 0.04), (x + 0.13, y - 0.22, top - 0.04), (x + 0.13, y - 0.22, top + 0.10), (x + 0.035, y - 0.24, top + 0.10)], "sand", 0.03)
    # Smoke dischargers fan out on the flanks.
    for way in (-1, 1):
        x0, x1 = sorted((way * 0.655, way * 0.70))
        block(p, x0, 0.06, x1, 0.42, 0.955, 0.985, "steel", below=fine)
        for row in range(2 if fine else 1):
            for k in range(4):
                y = 0.10 + 0.085 * k
                a = np.array((way * (0.665 + 0.012 * row), y + 0.04 * row, 0.985 + 0.045 * row))
                b = a + np.array((way * (0.050 + 0.016 * k), -0.085 + 0.012 * k, 0.060))
                p.tube(a, b, 0.024, "olive", 6 if fine else 4, "dark")
    # Aerials and wind sensor.
    for x, y, high in ((-0.42, 0.90, 0.62), (0.42, 0.90, 0.50)):
        p.tube((x, y, z), (x, y, z + 0.07), 0.020, "dark", 5 if fine else 3)
        p.tube((x, y, z + 0.07), (x * 1.04, y + 0.10, z + high * 0.45), 0.0065, "dark", 3)
    if fine:
        p.tube((0.0, 0.46, z), (0.0, 0.46, z + 0.15), 0.010, "steel", 4)
        block(p, -0.022, 0.438, 0.022, 0.482, z + 0.15, z + 0.185, "steel")
        for way in (-1, 1):  # lifting eyes
            block(p, way * 0.50 - 0.015, -0.22, way * 0.50 + 0.015, -0.14, z, z + 0.04, "steel")
        block(p, -0.08, 0.20, 0.06, 0.40, z, z + 0.03, bevel=0.01)


def build(sheet, level):
    p = Tank(sheet, level)
    running(p)
    skirts(p)
    hull(p)
    turret(p)
    return p.done()
