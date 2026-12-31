"""The model army_air_strike, a fighter bomber of 1960 to 2010, built by tools/3d/army.py.

Two seats in tandem, side intakes, two engines, one tall fin and swing wings half spread: the fixed gloves, the
pivots and the dark slots of the wings say so. It is loaded for a raid: four bombs under the belly, a drop tank and
a pair of bombs under each wing, a jamming pod and a missile outside them. No real type is copied, no markings."""
from army import *

BELLY = 0.36  # share of a body's half girth, from its keel up, that is painted pale


def facing(p, points, uvs, out):
    """Lay a face so that it looks towards out; points that coincide (tips) are dropped."""
    keep = [i for i in range(len(points)) if math.dist(points[i], points[i - 1]) > 1e-5]
    if len(keep) < 3:
        return
    q, w = [np.array(points[i], float) for i in keep], [uvs[i] for i in keep]
    normal = sum(np.cross(a - q[0], b - q[0]) for a, b in zip(q[1:], q[2:]))
    if normal @ np.array(out, float) < 0:
        q, w = q[::-1], w[::-1]
    p.face([tuple(a) for a in q], w)


def ring(x, y, z, wide, up, down, n, square=1.0, rake=0.0):
    """Closed outline across the body, from the keel by the right side to the spine. square below 1 fills the
    corners; rake pulls the top forward."""
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        s, c = math.sin(a), -math.cos(a)
        s, c = math.copysign(abs(s) ** square, s), math.copysign(abs(c) ** square, c)
        out.append((x + wide * s, y - rake * c, z + (up if c > 0 else down) * c))
    return out


def loft(p, rings, paint, tail=None, front=None):
    """Skin over rings from nose to tail. paint(k share of the way round, y) gives (strip, s, t) for a face's middle k."""
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        mid = (np.mean(a, 0) + np.mean(b, 0)) / 2
        for k in range(n):
            j = (k + 1) % n
            points = [a[k], b[k], b[j], a[j]]
            facing(p, points, [paint((k + 0.5) / n, (k + d) / n, q[1]) for d, q in zip((0, 0, 1, 1), points)], np.mean(points, 0) - mid)
    for end, strip, way in ((rings[-1], tail, 1), (rings[0], front, -1)):
        if strip:
            facing(p, end, [p.sheet.uv(strip, 0.5 + 0.05 * math.sin(2 * math.pi * k / n), 0.5 - 0.4 * math.cos(2 * math.pi * k / n)) for k in range(n)], (0, way, 0))


def camo(p, shift=0.0, belly=BELLY):
    """Paint for loft: the pattern runs over the back from one side to the other, the keel is pale."""
    def paint(face, k, y):
        low = min(face, 1 - face) * 2
        if low < belly:
            return p.sheet.uv("sky", y * 0.1 + shift, 0.1 + 0.8 * min(k, 1 - k) * 2)
        return p.sheet.uv("camo", y * 0.085 + shift, 0.04 + 0.76 * (k - belly / 2) / (1 - belly))
    return paint


def plain(p, strip, scale=0.15, shift=0.0):
    """Paint for loft: one strip along the body, its lit edge on top."""
    return lambda face, k, y: p.sheet.uv(strip, y * scale + shift, 0.95 - 0.9 * min(k, 1 - k) * 2)


def spindle(p, x, y, z, profile, strip, n, scale=0.15, shift=0.0, tail=None):
    """Round body along y: profile is [(y from its middle, radius)], nose first."""
    loft(p, [ring(x, y + d, z, r, r, r, n) for d, r in profile], plain(p, strip, scale, shift), tail)


