"""Port pieces: general cargo quay, container berth, shipyard slip and fishing quay.

    blender --background --factory-startup --python tools/3d/docks.py -- [OUT_DIR]

Original models and textures. Measured on vanilla's modular port pieces (african_port_docks_01
and its relatives), which these replace one for one:
  - a piece is a finger pier: its origin is the middle of the landward end, it runs out to sea
    along -y for 2.0 to 2.5 units and is 0.7 to 1.2 wide
  - the quay stands 0.08 above z = 0, the walls go 0.17 below; cranes reach 0.65
  - the mesh does not follow the terrain (no PDX_MESH_SNAP_VERTICES_TO_TERRAIN); floating
    parts are a shape of their own with SNAP_TO_WATER, waterline at z = 0
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np

import kit
import pdxblender

TEXTURE = "cwp_port_01"
QUAY = 0.08
DEEP = -0.30
BOXES = ("box_red", "box_blue", "box_green", "box_ochre", "box_grey")


def paint():
    """Paint the sheet: 1024 texels square, strips from top to bottom. s runs along, t from 0 (top) to 1 (bottom).

    Strips for panel(), whose pictures keep their shape:
      deck       concrete slabs, t across the quay; wheel tracks, oil, small bollards with shadows at both edges
      quay       quay wall: worn coping, rubber fenders, algae below the middle
      rail       two rails on sleepers in setts
      shed       iron warehouse wall, 5 bays: high windows, sliding door, wicket door, gutter and downpipe
      roof, roof_grey   corrugated roof, ridge at t = 0: skylights, patches, rust
      render     plastered wall, 24 cells: blank, door with lamp, window
      box_*      container sides, one container each tenth of s (red, blue, green, ochre, grey)
      ochre, green, steel   crane steel with rivets and joints; rungs of a ladder at s 0.82 to 0.98
      lattice    girder with diagonals on a dark ground
      hull, hull_blue, hull_red   ship's side: pale rail, rubbing strake, rust, red bottom
      house      white superstructure or cab: windows, a door at every fifth place
      plates     hull plating on the slip with weld seams and red lead
      timber     planks lying across the strip
      crate      20 wooden cases with battens
      lamp       lit at night;   dark   nearly black
    New strips. Those with a number hold that many separate pictures side by side: the picture k of n is
    quad(points, strip, 1 / n, k / n):
      iron       rusty corrugated iron
      brick      16 bays of brick wall with an arched window each, cornice at the top
      asphalt    patched asphalt with cracks and a pale edge line at t = 0.06
      glass      skylight or glazed wall: panes in bars, some lit at night
      hazard     slanted yellow and black stripes
      tyres      40 tyre fenders on a dark wall
      rope       laid rope, for hawsers and, on a flat cylinder, coils
      pallets    20 pallet loads: slats below, sacks and cartons above
      drums      64 oil drums seen from the side
      reels      32 cable reels seen from the side
      coal       heap of coal or ore
      stained    grey steel with water stains running down
      scaffold   tubes and planks on a dark ground, 32 fields
      cab        32 tall crane cab panes, faintly lit
      glow       blue-white light of welding, bright at night
      fish       32 stacks of fish boxes
      net        hanging net with floats along the top edge
      box_doors  20 container ends with door bars, colours in the order of BOXES
    """
    size = 1024
    sheet = kit.Sheet(size, seed=46)
    rng = sheet.rng
    across = np.arange(size)

    def noise(s, long, tall):
        """Soft noise that tiles; blots of about long x tall texels."""
        fx, fy = np.fft.fftfreq(size) * long, np.fft.fftfreq(s.pixels)[:, None] * tall
        n = np.fft.ifft2(np.fft.fft2(rng.normal(size=(s.pixels, size))) * np.exp(-9 * (fx ** 2 + fy ** 2))).real
        return n / n.std()

    def weather(s, amount, long=60, tall=16):
        s.colour *= np.clip(1 + amount * noise(s, long, tall), 0.5, 1.5)[..., None]

    def tint(s, mask, colour):
        s.colour += np.clip(mask, 0, 1)[..., None] * (np.array(colour, float) - s.colour)

    def blots(s, colour, level=1.2, strength=0.6, long=24, tall=12):
        tint(s, np.clip(noise(s, long, tall) + 0.45 * noise(s, 5, 4) - level, 0, 1) * strength, colour)

    def band(s, t0, t1, colour, strength=1.0):
        """Tint that grows from t0 to t1 and stays."""
        t = (np.arange(s.pixels) + 0.5) / s.pixels
        tint(s, np.repeat(np.clip((t - t0) / (t1 - t0), 0, 1)[:, None], size, 1) * strength, colour)

    def runs(s, count, colour, top=0.0, spread=0.3, strength=0.5, wide=3, long=0.6):
        """Streaks that run down and fade."""
        mask = np.zeros((s.pixels, size))
        for _ in range(count):
            a = int((top + rng.random() * spread) * s.pixels)
            n = max(int(rng.uniform(0.25, 1) * long * s.pixels), 2)
            fade = np.linspace(1, 0, n)[: s.pixels - a, None] * strength * rng.uniform(0.5, 1)
            cols = (rng.integers(size) + np.arange(rng.integers(1, wide + 1))) % size
            mask[a:a + len(fade), cols] = np.maximum(mask[a:a + len(fade), cols], fade)
        tint(s, mask, colour)

    def box(s, x, y, w, h, colour, **more):
        """Rectangle in texels."""
        s.rect(x / size, y / s.pixels, (x + w) / size, (y + h) / s.pixels, colour, **more)

    def dim(s, x, y, w, h, factor):
        s.shade(x / size, y / s.pixels, (x + w) / size, (y + h) / s.pixels, factor)

    def spot(s, x, y, rx, ry, colour, inner=0.0, height=None):
        """Ellipse or ring in texels, across the seam if need be."""
        d = np.hypot(((across + 0.5 - x + size / 2) % size - size / 2) / rx, (np.arange(s.pixels)[:, None] + 0.5 - y) / ry)
        mask = (d <= 1) & (d >= inner)
        s.colour[mask] = colour
        if height is not None:
            s.height[mask] = height

    def line(s, x0, y0, x1, y1, wide, colour, height=None):
        """Straight line in texels, across the seam if need be."""
        dx, dy = x1 - x0, y1 - y0
        px = (across + 0.5 - (x0 + x1) / 2 + size / 2) % size - size / 2 + dx / 2
        py = np.arange(s.pixels)[:, None] + 0.5 - y0
        f = np.clip((px * dx + py * dy) / (dx * dx + dy * dy), 0, 1)
        mask = np.hypot(px - f * dx, py - f * dy) <= wide / 2
        s.colour[mask] = colour
        if height is not None:
            s.height[mask] = height

    def ribs(s, count, depth=0.14, height=0.5, t0=0.0, t1=1.0):
        """Corrugation: count waves along the strip."""
        rows = slice(int(t0 * s.pixels), int(round(t1 * s.pixels)))
        wave = 2 * np.pi * count * (across + 0.5) / size
        s.colour[rows] *= (1 + depth * np.cos(wave))[None, :, None]
        s.height[rows] += height * np.sin(wave)

    def rivets(s, step, rows, tone=1.12):
        for y in rows:
            s.colour[y, ::step] *= tone
            s.colour[min(y + 1, s.pixels - 1), ::step] *= 0.88
            s.height[y, ::step] += 0.3

    rust, soot, weed = (112, 66, 42), (46, 43, 40), (62, 76, 46)

    s = sheet.strip("deck", 72, (122, 118, 109), rough=205, grain=0.05)
    for k in range(20):
        for i in range(2):
            s.shade(k / 20, i / 2, (k + 1) / 20, (i + 1) / 2, rng.uniform(0.90, 1.08))
    weather(s, 0.05, 90, 24)
    for t in (0.20, 0.28, 0.66, 0.74):  # wheel tracks
        s.shade(0, t, 1, t + 0.03, 0.92)
    blots(s, (70, 66, 60), 1.3, 0.5, 26, 14)
    blots(s, (58, 54, 50), 2.0, 0.8, 9, 7)
    for k in range(20):
        s.rect(k / 20, 0, k / 20 + 0.002, 1, (80, 77, 71), height=-1)
    s.rect(0, 0.49, 1, 0.51, (84, 81, 75), height=-1)
    for _ in range(9):  # cracks
        x, y = rng.integers(size), rng.uniform(4, 60)
        for _ in range(4):
            nx, ny = x + rng.uniform(5, 14), y + rng.uniform(-6, 6)
            line(s, x, y, nx, ny, 1, (88, 84, 77))
            x, y = nx, ny
    for k in range(10):
        for y in (5, 66):
            dim(s, k * 102.4 + 53, y - 1, 7, 3, 0.62)
            spot(s, k * 102.4 + 51, y, 2.2, 2.2, (54, 52, 50), height=1)

    s = sheet.strip("quay", 42, (112, 107, 98), rough=200, grain=0.05)
    weather(s, 0.07, 50, 10)
    for k in range(16):
        s.rect(k / 16 + 0.0155, 0.18, k / 16 + 0.0165, 1, (84, 80, 73), height=-1)
    s.rect(0, 0, 1, 0.16, (148, 140, 116), height=1)  # worn coping
    for k in range(32):
        s.shade(k / 32, 0, (k + 1) / 32, 0.16, rng.uniform(0.86, 1.08))
        s.shade(k / 32, 0, k / 32 + 0.001, 0.16, 0.7)
    s.shade(0, 0.16, 1, 0.26, 0.70)
    runs(s, 90, (70, 66, 58), 0.16, 0.1, 0.6, 5, 0.7)
    runs(s, 30, rust, 0.16, 0.1, 0.5, 3, 0.6)
    band(s, 0.52, 0.70, weed, 0.72)  # algae, then the wet foot
    band(s, 0.70, 0.95, (40, 44, 36), 0.7)
    blots(s, (142, 140, 124), 1.9, 0.5, 8, 5)
    for k in range(32):  # rubber fenders on chains
        x = k * 32 + 12
        dim(s, x + 9, 9, 4, 31, 0.62)
        box(s, x, 9, 9, 31, (44, 43, 42), rough=215, height=2)
        box(s, x + 2, 9, 2, 31, (66, 64, 62))
        for y in (16, 32):
            box(s, x, y, 9, 1, (92, 74, 60))
        line(s, x + 4, 9, x + 4, 5, 1, (74, 60, 50))

    s = sheet.strip("rail", 34, (104, 97, 88), rough=205, grain=0.07)
    weather(s, 0.08, 30, 10)
    for k in range(64):
        s.shade(k / 64 + 0.009, 0.06, k / 64 + 0.0115, 0.94, 0.7)
        s.rect(k / 64, 0.06, k / 64 + 0.009, 0.94, np.array((74, 63, 52)) * rng.uniform(0.85, 1.15))
    for t in (0.22, 0.70):
        s.rect(0, t - 0.03, 1, t + 0.12, (70, 56, 46))
        for k in range(64):
            s.rect(k / 64 + 0.002, t - 0.05, k / 64 + 0.007, t + 0.14, (86, 68, 54), height=0.5)
        s.rect(0, t, 1, t + 0.09, (150, 143, 135), 80, 135, 120, height=1)
        s.shade(0, t + 0.09, 1, t + 0.12, 0.6)

    s = sheet.strip("shed", 66, (106, 118, 110), rough=165)
    ribs(s, 128, 0.13, 0.45)
    for t in (0.34, 0.66):  # laps of the sheets
        s.shade(0, t, 1, t + 0.02, 0.8)
    weather(s, 0.06, 50, 30)
    runs(s, 60, rust, 0.05, 0.6, 0.55, 4, 0.5)
    blots(s, rust, 1.7, 0.5, 16, 14)
    band(s, 0.80, 0.94, (78, 74, 66), 0.45)
    s.rect(0, 0.94, 1, 1, (112, 107, 98), height=1)  # plinth
    for k in range(5):
        x = k * 204.8
        for i in range(2):
            s.window((x + 14 + i * 92) / size, 0.11, (x + 96 + i * 92) / size, 0.29, frame=(136, 140, 132), panes=8, lit=0.7, edge=0.002)
            dim(s, x + 14 + i * 92, 13, 82, 1, 0.6)
        box(s, x + 26, 26, 112, 2, (70, 68, 64), height=2)  # track of the sliding door
        box(s, x + 34, 28, 68, 38, (126, 97, 56), rough=150, height=-1)
        for i in range(17):
            dim(s, x + 34 + i * 4, 28, 1, 38, 0.80 if i % 8 else 0.55)
        for a, b in ((0, 34), (34, 68)):  # braced leaves
            for y in (28, 45, 62):
                box(s, x + 34 + a, y, 34, 3, (108, 82, 48), height=0)
            line(s, x + 36 + a, 61, x + 66 + a, 31, 2, (108, 82, 48))
        dim(s, x + 34, 28, 68, 3, 0.6)
        box(s, x + 150, 38, 18, 28, (62, 72, 78), rough=140, height=-1)  # wicket door
        box(s, x + 153, 41, 12, 8, (40, 48, 56), rough=50)
        dim(s, x + 150, 38, 18, 2, 0.6)
        s.window((x + 176) / size, 0.60, (x + 196) / size, 0.78, frame=(136, 140, 132), panes=2, lit=0.6, edge=0.002)
        for a, w in ((60, 14), (155, 8)):  # lamps over the doors
            box(s, x + a, 22, w, 3, (236, 220, 176), light=210)
        box(s, x + 202, 4, 3, 60, (84, 92, 88), height=1.5)  # downpipe
        dim(s, x + 199, 4, 2, 60, 0.7)
    s.rect(0, 0, 1, 0.045, (138, 142, 136), height=2)  # gutter
    s.shade(0, 0.045, 1, 0.09, 0.6)

    for name, colour in (("roof", (124, 90, 74)), ("roof_grey", (114, 120, 120))):
        s = sheet.strip(name, 42, colour, rough=190, grain=0.05)
        for k in range(32):
            for i in range(2):
                s.shade(k / 32, i / 2, (k + 1) / 32, (i + 1) / 2, rng.uniform(0.90, 1.08))
        for k in rng.permutation(32)[:7]:  # newer and older sheets
            i = rng.integers(2)
            s.rect(k / 32, i / 2, (k + 1) / 32, i / 2 + 0.5, np.array(colour) * rng.uniform(0.72, 1.0) + rng.uniform(0, 34))
        weather(s, 0.05, 40, 20)
        blots(s, rust, 1.2, 0.6, 20, 16)
        runs(s, 50, (72, 58, 48), 0.05, 0.6, 0.5, 4, 0.5)
        ribs(s, 128, 0.13, 0.45)
        s.shade(0, 0.49, 1, 0.52, 0.72)
        for k in range(10):
            x = k * 102.4 + 58
            dim(s, x - 2, 11, 35, 21, 0.68)
            box(s, x, 12, 31, 18, (150, 154, 150), rough=100, height=1)
            for i in range(3):
                box(s, x + 1 + i * 10, 13, 9, 16, np.array((116, 136, 144)) * rng.uniform(0.85, 1.2), rough=60, spec=130, light=70 if rng.random() < 0.6 else 0)
        s.rect(0, 0, 1, 0.07, np.array(colour) * 1.15, height=1)  # ridge cap
        s.shade(0, 0.07, 1, 0.10, 0.65)
        s.shade(0, 0.94, 1, 1, 0.75)

    s = sheet.strip("render", 54, (148, 144, 130), rough=185)
    weather(s, 0.06, 60, 26)
    blots(s, (124, 108, 92), 1.8, 0.7, 14, 10)  # plaster gone
    runs(s, 80, (96, 92, 82), 0.08, 0.5, 0.45, 4, 0.5)
    for k in range(24):
        x = k * size / 24
        if k % 3 == 0:
            box(s, x, 4, 2, 50, (110, 106, 97), height=1)
            dim(s, x + 2, 4, 2, 50, 0.85)
        elif k % 3 == 1:
            box(s, x + 7, 22, 30, 32, (126, 121, 109), height=0.5)
            box(s, x + 9, 24, 26, 30, (68, 84, 90), rough=140, height=-1.5)
            for i in range(2):
                box(s, x + 11 + i * 12, 26, 10, 10, (42, 52, 58), rough=60)
                box(s, x + 11 + i * 12, 39, 10, 12, (60, 75, 81))
            dim(s, x + 9, 24, 26, 2, 0.6)
            box(s, x + 5, 17, 34, 3, (104, 104, 98), height=2)  # porch
            dim(s, x + 5, 20, 34, 2, 0.65)
            box(s, x + 18, 13, 8, 3, (236, 220, 180), light=200)
        else:
            s.window((x + 7) / size, 0.20, (x + 37) / size, 0.48, panes=3, lit=0.7, edge=0.002)
            box(s, x + 5, 26, 34, 2, (168, 163, 148), height=1)
            dim(s, x + 5, 28, 34, 1, 0.65)
            box(s, x + 8, 19, 28, 1, (150, 148, 140))
    s.rect(0, 0, 1, 0.08, (116, 108, 96), height=1)
    s.shade(0, 0.08, 1, 0.12, 0.7)
    s.rect(0, 0.92, 1, 1, (104, 100, 92), height=0.5)
    band(s, 0.80, 0.92, (92, 86, 74), 0.4)

    paints = ((134, 72, 58), (76, 98, 120), (82, 108, 88), (152, 122, 70), (136, 136, 130))

    def corner_posts(s, step, colour):
        """Frame and corner castings of containers, one every step texels."""
        s.rect(0, 0, 1, 0.09, np.array(colour) * 1.12, height=1)
        s.shade(0, 0.09, 1, 0.14, 0.72)
        s.rect(0, 0.88, 1, 1, np.array(colour) * 0.62, height=1)
        for k in range(int(round(size / step))):
            x = k * step
            box(s, x, 0, 3, s.pixels, np.array(colour) * 0.86, height=1)
            for y in (0, s.pixels - 3):
                box(s, x, y, 4, 3, np.array(colour) * 0.55)

    for name, colour in zip(BOXES, paints):
        s = sheet.strip(name, 22, colour, rough=160)
        for k in range(10):
            s.shade(k / 10, 0, (k + 1) / 10, 1, rng.uniform(0.88, 1.10))
        ribs(s, 160, 0.17, 0.6, 0.1, 0.9)
        weather(s, 0.05, 40, 14)
        runs(s, 45, rust, 0.05, 0.4, 0.75, 3, 0.8)
        blots(s, rust, 1.7, 0.7, 10, 8)
        corner_posts(s, 102.4, colour)
        for k in range(10):  # pockets for the forklift
            for a in (36, 52):
                box(s, k * 102.4 + a, 20, 6, 2, (40, 38, 36))

    for name, colour in (("ochre", (166, 125, 56)), ("green", (92, 119, 102)), ("steel", (122, 134, 142))):
        s = sheet.strip(name, 18, colour, rough=140, spec=115, metal=20)
        weather(s, 0.05, 50, 10)
        s.shade(0, 0, 1, 0.12, 1.12)
        s.shade(0, 0.88, 1, 1, 0.82)
        blots(s, rust, 1.7, 0.8, 12, 6)
        runs(s, 26, rust, 0.1, 0.5, 0.6, 2, 0.6)
        if name != "steel":  # also used for flat roofs, where rivets would look like blots
            rivets(s, 8, (3, 14))
        for k in range(16):  # joints with cover plates
            box(s, k * 64, 0, 7, 18, np.array(colour) * 0.90, height=0.6)
            dim(s, k * 64 + 7, 0, 1, 18, 0.65)
            for y in (4, 9, 14):
                box(s, k * 64 + 2, y, 1, 1, np.array(colour) * 1.08)
                box(s, k * 64 + 5, y, 1, 1, np.array(colour) * 1.08)
        for k in range(20):
            box(s, 842 + k * 8, 5, 3, 8, np.array(colour) * 0.55)
            box(s, 842 + k * 8, 5, 2, 8, np.array(colour) * 1.2, height=1)

    s = sheet.strip("lattice", 26, (40, 39, 37), rough=160)
    for k in range(32):
        x, up = k * 32, k % 2
        line(s, x, 23 if up else 3, x + 32, 3 if up else 23, 3.4, (150, 114, 54), 1)
        box(s, x - 1, 3, 3, 20, (128, 97, 48), height=0.6)
    for k in range(32):
        for y in (2, 19):
            box(s, (k * 32 - 5) % size, y, 11, 5, (140, 106, 51), height=1)  # gusset plates
    s.rect(0, 0, 1, 0.16, (168, 128, 58), height=1.5)
    s.rect(0, 0.84, 1, 1, (150, 114, 54), height=1.5)
    s.shade(0, 0.16, 1, 0.21, 0.6)
    rivets(s, 8, (2, 23))
    runs(s, 40, rust, 0, 0.5, 0.5, 2, 0.6)

    for name, pixels, colour in (("hull", 28, (58, 64, 68)), ("hull_blue", 20, (66, 92, 112)), ("hull_red", 20, (128, 66, 52))):
        s = sheet.strip(name, pixels, colour, rough=160)
        line_at = 0.60 if pixels < 28 else 0.66
        for i in range(3):
            for k in range(24):
                x = (k + i % 2 / 2) / 24
                s.shade(x, i * 0.22, x + 1 / 24, (i + 1) * 0.22, rng.uniform(0.92, 1.08))
                s.shade(x, i * 0.22, x + 0.001, (i + 1) * 0.22, 0.75)
        weather(s, 0.06, 40, 10)
        s.rect(0, 0, 1, 0.12, (158, 154, 140), height=1)
        s.shade(0, 0.12, 1, 0.17, 0.65)
        s.rect(0, 0.34, 1, 0.38, np.array(colour) * 1.25, height=1.5)  # rubbing strake
        s.shade(0, 0.38, 1, 0.43, 0.7)
        s.rect(0, line_at, 1, 1, (92, 52, 44))
        s.rect(0, line_at, 1, line_at + 0.04, (150, 146, 134))
        runs(s, 60, rust, 0.10, 0.35, 0.8, 3, 0.5)
        runs(s, 24, (160, 156, 144), 0.12, 0.2, 0.35, 2, 0.4)
        band(s, line_at + 0.03, 0.95, (54, 58, 40), 0.55)

    s = sheet.strip("house", 34, (170, 166, 152), rough=160)
    weather(s, 0.04, 50, 16)
    for k in range(20):
        x = k * 51.2
        dim(s, x, 0, 1, 34, 0.8)
        if k % 5 == 4:
            box(s, x + 17, 8, 17, 25, (118, 112, 98), height=0.5)
            box(s, x + 18, 9, 15, 24, (112, 92, 68), rough=140, height=-1)
            box(s, x + 22, 12, 7, 6, (44, 52, 58), rough=50)
        else:
            s.window((x + 11) / size, 0.24, (x + 41) / size, 0.56, frame=(124, 120, 108), panes=2, lit=0.6, edge=0.002)
            box(s, x + 10, 7, 32, 1, (140, 136, 124), height=1)
    runs(s, 50, rust, 0.10, 0.6, 0.5, 2, 0.5)
    s.rect(0, 0, 1, 0.06, (142, 138, 126), height=1)
    s.shade(0, 0.06, 1, 0.12, 0.75)
    s.rect(0, 0.68, 1, 0.71, (186, 182, 168), height=1)
    band(s, 0.78, 1, (104, 98, 86), 0.55)

    s = sheet.strip("plates", 52, (128, 126, 118), rough=165, metal=20, grain=0.05)
    for i in range(4):  # shell of a hull on the slip: mill scale, patches of red lead, red bottom
        for k in range(20):
            x, y = (k + (i % 2) / 2) * 51.2, i * 13
            colour = (130, 74, 56) if i == 3 or rng.random() < 0.28 else (128, 126, 118)
            for a in {x, x - size}:
                if a < size and a + 51 > 0:
                    lo, hi = max(a, 0), min(a + 51.2, size)
                    box(s, lo, y, hi - lo, 13, np.array(colour) * rng.uniform(0.84, 1.12))
                    if a >= 0:
                        box(s, a, y, 2, 13, (150, 116, 92), height=0.8)  # weld with its primed edge
                        dim(s, a + 2, y, 2, 13, 0.72)
        box(s, 0, i * 13, size, 1, (152, 120, 96), height=0.8)
        dim(s, 0, i * 13 + 1, size, 1, 0.68)
    weather(s, 0.07, 26, 12)
    blots(s, (118, 72, 50), 1.3, 0.55, 18, 10)
    runs(s, 90, (96, 62, 46), 0, 0.8, 0.5, 3, 0.4)
    rivets(s, 6, (4, 17, 30, 43), 1.12)

    s = sheet.strip("timber", 22, (120, 98, 72), rough=205, grain=0.06)
    for k in range(64):
        s.shade(k / 64, 0, (k + 1) / 64, 1, rng.uniform(0.80, 1.15))
        for _ in range(3):
            s.shade(k / 64 + rng.uniform(0.002, 0.013), 0, k / 64 + 0.0135, rng.uniform(0.3, 1), 0.93)
        s.rect(k / 64, 0, k / 64 + 0.002, 1, (62, 50, 38), height=-1)
        for y in (3, 18):
            box(s, k * 16 + 7, y, 2, 1, (66, 56, 46))
    weather(s, 0.06, 50, 14)

    s = sheet.strip("crate", 28, (144, 116, 80), rough=200, grain=0.05)
    for k in range(20):
        x, tone = k * 51.2, rng.uniform(0.78, 1.12)
        s.shade(k / 20, 0, (k + 1) / 20, 1, tone)
        for y in (7, 14, 21):
            dim(s, x, y, 51, 1, 0.66)
        if k % 2:
            line(s, x + 6, 24, x + 46, 4, 3.5, np.array((122, 96, 66)) * tone, 1)
        for a in (2, 24, 46) if k % 2 == 0 else (2, 46):
            box(s, x + a, 0, 4, 28, np.array((124, 98, 67)) * tone, height=1)
            dim(s, x + a + 4, 3, 1, 22, 0.7)
            for y in (2, 25):
                box(s, x + a + 1, y, 1, 1, (60, 50, 42))
        for y in (0, 25):
            box(s, x, y, 51, 3, np.array((120, 94, 64)) * tone, height=1)
        dim(s, x, 3, 51, 1, 0.7)
        box(s, x, 0, 2, 28, (52, 42, 32), height=-2)
    weather(s, 0.05, 30, 12)

    sheet.strip("lamp", 8, (232, 218, 176), 90, 120).light[:] = 230
    sheet.strip("dark", 8, (50, 48, 46), 190)

    s = sheet.strip("iron", 16, (128, 118, 106), rough=190, grain=0.05)
    for k in range(32):
        s.shade(k / 32, 0, (k + 1) / 32, 1, rng.uniform(0.82, 1.12))
    blots(s, rust, 0.2, 0.7, 26, 14)
    runs(s, 60, (84, 50, 34), 0, 0.5, 0.7, 3, 0.7)
    ribs(s, 128, 0.18, 0.5)
    s.shade(0, 0.48, 1, 0.54, 0.7)

    s = sheet.strip("brick", 32, (126, 78, 62), rough=195, grain=0.06)
    s.colour *= rng.uniform(0.85, 1.12, (16, 128)).repeat(2, 0).repeat(8, 1)[..., None]
    for i in range(16):  # courses with staggered joints
        s.colour[i * 2, :] *= 0.86
        s.colour[i * 2:i * 2 + 2, i % 2 * 4::8] *= 0.88
    weather(s, 0.07, 40, 20)
    runs(s, 40, soot, 0.1, 0.4, 0.5, 5, 0.6)
    for k in range(16):
        x = k * 64
        spot(s, x + 32, 13, 14, 8, (150, 104, 82), height=0.5)
        box(s, x + 20, 13, 24, 13, (150, 146, 134), height=-1)
        spot(s, x + 32, 13, 12, 6.5, (150, 146, 134), height=-1)
        lit = 150 if rng.random() < 0.5 else 0
        for i in range(4):
            for y in (9, 14, 20):
                box(s, x + 21 + i * 6, y, 4, 4 if y == 9 else 5, np.array((40, 48, 55)) * rng.uniform(0.8, 1.4), rough=45, light=lit, height=-2)
        box(s, x + 18, 26, 28, 2, (152, 146, 132), height=1)
        box(s, x, 4, 5, 28, (118, 72, 57), height=1.5)  # pilaster
        dim(s, x + 5, 4, 2, 28, 0.7)
    s.rect(0, 0, 1, 0.10, (146, 134, 116), height=2)
    s.shade(0, 0.10, 1, 0.16, 0.6)
    band(s, 0.86, 1, (70, 60, 52), 0.5)

    s = sheet.strip("asphalt", 20, (78, 77, 75), rough=215, grain=0.08)
    weather(s, 0.07, 60, 8)
    for _ in range(14):
        a, w = rng.integers(0, 960), rng.integers(16, 60)
        box(s, a, rng.integers(3, 12), w, rng.integers(4, 8), np.array((66, 65, 64)) * rng.uniform(0.85, 1.25))
    for _ in range(16):
        x, y = rng.integers(size), rng.uniform(3, 17)
        line(s, x, y, x + rng.uniform(10, 30), y + rng.uniform(-5, 5), 1, (54, 53, 52))
    blots(s, (48, 46, 45), 1.7, 0.7, 12, 6)
    s.rect(0, 0.06, 1, 0.12, (150, 146, 132))
    blots(s, (78, 77, 75), 0.6, 0.7, 8, 4)

    s = sheet.strip("glass", 16, (150, 154, 148), rough=140)
    for k in range(64):
        for y in (1, 8):
            box(s, k * 16 + 2, y, 14, 6, np.array((74, 96, 104)) * rng.uniform(0.7, 1.35), rough=40, spec=135, light=110 if rng.random() < 0.4 else 0, height=-1)
    blots(s, (108, 106, 94), 0.9, 0.5, 24, 8)

    s = sheet.strip("hazard", 8, (196, 158, 50), rough=150)
    s.colour[((across + np.arange(8)[:, None]) % 16) < 8] = (42, 41, 40)
    weather(s, 0.10, 14, 5)

    s = sheet.strip("tyres", 12, (62, 60, 56), rough=200)
    for k in range(40):
        x = k * 25.6 + 12.8
        spot(s, x + 1, 6.5, 6, 5.8, (34, 33, 32))
        spot(s, x, 6, 5.5, 5.5, (50, 49, 48), 0.42, 1.5)
        spot(s, x, 6, 4.6, 4.6, (72, 70, 68), 0.74, 1.5)
        line(s, x, 0, x, 3, 1, (104, 82, 62))

    s = sheet.strip("rope", 8, (150, 128, 92), rough=215, grain=0.06)
    lay = np.cos(2 * np.pi * (across / 8 + np.arange(8)[:, None] / 8))
    s.colour *= (0.86 + 0.20 * lay)[..., None]
    s.height[:] = lay * 0.6
    s.shade(0, 0, 1, 0.13, 0.75)
    s.shade(0, 0.87, 1, 1, 0.6)

    s = sheet.strip("pallets", 16, (52, 46, 40), rough=205)
    goods = ((176, 164, 136), (154, 124, 88), (120, 126, 124), (166, 146, 110))
    for k in range(20):
        x, colour = k * 51.2 + 2, np.array(goods[k % 4])
        for i in range(3):
            for j in range(4):
                a = x + j * 11.6 + (i % 2) * 1.2
                box(s, a, 1 + i * 4, 11, 4, colour * rng.uniform(0.84, 1.1), height=1)
                dim(s, a, 4 + i * 4, 11, 1, 0.72)
                dim(s, a + 10, 1 + i * 4, 1, 4, 0.72)
        box(s, x, 13, 47, 1, (150, 122, 84), height=1)
        for a in (0, 21, 42):
            box(s, x + a, 14, 5, 2, (124, 98, 66))

    s = sheet.strip("drums", 12, (38, 37, 35), rough=140, metal=40)
    for k in range(64):
        colour = np.array(((62, 88, 112), (128, 62, 46), (72, 96, 74), (150, 120, 58), (104, 92, 80))[rng.integers(5)])
        for i in range(14):
            box(s, k * 16 + 1 + i, 0, 1, 12, colour * (1.18 - 0.012 * (i - 4) ** 2 / 1.4))
        for y in (0, 4, 8, 11):
            dim(s, k * 16 + 1, y, 14, 1, 1.22 if y else 1.3)
            if y < 11:
                dim(s, k * 16 + 1, y + 1, 14, 1, 0.75)
    blots(s, rust, 1.8, 0.6, 5, 4)

    s = sheet.strip("reels", 16, (44, 42, 39), rough=195)
    for k in range(32):
        x = k * 32 + 16
        spot(s, x, 8, 8, 8, (138, 110, 76), height=1)
        spot(s, x, 8, 7.8, 7.8, (104, 82, 56), 0.86)
        for a in (0.4, 1.45, 2.5):
            line(s, x - 6 * np.cos(a), 8 - 6 * np.sin(a), x + 6 * np.cos(a), 8 + 6 * np.sin(a), 1, (108, 86, 60))
        spot(s, x, 8, 2.6, 2.6, (70, 66, 62), height=1.5)
        spot(s, x, 8, 1.2, 1.2, (28, 27, 26))

    s = sheet.strip("coal", 16, (52, 50, 49), rough=170, grain=0.22)
    lumps = noise(s, 5, 5)
    s.colour *= np.clip(1 + 0.32 * lumps, 0.4, 1.9)[..., None]
    s.height[:] = lumps * 0.6

    s = sheet.strip("stained", 12, (134, 136, 132), rough=150, metal=20)
    weather(s, 0.07, 40, 8)
    runs(s, 130, (74, 70, 62), 0, 0.2, 0.7, 4, 1.0)
    runs(s, 60, rust, 0, 0.3, 0.8, 3, 1.0)
    s.shade(0, 0, 1, 0.09, 1.15)

    s = sheet.strip("scaffold", 16, (48, 47, 45), rough=170)
    for k in range(32):
        if k % 2:
            line(s, k * 32, 14, k * 32 + 32, 2, 1.2, (136, 132, 124), 0.6)
    for y in (3, 11):
        box(s, 0, y, size, 1, (152, 148, 140), height=1)
    box(s, 0, 7, size, 2, (146, 116, 76), height=1.5)  # planks
    box(s, 0, 14, size, 2, (146, 116, 76), height=1.5)
    for k in range(32):
        box(s, k * 32, 0, 2, 16, (164, 160, 152), height=1.5)
        dim(s, k * 32 + 13, 7, 1, 9, 0.7)

    s = sheet.strip("cab", 12, (120, 118, 108), rough=140)
    for k in range(32):
        tone = rng.uniform(0.85, 1.25)
        box(s, k * 32 + 2, 1, 29, 10, np.array((58, 78, 88)) * tone, rough=35, spec=140, light=60, height=-1)
        line(s, k * 32 + 9, 10, k * 32 + 18, 2, 2.5, np.array((104, 126, 134)) * tone)

    s = sheet.strip("glow", 8, (206, 226, 246), 90, 120)
    s.light[:] = 255

    s = sheet.strip("fish", 12, (40, 40, 40), rough=190)
    for k in range(32):
        for i in range(3):
            colour = np.array(((150, 128, 92), (92, 124, 140), (168, 164, 150), (164, 104, 60))[rng.integers(4)]) * rng.uniform(0.85, 1.1)
            box(s, k * 32 + 1 + rng.integers(2), i * 4, 29, 3, colour, height=1)
            box(s, k * 32 + 13, i * 4 + 1, 6, 1, (44, 42, 40))

    s = sheet.strip("net", 8, (66, 78, 70), rough=215, grain=0.05)
    grid = np.arange(8)[:, None]
    s.colour[((across + grid) % 8 == 0) | ((across - grid) % 8 == 0)] = (112, 128, 112)
    weather(s, 0.12, 40, 8)
    for k in range(32):
        box(s, k * 32 + 4, 0, 5, 2, (188, 116, 58), height=1)

    s = sheet.strip("box_doors", 22, (90, 90, 88), rough=155)
    for k in range(20):
        x, colour = k * 51.2, np.array(paints[k % 5]) * rng.uniform(0.92, 1.08)
        box(s, x, 0, 52, 22, colour * 0.8, height=1)
        for a in (4, 27):  # two leaves with hinges, bars and handles
            box(s, x + a, 2, 21, 17, colour, height=0)
            for y in (7, 13):
                dim(s, x + a, y, 21, 1, 0.8)
            for b in (5, 14):
                dim(s, x + a + b + 2, 1, 1, 19, 0.6)
                box(s, x + a + b, 1, 2, 19, (164, 162, 154), height=2)
                box(s, x + a + b - 1, 12, 5, 1, (186, 184, 176), height=2)
        dim(s, x + 25, 2, 2, 17, 0.5)
        for a in (0, 48):
            for y in (0, 19):
                box(s, x + a, y, 3, 3, colour * 0.5)
    runs(s, 60, rust, 0.1, 0.5, 0.7, 2, 0.6)
    return sheet


# Part.finish cuts low level faces along a grid so that they can follow the terrain. Nothing
# here follows it, so the cuts would only add triangles.
kit.split_ground = lambda *args, **options: None


class Part(kit.Part):
    """kit.Part with a local frame, and faces whose texture repeats by their real size."""

    def __init__(self, sheet):
        super().__init__(sheet)
        self.frame = (0, 0, 0, 0)

    def at(self, x=0, y=0, z=0, turn=0):
        """Move and turn (degrees) everything added from now on."""
        self.frame = (x, y, z, math.radians(turn))
        return self

    def face(self, points, uvs):
        x, y, z, a = self.frame
        c, s = math.cos(a), math.sin(a)
        super().face([(x + c * p[0] - s * p[1], y + s * p[0] + c * p[1], z + p[2]) for p in points], uvs)

    def panel(self, points, strip, offset=0.0, rows=(0.0, 1.0)):
        """quad whose strip repeats so that the picture keeps its shape."""
        a, b, _, d = (np.array(p, float) for p in points)
        long, high = np.linalg.norm(b - a), np.linalg.norm(d - a)
        pixels = self.sheet.strips[strip][1] * (rows[1] - rows[0])
        self.quad(points, strip, long * pixels / (self.sheet.size * max(high, 1e-6)), offset, rows)

    def wall_of(self, a, b, z0, z1, strip, offset=0.0):
        self.panel([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], strip, offset)

    def flat(self, x0, y0, x1, y1, z, strip, offset=0.0):
        """Level face, the strip running along the longer side."""
        ring = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
        self.panel(ring if x1 - x0 > y1 - y0 else ring[1:] + ring[:1], strip, offset)

    def box(self, x0, y0, x1, y1, z0, z1, strip, top=None, offset=0.0, open_sides=""):
        """Box without a floor. open_sides leaves out walls: f(ront -y), r(ight), b(ack), l(eft)."""
        for key, a, b in (("f", (x0, y0), (x1, y0)), ("r", (x1, y0), (x1, y1)), ("b", (x1, y1), (x0, y1)), ("l", (x0, y1), (x0, y0))):
            if key not in open_sides:
                self.wall_of(a, b, z0, z1, strip, offset)
        self.flat(x0, y0, x1, y1, z1, top or strip, offset)

    def bar(self, a, b, width, strip, high=None, width_b=None, caps=False):
        """Bar with the strip running along it. high is the depth of a level bar."""
        a, b = np.array(a, float), np.array(b, float)
        along = (b - a) / np.linalg.norm(b - a)
        guide = np.array([0, 0, 1.0]) if abs(along[2]) < 0.95 else np.array([0, 1.0, 0])
        u = np.cross(along, guide)
        u /= np.linalg.norm(u)
        v = np.cross(u, along)
        wide, tall = width / 2, (high or width) / 2
        k = (width_b or width) / width
        for n, m, far, half in ((u, np.cross(u, along), wide, tall), (-u, np.cross(-u, along), wide, tall),
                                (v, np.cross(v, along), tall, wide), (-v, np.cross(-v, along), tall, wide)):
            self.panel([a + n * far - m * half, b + (n * far - m * half) * k, b + (n * far + m * half) * k, a + n * far + m * half], strip)
        if caps:
            for end, d, w in ((a, -1, u), (b, 1, u)):
                x, y = w * wide * d * (k if d > 0 else 1), v * tall * (k if d > 0 else 1)
                self.panel([end + x - y, end - x - y, end - x + y, end + x + y], strip)

    def gable(self, x0, y0, x1, y1, z0, z1, ridge, wall, roof, eave=0.012):
        """Shed with its ridge along y."""
        self.wall_of((x0, y0), (x1, y0), z0, z1, wall)
        self.wall_of((x1, y0), (x1, y1), z0, z1, wall)
        self.wall_of((x1, y1), (x0, y1), z0, z1, wall)
        self.wall_of((x0, y1), (x0, y0), z0, z1, wall)
        m = (x0 + x1) / 2
        uv = self.sheet.uv
        for y, a, b in ((y0, x0, x1), (y1, x1, x0)):
            self.face([(a, y, z1), (b, y, z1), (m, y, ridge)], [uv(roof, 0, 0.98), uv(roof, 0.03, 0.98), uv(roof, 0.015, 0.8)])
        drop = eave * (ridge - z1) / (m - x0)
        a, b, c, d = x0 - eave, x1 + eave, y0 - eave, y1 + eave
        self.panel([(b, c, z1 - drop), (b, d, z1 - drop), (m, d, ridge), (m, c, ridge)], roof)
        self.panel([(a, d, z1 - drop), (a, c, z1 - drop), (m, c, ridge), (m, d, ridge)], roof)

    def hull(self, long, wide, z0, z1, strip, deck, stations, sheer=0.0):
        """Ship's body, bow at -y. stations: (0 stern to 1 bow, share of the full width)."""
        rows = []
        for t, w in stations:
            lift = sheer * max(0, (t - 0.55) / 0.45) ** 2 + sheer * 0.35 * max(0, (0.2 - t) / 0.2)
            rows.append((long / 2 - t * long, wide / 2 * w, z1 + lift, t))
        uv = self.sheet.uv
        scale = long * self.sheet.strips[strip][1] / (self.sheet.size * (z1 - z0))
        for (ya, wa, za, ta), (yb, wb, zb, tb) in zip(rows, rows[1:]):  # b lies nearer the bow
            in_a, in_b = wa * 0.72, wb * 0.72
            s = [ta * scale, tb * scale]
            self.face([(in_b, yb, z0), (in_a, ya, z0), (wa, ya, za), (wb, yb, zb)],
                      [uv(strip, s[1], 1), uv(strip, s[0], 1), uv(strip, s[0], 0), uv(strip, s[1], 0)])
            self.face([(-in_a, ya, z0), (-in_b, yb, z0), (-wb, yb, zb), (-wa, ya, za)],
                      [uv(strip, s[0], 1), uv(strip, s[1], 1), uv(strip, s[1], 0), uv(strip, s[0], 0)])
            self.panel([(wb, yb, zb - 0.004), (wa, ya, za - 0.004), (-wa, ya, za - 0.004), (-wb, yb, zb - 0.004)], deck)
        y, w, z, _ = rows[0]
        self.panel([(w * 0.72, y, z0), (-w * 0.72, y, z0), (-w, y, z), (w, y, z)], strip)


