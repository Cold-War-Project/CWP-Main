"""The model battle_skirmish, open ground an armoured brigade fights over, 1950 to 2000, built by tools/3d/field.py.

A field boundary crosses it: bank and torn hedge at the left, a dry stone wall smashed where the tanks went through.
In front of it a burnt-out lorry, craters and a belt of hedgehogs; behind it the banks the tanks fire from and the
fuel and ammunition they came back for. The tracks tie all of it together."""
from field import *
from models.barricade_irregular import leaves, rock, trunk
from models.barricade_mechanized import disc, links, ruts, tilted, wreck


def clod(p, x, y, r):
    """Lump of earth, cheap enough to strew about."""
    n = 5
    ring = lambda f, z: [(x + r * f * math.cos(2 * math.pi * k / n + 9 * x), y + r * f * math.sin(2 * math.pi * k / n + 9 * x), z) for k in range(n)]
    low, top = ring(1.0, -0.03), ring(0.55, r * 0.75)
    for k in range(n):
        m = (k + 1) % n
        p.quad([low[k], low[m], top[m], top[k]], "earth", 0.03, 0.2 * k, (0.2, 0.7))
    p.face(top, [p.sheet.uv("earth", (q[0] - x) * 0.1 + x % 1, 0.3 + q[1] - y) for q in top])


def patch(p, x, y, rx, ry, strip, z, seed, count=(18, 11, 6)):
    """Stained ground with a ragged outline."""
    n = count[p.level]
    edge = [1 + 0.11 * math.sin(3 * a + seed) + 0.09 * math.sin(5 * a + 2 * seed) + (0.07 * math.sin(11 * a) if p.level == 0 else 0) for a in (2 * math.pi * i / n for i in range(n))]
    p.floor([(x + rx * w * math.cos(2 * math.pi * i / n), y + ry * w * math.sin(2 * math.pi * i / n)) for i, w in enumerate(edge)], strip, z)


