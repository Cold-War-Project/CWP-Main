"""The model cruiser_gun, built by tools/3d/warships.py, which also paints its texture."""
from fittings import *

STERN, STEM, WIDE, UNDER = 6.70, -6.92, 1.36, (0.10, 0.50)
# Fine entry, long middle, square stern; columns as in fittings.LINES
SLIM = ((0, 0.80, 0.52), (0.02, 0.845, 0.60), (0.06, 0.90, 0.72), (0.12, 0.95, 0.85), (0.20, 0.985, 0.95), (0.30, 1, 0.99), (0.50, 1, 0.99),
        (0.58, 0.98, 0.94), (0.65, 0.93, 0.82), (0.71, 0.86, 0.67), (0.77, 0.76, 0.49), (0.82, 0.655, 0.345), (0.87, 0.52, 0.215),
        (0.91, 0.395, 0.13), (0.945, 0.265, 0.07), (0.975, 0.135, 0.03), (0.992, 0.055, 0.014), (1, 0.016, 0.01))
SLIMMER = (SLIM, tuple(SLIM[i] for i in (0, 2, 4, 6, 8, 10, 12, 13, 14, 15, 17)), tuple(SLIM[i] for i in (0, 3, 6, 9, 12, 14, 17)))


def build(sheet, level):
    """War-built cruiser: three triple turrets, two islands with a slim funnel each, floatplane catapults at the stern."""
    p = docks.Part(sheet)
    near = level == 0
    n = (5, 4, 3)[level]
    d = shaped_hull(p, level, STERN, STEM, WIDE, 0.60, 0.34, SLIMMER[level], UNDER, wood=(-5.50, 9))
    l1, l2, l3, l4 = d + 0.24, d + 0.46, d + 0.66, d + 0.84
    lip = 0.03 if level < 2 else 0
    p.cylinder(0, -3.20, d, d + 0.28, 0.24, 0.24, (18, 10, 6)[level], "house_plain", 0.8, cap="deck")

    # Forward island
    first = storey(p, rounded(-2.68, -0.24, 0.68, 0.30, 0.08, n), d, l1, lip=lip)
    second = storey(p, rounded(-2.60, -0.94, 0.48, 0.24, 0.06, n), l1, l2, lip=lip)
    third = storey(p, rounded(-2.08, -0.96, 0.46, 0.20, 0.06, n), l2, l3, lip=lip)
    fourth = storey(p, rounded(-2.03, -1.22, 0.42, 0.20, 0.06, n), l3, l4, "bridge", lip, dense=1.4)
    tower = storey(p, rounded(-1.66, -1.26, 0.28, 0.10, 0.10, n), l4, d + 1.06, "house_plain", lip * 1.5)
    big_director(p, level, 0, -1.46, d + 1.06, 0.80)

    # After island
    last = storey(p, rounded(0.44, 2.68, 0.68, 0.08, 0.30, n), d, l1, lip=lip)
    house = storey(p, rounded(1.32, 2.14, 0.46, 0.06, 0.16, n), l1, l2, lip=lip)
    storey(p, rounded(1.50, 1.86, 0.28, 0.10, 0.10, n), l2, d + 0.68, "house_plain", lip)
    big_director(p, level, 0, 1.68, d + 0.68, 0.75)
    twin_mount(p, level, 0, -2.36, l2, 0)
    twin_mount(p, level, 0, 2.38, l1, 180)

    if level < 2:
        aa_director(p, level, 0, -1.86, l4, 0, 0.75)
        aa_director(p, level, 0, 2.00, l2, 180, 0.75)
        for s in (-1, 1):  # bridge wings
            wing = [(s * 0.21, -1.96), (s * 0.50, -1.90), (s * 0.55, -1.78), (s * 0.50, -1.64), (s * 0.21, -1.58)][::s]
            slab(p, wing, l3 - 0.027, l3 - 0.005, "deck", "steel")
            if near:
                shield(p, wing, l3 - 0.005, 0.08, (4,))
                p.bar((s * 0.25, -1.77, l2 + 0.05), (s * 0.46, -1.77, l3 - 0.02), 0.026, "steel")
                p.cylinder(s * 0.47, -1.77, l3 - 0.005, l3 + 0.065, 0.013, 0.013, 5, "steel", 0.1)
                p.bar((s * 0.47, -1.795, l3 + 0.08), (s * 0.47, -1.745, l3 + 0.08), 0.036, "lamp", caps=True)
    if near:
        for ring, z, aft in ((second, l2, -2.16), (fourth, l4, -1.70), (tower, d + 1.06, 9), (house, l2, 9)):
            open_ = [i for i in range(len(ring)) if max(ring[i][1], ring[(i + 1) % len(ring)][1]) > aft]
            shield(p, ring, z, 0.065, open_)
        for ring, z in ((first, l1), (last, l1)):
            railing(p, [(*q, z) for q in grow(ring, -0.012)], 0.07, 0.6, 1, True)

    # Funnels
    for y, high in ((-0.56, 1.36), (0.74, 1.28)):
        if level < 2:
            storey(p, rounded(y - 0.29, y + 0.29, 0.40, 0.08, 0.08, n), l1, l1 + 0.12, "house_plain", 0.015)
        slim_funnel(p, level, y, 0.27, 0.42, l1 + (0.11 if level < 2 else 0), d + high, 0.10)

    # Masts: lattice tower forward, tripod aft
    if level < 2:
        lattice(p, level, -1.08, l3, d + 1.66, 0.20, 0.09)
        p.bar((0, -1.08, d + 1.64), (0, -1.08, d + 2.02), 0.045, "steel", width_b=0.03)
        air_search(p, level, -1.08, d + 2.00, 0.40, 0.18, 0, 25)
        p.bar((0, 1.20, l1), (0, 1.20, d + 1.72), 0.055, "mast", width_b=0.035)
        for s in (-1, 1):
            p.bar((s * 0.14, 1.41, l2 - 0.005), (0, 1.20, d + 1.34), 0.028, "steel")
        slab(p, rounded(1.10, 1.32, 0.22, 0.05, 0.05, n), d + 1.70, d + 1.72, "deck", "steel")
        dish_radar(p, level, 0, 1.21, d + 1.73, 0.145, 200)
    else:
        p.bar((0, -1.08, l3), (0, -1.08, d + 2.22), 0.085, "mast", width_b=0.05)
        p.bar((0, 1.20, l1), (0, 1.20, d + 1.90), 0.070, "mast", width_b=0.045)
    if near:
        slab(p, rounded(-1.21, -0.95, 0.26, 0.06, 0.06, 4), d + 1.64, d + 1.66, "deck", "steel")
        shield(p, rounded(-1.21, -0.95, 0.26, 0.06, 0.06, 4), d + 1.66, 0.05)
        slab(p, rounded(-1.26, -0.92, 0.32, 0.06, 0.06, 4), d + 1.24, d + 1.26, "deck", "steel")
        p.box(-0.09, -1.245, 0.09, -1.205, d + 1.26, d + 1.34, "radar", "steel")  # surface search
        yard(p, -1.08, d + 1.86, 0.44, back=0.05)
        yard(p, -1.08, d + 1.52, 0.30, back=0.04)
        yard(p, 1.20, d + 1.54, 0.34)
        yard(p, 1.20, d + 1.38, 0.20)
        p.bar((0, -0.985, d + 1.65), (0, -0.985, d + 2.24), 0.022, "steel", width_b=0.013)  # topmast behind the aerial
        slab(p, rounded(1.06, 1.34, 0.56, 0.05, 0.05, 4), d + 0.90, d + 0.92, "deck", "steel")  # searchlights
        for s in (-1, 1):
            p.bar((s * 0.22, 1.20, d + 0.905), (0, 1.20, d + 0.70), 0.022, "steel")
            searchlight(p, s * 0.19, 1.20, d + 0.92, s)
        for a, b in [((s * 0.30, -1.05, d + 1.86), (s * 0.24, 1.20, d + 1.54)) for s in (-1, 1)] + \
                    [((0, -0.985, d + 2.20), (0, 1.12, d + 1.72)), ((0, 1.23, d + 1.68), (0, 2.12, l2 + 0.06))] + \
                    [((s * u, -1.05, d + 1.86), (s * v, -1.02, l3 + 0.01)) for s in (-1, 1) for u, v in ((0.42, 0.22), (0.32, 0.17))] + \
                    [((s * 0.02, 1.20, d + 1.50), (s * 0.32, 1.40, l1 + 0.01)) for s in (-1, 1)]:
            wire(p, a, b, 0.012, "dark")

    # Side guns
    for s in (-1, 1):
        for y in (-1.40, 1.52):
            twin_mount(p, level, s * 0.50, y, d, 90 * s)
        if level < 2:
            for x, y, z, r, drop, turn in ((0.44, -1.98, l1, 0.155, 0.235, 60), (0.44, -0.58, l1, 0.155, 0.235, 90),
                                           (0.44, 0.74, l1, 0.155, 0.235, 90), (0.44, 2.04, l1, 0.155, 0.235, 120), (0.34, 4.52, d - 0.01, 0.155, 0, 150)):
                tub(p, level, s * x, y, z, r, drop, 0.08)
                quad_gun(p, level, s * x, y, z + 0.012, turn * s)
        else:
            for y in (-1.98, -0.58, 0.74, 2.04):
                p.box(s * 0.43 - 0.11, y - 0.11, s * 0.43 + 0.11, y + 0.11, d, l1 + 0.08, "house_plain", "dark")

    if near:
        gear(p, d, l1, l2)
        forecastle(p, d)
        quarterdeck(p, d)
        rail = [(x - 0.012, y, z - 0.004) for x, y, z in p.edge[:8:2] + p.edge[8:-1]]
        for s in (-1, 1):
            railing(p, [(s * x, y, z) for x, y, z in rail], 0.08, 0.64)
        x, y, z = rail[0]
        railing(p, [(-x, y - 0.012, z), (x, y - 0.012, z)], 0.08)
    elif level == 1:
        for s in (-1, 1):
            launch(p, s * 0.18, 0.13, d, 0.44, 0.13)
            p.bar((s * 0.40, 4.98, d + 0.05), (s * 0.47, 6.02, d + 0.08), 0.11, "lattice", 0.08)
        h = d + rise(p, -5.40)
        p.bar((0.435, 5.20, d + 0.17), (0.435, 5.78, d + 0.17), 0.06, "navy", 0.16, caps=True)  # scout and its float
        for y, half, wide in ((5.52, 0.40, 0.14), (5.24, 0.13, 0.08)):
            blade(p, [(0.435 - half, y, d + 0.24), (0.435 + half, y, d + 0.24), (0.435 + half, y + wide, d + 0.24), (0.435 - half, y + wide, d + 0.24)], "navy")
        block(p, -5.40, -5.22, 0.56, h - 0.03, h + 0.07, side="house_plain", top="steel")
        p.box(-0.17, 5.02, 0.17, 5.86, d, d + 0.045, "steel", "dark")
        h = d + rise(p, 6.36)
        p.bar((0, 6.36, h - 0.01), (0, 6.36, h + 0.42), 0.07, "steel")
        p.bar((0, 6.34, h + 0.12), (-0.24, 5.50, h + 0.34), 0.07, "lattice")
    return p, {"gun_fore": (0, -4.15, d + 0.03), "gun_fore_high": (0, -3.20, d + 0.29), "gun_aft": (0, 3.10, d + 0.03, 180)}


