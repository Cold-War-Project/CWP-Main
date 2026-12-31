"""Infantryman of about 1950 to 1970: steel helmet with net, field jacket, webbing with ammunition pouches, small pack, boots.

Plain olive, fit for any country of the Western alliance; no badges. The country's colours tint the groundsheet on the
pack, the shoulder tabs and the band of the helmet. Left is made, right is its mirror image.
"""
import math

import numpy as np

from soldiers import Paint, Ring, blurred, ease, unit

SIZE = 512
CHARTS = {
    "jacket": (0, 0, 272, 208), "arm": (272, 0, 120, 208), "leg": (392, 0, 120, 208),
    "head": (0, 208, 176, 144), "helmet": (176, 208, 144, 144), "pack": (320, 208, 144, 144), "tool": (464, 208, 48, 80), "thumb": (464, 288, 48, 64),
    "hand": (0, 352, 64, 80), "fingers": (64, 352, 48, 80), "boot": (0, 432, 112, 80), "shaft": (112, 352, 112, 64), "pouch": (112, 416, 80, 96),
    "roll": (224, 352, 136, 56), "canteen": (360, 352, 72, 72), "pelvis": (432, 352, 80, 72), "belt": (224, 424, 288, 20), "strap": (224, 444, 288, 20),
    "collar": (192, 464, 160, 48), "rim": (352, 464, 160, 48),
}
SIDES = {"jacket": (16, 9, 8), "arm": (8, 6, 4), "leg": (9, 6, 5), "helmet": (14, 9, 7)}

# Torso: height, half width, reach ahead and behind; the last level of detail that has the ring comes first.
TORSO = [Ring(0, (0, 0.002, 0.446), 0.088, 0.066, 0.070), Ring(2, (0, 0.002, 0.436), 0.110, 0.084, 0.088), Ring(1, (0, 0.002, 0.492), 0.105, 0.079, 0.084),
         Ring(2, (0, 0.000, 0.545), 0.091, 0.070, 0.070), Ring(0, (0, 0.000, 0.590), 0.096, 0.077, 0.070), Ring(0, (0, 0.000, 0.655), 0.106, 0.086, 0.076),
         Ring(2, (0, 0.002, 0.735), 0.114, 0.087, 0.079), Ring(1, (0, 0.006, 0.792), 0.114, 0.077, 0.074), Ring(0, (0, 0.010, 0.826), 0.098, 0.056, 0.060),
         Ring(1, (0, 0.013, 0.848), 0.062, 0.042, 0.048), Ring(2, (0, 0.014, 0.860), 0.040, 0.035, 0.036)]
SHOULDER, ELBOW, WRIST = np.array((0.106, 0.019, 0.799)), np.array((0.199, 0.013, 0.705)), np.array((0.299, -0.035, 0.593))
UPPER, LOWER = unit(ELBOW - SHOULDER), unit(WRIST - ELBOW)
TOP = np.array((0.7, 0.0, 0.7))                  # the side of the arm that shows when it hangs
HEAD_TURNS = ((180, 132, 98, 68, 42, 19, 0), (180, 110, 55, 0), (180, 110, 55, 0))
BELT_Z = 0.556


def torso_share(points):
    """Bone weights of what the trunk moves."""
    out = []
    for x, _, z in points:
        spine, chest, neck = ease(z, 0.50, 0.62), ease(z, 0.64, 0.78), ease(z, 0.845, 0.885)
        side = "l_" if x > 0 else "r_"
        collar = 0.7 * ease(abs(x), 0.04, 0.10) * ease(z, 0.72, 0.80) * (1 - neck)
        arm = 0.34 * ease(abs(x), 0.080, 0.112) * ease(z, 0.73, 0.79)
        hips, left = 0.72 * (1 - ease(z, 0.425, 0.530)), ease(x, -0.085, 0.085)
        chest_share = spine * chest * (1 - neck) * (1 - collar) * (1 - arm)
        out.append({"pelvis": (1 - spine) * (1 - hips), "l_hip": (1 - spine) * hips * left, "r_hip": (1 - spine) * hips * (1 - left),
                    "spine": spine * (1 - chest), "chest": chest_share, "neck": spine * chest * neck,
                    side + "clavicle": spine * chest * (1 - neck) * collar * (1 - arm), side + "shoulder": spine * chest * (1 - neck) * arm})
    return out


def rigid(*point):
    """One weight for all of a thing that does not bend."""
    return torso_share([point])[0]



def surface(z, turn, off=0.0):
    """Point and normal on the trunk at a height and an angle from the front."""
    zs = [r.centre[2] for r in TORSO[1:]]
    get = lambda f: np.interp(z, zs, [f(r) for r in TORSO[1:]])
    s, c = math.sin(turn), math.cos(turn)
    e = 2 / 2.2
    reach = get(lambda r: r.ahead) if c > 0 else get(lambda r: r.behind)
    wide = get(lambda r: r.wide)
    p = np.array([wide * math.copysign(abs(s) ** e, s), get(lambda r: r.centre[1]) - reach * math.copysign(abs(c) ** e, c), z])
    n = unit((s / wide, -c / reach, 0))
    return p + n * off, n


def build(body):
    level = body.level
    trunk(body)
    arm(body)
    hand(body)
    leg(body)
    head(body)
    helmet(body)
    kit(body)


def trunk(body):
    level = body.level
    body.tube("jacket", TORSO, SIDES["jacket"][level], torso_share, crease=70)
    if level < 2:  # turned-down collar, standing off the neck
        rings = [Ring(1, (0, 0.013, 0.848), 0.054, 0.049, 0.048), Ring(1, (0, 0.012, 0.879), 0.043, 0.043, 0.043), Ring(0, (0, 0.012, 0.876), 0.037, 0.036, 0.037)]
        body.tube("collar", rings, (9, 7)[level], lambda q: [{"chest": 0.45, "neck": 0.55}] * len(q), crease=40)
    if level == 0:  # seat of the trousers, under the skirt of the jacket
        rings = [Ring(1, (0, 0.002, 0.52), 0.080, 0.060, 0.064), Ring(1, (0, 0.002, 0.468), 0.092, 0.066, 0.072), Ring(1, (0, 0.002, 0.440), 0.040, 0.034, 0.040)]
        body.tube("pelvis", rings, 6, {"pelvis": 1}, caps=(False, True))


