"""Modernist flats for the housing of city hubs: two slabs and a tower block.

    blender --background --factory-startup --python tools/3d/flats.py -- [OUT_DIR]

Original models and textures. The slabs follow the plain concrete and render blocks built
from the late 1920s onwards (Zeilenbau, later the prefabricated panel block), so they fit 1946
as well as later decades.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np

import kit

TEXTURE = "cwp_flats_01"


def paint():
    """The sheet, 1024 texels square, top to bottom. s runs along a strip, t down it (0 top, 1 bottom).

    Old strips, about 1.36 times as high as before. One storey is one height of the strip:
      panel      4 bays between sealed joints; window at s 0.05..0.20 of the repeat from the left of its bay, t 0.24..0.74.
                 Bays 1 and 3 have a balcony door beside the window and a painted balcony at t 0.62..0.97, with washing or plants
      stairs     4 bays: glazed stairwell with its landings in bay 1, a window in the others
      render     4 bays: window of three lights with a sill, string course at the foot
      gable      3 blank panels, stained; joints at s 0, 1/3, 2/3
      base       4 doors under a slab, each with a lamp; cellar windows between
      roof       felt in 8 laps, gravel, puddles; no objects, so any part of it may be used
      edge       cast concrete;   rail   corrugated balcony front, 48 ribs, handrail at t 0..0.14;   metal   grey steel
    New strips. Those with cells hold separate pictures: picture k of n is quad(points, strip, 1 / n, k / n). The
    pictures are squeezed: the proportion wide : high they are meant for is given.
      entrance   8 cells, 1.5 : 1: 0 double door under a lit slab, 1 glazed porch, 2 door in a tiled frame with letter boxes,
                 3 round arch, 4 wide lobby with glass blocks, 5 cellar door and prams' ramp, 6 way through the block,
                 7 rubbish chute doors
      balcony    8 cells, 1.2 : 1, seen from the front with the room behind: 0 bars, 1 washing, 2 flower boxes, 3 glazed in,
                 4 corrugated front, 5 awning, 6 concrete front with a dish aerial, 7 bicycle and boxes
      garage     8 cells, 1.2 : 1: garage doors in five colours, 5 half open, lit
      shed       4 cells, 5 : 1: bicycles in a rack under a roof, dark behind; 2 and 3 slatted refuse store
      machines   16 cells, 1 : 1: 0..3 fan in a case, 4..7 louvred ventilator, 8..11 duct with flanges, 12..15 cabinet
      discs      16 round pictures, centre at s (k + 0.5) / 16, t 0.5; radius 0.029 in s, 0.46 in t: 0 dish aerial, 1 roof
                 fan, 2 sand pit, 3 roundabout, 4 flower bed, 5 manhole, 6 round window (lit), 7 water tank; then the same
      play       8 cells from above, 2 : 1: 0 sand pit, 1 swings, 2 slide, 3 climbing frame, 4 hopping squares, 5 goal on
                 asphalt, 6 benches round a table, 7 drying green with poles
      cars       32 bays with cars from above, nose up, at t 0.04..0.62, road below; one bay is half as wide as long
      washing    32 cells of cloth that fill the whole face: sheets, shirts and towels in many colours
      fence      0..0.5 wire mesh between concrete posts, 0.5..1 iron railings; dark behind
      hedge      clipped hedge;   leaves   tree leaves, sunlit at t 0;   lawn   grass with worn spots
      paving     two rows of slabs, 24 along
      plain      8 cells of render without windows: grey, sand, white, ochre, dull pink, pale green, blue-grey, brown
      brick      brown brick without windows
    """
    from factories import Canvas  # the brushes

    sheet = Canvas(1024, seed=11)
    rng, size = sheet.rng, sheet.size
    concrete, joint, stone = np.array((147, 143, 133)), (92, 90, 84), (160, 154, 140)
    white, brown = (160, 157, 146), (112, 88, 66)

    def panels(s, count):
        """Precast slabs, each of another batch, with sealed joints."""
        h, wide = s.pixels, size / count
        for k in range(count):
            s.dim(k * wide, 0, wide, h, rng.uniform(0.92, 1.06))
        s.weather(0.045, 90, 30)
        for k in range(count):
            s.dim(k * wide + 6, 5, 4, h - 6, 1.05)
            s.box(k * wide, 0, 5, h, joint, height=-1)
        s.box(0, 0, size, 3, joint, height=-1)
        s.dim(0, 3, size, 2, 1.10)
        s.dim(0, h - 2, size, 2, 0.86)

    def bars(s, x, y, w, h, step=9, colour=(62, 68, 68)):
        """Railing: handrail, uprights, foot."""
        for a in range(int(x), int(x + w), step):
            s.box(a, y, 3, h, colour, 130, light=0, height=2)
        for b, tall in ((y, 2), (y + h - 1, 1)):
            s.box(x, b, w, tall, np.array(colour) * 1.4, 130, light=0, height=3)

    def clothes(s, x, y, w, h):
        while w > 14:
            n = int(rng.integers(14, 34))
            tone = np.array(((176, 172, 160), (132, 62, 54), (92, 112, 134), (160, 144, 100), (104, 122, 98))[rng.integers(5)]) * rng.uniform(0.9, 1.05)
            s.box(x, y, min(n, w), h * rng.uniform(0.6, 1), tone, 200, light=0, height=2)
            x, w = x + n + 4, w - n - 4

    def flowers(s, x, y, w, h=3):
        s.box(x, y, w, h, (66, 84, 46), 210, light=0, height=3)
        for a in rng.integers(x, x + w - 4, w // 8):
            s.box(a, y + rng.integers(0, h), 4, 1, ((158, 58, 54), (186, 158, 74), (170, 150, 156))[rng.integers(3)], light=0)

    s = sheet.strip("panel", 120, concrete, grain=0.03)
    panels(s, 4)
    for k in range(4):
        x, room = k * 256, s.room(0.75)
        if k % 2 == 0:
            s.casement(x + 51, 29, 154, 60, white, 3, (), room, wide=8, sill=stone, over=12, blind=0.3, curtain=0.75, tilt=0.12)
        else:
            s.box(x + 31, 24, 200, 6, (128, 124, 115), height=2)
            s.dim(x + 31, 30, 200, 5, 0.62)
            s.casement(x + 120, 35, 86, 48, white, 2, (), room, wide=8, blind=0.3, curtain=0.7)
            s.casement(x + 51, 33, 62, 80, white, 1, (0.72,), room, wide=9, curtain=0.8)
            s.box(x + 31, 74, 200, 42, (112, 118, 114) if k == 1 else (128, 116, 92), 150, light=0, height=2)
            for a in range(0, 200, 8):
                s.dim(x + 31 + a, 78, 3, 34, 0.80)
            s.box(x + 27, 72, 208, 4, (150, 150, 142), 130, height=3)
            s.dim(x + 27, 76, 208, 2, 0.62)
            s.box(x + 25, 112, 212, 5, stone, height=3)
            s.dim(x + 25, 117, 212, 3, 0.58)
            s.dim(x + 231, 38, 14, 74, 0.80)
            if k == 1:
                clothes(s, x + 128, 58, 96, 14)
            else:
                flowers(s, x + 40, 69, 100)
    s.runs(110, s.SOOT, 0.03, 0.75, 0.26, 12, 0.35)
    s.runs(16, s.RUST, 0.75, 0.1, 0.35, 5, 0.2)

    s = sheet.strip("stairs", 120, concrete, grain=0.03)
    panels(s, 4)
    for k in range(4):
        x = k * 256
        if k == 1:
            s.box(x + 94, 3, 68, 114, stone, height=1)
            s.box(x + 100, 5, 56, 110, (110, 116, 112), 120, height=-1)
            lamp = s.ROOMS[1]
            for i in range(2):
                for j in range(6):
                    s.pane(x + 104 + i * 26, 7 + j * 18, 22, 16, lamp, rng.uniform(0.9, 1.15), 0, 0, 0.12)
            for y in (58, 112):  # landings behind the glass
                s.dim(x + 104, y, 48, 4, 0.55)
            s.line(x + 106, 108, x + 150, 64, 3, (60, 58, 52))
        else:
            s.casement(x + 61, 31, 134, 58, white, 2, (), s.room(0.65), wide=8, sill=stone, over=12, blind=0.25, curtain=0.75, tilt=0.15)
    s.box(3 * 256 + 20, 3, 14, 117, (112, 114, 108), 140, height=3)  # downpipe
    s.dim(3 * 256 + 34, 3, 6, 117, 0.7)
    s.runs(110, s.SOOT, 0.03, 0.75, 0.28, 12, 0.35)

    s = sheet.strip("render", 120, (157, 144, 118), grain=0.03)
    s.weather(0.045, 90, 40)
    s.blots((132, 122, 102), 1.3, 0.5, 70, 24)
    for k in range(4):
        x = k * 256
        s.box(x + 36, 21, 184, 70, (170, 161, 139), height=1)
        s.casement(x + 46, 26, 164, 60, white, 3, (0.30,), s.room(0.6), wide=8, blind=0.3, curtain=0.75, tilt=0.12, sill=stone, over=14)
        if k == 2:
            flowers(s, x + 52, 83, 148, 5)
    s.box(0, 113, size, 7, (128, 120, 104), height=2)
    s.dim(0, 113, size, 1, 1.18)
    s.dim(0, 0, size, 3, 0.80)
    for x, y, w, h in ((228, 60, 26, 40), (716, 8, 44, 14)):  # patched render
        s.dim(x, y, w, h, 1.10)
    s.runs(90, s.SOOT, 0.02, 0.7, 0.26, 12, 0.35)

    s = sheet.strip("gable", 76, concrete, grain=0.03)
    panels(s, 3)
    s.box(208, 3, 14, 73, (112, 114, 108), 140, height=3)
    s.dim(222, 3, 6, 73, 0.7)
    s.blots(s.SOOT, 1.3, 0.3, 90, 30)
    s.blots((104, 108, 88), 1.6, 0.4, 70, 18)
    s.runs(110, s.SOOT, 0.02, 0.5, 0.30, 12, 0.7)

    s = sheet.strip("base", 60, (106, 102, 95), grain=0.03)
    s.courses(4, 60, 10, 24, 0.05, 0.86, 0.84)
    for k in range(4):
        x = k * 256
        s.box(x + 94, 5, 78, 59, (128, 124, 114), height=0)
        s.box(x + 102, 6, 62, 58, (62, 50, 40), 130, height=-2)
        for i in range(2):
            s.box(x + 107 + i * 28, 10, 24, 34, (80, 88, 86), 45, 135, light=150 + 20 * i, height=-2)
            s.box(x + 129 + i * 5, 34, 3, 9, (172, 160, 124), metal=120, light=0, height=1)
        s.box(x + 132, 6, 2, 58, (32, 26, 22), light=0)
        s.box(x + 84, 0, 98, 5, (138, 134, 124), light=0, height=4)
        s.dim(x + 87, 5, 90, 3, 0.55)
        s.box(x + 74, 14, 10, 6, (222, 210, 174), light=220, height=2)
        for a in (12, 200):  # cellar windows
            s.box(x + a, 34, 44, 14, (132, 128, 118), height=1)
            s.box(x + a + 4, 36, 36, 10, (44, 50, 54), 60, 130, light=60 if (k + a) % 3 == 0 else 0, height=-2)
            for i in range(5):
                s.box(x + a + 8 + i * 7, 36, 2, 10, (84, 84, 80), light=0)
    s.runs(60, s.SOOT, 0, 0.5, 0.28, 10, 0.5)
    s.foot(0.2, 0.76)

    s = sheet.strip("roof", 80, (84, 83, 80), rough=215, grain=0.05)
    s.weather(0.06, 80, 30)
    s.blots((112, 107, 97), 0.8, 0.55, 100, 40)
    s.blots((60, 63, 66), 1.7, 0.9, 70, 18, rough=60, spec=130)
    for k in range(8):
        s.dim(k * 128, 0, 4, 84, 0.76)
        s.dim(k * 128 + 4, 0, 2, 84, 1.12)
    for x, y, w, h in ((180, 16, 70, 20), (700, 50, 60, 20), (860, 10, 80, 18)):
        s.dim(x, y, w, h, 0.86)

    s = sheet.strip("edge", 32, (118, 115, 107), grain=0.025)
    s.weather(0.05, 70, 14)
    s.dim(0, 0, size, 3, 1.14)
    s.dim(0, 27, size, 5, 0.84)
    for k in range(8):
        s.dim(k * 128, 0, 3, 32, 0.76)
    s.runs(70, s.SOOT, 0, 0.3, 0.32, 9, 0.7)

    s = sheet.strip("rail", 44, (98, 115, 119), rough=145, grain=0.015)
    s.ribs(48, 0.13)
    for k in range(8):
        s.dim(k * 128, 6, 128, 38, rng.uniform(0.94, 1.05))
        s.box(k * 128, 6, 4, 38, (116, 122, 120), height=2)
    s.box(0, 0, size, 6, (152, 152, 145), 125, height=2)
    s.dim(0, 6, size, 2, 0.60)
    s.dim(0, 41, size, 3, 0.75)
    s.runs(50, s.RUST, 0.15, 0.4, 0.4, 4, 0.5)
    s.runs(40, s.SOOT, 0.15, 0.3, 0.3, 8, 0.6)

    s = sheet.strip("metal", 32, (98, 100, 101), rough=125, spec=120, metal=60, grain=0.02)
    s.dim(0, 0, size, 4, 1.18)
    s.dim(0, 26, size, 6, 0.78)
    s.runs(40, s.RUST, 0, 0.6, 0.4, 5, 0.5)

    # Entrances: eight pictures, 128 texels wide.
    s = sheet.strip("entrance", 48, concrete * 0.94, grain=0.025)
    s.weather(0.04, 60, 20)
    steel, wood = np.array((126, 130, 126)), np.array((108, 74, 48))
    s.box(16, 8, 96, 40, (134, 130, 120), height=1)
    s.doors(30, 12, 68, 36, wood, 2, 170, 0.75)
    s.box(6, 5, 116, 4, stone, height=4)
    s.box(14, 9, 100, 1, (232, 220, 184), light=230, height=3)
    s.box(128 + 8, 2, 112, 46, steel * 0.75, 120, metal=30, height=0)
    for i in range(4):
        s.box(128 + 12 + i * 27, 4, 23, 11, (88, 96, 96), 45, 135, light=150, height=-1)
    s.doors(128 + 12, 17, 104, 31, steel, 4, 185, 0.9)
    s.box(256 + 14, 3, 100, 45, (84, 112, 108), 90, 125, height=1)
    for i in range(1, 12):
        s.dim(256 + 14 + i * 8.3, 3, 1, 45, 0.8)
    for y in range(6, 48, 4):
        s.dim(256 + 14, y, 100, 1, 0.8)
    s.doors(256 + 24, 10, 44, 38, wood * 0.8, 1, 150, 0.7)
    s.box(256 + 76, 18, 30, 16, (104, 108, 104), metal=60, height=2)  # letter boxes
    for i in range(3):
        for j in range(3):
            s.box(256 + 78 + i * 9, 20 + j * 5, 7, 3, (138, 142, 136), height=3)
            s.box(256 + 79 + i * 9, 21 + j * 5, 5, 1, (40, 42, 42))
    s.box(256 + 82, 8, 16, 4, (226, 214, 176), light=220, height=2)
    s.arch(384 + 64, 19, 46, 15, 48, stone, height=2)
    s.arch(384 + 64, 19, 36, 12, 48, (56, 46, 38), height=-2)
    s.doors(384 + 32, 20, 64, 28, (62, 80, 72), 2, 130, 0.5)
    s.arch(384 + 64, 17, 30, 8, 18, (96, 92, 74), rough=50, light=160, height=-1)
    s.box(512 + 4, 4, 120, 44, stone, height=1)
    for i in range(4):
        for j in range(8):
            s.box(512 + 8 + i * 9, 7 + j * 5, 8, 4, np.array((116, 134, 132)) * rng.uniform(0.85, 1.12), 60, 130, light=130, height=-1)
    s.doors(512 + 48, 8, 72, 40, steel, 2, 190, 0.85)
    s.doors(640 + 14, 16, 42, 32, (86, 92, 88), 1, 0, 0)
    s.box(640 + 26, 10, 18, 3, (226, 214, 176), light=215, height=2)
    s.line(640 + 60, 47, 640 + 124, 36, 3, (150, 146, 134), height=2)
    s.line(640 + 60, 36, 640 + 124, 25, 1.6, (70, 76, 76), height=3)
    for i in range(4):
        s.box(640 + 62 + i * 19, 35 - i * 3.2, 2, 11, (70, 76, 76), height=3)
    s.box(768 + 10, 4, 108, 44, (36, 36, 36), 200, height=-3)
    s.box(768 + 34, 16, 60, 32, (118, 126, 118), 200, light=50, height=-3)
    s.box(768 + 34, 38, 60, 10, (96, 102, 80), light=20)
    s.box(768 + 58, 6, 14, 3, (232, 220, 184), light=230)
    for i in range(3):
        s.box(896 + 8 + i * 40, 14, 34, 34, (100, 108, 100), 140, height=1)
        s.shutter(896 + 11 + i * 40, 17, 28, 29, (112, 120, 110), 5)
    s.runs(40, s.SOOT, 0, 0.2, 0.28, 6, 0.4)
    s.foot(0.1, 0.8)

    # Balconies from the front.
    s = sheet.strip("balcony", 48, concrete * 0.96, grain=0.025)
    for k in range(8):
        x, room = k * 128, s.room(0.7)
        s.box(x + 5, 4, 118, 40, (96, 92, 84), height=-3)
        s.dim(x + 5, 4, 118, 5, 0.6)
        if k == 3:
            for i in range(4):
                s.pane(x + 8 + i * 28.5, 6, 26, 21, room or s.ROOMS[2], 1.05, 0.3, 0.6)
        else:
            s.casement(x + 14, 9, 34, 35, white, 1, (), room, wide=5, curtain=0.8)
            s.casement(x + 54, 9, 58, 20, white, 2, (), room, wide=5, blind=0.4, curtain=0.6)
        if k in (0, 1, 2, 7):
            if k == 1:
                clothes(s, x + 10, 13, 106, 15)
                s.box(x + 5, 12, 118, 1, (150, 150, 144), light=0)
            if k == 7:
                s.box(x + 82, 27, 28, 16, (134, 104, 66), light=0, height=0)
                for a in (30, 50):
                    s.spot(x + a, 37, 10, 6, (40, 40, 40), inner=0.7)
                s.line(x + 30, 37, x + 50, 32, 1.6, (132, 58, 48))
            bars(s, x + 4, 27, 120, 17)
            if k == 2:
                flowers(s, x + 8, 26, 112, 5)
        elif k == 5:
            for i in range(12):
                s.box(x + 5 + i * 10, 5, 10, 10, ((150, 96, 58), (176, 168, 144))[i % 2], 200, light=0, height=3)
            s.dim(x + 5, 15, 118, 2, 0.5)
            bars(s, x + 4, 27, 120, 17, 7, (92, 94, 88))
        else:
            tone = {3: (122, 126, 118), 4: (100, 118, 122), 6: (138, 134, 124)}[k]
            s.box(x + 3, 27, 122, 17, tone, 150, light=0, height=2)
            if k != 6:
                for a in range(0, 122, 6):
                    s.dim(x + 3 + a, 28, 2, 16, 0.78)
            s.box(x + 2, 26, 124, 2, (152, 152, 145), light=0, height=3)
            if k == 6:
                s.spot(x + 100, 22, 13, 7, (158, 158, 150), light=0, height=3)
                s.spot(x + 100, 22, 3, 1.6, (72, 72, 70), light=0, height=4)
        s.box(x, 44, 128, 4, stone, light=0, height=3)
        s.dim(x, 47, 128, 1, 0.6)
        s.box(x, 0, 4, 44, (134, 130, 120), light=0, height=2)

    s = sheet.strip("garage", 26, (122, 117, 107), grain=0.025)
    for k, tone in enumerate(((104, 116, 118), (122, 72, 54), (92, 106, 86), (146, 140, 122), (72, 88, 108), (104, 116, 118), (118, 96, 66), (146, 140, 122))):
        x = k * 128
        s.box(x + 7, 2, 114, 24, (74, 72, 67), height=-1)
        if k == 5:
            s.box(x + 11, 10, 106, 16, (96, 82, 58), light=140, height=-3)
            s.box(x + 30, 16, 68, 8, (60, 40, 36), light=40)
            s.box(x + 11, 4, 106, 7, tone, light=0, height=2)
        else:
            s.box(x + 11, 4, 106, 22, tone, 130, height=0)
            for i in range(1, 8) if k % 2 else ():
                s.dim(x + 11 + i * 13, 4, 2, 22, 0.74)
            for y in () if k % 2 else (8, 13, 18, 23):
                s.dim(x + 11, y, 106, 1, 0.74)
            s.box(x + 60, 17, 10, 2, (170, 168, 156), metal=80, height=2)
        s.dim(x + 11, 4, 106, 1, 0.55)
    s.runs(40, s.SOOT, 0, 0.2, 0.3, 5, 0.5)

    s = sheet.strip("shed", 22, (52, 50, 46), rough=190)
    for k in range(4):
        x = k * 256
        if k < 2:
            s.dim(x, 3, 256, 5, 0.6)
            for i in range(14):
                a, tone = x + 14 + i * 17, ((132, 58, 48), (72, 94, 112), (52, 54, 54), (92, 108, 82))[rng.integers(4)]
                for b in (-6, 6):
                    s.spot(a + b, 16, 6, 4.6, (150, 150, 144), inner=0.72)
                s.line(a - 6, 16, a, 10, 1.4, tone)
                s.line(a, 10, a + 6, 16, 1.4, tone)
        else:
            for i in range(32):
                s.box(x + i * 8, 3, 6, 18, np.array((124, 100, 70)) * rng.uniform(0.82, 1.1), 190, height=1)
        for a in (0, 84, 168):
            s.box(x + a, 0, 5, 22, (120, 126, 122), 130, metal=40, height=3)
    s.box(0, 0, size, 3, (112, 118, 114), 130, height=4)
    s.box(0, 20, size, 2, (110, 106, 97), height=0)

    s = sheet.strip("machines", 22, (136, 138, 133), rough=130, spec=115, metal=30, grain=0.015)
    s.machines()

    s = sheet.strip("discs", 28, (108, 104, 95), rough=175, grain=0.02)
    for k in range(16):
        x, kind, y = k * 64 + 32, k % 8, 14
        rim = ((156, 156, 148), (142, 144, 138), (150, 122, 80), (142, 60, 48), (138, 131, 114), (88, 85, 80), (158, 152, 136), (118, 122, 116))[kind]
        s.spot(x, y, 30, 13, rim, height=2)
        if kind == 0:
            for i in range(1, 5):
                s.spot(x, y, 30 - i * 5, 13 - i * 2.2, np.array(rim) * (1.04 - 0.07 * i), height=2 - i)
            s.line(x - 14, y + 7, x, y, 1.4, (80, 80, 76), height=2)
            s.spot(x, y, 4, 2, (60, 60, 58), height=3)
        elif kind == 1:
            s.spot(x, y, 26, 11.2, (30, 31, 32), height=-2)
            for i in range(5):
                a = 2 * np.pi * i / 5
                s.line(x, y, x + 21 * np.cos(a), y + 9 * np.sin(a), 3, (98, 100, 98), height=-1)
            s.spot(x, y, 18, 7.8, (150, 152, 148), inner=0.9, height=1)
        elif kind == 2:
            s.spot(x, y, 26, 11.2, (168, 148, 108), height=0)
            for a, tone in ((-9, (150, 58, 48)), (8, (70, 98, 122))):
                s.box(x + a, y + a // 4, 6, 3, tone, height=2)
        elif kind == 3:
            for i in range(4):
                s.line(x + 26 * np.cos(i * np.pi / 4), y + 11 * np.sin(i * np.pi / 4), x - 26 * np.cos(i * np.pi / 4), y - 11 * np.sin(i * np.pi / 4), 1.8, (176, 158, 92), height=3)
            s.spot(x, y, 8, 3.6, (176, 172, 158), height=3)
        elif kind == 4:
            for f, tone in ((0.88, (62, 78, 42)), (0.78, (156, 62, 58)), (0.52, (62, 78, 42)), (0.42, (184, 158, 76))):
                s.spot(x, y, 30 * f, 13 * f, tone, rough=215, height=1)
        elif kind == 5:
            for f in (0.82, 0.56, 0.3):
                s.spot(x, y, 30 * f, 13 * f, (58, 55, 52), inner=1 - 1 / (13 * f), height=-1)
        elif kind == 6:
            s.spot(x, y, 23, 10, (66, 80, 88), rough=45, spec=135, light=160, height=-2)
            s.line(x - 22, y, x + 22, y, 1.6, white, light=0)
            s.line(x, y - 9, x, y + 9, 1.6, white, light=0)
        else:
            s.spot(x, y, 26, 11.2, (102, 107, 102), height=3)
            s.spot(x + 8, y - 2, 7, 3, (76, 80, 77), height=4)

    s = sheet.strip("play", 24, (104, 108, 66), rough=220, grain=0.05)
    s.weather(0.07, 50, 12)
    sand, red, yellow, blue = (160, 142, 106), (146, 56, 46), (182, 152, 66), (68, 96, 122)
    for k in range(8):
        x = k * 128
        s.box(x + 6, 2, 116, 20, {0: (122, 94, 62), 4: (112, 110, 104), 5: (92, 91, 88), 7: (92, 104, 58)}.get(k, sand), 215)
        if k == 0:
            s.box(x + 11, 4, 106, 16, sand)
            for a, y, tone in ((30, 8, red), (62, 13, blue), (92, 7, yellow)):
                s.box(x + a, y, 8, 3, tone, height=2)
        elif k == 1:
            s.box(x + 18, 6, 92, 2, red, height=4)
            for i in range(4):
                s.box(x + 26 + i * 21, 11, 10, 3, (52, 50, 48), height=2)
                s.dim(x + 26 + i * 21, 16, 12, 2, 0.7)
        elif k == 2:
            s.box(x + 16, 8, 26, 9, blue, height=4)
            s.box(x + 42, 10, 66, 5, (164, 166, 162), 70, 135, metal=120, height=3)
            s.dim(x + 42, 16, 66, 2, 0.6)
        elif k == 3:
            for i in range(5):
                s.box(x + 28 + i * 17, 4, 3, 16, yellow, height=3)
            for y in (4, 9, 14, 19):
                s.box(x + 28, y, 71, 1, red, height=4)
        elif k == 4:
            for i in range(8):
                s.box(x + 14 + i * 12, 8 if i % 3 else 5, 10, 7 if i % 3 else 6, ((166, 160, 144), (134, 128, 116))[i % 2])
                if i % 3 == 0:
                    s.box(x + 14 + i * 12, 12, 10, 6, (166, 160, 144))
        elif k == 5:
            s.box(x + 10, 4, 108, 16, (166, 164, 154))
            s.box(x + 13, 5, 102, 14, (92, 91, 88))
            s.box(x + 63, 5, 2, 14, (166, 164, 154))
            s.spot(x + 64, 12, 15, 5, (166, 164, 154), inner=0.8)
        elif k == 6:
            for y in (4, 17):
                s.box(x + 34, y, 60, 3, (128, 94, 60), height=2)
            s.box(x + 40, 9, 48, 6, (146, 142, 132), height=3)
        else:
            for a in (16, 108):
                for y in (5, 17):
                    s.box(x + a, y, 4, 2, (150, 152, 146), height=4)
            for y, h in ((5, 3), (12, 4), (17, 2)):
                clothes(s, x + 24, y, 80, h)

    s = sheet.strip("cars", 26, (84, 83, 80), rough=210, grain=0.04)
    s.weather(0.06, 70, 12)
    for k in range(32):
        s.box(k * 32, 1, 2, 15, (160, 157, 145))
        if k < 16:
            s.box(k * 64 + 8, 21, 30, 1, (156, 153, 142))
    s.cars(32, 1, 16)

    s = sheet.strip("washing", 10, white, rough=210, grain=0.02)
    for k in range(32):
        tone = np.array(((174, 171, 160), (136, 64, 56), (92, 114, 136), (164, 146, 100), (106, 124, 100), (170, 166, 154), (126, 92, 112))[(k * 3) % 7])
        s.box(k * 32, 0, 32, 10, tone * rng.uniform(0.9, 1.08))
        if k % 4 == 1:
            for i in range(3):
                s.dim(k * 32 + 4 + i * 10, 0, 4, 10, 0.72)
        s.dim(k * 32, 0, 32, 1, 1.12)
    s.colour *= (1 + 0.08 * np.sin(s.across * 0.9))[None, :, None]

    s = sheet.strip("fence", 12, (58, 62, 48), rough=190, grain=0.04)
    mesh = ((s.across + s.down * 2) % 8 < 1.6) | ((s.across - s.down * 2) % 8 < 1.6)
    s.put(mesh * (s.across < 512) * 0.8, (128, 132, 126), rough=130)
    for k in range(8):
        s.box(k * 64, 0, 7, 12, (146, 142, 131), height=3)
    for k in range(64):
        s.box(512 + k * 8, 1, 3, 11, (36, 40, 40), 130, height=2)
    for y in (2, 9):
        s.box(512, y, 512, 1, (48, 53, 52), 130, height=3)

    s = sheet.strip("hedge", 10, (60, 75, 40), rough=225, spec=60, grain=0.10)
    s.foliage(10, 4, 0.62)
    s = sheet.strip("leaves", 10, (66, 82, 42), rough=215, spec=60, grain=0.10)
    s.foliage(14, 5, 0.70)
    s = sheet.strip("lawn", 12, (82, 92, 52), rough=225, spec=60, grain=0.07)
    s.weather(0.09, 50, 10)
    s.blots((122, 108, 76), 1.4, 0.6, 40, 8)

    s = sheet.strip("paving", 14, (128, 122, 110), rough=200, grain=0.03)
    s.courses(0, 14, 7, 24, 0.08, 0.72, 0.72)
    s.blots((86, 88, 66), 1.4, 0.4, 20, 5)

    s = sheet.strip("plain", 16, (150, 146, 136), grain=0.025)
    for k, tone in enumerate(((146, 143, 134), (158, 144, 116), (168, 165, 154), (162, 132, 84), (152, 116, 100), (122, 134, 112), (112, 124, 130), brown)):
        s.colour[:, k * 128:k * 128 + 128] *= np.array(tone) / (150, 146, 136)
    s.weather(0.05, 60, 16)
    s.runs(60, s.SOOT, 0, 0.3, 0.25, 6, 0.8)

    s = sheet.strip("brick", 12, (112, 84, 66), grain=0.03)
    s.courses(0, 12, 3, 96, 0.13)
    s.weather(0.05, 60, 16)
    return sheet.done()


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/cwp_housing"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    for name in ("cwp_flats_slab_01", "cwp_flats_slab_02", "cwp_flats_tower_01"):
        if not kit.wanted(name):
            continue
        build = kit.model(name[4:].replace("tower_01", "tower"))
        kit.publish(out, name, TEXTURE, [build(sheet, i) for i in range(3)], yard="home", yard_half=0.5, world_half=0.8,
                    source="flats.py")


if __name__ == "__main__":
    main()