def slim_funnel(p, level, y, w, long, z0, z1, rake):
    """Narrow oval funnel under a cap that slopes down aft. Adds one place to p.smoke."""
    p.smoke = getattr(p, "smoke", []) + [(0, y + rake, z1 + 0.03)]
    n = (12, 8, 6)[level]
    turns = [2 * math.pi * (k + 0.5) / n for k in range(n)]

    def ring(f, size, slope=0.0):
        return [(w / 2 * size * math.cos(a), y + rake * f + long / 2 * size * math.sin(a), z0 + (z1 - z0) * f - slope * math.sin(a)) for a in turns]
    cap = ring(0.97, 1.10, 0.03)
    if level == 2:
        loft(p, ring(0, 1), cap, "funnel")
        return p.face(cap, [p.sheet.uv("dark", 0.01 * k, 0.5) for k in range(n)])
    loft(p, ring(0, 1), ring(0.80, 0.94), "funnel", (1, 0.24))
    loft(p, ring(0.80, 0.94), ring(0.83, 1.10), "dark")
    loft(p, ring(0.83, 1.10), cap, "funnel", (0.21, 0.0))
    inside, floor = ring(0.97, 0.94, 0.03), ring(0.92, 0.92, 0.03)
    loft(p, cap, inside, "steel")
    loft(p, inside, floor, "dark")
    p.face(floor, [p.sheet.uv("dark", 0.01 * k, 0.5) for k in range(n)])
    if level:
        return
    loft(p, ring(0.42, 0.97), ring(0.43, 1.03), "dark")  # hoop
    loft(p, ring(0.43, 1.03), ring(0.45, 0.965), "steel")
    for k in (-1, 0, 1):  # grating
        u, v = w * 0.46 * math.sqrt(1 - (k * 0.5) ** 2), y + rake * 0.97 + k * long * 0.25
        h = z0 + (z1 - z0) * 0.965 - 0.03 * k * 0.5
        p.bar((-u, v, h), (u, v, h), 0.016, "steel")
    for x, v, up in ((0, -0.53, 0.07), (0, 0.53, -0.02)):  # steam pipes on the centre line
        p.bar((x, y + v * long, z0), (x, y + v * long * 1.04 + rake, z1 + up), 0.036, "steel", caps=True)
    p.bar((0, y - 0.60 * long + rake * 0.62, z0 + (z1 - z0) * 0.66), (0, y - 0.44 * long + rake * 0.62, z0 + (z1 - z0) * 0.66), 0.10, "dark", 0.05, caps=True)  # siren


