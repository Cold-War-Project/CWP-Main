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
    sheet = kit.Sheet(512, seed=46)
    rng = sheet.rng

    def stains(s, count, low, high, wide=0.05):
        for _ in range(count):
            a, b = rng.random(), rng.random()
            s.shade(a, b, min(a + rng.uniform(0.01, wide), 1), min(b + rng.uniform(0.08, 0.4), 1), rng.uniform(low, high))

    s = sheet.strip("deck", 48, (120, 116, 107), rough=205, grain=0.05)
    for k in range(16):
        s.shade(k / 16, 0, (k + 1) / 16, 1, rng.uniform(0.90, 1.08))
        s.rect(k / 16, 0, k / 16 + 0.003, 1, (82, 79, 73), height=-1)
    s.rect(0, 0.49, 1, 0.51, (86, 83, 77), height=-1)
    stains(s, 26, 0.78, 0.95)

    s = sheet.strip("quay", 28, (112, 107, 98), rough=200, grain=0.05)
    s.rect(0, 0, 1, 0.16, (146, 137, 112), height=1)  # worn coping
    s.shade(0, 0.16, 1, 0.30, 0.72)
    for k in range(24):
        s.rect(k / 24 + 0.012, 0.22, k / 24 + 0.026, 0.95, (46, 44, 42), height=2)  # rubber fenders
    s.shade(0, 0.72, 1, 1, 0.72)

    s = sheet.strip("rail", 23, (104, 97, 88), rough=205, grain=0.06)
    for k in range(48):
        s.rect(k / 48, 0.08, k / 48 + 0.009, 0.92, (72, 62, 52))
    for t in (0.22, 0.70):
        s.rect(0, t, 1, t + 0.09, (142, 134, 126), 90, 130, 120, height=1)

    s = sheet.strip("shed", 44, (104, 116, 108), rough=165)
    for k in range(64):
        s.shade(k / 64, 0, k / 64 + 0.007, 1, 0.86)
    for k in range(4):
        x = k / 4
        s.window(x + 0.02, 0.10, x + 0.23, 0.30, frame=(132, 136, 128), panes=6, lit=0.8)
        s.rect(x + 0.045, 0.40, x + 0.125, 1, (128, 98, 54), 150, height=-1)
        for i in range(4):
            s.shade(x + 0.045, 0.42 + i * 0.14, x + 0.125, 0.45 + i * 0.14, 0.75)
        s.rect(x + 0.16, 0.62, x + 0.185, 1, (62, 60, 56), height=-1)
        s.rect(x + 0.05, 0.33, x + 0.12, 0.375, (230, 214, 170), light=200)  # lamp over the door
    s.shade(0, 0.86, 1, 1, 0.82)

    for name, colour in (("roof", (122, 88, 72)), ("roof_grey", (112, 118, 118))):
        s = sheet.strip(name, 28, colour, rough=190, grain=0.05)
        for k in range(64):
            s.shade(k / 64, 0, k / 64 + 0.006, 1, 0.82)
        for k in range(8):
            s.rect(k / 8 + 0.045, 0.30, k / 8 + 0.075, 0.70, (156, 162, 160), 70, 130, light=70)  # rooflights
        stains(s, 14, 0.72, 0.92)

    s = sheet.strip("render", 36, (146, 142, 128), rough=185)
    for k in range(18):
        x = k / 18
        s.rect(x, 0, x + 0.004, 1, (112, 108, 98), height=-1)
        if k % 3 == 1:
            s.rect(x + 0.010, 0.46, x + 0.046, 1, (70, 86, 92), 140, height=-2)
            s.rect(x + 0.014, 0.36, x + 0.042, 0.42, (235, 220, 180), light=200)
        elif k % 3 == 2:
            s.window(x + 0.010, 0.20, x + 0.048, 0.46, panes=2, lit=0.7)
    s.rect(0, 0.0, 1, 0.09, (112, 104, 92), height=1)
    s.shade(0, 0.86, 1, 1, 0.78)
    stains(s, 10, 0.85, 0.95)

    for name, colour in zip(BOXES, ((132, 76, 62), (80, 98, 116), (84, 106, 88), (148, 120, 72), (134, 134, 128))):
        s = sheet.strip(name, 15, colour, rough=160)
        for k in range(64):
            s.shade(k / 64, 0, k / 64 + 0.007, 1, 0.80)
        s.shade(0, 0, 1, 0.12, 1.12)
        s.shade(0, 0.88, 1, 1, 0.70)

    for name, colour in (("ochre", (164, 124, 56)), ("green", (92, 118, 102)), ("steel", (122, 134, 142))):
        s = sheet.strip(name, 12, colour, rough=140, spec=115, metal=20)
        stains(s, 6, 0.8, 0.92)

    s = sheet.strip("lattice", 18, (44, 42, 38), rough=160)
    for k in range(32):  # diagonals drawn as steps
        for i in range(18):
            f = i / 18
            x = (k + (f if k % 2 else 1 - f)) / 32
            s.rect(x - 0.004, f, x + 0.004, f + 0.056, (150, 114, 54), height=1)
    s.rect(0, 0, 1, 0.16, (166, 126, 58), height=1)
    s.rect(0, 0.84, 1, 1, (150, 114, 54), height=1)

    for name, pixels, colour in (("hull", 18, (58, 64, 68)), ("hull_blue", 13, (66, 92, 112)), ("hull_red", 13, (128, 66, 52))):
        s = sheet.strip(name, pixels, colour, rough=160)
        s.rect(0, 0, 1, 0.13, (154, 150, 136))
        s.rect(0, 0.60 if pixels < 18 else 0.66, 1, 1, (84, 50, 44))
        stains(s, 10, 0.8, 1.2, 0.02)

    s = sheet.strip("house", 22, (166, 162, 148), rough=160)
    for k in range(16):
        s.window(k / 16 + 0.012, 0.22, k / 16 + 0.052, 0.55, frame=(128, 124, 112), panes=1, lit=0.6)
    s.shade(0, 0.85, 1, 1, 0.8)

    s = sheet.strip("plates", 34, (128, 126, 118), rough=165, metal=20, grain=0.05)
    for i in range(4):  # shell of a hull on the slip: mill scale, patches of red lead, red bottom
        for k in range(16):
            x = (k + (i % 2) / 2) / 16
            if i == 3 or rng.random() < 0.28:
                s.rect(x, i / 4, min(x + 1 / 16, 1), (i + 1) / 4, (128, 74, 56))
            s.shade(x, i / 4, min(x + 1 / 16, 1), (i + 1) / 4, rng.uniform(0.82, 1.14))
            s.rect(x, i / 4, x + 0.003, (i + 1) / 4, (78, 68, 62), height=-1)
        s.rect(0, i / 4, 1, i / 4 + 0.03, (80, 70, 64), height=-1)

    s = sheet.strip("timber", 14, (118, 96, 70), rough=205, grain=0.06)
    for k in range(48):
        s.shade(k / 48, 0, k / 48 + 0.005, 1, 0.72)

    s = sheet.strip("crate", 18, (142, 114, 78), rough=200, grain=0.05)
    for k in range(16):
        s.shade(k / 16, 0, (k + 1) / 16, 1, rng.uniform(0.8, 1.1))
        s.rect(k / 16, 0, k / 16 + 0.006, 1, (84, 66, 46), height=-1)
    for t in (0, 0.45, 0.9):
        s.rect(0, t, 1, t + 0.1, (112, 88, 60), height=1)

    sheet.strip("lamp", 8, (232, 218, 176), 90, 120).light[:] = 230
    sheet.strip("dark", 8, (50, 48, 46), 190)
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

