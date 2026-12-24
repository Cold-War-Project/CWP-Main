"""Postwar warships for the fleet graphics, with the gun and missile mounts they fire from.

    blender --background --factory-startup --python tools/3d/warships.py -- [OUT_DIR]

Original models and textures. Lengths follow the vanilla ship whose foam, damage and sinking effects each
type uses in gfx/map/fleet_entities; bow at -y (game -z), starboard at -x, waterline at z = 0.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np

import docks
import kit
import pdxblender
import ships

TEXTURE = "cwp_warship_01"
LEAN = ((0, 0.80, 0.50), (0.05, 0.86, 0.66), (0.16, 0.95, 0.86), (0.32, 1, 1), (0.56, 0.98, 0.94), (0.70, 0.86, 0.72),
        (0.82, 0.66, 0.44), (0.91, 0.40, 0.20), (0.97, 0.16, 0.07), (1, 0.03, 0.02))
LEANER = (tuple(LEAN), tuple(LEAN[i] for i in (0, 2, 4, 6, 8, 9)), tuple(LEAN[i] for i in (0, 3, 5, 7, 9)))
BLUFF = ((0, 0.90, 0.55), (0.08, 1, 0.86), (0.30, 1, 1), (0.66, 1, 0.92), (0.80, 0.92, 0.62), (0.90, 0.72, 0.34), (0.97, 0.42, 0.10), (1, 0.12, 0.03))
BLUFFER = (tuple(BLUFF), tuple(BLUFF[i] for i in (0, 2, 3, 5, 7)), tuple(BLUFF[i] for i in (0, 3, 5, 7)))


def paint():
    """The trim sheet of all warships and mounts, 2048 x 2048. px is a strip's height; t runs from 0 (top) to 1 (bottom).

    Ship         side        176  hull above the water: plates, two rows of portholes, scuppers, rust; t > 0.93 black boot line
                 side_plain   64  the same without portholes, for modern hulls
                 boot         40  below the water: t < 0.22 black, then worn dark red with weed
                 antifoul     12  clean dark red bottom paint
                 waterline     8  plain white stripe
                 deck        112  steel deck: seams every 1/16, darker non-skid lanes, small fittings
                 teak         48  twelve planks with caulking, along s
                 flight      208  flight deck: tie-down points, tyre marks along s, patches (slab() lays it once across the ship)
                 nonskid      32  flight deck coating without any marks, for lifts, landing pads, walkways
    Houses       house       144  20 bays: door in 2, 7, 12, 17; louvre in 4, 9, 14, 19; ladder in 0, 10; hose in 6, 16; pipes in 8, 18; else window
                 house_plain  80  welded plate with a few small fittings
                 bridge       80  24 windows (t 0.22 to 0.58) with wipers, lit at night
                 funnel       96  t < 0.22 black, soot below it, ribs every 1/32, ladder every 1/4
                 gun          44  gun house plate: rivets along the edges, seam every 1/16, hatch every 1/8
                 composite    24  smooth radar-absorbing skin with faint tiles, for ships after 2000
                 grille       24  dark ventilation slats, framed every 1/32
    Sensors      array        96  8 flat radar faces, the middle of each at s = 1/16 + k/8
                 radar        40  16 framed panels of small aerial elements
                 lattice      80  crossed girders over a dark gap, 32 bays (masts, rotating aerials, catapults)
                 mast         16  steel with a rung every 1/128, for poles
                 steel, dark, glass, white, yellow   20, 20, 12, 20, 12  worn plain colours
                 lamp          8  signal lamp glass, bright at night
    Weapons      cells        80  32 x 2 launcher hatches
                 missile      12  pale body with a dark and a brown band every 1/32
    Boats, gear  raft, canister   32, 20  liferaft drums: raft one every 1/32, canister one every 1/64 with straps and dark gaps
                 orange, red   8,  8  safety equipment
                 crane, hazard 12, 12  crane yellow with chipped edges; yellow and black slanted stripes
                 net          16  rope net over a dark ground
                 solar        20  dark blue cells in thin frames
    Aircraft     jet, navy    80, 20  plain grey skin with panel lines, belly from t = 0.8; dark blue
                 plane, canopy 40, 12  finer grey skin with rivets and hatches; tinted glass with a frame every 1/32
                 helo         32  each 1/8: cabin door and two windows in the first half, plain tail skin in the second
    Submarines   sub         128  t = 0 is the top: walked deck to 0.22, limber holes at 0.25, then rubber tiles, some lost
    """
    class Trim(kit.Sheet):
        def save(self, folder, name):  # gloss needs no fine detail: half size keeps the three files at 10 MB
            p = self.props
            self.props = (p[::2, ::2] + p[1::2, ::2] + p[::2, 1::2] + p[1::2, 1::2]) / 4
            super().save(folder, name)
            self.props = p

    wide = 2048
    sheet = Trim(wide, seed=1947)
    rng = sheet.rng
    rust, salt, black = (104, 66, 44), (168, 170, 166), (30, 31, 34)

    # Tools. All sizes are in pixels; what runs over the right edge comes back in on the left.
    def cloud(h, sx, sy):
        """Soft noise around 0 that tiles, in blots of about sx by sy."""
        fx, fy = np.fft.fftfreq(wide)[None] * sx, np.fft.fftfreq(h)[:, None] * sy
        field = np.fft.ifft2(np.fft.fft2(rng.normal(size=(h, wide))) * np.exp(-20 * (fx ** 2 + fy ** 2))).real
        return field / field.std()

    def put(s, x, y, w, h, colour=None, tone=None, up=None, light=None, rough=None, mask=1.0):
        """Blend a box into the strip where mask (0..1) says so."""
        x, y, w, h = (int(round(v)) for v in (x, y, w, h))
        a, b = max(y, 0), min(y + h, s.pixels)
        if b <= a:
            return
        box = np.ix_(np.arange(a, b), np.arange(x, x + w) % wide)
        mask = np.broadcast_to(mask, (h, w))[a - y:b - y]
        if colour is not None:
            s.colour[box] += (np.array(colour, float) - s.colour[box]) * mask[..., None]
        if tone is not None:
            s.colour[box] *= (1 + (tone - 1) * mask)[..., None]
        for layer, value in ((s.height, up), (s.light, light), (s.props[..., 3], rough)):
            if value is not None:
                layer[box] += (value - layer[box]) * mask

    def disc(s, x, y, r, **look):
        v = np.arange(-math.ceil(r), math.ceil(r) + 1)
        put(s, x + v[0], y + v[0], len(v), len(v), mask=np.clip(r + 0.5 - np.hypot(v[None], v[:, None]), 0, 1), **look)

    def drip(s, x, y, long, w, colour=rust, much=0.5):
        """Streak that fades downwards."""
        long, w = max(int(long), 2), max(int(w), 1)
        put(s, x - w // 2, y, w, long, colour, mask=much * np.linspace(1, 0, long)[:, None] ** 1.3 * np.sin(np.pi * (np.arange(w) + 0.5) / w)[None])

    def drips(s, count, top, long, colour=rust, much=0.4, w=5):
        for _ in range(count):
            drip(s, rng.integers(wide), rng.uniform(*top) * s.pixels, rng.uniform(*long) * s.pixels, rng.integers(2, w + 1), colour, rng.uniform(0.4, 1) * much)

    def strip(name, pixels, colour, rough=165, grain=0.025, wear=0.045, **more):
        s = sheet.strip(name, pixels, colour, rough=rough, grain=grain, **dict(dict(spec=92), **more))
        s.colour *= (1 + wear * cloud(pixels, 40, 12) + wear * 0.6 * cloud(pixels, 7, 5))[..., None]
        s.props[..., 3] += 7 * cloud(pixels, 24, 10)
        return s

    def across(s, y, tone=0.82, up=0.6):
        put(s, 0, y, wide, 2, tone=tone, up=up)
        put(s, 0, y + 2, wide, 1, tone=1.07)

    def down(s, x, y, h, tone=0.84, up=0.6):
        put(s, x, y, 2, h, tone=tone, up=up)
        put(s, x + 2, y, 1, h, tone=1.07)

    def plates(s, rows, step, spread=0.055):
        """Welded plates, the joints of each row halfway along those of the last."""
        for i in range(rows):
            y, h = s.pixels * i / rows, s.pixels / rows
            for k in range(wide // step):
                x = k * step + i % 2 * step // 2
                put(s, x, y, step, h, tone=1 + rng.uniform(-spread, spread))
                down(s, x, y, h)
            if i:
                across(s, y)

    def frames(s, step, deep):
        """Plating dished in between the frames that carry it."""
        s.height -= deep * np.sin(np.pi * np.arange(wide) / step) ** 2 * np.sin(np.pi * np.linspace(0.04, 0.96, s.pixels))[:, None]

    def pipe(s, y, x=0, long=wide):
        put(s, x, y + 4, long, 2, tone=0.72)
        for i, (tone, up) in enumerate(((1.10, 1), (1.16, 2), (0.96, 2), (0.80, 1))):
            put(s, x, y + i, long, 1, tone=tone, up=up)

    def ladder(s, x, y, h, w=22):
        for a in (x, x + w - 3):
            put(s, a, y, 3, h, tone=1.18, up=2)
            put(s, a + 3, y, 2, h, tone=0.75)
        for v in np.arange(y + 4, y + h - 2, 8):
            put(s, x + 3, v, w - 6, 2, tone=1.18, up=2)
            put(s, x + 3, v + 2, w - 6, 2, tone=0.72)

    def louvre(s, x, y, w, h, body, slat=6):
        put(s, x - 2, y - 2, w + 4, h + 4, body, tone=1.10, up=1)
        put(s, x, y, w, h, body, tone=0.42, up=-2)
        for v in range(int(y) + 1, int(y + h) - 2, slat):
            put(s, x, v, w, slat // 2, body, tone=0.92, up=0)

    def window(s, x, y, w, h, frame, lit, rim=3):
        put(s, x - rim, y - rim, w + 2 * rim, h + 2 * rim, frame, up=1)
        on = 170 if rng.random() < lit else 0
        put(s, x, y, w, h, np.array((38, 46, 53)) * rng.uniform(0.75, 1.2), up=-1, light=on, rough=50)
        put(s, x, y, w, h * 0.3, tone=1.35)  # sky in the glass
        put(s, x - rim, y + h + rim, w + 2 * rim, 3, tone=0.70)

    # Hull
    for name, pixels, rows in (("side", 176, 4), ("side_plain", 64, 2)):
        s = strip(name, pixels, (108, 114, 116))
        k = pixels / 176
        plates(s, rows, 128)
        for x in range(32, wide, 64):
            put(s, x, 0, 1, pixels, tone=0.90)
        drips(s, 90, (0.0, 0.7), (0.10, 0.45), much=0.34)
        drips(s, 60, (0.0, 0.5), (0.2, 0.6), salt, 0.20, 7)
        drips(s, 40, (0.0, 0.4), (0.2, 0.5), black, 0.22, 9)
        for x in range(40, wide, 128):  # scuppers
            put(s, x, 10 * k, 12, 5 * k + 1, black, up=-2)
            drip(s, x + 6, 15 * k, rng.uniform(40, 110) * k, 11, salt if rng.random() < 0.4 else rust, 0.55)
        if name == "side":
            for i in range(32):
                for y, there in ((60, i % 8 != 7), (104, i % 8 in (0, 1, 4))):
                    if there:
                        x = i * 64 + 32
                        drip(s, x, y + 6, rng.uniform(12, 44), 6, much=0.6)
                        disc(s, x, y, 7, tone=0.74)
                        disc(s, x, y, 6, colour=(134, 140, 142), up=1)
                        disc(s, x, y, 4, colour=(32, 38, 44), up=-1, rough=60, light=165 if rng.random() < 0.4 else 0)
            for x in rng.integers(0, wide, 7):  # outfalls
                drip(s, x, 128, 38, 12, salt, 0.6)
                disc(s, x, 127, 4, colour=black, up=-2)
        low = np.linspace(0, 1, pixels)[:, None]
        put(s, 0, 0, wide, pixels, salt, mask=np.clip((low - 0.72) * 1.6, 0, 0.35) * np.clip(0.7 + 0.5 * cloud(pixels, 16, 10), 0, 1))
        put(s, 0, 0, wide, pixels, (92, 74, 56), mask=np.clip((low - 0.84) * 4, 0, 0.36) * np.clip(0.5 + 0.6 * cloud(pixels, 26, 6), 0, 1))
        put(s, 0, 0, wide, 3 * k + 1, tone=1.18, up=2)
        frames(s, 64, 2.6)
        put(s, 0, pixels * 0.93, wide, pixels, black)
    s = strip("boot", 40, (98, 40, 35), 175, 0.05, 0.10)
    put(s, 0, 9, wide, 31, (62, 66, 46), mask=np.clip(0.45 * cloud(31, 14, 9) - 0.15, 0, 0.5))
    drips(s, 60, (0.2, 0.5), (0.3, 0.8), (66, 60, 48), 0.5, 8)
    put(s, 0, 0, wide, 9, black)
    s = strip("antifoul", 12, (92, 32, 30), 170, 0.035, 0.06)
    for x in range(0, wide, 128):
        down(s, x, 0, 16, 0.8)

    # Decks
    s = strip("deck", 112, (77, 81, 83), 205, 0.045, 0.06)
    plates(s, 4, 256, 0.05)
    for y in (18, 74):  # non-skid lanes
        for x in range(0, wide, 128):
            put(s, x + 5, y, 118, 20, (58, 61, 63), rough=225, mask=0.80)
    for k in range(16):
        down(s, k * 128, 0, 112, 0.66)
    put(s, 0, 0, wide, 112, (96, 82, 68), mask=np.clip(0.32 * cloud(112, 22, 12) - 0.28, 0, 0.45))
    for k in range(64):  # pad eyes, valve covers, mushroom vents
        x, y = k * 32 + rng.integers(6, 26), rng.choice([8, 46, 64, 102])
        r = rng.choice([2, 2, 3, 4])
        disc(s, x + 1, y + 2, r + 1, tone=0.62)
        disc(s, x, y, r, colour=(98, 103, 105), up=2)
    for x in (300, 812, 1324, 1836):  # flush hatches
        put(s, x, 44, 34, 24, tone=0.60, up=0)
        put(s, x + 2, 46, 30, 20, (88, 93, 95), up=2)
        put(s, x + 6, 55, 22, 2, tone=0.75, up=1)
    s = strip("teak", 48, (136, 114, 86), 205, 0.05, 0.06, spec=70)
    for i in range(12):
        at = rng.integers(0, 128)
        for k in range(16):
            x = at + k * 128
            put(s, x, i * 4, 128, 4, tone=rng.uniform(0.84, 1.12))
            put(s, x, i * 4, 2, 4, (48, 42, 36), up=-1)
        put(s, 0, i * 4, wide, 1, (58, 50, 42), up=-1, mask=0.85)
    s = strip("flight", 208, (57, 59, 61), 220, 0.06, 0.07, spec=80)
    for k in range(32):  # sheets of coating, laid at different times
        for i in range(8):
            put(s, k * 64, i * 26, 64, 26, tone=rng.uniform(0.92, 1.08))
    for _ in range(26):
        x, y, w, h = rng.integers(wide), rng.integers(8, 184), rng.integers(30, 150), rng.integers(8, 26)
        put(s, x, y, w, h, tone=rng.choice([0.80, 0.87, 1.08, 1.14]))
    for k in range(16):
        put(s, k * 128, 0, 1, 208, tone=0.70, up=-1)
    for i in range(1, 8):
        put(s, 0, i * 26, wide, 1, tone=0.76, up=-1)
    for _ in range(150):  # tyre marks, thickest along the middle
        w, h = int(rng.integers(60, 520)), int(rng.integers(1, 4))
        put(s, rng.integers(wide), np.clip(rng.normal(104, 38), 4, 202), w, h, (24, 24, 26), mask=rng.uniform(0.25, 0.65) * np.sin(np.linspace(0.05, 3.09, w))[None])
    put(s, 0, 0, wide, 208, (40, 38, 36), mask=np.clip(0.35 * cloud(208, 20, 9) - 0.42, 0, 0.6))  # oil
    for i in range(17):  # tie-down points
        for k in range(128):
            put(s, k * 16 + i % 2 * 8, 6 + i * 12, 3, 2, (22, 23, 24), up=-1, mask=0.7)
    s = strip("nonskid", 32, (60, 62, 64), 228, 0.09, 0.05, spec=75)
    s.height += np.abs(cloud(32, 2, 2)) * 0.5
    for x in range(0, wide, 256):
        put(s, x, 0, 2, 32, tone=0.72)

    # Houses
    grey = (118, 124, 125)
    s = strip("house", 144, grey)
    plates(s, 2, 256, 0.05)
    drips(s, 46, (0.05, 0.6), (0.1, 0.35), much=0.36)
    drips(s, 30, (0.0, 0.3), (0.2, 0.6), black, 0.20, 9)
    pipe(s, 12)
    pipe(s, 21, 200, 1300)
    for k in range(32):
        put(s, k * 64 + 20, 10, 4, 16, tone=0.86, up=2)
    frames(s, 128, 1.6)
    for k in range(20):
        x = k * wide / 20
        if k % 5 == 2:  # door with clips, port and lamp
            put(s, x + 21, 48, 45, 90, tone=0.70)
            put(s, x + 22, 49, 41, 87, (136, 142, 143), up=2)
            put(s, x + 25, 52, 35, 81, (104, 110, 113), up=-1)
            put(s, x + 28, 55, 29, 75, (114, 120, 122), up=1)
            for y in (64, 92, 120):
                put(s, x + 26, y, 6, 3, (66, 70, 72), up=2)
                put(s, x + 53, y, 6, 3, (66, 70, 72), up=2)
            window(s, x + 38, 66, 9, 10, (90, 96, 98), 0.6, 2)
            put(s, x + 38, 36, 9, 6, (226, 214, 176), up=2, light=215)
        elif k % 5 == 4:
            louvre(s, x + 8, 36, 66, 44, grey)
            drip(s, x + 40, 83, 40, 40, black, 0.30)
        elif k % 2:
            window(s, x + 27, 62, 22, 20, (138, 144, 145), 0.6)
            drip(s, x + 28, 88, 26, 4, much=0.5)
        elif k % 10 == 0:
            ladder(s, x + 30, 0, 137)
        elif k % 5 == 1:  # hose on its rack, extinguisher
            disc(s, x + 40, 78, 13, tone=0.68)
            for r, tone in ((12, (124, 44, 36)), (9, (150, 60, 46)), (6, (110, 40, 34)), (3, (70, 74, 76))):
                disc(s, x + 40, 76, r, colour=tone, up=2)
            put(s, x + 66, 72, 8, 24, (138, 38, 32), up=3)
            put(s, x + 74, 74, 3, 24, tone=0.70)
        else:  # risers and a junction box
            for a in (24, 32, 40):
                put(s, x + a, 24, 4, 112, tone=1.12, up=2)
                put(s, x + a + 4, 24, 2, 112, tone=0.72)
            put(s, x + 56, 60, 22, 28, (106, 112, 114), up=3)
            put(s, x + 56, 88, 22, 3, tone=0.65)
    put(s, 0, 0, wide, 144, (84, 76, 66), mask=np.clip(np.linspace(-2.6, 0.45, 144), 0, 0.4)[:, None] * np.clip(0.6 + 0.5 * cloud(144, 18, 10), 0, 1))
    put(s, 0, 137, wide, 7, tone=0.70, up=1)
    s = strip("house_plain", 80, (119, 125, 126))
    plates(s, 2, 256, 0.045)
    drips(s, 40, (0.0, 0.6), (0.15, 0.5), much=0.30)
    drips(s, 24, (0.0, 0.2), (0.3, 0.8), black, 0.18, 9)
    for k in range(16):
        x, y = k * 128 + rng.integers(20, 90), rng.integers(14, 58)
        put(s, x + 1, y + 2, 10, 8, tone=0.68)
        put(s, x, y, 10, 8, (112, 118, 120), up=2)
    frames(s, 128, 1.3)
    put(s, 0, 0, wide, 2, tone=1.14)
    put(s, 0, 76, wide, 4, tone=0.74)
    s = strip("bridge", 80, grey, 155)
    drips(s, 40, (0.62, 0.75), (0.1, 0.35), much=0.35)
    across(s, 10)
    across(s, 66)
    put(s, 0, 12, wide, 3, tone=0.70)
    for k in range(24):
        x = k * wide / 24
        window(s, x + 9, 20, 69, 24, (92, 98, 101), 0.7, 3)
        for i in range(13):  # wiper
            put(s, x + 34 + i, 41 - i, 2, 2, (16, 17, 18), light=0)
        put(s, x + 3, 16, 2, 33, tone=0.70, up=1)
    pipe(s, 55)
    s = strip("funnel", 96, (120, 126, 128))
    drips(s, 30, (0.2, 0.6), (0.2, 0.5), much=0.40)
    for x in range(0, wide, 64):
        put(s, x, 0, 4, 96, tone=1.12, up=2)
        put(s, x + 4, 0, 2, 96, tone=0.72)
    for y in (34, 64, 90):
        put(s, 0, y, wide, 3, tone=1.08, up=1)
        put(s, 0, y + 3, wide, 2, tone=0.80)
    for x in range(148, wide, 512):
        ladder(s, x, 21, 75)
    for x in range(338, wide, 512):
        louvre(s, x, 42, 34, 18, (120, 126, 128))
    put(s, 0, 0, wide, 96, (34, 34, 36), mask=np.clip(1.05 - np.linspace(0, 2.3, 96)[:, None] + 0.12 * cloud(96, 10, 20), 0, 0.8))
    put(s, 0, 0, wide, 21, (36, 37, 39), mask=0.92)
    s = strip("gun", 44, (118, 124, 126), 155)
    drips(s, 40, (0.0, 0.5), (0.2, 0.6), much=0.32)
    for x in range(0, wide, 128):
        put(s, x, 0, 128, 44, tone=rng.uniform(0.94, 1.05))
        down(s, x, 0, 44)
    for x in range(4, wide, 8):
        for y in (3, 38):
            put(s, x, y, 2, 2, tone=1.22, up=2)
            put(s, x, y + 2, 2, 1, tone=0.70)
    for x in range(48, wide, 256):  # hatch with hinges and handle
        put(s, x - 1, 9, 32, 27, tone=0.62)
        put(s, x, 10, 28, 24, (128, 134, 136), up=2)
        put(s, x + 3, 13, 22, 18, (112, 118, 120), up=1)
        for y in (13, 27):
            put(s, x - 4, y, 7, 4, (84, 89, 91), up=3)
        put(s, x + 20, 20, 3, 6, (60, 63, 65), up=3)
    s = strip("composite", 24, (98, 104, 107), 185, 0.015, 0.025, spec=70)
    for x in range(0, wide, 64):
        put(s, x, 0, 64, 24, tone=rng.uniform(0.96, 1.03))
        put(s, x, 0, 1, 24, tone=0.84)
    put(s, 0, 12, wide, 1, tone=0.86)
    s = strip("grille", 24, (30, 32, 34), 190)
    for y in range(1, 24, 4):
        put(s, 0, y, wide, 2, (78, 83, 86), up=1)
    for x in range(0, wide, 64):
        put(s, x, 0, 5, 24, (100, 106, 108), up=2)

    # Sensors and fittings
    s = strip("array", 96, grey)
    drips(s, 30, (0.0, 0.5), (0.2, 0.5), much=0.28)
    for x in range(0, wide, 256):
        down(s, x, 0, 96)
    gx, gy = np.meshgrid(np.arange(124) - 61.5, np.arange(82) - 40.5)
    far = np.maximum(np.maximum(abs(gx) / 60, abs(gy) / 39), (abs(gx) / 60 + abs(gy) / 39) / 1.55)  # cut corners
    for k in range(8):
        x = k * 256 + 66
        put(s, x + 2, 10, 124, 82, tone=0.62, mask=far < 1)
        put(s, x, 7, 124, 82, (92, 97, 99), up=3, mask=far < 1)
        put(s, x, 7, 124, 82, (146, 147, 138), up=2, mask=far < 0.88)
        put(s, x, 7, 124, 82, tone=0.88, up=1, mask=(far < 0.84) & ((gx.astype(int) % 6 == 0) | (gy.astype(int) % 6 == 0)))
        for y in (30, 58):
            put(s, x - 22, y, 10, 14, (106, 112, 114), up=2)
    s = strip("radar", 40, (54, 58, 60))
    for x in range(0, wide, 8):
        for y in range(3, 36, 7):
            put(s, x + 2, y, 5, 5, (128, 134, 134), up=2)
            put(s, x + 3, y + 2, 3, 1, (70, 74, 76), up=1)
    for x in range(0, wide, 128):
        put(s, x, 0, 6, 40, (112, 118, 120), up=3)
    for y in (0, 37):
        put(s, 0, y, wide, 3, (112, 118, 120), up=3)
    s = strip("lattice", 80, (36, 39, 42), 175)
    u, v = np.meshgrid(np.arange(wide) % 64 / 64, np.linspace(0, 1, 80))
    cross = np.minimum(abs(u - v), abs(u - 1 + v)) < 0.055
    put(s, 0, 0, wide, 80, (98, 104, 107), up=1, mask=cross)
    put(s, 0, 0, wide, 80, (118, 124, 126), up=2, mask=(u < 0.10) | (v < 0.09) | (v > 0.91) | (abs(v - 0.5) < 0.035))
    drips(s, 40, (0.0, 0.6), (0.1, 0.4), much=0.35)
    s = strip("mast", 16, (100, 105, 108), 140, metal=40)
    for x in range(0, wide, 16):
        put(s, x, 4, 3, 8, tone=1.30, up=2)
        put(s, x + 3, 4, 2, 8, tone=0.62)
    s = strip("steel", 20, (97, 102, 105), 140, metal=50)
    drips(s, 40, (0.0, 0.5), (0.3, 0.8), much=0.30)
    s = strip("dark", 20, (42, 44, 46), 190, wear=0.08)
    strip("glass", 12, (32, 41, 49), 60, wear=0.10, spec=115)
    s = strip("white", 20, (184, 185, 178), 155)
    drips(s, 50, (0.0, 0.5), (0.3, 0.8), much=0.26)
    strip("waterline", 8, (186, 186, 178), 165, wear=0.06)
    s = strip("canister", 20, (180, 177, 164), 150)
    for x in range(0, wide, 32):
        put(s, x, 0, 32, 20, tone=rng.uniform(0.92, 1.04))
        for a in (9, 21):
            put(s, x + a, 0, 2, 20, (74, 77, 78), up=2)
        put(s, x + 15, 0, 1, 20, tone=0.78, up=-1)
        put(s, x, 0, 3, 20, (44, 46, 48), up=-2)
        put(s, x + 29, 0, 3, 20, tone=0.80)
    put(s, 0, 15, wide, 5, tone=0.78)
    s = strip("raft", 32, (178, 175, 162), 155)
    for x in range(0, wide, 64):
        put(s, x, 0, 64, 32, tone=rng.uniform(0.93, 1.04))
        put(s, x, 0, 8, 32, (92, 95, 94), up=-1)
        for a in (22, 46):
            put(s, x + a, 0, 3, 32, (120, 121, 114), up=1)
        put(s, x + 35, 0, 1, 32, tone=0.76)
    put(s, 0, 25, wide, 7, tone=0.80)
    strip("orange", 8, (188, 84, 34), 160, wear=0.06)
    strip("red", 8, (138, 36, 30), 150, wear=0.06)
    s = strip("yellow", 12, (178, 145, 54), 180, wear=0.06)
    strip("lamp", 8, (222, 214, 184), 70, wear=0.02).light[:] = 235
    s = strip("crane", 12, (172, 132, 44), 165, wear=0.07)
    put(s, 0, 0, wide, 12, (92, 68, 48), mask=np.clip(0.9 * cloud(12, 5, 3) - 1.2, 0, 0.8))
    s = strip("hazard", 12, (176, 142, 50), 175)
    x, y = np.meshgrid(np.arange(wide), np.arange(12))
    put(s, 0, 0, wide, 12, (30, 31, 32), mask=(x + y) % 32 < 16)
    s = strip("net", 16, (40, 41, 40), 220)
    x, y = np.meshgrid(np.arange(wide), np.arange(16))
    put(s, 0, 0, wide, 16, (132, 124, 104), up=2, mask=((x + y) % 8 < 2) | ((x - y) % 8 < 2))
    s = strip("solar", 20, (24, 32, 52), 70, wear=0.05, spec=120)
    for x in range(0, wide, 8):
        put(s, x, 0, 1, 20, (62, 72, 92))
    put(s, 0, 10, wide, 1, (62, 72, 92))
    for x in range(0, wide, 64):
        put(s, x, 0, 3, 20, (132, 136, 138), up=2)
    put(s, 0, 0, wide, 2, (132, 136, 138), up=2)

    # Weapons
    s = strip("cells", 80, (84, 89, 92), 175)
    for k in range(32):
        x = k * 64
        put(s, x + 30, 0, 2, 80, tone=0.9)
        put(s, x + 58, 2, 3, 76, (48, 51, 53), up=-1)  # gas outlet
        for y in (7, 47):
            put(s, x + 7, y, 50, 28, tone=0.55, up=-1)
            put(s, x + 8, y + 1, 46, 24, np.array((112, 118, 120)) * rng.uniform(0.92, 1.05), up=2)
            put(s, x + 11, y + 4, 40, 18, tone=0.93, up=1)
            put(s, x + 8, y + 12, 46, 2, (62, 66, 68), up=-1)
            for a in (14, 42):
                put(s, x + a, y - 2, 6, 5, (70, 74, 76), up=3)
    s = strip("missile", 12, (186, 187, 180), 130)
    for x in range(0, wide, 64):
        put(s, x + 8, 0, 4, 12, (54, 56, 58))
        put(s, x + 40, 0, 5, 12, (112, 74, 42))
        put(s, x + 26, 0, 1, 12, tone=0.70)
    put(s, 0, 9, wide, 3, tone=0.84)

    # Aircraft
    for name, pixels, colour, step in (("jet", 80, (134, 139, 142), 64), ("plane", 40, (136, 141, 143), 32), ("navy", 20, (46, 57, 78), 32)):
        s = strip(name, pixels, colour, 135, 0.015, 0.035)
        for i in range(3):
            y, h = pixels * i / 3, pixels / 3
            for k in range(wide // step):
                x = k * step + i * step // 3
                put(s, x, y, step, h, tone=rng.uniform(0.95, 1.04))
                put(s, x, y, 1, h, tone=0.66, up=-1)
                if name == "plane":
                    for a in range(4, step, 4):
                        put(s, x + a, y + 2, 1, 1, tone=0.80)
                    if k % 5 == i:
                        put(s, x + 8, y + 4, 14, 7, tone=0.72, up=-1)
                        put(s, x + 9, y + 5, 12, 5, tone=1.36, up=0)
            if i:
                put(s, 0, y, wide, 1, tone=0.68, up=-1)
        drips(s, 30, (0.0, 0.7), (0.1, 0.3), black, 0.25, 7)
        put(s, 0, pixels * 0.8, wide, pixels, tone=0.80)
    s = strip("canopy", 12, (30, 42, 50), 45, wear=0.06, spec=130)
    put(s, 0, 2, wide, 3, tone=1.6)
    for x in range(0, wide, 64):
        put(s, x, 0, 4, 12, (96, 101, 104), up=1)
    s = strip("helo", 32, (118, 124, 126), 145, 0.015)
    for x in range(0, wide, 32):
        put(s, x, 0, 1, 32, tone=0.72, up=-1)
    for x in range(0, wide, 256):
        put(s, x + 40, 4, 38, 24, tone=0.60, up=-1)
        put(s, x + 41, 5, 36, 22, (124, 130, 132), up=1)
        for a in (12, 52, 92):
            window(s, x + a, 8, 16, 9, (80, 85, 88), 0.3, 1)
        put(s, x + 34, 3, 56, 1, tone=0.55)
        put(s, x + 160, 12, 18, 8, tone=0.72)
    put(s, 0, 27, wide, 5, tone=0.80)

    # Submarines. body() stretches this strip to a quarter along the hull, so its details are drawn long
    s = strip("sub", 128, (37, 40, 43), 175, 0.045, 0.10)
    for i in range(8):
        for x in range(0, wide, 32):
            put(s, x, i * 16, 32, 16, tone=rng.uniform(0.90, 1.10))
            put(s, x, i * 16, 1, 16, tone=0.72, up=-0.5)
            if i > 2 and rng.random() < 0.03:  # tile gone
                put(s, x + 1, i * 16 + 1, 31, 15, (47, 45, 43), up=-1)
        put(s, 0, i * 16, wide, 1, tone=0.72, up=-0.5)
    put(s, 0, 0, wide, 128, (74, 78, 74), mask=np.clip(0.26 * cloud(128, 50, 8) - 0.12, 0, 0.4))
    drips(s, 60, (0.25, 0.6), (0.1, 0.4), (84, 86, 80), 0.35, 14)
    put(s, 0, 0, wide, 28, tone=1.25)
    for x in range(20, wide, 128):  # limber holes in groups of three
        for a in (0, 28, 56):
            put(s, x + a, 31, 18, 4, (12, 13, 14), up=-2)
            drip(s, x + a + 9, 35, 26, 16, (84, 86, 80), 0.4)
    for x in range(96, wide, 256):  # deck hatches and cleats
        disc(s, x, 9, 6, tone=0.66, up=1)
        put(s, x + 90, 18, 16, 3, tone=1.5, up=2)
    return sheet


# Pieces

def hull(p, long, wide, deck, stations, sheer):
    """ships.hull with a bottom; p.rise(y) then tells how far the deck has risen at y."""
    def rise(y):
        t = 0.5 - y / long
        for (a, *_), (b, *_) in zip(stations, stations[1:]):
            if a <= t <= b:
                high = [sheer * max(0, (s - 0.7) / 0.3) ** 1.5 + sheer * 0.3 * max(0, (0.12 - s) / 0.12) for s in (a, b)]
                return high[0] + (high[1] - high[0]) * (t - a) / (b - a)
        return 0
    p.rise = rise
    keel = [(wide / 2 * water * 0.75, long / 2 - t * long) for t, _, water in stations]
    for (wa, ya), (wb, yb) in zip(keel, keel[1:]):
        p.panel([(-wa, ya, ships.KEEL), (wa, ya, ships.KEEL), (wb, yb, ships.KEEL), (-wb, yb, ships.KEEL)], "boot")
    return ships.hull(p, long, wide, deck, "side", "deck", stations, sheer)


def rise(p, y):
    return p.rise(y) if hasattr(p, "rise") else 0


def block(p, y0, y1, w, z0, z1, w1=None, a=0.0, b=0.0, side="house", top="deck", x=0.0):
    """Deckhouse centred on x whose walls may lean in: w to w1 wide, the front by a, the back by b."""
    w, v = w / 2, (w if w1 is None else w1) / 2
    low = [(x - w, y0, z0), (x + w, y0, z0), (x + w, y1, z0), (x - w, y1, z0)]
    high = [(x - v, y0 + a, z1), (x + v, y0 + a, z1), (x + v, y1 - b, z1), (x - v, y1 - b, z1)]
    names = side if isinstance(side, tuple) else (side,) * 4
    for i in range(4):
        j = (i + 1) % 4
        p.panel([low[i], low[j], high[j], high[i]], names[i])
    p.flat(x - v, y0 + a, x + v, y1 - b, z1, top)


def slab(p, outline, z0, z1, top, side):
    """Flat plate of any outline, seen from above and below."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1]))
    ring = list(outline) if area > 0 else list(outline)[::-1]
    uv, scale = p.sheet.uv, 1 / 16.0
    low = min(q[0] for q in ring)
    wide = max(q[0] for q in ring) - low
    marks = [uv(top, q[1] * scale + 0.5, (q[0] - low) / wide) for q in ring]
    p.face([(x, y, z1) for x, y in ring], marks)
    p.face([(x, y, z0) for x, y in ring[::-1]], [uv("dark", 0.1 * i, 0.5) for i in range(len(ring))])
    for a, b in zip(ring, ring[1:] + ring[:1]):
        p.wall_of(a, b, z0, z1, side)


