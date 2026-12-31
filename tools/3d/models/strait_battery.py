"""The model strait_battery, built by tools/3d/waterfront.py: a coastal defence post at a strait, 1946 to 2000.

Stands in place of vanilla's stone tower (reach 0.76, height 0.84). The game puts that at the 586 locators of
fortification_locators.txt, on the shore and never below the water, and does not bend it to the terrain. So the
post brings its own ground: a concrete terrace on a rock foot that goes down to docks.DEEP.
The front is -y, but the locators point any way: only half of them have the sea there, so no side may be bare.
Front: gun turret and missile launcher; middle: bunker, radar tower, missile shelter; back: generator house,
drums, lorries and stores under camouflage nets.
"""
from docks import *
from models.port_docks import slab, lane, roll, strut, picture_box, cells, lorry_1950, crates, sacks, barrels, heap

CONCRETE = (0.30, 0.64)  # band of the strip deck without wheel tracks and bollards
ROCK = (0.20, 1.0)  # band of the strip asphalt without its white line
SKIN = (0.15, 0.85)  # paint without the light and dark rims
MESH = (0.30, 1.0)  # band of the strip net without its floats
LIFT = 0.03  # at nine places in ten the ground at the rim is less than 0.07 higher than in the middle
WIDE, FRONT, REAR, CUT = 0.62, -0.61, 0.62, 0.20  # terrace, a rectangle with its corners cut off


def both(p, points, strip, offset=0.0, rows=(0, 1)):
    """Thin face that is seen from both sides; the second one lies a hair behind, or finish() would drop it."""
    q = np.array(points, float)
    n = np.cross(q[2] - q[0], q[3] - q[1])
    q2 = q - n / np.linalg.norm(n) * 0.0005
    p.panel(q, strip, offset, rows)
    p.panel([q2[1], q2[0], q2[3], q2[2]], strip, offset, rows)


def outline(grow=1.0, off=0.0):
    """Corners of the terrace, anticlockwise from the front left."""
    w, f, r = WIDE - off, FRONT + off, REAR - off
    ring = [(-w + CUT, f), (w - CUT, f), (w, f + CUT), (w, r - CUT), (w - CUT, r), (-w + CUT, r), (-w, r - CUT), (-w, f + CUT)]
    return [(x * grow, y * grow) for x, y in ring]


def loft(p, low, z0, high, z1, strip, rows=(0, 1), lid=None, lid_rows=None):
    """Walls between two outlines with the same number of corners, and a lid."""
    for k in range(len(low)):
        j = (k + 1) % len(low)
        p.panel([(*low[k], z0), (*low[j], z0), (*high[j], z1), (*high[k], z1)], strip, k * 0.13, rows)
    if lid:
        a, b = lid_rows or rows
        ys = [c[1] for c in high]
        deep = max(ys) - min(ys)
        scale = p.sheet.strips[lid][1] / p.sheet.size * (b - a) / deep
        p.face([(*c, z1) for c in high], [p.sheet.uv(lid, 0.3 + c[0] * scale, b - (b - a) * (c[1] - min(ys)) / deep) for c in high])


def polygon(r, sides, x=0, y=0):
    return [(x + r * math.cos(2 * math.pi * (k + 0.5) / sides), y + r * math.sin(2 * math.pi * (k + 0.5) / sides)) for k in range(sides)]


