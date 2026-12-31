"""The model army_gun_towed, a 155 mm towed howitzer of 1946 to 1960, built by tools/3d/army.py.

In position, its crew away: trails spread, the firing jack down under the axle, the tube raised over a split shield. From
the map it is read by four things: the long tube with its brake, the shield with the two balance horns above it, the two
fat tyres and the V of the trails. The kit lies between and beside the trails, inside the width of a tank.
"""
from army import *

RAISE = 19.0  # degrees
TRUNNION = (0.0, -0.26, 0.68)
REACH = 1.92  # trunnion to muzzle
SPOTS = {"loc_cannon": (0.0, TRUNNION[1] - (REACH + 0.03) * math.cos(math.radians(RAISE)), TRUNNION[2] + (REACH + 0.03) * math.sin(math.radians(RAISE)))}


@contextmanager
def raised(p, pitch):
    """What follows is turned about the x axis through the origin of p.at: a positive pitch lifts -y."""
    c, s, keep = math.cos(math.radians(pitch)), math.sin(math.radians(pitch)), p.face
    p.face = lambda points, uvs: keep([(x, y * c + z * s, z * c - y * s) for x, y, z in points], uvs)
    try:
        yield
    finally:
        del p.face  # the method of the class shows again


def turned(p, a, b, profile, strips, sides, ends=(None, None)):
    """Round body on the line a to b. profile: (distance from a, radius); strips: one name, or one for each piece.
    The strip runs along the body and its rows from the lit top to the dusty belly, so facets do not show as planks."""
    a, way = np.array(a, float), np.array(b, float) - np.array(a, float)
    way /= np.linalg.norm(way)
    u = np.cross(way, (0, 0, 1.0) if abs(way[2]) < 0.9 else (0, 1.0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(way, u)
    spokes = [math.cos(t) * u + math.sin(t) * v for t in (2 * math.pi * (k + 0.5) / sides for k in range(sides))]
    at = lambda d, r, k: tuple(a + way * d + r * spokes[k % sides])
    strips = [strips] * (len(profile) - 1) if isinstance(strips, str) else strips
    for (d0, r0), (d1, r1), strip in zip(profile, profile[1:], strips):
        for k in range(sides):
            ring = [(d0, r0, k), (d0, r0, k + 1), (d1, r1, k + 1), (d1, r1, k)]
            if r1 < 1e-6:
                ring.pop(2)
            elif r0 < 1e-6:
                ring.pop(1)
            p.face([at(*q) for q in ring], [p.sheet.uv(strip, 0.1 + 0.8 * d + 0.3 * r, 0.5 - 0.36 * spokes[q % sides][2]) for d, r, q in ring])
    for strip, (d, r), order in ((ends[0], profile[0], -1), (ends[1], profile[-1], 1)):
        if strip:
            p.face([at(d, r, k) for k in range(sides)][::order],
                   [p.sheet.uv(strip, 0.3 + 0.02 * math.cos(2 * math.pi * k / sides), 0.5 + 0.3 * math.sin(2 * math.pi * k / sides)) for k in range(sides)][::order])


def bar(p, a, b, first, last, strip="olive", ends=True):
    """Box girder from a to b, upright; first and last are its (width, height) at either end."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a)[:2] / np.linalg.norm((b - a)[:2])
    side = np.array((d[1], -d[0], 0.0))  # to the right of the walk
    ring = lambda q, w, h: [tuple(q + side * i * w / 2 + np.array((0, 0, j * h / 2))) for i, j in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
    r, t, long = ring(a, *first), ring(b, *last), np.linalg.norm(b - a)
    p.quad([r[0], t[0], t[1], r[1]], strip, long * 0.33)
    p.quad([r[1], t[1], t[2], r[2]], strip, long * 0.33, 0.3, (0.1, 0.5))
    p.quad([t[3], r[3], r[2], t[2]], strip, long * 0.33)
    if p.level == 0:
        p.quad([r[3], t[3], t[0], r[0]], "dark", 0.1)
    if ends:
        p.quad([t[0], t[3], t[2], t[1]], strip, 0.06)
        p.quad([r[3], r[0], r[1], r[2]], strip, 0.06)


def plate(p, points, thick, strip="olive"):
    """Flat convex plate, points anticlockwise seen from the front; its back lies `thick` behind. Without a rim at
    level 2, where the two sides lie so close that nobody looks in between."""
    thick = thick if p.level < 2 else 0.003
    q = [np.array(c, float) for c in points]
    n = np.cross(q[1] - q[0], q[2] - q[0])
    back = [c - n / np.linalg.norm(n) * thick for c in q]
    along = 0 if abs(n[0]) < 0.7 * np.linalg.norm(n) else 1
    lo, hi = min(c[along] for c in q), max(c[along] for c in q)
    z0, z1 = min(c[2] for c in q), max(c[2] for c in q)
    repeat = 0.17 * (hi - lo)  # keeps the weld seams a plate's width apart, else it looks like planks
    spot = lambda c: p.sheet.uv(strip, 0.2 + (c[along] - lo) / (hi - lo) * repeat, 0.95 - 0.88 * (c[2] - z0) / (z1 - z0))
    p.face([tuple(c) for c in q], [spot(c) for c in q])
    p.face([tuple(c) for c in back[::-1]], [spot(c) for c in back[::-1]])
    if p.level < 2:
        for i in range(len(q)):
            j = (i + 1) % len(q)
            p.quad([tuple(back[i]), tuple(back[j]), tuple(q[j]), tuple(q[i])], strip, 0.05, 0.4, (0.1, 0.2))


def tyre(p, s):
    """Pneumatic tyre with a dished olive wheel, s the side it stands on."""
    x, y, r, wide = s * 0.62, -0.26, 0.31, 0.22
    if p.level:
        p.level -= 1  # rounder than field.py's: these are the largest curves on the gun
        p.wheel(x, y, r, r, wide)
        p.level += 1
        return
    n, out = 16, x + s * wide / 2
    inn = x - s * wide / 2
    turned(p, (inn, y, r), (out, y, r), [(0.02, 0.17), (0, 0.26), (0.035, 0.30), (wide - 0.035, 0.30), (wide, 0.26), (wide - 0.05, 0.16)], "rubber", n)
    turned(p, (inn, y, r), (out, y, r), [(wide - 0.05, 0.16), (wide - 0.075, 0.10), (wide - 0.02, 0.075), (wide + 0.01, 0.045)], ["olive", "olive", "steel"], 10, (None, "olive"))
    turned(p, (out, y, r), (inn, y, r), [(wide - 0.02, 0.17), (wide - 0.05, 0.09)], "olive", 10, (None, "dark"))
    for k in range(n):  # blocks of the cross-country tread, one on each flat of the tyre, by turns left and right
        a, b = (2 * math.pi * (k + e) / n for e in (0.62, 1.16))
        left = (k % 2 == 0)
        x0, x1 = (x - 0.090, x + 0.025) if left else (x - 0.025, x + 0.090)
        ring = [(y + h * math.cos(t), r + h * math.sin(t)) for t, h in ((a, 0.290), (a, 0.309), (b, 0.309), (b, 0.290))]
        for i, j in ((0, 1), (1, 2), (2, 3)):
            p.quad([(x0, *ring[i]), (x0, *ring[j]), (x1, *ring[j]), (x1, *ring[i])], "rubber", 0.05)
        q = [(x0 if left else x1, *c) for c in ring]
        p.quad(q if left else q[::-1], "rubber", 0.05)


def tube(p):
    """Everything that is raised, its trunnion at the origin and the bore along -y."""
    n = (12, 8, 6)[p.level]
    end = REACH
    if p.level == 2:
        turned(p, (0, 0.42, 0), (0, -end, 0), [(0, 0.085), (1.1, 0.075), (0.42 + end - 0.2, 0.052)], "olive", n)
        turned(p, (0, -end + 0.2, 0), (0, -end, 0), [(0, 0.09), (0.2, 0.09)], "olive", n, ("olive", "dark"))
        p.box(-0.11, 0.28, 0.11, 0.56, -0.11, 0.11, "olive", top="olive")
        p.box(-0.075, -0.95, 0.075, 0.40, -0.21, -0.06, "olive", top="dark", below=True)
        p.box(-0.055, -0.62, 0.055, 0.34, 0.06, 0.17, "olive", top="olive")
        return
    # Barrel: jacket, hoop, tube, then a brake with two baffles and black gaps between them.
    turned(p, (0, 0.34, 0), (0, -end, 0), [(0, 0.092), (0.80, 0.092), (0.83, 0.076), (1.35, 0.070), (0.34 + end - 0.235, 0.052)] if p.level == 0
           else [(0, 0.092), (0.80, 0.090), (0.34 + end - 0.235, 0.052)], "olive", n)
    brake = [(0, 0.052), (0.015, 0.080), (0.05, 0.084), (0.052, 0.056), (0.088, 0.056), (0.09, 0.098), (0.13, 0.098), (0.132, 0.056), (0.170, 0.056), (0.172, 0.098), (0.225, 0.092), (0.235, 0.044), (0.18, 0.036)]
    look = ["olive", "olive", "olive", "dark", "olive", "olive", "olive", "dark", "olive", "olive", "steel", "dark"]
    if p.level:
        brake, look = [(0, 0.052), (0.02, 0.092), (0.08, 0.092), (0.085, 0.06), (0.135, 0.06), (0.14, 0.100), (0.235, 0.096)], ["olive", "olive", "olive", "dark", "olive", "olive"]
    turned(p, (0, -end + 0.235, 0), (0, -end, 0), brake, look, n, (None, "dark"))
    # Breech ring, block and its lever; the block shows bare steel.
    p.box(-0.115, 0.26, 0.115, 0.48, -0.115, 0.115, "olive", top="olive", below=True)
    turned(p, (0, 0.48, 0), (0, 0.58, 0), [(0, 0.092), (0.05, 0.088), (0.08, 0.05)], "steel", n, (None, "steel"))
    # Cradle below with the recoil cylinder in it, recuperator above, both held by collars; bright rods at the front.
    p.box(-0.085, -0.78, 0.085, 0.42, -0.155, -0.065, "olive", top="dark", below=True)
    m = (10, 6)[p.level]
    turned(p, (0, 0.36, -0.185), (0, -1.02, -0.185), [(0, 0.055), (1.22, 0.055), (1.25, 0.066), (1.36, 0.066)], "olive", m, ("steel", "steel"))
    turned(p, (0, 0.30, 0.150), (0, -0.72, 0.150), [(0, 0.055), (0.90, 0.055), (0.92, 0.066), (1.0, 0.066), (1.02, 0.03)], "olive", m, ("steel", "steel"))
    for y in (-0.62, -0.06)[:2 - p.level]:
        p.box(-0.10, y - 0.03, 0.10, y + 0.03, -0.20, 0.19, "olive", top="olive", below=True)
    turned(p, (-0.20, 0, -0.03), (0.20, 0, -0.03), [(0, 0.055), (0.40, 0.055)], "steel", (8, 5)[p.level], ("steel", "steel"))
    if p.level == 0:
        p.tube((0.10, 0.44, 0.06), (0.21, 0.40, 0.13), 0.014, "steel", 4, "steel")
        turned(p, (0, -1.00, -0.185), (0, -1.09, -0.185), [(0, 0.03), (0.09, 0.03)], "steel", 6, (None, "dark"))
        for x in (-0.055, 0.055):  # rails on which the jacket slides
            p.beam((x, 0.40, -0.055), (x, -0.95, -0.055), 0.022, "steel", 0.8)


def shield(p):
    """Two leaning halves with a gap for the tube, cut away over the tyres, and a flap that bridges the gap."""
    y = lambda z: -0.60 + 0.22 * (z - 0.34)  # leans back
    for s in (-1, 1):
        low = [(0.135, 0.34), (0.485, 0.34), (0.485, 0.64), (0.135, 0.64)]
        top = [(0.135, 0.64), (0.485, 0.64), (0.76, 0.68), (0.76, 0.90), (0.64, 1.06), (0.135, 1.06)]
        for part in (low, top):
            pts = [(s * a, y(b), b) for a, b in part]
            plate(p, pts if s > 0 else pts[::-1], 0.022)
        if p.level == 2:
            continue
        # Lower flap hangs almost to the ground.
        pts = [(s * a, -0.60 + 0.05 * (0.34 - b), b) for a, b in ((0.10, 0.13), (0.46, 0.13), (0.48, 0.33), (0.10, 0.33))]
        plate(p, pts if s > 0 else pts[::-1], 0.018)
        for x in (0.22, 0.60):  # struts to the carriage, ribs down the plate
            p.beam((s * x, y(0.90) + 0.03, 0.90), (s * min(x, 0.42), -0.22, 0.40), 0.026, "olive", 0.3)
            if p.level == 0:
                p.beam((s * x, y(0.68) - 0.008, 0.68), (s * x, y(1.02) - 0.008, 1.02), 0.022, "olive", 0.2)
        if p.level == 0:
            for x in (0.18, 0.42):  # hinges of the flap
                p.tube((s * x, -0.612, 0.335), (s * (x + 0.07), -0.612, 0.335), 0.014, "steel", 4, "steel")
            p.quad([(s * 0.41 + 0.05 * e, y(z) - 0.004, z) for e, z in ((-1, 0.86), (1, 0.86), (1, 0.90), (-1, 0.90))], "dark", 0.05)  # sight slit
    if p.level == 0:
        p.beam((-0.135, y(1.03) - 0.005, 1.03), (0.135, y(1.03) - 0.005, 1.03), 0.035, "olive", 0.2)


def carriage(p):
    fine, shown = p.level == 0, p.level < 2
    p.box(-0.50, -0.35, 0.50, -0.17, 0.23, 0.38, "olive", top="olive", below=shown)  # axle beam
    p.box(-0.27, -0.40, 0.27, -0.02, 0.36, 0.44, "olive", top="olive", below=fine)  # turntable
    for s in (-1, 1):  # cheeks that carry the trunnions
        outline = [(-0.36, 0.44), (0.02, 0.44), (-0.12, 0.70), (-0.20, 0.76), (-0.32, 0.76), (-0.36, 0.70)] if shown else [(-0.36, 0.44), (0.02, 0.44), (-0.18, 0.76), (-0.34, 0.76)]
        pts = [(s * 0.185, a, b) for a, b in outline]
        plate(p, pts if s > 0 else pts[::-1], 0.045)
        # Balance horns: sprung cylinders standing on both sides of the tube.
        n = (10, 6, 4)[p.level]
        horn = [(0, 0.048), (0.05, 0.058), (0.50, 0.058), (0.53, 0.066), (0.59, 0.066), (0.63, 0.03)] if fine else [(0, 0.058), (0.56, 0.062), (0.62, 0.03)]
        turned(p, (s * 0.265, -0.16, 0.44), (s * 0.265, -0.33, 1.20), [(d * 1.22, r) for d, r in horn], "olive", n, (None, "steel"))
    if not shown:
        return
    # Firing jack in front of the axle, its float on the ground.
    turned(p, (0, -0.45, 0.02), (0, -0.45, 0.42), [(0, 0.17), (0.03, 0.17), (0.05, 0.06), (0.22, 0.06), (0.225, 0.08), (0.40, 0.08)], ["steel", "steel", "steel", "olive", "olive"], (10, 6)[p.level], (None, "olive"))
    p.box(-0.10, -0.46, 0.10, -0.34, 0.25, 0.36, "olive", top="olive", below=True)
    # Laying gear: sight on the left, a handwheel on each side.
    p.box(-0.36, -0.10, -0.29, 0.02, 0.60, 0.72, "olive", top="olive", below=True)
    p.beam((-0.20, -0.05, 0.66), (-0.30, -0.05, 0.66), 0.03, "steel", 0.1)
    turned(p, (-0.325, -0.04, 0.72), (-0.325, -0.04, 0.96), [(0, 0.022), (0.15, 0.022), (0.16, 0.034), (0.24, 0.034)], "steel", (6, 4)[p.level], (None, "dark"))
    if fine:
        p.tube((-0.325, -0.02, 0.85), (-0.325, 0.08, 0.85), 0.018, "dark", 5, "dark")
        for c in ((-0.335, 0.10, 0.58), (0.335, 0.08, 0.60)):
            handwheel(p, c, 0.085)
            p.beam((c[0] * 0.55, -0.10, c[2]), c, 0.022, "steel", 0.1)
    else:
        for x in (-0.335, 0.335):
            turned(p, (x, 0.08, 0.59), (x, 0.10, 0.59), [(0, 0.08), (0.02, 0.08)], "steel", 6, ("steel", "steel"))


def handwheel(p, c, r):
    """Rim of six pieces and a bar across, standing across y."""
    ring = [(c[0] + r * math.cos(math.pi / 3 * k), c[1], c[2] + r * math.sin(math.pi / 3 * k)) for k in range(6)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        p.tube(a, b, 0.012, "steel", 3)
    p.tube(ring[0], ring[3], 0.010, "steel", 3)
    p.tube(ring[1], (ring[1][0], c[1] + 0.05, ring[1][2]), 0.012, "dark", 3, "dark")


HINGE, TAIL = (0.30, -0.10, 0.315), (0.70, 1.30, 0.12)


def along(s, t, lift=0.0, out=0.0):
    """A point on the trail of side s, t from hinge to tail; lift above its middle, out to its outer side."""
    return tuple(np.array((s * (HINGE[0] + (TAIL[0] - HINGE[0]) * t + out * 0.96), HINGE[1] + (TAIL[1] - HINGE[1]) * t - out * 0.27, HINGE[2] + (TAIL[2] - HINGE[2]) * t + lift)))


def trail(p, s):
    fine, shown = p.level == 0, p.level < 2
    bar(p, along(s, 0), along(s, 1 if shown else 1.05), (0.12, 0.17), (0.085, 0.11))
    # Spade: a broad blade dug in behind the tail, braced from the trail.
    x, y = s * TAIL[0], TAIL[1]
    blade = [(x + a * 0.135, y + (0.02 if z < 0.1 else 0.10), z) for a, z in ((1, -0.06), (-1, -0.06), (-1, 0.25), (1, 0.25))]
    plate(p, blade, 0.025)
    if not shown:
        return
    p.box(x - 0.055, y - 0.04, x + 0.055, y + 0.07, 0.06, 0.19, "olive", top="olive")
    p.box(s * 0.30 - 0.085, -0.19, s * 0.30 + 0.085, -0.03, 0.21, 0.43, "olive", top="steel", below=fine)  # hinge
    for a in (-0.09, 0.09):
        p.beam((x + a, y + 0.07, 0.21), along(s, 0.84, 0.05), 0.022, "olive", 0.2)
    if fine:
        for t in (0.22, 0.50, 0.76):  # welded bands
            bar(p, along(s, t - 0.012), along(s, t + 0.012), (0.145 - 0.03 * t, 0.195 - 0.05 * t), (0.145 - 0.03 * t, 0.195 - 0.05 * t))
        for t in (0.62, 0.90):  # grips to lift the trail by
            a, b, c, d = along(s, t, 0.0, 0.05), along(s, t, 0.0, 0.10), along(s, t + 0.08, 0.0, 0.10), along(s, t + 0.08, 0.0, 0.05)
            for q, r in ((a, b), (b, c), (c, d)):
                p.tube(q, r, 0.010, "steel", 3)
        p.tube((x, y + 0.02, 0.18), (x, y - 0.06, 0.42), 0.016, "steel", 5, "steel")  # handspike


def shell(p, x, y, z, way=(0, 0, 1), long=0.34, r=0.048):
    """Olive body, brass driving band and fuze."""
    b = tuple(np.array((x, y, z)) + np.array(way) * long)
    n, foot = (6, 5, 4)[p.level], ("steel" if way[2] == 0 else None, None)  # a standing one hides its foot
    if p.level == 0:
        turned(p, (x, y, z), b, [(0, r), (0.04, r), (long * 0.52, r), (long * 0.82, r * 0.56), (long, 0)], ["brass", "olive", "olive", "steel"], n, foot)
    elif p.level == 1:
        turned(p, (x, y, z), b, [(0, r), (long * 0.50, r), (long * 0.62, r * 0.9), (long, 0)], ["olive", "brass", "olive"], n, foot)
    else:
        turned(p, (x, y, z), b, [(0, r), (long * 0.52, r), (long, 0)], "olive", n, foot)


def case(p, x, y, z, turn, r=0.046, long=0.26):
    """Spent case with a black mouth."""
    a = math.radians(turn)
    turned(p, (x, y, z + r), (x + math.cos(a), y + math.sin(a), z + r), [(0, r * 1.1), (0.02, r), (long, r * 0.92)] if p.level == 0 else [(0, r), (long, r * 0.92)], "brass", (8, 5, 4)[p.level], ("brass", "dark"))


def kit_around(p):
    """Ammunition and stowage: what makes it a gun in action and not one in a park."""
    fine, shown = p.level == 0, p.level < 2
    # Left behind the tyre: crated charges, the top one across.
    p.crate(-0.69, 0.40, 0.44, 0.24, 0.17, turn=93)
    if shown:
        p.crate(-0.68, 0.36, 0.40, 0.22, 0.16, 0.17, 84)
    # Right: shells lying on two bearers, noses forward.
    if shown:
        for y in (0.24, 0.46):
            p.beam((0.58, y, 0.02), (0.82, y, 0.02), 0.04, "tarp", 0.2)
        for x, z in ((0.62, 0), (0.72, 0), (0.67, 1)) if fine else ((0.62, 0), (0.72, 0)):
            shell(p, x + 0.02, 0.52, 0.09 + 0.085 * z, (0, -1, 0))
    else:
        p.cube(0.58, 0.16, 0.80, 0.50, 0, 0.13, "olive", "olive", "shells")
    # Between the trails: ready rounds on a crate lid, spent cases thrown behind.
    with p.at(0.05, 0.93, -8):
        p.cube(-0.24, -0.15, 0.24, 0.15, 0, 0.05, "crate", "crate_top")
        for i in range(4 if shown else 2):
            for j in range(2 if fine else 1):
                if (i, j) != (3, 0) or not fine:
                    shell(p, -0.17 + 0.115 * i * (1 if shown else 2.5), (-0.062 + 0.125 * j) if fine else 0, 0.05, r=0.048 if shown else 0.075)
    for x, y, z, turn in ((-0.33, 1.02, 0, 60), (-0.36, 1.22, 0, 12), (-0.20, 1.30, 0, -20), (-0.31, 1.27, 0.088, 40), (0.36, 1.24, 0, 155))[:(5, 3, 0)[p.level]]:
        case(p, x, y, z, turn)
    if shown:
        # Net roll strapped on the left trail, rammer and sponge on the right one.
        a, b = along(-1, 0.26, 0.135), along(-1, 0.60, 0.115)
        turned(p, a, b, [(0, 0.05), (0.03, 0.068), (0.44, 0.068), (0.48, 0.05)], "net", (8, 5)[p.level], ("net", "net"))
        p.tube(along(1, 0.10, 0.115), along(1, 0.90, 0.09), 0.013, "tarp", 4, "tarp")
        turned(p, along(1, 0.86, 0.092), along(1, 0.97, 0.088), [(0, 0.032), (0.13, 0.032)], "steel", 6 if fine else 4, ("steel", "steel"))
        p.ammo(0.33, 0.62, 74, size=0.8, open=fine)
    if fine:
        for t in (0.02, 0.45):  # straps of the net
            q = np.array(a) + (np.array(b) - np.array(a)) * (0.2 + 1.3 * t)
            turned(p, q, b, [(0, 0.072), (0.025, 0.072)], "dark", 8)
        with p.at(-0.12, 0.60, 20, 0, 0.75):
            p.jerry(0, 0)


def build(sheet, level):
    p = Part(sheet, level)
    for s in (-1, 1):
        tyre(p, s)
        trail(p, s)
    carriage(p)
    shield(p)
    with p.at(*TRUNNION[:2], 0, TRUNNION[2]):
        with raised(p, RAISE):
            tube(p)
    kit_around(p)
    return p.done()
