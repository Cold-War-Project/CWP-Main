"""The model basecamp, a brigade's camp behind the front from 1946 to the present, built by tools/3d/field.py."""
from field import *

SPOTS = {"fire_01": (0.36, 0.34, 0.0)}  # in the yard, clear of canvas


def watchtower(p):
    """Lookout of round timber, 1.1 square at its foot and 2.4 high, ladder and entrance at the front."""
    foot, top, deck = 0.50, 0.36, 1.32
    fine = p.level == 0
    at = lambda z: foot + (top - foot) * z / deck
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for a, b in corners:
        p.tube((a * at(LOW), b * at(LOW), LOW), (a * top, b * top, deck), 0.042, "pole", (5, 4, 3)[p.level])
        p.tube((a * top, b * top, deck), (a * top, b * top, 2.12), 0.028, "pole", (4, 4, 3)[p.level])
    if p.level < 2:
        for (a, b), (c, d) in zip(corners, corners[1:] + corners[:1]):
            pairs = [(0.10, 0.66), (0.70, 1.26)] if fine else [(0.10, 1.26)]
            for z0, z1 in pairs:
                p.tube((a * at(z0), b * at(z0), z0), (c * at(z1), d * at(z1), z1), 0.020, "pole", 3)
                if fine:
                    p.tube((c * at(z0), d * at(z0), z0), (a * at(z1), b * at(z1), z1), 0.020, "pole", 3)
            if fine:
                p.tube((a * at(0.68), b * at(0.68), 0.68), (c * at(0.68), d * at(0.68), 0.68), 0.024, "pole", 4)
    w = 0.50
    p.box(-w, -w, w, w, deck, deck + 0.06, "planks", top="planks", below=True)
    # Breastwork: a low wall of sandbags on the deck where triangles allow, boards from far away.
    if p.level < 2:
        ring = [(-0.13, -0.41), (-0.41, -0.41), (-0.41, 0.41), (0.41, 0.41), (0.41, -0.41), (0.13, -0.41)][::-1]
        with p.at(0, 0, 0, deck + 0.05):
            p.sweep(ring[::-1], [(0.09, 0), (0.075, 0.36), (-0.075, 0.36), (-0.09, 0)], [("bags", 0, 0.9), ("bagtop", 0.1, 0.9), ("bags", 0.9, 0)], caps="bags")
    else:
        p.box(-w, -w, w, w, deck + 0.06, deck + 0.42, "bags", top="dark")
    # Roof of corrugated iron, highest along the ridge from front to back.
    r, eave, ridge = 0.62, 2.08, 2.36
    p.sheet2([(r, -r, eave), (r, r, eave), (0, r, ridge), (0, -r, ridge)], "iron", 0.35, back="planks")
    p.sheet2([(-r, r, eave), (-r, -r, eave), (0, -r, ridge), (0, r, ridge)], "iron", 0.35, 0.4, back="planks")
    if p.level < 2:
        for s in (-1, 1):
            y = s * (top + 0.02)
            points = [(0.52 * s, y, 2.12), (-0.52 * s, y, 2.12), (0, y, ridge - 0.02)]
            p.poly(points, "planks", 0, (-0.5, 0.5), 2.1, 2.4, 0.1)
            p.poly([(x, q - 0.004 * s, z) for x, q, z in points[::-1]], "planks", 0, (-0.5, 0.5), 2.1, 2.4, 0.1)
        for x in (-0.11, 0.11):
            p.tube((x, -0.86, LOW), (x, -0.52, deck + 0.22), 0.018, "pole", 3)
        n = 9 if fine else 5
        for i in range(n):
            t = (i + 0.7) / n
            p.tube((-0.11, -0.86 + 0.34 * t, LOW + 1.64 * t), (0.11, -0.86 + 0.34 * t, LOW + 1.64 * t), 0.013, "pole", 3)
        # Searchlight on the breastwork, looking out to the front left.
        with p.at(-0.30, -0.40, -25, deck + 0.41):
            p.tube((0, 0, 0), (0, 0, 0.10), 0.02, "steel", 4)
            p.tube((0, 0.10, 0.17), (0, -0.09, 0.15), 0.095, "olive", 8 if fine else 5, "olive")
            p.pic([(-0.075, -0.096, 0.075), (0.075, -0.096, 0.075), (0.075, -0.096, 0.225), (-0.075, -0.096, 0.225)], "headlamp")