def line(p, a, b, z, width, strip="white", dash=0.0):
    a, b = np.array(a, float), np.array(b, float)
    long = np.linalg.norm(b - a)
    along = (b - a) / long
    side = np.array([along[1], -along[0]]) * width / 2
    spans = [(0, long)] if not dash else [(s, min(s + dash, long)) for s in np.arange(0, long, dash * 2)]
    for s, e in spans:
        q, r = a + along * s, a + along * e
        p.panel([(*(q + side), z), (*(r + side), z), (*(r - side), z), (*(q - side), z)][::1], strip)


def blade(p, points, strip):
    """Thin flat part with both faces."""
    n = sum(np.cross(np.subtract(a, points[0]), np.subtract(b, points[0])) for a, b in zip(points[1:], points[2:]))  # holds for hollow outlines too
    n = n / np.linalg.norm(n) * 0.004
    quad = list(points) + [points[-1]] * (4 - len(points))
    for s in (1, -1):
        q = [tuple(np.add(v, n * s)) for v in (points if s > 0 else points[::-1])]
        uv = p.sheet.uv
        p.face(q, [uv(strip, 0.02 + 0.05 * i, (0.2, 0.2, 0.7, 0.7)[i % 4]) for i in range(len(q))])


def jet(p, level, x, y, z, turn, size=0.80, strip="jet", swept=True):
    if level == 2:
        return
    p.at(x, y, z, turn)
    s = size
    p.bar((0, 0.46 * s, 0.10 * s), (0, -0.28 * s, 0.10 * s), 0.13 * s, strip, 0.12 * s, caps=True)
    p.bar((0, -0.28 * s, 0.10 * s), (0, -0.52 * s, 0.085 * s), 0.12 * s, strip, 0.11 * s, width_b=0.02 * s)
    if level == 0:
        p.bar((0, -0.16 * s, 0.165 * s), (0, -0.32 * s, 0.150 * s), 0.07 * s, "glass", 0.05 * s, width_b=0.03 * s, caps=True)
    if level == 0:
        for u, v in ((0, -0.30), (-0.05, 0.14), (0.05, 0.14)):  # undercarriage
            p.box((u - 0.012) * s, (v - 0.02) * s, (u + 0.012) * s, (v + 0.02) * s, 0, 0.06 * s, "dark")
    back = 0.34 if swept else 0.10
    for side in (-1, 1):
        wing = [(side * 0.05 * s, -0.12 * s, 0.09 * s), (side * 0.36 * s, (back - 0.12) * s, 0.09 * s), (side * 0.36 * s, (back + 0.02) * s, 0.09 * s), (side * 0.05 * s, 0.24 * s, 0.09 * s)]
        blade(p, wing, strip)
        tail = [(side * 0.05 * s, 0.30 * s, 0.10 * s), (side * 0.20 * s, 0.42 * s, 0.10 * s), (side * 0.20 * s, 0.50 * s, 0.10 * s), (side * 0.05 * s, 0.48 * s, 0.10 * s)]
        blade(p, tail, strip)
    for f in ((-0.055, 0.055) if swept and level == 0 else (0,)):
        blade(p, [(f * s, 0.26 * s, 0.14 * s), (f * 1.5 * s, 0.40 * s, 0.32 * s), (f * 1.5 * s, 0.50 * s, 0.32 * s), (f * s, 0.46 * s, 0.14 * s)], strip)
    if not swept and level == 0:
        blade(p, [(-0.13 * s, -0.525 * s, 0.09 * s), (0.13 * s, -0.525 * s, 0.09 * s), (0.13 * s, -0.525 * s, 0.11 * s), (-0.13 * s, -0.525 * s, 0.11 * s)], "dark")
    p.at()


