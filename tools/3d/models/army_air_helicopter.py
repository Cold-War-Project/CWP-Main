"""The model army_air_helicopter, the transport of an air-mobile brigade of 1955 to 2010, built by tools/3d/army.py.

A generic single-rotor machine: glazed nose, a cabin one can look right through because both side doors are slid back,
benches and two door guns in it, turbine housing on the roof, skids, four still blades. Nose to -y, z = 0 at mid-fuselage."""
from army import *

# y, half width, bottom, top of the hull from nose to fin; the third value says at which levels a ring is kept.
RINGS = [(-1.66, 0.11, -0.27, -0.11, 1), (-1.58, 0.23, -0.36, -0.01, 0), (-1.42, 0.335, -0.43, 0.075, 2), (-1.20, 0.40, -0.455, 0.145, 2),
         (-0.84, 0.43, -0.46, 0.43, 2), (-0.55, 0.43, -0.46, 0.45, 2), (0.24, 0.43, -0.46, 0.45, 2), (0.50, 0.415, -0.43, 0.44, 1),
         (0.80, 0.30, -0.25, 0.41, 0), (1.06, 0.185, -0.05, 0.37, 2), (1.88, 0.075, 0.12, 0.30, 2)]
DOOR = (-0.55, 0.24)  # the open part of the cabin
SILL, HEAD = -0.72, 0.60  # its foot and top as shares of the half height
MAST = -0.12
BLADE = 1.70


def outward(p, points, uvs, centre):
    """A face turned so that it is seen from the side away from centre."""
    q = [np.array(c, float) for c in points]
    n = sum(np.cross(a - q[0], b - q[0]) for a, b in zip(q[1:], q[2:]))
    if n @ (sum(q) / len(q) - np.array(centre, float)) < 0:
        points, uvs = points[::-1], uvs[::-1]
    p.face(points, uvs)


def hull(p):
    """The fuselage as rings of the same outline, glass and door openings by their place in it."""
    side = [(0.36, -1), (0.70, -0.92), (0.93, SILL), (1.0, -0.15), (0.97, HEAD), (0.87, 0.80), (0.66, 0.93), (0.34, 1)]
    if p.level:
        side = [(0.5, -1), (0.94, SILL), (1.0, -0.15), (0.97, HEAD), (0.55, 1)]
    outline = side + [(-u, v) for u, v in reversed(side)]
    n, half = len(outline), len(side)
    uv = p.sheet.uv
    rings = [r for r in RINGS if r[4] >= p.level]
    place = lambda r, k: (outline[k][0] * r[1], r[0], (r[2] + r[3]) / 2 + outline[k][1] * (r[3] - r[2]) / 2)
    for a, b in zip(rings, rings[1:]):
        centre = (0, (a[0] + b[0]) / 2, (a[2] + a[3] + b[2] + b[3]) / 4)
        for k in range(n):
            j = (k + 1) % n
            low, high = sorted((outline[k][1], outline[j][1]))
            flat = low == high  # belly or roof: its rows run across
            cabin = (a[0], b[0]) == DOOR and low >= SILL and high <= HEAD and not flat
            if cabin and p.level < 2:
                continue
            strip, step = "olive", 0.13
            if cabin:
                strip = "dark"
            elif (a[0] == -1.20 and high > 0) or (a[0] == -0.84 and -0.2 < low and high <= HEAD and p.level < 2) or (a[0] == -1.42 and low == SILL and p.level < 2):
                strip = "canopy"
            if strip == "canopy":
                u0, u1 = (0.01, 0.13) if a[0] != -1.20 else (0.02, 0.115)
                rows = [0.05, 0.25] if flat else [0.55 - 0.5 * outline[i][1] for i in (k, j)]
            else:
                u0, u1 = a[0] * step, b[0] * step
                rows = [0.15, 0.6] if flat else [0.5 - 0.47 * outline[i][1] for i in (k, j)]
            outward(p, [place(a, k), place(a, j), place(b, j), place(b, k)], [uv(strip, u0, rows[0]), uv(strip, u0, rows[1]), uv(strip, u1, rows[1]), uv(strip, u1, rows[0])], centre)
    for r, y in ((rings[0], 1), (rings[-1], 1)):
        outward(p, [place(r, k) for k in range(n)], [uv("olive", 0.1 + 0.02 * c[0], 0.5 - 0.3 * c[1]) for c in outline], (0, 0, 0))


