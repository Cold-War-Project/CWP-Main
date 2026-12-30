#!/usr/bin/env python3
"""The pictures of the window "The Winds of Change": sky and parade ground, the darkness that sinks, the beam of light, the
poles, the folds of a flag, the signs for its keys, and one sheet with the flags of the countries to come.

    python3 tools/ui_art/poles.py [output folder, default gfx/interface/cwp_ui/poles]
    python3 tools/ui_art/poles.py --flags <unpacked npm package flag-icons> <raw folder>

The first form draws everything but the flags with numpy and Pillow. The second needs node with Playwright: it renders
the flags of poles_flags.tsv into the sheet and writes the script that knows their places
(common/scripted_effects/cwp_pole_flags.txt). Sizes are screen pixels for sky, darkness and beam, which are soft, and
twice the size on the screen for the rest."""
import csv
import json
import math
import pathlib
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

import bc7
import dds
import marks
import post
from figures import SS, Figure
from flat import TRACK, over, ring, smooth

HERE = pathlib.Path(__file__).resolve().parent
MOD = HERE.parents[1]
SKY = (1436, 600)
GROUND = 512  # where the poles stand
FLAG, COLUMNS, ROWS = (120, 80), 10, 6


# --- the parade ground

def cloth_of_noise(n, seed):
    """Smooth noise in several sizes, from 0 to 1, on a tile of n x n that fits its neighbours."""
    rng = np.random.default_rng(seed)
    total, weight = np.zeros((n, n), np.float32), 0.0
    for i in range(7):
        cells = 4 * 2 ** i
        if cells > n:
            break
        grid = np.pad(rng.random((cells, cells)).astype(np.float32), 4, mode='wrap')
        step = n // cells
        big = Image.fromarray(grid).resize((grid.shape[1] * step, grid.shape[0] * step), Image.BICUBIC)
        total += np.asarray(big)[4 * step:4 * step + n, 4 * step:4 * step + n] * 0.56 ** i
        weight += 0.56 ** i
    total /= weight
    return (total - total.min()) / (total.max() - total.min())


def sample(tile, u, v):
    """The tile at places in tiles, blended between its pixels."""
    n = tile.shape[0]
    u, v = u * n % n, v * n % n
    u0, v0 = u.astype(int), v.astype(int)
    fu, fv = u - u0, v - v0
    u0, v0 = u0 % n, v0 % n
    u1, v1 = (u0 + 1) % n, (v0 + 1) % n
    return ((tile[v0, u0] * (1 - fu) + tile[v0, u1] * fu) * (1 - fv)
            + (tile[v1, u0] * (1 - fu) + tile[v1, u1] * fu) * fv)


def crowd(size, line, tall, step, seed):
    """People at the far edge of the ground, one row of them as a shape."""
    w, h = size
    s = 6
    top = int(line - tall - 10)
    img = Image.new('L', (w * s, 44 * s), 0)
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    x = -6.0
    while x < w + 6:
        r = tall * rng.uniform(0.135, 0.16)
        y = line - tall * rng.uniform(0.80, 1.06) - top
        d.ellipse([(x - r) * s, (y - r * 1.15) * s, (x + r) * s, (y + r * 1.15) * s], fill=255)
        wide = r * rng.uniform(1.9, 2.4)
        d.rounded_rectangle([(x - wide) * s, (y + r * 1.25) * s, (x + wide) * s, 60 * s], radius=r * 1.5 * s, fill=255)
        if rng.random() < 0.055:  # a hat
            d.rounded_rectangle([(x - r * 1.9) * s, (y - r * 0.8) * s, (x + r * 1.9) * s, (y - r * 0.25) * s], radius=2, fill=255)
        x += step * rng.choice([0.72, 0.95, 1.2, 1.9], p=[0.3, 0.35, 0.25, 0.1])
    part = np.asarray(img.resize((w, 44), Image.LANCZOS)).astype(np.float32) / 255
    full = np.zeros((h, w), np.float32)
    full[top:top + 44] = part[:min(44, h - top)]
    return full