def arm(body):
    level = body.level
    up, down = lambda d: SHOULDER + UPPER * d, lambda d: ELBOW + LOWER * d
    far = {"l_elbow": 1}
    rings = [(Ring(2, up(-0.042), 0.018, 0.022), {"chest": 0.2, "l_clavicle": 0.5, "l_shoulder": 0.3}), (Ring(0 if level < 2 else 2, up(-0.026), 0.041, 0.045), {"l_clavicle": 0.4, "l_shoulder": 0.6}),
             (Ring(2, up(0.012), 0.048, 0.053), {"l_clavicle": 0.12, "l_shoulder": 0.88}), (Ring(0, up(0.060), 0.045, 0.048), {"l_shoulder": 1}),
             (Ring(1, up(0.106), 0.039, 0.041), {"l_shoulder": 0.85, "l_elbow": 0.15}), (Ring(2, ELBOW + (0.001, 0.002, 0), 0.039, 0.041), {"l_shoulder": 0.5, "l_elbow": 0.5}),
             (Ring(1, down(0.024), 0.038, 0.041), {"l_shoulder": 0.14, "l_elbow": 0.86}), (Ring(0, down(0.070), 0.037, 0.038), far), (Ring(1, down(0.112), 0.032, 0.033), far),
             (Ring(2, down(0.143), 0.028, 0.030), {"l_elbow": 0.8, "l_hand": 0.2}), (Ring(0, down(0.139), 0.017, 0.018), {"l_elbow": 0.6, "l_hand": 0.4})]
    for k, (ring, _) in enumerate(rings):
        d = UPPER if k < 5 else unit(UPPER + LOWER) if k == 5 else LOWER
        ahead = unit(np.array((0, -1.0, 0)) + d * d[1])
        ring.more = {"ahead": ahead, "across": unit(np.cross(d, ahead)) * np.sign(np.cross(d, ahead) @ TOP)}
    body.tube("arm", [r for r, _ in rings], SIDES["arm"][level], [w for _, w in rings], seam=1.5 * math.pi, mirror=True, crease=70, caps=(True, False))


# The fist closes round whatever lies along GRASP: rifle, grip or fore-end. PALM looks out of the palm.
GRASP = unit((-0.018, -0.896, 0.374))
PALM = unit(np.cross(LOWER, GRASP)) * np.sign(np.cross(LOWER, GRASP) @ (-0.7, 0, -0.7))


def hand(body):
    level = body.level
    at = lambda f, g, p: WRIST + LOWER * f + GRASP * g + PALM * p
    move = {"l_hand": 1}
    if level:
        rings = [Ring(2, at(-0.014, 0, 0), 0.016, 0.014), Ring(2, at(0.030, 0, 0.012), 0.028, 0.026), Ring(2, at(0.050, 0, 0.014), 0.020, 0.018)]
        body.tube("hand", rings, (6, 5, 4)[level], move, across=GRASP, ahead=PALM, mirror=True, caps=(False, True))
        return
    rings = [Ring(1, at(-0.018, 0, 0.001), 0.016, 0.013), Ring(0, at(0.004, 0.001, 0), 0.020, 0.013), Ring(1, at(0.024, 0.002, 0.000), 0.027, 0.014),
             Ring(1, at(0.043, 0.002, 0.004), 0.027, 0.012), Ring(0, at(0.049, 0.002, 0.008), 0.024, 0.008)]
    body.tube("hand", rings, 7, move, across=GRASP, ahead=PALM, mirror=True, caps=(False, True), crease=65)
    turns = [math.radians(45 + 90 * k) for k in range(-3, 2)]
    path = [(0, 0.040, 0.006, 0.0), (1, 0.047, 0.024, 0.25), (0, 0.040, 0.040, 1.1), (1, 0.022, 0.044, 1.7)]
    rings = []
    for keep, f, p, q in path:  # q turns the fingers' section as they curl
        rings.append(Ring(keep, at(f, 0.002, p), 0.034, 0.0125, power=2.0, across=GRASP, ahead=LOWER * math.cos(q) + PALM * math.sin(q)))
    body.tube("fingers", rings, 4, move, mirror=True, caps=(False, True), angles=turns, crease=50)
    if level == 0:
        rings = [Ring(0, at(0.006, 0.014, 0.004), 0.012, 0.012), Ring(0, at(0.018, 0.027, 0.018), 0.0115, 0.0105), Ring(0, at(0.034, 0.022, 0.036), 0.008, 0.008)]
        body.tube("thumb", rings, 4, move, across=unit(np.cross(GRASP, PALM + LOWER)), ahead=GRASP, mirror=True, caps=(False, True), crease=70)


LEG = [(2, 0.500, 0.056, 0.002, 0.050, 0.054, 0.056), (0, 0.455, 0.060, 0.002, 0.057, 0.060, 0.064), (2, 0.405, 0.068, 0.001, 0.056, 0.057, 0.061), (0, 0.350, 0.076, 0.000, 0.049, 0.050, 0.053),
       (1, 0.326, 0.079, -0.001, 0.046, 0.050, 0.047), (2, 0.304, 0.081, -0.001, 0.045, 0.051, 0.045), (1, 0.280, 0.081, 0.001, 0.045, 0.047, 0.047), (0, 0.235, 0.081, 0.006, 0.047, 0.046, 0.054),
       (1, 0.188, 0.081, 0.011, 0.046, 0.045, 0.051), (1, 0.168, 0.081, 0.013, 0.037, 0.037, 0.041)]


