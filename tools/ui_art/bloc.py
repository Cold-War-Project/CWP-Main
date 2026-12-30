#!/usr/bin/env python3
"""The pictures of the window "Eastern Bloc": a city square at night, the crowds below the poles in four sizes, a tank, the
border in three states (wire, wall, broken wall), the hole that revolts cut into their flags, and the signs for its keys.

    python3 tools/ui_art/bloc.py [output folder, default gfx/interface/cwp_ui/bloc]

Drawn with numpy and Pillow, no Blender needed. The square is as large as on the screen, because it is soft; everything
else is twice as large."""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

import bc7
import dds
import marks
import post
from figures import Figure, old_tank
from flat import smooth
from poles import cloth_of_noise, sample

MOD = pathlib.Path(__file__).resolve().parents[2]
SQUARE = (1436, 600)
SKYLINE = 476  # the foot of the houses
S = 4  # samples per texture pixel, in both directions


class Shapes:
    """A sheet for silhouettes in their own coordinates, drawn S times as large."""

    def __init__(self, size, s=S):
        self.size, self.s = size, s
        self.img = Image.new('L', (size[0] * s, size[1] * s), 0)
        self.d = ImageDraw.Draw(self.img)

    def box(self, x0, y0, x1, y1, on=255, r=0):
        s = self.s
        area = [min(x0, x1) * s, min(y0, y1) * s, max(x0, x1) * s, max(y0, y1) * s]
        self.d.rounded_rectangle(area, radius=r * s, fill=on)

    def poly(self, pts, on=255):
        self.d.polygon([(x * self.s, y * self.s) for x, y in pts], fill=on)

    def oval(self, x, y, rx, ry, on=255):
        s = self.s
        self.d.ellipse([(x - rx) * s, (y - ry) * s, (x + rx) * s, (y + ry) * s], fill=on)

    def line(self, pts, width, on=255):
        s = self.s
        self.d.line([(x * s, y * s) for x, y in pts], fill=on, width=max(1, round(width * s)), joint='curve')
        for x, y in pts:
            self.oval(x, y, width / 2, width / 2, on)

    def done(self):
        return np.asarray(self.img.resize(self.size, Image.BOX)).astype(np.float32) / 255


# --- the square

def houses(seed, low, high, wide, gap=0.0):
    """A row of housing blocks as (left, right, top)."""
    rng, x, out = np.random.default_rng(seed), -20.0, []
    while x < SQUARE[0] + 20:
        w = rng.uniform(*wide)
        out.append((x, x + w, SKYLINE - rng.uniform(low, high)))
        x += w + rng.uniform(0, gap)
    return out


def tower(d, x, foot, tall, wide):
    """A tower in steps with a spire, as they were given to capitals around 1950."""
    for half, top in ((1.0, 0.34), (0.74, 0.44), (0.46, 0.70), (0.34, 0.78), (0.20, 0.84)):
        d.box(x - wide * half, foot - tall * top, x + wide * half, foot)
    for side in (-1, 1):
        for at, top in ((0.92, 0.40), (0.66, 0.50), (0.40, 0.745)):
            d.poly([(x + side * wide * at - 3, foot - tall * (top - 0.07)), (x + side * wide * at + 3, foot - tall * (top - 0.07)),
                    (x + side * wide * at, foot - tall * top)])
    d.poly([(x - wide * 0.13, foot - tall * 0.83), (x + wide * 0.13, foot - tall * 0.83), (x, foot - tall)])


