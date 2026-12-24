"""Maps hang on the wall: the strips under the titles of the windows and above the journal entries.

A strip is a slice of the world in the projection of the game's map (board.py): the true coast as a thin
line lit from behind, dim land, and on it the one thing the window is about, in lamps, lines and plots.

All places are true. Coast and provinces come from the mod's map_data, borders and homelands from
common/history/states, the cities and their people from map_data/state_regions and common/history/pops.

Ground at most .20, lines .45, plots .60; only lamps are brighter. Windows show the strip at half size
and cut it: the middle 200 texels of the height always show, all 300 rarely. The middle stays quiet,
because text and a round sign of 200 texels lie on it: subjects stand left and right.

Coordinates are texels, places are (longitude, latitude). The environment variable CWP_BOARD_CACHE can
name a folder that keeps the distances to the coast between runs (ten seconds).
"""
import collections
import functools
import os
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree

import board as big
from base import AMBER, CORE, EAST, GREEN, LAMP, WEST, cones, cov, dither, facing_up, halo, lamps, line
from build import tex
from paint import Tex, box, clip, ellipse, fbm, polygon, rgb, round_box, smooth

TOP, JOURNAL = "illustrations/top_illus/top_illu_", "illustrations/journal/"
LINE = "#DFDED7"                  # a line lit from behind: white
BLUE, RED = "#7DBDE6", "#F0584C"  # lines and plots of the two sides; their lamps are WEST and EAST


# --- what the mod knows about the world ------------------------------------------------------------
@functools.lru_cache(None)
def coast():
    """Distance to the sea coast in pixels, positive at sea, and a soft mask of the lakes."""
    folder = os.environ.get("CWP_BOARD_CACHE")
    cache = Path(folder) if folder else None
    if cache and (cache / "coast.npy").exists():
        return np.load(cache / "coast.npy").astype(np.float32), np.load(cache / "lake.npy").astype(np.float32)
    rgb = np.asarray(Image.open(big.ROOT / "map_data/provinces.png").convert("RGB"), np.uint32)
    code = rgb[..., 0] << 16 | rgb[..., 1] << 8 | rgb[..., 2]
    text = (big.ROOT / "map_data/default.map").read_text("utf-8-sig")
    kind = np.zeros(1 << 24, np.uint8)
    for key, value in (("sea_starts", 1), ("lakes", 2)):
        found = re.search(key + r"\s*=\s*{([^}]*)}", text)[1]
        kind[[int(x, 16) for x in re.findall(r"x([0-9A-Fa-f]{6})", found)]] = value
    kind = kind[code]
    pad, dist = 128, np.empty((big.H, big.W), np.float32)
    for y in range(0, big.H, 452):
        a, b = max(0, y - pad), min(big.H, y + 452 + pad)
        sea = np.pad(kind[a:b] == 1, ((0, 0), (pad, pad)), "wrap")  # the world is round
        d = ndimage.distance_transform_edt(sea).astype(np.float32)
        d -= ndimage.distance_transform_edt(~sea).astype(np.float32)
        # The blur rounds the stairs that the pixels of the province map leave in the coast.
        d = ndimage.gaussian_filter(clip(d - 0.5 * np.sign(d), -pad, pad), 1.5)
        dist[y:y + 452] = d[y - a:y - a + 452, pad:-pad]
    lake = ndimage.gaussian_filter((kind == 2).astype(np.float32), 1.2)
    # Half precision with or without the cache, so that every run paints the same picture.
    dist, lake = dist.astype(np.float16), lake.astype(np.float16)
    if cache:
        cache.mkdir(parents=True, exist_ok=True)
        np.save(cache / "coast.npy", dist)
        np.save(cache / "lake.npy", lake)
    return dist.astype(np.float32), lake.astype(np.float32)


@functools.lru_cache(None)
def provinces():
    c = np.asarray(Image.open(big.ROOT / "map_data/provinces.png").convert("RGB"))
    return c[..., 0].astype(np.uint32) << 16 | c[..., 1].astype(np.uint32) << 8 | c[..., 2]


def script(folder):
    return "\n".join(p.read_text("utf-8-sig") for p in sorted((big.ROOT / folder).glob("*.txt")))


def table(groups):
    """Number of the group for every province colour, 0 for none, and the names of the numbers."""
    names, at = [""], np.zeros(1 << 24, np.uint8)
    for name, codes in groups:
        if name not in names:
            names.append(name)
        at[[int(c, 16) for c in codes]] = names.index(name)
    return at, names


@functools.lru_cache(None)
def owners():
    """The country that owns each province when the game starts."""
    found = re.findall(r"country\s*=\s*c:(\w+)\s*owned_provinces\s*=\s*{([^}]*)}", script("common/history/states"))
    return table((tag, re.findall(r"x(\w{6})", body)) for tag, body in found)


@functools.lru_cache(None)
def peoples():
    """The first people whose homeland each province is."""
    states = re.split(r"\n\ts:STATE_\w+\s*=", script("common/history/states"))[1:]
    found = [(re.search(r"add_homeland\s*=\s*cu:(\w+)", s), re.findall(r"\bx(\w{6})", s)) for s in states]
    return table((m[1], codes) for m, codes in found if m)


@functools.lru_cache(None)
def cities():
    """x, y on the flat map and people of the main city of every state region."""
    people = collections.Counter()
    for name, body in re.findall(r"\n\ts:(STATE_\w+)\s*=\s*{(.*?)\n\t}", script("common/history/pops"), re.S):
        people[name] += sum(map(int, re.findall(r"size\s*=\s*(\d+)", body)))
    part = re.split(r"^(STATE_\w+)\s*=", script("map_data/state_regions"), flags=re.M)
    city = {n: re.search(r'\bcity\s*=\s*"x(\w{6})"', body) for n, body in zip(part[1::2], part[2::2])}
    names = [n for n, m in city.items() if m and people[n]]
    at = np.zeros(1 << 24, np.uint16)
    at[[int(city[n][1], 16) for n in names]] = np.arange(1, len(names) + 1)
    k = at[provinces()[::4, ::4]]
    y, x = np.nonzero(k)
    k, n = k[y, x], len(names) + 1
    size = np.maximum(np.bincount(k, minlength=n), 1)
    x, y = (np.bincount(k, v * 4 + 2, n) / size for v in (x, y))
    seen = x > 0
    return x[seen], y[seen], np.array([0] + [people[n] for n in names])[seen]


# --- a slice of the board --------------------------------------------------------------------------
class Slice(Tex):
    """w x h texels of the board, `wide` degrees across, with the place (lon, lat) in the middle."""

    def __init__(self, w, h, lon, lat, wide, shore=0.45, land=0.115, borders=0.0):
        super().__init__(w, h, "#080808")
        self.scale = s = big.K * np.radians(wide) / w  # pixels of the flat map in a texel
        self.mx, self.my = self.flat(lon, lat)
        x0, y0 = int(self.mx - w / 2 * s) - 40, int(self.my - h / 2 * s) - 40
        self.window = (np.arange(y0, y0 + int(h * s) + 80).clip(0, big.H - 1), np.arange(x0, x0 + int(w * s) + 80) % big.W)
        self.grid = np.stack([(self.y - h / 2) * s + self.my - y0 - 0.5, (self.x - w / 2) * s + self.mx - x0 - 0.5])
        d, lake = (self.sample(f, 0.45 * s) for f in coast())
        d = self.sea = d / s
        self.dry = smooth(1, 5, -d) * smooth(0.6, 0.3, lake)
        away = np.abs(d)
        near, far = np.exp(-away / 5), np.exp(-away / 26)
        v = 0.030 + 0.075 * near + 0.030 * far + 0.045 * self.graticule() * smooth(2, 12, d)
        dry = land + (0.07 * np.exp(-away / 8) + 0.035 * far) * smooth(0.5, 4, -d)
        dry += (0.030 - dry) * smooth(0.35, 0.65, lake)
        v = np.where(d > 0, v, dry)
        self.over(big.light(v))
        if borders:
            self.over(LINE, self.rim(owners()) * borders * (d < 1))
        self.over(LINE, clip(1.3 - np.abs(d - 0.9)) * shore)

    def flat(self, lon, lat):
        lon, lat = np.radians(lon), np.radians(lat)
        return big.X0 + big.K * lon, big.Y0 - big.K * np.arcsinh(np.tan(0.8 * lat)) / 0.8

    def sample(self, field, blur=0.0, order=1):
        """A field of the flat map at every texel."""
        f = field[np.ix_(*self.window)].astype(np.float32)
        if blur > 0.3:
            f = ndimage.gaussian_filter(f, blur)
        return ndimage.map_coordinates(f, self.grid, order=order, mode="nearest")

    def lay(self, field):
        """A field that covers just the window."""
        return ndimage.map_coordinates(field.astype(np.float32), self.grid, order=1, mode="nearest")

    def ids(self, of):
        """What group (owner, people) each pixel of the window belongs to."""
        return of[0][provinces()[np.ix_(*self.window)]]

    def rim(self, of, width=1.5):
        """Thin lines between the groups, not along the coast."""
        k = self.ids(of)
        edge = np.zeros(k.shape, bool)
        edge[:, 1:] |= (k[:, 1:] != k[:, :-1]) & (k[:, 1:] > 0) & (k[:, :-1] > 0)
        edge[1:] |= (k[1:] != k[:-1]) & (k[1:] > 0) & (k[:-1] > 0)
        return self.trace(edge, width)

    def trace(self, edge, width):
        """A soft line of `width` texels along marked pixels of the window."""
        if not edge.any():
            return np.zeros(self.a.shape, np.float32)
        d = ndimage.gaussian_filter(np.minimum(ndimage.distance_transform_edt(~edge), 40), 1.4)
        d = self.lay(d) / self.scale
        return clip(width / 2 + 0.6 + 0.35 / self.scale - d)

    def graticule(self):
        s = self.scale
        step = 5 if s * self.w < 900 else 15
        x, y = (self.x[0] - self.w / 2) * s + self.mx, (self.y[:, 0] - self.h / 2) * s + self.my
        lon, lat = self.flat(np.arange(-360, 541, step), 0)[0], self.flat(0, np.arange(-60, 76, step))[1]
        line = lambda at, all_: clip(1.4 - np.abs(at[:, None] - all_).min(1) / s)
        return np.maximum(line(x, lon)[None, :], line(y, lat)[:, None]).astype(np.float32)

    def at(self, places):
        """Texels of places, on the copy of the world that is nearest to the middle."""
        p = np.asarray(places, np.float64).reshape(-1, 2)
        x, y = self.flat(p[:, 0], p[:, 1])
        x = (x - self.mx + big.W / 2) % big.W - big.W / 2
        return np.stack([x / self.scale + self.w / 2, (y - self.my) / self.scale + self.h / 2], 1)

    def track(self, *stops, great=True):
        """Texels of the way from stop to stop, along great circles."""
        way = np.concatenate([circle_line(a, b) if great else np.linspace(a, b, 40) for a, b in zip(stops, stops[1:])])
        p = self.at(way)
        turn = big.W / self.scale
        p[:, 0] = np.unwrap(p[:, 0], period=turn)
        return p

    def towns(self, least=0):
        """Texels and people of the main cities of the state regions in the picture."""
        x, y, people = cities()
        x = (x - self.mx + big.W / 2) % big.W - big.W / 2
        p = np.stack([x / self.scale + self.w / 2, (y - self.my) / self.scale + self.h / 2], 1)
        on = (np.abs(p - [self.w / 2, self.h / 2]) < [self.w / 2 + 20, self.h / 2 + 20]).all(1) & (people > least)
        return p[on], people[on]