def sky():
    w, h = SKY
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    # Two layers of cloud on a ceiling over our heads, seen in perspective: small and flat toward the horizon
    up = np.clip((GROUND - y) / GROUND, 0, 1)
    far = 1 / (up + 0.16)
    across = (x - w * 0.56) / w
    tile = cloth_of_noise(1024, 12)
    low = sample(tile, across * far * 0.34 + 0.21, far * 0.150 + 0.4)
    warp = sample(tile, across * far * 0.21 + 0.6, far * 0.11 + 0.1)
    high = sample(tile, across * far * 0.55 + warp * 0.10, far * 0.23 + 0.05)
    cover = smooth(0.34, 0.74, 0.62 * low + 0.38 * high)
    # Light falls through from behind: thin cloud is brighter than thick cloud, and its edge is brightest
    rim = np.exp(-((cover - 0.42) / 0.20) ** 2)
    dawn = np.exp(-((y - GROUND) / 150) ** 2)
    side = 1 - 0.34 * ((x - w * 0.60) / (w * 0.60)) ** 2
    light = (0.59 + 0.20 * rim - 0.19 * cover * (1 - 0.5 * dawn) + 0.17 * dawn) * side
    # The ground: slabs in perspective, wet enough to mirror the sky
    depth = np.clip((y - GROUND) / (h - GROUND), 0, 1)
    near = 1 / (0.10 + depth)
    lane = np.abs(((x - w / 2) / 300 * near) % 1.0 - 0.5) * 2
    row = np.abs((near * 1.7) % 1.0 - 0.5) * 2
    joint = np.maximum(smooth(0.985, 1.0, lane), smooth(0.93, 1.0, row)) * smooth(0.05, 0.4, depth)
    mirror = post.blur(light, 2.0)[np.clip((2 * GROUND - (y - GROUND) * 2.2 - GROUND).astype(int), 0, h - 1), x.astype(int)]
    ground = (0.07 + 0.40 * mirror * (1 - 0.62 * depth)) * (1 - 0.32 * joint)
    light = np.where(y > GROUND, ground, light)
    for tall, step, grey, seed in ((19, 6.0, 0.25, 3), (17, 7.0, 0.16, 4), (14, 8.2, 0.085, 5)):
        people = crowd((w, h), GROUND + 8, tall, step, seed) * smooth(GROUND + 14, GROUND + 5, y)
        light = light * (1 - people) + grey * people
    light += np.random.default_rng(1).normal(0, 0.007, light.shape)
    rgb = np.clip(light, 0, 1)[..., None] * np.array([0.985, 1.0, 1.01], np.float32)
    edge = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y))
    rgb *= (0.55 + 0.45 * smooth(0, 26, edge))[..., None]
    return np.concatenate([np.clip(rgb, 0, 1), np.ones((h, w, 1), np.float32)], -1).astype(np.float32)


def bank():
    """A veil of cloud that drifts over the sky. Its two ends fit together."""
    w, h = 1024, 320
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    a = sample(cloth_of_noise(1024, 29), x / w, y / h * 0.42)
    a = smooth(0.42, 0.82, a) * smooth(0, 110, y) * smooth(h, h - 150, y)
    img = np.ones((h, w, 4), np.float32) * 0.90
    img[..., 3] = a * 0.36
    return img


def darkness(size=(16, 640), soft=110):
    """From the edge of the light downward. The edge itself lies in the middle of the soft part."""
    w, h = size
    y = np.arange(h, dtype=np.float32) + 0.5
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = (0.035, 0.037, 0.045)
    img[..., 3] = (0.80 * smooth(0, soft, y))[:, None]
    return img


def beam(size=(176, 600)):
    """A cone of light from above, with its spot on the ground."""
    w, h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    down = y / GROUND
    half = 7 + 47 * down
    off = np.abs(x - w / 2)
    cone = smooth(half + 8 + 14 * down, half * 0.30, off) * (y < GROUND + 6)
    cone *= 0.50 - 0.18 * down
    spot = np.hypot((x - w / 2) / 66, (y - GROUND - 14) / 17)
    cone *= smooth(0, 44, y)  # it comes out of the dark, not out of the window's frame
    cone = np.maximum(cone * smooth(GROUND + 14, GROUND - 4, y), 0.66 * smooth(1.25, 0.35, spot))
    img = np.ones((h, w, 4), np.float32) * np.array([1.0, 0.985, 0.94, 0], np.float32)
    img[..., 3] = cone
    return img


