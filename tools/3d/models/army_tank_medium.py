"""The model army_tank_medium, a medium tank of 1944 to 1960, built by tools/3d/army.py.

Cast rounded turret with a bustle, long gun with a muzzle brake, sloped front, five large road wheels a side, and the
kit its crew hangs on it. No one vehicle: the parts are what most designs of those years had in common."""
from army import *

SPOTS = {"loc_cannon": (0.0, -2.34, 1.042)}

INNER, OUTER = 0.45, 0.71  # tracks
FENDER = 0.475
DECK = 0.76
WHEELS = [-0.84 + 0.42 * k for k in range(5)]
ROAD, IDLER = (0.220, 0.185), (0.280, 0.140)  # height of the axle, radius
BELT = 0.035
GUN_Z, GUN_RISE = 0.945, 0.053  # the gun points up a little: rise for each unit of length
PANE = 0.0833  # the strips have a weld seam at every twelfth; cast steel must stay between two of them


def turned_out(p, points, uvs, inside):
    """A face whose front looks away from the point `inside`."""
    a = np.array(points, float)
    n = sum(np.cross(a[i] - a[0], a[i + 1] - a[0]) for i in range(1, len(a) - 1))
    if n @ (a.mean(0) - np.array(inside, float)) < 0:
        points, uvs = points[::-1], uvs[::-1]
    p.face([tuple(q) for q in points], uvs)


def plate(p, points, inside, strip="olive", offset=0.0, rows=(0.12, 0.88), scale=0.13):
    """Flat piece of armour of any convex outline: its first edge is the foot."""
    a = np.array(points, float)
    along = (a[1] - a[0]) / np.linalg.norm(a[1] - a[0])
    n = np.cross(along, a[2] - a[0])
    up = np.cross(n / np.linalg.norm(n), along)
    high = max((q - a[0]) @ up for q in a)
    turned_out(p, points, [p.sheet.uv(strip, offset + (q - a[0]) @ along * scale, rows[1] - (q - a[0]) @ up / high * (rows[1] - rows[0])) for q in a], inside)


def lathe(p, start, towards, profile, sides, strips, cap=None, offset=0.0):
    """Round body about an axis. profile: [(distance from start, radius)]; strips: one name, or one for each piece."""
    start, d = np.array(start, float), np.array(towards, float)
    d /= np.linalg.norm(d)
    u = np.cross(d, (0, 0, 1.0))
    u /= np.linalg.norm(u)
    v = np.cross(u, d)
    turns = [2 * math.pi * (k + 0.5) / sides for k in range(sides + 1)]
    ring = lambda s, r: [start + d * s + r * (math.cos(t) * u + math.sin(t) * v) for t in turns]
    rows = [0.46 - 0.34 * math.sin(t) for t in turns]  # light from above, the strip's foot below
    for i, ((s0, r0), (s1, r1)) in enumerate(zip(profile, profile[1:])):
        strip = strips if isinstance(strips, str) else strips[i]
        a, b = ring(s0, r0), ring(s1, r1)
        for k in range(sides):
            uvs = [p.sheet.uv(strip, offset + s * 0.13, rows[j]) for s, j in ((s0, k), (s0, k + 1), (s1, k + 1), (s1, k))]
            # wound by hand: a disc's faces have no inside to look away from
            p.face([tuple(q) for q in (a[k + 1], a[k], b[k], b[k + 1])], [uvs[1], uvs[0], uvs[3], uvs[2]])
    if cap:
        p.face([tuple(q) for q in ring(*profile[-1])[:-1]][::-1], [p.sheet.uv(cap, 0.02 + 0.02 * math.cos(t), 0.5 + 0.3 * math.sin(t)) for t in turns[:-1]][::-1])