def circle_line(a, b, n=48):
    """The shortest way between two places."""
    (lon0, lat0), (lon1, lat1) = np.radians(a), np.radians(b)
    u, v = (np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]) for lo, la in ((lon0, lat0), (lon1, lat1)))
    angle = np.arccos(np.clip(u @ v, -1, 1))
    k = np.linspace(0, 1, n)[:, None]
    p = (np.sin((1 - k) * angle) * u + np.sin(k * angle) * v) / max(np.sin(angle), 1e-9)
    return np.degrees(np.stack([np.arctan2(p[:, 1], p[:, 0]), np.arcsin(p[:, 2])], 1))


# --- lamps, lines and plots ------------------------------------------------------------------------
def ink(t, color, power, draw, ss=3):
    """Something drawn with straight lines: draw(pen, ss), all coordinates times ss."""
    im = Image.new("L", (t.w * ss, t.h * ss))
    draw(ImageDraw.Draw(im), ss)
    m = np.asarray(im, np.float32).reshape(t.h, ss, t.w, ss).mean((1, 3)) / 255
    return t.over(color, m * power)


def loud(t):
    """Journal entries show their strip at two thirds of its light, so it has to burn brighter."""
    return 1.32 if t.h < 250 else 1.0


def lit(t, points, r=3.0, color=CORE, on=1.0, halo=0.25, reach=12.0):
    """Lamps: a white core in the light of their colour. r may differ from lamp to lamp."""
    core, glow = (np.zeros(t.a.shape, np.float32) for _ in range(2))
    points = np.asarray(points, np.float64).reshape(-1, 2)
    for (px, py), pr in zip(points, np.broadcast_to(r, len(points)) * (1 + (loud(t) - 1) * 0.8)):
        far = pr + reach * 1.8
        i = (slice(max(int(py - far), 0), max(int(py + far) + 1, 0)), slice(max(int(px - far), 0), max(int(px + far) + 1, 0)))
        if t.x[i].size:
            d = np.hypot(t.x[i] - px, t.y[i] - py) - pr
            core[i] = np.maximum(core[i], clip(0.5 - d))
            glow[i] = np.maximum(glow[i], np.exp(-np.square(np.maximum(d, 0) / (reach * 0.55))))
    t.over(color, glow * halo * on * loud(t))
    white = rgb(color) * 0.35 + rgb(CORE) * 0.65 if on > 0.6 else rgb(color)
    return t.over(tuple(white), core * on)


def wire(t, curves, width=2.0, color=LINE, power=0.40, dash=None):
    """Curves of texels, unbroken or in dashes (on, off)."""
    def draw(pen, s):
        for c in curves:
            c = np.asarray(c, np.float64)
            if not dash:
                pen.line([tuple(p) for p in c * s], 255, max(1, round(width * s)), "curve")
                continue
            far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
            for a in np.arange(0, far[-1], sum(dash)):
                k = np.linspace(a, min(a + dash[0], far[-1]), 5)
                pen.line([(np.interp(q, far, c[:, 0]) * s, np.interp(q, far, c[:, 1]) * s) for q in k], 255, round(width * s))
    return ink(t, color, power, draw)


def along(curve, *shares):
    """Points and headings at shares of the length of a curve."""
    c = np.asarray(curve, np.float64)
    far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
    out = []
    for k in shares:
        p, q = (np.array([np.interp(v * far[-1], far, c[:, i]) for i in (0, 1)]) for v in (k, min(k + 0.01, 1)))
        if k > 0.99:
            q, p = p, np.array([np.interp(0.98 * far[-1], far, c[:, i]) for i in (0, 1)])
            out.append((q, np.arctan2(*(q - p)[::-1])))
        else:
            out.append((p, np.arctan2(*(q - p)[::-1])))
    return out


def darts(t, plots, size=8.0, color=LINE, power=0.60):
    """Plots under way: small arrow heads. plots: [((x, y), heading)]."""
    def draw(pen, s):
        for (x, y), a in plots:
            c, n = np.cos(a), np.sin(a)
            pen.polygon([((x + (u * c - v * n) * size) * s, (y + (u * n + v * c) * size) * s)
                         for u, v in ((1.1, 0), (-0.8, 0.72), (-0.45, 0), (-0.8, -0.72))], 255)
    return ink(t, color, power, draw)


def rings(t, x, y, radii, color=LINE, power=0.40, width=1.8, fade=0.0):
    """Circles round a place; each next one is dimmer by `fade`."""
    d = np.hypot(t.x - x, t.y - y)
    for i, r in enumerate(radii):
        t.over(color, clip(width / 2 + 0.5 - np.abs(d - r)) * power * (1 - fade) ** i)
    return t


def units(t, marks, color, power=0.62, size=(46, 30)):
    """Signs of staff maps: a box with a cross is infantry, with an ellipse armour, with both mechanised;
    the small crosses above it tell its size. marks: [(x, y, kind, crosses)]."""
    def draw(pen, s):
        a, b = size[0] / 2, size[1] / 2
        w = round(2.2 * s)
        for x, y, kind, n in marks:
            at = lambda u, v: ((x + u) * s, (y + v) * s)
            pen.rectangle([at(-a, -b), at(a, b)], None, 255, w)
            if "i" in kind:
                pen.line([at(-a, -b), at(a, b)], 255, round(1.8 * s))
                pen.line([at(-a, b), at(a, -b)], 255, round(1.8 * s))
            if "a" in kind:
                pen.ellipse([at(-a * 0.62, -b * 0.52), at(a * 0.62, b * 0.52)], None, 255, w)
            for i in range(n):
                u = (i - (n - 1) / 2) * 10
                for q in (-3.4, 3.4):
                    pen.line([at(u - 3.4, -b - 8 - q), at(u + 3.4, -b - 8 + q)], 255, round(1.8 * s))
    box = np.zeros(t.a.shape, np.float32)
    for x, y, *_ in marks:
        box = np.maximum(box, clip(1 + np.minimum(size[0] / 2 - np.abs(t.x - x), size[1] / 2 - np.abs(t.y - y))))
    t.over("#050606", box * 0.75)
    return ink(t, color, power, draw)


def thrust(t, points, width=20.0, color=LINE, power=0.50):
    """Broad hollow arrow of a staff map, along a smooth curve through points."""
    c = sweep(points)
    step = np.gradient(c, axis=0)
    side = np.stack([-step[:, 1], step[:, 0]], 1) / np.maximum(np.hypot(*step.T), 1e-6)[:, None]
    half = width * np.linspace(0.62, 0.36, len(c))[:, None]
    n = int(len(c) * 0.80)
    a, b, tip = c[n], side[n], c[-1]
    shape = [*(c - side * half)[:n], a - b * width * 0.95, tip, a + b * width * 0.95, *(c + side * half)[:n][::-1]]
    ink(t, color, 0.16, lambda pen, s: pen.polygon([tuple(q * s) for q in shape], 255))
    return ink(t, color, power, lambda pen, s: pen.line([tuple(q * s) for q in shape], 255, round(2.2 * s), "curve"))


def ends(t):
    """The finished strip. The board is a little brighter where the lamps of the ceiling reach it."""
    t.shade((1.06 - 0.16 * smooth(0, t.h, t.y)) * loud(t))
    return dither(t)


def front(t, tags, against="", gap=3.0, power=0.75):
    """The line between two camps as staff maps draw it: blue on this side, red on that of `tags`."""
    k, names = t.ids(owners()), owners()[1]
    of = lambda all_: np.isin(k, [names.index(n) for n in all_.split() if n in names])
    red = of(tags)
    d = ndimage.distance_transform_edt(~red) - ndimage.distance_transform_edt(red)
    d = t.lay(ndimage.gaussian_filter(d, 1.6)) / t.scale
    ours = np.where(red, 2, of(against) if against else k > 0)
    meet = np.zeros(k.shape, bool)
    meet[:, 1:] |= ours[:, 1:] * ours[:, :-1] == 2
    meet[1:] |= ours[1:] * ours[:-1] == 2
    near = t.lay(np.minimum(ndimage.distance_transform_edt(~meet), 60)) / t.scale if meet.any() else 99
    on = smooth(gap + 5, gap + 2, near)
    t.over("#050606", clip(gap + 1.5 - np.abs(d)) * on * 0.8)
    t.over(BLUE, clip(1.8 - np.abs(d - gap)) * on * power)
    return t.over(RED, clip(1.8 - np.abs(d + gap)) * on * power)


def sweep(points, n=40):
    """A smooth curve through points."""
    p = np.asarray(points, np.float64)
    k = np.linspace(0, len(p) - 1, n)
    return np.stack([ndimage.map_coordinates(p[:, i], [k], order=min(3, len(p) - 1), mode="nearest") for i in (0, 1)], 1)


def light_towns(t, least=0, power=0.55, r=(1.0, 3.0), color=CORE):
    """All main cities of the provinces, the bigger the brighter."""
    p, n = t.towns(least)
    size = r[0] + (r[1] - r[0]) * clip(np.sqrt(n / 2.2e7))
    return lit(t, p, size, color, power, 0.18, 9)