def pole(size=(12, 64)):
    """A strip of the pole, twice as wide as on the screen. Its middle is lit, both edges are dark."""
    w, h = size
    x = (np.arange(w, dtype=np.float32) + 0.5) / w
    lit = 0.80 - 1.5 * (x - 0.40) ** 2
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = lit[None, :, None]
    img[..., 3] = 1
    img[:, [0, -1], :3] = 0.07
    img[:, [0, -1], 3] = 0.85
    return img


def line(colour, size=(8, 64)):
    """What covers a stretch of the pole: where its flag will stand in a year."""
    w, h = size
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = colour
    img[..., 3] = 1
    return img


def folds():
    """Shade and light of a flag that hangs in a light wind, to lie over any flag."""
    w, h = 120, 80
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    u, v = x / w, y / h
    wave = np.sin(2 * math.pi * (1.55 * u + 0.16 * v + 0.06)) * (0.35 + 0.65 * u)
    wave += 0.35 * np.sin(2 * math.pi * (3.4 * u - 0.30 * v + 0.4)) * u
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = (wave > 0)[..., None]
    img[..., 3] = np.where(wave > 0, wave * 0.26, -wave * 0.42)
    edge = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y))
    dark = smooth(2.2, 0.8, edge)[..., None]
    return over(img, (0, 0, 0), 0.75 * dark[..., 0])


# --- signs, 96 texture pixels

def flag_shape(s, x, y, w, h, on=1):
    """A flag in the wind, its pole on the left."""
    top = [(x + w * t, y + h * 0.10 * math.sin(math.tau * t * 0.9)) for t in np.linspace(0, 1, 14)]
    s.poly(top + [(px, py + h) for px, py in reversed(top)], on)


def arrow(s, x, y0, y1, width=7.0):
    """Upright arrow from y0 to its tip at y1."""
    way = 1 if y1 > y0 else -1
    s.line([(x, y0), (x, y1 - way * 9)], width)
    s.poly([(x - 11, y1 - way * 12), (x + 11, y1 - way * 12), (x, y1 + way * 2)])


def window(s):
    s.box(20, 8, 26, 90, 3)
    s.disc(23, 8, 5)
    flag_shape(s, 28, 13, 56, 30)
    flag_shape(s, 28, 55, 30, 17)


def funds(s):
    """A tower crane."""
    s.box(28, 20, 36, 88, 1)
    for y in range(28, 84, 12):
        s.line([(29.5, y), (34.5, y + 8)], 2.0, on=0)
    s.box(6, 22, 90, 29, 1.5)
    s.poly([(28, 22), (32, 6), (36, 22)])
    s.line([(32, 8), (84, 23)], 2.6)
    s.line([(32, 8), (12, 23)], 2.6)
    s.box(6, 28, 19, 40, 1.5)
    s.line([(73, 28), (73, 50)], 2.8)
    s.box(60, 50, 86, 66, 2)
    s.box(14, 84, 52, 91, 1.5)


def promise(s):
    """A ballot falls into its box."""
    s.poly([(32, 8), (66, 8), (66, 46), (32, 46)])
    s.line([(39, 22), (46, 30), (59, 14)], 5.5, on=0)
    s.box(10, 44, 86, 88, 4)
    s.box(24, 50, 72, 54.5, 2, on=0)


def emergency(s):
    """Barbed wire between two posts."""
    for x in (16, 80):
        s.poly([(x - 6, 14), (x, 6), (x + 6, 14), (x + 6, 90), (x - 6, 90)])
    for y in (28, 50, 72):
        s.line([(10, y), (86, y)], 4.0)
        for x in (32, 48, 64):
            s.line([(x - 6, y - 7), (x + 6, y + 7)], 3.2)
            s.line([(x + 6, y - 7), (x - 6, y + 7)], 3.2)


