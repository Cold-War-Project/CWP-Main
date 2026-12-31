"""The model carrier_fleet, built by tools/3d/warships.py, which also paints its texture."""
from carrier_fittings import *

TOP = 0.98  # flight deck
# Hull: 0 stern to 1 bow, share of the full breadth on deck and on the water; the bow flares wide
FLARED = ((0, 0.46, 0.20), (0.005, 0.60, 0.34), (0.016, 0.71, 0.46), (0.038, 0.80, 0.58), (0.08, 0.88, 0.72), (0.14, 0.94, 0.85), (0.22, 0.98, 0.95),
          (0.32, 1, 0.99), (0.56, 1, 0.99), (0.64, 0.98, 0.92), (0.70, 0.95, 0.80), (0.76, 0.89, 0.64), (0.82, 0.79, 0.45), (0.87, 0.68, 0.29),
          (0.91, 0.565, 0.175), (0.945, 0.435, 0.095), (0.975, 0.27, 0.04), (0.992, 0.13, 0.018), (1, 0.035, 0.012))
STERN, STEM, BEAM = 7.72, -8.15, 1.66
# Flight deck: y, half breadth, height
PLAN = ((-7.44, 0.66, TOP - 0.075), (-7.36, 0.71, TOP - 0.03), (-7.22, 0.77, TOP), (-6.90, 0.85, TOP), (-6.10, 0.95, TOP), (-5.20, 1.02, TOP),
        (6.60, 1.02, TOP), (7.30, 0.97, TOP), (7.66, 0.90, TOP), (7.86, 0.86, TOP - 0.03), (8.00, 0.82, TOP - 0.085))
WELL, LIFT = (-4.22, -3.44), (2.20, 2.96)  # fore lift on its way down, after lift level with the deck
AFT_PARK = [(x + (0.05 if i % 2 else -0.03), 3.42 + 0.62 * i + 0.05 * (k % 2), (7, -6, 5, -8)[(i + k) % 4], i > 2) for i in range(6) for k, x in enumerate((-0.70, -0.24, 0.22, 0.68)) if (i, k) not in ((5, 0), (5, 3), (0, 3), (4, 0))]


