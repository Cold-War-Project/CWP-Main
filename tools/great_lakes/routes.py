"""The courses of the Great Lakes canals on the map: centre lines, water levels and the places of locks and bridges.

Used by tools/3d/canal_lakes.py, which draws the models, and by build_trees.py. Needs numpy and Pillow. Positions are
map units from the bottom left (east, north), s is the distance along a route from its first point in routes.json.
"""
import json
import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
MOD = HERE.parents[1]
MAP_H = 3616
SEA = 1.74            # the sea's level on the map
TOP = 24.0            # height of white in heightmap.png
GRID = 0.25
STEP = 0.22           # the walls of a flight of locks step down this far behind a gate
WET = 0.56            # half width of the water
SLOPE = 1.10          # from the crest of a bank to where it fades into the land


def lock(s, kind, gates, drop, left=0.98, right=0.98, way=None, ajar=-1):
    """A set of locks with its middle at s. kind: twin (two chambers), dam or power (one chamber beside an arm of the river).
    gates: their places down the canal; left, right: land side of the works there; way: 1 if the water falls with s."""
    return SimpleNamespace(s=s, kind=kind, gates=gates, drop=drop, way=way, open=ajar,
                           left=SimpleNamespace(back=left, arm=False), right=SimpleNamespace(back=right, arm=kind != "twin"))


SINGLE, FLIGHT, LADDER = (-0.85, 0.85), (-1.50, 0.0, 1.50), (-3.60, -1.80, 0.0, 1.80, 3.60)
ACROSS = None  # a bridge square to the canal; else the direction of the road in degrees, as in the map's road network
CANALS = {
    "st_lawrence": dict(
        nudge=(0.6, 23.0, 28.0),  # to the left at first, along the bottom of the valley
        locks=(lock(22.6, "twin", LADDER, 0.40, way=-1), lock(34.5, "dam", SINGLE, 0.32, 1.62, 1.05), lock(85.0, "power", SINGLE, 0.25, 1.62, 1.05),
               lock(139.5, "twin", FLIGHT, 0.17, 1.62, way=1), lock(157.5, "dam", SINGLE, 0.20, 1.62, 1.05)),
        bridges=((40.6, "truss", 8),),  # at 92, 163.6 and 166.2 the game itself draws the bridge of its road
        piers=(),
        props=((29.0, "light", 1), (30.3, "laker", 1), (47.0, "light", 1), (50.5, "coaster", -1), (55.0, "landing", 1),
               (59.5, "laker", -1), (66.0, "light", -1), (72.0, "tug", 1), (77.0, "light", 1), (81.5, "pylon", 1), (88.5, "pylon", 1), (97.0, "light", -1),
               (102.0, "laker", 1), (108.0, "light", 1), (113.0, "silo", 1), (113.2, "coaster", 1), (119.0, "light", -1), (124.5, "laker", -1), (131.0, "light", 1), (134.5, "coaster", -1),
               (145.0, "light", 1), (148.5, "landing", -1), (148.7, "coaster", -1), (152.5, "laker", 1), (161.0, "light", -1))),
    "welland": dict(
        locks=(lock(0.3, "twin", (-1.35, 0.0, 1.35), 0.40, way=-1), lock(8.65, "twin", (-1.35, 0.0, 1.35), 0.40, 1.62, way=1)),
        bridges=((4.75, "lift", ACROSS),),
        piers=((-4.0, -2.3, 0.62, -1), (-3.7, -2.3, -0.62, None), (11.2, 13.0, 0.62, 1), (11.2, 12.7, -0.62, None)),
        props=((3.35, "silo", 1), (3.35, "coaster", 1), (5.95, "laker", -1))),
    "st_marys": dict(
        locks=(lock(11.3, "twin", (-1.0, 1.0), 0.12, 1.75, way=1, ajar=0),),
        bridges=((8.1, "rail", 90),),
        piers=((14.0, 15.6, 0.62, 1), (14.0, 15.2, -0.62, None)),
        props=((2.0, "light", 1), (3.6, "laker", 1), (5.4, "landing", 1), (6.5, "pylon", 1), (6.9, "tug", -1), (13.4, "light", -1))),
    "detroit_river": dict(
        tail=(9.3, ((-0.95, -1.15), (-1.35, -2.45), (-1.45, -5.0))),  # bends into Lake Erie, in steps from the point at 9.3
        locks=(),
        bridges=((4.9, "suspension", ACROSS),),
        piers=((-1.1, 0.5, 0.62, -1),),
        props=((1.6, "silo", 1), (1.8, "laker", 1), (3.2, "tug", -1), (8.2, "ore", -1), (8.0, "laker", -1), (10.3, "light", 1), (6.6, "coaster", 1))),
}