def helicopter(p, level, x, y, z, turn, size=0.70, strip="jet"):
    if level == 2:
        return
    p.at(x, y, z, turn)
    s = size
    p.bar((0, 0.14 * s, 0.13 * s), (0, -0.34 * s, 0.12 * s), 0.16 * s, strip, 0.18 * s, width_b=0.10 * s, caps=True)
    p.bar((0, 0.14 * s, 0.16 * s), (0, 0.56 * s, 0.17 * s), 0.07 * s, strip, 0.08 * s, width_b=0.03 * s)
    blade(p, [(0, 0.46 * s, 0.17 * s), (0, 0.56 * s, 0.32 * s), (0, 0.62 * s, 0.32 * s), (0, 0.57 * s, 0.17 * s)], strip)
    if level == 0:
        p.box(-0.055 * s, -0.30 * s, 0.055 * s, -0.20 * s, 0.17 * s, 0.215 * s, "glass")
        for a in (0.4, 0.4 + math.pi / 2):
            c, d = math.cos(a) * 0.48 * s, math.sin(a) * 0.48 * s
            p.bar((-c, -d - 0.05 * s, 0.26 * s), (c, d - 0.05 * s, 0.26 * s), 0.035 * s, "dark", 0.010 * s)
        p.bar((0, -0.05 * s, 0.2 * s), (0, -0.05 * s, 0.265 * s), 0.04 * s, "dark")
    p.at()