def docks(sheet, level):
    p, q = Part(sheet), Part(sheet)
    long, x0, x1 = 2.30, -0.45, 0.27
    pier(p, level, x0, -long, x1, 0)
    z = QUAY + 0.002
    if level < 2:
        p.flat(0.115, -long + 0.05, 0.205, 0, z, "rail")
        p.flat(-0.45 + 0.012, -long + 0.05, -0.45 + 0.062, 0, z, "rail")
    for k, (a, b) in enumerate(((-1.03, -0.20), (-2.05, -1.22))):  # transit sheds
        p.gable(-0.375, a, -0.045, b, QUAY, QUAY + 0.135, QUAY + 0.195, "shed", "roof")
        if level < 2:
            p.box(-0.235, a + 0.06, -0.185, b - 0.06, QUAY + 0.17, QUAY + 0.222, "house", "roof")  # ridge monitor
        if level == 0:
            p.box(-0.045, a + 0.03, -0.012, b - 0.03, QUAY, QUAY + 0.022, "quay", "deck")  # loading bank
            for i in range(3):
                p.cylinder(-0.29, a + 0.17 + i * 0.25, QUAY + 0.15, QUAY + 0.205, 0.013, 0.013, 5, "steel", 1, cap="dark")
    cranes = ((-0.42, 68, "ochre", 50), (-1.12, 100, "green", 57), (-1.80, 128, "ochre", 46))
    for y, turn, colour, rise in cranes:
        portal_crane(p, level, 0.16, y, turn, colour, rise)
    p.box(-0.37, -0.15, -0.16, -0.03, QUAY, QUAY + 0.15, "house", "steel")  # harbour office
    if level < 2:
        for y, strip in ((-0.72, "box_red"), (-0.88, "box_red"), (-1.42, "box_grey"), (-1.58, "box_red"), (-2.02, "box_green")):
            goods_wagon(p, 0.16, y, strip)
        for y in (-0.10, -1.125, -2.16):
            lamp_mast(p, level, -0.02, y)
    piles = ((-0.10, -2.19, 0.10, 0.07), (-0.24, -2.20, 0.11, 0.10), (-0.33, -2.16, 0.07, 0.05), (-0.22, -1.125, 0.10, 0.06), (-0.32, -1.12, 0.07, 0.09))
    for i, (x, y, size, high) in enumerate(piles[:5 if level < 2 else 1]):
        p.box(x - size / 2, y - size / 2.4, x + size / 2, y + size / 2.4, QUAY, QUAY + high, "crate", offset=i * 0.19)
    if level == 0:
        for i in range(7):
            p.box(0.012 + (i % 2) * 0.022, -0.55 - i * 0.21, 0.044 + (i % 2) * 0.022, -0.50 - i * 0.21, QUAY, QUAY + 0.03 + 0.012 * (i % 3), "crate", offset=i * 0.13)
        lorry(p, level, -0.02, -1.20, 12, "box_ochre")
        lorry(p, level, -0.10, -0.12, 85, "box_green")
    freighter(q, level, 0.385, -1.50)
    return p, q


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
        p.bar((-wide / 2 - 0.012, k, top), (wide / 2 + 0.012, k, top), 0.022 if level < 2 else 0.05, colour, 0.028, caps=level < 2)
    if level == 0:
        p.box(-0.04, -0.05, 0.02, 0.05, top + 0.014, top + 0.045, "house", "steel")
    p.at()


