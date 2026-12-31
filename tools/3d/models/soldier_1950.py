"""Infantryman of about 1950 to 1970: steel helmet with net, field jacket, web belt and braces, small pack, laced boots.

An altered copy of the game's European infantryman of the last tier: his head, hands, build, weights and uvs stay. Helmet,
moustache, pack, blanket roll, puttees and the long skirt of the tunic go; the cloth is repainted olive. No badges: fit for any
country of the Western alliance. The country's colours tint the shoulder tabs, the band of the helmet and the small roll.
"""
import math

import numpy as np

from soldiers import KEEP_FINE, Base, Paint, Ring, blurred, ease, filled, unit

SOURCE = "european/military_infantry_european_t3"
SIZE = 512
CHARTS = {  # the kit's half of the texture
    "helmet": (4, 0, 256, 256), "pack": (264, 0, 200, 200), "canteen": (264, 204, 110, 110), "tool": (378, 204, 90, 130),
    "roll": (4, 260, 256, 90), "rim": (4, 354, 256, 40), "handle": (4, 398, 60, 60),
}
# The game's uv islands that stay, by their middle in 1024ths of its texture
ISLANDS = {"head": (574, 441), "front": (260, 859), "back": (237, 157), "trousers": (210, 505), "shin": (841, 202), "sole": (1004, 417), "arm": (853, 554),
           "hand": (572, 152), "cuff": (628, 263), "plug": (531, 844)}
TORSO = ("front", "back", "pouch")
HEM, BELT_Z, BLOUSE = 0.534, 0.638, 0.150         # lower edge of the jacket, middle of the belt, where the trousers end on the boot
ROLL = (0, 0.0865, 0.8115)
LOAD = {"chest": 0.62, "spine": 0.38}               # as the back it lies on
SIDES = {"helmet": (14, 9, 7)}


def part(points, uv):
    middle = (uv.min(0) + uv.max(0)) / 2 * 1024
    name, spot = min(ISLANDS.items(), key=lambda i: np.hypot(*(middle - i[1])))
    return name if np.hypot(*(middle - spot)) < 45 else None


def base(bones, level):
    """The game's man, undressed of 1916 and reshaped."""
    man = Base(SOURCE, bones, level, part)
    # Jacket: the skirt ends at the hip and hangs straight, the body blouses a little over the belt.
    man.cut(("front", "back"), HEM)
    man.keep(~(man.on("front", "back") & (man.pos[..., 2].mean(1) < HEM)))
    u, v = man.uv[..., 0] * 1024, np.abs(man.uv[..., 1] * 1024 - 857)
    man.part[man.on("front") & ((u > 155) & (u < 236) & (v > 11) & (v < 117)).all(1)] = "pouch"
    on = man.on(*TORSO)
    z = man.pos[..., 2]
    slim = 1 - 0.075 * (1 - ease(z, HEM, 0.612)) + 0.035 * ease(z, 0.655, 0.685) * (1 - ease(z, 0.70, 0.75))
    man.pos[on] *= np.stack([slim, slim, np.ones_like(z)], -1)[on]
    man.close(("back", "front"), lambda q: q[1] > 0.02 and 0.66 < q[2] < 0.87)            # the game's pack hid a hole
    man.keep(~(man.on("trousers") & (man.pos[..., 2].min(1) > HEM + 0.022)))
    tuck = 1 - 0.065 * ease(man.pos[..., 2], 0.485, 0.530)
    on = man.on("trousers")
    man.pos[on] *= np.stack([tuck, tuck, np.ones_like(tuck)], -1)[on]
    # Trousers: loose over the calf, drawn in on a laced boot.
    for height in (0.188, BLOUSE):
        man.cut(("shin",), height)
    man.part[man.on("shin") & (man.pos[..., 2].mean(1) < BLOUSE)] = "boot"
    on = man.on("shin", "boot")
    z = man.pos[..., 2]
    low = (z < BLOUSE + 1e-4) & man.on("shin")[:, None]
    wide = np.interp(z, (0.06, 0.10, BLOUSE, 0.1505, 0.172, 0.190, 0.222, 0.242), (1, 0.95, 0.93, 1.02, 1.20, 1.21, 1.07, 1.0))
    wide = np.where(low, 0.93, wide)                                                       # closed on the boot
    side = np.sign(man.pos[..., 0].mean(1))[:, None]
    middle = np.stack([side * np.interp(z, (0.05, 0.15, 0.26), (0.081, 0.079, 0.078)), np.interp(z, (0.05, 0.165, 0.26), (0.026, 0.035, 0.022)), z], -1)
    man.pos[on] = (middle + (man.pos - middle) * np.stack([wide, wide, np.ones_like(z)], -1))[on]
    man.smooth(("front", "back"))
    man.smooth(("shin",))
    seam = (man.on("trousers")[:, None] & (z < 0.268)) | (man.on("shin")[:, None] & (z > 0.236))  # one surface to the light
    round_ = unit((man.pos - middle) * (1, 1, 0) + (0, 0, 1e-6))
    man.nor[seam] = round_[seam]
    # Upper lip: the thick moustache was modelled, too.
    head = man.on("head")[:, None]
    x, y, z = (man.pos[..., i] for i in range(3))
    lip = np.where(head & (y < -0.045), np.exp(-((z - 0.9415) / 0.0065) ** 2) * (1 - ease(np.abs(x), 0.026, 0.036)), 0)
    flat = head & (y < -0.045) & (y > -0.0755)
    flat = flat * ease(z, 0.925, 0.931) * (1 - ease(z, 0.9490, 0.9520)) * (1 - ease(np.abs(x), 0.027, 0.033))
    plain = -0.0692 + 22 * x ** 2 - (0.0012 * np.exp(-((z - 0.9430) / 0.0020) ** 2) + 0.0014 * np.exp(-((z - 0.9335) / 0.0030) ** 2)) * (1 - ease(np.abs(x), 0.006, 0.017))
    man.pos[..., 1] += (plain - y) * flat
    calm = unit(np.stack([x * 17, np.full_like(x, -1), np.full_like(x, -0.08)], -1))
    man.nor = unit(man.nor + (calm - man.nor) * np.clip(1.5 * np.maximum(lip, flat), 0, 0.92)[..., None])
    return man