def pole(p, level, y, z, top, x=0.0, arms=2, strip="steel"):
    p.bar((x, y, z), (x, y, top), 0.055, strip, width_b=0.022)
    if level == 0:
        for k in range(arms):
            h = top - 0.10 - 0.15 * k
            p.bar((x - 0.15 - 0.05 * k, y, h), (x + 0.15 + 0.05 * k, y, h), 0.016, strip)


def lattice(p, level, y, z, top, foot=0.26, head=0.10, x=0.0):
    if level == 0:
        for a in (-1, 1):
            for b in (-1, 1):
                p.bar((x + a * foot / 2, y + b * foot / 2, z), (x + a * head / 2, y + b * head / 2, top), 0.022, "steel")
    p.bar((x, y, z), (x, y, top), foot * 0.72, "lattice", width_b=head * 0.8)


def air_search(p, level, y, z, wide=0.44, high=0.17, x=0.0, turn=20):
    """Rotating radar aerial, drawn standing still."""
    if level == 2:
        return
    p.at(x, y, z, turn)
    p.bar((0, 0, 0), (0, 0, 0.08), 0.035, "dark")
    p.box(-wide / 2, -0.015, wide / 2, 0.015, 0.06, 0.06 + high, "lattice")
    p.at()


def dome(p, level, x, y, z, r, strip="white"):
    n = (8, 6, 4)[level]
    p.cylinder(x, y, z, z + r * 0.9, r, r, n, strip, 0.2)
    p.cylinder(x, y, z + r * 0.9, z + r * 1.65, r, r * 0.45, n, strip, 0.2, cap=strip)


