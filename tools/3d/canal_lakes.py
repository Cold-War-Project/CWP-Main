"""The canals of the Great Lakes and the St. Lawrence of about 1960: locks, dams, bridges and ships on the map's own ground.

    blender --background --factory-startup -t 2 --python-exit-code 1 --python tools/3d/canal_lakes.py -- [OUT_DIR] [names]
    python tools/3d/canal_lakes.py -- [OUT_DIR] [names]      with the packages bpy, numpy and Pillow instead of Blender

Writes cwp_canal_<name>.mesh and .asset for st_lawrence, welland, st_marys and detroit_river, and the locators in
gfx/map/map_object_data/cwp_canal_locators.txt. The routes come from tools/great_lakes/routes.json (Matti's, tested in
game). Banks use the texture of vanilla's Kiel canal, structures the port sheet cwp_port_01, water the game's water_canal.

Everything here is drawn at its true height above the map's zero. Only at the end the height of the ground below it is
taken off every vertex, because the shaders put it back (PDX_MESH_SNAP_VERTICES_TO_TERRAIN; water_canal does the same).
So locks and bridges stand level on uneven ground, and the water is never drowned by it. Run the script again when
map_data/heightmap.png changes, and tools/great_lakes/build_trees.py when a route or a lock moves.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOD = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(MOD / "tools/great_lakes"))

import bpy
import numpy as np

import canal_kiel
import docks
import kit
import pdxblender
import pdxdata
from canal_kiel import flood, motor_ship, paving, railing
from canal_suez import scaffold
from docks import QUAY, hammerhead
from models.port_centre_europe import control_tower, grain_silo, plain_house
from models.port_container import car
from models.port_docks import bollard, cells, harbour_office, heap, lane, lighthouse, lorry_1950, quay_crane, quay_ladder, roll, shaped_hull, slab, stairs, strut, transit_shed, tug
from routes import CANALS, SEA, STEP, Route, ease

BED = "canal_kiel"
DUG = ("st_lawrence",)  # canals the player builds; the others stand in 1946
PERCENT = {"st_lawrence": (0.0, 90.0, 45.0)}
SHORT = (0.0, 48.0, 9.6)
LIMIT = {"st_lawrence": (33000, 18500, 9500), "welland": (11200, 5200, 2200), "st_marys": (8000, 3800, 2000), "detroit_river": (7000, 3400, 1700)}
FREE = 0.17                          # lock walls above the upper water
WALL, BACK, ISLE = 0.585, 0.98, 0.105  # as in canal_kiel.py
LAKER = ((0, 0.66, 0.02, 0.40), (0.035, 0.93, 0.06, 0.80), (0.10, 1, 0.14, 1), (0.91, 1, 0.91, 1), (0.955, 0.86, 0.95, 0.80), (0.985, 0.52, 0.977, 0.46), (1, 0.03, 0.990, 0.02))


class Works(docks.Part):
    """docks.Part whose pieces stand in the plan of a site: x down the canal, y to its left bank, z as on a quay."""
    base = (0, 0, 0, 0)

    def at(self, x=0, y=0, z=0, turn=0):
        a, b, c, angle = self.base
        r = math.radians(angle)
        self.frame = (a + math.cos(r) * x - math.sin(r) * y, b + math.sin(r) * x + math.cos(r) * y, c + z, r + math.radians(turn))
        return self

    def stand(self, route, s, off=0.0, height=None, turn=0):
        """Plan at a place along the route; height is that of z = 0, or None for the ground there."""
        (x, y), angle = route.at(s, off)
        self.base = (x, y, route.ground(x, y) if height is None else height, math.degrees(angle) + turn)
        return self.at()


# Lock walls

def face_wall(p, level, a, b, low, strip="quay", raw=False):
    """Wall of a chamber: the painted quay as far as it is seen, dark below."""
    if raw:
        return p.panel([(*a, low), (*b, low), (*b, QUAY), (*a, QUAY)], "deck", rows=(0.3, 0.64))
    seen = max(low, QUAY - 0.34)
    p.wall_of(a, b, seen, QUAY, strip)
    if seen > low:
        p.panel([(*a, low), (*b, low), (*b, seen), (*a, seen)], "deck", rows=(0.3, 0.64))


def lock(p, level, site, gated=True):
    """Walls, gates and fittings of one set of locks; p.base stands at its middle, at the height of the upper deck."""
    low = site.foot - p.base[2]
    gates, drop = site.gates, site.drop
    ends = [gates[0] - 0.42] + [g + STEP for g in gates[1:-1]] + [gates[-1] + 0.42]
    sides = {1: site.left, -1: site.right}
    for k, (x0, x1) in enumerate(zip(ends, ends[1:])):
        z = -k * drop
        last = k == len(ends) - 2
        for s in (1, -1):
            shore, inner, back = sides[s], WALL, sides[s].back
            if shore.arm:
                continue
            p.at(0, 0, z)
            lift = low - z
            ring = [(x0, inner), (x1, inner)] if s > 0 else [(x1, -inner), (x0, -inner)]
            face_wall(p, level, *ring, lift, raw=not gated)
            for x, there in ((x0, k == 0), (x1, True)):
                if there:
                    a, b = (x, s * inner), (x, s * back)
                    face_wall(p, level, *((a, b) if (x == x1) == (s > 0) else (b, a)), lift, raw=not gated)
            edge = min(0.76, back)
            y0, y1 = sorted((s * inner, s * edge))
            paving(p, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "deck", y0, y1)
            for a, b in ((edge, min(back, 1.02)), (1.02, back)):
                if b > a + 0.02:
                    y0, y1 = sorted((s * a, s * b))
                    paving(p, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "asphalt" if gated else "deck", y0, y1, rows=(0, 1) if gated else (0.3, 0.64))
            if level == 0 and gated:
                count = max(2, round((x1 - x0) / 0.55))
                for i in range(count):
                    x = x0 + (x1 - x0) * (i + 0.5) / count
                    bollard(p, level, x, s * (inner + 0.02))
                if k:  # steps down from the chamber above
                    for a in (0.84,):
                        for n in range(4):
                            h = drop * (1 - n / 4)
                            y0, y1 = sorted((s * a, s * (a + 0.07)))
                            slab(p, x0 + n * 0.022, y0, x0 + (n + 1) * 0.022, y1, QUAY, QUAY + h, "deck", rows=(0.3, 0.64), sides="rfb")
                p.at(0, 0, z, 0 if s > 0 else 180)
                quay_ladder(p, s * (x0 + 0.3 * (x1 - x0)), inner, "f", z0=-0.10)
                p.at(0, 0, z)
        # the wall between the chambers
        p.at(0, 0, z)
        nose = 0.20
        a, b = x0 - (nose if k == 0 else 0), x1 + (nose if last else 0)
        isle = [(x0, -ISLE), (x1, -ISLE)] + ([(b, 0)] if last else []) + [(x1, ISLE), (x0, ISLE)] + ([(a, 0)] if k == 0 else [])
        for i, q in enumerate(isle):
            r = isle[(i + 1) % len(isle)]
            if (k and q[0] == r[0] == x0):
                continue
            face_wall(p, level, q, r, low - z, raw=not gated)
        paving(p, isle, "deck", -ISLE, ISLE)
        if level == 0 and gated:
            for i in range(3):
                for s in (-1, 1):
                    bollard(p, level, x0 + (x1 - x0) * (i + 0.5) / 3, s * (ISLE - 0.02))
    for n, x in enumerate(gates if gated else ()):
        k = max(n - 1, 0)
        p.at(0, 0, -k * drop)
        for s in (1, -1):
            if not sides[s].arm:
                mitre(p, level, x, s * ISLE, s * WALL, low + k * drop, drop if n else 0.0, n == site.open)
    p.at()


def mitre(p, level, x, y0, y1, low, fall, ajar=False):
    """Pair of mitre gates: two steel leaves that lean on each other against the upper water."""
    top, mid, lean = QUAY + 0.006, (y0 + y1) / 2, 0.10
    for y in (y0, y1):
        t = 1 if y == y1 else -1
        t = t if y1 > y0 else -t
        a = np.array((x + 0.01, y))
        b = np.array((x + 0.25, y - t * 0.035)) if ajar else np.array((x - lean, mid))
        way = (b - a) / np.linalg.norm(b - a)
        n = np.array((way[1], -way[0])) * 0.017
        ring = [a + n, b + n, b - n, a - n]
        cross = (ring[1][0] - ring[0][0]) * (ring[2][1] - ring[1][1]) - (ring[1][1] - ring[0][1]) * (ring[2][0] - ring[1][0])
        if cross < 0:
            ring = ring[::-1]
        for i in range(4):
            p.wall_of(tuple(ring[i]), tuple(ring[(i + 1) % 4]), max(low, QUAY - 0.36 - fall), top, "stained")
        p.panel([(*q, top) for q in ring], "timber", rows=(0.3, 1))
        if level < 2:
            for z in (0.030, 0.056):
                if level == 0 or z > 0.05:
                    strut(p, (*(a - n * 0.8), top + z), (*(b - n * 0.8), top + z), 0.007, "ochre")
            for i in range(4 if level == 0 else 2):
                q = a + (b - a) * (i + 0.2) / (4 if level == 0 else 2) - n * 0.8
                strut(p, (*q, top), (*q, top + 0.056), 0.007, "ochre")
        if level == 0:
            out = -n if way[0] < 0 else n  # girders on the side of the lower water
            for z in np.arange(-0.02, -0.25 - (fall if fall else 0), -0.075):
                p.bar((*(a + (b - a) * 0.06 + out * 1.3), z), (*(a + (b - a) * 0.96 + out * 1.3), z), 0.016, "steel", 0.014)
            arm = np.array((x + 0.10, y + t * 0.055))  # machine that swings the leaf
            strut(p, (*arm, top + 0.012), (*(a + (b - a) * 0.55), top + 0.012), 0.014, "steel")
    if level < 2:
        for y, t in ((y0, 1), (y1, 1)):
            far = abs(y) > 0.3
            h = math.copysign(0.05 if far else -0.045, y)
            slab(p, x + 0.07, min(y + h, y + 2.2 * h), x + 0.17, max(y + h, y + 2.2 * h), QUAY, QUAY + 0.062, "house", "box_grey", rows=(0.66, 0.8))
        for e in (min(abs(y0), abs(y1)), max(abs(y0), abs(y1))):  # stripes that warn of the gap
            s = math.copysign(1, y0 + y1)
            d = 0.012 if e > 0.3 else -0.012
            c0, c1 = sorted((s * e, s * (e + d)))
            lane(p, x - 0.14, c0, x + 0.06, c1, QUAY + 0.004, "hazard")


def control_house(p, level, x, y, z=0.0, floors=2, turn=0):
    """Glazed control house of the Seaway: a slim concrete stem and a wide cab that looks over both gates."""
    p.at(x, y, z, turn)
    w, d = 0.072, 0.055
    high = 0.072 * floors
    for k in range(floors):
        a, b = QUAY + k * 0.072, QUAY + (k + 1) * 0.072
        cells(p, (-w, -d), (w, -d), a, b, "wdw" if not k else "bwb", k)
        cells(p, (w, -d), (w, d), a, b, "bw", k + 1)
        cells(p, (w, d), (-w, d), a, b, "bwb", k + 2)
        cells(p, (-w, d), (-w, -d), a, b, "wb", k + 3)
    z0 = QUAY + high
    lane(p, -0.100, -0.080, 0.100, 0.080, z0 + 0.010, "stained")
    p.panel([(-0.100, 0.080, z0), (0.100, 0.080, z0), (0.100, -0.080, z0), (-0.100, -0.080, z0)], "dark")
    slab(p, -0.100, -0.080, 0.100, 0.080, z0, z0 + 0.010, "stained", "")
    u, v = 0.086, 0.068
    for i, (a, b) in enumerate((((-u, -v), (u, -v)), ((u, -v), (u, v)), ((u, v), (-u, v)), ((-u, v), (-u, -v)))):
        p.quad([(*a, z0 + 0.010), (*b, z0 + 0.010), (*b, z0 + 0.072), (*a, z0 + 0.072)], "cab", 8 / 32, i * 8 / 32)
    slab(p, -0.108, -0.088, 0.108, 0.088, z0 + 0.072, z0 + 0.088, "box_grey", "asphalt")
    p.panel([(-0.108, 0.088, z0 + 0.072), (0.108, 0.088, z0 + 0.072), (0.108, -0.088, z0 + 0.072), (-0.108, -0.088, z0 + 0.072)], "dark")
    if level == 0:
        roll(p, (0.05, 0, z0 + 0.088), (0.05, 0, z0 + 0.205), 0.008, 4, "steel", 0.004, "")
        p.bar((0.005, 0, z0 + 0.150), (0.095, 0, z0 + 0.150), 0.009, "house", 0.016, caps=True)
        slab(p, -0.06, -0.03, -0.02, 0.03, z0 + 0.088, z0 + 0.110, "stained")
    p.at()


def headquarters(p, level, x, y, turn=0):
    """Administration building of the Soo Locks: pale stone wings round a stepped tower with an observation deck."""
    p.at(x, y, 0, turn)
    step = 0.070

    def block(x0, y0, x1, y1, z0, floors, first=0):
        nx, ny = max(2, round((x1 - x0) / 0.055)), max(2, round((y1 - y0) / 0.055))
        for k in range(floors):
            a, b = z0 + k * step, z0 + (k + 1) * step
            for i, (u, v, n) in enumerate((((x0, y0), (x1, y0), nx), ((x1, y0), (x1, y1), ny), ((x1, y1), (x0, y1), nx), ((x0, y1), (x0, y0), ny))):
                pattern = "w" * n
                if k == 0 and z0 == QUAY and i == 0:
                    pattern = "w" * (n // 2) + "d" + "w" * (n - n // 2 - 1)
                cells(p, u, v, a, b, pattern, first + k * 3 + i)
        top = z0 + floors * step
        slab(p, x0 - 0.008, y0 - 0.008, x1 + 0.008, y1 + 0.008, top, top + 0.016, "deck", "asphalt", rows=(0.3, 0.64))
        return top + 0.016

    top = block(-0.34, -0.10, 0.34, 0.10, QUAY, 2)
    top = block(-0.15, -0.115, 0.15, 0.115, top, 1, 4)
    top = block(-0.082, -0.082, 0.082, 0.082, top, 3, 7)
    slab(p, -0.100, -0.100, 0.100, 0.100, top, top + 0.010, "stained")
    for i, (a, b) in enumerate((((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))):
        p.quad([(a[0] * 0.062, a[1] * 0.062, top + 0.010), (b[0] * 0.062, b[1] * 0.062, top + 0.010), (b[0] * 0.062, b[1] * 0.062, top + 0.070), (a[0] * 0.062, a[1] * 0.062, top + 0.070)], "cab", 6 / 32, i * 6 / 32)
    slab(p, -0.072, -0.072, 0.072, 0.072, top + 0.070, top + 0.086, "deck", "roof_grey", rows=(0.3, 0.64))
    if level < 2:
        roll(p, (0, 0, top + 0.086), (0, 0, top + 0.28), 0.010, 5, "steel", 0.004, "")
        for s in (-1, 1):
            slab(p, s * 0.24 - 0.04, -0.04, s * 0.24 + 0.04, 0.04, QUAY + 2 * step + 0.016, QUAY + 2 * step + 0.050, "box_grey", "stained")
    p.at()


# Dams and powerhouses, across the arm of the river beside a lock

def dam(p, level, x, y0, y1, water, low, drop):
    """Control dam: concrete piers, steel gates between them, a road on top and a travelling crane that lifts the gates."""
    top, n = QUAY + 0.03, 5
    step = (y1 - y0) / n
    for k in range(n + 1):
        y = y0 + k * step
        slab(p, x - 0.16, y - 0.022, x + 0.20, y + 0.022, low, top, "deck", rows=(0.3, 0.64), sides="frbl" if level < 2 else "rl")
    slab(p, x - 0.20, y0 - 0.08, x + 0.34, y0 + 0.05, low, top, "deck", "deck", rows=(0.3, 0.64))  # abutment
    for k in range(n):
        a, b = y0 + k * step + 0.022, y0 + (k + 1) * step - 0.022
        lift = 0.07 if k % 2 else 0.0
        slab(p, x - 0.05, a, x - 0.02, b, water - drop - 0.05 + lift, water + 0.05 + lift, "stained", sides="rl")
    slab(p, x - 0.15, y0 - 0.03, x + 0.02, y1 + 0.03, top, top + 0.018, "deck", "asphalt", rows=(0.3, 0.64))
    p.panel([(x - 0.15, y1, top), (x + 0.02, y1, top), (x + 0.02, y0, top), (x - 0.15, y0, top)], "dark")
    z = top + 0.018
    if level < 2:
        for e in (-0.145, 0.015):
            strut(p, (x + e, y0, z + 0.030), (x + e, y1, z + 0.030), 0.007, "steel")
        c = y0 + 1.5 * step
        for e in (-0.13, 0.0):
            for s in (-0.055, 0.055):
                p.bar((x + e, c + s, z), (x + e, c + s * 0.7, z + 0.20), 0.014, "ochre")
        slab(p, x - 0.155, c - 0.05, x + 0.045, c + 0.05, z + 0.20, z + 0.235, "ochre")
        slab(p, x - 0.10, c - 0.035, x - 0.01, c + 0.035, z + 0.235, z + 0.290, "house", "box_grey")


def powerhouse(p, level, x, y0, y1, water, low, drop, high=0.30):
    """Hydroelectric station: intake piers, generator hall with tall windows, draft tubes, switchyard gear on the deck."""
    top = QUAY + 0.02
    slab(p, x - 0.24, y0, x + 0.26, y1, low, top, "deck", "deck", rows=(0.3, 0.64))
    n = 5
    step = (y1 - y0) / n
    for k in range(n + 1):
        y = y0 + k * step
        slab(p, x - 0.30, y - 0.016, x - 0.24, y + 0.016, low, top, "deck", rows=(0.3, 0.64), sides="fbl")
        slab(p, x + 0.26, y - 0.016, x + 0.31, y + 0.016, low, top - 0.05, "deck", rows=(0.3, 0.64), sides="frb")
    for k in range(n):  # mouths of the draft tubes
        y = y0 + (k + 0.5) * step
        p.panel([(x + 0.263, y - step * 0.3, low), (x + 0.263, y + step * 0.3, low), (x + 0.263, y + step * 0.3, water - drop + 0.05), (x + 0.263, y - step * 0.3, water - drop + 0.05)], "dark")
    a, b = x - 0.06, x + 0.20
    count = max(4, round((y1 - y0) / 0.09))
    for (u, v) in (((a, y1 - 0.02), (a, y0 + 0.02)), ((b, y0 + 0.02), (b, y1 - 0.02))):
        for i in range(count):
            g, h = (np.array(u) + (np.array(v) - u) * t for t in (i / count, (i + 1) / count))
            p.wall_of(tuple(g), tuple(h), top, top + 0.05, "render", 0)
            p.panel([(*g, top + 0.05), (*h, top + 0.05), (*h, top + high - 0.05), (*g, top + high - 0.05)], "glass" if i % 2 else "deck", i * 0.13, (0, 1) if i % 2 else (0.3, 0.64))
            p.panel([(*g, top + high - 0.05), (*h, top + high - 0.05), (*h, top + high), (*g, top + high)], "deck", 0, (0.3, 0.64))
    for u, v in (((a, y0 + 0.02), (b, y0 + 0.02)), ((b, y1 - 0.02), (a, y1 - 0.02))):
        p.panel([(*u, top), (*v, top), (*v, top + high), (*u, top + high)], "deck", 0, (0.3, 0.64))
    slab(p, a - 0.012, y0 + 0.008, b + 0.012, y1 - 0.008, top + high, top + high + 0.018, "stained", "roof_grey")
    if level < 2:
        for k in range(n):
            y = y0 + (k + 0.5) * step
            slab(p, x - 0.18, y - 0.030, x - 0.11, y + 0.030, top, top + 0.060, "steel", "stained")  # transformers
            if level == 0:
                for e in (-0.016, 0.016):
                    roll(p, (x - 0.145, y + e, top + 0.06), (x - 0.145, y + e, top + 0.094), 0.005, 4, "ochre", 0.003, "b")
                slab(p, x + 0.04, y - 0.03, x + 0.10, y + 0.03, top + high + 0.018, top + high + 0.040, "glass")


def pylon(p, level, x, y, high=0.72, turn=0):
    """Lattice mast of a high-voltage line."""
    p.at(x, y, 0, turn)
    for s in (-1, 1):
        for t in (-1, 1):
            strut(p, (s * 0.055, t * 0.055, -0.05), (s * 0.010, t * 0.010, high), 0.010, "steel", 0.006)
    if level == 0:
        for k in range(5):
            a, b = high * k / 5.5, high * (k + 1) / 5.5
            u, v = 0.055 - 0.045 * a / high, 0.055 - 0.045 * b / high
            for c0, c1 in (((-u, -u), (v, -v)), ((u, -u), (v, v)), ((u, u), (-v, v)), ((-u, u), (-v, -v))):
                strut(p, (*c0, a), (*c1, b), 0.006, "steel")
    for z, w in ((high * 0.74, 0.17), (high * 0.90, 0.12)):
        p.bar((-w, 0, z), (w, 0, z), 0.010, "steel", 0.014)
        if level == 0:
            for s in (-1, 1):
                strut(p, (s * w, 0, z), (0, 0, z + 0.06), 0.006, "steel")
                strut(p, (s * w * 0.95, 0, z), (s * w * 0.95, 0, z - 0.05), 0.008, "house")
    p.at()


# Bridges: x runs along the road, z is the true height

def roadway(p, level, points, half, rail=False, deep=0.05):
    """Deck along (x, z) points, with edge beams and railings."""
    for (x0, z0), (x1, z1) in zip(points, points[1:]):
        for s in (1, -1):
            a, b = ((x0, z0), (x1, z1)) if s < 0 else ((x1, z1), (x0, z0))
            p.panel([(a[0], s * half, a[1] - deep), (b[0], s * half, b[1] - deep), (b[0], s * half, b[1]), (a[0], s * half, a[1])], "steel" if rail else "deck", rows=(0, 1) if rail else (0.3, 0.64))
            if level < 2:
                strut(p, (x0, s * (half - 0.006), z0 + 0.034), (x1, s * (half - 0.006), z1 + 0.034), 0.008, "steel")
                if level == 0:
                    n = max(1, round((x1 - x0) / 0.16))
                    for k in range(n):
                        t = (k + 0.5) / n
                        x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
                        strut(p, (x, s * (half - 0.006), z), (x, s * (half - 0.006), z + 0.034), 0.007, "steel")
        p.panel([(x0, -half, z0), (x1, -half, z1), (x1, half, z1), (x0, half, z0)], "rail" if rail else "asphalt")
        p.panel([(x0, half, z0 - deep), (x1, half, z1 - deep), (x1, -half, z1 - deep), (x0, -half, z0 - deep)], "dark")


    for (x, z), t in ((points[0], 1), (points[-1], -1)):
        p.wall_of((x, half * t), (x, -half * t), z - deep, z, "dark")


def bents(p, level, route, spots, half, points, strip="deck"):
    """Concrete piers under an approach, down to the ground."""
    for x in spots:
        z = np.interp(x, [q[0] for q in points], [q[1] for q in points]) - 0.05
        q = p.base
        r = math.radians(q[3])
        foot = route.ground(q[0] + math.cos(r) * x, q[1] + math.sin(r) * x) - 0.12
        if z - foot < 0.14:
            continue
        slab(p, x - 0.022, -half * 0.95, x + 0.022, half * 0.95, z - 0.035, z, "deck", rows=(0.3, 0.64), sides="frbl")
        for s in ((-1, 1) if level < 2 else (0,)):
            w = half * (0.24 if level < 2 else 0.8)
            slab(p, x - 0.018, s * half * 0.62 - w, x + 0.018, s * half * 0.62 + w, foot, z - 0.035, "deck", "", rows=(0.3, 0.64))


def truss(p, level, x0, x1, half, z, high, strip, panels=6, curved=False):
    """Pair of through trusses between x0 and x1 standing on a deck at height z."""
    n = panels if level == 0 else max(2, panels // 2)
    step = (x1 - x0) / n
    top = [z + high * ((1 - (2 * k / n - 1) ** 2 * 0.55) if curved else 1) for k in range(n + 1)]
    wide = 0.020 if level == 0 else 0.026
    for s in (-half, half):
        p.bar((x0, s, z), (x1, s, z), wide, strip, 0.030)
        line = [(x0, z)] + [(x0 + k * step, top[k]) for k in range(1, n)] + [(x1, z)]
        for a, b in zip(line, line[1:]):
            p.bar((a[0], s, a[1]), (b[0], s, b[1]), wide, strip)
        if level == 2:
            continue
        for k in range(1, n):
            x = x0 + k * step
            strut(p, (x, s, z), (x, s, top[k]), 0.013, strip)
            if k < n - 1:
                a, b = ((x, z), (x + step, top[k + 1])) if k >= n / 2 else ((x, top[k]), (x + step, z))
                strut(p, (a[0], s, a[1]), (b[0], s, b[1]), 0.011, strip)
    if level == 2:
        return
    for k in range(1, n):  # bracing overhead
        x = x0 + k * step
        strut(p, (x, -half, top[k]), (x, half, top[k]), 0.012, strip)
        if level == 0 and k < n - 1:
            strut(p, (x, -half, top[k]), (x + step, half, top[k + 1]), 0.008, strip)


def ramp(route, p, z, reach, level_to):
    """(x, height) points of a road that climbs from the ground at either end to the height z."""
    a, b, _, angle = p.base
    r = math.radians(angle)
    ends = [route.ground(a + math.cos(r) * x, b + math.sin(r) * x) + 0.012 for x in (-reach, reach)]
    n = 3
    left = [(-reach + (reach - level_to) * k / n, ends[0] + (z - ends[0]) * (k / n) ** 1.15) for k in range(n)]
    right = [(level_to + (reach - level_to) * (k + 1) / n, z + (ends[1] - z) * ((k + 1) / n) ** 0.9) for k in range(n)]
    return left + [(-level_to, z)], [(level_to, z)] + right


def lift_bridge(p, level, route, water, half=0.10, up=0.34, reach=2.5, rail=False, skew=1.0):
    """Vertical lift bridge: two lattice towers with counterweights, the span halfway up for a ship."""
    z = water + 0.27
    gap, tall = 0.66 * skew, 1.05
    left, right = ramp(route, p, z, reach, gap + 0.16)
    for points in (left, right):
        roadway(p, level, points, half, rail)
        inner = gap + 0.16
        bents(p, level, route, [s * x for x in (gap + 0.49, gap + 0.84, gap + 1.19) for s in (-1, 1) if (s < 0) == (points is left)], half, points)
    for s in (-1, 1):
        a, b = sorted((s * gap, s * (gap + 0.16)))
        slab(p, a - 0.03, -half - 0.05, b + 0.03, half + 0.05, water - 0.30, z - 0.05, "deck", "deck", rows=(0.3, 0.64))
        slab(p, a, -half, b, half, z - 0.05, z, "deck", "rail" if rail else "asphalt", rows=(0.3, 0.64))
        legs = [(a, -half - 0.012), (b, -half - 0.012), (b, half + 0.012), (a, half + 0.012)]
        for x, y in legs:
            p.bar((x, y, z - 0.05), (x, y, z + tall), 0.020, "green")
        if level < 2:
            n = 5 if level == 0 else 3
            for k in range(n):
                u, v = z + tall * k / n, z + tall * (k + 1) / n
                for i in range(4):
                    c, d = legs[i], legs[(i + 1) % 4]
                    if i % 2 and k == 0:
                        continue  # the road goes through
                    strut(p, (*c, v), (*d, v), 0.011, "green")
                    strut(p, (*c, u), (*d, v), 0.009, "green")
                    if level == 0 and i % 2 == 0:
                        strut(p, (*d, u), (*c, v), 0.009, "green")
        slab(p, a - 0.02, -half - 0.03, b + 0.02, half + 0.03, z + tall, z + tall + 0.030, "green", "stained")
        slab(p, a + 0.02, -half + 0.02, b - 0.02, half - 0.02, z + tall + 0.03, z + tall + 0.10, "house", "box_grey", rows=(0.6, 0.8))
        for y in (-half + 0.01, half - 0.01):
            if level < 2:
                roll(p, (s * (gap + 0.03), y - 0.012, z + tall + 0.055), (s * (gap + 0.03), y + 0.012, z + tall + 0.055), 0.045, 10 if level == 0 else 6, "steel", caps="ab")
                strut(p, (s * (gap - 0.012), y, z + tall + 0.05), (s * (gap - 0.012), y, z + up + 0.16), 0.007, "dark")
        slab(p, (a + b) / 2 - 0.035, -half + 0.015, (a + b) / 2 + 0.035, half - 0.015, z + tall - up - 0.24, z + tall - up, "deck", "deck", rows=(0.3, 0.64))
        p.panel([((a + b) / 2 - 0.035, half - 0.015, z + tall - up - 0.24), ((a + b) / 2 + 0.035, half - 0.015, z + tall - up - 0.24), ((a + b) / 2 + 0.035, -half + 0.015, z + tall - up - 0.24), ((a + b) / 2 - 0.035, -half + 0.015, z + tall - up - 0.24)], "dark")
    roadway(p, min(level + 1, 2), [(-gap + 0.02, z + up), (gap - 0.02, z + up)], half * 0.94, rail, 0.03)
    truss(p, level, -gap + 0.02, gap - 0.02, half * 0.94, z + up, 0.16, "green", 6)
    if level < 2:
        slab(p, -0.07, -0.05, 0.07, 0.05, z + up + 0.165, z + up + 0.225, "house", "stained")  # machinery and operator


def truss_bridge(p, level, route, water, half=0.10, reach=2.9, spans=((-0.75, 0.75),), high=0.24, rise=0.44, strip="steel", rail=False, curved=True):
    """High fixed bridge: steel trusses on tall piers, concrete approaches."""
    z = water + rise
    far = spans[-1][1]
    left, right = ramp(route, p, z, reach, far)
    for points in (left, right):
        roadway(p, level, points, half, rail)
        x = far + 0.38
        while x < reach - 0.5:
            bents(p, level, route, [x if points is right else -x], half, points)
            x += 0.38
    roadway(p, min(level + 1, 2), [(-far, z)] + [(x1, z) for _, x1 in spans], half, rail, 0.03)
    for x0, x1 in spans:
        truss(p, level, x0, x1, half, z, high * (1 if x1 - x0 > 1 else 0.7), strip, 8 if x1 - x0 > 1 else 6, curved)
    for x in [spans[0][0]] + [x1 for _, x1 in spans]:
        a, b, _, angle = p.base
        r = math.radians(angle)
        foot = min(route.ground(a + math.cos(r) * x, b + math.sin(r) * x), water) - 0.20
        slab(p, x - 0.045, -half - 0.02, x + 0.045, half + 0.02, foot, z - 0.05, "deck", "deck", rows=(0.3, 0.64))
        slab(p, x - 0.060, -half - 0.035, x + 0.060, half + 0.035, foot, water + 0.09, "deck", "deck", rows=(0.3, 0.64))


def suspension_bridge(p, level, route, water, half=0.095, reach=4.0):
    """Ambassador Bridge: silicon-steel towers with a pointed top, one long span, approaches on steel bents."""
    z, main, tall = water + 0.50, 1.18, 0.92
    left, right = ramp(route, p, z, reach, main + 0.72)
    for points in (left, right):
        roadway(p, level, points, half)
        x = main + 1.05
        while x < reach - 0.4:
            bents(p, level, route, [x if points is right else -x], half, points)
            x += 0.34
    n = 11 if level == 0 else 6 if level == 1 else 4
    line = [(-main - 0.72, z)] + [(-main + 2 * main * k / 4, z + 0.03 * (1 - (k / 2 - 1) ** 2)) for k in range(5)] + [(main + 0.72, z)]
    roadway(p, min(level + 1, 2), line, half, deep=0.045)
    deck = lambda x: float(np.interp(x, [q[0] for q in line], [q[1] for q in line]))
    for s in (-1, 1):
        x = s * main
        foot = min(route.ground(*route.local(p.base, x)), water) - 0.20
        slab(p, x - 0.085, -half - 0.055, x + 0.085, half + 0.055, foot, water + 0.13, "deck", "deck", rows=(0.3, 0.64))
        for y in (-half - 0.014, half + 0.014):
            p.bar((x, y * 1.12, water + 0.10), (x, y * 0.94, z + tall), 0.048, "green", 0.036, 0.034)
            if level < 2:
                p.bar((x, y * 0.94, z + tall), (x, y * 0.94, z + tall + 0.06), 0.030, "steel", width_b=0.010)
        if level < 2:
            bands = (water + 0.13, z - 0.06, z + 0.13, z + 0.36, z + 0.60, z + tall - 0.02)
            for k, (a, b) in enumerate(zip(bands, bands[1:])):
                strut(p, (x, -half - 0.01, b), (x, half + 0.01, b), 0.016, "green")
                if k != 1:
                    strut(p, (x, -half - 0.01, a), (x, half + 0.01, b), 0.011, "green")
                    strut(p, (x, half + 0.01, a), (x, -half - 0.01, b), 0.011, "green")
        slab(p, x - 0.030, -half - 0.02, x + 0.030, half + 0.02, z + tall - 0.03, z + tall + 0.02, "green", "stained")
        end = s * (main + 0.72)
        foot = route.ground(*route.local(p.base, end)) - 0.12
        slab(p, end - 0.10, -half - 0.03, end + 0.10, half + 0.03, foot, z - 0.045, "deck", "deck", rows=(0.3, 0.64))  # anchorage
    for y in (-half - 0.008, half + 0.008):
        sag = [(-main + 2 * main * k / n, z + 0.09 + (tall - 0.07) * (2 * k / n - 1) ** 2) for k in range(n + 1)]
        whole = [(-main - 0.72, z - 0.02)] + sag + [(main + 0.72, z - 0.02)]
        for a, b in zip(whole, whole[1:]):
            strut(p, (a[0], y, a[1]), (b[0], y, b[1]), 0.016, "steel")
        if level < 2:
            for x, h in sag[1:-1]:
                strut(p, (x, y, deck(x)), (x, y, h), 0.007, "steel")


# Ships

def laker(p, level, x, y, turn, strip, z, long=1.34, wide=0.205, load=True):
    """Great Lakes bulk carrier: pilothouse right on the bow, engine and funnel aft, one long deck of hatches between."""
    p.at(x, y, z, turn)
    shaped_hull(p, 2 if level == 2 else 0, long, wide, 0.088, strip, "iron", LAKER, 0.020, 0.010, (1, 3), 0.66)
    w, a, b = wide / 2, long / 2, 0.078
    bow = -a
    slab(p, -w * 0.72, bow + 0.055, w * 0.72, bow + 0.165, 0.085, 0.140, "house", "stained")       # texas
    slab(p, -w * 0.50, bow + 0.065, w * 0.50, bow + 0.135, 0.140, 0.180, "cab", "box_grey")        # pilothouse
    slab(p, -w * 0.80, a - 0.245, w * 0.80, a - 0.050, 0.080, 0.136, "house", "stained")           # quarters aft
    slab(p, -w * 0.45, a - 0.200, w * 0.45, a - 0.090, 0.136, 0.166, "house", "box_grey")
    n = 8 if level == 0 else 5
    if level < 2:
        roll(p, (0, a - 0.130, 0.160), (0, a - 0.124, 0.265), 0.028, n, "ochre", 0.025, "", around=0.5, rows=(0.2, 0.8))
        roll(p, (0, a - 0.124, 0.265), (0, a - 0.123, 0.290), 0.026, n, "dark", 0.026, around=1)
        roll(p, (0, bow + 0.150, 0.135), (0, bow + 0.150, 0.300), 0.007, 4, "ochre", 0.004)
        roll(p, (0, a - 0.255, 0.080), (0, a - 0.255, 0.290), 0.007, 4, "ochre", 0.004)
    else:
        slab(p, -0.024, a - 0.15, 0.024, a - 0.10, 0.166, 0.280, "ochre", "dark")
    y0, y1 = bow + 0.190, a - 0.270
    count = 14 if level == 0 else 7
    if level == 2:
        slab(p, -w * 0.62, y0, w * 0.62, y1, b, b + 0.014, "stained")
        return p.at()
    for k in range(count):
        c = y0 + (y1 - y0) * (k + 0.5) / count
        d = (y1 - y0) / count * 0.36
        slab(p, -w * 0.62, c - d, w * 0.62, c + d, b, b + 0.014, "stained", "box_grey" if level else None)
    if level == 0:
        c = y0 + (y1 - y0) * 0.62  # travelling crane for the hatch covers
        for s in (-1, 1):
            p.bar((s * w * 0.80, c, b), (s * w * 0.80, c, b + 0.045), 0.010, "ochre")
        p.bar((-w * 0.84, c, b + 0.045), (w * 0.84, c, b + 0.045), 0.014, "ochre", 0.016)
        for s in (-1, 1):
            slab(p, s * w * 0.62 - 0.012, a - 0.215, s * w * 0.62 + 0.012, a - 0.150, 0.138, 0.152, "house", "stained", rows=(0.66, 0.8))  # boats
            slab(p, s * w * 0.66 - 0.018, bow + 0.070, s * w * 0.66 + 0.018, bow + 0.092, 0.140, 0.158, "house", "stained", rows=(0.66, 0.8))  # bridge wings
        strut(p, (0, bow + 0.10, 0.18), (0, bow + 0.10, 0.235), 0.006, "ochre")
        strut(p, (-0.022, bow + 0.10, 0.215), (0.022, bow + 0.10, 0.215), 0.008, "house")
    p.at()


def range_light(p, level, x, y, high=0.34):
    """Leading light: white lattice beacon with a striped board."""
    p.at(x, y, 0)
    slab(p, -0.045, -0.045, 0.045, 0.045, -0.15, 0.030, "deck", rows=(0.3, 0.64))
    for s in (-1, 1):
        for t in (-1, 1):
            strut(p, (s * 0.032, t * 0.032, 0.03), (s * 0.014, t * 0.014, high), 0.009, "house")
    if level == 0:
        for k in range(3):
            a, b = 0.03 + (high - 0.03) * k / 3, 0.03 + (high - 0.03) * (k + 1) / 3
            strut(p, (-0.03, -0.03, a), (0.024, -0.024, b), 0.006, "house")
            strut(p, (0.03, 0.03, a), (-0.024, 0.024, b), 0.006, "house")
    slab(p, -0.024, -0.024, 0.024, 0.024, high, high + 0.014, "box_red", "stained")
    slab(p, -0.013, -0.013, 0.013, 0.013, high + 0.014, high + 0.044, "lamp", "dark")
    p.at()


def pier(p, level, route, s0, s1, off, top, light=None):
    """Breakwater wall along the mouth of the canal."""
    a, b = route.at(s0, off)[0], route.at(s1, off)[0]
    way = np.array(b) - a
    long = float(np.linalg.norm(way))
    p.base = (*a, top - QUAY, math.degrees(math.atan2(way[1], way[0])))
    p.at()
    w = 0.060
    for u, v in (((0, -w), (long, -w)), ((long, -w), (long, w)), ((long, w), (0, w)), ((0, w), (0, -w))):
        face_wall(p, level, u, v, -0.40)
    paving(p, [(0, -w), (long, -w), (long, w), (0, w)], "deck", -w, w)
    if light:
        x = 0.07 if light < 0 else long - 0.07
        lighthouse(p, level, x, 0, QUAY, 0.27, 0.026)
    if level == 0:
        for k in range(4):
            bollard(p, level, long * (k + 0.5) / 4, 0)


# The ground: banks with vanilla's grass and stone, and the water

def banks(route, level, step, dry=False):
    """The bed. Across: foot, waterline stones, crest, shoulder, slope, toe, edge that fades out. dry: bare
    earth with a floor, for the years of digging."""
    rows = []
    for s, lockside in route.sections(step):
        (c, n), w = route.frame(s), route.water(s, lockside)
        for side in (1, -1):
            sh = route.shore(s, side, lockside)
            crest, line = sh.crest, []
            if sh.lock:
                line = [(sh.back - 0.03, crest - 0.06, 0.310), (sh.back - 0.005, crest, 0.305), (sh.back, crest, 0.300), (sh.back + 0.05, crest, 0.292), (sh.back + 0.10, crest, 0.285)]
            else:
                line = [(o + sh.shift, z, v) for o, z, v in ((0.40, (w if sh.foot is None else sh.foot) - 0.10, 0.405), (0.56, w + 0.035, 0.360), (0.70, max(crest, w + 0.04) if crest > SEA else crest, 0.322), (0.82, crest, 0.300), (max(0.83, sh.back - sh.shift), crest, max(0.300 - (sh.back - sh.shift - 0.82) / 4.8, 0.12)))]
            last = line[-1][0]
            stand = ease(min(abs(s - route.start), abs(s - route.end)) / 1.3)  # the bank sinks into the shore at its ends
            sway = 0.16 * math.sin(s * 1.7 + 2 * side) + 0.10 * math.sin(s * 3.9 - side)  # no ruler-straight edge
            for off, share, v in ((last + 0.40, 0.42, 0.200), (last + 0.85 + sway / 2, 0.05, 0.110), (last + (1.05 if dry else 1.25) + sway, 0.0, 0.068), (last + (1.27 if dry else 1.75) + sway, 0.0, 0.025)):
                q = c + n * off * side  # the grass thins out over the last stretch, which has to lie on the ground, not in it
                g = max(route.ground(*(q + d)) for d in ((0, 0), (0.25, 0), (-0.25, 0), (0, 0.25), (0, -0.25)))
                z = g + (0.012 if v > 0.1 else 0.008) + max(crest - g, 0) * share
                line.append((off, z * stand + (g - 0.08) * (1 - stand), v))
            if dry:
                floor = max(route.ground(*(c + n * off * side)) for off in (-0.5, -0.25, 0, 0.25, 0.5)) + 0.015
                line = [(0.0, floor, 0.33), (0.38, floor, 0.40)] + [(off, max(z, floor) if off < 0.6 + sh.shift else z, v) for off, z, v in line[1:]]
                line = [(off, z, min(v, 0.30 + (v - 0.30) * 0.45)) for off, z, v in line]  # clear of the gap for the water
            rows.append((side, s, [(c + n * off * side, z, v if side > 0 else 1 - v) for off, z, v in line]))
    p, run = docks.Part(None), 4.7 if dry else 18.7
    for side in (1, -1):
        mine = [r for r in rows if r[0] == side]
        for (_, s0, a), (_, s1, b) in zip(mine, mine[1:]):
            if s1 - s0 < 1e-6:  # a step down the flight: a stone face, looking down it
                for i in range(len(a) - 1):
                    if abs(a[i][1] - b[i][1]) + abs(a[i + 1][1] - b[i + 1][1]) < 0.01:
                        continue
                    ring = [(*q[0], q[1]) for q in (a[i], a[i + 1], b[i + 1], b[i])]
                    marks = [(s0 / run + k * 0.02, (0.25 if dry else 0.5) + (q[2] / 9.35) % 0.06) for k, q in zip((0, 1, 1, 0), ring)]
                    if side > 0:  # either way it then looks over the lower part
                        ring, marks = ring[::-1], marks[::-1]
                    p.face(ring, marks)
                continue
            for i in range(len(a) - 1):
                ring = [(a, i, s0), (b, i, s1), (b, i + 1, s1), (a, i + 1, s0)]
                if side < 0:
                    ring = ring[::-1]
                x, y = np.array([r[k][0] for r, k, _ in ring]).T
                if i > 2 and x @ np.roll(y, -1) - y @ np.roll(x, -1) < 0:  # folded over inside a sharp bend
                    continue
                p.face([(*r[k][0], r[k][1]) for r, k, _ in ring], [(s / run, 1 - r[k][2]) for r, k, s in ring])
    return p


def surface(route, step):
    """The water: one strip along the canal with a step at every gate."""
    p = docks.Part(None)
    rows = []
    for s, lockside in route.sections(step, gates=True):
        (c, n), w = route.frame(s), route.water(s, lockside)
        a, b = (route.shore(s, side, lockside).wet for side in (1, -1))
        rows.append((s, [(*(c + n * o), w) for o in (a, 0, -b)]))
    for (s0, a), (s1, b) in zip(rows, rows[1:]):
        if s1 - s0 < 1e-6 and abs(a[0][2] - b[0][2]) < 1e-6:
            continue
        for i in range(2):
            u0, u1 = s0 * 0.06, s1 * 0.06 + (0.01 if s1 - s0 < 1e-6 else 0)
            p.face([a[i + 1], b[i + 1], b[i], a[i]], [(u0, i * 0.06 + 0.06), (u1, i * 0.06 + 0.06), (u1, i * 0.06), (u0, i * 0.06)])
    for row, t in ((rows[0][1], 1), (rows[-1][1], -1)):  # closed towards the lake
        a, b = row[0][:2], row[2][:2]
        ring = [(*b, SEA - 0.25), (*a, SEA - 0.25), (*a, row[0][2]), (*b, row[2][2])]
        p.face(ring[::-t], [(0, 0), (0.06, 0), (0.06, 0.02), (0, 0.02)][::-t])
    return p


# The four canals

def place(p, route, site):
    (x, y), angle = route.at(site.s)
    p.base = (x, y, site.deck - QUAY, math.degrees(angle) + (0 if site.way > 0 else 180))
    return p.at()


def lights(p, level, xs, y):
    for x in xs:
        flood(p, level, x, y)


def seaway_lock(p, level, route, site, dammed):
    """Single lock of 1959 beside an arm of the river with a dam or a powerhouse."""
    place(p, route, site)
    lock(p, level, site)
    hi = site.hi - p.base[2]
    g0, g1 = site.gates[0], site.gates[-1]
    low = site.foot - p.base[2]
    y0, y1 = -site.right.back - 0.14, -ISLE
    if dammed == "dam":
        dam(p, level, g1, y0, y1, hi, low, site.drop)
    else:
        powerhouse(p, level, g1 - 0.05, y0, y1, hi, low, site.drop)
    control_house(p, level, g0 + 0.34, 0, 0, 2)
    control_house(p, level, g1 - 0.30, 0.90, 0, 1)
    lights(p, level, (g0 - 0.1, 0.05, g1 + 0.1), 0.79)
    lights(p, level, (0.42,), 0)
    yard(p, level, route, site)


def yard(p, level, route, site):
    """Offices, workshop and vehicles on the land side of the lock."""
    back = site.left.back
    middle = (site.gates[0] + site.gates[1]) / 2
    lower = len(site.gates) - 2
    p.at()
    harbour_office(p, level, middle - 0.56, back - 0.34, middle - 0.14, back - 0.10)
    if level < 2:
        p.at()
        for k, x in enumerate((-0.50, -0.42, -0.34)):
            car(p, middle + x, back - 0.42, ("box_red", "box_blue", "box_grey")[k], 0)
        lorry_1950(p, level, middle + 0.02, 0.92, 90, "box_green", "crate")
    base = p.base  # the workshop stands one chamber further down where there is one
    p.base = (*base[:2], base[2] - lower * site.drop, base[3])
    p.at()
    x = (site.gates[-2] + site.gates[-1]) / 2 + (0.14 if lower else 0.16)
    transit_shed(p, level, x, back - 0.38, x + 0.54, back - 0.06, 0.10, 0.045)
    p.base = base
    p.at()


def twin_locks(p, level, route, site, houses=True):
    place(p, route, site)
    lock(p, level, site)
    for n, x in enumerate(site.gates):
        k = min(n, len(site.gates) - 2)
        if n == len(site.gates) // 2:
            control_tower(p, level, x + 0.36, 0, 0.30, 0.050, QUAY - k * site.drop)
            p.at()
        elif level < 2:
            control_house(p, level, x + (0.32 if n == 0 else -0.28), 0, -k * site.drop, 1)
    for k, (a, b) in enumerate(zip(site.gates, site.gates[1:])):
        for s in (-1, 1):
            p.at()
            for x in (a + 0.35, (a + b) / 2 + 0.25):
                p.at(0, 0, -k * site.drop)
                flood(p, level, x, s * 0.90)
    p.at()


def at_water(site, x):
    """Height of the water at x in the plan of a lock."""
    return (site.hi if x < site.gates[0] else site.hi - site.drop * max(sum(x > g for g in site.gates) - 1, 0)) - (site.deck - QUAY)


def props(p, level, route, name):
    """Lights, landings and ships between the locks."""
    for s, kind, side in route.props:
        w = route.water(s, 0)
        if kind == "laker":
            p.stand(route, s, 0.12 * side, w, 0)
            laker(p, level, 0, 0, 90 * side, ("hull_red", "hull", "hull_blue")[int(s) % 3], 0)
        elif kind == "coaster":
            p.stand(route, s, 0.14 * side, w, 0)
            p.base = (*p.base[:2], w - canal_kiel.WATER, p.base[3])
            motor_ship(p, level, 0, 0, 90 * side, "hull_blue" if int(s) % 2 else "hull_red")
        elif kind == "tug":
            p.stand(route, s, 0.14 * side, w, 0)
            tug(p, level, 0, 0, 90 * side)
        elif kind == "light":
            p.stand(route, s, 0.92 * side, route.shore(s, side, 0).crest - 0.02, 0)
            range_light(p, level, 0, 0)
        elif kind == "landing":  # a short quay with a shed
            p.stand(route, s, 0, w + FREE - 0.03 - QUAY, 0 if side > 0 else 180)
            for a, b in (((0.55, 0.52), (-0.55, 0.52)), ((0.55, 1.25), (0.55, 0.52)), ((-0.55, 0.52), (-0.55, 1.25)), ((-0.55, 1.25), (0.55, 1.25))):
                face_wall(p, level, b, a, -0.45)
            paving(p, [(-0.55, 0.52), (0.55, 0.52), (0.55, 0.72), (-0.55, 0.72)], "deck", 0.52, 0.72)
            paving(p, [(-0.55, 0.72), (0.55, 0.72), (0.55, 1.25), (-0.55, 1.25)], "asphalt", 0.72, 1.25, rows=(0.15, 0.95))
            transit_shed(p, level, -0.45, 0.88, 0.20, 1.18, 0.10, 0.045)
            p.at()
            if level < 2:
                quay_crane(p, level, 0.36, 0.62, 10, "ochre")
                p.at()
                lorry_1950(p, level, -0.1, 0.80, 90, "box_blue", "sacks")
                p.at()
        elif kind == "silo":
            p.stand(route, s, 0, w + FREE - 0.03 - QUAY, 0 if side > 0 else 180)
            for a, b in (((0.85, 0.52), (-0.85, 0.52)), ((0.85, 1.25), (0.85, 0.52)), ((-0.85, 0.52), (-0.85, 1.25)), ((-0.85, 1.25), (0.85, 1.25))):
                face_wall(p, level, b, a, -0.45)
            paving(p, [(-0.85, 0.52), (0.85, 0.52), (0.85, 0.72), (-0.85, 0.72)], "deck", 0.52, 0.72)
            paving(p, [(-0.85, 0.72), (0.85, 0.72), (0.85, 1.25), (-0.85, 1.25)], "asphalt", 0.72, 1.25, rows=(0.15, 0.95))
            grain_silo(p, level, -0.60, 0.15, 0.86, 1.16)
            p.at()
            plain_house(p, level, 0.36, 0.90, 0.64, 1.12)
            p.at()
        elif kind == "ore":  # steel works' ore dock
            p.stand(route, s, 0, w + FREE - 0.03 - QUAY, 0 if side > 0 else 180)
            for a, b in (((0.95, 0.52), (-0.95, 0.52)), ((0.95, 1.30), (0.95, 0.52)), ((-0.95, 0.52), (-0.95, 1.30)), ((-0.95, 1.30), (0.95, 1.30))):
                face_wall(p, level, b, a, -0.45)
            paving(p, [(-0.95, 0.52), (0.95, 0.52), (0.95, 0.70), (-0.95, 0.70)], "deck", 0.52, 0.70)
            paving(p, [(-0.95, 0.70), (0.95, 0.70), (0.95, 1.30), (-0.95, 1.30)], "asphalt", 0.70, 1.30, rows=(0.15, 0.95))
            for x, strip in ((-0.55, "coal"), (0.05, "asphalt"), (0.60, "coal")):
                heap(p, x, 1.03, 0.24, 0.15, 0.13, strip, QUAY, 9 if level == 0 else 6)
            for x in ((-0.50, 0.30) if level < 2 else (-0.1,)):
                quay_crane(p, level, x, 0.62, 8, "green", load="grab")
                p.at()
        elif kind == "pylon":
            for sd in (-1, 1):
                p.stand(route, s, 1.45 * sd, None, 0)
                pylon(p, level, 0, 0)


def build(sheet, route, level):
    p = Works(sheet)
    name = route.name
    for site in route.sites:
        if site.kind in ("dam", "power"):
            seaway_lock(p, level, route, site, site.kind)
            mid = (site.gates[0] + site.gates[-1]) / 2
            laker(p, level, mid, 0.345, 90, "hull_red" if site.kind == "dam" else "hull", at_water(site, mid))
        else:
            twin_locks(p, level, route, site)
            for k, (a, b) in enumerate(zip(site.gates, site.gates[1:])):
                mid = (a + b) / 2
                if (k + len(site.gates)) % 2 == 0:
                    laker(p, level, mid, 0.345, 90, "hull", at_water(site, mid), min(1.34, b - a - 0.20))
                else:
                    laker(p, level, mid, -0.345, -90, "hull_red", at_water(site, mid), min(1.34, b - a - 0.20))
            if site.left.back > 1.2:
                if name == "st_marys":
                    headquarters(p, level, 0.10, site.left.back - 0.28, 0)
                    transit_shed(p, level, -1.16, site.left.back - 0.44, -0.62, site.left.back - 0.10, 0.10, 0.045)
                    p.at()
                    plain_house(p, level, 0.80, site.left.back - 0.34, 1.12, site.left.back - 0.12)
                    if level < 2:
                        for k in range(7):
                            p.at()
                            car(p, -0.30 + k * 0.075 + (0.15 if k > 3 else 0), 1.14, ("box_red", "box_blue", "box_grey", "box_green")[k % 4], 0)
                        p.at()
                        lorry_1950(p, level, -0.75, 1.10, 90, "box_green", "crate")
                        p.at()
                else:
                    yard(p, level, route, site)
        p.at()
    for s, kind, angle in route.bridges:
        (x, y), _ = route.at(s)
        p.base = (x, y, 0, angle)
        p.at()
        w = route.water(s, 0)
        skew = 1 / max(abs(math.sin(math.radians(angle) - route.at(s)[1])), 0.6)  # a slanting road needs a longer span
        if kind == "lift":
            lift_bridge(p, level, route, w, reach=2.5 * skew ** 0.5, skew=skew)
        elif kind == "rail":
            truss_bridge(p, level, route, w, 0.085, 2.9, ((-1.35, -0.62), (-0.62, 0.62), (0.62, 1.35)), 0.25, 0.42, "steel", True)
        elif kind == "suspension":
            suspension_bridge(p, level, route, w)
        else:
            truss_bridge(p, level, route, w, spans=((-0.75 * skew, 0.75 * skew),), strip="green" if kind == "green" else "steel")
    for s0, s1, off, light in route.piers:
        pier(p, level, route, s0, s1, off, SEA + 0.13, light)
    props(p, level, route, name)
    p.at()
    return p


def digging(sheet, route, level):
    """The canal in the years of building: bare lock walls in scaffolds, tower cranes, spoil heaps, lorries."""
    p = Works(sheet)
    for n, site in enumerate(route.sites):
        place(p, route, site)
        lock(p, level, site, False)
        lower = len(site.gates) - 2
        for s in (1, -1):
            shore = site.left if s > 0 else site.right
            if shore.arm:
                continue
            for k, x in enumerate(site.gates[:-1]):
                p.at(0, 0, -k * site.drop)
                scaffold(p, level, x + 0.45, min(s * 0.64, s * 0.90), x + 0.95, max(s * 0.64, s * 0.90), 0.16 + 0.07 * ((k + n) % 3))
        p.at()
        scaffold(p, level, site.gates[0] + 0.22, -0.085, site.gates[0] + 0.46, 0.085, 0.30)
        if site.left.back > 1.2:
            x = (site.gates[0] + site.gates[1]) / 2
            scaffold(p, level, x - 0.56, site.left.back - 0.34, x - 0.14, site.left.back - 0.10, 0.20)
            hammerhead(p, level, x + 0.20, 1.20, 200, 0.80)
            p.at()
        hammerhead(p, level, site.gates[1] - 0.25, 0, 75 + 60 * n, 0.72)
        p.at(0, 0, -lower * site.drop)
        if site.right.arm:
            for k in range(3):  # the dam's piers stand first
                y = -0.28 - 0.28 * k
                slab(p, site.gates[-1] - 0.16, y - 0.022, site.gates[-1] + 0.20, y + 0.022, site.foot - p.base[2], QUAY - 0.10 * k, "deck", rows=(0.3, 0.64))
        p.at()
    for k, s in enumerate(np.arange(route.start + 3, route.end - 2, 6.0)):
        if any(abs(s - site.s) < site.half + 1.2 for site in route.sites):
            continue
        floor = max(route.ground(*route.at(s, off)[0]) for off in (-0.3, 0, 0.3)) + 0.015
        p.stand(route, s, 0, floor - QUAY)
        if level < 2:
            lorry_1950(p, level, 0.25, 0.10 if k % 2 else -0.12, 90 if k % 2 else -90, ("box_green", "ochre")[k % 2], "coal" if k % 3 else "crate")
            p.at()
        heap(p, -0.30, 0.22 if k % 3 else -0.20, 0.20, 0.13, 0.10, "timber", QUAY, 9 if level == 0 else 6)
        p.at()
    return p


# Files

SHADE = '''		shader = "%s"
		shader_file = "gfx/FX/pdxmesh.shader"
		additional_shader_defines = { %s }%s'''
WATER = '''
	meshsettings = {
		name = "%s"
		index = 0
		texture_diffuse = "nodiffuse.dds"
		texture_normal = "nonormal.dds"
		texture_specular = "nospec.dds"
		shader = "water_canal"
		shader_file = "gfx/FX/pdxwater.shader"
		subpass = Water
		shadow_shader = ""
	}
'''
LOCATOR = """game_object_locator={
	name="cwp_canal_%s_locator"
	clamp_to_water_level=no
	render_under_water=yes
	generated_content=no
	layer="static"
	instances={
		{
			id=1
			position={ %.6f 0.000000 %.6f }
			rotation={ 0.000000 0.000000 0.000000 1.000000 }
			scale={ 1.000000 1.000000 1.000000 }
		}
	}
}
"""


def bake(part, route, centre):
    """Heights above the ground, around the locator."""
    part.verts = [(x - centre[0], y - centre[1], z - route.ground(x, y)) for x, y, z in part.verts]
    return part


def clearance(route, centre):
    """Collision shape for the building's clear_collision_mesh_area: positions only, as in vanilla."""
    points, tris = [], []
    for s in np.arange(route.start, route.end + 0.01, 1.0):
        c, n = route.frame(s)
        for side in (1, -1):
            for z in (0.05, 1.5):
                q = c + n * side * (route.shore(s, side, 0).back + 0.45) - centre
                points.append((q[0], z, q[1]))
    for k in range(0, len(points) - 4, 4):
        a, b, c, d = k, k + 1, k + 2, k + 3
        for u, v in ((b, d), (c, a), (a, b), (d, c)):
            tris += [u, v, v + 4, u, v + 4, u + 4]
    last = len(points) - 4
    tris += [0, 2, 3, 0, 3, 1, last, last + 1, last + 3, last, last + 3, last + 2]
    return np.array(points), tris


