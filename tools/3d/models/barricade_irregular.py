"""The model barricade_irregular, a guerrilla position of 1946 to 2000, built by tools/3d/field.py.

Nothing here came from a depot but the ammunition: a breastwork of felled trunks between boulders, a splintered tree at
the right end and an uprooted one at the left, tree crowns and stakes instead of wire, a dugout, a lean-to of branches."""
from field import *


def trunk(p, points, radii, ends=(True, True), sides=None):
    """Round timber through points with a radius at each; radius 0 ends in a tip. ends: which cuts show their rings."""
    n = sides or (10, 6, 4)[p.level]
    points = [np.array(q, float) for q in points]
    along = points[-1] - points[0]
    along /= np.linalg.norm(along)
    u = np.cross(along, (0, 0, 1.0) if abs(along[2]) < 0.9 else (0, 1.0, 0))
    u /= np.linalg.norm(u)
    up = np.cross(u, along)
    angles = [2 * math.pi * (k + 0.5) / n for k in range(n)]
    rings = [[q + r * (math.sin(a) * u + math.cos(a) * up) for a in angles] for q, r in zip(points, radii)]
    # Both flanks use the uppermost log of the strip, light above and dark below, so the bark is not drawn as three poles.
    row = [(0.28 + 0.62 * (1 - math.cos(a)) / 2) / 3 for a in angles]
    s, uv = 0.13 * float(points[0][0] + points[0][1]) % 1, p.sheet.uv
    for i in range(len(points) - 1):
        e = s + p.fit("logs", np.linalg.norm(points[i + 1] - points[i]), 1.1)  # drawn out, or the bark turns into rings
        for k in range(n):
            j = (k + 1) % n
            spots = [(rings[i][k], (s, row[k])), (rings[i][j], (s, row[j])), (rings[i + 1][j], (e, row[j])), (rings[i + 1][k], (e, row[k]))]
            if radii[i + 1] == 0:
                spots.pop()
            p.face([q for q, _ in spots], [uv("logs", *t) for _, t in spots])
        s = e
    cell = int(abs(points[0][0] * 7 + points[0][1] * 13)) % 32
    spot = [uv("logend", (cell + 0.5 + 0.46 * math.sin(a)) / 32, 0.5 - 0.46 * math.cos(a)) for a in angles]
    if ends[0] and radii[0]:
        p.face(rings[0][::-1], spot[::-1])
    if ends[1] and radii[-1]:
        p.face(rings[-1], spot)


def rock(p, x, y, rx, ry, high, turn=0.0, strip="concrete", seed=0.0):
    """Boulder, or a mound of earth. The outline is a formula, so that every level keeps the same shape."""
    n, stone = (11, 7, 5)[p.level], strip == "concrete"
    profile = (((1.0, LOW), (1.05, 0.26 * high), (0.90, 0.62 * high), (0.72, 0.84 * high), (0.40, 0.98 * high)),
               ((1.0, LOW), (0.94, 0.52 * high), (0.44, 0.97 * high)), ((1.0, LOW), (0.52, 0.94 * high)))[p.level]
    seed += 3.1 * x + 1.7 * y
    rings = []
    for f, z in profile:
        ring = []
        for k in range(n):
            a = 2 * math.pi * k / n
            w = f * (1 + 0.13 * math.sin(2 * a + seed) + 0.09 * math.sin(3 * a + 2.3 * seed))
            if stone:  # flats and edges, the upper part pushed over to one side
                w *= 1 + 0.12 * math.copysign(1, math.sin(4 * a + 1.7 * seed)) * min(f, 0.9)
            push = 0.24 * max(z, 0) / high if stone else 0
            ring.append((rx * (w * math.cos(a) + push * math.cos(seed)), ry * (w * math.sin(a) + push * math.sin(seed)), z * (1 + (0.24 if stone else 0.14) * math.sin(a + seed)) if z > 0 else z))
        rings.append(ring)
    around, uv = 0.16 * (rx + ry) / max(high, 0.2) * 0.7, p.sheet.uv
    with p.at(x, y, turn):
        for j in range(len(rings) - 1):
            t0, t1 = 1 - j / len(rings), 1 - (j + 1) / len(rings)
            for k in range(n):
                m = (k + 1) % n
                p.face([rings[j][k], rings[j][m], rings[j + 1][m], rings[j + 1][k]],
                       [uv(strip, seed + around * k / n, t0), uv(strip, seed + around * (k + 1) / n, t0), uv(strip, seed + around * (k + 1) / n, t1), uv(strip, seed + around * k / n, t1)])
        p.face(rings[-1], [uv(strip, seed + 0.05 * q[0] / rx, 0.35 + 0.3 * q[1] / ry) for q in rings[-1]])