def build(sheet, level):
    """Straight-deck fleet carrier of 1945 to 1955: planked flight deck over an open hangar, island to starboard, aircraft ranged aft."""
    p = docks.Part(sheet)
    near, mid = level == 0, level < 2
    lines = (FLARED, tuple(FLARED[i] for i in (0, 1, 3, 4, 6, 8, 10, 12, 13, 14, 15, 16, 18)), tuple(FLARED[i] for i in (0, 2, 4, 6, 8, 11, 13, 15, 18)))[level]
    d = shaped_hull(p, level, STERN, STEM, BEAM, 0.52, 0.16, lines, wood=(9, 9))
    low = TOP - 0.08

    # Hangar under the flight deck
    doors = {1: [(-5.2, -4.5), (-3.2, -2.5), (-2.2, -1.5), (-0.48, 0.52), (1.2, 1.9), (2.4, 3.1), (5.0, 5.5)],
             -1: [(-5.1, -4.4), (-3.9, -3.2), (2.3, 3.0), (3.5, 4.2), (4.7, 5.3)]}
    for s in (1, -1):
        hangar_side(p, level, s, 0.77, -5.70, 6.55, d, low + 0.004, doors[s], open_doors=(0, 3, 5) if s > 0 else (1, 2))
    p.panel([(-0.77, -5.70, d), (0.77, -5.70, d), (0.77, -5.70, low), (-0.77, -5.70, low)], "house")
    p.panel([(0.77, 6.55, d), (-0.77, 6.55, d), (-0.77, 6.55, low), (0.77, 6.55, low)], "house")

    # Flight deck
    planked_deck(p, level, PLAN, [(-0.36, 0.36, *WELL), (-0.36, 0.36, *LIFT)] if mid else [])
    if mid:
        lift_well(p, 0.36, *WELL, TOP, 0.24)
        p.flat(-0.36, LIFT[0], 0.36, LIFT[1], TOP - 0.004, "nonskid")
        slab(p, [(0.62, -0.46), (1.29, -0.46), (1.29, 0.50), (0.62, 0.50)], low + 0.01, TOP + 0.010, "nonskid", "steel")  # lift on the port edge
    else:
        for x0, y0, x1, y1 in ((-0.36, WELL[0], 0.36, WELL[1]), (-0.36, LIFT[0], 0.36, LIFT[1]), (0.55, -0.46, 1.27, 0.50)):
            p.flat(x0, y0, x1, y1, TOP + 0.015, "nonskid")
    ledge(p, -1, -2.24, 2.08, 0.80, 1.17, TOP + 0.010, 0.42, "steel", face=0.09)  # overhang that carries the island
    if near:
        for y in (-0.40, 0.44):  # its guide rails
            p.bar((0.845, y, 0.20), (0.845, y, low + 0.01), 0.05, "steel")
            p.bar((0.86, y, 0.56), (1.24, y, low + 0.012), 0.035, "steel")
        for x0, y0, x1, y1, z in ((-0.36, *(LIFT[0], 0.36, LIFT[1]), TOP), (0.62, -0.46, 1.27, 0.50, TOP + 0.010), (-0.39, WELL[0] - 0.03, 0.39, WELL[1] + 0.03, TOP)):
            for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
                line(p, a, b, z + 0.008, 0.022, "yellow")
        line(p, (0, 7.55), (0, LIFT[1] + 0.1), TOP + 0.008, 0.035, "white", 0.24)
        line(p, (0, LIFT[0] - 0.1), (0, WELL[1] + 0.15), TOP + 0.008, 0.035, "white", 0.24)
        line(p, (0, WELL[0] - 0.12), (0, -7.15), TOP + 0.008, 0.035, "white", 0.24)
        for y in np.arange(3.05, 7.3, 0.36):  # arrester wires
            line(p, (-0.80, y), (0.80, y), TOP + 0.016, 0.014, "dark")
        for s in (-1, 1):
            line(p, (s * 0.42, -4.85), (s * 0.42, -7.20), TOP + 0.009, 0.075, "steel")  # catapults
            line(p, (s * 0.42, -4.87), (s * 0.42, -7.18), TOP + 0.018, 0.018, "dark")
        for y in (1.94, 2.20):
            barrier(p, y, 0.74, TOP)
    if mid:
        for s in (-1, 1):
            line(p, (s * 0.76, 7.40), (s * 0.76, 2.2 if s < 0 else 0.62), TOP + 0.008, 0.03)
            line(p, (s * 0.76, -2.3 if s < 0 else -0.58), (s * 0.76, -7.0), TOP + 0.008, 0.03)

    # Galleries, guns and gear along the edges
    tubs = {1: (-2.70, 1.55, 3.55), -1: (-4.75, -2.85, 3.00, 5.35)}
    if mid:
        for y0, y1, way in ((-4.75, -3.65, 0), (4.35, 5.45, 180)):
            ledge(p, 1, y0, y1, 0.80, 1.28, TOP - 0.13, 0.30, "nonskid", 0.03, 0.05 if near else 0)
            for y in (y0 + 0.30, y1 - 0.30):
                open_gun(p, level, 1.14, y, TOP - 0.13, way + (14 if way == 0 else -14))
        for s in (1, -1):
            for y in tubs[s]:
                tub(p, level, s * 1.15, y, TOP - 0.13, 0.145, 0.22)
                quad_gun(p, level, s * 1.15, y, TOP - 0.128, s * 14 if y < 0 else 180 - s * 14, 20)
            taken = [(y - 0.15, y + 0.15) for y in tubs[s]] + ([(-4.75, -3.65), (4.35, 5.45), (-0.46, 0.50)] if s > 0 else [(-2.24, 2.08)])
            edges = [-5.2] + sorted(v for pair in taken for v in pair) + [6.6]
            for y0, y1 in zip(edges[::2], edges[1::2]):
                if y1 - y0 > 0.2:
                    catwalk(p, level, s, y0, y1, 1.02, TOP - 0.07)
            if near:
                for (ya, wa, za), (yb, wb, zb) in zip(PLAN, PLAN[1:]):
                    if za == zb and (ya > 6 or yb < -5):
                        thin(p, [(s * wa, ya, TOP - 0.05), (s * wb, yb, TOP - 0.05), (s * (wb + 0.12), yb, TOP - 0.02), (s * (wa + 0.12), ya, TOP - 0.02)], "net")
        for x, y in ((-1.11, -5.0), (-1.11, -4.3), (-1.11, -3.45), (-1.11, 4.5), (1.11, -3.3)):  # folding wireless masts
            p.bar((x, y, TOP - 0.07), (x, y, TOP + 0.50), 0.066, "lattice", width_b=0.032)
        edge_crane(p, level, -1.10, 2.32, TOP - 0.07, 1)
    if near:
        for y0, y1 in ((-5.0, -4.3), (-4.3, -3.45)):
            for x in (-1.125, -1.095):
                wire(p, (x, y0, TOP + 0.49), (x, y1, TOP + 0.49), 0.012, "dark")
        for s in (-1, 1):  # frames that carry the overhang
            for y in (-5.15, -3.45, -2.35, -1.3, 0.9, 2.15, 2.65, 3.95, 5.62, 6.45):
                if s > 0 or not -2.3 < y < 2.1:
                    p.bar((s * 0.79, y, d + 0.06), (s * 1.0, y, low), 0.032, "steel")
        slab(p, [(0.98, 6.62), (1.24, 6.62), (1.24, 6.92), (0.98, 6.92)], TOP - 0.05, TOP - 0.03, "nonskid", "steel")  # signal officer's platform
        thin(p, [(0.99, 6.62, TOP - 0.03), (1.24, 6.62, TOP - 0.03), (1.24, 6.62, TOP + 0.12), (0.99, 6.62, TOP + 0.12)], "net")

    carrier_island(p, level, -0.90, TOP)

    # Forecastle and quarterdeck under the ends of the flight deck
    for s in (-1, 1):
        y = -7.56
        h = d + rise(p, y)
        tub(p, level, s * 0.17, y, h + 0.03, 0.15, 0.12) if mid else None
        if mid:
            quad_gun(p, level, s * 0.17, y, h + 0.032, s * 10, 26)
            tub(p, level, s * 0.26, 7.28, d + rise(p, 7.28), 0.15)
            quad_gun(p, level, s * 0.26, 7.28, d + rise(p, 7.28) + 0.002, 180 - s * 12, 14)
        for x, y in ((0.52, -6.25), (0.40, -6.85), (0.50, 6.95), (0.44, 7.50)):
            if near:
                p.bar((s * x, y, d + rise(p, y) - 0.01), (s * x * 1.12, y, low), 0.045, "mast")
    if near:
        for y, half in ((-6.25, 0.88), (-6.85, 0.80), (6.95, 0.92), (7.50, 0.86)):
            thin(p, [(-half, y, low - 0.09), (half, y, low - 0.09), (half, y, low + 0.002), (-half, y, low + 0.002)], "lattice")
        for s in (-1, 1):
            h = d + rise(p, -6.55)
            p.cylinder(s * 0.17, -6.55, h - 0.01, h + 0.09, 0.055, 0.065, 8, "dark", 0.2, cap="steel")  # capstan, chain, anchor
            p.bar((s * 0.17, -6.60, h + 0.02), (s * 0.12, -7.20, d + rise(p, -7.20) + 0.012), 0.040, "mast", 0.022)
            a, b = np.array(on_bow(0.937, 0.84, p)), np.array(on_bow(0.930, 0.60, p))
            a[0], b[0] = a[0] + 0.014, b[0] + 0.018
            flip = np.array((s, 1, 1))
            p.bar(a * flip, b * flip, 0.034, "dark", caps=True)
            for w in (-1, 1):
                p.bar(b * flip, (np.array(on_bow(0.930 + w * 0.0065, 0.73, p)) + (0.024, 0, 0)) * flip, 0.040, "dark", width_b=0.018, caps=True)
            for x, y in ((0.40, -6.10), (0.60, 6.80)):
                bollards(p, s * x, y, d + rise(p, y))
            davits(p, s * 0.79, 6.05, d + 0.01, s, 0.50, 0.25)
            rail = [(s * (x - 0.014), y, z - 0.004) for x, y, z in p.edge if y < -5.6 or y > 6.6]
            for path in ([q for q in rail if q[1] < 0], [q for q in rail if q[1] > 0]):
                railing(p, path, 0.085, 0.45, 1)
        p.bar((0, -8.02, d + rise(p, -8.02) - 0.01), (0, -8.07, d + rise(p, -8.02) + 0.27), 0.020, "steel", width_b=0.013)  # jackstaff

    # Aircraft and deck vehicles
    for x, y, turn, heavy in AFT_PARK:
        piston_plane(p, level, x, y, TOP, turn, 0.66 if heavy else 0.60, folded=True, heavy=heavy)
    for x, y, turn in ((-0.42, -6.42, 0), (0.42, -6.42, 0), (-0.46, -5.36, 4), (0.44, -5.42, -5)):
        piston_plane(p, level, x, y, TOP + (0.01 if y < -6 else 0), turn, 0.60)
    for x, y, turn in ((-0.72, -3.42, 62), (-0.72, -3.02, 62), (-0.72, -2.62, 62)):
        piston_plane(p, level, x, y, TOP, turn, 0.60, folded=True)
    if mid:
        piston_plane(p, level, 0, -3.83, TOP - 0.24, 0, 0.60, folded=True)
    if near:
        tractor(p, -0.42, 1.42, TOP, 25)
        tractor(p, 0.62, 2.45, TOP, 185)
        crash_truck(p, -0.52, 0.98, TOP, 5)
        crash_crane(p, -0.50, 0.30, TOP, 0)
    return p, {"gun_fore": (-0.90, -1.80, TOP), "gun_aft": (-0.90, 1.62, TOP, 180)}


