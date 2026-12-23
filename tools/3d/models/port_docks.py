"""The model port_docks, built by tools/3d/docks.py, which also paints its texture.

The pieces below take their own coordinates, so that the other ports can import them.
Lengths run along y and jibs point to -y before the turn (degrees). A piece resets the frame of p.
"""
from docks import *

TIMBER = (0.30, 1.0)


# Shapes

def slab(p, x0, y0, x1, y1, z0, z1, strip, top=None, rows=(0, 1), sides="frbl", offset=0.0):
    """Box without a floor; rows picks a band of the strip for the walls. sides as in Part.box, but those that are drawn."""
    for key, a, b in (("f", (x0, y0), (x1, y0)), ("r", (x1, y0), (x1, y1)), ("b", (x1, y1), (x0, y1)), ("l", (x0, y1), (x0, y0))):
        if key in sides:
            p.panel([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], strip, offset, rows)
    if top != "":
        lane(p, x0, y0, x1, y1, z1, top or strip, (0, 1) if top else rows, offset)


def lane(p, x0, y0, x1, y1, z, strip, rows=(0, 1), offset=0.0):
    """Level face with a band of the strip running along its longer side."""
    ring = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    p.panel(ring if x1 - x0 > y1 - y0 else ring[1:] + ring[:1], strip, offset, rows)


def picture_box(p, x0, y0, x1, y1, z0, z1, strip, count, first=0, top=None, taper=0.0, sides="frbl"):
    """Box with one of the strip's count pictures on each wall, and on the lid if top is left out."""
    low = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    high = [(x0 + taper, y0 + taper, z1), (x1 - taper, y0 + taper, z1), (x1 - taper, y1 - taper, z1), (x0 + taper, y1 - taper, z1)]
    for k, key in enumerate("frbl"):
        if key in sides:
            j = (k + 1) % 4
            p.quad([low[k], low[j], high[j], high[k]], strip, 1 / count, (first + k) / count)
    if top:
        p.panel(high, top)
    else:
        p.quad(high, strip, 1 / count, (first + 4) / count)


def roll(p, a, b, r, sides, strip, r2=None, caps="b", cap=None, around=None, rows=(0, 1), phase=0.0):
    """Round body from a to b. The strip runs along it, or around times round it. caps: ends to close, a and b."""
    a, b = np.array(a, float), np.array(b, float)
    w = (b - a) / np.linalg.norm(b - a)
    u = np.cross((0, 1.0, 0) if abs(w[2]) > 0.95 else (0, 0, 1.0), w)
    u /= np.linalg.norm(u)
    v = np.cross(w, u)
    angles = [2 * math.pi * k / sides + phase for k in range(sides + 1)]
    ring = [u * math.cos(t) + v * math.sin(t) for t in angles]
    r2 = r if r2 is None else r2
    for k in range(sides):
        a0, a1, b0, b1 = a + ring[k] * r, a + ring[k + 1] * r, b + ring[k] * r2, b + ring[k + 1] * r2
        if around:
            p.quad([a0, a1, b1, b0], strip, around / sides, k * around / sides, rows)
        else:
            p.panel([a1, b1, b0, a0], strip, 0, rows)
    for end, centre, size, order in (("a", a, r, -1), ("b", b, r2, 1)):
        if end in caps and size > 0.002:
            turn = angles[:sides][::order]
            points = [centre + (u * math.cos(t) + v * math.sin(t)) * size for t in turn]
            p.face(points, [p.sheet.uv(cap or strip, 0.03 + 0.008 * math.cos(t), 0.5 + 0.35 * math.sin(t)) for t in turn])


def strut(p, a, b, width, strip, width_b=None):
    """Thin three-sided bar for lattices, masts and ropes: 6 triangles."""
    roll(p, a, b, width * 0.6, 3, strip, (width_b or width) * 0.6, caps="", phase=0.5)


def disc(p, x, y, z, r, sides, strip, face, picture=None):
    """Upright disc that looks along face: x, X (-x), y or Y (-y). picture is (k, n) of the strip."""
    points, uvs = [], []
    for k in range(sides):
        t = 2 * math.pi * (k + 0.5) / sides
        c, s = r * math.cos(t), r * math.sin(t)
        points.append({"x": (x, y + c, z + s), "X": (x, y - c, z + s), "y": (x - c, y, z + s), "Y": (x + c, y, z + s)}[face])
        mid, half = ((picture[0] + 0.5) / picture[1], 0.5 / picture[1]) if picture else (0.05, 0.01)
        uvs.append(p.sheet.uv(strip, mid + half * math.cos(t), 0.5 - 0.48 * math.sin(t)))
    p.face(points, uvs)


def plain_roof(p, points, roof):
    """Roof face with the part of its strip that has no painted skylights."""
    a, b, _, d = (np.array(q, float) for q in points)
    p.quad(points, roof, min(max(np.linalg.norm(b - a) * 0.75, 0.04), 1), 0.02, (0.76, 0.96))


def pitched(p, x0, y0, x1, y1, z, ridge, roof, gable=None, eave=0.012, offset=0.0, over=None, plain=False):
    """Pitched roof with its ridge along y; gable names the strip of the triangles at the ends."""
    m, over = (x0 + x1) / 2, eave if over is None else over
    drop = eave * (ridge - z) / (m - x0)
    a, b, c, d = x0 - eave, x1 + eave, y0 - over, y1 + over
    for k, points in enumerate(([(b, c, z - drop), (b, d, z - drop), (m, d, ridge), (m, c, ridge)], [(a, d, z - drop), (a, c, z - drop), (m, c, ridge), (m, d, ridge)])):
        if plain:
            plain_roof(p, points, roof)
        else:
            p.panel(points, roof, offset + 0.37 * k)
    if gable:
        uv, wide = p.sheet.uv, 0.035 if gable == "render" else 0.25
        for y, e, f in ((y0, x0, x1), (y1, x1, x0)):
            p.face([(e, y, z), (f, y, z), (m, y, ridge)], [uv(gable, 0.004, 0.8), uv(gable, 0.004 + wide, 0.8), uv(gable, 0.004 + wide / 2, 0.15)])


def hipped(p, x0, y0, x1, y1, z, ridge, roof, eave=0.008):
    """Hipped roof, ridge along the longer side."""
    x0, y0, x1, y1 = x0 - eave, y0 - eave, x1 + eave, y1 + eave
    h = min(x1 - x0, y1 - y0) / 2
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    a, b = ((mx, y0 + h, ridge), (mx, y1 - h, ridge)) if y1 - y0 >= x1 - x0 else ((x0 + h, my, ridge), (x1 - h, my, ridge))
    f, r, k, l = (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)
    uv, long = p.sheet.uv, 0.75
    along = y1 - y0 >= x1 - x0
    for low, high in (((f, r), (a,) if along else (b, a)), ((r, k), (b, a) if along else (b,)), ((k, l), (b,) if along else (a, b)), ((l, f), (a, b) if along else (a,))):
        axis = 0 if abs(low[0][0] - low[1][0]) > abs(low[0][1] - low[1][1]) else 1
        if high[0] == high[-1] and len(high) > 1:
            high = high[:1]
        points = [*low, *high]
        p.face(points, [uv(roof, q[axis] * long, 0.96 if i < 2 else 0.76) for i, q in enumerate(points)])


# Quay furniture

def bollard(p, level, x, y, z=QUAY, size=0.0075):
    if level == 0:
        roll(p, (x, y, z), (x, y, z + size * 2.2), size * 0.72, 5, "dark", size * 1.15, cap="steel")


def fender(p, x, y, face, wide=0.018, z0=-0.03, z1=0.074, thick=0.009):
    """Timber fender on the quay wall; face is r (+x), l (-x) or f (-y)."""
    h = wide / 2
    box = {"r": (x, y - h, x + thick, y + h), "l": (x - thick, y - h, x, y + h), "f": (x - h, y - thick, x + h, y)}[face]
    slab(p, *box, z0, z1, "timber", "timber", sides={"r": "frb", "l": "fbl", "f": "frl"}[face])


def quay_ladder(p, x, y, face, wide=0.020, z0=-0.05, z1=QUAY + 0.004):
    """Steel ladder on the quay wall; face as in fender."""
    h, d = wide / 2, 0.005
    a, b = {"r": ((x + d, y - h), (x + d, y + h)), "l": ((x - d, y + h), (x - d, y - h)), "f": ((x - h, y - d), (x + h, y - d))}[face]
    p.quad([(*b, z0), (*b, z1), (*a, z1), (*a, z0)], "green", 0.14, 0.822, (0.22, 0.78))


