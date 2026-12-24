"""The model town_block_01, built by tools/3d/offices.py, which also paints its texture."""
from town_fittings import *

BAY, SHOPS, LIP = 0.095, 0.090, 0.013  # width of a window bay, height of the ground floor, overhang of the eaves
# Ends of the houses, anticlockwise round the block: street side, then court side. The gap is left by a bomb.
LEFT, FRONT, STEP, RIGHT, RUIN, GAP = -0.06, -0.02, 0.165, 0.05, 0.10, -0.08


def between(a, b, f):
    return tuple(u + (v - u) * f for u, v in zip(a, b))


class Block(City):
    def patch(self, points, strip, uvs):
        """A face without the corners that fall together."""
        keep = [i for i, p in enumerate(points) if math.dist(p, points[i - 1]) > 1e-4]
        self.face([points[i] for i in keep], [self.sheet.uv(strip, *uvs[i]) for i in keep])

    def rows(self, a, b, levels, strip, seed=0, width=BAY):
        """Wall with one row of windows between each two levels."""
        n = max(1, round(math.dist(a, b) / width))
        for k, (low, high) in enumerate(zip(levels, levels[1:])):
            self.quad([(*a, low), (*b, low), (*b, high), (*a, high)], strip, n / 6, (seed + k * 5) % 6 / 6)

    def house(self, outer, inner, eaves, ridge, floors, wall, base, yard, roof, steep=None, ends=(0, 0), seed=0):
        """Part of the ring. steep: strip of a mansard, roof then covers the top. ends: which party walls show."""
        L = self.level
        deep = math.dist(outer[0], inner[0])
        n = (floors, 2, 2)[L]
        levels = [SHOPS + (eaves - SHOPS) * k / n for k in range(n + 1)]
        if L == 2:
            levels = [-0.05, eaves * 0.5, eaves]
        for i, (a, b) in enumerate(zip(outer, outer[1:])):
            if L < 2:
                self.rows(a, b, [-0.012, SHOPS], base, seed + i * 2, 0.105)
            self.rows(a, b, levels, wall, seed + i * 3)
        for i, (a, b) in enumerate(zip(inner, inner[1:])):
            if math.dist(a, b) > 0.01:
                self.rows(b, a, [-0.012, *levels[1:]] if L == 0 else [-0.012, eaves * 0.5, eaves] if L == 1 else [-0.05, eaves], yard, seed + i + 1)
        # Roof, from the lip of the cornice over the ridge to the eaves of the court.
        shape = [(-LIP / deep if L < 2 else 0, eaves), (0.5, ridge), (1, eaves)]
        if steep and L < 2:
            shape[1:2] = [(0.14, eaves + 0.078), (0.5, ridge), (0.86, eaves + 0.078)]
        elif L == 0:  # two rows of texture on each slope, for finer slates
            shape = [shape[0], (0.25, (eaves + ridge) / 2 + 0.002), shape[1], (0.75, (eaves + ridge) / 2), shape[2]]
        for k, ((f, low), (g, high)) in enumerate(zip(shape, shape[1:])):
            strip = steep if steep and L < 2 and k in (0, 3) else roof
            if strip == "mansard" and L == 0 and k == 0:  # there the dormers are real
                strip = "slate"
            t = (1, 0) if high > low else (0, 1)
            if len(shape) == 5 and not steep:  # the pale ridge only at the top
                t = ((1, 0.1), (1, 0), (0, 1), (0.1, 1))[k]
            if steep and L < 2 and k in (1, 2):
                t = ((0.95, 0.05), (0.05, 0.95))[k - 1]
            for i in range(len(outer) - 1):
                a, b = outer[i], outer[i + 1]
                long = math.dist(a, b)
                scale = max(1, round(long / BAY)) / 6 / long if strip == "mansard" else 0.8
                points, uvs = [], []
                for j, h, z, v in ((i, f, low, t[0]), (i + 1, f, low, t[0]), (i + 1, g, high, t[1]), (i, g, high, t[1])):
                    x, y = between(outer[j], inner[j], h)
                    points.append((x, y, z))
                    uvs.append((((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / long * scale + seed * 0.17, v))
                self.patch(points, strip, uvs)
        if L < 2:  # cornice, and a string course over the shops
            lip = [between(o, q, shape[0][0]) for o, q in zip(outer, inner)]
            for a, b, c, d in zip(lip, lip[1:], outer, outer[1:]):
                self.quad([(*a, eaves - 0.018), (*b, eaves - 0.018), (*b, eaves), (*a, eaves)], "cornice", math.dist(a, b) * 0.6)
                if L == 0:
                    (e, g), z = beside(c, d, 0.007), SHOPS + 0.004
                    self.quad([(*e, z - 0.012), (*g, z - 0.012), (*d, z), (*c, z)], "concrete", 0.4)
        for end, sign in ((0, 1), (-1, -1)):
            if ends[end]:
                self.party(outer[end], inner[end], shape, sign, 0.014 if L == 0 else 0.0, eaves)

    def party(self, a, b, shape, sign, up, eaves):
        """End wall, at level 0 raised over the roof like a fire wall. sign 1: the house begins here."""
        top = [(max(f, 0) if up else f, z + up) for f, z in shape]
        deep = math.dist(a, b)
        ring = [(0, -0.012)] + top + [(1, -0.012)]
        ring = ring if sign < 0 else ring[::-1]
        # Seen from the neighbour the street is on the right where the house begins.
        ring = ring[::-1]
        self.face([(*between(a, b, f), z) for f, z in ring], [self.sheet.uv("concrete", f * deep * 0.6 + 0.1, 0.95 - 1.5 * max(z, 0)) for f, z in ring])
        if not up:
            return
        wide = 0.016 / deep * sign
        into = ((b[1] - a[1]) * -wide, (b[0] - a[0]) * wide)  # along the house, away from the neighbour
        self.face([(q[0] - into[0] / 4, q[1] - into[1] / 4, z) for q, z in ((between(a, b, f), z) for f, z in ring[::-1])],  # its back, where it stands above the roof
                  [self.sheet.uv("concrete", f * deep * 0.6 + 0.1, 0.95 - 1.5 * max(z, 0)) for f, z in ring[::-1]])
        for (f, low), (g, high) in zip(top, top[1:]):
            p, q = between(a, b, f), between(a, b, g)
            r, s = [(x + into[0], y + into[1]) for x, y in (p, q)]
            faces = ([(*r, low), (*s, high), (*q, high), (*p, low)], [(*s, high), (*r, low), (*r, low - up - 0.004), (*s, high - up - 0.004)])
            for face in faces:
                self.quad(face if sign < 0 else face[::-1], "concrete", 0.08, 0.3)
        # Closed end of the cornice.
        c = between(a, b, -LIP / deep)
        face = [(*c, eaves - 0.018), (*a, eaves - 0.018), (*a, eaves + up), (*c, eaves)]
        self.quad(face if sign > 0 else face[::-1], "concrete", 0.02)

    def bay(self, a, b, levels, strip, seed, deep=0.026, roof="lead"):
        """Bay window from the first floor up."""
        c, d = beside(a, b, deep)
        c, d = along(c, d, 0.16), along(c, d, 0.84)
        for k, (low, high) in enumerate(zip(levels, levels[1:])):
            for e, f, s, wide in ((a, c, 0.24, 0.03), (c, d, 0.0, 1 / 6), (d, b, 0.24, 0.03)):
                self.quad([(*e, low), (*f, low), (*f, high), (*e, high)], strip, wide, s if wide < 0.1 else (seed + 2 * k) % 3 / 3)
        z = levels[-1]
        self.face([(*a, z + 0.022), (*c, z), (*d, z), (*b, z + 0.022)], [self.sheet.uv(roof, s, t) for s, t in ((0, 0), (0.02, 1), (0.10, 1), (0.12, 0))])
        for tri, s in (([(*a, z), (*c, z), (*a, z + 0.022)], 0), ([(*d, z), (*b, z), (*b, z + 0.022)], 0.1)):
            self.face(tri, [self.sheet.uv(roof, s + u, t) for u, t in ((0, 1), (0.02, 1), (0, 0))])

    def stack(self, x, y, wide, deep, z0, z1, pots=2):
        """Chimney with pots in a row."""
        o = rect(x - wide / 2, y - deep / 2, x + wide / 2, y + deep / 2)
        self.walls(o, z0, z1, "brick", rows=BRICK)
        self.lid(o, z1, "concrete")
        for k in range(pots if self.level == 0 else 0):
            f = (k + 0.5) / pots - 0.5
            self.lathe(x + f * (wide if wide > deep else 0), y + f * (deep if deep >= wide else 0), [(0.009, z1), (0.006, z1 + 0.020)], 3, "tile", 0.1)

    def windows(self, a, b, eaves, count, mansard, wide=0.046):
        """Dormers spread over the roof above the wall a-b."""
        rise, inset, deep = (0.012, 0.002, 0.034) if mansard else (0.026, 0.020, 0.062)
        c, d = beside(a, b, -inset)
        half = wide / 2 / math.dist(a, b)
        for k in range(count):
            f = (k + 0.5) / count
            self.dormer(along(c, d, f - half), along(c, d, f + half), eaves + rise, eaves + rise + 0.045, deep)


def ruin(p):
    """Gap of a bombed house: stump of its front, rubble, wallpaper on the walls next door, raking shores."""
    y, thick, z = 0.418, 0.016, SHOPS
    tops = [(GAP, 0.150), (GAP + 0.030, 0.118), (GAP + 0.060, 0.060), (0.055, 0.050), (RUIN, 0.135)]
    if p.level:
        tops = [tops[0], tops[2], tops[4]]
    for (a, low), (b, high) in zip(tops, tops[1:]):
        u, v = ((RUIN - x) / 0.105 / 6 for x in (a, b))
        uv = p.sheet.uv
        p.face([(b, y, -0.012), (a, y, -0.012), (a, y, low), (b, y, high)], [uv("arcade", v, 1), uv("arcade", u, 1), uv("arcade", u, max(1 - low / z, 0)), uv("arcade", v, max(1 - high / z, 0))])
        p.quad([(a, y - thick, 0), (b, y - thick, 0), (b, y - thick, high), (a, y - thick, low)], "brick", 0.08, 0, BRICK)
        p.quad([(a, y - thick, low), (b, y - thick, high), (b, y, high), (a, y, low)], "tile", 0.08)
    heap = [(0.085, 0.215), (0.090, 0.385), (0.020, 0.395), (-0.065, 0.360), (-0.050, 0.240), (0.010, 0.195)]
    peak = (0.045, 0.300, 0.062)
    for i, a in enumerate(heap):
        b = heap[(i + 1) % len(heap)]
        p.face([(*a, 0.004), (*b, 0.004), peak], [p.sheet.uv("tile" if i % 2 else "roof", s, t) for s, t in ((0.03, 0.9), (0.10, 0.9), (0.07, 0.2))])
    if p.level:
        return
    # What is left of the rooms: plaster and paper, floor by floor.
    for strip, low, a, b, rows in (("copper", 0.178, 0.30, 0.41, (0.2, 0.8)), ("brick", 0.178, 0.20, 0.29, BRICK), ("roof", 0.256, 0.30, 0.41, (0.1, 0.9)), ("copper", 0.334, 0.20, 0.29, (0.2, 0.8))):
        x = RUIN - 0.004
        p.quad([(x, b, low), (x, a, low), (x, a, low + 0.066), (x, b, low + 0.066)], strip, 0.05, 0.03 + low / 6, rows)
    for y, foot, high in ((0.225, 0.030, 0.25), (0.355, 0.045, 0.30)):  # shores against the wall on the left
        p.beam((foot, y, 0.0), (GAP + 0.006, y, high), 0.012, "bronze", 0.05)
    p.beam((GAP + 0.006, 0.20, 0.25), (GAP + 0.006, 0.385, 0.30), 0.012, "bronze", 0.1)


def turret(p, x, y, r, foot, eaves, cut):
    """Round bay on the cut corner, with a cap of its own."""
    L = p.level
    sides, top = (8, 6, 4)[L], eaves + 0.052
    turn = math.pi / 4 + (math.pi / sides if L < 2 else 0)
    buried = lambda u, v: u + v > cut
    floors = [(r, foot + (eaves - foot) * k / (4, 2, 1)[L]) for k in range((4, 2, 1)[L] + 1)]
    if L == 0:
        p.lathe(x, y, [(r * 0.35, foot - 0.035), (r, foot)], sides, "concrete", 0.3, turn=turn, hide=buried)
    p.lathe(x, y, floors, sides, "stone", sides / 12, 0, turn=turn, hide=buried)
    p.lathe(x, y, [(r, eaves), (r, top)], sides, "stone", sides / 12, 1 / 3, turn=turn)
    if L == 0:
        p.lathe(x, y, [(r + 0.010, top - 0.008), (r + 0.010, top)], sides, "cornice", 0.4, turn=turn)
    cap = [(r + 0.010, top), (r * 0.72, top + 0.050), (r * 0.22, top + 0.078), (0, top + 0.135)]
    p.lathe(x, y, cap if L == 0 else [cap[0], cap[1], (0, top + 0.12)] if L == 1 else [cap[0], (0, top + 0.12)], sides, "copper", 0.5, turn=turn, rows=(0, 1))


def build(sheet, level):
    """Old town block, stone houses of about 1890 around a court. Fills one cell of the city grid."""
    p, L = Block(sheet, level), level
    o, i, c = 0.435, 0.160, 0.110
    corner = [(-o, -o + c), (-o + c, -o)] if L < 2 else [(-o, -o)]
    a = [(-o, LEFT), *corner, (FRONT, -o)]
    b = [(FRONT, -0.425), (STEP, -0.425)]
    c_ = [(STEP, -0.418), (0.418, -0.418), (0.418, RIGHT)]
    d = [(o, RIGHT), (o, o), (RUIN, o)]
    e = [(GAP, 0.430), (-0.430, 0.430), (-0.430, LEFT)]
    p.house(a, [(-i, LEFT), *[(-i, -i)] * len(corner), (FRONT, -i)], 0.410, 0.515, 4, "stone", "shop", "brick", "slate", "mansard", (1, 1))
    p.house(b, [(FRONT, -0.170), (STEP, -0.170)], 0.386, 0.500, 4, "brick", "shop", "brick", "tile", None, (0, 1), 3)
    p.house(c_, [(STEP, -0.172), (0.172, -0.172), (0.172, RIGHT)], 0.330, 0.445, 3, "stone", "arcade", "stone", "slate", None, (0, 0), 2)
    p.house(d, [(i, RIGHT), (i, i), (RUIN, i)], 0.402, 0.520, 4, "brick", "arcade", "brick", "lead", "mansard", (1, 1), 1)
    p.house(e, [(GAP, 0.170), (-0.170, 0.170), (-0.170, LEFT)], 0.370, 0.490, 4, "stone", "shop", "brick", "tile", None, (1, 0), 4)
    mid = -o + c / 2
    turret(p, mid, mid, 0.068, 0.095, 0.410, -2 * o + c + 0.012)
    if L == 2:
        p.quad([(-0.18, -0.18, 0.004), (0.18, -0.18, 0.004), (0.18, 0.24, 0.004), (-0.18, 0.24, 0.004)], "paving", 0.3)
        return [p.finish("town_block2")]
    # Pavement and court in one layer, trees on a plot of grass.
    ys = p.cuts(-0.46, 0.46)
    for k, (s, n) in enumerate(zip(ys, ys[1:])):
        p.quad([(-0.46, s, 0.010), (0.46, s, 0.010), (0.46, n, 0.010), (-0.46, n, 0.010)], "paving", 0.6, k * 0.375)
    p.walls(rect(-0.46, -0.46, 0.46, 0.46), -0.12, 0.010, "concrete")
    p.quad([(-0.125, -0.115, 0.020), (0.060, -0.115, 0.020), (0.060, 0.070, 0.020), (-0.125, 0.070, 0.020)], "grass", 0.12, 0, (0.04, 0.46))
    p.tree(-0.065, 0.005, 0.066, 0.020)
    p.tree(0.015, -0.070, 0.056, 0.020)
    ruin(p)
    stacks = [(FRONT, -0.350, 0.028, 0.075, 0.45, 0.580), (STEP, -0.300, 0.028, 0.080, 0.39, 0.570), (0.300, RIGHT, 0.085, 0.028, 0.39, 0.600),
              (RUIN + 0.015, 0.300, 0.028, 0.080, 0.46, 0.600), (-0.300, LEFT, 0.085, 0.028, 0.43, 0.590), (GAP - 0.015, 0.300, 0.028, 0.075, 0.44, 0.570),
              (-0.300, 0.290, 0.050, 0.034, 0.44, 0.555, 0)]
    for s in stacks if L == 0 else stacks[:6]:
        p.stack(*s)
    fl = lambda eaves, n, k: SHOPS + (eaves - SHOPS) * k / n
    # Bay windows, and the gable of the narrow house.
    p.bay((0.025, -0.425), (0.120, -0.425), [fl(0.386, 4, k) for k in ((0, 1, 2, 3) if L == 0 else (0, 3))], "stone", 0)
    p.bay((0.418, -0.225), (0.418, -0.130), [fl(0.330, 3, k) for k in ((0, 1, 2) if L == 0 else (0, 2))], "stone", 1)
    p.bay((-0.430, 0.235), (-0.430, 0.140), [fl(0.370, 4, k) for k in ((0, 1, 2, 3) if L == 0 else (0, 3))], "stone", 2)
    x, y, z = (FRONT + STEP) / 2, -0.4255 - LIP, 0.386
    gable = [(x - 0.060, y, z - 0.018), (x + 0.060, y, z - 0.018), (x + 0.060, y, z + 0.045), (x + 0.020, y, z + 0.098), (x - 0.020, y, z + 0.098), (x - 0.060, y, z + 0.045)]
    p.face(gable, [p.sheet.uv("plain", (q[0] - x) * 1.35, 0.75 - (q[2] - z) * 7) for q in gable])
    if L == 0:
        p.picture((x - 0.028, y), (x + 0.028, y), z + 0.002, z + 0.062, "mansard", 12.8, 2.70)
    back = [(q[0], -0.425 + (q[2] - z) * 1.12 + 0.03, q[2]) for q in gable]
    for k in range(1, 5):
        p.quad([gable[k], back[k], back[k + 1], gable[k + 1]], "tile" if k in (2, 4) else "concrete", 0.08)
    if L:
        return [p.finish("town_block1")]
    p.quad([back[5], gable[5], gable[0], back[0]], "concrete", 0.05)
    # Dormers: the mansards on the front and the right, then the tiled and slated roofs.
    for s, t, eaves, count, steep in ((a[2], a[3], 0.410, 3, 1), (a[0], a[1], 0.410, 2, 1), (d[0], (o, 0.40), 0.402, 3, 1), ((0.40, o), d[2], 0.402, 3, 1),
                                      ((0.418, -0.34), c_[2], 0.330, 2, 0), ((0.19, -0.418), (0.36, -0.418), 0.330, 1, 0), ((-0.43, 0.34), e[2], 0.370, 2, 0), (e[0], (-0.36, 0.43), 0.370, 2, 0)):
        p.windows(s, t, eaves, count, steep)
    for s, t, eaves, n, floors in ((a[2], a[3], 0.410, 4, (1, 3)), (d[0], d[1], 0.402, 4, (1,)), (d[1], d[2], 0.402, 4, (3,))):
        long = math.dist(s, t)
        for k in floors:
            for f in (0.5,) if n * k == 12 else (0.25, 0.75):
                p.balcony(along(s, t, f - 0.045 / long), along(s, t, f + 0.045 / long), fl(eaves, n, k) + 0.004, 0.018)
    # Awnings over the shops that have them painted.
    for s, t, seed in ((a[2], a[3], 4), (a[0], a[1], 0), (b[0], b[1], 3), (e[1], e[2], 6)):
        n = max(1, round(math.dist(s, t) / 0.105))
        for k in range(n):
            if (seed + k) % 3 == 0:
                p.awning(along(s, t, (k + 0.04) / n), along(s, t, (k + 0.96) / n), SHOPS * 0.86, SHOPS * 0.60, 0.022, (seed + k) % 6)
    obj = p.finish("town_block0")
    # Crowns are round, whatever the angle between their faces.
    top, pixels = sheet.strips["leaves"]
    low, high = 1 - (top + pixels) / sheet.size, 1 - top / sheet.size
    uv, soft = obj.data.uv_layers[0].data, set()
    for f in obj.data.polygons:
        if all(low < uv[k].uv[1] < high for k in f.loop_indices):
            soft.update(f.edge_keys)
    for edge in obj.data.edges:
        if edge.key in soft:
            edge.use_edge_sharp = False
    return [obj]
