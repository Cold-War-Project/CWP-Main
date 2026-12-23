"""The model destroyer_missile, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *

STERN, STEM, WIDE, DECK, UNDER = 4.70, -4.72, 1.02, 0.48, (0.07, 0.50)
# Half breadth: 0 stern to 1 bow, share of the full breadth on deck and on the water
FULL = ((0, 0.72, 0.56), (0.012, 0.75, 0.60), (0.05, 0.80, 0.68), (0.10, 0.86, 0.80), (0.17, 0.93, 0.92), (0.27, 0.985, 0.98), (0.40, 1, 1),
        (0.54, 1, 0.96), (0.64, 0.97, 0.85), (0.71, 0.92, 0.70), (0.77, 0.85, 0.54), (0.83, 0.74, 0.375), (0.88, 0.61, 0.245), (0.92, 0.46, 0.145),
        (0.955, 0.29, 0.075), (0.982, 0.13, 0.03), (1, 0.03, 0.012))
LINES = (FULL, tuple(FULL[i] for i in range(17) if i not in (1, 3, 6, 11)), tuple(FULL[i] for i in (0, 2, 4, 7, 9, 11, 13, 14, 16)))
# Rows of plating: share of the height, of the overhang at stern and stem, of the flare at stern and bow. The third is the knuckle
PLATES = ((0, 0, 0, 0, 0), (0.38, 0.6, 0.18, 0.30, 0.14), (0.74, 0.9, 0.52, 0.76, 0.90), (1, 1, 1, 1, 1))


def build(sheet, level):
    """Around 1965: knuckled clipper bow, slab-sided superstructure, two macks with lattice masts, a launcher aft."""
    p = docks.Part(sheet)
    near = level == 0
    d = clipper_hull(p, level, STERN, STEM, WIDE, DECK, 0.28, LINES[level], UNDER)
    l1, l2, l3, aft = d + 0.22, d + 0.43, d + 0.62, d + 0.42
    lip = 0.025 if level < 2 else 0

    # Superstructure
    storey(p, mirrored_ring((0.26, -1.95), (0.40, -1.80), (0.40, 1.36), (0.31, 1.44), (0.31, 2.36)), d, l1, lip=lip)
    storey(p, mirrored_ring((0.25, -1.91), (0.385, -1.765), (0.385, -0.72)), l1, l2, lip=lip)
    roof = storey(p, mirrored_ring((0.16, -1.73), (0.305, -1.58), (0.305, -1.10)), l2, l3, "bridge", lip, dense=1.3)
    storey(p, mirrored_ring((0.23, -1.098), (0.23, -0.78)), l2, l3 - 0.03, lip=0)
    storey(p, mirrored_ring((0.17, 1.46), (0.24, 1.53), (0.24, 2.28)), l1, aft, lip=lip)
    p.cylinder(0, 1.70, aft - 0.01, aft + 0.13, 0.125, 0.115, (12, 8, 5)[level], "house_plain", 0.5, cap="deck")
    p.cylinder(0, -1.36, l3 - 0.01, l3 + 0.07, 0.115, 0.10, (12, 8, 5)[level], "house_plain", 0.5, cap="deck")
    guidance_dish(p, level, 0, 1.70, aft + 0.13, 0.115, 180, 12)
    guidance_dish(p, level, 0, 2.09, aft, 0.115, 180, 8)
    guidance_dish(p, level, 0, -1.36, l3 + 0.07, 0.085, 0, 10)

    # Macks and their radars
    y, z = mack(p, level, -0.36, 0.38, 0.58, l1 - 0.01, d + 0.86, 0.10)
    lattice_mast(p, level, 0, y, z, d + 1.42, 0.17, 0.10)
    search_radar(p, level, 0, y, d + 1.42, 0.50, 0.19, 24)
    y2, z2 = mack(p, level, 1.03, 0.38, 0.54, l1 - 0.01, d + 0.80, 0.10)
    lattice_mast(p, level, 0, y2, z2, d + 1.00, 0.16, 0.11, 1)
    height_radar(p, level, 0, y2, d + 1.00, 0.38, 155)

    rocket_box(p, level, 0, 0.40, l1, 0)
    landing_deck(p, level, 3.97, 4.56, 0.385, 0.355, d + 0.045, d)
    if level < 2:
        for v, r in ((-2.75, 0.165), (2.80, 0.165), (3.60, 0.17)):  # rings under guns and launcher
            h = d + p.rise(v)
            p.cylinder(0, v, h - 0.02, h + 0.036 * (v < 0) + 0.004, r, r, (14, 8)[level], "steel", 0.4, cap="deck")
        for s in (-1, 1):
            triple_tubes(p, level, s * 0.392, 1.76, d, s * 12)
            wing = [(s * 0.30, -1.53), (s * 0.42, -1.53), (s * 0.485, -1.47), (s * 0.485, -1.28), (s * 0.42, -1.20), (s * 0.30, -1.20)][::s]
            slab(p, wing, l2 - 0.030, l2 + 0.003, "deck", "steel")
            shield(p, wing, l2 + 0.003, 0.085, (5, 4) if s > 0 else (5, 0))
            dome(p, 1, s * 0.165, 1.46 + 0.17, aft - 0.005, 0.048)
            if near:
                davits(p, s * 0.365, -0.34, l1, s, 0.54, 0.24)
            else:
                launch(p, s * 0.42, -0.34, l1 + 0.05, 0.54, 0.13)
                p.box(s * 0.35 - 0.035, 0.16, s * 0.35 + 0.035, 0.74, l1 - 0.005, l1 + 0.065, "raft")
    if near:
        upper_works(p, d, l1, l2, l3, aft, roof, y, y2)
        deck_gear(p, d, l1)
    elif level == 1:
        h = d + p.rise(-3.45)
        block(p, -3.52, -3.42, 0.46, h - 0.03, h + 0.07, side="house_plain", top="steel")
    return p, {"gun_fore": (0, -2.75, d + 0.04), "gun_aft": (0, 2.80, d + 0.004, 180), "missile_aft": (0, 3.60, d + 0.004, 180)}


# Pieces other missile ships could use. Radars, dishes and launchers face local -y before they are turned

def mirrored_ring(*half):
    """Outline from the points of its port half, front to back."""
    return [(-x, y) for x, y in half[:1]] + list(half) + [(-x, y) for x, y in half[:0:-1]]


def clipper_hull(p, level, stern, stem, wide, deck, sheer, lines, under, strip="side", dome=True):
    """Hull with a raked, hollow stem, a knuckle forward, a transom and a sonar dome under the bow. stern and stem are the
    ends of the deck, under how far the waterline ends inside them. Sets p.rise, p.edge and p.side(y, share of height, out),
    a point on the port side; returns the deck's height."""
    uv, low, boot, long = p.sheet.uv, 0.035, 0.07, stern - stem

    def spot(s, row):
        k, back, front, flat, bow = row
        top, water = (float(np.interp(s, [q[0] for q in lines], [q[i] for q in lines])) for i in (1, 2))
        flare = flat + (bow - flat) * min(max((s - 0.5) / 0.2, 0), 1)
        y = stern - s * long - under[0] * (1 - back) * max(0, 1 - s / 0.3) + under[1] * (1 - front) * max(0, 2 * s - 1)
        high = deck + sheer * max(0, (s - 0.52) / 0.48) ** 1.7
        return np.array((wide / 2 * (water + (top - water) * flare), y, boot + (high - boot) * k))

    def skin(quad, marks, row):
        name, flat = strip if row > 1 else "boot", abs(quad[0][1] - quad[1][1]) < 1e-6
        p.face(quad, [uv(name, -(q[1] + q[0] * flat) * 0.1226, v if row != 1 or v == 0.5 else 0) for q, v in zip(quad, marks)])
    ribs = []
    for s, *_ in lines:
        rows = [spot(s, row) for row in (PLATES if level < 2 else PLATES[::3])]
        x, y, _ = rows[0]
        ribs.append((s, [np.array((0, y * 0.985, -0.06 - 0.35 * x)), np.array((x * 0.95, y * 0.985, -0.06))] + rows,
                     [1, 0.5] + [1 - (q[2] - boot) / (rows[-1][2] - boot) for q in rows]))
    for (sa, a, m), (_, b, n) in zip(ribs, ribs[1:]):  # b lies nearer the bow
        for i in range(len(a) - 1):
            split = np.array((3e-5, 0, 0)) * (i == 4 and sa > 0.6)  # keeps the knuckle a sharp edge
            quad = [b[i] + split, a[i] + split, a[i + 1], b[i + 1]]
            marks = [n[i], m[i], m[i + 1], n[i + 1]]
            skin(quad, marks, i)
            skin([quad[j] * (-1, 1, 1) for j in (1, 0, 3, 2)], [marks[j] for j in (1, 0, 3, 2)], i)
        (wa, ya, za), (wb, yb, zb) = a[-1], b[-1]
        ia, ib = max(wa - 0.03, 0.004), max(wb - 0.03, 0.004)
        for s in (1, -1):  # waterway
            p.panel([(s * wb, yb, zb), (s * wa, ya, za), (s * ia, ya, za - low), (s * ib, yb, zb - low)][::s], "steel")
        p.face([(-ib, yb, zb - low), (ib, yb, zb - low), (ia, ya, za - low), (-ia, ya, za - low)],
               [uv("deck", y * 0.056, 0.5 + x / wide * 0.98) for x, y in ((-ib, yb), (ib, yb), (ia, ya), (-ia, ya))])
    for (_, q, m), order in ((ribs[0], (0, 1, 2, 3)), (ribs[-1], (1, 0, 3, 2))):  # transom and stem
        for i in range(1, len(q) - 1):
            ring, marks = [q[i], q[i] * (-1, 1, 1), q[i + 1] * (-1, 1, 1), q[i + 1]], [m[i], m[i], m[i + 1], m[i + 1]]
            skin([ring[j] for j in order], [marks[j] for j in order], i)
    p.edge = [tuple(q[-1]) for _, q, _ in ribs]
    p.rise = lambda y: float(np.interp(-y, [-q[1] for q in p.edge], [q[2] for q in p.edge])) - deck

    def side(y, share, out=0.0):
        row = [float(np.interp(share, [r[0] for r in PLATES], [r[i] for r in PLATES])) for i in range(5)]
        line = [spot(s, row) for s in np.linspace(0, 1, 120)]
        x, z = (float(np.interp(-y, [-q[1] for q in line], [q[i] for q in line])) for i in (0, 2))
        return np.array((x + out, y, z))
    p.side = side
    if dome and level < 2:
        n, tip = (8, 6)[level], stem + under[1]
        rings = [[(0.075 * f * math.cos(t), tip + v, -0.13 + 0.085 * f * math.sin(t)) for t in (2 * math.pi * k / n for k in range(n))]
                 for v, f in ((0.75, 0.25), (0.35, 0.9), (0.08, 1.0), (-0.03, 0.55))]
        for a, b in zip(rings, rings[1:]):
            loft(p, a, b, "antifoul")
        p.face(rings[-1], [uv("antifoul", q[0], 0.5) for q in rings[-1]])
    return deck - low


