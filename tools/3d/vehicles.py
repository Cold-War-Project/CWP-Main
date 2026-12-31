"""Road and rail traffic: saloon cars, lorries, diesel, electric and high-speed trains, coaches.

    blender --background --factory-startup --python tools/3d/vehicles.py -- [OUT_DIR]

Original models and textures, in map units (vanilla's car is about 1.0 long, its diesel engine 2.05,
its coach 1.73). Front at -y (game -z), wheels on z = 0. The wheels do not turn.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import docks
import kit
import pdxblender

TEXTURE = "cwp_vehicle_01"
PAINTS = {"red": (142, 48, 42), "blue": (88, 124, 142), "cream": (196, 186, 156)}


def paint():
    """The sheet, top to bottom; s runs along a strip, t down it (0 top, 1 bottom).

    Made for loft(), where s 0..1 is the whole body, front to back:
      paint_red/_blue/_cream  car body: t 0..0.2 bonnet, roof and boot (0 = centre line), 0.2..1 side down to
                  the sill. Doors at s 0.35, 0.55, 0.73. No seams at s 0.01..0.07, nor above t 0.2 at s 0.34..0.79
      glass       t 0 sky, t 1 bottom frame. Posts at s 0 and, for the car's side windows, 0.25, 0.47, 0.69
      cab         door between s 0.13 and 0.86; plain below s 0.12, which is what box() and panel() show
      tilt        canvas on hoops every 1/12; eyelets and ropes below t 0.76
      roof        two halves: t 0.5 centre line to 1 shoulder, then 0 shoulder to 0.5 gutter
      side_*      rail vehicles: t 0..0.86 side, 0.86..1 skirt; s 0.01..0.07 also serves for flat ends
                  (not on coaches: a door is there). side_fast is also the roof, by its rows t 0.6..0.84
    Made for panel() and box(), which repeat by real size:
      chrome, lamp (fluted glass, lit), tail (red glass, lit), dark (underframe steel)
      tyre, hub   tread for s 0..0.08; the discs that wheel() shows lie at s 0.1 +- 0.01, t 0.5 +- 0.4
      cargo       box body, post every 1/24, rivets, rails at top and bottom
      bogie       one frame is s 0..0.15625 (five times as long as high): axle boxes at 0.2 and 0.8 of it
    Added pieces, also for panel(), box() and bar() unless a cell is given:
      discs       round pictures, stretch 1; cell k has its centre at s (k + 0.5) / 32, t 0.5, radius 0.0146 in s
                  and 0.47 in t. 0 car wheel, 1 car wheel with pale tyre wall, 2 lorry front wheel, 3 lorry rear
                  wheel, 4 rail wheel, 5 roof fan under its guard, 6 headlamp (lit), 7 tail lamp (lit), 8 buffer
                  head, 9 modern car wheel, 10 porthole (lit), 11 tank end
      ends        pictures, cell k is s k/16..(k+1)/16, t 0..1. 0 coach end with gangway bellows, 1 rear doors of
                  a box body, 2 locomotive rear with door, 3 laced rear curtain over a tailgate
      grille      radiator: bright upright bars, frame above and below
      louvres     level pressed slats in the colour of dark steel, with a post every 1/16
      planks      boards along s, bolts and cross joints: flatbeds and drop sides
      plate       number plate, white without text, dark rim above and below
      buffer      worn, greasy steel: buffers, couplings, rails, pistons
      rungs       ladder seen from the side: s along the ladder, rung every 1/128
      tank        fuel tank with straps every 1/16, a seam and a spill stain
      equip       roof equipment: grey cases with lids and cooling slots, one every 1/16
      insul       brown porcelain insulator, s along it, a shed every 1/128
      vents       engine-room intakes: framed mesh, one every 1/16
      black       window rubber, wipers, mirror cases
      flaps       mud flaps: ribbed black rubber with mud
      headlamp    clear rectangular lamp glass, lit; amber: turn lamps, lit faintly
      interior    dark inside with rows of seats, one every 1/32, lit faintly
      plain_red/_blue/_cream/_cab/_diesel/_electric/_fast  the body colours without any drawing
    """
    PLAIN = {"cab": (56, 92, 74), "diesel": (138, 44, 38), "electric": (44, 84, 72), "fast": (206, 206, 200)}
    sheet = kit.Sheet(2048, seed=61)
    rng, size = sheet.rng, sheet.size
    np, across = kit.np, kit.np.arange(size) / size
    dust, rubber, steel = (104, 92, 74), (26, 26, 27), (150, 150, 146)

    def wave(low, high, count=7):
        """Random curve along s, 0..1, that closes on itself."""
        curve = sum(np.cos(2 * np.pi * (rng.integers(low, high) * across + rng.random())) for _ in range(count))
        return np.clip(0.5 + curve / count * 1.2, 0, 1)

    def mix(s, share, colour, rough=None):
        s.colour[:] = s.colour * (1 - share[..., None]) + np.array(colour) * share[..., None]
        if rough:
            s.props[..., 3] = s.props[..., 3] * (1 - share) + rough * share

    def dirt(s, start=0.6, amount=0.5, colour=dust, streaks=0.10):
        """Road or rail dirt that thickens downwards, and thin runs of rain from the top."""
        t = ((np.arange(s.pixels) + 0.5) / s.pixels)[:, None]
        rise = np.clip((t - start) / (1 - start), 0, 1) ** 1.4
        mix(s, np.clip(rise * amount * (0.55 + 0.9 * wave(5, 60)), 0, 1), colour, 215)
        s.colour *= (1 - streaks * wave(60, 400, 9) ** 2 * (0.4 + 0.6 * t))[..., None]

    def blob(s, x0, t0, x1, t1, colour, corner=0, stretch=1.0, rough=None, spec=None, metal=None, light=None, height=None):
        """Rectangle with round corners (in rows; stretch = columns per row). colour may be one per row."""
        a, b, c, d = x0 * size, x1 * size, t0 * s.pixels, t1 * s.pixels
        i0, i1, j0, j1 = max(int(a), 0), min(int(np.ceil(b)), size), max(int(c), 0), min(int(np.ceil(d)), s.pixels)
        x, y = np.arange(i0, i1) + 0.5, (np.arange(j0, j1) + 0.5)[:, None]
        r = max(corner, 1e-3)
        dx = np.maximum(np.abs(x - (a + b) / 2) - (b - a) / 2 + r * stretch, 0) / (r * stretch)
        dy = np.maximum(np.abs(y - (c + d) / 2) - (d - c) / 2 + r, 0) / r
        share = np.clip((1 - np.hypot(dx, dy)) * r + 0.5, 0, 1) if corner else np.ones((len(y), len(x)))
        mask = share >= 0.5
        box = (slice(j0, j1), slice(i0, i1))
        s.colour[box] = s.colour[box] * (1 - share[..., None]) + np.array(colour, float) * share[..., None]
        for layer, value in ((s.props[..., 3], rough), (s.props[..., 1], spec), (s.props[..., 2], metal), (s.light, light), (s.height, height)):
            if value is not None:
                layer[box][mask] = value

    def seam(s, x, t0, t1, wide=3, depth=0.45):
        """Upright joint between plates: a dark groove with a lit edge."""
        w = wide / size
        s.shade(x + w, t0, x + 2 * w, t1, 1.12)
        s.shade(x, t0, x + w, t1, depth)
        s.height[s._box(x, t0, x + w, t1)] = -1

    def level(s, t, x0=0.0, x1=1.0, rows=1, depth=0.55):
        """Level joint."""
        h = rows / s.pixels
        s.shade(x0, t + h, x1, t + 2 * h, 1.10)
        s.shade(x0, t, x1, t + h, depth)
        s.height[s._box(x0, t, x1, t + h)] = -1

    def rivets(s, xs, ts, wide=2, tone=1.25):
        for x in xs:
            for t in ts:
                s.shade(x, t, x + wide / size, t + 1.5 / s.pixels, tone)
                s.height[s._box(x, t, x + wide / size, t + 1.5 / s.pixels)] = 1

    def sky(rows, top=(112, 130, 142), low=(30, 38, 44), tone=1.0):
        """Reflection in a pane: bright sky down to a horizon, dark ground below it."""
        f = np.clip((np.arange(rows) + 0.5) / rows / 0.55, 0, 1)[:, None, None] ** 1.3
        return (np.array(top) * (1 - f) + np.array(low) * f) * tone

    def pane(s, x0, t0, x1, t1, lit=0.8, frame=(168, 168, 160), corner=5, stretch=3.0, edge=3, bar=0.0, blind=0.0, frosted=False):
        """Window: metal frame, rubber, glass. bar = height of a sliding light, blind = chance of a drawn one."""
        px, pt = edge * stretch / size, edge / s.pixels
        shine = 170 if rng.random() < lit else 0
        blob(s, x0, t0, x1, t1, frame, corner, stretch, 110, 130, 60, 0, 1)
        blob(s, x0 + px * 0.6, t0 + pt * 0.6, x1 - px * 0.6, t1 - pt * 0.6, rubber, corner, stretch, 190, 90, 0, 0, -1)
        a, b, c, d = x0 + px * 1.2, t0 + pt * 1.3, x1 - px * 1.2, t1 - pt * 1.3
        rows = int(np.ceil(d * s.pixels)) - int(b * s.pixels)
        glass = np.full((rows, 1, 3), (124, 132, 134)) if frosted else sky(rows, tone=rng.uniform(0.8, 1.15))
        blob(s, a, b, c, d, glass, max(corner - 1, 0), stretch, 40, 140, 0, shine, -2)
        if not frosted:  # slanting glint
            box = s._box(a, b, c, d)
            x, y = np.meshgrid(np.linspace(0, 1, s.colour[box].shape[1]), np.linspace(0, 1, s.colour[box].shape[0]))
            s.colour[box] *= np.where(np.abs(x + y * 0.35 - 0.62) < 0.07, 1.22, 1.0)[..., None]
        if rng.random() < blind:
            low = b + (d - b) * rng.uniform(0.2, 0.6)
            blob(s, a, b, c, low, (156, 146, 120), 0, 1, 190, 90, 0, shine * 0.55, -2)
            s.shade(a, low - 1.5 / s.pixels, c, low, 0.7)
        if bar:
            y = b + (d - b) * bar
            s.rect(a, y, c, y + 2 / s.pixels, frame, 110, 130, 60, 0, 0)
        s.shade(x0, t1, x1, min(t1 + 2 / s.pixels, 1), 0.72)

    def slats(s, x0, t0, x1, t1, colour, count, stretch=3.0, dark=0.38):
        """Louvred opening in a frame; each slat catches light on its upper edge."""
        blob(s, x0, t0, x1, t1, [c * 1.12 for c in colour], 2, stretch, height=1)
        px, pt = 2 * stretch / size, 2 / s.pixels
        s.rect(x0 + px, t0 + pt, x1 - px, t1 - pt, [c * dark for c in colour], 200, height=-2)
        step = (t1 - t0 - 2 * pt) / count
        for i in range(count):
            y = t0 + pt + i * step
            s.rect(x0 + px, y, x1 - px, y + step * 0.5, [c * 0.95 for c in colour], 140, height=0)
        s.shade(x0, t1, x1, min(t1 + 3 / s.pixels, 1), 0.75)

    def door(s, x0, t0, x1, t1, glass=0.45, lit=0.6, stretch=3.0, handle=1, rail=0.80):
        """Side door: joint all round, window, handle, hinges and upright grab rails."""
        seam(s, x0, t0, t1, 4)
        seam(s, x1, t0, t1, 4)
        level(s, t0, x0, x1)
        level(s, t1, x0, x1, 2)
        wide = x1 - x0
        if glass:
            pane(s, x0 + wide * 0.22, t0 + 0.06, x1 - wide * 0.22, glass, lit, stretch=stretch, corner=4, edge=2)
        x = x1 - wide * 0.20 if handle > 0 else x0 + wide * 0.08
        blob(s, x, 0.56, x + wide * 0.13, 0.59, (190, 190, 184), rough=70, metal=170, height=2)
        for x in (x0 - 0.0055, x1 + 0.0035):
            s.rect(x, t0 + 0.22, x + 0.0022, rail, (182, 180, 170), 90, 140, 120, height=2)
            s.shade(x + 0.0022, t0 + 0.22, x + 0.0036, rail + 0.02, 0.7)

    def disc(s, cs, rs, rings, rt=0.47, bolts=None, spokes=None, shading=0.12):
        """Round picture. rings from the outside in: (radius, colour, rough, metal, height, light)."""
        ry = rt * s.pixels
        a = np.hypot((np.arange(size) + 0.5 - cs * size)[None] / (rs * size), (np.arange(s.pixels) + 0.5 - 0.5 * s.pixels)[:, None] / ry)
        turn = np.arctan2((np.arange(s.pixels) + 0.5 - 0.5 * s.pixels)[:, None] / ry, (np.arange(size) + 0.5 - cs * size)[None] / (rs * size))
        glow = 1 - shading * np.sin(turn)  # lit from above

        def lay(share, colour, rough, metal, height, light):
            s.colour[:] = s.colour * (1 - share[..., None]) + np.array(colour) * (glow * share)[..., None]
            for layer, value in ((s.props[..., 3], rough), (s.props[..., 2], metal), (s.height, height), (s.light, light)):
                layer[:] = layer * (1 - share) + value * share
        for radius, *look in rings:
            lay(np.clip((radius - a) * ry + 0.5, 0, 1), *look)
        if spokes:  # (number, inner, outer, share of the turn, colour)
            n, inner, outer, part, colour = spokes
            share = np.clip((outer - a) * ry + 0.5, 0, 1) * np.clip((a - inner) * ry + 0.5, 0, 1)
            lay(share * (np.cos(turn * n) > math.cos(math.pi * part)), colour, 130, 60, 0, 0)
        if bolts:  # (number, radius of the circle, radius of a bolt, colour)
            n, circle, bolt, colour = bolts
            for k in range(n):
                angle = 2 * math.pi * (k + 0.25) / n
                far = np.hypot(a * np.cos(turn) - circle * math.cos(angle), a * np.sin(turn) - circle * math.sin(angle))
                lay(np.clip((bolt - far) * ry + 0.5, 0, 1), colour, 120, 100, 1, 0)

    # Car bodies, 1.0 long
    for name, colour in PAINTS.items():
        s = sheet.strip("paint_" + name, 48, colour, rough=62, spec=150, grain=0.012)
        rows = (np.arange(48) + 0.5) / 48
        # light on the shoulder, shade below the crease and tucked in at the sill
        s.colour *= np.interp(rows, (0, 0.18, 0.24, 0.40, 0.46, 0.80, 1), (1.04, 1.02, 1.12, 1.05, 0.94, 0.90, 0.66))[:, None, None]
        for x in (0.075, 0.325):  # bonnet
            seam(s, x, 0, 0.17, 3)
        level(s, 0.165, 0.075, 0.325, depth=0.80)
        for x in (0.80, 0.965):  # boot lid
            seam(s, x, 0, 0.17, 3)
        level(s, 0.165, 0.80, 0.965, depth=0.80)
        for x in (0.35, 0.55, 0.73):  # doors
            seam(s, x, 0.21, 0.92, 4)
        level(s, 0.90, 0.35, 0.73, 1)
        for x in (0.512, 0.692):
            blob(s, x, 0.3125, x + 0.028, 0.354, (206, 206, 202), 0, 1, 45, 160, 190, height=1)
            s.shade(x, 0.354, x + 0.028, 0.375, 0.7)
        s.rect(0.17, 0.445, 0.83, 0.475, (196, 196, 192), 55, 160, 180, height=1)  # trim
        s.shade(0.17, 0.475, 0.83, 0.50, 0.72)
        blob(s, 0.862, 0.27, 0.884, 0.36, [c * 0.94 for c in colour], 2, 6, height=-1)  # filler flap
        dirt(s, 0.72, 0.62, streaks=0.03)

    s = sheet.strip("glass", 48, (40, 52, 60), rough=32, spec=150, grain=0.008)
    s.colour[:] = sky(48, (104, 124, 136), (34, 43, 50))
    y = (np.arange(48) / 48)[:, None]
    for at, wide, tone in ((0.018, 0.004, 1.26), (0.026, 0.0015, 1.14), (0.052, 0.005, 1.22), (0.33, 0.016, 1.22), (0.362, 0.005, 1.12),
                           (0.56, 0.018, 1.22), (0.595, 0.005, 1.12), (0.88, 0.02, 1.10)):  # slanting glints
        s.colour *= np.where(np.abs(across - at + (y - 0.5) * wide * 2.5) < wide / 2, tone, 1.0)[..., None]
    for t0, t1 in ((0, 0.055), (0.93, 1)):
        s.rect(0, t0, 1, t1, rubber, 190, 90, height=1)
    s.rect(0, 0.055, 1, 0.08, (150, 152, 150), 70, 150, 150, height=1)
    for x, w in ((0, 0.0025), (0.25, 0.012), (0.47, 0.014), (0.69, 0.012), (0.9975, 0.0025)):
        s.rect(x - w / 2 if 0 < x < 0.9 else x, 0, x + (w / 2 if 0 < x < 0.9 else w), 1, (38, 39, 40), 150, 100, height=1)

    s = sheet.strip("chrome", 24, (176, 178, 178), rough=52, spec=165, metal=200, grain=0.01)
    s.colour *= np.interp((np.arange(24) + 0.5) / 24, (0, 0.12, 0.42, 0.52, 0.62, 1), (0.86, 1.22, 1.08, 0.50, 0.78, 0.92))[:, None, None]
    mix(s, np.broadcast_to(0.18 * wave(20, 300) ** 2, (24, size)), (110, 92, 74), 140)

    s = sheet.strip("tyre", 32, (40, 39, 38), rough=218, grain=0.04)
    for k in range(200):  # four blocks to a step of wheel(), set off from side to side
        x = k / 200
        s.rect(x, 0.12, x + 0.0013, 0.50, (20, 20, 20), height=-2)
        s.rect(x + 0.0025, 0.50, x + 0.0038, 0.88, (20, 20, 20), height=-2)
    for t in (0.30, 0.49, 0.68):
        s.rect(0, t, 1, t + 0.045, (19, 19, 19), height=-2)
    for t0, t1 in ((0, 0.12), (0.88, 1)):
        s.rect(0, t0, 1, t1, (50, 48, 46), height=0)
    mix(s, np.broadcast_to(0.28 * wave(20, 200), (32, size)), dust)
    s.rect(0.084, 0, 0.116, 1, (44, 43, 42), 218, height=0)
    disc(s, 0.1, 0.01, [(1.06, (30, 29, 29), 222, 0, 0, 0), (0.95, (52, 50, 48), 215, 0, 1, 0), (0.84, (34, 33, 33), 215, 0, 0, 0),
                        (0.79, (54, 52, 50), 210, 0, 1, 0), (0.66, (26, 26, 26), 215, 0, -1, 0), (0.60, (92, 90, 86), 120, 80, 0, 0)], 0.4)

    s = sheet.strip("hub", 24, (150, 150, 146), rough=88, metal=120, grain=0.015)
    disc(s, 0.1, 0.01, [(1.1, (58, 57, 55), 160, 40, -1, 0), (0.94, (168, 168, 164), 80, 140, 1, 0), (0.74, (70, 69, 67), 140, 60, -1, 0),
                        (0.62, (182, 183, 181), 60, 170, 1, 0), (0.34, (128, 129, 128), 70, 160, 0, 0), (0.20, (206, 207, 206), 50, 180, 1, 0)], 0.4,
         spokes=(8, 0.74, 0.94, 0.22, (48, 47, 46)))

    def lens(name, pixels, colour, light, rim=(150, 152, 150), flutes=256):
        s = sheet.strip(name, pixels, colour, rough=48, spec=155, grain=0.01)
        s.light[:] = light
        s.colour *= (1 + 0.12 * np.sign(np.sin(2 * np.pi * flutes * across)))[None, :, None]
        s.height[:] = np.sin(2 * np.pi * flutes * across) * 0.8
        s.shade(0, 0.12, 1, 0.38, 1.10)
        s.shade(0, 0.72, 1, 1, 0.82)
        for t0, t1 in ((0, 0.09), (0.91, 1)):
            s.rect(0, t0, 1, t1, rim, 70, 150, 160, 0, 1)
        return s
    lens("lamp", 24, (228, 220, 188), 235)
    s = lens("tail", 20, (150, 30, 26), 90, (120, 118, 114))
    s.rect(0, 0.46, 1, 0.52, (92, 20, 18), light=60, height=-1)

    s = sheet.strip("dark", 32, (46, 45, 44), rough=195, grain=0.04)
    s.shade(0, 0, 1, 0.08, 1.25)
    for k in range(32):
        seam(s, k / 32, 0, 1, 2, 0.7)
    rivets(s, [k / 128 + 0.002 for k in range(128)], (0.10, 0.84), 2, 1.45)
    dirt(s, 0.35, 0.34, (84, 70, 56), 0.12)

    s = sheet.strip("cab", 48, PLAIN["cab"], rough=92, spec=125, grain=0.012)
    s.colour *= np.interp((np.arange(48) + 0.5) / 48, (0, 0.28, 0.34, 0.60, 0.64, 1), (1.06, 1.0, 1.12, 1.0, 0.90, 0.80))[:, None, None]
    level(s, 0.61, 0, 1, 1, 0.70)  # pressed crease
    level(s, 0.87, 0, 1, 1, 0.60)
    for x in (0.13, 0.86):
        seam(s, x, 0.0, 0.88, 20, 0.42)
    for t in (0.40, 0.76):
        blob(s, 0.105, t, 0.155, t + 0.07, [c * 0.72 for c in PLAIN["cab"]], height=2)  # hinges
    blob(s, 0.70, 0.40, 0.81, 0.45, (196, 196, 190), 1, 20, 60, 150, 170, height=2)
    s.shade(0.70, 0.46, 0.81, 0.50, 0.7)
    s.rect(0.18, 0.90, 0.82, 0.985, (52, 51, 50), 180, height=-1)  # step
    s.rect(0.20, 0.935, 0.80, 0.96, (128, 126, 120), 130, metal=80, height=1)
    dirt(s, 0.66, 0.50, streaks=0.05)

    s = sheet.strip("cargo", 128, (182, 178, 164), rough=135, grain=0.015)
    for k in range(24):
        x = k / 24
        s.shade(x, 0, x + 1 / 24, 1, rng.uniform(0.96, 1.03))
        for i in range(1, 6):  # shallow corrugation between the posts
            s.shade(x + i / 144, 0.09, x + i / 144 + 3 / size, 0.86, 0.90)
            s.shade(x + i / 144 + 3 / size, 0.09, x + i / 144 + 6 / size, 0.86, 1.07)
            s.height[s._box(x + i / 144, 0.09, x + i / 144 + 4 / size, 0.86)] = -1
        s.rect(x, 0, x + 9 / size, 1, (166, 162, 150), height=1)
        s.shade(x + 9 / size, 0, x + 11 / size, 1, 0.66)
        rivets(s, (x + 3.5 / size,), [0.11 + i * 0.047 for i in range(16)], 2, 0.62)
    for t0, t1, tone in ((0, 0.075, (150, 148, 140)), (0.87, 1, (118, 116, 110))):
        s.rect(0, t0, 1, t1, tone, 120, metal=60, height=2)
        rivets(s, [k / 144 for k in range(144)], ((t0 + t1) / 2,), 3, 0.62)
    s.shade(0, 0.075, 1, 0.095, 0.70)
    for k in range(48):  # side marker reflectors
        s.rect(k / 48 + 0.008, 0.945, k / 48 + 0.0105, 0.970, (150, 66, 34), 70, 150)
    dirt(s, 0.62, 0.48, streaks=0.14)

    s = sheet.strip("tilt", 96, (104, 110, 84), rough=218, grain=0.045)
    hoop = (across * 12) % 1
    s.colour *= (1.06 - 0.20 * np.sin(np.pi * hoop) ** 2)[None, :, None]  # canvas sags between the hoops
    s.height[:] = 3 * np.cos(2 * np.pi * hoop)[None]
    y = (np.arange(96) / 96)[:, None]
    folds = np.sin(2 * np.pi * (across * 48 + 0.5 * np.sin(y * 4 + 2 * np.pi * across * 3))) * np.clip(1.2 - np.abs(y - 0.62) * 2.6, 0, 1)
    s.colour *= (1 + 0.09 * folds)[..., None]
    s.height += folds
    for k in range(12):
        seam(s, k / 12, 0, 1, 7, 0.74)
    for t in (0.32, 0.74):  # sewn hems
        level(s, t, 0, 1, 1, 0.74)
    s.shade(0, 0.75, 1, 1, 0.93)
    for k in range(48):
        x = (k + 0.5) / 48
        blob(s, x - 0.0036, 0.785, x + 0.0036, 0.845, (150, 140, 104), 2.6, 3, 110, metal=120, height=1)
        blob(s, x - 0.0016, 0.80, x + 0.0016, 0.83, (24, 24, 22), 1, 3)
        for side in (-1, 1):  # rope from the eyelet to the hooks below
            for i in range(16):
                f = i / 16
                a = x + side * (0.0010 + 0.0088 * f)
                s.rect(a - 0.0011, 0.835 + 0.155 * f, a + 0.0011, 0.855 + 0.155 * f, (176, 164, 128), 220, height=2)
    dirt(s, 0.55, 0.40, streaks=0.20)

    s = sheet.strip("roof", 64, (104, 104, 102), rough=175, grain=0.035)
    for k in range(32):
        x = k / 32
        s.shade(x, 0, x + 1 / 32, 1, rng.uniform(0.94, 1.05))
        s.shade(x, 0, x + 5 / size, 1, 1.22)
        s.shade(x + 5 / size, 0, x + 9 / size, 1, 0.66)
        s.height[s._box(x, 0, x + 5 / size, 1)] = 2
        rivets(s, (x + 14 / size,), (0.08, 0.20, 0.32, 0.62, 0.76, 0.90), 3, 1.25)
        if k % 4 == 2:  # low hatches with slots on the centre line
            blob(s, x + 0.007, 0.50, x + 0.026, 0.70, (120, 120, 116), 2, 3, height=2)
            for i in range(4):
                s.rect(x + 0.010 + i * 0.0036, 0.53, x + 0.0118 + i * 0.0036, 0.65, (46, 46, 45), height=-1)
            s.shade(x + 0.007, 0.70, x + 0.027, 0.74, 0.62)
    s.rect(0, 0.43, 1, 0.47, (74, 73, 71), height=1)  # gutter
    mix(s, np.broadcast_to(0.30 * wave(3, 40), (64, size)), (62, 56, 50))
    dirt(s, 1.0 - 1e-6, 0, streaks=0.16)

    s = sheet.strip("bogie", 64, (46, 42, 39), rough=205, grain=0.05)
    iron = (98, 90, 81)
    s.rect(0.94, 6 / 64, 0.998, 17 / 64, iron, height=1)  # plain bar in the rest of the strip
    for k in range(6):  # 320 columns to a frame
        o = k * 320 / size

        def bit(x0, y0, x1, y1, colour, corner=0, height=1):
            blob(s, o + x0 / size, y0 / 64, o + x1 / size, y1 / 64, colour, corner, height=height)
        bit(4, 6, 316, 17, iron)  # side frame, dropped in the middle
        bit(108, 16, 212, 24, iron)
        bit(4, 6, 316, 8, (112, 104, 94), height=2)
        bit(118, 44, 202, 52, (60, 55, 51))
        for x in (127, 160, 193):  # coil springs
            for i in range(5):
                bit(x - 11, 24 + i * 4, x + 11, 26 + i * 4, (128, 118, 104), 1, 2)
                bit(x - 11, 26 + i * 4, x + 11, 28 + i * 4, (24, 22, 21), 0, -1)
        for x in (64, 256):
            bit(x - 24, 16, x + 24, 60, (58, 53, 49))  # horn guides
            for i in range(4):  # leaf spring
                bit(x - 40 + i * 8, 17 + i * 3, x + 40 - i * 8, 19 + i * 3, (108, 99, 88), 0, 2)
            bit(x - 15, 30, x + 15, 58, (96, 88, 78), 4, 2)  # axle box with its lid
            bit(x - 9, 36, x + 9, 52, (62, 56, 50), 5, 3)
            bit(x - 3, 42, x + 3, 47, (140, 130, 114), 2, 3)
        for x in (14, 94, 226, 306):
            bit(x - 2, 11, x + 2, 14, (130, 120, 106), 1, 2)
        bit(92, 26, 98, 60, iron)  # brake hangers
        bit(222, 26, 228, 60, iron)
    dirt(s, 0.15, 0.36, (92, 72, 54), 0.12)

    # Sides of rail vehicles: one repeat is one vehicle.
    def body(name, pixels, colour, joints, rough=100):
        s = sheet.strip(name, pixels, colour, rough=rough, spec=125, grain=0.012)
        s.colour *= np.interp((np.arange(pixels) + 0.5) / pixels, (0, 0.10, 0.5, 0.86, 1), (1.08, 1.03, 1.0, 0.92, 0.80))[:, None, None]
        for x in joints:
            seam(s, x, 0.03, 0.86, 3, 0.62)
        level(s, 0.86, 0, 1, 2, 0.50)
        return s

    def skirt(s, colour=(58, 55, 52)):
        """Sole bar: bolts, brackets, steps under the doors come from the model."""
        s.rect(0, 0.965, 1, 1, colour, 190, height=1)
        rivets(s, [k / 96 for k in range(96)], (0.90,), 4, 1.35)

    s = body("side_diesel", 160, PLAIN["diesel"], (0.155, 0.285, 0.40, 0.52, 0.64, 0.76, 0.88))
    s.rect(0, 0.50, 1, 0.74, (196, 184, 150), 100)
    s.rect(0, 0.47, 1, 0.50, (44, 42, 40))
    s.rect(0, 0.755, 1, 0.77, (196, 184, 150))
    for x in (0.155, 0.285, 0.40, 0.52, 0.64, 0.76, 0.88):
        seam(s, x, 0.47, 0.77, 3, 0.62)
    for k in (0.30, 0.42, 0.54, 0.66, 0.78):  # engine room grilles
        slats(s, k + 0.004, 0.12, k + 0.076, 0.38, (112, 62, 54), 9)
        s.rect(k + 0.039, 0.13, k + 0.041, 0.37, (104, 54, 47), height=1)
    for k in (0.40, 0.52, 0.64, 0.76):
        disc(s, k, 0.0125, [(1, (176, 170, 150), 90, 90, 1, 0), (0.80, rubber, 190, 0, -1, 0), (0.70, (62, 74, 82), 40, 0, -2, 110)], 0.075, shading=0.45)
    pane(s, 0.19, 0.11, 0.225, 0.40, 1, stretch=2.5, bar=0.0)
    door(s, 0.240, 0.07, 0.268, 0.84, 0.40, 1, 2.5)
    door(s, 0.900, 0.07, 0.928, 0.84, 0.36, 0.5, 2.5, -1)
    for k in (0.33, 0.57, 0.69):  # access hatches with latches
        blob(s, k, 0.80, k + 0.034, 0.855, [c * 0.90 for c in PLAIN["diesel"]], 2, 2.5, height=1)
        s.rect(k + 0.015, 0.822, k + 0.019, 0.838, (190, 186, 172), 90, metal=100)
    blob(s, 0.476, 0.80, 0.488, 0.85, (182, 158, 74), 3, 2.5, height=1)  # filler cap
    skirt(s)
    dirt(s, 0.55, 0.55, (86, 70, 56), 0.16)

    s = body("side_electric", 160, PLAIN["electric"], (0.08, 0.185, 0.285, 0.385, 0.485, 0.585, 0.685, 0.785, 0.92))
    for t0, t1, colour in ((0.62, 0.70, (200, 176, 92)), (0.60, 0.61, (30, 40, 38)), (0.71, 0.72, (30, 40, 38))):
        s.rect(0, t0, 1, t1, colour, 100)
    for k in range(6):
        x = 0.20 + k * 0.1
        if k in (1, 4):  # corridor windows between the intakes
            slats(s, x, 0.16, x + 0.032, 0.42, (74, 104, 96), 8, 2.5)
            pane(s, x + 0.040, 0.16, x + 0.070, 0.42, 1, stretch=2.8)
        else:
            slats(s, x, 0.16, x + 0.07, 0.42, (74, 104, 96), 8, 2.5)
            for i in (1, 2):
                s.rect(x + i * 0.0233, 0.17, x + i * 0.0233 + 0.0016, 0.41, (62, 92, 84), height=1)
        s.shade(x, 0.48, x + 0.07, 0.49, 0.80)
        s.shade(x, 0.49, x + 0.07, 0.50, 1.12)
    for x in (0.09, 0.87):
        pane(s, x, 0.12, x + 0.04, 0.44, 1, stretch=2.8, bar=0.0)
    door(s, 0.143, 0.08, 0.172, 0.84, 0.40, 1, 2.8)
    door(s, 0.822, 0.08, 0.851, 0.84, 0.40, 1, 2.8, -1)
    for x in (0.27, 0.47, 0.67):
        blob(s, x, 0.755, x + 0.045, 0.835, [c * 0.88 for c in PLAIN["electric"]], 2, 2.8, height=1)
        for a in (0.004, 0.038):
            s.rect(x + a, 0.785, x + a + 0.003, 0.80, (180, 178, 168), 90, metal=100)
    skirt(s)
    dirt(s, 0.55, 0.55, (86, 72, 58), 0.16)

    for name, base, band in (("side_fast", PLAIN["fast"], (40, 72, 132)), ("side_green", (58, 82, 58), (190, 172, 110)),
                             ("side_blue", (52, 78, 110), (194, 190, 178)), ("side_coach_fast", PLAIN["fast"], (40, 72, 132))):
        fast = name.endswith("fast")
        power = name == "side_fast"
        joints = [0.32, 0.505] if power else [0.0725]
        joints += [0.08 + k * 0.07 for k in range(7 if power else 2, 13, 2)]
        s = body(name, 128, base, joints, 80 if fast else 105)
        if fast:
            s.rect(0, 0.12, 1, 0.56, band)
            s.rect(0, 0.575, 1, 0.59, (176, 60, 44))
            s.rect(0, 0.86, 1, 0.92, band)
            for x in joints:
                seam(s, x, 0.12, 0.59, 3, 0.62)
        else:
            s.rect(0, 0.62, 1, 0.67, band)
            for t in (0.10, 0.58, 0.695):
                s.rect(0, t, 1, t + 0.012, band)
            s.rect(0, 0, 1, 0.03, [c * 0.7 for c in base], height=1)  # rain strip
            for k in range(6):  # battery and cupboard vents
                x = 0.13 + k * 0.14
                slats(s, x, 0.755, x + 0.026, 0.83, [c * 1.15 for c in base], 4)
        for k in range(12):
            if power and k < 6:
                continue
            x = 0.09 + k * 0.07
            wash = not power and k in (0, 11)  # lavatories at both ends
            pane(s, x, 0.17, x + 0.05, 0.50, 0.85, (170, 170, 162), 6, 3.0, 3, 0 if fast else 0.30, 0 if wash else 0.30, wash)
        if power:
            for x in (0.345, 0.425):
                slats(s, x, 0.17, x + 0.07, 0.50, (70, 92, 132), 9)
            door(s, 0.322, 0.08, 0.342, 0.86, 0.40, 1, 2.6, rail=0.57)
        for x, hand in ((0.945, -1),) if power else ((0.025, 1), (0.945, -1)):
            s.rect(x, 0.10, x + 0.035, 0.88, [c * (0.95 if fast else 0.86) for c in base], height=-1)
            if fast:
                s.rect(x, 0.12, x + 0.035, 0.56, [c * 0.88 for c in band])
            door(s, x, 0.10, x + 0.035, 0.90, 0.47, 0.6, 3.0, hand, 0.57 if power else 0.80)
            s.rect(x + 0.002, 0.93, x + 0.033, 0.955, (128, 124, 114), 150, metal=60, height=2)  # step
        skirt(s)
        dirt(s, 0.60, 0.36 if fast else 0.50, (88, 76, 62), 0.07 if fast else 0.14)

    # Added pieces
    s = sheet.strip("discs", 64, (40, 39, 38), rough=205)
    tread = [(1.0, (28, 27, 27), 222, 0, 0, 0), (0.95, (50, 48, 46), 215, 0, 1, 0), (0.80, (36, 35, 34), 215, 0, 0, 0)]
    glass = lambda colour, light: [(1.0, (120, 122, 120), 60, 180, 2, 0), (0.86, (46, 46, 45), 120, 60, 0, light * 0.5), (0.80, colour, 45, 0, 1, light),
                                   (0.45, [min(c * 1.15, 250) for c in colour], 40, 0, 1, light)]
    kinds = [
        dict(rings=tread + [(0.64, (70, 69, 66), 130, 70, -1, 0), (0.60, (140, 141, 139), 90, 130, 1, 0), (0.53, (84, 83, 80), 120, 90, -1, 0),
                            (0.42, (182, 184, 183), 48, 190, 2, 0), (0.24, (150, 152, 151), 50, 190, 1, 0), (0.15, (206, 208, 207), 45, 190, 2, 0)],
             spokes=(12, 0.44, 0.52, 0.25, (36, 35, 34))),
        dict(rings=tread + [(0.80, (188, 184, 170), 190, 0, 1, 0), (0.65, (60, 59, 57), 150, 40, -1, 0), (0.60, (176, 178, 177), 52, 190, 1, 0),
                            (0.40, (112, 113, 112), 60, 190, 0, 0), (0.34, (200, 202, 201), 45, 190, 2, 0)]),
        dict(rings=tread + [(0.62, (104, 101, 95), 140, 60, 1, 0), (0.55, (128, 124, 116), 140, 50, -1, 0), (0.24, (88, 85, 80), 140, 60, 2, 0), (0.12, (54, 52, 50), 150, 60, 3, 0)],
             bolts=(8, 0.35, 0.045, (190, 186, 176))),
        dict(rings=tread + [(0.62, (100, 97, 91), 150, 50, 0, 0), (0.56, (40, 39, 37), 190, 20, -3, 0), (0.44, (88, 85, 79), 160, 40, -2, 0), (0.26, (112, 108, 100), 140, 60, 1, 0), (0.13, (60, 58, 55), 150, 60, 3, 0)],
             bolts=(8, 0.35, 0.045, (170, 166, 156))),
        dict(rings=[(1.0, (128, 124, 118), 90, 170, 0, 0), (0.90, (84, 76, 68), 170, 60, 1, 0), (0.76, (66, 58, 51), 200, 20, -1, 0),
                    (0.36, (88, 79, 69), 180, 40, 1, 0), (0.20, (52, 47, 43), 180, 40, 2, 0)]),
        dict(rings=[(1.0, (128, 128, 124), 130, 60, 2, 0), (0.90, (28, 28, 28), 200, 0, -2, 0)], spokes=(7, 0.20, 0.88, 0.30, (74, 74, 72))),
        dict(rings=glass((230, 224, 198), 235)),
        dict(rings=glass((156, 30, 25), 110)),
        dict(rings=[(1.0, (92, 88, 83), 130, 150, 0, 0), (0.92, (136, 132, 125), 85, 180, 2, 0), (0.55, (84, 80, 74), 70, 170, 2, 0), (0.30, (60, 56, 52), 60, 150, 2, 0)]),
        dict(rings=tread[:2] + [(0.76, (60, 60, 60), 120, 90, -1, 0), (0.72, (150, 152, 153), 70, 170, 1, 0), (0.66, (34, 34, 35), 180, 40, -3, 0), (0.20, (164, 166, 167), 60, 170, 1, 0)],
             spokes=(5, 0.16, 0.70, 0.36, (158, 160, 161))),
        dict(rings=[(1.0, (176, 172, 156), 90, 90, 1, 0), (0.82, rubber, 190, 0, -1, 0), (0.74, (66, 78, 86), 40, 0, -2, 130)], shading=0.4),
        dict(rings=[(1.0, (84, 84, 82), 150, 40, 0, 0), (0.92, (116, 116, 112), 140, 40, 2, 0), (0.30, (102, 102, 99), 140, 40, 1, 0)], bolts=(6, 0.80, 0.05, (150, 150, 144)))]
    for k, kind in enumerate(kinds):
        disc(s, (k + 0.5) / 32, 0.0146, **kind)
        if k == 5:  # wires of the guard
            for i in range(1, 8):
                s.rect(k / 32 + 0.0025, i / 8 - 0.012, (k + 1) / 32 - 0.0025, i / 8 + 0.012, (112, 112, 108), height=2)
            s.rect((k + 0.5) / 32 - 0.0007, 0.06, (k + 0.5) / 32 + 0.0007, 0.94, (112, 112, 108), height=2)

    s = sheet.strip("ends", 64, (52, 50, 48), rough=190, grain=0.03)
    for k in range(16):
        x, kind = k / 16, k if k < 4 else 4
        put = lambda a, b, c, d, colour, corner=0, **look: blob(s, x + a / 16, b, x + c / 16, d, colour, corner, 2, **look)
        if kind == 0:  # coach end
            put(0, 0, 1, 1, (66, 64, 61), rough=170)
            for a in (0.10, 0.22, 0.77, 0.89):
                seam(s, x + a / 16, 0.05, 0.95, 1, 0.6)
            put(0.27, 0.10, 0.73, 1, (34, 33, 33), 3, height=2)
            for i in range(5):  # folds of the bellows
                e = 0.018 * i
                put(0.28 + e, 0.115 + e, 0.72 - e, 1, (58, 55, 52) if i % 2 == 0 else (24, 24, 24), 3, rough=220, height=2 - i % 2 * 2)
            put(0.37, 0.21, 0.63, 0.96, (96, 92, 82), 1, rough=130, height=-1)
            put(0.42, 0.27, 0.58, 0.54, sky(18), 1, rough=40, light=120)
            put(0.58, 0.60, 0.61, 0.64, (190, 188, 180), metal=150)
            for a in (0.14, 0.18, 0.82, 0.86):
                put(a, 0.12, a + 0.012, 0.92, (112, 108, 100), height=2)
            for i in range(9):
                put(0.14, 0.16 + i * 0.085, 0.192, 0.18 + i * 0.085, (112, 108, 100), height=2)
            for a in (0.06, 0.90):
                put(a, 0.76, a + 0.04, 0.82, (150, 30, 26), 1, rough=60, light=90)
        elif kind == 1:  # rear doors of a box body
            put(0, 0, 1, 1, (150, 148, 140), rough=125, metal=50, height=2)
            for a in (0.045, 0.505):
                put(a, 0.05, a + 0.45, 0.93, (182, 178, 164), rough=135, height=0)
                for i in range(1, 4):
                    s.shade(x + (a + i * 0.1125) / 16, 0.07, x + (a + i * 0.1125) / 16 + 1 / size, 0.92, 0.84)
                for b in (0.14, 0.33):  # locking bars
                    put(a + b, 0.03, a + b + 0.022, 0.95, (204, 204, 198), rough=80, metal=160, height=3)
                    for t in (0.08, 0.36, 0.64, 0.88):
                        put(a + b - 0.015, t, a + b + 0.037, t + 0.03, (92, 90, 86), height=3)
                    put(a + b, 0.55, a + b + 0.09, 0.575, (110, 108, 102), height=3)
            put(0.493, 0.04, 0.507, 0.94, rubber, height=-1)
            for a in (0.03, 0.95):
                for t in (0.12, 0.38, 0.62, 0.84):
                    put(a - 0.01, t, a + 0.05, t + 0.035, (110, 108, 102), height=3)
            put(0, 0.94, 1, 1, (104, 102, 97))
        elif kind == 2:  # locomotive rear
            put(0, 0, 1, 1, (58, 56, 54), rough=170)
            put(0.36, 0.16, 0.64, 0.95, (72, 69, 66), 2, height=1)
            put(0.375, 0.18, 0.625, 0.94, (64, 62, 59), 2, height=0)
            put(0.42, 0.25, 0.58, 0.46, sky(14), 2, rough=40, light=100)
            put(0.58, 0.58, 0.61, 0.62, (190, 188, 180), metal=150, height=2)
            for a in (0.31, 0.68):
                put(a, 0.30, a + 0.014, 0.86, (176, 172, 160), rough=90, metal=110, height=2)
            for a in (0.10, 0.76):
                for i in range(7):
                    put(a, 0.26 + i * 0.045, a + 0.14, 0.28 + i * 0.045, (28, 27, 27), height=-1)
            rivets(s, [x + (0.06 + i * 0.11) / 16 for i in range(9)], (0.07, 0.93), 2, 1.4)
        elif kind == 3:  # canvas curtain and tailgate
            put(0, 0, 1, 0.70, (104, 110, 84), rough=218)
            for i in range(14):
                s.shade(x + (i / 14) / 16, 0.05, x + (i / 14 + 0.035) / 16, 0.70, 0.84)
            put(0.485, 0.06, 0.515, 0.70, (42, 44, 36), height=-1)
            for i in range(7):  # lacing
                put(0.44, 0.12 + i * 0.08, 0.56, 0.14 + i * 0.08, (180, 168, 132), height=2)
            for i in range(4):
                put(0.02, 0.70 + i * 0.07, 0.98, 0.765 + i * 0.07, [c * f for c, f in zip((74, 80, 60), (rng.uniform(0.9, 1.1),) * 3)], height=0)
            put(0, 0.98, 1, 1, (40, 40, 36))
            for a in (0.08, 0.48, 0.88):
                put(a, 0.69, a + 0.04, 0.99, (52, 54, 44), height=2)
    dirt(s, 0.62, 0.42, streaks=0.10)

    s = sheet.strip("grille", 24, (30, 30, 30), rough=170, grain=0.02)
    for k in range(256):
        s.rect(k / 256, 0, k / 256 + 4 / size, 1, (150, 152, 151), 65, 150, 170, height=2)
        s.shade(k / 256 + 3 / size, 0, k / 256 + 4 / size, 1, 0.6)
    s.rect(0, 0.46, 1, 0.54, (120, 122, 121), 65, 150, 170, height=2)
    for t0, t1 in ((0, 0.12), (0.88, 1)):
        s.rect(0, t0, 1, t1, (184, 186, 185), 55, 160, 190, height=3)

    s = sheet.strip("louvres", 20, (58, 57, 55), rough=160, metal=20, grain=0.02)
    for i in range(5):
        s.shade(0, i / 5, 1, i / 5 + 0.05, 1.7)
        s.shade(0, i / 5 + 0.10, 1, i / 5 + 0.20, 0.42)
        s.height[s._box(0, i / 5, 1, i / 5 + 0.1)] = 2
    for k in range(16):
        s.rect(k / 16, 0, k / 16 + 8 / size, 1, (66, 65, 62), height=2)

    s = sheet.strip("planks", 32, (128, 104, 76), rough=208, grain=0.05)
    for i in range(4):
        cut = rng.random()
        for k in range(8):
            a = (k + cut) / 8
            tone = rng.uniform(0.80, 1.12)
            for b, c in ((a, min(a + 1 / 8, 1)), (0, a + 1 / 8 - 1)):
                if c > b:
                    s.shade(b, i / 4, c, (i + 1) / 4, tone)
            s.shade(a, i / 4, a + 3 / size, (i + 1) / 4, 0.42)
        s.colour[i * 8:i * 8 + 8] *= (1 + 0.10 * (wave(8, 90) - 0.5) + 0.12 * (wave(100, 400) - 0.5))[None, :, None]
        s.shade(0, i / 4, 1, i / 4 + 0.04, 0.40)
        s.height[i * 8] = -2
        rivets(s, [k / 32 + 0.006 for k in range(32)], (i / 4 + 0.12,), 2, 0.45)
    mix(s, np.broadcast_to(0.22 * wave(4, 50), (32, size)), (96, 92, 84))

    s = sheet.strip("plate", 12, (206, 204, 194), rough=95, spec=130, grain=0.01)
    s.rect(0, 0, 1, 0.09, (44, 44, 43), height=1)
    s.rect(0, 0.91, 1, 1, (44, 44, 43), height=1)

    s = sheet.strip("buffer", 12, (118, 114, 108), rough=92, spec=140, metal=170, grain=0.03)
    s.colour *= np.interp((np.arange(12) + 0.5) / 12, (0, 0.3, 0.6, 1), (1.05, 1.28, 0.82, 0.70))[:, None, None]
    mix(s, np.broadcast_to(0.55 * wave(12, 120) ** 2, (12, size)), (64, 50, 40), 170)

    s = sheet.strip("rungs", 16, (30, 29, 28), rough=200)
    for k in range(128):
        s.rect(k / 128 + 0.002, 0, k / 128 + 0.002 + 5 / size, 1, (134, 130, 120), 130, metal=70, height=2)
        s.shade(k / 128 + 0.002 + 4 / size, 0, k / 128 + 0.002 + 5 / size, 1, 0.6)
    for t0, t1 in ((0, 0.18), (0.82, 1)):
        s.rect(0, t0, 1, t1, (142, 138, 128), 130, metal=70, height=3)

    s = sheet.strip("tank", 28, (92, 94, 92), rough=130, metal=50, grain=0.02)
    s.colour *= np.interp((np.arange(28) + 0.5) / 28, (0, 0.18, 0.5, 1), (1.05, 1.28, 0.96, 0.62))[:, None, None]
    level(s, 0.50, depth=0.75)
    for k in range(16):
        x = k / 16
        s.rect(x + 0.006, 0, x + 0.006 + 8 / size, 1, (54, 53, 51), 170, height=2)
        s.shade(x + 0.006 + 8 / size, 0, x + 0.006 + 10 / size, 1, 0.65)
        s.rect(x + 0.007, 0.42, x + 0.0085, 0.56, (150, 146, 136), height=3)
        s.shade(x + 0.034, 0, x + 0.034 + 12 / size, 1, 0.70)
    dirt(s, 0.45, 0.55, streaks=0.12)

    s = sheet.strip("equip", 28, (132, 134, 130), rough=140, grain=0.02)
    s.shade(0, 0, 1, 0.10, 1.12)
    level(s, 0.18, depth=0.55)
    for k in range(16):
        x = k / 16
        s.shade(x, 0, x + 1 / 16, 1, rng.uniform(0.86, 1.06))
        seam(s, x, 0, 1, 3, 0.45)
        for a in (0.010, 0.050):
            s.rect(x + a, 0.13, x + a + 5 / size, 0.30, (74, 74, 72), height=2)
        if k % 2:
            for i in range(9):
                s.rect(x + 0.014 + i * 0.004, 0.42, x + 0.0158 + i * 0.004, 0.82, (44, 44, 43), height=-2)
        else:
            blob(s, x + 0.014, 0.40, x + 0.048, 0.84, (118, 120, 116), 2, 1, height=1)
            rivets(s, [x + 0.016, x + 0.030, x + 0.045], (0.44, 0.76), 2, 1.4)
    dirt(s, 0.70, 0.40, (72, 64, 54), 0.18)

    s = sheet.strip("insul", 12, (112, 62, 42), rough=60, spec=150, grain=0.01)
    shed = (across * 128) % 1
    s.colour *= np.interp(shed, (0, 0.25, 0.55, 0.62, 0.95, 1), (0.8, 1.45, 1.05, 0.40, 0.45, 0.8))[None, :, None]
    s.height[:] = np.where(shed < 0.58, 2, -1)[None]
    s.shade(0, 0, 1, 0.3, 1.12)

    s = sheet.strip("vents", 24, (34, 33, 32), rough=195, grain=0.02)
    cells = (np.arange(24)[:, None] // 2 + np.arange(size)[None] // 2) % 2
    s.colour *= (0.70 + 1.05 * cells)[..., None]
    for t0, t1 in ((0, 0.13), (0.87, 1)):
        s.rect(0, t0, 1, t1, (96, 94, 89), 140, metal=40, height=2)
    for k in range(16):
        s.rect(k / 16, 0, k / 16 + 9 / size, 1, (96, 94, 89), 140, metal=40, height=2)
        s.rect(k / 16 + 1 / 32, 0.13, k / 16 + 1 / 32 + 4 / size, 0.87, (74, 72, 68), height=1)
        rivets(s, (k / 16 + 3 / size,), (0.04, 0.50, 0.92), 3, 1.5)

    s = sheet.strip("black", 8, (28, 28, 29), rough=150, spec=110, grain=0.03)
    s.shade(0, 0.1, 1, 0.35, 1.5)

    s = sheet.strip("flaps", 12, (34, 33, 32), rough=215, grain=0.04)
    s.shade(0, 0, 1, 0.12, 1.5)
    for k in range(256):
        s.shade(k / 256, 0.12, k / 256 + 3 / size, 1, 0.68)
    dirt(s, 0.10, 0.70, (108, 90, 68), 0.1)

    lens("headlamp", 12, (222, 224, 218), 235, flutes=128)
    lens("amber", 8, (206, 120, 34), 60, (60, 59, 57), 128)

    s = sheet.strip("interior", 24, (30, 29, 28), rough=215, grain=0.03)
    s.light[:] = 26
    s.shade(0, 0, 1, 0.12, 0.7)
    s.shade(0, 0.30, 1, 0.34, 1.6)  # luggage rack
    for k in range(32):
        x = k / 32
        blob(s, x + 0.004, 0.44, x + 0.013, 1, (84, 60, 48), 3, 1, 205, light=20, height=2)  # back with head rest
        blob(s, x + 0.005, 0.44, x + 0.012, 0.56, (132, 124, 106), 2, 1, 205, light=26, height=2)
        blob(s, x + 0.011, 0.76, x + 0.022, 0.92, (72, 51, 41), 2, 1, 205, light=16, height=1)

    for name, colour in {**PAINTS, **PLAIN}.items():
        s = sheet.strip("plain_" + name, 8, colour, rough=75, spec=140, grain=0.012)
        s.colour *= (1.03 - 0.10 * wave(10, 80))[None, :, None]
    return sheet


def loft(p, stations, strips, front, back, over=None):
    """Body through cross-sections. stations: front (-y) to back, each (y, [(x, z), ...]) with the right
    half of the section from the sill up to the centre line. strips: (name, top row, bottom row) for
    each step of the section; over = {interval: strips} for intervals that differ."""
    uv = p.sheet.uv
    start, long = stations[0][0], stations[-1][0] - stations[0][0]
    for n, ((yb, b), (ya, a)) in enumerate(zip(stations, stations[1:])):  # b lies nearer the front
        sa, sb = (ya - start) / long, (yb - start) / long
        for i, (name, t0, t1) in enumerate((over or {}).get(n, strips)):
            for side in (1, -1):
                pts = [(side * b[i][0], yb, b[i][1]), (side * a[i][0], ya, a[i][1]),
                       (side * a[i + 1][0], ya, a[i + 1][1]), (side * b[i + 1][0], yb, b[i + 1][1])]
                tex = [uv(name, sb, t1), uv(name, sa, t1), uv(name, sa, t0), uv(name, sb, t0)]
                if pts[2] == pts[3] or pts[0] == pts[1]:
                    continue
                p.face(pts if side > 0 else pts[::-1], tex if side > 0 else tex[::-1])
    for (y, ring), name, way in ((stations[0], front, 1), (stations[-1], back, -1)):
        half = [(x, z) for x, z in ring if x > 1e-6]
        outline = half + [(0, z) for x, z in ring if x <= 1e-6] + [(-x, z) for x, z in half[::-1]]
        low, high = min(z for _, z in outline), max(z for _, z in outline)
        wide = max(abs(x) for x, _ in outline)
        outline = outline if way > 0 else [(-x, z) for x, z in outline]
        p.face([(x, y, z) for x, z in outline],
               [uv(name, 0.04 + 0.03 * x / wide, 0.95 - 0.9 * (z - low) / (high - low)) for x, z in outline])


def wheel(p, x, y, r, wide, sides):
    """Wheel with its hub on the outside; x is the outer face."""
    way = 1 if x > 0 else -1
    ring = [(r * math.cos(2 * math.pi * k / sides), r * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
    ring = ring if way > 0 else ring[::-1]
    uv = p.sheet.uv
    for radius, name, out in ((1.0, "tyre", 0.0), (0.55, "hub", 0.003)):
        p.face([(x + way * out, y + a * radius, r + b * radius) for a, b in ring],
               [uv(name, 0.1 + 0.01 * a / r, 0.5 + 0.4 * b / r) for a, b in ring])
    for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
        inner = x - way * wide
        p.face([(x, y + c, r + d), (x, y + a, r + b), (inner, y + a, r + b), (inner, y + c, r + d)],
               [uv("tyre", s, t) for s, t in ((0, 0), (0.02, 0), (0.02, 1), (0, 1))])


def wheels(p, level, places, half, r, wide=0.05):
    for y in places:
        for side in (-1, 1):
            if level == 2:
                a, b = sorted((side * half, side * (half - wide)))
                p.box(a, y - r * 0.85, b, y + r * 0.85, 0, r * 1.7, "tyre")
                continue
            wheel(p, side * half, y, r, wide, 12 if level == 0 else 7)


def cabin(p, level, y0, y1, half, foot, high, bonnet=0.0):
    """Lorry cab, optionally with a bonnet in front."""
    if bonnet:
        p.box(-half * 0.62, y0 - bonnet, half * 0.62, y0, foot, foot + (high - foot) * 0.48, "cab")
        if level < 2:
            p.box(-half * 0.5, y0 - bonnet - 0.006, half * 0.5, y0 - bonnet, foot + 0.02, foot + (high - foot) * 0.42, "dark")
            for side in (-1, 1):
                p.box(side * half * 0.8 - 0.045, y0 - bonnet, side * half * 0.8 + 0.045, y0, foot, foot + 0.07, "cab")
    lamp_y = y0 - bonnet
    middle = foot + (high - foot) * 0.50
    loft(p, [(y0, [(half, foot), (half, middle), (half * 0.93, high - 0.02), (0, high)]),
             (y1, [(half, foot), (half, middle), (half * 0.93, high - 0.02), (0, high)])],
         [("cab", 0.3, 1), ("glass" if level == 2 else "cab", 0, 0.3), ("cab", 0, 0.1)], "cab", "cab")
    p.panel([(-half * 0.88, y0 - 0.004, middle + 0.01), (half * 0.88, y0 - 0.004, middle + 0.01),
             (half * 0.82, y0 - 0.004, high - 0.035), (-half * 0.82, y0 - 0.004, high - 0.035)], "glass")
    if level < 2:
        for side in (-1, 1):
            pts = [(side * (half + 0.004), y0 + 0.03, middle + 0.01), (side * (half + 0.004), y1 - 0.07, middle + 0.01),
                   (side * (half * 0.94 + 0.004), y1 - 0.07, high - 0.045), (side * (half * 0.94 + 0.004), y0 + 0.03, high - 0.045)]
            p.panel(pts if side > 0 else pts[::-1], "glass")
            p.box(side * half * 0.78 - 0.025, lamp_y - 0.010, side * half * 0.78 + 0.025, lamp_y + 0.01, foot + 0.015, foot + 0.055, "lamp")
        p.box(-half, lamp_y - 0.028, half, lamp_y - 0.008, foot - 0.03, foot + 0.005, "dark")


def bogies(p, level, places, half=0.135):
    for y in places:
        p.box(-half, y - 0.20, half, y + 0.20, 0.035 if level < 2 else 0.0, 0.115, "bogie")
        if level < 2:
            wheels(p, level, (y - 0.12, y + 0.12), half + 0.006, 0.055, 0.03)


def section(w, foot, eave, top):
    return [(w * 0.97, foot), (w, foot + 0.05), (w, eave), (w * 0.66, top - 0.02), (0, top)]


def rail_strips(name):
    return [(name, 0.86, 1), (name, 0, 0.86), ("roof", 0, 0.5), ("roof", 0.5, 1)]


def pantograph(p, level, y, foot, high):
    if level == 2:
        return
    for s in (-1, 1):
        p.bar((s * 0.08, y + 0.10, foot), (s * 0.05, y - 0.08, foot + high * 0.5), 0.010, "dark")
        p.bar((s * 0.05, y - 0.08, foot + high * 0.5), (s * 0.07, y + 0.06, foot + high), 0.010, "dark")
    p.box(-0.13, y + 0.05, 0.13, y + 0.07, foot + high, foot + high + 0.010, "chrome")


VEHICLE = """		shader = "standard"
		additional_shader_defines = { "EMISSIVE_NIGHT" }
		shader_file = "gfx/FX/pdxmesh.shader\""""

