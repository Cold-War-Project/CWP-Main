"""The model destroyer_gun, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *

STERN, STEM, WIDE, DECK, UNDER = 4.70, -4.92, 0.94, 0.44, (0.05, 0.36)


def build(sheet, level):
    """War-built, about 1945: flush deck, stepped bridge, two narrow funnels, ten torpedo tubes, depth charges aft."""
    p = docks.Part(sheet)
    near = level == 0
    n = (4, 4, 3)[level]
    d = shaped_hull(p, level, STERN, STEM, WIDE, DECK, 0.28, SLIMMER[level], UNDER, (9, 9))
    true_deck(p, 0.98)
    mid, l1, l2, l3 = d + 0.16, d + 0.20, d + 0.40, d + 0.57
    lip = 0.03 if level < 2 else 0

    def on_deck(y):
        return d + p.rise(y)

    # Deckhouses
    storey(p, rounded(-2.34, -0.64, 0.56, 0.20, 0.05, n), d, l1, lip=lip)
    second = storey(p, rounded(-1.74, -1.04, 0.44, 0.16, 0.05, n), l1, l2, lip=lip)
    top = storey(p, rounded(-1.67, -1.14, 0.39, 0.16, 0.05, n), l2, l3, "bridge", lip, dense=1.3)
    storey(p, rounded(-0.70, 1.44, 0.40, 0, 0.05, n), d, mid, lip=lip * 0.7)
    storey(p, rounded(1.52, 2.62, 0.50, 0.06, 0.10, n), d, l1, lip=lip)
    big_director(p, level, 0, -1.27, l3, 0.72)
    if level < 2:
        for y, r in ((-3.02, 0.18), (3.15, 0.17)):
            p.cylinder(0, y, on_deck(y) - 0.02, on_deck(y) + 0.036, r, r, (12, 8)[level], "steel", 0.4, cap="deck")
        for s in (-1, 1):  # open bridge wings
            wing = [(s * 0.18, -1.64), (s * 0.36, -1.62), (s * 0.43, -1.54), (s * 0.43, -1.36), (s * 0.36, -1.26), (s * 0.18, -1.26)][::s]
            slab(p, wing, l2 - 0.036, l2 - 0.012, "deck", "steel")
            shield(p, wing, l2 - 0.012, 0.085, (5, 4) if s > 0 else (5, 0))
    if near:
        for ring, z, far in ((top, l3, 0.34), (second, l2, 0.10)):
            front = min(q[1] for q in ring)
            shield(p, ring, z, 0.07, [i for i in range(len(ring)) if min(ring[i][1], ring[(i + 1) % len(ring)][1]) > front + far])
        p.cylinder(0, -1.56, l3, l3 + 0.075, 0.018, 0.024, 6, "steel", 0.1, cap="glass")  # compass
        for s in (-1, 1):
            p.bar((s * 0.24, -1.45, l1 + 0.09), (s * 0.40, -1.45, l2 - 0.03), 0.024, "steel")
            p.cylinder(s * 0.375, -1.44, l2 - 0.012, l2 + 0.07, 0.014, 0.014, 5, "steel", 0.1)  # signal lamp
            p.bar((s * 0.375, -1.475, l2 + 0.09), (s * 0.375, -1.415, l2 + 0.09), 0.045, "lamp", caps=True)
            p.box(s * 0.215 - 0.045, -1.135, s * 0.215 + 0.045, -1.075, l2 - 0.005, l2 + 0.07, "net", "raft")  # flag lockers
            float_ring(p, s * 0.222, -1.20, l1 + 0.085, s)

    # Funnels
    for y, high in ((-0.40, 0.80), (0.64, 0.76)):
        stack(p, level, y, 0.21, 0.36, mid - 0.01, d + high, 0.05)
    if near:
        for s in (-1, 1):  # searchlights on the after funnel
            z = d + 0.50
            p.box(min(s * 0.09, s * 0.23), 0.60, max(s * 0.09, s * 0.23), 0.73, z - 0.014, z, "steel", "deck")
            p.panel([(s * 0.23, 0.60, z - 0.014), (s * 0.09, 0.60, z - 0.014), (s * 0.09, 0.73, z - 0.014), (s * 0.23, 0.73, z - 0.014)][::s], "dark")
            p.bar((s * 0.175, 0.665, z), (s * 0.175, 0.665, z + 0.03), 0.024, "steel")
            drum(p, (s * 0.135, 0.665, z + 0.068), (s * 0.215, 0.665, z + 0.068), 0.044, "steel", "lamp", 7)

    # Masts
    p.bar((0, -0.86, l1), (0, -0.86, d + 1.25), 0.052, "mast", width_b=0.028)
    if level < 2:
        for s in (-1, 1):
            p.bar((s * 0.15, -0.68, l1), (0, -0.86, d + 0.94), 0.028, "steel")
        air_search(p, level, -0.86, d + 1.22, 0.30, 0.13, 0, 20)
    if near:
        yard(p, -0.86, d + 1.10, 0.32, back=0.03)
        yard(p, -0.86, d + 0.93, 0.20, back=0.02)
        slab(p, rounded(-0.99, -0.83, 0.13, 0.03, 0.03, 3), d + 1.00, d + 1.014, "steel", "steel")
        p.bar((0, -0.95, d + 1.01), (0, -0.95, d + 1.05), 0.028, "dark")  # surface search radar
        p.bar((-0.075, -0.95, d + 1.065), (0.075, -0.95, d + 1.065), 0.036, "radar", 0.045, caps=True)
        p.bar((0, 1.94, l1), (0, 1.94, d + 0.82), 0.032, "steel", width_b=0.018)
        yard(p, 1.94, d + 0.72, 0.13)
        for s in (-1, 1):
            p.bar((s * 0.24, -0.845, d + 1.10), (s * 0.24, -0.845, d + 1.24), 0.014, "steel")  # whips
            wire(p, (s * 0.29, -0.835, d + 1.10), (s * 0.25, -1.10, l2 + 0.06), 0.012, "dark")
            wire(p, (s * 0.17, -0.845, d + 0.93), (s * 0.12, 1.94, d + 0.72), 0.012, "dark")
        wire(p, (0, -0.86, d + 1.20), (0, 1.94, d + 0.80), 0.012, "dark")
        wire(p, (0, 1.94, d + 0.80), (0, 1.60, l1 + 0.02), 0.012, "dark")

    # Torpedo tubes
    for y, turn in ((0.12, 9), (1.17, -7)):
        torpedoes(p, level, y, mid, turn)

    # Light guns
    if level < 2:
        for x, y, z, r, drop, turn in ((0.30, -0.86, l1, 0.13, 0.15, 25), (-0.30, -0.86, l1, 0.13, 0.15, -25), (0.31, 0.64, d + 0.22, 0.135, 0.22, 155), (-0.31, 0.64, d + 0.22, 0.135, 0.22, -155),
                                       (0, 1.70, l1 + 0.002, 0.15, 0, 180)):
            tub(p, level, x, y, z, r, drop, 0.075)
            pair_gun(p, level, x, y, z + 0.01, turn)
    else:
        for x, y, z in ((0.30, -0.86, l1), (-0.30, -0.86, l1), (0.31, 0.64, d + 0.22), (-0.31, 0.64, d + 0.22), (0, 1.70, l1)):
            p.cylinder(x, y, d + 0.01 * (x == 0), z + 0.09, 0.07, 0.13, 5, "house_plain", 0.3, cap="dark")
    if near:
        for s in (-1, 1):
            for x, y, turn in ((0.37, 1.06, 25), (0.37, 1.32, 155), (0.23, 3.84, 140)):
                light_gun(p, s * x, y, on_deck(y), turn * s)

    # Boats
    for s in (-1, 1):
        if near:
            davits(p, s * 0.35, -0.30, d, s, 0.50, 0.25)
        elif level == 1:
            launch(p, s * 0.40, -0.30, d - 0.005, 0.50, 0.12)

    # Depth charges
    if level < 2:
        for s in (-1, 1):
            if near:
                for k in range(5):
                    y = 4.14 + 0.095 * k
                    drum(p, (s * 0.145, y, on_deck(y) + 0.062), (s * 0.235, y, on_deck(y) + 0.062), 0.040, "steel")
                a, b = on_deck(4.08), on_deck(4.66)
                for x in (0.13, 0.25):
                    for up in (0.02, 0.115):
                        p.bar((s * x, 4.08, a + up), (s * x, 4.66, b + up - 0.01), 0.016, "steel")
                    for y in (4.09, 4.63):
                        p.bar((s * x, y, on_deck(y) - 0.01), (s * x, y, on_deck(y) + 0.115), 0.016, "steel")
                for y in (1.74, 2.10, 2.46):  # throwers, each with a spare charge
                    p.box(s * 0.385 - 0.024, y - 0.024, s * 0.385 + 0.024, y + 0.024, d - 0.005, d + 0.03, "dark")
                    p.bar((s * 0.385, y, d + 0.02), (s * 0.405, y, d + 0.075), 0.026, "steel")
                    drum(p, (s * 0.408, y - 0.042, d + 0.098), (s * 0.408, y + 0.042, d + 0.098), 0.032, "steel")
                    drum(p, (s * 0.325, y + 0.055, d + 0.032), (s * 0.325, y + 0.135, d + 0.032), 0.032, "steel")
            else:
                for x, y in ((0.282, -1.90), (0.282, -1.66), (0.252, 1.78), (0.252, 2.08)):  # floats
                    rafts_on(p, s * x, y, d + 0.02, s, 1)
                for y in (1.74, 2.10, 2.46):
                    p.box(s * 0.39 - 0.03, y - 0.05, s * 0.39 + 0.03, y + 0.05, d - 0.005, d + 0.11, "dark")
                p.box(s * 0.19 - 0.06, 4.08, s * 0.19 + 0.06, 4.64, on_deck(4.08) - 0.01, on_deck(4.64) + 0.08, "dark", "steel")

    if near:
        gear(p, on_deck, l1, l2, l3, mid)
    elif level == 1:
        h = on_deck(-3.55)
        block(p, -3.62, -3.52, 0.40, h - 0.03, h + 0.07, side="house_plain", top="steel")
    return p, {"gun_fore": (0, -3.02, d + 0.04), "gun_fore_high": (0, -2.05, l1), "gun_aft_high": (0, 2.32, l1, 180), "gun_aft": (0, 3.15, d + 0.04, 180)}


def gear(p, on_deck, l1, l2, l3, mid):
    """What lies on deck and hangs on the walls and the hull."""
    d = on_deck(0)
    for s in (-1, 1):
        flip = np.array((s, 1, 1))
        # Anchor, chain, windlass
        a, b = np.array(on_hull(p, -4.32, 0.84)) + (0.008, 0, 0), np.array(on_hull(p, -4.32, 0.60)) + (0.014, 0, 0)
        p.bar(a * flip, b * flip, 0.026, "dark", caps=True)
        for w in (-1, 1):
            tip = np.array(on_hull(p, -4.32 + w * 0.07, 0.71)) + (0.016, 0, 0)
            p.bar(b * flip, tip * flip, 0.030, "dark", width_b=0.014, caps=True)
        points = [(s * x, y, on_deck(y) + 0.008) for x, y in ((0.065, -4.00), (0.05, -4.16), (0.075, -4.36))]
        for a, b in zip(points, points[1:]):
            p.bar(a, b, 0.028, "mast", 0.016)
        y = -4.05
        p.cylinder(s * 0.085, y, on_deck(y) - 0.01, on_deck(y) + 0.02, 0.050, 0.050, 8, "steel", 0.2, cap="steel")
        p.cylinder(s * 0.085, y, on_deck(y) + 0.02, on_deck(y) + 0.075, 0.026, 0.036, 8, "dark", 0.2, cap="steel")
        # Breakwater
        a, b = on_deck(-3.68) - 0.01, on_deck(-3.54) - 0.01
        thin(p, [(0, -3.68, a), (s * 0.22, -3.54, b), (s * 0.22, -3.565, b + 0.09), (0, -3.715, a + 0.10)], "house_plain")
        for x, y in ((0.07, -3.64), (0.18, -3.58)):
            p.bar((s * x, y + 0.09, on_deck(y + 0.09) - 0.005), (s * x, y - 0.012, on_deck(y) + 0.07), 0.014, "steel")
        # Guard over the propeller, held off the hull by struts
        path = []
        for y, out in ((3.68, 0.0), (3.87, 0.070), (4.15, 0.095), (4.37, 0.080), (4.50, 0.0)):
            x = on_hull(p, y, 0.34)[0]
            path.append((s * (x + out), y, 0.20))
            if out:
                p.bar((s * (x - 0.01), y, 0.20), path[-1], 0.018, "steel")
        for a, b in zip(path, path[1:]):
            p.bar(a, b, 0.024, "steel")
        # Deck gear
        for x, y in ((0.122, -3.80), (0.32, -2.62), (0.32, 3.62)):
            bollards(p, s * x, y, on_deck(y))
        for x, y, high in ((0.22, -3.40, 0.05), (0.28, 3.44, 0.06)):
            ventilator(p, s * x, y, on_deck(y), high, 0.034)
        for x, y, z in ((0.16, 0.44, mid), (0.16, 0.86, mid)):
            ventilator(p, s * x, y, z, 0.07, 0.028)
        for x, y, w, l in ((0.044, -3.85, 0.034, 0.05), (0.12, 3.70, 0.06, 0.08), (0.36, -1.98, 0.035, 0.07), (0.355, -0.72, 0.035, 0.07), (0.36, 2.82, 0.04, 0.07)):  # hatches, ammunition lockers
            h = on_deck(y)
            p.box(s * x - w, y - l, s * x + w, y + l, h - 0.012, h + 0.03 + 0.03 * (x > 0.3), "steel", "house_plain")
        for x, y in ((0.12, 3.95),):  # hawser reels
            h = on_deck(y)
            p.bar((s * x - 0.05, y, h + 0.045), (s * x + 0.05, y, h + 0.045), 0.055, "raft")
            for u in (-0.055, 0.055):
                p.box(s * x + u - 0.007, y - 0.04, s * x + u + 0.007, y + 0.04, h - 0.01, h + 0.085, "steel")
        # Floats and net baskets
        for x, y, z in ((0.282, -1.90, d + 0.09), (0.282, -1.66, d + 0.09), (0.252, 1.78, d + 0.09), (0.252, 2.08, d + 0.09)):
            float_ring(p, s * x, y, z, s)
        p.box(s * 0.215 - 0.03, 2.44, s * 0.215 + 0.03, 2.60, l1 - 0.005, l1 + 0.055, "net", "net")
        p.box(s * 0.155 - 0.03, -0.17, s * 0.155 + 0.03, -0.09, mid - 0.005, mid + 0.05, "net", "net")
        for a, b in (((0.33, -1.30, d), (0.33, -1.14, l1)), ((0.265, -1.16, l1), (0.265, -1.00, l2)), ((0.14, -1.00, l2), (0.14, -1.13, l3)), ((0.29, 1.52, d), (0.29, 1.64, l1)), ((0.24, 0.30, d), (0.24, 0.40, mid))):
            p.bar((s * a[0], *a[1:]), (s * b[0], *b[1:]), 0.055, "mast", 0.014)
        railing(p, [(s * (x - 0.012), y, z - 0.004) for x, y, z in p.edge[:6] + p.edge[7:-1]], 0.08, 0.60)
        railing(p, [(s * 0.235, 1.86, l1), (s * 0.235, 2.08, l1)], 0.075, 0.12, 1)
        railing(p, [(s * 0.195, 0.86, mid), (s * 0.195, 1.42, mid)], 0.07, 0.19, 1)
        railing(p, [(s * 0.195, -0.12, mid), (s * 0.195, 0.40, mid)], 0.07, 0.18, 1)
    h = on_deck(-4.76)
    p.bar((0, -4.76, h - 0.01), (0, -4.80, h + 0.26), 0.018, "steel", width_b=0.012)  # jackstaff


def on_hull(p, y, share):
    """Point on the port side at y and share of the height above the boot line."""
    aft, fore, flare = (np.interp(share, [r[0] for r in ROWS], [r[i] for r in ROWS]) for i in (1, 2, 3))
    back, front, long = UNDER[0] * (1 - aft), UNDER[1] * (1 - fore), STERN - STEM
    s = (STERN - back - y) / (long - back - front)
    top, water = (np.interp(s, [q[0] for q in SLIM], [q[i] for q in SLIM]) for i in (1, 2))
    high = DECK + p.rise(STERN - s * long)
    return (WIDE / 2 * (water + (top - water) * flare), y, 0.07 + (high - 0.07) * share)
