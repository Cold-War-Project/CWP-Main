"""The model army_air_wartime, a piston fighter-bomber of 1946 to 1955, built by tools/3d/army.py.

Radial engine in a round cowl, four-blade propeller, bubble canopy, low tapered wing with dihedral. Rockets and drop
tanks reach out in front of the wing, because players look down on it. No marking but dull red on spinner and fin."""
from army import *

RED = ("missile", 0.298, 0.308)  # the red band of the missile strip, used as plain paint
TEXEL = 6.4  # units to one repeat of the silver strip, for square texels

# Fuselage behind the cowl: y, half width, top, bottom, height of the widest point
BODY = [(-1.04, 0.245, 0.245, -0.255, 0.00), (-0.75, 0.236, 0.250, -0.278, -0.01), (-0.42, 0.226, 0.256, -0.290, -0.02),
        (-0.08, 0.214, 0.252, -0.282, -0.02), (0.32, 0.186, 0.236, -0.248, 0.00), (0.75, 0.142, 0.206, -0.180, 0.03),
        (1.18, 0.092, 0.172, -0.100, 0.06), (1.52, 0.050, 0.145, -0.020, 0.08), (1.76, 0.014, 0.120, 0.055, 0.09), (1.80, 0.0, 0.09, 0.09, 0.09)]
COWL = [(-1.545, 0.200), (-1.525, 0.232), (-1.45, 0.258), (-1.32, 0.270), (-1.12, 0.274), (-1.00, 0.292)]
# Wing and tail surfaces: distance out, leading edge y, height, chord, thickness to chord
WING = [(0.10, -0.68, -0.175, 1.00, 0.15), (0.28, -0.625, -0.165, 0.90, 0.14), (0.75, -0.585, -0.120, 0.80, 0.13), (1.20, -0.53, -0.072, 0.65, 0.12),
        (1.50, -0.46, -0.042, 0.49, 0.11), (1.64, -0.385, -0.028, 0.33, 0.10), (1.70, -0.29, -0.022, 0.13, 0.08)]
TAIL = [(0.02, 1.26, 0.115, 0.50, 0.10), (0.30, 1.33, 0.125, 0.40, 0.10), (0.54, 1.41, 0.133, 0.27, 0.09), (0.63, 1.50, 0.136, 0.12, 0.08)]
FIN = [(0.15, 0.62, 0.0, 1.17, 0.035), (0.235, 1.13, 0.0, 0.67, 0.09), (0.44, 1.27, 0.0, 0.52, 0.09), (0.59, 1.38, 0.0, 0.38, 0.09), (0.67, 1.50, 0.0, 0.20, 0.08)]
# Section of a wing at each level: share of the chord, height; upper side, lower side
SECTION = (([(0, 0), (0.04, 0.30), (0.16, 0.54), (0.35, 0.62), (0.72, 0.33), (1, 0)], [(0, 0), (0.05, -0.22), (0.35, -0.38), (0.72, -0.20), (1, 0)]),
           ([(0, 0), (0.10, 0.48), (0.35, 0.62), (1, 0)], [(0, 0), (0.35, -0.38), (1, 0)]),
           ([(0, 0), (0.35, 0.62), (1, 0)], [(0, 0), (1, 0)]))


def pick(rows, level, far):
    """Fewer stations further away; far lists the ones level 2 keeps."""
    return rows if level == 0 else [rows[i] for i in far] if level == 2 else [r for i, r in enumerate(rows) if i in (0, len(rows) - 1) or i % 2 == 0 or len(rows) < 6]


def out(p, points, uvs, inside, turn=False):
    """A face that looks away from the point inside, or towards it with turn."""
    q = np.array(points, float)
    normal = sum((np.cross(b - q[0], c - q[0]) for b, c in zip(q[1:], q[2:])), np.zeros(3))
    if (normal @ (q.mean(0) - np.array(inside, float)) < 0) != turn:
        points, uvs = points[::-1], uvs[::-1]
    p.face(points, uvs)


