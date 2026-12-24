"""Hulls with form, deckhouses, guns, funnels, masts and deck gear shared by the detailed warships in models/.

side is 1 (port, +x) or -1. Guns and directors point to local -y before they are turned.
"""
from warships import *

# Half breadth along the hull: 0 stern to 1 bow, share of the full breadth on deck and on the water
LINES = ((0, 0.32, 0.16), (0.005, 0.50, 0.32), (0.016, 0.63, 0.44), (0.038, 0.73, 0.56), (0.08, 0.83, 0.71), (0.14, 0.91, 0.85), (0.22, 0.97, 0.95),
         (0.32, 1, 0.99), (0.56, 1, 0.99), (0.64, 0.97, 0.92), (0.70, 0.92, 0.80), (0.76, 0.835, 0.64), (0.82, 0.71, 0.45), (0.87, 0.565, 0.29),
         (0.91, 0.425, 0.175), (0.945, 0.285, 0.095), (0.975, 0.14, 0.04), (0.992, 0.055, 0.018), (1, 0.018, 0.012))
SPARSE = (tuple(LINES), tuple(LINES[i] for i in (0, 1, 3, 4, 6, 8, 10, 12, 13, 14, 15, 16, 18)), tuple(LINES[i] for i in (0, 2, 4, 6, 8, 11, 13, 15, 18)))
# Rows of plating: share of the height above the boot line, overhang at stern and stem as a share of the full one, share of the flare
ROWS = ((0, 0, 0, 0), (0.36, 0.60, 0.24, 0.15), (0.72, 0.92, 0.58, 0.48), (1, 1, 1, 1))


# Pieces other ships could use

def shaped_hull(p, level, stern, stem, wide, deck, sheer, lines=LINES, under=(0.22, 0.42), wood=(-9, 9)):
    """Hull with raked stem, hollow flare, rounded stern and a keel. stern and stem are the ends of the deck,
    under how far the waterline ends inside them. Planks lie between the two y of wood, steel elsewhere.
    Sets p.rise and p.edge (points of the deck edge, starboard side mirrored) and returns the deck's height."""
    uv, half, low, boot = p.sheet.uv, wide / 2, 0.035, 0.07
    long = stern - stem

    def lift(y):
        s = (stern - y) / long
        return sheer * max(0, (s - 0.7) / 0.3) ** 1.5 + sheer * 0.3 * max(0, (0.12 - s) / 0.12)
    ys = [stern - s * long for s, *_ in lines]
    p.rise = lambda y: float(np.interp(y, ys[::-1], [lift(v) for v in ys[::-1]]))
    ribs = []
    for (s, top, water), y in zip(lines, ys):
        high = deck + lift(y)

        def at(k, aft, fore, flare):
            return (half * (water + (top - water) * flare), stern - under[0] * (1 - aft) - s * (long - under[0] * (1 - aft) - under[1] * (1 - fore)), boot + (high - boot) * k)
        rows = [at(*row) for row in (ROWS if level < 2 else ROWS[::3])]
        x, v = half * water * 0.95, rows[0][1] * 0.985
        below = [(0, v * 0.97, -0.06 - 0.37 * x), (x, v, -0.06)]
        marks = [1, 0.5] + [1 - (q[2] - boot) / (high - boot) for q in rows]
        ribs.append((below + rows, marks))
    p.edge = [r[0][-1] for r in ribs]

    def skin(quad, marks, row, scale=2.06 / 16.8):
        strip, flat = "side" if row > 1 else "boot", abs(quad[0][1] - quad[1][1]) < 1e-6
        t = marks if row != 1 else [v if v == 0.5 else 0 for v in marks]  # the top row of the boot
        p.face(quad, [uv(strip, -(q[1] + q[0] * flat) * scale, v) for q, v in zip(quad, t)])
    for (a, m), (b, n) in zip(ribs, ribs[1:]):  # b lies nearer the bow
        for i in range(len(a) - 1):
            skin([b[i], a[i], a[i + 1], b[i + 1]], [n[i], m[i], m[i + 1], n[i + 1]], i)
            skin([(-x, y, z) for x, y, z in (a[i], b[i], b[i + 1], a[i + 1])], [m[i], n[i], n[i + 1], m[i + 1]], i)
        (wa, ya, za), (wb, yb, zb) = a[-1], b[-1]
        ia, ib = max(wa - 0.03, 0.004), max(wb - 0.03, 0.004)
        for s in (1, -1):  # waterway between plating and planks
            rim = [(s * wb, yb, zb), (s * wa, ya, za), (s * ia, ya, za - low), (s * ib, yb, zb - low)]
            p.panel(rim if s > 0 else rim[::-1], "steel")
        wooden = wood[0] < (ya + yb) / 2 < wood[1]
        planks = wooden and level < 2
        lane = 0.36 if planks else 2.4
        for k in range(-3, 4) if planks else (0,):
            x0, x1 = (k - 0.5) * lane, (k + 0.5) * lane
            ring = clip(clip([(-ib, yb), (ib, yb), (ia, ya), (-ia, ya)], x0, 1), x1, -1)
            if len(ring) > 2:
                strip = "teak" if wooden else "deck"
                p.face([(x, y, zb - low + (za - zb) * (y - yb) / (ya - yb)) for x, y in ring],
                       [uv(strip, y * (0.065 if planks else 0.0228 * 2), (x - x0) / lane) for x, y in ring])
    for rib, way in ((ribs[0], 1), (ribs[-1], -1)):
        q, m = rib
        for i in range(1, len(q) - 1):
            ring = [q[i], (-q[i][0], *q[i][1:]), (-q[i + 1][0], *q[i + 1][1:]), q[i + 1]]
            order = (0, 1, 2, 3) if way > 0 else (1, 0, 3, 2)
            skin([ring[j] for j in order], [m[i], m[i], m[i + 1], m[i + 1]], i)
    return deck - low