def landing_mat(p, wide=1.80, long=1.75):
    """Helicopter pad of pierced steel planks; flat, because the game may stand a horseman on it."""
    n, m = (6, 4, 2)[p.level], (3, 2, 2)[p.level]
    a, b, h = wide / 2, long / 2, 0.022
    p.floor([(-a - 0.18, -b - 0.12), (a + 0.12, -b - 0.18), (a + 0.18, b + 0.12), (-a - 0.10, b + 0.16)], "mud", 0.010)
    for i in range(n):  # rows are staggered like brickwork, their ends stand out by turns
        y0, y1, d = -b + long * i / n, -b + long * (i + 1) / n - 0.012, (0.07 if i % 2 else 0.0) if p.level < 2 else 0
        for k in range(m):
            x0, x1 = -a + d + wide * k / m, -a + d + wide * (k + 1) / m - 0.012
            p.quad([(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], "iron", 0.35, 0.21 * i + 0.37 * k, (0.05, 0.62))
    # Landing marks: a ring and four corners in dull white, no letter.
    z, k = h + 0.012, (16, 10, 6)[p.level]
    for i in range(k):
        t0, t1 = 2 * math.pi * i / k, 2 * math.pi * (i + 1) / k
        c = lambda r, t: (r * math.cos(t), r * math.sin(t), z)
        p.quad([c(0.52, t0), c(0.52, t1), c(0.42, t1), c(0.42, t0)][::1], "white", 0.05, 0.1 * i, (0.2, 0.6))
    if p.level < 2:
        for sx in (-1, 1):
            for sy in (-1, 1):
                for u, v in ((0.26, 0.06), (0.06, 0.26)):
                    x0, x1 = sorted((sx * 0.80, sx * (0.80 - u)))
                    y0, y1 = sorted((sy * 0.78, sy * (0.78 - v)))
                    p.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], "white", 0.04, 0.3, (0.2, 0.6))