def leg(body):
    level = body.level
    rings, shares = [], []
    for keep, z, x, y, wide, ahead, behind in LEG:
        rings.append(Ring(keep if z < 0.17 or level < 2 or z != 0.188 else 2, (x, y, z), wide, ahead, behind))
        knee = 1 - ease(z, 0.272, 0.340)
        shares.append({"l_hip": 0.75 * (1 - knee), "pelvis": 0.25} if z > 0.49 else {"l_hip": 1 - knee, "l_knee": knee})
    if level == 2:
        rings[9].keep = 2
    body.tube("leg", rings, SIDES["leg"][level], shares, seam=1.5 * math.pi, mirror=True, crease=70)

    shaft = [Ring(2, (0.081, 0.014, 0.180), 0.033, 0.032, 0.036), Ring(0, (0.081, 0.019, 0.125), 0.032, 0.032, 0.034), Ring(1, (0.080, 0.022, 0.085), 0.027, 0.032, 0.029), Ring(2, (0.080, 0.022, 0.046), 0.027, 0.040, 0.030)]
    body.tube("shaft", shaft, (6, 5, 4)[level], [{"l_knee": 1}, {"l_knee": 0.9, "l_ankle": 0.1}, {"l_knee": 0.45, "l_ankle": 0.55}, {"l_ankle": 1}], mirror=True, crease=70)
    # Foot: sections from heel to toe (y, half width, height, drop of the shoulder); the sole is flat.
    parts = [(0, 0.062, 0.020, 0.040), (2, 0.054, 0.027, 0.056), (0, 0.016, 0.029, 0.082), (1, -0.016, 0.030, 0.070), (1, -0.052, 0.035, 0.050), (2, -0.096, 0.031, 0.040), (0, -0.112, 0.018, 0.023)]
    shape = ((-0.94, 0.0), (-1.0, 0.22), (-0.90, 0.60), (-0.42, 0.97), (0.42, 1.0), (0.92, 0.60), (1.0, 0.22), (0.94, 0.0), (-0.94, 0.0)) if level == 0 else ((-0.97, 0.0), (-0.80, 0.86), (0.80, 0.86), (0.97, 0.0), (-0.97, 0.0))
    shown = [q for q in parts if q[0] >= level]
    points, weights, uv = [], [], []
    round_ = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(shape) * (1, 0.9), axis=0).T))]
    for keep, y, wide, high in shown:
        toe = float(1 - ease(y, -0.075, -0.040))
        for k, (a, b) in enumerate(shape):
            out = 0.081 - (y - 0.03) * 0.09  # toes a little outwards
            points.append((out + 0.94 * wide * a, y, high * b))
            weights.append({"l_toe": toe, "l_ankle": 1 - toe})
            uv.append((round_[k] / round_[-1], (0.062 - y) / 0.174))
    n = len(shape)
    faces = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(shown) - 1) for i in range(n - 1)]
    faces += [tuple(range(n - 1))[::-1], tuple((len(shown) - 1) * n + i for i in range(n - 1))]
    body.add(points, faces, [[uv[i] for i in f] for f in faces], "boot", weights, 55, True, True)


def head(body):
    level = body.level
    turns = [math.radians(t) for t in HEAD_TURNS[level]]
    angles = [-t for t in turns] + turns[::-1][1:]
    # height, half width, ahead, behind, then how far the front stands out at 0, 19 and 42 degrees
    table = [(2, 0.850, 0.035, 0.030, 0.038, 0, 0, 0), (1, 0.893, 0.033, 0.026, 0.038, 0, 0, 0), (1, 0.9055, 0.039, 0.044, 0.043, 0, 0, -0.002), (2, 0.914, 0.043, 0.0545, 0.046, 0.003, 0.001, -0.002),
             (0, 0.926, 0.046, 0.0545, 0.049, 0.002, 0.000, -0.001), (0, 0.9365, 0.048, 0.0565, 0.051, 0.0045, 0.002, 0.000), (1, 0.9505, 0.050, 0.0575, 0.053, 0.0125, 0.001, 0.001), (0, 0.9600, 0.0505, 0.0575, 0.055, 0.0085, 0.000, 0.003),
             (1, 0.973, 0.0505, 0.056, 0.056, 0.004, -0.003, 0.000), (0, 0.985, 0.051, 0.058, 0.057, 0.003, 0.002, 0.001), (2, 1.006, 0.051, 0.056, 0.056, 0, 0, 0)]
    rings = [Ring(k, (0, 0.006, z), w, a, b, 2.1, out=(o0, o1, o2)) for k, z, w, a, b, o0, o1, o2 in table]

    def bend(p, angle, ring):
        t = abs(math.degrees(angle))
        return p + (0, -np.interp(t, (0, 19, 42, 68), (*ring.more["out"], 0)), 0)

    shares = [{"neck": 0.8, "chest": 0.2}, {"neck": 0.6, "head": 0.4}, {"neck": 0.15, "head": 0.85}] + [{"head": 1}] * 8
    body.tube("head", rings, 0, shares, angles=angles, bend=bend, crease=62)


RIM = lambda a: 0.976 + 0.013 * max(math.cos(a), 0) ** 1.5 - 0.008 * max(-math.cos(a), 0)


def helmet(body):
    level = body.level
    sides = SIDES["helmet"][level]
    rows = [(2, 0.0, 0.0), (0, 0.42, 0.055), (2, 0.75, 0.24), (0, 0.93, 0.50), (2, 1.00, 0.80), (0, 1.02, 0.94), (2, 1.10, 1.03)]
    points, uv = [], []
    shown = [r for r in rows if r[0] >= level]
    spread = {0.0: 0.0, 0.055: 0.16, 0.24: 0.35, 0.50: 0.54, 0.80: 0.75, 0.94: 0.86, 1.03: 1.0}

    def place(a, wide, fall):
        s, c = math.sin(a), math.cos(a)
        reach = 0.077 if c > 0 else 0.076
        flare = 0.45 if s and wide > 1.05 and c < 0.5 else 1
        wide = 1.01 + (wide - 1.01) * flare if wide > 1.05 else wide
        return (0.0660 * wide * s, 0.004 - reach * wide * c, 1.073 - (1.073 - RIM(a)) * fall)

    turns = [2 * math.pi * k / sides for k in range(sides)]
    for _, wide, fall in shown[1:]:
        for a in turns:
            points.append(place(a, wide, fall))
            uv.append((0.5 + 0.5 * spread[fall] * math.sin(a), 0.5 - 0.5 * spread[fall] * math.cos(a) * -1))
    points.append((0, 0.004, 1.073))
    uv.append((0.5, 0.5))
    top, n = len(points) - 1, sides
    faces = [(top, k, (k + 1) % n) for k in range(n)]
    for j in range(len(shown) - 2):
        faces += [(j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n, j * n + (k + 1) % n) for k in range(n)]
    a, b, c = (np.array(points[i]) for i in faces[0])
    body.add(points, faces, [[uv[i] for i in f] for f in faces], "helmet", {"head": 1}, 65, flip=np.cross(b - a, c - a)[2] < 0)
    if level == 0:  # dark inside, up to the brow
        rings = [[place(a, 1.10, 1.03) for a in turns], [(*np.array(place(a, 0.78, 1.0))[:2], RIM(a) + 0.010) for a in turns]]
        points = rings[0] + rings[1]
        faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
        a, b, c = (np.array(points[i]) for i in faces[0][:3])
        spots = [[(k / n, 0), ((k + 1) / n, 0), ((k + 1) / n, 1), (k / n, 1)] for k in range(n)]
        body.add(points, faces, spots, "rim", {"head": 1}, 40, flip=np.cross(b - a, c - a)[2] > 0)


