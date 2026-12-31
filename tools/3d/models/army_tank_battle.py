"""The model army_tank_battle, a main battle tank of 1960 to 1990, built by tools/3d/army.py.

A generic low tank with a cast bowl of a turret: smooth gun with fume extractor, infrared searchlight beside it, rubber
skirts over six wheels a side, snorkel and boxes round the back of the turret, two fuel drums over the tail."""
from army import *

GUN, MUZZLE = (0.0, -0.50, 0.785), (0.0, -2.38, 0.845)
SPOTS = {"loc_cannon": MUZZLE}
AXLES = [-0.98 + 0.395 * k for k in range(6)]
INNER, OUTER, FENDER = 0.45, 0.72, 0.755  # inside and outside of a track, edge of the mudguard
SHELL = ((0.590, 0.92), (0.675, 1.0), (0.775, 0.965), (0.870, 0.83), (0.940, 0.60), (0.972, 0.33))  # turret: height, share of its plan


def skin(p, points, s=0.45, strip="camo", high=0.6):
    """Any flat plate, first edge lowest, with the pattern at one scale all over the tank."""
    q = [np.array(a, float) for a in points]
    u = (q[1] - q[0]) / np.linalg.norm(q[1] - q[0])
    n = np.cross(u, q[-1] - q[0])
    v = np.cross(n / np.linalg.norm(n), u)
    up = [float((a - q[0]) @ v) for a in q]
    tall = max(high, max(up))
    p.face(points, [p.sheet.uv(strip, s + float((a - q[0]) @ u) / (16 * tall), 1 - b / tall) for a, b in zip(q, up)])


def lathe(p, a, b, profile, strip, sides, s=0.45, rows=(0.05, 0.95), long=9.6):
    """Turned body on the line from a to b. profile: (distance from a, radius), outwards from a; radius 0 closes an end."""
    a, d = np.array(a, float), np.array(b, float) - np.array(a, float)
    d /= np.linalg.norm(d)
    u = np.cross((0, 0, 1.0) if abs(d[2]) < 0.9 else (0, 1.0, 0), d)
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    spin = [2 * math.pi * (k + 0.5) / sides for k in range(sides)]
    ring = [math.cos(t) * u + math.sin(t) * v for t in spin]
    shade = [rows[0] + (rows[1] - rows[0]) * (0.5 - 0.5 * r[2]) for r in ring]  # light above, dark below, no seam
    for (l0, r0), (l1, r1) in zip(profile, profile[1:]):
        for k in range(sides):
            m = (k + 1) % sides
            spots = [(l0, r0, k), (l0, r0, m), (l1, r1, m), (l1, r1, k)]
            if r0 < 1e-6:
                spots.pop(0)
            elif r1 < 1e-6:
                spots.pop(2)
            p.face([tuple(a + d * l + ring[i] * r) for l, r, i in spots], [p.sheet.uv(strip, s + (l + (r if r0 != r1 else 0)) / long, shade[i]) for l, r, i in spots])


def slab(p, ring, x0, x1, strip="camo", skip=(), s=0.45, high=0.6):
    """Side outline (y, z), anticlockwise seen from +x, drawn from x0 to x1. skip: edges by number, "l", "r"."""
    for k, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        if k not in skip:
            skin(p, [(x0, *a), (x0, *b), (x1, *b), (x1, *a)], s + 0.05 * k, strip, high)
    if "r" not in skip:
        skin(p, [(x1, *q) for q in ring], s, strip, high)
    if "l" not in skip:
        skin(p, [(x0, *q) for q in ring[:1] + ring[:0:-1]], s + 0.2, strip, high)


def round_wheel(p, side, y, z, r, tyre=True):
    """Road wheel: rubber tyre, dished disc, hub. Level 1, and the end wheels half hidden by the skirt, take the painted disc."""
    n = (12, 10)[p.level]
    x = side * (OUTER - 0.012)
    if p.level or not tyre:
        ring = [2 * math.pi * k / n for k in range(n)][::side]
        p.face([(x, y + r * math.cos(t), z + r * math.sin(t)) for t in ring], [p.sheet.uv("run", (192 + 31 * math.cos(t)) / 1024, (42 - 31 * math.sin(t)) / 80) for t in ring])
        return
    a, b = (x - side * 0.10, y, z), (x, y, z)
    lathe(p, a, b, ((0, r), (0.10, r), (0.10, r * 0.80)), "rubber", n)
    lathe(p, a, b, ((0.10, r * 0.80), (0.065, r * 0.45), (0.115, 0)), "olive", n, 0.02, (0.15, 0.6))