def light_mast(p, level, x, y, high=0.34, turn=0):
    """Lamp post of the quay with two lit heads."""
    if level == 2:
        return
    p.at(x, y, QUAY, turn)
    if level:
        p.bar((0, 0, 0), (0, 0, high), 0.012, "steel")
    else:
        slab(p, -0.010, -0.010, 0.010, 0.010, 0, 0.014, "deck", rows=(0.1, 0.3))
        strut(p, (0, 0, 0.01), (0, 0, high), 0.011, "steel", 0.008)
        strut(p, (-0.045, 0, high - 0.004), (0.045, 0, high - 0.004), 0.007, "steel")
    for a in (-1, 1):
        slab(p, a * 0.045 - 0.013, -0.009, a * 0.045 + 0.013, 0.009, high - 0.014, high, "lamp", "steel")
    p.at()


def stairs(p, x0, x1, y0, y1, z0, z1, steps=5):
    """Landing stairs in a notch of the quay's front (-y); they go down from x0 to x1."""
    wide, rise = (x1 - x0) / steps, (z1 - z0) / (steps + 1)
    for k in range(steps):
        a, z = x0 + k * wide, z1 - (k + 1) * rise
        lane(p, a, y0, a + wide, y1, z, "deck", (0.1, 0.3), k * 0.13)
        p.panel([(a, y0, z), (a, y1, z), (a, y1, z + rise), (a, y0, z + rise)], "quay", 0, (0.0, 0.2))
        p.panel([(a, y0, z0 - rise), (a + wide, y0, z0 - rise), (a + wide, y0, z), (a, y0, z)], "quay", k * 0.02, (0.3, 1))


def lighthouse(p, level, x, y, z=QUAY, high=0.27, r=0.026):
    """Pier head light: banded tower, gallery and a lantern that is lit at night."""
    p.at(x, y, z)
    n = (7, 6, 4)[level]
    if level < 2:
        roll(p, (0, 0, 0), (0, 0, 0.022), r * 1.45, n, "deck", r * 1.35, around=0.3)
    tower, foot = high * 0.74, 0.0 if level == 2 else 0.022
    for i in range(3):
        f, g = i / 3, (i + 1) / 3
        strip, rows = (("house", (0.58, 0.67)), ("hull_red", (0.43, 0.58)))[i % 2]
        roll(p, (0, 0, foot + (tower - foot) * f), (0, 0, foot + (tower - foot) * g), r * (1 - 0.30 * f), n, strip, r * (1 - 0.30 * g), "", around=0.15, rows=rows)
    if level < 2:
        roll(p, (0, 0, tower), (0, 0, tower + 0.008), r * 1.08, n, "steel", r * 1.12, "ab", around=1)
    roll(p, (0, 0, tower), (0, 0, tower + high * 0.17), r * 0.55, n, "lamp", caps="", around=1)
    roll(p, (0, 0, tower + high * 0.17), (0, 0, high), r * 0.74, n, "hull_red", 0.002, "a", around=1, rows=(0.43, 0.58))
    if level == 0:
        for k in range(6):  # gallery rail
            c, s = math.cos(k * math.pi / 3) * r, math.sin(k * math.pi / 3) * r
            c1, s1 = math.cos((k + 1) * math.pi / 3) * r, math.sin((k + 1) * math.pi / 3) * r
            strut(p, (c, s, tower + 0.022), (c1, s1, tower + 0.022), 0.006, "steel")
            if k % 3 == 1:
                strut(p, (c, s, tower + 0.006), (c, s, tower + 0.022), 0.006, "steel")
        p.quad([(-0.008, -r * 1.02, 0.02), (0.008, -r * 1.02, 0.02), (0.008, -r * 0.98, 0.052), (-0.008, -r * 0.98, 0.052)], "render", 0.02, 0.0535, (0.45, 1))
    p.at()


# Cranes

def crane_top(p, level, z, colour="ochre", rise=52, reach=0.42, hook=0.24, load="crate"):
    """Slewing part of a crane in the current frame: house, cab, A-frame, lattice jib to -y, rope and load.
    load is crate, sacks, grab or None."""
    a = math.radians(rise)
    foot, d, n = np.array((0, -0.045, z + 0.028)), np.array((0, -math.cos(a), math.sin(a))), np.array((0, math.sin(a), math.cos(a)))
    tip, peak, side = foot + d * reach, np.array((0, 0.035, z + 0.18)), np.array((1.0, 0, 0))
    if level:
        slab(p, -0.038, -0.050, 0.038, 0.080, z, z + 0.072, colour, "steel")
        p.bar(foot, tip, 0.036, "lattice" if level == 1 else colour, width_b=0.018)
        if level == 1:
            p.bar((0, 0.065, z + 0.06), peak, 0.016, colour)
            p.bar((0, -0.03, z + 0.06), peak, 0.016, colour)
            p.bar(peak, foot + d * reach * 0.9, 0.012, colour)
            slab(p, 0.038, -0.07, 0.062, -0.025, z + 0.014, z + 0.06, "cab", "steel")
            slab(p, -0.034, 0.080, 0.034, 0.108, z + 0.004, z + 0.05, "deck", rows=(0.1, 0.4))
        return
    slab(p, -0.036, -0.056, 0.036, 0.082, z, z + 0.012, colour)
    slab(p, -0.033, -0.022, 0.033, 0.078, z + 0.012, z + 0.058, colour, "", sides="frbl")
    pitched(p, -0.033, -0.022, 0.033, 0.078, z + 0.058, z + 0.074, "roof_grey", "iron", 0.004, plain=True)
    for s, key in ((1, "r"), (-1, "l")):  # windows of the machinery house
        ring = [(s * 0.0345, y, h) for y, h in ((0.02, z + 0.030), (0.062, z + 0.030), (0.062, z + 0.048), (0.02, z + 0.048))]
        p.quad(ring if s > 0 else [ring[1], ring[0], ring[3], ring[2]], "cab", 1 / 16, 0.25)
    slab(p, -0.034, 0.078, 0.034, 0.106, z + 0.002, z + 0.046, "deck", rows=(0.1, 0.4))  # counterweight
    slab(p, 0.036, -0.074, 0.062, -0.030, z + 0.004, z + 0.024, colour, "")  # cab
    picture_box(p, 0.036, -0.078, 0.062, -0.030, z + 0.024, z + 0.050, "cab", 32, 7, "steel")
    for s in (-1, 1):
        strut(p, (s * 0.030, -0.030, z + 0.012), peak + side * s * 0.008, 0.010, colour)
        strut(p, (s * 0.028, 0.070, z + 0.058), peak + side * s * 0.008, 0.009, colour)
    strut(p, peak - side * 0.016, peak + side * 0.016, 0.014, "dark")

    def low(u, s):
        return foot + d * reach * u + side * s * (0.024 - 0.017 * u)

    def top(u):
        return foot + d * reach * u + n * (0.040 * min(u / 0.28, 1) - 0.030 * max(u - 0.28, 0) / 0.72)

    for s in (-1, 1):
        strut(p, low(0, s), low(1, s), 0.0085, colour, 0.007)
    strut(p, low(0, 0), top(0.28), 0.009, colour)
    strut(p, top(0.28), top(1), 0.009, colour, 0.007)
    marks = (0.10, 0.28, 0.47, 0.65, 0.82, 0.97)
    for k, (u, w) in enumerate(zip(marks, marks[1:])):
        for s in (-1, 1):
            strut(p, low(u, s) if k % 2 else top(u), top(w) if k % 2 else low(w, s), 0.0062, colour)
        if k % 2 == 0:
            strut(p, low(u, 1), low(w, -1), 0.0062, colour)
    strut(p, peak, top(0.66), 0.009, colour)  # luffing link and hoisting rope
    strut(p, peak + n * 0.006, tip + n * 0.012, 0.006, "dark")
    roll(p, tip - side * 0.010, tip + side * 0.010, 0.011, 5, "dark", caps="ab")
    y, h = tip[1] - 0.008, tip[2] - hook
    strut(p, (0, y, tip[2]), (0, y, h), 0.006, "dark")
    slab(p, -0.006, y - 0.008, 0.006, y + 0.008, h - 0.012, h + 0.006, "hazard")
    if load == "grab":
        for s in (-1, 1):
            p.panel([(s * 0.012, y - 0.014, h - 0.040), (s * 0.012, y + 0.014, h - 0.040), (s * 0.020, y + 0.014, h - 0.012), (s * 0.020, y - 0.014, h - 0.012)][::s], "dark")
        slab(p, -0.020, y - 0.014, 0.020, y + 0.014, h - 0.024, h - 0.010, "dark")
    elif load:
        for s in (-1, 1):
            strut(p, (0, y, h - 0.010), (s * 0.017, y - s * 0.013, h - 0.030), 0.006, "rope")
        picture_box(p, -0.021, y - 0.017, 0.021, y + 0.017, h - 0.062, h - 0.029, "pallets" if load == "sacks" else "crate", 20, 3, "timber" if load == "sacks" else None)