# ---------------------------------------------------------------- running gear
def outline(level):
    """The belt round wheels, idler and sprocket, (y, z), from the front bottom backwards."""
    n = (16, 10, 6)[level]
    spots = []
    for y, (z, r) in ((WHEELS[0], ROAD), (WHEELS[-1], ROAD), (-1.20, IDLER), (1.20, IDLER)):
        spots += [(round(y + (r + BELT) * math.sin(2 * math.pi * k / n), 5), round(z - (r + BELT) * math.cos(2 * math.pi * k / n), 5)) for k in range(n)]
    spots = sorted(set(spots))

    def half(points):
        line = []
        for q in points:
            while len(line) > 1 and (line[-1][0] - line[-2][0]) * (q[1] - line[-2][1]) - (line[-1][1] - line[-2][1]) * (q[0] - line[-2][0]) <= 1e-6:
                line.pop()
            line.append(q)
        return line[:-1]
    return half(spots) + half(spots[::-1])


def between(line, y0, y1):
    """The part of a convex outline with y0 <= y <= y1."""
    for limit, way in ((y0, 1), (y1, -1)):
        out = []
        for a, b in zip(line, line[1:] + line[:1]):
            ia, ib = way * (a[0] - limit) >= -1e-9, way * (b[0] - limit) >= -1e-9
            if ia:
                out.append(a)
            if ia != ib:
                t = (limit - a[0]) / (b[0] - a[0])
                q = (limit, a[1] + (b[1] - a[1]) * t)
                if math.dist(q, a) > 1e-6 and math.dist(q, b) > 1e-6:
                    out.append(q)
        line = out
    return line


def track(p, way):
    uv = p.sheet.uv
    line = outline(p.level)
    a, b = way * INNER, way * OUTER
    size = sum(math.dist(q, r) for q, r in zip(line, line[1:] + line[:1]))
    whole, run = 4, 0.0  # repeats of 16 links once round
    for q, r in zip(line, line[1:] + line[:1]):
        s0, s1 = run / size * whole, (run + math.dist(q, r)) / size * whole
        run += math.dist(q, r)
        mid = (0, 0, 0.23)
        turned_out(p, [(a, *q), (b, *q), (b, *r), (a, *r)], [uv("track", s0, 0), uv("track", s0, 1), uv("track", s1, 1), uv("track", s1, 0)], (way * 0.58, 0, 0.23))
        if p.level:
            continue
        # the thickness of the belt, and its inside, seen between the wheels
        qi, ri = [(y + (max(min(y, 1.0), -1.0) * 0.99 - y) * 0.12, z + (0.23 - z) * 0.155) for y, z in (q, r)]
        turned_out(p, [(b, *q), (b, *r), (b, *ri), (b, *qi)], [uv("track", s0, 0.02), uv("track", s1, 0.02), uv("track", s1, 0.2), uv("track", s0, 0.2)], mid)
        turned_out(p, [(a, *qi), (b, *qi), (b, *ri), (a, *ri)], [uv("track", s0, 0), uv("track", s0, 1), uv("track", s1, 1), uv("track", s1, 0)],
                   (way * 0.58, 3 * q[0], 3 * q[1]))
        if abs(q[0] + r[0]) > 2.0:  # beside the nose and the tail one sees the inner edge too
            turned_out(p, [(a, *q), (a, *r), (a, *ri), (a, *qi)], [uv("dark", 0.1, 0.5)] * 4, (way * 0.58, 0, 0.23))
        # bars that bite, where the outline of the belt is seen
        n = round(math.dist(q, r) / (size / 64))
        if n and abs(q[0] + r[0]) > 2.0 and q[1] + r[1] < 0.88:
            d = np.array((r[0] - q[0], r[1] - q[1])) / math.dist(q, r)
            for k in range(n):
                c = np.array(q) + (np.array(r) - q) * (k + 0.5) / n
                foot = [c - d * 0.02, c + d * 0.02]
                top = c + np.array((d[1], -d[0])) * 0.018
                for f in foot:
                    turned_out(p, [(a, *f), (b, *f), (b, *top), (a, *top)], [uv("steel", 0, 0.9), uv("steel", 0.2, 0.9), uv("steel", 0.2, 0.1), uv("steel", 0, 0.1)], (way * 0.58, *(c - (top - c))))
    if p.level:  # pictures of the wheels, each cut from the strip so that it stays round
        for y0, y1 in ((-1.5, -1.0), (1.0, 1.5)):  # what shows of the inner side beside the nose and the tail
            piece = between(line, y0, y1)
            turned_out(p, [(a, *q) for q in piece], [uv("dark", 0.1, 0.5)] * len(piece), (way * 0.58, (y0 + y1) / 2, 0.23))
        for k, y in enumerate([-1.20] + WHEELS + [1.20]):
            y0, y1 = max(y - 0.21, -1.5 if k == 0 else -1.05), min(y + 0.21, 1.5 if k == 6 else 1.05)
            piece = between(line, y0, y1)
            turned_out(p, [(b, *q) for q in piece], [uv("run", ((0, 1, 2, 3, 4, 1, 3)[k] + 0.5) / 8 + (q[0] - y) / 0.728 / 8, 1 - q[1] / 0.455) for q in piece], (0, y, 0.23))
            if p.level == 1:
                lathe(p, (b, y, 0.216 if 0 < k < 6 else 0.235), (way, 0, 0), [(0, 0.055), (0.022, 0.042)], 5, "olive", "olive")