def slab(p, root, tip, thick, strip, edge=None, rim=False):
    """Wing, fin or blade: two outlines of (front, rear) points, each given as a point; thick is the offset to either side."""
    a, b, c, d = (np.array(q, float) for q in (*root, *tip))
    t = np.array(thick, float)
    mid = (a + b + c + d) / 4
    uv = p.sheet.uv
    long = max(np.linalg.norm((c + d - a - b) / 2) * 0.13, 0.03)
    for s in (1, -1):
        outward(p, [tuple(q + s * t) for q in (a, b, d, c)], [uv(strip, 0.3, 0.1), uv(strip, 0.3, 0.9), uv(strip, 0.3 + long, 0.9), uv(strip, 0.3 + long, 0.1)], mid)
    if p.level < 2 or rim:
        for q, r in ((a, c), (b, d), (c, d)):
            outward(p, [tuple(q + t), tuple(r + t), tuple(r - t), tuple(q - t)], [uv(edge or strip, 0.3, 0.2), uv(edge or strip, 0.4, 0.2), uv(edge or strip, 0.4, 0.4), uv(edge or strip, 0.3, 0.4)], mid)


def rotor(p, z):
    """Four still blades, lifted a little towards their tips by the weight they carry, pale at the ends."""
    fine = p.level < 2
    if fine:
        p.drum(0, MAST, 0.60, z - 0.02, 0.045, "steel", sides=(8, 5)[p.level])
        p.drum(0, MAST, 0.64, 0.69, 0.10, "dark", cap="steel", sides=(10, 6)[p.level])
        p.drum(0, MAST, z - 0.035, z + 0.045, 0.105, "steel", r1=0.075, cap="steel", sides=(10, 6)[p.level])
    else:
        p.drum(0, MAST, 0.55, z + 0.03, 0.06, "steel", cap="steel", sides=3)
    for k in range(4):
        a = math.radians(41 + 90 * k)
        along, across = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
        spot = lambda r, c: np.array((0, MAST, z + 0.045 * (r / BLADE) ** 2)) + along * r + across * c + np.array((0, 0, 0.10 * c))
        if fine:
            p.tube(spot(0.08, 0), spot(0.36, 0), 0.028, "steel", (5, 3)[p.level])
        if p.level == 0:
            p.tube(spot(0.24, 0.075), (0.085 * along[0] + 0.05 * across[0], MAST + 0.085 * along[1] + 0.05 * across[1], 0.68), 0.010, "steel", 3)  # pitch link
        stops = (0.30, 0.95, BLADE - 0.14, BLADE) if p.level == 0 else (0.30, BLADE - 0.16, BLADE) if fine else (0.05, BLADE)
        for r0, r1 in zip(stops, stops[1:]):
            slab(p, (spot(r0, -0.035), spot(r0, 0.065)), (spot(r1, -0.035), spot(r1, 0.065)), (0, 0, 0.007), "brass" if r1 == BLADE and fine else "night", "brass" if r1 == BLADE and fine else "dark", rim=True)


