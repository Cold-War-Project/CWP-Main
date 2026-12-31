"""The model first_aid, a dressing station of 1946 to 1990 close behind the front, built by tools/3d/field.py."""
from field import *


def flip(points):
    """The same quad seen from the other side, its first row still the lower one."""
    return [points[1], points[0], points[3], points[2]]


def open_tent(p, long, wide, wall, high):
    """Tent with its whole front tied back, ridge along y, entrance at -y; the inside is modelled, because it shows."""
    w, l, lip, fine = wide / 2, long / 2, 0.06, p.level == 0
    n = (3, 3, 1)[p.level]
    put = p.quad if p.level == 2 else p.sheet2
    rep = p.fit("roof", long, math.hypot(w, high - wall))
    for s in (-1, 1):
        q = [(s * w, -l, LOW), (s * w, l, LOW), (s * w, l, wall), (s * w, -l, wall)]
        put(q if s > 0 else flip(q), "canvas", p.fit("canvas", long, wall))
        for i in range(n):
            a, b = (-l - lip + (long + 2 * lip) * q / n for q in (i, i + 1))
            # Ridge and eaves hang by the same amount between the poles: that keeps each quad flat, and a bent one
            # would let its inner side come through the outer one.
            za, zb = (high - (0.04 if 0 < q < n else 0) for q in (i, i + 1))
            ea, eb = (wall - 0.03 - (0.04 if 0 < q < n else 0) for q in (i, i + 1))
            q = [(s * (w + lip), a, ea), (s * (w + lip), b, eb), (0, b, zb), (0, a, za)]
            put(q if s > 0 else flip(q), "roof", rep / n, rep * (i if s > 0 else n - 1 - i) / n)
            if i == n // 2:  # a pale cloth sewn on, so that aircraft can tell the tent; left blank, no emblem
                lay = lambda t, y: (s * (w + lip) * t, y, za + (ea - za) * t + 0.008)
                q = [lay(0.76, -0.29), lay(0.76, 0.29), lay(0.26, 0.29), lay(0.26, -0.29)]
                p.quad(q if s > 0 else flip(q), "white", 0.10, 0.01, (0.1, 0.8))
            if fine:  # hanging edge
                q = [(s * (w + lip), a, ea - 0.08), (s * (w + lip), b, eb - 0.08), (s * (w + lip), b, eb), (s * (w + lip), a, ea)]
                p.sheet2(q if s > 0 else flip(q), "roof", rep / n, rep * i / n, (0.8, 1))
    # Rear wall, and its gable.
    put([(w, l, LOW), (-w, l, LOW), (-w, l, wall), (w, l, wall)], "canvas", p.fit("canvas", wide, wall))
    p.poly([(w, l, wall), (-w, l, wall), (0, l, high)], "canvas", 0, (-w, w), LOW, high, 0.3)
    if p.level == 2:
        p.poly([(-w, 0.12 - l, 0), (w, 0.12 - l, 0), (w, 0.12 - l, wall), (0, 0.12 - l, high), (-w, 0.12 - l, wall)], "dark", 0, (-w, w), 0, high, 0.1)
        for s in (-1, 1):
            q = [(s * (w - 0.24), -l - 0.03, 0), (s * w, -l, 0), (s * w, -l, wall), (s * 0.10, -l, high - 0.08)]
            p.quad(q if s > 0 else flip(q), "canvas", 0.06, 0.02)
        return
    p.poly([(-w, l - 0.004, wall), (w, l - 0.004, wall), (0, l - 0.004, high)], "canvas", 0, (-w, w), LOW, high, 0.3)
    for s in (-1, 1):  # the two halves of the front, tied to the corner poles
        y = -l - 0.01
        for q, rows in (([(s * (w - 0.24), y - 0.06, 0), (s * w, y, 0), (s * w, y, 0.46), (s * (w - 0.11), y - 0.0275, 0.46)], (0.5, 1)),
                        ([(s * (w - 0.11), y, 0.46), (s * w, y, 0.46), (s * w, y, wall), (s * 0.10, y, high - 0.08)], (0, 0.5))):
            p.sheet2(q if s > 0 else flip(q), "canvas", 0.06, 0.02, rows)
        if fine:
            p.tube((s * (w - 0.13), y - 0.045, 0.46), (s * (w + 0.01), y - 0.03, 0.46), 0.022, "rope", 4)
        for y in ((-l, 0, l) if fine else (-l, l)):
            p.guy((s * (w + lip), y, wall - 0.03), (s * (w + 0.34), y * 1.08, 0))
    for y in (-l, l):
        p.tube((0, y, LOW), (0, y, high + 0.09), 0.020, "pole", 4, "pole")
        if fine:
            p.guy((0, y, high), (0, y + (0.18 if y > 0 else -0.40), 0))