def square():
    w, h = SQUARE
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    # Low cloud, lit from below by the city: brightest above the roofs
    tile = cloth_of_noise(1024, 41)
    up = np.clip((SKYLINE - y) / SKYLINE, 0, 1)
    far = 1 / (up + 0.22)
    cloud = sample(tile, (x - w * 0.42) / w * far * 0.42 + 0.3, far * 0.13 + 0.2)
    light = 0.075 + 0.50 * np.exp(-((SKYLINE + 6 - y) / 132).clip(0) ** 1.15) * (0.70 + 0.60 * cloud) + 0.10 * cloud * (1 - up * 0.6)
    # Three searchlights that cross behind the flags
    for foot, turn, power in ((214, 0.30, 0.10), (806, -0.42, 0.085), (1262, -0.17, 0.10)):
        away = (SKYLINE - y).clip(1)
        off = np.abs(x - foot - away * turn)
        light += power * np.exp(-(off / (5 + away * 0.055)) ** 2) * np.exp(-away / 420) * (0.75 + 0.5 * cloud)
    # The city in three layers, the nearest one darkest
    rng = np.random.default_rng(7)
    for seed, low, high, wide, gap, grey in ((3, 34, 74, (46, 110), 6, 0.27), (5, 24, 58, (60, 150), 16, 0.185), (9, 12, 34, (90, 210), 30, 0.12)):
        d, blocks = Shapes(SQUARE, 2), houses(seed, low, high, wide, gap)
        lamps = Shapes(SQUARE, 2)
        for x0, x1, top in blocks:
            d.box(x0, top, x1, SKYLINE + 60)
            if rng.random() < 0.6:  # something on the roof
                at = rng.uniform(x0 + 8, x1 - 8)
                d.box(at - 5, top - 6, at + 7, top)
            for row in np.arange(top + 7, SKYLINE - 6, 8.5):
                for col in np.arange(x0 + 7, x1 - 7, 8):
                    if rng.random() < 0.085:
                        lamps.box(col, row, col + 3.2, row + 3.6)
        if seed == 3:
            tower(d, 612, SKYLINE + 20, 236, 58)
            tower(d, 1174, SKYLINE + 20, 150, 38)
            for at, tall in ((96, 128), (128, 112), (1010, 118)):  # chimneys
                d.poly([(at - 5, SKYLINE), (at + 5, SKYLINE), (at + 3, SKYLINE - tall), (at - 3, SKYLINE - tall)])
        if seed == 5:
            d.box(388, SKYLINE - 74, 414, SKYLINE)  # a church
            d.poly([(384, SKYLINE - 72), (418, SKYLINE - 72), (401, SKYLINE - 128)])
            d.poly([(414, SKYLINE - 44), (474, SKYLINE - 44), (474, SKYLINE), (414, SKYLINE)])
        shape = d.done()
        light = light * (1 - shape) + grey * shape
        light = light + 0.44 * lamps.done() * shape
    # Smoke from the chimneys
    for at, tall, seed in ((96, 128, 1), (1010, 118, 2)):
        rise = (SKYLINE - tall - y).clip(0)
        off = np.abs(x - at - rise * 0.62 - 14 * np.sin(rise / 34 + seed))
        light += 0.10 * np.exp(-(off / (4 + rise * 0.17)) ** 2) * (rise > 0) * np.exp(-rise / 130) * (0.5 + cloud)
    # Haze over the square, so that the people stand out against it
    light += 0.17 * np.exp(-((y - SKYLINE - 6) / 34) ** 2) * (0.8 + 0.4 * cloud)
    # Wet cobbles that mirror the sky
    depth = np.clip((y - SKYLINE - 14) / (h - SKYLINE - 14), 0, 1)
    near = 1 / (0.13 + depth)
    lane = np.abs(((x - w / 2) / 34 * near) % 1.0 - 0.5) * 2
    row = np.abs((near * 9.0) % 1.0 - 0.5) * 2
    joint = np.maximum(smooth(0.80, 1.0, lane), smooth(0.70, 1.0, row)) * smooth(0.0, 0.5, depth)
    shine = sample(tile, x / w * 1.6, near * 0.21)
    ground = (0.36 - 0.22 * depth) * (0.66 + 0.68 * shine) * (1 - 0.30 * joint)
    light = light + (ground - light) * smooth(SKYLINE + 10, SKYLINE + 24, y)
    light += np.random.default_rng(1).normal(0, 0.006, light.shape)
    rgb = np.clip(light, 0, 1)[..., None] * np.array([1.0, 0.985, 0.965], np.float32)
    edge = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y))
    rgb *= (0.55 + 0.45 * smooth(0, 26, edge))[..., None]
    return np.concatenate([np.clip(rgb, 0, 1), np.ones((h, w, 1), np.float32)], -1).astype(np.float32)


# --- the crowds

CROWD = (336, 232)


