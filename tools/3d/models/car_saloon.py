"""The model car_saloon, built by tools/3d/vehicles.py, which also paints its texture."""
from vehicles import *

FLOOR, AXLE, RADIUS, INNER = 0.055, 0.31, 0.075, 0.125  # INNER: half width between the wheel wells
ARCH = ((-0.084, 0), (-0.066, 0.074), (-0.030, 0.099), (0.030, 0.099), (0.066, 0.074), (0.084, 0))  # (y, z) from axle and floor

# Body, front to back: y, half width, wing crown x z, valley x z, bonnet or boot edge x z, centre line z
BODY = ((-0.500, 0.150, 0.128, 0.150, 0.092, 0.135, 0.060, 0.158, 0.168),
        (-0.488, 0.172, 0.140, 0.176, 0.100, 0.152, 0.066, 0.186, 0.196),
        (-0.465, 0.186, 0.148, 0.192, 0.104, 0.165, 0.070, 0.202, 0.213),
        (-0.430, 0.193, 0.154, 0.201, 0.108, 0.175, 0.074, 0.211, 0.223),
        (-0.310, 0.196, 0.160, 0.207, 0.122, 0.186, 0.088, 0.219, 0.232),
        (-0.226, 0.191, 0.164, 0.204, 0.136, 0.194, 0.104, 0.222, 0.236),
        (-0.150, 0.184, 0.162, 0.202, 0.150, 0.200, 0.120, 0.222, 0.238),
        (0.000, 0.182, 0.160, 0.203, 0.148, 0.203, 0.120, 0.205, 0.206),
        (0.226, 0.192, 0.162, 0.206, 0.140, 0.200, 0.100, 0.212, 0.221),
        (0.310, 0.196, 0.160, 0.203, 0.126, 0.191, 0.090, 0.206, 0.216),
        (0.394, 0.193, 0.152, 0.193, 0.118, 0.179, 0.084, 0.193, 0.203),
        (0.430, 0.190, 0.148, 0.185, 0.114, 0.169, 0.080, 0.181, 0.190),
        (0.465, 0.181, 0.142, 0.171, 0.108, 0.154, 0.074, 0.163, 0.171),
        (0.488, 0.166, 0.132, 0.151, 0.098, 0.134, 0.066, 0.141, 0.148),
        (0.500, 0.146, 0.118, 0.125, 0.088, 0.108, 0.056, 0.117, 0.122))
# Roof: y, drop of the whole section; the section from the gutter to the centre line
ROOF = ((-0.062, 0.016), (-0.030, 0.004), (0.060, 0.0), (0.140, 0.005), (0.182, 0.020))
CROWN = ((0.143, 0.283), (0.126, 0.302), (0.072, 0.312), (0.0, 0.315))
SCREEN = ((0.160, -0.118, 0.197), (0.130, -0.147, 0.204), (0.072, -0.162, 0.220), (0.0, -0.170, 0.230))  # foot, outside to centre
REAR = ((0.160, 0.245, 0.197), (0.128, 0.280, 0.186), (0.072, 0.298, 0.200), (0.0, 0.305, 0.208))
PANES = ((((-0.096, 0.207), (0.045, 0.207), (0.045, 0.274), (-0.022, 0.273), (-0.050, 0.264)), 0.25, 0.47),
         (((0.061, 0.207), (0.186, 0.207), (0.196, 0.219), (0.176, 0.251), (0.146, 0.270), (0.061, 0.274)), 0.47, 0.69))


def both(p, points, tex, flip=False):
    """Face on the right side and its mirror image on the left. flip turns it over."""
    for side in (1, -1):
        step = -1 if (side < 0) != flip else 1
        p.face([(side * x, y, z) for x, y, z in points][::step], tex[::step])


