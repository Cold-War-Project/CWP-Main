"""The model submarine_diesel, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *

# y, half breadth of the tanks, top of the tanks, half breadth of the casing at its foot and on deck, deck, keel
RIBS = ((2.93, 0.000, 0.055, 0.000, 0.000, 0.075, -0.10), (2.72, 0.070, 0.060, 0.046, 0.036, 0.100, -0.17), (2.35, 0.150, 0.075, 0.085, 0.070, 0.133, -0.22),
        (1.90, 0.225, 0.090, 0.120, 0.100, 0.157, -0.26), (1.40, 0.280, 0.100, 0.146, 0.122, 0.169, -0.29), (0.80, 0.310, 0.105, 0.166, 0.140, 0.172, -0.30),
        (-0.90, 0.310, 0.105, 0.166, 0.140, 0.172, -0.30), (-1.50, 0.285, 0.106, 0.160, 0.140, 0.180, -0.29), (-1.95, 0.237, 0.110, 0.150, 0.140, 0.192, -0.28),
        (-2.35, 0.178, 0.116, 0.130, 0.136, 0.210, -0.27), (-2.65, 0.126, 0.118, 0.100, 0.122, 0.226, -0.25), (-2.88, 0.080, 0.118, 0.066, 0.092, 0.238, -0.23),
        (-3.05, 0.040, 0.118, 0.034, 0.052, 0.247, -0.21), (-3.15, 0.012, 0.118, 0.012, 0.014, 0.252, -0.20))
COARSE = (RIBS, tuple(RIBS[i] for i in (0, 1, 2, 4, 5, 6, 8, 9, 11, 13)), tuple(RIBS[i] for i in (0, 2, 4, 7, 10, 13)))


def section(y):
    """Points of the port side from the keel to the deck edge."""
    w, top, foot, deck, high, keel = (np.interp(y, [r[0] for r in RIBS[::-1]], [r[i] for r in RIBS[::-1]]) for i in range(1, 7))
    rake = np.interp(y, (-3.15, -2.35), (0.5, 0))
    rows = ((0, keel), (0.62 * w, keel * 0.68), (0.95 * w, keel * 0.24), (w, 0.015), (0.90 * w, top * 0.62), (foot, top), (deck, high))
    return [(float(x), float(y + (high - z) * rake), float(z)) for x, z in rows]


def deck_at(y):
    return section(y)[-1][2]


def on_side(y, z, out=0.006):
    """Point just outside the port side at height z."""
    rows = section(y)[2:]
    return tuple(float(np.interp(z, [q[2] for q in rows], [q[i] for q in rows])) + out * (i == 0) for i in (0, 1)) + (z,)


def boat_hull(p, level):
    """Round hull with saddle tanks, under a narrow casing that widens into the raised bow."""
    uv = p.sheet.uv
    ribs = []
    for rib in COARSE[level]:
        q = section(rib[0])
        if level == 2:
            q = [q[i] for i in (0, 3, 5, 6)]
        t = [0.21]
        for a, b in zip(q[::-1], q[-2::-1]):
            t.append(min(t[-1] + math.dist(a[::2], b[::2]) * 1.55, 1))
        ribs.append((q, t[::-1]))
    for (a, m), (b, n) in zip(ribs, ribs[1:]):  # b lies nearer the bow
        for i in range(len(a) - 1):
            quad, marks = [b[i], a[i], a[i + 1], b[i + 1]], [n[i], m[i], m[i + 1], n[i + 1]]
            for s in (1, -1):
                p.face([(s * x, y, z) for x, y, z in quad[::s]], [uv("sub", -y * 0.2, t) for (x, y, z), t in zip(quad[::s], marks[::s])])
        (wa, ya, za), (wb, yb, zb) = a[-1], b[-1]
        wood = -2.4 < (ya + yb) / 2 < 2.2
        if level == 2 or not wood:
            p.face([(-wb, yb, zb), (wb, yb, zb), (wa, ya, za), (-wa, ya, za)], [uv("teak" if wood else "dark", y * 0.1, 0.5 + x / 0.29) for x, y in ((-wb, yb), (wb, yb), (wa, ya), (-wa, ya))])
            continue
        ia, ib = wa - 0.022, wb - 0.022
        p.face([(-ib, yb, zb), (ib, yb, zb), (ia, ya, za), (-ia, ya, za)], [uv("teak", y * 0.1, 0.5 + x / 0.24) for x, y in ((-ib, yb), (ib, yb), (ia, ya), (-ia, ya))])
        for s in (1, -1):
            p.panel([(s * wb, yb, zb), (s * wa, ya, za), (s * ia, ya, za), (s * ib, yb, zb)][::s], "dark")
    q, t = ribs[-1]
    for i in range(1, len(q) - 1):
        a, b = q[i], q[i + 1]
        p.face([(-a[0], *a[1:]), a, b, (-b[0], *b[1:])], [uv("sub", 0, t[i]), uv("sub", 0.01, t[i]), uv("sub", 0.01, t[i + 1]), uv("sub", 0, t[i + 1])])


def fin(p, root, tip, thick, strip="sub"):
    """Rudder or plane: root and tip are (front, back) edges; the section is thickest in front and sharp behind."""
    (a, b), (c, d) = root, tip
    n = np.cross(np.subtract(b, a), np.subtract(c, a))
    n = n / np.linalg.norm(n) * thick / 2
    mid = lambda u, v, k: np.add(u, np.subtract(v, u) * 0.3) + n * k
    for k in (1, -1):
        r, t = mid(a, b, k), mid(c, d, k * 0.6)
        for quad in ([a, r, t, c], [r, b, d, t]):
            p.panel([tuple(q) for q in quad[::k]], strip)
        p.face([tuple(q) for q in (c, t, d)[::k]], [p.sheet.uv(strip, 0.01 * i, 0.5) for i in range(3)])


def tower(p, level):
    """Conning tower: long lower house with the gun platform aft, open bridge in front, shears for the masts."""
    n = (6, 4, 2)[level]
    foot, z0, z1, z2, z3 = 0.10, 0.165, 0.355, 0.495, 0.72
    low, high = rounded(-0.74, 0.60, 0.260, 0.30, 0.22, n), rounded(-0.68, 0.56, 0.222, 0.28, 0.20, n)
    f = 0.055 / (z1 - z0)
    band = [tuple(np.add(a, np.subtract(b, a) * f)) for a, b in zip(low, high)]
    loft(p, [(*q, z0) for q in low], [(*q, z0 + 0.055) for q in band], "sub", (0.33, 0.20), 1.4)  # drain slots at the foot
    loft(p, [(*q, z0 + 0.055) for q in band], [(*q, z1) for q in high], "house_plain")
    bridge = rounded(-0.67, 0.20, 0.215, 0.27, 0.12, n)
    shears = rounded(-0.27, 0.17, 0.125, 0.12, 0.14, n)
    slab_top(p, high, z1, "nonskid")
    if level == 2:
        loft(p, [(*q, z1) for q in bridge], [(*q, z2 + 0.05) for q in bridge], "house_plain")
        slab_top(p, bridge, z2 + 0.05, "dark")
    else:
        slab(p, rounded(-0.10, 0.74, 0.31, 0.10, 0.20, n), z1 - 0.012, z1 + 0.006, "nonskid", "steel")
        loft(p, [(*q, z1 - 0.02) for q in bridge], [(*q, z2) for q in bridge], "house_plain")
        slab_top(p, bridge, z2, "nonskid")
        front = rounded(-0.67, -0.18, 0.215, 0.27, 0, n)
        shield(p, front, z2, 0.095, [i for i in range(len(front)) if min(front[i][1], front[(i + 1) % len(front)][1]) > -0.2])
    loft(p, [(*q, z2) for q in shears], [(*q, z3) for q in grow(shears, -0.012)], "house_plain")
    slab_top(p, grow(shears, -0.012), z3, "dark")

    # Masts: attack and search periscope, snorkel, radar
    for y, top, r in ((-0.185, 0.93, 0.017), (-0.095, 1.00, 0.020), (0.00, 0.86, 0.028), (0.095, 0.90, 0.015))[:4 if level < 2 else 3]:
        k = 3 if level else 6
        p.cylinder(0, y, z3 - 0.01, top - 0.10, r + 0.004, r + 0.004, k, "steel", 0.2, cap="dark")
        p.cylinder(0, y, top - 0.10, top, r * 0.75, r * 0.6, k, "mast", 0.2, cap="dark")
    if level == 2:
        return
    p.box(-0.034, -0.045, 0.034, 0.050, 0.815, 0.872, "dark", "steel")  # snorkel head
    p.at(0, 0.095, 0.90, 25)
    p.box(-0.13, -0.012, 0.13, 0.012, 0, 0.075, "radar", "steel")
    p.at()
    pair_gun(p, level, 0, 0.47, z1 + 0.006, 180)
    if level:
        p.box(-0.055, 0.415, 0.055, 0.52, z1, z1 + 0.09, "gun", "steel")
        return

    # Bridge: ports, wind deflector, screen, compass, lookouts' rails
    skin = grow(front, 0.004)
    for a, b in zip(skin, skin[1:]):
        if max(a[1], b[1]) < -0.40:
            q, r = (tuple(np.add(a, np.subtract(b, a) * f)) for f in (0.18, 0.82))
            p.panel([(*q, z2 + 0.028), (*r, z2 + 0.028), (*r, z2 + 0.064), (*q, z2 + 0.064)], "glass")
    lip = [q for q in front if q[1] < -0.40]
    out = [q for q, r in zip(grow(front, 0.022), front) if r[1] < -0.40]
    back = [(q[0] * 0.86, q[1] + 0.022) for q in lip]
    for i in range(len(lip) - 1):
        a, b, c, d = lip[i], lip[i + 1], out[i + 1], out[i]
        thin(p, [(*d, z2 + 0.088), (*c, z2 + 0.088), (*b, z2 + 0.097), (*a, z2 + 0.097)], "steel")
        thin(p, [(*a, z2 + 0.094), (*b, z2 + 0.094), (*back[i + 1], z2 + 0.134), (*back[i], z2 + 0.134)], "canopy")
        wire(p, (*back[i], z2 + 0.134), (*back[i + 1], z2 + 0.134), 0.012)
    p.cylinder(0, -0.50, z2, z2 + 0.085, 0.020, 0.026, 6, "steel", 0.1, cap="glass")
    for s in (-1, 1):
        p.bar((s * 0.068, -0.36, z2), (s * 0.068, -0.36, z2 + 0.09), 0.018, "steel")  # target bearing sights
        p.bar((s * 0.068, -0.395, z2 + 0.10), (s * 0.068, -0.325, z2 + 0.10), 0.030, "dark", caps=True)
        p.box(s * 0.112 - 0.010, -0.36, s * 0.112 + 0.010, -0.33, z1 + 0.075, z1 + 0.095, "red" if s > 0 else "lamp")  # side lights
        ring = [(s * x, y, z2 + 0.13) for x, y in ((0.060, -0.17), (0.115, -0.17), (0.115, 0.06), (0.060, 0.06))]
        slab(p, [q[:2] for q in ring], z2 + 0.116, z2 + 0.13, "nonskid", "steel")  # lookouts
        railing(p, ring, 0.075, 0.12)
        p.bar((s * 0.085, 0.13, z2 - 0.01), (s * 0.095, 0.16, 0.99), 0.016, "steel", width_b=0.012)  # whip aerials
        p.bar((s * 0.085, 0.13, z2 - 0.01), (s * 0.086, 0.133, z2 + 0.05), 0.032, "white", caps=True)
        p.bar((s * 0.137, -0.03, z0), (s * 0.113, -0.03, z2), 0.050, "mast", 0.014)  # ladders
        for y in (0.30, 0.52):  # struts below the platform
            p.bar((s * 0.112, y, z1 - 0.09), (s * 0.147, y, z1 - 0.01), 0.018, "steel")
    path = rounded(-0.05, 0.72, 0.285, 0, 0.18, 4)
    railing(p, [(*q, z1 + 0.004) for q in path[1:] + path[:1]], 0.095, 0.16)
    p.box(-0.05, 0.215, 0.05, 0.265, z1, z1 + 0.06, "steel", "house_plain")  # ammunition
    p.bar((0, 0.725, z1), (0, 0.76, z1 + 0.24), 0.016, "steel", width_b=0.012)
    turns = [2 * math.pi * k / 8 for k in range(9)]  # direction finder
    for a, b in zip(turns, turns[1:]):
        p.bar(*((0.0, 0.148 + 0.034 * math.cos(t), z3 + 0.050 + 0.040 * math.sin(t)) for t in (a, b)), 0.012, "dark")


def build(sheet, level):
    """Ocean boat of the late 1940s: saddle tanks, planked casing, ship's bow, open bridge with a light gun behind it."""
    p = docks.Part(sheet)
    boat_hull(p, level)
    tower(p, level)
    for s in (-1, 1):
        fin(p, ((s * 0.10, -2.60, 0.150), (s * 0.10, -2.28, 0.150)), ((s * 0.34, -2.50, 0.165), (s * 0.34, -2.30, 0.165)), 0.030)
        fin(p, ((s * 0.04, 2.55, 0.030), (s * 0.02, 2.90, 0.030)), ((s * 0.25, 2.68, 0.030), (s * 0.25, 2.88, 0.030)), 0.030)
    fin(p, ((0, 2.74, -0.20), (0, 3.02, -0.20)), ((0, 2.84, 0.140), (0, 3.05, 0.140)), 0.030)
    if level == 2:
        return p, {}
    n = (10, 6)[level]
    h = deck_at(-2.02)
    p.cylinder(0, -2.02, h - 0.005, h + 0.06, 0.066, 0.066, n, "house_plain", 0.2)  # sonar dome
    p.cylinder(0, -2.02, h + 0.06, h + 0.095, 0.066, 0.036, n, "house_plain", 0.2, cap="steel")
    for y in (-1.42, 1.02, 1.78):  # hatches
        h = deck_at(y)
        p.cylinder(0, y, h - 0.01, h + 0.024, 0.056, 0.050, (8, 5)[level], "steel", 0.2, cap="dark")
    if level == 0:
        gear(p)
    return p, {}