def crater(p, x, y, r, high=0.17, turn=0.0):
    """Shell hole: a thrown-up rim round a scorched bowl, for nothing can be dug."""
    n = (14, 8, 6)[p.level]
    with p.at(x, y, turn):
        ring = [(r * w * math.cos(a), r * w * math.sin(a)) for a, w in ((2 * math.pi * i / n, 1 + 0.10 * math.sin(3 * 2 * math.pi * i / n + x)) for i in range(n))]
        if p.level == 2:
            p.sweep(ring, [(0.55 * r, LOW), (0, high), (-0.55 * r, 0.015)], [("earth", 0.2, 1), ("mud", 0, 1)], closed=True)
        else:
            p.sweep(ring, [(0.62 * r, LOW), (0.28 * r, high * 0.62), (0, high), (-0.22 * r, high * 0.6), (-0.55 * r, 0.015)],
                    [("earth", 0.4, 1), ("earth", 0, 0.4), ("clay", 0, 0.8), ("mud", 0, 1)], closed=True, wobble=0.16)
        m = max(n // 2, 5)
        p.floor([(0.66 * r * math.cos(2 * math.pi * i / m), 0.66 * r * math.sin(2 * math.pi * i / m)) for i in range(m)], "dark", 0.014)
        if p.level == 0:  # clods thrown out
            for i in range(7):
                a, f = 2.4 * i + x, r * (1.65 + 0.35 * math.sin(4 * i))
                clod(p, f * math.cos(a), f * math.sin(a), 0.055 + 0.025 * (i % 3))


def tracks(p, points, gauge=0.54):
    """Both prints of a tank along a path of its middle."""
    line = p.curve(points, 0.55)
    for s in (-1, 1):
        out = []
        for i, q in enumerate(line):
            a, b = np.array(line[max(i - 1, 0)]), np.array(line[min(i + 1, len(line) - 1)])
            d = (b - a) / np.linalg.norm(b - a)
            out.append((q[0] + s * gauge * d[1], q[1] - s * gauge * d[0]))
        ruts(p, out)
        for a, b in ((out[0], out[1]), (out[-1], out[-2])) if p.level < 2 else ():  # each print peters out
            a, b = np.array(a), np.array(b)
            d = (a - b) / np.linalg.norm(a - b)
            n = np.array((d[1], -d[0]))
            p.quad([tuple(q) + (z,) for q, z in ((a - 0.29 * n, 0.0), (a + 0.29 * n, 0.0), (a + 0.16 * n + 0.34 * d, 0.012), (a - 0.21 * n + 0.22 * d, 0.012))], "mud", 0.02, 0.3 + 0.07 * a[0], (0.1, 0.8))


def stone(p, x, y, z, long, deep, high, turn, seed):
    """One squared field stone, its corners knocked about, the upper edge worn."""
    j = lambda k: 0.10 * math.sin(7.3 * k + 5.1 * seed)
    a, b = long / 2, deep / 2
    with p.at(x, y, turn, z):
        low = [(-a, -b * (1 + j(1)), 0), (a, -b * (1 + j(2)), 0), (a, b * (1 + j(3)), 0), (-a, b * (1 + j(4)), 0)]
        top = [(-a * 0.90, -b * (0.84 + j(5)), high * (1 + j(6))), (a * 0.92, -b * (0.84 + j(7)), high * (1 + j(8))),
               (a * 0.90, b * (0.84 + j(9)), high * (1 + j(1))), (-a * 0.92, b * (0.84 + j(2)), high * (1 + j(3)))]
        for i in range(4):
            k = (i + 1) % 4
            p.quad([low[i], low[k], top[k], top[i]], "concrete", 0.05, (0.37 * seed + 0.2 * i) % 1, (0.15, 0.95))
        p.quad(top, "concrete", 0.05, (0.61 * seed) % 1, (0.0, 0.45))


def stone_wall(p, path, high, broken=(0.0, 0.0), deep=0.26):
    """Dry stone wall; broken says how far its two ends have come down, as shares of its length."""
    line = [np.array(q, float) for q in path]
    run = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(line, line[1:])])])
    total = run[-1]

    def at(s):
        i = min(max(np.searchsorted(run, s) - 1, 0), len(line) - 2)
        d = (line[i + 1] - line[i]) / (run[i + 1] - run[i])
        return line[i] + d * (s - run[i]), math.degrees(math.atan2(d[1], d[0]))

    def height(s):  # how much is left standing here
        f = min((s / total) / broken[0] if broken[0] else 1, (1 - s / total) / broken[1] if broken[1] else 1, 1)
        return high * (0.25 + 0.75 * f)
    if p.level == 2:
        for i in range(3):
            q, t = at(total * (i + 0.5) / 3)
            with p.at(*q, t):
                p.box(-total / 6 - 0.02, -deep / 2, total / 6 + 0.02, deep / 2, LOW, height(total * (i + 0.5) / 3), "concrete", top="concrete")
        return
    courses, size = ((4, 0.27), (3, 0.44))[p.level]
    for c in range(courses):
        z, h, n = high * c / courses, high / courses, round(total / size)
        for i in range(n):
            s = total * (i + (0.5 if c % 2 else 0.25)) / n
            if s > total or z + h * 0.6 > height(s):
                continue
            seed = 3.7 * c + 1.31 * i + path[0][0]
            q, t = at(s)
            low = LOW if c == 0 else -0.012
            stone(p, *q, z + low, total / n * (0.97 + 0.05 * math.sin(seed)), deep * (1.08 - 0.05 * c), h - low, t + 3 * math.sin(2 * seed), seed)


def rubble(p, x, y, rx, ry, count):
    """Stones of the wall lying where a tank pushed them."""
    for i in range(count if p.level == 0 else count // 3 if p.level == 1 else 0):
        a, f = 2.4 * i, math.sqrt((i + 0.5) / count)
        stone(p, x + rx * f * math.cos(a), y + ry * f * math.sin(a), -0.03, 0.22 + 0.05 * math.sin(3 * i), 0.16, 0.13 + 0.03 * math.sin(5 * i), 67 * i, 0.7 * i)


def hedge(p, points, high=0.55, wide=0.5, z=0.0, torn=0):
    """Clipped once, now ragged: a dark leafy core with branches standing out of it."""
    path = p.curve(points, 0.42)
    half = wide / 2
    p.sweep(path, [(half * 0.7, z + LOW), (half, z + high * 0.45), (half * 0.35, z + high * 0.86), (-half * 0.35, z + high * 0.86), (-half, z + high * 0.45), (-half * 0.7, z + LOW)] if p.level < 2
            else [(half, z + LOW), (0, z + high), (-half, z + LOW)],
            [("leaf", 0.5, 1), ("leaf", 0, 0.5), ("leaf", 0, 0.6), ("leaf", 0, 0.5), ("leaf", 0.5, 1)] if p.level < 2 else [("leaf", 0, 1), ("leaf", 1, 0)], caps="leaf", wobble=0.20)
    if p.level == 2:
        return
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(path, path[1:])):
        a = math.degrees(math.atan2(y1 - y0, x1 - x0))
        for k, off in enumerate((0.26, -0.26, 0.0) if p.level == 0 else (0.0,)):
            c = 0.5 + 0.3 * math.sin(3 * i + 2 * k)
            x, y = x0 + (x1 - x0) * c + off * half * 2.2 * math.sin(math.radians(a)), y0 + (y1 - y0) * c - off * half * 2.2 * math.cos(math.radians(a))
            leaves(p, x, y, z + (0.0 if off else high * 0.35), 0.66, a + 16 * math.sin(5 * i + k), high * (0.95 if off else 0.9), i + 3 * k, False)