class Plate:
    """Wing, tailplane or fin: two chords (front point, rear point, thickness) and the side that counts as its top."""

    def __init__(self, p, root, tip, up, top="camo", under="sky", shift=0.0, scale=0.11, cap=True, join=False):
        self.root, self.tip, self.up = root, tip, np.array(up, float)
        self.shape = ((0, 0), (0.10, 0.62), (0.36, 1), (0.74, 0.62), (1, 0)) if p.level == 0 else ((0, 0), (0.32, 1), (1, 0))
        out = np.array(tip[0], float) - np.array(root[0], float)
        for side, strip in ((1, top), (-1, under)):
            for (f, _), (g, _) in zip(self.shape, self.shape[1:]):
                points = [self.on(f, 0, side), self.on(g, 0, side), self.on(g, 1, side), self.on(f, 1, side)]
                long = np.linalg.norm(out) * scale
                facing(p, points, [p.sheet.uv(strip, shift + s, 0.05 + 0.75 * t) for s, t in ((0, f), (0, g), (long, g), (long, f))], self.up * side)
        for at, wanted, way in ((1, cap, out), (0, join, -out)):
            if wanted:
                line = [self.on(f, at, 1) for f, _ in self.shape] + [self.on(f, at, -1) for f, _ in self.shape[-2:0:-1]]
                facing(p, line, [p.sheet.uv(top, shift + 0.01 * q[1], 0.5) for q in line], way)

    def on(self, f, span, side=1, lift=0.0):
        """Point on the skin at a share of the chord and of the span."""
        a, b = ((1 - f) * np.array(c[0], float) + f * np.array(c[1], float) for c in (self.root, self.tip))
        thick = np.interp(f, *zip(*self.shape)) * ((1 - span) * self.root[2] + span * self.tip[2]) / 2
        return a + (b - a) * span + self.up * side * (thick + lift)

    def patch(self, p, f0, f1, s0, s1, strip="dark", side=1, at=0.0):
        """Mark on the skin; keep it between two corners of the shape."""
        points = [self.on(f0, s0, side, 0.002), self.on(f1, s0, side, 0.002), self.on(f1, s1, side, 0.002), self.on(f0, s1, side, 0.002)]
        facing(p, points, [p.sheet.uv(strip, at + s, t) for s, t in ((0, 0.2), (0, 0.8), (0.08, 0.8), (0.08, 0.2))], self.up * side)


def bomb(p, x, y, z, size=1.0, fins=True):
    """Slim iron bomb with a yellow ring behind its nose and crossed fins."""
    r, n = 0.047 * size, (8, 4, 4)[p.level]
    profile = [(-0.235, 0), (-0.17, 0.72 * r), (-0.07, r), (0.06, r), (0.20, 0.35 * r)] if p.level == 0 else [(-0.235, 0), (-0.09, r), (0.07, r), (0.20, 0.35 * r)]
    if p.level == 2:
        profile = [(-0.22, 0), (0.0, r * 1.1), (0.22, 0)]
    spindle(p, x, y, z, [(d * size, q) for d, q in profile], "olive", n, 0.3, 0.13 * x)
    if p.level == 2 or not fins:
        return
    if p.level == 0:
        spindle(p, x, y, z, [(-0.120 * size, 0.90 * r + 0.002), (-0.098 * size, 0.955 * r + 0.002)], "brass", n)
    f = 1.25 * r
    for a, b in ((f, f), (f, -f)):
        points = [(x - a, y + 0.235 * size, z - b), (x + a, y + 0.235 * size, z + b), (x + a, y + 0.15 * size, z + b), (x - a, y + 0.15 * size, z - b)]
        p.sheet2(points, "olive", 0.05)


def pylon(p, x, y0, y1, top, low, wide=0.022):
    """Swept strut between the wing and what hangs from it."""
    if p.level == 2:
        return
    a, b = wide / 2, 0.05
    left, right = ([(x + s * a, y0 + b, low), (x + s * a, y1, low), (x + s * a, y1 + b, top), (x + s * a, y0, top)] for s in (-1, 1))
    uv = lambda q: p.sheet.uv("sky", q[1] * 0.2, 0.5 + q[2])
    facing(p, left, [uv(q) for q in left], (-1, 0, 0))
    facing(p, right, [uv(q) for q in right], (1, 0, 0))
    for i, j, out in ((0, 3, (0, -1, 0)), (1, 2, (0, 1, 0)), (0, 1, (0, 0, -1))):
        edge = [left[i], right[i], right[j], left[j]]
        facing(p, edge, [uv(q) for q in edge], out)


