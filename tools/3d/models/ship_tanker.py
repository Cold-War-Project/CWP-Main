"""The model ship_tanker, built by tools/3d/ships.py, which also paints its texture."""
from cargo_fittings import *

STERN, BOW, HALF, DECK = 3.9, -4.12, 0.52, 0.235
BREAK, POOP, RAISED = -3.40, 1.98, 0.12  # ends of forecastle and poop, their height above the main deck
STATIONS = ((3.9, 3.88, 3.82, 3.70, 3.50, 3.2, 2.6, POOP, 0.6, -0.8, -2.0, -2.8, BREAK, -3.63, -3.85, -4.02, -4.10, BOW),
            (3.9, 3.86, 3.72, 3.4, 2.8, POOP, 0.0, -1.7, -2.8, BREAK, -3.63, -3.85, -4.02, -4.10, BOW), (3.9, 3.78, 3.3, POOP, -2.4, BREAK, -3.9, BOW))
# columns as in cargo_fittings.LINES: a full hull with a round stern and a raked stem
LINES = ((KEEL, None, 1.9, 1.10, 1.9, 1.30, 0.88, 0.40, 0.36), (BOOT, None, 1.4, 0.75, 1.7, 0.95, 1.0, 0.24, 0.27),
         (None, 0.5, 1.0, 0.55, 1.4, 0.80, 1.0, 0.06, 0.18), (None, 1.0, 0.8, 0.50, 1.10, 0.66, 1.0, 0.0, 0.07),
         (None, 2.0, 0.8, 0.50, 1.0, 0.58, 1.0, 0.0, 0.0))
WALK = (POOP, 0.6, -0.8, -2.0, -2.8, BREAK)  # joints of the catwalk, which lies level with poop and forecastle
FRAMES = (1.55, 1.05, -0.40, -0.95, -1.50, -2.05, -2.60)  # web frames on the deck, between them the tanks
TANKS = (1.30, 0.80, -0.12, -0.67, -1.22, -1.77, -2.32)
PIPES = ((0.080, "pipe"), (0.120, "rusty"), (0.160, "pipe"), (0.200, "buff"))
LOOPS = {-1: ((1.38, 1.02), (-1.02, -1.42)), 1: ((-0.47, -0.87), (-2.12, -2.52))}  # where the pipes swing out, for each side
MANIFOLD = (0.52, 0.42, 0.32, 0.22, 0.12)
KINGPOST = 0.68
STOREY, HOUSE = 0.135, 2.09


def build(sheet, level):
    p = docks.Part(sheet)
    lines = LINES if level < 2 else [LINES[k] for k in (0, 1, 3, 4)]
    hull = Shell(p, STATIONS[level], HALF, DECK, "side_black", "deck_green", (0.10, 0.04),
                 ((BOW, BREAK, RAISED), (POOP, STERN, RAISED)), 0.018, lines, level < 2)
    catwalk(p, level, hull)
    cargo_pipes(p, level, hull)
    manifold(p, level, hull)
    tank_tops(p, level, hull)
    smoke = accommodation(p, level, hull)
    forecastle(p, level, hull)
    if level == 0:
        poop(p, hull)
        sides(p, hull)
    elif level == 1:
        for x, y, w in ((0, 3.54, 0.060), (-0.17, 3.42, 0.055), (0.17, 3.42, 0.055)):  # house and winches on the poop
            p.box(x - w, y - 0.035, x + w, y + 0.035, hull.deck(y) - 0.01, hull.deck(y) + 0.058, "rusty" if x else "bulkhead", "deck_green" if x else "deck")
    return p, {"funnel": smoke}


def disc(p, x, y, z, r, strip, n=6):
    p.face(circle((x, y, z), r, n), [p.sheet.uv(strip, 0.03 + 0.01 * math.cos(2 * math.pi * k / n), 0.5 + 0.3 * math.sin(2 * math.pi * k / n)) for k in range(n)])