def wheels(p, way):
    """Level 0 only."""
    side = (way, 0, 0)
    for y in WHEELS:
        z, r = ROAD
        lathe(p, (way * 0.50, y, z), side, [(0, r), (0.175, r), (0.180, r * 0.80), (0.150, r * 0.32)], 12, ("rubber", "rubber", "olive"), offset=0.09)
        lathe(p, (way * 0.645, y, z), side, [(0, 0.062), (0.045, 0.045)], 6, "olive", "olive")
        for k in range(5):  # holes in the dish
            a = 2 * math.pi * (k + 0.25) / 5
            q = [(0.665 + 0.012 * (rr > 0.1), y + rr * math.cos(a + s), z + rr * math.sin(a + s)) for rr, s in ((0.088, -0.22), (0.088, 0.22), (0.125, 0.2), (0.125, -0.2))]
            turned_out(p, [(way * x, yy, zz) for x, yy, zz in q], [p.sheet.uv("dark", 0.1, 0.5)] * 4, (0, y, z))
    for y, teeth in ((-1.20, 0), (1.20, 10)):
        z, r = IDLER
        lathe(p, (way * 0.50, y, z), side, [(0, r), (0.17, r), (0.175, r * 0.72), (0.145, r * 0.40)], 9, ("steel", "steel", "olive"), offset=0.09)
        lathe(p, (way * 0.64, y, z), side, [(0, 0.056), (0.05, 0.045)], 6, "olive", "steel")
        for k in range(teeth):
            a = 2 * math.pi * k / teeth
            tip = [(way * 0.680, y + rr * math.cos(a + s), z + rr * math.sin(a + s)) for rr, s in ((r * 0.86, -0.16), (r * 0.86, 0.16), (r * 1.09, 0))]
            turned_out(p, tip, [p.sheet.uv("steel", 0.1 * k + 0.02 * j, 0.2) for j in range(3)], (0, y, z))