def publish(out, name, route, parts, bank=BED):
    # STATIC_MAP_MESH is the shader's switch for snow on things that stand still; vanilla's railway bridges carry it in the same place
    files = ["%s_%s.dds" % (docks.TEXTURE, e) for e in ("diffuse", "normal", "properties")]
    grass = ["%s_%s.dds" % (bank, e) for e in ("diffuse", "normal", "properties")]
    percent = PERCENT.get(route.name, SHORT)
    shapes, settings = [], ""
    for i, (works, bed, water) in enumerate(parts):
        for label, part, textures, shader, shading in (
            ("structure", works, files, "standard", SHADE % ("standard", '"PDX_MESH_SNAP_VERTICES_TO_TERRAIN" "EMISSIVE_NIGHT" "STATIC_MAP_MESH"', "")),
            ("bed", bed, grass, "standard", SHADE % ("standard_alpha_to_coverage", '"PDX_MESH_SNAP_VERTICES_TO_TERRAIN" "COLORMAP" "SINGLESUN" "STATIC_MAP_MESH"', '\n\t\tshadow_shader = ""')),
            ("water", water, ["nodiffuse.dds", "nonormal.dds", "nospec.dds"], "standard", None)):
            shape = "LOD_%d|cwp_canal_%s_%s|cwp_canal_%s_%sShape" % (i, name, label, name, label)
            if part is None:
                continue
            obj = part.finish("%s_%s%d" % (name, label, i), 40 if label == "structure" else 80)
            shapes.append((shape, i, [obj], textures, shader))
            settings += WATER % shape if shading is None else kit.SETTING.format(shape=shape, texture=docks.TEXTURE if label == "structure" else bank, shading=shading)
    path = out / ("cwp_canal_%s.mesh" % name)
    pdxblender.export_shapes(path, shapes, percent)
    root = pdxdata.parse(path.read_bytes())
    pos, tris = clearance(route, route.centre)
    lo, hi = pos.min(0), pos.max(0)
    mesh = root.child("object").add("cwp_canal_%s_colShape" % name).set("lod", "i", [0]).add("mesh")
    mesh.set("p", "f", pos.ravel().tolist()).set("tri", "i", [int(t) for t in tris])
    mesh.set("boundingsphere", "f", [*((lo + hi) / 2).tolist(), float(np.linalg.norm(hi - lo) / 2)])
    mesh.add("aabb").set("min", "f", lo.tolist()).set("max", "f", hi.tolist())
    mesh.add("material").set("shader", "s", ["Collision"])
    path.write_bytes(pdxdata.serialise(root))
    levels = "".join("\t\tlod = { index = %d percent = %s }\n" % (i, v) for i, v in enumerate(percent) if i)
    (out / ("cwp_canal_%s.asset" % name)).write_bytes((
        '# Cold War Project: generated by tools/3d/canal_lakes.py\n\npdxmesh = {\n\tname = "cwp_canal_%s_mesh"\n\tfile = "cwp_canal_%s.mesh"\n\n'
        '\tlod_percentages = {\n%s\t}\n%s}\n\nentity = {\n\tname = "cwp_canal_%s_entity"\n\tpdxmesh = "cwp_canal_%s_mesh"\n}\n'
        % (name, name, levels, settings, name, name)).encode("utf-8"))


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else MOD / "gfx/models/buildings/canals"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = docks.paint()  # only for the places of its strips; docks.py saves the textures
    for name in extra[1:] or CANALS:
        route = Route(name)
        parts = []
        for level in range(3):
            step = (0.5, 1.0, 2.0)[level] * (2 if name == "st_lawrence" and level == 0 else 1)
            parts.append([bake(q, route, route.centre) for q in (build(sheet, route, level), banks(route, level, step), surface(route, step))])
        count = [sum(len(f) - 2 for q in trio for f in q.faces) for trio in parts]
        publish(out, name, route, parts)
        print("BUILT %s %s%s" % (name, count, "" if all(a <= b for a, b in zip(count, LIMIT[name])) else "  OVER BUDGET %s" % (LIMIT[name],)), flush=True)
        if name not in DUG:
            continue
        parts = []
        for level in range(3):
            step = (1.0, 1.0, 2.0)[level]
            parts.append([bake(q, route, route.centre) for q in (digging(sheet, route, level), banks(route, level, step, True))] + [None])
        publish(out, name + "_works", route, parts, "suezcanal_01")
        print("BUILT %s_works %s" % (name, [sum(len(f) - 2 for q in trio[:2] for f in q.faces) for trio in parts]), flush=True)
    if len(extra) < 2:
        text = "# Cold War Project: generated by tools/3d/canal_lakes.py\n" + "".join(LOCATOR % (n, *Route(n).centre) for n in CANALS)
        places = MOD / "gfx/map/map_object_data" if not extra else out
        (places / "cwp_canal_locators.txt").write_bytes(("\ufeff" + text).encode("utf-8"))


if __name__ == "__main__":
    main()