def pipe(p, path, r, strip):
    """Pipe along level points with mitred bends; its underside, which nobody sees, is left out."""
    path = [np.array(q, float) for q in path]
    across = []
    for a, b in zip(path, path[1:]):
        x, y, _ = b - a
        across.append(np.array((y, -x, 0)) / math.hypot(x, y))
    ring = []
    for k, q in enumerate(path):
        m, n = across[max(k - 1, 0)], across[min(k, len(across) - 1)]
        side = (m + n) * r / (1 + m @ n) - (0, 0, 0.4 * r)
        ring.append((q + side, q + (0, 0, r), q - side - (0, 0, 0.8 * r)))
    for (a, b, c), (d, e, f) in zip(ring, ring[1:]):
        p.panel([a, d, e, b], strip, rows=(0.5, 1.0))
        p.panel([f, c, b, e], strip, rows=(0.0, 0.5))


def drum(p, x0, x1, y, z, r, strip, n=8):
    """Short cylinder across the ship, closed at both ends."""
    rings = [[(x, y + r * math.cos(a), z + r * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))] for x in (x0, x1)]
    loft(p, rings, strip, caps=(strip, strip), repeat=0.2)


def catwalk(p, level, hull):
    """Flying bridge on trestles from the poop to the forecastle."""
    half, joints = 0.045, WALK if level == 0 else WALK[::2] + WALK[-1:] if level == 1 else (POOP, -1.0, BREAK)

    def z(y):
        return hull.deck(y, 0) + RAISED + 0.002
    for a, b in zip(joints, joints[1:]):
        p.panel([(half, b, z(b)), (half, a, z(a)), (-half, a, z(a)), (-half, b, z(b))], "grating")
        for s in (-1, 1):
            m, n = (b, a) if s > 0 else (a, b)
            p.panel([(s * half, m, z(m) - 0.016), (s * half, n, z(n) - 0.016), (s * half, n, z(n)), (s * half, m, z(m))], "yellow")
    if level == 2:
        return
    count = (9, 6)[level]
    for k in range(count):
        y = POOP - 0.30 + (BREAK + 0.22 - POOP + 0.30) * k / (count - 1)
        for s in (-1, 1) if level == 0 else (0,):
            tube(p, (s * 0.036, y, z(y) - RAISED - 0.01), (s * 0.036, y, z(y) - 0.010), 0.010 if level == 0 else 0.022, "pipe", 3)
    if level == 0:
        for s in (-1, 1):
            railing(p, [(s * 0.041, y, z(y)) for y in joints], 0.062, 0.48, (1.0,), "yellow")
        for y, s in ((1.62, 1), (0.92, -1), (-0.70, 1), (-2.10, -1)):  # foam monitors on platforms beside it
            x0, x1 = sorted((s * 0.046, s * 0.148))
            p.box(x0, y - 0.055, x1, y + 0.055, z(y) - 0.014, z(y) - 0.002, "yellow", "grating")
            p.bar((s * 0.140, y, z(y) - RAISED - 0.01), (s * 0.140, y, z(y) - 0.012), 0.016, "yellow")
            tube(p, (s * 0.095, y, z(y) - 0.004), (s * 0.095, y, z(y) + 0.050), 0.015, "box_red", 3)
            tube(p, (s * 0.092, y + 0.030, z(y) + 0.040), (s * 0.125, y - 0.080, z(y) + 0.085), 0.016, "box_red", 4, 0.011, True)