# ---------------------------------------------------------------- hull
def hull(p):
    level, mid = p.level, (0, 0, 0.45)
    fine = level == 0
    # the tub between the tracks: belly plate up to the nose, then the sloped front over the full width
    nose = [(-1.00, 0.17), (-1.30, 0.27), (-1.385, 0.40), (-1.285, 0.48)] if level < 2 else [(-1.00, 0.17), (-1.385, 0.38), (-1.285, 0.48)]
    w = INNER - 0.02
    for k, ((y0, z0), (y1, z1)) in enumerate(zip(nose, nose[1:])):
        plate(p, [(-w, y0, z0), (w, y0, z0), (w, y1, z1), (-w, y1, z1)], mid, rows=((0.6, 0.95), (0.35, 0.6), (0.12, 0.35))[k])
    for s in (-1, 1):
        side = [(1.28, 0.17)] + nose + [(1.32, 0.48)]
        if level == 0:  # behind the wheels
            plate(p, [(s * w, y, z) for y, z in side], mid, "olive", rows=(0.55, 1.0))
        else:
            plate(p, [(s * w, y, z) for y, z in nose + [(-1.0, 0.48)]], mid)
    plate(p, [(-w, 1.28, 0.17), (w, 1.28, 0.17), (w, 1.32, 0.48), (-w, 1.32, 0.48)], mid)
    low = [(-0.60, -1.285, 0.48), (0.60, -1.285, 0.48), (0.60, 1.32, 0.48), (-0.60, 1.32, 0.48)]
    top = [(-0.51, -0.86, DECK), (0.51, -0.86, DECK), (0.51, 1.20, DECK), (-0.51, 1.20, DECK)]
    for k in range(4):
        j = (k + 1) % 4
        plate(p, [low[k], low[j], top[j], top[k]], mid, offset=0.21 * k)
    p.quad(top, "olive", 0.14, 0.4, (0.15, 0.85))
    for s in (-1, 1):  # mudguards, their front ends bent down
        a, b = sorted((s * w, s * (OUTER + 0.025)))
        p.box(a, -1.22, b, 1.36, FENDER, FENDER + 0.018, "olive", top="olive", below=fine)
        flap = [(a, -1.40, 0.415), (b, -1.40, 0.415), (b, -1.22, FENDER + 0.018), (a, -1.22, FENDER + 0.018)]
        p.sheet2(flap, "olive", 0.05, 0.1, (0.1, 0.9), back="dark")
        flap = [(b, 1.43, 0.36), (a, 1.43, 0.36), (a, 1.36, FENDER + 0.018), (b, 1.36, FENDER + 0.018)]
        if level < 2:
            p.sheet2(flap, "olive", 0.05, 0.3, (0.1, 0.9), back="dark")
    stowage(p)


def on_glacis(x, up, lift=0.0):
    """A point of the sloped front: up from 0 at its foot to 1 at the deck."""
    n = np.array((0, -0.28, 0.425)) / math.hypot(0.28, 0.425)
    return tuple(np.array((x, -1.285 + 0.425 * up, 0.48 + 0.28 * up)) + n * lift)


def slab(p, x0, x1, u0, u1, high, strip, repeat=0.1, offset=0.0):
    """Box lying on the sloped front."""
    f = lambda x, u: (on_glacis(x, u), on_glacis(x, u, high))
    (a, at), (b, bt), (c, ct), (d, dt) = f(x0, u0), f(x1, u0), f(x1, u1), f(x0, u1)
    p.quad([at, bt, ct, dt], strip, repeat, offset)
    for q in ((a, b, bt, at), (b, c, ct, bt), (c, d, dt, ct), (d, a, at, dt)):
        p.quad(list(q), "steel" if strip == "track" else strip, 0.05, offset)


def bin_(p, s, y0, y1, high, deep=0.17, strip="olive"):
    """Box on the mudguard on side s; its lid overhangs a little at level 0."""
    a, b = sorted((s * (OUTER + 0.015 - deep), s * (OUTER + 0.015)))
    z = FENDER + 0.018
    p.box(a, y0, b, y1, z, z + high, strip, top=strip)
    if p.level == 0 and strip == "olive":
        p.box(a - 0.006, y0 - 0.006, b + 0.006, y1 + 0.006, z + high, z + high + 0.014, strip, top=strip, below=True)
        for y in (y0 + 0.08, y1 - 0.08):  # catches
            q = [(s * (OUTER + 0.023), y - s * 0.014, z + high - 0.05), (s * (OUTER + 0.023), y + s * 0.014, z + high - 0.05), (s * (OUTER + 0.023), y + s * 0.014, z + high + 0.01), (s * (OUTER + 0.023), y - s * 0.014, z + high + 0.01)]
            p.quad(q, "steel", 0.02)