def handover(s):
    """One flag comes down, another goes up."""
    s.box(45, 6, 51, 91, 2)
    s.disc(48, 7, 4.6)
    flag_shape(s, 53, 12, 38, 26)
    s.poly([(43, 56), (8, 56), (8, 80), (43, 80)])
    s.poly([(39.5, 60), (12, 60), (12, 76), (39.5, 76)], on=0)
    arrow(s, 26, 16, 45)
    arrow(s, 72, 86, 52)


def campaign(s):
    """A megaphone."""
    s.poly([(34, 34), (76, 12), (76, 76), (34, 54)])
    s.box(12, 33, 36, 55, 6)
    s.poly([(20, 54), (34, 54), (39, 82), (26, 82)])
    s.box(75, 8, 81, 80, 3)
    s.box(38, 36, 40.6, 52, on=0)
    for r in (8, 15):
        s.line([(84 + r * math.cos(a) * 0.6, 44 + r * 1.3 * math.sin(a)) for a in np.linspace(-1.0, 1.0, 9)], 3.2)


def appeal(s):
    """A speaker's desk with microphones."""
    s.poly([(14, 40), (82, 40), (74, 90), (22, 90)])
    s.box(9, 34, 87, 42, 2.5)
    s.line([(38, 36), (33, 17)], 3.4)
    s.line([(58, 36), (63, 17)], 3.4)
    s.disc(32, 13, 6.4, ry=8)
    s.disc(64, 13, 6.4, ry=8)
    s.disc(48, 65, 15, on=0)
    s.disc(48, 65, 11.4)
    s.poly(marks.star(48, 65, 7.6, 3.2), on=0)


def champion(s):
    """The torch of liberty."""
    s.poly([(39, 50), (57, 50), (52, 92), (44, 92)])
    s.box(28, 41, 68, 51, 3)
    s.poly([(48, 2), (60, 16), (64, 28), (58, 40), (38, 40), (32, 28), (35, 19), (40, 25), (42, 12)])
    s.poly([(49, 20), (55, 29), (53, 36), (43, 36), (42, 30), (46, 28)], on=0)


def guard(s):
    """A crown."""
    s.poly([(12, 70), (6, 26), (28, 46), (48, 14), (68, 46), (90, 26), (84, 70)])
    for x, y in ((6, 24), (48, 12), (90, 24)):
        s.disc(x, y, 5.6)
    s.box(12, 74, 84, 86, 3)


def tide(s):
    """The sun comes over the horizon."""
    s.disc(48, 62, 20)
    s.box(0, 62, 96, 96, on=0)
    for i in range(7):
        a = math.radians(-168 + i * 26)
        s.line([(48 + 28 * math.cos(a), 60 + 28 * math.sin(a)), (48 + 41 * math.cos(a), 60 + 41 * math.sin(a))], 5.0)
    s.box(6, 65, 90, 71, 2)
    s.box(20, 77, 76, 82, 2)


def shelter(s):
    """A tent behind the border."""
    s.poly([(48, 20), (90, 82), (6, 82)])
    s.poly([(48, 42), (60, 82), (36, 82)], on=0)
    s.line([(48, 22), (41, 12)], 4)
    s.line([(48, 22), (55, 12)], 4)
    s.box(2, 80, 94, 87, 2)


def backing(s):
    """Somebody lifts a flag."""
    s.box(27, 6, 32, 60, 2)
    flag_shape(s, 33, 9, 44, 26)
    for y in (58, 74):
        s.line([(20, y + 14), (48, y), (76, y + 14)], 7.5)


def treaty(s):
    """A document with a seal."""
    s.box(20, 6, 76, 88, 3)
    for y in (20, 31, 42):
        s.box(30, y, 66, y + 4.4, 1, on=0)
    s.disc(59, 67, 12.5, on=0)
    s.disc(59, 67, 9)
    s.poly([(53, 73), (65, 73), (67, 92), (59, 86), (51, 92)])


