"""The model army_gun_missile, a theatre ballistic missile launcher of 1955 to 1991, built by tools/3d/army.py.

An eight-wheeled heavy lorry, nose to -y, shorter than true for its width so that it keeps its place in the line. Its two
narrow cabs leave a slot for the nose of the missile on the march. The missile stands on its table behind the tail,
still LEAN degrees short of upright, the cradle that raised it in front of it and the rams under the cradle."""
from army import *
from models.barricade_mechanized import tilted

LEAN = -5  # degrees, towards the cabs
FOOT = (1.60, 0.50)  # y and z of the point the missile and its cradle turn about: the top of the table
R = 0.165
AXLES = (-1.13, -0.56, 0.42, 0.99)
SPOTS = {"loc_cannon": (0.0, 1.62, 0.40)}  # the nozzle


def flip(s, points):
    """Points of the right-hand side, or their mirror image still seen from outside and with its picture upright."""
    return points if s > 0 else [(-x, y, z) for x, y, z in (points[1], points[0], points[3], points[2])]


def tyre(p, s, y, r=0.245):
    """Low-pressure tyre with a rounded shoulder; its inner side only at level 0, the chassis hides it."""
    n = (14, 8, 6)[p.level]
    a = [2 * math.pi * (k + 0.5) / n for k in range(n)]
    rings = [(0.38, r), (0.59, r), (0.645, r * 0.84)] if p.level == 0 else [(0.40, r), (0.64, r)]
    at = lambda x, q, i: (s * x, y + q * math.cos(a[i % n]), r + q * math.sin(a[i % n]))
    for (x0, r0), (x1, r1) in zip(rings, rings[1:]):
        for k in range(n):
            q = [at(x0, r0, k), at(x0, r0, k + 1), at(x1, r1, k + 1), at(x1, r1, k)]
            p.quad(q if s > 0 else q[::-1], "rubber", 0.1)
    c = CELLS.index("wheel") % 16
    x, q = rings[-1]
    if p.level == 0:  # the hub lies deeper than the tyre
        for k in range(n):
            f = [at(x, q, k), at(x, q, k + 1), at(x - 0.045, q * 0.72, k + 1), at(x - 0.045, q * 0.72, k)]
            p.quad(f if s > 0 else f[::-1], "rubber", 0.1)
        x, q = x - 0.045, q * 0.72
    grow = 0.485 if p.level else 0.34  # level 0 has modelled the tyre: only the hub of the picture
    spot = [p.sheet.uv("cells1", (c + 0.5 + grow * math.cos(b)) / 16, 0.5 - grow * math.sin(b)) for b in a]
    ring = [at(x, q, k) for k in range(n)]
    p.face(ring if s > 0 else ring[::-1], spot if s > 0 else spot[::-1])
    if p.level == 0:
        ring = [at(0.38, r, k) for k in range(n)]
        p.face(ring[::-1] if s > 0 else ring, [p.sheet.uv("dark", 0.1, 0.5)] * n)