def stowage(p):
    level = p.level
    fine = level == 0
    for s in (-1, 1):
        bin_(p, s, -0.62, -0.10, 0.15)
        bin_(p, s, 0.42 if s > 0 else 0.10, 0.92 if s > 0 else 0.62, 0.17)
    # engine deck: gratings and the exhaust boxes
    if level < 2:
        p.box(-0.40, 0.56, 0.40, 1.14, DECK, DECK + 0.035, "olive", top="olive")
        z = DECK + 0.037
        for x in (-0.36, 0.02):
            p.pic([(x, 0.60, z), (x + 0.34, 0.60, z), (x + 0.34, 1.10, z), (x, 1.10, z)], "louvres")
        slab(p, -0.30, 0.02, 0.10, 0.34, 0.035, "track", 0.25)  # spare links on the front
        for s in (-1, 1):
            lathe(p, (s * 0.60, 0.98, 0.575), (0, 1, 0), [(0, 0.03), (0.02, 0.066), (0.30, 0.066), (0.32, 0.03), (0.46, 0.028)], (8, 5)[level], ("steel",) * 4, "dark", 0.2)
        p.tube((-0.40, 1.27, 0.72), (0.40, 1.27, 0.72), 0.075, "tarp", 8, "tarp")  # rolled canvas over the tail
        p.box(0.10, 1.31, 0.32, 1.40, 0.40, 0.60, "olive", top="olive", below=True)
        for k in range(3 if fine else 2):
            p.jerry(-0.33 + 0.12 * k, 1.38, 90, 0.36)
        for x in (-0.47, 0.47):  # headlamps
            x0, y0, z0 = on_glacis(x, 0.42)
            lathe(p, (x0, y0 + 0.04, z0 + 0.05), (0, -1, 0), [(0, 0.025), (0.05, 0.046), (0.09, 0.046)], (8, 5)[level], "olive", None, 0.02)
            y = y0 - 0.051
            p.pic([(x - 0.036, y, z0 + 0.014), (x + 0.036, y, z0 + 0.014), (x + 0.036, y, z0 + 0.086), (x - 0.036, y, z0 + 0.086)], "headlamp")
        for x in (-0.27, 0.27):  # hatches of the driver and his mate
            p.drum(x, -0.70, DECK, DECK + 0.03, 0.115, "olive", 0.105, "olive", sides=(10, 6)[level], repeat=0.08)
        # hull machine gun in its ball
        c = np.array(on_glacis(0.27, 0.62))
        lathe(p, c + (0, 0.03, -0.02), (0, -1, 0.08), [(0, 0.085), (0.06, 0.075), (0.10, 0.03), (0.25, 0.017)] if fine else [(0, 0.085), (0.08, 0.05), (0.25, 0.017)], (8, 5)[level], ("olive", "olive", "steel")[:3 if fine else 2], "dark", 0.1)
    if level == 2:
        return
    for x in (-0.26, 0.0, 0.26):  # straps round the canvas
        p.tube((x - 0.012, 1.27, 0.72), (x + 0.012, 1.27, 0.72), 0.081, "dark", 8)
    # tow cable along the left side
    line = [(-0.60, -1.12, 0.51), (-0.565, -0.78, 0.64), (-0.545, -0.2, 0.70), (-0.545, 0.4, 0.70), (-0.555, 0.86, 0.68), (-0.60, 0.94, 0.56)]
    for a, b in zip(line, line[1:]):
        p.tube(a, b, 0.014, "steel", 3)
    p.crate(0.635, 0.17, 0.44, 0.15, 0.14, FENDER + 0.018, 90, "ammo")
    p.crate(-0.62, 0.80, 0.26, 0.14, 0.12, FENDER + 0.018, 90, "crate")
    if not fine:
        return
    p.tube((0.70, -1.12, 0.515), (0.70, -0.68, 0.515), 0.011, "steel", 4)  # crowbar
    slab(p, -0.42, -0.12, 0.60, 0.88, 0.02, "olive", 0.06, 0.02)  # driver's visor
    slab(p, -0.35, -0.19, 0.70, 0.76, 0.028, "dark", 0.05)
    slab(p, -0.52, 0.52, 0.46, 0.485, 0.05, "olive", 0.1)  # splash rail
    for x in (-0.27, 0.27):
        p.box(x - 0.045, -0.80, x + 0.045, -0.75, DECK + 0.02, DECK + 0.065, "steel", top="olive")
        p.box(x - 0.02, -0.60, x + 0.02, -0.575, DECK + 0.02, DECK + 0.05, "steel", top="steel")
    for x in (-0.47, 0.47):  # guards of the lamps
        x0, y0, z0 = on_glacis(x, 0.34)
        for s in (-1, 1):
            p.tube((x + s * 0.06, y0 - 0.01, z0), (x + s * 0.05, y0 - 0.02, z0 + 0.13), 0.007, "steel", 3)
        p.tube((x - 0.055, y0 - 0.02, z0 + 0.13), (x + 0.055, y0 - 0.02, z0 + 0.13), 0.007, "steel", 3)
    for s in (-1, 1):  # towing eyes, front and rear
        for y, z in ((-1.395, 0.33), (1.335, 0.27)):
            p.box(s * 0.33 - 0.022, y - 0.04, s * 0.33 + 0.022, y + 0.04, z - 0.04, z + 0.045, "steel", top="steel", below=True)
    p.tube((0.64, -1.10, 0.512), (0.64, -0.74, 0.512), 0.012, "brass", 4)  # shovel
    p.box(0.595, -1.20, 0.685, -1.08, 0.495, 0.512, "steel", top="steel")
    for y in (0.40, 0.48):
        p.drum(0.30 if y < 0.45 else -0.30, 0.49, DECK, DECK + 0.03, 0.05, "olive", 0.045, "olive", sides=7, repeat=0.05)  # filler caps


