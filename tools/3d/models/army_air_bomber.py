"""The model army_air_bomber, a twin-jet medium bomber of 1950 to 1990, built by tools/3d/army.py.

In level flight over its target: glazed nose, swept wing with an engine pod through each half, tall swept fin, a gunner's
turret in the tail, and the bomb bay open with four bombs on their racks. Bare metal above, pale blue below; dark nose
panel, fin tip and tail bands. Origin at the middle of the fuselage."""
from army import *

ROUND = (  # degrees from the top of a body round to its bottom, for each level; all have the edge of the bay at 135
    (0, 22, 44, 66, 88, 110, 135, 158, 180),
    (0, 36, 72, 108, 135, 180),
    (0, 62, 135))
BAY = (-0.52, 0.56)  # the opening in the belly, along y
WING = [(0.10, -0.60, 0.05, 1.10, 0.13), (0.55, -0.31, 0.065, 0.86, 0.095), (1.52, 0.33, 0.11, 0.42, 0.04), (1.66, 0.47, 0.115, 0.26, 0.02)]


def ring(p):
    half = ROUND[p.level]
    return list(half) + [360 - a for a in half[::-1] if 0 < a < 180]


def spots(station, angles):
    """Points of one cross-section (y, z of its middle, half width, half height[, x])."""
    y, z, rx, rz = station[:4]
    x = station[4] if len(station) > 4 else 0.0
    return [(x + rx * math.sin(math.radians(a)), y, z + rz * math.cos(math.radians(a))) for a in angles]


def loft(p, stations, strip="silver", under="sky", repeat=0.30, gap=None, start=0.0, around=False):
    """Skin over cross-sections from nose to tail; listed from tail to nose it faces inwards, for ducts.
    gap: no belly between these two y. around: the strip runs round the body, for glass with its frames lengthwise."""
    angles = ring(p)
    foot = [a for a in ROUND[p.level] if a >= 104][0]
    long = abs(stations[-1][0] - stations[0][0])
    for a, b in zip(stations, stations[1:]):
        one, two = spots(a, angles), spots(b, angles)
        for k, low in enumerate(angles):
            m, high = (k + 1) % len(angles), angles[k + 1] if k + 1 < len(angles) else 360
            belly = foot <= low and high <= 360 - foot
            if gap and 135 <= low and high <= 225 and a[0] >= gap[0] - 1e-6 and b[0] <= gap[1] + 1e-6:
                continue
            name = under if belly and under else strip
            uv = []
            for y, angle in ((a[0], low), (a[0], high), (b[0], high), (b[0], low)):
                turn = min(angle, 360 - angle)
                if around:
                    uv.append(p.sheet.uv(name, angle / 360 * around, 0.05 + 0.9 * abs(y - stations[0][0]) / long))
                else:
                    t = (turn - foot) / (180.001 - foot) if name == under else turn / (foot if under else 180)
                    uv.append(p.sheet.uv(name, start + y * repeat, min(max(t, 0), 1)))
            points = [one[k], one[m], two[m], two[k]]
            keep = [i for i in range(4) if math.dist(points[i], points[i - 1]) > 1e-6]
            if len(keep) > 2:
                p.face([points[i] for i in keep], [uv[i] for i in keep])


def lid(p, station, strip, front):
    """Closes a body or duct; front: seen from the nose."""
    points, angles = spots(station, ring(p)), ring(p)
    uv = [p.sheet.uv(strip, 0.5 + 0.03 * math.sin(math.radians(a)), 0.5 - 0.4 * math.cos(math.radians(a))) for a in angles]
    p.face(points[::-1] if front else points, uv[::-1] if front else uv)


