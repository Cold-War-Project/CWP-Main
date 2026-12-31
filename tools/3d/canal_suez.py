"""The Suez canal as it looked from about 1950 on, finished and under construction.

    blender --background --factory-startup -t 2 --python-exit-code 1 --python tools/3d/canal_suez.py -- [OUT_DIR]

Vanilla's canal bed, water and collision shape fit the terrain, so they are taken over number for number from the
installed game; the buildings of 1870 to 1914 give way to our own, on the port sheet cwp_port_01 that docks.py paints.
The .asset files keep vanilla's names and so replace vanilla's by path; the meshes have names of their own.

Measured on vanilla (x east, y north, map units):
  - the water stands at 0.05, the quays at 0.19; the banks rise to 0.13 to 0.19 beside the water and sink to 0.03 outwards
  - its four quays hide notches in the bed, so QUAYS covers the same ground: entrance town (x 19.6 to 23.9, north), jetty
    opposite, ferry landing (x 3), southern entrance (x -10.2 to -6.6)
The quays do not follow the terrain, the banks do. So the bank roads, with all that stands on them, are a shape of
their own that snaps to the terrain like the bed.
Houses here are drawn larger than in the ports, as vanilla's are: the pieces of the port are scaled by SCALE.
"""
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np

import docks
import kit
import pdxblender
import pdxdata
from docks import *
from models.port_docks import bollard, crates, lane, lighthouse, lorry_1950, picture_box, roll, sacks, signal_mast, slab, strut, tug
from models.port_container import car, high_mast
from models.port_centre_europe import Site, control_tower, customs_office, oil_tank, pipes, plain_house
from models.port_centre_africa import port_authority, water_tower
from models.port_centre_arab import date

VANILLA = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Victoria 3\game\gfx\models\buildings\canals")
SCALE = 1.8
TOP, WATER = 0.205, 0.05  # a little above vanilla's 0.19, which is also the height of the highest bank
FOOT = QUAY - (TOP + 0.20) / SCALE  # vanilla's quays end at -0.2
SHEET = "cwp_port_01"
PLAIN = '''		shader = "standard"
		additional_shader_defines = { %s"EMISSIVE_NIGHT" }
		shader_file = "gfx/FX/pdxmesh.shader"'''
SHADING = {"buildings": PLAIN % "", "road": PLAIN % '"PDX_MESH_SNAP_VERTICES_TO_TERRAIN" ', "works": PLAIN % ""}

# x0, y0, x1, y1, walls that are drawn (f south, r east, b north, l west)
QUAYS = (
    (19.60, 3.34, 22.05, 4.20, "fbl"), (22.05, 3.34, 23.87, 5.22, "frbl"),
    (18.00, 2.00, 23.00, 2.35, "frbl"), (22.66, 0.60, 23.00, 2.00, "frl"),
    (23.00, 2.12, 23.40, 2.20, "frb"), (23.00, 1.84, 23.40, 1.92, "frb"),
    (2.46, 2.70, 3.60, 3.44, "frbl"), (2.80, 1.52, 3.26, 1.96, "frbl"),
    (-9.20, -1.10, -8.62, -0.38, "rbl"), (-9.20, -1.98, -6.66, -1.10, "frbl"), (-10.22, -1.90, -9.20, -1.58, "fbl"),
)


class Map(Site):
    """Site whose pieces, drawn at the ports' scale, are set down on the map at SCALE."""
    place = (0, 0, 0, 0)
    dry = False  # while the canal is being built nothing floats

    def spot(self, x, y, turn=0, z=TOP):
        """Quay height QUAY of the pieces comes to lie at z; for ships, use afloat()."""
        self.place = (x, y, z - QUAY * SCALE, math.radians(turn))
        return self.stand()

    def afloat(self, x, y, turn=0):
        self.place = None if self.dry else (x, y, WATER, math.radians(turn))
        return self.stand()

    def face(self, points, uvs):
        if self.place is None:
            return
        x, y, z, a = self.frame
        c, s = math.cos(a), math.sin(a)
        points = [(x + c * p[0] - s * p[1], y + s * p[0] + c * p[1], z + p[2]) for p in points]
        x, y, z, a = self.place
        c, s = math.cos(a) * SCALE, math.sin(a) * SCALE
        kit.Part.face(self, [(x + c * p[0] - s * p[1], y + s * p[0] + c * p[1], z + SCALE * p[2]) for p in points], uvs)