def missile(p, x, y, z):
    """Short air-to-air missile for its own defence."""
    n = (6, 4, 3)[p.level]
    spindle(p, x, y, z, [(-0.30, 0), (-0.26, 0.018), (0.26, 0.018)], "missile", n, 0.8, 0.2, "dark")
    if p.level < 2:
        for d, f in ((-0.20, 0.045), (0.21, 0.06))[p.level:]:
            for a, b in ((f, f), (f, -f)):
                p.sheet2([(x - a, y + d + 0.05, z - b), (x + a, y + d + 0.05, z + b), (x + a, y + d, z + b), (x - a, y + d, z - b)], "missile", 0.05, 0.1)


def tank(p, x, y, z):
    """Drop tank, its nose well in front of the wing."""
    n = (10, 6, 4)[p.level]
    profile = [(-0.56, 0), (-0.50, 0.032), (-0.38, 0.066), (-0.20, 0.084), (0.16, 0.084), (0.40, 0.055), (0.58, 0.0)]
    spindle(p, x, y, z, profile[::1] if p.level == 0 else [profile[i] for i in (0, 2, 3, 4, 6)] if p.level == 1 else [profile[i] for i in (0, 3, 4, 6)], "grey", n, 0.12, 0.3 * x)
    if p.level < 2:
        for s in (-1, 1):
            p.sheet2([(x + s * 0.02, y + 0.56, z), (x + s * 0.13, y + 0.60, z - 0.03), (x + s * 0.13, y + 0.50, z - 0.03), (x + s * 0.02, y + 0.38, z)], "grey", 0.05)


def intake(p, s):
    """Air trunk beside the fuselage: raked mouth with a dark throat, then a box that rounds off towards the engine."""
    n = (12, 8, 6)[p.level]
    line = [(-0.50, 0.265, 0.085, 0.115, 0.135, 0.42), (-0.20, 0.260, 0.100, 0.125, 0.150, 0.5), (0.35, 0.235, 0.120, 0.125, 0.150, 0.6),
            (0.95, 0.185, 0.130, 0.115, 0.140, 0.75), (1.42, 0.135, 0.122, 0.105, 0.120, 1.0)]
    if p.level:
        line = [line[i] for i in ((0, 2, 3, 4), (0, 2, 4))[p.level - 1]]
    rings = [ring(s * x, y, -0.02, w, up, down, n, square, 0.07 if i == 0 else 0) for i, (y, x, w, up, down, square) in enumerate(line)]
    loft(p, rings, camo(p, 0.31 if s > 0 else 0.70, 0.42))
    # The throat: a lip, then the dark.
    mouth = rings[0]
    mid = np.mean(mouth, 0)
    deep = [tuple(mid + (np.array(q) - mid) * 0.86 + np.array((0, 0.05, 0))) for q in mouth]
    if p.level == 2:
        deep = mouth
    for k in range(n):
        j = (k + 1) % n
        points = [mouth[k], mouth[j], deep[j], deep[k]]
        facing(p, points, [p.sheet.uv("grey" if p.level == 0 else "dark", 0.1 * i, 0.5) for i in (0, 1, 1, 0)], (0, -1, 0))
    facing(p, deep, [p.sheet.uv("dark", 0.02 * k, 0.5) for k in range(n)], (0, -1, 0))