def plane(p, stations, upright=False, side=1, strips=None, under="sky", repeat=0.28):
    """Wing or fin. stations: (x, y of the front edge, z, chord, thickness) from root to tip, side -1 for the left.
    upright: thickness goes sideways. strips: the skin of each piece from root to tip."""
    cuts = ([(0, 0), (0.10, 0.36), (0.36, 0.5), (0.74, 0.27), (1, 0)], [(0, 0), (0.30, 0.5), (1, 0)], [(0, 0), (0.35, 0.5), (1, 0)])[p.level]
    strips = strips or ["silver"] * (len(stations) - 1)
    for up in (1, -1):
        line = cuts if up > 0 or upright or p.level == 0 else [cuts[0], cuts[-2], cuts[-1]]

        def at(s, c):
            x, y, z, chord, thick = s
            return (side * x + up * c[1] * thick, y + c[0] * chord, z) if upright else (side * x, y + c[0] * chord, z + up * c[1] * thick)
        for a, b, strip in zip(stations, stations[1:], strips):
            name = strip if up > 0 or upright or strip != "silver" else under
            for c, d in zip(line, line[1:]):
                points = [at(a, c), at(b, c), at(b, d), at(a, d)]
                run = [math.hypot(s[0], s[2]) * repeat for s in (a, b, b, a)]
                uv = [p.sheet.uv(name, r, q[0] * 0.98 + 0.01) for r, q in zip(run, (c, c, d, d))]
                n = np.cross(np.subtract(points[1], points[0]), np.subtract(points[2], points[0]))
                if (n[0] if upright else n[2]) * up < 0:
                    points, uv = points[::-1], uv[::-1]
                p.face(points, uv)
    # the end of the tip
    x, y, z, chord, thick = stations[-1]
    rim = [(c, h) for c, h in cuts] + [(c, -h) for c, h in cuts[-2:0:-1]]
    points = [(side * x + h * thick, y + c * chord, z) if upright else (side * x, y + c * chord, z + h * thick) for c, h in rim]
    uv = [p.sheet.uv(strips[-1], c * 0.05, 0.5 - h * 0.5) for c, h in rim]
    turn = upright or side < 0  # anticlockwise from outside
    p.face(points if turn else points[::-1], uv if turn else uv[::-1])


def strake(p, a, b, c, d, strip="dark"):
    """A line or patch painted on the skin, given a hair above it, seen from above."""
    n = np.cross(np.subtract(b, a), np.subtract(d, a))
    p.quad([a, b, c, d] if n[2] > 0 else [d, c, b, a], strip, 0.2)


def on_wing(x, part, side, lift=0.004):
    """The point of the upper skin at x and this part of the chord, between 0.36 and 1."""
    for a, b in zip(WING, WING[1:]):
        if a[0] <= x <= b[0]:
            break
    k = (x - a[0]) / (b[0] - a[0])
    y, z, chord, thick = (u + (v - u) * k for u, v in zip(a[1:], b[1:]))
    high = np.interp(part, (0, 0.10, 0.36, 0.74, 1), (0, 0.36, 0.5, 0.27, 0))
    return side * x, y + part * chord, z + high * thick + lift


def bomb(p, x, y, z):
    """0.44 long, box fins at the tail, one plain yellow band."""
    fine = p.level == 0
    if p.level == 2:
        loft(p, [(y - 0.22, z, 0, 0, x), (y - 0.08, z, 0.058, 0.058, x), (y + 0.20, z, 0.0, 0.0, x)], "olive", None)
        return
    keep, p.level = p.level, 1  # ten sides are enough for so small a thing
    body = [(y - 0.22, z, 0.0, 0.0, x), (y - 0.17, z, 0.036, 0.036, x), (y - 0.09, z, 0.058, 0.058, x), (y + 0.04, z, 0.056, 0.056, x), (y + 0.19, z, 0.018, 0.018, x)]
    if not fine:
        p.level = 2
        body = body[::2] + body[-1:]
    loft(p, body, "olive", None, 0.5)
    if fine:
        loft(p, [(y - 0.115, z, 0.055, 0.055, x), (y - 0.095, z, 0.060, 0.060, x)], "brass", None)
    p.level = keep
    for s in (-1, 1):
        p.sheet2([(x - 0.055, y + 0.10, z - s * 0.055), (x - 0.055, y + 0.22, z - s * 0.055), (x + 0.055, y + 0.22, z + s * 0.055), (x + 0.055, y + 0.10, z + s * 0.055)], "olive", 0.1)


