"""The model army_gun_light, airmobile artillery of 1965 to 2020, built by tools/3d/army.py.

A light howitzer of welded tubes that a helicopter carries under itself: it stands on a round plate with its wheels swung
clear of the ground, a bowed lattice trail runs back to the spade, and the sling still lies over the breech. The gun
fills the left half; its small open tractor waits beside the narrow trail. No crew: the soldiers are the game's own."""
from army import *
from models.barricade_mechanized import tilted
from models.siege_howitzer import shell, turned

GUN_X = -0.31
AXLE = (-0.40, 0.62)  # y and z of the trunnions, about which the barrel is raised
RAISED = math.radians(20)
LONG = 1.95  # trunnions to muzzle


def along(d, h=0.0, x=0.0):
    """A point of the raised barrel: d forward of the trunnions, h above its middle line."""
    c, s = math.cos(RAISED), math.sin(RAISED)
    return (x, AXLE[0] - d * c + h * s, AXLE[1] + d * s + h * c)


SPOTS = {"loc_cannon": (GUN_X, *along(LONG + 0.04)[1:])}


def block(p, low, high, strip, top=None, below=True):
    """Any six-sided block: four corners anticlockwise from above, then the four over them."""
    size = lambda a, b: max(math.dist(a, b), 0.02)
    for i in range(4):
        j = (i + 1) % 4
        p.quad([low[i], low[j], high[j], high[i]], strip, p.fit(strip, size(low[i], low[j]), size(low[i], high[i])))
    p.quad(high, top or strip, 0.2)
    if below:
        p.quad(low[::-1], top or strip, 0.2)


def bar(p, w, d0, d1, h0, h1, strip, x=0.0, top=None):
    """Block that lies along the raised barrel, d0 its rear end."""
    ring = lambda h: [along(d1, h, x - w), along(d1, h, x + w), along(d0, h, x + w), along(d0, h, x - w)]
    block(p, ring(h0), ring(h1), strip, top)


def pipe(p, points, r, strip="olive", sides=None):
    for a, b in zip(points, points[1:]):
        p.tube(a, b, r, strip, sides or (6, 4, 3)[p.level])


def disc(p, x, y, z0, z1, r, strip, top):
    n = (14, 9, 6)[p.level]
    p.drum(x, y, z0, z1, r, strip, cap=top, sides=n)


def barrel(p):
    n, fine = (12, 7, 4)[p.level], p.level == 0
    way = np.subtract(along(1), along(0))
    tube = [(0.066, -0.42), (0.066, 0.36), (0.052, 0.46), (0.043, LONG - 0.24)]
    turned(p, along(0), way, tube, ["olive"] * 3, n, ("steel", None))
    # Two flared baffles: the muzzle brake is what tells a light gun from a mortar at a distance.
    e = LONG - 0.24
    if p.level == 2:
        turned(p, along(0), way, [(0.070, e), (0.082, LONG)], ["dark"], n, ("dark", "dark"))
    else:
        brake = [(0.043, e), (0.066, e + 0.01), (0.092, e + 0.09), (0.050, e + 0.10), (0.050, e + 0.13), (0.090, e + 0.21), (0.080, LONG)]
        turned(p, along(0), way, brake, ["steel", "olive", "dark", "dark", "olive", "olive"], n, (None, "dark"))
    # Breech ring with its block and lever.
    bar(p, 0.095, -0.50, -0.32, -0.10, 0.10, "olive")
    if p.level < 2:
        bar(p, 0.055, -0.535, -0.50, -0.075, 0.075, "steel")
    if fine:
        pipe(p, [along(-0.44, 0.06, 0.095), along(-0.47, 0.13, 0.17)], 0.012, "steel", 4)
    # Cradle below, recoil cylinders beside and above it.
    bar(p, 0.060, -0.28, 0.86, -0.145, -0.062, "olive")
    if p.level < 2:
        turned(p, along(-0.30, 0.105), way, [(0.036, 0), (0.036, 0.92), (0.022, 0.96)], ["olive", "steel"], n - 3, ("steel", "steel"))
        for x in (-0.085, 0.085)[:2 if fine else 1]:
            turned(p, along(-0.12, -0.085, x), way, [(0.026, 0), (0.026, 0.80)], ["steel"], n - 4, ("dark", "dark"))
        for d in (0.30, 0.62, 0.84) if fine else (0.62,):  # bands that hold barrel and cylinders together
            bar(p, 0.074, d, d + 0.035, -0.15, 0.145, "olive")