def carrier_island(p, level, x, z):
    """Island of this ship: gun platforms at the ends, bridges, tripod mast, broad funnel, directors."""
    near, mid = level == 0, level < 2
    n, lip = (5, 4, 2)[level], 0.03 if mid else 0
    a, b, c, e = z + 0.20, z + 0.38, z + 0.54, z + 0.66
    first = storey(p, rounded(-1.46, 1.28, 0.32, 0.14, 0.14, n, x), z, a, lip=lip)
    second = storey(p, rounded(-1.00, 0.82, 0.30, 0.10, 0.10, n, x), a, b, lip=lip)
    bridge = storey(p, rounded(-0.94, -0.22, 0.34, 0.12, 0.04, n, x), b, c, "bridge", lip * 1.4, dense=1.4)
    upper = storey(p, rounded(-0.80, -0.30, 0.25, 0.10, 0.04, n, x), c, e, "bridge" if mid else "house", lip, dense=1.4)
    for y, turn in ((-1.27, 0), (1.09, 180)):
        twin_mount(p, level, x, y, a, turn)
    round_funnel(p, level, 0.22, 0.29, 0.66, b, z + 1.02, 0.05, x)
    # Tripod mast with the air search aerial
    y, top = -0.24, z + 1.12
    p.bar((x, y, c), (x, y, top), 0.060, "mast", width_b=0.045)
    if not mid:
        return p.box(x - 0.20, y - 0.02, x + 0.20, y + 0.02, top, top + 0.28, "radar", "steel")
    for s in (-1, 1):
        p.bar((x + s * 0.12, y - 0.24, e), (x, y - 0.01, top - 0.12), 0.030, "steel")
    slab(p, rounded(y - 0.10, y + 0.12, 0.24, 0.04, 0.04, 3, x), top, top + 0.02, "deck", "steel")
    bedspring(p, level, x, y, top + 0.02, 0.44, 0.27, 28)
    aa_director(p, level, x, -0.62, e, 0, 0.85)
    tub(p, level, x, -0.985, b + 0.002, 0.135, 0.14)
    quad_gun(p, level, x, -0.985, b + 0.004, 0, 28)
    tub(p, level, x, 0.80, b + 0.002, 0.135, 0.14)
    quad_gun(p, level, x, 0.80, b + 0.004, 180, 28)
    p.bar((x, 0.64, b), (x, 0.64, z + 1.00), 0.045, "mast", width_b=0.032)  # after mast behind the funnel
    dish_radar(p, level, x, 0.62, z + 1.00, 0.10, 160)
    if not near:
        return
    p.bar((x, y + 0.09, top + 0.02), (x, y + 0.09, top + 0.40), 0.024, "steel", width_b=0.013)
    yard(p, y, top - 0.16, 0.38, x, 0.05)
    yard(p, y, top - 0.32, 0.26, x, 0.03)
    for s in (-1, 1):
        wire(p, (x + s * 0.35, y + 0.05, top - 0.16), (x + s * 0.17, y - 0.03, c + 0.01), 0.012, "dark")
        wire(p, (x + s * 0.24, y + 0.03, top - 0.32), (x + s * 0.15, y - 0.03, c + 0.01), 0.012, "dark")
        for v in (-1.0, 0.1, 0.55):
            rafts_on(p, x + s * 0.16, v, z + 0.05, s, 1)
        wing = [(x + s * 0.16, -0.78), (x + s * 0.27, -0.74), (x + s * 0.27, -0.54), (x + s * 0.16, -0.50)][::s]  # wings of the open bridge
        slab(p, wing, c - 0.020, c + 0.004, "deck", "steel")
        shield(p, wing, c + 0.004, 0.07, (3,) if s > 0 else (3,))
        v, h = 0.22, b + 0.30  # searchlights on the funnel
        p.box(min(x + s * 0.13, x + s * 0.24), v - 0.07, max(x + s * 0.13, x + s * 0.24), v + 0.09, h, h + 0.016, "steel")
        p.bar((x + s * 0.165, v, h + 0.07), (x + s * 0.245, v, h + 0.07), 0.080, "steel")
        p.panel([(x + s * 0.243, v - s * 0.04, h + 0.03), (x + s * 0.243, v + s * 0.04, h + 0.03), (x + s * 0.243, v + s * 0.04, h + 0.11), (x + s * 0.243, v - s * 0.04, h + 0.11)], "lamp")
    slab(p, rounded(y - 0.09, y + 0.09, 0.22, 0.04, 0.04, 3, x), top - 0.42, top - 0.40, "deck", "steel")  # lookout on the mast
    shield(p, rounded(y - 0.09, y + 0.09, 0.22, 0.04, 0.04, 3, x), top - 0.40, 0.05)
    wire(p, (x, y + 0.09, top + 0.38), (x, 0.64, z + 1.0), 0.012, "dark")
    for ring, h in ((upper, e), (bridge, c)):
        front = min(q[1] for q in ring)
        shield(p, ring, h, 0.06, [i for i in range(len(ring)) if min(ring[i][1], ring[(i + 1) % len(ring)][1]) > front + 0.30])
    for ring, h in ((first, a), (second, b)):
        railing(p, [(*q, h) for q in grow(ring, -0.012)], 0.07, 0.6, 1, True)
    ladder(p, (x + 0.185, 0.95, z), (x + 0.185, 0.72, a))
    ladder(p, (x + 0.165, 0.60, a), (x + 0.165, 0.40, b))
    p.box(x - 0.09, -0.12, x + 0.09, 0.02, b, b + 0.14, "house_plain", "steel")  # flag lockers between mast and funnel
    for s in (-1, 1):
        p.bar((x + s * 0.10, -0.34, e), (x + s * 0.10, -0.34, e + 0.42), 0.016, "steel", width_b=0.012)  # whip aerials


def on_bow(s, share, p):
    """Point on the port side of the bow at share of the height."""
    edge = np.array(p.edge)
    at = [np.interp(s, [q[0] for q in FLARED], edge[:, i]) for i in range(3)]
    water = np.interp(s, [q[0] for q in FLARED], [q[2] for q in FLARED]) * BEAM / 2
    flare, lean = (np.interp(share, [r[0] for r in ROWS], [r[i] for r in ROWS]) for i in (3, 2))
    return (water + (at[0] - water) * flare, at[1] + 0.42 * s * (1 - lean), 0.07 + (at[2] - 0.07) * share)


# Pieces other carriers could use. s or side is 1 for port (+x), -1 for starboard