def person(d, rng, x, y, tall, arms=0.0):
    """Head and shoulders from behind. `y` is the top of the head, everything below the frame's edge is cut off."""
    r = tall * 0.100
    d.oval(x, y + r * 1.2, r, r * 1.22)
    if rng.random() < 0.34:  # a cap
        d.box(x - r * 1.35, y + r * 0.35, x + r * 1.30, y + r * 0.95, r=r * 0.3)
        d.oval(x, y + r * 0.55, r * 1.1, r * 0.75)
    elif rng.random() < 0.25:  # a headscarf
        d.poly([(x - r * 1.1, y + r * 1.0), (x + r * 1.1, y + r * 1.0), (x + r * 1.5, y + r * 2.9), (x - r * 1.5, y + r * 2.9)])
    d.box(x - r * 0.45, y + r * 1.8, x + r * 0.45, y + r * 3.2)
    wide = r * rng.uniform(2.2, 2.6)
    d.poly([(x - wide * 0.55, y + r * 2.55), (x + wide * 0.55, y + r * 2.55), (x + wide, y + r * 3.5), (x + wide * 1.02, y + tall * 1.4),
            (x - wide * 1.02, y + tall * 1.4), (x - wide, y + r * 3.5)])
    if rng.random() < arms:  # a raised fist
        side = rng.choice([-1, 1])
        hand = (x + side * wide * rng.uniform(0.9, 1.5), y - r * rng.uniform(1.6, 3.0))
        d.line([(x + side * wide * 0.82, y + r * 3.9), (x + side * wide * 1.25, y + r * 1.4), hand], r * 0.82)
        d.oval(hand[0], hand[1], r * 0.62, r * 0.66)


def banner(d, x0, x1, y, high, foot):
    """A cloth between two poles."""
    for x in (x0, x1):
        d.line([(x, y - 4), (x, foot)], 2.6)
    sag = [(x0 + (x1 - x0) * t, y + 5 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 12)]
    d.poly(sag + [(px, py + high) for px, py in reversed(sag)])


def standard(d, x, y, foot, way=1):
    """A flag on a stick, held over the heads."""
    d.line([(x, y), (x + way * 5, foot)], 2.6)
    top = [(x + way * 44 * t, y + 2 + 6 * math.sin(math.tau * t * 0.8)) for t in np.linspace(0, 1, 12)]
    d.poly(top + [(px, py + 26) for px, py in reversed(top)])


def crowd(step):
    """People before the wall, from a few (1) to a full square (4). Nobody is cut off at the sides."""
    w, h = CROWD
    rng = np.random.default_rng(60 + step)
    rows = {1: ((h - 66, 92, 5, 0.0),),
            2: ((h - 84, 84, 8, 0.05), (h - 60, 96, 7, 0.05)),
            3: ((h - 112, 74, 13, 0.16), (h - 88, 84, 11, 0.14), (h - 58, 98, 9, 0.06)),
            4: ((h - 142, 66, 17, 0.35), (h - 118, 74, 15, 0.32), (h - 90, 84, 13, 0.26), (h - 56, 100, 10, 0.12))}[step]
    greys = np.linspace(0.155, 0.030, 4)[-len(rows):]
    img = np.zeros((h, w, 4), np.float32)
    for i, (y, tall, n, arms) in enumerate(rows):
        d = Shapes(CROWD)
        edge = 26 + 5 * (len(rows) - 1 - i)
        places = np.linspace(edge, w - edge, n) if step > 1 else np.array([62, 92, 170, 246, 270.0])
        for x in places:
            # The heap is highest in the middle
            slope = 20 * ((x - w / 2) / (w / 2)) ** 2
            person(d, rng, x + rng.uniform(-5, 5), y + slope + rng.uniform(-5, 7), tall * rng.uniform(0.95, 1.06), arms)
        if step == 2 and i == 0:
            banner(d, 196, 262, h - 122, 20, h)
        if step == 3 and i == 0:
            banner(d, 70, 156, h - 158, 24, h)
            standard(d, 214, h - 176, h, 1)
        if step == 3 and i == 1:
            standard(d, 60, h - 150, h, -1)
        if step == 4 and i == 0:
            banner(d, 104, 226, h - 194, 28, h)
            standard(d, 62, h - 206, h, -1)
            standard(d, 262, h - 216, h, 1)
        if step == 4 and i == 1:
            standard(d, 170, h - 178, h, 1)
            banner(d, 28, 92, h - 158, 20, h)
        shape = d.done()
        # Light from above catches heads and shoulders
        rim = np.clip(shape - post.shift(shape, 0, 3), 0, 1)
        grey = greys[i] + 0.40 * rim
        fade = smooth(h + 60, h - 130, np.arange(h, dtype=np.float32) + 0.5)[:, None]
        grey = grey * (0.70 + 0.30 * fade)
        a = shape[..., None]
        rgb = grey[..., None] * np.array([1.0, 0.985, 0.965], np.float32)
        out = a + img[..., 3:4] * (1 - a)
        img[..., :3] = np.where(out > 0, (rgb * a + img[..., :3] * img[..., 3:4] * (1 - a)) / np.maximum(out, 1e-6), 0)
        img[..., 3:4] = out
    return img


