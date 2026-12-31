"""Country and army road traffic: farm tractors with trailers, army lorry with a canvas tilt, rubber-tyred farm cart.

    blender --background --factory-startup --python tools/3d/road_vehicles.py -- [OUT_DIR] [mesh names]

They share the roads with the cars and lorries of vehicles.py: front at -y, wheels on z = 0, five units to about
25 m at the entity scale of 0.45, so 1 m is 0.2. The wheels do not turn. MODELS names model files that may not exist
yet; main() leaves those out.
"""
import importlib
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import docks
import kit
import pdxblender
import vehicles
from models.truck_lorry import skin
from rolling_stock import roundel
from vehicles import ROAD, VEHICLE

np = kit.np
TEXTURE = "cwp_road_vehicles_01"
OLIVE, CANVAS = (88, 92, 62), (118, 112, 80)
COATS = {"red": (140, 48, 39), "blue": (58, 90, 120)}
RIMS = {"red": (204, 190, 146), "blue": (176, 92, 50)}
# Strips taken over from vehicles.py at half its size: name, height here, and the change of its colour if any.
# Their use is described in vehicles.paint(). cab and plain_cab are army olive here, so lorry_cab(), front_end() and
# front_wings() of models/truck_lorry.py give an army lorry as they are.
CAB_GREEN = (56, 92, 74)
BORROWED = (("dark", 16, None), ("discs", 32, None), ("chrome", 10, None), ("tank", 14, None), ("louvres", 10, None), ("buffer", 10, None),
            ("black", 8, None), ("flaps", 8, None), ("glass", 24, None), ("tyre", 12, None), ("hub", 10, None), ("lamp", 12, None),
            ("tail", 8, None), ("plate", 6, None), ("grille", 14, None), ("planks", 24, None), ("ends", 32, None), ("plain_cream", 4, None),
            ("cab", 36, (OLIVE, CAB_GREEN)), ("plain_cab", 6, (OLIVE, CAB_GREEN)), ("tilt", 64, (CANVAS, (104, 110, 84))))