SHIP = ((0, 0.62), (0.07, 0.92), (0.2, 1), (0.72, 1), (0.88, 0.62), (1, 0.04))
SHIP_FAR = ((0, 0.75), (0.15, 1), (0.75, 1), (1, 0.04))


# Pieces used by several models

def pier(p, level, x0, y0, x1, y1, piles=True):
    """Concrete deck; near the eye it stands on piles in front of a dark core."""
    if level < 2 and piles:
        p.box(x0, y0, x1, y1, -0.03, QUAY, "quay", "deck")
        ring = [(x0, y0, -0.03), (x0, y1, -0.03), (x1, y1, -0.03), (x1, y0, -0.03)]
        p.panel(ring, "dark")
        p.box(x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.02, DEEP, -0.028, "dark")
        count = max(int((y1 - y0) / (0.26 if level == 0 else 0.75)), 2)
        for k in range(count):
            y = y0 + 0.03 + (y1 - y0 - 0.08) * k / (count - 1)
            for x in (x0 + 0.025, x1 - 0.025):
                p.bar((x, y, DEEP), (x, y, -0.03), 0.032, "deck")
    else:
        p.box(x0, y0, x1, y1, DEEP, QUAY, "quay", "deck")


def lamp_mast(p, level, x, y, high=0.36, reach=0.05):
    if level == 2 or level == 1 and high < 0.32:
        return
    p.bar((x, y, QUAY), (x, y, QUAY + high), 0.010, "steel")
    p.bar((x - reach, y, QUAY + high), (x + reach, y, QUAY + high), 0.016, "lamp", 0.010, caps=level == 0)


