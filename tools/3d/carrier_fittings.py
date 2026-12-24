"""Flight decks, hangar sides, galleries, deck vehicles and propeller aircraft shared by the carriers in models/."""
from fittings import *


def mirrored(p, s, quad, strip, **more):
    """Panel given for the port side (seen from outside), or its mirror image."""
    p.panel(quad if s > 0 else [(-quad[i][0], *quad[i][1:]) for i in (1, 0, 3, 2)], strip, **more)


def planked_deck(p, level, plan, wells=(), strip="teak", thick=0.08, lane=0.36):
    """Flight deck through plan = (y, half breadth, height) from bow to stern, planks across the ship between steel
    tie-down strips; its lowered ends are steel. wells (x0, x1, y0, y1) stay open."""
    uv, ys, halves = p.sheet.uv, [q[0] for q in plan], [q[1] for q in plan]
    for (ya, wa, za), (yb, wb, zb) in zip(plan, plan[1:]):
        for s in (1, -1):
            mirrored(p, s, [(wa, ya, za - thick), (wb, yb, zb - thick), (wb, yb, zb), (wa, ya, za)], "steel")
        shut = max([w[1] + 0.3 for w in wells if ya < w[3] and yb > w[2]], default=0)  # below a well only the overhang has an underside
        for s in (1, -1):
            mirrored(p, s, [(wa, ya, za - thick), (shut, ya, za - thick), (shut, yb, zb - thick), (wb, yb, zb - thick)], "dark")
        if za != zb:
            p.panel([(-wa, ya, za), (wa, ya, za), (wb, yb, zb), (-wb, yb, zb)], "deck")
    for (y, w, z), s in ((plan[0], 1), (plan[-1], -1)):
        p.panel([(-w * s, y, z - thick), (w * s, y, z - thick), (w * s, y, z), (-w * s, y, z)], "steel")
    flat = [q for q in plan if q[2] == max(r[2] for r in plan)]
    y0, y1, z = flat[0][0], flat[-1][0], flat[0][2]
    if level == 2:
        ring = [(w, y) for y, w, _ in flat] + [(-w, y) for y, w, _ in flat[::-1]]
        return p.face([(x, y, z) for x, y in ring], [uv(strip, y * 0.065, 0.5 + x / 2.4) for x, y in ring])
    lane *= (1, 3)[level]
    for k in range(math.ceil((y1 - y0) / lane)):
        a, b = y0 + k * lane, min(y0 + (k + 1) * lane, y1)
        steel = a + 0.028 if level == 0 else a
        inner = [v for v in ys + [v for w in wells for v in w[2:]] if a + 1e-6 < v < b - 1e-6]
        cuts = sorted({a, b, steel, *inner})
        for c, e in zip(cuts, cuts[1:]):
            wc, we = np.interp((c, e), ys, halves)
            holes = [w for w in wells if w[2] < (c + e) / 2 < w[3]]
            for xs in ([(-wc, wc, we, -we)] if not holes else [(-wc, holes[0][0], holes[0][0], -we), (holes[0][1], wc, we, holes[0][1])]):
                ring = list(zip(xs, (c, c, e, e)))
                p.face([(x, y, z) for x, y in ring], [uv("steel" if e <= steel + 1e-6 else strip, x * 0.065 + k * 0.37, (y - a) / lane) for x, y in ring])


def lift_well(p, half, y0, y1, z, deep):
    """Open lift shaft in the flight deck with the platform deep below it."""
    low = z - deep
    for a, b in (((-half, y1), (half, y1)), ((half, y1), (half, y0)), ((half, y0), (-half, y0)), ((-half, y0), (-half, y1))):
        p.wall_of(a, b, low, z, "house_plain")
    p.flat(-half, y0, half, y1, low, "nonskid")


def hangar_side(p, level, s, x, y0, y1, z0, z1, doors, open_doors=(), deep=0.12):
    """Side of the hangar: gallery deck above, plating between door openings (y0, y1), shutters inside them, some rolled up."""
    if level == 2:
        return mirrored(p, s, [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], "house")
    head = z1 - 0.115
    mirrored(p, s, [(x, y0, head), (x, y1, head), (x, y1, z1), (x, y0, z1)], "house_plain")
    edges = [y0] + [v for door in doors for v in door] + [y1]
    for a, b in zip(edges[::2], edges[1::2]):
        mirrored(p, s, [(x, a, z0), (x, b, z0), (x, b, head), (x, a, head)], "house")
    for i, (a, b) in enumerate(doors):
        v, sill = x - deep, head - (0.09 if i in open_doors else head - z0)
        for y, w in ((a, -1), (b, 1)):  # jambs
            mirrored(p, s, [(x, y, z0), (v, y, z0), (v, y, head), (x, y, head)] if w < 0 else [(v, y, z0), (x, y, z0), (x, y, head), (v, y, head)], "steel")
        mirrored(p, s, [(v, a, sill), (v, b, sill), (v, b, head), (v, a, head)], "grille")
        if i in open_doors:
            mirrored(p, s, [(v - 0.02, a, z0), (v - 0.02, b, z0), (v - 0.02, b, sill), (v - 0.02, a, sill)], "dark")


