"""The model army_air_drone, a crewed fighter with two loyal wingmen, 2025 to 2046, built by tools/3d/army.py.

The fighter leads: blended body with a sharp chine, clipped delta wing, canted fins and two flat nozzles. A smaller
drone with a V-tail flies behind each wing, one higher and further forward than the other, so that the group reads as
a formation from every side; both
stay above the fighter's belly. Dark edges and nose caps keep the pale grey shapes apart from the ground."""
from army import *


def both(p, points, uvs):
    """A face of the right half and its mirror image."""
    p.face(points, uvs)
    p.face([(-x, y, z) for x, y, z in reversed(points)], list(reversed(uvs)))


def flat(p, points, strip, repeat=0.1, offset=0.0, rows=(0.0, 1.0)):
    """A quad of the right half and its mirror image."""
    uv, (t0, t1) = p.sheet.uv, rows
    both(p, points, [uv(strip, offset, t1), uv(strip, offset + repeat, t1), uv(strip, offset + repeat, t0), uv(strip, offset, t0)])


def body(p, stations, step, segments, wide, dark=None, back="dark"):
    """Fuselage through (y, half width, height of the chine, rise above it, depth below it). The top runs out flat into
    the chine, the belly is a tray. In front of y = dark it is the black nose cap."""
    top, low = segments
    if p.level == 2:
        stations = stations[::2] + stations[-1:] * (len(stations) % 2 == 0)
    rows = []
    for y, x, z, rise, deep in p.curve(stations, step):
        x, rise, deep = max(x, 0), max(rise, 0), max(deep, 0)
        rows.append([(x * i / top, y, z + rise * (1 - (i / top) ** 2) ** 1.35) for i in range(top + 1)] +
                    [(x * (1 - i / low), y, z - deep * (1 - (1 - i / low) ** 3)) for i in range(1, low + 1)])
    uv, rate = p.sheet.uv, 1 / (16 * wide)
    for a, b in zip(rows, rows[1:]):
        for i in range(top + low):
            skin = "night" if dark is not None and b[0][1] <= dark else "grey" if i < top else "sky"
            t0, t1 = (i / top, (i + 1) / top) if i < top else ((i - top) / low, (i + 1 - top) / low)
            spots = [(a[i], t0), (a[i + 1], t1), (b[i + 1], t1), (b[i], t0)]
            if a[0][2] - a[-1][2] < 1e-4:
                spots.pop(1)  # the tip of the nose
            both(p, [q for q, _ in spots], [uv(skin, q[1] * rate, 0.03 + 0.94 * t) for q, t in spots])
    end = rows[-1]
    ring = end + [(-x, y, z) for x, y, z in end[-2:0:-1]]  # right half down, left half up again
    p.face(ring, [uv(back, 0.1 + 0.05 * q[0], 0.5) for q in ring])


def hump(p, stations, sides, strip, repeat, offset=0.0):
    """Half round fairing or canopy lying on the body, through (y, half width, foot, top)."""
    uv, rows = p.sheet.uv, []
    y0, y1 = stations[0][0], stations[-1][0]
    for y, x, z0, z1 in stations:
        rows.append([(x * math.sin(a), y, z0 + (z1 - z0) * math.cos(a)) for a in (math.pi / 2 * i / sides for i in range(sides + 1))])
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            both(p, [a[i], a[i + 1], b[i + 1], b[i]],
                 [uv(strip, offset + (q[1] - y0) / (y1 - y0) * repeat, 0.04 + 0.92 * t / sides) for q, t in ((a[i], i), (a[i + 1], i + 1), (b[i + 1], i + 1), (b[i], i))])