def portal_crane(p, level, x, y, turn, colour="ochre", rise=52):
    """Level-luffing quay crane on a portal over the rail track; the jib points to local -y."""
    base = QUAY + 0.17
    p.at(x, y)
    thick = 0.020 if level < 2 else 0.026
    if level == 2:
        for a in (-1, 1):
            p.bar((a * 0.085, a * 0.06, QUAY), (a * 0.05, a * 0.04, base), thick, colour)
    else:
        for a in (-1, 1):
            for b in (-1, 1):
                p.bar((a * 0.090, b * 0.065, QUAY), (a * 0.055, b * 0.045, base), thick, colour)
            if level == 0:
                p.bar((a * 0.090, -0.085, QUAY + 0.012), (a * 0.090, 0.085, QUAY + 0.012), 0.022, "dark", caps=True)
                p.bar((a * 0.078, -0.055, QUAY + 0.07), (a * 0.078, 0.055, QUAY + 0.07), 0.012, colour)
    p.box(-0.07, -0.058, 0.07, 0.058, base - 0.005, base + 0.022, colour)
    p.at(x, y, 0, turn)
    z = base + 0.022
    p.box(-0.042, -0.055, 0.042, 0.075, z, z + 0.075, colour, "steel")
    a = math.radians(rise)
    foot, reach = (0, -0.045, z + 0.03), 0.42
    tip = (0, foot[1] - reach * math.cos(a), foot[2] + reach * math.sin(a))
    p.bar(foot, tip, 0.042 if level < 2 else 0.036, "lattice" if level < 2 else colour, width_b=0.018)
    if level < 2:
        peak = (0, 0.035, z + 0.20)
        for side in (-1, 1) if level == 0 else (0,):
            p.bar((side * 0.03, -0.03, z + 0.07), (0, peak[1], peak[2]), 0.014, colour)
        p.bar((0, 0.065, z + 0.07), peak, 0.014, colour)
        p.bar(peak, tip, 0.008, colour)
    if level == 0:
        p.box(0.040, -0.075, 0.066, -0.030, z + 0.012, z + 0.055, "house", "steel")  # driver's cab
        p.box(-0.034, 0.075, 0.034, 0.100, z + 0.005, z + 0.045, "dark")  # counterweight
        p.bar(tip, (0, tip[1], tip[2] - 0.26), 0.005, "dark")
        p.box(-0.016, tip[1] - 0.016, 0.016, tip[1] + 0.016, tip[2] - 0.30, tip[2] - 0.26, "crate")
    p.at()