def build(body, man):
    helmet(body)
    kit(body, man)


RIM = lambda a: 0.982 + 0.023 * max(math.cos(a), 0) ** 1.5 - 0.028 * max(-math.cos(a), 0)
CROWN = 1.076


def helmet(body):
    level = body.level
    sides = SIDES["helmet"][level]
    rows = [(2, 0.0, 0.0), (0, 0.42, 0.055), (2, 0.75, 0.24), (0, 0.93, 0.50), (2, 1.00, 0.80), (0, 1.02, 0.94), (2, 1.10, 1.03)]
    points, uv = [], []
    shown = [r for r in rows if r[0] >= level]
    spread = {0.0: 0.0, 0.055: 0.16, 0.24: 0.35, 0.50: 0.54, 0.80: 0.75, 0.94: 0.86, 1.03: 1.0}

    def place(a, wide, fall):
        s, c = math.sin(a), math.cos(a)
        reach = 0.078 if c > 0 else 0.077
        flare = 0.45 if s and wide > 1.05 and c < 0.5 else 1
        wide = 1.01 + (wide - 1.01) * flare if wide > 1.05 else wide
        return (0.0665 * wide * s, 0.004 - reach * wide * c, CROWN - (CROWN - RIM(a)) * fall)

    turns = [2 * math.pi * k / sides for k in range(sides)]
    for _, wide, fall in shown[1:]:
        for a in turns:
            points.append(place(a, wide, fall))
            uv.append((0.5 + 0.5 * spread[fall] * math.sin(a), 0.5 - 0.5 * spread[fall] * math.cos(a) * -1))
    points.append((0, 0.004, CROWN))
    uv.append((0.5, 0.5))
    top, n = len(points) - 1, sides
    faces = [(top, k, (k + 1) % n) for k in range(n)]
    for j in range(len(shown) - 2):
        faces += [(j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n, j * n + (k + 1) % n) for k in range(n)]
    a, b, c = (np.array(points[i]) for i in faces[0])
    body.add(points, faces, [[uv[i] for i in f] for f in faces], "helmet", {"head": 1}, 65, flip=np.cross(b - a, c - a)[2] < 0)
    if level == 0:  # dark inside, across the head
        points = [place(a, 1.10, 1.03) for a in turns] + [(0, 0.004, 0.972)]
        faces = [(n, k, (k + 1) % n) for k in range(n)]
        a, b, c = (np.array(points[i]) for i in faces[0])
        spots = [[((k + 0.5) / n, 1), (k / n, 0), ((k + 1) / n, 0)] for k in range(n)]
        body.add(points, faces, spots, "rim", {"head": 1}, 40, flip=np.cross(b - a, c - a)[2] > 0)