def section(y, foot):
    """Right half of the body at y, from the sill to the centre line: (x, z, texture row)."""
    w, xc, zc, xv, zv, xb, zb, top = (body_at(y, k) for k in range(1, 9))
    crease = min(0.172, zc - 0.018)  # the painted chrome strip runs here, clear of the wheel arches
    ring = [(w - 0.006, foot), (w, min(max(0.105, foot + 0.010), crease - 0.004)), (w - 0.002, crease),
            (xc + (w - xc) * 0.62, crease + (zc - crease) * 0.74), (xc, zc), (xv, zv), (xb, zb), (0, top)]
    rows = [min(1 - 0.54 * (z - FLOOR) / (0.172 - FLOOR), 1) for _, z in ring[:3]] + [0.27, 0.205, 0.168, 0.08, 0.0]
    return [(x, z, t) for (x, z), t in zip(ring, rows)]


def body_at(y, column):
    return float(kit.np.interp(y, [row[0] for row in BODY], [row[column] for row in BODY]))


def skin(p, name, stations, hidden=()):
    """Loft of (y, section) rows; hidden = {(interval, step)} left out."""
    uv = p.sheet.uv
    for n, ((yb, b), (ya, a)) in enumerate(zip(stations, stations[1:])):
        for i in range(len(a) - 1):
            if (n, i) not in hidden:
                corners = ((yb, b[i]), (ya, a[i]), (ya, a[i + 1]), (yb, b[i + 1]))
                both(p, [(c[0], y, c[1]) for y, c in corners], [uv(name, y + 0.5, c[2]) for y, c in corners])


def turned(p, centre, axis, way, rings, cell, sides, crop=1.0):
    """Round piece about a level axis (0 = x, 1 = y) that faces way. rings: (radius, distance outwards, strip up to
    the next ring); strip None shows the round picture of the cell, which also closes the end;
    crop is the share of the picture's radius in use."""
    uv, big = p.sheet.uv, max(r for r, _, strip in rings if strip is None) / crop
    turn = way if axis == 0 else -way

    def spot(k, ring):
        a = 2 * math.pi * k / sides - math.pi / 2
        level, up = ring[0] * math.cos(a), ring[0] * math.sin(a)
        x, y, z = centre
        point = (x + way * ring[1], y + turn * level, z + up) if axis == 0 else (x + turn * level, y + way * ring[1], z + up)
        return point, uv("discs", (cell + 0.5) / 32 + 0.0142 * level / big, 0.5 - 0.46 * up / big)
    for near, far in zip(rings, rings[1:]):
        for k in range(sides):
            if near[2] == "tyre" and math.cos(2 * math.pi * (k + 0.5) / sides) < -0.45:
                continue  # inside the wheel arch
            points = [spot(k, near), spot(k + 1, near), spot(k + 1, far), spot(k, far)]
            tex = [t for _, t in points] if near[2] is None else [uv(near[2], 0.02 * s, t) for s, t in ((0, 0.95), (1, 0.95), (1, 0.05), (0, 0.05))]
            p.face([q for q, _ in points], tex)
    cap = [spot(k, rings[-1]) for k in range(sides)]
    p.face([q for q, _ in cap], [t for _, t in cap])