def quay_crane(p, level, x, y, turn, colour="ochre", rise=52, reach=0.42, hook=0.24, load="crate", gauge=0.080):
    """Level-luffing portal crane; gauge is the distance of its two rails from x. A wagon passes below."""
    base = QUAY + 0.165
    p.at(x, y)
    if level == 2:
        for a in (-1, 1):
            p.bar((a * gauge, a * 0.05, QUAY), (a * 0.050, a * 0.04, base), 0.026, colour)
    else:
        for a in (-1, 1):
            for b in (-1, 1):
                p.bar((a * gauge, b * 0.060, QUAY + (0.014 if level == 0 else 0)), (a * 0.052, b * 0.042, base), 0.018, colour, width_b=0.022)
            if level == 0:
                slab(p, a * gauge - 0.011, -0.086, a * gauge + 0.011, 0.086, QUAY + 0.012, QUAY + 0.028, colour)
                slab(p, a * gauge - 0.008, -0.080, a * gauge + 0.008, 0.080, QUAY, QUAY + 0.013, "dark", "")
                strut(p, (a * 0.070, -0.054, QUAY + 0.07), (a * 0.054, 0.043, base - 0.01), 0.008, colour)
    slab(p, -0.066, -0.056, 0.066, 0.056, base - 0.012, base + 0.012, colour, "steel")
    z = base + 0.012
    if level == 0:
        roll(p, (0, 0, z), (0, 0, z + 0.015), 0.036, 8, "dark", caps="")
    p.at(x, y, 0, turn)
    crane_top(p, level, z + 0.014 if level == 0 else z, colour, rise, reach, hook, load)
    p.at()


# Rolling stock and lorries

def wheels(p, half, ys, z, r, strip="dark", hub=None):
    for y in ys:
        for s, face in ((1, "x"), (-1, "X")):
            disc(p, s * half, y, z + r, r, 6, strip, face, hub)


def wagon(p, level, x, y, kind="van", strip="box_red", turn=0, z=QUAY, long=0.150, load="coal"):
    """Two-axled goods wagon: van, open (with load coal, crate or None), flat (timber) or tank."""
    p.at(x, y, z, turn)
    h, w = long / 2, 0.027
    if level == 2:
        slab(p, -w, -h, w, h, 0.0, 0.066, strip)
        return p.at()
    floor = 0.022
    if level == 0:
        slab(p, -0.018, -h - 0.004, 0.018, h + 0.004, 0.012, floor, "dark", "")
        wheels(p, 0.0215, (-h * 0.58, h * 0.58), 0.001, 0.0115)
    if kind == "van":
        slab(p, -w, -h, w, h, floor if level == 0 else 0.004, 0.060, strip, "", (0.12, 0.86))
        pitched(p, -w, -h, w, h, 0.060, 0.070, "roof_grey", "iron", 0.002, plain=True)
        if level == 0:
            for s in (-1, 1):
                x0, x1 = sorted((s * w, s * (w + 0.003)))
                slab(p, x0, -0.020, x1, 0.020, floor + 0.001, 0.057, "crate", "", sides="frb" if s > 0 else "fbl")
    elif kind == "tank":
        roll(p, (0, -h + 0.008, 0.044), (0, h - 0.008, 0.044), 0.023, 8 if level == 0 else 5, "stained", caps="ab")
        if level == 0:
            slab(p, -w, -h, w, h, floor - 0.004, floor, "dark")
            roll(p, (0, 0, 0.062), (0, 0, 0.074), 0.008, 5, "steel")
    else:
        high = 0.046 if kind == "open" else floor + 0.006
        slab(p, -w, -h, w, h, floor if level == 0 else 0.004, high, strip, "coal" if load == "coal" and kind == "open" else "timber", (0.12, 0.86))
        if kind == "flat":
            timber_stack(p, None, None, 0.040, long * 0.88, 0.026, high, level)
        elif load == "coal" and level == 0:
            heap(p, None, None, 0.023, h * 0.92, 0.016, "coal", high)
        elif load == "crate" and level == 0:
            for k, (a, s) in enumerate(((-0.045, 0.032), (-0.004, 0.036), (0.040, 0.030))):
                picture_box(p, -s / 2, a - s / 2, s / 2, a + s / 2, high, high + s * 0.75, "crate", 20, k * 5)
    p.at()


def shunter(p, level, x, y, turn=0, strip="box_green", z=QUAY):
    """Small tank engine with side tanks; the chimney is at -y."""
    p.at(x, y, z, turn)
    if level == 2:
        slab(p, -0.027, -0.075, 0.027, 0.075, 0, 0.075, "dark")
        return p.at()
    slab(p, -0.027, -0.078, 0.027, 0.078, 0.016 if level == 0 else 0.002, 0.026, "hull_red", "dark", (0.43, 0.58))
    roll(p, (0, 0.03, 0.050), (0, -0.068, 0.050), 0.019, 8 if level == 0 else 5, "dark", cap="steel")
    slab(p, -0.027, 0.028, 0.027, 0.070, 0.026, 0.074, strip, "" if level == 0 else "dark", (0.12, 0.86))  # cab
    if level == 0:
        pitched(p, -0.027, 0.028, 0.027, 0.070, 0.074, 0.083, "dark", "iron", 0.004)
        for s in (-1, 1):  # side tanks, windows
            x0, x1 = sorted((s * 0.016, s * 0.0265))
            slab(p, x0, -0.040, x1, 0.028, 0.026, 0.054, strip, "steel", (0.12, 0.86), "frl")
            ring = [(s * 0.028, 0.036, 0.054), (s * 0.028, 0.062, 0.054), (s * 0.028, 0.062, 0.069), (s * 0.028, 0.036, 0.069)]
            p.quad(ring if s > 0 else [ring[1], ring[0], ring[3], ring[2]], "cab", 1 / 32, 0.25)
        roll(p, (0, -0.054, 0.066), (0, -0.054, 0.092), 0.0065, 6, "dark", 0.0085)
        roll(p, (0, -0.012, 0.066), (0, -0.012, 0.078), 0.009, 6, "ochre", 0.005)
        slab(p, -0.024, -0.083, 0.024, -0.078, 0.014, 0.024, "hazard")
        wheels(p, 0.0235, (-0.046, -0.002, 0.042), 0.001, 0.0145)
    p.at()


def lorry_1950(p, level, x, y, turn, strip="box_green", load="sacks", z=QUAY):
    """Bonneted lorry, front at -y. load is sacks, crate, coal, tilt (canvas) or None."""
    if level == 2:
        return
    p.at(x, y, z, turn)
    if level:
        slab(p, -0.021, -0.045, 0.021, 0.062, 0.004, 0.046, strip)
        slab(p, -0.018, -0.080, 0.018, -0.045, 0.004, 0.030, strip)
        return p.at()
    slab(p, -0.013, -0.074, 0.013, 0.058, 0.009, 0.016, "dark", "")
    p.panel([(-0.011, -0.079, 0.012), (0.011, -0.079, 0.012), (0.010, -0.077, 0.030), (-0.010, -0.077, 0.030)], "dark")  # radiator
    slab(p, -0.012, -0.0765, 0.012, -0.046, 0.014, 0.031, strip, rows=(0.15, 0.85), sides="frl")
    for s in (-1, 1):  # wings
        slab(p, s * 0.0155 - 0.0045, -0.075, s * 0.0155 + 0.0045, -0.048, 0.014, 0.0205, "dark")
    slab(p, -0.019, -0.046, 0.019, -0.018, 0.012, 0.030, strip, "", (0.15, 0.85))
    picture_box(p, -0.019, -0.046, 0.019, -0.018, 0.030, 0.046, "cab", 32, 11, strip, 0.0015)
    slab(p, -0.022, -0.014, 0.022, 0.064, 0.016, 0.030, strip, "timber", (0.15, 0.85))
    if load == "tilt":
        slab(p, -0.021, -0.013, 0.021, 0.063, 0.030, 0.052, "stained", "")
        pitched(p, -0.021, -0.013, 0.021, 0.063, 0.052, 0.061, "stained", "stained", 0.001)
    elif load == "coal":
        heap(p, 0, 0.025, 0.020, 0.036, 0.018, "coal", 0.030, local=True)
    elif load:
        for k in range(2):
            picture_box(p, -0.018, -0.010 + k * 0.037, 0.018, 0.023 + k * 0.036, 0.030, 0.052 - k * 0.006, "pallets" if load == "sacks" else "crate", 20, k * 5, None if load == "crate" else "timber")
    wheels(p, 0.0205, (-0.060, 0.036), 0.0, 0.0115)
    p.at()


