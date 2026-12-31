"""City airport: runway, apron, terminal, control tower, hangars, parked airliners and everything that serves them.

    blender --background --factory-startup --python tools/3d/airport.py -- [OUT_DIR]

Original model and textures, on a 2 x 2 plot of the city grid.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np

import kit
from factories import Canvas

TEXTURE = "cwp_airport_01"
X0, X1, Y0, Y1 = -0.93, 0.93, -0.86, 0.86  # the plot
FIELD = (X0, Y0, X1, 0.14)  # runway, taxiways and apron are one picture
G = 0.012  # height of all paving
DEEP = -0.12
STANDS = ((-0.25, 0.075), (0.08, 0.095), (0.42, 0.084), (0.76, 0.080))  # x and the place of the nose; wings keep clear of the grid of kit.split_ground
WHITE, YELLOW, RED = (178, 178, 172), (184, 146, 44), (150, 52, 42)
LIVERY = [(40, 78, 138), (168, 54, 42), (36, 108, 84), (190, 128, 38)]
# Plain colours, 32 texels each: colour, roughness, metal, light at night
SWATCH = {"dark": ((30, 31, 33), 170, 0, 0), "metal": ((156, 160, 162), 95, 120, 0), "grey": ((104, 108, 110), 150, 20, 0), "white": ((186, 187, 184), 120, 0, 0),
          "red": (RED, 125, 0, 0), "yellow": (YELLOW, 130, 0, 0), "blue": ((46, 78, 118), 110, 10, 0), "green": ((62, 92, 70), 120, 0, 0),
          "silver": ((142, 146, 150), 80, 60, 0), "glass": ((42, 54, 64), 45, 0, 0), "lamp": ((226, 214, 176), 90, 0, 235), "signal": ((206, 60, 44), 90, 0, 235),
          "timber": ((92, 72, 52), 200, 0, 0), "sand": ((158, 146, 118), 170, 0, 0), "orange": ((196, 98, 38), 140, 0, 0), "maroon": ((104, 40, 40), 110, 10, 0)}


# ---------------------------------------------------------------- texture

def paint_field(s):
    """The airfield seen from above, painted in the model's own x and y."""
    w, h, rng = s.size, s.pixels, s.rng
    fx, fy = w / (FIELD[2] - FIELD[0]), h / (FIELD[3] - FIELD[1])
    gx, gy = FIELD[0] + s.across / fx, FIELD[3] - s.down / fy

    def rect(x0, y0, x1, y1, colour, **more):
        s.box((x0 - FIELD[0]) * fx, (FIELD[3] - y1) * fy, (x1 - x0) * fx, (y1 - y0) * fy, colour, **more)

    def line(points, wide, colour, strength=1.0, soft=1.0, dash=0, **more):
        share = np.zeros((h, w))
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            dx, dy = bx - ax, by - ay
            f = np.clip(((gx - ax) * dx + (gy - ay) * dy) / (dx * dx + dy * dy), 0, 1)
            near = np.clip((wide / 2 - np.hypot(gx - ax - f * dx, gy - ay - f * dy)) * 480 / soft + 0.5, 0, 1)
            if dash:
                near = near * ((f * math.hypot(dx, dy) / dash) % 1 < 0.55)
            share = np.maximum(share, near)
        s.put(share * strength, colour, **more)

    def curve(a, corner, b, n=7):
        return [tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * q + t * t * r for p, q, r in zip(a, corner, b)) for t in np.linspace(0, 1, n)]

    def lamp(x, y, colour):
        s.box((x - FIELD[0]) * fx - 1, (FIELD[3] - y) * fy - 1, 3, 2, colour, rough=90, light=235, height=1)

    # Grass, mown in stripes along the runway.
    s.weather(0.10, 90, 40)
    s.colour *= (1 + 0.05 * np.sign(np.sin(gy * 160)))[..., None]
    s.blots((124, 114, 74), 0.9, 0.6, 60, 30)
    s.blots((62, 76, 44), 0.9, 0.5, 40, 20)
    tar, concrete = (76, 77, 79), (134, 132, 125)
    # Asphalt: runway with shoulders, taxiway, exits.
    exits = [[(-0.775, -0.70), (-0.775, -0.46)], [(0.775, -0.70), (0.775, -0.46)], [(-0.12, -0.72), (-0.34, -0.46)], [(0.12, -0.72), (0.34, -0.46)]]
    for grow, colour in ((0.016, (92, 90, 82)), (0, tar)):
        rect(-0.815 - grow, -0.852 - grow / 2, 0.815 + grow, -0.658 + grow, colour, rough=205, height=1)
        line([(-0.87, -0.46), (0.87, -0.46)], 0.074 + grow, colour, rough=205, height=1)
        for a, b in exits:
            line([a, b], 0.074 + grow, colour, rough=205, height=1)
    hard = (s.height > 0.5)
    s.colour *= np.where(hard, 1 + 0.05 * s.noise(50, 14) + 0.03 * s.noise(3, 3), 1)[..., None]
    rect(-0.815, -0.852, 0.815, -0.658, (68, 69, 72))
    s.colour *= np.where((gy < -0.658) & (gy > -0.852) & (abs(gx) < 0.815), 1 + 0.05 * s.noise(120, 5) + 0.03 * s.noise(3, 3), 1)[..., None]
    for _ in range(9):  # patched seams
        x, y = rng.uniform(-0.75, 0.6), rng.uniform(-0.84, -0.68)
        rect(x, y, x + rng.uniform(0.04, 0.16), y + rng.uniform(0.01, 0.03), np.array(tar) * rng.uniform(0.72, 0.88))
    mid = -0.755
    for side in (-1, 1):  # rubber in the touchdown zones, heaviest on both sides of the centre line
        for _ in range(46):
            x, y = side * rng.normal(0.47, 0.085), mid + rng.choice((-1, 1)) * abs(rng.normal(0.016, 0.009))
            line([(x - 0.07, y), (x + 0.07, y + rng.uniform(-0.003, 0.003))], 0.004, (34, 34, 36), 0.33, 2)
    # Runway marks.
    for y in (-0.845, -0.665):
        rect(-0.80, y - 0.0025, 0.80, y + 0.0025, WHITE)
    for k in range(17):
        x = -0.63 + k * 1.26 / 17
        rect(x + 0.012, mid - 0.003, x + 0.060, mid + 0.003, WHITE)
    for side in (-1, 1):
        rect(min(side * 0.80, side * 0.794), -0.845, max(side * 0.80, side * 0.794), -0.665, WHITE)
        for i in range(12):
            y = mid + (i - 5.5) * 0.0145 + (0.004 if i > 5 else -0.004)
            rect(min(side * 0.785, side * 0.700), y - 0.0043, max(side * 0.785, side * 0.700), y + 0.0043, WHITE)
        for x, long, rows in ((0.585, 0.050, (0.030, 0.044, 0.058)), (0.460, 0.060, (0.040, 0.048)), (0.345, 0.050, (0.030, 0.044)), (0.250, 0.050, (0.030,))):
            for up in (-1, 1):
                for r in rows:
                    y = mid + up * r
                    rect(side * x - long / 2, y - 0.0042, side * x + long / 2, y + 0.0042, WHITE)
        for y in np.linspace(-0.843, -0.667, 13):
            lamp(side * 0.806, y, (150, 220, 160))
        for x in (0.845, 0.875, 0.905):  # approach lights
            rect(side * x - 0.004, mid - 0.055, side * x + 0.004, mid + 0.055, (112, 110, 102), height=1)
            for y in np.linspace(-0.05, 0.05, 5):
                lamp(side * x, mid + y, (228, 222, 200))
        for k in range(4):  # glide path lights beside the touchdown marks
            lamp(side * 0.46, -0.645 + k * 0.011, (226, 90, 70) if k < 2 else (230, 226, 210))
    for x in np.linspace(-0.76, 0.76, 20):
        for y in (-0.853, -0.657):
            lamp(x, y, (232, 224, 190))
    # Wear of the runway marks where the wheels meet the ground.
    s.colour *= np.where((abs(gy - mid) < 0.09) & (gx > -0.81), 1 - 0.10 * np.clip(s.noise(30, 3), 0, 2), 1)[..., None]
    # Apron of concrete slabs.
    rect(X0, -0.412, X1, 0.14, concrete, rough=195, height=1)
    slab, top = 0.0465, int((0.14 + 0.412) * fy)
    column, row = np.floor((gx - X0) / slab).astype(int), np.floor((0.14 - gy) / slab).astype(int)
    tones = rng.normal(1, 0.038, (20, 60))
    s.colour[:top] *= (tones[np.minimum(row, 19), column] * (1 + 0.035 * s.noise(40, 24) + 0.02 * s.noise(3, 3)))[:top, :, None]
    joint = (((gx - X0) % slab) * fx < 1) | (((0.14 - gy) % slab) * fy < 1)
    s.colour[:top] *= np.where(joint, 0.80, 1.0)[:top, :, None]
    s.height[:top] -= 0.6 * joint[:top]
    for _ in range(26):  # renewed slabs
        x, y = X0 + rng.integers(40) * slab, 0.14 - slab * (1 + rng.integers(11))
        rect(x + 0.002, y + 0.002, x + slab, y + slab, np.array(concrete) * rng.choice((0.84, 1.10, 1.14)))
    # Oil, soot and tyre tracks.
    for x, nose in STANDS:
        for dx, dy, r in ((0, -0.035, 0.008), (-0.045, -0.14, 0.013), (0.045, -0.14, 0.013), (0, -0.15, 0.016), (-0.09, -0.15, 0.010), (0.09, -0.15, 0.010)):
            for _ in range(4):
                a, b = x + dx + rng.normal(0, r * 0.7), nose + dy + rng.normal(0, r * 0.8)
                s.spot((a - FIELD[0]) * fx, (FIELD[3] - b) * fy, r * fx * rng.uniform(0.3, 1), r * fy * rng.uniform(0.3, 1), (62, 60, 57), rough=120)
        for dx in (-0.018, 0.018):
            line([(x + dx, -0.33), (x + dx, nose - 0.12)], 0.007, (70, 68, 66), 0.35, 3)
    for y in (-0.350, -0.320):
        line([(-0.9, y), (0.9, y)], 0.010, (66, 65, 63), 0.32, 4)
    s.blots((84, 80, 74), 1.3, 0.35, 50, 20)
    # Guide lines, first a dark edge and then the paint.
    lanes = [[(-0.87, -0.46), (0.87, -0.46)], [(-0.90, -0.335), (0.90, -0.335)]]
    lanes += [curve((x, -0.36), (x, -0.46), (x + 0.10 * (1 if x < 0 else -1), -0.46)) for x in (-0.70, 0.70)] + [[(x, -0.335), (x, -0.365)] for x in (-0.70, 0.70)]
    for x, side in ((-0.775, 1), (0.775, -1)):
        lanes += [[(x, -0.46), (x, -0.70)], curve((x, -0.70), (x, mid), (x + side * 0.07, mid)), curve((x, -0.52), (x, -0.46), (x + side * 0.07, -0.46))]
    for side in (-1, 1):
        lanes += [curve((side * 0.02, mid), (side * 0.10, -0.745), (side * 0.15, -0.685)), [(side * 0.15, -0.685), (side * 0.30, -0.507)], curve((side * 0.30, -0.507), (side * 0.34, -0.46), (side * 0.42, -0.46))]
    for x, nose in STANDS:
        lanes += [curve((x + 0.09, -0.335), (x, -0.335), (x, -0.24)), curve((x - 0.09, -0.335), (x, -0.335), (x, -0.24)), [(x, -0.24), (x, nose + 0.005)], [(x - 0.018, nose - 0.03), (x + 0.018, nose - 0.03)]]
    lanes += [curve((-0.70, -0.335), (-0.80, -0.335), (-0.80, -0.22)), [(-0.80, -0.22), (-0.80, 0.14)]]
    for points in lanes:
        line(points, 0.0085, (52, 52, 50), 0.8)
    for points in lanes:
        line(points, 0.0042, YELLOW)
    for x, turn in ((-0.775, 0), (0.775, 0)):  # holding bars
        for d, dash in ((0, 0), (0.006, 0), (0.014, 0.012), (0.020, 0.012)):
            line([(x - 0.034, -0.600 - d), (x + 0.034, -0.600 - d)], 0.0032, YELLOW, dash=dash)
    # Stands: red clearance lines, white boxes for the vehicles, bay numbers left out.
    for x, nose in STANDS:
        a, b = x - 0.158, x + 0.158
        line([(a, nose + 0.018), (a, -0.17), (a + 0.05, -0.205), (b - 0.05, -0.205), (b, -0.17), (b, nose + 0.018)], 0.0034, (158, 56, 44))
        for u in (-0.135, 0.095):
            line([(x + u, 0.04), (x + u + 0.04, 0.04), (x + u + 0.04, 0.10), (x + u, 0.10), (x + u, 0.04)], 0.0028, WHITE)
        for k in range(6):
            line([(x + 0.095 + k * 0.007, 0.04), (x + 0.105 + k * 0.007, 0.055)], 0.0026, WHITE, 0.8)
    for y in (-0.262, -0.224):  # road behind the tails
        line([(-0.42, y), (0.92, y)], 0.0032, WHITE)
    line([(-0.42, -0.243), (0.92, -0.243)], 0.0028, WHITE, dash=0.03)
    for x, y in LIGHT:  # places of the light planes
        line([(x, y - 0.045), (x, y + 0.045)], 0.003, YELLOW)
        line([(x - 0.02, y - 0.045), (x + 0.02, y - 0.045)], 0.003, WHITE)
    for x in np.linspace(-0.84, 0.84, 22):  # blue taxiway lamps
        for y in (-0.499, -0.421):
            if y > -0.45 or min(abs(abs(x) - v) for v in (0.775, 0.34)) > 0.06:
                lamp(x, y, (110, 150, 226))