def tilted(p, up):
    """Point of a part that is raised by up degrees round the x axis; local -y is its line of sight."""
    c, s = math.cos(math.radians(up)), math.sin(math.radians(up))
    return lambda x, y, z, h=0.0: (x, y * c + z * s, h - y * s + z * c)


def guidance_dish(p, level, x, y, z, r, turn=0, up=10):
    """Missile guidance radar on z: drum, yoke, deep white dish of radius r with its feed; about 2.4 r high."""
    p.at(x, y, z, turn)
    n, uv, at, h = (14, 8, 6)[level], p.sheet.uv, tilted(p, up), 1.32 * r
    if level < 2:
        p.cylinder(0, 0.1 * r, -0.005, 0.36 * r, 0.62 * r, 0.52 * r, (10, 6)[level], "house_plain", 0.3, cap="steel")
    else:
        p.box(-0.4 * r, -0.2 * r, 0.4 * r, 0.6 * r, 0, r, "house_plain")

    def ring(size, v):
        return [at(r * size * math.cos(a), v * r, r * size * math.sin(a), h) for a in (2 * math.pi * (k + 0.5) / n for k in range(n))]
    rim, bowl, back = ring(1, -0.42), ring(0.58, -0.12), ring(0.42, 0.10)
    for k in range(n):
        j = (k + 1) % n
        if level < 2:
            p.face([rim[k], rim[j], bowl[j], bowl[k]], [uv("white", 0.02 * v, t) for v, t in ((k, 0.2), (j, 0.2), (j, 0.5), (k, 0.5))])
        p.face([rim[j], rim[k], back[k], back[j]], [uv("house_plain", 0.03 * v, t) for v, t in ((j, 0.2), (k, 0.2), (k, 0.6), (j, 0.6))])
    p.face(bowl if level < 2 else rim, [uv("white", 0.02 * k, 0.7) for k in range(n)])
    if level < 2:
        p.bar(at(0, 0.02 * r, 0, h), at(0, 0.62 * r, 0, h), 0.72 * r, "gun", 0.62 * r, caps=True)  # transmitter behind the dish
    if level == 1:
        p.box(-0.30 * r, 0.02 * r, 0.30 * r, 0.50 * r, 0.33 * r, h, "gun")  # yoke
    if level == 0:
        for s in (-1, 1):
            p.box(min(s * 0.40 * r, s * 0.60 * r), -0.08 * r, max(s * 0.40 * r, s * 0.60 * r), 0.50 * r, 0.33 * r, h + 0.30 * r, "gun", "steel")
        p.bar(at(0, -0.10 * r, 0, h), at(0, -0.74 * r, 0, h), 0.13 * r, "steel")
        p.bar(at(0, -0.72 * r, 0, h), at(0, -0.88 * r, 0, h), 0.24 * r, "dark", caps=True)
        for a in (0.5, 2.6, 4.71):
            wire(p, at(0.92 * r * math.cos(a), -0.38 * r, 0.92 * r * math.sin(a), h), at(0, -0.80 * r, 0, h), 0.013, "steel")
        p.bar(at(0, 0.05 * r, 0.50 * r, h), at(0, 0.45 * r, 0.50 * r, h), 0.30 * r, "steel", caps=True)  # television sight on top
    p.at()