def bank(p, points, high=0.5, wide=0.85):
    """Hull-down bank pushed up by a dozer blade, low at both ends."""
    path = p.curve(points, 0.45)
    p.parapet(path, high, wide, steep=0.10)
    if p.level < 2:
        for a, b in ((path[0], path[1]), (path[-1], path[-2])):  # the ends run out instead of stopping like a cut cake
            d = np.array(a, float) - np.array(b, float)
            d /= np.linalg.norm(d)
            p.dome(a[0] - 0.06 * d[0], a[1] - 0.06 * d[1], LOW, wide * 0.46, high * 0.72 - LOW, "earth")


def tree(p, x, y, high=1.7):
    """What shellfire leaves of a tree."""
    trunk(p, [(x, y, LOW), (x + 0.02, y, 0.3), (x + 0.10, y - 0.04, high)] if p.level < 2 else [(x, y, LOW), (x + 0.10, y - 0.04, high)], (0.17, 0.12, 0.07) if p.level < 2 else (0.15, 0.07), (False, True))
    for z, dx, dy, dz in ((0.50, 0.75, -0.15, 0.60), (0.68, -0.55, 0.25, 0.55), (0.85, 0.35, 0.50, 0.45), (0.98, -0.10, -0.30, 0.65))[: (4, 3, 1)[p.level]]:
        c = (x + 0.08 * z, y - 0.03 * z, z * high)
        trunk(p, [c, (c[0] + dx, c[1] + dy, c[2] + dz)], (0.065, 0), (False, False), (5, 3, 3)[p.level])
        if p.level == 0:  # twigs
            for f, s in ((0.45, 0.22), (0.7, -0.18)):
                q = [c[0] + dx * f, c[1] + dy * f, c[2] + dz * f]
                trunk(p, [q, (q[0] + s, q[1] + 0.12, q[2] + 0.22)], (0.028, 0), (False, False), 3)