def leaves(p, x, y, z, size, turn, high=None, k=0, crossed=True):
    """Leafy branches: one or two upright cut-out cards. Unlike tuft() they stay at level 2, because they carry the outline."""
    for a in (turn, turn + 80)[: 2 if crossed and p.level == 0 else 1]:
        c, s = size / 2 * math.cos(math.radians(a)), size / 2 * math.sin(math.radians(a))
        h = high or size * 0.9
        p.card([(x - c, y - s, z), (x + c, y + s, z), (x + c, y + s, z + h), (x - c, y - s, z + h)], "brush", 2 / 8, k / 8)


def crown(p, x, y, turn, long=1.2, k=0):
    """Top of a felled tree, its boughs towards -y before the turn: what the woods offer instead of wire."""
    with p.at(x, y, turn):
        trunk(p, [(0, 0.35 * long, 0.10), (0, -0.25 * long, 0.20), (0.05, -0.75 * long, 0.30)], (0.075, 0.055, 0), (True, False), (6, 4, 3)[p.level])
        boughs = [(0.22, 0.52, -0.42, 0.42), (0.10, -0.50, -0.45, 0.50), (-0.08, 0.40, -0.72, 0.62), (-0.16, -0.36, -0.78, 0.34), (-0.05, 0.05, -0.55, 0.74), (0.18, -0.30, -0.10, 0.58)]
        for y0, x1, y1, z1 in boughs[: (6, 4, 2)[p.level]]:
            trunk(p, [(0, y0 * long, 0.15), (x1 * long, y1 * long, z1 * long)], (0.034, 0), (False, False), 3)
            for f, s in ((0.45, 0.16), (0.65, -0.13)) if p.level == 0 else ():  # twigs
                x, y, z = x1 * long * f, (y0 + (y1 - y0) * f) * long, 0.15 + (z1 * long - 0.15) * f
                trunk(p, [(x, y, z), (x + s, y - 0.12, z + 0.14)], (0.016, 0), (False, False), 3)
        leaves(p, 0.0, -0.42 * long, 0.02, 0.95 * long, 6, 0.62 * long, k)
        if p.level < 2:
            leaves(p, 0.05, -0.12 * long, 0.04, 0.72 * long, 78, 0.50 * long, k + 3, False)


def stakes(p, x0, x1, y, count):
    """Sharpened poles leaning at the enemy."""
    for i in range(count):
        x = x0 + (x1 - x0) * i / max(count - 1, 1)
        w = math.sin(5 * i + x0)
        trunk(p, [(x, y + 0.16, LOW), (x + 0.05 * w, y - 0.22, 0.42 + 0.06 * w), (x + 0.06 * w, y - 0.32, 0.56 + 0.06 * w)] if p.level < 2 else [(x, y + 0.16, LOW), (x + 0.06 * w, y - 0.32, 0.56 + 0.06 * w)],
              (0.036, 0.034, 0) if p.level < 2 else (0.045, 0), (False, False), (5, 4, 3)[p.level])


def mine(p, x, y, z=0.0):
    """Round anti-tank mine with its pressure plate."""
    n = (12, 8, 5)[p.level]
    p.drum(x, y, z, z + 0.075, 0.15, "olive", cap="olive", sides=n)
    if p.level == 0:
        p.drum(x, y, z + 0.075, z + 0.10, 0.075, "steel", cap="steel", sides=8)