def hull(p, rows, strip, sides, turn=False, at=(0.0, 0.0), length=TEXEL):
    """Round body along y through rows of (y, half width, top, bottom, widest height); strip may depend on (y, height 1 to -1)."""
    x0, z0 = at
    ring = [(math.cos(2 * math.pi * k / sides), math.sin(2 * math.pi * k / sides)) for k in range(sides)]
    spot = lambda r, c, s: (x0 + r[1] * c, r[0], z0 + r[4] + (r[2] - r[4] if s > 0 else r[4] - r[3]) * s)
    for a, b in zip(rows, rows[1:]):
        for (c0, s0), (c1, s1) in zip(ring, ring[1:] + ring[:1]):
            name = strip((a[0] + b[0]) / 2, (s0 + s1) / 2) if callable(strip) else strip
            t0, t1 = (1 - math.asin(min(abs(s), 1)) / (math.pi / 2) for s in (s0, s1))
            pts, uvs = [], []
            for r, c, s, t in ((a, c0, s0, t0), (a, c1, s1, t1), (b, c1, s1, t1), (b, c0, s0, t0)):
                q = spot(r, c, s)
                if pts and max(abs(u - v) for u, v in zip(q, pts[-1])) < 1e-6:
                    continue  # the point of a nose or tail
                pts.append(q)
                uvs.append(p.sheet.uv(name[0], name[1] + (name[2] - name[1]) * t, 0.5) if isinstance(name, tuple) else p.sheet.uv(name, r[0] / length, t))
            if len(pts) > 3 and max(abs(u - v) for u, v in zip(pts[0], pts[-1])) < 1e-6:
                pts, uvs = pts[:-1], uvs[:-1]
            out(p, pts, uvs, (x0, (a[0] + b[0]) / 2, z0 + (a[4] + b[4]) / 2), turn)


def round_rows(rows, z=0.0):
    return [(y, r, z + r, z - r, z) for y, r in rows]


def spot(row, c, h, side, upright=False):
    x, y, z, chord, thick = row
    return (h * thick * chord * side, y + c * chord, x) if upright else (side * x, y + c * chord, z + h * thick * chord)


def surface(p, rows, side=1, upright=False, top=None):
    """Wing, tailplane or fin through its rows; what lies further out than 0.44 takes the paint top."""
    halves = SECTION[p.level] if not upright else (SECTION[p.level][0], [(c, -h) for c, h in SECTION[p.level][0]])  # the fin is alike on both sides
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        middle = tuple((np.array(spot(a, 0.4, 0, side, upright)) + np.array(spot(b, 0.4, 0, side, upright))) / 2)
        for line in halves:
            for (c0, h0), (c1, h1) in zip(line, line[1:]):
                pts = [spot(a, c0, h0, side, upright), spot(a, c1, h1, side, upright), spot(b, c1, h1, side, upright), spot(b, c0, h0, side, upright)]
                share = lambda c: c / 0.35 if c1 <= 0.351 else (c - 0.35) / 0.65 if c0 >= 0.349 else c  # the strip twice across the chord, for sharper panels
                if top and a[0] >= 0.44:
                    uvs = [p.sheet.uv(top[0], top[1] + (top[2] - top[1]) * c, 0.5) for c in (c0, c1, c1, c0)]
                else:
                    uvs = [p.sheet.uv("silver", r[0] / TEXEL + 0.31, share(c)) for r, c in ((a, c0), (a, c1), (b, c1), (b, c0))]
                normal_from = (middle[0], (pts[0][1] + pts[1][1] + pts[2][1] + pts[3][1]) / 4, middle[2])
                out(p, pts, uvs, normal_from)
    end = [spot(rows[-1], c, h, side, upright) for c, h in halves[0] + halves[1][-2:0:-1]]
    if len(end) > 2:
        out(p, end, [p.sheet.uv("silver", 0.02 * q[1], 0.5) for q in end], spot(rows[-2], 0.5, 0, side, upright))


def between(rows, x):
    """The row at any distance out."""
    for a, b in zip(rows, rows[1:]):
        if a[0] <= x <= b[0]:
            t = (x - a[0]) / (b[0] - a[0])
            return tuple(u + (v - u) * t for u, v in zip(a, b))