def goods_wagon(p, x, y, strip):
    p.box(x - 0.028, y - 0.075, x + 0.028, y + 0.075, QUAY + 0.018, QUAY + 0.072, strip)
    p.box(x - 0.020, y - 0.060, x + 0.020, y + 0.060, QUAY, QUAY + 0.020, "dark")


def lorry(p, level, x, y, turn, strip):
    if level:
        return
    p.at(x, y, 0, turn)
    p.box(-0.024, -0.045, 0.024, 0.060, QUAY + 0.012, QUAY + 0.055, strip)
    p.box(-0.022, -0.080, 0.022, -0.050, QUAY + 0.008, QUAY + 0.045, "house", "steel")
    p.box(-0.018, -0.070, 0.018, 0.050, QUAY, QUAY + 0.012, "dark")
    p.at()


def freighter(p, level, x, y, turn=0):
    """Three-island tramp steamer of the 1940s."""
    p.at(x, y, 0, turn)
    p.hull(1.02, 0.17, -0.10, 0.10, "hull", "timber", SHIP if level < 2 else SHIP_FAR, 0.045)
    p.box(-0.066, -0.06, 0.066, 0.11, 0.095, 0.165, "house", "timber")
    if level < 2:
        p.box(-0.055, -0.045, 0.055, 0.03, 0.165, 0.215, "house", "steel")
        p.cylinder(0, 0.07, 0.16, 0.30, 0.026, 0.024, 8 if level == 0 else 5, "ochre", 1, cap="dark")
        p.box(-0.055, 0.36, 0.055, 0.45, 0.10, 0.145, "house", "steel")
    else:
        p.box(-0.026, 0.045, 0.026, 0.095, 0.165, 0.29, "ochre", "dark")
    if level < 2:
        for k in (-0.29, -0.16, 0.18, 0.29):
            p.box(-0.042, k - 0.042, 0.042, k + 0.042, 0.09, 0.118, "timber", "box_green")
    for k in (-0.225, 0.235):
        p.bar((0, k, 0.09), (0, k, 0.40), 0.016 if level < 2 else 0.018, "ochre", width_b=0.010)
        if level == 0:
            for a in (-1, 1):
                p.bar((0, k, 0.16), (a * 0.035, k + a * 0.13, 0.31), 0.008, "ochre")
    p.at()


