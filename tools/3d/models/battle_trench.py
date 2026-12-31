"""The ground of battle_trench, a prepared defence line of 1950 to 2000, built by tools/3d/field.py.

From the enemy back: dragon's teeth, wire and a fenced minefield; a concrete pillbox that juts out of a revetted
trench; the gun places, left open; an earth-covered iron shelter in the middle and a net over the stores at the right."""
from field import *
from models.barricade_mechanized import clods, disc, ruts

# The two sides of the main trench, drawn apart because the soldiers' places make it bulge and the left gun has no bank behind it.
FRONT_LEFT = [(-3.40, -1.62), (-2.75, -1.68), (-2.15, -1.72), (-1.98, -2.15), (-1.85, -2.52), (-1.45, -2.62), (-1.02, -2.52), (-0.72, -2.27), (-0.2, -2.24), (0.4, -2.33), (1.02, -2.38)]
FRONT_RIGHT = [(2.72, -1.95), (2.95, -1.72), (3.40, -1.60)]
REAR_LEFT = [(-1.18, -0.74), (-0.86, -1.10), (-0.40, -1.36), (-0.06, -1.40)]
REAR_RIGHT = [(0.66, -1.42), (1.05, -1.40), (1.42, -1.18)]


def ring(p, points, z0, z1, strip, rows=(0.0, 1.0)):
    """Upright wall round an outline given anticlockwise."""
    for k, (a, b) in enumerate(zip(points, points[1:] + points[:1])):
        p.quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], strip, p.fit(strip, math.dist(a, b), 0.6), 0.17 * k, rows)


def flat(p, points, z, strip, u=0.12, v=0.42):
    mid = np.mean(points, 0)
    p.face([(x, y, z) for x, y in points], [p.sheet.uv(strip, 0.3 + (x - mid[0]) * u, 0.5 + (y - mid[1]) * v) for x, y in points])


def hexagon(x, y, half, deep, cut):
    """Outline with its two front corners cut off, middle (x, y)."""
    return [(x - half, y + deep), (x - half, y - deep + cut), (x - half + cut, y - deep), (x + half - cut, y - deep), (x + half, y - deep + cut), (x + half, y + deep)]


def pillbox(p, x, y):
    """Concrete, a slit round five sides, turf on its roof."""
    wall, inner, slab = hexagon(x, y, 0.80, 0.62, 0.42), hexagon(x, y, 0.66, 0.48, 0.36), hexagon(x, y, 0.90, 0.72, 0.46)
    ring(p, wall, LOW, 0.44, "concrete")
    flat(p, wall, 0.44, "concrete")
    ring(p, inner, 0.44, 0.60, "dark")
    ring(p, slab, 0.58, 0.80, "concrete", (0.1, 0.45))
    if p.level < 2:
        p.face([(a, b, 0.58) for a, b in slab[::-1]], [p.sheet.uv("dark", 0.1 * k, 0.5) for k in range(6)])
        for a, b in inner:  # the piers between the slits
            a, b = x + (a - x) * 1.1, y + (b - y) * 1.1
            p.box(a - 0.06, b - 0.06, a + 0.06, b + 0.06, 0.43, 0.59, "concrete")
        p.quad([(x + 0.50, y + 0.624, 0), (x + 0.10, y + 0.624, 0), (x + 0.10, y + 0.624, 0.56), (x + 0.50, y + 0.624, 0.56)], "dark", 0.2)
    turf, crown = hexagon(x, y, 0.80, 0.62, 0.42), hexagon(x, y, 0.50, 0.34, 0.26)
    flat(p, slab, 0.80, "concrete")
    for k in range(6):
        j = (k + 1) % 6
        p.quad([(*turf[k], 0.80), (*turf[j], 0.80), (*crown[j], 0.93), (*crown[k], 0.93)], "earth", 0.2, 0.2 * k)
    flat(p, crown, 0.93, "earth", 0.25, 0.9)


def crater(p, x, y, r, high=0.16):
    """Shell hole: a thrown-up rim round wet ground."""
    n = (12, 8, 5)[p.level]
    path = [(x + r * math.cos(-2 * math.pi * k / n) * (1 + 0.08 * math.sin(5 * k)), y + r * math.sin(-2 * math.pi * k / n)) for k in range(n)]
    p.floor([(x + (a - x) * 0.8, y + (b - y) * 0.8) for a, b in path[::-1]], z=0.014)
    # walked clockwise the right-hand side is the inside
    p.sweep(path, [(r * 0.45, 0.0), (0.0, high), (-r * 0.55, -0.04)], [("mud", 1, 0), ("earth", 0, 1)], closed=True, wobble=0.10 if p.level < 2 else 0)