def clip(ring, x, side):
    """Cut a flat polygon along x; keeps the part with larger (side 1) or smaller (-1) x."""
    out = []
    for a, b in zip(ring, ring[1:] + ring[:1]):
        da, db = (a[0] - x) * side, (b[0] - x) * side
        if da >= 0:
            out.append(a)
        if da * db < -1e-12:
            out.append((x, a[1] + (b[1] - a[1]) * da / (da - db)))
    return out


def rounded(y0, y1, w, front=0.0, back=0.0, n=6, x=0.0, power=0.75):
    """Outline of a deckhouse with round ends, anticlockwise; power 1 gives ellipses, less gives fuller ends."""
    ring = []
    for y, r, turn in ((y0 + front, front, math.pi), (y1 - back, back, 0)):
        for k in range(n + 1) if r else (0, n):
            c, s = math.cos(turn + math.pi * k / n), math.sin(turn + math.pi * k / n)
            ring.append((x + w / 2 * math.copysign(abs(c) ** power, c) if abs(c) > 1e-9 else x, y + r * math.copysign(abs(s) ** power, s) if r else y))
    return [q for q, r in zip(ring, ring[1:] + ring[:1]) if math.dist(q, r) > 1e-6]


def grow(ring, by):
    """Outline moved outwards."""
    out = []
    for a, b, c in zip(ring[-1:] + ring[:-1], ring, ring[1:] + ring[:1]):
        u, v = np.subtract(b, a), np.subtract(c, b)
        n, m = np.array((u[1], -u[0])) / np.hypot(*u), np.array((v[1], -v[0])) / np.hypot(*v)
        out.append(tuple(np.add(b, (n + m) * by / max(1 + n @ m, 0.4))))
    return out


def loft(p, low, high, strip, rows=(1.0, 0.0), dense=1.0):
    """Skin between two rings of points, the strip running round without a break."""
    long = [math.dist(a, b) for a, b in zip(low, low[1:] + low[:1])]
    far = [math.dist(a, b) for a, b in zip(high, high[1:] + high[:1])]
    tall = max(np.mean([math.dist(a, b) for a, b in zip(low, high)]), 1e-4)
    scale = dense * p.sheet.strips[strip][1] * abs(rows[0] - rows[1]) / p.sheet.size / tall
    at = 0
    for i in range(len(low)):
        j, step = (i + 1) % len(low), max(long[i], far[i]) * scale
        u, uv = (at, at + step), p.sheet.uv
        p.face([low[i], low[j], high[j], high[i]], [uv(strip, u[0], rows[0]), uv(strip, u[1], rows[0]), uv(strip, u[1], rows[1]), uv(strip, u[0], rows[1])])
        at += step