ROAD = (0.0, 1.5, 0.5)  # vanilla's car changes at the same sizes


def publish(folder, name, build, sheet, sound=None, particle=None, spot=None, percent=(0.0, 6.0, 3.0), scale=None):
    if not kit.wanted(name):
        return
    shapes, settings = [], []
    files = ["%s_%s.dds" % (TEXTURE, end) for end in ("diffuse", "normal", "properties")]
    for level in range(3):
        shape = "%s_LOD_%dShape" % (name, level)
        shapes.append((shape, level, [build(sheet, level).finish("%s%d" % (name, level))], files, "standard"))
        settings.append(kit.SETTING.format(shape=shape, texture=TEXTURE, shading=VEHICLE))
    pdxblender.export_shapes(folder / (name + ".mesh"), shapes, percent, {"loc_light": spot} if spot else None)
    levels = "".join("\t\tlod = { index = %d percent = %s }\n" % (i, p) for i, p in enumerate(percent) if i)
    text = "# Cold War Project: generated by tools/3d/vehicles.py\n\npdxmesh = {\n\tname = \"%s_mesh\"\n\tfile = \"%s.mesh\"\n\n" % (name, name)
    text += "\tlod_percentages = {\n" + levels + "\t}\n" + "".join(settings) + "}\n"
    text += "\nentity = {\n\tname = \"%s_entity\"\n\tpdxmesh = \"%s_mesh\"\n\n\tdefault_state = \"moving\"\n\tstate = {\n\t\tname = \"moving\"\n" % (name, name)
    if particle:
        node = 'node = "loc_light" ' if spot else ""
        text += "\n\t\tstart_event = { time = 0 %sparticle = \"%s\" trigger_once = yes }\n" % (node, particle)
    if sound:
        text += "\t\tstart_event = { sound = { soundeffect = \"event:/SFX/Vehicles/%s\" } keep_sound = yes }\n" % sound
    (folder / (name + ".asset")).write_bytes((text + "\t}\n" + ("\n\tscale = %s\n" % scale if scale else "") + "}\n").encode("utf-8"))


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/infrastructure/vehicles"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    for i, colour in enumerate(PAINTS, 1):
        publish(out, "cwp_car_saloon_%02d" % i, kit.model("car_saloon")(colour), sheet, "car", percent=ROAD, scale=0.4)
    publish(out, "cwp_truck_lorry_01", kit.model("truck_lorry"), sheet, "flatbed_truck", percent=ROAD, scale=0.45)
    publish(out, "cwp_truck_artic_01", kit.model("truck_artic"), sheet, "flatbed_truck", percent=ROAD, scale=0.45)
    publish(out, "cwp_train_diesel_01", kit.model("train_diesel"), sheet, "train/diesel", "trains/diesel_lights", (0, -1.03, 0.33))
    publish(out, "cwp_train_electric_01", kit.model("train_electric"), sheet, "train/electric", "trains/electric_lights_01", (0, -0.92, 0.22))
    publish(out, "cwp_train_fast_01", kit.model("train_fast"), sheet, "train/electric", "trains/electric_lights_01", (0, -1.0, 0.18))
    for name in ("green", "blue", "coach_fast"):
        publish(out, "cwp_train_coach_" + name.replace("coach_", ""), kit.model("train_coach")("side_" + name), sheet, None, "trains/passenger_lights")


if __name__ == "__main__":
    main()