def close_in(p, level, x, y, z, turn=0):
    """Small automatic gun against missiles."""
    if level == 2:
        return
    p.at(x, y, z, turn)
    p.box(-0.045, -0.045, 0.045, 0.045, 0, 0.055, "steel")
    p.cylinder(0, 0, 0.055, 0.155, 0.036, 0.030, 6, "white", 0.2, cap="white")
    if level == 0:
        p.bar((0, -0.03, 0.075), (0, -0.14, 0.085), 0.020, "dark")
    p.at()


def director(p, level, x, y, z, turn=0):
    """Dish that lights the target for a missile."""
    if level == 2:
        return
    p.at(x, y, z, turn)
    p.box(-0.035, -0.03, 0.035, 0.05, 0, 0.09, "house_plain")
    p.at(x, y, z, turn)
    ring = [(0.075 * math.cos(k * math.pi / 3), -0.055, 0.10 + 0.075 * math.sin(k * math.pi / 3)) for k in range(6)]
    uv = p.sheet.uv
    p.face(ring, [uv("white", 0.02 * k, 0.5) for k in range(6)])
    p.face(ring[::-1], [uv("steel", 0.02 * k, 0.5) for k in range(6)])
    p.at()


def tubes(p, level, x, y, z, side, count=4, long=0.34):
    """Slanted launch canisters, pointing over the side (side = 1 port, -1 starboard)."""
    if level == 2:
        return
    for k in range(count if level == 0 else 1):
        wide = 0.062 if level == 0 else 0.062 * count
        yy = y + (k * 0.070 if level == 0 else 0.035 * (count - 1))
        a, b = (x - side * long * 0.42, yy, z + 0.035), (x + side * long * 0.42, yy, z + 0.035 + long * 0.34)
        p.bar(a, b, wide, "raft", 0.062, caps=True)