def smooth(points, reach):
    """The route with its pixel steps rounded off, a point every map unit; the ends stay."""
    p = np.array(points, float)
    walked = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    at = np.linspace(0, walked[-1], max(2, round(walked[-1])) * 2 + 1)
    p = np.stack([np.interp(at, walked, p[:, k]) for k in (0, 1)], 1)
    n = len(p)
    q = p.copy()
    for i in range(n):
        r = min(reach * 2, i, n - 1 - i)
        q[i] = p[i - r:i + r + 1].mean(0)
    walked = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    at = np.linspace(0, walked[-1], max(2, round(walked[-1])) + 1)
    return np.stack([np.interp(at, walked, q[:, k]) for k in (0, 1)], 1), at


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


_heights = []


def heights():
    if not _heights:
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = None
        _heights.append(np.array(Image.open(MOD / "map_data/heightmap.png")))
    return _heights[0]


class Route:
    def __init__(self, name):
        self.name = name
        plan = CANALS[name]
        route = json.loads((HERE / "routes.json").read_text())[name]
        line, at = smooth(route, 5 if len(route) > 10 else 1)
        line = np.stack([line[:, 0], MAP_H - line[:, 1]], 1)
        if "tail" in plan:
            cut, steps = plan["tail"]
            root = np.array([np.interp(cut, at, line[:, k]) for k in (0, 1)])
            line = np.concatenate([line[at < cut - 0.2], [root], root + np.array(steps)])
            at = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        ahead = 4.0  # the line goes on into the lakes at either end
        first, last = (line[0] - line[1]) / np.linalg.norm(line[0] - line[1]), (line[-1] - line[-2]) / np.linalg.norm(line[-1] - line[-2])
        line = np.concatenate([[line[0] + first * ahead], line, [line[-1] + last * ahead]])
        at = np.concatenate([[-ahead], at, [at[-1] + ahead]])
        self.s = np.arange(-ahead, at[-1] + 1e-6, GRID)
        self.line = np.stack([np.interp(self.s, at, line[:, k]) for k in (0, 1)], 1)
        for _ in range(3):  # rounds the corners left between the points
            self.line[1:-1] = (self.line[:-2] + 2 * self.line[1:-1] + self.line[2:]) / 4
        if "nudge" in plan:
            off, a, b = plan["nudge"]
            way = np.gradient(self.line, axis=0)
            way /= np.linalg.norm(way, axis=1)[:, None]
            self.line += np.stack([-way[:, 1], way[:, 0]], 1) * np.array([off * ease((b - s) / (b - a)) for s in self.s])[:, None]
        self.sites = plan["locks"]
        for site in self.sites:
            site.half = (site.gates[-1] - site.gates[0]) / 2 + 0.42
            self._straighten(site.s, site.half + 0.3)
        way = np.gradient(self.line, axis=0)
        self.way = way / np.linalg.norm(way, axis=1)[:, None]
        land = np.array([self.ground(*q) >= 1.70 for q in self.line])
        i = j = len(land) // 2
        while i > 0 and land[i - 2:i].any():  # out from the middle to the first open water
            i -= 1
        while j < len(land) - 1 and land[j + 1:j + 3].any():
            j += 1
        self.start, self.end = max(self.s[i] - 1.5, self.s[0]), min(self.s[j] + 1.5, self.s[-1])
        for site in self.sites:  # a lock may stand out in the lake
            self.start, self.end = min(self.start, site.s - site.half - 2.4), max(self.end, site.s + site.half + 2.4)
        self._levels()
        self.bridges = [(s, kind, math.degrees(self.at(s)[1]) + 90 if turn is None else turn) for s, kind, turn in plan["bridges"]]
        self.piers, self.props = plan["piers"], plan["props"]
        inside = self.line[(self.s >= self.start) & (self.s <= self.end)]
        self.centre = (inside.min(0) + inside.max(0)) / 2

    def _straighten(self, s0, half):
        """Ships pass a lock in a straight line: lays the route on a chord there and leads it back over three units."""
        a, b = self._spot(s0 - half), self._spot(s0 + half)
        d = (b - a) / np.linalg.norm(b - a)
        mid = (a + b + 2 * self._spot(s0)) / 4
        for i, s in enumerate(self.s):
            far = abs(s - s0)
            if far < half + 3:
                k = ease((far - half) / 3)
                self.line[i] = self.line[i] * k + (mid + d * (s - s0)) * (1 - k)

    def _spot(self, s):
        return np.array([np.interp(s, self.s, self.line[:, k]) for k in (0, 1)])

    def ground(self, x, y):
        """Height of the land, as the shaders read it."""
        h = heights()
        a, b = x * 2, (MAP_H - y) * 2
        j, i = int(a), int(b)
        g, f = a - j, b - i
        q = h[i:i + 2, j:j + 2].astype(float)
        return (q[0, 0] * (1 - f) * (1 - g) + q[1, 0] * f * (1 - g) + q[0, 1] * (1 - f) * g + q[1, 1] * f * g) * TOP / 65535

    def frame(self, s):
        """(middle, direction to the left bank)"""
        d = np.array([np.interp(s, self.s, self.way[:, k]) for k in (0, 1)])
        d /= np.linalg.norm(d)
        return self._spot(s), np.array([-d[1], d[0]])

    def at(self, s, off=0.0):
        """((east, north), direction of the canal in radians)"""
        c, n = self.frame(s)
        return tuple(c + n * off), math.atan2(-n[0], n[1])

    @staticmethod
    def local(base, x, y=0.0):
        """Place on the map of a point in the plan (east, north, height, degrees)."""
        r = math.radians(base[3])
        return base[0] + math.cos(r) * x - math.sin(r) * y, base[1] + math.sin(r) * x + math.cos(r) * y

    def _levels(self):
        """Water a little above the land it covers. Inside a lock it falls only at the gates; between two locks, or a lock
        and a lake, it slopes gently from the level of the one to that of the other, and over any rise on the way."""
        offs = np.arange(-1.0, 1.01, 0.25)
        land = np.array([[self.ground(*(c + n * o)) for o in offs] for c, n in map(self.frame, self.s)])
        bed = land[:, 1:8].max(1)
        for site in self.sites:
            if site.right.arm:
                near = np.abs(self.s - site.s) < site.half + 1.6
                bed[near] = land[near].max(1)
        r = 2
        top = np.array([bed[max(0, i - r):i + r + 1].max() for i in range(len(bed))])
        level = np.convolve(np.pad(top, r, "edge"), np.ones(2 * r + 1) / (2 * r + 1), "valid") + 0.045
        lake = SEA + 0.015
        marks = [(self.start, lake)]
        for site in sorted(self.sites, key=lambda q: q.s):
            x = self.s - site.s
            if site.way is None:
                near = lambda a, b: level[(x > a) & (x < b)].mean()
                site.way = 1 if near(-4, -1) >= near(1, 4) else -1
            x = x * site.way
            edges = [-site.half - 1.1, *site.gates[1:], site.half + 1.1]
            site.hi = max(max(bed[(x >= a - 0.1) & (x <= b + 0.1)].max() + 0.045, lake) + k * site.drop for k, (a, b) in enumerate(zip(edges, edges[1:])))
            site.lo = site.hi - (len(site.gates) - 1) * site.drop
            site.deck = site.hi + 0.17
            spots = [self.ground(*(c + n * o)) for c, n in map(self.frame, site.s + np.linspace(-site.half, site.half, 9)) for o in (-1, -0.5, 0, 0.5, 1)]
            site.foot = min(min(spots), site.lo - 0.10) - 0.12
            ends = (site.hi, site.lo) if site.way > 0 else (site.lo, site.hi)
            marks += [(site.s - site.half, ends[0]), (site.s + site.half, ends[1])]
        marks.append((self.end, lake))
        for (a, u), (b, v) in zip(marks[::2], marks[1::2]):
            here = (self.s >= a) & (self.s <= b)
            fall = max(0.05, abs(u - v) / (b - a))
            level[here] = np.maximum(level[here], np.maximum(u - fall * (self.s[here] - a), v - fall * (b - self.s[here])))
        level[(self.s < self.start + GRID) | (self.s > self.end - GRID)] = lake
        self.level = level

    def water(self, s, tag=0):
        if tag:
            site, pool = tag
            return site.hi - pool * site.drop
        for site in self.sites:
            if abs(abs(s - site.s) - site.half) < 1e-6:
                return site.hi if (s - site.s) * site.way < 0 else site.lo
        return float(np.interp(s, self.s, self.level))

    def sections(self, step, gates=False):
        """Places along the canal where its cross section is drawn: (s, 0), or inside a lock (s, (site, number of falls
        above it)). A place comes twice where the section jumps."""
        cuts = [(self.start, 0)]
        rows = []
        for site in sorted(self.sites, key=lambda q: q.s):
            cuts.append((site.s - site.half, site))
            cuts.append((site.s + site.half, 0))
        cuts.append((self.end, None))
        for (a, site), (b, _) in zip(cuts, cuts[1:]):
            if not site:
                if b - a > 8 and (a == self.start or b == self.end):  # finer where the banks run out into a lake
                    tip = np.arange(0, 2.6, 0.5)
                    first, last = (a, b - 2.5) if self.end == b else (a + 2.5, b)
                    n = max(1, round((last - first) / step))
                    body = [first + (last - first) * k / n for k in range(n + 1)]
                    rows += [(s, 0) for s in (body + list(last + tip[1:]) if self.end == b else list(a + tip[:-1]) + body)]
                    continue
                n = max(1, round((b - a) / step))
                rows += [(a + (b - a) * k / n, 0) for k in range(n + 1)]
                continue
            falls = [(site.s + site.way * (g if gates else g + STEP), k + 1) for k, g in enumerate(site.gates[1:] if gates else site.gates[1:-1])]
            stops = [(a, 0 if site.way > 0 else len(falls))] + sorted((s, k if site.way > 0 else k - 1) for s, k in falls) + [(b, 0)]
            for (c, k), (d, _) in zip(stops, stops[1:]):
                rows += [(c, (site, k)), (d, (site, k))]
        return rows

    def shore(self, s, side, tag=0):
        """The bank on one side (1 is left of the route): crest height, land side of the works, edge of the water."""
        if tag:
            site, pool = tag
            mine = site.left if side * site.way > 0 else site.right
            pool = min(pool, len(site.gates) - 2)
            crest = site.deck - pool * site.drop + 0.004
            return SimpleNamespace(crest=crest, back=mine.back, lock=not mine.arm, shift=mine.back - WET if mine.arm else 0.0, wet=mine.back if mine.arm else 0.59, foot=site.lo if mine.arm else None)
        crest, shift, back = float(np.interp(s, self.s, self.level)) + 0.095, 0.0, 0.82
        for site in self.sites:
            far = abs(s - site.s) - site.half
            if far < 1.6:
                mine = site.left if side * site.way > 0 else site.right
                k = ease(1 - far / 1.6)
                deck = site.deck - (0 if (s - site.s) * site.way < 0 else (len(site.gates) - 2) * site.drop) + 0.004
                crest = crest * (1 - k) + deck * k
                back = max(back, (mine.back + 0.10) * k)
                if mine.arm:
                    shift = (mine.back - WET) * k
        for end in (self.start, self.end):
            far = abs(s - end)
            if far < 2.2:
                crest = (SEA - 0.06) * (1 - ease(far / 2.2)) + crest * ease(far / 2.2)
        return SimpleNamespace(crest=crest, back=back, lock=False, shift=shift, wet=WET + shift, foot=None)