def crowds():
    return np.concatenate([crowd(step) for step in (1, 2, 3, 4)], 1)


def crowd_small(size=(76, 52)):
    """For a full row, 38 x 26 on the screen: one to four plain figures with a light edge."""
    w, h = size
    out = []
    for n in (1, 2, 3, 4):
        d = Shapes(size, 8)
        for i in range(n):
            x, up = w / 2 + (i - (n - 1) / 2) * 17, 0 if n < 3 or 0 < i < n - 1 else 4
            d.oval(x, 13 + up, 5.4, 5.8)
            d.box(x - 7.4, 21 + up, x + 7.4, h + 12, r=5)
        out.append(outlined(d.done(), 0.78))
    return np.concatenate(out, 1)


def outlined(shape, grey):
    """A light figure on a dark line, so that it stands out from the poles and from the square."""
    dark = np.clip(post.blur(shape, 1.5) * 2.4, 0, 1)
    img = np.zeros(shape.shape + (4,), np.float32)
    img[..., 3] = np.maximum(shape, 0.92 * dark)
    img[..., :3] = (grey * shape / np.maximum(img[..., 3], 1e-6))[..., None]
    return img


def tank_small(size=(72, 40)):
    """The same for the tank, 36 x 20 on the screen."""
    d = Shapes(size, 8)
    d.box(5, 24, 61, 36, r=6)
    d.poly([(4, 23), (11, 16), (55, 16), (62, 23)])
    d.box(19, 7, 43, 17, r=3)
    d.line([(42, 11.5), (68, 9.5)], 3.2)
    shape = d.done()
    gap = Shapes(size, 8)
    gap.box(6, 22.6, 60, 24.4)
    for x in (14, 24, 33, 42, 52):
        gap.oval(x, 30, 2.7, 2.7)
    return outlined(shape * (1 - 0.8 * gap.done()), 0.78)


# --- the tank

def tank(size=(240, 124)):
    """A medium tank from the side, facing right."""
    w, h = size
    k, x0, y0 = 2.36, 6, -20

    def at(pts):
        return [(x0 + x * k, y0 + y * k) for x, y in pts]

    hull, tracks, holes = Shapes(size), Shapes(size), Shapes(size)
    tracks.box(*at([(6, 41)])[0], *at([(90, 59)])[0], r=9 * k)
    for x in range(17, 82, 15):
        cx, cy = at([(x + 1, 50)])[0]
        holes.oval(cx, cy, 6.6 * k, 6.6 * k)
        holes.oval(cx, cy, 5.2 * k, 5.2 * k, 120)
        holes.oval(cx, cy, 1.9 * k, 1.9 * k, 220)
    hull.poly(at([(4, 40), (17, 30.5), (74, 30.5), (93, 41), (88, 45.5), (7, 45.5)]))
    hull.poly(at([(28, 31), (31, 21), (39, 15.5), (56, 15), (65, 20.5), (68, 31)]))
    gx, gy = at([(40, 11.5)])[0]
    hx, hy = at([(49, 17)])[0]
    hull.box(gx, gy, hx, hy, r=2 * k)
    hull.line(at([(62, 24.5), (96, 22.4)]), 3.5 * k)
    hull.line(at([(34, 18), (29, 9.4)]), 0.9)
    body, belt, wheel = hull.done(), tracks.done(), holes.done()
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    steel = 0.27 + 0.12 * np.clip(1 - y / h, 0, 1)
    rim = np.clip(body - post.shift(body, 0, 3), 0, 1)
    grey = np.where(body > 0.5, steel + 0.42 * rim, 0.055 + 0.13 * wheel * (body < 0.5))
    a = np.maximum(body, belt)
    star = Shapes(size)
    cx, cy = at([(48, 24)])[0]
    star.poly(marks.star(cx, cy, 9.5, 3.8))
    red = star.done()[..., None]
    rgb = grey[..., None] * np.array([0.98, 1.0, 0.95], np.float32)
    rgb = rgb * (1 - red) + np.array([0.80, 0.16, 0.12], np.float32) * red
    ring = post.blur(a, 1.2)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = rgb * a[..., None]
    img[..., 3] = np.maximum(a, np.clip(ring * 0.8, 0, 1))
    return img


