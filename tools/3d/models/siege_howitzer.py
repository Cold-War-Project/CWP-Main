"""The model siege_howitzer, built by tools/3d/field.py: the ammunition dump of a 155 mm battery.

The game sets it down beside its own animated guns, five times in a front and turned any way. So it is no gun, it has no
front or back side that must stay hidden, and nothing reaches further than 1.1 from the middle.
"""
from field import *

LONG, R = 0.40, 0.052  # a 155 mm shell, a little stout so that it still reads from the map


def turned(p, foot, way, profile, strips, sides, ends=(None, None)):
    """Round body along `way` from `foot`. profile: (radius, distance) from foot to tip; a radius of 0 closes the tip.
    ends: strips that close the foot and the tip."""
    foot, way = np.array(foot, float), np.array(way, float)
    way /= np.linalg.norm(way)
    u = np.cross(way, (0, 0, 1.0) if abs(way[2]) < 0.9 else (0, 1.0, 0))
    u /= np.linalg.norm(u)
    v, uv = np.cross(way, u), p.sheet.uv
    at = lambda r, d, k: tuple(foot + way * d + r * (math.cos(2 * math.pi * (k + 0.5) / sides) * u + math.sin(2 * math.pi * (k + 0.5) / sides) * v))
    for (r0, d0), (r1, d1), strip in zip(profile, profile[1:], strips):
        for k in range(sides):
            a, b = 0.13 + 0.12 * k / sides, 0.13 + 0.12 * (k + 1) / sides
            ring = [(at(r0, d0, k), uv(strip, a, 0.9)), (at(r0, d0, k + 1), uv(strip, b, 0.9)), (at(r1, d1, k + 1), uv(strip, b, 0.1)), (at(r1, d1, k), uv(strip, a, 0.1))]
            if r1 < 1e-6:
                ring.pop(2)
            p.face([q for q, _ in ring], [t for _, t in ring])
    for strip, (r, d), order in ((ends[0], profile[0], -1), (ends[1], profile[-1], 1)):
        if strip:
            spots = [(at(r, d, k), uv(strip, 0.3 + 0.01 * math.cos(2 * math.pi * k / sides), 0.5 + 0.3 * math.sin(2 * math.pi * k / sides))) for k in range(sides)][::order]
            p.face([q for q, _ in spots], [t for _, t in spots])


def shell(p, foot, way=(0, 0, 1), lying=False, fat=1.0):
    """Olive body, copper driving band near the foot, yellow ring and steel plug at the nose."""
    r, n = R * fat, ((7, 5, 4) if not lying else (6, 4, 4))[p.level]
    end = ("steel" if lying else None, None)
    if p.level == 2:
        turned(p, foot, way, [(r, 0), (r, LONG * 0.55), (0, LONG)], ["olive", "olive"], n, end)
    elif p.level == 1:
        turned(p, foot, way, [(r, 0), (r, LONG * 0.55), (r * 0.52, LONG * 0.84), (0, LONG)], ["olive", "olive", "steel"], n, end)
    elif lying:  # half hidden by timber or cart, so its nose is simpler
        turned(p, foot, way, [(r, 0), (r, LONG * 0.10), (r, LONG * 0.55), (r * 0.52, LONG * 0.84), (0, LONG)], ["brass", "olive", "olive", "steel"], n, end)
    else:
        turned(p, foot, way, [(r, 0), (r, LONG * 0.09), (r, LONG * 0.55), (r * 0.62, LONG * 0.80), (r * 0.46, LONG * 0.87), (0, LONG)],
               ["brass", "olive", "olive", "brass", "steel"], n, end)


def pallet(p, x0, y0, x1, y1):
    """Boards on two bearers."""
    if p.level:
        p.cube(x0, y0, x1, y1, 0, 0.06, "planks")
        return
    p.cube(x0, y0, x1, y1, 0.035, 0.06, "planks", below=True)
    for x in (x0 + 0.06, x1 - 0.06):
        p.cube(x - 0.03, y0 + 0.01, x + 0.03, y1 - 0.01, 0, 0.035, "planks")