def bumper(p, way, level):
    """Curved bar round the front (way -1) or the back."""
    path = ((0, 0.513), (0.095, 0.509), (0.162, 0.490), (0.193, 0.445)) if level == 0 else ((0, 0.513), (0.150, 0.500), (0.193, 0.450))
    out = ((0, 1), (0.10, 1), (0.55, 0.85), (1, 0.15)) if level == 0 else ((0, 1), (0.4, 0.9), (1, 0.2))
    profile = ((0, 0.068), (0.012, 0.073), (0.012, 0.091), (0, 0.098))
    uv = p.sheet.uv
    for (a, na), (b, nb) in zip(zip(path, out), list(zip(path, out))[1:]):
        for i in range(4 if level == 0 else 3):
            (d, z), (e, h) = profile[i], profile[(i + 1) % 4]
            points = [(q[0] + n[0] * o, way * (q[1] + n[1] * o), v) for q, n, o, v in ((a, na, d, z), (b, nb, d, z), (b, nb, e, h), (a, na, e, h))]
            t0, t1 = ((0.92, 0.80), (0.80, 0.12), (0.12, 0.02), (0.3, 0.3))[i]
            both(p, points, [uv("chrome", a[0], t0), uv("chrome", b[0], t0), uv("chrome", b[0], t1), uv("chrome", a[0], t1)], way > 0)
    both(p, [(b[0] + nb[0] * d, way * (b[1] + nb[1] * d), z) for d, z in profile[::-1]],
         [uv("chrome", s, t) for s, t in ((0, 0.05), (0.01, 0.1), (0.01, 0.3), (0, 0.35))], way > 0)


def cabin_body(p, name, level):
    uv = p.sheet.uv
    pick = ((0, 1, 2, 3), (0, 1, 3), (0, 3))[level]
    slices = [ROOF[i] for i in ((0, 1, 2, 3, 4), (0, 2, 4), (0, 4))[level]]
    lift = 0.006 if level == 2 else 0
    roof = [(y, [(CROWN[i][0], CROWN[i][1] - drop + lift, 0.15 * CROWN[i][0] / 0.143) for i in pick]) for y, drop in slices]
    skin(p, name, roof)
    for foot, (y, ring), back, middle, edge in ((SCREEN, roof[0], False, 0.25, 0.47), (REAR, roof[-1], True, 0.60, 0.69)):
        low = [foot[i] for i in pick]
        for i in range(len(pick) - 1):
            points = [low[i + 1], low[i], (ring[i][0], y, ring[i][1]), (ring[i + 1][0], y, ring[i + 1][1])]
            if i == 0 and level < 2:  # pillar
                tex = [uv(name, q[1] + 0.5, 0.10 if q[2] < 0.25 else 0.14) for q in points]
            else:
                across = [edge + (middle - edge) * (1 - q[0] / (0.130 if level < 2 else 0.16)) for q in points]
                tex = [uv("glass", s, t) for s, t in zip(across, (1, 1, 0, 0))]
            both(p, points, tex, back)
    side = [SCREEN[0], REAR[0]] + [(ring[0][0], y, ring[0][1]) for y, ring in roof[::-1]]
    both(p, side, [uv(name, q[1] + 0.5, 0.15 - 0.6 * (q[2] - 0.197)) for q in side])
    lean = lambda z: 0.160 - 0.017 * (z - 0.197) / 0.086 + 0.004
    panes = PANES if level < 2 else ((((-0.090, 0.207), (0.215, 0.207), (0.170, 0.262), (-0.050, 0.262)), 0.03, 0.22),)
    for outline, s0, s1 in panes:
        if level == 1:
            outline = [outline[i] for i in ((0, 1, 2, 4) if s0 < 0.4 else (0, 1, 4, 5))]
        first, last = min(y for y, _ in outline), max(y for y, _ in outline)
        both(p, [(lean(z), y, z) for y, z in outline],
             [uv("glass", s0 + (s1 - s0) * (y - first) / (last - first), 1 - (z - 0.207) / 0.067) for y, z in outline])
    if level == 0:  # gutter
        for (ya, a), (yb, b) in zip(roof, roof[1:]):
            both(p, [(0.148, ya, a[0][1] - 0.003), (0.148, yb, b[0][1] - 0.003), (0.143, yb, b[0][1] + 0.003), (0.143, ya, a[0][1] + 0.003)],
                 [uv("chrome", s, t) for s, t in ((0, 0.4), (0.05, 0.4), (0.05, 0.05), (0, 0.05))])