# Goods on the quay

def crates(p, level, x, y, turn, spec, z=QUAY):
    """Cases in a group: spec is a list of (dx, dy, dz, size x, size y, height)."""
    p.at(x, y, z, turn)
    for k, (a, b, c, w, d, h) in enumerate(spec):
        picture_box(p, a - w / 2, b - d / 2, a + w / 2, b + d / 2, c, c + h, "crate", 20, k * 3)
    p.at()


def sacks(p, level, x, y, turn=0, wide=0.05, long=0.07, high=0.04, first=0, z=QUAY):
    """Pallet load of sacks or cartons; first picks the pictures (0 to 19)."""
    p.at(x, y, z, turn)
    picture_box(p, -wide / 2, -long / 2, wide / 2, long / 2, 0, high, "pallets", 20, first, "pallets" if level else None, 0.0 if level else 0.004)
    p.at()


def barrels(p, level, x, y, turn, spots, strip="steel", r=0.011, high=0.030, z=QUAY):
    """Upright barrels at the (dx, dy) of spots; strip timber makes them wooden."""
    p.at(x, y, z, turn)
    if level == 0:
        for a, b in spots:
            roll(p, (a, b, 0), (a, b, high), r, 6, strip, cap="timber" if strip == "timber" else strip, around=0.15 if strip == "timber" else 0.2, rows=(0.1, 0.9), phase=0.3)
    else:
        xs, ys = [s[0] for s in spots], [s[1] for s in spots]
        slab(p, min(xs) - r, min(ys) - r, max(xs) + r, max(ys) + r, 0, high, strip)
    p.at()


def timber_stack(p, x, y, wide, long, high, z=QUAY, level=0, turn=0):
    """Sawn timber along y, in two bundles. With x None it lies in the current frame."""
    if x is not None:
        p.at(x, y, 0, turn)
    parts = ((0, 0.5, 0), (0.52, 1, 0.003)) if level == 0 else ((0, 1, 0),)
    for f, g, inset in parts:
        a, b, z0, z1 = wide / 2 - inset, long / 2 - inset * 2, z + high * f, z + high * g
        for s in (-1, 1):  # boards show along the pile
            ring = [(s * a, s * b, z0), (s * a, s * b, z1), (s * a, -s * b, z1), (s * a, -s * b, z0)]
            p.quad(ring, "timber", 4 / 64, 0.1, TIMBER)
            p.quad([(-s * a, s * b, z0), (-s * a, s * b, z1), (s * a, s * b, z1), (s * a, s * b, z0)], "crate", 0.02, 0.012, (0.35, 0.6))
        if g == 1:
            p.quad([(a, -b, z1), (a, b, z1), (-a, b, z1), (-a, -b, z1)][1:] + [(a, -b, z1)], "timber", 5 / 64, 0.4, TIMBER)
    if x is not None:
        p.at()


def heap(p, x, y, rx, ry, high, strip="coal", z=QUAY, sides=7, local=False):
    """Uneven heap. With x None it lies at the origin of the current frame, with local at x, y of it."""
    if x is None:
        x = y = 0
    elif not local:
        p.at()
    uv, rings = p.sheet.uv, []
    for f, h in ((1, 0), (0.55, 0.72)):
        rings.append([(x + rx * f * math.cos(t) * (1 + 0.10 * math.sin(3.7 * k)), y + ry * f * math.sin(t) * (1 + 0.08 * math.cos(2.9 * k)), z + high * h * (1 + 0.14 * math.sin(k * 2.3)))
                      for k, t in ((k, 2 * math.pi * k / sides) for k in range(sides))])
    size = p.sheet.strips[strip][1] / p.sheet.size * 1.3
    for k in range(sides):
        j = (k + 1) % sides
        s = k * size
        p.face([rings[0][k], rings[0][j], rings[1][j], rings[1][k]], [uv(strip, s, 1), uv(strip, s + size, 1), uv(strip, s + size * 0.8, 0.3), uv(strip, s + size * 0.2, 0.3)])
        p.face([rings[1][k], rings[1][j], (x, y, z + high)], [uv(strip, s, 1), uv(strip, s + size, 1), uv(strip, s + size / 2, 0.2)])


# Buildings

def ventilator(p, x, y, z, high=0.034, r=0.010):
    roll(p, (x, y, z), (x, y, z + high), r * 0.75, 5, "steel", caps="", around=0.1)
    roll(p, (x, y, z + high * 0.8), (x, y, z + high * 1.3), r * 1.5, 5, "steel", 0.002, "", around=0.1)


def transit_shed(p, level, x0, y0, x1, y1, high=0.125, rise=0.055, wall="shed", roof="roof", bays=None, monitor=True, z=QUAY):
    """Shed along y. Its bank, sliding doors and canopy are on the +x side. bays: arches of a brick wall per long side."""
    p.at()
    eave, ridge, m = z + high, z + high + rise, (x0 + x1) / 2
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        if bays:
            count = bays if a[0] == b[0] else max(round(bays * (x1 - x0) / (y1 - y0)), 1)
            p.quad([(*a, z), (*b, z), (*b, eave), (*a, eave)], wall, count / 16, 0.0)
        else:
            p.wall_of(a, b, z, eave, wall)
    pitched(p, x0, y0, x1, y1, eave, ridge, roof, "render" if bays else "iron", over=0.006, plain=not monitor)

    def slope(x):
        return ridge - (ridge - eave) * abs(x - m) / (m - x0)

    if monitor and level < 2:  # glazed lantern on the ridge
        a, b, w = y0 + 0.07, y1 - 0.07, 0.030
        for s, (c, d) in ((1, (a, b)), (-1, (b, a))):
            p.panel([(m + s * w, c, slope(m + w) - 0.004), (m + s * w, d, slope(m + w) - 0.004), (m + s * w, d, ridge + 0.020), (m + s * w, c, ridge + 0.020)], "glass", 0, (0, 1))
        pitched(p, m - w, a, m + w, b, ridge + 0.020, ridge + 0.034, roof, None, 0.006)
        for y, s in ((a, 1), (b, -1)):
            p.panel([(m - s * w, y, slope(m + w) - 0.004), (m + s * w, y, slope(m + w) - 0.004), (m + s * w, y, ridge + 0.020), (m - s * w, y, ridge + 0.020)], "iron")
            p.face([(m - s * w, y, ridge + 0.020), (m + s * w, y, ridge + 0.020), (m, y, ridge + 0.034)], [p.sheet.uv("iron", u, t) for u, t in ((0, 1), (0.1, 1), (0.05, 0.4))])
    if level == 2:
        return
    slab(p, x1, y0 + 0.02, x1 + 0.034, y1 - 0.02, z, z + 0.020, "quay", "deck", (0.0, 0.5), "frb")  # loading bank
    top = z + 0.088
    p.panel([(x1 + 0.042, y0 + 0.02, top - 0.010), (x1 + 0.042, y1 - 0.02, top - 0.010), (x1, y1 - 0.02, top + 0.004), (x1, y0 + 0.02, top + 0.004)], "iron")
    if level:
        return
    p.panel([(x1, y1 - 0.02, top + 0.002), (x1 + 0.042, y1 - 0.02, top - 0.012), (x1 + 0.042, y0 + 0.02, top - 0.012), (x1, y0 + 0.02, top + 0.002)], "dark")
    slab(p, x1 + 0.039, y0 + 0.02, x1 + 0.044, y1 - 0.02, top - 0.018, top - 0.008, "steel", sides="frbl")
    drop = 0.012 * rise / (m - x0)
    for x in (x0 - 0.014, x1 + 0.014):  # gutters
        slab(p, x - 0.005, y0 - 0.006, x + 0.005, y1 + 0.006, eave - drop - 0.009, eave - drop + 0.001, "steel", sides="fbl" if x < m else "frb")
    count = max(round((y1 - y0) / 0.19), 1)
    for k in range(count):
        y = y0 + (y1 - y0) * (k + 0.5) / count
        strut(p, (x1, y - 0.075, z + 0.05), (x1 + 0.038, y - 0.075, top - 0.012), 0.007, "steel")
        if bays:  # opening with a leaf slid aside
            a = y - 0.036
            p.panel([(x1 + 0.002, a, z + 0.02), (x1 + 0.002, a + 0.068, z + 0.02), (x1 + 0.002, a + 0.068, z + 0.074), (x1 + 0.002, a, z + 0.074)], "dark")
            a += (0.034, 0.012, 0.0)[k % 3]
            p.quad([(x1 + 0.006, a, z + 0.02), (x1 + 0.006, a + 0.056, z + 0.02), (x1 + 0.006, a + 0.056, z + 0.077), (x1 + 0.006, a, z + 0.077)], "shed", 68 / 1024, 34 / 1024, (28 / 66, 0.99))
        if monitor and k % 2 == 0:
            ventilator(p, m - (m - x0) * 0.55, y, slope(m - (m - x0) * 0.55) - 0.006)
        elif not monitor and k:
            ventilator(p, m, y - (y1 - y0) / count / 2, ridge - 0.006)
        if not monitor:  # raised skylights on both slopes
            for s in (-1, 1):
                a, b, w = m + s * (m - x0) * 0.24, m + s * (m - x0) * 0.72, 0.034
                ring = [(b, y - s * w, slope(b) + 0.010), (b, y + s * w, slope(b) + 0.010), (a, y + s * w, slope(a) - 0.0005), (a, y - s * w, slope(a) - 0.0005)]
                ring = ring if s > 0 else [ring[1], ring[0], ring[3], ring[2]]
                p.panel(ring, "glass")
                for i in (0, 1, 3):
                    c, d = ring[i], ring[(i + 1) % 4]
                    p.panel([(*c[:2], c[2] - 0.014), (*d[:2], d[2] - 0.014), d, c], "steel")
    for y in (y0 - 0.001, y1 + 0.001):  # door in the end wall
        s = 1 if y < y1 else -1
        p.quad([(m - s * 0.04, y - s * 0.004, z), (m + s * 0.04, y - s * 0.004, z), (m + s * 0.04, y - s * 0.004, z + 0.07), (m - s * 0.04, y - s * 0.004, z + 0.07)], "shed", 68 / 1024, 34 / 1024, (28 / 66, 0.94))