# The four models. Each returns (fixed objects, floating objects).

def ship_crane(p, level, x, y, colour):
    """Ship-to-shore gantry crane with an A-frame; the boom reaches out over +x."""
    p.at(x, y)
    a, b, girder, apex = -0.10, 0.12, QUAY + 0.39, QUAY + 0.61
    thick = 0.022 if level < 2 else 0.028
    for leg in (a, b):
        for side in (-0.085, 0.085):
            p.bar((leg, side, QUAY), (leg, side * 0.8, girder), thick, colour)
        if level < 2:
            p.bar((leg, -0.085, QUAY + 0.12), (leg, 0.085, QUAY + 0.12), 0.016, colour)
    if level == 0:
        for leg in (a, b):
            p.bar((leg, -0.075, girder), (leg, 0.075, girder), 0.022, colour)
        for side in (-1, 1):
            p.bar((a, side * 0.081, QUAY + 0.12), (b, side * 0.081, QUAY + 0.12), 0.016, colour)
            p.bar((a, side * 0.081, QUAY + 0.12), (b, side * 0.070, girder), 0.012, colour)
            for leg in (a, b):
                p.bar((leg, side * 0.085 - 0.022, QUAY + 0.010), (leg, side * 0.085 + 0.022, QUAY + 0.010), 0.026, "dark", caps=True)
    z, hinge = girder + 0.018, b + 0.02
    end = (hinge + 0.27, 0, z)
    if level < 2:
        p.bar((a - 0.13, 0, z), (hinge, 0, z), 0.05, colour, 0.034, caps=True)
        p.bar((hinge, 0, z), end, 0.046, colour, 0.030, caps=True)
    else:
        p.bar((a - 0.13, 0, z), end, 0.05, colour, 0.034)
    top = (b - 0.015, 0, apex)
    for side in (-1, 1) if level == 0 else (0,):
        p.bar((b, side * 0.06, girder), top, 0.016 if level < 2 else 0.022, colour)
    if level < 2:
        p.bar((a, 0, girder + 0.02), top, 0.012, colour)
        if level == 0:
            p.bar((a - 0.12, 0, z + 0.01), top, 0.007, colour)
        p.bar(top, tuple(e * 0.92 + h * 0.08 for e, h in zip(end, (hinge, 0, z))), 0.009, colour)
        p.box(a - 0.09, -0.035, a - 0.01, 0.035, z + 0.016, z + 0.066, "box_grey", "steel")  # machinery house
    if level == 0:
        trolley = hinge + 0.115
        p.box(trolley - 0.02, -0.03, trolley + 0.02, 0.03, z - 0.045, z - 0.014, "house", "dark")
        p.bar((trolley, 0, z - 0.04), (trolley, 0, z - 0.13), 0.006, "dark")
        p.box(trolley - 0.028, -0.085, trolley + 0.028, 0.085, z - 0.185, z - 0.13, "box_red")
    p.at()