def nozzle(p, s):
    """Exhaust: petals, a dark pipe and the glow at its end."""
    x, z, n = s * 0.128, -0.022, (14, 8, 5)[p.level]
    # The second value of each is the radius; the pipe turns inside out at the rim.
    outer = [(1.38, 0.121), (1.50, 0.122), (1.515, 0.110), (1.70, 0.088)] if p.level == 0 else [(1.38, 0.124), (1.70, 0.088)]
    loft(p, [ring(x, y, z, r, r, r, n) for y, r in outer], lambda face, k, y: p.sheet.uv("steel", k * 1.5, 0.1 + 0.8 * (y - 1.38) / 0.32))
    if p.level == 2:
        facing(p, ring(x, 1.70, z, 0.088, 0.088, 0.088, n), [p.sheet.uv("dark", 0.02 * k, 0.5) for k in range(n)], (0, 1, 0))
        return
    rim, end = ring(x, 1.70, z, 0.088, 0.088, 0.088, n), ring(x, 1.60, z, 0.070, 0.070, 0.070, n)
    for k in range(n):
        j = (k + 1) % n
        points = [rim[k], rim[j], end[j], end[k]]
        facing(p, points, [p.sheet.uv("dark", 0.1 * i, 0.5) for i in (0, 1, 1, 0)], np.array((x, 1.65, z)) - np.mean(points, 0))
    facing(p, end, [p.sheet.uv("flame", 0.02 * k, 0.5) for k in range(n)], (0, 1, 0))
    if p.level == 0:
        for k in range(n):  # the gaps between the petals
            a = 2 * math.pi * k / n
            c, d = math.sin(a), -math.cos(a)
            u, v = -d * 0.004, c * 0.004
            points = [(x + c * r + i * u, y, z + d * r + i * v) for y, r, i in ((1.53, 0.110, -1), (1.53, 0.110, 1), (1.698, 0.0905, 1), (1.698, 0.0905, -1))]
            facing(p, points, [p.sheet.uv("dark", 0.1, 0.5)] * 4, (c, 0, d))


def canopy(p):
    """One long bubble over both seats, a step up to the rear man."""
    n = (5, 3, 2)[p.level]  # faces on each side
    line = [(-1.27, 0.060, 0.098, 0.098), (-1.12, 0.093, 0.100, 0.185), (-0.98, 0.104, 0.105, 0.222), (-0.80, 0.108, 0.115, 0.240),
            (-0.76, 0.108, 0.118, 0.254), (-0.58, 0.106, 0.130, 0.258), (-0.40, 0.092, 0.140, 0.236), (-0.18, 0.055, 0.170, 0.196)]
    if p.level:
        line = [line[i] for i in ((0, 3, 6, 7), (0, 3, 7))[p.level - 1]]
    rows = []
    for y, w, low, high in line:
        rows.append([(w * math.cos(a), y, low - 0.03 + (high - low + 0.03) * math.sin(a)) for a in (math.pi * k / (2 * n) for k in range(2 * n + 1))])
    for a, b in zip(rows, rows[1:]):
        mid = np.array((0, (a[0][1] + b[0][1]) / 2, 0.05))
        solid = a[0][1] > -0.45  # the fairing behind the glass is painted
        for k in range(2 * n):
            points = [a[k], b[k], b[k + 1], a[k + 1]]
            # Repeats keep the painted frames of the strip off the glass; the real ones are hoops.
            spots = [p.sheet.uv("camo", 0.5 + q[1] * 0.085, 0.42 + 0.2 * q[0]) if solid else p.sheet.uv("canopy", 0.02 + 0.10 * (q[1] + 1.3), 0.05 + 0.85 * abs(i - n) / n)
                     for i, q in zip((k, k, k + 1, k + 1), points)]
            facing(p, points, spots, np.mean(points, 0) - mid)
    if p.level < 2:
        for y in (-1.12, -0.78, -0.42)[p.level:]:
            i = max(j for j, row in enumerate(rows[:-1]) if row[0][1] <= y)
            f = (y - rows[i][0][1]) / (rows[i + 1][0][1] - rows[i][0][1])
            hoop = [np.array(a) + (np.array(b) - np.array(a)) * f for a, b in zip(rows[i], rows[i + 1])]
            for k in range(2 * n):
                c = np.array((0, y, 0.08))
                a, b = (c + (q - c) * 1.03 for q in (hoop[k], hoop[k + 1]))
                w = np.array((0, 0.013, 0.0))
                points = [a - w, a + w, b + w, b - w]
                facing(p, points, [p.sheet.uv("olive", 0.02 * i, 0.5) for i in (0, 1, 1, 0)], (a + b) / 2 - c)