# --- places ----------------------------------------------------------------------------------------
WASHINGTON, NEW_YORK, LONDON, PARIS, BERLIN = (-77, 38.9), (-74, 40.7), (-0.1, 51.5), (2.3, 48.9), (13.4, 52.5)
MOSCOW, WARSAW, PRAGUE, BUDAPEST, SOFIA = (37.6, 55.8), (21, 52.2), (14.4, 50.1), (19.1, 47.5), (23.3, 42.7)
ROME, MADRID, ANKARA, OSLO, CAIRO = (12.5, 41.9), (-3.7, 40.4), (32.9, 39.9), (10.7, 59.9), (31.2, 30)
OTTAWA, REYKJAVIK, LISBON, BUCHAREST, BONN = (-75.7, 45.4), (-21.9, 64.1), (-9.1, 38.7), (26.1, 44.4), (7.1, 50.7)
DELHI, PEKING, TOKYO, HAVANA, SINGAPORE = (77.2, 28.6), (116.4, 39.9), (139.7, 35.7), (-82.4, 23.1), (103.8, 1.3)


# --- the windows -----------------------------------------------------------------------------------
NATO = [LONDON, PARIS, BONN, ROME, ANKARA, OSLO, LISBON, REYKJAVIK]
PACT = [WARSAW, PRAGUE, BUDAPEST, SOFIA, BUCHAREST, BERLIN]


def atlantic(w, h, lit_west=CORE, line=LINE, lat=48.5):
    """Great circles between the capitals: the picture of the diplomats."""
    t = Slice(w, h, -22, lat, 124)
    wire(t, [t.track(WASHINGTON, c) for c in NATO + [MADRID]], 1.8, line, 0.42, (11, 7))
    wire(t, [t.track(MOSCOW, c) for c in PACT], 1.8, LINE, 0.42, (4, 5))
    lit(t, t.at(NATO + [MADRID]), 3.2, lit_west)
    lit(t, t.at(PACT), 3.2)
    lit(t, t.at([WASHINGTON]), 5.0, lit_west)
    lit(t, t.at([MOSCOW]), 5.0)
    return ends(t)


@tex(TOP + "diplomacy.dds")
def diplomacy(w, h, name):
    return atlantic(w, h)


EASTERN = "DDR POL CZH HUN ROM BUL ALB RUS MGL"


@tex(TOP + "army.dds")
def army(w, h, name):
    """Central Europe: armies on both sides of the line."""
    t = Slice(w, h, 11.5, 51.2, 34, borders=0.17)
    front(t, EASTERN)
    place = lambda marks: [(*t.at([m[:2]])[0], *m[2:]) for m in marks]
    units(t, place([(8.7, 53.0, "a", 3), (8.2, 51.6, "ia", 3), (8.6, 50.2, "a", 3), (10.1, 48.9, "ia", 3), (5.0, 52.3, "i", 3),
                    (4.6, 50.2, "a", 3), (6.3, 48.8, "i", 3)]), BLUE)
    units(t, place([(13.3, 53.3, "ia", 4), (13.6, 51.9, "a", 4), (13.9, 50.6, "ia", 4), (15.4, 49.4, "a", 4), (17.2, 52.7, "a", 4),
                    (18.0, 51.0, "i", 4), (21.4, 52.4, "a", 4), (21.6, 50.4, "i", 4)]), RED)
    return ends(t)


@tex(TOP + "fronts.dds", size=(948, 300))
def fronts(w, h, name):
    """Korea: the 38th parallel, the line across the peninsula and the thrusts that moved it."""
    t = Slice(w, h, 128.0, 37.8, 24)
    wire(t, [t.at([(123.8, 38), (130.4, 38)])], 1.6, LINE, 0.36, (9, 7))
    line = sweep(t.at([(125.9, 37.55), (126.7, 37.95), (127.2, 38.3), (127.9, 38.3), (128.5, 38.75)]))
    for side, color in ((-3.2, RED), (3.2, BLUE)):
        wire(t, [line + [side * 0.4, side]], 3.0, color, 0.80)
    go = lambda *p: t.at(p)
    thrust(t, go((125.6, 41.2), (126.2, 40.1), (126.5, 38.9)), 20, RED)
    thrust(t, go((129.2, 41.2), (127.9, 40.2), (127.6, 39.0)), 20, RED)
    thrust(t, go((129.0, 35.3), (128.0, 36.2), (127.4, 37.5)), 20, BLUE)
    thrust(t, go((122.9, 35.9), (124.3, 36.9), (126.2, 37.3)), 20, BLUE)
    return ends(t)


def ship(t, plots, color, kind="friend", size=9.0, power=0.75):
    """Plots of a naval table: a ring for our ships, a hook that opens upwards for submarines that are not ours,
    both with a dot and a line that shows course and speed. plots: [((x, y), heading, speed)]."""
    def draw(pen, s):
        w = round(2.2 * s)
        for (x, y), a, v in plots:
            at = lambda u, q: ((x + u) * s, (y + q) * s)
            if kind == "friend":
                pen.ellipse([at(-size, -size), at(size, size)], None, 255, w)
            else:
                pen.line([at(-size, -size * 0.6), at(0, size), at(size, -size * 0.6)], 255, w, "curve")
            pen.ellipse([at(-1.9, -1.9), at(1.9, 1.9)], 255)
            pen.line([at(0, 0), at(np.cos(a) * v, np.sin(a) * v)], 255, round(1.9 * s))
    return ink(t, color, power, draw)


@tex(TOP + "navy.dds")
def navy(w, h, name):
    """The gap between Greenland, Iceland and Scotland: listening lines, submarines that try to pass, and the hunters."""
    t = Slice(w, h, -20, 62.6, 56)
    listen = [t.track((-34, 66.2), (-28.5, 65.2), (-24.6, 65.4)), t.track((-14.5, 64.2), (-9, 62.4), (-7, 61.9)),
              t.track((-6.2, 61.6), (-3, 60.6), (-1.4, 60.4))]
    wire(t, listen, 2.6, LINE, 0.55, (2.6, 6))
    boats = [t.track((8, 67), (-2, 65.4), (-10, 62.0), (-20, 59.4)), t.track((2, 68), (-22, 67.4), (-31, 64.2), (-38, 60.6)),
             t.track((6, 63.6), (-4, 61.7), (-9, 58.4))]
    boats = [sweep(b[::24], 60) for b in boats]
    wire(t, boats, 1.8, RED, 0.50, (7, 6))
    x, y = t.at([(-8.3, 59.6)])[0]
    rings(t, x, y, (26, 52, 78), BLUE, 0.42, 1.8, 0.25)
    ship(t, [((x, y), -0.7, 24), ((x - 62, y - 24), -0.5, 24), ((x + 20, y + 60), -0.9, 24)], BLUE)
    ship(t, [(tuple(t.at([(-39.5, 62.7)])[0]), 0.35, 26), (tuple(t.at([(-43.5, 58.9)])[0]), 0.0, 26)], BLUE)
    for b, k in zip(boats, (0.46, 0.80, 0.55)):
        (p, a), = along(b, k)
        ship(t, [(tuple(p), a, 24)], RED, "foe", 9, 0.9)
    return ends(t)


@tex(TOP + "navy_2.dds")
def navy_2(w, h, name):
    """The island chains of the Pacific and the plot of a carrier group: the carrier inside the ring of its escorts."""
    t = Slice(w, h, 170, 16, 100)
    way = sweep(t.at([(-158, 21), (178, 24.5), (152, 20.5)]))
    wire(t, [way], 1.8, BLUE, 0.45, (9, 7))
    (p, a), = along(way, 1.0)
    rings(t, *p, (34, 74), BLUE, 0.38, 1.8, 0.35)
    c, n = np.cos(a), np.sin(a)
    deck = [(-20, -6), (13, -6), (21, -2), (21, 4), (4, 6), (-20, 6)]
    ink(t, BLUE, 0.9, lambda pen, s: pen.line([((p[0] + u * c - v * n) * s, (p[1] + u * n + v * c) * s) for u, v in deck + deck[:2]],
                                              255, round(2.4 * s), "curve"))
    around = [p + np.array([np.cos(a + q), np.sin(a + q)]) * 34 for q in (0, 1.25, 2.5, 3.8, 5.0)]
    ship(t, [(tuple(q), a, 13) for q in around], BLUE, size=5.0)
    wire(t, [t.at([(147, 19.8), (139, 21.6), (129.5, 25.6)])], 1.8, BLUE, 0.30, (3, 6))
    lit(t, t.at([(-157.9, 21.3), (144.8, 13.5), (127.8, 26.4), (121, 14.6)]), 3.2)
    return ends(t)


LANES = [  # way points of the shipping lanes
    [(-74, 40.6), (-50, 41), (-10, 49.3), (1.5, 50.8), (4.2, 51.9)],
    [(-95, 29.2), (-85, 25), (-81, 24), (-79.5, 27), (-74.5, 35.5), (-50, 41)],
    [(-50, 41), (-9.5, 36), (-5.5, 36), (3, 37.8), (10.5, 38), (15, 36), (25, 33.8), (32.5, 31.3)],
    [(32.5, 31.3), (34, 27.5), (38.5, 20), (43.2, 12.6), (45, 12.4), (52, 13.6), (79.8, 5.6), (95, 6.2), (100, 3.2), (103.8, 1.2),
     (110, 8), (119, 20), (128, 29), (139.8, 34.9)],
    [(52, 13.6), (60, 21), (60.3, 24.5), (56.6, 26.4), (50.5, 27)],
    [(60, 21), (54, 8), (46, -5), (42, -14), (38, -25), (31, -32), (20, -36), (18.2, -34.2), (5, -8), (-18.5, 11), (-18.5, 20),
     (-10.5, 43), (-6, 48.8), (1.5, 50.8)],
    [(-43.2, -23.2), (-34, -10), (-18.5, 20)], [(31, -32), (79.8, 5.6)],
    [(-74, 40.6), (-74, 23), (-75, 18), (-79.7, 9.4), (-82, 6.5), (-107, 19), (-118, 30), (-123, 37.8), (-160, 47), (150, 40), (139.8, 34.9)],
    [(-82, 6.5), (-157.9, 21.1), (139.8, 34.9)], [(-123, 37.8), (-157.9, 21.1), (170, 0), (155, -25), (151.6, -33.9)]]
PORTS = [(-74, 40.6), (-95, 29.2), (-79.7, 9.4), (-5.5, 36), (4.2, 51.9), (32.5, 31.3), (45, 12.4), (18.2, -34.2), (-43.2, -23.2),
         (50.5, 27), (79.8, 6.4), (103.8, 1.2), (139.8, 34.9), (-123, 37.8), (151.6, -33.9), (-157.9, 21.1), (121.6, 31.2), (72.8, 19)]