def ledge(p, side, y0, y1, x0, x1, z, deep, top="nonskid", face=0.03, wall=0.0):
    """Gallery or sponson between x0 and x1 with a front edge of height face, a slanting underside down to z - deep
    and, if wall is given, a splinter shield."""
    a, b, low = z - deep, z - face, 0.12 if y1 - y0 > 0.5 else 0.03
    mirrored(p, side, [(x0, y0, z), (x1, y0 + low, z), (x1, y1 - low, z), (x0, y1, z)], top)
    mirrored(p, side, [(x1, y0 + low, b), (x1, y1 - low, b), (x1, y1 - low, z), (x1, y0 + low, z)], "steel")
    mirrored(p, side, [(x0, y0 + low, a), (x0, y1 - low, a), (x1, y1 - low, b), (x1, y0 + low, b)], "house_plain")
    mirrored(p, side, [(x0, y0, z - face), (x1, y0 + low, b), (x1, y0 + low, z), (x0, y0, z)], "steel")
    mirrored(p, side, [(x1, y1 - low, b), (x0, y1, z - face), (x0, y1, z), (x1, y1 - low, z)], "steel")
    for tri in ([(x0, y0 + low, a), (x1, y0 + low, b), (x0, y0, b)], [(x1, y1 - low, b), (x0, y1 - low, a), (x0, y1, b)]):
        ring = tri if side > 0 else [(-x, y, h) for x, y, h in tri[::-1]]
        p.face(ring, [p.sheet.uv("house_plain", q[0] * 0.2, (z - q[2]) / deep) for q in ring])
    if wall:
        for u, v in (((x1, y0 + low), (x1, y1 - low)), ((x0 + 0.23, y0 + low * 0.5), (x1, y0 + low)), ((x1, y1 - low), (x0 + 0.23, y1 - low * 0.5))):
            thin(p, [(side * u[0], u[1], z), (side * v[0], v[1], z), (side * v[0], v[1], z + wall), (side * u[0], u[1], z + wall)], "house_plain")


def catwalk(p, level, side, y0, y1, x, z, wide=0.095, step=0.30):
    """Walkway below the edge of the flight deck: long ones carry light guns behind a shield, short ones a rail."""
    far = x + wide
    mirrored(p, side, [(x, y0, z), (far, y0, z), (far, y1, z), (x, y1, z)], "nonskid")
    if level:
        if level == 2:
            return mirrored(p, side, [(far, y0, z - 0.03), (far, y1, z - 0.03), (far, y1, z + 0.06), (far, y0, z + 0.06)], "house_plain")
        return thin(p, [(side * far, y0, z - 0.03), (side * far, y1, z - 0.03), (side * far, y1, z + 0.06), (side * far, y0, z + 0.06)], "house_plain")
    mirrored(p, side, [(x - 0.06, y0, z - 0.05), (x - 0.06, y1, z - 0.05), (far, y1, z - 0.02), (far, y0, z - 0.02)], "dark")
    mirrored(p, side, [(far, y0, z - 0.02), (far, y1, z - 0.02), (far, y1, z), (far, y0, z)], "steel")
    if y1 - y0 < 0.9:
        return railing(p, [(side * (far - 0.008), y0, z), (side * (far - 0.008), y1, z)], 0.075, 0.3, 1)
    thin(p, [(side * far, y0, z), (side * far, y1, z), (side * far, y1, z + 0.062), (side * far, y0, z + 0.062)], "house_plain")
    count = min(int((y1 - y0 - 0.1) / step), 4)
    for k in range(count):
        light_gun(p, side * (x + wide * 0.45), (y0 + y1) / 2 + (k - (count - 1) / 2) * step, z, side * 90)


def open_gun(p, level, x, y, z, turn):
    """Single 5-inch gun without a house, pointing to local -y."""
    p.at(x, y, z, turn)
    if level:
        p.bar((0, 0.08, 0.10), (0, -0.30, 0.17), 0.06, "steel", 0.05, caps=True)
        return p.at()
    p.cylinder(0, 0, 0, 0.05, 0.085, 0.075, 7, "steel", 0.2, cap="deck")
    p.box(-0.055, -0.05, 0.055, 0.08, 0.05, 0.12, "gun", "steel")
    p.bar((0, 0.12, 0.115), (0, -0.09, 0.145), 0.055, "dark", caps=True)
    p.bar((0, -0.08, 0.144), (0, -0.32, 0.178), 0.030, "steel", width_b=0.020, caps=True)
    p.at()