def paint():
    """The sheet. Besides BORROWED, top to bottom; s along a strip, t down it (0 top, 1 bottom):
      big      round pictures for roundel() and tractor_wheel(), cell k in the middle of k/8..(k+1)/8: 0 and 1 rear and
               front wheel of the red tractor, 2 and 3 of the blue one, 4 trailer or cart wheel, 5 army lorry wheel,
               6 army spare wheel with its clamp, 7 lid of a milk churn
      lug      tread with slanting bars for tractor tyres; ribs of a front tyre are in "tyre"
      coat_red/_blue   tractor paint. s 0..1/8 one side of the bonnet, front to back, with louvres and trim;
               1/8..1 plain sheet with a rolled edge at t 1, for mudguards and roofs
      plain_red/_blue  the same paint without drawing, for panel(), box() and bar(), like
      steel, seat, rope   worn grey castings, cracked black leatherette with seams, hemp
      front    pictures, cell k is k/16..(k+1)/16: 0 and 1 nose of the red and the blue tractor with the radiator, 2 dash
               with dials, 3 seat cushion, 4 back of the gearbox with the hitch, 5 tailboard of the trailer, 6 army
               tailgate with irons, 7 crate of apples from above, 8 crate of cabbages, 9 side of a slatted crate,
               10 potatoes, 11 nose of the army lorry with
               pressed slots, 12 side of a fuel can, 13 to 15 plain steel
      engine   one side of a tractor's engine and gearbox is s 0..1/4, front to back; repeats
      body     drop side in flaking blue-green paint: three boards, an iron strap every 1/16
      army     the same in olive; cart: bare grey-brown boards; both for panel() and box()
      hay      loose stalks, any way up
      bales    s 0..0.5 long sides of straw bales, 1/16 each, with two strings; 0.5..1 their ends, 1/32 each
      sacks    eight jute sacks of 1/8: seam at t 0.5, folds towards the tied end at the left
      churn    milk churn, s once round, t from the lid (0) down to the foot (1)
      inside   canvas seen from within, s 0 dark depth to 1 daylight at the open end, a hoop every 1/5; t 0 ridge, 1 floor
    """
    source = vehicles.paint()
    sheet = kit.Sheet(1024, seed=87)
    rng, size = sheet.rng, sheet.size
    across = np.arange(size) / size
    rust, dust, mud = (112, 66, 42), (112, 98, 76), (92, 76, 56)

    for name, pixels, change in BORROWED:
        top, high = source.strips[name]
        s = sheet.strip(name, pixels, (0, 0, 0))
        for ours, theirs in ((s.colour, source.colour), (s.props, source.props), (s.light, source.light), (s.height, source.height)):
            rows = theirs[top:top + high]
            rows = (rows[:, ::2] + rows[:, 1::2]) / 2
            for i in range(pixels):
                a, b = i * high / pixels, (i + 1) * high / pixels
                ours[i] = rows[int(a):max(int(math.ceil(b)), int(a) + 1)].mean(0)
        if change:
            new, old = (np.array(c, float) for c in change)
            hue = s.colour / np.maximum(np.linalg.norm(s.colour, axis=2, keepdims=True), 1)
            share = np.clip(1.4 - np.linalg.norm(hue - old / np.linalg.norm(old), axis=2, keepdims=True) / 0.18, 0, 1)  # dirt and steel keep theirs
            s.colour *= 1 + share * (new / old - 1)
            s.props[..., 3] = np.maximum(s.props[..., 3], 150)  # army paint does not shine

    def wave(low, high, count=7):
        """Random curve along s, 0..1, that closes on itself."""
        curve = sum(np.cos(2 * np.pi * (rng.integers(low, high) * across + rng.random())) for _ in range(count))
        return np.clip(0.5 + curve / count * 1.2, 0, 1)

    def mix(s, share, colour, rough=None):
        s.colour[:] = s.colour * (1 - share[..., None]) + np.array(colour) * share[..., None]
        if rough:
            s.props[..., 3] = s.props[..., 3] * (1 - share) + rough * share

    def dirt(s, start=0.55, amount=0.45, colour=dust, streaks=0.12):
        """Dirt that thickens downwards, and runs of rain from the top."""
        t = ((np.arange(s.pixels) + 0.5) / s.pixels)[:, None]
        rise = np.clip((t - start) / (1 - start), 0, 1) ** 1.4
        mix(s, np.clip(rise * amount * (0.55 + 0.9 * wave(5, 50)), 0, 1), colour, 215)
        s.colour *= (1 - streaks * wave(50, 300, 9) ** 2 * (0.4 + 0.6 * t))[..., None]

    def worn(s, colour, count, x0=0.0, x1=1.0, amount=0.7, long=6):
        """Chips and scratches."""
        for _ in range(count):
            x, t = rng.uniform(x0, x1), rng.uniform(0, 0.95)
            box = s._box(x, t, min(x + rng.uniform(1, long) / size, x1), t + rng.uniform(1, 2.5) / s.pixels)
            s.colour[box] = s.colour[box] * (1 - amount) + np.array(colour) * amount

    def seam(s, x, t0, t1, depth=0.5):
        w = 1 / size
        s.shade(x, t0, x + w, t1, depth)
        s.shade(x + w, t0, x + 2 * w, t1, 1.15)
        s.height[s._box(x, t0, x + w, t1)] = -1

    def level(s, t, x0=0.0, x1=1.0, depth=0.55):
        h = 1 / s.pixels
        s.shade(x0, t, x1, t + h, depth)
        s.shade(x0, t + h, x1, t + 2 * h, 1.12)
        s.height[s._box(x0, t, x1, t + h)] = -1

    def raised(s, x0, t0, x1, t1, colour, **look):
        """Plate that stands out, lit above and dark below."""
        s.rect(x0, t0, x1, t1, colour, height=1, **look)
        s.shade(x0, t0, x1, t0 + 1 / s.pixels, 1.2)
        s.shade(x0, t1, x1, min(t1 + 1 / s.pixels, 1), 0.6)

    def disc(s, cs, rs, rings, spokes=None, bolts=None, rt=0.46):
        """Round picture; rings from the outside in: (radius, colour, rough, metal, height)."""
        ry = rt * s.pixels
        part = slice(int(round((cs - rs * 1.12) * size)), int(round((cs + rs * 1.12) * size)))
        x = (np.arange(part.start, part.stop) + 0.5 - cs * size)[None] / (rs * size)
        y = (np.arange(s.pixels) + 0.5 - 0.5 * s.pixels)[:, None] / ry
        a, turn = np.hypot(x, y), np.arctan2(y, x)
        glow = 1 - 0.13 * np.sin(turn)  # lit from above

        def lay(share, colour, rough, metal, height):
            s.colour[:, part] = s.colour[:, part] * (1 - share[..., None]) + np.array(colour) * (glow * share)[..., None]
            for layer, value in ((s.props[..., 3], rough), (s.props[..., 2], metal), (s.height, height)):
                layer[:, part] = layer[:, part] * (1 - share) + value * share
        for radius, *look in rings:
            lay(np.clip((radius - a) * ry + 0.5, 0, 1), *look)
        for n, inner, outer, wide, slant, colour, height in spokes or ():  # slant twists the bars into tractor lugs
            field = np.clip((outer - a) * ry + 0.5, 0, 1) * np.clip((a - inner) * ry + 0.5, 0, 1)
            lay(field * (np.cos((turn + slant * (a - inner)) * n) > math.cos(math.pi * wide)), colour, 210, 0, height)
        for n, circle, bolt, colour in bolts or ():
            for k in range(n):
                angle = 2 * math.pi * (k + 0.25) / n
                far = np.hypot(a * np.cos(turn) - circle * math.cos(angle), a * np.sin(turn) - circle * math.sin(angle))
                lay(np.clip((bolt - far) * ry + 0.5, 0, 1), colour, 120, 80, 1)

    # Wheels
    s = sheet.strip("big", 96, (44, 43, 41), rough=212, grain=0.03)
    wall = [(1.10, (34, 33, 32), 220, 0, 0), (0.90, (58, 56, 53), 212, 0, 1), (0.74, (46, 45, 43), 212, 0, 0)]
    lugs = (22, 0.84, 1.10, 0.27, 0.9, (74, 71, 66), 2)
    for k, paint_ in enumerate(("red", "blue")):
        rim = np.array(RIMS[paint_])
        at = (2 * k + 0.5) / 8  # rear wheel: bars at the rim, dished disc with weights
        disc(s, at, 0.0435, wall + [(0.63, rim * 0.62, 150, 20, -1), (0.60, rim, 120, 20, 1), (0.53, rim * 0.55, 160, 10, -3), (0.49, rim * 0.92, 130, 10, -2),
                                    (0.27, rim * 0.6, 150, 10, -1), (0.24, rim * 1.06, 120, 10, 1), (0.10, (70, 68, 64), 120, 80, 2)],
             [lugs], [(8, 0.42, 0.035, rim * 0.45), (6, 0.17, 0.028, (90, 86, 80))])
        disc(s, at + 1 / 8, 0.0435, wall + [(0.60, rim * 0.62, 150, 20, -1), (0.55, rim, 120, 20, 1), (0.42, rim * 0.66, 150, 10, -2), (0.34, rim * 0.96, 130, 10, -1),
                                            (0.18, (84, 80, 74), 120, 80, 2)], None, [(5, 0.27, 0.035, (80, 76, 70))])
    disc(s, 4.5 / 8, 0.0435, wall + [(0.62, (96, 62, 48), 170, 10, -1), (0.57, (134, 84, 62), 150, 10, 1), (0.46, (84, 54, 42), 170, 10, -2), (0.38, (124, 78, 58), 160, 10, -1),
                                     (0.16, (76, 72, 66), 130, 80, 2)], None, [(5, 0.28, 0.04, (150, 140, 124))])
    olive = np.array(OLIVE)
    army = wall + [(0.63, olive * 0.6, 170, 10, -1), (0.59, olive * 1.12, 160, 10, 1), (0.52, olive * 0.62, 180, 10, -3), (0.42, olive * 0.95, 170, 10, -2),
                   (0.20, olive * 1.1, 160, 10, 2), (0.09, (60, 58, 52), 150, 60, 2)]
    military = (26, 0.86, 1.10, 0.25, 0, (70, 68, 64), 2)
    disc(s, 5.5 / 8, 0.0435, army, [military], [(6, 0.31, 0.045, (132, 130, 112)), (6, 0.47, 0.045, (34, 34, 30))])
    disc(s, 6.5 / 8, 0.0435, army[:-2] + [(0.16, (30, 30, 27), 190, 10, -3)], [military, (3, 0.10, 0.42, 0.10, 0, olive * 1.2, 3)], [(6, 0.47, 0.045, (34, 34, 30))])
    disc(s, 7.5 / 8, 0.0435, [(1.12, (150, 152, 150), 90, 150, 0), (0.92, (112, 113, 111), 110, 140, -1), (0.84, (178, 180, 177), 80, 160, 2), (0.45, (140, 142, 140), 100, 150, 0)],
         [(2, 0, 0.62, 0.12, 0, (196, 198, 195), 3)])
    t = ((np.arange(96) + 0.5) / 96)[:, None]
    mix(s, np.clip(0.10 + 0.30 * t * wave(20, 90), 0, 1) * (across < 7 / 8), mud, 218)

    s = sheet.strip("lug", 40, (34, 33, 31), rough=220, grain=0.04)
    pitch = 1 / 40
    y = np.abs((np.arange(40)[:, None] + 0.5) / 40 - 0.5) * 2  # 0 in the middle, 1 at the shoulders
    half = ((np.arange(40)[:, None] >= 20) * 0.5)
    bar = ((across[None] / pitch + half - 0.55 * y) % 1) < 0.40
    bar &= y > 0.06
    s.colour[bar] = (80, 77, 71)
    s.height[bar] = 3
    s.colour *= (0.92 + 0.16 * y)[..., None]
    mix(s, np.broadcast_to(0.10 + 0.32 * wave(10, 80), (40, size)) * np.where(bar, 0.6, 1.0), mud)

    # Tractor paint
    for name, colour in COATS.items():
        c, trim = np.array(colour, float), np.array(RIMS[name], float)
        s = sheet.strip("coat_" + name, 48, colour, rough=95, spec=140, grain=0.02)
        rows = (np.arange(48) + 0.5) / 48
        s.colour *= np.interp(rows, (0, 0.10, 0.5, 1), (1.14, 1.06, 1.0, 0.82))[:, None, None]
        s.colour *= (0.93 + 0.14 * wave(8, 60))[None, :, None]
        cell = 1 / 8
        for x in (0.10, 0.80):
            seam(s, x * cell, 0.06, 0.96)
        level(s, 0.10, 0, cell)
        for i in range(9):  # louvres
            x = (0.30 + 0.05 * i) * cell
            s.rect(x, 0.42, x + 2 / size, 0.80, c * 0.38, 170, height=-2)
            s.shade(x + 2 / size, 0.40, x + 4 / size, 0.80, 1.28)
        s.rect(0.02 * cell, 0.20, 0.97 * cell, 0.29, trim, 90, 140, 30, height=1)  # side trim, without a name
        s.shade(0.02 * cell, 0.29, 0.97 * cell, 0.32, 0.65)
        for x in (0.15, 0.75):
            s.rect(x * cell, 0.86, x * cell + 4 / size, 0.92, (180, 178, 168), 80, metal=140, height=2)
        s.rect(cell, 0.93, 1, 1, c * 1.15, height=2)
        s.shade(cell, 0.89, 1, 0.93, 0.62)
        worn(s, c * 0.60, 110, amount=0.45, long=4)
        worn(s, rust, 40, amount=0.45, long=3)
        mix(s, np.broadcast_to(0.20 * wave(12, 90) ** 2, (48, size)), dust, 180)
        dirt(s, 0.62, 0.40, mud, 0.08)
        s = sheet.strip("plain_" + name, 6, c * 0.98, rough=100, spec=135, grain=0.02)
        s.colour *= (1.05 - 0.16 * wave(10, 80))[None, :, None]

    s = sheet.strip("steel", 10, (104, 101, 94), rough=165, metal=70, grain=0.05)
    s.colour *= np.interp((np.arange(10) + 0.5) / 10, (0, 0.4, 1), (1.20, 1.02, 0.70))[:, None, None]
    mix(s, np.broadcast_to(0.5 * wave(12, 100) ** 2, (10, size)), rust, 200)
    s = sheet.strip("seat", 10, (56, 48, 42), rough=130, spec=120, grain=0.05)
    s.shade(0, 0, 1, 0.3, 1.35)
    for k in range(64):
        seam(s, k / 64, 0, 1, 0.6)
    worn(s, (128, 112, 84), 60, long=8)
    s = sheet.strip("rope", 4, (164, 146, 104), rough=225, grain=0.06)
    s.colour *= (1 + 0.22 * np.sign(np.sin(2 * np.pi * 170 * across)))[None, :, None]

    # Pictures
    s = sheet.strip("front", 64, (92, 89, 83), rough=165, metal=50, grain=0.04)

    def put(k, x0, t0, x1, t1, colour, **look):
        s.rect((k + x0) / 16, t0, (k + x1) / 16, t1, colour, **look)
    for k, name in enumerate(COATS):
        c, trim = np.array(COATS[name], float), np.array(RIMS[name], float)
        put(k, 0, 0, 1, 1, c, rough=95, metal=0)
        s.shade(k / 16, 0, (k + 1) / 16, 0.10, 1.2)
        put(k, 0.14, 0.15, 0.86, 0.90, trim * 0.9, rough=90, height=1)
        put(k, 0.18, 0.18, 0.82, 0.87, (24, 24, 23), rough=190, height=-2)
        for i in range(11 if k == 0 else 9):
            if k == 0:  # upright bars
                x = 0.20 + i * 0.058
                put(k, x, 0.18, x + 0.022, 0.87, (150, 142, 116), rough=90, metal=60, height=1)
            else:  # level slats
                y0 = 0.21 + i * 0.073
                put(k, 0.18, y0, 0.82, y0 + 0.032, (112, 122, 128), rough=90, metal=60, height=1)
        put(k, 0.47, 0.12, 0.53, 0.90, c * 1.1, rough=95, metal=0, height=2)
        put(k, 0.42, 0.05, 0.58, 0.12, (178, 176, 166), rough=70, metal=140, height=2)  # blank badge
    put(2, 0, 0, 1, 1, (58, 57, 54), rough=150)
    for x, r in ((0.22, 0.0065), (0.5, 0.0085), (0.78, 0.0065)):
        disc(s, (2 + x) / 16, r, [(1, (168, 166, 156), 70, 150, 2), (0.80, (222, 216, 196), 90, 0, 0), (0.2, (40, 38, 36), 90, 0, 1)], None, None, r * 16)
    for i in range(5):
        put(2, 0.14 + i * 0.16, 0.76, 0.20 + i * 0.16, 0.84, (190, 80, 50) if i == 1 else (30, 30, 29), height=2)
    put(3, 0, 0, 1, 1, (60, 51, 44), rough=130, metal=0)
    for i in range(5):
        x = 0.1 + i * 0.2
        s.shade((3 + x - 0.07) / 16, 0.08, (3 + x + 0.03) / 16, 0.92, 1.35)
        seam(s, (3 + x + 0.09) / 16, 0.05, 0.95)
    put(4, 0, 0, 1, 1, (84, 80, 73), rough=170)
    disc(s, 4.5 / 16, 0.020, [(1, (104, 99, 90), 150, 70, 2), (0.75, (72, 68, 62), 160, 60, 0), (0.3, (150, 146, 136), 90, 150, 2)], None, [(8, 0.87, 0.08, (52, 49, 45))], 0.32)
    for i in range(6):
        put(4, 0.07 + i * 0.16, 0.90, 0.13 + i * 0.16, 0.96, (46, 43, 40), height=-1)

    def boards(k, colour, count, iron):
        for i in range(count):
            t0 = i / count
            put(k, 0, t0, 1, t0 + 1 / count, np.array(colour) * rng.uniform(0.86, 1.12), rough=200, metal=0)
            level(s, t0, k / 16, (k + 1) / 16, 0.42)
        for x in (0.10, 0.50, 0.86):
            put(k, x, 0, x + 0.05, 1, iron, rough=170, metal=50, height=2)
            s.shade((k + x + 0.05) / 16, 0, (k + x + 0.08) / 16, 1, 0.6)
    boards(5, (94, 122, 112), 3, (70, 64, 57))
    boards(6, OLIVE, 4, (62, 64, 46))
    put(6, 0.60, 0.28, 0.80, 0.62, (164, 160, 136), height=0)  # blank data panel

    def balls(k, r, tones, base, frame=True):
        """Fruit or roots heaped up, seen from above."""
        put(k, 0, 0, 1, 1, base, rough=200, metal=0)
        gx, gy = np.meshgrid(np.arange(k * 64, k * 64 + 64) + 0.5, np.arange(64) + 0.5)
        place = [(i + 0.5 * (j % 2), j) for j in range(int(64 / r / 1.7) + 1) for i in range(int(32 / r) + 1)]
        for n in rng.permutation(len(place)):
            i, j = place[n]
            x, y0, size_ = k * 64 + (2 * i) * r + rng.normal(0, r * 0.2), j * r * 1.7 + rng.normal(0, r * 0.2), r * rng.uniform(0.9, 1.15)
            far = np.hypot(gx - x, gy - y0) / size_
            mask, lit = far < 1, np.clip(1.22 - 0.55 * np.hypot(gx - x + size_ * 0.35, gy - y0 + size_ * 0.35) / size_, 0.4, 1.3)
            colour = np.array(tones[rng.integers(len(tones))], float) * rng.uniform(0.88, 1.1)
            view = s.colour[:, k * 64:k * 64 + 64]
            view[mask] = (colour * lit[..., None])[mask]
            s.height[:, k * 64:k * 64 + 64][mask] = (3 * (1 - far))[mask]
        if frame:
            for x0, t0, x1, t1 in ((0, 0, 1, 0.07), (0, 0.93, 1, 1), (0, 0, 0.07, 1), (0.93, 0, 1, 1)):
                put(k, x0, t0, x1, t1, (166, 138, 98), rough=205, height=3)
    balls(7, 5.0, ((168, 60, 40), (176, 116, 52), (150, 48, 38)), (60, 40, 28))
    balls(8, 9.0, ((112, 138, 82), (134, 154, 100), (98, 126, 78)), (44, 54, 34))
    put(9, 0, 0, 1, 1, (54, 42, 31), rough=210, metal=0, height=-2)
    for i in range(4):
        raised(s, 9 / 16, 0.03 + i * 0.25, 10 / 16, 0.21 + i * 0.25, np.array((164, 136, 96)) * rng.uniform(0.85, 1.1))
    for x in (0, 0.92):
        put(9, x, 0, x + 0.08, 1, (138, 112, 78), height=2)
    balls(10, 5.5, ((156, 126, 84), (142, 112, 74), (168, 140, 96)), (62, 48, 34), False)
    put(11, 0, 0, 1, 1, np.array(OLIVE) * 0.98, rough=165, metal=0)
    s.shade(11 / 16, 0, 12 / 16, 0.08, 1.2)
    put(11, 0.10, 0.17, 0.90, 0.93, np.array(OLIVE) * 0.72, rough=175, height=-1)
    for i in range(9):  # slots pressed into one sheet, the core dark behind them
        x = 0.135 + i * 0.083
        put(11, x, 0.22, x + 0.048, 0.88, (22, 23, 20), rough=200, height=-3)
        s.shade((11 + x + 0.048) / 16, 0.22, (11 + x + 0.066) / 16, 0.88, 1.5)
    put(12, 0, 0, 1, 1, np.array(OLIVE) * 1.18, rough=165, metal=0)
    s.shade(12 / 16, 0, 13 / 16, 0.10, 1.2)
    s.shade(12 / 16, 0.92, 13 / 16, 1, 0.6)
    for i in range(40):  # stiffening cross
        for x in (0.16 + i * 0.017, 0.84 - i * 0.017):
            y0 = 0.22 + i * 0.0155
            s.shade((12 + x - 0.03) / 16, y0, (12 + x + 0.03) / 16, y0 + 0.02, 1.16)
            s.shade((12 + x - 0.03) / 16, y0 + 0.045, (12 + x + 0.03) / 16, y0 + 0.065, 0.66)
    rough_part = slice(7 * 64, 11 * 64)
    s.props[:, rough_part, 3], s.props[:, rough_part, 2] = 200, 0

    # Engine and gearbox
    s = sheet.strip("engine", 44, (74, 73, 69), rough=165, metal=40, grain=0.05)
    for k in range(4):
        o = k / 4
        unit = lambda x: o + x / 4
        s.rect(unit(0), 0, unit(0.52), 0.24, (92, 90, 84), height=1)  # cylinder head
        for i in range(7):
            s.rect(unit(0.03 + i * 0.07), 0.06, unit(0.05 + i * 0.07), 0.16, (140, 136, 124), 120, metal=100, height=2)
        level(s, 0.24, unit(0), unit(0.52), 0.4)
        raised(s, unit(0.05), 0.30, unit(0.44), 0.44, (118, 74, 52), rough=200)  # manifold, burnt brown
        for i in range(4):
            s.shade(unit(0.09 + i * 0.10), 0.44, unit(0.115 + i * 0.10), 0.62, 0.55)
        raised(s, unit(0.10), 0.62, unit(0.17), 0.90, (170, 160, 130), rough=120)  # oil filter
        raised(s, unit(0.24), 0.60, unit(0.38), 0.82, (54, 53, 50))  # dynamo
        s.rect(unit(0.27), 0.66, unit(0.29), 0.76, (150, 144, 130), metal=120, height=2)
        seam(s, unit(0.52), 0, 1, 0.35)
        for t0 in (0.12, 0.40, 0.68):
            s.rect(unit(0.535), t0, unit(0.55), t0 + 0.08, (136, 130, 118), 120, metal=100, height=2)
        raised(s, unit(0.62), 0.22, unit(0.80), 0.74, (88, 85, 78))
        for i in range(4):
            s.rect(unit(0.64 + i * 0.045), 0.28, unit(0.65 + i * 0.045), 0.34, (138, 132, 120), metal=90, height=2)
    dirt(s, 0.35, 0.55, (64, 52, 40), 0.25)

    # Boards
    for name, colour, iron, bare in (("body", (92, 124, 114), (66, 60, 54), (132, 116, 92)), ("army", OLIVE, (64, 66, 48), (112, 98, 74)),
                                     ("cart", (128, 110, 84), (70, 62, 54), (156, 142, 116))):
        s = sheet.strip(name, 28, colour, rough=195, grain=0.05)
        for i in range(3):
            for k in range(8):
                s.shade(k / 8, i / 3, (k + 1) / 8, (i + 1) / 3, rng.uniform(0.86, 1.12))
            row = slice(round(i * 28 / 3), round((i + 1) * 28 / 3))
            s.colour[row] *= (1 + 0.16 * (wave(60, 300) - 0.5))[None, :, None]
        worn(s, bare, 260 if name != "army" else 90, amount=0.75, long=12)
        for i in range(3):
            level(s, i / 3, depth=0.40)
        for k in range(16):
            x = k / 16 + 0.004
            s.rect(x, 0, x + 5 / size, 1, iron, 170, metal=50, height=2)
            s.shade(x + 5 / size, 0, x + 7 / size, 1, 0.62)
            for t0 in (0.12, 0.46, 0.80):
                s.rect(x + 2 / size, t0, x + 3 / size, t0 + 0.05, [c * 1.7 for c in iron], height=3)
        s.shade(0, 0, 1, 0.06, 1.25)
        dirt(s, 0.55, 0.40, mud, 0.14)

    # Loads
    def straw(s, x0, x1, count, slope, tones, long=(5, 16)):
        """Single stalks; slope is their usual lean, rows for a column."""
        for _ in range(count):
            x, y0 = rng.uniform(x0, x1) * size, rng.uniform(0, s.pixels)
            n, lean = int(rng.uniform(*long)), rng.normal(0, slope)
            px = np.arange(n) / math.hypot(1, lean) + x
            py = (px - x) * lean + y0
            keep = (px < x1 * size) & (py >= 0) & (py < s.pixels)
            tone = np.array(tones[rng.integers(len(tones))]) * rng.uniform(0.75, 1.2)
            s.colour[py[keep].astype(int), px[keep].astype(int)] = tone
            s.height[py[keep].astype(int), px[keep].astype(int)] = rng.uniform(0, 3)
    s = sheet.strip("hay", 56, (132, 118, 66), rough=232, grain=0.10)
    s.colour *= (0.78 + 0.44 * wave(6, 40))[None, :, None]
    straw(s, 0, 1, 8000, 1.3, ((178, 162, 98), (152, 140, 78), (104, 96, 50), (134, 138, 78), (84, 74, 40)))

    s = sheet.strip("bales", 52, (172, 146, 84), rough=230, grain=0.08)
    gold = ((204, 178, 110), (186, 156, 88), (144, 118, 62), (214, 192, 130), (120, 96, 50))
    for x0, x1, count, slope in ((0, 0.5, 3400, 0.35), (0.5, 1, 4200, 2.5)):
        straw(s, x0, x1, count, slope, gold)
    for k in range(24):
        a, b = (k / 16, (k + 1) / 16) if k < 8 else (0.5 + (k - 8) / 32, 0.5 + (k - 7) / 32)
        s.shade(a, 0, b, 1, rng.uniform(0.86, 1.10))
        for t0, t1, tone in ((0, 0.05, 0.62), (0.05, 0.12, 1.12), (0.88, 0.95, 0.78), (0.95, 1, 0.45)):
            s.shade(a, t0, b, t1, tone)
        s.shade(a, 0, a + 2 / size, 1, 0.45)
        s.shade(b - 2 / size, 0, b, 1, 0.60)
        s.height[s._box(a, 0, a + 2 / size, 1)] = -3
        for f in (0.28, 0.70) if k < 8 else ():  # strings cut into the straw
            x = a + f / 16
            s.rect(x, 0, x + 1.5 / size, 1, (110, 76, 48), height=-2)
            s.shade(x + 2 / size, 0, x + 4 / size, 1, 1.12)

    s = sheet.strip("sacks", 36, (164, 142, 104), rough=225, grain=0.06)
    weave = 1 + 0.07 * np.sign(np.sin(np.pi * across * size / 2))[None] * np.sign(np.sin(np.pi * np.arange(36) / 2))[:, None]
    s.colour *= weave[..., None]
    for k in range(8):
        a = k / 8
        s.shade(a, 0, a + 1 / 8, 1, (1.10, 0.82, 1.0, 0.90, 1.14, 0.78, 0.95, 1.05)[k])
        for t0, t1, tone in ((0, 0.10, 0.62), (0.10, 0.20, 0.84), (0.80, 0.90, 0.84), (0.90, 1, 0.62)):  # shadow between sacks
            s.shade(a, t0, a + 1 / 8, t1, tone)
        t = ((np.arange(36) + 0.5) / 36)[:, None]
        x = np.arange(128)[None] / 128
        part = slice(k * 128, (k + 1) * 128)
        fold = np.sin((t - 0.5) * 34 * (1.3 - x) + rng.uniform(0, 6)) * np.clip(1 - x * 2.4, 0, 1) + 0.5 * np.sin(x * 13 + t * 5 + rng.uniform(0, 6))
        s.colour[:, part] *= (1 + 0.15 * fold)[..., None]
        s.height[:, part] = fold * 1.5
        level(s, 0.5, a, a + 1 / 8, 0.68)
        if k % 2:
            s.rect(a + 0.05, 0.12, a + 0.082, 0.36, (92, 104, 110), height=0)  # faded stamp without letters
    mix(s, np.broadcast_to(0.25 * wave(6, 40), (36, size)), (112, 92, 66))

    s = sheet.strip("churn", 28, (158, 161, 160), rough=95, spec=150, metal=120, grain=0.02)
    s.colour *= (0.92 + 0.22 * np.cos(2 * np.pi * 3 * across) + 0.10 * wave(20, 90))[None, :, None]
    for t0, tone in ((0.10, 0.6), (0.36, 0.7), (0.44, 1.15), (0.90, 0.55)):
        s.shade(0, t0, 1, t0 + 0.05, tone)
    worn(s, (108, 104, 96), 160, long=5)
    dirt(s, 0.70, 0.40, dust, 0.08)

    s = sheet.strip("inside", 16, CANVAS, rough=225, grain=0.04)
    s.colour *= (0.94 + 0.12 * wave(20, 90))[None, :, None]
    for k in range(5):
        x = (k + 0.96) / 5
        s.rect(x, 0, x + 8 / size, 1, (122, 104, 76), height=2)
        s.shade(x + 8 / size, 0, x + 16 / size, 1, 0.7)
    s.colour *= (0.16 + 0.50 * across ** 1.6)[None, :, None]
    s.colour *= np.interp((np.arange(16) + 0.5) / 16, (0, 0.6, 1), (0.85, 1.1, 0.8))[:, None, None]
    return sheet


