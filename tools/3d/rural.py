"""The countryside of the Cold War decades: farms, a ranch, a plantation, a market village and a logging camp.

    blender --background --factory-startup --python tools/3d/rural.py -- [OUT_DIR] [mesh names]

Original models and textures. Two trim sheets: cwp_rural_01 for temperate country and the models that must fit
anywhere, cwp_rural_02 for warm and dry country. The strips they share are painted by the same functions.
"""
import math
import sys
from contextlib import contextmanager
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy
import numpy as np

import factories
import kit
from factories import DEEP, Canvas
from models.factory_sawtooth import (along, beside, cell, crate, dark, heap, ladder, lathe, pipe, rod, skinned, stand,
                                     tank, upright)

BAYS = {"boards": 8, "sheet": 8, "render": 16, "brick": 16, "block": 16, "office": 8, "shop": 8, "doors": 8, "roof": 16,
        "pale": 16, "silo": 16, "staves": 16}


# ---------------------------------------------------------------- textures: walls

def boards(s):
    """Upright planks of a barn, once painted red-brown; 8 bays, a hatch in one of them."""
    for k in range(128):
        s.dim(k * 8, 0, 8, s.pixels, s.rng.uniform(0.80, 1.18))
        s.dim(k * 8, 0, 1, s.pixels, 0.62)
    s.height[:, ::8] = -1
    for y in (0, s.pixels // 2):
        s.box(0, y, s.size, 2, (92, 62, 50), height=2)
        s.dim(0, y + 2, s.size, 1, 0.6)
    s.weather(0.07, 50, 40)
    s.blots((134, 122, 106), 0.7, 0.6, 14, 50)  # bare grey wood
    s.runs(90, (70, 52, 44), 0, 0.5, 0.4, 3, 0.7)
    s.foot(0.22, 0.66)


def sheet_wall(s):
    """Profiled steel, pale green-grey, on a concrete foot; 8 bays between posts."""
    for k in range(32):
        s.dim(k * 32, 0, 32, s.pixels, s.rng.uniform(0.92, 1.06))
    s.ribs(128, 0.12)
    h = s.pixels
    for k in range(8):
        s.box(k * 128, 0, 6, h, (94, 106, 102), height=2)
        s.dim(k * 128 + 6, 0, 3, h, 0.7)
    s.box(0, 0, s.size, 3, (112, 122, 118), height=2)
    s.dim(0, 3, s.size, 1, 0.62)
    s.weather(0.05, 60, 30)
    s.blots(s.RUST, 1.5, 0.6, 26, 12)
    s.runs(70, s.RUST, 0.05, 0.5, 0.36, 3, 0.4)
    s.box(0, h - 6, s.size, 6, (128, 123, 111), 190, height=2)
    s.foot(0.24, 0.72)


def house_wall(s, frame, shutters=(), course=False, every=1):
    """One storey, 16 bays; the top eighth is bare, so gables may use it."""
    if course:
        s.courses(0, s.pixels, 3, 102, 0.13)
    s.weather(0.05, 60, 30)
    h, plain = s.pixels, s.colour.mean((0, 1))
    for k in range(16):
        x = k * 64
        if k % every == 0:
            s.casement(x + 17, h * 0.24, 30, h * 0.46, frame, 2, (0.4,), s.room(0.6), 3, np.minimum(plain * 1.15, 190), over=3, curtain=0.5, blind=0.15)
            if shutters:
                tone = np.array(shutters[k // 4 % len(shutters)])
                for a in (x + 7, x + 48):
                    s.box(a, h * 0.23, 9, h * 0.48, tone, 150, height=2)
                    for y in range(int(h * 0.26), int(h * 0.69), 3):
                        s.dim(a + 1, y, 7, 1, 0.74)
        else:
            s.box(x + 24, h * 0.18, 16, 5, (52, 48, 44), height=-1)
    s.blots(s.SOOT, 1.4, 0.3, 40, 20)
    s.runs(70, s.SOOT, 0.7, 0.05, 0.28, 4, 0.25)
    s.box(0, h - 5, s.size, 5, plain * 0.74, 200, height=1)
    s.foot(0.2, 0.78)


def office(s):
    """Plastered office storey: 8 bays of wide windows in a pale band."""
    s.weather(0.04, 60, 30)
    h = s.pixels
    s.box(0, h * 0.2, s.size, h * 0.5, (168, 162, 146), height=1)
    for k in range(8):
        s.casement(k * 128 + 10, h * 0.22, 108, h * 0.44, (170, 168, 158), 4, (), s.room(0.6), sill=(176, 170, 152), blind=0.4, tilt=0.15)
    s.moulding(0, (1.12, 1.0, 0.84, 0.64), (150, 144, 128))
    s.runs(80, s.SOOT, 0.05, 0.7, 0.3, 4, 0.3)
    s.foot(0.16, 0.78)


def doors(s):
    """8 pictures, 1.5 : 1: 0 barn door, 1 sliding steel door, 2 house door with a lamp and steps, 3 roller shutter,
    4 glazed double door, lit, 5 louvres, 6 barn door open on hay, 7 open bay, dark (factory_sawtooth.dark uses it)."""
    h = s.pixels
    for k, wood in ((0, (112, 70, 54)), (6, (112, 70, 54))):
        x = k * 128
        s.box(x, 0, 128, h, (70, 50, 42), height=0)
        if k == 6:
            s.box(x + 34, 4, 60, h - 4, (42, 36, 30), light=30, height=-3)
            for i in range(9):
                s.box(x + 36 + i % 3 * 19, h - 9 - i // 3 * 9, 18, 8, np.array((168, 140, 84)) * s.rng.uniform(0.6, 0.95), light=25, height=-2)
        for a, w in (((6, 57), (65, 57)) if k == 0 else ((4, 32), (92, 32))):
            s.box(x + a, 4, w, h - 5, wood, height=1)
            for i in range(0, w, 8):
                s.dim(x + a + i, 4, 1, h - 5, 0.7)
            for y in (5, h // 2, h - 6):
                s.box(x + a, y, w, 3, (148, 132, 112), height=2)
            s.line(x + a + 2, h - 6, x + a + w - 2, 7, 3, (148, 132, 112), height=2)
    s.box(128, 0, 128, h, (74, 84, 84))
    s.box(128 + 5, 4, 118, h - 4, (112, 126, 128), 130, 115, height=1)
    for i in range(0, 118, 6):
        s.dim(128 + 5 + i, 4, 2, h - 4, 0.8)
    s.box(128 + 62, 4, 3, h - 4, (58, 64, 66), height=-1)
    s.box(128, 1, 128, 3, (60, 64, 64), height=3)
    s.box(256, 0, 128, h, (158, 150, 132))
    s.box(256 + 26, 5, 76, h - 5, (184, 176, 158), height=2)
    s.box(256 + 34, 9, 60, h - 9, (70, 92, 88), 110, height=-1)
    s.box(256 + 42, 13, 44, h * 0.3, (92, 104, 104), 45, 135, light=150, height=-2)
    s.box(256 + 56, 1, 16, 4, (226, 212, 172), light=225, height=3)
    s.box(256 + 14, h - 5, 100, 5, (142, 138, 126), height=3)
    s.box(384, 0, 128, h, (92, 94, 90))
    s.shutter(384 + 7, 5, 114, h - 5, (132, 140, 134), 3)
    s.box(512, 0, 128, h, (150, 144, 130))
    s.doors(512 + 12, 7, 104, h - 7, (96, 108, 104), 4, 180, 0.9)
    s.box(512 + 8, 2, 112, 3, (222, 208, 170), light=200, height=3)
    s.box(640, 0, 128, h, (74, 78, 76))
    for y in range(1, h, 4):
        s.box(640, y, 128, 2, (128, 134, 128), height=2)
    s.box(896, 0, 128, h, (92, 88, 80))
    s.box(896 + 5, 3, 118, h - 3, (32, 30, 28), 210, 60, light=0, height=-3)
    s.box(896 + 5, 3, 118, 5, (46, 43, 39))
    s.runs(50, s.SOOT, 0, 0.4, 0.3, 4, 0.5)
    s.foot(0.12, 0.8)


def shop(s):
    """8 pictures, 1.5 : 1: 0..2 shop windows, lit, 3 shop door, 4 notice board, 5 workshop bay with tools, lit,
    6 tall hall window, 7 clock on plaster."""
    h = s.pixels
    s.weather(0.04, 50, 20)
    for k in range(3):
        x = k * 128
        s.box(x + 4, 2, 120, 8, ((74, 96, 88), (122, 62, 50), (74, 88, 108))[k], 120, height=3)  # blank board
        s.box(x + 7, 12, 114, h - 20, (176, 170, 154), height=1)
        s.box(x + 10, 14, 108, h - 24, (62, 66, 62), 50, 135, light=170, height=-2)
        for i in range(12):
            w, t = s.rng.integers(5, 9), s.rng.integers(4, 11)
            s.box(x + 12 + i * 9, h - 11 - t, w, t, np.array(s.CARS[s.rng.integers(8)]) * 1.15 + 20, light=140)
        s.box(x + 63, 14, 2, h - 24, (176, 170, 154), light=0)
    x = 384
    s.box(x + 4, 2, 120, 8, (74, 96, 88), 120, height=3)
    s.doors(x + 30, 12, 68, h - 12, (92, 74, 58), 2, 170, 0.75)
    x = 512
    s.box(x + 16, 12, 96, h - 26, (104, 80, 58), height=2)
    for i in range(6):
        s.box(x + 21 + i % 3 * 30, 15 + i // 3 * 9, 22, 7, np.array((188, 182, 164)) * s.rng.uniform(0.7, 1.05), height=3)
    x = 640
    s.box(x + 5, 4, 118, h - 4, (54, 50, 46), light=70, height=-3)
    s.box(x + 5, h - 13, 118, 13, (88, 72, 56), light=50)
    for i in range(7):
        s.box(x + 12 + i * 15, h - 13 - s.rng.integers(4, 14), 10, 12, np.array(s.CARS[s.rng.integers(8)]) * 0.9, light=60)
    s.box(x + 40, 6, 48, 2, (224, 214, 184), light=230)
    x = 768
    s.arch(x + 64, 14, 40, 10, h - 4, (178, 170, 152), height=2)
    s.arch(x + 64, 14, 33, 8, h - 5, (60, 74, 82), rough=45, light=130, height=-2)
    for a in (42, 63, 84):
        s.box(x + a, 5, 2, h - 10, (170, 166, 152), light=0)
    x = 896
    s.spot(x + 64, h / 2, 50, h * 0.42, (88, 84, 74), height=2)
    s.spot(x + 64, h / 2, 44, h * 0.37, (206, 202, 186), light=110, height=3)
    for a in range(12):
        c, d = math.cos(a * math.pi / 6), math.sin(a * math.pi / 6)
        s.spot(x + 64 + 36 * c, h / 2 + h * 0.30 * d, 3, 1.3, (50, 48, 44), light=0)
    s.line(x + 64, h / 2, x + 64, h * 0.24, 2, (40, 38, 36), light=0)
    s.line(x + 64, h / 2, x + 88, h * 0.62, 2, (40, 38, 36), light=0)
    s.foot(0.12, 0.8)


# ---------------------------------------------------------------- textures: roofs, tanks, small stuff

def tile(s):
    s.courses(0, s.pixels, 4, 128, 0.16, lap=True, bed=0.70)
    s.weather(0.07, 60, 30)
    s.moss(0.45, 1.1)
    s.runs(40, s.SOOT, 0, 0.5, 0.25, 5, 0.5)


def tin(s):
    """Corrugated roof: sheets of several ages, laps, rust."""
    h = s.pixels
    for k in range(32):
        for y in (0, h // 2):
            s.dim(k * 32, y, 32, h // 2, s.rng.uniform(0.86, 1.14))
    s.ribs(128, 0.13)
    for y in (0, h // 2):
        s.dim(0, y, s.size, 1, 0.62)
    s.blots(s.RUST, 0.7, 0.75, 44, 18)
    s.runs(110, s.RUST, 0, 0.6, 0.45, 4, 0.5)


def pale(s):
    """Fibre cement roof of the big sheds, with clear sheets now and then."""
    h = s.pixels
    s.ribs(128, 0.10)
    for k in range(16):
        s.dim(k * 64, 0, 64, h, s.rng.uniform(0.93, 1.06))
        if k % 4 == 2:
            s.box(k * 64 + 8, h * 0.15, 40, h * 0.5, (150, 164, 160), 80, 125, light=40)
    for y in (0, h // 2):
        s.dim(0, y, s.size, 1, 0.7)
    s.weather(0.05, 70, 30)
    s.moss(0.4, 1.0)
    s.runs(60, s.SOOT, 0, 0.5, 0.3, 5, 0.6)


def flat_roof(s):
    s.weather(0.07, 60, 20)
    s.blots((120, 104, 84), 0.7, 0.5, 60, 20)
    s.blots((98, 92, 84), 1.4, 0.6, 30, 12)


def concrete(s):
    for k in range(8):
        s.dim(k * 128, 0, 2, s.pixels, 0.76)
    s.dim(0, 0, s.size, 2, 1.10)
    s.weather(0.05, 60, 16)
    s.blots(s.SOOT, 1.4, 0.35, 40, 12)
    s.runs(60, s.SOOT, 0, 0.3, 0.3, 5, 0.7)
    s.foot(0.2, 0.82)


def silo(s):
    """Galvanised rings, bolted, lit unevenly; s goes once round."""
    h = s.pixels
    for y in range(0, h, 7):
        s.dim(0, y, s.size, 7, s.rng.uniform(0.95, 1.05))
        s.dim(0, y, s.size, 1, 0.62)
        s.dim(0, y + 2, s.size, 2, 1.10)
        for k in range(16):
            s.box(k * 64 + y % 14 * 4, y + 1, 2, 6, (112, 116, 114), height=2)
    s.colour *= (1 + 0.14 * np.cos(np.arange(s.size) * 2 * np.pi * 3 / s.size))[None, :, None]
    s.weather(0.05, 50, 50)
    s.runs(40, s.RUST, 0.1, 0.6, 0.35, 3, 0.4)
    s.foot(0.15, 0.74)


def staves(s):
    """Concrete tower silo or shaft with iron hoops."""
    for k in range(64):
        s.dim(k * 16, 0, 16, s.pixels, s.rng.uniform(0.93, 1.06))
        s.dim(k * 16, 0, 1, s.pixels, 0.82)
    for y in range(3, s.pixels, 6):
        s.dim(0, y, s.size, 1, 0.60)
    s.weather(0.05, 60, 30)
    s.runs(70, s.RUST, 0, 0.8, 0.35, 3, 0.4)
    s.runs(50, s.SOOT, 0, 0.3, 0.35, 6, 0.8)
    s.foot(0.18, 0.76)


def steel(s):
    s.dim(0, 0, s.size, 2, 1.25)
    s.dim(0, s.pixels - 2, s.size, 2, 0.75)
    s.weather(0.07, 40, 10)
    s.blots(s.RUST, 1.2, 0.65, 22, 8)


COATS = [(142, 48, 38), (62, 94, 58), (62, 86, 112), (172, 138, 62), (186, 178, 158), (124, 128, 128), (42, 43, 44), (192, 192, 186),
         (110, 76, 56), (100, 48, 44), (122, 144, 152), (98, 100, 74), (166, 92, 50), (76, 66, 56), (68, 106, 104), (156, 138, 108)]


def coats(s):
    """16 vehicle paints: 0 red, 1 green, 2 blue, 3 ochre, 4 cream, 5 grey, 6 black, 7 white, 8 rust, 9 maroon, 10 pale
    blue, 11 olive, 12 orange, 13 brown, 14 teal, 15 tan. Lit from above."""
    for k, tone in enumerate(COATS):
        s.box(k * 64, 0, 64, s.pixels, tone, 95 if k != 6 else 190, 128)
    s.colour *= np.linspace(1.14, 0.72, s.pixels)[:, None, None]
    s.blots((112, 96, 76), 1.4, 0.5, 14, 5)


def wood(s):
    """Rough planks lying along the strip."""
    for y in range(0, s.pixels, 3):
        for k in range(16):
            s.dim(k * 64 + y * 9, y, 64, 3, s.rng.uniform(0.8, 1.2))
        s.dim(0, y, s.size, 1, 0.66)
    s.weather(0.07, 40, 4)


def goods(s):
    """16 pictures, 1.5 : 1: 0..2 sacks, 3..5 crates of produce, 6 and 7 drums, 8..10 sawn timber, 11 and 12 straw bales,
    13 churns, 14 the end of a round bale, 15 baskets."""
    h, rng = s.pixels, s.rng
    for k in range(16):
        x = k * 64
        s.box(x, 0, 64, h, (74, 64, 52) if k > 2 else (118, 100, 74))
        if k < 3:
            for j in range(4):
                for i in range(4):
                    s.spot(x + 8 + i * 16 + 4 * (j % 2), (j + 0.5) * h / 4, 9.5, h / 6.4, np.array((180, 162, 126)) * rng.uniform(0.88, 1.06), height=2)
        elif k < 6 or k == 15:
            for j in range(2):
                for i in range(3):
                    a, b = x + 1 + i * 21, 1 + j * h / 2
                    s.box(a, b, 20, h / 2 - 1, np.array((140, 108, 70)) * rng.uniform(0.8, 1.1), height=1)
                    s.box(a + 1, b + 1, 18, h / 5, ((162, 92, 48), (112, 132, 62), (170, 146, 74), (130, 52, 42))[rng.integers(4)], height=2)
                    s.dim(a, b + h / 3, 20, 1, 0.6)
        elif k < 8:
            for i in range(3):
                s.box(x + 1 + i * 21, 1, 19, h - 1, COATS[(2, 12, 1, 5, 8, 0)[i + 3 * (k - 6)]], 110, 125, height=2)
                s.dim(x + 1 + i * 21, 1, 4, h, 0.7)
                s.dim(x + 15 + i * 21, 1, 5, h, 0.7)
                s.dim(x + 1 + i * 21, h * 0.35, 19, 1, 0.6)
        elif k < 11:
            for y in range(0, h, 3):
                s.box(x, y, 64, 3, np.array((186, 150, 100)) * rng.uniform(0.78, 1.08), height=1)
                s.dim(x, y, 64, 1, 0.55)
            for a in (10, 50):
                s.box(x + a, h // 2, 4, 3, (74, 56, 42))
        elif k < 13:
            for j in range(3):
                for i in range(2):
                    s.box(x + 1 + i * 32, 1 + j * h / 3, 30, h / 3 - 1, np.array((186, 156, 92)) * rng.uniform(0.82, 1.08), height=2)
                    s.dim(x + 10 + i * 32, 1 + j * h / 3, 1, h / 3, 0.7)
                    s.dim(x + 22 + i * 32, 1 + j * h / 3, 1, h / 3, 0.7)
        elif k == 13:
            for i in range(4):
                s.box(x + 2 + i * 16, h * 0.3, 12, h * 0.7, (160, 164, 162), 90, 135, height=2)
                s.box(x + 5 + i * 16, 2, 6, h * 0.3, (140, 146, 146), 90, 135, height=1)
        else:
            s.box(x, 0, 64, h, (178, 146, 84))
            for f in (0.95, 0.7, 0.45, 0.2):
                s.spot(x + 32, h / 2, 31 * f, h / 2 * f, (126, 98, 56), inner=0.8)
    s.weather(0.05, 12, 5)


def vehicles(s):
    """16 pictures that fill the whole face: 0 and 1 cab side (front to the left), 2 and 3 cab front, 4 grille of a tractor,
    5 glass all round a cab, 6 planked body, 7 tarpaulin, 8 stock body with cattle behind the slats, 9 side of a combine,
    10 its reel, 11 and 12 the side of a bus, 13 bus front, 14 back of a lorry, 15 empty planked trailer."""
    h, glass = s.pixels, (58, 74, 82)
    for k, tone in ((0, COATS[2]), (1, COATS[15])):
        x = k * 64
        s.box(x, 0, 64, h, tone, 95, 128)
        s.box(x + 10, h * 0.14, 32, h * 0.36, glass, 42, 138, light=20, height=-1)
        s.box(x + 46, h * 0.1, 1, h * 0.8, np.array(tone) * 0.5)
        s.dim(x, h * 0.54, 64, 1, 0.6)
        s.dim(x, h * 0.78, 64, h * 0.22, 0.45)
        s.box(x + 128, 0, 64, h, tone, 95, 128)
        s.box(x + 128 + 6, h * 0.12, 52, h * 0.36, glass, 42, 138, height=-1)
        s.box(x + 128 + 16, h * 0.58, 32, h * 0.2, (52, 52, 50), height=-1)
        for a in (4, 50):
            s.box(x + 128 + a, h * 0.62, 10, h * 0.13, (228, 220, 190), 60, 135, light=130, height=1)
        s.box(x + 128, h * 0.84, 64, h * 0.16, (96, 96, 92), metal=40, height=2)
    s.box(256, 0, 64, h, (50, 50, 48))
    for y in range(2, h - 2, 4):
        s.box(256 + 10, y, 44, 2, (96, 96, 90), height=1)
    for a in (2, 52):
        s.box(256 + a, h * 0.2, 10, h * 0.16, (226, 218, 186), light=120, height=1)
    s.box(320, 0, 64, h, glass, 42, 138, light=20)
    s.dim(320, 0, 64, h * 0.3, 1.35)
    for a in (0, 30, 60):
        s.box(320 + a, 0, 4, h, (84, 84, 80), light=0, height=2)
    for y in (0, h - 5):
        s.box(320, y, 64, 5, (84, 84, 80), light=0, height=2)
    for k, tone in ((6, (122, 94, 64)), (15, (112, 98, 76))):
        s.box(k * 64, 0, 64, h, (52, 44, 36))
        for y in range(1, h, 9):
            s.box(k * 64, y, 64, 7, np.array(tone) * s.rng.uniform(0.85, 1.12), height=1)
        for a in (0, 20, 41, 60):
            s.box(k * 64 + a, 0, 4, h, (74, 78, 74), height=2)
    s.box(448, 0, 64, h, (112, 110, 84), 200)
    for a in range(0, 64, 13):
        s.colour[:, 448 + a:min(448 + a + 13, 512)] *= np.linspace(1.18, 0.78, min(13, 64 - a))[None, :, None]
    s.dim(448, h * 0.86, 64, h * 0.14, 0.6)
    s.box(512, 0, 64, h, (40, 34, 30))
    for i in range(5):
        s.spot(512 + 8 + i * 12, h * 0.5, 8, h * 0.28, ((126, 74, 48), (170, 160, 142), (64, 50, 42))[i % 3])
    for y in range(0, h, 11):
        s.box(512, y, 64, 6, (142, 128, 104), height=2)
    for a in (0, 30, 60):
        s.box(512 + a, 0, 4, h, (104, 104, 98), height=2)
    s.box(576, 0, 64, h, (166, 134, 58), 95, 128)
    s.box(576 + 4, h * 0.2, 26, h * 0.45, (124, 100, 46), height=1)
    for y in range(int(h * 0.24), int(h * 0.62), 4):
        s.dim(576 + 6, y, 22, 1, 0.55)
    s.box(576 + 34, h * 0.3, 26, h * 0.3, (142, 114, 50), height=2)
    s.spot(576 + 47, h * 0.45, 8, h * 0.12, (60, 58, 54), height=3)
    s.dim(576, h * 0.8, 64, h * 0.2, 0.5)
    s.box(640, 0, 64, h, (62, 56, 46))
    for y in range(3, h, 10):
        s.box(640, y, 64, 3, (176, 146, 66), height=2)
    for a in range(0, 64, 5):
        s.dim(640 + a, 0, 1, h, 0.6)
    s.box(704, 0, 128, h, (178, 168, 142), 95, 128)
    s.box(704, h * 0.56, 128, h * 0.44, (104, 58, 46), 95, 128)
    for i in range(6):
        s.box(704 + 5 + i * 20, h * 0.18, 17, h * 0.32, glass, 42, 138, light=130, height=-1)
    for a in (22, 98):
        s.spot(704 + a, h, 11, h * 0.2, (34, 34, 33), rough=200)
    s.box(832, 0, 64, h, (178, 168, 142), 95, 128)
    s.box(832, h * 0.56, 64, h * 0.44, (104, 58, 46), 95, 128)
    s.box(832 + 5, h * 0.14, 54, h * 0.38, glass, 42, 138, light=80, height=-1)
    for a in (5, 50):
        s.box(832 + a, h * 0.68, 9, h * 0.12, (228, 220, 190), light=150, height=1)
    s.box(896, 0, 64, h, (112, 104, 88))
    s.box(896 + 31, 0, 2, h, (62, 58, 50))
    for a in (3, 54):
        s.box(896 + a, h * 0.8, 7, h * 0.12, (138, 42, 34), light=60)
    s.blots((104, 88, 70), 1.3, 0.5, 14, 14)
    s.foot(0.2, 0.75)


def hide(s):
    """Coats of cattle: s 0..0.33 red-brown, 0.33..0.66 black and white, the rest cream."""
    n = s.size // 3
    s.colour[:, :n] = (124, 74, 48)
    s.colour[:, n:2 * n] = np.where(s.noise(18, 8)[:, n:2 * n, None] > 0, (46, 42, 40), (188, 182, 168))
    s.colour[:, 2 * n:] = (176, 160, 132)
    s.colour *= np.linspace(1.15, 0.72, s.pixels)[:, None, None]
    s.weather(0.08, 14, 6)


def leaves(s):
    s.foliage(16, 7)


def conifer(s):
    s.foliage(7, 5, 0.6)
    for y in range(4, s.pixels, 6):
        s.dim(0, y, s.size, 2, 0.72)


def bark(s):
    s.colour *= np.clip(1 + 0.13 * s.noise(24, 2), 0.5, 1.6)[..., None]
    s.colour *= np.linspace(1.2, 0.7, s.pixels)[:, None, None]


def ends(s):
    """Stacked logs seen from the end, three rows."""
    h = s.pixels
    for j in range(3):
        for i in range(64):
            x, y, r = i * 16 + 8 * (j % 2), (j + 0.5) * h / 3, s.rng.uniform(0.42, 0.52)
            s.spot(x, y, 16 * r, h / 3 * r, np.array((190, 152, 102)) * s.rng.uniform(0.8, 1.08), height=2)
            s.spot(x, y, 16 * r, h / 3 * r, (92, 68, 48), inner=0.78, height=2)
            s.spot(x, y, 2, 1, (138, 100, 62))


# ---------------------------------------------------------------- textures: the land. These tile downwards as well.

def crop(s, deep=0.07, rows=6, tram=True, ruts=(116, 94, 62)):
    """Standing corn sown in rows, with the two ruts of a sprayer in every band."""
    h = s.pixels
    s.colour *= (1 + deep * np.cos(2 * np.pi * rows * s.down / h) + 0.06 * s.noise(3, 2) + 0.035 * s.noise(120, 50))[..., None]
    s.height[:] = s.noise(4, 2)
    if tram:
        for t in (0.42, 0.56):
            s.put(np.clip(1.5 - np.abs(s.down - h * t), 0, 1) * 0.8, ruts, height=-2)


def furrows(s, rows=7):
    h = s.pixels
    wave = np.cos(2 * np.pi * (rows * s.down / h + 0.05 * s.noise(60, 60)))
    s.colour *= np.clip(1 + 0.24 * wave + 0.10 * s.noise(5, 3) + 0.08 * s.noise(120, 30), 0.5, 1.6)[..., None]
    s.height[:] = wave * 1.2


def stubble(s):
    h = s.pixels
    s.colour *= np.clip(1 + 0.12 * np.cos(2 * np.pi * 8 * s.down / h) + 0.10 * s.noise(3, 2) + 0.04 * s.noise(90, 50), 0.5, 1.6)[..., None]
    for t in (0.25, 0.75):  # swaths of straw
        s.put(np.clip(1 - np.abs(s.down - h * t) / 3.5, 0, 1) * (0.55 + 0.25 * s.noise(8, 4)), (208, 184, 122), height=1)
    s.blots((132, 112, 78), 1.5, 0.4, 30, 14)


def pasture(s):
    s.colour *= np.clip(1 + 0.13 * s.noise(5, 3) + 0.04 * s.noise(50, 24), 0.5, 1.6)[..., None]
    s.blots((134, 124, 84), 0.9, 0.4, 22, 10)  # trodden


def earth(s):
    """Beaten earth with the tracks of wheels."""
    s.weather(0.05, 40, 24)
    s.blots((112, 112, 76), 1.2, 0.5, 26, 14)
    s.blots((112, 96, 76), 0.9, 0.4, 34, 18)
    h, worn = s.pixels, np.clip(0.4 + 0.5 * s.noise(90, 50), 0, 1)
    for t in (0.36, 0.62):
        s.put(np.clip(1.8 - np.abs(s.down - h * t - 1.4 * s.noise(110, 70)), 0, 1) * 0.35 * worn, (96, 82, 64), height=-1)


def tarmac(s):
    """A road from edge to edge: worn wheel tracks, a broken line, dusty sides."""
    s.weather(0.03, 40, 12)
    h = s.pixels
    for t in (0.18, 0.36, 0.64, 0.82):
        s.dim(0, h * t - 1, s.size, 3, 0.92)
    s.put((np.abs(s.down / h - 0.5) - 0.41 + 0.02 * s.noise(30, 20)) * 9, (132, 120, 98))
    for x, y, w in ((90, 4, 60), (430, 15, 44), (770, 6, 80)):
        s.dim(x, y, w, 8, 0.86)
    for k in range(32):
        s.box(k * 32, h // 2, 14, 1, (184, 180, 164))


def water(s):
    s.colour *= np.clip(1 + 0.10 * s.noise(40, 5), 0.6, 1.5)[..., None]


def paddy(s):
    """Flooded field: sky in the water, tufts of young rice in rows."""
    h = s.pixels
    s.put(np.clip(s.noise(90, 20) * 0.4 + 0.3, 0, 1) * 0.25, (124, 142, 148), rough=115)
    s.put(np.clip(s.noise(40, 14) - 1.1, 0, 1) * 0.7, (112, 98, 74))
    for y in range(3, h, 6):
        for x in range(0, s.size, 6):
            tone = np.array((96, 128, 58)) * s.rng.uniform(0.8, 1.2)
            s.box(x + s.rng.integers(0, 3), y + s.rng.integers(-1, 2), 2 + s.rng.integers(0, 2), 2, tone, 170, 90, height=1)


def bush(s):
    """Side of a hedge-like row of bushes, crown at the top; bare soil from t 0.8 down."""
    clump = s.noise(14, 7) + 0.6 * s.noise(4, 3)
    s.colour *= np.clip(1 + 0.20 * clump, 0.5, 1.7)[..., None] * np.linspace(1.22, 0.55, s.pixels)[:, None, None]
    s.height[:] = clump * 1.5
    for _ in range(90):
        s.box(s.rng.integers(s.size), s.rng.integers(2, s.pixels // 2), 2, 2, ((150, 168, 92), (176, 170, 130))[s.rng.integers(2)], height=2)
    s.put((s.down / s.pixels - 0.80 + 0.05 * s.noise(14, 90)) * 12, np.array((122, 94, 68)), height=-2)


def rows(s):
    """The same bushes from above, two rows to a band, for the lower levels of detail."""
    turn = 4 * np.pi * (s.down / s.pixels - 0.25)
    leaf = s.noise(3, 2) + 0.5 * s.noise(7, 3)
    share = np.clip(np.cos(turn) * 2.6 + 2.9 + 0.4 * leaf, 0, 1)
    tone = np.clip(1 + 0.18 * leaf, 0.6, 1.5) * (0.85 + 0.24 * np.cos(turn) - 0.10 * np.sin(turn))
    s.colour += share[..., None] * (np.array((86, 110, 56)) * tone[..., None] - s.colour)
    s.height[:] = share * 2


def drying(s):
    """Concrete floor with raked beds of the harvest in several shades, 8 to a repeat."""
    h = s.pixels
    s.weather(0.04, 50, 12)
    tones = ((126, 78, 52), (166, 132, 84), (104, 66, 48), (178, 162, 128))
    for k in range(8):
        x = k * 128
        s.box(x + 8, 3, 112, h - 6, np.array(tones[k % 4]) * s.rng.uniform(0.92, 1.08), 210, height=1)
        for a in range(10, 118, 6):
            s.dim(x + a, 3, 2, h - 6, 0.82)


def palm(s):
    s.colour *= np.linspace(1.25, 0.72, s.pixels)[:, None, None]
    s.colour[:, ::8] *= 0.62
    s.colour[:, 4::8] *= 1.2


# name: (texels high, colour, painter, extra options of Sheet.strip). Order is top to bottom.
STRIPS = {
    "boards": (40, (122, 74, 58), boards, {}),
    "sheet": (38, (146, 156, 148), sheet_wall, dict(rough=145, spec=115)),
    "render": (52, (176, 164, 138), lambda s: house_wall(s, (178, 174, 162)), {}),
    "brick": (52, (132, 86, 68), lambda s: house_wall(s, (182, 178, 166), course=True), {}),
    "villa": (52, (186, 176, 152), lambda s: house_wall(s, (182, 176, 160), ((82, 104, 92), (82, 104, 92))), {}),
    "block": (52, (176, 156, 124), lambda s: house_wall(s, (112, 96, 74), ((92, 108, 112), (122, 88, 64), (98, 110, 86)), every=2), {}),
    "office": (44, (160, 150, 128), office, {}),
    "shop": (48, (172, 162, 140), shop, {}),
    "tile": (36, (142, 82, 62), tile, dict(rough=190)),
    "roof": (40, (134, 136, 132), tin, dict(rough=150, spec=112)),
    "pale": (32, (146, 144, 136), pale, dict(rough=185)),
    "flat": (24, (158, 142, 116), flat_roof, dict(rough=210)),
    "concrete": (22, (146, 141, 128), concrete, {}),
    "silo": (42, (164, 168, 164), silo, dict(rough=95, spec=130, metal=70, grain=0.015)),
    "staves": (34, (152, 147, 134), staves, {}),
    "steel": (14, (92, 98, 96), steel, dict(rough=145, spec=115, metal=30)),
    "coats": (16, (120, 120, 120), coats, dict(rough=95, spec=128, grain=0.015)),
    "doors": (48, (100, 100, 96), doors, dict(grain=0.02)),
    "wood": (14, (142, 124, 98), wood, {}),
    "goods": (28, (100, 90, 70), goods, {}),
    "vehicles": (46, (100, 100, 96), vehicles, dict(grain=0.015)),
    "hide": (12, (120, 80, 60), hide, {}),
    "leaves": (24, (84, 104, 58), leaves, dict(rough=210, grain=0.07)),
    "conifer": (22, (56, 80, 58), conifer, dict(rough=210, grain=0.07)),
    "palm": (14, (106, 122, 66), palm, dict(rough=190)),
    "bark": (12, (112, 86, 62), bark, dict(rough=215)),
    "ends": (22, (52, 42, 34), ends, {}),
    "chips": (12, (150, 112, 74), lambda s: s.heap(((162, 124, 86), (132, 98, 68)), 3, 3, 320), dict(rough=215, grain=0.08)),
    "ripe": (48, (194, 160, 88), crop, dict(rough=210, grain=0.05)),
    "green": (40, (106, 124, 62), lambda s: crop(s, 0.16, 8, True, (112, 92, 66)), dict(rough=210, grain=0.05)),
    "plough": (40, (116, 88, 66), furrows, dict(rough=220, grain=0.05)),
    "stubble": (40, (178, 152, 98), stubble, dict(rough=215, grain=0.05)),
    "pasture": (24, (112, 122, 72), pasture, dict(rough=215, grain=0.05)),
    "earth": (36, (146, 126, 98), earth, dict(rough=215, grain=0.04)),
    "tarmac": (28, (96, 95, 92), tarmac, dict(rough=205, grain=0.04)),
    "paddy": (48, (88, 104, 104), paddy, dict(rough=125, spec=110)),  # rougher than water: smooth, it glared pure white in a low sun
    "water": (12, (74, 98, 102), water, dict(rough=30, spec=140)),
    "bush": (40, (86, 110, 56), bush, dict(rough=205, grain=0.06)),
    "rows": (56, (128, 100, 72), rows, dict(rough=210, grain=0.05)),
    "drying": (28, (164, 158, 142), drying, {}),
}
# Fields and yards beside the game's own fields, which are much darker than ours came out in the first Forge pictures.
TONE = {"ripe": 0.64, "stubble": 0.64, "green": 0.62, "pasture": 0.68, "plough": 0.80, "earth": 0.74, "bush": 0.72, "rows": 0.72,
        "drying": 0.82}
SHEETS = {
    "cwp_rural_01": (61, ("boards", "sheet", "render", "brick", "office", "shop", "tile", "roof", "pale", "concrete", "silo", "staves",
                          "steel", "coats", "doors", "wood", "goods", "vehicles", "hide", "leaves", "conifer", "bark", "ends", "chips",
                          "ripe", "green", "plough", "stubble", "pasture", "earth", "tarmac")),
    "cwp_rural_02": (62, ("sheet", "villa", "block", "tile", "roof", "flat", "concrete", "silo", "steel", "coats", "doors", "wood", "goods",
                          "vehicles", "leaves", "palm", "bark", "chips", "ripe", "green", "plough", "pasture", "earth", "paddy", "water",
                          "bush", "rows", "drying")),
}


def paint(name):
    factories.BAYS.clear()
    factories.BAYS.update(BAYS)
    seed, names = SHEETS[name]
    sheet = Canvas(1024, seed=seed)
    for strip in names:
        pixels, colour, painter, more = STRIPS[strip]
        painted = sheet.strip(strip, pixels, colour, **more)
        painter(painted)
        painted.colour *= TONE.get(strip, 1.0)
    return sheet.done()


# ---------------------------------------------------------------- shapes

class Part(factories.Part):
    """factories.Part; far away, fields are cut along a coarser grid."""

    def deepen(self, foot=-0.10):
        """Far away one quad is the whole wall and starts just under the ground. Runs every such edge on down to foot,
        and its picture with it, so that nothing above the ground changes and slopes show no gap."""
        base = 0
        for face in self.faces:
            points, uvs = [np.array(self.verts[i], float) for i in face], [np.array(q, float) for q in self.uvs[base:base + len(face)]]
            for k, i in enumerate(face):
                if -0.08 < points[k][2] < -0.012:
                    n = max((k - 1, (k + 1) % len(face)), key=lambda j: points[j][2])
                    rise = points[n][2] - points[k][2]
                    if rise > 0.02:
                        f = (points[k][2] - foot) / rise
                        self.verts[i] = tuple(points[k] + (points[k] - points[n]) * f)
                        self.uvs[base + k] = tuple(uvs[k] + (uvs[k] - uvs[n]) * f)
            base += len(face)

    def done(self):
        cut = kit.split_ground
        if self.level == 2:
            self.deepen()
        if self.level == 2:
            kit.split_ground = lambda mesh: cut(mesh, 0.5)
        try:
            return [self.finish("part%d" % self.level, sharp=52)]
        finally:
            kit.split_ground = cut


def coat(k):
    """Skin of one vehicle paint."""
    return "coats", 0.030, (k + 0.25) / 16, (0.05, 0.95)


@contextmanager
def grown(p, old=(0, 0), new=None, f=1.25):
    """What is built inside comes out f times as large, with the point old moved to new. Buildings are drawn in the scale
    of our towns; vanilla's village houses, which stand beside these farms, are larger."""
    base, new = len(p.verts), new or old
    yield
    p.verts[base:] = [(new[0] + (x - old[0]) * f, new[1] + (y - old[1]) * f, z * f) for x, y, z in p.verts[base:]]


def spread(a, b, step):
    """a, b and the grid lines between them."""
    inner = [k * step for k in range(math.floor(a / step) + 1, math.ceil(b / step)) if a + 1e-6 < k * step < b - 1e-6]
    return [a, *inner, b]


def field(p, x0, y0, x1, y1, strip, z=0.0, turn=False, seed=0, edge=True, road=False):
    """Level piece of land with its rows along x, or along y with turn. The strip is laid in bands between the grid lines
    that finish() cuts along anyway, so they cost nothing. edge: True or the letters (frbl) of the sides that run down into the ground, steeply
    for crops that stand up and as a bank for bare land. road: one band from side to side."""
    step, z = (0.5, 0.0) if p.level == 2 else (0.25, z)
    wide = p.sheet.strips[strip][1] / p.sheet.size / step
    (a0, a1), (b0, b1) = ((y0, y1), (x0, x1)) if turn else ((x0, x1), (y0, y1))
    lines = [b0, b1] if road else spread(b0, b1, step)
    if road:
        step = b1 - b0
        wide = p.sheet.strips[strip][1] / p.sheet.size / step
    for i, (c, d) in enumerate(zip(lines, lines[1:])):
        o = [(d, a0), (d, a1), (c, a1), (c, a0)] if turn else [(a0, c), (a1, c), (a1, d), (a0, d)]
        offset, share = seed * 0.37 + i * 0.29, min((d - c) / step, 1)
        p.quad([(*q, z) for q in o], strip, (a1 - a0) * wide, offset, (0.0, share))
    if not edge or p.level == 2:
        return
    out = 0.004 if z > 0.015 else 0.030
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i, key in enumerate("frbl"):
        if edge is not True and key not in edge:
            continue
        a, b = corners[i], corners[(i + 1) % 4]
        axis, way = i % 2, 1 if i < 2 else -1
        stops = spread(min(a[axis], b[axis]), max(a[axis], b[axis]), 0.25)[::way]
        side = (-out, out, out, -out)[i]
        for u, v in zip(stops, stops[1:]):
            g = u - out * way * (u == a[axis]), v + out * way * (v == b[axis])  # meets the next side at the corner
            top, foot = [(w, a[1 - axis]) for w in (u, v)], [(w, a[1 - axis] + side) for w in g]
            c, d, e, f = (q if axis == 0 else q[::-1] for q in (*foot, *top[::-1]))
            p.quad([(*c, -0.03), (*d, -0.03), (*e, z), (*f, z)], strip, 0.05, u * 0.2, (0.62, 0.82))


def bushes(p, x0, y0, x1, y1, turn=False, seed=0, high=0.042):
    """Planted rows along x, or along y with turn: ridges 0.125 apart, 128 triangles a square; at level 1 every second one,
    with two painted rows on it, 32 a square; far away flat."""
    if p.level == 2:
        return field(p, x0, y0, x1, y1, "rows", 0.0, turn, seed)
    wide, long, high = (0.125, 0.25, high) if p.level == 0 else (0.25, 0.5, high * 0.72)  # steeper than finish() cuts
    (a0, a1), (b0, b1) = ((y0, y1), (x0, x1)) if turn else ((x0, x1), (y0, y1))
    foot, n = -0.015, round((b1 - b0) / wide)

    def at(u, v, w):
        return (v, u, w) if turn else (u, v, w)

    stops = spread(a0, a1, long)
    for i in range(n):
        low, top = b0 + i * wide, b0 + (i + 0.5) * wide
        for a, b in zip(stops, stops[1:]):
            for near, way in ((low, 1), (low + wide, -1)):
                o = [at(a, near, foot), at(b, near, foot), at(b, top, high), at(a, top, high)]
                flip = (way < 0) != turn
                if p.level == 0:
                    skin = ("bush", (b - a) * 0.75, seed * 0.3 + i * 0.37 + a * 0.75, (0.0, 1.0))
                else:
                    skin = ("rows", (b - a) * 0.22, seed * 0.3 + i * 0.37 + a * 0.22, (0.0, 0.5))
                p.quad([o[1], o[0], o[3], o[2]] if flip else o, *skin)
        for a, way in ((a0, -1), (a1, 1)):
            o = [at(a, low, foot), at(a, low + wide, foot), at(a, top, high)]
            p.face(o if (way > 0) != turn else o[::-1], [p.sheet.uv("bush", s, t) for s, t in ((0.0, 0.75), (0.09, 0.75), (0.045, 0.2))])


def roof(p, x0, y0, x1, y1, eave, ridge, skin, gable, turn=False, lip=0.012):
    """Pitched roof with gables, its ridge along x, or along y with turn. 6 triangles."""
    if p.level == 2:
        lip = 0
    if turn:
        a0, a1, b0, b1 = y0, y1, x0, x1
    else:
        a0, a1, b0, b1 = x0, x1, y0, y1
    m, drop = (b0 + b1) / 2, eave - (ridge - eave) / (b1 - b0) * 2 * lip

    def at(u, v, w):
        return (v, u, w) if turn else (u, v, w)

    slopes = [[at(a0 - lip, b0 - lip, drop), at(a1 + lip, b0 - lip, drop), at(a1 + lip, m, ridge), at(a0 - lip, m, ridge)],
              [at(a1 + lip, b1 + lip, drop), at(a0 - lip, b1 + lip, drop), at(a0 - lip, m, ridge), at(a1 + lip, m, ridge)]]
    fine = 1.6 if skin in ("roof", "pale") else 1.0  # corrugations are narrow
    for o in slopes:
        long, deep = a1 - a0 + 2 * lip, math.dist(o[1], o[2])
        repeat = min(long / deep * p.sheet.strips[skin][1] / p.sheet.size, long * 2.5) * fine
        p.quad([o[1], o[0], o[3], o[2]] if turn else o, skin, repeat, a0 * 0.7 + b0 * 0.9)
    for a, way in ((a0, 1), (a1, -1)):
        o = [at(a, b1, eave), at(a, b0, eave), at(a, m, ridge)][::way]
        uv = [p.sheet.uv(gable, *q) for q in ((0.01, 0.11), (0.13, 0.11), (0.07, 0.02))]
        p.face(o[::-1] if turn else o, uv)


def house(p, x0, y0, x1, y1, wall, skin, storeys=1, turn=False, high=0.064, rise=0.5, doors="f", chimney=True, foot=True):
    """Dwelling with a pitched roof. doors: sides with a front door."""
    top = high * storeys
    if foot and p.level < 2:
        crate(p, x0, y0, x1, y1, DEEP, 0.0, "concrete" if p.level == 0 else (wall, 0.2, 0, (0.9, 1.0)))
    p.box(x0, y0, x1, y1, 0.0 if p.level < 2 else -0.03, top, wall, storeys=storeys if p.level < 2 else 1)
    ridge = top + rise * (x1 - x0 if turn else y1 - y0)
    roof(p, x0, y0, x1, y1, top, ridge, skin, wall, turn)
    if p.level:
        return ridge
    o = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for key in doors:
        i = "frbl".index(key)
        a, b = o[i], o[(i + 1) % 4]
        half = 0.020 / math.dist(a, b)
        c, d = beside(along(a, b, 0.42 - half), along(a, b, 0.42 + half), 0.005)
        upright(p, c, d, 0.0, 0.048, cell("doors", 2, 8))
        e, f = beside(c, d, 0.022)
        skinned(p, [(*e, 0.048), (*f, 0.048), (*d, 0.060), (*c, 0.060)], skin)
    if chimney:
        x, y = ((x0 + x1) / 2, y0 + (y1 - y0) * 0.24) if turn else (x0 + (x1 - x0) * 0.24, (y0 + y1) / 2)
        crate(p, x - 0.012, y - 0.010, x + 0.012, y + 0.010, ridge - 0.03, ridge + 0.032, ("concrete", 0.05, 0.1), dark(p))
    return ridge


def shed(p, x0, y0, x1, y1, eave, ridge, wall, skin, turn=False, vent=False, gates=(), wide=0.09, high=None):
    """Barn or cattle shed. vent: raised ridge. gates: (side, place along it 0..1, picture of the strip doors)."""
    if p.level == 0:
        crate(p, x0, y0, x1, y1, DEEP, 0.010, "concrete")
    p.box(x0, y0, x1, y1, 0.010 if p.level == 0 else -0.03, eave, wall)
    roof(p, x0, y0, x1, y1, eave, ridge, skin, wall, turn, 0.014)
    if vent and p.level < 2:
        half, up = 0.022, 0.022
        if turn:
            m = (x0 + x1) / 2
            box = m - half, y0 + 0.05, m + half, y1 - 0.05
        else:
            m = (y0 + y1) / 2
            box = x0 + 0.05, m - half, x1 - 0.05, m + half
        if p.level == 0:
            crate(p, *box, ridge - 0.02, ridge + 0.006, ("doors", 0.10, 5.1 / 8, (0.1, 0.4)))
        roof(p, *box, ridge + 0.006 if p.level == 0 else ridge - 0.004, ridge + up, skin, wall, turn, 0.010 if p.level == 0 else 0)
    o = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for side, f, k in gates if p.level < 2 else ():
        i = "frbl".index(side)
        a, b = o[i], o[(i + 1) % 4]
        half = wide / 2 / math.dist(a, b)
        c, d = beside(along(a, b, f - half), along(a, b, f + half), 0.006)
        upright(p, c, d, -0.03, high or eave * 0.82, cell("doors", k, 8))


def open_shed(p, x0, y0, x1, y1, front, back, bays, skin="roof", wall="sheet"):
    """Machine shed, open to -y, its roof falling to the back."""
    L = p.level
    p.side((x1, y1), (x0, y1), DEEP, back, wall)
    for x, way in ((x0, 1), (x1, -1)):
        o = [(x, y1, -0.03), (x, y0, -0.03), (x, y0, front), (x, y1, back)]
        p.face(o[::way], [p.sheet.uv(wall, s, t) for s, t in ((0.01, 1), (0.12, 1), (0.12, 0), (0.01, 0.2))][::way])
        if L < 2:  # inside
            i = x + 0.006 * way
            o = [(i, y0, -0.03), (i, y1, -0.03), (i, y1, back), (i, y0, front)]
            p.face(o[::way], [p.sheet.uv(*q) for q in [(dark(p)[0], dark(p)[2] + 0.01 * k, 0.6) for k in range(4)]])
    d = 0.014 if L < 2 else 0
    skinned(p, [(x0 - d, y0 - d, front), (x1 + d, y0 - d, front), (x1 + d, y1 + d, back), (x0 - d, y1 + d, back)], skin)
    if L == 2:
        return upright(p, (x0, y0), (x1, y0), DEEP, front, "steel")
    upright(p, (x0, y1 - 0.006), (x1, y1 - 0.006), -0.03, back, dark(p))
    upright(p, (x0 - d, y0 - d), (x1 + d, y0 - d), front - 0.014, front, ("steel", 0.3, 0))
    for k in range(1, bays):
        x = x0 + (x1 - x0) * k / bays
        crate(p, x - 0.005, y0, x + 0.005, y0 + 0.010, -0.03, front - 0.002, ("wood", 0.02, 0.1), skip="" if L == 0 else "b")


def steel_silo(p, x, y, r, high, climb=True):
    """Bolted steel bin with a cone roof."""
    L, sides = p.level, (10, 7, 5)[p.level]
    if L == 0:
        lathe(p, x, y, [(r + 0.008, DEEP), (r + 0.008, 0.012), (r, 0.012)], sides, "concrete", 0.4)
    lathe(p, x, y, [(r, DEEP), (r, high)], sides, "silo", 1, x)
    lathe(p, x, y, [(r + 0.005 * (L == 0), high - 0.003 * (L == 0)), (r * 0.2, high + r * 0.52)], sides, "silo", 0.5, 0, (0.05, 0.3), cap="steel")
    if L == 0:
        lathe(p, x, y, [(r * 0.2, high + r * 0.5), (r * 0.2, high + r * 0.62), (0, high + r * 0.68)], 6, "steel", 0.1)
    if L == 0 and climb:
        ladder(p, (x + (r + 0.008) * 0.707, y - (r + 0.008) * 0.707, 0.0), (x + (r + 0.008) * 0.707, y - (r + 0.008) * 0.707, high), -45, 0.018, 0.060)


def tower_silo(p, x, y, r, high, cap="silo"):
    """Tall silo of concrete staves with a dome and a chute down its side."""
    L, sides = p.level, (11, 7, 5)[p.level]
    lathe(p, x, y, [(r, DEEP), (r, high)], sides, "staves", 1, x)
    lathe(p, x, y, [(r, high), (r * 0.72, high + r * 0.42), (0, high + r * 0.62)] if L < 2 else [(r, high), (0, high + r * 0.6)], sides, cap, 0.5, 0, (0.1, 0.4))
    if L < 2:
        crate(p, x - 0.014, y - r - 0.018, x + 0.014, y - r + 0.01, -0.03, high + 0.01, ("silo", 0.05, 0.2, (0.1, 0.9)), "steel", "b")


def grain_leg(p, x, y, high, spouts):
    """Bucket elevator in a light tower, with a spout to each of these points."""
    L = p.level
    crate(p, x - 0.014, y - 0.010, x + 0.014, y + 0.010, -0.03, high, ("sheet", 0.05, 0.02, (0.1, 0.8)))
    crate(p, x - 0.024, y - 0.018, x + 0.024, y + 0.018, high - 0.01, high + 0.040, ("steel", 0.05, 0.1), "steel", under="steel" if L == 0 else None)
    if L == 2:
        return
    for q in spouts:
        pipe(p, ((x, y, high + 0.005), q), 0.008, 4 if L == 0 else 3, "steel")
    if L == 0:
        h = 0.030
        for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            rod(p, (x + s * h, y + t * h, -0.03), (x + s * h, y + t * h, high - 0.005), 0.007)
        n = max(int(high / 0.13), 2)
        for k in range(n):
            z, w = high * k / n, high * (k + 1) / n
            for a, b in (((-h, -h), (h, -h)), ((h, h), (-h, h)))[:: 1 if k % 2 else -1]:
                rod(p, (x + a[0], y + a[1], z), (x + b[0], y + b[1], w - 0.01), 0.005)


# ---------------------------------------------------------------- plants, fences, animals

def tree(p, x, y, size=0.055, seed=0):
    """Broad crown on a trunk. 46 triangles, 15 at level 1."""
    turn, L = (x * 7 + y * 13 + seed) % 6.28, p.level
    if L == 2:
        return
    s = (x * 3.1 + y * 1.7) % 1
    if L == 1:
        return lathe(p, x, y, [(size * 0.62, -0.02), (size * 0.94, size * 1.1), (0, size * 2.15)], 5, "leaves", 0.1, s, turn=turn)
    lathe(p, x, y, [(size * 0.13, -0.03), (size * 0.09, size * 0.8)], 3, "bark", 0.02)
    lathe(p, x, y, [(size * 0.5, size * 0.55), (size * 0.92, size * 1.0), (size * 0.72, size * 1.65), (0, size * 2.05)], 5, "leaves", 0.12, s, turn=turn)
    a = turn + 2
    lathe(p, x + size * 0.42 * math.cos(a), y + size * 0.42 * math.sin(a), [(size * 0.62, size * 1.05), (size * 0.5, size * 1.75), (0, size * 2.3)], 5, "leaves", 0.1, s + 0.4, turn=a)


def trees(p, places, size=0.055):
    for i, (x, y) in enumerate(places):
        tree(p, x, y, size * (0.82 + 0.11 * (i * 7 % 5)), i)


def windbreak(p, a, b, n, size=0.06):
    """Row of trees; far away one long clump."""
    if p.level == 2:
        c, d = (beside(a, b, size * 0.6)), beside(b, a, size * 0.6)
        ridge = [(*q, size * 1.8) for q in (a, b)]
        for (u, v), top in ((c, ridge), (d, ridge[::-1])):
            skinned(p, [(*u, -0.03), (*v, -0.03), top[1], top[0]], "leaves")
        return
    trees(p, [along(a, b, (k + 0.5 + 0.2 * math.sin(k * 5)) / n) for k in range(n)], size)


def fir(p, x, y, size=0.06):
    """Conifer. 26 triangles, 5 at level 1, 3 at level 2."""
    L, turn, s = p.level, (x * 9 + y * 5) % 6.28, (x + y) % 1
    if L:
        return lathe(p, x, y, [(size * 0.80, -0.02), (0, size * 3.1)], 5 if L == 1 else 3, "conifer", 0.1, s, turn=turn)
    lathe(p, x, y, [(size * 0.12, -0.03), (size * 0.10, size * 0.7)], 3, "bark", 0.02)
    for r, low, top in ((0.78, 0.45, 1.75), (0.60, 1.15, 2.45), (0.40, 1.85, 3.15)):
        lathe(p, x, y, [(size * r, size * low), (0, size * top)], 6, "conifer", 0.12, s + r, turn=turn + low)


def palm_tree(p, x, y, high=0.13, r=0.075):
    """Leaning trunk under a star of drooping fronds. 34 triangles, 13 at level 1."""
    L, turn = p.level, (x * 7 + y * 13) % 6.28
    if L == 2:
        return
    tx, ty = x + 0.018 * math.cos(turn), y + 0.018 * math.sin(turn)
    rod(p, (x, y, -0.03), (tx, ty, high), 0.010, "bark")
    n = 14 if L == 0 else 10
    ring = [(r * (1 if k % 2 == 0 else 0.34), turn + 2 * math.pi * k / n, -0.030 if k % 2 == 0 else 0.004) for k in range(n)]
    ring = [(tx + q * math.cos(a), ty + q * math.sin(a), high + w) for q, a, w in ring]
    for way, lift in ((1, 0.014), (-1, 0.006))[:1 + (L == 0)]:
        for k in range(n):
            a, b = ring[k], ring[(k + 1) % n]
            o = [a, b, (tx, ty, high + lift)]
            if way < 0:
                o = [(q[0], q[1], q[2] - 0.0006) for q in o][::-1]
            p.face(o, [p.sheet.uv("palm", 0.03 * k + u, t) for u, t in ((0, 0.9), (0.02, 0.9), (0.01, 0.1))])


def fence(p, points, high=0.030, step=0.125, rails=2, span=0.25):
    """Post and rail, seen from both sides. In every span 4 triangles a rail, 7 a post; level 1 has one broad rail, level 2 a coarser one."""
    if p.level == 2:
        span = 1.0
    for a, b in zip(points, points[1:]):
        long = math.dist(a, b)
        n = max(1, round(long / (0.5 if p.level == 1 else span)))
        for i in range(n):
            c, d = along(a, b, i / n), along(a, b, (i + 1) / n)
            for z, w in ((high * 0.78, 0.007), (high * 0.38, 0.007))[:rails] if p.level == 0 else ((high * 0.6, 0.010 + 0.006 * (p.level == 2)),):
                for u, v in (beside(c, d, 0.0004), beside(d, c, 0.0004)):
                    upright(p, u, v, z - w / 2, z + w / 2, ("wood", 0.12, i * 0.13, (0.1, 0.4)))
        if p.level == 0:
            m = max(1, round(long / step))
            for i in range(m):
                lathe(p, *along(a, b, i / m), [(0.0055, -0.03), (0.0050, high)], 3, "wood", 0.02, i * 0.1, turn=i, cap="wood")


def cow(p, x, y, turn, kind):
    """Simple beast, 0.053 long. 34 triangles, 10 at level 1."""
    if p.level == 2:
        return
    place, s = stand(x, y, turn), (0.05, 0.38, 0.72)[kind % 3] + (x * 7) % 0.2
    def at(u, v, w):
        return place(u * 1.5, v * 1.5, w * 1.5)

    skin, low = ("hide", 0.04, s, (0.0, 0.9)), 0.009 if p.level == 0 else 0.005
    if p.level:
        return crate(p, -0.007, -0.022, 0.007, 0.018, low, 0.024, skin, ("hide", 0.03, s, (0, 0.4)), at=at)
    crate(p, -0.007, -0.016, 0.007, 0.018, low, 0.024, skin, ("hide", 0.03, s, (0, 0.4)), at=at)
    crate(p, -0.004, -0.026, 0.004, -0.014, 0.016, 0.026, skin, ("hide", 0.02, s, (0, 0.4)), "b", at=at)
    for v in (-0.014, 0.012):
        crate(p, -0.006, v, 0.006, v + 0.004, -0.01, low, ("hide", 0.02, s, (0.6, 0.95)), at=at)


def herd(p, x0, y0, x1, y1, n, kind, seed=1):
    rng = np.random.default_rng(seed)
    spots = []
    for _ in range(400):
        q = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if len(spots) < n and all(math.dist(q, o) > 0.045 for o in spots):
            spots.append(q)
    for i, q in enumerate(spots):
        cow(p, *q, 40 + rng.uniform(-70, 70) + 180 * (i % 3 == 0), kind)


# ---------------------------------------------------------------- goods and machines

def bale(p, x, y, turn=0.0, r=0.020, long=0.036):
    """Round bale lying down. 20 triangles, 10 at level 1."""
    if p.level == 2:
        return
    at, n = stand(x, y, turn), 6 if p.level == 0 else 4
    ring = [(r * math.cos(2 * math.pi * (k + 0.5) / n), r + r * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
    for k in range(n):
        (c, w), (d, z) = ring[k], ring[(k + 1) % n]
        if w + z < r:
            continue  # on the ground
        p.quad([at(-long / 2, c, w), at(-long / 2, d, z), at(long / 2, d, z), at(long / 2, c, w)], "goods", 0.05, 11.05 / 16, (0.05, 0.3))
    for way in (1, -1):
        p.face([at(long / 2 * way, c, w) for c, w in ring[::way]], [p.sheet.uv("goods", (14.5 + 0.46 * c / r) / 16, 0.5 - 0.46 * (w - r) / r) for c, w in ring[::way]])


def pile(p, x0, y0, x1, y1, high, k, z=0.0):
    """Stack of goods from picture k of the strip goods."""
    n = max(1, round((x1 - x0) / 0.07))
    wall, end = ("goods", 0.98 / 16, (k + 0.01) / 16), ("goods", 0.98 / 16, (k + 0.01) / 16)
    for i in range(n if p.level == 0 else 1):
        a, b = (x0 + (x1 - x0) * f / (n if p.level == 0 else 1) for f in (i, i + 1))
        crate(p, a, y0, b, y1, z - 0.03 * (z == 0), high, wall, ("goods", 0.98 / 16, (k + 0.01) / 16, (0, 0.5)), skip=("l" if i else "") + ("r" if i < n - 1 and p.level == 0 else ""), r=end, l=end)


def wheel(p, at, u, v, r, wide):
    """Wheel whose outer face is at u; wide runs inwards, 0 for the face alone."""
    n = 8 if r > 0.014 else 6
    way, d = (1 if u > 0 else -1), dark(p)
    ring = [(r * math.cos(2 * math.pi * (k + 0.5) / n), r + r * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
    p.face([at(u, v + c, w) for c, w in ring[::way]], [p.sheet.uv("coats", (6.5 + 0.2 * c / r) / 16, 0.4 + 0.3 * (w - r) / r) for c, w in ring[::way]])
    for k in range(n if wide else 0):
        (c, w), (e, z) = ring[k], ring[(k + 1) % n]
        if min(w, z) < r * 0.15:
            continue  # stands on the ground
        o = [at(u, v + c, w), at(u - wide * way, v + c, w), at(u - wide * way, v + e, z), at(u, v + e, z)]
        p.quad(o if way > 0 else [o[1], o[0], o[3], o[2]], *d)


def tractor(p, x, y, turn=0.0, k=0):
    """0.085 long, nose to -y before the turn. About 85 triangles, 18 at level 1."""
    L, at, c = p.level, stand(x, y, turn), coat(k)
    if L == 2:
        return
    glass = cell("vehicles", 5, 16)
    crate(p, -0.009, -0.042, 0.009, 0.004, 0.012 if L == 0 else -0.01, 0.034, c, c, "b", at=at, f=cell("vehicles", 4, 16))
    crate(p, -0.015, 0.002, 0.015, 0.032, 0.020 if L == 0 else -0.01, 0.060, glass if L == 0 else ("vehicles", 0.06, 5.01 / 16, (0, 1)), c, at=at)
    if L:
        return
    for s in (-1, 1):
        u, v = sorted((s * 0.013, s * 0.024))
        skinned(p, [at(u, 0.002, 0.034), at(v, 0.002, 0.034), at(v, 0.040, 0.040), at(u, 0.040, 0.040)], c)  # mudguard
        wheel(p, at, s * 0.025, 0.022, 0.018, 0.011)
        wheel(p, at, s * 0.018, -0.030, 0.010, 0.007)
    rod(p, at(0.004, -0.028, 0.032), at(0.004, -0.028, 0.056), 0.005, "steel")


def trailer(p, x, y, turn=0.0, load=None, long=0.075, body=15):
    """Two-wheeled trailer; load: strip heaped in it."""
    L, at, h = p.level, stand(x, y, turn), long / 2
    if L == 2:
        return
    skin = cell("vehicles", body, 16)
    crate(p, -0.021, -h, 0.021, h, 0.016 if L == 0 else -0.01, 0.040, skin, load or dark(p), at=at)
    if L:
        return
    rod(p, at(0, -h - 0.022, 0.018), at(0, -h, 0.020), 0.006, "steel")
    for s in (-1, 1):
        wheel(p, at, s * 0.024, h * 0.35, 0.011, 0.008)
    if load:
        top = [at(-0.020, -h, 0.040), at(0.020, -h, 0.040), at(0.020, h, 0.040), at(-0.020, h, 0.040)]
        for i in range(4):
            p.face([top[i], top[(i + 1) % 4], at(0, 0, 0.054)], [p.sheet.uv(load, 0.02 * i + u, t) for u, t in ((0, 0.7), (0.02, 0.7), (0.01, 0.3))])


def combine(p, x, y, turn=0.0):
    """Combine harvester with its reel to -y before the turn. About 150 triangles, 38 at level 1."""
    L, at, c = p.level, stand(x, y, turn), coat(3)
    if L == 2:
        return crate(p, -0.03, -0.05, 0.03, 0.06, 0.0, 0.07, c, c, at=at)
    side = cell("vehicles", 9, 16)
    crate(p, -0.026, -0.018, 0.026, 0.066, 0.020 if L == 0 else -0.01, 0.062, side, c, at=at)
    crate(p, -0.020, -0.036, 0.020, -0.010, 0.036, 0.078, cell("vehicles", 5, 16), coat(4), at=at)
    crate(p, -0.062, -0.076, 0.062, -0.052, -0.01, 0.026, ("vehicles", 0.98 / 16, 10.01 / 16), ("vehicles", 0.98 / 16, 10.01 / 16), at=at, l=c, r=c)
    if L:
        return
    crate(p, -0.018, 0.000, 0.018, 0.045, 0.062, 0.074, c, "ripe", at=at)  # tank full of grain
    skinned(p, [at(-0.012, -0.054, 0.014), at(0.012, -0.054, 0.014), at(0.014, -0.020, 0.044), at(-0.014, -0.020, 0.044)], c)
    pipe(p, (at(0.026, 0.040, 0.066), at(0.040, 0.020, 0.074), at(0.074, 0.010, 0.074)), 0.005, 4, "coats", (0.2, 0.5))
    for s in (-1, 1):
        wheel(p, at, s * 0.036, 0.000, 0.019, 0.012)
        wheel(p, at, s * 0.030, 0.052, 0.011, 0.008)


def lorry(p, x, y, turn=0.0, body=6, long=0.135, cab=0, load=None):
    """Two-axle lorry, nose to -y before the turn. body: picture of the strip vehicles; load: strip or skin on an open bed.
    About 90 triangles, 28 at level 1."""
    L, at, v = p.level, stand(x, y, turn), long / 2
    if L == 2:
        return
    high = {6: 0.046, 7: 0.074, 8: 0.070, 15: 0.044}.get(body, 0.066)
    side, tone = cell("vehicles", body, 16), coat((2, 15)[cab])
    low, seat = (0.020 if L == 0 else -0.01), -v + 0.036
    crate(p, -0.021, -v, 0.021, seat, 0.012 if L == 0 else -0.01, 0.060, cell("vehicles", cab, 16), tone, at=at, l=cell("vehicles", cab, 16, True),
          f=cell("vehicles", 2 + cab, 16), b=dark(p))
    lid = load or (("vehicles", 0.05, (body + 0.05) / 16, (0.1, 0.5)) if body != 6 and body != 15 else dark(p))
    crate(p, -0.024, seat + 0.004, 0.024, v, low, high, side, lid, at=at, b=cell("vehicles", 14, 16))
    if L:
        return
    crate(p, -0.017, -v + 0.004, 0.017, v - 0.004, 0.008, 0.021, dark(p), at=at)
    for s in (-1, 1):
        wheel(p, at, s * 0.023, -v + 0.018, 0.011, 0.008)
        wheel(p, at, s * 0.024, v - 0.026, 0.011, 0.009)


def car(p, x, y, turn=0.0, k=4):
    """Small saloon, 0.078 long. 36 triangles, 18 at level 1."""
    if p.level == 2:
        return
    at, c = stand(x, y, turn), coat(k)
    crate(p, -0.017, -0.039, 0.017, 0.039, 0.005 if p.level == 0 else -0.01, 0.021, c, c, at=at)
    low, high = [(-0.015, -0.014), (0.015, -0.014), (0.015, 0.030), (-0.015, 0.030)], [(-0.012, -0.004), (0.012, -0.004), (0.012, 0.022), (-0.012, 0.022)]
    for i in range(4):
        j = (i + 1) % 4
        p.quad([at(*low[i], 0.021), at(*low[j], 0.021), at(*high[j], 0.034), at(*high[i], 0.034)], "vehicles", 0.05, 5.1 / 16, (0.15, 0.8))
    skinned(p, [at(*q, 0.034) for q in high], c)
    if p.level == 0:
        for s in (-1, 1):
            for v in (-0.024, 0.024):
                wheel(p, at, s * 0.018, v, 0.008, 0)


def bus(p, x, y, turn=0.0, long=0.175):
    """Country bus with goods on its roof. About 90 triangles, 10 at level 1."""
    if p.level == 2:
        return
    at, v, side = stand(x, y, turn), long / 2, ("vehicles", 1.96 / 16, 11.01 / 16)
    crate(p, -0.024, -v, 0.024, v, 0.010 if p.level == 0 else -0.01, 0.070, side, coat(4), at=at, f=cell("vehicles", 13, 16), b=cell("vehicles", 13, 16),
          l=("vehicles", -1.96 / 16, 12.99 / 16))
    if p.level == 0:
        crate(p, -0.017, -0.01, 0.017, v - 0.02, 0.070, 0.078, coat(5), cell("goods", 1, 16), at=at)
        for s in (-1, 1):
            for w in (-v + 0.034, v - 0.040):
                wheel(p, at, s * 0.0255, w, 0.013, 0.006)


def windpump(p, x, y, high=0.24, face=-50):
    """Steel tower with a many-bladed wheel and a tail."""
    L, h = p.level, 0.030
    if L == 2:
        return
    for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        rod(p, (x + s * h, y + t * h, -0.03), (x + s * 0.005, y + t * 0.005, high), 0.007)
        if L == 0:
            for f in (0.15,):
                a, b = h - (h - 0.005) * f, h - (h - 0.005) * (f + 0.30)
                u, v = (-t, s)
                rod(p, (x + s * a, y + t * a, high * f), (x + u * b, y + v * b, high * (f + 0.30)), 0.005)
    at, n, r = stand(x, y, face, high), (12, 8)[L], 0.046
    for way, d in ((1, -0.018), (-1, -0.015)):
        for k in range(n):
            a, b = (2 * math.pi * (k + e) / n for e in (0, 0.72))
            o = [at(0, d, 0), at(r * math.cos(a), d, r * math.sin(a)), at(r * math.cos(b), d, r * math.sin(b))]
            p.face(o[::way], [p.sheet.uv("silo", 0.03 * k + u, t) for u, t in ((0.01, 0.8), (0, 0.5), (0.01, 0.5))][::way])
    for way, e in ((1, 0.001), (-1, -0.001)):
        o = [at(e, 0.0, -0.004), at(e, 0.060, -0.014), at(e, 0.060, 0.014), at(e, 0.0, 0.004)]
        skinned(p, o if way > 0 else [o[1], o[0], o[3], o[2]], coat(0))


# ---------------------------------------------------------------- output

MODELS = {
    "cwp_farm_grain_01": (kit.model("farm_grain_01"), "cwp_rural_01", 1.6),
    "cwp_farm_grain_02": (kit.model("farm_grain_02"), "cwp_rural_02", 1.6),
    "cwp_farm_collective_01": (kit.model("farm_collective"), "cwp_rural_01", 1.6),
    "cwp_farm_ranch_01": (kit.model("farm_ranch"), "cwp_rural_01", 2.0),
    "cwp_farm_plantation_01": (kit.model("farm_plantation"), "cwp_rural_02", 2.0),
    "cwp_farm_centre_01": (kit.model("farm_centre"), "cwp_rural_01", 1.2),
    "cwp_logging_camp_01": (kit.model("logging_camp"), "cwp_rural_01", 1.0),
}
DECALS = {"cwp_logging_camp_01": "generic_forestry_worlddecal"}


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/cwp_rural"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    kit.GROUND_CELL = 0.75
    sheets = {name: paint(name) for name in SHEETS}
    for name, sheet in sheets.items():
        sheet.save(out, name)
    for name, (build, texture, half) in MODELS.items():
        if not kit.wanted(name):
            continue
        # Vanilla's own farm and forest ground, which fades into the grass.
        kit.WORLD_DECAL = DECALS.get(name, "generic_rural_farm_worlddecal")
        levels = [build(sheets[texture], i) for i in range(3)]
        count = [sum(len(f.vertices) - 2 for o in level for f in o.data.polygons) for level in levels]
        spots = [v.co for v in levels[0][0].data.vertices]
        print("BUILT %s %s x %.2f..%.2f y %.2f..%.2f top %.2f" % (name, count, *(m(q[i] for q in spots) for i in (0, 1) for m in (min, max)), max(q.z for q in spots)), flush=True)
        kit.publish(out, name, texture, levels, percent=(0.0, 16.0, 8.0) if half > 1.5 else (0.0, 12.0, 6.0), world_half=half, source="rural.py")


if __name__ == "__main__":
    main()