def cargo_pipes(p, level, hull):
    """Two bundles of pipes from the pump room forward, with expansion loops and valves."""
    z, start, end, r = hull.deck, 1.79, -2.86, 0.0135
    # pump room in front of the poop
    p.box(-0.27, 1.77, 0.27, POOP + 0.004, z(1.9) - 0.01, z(1.9) + 0.092, "bulkhead", "deck", open_sides="b")
    if level == 2:
        for s in (-1, 1):
            p.box(s * 0.14 - 0.07, end, s * 0.14 + 0.07, start, z(-1.8), z(-1.8) + 0.03, "pipe", open_sides="fb")
        return
    for s in (-1, 1):
        if level == 1:
            for x, name in ((0.095, "pipe"), (0.175, "rusty")):
                path = [(x, start)]
                for a, b in LOOPS[s]:
                    path += [(x, a + x / 2), (x + 0.10, a + x / 2), (x + 0.10, b - x / 2), (x, b - x / 2)]
                path += [(x, end)]
                pipe(p, [(s * u, y, z(y) + 0.030) for u, y in path], 0.028, name)
                p.box(s * x - 0.034, end - 0.02, s * x + 0.034, end + 0.02, z(end) - 0.01, z(end) + 0.066, "dark")  # blind flange
            continue
        for k, (x, name) in enumerate(PIPES):
            path = [(x, start)]
            for a, b in LOOPS[s]:
                a, b = a + 0.04 * k, b - 0.04 * k  # corners staggered, so that the pipes keep their distance
                path += [(x, a), (x + 0.10, a), (x + 0.10, b), (x, b)]
            path += [(x, end + 0.10 * (k % 2))]
            path = [(s * u, y, z(y) + 0.042) for u, y in path]
            pipe(p, path, r, name)
            x, y, h = path[-1]
            tube(p, (x, y + 0.012, h), (x, y - 0.014, h), r * 1.7, "dark", 5, cap=True)  # blind flange
        for y in (-1.75, -2.70):  # pipe rests
            p.box(s * 0.14 - 0.082, y - 0.012, s * 0.14 + 0.082, y + 0.012, z(y) - 0.01, z(y) + 0.036, "pipe", open_sides="lr")
        for j, y in enumerate((0.80, -0.20)):  # valve chests
            p.box(s * 0.14 - 0.084, y - 0.022, s * 0.14 + 0.084, y + 0.022, z(y) - 0.01, z(y) + 0.066, "rusty")
            for k, (x, _) in enumerate(PIPES):
                disc(p, s * x, y, z(y) + 0.071, 0.019, "yellow" if (j + k) % 3 == 0 else "box_red")


def manifold(p, level, hull):
    """Cross pipes amidships with drip trays, and two hose derricks."""
    z = hull.deck(0.3)
    if level < 2:
        for k, y in enumerate(MANIFOLD if level == 0 else MANIFOLD[::2]):
            name = ("pipe", "rusty", "pipe", "buff", "pipe")[k]
            if level:
                p.bar((-0.42, y, z + 0.075), (0.42, y, z + 0.075), 0.045, name, 0.035)
                for s in (-1, 1):
                    x0, x1 = sorted((s * 0.420, s * 0.452))
                    p.box(x0, y - 0.030, x1, y + 0.030, z + 0.045, z + 0.108, "box_red")
                continue
            pipe(p, [(-0.445, y, z + 0.082), (0.445, y, z + 0.082)], 0.018, name)
            for s in (-1, 1):
                x0, x1 = sorted((s * 0.428, s * 0.452))
                drum(p, x0, x1, y, z + 0.082, 0.030, "box_blue" if k % 2 else "box_red", 5)
                disc(p, s * 0.340, y, z + 0.112, 0.027, "box_red")
        for s in (-1, 1):
            x0, x1 = sorted((s * 0.385, s * 0.492))  # drip tray
            p.box(x0, 0.06, x1, 0.58, z - 0.01, z + 0.030, "pipe", "dark")
            p.box(s * 0.340 - 0.024, 0.07, s * 0.340 + 0.024, 0.57, z - 0.01, z + 0.107, "pipe")  # valve chest
    else:
        p.box(-0.45, 0.10, 0.45, 0.54, z, z + 0.075, "pipe")
    y, top = KINGPOST, 0.855
    for s in (-1, 1):
        x = s * 0.275
        tube(p, (x, y, z - 0.01), (x, y, top), 0.026, "buff", (7, 5, 3)[level], 0.017, cap=True)
        heel = (x + s * 0.01, y - 0.035, z + 0.12)
        head = (s * 0.42, y - 0.40, z + 0.46) if s < 0 else (s * 0.31, y - 0.60, z + 0.27)
        if level:
            p.bar(heel, head, 0.030, "buff", caps=True)
            continue
        tube(p, heel, head, 0.017, "buff", 5, 0.012, cap=True)
        tube(p, (x, y, z + 0.105), (x + s * 0.01, y - 0.035, z + 0.125), 0.013, "dark", 4)
        tube(p, head, (x, y, top - 0.01), 0.0065, "dark")
        hook = (head[0], head[1], z + (0.26 if s < 0 else 0.13))
        tube(p, head, hook, 0.0065, "dark")
        p.box(hook[0] - 0.012, hook[1] - 0.012, hook[0] + 0.012, hook[1] + 0.012, hook[2] - 0.03, hook[2], "yellow")
        winch(p, s * 0.365, y + 0.05, z + 0.004, 90)
        p.box(x - 0.040, y - 0.030, x + 0.040, y + 0.030, z - 0.01, z + 0.022, "dark")
    if level == 0:
        p.bar((-0.275, y, top - 0.06), (0.275, y, top - 0.06), 0.022, "buff")
        for s in (-1, 1):
            p.box(s * 0.16 - 0.022, y - 0.022, s * 0.16 + 0.022, y - 0.008, top - 0.10, top - 0.066, "lamp", "dark")


