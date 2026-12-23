"""The model train_coach, built by tools/3d/vehicles.py, which also paints its texture."""
from vehicles import *
from models.car_saloon import both, turned
from models.truck_lorry import skin
from models.train_diesel import bogie, coupling, rail_buffer, rod, roof_fan

HALF, FOOT, SILL, EAVE, TOP = 0.180, 0.112, 0.145, 0.420, 0.500  # green and blue: half width, lower edge, top of the skirt, gutter, roof
PROFILE = ((0.172, FOOT), (HALF, SILL), (HALF, EAVE), (0.170, 0.449), (0.138, 0.476), (0.082, 0.493), (0, TOP))
END, REACH = 0.850, 0.8695  # end wall; buffers and bellows, half the distance between two coaches
BEAM = 0.845  # face of the buffer beam
BOGIE = 0.55
PANES, PANE = [0.09 + 0.07 * k for k in range(12)], 0.05  # painted windows and doors: place along the side
DOORS = ((0.025, 0.060), (0.945, 0.980))

# High-speed coach, with the section of train_fast. Its front bellows run on into the back ones of the vehicle ahead,
# because the power car ends 0.05 short of the joint.
F_HALF, F_SILL, F_EAVE, F_FOOT, F_END, F_FRONT = 0.190, 0.130, 0.370, 0.048, 0.855, 0.920
CROWN = ((0, 11, 23, 35, 48, 63.4, 77, 90), (0, 18, 38, 63.4, 90), (0, 45, 90))
CUT, SPAN = 0.088, (0.185, 0.215)  # skirt over the bogies


class Side:
    """Flat side wall that carries the painted strip; s runs along it, t down it, as in the texture."""

    def __init__(self, p, strip, half, end, z):
        self.p, self.strip, self.half, self.end, self.z = p, strip, half, end, z

    def y(self, s):
        return (2 * s - 1) * self.end

    def at(self, s, t, out=0.0):
        return self.half + out, self.y(s), self.z(t)

    def patch(self, corners, strip=None, out=0.0, places=None):
        """Face over the places (s, t), anticlockwise from the front at the bottom."""
        both(self.p, [self.at(*c, out) for c in corners], [self.p.sheet.uv(strip or self.strip, *c) for c in places or corners])

    def rect(self, s0, s1, t0, t1, strip=None, out=0.0, places=None):
        self.patch([(s0, t1), (s1, t1), (s1, t0), (s0, t0)], strip, out, places)

    def openings(self, s0, s1, top, low, t0, t1, holes, post=None):
        """Wall from s0 to s1 round a row of openings; post is the strip between them."""
        ends = [s for a, b in holes for s in (a, b)]
        self.patch([(s0, low), (s1, low), (s1, t1)] + [(s, t1) for s in ends[::-1]] + [(s0, t1)])
        self.patch([(s0, t0)] + [(s, t0) for s in ends] + [(s1, t0), (s1, top), (s0, top)])
        edges = [s0, *ends, s1]
        for i in range(0, len(edges), 2):
            inner = post and 0 < i < len(edges) - 2
            self.rect(edges[i], edges[i + 1], t0, t1, post if inner else None, places=[(q, r) for q, r in ((0, 0.9), (0.02, 0.9), (0.02, 0.5), (0, 0.5))] if inner else None)

    def recess(self, s0, s1, t0, t1, deep, strip):
        """Sunken pane with its reveal."""
        self.rect(s0, s1, t0, t1, out=-deep)
        ring = [(s0, t1), (s1, t1), (s1, t0), (s0, t0)]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            both(self.p, [self.at(*a), self.at(*b), self.at(*b, -deep), self.at(*a, -deep)], [self.p.sheet.uv(strip, *q) for q in ((0, 0.3), (0.02, 0.3), (0.02, 0.1), (0, 0.1))])

    def ridge(self, t, high, out, s0, s1):
        """Pressed rib along the wall that keeps the painted colours."""
        uv = self.p.sheet.uv
        for (ta, oa), (tb, ob) in (((t + high, 0), (t, out)), ((t, out), (t - high, 0))):
            both(self.p, [self.at(s0, ta, oa), self.at(s1, ta, oa), self.at(s1, tb, ob), self.at(s0, tb, ob)], [uv(self.strip, *q) for q in ((s0, ta), (s1, ta), (s1, tb), (s0, tb))])