def yard_crane(p, level, x, y, wide, colour):
    p.at(x, y)
    top = QUAY + 0.285
    for side in (-1, 1):
        if level < 2:
            for k in (-0.055, 0.055):
                p.bar((side * wide / 2, k, QUAY), (side * wide / 2, k, top), 0.016, colour)
            if level == 0:
                p.bar((side * wide / 2, -0.075, QUAY + 0.012), (side * wide / 2, 0.075, QUAY + 0.012), 0.022, "dark", caps=True)
        else:
            p.bar((side * wide / 2, 0, QUAY), (side * wide / 2, 0, top), 0.024, colour)
    for k in (-0.045, 0.045) if level < 2 else (0,):
        p.bar((-wide / 2 - 0.012, k, top), (wide / 2 + 0.012, k, top), 0.022 if level < 2 else 0.05, colour, 0.028, caps=True)
    if level == 0:
        p.box(-0.04, -0.05, 0.02, 0.05, top + 0.014, top + 0.045, "house", "steel")
    p.at()


def hammerhead(p, level, x, y, turn, high=0.60):
    """Tower crane with a long level jib; jib to local -y."""
    p.at(x, y, 0, turn)
    z = QUAY + high - 0.09
    half = 0.040
    if level == 0:
        for a in (-1, 1):
            for b in (-1, 1):
                p.bar((a * 0.050, b * 0.050, QUAY), (a * 0.030, b * 0.030, z), 0.014, "ochre")
        p.bar((0, 0, QUAY), (0, 0, z), 0.066, "lattice", width_b=0.052)
    else:
        p.bar((0, 0, QUAY), (0, 0, z), 0.080, "lattice" if level == 1 else "ochre", width_b=0.060)
    p.box(-half, -half, half, half, z, z + 0.022, "ochre")
    z += 0.045
    p.bar((0, 0.20, z), (0, -0.46, z), 0.046, "lattice" if level < 2 else "ochre", 0.050, caps=True)
    p.box(-0.035, 0.12, 0.035, 0.205, z - 0.055, z + 0.030, "dark")
    if level < 2:
        p.bar((0, 0, z + 0.02), (0, 0, z + 0.10), 0.018, "ochre")
        p.bar((0, 0, z + 0.10), (0, -0.33, z + 0.026), 0.008, "ochre")
        p.bar((0, 0, z + 0.10), (0, 0.16, z + 0.026), 0.008, "ochre")
        p.box(-0.026, -0.10, 0.026, -0.045, z - 0.065, z - 0.022, "house", "steel")
    if level == 0:
        p.bar((0, -0.34, z - 0.02), (0, -0.34, z - 0.19), 0.006, "dark")
        p.box(-0.05, -0.37, 0.05, -0.31, z - 0.205, z - 0.19, "plates")
    p.at()