def tank_tops(p, level, hull):
    """Hatches, tank washing holes, valves and stiffeners on the cargo deck."""
    z = hull.deck
    if level < 2:
        for y in FRAMES:
            p.box(-0.470, y - 0.008, 0.470, y + 0.008, z(y) - 0.012, z(y) + 0.020, "white", "deck_green", open_sides="lr")
    for i, y in enumerate(TANKS):
        for s in (-1, 1):
            x, f = s * 0.365, z(y)
            if level == 2:
                p.box(x - 0.045, y - 0.045, x + 0.045, y + 0.045, f, f + 0.05, "white", "box_red")
                continue
            r, n = 0.047, (6, 5)[level]
            if level:
                loft(p, [circle((x, y, f - 0.01), r, n), circle((x, y, f + 0.05), r, n)], "white", caps=(None, "box_red"), repeat=0.2)
                continue
            loft(p, [circle((x, y, f - 0.01), r * 0.86, n), circle((x, y, f + 0.046), r * 0.86, n)], "white", repeat=0.2)
            if (i, s) == (2, -1):  # one stands open
                p.face(circle((x, y, f + 0.046), r * 0.86, n), [p.sheet.uv("dark", 0.02 * k, 0.5) for k in range(n)])
                lid = circle((x + 0.052, y, f + 0.090), r, n, 90)
                lid = [(x + 0.050 + 0.2 * (q[2] - f - 0.09), y + (q[0] - x - 0.052), q[2]) for q in lid]
                for ring in (lid, lid[::-1]):
                    p.face(ring, [p.sheet.uv("box_red", 0.03 + 0.01 * math.cos(k), 0.5 + 0.3 * math.sin(k)) for k in range(n)])
            else:
                loft(p, [circle((x, y, f + 0.040), r * 1.04, n), circle((x, y, f + 0.064), r * 0.70, n)], "box_red", caps=(None, "box_red"), repeat=0.1)
            q = y + s * 0.13  # pressure valve on its standpipe
            tube(p, (x + s * 0.05, q, z(q) - 0.01), (x + s * 0.05, q, z(q) + 0.105), 0.010, "white", 3)
            tube(p, (x + s * 0.05, q, z(q) + 0.090), (x + s * 0.05, q, z(q) + 0.122), 0.023, "yellow", 4, 0.012, cap=True)
            q = y - s * 0.15  # tank washing hole
            if (i + s) % 4 != 1:
                tube(p, (s * 0.415, q, z(q) - 0.01), (s * 0.415, q, z(q) + 0.020), 0.024, "pipe", 5, cap=True)
    for s, y in ((-1, -1.93), (1, 1.18)):  # tall vent masts
        x = s * 0.275
        top = 0.86
        if level == 2:
            p.bar((x, y, z(y)), (x, y, top), 0.034, "white", caps=True)
            continue
        tube(p, (x, y, z(y) - 0.01), (x, y, top), 0.019, "white", (6, 4)[level], 0.013)
        tube(p, (x, y, top - 0.045), (x, y, top), 0.026, "dark", (7, 4)[level], cap=True)
        if level == 0:
            for a in (1.0, 4.2):
                foot = (x + 0.085 * math.cos(a), y + 0.085 * math.sin(a), z(y) - 0.004)
                tube(p, foot, (x, y, z(y) + 0.42), 0.0065, "dark")
            q = [(x, y, z(y) + 0.030), (x, y + 0.14, z(y) + 0.030), (s * 0.365, y + 0.14, z(y) + 0.030)]
            tube(p, q[0], q[1], 0.011, "white", 4)
    if level < 2:  # breakwater: two plates in a shallow V
        m, w, y = -3.17, 0.40, -3.02
        for s in (-1, 1):
            for e, thick in ((1, 0), (-1, 0.014)):
                q, r = ((0, m), (s * w, y)) if s * e > 0 else ((s * w, y), (0, m))
                p.panel([(*q, z(m) - 0.012), (*r, z(m) - 0.012), (*r, z(m) + 0.085), (*q, z(m) + 0.085)] if not thick else
                        [(q[0], q[1] + thick, z(m) - 0.012), (r[0], r[1] + thick, z(m) - 0.012), (r[0], r[1] + thick, z(m) + 0.085), (q[0], q[1] + thick, z(m) + 0.085)], "white")
            ring = [(0, m), (s * w, y), (s * w, y + 0.014), (0, m + 0.014)]
            p.panel([(*q, z(m) + 0.085) for q in (ring if s > 0 else ring[1::-1] + ring[:1:-1])], "white")
            if level == 0:
                for f in (0.35, 0.68, 0.96):
                    x, q = s * w * f, m + (y - m) * f + 0.012
                    for e in (-1, 1):
                        tri = [(x + e * 0.005, q - 0.004, z(m) - 0.012), (x + e * 0.005, q + 0.060, z(m) - 0.012), (x + e * 0.005, q - 0.004, z(m) + 0.075)]
                        p.face(tri if e > 0 else tri[::-1], [p.sheet.uv("white", 0.02 * k, t) for k, t in ((0, 0.9), (1, 0.9), (0, 0.1))])