def end_wall(p, ring, y, half, top, foot):
    """Flat end that faces back, with the painted gangway."""
    back = [(-x, z) for x, z in ring] + [q for q in ring[::-1] if q[0] > 0]
    p.face([(x, y, z) for x, z in back], [p.sheet.uv("ends", (0.5 - x / half * 0.48) / 16, 0.03 + 0.94 * (top - z) / (top - foot)) for x, z in back])


def bellows(p, folds, low, high, inside):
    """Rubber gangway facing back: folds (y, half width), its foot, the shoulder at half width 0, and the clear half width."""
    uv = p.sheet.uv
    shape = lambda y, w: [(w, y, low), (w, y, high + w), (w - 0.020, y, high + w + 0.012), (0, y, high + w + 0.014)]
    for n, (a, b) in enumerate(zip(folds, folds[1:])):
        c, d = shape(*a), shape(*b)
        for i in range(3):
            both(p, [c[i], d[i], d[i + 1], c[i + 1]], [uv("black", s, (0.9, 0.3)[n % 2]) for s in (0, 0.01, 0.1, 0.11)])
    last = folds[-1][0]
    mouth, inner = shape(*folds[-1]), shape(last, inside)
    door = [(x, last - 0.010, z) for x, _, z in inner]
    for i in range(3):
        both(p, [mouth[i], inner[i], inner[i + 1], mouth[i + 1]], [uv("black", s, 0.2) for s in (0, 0.01, 0.1, 0.11)])
        both(p, [inner[i], door[i], door[i + 1], inner[i + 1]], [uv("black", s, 0.9) for s in (0, 0.01, 0.1, 0.11)])
    panel = [(-x, y, z) for x, y, z in door] + door[-2::-1]
    top = door[-1][2]
    p.face(panel, [uv("ends", (0.5 - x / inside * 0.12) / 16, 0.22 + 0.72 * (top - z) / (top - low)) for x, _, z in panel])


# Green and blue

def roof_at(x):
    return float(kit.np.interp(abs(x), [q[0] for q in PROFILE[:1:-1]], [q[1] for q in PROFILE[:1:-1]]))


def shell(p, level, side):
    """Sides with sunken windows and doors, skirt, and the round roof that dips at the ends."""
    wall = Side(p, side, HALF, END, lambda t: EAVE - (EAVE - SILL) * t / 0.86)
    crown = PROFILE[2:] if level < 2 else (PROFILE[2], PROFILE[4], PROFILE[6])
    cuts = [0, *DOORS[0], *DOORS[1], 1] if level == 0 else [0, 1]
    for a, b in zip(cuts, cuts[1:]):
        both(p, [(q[0], wall.y(s), q[1]) for q, s in ((PROFILE[0], a), (PROFILE[0], b), (PROFILE[1], b), (PROFILE[1], a))], [p.sheet.uv(side, *q) for q in ((a, 1), (b, 1), (b, 0.86), (a, 0.86))])
    if level:
        wall.rect(0, 1, 0, 0.86)
    else:
        for a, b in ((0, DOORS[0][0]), (DOORS[1][1], 1)):
            wall.rect(a, b, 0, 0.86)
        for a, b in DOORS:
            wall.rect(a, b, 0, 0.10)
            wall.recess(a, b, 0.10, 0.86, 0.006, "dark")
        holes = [(s + 0.0014, s + PANE - 0.0014) for s in PANES]
        wall.openings(DOORS[0][1], DOORS[1][0], 0, 0.86, 0.182, 0.488, holes)
        for a, b in holes:
            wall.recess(a, b, 0.182, 0.488, 0.008, "chrome")
    dip = [(max(x - 0.014, 0) if i else x, z - 0.012 * (i > 0)) for i, (x, z) in enumerate(crown)]
    rounds = [(-END, dip), (-END + 0.022, crown), (END - 0.022, crown), (END, dip)] if level == 0 else [(-END, crown), (END, crown)]
    strips = [("roof", 0.40, 0.2), ("roof", 0.2, 0), ("roof", 1, 0.88), ("roof", 0.88, 0.74)] if level < 2 else [("roof", 0.40, 0), ("roof", 1, 0.74)]
    skin(p, [((y + END) / 2 / END, [(x, y, z) for x, z in ring]) for y, ring in rounds], strips)
    p.panel([(-0.170, -END, FOOT + 0.001), (-0.170, END, FOOT + 0.001), (0.170, END, FOOT + 0.001), (0.170, -END, FOOT + 0.001)], "dark")
    for turn in (0, 180):
        p.at(turn=turn)
        end_wall(p, list(PROFILE[:2]) + list(rounds[0][1]), END, HALF, TOP, FOOT)
    p.at()
    return wall