def tail(p):
    fine = p.level < 2
    slab(p, ((0, 1.58, 0.24), (0, 1.94, 0.16)), ((0, 1.87, 0.80), (0, 2.06, 0.80)), (0.022, 0, 0), "olive", rim=True)
    if p.level == 0:
        slab(p, ((0, 1.66, 0.13), (0, 1.90, 0.13)), ((0, 1.80, -0.04), (0, 1.93, -0.04)), (0.016, 0, 0), "olive")
        p.tube((0, 1.86, 0.0), (0, 2.08, -0.14), 0.012, "steel", 4, "steel")  # keeps the tail rotor off the ground
    for s in (-1, 1):
        slab(p, ((s * 0.09, 1.30, 0.24), (s * 0.09, 1.53, 0.23)), ((s * 0.47, 1.37, 0.25), (s * 0.47, 1.54, 0.24)), (0, 0, 0.012), "olive", rim=True)
        if p.level == 0:
            slab(p, ((s * 0.47, 1.33, 0.15), (s * 0.47, 1.55, 0.15)), ((s * 0.47, 1.40, 0.37), (s * 0.47, 1.57, 0.37)), (0.010, 0, 0), "olive")
    hub = np.array((-0.10, 1.90, 0.67))
    if fine:
        p.tube((-0.01, 1.90, 0.67), (-0.135, 1.90, 0.67), 0.035, "steel", (6, 4)[p.level], "steel")
    for k in range(4 if fine else 2):
        a = math.radians(38 + 90 * k)
        d, e = np.array((0, math.cos(a), math.sin(a))), np.array((0, -math.sin(a), math.cos(a)))
        for r0, r1, strip in ((0.03, 0.25, "night"), (0.25, 0.31, "brass")) if fine else ((-0.31, 0.31, "night"),):
            slab(p, (hub + d * r0 - e * 0.028, hub + d * r0 + e * 0.028), (hub + d * r1 - e * 0.028, hub + d * r1 + e * 0.028), (0.006, 0, 0), strip)
    # one plain pale band round the boom, the only marking
    if fine:
        (y0, w0, b0, t0), (y1, w1, b1, t1) = RINGS[-2][:4], RINGS[-1][:4]
        at = lambda y, u, v: ((w0 + (w1 - w0) * (y - y0) / (y1 - y0) + 0.004) * u, y, ((b0 + t0) + (b1 + t1 - b0 - t0) * (y - y0) / (y1 - y0)) / 2 + v * ((t0 - b0) + (t1 - b1 - t0 + b0) * (y - y0) / (y1 - y0)) / 2)
        for s in (-1, 1):
            q = [at(1.14, s, -0.15), at(1.23, s, -0.15), at(1.23, 0.97 * s, HEAD), at(1.14, 0.97 * s, HEAD)]
            q = [(x + s * 0.003, y, z) for x, y, z in q]
            p.quad(q if s > 0 else [q[1], q[0], q[3], q[2]], "sand", 0.03, 0.2)


def housing(p):
    """Gearbox and turbine on the roof, intakes in front, jet pipe behind."""
    stations = [(-0.58, 0.15, 0.50), (-0.40, 0.235, 0.61), (0.42, 0.225, 0.62), (0.78, 0.13, 0.55)]
    if p.level == 2:
        stations = [stations[0], stations[2], stations[3]]
    uv = p.sheet.uv
    line = lambda r: [(-r[1], r[0], 0.36), (-r[1], r[0], r[2] - 0.07), (-r[1] * 0.62, r[0], r[2]), (r[1] * 0.62, r[0], r[2]), (r[1], r[0], r[2] - 0.07), (r[1], r[0], 0.36)]
    rows = (0.9, 0.35, 0.1, 0.5, 0.35, 0.9)
    for a, b in zip(stations, stations[1:]):
        for k in range(5):
            q, r = line(a), line(b)
            outward(p, [q[k], q[k + 1], r[k + 1], r[k]], [uv("olive", c * 0.16 + 0.4, t) for c, t in ((a[0], rows[k]), (a[0], rows[k + 1]), (b[0], rows[k + 1]), (b[0], rows[k]))], (0, (a[0] + b[0]) / 2, 0.45))
    for r, strip in ((stations[0], "dark"), (stations[-1], "steel")):
        outward(p, line(r), [uv(strip, 0.3 + 0.1 * c[0], 0.5) for c in line(r)], (0, 0, 0.45))
    if p.level == 2:
        return
    p.tube((0, 0.72, 0.485), (0, 0.98, 0.52), 0.085, "steel", (10, 6)[p.level], "dark")  # jet pipe
    for s in (-1, 1):  # side intakes and cooling louvres
        x = s * 0.24
        for y0, y1, name in ((-0.34, -0.10, "louvres"), (0.10, 0.34, "louvres")):
            q = [(x, y0, 0.45), (x, y1, 0.45), (x * 0.995, y1, 0.54), (x * 0.995, y0, 0.54)]
            p.pic(q if s > 0 else [q[1], q[0], q[3], q[2]], name)