def oval(y, z, a, b, n):
    """Ring of the funnel, blunt in front and slender behind."""
    return [(a * math.cos(t), y + b * math.sin(t) * (1.0 if math.sin(t) < 0 else 1.25), z) for t in (2 * math.pi * k / n for k in range(n))]


def accommodation(p, level, hull):
    """House on the poop with bridge, boats and funnel; returns where the smoke starts."""
    d, cut = hull.deck(2.5), 0.06 if level < 2 else 0
    z = [d + k * STOREY for k in range(5)]  # poop, first deck, boat deck, bridge deck, upper bridge
    y0 = HOUSE
    tier(p, 0.415, y0, 3.06, z[0] - 0.025, z[1], "house", None, cut, "deck", (0.455, y0 - 0.03, 3.13))
    tier(p, 0.395, y0 + 0.01, 2.98, z[1], z[2], "house", None, cut, "deck", (0.475, y0 - 0.02, 3.05))
    tier(p, 0.300, y0 + 0.02, 2.40, z[2], z[3], "house", None, cut, "deck", (0.325, y0 - 0.01, 2.44))
    tier(p, 0.250, y0 + 0.025, 2.33, z[3], z[4], "bridge", "bridge", cut, "deck", (0.275, y0 - 0.005, 2.36), 0.052)
    # engine casing with the funnel
    a, b, floor = 2.395, 2.96, z[2] + 0.085
    p.box(-0.205, a, 0.205, b, z[2], floor, "bulkhead", "deck", open_sides="f")
    y, high, n = 2.62, 1.105, (12, 10, 6)[level]
    loft(p, [oval(y - 0.01, floor - 0.004, 0.105, 0.135, n), oval(y, high - 0.022, 0.094, 0.120, n)], "funnel", (1.0, 0.05))
    if level == 0:
        loft(p, [oval(y - 0.01, floor - 0.004, 0.118, 0.148, n), oval(y - 0.01, floor + 0.024, 0.103, 0.133, n)], "dark")
        loft(p, [oval(y, high - 0.034, 0.093, 0.119, n), oval(y, high - 0.020, 0.106, 0.133, n), oval(y, high - 0.006, 0.106, 0.133, n), oval(y, high - 0.006, 0.090, 0.117, n), oval(y, high - 0.030, 0.088, 0.115, n)], "dark", caps=(None, "dark"))
        for x, q, r, up in ((-0.036, -0.03, 0.025, 0.012), (0.036, -0.03, 0.025, 0.012), (0, 0.055, 0.027, 0.004)):
            tube(p, (x, y + q, high - 0.032), (x, y + q + 0.008, high + up), r, "pipe", 5, cap=True)
    else:
        loft(p, [oval(y, high - 0.024, 0.104, 0.130, n), oval(y, high, 0.104, 0.130, n)], "dark", caps=(None, "dark"))
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.27, s * 0.505))  # bridge wings
        p.box(x0, y0 - 0.008, x1, y0 + 0.135, z[3] - 0.013, z[3] + 0.006, "white", "deck")
        if level == 2:
            p.box(s * 0.41 - 0.05, 2.52, s * 0.41 + 0.05, 2.90, z[2] + 0.01, z[2] + 0.10, "white", "tarpaulin")
            continue
        under = [(x0, y0 - 0.008), (x0, y0 + 0.135), (x1, y0 + 0.135), (x1, y0 - 0.008)]
        p.panel([(*q, z[3] - 0.013) for q in under], "white")
        x0, x1 = sorted((s * 0.225, s * 0.508))
        p.box(x0, y0 - 0.012, x1, y0, z[3] + 0.002, z[3] + 0.074, "white")
        x0, x1 = sorted((s * 0.496, s * 0.508))
        p.box(x0, y0, x1, y0 + 0.135, z[3] + 0.002, z[3] + 0.074, "white")
        davit_boat(p, s * 0.405, 2.70, z[2] + 0.004, 0.36, level == 0)
        if level == 0:
            cowl(p, s * 0.160, 2.455, floor, 0.026, 0.080)
        else:
            tube(p, (s * 0.16, 2.455, floor), (s * 0.16, 2.455, floor + 0.12), 0.03, "white", 4, cap=True)
    mast = 2.27
    p.gable(-0.075, 2.805, 0.075, 2.945, floor - 0.004, floor + 0.022, floor + 0.052, "white", "glass") if level < 2 else None
    tube(p, (0, mast, z[4]), (0, mast, 1.130), 0.017, "buff", (6, 4, 3)[level], 0.010, cap=True)
    if level == 0:
        fittings(p, z, y0, mast)
    return (0, y, high)