def roof_rib(p, y, wide=0.007, out=0.005):
    """Strap over the roof, from gutter to gutter."""
    ring = [(HALF - 0.003, EAVE + 0.007), *PROFILE[3:]]
    lift = [(x * (1 + out / HALF * (i > 0)), z + out * (i > 0)) for i, (x, z) in enumerate(ring)]
    for (a, la), (b, lb) in zip(zip(ring, lift), list(zip(ring, lift))[1:]):
        for v, low, high in ((-1, (a, b), (la, lb)), (1, (la, lb), (a, b))):
            y0, y1 = (y - wide, y) if v < 0 else (y, y + wide)
            both(p, [(low[0][0], y0, low[0][1]), (high[0][0], y1, high[0][1]), (high[1][0], y1, high[1][1]), (low[1][0], y0, low[1][1])], [p.sheet.uv("roof", s, 0.3) for s in (0.004, 0.012, 0.012, 0.004)])


def hood(p, x, y, wide, long, z0, z1, slope, strips):
    """Casing on the roof with leaning ends; wide and long are half sizes, strips those of side, end and top."""
    foot = [(x + i * wide, y + j * long) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    head = [(x + i * wide * 0.8, y + j * (long - slope)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        k = (i + 1) % 4
        p.panel([(*foot[i], z0), (*foot[k], z0), (*head[k], z1), (*head[i], z1)], strips[1 - i % 2])
    p.flat(*head[0], *head[2], z1, strips[2])


def classic_roof(p, level, old):
    """Green: straps and two rows of ventilators. Blue: smooth, with a duct along the middle."""
    uv = p.sheet.uv
    if level == 2:
        return
    if old:
        for k in range(4):
            for x in (-0.078, 0.078):
                hood(p, x, -0.60 + 0.40 * k, 0.017, 0.038, roof_at(0.095) - 0.004, roof_at(0.078) + 0.021, 0.014, ("equip", "dark", "equip"))
    else:
        for y in (-0.66, 0.66):
            hood(p, 0, y, 0.050, 0.060, roof_at(0.05) - 0.004, TOP + 0.013, 0.012, ("vents", "equip", "equip"))
        hood(p, 0, 0, 0.034, 0.44, roof_at(0.034) - 0.004, TOP + 0.010, 0.030, ("dark", "dark", "equip"))
    if level:
        return
    for y in (-0.79, 0, 0.79) if old else (-0.79, -0.53, 0.53, 0.79):
        roof_rib(p, y)
    y0, y1 = -END + 0.006, END - 0.006
    for x0, z0, x1, z1, t in ((0, EAVE - 0.006, 0.008, EAVE, 0.7), (0.008, EAVE, -0.003, EAVE + 0.008, 0.2)):  # gutter
        both(p, [(HALF + x0, y0, z0), (HALF + x0, y1, z0), (HALF + x1, y1, z1), (HALF + x1, y0, z1)], [uv("dark", s, v) for s, v in ((0, t + 0.2), (1, t + 0.2), (1, t - 0.1), (0, t - 0.1))])


def classic_end(p, level):
    """Beam, buffers, coupling, bellows, lamps and rails; facing back."""
    p.box(-0.150, 0.800, 0.150, BEAM, 0.078, FOOT + 0.003, "dark", open_sides="f")
    if level:
        p.box(-0.066, END - 0.002, 0.066, REACH, FOOT + 0.006, 0.440, "black", open_sides="f")
    if level == 2:
        return
    for side in (-1, 1):
        rail_buffer(p, side * 0.108, BEAM, 0.099, 1, reach=REACH - BEAM, sides=(7, 6)[level])
        if level == 0:
            turned(p, (side * 0.155, END, 0.186), 1, 1, ((0.0135, -0.002, "chrome"), (0.0115, 0.008, None)), 7, 6)
    if level:
        return
    folds = [(END - 0.001, 0.060)] + [(END + 0.006, 0.070), (END + 0.012, 0.061), (REACH, 0.069)]
    bellows(p, folds, FOOT + 0.006, 0.366, 0.046)
    coupling(p, BEAM, 0.100, 1, (0.052,))


def classic_under(p, level, old):
    """Battery boxes, air tanks and dynamo; green hangs on trusses, blue has a trough down the middle."""
    floor = FOOT + 0.003
    if level == 2:
        p.box(-0.140, -0.24, 0.140, 0.24, 0.048, floor, "dark")
        return
    if not old:
        p.box(-0.075, -0.345, 0.075, 0.345, 0.040, floor, "tank")
    for side in (-1, 1):
        a, b = sorted((side * 0.160, side * 0.070))
        p.box(a, -0.150, b, 0.020, 0.052, floor, "equip")
        if level:
            p.box(a, 0.090, b, 0.250, 0.060, floor, "tank")
            continue
        for way in (-1, 1):
            turned(p, (side * 0.134, 0.165 + way * 0.080, 0.084), 1, way, ((0.026, -0.080, "tank"), (0.026, 0, None)), 11, 7)
        if old:
            x = side * 0.168
            path = ((x, -0.345, FOOT + 0.002), (x, -0.175, 0.040), (x, 0.265, 0.040), (x, 0.345, FOOT + 0.002))
            for a, b in zip(path, path[1:]):
                rod(p, a, b, 0.010, "buffer")
            for _, y, _ in path[1:3]:
                rod(p, (x, y, 0.040), (x, y, FOOT + 0.002), 0.011, "dark")
        else:  # second box, with cooling slots
            a, b = sorted((side * 0.160, side * 0.076))
            p.box(a, -0.320, b, -0.190, 0.060, floor, "louvres", "dark")
    if level == 0:  # dynamo with its belt to the axle
        x = 0 if old else -0.115
        y = -0.255 if old else 0.300
        turned(p, (x, y, 0.076), 1, -1, ((0.030, -0.075, "equip"), (0.030, 0, None)), 11, 6)
        rod(p, (x, y + 0.03, 0.100), (x, y + 0.03, floor + 0.002), 0.016, "dark")


def hand_rail(p, y, low, high, out=0.010):
    """Upright rail beside a door, on both sides, with flat feet that show from above."""
    for side in (-1, 1):
        rod(p, (side * (HALF + out), y, low), (side * (HALF + out), y, high), 0.006, "chrome")
    for z in (low, high):
        both(p, [(HALF - 0.001, y - 0.003, z), (HALF + out, y - 0.003, z), (HALF + out, y + 0.003, z), (HALF - 0.001, y + 0.003, z)], [p.sheet.uv("chrome", 0.01, v) for v in (0.2, 0.2, 0.4, 0.4)])


def classic(p, level, side):
    old = side == "side_green"
    wall = shell(p, level, side)
    classic_roof(p, level, old)
    for turn in (0, 180):
        p.at(turn=turn)
        classic_end(p, level)
    p.at()
    classic_under(p, level, old)
    for y in (-BOGIE, BOGIE):
        bogie(p, level, y, (-0.115, 0.115), 0.052, 0.156, 0.108, sides=(9, 8, 5)[level])
    if level:
        return
    for a, b in DOORS:
        for s in (a - 0.0044, b + 0.0044):
            hand_rail(p, wall.y(s), wall.z(0.80), wall.z(0.32))
        for side in (-1, 1):
            x0, x1 = sorted((side * 0.182, side * 0.156))
            for z in (0.090, 0.056):
                p.box(x0, wall.y(a), x1, wall.y(b), z - 0.005, z, "dark", "louvres", open_sides="fbl" if side > 0 else "fbr")
            for s in (a, b):
                rod(p, (side * 0.177, wall.y(s), FOOT + 0.01), (side * 0.177, wall.y(s), 0.051), 0.006, "buffer")
    if not old:
        for k in range(6):
            wall.ridge(0.535 + 0.042 * k, 0.017, 0.005, DOORS[0][1] + 0.008, DOORS[1][0] - 0.008)


# High-speed

def crown_at(degrees):
    a = math.radians(degrees)
    return (F_HALF * max(math.cos(a), 0) ** 0.8 if degrees < 90 else 0), F_EAVE + (TOP - F_EAVE) * math.sin(a) ** 0.8


def fast_roof_at(x):
    return F_EAVE + (TOP - F_EAVE) * (1 - (abs(x) / F_HALF) ** 2.5) ** 0.4


def slope(z):
    return F_HALF * (0.95 + 0.05 * (z - F_FOOT) / (F_SILL - F_FOOT))


def fast_shell(p, level):
    """Sides with the dark window ribbon, skirt that rises over the bogies, and the round roof."""
    side, uv = "side_coach_fast", p.sheet.uv
    wall = Side(p, side, F_HALF, F_END, lambda t: F_SILL + (F_EAVE - F_SILL) * (0.86 - t) / 0.76)
    if level < 2:
        holes = [(s, s + PANE) for s in PANES]
        s0, s1 = DOORS[0][1], DOORS[1][0]
        wall.openings(s0, s1, 0.10, 0.86, 0.155, 0.522, [(PANES[0] - 0.006, PANES[-1] + PANE + 0.006)])
        ribbon = [PANES[0] - 0.006, *(s for h in holes for s in h), PANES[-1] + PANE + 0.006]
        deep = 0.0025 if level == 0 else 0
        for i, (a, b) in enumerate(zip(ribbon, ribbon[1:])):
            if i % 2:
                wall.rect(a, b, 0.155, 0.522, out=-deep, places=[(a + 0.0076, 0.45), (b - 0.0076, 0.45), (b - 0.0076, 0.225), (a + 0.0076, 0.225)])
            else:
                wall.rect(a, b, 0.155, 0.522, "black", -deep, [(0, 0.9), (0.01, 0.9), (0.01, 0.6), (0, 0.6)])
        if deep:
            ring = [(ribbon[0], 0.522), (ribbon[-1], 0.522), (ribbon[-1], 0.155), (ribbon[0], 0.155)]
            for a, b in zip(ring, ring[1:] + ring[:1]):
                both(p, [wall.at(*a), wall.at(*b), wall.at(*b, -deep), wall.at(*a, -deep)], [uv("black", s, 0.9) for s in (0, 1, 1, 0)])
        for a, b in ((0, s0), (s1, 1)):
            wall.rect(a, b, 0.10, 0.86)
    else:
        wall.rect(0, 1, 0.10, 0.86)
    ring = [crown_at(a) for a in CROWN[level]]
    skin(p, [(s, [(x, y, z) for x, z in ring]) for s, y in ((0.23, -F_END), (0.35, F_END))], [(side, 0.095, 0.06)] + [(side, 0.06, 0.04)] * (len(ring) - 2))
    line = [(-F_END, F_FOOT), (F_END, F_FOOT)]
    if level < 2:
        line[1:1] = [(c + way * SPAN[way * near < 0], CUT if way * near > 0 else F_FOOT) for c in (-BOGIE, BOGIE) for way, near in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        line = sorted(line)
    row = lambda z: 1 - 0.14 * (z - F_FOOT) / (F_SILL - F_FOOT)
    for (ya, za), (yb, zb) in zip(line, line[1:]):
        points = [(slope(za), ya, za), (slope(zb), yb, zb), (F_HALF, yb, F_SILL), (F_HALF, ya, F_SILL)]
        both(p, points, [uv(side, y / 2 / F_END + 0.5, row(z)) for _, y, z in points])
    p.panel([(-0.170, -F_END, 0.104), (-0.170, F_END, 0.104), (0.170, F_END, 0.104), (0.170, -F_END, 0.104)], "dark")
    for turn in (0, 180):
        p.at(turn=turn)
        end_wall(p, [(slope(F_FOOT), F_FOOT), (F_HALF, F_SILL), *ring], F_END, F_HALF, TOP, F_FOOT)
    p.at()
    return wall


def fast_doors(p, wall):
    """Plug doors that stand a little proud, with rubber round them, and a step below."""
    uv = p.sheet.uv
    for a, b in DOORS:
        foot = [(a - 0.0022, 0.875), (b + 0.0022, 0.875), (b + 0.0022, 0.112), (a - 0.0022, 0.112)]
        leaf = [(a + 0.001, 0.86), (b - 0.001, 0.86), (b - 0.001, 0.13), (a + 0.001, 0.13)]
        wall.patch(leaf, out=0.004)
        for i in range(4):
            k = (i + 1) % 4
            both(p, [wall.at(*foot[i]), wall.at(*foot[k]), wall.at(*leaf[k], 0.004), wall.at(*leaf[i], 0.004)], [uv("black", *q) for q in ((0, 0.9), (0.02, 0.9), (0.02, 0.4), (0, 0.4))])
        y0, y1 = wall.y(a), wall.y(b)
        both(p, [(slope(0.090) + 0.003, y0, 0.090), (slope(0.090) + 0.003, y1, 0.090), (slope(0.116) + 0.003, y1, 0.116), (slope(0.116) + 0.003, y0, 0.116)], [uv("black", *q) for q in ((0, 0.9), (0.02, 0.9), (0.02, 0.5), (0, 0.5))])
        for side in (-1, 1):
            x0, x1 = sorted((side * (F_HALF - 0.010), side * (F_HALF + 0.006)))
            p.box(x0, y0, x1, y1, 0.088, 0.093, "chrome", "louvres", open_sides="l" if side > 0 else "r")


def fast_skirt(p):
    """Hatches with slots in the skirt between the bogies, and slots above them."""
    uv = p.sheet.uv

    def plate(y0, y1, z0, z1, strip, long):
        both(p, [(slope(z0) + 0.003, y0, z0), (slope(z0) + 0.003, y1, z0), (slope(z1) + 0.003, y1, z1), (slope(z1) + 0.003, y0, z1)], [uv(strip, *q) for q in ((0, 1), (long, 1), (long, 0), (0, 0))])
    for k in range(4):
        y = -0.312 + 0.160 * k
        for a in (y, y + 0.138):
            plate(a, a + 0.006, 0.054, 0.122, "dark", 0.02)
        plate(y + 0.030, y + 0.114, 0.074, 0.098, "louvres", 0.0625)
    for c in (-BOGIE, BOGIE):
        for k in range(3):
            plate(c - 0.120 + 0.085 * k, c - 0.050 + 0.085 * k, 0.096, 0.121, "louvres", 0.06)


def fast_roof(p, level):
    """Two air conditioning units under smooth casings, cable duct between them, aerial pods."""
    z, half = TOP + 0.010, 0.082
    low = fast_roof_at(half + 0.014) - 0.003
    for c in (-0.52, 0.52):
        y0, y1 = c - 0.190, c + 0.190
        if level:
            p.box(-half, y0, half, y1, 0.474, z, "vents", "plain_fast")
            if level == 2:
                continue
        else:
            foot = [(i * (half + 0.014), y, low) for i, y in ((-1, y0 - 0.045), (1, y0 - 0.045), (1, y1 + 0.045), (-1, y1 + 0.045))]
            head = [(i * half, y, z) for i, y in ((-1, y0), (1, y0), (1, y1), (-1, y1))]
            for i, strip in enumerate(("plain_fast", "vents") * 2):
                k = (i + 1) % 4
                p.panel([foot[i], foot[k], head[k], head[i]], strip)
            p.flat(-half, y0, half, y1, z, "plain_fast")
        for y in (c - 0.120, c, c + 0.120) if level == 0 else (c,):
            roof_fan(p, 0, y, z, 0.050, (10, 6)[level], 0.007, "dark")
    if level:
        return
    hood(p, 0, 0, 0.030, 0.275, fast_roof_at(0.03) - 0.004, TOP + 0.012, 0.03, ("dark", "plain_fast", "plain_fast"))
    for y in (-0.810, 0.810):
        hood(p, 0.045, y, 0.022, 0.026, fast_roof_at(0.067) - 0.003, fast_roof_at(0.045) + 0.013, 0.010, ("plain_fast",) * 3)


def fast_end(p, level, front):
    """Bellows, lamps, bar coupler and hoses; facing back."""
    reach = F_FRONT if front else REACH
    if level:
        w = 0.072 if front else 0.080
        p.box(-w, F_END - 0.002, w, reach, 0.114 if front else 0.108, 0.425 if front else 0.435, "black", open_sides="f")
        return
    if front:  # slimmer, so that they slide into the wide ones
        folds = [(F_END - 0.001 + 0.011 * k, (0.066, 0.073)[k % 2]) for k in range(6)] + [(reach, 0.069)]
        bellows(p, folds, 0.114, 0.352, 0.050)
    else:
        bellows(p, ((F_END - 0.001, 0.077), (0.859, 0.087), (0.863, 0.078), (0.867, 0.087), (reach, 0.082)), 0.108, 0.360, 0.060)
    for side in (-1, 1):
        turned(p, (side * 0.163, F_END, 0.136), 1, 1, ((0.016, -0.002, "chrome"), (0.0135, 0.007, None)), 7, 8)
        rod(p, (side * 0.112, F_END - 0.002, 0.108), (side * 0.112, 0.866, 0.066), 0.007, "black")
    p.box(-0.022, F_END - 0.030, 0.022, REACH, 0.066, 0.098, "buffer", open_sides="f")


def fast(p, level):
    wall = fast_shell(p, level)
    fast_roof(p, level)
    for turn in (0, 180):
        p.at(turn=turn)
        fast_end(p, level, turn == 180)
    p.at()
    p.box(-0.160, -0.325, 0.160, 0.325, 0.038, 0.106, "dark")
    for y in (-BOGIE, BOGIE):
        bogie(p, level, y, (-0.115, 0.115), 0.050, 0.160 if level < 2 else 0.140, 0.095, sides=(12, 8, 5)[level])
        if level:
            continue
        for side in (-1, 1):  # yaw damper from the frame to the body
            way = 1 if y < 0 else -1
            x, c = side * 0.172, y - way * 0.015
            turned(p, (x, c, 0.064), 1, way, ((0.0085, -0.055, "tank"), (0.0085, 0, None)), 11, 6)
            rod(p, (x, c, 0.064), (x, c + way * 0.050, 0.064), 0.008, "chrome")
    if level == 0:
        fast_doors(p, wall)
        fast_skirt(p)


def build(side):
    """Passenger coach: side_green (older, with ventilators and trusses), side_blue (ribbed below the windows) or side_coach_fast."""
    def shape(sheet, level):
        p = docks.Part(sheet)
        if side == "side_coach_fast":
            fast(p, level)
        else:
            classic(p, level, side)
        return p
    return shape
