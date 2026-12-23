"""City centres, a bank, a ministry and a campus for the middle of city hubs.

    blender --background --factory-startup --python tools/3d/offices.py -- [OUT_DIR]

Original models and textures. The buildings are generic designs in the manner of the postwar
decades: curtain-wall slabs, streamlined shops, stripped-classical ministries.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np

from mathutils import Matrix

import kit

TEXTURE = "cwp_offices_01"

# Strip: (repeats per unit of length, bays in one repeat). Walls are cut at whole bays.
SCALE = {"curtain": (1.15, 8), "glass": (1.0, 12), "stone": (1.35, 6), "brick": (1.25, 6), "ribbon": (1.0, 4),
         "shop": (1.2, 6), "plain": (1.0, 8)}


def paint():
    sheet = kit.Sheet(512, seed=46)
    rng = sheet.rng
    limestone, joint = (142, 132, 112), (104, 96, 80)

    # Curtain wall: green-blue spandrels under clear glass, between aluminium mullions.
    s = sheet.strip("curtain", 56, (56, 88, 90), rough=80, spec=125)
    for k in range(8):
        x = k / 8
        tone = rng.uniform(0.75, 1.35)
        lit = 165 if rng.random() < 0.5 else 0
        s.rect(x, 0.08, x + 0.125, 0.64, np.array((40, 56, 64)) * tone, 40, 135, 0, lit, -1)
        s.shade(x, 0.08, x + 0.125, 0.2, 0.75)
        s.rect(x + 0.0605, 0.08, x + 0.0645, 0.64, (92, 100, 100), 110, 120, 40, 0, 0)
    for k in range(8):
        s.rect(k / 8, 0, k / 8 + 0.010, 1, (146, 150, 146), 110, 125, 60, 0, 2)
    s.rect(0, 0, 1, 0.08, (128, 134, 132), 110, 125, 60, 0, 1)

    # Dark glass with thin bronze lines.
    s = sheet.strip("glass", 44, (30, 38, 46), rough=45, spec=135)
    for k in range(12):
        x = k / 12
        tone = rng.uniform(0.8, 1.5)
        lit = 165 if rng.random() < 0.45 else 0
        s.rect(x, 0.12, x + 1 / 12, 0.78, np.array((38, 52, 66)) * tone, 38, 138, 0, lit, -1)
        s.rect(x, 0, x + 0.006, 1, (112, 98, 76), 110, 125, 80, 0, 2)
    s.rect(0, 0, 1, 0.10, (104, 92, 72), 110, 125, 80, 0, 1)

    # Limestone offices: paired sashes with a sill and piers between them.
    s = sheet.strip("stone", 56, limestone)
    for k in range(6):
        x = k / 6
        s.window(x + 0.038, 0.18, x + 0.129, 0.80, frame=(112, 104, 90), panes=2, lit=0.5, glass=(34, 40, 46))
        s.rect(x + 0.030, 0.80, x + 0.137, 0.87, (164, 154, 132), height=2)
        s.shade(x, 0, x + 0.006, 1, 0.8)
    s.rect(0, 0, 1, 0.05, joint, height=-1)

    s = sheet.strip("brick", 48, (112, 72, 56), grain=0.07)
    for k in range(6):
        x = k / 6
        s.window(x + 0.030, 0.22, x + 0.137, 0.80, frame=(156, 150, 134), panes=3, lit=0.5)
        s.rect(x + 0.024, 0.14, x + 0.143, 0.22, (146, 136, 116), height=1)
    s.rect(0, 0.93, 1, 1, (140, 130, 112), height=1)

    # Concrete bands and continuous windows.
    s = sheet.strip("ribbon", 44, (138, 134, 124))
    for k in range(4):
        s.window(k / 4 + 0.004, 0.14, k / 4 + 0.246, 0.62, frame=(84, 86, 84), panes=4, lit=0.5, edge=0.008)
        s.shade(k / 4, 0.62, k / 4 + 0.004, 1, 0.7)
    s.shade(0, 0.62, 1, 0.70, 0.75)

    # Shop fronts and lobbies.
    s = sheet.strip("shop", 36, (70, 66, 60))
    for k in range(6):
        x = k / 6
        warm = (92, 82, 62) if k % 2 else (54, 62, 66)
        s.rect(x + 0.010, 0.26, x + 0.157, 0.92, warm, 50, 130, 0, 150 if k in (0, 1, 3, 4) else 40, -2)
        if k in (1, 4):
            s.rect(x + 0.060, 0.36, x + 0.108, 1, (44, 38, 32), 90, 120, 0, 60, -2)
    s.rect(0, 0, 1, 0.18, (150, 142, 124), height=2)
    s.shade(0, 0.18, 1, 0.30, 0.6)

    # Ashlar, two courses.
    s = sheet.strip("plain", 36, (138, 129, 111), grain=0.04)
    for row in range(2):
        for k in range(8):
            x = (k + 0.5 * row) / 8
            s.shade(x, row / 2, x + 0.125, row / 2 + 0.5, rng.uniform(0.93, 1.06))
            s.rect(x, row / 2, x + 0.004, row / 2 + 0.5, joint, height=-1)
        s.rect(0, row / 2, 1, row / 2 + 0.05, joint, height=-1)

    sheet.strip("concrete", 20, (150, 145, 132))

    s = sheet.strip("roof", 36, (74, 73, 72), rough=215, grain=0.07)
    for k in range(6):
        s.shade(k / 6, 0, k / 6 + 0.005, 1, 0.8)

    s = sheet.strip("paving", 36, (124, 118, 106), rough=200, grain=0.04)
    for row in range(3):
        for k in range(24):
            s.shade(k / 24, row / 3, (k + 1) / 24, (row + 1) / 3, rng.uniform(0.88, 1.08))
            s.shade(k / 24, row / 3, k / 24 + 0.003, (row + 1) / 3, 0.75)
        s.shade(0, row / 3, 1, row / 3 + 0.04, 0.75)

    # Lawn above, tree crowns below.
    s = sheet.strip("grass", 28, (82, 96, 50), rough=220, spec=60, grain=0.09)
    s.rect(0, 0.5, 1, 1, (54, 70, 36))
    s.colour *= (1 + rng.normal(0, 0.10, s.colour.shape[:2]))[..., None]

    s = sheet.strip("copper", 20, (80, 112, 97), rough=150, spec=110, metal=20)
    for k in range(24):
        s.shade(k / 24, 0, k / 24 + 0.008, 1, 0.76)

    s = sheet.strip("metal", 16, (128, 130, 128), rough=115, spec=125, metal=60)
    s.shade(0, 0.8, 1, 1, 0.85)
    sheet.strip("water", 12, (48, 84, 92), rough=25, spec=140, grain=0.06)
    s = sheet.strip("sign", 16, (150, 62, 40), rough=120)
    s.rect(0, 0.25, 1, 0.75, (176, 150, 98), 100, 105, 0, 230)
    s = sheet.strip("mast", 8, (166, 158, 144), rough=150)
    s.rect(0, 0, 1, 0.5, (132, 52, 38))
    return sheet


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def grow(points, d):
    """Move the sides of an anticlockwise outline outwards by d."""
    out = []
    for i, p in enumerate(points):
        a, b = points[i - 1], points[(i + 1) % len(points)]
        normals = []
        for q, r in ((a, p), (p, b)):
            length = math.dist(q, r)
            normals.append(((r[1] - q[1]) / length, (q[0] - r[0]) / length))
        (ax, ay), (bx, by) = normals
        k = d / (1 + ax * bx + ay * by)
        out.append((p[0] + (ax + bx) * k, p[1] + (ay + by) * k))
    return out


class Town(kit.Part):
    """A Part that knows its level of detail and builds whole blocks."""

    def __init__(self, sheet, level):
        super().__init__(sheet)
        self.level = level

    def walls(self, outline, z0, z1, strip, storeys=1, seed=0, rows=(0.0, 1.0), skip=None):
        """Every storey is shifted by a few bays, so lit windows do not line up. skip: a hidden side."""
        density, bays = SCALE.get(strip, (1.0, 1000))
        if self.level == 2:
            storeys = math.ceil(storeys / (6 if storeys < 12 else 12))
        elif self.level == 1 and storeys > 2:
            storeys = math.ceil(storeys / (2 if storeys < 12 else 3))
        step = (z1 - z0) / storeys
        for i, a in enumerate(outline):
            b = outline[(i + 1) % len(outline)]
            if i == skip:
                continue
            repeat = max(1, round(math.dist(a, b) * density * bays)) / bays
            for k in range(storeys):
                low, high = z0 + k * step, z0 + (k + 1) * step
                shift = ((k * 5 + i * 3 + seed) % bays) / bays
                self.quad([(*a, low), (*b, low), (*b, high), (*a, high)], strip, repeat, shift, rows)

    def lid(self, outline, z, strip, up=True):
        """Level face over any outline without inward corners."""
        ys = [p[1] for p in outline]
        low, deep = min(ys), max(ys) - min(ys)
        order = outline if up else outline[::-1]
        self.face([(*p, z) for p in order], [self.sheet.uv(strip, p[0] * 0.6, 0.05 + 0.9 * (p[1] - low) / deep) for p in order])

    def ring(self, outer, inner, z, strip, up=True):
        for i in range(len(outer)):
            j = (i + 1) % len(outer)
            quad = [(*outer[i], z), (*outer[j], z), (*inner[j], z), (*inner[i], z)]
            self.quad(quad if up else [quad[1], quad[0], quad[3], quad[2]], strip, 0.3)

    def top(self, outline, z, lip=0.010, high=0.030, edge="concrete", roof="roof"):
        """Parapet with a roof sunk behind it."""
        if self.level == 2:
            return self.lid(outline, z, roof)
        outer, inner = grow(outline, lip), grow(outline, -0.011)
        self.walls(outer, z, z + high, edge)
        self.ring(outer, inner, z + high, edge)
        floor = z + high
        if self.level == 0:
            floor -= 0.022
            self.ring(outer, outline, z, edge, up=False)
            for i in range(len(inner)):
                a, b = inner[(i + 1) % len(inner)], inner[i]
                self.quad([(*a, floor), (*b, floor), (*b, z + high), (*a, z + high)], edge, 0.3)
        self.lid(inner, floor, roof)

    def box(self, x0, y0, x1, y1, z0, z1, strip, top=None, storeys=1, bottom=False, seed=0):
        outline = rect(x0, y0, x1, y1)
        self.walls(outline, z0, z1, strip, storeys, seed)
        if top:
            self.lid(outline, z1, top)
        if bottom:
            self.lid(outline, z0, strip, up=False)

    @staticmethod
    def cuts(a, b, step=0.25):
        """a, b and the grid lines between them: where kit.split_ground cuts low faces."""
        first, last = math.floor(a / step + 0.05) + 1, math.ceil(b / step - 0.05) - 1
        return [a] + [k * step for k in range(first, last + 1)] + [b]

    def slab(self, x0, y0, x1, y1, z, strip, step=0.125, rows=(0.0, 1.0), edge="concrete"):
        """Ground surface with a skirt, cut so that both follow the terrain together."""
        xs, ys = self.cuts(x0, x1), self.cuts(y0, y1, 0.25 if self.level else step)
        for j, (c, d) in enumerate(zip(ys, ys[1:])):
            for a, b in zip(xs, xs[1:]):
                self.quad([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], strip, (b - a) * 0.6, a * 0.6 + j * 0.375, rows)
        if self.level:
            return self.walls(rect(x0, y0, x1, y1), -0.12, z, edge)
        ys = self.cuts(y0, y1)
        for line in ([(x, y0) for x in xs], [(x1, y) for y in ys], [(x, y1) for x in xs[::-1]], [(x0, y) for y in ys[::-1]]):
            for a, b in zip(line, line[1:]):
                self.wall(a, b, -0.12, z, edge, 0.25)
    def lawn(self, x0, y0, x1, y1, z=0.03):
        self.slab(x0, y0, x1, y1, z, "grass", rows=(0.04, 0.46))

    def block(self, outline, storeys, height, strip, base="shop", low=0.105, seed=0, roof="roof", edge="concrete", lip=0.012):
        """Ground floor, upper floors and roof. Returns the height of the walls."""
        if self.level == 2 and storeys > 1:
            top = low + storeys * height
            self.walls(outline, -0.12, top, strip, storeys, seed)
            self.top(outline, top, roof=roof)
            return top
        if self.level == 0:
            self.walls(outline, -0.12, 0.0, "plain")
        self.walls(outline, 0.0 if self.level == 0 else -0.12, low, base, seed=seed)
        z = low + storeys * height
        if storeys:
            self.walls(outline, low, z, strip, storeys, seed)
        self.top(outline, z, lip, edge=edge, roof=roof)
        return z

    def fins(self, a, b, z0, z1, count, deep, wide, strip="metal", ends=False):
        """Thin uprights standing out from the wall a-b (a on the left, seen from outside)."""
        if self.level == 1:
            count = max(2, count // 2)
        length = math.dist(a, b)
        ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
        nx, ny = uy * deep, -ux * deep
        for k in range(0 if ends else 1, count + 1 if ends else count):
            cx, cy = a[0] + (b[0] - a[0]) * k / count, a[1] + (b[1] - a[1]) * k / count
            left, right = (cx - ux * wide / 2, cy - uy * wide / 2), (cx + ux * wide / 2, cy + uy * wide / 2)
            lo, ro = (left[0] + nx, left[1] + ny), (right[0] + nx, right[1] + ny)
            for p, q in ((left, lo), (lo, ro), (ro, right)):
                self.quad([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], strip, 0.05)
            if self.level == 0:
                self.quad([(*lo, z1), (*ro, z1), (*right, z1), (*left, z1)], strip, 0.05)

    def pyramid(self, outline, z0, z1, strip, repeat=0.6):
        cx, cy = (sum(p[i] for p in outline) / len(outline) for i in (0, 1))
        for i, a in enumerate(outline):
            b = outline[(i + 1) % len(outline)]
            uv = self.sheet.uv
            self.face([(*a, z0), (*b, z0), (cx, cy, z1)], [uv(strip, 0, 1), uv(strip, repeat, 1), uv(strip, repeat / 2, 0)])

    def hip(self, x0, y0, x1, y1, z0, z1, inset, strip):
        """Sloping roof with a flat crown."""
        low, high = rect(x0, y0, x1, y1), rect(x0 + inset, y0 + inset, x1 - inset, y1 - inset)
        uv = self.sheet.uv
        for i in range(4):
            j = (i + 1) % 4
            long = math.dist(low[i], low[j])
            self.face([(*low[i], z0), (*low[j], z0), (*high[j], z1), (*high[i], z1)],
                      [uv(strip, 0, 1), uv(strip, long, 1), uv(strip, long - inset, 0), uv(strip, inset, 0)])
        self.lid(high, z1, strip)

    def barrel(self, x0, y0, x1, y1, z, rise, strip, wall):
        """Curved roof whose ridge runs along x."""
        n = (8, 6, 3)[self.level]
        half, mid = (y1 - y0) / 2, (y0 + y1) / 2
        arc = [(mid - half * math.cos(math.pi * k / n), z + rise * math.sin(math.pi * k / n)) for k in range(n + 1)]
        for (ya, za), (yb, zb) in zip(arc, arc[1:]):
            self.quad([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], strip, x1 - x0)
        for x, points in ((x0, arc), (x1, arc[::-1])):
            self.face([(x, y, h) for y, h in points], [self.sheet.uv(wall, y, 1 - (h - z) / rise) for y, h in points])

    def dome(self, x, y, z, r, strip, rise=1.0, sides=12):
        sides, bands = ((sides, 4), (8, 2), (6, 1))[self.level]
        for k in range(bands):
            a0, a1 = math.pi / 2 * k / bands, math.pi / 2 * (k + 1) / bands
            r1 = r * math.cos(a1)
            if k == bands - 1:
                ring = [(x + r * math.cos(a0) * math.cos(2 * math.pi * i / sides), y + r * math.cos(a0) * math.sin(2 * math.pi * i / sides)) for i in range(sides)]
                self.pyramid(ring, z + r * rise * math.sin(a0), z + r * rise, strip, 1 / sides)
            else:
                self.cylinder(x, y, z + r * rise * math.sin(a0), z + r * rise * math.sin(a1), r * math.cos(a0), r1, sides, strip)

    def tree(self, x, y, size=0.05, ground=0.012):
        if self.level == 2:
            return
        sides = 6 - 2 * self.level
        turn = (x * 7 + y * 13) % 1
        z = ground + size * 1.3
        # Height, radius and shade of each ring of the crown, bottom to top.
        rings = [(z - size * 0.7, 0, 0.98), (z, size, 0.85), (z + size * 0.75, size * 0.72, 0.66), (z + size * 1.15, 0, 0.55)]
        if self.level:
            rings = [rings[1], rings[3]]
        for (za, ra, ta), (zb, rb, tb) in zip(rings, rings[1:]):
            for i in range(sides):
                corners = [(za, ra, i, ta), (za, ra, i + 1, ta), (zb, rb, i + 1, tb), (zb, rb, i, tb)]
                if not ra:
                    del corners[1]
                elif not rb:
                    del corners[3]
                self.face([(x + r * math.cos(turn + 2 * math.pi * k / sides), y + r * math.sin(turn + 2 * math.pi * k / sides), h) for h, r, k, t in corners],
                          [self.sheet.uv("grass", turn + k / sides, t) for h, r, k, t in corners])
        if self.level == 0:
            self.cylinder(x, y, ground - 0.01, z - size * 0.5, 0.007, 0.006, 3, "roof", 0.02)

    def pool(self, x, y, r, z=0.05, sides=16):
        """Round stone basin with water."""
        sides = (sides, 10, 5)[self.level]
        self.cylinder(x, y, 0.0, z, r, r, sides, "plain", 1)
        if self.level == 2:
            return self.lid(self.circle(x, y, r, sides), z, "water")
        outer, inner = self.circle(x, y, r, sides), self.circle(x, y, r - 0.022, sides)
        self.ring(outer, inner, z, "concrete")
        if self.level == 0:
            for i in range(sides):
                a, b = inner[(i + 1) % sides], inner[i]
                self.quad([(*a, z - 0.015), (*b, z - 0.015), (*b, z), (*a, z)], "concrete", 0.1)
        self.lid(inner, z - (0.015 if self.level == 0 else 0), "water")

    @staticmethod
    def circle(x, y, r, sides):
        return [(x + r * math.cos(2 * math.pi * k / sides), y + r * math.sin(2 * math.pi * k / sides)) for k in range(sides)]


# Buildings shared by the two centres. (x, y) is the corner nearest the front left.

def cinema(p, x, y):
    """Faces the square on its right: a tall stone front with a lit canopy, a curved hall behind."""
    L = p.level
    p.walls(rect(x, y, x + 0.36, y + 0.44), -0.12, 0.27, "brick", rows=(0.0, 0.11))
    p.barrel(x, y, x + 0.36, y + 0.44, 0.27, 0.12, "metal", "plain")
    front = rect(x + 0.36, y - 0.02, x + 0.46, y + 0.46)
    p.block(front, 4, 0.085, "plain", seed=2)
    face = x + 0.46
    p.box(face, y + 0.03, face + 0.09, y + 0.41, 0.105, 0.145, "sign", "roof", bottom=L < 2)
    if L < 2:
        p.fins((face, y), (face, y + 0.44), 0.16, 0.42, 6, 0.018, 0.022, "concrete")
        p.box(face, y - 0.015, face + 0.06, y + 0.012, 0.16, 0.56, "sign", "sign", bottom=True)


def store(p, x, y, wide=0.44, deep=0.62):
    """Department store: banded floors that turn the corner on a curve."""
    L = p.level
    r, n = 0.17, (6, 4, 1)[L]
    curve = [(x + r - r * math.sin(a), y + r - r * math.cos(a)) for a in (math.pi / 2 * k / n for k in range(n, -1, -1))]
    outline = curve + [(x + wide, y), (x + wide, y + deep), (x, y + deep)]
    z = p.block(outline, 4, 0.1, "ribbon", seed=1)
    if L < 2:
        canopy = grow(outline, 0.04)
        p.walls(canopy, 0.1, 0.115, "metal")
        p.ring(canopy, outline, 0.115, "metal")
        if L == 0:
            p.ring(canopy, outline, 0.1, "metal", up=False)
    p.cylinder(x + r, y + r, z, z + 0.15, 0.12, 0.12, (12, 8, 4)[L], "curtain", 1)
    p.lid(p.circle(x + r, y + r, 0.12, (12, 8, 4)[L]), z + 0.15, "copper")
    if L == 0:
        p.beam((x + r, y + r, z + 0.15), (x + r, y + r, z + 0.32), 0.012, "metal")
        p.box(x + 0.26, y + 0.36, x + 0.38, y + 0.52, z, z + 0.07, "concrete", "roof")


def offices(p, x0, y0, x1, y1, storeys=5, strip="stone", copper=True, seed=0, height=0.1):
    """Mid-rise block with a set-back top floor."""
    z = p.block(rect(x0, y0, x1, y1), storeys, height, strip, seed=seed, lip=0.018)
    d = 0.045
    if copper:
        p.hip(x0 + d, y0 + d, x1 - d, y1 - d, z, z + 0.09, 0.05, "copper")
    elif p.level < 2:
        p.box(x0 + d, y0 + d, x1 - d, y1 - d, z, z + 0.075, "ribbon", "roof")
        if p.level == 0:
            p.box(x0 + 0.08, y0 + 0.08, x0 + 0.16, y0 + 0.17, z + 0.075, z + 0.12, "metal", "concrete")
    return z


def monument(p, x, y, high=0.46):
    L = p.level
    p.pool(x, y, 0.19)
    p.box(x - 0.055, y - 0.055, x + 0.055, y + 0.055, 0.0, 0.10, "plain", "concrete")
    p.cylinder(x, y, 0.10, high, 0.044, 0.024, 4, "plain", 0.3, rows=1 if L else 3)
    if L < 2:
        p.dome(x, y, high, 0.036, "copper", 1.3, 8)
    p.lid(p.circle(x, y, 0.036, 6), high, "copper", up=False) if L < 2 else p.lid(p.circle(x, y, 0.024, 4), high, "copper")


def centre(sheet, level):
    p = Town(sheet, level)
    L = level
    p.slab(-0.95, -0.95, 0.95, 0.95, 0.012, "paving")
    # Headquarters slab on a podium.
    p.block(rect(-0.92, 0.44, -0.08, 0.92), 1, 0.09, "stone", seed=3)
    x0, y0, x1, y1 = -0.80, 0.56, -0.20, 0.78
    p.box(x0 + 0.02, y0 + 0.02, x1 - 0.02, y1 - 0.02, 0.19, 0.27, "shop")
    z = 0.27 + 9 * 0.105
    if L < 2:
        p.lid(rect(x0, y0, x1, y1), 0.27, "concrete", up=False)
    # Glass to the front and back, stone at the ends.
    for a, b, strip in (((x0, y0), (x1, y0), "curtain"), ((x1, y1), (x0, y1), "curtain"), ((x1, y0), (x1, y1), "plain"), ((x0, y1), (x0, y0), "plain")):
        n = (9, 5, 2)[L]
        for k in range(n):
            low, high = 0.27 + (z - 0.27) * k / n, 0.27 + (z - 0.27) * (k + 1) / n
            p.quad([(*a, low), (*b, low), (*b, high), (*a, high)], strip, 0.75 if strip == "curtain" else 0.25, k * 0.375)
    p.top(rect(x0, y0, x1, y1), z)
    if L < 2:
        for a, b in (((x0, y0), (x1, y0)), ((x1, y1), (x0, y1))):
            p.fins(a, b, 0.27, z, 6, 0.016, 0.012, ends=True)
        p.box(x0 + 0.14, y0 + 0.05, x1 - 0.14, y1 - 0.05, z, z + 0.095, "metal", "roof")
    if L == 0:
        p.beam((-0.30, 0.67, z), (-0.30, 0.67, z + 0.2), 0.010, "mast")
    offices(p, 0.06, 0.60, 0.90, 0.90, 6, "stone")
    store(p, 0.46, -0.14)
    cinema(p, -0.92, -0.16)
    offices(p, -0.90, -0.90, -0.46, -0.38, 4, "brick", copper=False, seed=2)
    offices(p, 0.50, -0.90, 0.90, -0.40, 5, "ribbon", copper=False, seed=1)
    monument(p, 0.0, 0.02)
    for side in (-1, 1):
        a, b = sorted((side * 0.10, side * 0.36))
        p.lawn(a, -0.84, b, -0.36)
        for y in (-0.76, -0.60, -0.44):
            p.tree(side * 0.23, y, 0.055, 0.03)
        for y in (0.30,):
            p.tree(side * 0.30, y, 0.05)
    return [p.finish("centre%d" % level)]


def skyscraper(sheet, level):
    p = Town(sheet, level)
    L = level
    p.slab(-0.95, -0.95, 0.95, 0.95, 0.012, "paving")
    p.block(rect(-0.42, -0.42, 0.42, 0.42), 2, 0.1125, "stone", lip=0.016)
    # A dark core with lighter shafts of different heights around it: x0, y0, x1, y1, top.
    base, floor = 0.33, 0.112
    shafts = [(-0.17, -0.22, 0.17, 0.22, 3.02, "glass"), (-0.33, -0.17, -0.165, 0.21, 2.46, "curtain"),
              (0.165, -0.21, 0.33, 0.17, 1.90, "curtain"), (-0.12, -0.33, 0.12, -0.215, 1.34, "curtain"),
              (-0.12, 0.215, 0.12, 0.33, 2.12, "curtain")]
    for i, (x0, y0, x1, y1, high, strip) in enumerate(shafts):
        outline = rect(x0, y0, x1, y1)
        p.walls(outline, base, high, strip, round((high - base) / floor), seed=i, skip=(None, 1, 3, 2, 0)[i])
        p.top(outline, high, edge="metal" if i else "concrete")
        if L == 2:
            continue
        for low in (1.18, 2.30) if L == 0 else ():  # plant floors
            if low + 0.1 < high:
                p.walls(grow(outline, 0.007), low, low + 0.06, "metal")
                p.ring(grow(outline, 0.007), outline, low + 0.06, "metal")
        if i:
            wide = x1 - x0 > y1 - y0
            a, b = {1: ((x0, y1), (x0, y0)), 2: ((x1, y0), (x1, y1)), 3: ((x0, y0), (x1, y0)), 4: ((x1, y1), (x0, y1))}[i]
            p.fins(a, b, base, high + 0.03, 4 if wide else 6, 0.022, 0.012, "metal", ends=True)
    p.box(-0.12, -0.16, 0.12, 0.16, 3.02, 3.13, "metal", "roof")
    p.box(-0.07, -0.09, 0.07, 0.09, 3.13, 3.21, "glass", "copper", seed=1)
    p.cylinder(0, 0, 3.21, 3.55, 0.014, 0.004, 4 if L < 2 else 3, "mast", 0.1, rows=(4, 2, 1)[L])
    offices(p, -0.90, 0.56, -0.12, 0.90, 4, "stone")
    offices(p, 0.12, 0.60, 0.90, 0.90, 3, "ribbon", copper=False)
    store(p, 0.54, -0.30, 0.36, 0.62)
    cinema(p, -0.92, -0.06)
    offices(p, -0.90, -0.90, -0.54, -0.30, 3, "brick", copper=False, seed=2)
    offices(p, 0.56, -0.90, 0.90, -0.46, 4, "brick", copper=False, seed=4)
    if L < 2:
        p.box(-0.16, -0.52, 0.16, -0.42, 0.105, 0.125, "metal", "metal", bottom=True)
    p.pool(0, -0.74, 0.13)
    if L < 2:
        p.cylinder(0, -0.74, 0.0, 0.17, 0.018, 0.05, 6, "copper", cap="copper")
    for side in (-1, 1):
        a, b = sorted((side * 0.18, side * 0.44))
        p.lawn(a, -0.88, b, -0.58)
        for x in (0.24, 0.38):
            p.tree(side * x, -0.80, 0.05, 0.03)
            p.tree(side * x, -0.66, 0.05, 0.03)
    return [p.finish("skyscraper%d" % level)]


def bank(sheet, level):
    p = Town(sheet, level)
    L = level
    p.slab(-0.90, -0.90, 0.90, 0.90, 0.012, "paving")
    # Low podium with the slab standing on a recessed lobby.
    p.block(rect(-0.84, -0.12, 0.84, 0.80), 0, 0.1, "stone", low=0.13, lip=0.02)
    x0, y0, x1, y1 = -0.66, 0.16, 0.42, 0.48
    p.box(x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05, 0.13, 0.23, "shop")
    if L < 2:
        p.lid(rect(x0, y0, x1, y1), 0.23, "concrete", up=False)
        for k in range(7):
            x = x0 + 0.02 + (x1 - x0 - 0.04) * k / 6
            for y in (y0 + 0.02, y1 - 0.02):
                p.cylinder(x, y, 0.13, 0.23, 0.012, 0.012, 4, "concrete", 0.1)
    z = 0.23 + 7 * 0.11
    p.walls(rect(x0, y0, x1, y1), 0.23, z, "curtain", 7)
    p.top(rect(x0, y0, x1, y1), z)
    if L < 2:
        for a, b in (((x0, y0), (x1, y0)), ((x1, y1), (x0, y1))):
            p.fins(a, b, 0.23, z + 0.02, 10, 0.018, 0.012, ends=True)
    p.box(x0 + 0.2, y0 + 0.07, x1 - 0.2, y1 - 0.07, z, z + 0.10, "metal", "roof")
    # A darker, lower block across the end.
    dark = rect(0.50, -0.02, 0.80, 0.74)
    p.walls(dark, 0.13, 0.13 + 4 * 0.105, "glass", 4)
    p.top(dark, 0.55, edge="copper")
    if L == 0:
        p.box(0.56, 0.42, 0.74, 0.62, 0.55, 0.63, "metal", "roof")
    # Banking hall: stone columns under a deep flat roof.
    hall = rect(-0.80, -0.62, -0.22, -0.20)
    p.walls(grow(hall, -0.05), -0.12, 0.22, "shop" if L == 2 else "glass", 2)
    if L < 2:
        p.walls(hall, -0.12, 0.03, "plain")
        p.ring(hall, grow(hall, -0.05), 0.03, "plain")
        for i, a in enumerate(hall):
            b = hall[(i + 1) % 4]
            n = 7 if i % 2 == 0 else 5
            for k in range(n):
                t = k / n
                x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                x, y = min(max(x, -0.785), -0.235), min(max(y, -0.605), -0.215)
                p.box(x - 0.014, y - 0.014, x + 0.014, y + 0.014, 0.03, 0.22, "concrete")
        p.lid(grow(hall, 0.02), 0.22, "concrete", up=False)
    p.walls(grow(hall, 0.02), 0.22, 0.275, "plain")
    p.lid(grow(hall, 0.02), 0.275, "copper")
    if L < 2:
        p.hip(-0.70, -0.54, -0.32, -0.28, 0.275, 0.32, 0.03, "glass")
    p.pool(0.18, -0.46, 0.16)
    if L < 2:  # abstract sculpture
        p.beam((0.14, -0.46, 0.03), (0.22, -0.44, 0.24), 0.022, "copper")
        p.beam((0.22, -0.48, 0.03), (0.13, -0.45, 0.18), 0.022, "copper")
    p.lawn(0.46, -0.82, 0.82, -0.22)
    for x, y in ((0.55, -0.72), (0.72, -0.62), (0.56, -0.48), (0.73, -0.36), (-0.66, -0.77), (-0.46, -0.77), (-0.26, -0.77)):
        p.tree(x, y, 0.055, 0.03 if x > 0.4 else 0.012)
    return [p.finish("bank%d" % level)]


def ministry(sheet, level):
    p = Town(sheet, level)
    L = level
    p.slab(-0.45, -0.45, 0.45, 0.45, 0.012, "paving")
    wing = 0.055 + 3 * 0.088
    for side in (-1, 1):
        a, b = sorted((side * 0.16, side * 0.34))
        p.block(rect(a, -0.12, b, 0.16), 3, 0.088, "stone", base="plain", low=0.055, seed=side)
        a, b = sorted((side * 0.30, side * 0.43))  # end pavilions reach forward and back
        z = p.block(rect(a, -0.22, b, 0.38), 3, 0.093, "stone", base="plain", low=0.06, seed=2 + side)
        p.hip(a + 0.02, -0.20, b - 0.02, 0.36, z, z + 0.055, 0.03, "copper")
    if L < 2:
        p.block(rect(-0.30, 0.28, 0.30, 0.38), 2, 0.088, "stone", base="plain", low=0.055)
    # Centre: tall pilasters before dark glass, a heavy attic above.
    p.box(-0.175, -0.20, 0.175, 0.20, -0.12, 0.07, "plain")
    p.walls(rect(-0.165, -0.19, 0.165, 0.19), 0.07, 0.37, "glass", 3)
    if L < 2:
        p.ring(rect(-0.175, -0.20, 0.175, 0.20), rect(-0.165, -0.19, 0.165, 0.19), 0.07, "plain")
        p.fins((-0.153, -0.19), (0.153, -0.19), 0.07, 0.372, 7, 0.045, 0.024, "concrete", ends=True)
        p.fins((0.153, 0.19), (-0.153, 0.19), 0.07, 0.372, 7, 0.02, 0.024, "concrete", ends=True)
        for x in (-0.165, 0.165):
            a, b = ((x, 0.19), (x, -0.19)) if x < 0 else ((x, -0.19), (x, 0.19))
            p.fins(a, b, 0.07, 0.372, 7, 0.01, 0.024, "concrete")
    attic = rect(-0.185, -0.245, 0.185, 0.215)
    if L < 2:
        p.lid(attic, 0.37, "concrete", up=False)
    p.walls(attic, 0.37, 0.425, "plain")
    p.top(attic, 0.425, 0.01, 0.022)
    p.box(-0.13, -0.14, 0.13, 0.14, 0.43, 0.475, "plain", "roof")
    p.hip(-0.12, -0.13, 0.12, 0.13, 0.475, 0.525, 0.06, "copper")
    # Steps up to the doors.
    for k in range(3 if L == 0 else 1):
        d = 0.03 * k
        p.box(-0.15 + d / 3, -0.32 + d, 0.15 - d / 3, -0.20, -0.12 if k == 0 else 0.0, 0.028 + 0.016 * k, "concrete", "concrete")
    p.cylinder(0, 0, 0.525, 0.74, 0.006, 0.004, 4 if L < 2 else 3, "metal", 0.05)
    flag = [(0.004, 0, 0.655), (0.105, 0.012, 0.648), (0.105, 0.012, 0.718), (0.004, 0, 0.725)]
    p.quad(flag, "water", 0.1)
    back = [(x, y + 0.002, z) for x, y, z in flag]  # apart from the front, or the exporter merges them
    p.quad([back[1], back[0], back[3], back[2]], "water", 0.1)
    for side in (-1, 1):
        a, b = sorted((side * 0.185, side * 0.42))
        p.lawn(a, -0.42, b, -0.26)
        p.tree(side * 0.25, -0.34, 0.036, 0.03)
        p.tree(side * 0.36, -0.34, 0.036, 0.03)
    return [p.finish("ministry%d" % level)]


def mast(p, x, y, high, r=0.075):
    """Three-legged lattice mast."""
    L = p.level
    if L == 2:
        return p.cylinder(x, y, 0.0, high, r * 0.7, 0.008, 3, "mast", 0.1, rows=3)
    levels = 7 if L == 0 else 4

    def spot(k, leg):
        a = 2 * math.pi * leg / 3 + 0.4
        s = r * (1 - 0.9 * k / levels)
        return x + s * math.cos(a), y + s * math.sin(a), high * 0.88 * k / levels

    for k in range(levels):
        for leg in range(3):
            p.beam(spot(k, leg), spot(k + 1, leg), 0.011, "mast", 0.1)
            if L == 0:
                p.beam(spot(k, leg), spot(k + 1, (leg + 1) % 3), 0.006, "metal", 0.1)
    p.beam((x, y, high * 0.86), (x, y, high), 0.010, "mast", 0.1)


def campus(sheet, level):
    p = Town(sheet, level)
    L = level
    p.slab(-0.90, -0.90, 0.90, 0.90, 0.012, "paving")
    # Long teaching block, glass stairs at one end.
    z = p.block(rect(-0.40, 0.46, 0.84, 0.72), 5, 0.1, "ribbon", low=0.1)
    p.box(-0.50, 0.50, -0.40, 0.68, -0.12, 0.72, "curtain", "roof", storeys=7)
    if L < 2:
        p.box(0.10, 0.52, 0.50, 0.66, z, z + 0.075, "metal", "roof")
        p.fins((-0.40, 0.46), (0.84, 0.46), 0.1, z, 10, 0.012, 0.014, "concrete", ends=True)
        p.fins((0.84, 0.72), (-0.40, 0.72), 0.1, z, 10, 0.012, 0.014, "concrete", ends=True)
    # Laboratories in brick around a court.
    offices(p, 0.52, -0.30, 0.84, 0.36, 3, "brick", copper=False)
    p.block(rect(0.10, 0.12, 0.52, 0.34), 1, 0.095, "brick", low=0.095, seed=2)
    # Lecture hall: a fan that rises towards the back, stone sides and a copper roof.
    front, back = 0.13, 0.36
    fan = [(-0.26, -0.44), (0.14, -0.44), (0.28, 0.00), (-0.40, 0.00)]
    heights = (front, front, back, back)
    for i in range(4):
        j = (i + 1) % 4
        a, b = fan[i], fan[j]
        p.quad([(*a, -0.12), (*b, -0.12), (*b, heights[j]), (*a, heights[i])], "shop" if i == 0 else "plain", 0.5, rows=(0, 1))
    roof = [(*q, h) for q, h in zip(grow(fan, 0.025), heights)]
    p.face([(a, b, h + 0.02) for a, b, h in roof], [sheet.uv("copper", a, 1 - (b + 0.47) * 2) for a, b, h in roof])
    if L < 2:
        p.quad([roof[i] for i in (1, 0, 3, 2)], "concrete", 0.6)
        for i in range(4):
            a, b = roof[i], roof[(i + 1) % 4]
            p.quad([a, b, (b[0], b[1], b[2] + 0.02), (a[0], a[1], a[2] + 0.02)], "concrete", 0.5)
        for k in (0.25, 0.5, 0.75):  # ribs of the side walls
            for (ax, ay), (bx, by), sign in ((fan[1], fan[2], 1), (fan[0], fan[3], -1)):
                x, y = ax + (bx - ax) * k, ay + (by - ay) * k
                h = front + (back - front) * k
                p.box(x - 0.013 + sign * 0.013, y - 0.012, x + 0.013 + sign * 0.013, y + 0.012, -0.12, h, "concrete")
    # Broadcasting studio with an observatory dome, and its mast.
    p.block(rect(-0.84, 0.02, -0.52, 0.38), 1, 0.1, "stone", low=0.1, seed=1)
    p.cylinder(-0.68, 0.21, 0.2, 0.28, 0.115, 0.115, (12, 8, 6)[L], "plain", 0.7)
    p.dome(-0.68, 0.21, 0.28, 0.115, "copper")
    mast(p, -0.72, 0.66, 1.15)
    p.lawn(-0.84, -0.84, -0.46, -0.10)
    p.lawn(-0.36, -0.84, 0.30, -0.54)
    p.lawn(0.42, -0.84, 0.84, -0.40)
    for x, y in ((-0.74, -0.74), (-0.56, -0.60), (-0.74, -0.42), (-0.57, -0.24), (-0.22, -0.70), (0.16, -0.70),
                 (0.52, -0.74), (0.74, -0.74), (0.74, -0.52)):
        p.tree(x, y, 0.058, 0.03)
    return [p.finish("campus%d" % level)]


MINISTRY_SCALE = 1.8


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/cwp_offices"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    beacon = {"locators": {"locator": (0, 0, 3.55)}, "attach": {"locator": "vfx_entity_skyscraper_light"}}
    models = {
        "cwp_centre_01": (centre, 1.4, {}),
        "cwp_centre_tower_01": (skyscraper, 1.4, beacon),
        "cwp_office_slab_01": (bank, 1.4, {}),
        "cwp_office_government_01": (ministry, 1.2, {}),
        "cwp_office_campus_01": (campus, 1.4, {}),
    }
    usual = kit.BUILDING
    for name, (build, world, more) in models.items():
        # Like vanilla's, a city centre is never wholly dark at night.
        kit.BUILDING = usual.replace(' "EMISSIVE_NIGHT_RANDOM"', '') if "centre" in name else usual
        lods = [build(sheet, i) for i in range(3)]
        if build is ministry:  # drawn on one cell, shown on two like vanilla's
            for obj in lods[0] + lods[1] + lods[2]:
                obj.data.transform(Matrix.Scale(MINISTRY_SCALE, 4))
                kit.split_ground(obj.data, lift=0)
        kit.publish(out, name, TEXTURE, lods, world_half=world, source="offices.py", **more)


if __name__ == "__main__":
    main()