def terrace(p, level):
    ring = outline()
    loft(p, ring, 0.0, ring, QUAY, "deck", CONCRETE)
    loft(p, outline(1.17), DEEP - LIFT, outline(1.02 if level < 2 else 1.0), 0.022, "asphalt", ROCK, None)
    top = outline(1.02)
    for k in range(8 if level < 2 else 0):  # shelf between rock and wall
        j = (k + 1) % 8
        p.panel([(*top[k], 0.022), (*top[j], 0.022), (*ring[j], 0.024), (*ring[k], 0.024)], "asphalt", 0, ROCK)
    # paved in lanes, concrete at the guns, tar behind them
    ys = [FRONT, FRONT + CUT, -0.17, 0.06, 0.26, REAR - CUT, REAR]
    for k, (a, b) in enumerate(zip(ys, ys[1:])):
        wa, wb = (WIDE - CUT if y in (FRONT, REAR) else WIDE for y in (a, b))
        strip, rows = ("deck", CONCRETE) if k < 3 else ("asphalt", ROCK)
        p.panel([(-wa, a, QUAY), (wa, a, QUAY), (wb, b, QUAY), (-wb, b, QUAY)], strip, k * 0.21, rows)
    if level < 2:
        rocks = ((-0.50, -0.55, 0.10), (-0.12, -0.665, 0.085), (0.20, -0.66, 0.10), (0.55, -0.54, 0.095), (0.665, -0.12, 0.08),
                 (-0.665, -0.20, 0.09), (-0.66, 0.24, 0.075), (0.66, 0.30, 0.085), (0.42, 0.655, 0.07), (-0.55, 0.55, 0.085))
        for k, (x, y, r) in enumerate(rocks[:10 if level == 0 else 6]):
            heap(p, x, y, r, r * 0.75, 0.15 + 0.03 * (k % 3), "asphalt" if k % 3 else "coal", -0.11, 7 if level == 0 else 5)


def gun(p, level, x, y, turn):
    """Twin gun of a warship on a concrete barbette."""
    sides = 10 if level == 0 else 8 if level == 1 else 6
    p.at(x, y)
    loft(p, polygon(0.205, sides), QUAY, polygon(0.170, sides), QUAY + 0.075, "deck", CONCRETE, "deck")
    p.at(x, y, 0, turn)
    z = QUAY + 0.075
    if level < 2:
        loft(p, polygon(0.108, sides), z, polygon(0.108, sides), z + 0.024, "dark")
        z += 0.018
    low = [(-0.070, -0.125), (0.070, -0.125), (0.112, -0.040), (0.098, 0.115), (-0.098, 0.115), (-0.112, -0.040)]
    high = [(-0.052, -0.075), (0.052, -0.075), (0.088, -0.020), (0.080, 0.100), (-0.080, 0.100), (-0.088, -0.020)]
    loft(p, low, z, high, z + 0.098, "green", SKIN, "green")
    up = math.radians(11)
    for s in (-1, 1):
        a = np.array((s * 0.031, -0.085, z + 0.048))
        d = np.array((0, -math.cos(up), math.sin(up)))
        n = 7 if level == 0 else 5 if level == 1 else 3
        roll(p, a, a + d * 0.12, 0.018, n, "green", 0.015, rows=SKIN)
        roll(p, a + d * 0.115, a + d * 0.31, 0.0105 if level < 2 else 0.014, n, "steel", 0.0085 if level < 2 else 0.011, rows=SKIN)
        if level == 0:
            roll(p, a + d * 0.30, a + d * 0.325, 0.0135, n, "dark", caps="ab")
    if level == 0:
        z += 0.098
        for s in (-1, 1):  # hoods of the range finder
            slab(p, s * 0.098 - 0.016, 0.020, s * 0.098 + 0.016, 0.050, z - 0.040, z - 0.012, "green", rows=SKIN)
        slab(p, -0.058, 0.040, -0.022, 0.076, z, z + 0.010, "steel", rows=SKIN)
        p.cylinder(0.038, 0.045, z, z + 0.022, 0.020, 0.018, 8, "green", 0.3, cap="green")
        p.panel([(0.030, 0.1165, z - 0.085), (-0.030, 0.1165, z - 0.085), (-0.030, 0.1045, z - 0.020), (0.030, 0.1045, z - 0.020)], "dark")  # rear door
        both(p, [(-0.060, -0.060, z), (0.060, -0.060, z), (0.060, -0.060, z + 0.010), (-0.060, -0.060, z + 0.010)], "steel", rows=SKIN)
    p.at()
    if level < 2:  # ready ammunition in the lee of the barbette
        crates(p, level, x - 0.255, y + 0.120, 20, ((0, 0, 0, 0.050, 0.034, 0.026), (0, 0.002, 0.026, 0.046, 0.030, 0.022)) if level == 0 else ((0, 0, 0, 0.050, 0.034, 0.045),))