def groove(p, rows, side, a, b, upright=False, wide=0.007, lift=0.003, strip="dark"):
    """Dark gap round a flap or aileron on the upper side, from (out, chord share) a to b."""
    high = lambda c: np.interp(c, *zip(*SECTION[p.level][0]))
    stops = [a] + ([(r[0], a[1]) for r in rows if a[0] < r[0] < b[0]] if a[1] == b[1] else []) + [b]
    for u, v in zip(stops, stops[1:]):
        q, r = (np.array(spot(between(rows, w[0]), w[1], high(w[1]), side, upright)) for w in (u, v))
        up = np.array((side, 0, 0) if upright else (0, 0, 1.0)) * lift
        along = (r - q) / np.linalg.norm(r - q)
        off = np.cross(along, up / lift) * wide / 2
        pts = [tuple(w + up) for w in (q - off, q + off, r + off, r - off)]
        out(p, pts, [p.sheet.uv(strip, s, t) for s, t in ((0, 0), (0, 1), (0.1, 1), (0.1, 0))], tuple(q - up * 20))


def propeller(p):
    """Four still, twisted blades with yellow tips."""
    y, rows = -1.615, [(0.07, 0.030, 62), (0.20, 0.052, 50), (0.42, 0.062, 34), (0.57, 0.050, 26), (0.635, 0.022, 22)]
    if p.level:
        rows = [rows[i] for i in ((0, 2, 3, 4) if p.level == 1 else (0, 2, 4))]
    for k in range(4):
        a = math.radians(24 + 90 * k)
        u, v = np.array((math.cos(a), 0, math.sin(a))), np.array((-math.sin(a), 0, math.cos(a)))
        line = []
        for r, w, pitch in rows:
            e = math.radians(pitch)
            d = (v * math.cos(e) + np.array((0, 1.0, 0)) * math.sin(e)) * w
            line.append((np.array((0, y, 0)) + u * r - d, np.array((0, y, 0)) + u * r + d))
        for i, ((a0, a1), (b0, b1)) in enumerate(zip(line, line[1:])):
            tip = i == len(line) - 2 and p.level < 2
            back = np.cross(a1 - a0, b0 - a0)
            back *= -0.004 / np.linalg.norm(back)
            for tri in ((a0, a1, b1), (a0, b1, b0)):  # both sides cut along the same diagonal: a twisted blade would cross itself
                uvs = [p.sheet.uv("brass" if tip else "dark", 0.1 * k, 0.5) for k in range(3)]
                p.face([tuple(q) for q in tri], uvs)
                p.face([tuple(q + back) for q in tri[::-1]], uvs)
    sides = (12, 8, 6)[p.level]
    hull(p, round_rows([(-1.80, 0.0), (-1.775, 0.040), (-1.71, 0.074), (-1.60, 0.096), (-1.55, 0.098)] if p.level == 0 else [(-1.80, 0.0), (-1.71, 0.074), (-1.55, 0.098)]), RED, sides)


