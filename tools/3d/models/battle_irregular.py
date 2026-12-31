"""The model battle_irregular, the ground guerrillas of 1946 to 2046 fight on, built by tools/3d/field.py.

A cratered track runs from the enemy through the position. A felled tree blocks it, a blown-up jeep lies before the
block, boulders and logs are the cover on both sides, a dugout under brush and a lean-to stand at the rear."""
from field import *
from models.barricade_irregular import crown, dugout, leaves, lean_to, rock, trunk
from models.barricade_mechanized import clods, disc, ruts, tilted


def crater(p, x, y, r, high=0.15, seed=0.0):
    """Shell hole: a ragged low rim round burnt earth. Nothing can be dug, so the rim makes the hollow."""
    n = (11, 8, 5)[p.level]
    rows = ((1.55, -0.03), (1.0, high), (0.40, 0.014)) if p.level < 2 else ((1.45, -0.03), (0.9, high), (0.36, 0.014))
    ring = []
    for f, z in rows:
        ring.append([])
        for k in range(n):
            a = 2 * math.pi * k / n
            w = r * f * (1 + 0.10 * math.sin(3 * a + seed) + 0.07 * math.sin(5 * a + 2 * seed))
            ring[-1].append((x + w * math.cos(a), y + w * math.sin(a), z * (1 + 0.3 * math.sin(2 * a + seed)) if z == high else z))
    uv, rep = p.sheet.uv, p.fit("earth", 2 * math.pi * r, 0.5)
    for j, (strip, t0, t1) in enumerate((("earth", 0.9, 0.3), ("mud", 0.1, 0.8))):
        for k in range(n):
            m, a, b = (k + 1) % n, rep * k / n, rep * (k + 1) / n
            p.face([ring[j][k], ring[j][m], ring[j + 1][m], ring[j + 1][k]], [uv(strip, a, t0), uv(strip, b, t0), uv(strip, b, t1), uv(strip, a, t1)])
    p.face(ring[2], [uv("dark", 0.02 * (q[0] - x) / r, 0.5 + 0.3 * (q[1] - y) / r) for q in ring[2]])


def burnt_jeep(p):
    """Jeep after the mine: 2.0 x 0.95, nose to -y, bonnet up, no glass, one wheel gone."""
    shown = p.level < 2
    p.box(-0.40, -0.30, 0.40, 0.96, 0.22, 0.34, "dark", top="steel", below=shown)
    for s in (-1, 1):  # tub sides, cut down at the doors
        for y0, y1, z in ((-0.30, -0.08, 0.58), (-0.08, 0.36, 0.42), (0.36, 0.96, 0.58)):
            q = [(s * 0.40, y0, 0.24), (s * 0.40, y1, 0.24), (s * 0.40, y1, z), (s * 0.40, y0, z)]
            p.sheet2(q if s > 0 else [q[1], q[0], q[3], q[2]], "olive", 0.2, back="steel")
    p.sheet2([(0.40, 0.96, 0.24), (-0.40, 0.96, 0.24), (-0.40, 0.96, 0.58), (0.40, 0.96, 0.54)], "olive", 0.3, back="dark")
    p.sheet2([(-0.40, -0.30, 0.24), (0.40, -0.30, 0.24), (0.40, -0.30, 0.60), (-0.40, -0.30, 0.60)], "olive", 0.3, back="steel")
    p.box(-0.32, -0.96, 0.32, -0.30, 0.22, 0.46, "olive", top="steel", below=shown)
    p.sheet2([(-0.32, -0.34, 0.50), (0.32, -0.34, 0.50), (0.34, -0.54, 1.00), (-0.30, -0.54, 1.00)], "olive", 0.3, back="steel")  # bonnet blown up
    if not shown:
        return
    p.pic([(-0.32, -0.965, 0.24), (0.32, -0.965, 0.24), (0.32, -0.965, 0.50), (-0.32, -0.965, 0.50)], "grille")
    p.box(-0.17, -0.82, 0.17, -0.40, 0.44, 0.56, "steel", top="steel")  # engine
    for s in (-1, 1):
        a, b = sorted((s * 0.30, s * 0.47))
        p.box(a, -0.98, b, -0.34, 0.43, 0.46, "olive", top="steel", below=True)
        for y in (-0.66, 0.62):
            if (s, y) != (1, -0.66):
                p.wheel(s * 0.40, y, 0.20, 0.20, 0.13)
    frame = [(-0.38, -0.26, 0.58), (-0.36, -0.10, 0.88), (0.36, -0.02, 0.84), (0.38, -0.26, 0.58)]
    for a, b in zip(frame, frame[1:]):  # windscreen frame without its glass
        p.tube(a, b, 0.018, "dark", 4 if p.level == 0 else 3)
    for x in (-0.18, 0.18):  # springs of the seats
        p.cube(x - 0.13, 0.04, x + 0.13, 0.28, 0.34, 0.44, "dark")
        p.sheet2([(x - 0.13, 0.30, 0.34), (x + 0.13, 0.30, 0.34), (x + 0.13, 0.36, 0.74), (x - 0.13, 0.36, 0.74)], "steel", 0.1, back="dark")


