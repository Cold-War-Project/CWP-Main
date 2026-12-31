"""The model army_gun_tracked, self-propelled guns of 1955 to 2000, built by tools/3d/army.py.

A long flat tracked hull with its engine in front, a big closed turret of welded plate at the rear and a long barrel
raised 25 degrees. The travel lock stands open on the glacis and the spade is down, so the gun reads as firing."""
from army import *

UP = math.radians(25)
AXIS = np.array((0.0, -math.cos(UP), math.sin(UP)))
TRUNNION = np.array((0.0, -0.26, 0.97))
MUZZLE = 2.14
SPOTS = {"loc_cannon": tuple(float(v) for v in TRUNNION + AXIS * (MUZZLE + 0.04))}

IN, OUT = 0.47, 0.70  # the tracks, and half the width of the hull
WHEEL = 0.145
ROAD = [-0.94 + 0.318 * k for k in range(7)]
SPROCKET, IDLER = (-1.21, 0.285, 0.125), (1.24, 0.265, 0.115)
LINK = 0.042
DECK, SILL = 0.67, 0.455
GRAIN = 0.10  # repeats of the armour strip to one unit


def flip(q, s):
    """The same quad on the left side, still facing outwards."""
    return q if s > 0 else [(-x, y, z) for x, y, z in (q[1], q[0], q[3], q[2])]