def kit(body, man):
    """Pack with a small roll, water bottle and spade."""
    level = body.level
    body.box("pack", (0, 0.060, 0.722), (-1, 0, 0), (0, -0.02, 1), (0, 1, 0.02), 0.136, 0.146, 0.070, LOAD, taper=0.86, lid=0.90, back=True)
    ends = ((-0.072, 0.0205), (0.072, 0.0205)) if level else ((-0.074, 0.0195), (-0.036, 0.0220), (0.036, 0.0220), (0.074, 0.0195))
    body.tube("roll", [Ring(2, (x, ROLL[1], ROLL[2]), r, r, power=2.0) for x, r in ends], (8, 6, 4)[level], LOAD, across=(0, 0, 1), ahead=(0, 1, 0), caps=(True, True), crease=50)
    jacket = ("front", "back")
    if level < 2:
        up, sides = np.array((0, 0, 1.0)), (10, 6)[level]
        way = np.array((math.sin(-2.10), -math.cos(-2.10), 0))                              # bottle in its cover, on the right
        p, hold = man.hit((0, 0.01, 0.592), way, jacket)[0] + way * 0.012, {"pelvis": 0.8, "r_hip": 0.2}
        rings = [Ring(k, p + up * h, w, d, power=2.3) for k, h, w, d in ((1, 0.040, 0.007, 0.007), (1, 0.029, 0.0075, 0.0075), (1, 0.027, 0.022, 0.012), (0, 0.016, 0.0275, 0.0155),
                                                                       (1, -0.022, 0.0275, 0.0165), (1, -0.034, 0.021, 0.012))]
        body.tube("canteen", rings, sides, hold, across=np.cross(up, way), ahead=way, caps=(True, True), crease=50)
        way = np.array((math.sin(2.20), -math.cos(2.20), 0))                                # folded spade, on the left
        low, high = (man.hit((0, 0.01, z), way, jacket)[0] for z in (0.560, 0.616))
        p, hold = (low + high) / 2 - way * 0.007, {"pelvis": 0.8, "l_hip": 0.2}
        up = unit(high - low)                                                               # lies on the slope of the skirt
        way = np.cross(np.cross(up, way), up)
        body.box("tool", p, np.cross(up, way), up, way, 0.054, 0.078, 0.017, hold, taper=0.84, lid=0.92)
        rings = [Ring(2, p + way * 0.008 + up * h, 0.0058, 0.0058, power=2.0) for h in (-0.036, -0.105)]
        body.tube("handle", rings, (6, 4)[level], hold, across=np.cross(up, way), ahead=way, caps=(False, True))


# ---------------------------------------------------------------- painting
OLIVE, TROUSER, WEB, CANVAS, STEEL = (106, 102, 70), (80, 78, 56), (152, 141, 104), (130, 121, 86), (72, 76, 52)
LEATHER, HIDE, BUTTON, DARK = (70, 50, 38), (120, 92, 68), (58, 54, 38), (34, 30, 26)


def grey(colour):
    return colour @ (0.30, 0.59, 0.11)


def doubled(a):
    return blurred(np.repeat(np.repeat(a, 2, 0), 2, 1), 1, 1)


def recoloured(picture, where, colour, spread=0.35, reach=44):
    """The picture's light and folds in another colour: slow changes of light count only by spread."""
    light = np.maximum(grey(picture), 4)
    share = np.maximum(blurred(where.astype(float), reach), 1e-4)
    slow = np.maximum(blurred(light * where, reach) / share, 4)
    middle = light[where].mean()
    factor = np.clip((light / slow) * (slow / middle) ** spread, 0.38, 1.65)
    return np.asarray(colour, float) * factor[..., None]


def paint_base(p: Paint, man):
    """The game's half: returns where the picture is ours, and the relief that stays."""
    x, y, z = (p.p[..., i] for i in range(3))
    a = np.abs(x)
    old = doubled(man.texture("diffuse")[..., :3])
    own = np.zeros(x.shape)
    p.colour[:] = (84, 80, 56)
    jacket, arm = p.on("front", "back"), p.on("arm")

    # Jacket: braces, belt and buttons of the old uniform are painted out, then all goes olive.
    warm = old[..., 0] / np.maximum(old[..., 1], 1) > 1.09
    leather = jacket & (blurred((warm & jacket).astype(float), 1, 1) > 0.4)
    leather |= jacket & (np.abs(z - 0.638) < 0.021)
    leather |= p.on("front") & (a < 0.007) & (z > 0.64)
    leather = jacket & (blurred(leather.astype(float), 3, 1) > 0.12)
    plain = old.copy()
    pale = blurred(np.clip(doubled(man.texture("masks")[..., :3]).max(-1) / 255, 0, 1), 1, 1)  # was cut in the country's colour
    even = lambda on: 1 + pale * (grey(old[on & (pale < 0.1)]).mean() / max(grey(old[on & (pale > 0.9)]).mean(), 1) - 1)
    plain *= even(jacket)[..., None]
    plain = filled(plain, leather, jacket)
    p.mix(jacket, OLIVE, 222, 92, 0)
    p.colour[jacket] = recoloured(plain, jacket, OLIVE, 0.25)[jacket]
    own[leather] = 1
    plain = old * even(arm)[..., None]
    p.mix(arm, OLIVE, 222, 92, 0)
    p.colour[arm] = recoloured(plain, arm, OLIVE, 0.30)[arm]
    p.mix(p.on("cuff", "plug"), (40, 37, 26), 222, 80)
    paint_jacket(p, x, y, z, a, jacket)

    # Trousers, and the puttees that became their lower part.
    legs, shin = p.on("trousers"), p.on("shin")
    p.mix(legs | shin, TROUSER, 224, 90, 0)
    p.colour[legs] = recoloured(old, legs, TROUSER, 0.45)[legs]
    own[shin] = 1
    paint_legs(p, x, y, z, legs, shin, own)
    paint_boots(p, x, y, z, old, own)
    tache = paint_skin(p, x, y, z, a, old)

    dust = np.clip(1 - z / 0.24, 0, 1) ** 1.6 * (0.40 + 0.25 * p.noise(0.03, 90))
    p.mix(np.where(p.on("shin", "boot", "sole"), np.clip(dust, 0, 0.5), 0), (112, 96, 72), 225)
    worn = 0.05 * p.noise(0.045, 1) + 0.04 * p.noise(0.017, 2) + 0.03 * p.rng.normal(size=x.shape)
    cloth_ = p.on("front", "back", "arm", "trousers", "shin", "pouch")
    p.colour[cloth_] *= (1 + worn[cloth_])[:, None]

    # What stays of the game's relief.
    flat = man.texture("normal")
    nx, ny = flat[..., 1] / 127.5 - 1, flat[..., 3] / 127.5 - 1
    up = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0.1, 1))
    sx, sy, keep = -nx / up, ny / up, 1 - own - tache
    return own, (doubled(sx) * keep, doubled(sy) * keep) if KEEP_FINE else (sx * keep[::2, ::2], sy * keep[::2, ::2])