def windsock(p, high=1.25):
    p.tube((0, 0, LOW), (0, 0, high), 0.016, "steel", 4)
    n = (6, 5, 0)[p.level]
    ring = lambda x, r, z: [(x, r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    if n:
        parts = [ring(0.02, 0.085, high - 0.06), ring(0.22, 0.068, high - 0.09), ring(0.44, 0.045, high - 0.17)]
        for j, (a, b) in enumerate(zip(parts, parts[1:])):
            for k in range(n):
                q = (k + 1) % n
                p.sheet2([a[k], a[q], b[q], b[k]][::-1], ("white", "tarp")[j], 0.03, 0.05 * k)


def fly(p, x0, y0, x1, y1, front, rear, strip="tarp"):
    """Tarpaulin on four poles, sloping to the rear."""
    n = (3, 2, 1)[p.level]
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        dip = lambda x: 0.05 * math.sin(math.pi * (x - x0) / (x1 - x0)) if n > 1 else 0
        p.sheet2([(a, y0, front - dip(a)), (b, y0, front - dip(b)), (b, y1, rear - dip(b)), (a, y1, rear - dip(a))], strip, 0.22, 0.22 * i)
    for x in (x0 + 0.03, x1 - 0.03):
        for y, z in ((y0 + 0.03, front), (y1 - 0.03, rear)):
            p.tube((x, y, LOW), (x, y, z + (0.03 if p.level < 2 else 0)), 0.016, "pole", 4 if p.level < 2 else 3, "pole" if p.level < 2 else None)
            p.guy((x, y, z), (x + math.copysign(0.16, x - (x0 + x1) / 2), y + math.copysign(0.2, y - (y0 + y1) / 2), 0))


def far_wheels(p, blocks):
    """Dark blocks for wheels at level 2, where the vehicles of field.py have none and would float."""
    if p.level == 2:
        for x0, y0, x1, y1, z in blocks:
            for s in (-1, 1):
                a, b = sorted((s * x0, s * x1))
                p.box(a, y0, b, y1, -0.03, z, "rubber", top="rubber")


def build(sheet, level):
    p = Part(sheet, level)
    fine, near = level == 0, level < 2

    # Trodden ground first: the yard between the tents and the wheel tracks.
    p.floor([(-1.75, -0.35), (0.2, -0.45), (0.85, 0.0), (0.7, 0.75), (-0.4, 0.6), (-1.8, 0.2)])

    # Headquarters tent, sandbagged to the waist, its aerial beside it.
    with p.at(-1.25, 1.50, 3):
        p.frame_tent(2.25, 1.55, 0.92, 1.48)
        p.sandbags([(-0.98, 1.0), (-0.98, -0.95)], 0.40, 0.24, top=fine)
        if near:
            p.sandbags([(-0.80, -1.42), (-0.42, -1.42)], 0.50, 0.24, top=fine)
            p.sandbags([(0.42, -1.42), (0.80, -1.42)], 0.50, 0.24, top=fine)
    with p.at(0.02, 1.02, 180):
        p.mast(0, 0, 2.42)

    # Sleeping tents at the left end, entrances to the yard.
    for x, y, turn, opened in ((-2.34, -0.62, 84, True), (-2.36, -1.72, 97, False)):
        with p.at(x, y, turn):
            p.ridge_tent(1.35, 1.02, 0.92, opened)
            if near and opened:  # the inside of the canvas over the open entrance, which ridge_tent leaves out
                y0, y1, w, h = -0.675, -0.36, 0.49, 0.85
                p.quad([(w, y1, 0.06), (w, y0, 0.06), (0, y0, h), (0, y1, h)], "canvas", 0.1)
                p.quad([(-w, y0, 0.06), (-w, y1, 0.06), (0, y1, h), (0, y0, h)], "canvas", 0.1)

    with p.at(-2.62, 1.98, 0):
        watchtower(p)

    # The lorry along the rear, being unloaded, nose to the right.
    with p.at(1.42, 2.07, 92):
        p.lorry()
        far_wheels(p, [(0.40, -1.44, 0.61, -0.92, 0.58), (0.34, 0.36, 0.61, 1.62, 0.60)])

    # Signals and power under the net, behind a low wall.
    p.net([(0.60, -0.16), (2.66, -0.28), (2.74, 1.44), (0.62, 1.48)], 1.42, 0.20)
    p.sandbags(p.curve([(0.78, -0.02), (1.6, -0.16), (2.42, -0.04)]), 0.42, 0.26)
    p.floor([(0.8, 0.12), (2.5, 0.12), (2.55, 1.3), (0.8, 1.3)])
    with p.at(2.15, 0.82, 90):
        p.generator()
        far_wheels(p, [(0.31, -0.14, 0.40, 0.18, 0.34)])
    with p.at(1.02, 0.66, 88):
        p.table(0.80, 0.42, 0.44, "map")
        if near:
            for x, name in ((-0.22, "radio"), (0.14, "dials")):
                with p.at(x, 0.05, 0, 0.44):
                    p.cube(-0.14, -0.09, 0.14, 0.09, 0, 0.19, name, "case", "case")

    # A second net thrown over the cab and nose of the lorry, held up by its own poles.
    p.net([(1.70, 1.38), (3.40, 1.30), (3.38, 2.80), (1.72, 2.80)], 1.74, 0.12, poles=False, drop=0.42)
    for x, y in ((3.34, 1.40), (3.32, 2.74)) if near else ():
        p.tube((x, y, LOW), (x, y, 1.36), 0.018, "pole", 4, "pole")

    # Fuel dump at the right end.
    drums = [(2.86, 0.80), (3.21, 0.76), (2.90, 0.44), (3.25, 0.40), (3.20, 1.12)]
    for i, (x, y) in enumerate(drums if near else drums[:4]):
        p.drum_can(x, y, 0, turn=40 * i)
    if near:
        p.drum_can(3.05, 0.60, 0.52, turn=15)
        for i in range(4 if fine else 3):
            p.jerry(2.84 + 0.13 * i, 0.10, 90 + 4 * i)

    # Kitchen under its fly, with boxes for a table.
    with p.at(-0.72, -0.72, 90):
        p.kitchen()
        far_wheels(p, [(0.35, -0.19, 0.44, 0.19, 0.42)])
    fly(p, -1.35, -1.20, -0.12, -0.28, 1.22, 1.04)
    if near:
        p.crate(-1.10, -1.36, 0.46, 0.28, 0.24, turn=6)
        p.crate(-0.60, -1.40, 0.40, 0.28, 0.20, turn=-8, kind="basket")
        p.jerry(-0.28, -1.32, 24)

    with p.at(0.72, -1.12, -14):
        p.jeep()
        far_wheels(p, [(0.33, -0.84, 0.46, -0.48, 0.42), (0.33, 0.44, 0.465, 0.80, 0.42)])

    # Helicopter pad.
    with p.at(2.36, -1.38, 4):
        landing_mat(p)
    if near:
        with p.at(3.32, -0.26, 180):
            windsock(p)

    # Stores off the lorry.
    p.crate(-0.05, 1.86, 0.56, 0.36, 0.28, turn=84)
    if near:
        p.crate(-0.02, 1.88, 0.44, 0.30, 0.22, 0.28, 74)
        p.crate(0.02, 2.46, 0.54, 0.34, 0.27, turn=98)
        for x, y, turn, z in ((0.34, 1.30, 12, 0), (0.36, 1.31, 4, 0.17), (0.66, 1.34, -10, 0)):
            p.ammo(x, y, turn, z)
        p.sweep(p.curve([(-1.22, 0.28), (-0.7, 0.02), (0.1, -0.02), (0.72, 0.62)], 0.5), [(0.15, 0.03), (-0.15, 0.03)], [("duck", 0, 1)])
        p.lamp(-0.32, 0.30, 1.2, 20)
        p.lamp(1.38, -0.42, 1.2, 40)
        # Wire along the open rear and the left end, a stove pipe on the headquarters, power from the generator.
        p.coil((-1.95, 2.76), (-0.55, 2.78), 0.17)
        p.coil((-3.02, 1.25), (-3.04, 0.05), 0.17)
        p.tube((-1.62, 2.0, 1.15), (-1.62, 2.0, 1.72), 0.045, "steel", 6 if fine else 4, "dark")
        p.tube((1.02, -0.30, 0.55), (1.10, -0.32, 1.42), 0.008, "steel", 3)  # aerial of the jeep
    if fine:
        # Mess corner: water bag on a tripod, boxes to sit on. Wire from tent to mast to signals table.
        with p.at(-1.62, -1.12):
            for k in range(3):
                a = 2 * math.pi * k / 3 + 0.4
                p.tube((0.26 * math.cos(a), 0.26 * math.sin(a), LOW), (0, 0, 0.86), 0.014, "pole", 4)
            p.drum(0, 0, 0.36, 0.72, 0.10, "canvas", 0.13, cap="dark", repeat=0.2)
            p.cone(0, 0, 0.72, 0.84, 0.13, "canvas")
        for a, b in (((-1.25, 0.36, 1.50), (0.02, 1.02, 1.62)), ((0.02, 1.02, 1.62), (0.98, 0.52, 1.36)), ((1.40, 0.52, 1.34), (1.38, -0.42, 1.18))):
            middle = tuple((q + w) / 2 - 0.05 * (i == 2) for i, (q, w) in enumerate(zip(a, b)))
            p.tube(a, middle, 0.006, "dark", 3)
            p.tube(middle, b, 0.006, "dark", 3)
        for x, y, turn in ((0.80, 0.30, 10), (0.76, 1.02, -14)):
            p.crate(x, y, 0.26, 0.22, 0.22, turn=turn, kind="case")
        with p.at(-1.25, 2.68):  # rear door of the headquarters, rolled up
            p.quad([(0.26, 0.004, 0), (-0.26, 0.004, 0), (-0.26, 0.004, 0.84), (0.26, 0.004, 0.84)], "dark", 0.2)
            p.tube((-0.32, 0.03, 0.86), (0.32, 0.03, 0.86), 0.03, "canvas", 5)
        with p.at(2.50, 1.02, 90):
            p.shell_pile(3, 0.34, 0.035)
        p.bagpile(-2.0, 0.22, 7, 30)
        for x, y in ((-3.05, -1.2), (-1.55, -1.45), (-2.75, 0.3), (1.2, -2.25), (3.35, 1.45), (-0.4, 2.7), (-1.9, 2.7), (3.3, -2.35), (0.1, -1.75), (2.9, 2.75), (1.15, -0.45)):
            p.tuft(x, y, 0.24)
    return p.done()