def details(p, name):
    """Small parts that only the nearest level has."""
    uv = p.sheet.uv
    outline = [(0.040, 0.100), (0.066, 0.108), (0.074, 0.126), (0.060, 0.146), (0.030, 0.155)]  # grille
    outline += [(-x, z) for x, z in outline[::-1]]
    inner = [(x * 0.90, 0.127 + (z - 0.127) * 0.80) for x, z in outline]
    p.face([(x, -0.509, z) for x, z in inner], [uv("grille", 0.04 + x * 0.55, 0.85 - 0.7 * (z - 0.105) / 0.045) for x, z in inner])
    for (a, b), (c, d) in zip(zip(outline, inner), list(zip(outline, inner))[1:] + [(outline[0], inner[0])]):
        p.face([(a[0], -0.499, a[1]), (c[0], -0.499, c[1]), (d[0], -0.511, d[1]), (b[0], -0.511, b[1])],
               [uv("chrome", s, t) for s, t in ((0, 0.35), (0.02, 0.35), (0.02, 0.05), (0, 0.05))])
    ridge = [(row[0], row[8]) for row in BODY[2:6]] + [(-0.160, 0.2380)]
    for (ya, a), (yb, b) in zip(ridge, ridge[1:]):  # bonnet strip
        both(p, [(0.004, ya, a - 0.001), (0.004, yb, b - 0.001), (0, yb, b + 0.005), (0, ya, a + 0.005)],
             [uv("chrome", s, t) for s, t in ((0, 0.4), (0.05, 0.4), (0.05, 0.05), (0, 0.05))])
    p.face([(0.004, ridge[0][0], ridge[0][1] - 0.001), (0, ridge[0][0], ridge[0][1] + 0.005), (-0.004, ridge[0][0], ridge[0][1] - 0.001)],
           [uv("chrome", s, 0.2) for s in (0, 0.005, 0.01)])
    for side in (-1, 1):
        for y in (0.012, 0.192):  # door handles
            a, b = sorted((side * 0.170, side * (0.185 if y < 0.1 else 0.193)))
            p.box(a, y + 0.002, b, y + 0.028, 0.184, 0.190, "chrome", open_sides="l" if side > 0 else "r")
        x = side * 0.166
        p.bar((x, -0.215, 0.198), (x + side * 0.006, -0.212, 0.219), 0.006, "chrome")  # mirrors
        turned(p, (x + side * 0.006, -0.212, 0.226), 1, 1, ((0.0005, -0.010, "chrome"), (0.012, 0, None)), 0, 5, 0.15)
        for way in (-1, 1):  # overriders
            a, b = sorted((way * 0.500, way * 0.527))
            p.box(side * 0.080 - 0.007, a, side * 0.080 + 0.007, b, 0.062, 0.108, "chrome", open_sides="b" if way < 0 else "f")
    p.panel([(-0.036, -0.5262, 0.071), (0.036, -0.5262, 0.071), (0.036, -0.5262, 0.093), (-0.036, -0.5262, 0.093)], "plate")
    p.box(-0.040, 0.480, 0.040, 0.508, 0.100, 0.124, "black", open_sides="f")
    p.panel([(0.036, 0.512, 0.102), (-0.036, 0.512, 0.102), (-0.036, 0.512, 0.122), (0.036, 0.512, 0.122)], "plate")