POUCHES = (0.42, 0.98)   # angles of the ammunition pouches from the buckle


def kit(body):
    """Belt, pouches, braces, pack, groundsheet, water bottle and spade."""
    level = body.level
    if level == 0:
        turns = 16
        points, faces, uv = [], [], []
        for z, off in ((BELT_Z - 0.015, 0.0045), (BELT_Z + 0.015, 0.0035)):
            for k in range(turns + 1):
                points.append(surface(z, -math.pi + 2 * math.pi * k / turns, off)[0])
        for k in range(turns):
            faces.append((k, k + 1, k + turns + 2, k + turns + 1))
            uv.append([(k / turns, 1), ((k + 1) / turns, 1), ((k + 1) / turns, 0), (k / turns, 0)])
        body.add(points, faces, uv, "belt", torso_share, 40)
    for turn in (0.68,) if level else POUCHES:
        p, n = surface(BELT_Z - 0.012, turn, 0.002)
        wide = 0.080 if level else 0.043
        body.box("pouch", p, np.cross((0, 0, 1), n), (0, 0, 1), n, wide, 0.062, 0.027, rigid(*p), taper=0.90, lid=0.85, mirror=True)
    if level < 2:
        p, n = surface(BELT_Z - 0.034, -2.15, 0.0)
        body.box("canteen", p, np.cross((0, 0, 1), n), (0, 0, 1), n, 0.056, 0.070, 0.036, {"pelvis": 0.8, "r_hip": 0.2}, taper=0.74, lid=0.9)
        p, n = surface(BELT_Z - 0.040, 2.25, 0.0)
        body.box("tool", p, np.cross((0, 0, 1), n), (0, 0, 1), n, 0.056, 0.094, 0.018, {"pelvis": 0.75, "l_hip": 0.25}, taper=0.82, lid=1.0)
    carry = {"chest": 0.85, "spine": 0.15}
    body.box("pack", (0, 0.058, 0.692), (-1, 0, 0), (0, -0.02, 1), (0, 1, 0.02), 0.138, 0.152, 0.076, carry, taper=0.86, lid=0.92, back=True)
    rolls = {0: 7, 1: 6, 2: 4}[level]
    rings = [Ring(2, (x, 0.102, 0.789), 0.026, 0.024, power=2.0) for x in (-0.082, 0.082)]
    if level == 0:
        rings = [Ring(0, (-0.082, 0.102, 0.789), 0.024, 0.022, power=2.0), Ring(0, (-0.040, 0.102, 0.790), 0.0275, 0.026, power=2.0),
                 Ring(0, (0.040, 0.102, 0.790), 0.0275, 0.026, power=2.0), Ring(0, (0.082, 0.102, 0.789), 0.024, 0.022, power=2.0)]
    body.tube("roll", rings, rolls, carry, across=(0, 0, 1), ahead=(0, 1, 0), caps=(True, True), crease=50)
    if level < 2:
        line, normals = [], []
        for z, x in ((0.572, 0.050), (0.655, 0.053), (0.735, 0.057), (0.785, 0.060)) if level == 0 else ((0.572, 0.050),):
            zs = [r.centre[2] for r in TORSO[1:]]
            wide, reach, mid = (np.interp(z, zs, [f(r) for r in TORSO[1:]]) for f in (lambda r: r.wide, lambda r: r.ahead, lambda r: r.centre[1]))
            line.append((x, mid - reach * (1 - (x / wide) ** 2.2) ** (1 / 2.2), z))
            normals.append(unit((0.25, -1, 0.05 if z < 0.75 else 0.5)))
        line += [(0.064, -0.034, 0.830), (0.063, 0.008, 0.846), (0.060, 0.048, 0.836), (0.056, 0.079, 0.780)]
        normals += [unit(q) for q in ((0.3, -0.7, 0.75), (0.35, 0, 1), (0.3, 0.6, 0.8), (0.1, 1, 0.3))]
        if level:
            line, normals = [line[i] for i in (0, 1, 2, 4)], [normals[i] for i in (0, 1, 2, 4)]
        line = [np.array(p) + n * 0.0035 for p, n in zip(line, normals)]
        body.ribbon("strap", line, normals, 0.021, 0.0032, torso_share, mirror=True)


# ---------------------------------------------------------------- painting
OLIVE, TROUSER, WEB, CANVAS, STEEL = (122, 116, 82), (100, 93, 66), (158, 145, 108), (134, 124, 90), (80, 83, 58)
LEATHER, SKIN, DARK = (58, 42, 32), (204, 156, 122), (34, 30, 26)


def cloth(paint, where, colour, seed, weave=0.05):
    """Worn cotton: uneven bleaching, a little dirt, fine weave."""
    paint.mix(where, colour, 222, 92, 0)
    tone = 1 + 0.075 * paint.noise(0.045, seed) + 0.055 * paint.noise(0.017, seed + 1) + weave * paint.rng.normal(size=where.shape) * 0.8
    paint.colour[where] *= tone[where][:, None]
    warm = np.clip(paint.noise(0.06, seed + 2), 0, 1) * 0.22
    paint.mix(np.where(where, warm, 0), (126, 112, 78))
    paint.height += np.where(where, 0.0004 * paint.noise(0.012, seed + 3), 0)


def random_folds(rng, count, place, turn, slant, wide, high):
    """Folds for limb_folds: ranges for the place on the limb and the turn round it."""
    out = []
    for _ in range(count):
        size = rng.uniform(0.7, 1.3)
        out.append((rng.uniform(*place), rng.uniform(*turn), rng.choice((-1, 1)) * rng.uniform(*slant), rng.uniform(70, 170), wide * size, high * size * 0.55))
    return out


def paint(p: Paint):
    x, y, z = (p.p[..., i] for i in range(3))
    front, rng = p.n[..., 1] < 0.1, p.rng
    paint_jacket(p, x, y, z, front, rng)
    paint_arm(p, x, y, z, rng)
    paint_legs(p, x, y, z, rng)
    paint_boots(p, x, y, z)
    paint_head(p, x, y, z)
    paint_helmet(p, x, y, z)
    paint_hands(p)
    paint_kit(p, x, y, z)
    # Dust from below, on everything that is not skin.
    low = np.clip(1 - z / 0.26, 0, 1) ** 1.6 * (0.42 + 0.25 * p.noise(0.03, 90))
    p.mix(np.where(p.on("leg", "boot", "shaft"), np.clip(low, 0, 0.6) * np.where(p.on("leg"), 0.8, 0.5), 0), (118, 100, 74), 225)


