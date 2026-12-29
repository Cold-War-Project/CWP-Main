"""Barracks, naval base, trade centre, company offices and construction yard for the city hubs.

    blender --background --factory-startup --python tools/3d/civic.py -- [OUT_DIR] [mesh names]

Original models and textures, generic designs of the postwar decades. Two trim sheets: cwp_civic_01 (barracks, naval
base, construction yard) and cwp_civic_02 (trade centre, company headquarters and branch). Both begin with the same
strips for ground, roofs, vehicles and plain paint, see paint_common().
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np

import factories
import kit
from factories import BAYS, DEEP, Canvas
from models.factory_sawtooth import along, beside, car, cell, crate, goods, heap, lathe, parapet, skinned, stand, upright

EDGE = 0.94  # half the side of the paved plot
LOW, MID, HIGH = 0.012, 0.0165, 0.0210  # layers of paving; closer together they would flicker

# Plain painted surfaces: cells of the strip "tones".
TONES = {"white": (164, 162, 152), "cream": (158, 148, 122), "yellow": (166, 134, 52), "ochre": (146, 116, 66),
         "orange": (158, 92, 46), "red": (132, 50, 40), "maroon": (92, 48, 42), "blue": (58, 84, 112),
         "navy": (42, 54, 72), "teal": (66, 102, 104), "green": (62, 88, 66), "olive": (86, 88, 58),
         "drab": (64, 67, 47), "sand": (150, 134, 102), "brown": (92, 72, 54), "wood": (134, 106, 72),
         "black": (36, 37, 38), "dark": (58, 61, 63), "grey": (98, 101, 101), "silver": (136, 140, 139),
         "ship": (112, 122, 128), "bronze": (92, 74, 52), "gold": (156, 126, 66), "stone": (138, 130, 114),
         "lamp": (222, 212, 180), "beacon": (184, 62, 46), "glass": (44, 56, 64), "sky": (92, 114, 126),
         "tyre": (30, 30, 30), "line": (168, 166, 154), "moss": (84, 92, 60), "rust": (112, 72, 48)}


def tone(name):
    """Skin (see skinned() in factory_sawtooth) of one plain colour."""
    return "tones", 0.012, (list(TONES).index(name) + 0.32) / 32, (0.25, 0.75)


# ---------------------------------------------------------------- textures

def paint_common(sheet):
    """Strips that both sheets have. s runs along a strip, t down it (0 top, 1 bottom).

      paving    3 rows of slabs
      asphalt   32 parking bays at t 0.05..0.5, plain road at t 0.5..1 with a broken line at t 0.75
      grass     lawn;   leaves   tree crowns, sunlit at t 0
      concrete  cast, board marks, a joint every 1/4;   roof   felt, no objects
      steel     dark painted steel with rivets
      tones     32 cells of plain weathered paint, see tone()
      machines  16 cells: 0..3 fan, 4..7 louvres, 8..11 duct, 12..15 cabinet
      doors     8 cells, 1.5 : 1: 0 olive sliding doors, 1 roller shutter, 2 glazed doors under a lamp, 3 small steel
                door with a lamp, 4 louvred doors, 5 folding doors with panes, 6 open bay with goods, lit, 7 dark opening
      trucks    16 cells: 0..3 load sides 3 : 1 (white, blue, olive canvas, planks), 4..7 cab sides, front to the left
                (red, blue, olive, ochre), 8..11 their fronts, 12 rear doors, 13 grille, 14 tank side, 15 wheels in the dark
      cars      32 bays with cars from above, nose up, for car() of factory_sawtooth; 28..31 are yellow taxis
      discs     8 pictures twice, centre at s (k + 0.5) / 16: 0 roof fan, 1 dish aerial, 2 landing pad, 3 round window,
                4 flower bed, 5 fountain basin, 6 manhole, 7 tyre tread
      fence     wire mesh in a steel frame, a post every 1/16
    """
    BAYS.update(doors=8, machines=16, trucks=16, fence=16)
    rng, size = sheet.rng, sheet.size

    s = sheet.strip("paving", 36, (126, 121, 110), rough=200, grain=0.03)
    for row in range(3):
        for k in range(24):
            a, b, y = round(k * size / 24), round((k + 1) * size / 24), row * 12
            s.dim(a, y, b - a, 12, rng.uniform(0.88, 1.09))
            s.dim(a, y, 2, 12, 0.74)
        s.dim(0, y, size, 1, 0.72)
    s.weather(0.06, 80, 24)
    s.blots((82, 77, 69), 1.4, 0.45, 30, 10)

    s = sheet.strip("asphalt", 30, (84, 83, 80), rough=210, grain=0.05)
    s.weather(0.07, 70, 16)
    s.blots((62, 61, 60), 1.2, 0.6, 40, 8)
    for x, w in ((180, 90), (520, 60), (800, 110)):
        s.dim(x, 17, w, 9, 0.82)
    for k in range(32):
        s.box(k * 32, 2, 2, 12, (156, 154, 144))
        s.dim(k * 32 + rng.integers(8, 20), 7, 8, 3, 0.8)
    for k in range(16):
        s.box(k * 64 + 8, 22, 30, 1, (158, 156, 146))

    s = sheet.strip("grass", 22, (82, 92, 52), rough=220, spec=60, grain=0.09)
    s.weather(0.12, 50, 16)
    s.blots((112, 104, 68), 1.0, 0.55, 40, 12)
    s = sheet.strip("leaves", 12, (66, 82, 42), rough=215, spec=60, grain=0.10)
    s.foliage()

    s = sheet.strip("concrete", 34, (138, 133, 121), grain=0.03)
    for y in range(4, 34, 5):
        s.dim(0, y, size, 1, 0.94)
    s.weather(0.05, 60, 16)
    for k in range(4):
        s.dim(k * 256, 0, 2, 34, 0.76)
    s.dim(0, 0, size, 2, 1.10)
    s.blots(s.SOOT, 1.5, 0.35, 40, 14)
    s.runs(70, s.SOOT, 0, 0.3, 0.30, 5, 0.7)
    s.foot(0.2, 0.84)

    s = sheet.strip("roof", 40, (90, 88, 84), rough=215, grain=0.05)
    s.weather(0.06, 70, 24)
    s.blots((114, 109, 100), 0.9, 0.5, 80, 26)
    s.blots((64, 66, 68), 1.6, 0.8, 50, 14, rough=80, spec=125)
    for k in range(8):
        s.dim(k * 128, 0, 2, 40, 0.76)
        s.dim(k * 128 + 2, 0, 2, 40, 1.10)

    s = sheet.strip("steel", 16, (72, 77, 78), rough=145, spec=115, metal=40, grain=0.02)
    s.weather(0.07, 40, 12)
    s.dim(0, 0, size, 1, 1.25)
    s.rivets(3, 16, 1.35)
    s.blots(s.RUST, 1.4, 0.6, 22, 7)
    s.runs(50, s.RUST, 0, 0.5, 0.4, 3, 0.6)

    s = sheet.strip("tones", 20, (120, 120, 120), rough=135, spec=112, grain=0.02)
    for k, (name, colour) in enumerate(TONES.items()):
        s.box(k * 32, 0, 32, 20, colour, light={"lamp": 220, "beacon": 200}.get(name, 0))
        if name in ("glass", "sky"):
            s.box(k * 32, 0, 32, 20, colour, 45, 135)
    s.weather(0.05, 16, 8)

    s = sheet.strip("machines", 26, (132, 135, 130), rough=130, spec=115, metal=30, grain=0.015)
    s.machines()

    s = sheet.strip("doors", 40, (120, 116, 106), grain=0.02)
    s.weather(0.04, 50, 16)
    for a in (8, 66):
        s.box(a, 5, 55, 35, (86, 92, 66), height=1)
        for i in range(5):
            s.dim(a + i * 11, 5, 1, 35, 0.74)
        s.line(a + 2, 38, a + 53, 7, 2.5, (104, 110, 82), height=2)
        s.box(a + 8, 9, 38, 6, (66, 80, 86), 48, 132, light=100, height=0)
    s.box(4, 2, 120, 3, (74, 78, 74), height=3)
    s.box(128 + 8, 3, 112, 5, (112, 112, 106), height=2)
    s.shutter(128 + 12, 8, 104, 32, (112, 126, 128), 3)
    s.box(256 + 6, 3, 116, 37, (70, 74, 74), height=0)
    s.doors(256 + 10, 13, 108, 27, (122, 126, 124), 4, 190, 0.9)
    for i in range(4):
        s.box(256 + 11 + i * 27, 5, 25, 7, (92, 100, 98), 45, 135, light=170, height=-2)
    s.box(384 + 40, 8, 46, 32, (96, 92, 84), height=1)
    s.doors(384 + 44, 10, 38, 30, (76, 90, 92), 1, 0, 0)
    s.box(384 + 52, 3, 22, 3, (226, 214, 176), light=220, height=2)
    for a in (12, 66):
        s.box(512 + a, 4, 50, 36, (104, 114, 110), height=1)
        for y in range(8, 37, 3):
            s.box(512 + a + 5, y, 40, 1, (48, 54, 53), height=-1)
    s.box(640 + 8, 3, 112, 37, (58, 64, 62), height=0)
    s.doors(640 + 12, 6, 104, 34, (88, 104, 108), 5, 120, 0.45, 2)
    s.box(768 + 10, 4, 108, 36, (98, 84, 60), 150, light=150, height=-3)
    s.dim(768 + 10, 4, 108, 5, 0.6)
    for i in range(5):
        h = int(rng.integers(9, 22))
        s.box(768 + 14 + i * 20, 40 - h, 17, h, np.array((132, 102, 66)) * rng.uniform(0.7, 1.1), light=70)
    s.box(896 + 4, 2, 120, 38, (32, 32, 32), 190, height=-3)
    s.foot(0.10, 0.82)

    s = sheet.strip("trucks", 22, (150, 146, 134), rough=100, spec=122, grain=0.012)
    for k, colour in enumerate(((164, 161, 150), (72, 96, 116), (88, 90, 60), (124, 98, 68))):
        s.box(k * 64, 0, 64, 22, colour)
        for i in range(8):
            s.dim(k * 64 + i * 8, 1, 1, 19, (0.86, 0.86, 0.78, 0.7)[k])
        s.dim(k * 64, 0, 64, 2, 1.12)
        s.dim(k * 64, 18, 64, 4, 0.62)
    for y in (5, 11):
        s.dim(192, y, 64, 1, 0.5)
    for k, name in enumerate(("red", "blue", "olive", "ochre")):
        colour, a, b = np.array(TONES[name], float) * 1.06, 256 + k * 64, 512 + k * 64
        s.box(a, 0, 128 // 2, 22, colour, 85, 130)
        s.dim(a, 0, 64, 2, 1.18)
        s.box(a + 8, 4, 34, 7, (58, 72, 80), 42, 138, height=-1)
        s.box(a + 46, 2, 1, 17, colour * 0.55)
        s.box(a + 34, 13, 5, 1, (170, 170, 162), metal=90)
        s.spot(a + 24, 22, 15, 6, (28, 28, 28), rough=210)
        s.box(b, 0, 64, 22, colour, 85, 130)
        s.box(b + 5, 3, 54, 7, (58, 72, 80), 42, 138, height=-1)
        s.box(b + 31, 3, 2, 7, colour * 0.7)
        s.box(b + 18, 13, 28, 4, (46, 46, 44))
        for c in (5, 49):
            s.box(b + c, 13, 10, 4, (224, 218, 196), 60, 135, light=120, height=1)
        s.box(b, 18, 64, 4, (104, 104, 100), metal=30, height=2)
    s.box(768 + 2, 1, 60, 17, (152, 148, 136), height=1)
    s.box(768 + 31, 1, 2, 17, (80, 80, 76))
    for b in (14, 48):
        s.box(768 + b, 1, 2, 17, (92, 94, 92), metal=80, height=2)
    s.box(768, 18, 64, 4, (52, 52, 50))
    s.box(832, 0, 64, 22, (46, 48, 47))
    for y in range(1, 22, 3):
        s.box(832, y, 64, 1, (108, 112, 108), height=2)
    s.colour[:, 896:960] = np.array((158, 158, 150)) * np.interp(np.arange(22), (0, 5, 12, 21), (0.9, 1.15, 0.85, 0.48))[:, None, None]
    for i in range(4):
        s.dim(896 + i * 16, 0, 1, 22, 0.75)
    s.box(960, 0, 64, 22, (34, 34, 34), 200)
    for c in (12, 34, 52):
        s.spot(960 + c, 13, 9, 9, (22, 22, 22), rough=215)
        s.spot(960 + c, 13, 4, 4, (112, 112, 106), height=1)
    s.runs(40, (84, 78, 68), 0.1, 0.5, 0.35, 3, 0.6)

    s = sheet.strip("cars", 24, (84, 83, 80), rough=210, grain=0.04)
    s.cars(32, 1, 15, gaps=0)
    shade = s.colour[1:15, 896:].mean(-1, keepdims=True)
    s.colour[1:15, 896:] = np.where(s.height[1:15, 896:, None] == 3, s.colour[1:15, 896:], np.array((186, 144, 48)) * np.clip(shade / shade.mean(), 0.5, 1.15))

    s = sheet.strip("discs", 32, (104, 100, 92), rough=170, grain=0.02)
    dark = (32, 33, 34)
    for k in range(16):
        x, y, kind = k * 64 + 32, 16, k % 8
        if kind == 0:
            s.spot(x, y, 30, 15, (142, 144, 140), rough=120, metal=60, height=2)
            s.spot(x, y, 26, 13, dark, height=-2)
            for i in range(5):
                a = 2 * math.pi * i / 5
                s.line(x, y, x + 21 * math.cos(a), y + 10.5 * math.sin(a), 3.2, (98, 100, 98), height=-1)
            for f in (0.45, 0.72):
                s.spot(x, y, 26 * f, 13 * f, (150, 152, 148), inner=1 - 0.7 / (13 * f), height=1)
        elif kind == 1:
            for i in range(5):
                f = 1 - i * 0.18
                s.spot(x, y, 30 * f, 15 * f, np.array((164, 164, 156)) * (1.04 - 0.07 * i), rough=130, height=2 - i)
            for a in range(4):
                s.line(x, y, x + 28 * math.cos(a * 1.57 + 0.4), y + 14 * math.sin(a * 1.57 + 0.4), 1, (120, 121, 116))
        elif kind == 2:
            s.spot(x, y, 32, 16, (92, 94, 92), rough=190)
            s.spot(x, y, 28, 14, (168, 150, 84), inner=0.88)
            for a in (-9, 9):
                s.line(x + a, y - 6, x + a, y + 6, 3, (176, 174, 164))
            s.line(x - 9, y, x + 9, y, 2, (176, 174, 164))
        elif kind == 3:
            s.spot(x, y, 30, 15, (150, 146, 134), height=2)
            s.spot(x, y, 24, 12, (64, 78, 86), rough=45, spec=135, light=160, height=-2)
        elif kind == 4:
            s.spot(x, y, 30, 15, (136, 128, 110), height=2)
            for f, colour in ((0.88, (62, 78, 42)), (0.78, (160, 62, 54)), (0.52, (62, 78, 42)), (0.42, (176, 156, 78))):
                s.spot(x, y, 30 * f, 15 * f, colour, rough=215, height=1)
        elif kind == 5:
            s.spot(x, y, 31, 15.5, (56, 90, 98), rough=30, spec=140)
            for f, t in ((0.8, 1.2), (0.7, 1.0), (0.42, 1.35), (0.3, 1.1)):
                s.spot(x, y, 30 * f, 15 * f, np.array((56, 90, 98)) * t, rough=30, spec=140, height=0)
        elif kind == 6:
            s.spot(x, y, 30, 15, (88, 84, 79), rough=140, metal=70, height=1)
            for f in (0.82, 0.56, 0.30):
                s.spot(x, y, 30 * f, 15 * f, (58, 55, 52), inner=1 - 1.0 / (15 * f), height=-1)
        else:
            s.spot(x, y, 31, 15.5, (30, 30, 30), rough=215)
            s.spot(x, y, 16, 8, (104, 102, 94), height=1)

    s = sheet.strip("fence", 12, (64, 68, 62), rough=170)
    mesh = ((s.across + s.down * 2) % 8 < 2) | ((s.across - s.down * 2) % 8 < 2)
    s.put(mesh * 0.8, (112, 118, 110))
    for k in range(16):
        s.box(k * 64, 0, 5, 12, (138, 138, 128), height=3)
    s.box(0, 0, size, 2, (128, 130, 122), height=2)
    s.box(0, 10, size, 2, (112, 108, 97), height=2)


def paint_works():
    """cwp_civic_01, 1024 texels square: the strips of paint_common() and these. Windows to a repeat are in BAYS.

      barrack   rendered sand wall, 16 olive windows of two lights, brick foot
      brickwin  8 bays of brick: two sash windows each, stone sills and string course
      timber    16 windows in olive boarding
      naval     8 bays: ribbon window in pale concrete with a blue-grey band
      clad      8 bays of blue-grey sheeting below a band of glazing
      corr      corrugated steel, olive to grey, laps and rust;   tile   dull red pantiles, ridge at t 0
      camo      garnished camouflage net;   plaster   pale render
      scaffold  tubes, planks and netting, 32 fields
      panels    8 cells: 0..3 wall panel with a window hole, 4 and 5 blank panel, 6 and 7 panels seen on edge
      earth     trodden yard, one wheel track at t 0.7..0.95;   sand, gravel   heaps
      lattice   yellow lattice girder, dark between, 32 fields;   truss   the same in grey
      silo      pale ribbed steel with bands and a ladder at s 0.5;   boards   sawn timber or shuttering
      goods     16 cells: 0..3 crates, 4..7 sacks, 8..11 drums, 12..15 pipes or logs seen from the end
      hull      ship's side: grey over a red foot;   mesh   radar aerial;   hazard   yellow and black
    """
    BAYS.update(barrack=16, brickwin=8, timber=16, naval=8, clad=8, scaffold=32, lattice=32, truss=32, panels=8, goods=16)
    sheet = Canvas(1024, seed=61)
    rng, size = sheet.rng, sheet.size
    brick, stone, olive = np.array((122, 80, 63)), np.array((150, 141, 122)), (88, 92, 66)
    paint_common(sheet)

    s = sheet.strip("barrack", 58, (156, 141, 108), grain=0.025)
    s.weather(0.05, 60, 30)
    s.box(0, 48, size, 10, brick, height=1)
    s.courses(48, 58, 3, 102, 0.12)
    for k in range(16):
        s.casement(k * 64 + 15, 13, 36, 27, olive, 2, (0.5,), s.room(0.6), sill=stone, over=4, blind=0.2, curtain=0.2, tilt=0.15)
        if k % 4 == 3:
            s.box(k * 64 + 59, 0, 4, 58, (84, 88, 74), height=3)
    s.moulding(0, (0.5, 0.62, 0.78), (150, 136, 106))
    s.blots(s.SOOT, 1.4, 0.35, 40, 16)
    s.runs(90, s.SOOT, 0.05, 0.7, 0.32, 4, 0.35)
    s.foot(0.2, 0.76)

    s = sheet.strip("brickwin", 58, brick, grain=0.025)
    s.courses(0, 58, 3, 102, 0.13)
    s.weather(0.05, 70, 40)
    for k in range(16):
        x = k * 64
        s.box(x + 14, 9, 38, 3, stone, height=2)
        s.casement(x + 16, 12, 34, 32, (160, 156, 142), 2, (0.33, 0.66), s.room(0.6), sill=stone, over=4, blind=0.35, curtain=0.15)
        if k % 4 == 0:
            s.box(x + 2, 4, 5, 54, (80, 88, 84), height=3)
    s.moulding(0, (1.14, 1.04, 0.9, 0.62), stone)
    s.runs(80, s.SOOT, 0.08, 0.7, 0.40, 4, 0.3)
    s.foot(0.10, 0.80)

    s = sheet.strip("timber", 34, (92, 94, 66), rough=185, grain=0.03)
    for y in range(0, 34, 4):
        s.dim(0, y, size, 1, 0.74)
    for k in range(16):
        s.dim(k * 64, 0, 64, 34, rng.uniform(0.93, 1.06))
        s.casement(k * 64 + 15, 8, 34, 15, (158, 152, 130), 3, (), s.room(0.6), sill=(120, 118, 92), over=2)
    s.weather(0.06, 40, 20)
    s.dim(0, 0, size, 3, 0.6)
    s.runs(80, s.SOOT, 0.1, 0.5, 0.35, 4, 0.5)
    s.foot(0.2, 0.74)

    s = sheet.strip("naval", 58, (152, 152, 144), grain=0.02)
    s.weather(0.04, 80, 30)
    for k in range(8):
        x, room = k * 128, s.room(0.7)
        s.dim(x, 0, 128, 58, rng.uniform(0.96, 1.03))
        s.box(x + 7, 12, 121, 28, (86, 94, 98), height=-1)
        for i in range(3):
            s.pane(x + 10 + i * 39, 14, 37, 24, room if rng.random() < 0.85 else None, 1.0, 0.35, 0.1, 0.15)
        s.box(x, 0, 7, 58, (164, 163, 154), light=0, height=2)
        s.dim(x + 7, 0, 3, 58, 0.70)
    s.box(0, 40, size, 2, (170, 169, 160), light=0, height=3)
    s.dim(0, 42, size, 3, 0.68)
    s.box(0, 51, size, 4, (82, 102, 120), height=1)
    s.box(0, 0, size, 3, (164, 163, 154), light=0, height=2)
    s.runs(100, (100, 98, 90), 0.74, 0.04, 0.4, 4, 0.25)
    s.runs(24, s.RUST, 0.72, 0.03, 0.4, 2, 0.25)

    s = sheet.strip("clad", 50, (104, 120, 126), rough=150, spec=112, grain=0.02)
    for k in range(32):
        s.dim(k * 32, 18, 32, 32, rng.uniform(0.9, 1.07))
    s.ribs(128, 0.10)
    for k in range(8):
        s.steelwork(k * 128 + 6, 5, 122, 13, 8, 2, (138, 144, 140), (74, 90, 96), 0.7, 150, 0.03, 0.3)
        s.box(k * 128, 0, 7, 50, (74, 86, 92), light=0, height=2)
        s.dim(k * 128 + 7, 0, 3, 50, 0.68)
    s.box(0, 0, size, 4, (82, 94, 100), light=0, height=2)
    s.dim(0, 18, size, 2, 0.6)
    s.box(0, 45, size, 5, (124, 119, 108), light=0, height=1)
    s.blots(s.RUST, 1.5, 0.6, 26, 14)
    s.runs(80, s.RUST, 0.35, 0.4, 0.38, 4, 0.4)
    s.foot(0.18, 0.76)

    s = sheet.strip("corr", 42, (108, 112, 92), rough=150, spec=112, grain=0.02)
    for k in range(16):
        for y in (0, 21):
            s.dim(k * 64, y, 64, 21, rng.uniform(0.86, 1.10))
    s.ribs(128, 0.12)
    for y in (0, 21):
        s.dim(0, y, size, 1, 0.64)
    s.weather(0.06, 60, 30)
    s.blots(s.RUST, 1.2, 0.65, 34, 16)
    s.runs(90, s.RUST, 0.02, 0.6, 0.42, 4, 0.5)

    s = sheet.strip("tile", 28, (128, 77, 57), rough=195, grain=0.03)
    s.courses(0, 28, 4, 128, 0.10, 0.80, 0.70, lap=True)
    s.weather(0.07, 60, 20)
    s.box(0, 0, size, 2, (138, 86, 64), height=2)
    s.moss(0.45, 1.1)
    s.blots(s.SOOT, 1.0, 0.4, 50, 14)

    s = sheet.strip("camo", 34, (86, 92, 58), rough=220, spec=60, grain=0.10)
    s.blots((122, 104, 70), 0.5, 1.0, 60, 18)
    s.blots((58, 66, 42), 0.6, 1.0, 50, 16)
    s.blots((84, 64, 46), 1.3, 0.9, 40, 12)
    s.colour *= np.clip(1 + 0.25 * s.noise(4, 3), 0.45, 1.5)[..., None]
    s.height[:] = s.noise(5, 4)

    s = sheet.strip("plaster", 22, (160, 156, 143), grain=0.02)
    s.weather(0.05, 60, 16)
    s.blots(s.SOOT, 1.4, 0.35, 40, 14)
    s.runs(60, s.SOOT, 0, 0.3, 0.30, 5, 0.7)
    s.dim(0, 0, size, 1, 1.1)
    s.foot(0.2, 0.8)

    s = sheet.strip("scaffold", 28, (60, 62, 58), rough=205, grain=0.05)
    for k in range(32):
        if k % 6 in (0, 1, 2):  # netting
            s.box(k * 32, 1, 32, 23, np.array((86, 108, 92)) * rng.uniform(0.9, 1.1))
        if k % 5 == 3:
            s.line(k * 32, 23, k * 32 + 32, 3, 1.8, (148, 146, 138), metal=60, height=1)
        s.box(k * 32, 0, 3, 28, (160, 158, 148), rough=110, metal=80, height=2)
        s.dim(k * 32 + 3, 0, 2, 28, 0.60)
    for y, h, colour in ((8, 1, (152, 150, 142)), (15, 1, (152, 150, 142)), (24, 4, (142, 114, 76))):
        s.box(0, y, size, h, colour, height=2)
    s.weather(0.08, 30, 16)

    s = sheet.strip("panels", 34, (150, 145, 132), grain=0.03)
    s.weather(0.05, 40, 16)
    for k in range(4):
        s.box(k * 128 + 40, 7, 50, 17, (44, 46, 46), height=-3)
        s.box(k * 128 + 38, 24, 54, 2, (164, 159, 146), height=2)
    for k in range(8):
        if k > 5:
            for i in range(12):
                s.box(k * 128 + i * 11 + 8, 0, 3, 34, (60, 58, 54), height=-2)
        for x in (0, 124):
            s.dim(k * 128 + x, 0, 4, 34, 0.7)
        s.dim(k * 128, 0, 128, 2, 1.14)
    s.runs(60, s.SOOT, 0, 0.5, 0.32, 4, 0.5)

    s = sheet.strip("earth", 34, (122, 106, 82), rough=220, spec=70, grain=0.05)
    s.weather(0.10, 60, 14)
    s.blots((92, 80, 64), 0.6, 0.7, 70, 9)
    s.blots((74, 72, 68), 1.7, 0.8, 40, 8, rough=60, spec=130)
    s.blots((140, 126, 100), 0.7, 0.6, 50, 12)
    for y in (25, 30):  # one track, along the lowest quarter
        s.put(np.clip(1.5 - abs(s.down - y - 0.7 * np.sin(s.across / size * 6 * np.pi)), 0, 1) * 0.6, (84, 74, 60), height=-1)
    for name, colour, grain in (("sand", (146, 126, 90), 0.05), ("gravel", (112, 109, 102), 0.11)):
        s = sheet.strip(name, 16, colour, rough=225, spec=50, grain=grain)
        s.weather(0.07, 7, 6)

    for name, colour in (("lattice", np.array((178, 138, 46))), ("truss", np.array((122, 128, 128)))):
        s = sheet.strip(name, 16, (54, 56, 52), rough=170)
        for k in range(32):
            a, b = (13, 2) if k % 2 else (2, 13)
            s.line(k * 32, a, k * 32 + 32, b, 3, colour * 0.9, rough=140, height=2)
            s.box(k * 32 - 1, 0, 3, 16, colour * 0.86, height=2)
        s.box(0, 0, size, 3, colour * 1.04, 140, height=3)
        s.box(0, 13, size, 3, colour * 0.8, 140, height=3)
        s.runs(40, s.RUST, 0, 0.5, 0.4, 3, 0.6)

    s = sheet.strip("silo", 40, (152, 151, 142), rough=135, spec=115, metal=20, grain=0.015)
    s.ribs(64, 0.05)
    for y in (0, 13, 26):
        s.box(0, y, size, 2, (124, 125, 119), height=2)
        s.dim(0, y + 2, size, 1, 0.74)
    for a in (500, 522):
        s.box(a, 0, 3, 40, (74, 78, 78), height=3)
    for y in range(1, 40, 3):
        s.box(500, y, 24, 1, (84, 88, 88), height=3)
    s.weather(0.05, 60, 30)
    s.runs(70, s.SOOT, 0, 0.5, 0.35, 5, 0.6)
    s.runs(30, s.RUST, 0, 0.6, 0.4, 3, 0.4)

    s = sheet.strip("boards", 12, (146, 116, 78), rough=200, grain=0.05)
    for y in range(0, 12, 3):
        for k in range(16):
            s.dim(k * 64 + y * 9, y, 64, 3, rng.uniform(0.78, 1.12))
        s.dim(0, y, size, 1, 0.55)

    s = sheet.strip("goods", 18, (46, 44, 40), rough=190)
    for k in range(16):
        x, kind = k * 64, k // 4
        if kind == 0:
            for i in range(2):
                box = np.array((140, 110, 70) if k % 2 else (96, 98, 66)) * rng.uniform(0.85, 1.1)
                s.box(x + 1 + i * 32, 0, 30, 17, box, height=1)
                s.box(x + 1 + i * 32, 8, 30, 1, box * 0.62)
                s.line(x + 3 + i * 32, 16, x + 29 + i * 32, 1, 1.6, box * 1.15, height=2)
        elif kind == 1:
            for j in range(4):
                for i in range(3):
                    s.spot(x + 12 + i * 20 + 4 * (j % 2), 2.2 + j * 4.2, 10, 2.5, np.array((160, 148, 120)) * rng.uniform(0.82, 1.08), height=1)
        elif kind == 2:
            for i in range(4):
                s.box(x + 1 + i * 16, 0, 14, 17, ((62, 86, 102), (128, 62, 46), (88, 92, 62), (142, 122, 66))[(k + i) % 4], 110, 120, 30, height=2)
                s.dim(x + 3 + i * 16, 0, 3, 17, 1.25)
                s.dim(x + 11 + i * 16, 0, 4, 17, 0.7)
                s.dim(x + 1 + i * 16, 8, 14, 1, 0.7)
        else:
            for j in range(3):
                for i in range(5):
                    a, b = x + 7 + i * 12.5 + (j % 2) * 5, 3 + j * 6
                    s.spot(a, b, 6, 3, (150, 146, 134), height=1)
                    s.spot(a, b, 3.6, 1.8, (34, 34, 34), height=-1)

    s = sheet.strip("hull", 16, (120, 130, 136), rough=120, grain=0.02)
    s.box(0, 11, size, 5, (112, 52, 44))
    s.box(0, 10, size, 1, (44, 46, 48))
    for k in range(16):
        s.dim(k * 64, 0, 1, 16, 0.84)
    s.weather(0.05, 40, 10)
    s.runs(40, s.RUST, 0.1, 0.4, 0.4, 3, 0.5)

    s = sheet.strip("mesh", 16, (74, 82, 86), rough=150)
    for k in range(64):
        s.box(k * 16, 0, 3, 16, (156, 162, 160), metal=30, height=2)
    for y in (0, 5, 10, 14):
        s.box(0, y, size, 2, (156, 162, 160), metal=30, height=2)

    s = sheet.strip("hazard", 8, (164, 138, 56), rough=150)
    s.hazard()
    return sheet.done()


def paint_trade():
    """cwp_civic_02, 1024 texels square: the strips of paint_common() and these. Windows to a repeat are in BAYS.

      bronze    8 bays of two bronze-tinted panes between bronze mullions, dark spandrels
      ribs      16 bays: tall narrow window between pale precast ribs
      breaker   8 bays seen through a concrete sun-breaker: glass in deep shade, some coloured panels
      hall      16 bays of high glazing in white bars, four rows, lit
      lobby     8 bays of shop-high plate glass, lit, doors in bays 2 and 6
      back      8 bays of plain concrete with small windows;   brick   red-brown brick without windows
      clad      8 bays of pale sheeting with a blue band and a strip of glazing
      shell     pale mosaic-covered concrete for bold roofs, a rib every 1/16, stains at the foot
      marble    travertine slabs;   plaza   two-tone granite in squares
      container 8 cells of ribbed steel: red, blue, green, ochre, grey, brown, teal, white
      canopy    glass roof in white bars, 32 panes, lit
      water, fountain, flowers;   sculpture   polished and patinated bronze
      goods     16 cells: 0..3 crates, 4..7 sacks and bales, 8..11 fruit boxes, 12..15 drums
    """
    BAYS.update(bronze=8, ribs=16, breaker=8, hall=16, lobby=8, back=8, clad=8, container=8, canopy=32, goods=16)
    sheet = Canvas(1024, seed=72)
    rng, size = sheet.rng, sheet.size
    pale = np.array((160, 156, 143))
    paint_common(sheet)

    def skyline(s, low, high, y0, y1):
        """Roofs mirrored in the glass, the sky above them."""
        top = np.repeat(rng.uniform(low, high, 48), np.diff(np.linspace(0, size, 49).round().astype(int)))
        s.colour[y0:y1] *= np.where((s.down[y0:y1] - y0) / (y1 - y0) < top, 1.22, 0.84)[..., None]

    s = sheet.strip("bronze", 62, (64, 52, 38), rough=70, spec=130, grain=0.015)
    for k in range(16):
        room = s.room(0.5)
        s.pane(k * 64, 5, 64, 39, room, 1.0, 0.22, 0, 0)
    s.colour[5:44] *= np.array((1.22, 0.96, 0.66))
    skyline(s, 0.1, 0.8, 5, 44)
    for k in range(16):
        s.dim(k * 64, 47, 64, 15, rng.uniform(0.9, 1.15))
    s.box(0, 0, size, 5, (122, 98, 66), 105, 125, 70, 0, 2)
    s.box(0, 44, size, 3, (112, 90, 60), 105, 125, 70, 0, 2)
    s.dim(0, 47, size, 2, 0.6)
    for k in range(16):
        s.box(k * 64, 0, 7, 62, (132, 106, 72), 105, 125, 70, 0, 3)
        s.dim(k * 64 + 5, 0, 2, 62, 0.75)
        s.dim(k * 64 + 7, 0, 4, 62, 0.55)

    s = sheet.strip("ribs", 56, (74, 90, 98), rough=80, spec=125, grain=0.02)
    for k in range(16):
        s.pane(k * 64 + 18, 4, 46, 40, s.room(0.5), 1.05, 0.3, 0, 0.08)
        s.box(k * 64 + 18, 44, 46, 12, np.array((92, 110, 116)) * rng.uniform(0.92, 1.06), 110, 120, 0, 0, -1)
        s.box(k * 64, 0, 19, 56, pale * rng.uniform(0.97, 1.03), 165, 105, 0, 0, 3)
        s.dim(k * 64 + 1, 0, 3, 56, 1.08)
        s.dim(k * 64 + 15, 0, 4, 56, 0.78)
        s.dim(k * 64 + 19, 0, 5, 56, 0.6)
    s.box(0, 0, size, 4, pale * 0.94, 165, 105, 0, 0, 2)
    s.dim(0, 4, size, 2, 0.6)
    s.runs(80, s.SOOT, 0.02, 0.6, 0.22, 4, 0.4)

    s = sheet.strip("breaker", 62, (58, 62, 62), rough=150, grain=0.03)
    for k in range(8):
        x, room = k * 128, s.room(0.65)
        for i in range(2):
            s.pane(x + 12 + i * 56, 12, 54, 30, room, 0.72, 0.3, 0.2, 0.1)
        colour = ((132, 66, 48), (150, 120, 62), (74, 104, 114), (142, 136, 122))[(k * 3 + k // 4) % 4]
        s.box(x + 10, 44, 118, 12, np.array(colour) * 0.9, 150, light=0, height=-1)
        s.dim(x + 10, 10, 118, 8, 0.6)
        s.box(x, 0, 11, 62, pale, 180, light=0, height=3)
        s.dim(x + 9, 0, 2, 62, 0.8)
        s.dim(x + 11, 8, 14, 50, 0.72)
    s.box(0, 0, size, 9, pale * 1.02, 180, light=0, height=3)
    s.dim(0, 8, size, 1, 0.7)
    s.box(0, 56, size, 6, pale * 0.92, 180, light=0, height=3)
    s.weather(0.03, 60, 30)
    s.runs(80, s.SOOT, 0, 0.1, 0.35, 4, 0.3)

    s = sheet.strip("hall", 62, (60, 78, 86), rough=60, spec=130, grain=0.015)
    for k in range(16):
        for j in range(4):
            s.pane(k * 64, j * 15 + 2, 64, 14, s.ROOMS[int(rng.integers(3))] if rng.random() < 0.8 else None, 1.05)
    skyline(s, 0.1, 0.5, 2, 58)
    for k in range(16):
        wide = 8 if k % 4 == 0 else 4
        s.box(k * 64, 0, wide, 62, pale * 1.02, 120, 115, 10, 0, 3)
        s.dim(k * 64 + wide, 0, 3, 62, 0.65)
    for j in range(5):
        s.box(0, min(j * 15, 60), size, 2, pale * 0.96, 120, 115, 10, 0, 2)

    s = sheet.strip("lobby", 44, (70, 66, 58), rough=90, grain=0.02)
    for k in range(8):
        x = k * 128
        s.box(x + 5, 7, 123, 35, (104, 92, 68), 48, 135, light=165, height=-2)
        s.dim(x + 5, 7, 123, 7, 0.72)
        for i in range(5):  # people, plants and counters behind the glass
            h = int(rng.integers(8, 20))
            s.box(x + 12 + i * 23, 42 - h, rng.integers(5, 16), h, np.array((78, 70, 56)) * rng.uniform(0.6, 1.2), 60, 130, light=80)
        for i in range(3):
            s.box(x + 18 + i * 38, 10, 14, 1, (232, 222, 190), light=230)
        if k % 4 == 2:
            s.doors(x + 24, 14, 84, 28, (128, 108, 78), 4, 190, 0.92)
        s.box(x + 64, 7, 2, 35, (112, 92, 64), light=0, height=1)
        s.box(x, 0, 6, 44, (128, 104, 72), 110, 125, 60, 0, 3)
    s.box(0, 0, size, 6, pale, 170, light=0, height=3)
    s.dim(0, 6, size, 1, 0.6)
    s.box(0, 41, size, 3, (92, 86, 76), light=0, height=1)

    s = sheet.strip("back", 48, (146, 140, 126), grain=0.025)
    s.weather(0.05, 60, 24)
    for k in range(16):
        s.casement(k * 64 + 14, 13, 38, 20, (120, 126, 126), 2, (), s.room(0.55), sill=pale, over=3, blind=0.35, tilt=0.15)
    for k in range(8):
        s.dim(k * 128, 0, 2, 48, 0.76)
    s.dim(0, 0, size, 2, 0.74)
    s.dim(0, 2, size, 1, 1.12)
    s.runs(90, s.SOOT, 0.05, 0.75, 0.34, 4, 0.3)

    s = sheet.strip("brick", 26, (126, 74, 56), grain=0.025)
    s.courses(0, 26, 3, 102, 0.13)
    s.weather(0.06, 60, 20)
    s.runs(50, s.SOOT, 0, 0.4, 0.35, 5, 0.6)

    s = sheet.strip("clad", 46, (152, 154, 147), rough=140, spec=114, grain=0.015)
    for k in range(32):
        s.dim(k * 32, 0, 32, 46, rng.uniform(0.94, 1.04))
    s.ribs(128, 0.06)
    for k in range(8):
        s.steelwork(k * 128 + 5, 12, 123, 9, 6, 1, (130, 136, 134), (78, 96, 104), 0.7, 150, 0.02, 0.2)
        s.box(k * 128, 0, 5, 46, (124, 130, 130), light=0, height=2)
    s.box(0, 3, size, 7, (66, 94, 116), light=0, height=1)
    s.dim(0, 0, size, 2, 0.8)
    s.dim(0, 21, size, 2, 0.66)
    s.box(0, 41, size, 5, (124, 119, 108), light=0, height=1)
    s.runs(80, s.SOOT, 0.2, 0.5, 0.3, 4, 0.4)
    s.foot(0.16, 0.8)

    s = sheet.strip("shell", 34, (172, 168, 154), rough=140, spec=112, grain=0.02)
    for k in range(16):
        s.dim(k * 64, 0, 64, 34, rng.uniform(0.95, 1.04))
        s.box(k * 64, 0, 3, 34, (184, 180, 166), height=2)
        s.dim(k * 64 + 3, 0, 2, 34, 0.78)
    s.weather(0.04, 60, 24)
    s.runs(140, (110, 106, 94), 0.0, 0.8, 0.30, 4, 0.7)
    s.blots((118, 114, 98), 1.3, 0.35, 40, 14)

    s = sheet.strip("marble", 30, (158, 148, 126), rough=130, spec=115, grain=0.02)
    for row in range(3):
        for k in range(16):
            x = k * 64 + row % 2 * 32
            s.dim(x, row * 10, 64, 10, rng.uniform(0.91, 1.07))
            s.dim(x, row * 10, 1, 10, 0.76)
        s.dim(0, row * 10, size, 1, 0.76)
    s.colour *= (1 + 0.05 * s.noise(70, 2))[..., None]
    s.runs(40, s.SOOT, 0, 0.4, 0.28, 5, 0.6)

    s = sheet.strip("plaza", 32, (150, 143, 128), rough=170, grain=0.025)
    for k in range(32):
        for j in range(2):
            if (k + j) % 2:
                s.box(k * 32, j * 16, 32, 16, (133, 122, 106))
            s.dim(k * 32, j * 16, 32, 16, rng.uniform(0.92, 1.07))
            s.dim(k * 32, j * 16, 1, 16, 0.75)
        s.dim(k * 32, 0, 32, 1, 0.75)
        s.dim(k * 32, 16, 32, 1, 0.75)
    s.weather(0.05, 60, 20)

    s = sheet.strip("container", 24, (120, 120, 120), rough=130, spec=115, grain=0.015)
    for k, colour in enumerate(((140, 58, 44), (60, 88, 116), (68, 98, 76), (164, 122, 58), (124, 126, 122), (106, 72, 54), (78, 116, 118), (162, 160, 150))):
        s.box(k * 128, 0, 128, 24, colour)
        s.box(k * 128, 0, 4, 24, np.array(colour) * 0.8, height=2)
        s.box(k * 128 + 124, 0, 4, 24, np.array(colour) * 0.8, height=2)
    s.colour[2:22] *= (1 + 0.16 * np.sign(np.sin(s.across * 2 * np.pi / 8)))[None, :, None]
    s.dim(0, 0, size, 2, 1.15)
    s.dim(0, 21, size, 3, 0.66)
    s.blots(s.RUST, 1.5, 0.6, 16, 8)
    s.runs(60, s.RUST, 0, 0.5, 0.4, 3, 0.6)

    s = sheet.strip("canopy", 16, (112, 134, 140), rough=50, spec=138, grain=0.01)
    s.light[:] = 70
    for k in range(32):
        s.dim(k * 32, 0, 32, 16, rng.uniform(0.85, 1.15))
        s.box(k * 32, 0, 3, 16, (172, 172, 162), 110, light=0, height=2)
    for y in (0, 8):
        s.box(0, y, size, 1, (172, 172, 162), 110, light=0, height=2)

    s = sheet.strip("water", 12, (50, 82, 90), rough=25, spec=140, grain=0.02)
    ripple = s.noise(40, 4)
    s.colour *= (1 + 0.10 * ripple + 0.22 * np.clip(s.noise(26, 3) - 1.5, 0, 1))[..., None]
    s = sheet.strip("fountain", 8, (150, 168, 172), rough=60, spec=130, grain=0.04)
    s.colour *= np.clip(1 + 0.18 * s.noise(5, 60), 0.6, 1.4)[..., None]
    s.light[:] = 40
    s = sheet.strip("flowers", 10, (58, 72, 38), rough=220, spec=60, grain=0.10)
    for k in range(8):
        for x, y in zip(rng.integers(k * 128, (k + 1) * 128, 260), rng.integers(0, 10, 260)):
            s.box(x, y, 3, 1, np.array(((168, 62, 58), (188, 160, 70), (172, 160, 158), (134, 84, 142))[k % 4]) * rng.uniform(0.75, 1.12), height=1)

    s = sheet.strip("sculpture", 16, (134, 102, 62), rough=80, spec=135, metal=150, grain=0.02)
    s.blots((82, 104, 92), 0.7, 0.7, 40, 10, rough=150, metal=40)
    s.weather(0.08, 40, 10)

    s = sheet.strip("goods", 16, (46, 44, 40), rough=190)
    fruit = ((166, 104, 44), (132, 48, 40), (118, 128, 58), (172, 146, 70))
    for k in range(16):
        x, kind = k * 64, k // 4
        for i in range(3):
            tone_ = rng.uniform(0.85, 1.1)
            if kind == 0 or kind == 2:
                for j in range(2):
                    s.box(x + 1 + i * 21, j * 8, 20, 7, np.array((146, 116, 76)) * tone_, height=1)
                    if kind == 2:
                        s.box(x + 2 + i * 21, j * 8, 18, 3, fruit[(i + j + k) % 4], height=2)
            elif kind == 1:
                for j in range(3):
                    s.spot(x + 11 + i * 21, 2.5 + j * 5, 11, 2.8, np.array((160, 148, 120)) * rng.uniform(0.82, 1.08), height=1)
            else:
                s.box(x + 1 + i * 21, 0, 19, 15, fruit[(i + k) % 4], 110, 120, 30, height=2)
                s.dim(x + 14 + i * 21, 0, 6, 15, 0.7)
    return sheet.done()


# ---------------------------------------------------------------- shapes

class Part(factories.Part):
    """factories.Part with storeys that keep their proportions when fewer of them are drawn."""

    def storeys(self, a, b, z0, z1, strip, n, seed=0, group=None):
        """Wall a-b of n storeys. Every storey is shifted by whole bays, so lit windows do not stand in columns.
        group: storeys drawn as one; 3 at level 2 if not given."""
        repeat, drawn = self.fit(strip, math.dist(a, b), (z1 - z0) / n), math.ceil(n / (group or (1, 1, 3)[self.level]))
        for k in range(drawn):
            low, high = z0 + (z1 - z0) * k / drawn, z0 + (z1 - z0) * (k + 1) / drawn
            self.quad([(*a, low), (*b, low), (*b, high), (*a, high)], strip, repeat, ((k * 5 + seed) % 8) / 8)

    def ring(self, outline, z0, z1, strip, n=1, seed=0, skip=(), group=None):
        for i, a in enumerate(outline):
            if i not in skip:
                self.storeys(a, outline[(i + 1) % len(outline)], z0, z1, strip, n, seed + 3 * i, group)

    def lid(self, outline, z, strip="roof", down=False):
        """Level face over an outline without inward corners."""
        ys = [q[1] for q in outline]
        low, deep = min(ys), max(ys) - min(ys)
        order = outline[::-1] if down else outline
        self.face([(*q, z) for q in order], [self.sheet.uv(strip, q[0] * 0.6, 0.05 + 0.9 * (q[1] - low) / deep) for q in order])

    def disc(self, x, y, z, r, k, sides=12, turn=0.0):
        """Level round picture."""
        turns = [2 * math.pi * i / sides for i in range(sides)]
        self.face([(x + r * math.cos(a + turn), y + r * math.sin(a + turn), z) for a in turns],
                  [self.sheet.uv("discs", (k + 0.5) / 16 + 0.0285 * math.cos(a), 0.5 - 0.45 * math.sin(a)) for a in turns])

    def done(self, sharp=45):
        return [self.finish("part%d" % self.level, sharp=sharp)]


# ---------------------------------------------------------------- pieces
# p is a Part. Pieces with a turn are drawn with their front to -y and then turned by that many degrees.

def floor(p, x0, y0, x1, y1, strip, z=LOW, rows=(0.0, 1.0), step=0.25, turn=False, density=0.625):
    """Level ground in courses of about step; the courses run along x, or along y with turn. kit cuts it along its grid."""
    a, b, c, d = (y0, y1, x0, x1) if turn else (x0, x1, y0, y1)
    n = max(round((d - c) / (step if p.level < 2 else 0.5)), 1)
    for k in range(n):
        u, v = c + (d - c) * k / n, c + (d - c) * (k + 1) / n
        quad = [(v, a), (v, b), (u, b), (u, a)] if turn else [(a, u), (b, u), (b, v), (a, v)]
        p.quad([(*q, z) for q in quad], strip, (b - a) * density, a * density + k * 0.375, rows)


def plot(p, strip="paving", half=EDGE, edge="concrete", **more):
    """The ground under everything, with a kerb that reaches below the terrain."""
    if strip == "earth":  # wheel tracks in two courses only
        more["rows"] = (0.02, 0.66)
        for a, b in ((-0.75, -0.60), (0.0, 0.16)) if p.level == 0 else ():
            floor(p, -half, a, half, b, strip, LOW + 0.0015, (0.66, 0.98), 0.16)
    floor(p, -half, -half, half, half, strip, **more)
    o = [(-half, -half), (half, -half), (half, half), (-half, half)]
    n = (8, 4, 2)[p.level]
    for i, a in enumerate(o):
        b = o[(i + 1) % 4]
        for k in range(n):
            upright(p, along(a, b, k / n), along(a, b, (k + 1) / n), DEEP, LOW, edge)


def marks(p, x0, y0, x1, y1, n, wide=0.008, skin="line", z=MID, turn=False):
    """n painted lines from y0 to y1 spread over x0..x1, or the other way round with turn."""
    if p.level:
        return
    for k in range(n):
        f = k / max(n - 1, 1)
        if turn:
            y = y0 + (y1 - y0) * f
            box = x0, y - wide / 2, x1, y + wide / 2
        else:
            x = x0 + (x1 - x0) * f
            box = x - wide / 2, y0, x + wide / 2, y1
        skinned(p, [(box[0], box[1], z), (box[2], box[1], z), (box[2], box[3], z), (box[0], box[3], z)], tone(skin))


def bar(p, a, b, w, skin, sides=3, w1=None, caps=False):
    """Straight bar of plain colour, w thick at a and w1 at b; 2 * sides triangles."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, (0, 0, 1.0) if abs(d[2]) < 0.9 else (0, 1.0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    w1 = w if w1 is None else w1
    k = 0.58 if sides == 3 else 0.7
    turns = [2 * math.pi * (i + 0.5) / sides for i in range(sides)]
    ring = [math.cos(t) * u + math.sin(t) * v for t in turns]
    for i in range(sides):
        c, e = ring[i], ring[(i + 1) % sides]
        skinned(p, [a + c * w * k, a + e * w * k, b + e * w1 * k, b + c * w1 * k], skin)
    if caps:
        strip, _, s, rows = skin
        p.face([b + c * w1 * k for c in ring], [p.sheet.uv(strip, s, rows[0])] * sides)


