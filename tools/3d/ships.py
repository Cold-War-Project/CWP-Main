"""Merchant ships for the trade routes: war-built freighter, tanker, container ship.

    blender --background --factory-startup --python tools/3d/ships.py -- [OUT_DIR]

Original models and textures. Sizes follow vanilla's steam_transport_ship_01: about 7.5 long,
bow at -y (game -z), waterline at z = 0.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import docks
import kit
import pdxblender

TEXTURE = "cwp_ship_01"
BOXES = ("box_red", "box_blue", "box_green", "box_ochre", "box_grey")
KEEL, BOOT = -0.30, 0.07
FINE = ((0, 0.45, 0.10), (0.03, 0.68, 0.30), (0.08, 0.88, 0.62), (0.16, 0.98, 0.90), (0.26, 1, 1), (0.72, 1, 1),
        (0.82, 0.90, 0.80), (0.90, 0.68, 0.46), (0.96, 0.36, 0.18), (1, 0.04, 0.02))
MIDDLE = tuple(FINE[i] for i in (0, 2, 4, 5, 7, 9))
FAR = tuple(FINE[i] for i in (1, 4, 5, 7, 9))


def paint():
    """Paint the sheet: 2048 texels square, strips from top to bottom. s runs along, t from 0 (top) to 1 (bottom).

    Strips for panel(), whose pictures keep their shape, unless noted:
      side_black, side_blue, side_grey   ship's side, hull() lays 1.5 of it along the ship: strakes, scuppers with rust,
                 portholes at s 0.06 to 0.22, faint draught ticks at s 0.03 and 0.47
                 (stern and bow; the repeat shows them twice amidships as well)
      boot       red bottom with weed, three along the ship
      deck, deck_green   plating, t across the ship: pipes at both edges, small hatches, vents
      house      one storey: windows, portholes, a door at every eighth place, painted railing below the middle
      bridge     wheelhouse windows, 32 places
      white      plain white steel with seams
      buff       masts and derricks: bands; rungs of a ladder at s 0.80 to 0.98
      funnel     soot top and red band, one round the funnel
      tarpaulin  hatch cover cloth with folds, battens and lashings
      pipe       grey steel with flanges and stiffeners
      yellow, dark   plain, worn
      boat       side of a lifeboat: orange with a pale rubbing strake
      box_*      container sides, one container each eighth of s
    New strips. Those with a number hold that many separate pictures side by side: the picture k of n is
    quad(points, strip, 1 / n, k / n):
      hatch_ribs   steel hatch cover seen from above, 16 folding panels with ribs and cleats
      lifeboat   16 lifeboats from the side: orange cover with ports above, white hull below
      ladder     ladder on white steel, the rungs across the strip: long side of the strip = up
      deck_pipes   six pipes side by side with flanges and valves on red deck
      chain      anchor chain on dark ground
      winches    16 winches from the side: drum with wire between frames, motor
      box_doors  40 container ends with door bars, colours in the order of BOXES
      hazard     slanted yellow and black stripes
      railing    three rails and stanchions with netting, on dark ground
      bulkhead   16 fields of white wall: door, vent, fire hose box, lamp, ladder
      rusty      grey steel, half rusted, for bulk hatches, winch beds, old plates
      grating    steel grating for catwalks and platforms
      lamp       lit at night
      glass      dark glazing in white bars, partly lit
      rope       laid rope; on a flat cylinder a coil
      drums      64 oil drums from the side
      crates     32 cases, sacks and bales
      ore        ore or grain in an open hold
    """
    size = 2048
    sheet = kit.Sheet(size, seed=52)
    rng = sheet.rng
    across = kit.np.arange(size)

    def noise(s, long, tall):
        """Soft noise that tiles; blots of about long x tall texels."""
        fx, fy = kit.np.fft.fftfreq(size) * long, kit.np.fft.fftfreq(s.pixels)[:, None] * tall
        n = kit.np.fft.ifft2(kit.np.fft.fft2(rng.normal(size=(s.pixels, size))) * kit.np.exp(-9 * (fx ** 2 + fy ** 2))).real
        return n / n.std()

    def weather(s, amount, long=60, tall=16):
        s.colour *= kit.np.clip(1 + amount * noise(s, long, tall), 0.5, 1.5)[..., None]

    def tint(s, mask, colour):
        s.colour += kit.np.clip(mask, 0, 1)[..., None] * (kit.np.array(colour, float) - s.colour)

    def blots(s, colour, level=1.2, strength=0.6, long=24, tall=12):
        tint(s, kit.np.clip(noise(s, long, tall) + 0.45 * noise(s, 5, 4) - level, 0, 1) * strength, colour)

    def band(s, t0, t1, colour, strength=1.0):
        """Tint that grows from t0 to t1 and stays."""
        t = (kit.np.arange(s.pixels) + 0.5) / s.pixels
        tint(s, kit.np.repeat(kit.np.clip((t - t0) / (t1 - t0), 0, 1)[:, None], size, 1) * strength, colour)

    def runs(s, count, colour, top=0.0, spread=0.3, strength=0.5, wide=3, long=0.6):
        """Streaks that run down and fade."""
        mask = kit.np.zeros((s.pixels, size))
        for _ in range(count):
            a = int((top + rng.random() * spread) * s.pixels)
            n = max(int(rng.uniform(0.25, 1) * long * s.pixels), 2)
            fade = kit.np.linspace(1, 0, n)[: s.pixels - a, None] * strength * rng.uniform(0.5, 1)
            cols = (rng.integers(size) + kit.np.arange(rng.integers(1, wide + 1))) % size
            mask[a:a + len(fade), cols] = kit.np.maximum(mask[a:a + len(fade), cols], fade)
        tint(s, mask, colour)

    def box(s, x, y, w, h, colour, **more):
        """Rectangle in texels."""
        s.rect(x / size, y / s.pixels, (x + w) / size, (y + h) / s.pixels, colour, **more)

    def dim(s, x, y, w, h, factor):
        s.shade(x / size, y / s.pixels, (x + w) / size, (y + h) / s.pixels, factor)

    def spot(s, x, y, rx, ry, colour, inner=0.0, height=None):
        """Ellipse or ring in texels, across the seam if need be."""
        d = kit.np.hypot(((across + 0.5 - x + size / 2) % size - size / 2) / rx, (kit.np.arange(s.pixels)[:, None] + 0.5 - y) / ry)
        mask = (d <= 1) & (d >= inner)
        s.colour[mask] = colour
        if height is not None:
            s.height[mask] = height

    def line(s, x0, y0, x1, y1, wide, colour, height=None):
        """Straight line in texels, across the seam if need be."""
        dx, dy = x1 - x0, y1 - y0
        px = (across + 0.5 - (x0 + x1) / 2 + size / 2) % size - size / 2 + dx / 2
        py = kit.np.arange(s.pixels)[:, None] + 0.5 - y0
        f = kit.np.clip((px * dx + py * dy) / (dx * dx + dy * dy), 0, 1)
        mask = kit.np.hypot(px - f * dx, py - f * dy) <= wide / 2
        s.colour[mask] = colour
        if height is not None:
            s.height[mask] = height

    def ribs(s, count, depth=0.14, height=0.5, t0=0.0, t1=1.0):
        """Corrugation: count waves along the strip."""
        rows = slice(int(t0 * s.pixels), int(round(t1 * s.pixels)))
        wave = 2 * kit.np.pi * count * (across + 0.5) / size
        s.colour[rows] *= (1 + depth * kit.np.cos(wave))[None, :, None]
        s.height[rows] += height * kit.np.sin(wave)

    rust, weed, white, steel = (110, 66, 44), (64, 72, 44), (206, 203, 190), (140, 142, 138)

    def side(name, colour):
        s = sheet.strip(name, 120, colour, rough=150)
        for i in range(5):
            for k in range(16):
                x = (k + i % 2 / 2) / 16
                s.shade(x, i / 5, x + 1 / 16, (i + 1) / 5, rng.uniform(0.92, 1.08))
                box(s, x * size, i * 24, 1, 24, kit.np.array(colour) * 0.72, height=-0.6)
            box(s, 0, i * 24, size, 1, kit.np.array(colour) * 1.18, height=0.8)
            dim(s, 0, i * 24 + 1, size, 1, 0.74)
        weather(s, 0.07, 110, 30)
        blots(s, kit.np.array(colour) * 0.7 + 18, 1.0, 0.5, 60, 20)  # touched up paint
        runs(s, 40, (150, 146, 132), 0.03, 0.05, 0.28, 5, 0.6)
        for k in range(32):  # scuppers and what runs out of them
            x = k * 64 + rng.integers(4, 40)
            n = rng.integers(20, 90)
            fade = kit.np.linspace(rng.uniform(0.5, 0.9), 0, n)[:, None, None]
            w = rng.integers(2, 6)
            s.colour[11:11 + n, x:x + w] += fade * (kit.np.array(rust) - s.colour[11:11 + n, x:x + w])
            box(s, x - 1, 8, 7, 3, (26, 26, 27), height=-1)
        blots(s, rust, 1.9, 0.6, 16, 9)
        runs(s, 60, rust, 0.15, 0.6, 0.5, 3, 0.25)
        for k in range(12):
            x = 124 + k * 28
            spot(s, x, 31, 5.5, 4.3, kit.np.array(colour) * 0.6 + 60, height=1)
            spot(s, x, 31, 3.8, 3, (28, 34, 40), height=-1)
            if rng.random() < 0.5:
                box(s, x - 2, 29, 4, 4, (74, 76, 70), light=150)
        for x in (61, 962):  # draught marks: ticks only
            for i in range(14):
                box(s, x, 50 + i * 5, 9 if i % 2 else 5, 2, kit.np.array(colour) * 0.55 + 74)
        band(s, 0.84, 1.0, (60, 60, 48), 0.55)
        s.rect(0, 0, 1, 0.03, kit.np.array(colour) * 1.3, height=1.5)
        s.shade(0, 0.03, 1, 0.05, 0.6)

    side("side_black", (46, 49, 54))
    side("side_blue", (42, 76, 110))
    side("side_grey", (98, 106, 108))

    s = sheet.strip("boot", 60, (124, 50, 40), rough=170, grain=0.05)
    weather(s, 0.08, 80, 14)
    for k in range(24):
        s.shade(k / 24, 0.12, k / 24 + 0.0006, 1, 0.75)
    s.shade(0, 0.55, 1, 0.57, 0.78)
    runs(s, 70, (88, 46, 36), 0.1, 0.4, 0.6, 6, 0.6)
    s.shade(0, 0, 1, 0.12, 0.66)
    blots(s, (150, 128, 108), 1.6, 0.4, 14, 7)
    band(s, 0.35, 0.95, weed, 0.5)
    blots(s, weed, 0.9, 0.6, 30, 16)

    for name, colour in (("deck", (116, 66, 52)), ("deck_green", (78, 98, 84))):
        s = sheet.strip(name, 108, colour, rough=195, grain=0.05)
        tone = kit.np.array(colour)
        for i in range(6):
            for k in range(16):
                x = (k + i % 2 / 2) / 16
                s.shade(x, i / 6, x + 1 / 16, (i + 1) / 6, rng.uniform(0.92, 1.07))
                dim(s, x * size, i * 18, 1, 18, 0.72)
            box(s, 0, i * 18, size, 1, tone * 1.12, height=0.6)
            dim(s, 0, i * 18 + 1, size, 1, 0.76)
        weather(s, 0.07, 90, 26)
        blots(s, tone * 0.72, 1.1, 0.6, 40, 20)
        blots(s, rust, 1.6, 0.6, 18, 12)
        blots(s, tone * 0.5 + 60, 1.9, 0.5, 16, 10)  # worn to the primer
        for y in (6, 11, 98):  # pipes along the bulwarks
            box(s, 0, y, size, 3, tone * 0.75 + 34, height=1.5)
            dim(s, 0, y + 3, size, 2, 0.62)
            for k in range(32):
                box(s, k * 64 + 20, y - 1, 3, 5, tone * 0.6 + 60, height=2)
        for k in range(8):
            x = k * 256
            for a, y in ((70, 22), (190, 76)):  # access hatch with its hinges
                dim(s, x + a + 2, y + 2, 17, 14, 0.62)
                box(s, x + a, y, 16, 13, tone * 0.85 + 26, height=2)
                box(s, x + a + 3, y + 3, 10, 7, tone * 0.95 + 34, height=2.5)
            for a, y in ((24, 84), (130, 20), (228, 24)):  # ventilators
                spot(s, x + a + 2, y + 2, 5.5, 5, tone * 0.5)
                spot(s, x + a, y, 4.5, 4.5, tone * 0.5 + 92, height=2)
                spot(s, x + a, y, 2.5, 2.5, tone * 0.5 + 60)

    s = sheet.strip("house", 108, white, rough=150)
    weather(s, 0.03, 90, 40)
    for k in range(32):
        x = k * 64
        dim(s, x, 5, 1, 103, 0.86)
        if k % 8 == 5:
            box(s, x + 17, 28, 31, 76, (178, 175, 162), height=1)
            box(s, x + 20, 31, 25, 70, (120, 94, 68), rough=140, height=-1)
            dim(s, x + 20, 31, 25, 3, 0.6)
            spot(s, x + 32, 46, 5, 5, (44, 52, 58))
            box(s, x + 40, 66, 3, 5, (190, 180, 150), height=1)
            box(s, x + 27, 19, 10, 5, (240, 226, 186), light=210, height=1)
        elif k % 8 in (1, 2):
            for a in (18, 46):
                lit = 160 if rng.random() < 0.55 else 0
                spot(s, x + a, 45, 8, 8, (176, 172, 158), height=1)
                spot(s, x + a, 45, 6, 6, (36, 44, 52), height=-1)
                box(s, x + a - 4, 41, 8, 8, (44, 52, 60), rough=45, light=lit)
                dim(s, x + a - 7, 54, 14, 2, 0.75)
        else:
            s.window((x + 17) / size, 0.29, (x + 49) / size, 0.56, frame=(172, 169, 157), panes=2, lit=0.55, edge=0.0014)
            box(s, x + 16, 30, 34, 2, (176, 172, 160), height=1.5)
        if k % 8 == 3:  # lifebuoy
            spot(s, x + 32, 74, 9, 9, (196, 92, 44), 0.55, 1.5)
        if k % 8 == 7:  # fire box
            box(s, x + 4, 62, 9, 14, (156, 44, 36), height=1.5)
    runs(s, 70, rust, 0.08, 0.6, 0.42, 3, 0.4)
    blots(s, rust, 2.2, 0.45, 8, 7)
    for y in (68, 79, 90):  # railing with the shadow it throws
        dim(s, 0, y + 4, size, 2, 0.84)
        box(s, 0, y, size, 2, (226, 224, 213), height=1.5)
    for k in range(64):
        box(s, k * 32, 68, 2, 34, (226, 224, 213), height=1.5)
        dim(s, k * 32 + 3, 70, 2, 32, 0.86)
    s.shade(0, 0, 1, 0.05, 0.84)
    s.shade(0, 0.05, 1, 0.12, 0.92)
    s.shade(0, 0.94, 1, 1, 0.76)

    s = sheet.strip("bridge", 72, (208, 205, 192), rough=140)
    weather(s, 0.03, 70, 24)
    for k in range(32):
        x = k * 64
        s.window((x + 3) / size, 0.19, (x + 62) / size, 0.62, frame=(150, 146, 134), panes=1, lit=0.7, edge=0.0015)
        line(s, x + 14, 38, x + 30, 18, 4, kit.np.array((38, 46, 54)) * 1.5)
        line(s, x + 32, 40, x + 42, 24, 1.2, (24, 25, 26))  # wiper
        dim(s, x, 46, 1, 26, 0.8)
        spot(s, x + 32, 62, 3, 3, (168, 164, 150), height=0.6)
    box(s, 0, 10, size, 3, (184, 180, 166), height=2)  # sun visor
    dim(s, 0, 13, size, 2, 0.6)
    box(s, 0, 48, size, 2, (124, 88, 58), height=1.5)  # wooden rail
    dim(s, 0, 50, size, 2, 0.75)
    runs(s, 40, rust, 0.7, 0.1, 0.4, 2, 0.3)

    s = sheet.strip("white", 36, (204, 201, 188), rough=150)
    weather(s, 0.04, 70, 20)
    for k in range(16):
        dim(s, k * 128, 0, 1, 36, 0.82)
    runs(s, 60, rust, 0, 0.6, 0.45, 2, 0.5)
    blots(s, rust, 2.2, 0.45, 8, 7)
    s.shade(0, 0.9, 1, 1, 0.86)

    s = sheet.strip("buff", 48, (184, 144, 80), rough=160)
    weather(s, 0.05, 80, 24)
    for k in range(16):
        box(s, k * 128, 0, 8, 48, (160, 124, 68), height=1.5)
        dim(s, k * 128 + 8, 0, 2, 48, 0.72)
        for y in (6, 18, 30, 42):
            box(s, k * 128 + 3, y, 2, 2, (204, 166, 100), height=2)
    for y in (17, 30):
        box(s, 1638, y, 370, 1, (128, 98, 54))
    for k in range(24):
        box(s, 1638 + k * 16, 17, 3, 14, (206, 168, 104), height=2)
        dim(s, 1641 + k * 16, 17, 2, 14, 0.62)
    runs(s, 40, rust, 0, 0.6, 0.5, 3, 0.5)
    blots(s, rust, 2.4, 0.5, 9, 7)

    s = sheet.strip("funnel", 96, (184, 144, 80), rough=150)
    s.rect(0, 0.40, 1, 0.58, (150, 48, 40))
    s.rect(0, 0, 1, 0.24, (34, 34, 36))
    for k in range(16):
        dim(s, k * 128, 0, 2, 96, 0.76)
    for t in (0.03, 0.24, 0.40, 0.58, 0.80):  # hoops
        s.shade(0, t, 1, t + 0.02, 1.25)
        s.shade(0, t + 0.02, 1, t + 0.04, 0.7)
    for a in (0, 1024):  # ladder and steam pipe
        for x in (300, 326):
            box(s, a + x, 4, 3, 92, (150, 146, 132), height=2)
        for i in range(15):
            box(s, a + 300, 6 + i * 6, 28, 2, (160, 156, 142), height=2)
        box(s, a + 700, 0, 14, 96, (138, 134, 122), height=3)
        dim(s, a + 714, 0, 6, 96, 0.65)
    weather(s, 0.05, 90, 30)
    runs(s, 120, (44, 42, 40), 0.22, 0.1, 0.5, 12, 0.6)
    runs(s, 40, rust, 0.4, 0.4, 0.5, 6, 0.4)

    s = sheet.strip("tarpaulin", 60, (88, 94, 78), rough=215, grain=0.05)
    folds = noise(s, 26, 60)
    s.colour *= kit.np.clip(1 + 0.08 * folds, 0.7, 1.3)[..., None]
    s.height[:] = folds
    weather(s, 0.06, 80, 24)
    for k in range(16):
        dim(s, k * 128, 0, 2, 60, 0.70)
        box(s, k * 128 + 2, 0, 1, 60, (108, 113, 96), height=1)
        for y in (6, 50):  # patches of a newer cloth
            if rng.random() < 0.35:
                box(s, k * 128 + rng.integers(20, 80), y - rng.integers(0, 5), 24, 9, kit.np.array((88, 94, 78)) * rng.uniform(0.8, 1.2))
    for k in range(32):  # lashings
        line(s, k * 64, 8, k * 64 + 64, 52, 1.6, (150, 138, 108), 1)
        line(s, k * 64, 52, k * 64 + 64, 8, 1.6, (150, 138, 108), 1)
    for t in (0, 0.93):
        s.rect(0, t, 1, t + 0.07, (112, 106, 90), height=2)
    s.shade(0, 0.07, 1, 0.11, 0.65)
    for k in range(64):
        for y in (0, 56):
            box(s, k * 32 + 14, y, 5, 4, (74, 72, 66), height=2.5)

    s = sheet.strip("pipe", 36, (150, 150, 142), rough=140, metal=30)
    weather(s, 0.05, 60, 16)
    for k in range(16):
        box(s, k * 128, 0, 9, 36, (166, 166, 158), height=2)
        dim(s, k * 128 + 4, 0, 1, 36, 0.55)
        dim(s, k * 128 + 9, 0, 3, 36, 0.68)
        dim(s, k * 128 + 66, 0, 2, 36, 0.8)
    s.shade(0, 0, 1, 0.10, 1.12)
    s.shade(0, 0.86, 1, 1, 0.8)
    runs(s, 70, rust, 0, 0.6, 0.6, 3, 0.5)
    blots(s, rust, 2.2, 0.5, 10, 7)

    s = sheet.strip("yellow", 30, (196, 154, 56), rough=150)
    weather(s, 0.06, 60, 14)
    runs(s, 40, rust, 0, 0.7, 0.5, 3, 0.5)
    blots(s, (120, 100, 58), 1.6, 0.6, 14, 8)
    s = sheet.strip("dark", 24, (42, 42, 44), rough=190)
    weather(s, 0.10, 50, 12)

    s = sheet.strip("boat", 24, (198, 98, 44), rough=150)
    weather(s, 0.05, 60, 14)
    s.rect(0, 0.40, 1, 0.50, (214, 210, 196), height=1.5)
    s.shade(0, 0.50, 1, 0.58, 0.68)
    s.shade(0, 0.85, 1, 1, 0.75)
    for k in range(32):
        dim(s, k * 64, 0, 1, 24, 0.78)
        line(s, k * 64, 12, k * 64 + 32, 17, 1, (224, 220, 206))  # grab line
        line(s, k * 64 + 32, 17, k * 64 + 64, 12, 1, (224, 220, 206))

    paints = ((146, 62, 48), (54, 90, 128), (68, 108, 82), (178, 128, 60), (156, 158, 154))
    for name, colour in zip(BOXES, paints):
        s = sheet.strip(name, 54, colour, rough=160)
        for k in range(8):
            s.shade(k / 8, 0, (k + 1) / 8, 1, rng.uniform(0.88, 1.08))
        ribs(s, 128, 0.17, 1.0, 0.09, 0.91)
        weather(s, 0.05, 80, 26)
        runs(s, 60, rust, 0.05, 0.5, 0.65, 4, 0.6)
        blots(s, rust, 1.8, 0.7, 14, 10)
        tone = kit.np.array(colour)
        s.rect(0, 0, 1, 0.08, tone * 0.95, height=2)
        s.shade(0, 0.08, 1, 0.11, 0.62)
        s.rect(0, 0.91, 1, 1, tone * 0.62, height=2)
        for k in range(8):
            x = k * 256
            box(s, x, 0, 6, 54, tone * 0.72, height=2)
            dim(s, x + 6, 5, 2, 44, 0.65)
            for y in (0, 48):
                box(s, x, y, 8, 6, tone * 0.5, height=2)
            for a in (86, 134):  # pockets for the forklift
                box(s, x + a, 50, 14, 4, (30, 30, 31), height=-1)

    s = sheet.strip("hatch_ribs", 56, (126, 74, 58), rough=170, grain=0.04)
    weather(s, 0.07, 60, 20)
    for k in range(16):
        x = k * 128
        s.shade(k / 16, 0, (k + 1) / 16, 1, rng.uniform(0.9, 1.08))
        box(s, x, 0, 5, 56, (62, 42, 36), height=-2)
        for a in (32, 64, 96):
            box(s, x + a, 3, 5, 50, (146, 90, 71), height=2)
            dim(s, x + a + 5, 3, 3, 50, 0.66)
        box(s, x + 5, 27, 123, 3, (142, 87, 69), height=1.5)
        dim(s, x + 5, 30, 123, 2, 0.7)
        for y in (0, 50):
            for a in (18, 50, 82, 114):
                box(s, x + a, y, 7, 6, (176, 170, 152), height=2)
    blots(s, rust, 1.2, 0.5, 20, 12)

    s = sheet.strip("lifeboat", 40, (34, 36, 38), rough=150)
    for k in range(16):
        x = k * 128 + 64
        spot(s, x, 20, 61, 19, (212, 208, 194), height=1.5)
        spot(s, x, 19, 61, 17, (150, 146, 134))
        box(s, x - 60, 0, 120, 19, (34, 36, 38), height=0)
        spot(s, x, 19, 58, 17, (202, 100, 44), height=1.5)
        box(s, x - 61, 19, 122, 3, (226, 222, 208), height=2)
        half = s.colour[22:, k * 128:k * 128 + 128]
        half[(half == (202, 100, 44)).all(-1)] = (212, 208, 194)
        for a in (-34, -17, 0, 17, 34):
            box(s, x + a - 4, 9, 8, 5, (38, 46, 54), rough=50, height=-1)
        for a in (-40, 40):
            box(s, x + a - 1, 0, 2, 40, (150, 146, 134), height=2.5)
        dim(s, x - 50, 32, 100, 2, 0.8)
    weather(s, 0.04, 40, 14)

    s = sheet.strip("ladder", 24, (198, 195, 182), rough=150)
    for k in range(128):
        dim(s, k * 16 + 4, 4, 2, 16, 0.6)
        box(s, k * 16, 4, 4, 16, (112, 112, 108), height=2)
    for y in (2, 19):
        box(s, 0, y, size, 3, (112, 112, 108), height=2)
        dim(s, 0, y + 3, size, 1, 0.65)

    s = sheet.strip("deck_pipes", 56, (100, 58, 47), rough=170)
    for i, colour in enumerate((steel, (150, 58, 44), steel, (176, 142, 60), (92, 118, 104), steel)):
        y = 2 + i * 9
        for j, f in enumerate((0.8, 1.12, 1.25, 1.1, 0.9, 0.68)):
            box(s, 0, y + j, size, 1, kit.np.array(colour) * f, height=(0, 1.5, 2, 2, 1.5, 0)[j])
        dim(s, 0, y + 6, size, 2, 0.55)
        for k in range(16):
            x = k * 128 + i * 19 % 128
            box(s, x, y - 1, 5, 8, kit.np.array(colour) * 0.85, height=2.5)
            dim(s, x + 2, y - 1, 1, 8, 0.5)
            if (k + i) % 4 == 0:  # valve with its wheel
                spot(s, x + 40, y + 3, 6, 5, (168, 52, 40), 0.6, 3)
                box(s, x + 38, y + 2, 4, 3, (74, 74, 72), height=3)
    for k in range(16):
        box(s, k * 128 + 100, 0, 4, 2, (74, 48, 42))
    blots(s, rust, 1.5, 0.7, 14, 8)

    s = sheet.strip("chain", 20, (46, 42, 40), rough=180)
    for k in range(64):
        spot(s, k * 32 + 16, 10, 13, 7.5, (128, 108, 92), 0.52, 1.5)
        box(s, k * 32 + 15, 5, 2, 10, (128, 108, 92), height=1.5)  # stud
        box(s, (k * 32 - 9) % size, 8, 17, 4, (150, 128, 110), height=2.5)
    blots(s, rust, 0.8, 0.6, 12, 8)

    s = sheet.strip("winches", 48, (48, 46, 45), rough=165)
    for k in range(16):
        x, colour = k * 128, kit.np.array((92, 116, 104) if k % 2 else (150, 148, 138))
        for i in range(17):
            box(s, x + 24 + i * 3, 9, 2, 30, (134, 126, 112), height=1)
            box(s, x + 26 + i * 3, 9, 1, 30, (74, 68, 62))
        for y, f in ((9, 0.7), (14, 1.2), (26, 0.85), (34, 0.6)):
            dim(s, x + 24, y, 51, 5 if y != 14 else 9, f)
        for a in (16, 76):
            box(s, x + a, 3, 8, 43, colour, height=2)
            dim(s, x + a + 6, 3, 2, 43, 0.7)
        spot(s, x + 99, 20, 14, 13, colour * 0.92, height=2)  # motor
        for i in range(5):
            box(s, x + 88, 12 + i * 4, 22, 1, colour * 0.6)
        box(s, x + 88, 32, 24, 14, colour * 0.75, height=1)
        spot(s, x + 8, 22, 7, 9, (112, 108, 100), height=2)  # warping end
        spot(s, x + 8, 22, 4, 6, (150, 146, 136))
        box(s, x + 2, 44, 116, 4, colour * 0.6, height=1)
    blots(s, rust, 1.5, 0.6, 9, 7)

    s = sheet.strip("box_doors", 54, (90, 90, 88), rough=155)
    for k in range(40):
        x, colour = round(k * 51.2), kit.np.array(paints[k % 5]) * rng.uniform(0.92, 1.06)
        box(s, x, 0, 52, 54, colour * 0.78, height=2)
        for a in (4, 27):
            box(s, x + a, 4, 21, 45, colour, height=0)
            for y in (13, 24, 35):
                dim(s, x + a, y, 21, 2, 0.78)
            for b in (5, 14):
                dim(s, x + a + b + 2, 3, 1, 47, 0.6)
                box(s, x + a + b, 2, 2, 49, (172, 170, 162), height=2.5)
                box(s, x + a + b - 1, 30, 6, 2, (196, 194, 186), height=3)
                for y in (5, 45):
                    box(s, x + a + b - 1, y, 4, 2, (120, 118, 112), height=2.5)
        dim(s, x + 25, 4, 2, 45, 0.45)
        for a in (0, 46):
            for y in (0, 48):
                box(s, x + a, y, 5, 6, colour * 0.5, height=2)
    runs(s, 90, rust, 0.1, 0.6, 0.6, 2, 0.4)

    s = sheet.strip("hazard", 16, (196, 158, 50), rough=150)
    s.colour[((across + kit.np.arange(16)[:, None]) % 32) < 16] = (42, 41, 40)
    weather(s, 0.10, 20, 8)

    s = sheet.strip("railing", 40, (52, 54, 56), rough=160)
    grid = kit.np.arange(40)[:, None]
    s.colour[(((across + grid) % 8 == 0) | ((across - grid) % 8 == 0)) & (grid > 12)] = (84, 86, 84)
    for y in (1, 13, 25):
        box(s, 0, y, size, 3, (222, 219, 206), height=2)
    for k in range(64):
        box(s, k * 32, 0, 3, 40, (222, 219, 206), height=2)
    box(s, 0, 36, size, 4, (176, 172, 158), height=1.5)

    s = sheet.strip("bulkhead", 64, (204, 201, 188), rough=150)
    weather(s, 0.04, 60, 24)
    for k in range(16):
        x = k * 128
        dim(s, x, 0, 1, 64, 0.8)
        box(s, x + 14, 12, 28, 48, (176, 173, 160), height=1.5)
        box(s, x + 17, 15, 22, 42, (118, 94, 70) if k % 2 else (150, 152, 146), height=0)
        spot(s, x + 28, 25, 4.5, 4.5, (40, 48, 55), height=-1)
        for y in (20, 36, 50):
            box(s, x + 35, y, 6, 2, (96, 94, 88), height=2)
        box(s, x + 24, 5, 8, 4, (240, 226, 186), light=210, height=1.5)
        for i in range(6):  # louvred vent
            box(s, x + 54, 16 + i * 4, 22, 2, (120, 118, 110), height=1)
            box(s, x + 54, 18 + i * 4, 22, 2, (64, 63, 60), height=-1)
        if k % 2:
            box(s, x + 56, 46, 15, 13, (158, 44, 36), height=2)
        for a in (92, 108):
            box(s, x + a, 0, 2, 64, (132, 130, 122), height=2)
        for i in range(8):
            box(s, x + 92, 3 + i * 8, 18, 2, (140, 138, 130), height=2)
            dim(s, x + 94, 5 + i * 8, 14, 1, 0.7)
    runs(s, 60, rust, 0, 0.7, 0.45, 2, 0.4)
    s.shade(0, 0.94, 1, 1, 0.75)

    s = sheet.strip("rusty", 30, (132, 130, 122), rough=185, metal=20)
    for k in range(16):
        s.shade(k / 16, 0, (k + 1) / 16, 1, rng.uniform(0.85, 1.1))
    blots(s, (124, 72, 46), 0.0, 0.8, 34, 18)
    blots(s, (84, 50, 36), 0.9, 0.7, 14, 9)
    runs(s, 120, (92, 54, 38), 0, 0.7, 0.6, 4, 0.6)
    for k in range(16):
        dim(s, k * 128, 0, 2, 30, 0.65)

    s = sheet.strip("grating", 16, (44, 45, 46), rough=175)
    s.colour[:, ::4] = (118, 118, 112)
    s.height[:, ::4] = 1
    s.colour[3::5] = (140, 140, 133)
    s.rect(0, 0, 1, 0.12, (150, 149, 140), height=1.5)
    s.rect(0, 0.88, 1, 1, (150, 149, 140), height=1.5)

    sheet.strip("lamp", 8, (236, 222, 180), 90, 120).light[:] = 230

    s = sheet.strip("glass", 24, (190, 187, 174), rough=140)
    for k in range(64):
        tone = rng.uniform(0.8, 1.3)
        box(s, k * 32 + 2, 3, 28, 18, kit.np.array((40, 52, 60)) * tone, rough=40, spec=135, light=150 if rng.random() < 0.5 else 0, height=-1.5)
        line(s, k * 32 + 9, 19, k * 32 + 20, 5, 3, kit.np.array((66, 82, 92)) * tone)

    s = sheet.strip("rope", 16, (156, 134, 98), rough=215, grain=0.06)
    lay = kit.np.cos(2 * kit.np.pi * (across / 16 + kit.np.arange(16)[:, None] / 16)) * kit.np.ones((16, 1))
    turn = kit.np.sin(kit.np.pi * ((kit.np.arange(16)[:, None] % 8) + 0.5) / 8)  # two turns, one above the other
    s.colour *= ((0.90 + 0.14 * lay) * (0.55 + 0.5 * turn))[..., None]
    s.height[:] = lay * 0.5 + turn * 2

    s = sheet.strip("drums", 32, (38, 37, 36), rough=140, metal=40)
    for k in range(64):
        colour = kit.np.array(((58, 86, 114), (132, 60, 44), (70, 98, 74), (156, 124, 58), (106, 94, 82))[rng.integers(5)])
        for i in range(28):
            box(s, k * 32 + 2 + i, 1, 1, 31, colour * (1.2 - 0.0020 * (i - 9) ** 2))
        for y in (1, 11, 21, 30):
            box(s, k * 32 + 2, y, 28, 2, colour * 1.2, height=1.5)
            dim(s, k * 32 + 2, y + 2, 28, 1, 0.7)
    blots(s, rust, 1.7, 0.6, 8, 7)

    s = sheet.strip("crates", 44, (46, 42, 38), rough=205)
    for k in range(32):
        x, kind, tone = k * 64 + 2, k % 4, rng.uniform(0.85, 1.1)
        if kind in (0, 2):  # case with battens
            wood = kit.np.array((148, 118, 80)) * tone
            box(s, x, 1, 60, 43, wood, height=1)
            for i in range(1, 5):
                dim(s, x, 1 + i * 8, 60, 1, 0.62)
            if kind:
                line(s, x + 6, 38, x + 54, 7, 5, wood * 0.88, 2)
            for a in (0, 27, 54) if not kind else (0, 54):
                box(s, x + a, 1, 6, 43, wood * 0.86, height=2)
            for y in (1, 38):
                box(s, x, y, 60, 6, wood * 0.84, height=2)
            dim(s, x + 6, 7, 48, 2, 0.7)
        elif kind == 1:  # sacks
            for i in range(5):
                for j in range(4):
                    a = x - 1 + j * 15 + i % 2 * 2
                    spot(s, a + 7.5, 5.5 + i * 8.5, 7.5, 4.6, kit.np.array((172, 154, 118)) * rng.uniform(0.82, 1.08), height=1.5)
                    dim(s, a + 2, 9 + i * 8.5, 11, 1, 0.7)
        else:  # bales with bands
            for i in range(2):
                bale = kit.np.array((150, 138, 112)) * rng.uniform(0.85, 1.1)
                box(s, x, 1 + i * 22, 60, 21, bale, height=1.5)
                for a in (14, 30, 46):
                    box(s, x + a, 1 + i * 22, 2, 21, (84, 72, 58), height=0)
    weather(s, 0.05, 30, 14)

    s = sheet.strip("ore", 20, (112, 84, 66), rough=205, grain=0.14)
    lumps = noise(s, 7, 7)
    s.colour *= kit.np.clip(1 + 0.20 * lumps + 0.10 * noise(s, 120, 20), 0.5, 1.6)[..., None]
    s.height[:] = lumps * 0.8
    return sheet


def hull(p, long, wide, deck, side, floor, stations, sheer):
    """Boot-topped hull with flare at the bow. stations: (0 stern to 1 bow, width on deck, on the water)."""
    rows = []
    for t, top, water in stations:
        y = long / 2 - t * long
        lift = sheer * max(0, (t - 0.7) / 0.3) ** 1.5 + sheer * 0.3 * max(0, (0.12 - t) / 0.12)
        rake = 0.22 * max(0, (t - 0.9) / 0.1)  # the stem leans forward above the water
        w, v = wide / 2 * top, wide / 2 * water
        rows.append((t, ((v * 0.75, y, KEEL), (v, y, BOOT), (w, y - rake, deck + lift))))
    uv = p.sheet.uv
    for (ta, a), (tb, b) in zip(rows, rows[1:]):
        for i, strip, count in ((0, "boot", 3.0), (1, side, 1.5)):
            u = [ta * count, tb * count]
            quad = [b[i], a[i], a[i + 1], b[i + 1]]
            p.face(quad, [uv(strip, u[1], 1), uv(strip, u[0], 1), uv(strip, u[0], 0), uv(strip, u[1], 0)])
            # starts at the same corner as its twin, so that both sides split along the same diagonal
            mirror = [(-x, y, z) for x, y, z in (b[i], b[i + 1], a[i + 1], a[i])]
            p.face(mirror, [uv(strip, u[1], 1), uv(strip, u[1], 0), uv(strip, u[0], 0), uv(strip, u[0], 1)])
        low = 0.035  # bulwark: the deck lies below the edge, whose inner side is modelled too
        (wa, ya, za), (wb, yb, zb) = a[2], b[2]
        ia, ib = max(wa - 0.02, 0.004), max(wb - 0.02, 0.004)
        p.panel([(ib, yb, zb - low), (ia, ya, za - low), (-ia, ya, za - low), (-ib, yb, zb - low)], floor)
        for s in (1, -1):
            rail = [(s * wb, yb, zb), (s * wa, ya, za), (s * ia, ya, za - low), (s * ib, yb, zb - low)]
            p.panel(rail if s > 0 else rail[::-1], "white")
    for i, strip in ((0, "boot"), (1, side)):  # transom
        low, high = rows[0][1][i], rows[0][1][i + 1]
        p.panel([low, (-low[0], *low[1:]), (-high[0], *high[1:]), high], strip)
    for i, strip in ((0, "boot"), (1, side)):  # stem
        low, high = rows[-1][1][i], rows[-1][1][i + 1]
        p.panel([(-low[0], *low[1:]), low, high, (-high[0], *high[1:])], strip)
    w, y, z = rows[0][1][2]
    p.panel([(-w, y - 0.02, z - 0.035), (w, y - 0.02, z - 0.035), (w, y, z), (-w, y, z)], "white")
    return deck - 0.035


def mast(p, level, y, foot, top, reach, arms=((-1, -1), (-1, 1), (1, -1), (1, 1))):
    """Mast with derricks, stowed raised."""
    p.bar((0, y, foot), (0, y, top), 0.07, "buff", width_b=0.04)
    p.bar((-0.20, y, foot + (top - foot) * 0.72), (0.20, y, foot + (top - foot) * 0.72), 0.035, "buff")
    if level == 0:
        for side, way in arms:
            p.bar((side * 0.05, y + way * 0.04, foot + 0.10), (side * 0.16, y + way * reach, foot + 0.62), 0.028, "buff")
            p.bar((side * 0.16, y + way * reach, foot + 0.62), (side * 0.19, y, foot + (top - foot) * 0.72), 0.008, "dark")


def deckhouse(p, level, y0, y1, wide, foot, floors, funnel=None, step=0.17):
    """Superstructure; the wheelhouse on top looks towards the bow (-y)."""
    z = foot
    for i in range(floors):
        inset = 0.05 * i
        w = wide / 2 - inset * 0.6
        p.box(-w, y0 + inset, w, y1 - inset * 0.6, z, z + step, "house", "white")
        if level == 0:  # deck edge that throws a shadow
            p.box(-w - 0.025, y0 + inset - 0.03, w + 0.025, y1 - inset * 0.6 + 0.02, z + step - 0.012, z + step + 0.006, "white")
        z += step
    inset = 0.05 * floors
    w = wide / 2 - inset * 0.6
    back = y0 + inset + min(0.34, (y1 - y0) * 0.45)
    p.box(-w, y0 + inset, w, back, z, z + 0.15, "bridge", "white")
    if level < 2:
        p.bar((0, back - 0.05, z + 0.15), (0, back - 0.05, z + 0.42), 0.022, "white")
        if level == 0:
            p.bar((-0.09, back - 0.05, z + 0.34), (0.09, back - 0.05, z + 0.34), 0.022, "dark")
            for s in (-1, 1):
                p.box(s * (w - 0.06) - 0.035, back + 0.04, s * (w - 0.06) + 0.035, back + 0.27, z + 0.03, z + 0.085, "boat", "white")
    if funnel:
        y, r, high = funnel
        p.cylinder(0, y, z - 0.02, z + high, r, r * 0.92, (12, 8, 4)[level], "funnel", 1, cap="dark")
        return (0, y, z + high)
    return (0, back, z + 0.15)


SHIP = """		shader = "standard"
		additional_shader_defines = { "EMISSIVE_NIGHT" }
		shader_file = "gfx/FX/pdxmesh.shader\""""