def paint_jacket(p, x, y, z, front, rng):
    on = p.on("jacket", "collar")
    cloth(p, on, OLIVE, 1)
    body = p.on("jacket")
    for side in (-1, 1):  # folds: pulled in by the belt, hanging below it, slack under the arms
        for k in range(11):
            q = rng.uniform(0.15, 2.9)
            up = rng.uniform(0.03, 0.085)
            lean = rng.uniform(-0.35, 0.35)
            line = [surface(BELT_Z + 0.016 + up * f, side * (q + lean * f))[0] for f in (0, 0.33, 0.66, 1)]
            p.fold(body, line, rng.uniform(0.004, 0.007), rng.uniform(0.0022, 0.0042))
            line = [surface(BELT_Z - 0.018 - rng.uniform(0.05, 0.10) * f, side * (q + 0.5 * lean * f))[0] for f in (0, 0.33, 0.66, 1)]
            p.fold(body, line, rng.uniform(0.005, 0.009), rng.uniform(0.002, 0.004))
        for k in range(7):
            q, h = rng.uniform(0.9, 2.2), rng.uniform(0.64, 0.75)
            line = [surface(h + rng.uniform(0.02, 0.05) * f, side * (q - 0.75 * f))[0] for f in (0, 0.33, 0.66, 1)]
            p.fold(body, line, rng.uniform(0.005, 0.008), rng.uniform(0.002, 0.0038))
    flap = body & front
    p.patch(flap, np.abs(x - 0.004) - 0.0125, 0.0014, 0.004, 0.66)                       # fly over the buttons
    for h in (0.47, 0.51, 0.61, 0.66, 0.71, 0.76):
        p.dot(flap, np.hypot(x - 0.004, z - h), 0.0042, (70, 66, 46), 0.001, rough=150)
    for side in (-1, 1):
        a = x * side
        p.patch(flap, p.rect(a, z, 0.031, 0.077, 0.672, 0.732, 0.004), 0.0022)          # breast pockets
        p.patch(flap, p.rect(a, z + 0.10 * np.abs(a - 0.054), 0.029, 0.079, 0.718, 0.744, 0.003), 0.0018)
        p.dot(flap, np.hypot(a - 0.054, z - 0.724), 0.0038, (70, 66, 46), 0.001, rough=150)
        p.patch(flap, p.rect(a, z, 0.036, 0.090, 0.444, 0.500, 0.004), 0.0022)          # skirt pockets
        p.patch(flap, p.rect(a, z, 0.034, 0.092, 0.490, 0.513, 0.003), 0.0018)
    p.groove(body & ~front, z - 0.775 + 0.10 * np.abs(x), 0.0012, 0.0008)               # yoke
    p.groove(body & ~front & (z < 0.775), x, 0.0012, 0.0006, 0.85)
    p.groove(body, z - 0.4435, 0.0009, 0.0005, 0.8)                                     # hem
    seam = np.abs(np.abs(x) - 0.092 - 0.05 * (z - 0.80))
    p.groove(body & (z > 0.70) & (z < 0.835), seam, 0.0014, 0.0008, 0.75)
    p.shade(np.where(body, ease(0.02 - np.abs(z - BELT_Z), 0, 0.012), 0), 0.72)          # in the belt's shadow
    p.shade(np.where(body, ease(0.55 - z, 0, 0.1) * 0.5, 0), 0.86)
    neck = p.on("collar")
    p.groove(neck, z - 0.853, 0.0012, 0.0008, 0.7)
    p.groove(neck & front, x - 0.002, 0.0020, 0.0018, 0.45)
    p.mix(np.where(neck & (p.t > 0.86), 1, 0), (70, 68, 48))


def paint_arm(p, x, y, z, rng):
    on = p.on("arm")
    cloth(p, on, OLIVE, 11)
    up, low = np.linalg.norm(ELBOW - SHOULDER), np.linalg.norm(WRIST - ELBOW)
    p.limb_folds(on, SHOULDER, ELBOW, TOP, 0.044, random_folds(rng, 6, (0.15, 0.75), (0, 360), (0.1, 0.35), 0.0055, 0.0030))
    p.limb_folds(on, SHOULDER, ELBOW, TOP, 0.040, random_folds(rng, 7, (0.74, 1.0), (60, 300), (0.05, 0.22), 0.0050, 0.0044))
    p.limb_folds(on, ELBOW, WRIST, TOP, 0.038, random_folds(rng, 7, (0.0, 0.22), (60, 300), (0.05, 0.2), 0.0050, 0.0044))
    p.limb_folds(on, ELBOW, WRIST, TOP, 0.034, random_folds(rng, 7, (0.25, 0.80), (0, 360), (0.08, 0.30), 0.0050, 0.0030))
    along = (p.p - ELBOW) @ LOWER
    lower = on & (along > 0.05)
    p.patch(lower, 0.118 - along, 0.0018, 0.004, 0.66)                                   # cuff
    side = np.cross(LOWER, (0, 0, 1.0))
    p.dot(lower & (p.n[..., 1] > 0.2), np.hypot(along - 0.129, (p.p - ELBOW) @ unit(np.cross(LOWER, (0, 1.0, 0)))), 0.0038, (70, 66, 46), 0.001)
    behind = on & (p.n[..., 1] > 0.15)
    p.patch(behind, np.hypot((p.p - ELBOW) @ unit(UPPER + LOWER) * 0.72, (p.p - ELBOW) @ unit(np.cross(UPPER, (0, 1.0, 0)))) - 0.026, 0.0012, 0.003, 0.72)
    # Shoulder tab: undyed cloth that takes the country's first colour.
    out = (p.p - SHOULDER) @ UPPER
    tab = np.where(on & (p.n[..., 2] > 0.35), p.rect(out, y - 0.017, -0.05, 0.010, -0.0105, 0.0105, 0.003), 1.0)
    p.patch(on, tab, 0.0018, 0.003, 0.6)
    inside = 1 - ease(tab, -0.0010, 0.0006)
    p.mix(inside * 0.85, (205, 200, 186))
    p.tint[..., 0] = np.maximum(p.tint[..., 0], inside * 0.86)
    p.shade(np.where(on & (p.t > 0.975), 1, 0), 0.35)