def height_radar(p, level, x, y, z, size, turn=0, lean=18):
    """Three-dimensional air search radar on z: a square flat array with cut corners, leaning back in its girder frame."""
    p.at(x, y, z, turn)
    a, c, at, uv, deep = size / 2, size * 0.14, tilted(p, lean), p.sheet.uv, 0.030
    mid = 0.075 + a * math.cos(math.radians(lean))
    ring = [(c - a, -a), (a - c, -a), (a, c - a), (a, a - c), (a - c, a), (c - a, a), (-a, a - c), (-a, c - a)]
    if level == 2:
        ring = [(-a, -a), (a, -a), (a, a), (-a, a)]
    face = [at(u, -deep, w, mid) for u, w in ring]
    rear = [at(u, 0, w, mid) for u, w in ring]
    p.face(face, [uv("radar", u * 0.16, 0.5 - w / size * 0.98) for u, w in ring])
    p.face(rear[::-1], [uv("lattice", u * 0.11, 0.5 - w / size) for u, w in ring[::-1]])
    for i in range(len(ring)):
        j = (i + 1) % len(ring)
        p.panel([rear[i], rear[j], face[j], face[i]][::-1], "steel")
    p.cylinder(0, 0, -0.005, 0.085, 0.055, 0.042, (8, 5, 4)[level], "steel", 0.2, cap="dark")
    if level < 2:
        p.bar((0, 0.03, 0.06), at(0, 0.05, 0.12 * size, mid), 0.075, "house_plain", 0.08, caps=True)  # turning gear
    if level == 0:
        for u in (-0.26, 0.26):  # frame behind the array
            p.bar(at(u * size, 0.022, -0.42 * size, mid), at(u * size, 0.022, 0.42 * size, mid), 0.020, "steel", 0.044)
            p.bar(at(u * size, 0.035, 0.24 * size, mid), (0, 0.06, 0.08), 0.018, "steel")
        for w in (-0.28, 0.30):
            p.bar(at(-0.46 * size, 0.016, w * size, mid), at(0.46 * size, 0.016, w * size, mid), 0.018, "steel", 0.030)
        p.bar(at(a + 0.012, -0.015, c - a, mid), at(a + 0.012, -0.015, a - c, mid), 0.026, "dark", caps=True)  # feed along one side
        p.bar(at(-0.30 * size, -0.02, a + 0.012, mid), at(0.30 * size, -0.02, a + 0.012, mid), 0.030, "steel", caps=True)
    p.at()