# ---------------------------------------------------------------- turret
def shell(p, rings, n):
    """Cast body from rings (z, half width, reach to the front, reach to the rear), and a flat roof."""
    uv = p.sheet.uv
    y0 = -0.13
    rows = []
    for z, w, f, b in rings:
        ring = []
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            s, c = math.sin(a), math.cos(a)
            e = 0.80  # below 1: squarer than an ellipse
            x, y = math.copysign(abs(s) ** e, s) * w, -math.copysign(abs(c) ** e, c)
            ring.append((x, y0 + y * (f if y < 0 else b), z))
        rows.append(ring)
    quarter = n // 4
    wave = [abs((k % (2 * quarter)) - quarter) / quarter for k in range(n + 1)]  # to and fro inside one pane: no seam
    z0, z1 = rings[0][0], rings[-1][0]
    t = lambda z: 0.84 - 0.70 * (z - z0) / (z1 - z0)
    for low, high in zip(rows, rows[1:]):
        for k in range(n):
            j = (k + 1) % n
            spots = [uv("olive", PANE * (4.08 + 0.84 * wave[i]), t(q[2])) for i, q in ((k, low[k]), (k + 1, low[j]), (k + 1, high[j]), (k, high[k]))]
            p.face([low[k], low[j], high[j], high[k]], spots)
    p.face(rows[-1], [uv("olive", PANE * (4.5 + 0.8 * x), 0.30 + 0.35 * y) for x, y, z in rows[-1]])
    return rows