@tex(TOP + "market.dds")
def market(w, h, name):
    """The shipping lanes of the world with the ships on them."""
    t = Slice(w, h, 5, 24, 262)
    lanes = [t.track(*q) for q in LANES]
    wire(t, lanes, 1.6, LINE, 0.34)
    r = np.random.default_rng(8)
    darts(t, [along(q, k)[0] for q in lanes for k in np.arange(r.uniform(0.02, 0.1), 0.98, 46 / np.hypot(*np.diff(q, axis=0).T).sum())],
          6.5, AMBER, 0.75)
    lit(t, t.at(PORTS), 3.6)
    return ends(t)


@tex(TOP + "searoutes.dds")
def searoutes(w, h, name):
    """From Suez to Malacca: every lane goes through a strait, and every strait has its gate."""
    t = Slice(w, h, 66, 16.5, 118)
    lanes = [t.track(*q) for q in LANES[2:5]]
    wire(t, lanes, 2.0, LINE, 0.42, (10, 6))
    darts(t, [p for q in lanes for p in along(q, 0.18, 0.36, 0.52, 0.66, 0.83)], 7.5, LINE, 0.6)
    for (x, y), a in zip(t.at([(32.5, 30.2), (43.3, 12.6), (56.5, 26.4), (101.4, 2.6)]), (1.2, 0.9, 2.6, 0.7)):
        n = np.array([-np.sin(a), np.cos(a)])
        for side in (-1, 1):
            q = np.array([x, y]) + n * side * 13
            wire(t, [[q - [np.cos(a) * 9, np.sin(a) * 9], q + [np.cos(a) * 9, np.sin(a) * 9]]], 3.0, AMBER, 0.8)
        lit(t, [(x, y)], 3.4, AMBER)
    return ends(t)


@tex(TOP + "budget.dds")
def budget(w, h, name):
    """Stacks of coins as on a statistics chart: what comes in stands left, what goes out right."""
    t = Tex(w, h, "#0B0B0B")
    foot, step, half = 236, 9.0, 20
    t.over(LINE, clip(1.3 - np.abs((t.y - foot) % 45 - 0.5)) * (t.y < foot - 5) * 0.045)
    # The windows of army and navy lay their strip over this one, and its middle is translucent: keep to the ends.
    left, right = (6, 9, 8, 13, 17), (16, 12, 14, 9, 6)
    stacks = [(40 + i * 46, n, GREEN) for i, n in enumerate(left)] + [(w - 40 - (4 - i) * 46, n, RED) for i, n in enumerate(right)]
    for x, n, color in stacks:
        i = (slice(None), slice(int(x - 40), int(x + 40)))
        dx, y = (t.x[i] - x) / half, t.y[i]
        bow = 6.5 * np.sqrt(clip(1 - dx * dx))
        on = np.abs(dx) < 1
        rim = np.zeros(y.shape, np.float32)
        for k in range(n):  # the front rim of every coin, from the lowest to the highest
            rim = np.maximum(rim, clip(1.5 - np.abs(y - (foot - k * step + bow - 6.5))) * on)
        top = foot - n * step
        lid = np.abs(np.hypot(dx, (y - top) / 6.5) - 1) * 6.5
        body = on * (y > top) * (y < foot + bow - 6.5)
        side = clip(1.4 - np.abs(np.abs(t.x[i] - x) - half)) * (y > top) * (y < foot - 6)
        lay = np.zeros(t.a.shape, np.float32)
        for mask, c, a in ((body, LINE, 0.055), (np.maximum(rim * 0.75, side * 0.55), LINE, 0.34),
                           (clip(1 - np.hypot(dx, (y - top) / 6.5) + 0.5), color, 0.30), (clip(1.7 - lid), color, 0.75)):
            lay[:] = 0
            lay[i] = mask
            t.over(c, lay * a)
    t.over(LINE, clip(1.3 - np.abs(t.y - foot - 8)) * smooth(330, 480, np.abs(t.x - w / 2) + 200) * 0.4)
    return ends(t)


@tex(TOP + "companies.dds")
def companies(w, h, name):
    """From one city to many: a head office, its regional offices and their branches."""
    t = Slice(w, h, -96.5, 38.2, 64)
    tree = {(-74, 40.7): [(-87.6, 41.9), (-84.4, 33.7), (-71, 42.4), (-79.9, 40.4), (-77, 38.9)],
            (-87.6, 41.9): [(-93.3, 44.9), (-94.6, 39.1), (-90.2, 38.6), (-83, 42.3)],
            (-94.6, 39.1): [(-105, 39.7), (-97.5, 35.5), (-96, 41.3)],
            (-105, 39.7): [(-111.9, 40.8), (-106.7, 35.1), (-104.8, 41.1)],
            (-111.9, 40.8): [(-122.4, 37.8), (-122.7, 45.5), (-119.8, 39.5), (-115.1, 36.2)], (-115.1, 36.2): [(-118.2, 34.1), (-112, 33.5)],
            (-84.4, 33.7): [(-90, 35.1), (-81.7, 30.3), (-90.1, 30), (-80, 32.8)], (-90, 35.1): [(-96.8, 32.8), (-92.3, 34.7)],
            (-96.8, 32.8): [(-95.4, 29.8), (-98.5, 29.4), (-106.4, 31.8)]}
    for (a, bs), n in zip(tree.items(), (3.0, 2.4, 2.0, 2.0, 1.8, 1.8, 2.4, 2.0, 1.8)):
        wire(t, [t.at([a, b]) for b in bs], n, LINE, 0.42)
    lit(t, t.at([b for bs in tree.values() for b in bs]), 3.0)
    lit(t, t.at(list(tree)), 4.0)
    x, y = t.at([NEW_YORK])[0]
    rings(t, x, y, (17, 27), AMBER, 0.55, 2.2, 0.35)
    return ends(lit(t, [(x, y)], 7.0, AMBER))


def night(t, seed=5, power=1.0, color=LAMP):
    """Cities as an airman sees them: a bright middle, suburbs that thin out, small towns between."""
    r = np.random.default_rng(seed)
    p, n = t.towns()
    dots = np.zeros(t.a.shape, np.float32)

    def scatter(xy, value):
        x, y = np.rint(xy).astype(int).T
        ok = (x >= 0) & (x < t.w) & (y >= 0) & (y < t.h)
        ok[ok] &= t.dry[y[ok], x[ok]] > 0.5
        np.add.at(dots, (y[ok], x[ok]), np.broadcast_to(value, len(xy))[ok])
    for (x, y), m in zip(p, n):
        k = np.sqrt(m / 4e6)
        for count, wide, value in ((44 * k, 2.2 + 2.0 * k, 1.0), (26 * k, 8 + 5 * k, 0.55), (7 * k, 30 / t.scale, 0.55)):
            scatter([x, y] + r.normal(0, wide, (int(count) + 1, 2)), value * r.uniform(0.4, 1.3, int(count) + 1))
    t.over(color, clip(ndimage.gaussian_filter(dots, 6) * 2.2) * 0.42 * power)
    t.over(color, clip(ndimage.gaussian_filter(dots, 2) * 1.5) * 0.45 * power)
    return t.over(CORE, clip(ndimage.gaussian_filter(dots, 0.8) * 1.7) * power)


@tex(TOP + "population.dds")
def population(w, h, name):
    """The cities by night, as many lamps as the mod has people there in 1946."""
    t = Slice(w, h, 14, 48.6, 52, shore=0.36)
    return ends(night(t))


@tex(TOP + "food_security.dds")
def food_security(w, h, name):
    """Fields, and the ways on which the grain goes to the ports and out to sea."""
    t = Slice(w, h, 33, 48, 40)
    r = np.random.default_rng(3)
    seeds = np.stack([r.uniform(0, w, 420), r.uniform(0, h, 420)], 1)
    far, who = cKDTree(seeds).query(np.stack([t.x.ravel(), t.y.ravel()], 1), 2)
    turn = r.choice([0.2, 0.2 + np.pi / 2, 0.75], 420)[who[:, 0]].reshape(h, w)
    furrow = 0.5 + 0.5 * np.cos((t.x * np.cos(turn) + t.y * np.sin(turn)) * 2 * np.pi / 9)
    inside = smooth(1.5, 4, (far[:, 1] - far[:, 0]).reshape(h, w)) * t.dry
    tall = r.uniform(0.3, 1.0, 420)[who[:, 0]].reshape(h, w)
    t.over(AMBER, furrow * inside * tall * 0.13)
    odessa, rostov, novo = (30.7, 46.5), (39.7, 47.2), (37.8, 44.7)
    ways = [t.track(c, odessa) for c in ((26, 49.5), (30.5, 50.4), (34.5, 49.6), (28.8, 47))] + [t.track(c, rostov) for c in ((36.2, 50), (44.5, 48.7), (45, 51.5))]
    ways += [t.track(rostov, (37.5, 46.5), (36.6, 45.1), (35, 43.5), (29.2, 41.3)), t.track(odessa, (30, 44), (29.2, 41.3), (26.2, 40), (24.8, 37))]
    wire(t, ways, 2.2, AMBER, 0.55, (10, 7))
    light_towns(t, 0, 0.8)
    return ends(lit(t, t.at([odessa, rostov, novo, (29.1, 41.1)]), 4.5, AMBER))


@tex(TOP + "cultures.dds")
def cultures(w, h, name):
    """Homelands, each with its own hatching. They pay no attention to the borders of the states."""
    t = Slice(w, h, 21.5, 46.4, 40)
    k = t.ids(peoples())
    push = [(fbm(k.shape[1], k.shape[0], 70, s, 3) - 0.5) * 60 for s in (4, 5)]  # so that they don't end at a district line
    y, x = np.mgrid[:k.shape[0], :k.shape[1]]
    far = np.where(k > 0, 0, 1)
    near = ndimage.distance_transform_edt(far, return_distances=False, return_indices=True)
    k = k[near[0], near[1]][(y + push[0]).astype(int).clip(0, k.shape[0] - 1), (x + push[1]).astype(int).clip(0, k.shape[1] - 1)]
    here = k[np.rint(t.grid[0]).astype(int), np.rint(t.grid[1]).astype(int)]
    dry = t.dry
    for n, i in enumerate(np.unique(here)):
        own = ndimage.gaussian_filter((here == i).astype(np.float32), 1.2)
        a, pitch = n * 2.399, (7, 10, 14)[n % 3]
        lines = clip(1.3 - np.abs((t.x * np.cos(a) + t.y * np.sin(a)) % pitch - pitch / 2))
        t.over(LINE, lines * dry * smooth(0.45, 0.75, own) * (0.16, 0.22, 0.30)[n % 3])
        t.over("#0A0A0A", clip(1 - np.abs(own - 0.5) * 3.2) * dry * 0.55)
    t.over(LINE, t.rim(owners(), 2.0) * dry * 0.42)
    return ends(t)


