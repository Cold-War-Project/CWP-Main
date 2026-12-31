"""The model army_gun_rocket, a rocket artillery battery's lorry of 1950 to 2000, built by tools/3d/army.py.

A bonneted six-wheeler on its jacks: forty launching tubes on a turntable over the rear axles, raised and swung ten
degrees off the nose, steel shutters against the blast on the cab, spare wheel, fuel, fuse boxes and firing cable."""
from army import *
from models.barricade_mechanized import tilted

RAISE, TURN = 28.0, 10.0
PIVOT = (0.0, 0.88, 0.87)  # the axle the tubes are raised on; the turntable has the same middle
COLUMNS, ROWS, PITCH = 10, 4, 0.099
FRONT, REAR = -0.93, 0.47  # ends of the tubes, from the axle
WIDE, HIGH = COLUMNS * PITCH / 2, ROWS * PITCH  # half the width, whole height; the lowest tubes lie at 0.03
FOOT = 0.03


def raised(x, y, z):
    """A place in the raised pack, seen from the turntable's middle on the ground."""
    a = math.radians(RAISE)
    return x, y * math.cos(a) + z * math.sin(a), PIVOT[2] + z * math.cos(a) - y * math.sin(a)


def world(x, y, z):
    x, y, z = raised(x, y, z)
    a = math.radians(TURN)
    return PIVOT[0] + x * math.cos(a) - y * math.sin(a), PIVOT[1] + x * math.sin(a) + y * math.cos(a), z


SPOTS = {"loc_cannon": world(0, FRONT - 0.05, FOOT + HIGH / 2)}


def block(p, lo, hi, strips, top=None):
    """Four walls from the outline lo to the outline hi, both anticlockwise from the front left; None leaves one out."""
    for i, name in enumerate(strips):
        q = [lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]]
        if name in CELLS:
            p.pic(q, name)
        elif name:
            p.quad(q, name, p.fit(name, math.dist(q[0], q[1]), max(math.dist(q[1], q[2]), 0.1)))
    if top:
        p.quad(hi, top, 0.35)


def plan(x, y0, y1, z):
    return [(-x, y0, z), (x, y0, z), (x, y1, z), (-x, y1, z)]


def flank(s, x, y0, y1, z0, z1):
    """Upright quad on the right (s = 1) or left side, seen from outside."""
    q = [(s * x, y0, z0), (s * x, y1, z0), (s * x, y1, z1), (s * x, y0, z1)]
    return q if s > 0 else [q[1], q[0], q[3], q[2]]


