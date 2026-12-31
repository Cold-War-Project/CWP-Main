"""The model battle_squad, a landing zone of air-mobile infantry of 1955 to 2046, built by tools/3d/field.py.

A swept circle with marker panels in the middle; the squad's cover along its front, sandbags on the left and a felled
trunk on the right; sling loads, the mortar pit and the stretcher point at the right rear; drums and cut trees at the
left edge; a helicopter that did not make it, craters and tank tracks lead to the enemy."""
from field import *
from models.barricade_mechanized import ruts, tilted
from models.first_aid import patient


def limb(p, line, radii, strip="logs", ends=True):
    """A trunk or branch through the points of line, thinner towards its tip; Part.tube has one radius only."""
    n = (7, 5, 3)[p.level] if radii[0] > 0.08 else 3
    rings = []
    for i, q in enumerate(line):
        a, b = np.array(line[max(i - 1, 0)], float), np.array(line[min(i + 1, len(line) - 1)], float)
        d = (b - a) / np.linalg.norm(b - a)
        u = np.cross(d, (0, 0, 1.0))
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        rings.append([tuple(np.array(q, float) + radii[i] * (math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * v)) for k in range(n)])
    for a, b, q, r in zip(rings, rings[1:], line, line[1:]):
        for k in range(n):
            j = (k + 1) % n
            p.quad([a[j], b[j], b[k], a[k]], strip, math.dist(q, r) / 3, 0.13 * k, (0.08, 0.27))
    if ends:
        for ring, turn in ((rings[0], -1), (rings[-1], 1)):
            spots = [p.sheet.uv("logend", (5.5 + 0.40 * math.cos(2 * math.pi * k / n)) / 32, 0.5 + 0.40 * math.sin(2 * math.pi * k / n)) for k in range(n)]
            p.face(ring[::turn], spots[::turn])


def tree(p, long=2.4, r=0.17, crown=1.0, seed=0):
    """A felled tree along +x from its sawn foot at the origin, the leafy head at the far end."""
    limb(p, [(0, 0, r * 0.9), (long * 0.55, 0.05, r * 0.95), (long, -0.02, r * 1.1)], [r, r * 0.8, r * 0.45])
    sides = (((0.52, 1, 0.50), (0.62, -1, 0.62), (0.76, 1, 0.55), (0.88, -1, 0.42)), ((0.56, 1, 0.55), (0.70, -1, 0.6)), ())[p.level]
    for k, (t, s, far) in enumerate(sides):
        far *= crown
        limb(p, [(long * t, 0, r), (long * t + far * 0.6, s * far * 0.7, r + 0.22 * far + 0.1 * (k % 2))], [r * 0.42, r * 0.16], "logs", False)
    leaves = (((0.60, 0.34, 0.8), (0.66, -0.36, 0.85), (0.82, 0.28, 0.9), (0.90, -0.26, 0.8), (1.02, 0.05, 0.95), (1.12, 0.22, 0.7), (1.14, -0.24, 0.7)),
              ((0.62, 0.30, 0.95), (0.72, -0.32, 1.0), (0.95, 0.10, 1.1), (1.10, -0.12, 0.9)), ((0.75, 0.1, 1.1), (1.0, -0.1, 1.1)))[p.level]
    for k, (t, y, size) in enumerate(leaves):  # each a leaning card with another across it
        x, y, h = long * t, y * crown, size * crown * 0.5
        for a in ((0.5 + k, 2.1 + k) if p.level == 0 else (0.5 + k,)):
            c, s = h * math.cos(a), h * math.sin(a)
            p.card([(x - c, y - s, 0.0), (x + c, y + s, 0.0), (x + c - s * 0.5, y + s + c * 0.5, h * 1.35), (x - c - s * 0.5, y - s + c * 0.5, h * 1.35)], "brush", 1 / 8, ((k + seed) % 8) / 8)


def stump(p, x, y, r=0.17, high=0.24):
    with p.at(x, y, 40 * x):
        n = (8, 6, 4)[p.level]
        p.drum(0, 0, LOW, high, r * 1.25, "logs", r1=r, sides=n, repeat=0.3)
        p.face([(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), high) for k in range(n)],
               [p.sheet.uv("logend", (9.5 + 0.42 * math.cos(2 * math.pi * k / n)) / 32, 0.5 + 0.42 * math.sin(2 * math.pi * k / n)) for k in range(n)])