def shelter(p):
    """Half round of corrugated iron under earth, its mouth to the front at y 0, 1.5 deep."""
    n = (8, 6, 4)[p.level]
    arc = lambda r, k: (r * math.cos(math.pi * k / n), r * 1.05 * math.sin(math.pi * k / n))
    for k in range(n):
        (a, za), (b, zb) = arc(0.56, k), arc(0.56, k + 1)
        p.sheet2([(a, -0.12, za), (a, 0.40, za), (b, 0.40, zb), (b, -0.12, zb)], "iron", 0.18, back="dark")
    p.face([(*arc(0.55, k)[:1], 0.30, arc(0.55, k)[1]) for k in range(n + 1)], [p.sheet.uv("dark", 0.02 * k, 0.5) for k in range(n + 1)])
    # the earth over it, lower towards the rear
    rows = [(0.02, 0.60, 0.62), (0.16, 1.02, 0.86), (1.05, 1.02, 0.82), (1.62, 1.15, LOW)]
    bank = [[(w * math.cos(math.pi * k / n), y, max(LOW, LOW + (h - LOW) * math.sin(math.pi * k / n) ** 0.8)) for k in range(n + 1)] for y, w, h in rows]
    for j, (a, b) in enumerate(zip(bank, bank[1:])):
        for k in range(n):
            p.quad([a[k], b[k], b[k + 1], a[k + 1]], "earth", 0.14, 0.14 * k + 0.3 * j)
    if p.level == 2:
        return
    p.sandbags([(-1.12, 0.04), (-0.60, -0.02)], 0.52, 0.26)
    p.sandbags([(0.60, -0.02), (1.12, 0.04)], 0.52, 0.26)


def minefield(p, points):
    """Strands on pickets with blank warning triangles."""
    p.fence(points, 0.5)
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        x, y, c, s = (ax + bx) / 2, (ay + by) / 2, (bx - ax), (by - ay)
        long = math.hypot(c, s)
        c, s = c / long * 0.16, s / long * 0.16
        x, y = x + s * 0.15, y - c * 0.15
        for (px, py), turn in (((x, y), 1), ((x + -s * 0.03, y + c * 0.03), -1)):
            sign = [(px - c, py - s, 0.66), (px, py, 0.36), (px + c, py + s, 0.66)]
            p.face(sign[::turn], [p.sheet.uv("white", 0.02 * k, 0.45) for k in range(3)])
        if p.level == 0:
            p.tube((x, y, LOW), (x, y, 0.5), 0.014, "pole", 3)