def fittings(p, z, y0, mast):
    """Rails, stairs, mast and lamps of the accommodation, near the eye only."""
    roof = z[4] + 0.004
    for s in (-1, 1):  # radar mast
        tube(p, (s * 0.07, mast + 0.05, roof - 0.004), (0, mast, 1.03), 0.009, "buff", 3)
    p.box(-0.030, mast - 0.055, 0.030, mast + 0.012, 0.992, 1.002, "buff")
    p.box(-0.013, mast - 0.045, 0.013, mast - 0.018, 1.002, 1.020, "white")
    p.bar((-0.080, mast - 0.032, 1.028), (0.080, mast - 0.032, 1.028), 0.014, "white", 0.018, caps=True)
    p.bar((-0.17, mast, 1.075), (0.17, mast, 1.075), 0.013, "buff", caps=True)
    p.box(-0.012, mast - 0.030, 0.012, mast - 0.010, 1.085, 1.110, "lamp", "dark")
    tube(p, (0, 2.165, roof - 0.004), (0, 2.165, roof + 0.045), 0.015, "buff", 6, 0.019, True)  # compass
    railing(p, [(-0.268, 2.352, roof), (-0.268, y0 + 0.003, roof), (0.268, y0 + 0.003, roof), (0.268, 2.352, roof), (-0.268, 2.352, roof)], 0.055, 0.40, (1.0,))
    for s in (-1, 1):
        railing(p, [(s * 0.497, y0 + 0.130, z[3] + 0.006), (s * 0.317, y0 + 0.130, z[3] + 0.006), (s * 0.317, 2.432, z[3] + 0.004), (0, 2.432, z[3] + 0.004)], 0.060, 0.36, (1.0,))
        railing(p, [(s * 0.467, 2.45, z[2] + 0.004), (s * 0.467, y0 - 0.012, z[2] + 0.004), (0, y0 - 0.012, z[2] + 0.004)], 0.060, 0.42)
        railing(p, [(s * 0.467, 2.95, z[2] + 0.004), (s * 0.467, 3.042, z[2] + 0.004), (0, 3.042, z[2] + 0.004)], 0.060, 0.42)
        railing(p, [(s * 0.447, 3.122, z[1] + 0.004), (0, 3.122, z[1] + 0.004)], 0.060, 0.3, (1.0,))
        for y in (2.12, 2.58, 3.04):
            tube(p, (s * 0.462, y, z[1] - 0.004), (s * 0.462, y, z[2] - 0.012), 0.008, "white")
        tube(p, (s * 0.480, y0 + 0.06, z[3] - 0.010), (s * 0.300, y0 + 0.06, z[3] - 0.105), 0.011, "white", 4)  # wing brace
        x0, x1 = sorted((s * 0.494, s * 0.516))  # side lights
        p.box(x0, y0 + 0.030, x1, y0 + 0.085, z[3] + 0.074, z[3] + 0.100, "box_green" if s < 0 else "box_red", "dark")
        p.box(s * 0.19 - 0.025, y0 - 0.024, s * 0.19 + 0.025, y0 - 0.010, z[3] - 0.050, z[3] - 0.022, "lamp", "dark")
        stair(p, s * 0.255, 2.60, z[2], 2.445, z[3])
        stair(p, s * 0.24, 3.24, z[0], 3.13, z[1])
        p.box(s * 0.24 - 0.035, 2.985, s * 0.24 + 0.035, 3.025, z[2], z[2] + 0.045, "white", "box_ochre")  # rafts in a rack