def spread(t, step, seed=2, push=0.15):
    """Points all over the land, at about equal distances."""
    r = np.random.default_rng(seed)
    x, y = np.meshgrid(np.arange(0, t.w, step), np.arange(0, t.h, step * 0.88))
    x = x + (np.arange(len(y)) % 2)[:, None] * step / 2
    p = np.stack([x.ravel(), y.ravel()], 1) + r.normal(0, step * push, (x.size, 2))
    p = p.clip(0, [t.w - 1, t.h - 1])
    return p[t.dry[p[:, 1].astype(int), p[:, 0].astype(int)] > 0.95]


@tex(TOP + "famine.dds")
def famine(w, h, name):
    """The lamps of a whole region have gone out."""
    t = Slice(w, h, 88, 24.5, 78)
    r = np.random.default_rng(6)
    p = spread(t, 27, 6, 0.22)
    size = r.choice([2.0, 2.6, 3.8], len(p), p=[0.5, 0.35, 0.15])
    out = np.hypot((p[:, 0] - w * 0.50) / 330, (p[:, 1] - h * 0.55) / 230) + r.normal(0, 0.09, len(p))
    lit(t, p[out >= 1], size[out >= 1])
    for (x, y), q in zip(p[out < 1], size[out < 1]):
        t.over(LINE, clip(1.2 - np.abs(np.hypot(t.x - x, t.y - y) - q - 0.6)) * 0.30)
    some = (out < 1) & (r.random(len(p)) < 0.16)
    return ends(lit(t, p[some], size[some] * 0.8, RED, 0.60, 0.14))


@tex(TOP + "political_movement.dds")
def political_movement(w, h, name):
    """The seats of a parliament; one block has risen, where the window has no lines of text."""
    t = Tex(w, h, "#0B0B0B")
    seats, block = [], []
    for row in range(8):
        rx, ry = 250 + row * 40, 88 + row * 20.5
        a = np.linspace(0, np.pi, 721)
        x, y = w / 2 - rx * np.cos(a), 262 - ry * np.sin(a)
        far = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
        n = int(far[-1] / 19)
        for q in np.interp(np.linspace(0, far[-1], n), far, a):
            part = q / np.pi * 7
            if min(part % 1, 1 - part % 1) * (rx + ry) / 2 * np.pi / 7 < 9 and 0.4 < part < 6.6:
                continue  # an aisle
            (block if 2 <= part < 3 else seats).append((w / 2 - rx * np.cos(q), 262 - ry * np.sin(q)))
    lit(t, seats, 4.0, LINE, 0.26, 0.0)
    lit(t, block, 5.0, AMBER, 0.85, 0.25, 10)
    return ends(t)


@tex(TOP + "revolutionary_movement.dds")
def revolutionary_movement(w, h, name):
    """An island catches fire from two of its cities."""
    t = Slice(w, h, -75.2, 21.1, 19, borders=0.2)
    r = np.random.default_rng(2)
    p = spread(t, 17)
    fires = t.at([(-76.6, 20.25), (-79.9, 22.3)])
    heat = np.min([np.hypot(*(p - f).T) / s for f, s in zip(fires, (165, 95))], 0) + r.normal(0, 0.16, len(p))
    cuba = (p[:, 0] > 215) & (p[:, 0] < 880) & (p[:, 1] > 40)
    lit(t, p[(heat >= 1) | ~cuba], 1.8, CORE, 0.42, 0.08, 7)
    on = (heat < 1) & cuba
    lit(t, p[on], 3.3 - 1.2 * clip(heat[on]), EAST, 1.0, 0.38, 13)
    return ends(lit(t, fires, 6.0, EAST, 1.0, 0.5, 20))


def lobby(w, h, good):
    """A line between two capitals, or what is left of it."""
    t = Slice(w, h, 18.7, 53.2, 50, borders=0.12)
    way = t.track(LONDON, MOSCOW)
    color = GREEN if good else EAST
    a, b = way[0], way[-1]
    if good:
        wire(t, [way], 7.0, color, 0.10)
        wire(t, [way], 3.0, "#BFEFD0", 0.80)
    else:
        n = len(way)
        for q in (way[: int(n * 0.30)], way[int(n * 0.72):]):
            wire(t, [q], 3.0, RED, 0.65)
        wire(t, [way[int(n * 0.30): int(n * 0.72) + 1]], 1.8, RED, 0.28, (3, 14))
        for q in (way[int(n * 0.30) - 1], way[int(n * 0.72)]):
            wire(t, [q + np.array([(-9, -9), (9, 9)]), q + np.array([(-9, 9), (9, -9)])], 2.6, RED, 0.85)
    for x, y in (a, b):
        rings(t, x, y, (15,), color, 0.55, 2.0)
    return ends(lit(t, [a, b], 7.0, color, 1.0, 0.4, 16))


@tex(TOP + "lobby_pro.dds")
def lobby_pro(w, h, name):
    return lobby(w, h, True)


@tex(TOP + "lobby_anti.dds")
def lobby_anti(w, h, name):
    return lobby(w, h, False)


# --- the journal -----------------------------------------------------------------------------------
JE = JOURNAL + "je_group_illu_"


@tex(JOURNAL + "game_obj_illu_economic_dominance.dds")
def western_bloc(w, h, name):
    return atlantic(w, h, WEST, BLUE)


def belt(w, h, lat=52, wide=262):
    """The board of the film: bombers and missiles on their way across the north."""
    t = Slice(w, h, 6, lat, wide)
    bases = [(-117.6, 47.6), (-96, 41.2), (-68.5, 46.9), (-68.7, 73.5), (-1.2, 51.6), (-147, 64.7), (127.8, 26.4), (-106.6, 35), (-5.7, 33.5),
             (139.3, 35.7), (35.4, 37), (-52.7, 47.6)]
    goals = [MOSCOW, (30.3, 59.9), (33, 69), (60.6, 56.8), (83, 55), (104.3, 52.3), (131.9, 43.1), (64, 45.9), (30.5, 50.4), PEKING, (49.1, 55.8),
             (73.4, 55), (150.8, 59.6), (44.5, 48.7)]
    runs = [(0, 2), (2, 1), (4, 0), (4, 8), (5, 12), (6, 6), (9, 5), (10, 13), (8, 8), (3, 3), (11, 10), (5, 4)]
    tracks = [t.track(bases[a], goals[b]) for a, b in runs]
    wire(t, tracks, 1.7, LINE, 0.40, (8, 6))
    darts(t, [along(q, k)[0] for q, k in zip(tracks, (0.45, 0.62, 0.5, 0.7, 0.55, 0.5, 0.45, 0.5, 0.42, 0.55, 0.66, 0.3))], 8, CORE, 0.85)
    lit(t, t.at(bases), 4.0, WEST, 1.0, 0.35)
    return ends(lit(t, t.at(goals), 4.0, EAST, 1.0, 0.35))


@tex(JE + "great_game.dds", JOURNAL + "game_obj_illu_the_great_game.dds")
def cold_war(w, h, name):
    return belt(w, h)


SOUTH = [(-17.4, 14.7), (-7.6, 33.6), (3, 36.8), (10.2, 36.8), (13.2, 32.9), CAIRO, (32.5, 15.6), (38.7, 9), (-0.2, 5.6), (3.4, 6.5), (15.3, -4.3),
         (36.8, -1.3), (39.3, -6.8), (28.3, -15.4), (44.4, 33.3), (36.3, 33.5), (51.4, 35.7), (46.7, 24.7), (67, 24.9), DELHI, (72.8, 19), (88.4, 22.6),
         (79.9, 6.9), (96.2, 16.8), (100.5, 13.8), (106.7, 10.8), (105.8, 21), (106.8, -6.2), (121, 14.6), (85.3, 27.7), (69.2, 34.5), (101.7, 3.1),
         (-66.9, 10.5), (-74.1, 4.6), (-79.5, 9), HAVANA, (-13.7, 9.5), (45.3, 2), (112.7, -7.3)]


@tex(JE + "international_situations.dds")
def international(w, h, name):
    """The countries that became states after 1945, from Africa to the Indies."""
    t = Slice(w, h, 47, 15, 168, borders=0.20)
    light_towns(t, 0, 0.34, (1.0, 1.8))
    lit(t, t.at(SOUTH), 4.0)
    return ends(t)


@tex(JOURNAL + "game_obj_illu_egalitarian_society.dds")
def non_aligned(w, h, name):
    """Belgrade, Cairo, Accra, Delhi, Jakarta: the road that belongs to neither camp."""
    t = Slice(w, h, 52, 18, 134, borders=0.18)
    five = [(20.5, 44.8), CAIRO, (-0.2, 5.6), DELHI, (107.6, -6.9)]
    lit(t, t.at(SOUTH), 2.8, CORE, 0.6, 0.2)
    wire(t, [t.track(five[a], five[b]) for a, b in ((0, 1), (1, 2), (1, 3), (3, 4), (0, 3), (2, 4), (0, 2))], 2.0, AMBER, 0.45, (10, 7))
    return ends(lit(t, t.at(five), 5.5, AMBER, 1.0, 0.35, 15))


@tex(JE + "socialism.dds", JOURNAL + "game_obj_illu_hegemony.dds")
def eastern_bloc(w, h, name):
    """Everything is wired to Moscow."""
    t = Slice(w, h, 72, 49, 132, borders=0.13)
    allies = PACT + [PEKING, (106.9, 47.9), (125.8, 39), (105.8, 21), (19.8, 41.3), (44.5, 40.2), (69.3, 41.3), (131.9, 43.1), (82.9, 55), (104.3, 52.3)]
    wire(t, [t.track(MOSCOW, c) for c in allies], 1.8, RED, 0.50, (10, 7))
    lit(t, t.at(allies), 3.8, EAST, 1.0, 0.35)
    return ends(lit(t, t.at([MOSCOW]), 7.0, EAST, 1.0, 0.45, 18))


