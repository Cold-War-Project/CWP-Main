"""The model field_hospital, two ward tents and an operating tent of 1950 to 1990, built by tools/3d/field.py."""
from field import *


def barrel(p, y0, y1, z, r, strip="olive", flat=1.0):
    """Tank lying along y with closed ends; flat below 1 makes it lower than it is wide."""
    n = (12, 8, 6)[p.level]
    ring = [(r * math.sin(a), z - r * flat * math.cos(a)) for a in (2 * math.pi * (k + 0.5) / n for k in range(n))]
    for k in range(n):
        (xa, za), (xb, zb) = ring[k], ring[(k + 1) % n]
        p.quad([(xa, y0, za), (xa, y1, za), (xb, y1, zb), (xb, y0, zb)], strip, 0.25, 0.13 * (k % 2), (0.25, 0.6))
    for y, line in ((y0, ring), (y1, ring[::-1])):
        p.face([(a, y, b) for a, b in line], [p.sheet.uv(strip, 0.06 + 0.04 * a / r, 0.45 + 0.3 * (b - z) / r) for a, b in line])


def ambulance(p):
    """Van body on a light lorry, 2.9 x 1.2, nose to -y, rear doors open; a blank pale panel where the emblem would be."""
    fine, w = p.level == 0, 0.58
    p.box(-0.22, -1.40, 0.22, 1.40, 0.30, 0.44, "dark")
    for y in (-1.02, 0.86):
        for s in (-1, 1):
            p.wheel(s * 0.47, y, 0.28, 0.28, 0.17)
    p.box(-0.37, -1.46, 0.37, -0.84, 0.40, 0.80, "olive", top="olive", below=fine)  # bonnet
    p.pic([(-0.34, -1.465, 0.44), (0.34, -1.465, 0.44), (0.34, -1.465, 0.78), (-0.34, -1.465, 0.78)], "grille")
    p.box(-w, -0.86, w, -0.28, 0.38, 0.84, "olive", below=fine)  # cab
    lo, hi = [(-w, -0.86, 0.84), (w, -0.86, 0.84), (w, -0.28, 0.84), (-w, -0.28, 0.84)], [(-0.52, -0.76, 1.22), (0.52, -0.76, 1.22), (0.52, -0.28, 1.22), (-0.52, -0.28, 1.22)]
    for i in (0, 1, 3):
        p.pic([lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]], "glass")
    p.quad([(-0.55, -0.80, 1.22), (0.55, -0.80, 1.22), (0.55, -0.27, 1.25), (-0.55, -0.27, 1.25)], "olive", 0.4)
    # The body: upright to 1.30, then the edges of the roof slope in.
    x, y0, y1, z0, z1, top = 0.62, -0.28, 1.42, 0.42, 1.30, 1.44
    p.box(-x, y0, x, y1, z0, z1, "olive", below=fine)
    a, b = [(-x, y0, z1), (x, y0, z1), (x, y1, z1), (-x, y1, z1)], [(-0.50, y0 + 0.08, top), (0.50, y0 + 0.08, top), (0.50, y1 - 0.08, top), (-0.50, y1 - 0.08, top)]
    for i in range(4):
        p.quad([a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]], "olive", 0.4, 0, (0, 0.4))
    p.quad(b, "olive", 0.5)
    p.quad([(-0.36, 0.20, top + 0.006), (0.36, 0.20, top + 0.006), (0.36, 0.94, top + 0.006), (-0.36, 0.94, top + 0.006)], "white", 0.12, 0.004, (0.1, 0.8))
    for s in (-1, 1):
        q = [(s * (x + 0.005), 0.30, 0.78), (s * (x + 0.005), 0.84, 0.78), (s * (x + 0.005), 0.84, 1.20), (s * (x + 0.005), 0.30, 1.20)]
        p.quad(q if s > 0 else [q[1], q[0], q[3], q[2]], "white", 0.12, 0.004, (0.1, 0.8))
    p.quad([(0.48, y1 + 0.005, 0.50), (-0.48, y1 + 0.005, 0.50), (-0.48, y1 + 0.005, 1.24), (0.48, y1 + 0.005, 1.24)], "dark", 0.2)
    if p.level == 2:
        return
    for s in (-1, 1):
        # Open doors, one stretcher rack seen behind each of them.
        q = [(s * 0.50, y1 + 0.01, 0.48), (s * 0.70, y1 + 0.44, 0.48), (s * 0.70, y1 + 0.44, 1.26), (s * 0.50, y1 + 0.01, 1.26)]
        p.sheet2(q if s > 0 else [q[1], q[0], q[3], q[2]], "olive", 0.2)
        for z in (0.62, 0.92):
            p.pic([(s * 0.25 + 0.17, y1 + 0.009, z), (s * 0.25 - 0.17, y1 + 0.009, z), (s * 0.25 - 0.17, y1 + 0.009, z + 0.12), (s * 0.25 + 0.17, y1 + 0.009, z + 0.12)], "blanket")
        q = [(s * (w + 0.005), -0.80, 0.42), (s * (w + 0.005), -0.32, 0.42), (s * (w + 0.005), -0.32, 0.84), (s * (w + 0.005), -0.80, 0.84)]
        p.pic(q if s > 0 else [q[1], q[0], q[3], q[2]], "door")
        a, b = sorted((s * 0.36, s * 0.60))
        p.box(a, -1.36, b, -0.70, 0.57, 0.61, "olive", top="olive", below=True)  # wings
        k = s * 0.27
        p.pic([(k - 0.07, -1.472, 0.60), (k + 0.07, -1.472, 0.60), (k + 0.07, -1.472, 0.74), (k - 0.07, -1.472, 0.74)], "headlamp")
    p.box(-0.58, -1.55, 0.58, -1.49, 0.36, 0.46, "steel", top="steel", below=True)
    p.box(-0.45, y1 + 0.01, 0.45, y1 + 0.20, 0.34, 0.38, "planks", top="planks", below=True)  # step
    if fine:
        p.ball_lamp(0, -0.50, 1.31, 0.05)
        p.drum(0, 1.10, top, top + 0.06, 0.09, "steel", cap="steel")  # vent
        for s in (-1, 1):
            p.tube((s * 0.58, -0.80, 0.88), (s * 0.72, -0.84, 0.98), 0.010, "dark", 3)
            p.box(s * 0.72 - 0.04, -0.86, s * 0.72 + 0.04, -0.83, 0.94, 1.10, "dark", top="dark", below=True)