def standing(p):
    """Shells on their feet on a pallet, two already taken."""
    pallet(p, -0.29, -0.23, 0.29, 0.23)
    if p.level == 2:
        for x in (-0.19, 0, 0.19):
            for y in (-0.11, 0.11):
                shell(p, (x, y, 0.06), fat=1.6)
        return
    for i in range(4):
        for j in range(3):
            if (i, j) not in ((3, 0), (2, 0)):
                shell(p, (-0.20 + 0.133 * i, -0.145 + 0.145 * j, 0.06))


def rack(p):
    """Timber rack with two tiers of shells, noses to -y."""
    w, y0, y1 = 0.27, -0.13, 0.13
    if p.level == 2:
        p.cube(-w, y0 - 0.03, w, y1 + 0.05, 0, 0.37, "shells", "planks", "olive")
        return
    for z in (0.05, 0.22):
        for y in (y0, y1):
            if p.level == 0 or z > 0.1:
                p.beam((-w, y, z), (w, y, z), 0.035, "pole")
        for i in range(4):
            if i != (2 if z > 0.1 else 1 if p.level else None):  # one is out; at level 1 one more, behind the posts
                shell(p, (-0.18 + 0.12 * i, 0.20, z + 0.018 + R), (0, -1, 0), True)
    for x in (-w, w):
        for y in (y0, y1):
            p.cube(x - 0.02, y - 0.02, x + 0.02, y + 0.02, 0, 0.42, "pole")
        if p.level == 0:
            p.beam((x, y0, 0.40), (x, y1, 0.40), 0.03, "pole")


def canisters(p):
    """Powder canisters lying in a heap, light lids at both ends."""
    if p.level == 2:
        p.cube(-0.17, -0.26, 0.17, 0.26, 0, 0.19, "drum", "drum", "steel")
        return
    r, n = 0.058, (7, 5)[p.level]
    for x, z, y in ((-0.12, 0, 0.01), (0, 0, -0.015), (0.12, 0, 0.02), (-0.06, 1, 0.0), (0.06, 1, -0.03)):
        foot = (x, y + 0.26, r + z * 1.74 * r)
        if p.level:
            turned(p, foot, (0, -1, 0), [(r, 0), (r, 0.52)], ["drum"], n, ("concrete", "concrete"))
        else:
            turned(p, foot, (0, -1, 0), [(r, 0), (r, 0.05), (r, 0.47), (r, 0.52)], ["concrete", "drum", "concrete"], n, ("concrete", "concrete"))


def covered(p):
    """Crated charges, half under a tarpaulin that hangs lower at the back."""
    w, d, h = 0.36, 0.21, 0.42
    if p.level == 2:
        p.cube(-w, -d, w, d, 0, 0.25, "crate", "dark")
        p.cube(-w * 1.05, -d * 1.08, w * 1.05, d * 1.08, 0.22, h, "tarp", below=True)
        return
    for x in (-0.18, 0.18):
        for z in (0, 0.20)[:2 - (p.level > 0)]:
            p.crate(x, 0, 0.35, 2 * d, 0.195, z)
    if p.level:
        p.crate(0, 0, 0.71, 2 * d, 0.195, 0.20)
    # The cloth: a rim round the top, a hem that swings in and out below it, a low ridge along the middle.
    n = (4, 2)[p.level]
    line = [(-w + 2 * w * i / n, -d) for i in range(n)] + [(w, -d), (w, 0)] + [(w - 2 * w * i / n, d) for i in range(n)] + [(-w, d), (-w, 0)]
    rim = [(x * 1.03, y * 1.04, h - 0.01 + (0.045 if y == 0 else 0)) for x, y in line]
    hem = []
    for i, (x, y) in enumerate(line):
        out = 1.10 + 0.05 * (i % 2)
        hem.append((x * out, y * (out + 0.10), (0.27 if y < 0 else 0.20 if y == 0 else 0.11) - 0.035 * (i % 2)))
    m = len(line)
    for i in range(m):
        j = (i + 1) % m
        p.quad([hem[i], hem[j], rim[j], rim[i]], "tarp", 0.15, 0.09 * i)
    left, right, half = rim[-1], rim[n + 1], n + 1
    for i in range(n):
        ridge = lambda k: tuple(np.array(left) + (np.array(right) - left) * k / n)
        p.quad([rim[i], rim[i + 1], ridge(i + 1), ridge(i)], "tarp", 0.2, 0.2 * i)
        p.quad([rim[half + 1 + i], rim[half + 2 + i], ridge(n - i - 1), ridge(n - i)], "tarp", 0.2, 0.2 * i)