def paint_jacket(p, x, y, z, a, jacket):
    front, rng = p.on("front"), p.rng
    for k in range(26):                                                                     # drawn in by the belt
        q = rng.uniform(0, 2 * math.pi)
        for z0, z1 in ((BELT_Z + 0.014, BELT_Z + rng.uniform(0.035, 0.075)), (BELT_Z - 0.014, BELT_Z - rng.uniform(0.03, 0.07))):
            line = [(0.112 * math.sin(q + 0.12 * f), -0.080 * math.cos(q + 0.12 * f), z0 + (z1 - z0) * f) for f in (0, 0.5, 1)]
            p.fold(jacket & (np.abs(z - z0) < 0.09), line, rng.uniform(0.004, 0.006), rng.uniform(0.0015, 0.0030))
    for side in (-1, 1):                                                                    # slack under the arms and over the chest
        for k in range(9):
            q, h, lean = rng.uniform(0.7, 2.4), rng.uniform(0.67, 0.80), rng.uniform(0.02, 0.05)
            line = [(side * 0.118 * math.sin(q - 0.6 * f), 0.004 - 0.084 * math.cos(q - 0.6 * f), h + lean * f) for f in (0, 0.5, 1)]
            p.fold(jacket, line, rng.uniform(0.005, 0.008), rng.uniform(0.0018, 0.0034))
    for where, x0, z0, x1, z1 in ((front, -0.100, 0.800, -0.024, 0.765), (front, 0.098, 0.785, 0.022, 0.762), (front, 0.104, 0.690, 0.030, 0.665), (front, -0.104, 0.680, -0.034, 0.668),
                                  (p.on("back"), -0.100, 0.790, -0.040, 0.720), (p.on("back"), 0.100, 0.785, 0.044, 0.710), (p.on("back"), 0.100, 0.690, 0.020, 0.660)):
        dx, dz = x1 - x0, z1 - z0                                                           # broad folds from the armpits and above the belt
        f = np.clip(((x - x0) * dx + (z - z0) * dz) / (dx * dx + dz * dz), 0, 1)
        far = np.hypot(x - x0 - f * dx, z - z0 - f * dz) / 0.0085
        p.height += np.where(where, 0.0042 * np.sin(np.pi * f) ** 0.7 * (np.exp(-far ** 2) - 0.45 * np.exp(-((far - 1.7) / 0.8) ** 2)), 0)
    p.patch(front, np.abs(x) - 0.0125, 0.0012, 0.004, 0.72)                                 # fly over the buttons
    for h in (0.565, 0.605, 0.685, 0.735, 0.785):
        p.dot(front, np.hypot(x, z - h), 0.0040, BUTTON, 0.001, rough=150)
    for h, low, inner, outer in ((0.752, 0.698, 0.030, 0.082), (0.604, 0.550, 0.032, 0.092)):  # four patch pockets
        where = front & (a > 0.02)
        p.patch(where, p.rect(a, z, inner, outer, low, h, 0.004), 0.0020, soft=0.0008)
        p.patch(where, p.rect(a, z + 0.10 * np.abs(a - (inner + outer) / 2), inner - 0.002, outer + 0.002, h - 0.018, h + 0.006, 0.003), 0.0018, shade=0.60, soft=0.0008)
        p.dot(where, np.hypot(a - (inner + outer) / 2, z - h + 0.014), 0.0036, BUTTON, 0.001, rough=150)
    p.groove(jacket, z - HEM - 0.006, 0.0010, 0.0006, 0.78)
    belt = np.where(jacket, np.abs(z - BELT_Z) - 0.0125, 1)
    p.shade(np.where(jacket, np.exp(-(np.maximum(belt, 0) / 0.006) ** 2), 0), 0.62)
    on = belt < 0
    p.mix(1 - ease(belt, -0.0008, 0.0008), WEB, 222, 90)
    p.height += np.where(on, 0.0022, 0)
    p.groove(jacket, belt + 0.0030, 0.0008, 0.0005, 0.82)
    way = np.arctan2(x, -y) * 0.095
    for row in (-0.0062, 0.0062):                                                           # eyelets
        p.dot(on, np.hypot((way / 0.0125 % 1 - 0.5) * 0.0125, z - BELT_Z - row), 0.0013, (52, 50, 38), -0.0008)
    buckle = np.where(front, p.rect(x, z, -0.014, 0.014, BELT_Z - 0.011, BELT_Z + 0.011, 0.002), 1)
    p.mix(1 - ease(buckle, -0.001, 0.001), (112, 106, 82), 110, 140, 150)
    p.groove(front & (buckle < 0), np.abs(x) - 0.004, 0.0010, 0.0010, 0.5)
    p.groove(front, buckle, 0.0012, 0.001, 0.5)
    # Braces, painted on so that they follow the cloth: from the pouches over the shoulders to the pack, and from the belt up to it.
    lane = a - np.interp(z, (0.66, 0.74, 0.84), (0.050, 0.053, 0.060))
    where = jacket & (z > BELT_Z + 0.013) & (a < 0.074) & (np.abs(p.n[..., 0]) < 0.9)
    brace = np.where(where, np.abs(lane) - 0.0088, 1)
    p.shade(np.where(where, np.exp(-(np.maximum(brace, 0) / 0.0040) ** 2), 0), 0.68)
    inside = 1 - ease(brace, -0.0016, 0.0014)
    p.mix(inside, tuple(0.88 * c for c in WEB), 222, 90)
    p.height += inside * 0.0026
    p.groove(brace < 0, brace + 0.0032, 0.0011, 0.0005, 0.86)
    slider = np.where(front & (brace < 0.0015), np.abs(z - 0.792) - 0.0055, 1)
    p.mix(1 - ease(slider, -0.0008, 0.0008), (84, 80, 60), 130, 130, 100)
    p.groove(slider < 0.01, slider, 0.0012, 0.0012, 0.5)
    # Shoulder tab: undyed cloth that takes the country's first colour.
    tab = np.where(p.on("front", "back", "arm") & (z > 0.80) & (p.n[..., 2] > 0.3), p.rect(a, y, 0.075, 0.121, 0.006, 0.027, 0.003), 1)
    p.patch(tab < 0.004, tab, 0.0016, 0.003, 0.7)
    inside = 1 - ease(tab, -0.0010, 0.0006)
    p.mix(inside ** 2 * 0.9, (190, 186, 174))
    p.tint[..., 0] = np.maximum(p.tint[..., 0], inside * 0.86)
    sleeve, shoulder, elbow, hand = p.on("arm"), np.array((0.106, 0.019, 0.799)), np.array((0.199, 0.013, 0.705)), np.array((0.299, -0.035, 0.593))
    p.limb_folds(sleeve, shoulder, elbow, (0.7, 0, 0.7), 0.042, random_folds(rng, 8, (0.72, 1.0), (0, 360), (0.06, 0.22), 0.0050, 0.0040))
    p.limb_folds(sleeve, elbow, hand, (0.7, 0, 0.7), 0.038, random_folds(rng, 8, (0.0, 0.28), (0, 360), (0.06, 0.22), 0.0050, 0.0040))
    p.limb_folds(sleeve, elbow, hand, (0.7, 0, 0.7), 0.034, random_folds(rng, 6, (0.45, 0.85), (0, 360), (0.05, 0.2), 0.0045, 0.0026))
    p.groove(jacket & (z > 0.80) & (a > 0.045) & (brace > 0.003) & (tab > 0.002), y - 0.014, 0.0012, 0.0008, 0.80)            # shoulder seam
    p.groove(p.on("back") & (a < 0.10) & (brace > 0.003), z - 0.800 + 0.12 * a, 0.0012, 0.0008, 0.80)         # yoke
    p.groove(p.on("back") & (a < 0.050) & (z > 0.84), z - 0.8680 - 3.0 * x ** 2, 0.0014, 0.0005, 0.86)           # foot of the collar
    # Cuffs, and pouches of canvas where the leather ones sat.
    wrist = np.where(p.on("arm"), (a - 0.296) * 0.80 - (z - 0.602) * 0.60, -1)
    p.patch(p.on("arm"), np.abs(wrist + 0.004) - 0.011, 0.0016, 0.003, 0.68)
    p.dot(sleeve & (p.n[..., 1] > 0.1), np.hypot(wrist + 0.004, z - 0.603), 0.0034, BUTTON, 0.0012, rough=150)
    pouch = p.on("pouch")
    p.mix(pouch, tuple(np.array(WEB) * 0.93), 222, 90, 0)
    p.shade(np.where(pouch, ease(0.648 - z, 0, 0.03), 0), 0.80)
    p.shade(np.where(pouch & (np.abs(p.n[..., 2]) > 0.7) & (p.n[..., 2] < 0), 1, 0), 0.5)
    for middle, half in ((0.034, 0.0125), (0.067, 0.0185)):
        where = pouch & (np.abs(a - middle) < half + 0.004)
        p.dot(where, np.hypot(a - middle, z - 0.648), 0.0036, (74, 68, 44), 0.0014, metal=120, rough=130)
    p.shade(np.where(pouch, ease(z, 0.641, 0.645), 0), 1.10)
    p.groove(pouch, z - 0.6410, 0.0022, 0.0020, 0.45)
    p.groove(pouch, z - 0.6465, 0.0008, 0.0005, 0.85)
    for middle in (0.034, 0.067):                                                           # tongue of each flap, loop on the belt
        tongue = np.where(pouch & (z > 0.640), np.abs(a - middle) - 0.0045, 1)
        p.patch(pouch & (z > 0.640), tongue, 0.0012, 0, 0.72)
    p.groove(pouch & (z < 0.640), np.minimum(np.abs(a - 0.0235), np.abs(a - 0.0790)), 0.0007, 0.0005, 0.82)
    p.groove(pouch, a - 0.0475, 0.0018, 0.0016, 0.5)
    p.shade(np.where(pouch, np.maximum(1 - ease(a, 0.016, 0.021), ease(a, 0.085, 0.092)), 0), 0.58)
    p.groove(pouch, z - 0.6165, 0.0030, 0.001, 0.55)
    gap = pouch & (a < 0.0175)                                                              # between the pouches: belt and buckle
    p.mix(gap, OLIVE, 222, 90)
    p.shade(gap, 0.75)
    p.mix(gap & (np.abs(z - BELT_Z) < 0.0130), WEB, 222, 90)
    buckle = np.where(gap, p.rect(x, z, -0.0125, 0.0125, BELT_Z - 0.0115, BELT_Z + 0.0115, 0.002), 1)
    p.mix(1 - ease(buckle, -0.0008, 0.0008), (122, 114, 86), 110, 140, 150)
    p.height += np.where(buckle < 0, 0.0014, 0)
    p.groove(gap, buckle, 0.0011, 0.0010, 0.45)
    p.groove(buckle < -0.002, np.abs(x) - 0.004, 0.0009, 0.0010, 0.5)