def paint():
    """1024 texels square, top to bottom: field, grass, carpark (one of two mirrored halves), road, terminal (16 bays), roof (seamed
    metal to s 0.5, then felt), skylight, hangar, doors (4 pictures), concrete, cab, shaft, body and fin (liveries), wing, swatch,
    vehicles (16 pictures), leaves, fence."""
    sheet = Canvas(1024, seed=21)
    paint_field(sheet.strip("field", 424, (92, 96, 62), rough=225, spec=90, grain=0.07))
    rng = sheet.rng
    s = sheet.strip("grass", 28, (92, 96, 62), rough=225, spec=90, grain=0.08)
    s.weather(0.10, 50, 10)
    s.blots((124, 114, 74), 1.0, 0.6, 40, 10)
    s.blots((62, 76, 44), 1.0, 0.5, 30, 10)

    s = sheet.strip("carpark", 56, (80, 80, 80), rough=205, grain=0.05)
    s.weather(0.06, 60, 20)
    s.box(0, 0, 1024, 5, (90, 100, 62), 225)
    s.box(0, 5, 1024, 2, (150, 148, 140), height=2)
    for k in range(32):
        s.box(k * 32, 7, 2, 22, WHITE)
        s.spot(k * 32 + 16 + rng.normal(0, 3), 18 + rng.normal(0, 4), rng.uniform(3, 7), rng.uniform(2, 6), (56, 55, 54), rough=130)
    for k in range(8):  # arrows in the aisle
        s.box(k * 128 + 40, 44, 28, 2, WHITE)
        for i in range(4):
            s.box(k * 128 + 68 + i * 2, 41 + i, 2, 8 - 2 * i, WHITE)
    s = sheet.strip("road", 24, (74, 74, 75), rough=205, grain=0.05)
    s.weather(0.06, 80, 6)
    for y in (0, 21):
        s.box(0, y, 1024, 3, (146, 143, 134), height=2)
    for k in range(32):
        s.box(k * 32 + 6, 11, 18, 2, WHITE)

    s = sheet.strip("terminal", 64, (158, 156, 148), rough=150)
    for k in range(16):  # tall hall windows over doors and counters
        x = k * 64
        lit = rng.random() < 0.85
        for i in range(4):
            for y, high in ((5, 9), (15, 16)):
                s.pane(x + 4 + i * 14.4, y, 13, high, s.ROOMS[i % 3] if lit and rng.random() < 0.9 else None, 1.12)
        s.box(x, 33, 64, 5, (112, 128, 136), 120, height=2)
        s.dim(x, 38, 64, 2, 0.6)
        if k % 4 in (1, 2):
            s.doors(x + 8, 41, 48, 19, (124, 128, 128), 4, lit=190, high=0.86)
        else:
            for i in range(3):
                s.pane(x + 5 + i * 18.5, 42, 16, 14, s.room(0.7), blind=0.2)
        s.box(x, 0, 3, 64, (178, 176, 168), height=3)
        s.dim(x + 3, 0, 1, 60, 0.6)
    s.box(0, 0, 1024, 3, (176, 174, 168), height=2)
    s.foot(0.12, 0.75)

    s = sheet.strip("roof", 48, (150, 154, 154), rough=130, metal=25, grain=0.02)
    s.weather(0.05, 70, 30)
    for k in range(64):  # seams, 8 texels apart
        s.box(k * 8, 0, 1, 48, (178, 182, 182), height=2)
        s.dim(k * 8 + 1, 0, 1, 48, 0.78)
    s.box(512, 0, 512, 48, (108, 107, 103), 215, 95, 0, height=0)
    s.colour[:, 512:] *= (1 + 0.05 * s.noise(4, 3) + 0.05 * s.noise(60, 24))[:, 512:, None]
    for k in range(8):
        s.dim(512 + k * 64, 0, 1, 48, 0.72)
        s.box(512 + k * 64 + rng.integers(6, 40), rng.integers(4, 36), rng.integers(8, 18), rng.integers(4, 9), np.array((108, 107, 103)) * rng.choice((0.8, 1.15)))
        s.spot(512 + k * 64 + rng.integers(10, 50), rng.integers(8, 40), rng.uniform(5, 14), rng.uniform(3, 7), (84, 84, 82), rough=120)
    s.runs(70, (92, 90, 84), 0.0, 0.5, 0.25, 2, 0.6)
    s = sheet.strip("skylight", 24, (150, 152, 150), rough=130)
    for k in range(64):
        s.pane(k * 16 + 2, 3, 13, 18, s.ROOMS[k % 4] if rng.random() < 0.75 else None, 1.25)

    s = sheet.strip("hangar", 40, (122, 134, 134), rough=145, metal=30)
    s.ribs(128, 0.10)
    s.weather(0.05, 60, 30)
    for y in (13, 27):
        s.dim(0, y, 1024, 1, 0.75)
    for _ in range(14):  # new sheets
        s.dim(rng.integers(120) * 8, rng.choice((0, 14, 28)), 24, 13, rng.choice((0.86, 1.12)))
    s.blots(s.RUST, 1.5, 0.6, 18, 10)
    s.runs(80, s.RUST, 0.0, 0.6, 0.30, 2, 0.5)

    s = sheet.strip("doors", 40, (86, 100, 110), rough=140)
    for i in range(6):  # sliding leaves of a hangar
        x = i * 256 / 6
        s.box(x, 0, 42, 40, np.array((86, 102, 114)) * (1.08 if i % 2 else 0.92), 140, height=1 + i % 2)
        for a in range(4):
            s.dim(x + 6 + a * 9, 14, 1, 24, 0.78)
        for a in range(3):
            s.pane(x + 5 + a * 11.5, 4, 10, 8, s.room(0.7))
        s.box(x, 0, 1, 40, (52, 58, 62), height=-1)
    for i in range(32):
        s.box(i * 8, 36, 4, 4, YELLOW)
    s.box(256, 0, 256, 40, (166, 160, 148))  # fire station
    for i in range(3):
        s.shutter(256 + 12 + i * 60, 9, 48, 31, RED, 4)
        for a in range(4):
            s.pane(256 + 15 + i * 60 + a * 11, 17, 9, 6, s.ROOMS[1])
    s.casement(256 + 196, 10, 46, 13, (176, 174, 168), 3, room=s.ROOMS[0])
    s.box(256, 2, 180, 4, RED, height=2)
    s.box(512, 0, 256, 40, (44, 46, 48), 180, 90, 0, 26)  # inside of a hangar
    for i in range(8):
        s.box(512 + i * 32, 0, 2, 40, (70, 74, 76), light=20, height=2)
        s.box(512 + i * 32 + 8, 3, 18, 3, (222, 216, 190), light=235)
        s.box(512 + i * 32 + 6, 26, 20, 12, np.array(((120, 60, 46), (70, 88, 104), (110, 104, 84))[i % 3]) * 0.8, light=40)
    s.box(768, 0, 256, 40, (160, 156, 146))  # offices and stores
    for i in range(8):
        if i % 4 == 2:
            s.box(768 + i * 32 + 9, 12, 14, 28, (70, 88, 100), 120, height=-1)
        else:
            s.casement(768 + i * 32 + 4, 9, 24, 15, (180, 178, 170), 2, room=s.room(0.6))
    s.foot(0.15, 0.8)

    s = sheet.strip("concrete", 32, (146, 143, 134), rough=195, grain=0.03)
    s.weather(0.05, 50, 14)
    for k in range(32):
        s.dim(k * 32, 0, 1, 32, 0.85)
    s.dim(0, 15, 1024, 1, 0.86)
    s.blots((94, 90, 84), 1.3, 0.4, 30, 10)
    s = sheet.strip("cab", 32, (178, 180, 178), rough=120)
    for k in range(16):
        x = k * 64
        s.pane(x + 2, 3, 60, 25, None, 1.15)
        s.box(x + 3, 21, 58, 7, (96, 92, 72), light=150)  # desks and screens
        for a in range(5):
            s.box(x + 7 + a * 11, 18, 7, 5, (120, 160, 150), light=235)
        s.box(x + 3, 3, 58, 2, (150, 140, 112), light=110)
        s.box(x, 0, 2, 32, (70, 74, 76), height=2)
    s = sheet.strip("shaft", 24, (164, 160, 150), rough=190, grain=0.03)
    s.weather(0.05, 30, 20)
    for k in range(8):
        for y in range(0, 24, 6):
            s.dim(k * 128, y, 128, 1, 0.86)
        for y in (3, 11, 18):
            if k % 2 == 0:
                s.pane(k * 128 + 51, y, 10, 4, s.room(0.7))
    s.runs(40, (96, 92, 86), 0, 0.3, 0.3, 4, 0.8)

    s = sheet.strip("body", 44, (188, 190, 190), rough=95, spec=120, metal=10, grain=0.01)
    for k, colour in enumerate(LIVERY):  # nose at the left; spine at the top, belly at the bottom
        x, bare = k * 256, k == 3
        s.box(x, 27, 256, 17, (138, 142, 146) if bare else (150, 153, 155), 90, metal=60)
        if bare:
            s.box(x, 0, 256, 27, (158, 162, 166), 80, metal=80)
        if k == 2:
            s.box(x, 0, 256, 27, (190, 191, 186))
            s.box(x, 24, 256, 12, colour)
        elif k == 1:
            s.box(x, 0, 256, 13, colour)
            s.box(x, 24, 256, 3, colour)
        else:
            s.box(x, 19, 256, 9, colour)
            s.box(x, 29, 256, 1.5, colour)
        for i in range(44 if k != 2 else 0):  # the tail wears the colour, sloping forward to the belly
            a = 214 - i * 0.8 if k != 3 else 226
            s.box(x + a, i, 256 - a, 1, colour)
        for a in (40, 78, 120, 162, 200):
            s.dim(x + a, 0, 1, 44, 0.86)
        for i in range(34):
            if i not in (8, 9, 20):
                s.box(x + 38 + i * 5, 21, 3, 4, (52, 60, 68), 50, light=200 if rng.random() < 0.7 else 0)
        for a in (28, 80, 138, 210):
            s.box(x + a, 17, 7, 13, (170, 172, 172), height=1)
            s.box(x + a + 1, 18, 5, 11, (192, 193, 192))
        s.box(x + 9, 11, 9, 8, (34, 42, 50), 45, light=60)  # flight deck
        s.dim(x + 13, 11, 1, 8, 2.2)
        s.box(x, 0, 5, 44, (70, 72, 76) if k % 2 == 0 else (188, 189, 188))
    s = sheet.strip("wing", 36, (166, 170, 173), rough=95, spec=120, metal=35, grain=0.012)
    for a, long in ((0, 512), (512, 256), (768, 256)):  # swept, straight, tailplane; root at the left
        s.box(a, 0, long, 3, (188, 192, 196), 70, metal=110)
        for i in range(1, 9):
            s.dim(a + i * long / 9, 3, 1, 33, 0.84)
        for y in (9, 25):
            s.dim(a, y, long, 1, 0.66 if y > 20 else 0.85)
        s.box(a + long * 0.04, 26, long * 0.52, 10, (150, 154, 158), height=1)
        s.dim(a + long * 0.56, 25, 2, 11, 0.5)
        s.box(a + long * 0.60, 26, long * 0.32, 10, (178, 181, 183), height=1)
        s.dim(a + long * 0.92, 25, 2, 11, 0.5)
        s.box(a + long - 6, 0, 6, 4, (230, 226, 210), light=235)
        if a < 768:  # soot behind the engines, walkway
            for f in (0.33, 0.62):
                s.dim(a + long * f, 12, 10, 24, 0.86)
            s.box(a + 6, 12, long * 0.16, 1, (92, 94, 96))
            s.box(a + 6 + long * 0.16, 12, 1, 12, (92, 94, 96))
    s = sheet.strip("fin", 32, (188, 190, 190), rough=95, spec=120, grain=0.01)
    for k, colour in enumerate(LIVERY):  # leading edge at the left
        x = k * 128
        s.box(x, 0, 128, 32, colour)
        s.box(x, 9, 128, 3, WHITE)
        s.box(x, 14, 128, 1.5, WHITE)
        s.dim(x + 88, 0, 1, 32, 0.6)
        s.dim(x + 88, 16, 40, 1, 0.7)
    for i in range(11):  # 4: steps
        s.box(512, i * 3, 128, 2, (150, 152, 152), height=2)
        s.box(512, i * 3 + 2, 128, 1, (66, 68, 70))
    s.box(640, 0, 128, 32, (150, 154, 156))  # 5: side of a jetty
    for i in range(6):
        s.pane(640 + 4 + i * 21, 7, 18, 12, s.ROOMS[i % 3])
    s.dim(640, 26, 128, 6, 0.75)
    s.box(768, 0, 128, 32, (120, 64, 46))  # 6: mesh of the radar dish
    for i in range(16):
        s.dim(768 + i * 8, 0, 1, 32, 0.6)
        s.dim(768, i * 2, 128, 1, 0.8)
    for i in range(8):  # 7: trunks
        for j in range(3):
            s.box(896 + i * 16 + 1, j * 10 + 2, 14, 9, np.array(((92, 60, 44), (56, 70, 92), (70, 72, 70), (128, 104, 66))[rng.integers(4)]) * rng.uniform(0.8, 1.2), height=1)

    s = sheet.strip("swatch", 16, (110, 110, 110))
    for k, (colour, rough, metal, light) in enumerate(SWATCH.values()):
        s.box(k * 64, 0, 64, 16, colour, rough, metal=metal, light=light)
    s = sheet.strip("vehicles", 32, (100, 100, 100), rough=110, spec=120)

    def side(k, colour, stripe=None, windows=(), wheels=(10, 50)):
        x = k * 64
        s.box(x, 0, 64, 32, colour)
        s.dim(x, 0, 64, 1, 1.2)
        for a, y, w, h, lit in windows:
            s.box(x + a, y, w, h, (44, 56, 66), 45, light=lit, height=-1)
        if stripe:
            s.box(x, 19, 64, 3, stripe)
        s.dim(x, 27, 64, 5, 0.45)
        for a in wheels:
            s.spot(x + a, 27, 5.5, 5.5, (26, 26, 27), rough=190)
            s.spot(x + a, 27, 2.3, 2.3, (132, 134, 134))
    side(0, (180, 178, 168), (52, 92, 134), [(3 + i * 10, 5, 8, 10, 170) for i in range(6)])  # bus
    side(1, (180, 178, 168), (52, 92, 134), [(5, 4, 54, 14, 150)], ())
    side(2, (170, 172, 170), (176, 60, 44), (), (8, 42, 54))  # tanker
    s.colour[:20, 128:192] *= np.interp(np.arange(20), (0, 6, 19), (0.85, 1.12, 0.62))[:, None, None]
    side(3, YELLOW, None, [(26, 4, 22, 10, 60)], (14, 50))  # cab, tug
    side(4, YELLOW, None, [(6, 4, 52, 12, 60)], ())
    side(5, RED, (186, 184, 174), [(4, 5, 12, 9, 80), (19, 5, 10, 9, 80)], (12, 50))  # fire engine
    for i in range(3):
        s.box(5 * 64 + 34 + i * 10, 6, 8, 11, (150, 152, 152), height=1)
    side(6, RED, (186, 184, 174), [(5, 5, 54, 10, 90)], ())
    s.box(7 * 64, 0, 64, 32, np.array(RED) * 1.05)  # its roof with the ladder
    for y in (10, 21):
        s.box(7 * 64 + 6, y, 52, 2, (172, 174, 172), height=2)
    for i in range(12):
        s.box(7 * 64 + 8 + i * 4, 10, 1, 13, (172, 174, 172), height=2)
    s.box(7 * 64 + 1, 5, 4, 22, (90, 130, 210), light=235)
    side(8, (184, 186, 184), (36, 108, 84), (), (10, 52))  # catering, vans
    side(9, (184, 186, 184), None, [(8, 5, 48, 11, 60)], ())
    s.box(10 * 64, 0, 64, 32, (172, 172, 166))  # roof of buses and vans
    for a in (12, 40):
        s.box(10 * 64 + a, 10, 12, 12, (136, 138, 136), height=2)
    s.dim(10 * 64, 0, 64, 2, 0.8)

    s = sheet.strip("leaves", 16, (74, 88, 50), rough=215, spec=90)
    s.foliage(10, 5)
    s = sheet.strip("fence", 12, (120, 124, 122), rough=170)
    for k in range(64):
        s.box(k * 16 + 2, 2, 14, 9, (92, 98, 84))
        s.line(k * 16 + 2, 2, k * 16 + 15, 10, 1, (120, 124, 120))
        s.line(k * 16 + 2, 10, k * 16 + 15, 2, 1, (120, 124, 120))
    return sheet.done()