def pod(p, side):
    """Engine through the wing: open mouth with a bullet in it, glowing pipe at the back."""
    x, z = side * 0.56, 0.015
    pick = lambda rows: [(y, z, r, r, x) for y, r, rank in rows if rank >= p.level]
    skin = pick([(-1.02, 0.128, 2), (-0.95, 0.150, 1), (-0.72, 0.172, 2), (-0.30, 0.178, 0), (0.15, 0.172, 2), (0.48, 0.148, 1), (0.72, 0.122, 2)])
    loft(p, skin, start=0.13)
    if p.level < 2:
        loft(p, [(-1.035, z, 0.122, 0.122, x), (-1.02, z, 0.130, 0.130, x), (-0.965, z, 0.149, 0.149, x)] if p.level == 0 else
             [(-1.035, z, 0.122, 0.122, x), (-1.0, z, 0.143, 0.143, x)], "steel", None)
        loft(p, [(-0.84, z, 0.105, 0.105, x), (-1.035, z, 0.122, 0.122, x)], "dark", None)
        lid(p, (-0.84, z, 0.105, 0.105, x), "dark", True)
        loft(p, [(0.68, z, 0.130, 0.130, x), (0.86, z, 0.102, 0.102, x)], "steel", None)
        deep = 0.74 if p.level == 0 else 0.86
        if p.level == 0:
            loft(p, [(0.86, z, 0.102, 0.102, x), (0.74, z, 0.088, 0.088, x)], "dark", None)
        lid(p, (deep, z, 0.088 if p.level == 0 else 0.102, 0.088 if p.level == 0 else 0.102, x), "flame" if p.level == 0 else "dark", False)
        keep, p.level = p.level, p.level + 1
        loft(p, [(-1.06, z, 0, 0, x)] + [(-0.98, z, 0.034, 0.034, x)] * (keep == 0) + [(-0.84, z, 0.052, 0.052, x)], "steel", None)
        p.level = keep
    else:
        lid(p, skin[0], "dark", True)
        lid(p, skin[-1], "dark", False)
    if p.level == 0:  # scoop and drain
        p.box(x - 0.022, -0.52, x + 0.022, -0.36, z + 0.165, z + 0.205, "silver", top="silver")
        p.tube((x, 0.30, z - 0.15), (x, 0.36, z - 0.215), 0.010, "steel", 4, "dark")


def bay(p):
    """Dark box in the belly, doors hanging open, two pairs of bombs low on their racks."""
    y0, y1 = BAY
    half, low, high = 0.155, -0.155, 0.02
    if p.level < 2:
        p.quad([(-half, y1, high), (half, y1, high), (half, y0, high), (-half, y0, high)], "dark", 0.3)
        p.quad([(-half, y0, low), (-half, y0, high), (-half, y1, high), (-half, y1, low)][::-1], "steel", 0.6)
        p.quad([(half, y0, low), (half, y1, low), (half, y1, high), (half, y0, high)][::-1], "steel", 0.6)
        for station, front in (((y0, 0.0, 0.220, 0.222), False), ((y1, 0.004, 0.214, 0.216), True)):  # ends as round as the belly
            rim = spots(station, [a for a in ring(p) if 135 <= a <= 225])  # from right to left
            rim = [(half, station[0], high)] + rim + [(-half, station[0], high)]
            p.poly(rim[::-1] if front else rim, "dark", 0, (-half, half), -0.23, high, 0.2)
    for s in (-1, 1):
        a, b = (s * half, y0 + 0.01, low), (s * half, y1 - 0.01, low)
        c, d = (s * 0.235, y1 - 0.01, low - 0.20), (s * 0.235, y0 + 0.01, low - 0.20)
        p.sheet2([a, d, c, b] if s > 0 else [b, c, d, a], "sky", 0.35, back="steel")
        if p.level == 0:
            for y in (y0 + 0.12, y1 - 0.12):  # door jacks
                p.tube((s * 0.10, y, -0.03), (s * 0.205, y, low - 0.12), 0.009, "steel", 3)
    for y in (-0.27, 0.27):
        for s in (-1, 1):
            bomb(p, s * 0.075, y, -0.205)
            if p.level == 0:
                p.box(s * 0.075 - 0.012, y - 0.10, s * 0.075 + 0.012, y + 0.06, -0.155, 0.02, "steel")