def foil(p, root, tip, thick, under="sky", edge=0.07, gaps=(), offset=0.0, cap=1.0):
    """Wing, tailplane or fin of the right side and its mirror image: root and tip are (leading, trailing) points.
    Lozenge section with a black leading edge; gaps are the (from, to) parts of the span with a moving surface;
    from cap outwards the skin is black."""
    (a, b), (c, d) = (np.array(root, float), np.array(tip, float))
    n = np.cross((c + d) - (a + b), b - a)
    n /= np.linalg.norm(n)
    fine = p.level < 2

    def at(s, t, side):
        """Point at s of the span and t of the chord, on the upper (1) or lower (-1) skin."""
        high = thick * (1 - 0.6 * s) * (min(t / 0.4, (1 - t) / 0.6) if fine else 0)
        return tuple((a + (c - a) * s) * (1 - t) + (b + (d - b) * s) * t + n * side * (high + (0 if fine else 0.0015)))

    uv, long = p.sheet.uv, np.linalg.norm(c - a) / (16 * np.linalg.norm(b - a))
    cuts = (0, edge, 0.4, 1) if fine else (0, edge * 1.5, 1) if edge else (0, 1)
    for side, skin in ((1, "grey"), (-1, under)):
        for s0, s1 in ((0, cap), (cap, 1)) if cap < 1 and fine else ((0, 1),):
            for t0, t1 in zip(cuts, cuts[1:]):
                strip = "night" if edge and t0 == 0 or s0 else skin
                pts = [(s0, t0), (s1, t0), (s1, t1), (s0, t1)]
                spots = [uv(strip, offset + s * long, 0.03 + 0.94 * t) for s, t in pts]
                pts = [at(s, t, side) for s, t in pts]
                both(p, pts[::side], spots[::side])
    if fine:
        pts = [at(1, 0, 1), at(1, 0.4, -1), at(1, 1, 1), at(1, 0.4, 1)]
        both(p, pts, [uv("night", 0.1 * t, 0.5) for t in (0, 0.4, 1, 0.4)])
    if p.level == 0:
        lift = n * 0.004  # the skin is twisted a little, so its triangles stand above the straight line
        for s0, s1 in gaps:
            for q in ([(s0, 0.755), (s1, 0.755), (s1, 0.78), (s0, 0.78)], [(s0, 0.78), (s0 + 0.012, 0.78), (s0 + 0.012, 0.99), (s0, 0.99)],
                      [(s1 - 0.012, 0.78), (s1, 0.78), (s1, 0.99), (s1 - 0.012, 0.99)]):
                flat(p, [tuple(np.array(at(s, t, 1)) + lift) for s, t in q], "dark")


def missile(p, x, y, z, long, r):
    """Small air-to-air missile under each wing, on its rail."""
    n = (7, 4)[p.level]
    for s in (-1, 1):
        p.tube((s * x, y, z), (s * x, y + long, z), r, "missile", n, "dark")
        ring = [(s * x + r * math.cos(k), y, z + r * math.sin(k)) for k in (math.pi / n + math.tau * i / n for i in range(n))]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            p.face([a, b, (s * x, y - 3.2 * r, z)], [p.sheet.uv("night", t, 0.5) for t in (0, 0.02, 0.01)])
        if p.level == 0:
            p.box(s * x - 0.006, y + long * 0.3, s * x + 0.006, y + long * 0.8, z + r * 0.7, z + 0.05, "steel")
            for dx, dz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                e = (s * x + dx * r * 2.6, z + dz * r * 2.6)
                p.sheet2([(s * x, y + long * 0.76, z), (e[0], y + long * 0.9, e[1]), (e[0], y + long, e[1]), (s * x, y + long, z)], "steel", 0.05)


def nozzle(p, x0, x1, y0, y1, z0, z1):
    """Flat nozzle on each side of the middle, its glowing end set in; level 0 gives it a sawtooth lip."""
    inn = 0.012
    a, b = z0 + 0.012, z1 - 0.012
    for q in () if p.level == 2 else ([(x1, y0, z0), (x1, y1, a), (x1, y1, b), (x1, y0, z1)], [(x0, y1, a), (x0, y0, z0), (x0, y0, z1), (x0, y1, b)],
              [(x0, y0, z1), (x1, y0, z1), (x1, y1, b), (x0, y1, b)], [(x0, y1, a), (x1, y1, a), (x1, y0, z0), (x0, y0, z0)]):
        flat(p, q, "steel", 0.1)
    if p.level == 2:
        p.sheet2([(-x1, y0, z1), (x1, y0, z1), (x1, y1, b), (-x1, y1, b)], "steel", 0.2)
    else:
        flat(p, [(x1, y1, a), (x0, y1, a), (x0, y1, b), (x1, y1, b)], "dark")
    flat(p, [(x1 - inn, y1 + 0.001, a + inn), (x0 + inn, y1 + 0.001, a + inn), (x0 + inn, y1 + 0.001, b - inn), (x1 - inn, y1 + 0.001, b - inn)], "flame")
    if p.level == 0:
        for i in range(3):
            u, w = x0 + (x1 - x0) * i / 3, x0 + (x1 - x0) * (i + 1) / 3
            for z in (a, b):
                q = [(u, y1, z), (w, y1, z), ((u + w) / 2, y1 + 0.045, z)]
                both(p, q, [p.sheet.uv("steel", k, 0.5) for k in (0, 0.03, 0.015)])
                q = [(x, y, z - 0.002) for x, y, z in q[::-1]]
                both(p, q, [p.sheet.uv("dark", k, 0.5) for k in (0, 0.03, 0.015)])