def tube(p, x, y0, z0, rise, long, half, strip):
    """Square missile container that rises towards -y, its mouth closed by a light lid."""
    c, s = math.cos(rise), math.sin(rise)

    def at(dx, along, up):
        return x + dx, y0 - along * c + up * s, z0 + along * s + up * c

    a, b = [[at(u * half, l, v * half) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for l in (0, long)]
    for k in range(4):
        j = (k + 1) % 4
        p.panel([a[k], a[j], b[j], b[k]], strip, 0, SKIN)
    p.panel([b[0], b[1], b[2], b[3]], "stained")
    p.panel([a[1], a[0], a[3], a[2]], "dark")
    return at


def launcher(p, level, x, y, turn):
    """Rail trolley with four anti-ship missiles in their containers."""
    p.at(x, y)
    slab(p, -0.075, -0.115, 0.075, 0.115, QUAY + 0.022, QUAY + 0.046, "steel" if level else "dark", "steel")
    if level == 0:
        for s in (-1, 1):
            for b in (-0.080, 0.080):
                roll(p, (s * 0.040, b, QUAY + 0.017), (s * 0.056, b, QUAY + 0.017), 0.016, 7, "dark", caps="ab")
                strut(p, (s * 0.07, b, QUAY + 0.040), (s * 0.105, b * 1.2, QUAY + 0.004), 0.012, "steel")  # jacks
                slab(p, s * 0.105 - 0.013, b * 1.2 - 0.013, s * 0.105 + 0.013, b * 1.2 + 0.013, QUAY, QUAY + 0.006, "dark")
    p.at(x, y, 0, turn)
    z, rise = QUAY + 0.046, math.radians(24)
    if level < 2:
        p.cylinder(0, 0, z, z + 0.022, 0.060, 0.052, 8 if level == 0 else 6, "steel", 0.3, cap="steel")
        for s in (-1, 1):  # cradle
            strut(p, (s * 0.055, 0.075, z), (s * 0.055, 0.095, z + 0.045), 0.018, "green")
            strut(p, (s * 0.055, 0.020, z), (s * 0.055, -0.070, z + 0.100), 0.018, "green")
    if level == 2:
        tube(p, 0, 0.150, z + 0.065, rise, 0.33, 0.058, "green")
    else:
        for s in (-1, 1):
            for k in range(2):
                tube(p, s * 0.034, 0.150 + k * 0.026, z + 0.040 + k * 0.059, rise, 0.33, 0.029, "green")
        if level == 0:  # straps round the four containers
            for along in (0.07, 0.25):
                c, s = math.cos(rise), math.sin(rise)
                ends = [(u * 0.067, 0.150 - along * c + v * s, z + 0.040 + along * s + v * c) for u, v in ((-1, -0.032), (1, -0.032), (1, 0.099), (-1, 0.099))]
                for k in range(4):
                    strut(p, ends[k], ends[(k + 1) % 4], 0.009, "steel")
    p.at()


def shelter(p, level, x0, y0, x1, y1):
    """Concrete shelter for the missiles, earth-coloured slopes left and right, the rails run in at its front."""
    z1 = QUAY + 0.150
    m, w = (x0 + x1) / 2, 0.085
    low = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    high = [(x0 + 0.035, y0 + 0.012), (x1 - 0.035, y0 + 0.012), (x1 - 0.035, y1 - 0.030), (x0 + 0.035, y1 - 0.030)]
    loft(p, low, QUAY, high, z1, "deck", CONCRETE, "asphalt", ROCK)
    y = y0 - 0.002
    p.panel([(m - w, y, QUAY), (m + w, y, QUAY), (m + w, y + 0.010, QUAY + 0.115), (m - w, y + 0.010, QUAY + 0.115)], "dark")
    if level < 2:
        slab(p, m - w - 0.012, y0 - 0.034, m + w + 0.012, y0 + 0.014, QUAY + 0.115, QUAY + 0.132, "deck", "stained", CONCRETE)  # lintel
        p.panel([(m - w - 0.012, y0 + 0.014, QUAY + 0.115), (m + w + 0.012, y0 + 0.014, QUAY + 0.115), (m + w + 0.012, y0 - 0.034, QUAY + 0.115), (m - w - 0.012, y0 - 0.034, QUAY + 0.115)], "dark")
        for s in (-1, 1):  # steel doors, pushed open to the sides
            a = m + s * (w + 0.030)
            slab(p, a - 0.034, y0 - 0.016, a + 0.034, y0 - 0.004, QUAY + 0.004, QUAY + 0.110, "green", rows=SKIN)
    if level == 0:
        for x in (x0 + 0.075, x1 - 0.075):  # vents
            p.cylinder(x, y1 - 0.075, z1, z1 + 0.026, 0.011, 0.011, 6, "steel", 0.2)
            p.cylinder(x, y1 - 0.075, z1 + 0.022, z1 + 0.034, 0.019, 0.008, 6, "steel", 0.2, cap="steel")
        for k in range(4):  # sandbags along the rear edge of the roof
            sacks(p, 0, x0 + 0.085 + k * 0.058, y1 - 0.042, 90, 0.022, 0.056, 0.022, k * 5, z1)


def bunker(p, level, x0, y0, x1, y1):
    """Command bunker with a stepped roof and a long observation slit towards the sea."""
    def ring(i):
        return [(x0 + i, y0 + i), (x1 - i, y0 + i), (x1 - i, y1 - i), (x0 + i, y1 - i)]
    loft(p, ring(0), QUAY, ring(0.014), QUAY + 0.066, "deck", CONCRETE)
    if level < 2:
        loft(p, ring(0.026), QUAY + 0.066, ring(0.026), QUAY + 0.086, "dark")
        for x in (x0 + 0.030, (x0 + x1) / 2, x1 - 0.030):
            slab(p, x - 0.012, y0 + 0.015, x + 0.012, y0 + 0.030, QUAY + 0.066, QUAY + 0.086, "deck", "", CONCRETE)
        loft(p, ring(0.004), QUAY + 0.086, ring(0.016), QUAY + 0.112, "deck", CONCRETE, "asphalt", ROCK)
        under = [(*c, QUAY + 0.086) for c in ring(0.004)]
        p.panel(under[::-1], "dark")
        sill = [(*c, QUAY + 0.066) for c in ring(0.014)]
        p.panel(sill, "deck", 0, CONCRETE)
    else:
        loft(p, ring(0.014), QUAY + 0.066, ring(0.016), QUAY + 0.112, "deck", CONCRETE, "asphalt", ROCK)
        p.panel([(x0 + 0.03, y0 + 0.006, QUAY + 0.060), (x1 - 0.03, y0 + 0.006, QUAY + 0.060), (x1 - 0.03, y0 + 0.012, QUAY + 0.085), (x0 + 0.03, y0 + 0.012, QUAY + 0.085)], "dark")


def tower(p, level, x, y):
    """Observation tower: optical range finder on the cabin, search radar on the mast; 0.84 at the top."""
    h, z0, z1 = 0.066, 0.455, 0.545
    p.at(x, y)
    low, high = [[(-a, -a), (a, -a), (a, a), (-a, a)] for a in (h + 0.014, h)]
    loft(p, low, QUAY, high, z0, "deck", CONCRETE)
    c = 0.096
    room = [(-c, -c), (c, -c), (c, c), (-c, c)]
    if level < 2:
        p.panel([(*q, z0) for q in room[::-1]], "dark")
    loft(p, room, z0, room, z0 + 0.030, "deck", CONCRETE)
    glass = [(a * 0.94, b * 0.94) for a, b in room]
    loft(p, glass if level < 2 else room, z0 + 0.030, glass if level < 2 else room, z0 + 0.066, "cab")
    if level < 2:
        p.panel([(*q, z0 + 0.030) for q in room], "deck", 0, CONCRETE)
    over = [(a * 1.12, b * 1.12) for a, b in room]
    if level < 2:
        p.panel([(*q, z0 + 0.066) for q in over[::-1]], "dark")
    loft(p, over, z0 + 0.066, over, z1, "green", SKIN, "asphalt", ROCK)
    # range finder: a drum with a long tube across
    if level < 2:
        n = 8 if level == 0 else 5
        p.cylinder(-0.045, -0.045, z1, z1 + 0.034, 0.028, 0.024, n, "green", 0.3, cap="green")
        roll(p, (-0.145, -0.060, z1 + 0.046), (0.055, -0.030, z1 + 0.046), 0.013, n, "green", caps="ab", rows=SKIN)
    # mast with the radar; its aerial is a bowl of flat fields, seen from both sides
    mx, my, top = 0.030, 0.036, 0.735
    if level == 0:
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            strut(p, (mx + a * 0.034, my + b * 0.034, z1), (mx + a * 0.012, my + b * 0.012, top), 0.012, "steel")
        for k in range(3):
            z, r = z1 + 0.045 + k * 0.050, 0.028 - k * 0.0065
            ring = [(mx + a * r, my + b * r) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for i in range(4):
                strut(p, (*ring[i], z), (*ring[(i + 1) % 4], z), 0.007, "steel")
        slab(p, mx - 0.022, my - 0.022, mx + 0.022, my + 0.022, top - 0.004, top + 0.022, "green", rows=SKIN)
    else:
        p.bar((mx, my, z1), (mx, my, top + 0.02), 0.036 if level == 1 else 0.030, "steel", width_b=0.022)
    p.at(x + mx, y + my, 0, 24)
    half, n = 0.150, (4 if level == 0 else 2 if level == 1 else 1)
    xs = [half * (2 * k / n - 1) for k in range(n + 1)]
    for a, b in zip(xs, xs[1:]):
        ring = []
        for u, z, lean in ((a, top + 0.008, 0.012), (b, top + 0.008, 0.012), (b, 0.840, 0), (a, 0.840, 0)):
            ring.append((u, 0.026 - (0.055 if n > 1 else 0.020) * (u / half) ** 2 - (0.018 if z > 0.8 else 0) - lean * 0.5, z))
        both(p, ring, "net" if level == 0 else "steel", 0, MESH if level == 0 else SKIN)
        if level == 0:  # frame of the grid
            for i in range(4):
                if i != 1 or b == xs[-1]:
                    strut(p, ring[i], ring[(i + 1) % 4], 0.008, "steel")
    if level == 0:  # feed horn on its arm
        strut(p, (0, 0, top + 0.012), (0, -0.100, top + 0.030), 0.009, "steel")
        slab(p, -0.014, -0.112, 0.014, -0.092, top + 0.026, top + 0.056, "dark")
    p.at(x, y)
    if level == 0:
        lane_x = -0.018
        p.quad([(lane_x + 0.036, h + 0.0155, QUAY), (lane_x, h + 0.0155, QUAY), (lane_x, h + 0.0015, z0), (lane_x + 0.036, h + 0.0015, z0)], "dark")
        for k in range(14):  # rungs up the back
            z = QUAY + 0.02 + k * 0.025
            out = h + 0.020 - 0.014 * (z - QUAY) / (z0 - QUAY)
            p.panel([(lane_x + 0.034, out, z), (lane_x + 0.002, out, z), (lane_x + 0.002, out, z + 0.006), (lane_x + 0.034, out, z + 0.006)], "steel", 0, SKIN)
        for z in (0.20, 0.32):  # lights of the stair
            for s in (-1, 1):
                a = s * (h + 0.0155 - 0.014 * (z - QUAY) / (z0 - QUAY))
                ring = [(a, -0.012 * s, z), (a, 0.012 * s, z), (a - s * 0.001, 0.012 * s, z + 0.034), (a - s * 0.001, -0.012 * s, z + 0.034)]
                p.panel(ring, "cab")
        strut(p, (0.090, 0.090, z1), (0.090, 0.090, z1 + 0.150), 0.006, "dark", 0.003)  # whip aerials
        strut(p, (-0.090, 0.090, z1), (-0.090, 0.090, z1 + 0.120), 0.006, "dark", 0.003)
    p.at()


def generator(p, level, x0, y0, x1, y1):
    """Generator house: plastered, iron roof, two exhausts and a fuel tank."""
    z = QUAY + 0.074
    if level < 2:
        cells(p, (x0, y0), (x1, y0), QUAY, z, "wdw")
        cells(p, (x1, y0), (x1, y1), QUAY, z, "bw", 2)
        cells(p, (x1, y1), (x0, y1), QUAY, z, "wbd", 4)
        cells(p, (x0, y1), (x0, y0), QUAY, z, "wb", 1)
    else:
        slab(p, x0, y0, x1, y1, QUAY, z, "stained", "")
    e = 0.012
    for back in (0, 1):  # low pitched roof along x
        a, b = (y0 - e, (y0 + y1) / 2) if not back else (y1 + e, (y0 + y1) / 2)
        l, r = (x0 - e, x1 + e) if not back else (x1 + e, x0 - e)
        p.panel([(l, a, z - 0.003), (r, a, z - 0.003), (r, b, z + 0.030), (l, b, z + 0.030)], "roof")
        side = x1 if back else x0
    m = (y0 + y1) / 2
    p.panel([(x1, y0, z - 0.002), (x1, y1, z - 0.002), (x1, m, z + 0.028), (x1, m, z + 0.028)], "stained")
    p.panel([(x0, y1, z - 0.002), (x0, y0, z - 0.002), (x0, m, z + 0.028), (x0, m, z + 0.028)], "stained")
    if level < 2:
        for k in range(2 if level == 0 else 1):
            roll(p, (x0 + 0.045 + k * 0.035, m + 0.030, z), (x0 + 0.045 + k * 0.035, m + 0.030, z + 0.085), 0.009, 6 if level == 0 else 4, "dark", caps="b")


def net(p, level, x0, y0, x1, y1, high):
    """Camouflage net on poles: sags between them and comes down at the back and the left."""
    n, m = (4, 3) if level == 0 else (2, 2) if level == 1 else (1, 1)

    def spot(i, k):
        u, v = i / n, k / m
        sag = 0.0 if level == 2 else 0.020 * math.sin(math.pi * u * 2) ** 2 + 0.014 * math.sin(math.pi * v) + 0.007 * ((i * 5 + k * 3) % 3)
        return x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, high - sag

    paint = ("net", "green", "net", "box_green") if level == 0 else ("net", "green")
    for i in range(n):
        for k in range(m):
            both(p, [spot(i, k), spot(i + 1, k), spot(i + 1, k + 1), spot(i, k + 1)], "net" if level == 2 else paint[(i + k * 3) % len(paint)], i * 0.17, MESH if paint[(i + k * 3) % len(paint)] == "net" else SKIN)
    foot = QUAY + 0.012
    for i in range(n):  # down at the back
        a, b = spot(i, m), spot(i + 1, m)
        both(p, [(b[0], b[1] + 0.040, foot), (a[0], a[1] + 0.040, foot), a, b], "net", i * 0.11, MESH)
    for k in range(m):
        a, b = spot(0, k), spot(0, k + 1)
        both(p, [(b[0] - 0.045, b[1], foot), (a[0] - 0.045, a[1], foot), a, b][::-1], "net", k * 0.11, MESH)
    if level < 2:
        for i in (0, n // 2, n):
            a = spot(i, 0)
            strut(p, (a[0], a[1], QUAY), (a[0], a[1], a[2] + 0.006), 0.010, "timber")
            if level == 0:
                strut(p, (a[0], a[1] - 0.045, QUAY), a, 0.004, "dark")


def wire(p, level):
    """Barbed wire on slanted posts round the landward sides; open where the road comes in at the back."""
    ring = outline(1, 0.016)
    lines = [(ring[2], ring[3]), (ring[3], ring[4]), (ring[4], (0.17, ring[4][1])), ((-0.02, ring[5][1]), ring[5]), (ring[5], ring[6]), (ring[6], ring[7])]
    for a, b in lines:
        a, b = np.array(a), np.array(b)
        long = np.linalg.norm(b - a)
        out = np.array(((b - a)[1], -(b - a)[0])) / long * 0.012
        count = max(int(round(long / (0.14 if level == 0 else 0.28))), 1)
        for k in range(count + 1):
            q = a + (b - a) * k / count
            strut(p, (*q, QUAY), (*(q + out), QUAY + 0.062), 0.009 if level == 0 else 0.013, "dark")
        for h in (0.018, 0.038, 0.058) if level == 0 else (0.046,):
            c, d = a + out * h / 0.062, b + out * h / 0.062
            t = 0.0022 if level == 0 else 0.004
            both(p, [(*c, QUAY + h - t), (*d, QUAY + h - t), (*d, QUAY + h + t), (*c, QUAY + h + t)], "stained")


def build(sheet, level):
    p = Part(sheet)
    terrace(p, level)
    gun(p, level, -0.27, -0.27, -9)
    # launcher, its rails and the shelter they come from
    p.at()
    lane(p, 0.235, -0.570, 0.365, 0.090, QUAY + 0.003, "rail")
    launcher(p, level, 0.300, -0.265, 10)
    shelter(p, level, 0.130, 0.080, 0.475, 0.345)
    if level < 2:  # the next missiles wait in the door
        for s in (-1, 1):
            tube(p, 0.300 + s * 0.034, 0.150, QUAY + 0.058, 0.0, 0.135, 0.028, "green")
    bunker(p, level, -0.300, -0.020, 0.030, 0.150)
    tower(p, level, -0.040, 0.225)
    generator(p, level, -0.520, 0.110, -0.330, 0.250)
    net(p, level, -0.420, 0.345, -0.150, 0.510, QUAY + 0.125)
    net(p, level, 0.250, 0.400, 0.440, 0.530, QUAY + 0.105)
    lorry_1950(p, level, -0.125, 0.425, 98, "box_green", "tilt")
    lorry_1950(p, level, 0.085, 0.490, 186, "box_green", "crate")
    if level < 2:
        if level == 0:
            barrels(p, level, -0.560, 0.060, 0, ((0, 0), (0.026, 0.004), (0.010, 0.026), (0.036, 0.028)), "box_green")
            wire(p, level)
            for k in range(6):  # sandbagged look-out between the two weapons
                t = math.radians(180 + k * 36)
                sacks(p, level, 0.045 + 0.070 * math.cos(t), -0.440 + 0.070 * math.sin(t), math.degrees(t), 0.026, 0.050, 0.036, k * 3)
            p.at(0.045, -0.440, QUAY, -14)  # with a light anti-aircraft gun
            roll(p, (0, 0, 0), (0, 0, 0.036), 0.018, 6, "green", 0.010, rows=SKIN)
            slab(p, -0.016, -0.014, 0.016, 0.022, 0.034, 0.052, "green", rows=SKIN)
            for s in (-1, 1):
                roll(p, (s * 0.009, -0.010, 0.044), (s * 0.009, -0.085, 0.100), 0.0045, 5, "dark", 0.0035)
            both(p, [(-0.030, -0.020, 0.030), (0.030, -0.020, 0.030), (0.030, -0.014, 0.066), (-0.030, -0.014, 0.066)], "green", rows=SKIN)
            p.at(-0.520, -0.330, QUAY, -30)  # searchlight
            roll(p, (0, 0, 0), (0, 0, 0.040), 0.016, 6, "steel", 0.010, rows=SKIN)
            roll(p, (0, 0.022, 0.058), (0, -0.026, 0.062), 0.024, 8, "green", 0.027, caps="a", rows=SKIN)
            roll(p, (0, -0.0255, 0.062), (0, -0.027, 0.062), 0.027, 8, "steel", 0.024, caps="b", cap="glass", rows=SKIN)
            p.at()
            crates(p, level, 0.545, 0.030, 8, ((0, 0, 0, 0.060, 0.034, 0.028), (0.004, 0.044, 0, 0.060, 0.034, 0.028), (0, 0.020, 0.028, 0.056, 0.032, 0.024)))
            crates(p, level, 0.330, 0.450, -12, ((0, 0, 0, 0.055, 0.040, 0.034), (0.066, 0.004, 0, 0.050, 0.040, 0.030)))
        else:
            wire(p, level)
            slab(p, -0.020, -0.505, 0.110, -0.475, QUAY, QUAY + 0.034, "pallets")
    p.verts = [(v[0], v[1], v[2] + LIFT) for v in p.verts]
    return p, None