def hoist_warehouse(p, level, x0, y0, x1, y1, storeys=3, step=0.085, bays=(3, 3), z=QUAY):
    """Brick warehouse with a hipped roof; loading doors and hoists on the +x side. bays: arches along x and y."""
    p.at()
    eave, ridge = z + storeys * step, z + storeys * step + 0.055
    for i in range(storeys):
        a, b = z + i * step, z + (i + 1) * step
        for c, d, n in (((x0, y0), (x1, y0), bays[0]), ((x1, y0), (x1, y1), bays[1]), ((x1, y1), (x0, y1), bays[0]), ((x0, y1), (x0, y0), bays[1])):
            p.quad([(*c, a), (*d, a), (*d, b), (*c, b)], "brick", n / 16, (i * 5 + n) / 16)
    if level < 2:  # cornice
        slab(p, x0 - 0.008, y0 - 0.008, x1 + 0.008, y1 + 0.008, eave - 0.004, eave + 0.012, "quay", "deck", (0.0, 0.15))
        eave += 0.012
    hipped(p, x0, y0, x1, y1, eave, ridge, "roof_grey", 0.0)
    if level == 2:
        return
    n = 2
    for k in range(n):
        y = y0 + (y1 - y0) * (1 + 2 * k) / (2 * n)
        slab(p, x1 - 0.06, y - 0.026, x1 + 0.030, y + 0.026, eave - 0.052, eave + 0.012, "timber", "", (0.3, 1), "frb")  # hoist housing
        rise = eave + 0.030
        for s in (-1, 1):
            low, high = y + s * 0.032, eave + 0.008
            ring = [(x1 - 0.10, y, rise), (x1 + 0.036, y, rise), (x1 + 0.036, low, high), (x1 - 0.10, low, high)]
            plain_roof(p, [ring[2], ring[3], ring[0], ring[1]] if s > 0 else ring[::-1], "roof")
        p.face([(x1 + 0.030, y - 0.026, eave + 0.012), (x1 + 0.030, y + 0.026, eave + 0.012), (x1 + 0.030, y, rise)], [p.sheet.uv("timber", u, t) for u, t in ((0.1, 1), (0.15, 1), (0.125, 0.4))])
        if level:
            continue
        p.panel([(x1 - 0.002, y + 0.026, eave - 0.052), (x1 + 0.030, y + 0.026, eave - 0.052), (x1 + 0.030, y - 0.026, eave - 0.052), (x1 - 0.002, y - 0.026, eave - 0.052)], "dark")
        for i in range(storeys - 1):  # doors above each other, with a sill to land on
            h = z + i * step
            p.quad([(x1 + 0.005, y - 0.020, h + 0.004), (x1 + 0.005, y + 0.020, h + 0.004), (x1 + 0.005, y + 0.020, h + 0.056), (x1 + 0.005, y - 0.020, h + 0.056)], "shed", 34 / 1024, (34 + 204.8 * i) / 1024, (28 / 66, 0.94))
            slab(p, x1, y - 0.026, x1 + 0.014, y + 0.026, h, h + 0.006, "deck", rows=(0.1, 0.3), sides="frb")
        hang = z + (0.075, 0.13)[k]
        strut(p, (x1 + 0.022, y, eave - 0.05), (x1 + 0.022, y, hang + 0.028), 0.006, "dark")
        picture_box(p, x1 + 0.010, y - 0.014, x1 + 0.034, y + 0.014, hang, hang + 0.028, "pallets", 20, k * 4, "timber", 0.003)
    if level == 0:
        ventilator(p, (x0 + x1) / 2, (y0 + y1) / 2, ridge - 0.008)
        for x, y in ((x0 - 0.004, y0 + 0.02), (x0 - 0.004, y1 - 0.02)):
            strut(p, (x, y, z), (x, y, eave - 0.014), 0.008, "steel")


def cells(p, a, b, z0, z1, pattern, first=0):
    """Plastered wall from pictures of the strip render: b(lank), d(oor), w(indow)."""
    a, b = np.array(a, float), np.array(b, float)
    for k, key in enumerate(pattern):
        c, d = a + (b - a) * k / len(pattern), a + (b - a) * (k + 1) / len(pattern)
        p.quad([(*c, z0), (*d, z0), (*d, z1), (*c, z1)], "render", 1 / 24, (3 * ((k + first) % 8) + "bdw".index(key)) / 24)


def harbour_office(p, level, x0, y0, x1, y1, storey=0.068, z=QUAY):
    """Two storeys with a hipped roof, clock turret (lit dials) and signal mast; the door is on the +x side."""
    p.at()
    top, m, n = z + 2 * storey, (x0 + x1) / 2, (y0 + y1) / 2
    if level == 2:
        slab(p, x0, y0, x1, y1, z, top, "render", "", offset=2 / 24)
    else:
        for i in range(2):
            a, b = z + i * storey, z + (i + 1) * storey
            cells(p, (x0, y0), (x1, y0), a, b, "wwww", i * 3)
            cells(p, (x1, y0), (x1, y1), a, b, ("wdw", "www")[i], i + 2)
            cells(p, (x1, y1), (x0, y1), a, b, "wbww", i + 4)
            cells(p, (x0, y1), (x0, y0), a, b, "wbw", i + 5)
    if level == 0:
        slab(p, x0 - 0.008, y0 - 0.008, x1 + 0.008, y1 + 0.008, top - 0.004, top + 0.003, "house", "steel", (0.70, 0.77))
    hipped(p, x0, y0, x1, y1, top + (0 if level else 0.003), top + 0.040, "roof", 0.006 if level else 0.004)
    if level == 2:
        return
    t, h = 0.024, top + 0.105  # turret
    slab(p, m - t, n - t, m + t, n + t, top + 0.012, h, "house", "", (0.58, 0.67))
    if level == 0:
        slab(p, m - t - 0.004, n - t - 0.004, m + t + 0.004, n + t + 0.004, h - 0.004, h + 0.003, "steel")
    for face, a, b in (("x", 1, 0), ("X", -1, 0), ("y", 0, 1), ("Y", 0, -1)):
        c = t + 0.004
        if level:
            disc(p, m + a * c, n + b * c, h - 0.024, 0.018, 6, "lamp", face)
        else:
            disc(p, m + a * (c - 0.002), n + b * (c - 0.002), h - 0.024, 0.0195, 8, "dark", face)
            disc(p, m + a * c, n + b * c, h - 0.024, 0.0165, 8, "lamp", face)
            for hand in (((-0.0015, -0.0015), (0.010, 0.003), (0.010, 0.006), (-0.0015, 0.0015)), ((0.0015, 0), (-0.0005, 0.014), (-0.0035, 0.014), (-0.0015, 0))):
                p.panel([(m + a * (c + 0.002) - b * s, n + b * (c + 0.002) + a * s, h - 0.024 + e) for s, e in hand], "dark")
    p.at(m, n)
    roll(p, (0, 0, h + (0.003 if level == 0 else 0)), (0, 0, h + 0.042), t * 1.55, 4, "green", 0.002, "", phase=math.pi / 4, around=0.4)
    p.at()
    if level == 0:
        strut(p, (m, n, h + 0.038), (m, n, h + 0.062), 0.006, "ochre")
        slab(p, x1, n - 0.020, x1 + 0.024, n + 0.020, z, z + 0.007, "deck", rows=(0.1, 0.3), sides="frb")
        slab(p, x1, n - 0.022, x1 + 0.026, n + 0.022, z + 0.050, z + 0.055, "steel", sides="frb")