# The bed

class Bed:
    """Heights of vanilla's canal banks."""

    def __init__(self, shape):
        mesh = shape.child("mesh")
        spots = np.array(mesh.get("p")).reshape(-1, 3)[:, [0, 2, 1]]
        self.tris = spots[np.array(mesh.get("tri")).reshape(-1, 3)]

    def height(self, x, y):
        a, b, c = self.tris[:, 0], self.tris[:, 1], self.tris[:, 2]
        d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
        d = np.where(abs(d) < 1e-9, np.inf, d)
        u = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / d
        v = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / d
        inside = (u > -1e-6) & (v > -1e-6) & (u + v < 1 + 1e-6) & np.isfinite(d)
        z = (u * a[:, 2] + v * b[:, 2] + (1 - u - v) * c[:, 2])[inside]
        return float(z.max()) if len(z) else None

    def crest(self, x, side):
        """Where the bank is highest, south (-1) or north (1) of the water."""
        line = [(y, self.height(x, y)) for y in np.arange(-4.4, 5.2, 0.04)]
        line = [(y, h) for y, h in line if h is not None]
        middle = np.interp(x, (-7, -5, -3, 0, 2.2, 4, 8, 14, 20), (-2.35, -2.0, -0.6, 1.55, 2.2, 2.45, 2.5, 2.8, 2.9))
        return max(((h, y) for y, h in line if (y - middle) * side > 0), default=(0, middle))[1]


def road(p, bed, level, side, x0, x1, keep=()):
    """Paved road along the crest of a bank. Returns points on its middle: x, y, height, direction in degrees.
    keep: (x0, x1, y), where a quay stands in the way and the road stays behind y."""
    step = (0.5, 0.75, 1.5)[level]
    n = round((x1 - x0) / step)
    xs = np.linspace(x0, x1, n + 1)
    fine = np.arange(x0 - 1.2, x1 + 1.21, 0.2)
    crest = np.array([bed.crest(min(max(x, x0), x1), side) for x in fine])
    ys = np.array([np.mean(crest[abs(fine - x) < 1.1]) for x in xs])
    slope = np.gradient(ys, xs)
    wide = 0.31 * np.sqrt(1 + slope ** 2)  # measured across the road, not along y
    near = ys + side * 0.05
    for a, b, y in keep:
        near = np.where((xs > a) & (xs < b), side * np.maximum(near * side, y * side), near)
    far = near + side * wide
    middle, rim = [], []
    for x, a, b in zip(xs, near, far):
        pair = [(x, y, (bed.height(x, y) or 0.05) + (0.014, 0.022, 0.035)[level]) for y in (a, b)]
        rim.append(pair)
        middle.append((x, (a + b) / 2, (pair[0][2] + pair[1][2]) / 2))
    raised = [0.0] * (n + 1)
    for k in range(n):  # where the bank bulges between two corners, both are lifted clear of it
        twist = abs(rim[k][0][2] - rim[k][1][2] - rim[k + 1][0][2] + rim[k + 1][1][2]) / 4  # the two triangles may lie this much lower
        for t in (0.17, 0.33, 0.5, 0.67, 0.83):
            for u in (0, 0.25, 0.5, 0.75, 1):
                x, y, z = (sum(w * rim[k + i][j][axis] for i, j, w in ((0, 0, (1 - t) * (1 - u)), (0, 1, (1 - t) * u), (1, 0, t * (1 - u)), (1, 1, t * u))) for axis in range(3))
                gap = (bed.height(x, y) or 0) + 0.008 + twist - z
                raised[k], raised[k + 1] = max(raised[k], gap), max(raised[k + 1], gap)
    rim = [[(x, y, z + up) for x, y, z in pair] for pair, up in zip(rim, raised)]
    middle = [(x, y, z + up) for (x, y, z), up in zip(middle, raised)]
    p.place = (0, 0, 0, 0)
    for k in range(n):
        (a, b), (c, d) = rim[k], rim[k + 1]
        ring = [a, c, d, b] if side > 0 else [b, d, c, a]
        kit.Part.quad(p, [tuple(v / SCALE for v in q) for q in ring], "asphalt", step * 0.32, k * step * 0.32)
        for e, f in ((a, c), (d, b)) if side > 0 else ((c, a), (b, d)):  # the road's edges, down into the bank
            deep = [(q[0], q[1], q[2] - 0.13) for q in (e, f)]
            kit.Part.quad(p, [tuple(v / SCALE for v in q) for q in (*deep, f, e)], "asphalt", step * 0.32, k * step * 0.32)
    return [(*q, math.degrees(math.atan(s))) for q, s in zip(middle, slope)]