def windlass(p, x, y, z):
    p.box(x - 0.085, y - 0.040, x + 0.085, y + 0.045, z - 0.012, z + 0.010, "dark")
    drum(p, x - 0.085, x + 0.085, y, z + 0.045, 0.017, "rope", 5)
    for a, r in ((-0.060, 0.038), (0.028, 0.032)):
        drum(p, x + a, x + a + 0.030, y, z + 0.045, r, "rusty")
    p.box(x - 0.014, y + 0.012, x + 0.018, y + 0.070, z, z + 0.060, "box_green")


def forecastle(p, level, hull):
    z = hull.deck
    y = -3.52
    tube(p, (0, y, z(y) - 0.01), (0, y, 1.0), 0.022, "buff", (6, 4, 3)[level], 0.011, cap=True)  # foremast
    if level:
        if level == 1:
            for x in (-0.115, 0.115):
                p.box(x - 0.07, -3.76, x + 0.07, -3.67, z(-3.71) - 0.01, z(-3.71) + 0.075, "rusty")
        return
    p.bar((-0.10, y, 0.88), (0.10, y, 0.88), 0.013, "buff", caps=True)
    p.box(-0.013, y - 0.034, 0.013, y - 0.010, 0.93, 0.958, "lamp", "dark")
    for s in (-1, 1):
        tube(p, (s * 0.10, y + 0.07, z(y) - 0.004), (0, y, 0.80), 0.008, "buff")
        windlass(p, s * 0.115, -3.71, z(-3.71))
        a, v = (s * 0.115 - 0.045, -3.744, z(-3.71) + 0.045), -3.86
        b = (s * 0.085, v, z(v) + 0.008)
        p.panel([(c[0] + e, *c[1:]) for c, e in ((b, 0.011), (a, 0.011), (a, -0.011), (b, -0.011))], "chain")
        tube(p, (b[0], v - 0.010, z(v) - 0.01), (b[0], v - 0.010, z(v) + 0.016), 0.019, "dark", 6, cap=True)
        anchor(p, hull, s, -3.80, 0.285)
        bollards(p, s * (hull.edge(-3.53) - 0.070), -3.53, z(-3.53), s * -8, n=4)
        bollards(p, s * (hull.edge(-3.90) - 0.060), -3.90, z(-3.90), s * -38, n=4)
        stair(p, s * 0.30, BREAK + 0.105, z(BREAK + 0.1), BREAK + 0.008, z(BREAK - 0.01))
        path = [(s * (hull.skin(q, z(q)) - 0.018), q, z(q) + 0.010) for q in (-3.74, -3.58, BREAK - 0.012)]
        railing(p, path + [(s * 0.052, BREAK - 0.012, z(BREAK - 0.012))], 0.062, 0.45)
    p.box(-0.040, -3.655, 0.040, -3.585, z(-3.62) - 0.01, z(-3.62) + 0.024, "white", "dark")
    tube(p, (0, -4.03, z(-4.03) - 0.01), (0, -4.065, z(-4.03) + 0.20), 0.008, "white", 4)


