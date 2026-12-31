"""The model submarine_missile, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *

R, AXIS, WET = 0.42, -0.13, 0.05  # radius and height of the round hull, top of the black band at the water
HIGH, HALF = 0.348, 0.21  # the flat top over the missile tubes
FIRST, STEP, ROW = -0.76, 0.315, 0.098  # first hatch, distance between hatches, distance from the middle
OPEN = ((1, -1), (2, -1), (4, 1), (5, 1))  # hatch, side
FLAT = (-0.98, 1.62)
# Casing: y, how far it has risen from the round hull (0 lies on it), half breadth at the foot
CASING = ((2.68, -0.03, 0.08), (2.50, 0.17, 0.13), (2.28, 0.48, 0.185), (2.02, 0.78, 0.24), (1.80, 0.95, 0.275), (1.62, 1, 0.29), (-0.98, 1, 0.29),
          (-1.14, 0.80, 0.29), (-1.30, 0.25, 0.29), (-1.46, -0.03, 0.29))


def radius(y):
    if y < -2.45:
        return R * math.sqrt(max(1 - ((-2.45 - y) / 0.85) ** 2, 0)) ** 0.94
    return R if y < 0.75 else 0.004 + (R - 0.004) * (1 - min((y - 0.75) / 2.45, 1) ** 1.95)


def axis(y):
    """The hull tapers more from below than from above."""
    return AXIS + 0.09 * max((y - 0.75) / 2.45, 0) ** 2


def top_at(y, x=0.0):
    """Height of the round hull."""
    return axis(y) + math.sqrt(max(radius(y) ** 2 - x * x, 0))


def skin(p, quad):
    """Piece of hull given as (point, t on the sheet); below WET it turns into the black and red bottom paint."""
    uv = p.sheet.uv
    for side in (1, -1):
        ring = []
        for (a, s), (b, t) in zip(quad, quad[1:] + quad[:1]):
            da, db = (a[2] - WET) * side, (b[2] - WET) * side
            if da >= -1e-6:
                ring.append((a, s))
            if da * db < -1e-9:
                f = da / (da - db)
                ring.append((tuple(np.add(a, np.subtract(b, a) * f)), s + (t - s) * f))
        ring = [q for q, r in zip(ring, ring[1:] + ring[:1]) if math.dist(q[0], r[0]) > 1e-4]
        if len(ring) > 2 and max((q[0][2] - WET) * side for q in ring) > 1e-6:
            p.face([q for q, t in ring], [uv("sub", -q[1] * 0.2, min(t, 1)) if side > 0 else uv("boot", -q[1] * 0.12, min((WET - q[2]) * 4.9, 1)) for q, t in ring])


def both(p, ribs, skip=lambda a, b: False):
    """Skin of both sides between ribs that run from the bow aft, each from the top down."""
    for a, b in zip(ribs, ribs[1:]):
        for i in range(len(a) - 1):
            quad = [b[i + 1], b[i], a[i], a[i + 1]]
            if not skip(a[i + 1][0], b[i + 1][0]):
                skin(p, quad)
                skin(p, [((-q[0], *q[1:]), t) for q, t in quad[::-1]])


def fin(p, root, tip, thick):
    """Rudder or plane: root and tip are (front, back) edges; thickest in front, sharp behind, tiled without drain holes."""
    (a, b), (c, d) = root, tip
    n = np.cross(np.subtract(b, a), np.subtract(c, a))
    n = n / np.linalg.norm(n) * thick / 2
    mid = lambda u, v, k: np.add(u, np.subtract(v, u) * 0.3) + n * k
    for k in (1, -1):
        u, v = mid(a, b, k), mid(c, d, k * 0.6)
        for quad in ([a, u, v, c], [u, b, d, v]):
            p.panel([tuple(q) for q in quad[::k]], "sub", 0, (0.40, 0.98))
        p.face([tuple(q) for q in (c, v, d)[::k]], [p.sheet.uv("sub", 0.01 * i, 0.6) for i in range(3)])


def round_hull(p, level):
    n, under = (6, 3, 3)[level], ((95, 180), (100, 180), (100, 180))[level]
    ys = [-2.45 - 0.85 * math.sin(math.radians(a)) for a in ((90, 81, 68, 54, 38, 20, 0), (90, 74, 50, 24, 0), (90, 68, 38, 0))[level]]
    ys += [FLAT[0]] * (level == 0) + [0.75 + 2.45 * v for v in ((0, 0.20, 0.35, 0.50, 0.63, 0.76, 0.88, 1), (0, 0.30, 0.55, 0.78, 1), (0, 0.32, 0.65, 1))[level]]
    ribs = []
    for y in ys:
        r = radius(y)
        wet = max(math.acos(min((WET - axis(y)) / max(r, 0.01), 1)), math.radians(40))
        ribs.append([((r * math.sin(a), y, axis(y) + r * math.cos(a)), r * a * 1.55) for a in [wet * k / n for k in range(n + 1)] + [math.radians(a) for a in under]])
    # what the casing hides stays open for the tubes
    both(p, ribs, lambda a, b: a[1] > FLAT[0] - 0.01 and b[1] < FLAT[1] + 0.03 and max(a[0], b[0]) < 0.25)


def casing(p, level):
    """The turtleback: flat over the tubes, round shoulders, faired into the hull at both ends."""
    ribs = []
    for y, up, foot in CASING[::-1]:
        k = foot / 0.29
        rows = ((0, 0, 0.13), (HALF, 0, 0.21), (0.240, 0.016, 0.226), (0.263, 0.055, 0.25), (0.29, None, 0.40))
        rib = []
        for x, down, t in rows if level == 0 else [rows[i] for i in (0, 1, 3, 4)] if level == 1 else [rows[i] for i in (0, 1, 4)]:
            z = top_at(y, x * k)
            rib.append(((x * k, y, z - (0.008, 0.02, 0.03)[level] if down is None else z + (HIGH - down - z) * up - 0.004 * (up < 1)), t))
        ribs.append(rib)
    ribs = ribs if level < 2 else [ribs[i] for i in (0, 3, 4, 7, 9)]
    flat = lambda a, b: a[1] == FLAT[0] and b[1] == FLAT[1] and a[0] <= HALF
    both(p, ribs, flat if level == 0 else lambda a, b: False)


def ring(x, y, z, r, n=12):
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n), z) for k in range(n)]


def disc(p, points, strip, t=0.5):
    p.face(points, [p.sheet.uv(strip, 0.02 * math.cos(2 * math.pi * k / len(points)), t + 0.4 * math.sin(2 * math.pi * k / len(points))) for k in range(len(points))])


def tubes_deck(p):
    """Top of the casing with round holes where hatches stand open, and all sixteen hatches."""
    uv, z = p.sheet.uv, HIGH
    mark = lambda q: uv("sub", -q[1] * 0.2, 0.13 + 0.08 * abs(q[0]) / HALF)
    for s in (1, -1):
        at = FLAT[0]
        for k in range(9):
            y = FIRST + STEP * k
            if k < 8 and (k, s) not in OPEN:
                closed_hatch(p, s, y)
                continue
            a, b = (y - STEP / 2, y + STEP / 2) if k < 8 else (FLAT[1], 0)
            if a > at + 1e-6:
                quad = [(0, at, z), (s * HALF, at, z), (s * HALF, a, z), (0, a, z)][::s]
                p.face(quad, [mark(q) for q in quad])
            if k == 8:
                break
            at, x, hole = b, s * ROW, ring(s * ROW, y, z, 0.074)
            low, high = min(0, s * HALF), max(0, s * HALF)
            corners = [(high, b, z), (low, b, z), (low, a, z), (high, a, z)]
            for q in range(4):
                fan = [hole[(q * 3 + i) % 12] for i in range(4)]
                for c, d in zip(fan, fan[1:]):
                    p.face([corners[q], d, c], [mark(v) for v in (corners[q], d, c)])
                p.face([corners[q - 1], corners[q], fan[0]], [mark(v) for v in (corners[q - 1], corners[q], fan[0])])
            open_hatch(p, s, x, y, hole)


def closed_hatch(p, s, y):
    x, z = s * ROW, HIGH
    a, b = x - 0.086, x + 0.088
    p.panel([(a, y - 0.118, z + 0.004), (b, y - 0.118, z + 0.004), (b, y + 0.118, z + 0.004), (a, y + 0.118, z + 0.004)], "dark")
    loft(p, ring(x, y, z + 0.003, 0.084, 10), ring(x, y, z + 0.013, 0.064, 10), "white", (0.2, 0.8))
    disc(p, ring(x, y, z + 0.013, 0.064, 10), "dark")
    p.bar((x + s * 0.040, y, z + 0.018), (x + s * 0.098, y, z + 0.014), 0.040, "steel", 0.016)  # hinge


def open_hatch(p, s, x, y, hole):
    z, n = HIGH, 12
    loft(p, ring(x, y, z, 0.086), ring(x, y, z + 0.022, 0.074), "white", (0.2, 0.8))
    deep = ring(x, y, z - 0.10, 0.074)
    loft(p, deep[::-1], ring(x, y, z + 0.022, 0.074)[::-1], "steel")
    disc(p, deep, "dark")
    loft(p, ring(x, y, z - 0.10, 0.056, 8), ring(x, y, z - 0.035, 0.050, 8), "missile")
    nose = ring(x, y, z - 0.035, 0.050, 8)
    for a, b in zip(nose, nose[1:] + nose[:1]):
        p.face([a, b, (x, y, z + 0.022)], [p.sheet.uv("orange" if y < 0.3 else "white", 0.01 * i, 0.5) for i in range(3)])
    # Lid, hinged outboard and leaning a little outwards
    c, u, v = np.array((x + s * 0.112, y, z + 0.120)), np.array((0, 1.0, 0)), np.array((s * 0.26, 0, 0.966))
    out = np.array((s * 0.966, 0, -0.26))
    turn = [2 * math.pi * k / n for k in range(n)][::-s]
    lid = lambda r, d: [tuple(c + (u * math.cos(t) + v * math.sin(t)) * r + out * d) for t in turn]
    inner, outer = lid(0.078, -0.012), lid(0.074, 0.016)
    loft(p, outer, inner, "white", (0.2, 0.8))
    disc(p, inner, "steel")
    disc(p, outer[::-1], "sub", 0.66)
    p.bar((x + s * 0.092, y, z - 0.004), tuple(c + out * 0.024 + v * 0.02), 0.040, "steel", 0.018)


def fairwater(p, level):
    """Sail with a flared foot, open bridge in front and the masts behind it."""
    n, z0, z1, z2 = (6, 4, 2)[level], 0.235, 0.69, 0.76
    shape = lambda w, a, b: rounded(a, b, w, 0.26, 0.42, n)
    foot, neck, head = shape(0.270, -1.985, -1.00), shape(0.224, -1.945, -1.05), shape(0.192, -1.895, -1.10)
    if level < 2:
        loft(p, [(*q, z0) for q in foot], [(*q, 0.37) for q in neck], "sub", (0.98, 0.80))
        loft(p, [(*q, 0.37) for q in neck], [(*q, z1) for q in head], "sub", (0.80, 0.37))
    else:
        loft(p, [(*q, z0) for q in neck], [(*q, z2) for q in head], "sub", (0.98, 0.37))
        slab_top(p, head, z2, "dark")
    if level < 2:
        front = [q for q in head if q[1] < -1.60]
        well, rear = front + [(front[-1][0], -1.52), (front[0][0], -1.52)], [(front[-1][0], -1.52)] + [q for q in head if q[1] > -1.60] + [(front[0][0], -1.52)]
        rear = [q for q, r in zip(rear, rear[1:] + rear[:1]) if math.dist(q, r) > 1e-4]
        slab_top(p, well, z1, "nonskid")
        shield(p, well, z1, z2 - z1, [len(front)], "dark")
        loft(p, [(*q, z1) for q in rear], [(*q, z2) for q in rear], "sub", (0.45, 0.33))
        slab_top(p, rear, z2, "dark")
    for s in (-1, 1):  # sail planes
        fin(p, ((s * 0.085, -1.72, 0.545), (s * 0.085, -1.40, 0.545)), ((s * 0.385, -1.65, 0.545), (s * 0.385, -1.44, 0.545)), 0.036)
    masts = ((-1.45, 0.012, 1.06, 0.017), (-1.375, -0.020, 1.11, 0.020), (-1.285, 0.0, 0.93, 0.024), (-1.20, 0.012, 0.98, 0.028), (-1.135, -0.004, 1.02, 0.012))
    if level == 2:
        return p.box(-0.022, -1.42, 0.022, -1.36, z2, 1.05, "steel")
    k = (6, 4)[level]
    for i, (y, x, top, r) in enumerate(masts if level == 0 else masts[1:4]):
        mid = top - (0.12 if r < 0.021 else 0.05)
        p.cylinder(x, y, z2 - 0.01, mid, r + 0.004, r + 0.004, k, "steel", 0.2, cap="dark")
        if level == 0:
            p.cylinder(x, y, mid, top, r * 0.72, r * 0.62, k, "mast", 0.2, cap="glass" if i < 2 else "dark")
    p.at(0, -1.285, 0.92, 24)  # surface search radar
    p.box(-0.105, -0.014, 0.105, 0.014, 0, 0.060, "radar", "steel")
    p.at()
    if level:
        return
    p.box(-0.026, -1.238, 0.050, -1.160, 0.955, 1.010, "dark", "steel")  # snorkel head
    # Windows round the front, wind screen, bridge gear, lamps, ladder
    f = (0.615 - 0.37) / (z1 - 0.37)
    level_at = lambda z, by: [tuple(np.add(a, np.subtract(b, a) * (z - 0.37) / (z1 - 0.37))) for a, b in zip(grow(neck, by), grow(head, by))]
    lower, upper = level_at(0.612, 0.004), level_at(0.660, 0.004)
    for i in range(len(head)):
        j = (i + 1) % len(head)
        if max(head[i][1], head[j][1]) < -1.63:
            g = lambda ends, t: tuple(np.add(ends[i], np.subtract(ends[j], ends[i]) * t))
            p.panel([(*g(lower, 0.12), 0.612), (*g(lower, 0.88), 0.612), (*g(upper, 0.88), 0.660), (*g(upper, 0.12), 0.660)], "glass")
    lip = [q for q in front if q[1] < -1.70]
    for a, b in zip(lip, lip[1:]):
        c, d = ((q[0] * 0.86, q[1] + 0.020) for q in (b, a))
        thin(p, [(*a, z2 - 0.004), (*b, z2 - 0.004), (*c, z2 + 0.045), (*d, z2 + 0.045)], "canopy")
    p.cylinder(0, -1.72, z1, z1 + 0.090, 0.018, 0.024, 6, "steel", 0.1, cap="glass")
    p.bar((0.052, -1.57, z1), (0.056, -1.55, 1.04), 0.014, "steel", width_b=0.010)
    p.box(-0.014, -1.565, 0.014, -1.540, z2 - 0.02, z2 + 0.055, "steel", "lamp")
    for s in (-1, 1):
        x = 0.1015
        p.box(s * x - 0.010, -1.55, s * x + 0.010, -1.52, 0.625, 0.648, "red" if s > 0 else "lamp")
        p.bar((s * 0.1185, -1.30, 0.36), (s * 0.1005, -1.30, z1), 0.044, "mast", 0.012)


def screw(p):
    """Seven curved blades, the upper ones just out of the water."""
    y = 3.16
    for k in range(7):
        a = 2 * math.pi * k / 7 + math.pi / 2
        at = lambda r, t, v: (r * math.cos(a + t), y + v, axis(y) + r * math.sin(a + t))
        thin(p, [at(0.015, -0.5, -0.03), at(0.015, 0.5, 0.03), at(0.165, 0.68, 0.035), at(0.175, 0.20, -0.02)], "steel")


def build(sheet, level):
    """The largest boat, on the surface: broad round hull, sixteen missile tubes under a turtleback behind the sail."""
    p = docks.Part(sheet)
    round_hull(p, level)
    casing(p, level)
    fairwater(p, level)
    fin(p, ((0, 2.72, -0.10), (0, 3.06, -0.10)), ((0, 2.84, 0.42), (0, 3.08, 0.42)), 0.046)  # rudders and tail planes
    for s in (-1, 1):
        fin(p, ((s * 0.03, 2.66, -0.03), (s * 0.03, 3.04, -0.03)), ((s * 0.50, 2.80, 0.085), (s * 0.50, 3.04, 0.085)), 0.046)
        fin(p, ((s * 0.505, 2.76, -0.18), (s * 0.505, 3.08, -0.18)), ((s * 0.505, 2.83, 0.23), (s * 0.505, 3.06, 0.23)), 0.034)
    if level == 0:
        tubes_deck(p)
        screw(p)
        gear(p)
    elif level == 1:
        for k in range(8):
            for s in (1, -1):
                low, high = (ring(s * ROW, FIRST + STEP * k, HIGH + z, r, 6) for z, r in ((0, 0.086), (0.014, 0.062)))
                loft(p, low, high, "white", (0.2, 0.8))
                disc(p, high, "dark")
    else:
        for s in (1, -1):
            p.flat(s * ROW - 0.045, -0.84, s * ROW + 0.045, 1.52, HIGH + 0.008, "steel")
    return p, {}


def gear(p):
    """What stands on the hull, and the painted lines."""
    fin(p, ((0, 2.74, -0.52), (0, 3.02, -0.52)), ((0, 2.70, -0.16), (0, 3.06, -0.16)), 0.046)
    p.box(-0.016, 2.93, 0.016, 2.975, 0.405, 0.445, "steel", "lamp")
    for s in (1, -1):
        line(p, (s * 0.200, FLAT[0]), (s * 0.200, FLAT[1]), HIGH + 0.004, 0.013)
        ys = (-2.98, -2.80, -2.62, -2.45, -2.02)
        for a, b in zip(ys, ys[1:]):  # walkway on the fore deck
            x = 0.105
            quad = [(x - 0.007, a, top_at(a, x) + 0.004), (x + 0.007, a, top_at(a, x + 0.007) + 0.004), (x + 0.007, b, top_at(b, x + 0.007) + 0.004), (x - 0.007, b, top_at(b, x) + 0.004)]
            p.panel([(s * q[0], *q[1:]) for q in quad[::s]], "white")
        # Rails clear of the open hatches
        for y0, y1 in ((-0.94, 0.28), (0.96, 1.60)) if s > 0 else ((0.10, 1.60),):
            railing(p, [(s * 0.214, y0, HIGH - 0.002), (s * 0.214, y1, HIGH - 0.002)], 0.075, 0.31, 1)
            p.bar((s * 0.214, y1, HIGH - 0.01), (s * 0.214, y1, HIGH + 0.082), 0.014, "steel", caps=True)
        for y in (-2.68, -2.16):  # bollards
            for v in (-0.032, 0.032):
                z = top_at(y, 0.155)
                p.cylinder(s * 0.155, y + v, z - 0.012, z + 0.040, 0.014, 0.018, 4, "dark", 0.1, cap="steel")
        y0, y1, x = -2.30, -1.55, R * 0.90  # listening array along the side
        z = top_at(0, x)
        p.bar((s * x, y0, z), (s * x, y1, z), 0.035, "sub", 0.06, caps=True)
    # Escape and entry hatches, sonar domes, housing of the towed array
    for y in (-2.30, 1.78):
        z = top_at(y) if y < 0 else 0.338
        p.cylinder(0, y, z - 0.012, z + 0.012, 0.066, 0.056, 8, "white", 0.2, cap="steel")
        p.bar((-0.03, y, z + 0.016), (0.03, y, z + 0.016), 0.013, "steel")
    z, base = top_at(-2.72), rounded(-2.79, -2.60, 0.066, 0.06, 0.12, 4)
    loft(p, [(*q, z - 0.02) for q in base], [(*q, z + 0.075) for q in grow(base, -0.010)], "dark")
    slab_top(p, grow(base, -0.010), z + 0.075, "steel")
    p.bar((0.276, 1.60, 0.262), (0.276, -0.92, 0.262), 0.036, "steel", caps=True)