def paint_legs(p, x, y, z, legs, shin, own):
    rng = p.rng
    seam = np.where(legs | shin, ease(z, 0.205, 0.240) * (1 - ease(z, 0.268, 0.315)), 0)     # one cloth across the old border
    p.mix(seam, tuple(0.80 * c for c in TROUSER))
    knee, foot, ahead = np.array((0.080, 0.012, 0.275)), np.array((0.080, 0.034, BLOUSE)), (0, -1, 0)
    p.limb_folds(shin, knee, foot, ahead, 0.047, random_folds(rng, 9, (0.10, 0.55), (0, 360), (0.08, 0.30), 0.0060, 0.0042))
    p.limb_folds(shin, knee, foot, ahead, 0.050, random_folds(rng, 12, (0.55, 0.92), (0, 360), (0.05, 0.22), 0.0055, 0.0050))
    p.limb_folds(legs | shin, knee + (0, 0, 0.035), foot + (0, 0, 0.045), ahead, 0.049, random_folds(rng, 9, (0.1, 0.9), (0, 360), (0.15, 0.45), 0.0065, 0.0040))
    own[:] = np.maximum(own, seam)
    hip = np.array((0.064, 0.0, 0.50))
    p.limb_folds(legs, hip, knee + (0, -0.010, 0.030), ahead, 0.052, random_folds(rng, 7, (0.78, 1.0), (100, 260), (0.03, 0.14), 0.0055, 0.0042))
    p.limb_folds(legs, hip, knee + (0, -0.010, 0.030), ahead, 0.052, random_folds(rng, 5, (0.80, 0.98), (-60, 60), (0.03, 0.12), 0.0050, 0.0026))
    p.limb_folds(legs, hip, knee, ahead, 0.056, random_folds(rng, 6, (0.02, 0.22), (110, 250), (0.10, 0.25), 0.0060, 0.0036))
    p.groove(legs & (p.n[..., 0] * np.sign(x) > 0.5) & (z < 0.372), y - 0.004, 0.0011, 0.0007, 0.82)
    p.shade(np.where(shin, 1 - ease(z, BLOUSE, 0.176), 0), 0.55)
    out = legs & (p.n[..., 0] * np.sign(x) > 0.35)                                          # thigh pockets
    p.patch(out, p.rect(y, z, -0.034, 0.034, 0.372, 0.440, 0.004), 0.0030, 0.0035, 0.58)
    p.patch(out, p.rect(y, z, -0.036, 0.036, 0.424, 0.447, 0.003), 0.0022, 0.003, 0.60)
    p.shade(np.where(legs, ease(z, HEM - 0.020, HEM + 0.004), 0), 0.55)                     # under the jacket