def girder(p, a, b, high, strip="lattice", bend=0.0, wide=None):
    """Lattice girder from a to b as a closed box; high is its height, wide its width. 8 triangles, 4 bays a height."""
    a, b, wide = np.array(a, float), np.array(b, float), wide or high
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, (0, 0, 1.0) if abs(d[2]) < 0.9 else (0, 1.0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(u, d)
    u, v = u * wide / 2, v * high / 2
    rep = max(round(np.linalg.norm(b - a) / high), 1) / 32
    o = [-u - v, u - v, u + v, v - u]
    for i in range(4):
        c, e = o[i], o[(i + 1) % 4]
        p.quad([a + c, b + c, b + e, a + e], strip, rep)


def spun(p, a, b, profile, sides, skin):
    """Round body along the line a-b through (share of the way, radius) pairs; open ends stay open."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, (0, 0, 1.0) if abs(d[2]) < 0.9 else (0, 1.0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    ring = [math.cos(2 * math.pi * (k + 0.5) / sides) * u + math.sin(2 * math.pi * (k + 0.5) / sides) * v for k in range(sides)]
    strip, wide, s, rows = skin
    for i, ((f, r), (g, q)) in enumerate(zip(profile, profile[1:])):
        c, e = a + (b - a) * f, a + (b - a) * g
        for k in range(sides):
            m, n = ring[k], ring[(k + 1) % sides]
            points = [c + m * r, c + n * r, e + n * q, e + m * q]
            t0, t1 = rows[0] + (rows[1] - rows[0]) * i / (len(profile) - 1), rows[0] + (rows[1] - rows[0]) * (i + 1) / (len(profile) - 1)
            uvs = [p.sheet.uv(strip, s + wide * j / sides, t) for j, t in ((k, t0), (k + 1, t0), (k + 1, t1), (k, t1))]
            if r < 1e-6:
                points, uvs = points[1:], uvs[1:]
            elif q < 1e-6:
                points, uvs = points[:3], uvs[:3]
            p.face(points, uvs)


def walls_of(at, long, wide):
    """Corners of a rectangle in a frame of stand(), anticlockwise from the front left."""
    return [at(u, v, 0)[:2] for u, v in ((-long / 2, -wide / 2), (long / 2, -wide / 2), (long / 2, wide / 2), (-long / 2, wide / 2))]


def house(p, x, y, turn, long, wide, eave, ridge, strip, n=1, roof="tile", gable=None, hip=0.0, lip=0.012, ends=None, foot="concrete", group=None):
    """Building with n storeys under a pitched roof whose ridge runs along its length; hip is how far the ends slope in."""
    at = stand(x, y, turn)
    o = walls_of(at, long, wide)
    for i in range(4):
        p.storeys(o[i], o[(i + 1) % 4], 0.0 if p.level == 0 else -0.03, eave, (ends or strip) if i % 2 else strip, n, 3 * i + int(abs(x * 40)), group)
    if p.level == 0:
        for i in range(4):
            upright(p, o[i], o[(i + 1) % 4], DEEP, 0.0, foot)
    u, v, drop = long / 2 + lip, wide / 2 + lip, eave - lip * (ridge - eave) / wide * 2
    r = u - hip
    rep = long * p.sheet.strips[roof][1] / (p.sheet.size * 0.12)
    cut = hip / (2 * u) * rep
    uv = p.sheet.uv
    for w in (1, -1):
        p.face([at(-u * w, -v * w, drop), at(u * w, -v * w, drop), at(r * w, 0, ridge), at(-r * w, 0, ridge)],
               [uv(roof, 0, 1), uv(roof, rep, 1), uv(roof, rep - cut, 0), uv(roof, cut, 0)])
        if hip:
            p.face([at(u * w, -v * w, drop), at(u * w, v * w, drop), at(r * w, 0, ridge)], [uv(roof, 0, 1), uv(roof, wide / long * rep, 1), uv(roof, wide / long * rep / 2, 0)])
        else:
            g = gable or "plaster"
            p.face([at(long / 2 * w, -wide / 2 * w, eave), at(long / 2 * w, wide / 2 * w, eave), at(long / 2 * w, 0, ridge)], [uv(g, *q) for q in ((0.02, 0.9), (0.14, 0.9), (0.08, 0.2))])


def hut(p, x, y, turn, long, wide, high, strip="corr", end="timber", door=3, sides=None):
    """Half-round hut; its ridge runs along u, its door is at the -u end."""
    at, n = stand(x, y, turn), sides or (8, 5, 3)[p.level]
    arc = [(-wide / 2 * math.cos(math.pi * k / n), high * math.sin(math.pi * k / n)) for k in range(n + 1)]
    rep = long * p.sheet.strips[strip][1] / (p.sheet.size * 0.10)
    for i, ((a, b), (c, d)) in enumerate(zip(arc, arc[1:])):
        b, d = (b if i else -0.04), (d if i < n - 1 else -0.04)
        p.quad([at(-long / 2, a, b), at(long / 2, a, b), at(long / 2, c, d), at(-long / 2, c, d)], strip, rep, i * 0.23, (0.0, 1.0) if i % 2 else (1.0, 0.0))
    arc = [(a, max(b, -0.04) if 0 < i < n else -0.04) for i, (a, b) in enumerate(arc)]
    for u, line in ((-long / 2, arc), (long / 2, arc[::-1])):
        p.face([at(u, a, b) for a, b in line], [p.sheet.uv(end, 0.02 + 0.125 * (0.5 + a / wide), 0.98 - 0.9 * max(b, 0) / high) for a, b in line])
    if p.level < 2:
        w = min(wide * 0.36, 0.075)
        skinned(p, [at(-long / 2 - 0.003, w / 2, 0), at(-long / 2 - 0.003, -w / 2, 0), at(-long / 2 - 0.003, -w / 2, high * 0.70), at(-long / 2 - 0.003, w / 2, high * 0.70)], cell("doors", door, 8))


def shed(p, x, y, turn, long, wide, eave, ridge, bays, strip="clad", roof="corr", door=0, gable="corr"):
    """Vehicle or store shed: a row of doors in its long front."""
    at = stand(x, y, turn)
    house(p, x, y, turn, long, wide, eave, ridge, strip, 1, roof, gable)
    if p.level < 2:
        a, b = walls_of(at, long, wide)[:2]
        for k in range(bays):
            c, d = along(a, b, (k + 0.10) / bays), along(a, b, (k + 0.90) / bays)
            upright(p, *beside(c, d, 0.004), 0.0, eave * 0.80, cell("doors", door if isinstance(door, int) else door[k % len(door)], 8))


def vault(p, x0, y0, x1, y1, eave, rise, strip="shell", ends="hall", lip=0.012, n=None):
    """Barrel roof whose ridge runs along y; its ends are filled with the strip ends."""
    n = n or (7, 4, 3)[p.level]
    x, half = (x0 + x1) / 2, (x1 - x0) / 2
    arc = [(x - half * math.cos(math.pi * (0.10 + 0.80 * k / n)) / math.cos(math.pi * 0.10), eave + rise * (math.sin(math.pi * (0.10 + 0.80 * k / n)) - math.sin(math.pi * 0.10)) / (1 - math.sin(math.pi * 0.10))) for k in range(n + 1)]
    for i, ((a, b), (c, d)) in enumerate(zip(arc, arc[1:])):
        p.quad([(a, y1 + lip, b), (a, y0 - lip, b), (c, y0 - lip, d), (c, y1 + lip, d)], strip, round((y1 - y0) * 24) / 16, 0, (0.1 + 0.12 * i, 0.22 + 0.12 * i))
    for y, line in ((y0, arc[::-1]), (y1, arc)):
        p.poly([(a, y, b) for a, b in line], ends, 0, (x0, x1), eave - 0.02, eave + rise * 1.3, 0.25)


def tree(p, x, y, size=0.05, ground=LOW, tall=1.0):
    if p.level == 2:
        return
    turn = (x * 7 + y * 13) % 6
    if p.level:
        z = ground + size * 0.4
        return lathe(p, x, y, [(size * 0.92, z), (size * 0.80, z + size * tall), (0, z + size * 1.7 * tall)], 3, "leaves", 0.10, x, turn=turn)
    bar(p, (x, y, ground - 0.01), (x, y, ground + size * 0.8), 0.010, tone("brown"))
    for sides, away, low, r, high in ((5, 0.22, 0.45, 0.92, 1.30 * tall), (4, 0.42, 1.0 * tall, 0.66, 1.05 * tall)):
        a, z, r, high = turn + sides * 2.9, ground + size * low, r * size, high * size
        lathe(p, x + away * size * math.cos(a), y + away * size * math.sin(a), [(r * 0.92, z + high * 0.12), (r * 0.80, z + high * 0.66), (0, z + high)], sides, "leaves", 0.10, a, turn=a)


def poplar(p, x, y, size=0.034, ground=LOW):
    if p.level < 2:
        lathe(p, x, y, [(size * 0.55, ground - 0.005), (size * 0.8, ground + size * 1.4), (0, ground + size * 4)][:: 1 + p.level], (5, 3)[p.level], "leaves", 0.10, x, turn=y * 9)


def hedge(p, x0, y0, x1, y1, high=0.026, ground=LOW):
    if p.level < 2:
        crate(p, x0, y0, x1, y1, ground - 0.02, ground + high, ("leaves", max(x1 - x0, y1 - y0) * 1.2, x0, (0.2, 1)), ("leaves", max(x1 - x0, y1 - y0) * 1.2, y0, (0, 0.6)))


def wire(p, points, high=0.050, step=0.47):
    """Wire fence, cut into lengths that can follow the ground."""
    if p.level == 2:
        return
    line = [points[0]]
    for a, b in zip(points, points[1:]):
        n = max(math.ceil(math.dist(a, b) / step - 0.01), 1)
        line += [along(a, b, (k + 1) / n) for k in range(n)]
    for a, b in zip(line, line[1:]):
        skin = ("fence", max(round(math.dist(a, b) * 14), 1) / 16, 0)
        for c, d in (beside(a, b, 0.001), beside(b, a, 0.001)):  # so thin that nobody looks in from above
            upright(p, c, d, -0.03, LOW + high, skin)


def mast(p, x, y, z, high, w=0.012, skin="silver", yards=(), stays=0, spread=0.10):
    """Pole with cross arms at the given (share of the height, half length) and wires to the ground."""
    bar(p, (x, y, z), (x, y, z + high), w, tone(skin), 4 if p.level == 0 else 3, w * 0.4)
    if p.level == 0:
        for f, r in yards:
            bar(p, (x - r, y, z + high * f), (x + r, y, z + high * f), w * 0.4, tone(skin))
        for k in range(stays):
            a = 2 * math.pi * k / stays + 0.5
            bar(p, (x + spread * math.cos(a), y + spread * math.sin(a), z - 0.01), (x, y, z + high * 0.8), 0.0025, tone("dark"))


def lamp(p, x, y, high=0.10, ground=LOW):
    if p.level == 0:
        bar(p, (x, y, ground - 0.01), (x, y, ground + high), 0.007, tone("dark"), 3, 0.005)
        lathe(p, x, y, [(0.004, ground + high), (0.011, ground + high + 0.008), (0, ground + high + 0.016)], 4, "tones", 0.004, tone("lamp")[2], (0.3, 0.7))


def dish(p, x, y, z, r, way, lift=0.6, sides=10, post=None):
    """Dish aerial on a post, turned to way (radians) and tilted up by lift."""
    sides = (sides, 6, 5)[p.level]
    n = np.array((math.cos(way) * math.cos(lift), math.sin(way) * math.cos(lift), math.sin(lift)))
    u = np.array((-math.sin(way), math.cos(way), 0))
    v, c = np.cross(n, u), np.array((x, y, z + (post or r * 0.95)))
    turns = [2 * math.pi * k / sides for k in range(sides)]
    rim, uv = [c + r * (u * math.cos(t) + v * math.sin(t)) for t in turns], p.sheet.uv
    hub = c - n * r * 0.34
    for k in range(sides):
        j, s = (k + 1) % sides, 1.5 / 16
        spots = [(s + 0.028 * math.cos(turns[i]), 0.5 - 0.45 * math.sin(turns[i])) for i in (k, j)]
        p.face([rim[k], rim[j], hub], [uv("discs", *spots[0]), uv("discs", *spots[1]), uv("discs", s, 0.5)])
        p.face([rim[j] - n * 0.003, rim[k] - n * 0.003, hub - n * 0.005], [uv("tones", tone("silver")[2], t) for t in (0.3, 0.4, 0.7)])
    bar(p, (x - n[0] * r * 0.3, y - n[1] * r * 0.3, z), hub - n * 0.004, 0.016, tone("grey"), 4 if p.level == 0 else 3)
    if p.level == 0:
        bar(p, hub, c + n * r * 0.45, 0.005, tone("dark"))


def fan(p, x, y, z, w=0.05, high=0.035, k=0, deep=None):
    """Machine on a roof: picture k of the strip machines on its sides, a fan or lid on top."""
    if p.level == 2:
        return
    d = (deep or w) / 2
    crate(p, x - w / 2, y - d, x + w / 2, y + d, z, z + high, cell("machines", 4 + k % 4, 16), cell("machines", k, 16) if p.level == 0 else tone("silver"))


def flat_roof(p, x0, y0, x1, y1, z, strip="concrete", high=0.022, wide=0.014):
    """parapet() of factory_sawtooth, a single face at level 2."""
    if p.level == 2:
        return skinned(p, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], ("roof", (x1 - x0) * 1.2, x0))
    parapet(p, x0, y0, x1, y1, z, high, wide, strip)


def slab(p, x0, y0, x1, y1, z0, z1, strip="concrete", top=None, under=True):
    """Canopy or deck with an underside."""
    crate(p, x0, y0, x1, y1, z0, z1, strip, top or strip, under=strip if under else None)


def lorry(p, x, y, turn=0.0, load=0, cab=0, long=0.165, ground=LOW, body=None, high=0.070):
    """Lorry, nose to -y before the turn. load: 0 white box, 1 blue box, 2 canvas, 3 planks, or None for a bare chassis;
    cab: 0 red, 1 blue, 2 olive, 3 ochre. About 60 triangles, 18 at level 1."""
    if p.level == 2:
        return
    at, h, v = stand(x, y, turn, ground), 0.024, long / 2
    side, paint_ = cell("trucks", 4 + cab, 16), tone(("red", "blue", "olive", "ochre")[cab])
    low = 0.012 if p.level == 0 else 0.0
    crate(p, -0.022, -v, 0.022, -v + 0.044, low, 0.056, side, paint_, "b" if load in (0, 1, 2) else "", at=at, f=cell("trucks", 8 + cab, 16), l=cell("trucks", 4 + cab, 16, True), b=tone("dark"))
    if load is not None:
        skin = cell("trucks", load, 16)
        top = tone(("white", "sky", "olive", "wood")[load])
        crate(p, -h, -v + 0.048, h, v, low + 0.008, high if load != 3 else 0.045, skin, body or top, at=at, f=top, b=cell("trucks", 12, 16) if load < 2 else top)
    if p.level == 0:
        crate(p, -0.018, -v + 0.01, 0.018, v - 0.004, 0.006, 0.022, tone("tyre"), None if load is not None else tone("dark"), "f", at=at)
        for w in (-v + 0.022, v - 0.030, v - 0.052)[: 3 if long > 0.15 else 2]:
            for s in (-1, 1):
                ring = [(0.011 * math.cos(math.pi * (k + 0.5) / 3), 0.011 + 0.011 * math.sin(math.pi * (k + 0.5) / 3)) for k in range(6)]
                p.face([at(0.0245 * s, w + c * s, d) for c, d in ring], [p.sheet.uv("discs", 7.5 / 16 + c * 1.6, 0.5 + (d - 0.011) * 26) for c, d in ring])


def motor(p, x, y, k, turn=0, ground=LOW):
    """Car; k 0..27 are of all colours, 28..31 taxis. 20 triangles, 10 at level 1."""
    if p.level < 2:
        car(p, x, y, k, turn, ground, 0.98)


def boxes(p, x, y, k, turn=0.0, z=LOW, n=1, long=0.15, wide=0.050, high=0.050):
    """Freight containers on each other, their colours from k on. 10 triangles each."""
    if p.level == 2:
        return
    for i in range(n):
        skin = cell("container", (k + 3 * i) % 8, 8)
        end = ("container", 0.04, ((k + 3 * i) % 8 + 0.02) / 8)
        crate(p, -wide / 2, -long / 2, wide / 2, long / 2, z + high * i, z + high * (i + 1), skin, skin if i == n - 1 else None, at=stand(x, y, turn), f=end, b=end)


def mound(p, x, y, rx, ry, high, strip, sides=8, ground=0.002, seed=1):
    """heap() of factory_sawtooth without its streaks: the texture is as fine across as it is upwards."""
    n = len(p.uvs)
    heap(p, x, y, rx, ry, high, strip, sides, ground, seed)
    p.uvs[n:] = [(u * 0.35, v) for u, v in p.uvs[n:]]


def stock(p, x, y, k, z=LOW, wide=0.06, deep=0.045, high=0.036, turn=0.0):
    """Stacked goods, picture k of the strip goods."""
    if p.level == 0 or (p.level == 1 and wide * deep > 0.004):
        goods(p, x, y, k, z, wide, deep, high, turn)


def gatehouse(p, x, y, turn, reach=0.13, strip="plaster"):
    """Hut with a window band and a striped barrier to its right."""
    if p.level == 2:
        return
    at = stand(x, y, turn, 0)
    crate(p, -0.03, -0.035, 0.03, 0.035, 0, 0.062, strip, at=at)
    crate(p, -0.037, -0.044, 0.037, 0.044, 0.062, 0.070, "concrete", "roof", at=at, under="concrete" if p.level == 0 else None)
    if p.level:
        return
    crate(p, -0.031, -0.036, 0.031, 0.036, 0.030, 0.052, tone("glass"), at=at)
    crate(p, 0.036, -0.008, 0.050, 0.008, 0, 0.040, tone("white"), tone("white"), at=at)
    for k in range(5):
        a, b = (0.045 + reach * f / 5 for f in (k, k + 1))
        bar(p, at(a, 0, 0.034), at(b, 0, 0.034), 0.007, tone("white" if k % 2 else "red"))


# ---------------------------------------------------------------- the family

MODELS = {
    "cwp_barracks_01": (kit.model("barracks"), "cwp_civic_01"),
    "cwp_naval_base_01": (kit.model("naval_base"), "cwp_civic_01"),
    "cwp_construction_yard_01": (kit.model("construction_yard"), "cwp_civic_01"),
    "cwp_trade_centre_01": (kit.model("trade_centre"), "cwp_civic_02"),
    "cwp_company_hq_01": (kit.model("company_hq"), "cwp_civic_02"),
    "cwp_company_branch_01": (kit.model("company_branch"), "cwp_civic_02"),
}


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/cwp_civic"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheets = {"cwp_civic_01": paint_works(), "cwp_civic_02": paint_trade()}
    for name, sheet in sheets.items():
        sheet.save(out, name)
    for name, (build, texture) in MODELS.items():
        if not kit.wanted(name):
            continue
        levels = [build(sheets[texture], i) for i in range(3)]
        for i, objects in enumerate(levels):
            points = [v.co for obj in objects for v in obj.data.vertices]
            print("SIZE %s level %d: %d triangles, x %.3f y %.3f z %.3f" % (
                name, i, sum(len(f.vertices) - 2 for obj in objects for f in obj.data.polygons),
                max(abs(v.x) for v in points), max(abs(v.y) for v in points), max(v.z for v in points)), flush=True)
        kit.publish(out, name, texture, levels, world_half=1.4, source="civic.py")


if __name__ == "__main__":
    main()