def body(p):
    n = (16, 10, 6)[p.level]
    #        y      wide   up     down   z
    line = [(-1.80, 0.006, 0.006, 0.006, -0.055), (-1.70, 0.036, 0.036, 0.036, -0.052), (-1.55, 0.070, 0.070, 0.072, -0.046), (-1.38, 0.098, 0.100, 0.102, -0.038),
            (-1.15, 0.122, 0.130, 0.130, -0.030), (-0.85, 0.140, 0.150, 0.155, -0.026), (-0.45, 0.158, 0.180, 0.170, -0.020), (-0.05, 0.172, 0.200, 0.175, -0.018),
            (0.45, 0.178, 0.190, 0.172, -0.018), (0.90, 0.172, 0.160, 0.155, -0.018), (1.25, 0.150, 0.130, 0.125, -0.018), (1.50, 0.070, 0.090, 0.090, -0.018), (1.66, 0.020, 0.040, 0.040, -0.014)]
    if p.level:
        line = [line[i] for i in ((0, 2, 3, 5, 7, 9, 10, 12), (0, 3, 6, 9, 12))[p.level - 1]]
    rings = [ring(0, y, z, w, up, down, n, 0.9) for y, w, up, down, z in line]
    dark = {0: 4, 1: 3, 2: 2}[p.level]
    loft(p, rings[:dark], plain(p, "night", 0.1))
    loft(p, rings[dark - 1:], camo(p, 0.5), "dark" if p.level < 2 else None)
    if p.level < 2:
        p.tube((0, -2.0 + 0.04, -0.055), (0, -1.79, -0.055), 0.007, "steel", (5, 3, 3)[p.level], "steel")


