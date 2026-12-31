"""Building sites: what stands on a plot of the map while a building is going up.

    blender --background --factory-startup -t 5 --python-exit-code 1 --python tools/3d/construction.py -- [OUT_DIR] [mesh names]

Original models of the postwar decades: steel tube scaffolds with planks, netting and ladders, a concrete frame under a
tower crane, a site yard. They use the sheet cwp_civic_01 of civic.py by its file name, so this folder has no textures
of its own; only a build outside the mod's gfx folder gets a copy, for look.py.

How the game puts a site together: gfx/map/building_config names an entity building_construction_NxN_entity for each
building, and gfx/models/zzz_clones/construction_entities.asset attaches scaffolds to that entity on a grid of half
cells. The game puts the attached entities through the states start, idle and end, which fade the mesh in and out and
raise the dust; the building itself stays hidden until end. Nothing grows, so no skeleton is needed. The entities here
have the same states and particles as vanilla's scaffolding_01_entity and scaffolding_02_entity.

The meshes snap to the terrain, which also cancels the height of vanilla's locators (0.1 to 0.35): all stand on the
ground. Small pieces reach 0.245 and large ones 0.495, so that neighbours on the grid do not run into each other.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import kit
import pdxblender
from civic import *
from models.construction_yard import cabin, tower_crane

TEXTURE = "cwp_civic_01"
LIFT = 0.075  # height of a storey and of a stage of scaffolding
FOOT = -0.10  # walls go down to here, for slopes
TUBE, BRICK = tone("silver"), tone("rust")
NET = 3 / 32 * 0.98  # the first three fields of the strip scaffold are netted


# ---------------------------------------------------------------- scaffolding

def ladder(p, a, b, wide=0.014):
    """Ladder from a up to b, leaning along the wall; level 0 only."""
    if p.level:
        return
    a, b = np.array(a, float), np.array(b, float)
    side = np.cross(b - a, (0, 0, 1.0))
    side *= wide / 2 / np.linalg.norm(side)
    for s in (-1, 1):
        bar(p, a + side * s, b + side * s, 0.0035, tone("yellow"))
    for k in range(1, 7):
        m = a + (b - a) * k / 7
        up = np.array((0, 0, 0.0016))
        for t in (-1, 1):
            skinned(p, [m - side * t - up, m + side * t - up, m + side * t + up, m - side * t + up], tone("yellow"))


def scaffold(p, a, b, lifts, bays, nets=(), deep=0.040, climb=None, rail=True):
    """Tube scaffold in front of the wall a-b (a on the left, seen from outside), its outer row deep away from it.
    nets: (first bay, bays up to 3, lowest lift, lifts) covered with netting; climb: bay with the ladders."""
    L, top = p.level, lifts * LIFT
    (c, d), (e, f) = beside(a, b, deep), beside(a, b, 0.006)
    if L == 2:  # one painted curtain, closed at its ends
        for q, r in ((a, c), (d, b)):
            upright(p, q, r, 0, top, ("scaffold", 1 / 32, 6 / 32))
        p.side(c, d, -0.02, top, "scaffold", lifts)
        return skinned(p, [(*c, top), (*d, top), (*b, top), (*a, top)], "boards")
    thick = 0.0050 if L == 0 else 0.0065
    n = bays if L == 0 else max(bays // 2, 2)
    for k in range(n + 1):
        q = along(c, d, k / n)
        bar(p, (*q, -0.03), (*q, top + (0.040 if rail else 0.005)), thick, TUBE)
    for j in range(1, lifts + 1):  # decks: outer edge, top and underside
        z = j * LIFT
        long = math.dist(a, b)
        skin = ("boards", long * 1.5, 0.13 * j)
        skinned(p, [(*c, z - 0.006), (*d, z - 0.006), (*d, z), (*c, z)], tone("wood"))
        skinned(p, [(*c, z), (*d, z), (*f, z), (*e, z)], skin)
        if L == 0:
            skinned(p, [(*e, z - 0.006), (*f, z - 0.006), (*d, z - 0.006), (*c, z - 0.006)], tone("wood"))
        for q, r in ((e, c), (f, e), (d, f)):  # ends and inner edge, which show beyond the corners of the wall
            upright(p, q, r, z - 0.006, z, tone("wood"))
        for h in (0.036, 0.018)[: 2 - L]:
            if j < lifts or rail:
                bar(p, (*c, z + h), (*d, z + h), 0.0040 if L == 0 else 0.0055, TUBE)
    for k in range(0, bays, 2) if L == 0 else (0,) if bays > 4 else ():  # braces, zigzag
        for j in range(lifts):
            u, v = (k, k + 1) if j % 2 == 0 else (k + 1, k)
            if L == 0 or j % 2 == 0:
                bar(p, (*along(c, d, u / bays), j * LIFT), (*along(c, d, v / bays), (j + 1) * LIFT), 0.0036, tone("ochre"))
    c, d = beside(c, d, 0.004)
    for first, many, low, high in nets:
        q, r = along(c, d, first / bays), along(c, d, (first + many) / bays)
        for j in range(low, low + high):
            z = j * LIFT + 0.004
            upright(p, q, r, z, z + LIFT, ("scaffold", NET * many / 3, 0.0))
            skinned(p, [(*r, z), (*q, z), (*q, z + LIFT), (*r, z + LIFT)], ("scaffold", NET * many / 3, 0.0))
    if climb is not None:
        c, d = beside(a, b, deep * 0.55)
        for j in range(lifts):
            u, v = (0.2, 0.8) if j % 2 == 0 else (0.8, 0.2)
            ladder(p, (*along(c, d, (climb + u) / bays), j * LIFT), (*along(c, d, (climb + v) / bays), (j + 1) * LIFT + 0.012))


# ---------------------------------------------------------------- what lies about

def ground(p, half, seed):
    """Trodden earth with ragged ends, in courses, because the texture is only 34 texels high."""
    rng, n = np.random.default_rng(seed), max(round(half * (12 if p.level == 0 else 6)), 2) if p.level < 2 else 2
    ends = [half * (1 - rng.uniform(0, 0.09, 2) - (0.10 if k in (0, n) else 0)) for k in range(n + 1)]
    for k in range(n):
        y, z = -half + 2 * half * k / n, -half + 2 * half * (k + 1) / n
        (a, b), (c, d) = ends[k], ends[k + 1]
        skinned(p, [(-a, y, 0), (b, y, 0), (d, z, 0), (-c, z, 0)], ("earth", 0.40 * half * n / 6, 0.37 * k, (0.02, 0.64)))


def bricks(p, x, y, turn=0, wide=0.040, deep=0.030, high=0.030):
    """Pallet of bricks."""
    if p.level == 2:
        return
    at = stand(x, y, turn, 0)
    crate(p, -wide / 2, -deep / 2, wide / 2, deep / 2, 0.005 if p.level == 0 else 0, high, ("tile", 0.06, 0.1, (0.1, 0.9)), ("tile", 0.04, 0.3, (0.1, 0.5)), at=at)
    if p.level == 0:
        crate(p, -wide / 2 - 0.002, -deep / 2 - 0.002, wide / 2 + 0.002, deep / 2 + 0.002, 0, 0.005, tone("wood"), tone("wood"), at=at)


def steel(p, x, y, turn=0, long=0.15, n=6):
    """Bundle of reinforcement bars on two sleepers."""
    if p.level == 2:
        return
    at = stand(x, y, turn, 0)
    if p.level:
        return crate(p, -long / 2, -0.014, long / 2, 0.014, 0, 0.014, BRICK, BRICK, at=at)
    for u in (-long * 0.3, long * 0.3):
        crate(p, u - 0.004, -0.022, u + 0.004, 0.022, 0, 0.006, tone("wood"), tone("wood"), at=at)
    for k in range(n):
        v, z = (-0.016 + 0.0075 * k, 0.0085) if k < 5 else (-0.012 + 0.0075 * (k - 5), 0.0145)
        s = 0.004 * (k % 3 - 1)
        bar(p, at(-long / 2 + s, v, z), at(long / 2 + s, v, z), 0.0055, BRICK)


def mixing(p, x, y, turn=0):
    """Tilting drum mixer on two wheels, its mouth to -y before the turn."""
    if p.level == 2:
        return
    at, L = stand(x, y, turn, 0), p.level
    profile = [(0, 0.0), (0, 0.016), (0.45, 0.022), (1, 0.011), (0.8, 0.0)] if L == 0 else [(0, 0.0), (0, 0.018), (1, 0.014), (0.9, 0.0)]
    spun(p, at(0, 0.018, 0.028), at(0, -0.020, 0.052), profile, (8, 5)[L], tone("orange"))
    crate(p, -0.007, 0.016, 0.007, 0.034, 0.006, 0.036, tone("yellow"), tone("yellow"), at=at)
    if L == 0:
        for s in (-1, 1):
            bar(p, at(0.024 * s, -0.016, 0), at(0.022 * s, 0.004, 0.040), 0.005, tone("yellow"))
            bar(p, at(0.024 * s, 0.022, 0.008), at(0.022 * s, 0.004, 0.040), 0.005, tone("yellow"))
            spun(p, at(0.021 * s, 0.024, 0.011), at(0.027 * s, 0.024, 0.011), [(0, 0.011), (1, 0.011), (1, 0.0)], 6, tone("tyre"))


def tubes(p, x, y, turn=0, long=0.12):
    """Scaffold tubes and boards that are not in use yet."""
    if p.level:
        return
    at = stand(x, y, turn, 0)
    crate(p, -long / 2, -0.012, long / 2, 0.010, 0, 0.012, "boards", "boards", at=at)
    for k in range(4):
        bar(p, at(-long / 2, 0.018 + 0.007 * k, 0.005), at(long / 2 + 0.006 * (k % 2), 0.018 + 0.007 * k, 0.005), 0.006, TUBE)


def hoarding(p, points, high=0.046):
    """Board fence round the site, seen from both sides."""
    if p.level == 2:
        return
    for i, (a, b) in enumerate(zip(points, points[1:])):
        for c, d in (beside(a, b, 0.0005), beside(b, a, 0.0005)):
            upright(p, c, d, -0.04, high, tone("teal" if i % 3 else "cream"))
        if p.level == 0:
            for c, d in (beside(a, b, 0.0011), beside(b, a, 0.0011)):
                upright(p, c, d, high - 0.006, high + 0.002, tone("wood"))


# ---------------------------------------------------------------- buildings that are going up

def openings(p, a, b, z, n, wide=0.026, high=0.034):
    """Holes for windows in a bare wall, with a pale lintel."""
    if p.level == 2:
        return
    long = math.dist(a, b)
    a, b = beside(a, b, 0.0012)
    for k in range(n):
        f, h = (k + 0.5) / n, wide / 2 / long
        q, r = along(a, b, f - h), along(a, b, f + h)
        upright(p, q, r, z + 0.020, z + 0.020 + high, tone("black"))
        if p.level == 0:
            q, r = beside(along(a, b, f - h * 1.35), along(a, b, f + h * 1.35), 0.001)
            upright(p, q, r, z + 0.020 + high, z + 0.026 + high, tone("stone"))


def brick_house(p, x0, y0, x1, y1, floors, bays=3, tiled=0.45):
    """Brick shell with a bare roof frame; the ridge runs along y and is tiled for the given share."""
    L, eave = p.level, floors * LIFT
    o, m, ridge = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (x0 + x1) / 2, floors * LIFT + (x1 - x0) * 0.36
    for i, a in enumerate(o):
        b = o[(i + 1) % 4]
        for k in range(floors if L == 0 else 1):  # hollow bricks: the tile strip has the right joints and colour
            low, high = (k * LIFT, (k + 1) * LIFT) if L == 0 else (0, eave)
            upright(p, a, b, FOOT if k == 0 else low, high, ("tile", math.dist(a, b) * (0.40 if L == 0 else 0.25), 0.3 * k + 0.1 * i, (0.05, 0.95)))
        for k in range(floors):
            openings(p, a, b, k * LIFT, bays - L)
            if L == 0 and k:
                upright(p, *beside(a, b, 0.001), k * LIFT - 0.005, k * LIFT + 0.002, tone("stone"))
    skinned(p, [(*q, eave) for q in o], "boards")
    for y, turn in ((y0, 1), (y1, -1)):  # gables, and their inner side
        for t in (1, -1) if L < 2 else (1,):
            tri = [(x0, y + 0.004 * (t < 0) * turn, eave), (x1, y + 0.004 * (t < 0) * turn, eave), (m, y + 0.004 * (t < 0) * turn, ridge)]
            p.face(tri[:: turn * t], [p.sheet.uv("tile", 0.35 * u, 0.95 - 0.9 * (w - eave) / (ridge - eave)) for u, _, w in tri[:: turn * t]])
    cut = y1 - (y1 - y0) * tiled if L < 2 else y0
    lip, drop = 0.014, 0.010
    for s, x in ((-1, x0), (1, x1)):
        low, high = (x + s * lip, eave - drop), (m, ridge + 0.004)
        q = [(low[0], y1 + 0.008, low[1]), (low[0], cut, low[1]), (high[0], cut, high[1]), (high[0], y1 + 0.008, high[1])]
        slope = q if s < 0 else [q[1], q[0], q[3], q[2]]
        n = 2 if L == 0 else 1
        for k in range(n):  # two courses, for finer tiles
            c, d, e, f = (np.array(v) for v in slope)
            skinned(p, [c + (f - c) * k / n, d + (e - d) * k / n, d + (e - d) * (k + 1) / n, c + (f - c) * (k + 1) / n], ("tile", (y1 - cut) * 0.30, 0.2 * k))
        if L < 2:  # the tiles from below
            skinned(p, [(u, v, w - 0.004) for u, v, w in ([q[1], q[0], q[3], q[2]] if s < 0 else q)], tone("wood"))
            n = 6 if L == 0 else 2
            for k in range(n):
                y = y0 + 0.006 + (cut - y0 - 0.006) * k / n
                bar(p, (low[0], y, low[1]), (high[0], y, high[1]), 0.0065 if L == 0 else 0.009, tone("wood"), 3)
            for f in (0.35, 0.7) if L == 0 else ():  # battens
                bar(p, (low[0] + (m - low[0]) * f, y0, low[1] + (ridge - low[1]) * f + 0.006), (low[0] + (m - low[0]) * f, cut, low[1] + (ridge - low[1]) * f + 0.006), 0.004, tone("wood"))
    if L < 2:
        bar(p, (m, y0 - 0.006, ridge), (m, cut, ridge), 0.008, tone("wood"))


def concrete_frame(p, x0, y0, x1, y1, floors, done, bays=4, stair=True):
    """Slabs on columns; the lowest storeys have their walls, the top one is only begun on the left."""
    L = p.level
    p.box(x0 + 0.008, y0 + 0.008, x1 - 0.008, y1 - 0.008, FOOT, LIFT * done, "panels", storeys=done)
    if L == 2:
        return p.box(x0 + 0.02, y0 + 0.02, x1 - 0.02, y1 - 0.02, LIFT * done, LIFT * floors, "scaffold", top="paving", storeys=max((floors - done) // 2, 1))
    xs = [x0 + 0.016 + (x1 - x0 - 0.032) * k / bays for k in range(bays + 1)]
    half = xs[bays // 2] + 0.02
    for k in range(done, floors + 1):
        z, end = LIFT * k, half if k == floors else x1
        slab(p, x0 - 0.004, y0 - 0.004, end + 0.004, y1 + 0.004, z - 0.011, z, "concrete", "paving", L == 0 or k == floors)  # bare concrete would glare in the game
    for k in range(done, floors):
        z = LIFT * k
        for i, x in enumerate(xs[:: 1 + L]):
            if k == floors - 1 and x > half:
                continue
            for y in (y0 + 0.012, y1 - 0.012):
                crate(p, x - 0.008, y - 0.008, x + 0.008, y + 0.008, z, z + LIFT - 0.011, tone("stone"))
    if stair:  # lift shaft, ahead of the floors
        crate(p, x1 - 0.17, y1 - 0.17, x1 - 0.07, y1 - 0.07, LIFT * done, LIFT * floors + 0.050, "concrete", tone("dark"))
    if L == 0:
        for i, x in enumerate(xs):  # starter bars
            z = LIFT * (floors if x < half else floors - 1)
            for y in (y0 + 0.012, y1 - 0.012):
                for s in (-0.005, 0.005):
                    bar(p, (x + s, y, z), (x + s, y, z + 0.034), 0.0034, BRICK)
        z = LIFT * (floors - 1)
        for k in range(2):  # props and shuttering for the part that is missing
            x = half + 0.03 + 0.05 * k
            bar(p, (x, y0 + 0.03, z), (x, y0 + 0.03, z + 0.055), 0.004, tone("orange"))
            bar(p, (x, y0 + 0.13, z), (x, y0 + 0.13, z + 0.055), 0.004, tone("orange"))
        crate(p, half + 0.012, y0 + 0.015, half + 0.10, y0 + 0.15, z + 0.055, z + 0.061, tone("wood"), "boards", under=tone("wood"))


# ---------------------------------------------------------------- the models

def small(p):
    """Brick house inside a scaffold: half a cell wide."""
    ground(p, 0.240, 3)
    x0, y0, x1, y1 = -0.150, -0.130, 0.150, 0.170
    brick_house(p, x0, y0, x1, y1, 3)
    d = 0.040
    scaffold(p, (x0 - d, y0), (x1 + d, y0), 3, 4, ((0, 2, 1, 1),), climb=3)
    scaffold(p, (x1, y0), (x1, y1), 3, 3, ((1, 2, 0, 2),))
    scaffold(p, (x1 + d, y1), (x0 - d, y1), 3, 4, ((0, 3, 1, 2),))
    scaffold(p, (x0, y1), (x0, y0), 3, 3, ((0, 3, 0, 2),))
    bricks(p, -0.195, -0.212)
    bricks(p, -0.145, -0.214, 6)
    mixing(p, 0.200, -0.208, -25)
    if p.level < 2:
        mound(p, 0.125, -0.212, 0.036, 0.024, 0.022, "sand", 6, seed=2)
    steel(p, 0.0, -0.215, 0, 0.12)


def front(p):
    """The strip before a large building: hut, mixer, materials, fence."""
    if p.level == 2:
        return crate(p, -0.45, -0.44, -0.27, -0.36, FOOT, 0.066, tone("ochre"), tone("silver"))
    cabin(p, -0.36, -0.40, 0, "ochre", 0.17, 0.070, 0.062)
    if p.level < 2:
        mound(p, -0.03, -0.37, 0.060, 0.045, 0.040, "sand", 7, seed=5)
        mound(p, 0.085, -0.39, 0.050, 0.040, 0.030, "gravel", 7, seed=6)
    mixing(p, 0.02, -0.29, 20)
    for k in range(4 if p.level == 0 else 2):
        bricks(p, 0.20 + 0.052 * (k % 2), -0.33 - 0.042 * (k // 2), 3 * k, high=0.030 + 0.012 * (k % 2))
    steel(p, -0.17, -0.27, 4, 0.17, 8)
    tubes(p, 0.38, -0.30, 80)
    e = 0.482
    hoarding(p, [(-0.05, -e), (-0.27, -e), (-e, -e), (-e, -0.24), (-e, 0.0)])
    hoarding(p, [(e, -0.20), (e, -e), (0.30, -e), (0.10, -e)])


def walls(p):
    """Large brick and concrete block, wrapped in scaffolding on all sides."""
    ground(p, 0.476, 7)
    front(p)
    x0, y0, x1, y1 = -0.36, -0.15, 0.36, 0.40
    concrete_frame(p, x0, y0, x1, y1, 4, 2, 5)
    d = 0.044
    scaffold(p, (x0 - d, y0), (x1 + d, y0), 4, 8, ((0, 3, 1, 2), (5, 2, 0, 2)), d, 3, False)
    scaffold(p, (x1, y0), (x1, y1), 4, 6, ((2, 3, 1, 3),), d, None, False)
    scaffold(p, (x1 + d, y1), (x0 - d, y1), 3, 8, ((0, 3, 0, 3), (3, 3, 1, 2)), d, None)
    scaffold(p, (x0, y1), (x0, y0), 4, 6, ((0, 3, 2, 2), (3, 3, 1, 2)), d, None, False)


def tower(p):
    """Concrete frame of six storeys with a tower crane beside it."""
    ground(p, 0.476, 11)
    front(p)
    x0, y0, x1, y1 = -0.40, -0.14, 0.18, 0.36
    concrete_frame(p, x0, y0, x1, y1, 6, 2)
    d = 0.044
    scaffold(p, (x0 - d, y0), (x1, y0), 5, 7, ((0, 3, 2, 3), (4, 2, 0, 2)), d, 3, False)
    scaffold(p, (x0, y1), (x0, y0), 5, 6, ((0, 3, 1, 3), (3, 3, 3, 2)), d, None, False)
    tower_crane(p, 0.36, 0.10, 0.80, 152, 0.62, 0.17, 0.80, 0.20)
    if p.level == 0:
        cabin(p, 0.36, 0.36, 0, "teal", 0.17, 0.070, 0.062)


def yard(p):
    """Open yard between the scaffolds of a very large site: huts, materials and a lorry."""
    L, e = p.level, 0.44
    ground(p, 0.434, 17)
    for z in (0.0, 0.064) if L < 2 else (0.0,):
        cabin(p, -0.32, 0.30, z, "teal" if z else "ochre", 0.20, 0.080, 0.062 if L < 2 else 0.126)
    if L == 2:
        crate(p, 0.10, 0.10, 0.34, 0.24, FOOT, 0.060, cell("panels", 4, 8), "concrete")
        return crate(p, -0.10, -0.32, 0.12, -0.18, FOOT, 0.045, "sand", "sand")
    for k in range(6 if L == 0 else 2):
        w = 1 if L == 0 else 3
        bricks(p, -0.34 + 0.056 * (k % 3) * w, 0.05 - 0.05 * (k // 3), 2 * k, 0.044 * w, high=0.034 + 0.012 * (k % 2))
    mound(p, -0.06, -0.24, 0.100, 0.075, 0.066, "sand", 8, seed=3)
    mound(p, 0.11, -0.28, 0.075, 0.060, 0.048, "gravel", 7, seed=4)
    mixing(p, -0.02, -0.10, 200)
    for k in range(3):
        crate(p, 0.10, 0.10 + 0.075 * k, 0.34, 0.16 + 0.075 * k, 0, 0.028 + 0.014 * (k % 2), cell("panels", 6 + k % 2, 8), "concrete")
    steel(p, 0.22, 0.03, 0, 0.26, 9)
    steel(p, 0.22, -0.03, 2, 0.24, 7)
    tubes(p, -0.30, -0.10, 12, 0.18)
    tubes(p, -0.30, -0.18, 4, 0.18)
    lorry(p, 0.30, -0.21, 200, 3, 3, ground=0.0)
    hoarding(p, [(-0.10, -e), (-0.27, -e), (-e, -e), (-e, -0.27), (-e, -0.10), (-e, 0.10)])
    hoarding(p, [(e, -0.05), (e, -0.25), (e, -e), (0.27, -e), (0.12, -e)])


def corner(p):
    """Half a cell of yard between small scaffolds."""
    L, e = p.level, 0.232
    ground(p, 0.226, 23)
    cabin(p, -0.10, 0.15, 0, "teal", 0.17, 0.070, 0.062)
    if L == 2:
        return crate(p, 0.04, -0.12, 0.18, 0.02, FOOT, 0.045, "tile", "tile")
    for k in range(6 if L == 0 else 2):
        bricks(p, 0.05 + 0.052 * (k % 3), 0.02 - 0.045 * (k // 3), 2 * k, high=0.030 + 0.012 * (k % 2))
    mound(p, -0.13, 0.0, 0.070, 0.055, 0.046, "sand", 7, seed=9)
    mixing(p, -0.04, -0.06, 60)
    steel(p, 0.10, -0.11, 0, 0.20, 8)
    tubes(p, 0.09, -0.17, 3, 0.18)
    tubes(p, 0.15, 0.13, 85, 0.14)
    hoarding(p, [(-0.03, -e), (-e, -e), (-e, -0.10), (-e, 0.03)])
    hoarding(p, [(e, 0.0), (e, -0.12), (e, -e), (0.10, -e)])


# mesh: (shape, triangles, size of the particles or None for a piece without any)
MODELS = {
    "cwp_scaffold_01": (small, (1200, 500, 150), "small"),
    "cwp_scaffold_02": (walls, (2600, 900, 250), "big"),
    "cwp_scaffold_03": (tower, (2600, 900, 250), "big"),
    "cwp_site_yard_01": (yard, (1200, 500, 150), None),
    "cwp_site_yard_02": (corner, (1200, 500, 150), None),
}

SHAPE = """
	meshsettings = {{
		name = "{shape}"
		index = 0
		texture_diffuse = "{texture}_diffuse.dds"
		texture_normal = "{texture}_normal.dds"
		texture_specular = "{texture}_properties.dds"
		shader = "standard"
		additional_shader_defines = {{ "PDX_MESH_SNAP_VERTICES_TO_TERRAIN" }}
		shader_file = "gfx/FX/pdxmesh.shader"
	}}