def dugout(p):
    """Turfed mound, its log porch towards +x."""
    shown = p.level < 2
    rock(p, -0.22, 0, 0.86, 0.86, 0.74, strip="earth", seed=1.68)  # ends short of the doorway
    wide, high, out, back = 0.36, 0.54, 1.22, 0.42
    for s in (-1, 1):
        for z in (0.07, 0.21, 0.35, 0.49) if shown else ():
            trunk(p, [(back, s * wide, z), (out - 0.05 * (z > 0.3), s * wide, z)], (0.075, 0.075), (False, True), (6, 4, 4)[p.level])
        if not shown:
            p.box(back, s * wide - 0.07, out, s * wide + 0.07, LOW, high, "logs")
    for i in range(6 if shown else 0):
        y = -0.42 + 0.168 * i
        trunk(p, [(back - 0.1, y, high + 0.10), (out + 0.10 + 0.05 * math.sin(4 * i), y, high + 0.08)], (0.085, 0.085), (False, True), (7, 5, 4)[p.level])
    if not shown:
        p.box(back, -0.50, out + 0.1, 0.50, high, high + 0.17, "logs", top="logs")
    p.quad([(0.92, -wide, LOW), (0.92, wide, LOW), (0.92, wide, high + 0.04), (0.92, -wide, high + 0.04)], "dark", 0.2)
    p.floor([(0.8, -0.3), (1.75, -0.36), (1.85, 0.34), (0.8, 0.3)])
    if shown:
        p.sheet2([(1.06, -0.02, 0.04), (1.10, 0.30, 0.04), (1.10, 0.30, high), (1.06, -0.02, high)], "tarp", 0.12)  # blanket for a door
        rock(p, 0.42, 0.0, 0.34, 0.50, 0.88, strip="earth", seed=2.0)  # turf over the porch
        p.tube((-0.45, 0.25, 0.4), (-0.45, 0.25, 1.05), 0.045, "steel", (6, 4, 3)[p.level], "dark")
    for x, y, z, size, k in ((-0.55, -0.35, 0.50, 0.55, 1), (0.30, -0.42, 0.55, 0.50, 4), (0.05, 0.35, 0.60, 0.60, 6), (-0.85, 0.30, 0.25, 0.5, 2))[: 4 if shown else 2]:
        leaves(p, x, y, z, size, 40 * k, k=k)


def lean_to(p):
    """Branches on a frame of poles, down to the ground on the enemy's side."""
    shown = p.level < 2
    x0, x1, front, back, top = -0.90, 0.90, -0.62, 0.42, 1.14
    tiers = 3 if shown else 1
    for i in range(tiers):  # laid like thatch, each tier over the one below; its foot stands off a little
        (ya, za), (yb, zb) = [(front + (back - front) * f, top * f) for f in (i / tiers, (i + 1) / tiers)]
        off = 0.05 if i else 0
        p.sheet2([(x0 - 0.04 * i, ya - off, za - 0.03), (x1 + 0.03 * i, ya - off, za - 0.03), (x1, yb, zb), (x0, yb, zb)], "leaf", 0.13 if shown else 0.05, 0.21 * i, back="leaf")
    for x in (x0 + 0.04, x1 - 0.04):
        trunk(p, [(x, back, LOW), (x * 0.99, back + 0.02, top + 0.16)], (0.042, 0.032), (False, True), (6, 4, 3)[p.level])
    if not shown:
        leaves(p, 0, -0.10, 0.50, 1.3, 0, 0.45, 2)
        return
    trunk(p, [(x0 - 0.18, back, top + 0.02), (x1 + 0.20, back, top + 0.05)], (0.04, 0.032), sides=(6, 4)[p.level])
    slope = lambda f: (front + (back - front) * f, top * f)
    for i in range(6 if p.level == 0 else 4):  # poles over the leaves, their tips above the ridge
        x = x0 + 0.12 + (x1 - x0 - 0.24) * i / (5 if p.level == 0 else 3)
        (ya, za), (yb, zb) = slope(-0.05), slope(1.16 + 0.10 * math.sin(3 * i))
        trunk(p, [(x, ya - 0.03, za + 0.02), (x + 0.07 * math.sin(2 * i), yb - 0.03, zb + 0.03)], (0.028, 0.016), (False, True), (5, 3)[p.level])
    for i in range(8 if p.level == 0 else 5):  # leafy ends hanging loose
        f, x = 0.12 + 0.62 * (i % 3) / 2, x0 + 0.2 + 1.4 * i / (7 if p.level == 0 else 4)
        y, z = slope(f)
        leaves(p, x, y - 0.04, z - 0.03, 0.62, 12 * math.sin(3 * i), 0.44, i, False)