def searchlight(p, x, y, z, s):
    """Drum light looking over the side."""
    p.bar((x, y, z), (x, y, z + 0.05), 0.028, "steel")
    drum = [[(x + s * u, y + 0.052 * math.cos(k * math.pi / 3), z + 0.09 + 0.052 * math.sin(k * math.pi / 3)) for k in range(6)][::s] for u in (-0.05, 0.05)]
    loft(p, *drum, "steel")
    p.face(drum[1], [p.sheet.uv("lamp", 0.01 * k, 0.5) for k in range(6)])
    p.face(drum[0][::-1], [p.sheet.uv("steel", 0.01 * k, 0.5) for k in range(6)])


def gear(p, d, l1, l2):
    """Boats between the islands, floats, ladders, lockers and light guns."""
    for s in (-1, 1):
        launch(p, s * 0.15, 0.13, d + 0.03, 0.46, 0.14)
        for y in (0.0, 0.26):  # chocks
            p.box(s * 0.15 - 0.05, y - 0.02, s * 0.15 + 0.05, y + 0.02, d - 0.005, d + 0.05, "dark")
        davits(p, s * 0.565, 0.13, d, s, 0.46, 0.25)
        for x, y, z, count in ((0.343, -1.12, d + 0.05, 1), (0.243, -1.40, l1 + 0.05, 3), (0.233, 1.60, l1 + 0.05, 2), (0.343, 1.18, d + 0.05, 1)):
            rafts_on(p, s * x, y, z, s, count)
        for a, b in (((0.30, 0.30, d), (0.30, 0.45, l1)), ((0.30, -0.04, d), (0.30, -0.19, l1)), ((0.16, -0.76, l1 + 0.12), (0.16, -0.94, l2)), ((0.37, 2.60, d), (0.29, 2.50, l1))):
            ladder(p, (s * a[0], *a[1:]), (s * b[0], *b[1:]), 0.06)
        for x, y, turn in ((0.56, -2.40, 70), (0.57, 1.08, 90), (0.50, 4.02, 100), (0.50, 4.20, 100)):
            light_gun(p, s * x, y, d + rise(p, y) - 0.002, turn * s)
        for x, y, w, l, h in ((0.39, -0.98, 0.05, 0.08, 0.09), (0.39, 1.02, 0.05, 0.07, 0.09), (0.39, 2.32, 0.05, 0.10, 0.09), (0.46, 4.80, 0.05, 0.08, 0.07)):  # ready-use lockers
            p.box(s * x - w, y - l, s * x + w, y + l, d - 0.005, d + h, "house_plain", "steel")
        ventilator(p, s * 0.27, 1.20, l1)


