"""Slide rule, protractor, two pencils and an eraser on squared paper: a set of drawing tools for the map table.

    blender --background --factory-startup --python tools/3d/desk_sliderule.py -- [OUT_DIR]

Takes the place of vanilla's brass divider, which lies beside the paper map when the player zooms far out. OUT_DIR
(gfx/models/papermap/cwp_desk) gets the mesh and two textures; the .asset, a same-name overwrite of vanilla's, goes
into the folder above it.

The things on the table are drawn with FLATLIGHT: the shader puts the diffuse texture on the screen as it is, with no
sun, no normal map and no gloss. So every face has texels of its own, and light, shadow and shine are baked into them
here with Cycles. Clear plastic, the glass of the cursor and the soft shadow on the table are alpha blended shapes, as
the glass and the shadow of vanilla's compass are. They share one texture.

Space: x right, y up on the screen, z towards the player; one unit is about 1.8 cm of the real thing.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy
import numpy as np

import dds
import kit
import pdxblender

NAME = "cwp_desk_sliderule_01"
VANILLA = "papermap_object_divider"
SIZE = 1024
GROUND = 0.0405  # height of vanilla's shadow
SHADOW = (-9.7, -9.2, 12.8, 13.3)  # square of table that the shadow picture covers
BRIGHT = 0.52  # paper in sunlight: vanilla's letter is no lighter than 148 of 255
INK, RED = (34, 33, 36), (158, 34, 26)

RULE, HALF, SLID = ((1.45, 5.45, 0.08), -18), 8.1, 1.5  # place and turn; half its length; how far the slide is drawn out
PAPER = ((-1.7, -0.9, 0.075), 7)
PROTRACTOR = ((-1.75, -3.35, 0.085), 14)
RADIUS, WINDOW, BASE = 4.1, 2.0, 0.62
THICK = 0.12


# ---------------------------------------------------------------- painting

class Picture:
    """Colour, alpha, roughness and metalness of one texture, cut into charts."""

    def __init__(self, seed):
        self.colour = np.full((SIZE, SIZE, 3), 60.0)
        self.alpha, self.rough, self.metal = np.zeros((SIZE, SIZE)), np.full((SIZE, SIZE), 0.6), np.zeros((SIZE, SIZE))
        self.rng = np.random.default_rng(seed)

    def chart(self, x, y, w, h):
        return Chart(self, x, y, w, h)


class Chart:
    """A rectangle of texels. x runs right and y down, both in texels from its corner."""

    def __init__(self, picture, x, y, w, h):
        self.picture, self.x, self.y, self.w, self.h, self.rng = picture, x, y, w, h, picture.rng
        view = slice(y, y + h), slice(x, x + w)
        self.colour, self.alpha, self.rough, self.metal = (a[view] for a in (picture.colour, picture.alpha, picture.rough, picture.metal))
        self.down, self.across = np.mgrid[0:h, 0:w] + 0.5

    def uv(self, x, y):
        return (self.x + x) / SIZE, 1 - (self.y + y) / SIZE

    def fill(self, x0, y0, x1, y1, colour, rough=None, metal=None, share=1.0):
        a, b, c, d = (int(round(min(max(v, 0), top))) for v, top in ((x0, self.w), (x1, self.w), (y0, self.h), (y1, self.h)))
        self.colour[c:d, a:b] += (np.array(colour, float) - self.colour[c:d, a:b]) * share
        if rough is not None:
            self.rough[c:d, a:b] = rough
        if metal is not None:
            self.metal[c:d, a:b] = metal

    def blend(self, share, colour, alpha=None):
        """Lay a colour over the chart by a map of shares; alpha is the opacity that goes with it."""
        self.colour += (np.array(colour, float) - self.colour) * share[..., None]
        if alpha is not None:
            self.alpha += (np.maximum(self.alpha, alpha) - self.alpha) * share

    def line(self, points, wide, colour, share=1.0, alpha=None):
        """A smooth line through points in texels."""
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            x0, x1 = (int(min(max(v, 0), self.w)) for v in (min(ax, bx) - wide - 1, max(ax, bx) + wide + 2))
            y0, y1 = (int(min(max(v, 0), self.h)) for v in (min(ay, by) - wide - 1, max(ay, by) + wide + 2))
            box = slice(y0, y1), slice(x0, x1)
            px, py, dx, dy = self.across[box] - ax, self.down[box] - ay, bx - ax, by - ay
            f = np.clip((px * dx + py * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
            near = np.clip(wide / 2 - np.hypot(px - f * dx, py - f * dy) + 0.5, 0, 1) * min(wide, 1) * share
            self.colour[box] += (np.array(colour, float) - self.colour[box]) * near[..., None]
            if alpha is not None:
                self.alpha[box] += (np.maximum(self.alpha[box], alpha) - self.alpha[box]) * near

    def figure(self, x, y, tall, colour, turn=0.0, alpha=None, share=0.85):
        """A mark the size of a numeral that is none: it reads as figures from afar and cannot be read close up."""
        spots = [(0, -0.5), (0.45, -0.25), (0.05, 0), (0.5, 0.2), (0.1, 0.5), (-0.2, 0.3), (-0.15, -0.3)]
        order = self.rng.choice(len(spots), 4, replace=False)
        c, s = math.cos(turn), math.sin(turn)
        self.line([(x + tall * (c * spots[i][0] - s * spots[i][1]), y + tall * (s * spots[i][0] + c * spots[i][1])) for i in order],
                  max(tall * 0.14, 1.0), colour, share, alpha)

    def cloud(self, cells):
        """Soft random field, -1 to 1, with about so many cells across."""
        total = np.zeros((self.h, self.w))
        for octave in range(3):
            n = cells * 2 ** octave
            m = max(int(n * self.h / self.w), 1)
            grid = self.rng.uniform(-1, 1, (m + 2, n + 2))
            fx, fy = self.across / self.w * n, self.down / self.h * m
            i, j = fx.astype(int), fy.astype(int)
            u, v = (q * q * (3 - 2 * q) for q in (fx - i, fy - j))
            total += ((grid[j, i] * (1 - u) + grid[j, i + 1] * u) * (1 - v) + (grid[j + 1, i] * (1 - u) + grid[j + 1, i + 1] * u) * v) / 2 ** octave
        return total / 1.75

    def scrawl(self, x, y, long, tall, colour, share=0.75):
        """A line of handwriting that says nothing."""
        points, at = [], 0.0
        while at < long:
            lean = tall * self.rng.uniform(0.35, 1.0) * (1.5 if self.rng.random() < 0.15 else 1)
            wide = tall * self.rng.uniform(0.25, 0.5)
            points += [(x + at + wide * f + 0.25 * lean * math.sin(6.28 * f), y - lean * 0.5 * (1 - math.cos(6.28 * f))) for f in np.linspace(0, 1, 9)]
            at += wide
            if self.rng.random() < 0.22:  # between two words
                self.line(points, 1.3, colour, share)
                points, at = [], at + tall * 0.7
        self.line(points, 1.3, colour, share)

    def wear(self, cells, amount, grain=0.0, even=1.0):
        self.colour *= (1 + even * amount * self.cloud(cells) + self.rng.normal(0, grain, (self.h, self.w)))[..., None]


# ---------------------------------------------------------------- geometry

class Thing:
    """Collects faces in its own space, then stands them where the thing lies."""

    def __init__(self, place=((0, 0, 0), 0), tilt=0.0):
        (self.at, turn), self.tilt = place, tilt
        self.c, self.s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        self.verts, self.faces, self.uvs = [], [], []

    def put(self, p):
        x, y, z = p
        return self.at[0] + self.c * x - self.s * y, self.at[1] + self.s * x + self.c * y, self.at[2] + z + self.tilt * x

    def face(self, points, uvs):
        """Anticlockwise seen from outside."""
        base = len(self.verts)
        self.verts += [self.put(p) for p in points]
        self.faces.append(tuple(range(base, base + len(points))))
        self.uvs += uvs

    def loft(self, rings, chart, xs, ys):
        """Skin between rings of points, which run clockwise seen from the end that x comes from.
        xs is the texel column of each ring, ys the texel row of each point."""
        for i in range(len(rings) - 1):
            for k in range(len(rings[i]) - 1):
                self.face([rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k]],
                          [chart.uv(xs[i], ys[k]), chart.uv(xs[i], ys[k + 1]), chart.uv(xs[i + 1], ys[k + 1]), chart.uv(xs[i + 1], ys[k])])

    def flat(self, points, chart, uvs):
        self.face(points, [chart.uv(*q) for q in uvs])

    def finish(self, name, sharp=35):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        layer = mesh.uv_layers.new(name="u0")
        for loop, uv in zip(layer.data, self.uvs):
            loop.uv = uv
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.remove_doubles(threshold=1e-5)
        bpy.ops.object.mode_set(mode="OBJECT")
        obj.select_set(False)
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=math.radians(sharp))
        return obj


def run(points, weights):
    """Rows for a cross-section: weights are the texels that each side of it gets."""
    return list(np.concatenate([[0], np.cumsum(weights)]))


# ---------------------------------------------------------------- slide rule

WOOD, CREAM = (112, 62, 34), (226, 214, 182)
# Cross-sections, from the far edge over the top to the near edge: (across, height), and texels for each side.
STOCK = [(0.98, 0.0), (0.98, 0.50), (0.94, 0.54), (0.33, 0.54), (0.30, 0.51), (0.30, 0.24),
         (-0.30, 0.24), (-0.30, 0.51), (-0.33, 0.54), (-0.94, 0.54), (-0.98, 0.50), (-0.98, 0.0)]
STOCK_ROWS = run(STOCK, [17, 4, 72, 4, 4, 10, 4, 4, 72, 4, 17])
SLIDE = [(0.285, 0.16), (0.285, 0.49), (0.262, 0.515), (-0.262, 0.515), (-0.285, 0.49), (-0.285, 0.16)]
SLIDE_ROWS = run(SLIDE, [5, 3, 62, 3, 5])
PER = SIZE / (HALF + 0.03)  # texels to a unit along the rule; each half of the rule is as long as the texture is wide


def graduate(charts, start, long, y0, tall, decades, down, colour=INK, back=False):
    """A logarithmic scale. y0 is the row of its base line; down is 1 if the marks grow down from it, -1 if up."""
    marks = {}
    for d in range(decades):
        for n in range(1, 10):
            step = {1: 50, 2: 20}.get(n if n < 5 else 5, 20 if n < 5 else 10) if decades == 1 else 20 if n < 3 else 10 if n < 6 else 5
            for k in range(step):
                size = 1.0 if k == 0 else 0.78 if 2 * k == step else 0.6 if step >= 20 and k % (step // 10) == 0 else 0.42
                marks[(d + math.log10(n + k / step)) / decades] = size
    marks[1.0] = 1.0
    for f, size in marks.items():
        s = start + long * (1 - f if back else f)
        for chart, left in charts:
            x = (s - left) * PER
            if -3 < x < chart.w + 3:
                chart.line([(x, y0), (x, y0 + down * tall * size)], 2.0 if size == 1 else 1.35, colour)
                if size == 1 and 8 < x < chart.w - 8:
                    chart.figure(x + 7, y0 + down * tall * 1.05, 9.5, colour, share=1)


def slide_rule(sheet):
    stock = [(sheet.chart(0, 0, SIZE, 214), -HALF), (sheet.chart(0, 294, SIZE, 214), 0.0)]
    slide = [(sheet.chart(0, 215, SIZE, 78), -HALF), (sheet.chart(0, 509, SIZE, 78), 0.0)]
    r = STOCK_ROWS
    joint = lambda chart, left: np.clip((SIZE - chart.across if left < 0 else chart.across) / 90, 0, 1)  # stains fade out where the halves meet
    for chart, left in stock:
        chart.fill(0, 0, SIZE, 214, WOOD, 0.45)
        chart.colour *= (1 + 0.16 * np.sin(chart.down * 1.7 + 5 * chart.cloud(3) * joint(chart, left)))[..., None]
        for a, b in ((r[1] + 2, r[4]), (r[7], r[10] - 2)):  # celluloid glued on mahogany
            chart.fill(0, a, SIZE, b, CREAM, 0.28)
        chart.fill(0, r[4], SIZE, r[7], (92, 54, 32), 0.7)
        for y in (r[2] + 1, r[3] - 1, r[8] + 1, r[9] - 1):
            chart.line([(0, y), (SIZE, y)], 1, (150, 132, 100), 0.6)
        chart.wear(7, 0.05, 0.008, joint(chart, left))
    for chart, left in slide:
        chart.fill(0, 0, SIZE, 78, WOOD, 0.45)
        chart.fill(0, SLIDE_ROWS[1], SIZE, SLIDE_ROWS[4], CREAM, 0.28)
        chart.wear(6, 0.05, 0.008, joint(chart, left))
    first, long = -7.55, 15.1
    graduate(stock, first, long, r[2] + 4, 15, 3, 1)  # cubes
    graduate(stock, first, long, r[3] - 1, 20, 2, -1)  # squares
    graduate(stock, first, long, r[8] + 1, 21, 1, 1)
    for f in range(0, 501):  # logarithms, an even scale
        for chart, left in stock:
            x = (first + long * f / 500 - left) * PER
            if 0 < x < SIZE and f % 2 == 0:
                tall = 14 if f % 50 == 0 else 10 if f % 10 == 0 else 6
                chart.line([(x, r[9] - 4), (x, r[9] - 4 - tall)], 1.2 if f % 50 == 0 else 1, INK, 0.85)
                if f % 50 == 0 and 8 < x < SIZE - 8:
                    chart.figure(x + 7, r[9] - 20, 9.5, INK, share=1)
    q = SLIDE_ROWS
    graduate(slide, first, long, q[2] + 1, 18, 2, 1)
    graduate(slide, first, long, (q[2] + q[3]) / 2 - 3, 13, 1, 1, RED, True)  # reciprocals run backwards, in red
    graduate(slide, first, long, q[3] - 1, 18, 1, -1)
    for charts, rows in ((stock, (r[2] + 14, r[3] - 14, r[8] + 14, r[9] - 12)), (slide, (q[2] + 12, q[2] + 32, q[3] - 12))):
        for chart, left in charts:
            for s in (-7.85, 7.8):  # the letters of the scales
                x = (s - left) * PER
                if 0 < x < SIZE:
                    for y in rows:
                        chart.figure(x, y, 9, INK)
    for chart, left in stock:  # brass pins at the ends
        for s in (-HALF + 0.13, HALF - 0.13):
            x = (s - left) * PER
            if 0 < x < SIZE:
                for y in ((r[2] + r[3]) / 2, (r[8] + r[9]) / 2):
                    chart.blend(np.clip(4.5 - np.hypot(chart.across - x, chart.down - y), 0, 1), (92, 70, 36))
                    chart.blend(np.clip(3.4 - np.hypot(chart.across - x, chart.down - y), 0, 1), (196, 160, 88))

    t = Thing(RULE)
    for shape, rows, charts, shift in ((STOCK, STOCK_ROWS, stock, 0), (SLIDE, SLIDE_ROWS, slide, SLID)):
        for chart, left in charts:
            t.loft([[(s + shift, y, z) for y, z in shape] for s in (left, left + HALF)], chart, (0, HALF * PER), rows)
    # Ends: bare wood under a cream edge.
    for k, (shape, shift) in enumerate((((STOCK[:6] + [(0.30, 0.0)]), 0), ([(-0.30, 0.0)] + STOCK[6:], 0),
                                        ([(0.30, 0.0), (0.30, 0.24), (-0.30, 0.24), (-0.30, 0.0)], 0), (SLIDE, SLID))):
        chart = sheet.chart(436 + 64 * k, 800, 60, 44)
        chart.fill(0, 0, 60, 44, WOOD, 0.6)
        chart.colour *= (1 + 0.2 * np.sin(chart.down * 1.3 + chart.across * 0.35))[..., None]
        middle = (max(p[0] for p in shape) + min(p[0] for p in shape)) / 2
        if k != 2:
            chart.fill(0, 2 + (0.54 - shape[2][1]) * 70, 60, 7, CREAM, 0.3)
        uvs = [(30 + (y - middle) * 70, 2 + (0.54 - z) * 70) for y, z in shape]
        t.flat([(-HALF + shift, y, z) for y, z in shape][::-1], chart, uvs[::-1])
        t.flat([(HALF + shift, y, z) for y, z in shape], chart, uvs)

    # The cursor: a sprung metal frame that runs along the edges; its glass is one of the clear parts.
    rail = [(1.06, 0.04), (1.06, 0.62), (1.02, 0.66), (0.80, 0.66), (0.77, 0.63), (0.77, 0.545)]
    rows = run(rail, [16, 4, 22, 4, 5])
    for side in (1, -1):
        chart = sheet.chart(436 + 160 * (side < 0), 850, 156, 52)
        metal(chart)
        for x in (18, 138):  # screws
            away = np.hypot(chart.across - x, chart.down - 31)
            chart.blend(np.clip(8.5 - away, 0, 1), (70, 70, 72))
            chart.blend(np.clip(7 - away, 0, 1), (206, 204, 196))
            chart.line([(x - 5, 28), (x + 5, 34)], 1.8, (52, 50, 50))
        rings = [[(CURSOR + s, side * y, z) for y, z in rail] for s in (-0.95, 0.95)]
        t.loft(rings if side > 0 else rings[::-1], chart, (2, 154), rows)
        for ring, s in zip(rings, (-1, 1)):
            t.flat(ring[::int(s * side)], chart, [(6 + 5 * i, 44 + 3 * (i % 2)) for i in range(6)])
    for k, s in enumerate((-0.88, 0.88)):
        chart = sheet.chart(756, 850 + 27 * k, 160, 25)
        metal(chart)
        bar = [(-0.07, 0.545), (-0.07, 0.63), (-0.045, 0.655), (0.045, 0.655), (0.07, 0.63), (0.07, 0.545)]
        t.loft([[(CURSOR + s + x, y, z) for x, z in bar] for y in (-0.78, 0.78)], chart, (2, 158), run(bar, [4, 3, 9, 3, 4]))
    return t.finish("rule")


CURSOR = 2.9


def metal(chart):
    chart.fill(0, 0, chart.w, chart.h, (190, 188, 180), 0.32, 1.0)
    chart.colour *= (1 + 0.05 * chart.rng.normal(0, 1, (chart.h, 1)))[..., None]  # brushed along its length
    chart.wear(5, 0.10)


# ---------------------------------------------------------------- paper, pencils, eraser

def paper(sheet):
    wide, tall, per = 8.6, 9.0, 47.5
    chart = sheet.chart(0, 592, 412, 431)
    chart.fill(0, 0, chart.w, chart.h, (214, 206, 180), 0.85)
    for k in range(0, 45):
        at = 2 + k * 0.25 * per
        for points in ([(at, 0), (at, chart.h)], [(0, at), (chart.w, at)]):
            chart.line(points, 1.4 if k % 4 == 0 else 1, (108, 138, 142), 0.75 if k % 4 == 0 else 0.42)
    lead = (52, 52, 58)
    # Two trajectories over a base line, the kind of thing the tools are for.
    chart.line([(40, 392), (384, 388)], 1.8, lead, 0.85)
    chart.line([(58, 410), (56, 150)], 1.8, lead, 0.85)
    for reach, high, share in ((300, 205, 0.9), (232, 236, 0.6)):
        chart.line([(58 + reach * f, 391 - 4 * high * f * (1 - f)) for f in np.linspace(0, 1, 40)], 1.9, lead, share)
    chart.line([(208, 390), (208, 186)], 1.3, RED, 0.8)
    for x, y in ((208, 186), (174, 155), (358, 389)):
        chart.line([(x + 6 * math.cos(a), y + 6 * math.sin(a)) for a in np.linspace(0, 6.3, 14)], 1.6, RED, 0.9)
    for row in range(4):  # working, unreadable
        chart.scrawl(280, 62 + 21 * row, chart.rng.uniform(70, 112), 10, lead)
    chart.line([(276, 136), (392, 132)], 1.5, lead, 0.8)
    chart.scrawl(306, 153, 70, 12, lead)
    chart.scrawl(34, 44, 130, 14, lead)
    chart.line([(32, 51), (176, 48)], 1.5, RED, 0.8)
    chart.wear(4, 0.06, 0.012)
    stain = np.clip((chart.cloud(3) - 0.25) * 1.2, 0, 0.35)
    chart.blend(stain, (168, 146, 104))

    back = sheet.chart(960, 592, 30, 30)
    back.fill(0, 0, 30, 30, (206, 198, 172), 0.85)
    t = Thing(PAPER)
    xs, ys = [np.linspace(0, 1, n) for n in (9, 9)]

    def lift(u, v):  # two corners have curled up a little
        return 0.55 * max(0, (0.30 - u) + (0.30 - v) - 0.26) ** 1.5 * 4 + 0.30 * max(0, (u - 0.75) + (0.25 - v) - 0.2) ** 1.5 * 4

    at = lambda u, v: ((u - 0.5) * wide, (v - 0.5) * tall, lift(u, v))
    for i in range(8):
        for j in range(8):
            corners = [(xs[i], ys[j]), (xs[i + 1], ys[j]), (xs[i + 1], ys[j + 1]), (xs[i], ys[j + 1])]
            uvs = [(2 + u * (chart.w - 4), 2 + (1 - v) * (chart.h - 4)) for u, v in corners]
            under = max(lift(*q) for q in corners) > 0.01  # the underside shows there from low down
            for tri in ((0, 1, 2), (0, 2, 3)):
                t.flat([at(*corners[k]) for k in tri], chart, [uvs[k] for k in tri])
                if under:
                    t.flat([(x, y, z - 0.006) for x, y, z in (at(*corners[k]) for k in tri[::-1])], back, [(4, 4), (26, 4), (4, 26)])
    return t.finish("paper")


def pencil(sheet, place, tilt, long, colour, x, y, w):
    """Six-sided wooden pencil with rounded edges, its point at the +x end."""
    radius, h, sides = 0.235, 78, 18
    chart = sheet.chart(x, y, w, h)
    per = (w - 4) / long
    cone, tip = long - 1.15, long - 0.34
    corner = (chart.down / h * 6) % 1  # 0 and 1 at the edges of the six faces
    chart.fill(0, 0, w, h, colour, 0.22)
    s = (chart.across - 2) / per
    # The knife leaves the lacquer in six scallops, deepest at the middle of the faces.
    bare = np.clip((s - cone - 0.02 + 0.26 * (1 - (2 * corner - 1) ** 2) * 0.9 - 0.02 * chart.cloud(9)) * per, 0, 1)
    chart.blend(bare, (204, 164, 108))
    chart.colour *= (1 + 0.10 * bare * np.sin(chart.down * 2.1 + 3 * chart.cloud(4)))[..., None]
    chart.rough[bare > 0.5] = 0.7
    lead = np.clip((s - tip + 0.03 * np.sin(chart.down)) * per, 0, 1)
    chart.blend(lead, np.array(colour) * 0.8 + 8)
    for a, b, tone in ((0.0, 0.16, (30, 30, 32)), (0.16, 0.22, (196, 164, 92)), (0.42, 0.47, (196, 164, 92))):
        chart.fill(2 + a * per, 0, 2 + b * per, h, tone, 0.3)
    for k in range(int(6 * long / 2.2)):  # a stamped line of gilt marks along one face
        if k < 13:
            chart.figure(2 + (1.0 + 0.16 * k) * per, h * 1.5 / 6, 6.5, (206, 176, 104), 0.0, share=0.75)
    for _ in range(16):  # tooth marks and knocks
        px, py = chart.rng.uniform(0.5 * per, cone * per - 12), chart.rng.uniform(4, h - 4)
        chart.line([(px, py), (px + chart.rng.uniform(1, 5), py + chart.rng.uniform(-2, 2))], 1.2, np.array(colour) * 0.55 + 20, 0.6)
    chart.wear(9, 0.05, 0.01)

    def ring(s, r, hexagon):
        points = []
        for k in range(sides + 1):
            # three points to a face: near each of its edges, and between two of them the rounded edge itself
            face, part = divmod(k, 3)
            a = math.radians(60 * face + (0, 7, 53)[part])
            flat = r * math.cos(math.radians(30)) / math.cos(math.radians(abs(((math.degrees(a)) % 60) - 30)))
            q = min(flat, r * 0.985) * hexagon + r * (1 - hexagon)
            points.append((s, q * math.cos(a), q * math.sin(a) + radius * 0.87))
        return points
    rows = [(60 * (k // 3) + (0, 7, 53)[k % 3]) / 360 * (h - 4) + 2 for k in range(sides + 1)]
    stations = [(0.0, 0.88, 1), (0.03, 1, 1), (cone - 0.25, 1, 1), (cone, 0.96, 0.7), (tip, 0.32, 0), (long - 0.03, 0.10, 0), (long, 0.03, 0)]
    t = Thing(place, tilt)
    t.loft([ring(s - long / 2, radius * r, round_) for s, r, round_ in stations], chart, [2 + s * per for s, _, _ in stations], rows)
    end = ring(-long / 2, radius * 0.88, 1)[:-1]
    t.flat(end[::-1], chart, [(3, 3 + 4 * k) for k in range(sides)][::-1])
    return t.finish("pencil", 24)


def eraser(sheet):
    """Red for lead, blue-grey for ink, with slanted ends: every desk had one."""
    long, wide, high, slant = 2.9, 1.25, 0.62, 0.42
    chart = sheet.chart(436, 906, 230, 116)
    half = wide / 2
    outline = [(half, 0.03), (half + 0.02, high * 0.5), (half - 0.03, high - 0.10), (half - 0.13, high), (0, high + 0.015),
               (-half + 0.13, high), (-half + 0.03, high - 0.10), (-half - 0.02, high * 0.5), (-half, 0.03)]
    rows = run(outline, [15, 10, 7, 26, 26, 7, 10, 15])
    chart.fill(0, 0, 230, 116, (176, 84, 72), 0.9)
    split = np.clip(chart.across - 143 - (chart.down - 58) * 0.35, 0, 1)
    chart.blend(split, (92, 108, 122))
    chart.line([(143 - 58 * 0.35, 0), (143 + 58 * 0.35, 116)], 2, (70, 56, 56), 0.5)
    chart.wear(6, 0.10, 0.03)
    chart.blend(np.clip((26 - chart.across + 7 * chart.cloud(9)) / 26, 0, 0.75), (72, 62, 62))  # the used end is grey with lead
    for _ in range(26):
        px, py = chart.rng.uniform(8, 215), chart.rng.uniform(26, 90)
        chart.line([(px, py), (px + chart.rng.uniform(4, 14), py + chart.rng.uniform(-5, 5))], 1.2, (66, 52, 52), 0.35)
    for k in range(6):  # a pressed mark, worn past reading
        chart.figure(66 + 11 * k, 58, 13, (128, 54, 46), share=0.6)
    t = Thing(((7.55, -4.35, 0.06), -24))
    stations = [(0, 0.80), (0.05, 0.93), (0.16, 1), (long - 0.16, 1), (long - 0.05, 0.93), (long, 0.80)]
    middle = high * 0.5
    rings = [[(s - long / 2 + slant * ((middle + (z - middle) * f) / high - 0.5), y * (0.5 + f / 2), middle + (z - middle) * f) for y, z in outline] for s, f in stations]
    t.loft(rings, chart, [4 + 222 * s / long for s, _ in stations], rows)
    for ring, side in ((rings[0][::-1], 0), (rings[-1], 1)):
        spot = sheet.chart(672 + 80 * side, 906, 76, 48)
        spot.fill(0, 0, 76, 48, (92, 108, 122) if side else (112, 72, 66), 0.9)
        spot.wear(4, 0.15, 0.03)
        t.flat(ring, spot, [(38 + y * 54, 6 + (high - z) * 58) for _, y, z in ring])
    return t.finish("eraser", 50)


# ---------------------------------------------------------------- clear parts

def protractor(clear):
    """Half a disc of clear plastic with a window. The picture is the view from above, bevels and all."""
    per = 122.0
    chart = clear.chart(0, 0, SIZE, 584)
    cx, cy = SIZE / 2, 508.0  # the point all the angles are measured from
    x, y = (chart.across - cx) / per, (cy - chart.down) / per
    away, angle = np.hypot(x, y), np.degrees(np.arctan2(y, x))
    chart.colour[:] = (158, 170, 160)
    chart.alpha[:] = 0.25
    streak = np.clip(1 - np.abs((x * 0.8 + y * 0.6 - 1.1)) / 0.5, 0, 1) + 0.6 * np.clip(1 - np.abs((x * 0.8 + y * 0.6 - 2.2)) / 0.16, 0, 1)
    chart.blend(np.clip(streak, 0, 1) * 0.35, (206, 214, 210), 0.42)  # a window mirrored in the plastic
    ring = lambda r, wide: np.clip((wide / 2 - np.abs(away - r)) * per + 0.5, 0, 1) * (y > -0.02)
    at = lambda r, a: (cx + r * per * math.cos(math.radians(a)), cy - r * per * math.sin(math.radians(a)))
    for a in range(0, 181):
        inner = RADIUS - 0.10 - (0.42 if a % 10 == 0 else 0.32 if a % 5 == 0 else 0.20)
        chart.line([at(RADIUS - 0.10, a), at(inner, a)], 2.0 if a % 10 == 0 else 1.5, INK, 1, 0.95)
        if a % 10 == 0:
            for r, tone, size in ((RADIUS - 0.70, INK, 15), (RADIUS - 1.08, RED, 12)):
                for k in (-1, 0, 1):
                    chart.figure(*at(r, a + k * 13.5 / r * size / 15), size, tone, math.radians(90 - a), 0.92)
        if a % 30 == 0:
            chart.line([at(WINDOW + 0.10, a), at(RADIUS - 1.32, a)], 1.6, INK, 0.9, 0.85)
        elif a % 10 == 0:
            chart.line([at(RADIUS - 1.45, a), at(RADIUS - 1.32, a)], 1.6, INK, 0.9, 0.85)
    for r in (RADIUS - 0.90, RADIUS - 1.30):
        chart.blend(ring(r, 0.012), INK, 0.8)
    chart.line([at(RADIUS - 0.1, 0), at(RADIUS - 0.1, 180)], 1.8, INK, 1, 0.95)
    chart.line([(cx, cy - 26), (cx, cy + 26)], 1.8, INK, 1, 0.95)
    for k in range(-39, 40):  # a rule along the straight edge
        chart.line([(cx + k * 0.1 * per, 576), (cx + k * 0.1 * per, 576 - (24 if k % 10 == 0 else 17 if k % 5 == 0 else 11))], 1.5, INK, 0.9, 0.9)
    for _ in range(110):  # scratches
        px, py, a, long = chart.rng.uniform(0, SIZE), chart.rng.uniform(0, 584), chart.rng.uniform(0, 3.1), chart.rng.uniform(6, 60)
        chart.line([(px, py), (px + long * math.cos(a), py + long * math.sin(a))], 1.0, (214, 218, 212), 0.45, 0.45)
    # Edges catch the light: bright towards the lamp at the upper left, dark away from it.
    lamp = np.cos(np.radians(angle - 125))
    bright, dark = (226, 232, 224), (46, 54, 50)
    for edge, face in ((np.clip((away - RADIUS + 0.085) * per, 0, 1) * (y > 0), lamp),
                       (np.clip((WINDOW + 0.085 - away) * per, 0, 1) * (y > WINDOW_FLOOR), -lamp),
                       (np.clip((y - WINDOW_FLOOR + 0.085) * per, 0, 1) * (y < WINDOW_FLOOR + 0.02) * (away < WINDOW + 0.03), np.full_like(x, 0.6)),
                       (np.clip((-BASE + 0.085 - y) * per, 0, 1), np.full_like(x, -0.7)),
                       (np.clip((np.abs(x) - RADIUS + 0.085) * per, 0, 1) * (y <= 0), np.where(x < 0, 0.7, -0.6))):
        chart.blend(edge * np.clip(face, 0, 1), bright, 0.85)
        chart.blend(edge * np.clip(-face, 0, 1), dark, 0.70)
        chart.blend(edge * 0.55, (132, 148, 138), 0.6)

    chart.blend(ring(RADIUS, 0.03), dark, 0.75)  # where the plastic meets the paper
    chart.blend(ring(WINDOW, 0.03), dark, 0.6)

    t = Thing(PROTRACTOR)
    bevel, uv = 0.06, lambda p: (cx + p[0] * per, cy - p[1] * per)
    quad = lambda *q: t.flat(q, chart, [uv(p) for p in q])
    arc = lambda r, z, k: (r * math.cos(math.pi * k / 48), r * math.sin(math.pi * k / 48), z)
    floor = math.asin(WINDOW_FLOOR / WINDOW)

    def hole(r, z, k):  # the window is the part of a half disc above its floor
        a = floor + (math.pi - 2 * floor) * k / 48
        return r * math.cos(a), max(r * math.sin(a), WINDOW_FLOOR - (0 if r <= WINDOW else bevel)), z

    for k in range(48):
        quad(arc(RADIUS - bevel, THICK, k), arc(RADIUS, 0, k), arc(RADIUS, 0, k + 1), arc(RADIUS - bevel, THICK, k + 1))
        quad(hole(WINDOW + bevel, THICK, k), arc(RADIUS - bevel, THICK, k), arc(RADIUS - bevel, THICK, k + 1), hole(WINDOW + bevel, THICK, k + 1))
        quad(hole(WINDOW, 0, k), hole(WINDOW + bevel, THICK, k), hole(WINDOW + bevel, THICK, k + 1), hole(WINDOW, 0, k + 1))
    r, w, f = RADIUS - bevel, WINDOW, WINDOW_FLOOR
    a, b = hole(w, 0, 0), hole(w, 0, 48)
    c, d = hole(w + bevel, THICK, 0), hole(w + bevel, THICK, 48)
    quad(b, a, c, d)  # floor of the window
    low = -BASE + bevel
    quad((-r, low, THICK), (r, low, THICK), (r, 0, THICK), c, d, (-r, 0, THICK))
    quad((-RADIUS, -BASE, 0), (RADIUS, -BASE, 0), (r, low, THICK), (-r, low, THICK))
    quad((RADIUS, -BASE, 0), (RADIUS, 0, 0), (r, 0, THICK), (r, low, THICK))
    quad((-RADIUS, 0, 0), (-RADIUS, -BASE, 0), (-r, low, THICK), (-r, 0, THICK))
    return t.finish("protractor", 25)


WINDOW_FLOOR = 0.30


def lens(clear):
    chart = clear.chart(520, 590, 330, 330)
    chart.colour[:] = (170, 182, 184)
    chart.alpha[:] = 0.13
    d = chart.across + chart.down * 0.7
    chart.blend(np.clip(1 - np.abs(d - 190) / 46, 0, 1) * 0.7 + np.clip(1 - np.abs(d - 275) / 14, 0, 1) * 0.5, (222, 228, 226), 0.40)
    rim = np.minimum(np.minimum(chart.across, 330 - chart.across), np.minimum(chart.down, 330 - chart.down))
    chart.blend(np.clip((9 - rim) / 6, 0, 1), (196, 206, 204), 0.5)
    for x, share in ((165, 1), (62, 0.8)):
        chart.line([(x, 0), (x, 330)], 3.4 if share == 1 else 2.4, (120, 22, 20), share, 0.95)
    t = Thing(RULE)
    s, w, z = 0.82, 0.79, 0.625
    t.flat([(CURSOR - s, -w, z), (CURSOR + s, -w, z), (CURSOR + s, w, z), (CURSOR - s, w, z)], chart, [(3, 327), (327, 327), (327, 3), (3, 3)])
    return t.finish("lens")


# ---------------------------------------------------------------- light

def image(name, data, plain=True):
    """data: height x width x 1, 3 or 4, 0..1 with the first row at the top."""
    h, w = data.shape[:2]
    full = np.ones((h, w, 4))
    full[..., :data.shape[2]] = data if data.shape[2] > 1 else np.repeat(data, 4, 2)[..., :1]
    if data.shape[2] == 1:
        full[..., :3] = data
    out = bpy.data.images.new(name, w, h, alpha=True, float_buffer=True)
    out.colorspace_settings.name = "Non-Color" if plain else "sRGB"
    out.pixels.foreach_set(full[::-1].astype(np.float32).ravel())
    return out


def linear(c):
    c = np.clip(c, 0, 255) / 255
    return np.where(c < 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def screen(c):
    c = np.clip(c, 0, 1)
    return 255 * np.where(c < 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def material(name, sheet=None, clear=0.0):
    """Cloth for the bake: the painted sheet, or plain white, with a share of it see-through."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (0.8, 0.8, 0.8, 1)
    if sheet:
        for data, socket in ((linear(sheet.colour), "Base Color"), (sheet.rough[..., None], "Roughness"), (sheet.metal[..., None], "Metallic")):
            node = nodes.new("ShaderNodeTexImage")
            node.image = image(name + socket, data)
            links.new(node.outputs[0], shader.inputs[socket])
    else:
        shader.inputs["Specular IOR Level"].default_value = 0
    if clear:
        mix, through = nodes.new("ShaderNodeMixShader"), nodes.new("ShaderNodeBsdfTransparent")
        mix.inputs[0].default_value = clear
        end = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
        links.new(shader.outputs[0], mix.inputs[1])
        links.new(through.outputs[0], mix.inputs[2])
        links.new(mix.outputs[0], end.inputs[0])
    target = nodes.new("ShaderNodeTexImage")
    nodes.active = target
    return mat, target