# ---------------------------------------------------------------- pieces

def tone(name):
    """Skin of one plain colour. A skin is (strip, repeat, offset, rows)."""
    return ("swatch", 0.02, (list(SWATCH).index(name) + 0.35) / 16, (0.3, 0.7))


def cell(strip, k, n, mirror=False, rows=(0.0, 1.0)):
    return (strip, -0.97 / n, (k + 0.985) / n, rows) if mirror else (strip, 0.97 / n, (k + 0.015) / n, rows)


class Part(kit.Part):
    """kit.Part with a frame (x, y, turn in degrees, z) in which pieces are built, and a level of detail."""

    def __init__(self, sheet, level):
        super().__init__(sheet)
        self.level, self.frame = level, (0, 0, 0, 0)

    def stand(self, x=0.0, y=0.0, turn=0.0, z=0.0):
        self.frame = (x, y, turn, z)

    def face(self, points, uvs):
        x, y, turn, z = self.frame
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        super().face([(x + c * u - s * v, y + s * u + c * v, z + w) for u, v, w in points], uvs)

    def skin(self, points, skin):
        """Four-sided face, bottom left first. A strip's name alone keeps its texels square."""
        if isinstance(skin, str):
            long, high = math.dist(points[0], points[1]), max(math.dist(points[1], points[2]), 1e-4)
            skin = (skin, long / high * self.sheet.strips[skin][1] / 1024, points[0][0] * 0.7 + points[0][1] * 0.9)
        self.quad(points, *skin)

    def box(self, x0, y0, x1, y1, z0, z1, side, top=None, skip="", under=None, **sides):
        """skip leaves out walls f(ront), r, b, l; f=, r=, b=, l= give one wall its own skin."""
        o = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for i, key in enumerate("frbl"):
            if key not in skip:
                a, b = o[i], o[(i + 1) % 4]
                self.skin([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], sides.get(key, side))
        if top:
            self.skin([(*q, z1) for q in o], top)
        if under:
            self.skin([(*q, z0) for q in o[::-1]], under)

    def rod(self, a, b, wide, skin):
        """Thin bar, 6 triangles."""
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        u = np.cross(d, (0, 0, 1.0) if abs(d[2]) < 0.9 else (0, 1.0, 0))
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        ring = [wide * 0.6 * (math.cos(t) * u + math.sin(t) * v) for t in (0.5, 0.5 + 2 * math.pi / 3, 0.5 + 4 * math.pi / 3)]
        for k in range(3):
            c, e = ring[k], ring[(k + 1) % 3]
            self.skin([a + c, a + e, b + e, b + c], skin)

    def loft(self, rows, skin, ends=(None, None), shut=True):
        """Skin over rings of points that run anticlockwise seen from the front (-y); skin(i, share) gives s and t."""
        n = len(rows[0])
        for i, (fore, aft) in enumerate(zip(rows, rows[1:])):
            for k in range(n):
                j = (k + 1) % n
                self.face([fore[k], aft[k], aft[j], fore[j]], [skin(i, k / n), skin(i + 1, k / n), skin(i + 1, (k + 1) / n), skin(i, (k + 1) / n)])
        for ring, end in ((rows[0], ends[0]), (rows[-1][::-1], ends[1])):
            if end:
                self.face(ring, [self.uv(end, 0.5 + 0.1 * math.cos(k), 0.5) for k in range(n)])

    def uv(self, skin, f, t):
        strip, repeat, offset, (t0, t1) = skin
        return self.sheet.uv(strip, offset + repeat * f, t0 + (t1 - t0) * t)

    def lathe(self, x, y, profile, sides, skin, cap=None, turn=0.0):
        """Round body through (radius, height) pairs from the foot up; every ring wears the whole skin."""
        ring = [(math.cos(turn + 2 * math.pi * k / sides), math.sin(turn + 2 * math.pi * k / sides)) for k in range(sides + 1)]
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            for k in range(sides):
                spots = [(r0, z0, k, 1), (r0, z0, k + 1, 1), (r1, z1, k + 1, 0), (r1, z1, k, 0)]
                spots = spots[1:] if r0 < 1e-6 else spots[:3] if r1 < 1e-6 else spots
                self.face([(x + r * ring[i][0], y + r * ring[i][1], z) for r, z, i, _ in spots], [self.uv(skin, i / sides, t) for _, _, i, t in spots])
        if cap:
            r, z = profile[-1]
            self.face([(x + r * c, y + r * d, z) for c, d in ring[:-1]], [self.uv(cap, 0.5 + 0.4 * c, 0.5 + 0.4 * d) for c, d in ring[:-1]])

    def lamp(self, x, y, z, r, skin):
        """Small pyramid, 4 triangles."""
        self.lathe(x, y, [(r, z), (0, z + r * 1.6)], 4, tone(skin))


