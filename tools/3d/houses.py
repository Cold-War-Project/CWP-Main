"""Low-rise housing for city hubs: a suburban close, terraced houses and garden-city flats.

    blender --background --factory-startup --python tools/3d/houses.py -- [OUT_DIR]

Original models and textures. Each model fills one 1 x 1 cell of the city grid with several
houses, their gardens and hedges.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np

import kit

TEXTURE = "cwp_houses_01"


def paint():
    """The sheet, 1024 texels square, top to bottom. s runs along a strip, t down it (0 top, 1 bottom).

    Old strips, about 1.35 times as high as before. Storeys have 4 bays to a repeat, drawn for a bay as wide as high;
    windows at s 0.055..0.195 from the left of a bay, t 0.24..0.72; blank wall at s 0..0.05 of every bay, t 0..0.2:
      brick_low, render_low, wood_low   windows in bays 0 and 2, doors under a hood in 1 and 3, plinth at the foot
      brick_up, render_up               windows in all bays; brick arches and stone sills, or shutters beside the frames
      tile_red, tile_grey   16 courses, 64 tiles along, ridge at t 0, gutter at t 1, moss; no objects
      hedge, lawn (mown, worn spots, daisies)
      path       two rows of slabs;   trim   weathered white boards
      garage     5 doors to a repeat, one is 0.2 wide in s; door with panels, a row of small panes and a handle
    New strips. Those with cells hold separate pictures: picture k of n is quad(points, strip, 1 / n, k / n). The
    pictures are squeezed: the proportion wide : high they are meant for is given.
      entrance   8 cells, 1.2 : 1: front doors: 0 panelled with fanlight, 1 with a porch on posts, 2 round brick arch,
                 3 glazed porch, 4 pair of doors, 5 cottage door with a lamp and climbing plant, 6 French windows, 7 back
                 door with bins; brick around 0, 2, 4 and 7, render around the rest
      window     8 cells, 1.2 : 1, that fill the whole face: 0 and 1 bay window with panel below, 2 sash, 3 shop front, 4 stair
                 window, coloured glass, 5 wide picture window, 6 small round window in render, 7 shutters closed
      gate       8 cells, 1.5 : 1: 0..3 garage doors (white, green, brown, blue), 4 and 5 wooden garden gate, 6 iron gate,
                 7 coal hatch and meter
      dormer     8 cells, 1.2 : 1: front of a dormer that fills the face, 0..3 white boards, 4..7 tile-hung; two lights
      glass      conservatory or greenhouse: 32 panes in white bars over a low wall at t 0.8..1, plants behind, lit
      shed       8 cells, 1.2 : 1: 0..3 board shed (door, window, door and window, blank), 4 bicycles under a roof, 5 stacked
                 firewood, 6 rabbit hutches, 7 bins
      bond       red brick without windows;   bond_pale   yellow-grey brick
      plain      8 cells of render: white, cream, sand, pink, pale green, pale blue, grey, ochre
      fence      8 cells: 0 and 1 white pickets, 2 and 3 brown boards, 4 and 5 iron railings, 6 and 7 wire and posts
      leaves     tree leaves, sunlit at t 0
      flowers    flower bed; colours change every 1/8;   vegetables   rows of a kitchen garden, seen from above
      washing    32 cells of cloth that fill the whole face
      cars       8 cells that fill the whole face: roof of a car from above, front to the left; red, cream, blue, green,
                 black, grey, tan, maroon
      road       asphalt, kerbs at t 0..0.1 and 0.9..1, broken line in the middle
      pots       chimney head: stone course at t 0..0.4, sooty brick below; 16 clay pots drawn at t 0.45..1 of s 0.5..1
    """
    from factories import Canvas  # the brushes

    sheet = Canvas(1024, seed=5)
    rng, size = sheet.rng, sheet.size
    brick, render, wood = np.array((122, 80, 65)), np.array((160, 149, 126)), np.array((134, 141, 136))
    stone, white, green = np.array((156, 148, 131)), (174, 171, 160), (52, 74, 64)

    def door(s, x, y, w, h, colour, lamp=130):
        """Panelled front door with two panes at the top."""
        s.box(x, y, w, h, colour, 115, 120, 0, 0, -2)
        for i in range(2):
            a = x + w * (0.14 + 0.40 * i)
            s.box(a, y + h * 0.10, w * 0.32, h * 0.26, (84, 88, 80), 45, 135, light=lamp, height=-3)
            for t, n in ((0.44, 0.20), (0.70, 0.22)):
                s.box(a, y + h * t, w * 0.32, h * n, np.array(colour) * 0.72, light=0, height=-3)
                s.dim(a, y + h * t, w * 0.32, 1, 0.7)
        s.box(x + w * 0.88, y + h * 0.5, max(w * 0.06, 2), 3, (184, 164, 108), 70, metal=140, light=0, height=0)
        s.dim(x, y, w, 1, 0.55)

    def storey(name, colour, frame, upper):
        """One storey of 76 texels; a bay is 256 wide."""
        kind = name.split("_")[0]
        s = sheet.strip(name, 76, colour, grain=0.025)
        if kind == "brick":
            s.courses(0, 76, 3, 72, 0.13)
        elif kind == "wood":
            for y in range(0, 76, 6):  # weatherboards
                s.dim(0, y, size, 1, 0.70)
                s.dim(0, y + 1, size, 1, 1.08)
                s.height[y:y + 6] = np.linspace(0, 1.2, 6)[: 76 - y, None]
                for x in rng.integers(0, size, 5):
                    s.dim(x, y, 2, 6, 0.82)
        else:
            s.blots(np.array(colour) * 0.84, 1.3, 0.5, 70, 18)
        s.weather(0.045, 90, 30)
        s.dim(0, 0, size, 2, 0.70)
        for k in range(4):
            x = k * 256
            if not upper and k % 2:
                tone = (72, 52, 40) if k == 1 else (54, 78, 70)
                s.box(x + 84, 16, 88, 60, frame, height=1)
                s.box(x + 92, 17, 72, 7, (88, 92, 82), 45, 135, light=150, height=-2)  # fanlight
                for i in range(1, 4):
                    s.box(x + 92 + i * 18, 17, 3, 7, frame, light=0)
                door(s, x + 92, 25, 72, 47, tone)
                s.box(x + 80, 71, 96, 5, stone, height=3)
                s.box(x + 72, 9, 112, 5, frame, light=0, height=4)
                s.dim(x + 72, 9, 112, 1, 1.12)
                s.dim(x + 76, 14, 104, 3, 0.55)
                s.box(x + 186, 26, 12, 5, (222, 208, 170), light=215, height=2)
                continue
            if kind == "brick":
                for i in range(14):  # flat arch
                    s.box(x + 54 + i * 10.6, 12, 9, 6, np.array((136, 84, 62)) * rng.uniform(0.86, 1.08), height=1)
            elif kind == "render" and upper:
                for a in (32, 201):
                    s.box(x + a, 17, 23, 40, (72, 88, 74), 150, height=2)
                    for y in range(19, 56, 3):
                        s.dim(x + a + 4, y, 15, 1, 0.68)
                    s.dim(x + a + 23, 19, 5, 38, 0.72)
            else:
                s.box(x + 48, 14, 160, 44, frame, height=1)
            s.casement(x + 56, 18, 144, 37, frame, 2 if kind != "render" else 3, (0.42,) if kind != "render" else (0.3,), s.room(0.72),
                       wide=9, sill=stone if kind != "wood" else frame, over=12, blind=0.12, curtain=0.9, tilt=0.12)
            if (k + len(name)) % 3 == 0:  # window box
                s.box(x + 60, 55, 136, 4, (96, 70, 50), height=4)
                for a in rng.integers(x + 60, x + 190, 26):
                    s.box(a, 53, 7, 2, ((164, 60, 56), (188, 160, 78), (74, 92, 50))[rng.integers(3)], light=0, height=4)
        if not upper:
            for k in range(4):  # plinth, left out at the doors
                a, b = (0, 256) if k % 2 == 0 else (0, 80)
                s.box(k * 256 + a, 71, b - a, 5, stone * 0.72, 190, height=2)
                if k % 2:
                    s.box(k * 256 + 176, 71, 80, 5, stone * 0.72, 190, height=2)
        s.runs(60, s.SOOT, 0.02, 0.75, 0.24, 12, 0.3)
        s.foot(0.16, 0.80)

    storey("brick_low", brick, white, False)
    storey("brick_up", brick, white, True)
    storey("render_low", render, (124, 96, 70), False)
    storey("render_up", render, (124, 96, 70), True)
    storey("wood_low", wood, (180, 178, 169), False)
    for name, colour in (("tile_red", (126, 74, 56)), ("tile_grey", (79, 80, 83))):
        s = sheet.strip(name, 64, colour, rough=185, grain=0.03)
        s.courses(3, 64, 4, 64, 0.15, 0.78, 0.66, lap=True)
        s.weather(0.07, 160, 24)
        s.moss(0.45, 1.1)
        s.runs(50, s.SOOT, 0.05, 0.6, 0.25, 16, 0.4)
        for k in range(32):  # ridge tiles
            s.box(k * 32, 0, 30, 4, np.array(colour) * rng.uniform(0.98, 1.22), height=3)
        s.dim(0, 4, size, 1, 0.6)
        s.box(0, 61, size, 3, (108, 110, 106), 140, height=3)
        s.dim(0, 60, size, 1, 0.55)

    s = sheet.strip("hedge", 34, (60, 76, 40), rough=225, spec=60, grain=0.10)
    s.foliage(26, 8, 0.66)
    s = sheet.strip("lawn", 58, (82, 94, 52), rough=230, spec=60, grain=0.05)
    s.weather(0.08, 200, 12)
    for y in range(0, 58, 16):
        s.dim(0, y, size, 8, 1.06)
    s.blots((118, 106, 72), 1.5, 0.55, 220, 8)
    for x, y in zip(rng.integers(0, size, 90), rng.integers(0, 58, 90)):
        s.box(x, y, 7, 1, (124, 128, 92) if x % 3 else (132, 126, 62))

    s = sheet.strip("path", 28, (122, 116, 105), rough=205, grain=0.03)
    s.courses(0, 28, 14, 16, 0.09, 0.70, 0.70)
    s.weather(0.05, 70, 12)
    s.blots((84, 88, 60), 1.3, 0.45, 40, 8)

    s = sheet.strip("trim", 26, (170, 166, 155), grain=0.015)
    s.weather(0.04, 80, 10)
    for y in (9, 18):
        s.dim(0, y, size, 1, 0.80)
        s.dim(0, y + 1, size, 1, 1.05)
    s.dim(0, 0, size, 1, 1.10)
    s.runs(50, s.SOOT, 0, 0.5, 0.28, 10, 0.6)

    s = sheet.strip("garage", 28, (106, 117, 118), rough=145, grain=0.015)
    for k in range(5):
        x = k * size / 5
        s.box(x, 0, 14, 28, white, height=2)
        s.box(x + 192, 0, 13, 28, white, height=2)
        s.box(x, 0, 205, 3, white, height=2)
        s.dim(x + 14, 3, 178, 2, 0.6)
        for i in range(4):
            s.box(x + 22 + i * 42, 6, 36, 5, (62, 76, 82), 45, 135, light=50 if k == 2 else 0, height=-1)
        for y in (13, 18, 23):
            s.dim(x + 14, y, 178, 1, 0.70)
            s.dim(x + 14, y + 1, 178, 1, 1.10)
        s.box(x + 94, 19, 20, 2, (176, 174, 162), metal=100, height=2)
    s.runs(30, s.RUST, 0.2, 0.5, 0.3, 5, 0.5)

    # Front doors: eight pictures, 128 texels wide.
    s = sheet.strip("entrance", 46, render, grain=0.025)
    for k in (0, 2, 4, 7):
        cut = s.cut(k * 128, 0, 128, 46)
        s.colour[cut] = brick * rng.normal(1, 0.03, (46, 128, 1))
    at_brick = s.colour.copy()
    s.courses(0, 46, 3, 96, 0.13)
    keep = (at_brick[..., 0] - at_brick[..., 2] > 45)[..., None]  # courses on the brick cells only
    s.colour[:] = np.where(keep, s.colour, at_brick)
    s.box(34, 3, 60, 43, white, height=2)
    s.arch(64, 11, 24, 7, 12, (96, 98, 84), rough=45, light=160, height=-2)
    door(s, 42, 13, 44, 33, green)
    for a in (10, 112):
        s.box(128 + a, 8, 6, 38, white, height=4)
    for i in range(6):
        s.box(128 + 64 - 10 * (i + 1), 1 + i, 20 * (i + 1), 1, (124, 72, 56), height=4)
    s.box(128 + 4, 7, 120, 2, white, height=4)
    s.dim(128 + 16, 9, 96, 4, 0.6)
    door(s, 128 + 42, 14, 44, 32, (118, 50, 42))
    s.spot(128 + 28, 16, 5, 2.4, (230, 214, 172), light=225, height=2)
    s.arch(256 + 64, 18, 50, 14, 46, (138, 86, 64), height=2)
    s.arch(256 + 64, 18, 38, 11, 46, (46, 40, 34), height=-3)
    door(s, 256 + 38, 17, 52, 29, (84, 58, 38), 150)
    s.box(384 + 8, 4, 112, 42, white, height=2)
    for i in range(6):
        for y, h in ((7, 7), (16, 17)):
            s.box(384 + 12 + i * 18, y, 15, h, (88, 98, 98), 45, 135, light=165, height=-1)
    s.box(384 + 48, 16, 32, 30, (90, 98, 96), 45, 135, light=185, height=-2)
    s.box(384 + 63, 16, 3, 30, white, light=0, height=2)
    for i, tone in enumerate(((62, 78, 98), (118, 92, 52))):
        s.box(512 + 14 + i * 52, 4, 48, 42, white, height=2)
        s.box(512 + 20 + i * 52, 7, 36, 6, (96, 98, 84), 45, 135, light=(150, 90)[i], height=-2)
        door(s, 512 + 20 + i * 52, 14, 36, 32, tone, 60)
    door(s, 640 + 42, 14, 44, 32, (92, 106, 118))
    s.box(640 + 34, 9, 60, 3, (112, 70, 54), height=4)
    s.box(640 + 98, 15, 8, 5, (230, 214, 172), light=225, height=3)
    climb = np.clip(s.noise(9, 5) + 1.2 - np.abs(s.away(640 + 22, 0)[0]) / 14, 0, 1)
    s.put(climb, (62, 82, 42), rough=215)
    s.box(768 + 18, 6, 92, 40, white, height=1)
    for i in range(4):
        s.pane(768 + 22 + i * 21.5, 8, 18, 36, s.ROOMS[0], 1.0, 0, 0.8)
        for y in (20, 32):
            s.box(768 + 22 + i * 21.5, y, 18, 1, white, light=0)
    door(s, 896 + 22, 13, 38, 33, (102, 112, 104))
    s.casement(896 + 76, 13, 40, 14, white, 1, (), s.ROOMS[2], wide=5, curtain=1)
    for i in range(2):
        s.box(896 + 74 + i * 22, 32, 17, 14, (92, 96, 94), 130, metal=60, height=3)
        s.box(896 + 72 + i * 22, 31, 21, 2, (124, 128, 125), height=4)
    s.runs(30, s.SOOT, 0, 0.3, 0.22, 6, 0.4)

    s = sheet.strip("window", 40, white, rough=140, grain=0.02)
    for k in range(8):
        x, room = k * 128, s.room(0.85)
        if k < 2:
            for i in range(4):
                s.pane(x + 5 + i * 30.5, 4, 26, 20, room, 1.0, 0, 0.9)
                s.box(x + 5 + i * 30.5, 9, 26, 1, white, light=0)
            s.box(x, 27, 128, 13, brick if k else (128, 80, 62), 180, height=0)
            for y in range(28, 40, 3 if k else 4):
                s.dim(x, y, 128, 1, 0.74)
            s.box(x, 25, 128, 2, stone, height=3)
            s.dim(x, 27, 128, 1, 0.6)
        elif k == 2:
            for i in range(2):
                s.casement(x + 5 + i * 61, 2, 57, 35, white, 2, (0.48,), room, wide=6, curtain=0.8)
        elif k == 3:
            s.box(x, 0, 128, 40, green, height=0)
            s.box(x + 4, 1, 120, 6, (150, 126, 74), light=110, height=2)
            s.box(x + 6, 10, 76, 22, (110, 98, 72), 45, 135, light=170, height=-2)
            for i in range(6):
                s.box(x + 10 + i * 12, 24 - i % 3 * 3, 9, 8 + i % 3 * 3, ((140, 66, 52), (160, 146, 104), (84, 104, 110))[i % 3], light=80)
            door(s, x + 90, 10, 32, 30, np.array(green) * 1.2, 160)
        elif k == 4:
            for i in range(4):
                for j in range(5):
                    s.box(x + 8 + i * 29, 3 + j * 7, 25, 6, ((150, 90, 60), (92, 118, 122), (150, 138, 92), (96, 116, 84))[(i * 3 + j) % 4], 50, 135, light=130, height=-1)
        elif k == 5:
            s.pane(x + 6, 4, 80, 31, room, 1.05, 0, 0.9)
            s.pane(x + 92, 4, 30, 31, room, 1.0, 0.5, 0)
        elif k == 6:
            s.box(x, 0, 128, 40, render, 180, height=0)
            s.spot(x + 64, 20, 42, 16.5, stone, height=2)
            s.spot(x + 64, 20, 33, 13, (76, 86, 88), rough=45, spec=135, light=140, height=-2)
            s.box(x + 62, 7, 4, 26, white, light=0)
            s.box(x + 31, 19, 66, 2, white, light=0)
        else:
            for i in range(2):
                s.box(x + 6 + i * 60, 3, 56, 34, (76, 92, 78), 150, height=1)
                for y in range(6, 34, 3):
                    s.dim(x + 13 + i * 60, y, 42, 1, 0.66)
        s.dim(x, 38, 128, 2, 0.8)

    s = sheet.strip("gate", 24, (128, 122, 110), grain=0.025)
    for k in range(8):
        x = k * 128
        if k < 4:
            s.box(x + 5, 1, 118, 23, white, height=1)
            tone = np.array(((168, 165, 154), (74, 98, 82), (112, 80, 54), (76, 98, 116))[k])
            s.box(x + 10, 3, 108, 21, tone, 130, height=0)
            for i in range(1, 9) if k % 2 else ():
                s.dim(x + 10 + i * 12, 3, 2, 21, 0.72)
            for y in () if k % 2 else (8, 13, 18):
                s.dim(x + 10, y, 108, 1, 0.70)
            s.box(x + 58, 15, 12, 2, (178, 172, 150), metal=100, height=2)
            s.dim(x + 10, 3, 108, 1, 0.55)
        elif k < 7:
            s.box(x, 0, 128, 24, (58, 64, 44), 215, height=-2)
            for a in (0, 114):
                s.box(x + a, 0, 14, 24, brick * 0.95 if k != 5 else white, height=3)
                s.box(x + a, 0, 14, 3, stone, height=4)
            for i in range(12):
                if k == 6:
                    s.box(x + 18 + i * 8, 3, 3, 21, (38, 42, 42), 120, metal=40, height=2)
                else:
                    s.box(x + 16 + i * 8, 5 + abs(i - 5.5) * 0.7, 6, 18, white if k == 5 else (124, 90, 60), height=2)
            for y in (9, 19):
                s.box(x + 15, y, 98, 1, (40, 44, 44) if k == 6 else (150, 142, 126) if k == 5 else (96, 68, 46), height=3)
        else:
            s.box(x + 14, 8, 44, 16, (54, 56, 54), 140, metal=40, height=1)
            s.box(x + 18, 11, 36, 1, (96, 98, 94), height=2)
            s.box(x + 76, 5, 34, 13, (150, 148, 138), height=2)
            s.box(x + 82, 8, 14, 4, (58, 68, 72), height=1)

    s = sheet.strip("dormer", 28, white, rough=150, grain=0.02)
    for k in range(8):
        x = k * 128
        if k > 3:
            s.box(x, 0, 128, 28, (122, 72, 55), 185, height=0)
            for y in range(0, 28, 4):
                s.dim(x, y, 128, 1, 0.64)
                for a in range((y // 4 % 2) * 8, 128, 16):
                    s.dim(x + a, y, 1, 4, 0.78)
        else:
            for y in range(0, 28, 5):
                s.dim(x, y, 128, 1, 0.80)
        s.box(x, 0, 128, 3, (150, 146, 134), height=3)
        s.dim(x, 3, 128, 1, 0.6)
        s.casement(x + 16, 5, 96, 18, white, 2, (0.4,) if k % 2 else (), s.room(0.6), wide=6, sill=stone, over=5, curtain=0.8)
    s.runs(30, s.SOOT, 0.1, 0.4, 0.22, 6, 0.4)

    s = sheet.strip("glass", 22, (92, 110, 104), rough=45, spec=138, grain=0.02)
    s.put(np.clip(s.noise(16, 8) - 0.2, 0, 1) * (s.down > 7) * 0.7, (62, 86, 46))
    s.colour *= np.linspace(1.25, 0.8, 22)[:, None, None]
    s.light[:] = 95 + 30 * s.noise(60, 20).clip(-1.5, 1.5)
    s.box(0, 18, size, 4, brick, 180, 105, light=0, height=1)
    s.box(0, 17, size, 1, white, 140, light=0, height=2)
    s.box(0, 0, size, 2, white, 140, light=0, height=2)
    s.box(0, 6, size, 1, white, 140, light=0, height=2)
    for k in range(32):
        s.box(k * 32, 0, 6 if k % 4 == 0 else 3, 18, white, 140, light=0, height=2)

    s = sheet.strip("shed", 24, (116, 92, 66), rough=195, grain=0.03)
    for k in range(4):
        x = k * 128
        for i in range(16):
            s.dim(x + i * 8, 0, 8, 24, rng.uniform(0.86, 1.10))
            s.dim(x + i * 8, 0, 1, 24, 0.66)
        if k in (0, 2):
            s.box(x + 14, 4, 44, 20, (92, 70, 50), height=1)
            s.line(x + 17, 22, x + 55, 6, 2, (124, 98, 70), height=2)
            for y in (7, 19):
                s.box(x + 14, y, 44, 1, (122, 96, 68), height=2)
        if k in (1, 2):
            s.casement(x + 72, 6, 42, 10, white, 2, (), None, wide=4)
    s.box(512, 0, 128, 24, (50, 47, 42), height=-2)
    s.box(512, 0, 128, 3, (112, 116, 110), height=3)
    for i in range(7):
        a, tone = 512 + 14 + i * 16, ((132, 58, 48), (72, 94, 112), (54, 56, 54))[i % 3]
        for b in (-5, 5):
            s.spot(a + b, 18, 6, 4.8, (150, 150, 144), inner=0.72)
        s.line(a - 5, 18, a, 11, 1.4, tone)
        s.line(a, 11, a + 5, 18, 1.4, tone)
    s.box(640, 0, 128, 24, (56, 44, 34), height=-1)
    for j in range(6):
        for i in range(11):
            s.spot(640 + 6 + i * 11.8 + 5 * (j % 2), 2.4 + j * 4, 5.2, 2.1, np.array((160, 128, 88)) * rng.uniform(0.72, 1.1), height=2)
    for i in range(3):
        s.box(768 + 3 + i * 42, 2, 38, 18, (120, 96, 66), height=1)
        s.box(768 + 6 + i * 42, 4, 32, 12, (52, 48, 42), height=-1)
        for j in range(8):
            s.box(768 + 7 + i * 42 + j * 4, 4, 1, 12, (128, 130, 124))
        s.spot(768 + 20 + i * 42, 13, 8, 2.8, ((150, 144, 130), (92, 76, 60), (120, 116, 108))[i])
    s.box(896, 0, 128, 24, brick * 0.8, height=0)
    for y in range(0, 24, 3):
        s.dim(896, y, 128, 1, 0.82)
    for i in range(3):
        s.box(896 + 8 + i * 40, 6, 32, 18, ((88, 94, 92), (70, 88, 72), (88, 94, 92))[i], 130, metal=40, height=2)
        s.box(896 + 5 + i * 40, 5, 38, 2, (124, 128, 124), height=3)
        for a in range(3, 30, 6):
            s.dim(896 + 8 + i * 40 + a, 8, 2, 15, 0.78)

    s = sheet.strip("bond", 20, brick, grain=0.025)
    s.courses(0, 20, 3, 96, 0.13)
    s.weather(0.05, 70, 20)
    s.blots(s.SOOT, 1.5, 0.35, 40, 12)
    s = sheet.strip("bond_pale", 18, (152, 134, 102), grain=0.025)
    s.courses(0, 18, 3, 96, 0.13)
    s.weather(0.05, 70, 20)
    s.blots(s.SOOT, 1.1, 0.4, 40, 12)

    s = sheet.strip("plain", 18, (150, 150, 150), grain=0.02)
    for k, tone in enumerate(((172, 169, 159), (170, 158, 130), (156, 138, 106), (160, 126, 112), (130, 142, 120), (122, 136, 144), (136, 134, 128), (162, 130, 82))):
        s.colour[:, k * 128:k * 128 + 128] *= np.array(tone) / 150
    s.weather(0.04, 60, 16)
    s.runs(60, s.SOOT, 0, 0.3, 0.2, 6, 0.8)

    s = sheet.strip("fence", 14, (62, 74, 46), rough=200, grain=0.06)
    for i in range(32):
        s.box(i * 8, 2, 5, 12, np.array(white) * rng.uniform(0.92, 1.03), height=2)
        s.box(i * 8 + 1, 1, 3, 1, white, height=2)
        s.box(256 + i * 8, 0, 8, 14, np.array((116, 86, 60)) * rng.uniform(0.82, 1.12), height=1)
        s.dim(256 + i * 8, 0, 1, 14, 0.6)
        s.box(512 + i * 8, 1, 3, 13, (36, 40, 40), 120, metal=40, height=2)
    for y in (5, 10):
        s.box(0, y, 256, 1, (140, 137, 127), height=1)
        s.box(512, y - 2, 256, 1, (46, 51, 50), 120, height=3)
        s.box(768, y - 2, 256, 1, (128, 130, 124), 130, height=1)
    for i in range(8):
        s.box(256 + i * 32, 0, 5, 14, (98, 72, 50), height=3)
        s.box(768 + i * 32, 0, 5, 14, (128, 116, 94), height=3)
    s.box(512, 12, 256, 2, stone * 0.85, height=3)

    s = sheet.strip("leaves", 12, (66, 82, 42), rough=215, spec=60, grain=0.10)
    s.foliage(14, 5, 0.70)

    s = sheet.strip("flowers", 10, (60, 74, 40), rough=220, spec=60, grain=0.10)
    for k in range(8):
        tone = ((164, 60, 56), (188, 160, 72), (172, 162, 160), (132, 84, 140))[k % 4]
        for x, y in zip(rng.integers(k * 128, k * 128 + 126, 230), rng.integers(0, 10, 230)):
            s.box(x, y, 3, 1, np.array(tone) * rng.uniform(0.75, 1.12), height=1)

    s = sheet.strip("vegetables", 10, (92, 72, 54), rough=220, spec=60, grain=0.07)
    for k in range(64):
        tone = ((70, 92, 46), (96, 112, 58), (62, 82, 60), (88, 98, 50))[k // 4 % 4]
        for y in range(1, 9, 3):
            s.spot(k * 16 + 8, y + 0.5, 5.5, 1.4, np.array(tone) * rng.uniform(0.85, 1.2), height=2)

    s = sheet.strip("washing", 10, white, rough=210, grain=0.02)
    for k in range(32):
        tone = np.array((white, (136, 64, 56), (92, 114, 136), (164, 146, 100), (106, 124, 100), (166, 162, 150), (126, 92, 112))[(k * 3) % 7])
        s.box(k * 32, 0, 32, 10, tone * rng.uniform(0.9, 1.05))
        for i in range(3) if k % 4 == 1 else ():
            s.dim(k * 32 + 4 + i * 10, 0, 4, 10, 0.72)
    s.colour *= (1 + 0.08 * np.sin(s.across * 0.9))[None, :, None]

    s = sheet.strip("cars", 18, (120, 120, 120), rough=75, spec=138, metal=20, grain=0.01)
    for k, tone in enumerate(((134, 48, 42), (170, 162, 138), (64, 88, 112), (72, 94, 78), (44, 45, 48), (142, 145, 144), (150, 126, 82), (92, 50, 50))):
        x, tone = k * 128, np.array(tone)
        s.box(x, 0, 128, 18, tone, height=0)
        for y in (0, 17):
            s.dim(x, y, 128, 1, 0.66)
        for a in (0, 126):
            s.box(x + a, 0, 2, 18, (150, 151, 146), 80, metal=120)
        s.dim(x + 6, 4, 32, 1, 0.82)
        s.dim(x + 6, 13, 32, 1, 0.82)
        s.box(x + 40, 2, 12, 14, (40, 50, 58), 42, 138, 0, height=1)
        s.box(x + 98, 2, 9, 14, (36, 44, 50), 42, 138, 0, height=1)
        s.box(x + 52, 1, 46, 1, (36, 44, 50), 42, 138, 0)
        s.box(x + 52, 16, 46, 1, (36, 44, 50), 42, 138, 0)
        s.box(x + 52, 2, 46, 14, np.minimum(tone * 1.12 + 6, 195), height=2)
        for y in (1, 14):
            s.box(x + 2, y, 3, 3, (214, 208, 188), 60, light=90)
            s.box(x + 123, y, 3, 3, (150, 40, 34), 60, light=50)

    s = sheet.strip("road", 16, (84, 83, 80), rough=210, grain=0.045)
    s.weather(0.06, 80, 10)
    s.blots((62, 61, 60), 1.3, 0.6, 50, 6)
    for y in (0, 14):
        s.box(0, y, size, 2, (142, 137, 125), 190, height=2)
        for k in range(32):
            s.dim(k * 32, y, 1, 2, 0.7)
    s.dim(0, 2, size, 1, 0.68)
    s.dim(0, 13, size, 1, 0.80)
    for k in range(16):
        s.box(k * 64 + 12, 7, 34, 1, (160, 157, 146))

    s = sheet.strip("pots", 12, brick * 0.72, grain=0.03)
    s.courses(4, 12, 3, 96, 0.12)
    s.moulding(0, (1.12, 1.02, 0.94, 0.82, 0.55), stone * 0.9)
    s.box(512, 5, 512, 7, (46, 44, 42), height=-1)
    for k in range(16):
        s.box(512 + k * 32 + 7, 5, 18, 7, (150, 94, 66), height=2)
        s.box(512 + k * 32 + 5, 5, 22, 2, (160, 104, 76), height=3)
        s.dim(512 + k * 32 + 19, 5, 6, 7, 0.68)
    s.runs(60, (40, 38, 36), 0, 0.4, 0.5, 6, 0.7)
    return sheet.done()


def gabled(p, x, y, long, deep, eaves, ridge, walls, roof, level, repeat=0.5, chimney=True, overhang=0.02):
    """House with its ridge along x. walls lists the strips from the ground up."""
    x0, x1, y0, y1 = x - long / 2, x + long / 2, y - deep / 2, y + deep / 2
    p.block(x0, y0, x1, y1, -0.12, 0, "path")
    step = eaves / len(walls)
    for i, strip in enumerate(walls):
        p.block(x0, y0, x1, y1, i * step, (i + 1) * step, strip, front_repeat=repeat, side_repeat=0.25)
    for gx, order in ((x0, (y1, y0)), (x1, (y0, y1))):
        p.face([(gx, order[0], eaves), (gx, order[1], eaves), (gx, y, ridge)],
               [p.sheet.uv(walls[-1], 0.0, 0.18), p.sheet.uv(walls[-1], 0.05, 0.18), p.sheet.uv(walls[-1], 0.025, 0.02)])
    o = overhang
    drop = o * (ridge - eaves) / (deep / 2)
    a, b, z = x0 - o, x1 + o, eaves - drop
    repeat_roof = long * 2
    p.quad([(a, y0 - o, z), (b, y0 - o, z), (b, y, ridge), (a, y, ridge)], roof, repeat_roof)
    p.quad([(b, y1 + o, z), (a, y1 + o, z), (a, y, ridge), (b, y, ridge)], roof, repeat_roof)
    p.quad([(b, y0 - o, z), (a, y0 - o, z), (a, y, ridge), (b, y, ridge)], "trim")  # undersides
    p.quad([(a, y1 + o, z), (b, y1 + o, z), (b, y, ridge), (a, y, ridge)], "trim")
    if chimney and level < 2:
        cx = x0 + long * 0.2
        p.block(cx - 0.014, y - 0.012, cx + 0.014, y + 0.02, eaves, ridge + 0.045, "path", top="path", front_repeat=0.05, side_repeat=0.05)


def garden(p, x0, y0, x1, y1, level, hedge=True):
    p.block(x0, y0, x1, y1, -0.12, 0.006, "lawn", top="lawn", top_repeat=2)
    if hedge and level < 2:
        w, h = 0.018, 0.032
        x0, y0, x1, y1 = x0 + 0.004, y0 + 0.004, x1 - 0.004, y1 - 0.004
        for box in ((x0, y0, x0 + w, y1), (x1 - w, y0, x1, y1), (x0 + w, y1 - w, x1 - w, y1)):
            p.block(*box, 0.004, h, "hedge", top="hedge")


def shrub(p, x, y, size, level):
    if level == 0:
        p.cylinder(x, y, 0.004, size, size * 0.42, size * 0.55, 5, "hedge", 0.3)
        p.cylinder(x, y, size, size * 1.5, size * 0.55, size * 0.12, 5, "hedge", 0.3, cap="hedge")
    elif level == 1:
        p.cylinder(x, y, 0.004, size * 1.5, size * 0.6, size * 0.12, 4, "hedge", 0.3)


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/cwp_housing"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    for kind in ("close", "terrace", "garden"):
        name, build = "cwp_houses_%s_01" % kind, kit.model("houses_" + kind)
        if kit.wanted(name):
            kit.publish(out, name, TEXTURE, [build(sheet, i) for i in range(3)], yard=None, world_half=0.8, source="houses.py")


if __name__ == "__main__":
    main()