def cab(p, s):
    """One of the two cabs: leaning windscreen, door with its window, a hatch in the roof."""
    x0, x1, xt, y0, y1 = 0.20, 0.66, 0.61, -1.66, -0.93
    fine = p.level == 0
    low, belt, top = 0.40, 0.76, 1.13
    p.quad(flip(s, [(x0, y0 + 0.05, low), (x1, y0 + 0.05, low), (x1, y0, belt), (x0, y0, belt)]), "olive", 0.2, 0.05)
    p.quad(flip(s, [(x0, y0, belt), (x1, y0, belt), (xt, y0 + 0.20, top), (x0, y0 + 0.20, top)]), "olive", 0.2, 0.3)
    f = lambda t, out: (y0 + 0.20 * t - out, belt + (top - belt) * t)
    (ya, za), (yb, zb) = f(0.12, 0.006), f(0.86, 0.006)
    p.pic(flip(s, [(x0 + 0.04, ya, za), (x1 - 0.05, ya, za), (xt - 0.035, yb, zb), (x0 + 0.04, yb, zb)]), "glass")
    p.quad(flip(s, [(x1, y0 + 0.05, low), (x1, y1, low), (x1, y1, belt), (x1, y0, belt)]), "olive", 0.35, 0.1)
    p.quad(flip(s, [(x1, y0, belt), (x1, y1, belt), (xt, y1 - 0.03, top), (xt, y0 + 0.20, top)]), "olive", 0.35, 0.5)
    p.quad(flip(s, [(x1, y1, low), (x0, y1, low), (x0, y1 - 0.03, top), (xt, y1 - 0.03, top)]), "olive", 0.2, 0.7)
    p.quad(flip(s, [(x0, y1, low), (x0, y0 + 0.05, low), (x0, y0, belt), (x0, y1, belt)]), "olive", 0.35, 0.2)
    p.quad(flip(s, [(x0, y1, belt), (x0, y0, belt), (x0, y0 + 0.20, top), (x0, y1 - 0.03, top)]), "olive", 0.35, 0.6)
    p.quad(flip(s, [(x0, y0 + 0.20, top), (xt, y0 + 0.20, top), (xt, y1 - 0.03, top), (x0, y1 - 0.03, top)]), "olive", 0.3, 0.8)
    if p.level == 2:
        return
    g = lambda z, out=0.006: x1 + out - max(0, z - belt) / (top - belt) * (x1 - xt)
    p.pic(flip(s, [(g(0.82), -1.40, 0.82), (g(0.82), -1.04, 0.82), (g(1.07), -1.06, 1.07), (g(1.07), -1.36, 1.07)]), "glass")
    p.pic(flip(s, [(x1 + 0.006, -1.42, 0.44), (x1 + 0.006, -1.02, 0.44), (x1 + 0.006, -1.02, 0.75), (x1 + 0.006, -1.42, 0.75)]), "louvres" if s < 0 else "case")
    x = s * 0.44
    p.pic([(x - 0.075, y0 + 0.016, 0.50), (x + 0.075, y0 + 0.016, 0.50), (x + 0.075, y0 - 0.002, 0.64), (x - 0.075, y0 - 0.002, 0.64)], "headlamp")
    if fine:
        p.drum(s * 0.40, -1.20, top, top + 0.045, 0.12, "olive", 0.11, "olive", sides=10)
        p.tube((s * 0.68, -1.55, 0.80), (s * 0.77, -1.60, 0.98), 0.010, "dark", 3)
        a, b = sorted((s * 0.73, s * 0.81))
        p.cube(a, -1.615, b, -1.59, 0.90, 1.06, "case", "dark")  # mirror
        p.tube((s * 0.69, -1.00, 0.50), (s * 0.69, -1.00, 0.95), 0.008, "steel", 3)  # grab rail
        for z in (0.24, 0.35):
            a, b = sorted((s * 0.52, s * 0.66))
            p.box(a, -1.52, b, -1.42, z, z + 0.02, "steel", top="steel", below=True)  # steps


