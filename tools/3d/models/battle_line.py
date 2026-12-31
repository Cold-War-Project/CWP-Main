"""The model battle_line, the ground of an infantry brigade in defence in the 1950s, built by tools/3d/field.py.

Five linked foxholes behind a scalloped sandbag wall and a low bank, craters and two belts of wire before them; a
zigzag trench runs back to the command bunker between two gun places; hull-down banks for the tanks on both wings."""
from field import *
from models.barricade_mechanized import ruts


def crater(p, x, y, r, high=0.15, turn=0.0):
    """Shell hole: an uneven closed rim round dark ground, for nothing can be dug here."""
    n = (11, 8, 5)[p.level]
    with p.at(x, y, turn):
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            k = r * (1 + 0.10 * math.sin(3 * a) + 0.06 * math.cos(5 * a))
            ring.append((k * math.cos(a), k * math.sin(a)))
        p.floor([(0.9 * a, 0.9 * b) for a, b in ring])
        if p.level < 2:
            p.floor([(0.46 * a, 0.42 * b) for a, b in ring], "dark", 0.018)
        out, back = 0.62 * r, 0.42 * r
        if p.level == 2:
            p.sweep(ring, [(out, -0.05), (0, high), (-back, 0.01)], [("earth", 0.2, 1), ("clay", 0.2, 0.9)], closed=True)
        else:
            p.sweep(ring, [(out, -0.05), (out * 0.4, high * 0.55), (0, high), (-back, 0.01)],
                    [("earth", 0.5, 1), ("earth", 0.1, 0.5), ("clay", 0.2, 0.9)], closed=True, wobble=0.25)


def tracks(p, points, half=0.52):
    """The two prints of a tank along a smooth path."""
    line = [np.array(q) for q in p.curve(points, 0.6)]
    for s in (-half, half):
        path = []
        for i, q in enumerate(line):
            d = line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]
            path.append(tuple(q + s * np.array((d[1], -d[0])) / np.linalg.norm(d)))
        ruts(p, path)


def bank(p, path, high, wide, run=0.75):
    """A parapet whose ends sink and narrow into the ground instead of stopping like a cut cake."""
    keep, ends = p.face, (path[0], path[-1])

    def sunk(points, uvs):
        out = []
        for x, y, z in points:
            end = min(ends, key=lambda e: math.dist(e, (x, y)))
            t = min(1.0, math.dist(end, (x, y)) / run) if p.level < 2 else 1.0
            pull = 0.45 * (1 - t) if t < 1 else 0.0
            out.append((x + (end[0] - x) * pull, y + (end[1] - y) * pull, z * (0.25 + 0.75 * t) if z > 0 else z))
        keep(out, uvs)
    p.face = sunk
    try:
        p.parapet(path, high, wide)
    finally:
        del p.face  # the method of the class shows again