def cells(p, x0, y0, x1, y1, z):
    """Vertical launcher: a raised plate full of hatches."""
    top = z + rise(p, y0) + 0.018
    p.box(x0, y0, x1, y1, z, top, "dark", "cells")
    p.plates = getattr(p, "plates", []) + [(x0, y0, x1, y1, top)]


def boat(p, level, x, y, z):
    if level == 0:
        p.box(x - 0.045, y - 0.16, x + 0.045, y + 0.16, z, z + 0.06, "raft", "dark")


def rafts(p, level, x, y0, y1, z):
    if level == 0:
        for y in np.arange(y0, y1, 0.11):
            p.box(x - 0.03, y, x + 0.03, y + 0.085, z, z + 0.05, "raft")


def landing_spot(p, level, y, z, r=0.27, on_hull=True):
    z += rise(p, y + r) + 0.006 if on_hull else 0
    if level < 2:
        n = 10 if level == 0 else 6
        for k in range(n):
            a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            line(p, (r * math.cos(b), y + r * math.sin(b)), (r * math.cos(a), y + r * math.sin(a)), z + 0.006, 0.025)
        line(p, (0, y - r), (0, y + r), z + 0.006, 0.02)


def funnel(p, level, y, w, long, z0, z1, rake=0.05, x=0.0):
    p.smoke = getattr(p, "smoke", []) + [(x, y + rake * 0.6, z1 + 0.03)]
    block(p, y - long / 2, y + long / 2, w, z0, z1, w * 0.82, rake, -rake * 0.4, "funnel", "dark", x)
    if level == 0:
        for k in (-0.22, 0.22):
            p.box(x - w * 0.26, y + k * long + rake * 0.6 - long * 0.11, x + w * 0.26, y + k * long + rake * 0.6 + long * 0.11, z1, z1 + 0.035, "dark")


# Aircraft carriers

def sponson(p, x, y, deck):
    """Platform below the edge of the flight deck; returns where its mount stands."""
    s = 1 if x > 0 else -1
    a, b, c = x - s * 0.55, x + s * 0.18, x - s * 0.28
    p.box(min(a, b), y - 0.24, max(a, b), y + 0.24, deck - 0.37, deck - 0.31, "steel", "deck")
    p.box(min(a, c), y - 0.20, max(a, c), y + 0.20, deck - 0.31, deck - 0.085, "house_plain")
    return (x, y, deck - 0.31)


def flat_top(p, level, long, outline, deck, runway, boxes, wide):
    hull(p, long * 0.965, wide, deck - 0.30, BLUFFER[level], 0.12)
    slab(p, outline, deck - 0.09, deck, "flight", "side")
    low, high = min(q[0] for q in outline), max(q[0] for q in outline)
    if level < 2:  # hangar between hull and flight deck, with lift openings
        p.box(-wide * 0.42, -long * 0.27, wide * 0.42, long * 0.46, deck - 0.36, deck - 0.085, "house_plain", "dark")
        a, b, half = runway
        a, b = np.array(a, float), np.array(b, float)
        along = (b - a) / np.linalg.norm(b - a)
        side = np.array([along[1], -along[0]]) * half
        line(p, a, b, deck + 0.006, 0.035, "yellow", 0.30)
        for s in (-1, 1):
            line(p, a + side * s, b + side * s, deck + 0.006, 0.030)
        line(p, a - side, a + side, deck + 0.006, 0.06)
        if level == 0:
            for k in range(4):  # arrester wires
                q = a + along * long * (0.07 + 0.022 * k)
                line(p, q - side, q + side, deck + 0.007, 0.012, "dark")
    for x0, y0, x1, y1 in boxes:  # lifts
        if level == 0:
            for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
                line(p, a, b, deck + 0.006, 0.02, "yellow")


def island(p, level, x, y0, y1, w, z, floors, step=0.20, arrays=False):
    for i in range(floors):
        lean = 0.10 * i
        ends = "array" if arrays and i == floors - 1 else "bridge" if i >= floors - 2 else "house"
        block(p, y0 + lean, y1 - lean * 1.3, w - 0.03 * i, z + step * i, z + step * (i + 1), w - 0.03 * i - 0.02, 0.02, 0.02, ends, "deck", x)
    return z + step * floors


# Cruisers, destroyers, frigates, corvettes

def sharp_ship(p, level, long, wide, deck, bridge, stack2=True, cell_rows=0.55, hangar=True):
    """Around 1990 and later: leaning walls, flat radar faces, hatches instead of launchers."""
    k = long / 9.4
    d = hull(p, long, wide, deck, LEANER[level], 0.24 * k)
    w = wide * 0.86
    y0 = -2.05 * k
    block(p, y0, y0 + 1.75 * k, w, d, d + 0.34 * k, w * 0.86, 0.06, 0.02, "house_plain")
    block(p, y0 + 0.08, y0 + 1.55 * k, w * 0.85, d + 0.34 * k, d + 0.64 * k, w * 0.70, 0.08, 0.05, ("array", "array", "house_plain", "array"))
    block(p, y0 + 0.17, y0 + 1.05 * k, w * 0.68, d + 0.64 * k, d + 0.80 * k, w * 0.62, 0.04, 0.03, "bridge")
    top = d + 0.80 * k
    block(p, y0 + 0.62 * k, y0 + 0.98 * k, 0.20 * k, top, top + 0.52 * k, 0.07, 0.10, 0.02, "house_plain", "dark")
    pole(p, level, y0 + 0.88 * k, top + 0.4 * k, top + 0.95 * k, 0, 2)
    funnel(p, level, 0.12 * k, w * 0.52, 0.58 * k, d, d + 0.78 * k, 0.10 * k)
    if stack2:
        funnel(p, level, 1.22 * k, w * 0.52, 0.58 * k, d, d + 0.72 * k, 0.10 * k)
        block(p, 0.45 * k, 0.92 * k, w * 0.62, d, d + 0.26 * k, w * 0.56)
    if hangar:
        block(p, 1.60 * k, 2.72 * k, w * 0.90, d, d + 0.36 * k, w * 0.80, 0.02, 0.02, "house_plain")
        cells(p, -w * 0.25, 1.75 * k, w * 0.25, 2.25 * k, d + 0.36 * k)
        close_in(p, level, 0, 2.52 * k, d + 0.36 * k, 180)
    for y, z in ((y0 + 0.30, top),):
        director(p, level, 0, y, z)
    cells(p, -w * 0.27, -3.05 * k, w * 0.27, -3.05 * k + cell_rows * k, d - 0.01)
    for s in (-1, 1):
        tubes(p, level, s * w * 0.24, 0.52 * k, d + 0.26 * k if stack2 else d, s, 4, 0.30)
        rafts(p, level, s * w * 0.42, 0.95 * k, 1.35 * k, d)
        if level == 0:
            dome(p, 0, s * w * 0.24, y0 + 1.30 * k, d + 0.64 * k, 0.06)
    landing_spot(p, level, 3.62 * k, d, 0.27 * min(k, 1.2))
    return d, k


