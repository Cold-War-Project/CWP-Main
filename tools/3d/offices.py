"""City centres, a bank, a ministry and a campus for the middle of city hubs.

    blender --background --factory-startup --python tools/3d/offices.py -- [OUT_DIR]

Original models and textures. The buildings are generic designs in the manner of the postwar
decades: curtain-wall slabs, streamlined shops, stripped-classical ministries.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np

from mathutils import Matrix

import kit

TEXTURE = "cwp_offices_01"

# Strip: (repeats per unit of length, bays in one repeat). Walls are cut at whole bays.
SCALE = {"curtain": (1.15, 8), "glass": (1.0, 12), "stone": (1.35, 6), "brick": (1.25, 6), "ribbon": (1.0, 4),
         "shop": (1.2, 6), "plain": (1.0, 8), "arcade": (1.35, 6), "mansard": (1.35, 6)}


def paint():
    """The sheet, 1024 texels square, top to bottom. s runs along a strip, t down it (0 top, 1 bottom).

    Walls for walls() and block(); the number of bays is in SCALE:
      curtain    8 bays of two panes: aluminium mullions, sky and roofs mirrored, blinds, open lights; grey-green spandrels
      glass      12 bays of dark glass between bronze mullions
      stone      6 bays: sash window with keystone and sill, string course at the top; balconies in bays 1 and 4
      brick      6 bays: segmental arch, stone sill, string course at the foot; plain brick colour at t 0..0.11
      ribbon     4 bays: band of four windows over a concrete band
      shop       6 bays under a stone fascia: awnings in 0 and 3, doors in 1 and 4, lit sign boards in 1, 2, 4 and 5
      plain      ashlar: 4 courses, 16 blocks along
    Surfaces:
      concrete   cast stone for copings and columns
      roof       felt in 6 laps, with gravel, puddles, skylights and vents; nothing but felt at s 0.02..0.14
      paving     3 rows of slabs and a course of setts at t 0.9..1
      grass      lawn at t 0..0.5, tree crowns at t 0.5..1
      copper     old copper, ridge at t 0: 24 standing seams, grey-green, brown patches
      metal      sheet metal, 32 joints;   water   calm water
      sign       lit board (t 0.25..0.75) in a red frame with a lit tube;   mast   red above t 0.5, white below
    New strips. Those with cells hold separate pictures: picture k of n is quad(points, strip, 1 / n, k / n).
      arcade     6 bays, as wide as those of stone: round arches on piers, lit shops behind; a ground floor
      entrance   8 cells, each about as wide as high: 0 doors between columns under a pediment, 1 lobby of glass,
                 2 bronze doors with a fanlight, 3 arched wooden doors, 4 revolving door, 5 lit canopy over steel doors,
                 6 roller shutter, 7 service door with a lamp
      bronze     16 cells: a pair of panelled bronze doors, each about as wide as high
      mansard    6 bays, as wide as those of stone: slate with a dormer each, lead ridge at the top, gutter at the foot
      slate      dark slate, ridge at t 0;   lead   grey sheet with 24 rolls;   tile   dull red pantiles, ridge at t 0
      plant      16 cells: 0..3 air conditioner with a fan, 4..7 louvred case, 8..11 duct with bands, 12..15 tank or cabinet
      parapet    stone parapet (t 0.45..1) below an iron railing on a dark ground
      balcony    iron balusters between two rails, dark behind; 128 to a repeat
      neon       8 cells of one colour, lit: red, orange, yellow, green, turquoise, blue, violet, white. May be stretched
      canopy     glass roof in steel bars, 32 panes, lit
      discs      16 round pictures, centre at s (k + 0.5) / 16, t 0.5; radius 0.029 in s, 0.46 in t: 0 clock with a white
                 face, 1 dark clock with gilt ticks, 2 roof fan, 3 round window (lit), 4 dish aerial, 5 basin of a
                 fountain, 6 round flower bed, 7 manhole; 8..15 the same again
      fountain   white, falling water, s across the fall
      flowers    flower bed; colours change every 1/8
      asphalt    32 parking bays at t 0.08..0.5 behind a kerb (t 0..0.08), road at t 0.5..1, its broken line at t 0.75
      traffic    8 cells: roof of a bus or tram (t 0..0.5) and its side (t 0.5..1, lit): red, cream, green, blue twice
      leaves     tree leaves, sunlit at t 0 and dark at t 1
      scaffold   32 fields of tubes, planks and netting
      cornice    moulded stone cornice with dentils
    """
    size = 1024
    sheet = kit.Sheet(size, seed=46)
    rng = sheet.rng
    across = np.arange(size) + 0.5
    limestone, joint, soot, dark = (142, 132, 112), (104, 96, 80), (62, 57, 50), (30, 31, 32)
    # Lit rooms: tint by day and strength at night. The game gives the light its colour, one for each building.
    rooms = [((1.25, 1.06, 0.80), 195), ((1.18, 1.05, 0.90), 160), ((0.94, 1.05, 1.14), 135), ((1.28, 0.98, 0.72), 105), ((1.0, 1.0, 1.0), 70)]

    def noise(s, long, tall):
        """Soft noise that tiles; blots of about long x tall texels."""
        fx, fy = np.fft.fftfreq(size) * long, np.fft.fftfreq(s.pixels)[:, None] * tall
        n = np.fft.ifft2(np.fft.fft2(rng.normal(size=(s.pixels, size))) * np.exp(-9 * (fx ** 2 + fy ** 2))).real
        return n / n.std()

    def weather(s, amount, long=60, tall=16):
        s.colour *= np.clip(1 + amount * noise(s, long, tall), 0.5, 1.5)[..., None]

    def put(s, share, colour, rough=None, spec=None, metal=None, light=None, height=None):
        """Lay a colour over the strip where share (0..1 for every texel) says so."""
        share = np.clip(share, 0, 1)
        s.colour += share[..., None] * (np.array(colour, float) - s.colour)
        for layer, value in ((s.props[..., 3], rough), (s.props[..., 1], spec), (s.props[..., 2], metal), (s.light, light), (s.height, height)):
            if value is not None:
                layer += share * (value - layer)

    def blots(s, colour, level=1.2, strength=0.6, long=24, tall=12, **more):
        put(s, np.clip(noise(s, long, tall) + 0.4 * noise(s, 5, 4) - level, 0, 1) * strength, colour, **more)

    def runs(s, count, colour, top=0.0, spread=0.3, strength=0.4, wide=3, long=0.6):
        """Streaks that run down and fade."""
        mask = np.zeros((s.pixels, size))
        for _ in range(count):
            a = int((top + rng.random() * spread) * s.pixels)
            n = max(int(rng.uniform(0.25, 1) * long * s.pixels), 2)
            fade = np.linspace(1, 0, n)[: s.pixels - a, None] * strength * rng.uniform(0.5, 1)
            cols = (rng.integers(size) + np.arange(rng.integers(1, wide + 1))) % size
            mask[a:a + len(fade), cols] = np.maximum(mask[a:a + len(fade), cols], fade)
        mask[s.props[..., 3] < 50] = 0  # rain washes glass clean
        put(s, mask, colour)

    def box(s, x, y, w, h, colour, **more):
        """Rectangle in texels."""
        s.rect(x / size, y / s.pixels, (x + w) / size, (y + h) / s.pixels, colour, **more)

    def dim(s, x, y, w, h, factor):
        s.shade(x / size, y / s.pixels, (x + w) / size, (y + h) / s.pixels, factor)

    def away(s, x, y):
        """Distances from a point, across the seam if need be."""
        return (across - x + size / 2) % size - size / 2, np.arange(s.pixels)[:, None] + 0.5 - y

    def spot(s, x, y, rx, ry, colour, inner=0.0, **more):
        """Ellipse or ring with soft edges."""
        dx, dy = away(s, x, y)
        d = np.hypot(dx / rx, dy / ry)
        put(s, np.clip((1 - d) * ry + 0.5, 0, 1) * np.clip((d - inner) * ry + 0.5, 0, 1) if inner else np.clip((1 - d) * ry + 0.5, 0, 1), colour, **more)

    def arch(s, x, spring, rx, ry, foot, colour, **more):
        """Opening with a round head: spring is the row where the curve begins, foot the last row."""
        dx, dy = away(s, x, spring)
        d = np.hypot(dx / rx, np.minimum(dy, 0) / ry)
        put(s, np.clip((1 - d) * ry + 0.5, 0, 1) * (dy < foot - spring), colour, **more)

    def line(s, x0, y0, x1, y1, wide, colour, **more):
        dx, dy = x1 - x0, y1 - y0
        px, py = away(s, (x0 + x1) / 2, y0)
        px = px + dx / 2
        f = np.clip((px * dx + py * dy) / (dx * dx + dy * dy), 0, 1)
        put(s, np.clip(wide / 2 + 0.5 - np.hypot(px - f * dx, py - f * dy), 0, 1), colour, **more)

    def pane(s, x, y, w, h, lit=0.5, tone=1.0, blind=0.3, curtain=0.0, slit=0.0):
        """Glass with the sky in it. blind, curtain and slit (tilted open) are chances."""
        x, y, w, h = (int(round(v)) for v in (x, y, w, h))
        f = np.clip(np.linspace(0, 1.5, h), 0, 1)[:, None, None]
        look = (np.array((84, 101, 111)) * (1 - f) + np.array((34, 42, 49)) * f) * tone * rng.uniform(0.82, 1.18)
        look = np.repeat(look, w, 1)
        slope = (np.arange(w) / max(w - 1, 1) + np.linspace(0, 0.4, h)[:, None] - rng.uniform(0.2, 1.1))
        look *= np.where(np.abs(slope) < 0.10, 1.18, 1.0)[..., None]
        light, drawn = np.zeros((h, w)), 0
        if rng.random() < lit:
            tint, strength = rooms[rng.integers(len(rooms))]
            look = look * np.array(tint)
            light += strength
            light *= np.linspace(1.0, 0.72, h)[:, None]
        if rng.random() < blind:  # slatted blind, drawn some way down
            n = drawn = max(int(h * rng.uniform(0.25, 0.85)), 2)
            cloth = np.array(((146, 139, 120), (126, 126, 120), (150, 134, 106))[rng.integers(3)]) * tone
            look[:n] = cloth * np.where(np.arange(n) % 2, 0.84, 1.0)[:, None, None]
            look[n - 1] *= 0.7
            light[:n] *= 0.6
        if rng.random() < curtain:
            n = max(w // 4, 2)
            for part in (slice(0, n), slice(w - n, w)):
                look[:, part] = np.array((140, 126, 104)) * np.where(np.arange(n) % 3, 1.0, 0.8)[None, :, None]
                light[:, part] *= 0.7
        box(s, x, y, w, h, (0, 0, 0), rough=42, spec=138, metal=0, height=-2)
        area = (slice(y, y + h), slice(x, x + w))
        s.colour[area], s.light[area] = look[: s.pixels - y, : size - x], light[: s.pixels - y, : size - x]
        s.props[y:y + drawn, x:x + w, 3] = 110  # cloth, not glass
        if rng.random() < slit:  # hopper window that leans out of the wall
            n = max(h // 3, 3)
            box(s, x, y + h - n, w, n, (112, 128, 136), rough=60, height=1)
            box(s, x, y + h - 1, w, 1, (16, 18, 20), rough=180, height=-3)
        dim(s, x, y, w, 1, 0.55)

    def skyline(s, low, high):
        """Roofs across the street, mirrored in all panes of the strip."""
        x, line_at = 0, np.zeros(size)
        while x < size:
            wide = int(rng.integers(40, 130))
            line_at[x:x + wide] = rng.uniform(low, high) * s.pixels
            x += wide
        mirrored = (np.arange(s.pixels)[:, None] > line_at) & (s.props[..., 3] < 50)
        s.colour[mirrored] *= 0.76

    def moulding(s, y, tones, colour):
        """Rows of a cornice or string course, lit from above, with the shadow it throws."""
        for i, tone in enumerate(tones):
            s.rect(0, (y + i) / s.pixels, 1, (y + i + 1) / s.pixels, np.array(colour) * tone, 175, height=2 if tone > 0.8 else 0)

    def ashlar(s, y0, y1, course, count, depth=0.80):
        """Blocks in courses; each a little lighter or darker than the next."""
        for i, y in enumerate(range(y0, y1, course)):
            h = min(course, y1 - y)
            edges = [int(round((k + 0.5 * (i % 2)) * size / count)) for k in range(count + 1)]
            tones = rng.uniform(0.91, 1.07, count)
            rows = np.repeat(tones, np.diff(edges))
            s.colour[y:y + h] *= np.roll(np.resize(rows, size), edges[0])[None, :, None]
            for x in edges[:count]:
                s.colour[y:y + h, x % size] *= depth
                s.height[y:y + h, x % size] = -1
            s.colour[y] *= depth
            s.height[y] = -1

    def seams(s, count, wide=3, height=2):
        """Standing seams or rolls: bright, then shadow."""
        for k in range(count):
            x = round(k * size / count)
            dim(s, x, 0, wide, s.pixels, 1.16)
            dim(s, x + wide, 0, wide, s.pixels, 0.70)
            box_ = s._box(x / size, 0, (x + wide) / size, 1)
            s.height[box_] = height

    # Curtain wall: spandrels under clear glass, between aluminium mullions.
    s = sheet.strip("curtain", 70, (60, 80, 82), rough=85, spec=125, grain=0.015)
    weather(s, 0.05, 70, 40)
    for k in range(8):
        x = k * 128
        for half in (0, 1):
            pane(s, x + half * 64, 6, 64, 39, 0.5, 1.0, 0.38, slit=0.16)
            dim(s, x + half * 64, 48, 64, 20, rng.uniform(0.92, 1.08))
    skyline(s, 0.22, 0.62)
    for t, h, tone in ((45, 3, (138, 143, 140)), (66, 1, (46, 58, 60)), (0, 5, (132, 138, 136))):  # sill, joint, transom
        s.rect(0, t / 70, 1, (t + h) / 70, tone, 110, 125, 50, 0, 1)
    dim(s, 0, 48, size, 2, 0.70)
    dim(s, 0, 5, size, 1, 0.50)
    for k in range(8):
        box(s, k * 128 + 62, 5, 4, 65, (104, 112, 111), rough=110, spec=120, metal=40, light=0, height=0)
        dim(s, k * 128 + 66, 5, 2, 65, 0.72)
        box(s, k * 128, 0, 10, 70, (142, 147, 144), rough=110, spec=125, metal=50, light=0, height=2)
        dim(s, k * 128 + 7, 0, 3, 70, 0.80)
        dim(s, k * 128 + 10, 0, 3, 70, 0.62)
    runs(s, 70, (52, 52, 48), 0.66, 0.05, 0.35, 3, 0.33)

    # Dark glass with bronze lines.
    s = sheet.strip("glass", 55, (32, 38, 44), rough=60, spec=130, grain=0.02)
    for k in range(12):
        a, b = round(k * size / 12), round((k + 1) * size / 12)
        pane(s, a, 6, b - a, 37, 0.45, 0.72, 0.22)
        dim(s, a, 45, b - a, 10, rng.uniform(0.85, 1.2))
    skyline(s, 0.2, 0.6)
    s.rect(0, 0, 1, 5 / 55, (104, 92, 72), 110, 125, 70, 0, 1)
    s.rect(0, 43 / 55, 1, 45 / 55, (92, 80, 62), 110, 125, 70, 0, 1)
    dim(s, 0, 45, size, 2, 0.65)
    for k in range(12):
        x = round(k * size / 12)
        box(s, x, 0, 6, 55, (112, 98, 76), rough=110, spec=125, metal=70, light=0, height=2)
        dim(s, x + 6, 0, 3, 55, 0.60)

    # Limestone offices.
    s = sheet.strip("stone", 70, limestone, grain=0.025)
    ashlar(s, 0, 70, 7, 36, 0.86)
    weather(s, 0.045, 60, 30)
    for k in range(6):
        x = round(k * size / 6)
        pale = np.array((166, 156, 134))
        dim(s, x, 5, 5, 65, 0.80)  # edge of the pier
        box(s, x + 30, 9, 111, 48, (152, 142, 121), height=1)  # surround
        dim(s, x + 141, 10, 3, 48, 0.74)
        box(s, x + 38, 13, 95, 43, (74, 68, 58), height=-1)
        for i in range(2):  # sashes with glazing bars
            left = x + 41 + i * 46
            box(s, left, 14, 43, 42, (158, 152, 136), rough=140, height=-1)
            state = rng.bit_generator.state
            for j, (y, h) in enumerate(((16, 17), (35, 19))):
                rng.bit_generator.state = state  # both sashes of a window show the same room
                pane(s, left + 3, y, 37, h, 0.52, 0.86, 0.35 if j == 0 else 0, 0.35, slit=0.10 if j else 0)
                box(s, left + 20, y, 2, h, (150, 144, 128), light=0, height=-1)
        if k % 3 == 1:  # segmental hood on brackets
            arch(s, x + 85, 10, 64, 5, 11, pale, height=3)
            dim(s, x + 24, 11, 122, 2, 0.62)
        else:
            box(s, x + 26, 7, 119, 3, pale, height=2)
            dim(s, x + 26, 10, 119, 1, 0.66)
            for i, w in enumerate((18, 16, 14, 12)):  # keystone
                box(s, x + 85 - w // 2, 6 + 2 * i, w, 2, pale * 1.04, height=3)
        if k % 3 == 1:  # balcony
            box(s, x + 22, 46, 126, 14, (56, 52, 45), height=-1, light=0)
            for i in range(15):
                box(s, x + 25 + i * 8, 48, 4, 10, (158, 148, 126), height=2)
                box(s, x + 24 + i * 8, 52, 6, 3, (150, 140, 118), height=2)
            for y, h in ((45, 3), (58, 4)):
                box(s, x + 18, y, 134, h, pale, height=3)
            dim(s, x + 18, 62, 134, 4, 0.60)
        else:
            box(s, x + 30, 56, 111, 4, pale, height=2)
            dim(s, x + 30, 60, 111, 2, 0.58)
            box(s, x + 52, 62, 67, 5, (134, 124, 105), height=-1)  # sunk panel
            dim(s, x + 52, 62, 67, 1, 0.75)
    moulding(s, 0, (1.18, 1.10, 0.96, 0.60), limestone)
    runs(s, 110, soot, 0.05, 0.85, 0.34, 4, 0.35)
    blots(s, soot, 1.4, 0.35, 30, 14)

    # Brick with stone dressings.
    red = (112, 72, 56)
    s = sheet.strip("brick", 60, red, grain=0.02)
    for i, y in enumerate(range(7, 57, 3)):  # stretchers and headers by turns
        edges = [int(round((k + 0.5 * (i % 2)) * size / 102)) for k in range(103)]
        tones = np.repeat(rng.uniform(0.80, 1.16, 102), np.diff(edges))
        s.colour[y:y + 3] *= np.roll(tones, edges[0])[None, :, None]
        s.colour[y:y + 3, np.array(edges[:102]) % size] *= 0.80
        s.colour[y] *= 0.84
        s.height[y] = -1
    weather(s, 0.03, 70, 200)
    for k in range(6):
        x = round(k * size / 6)
        arch(s, x + 85, 14, 66, 7, 15, (128, 74, 54), height=1)  # voussoirs
        for i in range(15):
            box(s, x + 24 + i * 8, 7, 1, 7, (92, 60, 48))
        arch(s, x + 85, 14, 54, 3.5, 48, (74, 60, 50), height=-1)
        box(s, x + 78, 6, 14, 8, (156, 146, 124), height=2)
        box(s, x + 33, 14, 105, 33, (162, 156, 140), rough=140, height=-1)
        state = rng.bit_generator.state
        for i in range(3):
            for j, (y, h) in enumerate(((16, 9), (27, 19))):
                rng.bit_generator.state = state
                pane(s, x + 37 + i * 34, y, 29, h, k in (1, 2, 5), 0.86, 0.4 if j == 0 else 0, 0.3, slit=0.25 if j and i == k % 3 else 0)
        rng.random(9)
        box(s, x + 25, 47, 121, 4, (156, 146, 124), height=2)
        dim(s, x + 25, 51, 121, 2, 0.60)
    moulding(s, 56, (1.10, 1.02, 0.92, 0.70), (146, 136, 116))
    keep = s.colour[:7].copy()
    runs(s, 90, (58, 46, 40), 0.12, 0.8, 0.35, 4, 0.35)
    blots(s, (142, 126, 108), 1.9, 0.35, 20, 8)
    s.colour[:7] = keep

    # Concrete bands and continuous windows.
    s = sheet.strip("ribbon", 55, (140, 136, 126), grain=0.03)
    weather(s, 0.05, 60, 20)
    for k in range(4):
        x = k * 256
        box(s, x + 4, 8, 248, 26, (90, 93, 91), rough=120, spec=120, metal=30, height=-1)
        for i in range(4):
            left = x + 8 + i * 61
            pane(s, left, 10, 57, 22, 0.5, 0.95, 0.42, 0.10, slit=0.22)
            if i % 2:
                box(s, left + 27, 10, 3, 22, (102, 105, 102), light=0, height=-1)
        for i in range(2):  # precast panels
            dim(s, x + i * 128, 36, 128, 17, rng.uniform(0.94, 1.05))
            dim(s, x + i * 128, 36, 2, 19, 0.70)
            for y in (40, 49):
                box(s, x + i * 128 + 8, y, 2, 1, (92, 88, 80))
                box(s, x + i * 128 + 120, y, 2, 1, (92, 88, 80))
    skyline(s, 0.3, 0.6)
    s.rect(0, 34 / 55, 1, 36 / 55, (164, 160, 149), 180, height=1)
    dim(s, 0, 36, size, 3, 0.70)
    dim(s, 0, 0, size, 2, 1.10)
    dim(s, 0, 7, size, 1, 0.62)
    runs(s, 130, (82, 78, 70), 0.66, 0.04, 0.45, 5, 0.34)
    runs(s, 16, (116, 82, 58), 0.72, 0.1, 0.4, 2, 0.22)

    # Shop fronts and lobbies.
    s = sheet.strip("shop", 45, (72, 67, 60), grain=0.02)
    boards = {1: (132, 60, 46), 2: (54, 88, 82), 4: (158, 128, 70), 5: (58, 70, 98)}
    wares = ((150, 70, 54), (166, 142, 92), (88, 112, 118), (170, 160, 142), (72, 88, 66), (120, 88, 112))
    for k in range(6):
        x = round(k * size / 6)
        warm = np.array((112, 96, 68) if k % 2 else (74, 82, 84))
        glow = (185, 150, 95, 200, 165, 120)[k]
        box(s, x + 8, 11, 155, 31, (58, 50, 42) if k % 2 else (128, 130, 126), rough=110, height=0)
        for i in range(3):  # display windows
            left = x + 12 + i * 50
            box(s, left, 13, 47, 26, warm * rng.uniform(0.85, 1.1), rough=45, spec=135, light=glow, height=-2)
            dim(s, left, 13, 47, 5, 0.72)
            dim(s, left, 33, 47, 6, 1.18)
            for j in range(3):  # figures and goods
                y = int(rng.integers(20, 31))
                box(s, left + 4 + j * 14, y, rng.integers(6, 12), 39 - y, np.array(wares[rng.integers(6)]) * 0.8, light=glow * 0.45)
            for j in range(47):  # slanting glint
                y = 13 + (j * 2 // 3) % 40
                if y < 38 and 10 < j < 22:
                    dim(s, left + j, y, 1, 3, 1.25)
        if k in (1, 4):
            box(s, x + 60, 14, 50, 31, (52, 42, 32), rough=100, height=0)
            for i in range(2):
                box(s, x + 63 + i * 23, 17, 20, 25, (70, 72, 66), rough=45, spec=135, light=90, height=-2)
                box(s, x + 80 + i * 7, 27, 2, 6, (182, 158, 98), rough=70, metal=140, light=0, height=1)
            dim(s, x + 60, 14, 50, 2, 0.5)
        if k in boards:  # sign board, lit, with a pale border and no writing
            box(s, x + 8, 7, 155, 5, boards[k], rough=100, light=185, height=2)
            box(s, x + 12, 9, 147, 1, np.array(boards[k]) * 1.35, light=230)
        else:  # awning
            for i in range(14):
                tone = ((146, 62, 48), (178, 168, 144)) if k else ((62, 92, 74), (178, 168, 144))
                box(s, x + 4 + i * 12, 7, 12, 12, tone[i % 2], rough=200, spec=80, light=12, height=3)
                box(s, x + 6 + i * 12, 19, 8, 1, tone[i % 2], rough=200, light=0, height=3)
            for i in range(3):
                dim(s, x + 4, 7 + i, 168 if k != 5 else 160, 1, 1.12 - 0.04 * i)
            dim(s, x + 4, 17, 165, 2, 0.82)
            dim(s, x + 4, 20, 165, 4, 0.55)
        dim(s, x + 8, 42, 155, 3, 0.8)
        box(s, x, 7, 8, 38, (132, 124, 107), height=2)  # pier
        dim(s, x + 6, 7, 2, 38, 0.72)
    moulding(s, 0, (1.14, 1.08, 1.0, 1.0, 1.0, 0.92, 0.62), (148, 140, 122))
    runs(s, 40, soot, 0.0, 0.05, 0.35, 4, 0.16)

    # Ashlar.
    s = sheet.strip("plain", 45, (138, 129, 111), grain=0.03)
    s.colour[:] *= 1.02
    ashlar(s, 0, 44, 11, 16, 0.72)
    for y in range(1, 45, 11):
        dim(s, 0, y, size, 1, 1.09)
    weather(s, 0.05, 50, 24)
    blots(s, soot, 1.5, 0.30, 34, 16)
    runs(s, 46, soot, 0, 0.6, 0.26, 5, 0.6)

    s = sheet.strip("concrete", 25, (148, 143, 130), grain=0.025)
    weather(s, 0.05, 60, 14)
    dim(s, 0, 0, size, 3, 1.07)
    dim(s, 0, 21, size, 4, 0.88)
    for k in range(16):
        dim(s, k * 64, 0, 1, 25, 0.80)
    runs(s, 60, soot, 0, 0.3, 0.28, 5, 0.7)

    s = sheet.strip("roof", 45, (76, 75, 73), rough=215, grain=0.05)
    weather(s, 0.07, 60, 24)
    clean = s.colour[:, 20:144].copy()
    blots(s, (112, 106, 96), 0.7, 0.6, 90, 30)  # gravel
    s.colour *= (1 + rng.normal(0, 0.05, s.colour.shape[:2]))[..., None]
    blots(s, (54, 58, 62), 1.75, 1.0, 60, 18, rough=40, spec=135)  # puddles
    for x, y, w, h in ((230, 8, 60, 9), (610, 28, 74, 10), (880, 6, 50, 11)):  # new felt
        box(s, x, y, w, h, (62, 62, 62))
        dim(s, x, y + h - 1, w, 1, 0.75)
    for x in (300, 700):  # skylights
        dim(s, x + 3, 18, 34, 11, 0.68)
        box(s, x, 17, 32, 10, (118, 120, 117), rough=110, metal=40, height=2)
        for i in range(3):
            box(s, x + 2 + i * 10, 18, 8, 8, np.array((74, 90, 97)) * rng.uniform(0.8, 1.2), rough=50, spec=135, light=rng.choice((0, 90, 130)), height=1)
    for x, y in ((190, 31), (452, 9), (560, 30), (820, 12), (960, 30)):  # vents
        dim(s, x + 3, y + 2, 16, 6, 0.58)
        box(s, x, y, 14, 6, (128, 128, 122), rough=130, height=2)
        box(s, x + 2, y + 2, 10, 1, (52, 52, 50))
    s.colour[:, 20:144], s.props[:, 20:144, 3], s.props[:, 20:144, 1] = clean, 215, 105
    for k in range(6):
        x = round(k * size / 6)
        dim(s, x, 0, 3, 45, 0.76)
        dim(s, x + 3, 0, 2, 45, 1.10)

    s = sheet.strip("paving", 45, (124, 118, 106), rough=200, grain=0.03)
    for row in range(3):
        for k in range(24):
            a, b, y = round(k * size / 24), round((k + 1) * size / 24), row * 14
            tone = rng.uniform(0.88, 1.09)
            dim(s, a, y, b - a, 14, tone)
            if (k * 5 + row * 3) % 7 < 3:  # some slabs are pairs
                dim(s, (a + b) // 2, y, 1, 14, 0.80)
            dim(s, a, y, 2, 14, 0.74)
            dim(s, a + 2, y, 1, 14, 1.07)
        dim(s, 0, row * 14, size, 1, 0.72)
        s.height[row * 14] = -1
    for k in range(128):  # setts
        box(s, k * 8, 41, 8, 4, np.array((106, 102, 95)) * rng.uniform(0.82, 1.14), rough=200, height=0.5)
        dim(s, k * 8, 41, 1, 4, 0.66)
    dim(s, 0, 41, size, 1, 0.66)
    weather(s, 0.05, 80, 24)
    blots(s, (82, 77, 69), 1.5, 0.45, 26, 10)
    for x in (246, 690):
        spot(s, x, 20, 9, 5, (84, 80, 74), rough=130, metal=60)
        spot(s, x, 20, 7, 3.6, (66, 63, 59), inner=0.7)

    # Lawn above, tree crowns below.
    s = sheet.strip("grass", 35, (80, 92, 50), rough=220, spec=60, grain=0.09)
    weather(s, 0.10, 50, 16)
    blots(s, (108, 100, 64), 1.2, 0.5, 40, 12)
    s.colour[:17, (np.arange(size) // 32) % 2 == 0] *= 1.07  # mown in stripes
    crown = sheet.strips["grass"][1] // 2 + 1
    s.colour[crown - 1:] = (54, 68, 36)
    s.colour[crown - 1:] *= np.clip(1 + 0.20 * noise(s, 12, 6) + 0.10 * noise(s, 4, 3), 0.55, 1.6)[crown - 1:, :, None]
    s.height[crown - 1:] = noise(s, 10, 5)[crown - 1:]

    # Old copper: more brown and grey than green.
    s = sheet.strip("copper", 25, (76, 85, 74), rough=185, spec=80, metal=0, grain=0.03)
    for k in range(24):
        a, b = round(k * size / 24), round((k + 1) * size / 24)
        dim(s, a, 0, b - a, 25, rng.uniform(0.88, 1.08))
        y = int(rng.integers(5, 21))
        dim(s, a, y, b - a, 1, 0.80)  # cross welt
    weather(s, 0.07, 40, 20)
    blots(s, (80, 64, 48), 0.6, 0.75, 46, 26)
    runs(s, 110, (58, 54, 46), 0, 0.5, 0.45, 5, 0.9)
    runs(s, 60, (100, 113, 99), 0.1, 0.4, 0.40, 3, 0.8)
    dim(s, 0, 22, size, 3, 0.86)
    seams(s, 24, 4)

    s = sheet.strip("metal", 20, (126, 128, 126), rough=115, spec=125, metal=50, grain=0.015)
    weather(s, 0.04, 50, 14)
    for k in range(32):
        dim(s, k * 32, 0, 32, 20, rng.uniform(0.95, 1.05))
        dim(s, k * 32, 0, 1, 20, 0.74)
    dim(s, 0, 0, size, 2, 1.08)
    dim(s, 0, 16, size, 4, 0.85)
    runs(s, 40, (92, 86, 78), 0, 0.4, 0.35, 3, 0.7)

    s = sheet.strip("water", 15, (48, 80, 88), rough=25, spec=140, grain=0.02)
    ripple = noise(s, 40, 4)
    s.colour *= (1 + 0.10 * ripple + 0.22 * np.clip(noise(s, 26, 3) - 1.5, 0, 1))[..., None]
    s.height[:] = ripple * 0.5

    s = sheet.strip("sign", 20, (138, 56, 40), rough=120)
    s.rect(0, 0.25, 1, 0.75, (176, 150, 98), 100, 105, 0, 225)
    for k in range(16):  # panes of the lit board
        dim(s, k * 64, 5, 64, 10, rng.uniform(0.92, 1.08))
        box(s, k * 64, 5, 2, 10, (112, 74, 50), light=90)
    for y in (2, 17):  # tubes along the frame
        box(s, 0, y, size, 1, (196, 150, 110), light=200, height=1)
    dim(s, 0, 0, size, 1, 1.2)

    s = sheet.strip("mast", 10, (162, 154, 140), rough=150)
    s.rect(0, 0, 1, 0.5, (128, 52, 40))
    runs(s, 60, (92, 74, 60), 0, 0.6, 0.4, 3, 0.6)

    # Ground floor with round arches.
    s = sheet.strip("arcade", 40, limestone, grain=0.025)
    ashlar(s, 4, 36, 4, 36, 0.84)
    for k in range(6):
        x = round(k * size / 6) + 85
        arch(s, x, 21, 66, 14, 40, (164, 154, 131), height=2)
        arch(s, x, 21, 57, 12, 40, (52, 48, 43), rough=190, height=-3)
        box(s, x - 46, 20, 92, 17, (96, 86, 66) if k % 2 else (74, 82, 84), rough=50, spec=130, light=(170, 120, 145)[k % 3], height=-3)
        for i in range(4):
            box(s, x - 46 + i * 30, 20, 3, 20, (46, 42, 38), rough=140, light=0, height=-2)
        box(s, x - 46, 20, 92, 1, (150, 140, 116), light=0)
        spot(s, x, 14, 7, 2.5, (234, 214, 166), light=225)  # hanging lamp
        for a in (-68, 56):  # imposts and plinths
            box(s, x + a, 20, 13, 2, (170, 160, 137), height=3)
            box(s, x + a, 36, 13, 4, (118, 110, 94), height=2)
        box(s, x - 7, 5, 14, 5, (172, 162, 138), height=3)
        dim(s, x - 57, 37, 114, 3, 0.7)
    moulding(s, 0, (1.18, 1.10, 0.94, 0.62), limestone)
    runs(s, 50, soot, 0.08, 0.3, 0.35, 4, 0.5)

    # Entrances: eight pictures, 128 texels wide.
    s = sheet.strip("entrance", 40, (140, 131, 112), grain=0.02)
    ashlar(s, 0, 40, 5, 24, 0.84)
    bronze, steel = np.array((112, 88, 58)), np.array((134, 137, 134))

    def leaves(x, y, w, h, colour, count, lit=130, high=0.8, metal=60):
        """A row of doors with panes and pulls."""
        for i in range(count):
            left, wide = x + i * w / count, w / count
            box(s, left, y, wide, h, colour, rough=100, spec=125, metal=metal, light=0, height=-1)
            if high:
                box(s, left + 3, y + 2, wide - 6, h * high - 2, (72, 76, 74), rough=45, spec=135, metal=0, light=lit, height=-2)
                dim(s, left + 3, y + 2, wide - 6, 3, 0.7)
            else:
                for j in range(3):
                    box(s, left + 4, y + 2 + j * h / 3, wide - 8, h / 3 - 3, np.array(colour) * 0.72, height=-2)
            box(s, left + (wide - 5 if i % 2 == 0 else 3), y + h * 0.45, 2, h * 0.2, (190, 170, 116), rough=70, metal=140, light=0, height=1)
            dim(s, left, y, 1, h, 0.5)

    box(s, 14, 9, 100, 31, (66, 60, 52), height=-2)  # 0 pediment on columns
    leaves(38, 14, 52, 24, (74, 52, 36), 2, 140)
    for x in (16, 30, 90, 104):
        box(s, x, 11, 9, 27, (168, 158, 136), height=3)
        dim(s, x + 6, 11, 3, 27, 0.72)
        box(s, x - 2, 10, 13, 2, (176, 166, 143), height=3)
        box(s, x - 2, 37, 13, 3, (150, 141, 121), height=3)
    for i in range(6):
        box(s, 64 - 9 * (i + 1), 1 + i, 18 * (i + 1), 1, (160, 150, 128) if i else (176, 166, 143), height=2)
    box(s, 8, 7, 112, 3, (172, 162, 139), height=3)
    dim(s, 10, 10, 108, 1, 0.6)
    box(s, 128, 0, 128, 40, steel * 0.8, rough=110, metal=50, height=0)  # 1 lobby of glass
    for i in range(4):
        box(s, 132 + i * 31, 3, 28, 12, (96, 98, 90), rough=45, spec=135, light=150, height=-2)
    leaves(132, 17, 120, 23, steel, 4, 180, 0.9)
    box(s, 256 + 12, 3, 104, 37, (166, 156, 134), height=2)  # 2 bronze doors
    box(s, 256 + 20, 7, 88, 33, (60, 54, 46), height=-1)
    box(s, 256 + 24, 8, 80, 7, (92, 86, 66), rough=50, light=170, height=-2)
    for i in range(1, 6):
        box(s, 256 + 24 + i * 13, 8, 2, 7, bronze * 0.8, light=0)
    leaves(256 + 24, 16, 80, 24, bronze, 2, 0, 0, 90)
    arch(s, 384 + 64, 17, 50, 14, 40, (166, 156, 134), height=2)  # 3 arched wooden doors
    arch(s, 384 + 64, 17, 40, 11, 40, (82, 56, 38), rough=140, height=-1)
    for i in range(9):
        box(s, 384 + 28 + i * 9, 17, 1, 23, (50, 36, 26))
    box(s, 384 + 24, 17, 80, 2, (58, 42, 30))
    box(s, 384 + 63, 17, 2, 23, (32, 24, 18))
    for i in (-1, 1):
        spot(s, 384 + 64 + i * 7, 28, 3, 1.4, (184, 160, 104), metal=140, height=1)
        spot(s, 384 + 64 + i * 58, 17, 4, 2.4, (236, 218, 172), light=220, height=2)
    box(s, 512 + 6, 3, 116, 37, (54, 50, 46), rough=90, height=0)  # 4 revolving door
    leaves(512 + 10, 12, 24, 28, bronze, 1, 120)
    leaves(512 + 94, 12, 24, 28, bronze, 1, 120)
    box(s, 512 + 36, 12, 56, 28, (88, 84, 70), rough=45, spec=135, light=165, height=1)
    for x, w in ((36, 3), (52, 2), (63, 3), (76, 2), (89, 3)):
        box(s, 512 + x, 12, w, 28, bronze, metal=90, light=0, height=2)
    box(s, 512 + 34, 8, 60, 4, bronze * 1.2, metal=90, height=3)
    box(s, 512 + 6, 4, 116, 3, (190, 170, 124), light=190, height=2)
    leaves(640 + 14, 14, 100, 26, steel, 4, 165)  # 5 canopy
    box(s, 640 + 4, 7, 120, 4, steel * 1.1, metal=60, height=4)
    box(s, 640 + 6, 11, 116, 2, (232, 220, 186), light=225, height=2)
    box(s, 768 + 10, 6, 108, 34, (108, 112, 110), rough=140, metal=50, height=-1)  # 6 roller shutter
    for y in range(7, 40, 2):
        dim(s, 768 + 10, y, 108, 1, 0.76)
    box(s, 768 + 8, 3, 112, 4, (124, 126, 122), height=2)
    dim(s, 768 + 10, 7, 108, 2, 0.6)
    box(s, 896 + 40, 12, 48, 28, (118, 112, 98), height=1)  # 7 service door
    leaves(896 + 44, 14, 40, 26, (70, 84, 78), 1, 0, 0, 0)
    box(s, 896 + 56, 7, 16, 3, (236, 220, 178), light=215, height=2)
    box(s, 896 + 96, 24, 18, 9, (112, 112, 106), rough=130, height=1)
    runs(s, 40, soot, 0, 0.2, 0.25, 4, 0.4)

    s = sheet.strip("bronze", 20, bronze * 0.62, rough=110, spec=125, metal=80, grain=0.02)
    for k in range(32):
        x = k * 32
        box(s, x + 1, 1, 30, 18, bronze, height=0)
        for y, h in ((2, 4), (7, 6), (14, 4)):
            box(s, x + 5, y, 22, h, bronze * 0.66, height=-1)
            box(s, x + 7, y + 1, 18, h - 2, bronze * rng.uniform(0.95, 1.2), height=1)
        box(s, x + (27 if k % 2 == 0 else 3), 9, 2, 4, (198, 172, 112), rough=60, metal=160, height=2)
    runs(s, 60, (70, 84, 70), 0.05, 0.5, 0.35, 3, 0.6)

    # Pitched roofs: courses of slates or tiles, ridge above, eaves below.
    def courses(s, y0, y1, step, count, spread):
        for i, y in enumerate(range(y0, y1, step)):
            edges = [int(round((k + 0.5 * (i % 2)) * size / count)) for k in range(count + 1)]
            tones = np.repeat(rng.uniform(1 - spread, 1 + spread, count), np.diff(edges))
            s.colour[y:y + step] *= np.roll(tones, edges[0])[None, :, None]
            s.colour[y:y + step, np.array(edges[:count]) % size] *= 0.82
            s.colour[min(y + step, s.pixels) - 1] *= 0.70
            s.height[y:y + step] += np.linspace(0, 1, step)[: s.pixels - y, None]

    slate, lead = (66, 70, 77), (112, 115, 117)
    s = sheet.strip("mansard", 36, slate, rough=165, spec=110, grain=0.02)
    courses(s, 3, 33, 3, 96, 0.14)
    weather(s, 0.05, 50, 20)
    for k in range(6):
        x = round(k * size / 6) + 85
        dim(s, x + 37, 12, 10, 21, 0.62)
        arch(s, x, 11, 42, 6, 13, lead, rough=140, height=4)
        box(s, x - 36, 11, 72, 21, (160, 151, 130), height=3)
        dim(s, x - 36, 12, 72, 1, 0.66)
        for i in range(2):
            pane(s, x - 27 + i * 28, 14, 25, 15, 0.5, 0.9, 0.3, 0.35)
            box(s, x - 27 + i * 28, 20, 25, 1, (150, 144, 128), light=0)
        box(s, x - 40, 30, 80, 2, (170, 160, 138), height=4)
    moulding(s, 0, (1.10, 0.98, 0.70), lead)
    moulding(s, 33, (1.12, 0.92, 0.66), (128, 126, 120))
    runs(s, 40, (48, 50, 52), 0.08, 0.5, 0.35, 4, 0.5)

    s = sheet.strip("slate", 16, slate, rough=160, spec=110, grain=0.02)
    courses(s, 1, 16, 3, 96, 0.15)
    weather(s, 0.07, 50, 12)
    blots(s, (84, 86, 70), 1.4, 0.45, 26, 8)
    dim(s, 0, 0, size, 1, 1.5)

    s = sheet.strip("lead", 12, lead, rough=150, spec=110, metal=20, grain=0.02)
    weather(s, 0.07, 44, 10)
    blots(s, (142, 143, 140), 1.2, 0.5, 30, 10)
    runs(s, 70, (78, 80, 80), 0, 0.5, 0.45, 5, 0.9)
    seams(s, 24, 5)

    s = sheet.strip("tile", 16, (124, 73, 54), rough=195, grain=0.03)
    courses(s, 1, 16, 3, 128, 0.15)
    s.colour *= (1 + 0.14 * np.cos(2 * np.pi * 128 * across / size))[None, :, None]
    weather(s, 0.07, 50, 12)
    blots(s, (84, 74, 58), 1.1, 0.5, 30, 8)
    dim(s, 0, 0, size, 1, 1.15)

    # Machines on the roof: sixteen pictures, 64 texels wide.
    s = sheet.strip("plant", 24, (136, 138, 134), rough=130, spec=115, metal=30, grain=0.015)
    for k in range(16):
        x, kind, tone = k * 64, k // 4, rng.uniform(0.90, 1.08)
        dim(s, x, 0, 64, 24, tone)
        if kind == 0:
            box(s, x + 4, 3, 40, 18, (96, 99, 97), height=-1)
            spot(s, x + 24, 12, 18, 8.5, dark, height=-2)
            for i in range(3):
                spot(s, x + 24, 12, 16 - i * 5, 7.6 - i * 2.4, (138, 141, 137), inner=1 - 0.7 / (7.6 - i * 2.4), height=0)
            spot(s, x + 24, 12, 4, 2, (150, 152, 148), height=1)
            for y in range(4, 20, 3):
                box(s, x + 48, y, 11, 1, (62, 63, 62), height=-1)
        elif kind == 1:
            box(s, x + 4, 3, 56, 18, (74, 76, 75), height=-2)
            for y in range(4, 21, 2):
                box(s, x + 4, y, 56, 1, (146, 148, 144), height=0)
            box(s, x + 31, 3, 2, 18, (128, 130, 126), height=1)
        elif kind == 2:
            s.colour[:, x:x + 64] *= np.interp(np.arange(24), (0, 6, 14, 23), (0.95, 1.20, 0.95, 0.55))[:, None, None]
            for a in (0, 32):
                box(s, x + a, 0, 4, 24, (116, 118, 114), height=2)
                dim(s, x + a + 4, 0, 2, 24, 0.72)
        else:
            s.colour[:, x:x + 64] *= np.array((0.98, 0.92, 0.80)) if k % 2 else np.array((0.78, 0.86, 0.80))
            box(s, x + 6, 4, 24, 16, (112, 112, 104) if k % 2 else (92, 102, 96), height=1)
            box(s, x + 34, 4, 24, 16, (112, 112, 104) if k % 2 else (92, 102, 96), height=1)
            box(s, x + 26, 11, 2, 3, (180, 178, 168), height=2)
        dim(s, x, 0, 64, 1, 1.18)
        dim(s, x, 22, 64, 2, 0.68)
        dim(s, x, 0, 1, 24, 0.6)
    runs(s, 60, (104, 74, 54), 0.1, 0.5, 0.45, 2, 0.6)

    # Railings: dark behind, because the sheet has no holes.
    s = sheet.strip("parapet", 14, (58, 60, 60), rough=190, grain=0.02)
    for k in range(64):
        box(s, k * 16, 0, 3, 7, (34, 35, 36), rough=130, height=1)
    box(s, 0, 0, size, 1, (104, 106, 104), rough=120, height=2)
    box(s, 0, 3, size, 1, (40, 41, 42), rough=130, height=1)
    s.rect(0, 6 / 14, 1, 1, (142, 133, 114), 180, height=2)
    dim(s, 0, 6, size, 1, 1.18)
    dim(s, 0, 8, size, 1, 0.68)
    for k in range(16):
        box(s, k * 64, 6, 12, 8, (152, 143, 122), height=3)
        dim(s, k * 64 + 12, 7, 3, 7, 0.72)
    runs(s, 40, soot, 0.6, 0.1, 0.35, 4, 0.4)

    s = sheet.strip("balcony", 14, (54, 52, 49), rough=190, grain=0.02)
    for k in range(128):
        box(s, k * 8, 2, 3, 10, (22, 23, 24) if k % 8 else (34, 35, 36), rough=120, metal=40, height=1)
        box(s, k * 8 - 1, 6, 5, 2, (30, 31, 32), rough=120, height=2)
    box(s, 0, 0, size, 2, (72, 73, 72), rough=100, metal=60, height=2)
    box(s, 0, 12, size, 2, (46, 47, 47), rough=120, metal=40, height=2)

    s = sheet.strip("neon", 8, dark, rough=80, spec=130)
    for k, colour in enumerate(((206, 44, 40), (212, 104, 36), (206, 174, 62), (60, 164, 84), (48, 158, 160), (58, 92, 196), (150, 66, 176), (206, 210, 208))):
        box(s, k * 128, 0, 128, 8, np.array(colour) * 0.62, light=60)
        box(s, k * 128, 2, 128, 4, colour, light=170, height=1)

    s = sheet.strip("canopy", 12, (116, 134, 138), rough=50, spec=138, grain=0.01)
    s.light[:] = 85
    for k in range(32):
        dim(s, k * 32, 0, 32, 12, rng.uniform(0.82, 1.14))
        box(s, k * 32, 0, 4, 12, (92, 95, 94), rough=110, metal=60, light=0, height=2)
    for y, h in ((0, 1), (6, 1), (10, 2)):
        box(s, 0, y, size, h, (98, 101, 100), rough=110, metal=60, light=0, height=2)
    blots(s, (86, 86, 72), 1.3, 0.5, 24, 6)

    # Round pictures, 64 texels wide.
    s = sheet.strip("discs", 32, (104, 100, 92), rough=170, grain=0.02)
    petals = ((168, 62, 58), (188, 160, 70), (172, 160, 158), (134, 84, 142))
    for k in range(16):
        x, kind, y = k * 64 + 32, k % 8, 16
        if kind < 2:
            face, mark = ((214, 208, 190), (34, 33, 32)) if kind == 0 else ((38, 44, 50), (196, 166, 96))
            spot(s, x, y, 30, 15, mark if kind else (84, 72, 52), rough=100, metal=80, height=2)
            spot(s, x, y, 26, 13, face, rough=90, metal=0, light=150 if kind == 0 else 35, height=0)
            for i in range(12):
                a, inner = 2 * math.pi * i / 12, 0.70 if i % 3 == 0 else 0.80
                line(s, x + 25 * inner * math.sin(a), y - 12.5 * inner * math.cos(a), x + 23.5 * math.sin(a), y - 11.7 * math.cos(a), 1.6 if i % 3 == 0 else 1.0, mark, light=0)
            for turn, long, wide in ((-1.05, 0.48, 2.0), (0.95, 0.74, 1.4)):
                line(s, x, y, x + 25 * long * math.sin(turn), y - 12.5 * long * math.cos(turn), wide, mark, light=0)
        elif kind == 2:
            spot(s, x, y, 30, 15, (140, 142, 138), rough=120, metal=60, height=2)
            spot(s, x, y, 26, 13, dark, height=-2)
            for i in range(5):
                a = 2 * math.pi * i / 5
                line(s, x, y, x + 21 * math.cos(a), y + 10.5 * math.sin(a), 3.2, (98, 100, 98), height=-1)
            for f in (0.45, 0.72):
                spot(s, x, y, 26 * f, 13 * f, (150, 152, 148), inner=1 - 0.7 / (13 * f), height=1)
            spot(s, x, y, 5, 2.5, (128, 130, 126), height=1)
        elif kind == 3:
            spot(s, x, y, 30, 15, (168, 158, 136), height=2)
            spot(s, x, y, 23, 11.5, (64, 78, 86), rough=45, spec=135, light=160, height=-2)
            for a, b in ((22, 0), (0, 11)):
                line(s, x - a, y - b, x + a, y + b, 1.6, (150, 142, 124), light=0, height=0)
        elif kind == 4:
            for i in range(5):
                f = 1 - i * 0.18
                spot(s, x, y, 30 * f, 15 * f, np.array((164, 164, 156)) * (1.04 - 0.07 * i), rough=130, height=2 - i)
            line(s, x - 16, y + 8, x, y, 1.4, (84, 84, 80), height=2)
            spot(s, x, y, 4, 2, (62, 62, 60), height=3)
        elif kind == 5:
            spot(s, x, y, 30, 15, (150, 141, 121), height=2)
            for f, tone in ((0.86, 1.0), (0.62, 1.22), (0.54, 1.02), (0.34, 1.35), (0.26, 1.15)):
                spot(s, x, y, 30 * f, 15 * f, np.array((56, 90, 98)) * tone, rough=30, spec=140, height=0)
            spot(s, x, y, 5, 2.5, (206, 214, 214), light=60, height=2)
        elif kind == 6:
            spot(s, x, y, 30, 15, (136, 128, 110), height=2)
            for f, colour in ((0.88, (62, 78, 42)), (0.80, petals[k // 8]), (0.55, (62, 78, 42)), (0.45, petals[k // 8 + 2])):
                spot(s, x, y, 30 * f, 15 * f, colour, rough=215, height=1)
        else:
            spot(s, x, y, 30, 15, (88, 84, 79), rough=140, metal=70, height=1)
            for f in (0.82, 0.56, 0.30):
                spot(s, x, y, 30 * f, 15 * f, (58, 55, 52), inner=1 - 1.0 / (15 * f), height=-1)

    s = sheet.strip("fountain", 8, (142, 160, 166), rough=60, spec=130, grain=0.04)
    fall = noise(s, 5, 60)
    s.colour *= np.clip(1 + 0.18 * fall, 0.6, 1.4)[..., None]
    put(s, np.clip(noise(s, 6, 8) - 0.8, 0, 1) * 0.8, (212, 220, 220))
    s.light[:] = 40
    s.height[:] = fall

    s = sheet.strip("flowers", 10, (58, 72, 38), rough=220, spec=60, grain=0.10)
    for k in range(8):
        n = 260
        xs, ys = rng.integers(k * 128, (k + 1) * 128, n), rng.integers(0, 10, n)
        for x, y in zip(xs, ys):
            box(s, x, y, 3, 1, np.array(petals[k % 4]) * rng.uniform(0.75, 1.12), height=1)

    s = sheet.strip("asphalt", 24, (82, 81, 79), rough=210, grain=0.05)
    weather(s, 0.06, 70, 16)
    blots(s, (62, 61, 60), 1.3, 0.6, 40, 8)
    for x, w in ((180, 90), (520, 60), (800, 110)):
        dim(s, x, 14, w, 6, 0.82)
    s.rect(0, 0, 1, 2 / 24, (146, 140, 127), 190, height=2)
    for k in range(32):
        dim(s, k * 32, 0, 1, 2, 0.7)
        box(s, k * 32, 3, 3, 9, (158, 156, 146))
        blots_at = rng.integers(8, 20)
        dim(s, k * 32 + blots_at, 6, 8, 3, 0.78)
    dim(s, 0, 2, size, 1, 0.66)
    for k in range(16):
        box(s, k * 64 + 8, 18, 30, 1, (168, 166, 154))

    s = sheet.strip("traffic", 20, dark, rough=90, spec=130, grain=0.01)
    for k in range(8):
        x, colour = k * 128, np.array(((142, 52, 44), (182, 170, 138), (66, 98, 78), (70, 98, 122))[k % 4], float)
        box(s, x, 0, 128, 10, colour * 0.72 + 52, rough=130)
        s.colour[0:10, x:x + 128] *= np.interp(np.arange(10), (0, 2, 7, 9), (0.78, 1.05, 1.05, 0.78))[:, None, None]
        for i in range(1, 6):
            dim(s, x + i * 21, 0, 1, 10, 0.80)
        for a in (24, 84) if k < 4 else (56,):
            box(s, x + a, 3, 18, 4, (148, 148, 142), height=2)
            dim(s, x + a, 7, 18, 1, 0.6)
        if k >= 4:  # tram: current collector
            line(s, x + 30, 5, x + 100, 5, 1.4, (52, 52, 50), height=3)
        box(s, x, 10, 128, 10, colour, rough=80, height=0)
        box(s, x, 11, 128, 4, dark, rough=45, spec=138, light=0)
        for i in range(9):
            box(s, x + 4 + i * 14, 11, 11, 4, np.array((78, 92, 98)) * rng.uniform(0.85, 1.2), rough=42, spec=138, light=150, height=-1)
        for i in (1, 7):
            box(s, x + 4 + i * 14, 11, 11, 8, (92, 100, 100), rough=60, light=130, height=-1)
            box(s, x + 9 + i * 14, 11, 1, 8, dark, light=0)
        box(s, x, 16, 128, 1, colour * 0.4 + 105)
        box(s, x, 19, 128, 1, (40, 39, 38))

    s = sheet.strip("leaves", 10, (66, 82, 42), rough=215, spec=60, grain=0.10)
    clump = noise(s, 14, 5) + 0.6 * noise(s, 5, 3)
    s.colour *= np.clip(1 + 0.20 * clump, 0.5, 1.7)[..., None] * np.linspace(1.18, 0.72, 10)[:, None, None]
    s.height[:] = clump

    s = sheet.strip("scaffold", 20, (70, 76, 70), rough=205, grain=0.05)
    weather(s, 0.10, 30, 16)  # netting
    for k in range(32):
        if k % 5 == 3:
            line(s, k * 32, 17, k * 32 + 32, 4, 1.6, (142, 140, 132), rough=120, metal=60, height=1)
        box(s, k * 32, 0, 3, 20, (156, 154, 146), rough=110, metal=80, height=2)
        dim(s, k * 32 + 3, 0, 2, 20, 0.60)
    for y, h, colour in ((8, 1, (150, 148, 140)), (13, 1, (150, 148, 140)), (17, 3, (134, 110, 76))):
        box(s, 0, y, size, h, colour, height=2)
    dim(s, 0, 0, size, 2, 0.60)
    for k in range(32):
        dim(s, k * 32 + 14, 17, 1, 3, 0.6)

    s = sheet.strip("cornice", 8, limestone, grain=0.02)
    moulding(s, 0, (1.24, 1.12, 0.98, 1.10, 0.52, 0.52, 0.96, 0.62), limestone)
    for k in range(128):
        box(s, k * 8, 4, 5, 2, (152, 142, 120), height=2)
    runs(s, 50, soot, 0, 0.3, 0.35, 4, 0.7)

    # Nothing outside 0..255 before the smaller copies are averaged.
    np.clip(sheet.colour, 0, 255, out=sheet.colour)
    return sheet


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def grow(points, d):
    """Move the sides of an anticlockwise outline outwards by d."""
    out = []
    for i, p in enumerate(points):
        a, b = points[i - 1], points[(i + 1) % len(points)]
        normals = []
        for q, r in ((a, p), (p, b)):
            length = math.dist(q, r)
            normals.append(((r[1] - q[1]) / length, (q[0] - r[0]) / length))
        (ax, ay), (bx, by) = normals
        k = d / (1 + ax * bx + ay * by)
        out.append((p[0] + (ax + bx) * k, p[1] + (ay + by) * k))
    return out


class Town(kit.Part):
    """A Part that knows its level of detail and builds whole blocks."""

    def __init__(self, sheet, level):
        super().__init__(sheet)
        self.level = level

    def walls(self, outline, z0, z1, strip, storeys=1, seed=0, rows=(0.0, 1.0), skip=None):
        """Every storey is shifted by a few bays, so lit windows do not line up. skip: a hidden side."""
        density, bays = SCALE.get(strip, (1.0, 1000))
        if self.level == 2:
            storeys = math.ceil(storeys / (6 if storeys < 12 else 12))
        elif self.level == 1 and storeys > 2:
            storeys = math.ceil(storeys / (2 if storeys < 12 else 3))
        step = (z1 - z0) / storeys
        for i, a in enumerate(outline):
            b = outline[(i + 1) % len(outline)]
            if i == skip:
                continue
            repeat = max(1, round(math.dist(a, b) * density * bays)) / bays
            for k in range(storeys):
                low, high = z0 + k * step, z0 + (k + 1) * step
                shift = ((k * 5 + i * 3 + seed) % bays) / bays
                self.quad([(*a, low), (*b, low), (*b, high), (*a, high)], strip, repeat, shift, rows)

    def lid(self, outline, z, strip, up=True):
        """Level face over any outline without inward corners."""
        ys = [p[1] for p in outline]
        low, deep = min(ys), max(ys) - min(ys)
        order = outline if up else outline[::-1]
        self.face([(*p, z) for p in order], [self.sheet.uv(strip, p[0] * 0.6, 0.05 + 0.9 * (p[1] - low) / deep) for p in order])

    def ring(self, outer, inner, z, strip, up=True):
        for i in range(len(outer)):
            j = (i + 1) % len(outer)
            quad = [(*outer[i], z), (*outer[j], z), (*inner[j], z), (*inner[i], z)]
            self.quad(quad if up else [quad[1], quad[0], quad[3], quad[2]], strip, 0.3)

    def top(self, outline, z, lip=0.010, high=0.030, edge="concrete", roof="roof"):
        """Parapet with a roof sunk behind it."""
        if self.level == 2:
            return self.lid(outline, z, roof)
        outer, inner = grow(outline, lip), grow(outline, -0.011)
        self.walls(outer, z, z + high, edge)
        self.ring(outer, inner, z + high, edge)
        floor = z + high
        if self.level == 0:
            floor -= 0.022
            self.ring(outer, outline, z, edge, up=False)
            for i in range(len(inner)):
                a, b = inner[(i + 1) % len(inner)], inner[i]
                self.quad([(*a, floor), (*b, floor), (*b, z + high), (*a, z + high)], edge, 0.3)
        self.lid(inner, floor, roof)

    def box(self, x0, y0, x1, y1, z0, z1, strip, top=None, storeys=1, bottom=False, seed=0):
        outline = rect(x0, y0, x1, y1)
        self.walls(outline, z0, z1, strip, storeys, seed)
        if top:
            self.lid(outline, z1, top)
        if bottom:
            self.lid(outline, z0, strip, up=False)

    @staticmethod
    def cuts(a, b, step=0.25):
        """a, b and the grid lines between them: where kit.split_ground cuts low faces."""
        first, last = math.floor(a / step + 0.05) + 1, math.ceil(b / step - 0.05) - 1
        return [a] + [k * step for k in range(first, last + 1)] + [b]

    def slab(self, x0, y0, x1, y1, z, strip, step=0.125, rows=(0.0, 1.0), edge="concrete"):
        """Ground surface with a skirt, cut so that both follow the terrain together."""
        xs, ys = self.cuts(x0, x1), self.cuts(y0, y1, 0.25 if self.level else step)
        for j, (c, d) in enumerate(zip(ys, ys[1:])):
            for a, b in zip(xs, xs[1:]):
                self.quad([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], strip, (b - a) * 0.6, a * 0.6 + j * 0.375, rows)
        if self.level:
            return self.walls(rect(x0, y0, x1, y1), -0.12, z, edge)
        ys = self.cuts(y0, y1)
        for line in ([(x, y0) for x in xs], [(x1, y) for y in ys], [(x, y1) for x in xs[::-1]], [(x0, y) for y in ys[::-1]]):
            for a, b in zip(line, line[1:]):
                self.wall(a, b, -0.12, z, edge, 0.25)
    def lawn(self, x0, y0, x1, y1, z=0.03):
        self.slab(x0, y0, x1, y1, z, "grass", rows=(0.04, 0.46))

    def block(self, outline, storeys, height, strip, base="shop", low=0.105, seed=0, roof="roof", edge="concrete", lip=0.012):
        """Ground floor, upper floors and roof. Returns the height of the walls."""
        if self.level == 2 and storeys > 1:
            top = low + storeys * height
            self.walls(outline, -0.12, top, strip, storeys, seed)
            self.top(outline, top, roof=roof)
            return top
        if self.level == 0:
            self.walls(outline, -0.12, 0.0, "plain")
        self.walls(outline, 0.0 if self.level == 0 else -0.12, low, base, seed=seed)
        z = low + storeys * height
        if storeys:
            self.walls(outline, low, z, strip, storeys, seed)
        self.top(outline, z, lip, edge=edge, roof=roof)
        return z

    def fins(self, a, b, z0, z1, count, deep, wide, strip="metal", ends=False):
        """Thin uprights standing out from the wall a-b (a on the left, seen from outside)."""
        if self.level == 1:
            count = max(2, count // 2)
        length = math.dist(a, b)
        ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
        nx, ny = uy * deep, -ux * deep
        for k in range(0 if ends else 1, count + 1 if ends else count):
            cx, cy = a[0] + (b[0] - a[0]) * k / count, a[1] + (b[1] - a[1]) * k / count
            left, right = (cx - ux * wide / 2, cy - uy * wide / 2), (cx + ux * wide / 2, cy + uy * wide / 2)
            lo, ro = (left[0] + nx, left[1] + ny), (right[0] + nx, right[1] + ny)
            for p, q in ((left, lo), (lo, ro), (ro, right)):
                self.quad([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], strip, 0.05)
            if self.level == 0:
                self.quad([(*lo, z1), (*ro, z1), (*right, z1), (*left, z1)], strip, 0.05)

    def pyramid(self, outline, z0, z1, strip, repeat=0.6):
        cx, cy = (sum(p[i] for p in outline) / len(outline) for i in (0, 1))
        for i, a in enumerate(outline):
            b = outline[(i + 1) % len(outline)]
            uv = self.sheet.uv
            self.face([(*a, z0), (*b, z0), (cx, cy, z1)], [uv(strip, 0, 1), uv(strip, repeat, 1), uv(strip, repeat / 2, 0)])

    def hip(self, x0, y0, x1, y1, z0, z1, inset, strip):
        """Sloping roof with a flat crown."""
        low, high = rect(x0, y0, x1, y1), rect(x0 + inset, y0 + inset, x1 - inset, y1 - inset)
        uv = self.sheet.uv
        for i in range(4):
            j = (i + 1) % 4
            long = math.dist(low[i], low[j])
            self.face([(*low[i], z0), (*low[j], z0), (*high[j], z1), (*high[i], z1)],
                      [uv(strip, 0, 1), uv(strip, long, 1), uv(strip, long - inset, 0), uv(strip, inset, 0)])
        self.lid(high, z1, strip)

    def barrel(self, x0, y0, x1, y1, z, rise, strip, wall):
        """Curved roof whose ridge runs along x."""
        n = (8, 6, 3)[self.level]
        half, mid = (y1 - y0) / 2, (y0 + y1) / 2
        arc = [(mid - half * math.cos(math.pi * k / n), z + rise * math.sin(math.pi * k / n)) for k in range(n + 1)]
        for (ya, za), (yb, zb) in zip(arc, arc[1:]):
            self.quad([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], strip, x1 - x0)
        for x, points in ((x0, arc), (x1, arc[::-1])):
            self.face([(x, y, h) for y, h in points], [self.sheet.uv(wall, y, 1 - (h - z) / rise) for y, h in points])

    def dome(self, x, y, z, r, strip, rise=1.0, sides=12):
        sides, bands = ((sides, 4), (8, 2), (6, 1))[self.level]
        for k in range(bands):
            a0, a1 = math.pi / 2 * k / bands, math.pi / 2 * (k + 1) / bands
            r1 = r * math.cos(a1)
            if k == bands - 1:
                ring = [(x + r * math.cos(a0) * math.cos(2 * math.pi * i / sides), y + r * math.cos(a0) * math.sin(2 * math.pi * i / sides)) for i in range(sides)]
                self.pyramid(ring, z + r * rise * math.sin(a0), z + r * rise, strip, 1 / sides)
            else:
                self.cylinder(x, y, z + r * rise * math.sin(a0), z + r * rise * math.sin(a1), r * math.cos(a0), r1, sides, strip)

    def tree(self, x, y, size=0.05, ground=0.012):
        if self.level == 2:
            return
        sides = 6 - 2 * self.level
        turn = (x * 7 + y * 13) % 1
        z = ground + size * 1.3
        # Height, radius and shade of each ring of the crown, bottom to top.
        rings = [(z - size * 0.7, 0, 0.98), (z, size, 0.85), (z + size * 0.75, size * 0.72, 0.66), (z + size * 1.15, 0, 0.55)]
        if self.level:
            rings = [rings[1], rings[3]]
        for (za, ra, ta), (zb, rb, tb) in zip(rings, rings[1:]):
            for i in range(sides):
                corners = [(za, ra, i, ta), (za, ra, i + 1, ta), (zb, rb, i + 1, tb), (zb, rb, i, tb)]
                if not ra:
                    del corners[1]
                elif not rb:
                    del corners[3]
                self.face([(x + r * math.cos(turn + 2 * math.pi * k / sides), y + r * math.sin(turn + 2 * math.pi * k / sides), h) for h, r, k, t in corners],
                          [self.sheet.uv("grass", turn + k / sides, t) for h, r, k, t in corners])
        if self.level == 0:
            self.cylinder(x, y, ground - 0.01, z - size * 0.5, 0.007, 0.006, 3, "roof", 0.02)

    def pool(self, x, y, r, z=0.05, sides=16):
        """Round stone basin with water."""
        sides = (sides, 10, 5)[self.level]
        self.cylinder(x, y, 0.0, z, r, r, sides, "plain", 1)
        if self.level == 2:
            return self.lid(self.circle(x, y, r, sides), z, "water")
        outer, inner = self.circle(x, y, r, sides), self.circle(x, y, r - 0.022, sides)
        self.ring(outer, inner, z, "concrete")
        if self.level == 0:
            for i in range(sides):
                a, b = inner[(i + 1) % sides], inner[i]
                self.quad([(*a, z - 0.015), (*b, z - 0.015), (*b, z), (*a, z)], "concrete", 0.1)
        self.lid(inner, z - (0.015 if self.level == 0 else 0), "water")

    @staticmethod
    def circle(x, y, r, sides):
        return [(x + r * math.cos(2 * math.pi * k / sides), y + r * math.sin(2 * math.pi * k / sides)) for k in range(sides)]


# Buildings shared by the two centres. (x, y) is the corner nearest the front left.

def cinema(p, x, y):
    """Faces the square on its right: a tall stone front with a lit canopy, a curved hall behind."""
    L = p.level
    p.walls(rect(x, y, x + 0.36, y + 0.44), -0.12, 0.27, "brick", rows=(0.0, 0.11))
    p.barrel(x, y, x + 0.36, y + 0.44, 0.27, 0.12, "metal", "plain")
    front = rect(x + 0.36, y - 0.02, x + 0.46, y + 0.46)
    p.block(front, 4, 0.085, "plain", seed=2)
    face = x + 0.46
    p.box(face, y + 0.03, face + 0.09, y + 0.41, 0.105, 0.145, "sign", "roof", bottom=L < 2)
    if L < 2:
        p.fins((face, y), (face, y + 0.44), 0.16, 0.42, 6, 0.018, 0.022, "concrete")
        p.box(face, y - 0.015, face + 0.06, y + 0.012, 0.16, 0.56, "sign", "sign", bottom=True)


def store(p, x, y, wide=0.44, deep=0.62):
    """Department store: banded floors that turn the corner on a curve."""
    L = p.level
    r, n = 0.17, (6, 4, 1)[L]
    curve = [(x + r - r * math.sin(a), y + r - r * math.cos(a)) for a in (math.pi / 2 * k / n for k in range(n, -1, -1))]
    outline = curve + [(x + wide, y), (x + wide, y + deep), (x, y + deep)]
    z = p.block(outline, 4, 0.1, "ribbon", seed=1)
    if L < 2:
        canopy = grow(outline, 0.04)
        p.walls(canopy, 0.1, 0.115, "metal")
        p.ring(canopy, outline, 0.115, "metal")
        if L == 0:
            p.ring(canopy, outline, 0.1, "metal", up=False)
    p.cylinder(x + r, y + r, z, z + 0.15, 0.12, 0.12, (12, 8, 4)[L], "curtain", 1)
    p.lid(p.circle(x + r, y + r, 0.12, (12, 8, 4)[L]), z + 0.15, "copper")
    if L == 0:
        p.beam((x + r, y + r, z + 0.15), (x + r, y + r, z + 0.32), 0.012, "metal")
        p.box(x + 0.26, y + 0.36, x + 0.38, y + 0.52, z, z + 0.07, "concrete", "roof")


def offices(p, x0, y0, x1, y1, storeys=5, strip="stone", copper=True, seed=0, height=0.1):
    """Mid-rise block with a set-back top floor."""
    z = p.block(rect(x0, y0, x1, y1), storeys, height, strip, seed=seed, lip=0.018)
    d = 0.045
    if copper:
        p.hip(x0 + d, y0 + d, x1 - d, y1 - d, z, z + 0.09, 0.05, "copper")
    elif p.level < 2:
        p.box(x0 + d, y0 + d, x1 - d, y1 - d, z, z + 0.075, "ribbon", "roof")
        if p.level == 0:
            p.box(x0 + 0.08, y0 + 0.08, x0 + 0.16, y0 + 0.17, z + 0.075, z + 0.12, "metal", "concrete")
    return z


def monument(p, x, y, high=0.46):
    L = p.level
    p.pool(x, y, 0.19)
    p.box(x - 0.055, y - 0.055, x + 0.055, y + 0.055, 0.0, 0.10, "plain", "concrete")
    p.cylinder(x, y, 0.10, high, 0.044, 0.024, 4, "plain", 0.3, rows=1 if L else 3)
    if L < 2:
        p.dome(x, y, high, 0.036, "copper", 1.3, 8)
    p.lid(p.circle(x, y, 0.036, 6), high, "copper", up=False) if L < 2 else p.lid(p.circle(x, y, 0.024, 4), high, "copper")


def mast(p, x, y, high, r=0.075):
    """Three-legged lattice mast."""
    L = p.level
    if L == 2:
        return p.cylinder(x, y, 0.0, high, r * 0.7, 0.008, 3, "mast", 0.1, rows=3)
    levels = 7 if L == 0 else 4

    def spot(k, leg):
        a = 2 * math.pi * leg / 3 + 0.4
        s = r * (1 - 0.9 * k / levels)
        return x + s * math.cos(a), y + s * math.sin(a), high * 0.88 * k / levels

    for k in range(levels):
        for leg in range(3):
            p.beam(spot(k, leg), spot(k + 1, leg), 0.011, "mast", 0.1)
            if L == 0:
                p.beam(spot(k, leg), spot(k + 1, (leg + 1) % 3), 0.006, "metal", 0.1)
    p.beam((x, y, high * 0.86), (x, y, high), 0.010, "mast", 0.1)


MINISTRY_SCALE = 1.8


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/cwp_offices"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    beacon = {"locators": {"locator": (0, 0, 3.55)}, "attach": {"locator": "vfx_entity_skyscraper_light"}}
    models = {
        "cwp_centre_01": (kit.model("centre"), 1.4, {}),
        "cwp_centre_tower_01": (kit.model("centre_tower"), 1.4, beacon),
        "cwp_office_slab_01": (kit.model("office_slab"), 1.4, {}),
        "cwp_office_government_01": (kit.model("office_government"), 1.2, {}),
        "cwp_office_campus_01": (kit.model("office_campus"), 1.4, {}),
        "cwp_town_block_01": (kit.model("town_block_01"), 0.8, {}),
        "cwp_town_block_02": (kit.model("town_block_02"), 0.8, {}),
    }
    usual = kit.BUILDING
    for name, (build, world, more) in models.items():
        if not kit.wanted(name):
            continue
        # Like vanilla's, a city centre is never wholly dark at night.
        kit.BUILDING = usual.replace(' "EMISSIVE_NIGHT_RANDOM"', '') if "centre" in name else usual
        lods = [build(sheet, i) for i in range(3)]
        if "government" in name:  # drawn on one cell, shown on two like vanilla's
            for obj in lods[0] + lods[1] + lods[2]:
                obj.data.transform(Matrix.Scale(MINISTRY_SCALE, 4))
                kit.split_ground(obj.data, lift=0)
        kit.publish(out, name, TEXTURE, lods, world_half=world, source="offices.py", **more)


if __name__ == "__main__":
    main()