def bank_lamp(p, level, x, y, z, turn):
    if level == 2:
        return
    p.spot(x, y, turn, z)
    strut(p, (0, 0, QUAY - 0.02), (0, 0, QUAY + 0.17), 0.010 if level == 0 else 0.014, "steel")
    p.bar((0, 0.0, QUAY + 0.17), (0, 0.055, QUAY + 0.172), 0.012, "lamp", 0.010, caps=level == 0)


def bank_roads(p, bed, level):
    north = road(p, bed, level, 1, -6.7, 19.62, ((2.0, 4.2, 3.47),))
    south = road(p, bed, level, -1, -6.6, 18.05)
    for side, line in ((1, north), (-1, south)):
        x, step = -5.8 + 0.6 * (side < 0), 1.45
        while x < line[-1][0]:
            y, z, turn = (np.interp(x, [q[0] for q in line], [q[k] for q in line]) for k in (1, 2, 3))
            if not (side < 0 and 2.6 < x < 3.4):
                bank_lamp(p, level, x, y + side * 0.19, z - 0.012, turn + (180 if side > 0 else 0))
            x += step
    for k, (line, x, way, strip, load) in enumerate(((north, 0.4, 90, "box_green", "tilt"), (north, 6.3, -90, "box_blue", "crate"), (north, 7.0, -90, "box_grey", "tilt"),
                                      (north, 16.2, 90, "box_red", "sacks"), (south, 1.9, 90, "box_ochre", "tilt"), (south, 10.4, -90, "box_green", "crate"))):
        y, z, turn = (np.interp(x, [q[0] for q in line], [q[k] for q in line]) for k in (1, 2, 3))
        p.spot(x, y + 0.06 * (1 if way > 0 else -1), turn + way, z)
        lorry_1950(p, max(level, 1) if k % 2 else level, 0, 0, 0, strip, load)


# Quays

def quays(p, level):
    p.spot(0, 0)
    for k, (x0, y0, x1, y1, sides) in enumerate(QUAYS):
        a, b, c, d = (v / SCALE for v in (x0, y0, x1, y1))
        slab(p, a, b, c, d, -0.03, QUAY, "quay", "", sides=sides, offset=0.17 * k)
        slab(p, a, b, c, d, FOOT, -0.03, "dark", "", sides=sides)
        n = max(round(min(c - a, d - b) / 0.22), 1) if level < 2 else 1
        for i in range(n):  # lanes of slabs
            rows = ((0.03, 0.5), (0.5, 0.97))[i % 2] if n > 1 else (0.12, 0.88)
            if c - a > d - b:
                lane(p, a, b + (d - b) * i / n, c, b + (d - b) * (i + 1) / n, QUAY, "deck", rows, 0.31 * i + 0.13 * k)
            else:
                lane(p, a + (c - a) * i / n, b, a + (c - a) * (i + 1) / n, d, QUAY, "deck", rows, 0.31 * i + 0.13 * k)
    for x0, y0, x1, y1 in ((19.60, 3.68, 22.60, 3.92), (18.05, 2.03, 22.68, 2.17), (2.92, 2.70, 3.16, 3.44), (2.92, 1.52, 3.16, 1.96), (-8.8, -1.40, -6.66, -1.20)):
        lane(p, *(v / SCALE for v in (x0, y0, x1, y1)), QUAY + 0.003, "asphalt")
    if level == 0:
        for x0, x1, y in ((19.8, 23.8, 3.37), (18.2, 22.9, 2.32), (-8.9, -6.8, -1.95)):
            for x in np.arange(x0, x1, 0.55):
                bollard(p, level, x / SCALE, y / SCALE, size=0.011)