def trawler(p, level, x, y, turn, body, long=0.40):
    p.at(x, y, 0, turn)
    p.hull(long, 0.125, -0.06, 0.052, body, "timber", ((0, 0.75), (0.12, 0.98), (0.62, 1), (0.84, 0.66), (1, 0.05)) if level < 2 else SHIP_FAR[1:], 0.04)
    p.box(-0.036, -0.075, 0.036, 0.015, 0.045, 0.125, "house", "box_grey" if level else "steel")
    if level < 2:
        p.bar((0, -0.085, 0.05), (0, -0.085, 0.27), 0.010, "ochre")
        p.bar((-0.045, 0.165, 0.045), (-0.030, 0.165, 0.15), 0.011, "ochre")  # stern gallows
        p.bar((0.045, 0.165, 0.045), (0.030, 0.165, 0.15), 0.011, "ochre")
        if level == 0:
            p.bar((-0.036, 0.165, 0.15), (0.036, 0.165, 0.15), 0.012, "ochre")
    else:
        p.bar((0, -0.08, 0.05), (0, -0.08, 0.27), 0.014, "ochre")
    if level == 0:
        p.bar((0, -0.085, 0.24), (0, 0.165, 0.15), 0.005, "dark")
        p.bar((0, -0.085, 0.10), (0, -0.175, 0.20), 0.008, "ochre")
        p.box(-0.028, -0.055, 0.028, 0.005, 0.125, 0.150, "house", "steel")
        p.box(-0.03, 0.045, 0.03, 0.105, 0.045, 0.062, "box_green")
        p.cylinder(0, 0.030, 0.045, 0.155, 0.011, 0.011, 6, "dark", 1, cap="dark")
    p.at()