def bake(objects, target, size, kind, parts, samples):
    """Light that falls on the objects (or shines back from them), as a picture in their uvs."""
    scene = bpy.context.scene
    target.image = bpy.data.images.new("bake", size, size, float_buffer=True)
    target.image.colorspace_settings.name = "Non-Color"
    for obj in bpy.context.view_layer.objects:
        obj.select_set(obj in objects)
    bpy.context.view_layer.objects.active = objects[0]
    scene.cycles.samples = samples
    scene.render.bake.view_from = "ACTIVE_CAMERA"
    bpy.ops.object.bake(type=kind, pass_filter=parts, margin=6, use_clear=True)
    data = np.empty(size * size * 4, np.float32)
    target.image.pixels.foreach_get(data)
    return data.reshape(size, size, 4)[::-1, :, :3].astype(float)


def studio():
    """A lamp at the upper left, where the light in vanilla's pictures comes from, and a dim room."""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"  # the graphics card may be busy with the game
    world = bpy.data.worlds.new("room")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.86, 0.93, 1.0, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.42
    scene.world = world
    sun = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "SUN"))
    sun.data.energy, sun.data.angle, sun.data.color = 2.6, math.radians(16), (1.0, 0.93, 0.80)
    sun.rotation_euler = (math.radians(-28), math.radians(-34), 0)
    scene.collection.objects.link(sun)
    # Something bright to be mirrored in lacquer, celluloid and metal.
    panel = bpy.data.objects.new("window", bpy.data.lights.new("window", "AREA"))
    panel.data.energy, panel.data.shape, panel.data.size, panel.data.size_y = 5200, "RECTANGLE", 14, 5
    panel.location, panel.rotation_euler = (-9, 17, 30), (math.radians(-28), math.radians(-16), 0)
    scene.collection.objects.link(panel)
    cam = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    cam.location = (1.3, -14, 60)
    scene.collection.objects.link(cam)
    scene.camera = cam