# --- the border: a strip along the foot of the picture

STRIP = (2872, 224)  # 1436 x 112 on the screen
TOP = 92             # the crown of the wall; people stand above it


def concrete(seed):
    w, h = STRIP
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    tile = cloth_of_noise(1024, seed)
    stain = sample(tile, x / 1024, y / 1024 * 2.2)
    drip = sample(tile, x / 300 + 0.4, y / 4000)
    tone = 0.41 + 0.13 * (stain - 0.5) - 0.10 * drip * smooth(TOP + 20, TOP + 90, y)
    seam = np.abs((x % 118) - 59) > 56.6
    tone = np.where(seam, tone * 0.52, tone)
    tone *= 1.06 - 0.42 * np.clip((y - TOP) / (h - TOP), 0, 1)
    pipe = y < TOP + 24
    turn = np.clip((y - TOP) / 24, 0, 1)
    tone = np.where(pipe, 0.60 - 0.46 * turn ** 1.6 + 0.05 * (stain - 0.5), tone)
    tone = np.where((y > TOP + 24) & (y < TOP + 31), tone * 0.45, tone)
    return tone, (y >= TOP).astype(np.float32)


def wall():
    tone, a = concrete(23)
    rgb = tone[..., None] * np.array([1.0, 0.99, 0.965], np.float32)
    return np.concatenate([rgb, a[..., None]], -1).astype(np.float32)


def broken():
    """The same wall with whole segments torn out, and people on what is left of it."""
    w, h = STRIP
    tone, a = concrete(23)
    rng = np.random.default_rng(18)
    gaps, out = Shapes(STRIP, 2), Shapes(STRIP, 2)
    for first, n in ((3, 2), (9, 1), (13, 3), (20, 1)):
        x0, x1 = first * 118, (first + n) * 118
        left = [(x0 + rng.uniform(-16, 14), y) for y in np.linspace(TOP - 6, h - 30, 9)]
        right = [(x1 + rng.uniform(-14, 16), y) for y in np.linspace(h - 30, TOP - 6, 9)]
        heap = [(x1 - (x1 - x0) * t, h - 26 - rng.uniform(0, 26)) for t in np.linspace(0.05, 0.95, 5 + 3 * n)]
        gaps.poly(left + [(x0, h - 30)] + heap[::-1] + right)
        for x, y in left[1:7:2] + right[2:8:2]:  # the steel inside
            side = 1 if x < (x0 + x1) / 2 else -1
            out.line([(x - side * 8, y), (x + side * rng.uniform(14, 34), y + rng.uniform(-12, 10))], 2.2)
    gap = gaps.done()
    a = a * (1 - gap)
    tone = np.where(post.blur(gap, 2.5) > 0.04, tone * 0.72, tone)
    steel = out.done() * gap
    # People on the crown
    folk = Shapes(STRIP, 4)
    for x in (92, 128, 262, 640, 672, 716, 860, 1010, 1254, 1290, 1328, 1370, 1980, 2024, 2060, 2210, 2254, 2560, 2602, 2700):
        tall = rng.uniform(52, 63)
        y = TOP + 6 - tall
        r = tall * 0.083
        folk.oval(x, y + r, r, r * 1.15)
        folk.box(x - r * 1.75, y + r * 2.4, x + r * 1.75, y + tall * 0.58, r=r * 0.9)
        for side in (-1, 1):
            folk.line([(x + side * r * 0.75, y + tall * 0.52), (x + side * r * rng.uniform(0.8, 1.6), TOP + 5)], r * 0.95)
            if rng.random() < 0.5:
                folk.line([(x + side * r * 1.5, y + r * 3.0), (x + side * r * 2.7, y + r * 0.8), (x + side * r * 2.3, y - r * 2.0)], r * 0.7)
            else:
                folk.line([(x + side * r * 1.5, y + r * 3.0), (x + side * r * 2.4, y + tall * 0.45)], r * 0.7)
    body = folk.done() * (1 - 0.0 * gap)
    lit = np.clip(body - post.shift(body, 0, 3), 0, 1)
    edge = np.clip(body - np.clip(post.blur(body, 1.6) * 1.9 - 0.9, 0, 1), 0, 1)
    tone = tone * (1 - body) + (0.06 + 0.52 * np.maximum(lit, 0.62 * edge)) * body
    tone = tone * (1 - steel) + 0.30 * steel
    a = np.maximum(np.maximum(a, body), steel)
    rgb = tone[..., None] * np.array([1.0, 0.99, 0.965], np.float32)
    return np.concatenate([rgb, a[..., None]], -1).astype(np.float32)