def carriage(p):
    fine, shown = p.level == 0, p.level < 2
    disc(p, 0, AXLE[0], -0.02, 0.045, 0.33, "steel", "olive")
    if shown:
        disc(p, 0, AXLE[0], 0.045, 0.10, 0.17, "olive", "steel")
    # Saddle: two cheeks that carry the trunnions.
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.105, s * 0.150))
        y, z = AXLE
        block(p, [(x0, y - 0.13, 0.08), (x1, y - 0.13, 0.08), (x1, y + 0.17, 0.08), (x0, y + 0.17, 0.08)],
              [(x0, y - 0.05, z + 0.05), (x1, y - 0.05, z + 0.05), (x1, y + 0.06, z + 0.05), (x0, y + 0.06, z + 0.05)], "olive", below=False)
        if shown:
            p.tube((s * 0.15, y, z), (s * 0.18, y, z), 0.045, "steel", 8 if fine else 5, "steel")
            # Balancing cylinders push the long barrel up.
            foot, head = (s * 0.125, y - 0.20, 0.16), along(0.52, -0.11, s * 0.09)
            middle = tuple(np.array(foot) * 0.45 + np.array(head) * 0.55)
            p.tube(foot, middle, 0.034, "olive", 6 if fine else 4, "steel")
            p.tube(middle, head, 0.018, "steel", 5 if fine else 3)
            # Short legs forward keep it from tipping when it fires low.
            toe = (s * 0.33, y - 0.62, 0.03)
            pipe(p, [(s * 0.13, y - 0.10, 0.16), toe], 0.026)
            if fine:
                pipe(p, [(s * 0.13, y - 0.08, 0.34), (s * 0.27, y - 0.44, 0.075)], 0.016)
            p.box(toe[0] - 0.07, toe[1] - 0.06, toe[0] + 0.07, toe[1] + 0.06, -0.02, 0.03, "steel", top="steel")


def hoses(p):
    """Brake lines from the saddle to the recoil cylinder, and the rammer strapped to the trail."""
    y, z = AXLE
    for x, out in ((-0.12, 0.10), (0.12, 0.12)):
        a, b = np.array((x, y - 0.02, 0.20)), np.array(along(-0.10, -0.085, x * 0.8))
        line = [tuple(a + (b - a) * t + np.array((math.copysign(out, x), -0.10, 0)) * math.sin(math.pi * t)) for t in np.linspace(0, 1, 6)]
        pipe(p, line, 0.009, "dark", 3)
    p.tube((-0.262, y + 0.40, 0.31), (-0.242, y + 1.02, 0.20), 0.012, "tarp", 5)
    p.tube((-0.242, y + 1.02, 0.20), (-0.240, y + 1.10, 0.186), 0.034, "brass", 7, "dark")