def water_trailer(p):
    """Two-wheeled tank for a thousand litres, 1.7 x 0.9 with its drawbar to -y."""
    barrel(p, -0.56, 0.56, 0.64, 0.38, flat=0.84)
    p.box(-0.30, -0.62, 0.30, 0.62, 0.26, 0.36, "olive", top="olive")
    for x in (-0.42, 0.42):
        p.wheel(x, 0.04, 0.24, 0.24, 0.13)
    if p.level == 2:
        return
    p.tube((0, -0.60, 0.30), (0, -1.12, 0.24), 0.028, "steel", 4, "steel")
    p.drum(0, 0, 0.94, 1.02, 0.13, "steel", cap="olive")  # manhole
    p.tube((0, -1.02, LOW), (0, -1.02, 0.26), 0.020, "steel", 4)
    if p.level == 0:
        ring = [(0.386 * math.sin(a), 0.64 - 0.386 * 0.84 * math.cos(a)) for a in (2 * math.pi * (k + 0.5) / 12 for k in range(2, 10))]
        for y in (-0.32, 0.32):  # straps, along the corners of the tank
            for (a, b), (c, d) in zip(ring, ring[1:]):
                p.tube((a, y, b), (c, y, d), 0.016, "steel", 3)
        p.tube((-0.32, 0.60, 0.40), (0.32, 0.60, 0.40), 0.018, "steel", 4, "steel")
        for x in (-0.22, 0, 0.22):  # taps
            p.tube((x, 0.60, 0.40), (x, 0.70, 0.34), 0.012, "brass", 4, "brass")