# Craft

def dredger(p, level, x, y, turn):
    """Bucket dredger: a pontoon with the bucket ladder let down over the bow, its tower amidships, boiler house aft."""
    p.afloat(x, y, turn)
    long, wide = 0.70, 0.17
    slab(p, -wide / 2, -long / 2, wide / 2, long / 2, -0.06, 0.012, "hull_red", "", (0.66, 1))
    slab(p, -wide / 2, -long / 2, wide / 2, long / 2, 0.012, 0.052, "dark", "plates")
    if level < 2:  # the well that the ladder goes down
        lane(p, -0.028, -long / 2 + 0.004, 0.028, 0.02, 0.054, "dark")
    slab(p, -0.062, 0.12, 0.062, 0.31, 0.052, 0.120, "house", "stained")
    if level < 2:
        slab(p, -0.040, 0.13, 0.040, 0.20, 0.120, 0.160, "house", "steel")
    roll(p, (0, 0.255, 0.12), (0, 0.255, 0.25), 0.024, (8, 6, 4)[level], "ochre", 0.021, cap="dark", around=0.3)
    head = (0, 0.05, 0.27)
    for s in (-1, 1):  # tower and bow gantry
        p.bar((s * 0.066, 0.05, 0.052), (s * 0.034, 0.05, 0.29), 0.018 if level < 2 else 0.026, "ochre")
        p.bar((s * 0.070, -0.27, 0.052), (s * 0.040, -0.25, 0.22), 0.016 if level < 2 else 0.024, "ochre")
        if level == 0:
            p.bar((s * 0.066, 0.115, 0.052), (s * 0.036, 0.06, 0.26), 0.010, "ochre")
            strut(p, (s * 0.036, 0.05, 0.285), (s * 0.040, -0.25, 0.22), 0.007, "dark")
            strut(p, (s * 0.075, 0.332, 0.052), (s * 0.075, 0.332, 0.105), 0.008, "steel")
            for q in (-0.31, 0.02, 0.30):
                roll(p, (s * 0.074, q, 0.052), (s * 0.074, q, 0.066), 0.006, 5, "dark", 0.008)
    p.bar((-0.052, 0.05, 0.285), (0.052, 0.05, 0.285), 0.022, "ochre", caps=level == 0)
    if level < 2:
        p.bar((-0.050, -0.25, 0.22), (0.050, -0.25, 0.22), 0.018, "ochre", caps=level == 0)
        strut(p, (0, -0.25, 0.22), (0, -0.33, 0.045), 0.007, "dark")
    foot = (0, -0.44, -0.04)
    p.bar(head, foot, 0.044, "lattice" if level < 2 else "steel", 0.030)
    for k in range((11, 5, 0)[level]):  # buckets on the way up
        t = (k + 0.5) / (11, 5, 1)[level]
        q = [h + (f - h) * t for h, f in zip(head, foot)]
        slab(p, -0.018, q[1] - 0.014, 0.018, q[1] + 0.010, q[2] + 0.010, q[2] + 0.036, "iron", "dark")
    for s in (-1, 1) if level < 2 else ():  # chutes that let the mud slide into barges
        p.bar((s * 0.02, 0.05, 0.215), (s * 0.135, 0.05, 0.100), 0.026, "steel", 0.014)


def mud_barge(p, level, x, y, turn):
    p.afloat(x, y, turn)
    slab(p, -0.045, -0.17, 0.045, 0.17, -0.05, 0.030, "hull_blue", "", (0.2, 1))
    lane(p, -0.045, -0.17, 0.045, 0.17, 0.030, "stained")
    lane(p, -0.033, -0.125, 0.033, 0.115, 0.033, "coal")
    if level == 0:
        slab(p, -0.022, 0.128, 0.022, 0.160, 0.030, 0.064, "house", "steel")