def trail(p):
    """Bowed on both sides so that the breech can drop between its tubes."""
    fine = p.level == 0
    y = AXLE[0]
    low = [(0.13, y + 0.10, 0.12), (0.235, y + 0.42, 0.10), (0.215, y + 0.95, 0.08), (0.06, y + 1.45, 0.07)]
    high = [(0.14, y + 0.08, 0.40), (0.235, y + 0.42, 0.31), (0.215, y + 0.95, 0.21), (0.06, y + 1.45, 0.14)]
    for s in (-1, 1):
        a, b = ([(s * q[0], *q[1:]) for q in line] for line in (low, high))
        if p.level == 2:
            pipe(p, [a[0], a[1], a[3]], 0.032)
            pipe(p, [b[0], b[1], b[3]], 0.032)
            continue
        pipe(p, a, 0.026)
        pipe(p, b, 0.026)
        for i in range(3):
            at = lambda line, t: tuple(np.array(line[i]) * (1 - t) + np.array(line[i + 1]) * t)
            p.tube(at(a, 1), at(b, 1), 0.016, "olive", 4 if fine else 3)
            if fine:
                p.tube(at(a, 0), at(b, 0.5), 0.013, "olive", 4)
                p.tube(at(b, 0.5), at(a, 1), 0.013, "olive", 4)
    end = y + 1.45
    # The spade: a broad blade leaning into the ground, with ribs and a towing eye.
    p.sheet2([(-0.25, end + 0.13, -0.03), (0.25, end + 0.13, -0.03), (0.21, end + 0.02, 0.24), (-0.21, end + 0.02, 0.24)], "steel", 0.4)
    if p.level < 2:
        for x in (-0.13, 0.13):
            pipe(p, [(x * 0.5, end - 0.05, 0.11), (x, end + 0.055, 0.15)], 0.020)
        p.tube((0, end - 0.02, 0.15), (0, end + 0.20, 0.20), 0.022, "steel", 5 if fine else 4, "steel")
        pipe(p, [(-0.215, y + 0.95, 0.21), (0.215, y + 0.95, 0.21)], 0.020)
    if fine:
        for s in (-1, 1):  # handles for the crew to swing it by
            pipe(p, [(s * 0.10, end - 0.12, 0.15), (s * 0.24, end - 0.10, 0.26), (s * 0.24, end + 0.04, 0.26)], 0.011, "steel", 4)


def wheels(p):
    """Swung up on their arms and leaning, so that the gun rests on its plate."""
    y = AXLE[0] + 0.10
    for s in (-1, 1):
        if p.level < 2:
            pipe(p, [(s * 0.14, y - 0.02, 0.24), (s * 0.27, y + 0.02, 0.44)], 0.030, "steel")
        if p.level == 0:
            pipe(p, [(s * 0.14, y + 0.12, 0.17), (s * 0.27, y + 0.04, 0.42)], 0.018, "olive")
        with p.at(s * 0.345, y, 0, 0.44):
            with tilted(p, 0, -13 * s):
                p.wheel(0, 0, 0, 0.225, 0.12)


def laying(p):
    """Sight on the left, hand wheels on both sides."""
    y, z = AXLE
    pipe(p, [(-0.15, y + 0.06, z), (-0.20, y + 0.10, z + 0.14)], 0.014, "steel", 4)
    p.box(-0.235, y + 0.04, -0.175, y + 0.15, z + 0.13, z + 0.21, "olive", top="olive", below=True)
    p.quad([(-0.228, y + 0.036, z + 0.145), (-0.182, y + 0.036, z + 0.145), (-0.182, y + 0.036, z + 0.20), (-0.228, y + 0.036, z + 0.20)], "canopy", 0.03, 0.05)
    p.tube((-0.205, y + 0.15, z + 0.17), (-0.205, y + 0.20, z + 0.19), 0.014, "dark", 5, "dark")
    for s, h in ((-1, 0.40), (1, 0.46)):
        middle = np.array((s * 0.215, y + 0.32, h))
        pipe(p, [(s * 0.14, y + 0.12, h), tuple(middle)], 0.012, "steel", 3)
        rim = [tuple(middle + 0.065 * np.array((math.cos(a), 0, math.sin(a)))) for a in np.linspace(0, 2 * math.pi, 8)]
        pipe(p, rim, 0.009, "steel", 3)
        pipe(p, [rim[0], rim[4]], 0.007, "steel", 3)