def tracks(p):
    outer = [(-0.98, 0.0), (1.02, 0.0), (1.30, 0.12), (1.41, 0.24), (1.37, 0.37), (1.24, 0.435), (-1.20, 0.435), (-1.36, 0.36), (-1.40, 0.24), (-1.29, 0.11)]
    if p.level == 2:
        outer = [outer[k] for k in (0, 1, 3, 5, 6, 8)]
    middle = np.mean(outer, axis=0)
    inner = [tuple(np.array(q) + (0.045 * np.sign(middle[0] - q[0]) * (0.0 if abs(q[0]) < 1.1 else 1), 0.045 * np.sign(0.23 - q[1]))) for q in outer]
    for side in (-1, 1):
        x0, x1 = sorted((side * INNER, side * OUTER))
        run = 0.0
        for k, (a, b) in enumerate(zip(outer, outer[1:] + outer[:1])):
            step = math.dist(a, b) / 1.5
            uv = lambda s, t: p.sheet.uv("track", s, t)
            if a[1] < 0.43 or b[1] < 0.43:  # the top run is under the mudguard
                p.face([(x1, *a), (x0, *a), (x0, *b), (x1, *b)], [uv(run, 0), uv(run, 1), uv(run + step, 1), uv(run + step, 0)])
            c, d = inner[k], inner[(k + 1) % len(inner)]
            x = side * OUTER
            if p.level < 2:
                q = [(x, *a), (x, *b), (x, *d), (x, *c)]
                p.face(q if side > 0 else q[::-1], [uv(run, 0.02), uv(run + step, 0.02), uv(run + step, 0.2), uv(run, 0.2)][::side])
                if k != 5:  # inside of the links, seen between the wheels; the top run is hidden
                    p.quad([(x0, *c), (x1, *c), (x1, *d), (x0, *d)], "dark", 0.3)
            run += step
        x = side * OUTER
        # the inner side, seen past the bow from low down
        p.face([(side * INNER, *a) for a in outer][::-side], [p.sheet.uv("dark", a[0] / 3, 0.5) for a in outer][::-side])
        if p.level == 2:
            p.face([(x, *a) for a in outer][::side], [p.sheet.uv("run", (a[0] + 1.38) / 3.16, 1 - a[1] / 0.435) for a in outer][::side])
            continue
        for y in AXLES:
            round_wheel(p, side, y, 0.045 + 0.165, 0.165)
        for y, z in ((-1.235, 0.265), (1.245, 0.270)):  # idler and driving wheel
            round_wheel(p, side, y, z, 0.125, False)