def trunk(p):
    """Air intake and duct under each chine: raked mouth, walls running out into the tail."""
    x0, x1, z1 = 0.165, 0.335, 0.0
    front = [(x0, -0.72, -0.165), (x1 - 0.03, -0.72, -0.165), (x1, -0.86, z1), (x0, -0.86, z1)]
    back = [(x0, 0.96, -0.075), (x1 - 0.06, 0.96, -0.075), (x1 - 0.05, 0.96, z1), (x0, 0.96, z1)]
    mid = [(x0, 0.10, -0.165), (x1, 0.10, -0.165), (x1 + 0.02, 0.10, z1), (x0, 0.10, z1)]
    for a, b in ((front, mid), (mid, back)):
        for i, strip in ((0, "sky"), (1, "grey"), (2, "grey"), (3, "sky")):
            j = (i + 1) % 4
            flat(p, [b[i], b[j], a[j], a[i]], strip, 0.3)
    if p.level:
        flat(p, front, "dark")
        return
    hole = [(x0 + 0.012, -0.728, -0.153), (x1 - 0.042, -0.728, -0.153), (x1 - 0.016, -0.850, z1 - 0.012), (x0 + 0.012, -0.850, z1 - 0.012)]
    deep = [(x, y + 0.12, z) for x, y, z in hole]
    for i in range(4):
        j = (i + 1) % 4
        flat(p, [front[i], front[j], hole[j], hole[i]], "night", 0.05)
        flat(p, [hole[i], hole[j], deep[j], deep[i]], "dark")
    flat(p, deep, "dark")


def fighter(p):
    fine = p.level == 0
    body(p, [(-1.95, 0, 0, 0, 0), (-1.78, 0.055, 0.0, 0.035, 0.03), (-1.50, 0.125, 0.0, 0.085, 0.065), (-1.15, 0.195, 0.005, 0.13, 0.09), (-0.85, 0.27, 0.01, 0.155, 0.10),
             (-0.40, 0.36, 0.015, 0.17, 0.11), (0.10, 0.39, 0.02, 0.165, 0.11), (0.60, 0.36, 0.02, 0.13, 0.10), (0.98, 0.29, 0.02, 0.075, 0.07)],
         0.17, ((7, 3), (3, 2), (2, 1))[p.level], 0.36, dark=-1.66 if p.level < 2 else -1.5)
    glass = [(-1.47, 0.012, 0.075, 0.09), (-1.36, 0.066, 0.07, 0.155), (-1.22, 0.096, 0.08, 0.225), (-1.05, 0.108, 0.09, 0.262), (-0.88, 0.106, 0.10, 0.268), (-0.70, 0.095, 0.11, 0.250)]
    spine = [(-0.70, 0.095, 0.11, 0.250), (-0.40, 0.088, 0.12, 0.225), (0.05, 0.072, 0.12, 0.205), (0.55, 0.020, 0.10, 0.150)]
    if p.level == 2:
        glass, spine = glass[::3] + glass[-1:], spine[::3]
    elif p.level == 1:
        glass, spine = glass[:1] + glass[1::2], spine[::2] + spine[-1:]
    sides = (5, 3, 2)[p.level]
    hump(p, glass, sides, "canopy", 0.245, 0.005)
    hump(p, spine, sides, "night", 0.3)  # dark back: tells the leader from the drones at a distance
    foil(p, ((0.26, -0.52, 0.02), (0.26, 0.80, 0.02)), ((1.07, 0.42, 0.0), (1.07, 0.70, 0.0)), 0.036, gaps=((0.16, 0.52), (0.56, 0.93)), edge=0.055)
    foil(p, ((0.24, 0.74, 0.012), (0.24, 1.08, 0.012)), ((0.64, 1.04, 0.0), (0.64, 1.18, 0.0)), 0.014, edge=0.10, offset=0.3)
    foil(p, ((0.235, 0.36, 0.06), (0.235, 0.90, 0.05)), ((0.43, 0.80, 0.50), (0.43, 1.02, 0.50)), 0.018, under="grey", edge=0.10, gaps=((0.22, 0.76),), offset=0.5, cap=0.8)
    if p.level < 2:
        trunk(p)
    nozzle(p, 0.035, 0.215, 0.94, 1.10, -0.035, 0.075)
    if fine:
        details(p)