def paint_boots(p, x, y, z, old, own):
    boot, a = p.on("boot"), np.abs(x)
    p.mix(boot | p.on("sole"), LEATHER, 150, 120, 0)
    shaft = boot & (z > 0.074)
    p.colour[boot] = recoloured(old, boot & ~shaft, LEATHER, 0.6)[boot]
    p.colour[shaft] = LEATHER
    own[:] = np.where(boot, ease(z, 0.066, 0.078), own)
    p.colour[p.on("sole")] = DARK
    p.colour[boot] *= (1 + 0.10 * p.noise(0.02, 41) + 0.07 * p.noise(0.006, 42))[boot][:, None]
    p.groove(boot, z - 0.012, 0.0022, 0.0012, 0.5)
    p.groove(boot & (z < 0.05), y + 0.066 - 5 * np.maximum(a - 0.081, 0) ** 2, 0.0015, 0.0012, 0.55)  # toe cap
    p.groove(boot & (z < 0.075) & (z > 0.012), y - 0.028, 0.0012, 0.0010, 0.65)             # heel
    p.shade(boot & (z < 0.012), 0.55)
    laces = boot & (p.n[..., 1] < -0.35) & (z > 0.050)
    middle = 0.0815
    tongue = np.where(laces, np.abs(a - middle) - 0.0090, 1)
    p.mix(np.where(tongue < 0, 0.7, 0), (42, 31, 25))
    rung = np.abs((z / 0.0115) % 1 - 0.5) * 0.0115
    lace = np.where(laces & (np.abs(a - middle) < 0.0115), 1 - ease(rung, 0.0012, 0.0026), 0)
    p.mix(lace * 0.8, HIDE)
    p.height += lace * 0.0010
    p.shade(np.where(boot, ease(z, BLOUSE - 0.022, BLOUSE - 0.002), 0), 0.50)


