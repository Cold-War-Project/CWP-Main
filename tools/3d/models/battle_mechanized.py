"""The model battle_mechanized, the edge of a town in a modern battle, built by tools/3d/field.py.

A cratered street runs to the front between two broken concrete houses. Gabion walls guard the gun on the left and
the men on the right, a barricade of rubble closes the street, a burnt-out armoured lorry lies at the front right."""
from field import *
from models.barricade_mechanized import disc, ruts, tilted


def prism(p, points, thick, strip="concrete", edge="concrete"):
    """A slab given by its upper corners, anticlockwise from above; it may lean."""
    low = [(x, y, z - thick) for x, y, z in points]
    uv = lambda q: p.sheet.uv(strip, 0.10 * q[0] + 0.03 * q[1], 0.5 + 0.45 * math.sin(1.3 * q[1]))
    p.face(points, [uv(q) for q in points])
    if p.level < 2:
        p.face(low[::-1], [uv(q) for q in low[::-1]])
    for i in range(len(points)):
        j = (i + 1) % len(points)
        p.quad([low[i], low[j], points[j], points[i]], edge, 0.12, 0.2 * i)


def chunk(p, x, y, z, size, turn, pitch=0.0, flat=0.45):
    """A piece of broken wall: a five-cornered lump of slab."""
    r = p.rng.uniform(0.75, 1.1, 5) * size / 2
    ring = [(r[i] * math.cos(1.257 * i), 0.75 * r[i] * math.sin(1.257 * i)) for i in range(5)]
    slope = math.tan(math.radians(pitch))
    with p.at(x, y, turn):
        prism(p, [(a, b, z + size * flat + a * slope) for a, b in ring], size * flat)