def soften(a, times):
    for _ in range(times):
        for axis in (0, 1):
            a = (np.roll(a, 1, axis) + 2 * a + np.roll(a, -1, axis)) / 4
    return a


def light(solid, glass, table, sheet, clear):
    """Turn the painted colours into what the eye sees, and fill in the shadow on the table."""
    studio()
    paint, spot = material("paint", sheet)
    white, ground = material("white")
    ghost, _ = material("ghost", clear=0.86)
    for obj in solid:
        obj.data.materials.append(paint)
    for obj in glass:
        obj.data.materials.append(ghost)
    table.data.materials.append(white)
    falls = bake([table], ground, 512, "DIFFUSE", {"DIRECT", "INDIRECT"}, 160)
    full = np.median(falls[:24, :24].reshape(-1, 3), 0)  # the corner that nothing shades
    share = soften(1 - (falls / full).mean(2), 2)
    y, x = np.mgrid[0:512, 0:512]
    rim = np.clip(np.minimum(np.minimum(x, y), np.minimum(511 - x, 511 - y)) / 24, 0, 1)
    pool = clear.chart(0, 512 + 72 + 4, 436, 436)
    row, col = np.mgrid[0:436, 0:436] * 511 // 435
    pool.colour[:] = (7, 5, 3)
    pool.alpha[:] = (np.clip((share - 0.02) * 1.35, 0, 0.92) * rim)[row, col]

    diffuse = bake(solid, spot, SIZE, "DIFFUSE", {"DIRECT", "INDIRECT"}, 128)
    gloss = bake(solid, spot, SIZE, "GLOSSY", {"DIRECT", "INDIRECT", "COLOR"}, 128)
    lit = linear(sheet.colour) * (1 - sheet.metal[..., None]) * soften(diffuse / full, 1) + soften(gloss, 1) / full.mean()
    sheet.colour[:] = screen(lit * BRIGHT)
    clear.colour[:584] = screen(linear(clear.colour[:584]) * BRIGHT * 1.15)
    clear.colour[590:920, 520:850] = screen(linear(clear.colour[590:920, 520:850]) * BRIGHT * 1.15)