def roll(p, x, y0, y1, z, r, strip):
    """Canvas rolled up along y. A tube of factories.py would stretch the folds until they look like wood grain."""
    n = (10, 6)[p.level]
    ring = [(x + r * 1.15 * math.cos(2 * math.pi * (k + 0.5) / n), z + r * 0.85 * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
    for k in range(n):
        (xa, za), (xb, zb) = ring[k], ring[(k + 1) % n]
        p.quad([(xa, y1, za), (xb, y1, zb), (xb, y0, zb), (xa, y0, za)], strip, 0.3 / n, 0.45 + 0.3 * k / n)
    uv = [p.sheet.uv(strip, 0.2 + 0.012 * math.cos(2 * math.pi * k / n), 0.5 + 0.4 * math.sin(2 * math.pi * k / n)) for k in range(n)]
    p.face([(a, y0, b) for a, b in ring], uv)
    p.face([(a, y1, b) for a, b in ring[::-1]], uv)


def spool(p, x, y, r=0.17, wide=0.20):
    """Drum of cable standing on its two flanges, its axle along x."""
    n = 12
    at = lambda u, q, k: (x + u, y + q * math.cos(2 * math.pi * k / n), r + q * math.sin(2 * math.pi * k / n))
    c = CELLS.index("reel") % 16
    spot = [p.sheet.uv("cells1", (c + 0.5 + 0.48 * math.cos(2 * math.pi * k / n)) / 16, 0.5 - 0.48 * math.sin(2 * math.pi * k / n)) for k in range(n)]
    h, t = wide / 2, 0.02
    for a in (-h, h - t):
        for k in range(n):
            p.quad([at(a, r, k), at(a, r, k + 1), at(a + t, r, k + 1), at(a + t, r, k)], "olive", 0.03)
        p.face([at(a + t, r, k) for k in range(n)], spot)
        p.face([at(a, r, k) for k in range(n)][::-1], spot[::-1])
    for k in range(n):
        p.quad([at(t - h, r * 0.72, k), at(t - h, r * 0.72, k + 1), at(h - t, r * 0.72, k + 1), at(h - t, r * 0.72, k)], "rubber", 0.1)


def lorry8(p):
    fine, shown = p.level == 0, p.level < 2
    p.box(-0.38, -1.52, 0.38, 1.42, 0.17 if shown else 0.12, 0.44, "dark", below=shown)
    for s in (-1, 1):
        for y in AXLES:
            tyre(p, s, y)
        cab(p, s)
    if not shown:  # closes the bed from below, where the level 0 and 1 boxes have bottoms of their own
        p.quad([(-0.65, 1.30, 0.50), (0.65, 1.30, 0.50), (0.65, -0.92, 0.50), (-0.65, -0.92, 0.50)], "dark", 0.2)
        p.quad([(-0.23, -0.30, 0.505), (0.23, -0.30, 0.505), (0.23, 1.30, 0.505), (-0.23, 1.30, 0.505)], "dark", 0.2)
    # Low nose between the cabs, with the radiator
    p.box(-0.20, -1.58, 0.20, -0.93, 0.40, 0.68, "olive", top="olive")
    p.pic([(-0.18, -1.587, 0.43), (0.18, -1.587, 0.43), (0.18, -1.587, 0.66), (-0.18, -1.587, 0.66)], "grille")
    p.box(-0.66, -1.73, 0.66, -1.63, 0.30, 0.41, "olive", top="steel", below=shown)  # bumper

    # Engine deck, then the launch control cabin, then lockers on both sides of the empty bed
    p.box(-0.65, -0.90, 0.65, -0.30, 0.50, 0.88, "olive", top="olive", below=shown)
    for s in (-1, 1):
        a, b = sorted((s * 0.23, s * 0.65))
        p.box(a, -0.26, b, 0.32, 0.50, 1.02, "olive", top="olive", below=shown)
        p.box(a, 0.36, b, 1.30, 0.50, 0.74, "olive", top="olive", below=shown)
        if not shown:
            continue
        x = 0.657
        p.pic(flip(s, [(x, -0.84, 0.54), (x, -0.38, 0.54), (x, -0.38, 0.84), (x, -0.84, 0.84)]), "louvres")
        p.pic(flip(s, [(x, -0.20, 0.52), (x, 0.06, 0.52), (x, 0.06, 0.99), (x, -0.20, 0.99)]), "door")
        p.pic(flip(s, [(x, 0.10, 0.70), (x, 0.28, 0.70), (x, 0.28, 0.94), (x, 0.10, 0.94)]), "dials" if s > 0 else "glass")
        for k in range(3):
            y = 0.40 + 0.30 * k
            p.pic(flip(s, [(x, y, 0.52), (x, y + 0.27, 0.52), (x, y + 0.27, 0.72), (x, y, 0.72)]), "case")
        for y0, y1 in ((-1.41, -0.28), (0.14, 1.27)):  # wings over each pair of wheels
            c, d = sorted((s * 0.36, s * 0.69))
            p.box(c, y0, d, y1, 0.495, 0.525, "olive", top="olive", below=True)
        c, d = sorted((s * 0.40, s * 0.62))
        p.cube(c, -0.27, d, 0.12, 0.22, 0.48, "case" if s > 0 else "jerry_side", below=True)  # battery box, fuel
    if shown:
        for x in (-0.33, 0.33):
            p.pic([(x - 0.24, -0.80, 0.886), (x + 0.24, -0.80, 0.886), (x + 0.24, -0.40, 0.886), (x - 0.24, -0.40, 0.886)], "louvres")
        p.box(-0.23, -0.26, 0.23, 1.30, 0.44, 0.52, "dark", top="steel")
        # Saddle for the missile on the march, a net and a tarpaulin stowed on the control cabin
        p.box(-0.21, -0.10, 0.21, -0.02, 0.52, 0.80, "steel", top="rubber")
    for s, strip in ((-1, "net"), (1, "tarp")):
        if shown:
            roll(p, s * 0.44, -0.22, 0.29, 1.095, 0.09, strip)
    if fine:
        for s in (-1, 1):
            for y in (-0.12, 0.18):
                p.tube((s * 0.34, y, 1.03), (s * 0.44, y, 1.165), 0.008, "dark", 3)
                p.tube((s * 0.44, y, 1.165), (s * 0.54, y, 1.03), 0.008, "dark", 3)
        p.tube((-0.30, -0.86, 0.88), (-0.30, -0.86, 1.32), 0.035, "steel", 8, "dark")  # exhaust
        p.tube((0.60, -0.34, 0.86), (0.66, -0.26, 2.05), 0.008, "dark", 3)  # whip aerial
        p.tube((0.60, -0.36, 0.86), (0.60, -0.34, 1.00), 0.022, "rubber", 5)
        for y in (0.42, 0.62):
            p.jerry(0.40, y, 90, 0.74)
        p.crate(-0.43, 0.62, 0.42, 0.26, 0.16, 0.74, 90, "ammo")


def platforms(p):
    """Folded out from the lockers at the tail, for the men who fuel and aim it; ladder to the ground."""
    if p.level == 2:
        return
    fine = p.level == 0
    for s in (-1, 1):
        a, b = sorted((s * 0.30, s * 0.78))
        p.box(a, 1.32, b, 1.86, 0.765, 0.79, "steel", top="steel", below=True)
        posts = [(s * 0.77, 1.34), (s * 0.77, 1.85), (s * 0.32, 1.85)]
        for x, y in posts[:3 if fine else 2]:
            p.tube((x, y, 0.79), (x, y, 1.12), 0.011, "steel", 3)
        for (xa, ya), (xb, yb) in list(zip(posts, posts[1:]))[:2 if fine else 1]:
            for z in (0.96, 1.12)[0 if fine else 1:]:
                p.tube((xa, ya, z), (xb, yb, z), 0.011, "steel", 3)
        p.tube((s * 0.62, 1.30, 0.50), (s * 0.62, 1.78, 0.77), 0.016, "steel", 3)
        if fine:
            for y in (1.48, 1.66):
                p.tube((s * 0.80, y, 0.02), (s * 0.78, y, 0.80), 0.010, "steel", 3)
            for k in range(4):
                z = 0.14 + 0.16 * k
                p.tube((s * 0.795, 1.48, z), (s * 0.795, 1.66, z), 0.008, "steel", 3)


def jacks(p):
    """The tail stands on its two jacks; the table has feet of its own."""
    sides = (8, 5, 5)[p.level]
    for s in (-1, 1) if p.level < 2 else ():
        a, b = sorted((s * 0.36, s * 0.66))
        p.box(a, 1.27, b, 1.42, 0.40, 0.50, "olive", top="olive", below=True)
        p.tube((s * 0.56, 1.35, 0.04), (s * 0.56, 1.35, 0.42), 0.040, "steel", sides)
        p.drum(s * 0.56, 1.35, 0.0, 0.045, 0.12, "steel", 0.10, "steel", sides=sides)
    # Table: blast shield under the nozzle, four legs with pads
    y = FOOT[0]
    if p.level < 2:
        p.band(0, y + 0.02, (0.26, 0.05), (0, 0.27), 4 if p.level else 8, "steel")
        for k in range(4):
            c, s = math.cos(math.pi / 4 + k * math.pi / 2), math.sin(math.pi / 4 + k * math.pi / 2)
            p.tube((0.30 * c, y + 0.30 * s, 0.03), (0.21 * c, y + 0.21 * s, 0.42), 0.026, "olive", 4 if p.level == 0 else 3)
            if p.level == 0:
                p.drum(0.30 * c, y + 0.30 * s, 0.0, 0.04, 0.065, "steel", 0.05, "steel", sides=6)
    else:
        p.drum(0, y, 0.0, 0.42, 0.24, "dark", sides=4)


def body(p):
    """The missile round x = 0, y = 0 from its tail at z = 0: pale tank section, green tail, equipment bay and warhead."""
    n = (18, 12, 8)[p.level]
    tip = 3.03
    # height, radius, then the strip up to the next ring and the part of its length that is shown
    rings = [(0.0, R * 1.04, "olive", 0.02, 0.10), (0.52, R, "missile", 0.40, 0.60), (1.90, R, "missile", 0.24, 0.37), (2.04, R, "olive", 0.4, 0.44),
             (2.22, R, "missile", 0.64, 0.80), (2.60, R * 0.72, "olive", 0.50, 0.53), (2.84, R * 0.36, "olive", 0.53, 0.55), (tip, 0.0, None, 0, 0)]
    if p.level == 0:
        rings.insert(6, (2.73, R * 0.55, "olive", 0.515, 0.53))
    if p.level == 2:
        rings = rings[:2] + [(2.04, R, "olive", 0.4, 0.44), (2.22, R, "missile", 0.64, 0.80), (2.60, R * 0.72, "olive", 0.5, 0.54), rings[-1]]
    uv = p.sheet.uv
    shade = lambda k: 0.12 + 0.76 * abs(2 * (k % n) / n - 1)  # there and back round the strip: no seam
    for (z0, r0, strip, u0, u1), (z1, r1, *_) in zip(rings, rings[1:]):
        for k in range(n):
            a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            c = [(r0 * math.cos(a), r0 * math.sin(a), z0), (r0 * math.cos(b), r0 * math.sin(b), z0), (r1 * math.cos(b), r1 * math.sin(b), z1), (r1 * math.cos(a), r1 * math.sin(a), z1)]
            t = [uv(strip, u0, shade(k)), uv(strip, u0, shade(k + 1)), uv(strip, u1, shade(k + 1)), uv(strip, u1, shade(k))]
            p.face(c[:3] if r1 == 0 else c, t[:3] if r1 == 0 else t)
    p.face([(R * 1.04 * math.cos(-2 * math.pi * k / n), R * 1.04 * math.sin(-2 * math.pi * k / n), 0) for k in range(n)], [uv("dark", 0.2, 0.5)] * n)
    for k in range(4):  # tail fins, between the arms of the table
        a = math.pi / 4 + k * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        f = lambda r, w, z: (r * c - w * s, r * s + w * c, z)
        q, o, w = R * 0.98, 0.35, 0.012
        for g in (-1, 1):
            face = [f(q, -g * w, 0.02), f(o, -g * w * 0.4, 0.02), f(o, -g * w * 0.4, 0.20), f(q, -g * w * 0.5, 0.56)]
            p.quad(face if g > 0 else [face[1], face[0], face[3], face[2]], "olive", 0.12, 0.62)
        if p.level < 2:
            p.quad([f(o, -w * 0.4, 0.02), f(o, w * 0.4, 0.02), f(o, w * 0.4, 0.20), f(o, -w * 0.4, 0.20)], "steel", 0.1)
            p.quad([f(o, -w * 0.4, 0.20), f(o, w * 0.4, 0.20), f(q, w * 0.5, 0.56), f(q, -w * 0.5, 0.56)], "steel", 0.1)
    if p.level == 0:
        p.tube((R + 0.004, 0, 0.50), (R + 0.004, 0, 2.06), 0.014, "olive", 4)  # cable duct down the tanks
        p.tube((-R - 0.004, 0, 0.50), (-R - 0.004, 0, 2.06), 0.014, "olive", 4)


def cradle(p):
    """Two girders in front of the missile with rungs between them and three clamps round it."""
    fine, shown = p.level == 0, p.level < 2
    y, high = -0.27, 2.16
    for x in (-0.15, 0.15):
        p.beam((x, y, 0.02), (x, y, high), 0.075, "olive", 0.9)
        if shown:
            p.quad([(x - 0.0375, y - 0.0375, high), (x + 0.0375, y - 0.0375, high), (x + 0.0375, y + 0.0375, high), (x - 0.0375, y + 0.0375, high)], "olive", 0.05)
    if shown:
        count = 9 if fine else 4
        for k in range(count):
            z = 0.22 + (high - 0.32) * k / (count - 1)
            p.beam((-0.12, y, z), (0.12, y, z), 0.032 if fine else 0.045, "olive", 0.2)
        if fine:
            for k in range(0, count - 1, 2):
                z0, z1 = (0.22 + (high - 0.32) * j / (count - 1) for j in (k, k + 2))
                a = 0.11 if k % 4 else -0.11
                p.tube((a, y, z0), (-a, y, z1), 0.012, "steel", 3)
    n = (14, 10)[min(p.level, 1)]
    for z in (0.74, 1.24, 1.74) if shown else ():
        r = R + 0.022
        ring = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)]
        for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
            p.quad([(r * a, r * b, z), (r * c, r * d, z), (r * c, r * d, z + 0.075), (r * a, r * b, z + 0.075)], "steel", 0.08)
            if shown:
                q = R * 0.98
                p.quad([(r * a, r * b, z + 0.075), (r * c, r * d, z + 0.075), (q * c, q * d, z + 0.075), (q * a, q * b, z + 0.075)], "steel", 0.05)
                if fine:
                    p.quad([(r * c, r * d, z), (r * a, r * b, z), (q * a, q * b, z), (q * c, q * d, z)], "steel", 0.05)
        if shown:
            for x in (-0.13, 0.13):
                p.beam((x, y, z + 0.037), (x * 0.95, -0.10, z + 0.037), 0.05, "olive", 0.1)
    if shown:  # a man's perch at the equipment bay
        p.box(-0.24, y - 0.24, 0.24, y - 0.04, 1.60, 1.625, "steel", top="steel", below=True)
        rail = [(-0.23, y - 0.05), (-0.23, y - 0.23), (0.23, y - 0.23), (0.23, y - 0.05)]
        for (xa, ya), (xb, yb) in zip(rail, rail[1:]):
            p.tube((xa, ya, 1.86), (xb, yb, 1.86), 0.010, "steel", 3)
        for x, q in rail[1:3]:
            p.tube((x, q, 1.62), (x, q, 1.86), 0.010, "steel", 3)
    # The table that carries it all turns with it
    if shown:
        p.drum(0, 0, -0.10, -0.035, 0.27, "olive", 0.27, "steel", sides=(14, 8)[p.level])
        for k in range(4):
            a = k * math.pi / 2
            p.beam((0.17 * math.cos(a), 0.17 * math.sin(a), -0.05), (0.15 * math.cos(a), 0.15 * math.sin(a), 0.06), 0.05, "steel", 0.1)