def search_radar(p, level, x, y, z, wide, high, turn=0):
    """Long range air search radar on z: a bent mesh reflector with a row of feeds held in front of it."""
    p.at(x, y, z, turn)
    n, uv, foot = (6, 4, 1)[level], p.sheet.uv, 0.055
    curve = [(wide * t, -0.55 * wide * t * t * (level < 2)) for t in np.linspace(-0.5, 0.5, n + 1)]
    rows = ((foot, -0.030), (foot + high * 0.5, 0.0), (foot + high, -0.030)) if level == 0 else ((foot, 0), (foot + high, 0))
    for (za, va), (zb, vb) in zip(rows, rows[1:]):
        for (a, u), (b, v) in zip(curve, curve[1:]):
            quad, marks = [(a, u + va, za), (b, v + va, za), (b, v + vb, zb), (a, u + vb, zb)], [(w * 0.13, 1 - (h - foot) / high) for w, h in ((a, za), (b, za), (b, zb), (a, zb))]
            p.face(quad, [uv("lattice", *m) for m in marks])
            p.face([np.add(quad[j], (0, 0.006, 0)) for j in (1, 0, 3, 2)], [uv("lattice", *marks[j]) for j in (1, 0, 3, 2)])
    p.bar((0, 0.02, -0.01), (0, 0.02, foot + high * 0.75), 0.050, "steel", width_b=0.03)
    if level == 0:
        for h in (foot, foot + high):
            for (a, u), (b, v) in zip(curve[::2], curve[2::2]):
                p.bar((a, u - 0.027, h), (b, v - 0.027, h), 0.016, "steel")
        p.bar((0, 0.02, foot - 0.012), (0, -0.30 * wide, foot - 0.012), 0.022, "steel")
        for s in (-1, 1):
            p.bar((s * wide * 0.25, -0.02, foot), (0, -0.29 * wide, foot - 0.008), 0.014, "steel")
        p.bar((0, -0.30 * wide, foot - 0.02), (0, -0.30 * wide, foot + high * 0.55), 0.022, "steel")
        p.bar((-0.24 * wide, -0.30 * wide, foot + high * 0.5), (0.24 * wide, -0.30 * wide, foot + high * 0.5), 0.034, "dark", caps=True)
    p.at()