def gun(p):
    level = p.level
    n = (10, 8, 4)[level]
    start, d = np.array((0, -0.50, GUN_Z)), (0, -1, GUN_RISE)
    if level < 2:
        # rounded shield across the front of the turret
        r = [(-0.27, 0.095), (-0.22, 0.155), (0.22, 0.155), (0.27, 0.095)]
        lathe(p, (0, -0.565, GUN_Z), (1, 0, 0), [(-0.271, 0.0)] + r + [(0.271, 0.0)], (12, 7)[level], "olive", None, PANE * 4.5)
        lathe(p, start, d, [(0.15, 0.125), (0.26, 0.105), (0.40, 0.066), (0.42, 0.052), (1.00, 0.046), (1.02, 0.040), (1.60, 0.036)] if level == 0
              else [(0.15, 0.125), (0.26, 0.105), (0.40, 0.056), (1.60, 0.038)], n, "olive", None, PANE * 6.1)
        # muzzle brake: two baffles with dark gaps
        lathe(p, start, d, [(1.58, 0.036), (1.60, 0.066), (1.66, 0.068), (1.67, 0.044), (1.71, 0.044), (1.72, 0.066), (1.80, 0.062), (1.835, 0.044)] if level == 0
              else [(1.59, 0.036), (1.595, 0.066), (1.66, 0.068), (1.66, 0.046), (1.72, 0.046), (1.72, 0.068), (1.835, 0.050)], n,
              ("olive", "olive", "steel", "dark", "steel", "olive", "olive") if level == 0 else ("olive", "olive", "olive", "dark", "olive", "olive"), "dark", 0.11)
    else:
        lathe(p, start, d, [(0, 0.15), (0.24, 0.13), (0.40, 0.055), (1.60, 0.040)], n, "olive", None, PANE * 6.1)
        lathe(p, start, d, [(1.60, 0.072), (1.83, 0.066)], n, "olive", "dark", PANE * 6.1)
    if level == 0:
        # sight and coaxial machine gun
        p.tube((0.17, -0.70, GUN_Z + 0.03), (0.17, -0.83, GUN_Z + 0.037), 0.015, "steel", 5, "dark")
        p.pic([(-0.19, -0.722, GUN_Z + 0.02), (-0.13, -0.722, GUN_Z + 0.02), (-0.13, -0.716, GUN_Z + 0.06), (-0.19, -0.716, GUN_Z + 0.06)], "glass")


def machine_gun(p, x, y, z):
    """Heavy machine gun against aircraft on the commander's hatch."""
    fine = p.level == 0
    aim = np.array((-0.10, -1, 0.16)) / np.linalg.norm((-0.10, -1, 0.16))
    c = np.array((x, y, z + 0.09))
    if p.level < 2:
        p.tube((x, y, z - 0.02), tuple(c), 0.016, "steel", 4)
    p.tube(tuple(c - aim * 0.16), tuple(c + aim * 0.14), 0.034 if fine else 0.038, "dark", 4, "dark")
    p.tube(tuple(c + aim * 0.14), tuple(c + aim * 0.52), 0.012 if fine else 0.018, "steel", 5 if fine else 3, "dark")
    if p.level < 2:
        p.crate(x + 0.075, y - 0.03, 0.13, 0.07, 0.09, z + 0.055, 84, "ammo")
    if fine:
        p.tube(tuple(c + aim * 0.14), tuple(c + aim * 0.27), 0.021, "steel", 6, "steel")
        for s in (-1, 1):
            p.tube(tuple(c - aim * 0.16 + (s * 0.02, 0, 0.0)), tuple(c - aim * 0.22 + (s * 0.03, 0, 0.02)), 0.009, "dark", 3)


