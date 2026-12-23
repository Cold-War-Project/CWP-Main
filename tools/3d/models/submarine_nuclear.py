"""The model submarine_nuclear, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *
from models.submarine_attack import cut, fin, person

R, AXIS = 0.37, -0.11  # radius and height of the round hull
FORE, AFT = -2.50, 0.75  # where the bow dome and the long taper of the stern begin
BOOT, WET = 0.052, -0.030  # upper edge of the wet band at the waterline; below WET nothing is seen
WALK = (-2.10, 2.24)  # ends of the walkway
NOSE = [FORE - 0.65 * u for u in (0.22, 0.42, 0.60, 0.75, 0.87, 0.955, 1)]
STATIONS = ([2.88, 2.55, 2.24, 2.00, 1.75, 1.45, 1.10, AFT, WALK[0], FORE] + NOSE,
            [2.88, 2.60, 2.24, 1.80, 1.30, AFT, WALK[0], FORE] + NOSE[1:],
            [2.88, 1.80, AFT, WALK[0], FORE, NOSE[2], NOSE[4], NOSE[6]])
# Outline of the sail: share of its length, of half its breadth
FOIL = ((0, 0), (0.012, 0.36), (0.045, 0.64), (0.12, 0.88), (0.27, 1), (0.50, 0.97), (0.72, 0.73), (0.89, 0.35), (1, 0))
FOILS = (FOIL, tuple(FOIL[i] for i in (0, 2, 3, 5, 7, 8)), tuple(FOIL[i] for i in (0, 3, 6, 8)))
# Rings of the sail: how far outside the wall, height (above the hull in FILLET), front, back, half breadth
FILLET = ((0.150, -0.006, -1.52, -0.12, 0.142), (0.085, 0.010, -1.52, -0.12, 0.142), (0.038, 0.040, -1.51, -0.13, 0.142), (0.010, 0.090, -1.50, -0.14, 0.141))
WALLS = ((0, 0.420, -1.475, -0.17, 0.138), (0, 0.525, -1.425, -0.24, 0.128), (-0.010, 0.566, -1.405, -0.27, 0.126), (-0.030, 0.592, -1.385, -0.29, 0.124), (-0.052, 0.603, -1.37, -0.31, 0.123))
TOP = WALLS[-1][1]


# Hull

def radius(y):
    if y < FORE:
        return R * math.sqrt(max(1 - ((FORE - y) / 0.65) ** 2.25, 0))
    return R * (1 - 0.77 * max((y - AFT) / (2.88 - AFT), 0) ** 1.75)


def on_hull(a, y, out=0.0):
    """Point at the angle a from the top, positive to port; the walkway is flat."""
    r = radius(y) + out
    return (r * math.sin(a), y, AXIS + r * math.cos(max(abs(a), lane(y))))


def lane(y):
    """Angle from the top to the edge of the walkway."""
    return min(0.088 / max(radius(y), 1e-6), 0.42)


def deck_at(y):
    return AXIS + radius(y) * math.cos(lane(y))


def smooth_hull(p, level):
    """Body of revolution without a casing. The skin is cut along the waterline, so that the paint changes in a straight line."""
    uv, steps, ribs, s = p.sheet.uv, (5, 4, 2)[level], [], 0
    ys = STATIONS[level]
    for i, y in enumerate(ys):
        r, a = radius(y), lane(y)
        if i:
            s += math.dist((y, r), (ys[i - 1], radius(ys[i - 1]))) * 0.2
        turns = [a + (1.43 - a) * k / steps for k in range(steps + 1)] + [2.3]
        ribs.append([(*on_hull(t, y), s, min(0.32 + (t - a) * r * 1.45, 1)) for t in turns])

    def skin(ring):
        for part, strip in ((cut(ring, BOOT, 1), "sub"), (cut(cut(ring, BOOT, -1), WET, 1), "boot"), (cut(ring, WET, -1), "boot")):
            part = [q for q, w in zip(part, part[1:] + part[:1]) if math.dist(q[:3], w[:3]) > 2e-5]
            if len(part) > 2:
                p.face([q[:3] for q in part], [uv(strip, q[3], q[4] if strip == "sub" else min((BOOT - q[2]) * 4.6, 1)) for q in part])
    other = lambda q: (-q[0], *q[1:])
    for a, b in zip(ribs, ribs[1:]):  # b lies nearer the bow
        for i in range(len(a) - 1):
            quad = [a[i], b[i], b[i + 1], a[i + 1]]
            skin(quad)
            skin([other(q) for q in quad[::-1]])
        top = [other(b[0]), b[0], a[0], other(a[0])]
        if WALK[0] - 0.01 < b[0][1] and a[0][1] < WALK[1] + 0.01:
            p.face([q[:3] for q in top], [uv("nonskid", q[1] * 0.11, 0.5 + q[0] * 5) for q in top])
        else:
            skin([(*q[:4], 0.5 + q[0] * 1.45) for q in top])
        if b[0][1] > FORE - 0.1:
            (xa, ya, za), (xb, yb, zb) = a[-1][:3], b[-1][:3]
            p.panel([(xb, yb, zb), (-xb, yb, zb), (-xa, ya, za), (xa, ya, za)], "boot", rows=(0.5, 1))


def tube(p, x, z, profile, n, half=math.pi):
    """Body of revolution along y. profile: (y, radius, strip up to the next point), wound so that rising y faces out.
    half is the angle from the top at which the skin ends."""
    turns = [-half + 2 * half * k / n for k in range(n + 1)]
    rings = [[(x + r * math.sin(t), y, z + r * math.cos(t)) for t in turns] for y, r, _ in profile]
    along = 0
    for a, b, (ya, ra, strip), (yb, rb, _) in zip(rings, rings[1:], profile, profile[1:]):
        step = math.dist((ya, ra), (yb, rb)) * 0.25
        for k in range(n):
            quad = [(a[k], along, k), (a[k + 1], along, k + 1), (b[k + 1], along + step, k + 1), (b[k], along + step, k)]
            quad = [q for q, w in zip(quad, quad[1:] + quad[:1]) if math.dist(q[0], w[0]) > 1e-6]
            if len(quad) > 2:
                p.face([q[0] for q in quad], [p.sheet.uv(strip, u, (0.66 if strip == "sub" else 0.5) - (0.32 if strip == "sub" else 0.48) * math.cos(turns[k])) for _, u, k in quad])
        along += step


# Stern, sail

def stern(p, level):
    """Rudders and planes set as a cross, end plates, the pod of the towed array, and the ring of the pump jet."""
    fin(p, ((0, 2.34, -0.06), (0, 2.83, -0.06)), ((0, 2.58, 0.425), (0, 2.88, 0.425)), 0.062)
    if level < 2:
        shape = ((2.44, 0, "sub"), (2.465, 0.022, "sub"), (2.54, 0.036, "sub"), (2.86, 0.036, "sub"), (3.02, 0.017, "dark"), (3.02, 0, "dark"))
        tube(p, 0, 0.435, shape if level == 0 else [shape[i] for i in (0, 2, 3, 5)], (10, 5)[level])
    for s in (-1, 1):
        if level < 2:
            fin(p, ((s * 0.10, 2.38, AXIS), (s * 0.08, 2.80, AXIS)), ((s * 0.445, 2.58, AXIS), (s * 0.445, 2.84, AXIS)), 0.050)
            fin(p, ((s * 0.450, 2.52, -0.22), (s * 0.450, 2.88, -0.22)), ((s * 0.450, 2.62, 0.080), (s * 0.450, 2.87, 0.080)), 0.030)
    if level == 0:
        tube(p, 0, AXIS, ((2.93, 0.07, "dark"), (2.93, 0.160, "dark"), (2.85, 0.172, "steel"), (2.91, 0.192, "sub"), (3.10, 0.150, "dark"), (3.00, 0.142, "grille"), (3.00, 0.06, "dark")), 7, 1.6)
        tube(p, 0, AXIS, ((2.88, 0.085, "dark"), (3.15, 0, "dark")), 7)
    else:
        tube(p, 0, AXIS, ((2.85, 0.150, "dark"), (2.90, 0.192, "sub"), (3.10, 0.150, "dark"), (3.15, 0, "dark"))[level - 1:], (7, 3)[level - 1], 1.6)


def tower(p, level):
    """Low, long sail that grows out of the hull in a hollow curve, with a cusp in front and a rounded crown. Returns the port half of its rings."""
    foil = FOILS[level]
    half = len(foil)
    foil = list(foil) + [(u, -x) for u, x in foil[-2:0:-1]]

    def ring(grown, y0, y1, w):
        y0, y1 = y0 - grown * 1.3, y1 + grown * 1.5
        return [(x * (w + grown), y0 + (y1 - y0) * u) for u, x in foil]
    rings = []
    for grown, h, *size in (FILLET, FILLET[::2], FILLET[1:2])[level]:
        rings.append([(x, y, min(AXIS + math.sqrt(radius(y) ** 2 - x * x), deck_at(y)) + h - (0, 0.006, 0.050)[level]) for x, y in ring(grown, *size)])
    for grown, z, *size in (WALLS, (WALLS[0], WALLS[1], WALLS[3], WALLS[4]), (WALLS[1], WALLS[4]))[level]:
        rings.append([(*q, z) for q in ring(grown, *size)])
    middle = rings[-2]
    us, ts = [0], [0.98]
    for a, b in zip(middle, middle[1:] + middle[:1]):
        us.append(us[-1] + math.dist(a, b) * 0.2)
    for a, b in zip(rings, rings[1:]):
        ts.append(ts[-1] - 1.05 * np.mean([math.dist(q, w) for q, w in zip(a, b)]))
    for a, b, t, v in zip(rings, rings[1:], ts, ts[1:]):
        for i in range(len(foil)):
            j = (i + 1) % len(foil)
            p.face([a[i], a[j], b[j], b[i]], [p.sheet.uv("sub", *m) for m in ((us[i], t), (us[i + 1], t), (us[i + 1], v), (us[i], v))])
    slab_top(p, [q[:2] for q in rings[-1]], TOP, "dark" if level == 2 else "nonskid")
    masts(p, level)
    return [r[:half] for r in rings]


# x, y, top, radius of the shaft, strip
MASTS = ((-0.026, -0.925, 1.06, 0.017, "steel"), (0.026, -0.845, 0.96, 0.017, "steel"), (0, -0.735, 0.83, 0.036, "dark"),
         (-0.018, -0.625, 0.90, 0.016, "mast"), (0.010, -0.515, 0.84, 0.018, "steel"))


def masts(p, level):
    """Two photonic masts, snorkel, radar, satellite aerial, whips."""
    n, z = (6, 4, 3)[level], TOP - 0.008
    for x, y, top, r, strip in (MASTS, MASTS, MASTS[:3:2])[level]:
        if level:
            p.cylinder(x, y, z, top, r * 1.25, r * 1.1, n, strip, 0.2, cap="dark")
            continue
        p.cylinder(x, y, z, TOP + 0.026, r + 0.016, r + 0.012, n, "sub", 0.1, cap="dark")
        p.cylinder(x, y, TOP + 0.02, top - 0.03, r, r * 0.9, n, strip, 0.3)
    if level < 2:  # egg of the satellite aerial
        x, y, *_ = MASTS[4]
        rows = ((0.810, 0.020), (0.838, 0.045), (0.885, 0.044), (0.930, 0.014))
        for (za, ra), (zb, rb) in zip(rows[level:], rows[level + 1:]):
            p.cylinder(x, y, za, zb, ra, rb, (8, 6)[level], "white", 0.1, cap="white" if zb > 0.9 else None)
    if level:
        return
    for x, y, top, r, _ in MASTS[:2]:  # sensor heads with their windows
        p.cylinder(x, y, top - 0.085, top - 0.040, r, r + 0.012, 8, "dark", 0.1)
        p.cylinder(x, y, top - 0.040, top, r + 0.012, r * 0.6, 8, "dark", 0.1, cap="steel")
        p.box(x - 0.012, y - r - 0.016, x + 0.012, y, top - 0.066, top - 0.036, "glass", "steel")
    x, y, top, r, _ = MASTS[2]  # snorkel head, exhaust
    p.cylinder(x, y, top - 0.045, top - 0.030, r, r + 0.014, 8, "dark", 0.1)
    p.cylinder(x, y, top - 0.030, top + 0.020, r + 0.014, r + 0.010, 8, "grille", 0.3, cap="steel")
    p.bar((x, y + 0.02, top - 0.075), (x, y + 0.085, top - 0.085), 0.028, "dark", caps=True)
    x, y, top, r, _ = MASTS[3]  # radar
    p.at(x, y, top - 0.03, -28)
    p.box(-0.130, -0.016, 0.130, 0.014, 0, 0.040, "radar", "white")
    p.at()
    for x, y, lean, top in ((0, -0.425, 0.04, 1.00), (0.052, -0.70, 0.02, 0.93)):
        p.bar((x, y, TOP - 0.01), (x, y + lean, top), 0.016, "dark", width_b=0.012)


def bridge(p, rings):
    """Cockpit with its screen, windows round the front of the sail, lights, steps and door."""
    pit = rounded(-1.225, -1.010, 0.135, 0.075, 0.05, 3)
    slab_top(p, pit, TOP + 0.005, "dark")
    shield(p, pit, TOP - 0.004, 0.030, strip="steel", thick=0.012)
    screen = sorted((q for q in pit if q[1] < -1.14), key=lambda q: q[0])
    for a, b in zip(screen, screen[1:]):
        thin(p, [(*a, TOP + 0.024), (*b, TOP + 0.024), (b[0] * 0.9, b[1] + 0.020, TOP + 0.070), (a[0] * 0.9, a[1] + 0.020, TOP + 0.070)], "canopy")
    for x, y, turn in ((-0.032, -1.125, 0), (0.030, -1.065, 150)):
        person(p, x, y, TOP - 0.045, turn, "navy" if turn else "orange")
    p.bar((0, -1.270, TOP - 0.01), (0, -1.270, TOP + 0.075), 0.014, "steel")
    p.box(-0.011, -1.281, 0.011, -1.259, TOP + 0.070, TOP + 0.092, "lamp")

    def wall(y, z):
        rows = [[np.interp(y, [q[1] for q in r], [q[i] for q in r]) for i in (2, 0)] for r in rings[1:]]
        return float(np.interp(z, *zip(*rows)))
    for s in (-1, 1):
        def plate(y0, y1, z0, z1, strip, out=0.004):
            quad = [(s * (wall(y, z) + out), y, z) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))]
            p.panel(quad if s > 0 else [quad[1], quad[0], quad[3], quad[2]], strip)
        for k in range(4):  # steps let into the plating
            plate(-0.67, -0.625, 0.375 + 0.055 * k, 0.388 + 0.055 * k, "dark")
        if s > 0:  # door
            plate(-0.545, -0.455, 0.335, 0.480, "dark")
            plate(-0.538, -0.462, 0.342, 0.473, "sub", 0.007)
        for i, f, g in ((1, 0.10, 0.90), (2, 0.08, 0.92), (3, 0.06, 0.44), (3, 0.54, 0.92)):  # windows
            (a, b), (c, d) = (np.array(rings[j][i:i + 2]) for j in (4, 5))
            at = lambda u, v: (a + (b - a) * u) * (1 - v) + (c + (d - c) * u) * v
            n = np.cross(b - a, c - a)
            quad = [(at(u, v) + n / np.linalg.norm(n) * 0.004) * (s, 1, 1) for u, v in ((f, 0.62), (g, 0.62), (g, 0.95), (f, 0.95))]
            p.panel(quad if s > 0 else [quad[1], quad[0], quad[3], quad[2]], "glass")
        x = s * (wall(-1.12, 0.47) + 0.002)
        p.box(x - 0.012, -1.138, x + 0.012, -1.102, 0.457, 0.483, "red" if s > 0 else "lamp")


# What lies on the hull

def patch(p, a0, y0, a1, y1, out, strip):
    ring = [on_hull(a, y, out) for a, y in ((a0, y0), (a1, y0), (a1, y1), (a0, y1))]
    p.panel(ring if abs(a1 - a0) * R > y1 - y0 else ring[1:] + ring[:1], strip, rows=(0.45, 0.8) if strip == "sub" else (0, 1))


def disc(p, y, r, lift, strip, n=12):
    turns = [2 * math.pi * (k + 0.5) / n for k in range(n)]
    p.face([(r * math.cos(t), y + r * math.sin(t), deck_at(y + r * math.sin(t)) + lift) for t in turns],
           [p.sheet.uv(strip, 0.02 * math.cos(t), 0.5 + 0.4 * math.sin(t)) for t in turns])


def shelter(p, level):
    """Dry deck shelter for divers on the after deck: chamber with a round front and a large door behind."""
    z = deck_at(0.8) + 0.098
    shape = ((0.470, 0, "composite"), (0.484, 0.046, "composite"), (0.525, 0.076, "composite"), (0.590, 0.088, "composite"),
             (1.120, 0.088, "steel"), (1.120, 0.098, "steel"), (1.150, 0.098, "dark"), (1.150, 0.080, "composite"), (1.172, 0.040, "steel"), (1.172, 0, "steel"))
    tube(p, 0, z, [shape[i] for i in (range(10), (0, 2, 3, 6, 9), (0, 3, 6, 9))[level]], (12, 8, 5)[level])
    for y in (0.60, 0.98) if level == 0 else (0.62,):  # cradles
        p.box(-0.070, y, 0.070, y + (0.45 if level else 0.075), deck_at(1.05) - 0.01, z - 0.045, "dark")
    if level:
        return
    tube(p, 0, z, ((0.835, 0.0905, "white"), (0.859, 0.0905, "white")), 12)
    p.cylinder(0, 0.745, z + 0.080, z + 0.104, 0.036, 0.032, 8, "steel", 0.1, cap="dark")
    p.bar((0.088, 1.135, z - 0.05), (0.088, 1.135, z + 0.05), 0.034, "steel", caps=True)  # hinge of the door


def gear(p):
    for i, y in enumerate((-2.440, -2.325, -2.210)):  # vertical launch tubes, two of them open
        for k, a in enumerate((-0.39, -0.13, 0.13, 0.39)):
            w = 0.112
            patch(p, a - w, y - 0.046, a + w, y + 0.046, 0.003, "dark")
            if (i, k) not in ((1, 1), (2, 2)):
                patch(p, a - w + 0.014, y - 0.041, a + w - 0.014, y + 0.041, 0.005, "sub")
                continue
            x, _, z = on_hull(a, y, 0.007)
            turns = [math.pi * j / 4 for j in range(8)]
            p.face([(x + 0.030 * math.cos(t), y + 0.030 * math.sin(t), z - 0.030 * math.cos(t) * math.tan(a) * (abs(a) > 0.3)) for t in turns], [p.sheet.uv("orange", 0.01 * math.cos(t), 0.5 + 0.4 * math.sin(t)) for t in turns])
            p.bar((x, y + 0.046, z - 0.006), (x, y + 0.066, z + 0.074), 0.078, "steel", 0.012, caps=True)
    for y in (-1.885, 1.42):  # escape hatches with the white ring for rescue craft
        for r, lift, strip in ((0.084, 0.004, "white"), (0.063, 0.007, "sub"), (0.040, 0.010, "steel")):
            disc(p, y, r, lift, strip, 14 if r > 0.07 else 10 if r > 0.05 else 7)
    for y in (0.035, 0.395):  # reactor: seams round the hull, bolted plate and hatch
        turns = np.linspace(-1.12, 1.12, 11)
        for a, b in zip(turns, turns[1:]):
            patch(p, a, y, b, y + 0.013, 0.003, "dark")
    for w, lift, strip in ((0.082, 0.004, "dark"), (0.074, 0.007, "sub")):
        p.flat(-w, 0.215 - w * 1.4, w, 0.215 + w * 1.4, deck_at(0.2) + lift, strip)
    disc(p, 0.215, 0.044, 0.010, "steel", 10)
    disc(p, 1.76, 0.040, 0.004, "dark", 10)  # marker buoy
    disc(p, 1.76, 0.034, 0.008, "orange", 10)
    for s in (-1, 1):
        for y in (-2.03, 0.12, 1.95):  # cleats
            x, h = s * 0.076, deck_at(y)
            p.bar((x, y - 0.034, h + 0.010), (x, y + 0.034, h + 0.010), 0.014, "steel", 0.012)
        for y0, y1 in ((-1.52, -0.98), (-0.62, -0.08), (0.62, 1.10)):  # flank arrays
            rim = [on_hull(s * a, y, -0.004) for a, y in ((1.10, y0), (1.10, y1), (0.82, y1), (0.82, y0))]
            face = [on_hull(s * a, y, 0.016) for a, y in ((1.06, y0 + 0.06), (1.06, y1 - 0.06), (0.86, y1 - 0.06), (0.86, y0 + 0.06))]
            for i, quad in enumerate([face] + [[rim[i], rim[(i + 1) % 4], face[(i + 1) % 4], face[i]] for i in range(4)]):
                p.panel(quad if s > 0 else [quad[1], quad[0], quad[3], quad[2]], "dark" if i else "nonskid")
        bow_plane(p, s)
        for size, out, strip in ((1, 0.003, "dark"), (0.80, 0.005, "sub")):  # shutter of the torpedo tubes
            ring = [on_hull(s * (0.98 + 0.075 * size * math.sin(t)), -2.50 - 0.080 * size * math.cos(t), out) for t in np.arange(8) * math.pi / 4]
            p.face(ring[::s], [p.sheet.uv(strip, q[1] * 0.2, 0.6 + q[2]) for q in ring[::s]])
    # Tube of the towed array along the starboard side
    path = [on_hull(-0.62, y, out) for y, out in ((-0.02, -0.02), (0.10, 0.004), (0.75, 0.006), (1.45, 0.006), (2.00, 0.006), (2.30, -0.02))]
    for a, b in zip(path, path[1:]):
        p.bar(a, b, 0.036, "nonskid", 0.030)
    # Deck party on its safety line
    for x, y, turn in ((-0.045, -2.03, 20), (0.030, -0.005, 100), (-0.035, 1.62, 200)):
        person(p, x, y, deck_at(y), turn)
    for x, ys in ((0.080, (0.00, 0.44)), (-0.080, (1.24, 1.56, 1.88))):
        railing(p, [(x, y, deck_at(y) - 0.004) for y in ys], 0.085, 0.16, 1)
        p.bar((x, ys[-1], deck_at(ys[-1]) - 0.004), (x, ys[-1], deck_at(ys[-1]) + 0.085), 0.013, "steel")


def bow_plane(p, s):
    fin(p, (on_hull(s * 1.02, -2.02, -0.03), on_hull(s * 1.02, -1.76, -0.03)), ((s * 0.468, -1.95, 0.092), (s * 0.468, -1.78, 0.092)), 0.040)


def build(sheet, level):
    """Nuclear hunter: long smooth cylinder without a casing, low broad sail faired into it, launch tubes in the bow, divers' chamber aft."""
    p = docks.Part(sheet)
    smooth_hull(p, level)
    rings = tower(p, level)
    stern(p, level)
    shelter(p, level)
    if level == 0:
        bridge(p, rings)
        gear(p)
    elif level == 1:
        for s in (-1, 1):
            bow_plane(p, s)
        patch(p, -0.23, -2.49, 0.23, -2.16, 0.008, "dark")
        for y in (-1.885, 1.42):
            disc(p, y, 0.084, 0.006, "white", 8)
            disc(p, y, 0.058, 0.012, "sub", 6)
    return p, {}
