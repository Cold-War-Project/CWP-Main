"""Postwar road and railway bridges that stand where vanilla's nine bridges stand.

    blender --background --factory-startup --python tools/3d/bridges.py -- [OUT_DIR] [mesh names]

The game builds the names of the meshes itself: common/defines/00_graphics.txt, NRoutes, holds the first parts
(DIRTROAD_BRIDGES, RAILROAD_1_BRIDGES and their neighbours) and the endings (BRIDGE_SIZES: _small_mesh, _medium_mesh,
_large_mesh). So each .asset here has the path and name of vanilla's file, and its pdxmesh and entity names, but points
to our mesh and texture. Traffic runs at the height of vanilla's decks:
DECKS holds that height, measured on vanilla's meshes, and no model may put anything else on the deck line.

Along y runs the road or track, z 0 is the ground at the ends. No vertex follows the terrain, so walls go down to DEEP.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy
import numpy as np

import factories
import kit
import pdxblender

TEXTURE = "cwp_bridges_01"
DEEP = -0.32  # vanilla's piers end between -0.04 and -0.24
RUN = 0.32  # repeats of a strip in one unit of length
ROAD, TRACK = 0.315, 0.36  # half width of the clear deck, painted on the strips of the same name
FADE = 0.15  # length over which a road turns to dirt at either end
GAUGE = 0.161  # half the distance between vanilla's rails

# Height of the deck at distances from the middle of the bridge; both halves are alike to 0.002.
DECKS = {
    "road_small": ((0, 0.198), (0.264, 0.189), (0.574, 0.140), (0.826, 0.0)),
    "road_medium": ((0, 0.189), (0.547, 0.173), (1.094, 0.122), (1.345, 0.0)),
    "road_large": ((0, 0.189), (0.513, 0.189), (1.023, 0.172), (1.531, 0.088), (1.892, 0.0)),
    "girder": ((0, 0.165), (0.786, 0.165), (0.918, 0.129)),
    "warren": ((0, 0.165), (1.134, 0.165), (1.365, 0.052)),
    "truss": ((0, 0.165), (1.918, 0.165), (2.414, 0.0)),
    "trough": ((0, 0.198), (0.264, 0.189), (0.574, 0.140), (0.826, 0.0)),
    "viaduct": ((0, 0.165), (0.566, 0.141), (0.864, 0.110), (1.265, 0.0)),
    "bowstring": ((0, 0.165), (0.973, 0.125), (1.949, 0.036), (2.080, 0.0)),
}


# ---------------------------------------------------------------- texture

RED, GREEN, BLUE = (110, 66, 52), (100, 116, 98), (134, 152, 162)
CONCRETE = (138, 134, 122)
CELLS = 16


def paint():
    """The sheet, top to bottom; s runs along the bridge or the member, t down or across it.

      road       old brown asphalt, patched and holed; the whole clear width
      fade       the same road turning to dirt, seen across
      track      ballast, concrete sleepers, rails at GAUGE
      open       timber sleepers on steel, rails and guard rails, plates beside them
      fascia     edge of a concrete deck: drip line, joints, streaks
      wall       board-marked concrete of piers and abutments, moss and a tide mark near the foot
      parapet    concrete barrier with joints
      pale       smooth light concrete for pylons and columns
      top        weathered upper faces of concrete
      web_*      plate web in red, green or blue paint, a stiffener every 1/32
      bar_*      member in the same paint: lit edges, bolts, rust
      galv, walk, cable, joint, dark, rock, ballast
      cells      CELLS pictures: 0 plate without a name, 1 bearing, 2 joint plate red, 3 green, 4 blue, 5 cable anchor,
                 6 drain, 7 striped marker, 9 switch box
    """
    sheet = factories.Canvas(1024, seed=91)
    rng, size = sheet.rng, sheet.size
    soot, rust, moss = (62, 58, 52), (126, 74, 44), (92, 98, 62)

    dirt, asphalt = (102, 89, 70), (85, 78, 68)  # dirt: mean of vanilla's road_dirt_diffuse

    def lanes(s, rows, columns):
        """Wear across the road, for a strip that runs along it (rows) or across it (columns). rows: 0 to 1 over the width."""
        for t in (0.16, 0.36, 0.64, 0.84):  # wheel tracks in both lanes
            s.put(np.clip(1 - abs(rows - t) / 0.055, 0, 1) * 0.40 * columns, (100, 92, 80))
        s.put(np.clip(1 - abs(rows - 0.5) / 0.06, 0, 1) * 0.35 * columns, (70, 63, 54))
        grit = np.clip(1.25 - np.minimum(rows, 1 - rows) / 0.055 + 0.45 * s.noise(40, 6), 0, 1)
        s.put(grit * 0.85 * columns, dirt, 205)

    s = sheet.strip("road", 104, asphalt, rough=200, grain=0.07)
    s.weather(0.09, 120, 30)
    s.blots((104, 95, 80), 0.7, 0.5, 26, 9)
    s.blots((66, 60, 52), 0.9, 0.5, 34, 8)
    across = s.down / 104 * np.ones(size)
    for x, y, w, h in ((90, 14, 90, 26), (440, 60, 60, 30), (640, 22, 44, 22), (900, 58, 46, 32)):
        s.box(x, y, w, h, (72, 67, 60), 190)
        s.dim(x, y, w, 1, 0.75)
        s.dim(x, y + h - 1, w, 1, 1.15)
    for _ in range(16):  # cracks, some filled with bitumen
        x, y = rng.integers(size), rng.integers(10, 94)
        for _ in range(6):
            a, b = x + rng.integers(6, 26), np.clip(y + rng.integers(-7, 8), 8, 96)
            s.line(x, y, a, b, 0.6, (55, 50, 44))
            x, y = a, b
    for _ in range(14):  # holes, worn through to the gravel
        x, y = rng.integers(size), rng.integers(12, 90)
        s.spot(x, y, rng.integers(4, 9), rng.integers(2, 4), (100, 89, 73), height=-2)
    # what is left of a painted middle line
    s.put((abs(s.down - 52) < 1.5) * np.clip(1.3 * s.noise(70, 3) + 0.8 * s.noise(9, 3) - 0.9, 0, 1) * 0.45, (148, 141, 124))
    lanes(s, across, 1.0)

    # the last FADE of a road: down goes along the road, s across it, one road to a quarter
    s = sheet.strip("fade", 52, asphalt, rough=200, grain=0.07)
    s.weather(0.09, 60, 20)
    lanes(s, np.tile((np.arange(size // 4) + 0.5) / (size // 4), 4)[None, :] * np.ones((s.pixels, 1)), 1.0)
    s.put(np.clip((s.down / 52 - 0.08) * 1.25 + (0.30 * s.noise(24, 7) + 0.16 * s.noise(90, 20)) * np.minimum(s.down / 20, 1), 0, 1), dirt, 210)
    s.colour *= (1 + 0.05 * s.noise(110, 24))[..., None]

    def rails(s, h):
        for side in (-1, 1):
            y = h * (0.5 + side * GAUGE / (2 * TRACK))
            s.dim(0, y - 4, size, 9, 0.62)
            s.box(0, y - 2, size, 4, (98, 66, 48), 160, height=2)
            s.box(0, y - 1, size, 2, (118, 113, 106), 95, 130, 110, 0, 3)

    s = sheet.strip("track", 112, (84, 75, 63), rough=205, grain=0.05)
    s.colour *= np.clip(1 + 0.13 * s.noise(5, 3) + 0.02 * s.noise(90, 20), 0.6, 1.4)[..., None]
    s.height[:] = 0.3 * s.noise(5, 3)
    s.put(np.clip(1.2 - abs(s.down / 112 - 0.5) * 2.6, 0, 1) * (0.26 + 0.04 * s.noise(60, 20)), (80, 62, 48))
    for k in range(44):
        x = k * size / 44
        s.dim(x + 1, 22, 13, 70, 0.7)
        s.box(x + 2, 22, 10, 68, np.array((99, 91, 78)) * rng.uniform(0.84, 1.06), 185, height=2)
        s.dim(x + 2, 46, 10, 20, 0.86)
    rails(s, 112)
    for y in (0, 105):  # cable duct with lids
        s.box(0, y, size, 7, (116, 110, 98), 185, height=1)
        for k in range(32):
            s.dim(k * 32, y, 2, 7, 0.6)
            s.dim(k * 32 + 2, y, 30, 7, rng.uniform(0.86, 1.06))
        s.dim(0, y + (7 if y == 0 else -1), size, 1, 0.55)

    s = sheet.strip("open", 112, (58, 56, 53), rough=170, grain=0.04)
    for k in range(64):
        x = k * size / 64
        s.box(x + 1, 20, 10, 72, np.array((112, 88, 68)) * rng.uniform(0.78, 1.14), 200, height=2)
        s.dim(x + 11, 20, 2, 72, 0.6)
        for y in (33, 78):
            s.box(x + 3, y - 5, 6, 11, (88, 70, 58), 150, height=2)
    s.put(np.clip(s.noise(60, 10) - 0.5, 0, 1) * 0.45 * (abs(s.down / 112 - 0.5) < 0.3), (42, 38, 35), rough=120)
    rails(s, 112)
    for y in (44, 66):
        s.box(0, y, size, 2, (104, 74, 56), 160, height=2)
    for y in (0, 96):  # chequered plates beside the sleepers
        s.box(0, y, size, 16, (128, 128, 120), 145, 118, 50, 0, 1)
        for k in range(32):
            s.dim(k * 32, y, 32, 16, rng.uniform(0.82, 1.1))
            s.dim(k * 32, y, 2, 16, 0.55)
        for row in range(y + 1, y + 15, 3):
            s.colour[row, (row % 2) * 2::4] *= 1.18
        s.runs(30, rust, y / 112, 0.05, 0.4, 5, 0.12)

    def aged(s, moist=0.0, tide=False):
        s.weather(0.08, 90, 24)
        s.blots(soot, 1.1, 0.32, 50, 20)
        s.blots((178, 172, 158), 1.4, 0.4, 26, 14)
        s.runs(90, soot, 0, 0.12, 0.38, 6, 0.9)
        s.runs(26, rust, 0.02, 0.3, 0.45, 4, 0.6)
        s.runs(20, (196, 192, 180), 0.05, 0.3, 0.4, 3, 0.5)
        if moist:
            low = np.clip((s.down / s.pixels - 1 + moist) / moist + 0.18 * s.noise(24, 8), 0, 1)
            s.put(low * 0.62, moss)
        if tide:
            s.put((abs(s.down / s.pixels - 0.62 + 0.02 * s.noise(60, 60)) < 0.02) * 0.5, (96, 88, 70))

    s = sheet.strip("fascia", 44, CONCRETE, rough=185, grain=0.03)
    s.box(0, 0, size, 9, np.array(CONCRETE) * 1.12, height=2)
    s.dim(0, 9, size, 2, 0.55)
    aged(s)
    for k in range(8):
        s.dim(k * 128, 0, 3, 44, 0.5)
        s.box(k * 128 + 62, 30, 5, 5, (54, 52, 48), height=-2)  # weep hole and its stain
        s.dim(k * 128 + 62, 35, 5, 9, 0.6)

    s = sheet.strip("wall", 100, np.array(CONCRETE) * 0.95, rough=190, grain=0.03)
    for i, y in enumerate(range(0, 100, 5)):
        for x in range(0, size, 128):
            s.dim(x + (i % 2) * 40, y, 128, 5, rng.uniform(0.92, 1.06))
        s.dim(0, y, size, 1, 0.86)
    for k in range(8):
        s.dim(k * 128, 0, 3, 100, 0.55)
        s.dim(k * 128 + 3, 0, 1, 100, 1.15)
        for y in (14, 46):
            for x in (30, 94):
                s.spot(k * 128 + x, y, 3, 2, (88, 84, 76), height=-2)
    s.dim(0, 33, size, 2, 0.7)
    aged(s, 0.55, True)

    s = sheet.strip("parapet", 40, np.array(CONCRETE) * 1.08, rough=180, grain=0.025)
    s.dim(0, 0, size, 3, 1.1)
    s.dim(0, 13, size, 1, 0.8)
    aged(s)
    for k in range(16):
        s.dim(k * 64, 0, 2, 40, 0.5)
    s.foot(0.25, 0.72)

    s = sheet.strip("pale", 48, (156, 153, 142), rough=170, grain=0.02)
    for k in range(16):
        s.dim(k * 64, 0, 64, 48, rng.uniform(0.96, 1.03))
        s.dim(k * 64, 0, 1, 48, 0.72)
    s.weather(0.05, 80, 30)
    s.blots(soot, 1.5, 0.3, 40, 16)
    for y in (0, 46):
        s.dim(0, y, size, 2, 1.1)
    s.runs(40, soot, 0, 0.5, 0.22, 5, 0.6)

    s = sheet.strip("top", 22, np.array(CONCRETE) * 1.1, rough=190, grain=0.04)
    s.weather(0.09, 50, 10)
    s.blots(moss, 1.1, 0.4, 30, 8)
    s.blots(soot, 1.2, 0.4, 24, 8)
    for k in range(16):
        s.dim(k * 64, 0, 2, 22, 0.6)

    for name, colour in (("red", RED), ("green", GREEN), ("blue", BLUE)):
        colour, worn = np.array(colour), {"red": 1.0, "green": 0.8, "blue": 0.45}[name]
        s = sheet.strip("web_" + name, 52, colour, rough=135, spec=115, metal=25, grain=0.02)
        for k in range(32):
            s.dim(k * 32, 0, 32, 52, rng.uniform(0.94, 1.05))
            s.box(k * 32, 4, 4, 44, colour * 1.1, height=3)
            s.dim(k * 32 + 4, 4, 4, 44, 0.62)
        for y in (0, 45):
            s.box(0, y, size, 7, colour * (1.18 if y == 0 else 0.95), height=3)
            s.rivets(y + 3, 8, 1.25)
        s.dim(0, 7, size, 3, 0.58)
        s.weather(0.06, 50, 16)
        s.blots(rust, 1.7 - 0.4 * worn, 0.7 * worn, 20, 8)
        s.runs(int(90 * worn), rust, 0.1, 0.5, 0.5, 3, 0.5)
        s.runs(50, soot, 0.1, 0.2, 0.3, 5, 0.7)
        s.dim(0, 42, size, 3, 0.8)
        s = sheet.strip("bar_" + name, 20, colour, rough=130, spec=118, metal=25, grain=0.02)
        s.weather(0.07, 60, 10)
        s.dim(0, 0, size, 3, 1.28)
        s.dim(0, 3, size, 1, 0.8)
        s.dim(0, 16, size, 4, 0.72)
        for k in range(16):  # bolted splices
            s.dim(k * 64, 0, 14, 20, 1.12)
            s.dim(k * 64 + 14, 0, 2, 20, 0.6)
            for y in (5, 9, 13):
                for x in (3, 9):
                    s.box(k * 64 + x, y, 2, 1, colour * 1.4, height=3)
        s.blots(rust, 1.8 - 0.5 * worn, 0.75 * worn, 18, 6)
        s.runs(int(60 * worn), rust, 0, 0.5, 0.45, 3, 0.6)

    s = sheet.strip("galv", 12, (164, 168, 166), rough=110, spec=130, metal=90, grain=0.03)
    s.dim(0, 0, size, 2, 1.14)
    s.dim(0, 5, size, 2, 0.70)
    s.dim(0, 10, size, 2, 0.72)
    s.blots(rust, 1.9, 0.5, 14, 4)
    s = sheet.strip("walk", 24, (120, 122, 116), rough=150, spec=115, metal=50, grain=0.03)
    for x in range(0, size, 4):
        s.dim(x, 2, 1, 20, 0.66)
    for k in range(16):
        s.dim(k * 64, 0, 64, 24, rng.uniform(0.86, 1.1))
        s.dim(k * 64, 0, 2, 24, 0.5)
    for y in (0, 22):
        s.dim(0, y, size, 2, 1.25)
    s.blots(rust, 1.5, 0.5, 24, 8)
    s = sheet.strip("cable", 10, (206, 206, 198), rough=110, spec=125, grain=0.02)
    s.dim(0, 7, size, 3, 0.8)
    s = sheet.strip("joint", 10, (72, 73, 72), rough=120, spec=120, metal=80)
    s.box(0, 4, size, 2, (30, 30, 30), height=-3)
    s.dim(0, 0, size, 2, 1.7)
    s.dim(0, 8, size, 2, 1.7)
    sheet.strip("dark", 8, (44, 44, 42), rough=190)
    s = sheet.strip("rock", 40, (126, 120, 108), rough=205, grain=0.05)
    s.heap(((146, 140, 126), (112, 106, 96), (132, 120, 104)), 14, 9, 110)
    s.blots(moss, 0.9, 0.5, 30, 10)
    s = sheet.strip("ballast", 24, (74, 65, 55), rough=205, grain=0.06)
    for k in range(5200):  # broken stone, each piece with its own shadow
        x, y, tone = rng.integers(size), rng.integers(24), rng.uniform(0.75, 1.5)
        s.box(x, y, rng.integers(2, 5), 2, np.array((80, 70, 58)) * tone, height=2 * tone)
        s.dim(x, y + 2, 3, 1, 0.55)

    s = sheet.strip("cells", 46, (112, 112, 106), rough=140, grain=0.02)
    wide = size // CELLS

    def bolted(k, colour):
        colour = np.array(colour)
        s.box(k * wide, 0, wide, 46, colour * 1.08, 130, 118, 25)
        s.dim(k * wide, 0, wide, 3, 1.2)
        s.dim(k * wide, 42, wide, 4, 0.7)
        for x in range(8, 60, 9):
            for y in range(7, 42, 8):
                s.box(k * wide + x, y, 4, 3, colour * 1.5, height=3)
                s.dim(k * wide + x, y + 3, 4, 1, 0.55)

    s.box(0, 0, wide, 46, (58, 72, 74), 90, 125, 60)
    s.box(4, 4, wide - 8, 38, (150, 144, 116), 90, 130, 110)
    for y, w in ((11, 34), (20, 44), (28, 26)):  # relief, not letters
        s.box(32 - w / 2, y, w, 2, (108, 102, 82), height=2)
    s.box(wide, 0, wide, 46, (78, 80, 80), 130, 118, 60)
    s.box(wide + 6, 18, wide - 12, 10, (36, 36, 36))
    for i, colour in enumerate((RED, GREEN, BLUE)):
        bolted(2 + i, colour)
    bolted(5, (168, 168, 160))
    s.spot(5 * wide + 32, 23, 16, 12, (70, 72, 72), height=3)
    s.box(6 * wide, 0, wide, 46, (138, 134, 122))
    s.spot(6 * wide + 32, 18, 16, 11, (34, 33, 32), height=-3)
    s.box(6 * wide + 22, 26, 20, 20, (84, 80, 70))
    x = 7 * wide + np.arange(wide)
    s.colour[:, x] = np.where(((np.arange(wide) + s.down * 1.4) % 32 < 16)[..., None], (190, 160, 62), (44, 44, 42))
    s.box(9 * wide, 0, wide, 46, (122, 130, 122), 120)
    s.box(9 * wide + 4, 5, 26, 36, (138, 146, 138), height=2)
    s.box(9 * wide + 34, 5, 26, 36, (134, 142, 134), height=2)
    s.box(9 * wide + 25, 20, 3, 6, (60, 62, 60), height=3)
    return sheet.done()


# ---------------------------------------------------------------- shapes

class Part(factories.Part):
    """factories.Part for things that run along y. Strips follow the length at RUN repeats to a unit."""

    def __init__(self, sheet, level, deck):
        super().__init__(sheet, level)
        self.deck = DECKS[deck]
        self.end = self.deck[-1][0]

    def pick(self, *values):
        """The value for this level of detail."""
        return values[self.level]

    def z(self, y):
        return float(np.interp(abs(y), *zip(*self.deck)))

    def stations(self, y0, y1, more=()):
        """y0, y1, the bends of the deck between them, and more if they lie between."""
        bends = {s * y for y, _ in self.deck for s in (-1, 1) if y or self.deck[0][1] > self.deck[1][1]} | set(more)
        inner = sorted(y for y in bends if y0 + 0.004 < y < y1 - 0.004)
        return [y0] + [b for a, b in zip([y0] + inner, inner) if b - a > 0.002] + [y1]

    def finish(self, name, sharp=40):
        """kit's finish without split_ground: a bridge is not lifted and does not follow the terrain."""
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

    def mark(self):
        return len(self.faces)

    def twin(self, start, x=1, y=1, slide=0.37):
        """Repeat the faces made since mark(), mirrored where x or y is -1. slide moves the strips along,
        so that stains do not match; pictures of the cells stay as they are."""
        top, pixels = self.sheet.strips["cells"]
        cells = 1 - np.array((top + pixels, top)) / self.sheet.size
        for face in self.faces[start:len(self.faces)]:
            points = [(self.verts[i][0] * x, self.verts[i][1] * y, self.verts[i][2]) for i in face]
            uvs = [self.uvs[i] if cells[0] < self.uvs[i][1] < cells[1] else (self.uvs[i][0] + slide, self.uvs[i][1]) for i in face]
            if x * y < 0:
                points, uvs = points[::-1], uvs[::-1]
            self.face(points, uvs)

    def all_round(self, start, slide=0.0):
        """Mirror to the other side and then both to the other end."""
        self.twin(start, x=-1, slide=slide)
        self.twin(start, y=-1, slide=slide)

    def surface(self, half, strip, joints=(), wide=0.0, face=0.0, edge="walk"):
        """The deck itself, at vanilla's height; joints are places of expansion joints. Between the abutments, up to face,
        a strip named edge fills the gap from half to wide on either side; the last level stretches the deck instead."""
        if self.level == 2 and wide:
            half = wide
        elif wide:
            start, line = self.mark(), self.stations(-face, face)
            for a, b in zip(line, line[1:]):
                za, zb = self.z(a) - 0.006, self.z(b) - 0.006
                self.quad([(wide, a, za), (wide, b, zb), (half - 0.01, b, zb), (half - 0.01, a, za)], edge, (b - a) * RUN, a * RUN)
            self.twin(start, x=-1)
        cuts = [j + d for j in joints for d in (-0.011, 0.011)] if self.level < 2 else []
        fade = self.end - FADE if strip == "road" else self.end
        line = self.stations(-self.end, self.end, cuts + [-fade, fade])
        for a, b in zip(line, line[1:]):
            joint = any(abs((a + b) / 2 - j) < 0.004 for j in joints) and b - a < 0.03
            za, zb = self.z(a), self.z(b)
            points = [(half, a, za), (half, b, zb), (-half, b, zb), (-half, a, za)]
            if joint:
                self.quad(points[1:] + points[:1], "joint", 0.25)
            elif min(abs(a), abs(b)) > fade - 0.001:  # the top row of the strip lies towards the middle
                self.quad(points[3:] + points[:3] if a < 0 else points[1:] + points[:1], "fade", 0.25, 0.25 * (a < 0))
            else:
                self.quad(points, strip, (b - a) * RUN, a * RUN)

    def ribbon(self, path, wide, low, side, top=None, faces="lrte", tall=None, inner=None):
        """Wall or beam along y. path: (x, y, z of the top) with y rising; low: z of the foot, as a number or a function
        of y. faces: l towards -x, r towards +x, t, b, e both ends. tall: height that one strip stands for."""
        path = [tuple(map(float, q)) for q in path]
        foot = low if callable(low) else lambda y: low
        crest = max(q[2] for q in path)
        tall = tall or max(q[2] - foot(q[1]) for q in path)

        def uv(strip, y, z, top_z):
            return self.sheet.uv(strip, y * RUN, min(max((top_z - z) / tall, 0), 1))

        for (xa, ya, za), (xb, yb, zb) in zip(path, path[1:]):
            la, lb = foot(ya), foot(yb)
            for key, d, strip in (("r", wide / 2, side), ("l", -wide / 2, inner or side)):
                if key not in faces:
                    continue
                points = [((xa + d, ya, la), za), ((xb + d, yb, lb), zb), ((xb + d, yb, zb), zb), ((xa + d, ya, za), za)]
                points = points if key == "r" else points[::-1]
                self.face([q for q, _ in points], [uv(strip, q[1], q[2], z) for q, z in points])
            if "t" in faces:
                self.quad([(xa + wide / 2, ya, za), (xb + wide / 2, yb, zb), (xb - wide / 2, yb, zb), (xa - wide / 2, ya, za)],
                          top or side, (yb - ya) * RUN, ya * RUN)
            if "b" in faces:
                self.quad([(xa - wide / 2, ya, la), (xb - wide / 2, yb, lb), (xb + wide / 2, yb, lb), (xa + wide / 2, ya, la)],
                          side, (yb - ya) * RUN, ya * RUN, (0.6, 1.0))
        if "e" in faces:
            for way, (x, y, z) in ((-1, path[0]), (1, path[-1])):
                a, b = (x - wide / 2, x + wide / 2) if way < 0 else (x + wide / 2, x - wide / 2)
                if z - foot(y) > 1e-3:
                    self.quad([(a, y, foot(y)), (b, y, foot(y)), (b, y, z), (a, y, z)], side, wide * RUN, 0.2,
                              (0, min((z - foot(y)) / tall, 1)))

    def along(self, x, y0, y1, up, more=()):
        """Path for ribbon(): beside the deck, up above it."""
        return [(x, y, self.z(y) + up) for y in self.stations(y0, y1, more)]

    def bar(self, a, b, wide, high, strip, caps=False):
        """Member with a square section: wide across the bridge, high in the plane of the truss. Three-sided from afar."""
        a, b = np.array(a, float), np.array(b, float)
        length = np.linalg.norm(b - a)
        along = (b - a) / length
        guide = np.array([0, 0, 1.0]) if abs(along[2]) < 0.97 else np.array([0, 1.0, 0])
        u = np.cross(along, guide)
        u /= np.linalg.norm(u)
        v = np.cross(along, u) * high / 2
        u *= wide / 2
        ring, shift = [u + v, v - u, -u - v, u - v], (a[1] + a[2]) * RUN
        if self.level == 2:
            ring = [u * 1.25, v * 1.1 - u, -v * 1.1 - u]
        for k in range(len(ring)):
            c, d = ring[k], ring[(k + 1) % len(ring)]
            self.quad([a + d, b + d, b + c, a + c], strip, length * RUN, shift)
        if caps:
            self.quad([b + c for c in ring], strip, 0.03)
            self.quad([a + c for c in ring[::-1]], strip, 0.03)

    def rod(self, a, b, r, strip, sides=3):
        """Thin round member: rails, cables, pipes."""
        a, b = np.array(a, float), np.array(b, float)
        length = np.linalg.norm(b - a)
        along = (b - a) / length
        guide = np.array([0, 0, 1.0]) if abs(along[2]) < 0.9 else np.array([0, 1.0, 0])
        u = np.cross(along, guide)
        u /= np.linalg.norm(u)
        v = np.cross(along, u)
        ring = [r * (math.cos(2 * math.pi * k / sides) * u + math.sin(2 * math.pi * k / sides) * v) for k in range(sides)]
        for k in range(sides):
            c, d = ring[k], ring[(k + 1) % sides]
            self.quad([a + d, b + d, b + c, a + c], strip, length * RUN)

    def cell(self, points, k):
        """One picture of the strip "cells" on four points, bottom left first."""
        self.quad(points, "cells", 1 / CELLS, k / CELLS)

    def plate(self, x, y, z, wide, high, k, way):
        """Picture k on an upright face that looks along x."""
        a, b = (y - wide / 2, y + wide / 2) if way > 0 else (y + wide / 2, y - wide / 2)
        self.cell([(x, a, z - high / 2), (x, b, z - high / 2), (x, b, z + high / 2), (x, a, z + high / 2)], k)

    def handrail(self, path, high, strip="galv", rails=2, every=0.12, r=0.0045, thin=2.4):
        """Posts and rails over a path of feet, every so far; thin: how many times farther apart at level 1. The last
        level has none."""
        if self.level == 2:
            return
        for (a, b) in zip(path, path[1:]):
            for k in range(self.pick(rails, 1, 1)):
                h = high * (1 - 0.45 * k)
                self.rod((a[0], a[1], a[2] + h), (b[0], b[1], b[2] + h), r * self.pick(1, 1.3, 1), strip)
        xs, ys, zs = zip(*path)
        count = max(int(round((ys[-1] - ys[0]) / (every * self.pick(1, thin, 1)))), 1)
        for y in np.linspace(ys[0], ys[-1], count + 1):
            x, z = np.interp(y, ys, xs), np.interp(y, ys, zs)
            self.rod((x, y, z - 0.004), (x, y, z + high), r, strip)

    def rubble(self, x, y0, y1, top=-0.05, spread=0.07):
        """Stones heaped round the foot of a pier that reaches x to either side."""
        a, b = (x, y0, x, y1), (x + spread * 0.4, y0 - spread, x + spread * 0.4, y1 + spread)
        ring = [[(-q[0], q[1]), (q[0], q[1]), (q[2], q[3]), (-q[2], q[3])] for q in (a, b)]
        for k in range(4):
            j = (k + 1) % 4
            self.quad([(*ring[1][k], DEEP), (*ring[1][j], DEEP), (*ring[0][j], top), (*ring[0][k], top)],
                      "rock", math.dist(ring[1][k], ring[1][j]) * RUN * 1.6, 0.13 * k)

    def abutment(self, face, half, under, wing, wide=0.045, kerb=0.03, strip="wall", inner=0.30, faces="lrte",
                 apron=0.0, shelves=True):
        """Both ends of a bridge. face: y of the wall towards the river; under: how far the deck's underside lies below
        its surface; wing: (x, y, z) points of the wing wall's top beyond the first, which stands on the face; inner: half
        width of the deck, from where a verge reaches to the wing walls; apron: length of a slope of ballast beyond the end; shelves: draw the walls towards the river."""
        shelf = self.z(face) - under
        path = [(half, face, self.z(face) + kerb)] + list(wing)[self.pick(0, 0, -1):]
        xs, ys, _ = zip(*path)
        far = float(np.interp(self.end, ys, xs))
        for way in (-1, 1):
            a, b = (-half, half) if way > 0 else (half, -half)
            y = way * (face + 0.005)  # behind the ends of the wing walls, so that no two faces share a plane
            if shelves:
                self.quad([(a, y, DEEP), (b, y, DEEP), (b, y, shelf), (a, y, shelf)], strip, 2 * half * RUN, 0.1 + 0.4 * way, (0.12, 1))
            y = way * (self.end - 0.009)
            a, b = (far, -far) if way > 0 else (-far, far)
            self.quad([(a, y, DEEP), (b, y, DEEP), (b, y, self.z(y)), (a, y, self.z(y))], strip, 2 * far * RUN, 0.3)
        start = self.mark()
        self.ribbon(path, wide, DEEP, strip, "top", faces=faces, tall=0.42)
        line = self.stations(face, self.end, ys)
        if self.level == 2:
            line = [q for q in line if q == face or q > face + 0.05]
        for a, b in zip(line, line[1:]):
            za, zb = self.z(a) - 0.006, self.z(b) - 0.006
            self.quad([(np.interp(a, ys, xs), a, za), (np.interp(b, ys, xs), b, zb), (inner, b, zb), (inner, a, za)], "top", (b - a) * RUN)
        self.all_round(start, 0.19)
        if apron:
            start, y0, y1, z0, z1 = self.mark(), self.end - 0.002, self.end + apron, self.z(self.end) - 0.002, -0.02
            top, foot = inner + 0.06, far + 0.02
            mid = [((top + foot) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (-(top + foot) / 2, (y0 + y1) / 2, (z0 + z1) / 2)]
            self.quad([(foot, y1, z1), (-foot, y1, z1), mid[1], mid[0]], "ballast", 0.28)
            self.quad([mid[0], mid[1], (-top, y0, z0), (top, y0, z0)], "ballast", 0.28, 0, (1, 0))
            for x in (-1, 1):
                tri = [(x * top, y0, z0), (x * foot, y0, z1), (x * foot, y1, z1)]
                self.poly(tri if x > 0 else tri[::-1], "ballast", 1, (y0, y1), z1, z0, 0.016)
            self.twin(start, y=-1, slide=0.19)


# ---------------------------------------------------------------- output

SHADING = """		shader = "standard"
		additional_shader_defines = { "STATIC_MAP_MESH" "SEASON_ROAD_SURFACE" }
		shader_file = "gfx/FX/pdxmesh.shader\""""

# vanilla's name: (model file, our mesh, size below which levels 1 and 2 take over as in vanilla's file)
MODELS = {
    "dirtroad_bridge_01_small": ("bridge_road_small", (4.0, 2.0)),
    "dirtroad_bridge_01_medium": ("bridge_road_medium", (5.0, 2.0)),
    "dirtroad_bridge_01_large": ("bridge_road_large", (7.0, 3.5)),
    "railroad_bridge_01_small": ("bridge_rail_girder", (4.0, 2.0)),
    "railroad_bridge_01_medium": ("bridge_rail_warren", (5.0, 2.0)),
    "railroad_bridge_01_large": ("bridge_rail_truss", (10.0, 4.0)),
    "railroad_bridge_02_small": ("bridge_rail_trough", (4.0, 2.0)),
    "railroad_bridge_02_medium": ("bridge_rail_viaduct", (7.0, 3.5)),
    "railroad_bridge_02_large": ("bridge_rail_bowstring", (8.0, 4.0)),
}


def publish(folder, vanilla, model, sheet, percent):
    """Our mesh under cwp_<model>.mesh, and an .asset that takes the place of vanilla's file of the same name."""
    shapes, settings, name = [], [], "cwp_" + model
    files = ["%s_%s.dds" % (TEXTURE, end) for end in ("diffuse", "normal", "properties")]
    for level in range(3):
        shape = "%s_LOD_%dShape" % (name, level)
        shapes.append((shape, level, kit.model(model)(sheet, level), files, "standard"))
        settings.append(kit.SETTING.format(shape=shape, texture=TEXTURE, shading=SHADING))
    pdxblender.export_shapes(folder / (name + ".mesh"), shapes, (0.0, *percent))
    levels = "".join("\t\tlod = { index = %d percent = %s }\n" % (i + 1, q) for i, q in enumerate(percent))
    text = "# Cold War Project: same-name overwrite of vanilla's file, generated by tools/3d/bridges.py\n\n"
    text += "pdxmesh = {\n\tname = \"%s_mesh\"\n\tfile = \"%s.mesh\"\n\n\tlod_percentages = {\n%s\t}\n" % (vanilla, name, levels)
    text += "".join(settings) + "}\n\nentity = {\n\tname = \"%s_entity\"\n\tpdxmesh = \"%s_mesh\"\n}\n" % (vanilla, vanilla)
    (folder / (vanilla + ".asset")).write_bytes(text.encode("utf-8"))


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/infrastructure/bridges"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    for vanilla, (model, percent) in MODELS.items():
        if kit.wanted(model):
            publish(out, vanilla, model, sheet, percent)


if __name__ == "__main__":
    main()