def build(sheet, level):
    p = Part(sheet, level)
    fine, shown = level == 0, level < 2

    # The trench. First its floor, in convex pieces between the two sides.
    for patch in ([(-3.4, -1.62), (-2.1, -1.72), (-1.2, -1.5), (-1.18, -0.76), (-2.1, -0.62), (-3.0, -0.74), (-3.4, -1.1)], [(-1.95, -2.4), (-1.45, -2.6), (-0.8, -2.3), (-0.9, -1.1), (-2.1, -1.6)],
                  [(-0.9, -2.3), (1.05, -2.4), (1.45, -1.2), (0.7, -1.4), (-0.9, -1.1)], [(1.0, -2.0), (2.8, -2.0), (3.4, -1.6), (3.35, -1.1), (2.9, -0.82), (2.1, -0.76), (1.4, -0.9)]):
        p.floor(patch)
    if shown:
        p.floor([(-0.75, 2.05), (0.0, 1.75), (0.75, 1.95), (0.62, 2.85), (-0.55, 2.80)])  # trodden before the shelter
    if shown:
        for line in ([(-3.3, -1.22), (-2.1, -1.18), (-1.5, -1.25), (-0.95, -1.62), (-0.2, -1.82), (0.7, -1.90), (1.5, -1.62), (2.2, -1.30), (3.3, -1.22)], [(0.32, -1.5), (0.26, -0.5), (0.62, 0.4), (0.86, 1.35)]):
            p.sweep(p.curve(line, 0.5), [(0.20, 0.035), (-0.20, 0.035)], [("duck", 0, 1)])
    front = [(0.72, LOW), (0.34, 0.46), (0.02, 0.44), (0.0, 0.0)]
    skins = [("earth", 0, 1), ("earth", 0, 0.5), ("planks", 1, 0)]
    rear = [(0.0, 0.0), (-0.02, 0.36), (-0.28, 0.40), (-0.58, LOW)]
    behind = [("planks", 0, 1), ("earth", 0, 0.5), ("earth", 1, 0)]
    for line in (FRONT_LEFT, FRONT_RIGHT):
        p.sweep(p.curve(line, 0.4), front, skins, caps="earth", wobble=0.06 if shown else 0)
    for line in (REAR_LEFT, REAR_RIGHT):
        p.sweep(p.curve(line, 0.4), rear, behind, caps="earth", wobble=0.06 if shown else 0)
    # The way back to the shelter: narrow banks, for a gun stands close on its right.
    p.sweep(p.curve([(-0.02, -1.42), (-0.10, -0.6), (0.20, 0.35), (0.42, 0.95)], 0.45), [(-0.0, 0.0), (-0.02, 0.34), (-0.20, 0.36), (-0.46, LOW)], behind, caps="earth", wobble=0.05 if shown else 0)
    p.sweep(p.curve([(0.64, -1.42), (0.62, -0.6), (0.96, 0.1), (1.26, 0.62), (1.29, 1.2)], 0.45), [(0.24, LOW), (0.13, 0.34), (0.02, 0.34), (0.0, 0.0)], skins, caps="earth", wobble=0.03 if shown else 0)
    # Bags on the crest in front of the soldiers.
    for line in ([(-3.2, -1.84), (-2.3, -1.88)], [(-1.85, -2.72), (-1.45, -2.80), (-1.05, -2.72)], [(-0.65, -2.44), (-0.15, -2.42), (0.95, -2.55)], [(2.85, -1.95), (3.35, -1.78)]):
        p.sandbags(p.curve(line), 0.17, 0.27, low=0.42)
    if shown:
        for line in ([(-0.30, -1.10), (-0.32, -0.60), (-0.06, 0.25)][::-1], [(0.72, -1.20), (1.05, -1.18), (1.38, -0.98)][::-1], [(-1.0, -0.72), (-0.72, -0.94), (-0.42, -1.12)][::-1]):
            p.sandbags(p.curve(line), 0.10, 0.24, low=0.34)
    if fine:
        for line in (FRONT_LEFT, REAR_LEFT, REAR_RIGHT):
            for a, b in p.curve(line, 0.4)[1:-1:2]:
                s = 0.03 if line is FRONT_LEFT else -0.03
                p.tube((a, b + s, LOW), (a, b + s, 0.50), 0.02, "pole", 4, "pole")

    pillbox(p, 1.86, -2.72)

    # Hull-down banks in front of two tanks, prints of tracks behind them.
    for x, y in ((-4.5, -3.62), (4.48, -4.86)):
        p.sweep(p.curve([(x - 0.80, y + 0.18), (x - 0.4, y), (x + 0.4, y), (x + 0.80, y + 0.18)], 0.5), [(0.62, LOW), (0.22, 0.52), (-0.04, 0.54), (-0.30, LOW)],
                [("earth", 0, 1), ("earth", 0, 0.4), ("clay", 0, 1)], caps="earth", wobble=0.08 if shown else 0)
    for line in ([(-4.6, -2.9), (-4.6, 0.0), (-4.55, 2.2), (-4.6, 4.3)], [(4.6, -4.2), (4.6, -2.6), (4.2, -1.5), (3.28, -0.4), (3.05, 1.0), (3.0, 4.2)]):
        for s in (-0.48, 0.48):
            ruts(p, [(x + s, y) for x, y in line] if not shown else p.curve([(x + s, y) for x, y in line], 0.7))

    # Obstacles: teeth in two rows, a lane closed with hedgehogs, wire, the minefield at the left.
    for row, (y, xs) in enumerate(((-5.02, (-4.9, -4.05, -3.2, -2.35, -1.5, 1.05, 1.9, 2.75)), (-5.58, (-5.1, -4.45, -3.6, -2.75, -1.9, 0.7, 1.5, 2.35, 3.2)))):
        for k, x in enumerate(xs):
            if not shown and row and k % 2:
                continue
            p.tooth(x, y + 0.07 * math.sin(3 * k + row), 0.52, 0.48, 7 * math.sin(5 * k + 2 * row))
    for x, y, turn in ((-0.62, -5.35, 15), (0.05, -4.98, 60))[:2 if shown else 1]:
        p.hedgehog(x, y, 0.84, turn)
    if fine:  # wire staked between the teeth
        p.fence([(-5.2, -5.30), (-3.9, -5.34), (-2.6, -5.28), (-1.3, -5.34)], 0.34)
        p.fence([(0.7, -5.28), (2.0, -5.34), (3.3, -5.26)], 0.34)
    for a, b in (((-0.9, -4.12), (1.2, -4.22)), ((1.3, -4.22), (3.4, -4.12)), ((-0.6, -3.76), (1.4, -3.84)))[:3 if shown else 2]:
        p.coil(a, b, 0.22)
    minefield(p, [(-3.35, -4.45), (-2.2, -4.52), (-1.1, -4.45), (-1.15, -3.50), (-2.2, -3.42), (-3.3, -3.42)][:6 if shown else 3])
    crater(p, -2.35, -3.95, 0.34, 0.13)
    if shown:
        crater(p, 0.35, -3.18, 0.36)
        crater(p, 0.10, -5.60, 0.22, 0.10)
        for x, y in ((-3.05, -3.72), (-3.0, -4.15), (-1.75, -3.72), (-1.55, -4.2), (-1.95, -4.3)):  # mines the rain has washed out
            disc(p, x, y, 0, 0.10, 0.045, "drum_lid")
    crater(p, 3.05, -3.35, 0.38)

    # Rear: the shelter with its mast, stores under a net at the right.
    with p.at(0.0, 2.75, 4):
        shelter(p)
    p.net([(3.75, 1.25), (5.45, 1.10), (5.45, 3.15), (3.75, 3.3)], 1.30)
    with p.at(4.62, 2.2, 6):
        p.crate(-0.35, -0.45, 0.62, 0.40, 0.32)
        p.crate(0.32, 0.45, 0.62, 0.40, 0.32)
        if shown:
            p.crate(0.35, -0.42, 0.60, 0.40, 0.32, turn=6)
            p.crate(-0.05, -0.44, 0.56, 0.36, 0.28, 0.32, -5)
            p.crate(-0.38, 0.45, 0.56, 0.36, 0.28, turn=-4)
    p.sandbags(p.curve([(3.80, -0.18), (4.05, -0.46), (4.75, -0.48), (5.02, -0.20)]) if shown else [(3.9, -0.40), (4.95, -0.40)], 0.48, 0.28)
    if shown:
        p.mast(-1.28, 3.55, 2.2)
        for x, y in ((3.98, 3.75), (4.36, 3.80), (4.18, 4.12)):
            p.drum_can(x, y)
        p.ammo(-0.55, -0.62, 15, 0, True)
        p.ammo(-0.52, -0.22, 80)
        p.ammo(-3.45, 1.1, 90)
        p.ammo(1.22, 2.05, 80, 0, True)
        p.ammo(1.20, 2.42, 95)
        p.ammo(-3.45, 1.55, 84, 0, True)
        p.ammo(-1.18, 2.35, 8)
        p.bagpile(1.95, 3.75, 6, 20)
    if fine:
        for k in range(5):
            p.jerry(4.75 + 0.16 * k, 3.75 + 0.02 * k, 86 + 3 * k)
        with p.at(0.95, 1.75, 80):
            p.shell_pile(6)
        clods(p, ((-0.2, -2.98, 0.10), (-3.0, -2.6, 0.10), (3.3, -2.5, 0.09), (1.0, -3.3, 0.11), (-2.6, -2.95, 0.12), (-1.6, -4.05, 0.08), (-3.2, 3.3, 0.11), (-0.7, -3.4, 0.09), (3.3, -4.7, 0.10)))
    if shown:
        for x, y in ((-5.3, 0.8), (-3.4, 2.9), (-2.6, 3.4), (-1.6, 4.0), (1.7, 4.0), (2.5, 3.6), (5.3, 0.6), (-2.6, -2.7), (-3.0, -4.9), (-0.9, -3.2), (1.6, -5.2), (2.5, -3.7), (-1.8, -5.35), (3.4, -5.2), (-2.6, -3.55), (1.6, -2.7))[::1 if fine else 2]:
            p.tuft(x, y, 0.30)
        # cut branches break the outline of the pillbox, the shelter and the tanks' banks
        for x, y, z in ((1.45, -2.95, 0.84), (2.2, -3.05, 0.84), (1.8, -2.55, 0.92), (2.4, -2.6, 0.84), (-0.55, 3.3, 0.66), (0.45, 3.6, 0.74), (0.1, 3.05, 0.84), (-5.0, -3.75, 0.40), (-4.2, -3.8, 0.42), (4.1, -5.0, 0.42), (4.95, -5.0, 0.40), (-2.7, -1.98, 0.42), (-0.4, -2.62, 0.40))[::1 if fine else 2]:
            with p.at(x, y, 0, z):
                p.tuft(0, 0, 0.34, "brush")
    return p.done()