def bars(p, x, y, z, turn, count=3, gap=0.13, long=0.32, up=0.5):
    """Bent reinforcing bars standing out of broken concrete towards turn."""
    if p.level == 2:
        return
    with p.at(x, y, turn, z):
        for i in range(count if p.level == 0 else (count + 1) // 2):
            o = (i - (count - 1) / 2) * gap * (1 if p.level == 0 else 1.8)
            k = 1 + 0.35 * math.sin(5 * i + x * 7)
            mid = (long * 0.55 * k, o, long * up * 0.4 * k)
            p.tube((-0.05, o, 0), mid, 0.012, "steel", 3)
            p.tube(mid, (long * k, o + 0.05 * math.sin(3 * i + y), long * up * k), 0.012, "steel", 3)


def wall(p, a, b, tops, holes=(), thick=0.16, outside="concrete"):
    """Broken wall from a to b, the outside on the right-hand side of the walk. tops: [(way along, height)];
    holes: {piece between two tops: (sill, lintel)}. The top edge is raw concrete, its bars show."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array((d[1], -d[0])) * thick / 2
    at = lambda s, z, side: (*(a + d * s + n * side), z)

    def panel(s0, s1, low, high0, high1, rows=(0, 1)):
        for side, name in ((1, outside), (-1, "concrete")):
            q = [at(s0, low, side), at(s1, low, side), at(s1, high1, side), at(s0, high0, side)]
            p.quad(q if side > 0 else [q[1], q[0], q[3], q[2]], name, 0.10 * (s1 - s0), 0.10 * s0, rows)

    for i, ((s0, h0), (s1, h1)) in enumerate(zip(tops, tops[1:])):
        if s1 - s0 > 0.001:
            if i in holes and p.level < 2:
                sill, lintel = holes[i]
                if sill > 0:
                    panel(s0, s1, LOW, sill, sill, (0.6, 1))
                    p.quad([at(s0, sill, 1), at(s1, sill, 1), at(s1, sill, -1), at(s0, sill, -1)], "concrete", 0.08)
                if lintel < min(h0, h1):
                    panel(s0, s1, lintel, h0, h1, (0, 0.5))
                    p.quad([at(s0, lintel, -1), at(s1, lintel, -1), at(s1, lintel, 1), at(s0, lintel, 1)], "concrete", 0.08)
                top = min(lintel, h0, h1)
                p.quad([at(s0, max(sill, LOW), 1), at(s0, max(sill, LOW), -1), at(s0, top, -1), at(s0, top, 1)], "concrete", 0.05)
                p.quad([at(s1, max(sill, LOW), -1), at(s1, max(sill, LOW), 1), at(s1, top, 1), at(s1, top, -1)], "concrete", 0.05)
                if lintel >= min(h0, h1):
                    continue
            else:
                panel(s0, s1, LOW, h0, h1)
                if i in holes:  # far away a dark patch does for the window
                    sill, lintel = holes[i]
                    for side in (1.05, -1.05):
                        q = [at(s0, sill, side), at(s1, sill, side), at(s1, lintel, side), at(s0, lintel, side)]
                        p.quad(q if side > 0 else [q[1], q[0], q[3], q[2]], "dark", 0.1)
            p.quad([at(s0, h0, 1), at(s1, h1, 1), at(s1, h1, -1), at(s0, h0, -1)], "concrete", 0.06, 0.3)
        elif h0 != h1:  # an upright break
            q = [at(s0, h0, -1), at(s0, h0, 1), at(s0, h1, 1), at(s0, h1, -1)]  # turns by itself where the wall steps down
            p.quad(q, "concrete", 0.06, 0.5)
    for (s, h), side in ((tops[0], -1), (tops[-1], 1)):
        p.quad([at(s, LOW, side), at(s, LOW, -side), at(s, h, -side), at(s, h, side)], "concrete", 0.06)


def rubble(p, path, high, wide, count, size=0.34, spread=0.8):
    """A ridge of broken concrete along a path with slabs and bars in it."""
    p.parapet(path, high * 0.72, wide, strip="concrete")
    line = [np.array(q, float) for q in path]
    n = max(1, int(count * (1, 0.5, 0.13)[p.level]))
    for i in range(n):
        s = (i + 0.5) / n * (len(line) - 1)
        j = min(int(s), len(line) - 2)
        q = line[j] + (line[j + 1] - line[j]) * (s - j)
        off = p.rng.uniform(-0.38, 0.42) * wide * spread
        z = max(0, high * 0.72 * (1 - abs(off) / wide * 1.7) - 0.06)
        chunk(p, q[0], q[1] - off, z, size * p.rng.uniform(0.7, 1.3), p.rng.uniform(0, 360), p.rng.uniform(-28, 28), 0.36)


def gabions(p, a, b, count, high=0.56, deep=0.40):
    """Wall of wire baskets lined with cloth and filled with earth, the posts of the wire between them."""
    a, b = np.array(a, float), np.array(b, float)
    long = np.linalg.norm(b - a)
    turn = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    if p.level == 2:
        with p.at(*a, turn):
            p.box(0, -deep / 2, long, deep / 2, LOW, high, "tarp", top="earth")
        return
    w = long / count
    for i in range(count):
        with p.at(*(a + (b - a) * (i + 0.5) / count), turn + p.rng.uniform(-2.5, 2.5)):
            x, y, h = w / 2 - 0.006, deep / 2, high * p.rng.uniform(0.95, 1.04)
            ring = [(-x, -y), (x, -y), (x, y), (-x, y)]
            for k in range(4):
                (x0, y0), (x1, y1) = ring[k], ring[(k + 1) % 4]
                if p.level == 0:  # the filling bulges between the posts
                    ox, oy = ((0, -0.035), (0, 0), (0, 0.035), (0, 0))[k]
                    m, t = ((x0 + x1) / 2 + ox, (y0 + y1) / 2 + oy, h * 0.42), ((x0 + x1) / 2 + ox * 0.4, (y0 + y1) / 2 + oy * 0.4, h)
                    f = ((x0 + x1) / 2 + ox * 0.6, (y0 + y1) / 2 + oy * 0.6, LOW)
                    for q0, q1, o in (((x0, y0), None, 0), (None, (x1, y1), 1)):
                        l = [(*q0, LOW), (*q0, h * 0.42), (*q0, h)] if q0 else [f, m, t]
                        r = [(*q1, LOW), (*q1, h * 0.42), (*q1, h)] if q1 else [f, m, t]
                        p.quad([l[0], r[0], r[1], l[1]], "tarp", 0.0625, (i + k) / 8 + 0.0625 * (o - 0.5), (0.5, 1))
                        p.quad([l[1], r[1], r[2], l[2]], "tarp", 0.0625, (i + k) / 8 + 0.0625 * (o - 0.5), (0, 0.5))
                else:
                    p.quad([(x0, y0, LOW), (x1, y1, LOW), (x1, y1, h), (x0, y0, h)], "tarp", 0.125, (i + k) / 8)
            e, peak = 0.92, h + 0.05
            p.quad([(q[0], q[1], h) for q in ring], "rope" if p.level == 0 else "earth", 0.05)
            if p.level == 0:
                for k in range(4):
                    (x0, y0), (x1, y1) = ring[k], ring[(k + 1) % 4]
                    u = p.sheet.uv
                    p.face([(x0 * e, y0 * e, h + 0.004), (x1 * e, y1 * e, h + 0.004), (0.03, 0.02, peak + 0.02)], [u("earth", 0.1 * i, 0.9), u("earth", 0.1 * i + 0.05, 0.9), u("earth", 0.1 * i + 0.025, 0.3)])
                for y0 in (-y, y):
                    p.tube((-x, y0 * 1.02, LOW), (-x, y0 * 1.02, h + 0.05), 0.014, "steel", 3, "steel")


def crater(p, x, y, r, high=0.13, strip="earth"):
    """Shell hole: a low torn rim round burnt ground; the terrain allows no hole."""
    n = (11, 8, 5)[p.level]
    ring = [(x + r * k * math.cos(2 * math.pi * i / n), y + r * k * math.sin(2 * math.pi * i / n)) for i, k in ((i, 1 + 0.12 * math.sin(4 * i + x)) for i in range(n))]
    inner = [(x + (q[0] - x) * 0.93, y + (q[1] - y) * 0.93) for q in ring]
    p.floor(inner, "mud", 0.022)
    p.floor([(x + (q[0] - x) * 0.52, y + (q[1] - y) * 0.52) for q in ring], "dark", 0.027)
    profile = [(0.34 * r, -0.02), (0.05 * r, high), (-0.36 * r, 0.02)]
    p.sweep(ring, profile, [(strip, 0.2, 0.9), ("mud", 0, 1)], closed=True, wobble=0.25)


def armoured(p):
    """Burnt-out mine-proof lorry, 1.15 x 2.9, nose to -y: boat hull, small windows, one front wheel blown off."""
    fine, shown = p.level == 0, p.level < 2
    skin = "olive"
    # hull: the V below, upright sides, sides leaning in above; (y, half width at the chine, at the roof, chine, roof)
    ribs = [(-0.62, 0.50, 0.42, 0.62, 1.30), (0.45, 0.50, 0.42, 0.62, 1.34), (1.38, 0.50, 0.42, 0.62, 1.34)]
    for (y0, a0, r0, c0, t0), (y1, a1, r1, c1, t1) in zip(ribs, ribs[1:]):
        for s in (1, -1):
            def put(q, *look):
                p.quad(q if s > 0 else [q[1], q[0], q[3], q[2]], *look)
            put([(s * 0.16, y0, 0.26), (s * 0.16, y1, 0.26), (s * a1, y1, c1), (s * a0, y0, c0)], "dark", 0.3)
            put([(s * a0, y0, c0), (s * a1, y1, c1), (s * r1, y1, t1), (s * r0, y0, t0)], skin if y0 < 0 else "steel", 0.3, 0.3 * y0)
        p.quad([(-r0, y0, t0), (r0, y0, t0), (r1, y1, t1), (-r1, y1, t1)], "steel", 0.4)
    for y, s in ((-0.62, 1), (1.38, -1)):
        top = 1.30 if y < 0 else 1.34
        q = [(-0.16, y, 0.26), (0.16, y, 0.26), (0.50, y, 0.62), (0.42, y, top), (-0.42, y, top), (-0.50, y, 0.62)]
        p.face(q[::s], [p.sheet.uv("steel" if y < 0 else "dark", 0.2 * a, 1 - 0.7 * z) for a, _, z in q[::s]])
    # bonnet, bumper, bed
    p.box(-0.36, -1.40, 0.36, -0.62, 0.40, 0.84, "steel", top="steel", below=shown)
    p.box(-0.14, -1.2, 0.14, 1.30, 0.22, 0.34, "dark", below=shown)
    p.pic([(-0.30, -1.406, 0.46), (0.30, -1.406, 0.46), (0.30, -1.406, 0.80), (-0.30, -1.406, 0.80)], "grille")
    p.box(-0.50, -1.50, 0.50, -1.42, 0.36, 0.50, "steel", top="steel", below=shown)
    for s in (-1, 1):  # dead windows
        for y0, y1 in ((-0.52, -0.10), (0.12, 0.48), (0.66, 1.02)) if shown else ((-0.5, 1.0),):
            x = lambda z: s * (0.505 - 0.08 * (z - 0.62) / 0.70)
            q = [(x(0.92), y0, 0.92), (x(0.92), y1, 0.92), (x(1.18), y1, 1.18), (x(1.18), y0, 1.18)]
            p.quad(q if s > 0 else [q[1], q[0], q[3], q[2]], "dark", 0.1)
        x0, x1 = sorted((s * 0.04, s * 0.38))
        p.quad([(x0, -0.628, 0.92), (x1, -0.628, 0.92), (x1, -0.628, 1.20), (x0, -0.628, 1.20)], "dark", 0.1)
        if shown:
            x0, x1 = sorted((s * 0.34, s * 0.56))
            p.box(x0, -1.34, x1, -0.66, 0.60, 0.65, "olive", top="olive", below=True)
            p.box(x0, 0.52, x1, 1.36, 0.58, 0.63, "olive", top="olive", below=True)
    if not shown:
        p.box(-0.50, 0.68, 0.50, 1.16, -0.02, 0.48, "dark")  # stands for the rear wheels
        return
    for x, y in ((0.44, -0.98), (0.44, 0.92), (-0.44, 0.92)):
        p.wheel(x, y, 0.25, 0.25, 0.17)
    p.drum(0, 0.10, 1.32, 1.40, 0.25, "steel", cap="dark")  # the gunner's ring and his shields
    for a in (0, 90, 180):
        with p.at(0, 0.10, a):
            p.sheet2([(-0.19, -0.27, 1.38), (0.19, -0.27, 1.38), (0.17, -0.25, 1.60), (-0.17, -0.25, 1.60)], "olive", 0.15, back="steel")
    p.sheet2([(-0.38, 1.40, 0.62), (-0.62, 2.0, 0.60), (-0.60, 2.0, 1.22), (-0.38, 1.40, 1.26)], "olive", 0.2, back="dark")  # rear door hangs open


def build(sheet, level):
    p = Part(sheet, level)
    fine, shown = level == 0, level < 2

    # The street: asphalt between kerbs and pavements. The path walks to the front, so offset > 0 is -x.
    street = p.curve([(0.05, 4.5), (0.15, 2.5), (0.35, 0.0), (0.5, -2.5), (0.5, -4.4), (0.40, -5.77)], 0.8)
    if shown:
        p.sweep(street, [(1.62, LOW), (1.60, 0.055), (1.20, 0.06), (1.17, 0.015), (0.98, 0.018), (0, 0.022), (-0.98, 0.018), (-1.17, 0.015), (-1.20, 0.06), (-1.60, 0.055), (-1.62, LOW)],
                [("concrete", 0.8, 1), ("concrete", 0.1, 0.6), ("concrete", 0, 0.2), ("mud", 0, 0.5), ("rubber", 0, 1), ("rubber", 1, 0), ("mud", 0.5, 0), ("concrete", 0.2, 0), ("concrete", 0.6, 0.1), ("concrete", 1, 0.8)])
    else:
        p.sweep(street, [(1.60, 0.03), (1.18, 0.03), (-1.18, 0.03), (-1.60, 0.03)], [("concrete", 0.1, 0.6), ("rubber", 0, 1), ("concrete", 0.6, 0.1)])
    # Dust of the houses and worn patches lie on it.
    for k, (x, y, a, b) in enumerate(((0.75, 2.75, 0.55, 0.42), (0.75, -1.45, 0.50, 0.62), (-0.42, -2.9, 0.42, 0.5), (0.95, 4.0, 0.40, 0.36), (-0.55, 0.55, 0.34, 0.5), (1.2, -5.2, 0.34, 0.45))[:6 if shown else 2]):
        n = 7 if shown else 5
        bend = lambda i: 0.82 + 0.25 * math.sin(2.3 * i + 1.7 * k)
        p.floor([(x + a * bend(i) * math.cos(2 * math.pi * i / n), y + b * bend(i) * math.sin(2 * math.pi * i / n)) for i in range(n)], ("concrete", "mud")[k % 2], 0.026)
    if shown:
        for x, y in ((0.10, 3.9), (0.22, 1.9), (0.31, 0.75), (0.38, -0.35), (0.52, -3.0), (0.5, -4.2), (0.40, -5.4)):  # what is left of the centre line
            p.floor([(x - 0.04, y - 0.26), (x + 0.04, y - 0.26), (x + 0.04, y + 0.26), (x - 0.04, y + 0.26)], "concrete", 0.031)

    # House on the right: rear and side wall of a corner two storeys high, its floor slab hanging and fallen.
    p.floor([(3.05, 0.8), (5.3, 0.8), (5.3, 4.2), (2.7, 4.2)], "concrete", 0.03, 3)
    wall(p, (5.32, 0.75), (5.32, 4.28), [(0, 0.42), (0.32, 0.62), (0.32, 0.95), (0.55, 1.28), (1.05, 1.34), (1.05, 1.62), (1.42, 1.50), (1.75, 1.86), (2.35, 1.92), (2.35, 2.24), (2.85, 2.06), (3.53, 2.24)], {3: (0.55, 1.12), 7: (0.55, 1.22)})
    wall(p, (5.24, 4.28), (2.55, 4.28), [(0, 2.24), (0.45, 2.10), (1.0, 2.16), (1.0, 1.72), (1.22, 1.58), (1.64, 1.62), (1.64, 1.16), (1.95, 0.92), (2.3, 0.98), (2.3, 0.60), (2.69, 0.34)], {1: (0.55, 1.22), 4: (0.0, 1.05)})
    prism(p, [(5.24, 2.55, 1.50), (5.24, 4.20, 1.50), (3.95, 4.20, 1.50), (4.15, 3.55, 1.47), (4.6, 3.3, 1.45), (4.75, 2.75, 1.45)], 0.10)
    bars(p, 4.05, 3.8, 1.42, 195, 4, 0.14, 0.34, -0.7)
    bars(p, 4.68, 3.0, 1.40, 205, 4, 0.14, 0.36, -0.6)
    prism(p, [(3.35, 2.25, 0.16), (4.45, 1.75, 0.20), (5.05, 2.85, 1.02), (4.0, 3.35, 0.98)], 0.11)  # the piece that came down
    bars(p, 3.9, 2.0, 0.10, 245, 5, 0.2, 0.34, 0.4)
    bars(p, 5.3, 2.7, 2.06, 90, 3, 0.05, 0.3, 0.8)
    bars(p, 3.75, 4.28, 1.5, 180, 3, 0.06, 0.34, 0.9)
    rubble(p, [(3.0, 3.4), (3.5, 2.95), (4.3, 2.4), (5.1, 1.7)] if shown else [(3.0, 3.4), (5.1, 1.7)], 0.38, 1.0, 20, 0.46)
    # its front wall is down to the sill: cover for the man in the yard
    wall(p, (1.45, 1.42), (2.75, 1.36), [(0, 0.24), (0.2, 0.36), (0.2, 0.52), (0.55, 0.60), (0.82, 0.52), (0.82, 0.36), (1.30, 0.20)], thick=0.18)
    wall(p, (3.05, 0.85), (4.35, 0.80), [(0, 0.66), (0.3, 0.74), (0.3, 0.46), (0.75, 0.38), (0.95, 0.42), (1.30, 0.16)], thick=0.18)

    # House on the left, only its ground floor stands.
    p.floor([(-5.3, 2.75), (-3.5, 2.75), (-3.3, 4.2), (-5.3, 4.2)], "concrete", 0.03, 3)
    wall(p, (-2.55, 4.28), (-5.34, 4.28), [(0, 0.28), (0.4, 0.52), (0.4, 0.84), (0.75, 1.18), (1.25, 1.24), (1.25, 1.52), (1.6, 1.44), (2.1, 1.74), (2.79, 1.60)], {3: (0.55, 1.05), 6: (0.55, 1.22)})
    wall(p, (-5.34, 4.36), (-5.34, 2.35), [(0, 1.60), (0.6, 1.66), (0.6, 1.40), (1.1, 1.26), (1.1, 0.86), (1.45, 0.72), (1.7, 0.44), (2.01, 0.38)], {2: (0.55, 1.10)})
    if shown:
        prism(p, [(-5.26, 3.5, 1.42), (-4.6, 3.75, 1.40), (-4.35, 4.2, 1.42), (-5.26, 4.2, 1.42)], 0.10)
    bars(p, -4.55, 3.85, 1.35, -45, 3, 0.16, 0.32, -0.6)
    rubble(p, [(-4.9, 2.85), (-4.2, 3.2), (-3.5, 3.55)], 0.36, 0.9, 13, 0.42)
    bars(p, -4.0, 3.2, 0.25, -70, 4, 0.12, 0.32, 1.1)

    if shown:
        # Storey ledges on the outside, and rubble that fell out into the yards.
        p.box(5.40, 2.45, 5.45, 4.36, 1.42, 1.52, "concrete", top="concrete", below=True)
        p.box(4.05, 4.36, 5.45, 4.41, 1.42, 1.52, "concrete", top="concrete", below=True)
        for path, count in (([(2.55, 3.95), (2.75, 3.2)], 7), ([(4.5, 0.62), (5.2, 0.72)], 6), ([(-3.2, 3.95), (-2.7, 3.7)], 6)):
            rubble(p, path, 0.24, 0.55, count, 0.30)

    # Gabions: a pen for the gun on the left, a wall for the two men on the right.
    gabions(p, (-2.72, -1.98), (-0.76, -1.98), 5)
    gabions(p, (-3.52, 2.05), (-3.52, -1.45), 8)
    gabions(p, (3.55, -2.36), (5.25, -2.10), 4)
    if fine:
        gabions(p, (5.14, -1.86), (5.10, -0.98), 2)

    # The barricade across the street: broken slabs, a lamp post, a tyre.
    rubble(p, [(-0.52, -2.14), (0.2, -2.24), (0.75, -2.22), (1.20, -2.12)] if shown else [(-0.52, -2.12), (1.24, -2.12)], 0.56, 0.60, 26, 0.38, 0.7)
    p.tube((-0.75, -2.28, 0.50), (1.30, -2.26, 0.38), 0.035, "steel", 5 if fine else 4, "steel")
    bars(p, 0.55, -2.2, 0.38, -80, 5, 0.12, 0.26, 1.1)
    if shown:
        disc(p, 1.02, -2.08, 0.32, 0.17, 0.10)

    # More cover: bags for the man in the middle, a concrete road barrier for the one behind.
    p.sandbags(p.curve([(-1.02, -0.42), (-0.55, -0.56), (0.02, -0.50)]), 0.44, 0.27)
    with p.at(0.75, 0.68, 4):
        p.sweep([(-0.62, 0), (0.62, 0)], [(0.17, LOW), (0.15, 0.10), (0.07, 0.24), (0.05, 0.48), (-0.05, 0.48), (-0.07, 0.24), (-0.15, 0.10), (-0.17, LOW)] if shown else [(0.17, LOW), (0.05, 0.48), (-0.05, 0.48), (-0.17, LOW)],
                [("concrete", 0.1, 1)] * (7 if shown else 3), caps="concrete")

    # The armoured lorry on burnt ground.
    p.floor([(3.35, -5.2), (4.0, -5.75), (4.95, -5.6), (5.35, -4.7), (5.2, -3.4), (4.4, -2.95), (3.65, -3.4)], "dark", 0.012)
    with p.at(4.38, -4.32, -24, 0.04):
        with tilted(p, -5, 5):
            armoured(p)
    if shown:
        disc(p, 3.35, -4.35, 0.012, 0.25, 0.16)

    # Shell holes lead to the front.
    crater(p, -1.72, -4.35, 0.62, 0.15)
    crater(p, 2.45, -4.75, 0.50, 0.13)
    crater(p, -0.30, 3.25, 0.50, 0.12, "concrete")
    if shown:
        crater(p, -2.35, -5.62, 0.30, 0.10)
        crater(p, 1.35, 0.05, 0.28, 0.09, "concrete")
        for x, y, z, size, turn, pitch in ((-0.75, 2.75, 0, 0.36, 20, 14), (0.25, 3.6, 0, 0.34, 100, -16), (0.10, 2.80, 0, 0.28, 60, 10), (-1.05, -3.7, 0, 0.30, 10, 12)):
            chunk(p, x, y, z, size, turn, pitch, 0.22)

    # Tracks of the tank and of the gun.
    for x in (-4.9, -4.2):
        ruts(p, p.curve([(x, 2.0), (x + 0.03, 0.4), (x, -1.0), (x + 0.45, -2.3), (x + 0.65, -3.6)], 0.9))

    if shown:  # a bent street lamp, and what the gunners left
        p.tube((-1.42, 3.0, LOW), (-1.38, 2.95, 1.35), 0.035, "steel", 5 if fine else 4)
        p.tube((-1.38, 2.95, 1.35), (-1.0, 2.78, 1.78), 0.030, "steel", 5 if fine else 4)
        p.tube((-1.0, 2.78, 1.78), (-0.62, 2.62, 1.68), 0.028, "steel", 5 if fine else 4, "steel")
        for k in range(3 if fine else 2):
            p.crate(-2.75 + 0.62 * k, 2.72 + 0.05 * k, 0.54, 0.34, 0.26, turn=4 - 7 * k)
        p.crate(-2.45, 2.74, 0.50, 0.28, 0.20, 0.26, 5, "ammo")
    if fine:
        for x, y, size in ((1.9, -5.6, 0.2), (-1.0, -5.3, 0.24), (2.0, 3.3, 0.26), (2.3, 2.9, 0.18), (-3.0, 3.1, 0.22), (2.75, 0.75, 0.2), (3.7, 0.35, 0.24), (4.6, 0.4, 0.3), (-4.6, 2.35, 0.2), (3.2, -3.85, 0.18), (-0.75, -2.65, 0.2), (1.62, 0.75, 0.16)):
            chunk(p, x, y, 0, size, 90 * x, 8, 0.35)
        for k in range(4):
            p.bag(-1.0 + 0.3 * k, 2.25 + 0.06 * k, 0, 20 * k)
    if shown:
        for x, y in ((-5.2, -2.2), (-2.5, -3.7), (3.3, -5.7), (5.35, -2.7), (3.1, 0.3), (5.1, 0.35), (2.35, 3.6), (-1.9, 3.7), (-5.3, 0.6), (-1.4, -5.2), (-3.9, 2.4), (1.95, -5.5))[::1 if fine else 2]:
            p.tuft(x, y, 0.28)
    return p.done()