def legs(p, x, y, turn, z):
    """Level 1 of the stretcher has no legs and would float: four flat ones, set askew so that they show from all sides."""
    if p.level == 1:
        with p.at(x, y, turn):
            for u, v in ((-0.16, -0.42), (0.16, -0.42), (0.16, 0.42), (-0.16, 0.42)):
                p.sheet2([(u - 0.012, v - 0.012, 0), (u + 0.012, v + 0.012, 0), (u + 0.012, v + 0.012, z + 0.02), (u - 0.012, v - 0.012, z + 0.02)], "steel", 0.02)


def patient(p, x, y, turn, z):
    """A man under a blanket on a stretcher: head, chest and feet show as three heights."""
    p.stretcher(x, y, turn, z, False)
    legs(p, x, y, turn, z)
    with p.at(x, y, turn, z):
        line = [(-0.44, 0.06), (-0.36, 0.13), (0.0, 0.10), (0.22, 0.15), (0.30, 0.10)] if p.level == 0 else [(-0.44, 0.11), (0.30, 0.14)]
        for (a, h), (b, k) in zip(line, line[1:]):
            p.quad([(-0.10, a, h), (0.10, a, h), (0.10, b, k), (-0.10, b, k)], "tarp", 0.06, 0.03, (0.1, 0.5))
            for s in (-1, 1):
                q = [(s * 0.17, a, 0.03), (s * 0.17, b, 0.03), (s * 0.10, b, k), (s * 0.10, a, h)]
                p.quad(q if s > 0 else flip(q), "tarp", 0.06, 0.03, (0.5, 0.9))
        (a, h), (b, k) = line[0], line[-1]
        p.quad([(-0.17, a, 0.03), (0.17, a, 0.03), (0.10, a, h), (-0.10, a, h)], "tarp", 0.05)
        p.quad([(0.17, b, 0.03), (-0.17, b, 0.03), (-0.10, b, k), (0.10, b, k)], "tarp", 0.05)
        if p.level == 0:
            p.cube(-0.11, 0.30, 0.11, 0.47, 0.03, 0.07, "white")  # pillow
            p.ball(0, 0.38, 0.11, 0.065, "white")  # bandaged
        else:
            p.cube(-0.08, 0.31, 0.08, 0.46, 0.03, 0.12, "white")


def drip(p, x, y, high=0.95):
    """Stand with a bottle."""
    p.tube((x, y, 0), (x, y, high), 0.010, "steel", 3)
    p.tube((x, y, high), (x + 0.12, y, high), 0.008, "steel", 3)
    p.tube((x + 0.11, y, high - 0.16), (x + 0.11, y, high - 0.02), 0.030, "white", 5 if p.level == 0 else 4, "steel")


def arms(p, x, y):
    """What the wounded laid down: three rifles leaning together, two helmets."""
    top = np.array((x, y, 0.60))
    for k in range(3):
        a = 0.4 + 2 * math.pi * k / 3
        foot = np.array((x + 0.20 * math.cos(a), y + 0.20 * math.sin(a), 0.0))
        lean = top + (top - foot) * 0.06
        mid = foot + (lean - foot) * 0.55
        p.tube(foot, mid, 0.026, "pole", 4 if p.level == 0 else 3, "pole")
        p.tube(mid, lean, 0.013, "dark", 3)
    for dx, dy in ((0.24, -0.10), (0.05, -0.27)):
        p.dome(x + dx, y + dy, 0.0, 0.095, 0.10, "olive")