def bedspring(p, level, x, y, z, wide, high, turn=0):
    """Large flat air search aerial on its turning gear, facing local -y."""
    p.at(x, y, z, turn)
    p.bar((0, 0, 0), (0, 0, high * 0.6), 0.055, "steel")
    p.box(-wide / 2, -0.055, wide / 2, -0.03, 0.03, 0.03 + high, "radar", "steel")
    if level == 0:
        for v in (0.09, high - 0.05):
            p.bar((-wide * 0.42, -0.015, v), (wide * 0.42, -0.015, v), 0.03, "steel")
        p.box(-0.10, -0.050, 0.10, -0.034, 0.03 + high, 0.085 + high, "lattice", "steel")
    p.at()


def edge_crane(p, level, x, y, z, along):
    """Boat and aircraft crane at the deck edge, its lattice jib lowered along the ship (along = 1 aft, -1 forward)."""
    p.bar((x, y, z - 0.30), (x, y, z + 0.40), 0.085, "steel", width_b=0.05, caps=True)
    p.bar((x, y + along * 0.03, z + 0.17), (x, y + along * 0.92, z + 0.30), 0.075, "lattice", 0.085, width_b=0.04, caps=True)
    if level == 0:
        for t in (0.55, 0.90):
            wire(p, (x, y, z + 0.39), (x, y + along * t, z + 0.21 + 0.10 * t), 0.014, "dark")
        p.box(x - 0.05, y - along * 0.10 - 0.05, x + 0.05, y - along * 0.10 + 0.05, z, z + 0.12, "house_plain", "steel")


def barrier(p, y, half, z):
    """Wire crash barrier across the flight deck, raised on its two posts."""
    for s in (-1, 1):
        p.bar((s * half, y, z), (s * half, y + 0.02, z + 0.115), 0.030, "steel", caps=True)
    for h in (0.045, 0.100):
        thin(p, [(-half, y, z + h), (half, y, z + h), (half, y, z + h + 0.012), (-half, y, z + h + 0.012)], "dark")


def piston_plane(p, level, x, y, z, turn, size=0.60, folded=False, heavy=False, strip="navy"):
    """Propeller aircraft of the 1940s resting on its tail wheel, nose to local -y; size is its length. heavy: a bomber
    with a long canopy. 90 triangles or fewer, 24 and 6 in the lower levels."""
    p.at(x, y, z, turn)

    def at(u, v, w):  # shares of the length, nose at v = -0.5; the tail hangs lower
        return (u * size, v * size, (w + 0.146 - 0.125 * v) * size)
    if level == 2:
        ridge = [at(0, -0.46, 0.09), at(0, 0.46, 0.05)]
        for s in (1, -1):
            quad = [at(s * 0.11, -0.46, -0.08), at(s * 0.06, 0.48, -0.04)]
            p.panel([*quad, ridge[1], ridge[0]] if s > 0 else [quad[1], quad[0], ridge[0], ridge[1]], strip)
        half = 0.26 if folded else 0.60
        p.panel([at(-half, -0.23, 0.02), at(half, -0.23, 0.02), at(half, -0.04, 0.02), at(-half, -0.04, 0.02)], strip)
        return p.at()
    if level:
        p.bar(at(0, -0.46, 0), at(0, 0.47, 0.01), 0.13 * size, strip, 0.15 * size, width_b=0.04 * size, caps=True)
    else:
        n, uv = 6, p.sheet.uv
        rings = [[at(w * math.cos(k * math.pi / 3), v, c + h * math.sin(k * math.pi / 3)) for k in range(n)]
                 for v, w, h, c in ((-0.46, 0.070, 0.074, 0), (-0.12, 0.072, 0.094, 0), (0.20, 0.046, 0.060, 0.008), (0.48, 0.010, 0.022, 0.020))]
        for i, (a, b) in enumerate(zip(rings, rings[1:])):
            for k in range(n):
                j, rows = (k + 1) % n, [0.45 - 0.5 * math.sin(q * math.pi / 3) for q in (k, k + 1)]
                p.face([a[k], b[k], b[j], a[j]], [uv(strip, 0.10 + 0.05 * v, t) for v, t in ((i, rows[0]), (i + 1, rows[0]), (i + 1, rows[1]), (i, rows[1]))])
        p.face(rings[0], [uv("dark", 0.01 * k, 0.5) for k in range(n)])
        v0, v1 = (-0.18, 0.16) if heavy else (-0.14, 0.09)
        foot = [at(-0.040, v0 - 0.05, 0.075), at(0.040, v0 - 0.05, 0.075), at(0.034, v1 + 0.06, 0.050), at(-0.034, v1 + 0.06, 0.050)]
        roof = [at(-0.022, v0, 0.140), at(0.022, v0, 0.140), at(0.020, v1, 0.130), at(-0.020, v1, 0.130)]
        for i in range(4):
            j = (i + 1) % 4
            p.panel([foot[i], foot[j], roof[j], roof[i]], "canopy")
        p.panel(roof, "canopy")
        for a in (0.5, 0.5 + math.pi / 2):  # four-bladed propeller
            c, e = math.cos(a), math.sin(a)
            blade(p, [at(c * u - e * w, -0.485, e * u + c * w) for u, w in ((-0.185, -0.014), (0.185, -0.014), (0.185, 0.014), (-0.185, 0.014))], "dark")
        for s in (-1, 1):  # legs with their wheels
            blade(p, [(s * 0.135 * size, v * size, h * size) for v, h in ((-0.19, 0), (-0.13, 0), (-0.135, 0.13), (-0.175, 0.13))], "dark")
        blade(p, [at(-0.20, 0.36, 0.035), at(0.20, 0.36, 0.035), at(0.17, 0.46, 0.035), at(-0.17, 0.46, 0.035)], strip)
    blade(p, [at(0, 0.30, 0.03), at(0, 0.485, 0.02), at(0, 0.49, 0.18), at(0, 0.42, 0.19)], strip)
    hinge = 0.23
    for s in (-1, 1):
        if folded:
            if level == 0:
                blade(p, [at(s * 0.04, -0.26, -0.045), at(s * hinge, -0.24, -0.030), at(s * hinge, -0.05, -0.030), at(s * 0.04, -0.03, -0.045)], strip)
            blade(p, [at(s * hinge, -0.24, -0.030), at(s * hinge, -0.05, -0.030), at(s * 0.15, -0.09, 0.30), at(s * 0.15, -0.19, 0.30)], strip)
        else:
            blade(p, [at(s * 0.04, -0.26, -0.045), at(s * 0.63, -0.20, 0.015), at(s * 0.63, -0.10, 0.015), at(s * 0.04, -0.02, -0.045)], strip)
    p.at()


