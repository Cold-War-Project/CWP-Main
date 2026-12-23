"""The model corvette_missile, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *
from models.destroyer_missile import mirrored_ring, raft_drums, tilted, whip

STERN, STEM, HALF, DECK, BOOT, RAKE = 2.15, -2.155, 0.31, 0.245, 0.07, 0.36
# y, share of the half breadth at the deck's edge, on the water and at the knuckle, height of the knuckle
RIBS = ((STERN, 0.90, 0.80, 0.885, 0.120), (1.75, 0.93, 0.85, 0.915, 0.120), (1.20, 0.97, 0.90, 0.955, 0.121), (0.50, 1, 0.92, 0.985, 0.124), (-0.20, 1, 0.88, 0.975, 0.132),
        (-0.70, 0.985, 0.77, 0.92, 0.147), (-1.05, 0.95, 0.62, 0.83, 0.168), (-1.32, 0.89, 0.48, 0.71, 0.190), (-1.55, 0.80, 0.35, 0.58, 0.212), (-1.76, 0.67, 0.225, 0.435, 0.236),
        (-1.93, 0.495, 0.13, 0.295, 0.258), (-2.05, 0.31, 0.066, 0.165, 0.276), (-2.12, 0.15, 0.030, 0.075, 0.290), (STEM, 0.035, 0.012, 0.018, 0.300))
LINES = (RIBS, tuple(RIBS[i] for i in (0, 2, 4, 6, 8, 10, 11, 13)), tuple(RIBS[i] for i in (0, 3, 5, 8, 10, 13)))
L1, L2 = DECK + 0.145, DECK + 0.275  # roofs of the deckhouse and the bridge
GUN, AFT_GUN, MAST, TRACKER, CELL = -1.32, 1.68, -0.24, 0.58, 0.16
# Missile canisters: x, y and height of the middle over the deck, elevation, angle away from the ship's axis
BOXES = ((0.205, 0.09, 0.185, 11, 4.5), (0.205, 0.97, 0.240, 14, 4.5))
LONG = 0.74  # of a canister


def build(sheet, level):
    """Fast missile boat, about 1965: knuckled planing hull, turtle-back bow, round low bridge, tripod mast, four hangar-like canisters."""
    p = docks.Part(sheet)
    near, mid = level == 0, level < 2
    planing_hull(p, level)
    lip = 0.012 if mid else 0

    # Low deckhouse, narrow between the canisters; round bridge with an open conning position on top
    house = mirrored_ring((0.09, -1.055), (0.155, -1.00), (0.185, -0.90), (0.185, -0.45), (0.105, -0.34), (0.105, 0.74)) if mid else mirrored_ring((0.17, -1.03), (0.17, -0.38), (0.10, -0.32), (0.10, 0.74))
    storey(p, house, DECK - 0.01, L1, lip=lip, lean=0.010 if mid else 0)
    bridge = rounded(-0.93, -0.44, 0.315, 0.20, 0.08, (6, 4)[level]) if mid else mirrored_ring((0.10, -0.92), (0.155, -0.80), (0.155, -0.44))
    storey(p, bridge, L1 - 0.002, L2, "bridge", lip, 0.014 if mid else 0, dense=1.25)
    conning_position(p, level, L2)

    tripod_mast(p, level, MAST, L1)
    tracker(p, level, TRACKER, L1)
    for s in (-1, 1):
        for k, spot in enumerate(BOXES):
            canister(p, level, s, *spot, is_open=s < 0 and k == 0)

    # Guns: a ring for the one the game adds, a bandstand with a closed twin mounting aft
    h = DECK + p.rise(GUN)
    p.cylinder(0, GUN, h - 0.05, h + 0.02, 0.166, 0.160, (14, 8, 5)[level], "steel", 0.5, cap="deck")
    if mid:
        p.cylinder(0, AFT_GUN, DECK - 0.01, DECK + 0.050, 0.112, 0.105, (12, 7)[level], "house_plain", 0.4, cap="nonskid")
    else:
        p.box(-0.085, AFT_GUN - 0.085, 0.085, AFT_GUN + 0.085, DECK - 0.01, DECK + 0.050, "house_plain", "deck")
    egg_gun(p, level, 0, AFT_GUN, DECK + 0.050, 180)
    # Coaming under the small upright launcher
    if mid:
        p.box(-0.066, CELL - 0.062, 0.066, CELL + 0.114, L1 - 0.005, L1 + 0.020, "steel", "nonskid")
    if near:
        roof_gear(p)
        deck_gear(p)
        stern_gear(p)
    elif mid:
        launch(p, 0, 1.12, DECK + 0.02, 0.38, 0.12, "orange")
        p.box(-0.10, 0.34, 0.10, 0.46, L1 - 0.005, L1 + 0.06, "house_plain", "grille")
        for s in (-1, 1):
            p.box(s * 0.255 - 0.03, -0.80, s * 0.255 + 0.03, -0.52, DECK - 0.01, DECK + 0.085, "canister")
            p.box(s * 0.19 - 0.045, 1.46, s * 0.19 + 0.045, 1.55, DECK - 0.01, DECK + 0.10, "dark")
    return p, {"gun_fore": (0, GUN, DECK + 0.02), "missile_aft": (0, CELL, L1 + 0.020)}


# Hull

def planing_hull(p, level):
    """Broad hull with a knuckle, a rounded edge to the deck that grows into a turtle-back over the bow, and a wide transom.
    Sets p.rise, p.edge (where the plating ends), p.surface(x, y), the height of the deck, and p.side(y, z, out), a point on the port side."""
    uv, lines = p.sheet.uv, LINES[level]
    turns = [math.pi / 2 * k / 2 for k in (range(3) if level < 2 else (0, 2))]

    def top(y):
        return DECK + 0.185 * max(0, (-0.35 - y) / (-0.35 - STEM)) ** 1.6

    def rounding(y):
        """Share of the half breadth that lies inside the rounded edge, and how far that edge drops."""
        k = min(max((-0.45 - y) / 1.0, 0), 1)
        k *= k * (3 - 2 * k)
        return 0.93 - 0.40 * k, (0.016 + 0.062 * k) * (1 - 0.45 * max(0, (-1.75 - y) / 0.405))

    def rib(y, deck, water, chine, high):
        flat, drop = rounding(y)
        edge = top(y) - drop
        fore = max(0, 1 - 2 * (y - STEM) / (STERN - STEM))

        def at(share, z):
            return np.array((HALF * share, y + RAKE * fore * (1 - (z - BOOT) / (edge - BOOT)), z))
        side = [at(water, BOOT), at(chine, high), at(deck, edge)]
        x, v, _ = side[0]
        inner = HALF * deck * flat
        arc = [np.array((inner + (HALF * deck - inner) * math.cos(t), y, edge + drop * math.sin(t))) for t in turns]
        return [np.array((0, v * 0.99, -0.06 - 0.35 * x)), np.array((x * 0.94, v * 0.99, -0.06))] + side, [1, 0.5] + [0.97 - 0.97 * (q[2] - BOOT) / (edge - BOOT) for q in side], arc
    ribs = [rib(*q) for q in lines]
    p.edge = [tuple(q[-1]) for q, _, _ in ribs]
    p.rise = lambda y: float(np.interp(-y, [-q[-1][1] for _, _, q in ribs], [q[-1][2] for _, _, q in ribs])) - DECK

    def surface(x, y):
        """Height of the deck at any point."""
        (flat, drop), half = rounding(y), HALF * float(np.interp(-y, [-q[0] for q in RIBS], [q[1] for q in RIBS]))
        t = min(max((abs(x) / half - flat) / (1 - flat), 0), 1)
        return DECK + p.rise(y) - drop * (1 - math.sqrt(1 - t * t))
    p.surface = surface

    def side(y, z, out=0.0):
        line = [[np.interp(z, [v[2] for v in q[2:]], [v[i] for v in q[2:]]) for i in (0, 1)] for q, _, _ in ribs]
        return np.array((float(np.interp(-y, [-v for _, v in line], [x for x, _ in line])) + out, y, z))
    p.side = side

    def skin(quad, marks, row):
        flat = abs(quad[0][1] - quad[1][1]) < 1e-6
        p.face(quad, [uv("side_plain" if row > 1 else "boot", -(q[1] + q[0] * flat) * 0.14, v if row != 1 or v == 0.5 else 0) for q, v in zip(quad, marks)])

    def plating(ring):
        p.face(ring, [uv("deck", q[1] * 0.08, 0.5 + q[0] / 0.66) for q in ring])
    flip = np.array((-1, 1, 1))
    for (a, m, c), (b, n, e) in zip(ribs, ribs[1:]):  # b lies nearer the bow
        for i in range(4):
            split = np.array((3e-5, 0, 0)) * (i == 3)  # keeps the knuckle a sharp edge
            quad, marks = [b[i] + split, a[i] + split, a[i + 1], b[i + 1]], [n[i], m[i], m[i + 1], n[i + 1]]
            skin(quad, marks, i)
            skin([quad[j] * flip for j in (1, 0, 3, 2)], [marks[j] for j in (1, 0, 3, 2)], i)
        for i in range(len(c) - 1):
            quad = [e[i], c[i], c[i + 1], e[i + 1]]
            plating(quad)
            plating([quad[j] * flip for j in (1, 0, 3, 2)])
        plating([e[-1] * flip, e[-1], c[-1], c[-1] * flip])
    for (q, m, c), order in ((ribs[0], (0, 1, 2, 3)), (ribs[-1], (1, 0, 3, 2))):  # transom and stem
        for i in range(1, 4):
            ring, marks = [q[i], q[i] * flip, q[i + 1] * flip, q[i + 1]], [m[i], m[i], m[i + 1], m[i + 1]]
            skin([ring[j] for j in order], [marks[j] for j in order], i)
        ring = (list(c) + [v * flip for v in c[::-1]])[::1 if order[0] == 0 else -1]
        p.face(ring, [uv("steel", v[0] * 0.05, 0.5 - (v[2] - c[0][2]) * 4) for v in ring])


# Pieces

def canister(p, level, s, x, y, h, up, away, is_open):
    """Long hangar for one missile: flat floor and sides under an arched roof, on trestles, its door hinged at the top."""
    p.at(s * x, y, DECK, s * away)
    at, uv, a, b = tilted(p, up), p.sheet.uv, LONG / 2, 0.078
    half = [((1, -1), (1, 0.18), (0.82, 0.68), (0.42, 0.97)), ((1, -1), (1, 0.25), (0.55, 1)), ((1, -1), (0.85, 1))][level]
    shape = [(u * 0.074, w * b) for u, w in half]
    shape += [(-u, w) for u, w in shape[::-1]]  # anticlockwise from the front

    def ring(v, size=1.0):
        return [at(u * size, v, w * size, h) for u, w in shape]
    walk = np.cumsum([0] + [math.dist(q, r) for q, r in zip(shape, shape[1:] + shape[:1])])

    def skin(rear, front, v0, v1, strip="house_plain"):
        """Between two rings, the strip running along the canister."""
        for i in range(len(shape)):
            j = (i + 1) % len(shape)
            t = [walk[k] / walk[-1] * 0.96 + 0.02 for k in (i, i + 1)]
            p.face([rear[i], rear[j], front[j], front[i]], [uv(strip, v * 0.078 + 0.37 * s, w) for v, w in ((v0, t[0]), (v0, t[1]), (v1, t[1]), (v1, t[0]))])

    def lid(rings, strip):
        p.face(rings, [uv(strip, u * 0.16 + 0.2, 0.5 - w / b * 0.42) for u, w in shape])
    skin(ring(a), ring(-a), a, -a)
    p.face(ring(a)[::-1], [uv("house_plain", u * 0.16, 0.5 - w / b * 0.42) for u, w in shape[::-1]])
    if level == 2:
        lid(ring(-a), "white")
        p.bar((0, -0.20, -0.01), (0, -0.20, h), 0.05, "dark")
        return p.at()
    collar = 1.10
    loft(p, ring(-a + 0.046), ring(-a - 0.006, collar), "steel")
    if is_open:
        loft(p, ring(-a - 0.006, collar), ring(-a - 0.006, 0.88), "steel")
        loft(p, ring(-a - 0.006, 0.88), ring(-a + 0.20, 0.88), "dark")
        lid(ring(-a + 0.20, 0.88), "dark")
        missile(p, level, at, h, a)
        w, v = b * collar, -a - 0.006  # the door stands up from its hinge
        plank = [(-0.070, 0.012), (0.070, 0.012), (0.070, 0.115), (0.046, 0.150), (-0.046, 0.150), (-0.070, 0.115)]
        for back, strip in ((0.010, "white"), (-0.008, "dark")):
            face = [at(u, v + back + 0.30 * t, w + t, h) for u, t in plank]
            p.face(face if back < 0 else face[::-1], [uv(strip, 0.02 * i, 0.5) for i in range(6)])
        loft(p, [at(u, v + 0.010 + 0.30 * t, w + t, h) for u, t in plank], [at(u, v - 0.008 + 0.30 * t, w + t, h) for u, t in plank], "steel")
    else:
        loft(p, ring(-a - 0.006, collar), ring(-a - 0.020, 0.92), "steel")
        lid(ring(-a - 0.020, 0.92), "white")
    if level:
        for v in (-0.20, 0.24):
            p.bar((0, v, -0.01), (0, v, at(0, v, -b, h)[2] + 0.02), 0.09, "steel", 0.03)
        return p.at()

    v = -a - 0.006
    if not is_open:
        p.bar(at(-0.058, v + 0.004, b * 1.03, h), at(0.058, v + 0.004, b * 1.03, h), 0.026, "dark", caps=True)  # hinge
    for u in (-0.044, 0.044):  # arms of the open door, stiffeners of the shut one
        if is_open:
            p.bar(at(u, v + 0.030, b * 0.98, h), at(u, v - 0.012, b * 0.98, h), 0.020, "dark", 0.030, caps=True)
        else:
            p.bar(at(u, v - 0.018, -0.060, h), at(u, v - 0.018, 0.056, h), 0.012, "steel")
    for v in (-0.14, 0.20):  # hoops
        loft(p, ring(v + 0.011), ring(v + 0.004, 1.055), "steel")
        loft(p, ring(v + 0.004, 1.055), ring(v - 0.010), "steel")
    p.bar(at(0, a - 0.004, 0.015, h), at(0, a + 0.022, 0.015, h), 0.095, "steel", 0.085, width_b=0.080, caps=True)  # blast door
    for v in (-0.14, 0.20):  # trestles
        foot = float(at(0, v, -b, h)[1])
        for u in (-0.055, 0.055):
            p.bar((u * 1.1, foot, -0.01), at(u, v, -b * 0.98, h), 0.024, "steel")
        if v < 0:
            for u in (-0.055, 0.055):
                wire(p, (u * 1.1, foot + 0.12, 0.0), at(u, v, -b, h), 0.018)
    p.box(s * 0.079 - 0.010, 0.02, s * 0.079 + 0.010, 0.09, h - 0.055, h + 0.005, "gun", "steel")  # junction box
    p.at()


def missile(p, level, at, h, a):
    """Blunt nose and stub wings of the missile inside the open canister."""
    n = (10, 6)[level]
    rings = [[at(r * math.cos(t), v - a, r * math.sin(t), h) for t in (2 * math.pi * k / n for k in range(n))] for v, r in ((0.19, 0.045), (0.050, 0.045), (0.012, 0.037), (-0.016, 0.020))]
    for q, r, strip in zip(rings, rings[1:], ("house_plain", "white", "white")):
        loft(p, q, r, strip)
    p.face(rings[-1], [p.sheet.uv("white", 0.01 * k, 0.5) for k in range(n)])
    if level == 0:
        for s in (-1, 1):
            thin(p, [at(s * 0.043, 0.18 - a, -0.012, h), at(s * 0.043, 0.055 - a, -0.012, h), at(s * 0.064, 0.10 - a, -0.018, h), at(s * 0.064, 0.18 - a, -0.018, h)], "steel")


def egg_gun(p, level, x, y, z, turn):
    """Remote controlled twin 30 mm gun under a rounded hood, pointing to local -y."""
    p.at(x, y, z, turn)
    if level == 2:
        p.box(-0.06, -0.06, 0.06, 0.07, 0, 0.10, "house_plain")
        return p.at()
    n = (10, 7)[level]
    p.cylinder(0, 0, -0.005, 0.022, 0.084, 0.080, n, "steel", 0.3, cap="dark")
    shape = ((0.074, 0.020), (0.078, 0.052), (0.066, 0.088), (0.040, 0.110), (0.0, 0.118))[::(1, 2)[level]]
    rings = [[(r * math.cos(t), 0.008 + 1.08 * r * math.sin(t), h) for t in (2 * math.pi * (k + 0.5) / n for k in range(n))] for r, h in shape[:-1]]
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        loft(p, a, b, "house_plain", (0.9 - 0.2 * i, 0.7 - 0.2 * i))
    tip = (0, 0.008, shape[-1][1])
    for a, b in zip(rings[-1], rings[-1][1:] + rings[-1][:1]):
        p.face([a, b, tip], [p.sheet.uv("house_plain", 0.1 * q[0], 0.3) for q in (a, b, tip)])
    if level:
        p.bar((0, -0.05, 0.055), (0, -0.25, 0.075), 0.055, "dark", 0.02)
        return p.at()
    for u in (-0.026, 0.026):
        p.bar((u, -0.050, 0.056), (u, -0.098, 0.061), 0.030, "dark", 0.046, caps=True)
        p.bar((u, -0.095, 0.061), (u, -0.270, 0.081), 0.016, "dark", width_b=0.012, caps=True)
    p.box(-0.022, 0.030, 0.022, 0.066, 0.075, 0.116, "gun", "steel")
    p.at()


def tripod_mast(p, level, y, z):
    """Braced tripod with the search radar in a drum on its head, side arms with warning receivers, navigation radar in front."""
    top = 0.800
    foot, head = ((-0.088, y - 0.105), (0.088, y - 0.105), (0, y + 0.105)), ((-0.028, y - 0.022), (0.028, y - 0.022), (0, y + 0.032))
    n = (12, 8, 4)[level]

    def leg(k, t):
        return np.array((*(np.array(foot[k]) + np.subtract(head[k], foot[k]) * t), z + (top - z) * t))
    if level:
        p.bar((0, y, z - 0.01), (0, y, top), 0.145, "lattice", width_b=0.065)
    for r, a, b, s, strip, cap in ((0.088, 0.812, 0.905, 0.088, "white", None), (0.088, 0.905, 0.945, 0.058, "white", "white")):
        p.cylinder(0, y, a, b, r, s, n, strip, 0.3, cap=cap)
    p.bar((0, y + 0.100 * (level == 0), 0.80 if level == 0 else 0.94), (0, y + 0.100 * (level == 0), 1.035), 0.024 if level == 0 else 0.03, "steel", width_b=0.014)
    if level == 2:
        return
    slab(p, [(0.105 * math.cos(t), y + 0.012 + 0.115 * math.sin(t)) for t in (2 * math.pi * (k + 0.5) / 8 for k in range(8))], 0.798, 0.814, "deck", "steel")
    p.bar((-0.21, y, 0.690), (0.21, y, 0.690), 0.026, "steel")
    for s in (-1, 1):
        p.cylinder(s * 0.195, y, 0.695, 0.760, 0.027, 0.020, (7, 4)[level], "white", 0.1, cap="white")
    if level:
        return p.box(-0.11, y - 0.165, 0.11, y - 0.135, 0.615, 0.650, "radar", "steel")
    for k in range(3):
        j = (k + 1) % 3
        p.bar(leg(k, 0) - (0, 0, 0.008), leg(k, 1), 0.026, "steel", width_b=0.020)
        for i, (a, b) in enumerate(((0, 0.36), (0.36, 0.68), (0.68, 1))):
            wire(p, leg((k, j)[i % 2], a), leg((j, k)[i % 2], b), 0.015)
            if b < 1:
                wire(p, leg(k, b), leg(j, b), 0.018)
    for s in (-1, 1):  # struts of the arms, aerials on the head
        wire(p, (s * 0.150, y, 0.684), (s * 0.045, y - 0.01, 0.590), 0.016)
        p.bar((s * 0.105, y, 0.690), (s * 0.105, y, 0.775), 0.014, "steel")
        p.bar((0, y + 0.100, 0.985), (s * 0.075, y + 0.100, 0.985), 0.018, "steel", width_b=0.012)
        wire(p, (s * 0.070, y + 0.100, 0.985), (s * 0.085, TRACKER - 0.03, 0.56), 0.012, "dark")
    p.box(-0.040, y - 0.190, 0.040, y - 0.050, 0.592, 0.604, "steel", "deck")  # bracket of the navigation radar
    wire(p, (0, y - 0.175, 0.594), (0, y - 0.075, 0.490), 0.018)
    p.bar((0, y - 0.150, 0.602), (0, y - 0.150, 0.632), 0.040, "dark")
    p.bar((-0.115, y - 0.165, 0.647), (0.115, y - 0.135, 0.647), 0.030, "radar", 0.040, caps=True)
    p.bar((0, y + 0.086, L1), (0, y + 0.045, 0.79), 0.040, "mast", 0.012)


def tracker(p, level, y, z):
    """Gunnery radar in a tilted drum on a tall round foot, looking aft."""
    if level == 2:
        p.box(-0.055, y - 0.05, 0.055, y + 0.05, z - 0.005, z + 0.13, "house_plain")
        return p.box(-0.08, y - 0.07, 0.08, y + 0.08, z + 0.13, z + 0.28, "white")
    n = (10, 7)[level]
    p.cylinder(0, y, z - 0.005, z + 0.120, 0.076, 0.052, n, "house_plain", 0.4, cap="steel")
    p.at(0, y, z, 180)
    at, h = tilted(p, 30), 0.215

    def ring(v, r):
        return [at(r * math.cos(t), v, r * math.sin(t), h) for t in (2 * math.pi * (k + 0.5) / n for k in range(n))]
    rows = ((0.060, 0.050, "steel"), (0.040, 0.086, "house_plain"), (-0.020, 0.090, "white"), (-0.062, 0.086, "white"), (-0.086, 0.058, None))
    rows = rows if level == 0 else rows[1:]
    for (v, r, strip), (w, q, _) in zip(rows, rows[1:]):
        loft(p, ring(v, r), ring(w, q), strip)
    for q, strip in ((ring(*rows[0][:2])[::-1], "steel"), (ring(*rows[-1][:2]), "white")):
        p.face(q, [p.sheet.uv(strip, 0.02 * math.cos(k), 0.5 + 0.3 * math.sin(k)) for k in range(n)])
    if level:
        p.box(-0.045, -0.04, 0.045, 0.04, 0.115, 0.20, "gun")
    else:
        p.cylinder(0, 0, 0.118, 0.140, 0.060, 0.056, 8, "steel", 0.2, cap="dark")
        for s in (-1, 1):  # yoke
            p.box(min(s * 0.084, s * 0.104), -0.030, max(s * 0.084, s * 0.104), 0.036, 0.150, 0.245, "gun", "steel")
        p.box(-0.104, -0.030, 0.104, 0.036, 0.128, 0.150, "gun", "steel")
        p.bar(at(0, 0.040, 0.092, h), at(0, -0.050, 0.092, h), 0.030, "dark", caps=True)  # television sight
    p.at()


def conning_position(p, level, z):
    """Open bridge behind a low screen on the wheelhouse."""
    ring = rounded(-0.775, -0.465, 0.225, 0.11, 0.03, (4, 3)[level]) if level < 2 else None
    if level == 2:
        return p.box(-0.10, -0.76, 0.10, -0.47, z - 0.005, z + 0.055, "house_plain", "dark")
    if level:
        loft(p, [(*q, z - 0.002) for q in ring], [(*q, z + 0.058) for q in ring], "house_plain")
        return slab_top(p, ring, z + 0.058, "dark")
    shield(p, ring, z - 0.002, 0.055, thick=0.010)
    front = [q for q in ring if q[1] < -0.67]
    front.sort()
    for a, b in zip(front, front[1:]):  # wind screen
        thin(p, [(*a, z + 0.050), (*b, z + 0.050), (b[0] * 0.94, b[1] + 0.012, z + 0.092), (a[0] * 0.94, a[1] + 0.012, z + 0.092)], "glass")
    p.box(-0.060, -0.735, 0.060, -0.700, z - 0.002, z + 0.050, "gun", "dark")  # console
    p.cylinder(0, -0.655, z - 0.002, z + 0.062, 0.017, 0.014, 6, "steel", 0.1, cap="white")  # compass
    for s in (-1, 1):
        p.box(s * 0.055 - 0.022, -0.605, s * 0.055 + 0.022, -0.568, z - 0.002, z + 0.050, "dark")  # seats
    # Optical sight ahead of the screen
    p.cylinder(0, -0.835, z - 0.002, z + 0.050, 0.024, 0.018, 6, "house_plain", 0.1, cap="steel")
    p.bar((-0.050, -0.835, z + 0.064), (0.050, -0.835, z + 0.064), 0.028, "gun", caps=True)
    for s in (-1, 1):
        p.box(s * 0.050 - 0.010, -0.857, s * 0.050 + 0.010, -0.820, z + 0.050, z + 0.080, "dark")


# Small gear

def roof_gear(p):
    """On the deckhouse and beside the bridge."""
    for s in (-1, 1):
        whip(p, s * 0.128, -0.490, L2, 0.42, (s * 0.07, 0.05))
        p.bar((s * 0.140, -0.640, L2 - 0.002), (s * 0.140, -0.640, L2 + 0.052), 0.018, "steel")  # signal lamps
        drum(p, (s * 0.140, -0.618, L2 + 0.068), (s * 0.140, -0.662, L2 + 0.068), 0.022, "steel", "lamp", 6)
        ventilator(p, s * 0.070, 0.690, L1, 0.045, 0.026)
    p.box(-0.098, 0.345, 0.098, 0.445, L1 - 0.005, L1 + 0.050, "house_plain", "grille")  # engine room intake
    p.bar((0, -0.420, L1), (0, -0.462, L2), 0.050, "mast", 0.014)


def deck_gear(p):
    """Anchor, windlass, breakwater, bollards, rafts, rails."""
    def on_deck(y):
        return DECK + p.rise(y)
    for s in (-1, 1):
        flip = np.array((s, 1, 1))
        a, b = p.side(-1.80, 0.315, 0.012), p.side(-1.80, 0.255, 0.014)  # anchor
        p.bar(a * flip, b * flip, 0.020, "dark", caps=True)
        for w in (-1, 1):
            p.bar(b * flip, p.side(-1.80 + w * 0.050, 0.280, 0.014) * flip, 0.022, "dark", width_b=0.011, caps=True)
        h = on_deck(-1.86)
        p.bar((s * 0.030, -1.90, on_deck(-1.90) + 0.005), (s * 0.100, -1.985, p.surface(0.10, -1.985) + 0.004), 0.018, "mast", 0.012)  # chain
        drum(p, (s * 0.020, -1.875, h + 0.030), (s * 0.058, -1.875, h + 0.030), 0.026, "dark", "steel")
        a, b = on_deck(-1.76) - 0.01, on_deck(-1.68) - 0.02  # breakwater
        thin(p, [(0, -1.765, a), (s * 0.145, -1.68, b), (s * 0.145, -1.695, b + 0.055), (0, -1.785, a + 0.055)], "house_plain")
        for x, y in ((0.060, -2.000), (0.245, 1.560)):
            for v in (-0.032, 0.032):
                p.cylinder(s * x, y + v, p.surface(x, y + v) - 0.01, p.surface(x, y) + 0.040, 0.014, 0.017, 5, "dark", 0.1, cap="steel")
        raft_drums(p, s * 0.250, -0.72, on_deck(-0.72), s, 1)
        p.box(s * 0.250 - 0.030, -0.99, s * 0.250 + 0.030, -0.89, DECK - 0.01, on_deck(-0.95) + 0.040, "gun", "steel")  # locker
        rail(p, [(s * x * 0.90, y, p.surface(x * 0.90, y) - 0.004) for x, y, z in p.edge if y < -1.70][:-1], 0.070, 0.26)
        rail(p, [(s * 0.294, 1.50, DECK - 0.004), (s * 0.268, 2.125, DECK - 0.004)], 0.070, 0.21)
        rail(p, [(s * 0.300, -0.30, DECK - 0.004), (s * 0.280, -0.98, p.surface(0.280, -0.98) - 0.004)], 0.070, 0.23, 1)
    h = on_deck(-1.86)
    p.box(-0.022, -1.905, 0.022, -1.845, h - 0.01, h + 0.056, "house_plain", "steel")
    h = on_deck(-2.11)
    p.bar((0, -2.11, h - 0.02), (0, -2.13, h + 0.15), 0.014, "steel", width_b=0.012)  # jackstaff
    h = on_deck(-1.60)
    p.box(-0.040, -1.640, 0.040, -1.560, h - 0.02, h + 0.014, "steel", "house_plain")  # hatch


def stern_gear(p):
    """Dinghy, chaff launchers, smoke floats, hatches, exhausts through the sooty transom."""
    launch(p, 0, 1.12, DECK + 0.026, 0.40, 0.125, "orange", 180)
    for y in (1.02, 1.24):
        p.box(-0.055, y - 0.010, 0.055, y + 0.010, DECK - 0.005, DECK + 0.045, "dark")
    p.bar((0.075, 0.86, DECK - 0.005), (0.075, 0.86, DECK + 0.230), 0.026, "steel")  # boat crane
    p.bar((0.075, 0.86, DECK + 0.220), (0.010, 1.06, DECK + 0.265), 0.020, "steel", caps=True)
    p.bar((0.012, 1.055, DECK + 0.115), (0.012, 1.055, DECK + 0.262), 0.012, "dark")
    p.box(-0.075, 1.40, 0.075, 1.51, DECK - 0.005, DECK + 0.020, "steel", "house_plain")  # engine hatch
    for s in (-1, 1):
        decoys(p, s * 0.175, 1.485, DECK, s * 80)
        for k in range(2):  # smoke floats over the stern
            x = s * (0.150 + 0.070 * k)
            drum(p, (x, 1.950, DECK + 0.045), (x, 2.110, DECK + 0.045), 0.028, "canister", "steel")
        p.box(s * 0.185 - 0.070, 1.975, s * 0.185 + 0.070, 2.085, DECK - 0.005, DECK + 0.024, "dark")
    for x in (-0.145, 0, 0.145):  # soot, black at the waterline and thinner above
        ring = [(x + 0.072, 0.072), (x - 0.072, 0.072), (x - 0.050, 0.200), (x + 0.050, 0.200)]
        p.face([(u, STERN + 0.004, z) for u, z in ring], [p.sheet.uv("funnel", 0.008 + (x - u) * 0.07, 0.20 + (z - 0.072) * 2.0) for u, z in ring])
        flue(p, x, 0.138, 0.040)


def rail(p, path, high, gap, wires=2):
    """Railing with a stanchion at its open end."""
    railing(p, path, high, gap, wires)
    (_, v, _), (x, y, z) = path[-2:]
    d = 0.007 if y > v else -0.007
    thin(p, [(x, y - d, z), (x, y + d, z), (x, y + d, z + high), (x, y - d, z + high)], "steel")


def decoys(p, x, y, z, turn):
    """Four short chaff mortars, throwing towards local -y."""
    p.at(x, y, z, turn)
    p.box(-0.048, -0.042, 0.048, 0.045, -0.005, 0.028, "steel", "steel")
    for u in (-0.022, 0.022):
        for v, h in ((-0.020, 0.095), (0.022, 0.115)):
            p.bar((u, v, 0.022), (u, v - 0.045, h), 0.032, "dark", caps=True)
    p.at()


def flue(p, x, z, r):
    """Open exhaust pipe out of the transom."""
    n, y = 8, STERN

    def ring(size, v):
        return [(x - r * size * math.cos(t), y + v, z + r * size * math.sin(t)) for t in (2 * math.pi * (k + 0.5) / n for k in range(n))]
    for (a, v), (b, w), strip in (((1, -0.01), (1, 0.034), "steel"), ((1, 0.034), (0.76, 0.010), "dark")):
        loft(p, ring(a, v), ring(b, w), strip)
    p.face(ring(0.76, 0.010), [p.sheet.uv("dark", 0.01 * k, 0.5) for k in range(n)])