@tex(JE + "foreign_affairs.dds")
def foreign_affairs(w, h, name):
    """Lines between the capitals of the world."""
    t = Slice(w, h, 18, 41, 224)
    towns = [WASHINGTON, LONDON, PARIS, MOSCOW, CAIRO, DELHI, PEKING, TOKYO, HAVANA, (-99.1, 19.4), ANKARA, SINGAPORE, ROME, MADRID, (51.4, 35.7), OTTAWA,
             (-66.9, 10.5), (127, 37.6), (-17.4, 14.7), (38.7, 9)]
    pairs = [(0, 1), (0, 2), (0, 8), (0, 9), (0, 3), (3, 6), (3, 5), (3, 10), (1, 5), (6, 7), (2, 4), (4, 14), (5, 11), (7, 11), (0, 13), (0, 16), (12, 3),
             (13, 18), (4, 19), (0, 15), (6, 17)]
    wire(t, [t.track(towns[a], towns[b]) for a, b in pairs], 1.7, LINE, 0.42, (10, 6))
    return ends(lit(t, t.at(towns), 4.2))


@tex(JE + "crises.dds")
def crises(w, h, name):
    """The quarantine of October 1962: a pulse on the map, a line of ships, and those that sail towards it."""
    t = Slice(w, h, -68.2, 22.4, 58, borders=0.15)
    x, y = t.at([(-82.6, 22.6)])[0]
    rings(t, x, y, (22, 48, 78, 112, 150), RED, 0.62, 2.2, 0.24)
    lit(t, [(x, y)], 7.0, EAST, 1.0, 0.5, 20)
    cx, cy = t.at([(-74.2, 20.2)])[0]
    guard = [(cx + 178 * np.cos(a), cy + 178 * np.sin(a)) for a in np.linspace(-1.1, 0.75, 40)]
    wire(t, [guard], 2.2, BLUE, 0.50, (9, 6))
    ship(t, [(guard[i], -0.2, 0.01) for i in (2, 12, 22, 32)], BLUE, size=8)
    sail = [t.track(a, b) for a, b in (((-41, 28.5), (-62, 24.4)), ((-42, 25.0), (-61, 22.5)), ((-40.5, 20.6), (-60, 20.4)), ((-43, 17.8), (-61, 18.6)))]
    wire(t, sail, 1.8, RED, 0.45, (8, 6))
    darts(t, [along(q, k)[0] for q, k in zip(sail, (0.55, 0.92, 0.66, 0.4))], 11, RED, 0.95)
    return ends(t)


@tex(JE + "technology.dds")
def technology(w, h, name):
    """The tracks of a satellite, orbit after orbit a little further west."""
    t = Slice(w, h, 10, 18, 300, shore=0.36)
    lon = np.linspace(-190, 210, 500)
    for n, (east, power) in enumerate(((0, 0.60), (-24, 0.34), (-48, 0.22), (-72, 0.14))):
        lat = 18 + 24 * np.sin(np.radians((lon - east) * 1.07 - 40))
        c = np.stack([(lon - 10) * w / 300 + w / 2, t.flat(0, lat)[1]], 1)
        c[:, 1] = (c[:, 1] - t.my) / t.scale + h / 2
        wire(t, [c], 2.0 if n else 2.4, WEST if n else BLUE, power, None if n < 1 else (7, 6))
        if not n:
            for k in (0.23, 0.80):
                (p, _), = along(c, k)
                rings(t, *p, (16, 30), BLUE, 0.45, 1.8, 0.4)
                lit(t, [p], 5.0, WEST, 1.0, 0.4)
    lit(t, t.at([(63.3, 45.9), (-80.6, 28.5)]), 4.0, AMBER)
    return ends(t)


@tex(JE + "internal_affairs.dds")
def internal_affairs(w, h, name):
    """A capital by night: streets, avenues, a river with its bridges."""
    t = Tex(w, h, "#0A0A0A")
    r = np.random.default_rng(12)
    u = (t.x - 500) * np.cos(0.16) + (t.y - 100) * np.sin(0.16)
    v = (t.y - 100) * np.cos(0.16) - (t.x - 500) * np.sin(0.16)
    river = np.abs(t.y - (118 + 46 * np.sin(t.x / 170 + 0.8) - 0.10 * (t.x - 554))) - 17
    streets = np.zeros((h, w), np.float32)
    lamps = np.zeros((h, w), np.float32)
    for axis, other in ((u, v), (v, u)):
        lines = np.cumsum(r.choice([17, 20, 23, 30], 90)) - 960.0
        for n, at in enumerate(lines):
            wide = n % 6 == 0
            d = np.abs(axis - at)
            streets = np.maximum(streets, clip((2.4 if wide else 1.1) - d) * (0.24 if wide else 0.09))
            step = 8.0 if wide else 11.0
            on = np.abs((other + 3.7 * n) % step - step / 2)
            bright = 0.8 if wide else r.choice([0.16, 0.26, 0.38])
            lamps = np.maximum(lamps, clip((2.1 if wide else 1.5) - np.hypot(d, on)) * bright)
    ring = np.abs(np.hypot((t.x - 330) / 1.25, t.y - 92) - 118)
    a = np.arctan2(t.y - 92, (t.x - 330) / 1.25)
    streets = np.maximum(streets, clip(2.6 - ring) * 0.32)
    lamps = np.maximum(lamps, clip(2.2 - np.hypot(ring, np.abs((a * 118) % 9 - 4.5))))
    dry = smooth(0, 5, river)
    bridge = np.maximum.reduce([clip(2.6 - np.abs(t.x + (t.y - 100) * 0.2 - q)) for q in (176, 402, 742, 905)])
    dark = 0.35 + 0.65 * smooth(0.42, 0.56, fbm(w, h, 150, 21, 3))  # not every quarter is lit as well
    t.over(LINE, np.maximum(streets * dry, bridge * 0.35 * (1 - dry)))
    t.over("#050708", smooth(2, -3, river) * (1 - bridge) * 0.85)
    t.over(LINE, clip(1.2 - np.abs(river)) * 0.22)
    glow = np.maximum(lamps * dry * dark, bridge * (1 - dry) * (np.abs(t.y % 8 - 4) < 1.6))
    t.over(LAMP, clip(ndimage.gaussian_filter(glow, 6) * 1.5) * 0.22)
    return ends(t.over(CORE, glow * 0.80))


@tex(JE + "expeditions.dds")
def expeditions(w, h, name):
    """Contour lines of a mountain range and the way of a climb from camp to camp."""
    t = Tex(w, h, "#0B0B0B")
    high = fbm(w + 200, h + 200, 230, 33, 4, gain=0.42)[60:60 + h, 40:40 + w]
    peak = lambda x, y, s, k: k * np.exp(-np.hypot((t.x - x) / s, (t.y - y) / s * 1.15))
    high = high * 0.75 + peak(800, 84, 200, 0.62) + peak(255, 120, 150, 0.42)
    slope = np.maximum(np.hypot(*np.gradient(high)), 1e-5)
    for step, power, width in ((0.022, 0.15, 1.5), (0.11, 0.34, 1.9)):
        off = np.abs((high / step + 0.5) % 1 - 0.5) * step / slope
        t.over(LINE, clip(width / 2 + 0.5 - off) * power)
    way = sweep([(120, 176), (246, 160), (360, 176), (474, 150), (600, 160), (690, 146), (742, 112), (800, 84)], 120)
    wire(t, [way], 2.4, AMBER, 0.75, (10, 7))
    lit(t, [p for p, _ in along(way, 0.0, 0.2, 0.36, 0.7, 0.85)], 4.0, AMBER)
    return ends(lit(t, [(800, 84)], 6.0))


@tex(JE + "historical_content.dds")
def europe(w, h, name):
    """Europe with its borders and capitals."""
    t = Slice(w, h, 15, 49.4, 54, borders=0.34)
    light_towns(t, 1.5e6, 0.32, (1.2, 2.0))
    lit(t, t.at(NATO + PACT + [MADRID, (4.4, 50.8), (4.9, 52.4), (12.6, 55.7), (18.1, 59.3), (16.4, 48.2), (7.4, 46.9), (20.5, 44.8), (23.7, 38), (30.5, 50.4),
                               (27.6, 53.9), (24.1, 56.9), (-6.3, 53.3)]), 4.2)
    return ends(t)


@tex(JE + "objectives.dds")
def objectives(w, h, name):
    """Three marks on the map, one for each camp."""
    t = Slice(w, h, 16, 43, 270)
    for place, color in ((WASHINGTON, BLUE), (MOSCOW, RED), (DELHI, AMBER)):
        x, y = t.at([place])[0]
        for k, size in ((0.85, 20), (0.35, 31)):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    q = np.array([x + sx * size, y + sy * size])
                    wire(t, [[q - [sx * 11, 0], q, q - [0, sy * 11]]], 2.6, color, k)
        lit(t, [(x, y)], 6.0, color)
    return ends(t)


CAPITALS = [OTTAWA, MADRID, PEKING, (-99.1, 19.4), (-77, -12), (-70.7, -33.4), (-58.4, -34.6), (-43.2, -22.9), (-56.2, -34.9), (-68.1, -16.5),
            (16.4, 48.2), (18.1, 59.3), (24.9, 60.2), (20.5, 44.8), (23.7, 38), (12.6, 55.7), (4.9, 52.4), (28.2, -25.7), (106.9, 47.9),
            (118.8, 32.1), (127, 37.6), (149.1, -35.3), (174.8, -41.3), (47.5, -18.9), (-90.5, 14.6), (-69.9, 18.5), (-78.5, -0.2)]


@tex(JOURNAL + "top_illu_journal_entries.dds", JE + "tutorial.dds", JOURNAL + "game_obj_illu_tutorial.dds")
def the_world(w, h, name):
    """The board as it hangs on the wall, with a lamp for every capital. Most journal entries show this one."""
    t = Slice(w, h, 12, 26, 300, borders=0.12)
    great = [WASHINGTON, LONDON, PARIS, MOSCOW, PEKING, DELHI, TOKYO]
    lit(t, t.at(NATO + PACT + SOUTH + CAPITALS), 2.0, CORE, 0.85, 0.20)
    return ends(lit(t, t.at(great), 3.6))