def arch(x0, x1, eave, rise, n):
    """Flat arc from right to left, n pieces."""
    m, h = (x0 + x1) / 2, (x1 - x0) / 2
    a = 2 * math.atan(rise / h)  # half the angle of the arc
    r = h / math.sin(a)
    return [(m + r * math.sin(t), eave + rise - r + r * math.cos(t)) for t in np.linspace(a, -a, n + 1)]


def vault(p, x0, x1, y0, y1, eave, rise, n, roof, middle=None, rim=0.0, edge="white"):
    """Arched roof with its ridge along y and, if wanted, a rim that stands above it at both ends."""
    line = arch(x0, x1, eave, rise, n)
    for i, ((xa, za), (xb, zb)) in enumerate(zip(line, line[1:])):
        strip, repeat, offset, (t0, t1) = roof
        skin = middle if middle and i == n // 2 else (strip, repeat, offset, (t0 + (t1 - t0) * (i + 1) / n, t0 + (t1 - t0) * i / n))
        skin = (skin[0], -skin[1], skin[2] + skin[1], skin[3][::-1])
        p.quad([(xa, y0, za), (xa, y1, za), (xb, y1, zb), (xb, y0, zb)], *skin)
        for y, way in ((y0, 1), (y1, -1)) if rim else ():
            quad = [(xb, y, zb - rim), (xa, y, za - rim), (xa, y, za), (xb, y, zb)]
            p.quad(quad[::way] if way > 0 else [quad[1], quad[0], quad[3], quad[2]], *tone(edge))
    return line


def gable(p, points, y, way, skin, x0, x1, z0, z1):
    """Upright face at y of any outline given from right to left; way 1 faces -y."""
    points = [(x, y, z) for x, z in points][::way]
    p.face(points, [p.uv(skin, ((x - x0) if way > 0 else (x1 - x)) / (x1 - x0), 1 - (z - z0) / (z1 - z0)) for x, _, z in points])


# ---------------------------------------------------------------- planes

# Fuselage: share of length, radius, lift (both in radii)
HULL = [(0, 0.22, -0.25), (0.045, 0.70, -0.12), (0.12, 1, 0), (0.66, 1, 0), (0.86, 0.60, 0.36), (1, 0.12, 0.74)]
# length, radius, height, wing and tailplane (out, leading edge, height, chord, thickness), fin (height, leading edge, chord), engines
# (out, lip, height, length, radius), propellers, start of the wing picture; places along the hull count from its middle, those of the tail from its end
PLANES = {
    "quad": (0.300, 0.0140, 0.045, [(0.008, -0.052, 0.038, 0.088, 0.007), (0.056, -0.018, 0.046, 0.050, 0.005), (0.148, 0.050, 0.065, 0.022, 0.002)],
             [(0.004, -0.040, 0.054, 0.036, 0.003), (0.054, -0.008, 0.059, 0.017, 0.001)], [(0.052, -0.060, 0.056), (0.114, -0.016, 0.026)],
             [(0.056, -0.050, 0.032, 0.046, 0.0080), (0.100, -0.014, 0.041, 0.044, 0.0075)], 0, 0.0),
    "twin": (0.250, 0.0138, 0.045, [(0.008, -0.040, 0.038, 0.080, 0.007), (0.046, -0.012, 0.045, 0.048, 0.005), (0.126, 0.042, 0.065, 0.020, 0.002)],
             [(0.004, -0.038, 0.054, 0.034, 0.003), (0.047, -0.009, 0.059, 0.016, 0.001)], [(0.052, -0.058, 0.054), (0.108, -0.018, 0.025)],
             [(0.046, -0.048, 0.031, 0.052, 0.0100)], 0, 0.0),
    "prop4": (0.240, 0.0138, 0.045, [(0.008, -0.044, 0.038, 0.064, 0.007), (0.060, -0.036, 0.048, 0.048, 0.005), (0.134, -0.020, 0.065, 0.024, 0.002)],
              [(0.004, -0.036, 0.056, 0.032, 0.003), (0.052, -0.029, 0.059, 0.021, 0.001)], [(0.052, -0.055, 0.052), (0.100, -0.026, 0.027)],
              [(0.042, -0.068, 0.046, 0.068, 0.0078), (0.084, -0.060, 0.054, 0.062, 0.0075)], 4, 0.5),
    "prop2": (0.190, 0.0125, 0.040, [(0.0, -0.030, 0.052, 0.038, 0.006), (0.040, -0.030, 0.054, 0.037, 0.005), (0.104, -0.022, 0.065, 0.022, 0.002)],
              [(0.0, -0.014, 0.090, 0.025, 0.003), (0.034, -0.008, 0.091, 0.017, 0.001)], [(0.046, -0.046, 0.044), (0.091, -0.016, 0.027)],
              [(0.037, -0.054, 0.052, 0.062, 0.0078)], 4, 0.5),
}