def forecastle(p, d):
    """Ground tackle, breakwater, hatches and mooring gear forward."""
    def deck(y):
        return d + rise(p, y)
    y = -5.86
    for s in (-1, 1):
        low = deck(y)
        p.cylinder(s * 0.10, y, low - 0.01, low + 0.025, 0.06, 0.06, 8, "steel", 0.2, cap="steel")  # windlass drums
        p.cylinder(s * 0.10, y, low + 0.025, low + 0.085, 0.032, 0.045, 8, "dark", 0.2, cap="steel")
        points = [(s * x, v, deck(v) + 0.011) for x, v in ((0.095, -5.64), (0.055, -5.88), (0.075, -6.26))]
        for a, b in zip(points, points[1:]):
            p.bar(a, b, 0.034, "mast", 0.020)
        for (x, v, h), r in ((points[0], 0.036), (points[-1], 0.036)):  # chain pipe and hawse
            p.cylinder(x, v, h - 0.02, h + 0.014, r, r * 0.8, 6, "dark", 0.1, cap="dark")
        flip = np.array((s, 1, 1))
        a, b = (np.add(side_spot(p, *at), (out, 0, 0)) * flip for *at, out in ((0.938, 0.84, 0.012), (0.932, 0.60, 0.018)))
        p.bar(a, b, 0.030, "dark", caps=True)
        for w in (-1, 1):
            p.bar(b, np.add(side_spot(p, 0.932 + w * 0.007, 0.73), (0.022, 0, 0)) * flip, 0.034, "dark", width_b=0.016, caps=True)
        y1, y2 = -5.42, -5.22  # breakwater
        wall = [(0, y1, deck(y1) - 0.01), (s * 0.30, y2, deck(y2) - 0.01), (s * 0.30, y2 - 0.025, deck(y2) + 0.08), (0, y1 - 0.03, deck(y1) + 0.10)]
        for off, strip in ((0, "house_plain"), (0.014, "steel")):
            q = [(x, v + off, h) for x, v, h in wall]
            p.panel(q if (s > 0) == (off == 0) else [q[1], q[0], q[3], q[2]], strip)
        p.panel([(x, v + o, h) for (x, v, h), o in ((wall[3], 0), (wall[2], 0), (wall[2], 0.014), (wall[3], 0.014))][::s], "steel")
        v = y1 + (y2 - y1) * 0.5
        p.bar((s * 0.15, v + 0.11, deck(v) - 0.01), (s * 0.15, v, deck(v) + 0.075), 0.016, "steel")
        for x, v in ((0.19, -5.66), (0.56, -2.84)):
            bollards(p, s * x, v, deck(v))
        ventilator(p, s * 0.48, -3.58, deck(-3.58))
        p.box(s * 0.35 - 0.05, -4.44, s * 0.35 + 0.05, -4.28, deck(-4.3) - 0.01, deck(-4.3) + 0.035, "steel", "house_plain")
    p.box(-0.09, -5.14, 0.09, -4.98, deck(-5.0) - 0.01, deck(-5.0) + 0.04, "steel", "house_plain")
    p.bar((0, -6.70, deck(-6.70) - 0.01), (0, -6.75, deck(-6.70) + 0.30), 0.018, "steel", width_b=0.013)  # jackstaff