def build(sheet, level):
    p = Part(sheet, level)
    fine, shown = level == 0, level < 2

    # Tracks first: up from the rear to every firing place, and the pair that broke through the wall and went on.
    tracks(p, [(-0.95, 4.0), (-0.95, 3.0), (-0.75, 1.0), (-0.40, -0.9), (-0.55, -2.4), (-0.35, -4.0), (0.15, -5.35)])
    tracks(p, [(0.85, 3.75), (0.9, 3.2), (0.9, 0.9)])
    tracks(p, [(-4.45, 3.85), (-4.1, 2.9), (-3.9, 1.6), (-3.9, 0.0)])
    tracks(p, [(3.55, 3.85), (4.1, 2.7), (4.2, 1.0)])
    tracks(p, [(2.75, 1.4), (3.3, 0.0), (3.75, -1.5), (3.8, -3.6)] if shown else [(2.9, 0.9), (3.8, -3.4)])

    patch(p, -0.35, -1.75, 1.15, 0.95, "mud", 0.003, 1.3)  # churned where they broke through
    patch(p, 3.85, -3.9, 1.0, 0.55, "mud", 0.003, 3.0)
    patch(p, -3.9, -0.35, 0.95, 0.75, "mud", 0.003, 4.0)

    # The banks the armour fires from.
    bank(p, [(-5.0, -1.15), (-4.3, -1.42), (-3.5, -1.45), (-2.85, -1.25)], 0.46, 0.90)
    bank(p, [(2.45, -4.55), (3.1, -5.05), (3.9, -5.15), (4.6, -5.0), (5.1, -4.5)], 0.50, 0.95)
    bank(p, [(3.0, 0.05), (3.6, -0.22), (4.3, -0.24), (4.85, -0.05)], 0.46, 0.75)
    hedge(p, [(-5.25, -1.38), (-4.45, -1.64)], 0.50, 0.42, 0.20)
    hedge(p, [(-3.35, -1.68), (-2.75, -1.50)], 0.46, 0.40, 0.18)

    # The wall in two lengths, the gap between them full of its stones.
    stone_wall(p, [(-2.45, -0.88), (-1.6, -0.98), (-0.85, -1.12)], 0.50, (0.0, 0.40))
    stone_wall(p, [(0.05, -2.32), (0.9, -2.36), (1.7, -2.12), (2.45, -1.80)], 0.50, (0.35, 0.15))
    rubble(p, -0.42, -1.70, 0.48, 0.75, 22)
    # Bags where the wall gives no cover.
    p.sandbags(p.curve([(0.45, -0.66), (1.05, -0.74), (1.65, -0.62)]), 0.44, 0.27)
    p.sandbags(p.curve([(1.95, -1.16), (2.68, -1.22)]) if shown else [(1.95, -1.16), (2.68, -1.22)], 0.40, 0.25)

    # The lorry that burnt out in front of the wall.
    patch(p, -2.45, -3.45, 1.75, 1.35, "mud", 0.004, 0.6)
    patch(p, -2.45, -3.45, 1.35, 1.0, "dark", 0.009, 2.0)
    with p.at(-2.5, -3.4, 58, 0.0, 1.28):
        with tilted(p, -2, 5):
            wreck(p)
    if shown:
        disc(p, -1.15, -3.05, 0, 0.25, 0.15)
        p.drum_can(-3.65, -2.75)
        with p.at(-3.45, -4.35, 25, 0.01):
            p.sheet2([(-0.28, -0.22, 0), (0.28, -0.22, 0.06), (0.28, 0.22, 0.06), (-0.28, 0.22, 0)], "olive", 0.15, back="dark")  # a door blown off
        with p.at(1.75, -4.55, -35):
            links(p, 9, 0.30)  # a track shed

    # Craters thicken towards the enemy.
    for x, y, r in ((0.95, -3.55, 0.62), (-4.50, -3.05, 0.62), (-1.05, -4.85, 0.48), (2.05, -3.05, 0.34), (-3.55, -5.25, 0.42), (-2.35, 2.45, 0.40), (2.45, 3.45, 0.42))[: 7 if shown else 5]:
        crater(p, x, y, r, 0.12 + 0.10 * r)

    # Belt of hedgehogs, open where the tracks run through.
    for x, y, turn in ((-5.1, -4.45, 10), (-4.45, -5.35, 50), (-2.65, -5.10, 25), (-1.75, -5.55, 80), (1.35, -5.35, 35), (2.15, -5.55, 5), (5.1, -3.0, 60)):
        p.hedgehog(x, y, 0.92, turn)

    # Fuel and ammunition behind the boundary.
    p.crate(-2.65, 3.45, 0.60, 0.38, 0.30, turn=8)
    p.crate(-2.00, 3.52, 0.60, 0.38, 0.30, turn=-5)
    if shown:
        p.crate(-2.35, 3.48, 0.56, 0.36, 0.26, 0.30, 3)
        for x, y in ((-3.10, 3.35), (-3.12, 3.72)):
            p.drum_can(x, y)
        with p.at(-1.95, 4.05, 12):
            p.shell_pile(6 if fine else 3, 0.50, 0.05)
        for k in range(4 if fine else 2):
            p.jerry(-2.85 + 0.17 * k, 4.05, 84 + 5 * k)
        p.ammo(-1.55, 0.02, 20, 0, True)
        p.ammo(1.45, -0.05, -10, 0, True)
        p.ammo(0.10, -1.75, 75)
    else:
        p.cube(-3.3, 3.2, -2.95, 3.9, 0, 0.5, "drum", "drum")

    # Growth and a shot-up tree at its left end.
    tree(p, -4.92, -2.02, 1.75)
    if fine:
        stone_wall(p, [(2.05, 4.08), (2.6, 4.12), (3.05, 4.08)], 0.42, (0.0, 0.8))
    hedge(p, [(0.0, 4.02), (1.0, 3.94), (1.9, 4.04)], 0.52, 0.48)
    if fine:
        for x, y, r in ((-1.5, -2.2, 0.10), (0.6, -4.7, 0.11), (2.3, -4.1, 0.09), (-5.2, -2.3, 0.11), (5.3, -3.9, 0.10), (-0.2, 0.3, 0.07), (-3.0, 2.9, 0.09), (2.7, 1.7, 0.08)):
            clod(p, x, y, r)
        for x, y, size in ((-2.95, -2.35, 0.14), (2.55, -2.55, 0.15), (-5.2, 0.2, 0.13), (5.2, 0.0, 0.12)):
            rock(p, x, y, size, size * 0.8, size * 1.1, 70 * x)
    if shown:
        for x, y in ((-5.2, -2.4), (-3.9, -2.4), (-1.6, -2.0), (-1.4, -1.35), (0.7, -2.65), (1.9, -2.45), (-5.3, -3.8), (-0.9, -5.6), (3.4, -5.7), (0.6, -5.2), (2.5, -3.6), (5.3, -2.2),
                     (-2.6, 0.6), (-1.2, 0.6), (2.75, 2.9), (-3.6, 4.2), (-1.6, 2.9), (5.3, 3.9), (3.0, -0.6), (-4.3, -4.1))[:: 1 if fine else 2]:
            p.tuft(x, y, 0.30)
    return p.done()
