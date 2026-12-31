"""Facades with relief, roofs, trees, traffic and street furniture shared by the city models in models/."""
from offices import *

BRICK = (0.0, 0.10)  # rows of the brick strip without windows


def beside(a, b, d):
    """The line a-b (a on the left, seen from outside) moved outwards by d."""
    k = d / math.dist(a, b)
    dx, dy = (b[1] - a[1]) * k, (a[0] - b[0]) * k
    return (a[0] + dx, a[1] + dy), (b[0] + dx, b[1] + dy)


def along(a, b, f):
    return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f


class City(Town):
    """Town with relief: ledges, awnings, sloping roofs, round bodies and what stands on roofs and pavements."""

    def storeys(self, outline, z0, z1, strip, n=1, seed=0, skip=()):
        """walls() with every storey drawn; at level 2 fewer, and the lowest reaches the ground. skip: hidden sides."""
        density, bays = SCALE[strip]
        if self.level == 2:
            n, z0 = math.ceil(n / (2 if n < 6 else 3)), z0 if z0 > 0.12 else -0.12
        for i, a in enumerate(outline):
            b = outline[(i + 1) % len(outline)]
            repeat = max(1, round(math.dist(a, b) * density * bays)) / bays
            for k in range(n if i not in skip else 0):
                low, high = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
                self.quad([(*a, low), (*b, low), (*b, high), (*a, high)], strip, repeat, (k * 5 + i * 3 + seed) % bays / bays)

    def base(self, outline, high, strip="shop", seed=0, skip=(), awnings=True):
        """Ground floor. The painted awnings of the shop strip get real ones in front."""
        if self.level == 2:
            return
        if self.level == 0:
            self.walls(outline, -0.12, 0.0, "plain")
        self.storeys(outline, 0.0 if self.level == 0 else -0.12, high, strip, 1, seed, skip)
        if strip != "shop" or self.level or not awnings:
            return
        for i, a in enumerate(outline):
            b = outline[(i + 1) % len(outline)]
            n = max(1, round(math.dist(a, b) * 7.2))
            for j in range(n if i not in skip else 0):
                bay = (i * 3 + seed + j) % 6
                if bay % 3 == 0:
                    self.awning(along(a, b, (j + 0.03) / n), along(a, b, (j + 0.97) / n), high * 0.88, high * 0.62, 0.036, bay)

    def awning(self, a, b, top, low, deep, bay):
        c, d = beside(a, b, deep)
        s, wide = bay / 6 + 0.004, 0.16
        self.quad([(*c, low), (*d, low), (*b, top), (*a, top)], "shop", wide, s, (0.18, 0.36))
        self.quad([(*c, low - 0.010), (*d, low - 0.010), (*d, low), (*c, low)], "shop", wide, s, (0.20, 0.30))
        for tri in ([(*a, low), (*c, low), (*a, top)], [(*d, low), (*b, low), (*b, top)]):
            self.face(tri, [self.sheet.uv("shop", s + x, t) for x, t in ((0.001, 0.34), (0.010, 0.34), (0.001, 0.2))])

    def band(self, outline, z0, z1, d, strip="concrete", under=False, upto=0, skip=()):
        """Ledge around a building, down to level of detail upto."""
        if self.level > upto:
            return
        outer = grow(outline, d)
        for i in range(len(outer)):
            j = (i + 1) % len(outer)
            if i in skip:
                continue
            a, b, c, e = outer[i], outer[j], outline[j], outline[i]
            long = math.dist(a, b)
            self.quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], strip, long * (0.5 if strip == "cornice" else 1))
            self.quad([(*a, z1), (*b, z1), (*c, z1), (*e, z1)], "concrete" if strip == "cornice" else strip, long)
            if under and self.level == 0:
                self.quad([(*b, z0), (*a, z0), (*e, z0), (*c, z0)], "concrete", long)

    def slope(self, outline, inset, z0, z1, strip, bays=0):
        """Sloping roof around a block; returns the outline of what is left to cover."""
        inner = grow(outline, -inset)
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            long = math.dist(outline[i], outline[j])
            repeat = max(1, round(long * bays)) / 6 if bays else long * 0.4
            cut = inset / long * repeat
            uv = self.sheet.uv
            self.face([(*outline[i], z0), (*outline[j], z0), (*inner[j], z1), (*inner[i], z1)],
                      [uv(strip, 0, 1), uv(strip, repeat, 1), uv(strip, repeat - cut, 0), uv(strip, cut, 0)])
        return inner

    def lathe(self, x, y, profile, sides, strip, repeat=1.0, offset=0.0, rows=None, turn=0.0, hide=None):
        """Round body through (radius, height) pairs, bottom to top. rows are spread over the whole of it;
        without them every part shows the full strip. hide(x, y) tells which sides are buried."""
        ends = [0.0]
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            ends.append(ends[-1] + math.hypot(r1 - r0, z1 - z0))
        for i, ((r0, z0), (r1, z1)) in enumerate(zip(profile, profile[1:])):
            t0, t1 = (1.0, 0.0) if rows is None else (rows[1] + (rows[0] - rows[1]) * e / ends[-1] for e in ends[i:i + 2])
            for k in range(sides):
                mid = turn + 2 * math.pi * (k + 0.5) / sides
                if hide and hide(x + max(r0, r1) * math.cos(mid), y + max(r0, r1) * math.sin(mid)):
                    continue
                corners = [(r0, z0, k, t0), (r0, z0, k + 1, t0), (r1, z1, k + 1, t1), (r1, z1, k, t1)]
                if not r0:
                    del corners[1]
                elif not r1:
                    del corners[3]
                self.face([(x + r * math.cos(turn + 2 * math.pi * n / sides), y + r * math.sin(turn + 2 * math.pi * n / sides), z) for r, z, n, t in corners],
                          [self.sheet.uv(strip, offset + n * repeat / sides, t) for r, z, n, t in corners])

    def disc(self, x, y, z, r, k, sides=12):
        """Level round picture."""
        turns = [2 * math.pi * i / sides for i in range(sides)]
        self.face([(x + r * math.cos(a), y + r * math.sin(a), z) for a in turns],
                  [self.sheet.uv("discs", (k + 0.5) / 16 + 0.028 * math.cos(a), 0.5 - 0.45 * math.sin(a)) for a in turns])

    def picture(self, a, b, z0, z1, strip, n, k, d=0.004):
        a, b = beside(a, b, d)
        self.quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], strip, 1 / n, k / n)

    def crate(self, x0, y0, x1, y1, z0, z1, strip="plant", n=16, side=4, top=0, rows=(0.0, 1.0), lid=None):
        """Box with one picture of a strip on each side and another on top."""
        o = rect(x0, y0, x1, y1)
        for i in range(4):
            a, b = o[i], o[(i + 1) % 4]
            self.quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], strip, 1 / n, side / n, rows)
        self.quad([(*p, z1) for p in o], lid or strip, 1 / n, top / n, rows if not lid else (0.0, 1.0))

    def chimney(self, x, y, z0, z1, wide=0.044, deep=0.026):
        if self.level:
            return
        o = rect(x - wide / 2, y - deep / 2, x + wide / 2, y + deep / 2)
        self.walls(o, z0, z1, "brick", rows=BRICK)
        self.lid(o, z1, "concrete")
        self.lathe(x, y, [(0.012, z1), (0.008, z1 + 0.020)], 3, "tile", 0.1)

    def dormer(self, a, b, z0, z1, deep):
        """Window with a lead roof standing in a slope; a-b is its front, deep how far it runs back."""
        c, d = beside(a, b, -deep)
        self.quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], "mansard", 0.078, 1 / 6 + 0.044, (0.30, 0.90))
        for tri in ([(*c, z1), (*a, z0), (*a, z1)], [(*b, z0), (*d, z1), (*b, z1)]):
            self.face(tri, [self.sheet.uv("lead", s, t) for s, t in ((0.0, 0.1), (0.05, 0.9), (0.05, 0.1))])
        (a, b), end, high = beside(a, b, 0.006), along(c, d, 0.5), z1 + 0.016
        mid = along(a, b, 0.5)
        self.quad([(*a, z1), (*mid, high), (*end, high), (*c, z1)], "lead", 0.06)
        self.quad([(*mid, high), (*b, z1), (*d, z1), (*end, high)], "lead", 0.06)
        self.face([(*a, z1), (*b, z1), (*mid, high)], [self.sheet.uv("concrete", s, t) for s, t in ((0, 1), (0.05, 1), (0.025, 0))])

    def balcony(self, a, b, z, deep=0.020, high=0.026, strip="stone", s=0.185, wide=0.13, rows=(0.64, 0.88)):
        """Slab with a railing, taken from the balconies painted on the stone strip."""
        c, d = beside(a, b, deep)
        self.quad([(*b, z), (*a, z), (*c, z), (*d, z)], "concrete", 0.05)
        inside = beside(a, b, deep - 0.003)[::-1]  # opposite faces may not share corners: their normals would cancel out
        for e, f, part, low in ((c, d, 1.0, z - 0.005), (a, c, 0.25, z - 0.005), (d, b, 0.25, z - 0.005), (*inside, 1.0, z)):
            self.quad([(*e, low), (*f, low), (*f, z + high), (*e, z + high)], strip, wide * part, s, rows)

    def tree(self, x, y, size=0.05, ground=0.012):
        """Trunk and two leaning clumps of leaves."""
        L, turn = self.level, (x * 7 + y * 13) % 6
        if L == 2:
            return
        if L == 1:
            z = ground + size * 0.5
            return self.lathe(x, y, [(size * 0.9, z), (size * 0.8, z + size), (0, z + size * 1.5)], 3, "leaves", 0.08, rows=(0, 1), turn=turn)
        self.lathe(x, y, [(0.007, ground - 0.008), (0.005, ground + size)], 3, "roof", 0.02)
        for k, (away, low, r, tall) in enumerate(((0.22, 0.55, 0.86, 1.25), (0.42, 1.05, 0.62, 1.0))):
            a, z = turn + k * 2.9, ground + size * low
            r, tall = r * size, tall * size
            self.lathe(x + away * size * math.cos(a), y + away * size * math.sin(a),
                       [(r * 0.92, z + tall * 0.12), (r * 0.80, z + tall * 0.66), (0, z + tall)], 5, "leaves", 0.10, rows=(0, 1), turn=a)

    def ride(self, x, y, wide, parts, turn=False):
        """Vehicle along x, or y with turn. parts: ends below, ends above,
        narrowing, z0, z1, side and top as (strip, repeat, offset, rows)."""
        for x0, x1, x2, x3, slim, z0, z1, side, top in parts:
            w0, w1 = wide / 2, wide / 2 - slim
            low, high = [(x0, -w0), (x1, -w0), (x1, w0), (x0, w0)], [(x2, -w1), (x3, -w1), (x3, w1), (x2, w1)]
            low, high = ([(x - v, y + u) if turn else (x + u, y + v) for u, v in ring] for ring in (low, high))
            for i in range(4):
                j = (i + 1) % 4
                strip, repeat, offset, rows = side
                self.quad([(*low[i], z0), (*low[j], z0), (*high[j], z1), (*high[i], z1)], strip, repeat if i % 2 == 0 else repeat * 0.25, offset, rows)
            self.quad([(*p, z1) for p in high], top[0], top[1], top[2], top[3])

    def bus(self, x, y, k, long=0.20, wide=0.050, high=0.074):
        """Bus (k 0 to 3) or tram (4 to 7)."""
        if self.level < 2:
            h = long / 2
            self.ride(x, y, wide, [(-h, h, -h, h, 0.003, 0.014, high, ("traffic", 1 / 8, k / 8, (0.5, 1.0)), ("traffic", 1 / 8, k / 8, (0.0, 0.48)))])

    def car(self, x, y, k, turn=False, way=1):
        if self.level == 0:
            s = k / 8 + 0.035
            body, deck = ("traffic", 0.055, s, (0.84, 1.0)), ("traffic", 0.015, s, (0.12, 0.42))
            a, b, c, d = sorted(way * v for v in (-0.030, 0.018, -0.021, 0.006))[0::3] + sorted(way * v for v in (-0.021, 0.006))
            self.ride(x, y, 0.036, [(-0.042, 0.042, -0.040, 0.040, 0.002, 0.016, 0.034, body, deck),
                                    (a, b, c, d, 0.005, 0.034, 0.048, ("glass", 0.08, 0.17, (0.2, 0.7)), deck)], turn)

    def lamp(self, x, y, high=0.115):
        if self.level == 0:
            self.lathe(x, y, [(0.0045, 0.010), (0.003, high)], 3, "metal", 0.02)
            self.lathe(x, y, [(0.004, high), (0.010, high + 0.009), (0, high + 0.020)], 4, "neon", 0.1, 7 / 8 + 0.01, (0.3, 0.7))

    def bench(self, x, y, turn=False):
        if self.level == 0:
            w, d = (0.008, 0.028) if turn else (0.028, 0.008)
            self.crate(x - w, y - d, x + w, y + d, 0.010, 0.026, "scaffold", 16, 1, 1, (0.86, 1.0))
