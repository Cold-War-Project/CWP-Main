"""The model army_tank_modern, battle tank of a networked armoured brigade of 2010 to 2046, built by tools/3d/army.py.

The crew sits in the hull behind three hatches, so the turret is a low faceted shell with nobody in it. What names the
type, from the front: reactive blocks on the glacis, tubes and flat radar plates of the active protection round the
turret, a remote weapon station and a sensor mast on its roof, a small drone on a pad, bar armour round the engine."""
from army import *

GUN_Z = 0.80
SPOTS = {"loc_cannon": (0.0, -2.38, GUN_Z)}
DARK = "night"  # some modules are painted darker: blocks of disruptive paint, and they carry at a distance
# Outline of a track as (y, z), anticlockwise seen from +x: along the ground to the rear, back over the top.
TRACK = [(-1.02, 0.0), (1.04, 0.0), (1.34, 0.13), (1.43, 0.28), (1.34, 0.42), (1.15, 0.47), (-1.15, 0.47), (-1.35, 0.41), (-1.43, 0.28), (-1.32, 0.12)]
WHEELS = [-1.0 + 0.335 * k for k in range(7)]


def mirror(points, s):
    """Four points of the right side, put on the side s; the order turns so that the face still looks outwards."""
    return points if s > 0 else [(-points[i][0], *points[i][1:]) for i in (1, 0, 3, 2)]


def prism(p, low, high, strip, top=None, repeat=None, bottom=None):
    """Body between two outlines with as many points, both anticlockwise seen from above."""
    n = len(low)
    for i in range(n):
        j = (i + 1) % n
        tall = max(math.dist(low[i], high[i]), 0.03)
        p.quad([low[i], low[j], high[j], high[i]], strip, repeat or p.fit(strip, math.dist(low[i], low[j]), max(tall, 0.12)), 0.17 * i)
    for ring, name in ((high, top), (low[::-1], bottom)):
        if name:
            p.face(ring, [p.sheet.uv(name, 0.3 + q[1] * 0.16, 0.5 + 0.7 * max(-0.65, min(0.65, q[0]))) for q in ring])


def slab(p, four, thick, strip, top=None, inset=0.0, repeat=0.12, offset=0.0):
    """Plate standing proud of a surface: its foot is the quad given, anticlockwise from outside."""
    f = [np.array(q, float) for q in four]
    n = np.cross(f[1] - f[0], f[3] - f[0])
    n *= thick / np.linalg.norm(n)
    mid = sum(f) / 4
    h = [q + (mid - q) * inset + n for q in f]
    for i in range(4):
        j = (i + 1) % 4
        p.quad([f[i], f[j], h[j], h[i]], strip, repeat, offset, (0.55, 0.95))
    if top in CELLS:
        p.pic(h, top)
    else:
        p.quad(h, top or strip, repeat, offset, (0.12, 0.8))


def part_of(four, s0, s1, t0, t1):
    """A smaller quad inside a quad: s along its foot, t upwards."""
    a, b, c, d = (np.array(q, float) for q in four)
    spot = lambda s, t: tuple((a * (1 - s) + b * s) * (1 - t) + (d * (1 - s) + c * s) * t)
    return [spot(s0, t0), spot(s1, t0), spot(s1, t1), spot(s0, t1)]