# Pieces shared by the models

def tractor_wheel(p, x, y, r, wide, cell, sides, tread="lug", dish=(), inside=True, covered=None):
    """Wheel with its outer face at x and a picture of the strip big on it. dish: rings (share of r, distance outwards)
    that model the disc. inside closes the inner face, for wheels that stand clear of the body. covered: share of r above
    the axle from which a mudguard hides the tread."""
    way, uv = (1 if x > 0 else -1), p.sheet.uv
    roundel(p, (x, y, r), 0, way, ((r, 0),) + tuple((r * f, out) for f, out in dish), cell, sides)
    ring = [(r * math.sin(2 * math.pi * k / sides), -r * math.cos(2 * math.pi * k / sides)) for k in range(sides + 1)][::way]
    step = 2 * math.pi * r / sides * p.sheet.strips[tread][1] / (p.sheet.size * wide)
    inner = x - way * wide
    for k, ((a, b), (c, d)) in enumerate(zip(ring, ring[1:])):
        if covered is not None and (b + d) / 2 > covered * r:
            continue
        p.face([(inner, y + a, r + b), (inner, y + c, r + d), (x, y + c, r + d), (x, y + a, r + b)],
               [uv(tread, (k + i) * step, t) for i, t in ((0, 1), (1, 1), (1, 0), (0, 0))])
    if inside:
        p.face([(inner, y + a, r + b) for a, b in ring[:0:-1]], [uv("tyre", 0.1 + 0.008 * a / r, 0.5 + 0.3 * b / r) for a, b in ring[:0:-1]])


