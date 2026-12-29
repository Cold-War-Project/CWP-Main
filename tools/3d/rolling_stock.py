"""Rail freight and the army train: hoppers, bogie wagons, a steam engine, olive engine, flats and troop coach.

    blender --background --factory-startup --python tools/3d/rolling_stock.py -- [OUT_DIR] [mesh names]

They couple to the trains of vehicles.py and use its pieces, so units, gauge and buffer height are the same:
front at -y, wheels on z = 0, buffers just inside half the entity_length that MODELS gives.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import docks
import kit
import pdxblender
import vehicles
from models.car_saloon import both
from models.train_diesel import coupling, rail_buffer, rod

np = kit.np
TEXTURE = "cwp_rolling_stock_01"
# Strips taken over from vehicles.py at half its size: name and height here. Their use is described in vehicles.paint()
BORROWED = (("dark", 16), ("bogie", 24), ("discs", 48), ("ends", 48), ("tank", 14), ("equip", 14), ("louvres", 10), ("buffer", 10),
            ("rungs", 8), ("black", 8), ("chrome", 10), ("planks", 16), ("vents", 12), ("roof", 32), ("glass", 20), ("tyre", 12), ("tilt", 40))
HOPPER = {"coal": (86, 92, 98), "iron": (124, 74, 58), "sulfur": (138, 136, 118)}
LOAD = {"coal": (50, 49, 49), "iron": (126, 84, 64), "sulfur": (208, 190, 104)}
CONTAINER = ((134, 72, 56), (76, 98, 116), (172, 148, 94), (90, 112, 96))
OLIVE, ENAMEL, OXIDE = (92, 96, 68), (52, 66, 54), (112, 68, 54)
LINING = (172, 156, 104)
RIBS = 8  # posts on the side of a hopper, painted here and modelled on top


def paint():
    """The sheet. Besides BORROWED, top to bottom; s along a strip, t down it. Parts of a strip are given as s0..s1:
      hopper   side of a hopper: coal 0..1/3, iron ..2/3, sulfur ..1, front to back, posts every 1/RIBS of a part
      load     lumps, in the same three parts
      cont     container side, four colours of 1/4; doors in the cells 5 to 8 of "ends"
      box      sliding-wall wagon, whole side; its end is cell 10 of "ends"
      tanker   barrel of a tank wagon front to back, t 0 the crown, 1 the underside
      timber   0..0.5 long side of a stack of boards, 0.5..0.75 their ends, 0.75..1 a stack in pale sheeting
      steel    0..0.25 coil, 0.25..0.5 edges of stacked plates, 0.5..0.75 plate from above, 0.75..1 red primer
      big      round pictures, cell k in the middle of k/8..(k+1)/8: 0 driving wheel, 1 smokebox door, 2 end of a coil,
               3 end of the tank wagon, 4 and 5 log ends, 6 road wheel of a tank, 7 small spoked wheel
      steam    0..0.55 boiler front to back (smokebox to 0.12), 0.55..0.8 tender side, 0.8..0.9 cab side
      army     0..0.6 troop coach side, 0.6..1 bonnet doors of the engine; end of the coach is cell 9 of "ends"
      bark, track, armour, and the plain colours olive, enamel, oxide, for panel() and box()
    """
    source = vehicles.paint()
    sheet = kit.Sheet(1024, seed=73)
    rng, size = sheet.rng, sheet.size
    across = np.arange(size) / size
    rust, dust = (112, 66, 42), (104, 92, 74)

    for name, pixels in BORROWED:
        top, high = source.strips[name]
        s = sheet.strip(name, pixels, (0, 0, 0))
        for ours, theirs in ((s.colour, source.colour), (s.props, source.props), (s.light, source.light), (s.height, source.height)):
            rows = theirs[top:top + high]
            rows = (rows[:, ::2] + rows[:, 1::2]) / 2
            for i in range(pixels):
                a, b = i * high / pixels, (i + 1) * high / pixels
                ours[i] = rows[int(a):max(int(math.ceil(b)), int(a) + 1)].mean(0)

    def wave(low, high, count=7):
        curve = sum(np.cos(2 * np.pi * (rng.integers(low, high) * across + rng.random())) for _ in range(count))
        return np.clip(0.5 + curve / count * 1.2, 0, 1)

    def mix(s, share, colour, rough=None, part=slice(None)):
        s.colour[:, part] = s.colour[:, part] * (1 - share[..., None]) + np.array(colour) * share[..., None]
        if rough:
            s.props[:, part, 3] = s.props[:, part, 3] * (1 - share) + rough * share

    def down(s):
        return ((np.arange(s.pixels) + 0.5) / s.pixels)[:, None]

    def dirt(s, start=0.55, amount=0.45, colour=dust, streaks=0.14):
        """Dirt that thickens downwards, and runs of rain from the top."""
        rise = np.clip((down(s) - start) / (1 - start), 0, 1) ** 1.4
        mix(s, np.clip(rise * amount * (0.55 + 0.9 * wave(5, 50)), 0, 1), colour, 215)
        s.colour *= (1 - streaks * wave(50, 300, 9) ** 2 * (0.4 + 0.6 * down(s)))[..., None]

    def rusty(s, amount, x0=0.0, x1=1.0, colour=rust, count=60):
        """Patches of rust that run down."""
        for _ in range(count):
            x, t = rng.uniform(x0, x1), rng.uniform(0.02, 0.9)
            wide, long = rng.uniform(1, 4) / size, rng.uniform(0.08, 0.35)
            box = s._box(max(x, x0), t, min(x + wide, x1 - 1 / size), min(t + long, 1))
            s.colour[box] = s.colour[box] * (1 - amount) + np.array(colour) * amount

    def seam(s, x, t0, t1, depth=0.55, lit=1.15):
        w = 1 / size
        s.shade(x, t0, x + w, t1, depth)
        s.shade(x + w, t0, x + 2 * w, t1, lit)
        s.height[s._box(x, t0, x + w, t1)] = -1

    def level(s, t, x0=0.0, x1=1.0, depth=0.6):
        h = 1 / s.pixels
        s.shade(x0, t, x1, t + h, depth)
        s.shade(x0, t + h, x1, t + 2 * h, 1.12)
        s.height[s._box(x0, t, x1, t + h)] = -1

    def frame(s, x0, t0, x1, t1, colour, **look):
        """Raised plate with a lit upper and a dark lower edge."""
        s.rect(x0, t0, x1, t1, colour, height=1, **look)
        h = 1 / s.pixels
        s.shade(x0, t0, x1, t0 + h, 1.2)
        s.shade(x0, t1, x1, min(t1 + h, 1), 0.6)

    def pane(s, x0, t0, x1, t1, lit, rim=(150, 150, 140)):
        """Window that shines at night if lit."""
        px, pt = 1 / size, 1 / s.pixels
        s.rect(x0, t0, x1, t1, rim, 120, 120, 40, 0, 1)
        rows = s.colour[s._box(x0 + px, t0 + pt, x1 - px, t1 - pt)].shape[0]
        sky = np.linspace(1, 0, rows)[:, None, None]
        s.rect(x0 + px, t0 + pt, x1 - px, t1 - pt, np.array((112, 130, 142)) * sky + np.array((36, 45, 50)) * (1 - sky), 40, 140, 0, 170 if lit else 0, -1)

    def slats(s, x0, t0, x1, t1, colour, count):
        frame(s, x0, t0, x1, t1, [c * 0.9 for c in colour])
        for i in range(count):
            t = t0 + (t1 - t0) * (i + 0.3) / count
            s.shade(x0 + 2 / size, t, x1 - 1 / size, t + (t1 - t0) * 0.5 / count, 0.42)

    def disc(s, cs, rs, rings, stretch=1.0, spokes=None, bolts=None):
        """Round picture; rings from the outside in: (radius, colour, rough, metal, height)."""
        ry = 0.47 * s.pixels
        i0, i1 = int(round((cs - rs * 1.08) * size)), int(round((cs + rs * 1.08) * size))
        x = (np.arange(i0, i1) + 0.5 - cs * size)[None] / (rs * size)
        y = (np.arange(s.pixels) + 0.5 - 0.5 * s.pixels)[:, None] / ry
        a, turn = np.hypot(x, y), np.arctan2(y, x)
        glow, part = 1 - 0.12 * np.sin(turn), slice(i0, i1)

        def lay(share, colour, rough, metal, height):
            s.colour[:, part] = s.colour[:, part] * (1 - share[..., None]) + np.array(colour) * (glow * share)[..., None]
            for layer, value in ((s.props[..., 3], rough), (s.props[..., 2], metal), (s.height, height)):
                layer[:, part] = layer[:, part] * (1 - share) + value * share
        for radius, *look in rings:
            lay(np.clip((radius - a) * ry + 0.5, 0, 1), *look)
        if spokes:  # (number, inner, outer, share of the turn, colour, counterweight)
            n, inner, outer, wide, colour, weight = spokes
            field = np.clip((outer - a) * ry + 0.5, 0, 1) * np.clip((a - inner) * ry + 0.5, 0, 1)
            lay(field * (np.cos(turn * n) > math.cos(math.pi * wide * 0.5 / np.mean((inner, outer))) - 0.0), colour, 140, 40, 1)
            if weight:
                lay(field * (y < -0.50), colour, 140, 40, 2)
        if bolts:
            n, circle, bolt, colour = bolts
            for k in range(n):
                angle = 2 * math.pi * (k + 0.25) / n
                far = np.hypot(a * np.cos(turn) - circle * math.cos(angle), a * np.sin(turn) - circle * math.sin(angle))
                lay(np.clip((bolt - far) * ry + 0.5, 0, 1), colour, 120, 100, 1)
        return a, turn, part

    # Hoppers
    s = sheet.strip("hopper", 64, (90, 90, 90), rough=150, grain=0.025)
    for k, name in enumerate(HOPPER):
        x0, colour, spill = k / 3, HOPPER[name], LOAD[name]
        s.rect(x0, 0, x0 + 1 / 3, 1, colour)
        for i in range(RIBS):
            a = x0 + i / RIBS / 3
            s.shade(a, 0, a + 1 / RIBS / 3, 1, rng.uniform(0.90, 1.10))
            level(s, 0.44, a, a + 1 / RIBS / 3, 0.75)
            post = x0 + (i + 0.5) / RIBS / 3
            s.shade(post + 3 / size, 0, post + 6 / size, 1, 0.68)
            s.rect(post - 3 / size, 0, post + 3 / size, 1, [min(c * 1.22, 235) for c in colour], height=2)
        s.rect(x0, 0, x0 + 1 / 3, 0.07, [min(c * 1.25, 235) for c in colour], height=2)
        s.shade(x0, 0.07, x0 + 1 / 3, 0.11, 0.65)
        for a in (0.19, 0.81):  # blank data panels
            s.rect(x0 + (a - 0.026) / 3, 0.20, x0 + (a + 0.026) / 3, 0.33, (186, 182, 166), height=0)
        rusty(s, 0.45, x0, x0 + 1 / 3, (88, 50, 36) if name == "iron" else rust, 90)
        part = slice(int(x0 * size), int((x0 + 1 / 3) * size))
        spilt = np.clip(1.1 - down(s) * 1.7, 0, 1) * 0.55 * wave(30, 160)[None, part]  # load that ran over the edge
        mix(s, spilt, spill, 220, part)
    s.colour += rng.normal(0, 2.5, s.colour.shape[:2])[..., None]
    dirt(s, 0.55, 0.45)

    s = sheet.strip("load", 48, (80, 80, 80), rough=230)
    for k, name in enumerate(LOAD):
        part = slice(k * size // 3, (k + 1) * size // 3)
        wide = part.stop - part.start
        points = rng.random((620, 2)) * (wide, 48)
        gx, gy = np.meshgrid(np.arange(wide), np.arange(48))
        far = np.hypot(gx[..., None] - points[:, 0], gy[..., None] - points[:, 1])
        order = np.partition(far, 1, axis=2)
        lump, edge = far.argmin(2), np.clip((order[..., 1] - order[..., 0]) / 1.8, 0, 1)
        tone = rng.uniform(0.72, 1.35, 620)[lump] * (0.52 + 0.48 * edge) * (1 - 0.05 * (gy - points[lump, 1]))
        s.colour[:, part] = np.clip(np.array(LOAD[name]) * tone[..., None], 0, 245)
        s.height[:, part] = 2.5 * edge
        if name == "coal":
            s.props[:, part, 3] = 130

    # Containers and box wagon
    s = sheet.strip("cont", 64, (90, 90, 90), rough=140, grain=0.015)
    for k, colour in enumerate(CONTAINER):
        x0 = k / 4
        s.rect(x0, 0, x0 + 0.25, 1, colour)
        for i in range(30):  # corrugation
            a = x0 + 0.008 + i * 0.234 / 30
            s.shade(a, 0.09, a + 2 / size, 0.90, 1.16)
            s.shade(a + 4 / size, 0.09, a + 6 / size, 0.90, 0.70)
            s.height[s._box(a + 3 / size, 0.09, a + 7 / size, 0.90)] = -2
        for a in (x0, x0 + 0.25 - 8 / size):
            s.rect(a, 0, a + 8 / size, 1, [c * 0.95 for c in colour], height=1)
            for t in (0, 0.93):
                s.rect(a, t, a + 8 / size, t + 0.07, (92, 90, 86), 130, metal=60)
        for t0, t1 in ((0, 0.075), (0.91, 1)):
            s.rect(x0 + 8 / size, t0, x0 + 0.25 - 8 / size, t1, [c * 1.08 for c in colour], height=1)
        s.shade(x0, 0.075, x0 + 0.25, 0.10, 0.65)
        s.rect(x0 + 0.205, 0.15, x0 + 0.232, 0.25, (196, 192, 178), height=0)
        rusty(s, 0.55, x0, x0 + 0.25, count=45)
    dirt(s, 0.6, 0.35)

    s = sheet.strip("box", 56, (164, 164, 154), rough=115, metal=30, grain=0.012)
    for k in range(4):  # four sliding walls
        a = 0.012 + k * 0.244
        s.shade(a, 0, a + 0.244, 1, rng.uniform(0.93, 1.04))
        for i in range(14):
            x = a + 0.006 + i * 0.0166
            s.shade(x, 0.10, x + 3 / size, 0.86, 1.10)
            s.shade(x + 5 / size, 0.10, x + 8 / size, 0.86, 0.80)
            s.height[s._box(x, 0.10, x + 4 / size, 0.86)] = 1
        s.rect(a, 0.05, a + 5 / size, 0.90, [c * 0.72 for c in (164, 164, 154)], height=2)
        s.shade(a + 5 / size, 0.05, a + 7 / size, 0.90, 0.6)
        s.rect(a + 0.116, 0.56, a + 0.119, 0.88, (72, 72, 70), height=2)  # locking bar
        s.rect(a + 0.103, 0.68, a + 0.132, 0.72, (72, 72, 70), height=2)
        s.rect(a + 0.030, 0.62, a + 0.060, 0.78, (200, 198, 186), height=0)
    s.rect(0, 0.36, 1, 0.45, (74, 102, 124))  # a plain band
    for k in range(4):
        for i in range(14):
            s.shade(0.018 + k * 0.244 + i * 0.0166 + 5 / size, 0.36, 0.018 + k * 0.244 + i * 0.0166 + 8 / size, 0.45, 0.80)
    for x in (0, 0.988):
        s.rect(x, 0, x + 0.012, 1, OXIDE, height=2)
    s.rect(0, 0, 1, 0.05, (120, 120, 114), height=2)
    s.rect(0, 0.90, 1, 1, OXIDE, 170, height=2)
    s.shade(0, 0.05, 1, 0.08, 0.7)
    rusty(s, 0.35, count=60)
    dirt(s, 0.5, 0.5)

    s = sheet.strip("tanker", 56, (170, 168, 156), rough=105, metal=20, grain=0.012)
    s.colour *= np.interp(down(s)[:, 0], (0, 0.25, 0.5, 1), (1.05, 1.06, 0.95, 0.62))[:, None, None]
    s.rect(0, 0.44, 1, 0.50, (176, 98, 48))
    for k in range(1, 7):
        seam(s, k / 7, 0, 1, 0.7)
    for a in (0.03, 0.965):
        s.rect(a, 0, a + 6 / size, 1, (112, 110, 104), height=2)
    spill = np.exp(-((across - 0.5) / 0.035) ** 2)[None] * np.clip(1.15 - down(s), 0, 1) * (0.45 + 0.55 * wave(60, 260))
    mix(s, np.clip(spill, 0, 0.92), (40, 36, 33), 70)
    rusty(s, 0.35, count=50)
    dirt(s, 0.5, 0.5)

    # Timber, steel
    s = sheet.strip("timber", 48, (190, 152, 104), rough=205, grain=0.03)
    for i in range(8):  # layers of boards
        t = i / 8
        s.shade(0, t, 0.5, t + 1 / 8, rng.uniform(0.86, 1.10))
        s.shade(0, t + 1 / 8 - 1 / 48, 0.5, t + 1 / 8, 0.45)
        for k in range(11):
            a = 0.5 + k * 0.25 / 11
            s.rect(a, t, a + 0.25 / 11, t + 1 / 8, np.array((200, 164, 116)) * rng.uniform(0.72, 1.12))
            s.shade(a, t, a + 1 / size, t + 1 / 8, 0.45)
        s.shade(0.5, t + 1 / 8 - 1 / 48, 0.75, t + 1 / 8, 0.42)
    s.colour[:, :size // 2] *= (1 + 0.12 * (wave(60, 200) - 0.5))[None, :size // 2, None]
    s.rect(0.75, 0, 1, 1, (186, 190, 182), 110)
    for k in range(16):
        x = 0.75 + rng.random() * 0.24
        s.shade(x, 0, x + rng.integers(1, 4) / size, 1, rng.uniform(0.82, 1.12))
    s.shade(0.75, 0, 1, 0.08, 1.12)
    s.rect(0.75, 0.40, 1, 0.52, (96, 122, 108), 110)
    for x0, x1, n in ((0, 0.5, 4), (0.75, 1, 2)):  # steel straps
        for k in range(n):
            x = x0 + (x1 - x0) * (k + 0.5) / n
            s.rect(x, 0, x + 3 / size, 1, (66, 68, 70), 100, metal=120, height=2)
    dirt(s, 0.7, 0.2, streaks=0.10)

    s = sheet.strip("bark", 16, (98, 78, 58), rough=230, grain=0.10)
    for k in range(180):
        x, t = rng.random(), rng.random()
        s.shade(x, t, min(x + rng.uniform(0.008, 0.03), 1), t + 0.07, rng.choice((0.62, 1.35)))
    for k in range(12):  # knots and torn bark
        x, t = rng.random() * 0.98, rng.random() * 0.8
        s.rect(x, t, x + 0.006, t + 0.14, (166, 128, 86))

    s = sheet.strip("steel", 24, (128, 134, 140), rough=60, spec=160, metal=190, grain=0.02)
    s.colour[:, :size // 4] *= (0.85 + 0.35 * wave(40, 200))[None, :size // 4, None]
    for x in (0.06, 0.185):
        s.rect(x, 0, x + 4 / size, 1, (58, 60, 62), height=2)
    for i in range(12):
        s.shade(0.25, i / 12, 0.5, i / 12 + 1 / 24, rng.uniform(0.38, 0.6))
    s.rect(0.5, 0, 0.75, 1, (104, 104, 106), 130, metal=90)
    mix(s, 0.55 * wave(8, 60)[None, size // 2:size * 3 // 4] * np.ones((24, 1)), (118, 76, 52), 180, slice(size // 2, size * 3 // 4))
    s.rect(0.75, 0, 1, 1, (132, 74, 58), 170, metal=0)
    s.shade(0.75, 0, 1, 0.14, 1.25)
    s.shade(0.75, 0.80, 1, 1, 0.7)
    rusty(s, 0.4, 0.25, 1.0, count=40)

    # Round pictures
    s = sheet.strip("big", 96, (46, 45, 44), rough=190)
    red, iron = (126, 58, 46), (150, 146, 138)
    cell = lambda k: (k + 0.5) / 8
    disc(s, cell(0), 0.0445, [(1.0, iron, 80, 170, 1), (0.90, red, 150, 20, 1), (0.80, (34, 32, 31), 210, 0, -3), (0.26, red, 140, 20, 2), (0.13, iron, 80, 160, 3)],
         spokes=(15, 0.22, 0.82, 0.16, red, True))
    x = cell(0)
    s.rect(x - 0.005, 0.60, x + 0.005, 0.76, iron, 80, metal=160, height=3)  # crank pin
    disc(s, cell(1), 0.0445, [(1.0, (64, 63, 62), 160, 30, 0), (0.93, (84, 83, 81), 130, 60, 2), (0.80, (52, 52, 52), 150, 30, 1), (0.76, (70, 69, 68), 140, 40, 2),
                              (0.30, (80, 79, 77), 140, 40, 3), (0.13, (176, 174, 166), 60, 190, 4)], bolts=(16, 0.865, 0.030, (140, 138, 130)))
    x = cell(1)
    for t in (0.36, 0.60):  # hinge straps
        s.rect(x - 0.036, t, x + 0.004, t + 0.04, (104, 102, 98), height=3)
        s.shade(x - 0.036, t + 0.04, x + 0.004, t + 0.055, 0.6)
    a, turn, part = disc(s, cell(2), 0.0445, [(1.0, (150, 156, 162), 60, 190, 0), (0.42, (26, 26, 27), 210, 0, -4)])
    ring = (a > 0.42) & (a < 1)
    s.colour[:, part] *= np.where(ring, 0.82 + 0.22 * np.sin(a * 95) + 0.30 * np.abs(np.cos(turn * 1.0 + 0.7)), 1)[..., None]
    disc(s, cell(3), 0.0445, [(1.0, (150, 148, 138), 120, 30, 0), (0.92, (166, 163, 152), 110, 30, 1), (0.30, (156, 153, 142), 110, 30, 1)], bolts=(20, 0.955, 0.018, (100, 98, 92)))
    x = cell(3)
    s.rect(x - 0.010, 0.40, x + 0.010, 0.53, (200, 198, 188), height=2)
    s.colour[:, int((x - 0.05) * size):int((x + 0.05) * size)] *= np.interp(down(s)[:, 0], (0.5, 1), (1, 0.62))[:, None, None]
    for k, tone in ((4, (196, 158, 108)), (5, (180, 136, 90))):
        a, turn, part = disc(s, cell(k), 0.0445, [(1.0, (84, 66, 48), 230, 0, 0), (0.91, tone, 215, 0, 1), (0.40, [c * 0.80 for c in tone], 215, 0, 1)])
        rings = 1 + 0.10 * np.sin(a * 42 + 1.2 * np.sin(turn * 2)) * (a < 0.9)
        crack = np.where((np.abs(np.sin(turn * 1.5 + k)) < 0.05) & (a < 0.7), 0.55, 1)
        s.colour[:, part] *= (rings * crack)[..., None]
    disc(s, cell(6), 0.0445, [(1.0, (44, 43, 42), 220, 0, 0), (0.86, (54, 53, 50), 215, 0, 1), (0.76, [c * 1.05 for c in OLIVE], 160, 20, 0), (0.62, [c * 0.62 for c in OLIVE], 180, 0, -2),
                              (0.36, [c * 1.12 for c in OLIVE], 150, 20, 2), (0.18, (120, 118, 104), 120, 80, 3)], bolts=(8, 0.49, 0.055, (120, 124, 92)))
    disc(s, cell(7), 0.0445, [(1.0, iron, 80, 170, 1), (0.88, red, 150, 20, 1), (0.76, (34, 32, 31), 210, 0, -3), (0.30, red, 140, 20, 2), (0.16, iron, 80, 160, 3)],
         spokes=(10, 0.26, 0.78, 0.18, red, False))
    dirt(s, 0.75, 0.0, streaks=0.10)

    # Steam engine
    s = sheet.strip("steam", 56, ENAMEL, rough=88, spec=140, grain=0.012)
    s.colour[:, :int(0.55 * size)] *= np.interp(down(s)[:, 0], (0, 0.12, 0.3, 0.6, 1), (1.12, 1.34, 1.05, 0.85, 0.60))[:, None, None]
    s.rect(0, 0, 0.12, 1, (66, 65, 64), 165)
    s.colour[:, :int(0.12 * size)] *= np.interp(down(s)[:, 0], (0, 0.15, 0.4, 1), (1.05, 1.25, 1.0, 0.65))[:, None, None]
    for k in range(7):  # boiler bands
        x = 0.12 + k * 0.066
        s.rect(x, 0, x + 4 / size, 1, (112, 118, 104), 70, metal=80, height=2)
        s.shade(x, 0.5, x + 4 / size, 1, 0.75)
        s.shade(x + 4 / size, 0, x + 6 / size, 1, 0.6)
    for x0, x1 in ((0.55, 0.80), (0.80, 0.90)):
        s.colour[:, int(x0 * size):int(x1 * size)] *= np.interp(down(s)[:, 0], (0, 0.1, 1), (1.25, 1.08, 0.88))[:, None, None]
        for a, b, c, d in ((x0 + 0.010, 0.14, x1 - 0.010, 0.17), (x0 + 0.010, 0.80, x1 - 0.010, 0.83), (x0 + 0.010, 0.14, x0 + 0.012, 0.83), (x1 - 0.012, 0.14, x1 - 0.010, 0.83)):
            s.rect(a, b, c, d, LINING)
        s.rect(x0, 0.90, x1, 1, (58, 56, 54), 180, height=1)
    for k in range(1, 5):
        for i in range(16):
            s.shade(0.55 + k * 0.05, 0.04 + i * 0.055, 0.55 + k * 0.05 + 2 / size, 0.06 + i * 0.055, 1.5)
    pane(s, 0.828, 0.24, 0.850, 0.48, True, LINING)
    pane(s, 0.853, 0.24, 0.875, 0.48, True, LINING)
    dirt(s, 0.6, 0.45, (96, 84, 70), 0.20)

    # Army
    s = sheet.strip("army", 72, OLIVE, rough=175, grain=0.02)
    s.colour *= np.interp(down(s)[:, 0], (0, 0.1, 0.5, 1), (1.14, 1.05, 1.0, 0.82))[:, None, None]
    long = 0.6
    for k in range(1, 12):
        seam(s, long * k / 12, 0.04, 0.86, 0.75, 1.08)
    s.rect(0, 0.55, long, 0.58, [c * 0.72 for c in OLIVE], height=1)
    for k in range(9):
        a = long * (0.11 + k * 0.088)
        pane(s, a, 0.18, a + long * 0.056, 0.47, rng.random() < 0.8, [c * 1.35 for c in OLIVE])
        if k % 3 == 1:  # blind half down
            s.rect(a + 2 / size, 0.20, a + long * 0.056 - 2 / size, 0.32, (150, 142, 112), light=60)
    for a in (0.028, 0.925):  # doors
        s.rect(long * a, 0.10, long * (a + 0.047), 0.88, [c * 0.88 for c in OLIVE], height=-1)
        seam(s, long * a, 0.10, 0.88, 0.45)
        seam(s, long * (a + 0.047), 0.10, 0.88, 0.45)
        pane(s, long * (a + 0.012), 0.17, long * (a + 0.036), 0.42, False)
    for k in range(5):
        slats(s, long * (0.15 + k * 0.17), 0.68, long * (0.15 + k * 0.17) + 0.018, 0.80, OLIVE, 3)
    for x0, x1 in ((0, long),):
        level(s, 0.86, x0, x1)
        s.rect(x0, 0.95, x1, 1, (62, 60, 54), height=1)
    for k in range(10):  # doors of the engine bonnet
        a = long + 0.004 + k * 0.0395
        s.shade(a, 0, a + 0.0395, 1, rng.uniform(0.93, 1.07))
        seam(s, a, 0.06, 0.96, 0.5)
        if k in (1, 2, 5, 8, 9):
            slats(s, a + 0.005, 0.12, a + 0.035, 0.42 if k < 8 else 0.72, OLIVE, 6 if k < 8 else 12)
        s.rect(a + 0.030, 0.56, a + 0.033, 0.66, (150, 148, 124), 110, metal=100, height=2)
        for t in (0.20, 0.80):
            s.shade(a + 0.002, t, a + 0.004, t + 0.06, 1.35)
    dirt(s, 0.55, 0.45)

    s = sheet.strip("armour", 20, [c * 0.95 for c in OLIVE], rough=185, grain=0.03)
    for k in range(12):
        seam(s, (k + rng.random() * 0.4) / 12, 0.1, 0.95, 0.68, 1.12)
    s.shade(0, 0, 1, 0.10, 1.25)
    mix(s, np.broadcast_to(0.35 * wave(6, 60) ** 2, (20, size)), (120, 106, 80))
    s = sheet.strip("track", 12, (66, 60, 54), rough=170, metal=60, grain=0.05)
    for k in range(128):
        s.shade(k / 128, 0, k / 128 + 3 / size, 1, 0.40)
        s.shade(k / 128 + 4 / size, 0.1, k / 128 + 6 / size, 0.9, 1.4)
    for name, colour, rough in (("olive", OLIVE, 175), ("enamel", ENAMEL, 95), ("oxide", OXIDE, 170)):
        s = sheet.strip(name, 10, colour, rough=rough, grain=0.02)
        s.colour *= (1.05 - 0.11 * wave(8, 70))[None, :, None]
        s.shade(0, 0, 1, 0.15, 1.15)

    # Doors and ends, in the empty cells of the borrowed pictures
    top, high = sheet.strips["ends"]
    view, wide = sheet.colour[top:top + high], size // 16

    def tinted(k, source_cell, colour, base):
        for layer in (sheet.colour, sheet.props, sheet.light, sheet.height):
            layer[top:top + high, k * wide:(k + 1) * wide] = layer[top:top + high, source_cell * wide:(source_cell + 1) * wide]
        view[:, k * wide:(k + 1) * wide] = np.clip(view[:, k * wide:(k + 1) * wide] * np.array(colour) / base, 0, 235)
    for k, colour in enumerate(CONTAINER):
        tinted(5 + k, 1, colour, 176)
    tinted(9, 0, [c * 0.95 for c in OLIVE], 66)
    tinted(10, 1, OXIDE, 176)
    return sheet


# Shapes shared by the models

def block(p, x0, y0, x1, y1, z0, z1, area, skip=""):
    """Box that shows one area (strip, s0, t0, s1, t1) of the sheet on every face. skip: f(ront), b(ack), l, r, t(op)."""
    strip, s0, t0, s1, t1 = area
    tex = [p.sheet.uv(strip, *q) for q in ((s0, t1), (s1, t1), (s1, t0), (s0, t0))]
    a, b, c, d = (x0, y0), (x1, y0), (x1, y1), (x0, y1)
    for key, q, r in (("f", a, b), ("r", b, c), ("b", c, d), ("l", d, a)):
        if key not in skip:
            p.face([(*q, z0), (*r, z0), (*r, z1), (*q, z1)], tex)
    if "t" not in skip:
        p.face([(*b, z1), (*c, z1), (*d, z1), (*a, z1)], tex)


def side(p, points, area, y0, y1, z0, z1):
    """Upright face (x, y, z) and its mirror image, showing the area as painted from y0, z0 to y1, z1."""
    strip, s0, t0, s1, t1 = area
    both(p, points, [p.sheet.uv(strip, s0 + (s1 - s0) * (y - y0) / (y1 - y0), t1 + (t0 - t1) * (z - z0) / (z1 - z0)) for _, y, z in points])


def prism(p, x0, x1, ring, strip, edge=None, repeat=0.5, skip=()):
    """Outline (y, z), anticlockwise seen from +x, drawn out from x0 to x1. Its rim takes the strip edge. skip: the ends
    r and l, and the numbers of points whose side to the next one stays open."""
    uv, low, high = p.sheet.uv, min(z for _, z in ring), max(z for _, z in ring)
    look = lambda y, z: uv(strip, y * repeat + 0.5, 0.95 - 0.9 * (z - low) / (high - low))
    if "r" not in skip:
        p.face([(x1, y, z) for y, z in ring], [look(*q) for q in ring])
    if "l" not in skip:
        p.face([(x0, y, z) for y, z in ring[::-1]], [look(*q) for q in ring[::-1]])
    for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        if i not in skip:
            p.panel([(x1, *a), (x0, *a), (x0, *b), (x1, *b)], edge or strip)


def barrel(p, stations, area, sides, x=0.0, start=0.0, skip=()):
    """Round body along y. stations, front to back: (y, radius, height of the axis). The area runs front to back
    along s, and from the crown (t0) down both flanks (t1). skip: numbers of the sides to leave out, from the crown."""
    strip, s0, t0, s1, t1 = area
    y0, y1 = stations[0][0], stations[-1][0]

    def spot(k, station):
        y, r, z = station
        a = 2 * math.pi * k / sides + start
        turn = abs((a + math.pi) % (2 * math.pi) - math.pi) / math.pi
        return (x + r * math.sin(a), y, z + r * math.cos(a)), p.sheet.uv(strip, s0 + (s1 - s0) * (y - y0) / (y1 - y0), t0 + (t1 - t0) * turn)
    for near, far in zip(stations, stations[1:]):
        for k in range(sides):
            if k not in skip:
                spots = [spot(k + 1, near), spot(k + 1, far), spot(k, far), spot(k, near)]
                p.face([q for q, _ in spots], [t for _, t in spots])


def roundel(p, centre, axis, way, rings, cell, sides, edge=None, start=0.0):
    """Round picture from the strip big, facing way along axis (0 = x, 1 = y). rings from the rim in: (radius,
    distance outwards). edge = (width, strip) adds the tread behind the rim."""
    big, uv = rings[0][0], p.sheet.uv
    turn = way if axis == 0 else -way

    def spot(k, r, out):
        a = 2 * math.pi * k / sides - math.pi / 2 + start
        level, up = r * math.cos(a), r * math.sin(a)
        x, y, z = centre
        point = (x + way * out, y + turn * level, z + up) if axis == 0 else (x + turn * level, y + way * out, z + up)
        return point, uv("big", (cell + 0.5) / 8 + 0.0435 * level / big, 0.5 - 0.46 * up / big)
    for near, far in zip(rings, rings[1:]):
        for k in range(sides):
            spots = [spot(k, *near), spot(k + 1, *near), spot(k + 1, *far), spot(k, *far)]
            p.face([q for q, _ in spots], [t for _, t in spots])
    cap = [spot(k, *rings[-1]) for k in range(sides)]
    p.face([q for q, _ in cap], [t for _, t in cap])
    if edge:
        wide, strip = edge
        for k in range(sides):
            if axis == 0 and math.sin(2 * math.pi * (k + 0.5) / sides - math.pi / 2) > 0.7:
                continue  # under a mudguard or running board
            points = [spot(k, big, rings[0][1] - wide), spot(k + 1, big, rings[0][1] - wide), spot(k + 1, *rings[0]), spot(k, *rings[0])]
            p.face([q for q, _ in points], [uv(strip, s, t) for s, t in ((0, 0.9), (0.02, 0.9), (0.02, 0.1), (0, 0.1))])


def revolve(p, x, y, rings, sides, strip, cap=None):
    """Round upright piece; rings (radius, height) from the foot up and, for an opening, in and down again."""
    uv = p.sheet.uv
    ring = lambda k, r, z: (x + r * math.cos(2 * math.pi * k / sides), y + r * math.sin(2 * math.pi * k / sides), z)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            p.face([ring(k, *a), ring(k + 1, *a), ring(k + 1, *b), ring(k, *b)],
                   [uv(strip, s / sides * 0.2, t) for s, t in ((k, 0.9), (k + 1, 0.9), (k + 1, 0.1), (k, 0.1))])
    points = [ring(k, *rings[-1]) for k in range(sides)]
    p.face(points, [uv(cap or strip, 0.1 + q[0] - x, 0.5 + 0.3 * (q[1] - y) / max(rings[-1][0], 1e-6)) for q in points])


def heap(p, name, half, y0, y1, z, high, across, along, peaks):
    """Loose load with its edge at height z, heaped up in peaks."""
    rng, k = np.random.default_rng(5), list(LOAD).index(name)
    xs = [half * (2 * i / across - 1) for i in range(across + 1)]
    grid = []
    for j in range(along + 1):
        y, row = y0 + (y1 - y0) * j / along, []
        for i, x in enumerate(xs):
            inside = 0 < i < across and 0 < j < along
            f = (y - y0) / (y1 - y0) * peaks % 1
            lift = high * (1 - (x / half) ** 2) * (0.35 + 0.65 * math.sin(math.pi * f) ** 1.2) + rng.uniform(-0.16, 0.16) * high if inside else 0
            row.append((x, y, z + lift))
        grid.append(row)
    tex = lambda q: p.sheet.uv("load", (k + 0.02 + 0.96 * min((y1 - y0) / 0.92, 1) * (q[1] - y0) / (y1 - y0)) / 3, 0.02 + 0.96 * abs(q[0]) / half)
    for a, b in zip(grid, grid[1:]):
        for i in range(across):
            for tri in ((a[i], a[i + 1], b[i + 1]), (a[i], b[i + 1], b[i])):
                p.face(tri, [tex(q) for q in tri])


def ladder(p, a, b, wide, rungs=7):
    """Ladder from the foot a to the head b; wide is the vector across it."""
    a, b, w = (np.array(q, float) for q in (a, b, wide))
    for foot in (a, a + w):
        rod(p, foot, foot + b - a, 0.009, "equip")
    for k in range(rungs):
        q = a + (b - a) * (k + 0.5) / rungs
        rod(p, q, q + w, 0.007, "equip")


def ends(p, level, reach, strip="dark", ways=(0, 180), beam=0.150):
    """Buffer beams, buffers and couplings; the heads end at reach, half the entity_length less a hair."""
    face = reach - 0.026
    for turn in ways:
        p.at(turn=turn)
        p.box(-beam, face - 0.040, beam, face, 0.078, 0.122, strip, open_sides="f")
        if level < 2:
            for way in (-1, 1):
                rail_buffer(p, way * 0.108, face, 0.099, 1, reach=0.026, sides=(8, 5)[level])
        else:
            for way in (-1, 1):
                p.box(way * 0.108 - 0.018, face, way * 0.108 + 0.018, reach, 0.081, 0.117, "buffer", open_sides="f")
        if level == 0:
            coupling(p, face, 0.100, 1, (0.052,))
    p.at()


DECK, WIDE = 0.150, 0.184  # floor and half width of the flat wagons


def flat(p, level, reach, strip="oxide", floor="planks", pockets=0):
    """Flat wagon without bogies: floor, side sills that deepen between the bogies, buffers."""
    end = reach - 0.027
    p.box(-WIDE, -end, WIDE, end, DECK - 0.030, DECK, strip, floor)
    p.box(-0.050, -end + 0.03, 0.050, end - 0.03, 0.080, DECK - 0.028, "dark")
    belly = [(-0.30, 0.074), (0.30, 0.074), (0.42, DECK - 0.029), (-0.42, DECK - 0.029)]
    belly = [(y * reach / 0.8, z) for y, z in belly]
    both(p, [(WIDE - 0.006, y, z) for y, z in belly], [p.sheet.uv(strip, y, 0.95 - 0.8 * (z - 0.074) / 0.047) for y, z in belly])
    ends(p, level, reach, strip)
    if level:
        return
    for k in range(pockets):  # stake pockets
        y = (end - 0.06) * (2 * k / (pockets - 1) - 1)
        for x0, x1 in ((WIDE, WIDE + 0.008), (-WIDE - 0.008, -WIDE)):
            p.box(x0, y - 0.013, x1, y + 0.013, DECK - 0.030, DECK - 0.004, "dark", open_sides="l" if x0 > 0 else "r")
    for way in (-1, 1):  # hand brake wheel and air tank under the floor
        rod(p, (way * 0.150, way * -0.20, 0.060), (way * 0.150, way * 0.06, 0.060), 0.030, "tank")
        roundel(p, (way * (WIDE + 0.001), way * 0.22, 0.095), 0, way, ((0.026, 0.006),), 7, 8)


def railing(p, points, high, strip="chrome", posts=True, width=0.006):
    """Handrail over the foot points."""
    for a, b in zip(points, points[1:]):
        rod(p, (a[0], a[1], a[2] + high), (b[0], b[1], b[2] + high), width, strip)
        rod(p, (a[0], a[1], a[2] + high * 0.5), (b[0], b[1], b[2] + high * 0.5), width * 0.8, strip)
    for x, y, z in points if posts else ():
        rod(p, (x, y, z), (x, y, z + high), width, strip)


def publish(folder, name, build, sheet, sound=None, particle=None, spot=None, percent=(0.0, 6.0, 3.0)):
    """vehicles.publish with this family's texture; spot = (locator, place)."""
    if not kit.wanted(name):
        return
    shapes, settings = [], []
    files = ["%s_%s.dds" % (TEXTURE, end) for end in ("diffuse", "normal", "properties")]
    for level in range(3):
        shape = "%s_LOD_%dShape" % (name, level)
        shapes.append((shape, level, [build(sheet, level).finish("%s%d" % (name, level))], files, "standard"))
        settings.append(kit.SETTING.format(shape=shape, texture=TEXTURE, shading=vehicles.VEHICLE))
    pdxblender.export_shapes(folder / (name + ".mesh"), shapes, percent, dict([spot]) if spot else None)
    levels = "".join("\t\tlod = { index = %d percent = %s }\n" % (i, q) for i, q in enumerate(percent) if i)
    text = "# Cold War Project: generated by tools/3d/rolling_stock.py\n\npdxmesh = {\n\tname = \"%s_mesh\"\n\tfile = \"%s.mesh\"\n\n" % (name, name)
    text += "\tlod_percentages = {\n" + levels + "\t}\n" + "".join(settings) + "}\n"
    text += "\nentity = {\n\tname = \"%s_entity\"\n\tpdxmesh = \"%s_mesh\"\n\n\tdefault_state = \"moving\"\n\tstate = {\n\t\tname = \"moving\"\n" % (name, name)
    if particle:
        node = 'node = "%s" ' % spot[0] if spot else ""
        text += "\n\t\tstart_event = { time = 0 %sparticle = \"%s\" trigger_once = yes }\n" % (node, particle)
    if sound:
        text += "\t\tstart_event = { sound = { soundeffect = \"event:/SFX/Vehicles/%s\" } keep_sound = yes }\n" % sound
    (folder / (name + ".asset")).write_bytes((text + "\t}\n}\n").encode("utf-8"))