def rocket_box(p, level, x, y, z, turn=0, up=0):
    """Launcher for eight anti-submarine rockets on z: four pairs of cells side by side on a turntable; 0.36 wide, 0.36 long, 0.27 high."""
    p.at(x, y, z, turn)
    at, h = tilted(p, up), 0.180
    if level == 2:
        p.box(-0.18, -0.18, 0.18, 0.18, 0, 0.27, "house_plain")
        return p.at()
    p.cylinder(0, 0, -0.005, 0.045, 0.165, 0.150, (12, 6)[level], "steel", 0.4, cap="dark")
    if level:
        p.bar(at(0, 0.18, 0, h), at(0, -0.18, 0, h), 0.36, "house_plain", 0.17, caps=True)
    else:
        p.box(-0.10, -0.09, 0.10, 0.11, 0.04, 0.10, "gun", "dark")
        for k in range(4):
            u = (k - 1.5) * 0.079
            p.bar(at(u, 0.18, 0, h), at(u, -0.18, 0, h), 0.072, "house_plain", 0.170, caps=True)
            for w in (-0.041, 0.041):  # doors
                for v, way in ((-0.184, 1), (0.184, -1)):
                    p.panel([at(u + s * 0.029, v, w + t, h) for s, t in ((-way, -0.034), (way, -0.034), (way, 0.034), (-way, 0.034))], "white" if way > 0 else "steel")
        p.bar(at(-0.154, 0, 0, h), at(0.154, 0, 0, h), 0.10, "dark", 0.15)  # what shows between the pairs
        for s in (-1, 1):
            p.box(s * 0.172 - 0.016, -0.05, s * 0.172 + 0.016, 0.07, 0.03, 0.225, "gun", "steel")
        for v in (-0.12, 0.10):
            p.bar(at(-0.158, v, 0.089, h), at(0.158, v, 0.089, h), 0.022, "steel", 0.014, caps=True)
    p.at()


def whip(p, x, y, z, high=0.40, lean=(0.0, 0.0)):
    """Whip aerial on its insulator; lean is how far the tip stands off in x and y. 18 triangles."""
    p.bar((x, y, z - 0.005), (x, y, z + 0.045), 0.032, "white", width_b=0.022, caps=True)
    p.bar((x, y, z + 0.04), (x + lean[0], y + lean[1], z + high), 0.017, "steel", width_b=0.012)


def mack(p, level, y, w, long, z0, z1, rake=0.10, x=0.0):
    """Mast and stack in one: broad raked funnel, uptakes in the after half of its top, a closed foot for a mast before them.
    Adds one place to p.smoke; returns y and z where the mast stands."""
    p.smoke = getattr(p, "smoke", []) + [(x, y + rake + long * 0.2, z1 + 0.06)]
    shape = rounded(-0.5, 0.5, 1, 0.30, 0.30, (6, 4)[level], power=0.8) if level < 2 else [(-0.5, -0.3), (-0.3, -0.5), (0.3, -0.5), (0.5, -0.3), (0.5, 0.3), (0.3, 0.5), (-0.3, 0.5), (-0.5, 0.3)]

    def ring(f, size, lift=0.0):
        return [(x + u * w * size, y + rake * f + v * (long - w + w * size), z0 + (z1 - z0) * f + lift) for u, v in shape]
    if level == 2:
        loft(p, ring(0, 1), ring(1, 0.88), "funnel")
        slab_top(p, [q[:2] for q in ring(1, 0.88)], z1, "dark")
        return y + rake - long * 0.12, z1
    loft(p, ring(0, 1), ring(0.80, 0.90), "funnel", (1, 0.24))
    loft(p, ring(0.80, 0.90), ring(0.80, 0.98), "dark")
    loft(p, ring(0.80, 0.98), ring(1, 0.94), "funnel", (0.21, 0.0))
    slab_top(p, [q[:2] for q in ring(1, 0.94)], z1, "dark")
    top, front = y + rake, y + rake - long * 0.12
    p.box(x - w * 0.30, front - long * 0.17, x + w * 0.30, front + long * 0.17, z1 - 0.005, z1 + 0.035, "house_plain", "deck")
    for s in (-1, 1):  # uptakes, cut off at a slant
        a, b = x + s * w * 0.18 - w * 0.13, x + s * w * 0.18 + w * 0.13
        block(p, top + long * 0.11, top + long * 0.38, w * 0.27, z1 - 0.005, z1 + 0.055, w * 0.24, 0.03, -0.04, "dark", "dark", (a + b) / 2)
    if level == 0:
        loft(p, ring(0.45, 0.95), ring(0.45, 1.04, 0.012), "dark")  # hoop
        loft(p, ring(0.45, 1.04, 0.012), ring(0.45, 0.95, 0.026), "steel")
        for s in (-1, 1):
            u, v0, v1 = x + s * w * 0.505, y + rake * 0.15 - long * 0.17, y + rake * 0.15 + long * 0.17
            tilt = -s * w * 0.0135
            q = [(u, v0, z0 + 0.05), (u, v1, z0 + 0.05), (u + tilt, v1 + 0.015, z0 + 0.145), (u + tilt, v0 + 0.015, z0 + 0.145)]
            p.panel(q if s > 0 else [q[i] for i in (1, 0, 3, 2)], "grille")  # air intake
            p.bar((x + s * w * 0.20, y + long * 0.51, z0), (x + s * w * 0.18, y + rake + long * 0.50, z1 + 0.03), 0.026, "steel", caps=True)
    return front, z1 + 0.035