def lathe(p, a, along, rows, n, wrap=1.0):
    """Turned body round any axis from a. rows: (distance along it, radius, strip of the piece that starts here)."""
    a, along = np.array(a, float), np.array(along, float)
    along /= np.linalg.norm(along)
    u = np.cross(along, (0, 0, 1.0) if abs(along[2]) < 0.9 else (0, 1.0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(along, u)
    ring = [math.cos(2 * math.pi * (k + 0.5) / n) * u + math.sin(2 * math.pi * (k + 0.5) / n) * v for k in range(n)]
    s, shift = 0.03, n % 2 / 2  # with an odd count one side would get the same row at both edges and smear
    for (d0, r0, strip), (d1, r1, _) in zip(rows, rows[1:]):
        step = math.hypot(d1 - d0, r1 - r0) * GRAIN * (0.9 if strip == "net" else 2)
        for k in range(n):
            c, d = ring[k], ring[(k + 1) % n]
            t0, t1 = (0.12 + 0.7 * wrap * min(1, abs(1 - 2 * (j + shift) / n)) for j in (k, k + 1))
            q = [(a + along * d0 + c * r0, s, t0), (a + along * d0 + d * r0, s, t1), (a + along * d1 + d * r1, s + step, t1), (a + along * d1 + c * r1, s + step, t0)]
            if r0 < 1e-6:
                q.pop(0)
            elif r1 < 1e-6:
                q.pop(3)
            p.face([tuple(e[0]) for e in q], [p.sheet.uv(strip, e[1], e[2]) for e in q])
        s += step


def lid(p, points, strip="olive"):
    """Level or sloping plate of any convex outline, its seams running across."""
    p.face(points, [p.sheet.uv(strip, 0.2 + GRAIN * q[1], 0.42 + 0.5 * q[0]) for q in points])


def loft(p, low, high, strip="olive", rows=(0.0, 1.0)):
    """Walls between two outlines of the same count, anticlockwise from above."""
    s = 0.0
    for k in range(len(low)):
        j = (k + 1) % len(low)
        step = math.dist(low[k], low[j]) * GRAIN
        p.quad([low[k], low[j], high[j], high[k]], strip, step, s, rows)
        s += step


def track_line(level):
    """Outline of a track round its wheels: (y, z of a wheel, its radius, y and z of the direction), once round."""
    wheels = [SPROCKET, (ROAD[0], LINK + WHEEL, WHEEL), (ROAD[-1], LINK + WHEEL, WHEEL), IDLER]
    reach = lambda a: max(range(4), key=lambda i: wheels[i][0] * math.cos(a) + wheels[i][1] * math.sin(a) + wheels[i][2])
    n = (19, 10, 9)[level]
    out = []
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        out.append((reach(a), a))
        if reach(a) != reach(b):  # the straight run between two wheels leaves both at the same angle
            i, lo, hi = reach(a), a, b
            for _ in range(24):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if reach(mid) == i else (lo, mid)
            out += [(i, lo), (reach(b), hi)]
    return [(*wheels[i], math.cos(a), math.sin(a)) for i, a in out]


def tracks(p):
    line = track_line(p.level)
    outer = [(y + (r + LINK) * c, z + (r + LINK) * s) for y, z, r, c, s in line]
    inner = [(y + r * c, z + r * s) for y, z, r, c, s in line]
    count = len(line)
    for s in (-1, 1):
        run = 0.0
        for k in range(count):
            j = (k + 1) % count
            step = math.dist(outer[k], outer[j])
            (ya, za), (yb, zb), (yc, zc), (yd, zd) = outer[k], outer[j], inner[j], inner[k]
            if step < 1e-4:
                continue
            if not (za > 0.40 and zb > 0.40 and step > 0.5):  # the long upper run lies under the sponson
                p.quad(flip([(IN, ya, za), (IN, yb, zb), (OUT, yb, zb), (OUT, ya, za)], s), "track", step / 1.5, run / 1.5)
            if p.level < 2:
                p.quad(flip([(OUT, ya, za), (OUT, yb, zb), (OUT, yc, zc), (OUT, yd, zd)], s), "run", step / 2.2, run / 2.2, (0.0, 0.12))
                if p.level == 0 and min(za, zb) < 0.2:
                    p.quad(flip([(IN, yd, zd), (IN, yc, zc), (OUT, yc, zc), (OUT, yd, zd)], s)[::-1], "dark", step)
            run += step
        if p.level == 2:
            ring = [(s * OUT, y, z) for y, z in outer]
            low, high = -1.39, 1.40
            p.face(ring if s > 0 else ring[::-1], [p.sheet.uv("run", (y - low) / (high - low) * 0.75, 1 - z / 0.46) for _, y, z in (ring if s > 0 else ring[::-1])])
            continue
        x = OUT - (0.035 if p.level == 0 else 0.012)
        places = [(y, LINK + WHEEL, WHEEL) for y in ROAD] + [SPROCKET, IDLER]
        for i, (y, z, r) in enumerate(places):
            n = (10, 7 if i < 7 else 6)[p.level]
            if p.level == 0:
                rows = [(-0.12, r, "rubber"), (0, r, "rubber"), (0.004, r * 0.80, "olive"), (-0.035, r * 0.34, "olive"), (0.02, 0.0, "olive")]
            else:
                rows = [(0, r, "rubber"), (0.004, r * 0.78, None)]
            if i == 7:  # the driving sprocket is bare metal
                rows = [(d, q, "steel" if strip == "rubber" else strip) for d, q, strip in rows]
            lathe(p, (s * x, y, z), (s, 0, 0), rows, n, 0.6)
            if p.level == 1:
                hub = [(s * (x + 0.004), y - s * r * 0.78 * math.cos(2 * math.pi * k / n), z + r * 0.78 * math.sin(2 * math.pi * k / n)) for k in range(n)][::-1]
                c = CELLS.index("wheel") % 16
                p.face(hub, [p.sheet.uv("cells1", (c + 0.5 + 0.36 * (q[1] - y) / r) / 16, 0.5 - 0.36 * (q[2] - z) / r) for q in hub])
        wall = [(IN - 0.01, -1.30, 0.16), (IN - 0.01, 1.38, 0.16), (IN - 0.01, 1.38, SILL), (IN - 0.01, -1.30, SILL)]
        if p.level == 0:
            p.quad(flip(wall, s), "dark", 0.5)
        else:  # no inside of the track to be seen: a dark plate just behind the wheels
            plate = [(s * (x - 0.006), *q) for k, q in enumerate(inner) if math.dist(q, inner[k - 1]) > 1e-4][::s]
            p.face(plate, [p.sheet.uv("dark", 0.1 * q[1], q[2]) for q in plate])
        inside = [(-1.20, 0.10), (-1.33, 0.17), (-1.377, 0.285), (-1.33, 0.40), (-1.20, 0.45)][::s]  # the track's inner side ahead of the hull
        p.face([(s * IN, *q) for q in inside], [p.sheet.uv("dark", 0.1, 0.5)] * 5)


def hull(p):
    shown, fine = p.level < 2, p.level == 0
    nose, slope = (-1.42, 0.35), (DECK - 0.35) / 0.68  # the glacis is one plane from the nose to the deck
    y1 = nose[0] + (SILL - nose[1]) / slope
    y2 = nose[0] + (DECK - nose[1]) / slope
    a, w, back = IN + 0.01, OUT + 0.012, 1.42
    p.quad([(-a, -1.27, 0.15), (a, -1.27, 0.15), (a, *nose), (-a, *nose)], "olive", 0.12)
    p.quad([(-a, *nose), (a, *nose), (a, y1, SILL), (-a, y1, SILL)], "olive", 0.12, 0.3, (0.5, 0.9))
    p.quad([(-w, y1, SILL), (w, y1, SILL), (w, y2, DECK), (-w, y2, DECK)], "olive", 0.17, 0.5, (0, 0.6))
    for s in (-1, 1):
        ring = [(s * w, y1, SILL), (s * w, back, SILL), (s * w, back, DECK), (s * w, y2, DECK)]
        ring = ring if s > 0 else ring[::-1]
        p.face(ring, [p.sheet.uv("olive", 0.4 + GRAIN * 1.6 * q[1], 0.95 - (q[2] - SILL) * 3.8) for q in ring])
        if shown:
            cheek = [(-1.45, SILL - 0.07), nose, (-1.27, 0.15), (y1, SILL), (-1.36, SILL + 0.005)]
            for x, ring in ((a + 0.001, cheek), (a - 0.001, cheek[::-1])):  # stands above the glacis as well, so both sides show
                ring = [(s * x, *q) for q in ring[::s]]
                p.face(ring, [p.sheet.uv("olive", 0.05 + GRAIN * q[1], 0.9 - q[2]) for q in ring])
            flap = [(a, -1.45, SILL - 0.07), (OUT + 0.01, -1.45, SILL - 0.07), (OUT + 0.01, -1.36, SILL + 0.005), (a, -1.36, SILL + 0.005)]
            p.sheet2(flip(flap, s), "olive", 0.03, 0.1, (0.3, 0.8), back="dark")
            flap = [(a, -1.36, SILL + 0.005), (OUT + 0.01, -1.36, SILL + 0.005), (OUT + 0.01, y1 + 0.01, SILL + 0.005), (a, y1 + 0.01, SILL + 0.005)]
            p.sheet2(flip(flap, s), "olive", 0.03, 0.2, (0.2, 0.7), back="dark")
            p.sheet2(flip([(OUT + 0.01, 1.43, SILL - 0.15), (a, 1.43, SILL - 0.15), (a, 1.42, SILL), (OUT + 0.01, 1.42, SILL)], s), "rubber", 0.1)
            p.quad(flip([(OUT + 0.012, y1, SILL), (a - 0.02, y1, SILL), (a - 0.02, back, SILL), (OUT + 0.012, back, SILL)], s), "dark", 0.3)
    p.quad([(a, back, 0.16), (-a, back, 0.16), (-a, back, SILL), (a, back, SILL)], "olive", 0.12, 0.6)
    p.quad([(w, back, SILL), (-w, back, SILL), (-w, back, DECK), (w, back, DECK)], "olive", 0.14, 0.2)
    lid(p, [(-w, y2, DECK), (w, y2, DECK), (w, back, DECK), (-w, back, DECK)])
    if not shown:
        for s in (-1, 1):  # mudguard and travel lock
            p.quad(flip([(a, -1.45, SILL - 0.07), (OUT + 0.01, -1.45, SILL - 0.07), (OUT + 0.01, y1 + 0.01, SILL + 0.01), (a, y1 + 0.01, SILL + 0.01)], s), "olive", 0.03, 0.2, (0.2, 0.7))
            p.tube((s * 0.20, -1.00, 0.55), (s * 0.08, -1.21, 0.95), 0.024, "olive", 3)
        return
    on = lambda x, y, up=0.0: (x, y, nose[1] + (y - nose[0]) * slope + up)  # a place on the glacis
    p.pic([on(0.12, -1.12, 0.005), on(0.60, -1.12, 0.005), on(0.60, -0.80, 0.005), on(0.12, -0.80, 0.005)], "louvres")
    with p.at(-0.36, -0.60, 0, DECK):  # driver
        lathe(p, (0, 0, 0), (0, 0, 1), [(0, 0.145, "olive"), (0.045, 0.12, "olive"), (0.05, 0, "olive")], (10, 6)[p.level])
        if fine:
            for turn in (-38, 0, 38):
                with p.at(0, 0, turn):
                    p.box(-0.04, -0.185, 0.04, -0.13, 0, 0.055, "olive", top="olive")
                    p.quad([(-0.032, -0.187, 0.015), (0.032, -0.187, 0.015), (0.032, -0.187, 0.048), (-0.032, -0.187, 0.048)], "canopy", 0.05, 0.03)
    p.cube(0.16, -0.70, 0.60, -0.44, DECK, DECK + 0.025, "olive", "louvres")  # engine air
    for s in (-1, 1):
        with p.at(s * 0.56, -1.17, 0, SILL + 0.03):
            p.box(-0.065, -0.07, 0.065, 0.04, 0, 0.12, "olive", top="olive")
            p.pic([(-0.055, -0.073, 0.01), (0.055, -0.073, 0.01), (0.055, -0.073, 0.11), (-0.055, -0.073, 0.11)], "headlamp")
            if fine:
                for x in (-0.085, 0.085):
                    p.tube((x, -0.11, -0.02), (x, -0.10, 0.15), 0.008, "steel", 3)
                p.tube((-0.085, -0.10, 0.15), (0.085, -0.10, 0.15), 0.008, "steel", 3)
        if fine:
            p.tube((s * 0.30, -1.36, 0.25), (s * 0.30, -1.45, 0.25), 0.03, "steel", 5, "steel")  # towing eyes
        for y0, y1_ in ((-0.52, 0.02), (0.10, 0.62), (0.70, 1.18))[: 3 if fine else 2]:  # bins along the sponsons
            p.quad(flip([(w + 0.045, y0, SILL + 0.02), (w + 0.045, y1_, SILL + 0.02), (w + 0.045, y1_, DECK - 0.02), (w + 0.045, y0, DECK - 0.02)], s), "olive", 0.08, 0.3 + y0)
            if fine:
                p.quad(flip([(w, y0, SILL + 0.02), (w + 0.045, y0, SILL + 0.02), (w + 0.045, y0, DECK - 0.02), (w, y0, DECK - 0.02)], s), "olive", 0.02)
                p.quad(flip([(w + 0.045, y1_, SILL + 0.02), (w, y1_, SILL + 0.02), (w, y1_, DECK - 0.02), (w + 0.045, y1_, DECK - 0.02)], s), "olive", 0.02)
            p.quad(flip([(w + 0.045, y0, DECK - 0.02), (w + 0.045, y1_, DECK - 0.02), (w, y1_, DECK - 0.02), (w, y0, DECK - 0.02)], s), "olive", 0.06)
    lathe(p, (w + 0.05, -0.98, 0.575), (0, 1, 0), [(0, 0, "dark"), (0, 0.045, "steel"), (0.34, 0.045, "steel"), (0.34, 0, "steel")], 6 if fine else 4)  # exhaust
    if fine:
        for k in range(5):  # spare links across the nose
            x = -0.40 + 0.115 * k
            p.quad([on(x, -1.30, 0.006), on(x + 0.10, -1.30, 0.006), on(x + 0.10, -1.16, 0.006), on(x, -1.16, 0.006)], "track", 1 / 16, k / 16)
        line = [(-0.66, -0.70, DECK + 0.015), (-0.66, -0.36, DECK + 0.015), (-0.58, -0.28, DECK + 0.015), (0.58, -0.36, DECK + 0.015), (0.66, -0.42, DECK + 0.015), (0.66, -0.72, DECK + 0.015)]
        for q, r in zip(line, line[1:]):
            p.tube(q, r, 0.013, "steel", 4)  # towing cable

    # Travel lock, swung up and open now that the barrel is free.
    top = (0.0, -1.20, 0.86)
    for s in (-1, 1):
        p.tube(on(s * 0.20, -1.00), (s * 0.075, top[1], top[2]), 0.022, "olive", 5 if fine else 4)
        p.tube((s * 0.075, top[1], top[2]), (s * 0.095, top[1] - 0.02, top[2] + 0.10), 0.022, "olive", 4, "olive")
    p.tube((-0.085, top[1], top[2]), (0.085, top[1], top[2]), 0.024, "olive", 4, "olive")
    if fine:
        p.tube((-0.14, -1.095, 0.67), (0.14, -1.095, 0.67), 0.014, "olive", 4)


def spade(p):
    """Recoil spade let down behind the hull."""
    y0, y1 = 1.56, 1.70
    plate = [(0.50, y1, 0.0), (-0.50, y1, 0.0), (-0.50, y0, 0.36), (0.50, y0, 0.36)]
    p.sheet2(plate, "olive", 0.12, 0.4)
    if p.level == 2:
        return
    p.box(-0.52, y0 - 0.03, 0.52, y0 + 0.03, 0.34, 0.40, "olive", top="olive", below=True)
    for s in (-1, 1):
        p.tube((s * 0.36, 1.41, 0.40), (s * 0.36, y0, 0.37), 0.032, "olive", 4)
        if p.level == 0:
            p.tube((s * 0.28, 1.41, 0.24), (s * 0.28, 1.63, 0.17), 0.026, "steel", 5)  # rams
            for x in (0.12, 0.40):
                p.sheet2([(s * x, y1, 0.02), (s * x, y1 + 0.05, 0.02), (s * x, y0 + 0.05, 0.33), (s * x, y0, 0.33)], "olive", 0.05)


# Outline of the turret, right half from front to rear: (x, y) at its foot, its shoulder and its roof.
FOOT = [(0.30, -0.30), (0.56, -0.08), (0.60, 0.45), (0.58, 1.20), (0.46, 1.30)]
SHOULDER = [(0.32, -0.36), (0.63, -0.10), (0.68, 0.45), (0.65, 1.24), (0.50, 1.36)]
ROOF = [(0.27, -0.06), (0.49, 0.08), (0.54, 0.45), (0.53, 1.14), (0.42, 1.25)]
LOW_, MID, HIGH = 0.71, 0.86, 1.25


def turret(p):
    shown, fine = p.level < 2, p.level == 0
    keep = range(5)
    ring = lambda half, z: [(half[k][0], half[k][1], z) for k in keep] + [(-half[k][0], half[k][1], z) for k in reversed(keep)]
    if shown:
        p.drum(0, 0.50, DECK, LOW_ + 0.01, 0.56, "dark", sides=(14, 7)[p.level])
    low, mid, high = ring(FOOT, LOW_), ring(SHOULDER, MID), ring(ROOF, HIGH)
    # the rings start at the right front corner: anticlockwise from above
    loft(p, low, mid, rows=(0.6, 1.0))
    loft(p, mid, high, rows=(0.0, 0.62))
    lid(p, high)
    if fine:
        lid(p, low[::-1], "dark")
    if not shown:
        p.box(0.10, 0.26, 0.38, 0.54, HIGH, HIGH + 0.09, "olive", top="olive")
        p.box(-0.355, 0.05, -0.245, 0.17, HIGH, HIGH + 0.11, "olive", top="olive")
        p.box(0.645, 0.57, 0.765, 1.18, 0.86, 1.08, "olive", top="olive")
        lathe(p, (0.0, 1.38, 1.13), (1, 0, 0), [(-0.50, 0, "net"), (-0.50, 0.10, "net"), (0.50, 0.10, "net"), (0.50, 0, "net")], 4)
        lathe(p, (-0.68, -0.02, 1.02), (0, 1, 0), [(0, 0, "net"), (0, 0.10, "net"), (0.80, 0.10, "net"), (0.80, 0, "net")], 4)
        return

    # A place on the sloping right wall between y and the shoulder; u runs 0 to 1 up the wall.
    def wall(y, u, off=0.0):
        a, b = (0.68, 0.54) if y > 0.45 else (0.68 - (0.45 - y) * 0.09, 0.54 - (0.45 - y) * 0.13)
        if y > 0.45:
            a, b = 0.68 - (y - 0.45) * 0.038, 0.54 - (y - 0.45) * 0.0145
        return (a + (b - a) * u + off, y, MID + (HIGH - MID) * u + off * 0.36)

    n = (10, 6)[p.level]
    # Commander's cupola with its machine gun on the right, the loader's hatch on the left.
    lathe(p, (0.24, 0.40, HIGH), (0, 0, 1), [(0, 0.17, "olive"), (0.05, 0.165, "olive"), (0.085, 0.12, "olive"), (0.10, 0, "olive")], n)
    lathe(p, (-0.26, 0.42, HIGH), (0, 0, 1), [(0, 0.145, "olive"), *([(0.03, 0.135, "olive")] if fine else []), (0.035, 0, "olive")], n)
    gun = np.array((0.24, 0.20, HIGH + 0.15))
    p.tube(gun + (0, -0.02, -0.12), gun, 0.018, "steel", 4)
    p.box(0.205, 0.12, 0.275, 0.42, HIGH + 0.125, HIGH + 0.185, "steel", top="steel", below=fine)
    p.tube(gun + (0, -0.06, 0.005), gun + (0, -0.46, 0.03), 0.013, "steel", 5 if fine else 3, "dark" if fine else None)
    if fine:
        p.ammo(0.34, 0.24, 90, HIGH + 0.10, size=0.6)
        for k in range(5):  # vision blocks
            a = math.radians(-162 + 36 * k)
            with p.at(0.24 + 0.150 * math.cos(a), 0.40 + 0.150 * math.sin(a), math.degrees(a) + 90, HIGH + 0.035):
                p.box(-0.032, -0.022, 0.032, 0.02, 0, 0.04, "dark", top="olive")
    # Panoramic sight on the left front, ventilator behind.
    with p.at(-0.30, 0.10, 0, HIGH):
        p.box(-0.055, -0.05, 0.055, 0.07, 0, 0.11, "olive", top="olive")
        p.quad([(-0.042, -0.053, 0.035), (0.042, -0.053, 0.035), (0.042, -0.053, 0.095), (-0.042, -0.053, 0.095)], "canopy", 0.05, 0.03)
    lathe(p, (0.02, 0.86, HIGH), (0, 0, 1), [(0, 0.10, "olive"), (0.04, 0.10, "olive"), (0.065, 0, "olive")], n - 2)

    # Side doors, with hinges and a rail; rungs below.
    for s in (-1, 1):
        if s > 0:
            q = [wall(y, u, 0.012 if fine else 0.004) for y, u in ((0.12, 0.06), (0.46, 0.06), (0.46, 0.86), (0.12, 0.86))]
            p.quad(q, "olive", 0.03, 0.30, (0.1, 0.9))
            for e, f in ((0, 3), (1, 2), (3, 2)) if fine else ():
                p.tube(q[e], q[f], 0.009, "olive", 3)
            if fine:
                for u in (0.25, 0.7):
                    p.tube(wall(0.10, u, 0.018), wall(0.18, u, 0.018), 0.014, "steel", 4, "steel")
        if fine:
            line = [wall(0.56, 0.93, 0.0), wall(0.58, 0.93, 0.04), wall(1.08, 0.93, 0.04), wall(1.10, 0.93, 0.0)]
            for a, b in zip(line, line[1:]):
                p.tube((s * a[0], *a[1:]), (s * b[0], *b[1:]), 0.009, "steel", 3)
    # Cans and a box in a rack on the right.
    for k in range(3 if fine else 0):
        with p.at(0.70, 0.62 + 0.115 * k, 90, 0.87):
            p.cube(-0.05, -0.055, 0.05, 0.055, 0, 0.25, "jerry_side", "jerry_side", "jerry")
    if not fine:
        p.cube(0.645, 0.57, 0.755, 0.90, 0.87, 1.12, "jerry", "jerry_side", "jerry")
    p.box(0.64, 0.54, 0.77, 1.20, 0.845, 0.865, "steel", top="steel", below=True)
    p.crate(0.70, 1.07, 0.24, 0.12, 0.15, 0.865, 90, "ammo")

    # The camouflage net, one long bundle on the left side and one over the rear rack.
    def bundle(a, along, long, r, strip="net"):
        k = max(3, round(long / 0.2)) if fine else 1
        rows = [(0, 0, strip), (0.0, r * 0.78, strip)]
        for i in range(k):
            rows.append((long * (i + 0.5) / k, r * (1.10 if i % 2 else 0.98), strip))
            if fine and strip == "net" and i % 2 == 0 and i < k - 1:  # a strap draws it in
                d = long * (i + 1) / k
                rows += [(d - 0.013, r * 0.86, "rubber"), (d + 0.013, r * 0.86, strip)]
        rows += [(long - 0.01, r * 0.75, strip), (long, 0, strip)]
        lathe(p, a, along, rows, (8, 5)[p.level], 1.1)
    bundle((-0.72, 0.0, 0.985), (0, 1, 0), 0.98, 0.105)
    p.box(-0.82, 0.02, -0.63, 0.96, 0.855, 0.875, "steel", top="steel", below=True)
    bundle((-0.52, 1.40, 1.09), (1, 0, 0), 1.04, 0.105)
    bundle((-0.40, 1.07, HIGH + 0.065), (1, 0.06, 0), 0.62, 0.07, "tarp")
    # Rear rack and the two doors of the magazine below it.
    p.box(-0.50, 1.33, 0.50, 1.50, 0.965, 0.985, "steel", top="steel", below=True)
    for s in (-1, 1):
        if fine:
            p.tube((s * 0.49, 1.49, 0.98), (s * 0.49, 1.49, 1.12), 0.010, "steel", 3)
        p.quad([(s * 0.21 + 0.19, 1.345, 0.735), (s * 0.21 - 0.19, 1.345, 0.735), (s * 0.21 - 0.19, 1.375, 0.95), (s * 0.21 + 0.19, 1.375, 0.95)], "olive", 0.03, 0.55 + 0.1 * s)
    # Smoke dischargers on the cheeks.
    for s in (-1, 1) if fine else ():
        for k in range(3):
            q = np.array((s * (0.44 + 0.055 * k), -0.20 + 0.055 * k, 0.97))
            d = np.array((s * 0.35, -0.85, 0.5))
            p.tube(q, q + d * 0.13, 0.024, "olive", 4, "dark")
    # Aerials.
    for x, y, high_ in ((0.42, 1.10, 0.95), (-0.44, 1.02, 0.75)):
        if fine:
            p.tube((x, y, HIGH), (x, y, HIGH + 0.06), 0.02, "dark", 4)
        p.tube((x, y, HIGH + 0.05), (x + 0.02, y + 0.10, HIGH + high_), 0.006, "dark", 3)


def cannon(p):
    n = (12, 7, 6)[p.level]
    if p.level == 2:
        lathe(p, TRUNNION, AXIS, [(0, 0.15, "olive"), (0.36, 0.12, "olive"), (0.36, 0.062, "olive"), (1.17, 0.058, "olive"), (1.19, 0.088, "olive"), (1.48, 0.088, "olive"), (1.50, 0.054, "olive"), (MUZZLE - 0.24, 0.052, "olive"), (MUZZLE - 0.24, 0.09, "steel"), (MUZZLE, 0.09, "dark"), (MUZZLE, 0, "dark")], n)
        return
    # Mantlet: a heavy block in the sloping front that turns with the gun.
    side = np.array((1.0, 0, 0))
    up = np.cross(side, AXIS)
    up = up if up[2] > 0 else -up
    box = lambda d, w, h: [tuple(TRUNNION + AXIS * d + side * x + up * z) for x, z in ((-w, -h), (w, -h), (w, h), (-w, h))]
    a, b = box(-0.06, 0.235, 0.20), box(0.20, 0.19, 0.155)
    for k in range(4):
        j = (k + 1) % 4
        p.quad([a[j], a[k], b[k], b[j]][::-1], "olive", 0.05, 0.1 * k)
    p.quad(b, "olive", 0.04, 0.2)
    collar = [(0.19, 0.135, "tarp"), (0.25, 0.122, "tarp"), (0.31, 0.135, "tarp"), (0.37, 0.115, "tarp")] if p.level == 0 else [(0.19, 0.135, "tarp"), (0.37, 0.115, "tarp")]
    m = MUZZLE
    # Two baffles with dark ports between them make the muzzle brake.
    lathe(p, TRUNNION, AXIS, collar + [(0.38, 0.09, "olive"), (0.79, 0.075, "olive"), (1.16, 0.060, "olive"), (1.19, 0.088, "olive"), (1.47, 0.088, "olive"), (1.50, 0.056, "olive"),
                              (m - 0.27, 0.050, "steel"), (m - 0.24, 0.086, "steel"), (m - 0.18, 0.090, "steel"), (m - 0.18, 0.05, "dark"), (m - 0.11, 0.05, "dark"), (m - 0.11, 0.092, "steel"),
                              (m, 0.080, "steel"), (m, 0.044, "dark"), (m - 0.03, 0, "dark")], n)
    for s in (-1, 1):  # webs that carry the front baffle above and below
        c = TRUNNION + AXIS * (m - 0.20) + up * 0.055 * s
        if p.level == 0:
            p.tube(c, c + AXIS * 0.10, 0.030, "steel", 4)
        q = TRUNNION + side * 0.10 * s + up * 0.075  # recoil cylinders
        p.tube(q + AXIS * 0.18, q + AXIS * 0.60, 0.036, "olive", 6 if p.level == 0 else 4, "steel")


def build(sheet, level):
    p = Part(sheet, level)
    tracks(p)
    hull(p)
    spade(p)
    turret(p)
    cannon(p)
    return p.done()