def crew(p):
    """Glass of the nose and of the cockpit, with the pilots' seats faired into the back of the fuselage."""
    fine, shown = p.level == 0, p.level < 2
    glass = [(-1.86, -0.030, 0.0, 0.0), (-1.835, -0.030, 0.055, 0.055), (-1.75, -0.025, 0.110, 0.112), (-1.62, -0.018, 0.152, 0.154), (-1.49, -0.010, 0.177, 0.180)]
    loft(p, glass if fine else glass[::2] if shown else [glass[0], glass[2], glass[4]], "canopy", None, around=2 if fine else 1)
    if fine:
        for k in (2, 3):  # hoops of the frame
            y, z, rx, rz = glass[k]
            loft(p, [(y - 0.010, z, rx + 0.000, rz + 0.000), (y + 0.010, z, rx + 0.009, rz + 0.009)], "steel", None)
    # a long bubble over two in tandem: windscreen, frame, two hoods, then the fairing
    hood = [(-1.33, 0.155, 0.02, 0.02), (-1.20, 0.155, 0.098, 0.145), (-1.02, 0.160, 0.116, 0.182), (-0.80, 0.160, 0.112, 0.176), (-0.64, 0.160, 0.095, 0.142)]
    tail = [(-0.64, 0.160, 0.095, 0.142), (-0.30, 0.160, 0.070, 0.095), (0.25, 0.150, 0.045, 0.055)]
    hood = hood if fine else [hood[0], hood[1], hood[3], hood[4]] if shown else [hood[0], hood[2], hood[4]]
    loft(p, hood, "canopy", None, 0.40)
    loft(p, tail if shown else tail[::2], "silver", None)
    if fine:
        for y, z, rx, rz in (hood[1], hood[3], hood[4]):
            loft(p, [(y - 0.012, z, rx + 0.001, rz + 0.001), (y + 0.012, z, rx + 0.008, rz + 0.008)], "silver", None)
    if shown:  # black paint before the windscreen keeps the sun out of the pilots' eyes
        body = lambda y: (y, 0.0, float(np.interp(y, (-1.49, -1.25), (0.183, 0.208))), float(np.interp(y, (-1.49, -1.25), (0.186, 0.212))))
        for a, b in ((-36, 0), (0, 36)) if not fine else ((-44, -22), (-22, 0), (0, 22), (22, 44)):
            one, two = spots(body(-1.488), (a, b)), spots(body(-1.25), (a, b))
            strake(p, one[0], one[1], two[1], two[0], "night")


def tail(p):
    """Swept fin and tailplane, and the gunner behind them."""
    fine, shown = p.level == 0, p.level < 2
    plane(p, [(0, 0.88, 0.13, 0.80, 0.075), (0, 1.42, 0.72, 0.42, 0.040), (0, 1.55, 0.86, 0.32, 0.024)], True, strips=["silver", "night"])
    if shown:
        plane(p, [(0, 0.34, 0.17, 0.90, 0.030), (0, 1.02, 0.29, 0.30, 0.030)], True)  # fillet before the fin
    for s in (-1, 1):
        plane(p, [(0.02, 1.18, 0.235, 0.50, 0.060), (0.60, 1.52, 0.29, 0.28, 0.030), (0.70, 1.62, 0.30, 0.17, 0.016)], False, s, ["silver", "night"])
        if fine:
            p.tube((s * 0.045, 1.80, 0.055), (s * 0.045, 1.99, 0.055), 0.010, "dark", 5, "dark")
            strake(p, (s * 0.10, 1.575, 0.252), (s * 0.60, 1.725, 0.299), (s * 0.60, 1.737, 0.299), (s * 0.10, 1.590, 0.251))
        elif shown:
            p.tube((s * 0.045, 1.80, 0.055), (s * 0.045, 1.99, 0.055), 0.013, "dark", 3)
    # the gunner's glass over a steel ball mounting
    if shown:
        loft(p, [(1.70, 0.065, 0.088, 0.094), (1.79, 0.060, 0.080, 0.084), (1.86, 0.057, 0.045, 0.050), (1.875, 0.057, 0.0, 0.0)] if fine else
             [(1.70, 0.065, 0.088, 0.094), (1.80, 0.060, 0.076, 0.080), (1.875, 0.057, 0.0, 0.0)], "steel", None)
        loft(p, [(1.50, 0.14, 0.03, 0.03), (1.58, 0.14, 0.060, 0.075), (1.70, 0.12, 0.062, 0.075), (1.76, 0.10, 0.03, 0.03)], "canopy", None, 0.8)


