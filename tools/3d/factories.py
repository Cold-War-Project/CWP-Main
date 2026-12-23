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

MODELS = {
    "cwp_factory_sawtooth_01": (kit.model("factory_sawtooth"), "cwp_factory_01"),
    "cwp_factory_heavy_01": (kit.model("factory_heavy"), "cwp_factory_02"),
    "cwp_factory_chemical_01": (kit.model("factory_chemical"), "cwp_factory_02"),
    "cwp_factory_light_01": (kit.model("factory_light"), "cwp_factory_01"),
    "cwp_factory_vehicle_01": (kit.model("factory_vehicle"), "cwp_factory_01"),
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
        if not kit.wanted(name):
            continue
        levels = [build(sheets[texture], i) for i in range(3)]
        spots = levels[0][1]
        kit.publish(out, name, texture, [objects for objects, _ in levels], yard="factory", yard_half=1.0, world_half=1.4,
                    locators=spots, attach={key: SMOKE for key in spots} if spots else None, source="factories.py")


if __name__ == "__main__":
    main()