def anchor(p, hull, s, y, h):
    """Stockless anchor housed in its hawse."""
    x, low = hull.skin(y, h), h - 0.080
    foot = hull.skin(y, low) + 0.016
    tube(p, (s * (x - 0.04), y, h + 0.03), (s * (x + 0.024), y, h + 0.03), 0.030, "dark", 8, cap=True)
    p.bar((s * (x + 0.024), y, h + 0.03), (s * foot, y, low), 0.018, "rusty")
    p.bar((s * foot, y - 0.045, low), (s * foot, y + 0.045, low), 0.026, "rusty", caps=True)
    for way in (-1, 1):
        p.bar((s * foot, y + way * 0.038, low), (s * (foot + 0.018), y + way * 0.050, low + 0.066), 0.024, "rusty", width_b=0.008)


def poop(p, hull):
    """Mooring gear and rail round the stern."""
    z = hull.deck
    half = [(1, q) for q in (POOP + 0.012, 3.2, 3.50, 3.70, 3.82)] + [(1, 3.87)]
    path = [(s * (hull.skin(q, z(q)) - 0.018), q, z(q) + 0.010) for s, q in half + [(-s, q) for s, q in half[::-1]]]
    railing(p, path, 0.062, 0.42)
    for s in (-1, 1):
        railing(p, [(s * 0.485, POOP + 0.012, z(POOP + 0.01)), (s * 0.052, POOP + 0.012, z(POOP + 0.01))], 0.062, 0.45)
        winch(p, s * 0.17, 3.42, z(3.42) + 0.004, 90 - 90 * s)
        bollards(p, s * (hull.edge(3.30) - 0.065), 3.30, z(3.30), s * 8, n=4)
        bollards(p, s * (hull.edge(3.68) - 0.070), 3.68, z(3.68), s * 40, n=4)
        stair(p, s * 0.38, POOP - 0.105, z(POOP - 0.1), POOP - 0.008, z(POOP + 0.01))
    p.box(-0.060, 3.50, 0.060, 3.58, z(3.54) - 0.01, z(3.54) + 0.055, "bulkhead", "deck")
    tube(p, (0, 3.835, z(3.83) - 0.01), (0, 3.875, z(3.83) + 0.24), 0.008, "white", 4)


def sides(p, hull):
    """Rail along the cargo deck, open at the manifold, and the stowed gangways."""
    for s in (-1, 1):
        for joints in ((POOP - 0.02, 0.62), (0.02, -0.8, -2.0, -2.8, BREAK + 0.03)):
            railing(p, [(s * (hull.edge(y) - 0.009), y, hull.deck(y, 0) + 0.016) for y in joints], 0.060, 0.62)
        x0, x1 = sorted((s * 0.478, s * 0.502))
        z = hull.deck(1.0) + 0.012
        p.box(x0, 0.84, x1, 1.42, z, z + 0.046, "ladder", "grating")
        y = 1.62  # fire box
        p.box(s * 0.31 - 0.018, y - 0.022, s * 0.31 + 0.018, y + 0.022, hull.deck(y) - 0.01, hull.deck(y) + 0.045, "box_red")