def build(colour):
    def shape(sheet, level):
        p = docks.Part(sheet)
        uv, name = sheet.uv, "paint_" + colour
        foot = FLOOR if level < 2 else 0.03
        arch = (ARCH, (ARCH[0], ARCH[2], ARCH[3], ARCH[5]), ())[level]
        rows = [(y, foot) for y in ([row[0] for row in BODY if abs(row[0]) not in (0.310, 0.226, 0.394)], (-0.5, -0.465, 0, 0.465, 0.5),
                                    (-0.5, -0.46, -0.15, 0.226, 0.44, 0.5))[level]]
        rows += [(way * AXLE + y, foot + z * (1 if way < 0 else 0.86)) for way in (-1, 1) for y, z in arch]
        rows.sort()
        pick = (range(8), (0, 2, 4, 5, 7), (0, 2, 4, 5, 7))[level]
        body = [(y, [section(y, z)[i] for i in pick]) for y, z in rows]
        covered = [n for n, (a, b) in enumerate(zip(rows, rows[1:])) if a[0] >= -0.151 and b[0] <= 0.23] if level == 0 else []
        skin(p, name, body, {(n, i) for n in covered[1:] for i in (5, 6)})
        for way, (y, ring) in ((-1, body[0]), (1, body[-1])):
            face = [(-way * x, y, z, t) for x, z, t in ring] + [(way * x, y, z, t) for x, z, t in ring[-2::-1]]
            p.face([q[:3] for q in face], [uv(name, 0.04 + 0.1 * q[0], q[3] * 0.6 + 0.25) for q in face])
        # underside with the wheel wells
        edge = [row for n, row in enumerate(body) if n in (0, len(body) - 1) or level < 2 and abs(row[0]) < 0.2 or max(body[n - 1][1][0][1], row[1][0][1], body[n + 1][1][0][1]) > foot]
        for (ya, a), (yb, b) in zip(edge, edge[1:]):
            both(p, [(a[0][0], ya, a[0][1]), (INNER, ya, a[0][1]), (INNER, yb, b[0][1]), (b[0][0], yb, b[0][1])],
                 [uv("dark", ya, 0.2), uv("dark", ya, 0.8), uv("dark", yb, 0.8), uv("dark", yb, 0.2)])
        p.face([(INNER, -0.5, foot), (-INNER, -0.5, foot), (-INNER, 0.5, foot), (INNER, 0.5, foot)],
               [uv("dark", s, t) for s, t in ((0, 0), (0, 1), (1, 1), (1, 0))])
        for way in (-1, 1) if arch else ():
            well = [(INNER, y, z) for y, z in rows if abs(y - way * AXLE) < 0.085]
            well = [well[0], well[-1]] + well[-2:0:-1]
            both(p, well, [uv("dark", y, 0.9 - 6 * (z - foot)) for _, y, z in well])
        cabin_body(p, name, level)

        for side in (-1, 1):
            for y in (-AXLE, AXLE):
                rings = ((RADIUS, -0.048, "tyre"), (RADIUS, 0, None), (RADIUS * 0.44, 0.006, None))
                turned(p, (side * (0.183 if level < 2 else 0.201), y, RADIUS), 0, side, rings if level == 0 else rings[:2], 0, (12, 7, 6)[level])
            for x, z, y, r, way, cell in ((0.134, 0.150, -0.503, 0.030, -1, 6), (0.140, 0.128, 0.499, 0.018, 1, 7)):  # lamps
                if level == 0:
                    rings = ((r, -0.045, "plain_" + colour if way < 0 else "chrome"), (r, 0, "chrome"), (r * 0.82, 0.004, None))
                    turned(p, (side * x, y, z), 1, way, rings if way < 0 else rings[:1] + rings[2:], cell, 10 if way < 0 else 8, 0.8)
                elif level == 1:
                    turned(p, (side * x, y, z), 1, way, ((r, -0.045, "plain_" + colour), (r, 0, None)), cell, 6)
                else:
                    a, b = side * 0.112 + way * r * 0.8, side * 0.112 - way * r * 0.8
                    p.panel([(a, way * 0.504, z - 0.034), (b, way * 0.504, z - 0.034), (b, way * 0.504, z - 0.004), (a, way * 0.504, z - 0.004)],
                            "lamp" if way < 0 else "tail")
        if level == 2:
            return p
        for way in (-1, 1):
            bumper(p, way, level)
        if level == 0:
            details(p, name)
        else:
            p.box(-0.060, -0.508, 0.060, -0.49, 0.104, 0.146, "grille", "chrome")
        return p
    return shape