def lattice_mast(p, level, x, y, z, top, foot=0.17, head=0.10, bays=3):
    """Four-legged mast from z to top with cross braces and a small platform; foot and head are its widths."""
    if level:
        p.bar((x, y, z - 0.01), (x, y, top), foot * 0.92, "lattice", width_b=head * 0.92)
        return

    def corner(k, t):
        r = (foot + (head - foot) * t) / 2
        return np.array((x + r * (1, 1, -1, -1)[k % 4], y + r * (-1, 1, 1, -1)[k % 4], z + (top - z) * t))
    for k in range(4):
        p.bar(corner(k, 0) - (0, 0, 0.005), corner(k, 1), 0.022, "steel", width_b=0.017)
        for i in range(bays):
            a, b = i / bays, (i + 1) / bays
            wire(p, corner(k + i % 2, a), corner(k + 1 - i % 2, b), 0.014)
            if b < 1:
                wire(p, corner(k, b), corner(k + 1, b), 0.016)
    p.bar((x, y, z - 0.01), (x, y, top), 0.026, "mast")
    slab(p, [(x + u * head * 0.85, y + v * head * 0.85) for u, v in ((-0.5, -1), (0.5, -1), (1, -0.5), (1, 0.5), (0.5, 1), (-0.5, 1), (-1, 0.5), (-1, -0.5))], top - 0.014, top + 0.002, "deck", "steel")


def triple_tubes(p, level, x, y, z, turn=0):
    """Three light torpedo tubes on z, two below and one above, mouths to local -y; 0.42 long."""
    p.at(x, y, z, turn)
    if level:
        p.bar((0, 0.20, 0.075), (0, -0.20, 0.075), 0.085, "house_plain", 0.08, caps=True)
        return p.at()
    p.cylinder(0, 0, -0.005, 0.035, 0.055, 0.045, 8, "steel", 0.2, cap="dark")
    for u, w in ((-0.027, 0.063), (0.027, 0.063), (0, 0.108)):
        drum(p, (u, 0.19, w), (u, -0.22, w), 0.026, "house_plain", "dark")
        drum(p, (u, 0.225, w), (u, 0.185, w), 0.018, "steel", "steel", 5)
    for v in (-0.12, 0.10):
        p.box(-0.056, v - 0.012, 0.056, v + 0.012, 0.028, 0.085, "steel")
    p.at()


def chaff_launcher(p, x, y, z, turn=0):
    """Six short decoy mortars in two rows on z, throwing towards local -y."""
    p.at(x, y, z, turn)
    p.box(-0.055, -0.045, 0.055, 0.050, -0.005, 0.030, "steel", "steel")
    for u in (-0.034, 0, 0.034):
        for v, h in ((-0.020, 0.095), (0.022, 0.115)):
            p.bar((u, v, 0.025), (u, v - 0.045, h), 0.026, "dark", caps=True)
    p.at()


def raft_drums(p, x, y, z, side, count=2):
    """Inflatable rafts in drums, lying one behind the other in a cradle on z."""
    for k in range(count):
        v = y + 0.15 * k
        drum(p, (x, v - 0.062, z + 0.052), (x, v + 0.062, z + 0.052), 0.034, "canister", "white")
    for u in (-0.020, 0.020):
        p.box(x + u - 0.007, y - 0.066, x + u + 0.007, y + 0.15 * count - 0.084, z - 0.005, z + 0.030, "dark")