def paint_legs(p, x, y, z, rng):
    on = p.on("leg", "pelvis")
    cloth(p, on, TROUSER, 21)
    on = p.on("leg")
    hip, knee, foot = np.array((0.062, 0.002, 0.49)), np.array((0.081, -0.001, 0.308)), np.array((0.081, 0.012, 0.166))
    ahead = (0, -1, 0)
    p.limb_folds(on, hip, knee, ahead, 0.056, random_folds(rng, 8, (0.05, 0.70), (0, 360), (0.08, 0.30), 0.0065, 0.0036))
    p.limb_folds(on, hip, knee, ahead, 0.050, random_folds(rng, 9, (0.74, 1.0), (90, 270), (0.03, 0.16), 0.0055, 0.0050))
    p.limb_folds(on, hip, knee, ahead, 0.050, random_folds(rng, 5, (0.78, 0.95), (-60, 60), (0.05, 0.12), 0.0055, 0.0030))
    p.limb_folds(on, knee, foot, ahead, 0.047, random_folds(rng, 8, (0.0, 0.30), (80, 280), (0.05, 0.25), 0.0055, 0.0045))
    p.limb_folds(on, knee, foot, ahead, 0.047, random_folds(rng, 9, (0.55, 0.96), (0, 360), (0.05, 0.25), 0.0055, 0.0045))
    out = on & (p.n[..., 0] > 0.25)
    p.patch(out, p.rect(y, z, -0.032, 0.036, 0.352, 0.425, 0.004), 0.0034, 0.0035, 0.58)  # thigh pocket
    p.patch(out, p.rect(y, z, -0.034, 0.038, 0.408, 0.432, 0.003), 0.0024, 0.003, 0.62)
    for a in (-0.018, 0.022):
        p.dot(out, np.hypot(y - a, z - 0.414), 0.0036, (64, 60, 42), 0.001)
    p.groove(out & (z < 0.352), y - 0.003, 0.0012, 0.0008, 0.78)
    worn = np.where(on & (p.n[..., 1] < 0), np.exp(-(((z - 0.305) / 0.026) ** 2 + ((x - 0.081) / 0.026) ** 2)), 0)
    p.mix(worn * 0.32, (132, 122, 88))
    p.groove(on, z - 0.1775, 0.0022, 0.0024, 0.55)                                        # drawn in above the boot


def paint_boots(p, x, y, z):
    on = p.on("boot", "shaft")
    p.mix(on, LEATHER, 150, 120, 0)
    p.colour[on] *= (1 + 0.12 * p.noise(0.02, 41) + 0.08 * p.noise(0.006, 42))[on][:, None]
    p.mix(np.where(on, np.clip(p.noise(0.012, 43) - 0.35, 0, 1) * 0.6, 0), (112, 88, 66))
    foot = p.on("boot")
    sole = foot & (z < 0.0125)
    p.mix(sole, DARK, 210, 80)
    p.groove(foot, z - 0.0135, 0.0014, 0.0012, 0.5)
    p.groove(foot, np.where(z > 0.013, y + 0.078 - 6 * np.maximum(x - 0.081, 0) ** 2, 1), 0.0014, 0.0010, 0.6)  # toe cap
    p.groove(foot & (z > 0.014), y - 0.030, 0.0012, 0.0008, 0.7)
    mid = 0.081 - (y - 0.03) * 0.09
    laces = (foot & (y < 0.0) & (y > -0.058) & (z > 0.03)) | (p.on("shaft") & (p.n[..., 1] < -0.45))
    tongue = np.where(laces, np.abs(x - mid) - 0.010, 1)
    p.mix(np.where(tongue < 0, 0.75, 0), (40, 31, 25))
    p.groove(laces, tongue, 0.0012, 0.0010, 0.55)
    way = np.where(foot, -y * 0.9, 0.02 + z)
    rung = np.abs(((way / 0.011) % 1) - 0.5) * 0.011
    lace = np.where(laces & (np.abs(x - mid) < 0.0125), 1 - ease(rung, 0.0012, 0.0026), 0)
    p.mix(lace * 0.85, (112, 96, 70))
    p.height += lace * 0.0010
    shaft = p.on("shaft")
    p.patch(shaft, 0.148 - z, 0.0022, 0.003, 0.6)                                         # buckled strap
    p.dot(shaft & (p.n[..., 0] > 0.3), np.hypot(y - 0.012, z - 0.157), 0.0060, (120, 112, 92), 0.0016, metal=120, rough=130)