# Slices for the groups that belong to one country. The country stands left or right of the round sign.
# place in the middle, degrees across, borders, cities in lamps, lines: colour, stops
LANDS = {
    ("german_unification",): (23, 52.9, 48, 0.32, [BERLIN, MOSCOW, LONDON], [(RED, MOSCOW, BERLIN), (BLUE, LONDON, BERLIN), (BLUE, PARIS, BERLIN),
                                                                              (BLUE, WASHINGTON, BERLIN)]),
    ("poland",): (6.8, 52.1, 44, 0.32, [WARSAW, (18.6, 54.4), (19.9, 50.1), (16.9, 52.4), (17, 51.1)], [(RED, (27.5, 53.9), WARSAW), (BLUE, LONDON, WARSAW)]),
    ("iberia", "spa_economic_regeneration"): (10.7, 40.2, 52, 0.26, [MADRID, (2.2, 41.4), LISBON, (-2.9, 43.3), (-6, 37.4)],
                                              [(LINE, MADRID, (2.2, 41.4)), (LINE, MADRID, LISBON), (LINE, MADRID, (-2.9, 43.3)), (LINE, MADRID, (-6, 37.4))]),
    ("british_india",): (106, 20.5, 122, 0.32, [DELHI, (67, 24.9), (72.8, 19), (88.4, 22.6), (80.3, 13.1), (90.4, 23.7), (74.3, 31.5)], []),
    ("qing",): (78, 34, 122, 0.28, [PEKING, (118.8, 32.1), (109.5, 36.6), (121.5, 31.2), (113.3, 23.1), (123.4, 41.8), (106.5, 29.6)], []),
    ("meiji_restoration",): (116, 37.4, 80, 0.18, [TOKYO, (135.5, 34.7), (130.4, 33.6), (141.4, 43.1), (132.5, 34.4), (140.9, 38.3)],
                             [(LINE, (130.4, 33.6), (132.5, 34.4), (135.5, 34.7), (136.9, 35.2), TOKYO, (140.9, 38.3), (140.7, 40.8))]),
    ("brazil", "brazil_pedro"): (-11, -13.5, 140, 0.26, [(-47.9, -15.8), (-43.2, -22.9), (-46.6, -23.6), (-38.5, -13), (-34.9, -8), (-60, -3.1), (-51.2, -30)],
                                 [(LINE, (-47.9, -15.8), c) for c in ((-43.2, -22.9), (-46.6, -23.6), (-38.5, -13), (-34.9, -8), (-60, -3.1), (-51.2, -30), (-48.5, -1.4))]),
    ("manifest_destiny", "american_civil_war"): (-96.5, 38.2, 68, 0.2, [NEW_YORK, WASHINGTON, (-87.6, 41.9), (-118.2, 34.1), (-122.4, 37.8), (-84.4, 33.7), (-96.8, 32.8), (-105, 39.7),
                                                                       (-71, 42.4), (-80, 32.8), (-90.2, 38.6)], [(LINE, NEW_YORK, (-87.6, 41.9), (-96, 41.3), (-111.9, 40.8), (-122.4, 37.8)),
                                                                       (LINE, WASHINGTON, (-84.4, 33.7), (-96.8, 32.8), (-106.4, 31.8), (-118.2, 34.1))]),
    ("france_expansion",): (52, 32, 150, 0.26, [(3, 36.8), (10.2, 36.8), (-7.6, 33.6), (105.8, 21), (106.7, 10.8), (-17.4, 14.7), PARIS, (43.1, 11.6)],
                            [(BLUE, (3, 36.8), (43.1, 11.6), (106.7, 10.8)), (BLUE, (3, 36.8), (-7.6, 33.6), (-17.4, 14.7))]),
    ("france_divided_monarchies",): (18.5, 47, 60, 0.26, [PARIS, (5.4, 43.3), (4.8, 45.8), (-0.6, 44.8), (3.1, 50.6), (7.8, 48.6), (-1.6, 47.2)],
                                     [(LINE, PARIS, c) for c in ((5.4, 43.3), (-0.6, 44.8), (3.1, 50.6), (7.8, 48.6), (-1.6, 47.2))]),
    ("russia_expansion",): (86, 54, 112, 0.2, [MOSCOW, (49.1, 55.8), (60.6, 56.8), (73.4, 55), (82.9, 55), (92.9, 56), (104.3, 52.3), (113.5, 52), (135.1, 48.5), (131.9, 43.1), (69.3, 41.3)],
                            [(RED, MOSCOW, (49.1, 55.8), (60.6, 56.8), (73.4, 55), (82.9, 55), (92.9, 56), (104.3, 52.3), (113.5, 52), (127.5, 50.3), (135.1, 48.5), (131.9, 43.1)),
                             (RED, (49.1, 55.8), (55, 51.8), (69.3, 41.3))]),
    ("russia_great_reformer", "tsarpoints"): (51.5, 55.3, 58, 0.2, [MOSCOW, (30.3, 59.9), (44, 56.3), (49.1, 55.8), (44.5, 48.7), (30.5, 50.4), (39.7, 47.2), (60.6, 56.8), (50.2, 53.2), (36.2, 50)],
                                              [(RED, MOSCOW, c) for c in ((30.3, 59.9), (44, 56.3), (50.2, 53.2), (44.5, 48.7), (30.5, 50.4), (36.2, 50), (40.5, 64.5), (32, 54.8), (40, 59.2))]),
    ("tanzimat",): (45, 38.6, 46, 0.32, [(29, 41), ANKARA, (27.1, 38.4), (35.3, 37), (41.3, 39.9), (51.4, 35.7), (44.4, 33.3), (49.9, 40.4), (44.8, 41.7)],
                    [(AMBER, (29, 41), ANKARA, (41.3, 39.9)), (AMBER, ANKARA, (35.3, 37))]),
}


@tex(*(JE + f"{k}.dds" for names in LANDS for k in names))
def land(w, h, name):
    key = name[len(JE):-4]
    lon, lat, wide, borders, towns, lines = next(v for names, v in LANDS.items() if key in names)
    t = Slice(w, h, lon, lat, wide, borders=borders)
    light_towns(t, 0, 0.30, (1.0, 1.9))
    if key == "qing":
        front(t, "PRC", "ROC", 2.6, 0.85)
    for color, *stops in lines:
        wire(t, [t.track(*stops)], 2.0, color, 0.50, None if color == LINE else (10, 7))
    lit(t, t.at(towns), 4.2)
    if key == "german_unification":
        x, y = t.at([BERLIN])[0]
        rings(t, x, y, (15, 25), AMBER, 0.7, 2.2, 0.4)
    return ends(lit(t, t.at(towns[:1]), 6.0, AMBER if key == "german_unification" else CORE))


# --- large quiet pictures behind lists -------------------------------------------------------------
@tex("illustrations/tech_tree/illustration_tech_production.dds")
def tech_production(w, h, name):
    """Behind the technology tree, a third as strong as painted: power lines between the cities."""
    t = Slice(w, h, 14, 49, 62, shore=0.30, land=0.08)
    p, _ = t.towns(2e6)
    far = np.hypot(p[:, None, 0] - p[None, :, 0], p[:, None, 1] - p[None, :, 1])
    near = np.argsort(far, 1)[:, 1:4]
    wire(t, [[p[a], p[b]] for a in range(len(p)) for b in near[a] if far[a, b] < 150], 1.6, LINE, 0.16)
    return ends(lit(t, p, 2.6, CORE, 0.5, 0.10))


@tex("illustrations/tech_tree/illustration_tech_military.dds")
def tech_military(w, h, name):
    """The rings of an early warning radar over the northern Atlantic."""
    t = Slice(w, h, -28, 60, 88, shore=0.30, land=0.08)
    for place, radii in (((-53, 66.6), (90, 180, 270, 360, 450)), ((-1, 54.4), (80, 160, 240, 320))):
        x, y = t.at([place])[0]
        rings(t, x, y, radii, LINE, 0.18, 1.8, 0.12)
        turn = np.degrees(np.arctan2(t.y - y, t.x - x)) % 360
        far = np.hypot(t.x - x, t.y - y) / radii[-1]
        t.over(LINE, smooth(285, 340, turn) * (turn < 340) * smooth(1, 0.97, far) * 0.055)
        lit(t, [(x, y)], 4.0, CORE, 0.5, 0.1)
    return ends(t)


@tex("illustrations/tech_tree/illustration_tech_society.dds")
def tech_society(w, h, name):
    """The cities of the world."""
    t = Slice(w, h, 20, 24, 300, shore=0.30, land=0.08)
    p, n = t.towns(3e6)
    return ends(lit(t, p, 1.6 + 2.0 * clip(np.sqrt(n / 3e7)), CORE, 0.5, 0.10))


@tex("navy/bg_illu_naval_combat.dds")
def naval_combat(w, h, name):
    """The plotting table after the battle: two courses, the rings of the range finder, crosses where ships went down."""
    t = Tex(w, h, "#0A0A0A")
    for at, size in ((t.x - w / 2, 138.5), (t.y - h / 2, 138.5)):
        t.over(LINE, clip(1.4 - np.abs((at + size / 2) % size - size / 2)) * 0.05)
    x, y = w / 2, h / 2
    rings(t, x, y, (110, 220, 330, 440), LINE, 0.16, 1.8, 0.12)
    turn = np.degrees(np.arctan2(t.y - y, t.x - x))
    for step, long in ((10, 10), (30, 20)):
        off = np.abs((turn + step / 2) % step - step / 2) * np.pi / 180 * 440
        far = np.hypot(t.x - x, t.y - y)
        t.over(LINE, clip(1.4 - off) * (far > 440) * (far < 440 + long) * 0.24)
    for side, color in ((-1, BLUE), (1, RED)):
        for k in (0, 1, 2):
            way = sweep([(x + side * (520 - k * 20), y - 260 + k * 130), (x + side * (330 - k * 10), y - 150 + k * 110), (x + side * (150 + k * 20), y + 10 + k * 100),
                         (x + side * (250 + k * 30), y + 230 + k * 60)])
            wire(t, [way], 2.0, color, 0.36, (10, 7))
            (p, a), = along(way, 0.62 + 0.1 * k)
            if k == 1:
                for q in (-9, 9):
                    wire(t, [[p + [-9, q], p + [9, -q]]], 3.0, color, 0.75)
            else:
                ship(t, [(tuple(p), a, 24)], color, size=9)
    return ends(t)