def signal_mast(p, level, x, y, high=0.36, z=QUAY):
    """Mast with a yard, gaff and storm signals."""
    if level:
        return
    p.at(x, y, z)
    roll(p, (0, 0, 0), (0, 0, high * 0.62), 0.007, 5, "house", 0.005, rows=(0.58, 0.67))
    strut(p, (0.006, 0, high * 0.55), (0.006, 0, high), 0.008, "ochre", 0.006)
    strut(p, (0, -0.060, high * 0.72), (0, 0.060, high * 0.72), 0.007, "ochre")
    for s in (-1, 1):
        strut(p, (0, s * 0.056, high * 0.72), (0, s * 0.012, 0.0), 0.006, "dark")
    for y, h, r0, r1 in ((-0.045, 0.60, 0.011, 0.002), (0.045, 0.60, 0.002, 0.011)):
        roll(p, (0, y, high * h), (0, y, high * h + 0.020), r0, 5, "dark", r1, "ab")
    p.at()


# Ships; they lie in the current frame, bow at -y, waterline at z = 0

COASTER = ((0, 0.42, 0.045, 0.10), (0.035, 0.78, 0.07, 0.50), (0.12, 1, 0.14, 0.94), (0.30, 1, 0.30, 1), (0.72, 1, 0.71, 1), (0.84, 0.90, 0.82, 0.70), (0.93, 0.62, 0.90, 0.34), (1, 0.05, 0.955, 0.02))
TUG = ((0, 0.50, 0.05, 0.30), (0.06, 0.84, 0.10, 0.72), (0.22, 1, 0.24, 0.94), (0.66, 1, 0.66, 0.96), (0.86, 0.74, 0.84, 0.50), (1, 0.08, 0.95, 0.03))