def build(sheet, level):
    p = Part(sheet, level)
    fine, shown = level == 0, level < 2
    body = [(-1.49, -0.010, 0.180, 0.183, 2), (-1.25, 0.0, 0.205, 0.209, 1), (-0.95, 0.0, 0.217, 0.220, 2), (BAY[0], 0.0, 0.220, 0.222, 2),
            (0.0, 0.0, 0.220, 0.222, 0), (BAY[1], 0.004, 0.214, 0.216, 2), (0.85, 0.014, 0.193, 0.196, 0), (1.15, 0.030, 0.160, 0.164, 1),
            (1.45, 0.050, 0.122, 0.127, 0), (1.70, 0.065, 0.090, 0.096, 2)]
    loft(p, [b[:4] for b in body if b[4] >= level], gap=BAY if shown else None)
    if not shown:
        lid(p, body[-1][:4], "dark", False)
    # two dark bands round the tail: the squadron's colour, no more than that
    for y0, y1 in ((0.98, 1.06), (1.12, 1.16)) if fine else ((0.98, 1.10),) if shown else ():
        at = lambda y: (y, *(float(np.interp(y, [b[0] for b in body if b[4] >= level], [b[i] for b in body if b[4] >= level])) + (0.004 if i > 1 else 0) for i in (1, 2, 3)))
        loft(p, [at(y0), at(y1)], "night", "night")
    crew(p)
    bay(p)
    tail(p)
    for s in (-1, 1):
        plane(p, WING if shown else [WING[0], WING[2], WING[3]], False, s, (["silver"] * (2 if shown else 1)) + ["night"])
        pod(p, s)
        if not shown:
            continue
        # gaps of flap and aileron, and the fence that keeps the air from sliding outwards
        for x0, x1 in ((0.76, 1.08), (1.10, 1.50)) if fine else ((0.76, 1.50),):
            strake(p, on_wing(x0, 0.735, s), on_wing(x1, 0.735, s), on_wing(x1, 0.765, s), on_wing(x0, 0.765, s))
        a, b = on_wing(1.09, 0.02, s, 0), on_wing(1.09, 0.80, s, 0)
        top = [(a[0], a[1], a[2] + 0.045), (b[0], b[1], b[2] + 0.030)]
        p.sheet2([a, b, top[1], top[0]], "steel", 0.3)
        if fine:
            strake(p, on_wing(1.09, 0.765, s), on_wing(1.10, 0.765, s), on_wing(1.10, 0.99, s), on_wing(1.09, 0.99, s))
            strake(p, on_wing(0.75, 0.735, s), on_wing(0.76, 0.735, s), on_wing(0.76, 0.99, s), on_wing(0.75, 0.99, s))
            p.tube((s * 1.60, 0.50, 0.113), (s * 1.60, 0.24, 0.113), 0.007, "steel", 3)  # air-speed probes
    if shown:
        # radar blister under the nose, aerials on the back
        p.level = 1 if fine else 2
        loft(p, [(-1.12, -0.19, 0.0, 0.0), (-1.00, -0.20, 0.09, 0.07), (-0.80, -0.20, 0.10, 0.08), (-0.62, -0.19, 0.0, 0.0)], "night", None)
        p.level = level
    if fine:
        plane(p, [(0, -0.12, 0.19, 0.13, 0.014), (0, -0.05, 0.36, 0.07, 0.008)], True)
        p.tube((0, -0.02, 0.35), (0, 1.40, 0.70), 0.0035, "dark", 3)  # wire from the mast to the fin
        p.tube((0.10, -1.50, -0.16), (0.10, -1.72, -0.19), 0.008, "steel", 3)
    return p.done()