def build(sheet, level):
    p = Part(sheet, level)
    shown, fine = level < 2, level == 0

    # The line: one bay for each of the five men in front, the second row fires over the points between them.
    bays = [(-2.52, -2.26)]
    for x in (-2, -1, 0, 1, 2):
        bow = ((-0.36, -2.52), (-0.16, -2.70), (0.16, -2.70), (0.36, -2.52)) if fine else ((-0.24, -2.68), (0.24, -2.68)) if shown else ((0, -2.70),)
        bays += [(x + a, y) for a, y in bow] + [(x + 0.5, -2.34)]
    bays[-1] = (2.52, -2.26)
    p.sandbags(bays, 0.48, 0.28)
    bank(p, p.curve([(-2.58, -3.02), (-1.7, -3.22), (-0.3, -3.12), (1.1, -3.28), (2.62, -3.02)]), 0.33, 1.35)
    p.sweep(p.curve([(-2.55, -1.78), (0, -1.74), (2.55, -1.78)], 0.6), [(0.62, 0.012), (-0.55, 0.012)], [("mud", 0, 1)])
    if shown:
        p.sweep(p.curve([(-2.3, -1.22), (0, -1.18), (2.3, -1.22)], 0.7), [(0.15, 0.022), (-0.15, 0.022)], [("duck", 0, 1)])

    # Back to the bunker in a zigzag, so that no shell sweeps the whole of it.
    p.trench([(-0.05, -0.92), (0.10, -0.1), (-0.38, 0.75), (0.08, 1.6), (-0.12, 2.35)], 0.50, 0.36, "planks", front=0.42, rear=0.42)
    with p.at(-0.12, 3.35, -4):
        p.bunker(-0.95, -0.55, 0.95, 0.60, 0.80)
        p.sandbags([(-1.22, 0.55), (-1.20, -0.55), (-0.80, -0.86)], 0.46, 0.26)
        p.sandbags([(0.80, -0.86), (1.20, -0.55), (1.22, 0.55)], 0.46, 0.26)
    p.mast(-1.45, 4.0, 2.0)

    # Gun places: trodden floors, sandbags behind them and the shells in their lee.
    for x, y, s in ((-2.3, 0.5, -1), (2.0, 0.6, 1)):
        p.floor([(x - 0.85, y - 1.2), (x + 0.85, y - 1.2), (x + 0.95, y + 1.7), (x - 0.95, y + 1.7)])
        rear = [(x - 0.62 * s, y + 2.02), (x + 0.78 * s, y + 2.16)]
        side = (x + 1.22 * s, y + 0.75)
        corner = (x + 1.24 * s, y + 1.86)
        line = [side, corner] + rear[1::-1]
        p.sandbags(p.curve(line, 0.5), 0.50, 0.30)
    with p.at(-2.35, 3.12, 90):
        p.shell_pile(10, 0.46, 0.055)
    if shown:
        with p.at(-1.75, 3.15, 84):
            p.shell_pile(6, 0.46, 0.055)
        p.ammo(-2.9, 3.05, 20, 0, True)
    p.crate(1.55, 3.22, 0.60, 0.36, 0.28, turn=6)
    p.crate(2.22, 3.20, 0.60, 0.36, 0.28, turn=-5)
    p.crate(1.88, 3.22, 0.56, 0.34, 0.26, 0.28, 3)

    # The dump under its net at the right rear.
    p.floor([(3.55, 1.35), (5.25, 1.35), (5.25, 3.35), (3.55, 3.35)])
    p.net([(3.40, 1.15), (5.40, 1.15), (5.40, 3.50), (3.40, 3.50)], 1.15, 0.16)
    p.sandbags(p.curve([(3.45, 1.12), (4.4, 0.98), (5.32, 1.15)], 0.5), 0.46, 0.28)
    for x, y, turn, kind in ((3.95, 1.75, 4, "crate"), (4.65, 1.78, -6, "crate"), (3.95, 2.35, 88, "crate"), (4.75, 2.45, 8, "ammo")):
        p.crate(x, y, 0.58, 0.36, 0.28, turn=turn, kind=kind)
        if shown:
            p.crate(x + 0.03, y, 0.54, 0.33, 0.26, 0.28, turn + 7, kind)
    for x, y in ((3.8, 3.85), (4.2, 3.95), (4.55, 3.78))[:3 if shown else 2]:
        p.drum_can(x, y)

    # A jeep waits at the left rear.
    with p.at(-2.80, 3.88, -80):
        p.jeep()

    # Banks before the two tanks on the wings, low enough to fire over, and the prints that lead up to them.
    bank(p, p.curve([(-5.0, -4.28), (-4.3, -4.56), (-3.3, -4.58), (-2.65, -4.32)]), 0.42, 0.95)
    bank(p, p.curve([(2.65, -3.95), (3.3, -4.22), (4.2, -4.20), (5.0, -3.8)]), 0.42, 0.95)
    tracks(p, [(-4.66, 4.2), (-4.66, 2.6), (-4.35, 1.0), (-3.75, -0.7), (-3.7, -3.5)])
    tracks(p, [(4.85, 0.3), (4.3, -0.5), (3.75, -1.5), (3.7, -3.2)])

    # Shell holes, thickest where the attack came.
    crater(p, -1.30, -4.45, 0.52, 0.20)
    crater(p, 0.60, -4.32, 0.38, 0.16, 40)
    crater(p, 1.85, -4.42, 0.30, 0.13, 80)
    crater(p, -5.0, 0.95, 0.27, 0.10, 20)
    if shown:
        crater(p, -1.35, -5.55, 0.27, 0.12, 120)
        crater(p, 3.05, 4.05, 0.30, 0.13, 60)

    # Two belts of wire, a gap in them where a shell tore it.
    fence = [(-5.1, -5.25), (-4.1, -5.42), (-3.0, -5.32), (-2.1, -5.48)], [(-0.6, -5.42), (0.6, -5.52), (1.8, -5.40), (3.0, -5.50), (4.1, -5.36), (5.1, -5.25)]
    for line in fence:
        p.fence(line if shown else line[::len(line) - 1], 0.50)
    for a, b in (((-5.1, -5.02), (-2.2, -5.12)), ((-0.6, -5.14), (2.2, -5.16)), ((2.3, -5.14), (5.1, -4.98))):
        p.coil(a, b, 0.20)
        if fine:
            p.coil((a[0], a[1] - 0.68), (b[0], b[1] - 0.66), 0.18)

    # What lies about in the bays.
    if shown:
        for x, y, turn, lid in ((-0.5, -2.12, 8, True), (1.5, -2.10, -10, False), (-1.5, -2.10, 5, False), (0.5, -2.12, -4, True)):
            p.ammo(x, y, turn, 0, lid, 0.8)
        for x, y, turn in ((-1.15, 1.7, 20), (-1.22, 1.42, 75), (-1.12, 1.15, 130), (0.92, 1.85, 50), (0.90, 1.5, 100))[:5 if fine else 0]:
            with p.at(x, y, turn):  # empty cases thrown aside by the guns
                p.tube((-0.15, 0, 0.04), (0.15, 0, 0.04), 0.036, "brass", 6, "dark")
        p.bagpile(1.35, 4.05, 7, 15)
        for k in range(4):
            p.jerry(4.95 + 0.02 * k, 3.72 + 0.14 * k, 84)
        for x, y in ((-2.4, -3.55), (-0.9, -3.62), (0.3, -3.55), (1.5, -3.75), (2.3, -3.6), (-4.7, -4.75), (-3.4, -4.95), (3.6, -4.75), (4.6, -4.4), (-0.7, -5.0), (-5.4, 2.0), (-3.75, 2.9), (2.6, 4.1), (5.3, 0.75), (1.1, 2.7), (-0.6, -4.9), (0.8, 4.3))[::1 if fine else 2]:
            p.tuft(x, y, 0.30)
    return p.done()