def shaped_hull(p, level, long, wide, high, strip, deck, stations, sheer=0.03, bulwark=0.014, raised=(0, 99), line=0.60, draught=-0.07):
    """Hull with flare, sheer and bulwarks. stations: (place of the deck edge from stern 0 to bow 1, its share of
    the width, place and share of the waterline). Before raised[0] and from raised[1] on (stations) the deck lies at rail height."""
    if level == 2:
        stations = [stations[k] for k in (0, len(stations) // 3, len(stations) - 3, len(stations) - 1)]
    rows, uv = [], p.sheet.uv
    scale = p.sheet.strips[strip][1] * line / (p.sheet.size * high)
    for t, w, tw, ww in stations:
        z = high + sheer * max(0, (t - 0.5) / 0.5) ** 2 + sheer * 0.4 * max(0, (0.3 - t) / 0.3) ** 2
        rows.append(((long / 2 - t * long, wide / 2 * w, z), (long / 2 - tw * long, wide / 2 * ww, 0.0), (long / 2 - tw * long, wide / 2 * ww * 0.8, draught)))
    for i, (a, b) in enumerate(zip(rows, rows[1:])):  # b lies nearer the bow
        for (hi, lo, t0, t1) in ((0, 1, 0, line), (1, 2, line, 1)):
            for s in (1, -1):
                ring = [b[lo], a[lo], a[hi], b[hi]]
                points = [(s * w, y, z) for y, w, z in ring]
                marks = [uv(strip, -q[0] * scale, t) for q, t in zip(ring, (t1, t1, t0, t0))]
                p.face(points if s > 0 else points[::-1], marks if s > 0 else marks[::-1])
        flat = level == 2 or i < raised[0] or i >= raised[1]
        sink, inset = (0.001, 0.0) if flat else (bulwark, 0.004)
        (ya, wa, za), (yb, wb, zb) = a[0], b[0]
        ia, ib = max(wa - inset, 0.001), max(wb - inset, 0.001)
        p.panel([(ib, yb, zb - sink), (ia, ya, za - sink), (-ia, ya, za - sink), (-ib, yb, zb - sink)], deck, i * 0.17)
        if not flat:
            for s in (1, -1):
                ring = [(s * ia, ya, za - sink), (s * ib, yb, zb - sink), (s * wb, yb, zb), (s * wa, ya, za)]
                p.panel(ring if s > 0 else [ring[1], ring[0], ring[3], ring[2]], "dark")
            for y, w, z, s, there in ((ya, ia, za, 1, i == raised[0]), (yb, ib, zb, -1, i == raised[1] - 1)):  # bulkheads
                if there:
                    p.panel([(-s * w, y, z - sink), (s * w, y, z - sink), (s * w, y, z), (-s * w, y, z)], "house", 0, (0.7, 0.78))
    a = rows[0]
    for hi, lo, t0, t1 in ((0, 1, 0, line), (1, 2, line, 1)):
        p.panel([(a[lo][1], a[lo][0], a[lo][2]), (-a[lo][1], a[lo][0], a[lo][2]), (-a[hi][1], a[hi][0], a[hi][2]), (a[hi][1], a[hi][0], a[hi][2])], strip, 0, (t0, t1))


def small_boat(p, x, y, z, long=0.055, wide=0.018, high=0.012, strip="house", cover="stained"):
    """Lifeboat or dinghy along y, in the current frame: 12 triangles."""
    a, b, w = long / 2, long / 4, wide / 2
    rim = [(x, y - a, z + high * 1.15), (x + w, y - b, z + high), (x + w, y + b, z + high), (x, y + a, z + high * 1.1), (x - w, y + b, z + high), (x - w, y - b, z + high)]
    k0, k1 = (x, y - b, z), (x, y + b, z)
    uv = p.sheet.uv
    for ring in ((rim[0], k0, rim[1]), (k0, k1, rim[2], rim[1]), (rim[3], rim[2], k1), (k1, k0, rim[5], rim[4]), (rim[0], rim[5], k0), (rim[3], k1, rim[4])):
        p.face(ring, [uv(strip, q[1], 0.58 + 0.09 * (q[2] > z + high / 2)) for q in ring])
    p.face(rim, [uv(cover, q[1], 0.5 + (q[0] - x) / wide * 0.6) for q in rim])


def mast(p, x, y, z, high, booms=(), strip="ochre", width=0.011):
    """Mast in the current frame; booms are the ends (dx, dy, dz) of its derricks, each with a topping lift."""
    roll(p, (x, y, z), (x, y, z + high), width * 0.62, 5, strip, width * 0.38, "b")
    for a, b, c in booms:
        strut(p, (x, y, z + 0.025), (x + a, y + b, z + c), 0.007, strip)
        strut(p, (x, y, z + high * 0.92), (x + a, y + b, z + c), 0.006, "dark")


def coaster(p, level, x, y, turn=0, long=0.86, wide=0.160, strip="hull"):
    """Small three-island steamer with an open hold and a deck cargo."""
    p.at(x, y, 0, turn)
    shaped_hull(p, level, long, wide, 0.092, strip, "timber", COASTER, 0.034, 0.016, (2, 5), 0.66)
    deck, k = 0.076, long / 0.86
    slab(p, -0.062, -0.052 * k, 0.062, 0.100 * k, deck - 0.004, deck + 0.046, "house", "timber")
    if level == 2:
        slab(p, -0.045, -0.04 * k, 0.045, 0.02 * k, deck + 0.046, deck + 0.10, "house", "steel")
        slab(p, -0.018, 0.04 * k, 0.018, 0.076 * k, deck + 0.046, 0.25, "ochre", "dark")
        return p.at()
    slab(p, -0.044, -0.042 * k, 0.044, 0.018 * k, deck + 0.046, deck + 0.086, "house", "timber")
    roll(p, (0, 0.058 * k, deck + 0.04), (0, 0.064 * k, 0.250), 0.021, 8 if level == 0 else 5, "ochre", 0.019, caps="", around=0.6, rows=(0.2, 0.8))
    roll(p, (0, 0.064 * k, 0.250), (0, 0.066 * k, 0.272), 0.0195, 8 if level == 0 else 5, "dark", 0.0195, around=1)
    slab(p, -0.034, 0.335 * k, 0.034, 0.385 * k, 0.094, 0.130, "house", "steel")  # house on the poop
    hatches = ((-0.245, -0.085, False), (0.128, 0.262, True))
    for a, b, open_hold in hatches:
        slab(p, -0.046, a * k, 0.046, b * k, deck - 0.004, deck + 0.018, "stained", "dark" if open_hold and level == 0 else "box_green")
    for a, high in ((-0.268, 0.31), (0.284, 0.29)):
        s = 1 if a < 0 else -1
        if level:
            p.bar((0, a * k, deck), (0, a * k, deck + high), 0.014, "ochre")
        else:
            mast(p, 0, a * k, deck, high, ((0.034, s * 0.135, 0.17), (-0.040, s * 0.130, 0.145)))
            for w in (-1, 1):  # winches
                slab(p, w * 0.030 - 0.010, (a + s * 0.012) * k - 0.007, w * 0.030 + 0.010, (a + s * 0.012) * k + 0.007, deck - 0.002, deck + 0.014, "dark")
    if level == 0:
        slab(p, -0.030, -0.038 * k, 0.030, 0.006 * k, deck + 0.086, deck + 0.112, "cab", "steel")  # wheelhouse with wings
        for s in (-1, 1):
            slab(p, s * 0.050 - 0.018, -0.036 * k, s * 0.050 + 0.018, -0.012 * k, deck + 0.086, deck + 0.098, "house", rows=(0.7, 0.78))
            small_boat(p, s * 0.050, 0.055 * k, deck + 0.050, 0.062, 0.022, 0.018)
            roll(p, (s * 0.030, 0.026 * k, deck + 0.044), (s * 0.030, 0.026 * k, deck + 0.072), 0.005, 5, "ochre", 0.009, cap="dark")
        strut(p, (0, -0.02 * k, deck + 0.11), (0, -0.02 * k, deck + 0.17), 0.007, "ochre")
        for i, (a, b) in enumerate(((-0.022, 0.158), (0.020, 0.160), (-0.016, 0.205), (0.022, 0.225))):  # cargo in the hold
            picture_box(p, a - 0.018, b * k - 0.018, a + 0.018, b * k + 0.018, deck + 0.018, deck + 0.026 + 0.008 * (i % 3), "crate" if i % 2 else "pallets", 20, i * 5, None if i % 2 else "timber")
        for a in (-0.205, -0.165, -0.125):  # battens of the closed hatch
            slab(p, -0.0455, a * k - 0.004, 0.0455, a * k + 0.004, deck + 0.010, deck + 0.022, "timber", sides="fb")
        slab(p, -0.012, -0.350 * k, 0.012, -0.325 * k, 0.106, 0.122, "dark")  # windlass
    p.at()


def tug(p, level, x, y, turn=0, long=0.27, wide=0.086, strip="hull_red"):
    """Harbour tug with a tall funnel, tow hook and tyres."""
    p.at(x, y, 0, turn)
    shaped_hull(p, level, long, wide, 0.046, strip, "timber", TUG, 0.030, 0.012, (0, 5))
    slab(p, -0.024, -0.050, 0.024, 0.040, 0.028, 0.066, "house", "steel")
    if level == 2:
        slab(p, -0.013, -0.01, 0.013, 0.02, 0.066, 0.125, "ochre", "dark")
        return p.at()
    slab(p, -0.018, -0.046, 0.018, -0.014, 0.066, 0.094, "cab" if level == 0 else "house", "steel")
    n = 8 if level == 0 else 5
    roll(p, (0, 0.012, 0.062), (0, 0.016, 0.118), 0.0135, n, "ochre", 0.012, caps="", around=0.5, rows=(0.2, 0.8))
    roll(p, (0, 0.016, 0.118), (0, 0.017, 0.134), 0.0125, n, "dark", 0.0125, around=1)
    if level == 0:
        slab(p, -0.021, -0.050, 0.021, -0.010, 0.094, 0.098, "stained")
        strut(p, (0, -0.030, 0.096), (0, -0.030, 0.165), 0.007, "ochre")
        strut(p, (-0.016, -0.030, 0.142), (0.016, -0.030, 0.142), 0.006, "ochre")
        for s in (-1, 1):
            roll(p, (s * 0.015, -0.002, 0.064), (s * 0.015, -0.002, 0.084), 0.0045, 5, "ochre", 0.008, cap="dark")
            for k, t in enumerate((-0.040, 0.005, 0.050, 0.085)):  # tyres on the side
                disc(p, s * (wide / 2 + 0.003 - (0.005 if k == 3 else 0.001)), t, 0.030, 0.012, 6, "tyres", "x" if s > 0 else "X", (k, 40))
        roll(p, (0, 0.066, 0.030), (0, 0.066, 0.048), 0.006, 5, "dark", 0.009, cap="steel")  # tow hook, hoop over the hawser
        for a, b in (((-0.034, 0.088, 0.034), (-0.022, 0.088, 0.062)), ((-0.022, 0.088, 0.062), (0.022, 0.088, 0.062)), ((0.022, 0.088, 0.062), (0.034, 0.088, 0.034))):
            strut(p, a, b, 0.007, "steel")
        roll(p, (0, -0.118, 0.052), (0, -0.142, 0.060), 0.010, 6, "rope", caps="b")  # bow pudding
        slab(p, -0.010, -0.090, 0.010, -0.076, 0.030, 0.046, "dark")
    p.at()


def lighter(p, level, x, y, turn=0, long=0.27, wide=0.092, strip="hull_blue", load="coal"):
    """Dumb barge with raked ends; load is coal, crate or None."""
    p.at(x, y, 0, turn)
    if level == 2:
        slab(p, -wide / 2, -long / 2, wide / 2, long / 2, -0.07, 0.04, strip, "coal")
        return p.at()
    ends = ((0, 0.70, 0.09, 0.62), (0.13, 1, 0.16, 0.96), (0.87, 1, 0.84, 0.96), (1, 0.70, 0.91, 0.62))
    shaped_hull(p, level, long, wide, 0.034, strip, "timber", ends, 0.006, 0.0, (9, 0))
    slab(p, -wide * 0.36, -long * 0.33, wide * 0.36, long * 0.33, 0.030, 0.046, "stained", "dark")
    a, b = -long / 2, wide / 2 * 0.62  # blunt bow
    for z0, z1, y0, y1, w0, w1, rows in ((0, 0.040, a + long * 0.09, a, b, wide * 0.35, (0, 0.6)), (-0.07, 0, a + long * 0.09, a + long * 0.09, b * 0.8, b, (0.6, 1))):
        p.panel([(-w0, y0, z0), (w0, y0, z0), (w1, y1, z1), (-w1, y1, z1)], strip, 0, rows)
    if load == "coal":
        heap(p, 0, 0, wide * 0.35, long * 0.32, 0.028, "coal", 0.0465, (9, 6)[level], local=True)
    elif load:
        for k in range(3):
            picture_box(p, -0.026, -0.080 + k * 0.055, 0.026, -0.034 + k * 0.055, 0.046, 0.078 - 0.008 * (k % 2), "crate", 20, k * 5)
    if level == 0:
        for s in (-1, 1):
            roll(p, (s * wide * 0.27, s * long * 0.42, 0.034), (s * wide * 0.27, s * long * 0.42, 0.048), 0.0045, 5, "dark", 0.006)
    p.at()


def floating_crane(p, level, x, y, turn=0, colour="ochre", rise=48, reach=0.30, hook=0.14, load="grab", long=0.24, wide=0.108):
    """Crane on a pontoon; the jib points to local -y."""
    p.at(x, y, 0, turn)
    for z0, z1, strip, rows, top in ((-0.06, 0.004, "hull_red", (0.66, 1), ""), (0.004, 0.036, "stained", (0, 1), "plates")):
        slab(p, -wide / 2, -long / 2, wide / 2, long / 2, z0, z1, strip, top, rows)
    if level == 0:
        for s in (-1, 1):
            roll(p, (s * wide * 0.42, s * long * 0.44, 0.036), (s * wide * 0.42, s * long * 0.44, 0.052), 0.005, 5, "dark", 0.0075)
        slab(p, -0.040, 0.082, 0.010, 0.112, 0.036, 0.052, "crate")
    p.at(x + math.sin(math.radians(turn)) * 0.03, y - math.cos(math.radians(turn)) * 0.03, 0, turn)
    if level < 2:
        roll(p, (0, 0, 0.036), (0, 0, 0.060), 0.036, 8 if level == 0 else 5, "dark", caps="")
    crane_top(p, level, 0.058 if level < 2 else 0.036, colour, rise, reach, hook, load)
    p.at()


# The pier itself

def pier_with_lanes(p, level, x0, y0, x1, notch, depth):
    """Quay on piles from y0 to 0 with a notch for stairs in its front, coping, and lanes of paving as (x, strip, rows)."""
    low, edge = -0.03, 0.012
    a, b = notch
    front = ((x0, a), (b, x1)) if level == 0 else ((x0, x1),)
    for c, d in [((s, y0), (t, y0)) for s, t in front] + [((x1, y0), (x1, 0)), ((x1, 0), (x0, 0)), ((x0, 0), (x0, y0))]:
        p.wall_of(c, d, low, QUAY, "quay")
    if level == 0:
        p.wall_of((a, y0 + depth), (b, y0 + depth), low, QUAY, "quay", 0.1)
        p.wall_of((b, y0 + depth), (b, y0), low, QUAY, "quay", 0.2)
        stairs(p, a, b, y0, y0 + depth, -0.012, QUAY)
    if level == 2:
        slab(p, x0, y0, x1, 0, DEEP, low, "dark", "")
    else:
        p.panel([(x0, y0, low), (x0, 0, low), (x1, 0, low), (x1, y0, low)], "dark")
        slab(p, x0 + 0.05, y0 + 0.05, x1 - 0.05, -0.02, DEEP, low + 0.002, "dark", "")
        count = 9 if level == 0 else 4
        for k in range(count):
            y = y0 + 0.03 + (-y0 - 0.08) * k / (count - 1)
            for x in (x0 + 0.025, x1 - 0.025):
                p.bar((x, y, DEEP), (x, y, low), 0.032, "deck")
    lanes = ((x0 + edge, "rail", (0, 1)), (-0.388, "deck", (0, 0.5)), (-0.300, "deck", (0.5, 1)), (-0.212, "deck", (0, 0.5)), (-0.124, "deck", (0.5, 1)),
             (-0.020, "asphalt", (0, 1)), (0.060, "deck", (0.1, 0.49)), (0.115, "rail", (0, 1)), (0.205, "deck", (0.51, 0.90)), (x1 - edge, None, None))
    head = y0 + 0.08
    for k, ((s, strip, rows), (t, *_)) in enumerate(zip(lanes, lanes[1:])):
        lane(p, s, head, t, 0, QUAY, strip, rows, k * 0.13)
    if level == 0:
        lane(p, x0 + edge, y0 + edge, a, head, QUAY, "deck", offset=0.3)
        lane(p, a, y0 + depth, b, head, QUAY, "deck", (0.1, 0.45))
        lane(p, b, y0 + edge, x1 - edge, head, QUAY, "deck", offset=0.6)
    else:
        lane(p, x0 + edge, y0 + edge, x1 - edge, head, QUAY, "deck", offset=0.3)
    kerb = QUAY + (0.005 if level == 0 else 0.0)
    for c, d, e, f in ((x0, y0 + edge, x0 + edge, 0), (x1 - edge, y0 + edge, x1, 0)) + tuple((s, y0, t, y0 + edge) for s, t in front):
        slab(p, c, d, e, f, QUAY, kerb, "quay", None, (0, 0.15), "frbl" if level == 0 else "")


def build(sheet, level):
    p, q = Part(sheet), Part(sheet)
    long, x0, x1 = 2.30, -0.45, 0.27
    pier_with_lanes(p, level, x0, -long, x1, (-0.30, -0.17), 0.038)
    harbour_office(p, level, -0.36, -0.165, -0.15, -0.035)
    hoist_warehouse(p, level, -0.372, -0.61, -0.050, -0.235)
    transit_shed(p, level, -0.372, -1.31, -0.050, -0.70, 0.125, 0.055, "shed", "roof")
    transit_shed(p, level, -0.372, -2.03, -0.050, -1.42, 0.115, 0.060, "brick", "roof_grey", 5, monitor=False)
    quay_crane(p, level, 0.16, -0.50, 6, "ochre", 44, 0.42, 0.30, "crate")
    quay_crane(p, level, 0.16, -1.50, 58, "green", 52, 0.40, 0.33, "sacks")
    quay_crane(p, level, 0.16, -2.02, 90, "ochre", 61, 0.40, 0.30, "crate")
    lighthouse(p, level, -0.400, -2.250)

    # goods trains on both tracks
    if level == 2:
        for y, half, strip in ((-0.41, 0.24, "box_red"), (-0.92, 0.155, "box_red"), (-1.50, 0.155, "box_grey")):
            slab(p, 0.133, y - half, 0.187, y + half, QUAY, QUAY + 0.066, strip)
    else:
        shunter(p, level, 0.16, -0.24)
    for y, kind, strip, load in ((-0.410, "van", "box_red", None), (-0.575, "van", "box_grey", None), (-0.840, "open", "box_red", "crate"), (-1.005, "flat", "box_grey", None),
                                 (-1.420, "open", "box_red", "coal"), (-1.585, "tank", "box_grey", None)):
        if level < 2:
            wagon(p, level, 0.16, y, kind, strip, load=load)
    for y, strip in ((-0.90, "box_red"), (-1.065, "box_ochre")):
        if level < 2:
            wagon(p, level, -0.413, y, "van", strip)

    # stacks: pier head, between the sheds, along the road
    if level < 2:
        crates(p, level, -0.085, -2.170, 8, ((-0.035, 0, 0, 0.062, 0.070, 0.050), (0.035, 0.006, 0, 0.060, 0.060, 0.042), (-0.010, 0.002, 0.050, 0.048, 0.044, 0.036), (0.030, -0.062, 0, 0.044, 0.040, 0.034))[:4 if level == 0 else 2])
        timber_stack(p, -0.225, -2.160, 0.050, 0.150, 0.045, QUAY, level, 90)
        timber_stack(p, 0.088, -0.20, 0.036, 0.170, 0.034, QUAY, level)
        heap(p, -0.300, -0.653, 0.052, 0.036, 0.045, "coal", sides=7 if level == 0 else 5)
        crates(p, level, -0.200, -1.365, 0, ((-0.050, 0, 0, 0.052, 0.054, 0.044), (0.010, 0.004, 0, 0.056, 0.050, 0.038), (-0.046, 0, 0.044, 0.040, 0.042, 0.030), (0.074, 0, 0, 0.040, 0.044, 0.030))[:4 if level == 0 else 2])
        for x, y, turn, k in ((0.030, -2.170, 0, 0), (0.030, -2.250, 6, 4), (-0.110, -0.655, 90, 8)):
            sacks(p, level, x, y, turn, 0.050, 0.064, 0.036 + 0.004 * (k % 3), k)
    else:
        slab(p, -0.13, -2.21, 0.0, -2.12, QUAY, QUAY + 0.05, "crate")
    spots = ((0, 0), (0.024, 0.002), (0.012, 0.022))
    if level == 0:
        barrels(p, level, 0.095, -2.235, 0, spots, "timber")
        barrels(p, level, -0.320, -1.372, 0, spots, "ochre")
        for k, (y, kind) in enumerate(((-0.78, 0), (-0.93, 1), (-1.17, 0), (-1.56, 1), (-1.72, 0), (-1.93, 1))):  # goods on the banks
            z = QUAY + 0.020
            if kind:
                sacks(p, level, -0.030, y, 0, 0.026, 0.040, 0.026, k * 3, z)
            else:
                crates(p, level, -0.030, y, 0, ((0, 0, 0, 0.026, 0.032, 0.026),), z)
        signal_mast(p, level, -0.115, -0.100)
    for x, y, turn, strip, load in ((0.024, -0.92, 3, "box_green", "sacks"), (0.020, -1.22, 184, "box_blue", "tilt"), (0.024, -0.40, 178, "box_red", "coal")):
        lorry_1950(p, level, x, y, turn, strip, load)
    for x, y, turn in ((-0.030, -1.365, 90), (0.020, -2.10, 0)):
        light_mast(p, level, x, y, 0.33, turn)

    # quay wall
    if level == 0:
        for k in range(10):
            y = -long + 0.10 + k * 0.225
            bollard(p, level, x1 - 0.0085, y)
            fender(p, x1, y + 0.09, "r")
            if k % 4 == 1:
                bollard(p, level, x0 + 0.0085, y)
                fender(p, x0, y + 0.09, "l")
        for x in (-0.36, 0.10):
            fender(p, x, -long, "f")
        for x, y, face in ((x1, -0.52, "r"), (x1, -1.42, "r"), (x0, -0.60, "l"), (x0, -1.60, "l"), (0.02, -long, "f")):
            quay_ladder(p, x, y, face)

    coaster(q, level, 0.386, -1.862)
    tug(q, level, 0.332, -1.275)
    lighter(q, level, 0.336, -0.985)
    floating_crane(q, level, 0.340, -0.700)
    return p, q