# Vanilla's particle for steam engines holds the lamp and, 0.125 behind and 0.1 above it, the smoke. The steam engine
# has its lamp and chimney at that distance, so one locator serves both.
STEAM_LAMP = ("loc_lights", (0, -0.950, 0.500))
ARMY_LAMP = ("loc_light", (0, -0.940, 0.325))

# mesh name: (model file, its argument, entity_length, look of the entity)
MODELS = {
    "cwp_wagon_hopper_coal": ("wagon_hopper", "coal", 1.05, {}),
    "cwp_wagon_hopper_iron": ("wagon_hopper", "iron", 1.05, {}),
    "cwp_wagon_hopper_sulfur": ("wagon_hopper", "sulfur", 1.05, {}),
    "cwp_wagon_steel": ("wagon_steel", None, 1.6, {}),
    "cwp_wagon_log": ("wagon_log", None, 1.6, {}),
    "cwp_wagon_timber": ("wagon_timber", None, 1.6, {}),
    "cwp_wagon_tank": ("wagon_tank", None, 1.6, {}),
    "cwp_wagon_box": ("wagon_box", None, 1.6, {}),
    "cwp_wagon_container": ("wagon_container", None, 1.6, {}),
    "cwp_train_steam_01": ("train_steam", None, 2.0, dict(sound="train/european_locomotive", particle="trains/locomotive_lights", spot=STEAM_LAMP)),
    "cwp_train_army_loco": ("train_army_loco", None, 2.0, dict(sound="train/diesel", particle="trains/diesel_lights", spot=ARMY_LAMP)),
    "cwp_train_army_flat_tank": ("train_army_flat_tank", None, 1.4, {}),
    "cwp_train_army_flat_truck": ("train_army_flat_truck", None, 1.4, {}),
    "cwp_train_army_coach": ("train_army_coach", None, 1.4, dict(particle="trains/passenger_lights")),
}


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/infrastructure/rolling_stock"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    for name, (model, kind, length, look) in MODELS.items():
        build = kit.model(model)
        publish(out, name, build(kind) if kind else build, sheet, **look)


if __name__ == "__main__":
    main()