def foil(p, stations, side, start, long, level):
    """Wing: a sharp nose, a crest at a third of the chord, a flat underside."""
    first, last = stations[0][0], stations[-1][0]

    def spot(st, f, up):
        out, lead, z, chord, thick = st
        return (side * out, lead + f * chord, z + up * thick), p.sheet.uv("wing", start + long * (0.01 + 0.97 * (out - first) / (last - first)), f)
    for a, b in zip(stations, stations[1:]):
        for (f0, u0), (f1, u1), way in (((0, 0), (0.35, 1), 1), ((0.35, 1), (1, 0), 1), ((0, 0), (1, 0), -1)) if level < 2 else (((0, 0.4), (1, 0.4), 1),):
            corners = [spot(a, f0, u0), spot(b, f0, u0), spot(b, f1, u1), spot(a, f1, u1)][::way * side]
            p.face(*zip(*corners))
    if level == 0:
        p.face(*zip(*[spot(last_, f, u) for last_ in (stations[-1],) for f, u in ((0, 0), (1, 0), (0.35, 1))][::side]))


def pod(p, x, y, z, long, r, skin, sides, blades=0, tail=0.0):
    """Engine: round body from the lip at y, narrowing to the back; blades: propeller of so many."""
    rows = [(0, 0.86), (0.30, 1.0), (1.0, tail or 0.30)] if p.level == 0 else [(0, 0.95), (1.0, 0.5)]
    ring = lambda f, q: [(x + r * q * math.cos(2 * math.pi * k / sides), y + f * long, z + r * q * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
    p.loft([ring(*row) for row in rows], lambda i, t: p.uv(skin, t, i / 2), (tone("dark"), tone("dark") if p.level == 0 else None))
    if blades and p.level == 0:
        for k in range(blades // 2):  # two blades in one piece, seen from both sides
            a = math.pi * k * 2 / blades + 0.5
            c, s = math.cos(a), math.sin(a)
            for gap, way in ((-0.0035, 1), (-0.0010, -1)):
                bar = [(x + u * c - v * s, y + gap, z + u * s + v * c) for u, v in ((-0.0205, -0.0022), (0.0205, -0.0022), (0.0205, 0.0022), (-0.0205, 0.0022))]
                p.skin(bar if way > 0 else [bar[1], bar[0], bar[3], bar[2]], tone("grey"))


def airliner(p, kind, livery, x, y, turn, gear=True):
    """Airliner standing at x, y (the middle of its hull), its nose to -y before the turn."""
    p.stand(x, y, turn)
    long, r, high, wing, tail, fin, engines, blades, picture = PLANES[kind]
    L, sides = p.level, (8, 5, 4)[p.level]
    rows = [HULL[i] for i in (range(6), (0, 2, 3, 5), ())[L]] or [(0, 0.45, 0), (0.2, 1, 0), (1, 0.35, 0.4)]
    first = -math.pi / 2 + (math.pi / 4 if L == 2 else 0)
    p.loft([[(r * q * math.cos(first + 2 * math.pi * k / sides), (f - 0.5) * long, high + r * (up + q * math.sin(first + 2 * math.pi * k / sides))) for k in range(sides)] for f, q, up in rows],
           lambda i, t: p.sheet.uv("body", livery / 4 + 0.004 + 0.242 * rows[i][0], min(max(abs(2 * t - 1 + (0.25 if L == 2 else 0)), 0), 1)), (cell("body", 0, 90), cell("body", 0, 90)) if L < 2 else (None, None))
    end = long / 2
    for side in (-1, 1):
        foil(p, wing if L == 0 else [wing[0], wing[-1]], side, picture, 0.5 if picture == 0 else 0.25, L)
        foil(p, [(o, end + a, z, c, t) for o, a, z, c, t in tail], side, 0.75, 0.25, L)
        for out, lip, z, reach, q in engines if L < 2 else ():
            skin = ("fin", 0.03, livery / 8 + 0.005, (0.55, 0.95)) if blades else tone("silver" if livery != 1 else "white")
            pod(p, side * out, lip, z, reach, q, skin, 6 if L == 0 else 3, blades)
            if L == 0 and not blades:
                a, b, w = lip + reach * 0.22, lip + reach * 0.95, 0.0016
                for way in (1, -1):
                    pylon = [(side * out + way * w, a, z + q * 0.6), (side * out + way * w, b, z + q * 0.3), (side * out, b, z + q + 0.006), (side * out, a + 0.012, z + q + 0.006)]
                    p.skin(pylon[::way], tone("silver"))
    # Fin: a wedge, sharp in front.
    (z0, a0, c0), (z1, a1, c1) = fin
    w0, w1 = 0.0024, 0.0012
    low, top = [(0, end + a0, z0), (w0, end + a0 + c0, z0), (-w0, end + a0 + c0, z0)], [(0, end + a1, z1), (w1, end + a1 + c1, z1), (-w1, end + a1 + c1, z1)]
    p.quad([low[0], low[1], top[1], top[0]], *cell("fin", livery, 8))
    p.quad([low[2], low[0], top[0], top[2]], *cell("fin", livery, 8, True))
    if L < 2:
        p.quad([low[1], low[2], top[2], top[1]], *tone("white"))
    if L == 0:
        p.face(top, [p.uv(tone("white"), 0.5, 0.5)] * 3)
        for u, v in ((0, -0.38 * long), (-0.017, 0.006), (0.017, 0.006)) if gear else ():
            p.box(u - 0.003, v - 0.006, u + 0.003, v + 0.006, G - 0.002, high - r * 0.7, tone("dark"))
    p.stand()


def light_plane(p, x, y, turn, colour):
    """Small high-winged plane with one propeller."""
    p.stand(x, y, turn)
    if p.level == 0:
        rows = [(-0.030, 0.0035, 0.030), (-0.022, 0.0055, 0.030), (0.008, 0.0060, 0.032), (0.040, 0.0016, 0.034)]
        p.loft([[(q * u, v, z + q * w) for u, w in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for v, q, z in rows], lambda i, t: p.uv(tone("glass" if i == 1 and t < 0 else colour), 0.5, 0.5), (tone("dark"), None))
        p.box(-0.0063, -0.013, 0.0063, 0.004, 0.031, 0.0365, tone("glass"))
    else:
        p.box(-0.0050, -0.030, 0.0050, 0.036, 0.026, 0.037, tone(colour), tone(colour))
    wing = [(0, -0.014, 0.038, 0.017, 0.003), (0.044, -0.013, 0.0395, 0.014, 0.001)]
    for side in (-1, 1):
        foil(p, wing, side, 0.5, 0.25, max(p.level, 1))
        foil(p, [(0, 0.028, 0.034, 0.012, 0.002), (0.017, 0.030, 0.034, 0.009, 0.001)], side, 0.75, 0.25, 2)
        if p.level == 0:
            p.rod((side * 0.004, -0.010, 0.028), (side * 0.013, -0.010, G), 0.0045, tone("dark"))
    for way in (1, -1):
        fin = [(way * 0.0012, 0.026, 0.035), (way * 0.0012, 0.042, 0.035), (way * 0.0008, 0.043, 0.050), (way * 0.0008, 0.036, 0.050)]
        p.skin(fin[::way], tone(colour))
    if p.level == 0:
        p.skin([(-0.014, -0.0315, 0.0285), (0.014, -0.0315, 0.0285), (0.014, -0.0315, 0.0315), (-0.014, -0.0315, 0.0315)], tone("grey"))
    p.stand()


# ---------------------------------------------------------------- vehicles and small things

def van(p, x, y, turn, k, long=0.05, wide=0.017, high=0.022, end=None, top=None):
    """Box on wheels, nose to -y; k is its picture, end the one of its front. 10 triangles."""
    p.stand(x, y, turn, G)
    end = cell("vehicles", k + 1 if end is None else end, 16)
    p.box(-wide / 2, -long / 2, wide / 2, long / 2, 0.0, high, cell("vehicles", k, 16), top or cell("vehicles", 10, 16), f=end, b=end, l=cell("vehicles", k, 16, True))
    p.stand()


def tanker(p, x, y, turn):
    van(p, x, y, turn, 3, 0.016, 0.017, 0.022, top=tone("yellow"))
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    p.stand(x - s * 0.034, y + c * 0.034, turn, G)
    for z0, z1, w0, w1 in ((0.002, 0.014, 0.0085, 0.0085), (0.014, 0.023, 0.0085, 0.0045)):
        t = (0, 0.55) if z1 > 0.02 else (0.55, 1)
        for way in (1, -1):
            a, b = 0.024 * way, -0.024 * way
            p.quad([(way * w0, b, z0), (way * w0, a, z0), (way * w1, a, z1), (way * w1, b, z1)], *cell("vehicles", 2, 16, rows=t))
            p.quad([(-way * w0, b, z0), (way * w0, b, z0), (way * w1, b, z1), (-way * w1, b, z1)], *tone("silver"))
    p.skin([(-0.0045, -0.024, 0.023), (0.0045, -0.024, 0.023), (0.0045, 0.024, 0.023), (-0.0045, 0.024, 0.023)], tone("white"))
    p.stand()


def car(p, x, y, turn, colour):
    """20 triangles, 10 at level 1."""
    p.stand(x, y, turn, G)
    p.box(-0.0100, -0.0215, 0.0100, 0.0215, -0.001, 0.0095, tone(colour), tone(colour))
    if p.level == 0:
        low, top = ([(-w, a, z), (w, a, z), (w, b, z), (-w, b, z)] for w, a, b, z in ((0.0092, -0.010, 0.016, 0.0095), (0.0074, -0.004, 0.012, 0.0165)))
        for k in range(4):
            j = (k + 1) % 4
            p.skin([low[k], low[j], top[j], top[k]], tone("glass"))
        p.skin(top, tone(colour))
    p.stand()


def baggage(p, x, y, turn, carts=3):
    van(p, x, y, turn, 3, 0.018, 0.012, 0.014, top=tone("yellow"))
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    for k in range(carts):
        d = 0.023 + k * 0.022
        p.stand(x - s * d, y + c * d, turn, G)
        load = ("fin", 0.05, 7 / 8 + 0.004 + 0.03 * k, (0.05, 0.95))
        p.box(-0.0065, -0.009, 0.0065, 0.009, 0.0, 0.013, load, load)
    p.stand()


def stairs(p, x, y, turn, high=0.034):
    """Passenger stairs on a chassis; they climb towards -y, where the plane stands."""
    p.stand(x, y, turn, G)
    w, a, b, c = 0.0065, -0.020, -0.012, 0.022
    p.skin([(w, c, 0.004), (-w, c, 0.004), (-w, b, high), (w, b, high)][::1], cell("fin", 4, 8))
    p.skin([(-w, a, high), (w, a, high), (w, b, high), (-w, b, high)], tone("metal"))
    for way in (1, -1):
        rail = [(way * w, a, high - 0.004), (way * w, b, high - 0.004), (way * w, c, 0.0), (way * w, c, 0.012), (way * w, b, high + 0.011), (way * w, a, high + 0.011)]
        for off in (0.0, -0.0016):
            face = [(q[0] + way * off, *q[1:]) for q in rail]
            p.face(face[::way if off == 0 else -way], [p.uv(tone("white" if off == 0 else "grey"), 0.5, 0.5)] * 6)
    p.box(-w, -0.004, w, 0.016, 0.0, 0.007, tone("yellow"))
    p.rod((0, -0.014, 0.0), (0, -0.014, high), 0.006, tone("grey"))
    p.stand()


def tree(p, x, y, size, k=0):
    high = size * (1.5 + 0.2 * (k % 3))
    sides, turn = (5, 4)[p.level], k * 0.7
    leaf = ("leaves", 0.12, 0.13 * k, (0, 1))
    profile = [(size * 0.45, G + high * 0.25), (size * 0.62, G + high * 0.55), (0, G + high)]
    p.lathe(x + 0.002 * (k % 2), y, profile, sides, leaf, turn=turn)
    if p.level == 0:
        p.rod((x, y, G - 0.01), (x, y, G + high * 0.4), 0.007, tone("timber"))


def mast(p, x, y, high, heads=((0, -1),)):
    p.rod((x, y, G - 0.01), (x, y, high), 0.006, tone("grey"))
    for u, v in heads:
        a, b = x + u * 0.012, y + v * 0.012
        p.box(a - 0.010, b - 0.006, a + 0.010, b + 0.006, high - 0.004, high + 0.002, tone("lamp"), tone("grey"))


def fence(p, points, high=0.026, low=G - 0.003):
    """Seen from both sides, 4 triangles a length."""
    for a, b in zip(points, points[1:]):
        d = math.dist(a, b)
        n = ((b[1] - a[1]) / d * 0.0015, (a[0] - b[0]) / d * 0.0015)
        skin = ("fence", d * 1.1, 0, (0, 1))
        for (c, e), w in (((a, b), 1), ((b, a), -1)):
            c, e = (c[0] + w * n[0], c[1] + w * n[1]), (e[0] + w * n[0], e[1] + w * n[1])
            p.quad([(*c, low), (*e, low), (*e, low + high), (*c, low + high)], *skin)


# ---------------------------------------------------------------- the airport

LIGHT = ((-0.703, 0.047), (-0.603, 0.047), (-0.454, 0.047), (-0.603, -0.105))


def flat_roof(p, x0, y0, x1, y1, z, rim=0.010, wide=0.007, skin=("roof", 0.12, 0.55, (0.05, 0.95))):
    """Roof at z inside a low wall."""
    if p.level:
        return p.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], *skin)
    o, i = ([(x0 + d, y0 + d), (x1 - d, y0 + d), (x1 - d, y1 - d), (x0 + d, y1 - d)] for d in (0, wide))
    for k in range(4):
        j = (k + 1) % 4
        p.skin([(*o[k], z), (*o[j], z), (*o[j], z + rim), (*o[k], z + rim)], tone("white"))
        p.skin([(*o[k], z + rim), (*o[j], z + rim), (*i[j], z + rim), (*i[k], z + rim)], tone("white"))
        p.skin([(*i[j], z), (*i[k], z), (*i[k], z + rim), (*i[j], z + rim)], tone("grey"))
    p.quad([(*q, z + 0.001) for q in i], *skin)


def ground(p):
    """All paving in one plane, so that nothing fights; the edge follows the grid of kit.split_ground."""
    x0, y0, x1, y1 = FIELD
    p.quad([(x0, y0, G), (x1, y0, G), (x1, y1, G), (x0, y1, G)], "field")
    p.quad([(X0, 0.14, G), (X1, 0.14, G), (X1, 0.25, G), (X0, 0.25, G)], "concrete", 0.6)
    p.quad([(X0, 0.25, G), (X1, 0.25, G), (X1, 0.50, G), (X0, 0.50, G)], "concrete", 0.4, 0.3)
    p.quad([(X0, 0.50, G), (X1, 0.50, G), (X1, 0.56, G), (X0, 0.56, G)], "road", 0.8)
    a, b, c, d = CAR_PARK
    m = (b + d) / 2
    p.quad([(a, m, G), (c, m, G), (c, d, G), (a, d, G)], "carpark")
    p.quad([(c, m, G), (a, m, G), (a, b, G), (c, b, G)], "carpark")
    if p.level < 2:
        p.quad([(ROAD[1], b, G), (ROAD[1], Y1, G), (ROAD[0], Y1, G), (ROAD[0], b, G)], "road", 0.15)
    for u, v in ((X0, a), (c, ROAD[0]), (ROAD[1], X1)) if p.level < 2 else ((X0, a), (c, X1)):
        p.quad([(u, b, G), (v, b, G), (v, Y1, G), (u, Y1, G)], "grass", (v - u) * 0.25, u)
    corners = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
    for k in range(4):
        (ax, ay), (bx, by) = corners[k], corners[(k + 1) % 4]
        axis = k % 2
        ends = sorted((corners[k][axis], corners[(k + 1) % 4][axis]))
        cuts = [ends[0]] + [v * 0.25 for v in range(-3, 4)] * (p.level < 2) + [ends[1]]
        for u, v in zip(cuts, cuts[1:]):
            u, v = (u, v) if k < 2 else (v, u)
            line = [(u, ay), (v, ay)] if axis == 0 else [(ax, u), (ax, v)]
            p.wall(*line, DEEP, G, "concrete", 0.12)


CAR_PARK = (-0.42, 0.56, 0.54, 0.86)
ROAD = (0.60, 0.66)


def terminal(p):
    """Hall under four glazed vaults between two lower wings; terrace, canopy, plant and jetties."""
    L = p.level
    x0, x1, y0, y1, eave, rise = -0.16, 0.28, 0.200, 0.445, 0.112, 0.036
    bay = (x1 - x0) / 4
    p.box(x0, y0, x1, y1, G - 0.05, eave, ("terminal", 4 / 16, 0, (0, 1)), r="concrete", l="concrete", b=("terminal", 4 / 16, 4 / 16, (0, 1)))
    for k in range(4 if L < 2 else 1):
        a, b = (x0 + k * bay, x0 + (k + 1) * bay) if L < 2 else (x0, x1)
        n = (5, 5, 2)[L]
        out = 0.026 if L == 0 else 0
        line = vault(p, a, b, y0 - out, y1 + out, eave, rise, n, ("roof", 0.24, 0.02 + 0.05 * k, (0.02, 0.98)), ("skylight", 0.28, 0.1 * k, (0, 1)) if L < 2 else None, 0.008 if L == 0 else 0)
        for y, way in ((y0, 1), (y1, -1)):
            gable(p, line, y, way, ("terminal", 1 / 16, (3 * k + (way > 0)) / 16 % 1, (0.10, 0.46)), a, b, eave, eave + rise)
    if L == 0:  # props under the valleys
        for k in range(5):
            x = x0 + k * bay
            x = min(max(x, x0 + 0.005), x1 - 0.005)
            p.box(x - 0.005, y0 - 0.022, x + 0.005, y0 + 0.001, G - 0.002, eave + 0.002, tone("white"), skip="b")
            p.box(x - 0.005, y1 - 0.001, x + 0.005, y1 + 0.022, G - 0.002, eave + 0.002, tone("white"), skip="f")
    # Wings: a terrace for visitors on the left, plant on the right.
    top = 0.082
    for a, b, bays in ((-0.385, x0, 4), (x1, 0.475, 4)):
        p.box(a, 0.222, b, 0.425, G - 0.05, top, ("terminal", bays / 16, 0.25, (0, 1)), skip="r" if a < 0 else "l", l=("terminal", 0.25, 0.5, (0, 1)), r=("terminal", 0.25, 0.5, (0, 1)))
        flat_roof(p, a, 0.222, b, 0.425, top, skin=("concrete", 0.12, 0.1, (0, 1)) if a < 0 else ("roof", 0.12, 0.55, (0.05, 0.95)))
    if L == 2:
        return
    p.box(-0.20, 0.440, 0.32, 0.492, 0.063, 0.072, tone("white"), ("roof", 0.4, 0.55, (0.1, 0.5)), "b", under=tone("grey"))  # canopy before the entrance
    for x, y in ((0.36, 0.30), (0.42, 0.37)):
        p.box(x - 0.024, y - 0.017, x + 0.024, y + 0.017, top, top + 0.022, tone("grey"), tone("metal"))
    # Jetties to the two stands before the hall: tunnel, round joint on a leg, hood at the plane's door.
    for (x, nose), foot in ((STANDS[1], 0.20), (STANDS[2], 0.222)):
        a, y, z0, z1 = x - 0.062, nose - 0.036, 0.040, 0.062
        side = cell("fin", 5, 8)
        p.box(a - 0.009, y + 0.010, a + 0.009, foot + 0.002, z0, z1, side, tone("white"), "fb", under=tone("grey"))
        p.box(a + 0.008, y - 0.008, x - 0.0145, y + 0.008, z0 + 0.001, z1 - 0.001, side, tone("white"), "lr", under=tone("grey"))
        if L:
            continue
        p.lathe(a, y, [(0.0135, z0 - 0.002), (0.0135, z1 + 0.003)], 7, tone("silver"), tone("white"))
        p.box(a - 0.004, y - 0.004, a + 0.004, y + 0.004, G - 0.002, z0, tone("yellow"))
        p.box(x - 0.020, y - 0.010, x - 0.0138, y + 0.010, z0 - 0.001, z1 + 0.002, tone("dark"), tone("dark"))
    if L:
        return
    for x in np.linspace(-0.19, 0.31, 6):
        p.rod((x, 0.486, G - 0.002), (x, 0.486, 0.065), 0.006, tone("white"))
    for x, y in ((0.36, 0.30), (0.42, 0.37)):  # fans
        for u in (-0.011, 0.011):
            p.lathe(x + u, y, [(0.008, top + 0.022), (0.008, top + 0.026)], 6, tone("grey"), tone("dark"))
    p.box(0.31, 0.375, 0.345, 0.41, top, top + 0.030, tone("sand"), tone("grey"))
    p.box(-0.21, 0.37, x0, 0.41, top, top + 0.030, ("doors", 0.06, 0.76, (0, 1)), ("roof", 0.05, 0.6, (0, 0.5)), "r")
    fence(p, ((-0.381, 0.421), (-0.381, 0.226), (x0 - 0.004, 0.226)), 0.013, top + 0.009)
    for k, (x, y) in enumerate(((-0.345, 0.262), (-0.295, 0.262), (-0.245, 0.262), (-0.345, 0.32), (-0.295, 0.32))):
        p.rod((x, y, top), (x, y, top + 0.026), 0.004, tone("white"))
        p.lathe(x, y, [(0.014, top + 0.021), (0, top + 0.030)], 6, tone(("orange", "white", "yellow", "white", "orange")[k]))


def tower(p):
    """Control tower: tapering shaft, balcony, leaning glass cab, aerials; the radar turns on a trestle beside it."""
    L, x, y = p.level, 0.56, 0.36
    n, turn = (8, 6, 4)[L], math.pi / 8 if L == 0 else 0
    skin = ("shaft", 0.125, 0, (0, 1))
    p.lathe(x, y, [(0.044, G - 0.05), (0.036, 0.20), (0.033, 0.385)] if L == 0 else [(0.044, G - 0.05), (0.033, 0.385)], n, skin, turn=turn)
    if L == 2:
        p.lathe(x, y, [(0.033, 0.385), (0.070, 0.425)], n, tone("white"), turn=turn)
        p.lathe(x, y, [(0.066, 0.425), (0.082, 0.488)], n, ("cab", 0.5, 0, (0, 1)), turn=turn)
        p.lathe(x, y, [(0.088, 0.488), (0.086, 0.506)], n, tone("red"), tone("grey"), turn)
        return p.rod((x, y, 0.50), (x, y, 0.615), 0.010, tone("red"))
    p.lathe(x, y, [(0.033, 0.385), (0.080, 0.418), (0.080, 0.426)], n, tone("white"), tone("grey"), turn)
    p.lathe(x, y, [(0.060, 0.426), (0.060, 0.436)], n, tone("white"), turn=turn)
    p.lathe(x, y, [(0.060, 0.436), (0.076, 0.488)], n, ("cab", 0.5, 0, (0, 1)), turn=turn)
    p.lathe(x, y, [(0.074, 0.487), (0.088, 0.490), (0.086, 0.502), (0.050, 0.510)] if L == 0 else [(0.086, 0.488), (0.086, 0.503)], n, tone("red"), tone("grey"), turn)
    p.box(x + 0.030, y - 0.05, x + 0.115, y + 0.045, G - 0.05, 0.070, ("doors", 0.12, 0.76, (0, 1)), ("roof", 0.12, 0.6, (0.1, 0.9)), "l" if L == 0 else "")
    if L:
        return p.rod((x, y, 0.50), (x, y, 0.615), 0.009, tone("red"))
    for k in range(8):  # railing of the balcony
        a, b = ((x + 0.079 * math.cos(turn + math.pi * i / 4), y + 0.079 * math.sin(turn + math.pi * i / 4)) for i in (k, k + 1))
        c, d = ((x + (q[0] - x) * 0.97, y + (q[1] - y) * 0.97) for q in (a, b))
        p.quad([(*a, 0.425), (*b, 0.425), (*b, 0.443), (*a, 0.443)], "fence", 0.05)
        p.quad([(*d, 0.425), (*c, 0.425), (*c, 0.443), (*d, 0.443)], "fence", 0.05)
    p.lathe(x, y, [(0.022, 0.509), (0.020, 0.526)], 6, tone("white"), tone("grey"))
    p.rod((x, y, 0.52), (x, y, 0.615), 0.007, tone("red"))
    p.lamp(x, y, 0.612, 0.0045, "signal")
    p.rod((x - 0.012, y, 0.585), (x + 0.012, y, 0.585), 0.005, tone("white"))
    for u, v, z in ((0.042, 0.020, 0.565), (-0.038, 0.028, 0.555), (0.010, -0.045, 0.550)):
        p.rod((x + u, y + v, 0.505), (x + u, y + v, z), 0.005, tone("white"))


def radar(p, x, y):
    """Trestle with a turning dish."""
    if p.level == 2:
        return
    w, h = 0.020, 0.135
    if p.level == 0:
        for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            p.rod((x + u * w * 1.25, y + v * w * 1.25, G - 0.002), (x + u * w * 0.8, y + v * w * 0.8, h), 0.006, tone("red"))
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((-1, 1), (-1, -1))):
            p.rod((x + a[0] * w * 1.2, y + a[1] * w * 1.2, 0.03), (x + b[0] * w * 0.85, y + b[1] * w * 0.85, 0.115), 0.005, tone("white"))
        p.lathe(x, y, [(0.007, h + 0.006), (0.005, h + 0.026)], 5, tone("grey"))
    else:
        p.box(x - w, y - w, x + w, y + w, G - 0.05, h, tone("red"))
    p.box(x - w * 1.2, y - w * 1.2, x + w * 1.2, y + w * 1.2, h, h + 0.007, tone("grey"), tone("grey"), under=tone("dark") if p.level == 0 else None)
    p.stand(x, y, 32, h + 0.020)
    n = 4 if p.level == 0 else 2
    ring = [(0.046 * u, 0.012 * (u * u) - 0.010) for u in np.linspace(-1, 1, n + 1)]
    for i, ((a, b), (c, d)) in enumerate(zip(ring, ring[1:])):  # the hollow side faces -y
        low, high = (0.004 + 0.008 * abs(a / 0.046), 0.004 + 0.008 * abs(c / 0.046)), (0.040 - 0.008 * abs(a / 0.046), 0.040 - 0.008 * abs(c / 0.046))
        skin = ("fin", 0.12 / n, 6 / 8 + 0.003 + 0.12 * i / n, (0, 1))
        p.quad([(a, -b, low[0]), (c, -d, low[1]), (c, -d + 0.006, high[1]), (a, -b + 0.006, high[0])], *skin)
        p.quad([(c, -d + 0.003, low[1]), (a, -b + 0.003, low[0]), (a, -b + 0.009, high[0]), (c, -d + 0.009, high[1])], *skin)
    if p.level == 0:
        p.rod((0, 0.010, 0.006), (0, -0.026, 0.014), 0.005, tone("grey"))
        p.box(-0.005, -0.032, 0.005, -0.024, 0.010, 0.020, tone("dark"), tone("dark"))
    p.stand()


def hangars(p):
    """An arched hangar with its doors open and a plane in it, and a gabled one that is shut."""
    L = p.level
    x0, x1, y0, y1, eave, rise = -0.925, -0.685, 0.175, 0.480, 0.078, 0.074
    n = (8, 4, 2)[L]
    p.box(x0, y0, x1, y1, G - 0.05, eave, ("hangar", 0.35, 0, (0.2, 1)), skip="f", f=None)
    out = 0.008 if L == 0 else 0
    line = vault(p, x0 - out, x1 + out, y0 - out, y1 + out, eave, rise, n, ("hangar", 0.35, 0.1, (0, 1)), rim=0.007 if L == 0 else 0, edge="grey")
    inner = arch(x0, x1, eave, rise, n)
    gable(p, inner, y1, -1, ("hangar", 0.25, 0.4, (0, 0.9)), x0, x1, eave, eave + rise)
    if L == 2:
        p.quad([(x0, y0, G), (x1, y0, G), (x1, y0, eave), (x0, y0, eave)], *cell("doors", 0, 4))
        gable(p, inner, y0, 1, ("hangar", 0.25, 0.4, (0, 0.9)), x0, x1, eave, eave + rise)
    else:
        head, side, tin = 0.097, 0.014, ("hangar", 0.25, 0.4, (0, 0.9))  # opening
        k = next(i for i, q in enumerate(inner) if q[1] > head)
        (xa, za), (xb, zb) = inner[k - 1], inner[k]
        cut = x1 - xa - (xb - xa) * (head - za) / (zb - za)
        gable(p, [(x1 - cut, head)] + [q for q in inner if q[1] > head] + [(x0 + cut, head)], y0, 1, tin, x0, x1, eave, eave + rise)
        for way in (1, -1):  # posts beside the opening, up to the arch
            e = x1 if way > 0 else x0
            post = [(e - way * side, G), (e, G), (e, eave), (e - way * cut, head), (e - way * side, head)][::way]
            p.face([(x, y0, z) for x, z in post], [p.uv(tin, abs(x - e) * 4, 1 - z / 0.1) for x, z in post])
        d, skin = 0.004, cell("doors", 2, 4)
        gable(p, [(x1 - d, G), (x1 - d, eave - d)] + [(x, z - d) for x, z in inner[1:-1]] + [(x0 + d, eave - d), (x0 + d, G)], y1 - d, 1, skin, x0, x1, G, eave + rise)
        p.quad([(x0 + d, y0 + d, G), (x0 + d, y1 - d, G), (x0 + d, y1 - d, eave), (x0 + d, y0 + d, eave)], *skin)
        p.quad([(x1 - d, y1 - d, G), (x1 - d, y0 + d, G), (x1 - d, y0 + d, eave), (x1 - d, y1 - d, eave)], *skin)
    if L == 0:  # leaves pushed to both sides, their rail
        for k in range(2):
            for way in (1, -1):
                edge = (x1 if way > 0 else x0)
                a, b = sorted((edge + way * 0.004, edge - way * 0.030))
                y = y0 - 0.006 - 0.005 * k
                a, b = (a - way * 0.012 * k, b - way * 0.012 * k)
                p.box(a, y - 0.004, b, y, G - 0.002, 0.092, cell("doors", 0, 24), tone("grey"), "b")
        p.box(x0 + 0.01, y0 - 0.018, x1 - 0.01, y0, 0.092, 0.097, tone("yellow"), tone("grey"), "b", under=tone("dark"))
        for y in (0.24, 0.33, 0.42):
            p.lathe((x0 + x1) / 2, y, [(0.009, eave + rise - 0.004), (0.009, eave + rise + 0.012), (0.014, eave + rise + 0.012), (0, eave + rise + 0.022)], 6, tone("metal"))
    # The gabled one.
    x0, x1, y0, y1, eave, ridge = -0.645, -0.435, 0.195, 0.470, 0.092, 0.140
    m = (x0 + x1) / 2
    p.box(x0, y0, x1, y1, G - 0.05, eave, ("hangar", 0.35, 0.3, (0.2, 1)), f=("hangar", 0.2, 0, (0.2, 1)) if L < 2 else cell("doors", 0, 4))
    for y, way in ((y0, 1), (y1, -1)):
        gable(p, [(x1, eave), (m, ridge), (x0, eave)], y, way, ("hangar", 0.2, 0, (0, 0.9)), x0, x1, eave, ridge)
    e, d = 0.010 if L == 0 else 0, 0.009 if L == 0 else 0
    low = eave - e * (ridge - eave) / (m - x0)
    for a, b, c in ((x0 - e, y1 + d, y0 - d), (x1 + e, y0 - d, y1 + d)):
        p.quad([(a, b, low), (a, c, low), (m, c, ridge + 0.001), (m, b, ridge + 0.001)], "hangar", 0.30, 0.5)
    if L < 2:
        p.quad([(x0 + 0.012, y0 - 0.004, G), (x1 - 0.012, y0 - 0.004, G), (x1 - 0.012, y0 - 0.004, 0.084), (x0 + 0.012, y0 - 0.004, 0.084)], *cell("doors", 0, 4))
    if L == 0:
        for a, b in ((x0 - e, m), (m, x1 + e)):  # bargeboards
            za, zb = (low, ridge) if b == m else (ridge, low)
            p.quad([(a, y0 - d, za - 0.007), (b, y0 - d, zb - 0.007), (b, y0 - d, zb + 0.001), (a, y0 - d, za + 0.001)], *tone("grey"))
        p.box(x0 + 0.008, y0 - 0.010, x1 - 0.008, y0, 0.084, 0.089, tone("yellow"), tone("grey"), "b")
        p.box(m - 0.010, y0 + 0.05, m + 0.010, y1 - 0.05, ridge - 0.006, ridge + 0.010, tone("grey"), tone("metal"))
        for way in (1, -1):  # panels of glass in the roof
            for v in (0.27, 0.39):
                f0, f1 = 0.30, 0.72
                face = [(m + way * (m - x0) * (1 - f), y, eave + (ridge - eave) * f + 0.003) for f, y in ((f0, v - 0.03), (f0, v + 0.03), (f1, v + 0.03), (f1, v - 0.03))]
                p.quad(face if way > 0 else [face[1], face[0], face[3], face[2]], "skylight", 0.10, 0.2)
        p.box(x1, 0.26, x1 + 0.040, 0.44, G - 0.05, 0.048, ("doors", 0.22, 0.77, (0, 1)), tone("grey"), "l")  # workshop


def services(p):
    """Fire station, fuel store, vehicles, cars, lamps, fence, windsock and trees."""
    L = p.level
    x0, y0, x1, y1, top = 0.695, 0.175, 0.905, 0.265, 0.066
    p.box(x0, y0, x1, y1, G - 0.05, top, "concrete", f=cell("doors", 1, 4), b=cell("doors", 3, 4))
    flat_roof(p, x0, y0, x1, y1, top, 0.007)
    p.box(x1 - 0.045, y1 - 0.040, x1 - 0.010, y1 - 0.005, top, 0.125 if L == 0 else 0.115, tone("sand"), tone("red"))
    for x, y, r, h in ((0.775, 0.385, 0.030, 0.056), (0.850, 0.385, 0.030, 0.056), (0.8125, 0.448, 0.026, 0.048)):  # fuel
        n = (9, 6, 4)[L]
        p.lathe(x, y, [(r, G - 0.05 if L else G - 0.002), (r, h), (0, h + 0.010)], n, tone("white"))
        if L == 0:
            p.lathe(x, y, [(r + 0.0008, h * 0.62), (r + 0.0008, h * 0.74)], n, tone("red"))
    if L == 0:
        for a in ((0.735, 0.335, 0.890, 0.340), (0.735, 0.478, 0.890, 0.483), (0.735, 0.340, 0.740, 0.478), (0.885, 0.340, 0.890, 0.478)):
            p.box(*a, G - 0.002, G + 0.011, tone("sand"), tone("sand"))
        p.rod((0.775, 0.385, 0.069), (0.850, 0.385, 0.069), 0.005, tone("yellow"))
    paint = ("white", "red", "blue", "silver", "green", "maroon", "sand", "grey")
    bays = [1, 2, 4, 6, 9, 11, 12, 15, 17, 18, 21, 29]
    if L < 2:
        x, y, c, d = CAR_PARK
        for k, i in enumerate(bays):
            car(p, x + 0.03 * (i + 0.5), y + 0.047 if k % 2 else d - 0.047, 0 if k % 3 else 180, paint[(k * 3 + k // 3) % 8])
        for (x, nose), kind in zip(STANDS, range(4)):
            if kind in (1, 2):
                van(p, x + 0.048, nose - 0.075, 90, 8, 0.046, 0.017, 0.030)
        van(p, -0.05, 0.518, 90, 0, 0.066, 0.019, 0.026)
        van(p, 0.06, 0.518, 90, 0, 0.066, 0.019, 0.026)
        for x, turn in ((0.735, 0), (0.785, -8)):
            van(p, x, 0.140, turn, 5, 0.052, 0.018, 0.024, top=("vehicles", 0.97 / 16, 7.015 / 16, (0, 1)))
    for i, (x, y, size) in enumerate(((-0.87, 0.61, 0.060), (-0.80, 0.69, 0.072), (-0.87, 0.79, 0.066), (-0.70, 0.62, 0.062), (-0.68, 0.77, 0.074), (-0.57, 0.68, 0.066), (-0.51, 0.81, 0.058),
                                      (0.73, 0.62, 0.060), (0.80, 0.73, 0.074), (0.87, 0.63, 0.062), (0.72, 0.81, 0.064), (0.88, 0.81, 0.058)) if L < 2 else ()):
        tree(p, x, y, size, i)
    if L:
        return
    tanker(p, 0.30, -0.065, 180)
    tanker(p, -0.115, 0.075, 90)
    baggage(p, 0.165, 0.035, 100)
    baggage(p, 0.560, 0.010, -20)
    for (x, nose), y in ((STANDS[0], nose_door(0)), (STANDS[3], nose_door(3))):
        stairs(p, x - 0.0345, y, 90)
    van(p, 0.655, 0.040, 175, 0, 0.066, 0.019, 0.026)
    van(p, -0.345, -0.035, 10, 0, 0.066, 0.019, 0.026)
    for x, nose in (STANDS[1], STANDS[2]):  # tow tractors at the nose
        van(p, x, nose + 0.018, 0, 3, 0.022, 0.015, 0.012, top=tone("yellow"))
    for x in (-0.415, -0.085, 0.590):
        mast(p, x, 0.150, 0.150, ((0, -1),))
    for x in (-0.19, 0.31):
        mast(p, x, 0.71, 0.085, ((0, 1), (0, -1)))
    fence(p, ((-0.432, 0.492), (-0.925, 0.492)))
    fence(p, ((0.925, 0.492), (0.485, 0.492)))
    fence(p, ((-0.925, 0.855), (-0.925, 0.565)))
    fence(p, ((0.925, 0.565), (0.925, 0.855)))
    for side in (-1, 1):  # approach lights and lamps along the runway
        for x in (0.845, 0.875, 0.905):
            p.box(side * x - 0.0025, -0.800, side * x + 0.0025, -0.710, G - 0.002, G + 0.008, tone("orange"), tone("lamp"))
    # Windsock.
    x, y = 0.52, -0.575
    p.rod((x, y, G - 0.002), (x, y, 0.085), 0.006, tone("white"))
    for k, (a, r0, r1) in enumerate(((0.0, 0.0090, 0.0075), (0.016, 0.0075, 0.0058), (0.032, 0.0058, 0.0040))):
        ring = lambda d, r: [(x + 0.35 * d + r * math.cos(t), y + d, 0.080 - d * 0.35 + r * math.sin(t)) for t in (0.8 + math.pi / 2 * i for i in range(4))]
        p.loft([ring(a, r0), ring(a + 0.016, r1)], lambda i, t: p.uv(tone("white" if k == 1 else "orange"), 0.5, 0.5), (tone("dark") if k == 0 else None, tone("dark") if k == 2 else None))


def nose_door(k):
    """Where the front door of the plane at a stand is."""
    return STANDS[k][1] - 0.13 * (0.240, 0, 0, 0.250)[k]


def airport(sheet, level):
    p = Part(sheet, level)
    ground(p)
    terminal(p)
    tower(p)
    radar(p, 0.655, 0.440)
    hangars(p)
    services(p)
    for (x, nose), kind, livery in zip(STANDS, ("prop4", "quad", "twin", "twin"), (3, 0, 1, 2)):
        airliner(p, kind, livery, x, nose - PLANES[kind][0] / 2, 180)
    airliner(p, "quad", 2, -0.585, -0.759, 90)
    airliner(p, "prop2", 1, -0.585, -0.335, 90)
    if level < 2:
        airliner(p, "prop2", 0, -0.805, 0.217, 0)
        for k, (x, y) in enumerate(LIGHT):
            light_plane(p, x, y, (4, -6, 0, 176)[k], ("white", "red", "blue", "yellow")[k])
    return [p.finish("airport%d" % level)]


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/cwp_airport"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    kit.publish(out, "cwp_airport_01", TEXTURE, [airport(sheet, i) for i in range(3)], yard=None, world_half=1.4, source="airport.py")


if __name__ == "__main__":
    main()