def details(p):
    """Doors, vents and sensors of the fighter, dark on the pale skin, level 0 only."""
    top = lambda x, y, rise, wide, z: (x, y, z + rise * (1 - (x / wide) ** 2) ** 1.35 + 0.010)
    skin = lambda x, y: top(x, y, 0.166, 0.385, 0.019)
    for y in (-0.12, 0.02, 0.16):  # spill vents behind the ducts, slanted like all edges of the type
        flat(p, [skin(0.14, y), skin(0.25, y + 0.06), skin(0.25, y + 0.09), skin(0.14, y + 0.03)], "dark")
    for y, high in ((-0.33, 0.223), (0.02, 0.211)):  # aerials on the spine
        p.sheet2([(0, y, high - 0.01), (0, y + 0.09, high - 0.01), (0, y + 0.09, high + 0.045), (0, y + 0.05, high + 0.045)], "night", 0.05)
    p.dome(0, -1.52, 0.078, 0.022, 0.026, "canopy")  # infrared sensor before the windscreen
    ring = [(-0.04, -1.38, -0.066), (0.04, -1.38, -0.066), (0.055, -1.24, -0.078), (-0.055, -1.24, -0.078)]
    for a, b in zip(ring, ring[1:] + ring[:1]):  # faceted window of the targeting sensor under the nose
        p.face([b, a, (0, -1.30, -0.135)], [p.sheet.uv("canopy", k, 0.3) for k in (0.03, 0.08, 0.05)])
    for x in (0.006, 0.135):  # edges of the closed weapon bay
        flat(p, [(x, 0.06, -0.116), (x + 0.008, 0.06, -0.116), (x + 0.008, -0.40, -0.116), (x, -0.40, -0.116)], "dark")
    p.tube((0, -1.93, 0), (0, -2.0, 0), 0.004, "steel", 3)


def drone(p):
    """Loyal wingman, half as long as the fighter: air intake on its back where a pilot would sit."""
    body(p, [(-0.66, 0, 0, 0, 0), (-0.56, 0.055, 0, 0.035, 0.03), (-0.38, 0.095, 0, 0.065, 0.05), (-0.10, 0.125, 0, 0.082, 0.06), (0.25, 0.12, 0, 0.075, 0.055), (0.58, 0.075, 0, 0.045, 0.035)],
         0.13, ((4, 3), (2, 2), (2, 1))[p.level], 0.12, dark=-0.47 if p.level < 2 else None)
    sides = (4, 2, 1)[p.level]
    duct = [(-0.16, 0.062, 0.05, 0.145), (0.02, 0.066, 0.05, 0.140), (0.28, 0.056, 0.04, 0.115), (0.56, 0.030, 0.02, 0.055)]
    hump(p, duct if p.level == 0 else duct[::3], sides, "grey", 0.3, 0.4)
    y, x, z0, z1 = duct[0]
    ring = [(x * math.sin(a), y, z0 + (z1 - z0) * math.cos(a)) for a in (math.pi / 2 * i / max(sides, 2) for i in range(-max(sides, 2), max(sides, 2) + 1))]
    if p.level < 2:
        p.face(ring[::-1], [p.sheet.uv("dark", 0.1 + q[0], 0.5) for q in ring[::-1]])
    foil(p, ((0.08, -0.20, 0.0), (0.08, 0.26, 0.0)), ((0.60, 0.22, 0.012), (0.60, 0.36, 0.012)), 0.017, gaps=((0.25, 0.9),), edge=0.10 if p.level < 2 else 0)
    foil(p, ((0.05, 0.30, 0.03), (0.05, 0.58, 0.02)), ((0.235, 0.52, 0.235), (0.235, 0.65, 0.235)), 0.010, under="grey", edge=0.13 if p.level < 2 else 0, offset=0.5, cap=0.7)
    if p.level < 2:
        missile(p, 0.30, -0.06, -0.05, 0.34, 0.017)
        p.quad([(0.045, 0.582, -0.02), (-0.045, 0.582, -0.02), (-0.045, 0.582, 0.022), (0.045, 0.582, 0.022)], "flame", 0.05)
    if p.level == 0:
        p.dome(0, -0.40, 0.055, 0.022, 0.028, "canopy")  # its eye
        p.tube((0, 0.10, 0.12), (0, 0.13, 0.19), 0.005, "night", 3)


def build(sheet, level):
    p = Part(sheet, level)
    fighter(p)
    with p.at(1.28, 1.04, z=0.32):
        drone(p)
    with p.at(-1.28, 1.24, z=0.09):
        drone(p)
    return p.done()