ENTITY = """
entity = {
	name = "%(name)s_entity"
	pdxmesh = "%(name)s_mesh"

	cull_radius = 10

	default_state = "moving"
	state = {
		name = "moving"

		start_event = { time = 0 node = "funnel" particle = "infrastructure/ship_chimney" trigger_once = yes keep_particle = yes }
		start_event = { time = 0 node = "bow" particle = "ships/ship_water_front_01" trigger_once = yes keep_particle = yes }
		start_event = { time = 0 sound = { soundeffect = "event:/SFX/Vehicles/ships/steamboat" } keep_sound = yes }
	}
}
"""


def publish(folder, name, build, sheet, long, percent=(0.0, 8.0, 4.0)):
    if not kit.wanted(name):
        return
    shapes, settings, spots = [], [], None
    files = ["%s_%s.dds" % (TEXTURE, end) for end in ("diffuse", "normal", "properties")]
    for level in range(3):
        part, found = build(sheet, level)
        spots = spots or found
        shape = "%s_LOD_%dShape" % (name, level)
        shapes.append((shape, level, [part.finish("%s%d" % (name, level))], files, "standard"))
        settings.append(kit.SETTING.format(shape=shape, texture=TEXTURE, shading=SHIP))
    spots["bow"] = (0, -long / 2 + 0.1, 0.05)
    pdxblender.export_shapes(folder / (name + ".mesh"), shapes, percent, spots)
    levels = "".join("\t\tlod = { index = %d percent = %s }\n" % (i, p) for i, p in enumerate(percent) if i)
    text = "# Cold War Project: generated by tools/3d/ships.py\n\npdxmesh = {\n\tname = \"%s_mesh\"\n\tfile = \"%s.mesh\"\n\n" % (name, name)
    text += "\tlod_percentages = {\n" + levels + "\t}\n" + "".join(settings) + "}\n" + ENTITY % {"name": name}
    (folder / (name + ".asset")).write_bytes(text.encode("utf-8"))


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/infrastructure/ships"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    publish(out, "cwp_ship_freighter_01", kit.model("ship_freighter"), sheet, 7.2)
    publish(out, "cwp_ship_tanker_01", kit.model("ship_tanker"), sheet, 7.8)
    publish(out, "cwp_ship_container_01", kit.model("ship_container"), sheet, 8.4)


if __name__ == "__main__":
    main()