def cabin(p):
    """What one sees through the open doors."""
    y0, y1 = DOOR
    half, mid = 0.455, -0.005
    low, high, w = mid + SILL * half, mid + HEAD * half, 0.40
    p.quad([(-w, y0, low), (w, y0, low), (w, y1, low), (-w, y1, low)], "steel", 0.4)
    p.quad([(-w - 0.01, y1, high), (w + 0.01, y1, high), (w + 0.01, y0, high), (-w - 0.01, y0, high)], "dark", 0.3)
    wall = [(-w, low), (w, low), (0.43, -0.07), (0.417, high), (-0.417, high), (-0.43, -0.07)]
    for y, strip in ((y0, "steel"), (y1, "tarp")):
        outward(p, [(x, y, z) for x, z in wall], [p.sheet.uv(strip, 0.3 + 0.28 * x, 0.5 - z * 1.3) for x, z in wall], (0, y - (1 if y == y0 else -1), 0))
    for y, s in ((y1 - 0.10, 1), (y0 + 0.10, -1)):  # benches along both bulkheads
        a, b = sorted((y - 0.10 * s, y + 0.09 * s))
        p.box(-0.37, a, 0.37, b, low + 0.13, low + 0.17, "tarp", top="tarp", below=p.level == 0)
        back = y + 0.075 * s
        p.box(-0.37, min(back, back + 0.02 * s), 0.37, max(back, back + 0.02 * s), low + 0.17, high - 0.06, "tarp", top="tarp")
        if p.level == 0:
            for x in (-0.34, 0, 0.34):
                p.tube((x, y - 0.08 * s, low), (x, y - 0.08 * s, low + 0.13), 0.010, "steel", 3)
    for x, turn in ((-0.24, 4), (0.24, -5)):
        man(p, x, y1 - 0.12, low + 0.17, turn)
        if p.level == 0:
            man(p, x * 0.9, y0 + 0.12, low + 0.17, 180 + turn)
    for s in (-1, 1):
        man(p, s * 0.29, -0.045, low + 0.14, s * 70, True)
    p.crate(0.0, -0.16, 0.26, 0.15, 0.13, low, 12, "ammo")


def man(p, x, y, seat, turn, gunner=False):
    """Soldier on a bench, facing -y before the turn; the gunner kneels and reaches for his gun. No face, no badges."""
    fine = p.level == 0
    with p.at(x, y, turn, seat):
        p.drum(0, 0.0, 0.0, 0.20, 0.070, "net", r1=0.085, sides=(7, 4)[p.level])
        p.dome(0, -0.005, 0.20, 0.085, 0.04, "net")
        if fine:
            p.drum(0, -0.012, 0.215, 0.275, 0.040, "sand", sides=6)
        p.dome(0, -0.005, 0.262, 0.060, 0.062, "olive")
        for s in (-1, 1) if fine else ():
            knee = (s * 0.055, -0.17, 0.015)
            p.tube((s * 0.04, 0, 0.03), knee, 0.036, "net", 4, "net")
            p.tube(knee, (s * 0.055, -0.15 if not gunner else 0.02, -0.13), 0.028, "net", 4, "dark")
            hand = (s * 0.03, -0.21, 0.135) if gunner else (s * 0.05, -0.15, 0.06)
            p.tube((s * 0.095, 0, 0.19), hand, 0.026, "net", 4, "sand")
        if fine and not gunner:
            p.tube((0.03, -0.13, -0.12), (0.01, -0.12, 0.17), 0.012, "dark", 4)  # rifle between his knees


def gun(p, s):
    """Machine gun on a post at the sill, aimed out and a little forward."""
    sill = -0.33
    foot, head = np.array((s * 0.43, -0.10, sill)), np.array((s * 0.50, -0.10, sill + 0.24))
    aim = np.array((s * 0.88, -0.42, -0.20))
    aim /= np.linalg.norm(aim)
    p.tube(foot, head, 0.017, "steel", (5, 3)[p.level])
    p.tube(head - aim * 0.13, head + aim * 0.13, 0.036, "dark", 4, "steel")
    p.tube(head + aim * 0.13, head + aim * 0.42, 0.015, "dark", (5, 3)[p.level], "dark")
    if p.level == 0:
        p.tube(head + aim * 0.36, head + aim * 0.43, 0.022, "steel", 5, "dark")
        p.tube(head - aim * 0.13, head - aim * 0.19 + np.array((0, 0, 0.03)), 0.012, "dark", 3, "dark")
        side = np.array((-aim[1], aim[0], 0)) * 0.075
        p.tube(head + side + np.array((0, 0, -0.07)), head + side + np.array((0, 0, 0.02)), 0.05, "olive", 4, "olive")  # belt box
        p.tube(head + side + np.array((0, 0, 0.02)), head + np.array((0, 0, 0.035)), 0.014, "brass", 3)