def tractor(p, x, y, z, turn):
    """Low aircraft tractor, about 2.5 m long."""
    p.at(x, y, z, turn)
    p.box(-0.045, -0.085, 0.045, 0.080, 0.022, 0.060, "crane")
    p.box(-0.035, -0.080, 0.035, -0.020, 0.059, 0.080, "crane")
    p.box(-0.028, 0.030, 0.028, 0.050, 0.059, 0.100, "dark")
    for v in (-0.050, 0.050):
        p.box(-0.054, v - 0.020, 0.054, v + 0.020, 0, 0.040, "dark")
    p.at()


def crash_truck(p, x, y, z, turn):
    """Small fire truck with foam tank and ladder."""
    p.at(x, y, z, turn)
    p.box(-0.055, -0.140, 0.055, 0.140, 0.030, 0.070, "red")
    p.box(-0.050, -0.090, 0.050, -0.030, 0.069, 0.125, "glass", "red")
    p.box(-0.050, -0.010, 0.050, 0.130, 0.069, 0.110, "red", "steel")
    p.bar((0.028, -0.06, 0.137), (0.028, 0.14, 0.120), 0.022, "white", 0.012)
    for v in (-0.085, 0.085):
        p.box(-0.062, v - 0.026, 0.062, v + 0.026, 0, 0.050, "dark")
    p.at()


def crash_crane(p, x, y, z, turn):
    """Mobile crane that clears wrecked aircraft, jib to local -y."""
    p.at(x, y, z, turn)
    p.box(-0.080, -0.160, 0.080, 0.170, 0.045, 0.095, "crane")
    p.box(-0.055, 0.040, 0.055, 0.150, 0.094, 0.180, "crane", "steel")
    for s in (-1, 1):
        p.bar((s * 0.055, -0.10, 0.09), (0, -0.30, 0.36), 0.026, "crane")
        p.bar((s * 0.050, 0.12, 0.175), (0, -0.30, 0.36), 0.013, "dark")
    p.bar((0, -0.30, 0.365), (0, -0.30, 0.20), 0.014, "dark")
    p.box(-0.018, -0.318, 0.018, -0.282, 0.165, 0.205, "hazard")
    for v in (-0.11, 0.11):
        p.box(-0.092, v - 0.034, 0.092, v + 0.034, 0, 0.068, "dark")
    p.at()