"""
# The states that the game asks for. The mesh is an attachment of its own because only attachments can fade.
SITE = """
entity = {{
	name = "{name}_entity"
	locator = {{ name = center position = {{ 0 0 0 }} rotation = {{ 0 0 0 }} }}
	default_state = "start"

	state = {{
		name = "start"
		state_time = 2
		looping = no
		event = {{ time = 0 node = "center" particle = "infrastructure/construction_begin_{size}" trigger_once = yes keep_particle = {keep} }}
		event = {{ time = 0 node = "center" entity = "{mesh}_mesh_entity" attachment_id = "{name}_attachment" life = 2 entity_fade_speed = 2 }}
		next_state = "idle"
	}}

	state = {{
		name = "idle"
		state_time = 2
		looping = no
		event = {{ time = 0 node = "center" particle = "infrastructure/construction_dust_{size}" trigger_once = yes keep_particle = yes }}
		start_event = {{ node = "center" entity = "{mesh}_mesh_entity" }}
	}}

	state = {{
		name = "end"
		state_time = {end}
		looping = no
		event = {{ time = 0 node = "center" particle = "infrastructure/construction_complete_{size}" trigger_once = yes keep_particle = {keep} }}
		event = {{ time = 0 node = "center" entity = "{mesh}_mesh_entity" attachment_id = "{name}_attachment" }}
		event = {{ time = 0.7 node = "center" remove_attachment = "{name}_attachment" entity_fade_speed = {fade} }}
	}}
}}
"""


def site(name, mesh, size):
    small = size == "small"
    return SITE.format(name=name, mesh=mesh, size=size, keep="yes" if small else "no", end=6 if small else 5, fade=4.0 if small else 8.0)


def publish(folder, name, lods, size, percent=(0.0, 10.0, 5.0)):
    files = ["%s_%s.dds" % (TEXTURE, end) for end in ("diffuse", "normal", "properties")]
    shapes = pdxblender.export_mesh(folder / (name + ".mesh"), name, lods, files, percent)
    text = "# Cold War Project: generated by tools/3d/construction.py\n\npdxmesh = {\n\tname = \"%s_mesh\"\n\tfile = \"%s.mesh\"\n\n\tlod_percentages = {\n" % (name, name)
    text += "".join("\t\tlod = { index = %d percent = %s }\n" % (i, p) for i, p in enumerate(percent) if i) + "\t}\n"
    text += "".join(SHAPE.format(shape=shape, texture=TEXTURE) for shape in shapes)
    text += "}\n\nentity = {\n\tname = \"%s_mesh_entity\"\n\tpdxmesh = \"%s_mesh\"\n}\n" % (name, name)
    if size:
        text += site(name, name, size)
    if name == "cwp_scaffold_02":  # a single house fills a whole cell too, but raises less dust
        text += site("cwp_scaffold_house", name, "small")
    (folder / (name + ".asset")).write_bytes(text.encode("utf-8"))


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    gfx = HERE.parent.parent / "gfx"
    out = Path(extra[0]).resolve() if extra else gfx / "models/buildings/cwp_construction"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint_works()
    if gfx.resolve() not in out.resolve().parents:  # two files of one name in the mod would be one too many
        sheet.save(out, TEXTURE)
    for name, (shape, limit, size) in MODELS.items():
        if not kit.wanted(name):
            continue
        levels, counts = [], []
        for level in range(3):
            p = Part(sheet, level)
            shape(p)
            levels.append(p.done())
            counts.append(sum(len(f.vertices) - 2 for o in levels[-1] for f in o.data.polygons))
        points = [v.co for o in levels[0] for v in o.data.vertices]
        publish(out, name, levels, size)
        print("BUILT %s %s x %.3f..%.3f y %.3f..%.3f top %.3f%s" % (
            name, counts, *(m(v[i] for v in points) for i in (0, 1) for m in (min, max)), max(v.z for v in points),
            "" if all(a <= b for a, b in zip(counts, limit)) else "  OVER BUDGET %s" % (limit,)), flush=True)


if __name__ == "__main__":
    main()