def ring(x, y, r, n, start=0.0):
    return [(x + r * math.cos(start + 2 * math.pi * k / n), y + r * math.sin(start + 2 * math.pi * k / n)) for k in range(n)]


def crater(p, x, y, r=0.6):
    """Shell hole: nothing can be dug, so a thrown-up rim round dark wet earth."""
    n = (12, 8, 6)[p.level]
    path = ring(x, y, r, n, x)
    if p.level == 2:
        p.sweep(path, [(0.4 * r, -0.03), (0, 0.16), (-0.35 * r, 0.014)], [("earth", 0, 1), ("mud", 0, 0.6)], closed=True)
    else:
        p.sweep(path, [(0.62 * r, -0.03), (0.16 * r, 0.13), (-0.04 * r, 0.15), (-0.40 * r, 0.016)], [("earth", 0.3, 1), ("earth", 0, 0.3), ("clay", 0, 1)], closed=True, wobble=0.22)
    p.floor(ring(x, y, r * 0.66, n, x), "mud", 0.014)
    if p.level < 2:
        p.floor(ring(x, y, r * 0.30, n, x), "dark", 0.02)


def circle(p, x, y, r):
    """The swept landing circle, laid in bands so that the earth keeps its grain. It is cut small, because every vertex
    follows the terrain and a wide face would sink into a slope."""
    rows, n = ((8, 7), (6, 5), (4, 2))[p.level]
    edge = [math.pi * (j / rows - 0.5) for j in range(rows + 1)]
    uv = p.sheet.uv
    for j, (a, b) in enumerate(zip(edge, edge[1:])):
        t0, t1 = (0.96, 0.04) if j % 2 else (0.04, 0.96)  # mirrored, so the bands meet without a seam
        for k in range(n):
            q = [(r * math.cos(e) * (2 * m / n - 1), r * math.sin(e), t) for e, m, t in ((a, k, t0), (a, k + 1, t0), (b, k + 1, t1), (b, k, t1))]
            p.face([(x + u, y + v, 0.013) for u, v, _ in q], [uv("earth", u * 0.13 + 0.31 * (j // 2), t) for u, _, t in q])
    n = (24, 16, 10)[p.level]
    p.sweep(ring(x, y, r, n), [(0.24, -0.03), (0.08, 0.055), (-0.10, 0.010)], [("clay", 0.4, 1), ("clay", 0, 0.4)], closed=True, wobble=0.2 if p.level == 0 else 0)


def panel(p, x, y, turn, long=0.62, wide=0.26, strip="white"):
    """Cloth marker panel pegged to the ground, one end lifted a little by the wind."""
    with p.at(x, y, turn):
        a, b = long / 2, wide / 2
        p.quad([(-a, -b, 0.03), (a, -b, 0.03), (a, b, 0.035), (-a, b, 0.035)], strip, 0.12, 0.02, (0.1, 0.8))
        if p.level == 0:
            for s in (-1, 1):
                p.box(s * a - 0.03, -b, s * a + 0.03, b, 0, 0.05, "pole", top="pole")


def load(p, wide=0.95, long=0.80, high=0.62, cover="tarp"):
    """Pallet of stores in a cargo net, its four slings gathered in a ring on top."""
    w, l = wide / 2, long / 2
    p.box(-w - 0.05, -l - 0.05, w + 0.05, l + 0.05, LOW, 0.08, "planks", top="planks")
    if cover == "crate":
        for s in (-1, 1):
            p.cube(min(0, s * w), -l, max(0, s * w), l, 0.08, 0.08 + (high - 0.08) * 0.55, "crate", "crate_top")
        p.cube(-w * 0.85, -l * 0.9, w * 0.8, l * 0.9, 0.08 + (high - 0.08) * 0.55, high, "crate", "crate_top")
    else:
        p.cube(-w, -l, w, l, 0.08, high * 0.86, cover)
        low, top = [(-w, -l), (w, -l), (w, l), (-w, l)], [(-w * .7, -l * .7), (w * .7, -l * .7), (w * .7, l * .7), (-w * .7, l * .7)]
        for i in range(4):
            j = (i + 1) % 4
            p.quad([(*low[i], high * 0.86), (*low[j], high * 0.86), (*top[j], high), (*top[i], high)], cover, 0.3)
        p.quad([(*q, high) for q in top], cover, 0.3)
    if p.level == 2:
        return
    e, f, r = w + 0.015, l + 0.015, 0.016 if p.level == 0 else 0.022
    hook = (0.05, 0.0, high + 0.16)
    for x in (-e, e):
        for y in (-f, f):
            p.tube((x, y, 0.05), (x, y, high * 0.86), r, "rope", 3)
            p.tube((x, y, high * 0.86), hook, r, "rope", 3)
    for z in ((0.24, 0.42) if p.level == 0 else (0.33,)):
        q = [(-e, -f, z), (e, -f, z), (e, f, z), (-e, f, z)]
        for a, b in zip(q, q[1:] + q[:1]):
            p.tube(a, b, r, "rope", 3)
    if p.level == 0:
        for t in (-0.34, 0.34):
            for s in (-1, 1):
                p.tube((t * wide * 0.6, s * f, 0.05), (t * wide * 0.6, s * f, high * 0.88), r, "rope", 3)
                p.tube((s * e, t * long * 0.6, 0.05), (s * e, t * long * 0.6, high * 0.88), r, "rope", 3)
    p.ball(*hook, 0.05, "steel")


def mortar(p):
    """81 mm mortar, muzzle to -y."""
    p.drum(0, 0.20, 0.0, 0.05, 0.16, "steel", sides=(8, 6, 4)[p.level], cap="steel")
    p.tube((0, 0.20, 0.05), (0, -0.22, 0.76), 0.050, "olive", (7, 5, 3)[p.level], "dark")
    if p.level < 2:
        for s in (-1, 1):
            p.tube((s * 0.20, -0.36, 0.0), (0, -0.14, 0.60), 0.018, "steel", 3)


def helicopter(p):
    """Light transport helicopter down on its belly, 3.2 long, nose to -y: tail boom broken, one blade in the ground."""
    n = (10, 8, 5)[p.level]
    body = [(0, -1.16, 0.36, 0.09, 0.08), (0, -1.00, 0.40, 0.27, 0.21), (0, -0.62, 0.48, 0.38, 0.35), (0, -0.08, 0.50, 0.40, 0.37), (0, 0.38, 0.52, 0.35, 0.33),
            (0, 0.74, 0.60, 0.17, 0.18), (0.02, 1.15, 0.62, 0.095, 0.10), (0.16, 2.0, 0.26, 0.055, 0.06)]
    if p.level == 2:
        body = [body[i] for i in (0, 2, 4, 7)]
    rings = [[(x + w * math.cos(2 * math.pi * (k + 0.5) / n), y, z + h * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)] for x, y, z, w, h in body]
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for k in range(n):
            j = (k + 1) % n
            up, out = math.sin(2 * math.pi * (k + 1) / n), abs(math.cos(2 * math.pi * (k + 1) / n))
            q = [a[k], b[k], b[j], a[j]]
            if (i == 1 or (i == 0 and p.level == 2)) and up > -0.2:
                p.pic(q, "glass")
            elif i == 3 and out > 0.75 and p.level < 2:
                p.quad(q, "dark", 0.1)  # the open doors
            else:
                p.quad(q, "olive", 0.25, 0.1 * k, (0.3, 0.7))
    p.face(rings[0][:], [p.sheet.uv("olive", 0.01 * k, 0.5) for k in range(n)])
    p.face(rings[-1][::-1], [p.sheet.uv("dark", 0.01 * k, 0.5) for k in range(n)])
    p.box(-0.17, -0.22, 0.17, 0.52, 0.78, 0.97, "steel", top="olive")  # engine
    p.tube((0, 0.0, 0.92), (0, 0.0, 1.20), 0.035, "steel", 4 if p.level < 2 else 3, "steel" if p.level < 2 else None)
    for tip, wide in (((0.75, -1.45, 1.10), 0.075), ((-1.05, 1.15, 0.02), 0.075)):  # blades, the second bent down
        d = np.array(tip[:2]) / math.hypot(*tip[:2])
        s = np.array((-d[1], d[0])) * wide
        mid = (*(np.array(tip[:2]) * 0.55), 1.17 if tip[2] > 1 else 0.98)
        for a, b in (((0, 0, 1.17), mid), (mid, tip)):
            p.sheet2([(a[0] - s[0], a[1] - s[1], a[2]), (b[0] - s[0], b[1] - s[1], b[2]), (b[0] + s[0], b[1] + s[1], b[2]), (a[0] + s[0], a[1] + s[1], a[2])], "steel", 0.3)
    fin = [(0.155, 1.72, 0.40), (0.165, 2.02, 0.30), (0.17, 2.16, 0.80), (0.165, 1.98, 0.82)]
    p.sheet2(fin, "olive", 0.12)
    if p.level == 2:
        return
    p.sheet2([(-0.16, 1.62, 0.44), (0.40, 1.62, 0.44), (0.40, 1.80, 0.36), (-0.16, 1.80, 0.36)], "olive", 0.12)
    for a in (0.4, 0.4 + math.pi):
        c, s = 0.26 * math.cos(a), 0.26 * math.sin(a)
        p.sheet2([(0.20, 2.05 - 0.1 * s, 0.70 + 0.1 * c), (0.20, 2.05 + c - 0.1 * s, 0.70 + s + 0.1 * c), (0.20, 2.05 + c + 0.1 * s, 0.70 + s - 0.1 * c), (0.20, 2.05 + 0.1 * s, 0.70 - 0.1 * c)], "steel", 0.1)
    for s in (-1, 1):  # splayed skids
        p.tube((s * 0.52, -0.95, 0.10), (s * 0.52, 0.55, 0.10), 0.026, "steel", 4, "steel")
        for y in (-0.5, 0.25):
            p.tube((s * 0.52, y, 0.10), (s * 0.22, y, 0.26), 0.022, "steel", 3)


def lying(p, x, y, turn):
    with p.at(x, y, turn):
        p.tube((-0.26, 0, 0.17), (0.26, 0, 0.17), 0.17, "olive", p.round, "steel")


def build(sheet, level):
    p = Part(sheet, level)
    shown, fine = level < 2, level == 0

    # The landing circle, its panels round the edge and a Y of panels that shows the pilot the wind.
    cx, cy, r = -0.15, 0.25, 1.95
    circle(p, cx, cy, r)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        panel(p, cx + (r - 0.24) * math.cos(a), cy + (r - 0.24) * math.sin(a), math.degrees(a) + 90, strip="white" if k % 2 else "brass")
    for x, y, turn in ((0, -0.52, 90), (-0.27, 0.28, 125), (0.27, 0.28, 55)):
        panel(p, cx + x, cy + y, turn, 0.66, 0.24)

    # Cover of the left group: two sandbag walls with a gap, earth banked against them.
    for line in ([(-3.22, -1.42), (-2.72, -1.72), (-2.22, -2.16)], [(-1.98, -2.44), (-1.45, -2.68), (-0.92, -2.42), (-0.30, -2.12), (0.02, -1.80)]):
        path = p.curve(line, 0.42)
        p.sandbags(path, 0.48, 0.28)
        if shown:
            p.parapet([(x - 0.13, y - 0.24) for x, y in path], 0.26, 0.55)

    # Cover of the right group: a bag wall for one man, then the thick felled trunk.
    p.sandbags(p.curve([(-0.02, -0.68), (0.42, -0.86), (0.82, -0.98)], 0.42), 0.46, 0.28)
    with p.at(1.02, -1.55, 22):
        tree(p, 2.25, 0.24, 0.85)
    stump(p, 0.62, -1.62, 0.24, 0.26)

    # Trodden and torn ground, which ties the groups together.
    if shown:
        for x, y, a, b, turn in ((1.75, -4.62, 1.75, 0.55, -8), (2.2, -2.9, 1.15, 0.72, 8), (2.6, 3.0, 1.25, 0.85, 0), (-4.68, 1.15, 0.72, 0.68, 0)):
            n = 14 if fine else 9
            with p.at(x, y, turn):
                spots = [(a * (1 + 0.13 * math.sin(5 * k + x)) * math.cos(2 * math.pi * k / n), b * (1 + 0.13 * math.sin(4 * k + y)) * math.sin(2 * math.pi * k / n)) for k in range(n)]
                for k in range(n):  # a fan, so that the middle follows the terrain too
                    p.floor([(0, 0), spots[k], spots[(k + 1) % n]], "mud", 0.010, 1 + 0.2 * k)

    # Sling loads: one short of the line, one brought in beside the flag.
    with p.at(1.75, -2.75, 18):
        load(p, 1.05, 0.85, 0.66)
    with p.at(2.75, -3.05, -12):
        load(p, 0.80, 0.80, 0.56, "crate")
    with p.at(1.45, 2.55, 8):
        load(p, 0.85, 0.80, 0.64, "crate")

    # Mortar pit.
    mx, my = 2.95, 1.62
    p.floor(ring(mx, my, 0.66, (12, 8, 6)[level]), "mud", 0.013)
    p.sandbags([(mx + 0.72 * math.cos(math.radians(a)), my + 0.72 * math.sin(math.radians(a))) for a in np.linspace(125, 415, (13, 8, 5)[level])], 0.40, 0.26)
    with p.at(mx, my, -8):
        mortar(p)
    if shown:
        with p.at(mx + 0.10, my + 0.62, 80):
            p.shell_pile(6, 0.34, 0.04)
        p.crate(mx - 0.38, my + 0.10, 0.36, 0.22, 0.18, turn=80, kind="ammo")

    # Stretcher point under a fly.
    with p.at(2.75, 3.42, -6):
        roof = [(-0.95, -0.55, 1.12), (0.95, -0.55, 1.12), (0.95, 0.65, 0.78), (-0.95, 0.65, 0.78)]
        p.sheet2(roof, "white", 0.5)
        p.sheet2([(0.95, 0.65, 0.0), (-0.95, 0.65, 0.0), (-0.95, 0.65, 0.78), (0.95, 0.65, 0.78)], "canvas", 0.4)
        for x in (-0.93, 0.93):
            p.tube((x, -0.53, LOW), (x, -0.53, 1.16), 0.025, "pole", 4 if fine else 3)
            p.guy((x, -0.55, 1.12), (x * 1.2, -1.0, 0))
        for x in (-0.55, 0.0, 0.55):
            if shown and x > -0.5:
                patient(p, x, -0.16, 3 * x, 0.14)
            else:
                p.stretcher(x, -0.16, 3 * x, 0.14)
        if shown:
            p.crate(1.06, 0.1, 0.34, 0.24, 0.24, turn=80, kind="kit")

    # Fuel drums at the left edge, and the trees cut to make the clearing.
    for k, (x, y) in enumerate(((-4.35, 0.75), (-4.72, 0.72), (-5.08, 0.78), (-4.52, 1.08), (-4.90, 1.10), (-4.70, 1.44))):
        p.drum_can(x, y, turn=50 * k)
    if shown:
        lying(p, -4.25, 1.52, 65)
    with p.at(-4.25, 2.25, 98):
        tree(p, 1.75, 0.17, 0.8, 2)
    with p.at(-4.98, 1.9, 82):
        tree(p, 1.9, 0.14, 0.7, 4)
    with p.at(-3.0, -3.75, -58):
        tree(p, 1.75, 0.17, 0.85, 1)
    with p.at(1.62, -4.62, -103, -0.06):
        with tilted(p, 0, 9):
            helicopter(p)
    for x, y in ((-2.55, -3.45), (3.18, -3.80), (-4.55, 4.20), (-3.25, 0.45)):
        if shown or x < -4:
            stump(p, x, y, 0.16, 0.22 if x != -3.25 else 0.11)

    for x, y, r in ((-0.75, -3.62, 0.64), (-0.95, -5.05, 0.50)):
        crater(p, x, y, r)

    # Tracks of the vehicles, to the front on both sides.
    for x in (-0.44, 0.44):
        ruts(p, p.curve([(4.72 + x, 4.0), (4.74 + x, 1.2), (4.50 + x, -1.5), (4.45 + x, -3.6), (4.25 + x, -5.5)], 0.8))
        ruts(p, p.curve([(-4.60 + x, 0.25), (-4.62 + x, -1.8), (-4.50 + x, -3.6), (-4.20 + x, -5.5)], 0.8))

    if shown:
        p.jerry(-5.25, 1.42, 20)
        p.jerry(-5.22, 1.58, 26)
        p.ammo(-1.05, -2.14, 20, 0, True, 0.65)
        for x, y in ((-3.3, -2.4), (-2.3, -4.9), (0.3, -5.4), (1.2, -3.5), (3.4, -2.2), (3.75, 0.95), (0.95, 3.6), (-4.0, 4.3), (-5.3, 3.6), (3.6, -5.4), (-3.4, -5.3), (0.4, -2.7), (3.6, 2.6), (-5.3, 0.4))[::1 if fine else 2]:
            p.tuft(x, y, 0.30)
    return p.done()