def disc(p, x, y, z, r, s, n):
    """Outer face of a road wheel, a picture of one; tyre only where the model is seen close."""
    ring = [(math.cos(2 * math.pi * (k + 0.5) / n), math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
    c = CELLS.index("wheel")
    if p.level == 0:
        for (a, b), (c0, d) in zip(ring, ring[1:] + ring[:1]):
            face = [(x - 0.10, y + r * a, z + r * b), (x - 0.10, y + r * c0, z + r * d), (x, y + r * c0, z + r * d), (x, y + r * a, z + r * b)]
            p.quad(face if s > 0 else [(-face[i][0], *face[i][1:]) for i in (1, 0, 3, 2)], "rubber", 0.1)
    p.face([(s * x, y + r * a, z + r * b) for a, b in ring[::s]],
           [p.sheet.uv("cells%d" % (c // 16), (c % 16 + 0.5 + 0.485 * a) / 16, 0.5 - 0.485 * b) for a, b in ring[::s]])


def running_gear(p):
    fine = p.level == 0
    for s in (-1, 1):
        line = TRACK if p.level < 2 else [TRACK[i] for i in (0, 1, 3, 5, 6, 8)]
        for a, b in zip(line, line[1:] + line[:1]):
            if a[1] > 0.45 and b[1] > 0.45:
                continue  # the top run lies under the hull
            belt(p, s, a, b)
        # Inner side, seen under the bow and the tail.
        p.poly([(s * 0.46, *q) for q in line[::-s]], "dark", 1, (-1.43, 1.43), 0.0, 0.47, 1.0)
        if p.level == 2:
            p.poly([(s * 0.735, *q) for q in line[::s]], "run", 1, (-1.43, 1.43), 0.0, 0.47, 0.875)
            continue
        inner = [(y * 0.965, 0.035 + z * 0.87) for y, z in line]
        deep = 0.62 if fine else 0.70
        p.poly([(s * deep, *q) for q in inner[::s]], "dark", 1, (-1.43, 1.43), 0.0, 0.47, 1.0)
        for a, b, c, d in zip(line, line[1:] + line[:1], inner[1:] + inner[:1], inner):
            if a[1] > 0.45 and b[1] > 0.45:
                continue
            p.quad(mirror([(0.74, *a), (0.74, *b), (0.74, *c), (0.74, *d)], s), "steel", math.dist(a, b) * 1.5)
            # The links seen from inside, below and behind the wheels.
            p.quad(mirror([(0.74, *d), (0.74, *c), (deep, *c), (deep, *d)], s), "track", math.dist(a, b) / 1.8)
        for y in WHEELS:
            disc(p, 0.725, y, 0.17, 0.138, s, 12 if fine else 8)
        for y in (-1.235, 1.235):
            disc(p, 0.725, y, 0.275, 0.125, s, 10 if fine else 6)


def belt(p, s, a, b):
    """One flat piece of the outside of a track, its links lying across."""
    uv, rep = p.sheet.uv, math.dist(a, b) / 1.8
    pts = [(0.74, *a), (0.46, *a), (0.46, *b), (0.74, *b)]
    spots = [uv("track", 0, 1), uv("track", 0, 0), uv("track", rep, 0), uv("track", rep, 1)]
    if s < 0:
        pts, spots = [(-x, y, z) for x, y, z in pts][::-1], spots[::-1]
    p.face(pts, spots)


def hull(p):
    fine, shown = p.level == 0, p.level < 2
    # Tub between the tracks, then the wide upper hull over them.
    tub = [(-0.46, -1.24, 0.16), (0.46, -1.24, 0.16), (0.46, -1.50, 0.43), (-0.46, -1.50, 0.43)]
    p.quad(tub, "winter", 0.4)
    p.quad([(0.46, 1.36, 0.18), (-0.46, 1.36, 0.18), (-0.46, 1.50, 0.46), (0.46, 1.50, 0.46)], "winter", 0.4)
    glacis = [(-0.74, -1.50, 0.43), (0.74, -1.50, 0.43), (0.74, -0.86, 0.645), (-0.74, -0.86, 0.645)]
    p.quad(glacis, "winter", 0.5)
    p.quad([(-0.74, -0.86, 0.645), (0.74, -0.86, 0.645), (0.74, 1.46, 0.645), (-0.74, 1.46, 0.645)], "winter", 0.7)
    p.quad([(0.74, 1.50, 0.46), (-0.74, 1.50, 0.46), (-0.74, 1.46, 0.645), (0.74, 1.46, 0.645)], "winter", 0.5)
    for s in (-1, 1):
        side = [(s * 0.74, -1.50, 0.43), (s * 0.74, 1.50, 0.46), (s * 0.74, 1.46, 0.645), (s * 0.74, -0.86, 0.645)]
        p.poly(side[::s], "winter", 1, (-1.5, 1.5), 0.40, 0.66, 1.0)
        if shown:  # under the mudguards, so that nobody looks through the hull from the front or rear
            for y0, z0, y1, z1 in ((-1.50, 0.43, -1.0, 0.44), (1.0, 0.44, 1.50, 0.46)):
                p.quad([(q * s, y, z) for q, y, z in ((0.74, y0, z0), (0.46, y0, z0), (0.46, y1, z1), (0.74, y1, z1))][::s], "dark", 0.2)
            for wall in ([(-1.24, 0.16), (-1.0, 0.16), (-1.0, 0.44), (-1.50, 0.43)], [(1.0, 0.16), (1.36, 0.18), (1.50, 0.46), (1.0, 0.44)]):
                p.poly([(s * 0.46, *q) for q in wall[::s]], "dark", 1, (-1.5, 1.5), 0.1, 0.5, 1.0)

    # Reactive blocks: two rows on the glacis with gaps between them, one row below the nose.
    count = (6, 4, 0)[p.level]
    for row, (t0, t1) in enumerate(((0.06, 0.47), (0.53, 0.94))):
        for k in range(count):
            a, b = 0.13 + 0.74 * k / count, 0.13 + 0.74 * (k + 1) / count
            slab(p, part_of(glacis, a + 0.008, b - 0.008, t0, t1), 0.05, DARK if (k, row) in ((0, 1), (1, 1), (count - 2, 0)) else "winter", inset=0.10, offset=0.083 * k + 0.4 * row)
    if fine:
        for k in range(4):
            slab(p, part_of(tub, 0.03 + 0.24 * k, 0.24 + 0.24 * k, 0.35, 0.92), 0.04, "winter", inset=0.10, offset=0.2 * k)
    if p.level == 2:
        slab(p, part_of(glacis, 0.12, 0.88, 0.08, 0.92), 0.05, "winter", inset=0.05, repeat=0.6)
    if shown:
        for s in (-1, 1):  # lamps in armoured boxes on the mudguards
            x = s * 0.645
            p.cube(x - 0.055, -1.40, x + 0.055, -1.27, 0.45, 0.56, "headlamp", "winter", "winter")
        # Three hatches in a row, for the men who are not in the turret.
        for x in (-0.34, 0.0, 0.34):
            with p.at(x, -0.72, 0, 0.645):
                r = 0.125
                ring = [(r * math.cos(a), r * math.sin(a)) for a in (2 * math.pi * (k + 0.5) / (10 if fine else 6) for k in range(10 if fine else 6))]
                prism(p, [(*q, 0) for q in ring], [(0.86 * a, 0.86 * b, 0.045) for a, b in ring], "winter", "winter", 0.05)
                if fine:
                    p.cube(-0.075, -0.175, 0.075, -0.125, 0, 0.05, "glass", "winter", "winter")  # periscopes

    # Side armour: thick reactive modules forward, bars round the engine.
    if p.level == 2:
        for s in (-1, 1):
            four = mirror([(0.742, -1.36, 0.27), (0.742, 1.46, 0.27), (0.742, 1.46, 0.63), (0.742, -1.05, 0.63)], s)
            p.quad([four[i] for i in (1, 0, 3, 2)], "dark", 0.5)
            slab(p, four, 0.07, "winter", inset=0.03, repeat=1.0)
        return
    n = 5
    for s in (-1, 1):
        for k in range(n):
            y0, y1 = -1.30 + 0.40 * k, -1.30 + 0.40 * (k + 1) - 0.022
            low = 0.24 + (0.03 if k % 2 else 0)
            front = 0.12 if k == 0 else 0.0  # the first one follows the slope of the bow
            four = mirror([(0.742, y0, low), (0.742, y1, low), (0.742, y1, 0.625), (0.742, y0 + front, 0.625 - front * 0.3)], s)
            paint = DARK if k == (3 if s > 0 else 1) else "winter"
            slab(p, four, 0.072, paint, inset=0.07, repeat=0.25, offset=0.21 * k)
            if k == 0:  # it stands higher than the bow beside it, so its inside shows
                p.quad([four[i] for i in (1, 0, 3, 2)], "winter", 0.25)
            if fine:
                for m in range(2):  # tiles bolted on
                    slab(p, [tuple(np.array(q) + (s * 0.071, 0, 0)) for q in part_of(four, 0.10 + 0.42 * m, 0.48 + 0.42 * m, 0.42, 0.90)], 0.022, paint, inset=0.08, offset=0.1 * m + 0.17 * k)
        bars = 5 if fine else 3
        for k in range(bars):
            z = 0.27 + 0.34 * k / (bars - 1)
            p.tube((s * 0.80, 0.70, z), (s * 0.80, 1.52, z), 0.017 if fine else 0.025, "steel", 4, "steel")
        for y in ((0.72, 1.10, 1.48) if fine else (0.74, 1.46)):
            p.beam((s * 0.785, y, 0.25), (s * 0.785, y, 0.63), 0.022, "steel", 0.4)

    # Bins and cans on the mudguards beside and behind the turret.
    for s in (-1, 1):
        with p.at(s * 0.655, 0.80, 0, 0.645):
            p.box(-0.075, -0.18, 0.075, 0.30, 0, 0.12, "winter", top="winter")
        if fine:
            for k in range(2):
                p.cube(s * 0.655 - 0.07, 1.17 + 0.09 * k, s * 0.655 + 0.07, 1.245 + 0.09 * k, 0.645, 0.80, "jerry", "jerry_side", "jerry_side")
            for x, y0, y1 in ((0.68, -0.60, -0.22), (0.64, -0.55, -0.30)):  # crowbar and shovel
                p.beam((s * x, y0, 0.66), (s * x, y1, 0.66), 0.018, "steel" if x > 0.65 else "tarp", 0.3)

    # Engine deck and rear plate.
    p.pic([(-0.56, 1.22, 0.65), (-0.06, 1.22, 0.65), (-0.06, 1.44, 0.65), (-0.56, 1.44, 0.65)], "louvres")
    p.pic([(0.06, 1.22, 0.65), (0.56, 1.22, 0.65), (0.56, 1.44, 0.65), (0.06, 1.44, 0.65)], "louvres")
    back = [(0.70, 1.502, 0.46), (-0.70, 1.502, 0.46), (-0.70, 1.462, 0.645), (0.70, 1.462, 0.645)]
    for a, b in ((0.10, 0.36), (0.64, 0.90)):
        slab(p, part_of(back, a, b, 0.05, 0.92), 0.05, "winter", "grille", 0.05)
    if fine:
        slab(p, part_of(back, 0.44, 0.56, 0.1, 0.8), 0.05, "winter", "jerry_side", 0.05)
        for s in (-1, 1):
            p.tube((s * 0.25, 1.40, 0.27), (s * 0.25, 1.52, 0.27), 0.04, "steel", 6, "dark")  # towing eyes
        rope = [(-0.40, 1.46, 0.38), (-0.12, 1.485, 0.31), (0.16, 1.485, 0.32), (0.42, 1.47, 0.40)]
        for a, b in zip(rope, rope[1:]):
            p.tube(a, b, 0.016, "steel", 4)


def turret(p):
    fine, shown = p.level == 0, p.level < 2
    # Widest at a sharp edge half way up: below it the walls fall in, above it they lean back.
    edge = [(-0.17, -0.60), (0.17, -0.60), (0.60, -0.04), (0.60, 0.52), (0.45, 1.04), (-0.45, 1.04), (-0.60, 0.52), (-0.60, -0.04)]
    foot = [(-0.15, -0.44), (0.15, -0.44), (0.47, 0.0), (0.47, 0.50), (0.36, 0.86), (-0.36, 0.86), (-0.47, 0.50), (-0.47, 0.0)]
    roof = [(-0.14, -0.36), (0.14, -0.36), (0.42, 0.04), (0.42, 0.50), (0.35, 0.96), (-0.35, 0.96), (-0.42, 0.50), (-0.42, 0.04)]
    top = 0.955
    low, mid = [(*q, 0.65) for q in foot], [(*q, 0.765) for q in edge]
    high = [(*q, top - (0.03 if i < 2 else 0)) for i, q in enumerate(roof)]
    prism(p, low, mid, "winter")
    prism(p, mid, high, "winter", "winter")

    # Gun: square shroud, thermal sleeve in lengths, collar with the muzzle reference.
    n = (10, 7, 4)[p.level]
    a, b = 0.115, 0.075
    prism(p, [(-a, -0.86, GUN_Z - 0.09), (a, -0.86, GUN_Z - 0.09), (a, -0.44, GUN_Z - 0.09), (-a, -0.44, GUN_Z - 0.09)],
          [(-b, -0.80, GUN_Z + 0.09), (b, -0.80, GUN_Z + 0.09), (b, -0.40, GUN_Z + 0.12), (-b, -0.40, GUN_Z + 0.12)], "winter", "winter", bottom="dark" if shown else None)
    if p.level == 2:
        p.tube((0, -0.80, GUN_Z), (0, -2.38, GUN_Z), 0.05, "winter", n, "dark")
    else:
        for y0, y1, r in ((-0.80, -1.18, 0.066), (-1.18, -1.62, 0.056), (-1.62, -2.10, 0.050), (-2.10, -2.38, 0.042)):
            p.tube((0, y0, GUN_Z), (0, y1, GUN_Z), r, "winter", n, "dark")
        for y in (-1.18, -1.62, -2.10) if fine else (-1.18,):
            p.tube((0, y + 0.02, GUN_Z), (0, y - 0.025, GUN_Z), 0.071 if y > -1.3 else 0.060, "steel", n, "steel")
        p.tube((0, -2.30, GUN_Z), (0, -2.38, GUN_Z), 0.054, "steel", n, "dark")
        if fine:
            p.box(-0.016, -2.33, 0.016, -2.28, GUN_Z + 0.045, GUN_Z + 0.085, "steel", top="steel")

    for s in (-1, 1):
        cheek = mirror([(0.17, -0.60, 0.765), (0.60, -0.04, 0.765), (0.42, 0.04, top), (0.14, -0.36, top - 0.03)], s)
        flank = mirror([(0.60, -0.04, 0.765), (0.60, 0.52, 0.765), (0.42, 0.50, top), (0.42, 0.04, top)], s)
        rear = mirror([(0.60, 0.52, 0.765), (0.45, 1.04, 0.765), (0.35, 0.96, top), (0.42, 0.50, top)], s)
        if p.level == 2:
            slab(p, part_of(cheek, 0.1, 0.9, 0.1, 0.9), 0.05, "winter", inset=0.1)
            slab(p, part_of(flank, 0.15, 0.55, 0.1, 0.95), 0.05, "winter", "night", 0.1)
            continue
        for k in range(3 if fine else 2):  # reactive wedges on the cheeks
            w = 0.72 / (3 if fine else 2)
            t = 0.02 + w * k if s > 0 else 0.98 - w * (k + 1)
            slab(p, part_of(cheek, t + 0.012, t + w - 0.012, 0.06, 0.90), 0.06, DARK if k == (0 if s > 0 else 1) else "winter", inset=0.12, offset=0.15 * k)
        # Flat radar plates in a frame: one looks forward past the cheek, one to the rear.
        t = 0.77 if s > 0 else 0.03
        radar(p, part_of(cheek, t, t + 0.20, 0.10, 0.96))
        t = 0.52 if s > 0 else 0.10
        radar(p, part_of(rear, t, t + 0.38, 0.10, 0.96))
        # Interceptor tubes at the foot of the turret, fanned out.
        for k in range(3 if fine else 2):
            y, turn = 0.03 + (0.15 if fine else 0.21) * k, math.radians(62 - 24 * k if fine else 56 - 34 * k)
            d = np.array((s * math.cos(turn), -math.sin(turn), 0.16))
            root = np.array((s * 0.50, y + 0.05, 0.725))
            p.tube(root, root + d * 0.24, 0.046, "steel", 8 if fine else 5, "dark")
        # Smoke grenades: two rows in a rack on the flank.
        t0, t1 = (0.44, 0.90) if s > 0 else (0.10, 0.56)
        rack = part_of(flank, t0, t1, 0.25, 0.80)
        slab(p, rack, 0.05, "winter", inset=0.05)
        if fine:
            for i in range(4):
                for j in range(2):
                    q = np.array(part_of(rack, 0.14 + 0.24 * i, 1, 0.3 + 0.42 * j, 1)[0])
                    p.tube(q + (s * 0.03, 0, 0.02), q + (s * 0.115, -0.03, 0.07), 0.021, "steel", 5, "dark")

    # Kit in a basket behind the turret.
    if shown:
        p.cube(-0.36, 1.045, 0.36, 1.20, 0.775, 0.80, "steel", "dark", below=True)
        for z in (0.86, 0.92) if fine else (0.91,):
            p.beam((-0.40, 1.21, z), (0.40, 1.21, z), 0.016 if fine else 0.024, "steel")
            for s in (-1, 1):
                p.beam((s * 0.40, 1.0, z), (s * 0.40, 1.21, z), 0.016 if fine else 0.024, "steel", 0.3)
        p.tube((-0.34, 1.125, 0.86), (0.06, 1.125, 0.86), 0.066, "tarp", 7 if fine else 5, "tarp")
        p.cube(0.10, 1.06, 0.34, 1.18, 0.80, 0.93, "ammo", "ammo_lid")
        if fine:
            for s in (-1, 1):
                p.beam((s * 0.40, 1.21, 0.775), (s * 0.40, 1.21, 0.93), 0.016, "steel", 0.2)


def radar(p, four):
    slab(p, four, 0.05, "steel", "night" if p.level == 0 else "grey", 0.08)
    if p.level == 0:
        f = [np.array(q, float) for q in four]
        n = np.cross(f[1] - f[0], f[3] - f[0])
        n *= 0.05 / np.linalg.norm(n)
        slab(p, [tuple(np.array(q) + n) for q in part_of(four, 0.2, 0.8, 0.2, 0.8)], 0.012, "grey", "grey", 0.1, 0.05)


def roof_kit(p):
    fine, shown = p.level == 0, p.level < 2
    z = 0.955
    # Remote weapon station, right: turntable, cradle, machine gun, ammunition, optic.
    with p.at(0.20, 0.20, 8, z):
        if not shown:
            p.box(-0.09, -0.12, 0.09, 0.12, 0, 0.24, "winter", top="winter")
            p.tube((0, -0.10, 0.19), (0, -0.52, 0.21), 0.022, "dark", 3)
        else:
            p.drum(0, 0, 0, 0.05, 0.13, "winter", cap="winter", r1=0.11, repeat=0.2)
            for s in (-1, 1):
                p.box(min(s * 0.055, s * 0.085), -0.07, max(s * 0.055, s * 0.085), 0.08, 0.05, 0.22, "winter", top="winter")
            p.box(-0.045, -0.16, 0.045, 0.17, 0.13, 0.215, "steel", top="steel", below=fine)
            p.tube((0, -0.16, 0.175), (0, -0.40, 0.185), 0.026, "dark", 6 if fine else 4)
            p.tube((0, -0.40, 0.185), (0, -0.60, 0.192), 0.016, "steel", 5 if fine else 4, "dark")
            p.cube(0.09, -0.07, 0.19, 0.11, 0.09, 0.23, "ammo", "ammo_lid", below=fine)
            p.cube(-0.185, -0.10, -0.09, 0.06, 0.10, 0.22, "winter", "winter", below=fine)
            p.pic([(-0.18, -0.102, 0.11), (-0.095, -0.102, 0.11), (-0.095, -0.102, 0.21), (-0.18, -0.102, 0.21)], "glass")
    # Panoramic sight, left front.
    with p.at(-0.20, 0.06, -14, z):
        if shown:
            p.drum(0, 0, 0, 0.07, 0.085, "winter", r1=0.07, repeat=0.2)
            p.cube(-0.075, -0.075, 0.075, 0.075, 0.07, 0.21, "winter", "winter", below=fine)
            p.pic([(-0.06, -0.077, 0.085), (0.06, -0.077, 0.085), (0.06, -0.077, 0.195), (-0.06, -0.077, 0.195)], "glass")
        else:
            p.box(-0.07, -0.07, 0.07, 0.07, 0, 0.2, "winter", top="dark")
    # Sensor mast at the right rear: two lengths, a head with four small plates and a camera.
    with p.at(0.30, 0.55, 20, z):
        p.tube((0, 0, 0), (0, 0, 0.20), 0.034, "winter", (6, 5, 3)[p.level])
        p.tube((0, 0, 0.20), (0, 0, 0.33), 0.022, "steel", (6, 4, 3)[p.level])
        r = 0.07
        ring = [(-r, -r), (r, -r), (r, r), (-r, r)]
        prism(p, [(*q, 0.31) for q in ring], [(a * 0.72, b * 0.72, 0.44) for a, b in ring], "night", "winter", 0.06, "dark" if shown else None)
        if fine:
            p.box(-0.05, -0.05, 0.05, 0.05, 0.0, 0.03, "steel", top="steel")
            p.tube((0, 0, 0.29), (0, 0, 0.31), 0.05, "steel", 6, "steel")
            for s in (-1, 1):
                p.tube((0, 0, 0.12), (s * 0.12, 0.0, 0.0), 0.009, "steel", 3)
    if shown:
        for x, y in ((0.32, 0.90),) + (((-0.32, 0.90),) if fine else ()):
            p.tube((x, y, z), (x, y, z + 0.05), 0.02, "steel", 4)
            p.tube((x, y, z + 0.05), (x * 1.06, y + 0.05, 1.40), 0.007 if fine else 0.010, "dark", 3)
    # The drone waits on its pad at the back of the roof.
    with p.at(-0.08, 0.72, 45, z):
        drone(p)


def drone(p):
    fine = p.level == 0
    if p.level == 2:
        p.box(-0.10, -0.10, 0.10, 0.10, 0.04, 0.12, "night", top="night")
        return
    with p.at(0, 0, -45):
        p.box(-0.21, -0.17, 0.21, 0.19, 0, 0.018, "steel", top="dark")
        body = [(-0.045, -0.10), (0.045, -0.10), (0.06, 0.0), (0.045, 0.10), (-0.045, 0.10), (-0.06, 0.0)]
        prism(p, [(*q, 0.075) for q in body], [(a * 0.7, b * 0.8, 0.135) for a, b in body], "grey", "grey", 0.04, "dark")
        if fine:
            p.cube(-0.022, -0.115, 0.022, -0.075, 0.045, 0.085, "glass", "dark")
            for s in (-1, 1):  # skids
                p.tube((s * 0.07, -0.09, 0.028), (s * 0.07, 0.09, 0.028), 0.008, "dark", 3)
                p.tube((s * 0.035, 0, 0.08), (s * 0.07, 0, 0.028), 0.008, "dark", 3)
    for k in range(4):
        with p.at(0, 0, 90 * k):
            p.beam((0.03, 0, 0.11), (0.19, 0, 0.12), 0.018, "dark", 0.2)
            with p.at(0.19, 0, 35 + 12 * k):
                if fine:
                    p.tube((0, 0, 0.10), (0, 0, 0.15), 0.018, "steel", 5, "steel")
                r = 0.10
                for z, order in ((0.152, 1), (0.150, -1)):  # one still blade, seen from above and below
                    p.quad([(-r, -0.012, z), (r, -0.012, z), (r, 0.012, z), (-r, 0.012, z)][::order], "grey", 0.1)


def build(sheet, level):
    p = Part(sheet, level)
    running_gear(p)
    hull(p)
    turret(p)
    roof_kit(p)
    return p.done()