def ward(p, long, wide, wall, high, strip, cover, flue):
    """frame_tent with rolled blinds over its windows and a stove pipe."""
    p.frame_tent(long, wide, wall, high, strip, cover)
    w, m = wide / 2, max(int(long / 0.9), 1)
    if p.level == 0:
        for i in range(m):
            y = -long / 2 + long * (i + 0.5) / m
            for s in (-1, 1):
                p.tube((s * (w + 0.02), y - 0.16, wall * 0.77), (s * (w + 0.02), y + 0.16, wall * 0.77), 0.026, strip, 5)
    if p.level < 2:
        y, h = long / 2 + 0.004, wall * 0.90
        p.quad([(0.26, y, 0), (-0.26, y, 0), (-0.26, y, h), (0.26, y, h)], "dark", 0.2)  # rear entrance, half closed
        p.quad([(0.27, y + 0.03, 0), (0.02, y + 0.02, 0), (0.02, y + 0.004, h), (0.27, y + 0.004, h)], strip, 0.06, 0.03)
        x = w * 0.55
        z = high - (high - wall) * 0.55
        p.tube((x, flue, z - 0.05), (x, flue, high + 0.30), 0.045, "steel", 6 if p.level == 0 else 4, "dark")
        if p.level == 0:
            p.cone(x, flue, high + 0.32, high + 0.40, 0.085, "steel", 6)


def draped(p, y0, y1, wide, wall, high, hem=0.42):
    """Camouflage net thrown over the ridge of a tent and hanging down beside its walls; the loose hem has both sides."""
    w, n = wide / 2 + 0.05, (4, 2, 1)[p.level]
    for i in range(n):
        a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        za, zb = (hem + (0.10 * math.sin(4.1 * q) if p.level < 2 else 0) for q in (i, i + 1))
        out = [w + 0.03 + 0.32 * (wall - z) for z in (za, zb)]  # all in one plane, or the two sides would cut each other
        for s in (-1, 1):
            for low, up, rows in (([(out[0], za), (out[1], zb)], (w + 0.03, wall + 0.01), (0.72, 1)), ([(w + 0.03, wall + 0.01)] * 2, (0, high + 0.06), (0, 0.72))):
                q = [(s * low[0][0], a, low[0][1]), (s * low[1][0], b, low[1][1]), (s * up[0], b, up[1]), (s * up[0], a, up[1])]
                loose = low[0][0] > w + 0.1
                (p.card if loose and p.level < 2 else p.cut.quad)(q if s > 0 else [q[1], q[0], q[3], q[2]], "net", s * (y1 - y0) / 3 / n, (0.1 if s > 0 else 0.6) + s * (y1 - y0) / 3 * (i if s > 0 else i + 1) / n, rows)