def gear(p):
    """What stands on the casing and shows on the hull."""
    for y in (-1.42, 1.02, 1.78):
        h = deck_at(y) + 0.024
        p.bar((-0.03, y, h + 0.006), (0.03, y, h + 0.006), 0.014, "steel")
        p.bar((-0.018, y + 0.045, h), (0.018, y + 0.045, h), 0.020, "steel", caps=True)
    # Capstan, marker buoys, net cutter, jackstaff
    h = deck_at(-2.52)
    p.cylinder(0, -2.52, h - 0.01, h + 0.016, 0.044, 0.044, 8, "steel", 0.2, cap="steel")
    p.cylinder(0, -2.52, h + 0.016, h + 0.062, 0.022, 0.032, 8, "dark", 0.2, cap="steel")
    for y in (-1.70, 1.42):
        h = deck_at(y)
        p.cylinder(0, y, h - 0.01, h + 0.020, 0.044, 0.036, 8, "orange", 0.2, cap="white")
    a, b = np.array((0, -2.86, deck_at(-2.86) - 0.004)), np.array((0, -3.135, deck_at(-3.135) + 0.050))
    p.bar(a, b, 0.018, "steel", caps=True)
    p.bar((0, -3.125, deck_at(-3.12) - 0.01), b, 0.018, "steel")
    for k in range(5):
        q, r = a + (b - a) * (0.10 + 0.18 * k), a + (b - a) * (0.26 + 0.18 * k)
        blade(p, [tuple(q), tuple((q + r) / 2 + (0, -0.02, 0.040)), tuple(r)], "steel")
    # Sloping hatch for loading torpedoes, with its skid
    h = deck_at(-1.05)
    extrude(p, [(-1.12, h - 0.01), (-0.92, h - 0.01), (-0.92, h + 0.050), (-0.96, h + 0.050)], 0.052, "steel")
    p.bar((0, -1.08, h + 0.025), (0, -0.97, h + 0.062), 0.070, "dark", 0.012)
    # Jumping wires with insulators
    for a, b in (((0.036, -0.23, 0.715), (0.012, -2.84, deck_at(-2.84))), ((-0.036, -0.23, 0.715), (-0.012, -2.84, deck_at(-2.84))), ((0, 0.15, 0.715), (0, 2.42, deck_at(2.42)))):
        a, b = np.array(a), np.array(b)
        wire(p, a, b, 0.012, "dark")
        for f in (0.24, 0.255, 0.80) if b[1] < 0 else (0.11, 0.125, 0.85):
            p.bar(a + (b - a) * f, a + (b - a) * (f + 0.009), 0.021, "white", caps=True)
    p.bar((0, 2.42, deck_at(2.42) - 0.01), (0, 2.42, deck_at(2.42) + 0.03), 0.026, "steel", caps=True)
    p.bar((0, 2.62, deck_at(2.62) - 0.01), (0, 2.66, deck_at(2.62) + 0.17), 0.014, "steel", caps=True)
    for s in (-1, 1):
        for y in (-2.22, -1.16, 1.24, 2.02):  # bollards
            h, x = deck_at(y), section(y)[-1][0] - 0.030
            for v in (-0.032, 0.032):
                p.cylinder(s * x, y + v, h - 0.01, h + 0.036, 0.013, 0.017, 5, "dark", 0.1, cap="steel")
        for y in (-2.70, -1.62, 1.62):  # cleats
            h, x = deck_at(y), section(y)[-1][0] - 0.026
            p.bar((s * x, y - 0.035, h + 0.012), (s * x, y + 0.035, h + 0.012), 0.014, "steel", caps=True)
        for y0, y1 in ((-1.10, -0.10), (0.10, 0.92)):  # hand rails beside the tower
            x = section(y0)[-1][0] - 0.010
            railing(p, [(s * x, y0, 0.170), (s * x, y1, 0.170)], 0.080, 0.20)
            p.bar((s * x, y1, 0.165), (s * x, y1, 0.253), 0.014, "steel", caps=True)
        # Doors of the torpedo tubes, exhausts, vents of the tanks, guard over the propeller
        for y, z in ((-2.66, 0.062), (-2.90, 0.062)):
            for size, out, strip in ((1, 0.005, "dark"), (0.78, 0.009, "sub")):
                ring = [on_side(y - 0.085 * size * math.cos(t), z + 0.040 * size * math.sin(t), out) for t in np.arange(8) * math.pi / 4]
                p.face([(s * q[0], *q[1:]) for q in ring[::-s]], [p.sheet.uv(strip, q[1] * 0.2, 0.5 + q[2]) for q in ring[::-s]])
        for y in (1.50, 1.66):
            x = on_side(y, 0.05)[0]
            drum(p, (s * (x - 0.05), y, 0.060), (s * (x + 0.016), y + 0.015, 0.048), 0.021, "steel")
        for y in (-1.30, -0.60, 0.20, 0.95):
            a, b = section(y)[4], section(y)[5]
            quad = [np.add(a, np.subtract(b, a) * f) + (0.003, v, 0.007) for f, v in ((0.25, -0.07), (0.25, 0.07), (0.75, 0.07), (0.75, -0.07))]
            p.panel([(s * q[0], *q[1:]) for q in quad[::s]], "grille")
        path = [on_side(y, 0.045, out) for y, out in ((2.10, -0.01), (2.28, 0.07), (2.52, 0.10), (2.70, 0.13))]
        for a, b in zip(path, path[1:]):
            p.bar((s * a[0], *a[1:]), (s * b[0], *b[1:]), 0.020, "steel", caps=True)