def paint_skin(p, x, y, z, a, old):
    """The game's face without the moustache; the eyes calmer, in the helmet's shadow; a shaven jaw. Returns where the moustache was."""
    skin = p.on("head", "hand")
    p.mix(skin, (190, 130, 95), 168, 105, 0)
    p.colour[skin] = old[skin]
    face = p.on("head") & (y < -0.03)
    row, column = np.mgrid[0:1024, 0:1024]
    tache = face & (column > 564) & (column < 609) & (np.abs(row - 441) < 54)
    around = face & (column > 545) & (column < 612) & (np.abs(row - 441) < 84)
    p.colour = np.where(tache[..., None], filled(old, tache, around), p.colour)
    blob = lambda cx, cz, wx, wz: np.where(face, np.exp(-(((a - cx) / wx) ** 2 + ((z - cz) / wz) ** 2)), 0)
    line = lambda h, wide, end, bow=0.0: np.where(face, np.exp(-((z - h - bow * a ** 2) / wide) ** 2) * (1 - ease(a, end * 0.55, end)), 0)
    p.mix(np.minimum(1.6 * blob(0.0, 0.9475, 0.022, 0.0058), 1) * 0.95, (218, 157, 123))                         # clear skin under the nose
    p.mix(line(0.9359, 0.0030, 0.0150) * 0.85, (172, 100, 83))                               # lower lip
    p.mix(line(0.9414, 0.0019, 0.0155, -5) * 0.60, (146, 82, 67))                           # upper lip
    p.mix(line(0.9393, 0.0009, 0.0170, -3) * 0.80, (76, 40, 34))
    p.shade(line(0.9355, 0.0012, 0.009), 1.10)
    p.shade(line(0.9308, 0.0016, 0.012), 0.86)
    beard = p.on("head") & (z < 0.955)
    p.mix(np.where(beard, (1 - np.minimum(1.6 * blob(0.0, 0.9475, 0.026, 0.0065), 1)) * 0.20 * ease(0.956 - z, 0, 0.012) * (1 - ease(y, 0.0, 0.025)), 0) * (1 - 0.8 * line(0.939, 0.006, 0.02)), (74, 60, 54))
    p.shade(np.where(p.on("head"), ease(z, 0.980, 1.000), 0), 0.66)                         # the helmet's shadow
    p.mix(p.on("head") * ease(z, 1.001, 1.008) * 0.8, (36, 30, 24))
    near = np.minimum(np.hypot(row - 400, column - 647), np.hypot(row - 482, column - 647))
    eye = face * (1 - ease(near, 13, 18)) * ease(old[..., 1] / np.maximum(old[..., 0], 1), 0.97, 1.08)   # green eyes to brown
    p.colour += (grey(p.colour)[..., None] * (0.80, 0.61, 0.46) - p.colour) * eye[..., None]
    white = face * (1 - ease(near, 10, 14)) * ease(grey(old), 120, 160) * (1 - eye)
    p.mix(white * 0.45, (206, 192, 176))
    p.shade(face * (1 - ease(near, 11, 16)) * ease(column, 650, 656), 0.62)                 # upper lid
    return tache | (face & (a < 0.026) & (z > 0.9405) & (z < 0.9525))


