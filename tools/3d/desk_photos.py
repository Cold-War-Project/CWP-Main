"""Aerial reconnaissance photographs on the map table, with a pocket stereoscope, a loupe and a grease pencil.

    blender --background --factory-startup --python tools/3d/desk_photos.py -- [OUT_DIR]

It takes the place of the crumpled cloth (papermap_cloth_01). Original model and textures; the airfield and the
launch site are invented.

The table's things are drawn with FLATLIGHT: the game shows the diffuse texture as it is, without sun, gloss or
relief. So the light is part of the picture here: the photographs are painted, the scene is lit by a lamp to the
upper left, and Cycles bakes what the camera sees into the texture. The shadow on the table is a second, flat shape
with a black texture whose alpha is baked by the same lamp.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy
import numpy as np
from mathutils import Matrix, Vector

import dds
import kit
import look
import pdxblender

NAME = "cwp_desk_photos_01"
SIZE = 1024  # the baked texture
PAINT = 1024  # each photograph before baking
RED, YELLOW = (0.62, 0.075, 0.05), (0.86, 0.70, 0.22)
SUN = (0.62, -0.78)  # where shadows fall in the landscape

# The table: units of the vanilla cloth, which reaches from (-11.5, -5.9) to (18.2, 16.9) and is 3.2 high.
PIVOT, REACH, SIDE = (3.4, -15.4), 20.0, 11.4  # the fan of photographs
FAN = (27, 14, 1, -11.5, -25)  # degrees, lowest photograph first
STEP = 0.11  # one photograph above the next
# place on the baked texture in pixels: x, y from the top, width, height
SPOTS = [(0, 388, 336, 336), (340, 388, 336, 336), (680, 388, 336, 336), (0, 728, 292, 292), (516, 0, 384, 384), (0, 0, 512, 384)]
KIT_SPOTS = {"stereo": (298, 730, 290, 290), "small": (594, 730, 290, 290)}
EDGE, UNDER = (910, 10, 100, 60), (910, 90, 100, 60)  # plain patches: cut edges and backs of the prints


# ---------------------------------------------------------------- the landscape, one unit = 100 m

def noise(x, y, seed=0):
    """Smooth random values, 0 to 1, the same for the same place in every photograph."""
    ix, iy = np.floor(x), np.floor(y)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = (scatter(ix + i, iy + j, seed) for i, j in ((0, 0), (1, 0), (0, 1), (1, 1)))
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def scatter(ix, iy, seed=0):
    return np.mod(np.sin(ix * 127.1 + iy * 311.7 + seed * 74.7) * 43758.5453, 1.0)


def rough(x, y, seed=0):
    return (noise(x, y, seed) * 4 + noise(x * 2.1, y * 2.1, seed + 1) * 2 + noise(x * 4.3, y * 4.3, seed + 2)) / 7


class View:
    """One photograph: a grey picture of the landscape around a point, plus coloured pencil marks."""

    def __init__(self, x, y, wide, high=None, seed=1):
        high = high or wide
        self.w, self.h = PAINT, int(PAINT * high / wide)
        self.px = self.w / wide
        self.x0, self.y1 = x - wide / 2, y + high / 2
        self.gx = self.x0 + (np.arange(self.w)[None] + 0.5) / self.px + np.zeros((self.h, 1))
        self.gy = self.y1 - (np.arange(self.h)[:, None] + 0.5) / self.px + np.zeros((1, self.w))
        self.g = np.zeros((self.h, self.w))
        self.marks = np.zeros((self.h, self.w))
        self.ink = np.zeros((self.h, self.w, 3))
        self.wide, self.high, self.seed = wide, high, seed

    def cut(self, x0, y0, x1, y1):
        """Only the part of the picture that a shape touches is worked on."""
        a, b = int(max(0, (x0 - self.x0) * self.px - 3)), int(min(self.w, (x1 - self.x0) * self.px + 4))
        c, d = int(max(0, (self.y1 - y1) * self.px - 3)), int(min(self.h, (self.y1 - y0) * self.px + 4))
        return None if a >= b or c >= d else (slice(c, d), slice(a, b))

    def segment(self, a, b, r0, r1=None):
        r1 = r0 if r1 is None else r1
        m = max(r0, r1)
        at = self.cut(min(a[0], b[0]) - m, min(a[1], b[1]) - m, max(a[0], b[0]) + m, max(a[1], b[1]) + m)
        if at is None:
            return None, None
        x, y, dx, dy = self.gx[at] - a[0], self.gy[at] - a[1], b[0] - a[0], b[1] - a[1]
        f = np.clip((x * dx + y * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
        return at, np.clip((r0 + (r1 - r0) * f - np.hypot(x - f * dx, y - f * dy)) * self.px + 0.5, 0, 1)

    def line(self, points, wide, tone, strength=1.0):
        for a, b in zip(points, points[1:]):
            at, share = self.segment(a, b, wide / 2)
            if at:
                self.g[at] += (tone - self.g[at]) * share * strength

    def disc(self, x, y, r, tone, height=0.0, strength=1.0):
        if height:
            at, share = self.segment((x, y), (x + SUN[0] * height, y + SUN[1] * height), r)
            if at:
                self.g[at] *= 1 - 0.72 * share
        at, share = self.segment((x, y), (x, y), r)
        if at:
            self.g[at] += (tone - self.g[at]) * share * strength

    def box(self, x, y, w, h, turn, tone, height=0.0, ridge=False, strength=1.0):
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        r = math.hypot(w, h) / 2 + height
        at = self.cut(x - r, y - r, x + r, y + r)
        if at is None:
            return

        def share(ox, oy):
            dx, dy = self.gx[at] - x - ox, self.gy[at] - y - oy
            a, b = dx * c + dy * s, dy * c - dx * s
            return np.clip((w / 2 - abs(a)) * self.px + 0.5, 0, 1) * np.clip((h / 2 - abs(b)) * self.px + 0.5, 0, 1), b
        if height:
            steps = max(2, int(height * self.px / 2))
            dark = np.max([share(SUN[0] * height * i / steps, SUN[1] * height * i / steps)[0] for i in range(1, steps + 1)], 0)
            self.g[at] *= 1 - 0.75 * dark
        body, b = share(0, 0)
        shade = np.where(b > 0, 1.1, 0.78) if ridge else 1.0
        self.g[at] += (tone * shade - self.g[at]) * body * strength

    def pencil(self, points, wide, colour):
        """Grease pencil: a waxy line that skips over the gloss."""
        for a, b in zip(points, points[1:]):
            at, share = self.segment(a, b, wide / 2)
            if at:
                x, y = self.gx[at] * self.px / 5, self.gy[at] * self.px / 5
                share = share * np.clip(0.55 + 1.1 * noise(x, y, 9), 0, 0.97)
                new = share > self.marks[at]
                self.marks[at] = np.where(new, share, self.marks[at])
                self.ink[at] = np.where(new[..., None], colour, self.ink[at])

    def ring(self, x, y, rx, ry, colour, wide, start=0.6):
        """Drawn by hand: the end runs past the beginning."""
        turn = np.linspace(start, start + 2 * math.pi * 1.08, 44)
        grow = np.linspace(0.97, 1.07, 44)
        self.pencil([(x + rx * g * math.cos(t), y + ry * g * math.sin(t)) for t, g in zip(turn, grow)], wide, colour)

    def arrow(self, a, b, colour, wide):
        away = math.atan2(a[1] - b[1], a[0] - b[0])
        long = 0.32 * math.hypot(a[0] - b[0], a[1] - b[1])
        self.pencil([a, ((a[0] + b[0]) / 2 + 0.05 * (b[1] - a[1]), (a[1] + b[1]) / 2 - 0.05 * (b[0] - a[0])), b], wide, colour)
        for t in (-0.5, 0.45):
            self.pencil([b, (b[0] + long * math.cos(away + t), b[1] + long * math.sin(away + t))], wide, colour)

    def print(self, warm, contrast, border=0.036, dials=True):
        """The finished print: toned, grainy, with a white border, corner marks and a strip of instruments."""
        rng = np.random.default_rng(self.seed)
        g = np.clip(self.g, 0, 1)
        g = np.clip((g - 0.45) * contrast + 0.44, 0.02, 0.93)
        u, v = np.linspace(-1, 1, self.w)[None], np.linspace(-1, 1, self.h)[:, None]
        g = g * (1 - 0.22 * (u * u + v * v) ** 1.5 / 2.8) + rng.normal(0, 0.018, g.shape)
        rgb = np.clip(g, 0.01, 1)[..., None] ** 1.5 * np.array((1.0, 0.955, 0.86) if warm else (0.95, 0.97, 0.95))
        rgb += (self.ink - rgb) * self.marks[..., None]
        e = int(self.w * border)
        paper = np.array((0.80, 0.77, 0.68)) * (1 - 0.10 * rough(self.gx * 0.6, self.gy * 0.6, 40))[..., None]
        x, y = np.arange(self.w)[None], np.arange(self.h)[:, None]
        inside = (x >= e) & (x < self.w - e) & (y >= e) & (y < self.h - e)
        for ax, ay in ((0.5, 0), (0.5, 1), (0, 0.5), (1, 0.5)):  # the camera's marks in the middle of each side
            px, py = e + ax * (self.w - 2 * e), e + ay * (self.h - 2 * e)
            inside &= ~((abs(x - px) + abs(y - py)) < self.w * 0.016)
        rgb = np.where(inside[..., None], rgb, paper)
        if dials:  # clock, altimeter and level, photographed beside the picture: no figures that can be read
            top, tall = e, int(self.w * 0.052)
            rgb[top:top + tall, e:self.w - e] = (0.015, 0.015, 0.014)
            for i, turn in enumerate((0.7, 2.6, 4.4)):
                px, py, r = self.w * (0.70 + i * 0.075), top + tall / 2, tall * 0.40
                d = np.hypot(x - px, y - py)
                rgb[d < r] = (0.55, 0.53, 0.47)
                rgb[d < r * 0.80] = (0.07, 0.07, 0.065)
                f = np.clip((x - px) * math.cos(turn) + (y - py) * math.sin(turn), 0, r * 0.7)
                rgb[np.hypot(x - px - f * math.cos(turn), y - py - f * math.sin(turn)) < r * 0.13] = (0.6, 0.58, 0.5)
            for i in range(9):
                if i != 4:
                    rgb[top + int(tall * 0.36):top + int(tall * 0.62), int(self.w * (0.07 + i * 0.021)):int(self.w * (0.083 + i * 0.021))] = (0.42, 0.41, 0.37)
        return np.clip(rgb, 0.004, 1)


def bend(points, n=10):
    """A smooth road or river through the points."""
    p = [points[0], *points, points[-1]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(0.5 * (2 * q + (r - o) * t + (2 * o - 5 * q + 4 * r - s) * t * t + (3 * q - o - 3 * r + s) * t ** 3) for o, q, r, s in zip(a, b, c, d)))
    return [*out, points[-1]]


def country(v):
    """Fields, woods, a river, roads and a village."""
    x, y = v.gx, v.gy
    c, s = math.cos(0.32), math.sin(0.32)
    wx = x * c + y * s + 1.3 * noise(x * 0.16, y * 0.16, 3)
    wy = y * c - x * s + 1.3 * noise(x * 0.16, y * 0.16, 4)
    row = np.floor(wy / 3.4)
    along = wx / (2.6 + 3.2 * scatter(row, 5)) + scatter(row, 8) * 7
    cell = np.floor(along)
    tone = scatter(cell, row, 11)
    ploughed = np.where(scatter(cell, row, 12) > 0.5, wx, wy)
    v.g = 0.24 + 0.42 * tone + 0.022 * np.sin(ploughed * 34) * (scatter(cell, row, 13) > 0.5)
    v.g += 0.20 * (rough(x * 0.7, y * 0.7, 20) - 0.5) + 0.06 * (noise(x * 9, y * 9, 21) - 0.5)
    edge = np.minimum(abs(along - np.rint(along)) * 3.8, abs(wy / 3.4 - np.rint(wy / 3.4)) * 3.4)
    v.g *= 1 - 0.55 * np.clip((0.10 - edge) * 14, 0, 1) * (noise(x * 3, y * 3, 22) > 0.35)

    river = bend([(-30, -13), (-24, -9.5), (-19, -10.5), (-15, -13), (-11, -12), (-7, -8.8), (-2, -9.6), (2, -12.4), (7, -11.6), (11, -8.4), (16, -9), (19.5, -5.5),
                  (18.8, -1), (22, 2.5), (24, 6.5), (29, 7), (33, 10), (44, 16)], 14)
    for i, (a, b) in enumerate(zip(river, river[1:])):
        wide = 1.05 + 0.35 * math.sin(i * 0.21) + 0.2 * math.sin(i * 0.57)
        v.line([a, b], wide + 0.45, 0.58, 0.5)
    for i, (a, b) in enumerate(zip(river, river[1:])):  # water: dark, with a sheen on some reaches
        v.line([a, b], 1.05 + 0.35 * math.sin(i * 0.21) + 0.2 * math.sin(i * 0.57), 0.17 + 0.09 * math.sin(i * 0.11 + 1))
    wood = rough(x * 0.17 + 3.1, y * 0.17 + 9.4, 30) + 0.12 * (noise(x * 1.1, y * 1.1, 31) - 0.5)
    near = np.minimum(np.hypot(x / 15, y / 6.5), np.hypot((x - 31) / 5.5, (y + 7) / 5.5))  # none on the airfield or the site
    share = np.clip((wood - 0.545) * 30, 0, 1) * np.clip((near - 1) * 8, 0, 1)
    crowns = noise(x * 5.5, y * 5.5, 32)
    v.g += (0.10 + 0.17 * crowns ** 1.5 - v.g) * share

    for road, wide in (([(-34, 9), (-20, 8.2), (-6, 7.6), (6, 8.8), (17, 7.2), (25, 1), (28, -3)], 0.20), ([(3, 8.4), (1.5, 14), (4, 24)], 0.16),
                       ([(-15, 8), (-17, 0), (-16, -9), (-20, -24)], 0.16), ([(17, 7.2), (30, 12), (44, 10)], 0.16), ([(28, -3), (30, 3), (31, 12)], 0.13)):
        v.line(bend(road), wide * 1.8, 0.33, 0.5)
        v.line(bend(road), wide, 0.80)
    rails = bend([(-34, 13), (-12, 12), (8, 13.5), (24, 11), (36, -1), (37, -20)])
    v.line(rails, 0.22, 0.52)
    v.line(rails, 0.08, 0.16)
    rng = np.random.default_rng(5)
    for i in range(46):  # the village at the crossroads
        t, side = rng.uniform(-6, 7), rng.choice((-1, 1))
        px, py = (3 + t, 8.45 + side * rng.uniform(0.35, 1.5)) if i % 3 else (2.2 + side * rng.uniform(0.3, 1.0), 9 + abs(t) * 0.7)
        v.box(px, py, rng.uniform(0.22, 0.42), rng.uniform(0.15, 0.24), rng.uniform(-8, 12) + 90 * (i % 2), rng.uniform(0.5, 0.82), 0.12, True)


def plane(v, x, y, turn, size, swept=True):
    """A parked aircraft with its shadow."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))

    def at(a, b, o):
        return x + a * c - b * s + SUN[0] * o, y + a * s + b * c + SUN[1] * o
    back = 0.30 if swept else 0.03
    for o, tone, strength in ((0.10 * size, 0.08, 0.8), (0, 0.95, 1)):
        parts = [((0.5, 0), (-0.5, 0), 0.055, 0.03)]
        for side in (-1, 1):
            parts += [((0.12, 0), (0.12 - back, side * 0.48), 0.075, 0.03), ((-0.42, 0), (-0.42 - back * 0.35, side * 0.18), 0.045, 0.02)]
        for a, b, r0, r1 in parts:
            where, share = v.segment(at(*[q * size for q in a], o), at(*[q * size for q in b], o), r0 * size, r1 * size)
            if where:
                v.g[where] += (tone - v.g[where]) * share * strength


