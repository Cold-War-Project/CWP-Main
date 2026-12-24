"""The model cruiser_missile, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *
from carrier_fittings import open_gun
from models.carrier_super import corners, deck_helicopter
from models.cruiser_gun import SLIM, STEM, STERN, UNDER, WIDE, forecastle
from models.destroyer_missile import guidance_dish, height_radar, landing_deck, lattice_mast, raft_drums, rocket_box, whip
from models.destroyer_modern import closed_mast

# The gun cruiser's hull with a round stern; columns as in fittings.LINES
FULL = ((0, 0.34, 0.18), (0.006, 0.52, 0.34), (0.02, 0.66, 0.47), (0.05, 0.78, 0.61), (0.11, 0.89, 0.80), (0.22, 0.98, 0.96), (0.50, 1, 0.99)) + SLIM[7:]
LINES = (FULL, tuple(FULL[i] for i in (0, 1, 3, 4, 5, 6, 8, 10, 12, 13, 14, 15, 17)), tuple(FULL[i] for i in (0, 2, 4, 6, 8, 11, 14, 17)))
BELT = (0.295, 0.30, 0.50, 0.58, 0.65, 0.665, 0.67)  # stations of the side armour


def build(sheet, level):
    """War-built hull converted around 1960: tall slab bridge, two plated macks, three great radars, six guidance dishes, launchers fore and aft."""
    p = docks.Part(sheet)
    near, lip = level == 0, 0.028 if level < 2 else 0
    d = shaped_hull(p, level, STERN, STEM, WIDE, 0.62, 0.34, LINES[level], UNDER, wood=(9, 9))
    true_deck(p, WIDE)
    l1, l2, l3, l4, l5 = (d + h for h in (0.25, 0.49, 0.72, 0.97, 1.18))
    belt(p, level)

    # Superstructure, narrow amidships where boats and guns stand on the main deck
    half = ((0.40, -2.62), (0.55, -2.47), (0.55, 0.02), (0.36, 0.12), (0.36, 1.36), (0.53, 1.46), (0.53, 2.44), (0.40, 2.57))
    first = storey(p, [(-x, y) for x, y in half[:1]] + list(half) + [(-x, y) for x, y in half[:0:-1]], d, l1, lip=lip)
    second = storey(p, corners(-2.52, -0.14, 0.94, 0.14, 0), l1, l2, lip=lip)
    third = corners(-1.98, -0.84, 0.84, 0.10, 0)
    if level < 2:
        third = storey(p, third, l2, l3, "bridge", lip, dense=1.2)  # flag bridge
        storey(p, corners(-1.92, -0.90, 0.74, 0.08, 0), l3, l4, lip=lip)
    else:
        storey(p, third, l2, l4, lip=0)
    fifth = storey(p, corners(-1.97, -1.30, 0.80, 0.13, 0), l4, l5, "bridge", lip, -0.02 if level < 2 else 0, dense=1.2)
    after = storey(p, corners(1.56, 2.42, 0.56, 0.08, 0), l1, l2, lip=lip)
    magazine(p, level, -3.06, -2.55, d, d + 0.21)
    magazine(p, level, 3.28, 2.50, d, d + 0.21)

    # Guidance dishes: a pair abreast before the bridge, two in steps aft, a small one on either side
    for s in (-1, 1):
        dish_tower(p, level, s * 0.245, -2.26, l2, l2 + 0.12, 0.165, s * 8)
        if level < 2:
            dish_tower(p, level, s * 0.415, 1.66, l1, l1 + 0.17, 0.092, s * 115)
    dish_tower(p, level, 0, 1.76, l2, l2 + 0.33, 0.165, 180)
    dish_tower(p, level, 0, 2.21, l2, l2 + 0.03 * (level < 2), 0.165, 180)

    # Macks and radars
    y = tall_mack(p, level, -0.52, 0.46, 0.60, l2, d + 1.36)
    height_radar(p, level, 0, y, d + 1.55, 0.54, -28, 16)
    y2 = tall_mack(p, level, 1.10, 0.46, 0.60, l1, d + 1.22)
    bedstead(p, level, 0, y2, d + 1.41, 0.84, 0.30, 24)
    lattice_mast(p, level, 0, 0.56, l1, d + 1.10, 0.25, 0.15, 3)
    nodding_radar(p, level, 0, 0.56, d + 1.10, 0.56, 205)

    rocket_box(p, level, 0, 0.12, l1, 58)
    landing_deck(p, level, 4.72, 6.12, 0.55, 0.475, d + 0.095, d)
    if level < 2:
        deck_helicopter(p, level, 0.02, 5.32, d + 0.095, 172, folded=True, size=0.70)
        for v, r in ((-4.55, 0.165), (-3.45, 0.18), (3.75, 0.18)):  # rings under gun and launchers
            h = d + p.rise(v)
            p.cylinder(0, v, h - 0.03, h + (0.04 if v < -4 else 0.02 if v < 0 else 0.004), r, r, (12, 8)[level], "steel", 0.4, cap="deck")
        for s in (-1, 1):
            open_gun(p, level, s * 0.555, 1.05, d - 0.002, s * 90)
            wing = [(s * 0.30, -1.80), (s * 0.50, -1.80), (s * 0.60, -1.72), (s * 0.60, -1.48), (s * 0.50, -1.38), (s * 0.30, -1.38)][::s]
            slab(p, wing, l4 - 0.032, l4 + 0.003, "deck", "steel")
            shield(p, wing, l4 + 0.003, 0.085, (5, 4) if s > 0 else (5, 0))
            p.bar((s * 0.36, -1.59, l3 + 0.05), (s * 0.54, -1.59, l4 - 0.025), 0.045, "steel")
            dome(p, 1, s * 0.27, -1.08, l4 - 0.005, 0.075)
            if near:
                davits(p, s * 0.525, 0.50, d, s, 0.52, 0.27)
            else:
                launch(p, s * 0.585, 0.50, d + 0.06, 0.52, 0.13)
                p.box(s * 0.50 - 0.04, 0.26, s * 0.50 + 0.04, 0.74, d - 0.005, d + 0.075, "raft")
    if near:
        upper_works(p, d, l1, l2, l3, l4, l5, y, y2)
        side_gear(p, d, l1, l2)
        for ring, z in ((third, l3), (fifth, l5)):
            railing(p, [(*q, z) for q in grow(ring, -0.012)], 0.06, 0.60, 1, True)
        railing(p, [(*q, l2) for q in grow(second, -0.012)[4:] + grow(second, -0.012)[:4]], 0.075, 0.55, 1)
        railing(p, [(*q, l2) for q in grow(after, -0.012)], 0.065, 0.5, 1, True)
        rail = grow(first, -0.012)
        for a, b in ((2, 5), (5, 9), (9, 13)):
            railing(p, [(*q, l1) for q in rail[a:b + 1]], 0.075, 0.60, 1)
        forecastle(p, d)
        quarterdeck(p, d)
        for s in (-1, 1):
            railing(p, [(s * (x - 0.012), y, z - 0.004) for x, y, z in p.edge[:5:2] + p.edge[5:7] + p.edge[8:-1]], 0.085, 1.0)
        x, y, z = p.edge[0]
        railing(p, [(-x, y - 0.012, z), (x, y - 0.012, z)], 0.085)
    elif level == 1:
        h = d + p.rise(-5.40)
        block(p, -5.40, -5.24, 0.56, h - 0.03, h + 0.07, side="house_plain", top="steel")
    return p, {"gun_fore": (0, -4.55, d + 0.05), "missile_fore": (0, -3.45, d + 0.022), "missile_aft": (0, 3.75, d + 0.006, 180)}


# Pieces other missile cruisers could use. Radars face local -y before they are turned

def spot(p, s, share):
    """Point of the port side at station s (0 stern to 1 bow) and share of the height above the boot line."""
    top, water = (np.interp(s, [q[0] for q in FULL], [q[i] for q in FULL]) for i in (1, 2))
    aft, fore, flare = (np.interp(share, [r[0] for r in ROWS], [r[i] for r in ROWS]) for i in (1, 2, 3))
    a, f = UNDER[0] * (1 - aft), UNDER[1] * (1 - fore)
    long = STERN - STEM
    high = 0.62 + p.rise(STERN - s * long)
    return np.array((WIDE / 2 * (water + (top - water) * flare), STERN - a - s * (long - a - f), 0.07 + (high - 0.07) * share))


def belt(p, level):
    """Armour strake along both sides, its edges bevelled and its ends run out into the plating."""
    if level == 2:
        return
    stations = [s for s in BELT if level == 0 or s not in (0.58, 0.65)]
    ribs = [[spot(p, s, share) + (out if s not in (BELT[0], BELT[-1]) else -0.002, 0, 0) for share, out in ((0.17, -0.004), (0.20, 0.030), (0.62, 0.030), (0.66, -0.004))]
            for s in stations]
    for a, b in zip(ribs, ribs[1:]):  # b lies nearer the bow
        for i, strip in enumerate(("steel", "side_plain", "steel")):
            for s in (1, -1):
                quad = [q * (s, 1, 1) for q in (b[i], a[i], a[i + 1], b[i + 1])]
                quad = quad if s > 0 else [quad[j] for j in (1, 0, 3, 2)]
                p.face(quad, [p.sheet.uv(strip, -q[1] * 0.13, v) for q, v in zip(quad, (0.95, 0.95, 0.05, 0.05))])


def magazine(p, level, front, back, z0, z1):
    """Missile house on the deck with two loading doors in the wall at front; rails lead on to the launcher."""
    k, w = 1 if front < back else -1, 0.66  # k = 1: the doors look to the bow
    block(p, min(front, back), max(front, back), w, z0 - 0.01, z1, w - 0.04, 0.03 if k > 0 else 0, 0.03 if k < 0 else 0, "house_plain", "deck")
    if level:
        y0, y1 = sorted((front - k * 0.012, front + k * 0.05))
        for x in (-0.15, 0.15) if level == 1 else ():
            p.box(x - 0.10, y0, x + 0.10, y1, z0, z0 + 0.155, "composite")
        return

    def leaf(x, half, low, high, out, strip):
        y = front - k * out
        p.panel([(x - k * half, y, low), (x + k * half, y, low), (x + k * half, y, high), (x - k * half, y, high)], strip)
    for x, shut in ((-0.15, 0.55), (0.15, 1.0)):
        y0, y1 = sorted((front - k * 0.045, front + k * 0.035))
        for u in (-0.107, 0.107):
            p.box(x + u - 0.012, y0, x + u + 0.012, y1, z0 - 0.005, z0 + 0.165, "steel")
        p.box(x - 0.119, y0 - 0.004, x + 0.119, y1, z0 + 0.150, z0 + 0.178, "hazard", "steel")
        p.panel([(x - 0.119, y0, z0 + 0.150), (x - 0.119, y1, z0 + 0.150), (x + 0.119, y1, z0 + 0.150), (x + 0.119, y0, z0 + 0.150)], "dark")
        leaf(x, 0.095, z0, z0 + 0.150, 0.004, "dark")
        for i in range(3):  # sliding door, one of the two left half open
            leaf(x, 0.095, z0 + 0.150 * (1 - shut) + 0.050 * shut * i, z0 + 0.150 * (1 - shut) + 0.050 * shut * (i + 1), 0.018, "composite")
        y0, y1 = sorted((front - k * 0.02, front - k * 0.20))
        p.box(x * 0.72 - 0.012, y0, x * 0.72 + 0.012, y1, z0 - 0.005, z0 + 0.014, "steel")
    for x in (-0.20, 0.20):  # hatches over the ready racks
        a, b = sorted((front + k * 0.12, front + k * 0.30))
        p.box(x - 0.08, a, x + 0.08, b, z1 - 0.005, z1 + 0.018, "steel", "house_plain")
    ventilator(p, 0, front + k * 0.20, z1, 0.05, 0.036)


def dish_tower(p, level, x, y, z0, z1, r, turn):
    """Guidance dish of radius r on a tapered plated tower under a round platform."""
    n, wide = (8, 6, 4)[level], r * 1.02
    if z1 - z0 > 0.05:
        p.cylinder(x, y, z0 - 0.01, z1 - 0.015 * (level < 2), wide * 0.98, wide * 0.78, n, "house_plain", 0.8, cap="deck" if level == 2 else None)
    if level < 2:
        ring = [(x + wide * math.cos(2 * math.pi * k / n), y + wide * math.sin(2 * math.pi * k / n)) for k in range(n)]
        slab(p, ring, z1 - 0.018, z1, "deck", "steel")
    small = level == 0 and r < 0.12
    guidance_dish(p, 1 if small else level, x, y, z1, r, turn, 12)
    p.at(x, y, z1, turn)
    if small or level == 1:  # the simple dish has no yoke
        p.box(-0.30 * r, 0.04 * r, 0.30 * r, 0.50 * r, 0.30 * r, 1.30 * r, "gun", "steel")
    if small:  # feed
        p.bar((0, -0.10 * r, 1.36 * r), (0, -0.85 * r, 1.52 * r), 0.022, "dark")
    p.at()


def tall_mack(p, level, y, w, long, z0, z1, rake=0.05):
    """Mast and stack in one, plated and flat-sided: a house below, funnel casing above, two uptakes slanting out and aft,
    a closed mast on its fore part. Adds one place to p.smoke; returns y of the mast, whose top lies 0.20 above z1."""
    p.smoke = getattr(p, "smoke", []) + [(0, y + long * 0.42, z1 + 0.10)]

    def ring(f, size, lift=0.0):
        v, half = y + rake * f, long / 2 * size
        return [(*q, z0 + (z1 - z0) * f + lift) for q in corners(v - half, v + half, w * size, 0.075, 0)]
    mast = y + rake - long * 0.17
    if level == 2:
        loft(p, ring(0, 1), ring(1, 0.84), "funnel")
        slab_top(p, [q[:2] for q in ring(1, 0.84)], z1, "dark")
        p.box(-0.08, mast - 0.08, 0.08, mast + 0.08, z1 - 0.01, z1 + 0.20, "house_plain")
        return mast
    loft(p, ring(0, 1), ring(0.42, 0.95), "house")
    loft(p, ring(0.42, 0.90), ring(0.84, 0.85), "funnel", (1, 0.24))
    slab(p, [q[:2] for q in ring(0.42, 1.10)], z0 + (z1 - z0) * 0.42 - 0.012, z0 + (z1 - z0) * 0.42 + 0.006, "deck", "steel")
    loft(p, ring(0.84, 0.85), ring(0.84, 0.90), "dark")
    loft(p, ring(0.84, 0.90), ring(1, 0.88), "dark")
    slab_top(p, [q[:2] for q in ring(1, 0.88)], z1, "deck")
    for s in (-1, 1):
        a, b = np.array((s * w * 0.20, y + rake + long * 0.20, z1 - 0.14)), np.array((s * w * 0.62, y + rake + long * 0.56, z1 + 0.09))
        p.bar(a, b, 0.17, "dark", 0.19, width_b=0.155, caps=True)
        if level == 0:
            along = (b - a) / np.linalg.norm(b - a)
            p.bar(b - along * 0.055, b - along * 0.020, 0.176, "steel", 0.196, caps=True)
    closed_mast(p, level, 0, mast, z1 - 0.01, z1 + 0.20, (0.20, 0.22), (0.12, 0.13))
    if level:
        return mast
    h = z0 + (z1 - z0) * 0.42 + 0.006
    railing(p, [(*q[:2], h) for q in ring(0.42, 1.08)], 0.065, 0.5, 1, True)
    for s in (-1, 1):
        u = s * (w / 2 * 0.985 + 0.008)
        q = [(u, y - 0.15, z0 + 0.06), (u, y + 0.15, z0 + 0.06), (u - s * 0.004, y + 0.15, z0 + 0.17), (u - s * 0.004, y - 0.15, z0 + 0.17)]
        p.panel(q if s > 0 else [q[i] for i in (1, 0, 3, 2)], "grille")  # air intake
        p.bar((s * w * 0.18, y + rake * 0.42 + long * 0.465, h), (s * w * 0.18, y + rake * 0.84 + long * 0.45, z1 - 0.10), 0.026, "steel")
        x = s * w * 0.46  # jammer boxes on the casing
        p.box(x - 0.035, y - 0.10, x + 0.035, y + 0.04, h + 0.13, h + 0.25, "white", "steel")
        p.bar((x - s * 0.02, y - 0.03, h + 0.0), (x, y - 0.03, h + 0.14), 0.024, "steel")
    return mast


def bedstead(p, level, x, y, z, wide, high, turn=0):
    """Great flat air search aerial: rows of dipoles before a girder frame, an identification aerial along its top."""
    p.at(x, y, z, turn)
    foot = 0.06
    p.box(-wide / 2, -0.075, wide / 2, -0.045, foot, foot + high, "radar", "steel")
    p.panel([(wide / 2, -0.038, foot), (-wide / 2, -0.038, foot), (-wide / 2, -0.038, foot + high), (wide / 2, -0.038, foot + high)], "lattice")
    p.bar((0, 0, -0.01), (0, 0, foot + high * 0.55), 0.085, "house_plain", width_b=0.06, caps=True)
    if level == 0:
        p.panel([(-wide / 2, -0.075, foot), (-wide / 2, -0.045, foot), (wide / 2, -0.045, foot), (wide / 2, -0.075, foot)], "dark")
        for v in (0.12, 0.50, 0.88):
            p.bar((-wide * 0.5, -0.034, foot + high * v), (wide * 0.5, -0.034, foot + high * v), 0.020, "steel", caps=True)
        for u in (-0.44, -0.22, 0.22, 0.44):
            p.bar((u * wide, -0.034, foot), (u * wide, -0.034, foot + high), 0.022, "steel")
            wire(p, (u * wide, -0.03, foot + high * (0.12 if abs(u) > 0.3 else 0.88)), (0, 0.02, foot + high * 0.45), 0.016)
        p.box(-wide * 0.26, -0.085, wide * 0.26, -0.050, foot + high + 0.006, foot + high + 0.050, "dark", "steel")
        for u in (-0.2, 0.2):
            p.box(u * wide - 0.010, -0.070, u * wide + 0.010, -0.054, foot + high - 0.005, foot + high + 0.010, "steel")
    p.at()


def nodding_radar(p, level, x, y, z, high, turn=0):
    """Height finder: a tall narrow bent reflector, pointed at both ends, that nods in its fork."""
    p.at(x, y, z, turn)
    uv, mid = p.sheet.uv, 0.07 + high * 0.44
    rows = [(t * high, high * 0.21 * math.sqrt(max(1 - (1.85 * t) ** 2, 0)), -0.42 * high * t * t) for t in np.linspace(-0.5, 0.5, (6, 4, 3)[level])]
    lean = math.radians(8)

    def at(u, v, h):
        return (u, v * math.cos(lean) + h * math.sin(lean), mid - v * math.sin(lean) + h * math.cos(lean))
    for (ha, wa, va), (hb, wb, vb) in zip(rows, rows[1:]):
        for s in (-1, 1) if level < 2 else (0,):  # bent across the middle line
            left, right = (0, 1) if s > 0 else (-1, 0) if s < 0 else (-1, 1)
            quad = [at(u * w, v - 0.10 * w * abs(u), h) for u, w, v, h in ((left, wa, va, ha), (right, wa, va, ha), (right, wb, vb, hb), (left, wb, vb, hb))]
            marks = [uv("lattice", 0.03 * h / high * 2, 0.5 + 0.48 * u) for u, h in ((left, ha), (right, ha), (right, hb), (left, hb))]
            p.face(quad, marks)
            p.face([np.add(quad[j], (0, 0.007, 0)) for j in (1, 0, 3, 2)], [marks[j] for j in (1, 0, 3, 2)])
    p.cylinder(0, 0.03, -0.01, 0.07, 0.075, 0.06, (8, 5, 4)[level], "house_plain", 0.3, cap="steel")
    if level:
        p.bar((0, 0.05, 0.05), (0, 0.05, mid), 0.08, "steel", caps=True)
    else:
        for (ha, wa, va), (hb, wb, vb) in zip(rows, rows[1:]):
            for s in (-1, 1):
                wire(p, at(s * wa, va - 0.10 * wa, ha), at(s * wb, vb - 0.10 * wb, hb), 0.022)
        for s in (-1, 1):
            p.bar((s * 0.045, 0.05, 0.05), (s * 0.075, 0.065, mid), 0.030, "steel", 0.05, caps=True)
        p.bar((-0.09, 0.055, mid), (0.09, 0.055, mid), 0.045, "gun", caps=True)
        p.bar(at(0, 0.02, 0), at(0, 0.12, 0), 0.11, "gun", 0.13, caps=True)
        for h in (-0.34, 0.30):  # feed on its arms
            p.bar(at(0, -0.42 * high * h * h, h * high), at(0, -0.40 * high, 0), 0.016, "steel")
        p.bar(at(0, -0.44 * high, 0), at(0, -0.36 * high, 0), 0.050, "dark", caps=True)
    p.at()


# Small gear of this ship

def upper_works(p, d, l1, l2, l3, l4, l5, y, y2):
    """Yards, aerials and lamps on macks and bridge."""
    h = d + 1.44  # yards on the fore mack's mast
    for v, z, half in ((y, h, 0.50), (y, h + 0.08, 0.30), (y2, d + 1.34, 0.34)):
        yard(p, v, z, half, back=0.05)
    for s in (-1, 1):
        p.cylinder(s * 0.42, y + 0.04, h + 0.005, h + 0.085, 0.030, 0.024, 6, "white", 0.1, cap="white")  # warning receivers
        p.bar((s * 0.27, y + 0.045, h + 0.08), (s * 0.27, y + 0.045, h + 0.26), 0.016, "steel")
        for u, v in ((0.47, 0.30), (0.35, 0.20)):  # signal halyards
            wire(p, (s * u, y + 0.05, h), (s * v, -0.96, l4 + 0.01), 0.012, "dark")
        wire(p, (s * 0.27, y + 0.045, h + 0.25), (s * 0.32, y2 + 0.05, d + 1.34), 0.012, "dark")
        wire(p, (s * 0.06, 0.62, d + 1.09), (s * 0.05, y2 - 0.05, d + 1.38), 0.012, "dark")
        whip(p, s * 0.36, -1.90, l5, 0.50, (s * 0.10, -0.05))
        whip(p, s * 0.49, 2.38, l1, 0.66, (s * 0.12, 0.06))
        p.cylinder(s * 0.545, -1.59, l4, l4 + 0.10, 0.014, 0.014, 5, "steel", 0.1)  # signal lamps
        p.bar((s * 0.515, -1.59, l4 + 0.12), (s * 0.575, -1.59, l4 + 0.12), 0.052, "lamp", caps=True)
        p.box(s * 0.17 - 0.06, -1.27, s * 0.17 + 0.06, -1.17, l4 - 0.005, l4 + 0.08, "net", "raft")  # flag lockers
        p.box(s * 0.12 - 0.05, -1.44, s * 0.12 + 0.05, -1.34, l5 - 0.005, l5 + 0.06, "gun", "steel")
        dish_radar(p, 1, s * 0.26, -1.52, l5, 0.062, s * 70, "white")  # link aerials
        ladder(p, (s * 0.30, -0.70, l2), (s * 0.30, -0.86, l3), 0.06)
    p.box(-0.075, y - 0.25, 0.075, y - 0.08, h - 0.035, h - 0.018, "steel", "deck")  # surface search radar on its bracket
    p.bar((0, y - 0.17, h - 0.02), (0, y - 0.17, h + 0.02), 0.032, "dark")
    p.bar((-0.15, y - 0.155, h + 0.042), (0.15, y - 0.185, h + 0.042), 0.034, "radar", 0.050, caps=True)
    aa_director(p, 0, 0, -1.60, l5, 0, 0.68)  # director of the guns


def side_gear(p, d, l1, l2):
    """Crane, rafts, awning frames, stairs and lockers along the houses."""
    x, y = -0.30, 0.80  # boat crane, its jib over the starboard boat
    p.cylinder(x, y, l1 - 0.01, l1 + 0.09, 0.060, 0.050, 8, "steel", 0.2, cap="steel")
    p.bar((x, y, l1 + 0.08), (x, y, l1 + 0.50), 0.055, "steel", width_b=0.038, caps=True)
    p.bar((x, y - 0.02, l1 + 0.16), (-0.50, 0.36, l1 + 0.44), 0.050, "lattice", 0.06, width_b=0.030, caps=True)
    wire(p, (x, y, l1 + 0.49), (-0.49, 0.38, l1 + 0.455), 0.014, "dark")
    p.bar((-0.495, 0.37, l1 + 0.43), (-0.495, 0.37, l1 + 0.24), 0.013, "dark")
    p.box(-0.515, 0.35, -0.475, 0.39, l1 + 0.20, l1 + 0.25, "hazard", "steel")
    for s in (-1, 1):
        raft_drums(p, s * 0.515, -0.95, l1, s, 3)
        rafts_on(p, s * 0.55, -2.02, d + 0.05, s, 2)
        # Awning over the after end of the house
        ys, top = (1.92, 2.28), l1 + 0.17
        for v in ys:
            p.bar((s * 0.475, v, l1 - 0.005), (s * 0.475, v, top), 0.016, "steel")
            p.bar((s * 0.483, v, top), (s * 0.275, v, top + 0.035), 0.016, "steel")
        p.bar((s * 0.475, ys[0] - 0.02, top + 0.006), (s * 0.475, ys[-1] + 0.02, top + 0.006), 0.018, "steel", caps=True)
        for a, b in (((0.615, -0.40, d), (0.615, -0.58, l1)), ((0.42, 0.30, d), (0.42, 0.14, l1)), ((0.42, 1.18, d), (0.42, 1.36, l1)), ((0.43, 2.74, d), (0.43, 2.54, l1)),
                     ((0.33, 0.02, l1), (0.33, -0.12, l2)), ((0.20, 2.58, d + 0.21), (0.20, 2.45, l1))):
            ladder(p, (s * a[0], *a[1:]), (s * b[0], *b[1:]), 0.06)
        for u, v, w, l, z, h in ((0.41, 0.86, 0.045, 0.07, d, 0.10), (0.595, 1.72, 0.035, 0.09, d, 0.09)):  # ready-use lockers
            p.box(s * u - w, v - l, s * u + w, v + l, z - 0.005, z + h, "gun", "steel")
        ventilator(p, s * 0.595, -1.00, d, 0.07, 0.036)
        tub_ring = [(s * 0.46, 0.89), (s * 0.60, 0.89), (s * 0.665, 0.95), (s * 0.665, 1.15), (s * 0.60, 1.21), (s * 0.46, 1.21)][::s]
        shield(p, tub_ring, d - 0.003, 0.06, (5,), thick=0.014)


def quarterdeck(p, d):
    """Mooring gear, hatches and stowage abaft the launcher."""
    for s in (-1, 1):
        for x, y in ((0.60, 3.05), (0.30, 6.36)):
            bollards(p, s * x, y, d + p.rise(y))
        p.box(s * 0.22 - 0.07, 4.34, s * 0.22 + 0.07, 4.50, d - 0.012, d + 0.035, "steel", "house_plain")  # hatches
        p.box(s * 0.605 - 0.03, 3.90, s * 0.605 + 0.03, 4.12, d - 0.005, d + 0.085, "gun", "steel")
        h = d + p.rise(6.32)
        p.cylinder(s * 0.12, 6.32, h - 0.02, h + 0.07, 0.036, 0.046, 6, "dark", 0.2, cap="steel")  # capstans