def picture(p, points, cell):
    """Four points anticlockwise from the bottom left, showing one cell of the strip front."""
    s0, s1 = (cell + 0.02) / 16, (cell + 0.98) / 16
    p.face(points, [p.sheet.uv("front", *q) for q in ((s0, 1), (s1, 1), (s1, 0), (s0, 0))])


def bales(p, x0, y0, x1, y1, z0, z1, wide, deep, across=True, shift=0, tops=None):
    """Block of straw bales, wide by deep of them. across: their long sides lie along x. tops: rows of bales
    drawn on the top, if fewer than there are."""
    uv, corners = p.sheet.uv, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    def span(long, n):
        s = (0.5 + (shift * 3 % 12) / 32) if not long else (shift % 5) / 16
        return s, s + n * (1 / 16 if long else 1 / 32)
    for k, (a, b) in enumerate(zip(corners, corners[1:] + corners[:1])):
        s0, s1 = span(across == (k % 2 == 0), wide if k % 2 == 0 else deep)
        p.face([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [uv("bales", *q) for q in ((s0, 1), (s1, 1), (s1, 0), (s0, 0))])
    rows = tops or (deep if across else wide)
    for i in range(rows):
        f, g = i / rows, (i + 1) / rows
        s0, s1 = span(True, wide if across else deep)
        if across:
            ring = [(x0, y0 + (y1 - y0) * f), (x1, y0 + (y1 - y0) * f), (x1, y0 + (y1 - y0) * g), (x0, y0 + (y1 - y0) * g)]
        else:
            ring = [(x0 + (x1 - x0) * g, y0), (x0 + (x1 - x0) * g, y1), (x0 + (x1 - x0) * f, y1), (x0 + (x1 - x0) * f, y0)]
        p.face([(*q, z1) for q in ring], [uv("bales", *q) for q in ((s0, 1), (s1, 1), (s1, 0), (s0, 0))])


def jute_sack(p, x, y, z, long, wide, high, k=0, fine=True):
    """Full sack on its side with the tied end at local -x; turn it with p.at(). 16 triangles, 10 if not fine. No underside."""
    uv = p.sheet.uv
    ring = ((-0.5, 0.1), (-0.32, 0.90), (0.32, 0.90), (0.5, 0.1)) if fine else ((-0.5, 0.1), (0, 1.0), (0.5, 0.1))
    slices = ((-0.5, 0.42), (-0.22, 0.96), (0.5, 0.80)) if fine else ((-0.5, 0.6), (0.2, 1.0), (0.5, 0.7))
    rows = [[((x + f * long, y + a * wide * g, z + b * high * (0.4 + 0.6 * g)), uv("sacks", k / 8 + 0.005 + 0.115 * (f + 0.5), 0.04 + 0.92 * j / (len(ring) - 1)))
             for j, (a, b) in enumerate(ring)] for f, g in slices]
    faces = [(a[j], b[j], b[j + 1], a[j + 1]) for a, b in zip(rows, rows[1:]) for j in range(len(ring) - 1)]
    for spots in faces + [rows[0], rows[-1][::-1]]:
        p.face([q for q, _ in spots], [t for _, t in spots])


def milk_churn(p, x, y, z, r, high, sides=6, fine=True):
    """Milk churn with a shoulder and a lid; 7 triangles for each side less two, 5 if not fine."""
    uv = p.sheet.uv
    rings = ((r, 0, 1), (r, 0.62, 0.42), (r * 0.60, 0.80, 0.24), (r * 0.68, 1, 0)) if fine else ((r, 0, 1), (r, 0.62, 0.42), (r * 0.62, 1, 0))
    spot = lambda k, q: (x + q[0] * math.cos(2 * math.pi * k / sides), y + q[0] * math.sin(2 * math.pi * k / sides), z + q[1] * high)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            p.face([spot(k, a), spot(k + 1, a), spot(k + 1, b), spot(k, b)], [uv("churn", (k + i) / sides, t) for i, t in ((0, a[2]), (1, a[2]), (1, b[2]), (0, b[2]))])
    p.face([spot(k, rings[-1]) for k in range(sides)],
           [uv("big", 7.5 / 8 + 0.0435 * math.cos(2 * math.pi * k / sides), 0.5 - 0.46 * math.sin(2 * math.pi * k / sides)) for k in range(sides)])


def crate(p, x0, y0, x1, y1, z0, z1, top=7):
    """Slatted crate, full to the brim; top is the cell of the strip front with its load."""
    a, b, c, d = (x0, y0), (x1, y0), (x1, y1), (x0, y1)
    for q, r in ((a, b), (b, c), (c, d), (d, a)):
        picture(p, [(*q, z0), (*r, z0), (*r, z1), (*q, z1)], 9)
    picture(p, [(*q, z1) for q in (a, b, c, d)], top)


def tray(p, x0, y0, x1, y1, floor, top, strip, level, thick=0.008, tail=None, boards="planks", full=False):
    """Open wagon body with a floor, a level edge and, but for level 2, sides seen from within. tail: cell of the strip front for the back.
    full: filled to the brim, so nothing shows within but the load, which is boards at level 2."""
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    inner = [(x0 + thick, y0 + thick), (x1 - thick, y0 + thick), (x1 - thick, y1 - thick), (x0 + thick, y1 - thick)]
    for k in range(4):
        a, b, c, d = corners[k], corners[(k + 1) % 4], inner[(k + 1) % 4], inner[k]
        if k == 2 and tail is not None:
            picture(p, [(*a, floor), (*b, floor), (*b, top), (*a, top)], tail)
        else:
            p.wall_of(a, b, floor, top, strip)
        if level < 2:
            p.panel([(*a, top), (*b, top), (*c, top), (*d, top)], strip, rows=(0.02, 0.2))
            if not full:
                p.wall_of(c, d, floor + 0.004, top, strip)
    if level < 2:
        p.flat(*inner[0], *inner[2], floor + 0.004, boards)
        p.panel([(x0, y0, floor), (x0, y1, floor), (x1, y1, floor), (x1, y0, floor)], "dark")
    else:
        p.flat(*corners[0], *corners[2], top - 0.002, boards)


# Vanilla's pair of horses in harness, walking, with its mesh and animations taken by name. It is an entity of our own because
# vanilla's has a scale of 0.9, and no vanilla file shows whether an attached entity keeps its own scale beside its parent's.
HORSES = """
entity = {{
	name = "{name}_horses_entity"
	pdxmesh = "horses_01_mesh"

	default_state = "moving_2"
	state = {{ name = "moving_2" animation = "moving_2_animation" looping = yes animation_speed = 0.6 }}
}}
"""


def publish(folder, name, build, sheet, sound=None, scale=0.45, percent=ROAD, horses=None):
    """vehicles.publish with this family's texture. horses: model file whose HORSES (y, scale) says where the pair goes."""
    if not kit.wanted(name):
        return
    shapes, settings = [], []
    files = ["%s_%s.dds" % (TEXTURE, end) for end in ("diffuse", "normal", "properties")]
    for level in range(3):
        shape = "%s_LOD_%dShape" % (name, level)
        shapes.append((shape, level, [build(sheet, level).finish("%s%d" % (name, level))], files, "standard"))
        settings.append(kit.SETTING.format(shape=shape, texture=TEXTURE, shading=VEHICLE))
    pdxblender.export_shapes(folder / (name + ".mesh"), shapes, percent, None)
    levels = "".join("\t\tlod = { index = %d percent = %s }\n" % (i, q) for i, q in enumerate(percent) if i)
    text = "# Cold War Project: generated by tools/3d/road_vehicles.py\n\npdxmesh = {\n\tname = \"%s_mesh\"\n\tfile = \"%s.mesh\"\n\n" % (name, name)
    text += "\tlod_percentages = {\n" + levels + "\t}\n" + "".join(settings) + "}\n"
    text += "\nentity = {\n\tname = \"%s_entity\"\n\tpdxmesh = \"%s_mesh\"\n\n\tdefault_state = \"moving\"\n\tstate = {\n\t\tname = \"moving\"\n" % (name, name)
    if sound:
        text += "\t\tstart_event = { sound = { soundeffect = \"event:/SFX/Vehicles/%s\" } keep_sound = yes }\n" % sound
    text += "\t}\n\n\tscale = %s\n" % scale
    if horses:
        spot = importlib.import_module("models." + horses).HORSES
        text += "\n\tlocator = { name = \"horses\" position = { 0 %s %s } scale = %s }\n" % (kit.GROUND_LIFT, spot["y"], spot["scale"])
        text += "\tattach = { horses = \"%s_horses_entity\" }\n" % name
        text = text.replace("\nentity = {", HORSES.format(name=name) + "\nentity = {", 1)
    (folder / (name + ".asset")).write_bytes((text + "}\n").encode("utf-8"))


# mesh name, model file, the argument of its build() or None, look of the entity
MODELS = [
    ("cwp_tractor_01", "tractor", "red", dict(sound="tractor")),
    ("cwp_tractor_02", "tractor", "blue", dict(sound="tractor")),
    ("cwp_truck_army_01", "truck_army", None, dict(sound="flatbed_truck")),
    ("cwp_cart_farm_01", "cart_farm", None, dict(sound="horse_cart", horses="cart_farm")),
]


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/infrastructure/vehicles"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    for name, model, kind, look in MODELS:
        if (HERE / "models" / (model + ".py")).exists():
            build = kit.model(model)
            publish(out, name, build(kind) if kind else build, sheet, **look)


if __name__ == "__main__":
    main()