def turret(p):
    level = p.level
    fine = level == 0
    rings = [(DECK, 0.40, 0.42, 0.42), (0.80, 0.455, 0.475, 0.62), (0.90, 0.475, 0.49, 0.70), (1.00, 0.445, 0.455, 0.69), (1.08, 0.375, 0.37, 0.62), (1.125, 0.27, 0.25, 0.49)]
    if level == 1:
        rings = [rings[k] for k in (0, 1, 3, 4, 5)]
    elif level == 2:
        rings = [(DECK, 0.42, 0.44, 0.50), (0.90, 0.475, 0.49, 0.70), (1.125, 0.29, 0.28, 0.52)]
    rings = [(z, w * 1.07, f, b) for z, w, f, b in rings]
    shell(p, rings, (20, 16, 8)[level])
    roof = rings[-1][0]
    gun(p)

    # commander's cupola on the right with its lid thrown open, loader's hatch on the left
    x, y = 0.17, 0.05
    n = (12, 8, 5)[level]
    p.drum(x, y, roof - 0.05, roof + 0.075, 0.145, "olive", 0.128, None if fine else "olive", sides=n, repeat=0.10)
    if fine:
        p.band(x, y, (0.128, roof + 0.075), (0.095, roof + 0.080), n, "olive", (0.4, 0.3))
        p.band(x, y, (0.095, roof + 0.080), (0, roof + 0.03), n, "dark")
        for k in range(6):  # vision blocks
            a = math.pi / 3 * k + 0.26
            with p.at(x + 0.133 * math.cos(a), y + 0.133 * math.sin(a), math.degrees(a) + 90):
                p.box(-0.032, -0.014, 0.032, 0.014, roof + 0.015, roof + 0.052, "dark", top="steel")
    if level < 2:
        p.sheet2([(x + 0.09, y + 0.15, roof + 0.07), (x - 0.09, y + 0.15, roof + 0.07), (x - 0.075, y + 0.20, roof + 0.215), (x + 0.075, y + 0.20, roof + 0.215)], "olive", 0.05, 0.02, (0.2, 0.8), back="steel")
        p.drum(-0.16, 0.06, roof - 0.02, roof + 0.025, 0.12, "olive", 0.11, "olive", sides=n, repeat=0.08)
        # kit slung round the bustle: canvas, bed rolls, spare links on the cheeks
        p.tube((-0.30, 0.625, 0.92), (0.30, 0.625, 0.92), 0.085, "tarp", 8, "tarp")
        p.tube((-0.22, 0.60, 1.07), (0.18, 0.60, 1.07), 0.060, "net", 7, "net")
        for s in (-1, 1):
            for k in range(3 if fine else 1):
                y0, y1 = (-0.30 + 0.13 * k, -0.18 + 0.13 * k) if fine else (-0.30, 0.08)
                w0, w1 = 0.545, 0.525
                q = [(s * w0, y0, 0.84), (s * w0, y1, 0.84), (s * w1, y1, 1.00), (s * w1, y0, 1.00)]
                p.quad(q if s > 0 else [q[1], q[0], q[3], q[2]], "track", 1 / 16 if fine else 3 / 16, k / 16)
                for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
                    inner = lambda v: (v[0] - s * 0.06, v[1], v[2])
                    turned_out(p, [q[a], q[b], inner(q[b]), inner(q[a])], [p.sheet.uv("steel", 0.05 * j, 0.5) for j in (0, 1, 1, 0)], (s * 0.50, (y0 + y1) / 2, 0.92))
    machine_gun(p, x, y - 0.13, roof + 0.08)
    if level == 2:
        p.tube((-0.28, 0.62, 0.95), (0.28, 0.62, 0.95), 0.10, "tarp", 4, "tarp")
        return
    for x in (-0.2, 0.2):
        p.tube((x - 0.012, 0.625, 0.92), (x + 0.012, 0.625, 0.92), 0.092, "dark", 8)
    # aerial tied back
    line = [(-0.24, 0.36, 1.08), (-0.25, 0.42, 1.24), (-0.25, 0.62, 1.36), (-0.24, 0.95, 1.385)]
    for a, b in list(zip(line, line[1:])):
        p.tube(a, b, 0.007, "dark", 3)
    if not fine:
        return
    p.drum(-0.24, 0.36, 1.05, 1.13, 0.028, "steel", 0.018, "dark", sides=6)
    p.dome(0.0, 0.27, roof - 0.01, 0.075, 0.045, "olive")  # ventilator
    p.box(-0.06, -0.27, 0.03, -0.19, roof - 0.03, roof + 0.05, "olive", top="steel")  # gunner's sight
    p.pic([(-0.05, -0.272, roof), (0.02, -0.272, roof), (0.02, -0.272, roof + 0.045), (-0.05, -0.272, roof + 0.045)], "glass")
    for s in (-1, 1):  # lifting eyes and grab rails
        p.tube((s * 0.33, -0.36, 1.03), (s * 0.35, -0.42, 1.08), 0.016, "olive", 4, "olive")
        p.tube((s * 0.49, 0.16, 1.00), (s * 0.44, 0.35, 1.01), 0.009, "steel", 3)
        for y0, x0 in ((0.16, 0.43), (0.35, 0.38)):
            p.tube((s * x0, y0, 0.99), (s * (x0 + 0.06), y0, 1.005), 0.009, "steel", 3)


def build(sheet, level):
    p = Part(sheet, level)
    for way in (-1, 1):
        track(p, way)
        if level == 0:
            wheels(p, way)
    hull(p)
    turret(p)
    return p.done()