def build(sheet, level):
    p = Part(sheet, level)
    fine, shown = level == 0, level < 2
    body(p)
    canopy(p)
    for s in (-1, 1):
        intake(p, s)
        nozzle(p, s)
        up = (0, 0, 1)
        # Where on the strip each piece is cut, so that green, brown and black all show on both sides.
        on_glove, on_wing, on_tail = (0.44, 0.74, 0.38) if s > 0 else (0.66, 0.60, 0.68)
        # Fixed glove, then the wing that turns in it, spread to 32 degrees of sweep.
        glove = Plate(p, ((s * 0.12, -0.56, 0.085), (s * 0.12, 0.74, 0.085), 0.090), ((s * 0.56, 0.02, 0.085), (s * 0.56, 0.60, 0.085), 0.062), up, shift=on_glove, cap=shown)
        wing = Plate(p, ((s * 0.50, 0.00, 0.085), (s * 0.50, 0.50, 0.085), 0.050), ((s * 1.63, 0.70, 0.045), (s * 1.63, 0.94, 0.045), 0.018), up, shift=on_wing)
        tail = Plate(p, ((s * 0.20, 1.12, -0.03), (s * 0.20, 1.64, -0.03), 0.040), ((s * 0.86, 1.62, -0.055), (s * 0.86, 1.86, -0.055), 0.014), up, shift=on_tail)
        if shown:
            for side in (1, -1)[:2 - level]:
                glove.patch(p, 0.80, 0.98, 0.86, 0.985, "dark", side)  # slot the wing slides into
                wing.patch(p, 0.745, 0.775, 0.08, 0.96, "dark", side)  # flaps
        if fine:
            for side in (1, -1):
                wing.patch(p, 0.085, 0.10, 0.08, 0.97, "dark", side)  # slats
                wing.patch(p, 0.775, 0.99, 0.50, 0.507, "dark", side)
                tail.patch(p, 0.10, 0.12, 0.05, 0.95, "dark", side)
            for k in range(3):  # spoilers
                wing.patch(p, 0.60, 0.72, 0.14 + 0.13 * k, 0.25 + 0.13 * k, "olive", 1, 0.2 * k)
            p.drum(s * 0.52, 0.16, 0.112, 0.121, 0.045, "steel", cap="steel", sides=10)  # pivot
            wing.patch(p, 0.12, 0.34, 0.965, 0.995, "brass", 1)  # wing-tip light
        # What it carries.
        tank(p, s * 0.74, 0.16, -0.125)
        pylon(p, s * 0.74, 0.12, 0.46, 0.066, -0.05)
        if shown:
            for d in (-0.052, 0.052):
                bomb(p, s * (1.08 + d), 0.52, -0.075)
            if fine:
                p.box(s * 1.08 - 0.06, 0.40, s * 1.08 + 0.06, 0.66, -0.045, -0.018, "steel", top="steel", below=True)
        else:
            bomb(p, s * 1.08, 0.52, -0.065, 1.35)
        pylon(p, s * 1.08, 0.40, 0.66, 0.056, -0.03 if fine else -0.05)
        for y in (-0.12, 0.42):
            bomb(p, s * 0.115, y, -0.262, 1.15, fine)
        if fine:
            pylon(p, s * 0.115, -0.22, 0.02, -0.15, -0.215, 0.03)
            pylon(p, s * 0.115, 0.32, 0.56, -0.15, -0.215, 0.03)
        if shown:
            # Small fins under the tail.
            Plate(p, ((s * 0.17, 0.98, -0.11), (s * 0.17, 1.36, -0.11), 0.018), ((s * 0.23, 1.16, -0.25), (s * 0.23, 1.36, -0.25), 0.010), (s * 0.92, 0, 0.39), top="camo", under="camo", shift=0.7)
    # Jammer under the left wing, missile under the right one.
    if shown:
        spindle(p, -1.37, 0.66, -0.045, [(-0.30, 0), (-0.27, 0.030), (-0.20, 0.040), (0.22, 0.040), (0.29, 0.020)], "grey", (8, 5)[level], 0.2, 0.1, "dark")
        missile(p, 1.37, 0.64, -0.03)
        for x in (-1.37, 1.37):
            pylon(p, x, 0.60, 0.80, 0.046, -0.012, 0.018)
    if fine:
        # Targeting pod below the right intake, its glass eye forward.
        spindle(p, 0.27, -0.22, -0.235, [(-0.24, 0.018), (-0.20, 0.036), (0.18, 0.036), (0.27, 0.0)], "grey", 8, 0.2, 0.6)
        facing(p, ring(0.27, -0.46, -0.235, 0.018, 0.018, 0.018, 6), [p.sheet.uv("canopy", 0.03 + 0.01 * k, 0.4) for k in range(6)], (0, -1, 0))
        pylon(p, 0.27, -0.34, -0.12, -0.13, -0.20)
    # The fin, with a fillet running up to it from the spine.
    fin = Plate(p, ((0, 0.84, 0.10), (0, 1.56, 0.08), 0.050), ((0, 1.44, 0.76), (0, 1.76, 0.76), 0.018), (1, 0, 0), top="camo", under="camo", shift=0.42)
    if shown:
        fillet = [(0, 0.40, 0.165), (0, 1.02, 0.12), (0, 1.02, 0.285)]
        for s in (-1, 1):
            points = [fillet[0], (s * 0.022, 1.02, 0.12), (0, 1.02, 0.295)]
            facing(p, points, [p.sheet.uv("camo", 0.36 + q[1] * 0.085, 0.4 + q[2]) for q in points], (s, 0, 0))
        for side in (1, -1):
            fin.patch(p, 0.745, 0.775, 0.10, 0.80, "dark", side)  # rudder
            fin.patch(p, 0.38, 0.66, 0.62, 0.70, "dark", side)  # one plain bar
        spindle(p, 0, 1.62, 0.775, [(-0.20, 0.0), (-0.12, 0.022), (0.12, 0.022), (0.18, 0.012)], "grey", (6, 4)[level], 0.2, 0.3, "dark")  # warning receiver
    if fine:
        p.tube((0.125, -1.24, 0.055), (0.135, -0.94, 0.075), 0.013, "steel", 5, "steel")  # refuelling probe, folded
        p.quad([(-0.139, -0.62, -0.10), (-0.127, -0.92, -0.10), (-0.135, -0.92, -0.075), (-0.147, -0.62, -0.075)], "dark", 0.1)  # gun trough
        Plate(p, ((0, 0.02, 0.165), (0, 0.16, 0.165), 0.012), ((0, 0.10, 0.235), (0, 0.16, 0.235), 0.006), (1, 0, 0), top="olive", under="olive")  # aerials
        Plate(p, ((0, -0.72, -0.17), (0, -0.60, -0.17), 0.012), ((0, -0.66, -0.25), (0, -0.60, -0.25), 0.006), (1, 0, 0), top="sky")
        for s in (-1, 1):
            p.tube((s * 0.09, -1.42, -0.03), (s * 0.115, -1.47, -0.035), 0.005, "steel", 3)  # air data probes
    return p.done()