def wire():
    """Posts and barbed wire."""
    w, h = STRIP
    posts, lines = Shapes(STRIP, 2), Shapes(STRIP, 2)
    rng = np.random.default_rng(4)
    pitch = STRIP[0] / 16
    for i in range(17):
        x = i * pitch
        posts.poly([(x - 7, h), (x - 5, TOP - 4), (x - 24, TOP - 40), (x - 17, TOP - 43), (x + 5, TOP - 6), (x + 7, h)])
    spots = [TOP - 34, TOP - 12] + [TOP + 14 + 23 * i for i in range(6)]
    for j, y in enumerate(spots):
        lean = (-20, -9)[j] if j < 2 else 0
        for i in range(16):
            x0, x1 = i * pitch + lean, (i + 1) * pitch + lean
            sag = rng.uniform(2, 7)
            lines.line([(x0 + (x1 - x0) * t, y + sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, 9)], 1.7)
            for t in np.arange(0.06, 1, 0.12):
                x, yy = x0 + (x1 - x0) * t, y + sag * 4 * t * (1 - t)
                lines.line([(x - 4, yy - 5), (x + 4, yy + 5)], 1.4)
                lines.line([(x + 4, yy - 5), (x - 4, yy + 5)], 1.4)
    post_shape, wire_shape = posts.done(), lines.done()
    lit = np.clip(post_shape - post.shift(post_shape, 3, 2), 0, 1)
    grey = np.where(post_shape > 0.02, 0.20 + 0.40 * lit, 0.56)
    a = np.maximum(post_shape, wire_shape)
    dark = np.clip(post.blur(a, 1.3) * 0.9, 0, 1)
    rgb = (grey * a)[..., None] * np.array([1.0, 0.99, 0.965], np.float32)
    return np.concatenate([rgb / np.maximum(np.maximum(a, dark), 1e-6)[..., None], np.maximum(a, dark)[..., None]], -1).astype(np.float32)


# --- the hole in the flag

HOLE = (240, 160)


def ragged(size=HOLE, radius=43.0):
    """How far a place lies outside the ragged hole in the middle, in pixels."""
    w, h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    dx, dy = (x - w / 2) / 1.06, y - h / 2
    a = np.arctan2(dy, dx)
    rim = radius + 2.6 * np.sin(5 * a + 0.7) + 1.8 * np.sin(9 * a + 2.1) + 1.5 * np.sin(17 * a) + 1.0 * np.sin(31 * a + 1.0)
    return np.hypot(dx, dy) - rim


def hole():
    """A mask: the cloth without its middle."""
    img = np.ones(HOLE[::-1] + (4,), np.float32)
    img[..., 3] = smooth(-0.8, 0.8, ragged())
    return img


def hem():
    """The torn edge, to lie over the flag."""
    out = ragged()
    w, h = HOLE
    y = np.mgrid[0:h, 0:w][0].astype(np.float32) + 0.5
    below = smooth(h / 2 - 30, h / 2 + 30, y)
    img = np.zeros((h, w, 4), np.float32)
    lit = np.exp(-((out - 1.6) / 1.3) ** 2)
    dark = np.exp(-((out - 5.0) / 3.6) ** 2) * (out > 0)
    img[..., :3] = (lit > dark * 0.8)[..., None] * (0.55 + 0.45 * below[..., None])
    img[..., 3] = np.maximum(lit * (0.35 + 0.45 * below), dark * 0.55) * smooth(-0.6, 0.8, out)
    return img


# --- signs, 96 texture pixels

def window(s):
    """A star over a wall. No flag: that is the sign of "The Winds of Change", whose key stands beside this one."""
    for i in range(4):
        s.box(6 + i * 21.4, 68, 25.6 + i * 21.4, 91)
    s.box(4, 62, 92, 69, 3.5)
    for i in range(1, 4):
        s.box(3.7 + i * 21.4, 71, 5.9 + i * 21.4, 91, on=0)
    s.poly(marks.star(48, 36, 39, 15.8), 0)
    s.poly(marks.star(48, 36, 33, 13.2))