def build(sheet, level):
    p = Part(sheet, level)
    fine, shown = level == 0, level < 2

    # Breastwork: three stacks of trunks, two below and one in the saddle, their ends past each other.
    for a, b, r, turn in (((-1.80, 0.02), (-0.05, -0.36), 0.145, 0), ((-0.28, -0.24), (1.42, -0.33), 0.150, 1), ((1.18, -0.30), (2.92, 0.06), 0.140, 0)):
        a, b = np.array(a), np.array(b)
        d = (b - a) / np.linalg.norm(b - a)
        side = np.array((d[1], -d[0])) * r * 1.02
        for o, z, slip, k in ((1, r - 0.02, 0.10, 0.96), (-1, r - 0.02, -0.06, 1.0), (0, r * 2.66, 0.02, 0.92)):
            thick = (r * k, r * k * 0.84) if turn else (r * k * 0.84, r * k)
            q0, q1 = a + side * o + d * slip, b + side * o + d * slip * 0.5
            trunk(p, [(*q0, z), (*q1, z + 0.02)], thick)
            if shown and o == 0:
                for f, lean in ((0.22, 1), (0.63, -1)):  # stubs of lopped boughs
                    s = q0 + (q1 - q0) * f
                    trunk(p, [(*s, z + 0.05), (*(s + side * 1.1 + d * 0.10 * lean), z + 0.26)], (0.045, 0.032), (False, True), (5, 4)[level])
        if shown:
            for f in (0.12, 0.88):  # stakes hold the stack on our side
                s = a + (b - a) * f - side * 2.15
                trunk(p, [(*s, LOW), (*s, 0.58 + 0.1 * f)], (0.034, 0.030), (False, True), (5, 4)[level])
    # Earth and stones against its face.
    p.parapet(p.curve([(-1.5, -0.42), (-0.5, -0.70), (0.6, -0.78), (1.6, -0.70), (2.6, -0.36)], 0.6), 0.25, 0.70)
    for x, y, rx, ry, h, turn in ((0.45, -0.84, 0.30, 0.22, 0.38, 10), (1.95, -0.72, 0.34, 0.24, 0.42, -20), (-0.85, -0.78, 0.26, 0.20, 0.33, 40))[: 3 if shown else 2]:
        rock(p, x, y, rx, ry, h, turn)

    if fine:  # cut branches thrown over the earth, and stones that rolled off
        for i in range(9):
            x = -1.35 + 0.46 * i
            leaves(p, x, -0.50 - 0.18 * math.sin(math.pi * i / 8) - 0.05 * (i % 2), 0.12, 0.42, 14 * math.sin(3 * i), 0.36, i, False)
        for x, y, size in ((-1.75, -0.95, 0.13), (-2.55, -0.62, 0.12), (1.25, -1.05, 0.12), (-3.55, 0.85, 0.15), (2.85, -0.95, 0.11)):
            rock(p, x, y, size, size * 0.8, size * 1.1, 70 * x)

    # Left flank: an outcrop, and the tree the storm put there with its plate of roots.
    for x, y, rx, ry, h, turn in ((-2.30, 0.18, 0.54, 0.42, 0.74, 20), (-2.92, 0.62, 0.44, 0.50, 0.62, -10), (-1.98, -0.42, 0.34, 0.28, 0.46, 50), (-2.72, -0.18, 0.30, 0.28, 0.50, 0), (-3.20, 1.18, 0.28, 0.24, 0.30, 30))[: 5 if shown else 3]:
        rock(p, x, y, rx, ry, h, turn)
    foot, tip = np.array((-3.62, -0.72, 0.42)), np.array((-1.35, -1.52, 0.20))
    trunk(p, [foot, (-2.5, -1.13, 0.27), tip] if shown else [foot, tip], (0.20, 0.16, 0.11) if shown else (0.20, 0.11), (False, True))
    along = (tip - foot) * (1, 1, 0) / np.linalg.norm((tip - foot)[:2])
    side, n = np.array((along[1], -along[0], 0)), (11, 8, 5)[level]
    plate = [foot + (side * math.cos(a) + np.array((0, 0, 1)) * math.sin(a)) * 0.56 * (1 + 0.16 * math.sin(3 * a + 1)) for a in (2 * math.pi * i / n for i in range(n))]
    middle = foot + (0, 0, 0.04)
    for q0, q1 in zip(plate, plate[1:] + plate[:1]):  # a flat double cone of earth
        for hub, pair in ((middle + along * 0.34, (q1, q0)), (middle - along * 0.20, (q0, q1))):
            p.face([hub, *pair], [p.sheet.uv("earth", 0.5 + 0.06 * float((q - middle) @ side), 0.5 - 0.8 * float(q[2] - middle[2])) for q in (hub, *pair)])
    for i in range((10, 6, 3)[level]):
        a = 2 * math.pi * i / (10, 6, 3)[level] + 0.5
        d = side * math.cos(a) + np.array((0, 0, 1)) * math.sin(a)
        if foot[2] + 0.8 * d[2] > -0.1:
            trunk(p, [foot - along * 0.05 + d * 0.15, foot - along * 0.16 + d * 0.55, foot - along * (0.10 + 0.2 * (i % 2)) + d * 0.88], (0.06, 0.035, 0), (False, False), (4, 3, 3)[level])
    crown(p, -1.15, -1.72, 62, 1.15, 1)

    # Right end: a tree broken by a shell, its top still hanging on the stump.
    trunk(p, [(3.38, -0.32, LOW), (3.36, -0.32, 0.25), (3.40, -0.30, 1.22)] if shown else [(3.38, -0.32, LOW), (3.40, -0.30, 1.22)], (0.27, 0.19, 0.155) if shown else (0.23, 0.155), (False, True))
    for i in range((6, 4, 1)[level]):  # splinters
        a = 1.1 * i
        x, y = 3.40 + 0.10 * math.cos(a), -0.30 + 0.10 * math.sin(a)
        trunk(p, [(x, y, 1.12), (x + 0.03 * math.cos(a), y + 0.03 * math.sin(a), 1.44 + 0.16 * math.sin(2.6 * i))], (0.055, 0), (False, False), 3)
    trunk(p, [(3.44, -0.36, 1.18), (4.30, -0.86, 0.66), (5.15, -1.34, 0.18)] if shown else [(3.44, -0.36, 1.18), (5.15, -1.34, 0.18)], (0.145, 0.12, 0.075) if shown else (0.145, 0.075), (True, True))
    for f, x1, y1, z1 in ((0.45, 4.05, -1.25, 1.02), (0.62, 5.0, -0.55, 1.15), (0.72, 4.45, -1.75, 0.72), (0.85, 5.4, -1.0, 0.85))[: (4, 4, 2)[level]]:
        trunk(p, [(3.44 + 1.71 * f, -0.36 - 0.98 * f, 1.18 - f), (x1, y1, z1)], (0.05, 0), (False, False), (4, 3, 3)[level])
    for x, y, z, size, turn, k in ((4.75, -1.12, 0.05, 1.15, -30, 0), (5.0, -1.25, 0.05, 1.0, 55, 3), (4.35, -0.95, 0.25, 0.8, -25, 5))[: (3, 3, 1)[level]]:
        leaves(p, x, y, z, size, turn, k=k)

    # In front: tree crowns and stakes, and one poor fence of stolen wire on cut sticks.
    for x, y, turn, long, k in ((0.35, -1.80, -8, 1.10, 2), (1.75, -1.72, 14, 1.25, 4), (3.05, -1.70, -10, 1.15, 0)):
        crown(p, x, y, turn, long, k)
    stakes(p, 0.85, 1.25, -1.38, (4, 3, 2)[level])
    stakes(p, 2.25, 2.75, -1.36, (4, 3, 2)[level])
    stakes(p, -3.55, -2.35, -1.75, (8, 6, 4)[level])
    fence = [(-3.7, -2.35), (-2.7, -2.62), (-1.6, -2.55), (-0.55, -2.80)]
    p.fence(fence if shown else fence[::3], 0.46, "pole")

    # Rear: the dugout at the left, the lean-to with the ammunition at the right.
    with p.at(-3.05, 2.12, 12):
        dugout(p)
    with p.at(4.25, 1.15, -8):
        lean_to(p)
        p.crate(-0.42, 0.12, 0.54, 0.32, 0.26, turn=6)
        p.crate(0.42, 0.10, 0.54, 0.32, 0.26, turn=-5)
        if shown:
            p.crate(-0.40, 0.12, 0.48, 0.28, 0.20, 0.26, -6, "ammo")
            p.ammo(0.02, 0.22, 12, 0, True)
    # The mine roll: canvas laid out with mines on it, more of them stacked, the cable to fire them.
    with p.at(4.05, 2.05, -14):
        if shown:
            p.sheet2([(-0.62, -0.20, 0.012), (0.62, -0.20, 0.012), (0.62, 0.20, 0.012), (-0.62, 0.20, 0.012)], "tarp", 0.3)
            p.tube((0.66, -0.21, 0.07), (0.66, 0.21, 0.07), 0.075, "tarp", (8, 5)[level], "dark")
        for x in (-0.42, -0.06, 0.30)[: 3 if shown else 2]:
            mine(p, x, 0, 0.016)
        for i in range(3 if shown else 1):
            mine(p, 0.98 + 0.02 * (i % 2), 0.12, 0.078 * i)
    # Old crates and what the band lives on, beside the outcrop.
    p.crate(-1.76, 0.86, 0.58, 0.36, 0.30, turn=72)
    p.crate(-2.14, 1.00, 0.56, 0.36, 0.30, turn=98)
    if shown:
        p.crate(-1.94, 0.92, 0.52, 0.34, 0.26, 0.30, 80)
        p.crate(-1.62, 1.44, 0.44, 0.44, 0.06, turn=20, kind="crate_top")  # a lid thrown down
        p.ammo(-1.62, 0.42, 35, 0, True)
        p.ammo(0.62, 0.06, 6)
        p.ammo(1.18, 0.08, -12, 0, True)
        p.jerry(-1.98, 3.02, 25)
        p.jerry(-1.76, 3.08, -30)
        p.drum_can(3.15, 1.75)
    # A cold hearth with a pot, and a trunk to sit on.
    if shown:
        for i in range(7 if fine else 5):
            a = 2 * math.pi * i / (7 if fine else 5)
            with p.at(0.85 + 0.21 * math.cos(a), 1.80 + 0.21 * math.sin(a), 60 * i, 0, 0.5):
                p.box(-0.13, -0.10, 0.13, 0.10, 0, 0.18 + 0.05 * (i % 2), "concrete", top="concrete")
        p.floor([(0.68, 1.65), (1.02, 1.65), (1.02, 1.95), (0.68, 1.95)], "dark")
        for a in (0.4, 2.5, 4.6):
            p.tube((0.85 + 0.30 * math.cos(a), 1.80 + 0.30 * math.sin(a), 0), (0.85, 1.80, 0.62), 0.014, "pole", 3)
        p.drum(0.85, 1.80, 0.20, 0.36, 0.09, "steel", r1=0.10, cap="dark")
        trunk(p, [(0.38, 2.26, 0.10), (1.40, 2.38, 0.10)], (0.12, 0.11))
    # Growth left standing round it hides the rest.
    bushes = ((-3.95, 0.35, 0.62), (-1.45, -0.98, 0.52), (2.75, -0.62, 0.55), (5.2, 0.35, 0.66), (-3.6, 3.05, 0.6), (1.15, -1.02, 0.45), (5.15, 2.15, 0.55), (-0.25, -1.08, 0.42), (-2.55, 1.05, 0.55))
    for i, (x, y, size) in enumerate(bushes[: (9, 7, 4)[level]]):
        leaves(p, x, y, -0.02, size, 25 * math.sin(4 * i), k=i)
    for x, y in ((-4.1, -1.2), (-2.9, -2.1), (-0.3, -2.2), (1.1, -2.6), (2.4, -2.5), (3.9, -2.3), (4.3, -0.2), (3.0, 2.5), (1.75, 2.1), (-1.2, 2.5), (5.3, 1.4), (-0.6, 1.9))[:: 1 if fine else 2]:
        p.tuft(x, y, 0.26)
    return p.done()