def net_rack(p, level, x, y, long, strip):
    top = QUAY + 0.105
    count = 4 if level == 0 else 2
    for k in range(count):
        a = y - long / 2 + long * k / (count - 1)
        p.bar((x, a, QUAY), (x, a, top), 0.010, "timber")
    p.bar((x, y - long / 2 - 0.01, top), (x, y + long / 2 + 0.01, top), 0.010, "timber")
    a, b = y - long / 2 + 0.012, y + long / 2 - 0.012
    for side in (-1, 1):  # nets hang spread on both sides
        foot = x + side * 0.030
        ring = [(foot, a, QUAY + 0.012), (foot, b, QUAY + 0.012), (x, b, top + 0.004), (x, a, top + 0.004)]
        p.panel(ring if side > 0 else [ring[1], ring[0], ring[3], ring[2]], strip)


FIXED = kit.BUILDING.replace('"PDX_MESH_SNAP_VERTICES_TO_TERRAIN" ', "")  # vanilla's port pieces do not follow the terrain
FLOATING = FIXED.replace("{ ", '{ "SNAP_TO_WATER" ')


def publish(folder, name, lods, percent=(0.0, 9.0, 4.0)):
    """kit.publish for a model with a floating shape and without ground decals."""
    shapes, settings = [], []
    files = ["%s_%s.dds" % (TEXTURE, end) for end in ("diffuse", "normal", "properties")]
    for level, pair in enumerate(lods):
        for label, part, shading in zip(("mesh", "boats"), pair, (FIXED, FLOATING)):
            if part is None:
                continue
            shape = "%s_LOD_%d_%sShape" % (name, level, label)
            shapes.append((shape, level, [part.finish("%s%d" % (label, level))], files, "standard"))
            settings.append(kit.SETTING.format(shape=shape, texture=TEXTURE, shading=shading))
    pdxblender.export_shapes(folder / (name + ".mesh"), shapes, percent)
    levels = "".join("\t\tlod = { index = %d percent = %s }\n" % (i, p) for i, p in enumerate(percent) if i)
    text = "# Cold War Project: generated by tools/3d/docks.py\n\npdxmesh = {\n\tname = \"%s_mesh\"\n\tfile = \"%s.mesh\"\n\n" % (name, name)
    text += "\tlod_percentages = {\n" + levels + "\t}\n" + "".join(settings)
    text += "}\n\nentity = {\n\tname = \"%s_entity\"\n\tpdxmesh = \"%s_mesh\"\n}\n" % (name, name)
    (folder / (name + ".asset")).write_bytes(text.encode("utf-8"))


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/cwp_port"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    for name in ("docks", "container", "shipyard", "fishing"):
        if kit.wanted("cwp_port_%s_01" % name):
            publish(out, "cwp_port_%s_01" % name, [kit.model("port_" + name)(sheet, level) for level in range(3)])


if __name__ == "__main__":
    main()
