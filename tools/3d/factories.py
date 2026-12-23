"""Postwar factories for the industries of city hubs.

    blender --background --factory-startup --python tools/3d/factories.py -- [OUT_DIR]

Original models and textures: a sawtooth-roofed general plant, a steelworks, a refinery, a
flat-roofed assembly plant and a row of arched hangar halls. Two trim sheets: cwp_factory_01
(brick, concrete, white panels) and cwp_factory_02 (cladding, tanks, pipes, rust).
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np

import kit

SMOKE = "entity_factory_smoke"
DEEP = -0.12  # walls run below the ground, so a slope never shows a gap

# Painted bays in one repeat of a strip; walls are fitted to whole bays, so no window is cut.
BAYS = {"brick": 8, "brickwin": 8, "office": 8, "white": 4, "north": 16, "dock": 4, "hangar": 8, "entrance": 4,
        "clad": 8, "cladwin": 8, "rust": 8, "monitor": 16, "control": 8, "roof": 8, "sheet": 8}


# ---------------------------------------------------------------- textures

def weather(s, amount=0.10, foot=0.80):
    """Vertical streaks, and dirt towards the foot of the wall."""
    w = s.sheet.size
    x = np.arange(w) * 2 * math.pi / w
    streak = np.zeros(w)
    for wave in (3, 7, 13, 29, 47, 71):  # whole waves, so the strip still tiles
        streak += s.sheet.rng.uniform(0.3, 1) * np.sin(wave * x + s.sheet.rng.uniform(0, 6.28))
    down = np.linspace(0, 1, s.pixels)[:, None]
    s.colour *= (1 + amount * streak / 2.5 * (0.4 + 0.6 * down))[..., None]
    s.colour *= (1 - (1 - foot) * np.clip(down * 4 - 3, 0, 1))[..., None]


def blotch(s, tint, amount=0.6):
    """Irregular patches of another colour (rust, soot) that still tile sideways."""
    w = s.sheet.size
    x, y = np.meshgrid(np.arange(w) * 2 * math.pi / w, np.linspace(0, 1, s.pixels))
    field = np.zeros_like(x)
    for wave in (2, 3, 5, 8, 11, 17, 23):
        field += np.sin(wave * x + s.sheet.rng.uniform(-9, 9) * y + s.sheet.rng.uniform(0, 6.28))
    mix = np.clip(field / 3.5, 0, 1)[..., None] * amount
    s.colour[:] = s.colour * (1 - mix) + np.array(tint) * mix


def ribs(s, count, dark=0.80, light=1.10):
    for k in range(count):
        s.shade(k / count, 0, k / count + 0.45 / count, 1, dark)
        s.shade(k / count + 0.55 / count, 0, k / count + 0.8 / count, 1, light)


def glazing(s, s0, t0, s1, t1, nx, ny, bar, glass=(44, 56, 64), lit=0.55, glow=150):
    """Small panes behind thin bars, one lamp decision for the whole window."""
    on = s.sheet.rng.random() < lit
    s.rect(s0, t0, s1, t1, bar, 150, 105, 0, 0, -1)
    w, h = s.sheet.size, s.pixels
    x0, x1, y0, y1 = s0 * w, s1 * w, t0 * h, t1 * h
    dx, dy = (x1 - x0 - 1) / nx, (y1 - y0 - 1) / ny
    for i in range(nx):
        for j in range(ny):
            tone = np.array(glass) * s.sheet.rng.uniform(0.75, 1.45)
            left, high = x0 + 1 + i * dx, y0 + 1 + j * dy
            s.rect(left / w, high / h, (left + dx - 1) / w, (high + dy - 1) / h, tone, 50, 130, 0,
                   glow * s.sheet.rng.uniform(0.75, 1) if on else 0, -2)


def paint_masonry():
    sheet = kit.Sheet(512, seed=21)
    brick, pier, stone = (124, 74, 56), (104, 60, 46), (142, 134, 120)

    s = sheet.strip("brick", 40, brick, grain=0.07)
    for k in range(8):
        s.rect(k / 8, 0, k / 8 + 0.018, 1, pier, height=2)
    s.rect(0, 0, 1, 0.09, stone, height=2)
    weather(s)

    s = sheet.strip("brickwin", 64, brick, grain=0.07)
    for k in range(8):
        x = k / 8
        s.rect(x, 0, x + 0.018, 1, pier, height=2)
        glazing(s, x + 0.032, 0.17, x + 0.112, 0.70, 5, 5, (138, 142, 134))
        s.rect(x + 0.028, 0.70, x + 0.116, 0.75, stone, height=2)
    s.rect(0, 0, 1, 0.07, stone, height=2)
    s.rect(0, 0.92, 1, 1, (92, 88, 82), height=1)
    weather(s)

    s = sheet.strip("office", 56, (150, 138, 114))
    for k in range(8):
        glazing(s, k / 8 + 0.018, 0.24, k / 8 + 0.107, 0.74, 3, 2, (162, 160, 150), lit=0.65)
    s.rect(0, 0.76, 1, 0.80, (120, 112, 96), height=1)
    s.rect(0, 0, 1, 0.06, (112, 104, 90), height=-1)
    weather(s, 0.07, 0.9)

    s = sheet.strip("white", 48, (164, 163, 156))
    for k in range(4):  # one ribbon window, broken only by thin mullions
        glazing(s, k / 4, 0.28, k / 4 + 0.25, 0.70, 6, 1, (112, 118, 120), (36, 54, 66), 0.75)
        s.rect(k / 4, 0, k / 4 + 0.003, 0.26, (120, 120, 116), height=-1)
        s.rect(k / 4, 0.72, k / 4 + 0.003, 1, (120, 120, 116), height=-1)
    s.shade(0, 0.70, 1, 0.77, 0.75)
    weather(s, 0.05, 0.85)

    s = sheet.strip("north", 36, (92, 104, 104))
    for k in range(16):
        glazing(s, k / 16, 0.05, (k + 1) / 16, 0.94, 2, 3, (146, 152, 148), (70, 92, 100), 0.55, 85)

    s = sheet.strip("roof", 36, (88, 87, 84), rough=215, grain=0.06)
    for k in range(8):
        s.shade(k / 8, 0, k / 8 + 0.006, 1, 0.75)
    weather(s, 0.12, 1)

    s = sheet.strip("sheet", 36, (104, 116, 108), rough=150, spec=115)  # corrugated arch roof
    ribs(s, 64, 0.84, 1.08)
    weather(s, 0.14, 1)

    s = sheet.strip("concrete", 28, (128, 124, 115), grain=0.05)
    for k in range(4):
        s.shade(k / 4, 0, k / 4 + 0.004, 1, 0.75)
    weather(s, 0.10, 0.85)

    s = sheet.strip("dock", 48, (122, 118, 108), grain=0.04)
    for k in range(4):  # roller shutter under a lamp, in a dark frame
        x = k / 4
        s.rect(x + 0.040, 0.16, x + 0.210, 1, (52, 52, 50), height=-1)
        s.rect(x + 0.052, 0.22, x + 0.198, 1, ((82, 108, 118), (134, 118, 72))[k == 2], 140, height=-2)
        for j in range(9):
            s.shade(x + 0.052, 0.22 + j * 0.087, x + 0.198, 0.25 + j * 0.087, 0.72)
        s.rect(x + 0.105, 0.05, x + 0.145, 0.12, (170, 164, 140), light=220)
    weather(s, 0.06, 0.8)

    s = sheet.strip("hangar", 64, (86, 104, 112), rough=140, spec=115)  # sliding door leaves
    for k in range(8):
        x = k / 8
        for j in range(8):
            s.shade(x + j / 64, 0, x + j / 64 + 0.004, 1, 0.84)
        glazing(s, x + 0.016, 0.16, x + 0.110, 0.40, 5, 2, (124, 136, 138), lit=0.8)
        s.rect(x, 0, x + 0.007, 1, (40, 46, 50), height=-2)
        s.rect(x + 0.007, 0.62, x + 0.125, 0.65, (68, 82, 90), height=1)
    s.rect(0, 0, 1, 0.07, (58, 62, 64), height=2)
    s.rect(0, 0.94, 1, 1, (150, 126, 52))
    weather(s, 0.08, 0.95)

    s = sheet.strip("entrance", 32, (146, 142, 132))
    for k in range(4):
        glazing(s, k / 4 + 0.03, 0.12, k / 4 + 0.22, 1, 6, 1, (92, 96, 96), (50, 66, 74), 1.0, 200)

    s = sheet.strip("accent", 24, (70, 94, 102), rough=140)
    s.rect(0, 0, 1, 0.25, (150, 150, 144), height=1)
    weather(s, 0.05, 1)
    return sheet


def paint_steel():
    sheet = kit.Sheet(512, seed=33)

    s = sheet.strip("clad", 56, (94, 112, 108), rough=155, spec=115)
    ribs(s, 64)
    for k in range(8):
        s.rect(k / 8, 0, k / 8 + 0.008, 1, (62, 70, 68), height=2)
    s.rect(0, 0, 1, 0.06, (70, 78, 76), height=1)
    s.rect(0, 0.90, 1, 1, (112, 106, 96), height=1)
    weather(s, 0.16, 0.8)

    s = sheet.strip("cladwin", 56, (94, 112, 108), rough=155, spec=115)
    ribs(s, 64)
    for k in range(8):
        glazing(s, k / 8, 0.20, k / 8 + 0.125, 0.48, 6, 3, (120, 128, 122), (54, 64, 66), 0.65)
        s.rect(k / 8, 0, k / 8 + 0.008, 1, (62, 70, 68), height=2)
    s.rect(0, 0, 1, 0.06, (70, 78, 76), height=1)
    s.shade(0, 0.48, 1, 0.55, 0.72)
    weather(s, 0.14, 0.8)

    s = sheet.strip("rust", 40, (112, 84, 68), rough=205, grain=0.06)  # old sheets, rusted in patches
    ribs(s, 64, 0.93, 1.04)
    blotch(s, (128, 72, 44), 0.8)
    blotch(s, (92, 96, 92), 0.7)
    for t in (0.0, 0.5):
        s.shade(0, t, 1, t + 0.04, 0.70)
    weather(s, 0.06, 0.85)

    s = sheet.strip("monitor", 36, (84, 92, 90))
    for k in range(16):
        glazing(s, k / 16, 0.12, (k + 1) / 16, 0.88, 3, 2, (104, 112, 108), (84, 94, 90), 0.7, 95)

    s = sheet.strip("roof", 40, (86, 80, 76), rough=200, grain=0.05)
    ribs(s, 64, 0.88, 1.06)
    weather(s, 0.20, 1)

    s = sheet.strip("concrete", 28, (128, 124, 115), grain=0.05)
    weather(s, 0.10, 0.85)

    s = sheet.strip("tank", 40, (158, 156, 146), rough=140, spec=115)
    for t in (0.33, 0.66):
        s.shade(0, t, 1, t + 0.03, 0.80)
    for k in range(12):  # rust runs from the seams
        x, t = sheet.rng.uniform(0, 0.97), sheet.rng.choice([0.05, 0.36, 0.69])
        s.shade(x, t, x + 0.012, t + 0.25, np.array((0.92, 0.80, 0.68)))
    s.rect(0, 0, 1, 0.05, (112, 112, 106), height=1)
    weather(s, 0.08, 0.7)

    s = sheet.strip("column", 40, (138, 142, 142), rough=105, spec=130, metal=70)
    for t in (0.0, 0.5):
        s.rect(0, t, 1, t + 0.09, (92, 96, 98), height=1)
    weather(s, 0.10, 1)
    for k in range(8):  # platform lamps
        s.rect(k / 8 + 0.05, 0.10, k / 8 + 0.07, 0.22, (176, 168, 140), light=230)

    s = sheet.strip("pipe", 20, (150, 134, 84), rough=140)
    weather(s, 0.12, 1)
    s = sheet.strip("steel", 24, (66, 70, 72), rough=150, spec=115, metal=40)
    weather(s, 0.12, 1)

    s = sheet.strip("furnace", 32, (78, 74, 72), rough=190, grain=0.05)  # riveted plate, sooty and rusty
    blotch(s, (104, 74, 58), 0.5)
    blotch(s, (52, 50, 50), 0.6)
    for t in (0.0, 0.33, 0.66):
        s.rect(0, t, 1, t + 0.06, (54, 50, 48), height=2)
    weather(s, 0.05, 0.85)

    s = sheet.strip("control", 40, (134, 84, 64), grain=0.06)
    for k in range(8):
        glazing(s, k / 8 + 0.02, 0.24, k / 8 + 0.105, 0.70, 3, 2, (158, 156, 146), lit=0.75)
    s.rect(0, 0, 1, 0.08, (142, 134, 120), height=1)
    weather(s, 0.08, 0.85)

    s = sheet.strip("signal", 32, (156, 152, 142))  # red and white bands of a tall stack
    s.rect(0, 0, 1, 0.5, (142, 56, 44))
    weather(s, 0.08, 1)

    s = sheet.strip("glow", 24, (92, 48, 34))  # hot metal behind an open door
    s.rect(0, 0.25, 1, 1, (138, 66, 34), light=120)
    s.rect(0, 0.60, 1, 1, (176, 92, 40), light=200)
    return sheet


# ---------------------------------------------------------------- shapes

class Part(kit.Part):
    """kit.Part with walls fitted to whole bays, plus round, sloping and arched shapes."""

    def __init__(self, sheet, level):
        super().__init__(sheet)
        self.level = level
        self.round = (12, 8, 6)[level]

    def fit(self, strip, length, height):
        """Repeats that keep the strip's texels square, rounded to whole bays."""
        pixels, bays = self.sheet.strips[strip][1], BAYS.get(strip, 0)
        raw = length * pixels / (self.sheet.size * height)
        return max(1, round(raw * bays)) / bays if bays else raw

    def side(self, a, b, z0, z1, strip, storeys=1):
        self.wall(a, b, z0, z1, strip, self.fit(strip, math.dist(a, b), (z1 - z0) / storeys), storeys)

    def box(self, x0, y0, x1, y1, z0, z1, strip, ends=None, back=None, top=None, storeys=1, below=False):
        ends, back = ends or strip, back or strip
        self.side((x0, y0), (x1, y0), z0, z1, strip, storeys)
        self.side((x1, y0), (x1, y1), z0, z1, ends, storeys)
        self.side((x1, y1), (x0, y1), z0, z1, back, storeys)
        self.side((x0, y1), (x0, y0), z0, z1, ends, storeys)
        if top:
            self.quad([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top, self.fit(top, x1 - x0, 0.2))
        if below:
            self.quad([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], top or strip, 0.2)

    def flat(self, x0, y0, x1, y1, z, strip, lip=0.012, high=0.03, roof="roof"):
        """Flat roof slab standing a little proud of the walls below it."""
        self.box(x0 - lip, y0 - lip, x1 + lip, y1 + lip, z, z + high, strip, top=roof, below=self.level == 0)

    def poly(self, points, strip, axis, span, z0, z1, repeat):
        """Flat upright face of any convex outline; axis 0 or 1 is the one that runs along it."""
        self.face(points, [self.sheet.uv(strip, (p[axis] - span[0]) / (span[1] - span[0]) * repeat,
                                         1 - (p[2] - z0) / (z1 - z0)) for p in points])

    def gabled(self, x0, y0, x1, y1, eave, ridge, roof, gable):
        """Pitched roof with its ridge along x."""
        ym, rep = (y0 + y1) / 2, self.fit(roof, x1 - x0, 0.2)
        self.quad([(x0, y0, eave), (x1, y0, eave), (x1, ym, ridge), (x0, ym, ridge)], roof, rep)
        self.quad([(x1, y1, eave), (x0, y1, eave), (x0, ym, ridge), (x1, ym, ridge)], roof, rep)
        self.poly([(x1, y0, eave), (x1, y1, eave), (x1, ym, ridge)], gable, 1, (y0, y1), eave - 0.1, ridge + 0.1, 0.5)
        self.poly([(x0, y1, eave), (x0, y0, eave), (x0, ym, ridge)], gable, 1, (y0, y1), eave - 0.1, ridge + 0.1, 0.5)

    def drum(self, x, y, z0, z1, r0, strip, r1=None, cap=None, rows=1, sides=None, repeat=None):
        self.cylinder(x, y, z0, z1, r0, r0 if r1 is None else r1, sides or self.round, strip, repeat or 1, cap, rows)

    def cone(self, x, y, z0, z1, r, strip, sides=None):
        self.band(x, y, (r, z0), (0, z1), sides or self.round, strip)

    def dome(self, x, y, z, r, high, strip):
        """Half ellipsoid on a drum of radius r."""
        rings, n = (3, 2, 1)[self.level], self.round
        for j in range(rings):
            e0, e1 = math.pi / 2 * j / rings, math.pi / 2 * (j + 1) / rings
            self.band(x, y, (r * math.cos(e0), z + high * math.sin(e0)), (r * math.cos(e1), z + high * math.sin(e1)), n, strip)

    def ball(self, x, y, z, r, strip):
        rings, n = (7, 4, 3)[self.level], (12, 8, 5)[self.level]
        for j in range(rings):
            e0, e1 = math.pi * j / rings, math.pi * (j + 1) / rings
            self.band(x, y, (r * math.sin(e0), z - r * math.cos(e0)), (r * math.sin(e1), z - r * math.cos(e1)), n, strip,
                      (1 - j / rings, 1 - (j + 1) / rings))

    def band(self, x, y, low, high, n, strip, rows=(1.0, 0.0)):
        """Ring of faces between two (radius, height) pairs; a radius of 0 makes triangles."""
        uv = self.sheet.uv
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            spots = [(low, a0, k, rows[0]), (low, a1, k + 1, rows[0]), (high, a1, k + 1, rows[1]), (high, a0, k, rows[1])]
            if low[0] < 1e-6:
                spots.pop(0)
            elif high[0] < 1e-6:
                spots.pop(2)
            self.face([(x + c[0] * math.cos(a), y + c[0] * math.sin(a), c[1]) for c, a, _, _ in spots],
                      [uv(strip, i / n, t) for _, _, i, t in spots])

    def tube(self, a, b, r, strip, sides=4, caps=None):
        """Bar or pipe between any two points, faces outwards; caps closes the ends."""
        a, b = np.array(a, float), np.array(b, float)
        length = np.linalg.norm(b - a)
        along = (b - a) / length
        guide = np.array([0, 0, 1.0]) if abs(along[2]) < 0.9 else np.array([0, 1.0, 0])
        u = np.cross(along, guide)
        u /= np.linalg.norm(u)
        v = np.cross(along, u)
        turn = math.pi / sides
        ring = [r * (math.cos(turn + 2 * math.pi * k / sides) * u + math.sin(turn + 2 * math.pi * k / sides) * v) for k in range(sides)]
        for k in range(sides):
            c, d = ring[k], ring[(k + 1) % sides]
            self.quad([a + c, a + d, b + d, b + c], strip, max(length, 0.2))
        if caps:
            spot = [self.sheet.uv(caps, 0.5 + 0.05 * math.cos(2 * math.pi * k / sides), 0.5 + 0.3 * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
            self.face([b + c for c in ring], spot)
            self.face([a + c for c in reversed(ring)], spot)

    def arch(self, x0, x1, eave, rise):
        """Outline of an arched roof from left to right; the middle piece is the skylight."""
        half = (5, 3, 2)[self.level]
        gap = math.radians(13)
        left = [(math.pi / 2 - gap) * i / half for i in range(half + 1)]
        angles = left + [math.pi - a for a in reversed(left)]
        xm, r = (x0 + x1) / 2, (x1 - x0) / 2
        return [(xm - r * math.cos(a), eave + rise * math.sin(a)) for a in angles]

    def vault(self, x0, y0, x1, y1, eave, rise, roof, light, front, back):
        line = self.arch(x0, x1, eave, rise)
        rep = self.fit(roof, y1 - y0, 0.2)
        for i, ((xa, za), (xb, zb)) in enumerate(zip(line, line[1:])):
            middle = i == len(line) // 2 - 1
            self.quad([(xa, y1, za), (xa, y0, za), (xb, y0, zb), (xb, y1, zb)], light if middle else roof,
                      self.fit(light, y1 - y0, 0.13) if middle else rep)
        rim = [line[0]] + line[:0:-1]
        self.poly([(x, y0, z) for x, z in rim], front, 0, (x0, x1), eave, eave + rise * 1.02, 0.5)
        rim = [line[-1]] + line[:-1]
        self.poly([(x, y1, z) for x, z in rim], back, 0, (x0, x1), eave, eave + rise * 1.02, 0.5)

    def portal(self, x0, x1, y0, y1, eave, rise, wide, strip):
        """Raised rim over the front of an arched hall."""
        inner = self.arch(x0, x1, eave, rise)
        outer = self.arch(x0 - wide, x1 + wide, eave, rise + wide)
        for (a, b), (c, d) in zip(zip(inner, inner[1:]), zip(outer, outer[1:])):
            self.quad([(a[0], y0, a[1]), (b[0], y0, b[1]), (d[0], y0, d[1]), (c[0], y0, c[1])], strip, 0.1)
            self.quad([(b[0], y1, b[1]), (a[0], y1, a[1]), (c[0], y1, c[1]), (d[0], y1, d[1])], strip, 0.1)
            self.quad([(c[0], y1, c[1]), (c[0], y0, c[1]), (d[0], y0, d[1]), (d[0], y1, d[1])], strip, 0.1)
            self.quad([(a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1])], strip, 0.1)

    def done(self):
        return [self.finish("part%d" % self.level, sharp=52)]


# ---------------------------------------------------------------- buildings

def sawtooth(sheet, level):
    p = Part(sheet, level)
    x0, x1, y0, y1, eave, rise, teeth = -0.92, 0.50, -0.50, 0.62, 0.25, 0.15, 6
    p.box(x0, y0, x1, y1, DEEP, 0.02, "concrete")
    p.box(x0, y0, x1, y1, 0.02, eave, "brickwin")
    w, lean = (x1 - x0) / teeth, 0.025
    for k in range(teeth):
        a = x0 + k * w
        b, top = a + w, eave + rise
        p.quad([(a, y1, eave), (a, y0, eave), (a + lean, y0, top), (a + lean, y1, top)], "north", p.fit("north", y1 - y0, rise))
        p.quad([(b, y0, eave), (b, y1, eave), (a + lean, y1, top), (a + lean, y0, top)], "roof", 1)
        p.poly([(a, y0, eave), (b, y0, eave), (a + lean, y0, top)], "brick", 0, (a, b), eave - 0.03, top + 0.06, 0.125)
        p.poly([(b, y1, eave), (a, y1, eave), (a + lean, y1, top)], "brick", 0, (b, a), eave - 0.03, top + 0.06, 0.125)
        if level < 2:  # pale coping on every ridge and gable: the zigzag must read from afar
            p.tube((a + lean, y0 - 0.012, top), (a + lean, y1 + 0.012, top), 0.012, "concrete", caps="concrete")
            for y in (y0, y1):
                p.tube((a + lean, y, top), (b - 0.004, y, eave + 0.004), 0.012, "concrete")
        if level == 0:
            for y in (-0.22, 0.10, 0.42):  # ridge ventilators
                m = a + 0.62 * w
                z = eave + rise * 0.38 / 0.89
                p.box(m - 0.022, y - 0.03, m + 0.022, y + 0.03, z - 0.03, z + 0.05, "accent", top="roof")
    # Loading bay: platform, shutters, canopy.
    a, b = -0.80, -0.02
    if level < 2:
        p.box(a, y0 - 0.11, b, y0, DEEP, 0.035, "concrete", top="concrete")
        p.box(a, y0 - 0.012, b, y0, 0.035, 0.150, "dock", ends="concrete")
    p.box(a - 0.02, y0 - 0.14, b + 0.02, y0, 0.150, 0.172, "accent", top="roof", below=True)
    if level == 0:
        for k in range(5):
            x = a + 0.01 + k * (b - a - 0.02) / 4
            p.tube((x, y0 - 0.125, 0.0), (x, y0 - 0.125, 0.152), 0.006, "accent")
        for x, strip in ((-0.70, "accent"), (-0.31, "white")):  # trailers backed up to the platform
            p.box(x - 0.035, y0 - 0.30, x + 0.035, y0 - 0.12, 0.012, 0.105, "concrete" if strip == "white" else strip, top="roof", below=True)
            p.box(x - 0.030, y0 - 0.36, x + 0.030, y0 - 0.31, 0.012, 0.080, "brick", top="roof", below=True)
    # Office block.
    ox0, ox1, oy0, oy1, floor = 0.53, 0.91, -0.62, 0.10, 0.115
    p.box(ox0, oy0, ox1, oy1, DEEP, 0.03, "concrete")
    p.box(ox0, oy0, ox1, oy1, 0.03, 0.03 + 3 * floor, "office", storeys=3)
    p.flat(ox0, oy0, ox1, oy1, 0.03 + 3 * floor, "concrete")
    if level < 2:
        p.box(x1 - 0.01, -0.34, ox0 + 0.01, -0.06, DEEP, 0.24, "brick", top="roof")
        p.box(0.62, oy0 - 0.012, 0.82, oy0, 0.0, 0.075, "entrance", ends="concrete")
        p.box(0.59, oy0 - 0.09, 0.85, oy0, 0.080, 0.095, "accent", top="roof", below=True)
        p.box(0.62, -0.20, 0.80, 0.02, 0.40, 0.475, "brick", top="roof")
    # Boiler house and stack.
    p.box(0.55, 0.20, 0.90, 0.62, DEEP, 0.30, "brickwin")
    p.flat(0.55, 0.20, 0.90, 0.62, 0.30, "concrete")
    cx, cy, top = 0.74, 0.44, 1.18
    if level < 2:
        p.box(cx - 0.08, cy - 0.08, cx + 0.08, cy + 0.08, 0.31, 0.40, "brick", top="concrete")
        p.drum(cx, cy, 0.40, top - 0.04, 0.062, "brick", 0.044)
        p.drum(cx, cy, top - 0.04, top, 0.046, "concrete", 0.054, cap="roof")
        for z in (0.98, 1.06):
            p.drum(cx, cy, z, z + 0.022, 0.054, "concrete")
    else:
        p.drum(cx, cy, 0.31, top, 0.066, "brick", 0.050, cap="roof")
    if level == 0:
        p.tube((0.60, 0.30, 0.31), (0.60, 0.30, 0.45), 0.022, "accent", 6, "roof")
        p.tube((0.60, 0.52, 0.31), (0.60, 0.52, 0.45), 0.022, "accent", 6, "roof")
        p.drum(0.71, -0.42, 0.40, 0.42, 0.055, "concrete")  # water tank on the office roof
        p.drum(0.71, -0.42, 0.42, 0.52, 0.065, "accent", cap="concrete")
        for x in (-0.86, -0.38, 0.10, 0.44):  # downpipes at the back
            p.tube((x, y1 + 0.008, 0.0), (x, y1 + 0.008, eave), 0.006, "accent")
    return p.done(), {"locator_chimney": (cx, cy, top)}


def heavy(sheet, level):
    p = Part(sheet, level)
    # Melting shop: the tall hall, a glazed monitor along its ridge, and a lower bay in front.
    x0, x1, y0, y1, eave, ridge = -0.91, 0.30, -0.28, 0.34, 0.44, 0.53
    p.box(x0, y0, x1, y1, DEEP, 0.06, "concrete")
    p.box(x0, y0, x1, y1, 0.06, eave, "cladwin", ends="clad", storeys=2)
    p.gabled(x0, y0, x1, y1, eave, ridge, "roof", "clad")
    m0, m1, my = x0 + 0.09, x1 - 0.09, 0.03
    p.box(m0, my - 0.10, m1, my + 0.10, 0.48, 0.59, "monitor", ends="clad")
    if level < 2:
        p.gabled(m0, my - 0.115, m1, my + 0.115, 0.59, 0.63, "roof", "clad")
    else:
        p.quad([(m0, my - 0.10, 0.59), (m1, my - 0.10, 0.59), (m1, my + 0.10, 0.59), (m0, my + 0.10, 0.59)], "roof")
    p.box(x0, -0.62, 0.12, y0, DEEP, 0.02, "concrete")
    p.box(x0, -0.62, 0.12, y0, 0.02, 0.24, "cladwin", ends="clad")
    ax, ay, bx = x0, -0.62, 0.12  # lean-to roof
    p.quad([(ax, ay, 0.24), (bx, ay, 0.24), (bx, y0, 0.33), (ax, y0, 0.33)], "rust", 1.5)
    p.poly([(bx, ay, 0.24), (bx, y0, 0.24), (bx, y0, 0.33)], "rust", 1, (ay, y0), 0.1, 0.4, 0.25)
    p.poly([(ax, y0, 0.24), (ax, ay, 0.24), (ax, y0, 0.33)], "rust", 1, (ay, y0), 0.1, 0.4, 0.25)
    if level < 2:
        for x in (-0.72, -0.28):  # doors with the glow of the furnaces
            p.box(x - 0.075, -0.632, x + 0.075, -0.62, DEEP, 0.17, "steel", top="steel")
            p.box(x - 0.055, -0.640, x + 0.055, -0.632, DEEP, 0.145, "glow", ends="steel", top="steel")
    if level == 0:
        for k in range(8):  # steel frame outside the cladding
            x = x0 + 0.02 + k * (x1 - x0 - 0.04) / 7
            p.box(x - 0.011, y1, x + 0.011, y1 + 0.02, DEEP, eave, "steel", top="steel")
            p.box(x - 0.011, y0 - 0.02, x + 0.011, y0, 0.24, eave, "steel", top="steel")
        for k in range(5):
            x = m0 + 0.12 + k * (m1 - m0 - 0.24) / 4
            p.drum(x, my, 0.60, 0.675, 0.028, "steel", cap="steel", sides=6)
        p.tube((x0, y0 - 0.01, eave), (x1, y0 - 0.01, eave), 0.012, "steel", caps="steel")
        p.tube((x0, y1 + 0.01, eave), (x1, y1 + 0.01, eave), 0.012, "steel", caps="steel")
    # Two stacks behind the hall.
    spots = {}
    for name, x, top in (("locator_chimney", -0.62, 1.22), ("locator_chimney_2", -0.16, 1.10)):
        y = 0.56
        p.drum(x, y, DEEP, top * 0.70, 0.068, "concrete", 0.052, sides=(12, 8, 5)[level])
        p.drum(x, y, top * 0.70, top, 0.052, "signal", 0.046, cap="steel", rows=2 if level < 2 else 1, sides=(12, 8, 5)[level])
        if level < 2:
            p.tube((x, y, 0.30), (x, y1 - 0.02, 0.30), 0.040, "rust", (6, 4)[level])
        spots[name] = (x, y, top)
    # Blast furnace.
    fx, fy = 0.62, -0.42
    p.box(0.42, -0.62, 0.84, -0.22, DEEP, 0.10, "concrete", top="concrete")
    if level < 2:
        p.box(0.40, -0.635, 0.60, -0.50, 0.0, 0.075, "glow", ends="steel", top="steel")
    if level < 2:
        p.drum(fx, fy, 0.10, 0.24, 0.125, "furnace")
    p.drum(fx, fy, 0.24 if level < 2 else 0.10, 0.32, 0.125, "rust" if level < 2 else "furnace", 0.150)
    p.drum(fx, fy, 0.32, 0.66, 0.150, "furnace", 0.085, rows=2 if level < 2 else 1)
    if level < 2:
        p.drum(fx, fy, 0.66, 0.78, 0.095, "steel", 0.060, cap="steel")
    else:
        p.cone(fx, fy, 0.62, 0.82, 0.130, "steel")
    if level < 2:
        for z, r in ((0.30, 0.185), (0.50, 0.165), (0.66, 0.150)):  # platforms round the shaft
            p.drum(fx, fy, z, z + 0.012, r, "pipe", cap="steel")
            p.face([(fx + r * math.cos(-2 * math.pi * k / p.round), fy + r * math.sin(-2 * math.pi * k / p.round), z)
                    for k in range(p.round)], [sheet.uv("steel", 0.5, 0.5)] * p.round)
    if level == 0:
        for a in (45, 135, 225, 315):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.tube((fx + 0.165 * c, fy + 0.165 * s, 0.10), (fx + 0.155 * c, fy + 0.155 * s, 0.67), 0.009, "steel")
        for c in (-1, 1):
            p.tube((fx + 0.055 * c, fy, 0.74), (fx + 0.055 * c, fy, 0.94), 0.016, "rust", 6)
    if level < 2:
        p.tube((fx - 0.07, fy, 0.94), (fx + 0.07, fy, 0.94), 0.026, "rust", (6, 4)[level], "rust")
    else:
        p.tube((fx, fy, 0.76), (fx, fy, 0.96), 0.045, "rust", 3, "rust")
    dx, dy = 0.86, -0.13  # downcomer to the dust catcher
    p.tube((fx + 0.05, fy, 0.94), (dx, dy, 0.44), 0.028, "rust", (6, 6, 4)[level])
    p.drum(dx, dy, 0.12 if level < 2 else DEEP, 0.38, 0.058, "furnace", sides=(10, 8, 5)[level])
    p.cone(dx, dy, 0.38, 0.49, 0.058, "rust", (10, 8, 5)[level])
    if level < 2:
        p.drum(dx, dy, DEEP, 0.12, 0.025, "steel", 0.058, sides=(10, 8)[level])
    p.tube((0.62, -0.92, 0.0), (0.62, fy - 0.06, 0.82), 0.026, "steel", (4, 4, 3)[level])  # skip hoist
    if level < 2:
        p.tube((0.62, -0.78, DEEP), (0.62, -0.78, 0.22), 0.012, "steel")
        p.box(0.565, -0.93, 0.675, -0.84, DEEP, 0.10, "concrete", top="roof")
    # Hot blast stoves in a row.
    for k in range(3):
        x = 0.46 + k * 0.165
        p.drum(x, 0.18, DEEP, 0.50, 0.066, "tank", rows=2 if level < 2 else 1, sides=(12, 8, 5)[level])
        if level < 2:
            p.dome(x, 0.18, 0.50, 0.066, 0.06, "steel")
        else:
            p.cone(x, 0.18, 0.50, 0.56, 0.066, "steel", 5)
    if level < 2:
        p.tube((0.40, 0.085, 0.16), (0.86, 0.085, 0.16), 0.024, "pipe", (6, 4)[level], "pipe")
        p.tube((fx, 0.085, 0.16), (fx, fy + 0.13, 0.20), 0.024, "pipe", (6, 4)[level])
    # Ore and coke heaps, gas holder at the back.
    p.drum(0.62, 0.62, DEEP, 0.26, 0.20, "tank", sides=(14, 9, 5)[level])
    p.cone(0.62, 0.62, 0.26, 0.31, 0.20, "tank", (14, 9, 5)[level])
    if level < 2:
        for x, y, r, h in ((0.30, -0.77, 0.11, 0.09), (0.12, -0.79, 0.09, 0.07), (0.81, -0.78, 0.08, 0.07)):
            p.cone(x, y, -0.05, h, r * 1.4, ("roof", "steel")[x < 0.2])
    return p.done(), spots


def chemical(sheet, level):
    p = Part(sheet, level)
    n = (12, 8, 5)[level]

    def column(x, y, top, r, floors):
        if level == 0:
            p.drum(x, y, DEEP, 0.10, r * 1.15, "concrete")
            p.drum(x, y, 0.10, top, r, "column", rows=max(1, round(top / 0.2)))
            p.dome(x, y, top, r, r * 0.8, "tank")
        else:
            p.drum(x, y, 0.0 if level < 2 else DEEP, top, r, "column", rows=3 - level, sides=n)
            p.cone(x, y, top, top + r * 0.7, r, "tank", n)
        if level < 2:
            for z in floors[-1:] if level else floors:
                p.drum(x, y, z, z + 0.012, r + 0.032, "pipe", cap="steel")
                if level:
                    continue
                p.face([(x + (r + 0.032) * math.cos(-2 * math.pi * k / n), y + (r + 0.032) * math.sin(-2 * math.pi * k / n), z)
                        for k in range(n)], [sheet.uv("steel", 0.5, 0.5)] * n)
        if level == 0:  # overhead line down the side
            p.tube((x + r + 0.018, y, 0.12), (x + r + 0.018, y, top + 0.02), 0.012, "pipe")
            p.tube((x, y, top + 0.06), (x + r + 0.024, y, top + 0.02), 0.012, "pipe")

    if level < 2:
        p.box(-0.86, 0.22, -0.06, 0.62, DEEP, 0.025, "concrete", top="concrete")
    column(-0.72, 0.44, 0.98, 0.066, (0.34, 0.60, 0.86))
    column(-0.50, 0.44, 0.74, 0.080, (0.30, 0.56))
    column(-0.29, 0.46, 0.86, 0.050, (0.40, 0.70))
    column(-0.13, 0.46, 0.56, 0.058, (0.36,))
    # Process heater: a steel box with a short stack of its own.
    p.box(-0.88, -0.10, -0.62, 0.10, DEEP, 0.24, "furnace", top="roof")
    if level < 2:
        p.drum(-0.75, 0.0, 0.24, 0.34, 0.085, "furnace", 0.040)
    p.drum(-0.75, 0.0, 0.34 if level < 2 else 0.24, 0.66, 0.040, "steel", 0.034, cap="steel", sides=(10, 8, 4)[level])
    # Pipe rack along the whole plant.
    ry0, ry1, rz = -0.10, 0.08, 0.17
    rack0, rack1 = -0.56, 0.90
    if level < 2:
        count = (7, 4)[level]
        for k in range(count):
            x = rack0 + 0.02 + k * (rack1 - rack0 - 0.04) / (count - 1)
            for y in (ry0, ry1):
                p.tube((x, y, DEEP), (x, y, rz + 0.055), 0.009, "steel", 4 - level)
            for z in ((rz - 0.02, rz + 0.055) if level == 0 else (rz - 0.02,)):
                p.tube((x, ry0 - 0.01, z), (x, ry1 + 0.01, z), 0.009, "steel", caps="steel")
        for k, strip in enumerate(("pipe", "tank", "rust", "pipe")):
            y = ry0 + 0.025 + k * 0.044
            p.tube((rack0, y, rz + 0.004), (rack1, y, rz + 0.004), 0.015, strip, caps=strip)
        for k, strip in enumerate(("tank", "steel")):
            y = ry0 + 0.05 + k * 0.075
            p.tube((rack0, y, rz + 0.082), (rack1, y, rz + 0.082), 0.019, strip, (6, 4)[level], strip)
    else:
        p.box(rack0, ry0, rack1, ry1, rz - 0.02, rz + 0.08, "steel", top="tank")
        for x in (rack0 + 0.08, rack1 - 0.08):
            p.tube((x, 0, DEEP), (x, 0, rz), 0.03, "steel", 3)
    if level == 0:
        for x in (-0.50, -0.29, -0.13):  # branches to the columns
            p.tube((x, 0.02, rz + 0.03), (x, 0.40, rz + 0.03), 0.013, "pipe")
        for x in (0.20, 0.62):
            p.tube((x, 0.02, rz + 0.03), (x, 0.36, rz + 0.03), 0.013, "rust")
            p.tube((x, -0.02, rz + 0.03), (x, -0.45, rz + 0.03), 0.013, "tank")
    # Tank farm behind a low wall.
    bx0, bx1, by0, by1 = 0.02, 0.91, 0.17, 0.66
    if level < 2:
        p.box(bx0, by0, bx1, by1, DEEP, 0.030, "concrete", top="concrete")
    for x, r, h in ((0.245, 0.195, 0.23), (0.685, 0.195, 0.23)):
        p.drum(x, 0.42, DEEP if level == 2 else 0.02, h, r, "tank", sides=(18, 10, 6)[level], repeat=2)
        p.cone(x, 0.42, h, h + 0.045, r, "tank", (18, 10, 6)[level])
        if level == 0:
            p.tube((x - r - 0.012, 0.42, 0.02), (x - r - 0.012, 0.42, h + 0.02), 0.010, "pipe")
    # Gas spheres on legs.
    for x in (0.34, 0.70):
        y, r, z = -0.52, 0.145, 0.215
        p.ball(x, y, z, r, "tank")
        legs = (6, 4, 0)[level]
        if level == 1:
            r *= 1.02  # fewer sides look smaller
        for k in range(legs):
            a = 2 * math.pi * (k + 0.5) / legs
            c, s = math.cos(a) * r * 0.93, math.sin(a) * r * 0.93
            p.tube((x + c, y + s, DEEP), (x + c, y + s, z + 0.02), 0.010, "steel", 4 - level)
        if level == 0:
            p.drum(x, y, z + r - 0.012, z + r + 0.012, 0.035, "pipe", cap="steel", sides=6)
        elif level == 2:
            p.drum(x, y, DEEP, z - 0.08, 0.05, "steel", sides=3)
    # Bullet tanks.
    for k in range(2 if level < 2 else 1):
        y = -0.36 - k * 0.13
        if level < 2:
            p.tube((-0.22, y, 0.085), (0.10, y, 0.085), 0.050, "tank", (10, 5)[level], "tank")
            for x in (-0.15, 0.03) if level == 0 else (-0.06,):
                p.box(x - 0.012, y - 0.04, x + 0.012, y + 0.04, DEEP, 0.055, "concrete")
        else:
            p.box(-0.22, y - 0.17, 0.10, y + 0.04, DEEP, 0.12, "tank", top="tank")
    # Control building.
    p.box(-0.86, -0.66, -0.36, -0.36, DEEP, 0.015, "concrete")
    p.box(-0.86, -0.66, -0.36, -0.36, 0.015, 0.245, "control", storeys=2)
    p.flat(-0.86, -0.66, -0.36, -0.36, 0.245, "concrete")
    if level == 0:
        p.box(-0.78, -0.56, -0.66, -0.46, 0.27, 0.32, "steel", top="roof")
        p.box(-0.66, -0.71, -0.56, -0.66, 0.085, 0.098, "concrete", top="concrete", below=True)
        p.tube((-0.42, -0.42, 0.27), (-0.42, -0.42, 0.44), 0.005, "steel")
    # Flare stack on a braced frame.
    fx, fy, top = 0.80, 0.82, 1.20
    p.drum(fx, fy, DEEP, top - 0.12, 0.022 if level < 2 else 0.060, "steel", 0.018, sides=(8, 6, 3)[level])
    p.drum(fx, fy, top - 0.30, top - 0.04 if level < 2 else top, 0.026, "signal", cap=None if level < 2 else "glow", sides=(8, 6, 3)[level])
    if level < 2:
        p.drum(fx, fy, top - 0.04, top, 0.026, "glow", 0.036, cap="glow", sides=(8, 6)[level])
    if level < 2:
        feet = [(fx + 0.085 * math.cos(a), fy + 0.085 * math.sin(a)) for a in (0.5, 0.5 + 2.094, 0.5 + 4.189)]
        for x, y in feet:
            p.tube((x, y, DEEP), (fx + (x - fx) * 0.25, fy + (y - fy) * 0.25, 0.92), 0.008, "steel", (4, 3)[level])
        if level == 0:
            for i, (z0, z1) in enumerate(((0.0, 0.3), (0.3, 0.6), (0.6, 0.88))):
                f0, f1 = 1 - 0.75 * (z0 + 0.12) / 1.04, 1 - 0.75 * (z1 + 0.12) / 1.04
                for k in range(3):
                    a, b = feet[k], feet[(k + 1) % 3]
                    p.tube((fx + (a[0] - fx) * f0, fy + (a[1] - fy) * f0, z0), (fx + (b[0] - fx) * f1, fy + (b[1] - fy) * f1, z1), 0.005, "steel", 3)
    return p.done(), {"locator_chimney": (fx, fy, top)}


def light(sheet, level):
    p = Part(sheet, level)
    # Production block.
    x0, x1, y0, y1, floor = -0.90, 0.90, -0.10, 0.70, 0.13
    top = 0.03 + 2 * floor
    p.box(x0, y0, x1, y1, DEEP, 0.03, "concrete")
    p.box(x0, y0, x1, y1, 0.03, top, "white", storeys=2)
    p.flat(x0, y0, x1, y1, top, "accent", 0.012, 0.035, "concrete")
    roof = top + 0.035
    for k in range(5):  # skylight ridges across the roof
        x = -0.72 + k * 0.30
        a, b, h = x - 0.05, x + 0.05, roof + 0.045
        if level < 2:
            p.quad([(a, 0.62, roof), (a, 0.02, roof), (x, 0.02, h), (x, 0.62, h)], "north", 1)
            p.quad([(b, 0.02, roof), (b, 0.62, roof), (x, 0.62, h), (x, 0.02, h)], "north", 1)
            p.poly([(a, 0.02, roof), (b, 0.02, roof), (x, 0.02, h)], "accent", 0, (a, b), roof, h, 0.1)
            p.poly([(b, 0.62, roof), (a, 0.62, roof), (x, 0.62, h)], "accent", 0, (a, b), roof, h, 0.1)
        else:
            p.quad([(a, 0.02, roof + 0.01), (b, 0.02, roof + 0.01), (b, 0.62, roof + 0.01), (a, 0.62, roof + 0.01)], "north", 0.2)
    # Rooftop plant.
    p.box(0.60, 0.22, 0.84, 0.58, roof, roof + 0.10, "concrete", top="roof")
    if level < 2:
        for y in (0.31, 0.49):
            p.drum(0.72, y, roof + 0.10, roof + 0.135, 0.065, "accent", cap="roof")
    if level == 0:
        for k in range(4):
            p.box(-0.60 + k * 0.30, 0.10, -0.54 + k * 0.30, 0.18, roof, roof + 0.05, "concrete", top="roof")
            p.tube((-0.57 + k * 0.30, 0.17, roof + 0.03), (-0.57 + k * 0.30, 0.52, roof + 0.03), 0.013, "concrete", caps="concrete")
    # Office front, a storey taller, with a stair tower and a canopy.
    ox0, ox1, oy0, oy1 = -0.72, 0.12, -0.44, -0.10
    otop = 0.03 + 3 * floor
    p.box(ox0, oy0, ox1, oy1 + 0.12, DEEP, 0.03, "concrete")
    p.box(ox0, oy0, ox1, oy1 + 0.12, 0.03, otop, "white", storeys=3)
    p.flat(ox0, oy0, ox1, oy1 + 0.12, otop, "accent", 0.012, 0.03, "concrete")
    p.box(ox1 - 0.14, oy0 - 0.05, ox1 + 0.03, oy0 + 0.16, DEEP, otop + 0.10, "brick", storeys=3)
    p.flat(ox1 - 0.14, oy0 - 0.05, ox1 + 0.03, oy0 + 0.16, otop + 0.10, "concrete", 0.008, 0.025)
    if level < 2:
        p.box(-0.46, oy0 - 0.014, -0.16, oy0, 0.0, 0.085, "entrance", ends="concrete")
    p.box(-0.52, oy0 - 0.17, -0.10, oy0, 0.092, 0.112, "accent", top="roof", below=True)
    if level < 2:
        for x in (-0.50, -0.31, -0.12):
            p.tube((x, oy0 - 0.155, DEEP), (x, oy0 - 0.155, 0.093), 0.007, "concrete")
    # Loading side.
    if level < 2:
        p.box(0.26, y0 - 0.014, 0.86, y0, 0.0, 0.125, "dock", ends="concrete")
    p.box(0.24, y0 - 0.12, 0.88, y0, 0.130, 0.150, "accent", top="roof", below=True)
    if level == 0:
        for x, strip in ((0.36, "accent"), (0.61, "concrete")):
            p.box(x - 0.035, y0 - 0.32, x + 0.035, y0 - 0.13, 0.012, 0.105, strip, top="roof", below=True)
            p.box(x - 0.030, y0 - 0.38, x + 0.030, y0 - 0.33, 0.012, 0.080, "brick", top="roof", below=True)
        for k in range(12):  # staff cars in two rows
            x, y = -0.74 + k % 6 * 0.095, -0.91 + k // 6 * 0.16
            strip = ("brick", "accent", "concrete", "roof", "concrete", "accent", "concrete", "brick", "concrete")[k % 9]
            if k in (4, 7):
                continue
            p.box(x - 0.018, y, x + 0.018, y + 0.09, 0.008, 0.028, strip, top=strip)
            p.box(x - 0.015, y + 0.025, x + 0.015, y + 0.07, 0.028, 0.042, "roof", top=strip)
    # Water tower.
    wx, wy = 0.74, -0.66
    if level < 2:
        for a in range(4):
            c, s = math.cos(math.pi / 4 + a * math.pi / 2), math.sin(math.pi / 4 + a * math.pi / 2)
            p.tube((wx + 0.12 * c, wy + 0.12 * s, DEEP), (wx + 0.08 * c, wy + 0.08 * s, 0.52), 0.010, "accent")
            if level == 0:
                d, e = math.cos(3 * math.pi / 4 + a * math.pi / 2), math.sin(3 * math.pi / 4 + a * math.pi / 2)
                p.tube((wx + 0.112 * c, wy + 0.112 * s, 0.02), (wx + 0.095 * d, wy + 0.095 * e, 0.28), 0.005, "accent")
                p.tube((wx + 0.095 * c, wy + 0.095 * s, 0.28), (wx + 0.081 * d, wy + 0.081 * e, 0.50), 0.005, "accent")
    p.tube((wx, wy, DEEP), (wx, wy, 0.50), 0.020 if level < 2 else 0.045, "concrete")
    p.drum(wx, wy, 0.47, 0.53, 0.035, "concrete", 0.125)
    p.drum(wx, wy, 0.53, 0.68, 0.125, "accent")
    p.drum(wx, wy, 0.68, 0.76, 0.125, "concrete", 0.015, cap="concrete")
    return p.done(), None


def vehicle(sheet, level):
    p = Part(sheet, level)
    x0, wide, y0, y1, eave, rise = -0.90, 0.525, -0.46, 0.74, 0.205, 0.20
    for k in range(3):
        a, b = x0 + k * (wide + 0.02), x0 + k * (wide + 0.02) + wide
        p.box(a, y0, b, y1, DEEP, 0.0, "concrete")
        p.side((a, y0), (b, y0), 0.0, eave, "brick")
        p.side((b, y1), (a, y1), 0.0, eave, "brickwin")
        if k == 2:
            p.side((b, y0), (b, y1), 0.0, eave, "brickwin")
        if k == 0:
            p.side((a, y1), (a, y0), 0.0, eave, "brickwin")
        p.vault(a, y0, b, y1, eave, rise, "sheet", "north", "north", "brick")
        # Sliding doors on a rail, a leaf thicker than the wall.
        p.box(a + 0.045, y0 - 0.016, b - 0.045, y0, DEEP, 0.0, "concrete")
        p.box(a + 0.045, y0 - 0.016, b - 0.045, y0, 0.0, 0.185, "hangar", ends="concrete", top="concrete")
        if level < 2:
            p.portal(a - 0.002, b + 0.002, y0 - 0.026, y0 + 0.03, eave, rise, 0.012, "concrete")
            p.box(a, y0 - 0.026, b, y0, 0.186, eave + 0.008, "accent", top="concrete", below=True)
            for c in (a, b - 0.034):
                p.box(c, y0 - 0.026, c + 0.034, y0, DEEP, 0.186, "concrete")
        if level == 0:
            for y in (-0.20, 0.14, 0.48):  # ventilators on the crown
                m = (a + b) / 2
                p.drum(m, y, eave + rise - 0.01, eave + rise + 0.035, 0.020, "concrete", sides=8)
                p.drum(m, y, eave + rise + 0.035, eave + rise + 0.055, 0.032, "roof", 0.012, cap="roof", sides=8)
            for y in (-0.05, 0.32):  # stiffening ribs over the sheets
                p.portal(a - 0.001, b + 0.001, y, y + 0.02, eave, rise, 0.006, "concrete")
    for k in (1, 2):  # valley gutters close the slit between the halls
        x = x0 + k * (wide + 0.02) - 0.02
        p.box(x - 0.005, y0 - 0.005, x + 0.025, y1 + 0.005, DEEP, eave + 0.02, "concrete", top="roof")
    # Workshops and offices along the right side, with a look-out room.
    ax, bx, top = x0 + 3 * wide + 0.04 + 0.006, 0.92, 0.03 + 2 * 0.115
    p.box(ax, -0.60, bx, 0.50, DEEP, 0.03, "concrete")
    p.box(ax, -0.60, bx, 0.50, 0.03, top, "office", storeys=2)
    p.flat(ax, -0.60, bx, 0.50, top, "concrete", 0.010)
    p.box(ax + 0.02, -0.56, bx - 0.02, -0.36, top + 0.03, top + 0.16, "brick")
    p.box(ax + 0.01, -0.57, bx - 0.01, -0.35, top + 0.16, top + 0.24, "north", below=True)
    p.flat(ax + 0.01, -0.57, bx - 0.01, -0.35, top + 0.24, "accent", 0.012, 0.022)
    if level == 0:
        p.tube((ax + 0.08, -0.42, top + 0.26), (ax + 0.08, -0.42, top + 0.42), 0.005, "concrete")
        for y in (-0.15, 0.12, 0.38):
            p.box(ax + 0.05, y - 0.04, bx - 0.05, y + 0.04, top + 0.03, top + 0.075, "accent", top="roof")
    # Apron in front of the doors.
    if level < 2:
        p.box(x0, -0.88, x0 + 3 * wide + 0.04, y0 - 0.026, DEEP, 0.012, "concrete", top="roof")
    return p.done(), None


MODELS = {
    "cwp_factory_sawtooth_01": (sawtooth, "cwp_factory_01"),
    "cwp_factory_heavy_01": (heavy, "cwp_factory_02"),
    "cwp_factory_chemical_01": (chemical, "cwp_factory_02"),
    "cwp_factory_light_01": (light, "cwp_factory_01"),
    "cwp_factory_vehicle_01": (vehicle, "cwp_factory_01"),
}


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/cwp_industry"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheets = {"cwp_factory_01": paint_masonry(), "cwp_factory_02": paint_steel()}
    for name, sheet in sheets.items():
        sheet.save(out, name)
    for name, (build, texture) in MODELS.items():
        levels = [build(sheets[texture], i) for i in range(3)]
        spots = levels[0][1]
        kit.publish(out, name, texture, [objects for objects, _ in levels], yard="factory", yard_half=1.0, world_half=1.4,
                    locators=spots, attach={key: SMOKE for key in spots} if spots else None, source="factories.py")


if __name__ == "__main__":
    main()