def people(s):
    """Three heads and a banner: movements against the party."""
    s.box(12, 8, 84, 32, 2)
    s.box(20, 17, 58, 20.6, on=0)
    s.box(20, 24, 72, 27.6, on=0)
    for x in (17, 79):
        s.line([(x, 30), (x, 62)], 4.2)
    for x, y, r in ((24, 56, 9.5), (72, 56, 9.5), (48, 49, 11.5)):
        s.disc(x, y, r + 3.4, on=0)
        s.poly([(x - r * 2.2, 93), (x - r * 1.8, y + r * 1.0), (x + r * 1.8, y + r * 1.0), (x + r * 2.2, 93)], 0)
        s.disc(x, y, r)
        s.poly([(x - r * 1.75, 92), (x - r * 1.45, y + r * 1.75), (x - r * 0.7, y + r * 1.25), (x + r * 0.7, y + r * 1.25),
                (x + r * 1.45, y + r * 1.75), (x + r * 1.75, 92)])


def works(s):
    """A factory whose chimneys are cold, with the shutters down."""
    s.poly([(8, 90), (8, 52), (30, 40), (30, 52), (52, 40), (52, 52), (74, 40), (74, 90)])
    for x in (64, 78):
        s.poly([(x, 46), (x + 1.6, 10), (x + 9.4, 10), (x + 11, 46)])
    s.box(74, 46, 89, 90)
    for x in (16, 36, 56):
        s.box(x, 62, x + 12, 80, on=0)
        for y in (66, 71, 76):
            s.box(x, y, x + 12, y + 2.2)


def star(s):
    """The party's star: how much of the state it holds."""
    s.poly(marks.star(48, 51, 43, 17.0))


def tanks(s):
    """The overlord's troops."""
    t = Figure((96, 96))
    old_tank(t)
    a = np.asarray(t.img)
    s._put(np.maximum(np.asarray(s.img), np.roll(a, 14 * marks.SS, 0)))


def hands_off(s):
    """A tank that goes home: the overlord has renounced intervention."""
    tanks(s)
    s.line([(14, 84), (82, 12)], 15, on=0)
    s.line([(14, 84), (82, 12)], 7)


def council(s):
    """Two wheels that turn together: joint plans."""
    for x, y, r, n in ((35, 38, 24, 10), (68, 68, 17, 8)):
        for i in range(n):
            a = math.tau * i / n + (0.2 if r < 20 else 0)
            s.line([(x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8), (x + math.cos(a) * r * 1.14, y + math.sin(a) * r * 1.14)], r * 0.34)
        s.disc(x, y, r * 0.90)
        s.disc(x, y, r * 0.42, on=0)


def order(s):
    """A closed padlock: normalization."""
    s.disc(48, 37, 23.3)
    s.disc(48, 37, 14.7, on=0)
    s.box(24, 38, 72, 50, on=0)
    for x in (24.7, 62.7):
        s.box(x, 38, x + 8.6, 52)
    s.box(16, 48, 80, 90, 5)
    s.disc(48, 64, 6.5, on=0)
    s.poly([(45, 66), (51, 66), (53, 80), (43, 80)], 0)


def compass(s):
    """A course of its own."""
    s.disc(48, 48, 42)
    s.disc(48, 48, 34.5, on=0)
    s.poly([(66, 22), (55, 55), (41, 41)])
    s.poly([(30, 74), (41, 41), (55, 55)])
    s.disc(48, 48, 5, on=0)


def peace(s):
    """A dove."""
    s.poly([(7, 50), (17, 41), (28, 39), (42, 47), (56, 49), (91, 36), (84, 50), (90, 60), (74, 62), (60, 72), (44, 76), (30, 71),
            (20, 60), (17, 51)])
    s.poly([(38, 50), (30, 28), (33, 8), (46, 24), (62, 36), (66, 52), (50, 58)])
    s.poly([(52, 44), (56, 22), (70, 8), (72, 28), (70, 48)])
    s.line([(41, 52), (34, 30), (37, 17)], 2.6, on=0)
    s.disc(20, 48, 2.3, on=0)
    s.line([(44, 75), (40, 88)], 3)
    s.line([(52, 74), (54, 88)], 3)