# Submarines

def body(p, level, long, r, axis, profile):
    """Round hull along y. profile: (0 stern to 1 bow, share of the radius)."""
    n = (14, 9, 6)[level]
    uv = p.sheet.uv
    for (ta, ra), (tb, rb) in zip(profile, profile[1:]):
        ya, yb = long / 2 - ta * long, long / 2 - tb * long
        for k in range(n):
            a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n

            def at(y, s, t):
                return (r * s * math.sin(t), y, axis + r * s * math.cos(t))
            va, vb = (1 - math.cos(a)) / 2, (1 - math.cos(b)) / 2
            quad = [at(ya, ra, a), at(ya, ra, b), at(yb, rb, b), at(yb, rb, a)]
            marks = [uv("sub", ta * 2, va), uv("sub", ta * 2, vb), uv("sub", tb * 2, vb), uv("sub", tb * 2, va)]
            if ra < 0.02:
                quad, marks = [quad[0], quad[2], quad[3]], [marks[0], marks[2], marks[3]]
            elif rb < 0.02:
                quad, marks = quad[:3], marks[:3]
            p.face(quad, marks)


TEAR = ((0, 0.0), (0.04, 0.16), (0.12, 0.46), (0.24, 0.80), (0.38, 0.97), (0.55, 1), (0.84, 1), (0.93, 0.84), (0.98, 0.48), (1, 0.0))
LONG = ((0, 0.0), (0.05, 0.22), (0.14, 0.62), (0.26, 0.92), (0.36, 1), (0.88, 1), (0.95, 0.80), (0.985, 0.45), (1, 0.0))


def sail(p, level, y0, y1, w, z0, z1, a, b, planes=True):
    """Fairwater with rounded ends, masts and hydroplanes."""
    v, m = w * 0.72, 0.16 * (y1 - y0)
    low = [(0, y0), (w / 2, y0 + m), (w / 2, y1 - m * 1.8), (0, y1), (-w / 2, y1 - m * 1.8), (-w / 2, y0 + m)]
    high = [(0, y0 + a), (v / 2, y0 + a + m), (v / 2, y1 - b - m * 1.8), (0, y1 - b), (-v / 2, y1 - b - m * 1.8), (-v / 2, y0 + a + m)]
    for i in range(6):
        j = (i + 1) % 6
        p.panel([(*low[i], z0), (*low[j], z0), (*high[j], z1), (*high[i], z1)], "sub")
    p.face([(*q, z1) for q in high], [p.sheet.uv("dark", 0.05 * i, 0.5) for i in range(6)])
    y = (y0 + a + y1 - b) / 2
    if planes:
        zz = z0 + (z1 - z0) * 0.62
        for s in (-1, 1):
            blade(p, [(s * w * 0.40, y - 0.15, zz), (s * (w * 0.4 + 0.30), y - 0.10, zz), (s * (w * 0.4 + 0.30), y + 0.06, zz), (s * w * 0.40, y + 0.12, zz)], "sub")
    if level < 2:
        for k, high in enumerate((0.34, 0.22, 0.28)[:3 if level == 0 else 1]):
            p.bar((0, y - 0.14 + 0.13 * k, z1), (0, y - 0.14 + 0.13 * k, z1 + high), 0.030, "steel")


def tail(p, y, r, axis):
    blade(p, [(0, y - 0.42, axis + r * 0.3), (0, y - 0.20, axis + r * 1.45), (0, y, axis + r * 1.45), (0, y - 0.04, axis + r * 0.1)], "sub")
    for s in (-1, 1):
        blade(p, [(s * r * 0.2, y - 0.46, axis), (s * r * 1.5, y - 0.18, axis), (s * r * 1.5, y - 0.02, axis), (s * r * 0.1, y - 0.06, axis)], "sub")


# Auxiliaries

# Gun ships of the 1940s

def small_guns(p, level, x, y, z, side):
    """Twin secondary gun house, fixed, pointing over the side (side = 1 or -1)."""
    if level == 2:
        return
    p.at(x, y, z, 90 * side)
    block(p, -0.12, 0.13, 0.22, 0, 0.17, 0.19, 0.04, 0.01, "house_plain", "house_plain")
    if level == 0:
        for u in (-0.045, 0.045):
            p.bar((u, -0.08, 0.10), (u, -0.36, 0.13), 0.024, "steel", width_b=0.017, caps=True)
    p.at()


def light_guns(p, level, x, y, z, side):
    """Tub with a quadruple anti-aircraft gun."""
    if level == 2:
        return
    p.cylinder(x, y, z, z + 0.075, 0.12, 0.12, (8, 6)[level], "house_plain", 0.3, cap="dark")
    if level == 0:
        for u in (-0.045, -0.015, 0.015, 0.045):
            p.bar((x, y + u, z + 0.09), (x + side * 0.19, y + u, z + 0.17), 0.014, "dark")


def gun_director(p, level, x, y, z, k=1.0):
    """Range finder on its pedestal."""
    n = (10, 6, 4)[level]
    p.cylinder(x, y, z, z + 0.14 * k, 0.13 * k, 0.11 * k, n, "house_plain", 0.3)
    p.box(x - 0.13 * k, y - 0.12 * k, x + 0.13 * k, y + 0.10 * k, z + 0.14 * k, z + 0.27 * k, "house_plain")
    if level < 2:
        p.bar((x - 0.27 * k, y, z + 0.21 * k), (x + 0.27 * k, y, z + 0.21 * k), 0.055 * k, "steel", caps=True)


def barbette(p, level, y, z0, z1, r):
    p.cylinder(0, y, z0, z1, r, r, (16, 10, 6)[level], "house_plain", 0.8, cap="deck")


def tripod(p, level, y, z, top, foot=0.20):
    pole(p, level, y, z, top, 0, 3)
    if level < 2:
        for s in (-1, 1):
            p.bar((s * foot, y + foot * 1.3, z), (0, y, z + (top - z) * 0.72), 0.030, "steel")


# Mounts. The game turns them and starts their fire state; the shot leaves from the locator "gun".

SHADING = """		shader = "standard"
		additional_shader_defines = { "EMISSIVE_NIGHT" }
		shader_file = "gfx/FX/pdxmesh.shader\""""
FLAG = """
	meshsettings = {
		name = "%s"
		index = 0
		texture_diffuse = "flag_wrinkles_diffuse.dds"
		texture_normal = "flag_wrinkles_normal.dds"
		texture_specular = "flag_wrinkles_properties.dds"
		shader = "standard_flag_basic"
		shader_file = "gfx/FX/pdxmesh.shader"
		additional_shader_defines = { "COA_TEXTURE" }
	}
"""
SOUND = "event:/SFX/Animation/vehicles/naval/fleet/%s/anm_ship_%s_%s"
MOUNT = """
entity = {
	name = "%s_entity"
	pdxmesh = "%s_mesh"

	state = { name = "fire" state_time = 1 time_offset = { 0.0 0.4 } looping = no
		event = { time = 0.4 node = "gun" particle = "%s" trigger_once = yes keep_particle = yes sound = { soundeffect = "%s" } }
	}
}
"""