def engine(p, sides):
    """Cowl with a lip, the cylinders inside, cooling flaps and the exhausts below them."""
    glare = lambda y, h: "night" if h > 0.68 and y > -1.48 else RED if y < -1.48 else "silver"
    hull(p, round_rows(pick(COWL, p.level, (0, 2, 5))), glare, sides)
    deep = -1.42 if p.level < 2 else COWL[0][0]
    if p.level < 2:
        hull(p, round_rows([(COWL[0][0], COWL[0][1]), (deep, 0.205)]), "steel", sides, turn=True)
    back = [(0.205 * math.cos(2 * math.pi * k / sides), deep, 0.205 * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
    out(p, back, [p.sheet.uv("dark", q[0], 0.5 + q[2]) for q in back], (0, 0, 0))
    # step from the flaps down to the fuselage, seen from behind
    hull(p, [(COWL[-1][0], 0.292, 0.292, -0.292, 0.0), (COWL[-1][0] + 0.001, 0.240, 0.240, -0.250, 0.0)], "steel", sides)
    if p.level < 2:
        n = (9, 7)[p.level]
        for k in range(n):
            a = 2 * math.pi * (k + 0.25) / n
            c, s = math.cos(a), math.sin(a)
            p.tube((0.08 * c, -1.455, 0.08 * s), (0.19 * c, -1.455, 0.19 * s), 0.034 if p.level == 0 else 0.042, "steel", 5 if p.level == 0 else 3)
    if p.level == 0:
        for k in range(sides):  # gaps between the cooling flaps
            a = 2 * math.pi * (k + 0.5) / sides
            c, s, w = math.cos(a), math.sin(a), 0.005
            f = math.cos(math.pi / sides) + 0.008
            pts = [((r * f) * c + e * s, y, (r * f) * s - e * c) for r, y, e in ((0.274, -1.12, w), (0.274, -1.12, -w), (0.292, -1.0, -w), (0.292, -1.0, w))]
            out(p, pts, [p.sheet.uv("dark", 0.1 * i, 0.5) for i in range(4)], (0, -1.06, 0))
    if p.level < 2:
        for s in (-1, 1):
            for z, x in ((-0.150, 0.215), (-0.075, 0.248))[:2 - p.level]:
                p.tube((s * x, -1.02, z), (s * (x + 0.030), -0.84, z - 0.02), 0.026, "dark", 6 if p.level == 0 else 3, "dark")
    if p.level == 2:
        return
    # Air intake under the chin
    rows = [(-1.40, 0.075, -0.205, -0.330, -0.26), (-1.34, 0.090, -0.200, -0.352, -0.26), (-0.95, 0.090, -0.200, -0.345, -0.26), (-0.55, 0.030, -0.240, -0.290, -0.26)]
    n = 8
    hull(p, rows, "silver", n)
    y, w, top, low, z = rows[0]
    mouth = [(w * math.cos(2 * math.pi * k / n), y, z + (top - z) * math.sin(2 * math.pi * k / n)) for k in range(n)]
    out(p, mouth, [p.sheet.uv("dark", q[0], 0.5) for q in mouth], (0, 0, z))


def canopy(p):
    """Bubble of tinted glass with a framed windscreen, and the rail it slides on."""
    rows = [(-0.52, 0.095, 0.262), (-0.36, 0.140, 0.395), (-0.22, 0.156, 0.440), (-0.02, 0.156, 0.446), (0.18, 0.128, 0.400), (0.34, 0.078, 0.320), (0.47, 0.018, 0.232)]
    rows = pick(rows, p.level, (0, 2, 4, 6))
    n, foot = (10, 6, 4)[p.level], 0.200
    arc = [(math.cos(math.pi * k / n), math.sin(math.pi * k / n)) for k in range(n + 1)]
    at = lambda r, c, s, more=0.0: ((r[1] + more) * c, r[0], foot + (r[2] + more - foot) * s)
    for a, b in zip(rows, rows[1:]):
        for (c0, s0), (c1, s1) in zip(arc, arc[1:]):
            pts = [at(a, c0, s0), at(a, c1, s1), at(b, c1, s1), at(b, c0, s0)]
            # one single pane of the strip, so that no painted frame crosses the bubble
            uvs = [p.sheet.uv("canopy", 0.012 + 0.10 * (r[0] + 0.52), 1 - s) for r, s in ((a, s0), (a, s1), (b, s1), (b, s0))]
            out(p, pts, uvs, (0, (a[0] + b[0]) / 2, 0.1))
    if p.level == 2:
        return
    bow = (-0.30, *(np.interp(-0.30, [r[0] for r in rows], [r[i] for r in rows]) for i in (1, 2)))
    line = [at(bow, c, s, 0.006) for c, s in arc]
    for a, b in zip(line, line[1:]):
        p.tube(a, b, 0.010, "silver", 4 if p.level == 0 else 3)
    if p.level == 0:
        for k in (3, 7):  # posts of the flat windscreen
            p.tube(at(rows[0], *arc[k], 0.004), at(rows[1], *arc[k], 0.004), 0.008, "silver", 4)
        for s in (-1, 1):
            rail = [(s * 0.168, -0.30, 0.222), (s * 0.170, -0.02, 0.222), (s * 0.140, 0.24, 0.222)]
            for a, b in zip(rail, rail[1:]):
                p.tube(a, b, 0.011, "steel", 4)
        p.tube((0, 0.60, 0.21), (0, 0.64, 0.40), 0.007, "steel", 4)  # mast and wire of the radio
        p.tube((0, 0.64, 0.395), (0, 1.50, 0.655), 0.0025, "dark", 3)


def rocket(p, x, y, z):
    if p.level == 2:
        p.tube((x, y - 0.30, z), (x, y + 0.26, z), 0.026, "olive", 3)
        return
    n = 6 if p.level == 0 else 3
    r = 0.025 if p.level == 0 else 0.030
    p.tube((x, y - 0.20, z), (x, y + 0.28, z), r, "olive", n, "dark")
    hull(p, [(yy, w, z + w, z - w, z) for yy, w in ((y - 0.34, 0.0), (y - 0.27, 0.027), (y - 0.18, 0.030), (y - 0.17, 0.02))[:4 if p.level == 0 else 3]], "steel", max(n, 4), at=(x, 0))
    if p.level == 0:
        for a in (45, 135):
            c, s = 0.062 * math.cos(math.radians(a)), 0.062 * math.sin(math.radians(a))
            p.sheet2([(x - c, y + 0.17, z - s), (x - c, y + 0.27, z - s), (x + c, y + 0.27, z + s), (x + c, y + 0.17, z + s)], "steel", 0.05)
        p.tube((x, y - 0.02, z), (x, y - 0.02, z + 0.07), 0.012, "steel", 4)


def tank(p, x, z):
    """Drop tank on its pylon."""
    rows = [(-1.02, 0.0), (-0.98, 0.040), (-0.88, 0.078), (-0.70, 0.098), (-0.42, 0.098), (-0.18, 0.070), (0.02, 0.022), (0.05, 0.0)]
    if p.level:
        rows = [rows[i] for i in ((0, 2, 3, 4, 7) if p.level == 1 else (0, 2, 4, 7))]
    hull(p, round_rows(rows), "silver", (10, 8, 4)[p.level], at=(x, z))
    if p.level < 2:
        p.box(x - 0.018, -0.62, x + 0.018, -0.34, z + 0.08, z + 0.16, "steel")
    if p.level == 0:
        for y in (-0.70, -0.42):  # its straps
            hull(p, round_rows([(y - 0.012, 0.101), (y + 0.012, 0.101)]), "dark", 10, at=(x, z))


def build(sheet, level):
    p = Part(sheet, level)
    sides = (16, 12, 8)[level]
    engine(p, sides)
    glare = lambda y, h: "night" if h > 0.68 and y < -0.42 else "silver"
    hull(p, pick(BODY, level, (0, 3, 6, 9)), glare, sides)
    canopy(p)
    propeller(p)
    wing, tail, fin = pick(WING, level, (0, 2, 4, 6)), pick(TAIL, level, (0, 2)), pick(FIN, level, (1, 2, 4))
    if level == 2:
        fin[0] = (0.10, *fin[0][1:])  # without its long root the fin must reach down into the tail
    surface(p, fin, upright=True, top=RED)
    for s in (-1, 1):
        surface(p, wing, s)
        surface(p, tail, s)
        tank(p, s * 0.52, -0.315)
        for x in (0.80, 0.97, 1.14, 1.31)[::1 if level < 2 else 2]:
            row = between(WING, x)
            rocket(p, s * x, row[1] + 0.10, row[2] - 0.115)
        if level == 2:
            continue
        for x in (0.60, 0.68, 0.76)[:3 if level == 0 else 2]:
            row = between(WING, x)
            p.tube((s * x, row[1] - 0.17, row[2]), (s * x, row[1] + 0.03, row[2]), 0.012, "dark", 5 if level == 0 else 3, "dark" if level == 0 else None)
        # flap and aileron, elevator, rudder
        for a, b in (((0.30, 0.72), (1.48, 0.72)), ((0.30, 0.72), (0.30, 0.98)), ((0.88, 0.72), (0.88, 0.98)), ((1.48, 0.72), (1.48, 0.98)))[:4 if level == 0 else 1]:
            groove(p, wing, s, a, b, wide=0.010 if level == 0 else 0.016, lift=0.003 if level == 0 else 0.006)
        if level == 0:
            for a, b in ((0.18, 0.35), (0.35, 0.70)):  # rough paint where the crew walks
                groove(p, wing, s, (0.33, a), (0.33, b), wide=0.10, lift=0.004, strip="night")
            groove(p, tail, s, (0.08, 0.60), (0.58, 0.60))
            groove(p, fin, s, (0.20, 0.72), (0.62, 0.72), upright=True)
    if level == 0:
        p.tube((1.52, -0.68, -0.05), (1.52, -0.42, -0.04), 0.004, "steel", 4)  # pitot tube
    return p.done()