def salami(s):
    """A sausage, sliced."""
    s.line([(37, 63), (80, 24)], 31)
    for x, y in ((29, 70), (17.5, 80)):
        s.disc(x + 3.5, y - 3, 16.5, on=0, ry=17.5)
        s.disc(x, y, 14.3, ry=15.6)
    for x, y in ((25, 66), (33, 72), (27, 77), (13, 77), (20, 84), (19, 74)):
        s.disc(x, y, 2.1, on=0)
    for a in (0.30, 0.55, 0.80):
        s.line([(37 + 43 * a - 6, 63 - 39 * a - 6), (37 + 43 * a + 3, 63 - 39 * a + 4)], 2.8, on=0)


def merge(s):
    """Two parties become one."""
    s.line([(14, 14), (14, 34), (48, 58), (48, 78)], 11)
    s.line([(82, 14), (82, 34), (48, 58)], 11)
    s.poly([(28, 70), (68, 70), (48, 93)])


def land(s):
    """A plow line through a field."""
    s.poly([(4, 90), (30, 40), (66, 40), (92, 90)])
    for x0, x1 in ((38, 26), (48, 48), (58, 70)):
        s.line([(x0, 38), (x1, 92)], 4.2, on=0)
    s.disc(48, 25, 12)
    for i in range(7):
        a = math.pi + math.pi * i / 6
        s.line([(48 + 17 * math.cos(a), 28 + 17 * math.sin(a)), (48 + 23 * math.cos(a), 28 + 23 * math.sin(a))], 3.6)
    s.box(20, 36, 76, 41, on=0)


def gavel(s):
    """The judge's hammer."""
    s.box(12, 78, 66, 89, 3)
    s.line([(46, 44), (84, 74)], 9)
    s.poly([(20, 42), (46, 10), (62, 23), (36, 55)])
    s.line([(14, 40), (38, 59)], 8.5)
    s.line([(44, 6), (68, 25)], 8.5)


def lectern(s):
    """The speaker's desk with its microphones."""
    s.poly([(20, 50), (76, 50), (68, 91), (28, 91)])
    s.box(12, 42, 84, 52, 3)
    s.poly(marks.star(48, 71, 11.5, 4.6), 0)
    for x, way in ((30, 1), (48, 0), (66, -1)):
        s.line([(x, 44), (x + way * 5, 22)], 3)
        s.line([(x + way * 5, 22), (x + way * 7, 12)], 8.5)


def profit(s):
    """Coins that grow."""
    for i, n in enumerate((2, 4, 6)):
        x = 6 + i * 29
        for j in range(n):
            y = 82 - j * 11.4
            s.box(x, y, x + 26, y + 9.2, 4)


def gauge(s):
    """Full speed."""
    s.disc(48, 58, 42)
    s.disc(48, 58, 33, on=0)
    s.box(0, 76, 96, 96, on=0)
    for i in range(7):
        a = math.pi * (1.10 - 1.20 * i / 6)
        s.line([(48 + 25 * math.cos(a), 58 - 25 * math.sin(a)), (48 + 33 * math.cos(a), 58 - 33 * math.sin(a))], 4)
    s.line([(48, 60), (72, 42)], 6.4)
    s.disc(48, 60, 8)


SIGNS = (window, people, works, star, tanks, hands_off, council, order, compass, peace, salami, merge, land, gavel, lectern,
         profit, gauge)


def main():
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else MOD / 'gfx/interface/cwp_ui/bloc'
    out.mkdir(parents=True, exist_ok=True)
    bc7.write(str(out / 'square.dds'), square())
    bc7.write(str(out / 'crowd.dds'), crowds())
    for strip in (wire, wall, broken):
        bc7.write(str(out / f'{strip.__name__}.dds'), strip())
    dds.write(str(out / 'tank.dds'), tank())
    dds.write(str(out / 'crowd_small.dds'), crowd_small())
    dds.write(str(out / 'tank_small.dds'), tank_small())
    dds.write(str(out / 'hole.dds'), hole())
    dds.write(str(out / 'hem.dds'), hem())
    for sign in SIGNS:
        s = Figure((96, 96))
        sign(s)
        dds.write(str(out / f'{sign.__name__}.dds'), s.full())


if __name__ == '__main__':
    main()