def storey(p, ring, z0, z1, side="house", lip=0.04, lean=0.0, top="deck", dense=1.0):
    """Deckhouse of any outline under an overhanging deck. Returns the deck's outline."""
    high = grow(ring, -lean) if lean else ring
    edge = 0.022 if lip else 0
    loft(p, [(*q, z0) for q in ring], [(*q, z1 - edge) for q in high], side, dense=dense)
    if lip:
        roof = grow(high, lip)
        slab(p, roof, z1 - edge, z1, top, "steel")
        return roof
    slab_top(p, high, z1, top)
    return high


def slab_top(p, ring, z, strip):
    xs = [q[0] for q in ring]
    wide = max(xs) - min(xs)
    p.face([(*q, z) for q in ring], [p.sheet.uv(strip, y * 0.055 / wide, (x - min(xs)) / wide) for x, y in ring])


def shield(p, ring, z, high=0.09, gaps=(), strip="house_plain", thick=0.016):
    """Splinter shield round an outline, sharp at the top; gaps lists the edges left open."""
    inner = grow(ring, -thick)
    for i in range(len(ring)):
        if i not in gaps:
            a, b, c, d = ring[i], ring[(i + 1) % len(ring)], inner[(i + 1) % len(ring)], inner[i]
            p.wall_of(a, b, z, z + high, strip)
            p.panel([(*c, z), (*d, z), (*a, z + high), (*b, z + high)], strip)


def thin(p, quad, strip):
    """Both faces of a strip too thin to show a gap between them."""
    n = np.cross(np.subtract(quad[2], quad[0]), np.subtract(quad[3], quad[1]))
    n = n / np.linalg.norm(n) * 0.0012
    p.panel([tuple(np.add(q, n)) for q in quad], strip)
    p.panel([tuple(np.subtract(quad[i], n)) for i in (1, 0, 3, 2)], strip)


def wire(p, a, b, width=0.013, strip="steel"):
    """Stay or rail: a ribbon at a slant, seen from the side and from above."""
    along = np.subtract(b, a)
    flat = math.hypot(along[0], along[1])
    n = np.array((along[1], -along[0], flat)) / flat if flat > 0.02 else np.array((1.0, 0, 0))
    n = n / np.linalg.norm(n) * width / 2
    thin(p, [np.subtract(a, n), np.subtract(b, n), np.add(b, n), np.add(a, n)], strip)


def railing(p, path, high=0.085, gap=0.34, wires=2, closed=False):
    """Stanchions and wires along points in space."""
    path = list(path) + list(path[:1]) * closed
    for a, b in zip(path, path[1:]):
        if math.dist(a[:2], b[:2]) < 1e-6:
            continue
        n = max(round(math.dist(a, b) / gap), 1)
        for k in range(wires):
            up = (0, 0, high * (k + 1) / wires)
            wire(p, np.add(a, up), np.add(b, up))
        d = np.subtract(b, a)[:2] / math.dist(a[:2], b[:2]) * 0.007
        for k in range(n):
            q = np.add(a, np.subtract(b, a) * k / n)
            thin(p, [(q[0] - d[0], q[1] - d[1], q[2]), (q[0] + d[0], q[1] + d[1], q[2]), (q[0] + d[0], q[1] + d[1], q[2] + high), (q[0] - d[0], q[1] - d[1], q[2] + high)], "steel")


def ladder(p, a, b, width=0.07):
    """Steep stairs between two decks."""
    p.bar(a, b, width, "mast", 0.016)