def hull(p):
    fine, shown = p.level == 0, p.level < 2
    ring = [(-1.24, 0.13), (1.32, 0.13), (1.44, 0.30), (1.42, 0.60), (-0.74, 0.62), (-1.50, 0.385)]
    slab(p, ring, -INNER, INNER, skip=(0, "l", "r"), s=0.42, high=0.92)
    for side in (-1, 1):  # flanks, dark behind the wheels
        q = [(side * INNER, *a) for a in ring]
        q = q if side > 0 else q[:1] + q[:0:-1]
        p.face(q, [p.sheet.uv("dark", a[1] / 3, 0.5) for a in q])
        q = [(side * (INNER + 0.002), *a) for a in ((-1.275, 0.455), (1.43, 0.455), (1.42, 0.60), (-0.74, 0.62))]
        skin(p, q if side > 0 else [q[1], q[0], q[3], q[2]], 0.5)  # what shows above the mudguard
        x0, x1 = sorted((side * INNER, side * FENDER))
        # mudguard with its turned-down ends
        line = [(-1.53, 0.33), (-1.44, 0.455), (1.40, 0.455), (1.49, 0.36)]
        for k, (a, b) in enumerate(zip(line, line[1:])):
            q = [(x0, *b), (x1, *b), (x1, *a), (x0, *a)]
            skin(p, [(x0, *a), (x1, *a), (x1, *b), (x0, *b)], 0.50 + 0.1 * k)
            if shown:
                p.quad([(a_[0], a_[1], a_[2] - 0.002) for a_ in q], "dark", 0.1)
        # boxes and flat fuel tanks along the mudguard
        outer = FENDER - 0.015
        parts = ((-0.86, -0.36), (-0.34, 0.20), (0.22, 0.66), (0.68, 1.30)) if fine else ((-0.86, 0.20), (0.22, 1.30)) if shown else ((-0.86, 1.30),)
        for k, (y0, y1) in enumerate(parts):
            a, b, top = side * (INNER - 0.01), side * outer, 0.605 - 0.018 * (k % 2)
            box = [(y0, 0.455), (y1, 0.455), (y1, top), (y0 + (0.10 if k == 0 else 0), top)]
            slab(p, box, *sorted((a, b)), skip=(0, "l" if side > 0 else "r"), s=0.44 + 0.13 * k + (0.07 if side > 0 else 0))
            if fine:
                for y in (y0 + 0.13, y1 - 0.09):  # straps
                    p.box(*sorted((side * (outer - 0.20), side * (outer + 0.006)))[:1], y, sorted((side * (outer - 0.20), side * (outer + 0.006)))[1], y + 0.022, 0.46, top + 0.006, "steel", top="steel")
        # rubber skirt in sheets, its foot worn uneven, under a steel rail
        n = (7, 7, 1)[p.level]
        long = 2.62 / n
        for k in range(n):
            y0, y1 = -1.30 + k * long, -1.30 + (k + 1) * long - (0.012 if shown else 0)
            foot = 0.245 + (0.022 * math.sin(2.3 * k + side) if shown else 0)
            x, flare = side * (FENDER + 0.004), side * (0.022 if fine and k % 3 == 1 else 0.008)
            q = [(x + flare, y0, foot), (x + flare, y1, foot + (0.012 if fine else 0)), (x, y1, 0.46), (x, y0, 0.46)]
            q = q if side > 0 else [q[1], q[0], q[3], q[2]]
            strip = "camo" if k == 0 and shown else "rubber"
            p.sheet2(q, strip, 0.06, 0.45, back="dark") if shown else p.quad(q, strip, 0.3)
        if shown:
            a, b = sorted((side * (FENDER - 0.01), side * (FENDER + 0.014)))
            p.box(a, -1.32, b, 1.34, 0.440, 0.472, "olive", top="olive")
    for side in (-1, 1):  # fuel drums
        r, mid = 0.128, side * 0.235
        ends = ((0, 0), (0, r * 0.9), (0.014, r), (0.396, r), (0.41, r * 0.9), (0.41, 0)) if fine else ((0, 0), (0, r), (0.41, r), (0.41, 0))
        lathe(p, (mid - 0.205, 1.565, 0.62), (mid + 0.205, 1.565, 0.62), ends, "olive", (12, 9, 6)[p.level], 0.03 if side > 0 else 0.52, (0.08, 0.92), 5)
    if not shown:
        p.pic([(-0.38, 0.76, 0.624), (0.38, 0.76, 0.624), (0.38, 1.32, 0.612), (-0.38, 1.32, 0.612)], "grille")
        return

    # Bow: splash board, driver's hatch, lamps, spare links, tow hooks.
    slope = lambda y, up=0.0: 0.62 + (y + 0.74) * 0.235 / 0.76 + up
    for side in (-1, 1):
        q = [(0, -1.24, slope(-1.24)), (side * 0.43, -1.02, slope(-1.02)), (side * 0.43, -1.05, slope(-1.02, 0.055)), (0, -1.27, slope(-1.24, 0.055))]
        p.sheet2(q if side > 0 else [q[1], q[0], q[3], q[2]], "olive", 0.12, 0.1)
        p.box(side * 0.33 - 0.055, -1.335, side * 0.33 + 0.055, -1.26, slope(-1.32), slope(-1.32, 0.115), "olive", top="olive")
        p.pic([(side * 0.33 - 0.05, -1.339, slope(-1.32, 0.012)), (side * 0.33 + 0.05, -1.339, slope(-1.32, 0.012)), (side * 0.33 + 0.05, -1.339, slope(-1.32, 0.108)), (side * 0.33 - 0.05, -1.339, slope(-1.32, 0.108))], "headlamp")
        if fine:
            for x in (-0.075, 0.075):  # lamp guard
                p.tube((side * 0.33 + x, -1.38, slope(-1.38)), (side * 0.33 + x, -1.36, slope(-1.32, 0.14)), 0.008, "steel", 3)
            p.tube((side * 0.33 - 0.08, -1.36, slope(-1.32, 0.14)), (side * 0.33 + 0.08, -1.36, slope(-1.32, 0.14)), 0.008, "steel", 3)
            p.box(side * 0.27 - 0.03, -1.52, side * 0.27 + 0.03, -1.40, 0.29, 0.35, "steel", top="steel", below=True)
    for k in range(5 if fine else 1):  # spare links across the lower bow
        x0, x1 = (-0.215 + 0.088 * k, -0.135 + 0.088 * k) if fine else (-0.215, 0.217)
        a, b = (-1.475, 0.335), (-1.345, 0.205)
        low, high = [(x, b[0] - 0.035, b[1] - 0.035) for x in (x0, x1)], [(x, a[0] - 0.035, a[1] - 0.035) for x in (x1, x0)]
        p.face(low + high, [p.sheet.uv("track", s, t) for s, t in ((0.0, 1), (0.0625 * (1 if fine else 5), 1), (0.0625 * (1 if fine else 5), 0), (0, 0))])
        p.quad([high[1], high[0], (x1, *a), (x0, *a)], "steel", 0.1)
    lathe(p, (0, -0.86, 0.55), (0, -0.86, 1), ((0, 0.12), (0.065, 0.12), (0.075, 0.10), (0.075, 0)), "olive", (12, 7)[p.level], 0.1, (0.3, 0.7))
    if fine:
        for x in (-0.07, 0.07):  # driver's periscopes
            p.box(x - 0.035, -1.01, x + 0.035, -0.965, 0.50, 0.625, "olive", top="olive")
            p.quad([(x - 0.028, -1.013, 0.585), (x + 0.028, -1.013, 0.585), (x + 0.028, -1.013, 0.618), (x - 0.028, -1.013, 0.618)], "canopy", 0.08, 0.02)

    # Engine deck and tail.
    p.box(-0.40, 0.72, 0.40, 1.34, 0.60, 0.632, "olive", top="olive")
    for x0, x1, y0, y1, name in ((-0.36, -0.02, 0.76, 1.02, "louvres"), (0.02, 0.36, 0.76, 1.02, "louvres"), (-0.36, 0.36, 1.06, 1.31, "grille")):
        p.pic([(x0, y0, 0.635), (x1, y0, 0.635), (x1, y1, 0.635), (x0, y1, 0.635)], name)
    p.pic([(0.30, 1.446, 0.33), (-0.30, 1.446, 0.33), (-0.30, 1.434, 0.54), (0.30, 1.434, 0.54)], "louvres")
    for side in (-1, 1):
        x0, x1 = side * 0.235 - 0.205, side * 0.235 + 0.205
        r = 0.128
        for x in (x0 + 0.07, x1 - 0.07) if fine else (side * 0.235,):
            p.tube((x, 1.42, 0.56), (x, 1.60, 0.475), 0.018, "steel", 4)
            p.tube((x, 1.42, 0.40), (x, 1.60, 0.475), 0.018, "steel", 4)
            if fine:
                lathe(p, (x - 0.012, 1.565, 0.62), (x + 0.012, 1.565, 0.62), ((0, r + 0.004), (0.024, r + 0.004)), "dark", 10)
        if fine:
            p.box(side * 0.62 - 0.035, 1.435, side * 0.62 + 0.035, 1.47, 0.465, 0.53, "steel", top="steel")
            p.box(side * 0.27 - 0.03, 1.42, side * 0.27 + 0.03, 1.53, 0.20, 0.26, "steel", top="steel", below=True)
    # Unditching beam under the drums, exhaust on the left mudguard, tow cables.
    lathe(p, (-0.50, 1.50, 0.415), (0.50, 1.50, 0.415), ((0, 0), (0, 0.05), (1.0, 0.05), (1.0, 0)), "tarp", (8, 5)[p.level], 0.02)
    p.box(-0.785, 0.80, -0.735, 1.10, 0.49, 0.59, "steel", top="steel", below=True)
    p.pic([(-0.788, 1.08, 0.50), (-0.788, 0.82, 0.50), (-0.788, 0.82, 0.585), (-0.788, 1.08, 0.585)], "louvres")
    if fine:
        for side in (-1, 1):
            line = [(side * 0.40, 0.66, 0.632), (side * 0.52, 0.70, 0.622), (side * 0.54, 1.10, 0.622), (side * 0.50, 1.32, 0.622), (side * 0.42, 1.40, 0.625)]
            for a, b in zip(line, line[1:]):
                p.tube(a, b, 0.013, "steel", 4)
        p.tube((0.60, -0.30, 0.617), (0.62, 0.30, 0.617), 0.011, "tarp", 4)  # shovel and bar
        p.box(0.575, -0.44, 0.645, -0.29, 0.605, 0.619, "steel", top="steel")


