"""The model destroyer_modern, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *
from models.carrier_super import corners, deck_helicopter, point_gun
from models.destroyer_missile import chaff_launcher, clipper_hull, guidance_dish, mirrored_ring, tilted, whip

STERN, STEM, WIDE, DECK, UNDER = 4.70, -4.78, 1.12, 0.52, (0.05, 0.52)
# Half breadth: 0 stern to 1 bow, share of the full breadth on deck and on the water
FULL = ((0, 0.80, 0.68), (0.05, 0.83, 0.73), (0.11, 0.865, 0.78), (0.19, 0.905, 0.84), (0.27, 0.985, 0.90), (0.42, 1, 0.915), (0.54, 1, 0.88), (0.64, 0.99, 0.79),
        (0.71, 0.96, 0.66), (0.77, 0.905, 0.51), (0.83, 0.81, 0.35), (0.88, 0.685, 0.225), (0.92, 0.535, 0.135), (0.955, 0.35, 0.07), (0.982, 0.165, 0.03), (1, 0.03, 0.012))
LINES = (FULL, tuple(FULL[i] for i in range(16) if i not in (1, 5)), tuple(FULL[i] for i in (0, 3, 6, 8, 10, 12, 13, 15)))
BOATS, TORPEDOES = (-0.50, 0.16), (0.98, 1.36)  # openings in the ship's side, from y to y


def build(sheet, level):
    """Air defence ship of 1990 to 2046: flared hull, walls that lean inwards, four fixed radar faces, closed mast, hangar aft."""
    p = docks.Part(sheet)
    near, mid = level == 0, level < 2
    d = clipper_hull(p, level, STERN, STEM, WIDE, DECK, 0.28, LINES[level], UNDER, "side_plain")
    raise_deck(p)
    l1, l2, l3 = d + 0.36, d + 0.72, d + 0.88
    bulwark(p, level, -3.72, 0.060)

    # Forward deckhouse with a radar on every corner, bridge on top
    top, walls = leaning_house(p, mirrored_ring((0.17, -2.07), (0.508, -1.732), (0.508, -1.04), (0.258, -0.79)), d - 0.01, l2, [0.16] + [0.122] * 7)
    for i, size, k in ((1, 0.315, 0), (7, 0.315, 1), (3, 0.225, 2), (5, 0.225, 3)):
        radar_panel(p, level, walls[i], 0, 0.52 if size > 0.3 else 0.565, size, size * 1.04, k)
    a, b = top[1], top[2]
    roof, _ = leaning_house(p, tucked(mirrored_ring(a, b, (b[0], -1.32)), 0.005), l2 - 0.002, l3, 0.022, "bridge", dense=1.35)
    if mid:
        slab(p, grow(roof, 0.012), l3 - 0.004, l3 + 0.014, "deck", "steel")
    house = mirrored_ring((0.10, -2.46), (0.19, -2.36), (0.235, -1.86))
    leaning_house(p, house, d, d + 0.27, 0.025, skip=(3,))

    # Long house up to the hangar
    _, walls = leaning_house(p, mirrored_ring((0.502, -1.10), (0.502, 2.66), (0.43, 2.74)), d - 0.01, l1, [0, 0.0617, 0.05, 0.03, 0.05, 0.0617], skip=(0, 1, 3, 5) if mid else (0,))
    if mid:
        for s, wall in ((1, walls[1]), (-1, walls[5])):
            ship_side(p, level, wall, s)
        hangar(p, level, walls[3], 0.355, 0.27, (0.42, 0.80), 0.50)
    cell_block(p, level, -0.26, 1.73, 0.26, 2.25, l1)
    cell_block(p, level, -0.26, -3.05, 0.26, -2.53, d + p.rise(-3.05))
    for y in (-0.16, 1.10):
        funnel_group(p, level, y, 0.62, 0.50, l1 - 0.005, d + 0.80, 0.07, 0.24, (3, 2)[y > 0])
    leaning_house(p, mirrored_ring((0.17, 1.38), (0.17, 1.62), (0.12, 1.67)), l1 - 0.005, l1 + 0.13, 0.02)
    guidance_dish(p, level, 0, 1.53, l1 + 0.13, 0.085, 180, 10)
    guidance_dish(p, level, 0, -1.60, l3 + (0.012 if mid else 0), 0.070, 0, 10)
    for y, s in ((0.50, 1), (0.71, -1)):
        ship_missiles(p, level, -s * 0.02, y, l1, 90 * s)

    # Mast
    y = closed_mast(p, level, 0, -1.10, l2 - 0.005, d + 1.28, (0.33, 0.36), (0.16, 0.18), 0.05)
    y = closed_mast(p, level, 0, y, d + 1.27, d + 1.60, (0.125, 0.14), (0.07, 0.08), 0.02)
    p.bar((0, y, d + 1.59), (0, y + 0.01, d + 1.78), 0.046 if mid else 0.06, "steel", width_b=0.026)
    if mid:
        point_gun(p, level, 0, -2.28, d + 0.27, 0)
        point_gun(p, level, 0, 2.50, l1, 180)
        h = d + p.rise(-3.55)
        p.cylinder(0, -3.55, h - 0.03, h + 0.032, 0.17, 0.165, (16, 8)[level], "steel", 0.4, cap="deck")
        for s in (-1, 1):
            dome(p, level or 1, s * 0.285, -1.10, l2 - 0.005, 0.062)
            dome(p, level or 1, s * 0.355, 1.52, l1 - 0.005, 0.055)
        landing_pad(p, level, 2.80, 4.44, 0.462, 0.410, d, 3.60, 0.29)
    deck_helicopter(p, level, 0, 3.58, d + (0.006 if mid else 0), 0, size=0.74)
    if level == 1:
        for v, h in ((-2.28, d + 0.27), (2.50, l1)):  # neck of the close-in guns
            p.box(-0.034, v - 0.034, 0.034, v + 0.034, h + 0.05, h + 0.108, "house_plain")
        for h, half in ((1.16, 0.38), (1.44, 0.26)):
            p.bar((-half, -1.03, d + h), (half, -1.03, d + h), 0.034, "steel", caps=True)
        for s in (-1, 1):
            for v in (0.095, 2.095):
                p.bar((s * 0.395, v - 0.13, l1 + 0.030), (s * 0.395, v + 0.13, l1 + 0.030), 0.068, "white", caps=True)
    if near:
        mast_gear(p, d, l2)
        top_gear(p, l1, l2, l3, d)
        deck_gear(p, d)
        for s in (-1, 1):
            side_nets(p, 2.86, 4.40, s)
    return p, {"gun_fore": (0, -3.55, d + 0.032), "missile_fore": (0.136, -2.88, d + 0.015), "missile_aft": (0.136, 1.90, d + 0.385)}


# Pieces other modern ships could use. A wall is a list of four points: foot left and right, head right and left, seen from outside

def tucked(ring, lean):
    """Outline (anticlockwise) with its edges moved inwards, by one distance or by one for each edge; edge i starts at point i."""
    n = len(ring)
    lean = [lean] * n if isinstance(lean, (int, float)) else lean
    way = [np.subtract(ring[(i + 1) % n], ring[i]) for i in range(n)]
    way = [np.array((-v[1], v[0])) / np.hypot(*v) for v in way]
    return [tuple(float(v) for v in np.linalg.solve([way[i - 1], way[i]], [way[i - 1] @ ring[i] + lean[i - 1], way[i] @ ring[i] + lean[i]])) for i in range(n)]


def leaning_house(p, ring, z0, z1, lean, side="house_plain", top="deck", skip=(), dense=1.0):
    """Deckhouse of any outline whose walls lean inwards by lean (one distance or one for each edge). skip lists walls that
    are not drawn, top None leaves out the roof. Returns the outline of the roof and the list of walls."""
    high, n = tucked(ring, lean), len(ring)
    walls = [[(*ring[i], z0), (*ring[(i + 1) % n], z0), (*high[(i + 1) % n], z1), (*high[i], z1)] for i in range(n)]
    at, scale = 0.0, dense * p.sheet.strips[side][1] / p.sheet.size / (z1 - z0)
    for i, wall in enumerate(walls):
        long = math.dist(wall[0], wall[1]) * scale
        cut = (long - math.dist(wall[2], wall[3]) * scale) / 2
        if i not in skip:
            p.face(wall, [p.sheet.uv(side, s, t) for s, t in ((at, 1), (at + long, 1), (at + long - cut, 0), (at + cut, 0))])
        at += long
    if top:
        slab_top(p, high, z1, top)
    return high, walls


def on_wall(wall):
    """at(x, z, out): point of a wall, x from the middle of its foot to the right, z up along it, out in front of it."""
    a, b, c, e = (np.array(q, float) for q in wall)
    along = (b - a) / np.linalg.norm(b - a)
    n = np.cross(along, (c + e) / 2 - (a + b) / 2)
    n /= np.linalg.norm(n)
    up, foot = np.cross(n, along), (a + b) / 2
    return lambda x, z, out=0.0: foot + along * x + up * z + n * out


def plate(p, wall, x, z, w, h, strip, out=0.008, rows=1):
    """Flat piece on a wall, its middle at x and its foot at z; the strip is repeated upwards rows times."""
    at = on_wall(wall)
    for k in range(rows):
        lo, hi = z + h * k / rows, z + h * (k + 1) / rows
        p.panel([at(x - w / 2, lo, out), at(x + w / 2, lo, out), at(x + w / 2, hi, out), at(x - w / 2, hi, out)], strip)


def louvres(p, wall, x, z, w, h, rows=2):
    """Air intake in its frame. 4 + 2 triangles for each row of slats."""
    plate(p, wall, x, z - 0.012, w + 0.024, h + 0.024, "steel", 0.007)
    plate(p, wall, x, z, w, h, "grille", 0.014, rows)


def radar_panel(p, level, wall, x, z, wide, high, k=0):
    """Fixed eight-sided radar face with a bevelled frame; x and z are its middle, k (0 to 7) picks the picture."""
    at, uv = on_wall(wall), p.sheet.uv
    shape = [(-0.55, -1), (0.55, -1), (1, -0.55), (1, 0.55), (0.55, 1), (-0.55, 1), (-1, 0.55), (-1, -0.55)]

    def ring(size, out):
        return [tuple(at(x + u * wide / 2 * size, z + v * high / 2 * size, out)) for u, v in shape]
    if level == 0:
        loft(p, ring(1.13, 0.0), ring(1.08, 0.016), "house_plain", (0.9, 0.6))
        loft(p, ring(1.08, 0.016), ring(1.0, 0.016), "steel", (0.6, 0.4))
        loft(p, ring(1.0, 0.016), ring(1.0, 0.026), "dark")
    elif level == 1:
        loft(p, ring(1.0, 0.0), ring(1.0, 0.018), "steel")
    p.face(ring(1.0, 0.026 if level == 0 else 0.018), [uv("array", 1 / 16 + k / 8 + u * 58 / 2048, 0.495 - v * 0.395) for u, v in shape])


def cut_wall(p, wall, holes, strip="house_plain"):
    """Wall with openings (x0, x1, z0, z1) as in on_wall, given from left to right."""
    at, uv = on_wall(wall), p.sheet.uv
    a, b, c, e = (np.array(q, float) for q in wall)
    half, tall = np.linalg.norm(b - a) / 2, np.linalg.norm((c + e) / 2 - (a + b) / 2)
    along = (b - a) / (2 * half)
    scale = p.sheet.strips[strip][1] / p.sheet.size / tall

    def piece(*ring):
        p.face([at(*q) for q in ring], [uv(strip, x * scale, 1 - z / tall) for x, z in ring])
    left = (-half, float((e - (a + b) / 2) @ along))
    for x0, x1, z0, z1 in list(holes) + [(half, float((c - (a + b) / 2) @ along), None, None)]:
        if z0 is None:
            piece((left[0], 0), (x0, 0), (x1, tall), (left[1], tall))
            continue
        piece((left[0], 0), (x0, 0), (x0, tall), (left[1], tall))
        piece((x0, z1), (x1, z1), (x1, tall), (x0, tall))
        if z0 > 0:
            piece((x0, 0), (x1, 0), (x1, z0), (x0, z0))
        left = (x1, x1)


def recess(p, wall, hole, deep, side="house_plain", back="house", floor="nonskid"):
    """Room behind an opening of cut_wall. Returns inside(x, z, depth), a point in it."""
    at, (x0, x1, z0, z1) = on_wall(wall), hole
    n = at(0, 0, 1) - at(0, 0, 0)
    n = np.array((n[0], n[1], 0)) / math.hypot(n[0], n[1])

    def inside(x, z, depth):
        return at(x, z) - n * depth
    f, g = ([inside(x, z, v) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))] for v in (0, deep))
    p.panel(g, back)
    p.panel([f[0], f[1], g[1], g[0]], floor)
    p.panel([g[3], g[2], f[2], f[3]], "dark")
    p.panel([f[0], g[0], g[3], f[3]], side)
    p.panel([g[1], f[1], f[2], g[2]], side)
    return inside


def roller_door(p, level, wall, hole, down, slats=5, inset=0.018):
    """Slatted door in an opening, let down by the share down (0 to 1), with a striped lower edge."""
    x0, x1, z0, z1 = hole
    foot = z1 - (z1 - z0) * down
    plate(p, wall, (x0 + x1) / 2, foot, x1 - x0, z1 - foot, "composite", -inset, max(round(slats * down), 1) if level == 0 else 1)
    if level == 0 and down < 1:
        plate(p, wall, (x0 + x1) / 2, foot, x1 - x0, 0.016, "hazard", 0.006 - inset)


def rigid_boat(p, level, x, y, z, long=0.48, turn=0):
    """Fast boat with an inflated collar, bow to local -y, keel on z; 0.36 of its length wide."""
    p.at(x, y, z, turn)
    a, r = long * 0.14, long * 0.085
    if level:
        p.bar((0, long / 2, r), (0, -long / 2, r * 1.3), a * 2 + r, "dark", r * 1.6, width_b=0.03, caps=True)
        return p.at()
    p.bar((0, long * 0.46, r * 0.9), (0, -long * 0.36, r * 1.1), a * 1.7, "steel", r, width_b=a * 0.9, caps=True)
    for s in (-1, 1):
        p.bar((s * a, long / 2, r * 1.5), (s * a, -long * 0.18, r * 1.6), r, "dark", caps=True)
        p.bar((s * a, -long * 0.17, r * 1.6), (0, -long / 2, r * 2.0), r, "dark", width_b=r * 0.7, caps=True)
    p.box(-a * 0.45, -long * 0.06, a * 0.45, long * 0.08, r, r * 3.6, "house_plain", "canopy")
    p.box(-a * 0.5, long * 0.20, a * 0.5, long * 0.32, r, r * 2.4, "orange")
    p.box(-a * 0.35, long * 0.44, a * 0.35, long * 0.53, r, r * 3.0, "dark")
    p.at()


def boat_recess(p, level, wall, hole, deep=0.17, down=0.3):
    """Boat in its bay behind an opening of cut_wall, under a roller door."""
    inside = recess(p, wall, hole, deep)
    roller_door(p, level, wall, hole, down)
    x0, x1, z0, z1 = hole
    long = min(0.80 * (x1 - x0), 2.6 * deep)
    q, way = inside((x0 + x1) / 2, z0, deep * 0.44), inside(1, 0, 0) - inside(0, 0, 0)
    turn = math.degrees(math.atan2(way[1], way[0])) + 90
    turn += 180 * (math.cos(math.radians(turn)) < 0)  # bow forward
    rigid_boat(p, level, q[0], q[1], q[2] + 0.022, long, turn)
    if level == 0:
        for t in (-0.28, 0.28):  # cradle and falls
            a, b = inside((x0 + x1) / 2 + t * long, z0, deep * 0.12), inside((x0 + x1) / 2 + t * long, z0, deep * 0.80)
            p.bar(a + (0, 0, 0.012), b + (0, 0, 0.012), 0.022, "yellow")
            p.bar(b + (0, 0, 0.01), inside((x0 + x1) / 2 + t * long, z1, deep * 0.80), 0.022, "steel")


def hangar(p, level, wall, wide, high, down=(0.5, 0.8), deep=0.5, gap=0.05):
    """After wall of a deckhouse with two hangar doors, wide x high, let down by the shares down (left and right one)."""
    holes = [(-gap / 2 - wide, -gap / 2, 0.012, high), (gap / 2, gap / 2 + wide, 0.012, high)]
    cut_wall(p, wall, holes)
    for hole, share in zip(holes, down):
        recess(p, wall, hole, deep, back="house" if level == 0 else "dark")
        roller_door(p, level, wall, hole, share, 7)
        if level == 0:
            for x in hole[:2]:
                plate(p, wall, x, 0.012, 0.018, high - 0.006, "steel", 0.008)
            plate(p, wall, (hole[0] + hole[1]) / 2, high, wide + 0.018, 0.018, "hazard", 0.010)


def closed_mast(p, level, x, y, z0, z1, foot, head, rake=0.0, side="house_plain"):
    """Plated mast with cut corners. foot and head are (breadth, length), rake how far the head stands aft. Returns y of the head."""
    def ring(size, v, z):
        w, long = size
        flat = [(x - w / 2, v - long / 2), (x + w / 2, v - long / 2), (x + w / 2, v + long / 2), (x - w / 2, v + long / 2)] if level == 2 else corners(v - long / 2, v + long / 2, w, min(size) * 0.26, x)
        return [(*q, z) for q in flat]
    loft(p, ring(foot, y, z0), ring(head, y + rake, z1), side)
    slab_top(p, [q[:2] for q in ring(head, y + rake, z1)], z1, "deck")
    return y + rake


def funnel_group(p, level, y, w, long, z0, z1, rake=0.07, intake=0.25, uptakes=2, x=0.0):
    """Broad stack with a dark rim and uptakes side by side, behind a lower intake house (intake is its length) with louvres.
    Its foot reaches from y - long / 2 - intake to y + long / 2. Adds one place to p.smoke."""
    p.smoke = getattr(p, "smoke", []) + [(x, y + rake, z1 + 0.06)]
    tall, front, back, cut = z1 - z0, y - long / 2, y + long / 2, w * 0.16
    neck, low = z0 + tall * 0.80, z0 + tall * 0.58
    lean = [rake + 0.02, 0.7 * rake + 0.04, 0.05, 0.015, -0.02, 0.015, 0.05, 0.7 * rake + 0.04]
    ring = corners(front, back, w, cut, x) if level < 2 else [(x - w / 2, front), (x + w / 2, front), (x + w / 2, back), (x - w / 2, back)]
    if level == 2:
        high, _ = leaning_house(p, ring, z0, neck, [rake, 0.05, -0.02, 0.05], top=None)
        leaning_house(p, high, neck, z1, 0.0, "dark", "dark")
        leaning_house(p, [(x - w * 0.46, front - intake), (x + w * 0.46, front - intake), (x + w * 0.46, front + 0.05), (x - w * 0.46, front + 0.05)], z0, low, [0.05, 0.03, 0, 0.03])
        return
    high, walls = leaning_house(p, ring, z0, neck, lean, top=None)
    rim, _ = leaning_house(p, high, neck, z1, [v * 0.25 for v in lean], "dark", None)
    inner = tucked(rim, 0.018)
    loft(p, [(*q, z1) for q in rim], [(*q, z1) for q in inner], "steel")
    loft(p, [(*q, z1) for q in inner], [(*q, z1 - 0.035) for q in inner], "dark")
    slab_top(p, inner, z1 - 0.035, "dark")
    u0, u1 = (f(q[0] for q in inner) for f in (min, max))
    v0, v1 = (f(q[1] for q in inner) for f in (min, max))
    step = (u1 - u0) / uptakes
    for k in range(uptakes):
        a, b, c, e = u0 + (k + 0.16) * step, u0 + (k + 0.84) * step, v0 + 0.16 * (v1 - v0), v0 + 0.84 * (v1 - v0)
        flue = corners(c, e, b - a, (b - a) * 0.28, (a + b) / 2) if level == 0 else [(a, c), (b, c), (b, e), (a, e)]
        loft(p, [(*q, z1 - 0.036) for q in flue], [(q[0], q[1] + 0.02, z1 + 0.030) for q in flue], "steel" if level == 0 else "dark")
        if level:
            slab_top(p, [(u, v + 0.02) for u, v in flue], z1 + 0.030, "dark")
        else:  # mouth
            lip = [(u, v + 0.02) for u, v in tucked(flue, 0.012)]
            loft(p, [(q[0], q[1] + 0.02, z1 + 0.030) for q in flue], [(*q, z1 + 0.030) for q in lip], "dark")
            loft(p, [(*q, z1 + 0.030) for q in lip], [(*q, z1 + 0.004) for q in lip], "dark")
            slab_top(p, lip, z1 + 0.004, "dark")
    house = [(x - w * 0.36, front - intake), (x + w * 0.36, front - intake), (x + w * 0.49, front - intake + w * 0.13), (x + w * 0.49, front + cut + 0.05), (x - w * 0.49, front + cut + 0.05), (x - w * 0.49, front - intake + w * 0.13)]
    _, sides = leaning_house(p, house, z0, low, [0.05, 0.045, 0.04, 0, 0.04, 0.045], skip=(3,))
    for i, s in ((2, 1), (5, -1)):
        size = -s * 0.075, 0.050, (intake + 0.10 - w * 0.13) * 0.66, (low - z0) * 0.62
        louvres(p, sides[i], *size) if level == 0 else plate(p, sides[i], *size, "grille", 0.012)
    if level == 0:
        louvres(p, sides[0], 0, 0.050, w * 0.50, (low - z0) * 0.62)
        for i, s in ((2, 1), (6, -1)):
            louvres(p, walls[i], s * 0.02, tall * 0.50, (long - 2 * cut) * 0.62, tall * 0.18, 1)
            plate(p, walls[i], -s * 0.05, tall * 0.08, 0.055, tall * 0.28, "steel")


def ship_missiles(p, level, x, y, z, turn, long=0.50, up=17, r=0.036):
    """Four slanted anti-ship missile tubes on their frame, mouths to local -y; about 0.17 broad."""
    p.at(x, y, z, turn)
    at, h, c = tilted(p, up), 0.050 + long * 0.5 * math.sin(math.radians(up)), r * 1.12
    if level:
        p.bar(at(0, long / 2, 0.8 * c, h), at(0, -long / 2, 0.8 * c, h), 4.1 * r, "white", 4 * r, caps=True)
        return p.at()
    for u in (-c, c):
        for w in (0, 2 * c):
            drum(p, at(u, long / 2, w, h), at(u, -long / 2, w, h), r, "canister", "white", 8)
    for v in (-0.30, 0.26):
        v *= long
        for w in (-c, 3 * c):  # clamps
            p.bar(at(-2.15 * c, v, w, h), at(2.15 * c, v, w, h), 0.026, "steel", 0.014, caps=True)
        for s in (-1, 1):
            q = at(s * 2.1 * c, v, 3 * c, h)
            p.bar((q[0], q[1] - 0.004, -0.005), q, 0.018, "steel")
            p.bar((q[0], q[1] + 0.09, -0.005), at(s * 2.1 * c, v, c, h), 0.014, "steel")
    p.box(-2.3 * c, -0.34 * long, 2.3 * c, 0.40 * long, -0.005, 0.014, "steel", "deck")
    p.at()


def cell_block(p, level, x0, y0, x1, y1, z, lanes=3):
    """Vertical launch cells: lanes of two rows along the ship on a raised frame. Tells the export where the hatches lie."""
    top, step = z + 0.022, (x1 - x0) / lanes
    p.plates = getattr(p, "plates", []) + [(x0, y0, x1, y1, top)]
    slab_low = z - 0.08
    if level == 2:
        return p.box(x0, y0, x1, y1, slab_low, top, "steel", "cells")
    p.box(x0 - 0.022, y0 - 0.022, x1 + 0.022, y1 + 0.022, slab_low, top - 0.006, "steel", "deck")
    for k in range(lanes):
        a, b = x0 + k * step + 0.006, x0 + (k + 1) * step - 0.006
        n = max(round((y1 - y0) / (b - a) / 0.8), 1) / 32
        p.face([(b, y0, top), (b, y1, top), (a, y1, top), (a, y0, top)], [p.sheet.uv("cells", *q) for q in ((0, 1), (n, 1), (n, 0), (0, 0))])
        if level == 0:
            for (u, v), (s, t) in (((a, y0), (b, y0)), ((b, y0), (b, y1)), ((b, y1), (a, y1)), ((a, y1), (a, y0))):
                p.wall_of((u, v), (s, t), top - 0.008, top, "dark")


def landing_pad(p, level, y0, y1, wide0, wide1, z, y, r):
    """Coating and marks on a level deck: from y0 (half breadth wide0) to y1 (wide1), touch-down circle at y."""
    ring, h = [(-wide0, y0), (wide0, y0), (wide1, y1), (-wide1, y1)], z + 0.006
    p.face([(*q, h) for q in ring], [p.sheet.uv("nonskid", q[1] * 0.02, 0.5 + q[0] * 0.95) for q in ring])
    n, h = (24, 8)[level], h + (0.006 if level == 0 else 0.010)
    turns = [2 * math.pi * k / n for k in range(n + 1)]
    for a, b in zip(turns, turns[1:]):
        p.panel([(q * math.cos(t), y + q * math.sin(t), h) for q, t in ((r, a), (r, b), (r - 0.026, b), (r - 0.026, a))], "white")
    if level:
        return
    for s in (-1, 1):
        line(p, (s * (wide0 - 0.02), y0 + 0.02), (s * (wide1 - 0.02), y1 - 0.02), h, 0.018)
        line(p, (s * 0.030, y0), (s * 0.030, y1 - 0.12), h + 0.002, 0.014, "dark")  # rails of the hauling gear
        line(p, (s * 0.10, y), (s * (r - 0.03), y), h + 0.001, 0.018)
        line(p, (s * 0.05, y0 + 0.03), (s * (wide0 - 0.10), y1 - 0.36), h + 0.004, 0.016, dash=0.09)  # approach lines
    line(p, (-wide1 + 0.03, y1 - 0.04), (wide1 - 0.03, y1 - 0.04), h, 0.020)
    line(p, (-wide0 + 0.03, y0 + 0.10), (wide0 - 0.03, y0 + 0.10), h + 0.001, 0.022, "yellow")
    line(p, (0, y - r + 0.02), (0, y - 0.10), h + 0.005, 0.018)
    line(p, (0, y + 0.10), (0, y1 - 0.04), h + 0.005, 0.018)
    p.box(-0.055, y - 0.06, 0.055, y + 0.06, h, h + 0.006, "dark", "grille")


def side_nets(p, y0, y1, s, fields=5, out=0.056):
    """Safety nets of a landing deck folded down over the side s; the edge of the deck comes from p.edge."""
    def edge(y):
        return [float(np.interp(-y, [-q[1] for q in p.edge], [q[i] for q in p.edge])) for i in (0, 2)]
    for k in range(fields):
        a, b = y0 + (y1 - y0) * k / fields + 0.012, y0 + (y1 - y0) * (k + 1) / fields - 0.012
        (xa, za), (xb, zb) = edge(a), edge(b)
        quad = [(s * (xa - 0.004), a, za - 0.012), (s * (xb - 0.004), b, zb - 0.012), (s * (xb + out), b, zb - 0.030), (s * (xa + out), a, za - 0.030)]
        thin(p, quad, "net")
        for q, w in ((0, 3), (3, 2)):
            p.bar(quad[q], quad[w], 0.017, "steel")


def raise_deck(p, low=0.035):
    """After clipper_hull on a strongly raked bow: lift the sunk deck towards the stem, where it would show in front of the plating."""
    for (_, y, z), k in zip(p.edge[:-4:-1], (0.92, 0.66, 0.36)):
        p.verts = [(*q[:2], q[2] + low * k) if abs(q[1] - y) < 1e-6 and abs(q[2] - z + low) < 1e-6 else q for q in p.verts]


def bulwark(p, level, y, high, thick=0.014):
    """Low plating round the bow on p.edge, rising from nothing at y to its full height."""
    path = [(float(np.interp(-y, [-q[1] for q in p.edge], [q[0] for q in p.edge])), y, DECK + p.rise(y))] + [q for q in p.edge if q[1] < y - 0.02]
    tops = [(x + 0.012 * min((y - v) / 0.35, 1), v, z + high * min((y - v) / 0.35, 1) + 0.001) for x, v, z in path]
    for (a, b), (c, e) in zip(zip(path, path[1:]), zip(tops, tops[1:])):
        for s in (1, -1):
            def put(ring, strip):
                ring = [((s * max(q[0], 0.004), *q[1:]), p.sheet.uv(strip, q[1] * 0.12, t)) for q, t in zip(ring, (0.40, 0.40, 0.06, 0.06))][::s]
                p.face([q[0] for q in ring], [q[1] for q in ring])

            def inner(q):
                return max(q[0] - thick, 0.004), *q[1:]
            put([b, a, c, e], "house_plain")
            if level < 2:
                put([inner(a), inner(b), inner(e), inner(c)], "house_plain")
                put([e, c, inner(c), inner(e)], "steel")
            else:
                put([a, b, e, c], "house_plain")
    (x, v, z), (u, w, h) = path[-1], tops[-1]
    p.bar((0, v + 0.012, z - 0.012), (0, w + 0.012, h + 0.002), 2 * x + 0.004, "steel", 0.034, width_b=2 * u + 0.004, caps=True)  # stem


# Gear of this ship

def ship_side(p, level, wall, s):
    """Side of the long house: boat bay, torpedo port, doors and air intakes. Port walls run aft, starboard walls forward."""
    middle = (wall[0][1] + wall[1][1]) / 2

    def span(y0, y1, z0, z1):
        a, b = sorted((s * (y0 - middle), s * (y1 - middle)))
        return a, b, z0, z1
    boats, tubes = span(*BOATS, 0.045, 0.255), span(*TORPEDOES, 0.10, 0.225)
    cut_wall(p, wall, sorted((boats, tubes)))
    boat_recess(p, level, wall, boats, 0.17, 0.30 if s > 0 else 0.22)
    inside = recess(p, wall, tubes, 0.13, back="dark")
    roller_door(p, level, wall, tubes, 0.35, 5)
    vents = ((0.66, 0.30, 0.13), (1.98, 0.36, 0.12))
    if level:
        for y, w, h in vents:
            plate(p, wall, s * (y - middle), 0.150, w, h, "grille", 0.012)
        return
    x = (tubes[0] + tubes[1]) / 2
    for k, z in ((-1, 0.135), (1, 0.135), (0, 0.182)):  # torpedo tubes, turned out a little
        drum(p, inside(x + s * 0.13, z, 0.075 + k * 0.026), inside(x - s * 0.15, z, 0.035 + k * 0.026), 0.024, "house_plain", "dark")
    for hole in (boats, tubes):
        w = hole[1] - hole[0]
        for z in (hole[2] - 0.014, hole[3]):
            plate(p, wall, (hole[0] + hole[1]) / 2, z, w + 0.028, 0.014, "steel")
        for q in (hole[0] - 0.007, hole[1] + 0.007):
            plate(p, wall, q, hole[2], 0.014, hole[3] - hole[2], "steel")
    for y in (-0.66, 0.33, 1.52, 2.44):  # doors
        q = s * (y - middle)
        plate(p, wall, q, 0.028, 0.084, 0.150, "steel", 0.006)
        plate(p, wall, q, 0.034, 0.070, 0.138, "gun", 0.011)
        plate(p, wall, q, 0.195, 0.030, 0.014, "lamp", 0.010)
    for y, w, h in vents:
        louvres(p, wall, s * (y - middle), 0.150, w, h)


def mast_gear(p, d, l2):
    """Platforms, yards, small aerials and domes."""
    y0, y1 = -1.05, -1.03
    slab(p, corners(y0 - 0.125, y0 + 0.125, 0.23, 0.065, 0), d + 1.275, d + 1.292, "deck", "steel")
    slab(p, corners(y1 - 0.065, y1 + 0.065, 0.12, 0.035, 0), d + 1.597, d + 1.612, "deck", "steel")
    for h, half, back in ((1.16, 0.40, 0.07), (1.44, 0.27, 0.05)):
        yard(p, y0 + 0.03, d + h, half, back=back)
        for s in (-1, 1):
            p.cylinder(s * half * 0.86, y0 + 0.03 + back * 0.86, d + h, d + h + 0.075, 0.024, 0.016, 6, "white", 0.1, cap="white")
            p.bar((s * half * 0.55, y0 + 0.03 + back * 0.55, d + h), (s * half * 0.55, y0 + 0.03 + back * 0.55, d + h + 0.12), 0.015, "steel")
            p.bar((s * half * 0.62, y0 + 0.03 + back * 0.62, d + h), (s * 0.05, y0 + 0.02, d + h - 0.09), 0.016, "steel")
            wire(p, (s * half * 0.93, y0 + 0.03 + back * 0.93, d + h), (s * (half * 0.5 + 0.04), y0 + 0.13, l2 if h < 1.3 else d + 1.16), 0.012, "dark")
    for s in (-1, 1):
        slab(p, [(s * u, v) for u, v in ((0.08, -1.13), (0.205, -1.12), (0.205, -1.02), (0.08, -1.01))], d + 0.985, d + 1.000, "deck", "steel")
        dome(p, 1, s * 0.155, -1.07, d + 0.998, 0.044)
        dome(p, 1, s * 0.080, -1.05, d + 1.290, 0.026)
    p.box(-0.05, -1.32, 0.05, -1.16, d + 0.975, d + 0.990, "steel", "deck")  # navigation radar before the mast
    p.bar((0, -1.27, d + 0.985), (0, -1.27, d + 1.025), 0.030, "dark")
    p.bar((-0.125, -1.262, d + 1.040), (0.125, -1.278, d + 1.040), 0.032, "white", 0.034, caps=True)
    p.bar((0, -1.165, d + 1.290), (0, -1.165, d + 1.330), 0.026, "dark")
    p.bar((-0.085, -1.17, d + 1.340), (0.085, -1.16, d + 1.340), 0.024, "white", 0.026, caps=True)
    p.cylinder(0, y1, d + 1.61, d + 1.655, 0.040, 0.040, 8, "white", 0.2, cap="steel")


def top_gear(p, l1, l2, l3, d):
    """Launchers for decoys, raft drums, aerials, cab and rails on the houses."""
    for s in (-1, 1):
        chaff_launcher(p, s * 0.33, -0.78, l1, -s * 70)
        chaff_launcher(p, s * 0.375, 1.30, l1, -s * 90)
        for y in (0.02, 0.17, 1.22 + 0.80, 2.17):  # rafts
            drum(p, (s * 0.395, y - 0.062, l1 + 0.044), (s * 0.395, y + 0.062, l1 + 0.044), 0.034, "canister", "white")
            p.box(s * 0.395 - 0.030, y - 0.045, s * 0.395 + 0.030, y + 0.045, l1 - 0.005, l1 + 0.020, "dark")
        screen = [(s * 0.435, 0.385, l1), (s * 0.435, 0.815, l1), (s * 0.420, 0.795, l1 + 0.075), (s * 0.420, 0.405, l1 + 0.075)]  # before the missile tubes
        thin(p, screen, "house_plain")
        whip(p, s * 0.335, -0.95, l2, 0.62, (s * 0.07, 0.06))
        whip(p, s * 0.415, 1.66, l1, 0.62, (s * 0.12, 0.05))
        whip(p, s * 0.30, -1.38, l3 + 0.012, 0.42, (s * 0.05, 0.05))
        dome(p, 1, s * 0.24, -1.64, l3 + 0.010, 0.036)  # optical sights
        railing(p, [(s * 0.415, 2.36, l1), (s * 0.415, 2.60, l1), (s * 0.375, 2.685, l1), (0.0, 2.695, l1)], 0.070, 0.25, 1)
        p.box(s * 0.30 - 0.05, 2.40, s * 0.30 + 0.05, 2.50, l1 - 0.005, l1 + 0.05, "gun", "steel")
        p.box(s * 0.20 - 0.045, 0.30, s * 0.20 + 0.045, 0.355, l1 - 0.005, l1 + 0.06, "gun", "steel")
    leaning_house(p, [(-0.40, 2.56), (-0.22, 2.56), (-0.22, 2.69), (-0.40, 2.69)], l1 - 0.004, l1 + 0.095, 0.010, "bridge", dense=1.5)  # landing control
    p.bar((0, -1.835, l3 + 0.010), (0, -1.835, l3 + 0.052), 0.030, "steel", caps=True)


def deck_gear(p, d):
    """Anchors, breakwater, bollards, hatches, rails."""
    def on_deck(y):
        return d + p.rise(y)
    for s in (-1, 1):
        flip = np.array((s, 1, 1))
        a, b = p.side(-4.06, 0.80, 0.012), p.side(-4.06, 0.60, 0.018)  # anchor
        p.bar(a * flip, b * flip, 0.030, "dark", caps=True)
        for w in (-1, 1):
            p.bar(b * flip, p.side(-4.06 + w * 0.070, 0.69, 0.020) * flip, 0.034, "dark", width_b=0.016, caps=True)
        h = on_deck(-4.15)
        p.cylinder(s * 0.080, -4.15, h - 0.02, h + 0.050, 0.030, 0.036, 8, "dark", 0.2, cap="steel")  # capstan
        a, b = on_deck(-3.88) - 0.01, on_deck(-3.78) - 0.01  # breakwater
        thin(p, [(0, -3.88, a), (s * 0.27, -3.78, b), (s * 0.27, -3.80, b + 0.065), (0, -3.91, a + 0.070)], "house_plain")
        for x, y in ((0.17, -4.02), (0.375, 4.56)):
            bollards(p, s * x, y, on_deck(y))
        for x, y, w, l in ((0.085, -4.30, 0.035, 0.05), (0.36, -2.40, 0.05, 0.06), (0.36, -2.98, 0.04, 0.05)):  # hatches
            h = on_deck(y)
            p.box(s * x - w, y - l, s * x + w, y + l, h - 0.02, h + 0.020, "steel", "house_plain")
        ys = np.linspace(-3.66, -1.80, 7)
        edge = [(s * (float(np.interp(-y, [-q[1] for q in p.edge], [q[0] for q in p.edge])) - 0.014), float(y), DECK + p.rise(y) - 0.006) for y in ys]
        railing(p, edge, 0.080, 0.44)
        railing(p, [(s * 0.443, 4.42, DECK - 0.006), (s * 0.434, 4.675, DECK - 0.006), (0, 4.675, DECK - 0.03)], 0.075, 0.30)
    h = p.edge[-1][2] + 0.055
    p.bar((0, -4.64, on_deck(-4.64) - 0.01), (0, -4.68, h + 0.20), 0.018, "steel", width_b=0.012)  # jackstaff