def world(s):
    """A globe with its lines."""
    s.disc(48, 48, 40)
    s.disc(48, 48, 34, on=0)
    for half in (12, 24):
        s.line([(48 + half * math.cos(a), 48 + 37 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 49)], 4.0)
    s.box(46, 11, 50, 85)
    for y in (30, 48, 66):
        reach = math.sqrt(37 ** 2 - (y - 48) ** 2)
        s.box(48 - reach, y - 2, 48 + reach, y + 2)


SIGNS = (window, funds, promise, emergency, handover, campaign, appeal, champion, guard, tide, shelter, backing, treaty,
         world)


def draw(out):
    bc7.write(str(out / 'sky.dds'), sky())
    bc7.write(str(out / 'bank.dds'), bank())
    dds.write(str(out / 'dark.dds'), darkness())
    bc7.write(str(out / 'beam.dds'), beam())
    dds.write(str(out / 'pole.dds'), pole())
    dds.write(str(out / 'rising.dds'), line((0.93, 0.25, 0.18)))
    dds.write(str(out / 'falling.dds'), line((0.28, 0.80, 0.42)))
    dds.write(str(out / 'folds.dds'), folds())    # not compressed: blocks would show along its thin edge
    dds.write(str(out / 'ring_green.dds'), ring((0.28, 0.80, 0.42), TRACK))
    for sign in SIGNS:
        s = Figure((96, 96))
        sign(s)
        dds.write(str(out / f'{sign.__name__}.dds'), s.full())


# --- the sheet of flags

RENDER = """
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
    const [, , list, out] = process.argv; const flags = JSON.parse(fs.readFileSync(list));
    const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: %(w)d, height: %(h)d }, javaScriptEnabled: false });
    await p.setContent('<body style="margin:0;background:#000">' + flags.map(f => `<img style="position:absolute;left:${f.x}px;top:${f.y}px;width:%(fw)dpx;height:%(fh)dpx;object-fit:fill" src="data:image/svg+xml;base64,${Buffer.from(fs.readFileSync(f.file, 'utf8').replace('<svg ', '<svg preserveAspectRatio="none" ')).toString('base64')}">`).join('') + '</body>');
    await p.waitForTimeout(800); await p.screenshot({ path: out }); await b.close();
})();
"""


class Cloth:
    """A flag drawn here: designs of 1946 to 1964 that the package does not have, as the mod's own flags show them."""

    S = 4

    def __init__(self, colour):
        self.img = Image.new('RGB', (FLAG[0] * self.S, FLAG[1] * self.S), colour)
        self.d = ImageDraw.Draw(self.img)

    def part(self, x0, y0, x1, y1, colour):
        w, h = self.img.size
        self.d.rectangle([x0 * w, y0 * h, x1 * w - 1, y1 * h - 1], fill=colour)
        return self

    def bands(self, *colours):
        for i, colour in enumerate(colours):
            self.part(0, i / len(colours), 1, (i + 1) / len(colours), colour)
        return self

    def star(self, x, y, r, colour):
        w, h = self.img.size
        self.d.polygon([(px * h, py * h) for px, py in marks.star(x * w / h, y, r, r * 0.40)], fill=colour)
        return self

    def wedge(self, depth, colour):
        w, h = self.img.size
        self.d.polygon([(0, 0), (depth * w, h / 2), (0, h)], fill=colour)
        return self

    def done(self):
        return self.img.resize(FLAG, Image.LANCZOS)


RED, BLUE, GREEN, YELLOW, WHITE, BLACK = '#c8102e', '#1b3f8b', '#13804a', '#f7cf2e', '#ffffff', '#101010'


