"""The model cruiser_modern, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *
from models import mount_gun
from models.carrier_super import corners, deck_helicopter, point_gun
from models.destroyer_missile import clipper_hull, guidance_dish, lattice_mast, mirrored_ring, raft_drums, search_radar, tilted, whip
from models.destroyer_modern import (cell_block, closed_mast, cut_wall, hangar, landing_pad, leaning_house, louvres, plate, radar_panel, raise_deck, recess,
                                     rigid_boat, roller_door, side_nets, tucked)

STERN, STEM, WIDE, DECK, UNDER = 6.70, -6.72, 1.50, 0.66, (0.07, 0.74)
# Half breadth: 0 stern to 1 bow, share of the full breadth on deck and on the water
FULL = ((0, 0.80, 0.66), (0.04, 0.83, 0.71), (0.10, 0.87, 0.78), (0.18, 0.92, 0.86), (0.28, 0.98, 0.93), (0.42, 1, 0.95), (0.56, 1, 0.92), (0.65, 0.985, 0.83),
        (0.72, 0.955, 0.70), (0.78, 0.90, 0.55), (0.84, 0.80, 0.385), (0.885, 0.68, 0.255), (0.925, 0.525, 0.15), (0.957, 0.345, 0.078), (0.982, 0.17, 0.034), (1, 0.03, 0.012))
LINES = (FULL, tuple(FULL[i] for i in range(16) if i not in (1, 4)), tuple(FULL[i] for i in (0, 3, 6, 8, 10, 12, 13, 15)))
MISSILES = (-1.10, -0.54, 0.02, 0.58)  # y of the pairs of heavy canisters on each side
TORPEDOES = (2.62, 3.02)  # opening in the side of the hangar, from y to y
GUN_AFT = 5.95


def build(sheet, level):
    """Air defence and strike cruiser of 1985 to 2046: two tall blocks far apart, each with radar faces and a pair of square funnels,
    heavy missile canisters along both sides between them, launch cells before, on and behind the after block, guns at both ends."""
    p = docks.Part(sheet)
    near, mid = level == 0, level < 2
    d = clipper_hull(p, level, STERN, STEM, WIDE, DECK, 0.42, LINES[level], UNDER, "side_plain")
    raise_deck(p)
    high_bulwark(p, level, -4.30, -4.75, 0.15)

    # Fore block: tall tower with three rows of windows, funnel house behind it
    top, walls = tower_block(p, mirrored_ring((0.36, -3.12), (0.60, -2.88), (0.60, -1.72)), d, 0.92, (0.13, 0.08, 0.06, 0.03, 0.06, 0.08))
    for i, x, k in ((0, 0, 0), (2, -0.12, 1), (4, 0.12, 2)):
        radar_panel(p, level, walls[i], x, 0.62, 0.52, 0.50, k)
    a, b = top[1], top[2]
    z = d + 0.92
    for y1, inset, high in ((-2.16, 0.004, 0.17), (-2.34, 0.055, 0.155), (-2.40, 0.10, 0.13)):
        ring = tucked(mirrored_ring(a, b, (b[0], y1)), inset)
        if high == 0.13:
            ring = mirrored_ring((0.14, -2.80), (0.21, -2.73), (0.21, y1))
        ring, _ = leaning_house(p, ring, z - 0.003, z + high, 0.015, "bridge", dense=1.35)
        z, a, b = z + high, ring[1], ring[2]
        if mid:
            slab(p, grow(ring, 0.014), z - 0.004, z + 0.012, "deck", "steel")
            z += 0.012
    bridge = z
    _, house = leaning_house(p, mirrored_ring((0.39, -1.80), (0.39, -0.92)), d - 0.01, d + 0.72, 0.03, skip=(0,))
    # After block and hangar
    _, after = tower_block(p, mirrored_ring((0.44, 1.10), (0.60, 1.26), (0.60, 2.32)), d, 0.90, (0.04, 0.05, 0.06, 0.05, 0.06, 0.05))
    for i, x, k in ((2, 0.14, 3), (4, -0.14, 4)):
        radar_panel(p, level, after[i], x, 0.62, 0.52, 0.50, k)
    radar_panel(p, level, after[3], 0, 0.665, 0.42, 0.40, 5)
    _, shed = leaning_house(p, mirrored_ring((0.60, 2.20), (0.60, 3.44)), d - 0.01, d + 0.42, 0.035, skip=(0, 1, 2, 3) if mid else (0,))
    if mid:
        for s, wall in ((1, shed[1]), (-1, shed[3])):
            hangar_side(p, level, wall, s)
        hangar(p, level, shed[2], 0.47, 0.34, (0.40, 0.86), 0.60)
    for y, z0, z1 in ((-1.33, d + 0.72, d + 1.50), (1.42, d + 0.90, d + 1.52)):
        for s in (-1, 1):
            square_funnel(p, level, s * 0.20, y, 0.345, 0.56, z0 - 0.005, z1, s)

    # Launch cells
    fore = d + p.rise(-4.34)
    cell_block(p, level, -0.45, -4.34, 0.45, -3.66, fore, 5)
    cell_block(p, level, -0.36, 2.48, 0.36, 3.12, d + 0.42, 4)
    cell_block(p, level, -0.45, 5.02, 0.45, 5.42, d, 5)

    # Waist: heavy missiles along the sides, boats and cranes on a low house between them
    leaning_house(p, mirrored_ring((0.33, -0.96), (0.33, 1.16)), d - 0.01, d + 0.24, 0.01, skip=(0, 2))
    for s in (-1, 1):
        for y in MISSILES if mid else (-0.82, 0.30):
            heavy_missiles(p, level, s * 0.555, y, d, s * 8)
    waist(p, level, d + 0.24)

    # Masts and illuminators
    y = closed_mast(p, level, 0, -1.93, d + 0.915, d + 1.72, (0.40, 0.40), (0.23, 0.25), 0.05)
    y = closed_mast(p, level, 0, y, d + 1.71, d + 2.08, (0.17, 0.19), (0.11, 0.12), 0.02)
    p.bar((0, y, d + 2.07), (0, y + 0.02, 3.15), 0.050 if mid else 0.07, "steel", width_b=0.026)
    lattice_mast(p, level, 0, 1.94, d + 0.90, d + 1.84, 0.36, 0.17, 3)
    search_radar(p, level, 0, 1.94, d + 1.84, 0.64, 0.25, 20)
    if mid:
        lit_dish(p, level, 0, -2.90, bridge - 0.142, 0.075, 0)
    lit_dish(p, level, 0, -2.58, bridge, 0.105, 0)
    for s in (-1, 1) if mid else ():
        lit_dish(p, level, s * 0.40, 2.12, d + 0.90, 0.092, 180)
    if mid:
        for s in (-1, 1):
            point_gun(p, level, s * 0.455, -1.86, d + 0.92, s * 90)
            dome(p, level or 1, s * 0.46, 1.68, d + 0.895, 0.070)
            wing = [(s * 0.42, -2.97), (s * 0.68, -2.95), (s * 0.68, -2.75), (s * 0.52, -2.70)][::s]
            slab(p, wing, d + 0.905, d + 0.925, "deck", "steel")
            shield(p, wing, d + 0.925, 0.075, (3,))
        point_gun(p, level, 0.18, 3.29, d + 0.42, 180)
        for y, h in ((-5.05, d + p.rise(-5.05)), (GUN_AFT, d)):
            p.cylinder(0, y, h - 0.035, h + 0.032, 0.18, 0.172, (16, 8)[level], "steel", 0.4, cap="deck")
        landing_pad(p, level, 3.50, 4.88, 0.640, 0.600, d, 4.22, 0.33)
    stern_gun(p, level, 0, GUN_AFT, d + (0.032 if mid else 0))
    deck_helicopter(p, level, 0, 4.20, d + (0.006 if mid else 0), 0, size=0.80)
    if level == 1:
        for v, h, half in ((-1.88, 1.52, 0.44), (-1.86, 1.84, 0.28), (1.96, 1.56, 0.38)):
            p.bar((-half, v, d + h), (half, v, d + h), 0.036, "steel", caps=True)
    if near:
        fore_mast(p, d)
        after_mast(p, d)
        roof_gear(p, d, bridge)
        wall_gear(p, walls, house, after)
        deck_gear(p, d)
        for s in (-1, 1):
            side_nets(p, 3.54, 4.84, s, 4)
    return p, {"gun_fore": (0, -5.05, d + 0.032), "missile_fore": (0.138, -3.89, d + 0.015), "missile_aft": (0.132, 2.89, d + 0.445)}


# Hull and blocks

def high_bulwark(p, level, y0, y1, high, thick=0.016):
    """Bulwark round the bow on p.edge: starts at y0, reaches its full height at y1 and runs on to the stem."""
    def edge(y):
        return [float(np.interp(-y, [-q[1] for q in p.edge], [q[i] for q in p.edge])) for i in (0, 2)]
    low, tops = [], []
    for y in [y0, y1] + [q[1] for q in p.edge if q[1] < y1 - 0.03]:
        x, z = edge(y)
        f = min((y0 - y) / (y0 - y1), 1)
        low.append((x, y, z))
        tops.append((x + 0.030 * f, y - 0.02 * f, z + high * f + 0.001))
    for a, b, c, e in zip(low, low[1:], tops[1:], tops):
        for s in (1, -1):
            def put(ring, strip, rows):
                ring = [((s * max(q[0], 0.004), *q[1:]), p.sheet.uv(strip, q[1] * 0.12, t)) for q, t in zip(ring, rows)][::s]
                p.face([q[0] for q in ring], [q[1] for q in ring])

            def inner(q):
                return max(q[0] - thick, 0.004), *q[1:]
            put([b, a, e, c], "house_plain", (0.75, 0.75, 0.06, 0.06))
            put([inner(a), inner(b), inner(c), inner(e)], "house_plain", (0.75, 0.75, 0.06, 0.06))
            if level < 2:
                put([c, e, inner(e), inner(c)], "steel", (0.8, 0.8, 0.2, 0.2))
    (x, v, z), (u, w, h) = low[-1], tops[-1]
    p.bar((0, v + 0.016, z - 0.016), (0, w + 0.016, h + 0.002), 2 * x + 0.006, "steel", 0.044, width_b=2 * u + 0.006, caps=True)  # stem


def tower_block(p, ring, d, high, lean):
    """Block of two storeys of plating with one slope. Returns the outline of the roof and the walls from foot to roof."""
    share = 0.44
    waist, low = leaning_house(p, ring, d - 0.01, d - 0.01 + (high + 0.01) * share, [v * share for v in lean], top=None)
    top, up = leaning_house(p, waist, d - 0.01 + (high + 0.01) * share, d + high, [v * (1 - share) for v in lean])
    return top, [[a[0], a[1], b[2], b[3]] for a, b in zip(low, up)]


def hangar_side(p, level, wall, s):
    """Side of the hangar with the torpedo port. The port wall runs aft, the starboard wall forward."""
    middle = (wall[0][1] + wall[1][1]) / 2
    a, b = sorted(s * (y - middle) for y in TORPEDOES)
    hole = (a, b, 0.10, 0.245)
    cut_wall(p, wall, [hole])
    inside = recess(p, wall, hole, 0.13, back="dark")
    roller_door(p, level, wall, hole, 0.30, 5)
    x = (a + b) / 2
    if level:
        return
    for k, z in ((-1, 0.150), (1, 0.150)):
        drum(p, inside(x + s * 0.15, z, 0.075 + k * 0.027), inside(x - s * 0.17, z, 0.030 + k * 0.027), 0.025, "house_plain", "dark")
    for z in (0.086, 0.245):  # frame
        plate(p, wall, x, z, b - a + 0.028, 0.014, "steel")
    for q in (a - 0.007, b + 0.007):
        plate(p, wall, q, 0.10, 0.014, 0.145, "steel")
    door(p, wall, s * (3.26 - middle))
    door(p, wall, s * (2.44 - middle))
    louvres(p, wall, s * (3.14 - middle) - s * 0.01, 0.27, 0.12, 0.08, 1)


def door(p, wall, x, z=0.028):
    """Watertight door in its frame, with a lamp above it."""
    plate(p, wall, x, z, 0.084, 0.150, "steel", 0.006)
    plate(p, wall, x, z + 0.006, 0.070, 0.138, "gun", 0.011)
    plate(p, wall, x, z + 0.167, 0.030, 0.014, "lamp", 0.010)


def square_funnel(p, level, x, y, w, long, z0, z1, side):
    """Square casing with a dark rim and a bank of four uptakes; side is where its outer wall looks. Adds one place to p.smoke."""
    p.smoke = getattr(p, "smoke", []) + [(x, y + 0.05, z1 + 0.08)]
    neck, lean = z0 + (z1 - z0) * 0.80, [0.075, 0.020, -0.025, 0.020]
    ring = [(x - w / 2, y - long / 2), (x + w / 2, y - long / 2), (x + w / 2, y + long / 2), (x - w / 2, y + long / 2)]
    high, walls = leaning_house(p, ring, z0, neck, lean, top=None)
    if level == 2:
        return leaning_house(p, high, neck, z1, 0.0, "dark", "dark")
    band = grow(high, 0.012)
    loft(p, [(*q, neck) for q in high], [(*q, z1) for q in band], "dark")
    inner = grow(band, -0.024)
    loft(p, [(*q, z1) for q in band], [(*q, z1) for q in inner], "steel")
    loft(p, [(*q, z1) for q in inner], [(*q, z1 - 0.05) for q in inner], "dark")
    slab_top(p, inner, z1 - 0.05, "dark")
    (u0, v0), (u1, v1) = inner[0], inner[2]
    for i in range(2):
        for j in range(2):
            a, b = u0 + (u1 - u0) * (0.5 * i + 0.07), u0 + (u1 - u0) * (0.5 * i + 0.43)
            c, e = v0 + (v1 - v0) * (0.5 * j + 0.07), v0 + (v1 - v0) * (0.5 * j + 0.43)
            flue = [(a, c), (b, c), (b, e), (a, e)]
            up = [(u, v + 0.025, z1 + 0.055) for u, v in flue]
            loft(p, [(*q, z1 - 0.051) for q in flue], up, "steel" if level == 0 else "dark")
            if level:
                slab_top(p, [q[:2] for q in up], z1 + 0.055, "dark")
                continue
            lip = [(*q, z1 + 0.055) for q in tucked([q[:2] for q in up], 0.013)]
            loft(p, up, lip, "steel")
            slab_top(p, [q[:2] for q in lip], z1 + 0.055, "dark")
    if level:
        return
    tall = neck - z0
    louvres(p, walls[1 if side > 0 else 3], 0.02 * side, tall * 0.10, long * 0.70, tall * 0.34, 3)
    louvres(p, walls[1 if side > 0 else 3], 0.05 * side, tall * 0.62, long * 0.60, tall * 0.18, 1)
    louvres(p, walls[0], 0, tall * 0.55, w * 0.60, tall * 0.22, 1)
    plate(p, walls[2], side * 0.09, 0.0, 0.055, tall * 0.98, "mast", 0.006)


# Weapons and boats

def heavy_missiles(p, level, x, y, z, turn, long=0.92, up=17, r=0.062):
    """Two heavy missile canisters side by side on their rack, mouths to local -y; 0.27 broad."""
    p.at(x, y, z, turn)
    c = r * 1.08
    at, h = tilted(p, up), r + 0.03 + long / 2 * math.sin(math.radians(up))
    if level:
        p.bar(at(0, long / 2, 0, h), at(0, -long / 2, 0, h), 4.1 * r, "white", 2.0 * r, caps=True)
        if level == 1:
            p.box(-2 * c, -0.32 * long, 2 * c, -0.24 * long, -0.005, h + 0.05, "steel")
        return p.at()
    turns = [2 * math.pi * (k + 0.5) / 8 for k in range(8)]
    for u in (-c, c):
        rings = [[at(u + r * k * math.cos(a), -v * long, r * k * math.sin(a), h) for a in turns] for v, k in ((-0.5, 1), (0.41, 1), (0.5, 1.16))]
        for a, b, strip in zip(rings, rings[1:], ("white", "house_plain")):
            loft(p, a, b, strip)
        for ring, strip in ((rings[0][::-1], "steel"), (rings[-1], "white")):
            p.face(ring, [p.sheet.uv(strip, 0.01 * math.cos(a), 0.5 + 0.4 * math.sin(a)) for a in turns])
    for v in (-0.27, 0.27):  # clamps and legs
        q = v * long
        p.bar(at(-2.15 * c, q, 1.03 * r, h), at(2.15 * c, q, 1.03 * r, h), 0.030, "steel", 0.018, caps=True)
        for s in (-1, 1):
            top = at(s * 2.12 * c, q, r, h)
            p.bar((top[0], top[1] + 0.02, -0.005), top, 0.026, "steel")
    p.at()


def decoys(p, x, y, z, turn):
    """Four short decoy mortars in two rows, throwing towards local -y."""
    p.at(x, y, z, turn)
    p.box(-0.055, -0.050, 0.055, 0.055, -0.005, 0.030, "steel")
    for u in (-0.027, 0.027):
        for v, h in ((-0.022, 0.100), (0.026, 0.125)):
            p.bar((u, v, 0.025), (u, v - 0.045, h), 0.036, "dark", caps=True)
    p.at()


def lit_dish(p, level, x, y, z, r, turn):
    """Smaller illuminator: the plain guidance dish with a yoke and a feed."""
    guidance_dish(p, max(level, 1), x, y, z, r, turn, 8)
    if level == 0:
        p.at(x, y, z, turn)
        p.bar((0, -0.10 * r, 1.34 * r), (0, -0.90 * r, 1.46 * r), 0.020, "dark")
        p.at()


def stern_gun(p, level, x, y, z):
    """The gun of the bow once more, drawn as a part of the ship and trained aft."""
    p.at(x, y, z, 180)
    if level == 2:
        p.box(-0.10, -0.13, 0.10, 0.12, 0, 0.19, "house_plain")
    elif level:
        loft(p, [(u, v, 0) for u, v in corners(-0.145, 0.13, 0.21, 0.05, 0)], [(u, v, 0.19) for u, v in corners(-0.08, 0.11, 0.15, 0.04, 0)], "house_plain")
        slab_top(p, corners(-0.08, 0.11, 0.15, 0.04, 0), 0.19, "house_plain")
        p.bar((0, -0.10, 0.115), (0, -0.46, 0.140), 0.036, "steel", caps=True)
    else:
        rings = [mount_gun.outline(*row) for row in mount_gun.SHELL]
        for k, (a, b) in enumerate(zip(rings, rings[1:])):
            loft(p, a, b, "house_plain", (1 - k / 4, 0.75 - k / 4))
        slab_top(p, [q[:2] for q in rings[-1]], rings[-1][0][2], "house_plain")
        mount_gun.tube(p, ((-0.112, 0.036), (-0.166, 0.030), (-0.180, 0.0175)), "dark")
        end = mount_gun.tube(p, ((-0.160, 0.0185), (-0.236, 0.0170), (-0.242, 0.0128), (-0.460, 0.0118)), "steel")
        p.face(end, [p.sheet.uv("dark", 0.01 * i, 0.5) for i in range(6)])
    p.at()


def crane(p, level, x, y, z, turn, long=0.72):
    """Boat crane with a folding jib laid towards local -y."""
    p.at(x, y, z, turn)
    if level:
        p.box(-0.045, -0.045, 0.045, 0.045, -0.005, 0.30, "crane")
        p.bar((0, 0, 0.28), (0, -long, 0.33), 0.055, "crane", caps=True)
        return p.at()
    p.cylinder(0, 0, -0.005, 0.20, 0.052, 0.042, 8, "steel", 0.2, cap="steel")
    p.box(-0.045, -0.050, 0.045, 0.060, 0.20, 0.30, "crane", "steel")
    p.box(0.045, -0.040, 0.088, 0.035, 0.205, 0.300, "gun", "steel")  # cab
    p.bar((0, 0.02, 0.285), (0, -long * 0.62, 0.345), 0.050, "crane", 0.060, width_b=0.040, caps=True)
    p.bar((0, -long * 0.56, 0.345), (0, -long, 0.315), 0.034, "crane", 0.040, width_b=0.024, caps=True)
    p.bar((0, -0.045, 0.215), (0, -long * 0.36, 0.300), 0.024, "steel")
    p.bar((0, -long * 0.97, 0.315), (0, -long * 0.97, 0.235), 0.014, "dark")
    p.at()


def waist(p, level, z):
    """Boats, cranes and the vent house on the low house between the blocks."""
    if level == 2:
        p.box(-0.26, -0.75, 0.26, -0.10, z, z + 0.12, "dark", "house_plain")
        return
    crane(p, level, 0.0, 0.16, z, 0, 0.74)
    crane(p, level, 0.0, 0.62, z, 180, 0.30)
    for s in (-1, 1):
        if level:
            p.box(s * 0.18 - 0.075, -0.78, s * 0.18 + 0.075, -0.16, z + 0.02, z + 0.12, "house_plain", "white" if s > 0 else "dark")
    if level:
        return
    launch(p, 0.18, -0.46, z + 0.035, 0.66, 0.165, "orange")
    rigid_boat(p, 0, -0.18, -0.46, z + 0.030, 0.60)
    for y in (-0.64, -0.28):  # cradles
        p.box(-0.27, y - 0.014, 0.27, y + 0.014, z - 0.005, z + 0.050, "yellow")


# Gear

def fore_mast(p, d):
    """Platforms, flat aerials, yards, domes and navigation radars of the enclosed mast."""
    y0, y1 = -1.885, -1.86
    slab(p, corners(y0 - 0.17, y0 + 0.17, 0.33, 0.09, 0), d + 1.715, d + 1.732, "deck", "steel")
    slab(p, corners(y1 - 0.09, y1 + 0.09, 0.17, 0.05, 0), d + 2.076, d + 2.090, "deck", "steel")
    p.box(-0.075, -2.24, 0.075, -2.02, d + 1.30, d + 1.316, "steel", "deck")
    for v, h, half, k in ((-2.17, 1.316, 0.17, 0.040), (y0 - 0.12, 1.732, 0.11, 0.030)):  # navigation radars
        p.bar((0, v, d + h - 0.005), (0, v, d + h + 0.045), 0.034, "dark")
        p.bar((-half, v + 0.012, d + h + 0.062), (half, v - 0.012, d + h + 0.062), k, "white", k, caps=True)
    p.cylinder(0, y1, d + 2.088, d + 2.150, 0.050, 0.050, 10, "white", 0.2, cap="steel")
    for h, half, back in ((1.50, 0.46, 0.08), (1.86, 0.28, 0.04)):
        yard(p, y0 + 0.02, d + h, half, back=back)
        for s in (-1, 1):
            p.cylinder(s * half * 0.90, y0 + 0.02 + back * 0.90, d + h, d + h + 0.085, 0.028, 0.020, 6, "white", 0.1, cap="white")
            p.bar((s * half * 0.66, y0 + 0.02 + back * 0.66, d + h), (s * 0.05, y0 + 0.01, d + h - 0.13), 0.018, "steel")
            wire(p, (s * half * 0.95, y0 + 0.02 + back * 0.95, d + h), (s * 0.35, -1.76, d + 0.92) if h < 1.6 else (s * 0.23, y0 + 0.06, d + 1.50), 0.013, "dark")
    for s in (-1, 1):
        slab(p, [(s * u, v) for u, v in ((0.10, -1.98), (0.26, -1.96), (0.26, -1.84), (0.10, -1.82))], d + 1.250, d + 1.266, "deck", "steel")
        dome(p, 1, s * 0.200, -1.90, d + 1.264, 0.052)
        x = s * 0.172
        p.box(x - 0.040, -1.965, x + 0.040, -1.835, d + 1.045, d + 1.175, "house_plain", "steel")  # jammers
        x += s * 0.043
        p.panel([(x, -1.900 + s * v, d + h) for v, h in ((-0.050, 1.060), (0.050, 1.060), (0.050, 1.160), (-0.050, 1.160))], "radar")


def after_mast(p, d):
    """What hangs on the lattice mast: platforms, yard, dishes, warning receivers."""
    y = 1.94
    slab(p, corners(y - 0.17, y + 0.17, 0.34, 0.09, 0), d + 1.375, d + 1.392, "deck", "steel")
    yard(p, y, d + 1.60, 0.40, back=0.05)
    p.bar((0, y + 0.02, d + 1.83), (0, y + 0.07, d + 2.42), 0.028, "steel", width_b=0.014)
    for s in (-1, 1):
        p.cylinder(s * 0.36, y + 0.045, d + 1.60, d + 1.70, 0.030, 0.022, 6, "white", 0.1, cap="white")
        p.bar((s * 0.24, y + 0.03, d + 1.60), (s * 0.24, y + 0.03, d + 1.76), 0.016, "steel")
        p.bar((s * 0.27, y + 0.033, d + 1.60), (s * 0.09, y, d + 1.46), 0.018, "steel")
        wire(p, (s * 0.38, y + 0.048, d + 1.60), (s * 0.30, 1.80, d + 0.90), 0.013, "dark")
        wire(p, (s * 0.22, y, d + 1.60), (s * 0.20, -1.84, d + 1.87), 0.012, "dark")  # aerials between the masts
        dome(p, 1, s * 0.122, y + 0.03, d + 1.390, 0.044)


def roof_gear(p, d, bridge):
    """Decoys, rafts, aerials, lockers and rails on the blocks."""
    l1, l2, l3, hut = d + 0.72, d + 0.92, d + 0.90, d + 0.42
    for s in (-1, 1):
        decoys(p, s * 0.50, -2.06, l2, -s * 70)
        decoys(p, s * 0.47, 1.43, l3, -s * 90)
        raft_drums(p, s * 0.49, 2.52, hut, s, 2)
        whip(p, s * 0.50, -1.76, l2, 0.70, (s * 0.12, 0.06))
        whip(p, s * 0.52, 3.12, hut, 0.70, (s * 0.16, 0.05))
        whip(p, s * 0.30, -2.42, bridge - 0.142, 0.50, (s * 0.06, 0.06))
        dome(p, 1, s * 0.32, -2.76, bridge - 0.146, 0.046)  # sights
        p.box(s * 0.30 - 0.05, -2.66, s * 0.30 + 0.05, -2.56, bridge - 0.146, bridge - 0.085, "gun", "steel")
        p.bar((s * 0.635, -2.90, d + 1.005), (s * 0.635, -2.82, d + 1.005), 0.050, "lamp", caps=True)  # signal lamp on the wing's shield
        railing(p, [(s * 0.550, 3.16, hut), (s * 0.550, 3.38, hut), (0, 3.38, hut)], 0.070, 0.27, 1)
    leaning_house(p, [(-0.30, 3.22), (-0.10, 3.22), (-0.10, 3.375), (-0.30, 3.375)], hut - 0.004, hut + 0.11, 0.010, "bridge", dense=1.4)  # landing control


def wall_gear(p, walls, house, after):
    """Doors, louvres and lockers on the walls of both blocks."""
    for i, s in ((2, 1), (4, -1)):
        door(p, walls[i], -s * 0.40)
        door(p, walls[i], s * 0.42)
        louvres(p, walls[i], s * 0.36, 0.44, 0.24, 0.20, 2)
        plate(p, walls[i], -s * 0.12, 0.20, 0.15, 0.11, "steel", 0.007)
        door(p, after[i], -s * 0.38)
        louvres(p, after[i], -s * 0.33, 0.44, 0.20, 0.26, 2)
        plate(p, after[i], s * 0.16, 0.18, 0.18, 0.12, "steel", 0.007)
    for i, s in ((1, 1), (3, -1)):
        louvres(p, house[i], 0, 0.36, 0.60, 0.24, 3)
        door(p, house[i], s * 0.34)
    door(p, house[2], 0.22, 0.27)
    louvres(p, house[2], -0.12, 0.38, 0.28, 0.22, 2)
    for x in (-0.20, 0.20):
        louvres(p, after[0], x, 0.42, 0.30, 0.30, 3)
    door(p, after[0], 0.0, 0.27)


def deck_gear(p, d):
    """Anchors, capstans, breakwaters, bollards, hatches, rails, ports in the transom."""
    def on_deck(y):
        return d + p.rise(y)

    def rim(y):
        return float(np.interp(-y, [-q[1] for q in p.edge], [q[0] for q in p.edge])) - 0.016
    for s in (-1, 1):
        flip = np.array((s, 1, 1))
        a, b = p.side(-5.75, 0.80, 0.012), p.side(-5.75, 0.60, 0.018)  # anchor
        p.bar(a * flip, b * flip, 0.038, "dark", caps=True)
        for w in (-1, 1):
            p.bar(b * flip, p.side(-5.75 + w * 0.090, 0.69, 0.022) * flip, 0.044, "dark", width_b=0.020, caps=True)
        h = on_deck(-5.80)
        p.cylinder(s * 0.115, -5.80, h - 0.02, h + 0.065, 0.040, 0.048, 8, "dark", 0.2, cap="steel")  # capstan
        q = [(s * u, v, on_deck(v) + 0.006) for u, v in ((0.115, -5.84), (0.17, -6.02))]  # chain
        p.bar(*q, 0.030, "mast", 0.018)
        a, b = on_deck(-5.52) - 0.012, on_deck(-5.38) - 0.012  # breakwater
        thin(p, [(0, -5.52, a), (s * 0.38, -5.38, b), (s * 0.38, -5.41, b + 0.085), (0, -5.56, a + 0.095)], "house_plain")
        for x, y in ((0.20, -5.66), (0.50, 6.50)):
            bollards(p, s * x, y, on_deck(y))
        for x, y, w, l in ((0.30, -4.66, 0.06, 0.07), (0.36, -3.40, 0.07, 0.07), (0.36, 6.28, 0.06, 0.07)):  # hatches
            h = on_deck(y)
            p.box(s * x - w, y - l, s * x + w, y + l, h - 0.02, h + 0.024, "steel", "house_plain")
        railing(p, [(s * rim(y), float(y), DECK + p.rise(y) - 0.006) for y in np.linspace(-4.28, -1.74, 5)], 0.085, 0.70)
        railing(p, [(s * rim(y), y, DECK - 0.006) for y in (4.92, 6.10, 6.67)] + [(0, 6.67, DECK - 0.03)], 0.080, 0.55)
        p.bar((s * 0.52, 5.55, d + 0.055), (s * 0.40, 5.55, d + 0.055), 0.07, "raft")  # hawser reels
        for y in (0.40, 2.70):  # doors for pilots and stores in the hull
            wall = [p.side(v, k) * flip for v, k in ((y - s * 0.2, 0.42), (y + s * 0.2, 0.42), (y + s * 0.2, 0.73), (y - s * 0.2, 0.73))]
            plate(p, wall, 0, 0.014, 0.170, 0.142, "steel", 0.006)
            plate(p, wall, 0, 0.022, 0.152, 0.126, "house_plain", 0.011)
    h = p.edge[-1][2] + 0.15
    p.bar((0, -6.50, on_deck(-6.50) - 0.01), (0, -6.55, h + 0.22), 0.020, "steel", width_b=0.013)  # jackstaff