def disc(p, x, y, z, r, n, strip, back=False):
    """Flat round face across y, looking to the front, or to the rear."""
    ring = [(math.cos(2 * math.pi * (k + 0.5) / n), math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
    ring = ring[::-1] if back else ring
    p.face([(x + r * a, y, z + r * b) for a, b in ring], [p.sheet.uv(strip, 0.5 + 0.02 * a, 0.5 - 0.4 * b) for a, b in ring])


def tubes(p):
    """The forty tubes. Only what shows is drawn: mouths, breeches and the outer walls of the outer ones."""
    level = p.level
    top = FOOT + HIGH
    if level == 2:
        p.box(-WIDE, FRONT, WIDE, REAR, FOOT, top, "olive", top="olive", back="dark", below=True)
        for i in range(COLUMNS):
            for j in range(ROWS):
                x, z, h = (i - 4.5) * PITCH, FOOT + (j + 0.5) * PITCH, 0.036
                p.quad([(x - h, FRONT - 0.004, z - h), (x + h, FRONT - 0.004, z - h), (x + h, FRONT - 0.004, z + h), (x - h, FRONT - 0.004, z + h)], "dark", 0.05)
        return
    n = 8 if level == 0 else 6
    R, r = PITCH * 0.5 / math.cos(math.pi / n), 0.036
    ring = [(math.cos(2 * math.pi * (k + 0.5) / n), math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
    uv = p.sheet.uv
    deep = FRONT + (0.05 if level == 0 else 0.02)  # one dark plate closes every bore and the gaps between the tubes
    p.quad([(-WIDE, deep, FOOT), (WIDE, deep, FOOT), (WIDE, deep, top), (-WIDE, deep, top)], "dark", 0.3)
    p.quad([(WIDE, REAR - 0.02, FOOT), (-WIDE, REAR - 0.02, FOOT), (-WIDE, REAR - 0.02, top), (WIDE, REAR - 0.02, top)], "dark", 0.3)
    for i in range(COLUMNS):
        for j in range(ROWS):
            x, z = (i - (COLUMNS - 1) / 2) * PITCH, FOOT + (j + 0.5) * PITCH
            for k in range(n):
                (a, b), (c, d) = ring[k], ring[(k + 1) % n]
                m = (a + c, b + d)
                if (m[0] > 0.1 and i == COLUMNS - 1) or (m[0] < -0.1 and i == 0) or (m[1] > 0.1 and j == ROWS - 1) or (m[1] < -0.1 and j == 0):
                    t = 0.15 + 0.6 * ((k * 3 + i * 5) % 8) / 8  # each tube its own streak of the paint
                    p.face([(x + R * a, FRONT, z + R * b), (x + R * a, REAR, z + R * b), (x + R * c, REAR, z + R * d), (x + R * c, FRONT, z + R * d)],
                           [uv("olive", 0.1 * i, t), uv("olive", 0.1 * i + 0.5, t), uv("olive", 0.1 * i + 0.5, t + 0.12), uv("olive", 0.1 * i, t + 0.12)])
                if level == 0:  # lip, and the bore behind it
                    p.quad([(x + R * a, FRONT, z + R * b), (x + R * c, FRONT, z + R * d), (x + r * c, FRONT, z + r * d), (x + r * a, FRONT, z + r * b)], "steel", 0.03)
                    p.quad([(x + r * a, FRONT, z + r * b), (x + r * c, FRONT, z + r * d), (x + r * c, deep, z + r * d), (x + r * a, deep, z + r * b)], "dark", 0.03)
            fired = (i * 7 + j * 3) % 11 == 0
            if level == 0:
                if not fired:  # the fuse of the rocket inside
                    for k in range(4):
                        a, b = math.pi / 2 * k, math.pi / 2 * (k + 1)
                        p.face([(x + 0.026 * math.cos(a), deep - 0.002, z + 0.026 * math.sin(a)), (x + 0.026 * math.cos(b), deep - 0.002, z + 0.026 * math.sin(b)), (x, FRONT + 0.005, z)],
                               [uv("brass", 0.1, 0.9), uv("brass", 0.12, 0.9), uv("brass", 0.11, 0.1)])
                disc(p, x, REAR, z, R * 0.98, 8, "steel", True)
                disc(p, x, REAR + 0.003, z, 0.030, 6, "dark", True)
            else:
                disc(p, x, FRONT, z, R, 6, "steel")
                disc(p, x, FRONT - 0.004, z, r, 6, "dark")
                disc(p, x, REAR, z, R * 0.86, 4, "steel", True)


def launcher(p):
    fine, shown = p.level == 0, p.level < 2
    x, y, _ = PIVOT
    p.drum(x, y, 0.60, 0.68, 0.43, "olive", cap="olive", sides=(16, 8, 6)[p.level])
    with p.at(x, y, TURN):
        for s in (-1, 1):  # cheeks that carry the axle
            a, b = sorted((s * 0.30, s * 0.37))
            lo, hi = [(a, -0.26, 0.68), (b, -0.26, 0.68), (b, 0.30, 0.68), (a, 0.30, 0.68)], [(a, -0.10, 0.92), (b, -0.10, 0.92), (b, 0.12, 0.92), (a, 0.12, 0.92)]
            block(p, lo, hi, ("olive",) * 4)
            if shown:
                p.tube((s * 0.18, -0.36, 0.69), raised(s * 0.18, -0.50, 0.0), 0.034, "olive", 6 if fine else 4)  # balancing springs
                p.tube((s * 0.18, -0.36, 0.69), raised(s * 0.18, -0.62, 0.0), 0.018, "steel", 4 if fine else 3)
        if fine:
            p.tube((-0.42, 0, 0.87), (0.42, 0, 0.87), 0.045, "steel", 8, "steel")
            # The layer's place on the left: seat, two hand wheels, sight on its post.
            p.box(-0.60, -0.02, -0.44, 0.14, 0.76, 0.79, "tarp", top="tarp", below=True)
            p.tube((-0.52, 0.06, 0.62), (-0.52, 0.06, 0.76), 0.018, "steel", 4)
            for y0, z in ((-0.20, 0.86), (-0.12, 0.96)):
                p.tube((-0.40, y0, z), (-0.54, y0, z), 0.010, "steel", 3)
                p.tube((-0.525, y0, z), (-0.54, y0, z), 0.055, "steel", 8, "steel")
        if shown:
            p.tube((-0.52, -0.24, 0.66), (-0.52, -0.24, 1.12), 0.014, "steel", 4 if fine else 3)
            p.box(-0.555, -0.28, -0.485, -0.20, 1.10, 1.20, "dark", top="steel", below=fine)
    with p.at(x, y, TURN, PIVOT[2]):
        with tilted(p, RAISE):
            tubes(p)
            if not shown:
                return
            t, e = FOOT + HIGH, 0.022
            for y0, w in ((FRONT + 0.13, 0.05), (-0.28, 0.05), (REAR - 0.16, 0.05)):  # clamps round all the tubes
                p.box(-WIDE - e, y0, WIDE + e, y0 + w, FOOT - e, t + e, "olive", top="olive", below=True)
            for s in (-1, 1):  # rails under them
                a, b = sorted((s * 0.23, s * 0.29))
                p.box(a, FRONT + 0.20, b, REAR - 0.10, -0.05, FOOT, "olive", below=True)
            if fine:
                p.tube((WIDE + 0.03, FRONT + 0.20, 0.23), (WIDE + 0.03, REAR - 0.16, 0.23), 0.012, "dark", 4)  # firing cable
                p.box(WIDE + 0.005, REAR - 0.10, WIDE + 0.06, REAR - 0.01, 0.10, 0.36, "olive", top="olive", below=True)


def shutter(p, x0, x1, low, high, y0, y1):
    """Slatted steel plate before a windscreen pane; y0 at its foot, y1 at its head."""
    q = [(x0, y0, low), (x1, y0, low), (x1, y1, high), (x0, y1, high)]
    p.sheet2(q, "olive", 0.12, back="dark")
    if p.level == 0:
        for k in range(4):
            t = (k + 0.6) / 4.4
            y, z = y0 + (y1 - y0) * t - 0.012, low + (high - low) * t
            p.sheet2([(x0 + 0.02, y - 0.012, z - 0.018), (x1 - 0.02, y - 0.012, z - 0.018), (x1 - 0.02, y + 0.010, z + 0.018), (x0 + 0.02, y + 0.010, z + 0.018)], "steel", 0.1, back="dark")
    else:
        for k in (0.3, 0.65):
            y, z = y0 + (y1 - y0) * k - 0.008, low + (high - low) * k
            p.quad([(x0 + 0.03, y, z - 0.02), (x1 - 0.03, y, z - 0.02), (x1 - 0.03, y, z + 0.02), (x0 + 0.03, y, z + 0.02)], "dark", 0.1)


def cab(p):
    fine, shown = p.level == 0, p.level < 2
    # Bonnet, narrower and lower at the nose.
    block(p, [(-0.31, -1.50, 0.44), (0.31, -1.50, 0.44), (0.38, -0.90, 0.44), (-0.38, -0.90, 0.44)],
          [(-0.28, -1.48, 0.79), (0.28, -1.48, 0.79), (0.35, -0.90, 0.87), (-0.35, -0.90, 0.87)], ("olive", "olive", None, "olive"), "olive")
    p.pic([(-0.25, -1.508, 0.48), (0.25, -1.508, 0.48), (0.23, -1.494, 0.76), (-0.23, -1.494, 0.76)], "grille")
    # Cab.
    b, t, z0, z1 = 0.55, 0.50, 0.86, 1.20
    block(p, plan(b, -0.90, -0.28, 0.40), plan(b, -0.90, -0.28, z0), ("olive",) * 4)
    lo, hi = plan(b, -0.90, -0.28, z0), plan(t, -0.79, -0.30, z1)
    block(p, lo, hi, ("olive", "olive", "olive", "olive"))
    p.box(-t - 0.02, -0.83, t + 0.02, -0.27, z1, z1 + 0.03, "olive", top="olive", below=fine)
    y = lambda z: -0.90 + 0.11 * (z - z0) / (z1 - z0) - 0.006  # the slope of the windscreen
    x = lambda z: b - 0.05 * (z - z0) / (z1 - z0) + 0.006
    a, c = z0 + 0.04, z1 - 0.03
    for s in (-1, 1):
        l, r = sorted((s * 0.03, s * 0.46))
        p.pic([(l, y(a), a), (r, y(a), a), (r, y(c), c), (l, y(c), c)], "glass")
        q = [(s * x(a), -0.80, a), (s * x(a), -0.38, a), (s * x(c), -0.38, c), (s * x(c), -0.74, c)]
        p.pic(q if s > 0 else [q[1], q[0], q[3], q[2]], "glass")
    if not shown:
        return
    shutter(p, 0.02, 0.48, a - 0.02, c + 0.01, y(a) - 0.02, y(c) - 0.02)  # shut before the driver's mate
    # The driver's own still stands open over the pane, on its stay.
    p.sheet2([(-0.48, -1.10, 1.24), (-0.02, -1.10, 1.24), (-0.02, -0.81, 1.20), (-0.48, -0.81, 1.20)], "olive", 0.12, back="dark")
    for s in (-1, 1):
        p.quad(flank(s, b + 0.003, -0.845, -0.335, 0.42, 0.89), "dark", 0.1)  # the gap round the door
        p.quad(flank(s, b + 0.006, -0.83, -0.35, 0.435, 0.885), "olive", 0.05, 0.3, (0.1, 0.8))
        # Mudguards: up, over and down behind the wheel.
        l, r = sorted((s * 0.33, s * 0.60))
        line = [(-1.46, 0.46), (-1.32, 0.64), (-0.92, 0.64), (-0.78, 0.44)] if fine else [(-1.44, 0.48), (-1.30, 0.64), (-0.86, 0.60)]
        for (ya, za), (yb, zb) in zip(line, line[1:]):
            p.sheet2([(l, ya, za), (r, ya, za), (r, yb, zb), (l, yb, zb)], "olive", 0.12, back="dark")
        p.box(s * 0.43 - 0.055, -1.47, s * 0.43 + 0.055, -1.39, 0.57, 0.68, "olive", top="olive", below=fine)
        p.pic([(s * 0.43 - 0.05, -1.476, 0.575), (s * 0.43 + 0.05, -1.476, 0.575), (s * 0.43 + 0.05, -1.476, 0.675), (s * 0.43 - 0.05, -1.476, 0.675)], "headlamp")
        p.box(s * 0.575 - 0.045, -0.76, s * 0.575 + 0.045, -0.36, 0.30, 0.33, "steel", top="steel", below=True)  # step
        if fine:
            p.pic(flank(s, 0.352, -1.38, -1.02, 0.65, 0.81), "louvres")
            p.tube((s * 0.55, -0.86, 0.95), (s * 0.69, -0.95, 1.00), 0.009, "steel", 3)
            p.box(s * 0.69 - 0.05, -0.965, s * 0.69 + 0.05, -0.945, 0.96, 1.13, "dark", top="steel", below=True)  # mirror
            for k in (-0.11, 0.0, 0.11):  # guard before the lamp
                p.tube((s * 0.43 + k * 0.5, -1.50, 0.56), (s * 0.43 + k * 0.5, -1.50, 0.69), 0.006, "steel", 3)
            p.tube((s * 0.30, -1.56, 0.42), (s * 0.30, -1.62, 0.42), 0.022, "steel", 4, "steel")  # towing hook
    p.box(-0.60, -1.60, 0.60, -1.53, 0.35, 0.47, "olive", top="olive", below=True)  # bumper
    if fine:
        p.tube((-0.20, -1.58, 0.51), (0.20, -1.58, 0.51), 0.04, "steel", 6, "dark")  # winch
        p.drum(0.24, -0.52, 1.23, 1.255, 0.13, "olive", cap="olive", sides=10)  # roof hatch
        p.tube((-0.10, -0.83, 1.0), (-0.24, -1.08, 1.232), 0.007, "steel", 3)  # stay of the open shutter
    p.tube((-0.44, -0.32, 1.22), (-0.47, -0.26, 1.78), 0.008, "dark", 3)  # aerial
    p.tube((0.40, -0.21, 0.60), (0.40, -0.21, 1.30), 0.030, "steel", 6 if fine else 4, "dark")  # exhaust


def chassis(p):
    fine, shown = p.level == 0, p.level < 2
    p.box(-0.24, -1.54, 0.24, 1.56, 0.32, 0.46, "dark", below=fine)
    for y, two in ((-1.10, 0), (0.56, 1), (1.14, 1)):
        for s in (-1, 1):
            p.wheel(s * (0.47 if not two else 0.44), y, 0.27, 0.27, 0.17 if not two else 0.24)
    p.box(-0.58, -0.12, 0.58, 1.58, 0.52, 0.60, "olive", top="olive", below=shown)  # deck
    if not shown:
        return
    if fine:
        p.box(-0.42, -0.06, 0.42, 1.50, 0.45, 0.52, "dark")
    p.pic([(0.58, 1.585, 0.50), (-0.58, 1.585, 0.50), (-0.58, 1.585, 0.60), (0.58, 1.585, 0.60)], "tail")
    # Fuel tank on the right, tool lockers on the left.
    p.tube((0.45, -0.14, 0.37), (0.45, 0.24, 0.37), 0.125, "olive", 10 if fine else 6, "olive")
    p.cube(-0.58, -0.14, -0.34, 0.22, 0.25, 0.50, "olive", ends="case", below=True)
    # Jacks: two behind the cab, two at the tail, arms out and feet on their plates.
    for y in (0.27, 1.50):
        for s in (-1, 1):
            q = 0.68
            p.tube((s * 0.30, y, 0.48), (s * q, y, 0.48), 0.04, "olive", 4)
            p.tube((s * q, y, 0.20), (s * q, y, 0.60), 0.045, "olive", 8 if fine else 5, "olive")
            p.tube((s * q, y, 0.04), (s * q, y, 0.21), 0.026, "steel", 6 if fine else 4)
            p.drum(s * q, y, 0.0, 0.045, 0.10, "steel", cap="steel", sides=8 if fine else 4)
    # On the deck behind the cab: spare wheel, fuse boxes, rolled cover.
    p.wheel_flat(-0.27, -0.17, 0.86, 0.25)
    p.crate(0.20, 0.05, 0.42, 0.22, 0.17, 0.60, 0, "ammo")
    p.crate(0.22, 0.05, 0.34, 0.20, 0.13, 0.77, 4, "crate")
    p.tube((-0.50, 0.30, 0.66), (0.50, 0.30, 0.66), 0.06, "tarp", 8 if fine else 5, "tarp")
    if fine:
        p.crate(-0.28, 0.08, 0.40, 0.16, 0.16, 0.60, -3, "ammo")
        p.jerry(0.51, 0.42, 90, 0.60)
        p.jerry(-0.51, 0.42, 90, 0.60)
        for s in (-1, 1):
            p.sheet2([(s * 0.44 + 0.12, 1.45, 0.16), (s * 0.44 - 0.12, 1.45, 0.16), (s * 0.44 - 0.12, 1.43, 0.50), (s * 0.44 + 0.12, 1.43, 0.50)], "rubber", 0.1)  # mud flaps
            for k in (0.50, 0.68):  # shovel and bar along the edge of the deck
                p.tube((s * 0.592, k, 0.535 + (k - 0.5) * 0.15), (s * 0.592, k + 0.62, 0.535 + (k - 0.5) * 0.15), 0.008, ("steel", "tarp")[k > 0.6], 3)
        p.tube((0.30, 1.36, 0.70), (0.52, 1.36, 0.70), 0.09, "dark", 8, "steel")  # reel of cable to fire from under cover
    for s in (-1, 1):
        p.box(s * 0.56 - 0.03, 1.59, s * 0.56 + 0.03, 1.62, 0.40, 0.50, "steel", top="steel")


def build(sheet, level):
    p = Part(sheet, level)
    chassis(p)
    cab(p)
    launcher(p)
    return p.done()