def landing_deck(p, level, y0, y1, wide0, wide1, z, foot):
    """Raised landing deck from y0 (half breadth wide0) to y1 (wide1) with its markings, and safety nets over both sides; foot is the deck below."""
    ring = [(-wide0, y0), (wide0, y0), (wide1, y1), (-wide1, y1)]
    loft(p, [(*q, foot - 0.01) for q in ring], [(*q, z) for q in ring], "house_plain")
    p.face([(*q, z) for q in ring], [p.sheet.uv("nonskid", q[1] * 0.02, 0.5 + q[0]) for q in ring])
    if level == 2:
        return
    y, r, n = (y0 + y1) / 2, min(y1 - y0, 2 * wide1) * 0.36, (16, 8)[level]
    turns = [2 * math.pi * k / n for k in range(n + 1)]
    for a, b in zip(turns, turns[1:]):
        p.panel([(q * math.cos(t), y + q * math.sin(t), z + 0.007) for q, t in ((r, a), (r, b), (r - 0.022, b), (r - 0.022, a))], "white")
    if level:
        return
    for s in (-1, 1):
        a, b = (s * (wide0 - 0.025), y0 + 0.02), (s * (wide1 - 0.025), y1 - 0.02)
        line(p, a, b, z + 0.007, 0.016)
        p.panel([(s * wide0, y0, z - 0.004), (s * wide1, y1, z - 0.004), (s * (wide1 + 0.10), y1, z + 0.012), (s * (wide0 + 0.10), y0, z + 0.012)][::-s], "net")
        p.panel([(s * wide0, y0, z - 0.007), (s * wide1, y1, z - 0.007), (s * (wide1 + 0.10), y1, z + 0.009), (s * (wide0 + 0.10), y0, z + 0.009)][::s], "net")
        p.bar((s * (wide0 + 0.10), y0 - 0.008, z + 0.011), (s * (wide1 + 0.10), y1 + 0.008, z + 0.011), 0.016, "steel")
        for k in range(5):
            v = y0 + (y1 - y0) * k / 4
            u = wide0 + (wide1 - wide0) * k / 4
            p.bar((s * (u - 0.004), v, z - 0.005), (s * (u + 0.10), v, z + 0.011), 0.016, "steel")
    line(p, (0, y0 + 0.02), (0, y1 - 0.02), z + 0.009, 0.014, dash=0.05)
    line(p, (-wide0 + 0.04, y0 + 0.027), (wide0 - 0.04, y0 + 0.027), z + 0.007, 0.016)
    for s in (-1, 1):
        line(p, (s * 0.05 - 0.035, y), (s * 0.05 + 0.035, y), z + 0.008, 0.016)


# Small gear of this ship

def upper_works(p, d, l1, l2, l3, aft, roof, y, y2):
    """Mast fittings, aerials and what stands on the houses."""
    for h, half in ((d + 1.10, 0.36), (d + 1.27, 0.24)):
        yard(p, y, h, half, back=0.04)
    for s in (-1, 1):
        p.cylinder(s * 0.29, y + 0.03, d + 1.105, d + 1.185, 0.028, 0.022, 6, "white", 0.1, cap="white")  # warning receivers
        p.bar((s * 0.20, y + 0.03, d + 1.27), (s * 0.20, y + 0.03, d + 1.42), 0.015, "steel")
        wire(p, (s * 0.33, y + 0.04, d + 1.10), (s * 0.20, -0.80, l3 - 0.03), 0.012, "dark")  # signal halyards
        wire(p, (s * 0.24, y + 0.03, d + 1.10), (s * 0.15, -0.80, l3 - 0.03), 0.012, "dark")
        wire(p, (s * 0.21, y + 0.04, d + 1.27), (s * 0.06, y2 - 0.02, d + 0.99), 0.012, "dark")
        whip(p, s * 0.33, -0.80, l2, 0.62, (s * 0.05, 0.05))
        whip(p, s * 0.355, 0.80, l1, 0.60, (s * 0.09, 0.03))
        whip(p, s * 0.285, 2.32, l1, 0.62, (s * 0.10, 0.06))
        chaff_launcher(p, s * 0.325, -0.98, l2, -s * 65)
        raft_drums(p, s * 0.355, 0.22, l1, s, 3)
        raft_drums(p, s * 0.27, 1.62, l1, s, 2)
        p.cylinder(s * 0.435, -1.36, l2, l2 + 0.10, 0.013, 0.013, 5, "steel", 0.1)  # signal lamps
        p.bar((s * 0.415, -1.36, l2 + 0.115), (s * 0.462, -1.36, l2 + 0.115), 0.045, "lamp", caps=True)
        p.bar((s * 0.38, -1.36, l1 + 0.10), (s * 0.45, -1.36, l2 - 0.03), 0.026, "steel")
        p.box(s * 0.255 - 0.035, 0.0 - 0.10, s * 0.255 + 0.035, 0.04, l1 - 0.005, l1 + 0.075, "gun", "steel")  # lockers
        p.box(s * 0.16 - 0.055, -0.98, s * 0.16 + 0.055, -0.88, l3 - 0.035, l3 + 0.045, "net", "raft")  # flag lockers
        dome(p, 1, s * 0.215, -1.02, l3 - 0.005, 0.050)
        ladder(p, (s * 0.44, -0.86, d), (s * 0.44, -0.70, l1), 0.06)
        ladder(p, (s * 0.31, -0.54, l1), (s * 0.31, -0.70, l2), 0.06)
        ladder(p, (s * 0.355, 2.18, d), (s * 0.355, 2.00, l1), 0.06)
        railing(p, [(s * x, v, l1) for x, v in ((0.405, 0.02), (0.405, 1.35), (0.317, 1.44), (0.317, 2.36))], 0.075, 0.34, 2)
        railing(p, [(s * 0.395, -1.18, l2), (s * 0.395, -0.71, l2), (0, -0.71, l2)], 0.075, 0.30, 2)
        railing(p, [(s * 0.25, 1.92, aft), (s * 0.25, 2.29, aft), (0, 2.29, aft)], 0.07, 0.19, 1)
    railing(p, [(0.317, 2.36, l1), (-0.317, 2.36, l1)], 0.075, 0.21, 2)
    railing(p, [(*q, l3) for q in grow(roof, -0.012)], 0.055, 0.30, 1, True)
    # Surface search radar on a bracket of the fore mast
    p.box(-0.055, y - 0.19, 0.055, y - 0.045, d + 1.155, d + 1.170, "steel", "deck")
    p.bar((0, y - 0.135, d + 1.165), (0, y - 0.135, d + 1.205), 0.030, "dark")
    p.bar((-0.12, y - 0.125, d + 1.225), (0.12, y - 0.145, d + 1.225), 0.030, "radar", 0.045, caps=True)
    p.bar((0, -1.62, l3), (0, -1.62, l3 + 0.07), 0.034, "steel", caps=True)  # compass