@tex(*(f"icons/acceptance_icons/bg_illu_acceptance_t{i}.dds" for i in range(1, 6)))
def acceptance(w, h, name):
    """A crowd from above, one lamp a head. From tier to tier the group in the middle gets more light,
    and the fence round it falls."""
    tier = int(name[-5])
    t = Tex(w, h)
    x, y = np.meshgrid(np.arange(20, w, 27.0), np.arange(16, h, 24.0))
    r = np.random.default_rng(9)
    p = np.stack([(x + (np.arange(len(y)) % 2)[:, None] * 13.5).ravel(), y.ravel()], 1) + r.normal(0, 2.6, (x.size, 2))
    d = np.hypot((p[:, 0] - w / 2) / 1.5, p[:, 1] - h / 2)
    them, gap = d < 150, tier < 5
    lit(t, p[(d > 172) if gap else ~them], 4.0, LINE, 0.22, 0.0)
    lit(t, p[them], 4.0, AMBER if tier < 5 else LINE, (0.08, 0.13, 0.19, 0.25, 0.22)[tier - 1], 0.0)
    fence = np.abs(np.hypot((t.x - w / 2) / 1.5, t.y - h / 2) - 161)
    turn = np.degrees(np.arctan2(t.y - h / 2, (t.x - w / 2) / 1.5)) % 12
    t.over(RED, clip((1.6, 1.4, 1.2, 1.0, 0)[tier - 1] - fence) * (turn < (12, 8, 4, 2, 0)[tier - 1]) * 0.42)
    return t.cut(smooth(0, 110, t.y) * smooth(h, h - 110, t.y) * smooth(0, 60, t.x) * smooth(w, w - 60, t.x))


@tex("illustrations/military_panel/army_illu.dds", "illustrations/military_panel/marine_illu.dds")
def unit_type(w, h, name):
    """Behind a list of units, a fifth as strong as painted: the sign of the arm; waves carry the marines."""
    t = Tex(w, h, "#0A0A0A")
    units(t, [(w / 2, h * 0.42, "i", 3)], CORE, 0.95, (150, 96))
    if "marine" in name:
        x = np.linspace(w / 2 - 75, w / 2 + 75, 60)
        wire(t, [np.stack([x, h * 0.42 + 74 + k * 18 + 5 * np.sin((x - x[0]) / 150 * 6 * np.pi)], 1) for k in (0, 1)], 3.0, CORE, 0.9)
    return ends(t)


# --- the end of the game ----------------------------------------------------------------------------------
@tex("game_over_screen/game_over_illustration.dds", size=(1920, 1080))
def empty_room(w, h, name):
    """The session is over: the chairs are empty and the ring of lamps goes out, from the left to the right.
    Half of vanilla's size is enough for a picture that fills the screen and is dark and soft."""
    t = Tex(w, h, "#060606")
    t.over("#1B1C1B", smooth(600, 1080, t.y) * smooth(1500, 300, np.abs(t.x - 1150)) * 0.75)  # floor
    board = Slice(1300, 430, 16, 32, 330, shore=0.40)
    light_towns(board, 0, 0.35, (0.6, 1.8))
    i = (slice(118, 548), slice(310, 1610))
    seen = 0.42 + 0.5 * smooth(500, 1500, t.x[i])
    t.c[i] = np.minimum(board.c * seen[..., None], 1)
    wall = box(t.x, t.y, 310, 118, 1610, 548)
    t.over("#000000", 0.8 * smooth(-46, 0, wall) * (wall < 0))
    t.over("#77766F", line(t, wall - 5, 3) * smooth(400, 1700, t.x) * 0.35)

    # the ring of lamps, and what still falls from it
    cx, cy, rx, ry = 960, 300, 540, 92
    a = np.linspace(0, 2 * np.pi, 56, endpoint=False)
    on = clip(smooth(-0.35, 0.75, np.cos(a)) * 1.05)
    bulbs = [(cx + rx * np.cos(k), cy + ry * np.sin(k), 9.5 + 2.0 * np.sin(k)) for k in a]
    band = np.abs(ellipse(t.x, t.y, cx, cy, rx, ry)) - 21
    t.over("#000000", 0.7 * np.exp(-np.square(np.maximum(band, 0) / 14)))
    for k in range(4):  # lamps of about the same light fall as one bundle
        some = [b for b, v in zip(bulbs, on) if k / 4 < v <= (k + 1) / 4]
        if some:
            t.over(LAMP, clip(cones(t, some, 260, 9, 0.30) * 0.055 * (k + 1) / 4 * smooth(980, 700, t.y)))
    t.over("#0B0C0B", cov(t, band))
    t.over("#A6A5A0", line(t, band + 1.5, 3) * facing_up(band) * smooth(250, 1500, t.x) * 0.55)
    lamps(t, bulbs, 4.0, 1.0, "#24241F")
    for k in range(8):
        some = [b for b, v in zip(bulbs, on) if k / 8 < v <= (k + 1) / 8]
        halo(t, some, 4.0, 0.035 * (k + 1))
        lamps(t, some, 4.0, (k + 0.6) / 7.6)

    # the table: baize in a black rim, papers left lying
    tx, ty, tw, th = 960, 772, 610, 118
    top = ellipse(t.x, t.y, tx, ty, tw, th)
    t.over("#000000", 0.85 * np.exp(-np.square(np.maximum(ellipse(t.x, t.y, tx, ty + 60, tw - 20, th), 0) / 40)))
    chairs(t, tx, ty - 14, tw + 40, th + 6, np.radians(np.linspace(197, 343, 9)), 0.62)
    t.over("#050505", cov(t, ellipse(t.x, t.y, tx, ty + 20, tw, th)))
    t.over("#0D0E0D", cov(t, top))
    t.over("#A6A5A0", line(t, top + 2, 3.5) * smooth(300, 1500, t.x) * (0.18 + 0.5 * facing_up(top)))
    near = np.exp(-np.square((t.x - 1290) / 420) - np.square((t.y - ty) / 120))
    t.over(rgb("#2E6A4A") * (0.14 + 0.62 * near)[..., None], cov(t, top + 26))
    r = np.random.default_rng(5)
    for k in np.radians((20, 47, 80, 118, 160, 205, 250, 290, 330)):
        x, y = tx + (tw - 120) * np.cos(k), ty + (th - 34) * np.sin(k)
        u, v = r.uniform(-0.5, 0.5), 0.35 + 0.65 * smooth(500, 1400, x)
        sheet = polygon(t.x, t.y, [(x - 30 + 14 * u, y - 7), (x + 26 + 14 * u, y - 8), (x + 32 - 14 * u, y + 8), (x - 32 - 14 * u, y + 9)])
        t.over("#D8D0BC", cov(t, sheet) * v * 0.62)
    chairs(t, tx, ty + 42, tw + 70, th + 62, np.radians(np.linspace(14, 166, 8)), 1.0)
    t.shade(1 - 0.55 * smooth(0.75, 1.25, np.hypot((t.x - 1060) / 960, (t.y - 560) / 540)))
    return dither(t)


def chairs(t, cx, cy, rx, ry, turns, size):
    """Backs of the chairs round the table, lit from above; those on the right get more of the light."""
    for a in turns:
        x, y = cx + rx * np.cos(a), cy + ry * np.sin(a)
        half, tall = 47 * size * (0.62 + 0.38 * abs(np.sin(a))), 104 * size
        i = (slice(int(y - tall), int(y + tall)), slice(int(x - 2 * half), int(x + 2 * half)))
        at = Tex.__new__(Tex)
        at.x, at.y, at.ss = t.x[i], t.y[i], 1
        d = round_box(at.x, at.y, x - half, y - tall * 0.62, x + half, y + tall * 0.42, 26 * size)
        post = np.minimum(box(at.x, at.y, x - 5 * size, y + tall * 0.4, x + 5 * size, y + tall * 0.9),
                          ellipse(at.x, at.y, x, y + tall * 0.9, half * 0.8, 6 * size))
        on = 0.18 + 0.82 * float(smooth(450, 1450, x))
        for color, m in (("#000000", 0.75 * np.exp(-np.square(np.maximum(d, 0) / 10))), ("#141513", cov(at, post)), ("#121312", cov(at, d)),
                         (LAMP, line(at, d + 2, 4) * smooth(0.55, 1.0, facing_up(d)) * 0.55 * on),
                         (LAMP, cov(at, d) * 0.10 * on * smooth(y + tall * 0.2, y - tall * 0.6, at.y))):
            m = m[..., None]
            t.c[i] = t.c[i] * (1 - m) + rgb(color) * m


@tex("new_game_panel/frame_start_menu_top.dds")
def title_plate(w, h, name):
    """Title over the choice of an objective: baize in a black rim, held by two steel arms."""
    t = Tex(w, h, ss=2)
    d = round_box(t.x, t.y, 108, 5, w - 108, h - 7, 49)
    arms = np.maximum(box(t.x, t.y, 30, h / 2 - 7, w - 30, h / 2 + 7), -d)
    t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(np.minimum(arms, d), 0) / 5)))
    t.over("#151615", cov(t, arms) * smooth(24, 80, np.minimum(t.x, w - t.x)))
    t.over("#A6A5A0", line(t, arms + 1, 2) * smooth(0.5, 1, facing_up(arms)) * smooth(24, 90, np.minimum(t.x, w - t.x)) * 0.6)
    t.over("#0C0D0C", cov(t, d))
    t.over("#A6A5A0", line(t, d + 1, 2) * (0.10 + 0.60 * smooth(0.4, 1, facing_up(d))))
    v = clip(t.y / h)
    t.over(rgb("#1D4531") * (1.05 - 0.75 * v)[..., None], cov(t, d + 9))
    return t.over("#000000", cov(t, d + 9) * smooth(-24, 0, d + 9) * smooth(0.5, 1, facing_up(d)) * 0.5)


@tex(TOP + "mask.dds")
def mask(w, h, name):
    """Laid over every strip. Vanilla's has brush strokes along its edges, which suit a painting but look
    like dirt on glass; this one has a straight edge. The middle stays dim, because text lies on it."""
    x, y = np.arange(w) + 0.5, np.arange(h) + 0.5
    edge = smooth(0, 14, np.minimum(x, w - x))[None, :] * smooth(0, 14, np.minimum(y, h - y))[:, None]
    middle = np.exp(-np.square((x - w / 2) / (0.2 * w)))[None, :]
    out = np.ones((h, w, 4), np.float32)
    out[..., 3] = edge * (0.92 - 0.30 * middle)
    return out
