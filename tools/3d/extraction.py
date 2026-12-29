"""Mines, oil and gas fields for the countryside.

    blender --background --factory-startup --python tools/3d/extraction.py -- [OUT_DIR] [mesh names]

Original models and textures. One trim sheet, cwp_extraction_01: cladding, brick, steel, pipes and doors are the same
strips as the steelworks', so that a mine and the works it feeds belong together; rock, spoil, ore, water and mining
vehicles are painted here.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy
import numpy as np

import kit
from models.factory_chemical import *

# Ready skins (strip, repeat, offset, rows) from plain parts of the sheet.
RED = ("signal", 0.04, 0.01, (0.08, 0.42))
WHITE_PAINT = ("signal", 0.04, 0.01, (0.58, 0.92))
GREEN = ("lorry", 0.030, 0.940, (0.50, 0.66))
MACHINE = ("lorry", 0.040, 0.260, (0.10, 0.60))
LAMP = ("column", 0.018, 52 / 1024, (0.13, 0.19))
GRAVEL = (0.05, 0.95)
EDGE = -0.016  # after GROUND_LIFT just below the ground decals
SLOTS = 8  # pictures on the strips discs, lorry and doors


# ---------------------------------------------------------------- texture

def borrow(sheet, source, name, tint=1.0, step=1):
    """The strip of another sheet, copied row by row; step 2 takes every second row."""
    top, pixels = source.strips[name]
    s, rows = sheet.strip(name, pixels // step, (0, 0, 0), grain=0), slice(top, top + pixels, step)
    s.colour[:], s.props[:] = source.colour[rows] * tint, source.props[rows]
    s.light[:], s.height[:] = source.light[rows], source.height[rows]
    return s


def paint_ground():
    """cwp_extraction_01, 1024 texels square. s runs along a strip, t down it (0 top, 1 bottom).

    From cwp_factory_02, see there: clad, cladwin (both paler here), roof, concrete, tank, column, pipe, steel, control,
    signal, flare, gallery, stack, machines, louvre, hazard, coal, track, truss, doors.
    New:
      rock     blasted face: dusty crest at t 0, strata, halves of drill holes, rubble at the foot
      bench    crushed floor with faint tyre marks
      dirt     dirt road, ruts along s, grassy edges
      slope    old earth bank, bare at the crest, grass towards the foot
      spoil    colliery waste: dark shale with gullies and burnt red patches
      ore      warm grey-brown broken ore;   sand   pale yellow-grey concentrate and tailings
      water    murky pond;   leaves   foliage, sunlit at t 0
      fence    wire netting between concrete posts, one every 1/32
      tower    slipformed concrete, 8 bays, a slit window in bays 2 and 5
      mast     red lattice as seen from afar, daylight between its bars, 32 fields
      discs    8 round pictures seen from above: 0 winding wheel, 1 thickener, 2 cone roof, 3 fan, 4 leach tank with its
               stirrer, 5 stained tank roof, 6 clear water, 7 dark hole
      lorry    8 cells: 0 grey hopper wagon, 1 oxide red one (body at t 0..0.68, wheels below), 2 yellow mining machine (plain
               panel, cab, radiator), 3 pale service body, 4 cab side, front to the left, 5 cab front, 6 rear doors,
               7 pickup side, front to the left (cab at t 0..0.45, body and wheels below)
    """
    works = paint_steel()
    sheet = Canvas(1024, seed=57)
    BAYS.update(tower=8, fence=32)
    rng, size = sheet.rng, sheet.size
    for name in ("clad", "cladwin", "roof", "concrete", "tank", "column", "pipe", "steel", "control", "signal", "flare", "gallery",
                 "stack", "machines", "louvre", "hazard", "coal", "track", "truss", "doors"):
        borrow(sheet, works, name, np.array((1.16, 1.11, 1.02)) if name in ("clad", "cladwin") else 1.0, 2 if name == "signal" else 1)

    # Faces of rock and heaps are mapped about four times as long as they are tall, so everything on them is drawn wide.
    s = sheet.strip("rock", 48, (128, 112, 92), rough=215, spec=95, grain=0.03)
    for y in range(0, 48, 5):  # strata
        s.dim(0, y, size, 5, rng.uniform(0.88, 1.10))
        s.dim(0, y, size, 1, 0.86)
    s.weather(0.10, 90, 16)
    s.blots((162, 138, 108), 0.7, 0.5, 160, 10)
    s.blots((106, 95, 85), 0.8, 0.5, 110, 14)
    for _ in range(70):  # drill holes, cracks, ledges
        x, y = rng.integers(size), rng.integers(3, 16)
        s.dim(x, y, 5, 14, 1.08)
        s.dim(x + 5, y, rng.integers(3, 8), rng.integers(10, 26), rng.uniform(0.72, 0.92))
        s.dim(rng.integers(size), rng.integers(6, 34), rng.integers(30, 110), 1.6, 0.74)
    s.dim(0, 0, size, 3, 1.24)
    rubble = np.clip((s.down / 48 - 0.74) * 5 + 0.4 * s.noise(50, 6), 0, 1)
    s.put(rubble * 0.8, (130, 115, 95))
    s.colour *= 1 + (rubble * 0.20 * s.noise(14, 4))[..., None]
    s.height += s.noise(24, 6)

    s = sheet.strip("bench", 28, (148, 135, 114), rough=220, spec=90, grain=0.04)
    s.weather(0.06, 24, 5)
    s.weather(0.07, 160, 14)
    s.blots((118, 104, 86), 1.0, 0.5, 70, 5)
    s.height[:] = s.noise(10, 4) * 0.4

    s = sheet.strip("dirt", 30, (124, 112, 94), rough=220, spec=90, grain=0.05)
    s.weather(0.08, 40, 16)
    for y in (8, 21):
        rut = np.exp(-((s.down - y - 1.2 * s.noise(200, 200)[:1]) / 2.6) ** 2)
        s.put(rut * np.clip(0.42 + 0.22 * s.noise(50, 8), 0, 1), (90, 79, 66), height=-1.5)
    s.put(np.exp(-((s.down - 14.5) / 2.6) ** 2) * np.clip(s.noise(26, 6) * 0.8, 0, 1) * 0.55, (98, 100, 66))
    s.put(np.clip(np.abs(s.down / 30 - 0.5) * 9 - 3.2 + 0.9 * s.noise(22, 8), 0, 1) * 0.85, (90, 90, 58))
    s.blots((104, 92, 76), 1.3, 0.6, 30, 8, rough=120)

    s = sheet.strip("spoil", 24, (70, 66, 62), rough=205, spec=95, grain=0.04)
    s.weather(0.14, 20, 6)
    s.weather(0.10, 120, 40)
    s.blots((112, 80, 64), 1.1, 0.45, 150, 20)
    s.runs(60, (52, 49, 48), 0, 0.5, 0.45, 12, 0.9)
    s.runs(50, (102, 95, 87), 0, 0.5, 0.35, 10, 0.9)
    s.height[:] = s.noise(18, 5)

    s = sheet.strip("slope", 20, (112, 102, 80), rough=215, spec=90, grain=0.05)
    s.weather(0.10, 40, 8)
    s.runs(50, (90, 80, 64), 0, 0.6, 0.4, 10, 0.8)
    s.put(np.clip(s.noise(60, 9) + 0.5 * s.noise(14, 4) + s.down / 20 * 1.2 - 0.5, 0, 1) * 0.75, (86, 94, 54))
    s.height[:] = s.noise(16, 4)

    s = sheet.strip("ore", 16, (124, 109, 90), rough=210, grain=0.05)
    s.weather(0.17, 14, 4)
    s.weather(0.08, 100, 30)
    s.blots((154, 137, 114), 1.0, 0.5, 24, 5)
    s.blots((86, 76, 66), 1.1, 0.5, 24, 5)
    s.height[:] = s.noise(14, 4)
    s = sheet.strip("sand", 16, (182, 171, 133), rough=215, grain=0.04)
    s.weather(0.07, 24, 6)
    s.runs(60, (150, 138, 104), 0, 0.5, 0.35, 10, 0.9)
    s.height[:] = s.noise(20, 5) * 0.6

    s = sheet.strip("water", 16, (66, 84, 84), rough=38, spec=135, grain=0.02)
    s.weather(0.10, 90, 12)
    s.put(np.clip(s.noise(70, 10) - 0.7, 0, 1) * 0.45, (112, 124, 116))

    s = sheet.strip("leaves", 14, (70, 88, 44), rough=205, spec=85, grain=0.08)
    s.foliage(12, 5, 0.66)

    s = sheet.strip("fence", 10, (72, 76, 64), rough=190)
    for k in range(256):
        s.line(k * 4, 1, k * 4 + 4, 9, 0.7, (118, 122, 110), height=1)
    for k in range(32):
        s.box(k * 32, 0, 4, 10, (158, 154, 140), height=3)
    s.box(0, 0, size, 1, (138, 140, 128), height=2)

    s = sheet.strip("tower", 40, (156, 151, 138), rough=190, grain=0.02)
    for y in range(0, 40, 6):
        s.dim(0, y, size, 1, 0.92)
    s.weather(0.05, 40, 40)
    for k in range(8):
        x = k * 128
        s.box(x, 0, 14, 40, (168, 163, 149), height=3)
        s.dim(x + 14, 0, 4, 40, 0.72)
        if k in (2, 5):
            s.casement(x + 52, 8, 40, 24, (104, 110, 108), 2, (0.5,), s.ROOMS[k % 3], sill=(170, 165, 150))
    s.runs(80, s.SOOT, 0, 0.4, 0.24, 6, 0.9)
    s.runs(20, s.RUST, 0, 0.4, 0.35, 3, 0.7)

    s = sheet.strip("mast", 14, (128, 126, 108), rough=180)
    s.weather(0.10, 60, 10)
    for k in range(32):
        a, b = (2, 12) if k % 2 else (12, 2)
        s.line(k * 32, a, k * 32 + 32, b, 2.4, (140, 60, 48), rough=140, height=2)
        s.box(k * 32, 0, 5, 14, (146, 62, 50), height=2)
    for y in (0, 11):
        s.box(0, y, size, 3, (150, 64, 52), 140, height=3)

    paint_discs(sheet)
    paint_lorries(sheet)
    return sheet.done()


def paint_discs(sheet):
    s = sheet.strip("discs", 40, (120, 118, 108), rough=180, grain=0.02)
    for k in range(SLOTS):
        dx, dy = s.away(k * 128 + 64, 20)
        r, a = np.hypot(dx / 60, dy / 18.5), np.arctan2(dy / 18.5, dx / 60)
        here = np.abs(dx) < 64

        def lay(share, colour, **more):
            s.put(np.clip(share, 0, 1) * here, colour, **more)

        def ring(r0, r1, colour, **more):
            lay(((r >= r0) & (r <= r1)) * 1.0, colour, **more)

        if k == 0:
            ring(0, 2, (112, 120, 122))
            lay((np.abs(np.sin(4 * a)) * r < 0.13) * 1.0, (92, 52, 42), height=2)
            ring(0.80, 2, (112, 58, 46), height=2)
            ring(0.93, 2, (62, 58, 56), height=1)
            ring(0, 0.17, (58, 56, 55), height=3)
        elif k == 1:
            ring(0, 2, (142, 136, 112), rough=60, spec=130)
            lay(np.clip(1 - r, 0, 1) * 0.6, (104, 102, 88))
            lay(np.clip(np.sin(r * 16 + a * 2) - 0.4, 0, 1) * 0.35, (172, 166, 140))
            ring(0.90, 2, (92, 98, 96), rough=60)
            ring(0.95, 2, (160, 156, 142), rough=180)
        elif k in (2, 5):
            ring(0, 2, (164, 161, 149) if k == 2 else (138, 134, 122))
            lay((np.abs(np.sin(8 * a)) * r < 0.05) * 0.4, (92, 90, 84))
            if k == 5:
                lay(np.clip(s.noise(20, 6), 0, 1) * 0.6, (98, 72, 54))
            ring(0.93, 2, (112, 112, 104), height=2)
            ring(0, 0.12, (86, 88, 86), height=3)
        elif k == 3:
            ring(0, 2, (112, 116, 112))
            ring(0, 0.84, (32, 33, 34), height=-2)
            lay((np.sin(5 * a + 3 * r) > 0.45) * (r < 0.80) * 1.0, (118, 122, 118))
            ring(0, 0.2, (142, 144, 138), height=2)
        elif k == 4:
            ring(0, 2, (112, 116, 98), rough=70, spec=125)
            lay(np.clip(np.sin(r * 9 - a * 2), 0, 1) * 0.5, (146, 146, 124))
            ring(0.90, 2, (148, 146, 134), height=2)
            lay((np.abs(dy) < 3.2) * (r < 1.0), (168, 142, 72), height=3)
            lay((np.abs(dy) > 2.2) * (np.abs(dy) < 3.2) * (r < 1.0), (74, 68, 52))
            ring(0, 0.20, (82, 96, 102), height=4)
        elif k == 6:
            ring(0, 2, (70, 96, 100), rough=36, spec=136)
            lay(np.clip(s.noise(30, 10), 0, 1) * 0.3, (112, 134, 134))
            ring(0.92, 2, (150, 147, 134))
        else:
            ring(0, 2, (44, 41, 38), rough=200)
            ring(0.86, 2, (120, 108, 90))


def paint_lorries(sheet):
    s = sheet.strip("lorry", 26, (150, 146, 134), rough=115, spec=120, grain=0.015)
    body = 26 * 0.68

    def rolling(x, places, r=9):
        """Underframe with wheels."""
        s.box(x, body, 128, 26 - body, (36, 35, 34), 200)
        s.box(x, body, 128, 2, (74, 72, 70), metal=40, height=1)
        for c in places:
            s.spot(x + c, 21.5, r, 4.4, (62, 60, 58), rough=180, height=2)
            s.spot(x + c, 21.5, r * 0.5, 2.2, (128, 122, 112), height=3)

    for k, tone in ((0, (104, 108, 106)), (1, (132, 76, 56))):
        x = k * 128
        s.box(x, 0, 128, body, tone, height=0)
        for i in range(9):
            s.box(x + i * 15.5, 0, 4, body, np.array(tone) * 1.18, height=3)
            s.dim(x + i * 15.5 + 4, 0, 2, body, 0.62)
        s.box(x, 0, 128, 2, np.array(tone) * 1.25, height=3)
        s.dim(x, body - 3, 128, 3, 0.7)
        rolling(x, (16, 38, 90, 112))
    yellow = np.array((190, 144, 50))
    s.box(256, 0, 128, 26, yellow)
    for i in range(5):
        s.dim(256 + 2 + i * 12, 2, 1, 22, 0.72)
    s.box(256 + 64, 2, 32, 11, (52, 66, 74), 45, 138, light=70, height=-1)
    s.box(256 + 79, 2, 2, 11, yellow * 0.8, light=0)
    s.box(256 + 98, 3, 28, 15, (48, 47, 45), height=-1)
    for y in range(4, 18, 3):
        s.box(256 + 98, y, 28, 1, (112, 108, 96), height=1)
    for a in (99, 119):
        s.box(256 + a, 20, 6, 3, (228, 220, 196), 60, 135, light=130, height=2)
    s.box(384, 0, 128, 26, (170, 168, 156))
    for i in range(4):
        s.dim(384 + i * 32, 0, 2, 26, 0.72)
    s.box(384, 11, 128, 3, (92, 112, 118))
    s.box(384, 22, 128, 4, (48, 48, 47), 190)
    for k, tone in ((4, (72, 98, 104)), (5, (72, 98, 104))):
        x = k * 128
        s.box(x, 0, 128, 26, tone, 85, 130)
        s.dim(x, 0, 128, 1, 1.25)
        if k == 4:
            s.box(x + 14, 4, 46, 8, (54, 68, 76), 42, 138, height=-1)
            for a in (10, 62):
                s.dim(x + a, 3, 2, 18, 0.55)
            s.spot(x + 40, 26, 25, 8, (26, 26, 26), rough=210)
            s.spot(x + 40, 26, 11, 4, (128, 128, 122))
        else:
            s.box(x + 8, 3, 112, 9, (54, 68, 76), 42, 138, height=-1)
            s.box(x + 34, 14, 60, 6, (46, 46, 44))
            for a in (8, 100):
                s.box(x + a, 15, 20, 4, (224, 218, 196), 60, 135, light=120, height=1)
            s.box(x, 22, 128, 4, (112, 112, 108), metal=40, height=2)
    for a in (768, 832):
        s.box(a + 2, 1, 60, 23, (152, 148, 136), height=1)
        s.box(a + 12, 1, 2, 23, (92, 94, 92), metal=80, height=2)
        s.box(a + 4, 21, 12, 2, (140, 48, 40), light=90)
    paint = np.array((92, 116, 86))
    s.box(896, 0, 128, 26, paint, 90, 130)
    s.box(896 + 8, 2, 52, 8, (54, 68, 76), 42, 138, height=-1)
    s.box(896 + 64, 2, 52, 8, (54, 68, 76), 42, 138, height=-1)
    s.dim(896, 12, 128, 1, 1.3)
    s.dim(896, 22, 128, 4, 0.55)
    for c in (24, 100):
        s.spot(896 + c, 22, 13, 5.5, (28, 28, 28), rough=210, height=1)
        s.spot(896 + c, 22, 6, 2.6, (132, 130, 124), height=2)
    s.runs(80, (96, 82, 64), 0.2, 0.6, 0.35, 4, 0.5)
    s.foot(0.25, 0.82)


# ---------------------------------------------------------------- faces and solids

def shaped(p, points, skin, axes):
    """Flat face of any outline; axes(point) gives its place 0..1 across and up the skin."""
    strip, repeat, offset, rows = (*skin, (0.0, 1.0))[:4]
    spots = [axes(q) for q in points]
    p.face(points, [p.sheet.uv(strip, offset + repeat * a, rows[1] - (rows[1] - rows[0]) * b) for a, b in spots])


def prism(p, at, outline, half, skin, rim=None, u=0.0, open_=()):
    """Plate cut to an outline of (v, w) points, anticlockwise seen from +u, half thick to either side of u, in a frame of
    stand(). open_: edges without a face. 2 * (n - 2) + 2 * n triangles."""
    skin = (skin, 0.1, 0.0) if isinstance(skin, str) else skin
    (v0, w0), (v1, w1) = (tuple(f(q[i] for q in outline) for i in (0, 1)) for f in (min, max))
    for s in (1, -1):
        ring = outline[::s]
        strip, repeat, offset, rows = (*skin, (0.0, 1.0))[:4]
        p.face([at(u + half * s, v, w) for v, w in ring],
               [p.sheet.uv(strip, offset + repeat * (v - v0) / (v1 - v0), rows[1] - (rows[1] - rows[0]) * (w - w0) / (w1 - w0)) for v, w in ring])
    for i, a in enumerate(outline):
        b = outline[(i + 1) % len(outline)]
        if i not in open_:
            skinned(p, [at(u + half, *a), at(u - half, *a), at(u - half, *b), at(u + half, *b)], rim or skin)


def disc(p, x, y, z, r, k, sides=12, turn=0.0):
    """Level round picture k of the strip discs."""
    ring = [turn + 2 * math.pi * i / sides for i in range(sides)]
    p.face([(x + r * math.cos(a), y + r * math.sin(a), z) for a in ring],
           [p.sheet.uv("discs", (k + 0.5) / SLOTS + 0.0575 * math.cos(a), 0.5 - 0.45 * math.sin(a)) for a in ring])


def lattice(p, low, high, fields=6, sides=(0, 1, 2, 3), strip="truss"):
    """Four walls of lattice girder standing on end between two rings of points, painted. 2 triangles a wall."""
    for i in sides:
        j = (i + 1) % len(low)
        p.quad([low[j], high[j], high[i], low[i]], strip, fields / 32, i * 3 / 32)


def square(at, half, z, v=0.0, deep=None):
    deep = half if deep is None else deep
    return [at(-half, v - deep, z), at(half, v - deep, z), at(half, v + deep, z), at(-half, v + deep, z)]


def trestle(p, low, high, panels, w=0.012, strip="steel", cross=False):
    """Tower of four legs with belts and diagonals. 24 + 48 * panels triangles, 72 * panels with crossed diagonals."""
    low, high = [np.array(q, float) for q in low], [np.array(q, float) for q in high]
    for a, b in zip(low, high):
        rod(p, a, b, w, strip)
    for n in range(panels):
        c, d = ([a + (b - a) * f for a, b in zip(low, high)] for f in (n / panels, (n + 1) / panels))
        for i in range(4):
            j = (i + 1) % 4
            rod(p, d[i], d[j], w * 0.75, strip)
            a, b = (c[i], d[j]) if (n + i) % 2 else (d[i], c[j])
            rod(p, a, b, w * 0.6, strip)
            if cross:
                a, b = (d[i], c[j]) if (n + i) % 2 else (c[i], d[j])
                rod(p, a, b, w * 0.6, strip)


def terrace(p, rings, skins, closed=True):
    """Ground in steps. rings: rows of as many points each, anticlockwise from above, from the outer foot inwards; skins:
    (strip, repeat of one piece, rows) for the band between two rings, the outer ring at the lower end of the strip."""
    n = len(rings[0])
    for i, (a, b, (strip, repeat, rows)) in enumerate(zip(rings, rings[1:], skins)):
        for k in range(n if closed else n - 1):
            j = (k + 1) % n
            p.quad([a[k], a[j], b[j], b[k]], strip, repeat, k * repeat + i * 0.37, rows)


def oval(x, y, rx, ry, z, n, rough=0.0, seed=0, turn=0.0):
    """Ring of points, roughened a little."""
    rng = np.random.default_rng(seed)
    out = []
    for k in range(n):
        a, f = turn + 2 * math.pi * k / n, 1 + rng.uniform(-rough, rough)
        out.append((x + rx * f * math.cos(a), y + ry * f * math.sin(a), z))
    return out


def tip(p, x, y, rx, ry, high, strip="spoil", seed=1, sides=(13, 9, 6)):
    """Large conical waste tip with gullies. 7 * sides triangles, 5 and 3 at levels 1 and 2."""
    L, n, rng = p.level, sides[p.level], np.random.default_rng(seed)
    steps = ((1.0, -0.06), (0.72, 0.30), (0.40, 0.68), (0.12, 0.96))
    steps = steps if L == 0 else (steps[0], (0.55, 0.50), steps[3]) if L == 1 else (steps[0], (0.20, 0.88))
    rings = []
    for i, (f, h) in enumerate(steps):
        ring = oval(x, y, rx * f, ry * f, high * h if i else h, n, 0.07, seed + i)
        rings.append([(a, b, z * (1 + rng.uniform(-0.05, 0.05) * (i > 0))) for a, b, z in ring])
    terrace(p, rings, [(strip, 0.10, (0.05, 0.95))] * (len(rings) - 1))
    for k in range(n):
        p.face([rings[-1][k], rings[-1][(k + 1) % n], (x, y, high)], [p.sheet.uv(strip, 0.02 * k + u, t) for u, t in ((0, 0.6), (0.03, 0.6), (0.015, 0.1))])


def pond(p, x, y, rx, ry, high, strip="slope", beach=None, water="water", seed=5, sides=(12, 8, 6), level=0.5):
    """Lagoon behind an earth dam; beach: strip of the silt that rises out of the water. 7 or 9 * sides triangles, less further away."""
    L, n = p.level, sides[p.level]
    crest = [(0.88, high), (0.82, high)] if L == 0 else [(0.85, high)]
    steps = [(1.0, -0.06), *crest, (0.74, high * (level + 0.12 if beach else level))]
    skins = [(strip, 0.09, (0.1, 0.9))] + [("bench", 0.10, GRAVEL)] * (L == 0) + [(strip, 0.09, (0.9, 0.2))]
    if beach:
        steps.append((0.44, high * level))
        skins.append((beach, 0.07, (0.1, 0.9)))
    rings = [oval(x, y, rx * f, ry * f, z, n, 0.05, seed) for f, z in steps]
    terrace(p, rings, skins)
    top = rings[-1]
    p.face(top, [p.sheet.uv(water, (q[0] - x) * 0.4 + 0.5, 0.5 + 0.42 * (q[1] - y) / ry / steps[-1][0]) for q in top])


# ---------------------------------------------------------------- buildings

def plinth(p, o, z=0.022):
    """Concrete foot along a ring of corners; returns the height where the wall begins. Level 2 has none."""
    if p.level == 2:
        return DEEP
    for i, a in enumerate(o):
        upright(p, a, o[(i + 1) % len(o)], DEEP, z, "concrete")
    return z


def corner_ring(x0, y0, x1, y1, axis=0):
    """Corners anticlockwise; the ridge of a barn() on them runs along x (axis 0) or y (axis 1)."""
    o = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return o[axis:] + o[:axis]


def barn(p, o, eave, ridge, walls="clad", ends=None, roof="roof", z0=None, storeys=1, skip=""):
    """Pitched hall on a ring of four corners, eaves along the first and third side. z0: where it stands on another part.
    skip: walls left out, numbers of the sides. 14 triangles, 8 more for the plinth."""
    foot, ends = plinth(p, o) if z0 is None else z0, ends or walls
    for i in range(4):
        if str(i) not in skip:
            p.side(o[i], o[(i + 1) % 4], foot, eave, walls if i % 2 == 0 else ends, storeys if p.level < 2 else 1)
    a, b = along(o[3], o[0], 0.5), along(o[1], o[2], 0.5)
    rep = p.fit(roof, math.dist(a, b), 0.2)
    p.quad([(*o[0], eave), (*o[1], eave), (*b, ridge), (*a, ridge)], roof, rep, o[0][0])
    p.quad([(*o[2], eave), (*o[3], eave), (*a, ridge), (*b, ridge)], roof, rep, o[0][1])
    for c, d, top, side in ((o[1], o[2], b, "1"), (o[3], o[0], a, "3")):
        if side not in skip:
            wide = p.fit(ends, math.dist(c, d), eave - foot)
            p.face([(*c, eave), (*d, eave), (*top, ridge)], [p.sheet.uv(ends, *q) for q in ((0, 0.5), (wide, 0.5), (wide / 2, 0.12))])


def block(p, x0, y0, x1, y1, z0, z1, walls, storeys=1, ends=None, edge=0.018, roof="roof", under=False):
    """Flat-roofed block; z0 None stands on the ground. 10 triangles, 26 more for the parapet at level 0."""
    o = corner_ring(x0, y0, x1, y1)
    foot, ends = plinth(p, o) if z0 is None else z0, ends or walls
    for i in range(4):
        p.side(o[i], o[(i + 1) % 4], foot, z1, walls if i % 2 == 0 else ends, storeys if p.level < 2 else 1)
    if p.level == 0 and edge:
        d = 0.007
        parapet(p, x0 - d, y0 - d, x1 + d, y1 + d, z1 - 0.002, edge, 0.012, "concrete", roof)
    else:
        p.quad([(*q, z1) for q in o], roof, p.fit(roof, x1 - x0, 0.2), x0)
    if under:
        p.quad([(*q, foot) for q in o[::-1]], "steel", 0.3)


def door(p, a, b, high, k, z=0.0, out=0.005):
    """Picture k of the strip doors on a wall a-b, a on the left."""
    if p.level < 2:
        upright(p, *beside(a, b, out), z, high, cell("doors", k, 8))


def flue(p, x, y, top, r0, r1, strip="stack", sides=(9, 6, 4)):
    """Chimney with a crown, cheaper than chimney(). About 150, 30 and 10 triangles."""
    L, n = p.level, sides[p.level]
    if L == 2:
        return lathe(p, x, y, [(r0, DEEP), (r1, top)], n, strip, 0.25, rows=(0.47, 0.57) if strip == "stack" else (0.0, 1.0), cap="coal")
    for i in range(2 - L):  # rows without a painted hoop, which would grow too broad
        f, g = i / (2 - L), (i + 1) / (2 - L)
        lathe(p, x, y, [(r0 + (r1 - r0) * f, DEEP + (top - DEEP) * f), (r0 + (r1 - r0) * g, DEEP + (top - DEEP) * g)], n, strip, 0.25, 0.05 + 0.02 * i,
              (0.47, 0.57) if strip == "stack" else (0.0, 1.0))
    if L == 0:
        lathe(p, x, y, [(r1, top - 0.055), (r1 + 0.009, top - 0.045), (r1 + 0.009, top), (r1 - 0.009, top), (r1 - 0.009, top - 0.02)], n, "concrete", 0.4, cap="coal")
        for f in (0.32, 0.55, 0.78):  # iron hoops
            q = r0 + (r1 - r0) * (top * f - DEEP) / (top - DEEP) + 0.002
            lathe(p, x, y, [(q, top * f - 0.008), (q, top * f + 0.008)], n, "steel", 0.3)
    else:
        lathe(p, x, y, [(r1 + 0.007, top - 0.05), (r1 + 0.007, top)], n, "concrete", 0.4, cap="coal")


def belt(p, a, b, wide=0.045, high=0.045, legs=(0.35, 0.7), ground=0.0):
    """Conveyor gallery; a plain bar at level 2."""
    if p.level < 2:
        return conveyor(p, a, b, wide, high, legs, ground)
    beam(p, a, b, wide, high, ("gallery", 0.5, 0), "roof")


def mast(p, x, y, high=0.24, turn=0.0):
    """Lamp mast with two lit heads. 26 triangles, 10 at level 1."""
    if p.level == 2:
        return
    at = stand(x, y, turn)
    if p.level == 0:
        rod(p, (x, y, -0.03), (x, y, high), 0.009, "concrete")
        crate(p, -0.026, -0.006, 0.026, 0.006, high - 0.003, high + 0.007, LAMP, "steel", at=at, under=LAMP)
        rod(p, (x, y, high * 0.96), at(0, 0.0, high + 0.012), 0.012)


def tree(p, x, y, size=0.06, z=0.0, pointed=False):
    """Uneven crown on a trunk, or a fir. About 30, 9 and 0 triangles."""
    L, turn = p.level, (x * 7.3 + y * 13.1) % 6
    if L == 2:
        return
    size *= 0.88 + 0.12 * math.sin(x * 40 + y * 17)
    if pointed:
        crown = [(0.62, 0.35), (0.34, 1.25), (0, 2.6)]
    else:
        crown = [(0.55, 0.42), (0.95, 0.95), (0.62, 1.65), (0, 1.95)]
    if L:
        # without its trunk the crown starts in the ground
        crown = [(0.62, -0.02 / size), crown[-1]] if pointed else [(0.50, -0.02 / size), (0.85, 1.1), (0, 1.9)]
    lathe(p, x, y, [(r * size, z + h * size) for r, h in crown], 5 - L, "leaves", 0.10, (x + y) % 1, turn=turn)
    if L == 0:
        rod(p, (x, y, z - 0.03), (x, y, z + size * 0.6), 0.014, "stack")


def wire(p, points, high=0.036, step=0.38):
    """Wire fence, seen from both sides, with a corner on the ground at least every step. 4 triangles a length. fence() is
    thicker, and from above one looks into the gap between its sides."""
    if p.level == 2:
        return
    for a, b in zip(points, points[1:]):
        n = max(1, math.ceil(math.dist(a, b) / step))
        for k in range(n):
            c, d = along(a, b, k / n), along(a, b, (k + 1) / n)
            skin = ("fence", math.dist(c, d) * 1.1, 0.2 * k)
            upright(p, *beside(c, d, 0.0008), -0.03, high, skin)
            upright(p, *beside(d, c, 0.0008), -0.03, high, skin)


def cut(points, step=0.25):
    """The same way with a corner at least every step, so that long low pieces follow the terrain."""
    out = [np.array(points[0], float)]
    for b in points[1:]:
        a, b = out[-1], np.array(b, float)
        n = max(1, math.ceil(np.linalg.norm(b - a) / step - 1e-6))
        out += [a + (b - a) * k / n for k in range(1, n + 1)]
    return out


def road(p, points, wide=0.11, z=0.004, strip="dirt"):
    """Track along points on the ground, mitred at the bends. It is highest in the middle; its edges and ends sink into the
    ground decal, which hides them. It is cut here, as its sides are too steep for kit.split_ground."""
    if p.level == 2:
        return
    q = cut(points)
    first, last = (a + (b - a) * 0.06 / np.linalg.norm(b - a) for a, b in (q[:2], q[:-3:-1]))
    q = [q[0], first, *q[1:-1], last, q[-1]]
    ways = [(b - a) / np.linalg.norm(b - a) for a, b in zip(q, q[1:])]
    rows, run = [], 0.0
    for i, c in enumerate(q):
        d = ways[max(i - 1, 0)] + ways[min(i, len(ways) - 1)]
        d /= np.linalg.norm(d)
        n = np.array((-d[1], d[0])) * wide / 2 / (d @ ways[min(i, len(ways) - 1)])
        rows.append([(*(c - n), EDGE), (*c, z if 0 < i < len(q) - 1 else EDGE), (*(c + n), EDGE)])
    for a, b, c, d in zip(rows, rows[1:], q, q[1:]):
        long = np.linalg.norm(d - c) * 30 / 1024 / wide
        for k in (0, 1):
            p.quad([a[k], b[k], b[k + 1], a[k + 1]], strip, long, run, ((0.5, 1.0), (0.0, 0.5))[k])
        run += long


# ---------------------------------------------------------------- mining gear and vehicles

def wheel(p, at, u, v, w, r, wide=0.011):
    """Winding wheel standing in the plane of v and w. 108, 32 and 8 triangles."""
    L, n = p.level, (12, 8, 6)[p.level]
    ring = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)]

    def spot(k, f, s):
        c, d = ring[k % n]
        return at(u + s * wide / 2, v + r * f * c, w + r * f * d)

    if L:
        for s in (1, -1):
            order = range(n)[::s]
            p.face([spot(k, 1, s) for k in order], [p.sheet.uv("discs", 0.5 / SLOTS + 0.0575 * ring[k][0], 0.5 - 0.45 * ring[k][1]) for k in order])
        for k in range(n if L == 1 else 0):
            skinned(p, [spot(k, 1, 1), spot(k, 1, -1), spot(k + 1, 1, -1), spot(k + 1, 1, 1)], POST)
        return
    for k in range(n):
        skinned(p, [spot(k, 1, 1), spot(k, 1, -1), spot(k + 1, 1, -1), spot(k + 1, 1, 1)], POST)
        skinned(p, [spot(k + 1, 0.80, 1), spot(k + 1, 0.80, -1), spot(k, 0.80, -1), spot(k, 0.80, 1)], RED)
        skinned(p, [spot(k, 1, 1), spot(k + 1, 1, 1), spot(k + 1, 0.80, 1), spot(k, 0.80, 1)], RED)
        skinned(p, [spot(k + 1, 1, -1), spot(k, 1, -1), spot(k, 0.80, -1), spot(k + 1, 0.80, -1)], RED)
    for k in range(3):  # spokes, right across
        (c, d), t = ring[2 * k + 1], 0.09
        for s in (1, -1):
            a = [at(u + s * (0.0012 + 0.0008 * k), v + r * (0.82 * e * c - f * t * d), w + r * (0.82 * e * d + f * t * c)) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            skinned(p, a[::s], RED)


def headframe(p, x, y, turn, top, foot=0.085, head=0.055, r=0.085, rake=0.30, rope=None, panels=3):
    """Steel headgear, its raking legs towards -y before the turn. rope: (distance, height) where the ropes enter the winding
    house. top: height of the platform. About 440, 90 and 30 triangles with ropes and 3 panels."""
    at, L = stand(x, y, turn), p.level
    low, high = square(at, foot, -0.05), square(at, head, top)
    out = [at(s * foot * 1.25, -rake, -0.05) for s in (-1, 1)]
    knee = [at(s * head, -head, top) for s in (-1, 1)]
    if L == 0:
        trestle(p, low, high, panels, 0.018)
        for a, b in zip(out, knee):
            duct(p, (a, b), 0.013, 4, "steel", 0.1)
        for f in (0.30, 0.62):
            a, b = (tuple(np.array(c) + (np.array(d) - c) * f) for c, d in zip(out, knee))
            rod(p, a, b, 0.012, "steel")
            rod(p, a if f < 0.5 else b, tuple(np.array(out[f < 0.5]) + (np.array(knee[f < 0.5]) - out[f < 0.5]) * (0.62 if f < 0.5 else 0.97)), 0.009, "steel")
    elif L == 1:
        trestle(p, low, high, 1, 0.026)
        for a, b in zip(out, knee):
            rod(p, a, b, 0.026, "steel")
    else:
        lattice(p, low, high, 5)
        back = [at(s * foot * 1.25, -rake + 0.012, -0.05) for s in (-1, 1)]
        p.quad([out[1], knee[1], knee[0], out[0]], "truss", 5 / 32, 0.1)
        p.quad([back[0], at(-head, -head + 0.012, top), at(head, -head + 0.012, top), back[1]], "truss", 5 / 32, 0.1)
    h, c = head + 0.028, top + r * 1.05
    crate(p, -h, -h - r * 0.35, h, h + r * 0.35, top - 0.012, top, "steel", "steel", at=at, under="steel" if L == 0 else None)
    if L == 0:  # bearings and handrail
        for u in (-h + 0.008, 0, h - 0.008):
            prism(p, at, [(-0.030, top), (0.030, top), (0.008, c + 0.008), (-0.008, c + 0.008)], 0.004, POST, u=u, open_=(0,))
        for v in (-h - r * 0.33, h + r * 0.33):
            line(p, at(-h, v, top + 0.034), at(h, v, top + 0.034), 0.007)
            for u in (-h, h):
                line(p, at(u, v, top), at(u, v, top + 0.034), 0.007)
    for u in (-h * 0.5, h * 0.5):
        wheel(p, at, u, 0, c, r)
        if rope and L == 0:
            rod(p, at(u, -r * 0.35, c + r * 0.92), at(u * 0.6, -rope[0], rope[1]), 0.0065, "coal")


def hopper(p, x, y, turn=0.0, k=0, load="coal", long=0.21):
    """Bogie wagon along y with its load. 22, 14 and 10 triangles."""
    at, L, v, h, z = stand(x, y, turn, 0.006), p.level, long / 2, 0.037, 0.080
    side, end = ("lorry", 0.98 / 8, (k + 0.01) / 8), ("lorry", 0.035, (k + 0.02) / 8)
    foot, rows = (0.026, (0.0, 0.68)) if L == 0 else (0.0, (0.0, 1.0))
    crate(p, -h, -v, h, v, foot, z, (*side, rows), at=at, f=(*end, rows), b=(*end, rows))
    if L == 0:
        crate(p, -0.027, -v + 0.004, 0.027, v - 0.004, 0.0, 0.028, (*side, (0.68, 1.0)), at=at)
    if L == 2:
        return skinned(p, [at(-h, -v, z), at(h, -v, z), at(h, v, z), at(-h, v, z)], load)
    m, w = z + 0.016, v * 0.72
    for s in (1, -1):
        p.quad([at(h * s, -v * s, z - 0.003), at(h * s, v * s, z - 0.003), at(0, w * s, m), at(0, -w * s, m)], load, 0.10, 0.2 * s)
        p.face([at(-h * s, -v * s, z - 0.003), at(h * s, -v * s, z - 0.003), at(0, -w * s, m)], [p.sheet.uv(load, *q) for q in ((0, 0.9), (0.04, 0.9), (0.02, 0.1))])


def pickup(p, x, y, turn=0.0, z=0.0, k=7):
    """Pickup or estate car, nose to -y before the turn. 20 triangles, 10 at level 1."""
    if p.level == 2:
        return
    at, h, v = stand(x, y, turn, z), 0.021, 0.052
    left, right = ("lorry", 0.97 / 8, (k + 0.015) / 8, (0.46, 1.0)), ("lorry", -0.97 / 8, (k + 0.985) / 8, (0.46, 1.0))
    tone = ("lorry", 0.01, (k + 0.45) / 8, (0.50, 0.66))
    crate(p, -h, -v, h, v, 0.002, 0.026, tone, tone, at=at, r=right, l=left)
    if p.level == 0:
        glass = ("lorry", 0.045, (k + 0.09) / 8, (0.05, 0.42))
        frustum(p, at, (0.0195, -0.022, 0.018, 0.026), (0.016, -0.012, 0.014, 0.044), glass, tone)


def frustum(p, at, low, high, side, top):
    """Block that tapers; low and high are (half width, v0, v1, z). 10 triangles."""
    a, b = ([at(u, v, z) for u, v in ((-w, v0), (w, v0), (w, v1), (-w, v1))] for w, v0, v1, z in (low, high))
    for i in range(4):
        j = (i + 1) % 4
        skinned(p, [a[i], a[j], b[j], b[i]], side)
    if top:
        skinned(p, b, top)


def haul_truck(p, x, y, turn=0.0, z=0.0, load="ore"):
    """Quarry truck, nose to -y before the turn, its canopy over the cab. 100, 28 and 10 triangles."""
    at, L = stand(x, y, turn, z), p.level
    front = ("lorry", 0.029, 2 / 8 + 0.095, (0.02, 0.98))
    if L == 2:
        return crate(p, -0.046, -0.080, 0.046, 0.085, -0.02, 0.080, MACHINE, load or MACHINE, at=at)
    tray = [(-0.034, 0.040), (0.062, 0.034), (0.094, 0.062), (0.088, 0.088), (-0.036, 0.090)]
    if L:
        crate(p, -0.040, -0.082, 0.040, 0.066, 0.0, 0.046, dark(p), MACHINE, at=at, f=front)
        crate(p, -0.034, -0.076, 0.034, -0.030, 0.046, 0.082, MACHINE, MACHINE, "b", at=at)
        return crate(p, -0.047, -0.034, 0.047, 0.088, 0.040, 0.090, MACHINE, load or "steel", at=at)
    wheels(p, at, 0.045, (-0.052, 0.040), 0.023, 0.026)
    crate(p, -0.036, -0.084, 0.036, -0.026, 0.020, 0.048, MACHINE, MACHINE, at=at, f=front)
    crate(p, -0.034, -0.068, -0.002, -0.036, 0.048, 0.078, ("lorry", 0.026, 2 / 8 + 0.064, (0.04, 0.60)), None, at=at)
    crate(p, -0.020, -0.03, 0.020, 0.066, 0.018, 0.040, dark(p), at=at)
    prism(p, at, tray, 0.047, MACHINE, open_=(4,))
    crate(p, -0.047, -0.078, 0.047, -0.030, 0.084, 0.090, MACHINE, MACHINE, at=at, under=MACHINE)
    if load:
        o, m = [at(u, v, 0.086) for u, v in ((-0.045, -0.034), (0.045, -0.034), (0.045, 0.086), (-0.045, 0.086))], at(0, 0.022, 0.116)
        for i in range(4):
            p.face([o[i], o[(i + 1) % 4], m], [p.sheet.uv(load, s + 0.1 * i, t) for s, t in ((0, 0.95), (0.07, 0.95), (0.035, 0.1))])


def ladle_shovel(p, x, y, turn=0.0, z=0.0):
    """Electric rope shovel, its bucket to -y before the turn. About 130, 50 and 20 triangles."""
    at, L = stand(x, y, turn, z), p.level
    side = ("lorry", 0.055, 2 / 8 + 0.002, (0.0, 1.0))
    if L == 2:
        crate(p, -0.055, -0.04, 0.055, 0.12, -0.02, 0.125, side, MACHINE, at=at)
        return beam(p, at(0, -0.04, 0.05), at(0, -0.17, 0.20), 0.03, 0.02, MACHINE, MACHINE)
    for u in (-0.052, 0.024) if L == 0 else (-0.052,):
        crate(p, u, -0.060, u + 0.028 if L == 0 else 0.052, 0.076, -0.02, 0.030, dark(p), dark(p), at=at)
    crate(p, -0.054, -0.036, 0.054, 0.122, 0.032, 0.118, side, "steel", at=at, under=POST if L == 0 else None, b=("louvre", 0.1, 0.005))
    crate(p, 0.024, -0.066, 0.054, -0.036, 0.050, 0.104, ("lorry", 0.026, 2 / 8 + 0.064, (0.04, 0.60)), MACHINE, at=at)
    peak = (0, -0.180, 0.215)
    beam(p, at(0, -0.036, 0.048), at(*peak), 0.032, 0.016, MACHINE, MACHINE, MACHINE if L == 0 else None, MACHINE if L == 0 else None)
    beam(p, at(0, -0.075, 0.125), at(0, -0.225, 0.062), 0.016, 0.014, RED, RED, RED if L == 0 else None)
    if L:
        return crate(p, -0.030, -0.265, 0.030, -0.218, 0.032, 0.085, POST, "ore", at=at)
    prism(p, at, [(-0.262, 0.035), (-0.222, 0.030), (-0.216, 0.082), (-0.268, 0.088)], 0.030, POST, open_=(2,))
    skinned(p, [at(-0.029, -0.266, 0.080), at(0.029, -0.266, 0.080), at(0.029, -0.218, 0.078), at(-0.029, -0.218, 0.078)], "ore")
    for u in (-0.020, 0.020):
        rod(p, at(u, 0.050, 0.118), at(u, 0.010, 0.190), 0.010, "steel")
        rod(p, at(u, 0.010, 0.190), at(u * 0.5, -0.176, 0.225), 0.0065, "coal")
    rod(p, at(0, -0.184, 0.222), at(0, -0.244, 0.086), 0.0065, "coal")
    crate(p, -0.040, 0.05, 0.040, 0.11, 0.118, 0.134, cell("machines", 5, 16), cell("machines", 1, 16), at=at)


def drill_rig(p, x, y, turn=0.0, z=0.0):
    """Blast hole drill with its mast up. 40, 18 and 0 triangles."""
    at, L = stand(x, y, turn, z), p.level
    if L == 2:
        return
    crate(p, -0.030, -0.050, 0.030, 0.056, -0.02, 0.020, dark(p), at=at)
    crate(p, -0.030, -0.040, 0.030, 0.060, 0.020, 0.062, ("lorry", 0.055, 2 / 8 + 0.002, (0.0, 1.0)), MACHINE, at=at)
    lattice(p, square(at, 0.012, 0.004, -0.056), square(at, 0.010, 0.230, -0.050), 5)
    if L == 0:
        rod(p, at(0, 0.010, 0.062), at(0, -0.046, 0.165), 0.010, "steel")
        crate(p, -0.012, -0.066, 0.012, -0.040, 0.228, 0.238, RED, RED, at=at)


def flame(p, x, y, top, r=0.026, high=0.10):
    """Burning gas over a flare stack, leaning in the wind."""
    m = len(p.verts)
    lathe(p, x, y, [(r * 0.7, top - 0.006), (r * 1.3, top + high * 0.36), (0, top + high)], (6, 5, 3)[p.level], "flare", 0.3, rows=(0.02, 0.98))
    p.verts[m:] = [(q[0] + 0.30 * (q[2] - top), q[1] - 0.10 * (q[2] - top), q[2]) for q in p.verts[m:]]


def thickener(p, x, y, r, high=0.075, turn=0.0, k=1):
    """Round settling tank with the bridge of its rake. About 150, 50 and 16 triangles."""
    L, n = p.level, (16, 10, 7)[p.level]
    at = stand(x, y, turn)
    lathe(p, x, y, [(r, DEEP), (r, high)], n, "concrete", 1.0)
    if L == 0:
        lathe(p, x, y, [(r, high), (r - 0.016, high), (r - 0.016, high - 0.016)], n, "concrete", 1.0, 0.3, (0.0, 0.5))
        disc(p, x, y, high - 0.014, r - 0.014, k, n)
    else:
        disc(p, x, y, high, r, k, n)
        if L == 2:
            return
    z = high + 0.024
    beam(p, at(-r - 0.02, 0, z), at(r * 0.12, 0, z), 0.034, 0.010, YELLOW, "steel", "steel" if L == 0 else None, YELLOW if L == 0 else None)
    crate(p, r * 0.02 - 0.030, -0.030, r * 0.02 + 0.030, 0.030, high - 0.02, high + 0.070, ("louvre", 0.06, 0.005), "roof", at=at)
    if L:
        return
    for v in (-0.014, 0.014):
        rail(p, at(-r - 0.02, v, z + 0.010), at(r * 0.02 - 0.03, v, z + 0.010), 3)
    crate(p, -r - 0.030, -0.020, -r - 0.004, 0.020, DEEP, z, "concrete", at=at)


# ---------------------------------------------------------------- family

# mesh name: (model, vanilla's ground decal, half its width, half the width of the fading soil around it)
MODELS = {
    "cwp_mine_coal_01": (kit.model("mine_coal"), "generic_mining_coal_localdecal", 1.35, 1.6),
    "cwp_mine_ore_01": (kit.model("mine_ore"), "generic_mining_lead_localdecal", 1.35, 1.6),
    "cwp_mine_process_01": (kit.model("mine_process"), "generic_mining_gold_localdecal", 1.35, 1.6),
    "cwp_oil_field_01": (kit.model("oil_field"), "generic_mining_oil_localdecal", 1.0, 1.3),
    "cwp_gas_field_01": (kit.model("gas_field"), "generic_mining_gold_localdecal", 1.0, 1.3),
    "cwp_mine_centre_01": (kit.model("mine_centre"), "generic_mining_coal_localdecal", 1.4, 1.9),
}

FLARES = ("cwp_oil_field_01", "cwp_gas_field_01")  # their locator sits on a modelled flame, which chimney smoke would spoil


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/cwp_extraction"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    kit.WORLD_DECAL, kit.GROUND_CELL = "generic_mining_worlddecal", 0.4
    kit.YARDS.update({yard: yard for _, yard, _, _ in MODELS.values()})
    texture = "cwp_extraction_01"
    sheet = paint_ground()
    sheet.save(out, texture)
    for name, (build, yard, half, world) in MODELS.items():
        if not kit.wanted(name):
            continue
        levels = [build(sheet, i) for i in range(3)]
        spots = levels[0][1]
        kit.publish(out, name, texture, [objects for objects, _ in levels], yard=yard, yard_half=half, world_half=world,
                    locators=spots, attach={key: SMOKE for key in spots} if spots and name not in FLARES else None, source="extraction.py")


if __name__ == "__main__":
    main()