def drawn():
    burma = Cloth(RED).part(0, 0, 0.5, 0.5, BLUE).star(0.25, 0.25, 0.16, WHITE)
    congo = Cloth('#2f6fd0').star(0.5, 0.5, 0.30, YELLOW)
    for i in range(5):
        a = math.radians(-90 + i * 72)
        burma.star(0.25 + 0.145 * math.cos(a), 0.25 + 0.215 * math.sin(a), 0.045, WHITE)
    for i in range(6):
        congo.star(0.08, 0.10 + i * 0.16, 0.055, YELLOW)
    papua = Cloth(WHITE)
    for i in range(7):
        papua.part(0, i * 2 / 13, 1, (i * 2 + 1) / 13, BLUE)
    return {
        'sudan': Cloth(BLUE).bands(BLUE, YELLOW, GREEN),
        'zanzibar': Cloth(BLUE).bands('#2f7fd0', BLACK, GREEN),
        'somaliland': Cloth(GREEN).bands(GREEN, WHITE, RED).star(0.5, 0.5, 0.15, BLACK),
        'burma': burma,
        'south_yemen': Cloth(RED).bands(RED, WHITE, BLACK).wedge(0.40, '#4fa3dc').star(0.12, 0.5, 0.10, RED),
        'indochina': Cloth(YELLOW).part(0, 0.367, 1, 0.433, RED).part(0, 0.467, 1, 0.533, RED).part(0, 0.567, 1, 0.633, RED),
        'papua': papua.part(0, 0, 0.30, 1, RED).star(0.15, 0.5, 0.17, WHITE),
        'tanganyika': Cloth(GREEN).part(0, 0.33, 1, 0.67, YELLOW).part(0, 0.375, 1, 0.625, BLACK),
        'congo': congo,
    }


def table():
    with open(HERE / 'poles_flags.tsv', encoding='utf-8') as f:
        return [row for row in csv.DictReader(f, delimiter='\t') if row['flag']]


def flags(package, raw):
    raw.mkdir(parents=True, exist_ok=True)
    rows, own = table(), drawn()
    assert len(rows) <= COLUMNS * ROWS
    place = lambda i: (i % COLUMNS * FLAG[0], i // COLUMNS * FLAG[1])
    ready = [dict(file=str(package / 'flags/4x3' / f"{r['flag']}.svg"), x=place(i)[0], y=place(i)[1])
             for i, r in enumerate(rows) if r['flag'] not in own]
    (raw / 'flags.json').write_text(json.dumps(ready))
    size = (COLUMNS * FLAG[0], ROWS * FLAG[1])
    (raw / 'flags.js').write_text(RENDER % dict(w=size[0], h=size[1], fw=FLAG[0], fh=FLAG[1]))
    subprocess.run(['node', str(raw / 'flags.js'), str(raw / 'flags.json'), str(raw / 'flags.png')], check=True)
    sheet = Image.open(raw / 'flags.png').convert('RGB')
    for i, r in enumerate(rows):
        if r['flag'] in own:
            sheet.paste(own[r['flag']].done(), place(i))
    rgb = np.asarray(sheet).astype(np.float32) / 255
    bc7.write(str(MOD / 'gfx/interface/cwp_ui/poles/flags.dds'), np.concatenate([rgb, np.ones(rgb.shape[:2] + (1,), np.float32)], -1))
    script(rows)


def script(rows):
    """The place of each flag in the sheet, by country."""
    out = ['# Cold War Project: the flags that colonies will fly, for the window "The Winds of Change" (docs/agents/areas/screens.md).',
           '# Generated by tools/ui_art/poles.py from tools/ui_art/poles_flags.tsv. Do not edit by hand.', '',
           "# Country scope: the place of its future flag in gfx/interface/cwp_ui/poles/flags.dds. A country without one keeps today's.",
           'cwp_pole_find_flag = {']
    word = 'if'
    for i, r in enumerate(rows):
        for tag in r['tags'].split():
            out += [f'\t{word} = {{', f'\t\tlimit = {{ c:{tag} ?= this }}', f'\t\tset_variable = {{ name = cwp_pole_flag value = {i + 1} }}', '\t}']
            word = 'else_if'
    path = MOD / 'common/scripted_effects/cwp_pole_flags.txt'
    path.write_bytes(b'\xef\xbb\xbf' + ('\n'.join(out) + '\n}\n').encode())


def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--flags':
        flags(pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]))
        return
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else MOD / 'gfx/interface/cwp_ui/poles'
    out.mkdir(parents=True, exist_ok=True)
    draw(out)


if __name__ == '__main__':
    main()