def cover(p, a, b, r=0.15, double=True):
    """Two trunks, one on the other, held by stakes: 0.5 high, the enemy on the right of the walk from a to b."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    side = np.array((d[1], -d[0]))
    trunk(p, [(*a, r - 0.02), (*b, r - 0.01)], (r, r * 0.9))
    if double:
        trunk(p, [(*(a + d * 0.12 - side * 0.03), r * 2.8), (*(b - d * 0.06 + side * 0.02), r * 2.7)], (r * 0.8, r * 0.9))
    if p.level < 2:
        for f in (0.16, 0.84):
            s = a + (b - a) * f - side * r * 1.25
            trunk(p, [(*s, LOW), (*s, r * 3.6 + 0.08 * f)], (0.032, 0.028), (False, True), (5, 4)[p.level])


def build(sheet, level):
    p = Part(sheet, level)
    fine, shown = level == 0, level < 2

    # The track, from the enemy past the jeep and the road block to the rear, and where the vehicles drove.
    road = [(1.4, -5.85), (0.95, -4.9), (0.45, -3.7), (0.40, -2.4), (0.30, -1.0), (0.05, 0.6), (-0.05, 2.2), (0.35, 3.4), (0.55, 4.5)]
    for s in (-0.36, 0.36):
        ruts(p, p.curve([(x + s, y) for x, y in road], 0.7))
    if shown:
        p.sweep(p.curve(road, 1.0), [(0.12, 0.010), (-0.12, 0.010)], [("earth", 0.2, 0.5)])
    for path in ([(4.60, 4.4), (4.55, 2.6), (4.60, 0.6), (4.35, -1.4), (4.35, -3.4), (3.95, -5.3)], [(-4.55, 0.5), (-4.35, -0.9), (-4.3, -2.4), (-3.95, -3.9), (-3.45, -5.3)]):
        for s in (-0.58, 0.58):
            ruts(p, p.curve([(x + s, y) for x, y in path], 0.8))
    for i, (x, y, r, h) in enumerate(((-0.55, -5.0, 0.52, 0.17), (2.45, -4.75, 0.60, 0.18), (-2.35, -5.25, 0.42, 0.14), (1.05, -2.75, 0.36, 0.10), (-2.75, -3.75, 0.34, 0.12), (3.05, -3.0, 0.26, 0.10), (2.9, 0.35, 0.36, 0.10), (-1.05, 3.75, 0.34, 0.11))[: 8 if shown else 5]):
        crater(p, x, y, r, h, 1.7 * i)

    # Road block: the tree cut at its stump and dropped across the track, its crown on the far side.
    trunk(p, [(-2.05, -4.15, LOW), (-2.05, -4.15, 0.10), (-2.03, -4.14, 0.50)] if shown else [(-2.05, -4.15, LOW), (-2.03, -4.14, 0.50)], (0.36, 0.26, 0.23) if shown else (0.30, 0.23), (False, True))
    trunk(p, [(-1.72, -3.98, 0.32), (-0.2, -3.72, 0.24), (1.9, -3.52, 0.26)] if shown else [(-1.72, -3.98, 0.32), (1.9, -3.52, 0.26)], (0.24, 0.21, 0.13) if shown else (0.24, 0.13))
    for x, y, x1, y1, z1 in ((-0.6, -3.79, -0.85, -4.25, 0.72), (0.35, -3.67, 0.62, -3.95, 0.98), (0.9, -3.61, 1.05, -3.10, 0.80), (1.3, -3.58, 1.45, -4.05, 0.88))[: (4, 4, 2)[level]]:
        trunk(p, [(x, y, 0.28), (x1, y1, z1)], (0.06, 0.025), (False, True), (5, 4, 3)[level])
    with p.at(2.05, -3.5, 82, 0.04):
        crown(p, 0, 0, 0, 1.25, 2)
    for x, y, size, turn, k in ((1.65, -3.45, 1.0, 20, 5), (2.55, -3.35, 1.05, -25, 1), (2.3, -3.85, 0.9, 70, 3))[: 3 if shown else 2]:
        leaves(p, x, y, 0.0, size, turn, 0.75, k)

    # The jeep that found the mine, thrown half round across the track.
    with p.at(0.95, -4.85, 62, 0.05):
        with tilted(p, 7, -9):
            burnt_jeep(p)
    if shown:
        disc(p, 1.75, -5.45, 0, 0.20, 0.12)
        with p.at(0.15, -5.55, 25, 0.02):
            p.sheet2([(-0.24, -0.18, 0), (0.24, -0.18, 0.06), (0.24, 0.18, 0.09), (-0.24, 0.18, 0.01)], "olive", 0.15, back="dark")

    # Earth thrown up before each group ties its stones and logs together.
    for path, high in (([(-3.0, -2.62), (-2.2, -2.98), (-1.35, -3.02), (-0.75, -2.90)], 0.26), ([(-1.55, -1.28), (-0.9, -1.36), (-0.15, -1.28)], 0.22),
                       ([(1.05, -2.40), (1.7, -2.58), (2.5, -2.32), (3.2, -1.98)], 0.26), ([(-3.1, -0.28), (-2.2, -0.42)], 0.20), ([(2.42, 1.40), (3.45, 1.44)], 0.20)):
        p.parapet(p.curve(path, 0.5), high, 0.72)

    # Left group: boulders with logs between them.
    for x, y, rx, ry, h, turn in ((-2.80, -2.42, 0.42, 0.34, 0.62, 10), (-1.02, -2.72, 0.36, 0.28, 0.50, 60), (-2.98, -1.62, 0.24, 0.26, 0.40, 0), (-2.42, -2.95, 0.28, 0.20, 0.34, 30))[: 4 if shown else 2]:
        rock(p, x, y, rx, ry, h, turn)
    cover(p, (-2.45, -2.66), (-1.28, -2.74))
    # The man in the middle, and the one on the left behind them.
    cover(p, (-1.15, -1.02), (-0.18, -1.06), 0.14)
    rock(p, -1.32, -1.12, 0.26, 0.22, 0.46, 20)
    for x, y, rx, ry, h, turn in ((-2.74, -0.32, 0.42, 0.24, 0.52, 8), (-3.08, -0.12, 0.20, 0.24, 0.36, 0))[: 2 if shown else 1]:
        rock(p, x, y, rx, ry, h, turn)

    # Right group, mirrored in weight but not in shape.
    for x, y, rx, ry, h, turn in ((1.42, -2.26, 0.40, 0.28, 0.54, -15), (2.45, -2.02, 0.32, 0.30, 0.66, 35), (0.92, -1.42, 0.25, 0.17, 0.38, 5), (2.02, -2.62, 0.24, 0.20, 0.30, 0))[: 4 if shown else 2]:
        rock(p, x, y, rx, ry, h, turn)
    cover(p, (2.55, -1.78), (3.34, -1.66), 0.14)
    if shown:
        cover(p, (1.68, -2.30), (2.30, -2.22), 0.12)
    cover(p, (2.48, 1.66), (3.40, 1.70), 0.14)
    rock(p, 2.72, 1.30, 0.26, 0.22, 0.34, 40)

    # Rear: the dugout under its brush at the left, the lean-to with the ammunition at the right.
    with p.at(-4.15, 1.75, 14):
        dugout(p)
    for x, y, z, size, turn, k in ((-4.55, 1.25, 0.42, 0.95, 20, 0), (-4.35, 2.15, 0.45, 1.0, -30, 3), (-3.55, 1.45, 0.62, 0.85, 10, 5), (-4.85, 1.75, 0.25, 0.9, 80, 2), (-3.45, 2.25, 0.60, 0.8, -15, 6))[: (5, 4, 2)[level]]:
        leaves(p, x, y, z, size, turn, 0.55, k)
    for x, y, rx, ry, h in ((-4.75, 3.05, 0.50, 0.42, 0.62), (-4.10, 3.45, 0.36, 0.32, 0.42), (-5.05, 0.75, 0.28, 0.30, 0.40))[: 3 if shown else 1]:
        rock(p, x, y, rx, ry, h)
    with p.at(2.05, 3.62, -6):
        lean_to(p)
        p.crate(-0.42, 0.12, 0.54, 0.32, 0.26, turn=6)
        if shown:
            p.crate(0.42, 0.10, 0.54, 0.32, 0.26, turn=-5)
            p.crate(-0.40, 0.12, 0.48, 0.28, 0.20, 0.26, -6, "ammo")
    # Two trees a shell broke: the only tall things, both at the edge.
    for x, y, h, lean in ((-2.95, 3.75, 1.95, 0.28), (3.15, 4.15, 1.55, -0.12)):
        trunk(p, [(x, y, LOW), (x, y, 0.22), (x + lean, y, h)] if shown else [(x, y, LOW), (x + lean, y, h)], (0.26, 0.17, 0.11) if shown else (0.20, 0.11), (False, True))
        for i in range((4, 3, 0)[level]):
            a = 1.7 * i
            trunk(p, [(x + lean + 0.06 * math.cos(a), y + 0.06 * math.sin(a), h - 0.08), (x + lean + 0.09 * math.cos(a), y + 0.09 * math.sin(a), h + 0.16 + 0.08 * (i % 2))], (0.045, 0), (False, False), 3)
        for f, dx, dy, dz in ((0.55, 0.50, -0.22, 0.35), (0.72, -0.44, 0.12, 0.40), (0.84, 0.18, 0.36, 0.30))[: (3, 3, 1)[level]]:
            trunk(p, [(x + lean * f, y, h * f), (x + lean * f + dx, y + dy, h * f + dz)], (0.05, 0.015), (False, False), (4, 3, 3)[level])

    if shown:  # what lies at hand
        p.ammo(-2.62, -1.22, 20, 0, True)
        p.ammo(-1.52, -0.86, -10)
        p.ammo(2.32, -1.46, 12, 0, True)
        p.ammo(3.40, 2.16, 84, 0, True)
        p.ammo(-0.72, -3.36, 15, 0, True)
        p.jerry(-2.62, 1.30, 20)
        p.jerry(3.15, 3.32, 70)
        p.drum_can(3.28, 3.62)
    if fine:
        clods(p, ((-1.35, -4.75, 0.10), (0.05, -4.35, 0.09), (1.85, -4.15, 0.10), (3.2, -5.2, 0.12), (-1.6, -5.6, 0.09), (0.55, -5.75, 0.08), (2.7, -2.75, 0.09), (-3.0, -4.9, 0.11)))
        for x, y, size in ((-3.1, -2.85, 0.14), (-0.62, -2.40, 0.11), (2.95, -2.15, 0.12), (1.15, -1.95, 0.10), (-3.1, 0.75, 0.13), (-0.9, 4.2, 0.15), (3.3, 0.9, 0.11)):
            rock(p, x, y, size, size * 0.8, size * 1.1, 70 * x)

    # Brush: thick beside the groups, open where the vehicles stand.
    bushes = ((-3.05, -2.75, 0.62), (2.85, -2.35, 0.62), (-4.95, 2.45, 0.80), (-3.55, 3.55, 0.75), (-1.62, -4.35, 0.60), (3.35, 4.0, 0.70), (0.95, 4.05, 0.65), (-1.55, -1.32, 0.48),
              (-2.98, -0.42, 0.50), (2.52, 1.35, 0.44), (-0.78, -3.02, 0.42), (3.0, -4.2, 0.60), (-1.75, 4.05, 0.65), (-5.05, 1.2, 0.60), (-3.2, -4.4, 0.52), (1.02, -2.42, 0.42))
    for i, (x, y, size) in enumerate(bushes[: (16, 13, 6)[level]]):
        leaves(p, x, y, -0.02, size, 25 * math.sin(4 * i), k=i)
    for x, y in ((-5.2, 0.15), (-2.9, -5.6), (-0.9, -5.8), (2.9, -5.7), (3.25, -0.5), (-1.7, -3.4), (-0.4, -1.7), (2.3, 2.75), (-2.5, 3.3), (5.3, 3.8), (-1.36, -1.92), (1.6, -4.3), (0.9, 2.9), (-5.2, -4.1), (5.3, -4.6), (-3.4, 4.2))[:: 1 if fine else 2]:
        p.tuft(x, y, 0.27)
    return p.done()