ASSET = """# Cold War Project: generated by tools/3d/desk_sliderule.py. Overwrites vanilla's brass divider and keeps its names.

pdxmesh = {
	name = "%s_mesh"
	file = "cwp_desk/%s.mesh"
%s}

entity = {
	name = "%s_entity"
	pdxmesh = "%s_mesh"
}
"""
SETTING = """
	meshsettings = {
		name = "%s"
		index = 0
		texture_diffuse = "cwp_desk/%s"
		texture_normal = "nonormal.dds"
		texture_specular = "noproperties.dds"
		additional_shader_defines = { "FLATLIGHT" }
		shader = "%s"
		shader_file = "gfx/FX/pdxmesh.shader"
	}
"""


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/papermap/cwp_desk"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet, clear = Picture(7), Picture(8)
    solid = [slide_rule(sheet), paper(sheet), eraser(sheet),
             pencil(sheet, ((2.05, -1.75, 0.075), 71), -0.012, 8.9, (150, 26, 22), 436, 592, 586),
             pencil(sheet, ((6.0, -1.75, 0.06), 53), 0, 7.4, (30, 62, 128), 436, 674, 520)]
    glass = [protractor(clear), lens(clear)]
    x0, y0, x1, y1 = SHADOW
    pool = Thing()
    pool.flat([(x0, y0, GROUND), (x1, y0, GROUND), (x1, y1, GROUND), (x0, y1, GROUND)], clear.chart(0, 588, 436, 436), [(0, 436), (436, 436), (436, 0), (0, 0)])
    table = pool.finish("shadow")
    # The shadow is baked over the whole of its picture, then packed into the corner of the sheet that its uvs name.
    packed = [tuple(q.uv) for q in table.data.uv_layers[0].data]
    for q, corner in zip(table.data.uv_layers[0].data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        q.uv = corner
    light(solid, glass, table, sheet, clear)
    for q, uv in zip(table.data.uv_layers[0].data, packed):
        q.uv = uv

    dds.save(out / (NAME + "_diffuse.dds"), sheet.colour, "DXT1")
    dds.save(out / (NAME + "_clear_diffuse.dds"), np.dstack([clear.colour, clear.alpha * 255]), "DXT5")
    shapes, settings = [], ""
    for label, objects, texture, shader in (("body", solid, NAME + "_diffuse.dds", "standard"),
                                            ("shadow_decal", [table], NAME + "_clear_diffuse.dds", "standard_alpha_blend"),
                                            ("clear", glass, NAME + "_clear_diffuse.dds", "standard_alpha_blend")):
        shape = "%s_%sShape" % (NAME, label)
        shapes.append((shape, 0, objects, (texture, "nonormal.dds", "noproperties.dds"), shader))
        settings += SETTING % (shape, texture, shader)
    pdxblender.export_shapes(out / (NAME + ".mesh"), shapes, (0.0,))
    (out.parent / (VANILLA + ".asset")).write_bytes((ASSET % (VANILLA, NAME, settings, VANILLA, VANILLA)).encode("utf-8"))


if __name__ == "__main__":
    main()