def airfield(v):
    """Two runways, a taxiway, dispersal stands, hangars, tanks and an ammunition area."""
    turn = 17
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))

    def at(a, b):
        return a * c - b * s, a * s + b * c
    a, b = v.gx * c + v.gy * s, v.gy * c - v.gx * s  # mown grass with a ragged edge
    inside = np.clip((1 - (abs(a) / 13.9) ** 5 - (abs(b) / 5.0) ** 5 + 0.7 * (rough(v.gx * 0.5, v.gy * 0.5, 60) - 0.5)) * 9, 0, 1)
    v.g += (0.41 + 0.10 * (rough(v.gx, v.gy, 61) - 0.5) + 0.018 * np.sign(np.sin(b * 9)) - v.g) * inside * 0.88
    v.line([at(-7.5, -3.9), at(6.4, 3.7)], 0.55, 0.66)
    v.line([at(-12.2, 0.6), at(12.2, 0.6)], 0.92, 0.80)
    for q in (-1, 1):  # tyre marks and the painted threshold
        v.line([at(q * 11.4, 0.6), at(q * 6.8, 0.6)], 0.30, 0.42, 0.65)
        for i in range(-3, 4):
            v.line([at(q * 11.95, 0.6 + i * 0.11), at(q * 11.55, 0.6 + i * 0.11)], 0.05, 1.0)
    for i in range(-15, 16):
        v.line([at(i * 0.62, 0.6), at(i * 0.62 + 0.3, 0.6)], 0.05, 0.98)
    v.line([at(-12.1, 0.6), at(-12.1, -1.6), at(-10, -2.1), at(10, -2.1), at(12.1, -1.6), at(12.1, 0.6)], 0.34, 0.70)
    for a in (-6, 0.5, 6.5):
        v.line([at(a, -2.1), at(a + 0.8, 0.6)], 0.30, 0.70)
    v.box(*at(1.2, -3.0), 9.4, 1.35, turn, 0.74)  # apron
    for i in range(1, 12):
        v.line([at(-3.5 + i * 0.78, -3.66), at(-3.5 + i * 0.78, -2.34)], 0.03, 0.50, 0.7)
    for i in range(5):
        v.box(*at(-2.6 + i * 1.95, -4.25), 1.45, 0.95, turn, 0.62, 0.30, True)
    v.box(*at(7.0, -3.9), 0.35, 0.35, turn, 0.9, 0.75)  # control tower
    for i in range(7):
        plane(v, *at(-2.9 + i * 1.32, -2.95), turn + 90, 1.05, i % 3 != 2)
    for i in range(8):  # dispersal: round stands behind banks of earth
        a, b = (-9.4 + i * 2.5, 2.55 + 0.35 * (i % 2))
        v.line([at(a, 0.8), at(a, b)], 0.20, 0.70)
        v.disc(*at(a, b), 0.86, 0.34)
        v.disc(*at(a, b), 0.64, 0.74)
        if i not in (2, 6):
            plane(v, *at(a, b), turn - 90, 1.0)
    for i in range(6):
        v.disc(*at(-9.2 + (i % 3) * 0.85, -3.4 - (i // 3) * 0.85), 0.30, 0.88, 0.24)
    for i in range(8):
        v.box(*at(9.0 + (i % 4) * 0.85, -3.1 - (i // 4) * 0.85), 0.46, 0.32, turn, 0.55, 0.12, True)


def launch_site(v, x=31.0, y=-7.0):
    """Three pads joined by a loop of road, gantries with long shadows, bunkers, tanks and an assembly hall."""
    v.disc(x, y, 4.3, 0.47, strength=0.75)
    v.g[:] += 0.10 * (rough(v.gx * 1.7, v.gy * 1.7, 50) - 0.5) * (np.hypot(v.gx - x, v.gy - y) < 4.6)
    for r, tone, wide in ((4.30, 0.24, 0.05), (4.12, 0.66, 0.10)):
        v.line([(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 60)], wide, tone)
    pads = [(x + 2.35 * math.cos(math.radians(t)), y + 2.35 * math.sin(math.radians(t))) for t in (150, 30, 270)]
    v.line([(x - 3, y + 4), (x - 1.0, y + 2.6), (x, y)], 0.17, 0.84)
    v.line([(x + 1.25 * math.cos(t), y + 1.25 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40)], 0.17, 0.82)
    for px, py in pads:
        v.line([(x, y), (px, py)], 0.17, 0.82)
        v.disc(px, py, 0.96, 0.33)
        v.disc(px, py, 0.80, 0.80)
        v.disc(px, py, 0.52, 0.68)
        v.disc(px, py, 0.46, 0.84)
        away = math.degrees(math.atan2(py - y, px - x))
        for q, wide, tone in ((1.02, 0.42, 0.62), (1.05, 0.24, 0.26)):  # flame trench, opening outwards
            v.box(px + q * math.cos(math.radians(away)), py + q * math.sin(math.radians(away)), 0.62, wide, away, tone)
        v.box(px, py, 0.26, 0.26, away, 0.30)
    for (px, py), ready in zip(pads, (True, True, False)):
        v.box(px - 0.20, py - 0.02, 0.17, 0.17, 0, 0.62, 1.25)
        if ready:  # a missile standing: a white dot with a long, thin shadow
            v.line([(px, py), (px + SUN[0] * 1.15, py + SUN[1] * 1.15)], 0.10, 0.07, 0.9)
            v.disc(px, py, 0.085, 1.0)
        else:  # lying on its trailer
            v.line([(px - 0.35, py + 0.36), (px + 0.45, py + 0.44)], 0.17, 0.10, 0.8)
            v.line([(px - 0.38, py + 0.42), (px + 0.42, py + 0.50)], 0.12, 0.96)
    v.disc(x, y, 0.42, 0.56, 0.16)
    v.disc(x - 0.05, y + 0.05, 0.27, 0.68)
    for a, b, turn in ((-1.95, -0.75, 20), (1.75, -0.95, -28), (0.1, 2.15, 4)):
        v.box(x + a, y + b, 0.95, 0.42, turn, 0.52, 0.20, True)
    for i in range(6):
        v.disc(x - 2.75 + (i % 3) * 0.42, y - 2.15 - (i // 3) * 0.42, 0.155, 0.92, 0.24)
    v.box(x + 2.75, y - 2.35, 1.35, 0.62, 38, 0.78, 0.34, True)
    v.line([(x + 1.25, y - 0.1), (x + 2.3, y - 1.2), (x + 2.6, y - 1.85)], 0.15, 0.80)
    v.line([(x - 1.2, y - 0.4), (x - 2.0, y - 1.7)], 0.13, 0.76)
    for i in range(7):
        t = 0.5 + i * 0.8
        v.box(x + 1.25 * math.cos(t), y + 1.25 * math.sin(t), 0.19, 0.075, math.degrees(t) + 90, 0.22 if i % 2 else 0.95, 0.05)
    v.disc(x + 0.2, y + 3.2, 0.22, 0.88, 0.30)  # radar


def scene(x, y, wide, high=None, seed=1):
    v = View(x, y, wide, high, seed)
    country(v)
    airfield(v)
    launch_site(v)
    return v


def photographs():
    """Four pictures of one flight, each a little further on, the close-up of the site and the enlargement."""
    out = []
    for k in range(4):
        v = scene(-5.5 + 10.2 * k, -2.2 + 0.5 * k, 27, seed=k + 1)
        w = 0.24
        if k == 0:
            v.ring(-9.2, -6.0, 1.9, 1.6, RED, w)
        elif k == 1:
            v.pencil([(-5.2, 6.4), (-5.2, 8.2), (-3.4, 8.2)], w, YELLOW)
            v.pencil([(-5.2, -10.2), (-5.2, -11.9), (-3.4, -11.9)], w, YELLOW)
        elif k == 2:
            v.arrow((5.2, -10.6), (7.3, -6.6), RED, w)
        else:
            v.ring(13.7, 7.3, 1.7, 1.5, YELLOW, w, 2)
        out.append(v.print(k % 2 == 0, (1.12, 0.98, 1.2, 1.05)[k]))
    v = scene(31.0, -7.1, 10.4, seed=8)
    w = 0.105
    v.ring(32.95, -5.85, 1.25, 1.15, RED, w)
    v.ring(28.9, -5.85, 1.2, 1.15, RED, w, 2.2)
    v.arrow((34.9, -2.6), (33.7, -4.4), RED, w)
    v.arrow((26.7, -11.2), (27.9, -9.9), YELLOW, w)
    v.pencil([(32.6, -8.9), (33.2, -10.4), (34.9, -10.2)], w, YELLOW)
    v.pencil([(29.3, -11.2), (30.0, -11.15)], w, RED)
    v.pencil([(29.3, -11.45), (30.2, -11.4)], w, RED)
    out.append(v.print(True, 1.35))
    v = scene(1.0, -2.6, 28, 21, seed=9)
    w = 0.20
    v.ring(-4.3, 1.4, 5.0, 1.75, RED, w, 1.0)
    v.arrow((-9.4, 6.4), (-6.9, 3.2), RED, w)
    v.ring(6.9, 5.15, 1.35, 1.2, YELLOW, w, 4)
    v.arrow((11.6, 6.6), (8.7, 5.7), YELLOW, w)
    out.append(v.print(False, 1.12, 0.026, False))
    return out


# ---------------------------------------------------------------- shapes

class Shape:
    """Faces with a material each and two places on a picture: "paint" to read from, "atlas" to bake to."""

    def __init__(self):
        self.verts, self.faces, self.mats, self.paint, self.atlas = [], [], [], [], []

    def face(self, points, mat, paint=None, atlas=None):
        first = len(self.verts)
        self.verts += [tuple(p) for p in points]
        self.faces.append(range(first, first + len(points)))
        self.mats.append(mat)
        self.paint += paint or [(0.5, 0.5)] * len(points)
        self.atlas += atlas or [(0.5, 0.5)] * len(points)

    def lathe(self, x, y, rows, sides, mats, grip=0):
        """Turned round an upright axis; rows of (radius, height) from the bottom up. grip: depth of the knurling."""
        rings = [[(x + (r - (grip if i % 2 and k in (1, 2) else 0)) * math.cos(2 * math.pi * i / sides), y + (r - (grip if i % 2 and k in (1, 2) else 0)) * math.sin(2 * math.pi * i / sides), z)
                  for i in range(sides)] for k, (r, z) in enumerate(rows)]
        for low, high, mat in zip(rings, rings[1:], mats):
            for i in range(sides):
                j = (i + 1) % sides
                self.face((low[i], low[j], high[j], high[i]), mat)

    def lens(self, x, y, z, r, bulge, sides, mat, show):
        """A domed glass; show(x, y) says which point of the photograph is seen through it."""
        rings = [[(x + q * r * math.cos(2 * math.pi * i / sides), y + q * r * math.sin(2 * math.pi * i / sides), z + bulge * (1 - q * q)) for i in range(sides)] for q in (1, 0.72, 0.38)]
        for low, high in zip(rings, rings[1:]):
            for i in range(sides):
                points = low[i], low[(i + 1) % sides], high[(i + 1) % sides], high[i]
                self.face(points, mat, [show(*p[:2]) for p in points])
        for i in range(sides):
            points = rings[-1][i], rings[-1][(i + 1) % sides], (x, y, z + bulge)
            self.face(points, mat, [show(*p[:2]) for p in points])

    def tube(self, path, radii, sides, mats, ends=True):
        path = [Vector(p) for p in path]
        rings = []
        up = None
        for i, p in enumerate(path):
            along = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            side = up - along * up.dot(along) if up else along.orthogonal()
            up = side.normalized()
            other = along.cross(up)
            rings.append([p + (up * math.cos(t) + other * math.sin(t)) * radii[i] for t in (2 * math.pi * k / sides for k in range(sides))])
        for low, high, mat in zip(rings, rings[1:], mats):
            for i in range(sides):
                j = (i + 1) % sides
                self.face((low[i], low[j], high[j], high[i]), mat)
        if ends:
            self.face(rings[0][::-1], mats[0])
            self.face(rings[-1], mats[-1])

    def prism(self, outline, z0, z1, mat, bevel=0.08):
        """A plate with a rounded upper edge."""
        cx, cy = np.mean(outline, 0)
        inner = [(x - math.copysign(bevel, x - cx), y - math.copysign(bevel, y - cy)) for x, y in outline]
        rows = [[(*p, z0) for p in outline], [(*p, z1 - bevel) for p in outline], [(*p, z1) for p in inner]]
        for low, high in zip(rows, rows[1:]):
            for i in range(len(outline)):
                j = (i + 1) % len(outline)
                self.face((low[i], low[j], high[j], high[i]), mat)
        self.face(rows[-1], mat)
        self.face(rows[0][::-1], mat)

    def object(self, name, materials, place=None, sharp=38):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        for key, data in (("atlas", self.atlas), ("paint", self.paint)):
            mesh.uv_layers.new(name=key).data.foreach_set("uv", np.array(data, np.float32).ravel())
        for m in materials:
            mesh.materials.append(m)
        mesh.polygons.foreach_set("material_index", self.mats)
        mesh.uv_layers["atlas"].active = True
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        only(obj)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.remove_doubles(threshold=1e-4)
        bpy.ops.object.mode_set(mode="OBJECT")
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=math.radians(sharp))
        if place:
            mesh.transform(place)
        return obj


def only(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def patch(spot, u, v):
    """u, v from 0 to 1, v upwards, to the baked texture's coordinates."""
    x, y, w, h = spot
    return (x + 0.5 + u * (w - 1)) / SIZE, 1 - (y + h - 0.5 - v * (h - 1)) / SIZE


def prints():
    """Where each photograph lies: middle, half size, turn, height, and which corners curl."""
    out = []
    for k, a in enumerate(FAN):
        t = math.radians(a)
        nudge = (0.25, -0.2, 0.3, -0.15, 0)[k]
        out.append((PIVOT[0] - (REACH + nudge) * math.sin(t), PIVOT[1] + (REACH + nudge) * math.cos(t), SIDE / 2, SIDE / 2, a + (1.5, -1, 0.8, -1.4, 0)[k],
                    0.06 + STEP * (k + 1), {(-1, -1): (0.30, 0.5, 0.25, 0.4, 0.3)[k], (-1, 1): (0.45, 0.2, 0.35, 0.15, 0.25)[k], (1, 1): 0.6 if k == 4 else 0, (1, -1): 0.35 if k == 4 else 0}))
    out.append((5.6, 11.6, 8.6, 6.45, 5.0, 0.06, {(1, 1): 0.6, (-1, 1): 0.35}))
    return out


def under(table, k, x, y, big=1.0, centre=None):
    """Picture coordinates of a point on the table on photograph k, enlarged about the centre of a lens."""
    cx, cy, hx, hy, turn, _, _ = table[k]
    if centre:
        x, y = centre[0] + (x - centre[0]) / big, centre[1] + (y - centre[1]) / big
    t = math.radians(-turn)
    dx, dy = x - cx, y - cy
    return (dx * math.cos(t) - dy * math.sin(t)) / hx / 2 + 0.5, (dx * math.sin(t) + dy * math.cos(t)) / hy / 2 + 0.5


def lay(shape, table, k, n=6):
    """One print: a sheet that is bent at the free corners, with cut edges and a back."""
    cx, cy, hx, hy, turn, z, curl = table[k]
    t = math.radians(turn)

    def at(i, j, down=0.0):
        u, v = i / n * 2 - 1, j / n * 2 - 1
        lift = sum(h * max(0.0, (u * a + v * b) / 2 - 0.35) ** 2 / 0.4225 for (a, b), h in curl.items())
        return cx + u * hx * math.cos(t) - v * hy * math.sin(t), cy + u * hx * math.sin(t) + v * hy * math.cos(t), z + lift - down
    for i in range(n):
        for j in range(n):
            corners = (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)
            uv = [(a / n, b / n) for a, b in corners]
            shape.face([at(*c) for c in corners], k, uv, [patch(SPOTS[k], *q) for q in uv])
            shape.face([at(*c, 0.05) for c in corners][::-1], 6, None, [patch(UNDER, 0.2 + 0.6 * a, 0.2 + 0.6 * b) for a, b in uv][::-1])
    rim = [(i, 0) for i in range(n)] + [(n, j) for j in range(n)] + [(n - i, n) for i in range(n)] + [(0, n - j) for j in range(n)]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        shape.face((at(*a, 0.05), at(*b, 0.05), at(*b), at(*a)), 6, None, [patch(EDGE, *q) for q in ((0.2, 0.2), (0.8, 0.2), (0.8, 0.8), (0.2, 0.8))])


STEREO, LOUPE = (-2.2, 4.4, 11.0), (5.96, 15.42)  # middle and turn; middle


def stereoscope(table, materials):
    """Two lenses in a plate on folding wire legs, over the pair of photographs being compared."""
    s = Shape()
    place = Matrix.Translation((STEREO[0], STEREO[1], 0)) @ Matrix.Rotation(math.radians(STEREO[2]), 4, "Z")
    z = 3.75
    half = [(4.35, -0.85), (4.35, 0.85), (3.75, 1.62), (0.75, 1.62), (0.42, 1.30)]
    nose = [(0.40, -0.55), (0.95, -1.62), (3.75, -1.62)]
    right = nose + half
    outline = right + [(-x, y) for x, y in right[::-1]]
    s.prism(outline, z, z + 0.30, 7)
    for q in (-1, 1):
        x = q * 2.12
        s.lathe(x, 0, [(1.50, z + 0.28), (1.50, z + 0.52), (1.40, z + 0.60), (1.24, z + 0.60), (1.18, z + 0.46)], 28, (8, 8, 8, 9))
        middle = place @ Vector((x, 0, 0))
        k = 0 if q < 0 else 1

        def show(a, b):
            p = place @ Vector((a, b, 0))
            return under(table, k, p.x, p.y, 1.9, (middle.x, middle.y))
        s.lens(x, 0, z + 0.44, 1.20, 0.22, 24, k, show)
        for y in (-0.95, 0.95):  # hinges
            s.tube([(q * 4.12, y - 0.24, z + 0.36), (q * 4.12, y + 0.24, z + 0.36)], [0.15] * 2, 8, (8,))
        floor = 0.62
        leg = [(q * 4.12, -0.95, z + 0.34), (q * 4.30, -1.02, z - 0.1), (q * 4.78, -1.30, floor + 0.35), (q * 4.84, -1.22, floor + 0.08), (q * 4.85, -0.95, floor),
               (q * 4.85, 0.95, floor), (q * 4.84, 1.22, floor + 0.08), (q * 4.78, 1.30, floor + 0.35), (q * 4.30, 1.02, z - 0.1), (q * 4.12, 0.95, z + 0.34)]
        s.tube(leg, [0.10] * len(leg), 7, (8,) * 9)
    s.lathe(0, 0.35, [(0.24, z + 0.26), (0.24, z + 0.40), (0.16, z + 0.45), (0.01, z + 0.45)], 12, (8, 8, 8))  # screw of the bridge
    return s.object("stereo", materials, place)


def small_things(table, materials):
    """The loupe on the enlargement and the red pencil on the table's edge of the close-up."""
    s = Shape()
    x, y = LOUPE
    z = 0.12
    s.lathe(x, y, [(1.42, z), (1.42, z + 0.10), (1.30, z + 1.05)], 28, (10, 10))
    s.lathe(x, y, [(1.34, z + 1.0), (1.52, z + 1.08), (1.52, z + 1.72), (1.42, z + 1.84), (1.22, z + 1.84), (1.12, z + 1.66)], 36, (7, 7, 7, 8, 7), grip=0.05)
    s.lens(x, y, z + 1.64, 1.15, 0.26, 24, 5, lambda a, b: under(table, 5, a, b, 2.2, LOUPE))
    a, b = Vector((5.2, -5.35, 0.36)), Vector((15.0, -3.35, 1.02))  # it leans on the photographs
    marks = (0, 0.07, 0.075, 0.85, 0.855, 0.92, 0.965, 1)
    radii = (0.27, 0.29, 0.29, 0.29, 0.27, 0.24, 0.13, 0.06)
    s.tube([a.lerp(b, f) for f in marks], radii, 12, (12, 12, 11, 11, 13, 13, 12))
    return s.object("small", materials)


def unfold(obj, spot):
    """Give every face of a thing its own place in a square of the baked texture."""
    only(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.012, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    layer = obj.data.uv_layers["atlas"].data
    uv = np.zeros(len(layer) * 2, np.float32)
    layer.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    uv = (uv - uv.min(0)) / (uv.max(0) - uv.min(0)).max()
    layer.foreach_set("uv", np.array([patch(spot, *q) for q in uv], np.float32).ravel())


# ---------------------------------------------------------------- light

def material(name, colour, rough=0.5, metal=0.0, spec=0.4, picture=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Specular IOR Level"].default_value = spec
    if picture is not None:
        image = bpy.data.images.new(name, picture.shape[1], picture.shape[0], float_buffer=True)
        image.colorspace_settings.name = "Non-Color"  # painted in linear light
        image.pixels.foreach_set(np.concatenate([picture, np.ones((*picture.shape[:2], 1))], -1)[::-1].astype(np.float32).ravel())
        read, where = nodes.new("ShaderNodeTexImage"), nodes.new("ShaderNodeUVMap")
        read.image, where.uv_map = image, "paint"
        links.new(where.outputs[0], read.inputs[0])
        links.new(read.outputs[0], shader.inputs["Base Color"])
    target = nodes.new("ShaderNodeTexImage")  # the bake goes to the active picture node
    target.name = "target"
    nodes.active = target
    return mat


def lamp():
    """A shaded lamp to the upper left, a weaker window behind it, and a dim room."""
    scene = bpy.context.scene
    world = bpy.data.worlds.new("room")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.52, 0.50, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    scene.world = world
    for where, size, power, colour in (((-24, 34, 44), 11, 30000, (1, 0.90, 0.74)), ((30, 30, 40), 16, 4500, (0.80, 0.90, 1))):
        light = bpy.data.lights.new("lamp", "AREA")
        light.size, light.energy, light.color = size, power, colour
        obj = bpy.data.objects.new("lamp", light)
        obj.location = where
        obj.rotation_euler = (Vector((3.4, 5.5, 0)) - Vector(where)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(obj)
    cam = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))  # gloss is baked as seen from the player's place
    cam.location = (3.4, -15, 110)
    cam.rotation_euler = (Vector((3.4, 5.5, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam


def bake(obj, size, samples):
    """Everything the eye sees on the object, in linear light, first row at the top."""
    scene = bpy.context.scene
    image = bpy.data.images.new("bake", size, size, float_buffer=True)
    image.colorspace_settings.name = "Non-Color"
    for mat in obj.data.materials:
        mat.node_tree.nodes["target"].image = image
        mat.node_tree.nodes.active = mat.node_tree.nodes["target"]
    only(obj)
    scene.cycles.samples = samples
    scene.render.bake.view_from = "ACTIVE_CAMERA"
    go = lambda: bpy.ops.object.bake(type="COMBINED", margin=4, margin_type="EXTEND", use_clear=True)
    try:
        go()
    except RuntimeError:  # the card's memory is full
        scene.cycles.device = "CPU"
        go()
    data = np.zeros(size * size * 4, np.float32)
    image.pixels.foreach_get(data)
    return data.reshape(size, size, 4)[::-1, :, :3].astype(np.float64)


def screen(linear):
    linear = np.clip(linear, 0, 1)
    return 255 * np.where(linear < 0.0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - 0.055)


def soften(a, r):
    for axis in (0, 1):
        for _ in range(2):
            a = sum(np.roll(a, i, axis) for i in range(-r, r + 1)) / (2 * r + 1)
    return a


# ---------------------------------------------------------------- files

SETTING = """	meshsettings = {{
		name = "{shape}"
		index = 0
		texture_diffuse = "{folder}{texture}.dds"
		texture_normal = "{normal}.dds"
		texture_specular = "noproperties.dds"
		shader = "{shader}"
		additional_shader_defines = {{ "FLATLIGHT" }}
	}}
"""


def asset(mesh, entity, folder=""):
    text = "# Cold War Project: generated by tools/3d/desk_photos.py\n\npdxmesh = {\n\tname = \"%s\"\n\tfile = \"%s%s.mesh\"\n\n" % (mesh, folder, NAME)
    text += SETTING.format(shape="photosShape", folder=folder, texture=NAME + "_diffuse", normal="nonormal", shader="standard") + "\n"
    text += SETTING.format(shape="photos_shadowShape", folder=folder, texture=NAME + "_shadow_diffuse", normal="nonormal", shader="standard_alpha_blend")
    return (text + "}\n\nentity = {\n\tname = \"%s\"\n\tpdxmesh = \"%s\"\n}\n" % (entity, mesh)).encode("utf-8")


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/papermap/cwp_desk"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    look.graphics_card(scene)

    materials = [material("print%d" % k, (1, 1, 1), 0.34, 0, 0.35, picture) for k, picture in enumerate(photographs())]
    materials += [material("paper", (0.62, 0.59, 0.52)), material("enamel", (0.035, 0.045, 0.042), 0.42), material("chrome", (0.62, 0.61, 0.58), 0.24, 1.0),
                  material("dark", (0.02, 0.02, 0.02), 0.5), material("acrylic", (0.42, 0.45, 0.44), 0.12, 0, 0.6), material("lacquer", (0.42, 0.035, 0.025), 0.28),
                  material("wax", (0.33, 0.03, 0.025), 0.55), material("wrapper", (0.62, 0.52, 0.36), 0.7)]
    table = prints()
    sheets = Shape()
    for k in (5, 0, 1, 2, 3, 4):
        lay(sheets, table, k)
    body = sheets.object("photos", materials)
    others = [stereoscope(table, materials), small_things(table, materials)]
    for obj, key in zip(others, ("stereo", "small")):
        unfold(obj, KIT_SPOTS[key])
    only(body)
    for obj in others:
        obj.select_set(True)
    bpy.ops.object.join()
    body.data.uv_layers["atlas"].active = True

    lamp()
    x0, y0, x1, y1 = -16.0, -9.0, 23.0, 21.5  # the shadow's sheet
    ground = Shape()
    ground.face([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], 0, None, [(0, 0), (1, 0), (1, 1), (0, 1)])
    white = material("table", (0.16, 0.12, 0.09), 1, 0, 0)
    floor = ground.object("shadow", [white])

    light = bake(body, SIZE, 320)
    light *= 0.60 / 0.80 / 1.02  # brings the prints' white border to vanilla's letter paper, a little brighter
    picture = screen(light)
    picture += 0.45 * (picture - soften(picture, 1))  # baking softens the fine lines a little
    rng = np.random.default_rng(3)
    for (x, y, w, h), colour in ((EDGE, (150, 142, 124)), (UNDER, (62, 57, 50))):
        picture[y - 6:y + h + 6, x - 6:x + w + 6] = np.array(colour) + rng.normal(0, 3, (h + 12, w + 12, 1))
    dds.save(out / (NAME + "_diffuse.dds"), picture, "DXT1")

    covered = bake(floor, 512, 256).mean(-1)
    body.hide_render = True
    free = bake(floor, 512, 64).mean(-1)
    body.hide_render = False
    alpha = np.clip(1 - soften(covered, 2) / np.maximum(soften(free, 2), 1e-4), 0, 1)
    u = np.linspace(0, 1, 512)
    fade = np.clip(np.minimum(u, 1 - u) * 14, 0, 1)
    alpha = np.clip(alpha - 0.025, 0, 0.74) * fade[None] * fade[:, None]  # vanilla's shadows stop at 0.7
    shadow = np.zeros((512, 512, 4))
    shadow[..., 3] = 255 * alpha
    dds.save(out / (NAME + "_shadow_diffuse.dds"), shadow, "DXT5")

    nothing = ("nonormal.dds", "noproperties.dds")
    pdxblender.export_shapes(out / (NAME + ".mesh"), [
        ("photosShape", 0, [body], (NAME + "_diffuse.dds", *nothing), "standard"),
        ("photos_shadowShape", 0, [floor], (NAME + "_shadow_diffuse.dds", *nothing), "standard_alpha_blend")], [0.0])
    (out / (NAME + ".asset")).write_bytes(asset(NAME + "_mesh", NAME + "_entity"))
    pos = np.array([v.co for v in body.data.vertices])
    print("reach", pos.min(0).round(2), pos.max(0).round(2))


if __name__ == "__main__":
    main()