def sling(p):
    """Four straps from the lifting eyes to a ring that was dropped on the breech."""
    ring = np.array(along(-0.36, 0.125))
    n = 4 if p.level == 0 else 2
    for s in (-1, 1):
        for end, sag in ((along(0.66, 0.02, s * 0.085), 0.02), ((s * 0.215, AXLE[0] + 0.95, 0.235), 0.13)):
            start = ring + (s * 0.05, 0, 0)
            line = [tuple(start + (np.array(end) - start) * t - (0, 0, sag * 4 * t * (1 - t)) + (s * 0.05 * math.sin(math.pi * t), 0, 0)) for t in np.linspace(0, 1, n + 1)]
            pipe(p, line, 0.013, "tarp", 3)
    if p.level == 0:
        rim = [tuple(ring + (0.055 * math.cos(a), 0.055 * math.sin(a), 0.01 + 0.02 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 9)]
        pipe(p, rim, 0.012, "steel", 4)


def tractor(p):
    """Light car, 1.55 x 0.68, nose to -y: canvas over the seats, an open bed full of ammunition."""
    fine, shown = p.level == 0, p.level < 2
    w, r = 0.325, 0.170
    if shown:
        p.box(-0.20, -0.70, 0.20, 0.74, 0.13, 0.25, "dark", below=True)
    # Bonnet and body with a real step between them.
    lo, hi = [(-w, -0.74, 0.24), (w, -0.74, 0.24), (w, -0.24, 0.24), (-w, -0.24, 0.24)], [(-w, -0.72, 0.37), (w, -0.72, 0.37), (w, -0.24, 0.39), (-w, -0.24, 0.39)]
    block(p, lo, hi, "camo", below=shown)
    p.box(-0.20, -0.745, 0.20, -0.24, 0.24, 0.455, "camo", top="camo")
    p.box(-w, -0.24, w, 0.76, 0.21, 0.46, "camo", top="dark", below=shown)
    p.pic([(-0.19, -0.750, 0.25), (0.19, -0.750, 0.25), (0.19, -0.750, 0.45), (-0.19, -0.750, 0.45)], "grille")
    for y in (-0.49, 0.48):
        for s in (-1, 1):
            if shown:  # dark arch behind the wheel
                m = 6 if fine else 4
                arch = [(s * (w + 0.003), y + s * 0.205 * math.cos(math.pi * k / m), 0.21 + 0.165 * math.sin(math.pi * k / m)) for k in range(m + 1)]
                p.face(arch, [p.sheet.uv("dark", 0.1 + 0.02 * k, 0.5) for k in range(m + 1)])
            p.wheel(s * (w - 0.045), y, r, r, 0.115)
    # Windscreen and canvas top over the front seats.
    a, b = [(-0.30, -0.23, 0.46), (0.30, -0.23, 0.46), (0.29, -0.16, 0.74), (-0.29, -0.16, 0.74)], 0.20
    p.pic(a, "glass")
    p.pic([(x, y + 0.012, z) for x, y, z in (a[1], a[0], a[3], a[2])], "glass")
    ridge = [(-0.31, 0.735), (-0.16, 0.785), (0.16, 0.785), (0.31, 0.735)] if shown else [(-0.31, 0.75), (0.31, 0.75)]
    for (x0, z0), (x1, z1) in zip(ridge, ridge[1:]):
        p.sheet2([(x0, -0.19, z0), (x1, -0.19, z1), (x1, b, z1), (x0, b, z0)], "tarp", 0.14 * (x1 - x0), 0.3 + 0.14 * x0)
    p.sheet2([(0.30, b, 0.46), (-0.30, b, 0.46), (-0.31, b, 0.735), (0.31, b, 0.735)], "tarp", 0.12, 0.42)
    if shown:
        for s in (-1, 1):
            p.tube((s * 0.30, b - 0.01, 0.46), (s * 0.30, b - 0.01, 0.74), 0.014, "steel", 4 if fine else 3)
            p.cube(s * 0.16 - 0.10, -0.02, s * 0.16 + 0.10, 0.15, 0.46, 0.50, "tarp")
            p.cube(s * 0.16 - 0.10, 0.12, s * 0.16 + 0.10, 0.17, 0.50, 0.66, "tarp")
            x = s * 0.262
            p.pic([(x - 0.045, -0.746, 0.27), (x + 0.045, -0.746, 0.27), (x + 0.045, -0.744, 0.36), (x - 0.045, -0.744, 0.36)], "headlamp")
            # Bed walls.
            q = [(s * w, b, 0.46), (s * w, 0.76, 0.46), (s * w, 0.76, 0.55), (s * w, b, 0.55)]
            p.sheet2(q if s > 0 else [q[1], q[0], q[3], q[2]], "camo", 0.4)
        p.sheet2([(w, 0.76, 0.46), (-w, 0.76, 0.46), (-w, 0.76, 0.55), (w, 0.76, 0.55)], "camo", 0.4)
        p.box(-0.335, -0.80, 0.335, -0.755, 0.19, 0.25, "steel", top="steel", below=True)
        p.tube((0.29, 0.66, 0.46), (0.29, 0.74, 1.14), 0.008, "dark", 3)  # aerial
        # Net rolled up on the bonnet.
        turned(p, (-0.24, -0.38, 0.505), (1, 0, 0), [(0.058, 0), (0.058, 0.48)], ["net"], 7 if fine else 5, ("net", "net"))
    with p.at(-0.10, 0.48, 90, 0.46, 0.80):
        p.crate(0, 0, 0.60, 0.40, 0.24)
        if shown:
            p.ammo(0.06, -0.02, 6, 0.24)
    if shown:
        with p.at(0.18, 0.40, 90, 0.46, 0.66):
            p.jerry(0, 0)
            p.jerry(0.24, 0, 4)
        with p.at(0.0, 0.79, 90):
            p.wheel(0, 0.02, 0.36, 0.145, 0.07)
    if fine:
        p.tube((0, 0.74, 0.21), (0, 0.86, 0.19), 0.02, "steel", 5, "steel")
        p.tube((-0.12, -0.08, 0.50), (-0.12, -0.02, 0.60), 0.011, "dark", 4)
        rim = [(-0.16 + 0.06 * math.cos(a), -0.02 - 0.02 * math.sin(a), 0.60 + 0.055 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 8)]
        pipe(p, rim, 0.009, "dark", 3)
        for s in (-1, 1):
            x = s * (w + 0.004)  # seams of the cut-down door
            seam = [(x, -0.22, 0.25), (x, 0.16, 0.25), (x, 0.16, 0.455), (x, -0.22, 0.455)]
            pipe(p, seam + seam[:1], 0.005, "dark", 3)
            p.tube((s * 0.31, -0.21, 0.52), (s * 0.365, -0.23, 0.58), 0.007, "dark", 3)
            p.box(s * 0.365 - 0.025, -0.24, s * 0.365 + 0.025, -0.225, 0.55, 0.63, "dark", top="dark", below=True)


def supply(p):
    """Rounds laid out behind the gun's left side."""
    with p.at(-0.66, 0.52, 84, 0, 0.72):
        p.ammo(0, 0, 0, 0, p.level == 0)
        if p.level < 2:
            p.ammo(-0.62, 0.02, -7)
            p.ammo(-0.60, 0.02, 5, 0.17)
    for i in range((5, 3, 0)[p.level]):
        with p.at(-0.74 + 0.105 * (i % 2), 0.99 + 0.115 * i, 0, 0, 0.72):
            shell(p, (0, 0, 0))
            if p.level == 1:  # the plain shell of this level has no brass foot
                p.drum(0, 0, 0, 0.05, 0.056, "brass", sides=5)
    if p.level == 0:
        for x, y, turn in ((-0.70, 0.12, 20), (-0.62, 0.23, -40)):
            a = math.radians(turn)
            turned(p, (x, y, 0.03), (math.cos(a), math.sin(a), 0), [(0.034, 0), (0.030, 0.17)], ["brass"], 7, ("brass", "dark"))


def build(sheet, level):
    p = Part(sheet, level)
    with p.at(GUN_X, 0):
        barrel(p)
        carriage(p)
        trail(p)
        wheels(p)
        if level < 2:
            sling(p)
        if level == 0:
            laying(p)
            hoses(p)
    with p.at(0.465, 0.80, 4, 0, 0.96):
        tractor(p)
    supply(p)
    return p.done()