def build(sheet, level):
    p = Part(sheet, level)
    fine = level == 0
    x, y, long, wide, wall, high = -0.35, 0.42, 1.75, 1.75, 0.88, 1.40
    with p.at(x, y):
        open_tent(p, long, wide, wall, high)
        if level < 2:
            p.floor([(-0.80, -0.95), (0.80, -0.95), (0.80, 0.80), (-0.80, 0.80)], "tarp", 0.014, 0.4)
            # Inside: the dressing table with a man on it, chests along the back, a lamp from the ridge.
            patient(p, -0.28, -0.40, 0, 0.42)
            with p.at(-0.45, 0.58):
                p.table(0.70, 0.36, 0.42)
                p.cube(-0.26, -0.10, 0.0, 0.10, 0.42, 0.52, "sheets")
            drip(p, -0.60, -0.62)
            p.crate(0.52, -0.28, 0.50, 0.30, 0.40, turn=90, kind="cabinet")
            p.crate(0.52, -0.42, 0.20, 0.16, 0.12, 0.40, 90, "kit")
            p.crate(0.20, 0.62, 0.55, 0.30, 0.45, kind="cabinet")
            p.ball_lamp(0.0, -0.58, 0.98, 0.05)
            if fine:
                p.cone(0, -0.58, 1.0, 1.08, 0.09, "olive", 6)
                p.tube((0, -0.58, 1.06), (0, -0.58, 1.36), 0.006, "dark", 3)

    # Sandbags against splinters, round the left and the rear.
    p.sandbags(p.curve([(-0.30, 1.42), (-1.05, 1.40), (-1.42, 1.15), (-1.45, 0.45), (-1.43, -0.15)][::-1], 0.6)[::-1], 0.42, 0.20)

    # A net beside the tent, over the men who wait to be carried away.
    p.net([(0.55, -0.45), (1.88, -0.50), (1.88, 1.25), (0.55, 1.30)], 1.02, 0.12, drop=0.2)
    patient(p, 0.92, 0.38, 4, 0.14)
    patient(p, 1.42, 0.34, -3, 0.14)

    # In front: men just brought in, and the stretchers for the next.
    patient(p, -1.18, -1.02, 14, 0.14)
    p.stretcher(-0.62, -1.08, 6, 0.14)
    legs(p, -0.62, -1.08, 6, 0.14)
    if level < 2:
        with p.at(0.56, -0.62, 80):  # empty ones in a stack
            for k in range(3 if fine else 1):
                p.stretcher(0.02 * k, 0, 3 * k, 0.05 + 0.07 * k + (0 if fine else 0.10), False)
        legs(p, 0, 0, 0, 0.15)

    p.sweep(p.curve([(0.14, -0.42), (0.17, -0.95), (0.24, -1.50)], 0.5), [(0.15, 0.022), (-0.15, 0.022)], [("duck", 0, 1)])

    # Stores: chests, water, a lamp by the entrance.
    p.crate(1.12, 1.14, 0.50, 0.30, 0.27, turn=4)
    p.crate(1.10, 1.14, 0.42, 0.28, 0.20, 0.27, -8, "kit")
    p.crate(1.62, 1.10, 0.46, 0.30, 0.30, turn=-10, kind="kit")
    if level < 2:
        p.crate(-0.15, -1.22, 0.34, 0.24, 0.20, turn=-18, kind="kit")
        arms(p, 0.58, -1.12)
        drip(p, 1.17, 0.62, 0.86)
        p.jerry(-1.42, -0.42, 70)
        p.jerry(-1.40, -0.60, 84)
        p.lamp(0.68, -0.32, 1.28, 30)
        for a, b in ((-1.48, -1.45), (1.75, -0.72), (0.35, 1.42), (-0.12, -1.55)):
            p.tuft(a, b, 0.22)
    return p.done()