def flag(name, at, size=(0.36, 0.22)):
    """Ensign streaming aft; the game draws the country's flag on it."""
    import bpy
    x, y, z = at
    verts, faces, marks = [], [], []
    n = 5
    for face, side in ((0, 0.003), (1, -0.003)):
        for k in range(n + 1):
            t = k / n
            wave = 0.030 * math.sin(t * 5.5) * t
            verts += [(x + side + wave, y + size[0] * t, z), (x + side + wave, y + size[0] * t, z + size[1])]
            marks += [(t, 0), (t, 1)]
        o = face * 2 * (n + 1)
        for k in range(n):
            q = (o + 2 * k, o + 2 * k + 2, o + 2 * k + 3, o + 2 * k + 1)
            faces.append(q if face == 0 else q[::-1])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    layer = mesh.uv_layers.new(name="u0")
    for loop, data in zip(mesh.loops, layer.data):
        data.uv = marks[loop.vertex_index]
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def publish(folder, name, build, sheet, sound, ensign, percent=(0.0, 10.0, 5.0)):
    files = ["%s_%s.dds" % (TEXTURE, end) for end in ("diffuse", "normal", "properties")]
    cloth = ["flag_wrinkles_%s.dds" % end for end in ("diffuse", "normal", "properties")]
    shapes, settings, spots = [], [], None
    levels = 3 if sound else 1
    for level in range(levels):
        part, found = build(sheet, level)
        if level == 0:
            spots, deck = found, part
        if ensign and level < 2:
            y, z = ensign
            part.bar((0, y, z - 0.5), (0, y, z + 0.24), 0.018, "steel")
        shape = "%s_LOD_%dShape" % (name, level)
        shapes.append((shape, level, [part.finish("%s%d" % (name, level))], files, "standard"))
        settings.append(kit.SETTING.format(shape=shape, texture=TEXTURE, shading=SHADING))
        if ensign and level < 2:
            shape = "%s_LOD_%d_flagShape" % (name, level)
            shapes.append((shape, level, [flag(shape, (0, ensign[0] + 0.01, ensign[1]))], cloth, "standard_flag_basic"))
            settings.append(FLAG % shape)
    if sound:
        for spot, (x, y, z, *turn) in spots.items():  # onto the rising deck or the launcher plate
            on = [q[4] for q in getattr(deck, "plates", []) if q[0] <= x <= q[2] and q[1] <= y <= q[3]]
            spots[spot] = (x, y, on[0] + 0.002 if on else z + rise(deck, y), *turn)
    thick = SMOKE.get(name[len("cwp_warship_"):])
    if thick:
        spots.update({"funnel_%d" % i: at for i, at in enumerate(deck.smoke, 1)})
    pdxblender.export_shapes(folder / (name + ".mesh"), shapes, percent[:levels], dict(spots, root=(0, 0, 0)))
    text = "# Cold War Project: generated by tools/3d/warships.py\n\npdxmesh = {\n\tname = \"%s_mesh\"\n\tfile = \"%s.mesh\"\n\n" % (name, name)
    if sound:
        text += "\tlod_percentages = {\n" + "".join("\t\tlod = { index = %d percent = %s }\n" % (i, q) for i, q in enumerate(percent) if i) + "\t}\n"
    text += "".join(settings) + "}\n"
    if sound:
        text += "\nentity = {\n\tname = \"%s_entity\"\n\tpdxmesh = \"%s_mesh\"\n\n\t# Every flagship needs this point; postwar ships hide the ornament inside the hull\n\tlocator = { name = \"loc_figurehead\" position = { 0.0 -0.5 0.0 } scale = 0.01 }\n\n\tdefault_state = \"move\"\n\n" % (name, name)
        for state, first in (("idle", "idle"), ("move", "moving"), ("move_local", "moving_local"), ("move_ship_viewer", "moving_ship_viewer"), ("combat", "combat"), ("destroyed", "destroyed")):
            text += "\tstate = { name = \"%s\"\n\t\tevent = { time = 0 keep_sound = yes sound = { soundeffect = \"%s\" } }\n" % (state, SOUND % (*sound, first))
            if state in ("move", "move_local"):
                text += "\t\tevent = { time = 0 trigger_once = yes keep_sound = no sound = { soundeffect = \"%s\" } }\n" % (SOUND % (*sound, "moving_start"))
            drift = {"idle": "idle", "move": "worldspace", "move_local": "local", "move_ship_viewer": "viewer"}.get(state)
            for i in range(1, len(deck.smoke) + 1 if thick and drift else 1):
                how = "trigger_once = yes keep_particle = yes" if state == "move" else "skip_forward = 10.0 trigger_once = yes keep_particle = no"
                text += "\t\tevent = { time = 0 node = \"funnel_%d\" particle = \"navy/funnel_smoke_%s_%s\" %s }\n" % (i, thick, drift, how)
            text += "\t}\n"
        text += "}\n"
    else:
        shot = "event:/SFX/Animation/vehicles/naval/shared/attachments/wpn_attachment_gun_"
        kind = SHOTS.get(name[len("cwp_warship_"):], ("navy/small_moderate_single_turret", "2inch_shot"))
        kind = (kind[0], shot + kind[1])
        text += MOUNT % (name, name, *kind)
    (folder / (name + ".asset")).write_bytes(text.encode("utf-8"))


SHOTS = {"mount_gun_twin": ("navy/medium_moderate_twin_turret", "6inch_twin_shot"), "mount_turret_medium": ("navy/medium_moderate_twin_turret", "6inch_twin_shot"),
         "mount_turret_heavy": ("navy/large_thin_tripple_turret", "12inch_shot"), "mount_turret_twin": ("navy/large_thin_twin_turret", "12inch_twin_shot")}
# funnel smoke of the ships that burn heavy oil
SMOKE = {"battleship": "large", "battlecruiser": "medium", "cruiser_gun": "medium"}
CAPITAL = ("capital_ships/super_dreadnought", "superdreadnought")
CARRIER, CRUISER, DESTROYER = ("cruisers/aircraft_carrier", "aircraftcarrier"), ("cruisers/armored_cruiser", "armoredcruiser"), ("torpedo_craft/destroyer", "destroyer")
BOAT, SUB, TROOP = ("torpedo_craft/torpedo_boat", "torpedoboat"), ("torpedo_craft/submarine", "submarine"), ("torpedo_craft/troop_ship", "troopship")
# name: builder, sounds, ensign staff (y, foot of the flag)
FLEET = {
    "carrier_super": (kit.model("carrier_super"), CARRIER, (8.0, 1.30)),
    "carrier_ultra": (kit.model("carrier_ultra"), CARRIER, (8.0, 1.33)),
    "carrier_fleet": (kit.model("carrier_fleet"), CARRIER, (7.95, 1.26)),
    "carrier_escort": (kit.model("carrier_escort"), CARRIER, (5.45, 1.02)),
    "battleship": (kit.model("battleship"), CAPITAL, (8.32, 1.14)),
    "battlecruiser": (kit.model("battlecruiser"), CRUISER, (6.72, 0.98)),
    "cruiser_gun": (kit.model("cruiser_gun"), CRUISER, (6.62, 0.90)),
    "cruiser_missile": (kit.model("cruiser_missile"), CRUISER, (6.62, 0.92)),
    "cruiser_modern": (kit.model("cruiser_modern"), CRUISER, (6.62, 0.96)),
    "cruiser_aviation": (kit.model("cruiser_aviation"), CRUISER, (6.70, 1.18)),
    "arsenal": (kit.model("arsenal"), CRUISER, (6.62, 0.80)),
    "destroyer_gun": (kit.model("destroyer_gun"), DESTROYER, (4.62, 0.72)),
    "destroyer_missile": (kit.model("destroyer_missile"), DESTROYER, (4.62, 0.76)),
    "destroyer_modern": (kit.model("destroyer_modern"), DESTROYER, (4.62, 0.80)),
    "frigate_missile": (kit.model("frigate_missile"), DESTROYER, (4.12, 0.72)),
    "frigate_modern": (kit.model("frigate_modern"), DESTROYER, (4.12, 0.76)),
    "frigate_gun": (kit.model("frigate_gun"), DESTROYER, (4.12, 0.70)),
    "corvette_gun": (kit.model("corvette_gun"), BOAT, (2.15, 0.52)),
    "corvette_missile": (kit.model("corvette_missile"), BOAT, (2.10, 0.50)),
    "corvette_modern": (kit.model("corvette_modern"), BOAT, (2.20, 0.52)),
    "submarine_diesel": (kit.model("submarine_diesel"), SUB, None),
    "submarine_attack": (kit.model("submarine_attack"), SUB, None),
    "submarine_nuclear": (kit.model("submarine_nuclear"), SUB, None),
    "submarine_missile": (kit.model("submarine_missile"), SUB, None),
    "landing": (kit.model("landing"), TROOP, (5.02, 0.96)),
    "replenishment": (kit.model("replenishment"), TROOP, (5.02, 0.82)),
    "mount_gun": (kit.model("mount_gun"), None, None),
    "mount_gun_twin": (kit.model("mount_gun_twin"), None, None),
    "mount_turret_heavy": (kit.model("mount_turret_heavy"), None, None),
    "mount_turret_twin": (kit.model("mount_turret_twin"), None, None),
    "mount_turret_medium": (kit.model("mount_turret_medium"), None, None),
    "mount_missile": (kit.model("mount_missile"), None, None),
    "mount_cell": (kit.model("mount_cell"), None, None),
}


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/military/cwp_navy"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    for name, (build, sound, ensign) in FLEET.items():
        if kit.wanted("cwp_warship_%s" % name):
            publish(out, "cwp_warship_%s" % name, build, sheet, sound, ensign)


if __name__ == "__main__":
    main()