def paint_head(p, x, y, z):
    on = p.on("head")
    p.mix(on, SKIN, 168, 105, 0)
    p.colour[on] *= (1 + 0.035 * p.noise(0.02, 51) + 0.025 * p.noise(0.006, 52))[on][:, None]
    a, face = np.abs(x), on & (p.n[..., 1] < 0.45)
    blob = lambda cx, cz, wx, wz: np.where(face, np.exp(-(((a - cx) / wx) ** 2 + ((z - cz) / wz) ** 2)), 0)
    p.mix(blob(0.027, 0.953, 0.013, 0.011) * 0.45, (198, 122, 94))                       # cheeks, nose, chin
    p.mix(blob(0.0, 0.950, 0.007, 0.006) * 0.35, (200, 126, 98))
    p.mix(blob(0.0, 0.962, 0.0035, 0.012) * 0.45, (214, 168, 134))
    p.mix(blob(0.0, 0.922, 0.012, 0.006) * 0.35, (206, 158, 124))
    beard = on & (z < 0.948) & (z > 0.90)
    p.mix(np.where(beard, 0.26 * ease(0.950 - z, 0, 0.012) * ease(z, 0.898, 0.914), 0), (112, 88, 74))
    p.shade(blob(0.019, 0.9745, 0.0125, 0.0065), 0.66)                                    # sockets
    p.shade(blob(0.0105, 0.952, 0.0035, 0.010), 0.78)
    p.shade(blob(0.0, 0.9445, 0.009, 0.0025), 0.72)
    p.shade(blob(0.0, 0.9305, 0.011, 0.0022), 0.76)
    p.shade(np.where(on, ease(0.914 - z, 0, 0.010), 0), 0.74)
    p.shade(blob(0.036, 0.940, 0.008, 0.012), 0.86)
    eye = np.where(face, np.hypot((a - 0.0190) / 0.0078, (z - 0.9725) / 0.0034), 9)
    p.mix(1 - ease(eye, 0.80, 1.1), (206, 196, 184), 90, 130)
    p.mix(np.where(face, 1 - ease(np.hypot(a - 0.0188, z - 0.9728), 0.0024, 0.0034), 0) * (eye < 1.05), (52, 46, 40), 70, 140)
    lid = np.where(face, np.exp(-((z - 0.9762 + 9 * (a - 0.019) ** 2) / 0.0012) ** 2) * (np.abs(a - 0.019) < 0.0092), 0)
    p.mix(lid * 0.85, (66, 44, 34))
    brow = np.where(face, np.exp(-((z - 0.9830 + 16 * (a - 0.018) ** 2 - 0.05 * (a - 0.018)) / 0.0021) ** 2) * (1 - ease(np.abs(a - 0.0195), 0.009, 0.0135)), 0)
    p.mix(brow * 0.85, (72, 50, 36))
    lips = np.where(face, np.exp(-((z - 0.9368) / 0.0030) ** 2) * (1 - ease(a, 0.009, 0.0145)), 0)
    p.mix(lips * 0.55, (164, 92, 78))
    p.mix(np.where(face, np.exp(-((z - 0.9372 + 6 * a ** 2) / 0.0009) ** 2) * (1 - ease(a, 0.011, 0.0145)), 0) * 0.8, (84, 46, 40))
    p.dot(face, np.hypot(a - 0.0050, z - 0.9468), 0.0019, (92, 54, 42), -0.0005)
    hair = on & (y > 0.012) & (z > 0.925)
    rows = np.where(hair, ease(y, 0.010, 0.022) * ease(z - 0.918 + 0.25 * np.clip(0.03 - y, 0, 1), 0, 0.012), 0)
    p.mix(rows * 0.9, (70, 50, 36), 190)
    ear = np.where(on & (np.abs(p.n[..., 0]) > 0.5), np.hypot((y - 0.010) / 0.0085, (z - 0.958) / 0.0140), 9)
    p.mix(1 - ease(ear, 0.85, 1.05), (178, 122, 94))
    p.shade(np.exp(-((ear - 1.05) / 0.14) ** 2), 0.55)
    p.shade(np.exp(-((ear - 0.45) / 0.18) ** 2), 0.72)
    p.height += np.where(ear < 1.05, 0.0022, 0)
    # Chin strap from the helmet round the jaw.
    turn = np.abs(p.s - 0.5) * 360
    path = np.full(turn.shape, 1.0)
    way = ((92, 0.990), (84, 0.952), (68, 0.926), (40, 0.9135), (0, 0.9115))
    for (a0, z0), (a1, z1) in zip(way, way[1:]):
        d0, d1, step = (turn - a0) * 0.0008, z - z0, np.array(((a1 - a0) * 0.0008, z1 - z0))
        f = np.clip((d0 * step[0] + d1 * step[1]) / (step @ step), 0, 1)
        path = np.minimum(path, np.hypot(d0 - f * step[0], d1 - f * step[1]))
    strap = np.where(on, 1 - ease(path, 0.0030, 0.0042), 0)
    p.shade(np.where(on, ease(blurred(strap, 3), 0.05, 0.6), 0), 0.72)
    p.mix(strap, (118, 108, 74), 215)
    p.height += strap * 0.0016
    p.shade(np.where(on, ease(z, 0.980, 0.996), 0), 0.5)


def paint_helmet(p, x, y, z):
    on = p.on("helmet")
    p.mix(on, STEEL, 190, 100, 10)
    p.colour[on] *= (1 + 0.10 * p.noise(0.03, 61) + 0.05 * p.noise(0.01, 62))[on][:, None]
    # Net: two sets of cords, over a cloth cover.
    turn = np.arctan2(p.t - 0.5, p.s - 0.5)
    far = np.hypot(p.s - 0.5, p.t - 0.5) * 2
    u, v = (p.s - 0.5) * 25, (p.t - 0.5) * 25
    net = 0
    for q in (u + v, u - v):
        net = np.maximum(net, np.exp(-((np.abs((q * 0.72) % 1 - 0.5)) / 0.17) ** 2))
    net = np.where(on & (far < 0.95) & (np.abs(far - 0.80) > 0.055), net, 0)
    p.mix(net * 0.50, (136, 128, 92), 225)
    p.height += net * 0.0009
    knots = np.where(on, np.clip(p.noise(0.011, 63) - 0.25, 0, 1), 0) * (far < 0.72)
    p.mix(knots * 0.7, (66, 72, 46))
    p.height += knots * 0.0014
    band = np.abs(far - 0.80) - 0.060                                                      # elastic band, second colour
    p.patch(on, band * 0.10, 0.0022, 0, 0.55, 0.0010)
    inside = np.where(on, 1 - ease(band, -0.012, 0.008), 0)
    p.mix(inside * 0.9, (206, 200, 184))
    p.tint[..., 0] = np.maximum(p.tint[..., 0], inside * 0.86)
    edge = np.where(on, ease(far, 0.945, 0.975), 0)
    p.mix(edge * 0.8, (98, 98, 74), 130, 130, 60)
    p.mix(p.on("rim"), (44, 42, 32), 215, 80)


def paint_hands(p):
    on = p.on("hand", "fingers", "thumb")
    p.mix(on, (194, 145, 112), 170, 105, 0)
    p.colour[on] *= (1 + 0.05 * p.noise(0.012, 71))[on][:, None]
    q = p.p - WRIST
    across, along, palm = q @ GRASP, q @ LOWER, q @ PALM
    fingers = p.on("fingers") | (p.on("hand") & (along > 0.030))
    gap = np.abs(((across - 0.002) / 0.0125 + 0.5) % 1 - 0.5) * 0.0125
    gap = np.abs(gap - 0.00625)
    p.groove(fingers & (np.abs(across - 0.002) < 0.021), gap, 0.0013, 0.0018, 0.60)
    p.mix(np.where(p.on("hand"), np.exp(-((along - 0.040) / 0.005) ** 2), 0) * 0.3, (202, 150, 118))
    for a in (0.018, 0.034):
        p.groove(p.on("fingers"), palm - a, 0.0012, 0.0008, 0.76)
    p.shade(np.where(on, ease(-along, 0.0, 0.012), 0), 0.7)
    p.shade(np.where(p.on("hand") & (palm > 0.006), 0.5, 0), 0.7)


