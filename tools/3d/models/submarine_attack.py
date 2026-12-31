"""The model submarine_attack, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *

R, AXIS, CASING = 0.35, -0.10, 0.035  # radius and height of the round hull; how far the casing deck stands above it
BOOT, WET = 0.034, -0.030  # upper edge of the black band at the waterline; below WET nothing is seen
NOSE = [-2.25 - 0.8 * u for u in (0.30, 0.50, 0.67, 0.80, 0.90, 0.965, 1)]
STATIONS = ([2.86, 2.62, 2.38, 2.14, 1.92, 1.74, 1.56, 1.25, 0.90, 0.0, -1.10, -2.10, -2.24, -2.36] + NOSE,
            [2.86, 2.50, 2.20, 1.92, 1.60, 1.20, 0.80, -2.10, -2.25, NOSE[0], NOSE[1], NOSE[3], NOSE[4], NOSE[5], NOSE[6]],
            [2.86, 2.10, 1.10, -2.10, NOSE[2], NOSE[4], NOSE[6]])
FOIL = ((0, 0), (0.010, 0.32), (0.05, 0.62), (0.14, 0.87), (0.32, 1), (0.55, 0.90), (0.79, 0.50), (1, 0))  # share of length, of half the breadth
FOILS = (FOIL, tuple(FOIL[i] for i in (0, 2, 4, 6, 7)), tuple(FOIL[i] for i in (0, 3, 5, 7)))


# Hull

def radius(y):
    if y < -2.25:
        return R * max(1 - ((-2.25 - y) / 0.8) ** 2.8, 0) ** 0.50
    return R * (1 - 0.84 * max((y - 0.9) / 1.96, 0) ** 1.9)


def casing(y):
    """1 where the casing has its full height, 0 where it has sunk into the round hull."""
    t = min(max((y + 2.62) / 0.42, 0), max((2.30 - y) / 0.80, 0), 1)
    return t * t * (3 - 2 * t)


def section(y):
    """Half breadth and height of the deck edge, the shoulder and the foot of the casing."""
    r, c = radius(y), casing(y)
    k = min(1, r / 0.22)
    top = lambda x: AXIS + math.sqrt(max(r * r - x * x, 0))
    x = [(0.035 + 0.070 * c + more) * k for more in (0, 0.024, 0.040)]
    deck = top(0) + CASING * c
    return [(x[0], top(x[0]) + (deck - top(x[0])) * c), (x[1], top(x[1]) + (deck - 0.013 - top(x[1])) * c), (x[2], top(x[2]))]


def deck_at(y):
    return section(y)[0][1]


def on_side(y, z, out=0.0):
    """Point on the round port side at height z."""
    r = radius(y)
    a = math.acos(min(max((z - AXIS) / r, -1), 1))
    return ((r + out) * math.sin(a), y, AXIS + (r + out) * math.cos(a))


def cut(ring, z, side):
    """Part of a polygon of (x, y, z, s, t) above (side 1) or below (-1) a level."""
    out = []
    for a, b in zip(ring, ring[1:] + ring[:1]):
        da, db = (a[2] - z) * side, (b[2] - z) * side
        if da >= 0:
            out.append(a)
        if da * db < 0:
            low, high = sorted((a, b))
            f = (z - low[2]) / (high[2] - low[2])
            out.append(tuple(u + (v - u) * f for u, v in zip(low, high)))
    return out


def round_hull(p, level):
    """Body of revolution with a blunt nose and a pointed stern, under a low casing with a walkway.
    The skin is cut along the waterline, so that the paint changes in a straight line."""
    uv, steps = p.sheet.uv, (5, 4, 1)[level]
    ribs, s = [], 0
    ys = STATIONS[level]
    for i, y in enumerate(ys):
        r = radius(y)
        if i:
            s += math.dist((y, r), (ys[i - 1], radius(ys[i - 1]))) * 0.2
        rows = section(y) if level == 0 else section(y)[::2]
        a = math.asin(min(rows[-1][0] / max(r, 1e-6), 1))
        turns = [a + (1.43 - a) * k / steps for k in range(1, steps + 1)] + [2.3]
        rows += [(r * math.sin(t), AXIS + r * math.cos(t)) for t in turns]
        marks = [rows[0][0] * 1.7]
        for q, w in zip(rows, rows[1:]):
            marks.append(marks[-1] + math.dist(q, w) * 1.7)
        ribs.append([(x, y, z, s, min(t, 1)) for (x, z), t in zip(rows, marks)])

    def skin(ring):
        for part, strip in ((cut(ring, BOOT, 1), "sub"), (cut(cut(ring, BOOT, -1), WET, 1), "boot"), (cut(ring, WET, -1), "boot")):
            part = [q for q, w in zip(part, part[1:] + part[:1]) if math.dist(q[:3], w[:3]) > 2e-5]
            if len(part) > 2:
                p.face([q[:3] for q in part], [uv(strip, q[3], q[4] if strip == "sub" else min((BOOT - q[2]) * 8, 1)) for q in part])
    other = lambda q: (-q[0], *q[1:])
    for a, b in zip(ribs, ribs[1:]):  # b lies nearer the bow
        for i in range(len(a) - 1):
            quad = [a[i], b[i], b[i + 1], a[i + 1]]
            skin(quad)
            skin([other(q) for q in quad[::-1]])
        (xa, ya, za, sa, ta), (xb, yb, zb, sb, tb) = a[0], b[0]
        if level == 0 and casing((ya + yb) / 2) > 0.6:  # walkway between smooth edges
            ia, ib = xa - 0.030, xb - 0.030
            p.face([(-ib, yb, zb), (ib, yb, zb), (ia, ya, za), (-ia, ya, za)], [uv("nonskid", y * 0.11, 0.5 + x * 6) for x, y in ((-ib, yb), (ib, yb), (ia, ya), (-ia, ya))])
            for k in (1, -1):
                ring = [(k * xb, yb, zb, sb, tb), (k * xa, ya, za, sa, ta), (k * ia, ya, za, sa, 0.10), (k * ib, yb, zb, sb, 0.10)]
                skin(ring[::k])
        else:
            skin([(-xb, yb, zb, sb, tb), b[0], a[0], (-xa, ya, za, sa, ta)])
        if yb > -2.3:
            (xa, ya, za), (xb, yb, zb) = a[-1][:3], b[-1][:3]
            p.panel([(xb, yb, zb), (-xb, yb, zb), (-xa, ya, za), (xa, ya, za)], "boot", rows=(0.5, 1))


# Fins, screw, sail

def fin(p, root, tip, thick):
    """Plane: root and tip are (front, back) edges; round in front, thickest at a third, sharp behind."""
    (a, b), (c, d) = (np.array(e, float) for e in root), (np.array(e, float) for e in tip)
    n = np.cross(b - a, c - a)
    n = n / np.linalg.norm(n) * thick / 2
    uv, span = p.sheet.uv, np.linalg.norm(c - a)
    rows = ((0, 0), (0.05, 0.7), (0.32, 1), (1, 0))
    for k in (1, -1):
        low, high = ([tuple(u + (v - u) * f + n * h * k * size) for f, h in rows] for u, v, size in ((a, b, 1), (c, d, 0.6)))
        for i in range(3):
            quad = [low[i], low[i + 1], high[i + 1], high[i]]
            marks = [uv("sub", 0.2 * g * span, 0.42 + 0.5 * rows[j][0]) for g, j in ((0, i), (0, i + 1), (1, i + 1), (1, i))]
            p.face(quad[::k], marks[::k])
        p.face(high[::k], [uv("sub", 0.02 * f, 0.6 + 0.2 * f) for f, h in rows][::k])


def stern(p, level):
    """Four planes set as an X, the upper two standing out of the water, and a screw with curved blades."""
    w = 0.7071
    for s in (-1, 1):
        for up in (1, -1) if level < 2 else (1,):
            at = lambda far, y: (s * far * w, y, AXIS + up * far * w)
            fin(p, (at(0.05, 2.32), at(0.05, 2.80)), (at(0.636, 2.60), at(0.636, 2.84)), 0.050)
    p.at(0, 2.86, AXIS)
    n = (8, 5, 4)[level]
    ring = lambda r, y: [(r * math.sin(2 * math.pi * k / n), y, r * math.cos(2 * math.pi * k / n)) for k in range(n)]
    loft(p, ring(0.056, 0), ring(0.047, 0.09), "steel")
    tip = ring(0.047, 0.09)
    for a, b in zip(tip, tip[1:] + tip[:1]):
        p.face([a, b, (0, 0.19, 0)], [p.sheet.uv("dark", 0.01 * i, 0.5) for i in range(3)])
    if level == 0:
        for k in range(7):
            def at(r, turn, y):
                a = 2 * math.pi * k / 7 + turn
                return (r * math.sin(a), y, r * math.cos(a))
            rows = [(at(0.04, -0.35, 0.005), at(0.04, 0.45, 0.075)), (at(0.115, -0.10, 0.012), at(0.115, 0.52, 0.080)), (at(0.185, 0.48, 0.045), at(0.185, 0.72, 0.075))]
            for (a, b), (c, d) in zip(rows, rows[1:]):
                thin(p, [a, b, d, c], "steel")
    p.at()


def tower(p, level):
    """Slim sail like an upright wing, faired into the deck, with an open bridge in its rounded top."""
    foil = FOILS[level]
    foil = list(foil) + [(u, -x) for u, x in foil[-2:0:-1]]

    def ring(lean, inset, w=0.200, grown=0.0):
        y0, y1 = -1.42 + 0.06 * lean + inset - grown, -0.34 - 0.09 * lean - inset * 2 + grown * 1.6
        return [(x * (w / 2 - inset + grown), y0 + (y1 - y0) * u) for u, x in foil]

    def ground(q):
        r = radius(q[1])
        return min(deck_at(q[1]), AXIS + math.sqrt(r * r - q[0] ** 2) + 0.02) - 0.012
    skirt = ring(0, 0, grown=0.036)
    rings = [[(*q, ground(q)) for q in skirt]]
    steps = ((0, 0, 0.335), (0.90, 0.004, 0.685), (0.96, 0.012, 0.722), (1, 0.030, 0.740))
    rings += [[(*q, z) for q in ring(lean, inset)] for lean, inset, z in (steps, (steps[0], steps[1], steps[3]), (steps[1], steps[3]))[level]]
    marks = np.interp([np.mean([q[2] for q in r]) for r in rings], (0.27, 0.74), (0.98, 0.36))
    for a, b, t, u in zip(rings, rings[1:], marks, marks[1:]):
        loft(p, a, b, "sub", (t, u), 2.0)
    top = [q[:2] for q in rings[-1]]
    slab_top(p, top, 0.740, "nonskid" if level == 0 else "dark")
    for s in (-1, 1):  # hydroplanes
        fin(p, ((s * 0.055, -1.17, 0.52), (s * 0.055, -0.90, 0.52)), ((s * 0.38, -1.09, 0.52), (s * 0.38, -0.92, 0.52)), 0.040)
    masts(p, level)
    return rings


MASTS = ((-0.93, 0.98, 0.016, "steel"), (-0.86, 1.04, 0.018, "mast"), (-0.775, 0.89, 0.030, "steel"), (-0.69, 0.93, 0.017, "mast"), (-0.61, 0.90, 0.014, "steel"))


def masts(p, level):
    """Attack and search periscope, snorkel, radar and satellite aerial."""
    z, n = 0.735, (6, 4, 3)[level]
    for y, top, r, strip in (MASTS, MASTS[:4], (MASTS[1], MASTS[2]))[level]:
        if level:
            p.cylinder(0, y, z, top, r * 1.25, r, n, strip, 0.2, cap="dark")
            continue
        p.cylinder(0, y, z, z + 0.035, r + 0.014, r + 0.010, n, "sub", 0.1, cap="dark")
        p.cylinder(0, y, z, top - 0.07, r, r, n, strip, 0.3)
        p.cylinder(0, y, top - 0.07, top, r * 0.85, r * 0.65, n, "steel", 0.1, cap="dark")
    if level:
        return
    for y, top, r in ((-0.93, 0.98, 0.016), (-0.86, 1.04, 0.018)):  # windows of the periscopes
        p.box(-0.011, y - r - 0.004, 0.011, y, top - 0.045, top - 0.015, "glass", "steel")
    p.cylinder(0, -0.86, 1.035, 1.080, 0.013, 0.013, 6, "dark", 0.1, cap="white")  # warning receiver on the search periscope
    p.box(-0.036, -0.815, 0.036, -0.728, 0.855, 0.915, "dark", "steel")  # snorkel head
    p.bar((0, -0.735, 0.80), (0, -0.665, 0.80), 0.026, "dark", caps=True)  # exhaust
    p.at(0, -0.69, 0.93, 35)
    p.box(-0.115, -0.013, 0.115, 0.013, 0, 0.034, "radar", "white")
    p.at()
    p.cylinder(0, -0.61, 0.885, 0.925, 0.030, 0.034, 7, "white", 0.1)
    p.cylinder(0, -0.61, 0.925, 0.955, 0.034, 0.016, 7, "white", 0.1, cap="white")
    p.bar((0.012, -0.545, 0.735), (0.012, -0.520, 1.07), 0.016, "dark", width_b=0.012)


def person(p, x, y, z, turn=0, vest="orange"):
    p.at(x, y, z, turn)
    p.bar((0, 0, -0.004), (0, 0, 0.072), 0.036, "dark", 0.026)
    p.box(-0.026, -0.016, 0.026, 0.016, 0.068, 0.128, vest)
    p.bar((0, 0, 0.126), (0, 0, 0.156), 0.022, "white", caps=True)
    p.at()


def bridge(p, rings):
    """Windows, cockpit with its screen and rail, lights, steps and door."""
    cockpit = rounded(-1.27, -1.02, 0.115, 0.07, 0.05, 3)
    slab_top(p, cockpit, 0.746, "dark")
    shield(p, cockpit, 0.738, 0.030, strip="steel", thick=0.012)
    screen = [q for q in cockpit if q[1] < -1.19]
    screen.sort(key=lambda q: q[0])
    for a, b in zip(screen, screen[1:]):
        thin(p, [(*a, 0.765), (*b, 0.765), (b[0] * 0.9, b[1] + 0.018, 0.812), (a[0] * 0.9, a[1] + 0.018, 0.812)], "canopy")
    for x, y, turn in ((-0.026, -1.150, 0), (0.026, -1.085, 160)):
        person(p, x, y, 0.688, turn, "navy" if turn else "orange")
    railing(p, [(-0.052, -1.12, 0.766), (-0.046, -0.99, 0.742), (0.046, -0.99, 0.742), (0.052, -1.12, 0.766)], 0.070, 0.15)
    p.bar((0, -1.300, 0.735), (0, -1.300, 0.830), 0.014, "steel")
    p.box(-0.010, -1.310, 0.010, -1.290, 0.826, 0.846, "lamp")
    for s in (-1, 1):
        wall = lambda y, z, out=0.004: (s * (float(np.interp(z, (0.335, 0.685), (np.interp(y, *side(low=True)), np.interp(y, *side(low=False))))) + out), y, z)

        def side(low):
            half = rings[1 if low else 2][:len(FOIL)]
            return [q[1] for q in half], [q[0] for q in half]

        def patch(y0, y1, z0, z1, strip, out=0.004):
            quad = [wall(y0, z0, out), wall(y1, z0, out), wall(y1, z1, out), wall(y0, z1, out)]
            p.panel(quad if s > 0 else [quad[1], quad[0], quad[3], quad[2]], strip)
        for y0, y1 in ((-1.349, -1.322), (-1.312, -1.270), (-1.258, -1.215)):  # bridge windows
            patch(y0, y1, 0.632, 0.668, "glass")
        for k in range(6):  # steps let into the plating
            patch(-0.80, -0.762, 0.375 + 0.055 * k, 0.387 + 0.055 * k, "dark")
        if s > 0:  # door
            patch(-0.732, -0.655, 0.345, 0.500, "dark", 0.003)
            patch(-0.726, -0.661, 0.351, 0.494, "sub", 0.006)
        x, y, z = wall(-1.20, 0.60)
        p.box(min(x - s * 0.01, x + s * 0.012), y - 0.018, max(x - s * 0.01, x + s * 0.012), y + 0.018, z - 0.012, z + 0.012, "red" if s > 0 else "lamp")


# What lies on the casing and the flanks

def disc(p, y, r, lift, strip, n=12, x=0.0):
    turns = [2 * math.pi * (k + 0.5) / n for k in range(n)]
    ring = [(x + r * math.cos(t), y + r * math.sin(t)) for t in turns]
    p.face([(*q, deck_at(q[1]) + lift) for q in ring], [p.sheet.uv(strip, 0.02 * math.cos(t), 0.5 + 0.4 * math.sin(t)) for t in turns])


def plate(p, x0, y0, x1, y1, lift, strip):
    p.panel([(x1, y0, deck_at(y0) + lift), (x1, y1, deck_at(y1) + lift), (x0, y1, deck_at(y1) + lift), (x0, y0, deck_at(y0) + lift)], strip)


def gear(p):
    for y in (-1.80, 0.62):  # escape hatches: white landing ring for the rescue craft
        for r, lift, strip in ((0.088, 0.004, "white"), (0.066, 0.007, "sub"), (0.040, 0.010, "steel")):
            disc(p, y, r, lift, strip, 14 if r > 0.05 else 8)
    for y0, y1, w in ((-2.12, -1.96, 0.050), (0.00, 0.13, 0.040), (1.02, 1.12, 0.045)):  # torpedo and store hatches, flush
        plate(p, -w - 0.006, y0 - 0.006, w + 0.006, y1 + 0.006, 0.004, "dark")
        plate(p, -w, y0, w, y1, 0.007, "sub")
    for y in (-1.58, 0.86):  # marker buoys
        disc(p, y, 0.042, 0.004, "dark", 10)
        disc(p, y, 0.036, 0.008, "orange", 10)
    h = deck_at(-2.27)  # listening dome in front
    for r0, r1, z0, z1 in ((0.050, 0.047, -0.008, 0.030), (0.047, 0.030, 0.030, 0.052)):
        p.cylinder(0, -2.27, h + z0, h + z1, r0, r1, 10, "composite", 0.2, cap="composite" if z1 > 0.05 else None)
    for s in (-1, 1):
        for y in (-2.02, -1.62, 0.30, 1.30):  # cleats folded into their wells
            x = section(y)[0][0] - 0.016
            plate(p, s * x - 0.013, y - 0.045, s * x + 0.013, y + 0.045, 0.004, "dark")
            p.bar((s * x, y - 0.030, deck_at(y) + 0.008), (s * x, y + 0.030, deck_at(y) + 0.008), 0.012, "steel", 0.010, caps=True)
        for k in range(4):  # flank array
            y0, y1 = -0.62 + 0.42 * k, -0.62 + 0.42 * k + 0.39
            rim = [on_side(y, z, -0.006) for y, z in ((y0, 0.068), (y1, 0.068), (y1, 0.158), (y0, 0.158))]
            face = [on_side(y, z, 0.012) for y, z in ((y0 + 0.018, 0.078), (y1 - 0.018, 0.078), (y1 - 0.018, 0.150), (y0 + 0.018, 0.150))]
            quads = [face] + [[rim[i], rim[(i + 1) % 4], face[(i + 1) % 4], face[i]] for i in range(4)]
            for i, quad in enumerate(quads):
                quad = [(s * q[0], *q[1:]) for q in quad]
                p.panel(quad if s > 0 else [quad[1], quad[0], quad[3], quad[2]], "dark" if i else "nonskid")
        for y, z in ((-2.60, 0.098), (-2.74, 0.085)):  # shutters of the upper torpedo tubes
            for size, out, strip in ((1, 0.002, "dark"), (0.82, 0.004, "sub")):
                ring = [on_side(y - 0.055 * size * math.cos(t), z + 0.026 * size * math.sin(t), out) for t in np.arange(8) * math.pi / 4]
                p.face([(s * q[0], *q[1:]) for q in ring[::-s]], [p.sheet.uv(strip, q[1] * 0.2, 0.6 + q[2]) for q in ring[::-s]])
    # Fairing of the towed array, from behind the sail to the starboard stern plane
    ys = (0.20, 0.32, 0.90, 1.30, 1.66, 2.00, 2.30, 2.50)
    path = [np.array(on_side(y, AXIS + radius(y) * 0.80, out)) * (-1, 1, 1) for y, out in zip(ys, (-0.02, 0.006) + (0.008,) * 6)]
    for a, b in zip(path, path[1:]):
        p.bar(a, b, 0.034, "nonskid", 0.026)
    a, b = np.array((-0.28, 2.60, 0.180)), np.array((-0.28, 2.96, 0.180))
    drum(p, a, b, 0.026, "nonskid", n=8)
    # Stern light on the port plane, jackstaff, deck party
    p.bar((0.446, 2.76, 0.335), (0.446, 2.76, 0.385), 0.014, "steel")
    p.box(0.434, 2.748, 0.458, 2.772, 0.380, 0.402, "lamp")
    p.bar((0, -2.44, deck_at(-2.44) - 0.01), (0, -2.44, deck_at(-2.44) + 0.20), 0.014, "steel", width_b=0.012, caps=True)
    for x, y, turn, vest in ((-0.045, -1.98, 20, "orange"), (0.050, -1.70, 100, "orange"), (0.030, 0.42, 200, "orange")):
        person(p, x, y, deck_at(y), turn, vest)


def build(sheet, level):
    """Quiet hunter of the later Cold War: teardrop hull under rubber tiles, wing-like sail with planes, stern planes set as an X."""
    p = docks.Part(sheet)
    round_hull(p, level)
    rings = tower(p, level)
    stern(p, level)
    if level == 0:
        bridge(p, rings)
        gear(p)
    elif level == 1:
        for y in (-1.80, 0.62):
            disc(p, y, 0.088, 0.006, "white", 8)
            disc(p, y, 0.062, 0.012, "sub", 6)
    return p, {}