def tub(p, level, x, y, z, r=0.17, drop=0.0, high=0.085):
    """Round gun platform behind a splinter shield; drop is the depth of the cone that carries it."""
    n = (10 if drop else 8, 6)[level]
    ring = [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    if drop:
        loft(p, [(x + (u - x) * 0.45, y + (v - y) * 0.45, z - drop) for u, v in ring], [(*q, z) for q in ring], "house_plain")
    if level:
        loft(p, [(*q, z) for q in ring], [(*q, z + high) for q in ring], "house_plain")
        slab_top(p, ring, z + high, "dark")
    else:
        shield(p, ring, z, high)
        slab_top(p, grow(ring, -0.013), z + 0.012, "nonskid")


def quad_gun(p, level, x, y, z, turn, up=24):
    """Quadruple 40 mm mounting, standing on z, pointing to local -y."""
    p.at(x, y, z, turn)
    if level:
        p.bar((0, 0.05, 0.085), (0, -0.24, 0.20), 0.13, "dark", 0.02)
        return p.at()
    p.bar((0, 0, 0), (0, 0, 0.05), 0.12, "steel")
    p.box(-0.085, -0.055, 0.085, 0.075, 0.05, 0.115, "gun", "steel")
    c, s = math.cos(math.radians(up)), math.sin(math.radians(up))
    p.panel([(-0.10, -0.062, 0.04), (0.10, -0.062, 0.04), (0.10, -0.075, 0.13), (-0.10, -0.075, 0.13)], "gun")
    p.panel([(0.10, -0.060, 0.04), (-0.10, -0.060, 0.04), (-0.10, -0.073, 0.13), (0.10, -0.073, 0.13)], "dark")
    for u in (-0.062, -0.032, 0.032, 0.062):
        p.bar((u, -0.03, 0.115), (u, -0.03 - 0.24 * c, 0.115 + 0.24 * s), 0.019, "dark", width_b=0.013)
    p.at()


def light_gun(p, x, y, z, turn):
    """Single or twin 20 mm gun behind its small shield, pointing to local -y."""
    p.at(x, y, z, turn)
    p.bar((0, 0, 0), (0, 0, 0.09), 0.036, "steel", width_b=0.022)
    blade(p, [(-0.045, -0.03, 0.06), (0.045, -0.03, 0.06), (0.045, -0.04, 0.14), (-0.045, -0.04, 0.14)], "gun")
    p.bar((0, 0.05, 0.085), (0, -0.16, 0.145), 0.020, "dark", width_b=0.012)
    p.at()


def extrude(p, profile, half, strip, x=0.0):
    """Shape with its side view given as (y, z), anticlockwise from starboard, and vertical flanks."""
    uv, scale = p.sheet.uv, 1 / 2.2
    for s in (1, -1):
        ring = profile if s > 0 else profile[::-1]
        p.face([(x + s * half, y, z) for y, z in ring], [uv(strip, y * scale + 0.13, 1 - z / 0.2) for y, z in ring])
    for (a, b), (c, d) in zip(profile, profile[1:] + profile[:1]):
        if b > 0 or d > 0:
            p.panel([(x + half, a, b), (x - half, a, b), (x - half, c, d), (x + half, c, d)], strip)


def twin_mount(p, level, x, y, z, turn):
    """Closed twin 5-inch mounting on its ring, pointing to local -y."""
    p.at(x, y, z, turn)
    if level == 2:
        p.box(-0.115, -0.14, 0.115, 0.14, 0, 0.19, "house_plain")
        return p.at()
    if level:
        block(p, -0.13, 0.14, 0.23, 0, 0.20, 0.21, 0.05, 0.01, "house_plain", "house_plain")
        p.bar((0, -0.10, 0.12), (0, -0.36, 0.15), 0.05, "steel", 0.02)
        return p.at()
    p.cylinder(0, 0.01, 0, 0.032, 0.125, 0.125, 8, "steel", 0.3)
    extrude(p, [(-0.135, 0.03), (0.145, 0.03), (0.145, 0.165), (0.115, 0.205), (-0.075, 0.205), (-0.145, 0.10)], 0.115, "gun")
    p.box(-0.075, 0.03, -0.025, 0.085, 0.204, 0.232, "gun", "steel")  # hoods of the layer and the captain
    for u in (-0.048, 0.048):
        p.bar((u, -0.10, 0.128), (u, -0.165, 0.136), 0.048, "dark", 0.055)
        p.bar((u, -0.16, 0.135), (u, -0.39, 0.165), 0.028, "steel", width_b=0.019, caps=True)
    p.at()


def round_funnel(p, level, y, w, long, z0, z1, rake=0.10, x=0.0):
    """Oval funnel with collar, flared cap, gratings and steam pipes. Adds one place to p.smoke."""
    p.smoke = getattr(p, "smoke", []) + [(x, y + rake * 0.6, z1 + 0.03)]
    n = (14, 10, 8)[level]

    def ring(f, size, lift=0.0):
        z = z0 + (z1 - z0) * f + lift
        c = [2 * math.pi * (k + 0.5) / n for k in range(n)]
        return [(x + w / 2 * size * math.cos(a), y + rake * f + long / 2 * size * math.sin(a), z) for a in c]
    if level == 2:
        loft(p, ring(0, 1), ring(1, 0.93), "funnel")
        return slab_top(p, [q[:2] for q in ring(1, 0.93)], z1, "dark")
    loft(p, ring(0, 1), ring(0.80, 0.95), "funnel", (1, 0.24))
    loft(p, ring(0.80, 1.05), ring(1, 1.02), "funnel", (0.21, 0.0))  # cap stands proud of the casing
    loft(p, ring(0.80, 0.95), ring(0.80, 1.05), "dark")
    loft(p, ring(1, 1.02), ring(1, 0.90), "dark")
    loft(p, ring(1, 0.90), ring(0.95, 0.88), "dark")
    slab_top(p, [q[:2] for q in ring(0.95, 0.88)], z0 + (z1 - z0) * 0.95, "dark")
    if level:
        return
    for f in (0.30, 0.56):  # stiffening hoops
        s = 1 - 0.0625 * f
        loft(p, ring(f, s), ring(f, s + 0.045, 0.012), "dark")
        loft(p, ring(f, s + 0.045, 0.012), ring(f, s - 0.004, 0.026), "steel")
    top = z0 + (z1 - z0) * 0.995
    for k in (-1.5, -0.5, 0.5, 1.5):  # grating
        v, u = y + rake + k * long * 0.15, w * 0.44 * math.sqrt(1 - (k * 0.33) ** 2)
        p.bar((x - u, v, top), (x + u, v, top), 0.016, "steel")
    for u, v, up in ((-0.16, -0.505, 0.06), (0.16, -0.505, 0.06), (-0.13, 0.52, 0.03), (0.13, 0.52, 0.03)):
        p.bar((x + u * w, y + v * long, z0), (x + u * w, y + v * long * 1.02 + rake, z1 + up), 0.034, "steel", caps=True)


def launch(p, x, y, z, long=0.5, wide=0.13, cover="white", turn=0):
    """Ship's boat under its canvas, keel on z."""
    p.at(x, y, z, turn)
    uv, deep = p.sheet.uv, wide * 0.62
    ribs = [((t - 0.5) * long, wide / 2 * w, deep * k, deep * (1 + s)) for t, w, k, s in
            ((0, 0.05, 0.55, 0.30), (0.14, 0.62, 0.12, 0.12), (0.36, 0.98, 0, 0), (0.70, 1, 0, 0), (0.92, 0.80, 0.05, 0.05), (1, 0.60, 0.25, 0.08))]
    for (ya, wa, ka, ta), (yb, wb, kb, tb) in zip(ribs[1:], ribs):
        for s in (1, -1):
            for low, high, strip, rows in ((((0, ya, ka), (0, yb, kb)), ((s * wa, ya, ta), (s * wb, yb, tb)), "house_plain", (1, 0)),
                                           (((s * wa, ya, ta), (s * wb, yb, tb)), ((0, ya, ta + 0.03), (0, yb, tb + 0.03)), cover, (0.5, 0))):
                quad = [low[1], low[0], high[0], high[1]]
                p.face(quad if s > 0 else quad[::-1], [uv(strip, q[1] * 0.3, rows[0] if q in low else rows[1]) for q in (quad if s > 0 else quad[::-1])])
    y0, w, k, t = ribs[-1]
    p.face([(0, y0, k), (-w, y0, t), (0, y0, t + 0.03), (w, y0, t)], [uv("house_plain", 0.1 * i, 0.5) for i in range(4)])
    p.at()


def davits(p, x, y, z, side, long=0.5, high=0.27):
    """Boat hanging over the side from two curved arms."""
    launch(p, x + side * 0.06, y, z + 0.09, long, long * 0.25)
    for v in (-0.30, 0.30):
        v = y + v * long
        for a, b in (((-0.06, 0), (-0.06, high * 0.72)), ((-0.06, high * 0.70), (0.0, high)), ((-0.005, high), (0.075, high * 0.96))):
            p.bar((x + side * a[0], v, z + a[1]), (x + side * b[0], v, z + b[1]), 0.024, "steel")
        p.bar((x + side * 0.062, v, z + 0.17), (x + side * 0.062, v, z + high), 0.013, "dark")


def dish_radar(p, level, x, y, z, r, turn=0, strip="radar"):
    """Round air-search aerial on its pedestal, facing local -y."""
    if level == 2:
        return
    p.at(x, y, z, turn)
    n, uv = (12, 7)[level], p.sheet.uv
    rim = [(r * math.cos(2 * math.pi * k / n), -0.05, r * 1.05 + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        a, b = rim[k], rim[(k + 1) % n]
        mark = [uv(strip, 0.5 + q[0] * 0.10, 0.5 - (q[2] - r * 1.05) / r * 0.45) for q in (a, b)]
        p.face([a, b, (0, 0.0, r * 1.05)], mark + [uv(strip, 0.5, 0.5)])
        p.face([b, a, (0, 0.012, r * 1.05)], [uv("lattice", 0.03, 0), uv("lattice", 0, 0), uv("lattice", 0.015, 0.8)])
    p.bar((0, 0.03, -0.02), (0, 0.03, r * 1.1), 0.05, "steel")
    if level == 0:
        p.bar((0, 0, r * 0.8), (0, -0.14, r * 1.05), 0.014, "steel")
        p.box(-0.02, -0.16, 0.02, -0.13, r * 0.98, r * 1.14, "dark")
    p.at()


def big_director(p, level, x, y, z, k=1.0, radar=True):
    """Main battery director: drum, turning hood, long range finder, radar on top."""
    n = (10, 6, 4)[level]
    p.cylinder(x, y, z, z + 0.10 * k, 0.15 * k, 0.13 * k, n, "house_plain", 0.3, cap="deck")
    if level:
        return p.box(x - 0.14 * k, y - 0.14 * k, x + 0.14 * k, y + 0.12 * k, z + 0.10 * k, z + 0.27 * k, "house_plain", "steel")
    p.at(x, y, z)
    extrude(p, [(v * k, h * k) for v, h in ((-0.16, 0.10), (0.15, 0.10), (0.15, 0.24), (0.11, 0.28), (-0.08, 0.28), (-0.16, 0.20))], 0.125 * k, "gun")
    p.bar((-0.30 * k, 0.02 * k, 0.20 * k), (0.30 * k, 0.02 * k, 0.20 * k), 0.065 * k, "steel", caps=True)
    for s in (-1, 1):
        p.box(s * 0.285 * k - 0.028 * k, -0.045 * k, s * 0.285 * k + 0.028 * k, 0.055 * k, 0.155 * k, 0.245 * k, "gun", "steel")
    if radar:
        p.box(-0.19 * k, -0.07 * k, 0.19 * k, -0.02 * k, 0.29 * k, 0.40 * k, "radar", "steel")
        p.box(-0.04 * k, -0.03 * k, 0.04 * k, 0.05 * k, 0.279 * k, 0.33 * k, "steel")
    p.at()


def aa_director(p, level, x, y, z, turn=0, k=1.0):
    """Secondary battery director: box with bevelled front, short range finder and a dish."""
    p.at(x, y, z, turn)
    p.cylinder(0, 0, 0, 0.07 * k, 0.095 * k, 0.085 * k, (8, 6, 4)[level], "house_plain", 0.3)
    if level:
        p.box(-0.10 * k, -0.11 * k, 0.10 * k, 0.10 * k, 0.07 * k, 0.20 * k, "house_plain", "steel")
        return p.at()
    extrude(p, [(v * k, h * k) for v, h in ((-0.12, 0.07), (0.11, 0.07), (0.11, 0.20), (-0.06, 0.20), (-0.12, 0.15))], 0.095 * k, "gun")
    p.bar((-0.18 * k, 0.03 * k, 0.15 * k), (0.18 * k, 0.03 * k, 0.15 * k), 0.045 * k, "steel", caps=True)
    p.at()
    dish_radar(p, 1, x, y, z + 0.20 * k, 0.075 * k, turn, "white")


def bollards(p, x, y, z):
    p.box(x - 0.035, y - 0.095, x + 0.035, y + 0.095, z - 0.012, z + 0.012, "steel")
    for v in (-0.055, 0.055):
        p.cylinder(x, y + v, z + 0.01, z + 0.065, 0.021, 0.026, 5, "dark", 0.1, cap="steel")


def ventilator(p, x, y, z, high=0.07, r=0.04):
    """Mushroom ventilator."""
    p.cylinder(x, y, z - 0.01, z + high, r * 0.6, r * 0.6, 5, "steel", 0.1)
    p.cylinder(x, y, z + high - 0.02, z + high + 0.012, r, r * 0.62, 5, "house_plain", 0.1, cap="steel")


def floatplane(p, x, y, z, turn):
    """Scout with one main float, wings spread, standing on z."""
    p.at(x, y, z, turn)
    p.bar((0, -0.24, 0.036), (0, 0.24, 0.045), 0.055, "plane", 0.045, width_b=0.02, caps=True)
    for v in (-0.08, 0.06):
        p.bar((0, v, 0.05), (0, v, 0.13), 0.014, "steel")
    p.bar((0, -0.02, 0.155), (0, -0.25, 0.150), 0.082, "navy", 0.088, width_b=0.066, caps=True)
    p.bar((0, -0.02, 0.155), (0, 0.32, 0.165), 0.082, "navy", 0.088, width_b=0.020)
    p.bar((0, -0.10, 0.205), (0, 0.10, 0.200), 0.045, "canopy", 0.04, caps=True)
    blade(p, [(-0.10, -0.258, 0.145), (0.10, -0.258, 0.145), (0.10, -0.258, 0.157), (-0.10, -0.258, 0.157)], "dark")
    for s in (1, -1):
        blade(p, [(s * 0.03, -0.16, 0.13), (s * 0.40, -0.13, 0.145), (s * 0.40, -0.05, 0.145), (s * 0.03, 0.0, 0.13)], "navy")
        blade(p, [(s * 0.01, 0.23, 0.165), (s * 0.13, 0.25, 0.165), (s * 0.13, 0.31, 0.165), (s * 0.01, 0.32, 0.165)], "navy")
        p.bar((s * 0.31, -0.17, 0.085), (s * 0.31, 0.0, 0.09), 0.026, "plane", width_b=0.012)
        p.bar((s * 0.31, -0.09, 0.09), (s * 0.31, -0.09, 0.14), 0.012, "steel")
    blade(p, [(0, 0.21, 0.17), (0, 0.33, 0.17), (0, 0.33, 0.28), (0, 0.28, 0.28)], "navy")
    p.at()


def yard(p, y, z, half, x=0.0, back=0.0):
    """Signal yard, thinner towards its ends."""
    for s in (-1, 1):
        p.bar((x, y, z), (x + s * half, y + back, z), 0.026, "steel", width_b=0.014)


def rafts_on(p, x, y, z, side, count=2):
    """Oval life floats lashed to a wall whose face lies at x."""
    for k in range(count):
        v = y + 0.19 * k
        a, b = x + side * 0.006, x + side * 0.036
        p.box(min(a, b), v - 0.08, max(a, b), v + 0.08, z + 0.02, z + 0.12, "raft")


# The ship