def quarterdeck(p, d):
    """Hangar hatch, catapults with a scout, crane and mooring gear aft."""
    def deck(y):
        return d + rise(p, y)
    x, y0, y1 = 0.17, 5.02, 5.86  # open hatch: coaming round a dark well, cover slid forward on its rails
    p.flat(-x, y0, x, y1, d + rise(p, y1) + 0.006, "dark")
    shield(p, [(-x, y0), (x, y0), (x, y1), (-x, y1)], d - 0.005, 0.055 + rise(p, y1), strip="steel", thick=0.026)
    p.box(-0.165, 4.36, 0.165, 5.00, d - 0.005, d + 0.05, "steel", "house_plain")
    for s in (-1, 1):
        p.bar((s * 0.185, 4.34, d + 0.008), (s * 0.185, 5.88, deck(5.88) + 0.008), 0.018, "steel")
        y, h = 5.50, deck(5.50)
        p.cylinder(s * 0.435, y, h - 0.02, h + 0.045, 0.085, 0.075, 8, "steel", 0.2, cap="steel")
        p.bar((s * 0.40, y - 0.52, h + 0.075), (s * 0.47, y + 0.52, h + 0.075), 0.085, "lattice", 0.06, caps=True)
        bollards(p, s * 0.50, 6.26, deck(6.26))
        ventilator(p, s * 0.30, 4.02, d, 0.05)
        v, h = 6.26, deck(6.26)  # hawser reels
        p.bar((s * 0.30 - 0.055, v, h + 0.05), (s * 0.30 + 0.055, v, h + 0.05), 0.065, "raft")
        for u in (-0.06, 0.06):
            p.box(s * 0.30 + u - 0.007, v - 0.045, s * 0.30 + u + 0.007, v + 0.045, h - 0.01, h + 0.09, "steel")
    p.box(-0.10, 3.92, 0.10, 4.12, d - 0.01, d + 0.035, "steel", "house_plain")
    floatplane(p, 0.435, 5.50, deck(5.50) + 0.092, 180 - math.degrees(math.atan2(0.07, 1.04)))
    h, tip = deck(6.36), (-0.24, 5.50)
    p.cylinder(0, 6.36, h - 0.01, h + 0.08, 0.075, 0.065, 8, "steel", 0.2, cap="steel")
    p.bar((0, 6.36, h + 0.08), (0, 6.36, h + 0.44), 0.06, "steel", width_b=0.035, caps=True)
    p.bar((-0.01, 6.33, h + 0.13), (*tip, h + 0.36), 0.07, "lattice", 0.08, width_b=0.03, caps=True)
    wire(p, (0, 6.36, h + 0.43), (*tip, h + 0.375), 0.014)
    wire(p, (0, 6.36, h + 0.43), (tip[0] / 2, 5.93, h + 0.27), 0.013)
    p.bar((*tip, h + 0.35), (*tip, h + 0.20), 0.013, "dark")
    p.box(tip[0] - 0.018, tip[1] - 0.018, tip[0] + 0.018, tip[1] + 0.018, h + 0.15, h + 0.20, "crane")
    p.box(0.07, 6.31, 0.15, 6.41, h - 0.01, h + 0.10, "house_plain", "steel")


def side_spot(p, s, share):
    """Point on the port bow at share of the height."""
    at, edge = [q[0] for q in SLIM], np.array(p.edge)
    x, y, z = (np.interp(s, at, edge[:, i]) for i in range(3))
    water = np.interp(s, at, [q[2] for q in SLIM]) * WIDE / 2
    lean, flare = (np.interp(share, [r[0] for r in ROWS], [r[i] for r in ROWS]) for i in (2, 3))
    return water + (x - water) * flare, y + UNDER[1] * s * (1 - lean), 0.07 + (z - 0.07) * share