def doors(p, s):
    """Sliding door, pushed back along its rail, standing off the hull."""
    x0, x1 = s * 0.437, s * 0.462
    a, b = sorted((x0, x1))
    y0, y1, low, high = 0.27, 0.86, -0.33, 0.28
    turn = lambda q: q if s > 0 else [q[1], q[0], q[3], q[2]]
    p.box(a, y0, b, y1, low, high, "olive", top="olive", below=p.level == 0)
    out = x1 + s * 0.004
    for c, d in ((y0 + 0.05, y0 + 0.27), (y0 + 0.32, y1 - 0.05)):
        p.quad(turn([(out, c, 0.0), (out, d, 0.0), (out, d, 0.21), (out, c, 0.21)]), "canopy", 0.115, 0.01)
    if p.level == 0:
        p.tube((s * 0.445, DOOR[0], 0.295), (s * 0.455, y1, 0.295), 0.012, "steel", 4, "steel")
        p.tube((s * 0.47, y0 + 0.05, -0.12), (s * 0.47, y0 + 0.05, -0.04), 0.009, "dark", 3)


def skids(p):
    n = (6, 4, 3)[p.level]
    for s in (-1, 1):
        x, z = s * 0.53, -0.74
        p.tube((x, -1.12, z), (x, 0.56, z), 0.026, "steel", n, "steel" if p.level < 2 else None)
        if p.level < 2:
            p.tube((x, -1.11, z), (x, -1.27, z + 0.09), 0.024, "steel", n, "steel")
            for y in (-0.78, 0.22):
                knee = (s * 0.43, y, -0.56)
                p.tube((s * 0.16, y, -0.45), knee, 0.024, "olive", n)
                p.tube(knee, (x, y, z), 0.024, "olive", n)
        else:
            for y in (-0.78, 0.22):
                p.tube((s * 0.2, y, -0.44), (x, y, z), 0.026, "olive", 3)
        if p.level == 0:
            p.box(min(s * 0.45, s * 0.52), -0.66, max(s * 0.45, s * 0.52), 0.12, -0.615, -0.60, "steel", top="dark", below=True)  # step
            for y in (-0.58, 0.04):
                p.tube((s * 0.485, y, -0.61), (s * 0.40, y, -0.42), 0.010, "steel", 3)


def nose(p):
    """Posts of the windscreen, lamp, aerials, wipers."""
    a, b = RINGS[3], RINGS[4]
    spot = lambda r, u, v: (u * r[1], r[0], (r[2] + r[3]) / 2 + v * (r[3] - r[2]) / 2)
    p.tube(spot(a, 0, 1.01), spot(b, 0, 1.01), 0.018, "olive", (4, 3)[p.level])
    for s in (-1, 1):  # between windscreen and cockpit door
        p.tube(spot(b, 1.0 * s, -0.15), spot(b, 0.97 * s, HEAD + 0.02), 0.016, "olive", (4, 3)[p.level])
    if p.level:
        return
    for s in (-1, 1):
        p.tube(spot(a, 0.97 * s, HEAD), spot(b, 0.97 * s, HEAD), 0.014, "olive", 4)
        p.tube((s * 0.05, -1.20, 0.155), (s * 0.19, -1.03, 0.29), 0.007, "dark", 3)
        p.tube((s * 0.17, -1.54, -0.02), (s * 0.17, -1.72, -0.02), 0.008, "steel", 3, "steel")  # pitot tubes
    p.tube((0, -1.40, -0.41), (0, -1.45, -0.49), 0.055, "steel", 8, "steel")
    p.pic([(-0.04, -1.485, -0.50), (0.04, -1.485, -0.50), (0.04, -1.468, -0.43), (-0.04, -1.468, -0.43)], "headlamp")
    p.tube((0, 1.0, 0.37), (0.0, 1.10, 0.62), 0.007, "steel", 3)
    p.dome(0, 1.30, 0.335, 0.03, 0.05, "brass")
    p.cube(-0.10, -1.46, 0.10, -1.32, 0.05, 0.085, "olive", top="louvres")


def build(sheet, level):
    p = Part(sheet, level)
    hull(p)
    housing(p)
    rotor(p, 0.86)
    tail(p)
    skids(p)
    if level < 2:
        cabin(p)
        nose(p)
        for s in (-1, 1):
            gun(p, s)
            doors(p, s)
    return p.done()
