"""The model battleship, built by tools/3d/warships.py, which also paints its texture."""
from fittings import *


def build(sheet, level):
    """Fast battleship of the 1940s: three triple turrets, tower foremast, two funnels."""
    p = docks.Part(sheet)
    near = level == 0
    n = (6, 5, 3)[level]
    d = shaped_hull(p, level, 8.40, -8.62, 2.30, 0.78, 0.42, SPARSE[level], wood=(-6.86, 9))
    l1, l2, l3, l4 = d + 0.28, d + 0.52, d + 0.76, d + 0.98
    lip = 0.04 if level < 2 else 0

    # Superstructure
    p.cylinder(0, -3.55, d, d + 0.36, 0.42, 0.42, (20, 10, 6)[level], "house_plain", 0.8, cap="deck")
    first = storey(p, rounded(-2.62, 2.78, 1.46, 0.42, 0.26, n), d, l1, lip=lip)
    second = storey(p, rounded(-2.32, 2.45, 0.92, 0.34, 0.22, n), l1, l2, lip=lip)
    third = storey(p, rounded(-2.20, -1.02, 0.80, 0.34, 0.10, n), l2, l3, lip=lip)
    fourth = storey(p, rounded(-2.06, -1.10, 0.66, 0.30, 0.08, n), l3, l4, "bridge", lip, dense=1.4)
    storey(p, rounded(-1.90, -1.28, 0.46, 0.18, 0.10, n), l4, d + 1.42, lip=lip / 2, lean=0.025)
    top = storey(p, rounded(-1.93, -1.30, 0.50, 0.20, 0.10, n), d + 1.42, d + 1.58, "bridge", lip, dense=1.4)
    aft = storey(p, rounded(1.80, 2.36, 0.52, 0.12, 0.18, n), l2, d + 0.92, lip=lip, lean=0.02)
    big_director(p, level, 0, -1.62, d + 1.58, 1.15)
    big_director(p, level, 0, 2.08, d + 0.92, 1.0)
    if level < 2:
        storey(p, rounded(0.14, 0.60, 0.40, 0, 0, n), l2, d + 0.78, lip=0.02)
        for s in (-1, 1):  # bridge wings
            wing = [(s * 0.40, -1.92), (s * 0.80, -1.86), (s * 0.86, -1.72), (s * 0.80, -1.56), (s * 0.40, -1.50)][::s]
            slab(p, wing, l3 - 0.027, l3 - 0.005, "deck", "steel")
            if near:
                shield(p, wing, l3 - 0.005, 0.085, (4,))
                p.bar((s * 0.46, -1.71, l2 + 0.03), (s * 0.74, -1.71, l3 - 0.02), 0.03, "steel")
                p.cylinder(s * 0.76, -1.71, l3 - 0.005, l3 + 0.07, 0.014, 0.014, 5, "steel", 0.1)  # pelorus and signal lamp
                p.bar((s * 0.76, -1.735, l3 + 0.085), (s * 0.76, -1.685, l3 + 0.085), 0.04, "lamp", caps=True)
    if near:
        p.cylinder(0, -2.10, l3, l4 + 0.10, 0.17, 0.17, 12, "gun", 0.4, cap="steel")  # armoured conning tower
        p.cylinder(0, -2.10, l4 + 0.035, l4 + 0.060, 0.174, 0.174, 12, "dark", 0.2)
        p.bar((0, -2.10, l4 + 0.09), (0, -2.10, l4 + 0.20), 0.03, "steel")
        for ring, z in ((third, l3), (fourth, l4), (top, d + 1.58), (aft, d + 0.92)):
            half = max(q[0] for q in ring)
            shield(p, ring, z, 0.075, [i for i in range(len(ring)) if min(ring[i][1], ring[(i + 1) % len(ring)][1]) > min(q[1] for q in ring) + 0.42 and z != d + 0.92])
        edge = rounded(-1.99, -1.20, 0.72, 0.22, 0.10, 6)  # lookout platform round the tower
        slab(p, edge, d + 1.20, d + 1.222, "deck", "steel")
        shield(p, edge, d + 1.222, 0.07)
        for ring, z in ((first, l1), (second, l2)):
            ring = grow(ring, -0.015)
            railing(p, [(*q, z) for q in ring], 0.075, 0.5, 1, True)
    elif level == 1:
        p.cylinder(0, -2.10, l3, l4 + 0.10, 0.17, 0.17, 8, "gun", 0.4, cap="steel")
    if level < 2:
        aa_director(p, level, 0, 0.37, d + 0.78, 180)

    # Funnels, each on a casing
    for y, long, high in ((-0.38, 0.74, 1.62), (1.08, 0.70, 1.50)):
        if level < 2:
            storey(p, rounded(y - long * 0.62, y + long * 0.62, 0.66, 0.10, 0.10, n), l2, l2 + 0.13, "house_plain", 0.015)
        round_funnel(p, level, y, 0.52, long, l2 + (0.12 if level < 2 else 0), d + high)
        if near:
            z = l2 + 0.52
            for s in (-1, 1):  # searchlights on brackets
                p.box(min(s * 0.22, s * 0.43), y - 0.10, max(s * 0.22, s * 0.43), y + 0.16, z, z + 0.02, "steel", "deck")
                p.panel([(s * 0.43, y - 0.10, z), (s * 0.22, y - 0.10, z), (s * 0.22, y + 0.16, z), (s * 0.43, y + 0.16, z)][::s], "dark")
                p.bar((s * 0.41, y + 0.03, z), (s * 0.24, y + 0.03, z - 0.16), 0.022, "steel")
                p.bar((s * 0.34, y + 0.03, z + 0.02), (s * 0.34, y + 0.03, z + 0.06), 0.03, "steel")
                light = [[(s * u, y + 0.03 + 0.06 * math.cos(k * math.pi / 4), z + 0.105 + 0.06 * math.sin(k * math.pi / 4)) for k in range(8)][::s] for u in (0.29, 0.41)]
                loft(p, *light, "steel")
                p.face(light[1], [p.sheet.uv("lamp", 0.01 * k, 0.5) for k in range(8)])

    # Masts
    p.bar((0, -1.16, l4), (0, -1.16, d + 2.22), 0.075, "mast", width_b=0.05)
    p.bar((0, 1.60, l2), (0, 1.60, d + 2.10), 0.065, "mast", width_b=0.035)
    if level < 2:
        for s in (-1, 1):
            p.bar((s * 0.20, -1.06, l3), (0, -1.16, d + 1.75), 0.034, "steel")
            p.bar((s * 0.17, 1.92, d + 0.92), (0, 1.60, d + 1.62), 0.030, "steel")
        slab(p, rounded(-1.30, -1.02, 0.28, 0.07, 0.07, n), d + 2.20, d + 2.222, "deck", "steel")
        dish_radar(p, level, 0, -1.17, d + 2.23, 0.20, 25)
        air_search(p, level, 1.60, d + 2.08, 0.36, 0.17, 0, -25)
    if near:
        yard(p, -1.16, d + 1.98, 0.56, back=0.06)
        yard(p, -1.16, d + 1.78, 0.38, back=0.04)
        yard(p, 1.60, d + 1.86, 0.40)
        yard(p, 1.60, d + 1.70, 0.24)
        p.bar((0, -1.03, d + 2.20), (0, -1.03, d + 2.65), 0.026, "steel", width_b=0.014)  # topmast behind the dish
        slab(p, rounded(1.48, 1.78, 0.30, 0.05, 0.05, 4), d + 1.52, d + 1.54, "deck", "steel")
        p.cylinder(0, 1.71, d + 1.54, d + 1.62, 0.045, 0.035, 6, "white", 0.1, cap="white")
        p.bar((-0.10, -1.29, d + 1.70), (0.10, -1.29, d + 1.70), 0.05, "radar", 0.08, caps=True)  # surface search
        p.bar((0, -1.29, d + 1.70), (0, -1.16, d + 1.70), 0.03, "steel")
        for a, b in [((s * 0.36, -1.12, d + 1.78), (s * 0.44, 1.60, d + 1.86)) for s in (-1, 1)] + \
                    [((0, -1.03, d + 2.60), (0, 1.60, d + 2.08)), ((0, 1.60, d + 2.02), (0, 2.30, d + 1.0))] + \
                    [((s * u, -1.11, d + 1.98), (s * v, -1.12, l3 + 0.02)) for s in (-1, 1) for u, v in ((0.52, 0.42), (0.40, 0.36))] + \
                    [((s * 0.02, 1.60, d + 1.95), (s * 0.44, 2.30, l2)) for s in (-1, 1)]:
            wire(p, a, b, 0.012, "dark")

    # Guns
    for s in (-1, 1):
        for y in (-1.62, -0.10, 1.42):
            twin_mount(p, level, s * 0.90, y, d, 90 * s)
        for y in (-0.86, 0.66):
            twin_mount(p, level, s * 0.655, y, l1, 90 * s)
        if level < 2:
            tubs = [(0.70, -1.32, l2, 0.17, 0.245, 90), (0.70, -0.10, l2, 0.17, 0.245, 90), (0.70, 1.42, l2, 0.17, 0.245, 90), (0.50, 2.66, l1, 0.17, 0.20, 150),
                    (0.95, -0.86, d, 0.155, 0, 90), (0.95, 0.66, d, 0.155, 0, 90),
                    (0.30, -6.50, d + rise(p, -6.50), 0.16, 0, 20), (0.42, 5.95, d, 0.17, 0, 150)]
            for x, y, z, r, drop, turn in tubs:
                tub(p, level, s * x, y, z - (0.01 if not drop else 0), r, drop)
                quad_gun(p, level, s * x, y, z + 0.002, turn * s)
    if near:
        for s in (-1, 1):
            aa_director(p, level, s * 0.60, 2.20, l1, 90 * s, 0.8)
            fence = [(s * 1.09, 2.86), (s * 1.09, 3.42), (s * 0.78, 3.42), (s * 0.78, 2.86)][::s]  # 20 mm battery behind a low shield
            shield(p, fence, d - 0.005, 0.07, (2,) if s > 0 else (0,))
            for x, y, z, turn in ((0.95, 2.98, d, 90), (0.95, 3.14, d, 90), (0.95, 3.30, d, 90), (0.86, -2.22, d, 85), (0.70, 5.60, d, 100)):
                light_gun(p, s * x, y, z, turn * s)

            # Boats, floats, ladders
            davits(p, s * 1.02, 2.28, d, s, 0.56)
            launch(p, s * 0.32, 0.37, l2 + 0.02, 0.46, 0.13)
            p.box(s * 0.32 - 0.04, 0.24, s * 0.32 + 0.04, 0.50, l2, l2 + 0.035, "dark")  # chocks
            rafts_on(p, s * 0.46, -0.50, l1 + 0.05, s, 2)
            rafts_on(p, s * 0.46, 0.90, l1 + 0.05, s, 2)
            rafts_on(p, s * 0.73, 1.72, d + 0.06, s, 2)
            for a, b in (((0.79, -2.05, d), (0.79, -1.84, l1)), ((0.79, 0.96, d), (0.79, 1.12, l1)), ((0.54, -1.92, l1), (0.54, -1.74, l2)), ((0.54, 1.70, l1), (0.54, 1.88, l2)),
                         ((0.38, -0.88, l2), (0.38, -1.06, l3)), ((0.30, -0.92, l3), (0.24, -1.06, l4)), ((0.41, 2.02, l2), (0.30, 2.14, d + 0.92))):
                ladder(p, (s * a[0], *a[1:]), (s * b[0], *b[1:]))

    # Forecastle and quarterdeck
    if near:
        y, z = -7.35, 0.10
        for s in (-1, 1):
            low = d + rise(p, y)
            p.cylinder(s * 0.13, y, low - 0.01, low + 0.03, 0.075, 0.075, 8, "steel", 0.2, cap="steel")  # capstans
            p.cylinder(s * 0.13, y, low + 0.03, low + z, 0.040, 0.055, 8, "dark", 0.2, cap="steel")
            points = [(s * x, v, d + rise(p, v) + 0.012) for x, v in ((0.125, -7.08), (0.075, -7.36), (0.10, -7.86))]
            for a, b in zip(points, points[1:]):
                p.bar(a, b, 0.040, "mast", 0.022)
            x, v, h = points[-1]
            p.cylinder(x, v, h - 0.02, h + 0.014, 0.045, 0.038, 8, "dark", 0.1, cap="dark")
            p.cylinder(s * 0.125, -7.06, d + rise(p, -7.06) - 0.01, d + rise(p, -7.06) + 0.04, 0.045, 0.03, 6, "steel", 0.1, cap="dark")
            a, b = np.array(anchor_spot(p, 0.945, 0.86)), np.array(anchor_spot(p, 0.938, 0.62))  # anchor in its hawse
            a[0], b[0] = a[0] + 0.016, b[0] + 0.020
            flip = np.array((s, 1, 1))
            p.bar(a * flip, b * flip, 0.034, "dark", caps=True)
            for w in (-1, 1):
                tip = np.array(anchor_spot(p, 0.938 + w * 0.0065, 0.76)) + (0.026, 0, 0)
                p.bar(b * flip, tip * flip, 0.040, "dark", width_b=0.018, caps=True)
            y1, y2 = -6.98, -6.76  # breakwater
            za, zb = d + rise(p, y1) - 0.01, d + rise(p, y2) - 0.01
            wall = [(0, y1, za), (s * 0.44, y2, zb), (s * 0.44, y2 - 0.03, zb + 0.11), (0, y1 - 0.04, za + 0.13)]
            for off, strip in ((0, "house_plain"), (0.014, "steel")):
                q = [(x, y + off, h) for x, y, h in wall]
                p.panel(q if (s > 0) == (off == 0) else [q[1], q[0], q[3], q[2]], strip)
            p.panel([(x, y + o, h) for (x, y, h), o in ((wall[3], 0), (wall[2], 0), (wall[2], 0.014), (wall[3], 0.014))][::s], "steel")
            for x in (0.12, 0.30):
                v = y1 + (y2 - y1) * x / 0.44
                h = d + rise(p, v)
                p.bar((s * x, v + 0.13, h - 0.01), (s * x, v - 0.01, h + 0.10), 0.018, "steel")
        h = d + rise(p, -8.44)
        p.bar((0, -8.44, h - 0.01), (0, -8.50, h + 0.34), 0.020, "steel", width_b=0.013)  # jackstaff
        for s in (-1, 1):
            for x, y in ((0.27, -7.40), (0.80, -4.60), (0.98, 3.75), (0.70, 7.20)):
                bollards(p, s * x, y, d + rise(p, y))
            for x, y in ((0.45, -6.10), (0.92, -2.62), (0.40, 5.45), (0.62, 6.70)):
                ventilator(p, s * x, y, d + rise(p, y))
            for x, y, w, l in ((0.26, 5.55, 0.10, 0.13), (0.20, 6.72, 0.09, 0.12), (0.62, -5.05, 0.07, 0.10), (0.88, -3.55, 0.08, 0.12)):  # hatches
                h = d + rise(p, y)
                p.box(s * x - w, y - l, s * x + w, y + l, h - 0.01, h + 0.035, "steel", "house_plain")
            for x, y in ((0.55, 5.00),):  # hawser reels
                h = d + rise(p, y)
                p.bar((s * x - 0.07, y, h + 0.055), (s * x + 0.07, y, h + 0.055), 0.075, "raft")
                for u in (-0.075, 0.075):
                    p.box(s * x + u - 0.008, y - 0.055, s * x + u + 0.008, y + 0.055, h - 0.01, h + 0.11, "steel")
        # Catapults, scout and crane
        for s in (-1, 1):
            y, h = 7.05, d + rise(p, 7.05)
            p.cylinder(s * 0.50, y, h - 0.02, h + 0.05, 0.10, 0.09, 8, "steel", 0.2, cap="steel")
            a, b = (s * 0.42, y - 0.52, h + 0.085), (s * 0.58, y + 0.52, h + 0.085)
            p.bar(a, b, 0.10, "lattice", 0.07, caps=True)
        turn = -math.degrees(math.atan2(0.16, 1.04))
        floatplane(p, 0.52, 7.17, d + rise(p, 7.05) + 0.12, 180 + turn)
        h = d + rise(p, 7.96)
        p.cylinder(0, 7.96, h - 0.01, h + 0.10, 0.095, 0.085, 8, "steel", 0.2, cap="steel")
        p.bar((0, 7.96, h + 0.10), (0, 7.96, h + 0.50), 0.075, "steel", width_b=0.04, caps=True)
        p.bar((0, 7.92, h + 0.16), (0, 6.98, h + 0.38), 0.085, "lattice", 0.10, width_b=0.035, caps=True)
        wire(p, (0, 7.96, h + 0.49), (0, 7.00, h + 0.40), 0.016)
        wire(p, (0, 7.96, h + 0.49), (0, 7.46, h + 0.30), 0.014)
        p.bar((0, 6.99, h + 0.36), (0, 6.99, h + 0.20), 0.013, "dark")
        p.box(-0.02, 6.97, 0.02, 7.01, h + 0.15, h + 0.20, "crane")
        p.box(-0.055, 8.0, 0.055, 8.10, h + 0.09, h + 0.19, "house_plain", "steel")
        rail = [(x - 0.014, y, z) for x, y, z in p.edge[:-1]]
        for s in (-1, 1):
            railing(p, [(s * x, y, z - 0.004) for x, y, z in rail], 0.085, 0.48)
        railing(p, [(-rail[0][0], rail[0][1] - 0.014, rail[0][2]), (rail[0][0], rail[0][1] - 0.014, rail[0][2])], 0.085)
    elif level == 1:
        for s in (-1, 1):
            launch(p, s * 1.00, 2.28, d, 0.56, 0.14)
            launch(p, s * 0.32, 0.37, l2, 0.46, 0.13)
        h = d + rise(p, -6.86)
        block(p, -6.98, -6.76, 0.80, h - 0.03, h + 0.09, side="house_plain", top="steel")
        h = d + rise(p, 7.96)
        p.bar((0, 7.96, h), (0, 7.96, h + 0.50), 0.08, "steel")
        p.bar((0, 7.92, h + 0.16), (0, 6.98, h + 0.38), 0.08, "lattice")
        for s in (-1, 1):
            p.bar((s * 0.42, 6.53, d + 0.05), (s * 0.58, 7.57, d + 0.09), 0.12, "lattice", 0.09)
    return p, {"gun_fore": (0, -4.95, d + 0.03), "gun_fore_high": (0, -3.55, d + 0.37), "gun_aft": (0, 4.05, d + 0.03, 180)}


def anchor_spot(p, s, share):
    """Point on the port bow at share of the height, for p.edge made of LINES."""
    edge = np.array(p.edge)
    at = [np.interp(s, [q[0] for q in LINES], edge[:, i]) for i in range(3)]
    water = np.interp(s, [q[0] for q in LINES], [q[2] for q in LINES]) * 1.15
    flare = np.interp(share, [r[0] for r in ROWS], [r[3] for r in ROWS])
    lean = np.interp(share, [r[0] for r in ROWS], [r[2] for r in ROWS])
    return (water + (at[0] - water) * flare, at[1] + 0.42 * s * (1 - lean), 0.07 + (at[2] - 0.07) * share)