def turret(p):
    fine, shown = p.level == 0, p.level < 2
    n = (24, 16, 12)[p.level]
    rows = SHELL if fine else [SHELL[k] for k in ((0, 1, 3, 4, 5) if shown else (0, 1, 3, 5))]

    def rim(a, f, out=0.0):
        """Point of the plan at angle a: blunt in front, drawn out behind; higher rings sit further back."""
        c, s = math.cos(a), math.sin(a)
        return (0.605 * f + out) * c, -0.10 + ((0.60 if s < 0 else 0.68) * f + out) * s + 0.05 * (1 - f)

    def height(f):  # of the shell above its widest ring
        return float(np.interp(-f, [-q[1] for q in SHELL[1:]], [q[0] for q in SHELL[1:]]))

    turn = [math.pi / 2 + 2 * math.pi * k / n for k in range(n + 1)]  # the seam of the pattern is behind
    for (z0, f0), (z1, f1), t0, t1 in zip(rows, rows[1:], np.linspace(1, 0.1, len(rows)), np.linspace(1, 0.1, len(rows))[1:]):
        for k in range(n):
            a, b = turn[k], turn[k + 1]
            uv = lambda i, t: p.sheet.uv("camo", 0.44 + 0.46 * i / n, t)
            p.face([(*rim(a, f0), z0), (*rim(b, f0), z0), (*rim(b, f1), z1), (*rim(a, f1), z1)], [uv(k, t0), uv(k + 1, t0), uv(k + 1, t1), uv(k, t1)])
    z, f = rows[-1]
    top = [(*rim(a, f), z) for a in turn[:-1]]
    p.face(top, [p.sheet.uv("camo", 0.30 + x / 9.6, 0.5 + y) for x, y, _ in top])

    # Gun: canvas over the mantlet, tube, fume extractor past its middle, collar at the muzzle.
    sides = (12, 7, 4)[p.level]
    long = math.dist(GUN, MUZZLE)
    tube = ((0, 0.052), (0.62, 0.050), (0.66, 0.042), (long - 0.06, 0.036), (long - 0.055, 0.044), (long, 0.044)) if shown else ((0, 0.052), (long, 0.040))
    lathe(p, GUN, MUZZLE, tube, "camo", sides, 0.50, (0.1, 0.9), 5)
    if shown:
        lathe(p, GUN, MUZZLE, ((1.02, 0.041), (1.06, 0.068), (1.31, 0.068), (1.35, 0.039)), "olive", sides, 0.1)
        lathe(p, GUN, MUZZLE, ((long, 0.044), (long, 0.028)), "steel", sides)
        lathe(p, GUN, MUZZLE, ((long - 0.001, 0.028), (long - 0.03, 0)) if fine else ((long, 0.028), (long, 0)), "dark", sides)
    m = (8, 6, 4)[p.level]
    shape = lambda y, w, h, z: [(w * math.cos(2 * math.pi * (k + 0.5) / m), y, z + h * math.sin(2 * math.pi * (k + 0.5) / m)) for k in range(m)]
    cover = [shape(-0.50, 0.235, 0.155, 0.775), shape(-0.70, 0.185, 0.130, 0.785), shape(-0.80, 0.085, 0.080, 0.795), shape(-0.88, 0.052, 0.052, 0.797)]
    cover = cover if fine else [cover[0], cover[1], cover[3]] if shown else [cover[0], cover[3]]
    for j, (a, b) in enumerate(zip(cover, cover[1:])):
        for k in range(m):
            q = (k + 1) % m
            p.quad([a[k], a[q], b[q], b[k]], "tarp", 0.10, 0.13 * k + 0.05 * j)

    # Infrared searchlight on its bracket, right of the gun: a big dark eye.
    x, y, z = 0.265, -0.62, 0.905
    if not shown:
        p.box(x - 0.09, y - 0.13, x + 0.09, y + 0.06, z - 0.09, z + 0.09, "olive", top="olive")
    else:
        lathe(p, (x, y + 0.10, z), (x, y - 0.13, z), ((0, 0), (0, 0.055), (0.07, 0.100), (0.23, 0.106), (0.23, 0.090)), "olive", (14, 8)[p.level], 0.1)
        lathe(p, (x, y + 0.10, z), (x, y - 0.13, z), ((0.23, 0.090), (0.205, 0)) if fine else ((0.23, 0.090), (0.23, 0)), "canopy", (14, 8)[p.level], 0.03, (0.75, 0.98))
        p.box(x - 0.045, y - 0.03, x + 0.045, y + 0.09, z - 0.16, z - 0.06, "steel", below=fine)

    # Commander's cupola with its machine gun on the left, loader's hatch on the right.
    k = (12, 7, 5)[p.level]
    cx, cy = -0.215, -0.02
    lathe(p, (cx, cy, 0.88), (cx, cy, 2), ((0, 0.165), (0.105, 0.155), (0.125, 0.125), (0.135, 0)), "olive", k, 0.08, (0.3, 0.7))
    if not shown:
        p.box(-0.24, 0.52, 0.24, 0.72, 0.68, 0.835, "net", top="net")
        for side in (-1, 1):
            with p.at(*rim(math.radians(90 + side * 54), 1.0, 0.04), side * 54):
                p.box(-0.30, -0.09, 0.30, 0.085, 0.685, 0.845, "olive", top="olive", below=True)
        lathe(p, (-0.40, 0.71, 0.885), (0.44, 0.71, 0.885), ((0, 0), (0, 0.055), (0.84, 0.055), (0.84, 0)), "olive", 4, 0.35, (0.1, 0.9), 5)
        with p.at(cx, cy, 14):
            p.box(-0.03, -0.25, 0.03, 0.10, 1.105, 1.185, "steel", top="steel", below=True)
            p.tube((0, -0.10, 0.98), (0, -0.12, 1.12), 0.025, "steel", 3)
            p.tube((0, -0.2, 1.155), (0, -0.66, 1.195), 0.016, "steel", 3)
        return
    lathe(p, (0.215, 0.02, 0.88), (0.215, 0.02, 2), ((0, 0.145), (0.065, 0.140), (0.078, 0.115), (0.078, 0)), "olive", k, 0.33, (0.3, 0.7))
    for a in (200, 235, 270, 305, 340) if fine else (270,):  # vision blocks
        with p.at(cx, cy, a + 90):
            p.box(-0.032, -0.168, 0.032, -0.135, 0.965, 1.015, "olive", top="olive")
            p.quad([(-0.026, -0.171, 0.975), (0.026, -0.171, 0.975), (0.026, -0.171, 1.008), (-0.026, -0.171, 1.008)], "canopy", 0.08, 0.02)
    with p.at(cx, cy, 14):  # heavy machine gun on a ring mount
        p.tube((0, -0.10, 1.0), (0, -0.13, 1.125), 0.022, "steel", 5 if fine else 3)
        p.box(-0.028, -0.22, 0.028, 0.10, 1.115, 1.185, "steel", top="steel", below=True)
        p.tube((0, -0.20, 1.155), (0, -0.66, 1.195), 0.013, "steel", 6 if fine else 3, "dark")
        p.box(0.03, -0.17, 0.125, -0.03, 1.09, 1.19, "olive", top="olive", below=True)
        if fine:
            p.tube((0, -0.24, 1.159), (0, -0.40, 1.172), 0.020, "dark", 6, "dark")
            p.tube((-0.03, 0.10, 1.15), (-0.03, 0.17, 1.13), 0.010, "dark", 4)
            p.tube((0.03, 0.10, 1.15), (0.03, 0.17, 1.13), 0.010, "dark", 4)
    # gunner's sight, a hooded box
    p.box(-0.10, -0.42, 0.03, -0.27, 0.90, 1.015, "olive", top="olive")
    p.quad([(-0.085, -0.424, 0.945), (0.015, -0.424, 0.945), (0.015, -0.424, 1.0), (-0.085, -0.424, 1.0)], "canopy", 0.10, 0.02)

    # Kit round the back: boxes following the shell, snorkel, net and rolled canvas.
    for a, kind, high in ((22, "olive", 0.15), (50, "olive", 0.17), (130, "olive", 0.17), (158, "olive", 0.14)):
        x, y = rim(math.radians(a), 1.0, 0.045)
        with p.at(x, y, a - 90):
            p.box(-0.155, -0.09, 0.155, 0.085, 0.685, 0.685 + high, kind, top=kind, below=True)
            if fine:
                for s in (-0.09, 0.09):
                    p.box(s - 0.012, 0.0, s + 0.012, 0.092, 0.70, 0.692 + high, "steel", top="steel")
    lathe(p, (-0.40, 0.71, 0.885), (0.44, 0.71, 0.885), ((0, 0), (0, 0.052), (0.80, 0.052), (0.80, 0.064), (0.84, 0.064), (0.84, 0)), "olive", (10, 6)[p.level], 0.35, (0.1, 0.9), 5)
    p.box(-0.24, 0.57, 0.24, 0.72, 0.68, 0.835, "net", top="net", below=True)
    if fine:
        for x in (-0.28, 0.0, 0.30):  # straps of the snorkel
            lathe(p, (x - 0.014, 0.71, 0.885), (x + 0.014, 0.71, 0.885), ((0, 0.057), (0.028, 0.057)), "dark", 8)
            p.tube((x, 0.68, 0.87), (x, 0.42, 0.85), 0.012, "steel", 4)
    # Smoke dischargers on both cheeks.
    for side in (-1, 1):
        for i in range(4 if fine else 2):
            a = math.radians(-90 + side * (50 + (11 if fine else 22) * i + (0 if fine else 5)))
            x, y = rim(a, 0.99)
            out = np.array((math.cos(a) * 0.75, math.sin(a) * 0.75 - 0.35, 0.42))
            out *= 0.135 / np.linalg.norm(out)
            p.tube((x, y, 0.765), (x + out[0], y + out[1], 0.765 + out[2]), 0.030 if fine else 0.040, "olive", 7 if fine else 4, "dark")
        if fine:  # handrail
            spots = [(*rim(math.radians(-90 + side * d), 0.90, 0.035), height(0.90) + 0.02) for d in (97, 112, 127)]
            for a, b in zip(spots, spots[1:]):
                p.tube(a, b, 0.009, "steel", 4)
            for d, q in zip((97, 127), (spots[0], spots[2])):
                p.tube((*rim(math.radians(-90 + side * d), 0.90, -0.01), height(0.90) - 0.01), q, 0.009, "steel", 3)
    p.tube((0.34, 0.30, 0.87), (0.36, 0.36, 1.39), 0.008, "dark", 3)
    if fine:
        p.drum(0.34, 0.30, 0.86, 0.93, 0.028, "steel", cap="steel", sides=8)
        p.box(-0.02, 0.20, 0.10, 0.34, 0.90, 0.99, "steel", top="steel")  # ventilator


def build(sheet, level):
    p = Part(sheet, level)
    tracks(p)
    hull(p)
    turret(p)
    return p.done()