def deck_gear(p, d, l1):
    """Anchors, breakwater, bollards, hatches, railings."""
    def on_deck(y):
        return d + p.rise(y)
    for s in (-1, 1):
        flip = np.array((s, 1, 1))
        a, b = p.side(-4.02, 0.90, 0.010), p.side(-4.02, 0.68, 0.016)  # anchor
        p.bar(a * flip, b * flip, 0.030, "dark", caps=True)
        for w in (-1, 1):
            p.bar(b * flip, p.side(-4.02 + w * 0.075, 0.78, 0.018) * flip, 0.034, "dark", width_b=0.016, caps=True)
        points = [(s * x, y, on_deck(y) + 0.008) for x, y in ((0.085, -3.66), (0.075, -3.86), (0.13, -4.02))]  # chain
        for a, b in zip(points, points[1:]):
            p.bar(a, b, 0.028, "mast", 0.016)
        h = on_deck(-3.70)
        p.cylinder(s * 0.115, -3.70, h - 0.01, h + 0.02, 0.055, 0.055, 8, "steel", 0.2, cap="steel")
        p.cylinder(s * 0.115, -3.70, h + 0.02, h + 0.08, 0.030, 0.040, 8, "dark", 0.2, cap="steel")
        a, b = on_deck(-3.52) - 0.01, on_deck(-3.34) - 0.01  # breakwater
        thin(p, [(0, -3.52, a), (s * 0.28, -3.34, b), (s * 0.28, -3.365, b + 0.09), (0, -3.555, a + 0.10)], "house_plain")
        p.bar((s * 0.15, -3.335, on_deck(-3.335) - 0.005), (s * 0.15, -3.437, on_deck(-3.43) + 0.07), 0.014, "steel")
        for x, y in ((0.175, -3.95), (0.375, -2.42), (0.425, 2.52)):
            bollards(p, s * x, y, on_deck(y))
        for x, y, high in ((0.26, -3.10, 0.05), (0.36, 3.12, 0.06)):
            ventilator(p, s * x, y, on_deck(y), high, 0.036)
        for x, y, w, l in ((0.13, -3.16, 0.055, 0.07), (0.30, 3.30, 0.045, 0.08), (0.20, 2.46, 0.05, 0.05)):  # hatches
            h = on_deck(y)
            p.box(s * x - w, y - l, s * x + w, y + l, h - 0.012, h + 0.035, "steel", "house_plain")
        h = on_deck(2.60)
        p.bar((s * 0.36 - 0.05, 3.40, h + 0.05), (s * 0.36 + 0.05, 3.40, h + 0.05), 0.06, "raft")  # hawser reels
        for u in (-0.055, 0.055):
            p.box(s * 0.36 + u - 0.007, 3.36, s * 0.36 + u + 0.007, 3.44, h - 0.01, h + 0.09, "steel")
        edge = [(s * (x - 0.012), y, z - 0.004) for x, y, z in p.edge if y < 3.9]
        railing(p, edge[:-1], 0.085, 0.62)
        a, b = p.edge[-2], p.edge[-1]
        railing(p, [(s * (a[0] - 0.012), a[1], a[2] - 0.004), (0, b[1] + 0.01, b[2] - 0.004)], 0.085, 0.48)
    h = p.edge[-1][2]
    p.bar((0, -4.64, h - 0.014), (0, -4.726, h), 0.046, "steel", 0.036, caps=True)  # chock over the stem
    h = on_deck(-4.58)
    p.bar((0, -4.58, h - 0.01), (0, -4.62, h + 0.26), 0.018, "steel", width_b=0.012)  # jackstaff