def cables(p):
    if p.level == 2:
        return
    lines = [[(-0.44, 1.20, 0.76), (-0.40, 1.42, 1.00), (-0.24, 1.52, 1.02), (-0.13, 1.56, 0.92)],
             [(0.44, 1.10, 0.76), (0.36, 1.26, 1.30), (0.26, 1.24, 1.90), (0.14, 1.34, 2.60)]]
    if p.level == 0:
        lines += [[(0.50, 1.20, 0.76), (0.42, 1.44, 0.94), (0.24, 1.54, 0.96), (0.13, 1.56, 0.86)],
                  [(-0.66, 0.90, 0.60), (-0.92, 1.05, 0.20), (-1.02, 1.35, 0.02), (-0.86, 1.75, 0.02), (-0.92, 2.02, 0.03)]]
    for line in lines:
        smooth = p.curve(line, 0.16)
        for a, b in zip(smooth, smooth[1:]):
            p.tube(a, b, 0.016, "dark", 4 if p.level == 0 else 3)


def build(sheet, level):
    p = Part(sheet, level)
    lorry8(p)
    jacks(p)
    platforms(p)
    with p.at(0, FOOT[0], z=FOOT[1]):
        with tilted(p, LEAN):
            body(p)
            cradle(p)
    # Rams from the bed to the middle of the cradle: the outer tube, then the bright rod
    for s in (-1, 1):
        a, b = np.array((s * 0.19, 0.42, 0.56)), np.array((s * 0.19, 1.24, 1.42))
        m = a + (b - a) * 0.55
        if level == 2:
            p.tube(a, b, 0.045, "olive", 3)
            continue
        p.tube(a, m, 0.050, "olive", (8, 5)[level], "steel")
        p.tube(m, b, 0.028, "steel", (6, 4)[level])
    if level < 2:
        p.tube((-0.21, 1.24, 1.42), (0.21, 1.24, 1.42), 0.03, "steel", 5, "steel")
    cables(p)
    if level < 2:  # the reel of the cable to the firing post, and the box of fuzes
        if level == 0:
            with p.at(-0.93, 2.02, 25):
                spool(p, 0, 0)
        p.crate(1.0, 0.80, 0.46, 0.26, 0.22, turn=78)
    return p.done()