def paint_kit(p: Paint):
    x, y, z = (p.p[..., i] for i in range(3))
    paint_helmet(p, x, y, z)
    paint_bags(p, x, y, z)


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
    side = np.arctan2(x / 0.0665, -(y - 0.004) / 0.078)                                     # how far down to the rim, by place: straight edges
    rim = 0.982 + 0.023 * np.maximum(np.cos(side), 0) ** 1.5 - 0.028 * np.maximum(-np.cos(side), 0)
    band = np.abs((CROWN - z) / (CROWN - rim) - 0.850) - 0.058                              # elastic band, second colour
    net = np.where(on & (far < 0.95) & (band > 0), net, 0)
    p.mix(net * 0.36, (126, 120, 86), 225)
    p.height += net * 0.0009
    knots = np.where(on, np.clip(p.noise(0.011, 63) - 0.25, 0, 1), 0) * (band > 0.02) * (far < 0.9)
    p.mix(knots * 0.7, (66, 72, 46))
    p.height += knots * 0.0014
    p.patch(on, band * 0.09, 0.0016, 0, 0.78, 0.0014)
    inside = np.where(on, 1 - ease(band, -0.008, 0.008), 0)
    p.mix(inside ** 2 * 0.9, (190, 186, 172))
    p.tint[..., 0] = np.maximum(p.tint[..., 0], inside * 0.86)
    edge = np.where(on, ease(far, 0.945, 0.975), 0)
    p.mix(edge * 0.8, (98, 98, 74), 130, 130, 60)
    p.mix(p.on("rim"), (44, 42, 32), 215, 80)


def paint_bags(p, x, y, z):

    for name, colour, seed in (("pack", CANVAS, 35), ("tool", (130, 120, 86), 37), ("canteen", (122, 115, 81), 39)):
        cloth(p, p.on(name), colour, seed, 0.06)
    edge = lambda where, s0, s1, t0, t1, w, h: np.where(where, p.rect(p.s * w, p.t * h, s0 * w, s1 * w, t0 * h, t1 * h), 1)
    # Unfolded boxes: the front is the middle of the chart.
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
    cap = can & (p.t < 0.17)
    flap = np.where(can, (p.t - 0.47 - 0.05 * np.cos(p.s * 4 * math.pi)) * 0.11, 1)         # two flaps, snapped together in front
    p.patch(can, flap, 0.0020, 0.003, 0.55)
    middle = np.abs(p.s - 0.5) * 0.14
    p.groove(can, middle * np.where(p.t < 0.5, 1, 9), 0.0010, 0.0010, 0.6)
    for side in (-1, 1):
        p.dot(can, np.hypot((p.s - 0.5) * 0.14 - side * 0.009, (p.t - 0.42) * 0.11), 0.0032, (88, 80, 52), 0.0016, metal=130)
    p.groove(can, (p.t - 0.86) * 0.11, 0.0012, 0.0008, 0.7)
    p.mix(cap, (34, 34, 32), 150, 110)
    wood = p.on("handle")
    p.mix(wood, (104, 78, 50), 180, 90, 0)
    p.colour[wood] *= (1 + 0.12 * p.noise(0.004, 47, (1, 1, 8)))[wood][:, None]
    p.mix(wood & (p.t < 0.14), (60, 62, 52), 140, 120, 100)

    roll = p.on("roll")
    p.mix(roll, (206, 202, 188), 214, 95, 0)                                               # pale, for the country's colour
    p.colour[roll] *= (1 + 0.07 * p.noise(0.03, 44) + 0.05 * p.noise(0.01, 45))[roll][:, None]
    p.tint[..., 0] = np.where(roll, 0.88, p.tint[..., 0])
    for k in range(5):
        a = -0.07 + 0.035 * k
        p.fold(roll, [(a, ROLL[1] - 0.018, ROLL[2] + 0.015), (a + 0.012, ROLL[1], ROLL[2] + 0.021), (a + 0.026, ROLL[1] + 0.018, ROLL[2] + 0.012)], 0.005, 0.0022)
    p.groove(roll & (np.abs(x) < 0.0815), y - ROLL[1] - 0.015 - 0.02 * p.noise(0.05, 46), 0.0016, 0.0016, 0.55)
    ends = roll & (np.abs(p.n[..., 0]) > 0.8)
    ring = np.hypot(y - ROLL[1], z - ROLL[2])
    p.groove(ends, np.abs((ring / 0.0050 + np.arctan2(z - ROLL[2], y - ROLL[1]) / 6.283) % 1 - 0.5) * 0.0050, 0.0012, 0.0012, 0.55)
    for a in (-0.036, 0.036):
        d_ = np.where(roll & ~ends, np.abs(x - a) - 0.0055, 1)
        p.patch(roll, d_, 0.0018, 0, 0.5)
        hit = 1 - ease(d_, -0.001, 0.0006)
        p.mix(hit * 0.9, WEB)
        p.tint[..., 0] *= 1 - hit