def build(sheet, level):
    p = Part(sheet, level)
    # Two wards side by side, a passage between them, the operating tent across the rear right.
    with p.at(-3.92, 0.95):
        ward(p, 3.5, 1.9, 0.95, 1.55, "canvas", "roof", -0.9)
        draped(p, -0.15, 1.72, 1.9, 0.95, 1.55)
    with p.at(-1.28, 0.95):
        ward(p, 3.5, 1.9, 0.95, 1.55, "canvas", "roof", 0.9)
    with p.at(2.42, 1.86, -90):
        ward(p, 2.6, 1.5, 0.90, 1.42, "white", "white", 0.7)
    x0, x1, y0, y1 = -3.0, -2.2, 0.62, 1.28
    ym = (y0 + y1) / 2
    p.side((x0, y0), (x1, y0), LOW, 0.80, "canvas")
    p.side((x1, y1), (x0, y1), LOW, 0.80, "canvas")
    p.quad([(x0, y0 - 0.04, 0.78), (x1, y0 - 0.04, 0.78), (x1, ym, 1.06), (x0, ym, 1.06)], "roof", 0.25)
    p.quad([(x1, y1 + 0.04, 0.78), (x0, y1 + 0.04, 0.78), (x0, ym, 1.06), (x1, ym, 1.06)], "roof", 0.25)

    # An awning before the middle tent, where the wounded are sorted.
    a, b, c, d = -2.20, -0.36, -2.08, -0.84
    n = (3, 2, 1)[level]
    for i in range(n):
        s, t = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        sag = [0.05 * math.sin(math.pi * q / n) if level == 0 else 0 for q in (i, i + 1)]
        p.sheet2([(s, c, 0.96 - sag[0]), (t, c, 0.96 - sag[1]), (t, d, 1.12 - sag[1]), (s, d, 1.12 - sag[0])], "tarp", 0.25 / n * 1.5, 0.375 * i / n)
    if level < 2:
        for x in (a + 0.03, b - 0.03):
            p.tube((x, c + 0.03, LOW), (x, c + 0.03, 1.0), 0.018, "pole", 4, "pole")
            p.guy((x, c, 0.96), (x + math.copysign(0.18, x - (a + b) / 2), c - 0.45, 0))

    with p.at(2.62, -0.50, 62):
        ambulance(p)
    with p.at(-4.55, -1.75, -28):
        water_trailer(p)
    with p.at(0.52, 2.35, 0):
        p.generator()

    # Trodden ground and duckboards from the ambulance to the tents.
    if level < 2:
        for line in ([(1.25, 0.10), (0.4, -0.45), (-0.45, -0.75), (-1.28, -1.15), (-1.28, -0.85)], [(-1.5, -1.05), (-2.6, -1.22), (-3.92, -1.15), (-3.92, -0.85)]):
            p.sweep(p.curve(line, 0.5), [(0.17, 0.022), (-0.17, 0.022)], [("duck", 0, 1)])

    # Stretchers: a row waiting in the open, one under the awning, one behind the ambulance.
    for x, y, turn, blanket in ((-3.55, -1.95, 6, True), (-3.02, -2.0, -3, True), (-2.50, -1.98, 4, False), (-1.75, -1.62, 0, True), (0.62, -0.92, 80, True)):
        p.stretcher(x, y, turn, 0.17, blanket)

    # Medical chests, sheets and gas bottles.
    p.crate(-0.62, -1.18, 0.40, 0.28, 0.26, turn=6, kind="kit")
    p.crate(-0.62, -1.18, 0.36, 0.24, 0.20, 0.26, -10, "kit")
    p.crate(0.78, 1.02, 0.52, 0.32, 0.27, turn=84)
    p.crate(0.80, 1.42, 0.52, 0.32, 0.27, turn=97)
    if level < 2:
        p.crate(0.79, 1.22, 0.42, 0.30, 0.22, 0.27, 88, "kit")
        with p.at(-0.80, -1.72, 0):
            p.table(0.62, 0.36, 0.42)
            p.cube(-0.22, -0.10, 0.02, 0.10, 0.42, 0.52, "sheets")
        with p.at(-5.0, -0.98, 0):  # wash stand by the water
            p.table(0.62, 0.34, 0.40, "steel")
        p.jerry(-3.90, -2.45, 24)
        p.jerry(-3.68, -2.52, -6)
        p.drum_can(-0.02, 2.62)
        p.drum_can(0.96, 2.72, r=0.15, high=0.46)
        for i in range(4 if level == 0 else 3):
            x = 3.98 + 0.004 * i
            p.tube((x, 1.42 + 0.13 * i, 0), (x, 1.42 + 0.13 * i, 0.62), 0.055, "olive" if i % 2 else "steel", 6 if level == 0 else 4, "brass")
        # Washing line with bed sheets between the tents.
        x, y0, y1 = 0.30, -0.02, 1.62
        for y in (y0, y1):
            p.tube((x, y, LOW), (x, y, 0.98), 0.018, "pole", 4, "pole")
        p.tube((x, y0, 0.94), (x, y1, 0.94), 0.007, "rope", 3)
        for i, (y, wide, name) in enumerate(((0.12, 0.42, "sheets"), (0.60, 0.36, "blanket"), (1.02, 0.44, "sheets"))):
            q = [(x + 0.05, y, 0.36), (x + 0.02, y + wide, 0.33), (x, y + wide, 0.94), (x, y, 0.94)]
            p.pic(q, name)
            p.pic([(r[0] - 0.004, r[1], r[2]) for r in (q[1], q[0], q[3], q[2])], name)
        p.lamp(-2.42, -1.35, 1.35, 20)
        p.lamp(0.02, -1.12, 1.35, 30)
        for x, y in ((-5.2, 1.2), (-2.6, 2.6), (-2.62, -0.4), (3.7, 2.8), (4.0, 0.6), (-5.1, -2.7), (1.6, 2.85), (-0.1, 1.9), (2.1, -1.5)):
            p.tuft(x, y, 0.26)
    return p.done()