def ferry(p, level, x, y, turn):
    """Car ferry that looks the same at both ends, its bridge on legs across the car deck."""
    p.afloat(x, y, turn)
    w, h = 0.088, 0.17
    slab(p, -w, -h, w, h, -0.05, 0.034, "hull", "", (0.35, 1))
    lane(p, -w, -h, w, h, 0.034, "asphalt")
    for s in (-1, 1):
        slab(p, s * w - 0.006, -h * 0.92, s * w + 0.006, h * 0.92, 0.034, 0.064, "house", "", (0.7, 0.77))
        lane(p, s * w - 0.006, -h * 0.92, s * w + 0.006, h * 0.92, 0.064, "steel")
        ramp = [(-w * 0.7, s * h, 0.034), (w * 0.7, s * h, 0.034), (w * 0.7, s * (h + 0.05), 0.066), (-w * 0.7, s * (h + 0.05), 0.066)]
        for ring, strip in ((ramp, "plates"), ([(a, b, c - 0.002) for a, b, c in ramp[::-1]], "dark")):
            p.panel(ring if s > 0 else ring[::-1], strip)
        slab(p, s * w - 0.015, -0.03, s * w + 0.015, 0.03, 0.034, 0.105, "house", "", (0.7, 0.77))
    slab(p, -w - 0.018, -0.034, w + 0.018, 0.034, 0.105, 0.112, "steel")
    slab(p, -0.045, -0.028, 0.045, 0.028, 0.112, 0.150, "house", "hull_red")
    if level < 2:
        strut(p, (0, 0, 0.15), (0, 0, 0.24), 0.008, "steel")
        for a, b, strip in ((-0.040, -0.09, "box_red"), (0.040, -0.085, "box_blue"), (0.040, 0.09, "box_ochre")):
            slab(p, a - 0.015, b - 0.032, a + 0.015, b + 0.032, 0.036, 0.052, strip, rows=(0.15, 0.85))
            picture_box(p, a - 0.012, b - 0.012, a + 0.012, b + 0.024, 0.052, 0.063, "cab", 32, 6, strip, 0.003)


# The four sites

def palms(p, level, spots):
    for k, (x, y) in enumerate(spots):
        if level < 2 or k % 2 == 0:
            p.spot(x, y)
            date(p, 1 if level == 0 and k % 2 else level, 0, 0, 0.17 + 0.02 * (k % 3))


def entrance(p, level):
    """The town at the northern entrance: port authority, control tower, customs, and the jetty with its tanks opposite."""
    p.spot(22.98, 4.78)
    port_authority(p, level, -0.36, -0.13, 0.36, 0.13, 6)
    p.spot(23.34, 3.98)
    control_tower(p, level, 0, 0, 0.56, 0.052)
    slab(p, -0.17, -0.05, -0.052, 0.09, QUAY, QUAY + 0.075, "render", "stained", offset=2 / 24)
    p.spot(20.86, 4.05)
    customs_office(p, min(level, 1), -0.24, -0.055, 0.24, 0.075, 3)
    p.spot(23.66, 3.52, 90)
    signal_mast(p, level, 0, 0, 0.44)
    for x, y in ((22.25, 3.50), (19.85, 3.50)):
        p.spot(x, y)
        high_mast(p, level, 0, 0, 0.46)
    palms(p, level, ((22.18, 4.40), (22.18, 4.75), (22.18, 5.08), (21.62, 4.08), (21.88, 4.08), (20.22, 4.06), (22.75, 4.28)))
    for x, y, turn, strip, load in ((20.4, 3.76, 90, "box_blue", "crate"), (21.5, 3.84, -90, "box_green", "tilt")):
        p.spot(x, y - 0.14 if p.dry else y, turn)  # clear of the scaffold
        lorry_1950(p, level, 0, 0, 0, strip, load)
    if level == 0:
        for k, strip in enumerate(("box_red", "box_grey", "box_ochre")):
            p.spot(22.52 + 0.14 * k, 4.18)
            car(p, 0, 0, strip)
        p.spot(20.9, 3.50)
        crates(p, level, 0, 0, 0, ((-0.05, 0, 0, 0.062, 0.070, 0.050), (0.03, 0.006, 0, 0.060, 0.060, 0.042), (-0.02, 0, 0.050, 0.048, 0.044, 0.036)))
        p.spot(21.35, 3.50)
        sacks(p, level, 0, 0, 0, 0.05, 0.09, 0.03)
    # jetty
    for y in (0.86, 1.17, 1.48):
        p.spot(22.84, y)
        oil_tank(p, level, 0, 0, 0.074, 0.12, "stained")
    p.spot(0, 0)
    pipes(p, level, [(v / SCALE, w / SCALE) for v, w in ((22.70, 0.7), (22.70, 2.24), (19.4, 2.24))])
    p.spot(19.05, 2.22)
    plain_house(p, max(level, 1), -0.13, -0.035, 0.13, 0.055, 1)
    p.spot(21.0, 2.10, -90)
    lorry_1950(p, level, 0, 0, 0, "box_red", "tilt")
    for x in (18.35, 20.2, 22.2):
        p.spot(x, 2.27)
        high_mast(p, max(level, 1), 0, 0, 0.36)
    p.afloat(21.35, 2.51, 90)
    tug(p, level, 0, 0, 0)