def paint_kit(p, x, y, z):
    belt = p.on("belt", "strap")
    cloth(p, belt, WEB, 31, 0.07)
    p.shade(np.where(belt, ease(np.abs(p.t - 0.5), 0.30, 0.44), 0), 0.62)
    p.groove(p.on("strap"), (np.abs(p.t - 0.5) - 0.24) * 0.02, 0.0008, 0.0006, 0.75)
    p.dot(p.on("belt"), np.abs((p.s * 48) % 1 - 0.5) / 48 * 0.55 + np.abs(p.t - 0.5) * 0.03, 0.0022, (60, 56, 42), -0.0006)
    buckle = np.where(p.on("belt"), p.rect(x, z, -0.017, 0.017, BELT_Z - 0.013, BELT_Z + 0.012), 1) + (y > 0)
    p.mix(1 - ease(buckle, -0.001, 0.001), (74, 72, 58), 130, 130, 110)
    p.groove(p.on("belt"), np.abs(buckle) + 0, 0.0014, 0.001, 0.5)
    p.groove(p.on("belt") & (buckle < 0), np.abs(x), 0.0016, 0.001, 0.5)
    brace = p.on("strap")
    for a in (0.23, 0.60):                                                                 # sliders
        d = np.abs(p.s - a) - 0.018
        p.mix(np.where(brace, 1 - ease(d, -0.002, 0.002), 0), (84, 80, 60), 130, 130, 100)
        p.shade(np.where(brace, np.exp(-(d / 0.006) ** 2), 0), 0.6)

    for name, colour, seed in (("pouch", (140, 129, 93), 33), ("pack", CANVAS, 35), ("tool", (130, 120, 86), 37), ("canteen", (122, 115, 81), 39)):
        cloth(p, p.on(name), colour, seed, 0.06)
    pouch = p.on("pouch")
    edge = lambda where, s0, s1, t0, t1, w, h: np.where(where, p.rect(p.s * w, p.t * h, s0 * w, s1 * w, t0 * h, t1 * h), 1)
    # Unfolded boxes: the front is the middle of the chart.
    w, h, d = 0.043, 0.062, 0.027
    W, H = w + 2 * d, h + 2 * d
    flap = edge(pouch, 0.17, 0.83, 0.0, 0.52, W, H)
    p.patch(pouch, flap, 0.0024, 0.0030, 0.52)
    tongue = edge(pouch, 0.44, 0.56, 0.30, 0.66, W, H)
    p.patch(pouch, tongue, 0.0016, 0.0018, 0.55)
    p.dot(pouch, np.hypot((p.s - 0.5) * W, (p.t - 0.60) * H), 0.0040, (88, 80, 52), 0.0016, metal=130, rough=120)
    p.groove(pouch, np.where(np.abs(p.s - 0.5) < 0.26, (p.t - 0.755) * H, 1), 0.0010, 0.0006, 0.7)

    pack = p.on("pack")
    w, h, d = 0.132, 0.150, 0.060
    W, H = w + 2 * d, h + 2 * d
    p.height += np.where(pack, 0.0016 * p.noise(0.03, 36), 0)
    flap = edge(pack, 0.20, 0.80, 0.0, 0.56, W, H)
    p.patch(pack, flap, 0.0030, 0.0045, 0.5, 0.0016)
    pocket = edge(pack, 0.31, 0.69, 0.50, 0.75, W, H)
    p.patch(pack & (flap > 0), pocket, 0.0024, 0.0035, 0.55)
    for s in (0.36, 0.64):
        d_ = np.where(pack, np.abs(p.s - s) * W - 0.0055, 1)
        band = np.where(p.t < 0.80, d_, 1)
        p.patch(pack, band, 0.0018, 0, 0.55)
        p.mix(np.where(band < 0, 0.8, 0), WEB)
        b = edge(pack, s - 0.030, s + 0.030, 0.585, 0.635, W, H)
        p.mix(1 - ease(np.abs(b + 0.001), 0.0008, 0.0022), (76, 72, 56), 120, 130, 130)
    p.shade(np.where(pack, ease(p.t, 0.70, 0.98), 0), 0.80)

    tool = p.on("tool")
    p.patch(tool, edge(tool, 0.0, 1.0, 0.0, 0.36, 1 * 0.092, 0.130), 0.0020, 0.003, 0.55)
    p.dot(tool, np.hypot((p.s - 0.5) * 0.092, (p.t - 0.31) * 0.130), 0.0036, (88, 80, 52), 0.0016, metal=130)
    p.groove(tool, (np.abs(p.s - 0.5) - 0.24) * 0.092, 0.001, 0.0006, 0.72)
    can = p.on("canteen")
    p.patch(can, edge(can, 0.0, 1.0, 0.0, 0.46, 0.128, 0.142), 0.0018, 0.003, 0.55)
    p.groove(can, (p.s - 0.5) * 0.128, 0.0012, 0.0010, 0.65)
    for s in (0.40, 0.60):
        p.dot(can, np.hypot((p.s - s) * 0.128, (p.t - 0.42) * 0.142), 0.0034, (88, 80, 52), 0.0016, metal=130)

    roll = p.on("roll")
    p.mix(roll, (206, 202, 188), 214, 95, 0)                                               # pale, for the country's colour
    p.colour[roll] *= (1 + 0.07 * p.noise(0.03, 44) + 0.05 * p.noise(0.01, 45))[roll][:, None]
    p.tint[..., 0] = np.where(roll, 0.88, p.tint[..., 0])
    for k in range(5):
        a = -0.07 + 0.035 * k
        p.fold(roll, [(a, 0.080, 0.812), (a + 0.012, 0.104, 0.820), (a + 0.026, 0.128, 0.806)], 0.005, 0.0022)
    p.groove(roll & (np.abs(x) < 0.0815), y - 0.121 - 0.02 * p.noise(0.05, 46), 0.0016, 0.0016, 0.55)
    ends = roll & (np.abs(p.n[..., 0]) > 0.8)
    ring = np.hypot(y - 0.102, z - 0.789)
    p.groove(ends, np.abs((ring / 0.0062 + np.arctan2(z - 0.789, y - 0.102) / 6.283) % 1 - 0.5) * 0.0062, 0.0012, 0.0012, 0.55)
    for a in (-0.047, 0.047):
        d_ = np.where(roll & ~ends, np.abs(x - a) - 0.0055, 1)
        p.patch(roll, d_, 0.0018, 0, 0.5)
        hit = 1 - ease(d_, -0.001, 0.0006)
        p.mix(hit * 0.9, WEB)
        p.tint[..., 0] *= 1 - hit