def container(sheet, level):
    p, q = Part(sheet), Part(sheet)
    long, x0, x1 = 2.40, -0.50, 0.27
    pier(p, level, x0, -long, x1, 0)
    z = QUAY + 0.002
    if level < 2:
        p.flat(0.225, -long + 0.03, 0.262, 0, z, "rail")
        p.flat(0.005, -long + 0.03, 0.042, 0, z, "rail")
    ship_crane(p, level, 0.125, -1.03, "ochre")
    ship_crane(p, level, 0.125, -1.74, "ochre")
    # Two yards of stacks, boxes 0.21 x 0.056 x 0.056, one height per slot
    rng = np.random.default_rng(1970)
    w, h, step, depth = 0.056, 0.056, 0.062, 0.21
    xs = [-0.455 + step * i for i in range(7)]
    rows = [-0.40 - 0.235 * i for i in range(8)]
    for r, y in enumerate(rows):
        tiers = np.clip(rng.integers(1, 5, 7) - (r in (0, 7)), 0, 4)
        tiers[3] = 0  # lane between the yards
        kinds = rng.integers(0, 5, (7, 4))
        if level == 0:
            for i, x in enumerate(xs):
                t = 0
                while t < tiers[i]:
                    run = 2 if t + 2 <= tiers[i] and kinds[i][t] == 1 else 1
                    for e in range(run):
                        zz = QUAY + (t + e) * h
                        last = t + e == tiers[i] - 1
                        if last:
                            p.box(x, y - depth / 2, x + w, y + depth / 2, zz, zz + h, BOXES[kinds[i][t]], offset=0.1 * i)
                        else:  # no lid under another box
                            for a, b in (((x, y - depth / 2), (x + w, y - depth / 2)), ((x + w, y - depth / 2), (x + w, y + depth / 2)),
                                         ((x + w, y + depth / 2), (x, y + depth / 2)), ((x, y + depth / 2), (x, y - depth / 2))):
                                p.wall_of(a, b, zz, zz + h, BOXES[kinds[i][t]], 0.1 * i)
                    t += run
        elif level == 1:
            for i, j in ((0, 1), (2, 2), (4, 4), (5, 6)):
                if max(tiers[i], tiers[j]):
                    p.box(xs[i], y - depth / 2, xs[j] + w, y + depth / 2, QUAY, QUAY + max(tiers[i], tiers[j]) * h, BOXES[kinds[i][0]])
        else:
            for part in (range(0, 3), range(4, 7)):
                high = np.mean([tiers[i] for i in part])
                if r in (0, 3, 6) and high:
                    other = min(r + 2, 7)
                    p.box(xs[part[0]], rows[other] - depth / 2, xs[part[-1]] + w, y + depth / 2, QUAY, QUAY + max(high, 1.5) * h,
                          BOXES[(r // 3 + part[0]) % 5], BOXES[(r // 3 + part[0] + 2) % 5])
    if level < 2:
        yard_crane(p, level, -0.364, -0.99, 0.215, "steel")
        yard_crane(p, level, -0.116, -1.69, 0.215, "steel")
    p.box(-0.47, -0.22, -0.20, -0.05, QUAY, QUAY + 0.13, "render", "steel")  # gate office
    if level < 2:
        p.box(-0.14, -0.20, 0.02, -0.15, QUAY + 0.075, QUAY + 0.09, "steel")  # canopy over the gate
        for x in (-0.13, 0.01):
            p.bar((x, -0.175, QUAY), (x, -0.175, QUAY + 0.075), 0.01, "steel")
    for x, y in ((-0.485, -0.27), (0.02, -2.34), (-0.485, -2.34), (0.10, -0.08))[:4 if level == 0 else 2]:
        lamp_mast(p, level, x, y, 0.50, 0.035)
    lorry(p, level, 0.12, -1.26, 5, "box_blue")
    lorry(p, level, -0.06, -0.26, 2, "box_red")
    lorry(p, level, 0.13, -0.40, 176, "box_green")

    # Cellular ship alongside
    q.at(0.405, -1.28)
    q.hull(1.50, 0.215, -0.10, 0.105, "hull", "steel", SHIP if level < 2 else SHIP_FAR, 0.04)
    q.box(-0.085, 0.44, 0.085, 0.56, 0.10, 0.29, "house", "steel")
    if level < 2:
        q.box(-0.102, 0.432, 0.102, 0.485, 0.275, 0.318, "house", "steel")
        q.box(-0.025, 0.575, 0.025, 0.625, 0.10, 0.30, "ochre", "dark")
        q.bar((0, 0.50, 0.29), (0, 0.50, 0.38), 0.010, "steel")
    bays = 5
    for b in range(bays):
        y = 0.31 - b * 0.18
        if level == 0:
            for i in range(3):
                high = 1 + int(rng.integers(0, 3)) - (b == 2)
                if high > 0:
                    q.box(-0.093 + i * 0.063, y - 0.082, -0.033 + i * 0.063, y + 0.082, 0.10, 0.10 + high * 0.05, BOXES[int(rng.integers(0, 5))], offset=0.2 * i)
        elif level == 1:
            q.box(-0.093, y - 0.082, 0.093, y + 0.082, 0.10, 0.10 + 0.05 * (1 + b % 2), BOXES[(b * 2) % 5])
        elif b in (0, 3):
            q.box(-0.093, y - 0.25, 0.093, y + 0.08, 0.10, 0.18, BOXES[(b * 2) % 5])
    return p, q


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
    p.bar((0, 0.20, z), (0, -0.46, z), 0.046, "lattice" if level < 2 else "ochre", 0.050, caps=level < 2)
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


def shipyard(sheet, level):
    p, q = Part(sheet), Part(sheet)
    long, x, slip, head = 2.05, 0.50, 0.185, -0.50
    # Two arms and the ground behind them, with the slip running down into the sea
    for a, b, c, d, gap in ((-x, -long, -slip, head, "b"), (slip, -long, x, head, "b"), (-x, head, x, 0, "f")):
        if level < 2:
            p.box(a, b, c, d, -0.03, QUAY, "quay", "deck", open_sides=gap)
            for key, m, n in (("f", (a, b), (c, b)), ("r", (c, b), (c, d)), ("b", (c, d), (a, d)), ("l", (a, d), (a, b))):
                if key != gap:
                    p.wall_of(m, n, DEEP, -0.03, "deck")
        else:
            p.box(a, b, c, d, DEEP, QUAY, "quay", "deck", open_sides=gap)
    low = -0.16
    p.panel([(slip, -long, low), (slip, head, QUAY), (-slip, head, QUAY), (-slip, -long, low)], "deck")
    p.wall_of((-slip, -long), (slip, -long), DEEP, low, "deck")

    def ground(y):
        return QUAY + (low - QUAY) * (y - head) / (-long - head)

    # The ship on the slip, stern first to the sea: plated aft, open frames towards the bow
    y0, y1 = -1.80, -0.60  # sea end, land end
    wide = 0.125
    form = [(-1.80, 0.55), (-1.70, 0.90), (-1.50, 1.0), (-1.02, 1.0), (-0.80, 0.72), (-0.62, 0.10)]
    if level == 2:
        form = [form[0], form[2], form[3], form[5]]
    top = lambda y: ground(y) + 0.285 + 0.02 * max(0, (y + 1.0) / 0.4)
    keel = lambda y: ground(y) + 0.025
    for (ya, wa), (yb, wb) in zip(form, form[1:]):
        wa, wb = wa * wide, wb * wide
        done = 1.0 if yb <= -1.0 else 0.62
        ha, hb = keel(ya) + (top(ya) - keel(ya)) * done, keel(yb) + (top(yb) - keel(yb)) * done
        ring_r = [(wa * 0.75, ya, keel(ya)), (wb * 0.75, yb, keel(yb)), (wb, yb, hb), (wa, ya, ha)]
        ring_l = [(-wb * 0.75, yb, keel(yb)), (-wa * 0.75, ya, keel(ya)), (-wa, ya, ha), (-wb, yb, hb)]
        p.panel(ring_r, "plates", offset=ya)
        p.panel(ring_l, "plates", offset=-ya)
        p.panel([(wa, ya, ha - 0.006), (wb, yb, hb - 0.006), (-wb, yb, hb - 0.006), (-wa, ya, ha - 0.006)], "steel" if done == 1 else "dark")
    a, w = form[0]
    w *= wide
    p.panel([(-w * 0.75, a, keel(a)), (w * 0.75, a, keel(a)), (w, a, top(a)), (-w, a, top(a))], "plates")
    # the step where the finished deck ends
    y = -1.02
    done = keel(y) + (top(y) - keel(y)) * 0.62
    p.panel([(wide, y, done - 0.01), (-wide, y, done - 0.01), (-wide, y, top(y)), (wide, y, top(y))], "dark")
    p.box(-0.085, -1.66, 0.085, -1.40, top(-1.53) - 0.03, top(-1.53) + 0.075, "plates", "steel")  # deckhouse
    if level < 2:
        for y in (-1.30, -1.13):  # open hatches
            p.box(-0.06, y - 0.05, 0.06, y + 0.05, top(y) - 0.02, top(y) + 0.012, "box_red", "dark")
    if level < 2:
        ribs = 7 if level == 0 else 4
        for k in range(ribs):
            y = -0.96 + 0.30 * k / (ribs - 1)
            f = np.interp(y, [f[0] for f in form], [f[1] for f in form]) * wide
            lowest = keel(y) + (top(y) - keel(y)) * 0.5
            for side in (-1, 1):
                p.bar((side * f * 0.97, y, lowest), (side * f, y, top(y) + 0.01), 0.011, "box_red")
            if k % 2 == 0:
                p.bar((-f, y, top(y)), (f, y, top(y)), 0.010, "box_red")
        # staging along both sides
        count = 6 if level == 0 else 4
        for side in (-1, 1):
            for k in range(count):
                y = -1.72 + 0.98 * k / (count - 1)
                p.bar((side * 0.158, y, ground(y)), (side * 0.158, y, top(y) + 0.02), 0.010, "timber")
            for lift in (0.10, 0.20) if level == 0 else (0.16,):
                ya, yb = -1.75, -0.72
                p.bar((side * 0.152, ya, ground(ya) + lift), (side * 0.152, yb, ground(yb) + lift), 0.034, "timber", 0.007)
    if level == 0:
        for k in range(8):  # keel blocks
            y = -1.74 + k * 0.15
            p.box(-0.10, y - 0.012, 0.10, y + 0.012, ground(y) - 0.01, ground(y) + 0.03, "timber")
    # Plating shed at the head of the slip, workshop on one arm
    p.gable(-0.46, -0.43, -0.02, -0.03, QUAY, QUAY + 0.20, QUAY + 0.27, "shed", "roof_grey")
    p.gable(0.02, -0.43, 0.46, -0.03, QUAY, QUAY + 0.20, QUAY + 0.27, "shed", "roof_grey")
    p.gable(0.29, -1.36, 0.47, -0.60, QUAY, QUAY + 0.12, QUAY + 0.165, "render", "roof")
    if level < 2:
        for x0 in (-0.265, 0.215):
            p.box(x0, -0.40, x0 + 0.05, -0.06, QUAY + 0.245, QUAY + 0.297, "house", "roof_grey")
        for x0 in (-0.30, 0.18):  # tall doors facing the slip
            p.wall_of((x0, -0.433), (x0 + 0.12, -0.433), QUAY, QUAY + 0.155, "box_ochre")
    hammerhead(p, level, -0.335, -1.12, 70)
    hammerhead(p, level, 0.335, -1.72, -52, 0.52)
    if level < 2:
        p.flat(-0.262, -long + 0.04, -0.212, -0.52, QUAY + 0.002, "rail")
        stacks = ((-0.41, -0.66, 0.10, 0.17, 0.022, "plates"), (-0.41, -0.86, 0.10, 0.15, 0.035, "box_grey"), (-0.40, -1.42, 0.12, 0.20, 0.028, "plates"),
                  (-0.41, -1.68, 0.09, 0.15, 0.020, "box_grey"), (0.42, -1.48, 0.09, 0.15, 0.03, "timber"), (0.255, -0.85, 0.05, 0.16, 0.02, "plates"))
        for x0, y, a, b, c, strip in stacks:
            p.box(x0 - a / 2, y - b / 2, x0 + a / 2, y + b / 2, QUAY, QUAY + c, strip)
        p.box(-0.45, -1.98, -0.30, -1.84, QUAY, QUAY + 0.09, "render", "steel")
        p.box(-0.47, -1.30, -0.39, -1.00, QUAY, QUAY + 0.04, "plates")  # hull section waiting
    if level == 0:
        lorry(p, level, 0.25, -1.30, 4, "box_green")
        goods_wagon(p, -0.237, -0.72, "box_grey")
        goods_wagon(p, -0.237, -1.52, "box_red")
        p.cylinder(0.40, -0.52, QUAY, QUAY + 0.34, 0.020, 0.014, 7, "roof", 1, cap="dark")
    elif level == 1:
        p.cylinder(0.40, -0.52, QUAY, QUAY + 0.34, 0.020, 0.014, 5, "roof", 1)
    for x0, y in ((-0.20, -0.47), (0.21, -1.42), (-0.205, -1.95)):
        lamp_mast(p, level, x0, y, 0.30, 0.035)
    return p, None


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


def fishing(sheet, level):
    p, q = Part(sheet), Part(sheet)
    x, bend, long = 0.50, -0.80, 2.05
    pier(p, level, -x, bend, x, 0)
    pier(p, level, -0.13, -long + 0.13, 0.13, bend)
    pier(p, level, -0.36, -long, 0.36, -long + 0.13)
    # Cold store with ice tower, open market hall, smokehouse
    p.box(-0.46, -0.44, 0.02, -0.06, QUAY, QUAY + 0.21, "render", "steel")
    p.box(-0.17, -0.34, -0.01, -0.12, QUAY + 0.21, QUAY + 0.34, "render", "steel")
    if level < 2:
        p.box(-0.47, -0.45, 0.03, -0.44, QUAY + 0.105, QUAY + 0.118, "steel")  # canopy over the bank
        p.box(-0.46, -0.50, 0.02, -0.44, QUAY, QUAY + 0.022, "quay", "deck")
        for k in (-0.40, -0.31):
            p.box(k, -0.30, k + 0.06, -0.20, QUAY + 0.21, QUAY + 0.245, "box_grey", "dark")
    p.gable(0.09, -0.70, 0.36, -0.10, QUAY, QUAY + 0.12, QUAY + 0.175, "shed", "roof")
    if level < 2:
        p.box(0.20, -0.62, 0.25, -0.18, QUAY + 0.155, QUAY + 0.200, "house", "roof")
        p.box(0.41, -0.24, 0.48, -0.12, QUAY, QUAY + 0.10, "roof", "steel")
        p.cylinder(0.445, -0.18, QUAY + 0.10, QUAY + 0.24, 0.016, 0.013, 6 if level == 0 else 4, "roof", 1, cap="dark")
    # Net racks on the quay and along the pier
    racks = ((-0.41, -0.63, 0.24, "box_blue"), (-0.30, -0.63, 0.24, "box_green"), (-0.19, -0.63, 0.24, "box_red"), (0.0, -1.22, 0.30, "box_green"), (0.0, -1.64, 0.26, "box_blue"))
    for i, rack in enumerate(racks):
        if level < 2:
            net_rack(p, level, *rack)
        elif i in (0, 1, 3, 4):
            a, y, size, strip = rack
            p.panel([(a + 0.03, y - size / 2, QUAY), (a + 0.03, y + size / 2, QUAY), (a, y + size / 2, QUAY + 0.11), (a, y - size / 2, QUAY + 0.11)], strip)
            p.panel([(a - 0.03, y + size / 2, QUAY), (a - 0.03, y - size / 2, QUAY), (a, y - size / 2, QUAY + 0.11), (a, y + size / 2, QUAY + 0.11)], strip)
    # Landing crane and stacks of fish boxes
    p.at(0.08, -0.92)
    p.bar((0, 0, QUAY), (0, 0, QUAY + 0.27), 0.022 if level < 2 else 0.03, "ochre")
    p.bar((0, 0, QUAY + 0.13), (0.17, 0.02, QUAY + 0.33), 0.016 if level < 2 else 0.024, "ochre")
    if level < 2:
        p.bar((0, 0, QUAY + 0.27), (0.17, 0.02, QUAY + 0.33), 0.006, "dark")
    p.at()
    if level < 2:
        for i, (a, y, c) in enumerate(((-0.07, -0.94, 0.05), (-0.075, -1.02, 0.035), (0.42, -0.42, 0.06), (0.43, -0.52, 0.04), (0.42, -0.62, 0.05), (-0.08, -1.90, 0.045), (0.22, -1.98, 0.05), (-0.24, -1.98, 0.035), (-0.02, -0.56, 0.045), (0.03, -0.64, 0.03))):
            p.box(a - 0.03, y - 0.027, a + 0.03, y + 0.027, QUAY, QUAY + c, "crate", offset=0.17 * i)
    lorry(p, level, -0.05, -0.75, 92, "box_grey")
    for a, y in ((0.105, -1.02), (-0.105, -1.44), (0.33, -1.94), (-0.33, -1.94), (-0.47, -0.76)):
        lamp_mast(p, level, a, y, 0.26, 0.022)
    boats = ((0.215, -1.17, 3, "hull_blue", 0.40), (0.22, -1.63, -2, "hull", 0.42), (-0.215, -1.10, 176, "hull_red", 0.38), (-0.22, -1.60, 2, "hull_blue", 0.44), (0.36, -1.20, -4, "hull_red", 0.38))
    for i, (a, y, turn, body, size) in enumerate(boats):
        if level < 2 or i < 4:
            trawler(q, level, a, y, turn, body, size)
    return p, q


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
    models = {"docks": docks, "container": container, "shipyard": shipyard, "fishing": fishing}
    for name, build in models.items():
        publish(out, "cwp_port_%s_01" % name, [build(sheet, level) for level in range(3)])


if __name__ == "__main__":
    main()