def landing(p, level):
    """Ferry across the canal, with the station that signals to the convoys."""
    p.spot(2.70, 3.17)
    control_tower(p, level, 0, 0, 0.34, 0.046)
    p.spot(3.40, 3.22)
    slab(p, -0.075, -0.06, 0.075, 0.075, QUAY, QUAY + 0.07, "render", "stained", offset=2 / 24)
    p.spot(3.42, 2.92, 90)
    signal_mast(p, level, 0, 0, 0.30)
    for y, strip, load in ((2.92, "box_green", "tilt"), (3.24, "box_ochre", "crate")):
        p.spot(3.04, y)
        lorry_1950(p, level, 0, 0, 0, strip, load)
    p.spot(3.04, 1.72, 180)
    lorry_1950(p, level, 0, 0, 0, "box_blue", "sacks")
    palms(p, level, ((2.56, 3.36), (3.52, 3.40)))
    ferry(p, level, 3.04, 2.36, 0)


def southern(p, level):
    """Southern entrance: pilots' house, watch tower, water tower and the mole with its light."""
    p.spot(-10.02, -1.74)
    lighthouse(p, level, 0, 0, high=0.34, r=0.034)
    p.spot(-7.75, -1.62)
    customs_office(p, min(level, 1), -0.20, -0.06, 0.20, 0.09, 2)
    p.spot(-8.70, -1.68)
    control_tower(p, level, 0, 0, 0.42, 0.050)
    p.spot(-8.90, -0.66)
    water_tower(p, level, 0, 0, 0.20)
    p.spot(-6.95, -1.62)
    oil_tank(p, level, 0, 0, 0.085, 0.10)
    for x, y in ((-9.35, -1.72), (-7.15, -1.86)):
        p.spot(x, y)
        high_mast(p, level, 0, 0, 0.40)
    palms(p, level, ((-8.95, -1.12), (-8.38, -1.55), (-8.22, -1.82), (-7.25, -1.5), (-9.05, -0.98)))
    p.spot(-7.9, -1.30, 90)
    lorry_1950(p, level, 0, 0, 0, "box_ochre", "tilt")
    p.afloat(-7.6, -2.16, 90)
    tug(p, level, 0, 0, 0)


# Under construction

def scaffold(p, level, x0, y0, x1, y1, high):
    """Steel tubes and planks round a block, in the pieces' own scale."""
    step, lift = (0.075, 0.15, 9)[level], (0.066, 0.13, 0.2)[level]
    thick = (0.007, 0.011, 0.018)[level]
    floors = max(round(high / lift), 1)
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        n = max(round(math.dist(a, b) / step), 1)
        for k in range(n):
            x, y = (c + (d - c) * k / n for c, d in zip(a, b))
            strut(p, (x, y, QUAY), (x, y, QUAY + high + 0.03), thick, "steel")
        for i in range(1, floors + 1):
            z = QUAY + high * i / floors
            strut(p, (*a, z), (*b, z), thick, "steel")
            if level < 2 and i < floors:  # planks
                p.bar((*a, z - 0.012), (*b, z - 0.012), 0.022, "timber", 0.005)
        if level == 0:
            strut(p, (*a, QUAY), (*b, QUAY + high), thick, "ochre")