def cart(p):
    """Two-wheeled hand cart, resting on its handles, with two shells aboard."""
    if p.level == 2:
        p.cube(-0.17, -0.26, 0.17, 0.22, 0.10, 0.24, "planks")
        for x in (-0.20, 0.20):
            p.wheel(x, 0, 0.14, 0.14, 0.05)
        return
    for x in (-0.205, 0.205):
        p.wheel(x, 0, 0.14, 0.14, 0.045)
    p.cube(-0.165, -0.27, 0.165, 0.22, 0.15, 0.18, "planks", below=True)
    for x in (-0.15, 0.15):
        p.beam((x, 0.20, 0.165), (x * 0.9, 0.52, 0.02), 0.028, "pole")
        p.sheet2([(x, -0.27, 0.18), (x, 0.22, 0.18), (x, 0.22, 0.23), (x, -0.27, 0.23)], "planks", 0.3)
    if p.level == 0:
        p.beam((-0.15, 0.50, 0.03), (0.15, 0.50, 0.03), 0.026, "pole")
        p.beam((-0.20, 0, 0.14), (0.20, 0, 0.14), 0.03, "steel")
    for x in (-0.065, 0.065):
        shell(p, (x, 0.18, 0.18 + R), (0, -1, 0), True)


def case(p, x, y, turn, z=0.0, up=False):
    """Spent brass case; its mouth is a black disc."""
    r, long, n = 0.05, 0.26, (7, 5, 4)[p.level]
    a = math.radians(turn)
    foot, way = ((x, y, z), (0, 0, 1)) if up else ((x, y, z + r), (math.cos(a), math.sin(a), 0))
    if p.level == 0:
        turned(p, foot, way, [(r * 1.12, 0), (r, 0.02), (r * 0.92, long)], ["brass", "brass"], n, ("brass", "dark"))
    else:
        turned(p, foot, way, [(r, 0), (r * 0.92, long)], ["brass"], n, ("brass", "dark"))


def build(sheet, level):
    p = Part(sheet, level)
    p.floor([(-0.80, -0.58), (-0.42, -0.74), (0.30, -0.80), (0.74, -0.58), (0.84, 0.10), (0.70, 0.60), (-0.5, 0.66), (-0.84, 0.15)])
    # A low wall shelters the charges; the dump is open on the other sides.
    p.sandbags(p.curve([(-0.91, 0.18), (-0.79, 0.62), (-0.35, 0.86), (0.25, 0.90), (0.72, 0.74)], 0.36), 0.30, 0.20)
    with p.at(-0.32, 0.40, 8):
        covered(p)
    with p.at(0.46, 0.36, -12):
        rack(p)
    with p.at(-0.42, -0.30, 6):
        standing(p)
    with p.at(0.34, -0.54, 32):
        cart(p)
    with p.at(0.82, -0.10, 12):
        canisters(p)
    # Fuze boxes by the pallet, one open.
    p.ammo(-0.88, -0.22, 82, 0, level == 0)
    if level < 2:
        p.ammo(0.10, -0.02, -14)
        p.ammo(0.11, -0.02, 10, 0.17, level == 0)
    # Spent cases thrown together at the front.
    heap = [(-0.52, -0.78, 20, 0), (-0.18, -0.72, 100, 0), (-0.72, -0.62, -35, 0), (-0.46, -0.90, -6, 0), (-0.45, -0.84, 38, 0.085)]
    for x, y, turn, z in heap[:(5, 2, 2)[level]]:
        case(p, x, y, turn, z)
    if level < 2:
        case(p, -0.78, -0.50, 0, up=True)
    if level == 0:
        p.bag(0.80, -0.70, 0, 38)
        case(p, -0.05, -0.90, 0, up=True)
        p.bag(0.94, -0.50, 0, 64)
    return p.done()