def works(p, level):
    for x, y, box, high in ((22.98, 4.78, (-0.40, -0.17, 0.40, 0.17), 0.42), (23.34, 3.98, (-0.085, -0.085, 0.085, 0.085), 0.50),
                            (20.86, 4.05, (-0.28, -0.135, 0.28, 0.105), 0.22), (2.70, 3.17, (-0.08, -0.08, 0.08, 0.08), 0.28),
                            (-7.75, -1.62, (-0.23, -0.14, 0.23, 0.12), 0.16), (-8.70, -1.68, (-0.085, -0.085, 0.085, 0.085), 0.36)):
        p.spot(x, y)
        scaffold(p, level, *box, high)
    for x, y, turn, high in ((22.30, 4.10, 125, 0.86), (3.30, 3.34, 90, 0.62), (-8.25, -1.36, 80, 0.66)):
        p.spot(x, y)
        hammerhead(p, level, 0, 0, turn, high)


# Files

def shapes(sheet, bed, level, building):
    """{label: part}"""
    p, q = Map(sheet), Map(sheet)
    quays(p, level)
    bank_roads(q, bed, level)
    if building:
        p.dry = True
    entrance(p, level)
    landing(p, level)
    southern(p, level)
    parts = {"buildings": p, "road": q}
    if building:
        parts["works"] = Map(sheet)
        works(parts["works"], level)
    else:
        dredger(p, level, 14.2, 3.02, -90)
        mud_barge(p, level, 14.1, 2.68, -90)
    return parts


def publish_canal(out, sheet, vanilla, ours, building):
    """Vanilla's file without its buildings and scaffolds, with our shapes in their stead."""
    root = pdxdata.parse((VANILLA / (vanilla + ".mesh")).read_bytes())
    holder = root.child("object")
    kept = [s for s in holder.children if "buildings" not in s.name and "scaffolding" not in s.name]
    bed = Bed(next(s for s in kept if s.name.startswith("LOD_0|canal_suezcanal_01")))
    made, settings, count = [], [], []
    files = ["%s_%s.dds" % (SHEET.split("/")[-1], end) for end in ("diffuse", "normal", "properties")]
    for level in range(3):
        for label, part in shapes(sheet, bed, level, building).items():
            name = "%s_LOD_%d_%sShape" % (ours, level, label)
            made.append((name, level, [part.finish(label + str(level))], files, "standard"))
            settings.append(kit.SETTING.format(shape=name, texture=SHEET, shading=SHADING[label]))
    target = out / (ours + ".mesh")
    pdxblender.export_shapes(target, made, holder.get("lodperc"))
    new = pdxdata.parse(target.read_bytes()).child("object")
    for shape in new.children:
        level = shape.get("lod")[0]
        count.append("%s %d" % (shape.name.split("_", 5)[-1], len(shape.child("mesh").get("tri")) // 3))
    holder.children = new.children + kept
    target.write_bytes(pdxdata.serialise(root))
    text = (VANILLA / (vanilla + ".asset")).read_text("utf-8-sig").replace("\r\n", "\n")
    text = re.sub(r"\n\tmeshsettings = \{\n\t\tname = \"[^\"]*(?:buildings|scaffolding)[^\"]*\"\n(?:\t\t.*\n)*\t\}\n", "", text)
    text = text.replace('"%s.mesh"' % vanilla, '"%s.mesh"' % ours)
    text = text.replace("\n\tmeshsettings", "".join(settings) + "\n\tmeshsettings", 1)
    (out / (vanilla + ".asset")).write_bytes(("# Cold War Project: generated by tools/3d/canal_suez.py; bed and water are vanilla's\n\n" + text).encode("utf-8"))
    print("BUILT %s: %s; kept %s" % (ours, ", ".join(count), ", ".join(s.name for s in kept)), flush=True)


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/canals"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = docks.paint()  # only for the places of its strips; the port family writes the files
    publish_canal(out, sheet, "canal_suezcanal_01", "cwp_canal_suez_01", False)
    publish_canal(out, sheet, "canal_suezcanal_under_construction_01", "cwp_canal_suez_under_construction_01", True)


if __name__ == "__main__":
    main()
