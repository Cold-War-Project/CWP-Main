"""Postwar factories for the industries of city hubs.

    blender --background --factory-startup --python tools/3d/factories.py -- [OUT_DIR]

Original models and textures: a sawtooth-roofed general plant, a steelworks, a refinery, a
flat-roofed assembly plant and a row of arched hangar halls. Two trim sheets: cwp_factory_01
(brick, concrete, white panels) and cwp_factory_02 (cladding, tanks, pipes, rust).
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np

import kit

SMOKE = "entity_factory_smoke"
DEEP = -0.12  # walls run below the ground, so a slope never shows a gap

# Painted bays in one repeat of a strip; walls are fitted to whole bays, so no window is cut.
BAYS = {"brick": 8, "brickwin": 8, "office": 8, "white": 4, "north": 16, "dock": 4, "hangar": 8, "entrance": 4,
        "clad": 8, "cladwin": 8, "rust": 8, "monitor": 16, "control": 8, "roof": 8, "sheet": 8}


# ---------------------------------------------------------------- textures

class Brush(kit.Strip):
    """A strip painted in texels: x along it (may run over the seam), y down it. flats.py and houses.py use it too."""

    # Lit rooms: tint by day and strength at night. The game gives the light its colour, one for each building.
    ROOMS = [((1.25, 1.06, 0.80), 195), ((1.18, 1.05, 0.90), 160), ((0.94, 1.05, 1.14), 135), ((1.28, 0.98, 0.72), 105), ((1.0, 1.0, 1.0), 70)]
    CLOTH = [(146, 139, 120), (126, 126, 120), (150, 134, 106), (134, 96, 78), (104, 116, 122), (128, 128, 96)]
    CARS = [(128, 48, 42), (168, 160, 140), (62, 84, 104), (74, 92, 76), (52, 54, 58), (150, 152, 150), (150, 124, 74), (96, 60, 52)]
    SOOT, RUST = (60, 56, 50), (112, 72, 46)

    def __init__(self, sheet, top, pixels):
        super().__init__(sheet, top, pixels)
        self.size, self.rng = sheet.size, sheet.rng
        self.across, self.down = np.arange(self.size) + 0.5, np.arange(pixels)[:, None] + 0.5

    def cut(self, x, y, w, h):
        x0, y0 = int(round(x)), int(round(y))
        x1, y1 = max(int(round(x + w)), x0 + 1), max(int(round(y + h)), y0 + 1)
        return slice(min(max(y0, 0), self.pixels), max(min(y1, self.pixels), 0)), np.arange(x0, x1) % self.size

    def box(self, x, y, w, h, colour, rough=None, spec=None, metal=None, light=None, height=None):
        rows, cols = self.cut(x, y, w, h)
        self.colour[rows, cols] = colour
        for layer, value in ((self.props[..., 3], rough), (self.props[..., 1], spec), (self.props[..., 2], metal), (self.light, light), (self.height, height)):
            if value is not None:
                layer[rows, cols] = value

    def dim(self, x, y, w, h, factor):
        self.colour[self.cut(x, y, w, h)] *= factor

    def noise(self, long, tall):
        """Soft noise that tiles; blots of about long x tall texels."""
        fx, fy = np.fft.fftfreq(self.size) * long, np.fft.fftfreq(self.pixels)[:, None] * tall
        n = np.fft.ifft2(np.fft.fft2(self.rng.normal(size=(self.pixels, self.size))) * np.exp(-9 * (fx ** 2 + fy ** 2))).real
        return n / n.std()

    def weather(self, amount=0.05, long=60, tall=16):
        self.colour *= np.clip(1 + amount * self.noise(long, tall), 0.5, 1.5)[..., None]

    def put(self, share, colour, rough=None, spec=None, metal=None, light=None, height=None):
        """Lay a colour over the strip where share (0..1 for every texel) says so."""
        share = np.clip(share, 0, 1)
        self.colour += share[..., None] * (np.array(colour, float) - self.colour)
        for layer, value in ((self.props[..., 3], rough), (self.props[..., 1], spec), (self.props[..., 2], metal), (self.light, light), (self.height, height)):
            if value is not None:
                layer += share * (value - layer)

    def dry(self):
        """1 on all but glass and lamps, which stay clean."""
        return (self.props[..., 3] >= 60) & (self.light < 20)

    def blots(self, colour, level=1.2, strength=0.6, long=24, tall=12, **more):
        self.put(np.clip(self.noise(long, tall) + 0.4 * self.noise(5, 4) - level, 0, 1) * strength * self.dry(), colour, **more)

    def runs(self, count, colour, top=0.0, spread=0.3, strength=0.4, wide=3, long=0.6):
        """Streaks that run down and fade."""
        mask = np.zeros((self.pixels, self.size))
        for _ in range(count):
            a = int((top + self.rng.random() * spread) * self.pixels)
            n = max(int(self.rng.uniform(0.25, 1) * long * self.pixels), 2)
            fade = np.linspace(1, 0, n)[: self.pixels - a, None] * strength * self.rng.uniform(0.5, 1)
            cols = (self.rng.integers(self.size) + np.arange(self.rng.integers(1, wide + 1))) % self.size
            mask[a:a + len(fade), cols] = np.maximum(mask[a:a + len(fade), cols], fade)
        self.put(mask * self.dry(), colour)

    def foot(self, share=0.2, factor=0.75):
        """Splashed dirt along the foot of a wall."""
        edge = np.clip((self.down / self.pixels - 1 + share) / share + 0.12 * self.noise(20, 8), 0, 1) * self.dry()
        self.colour *= (1 - (1 - factor) * edge)[..., None]

    def away(self, x, y):
        """Distances from a point, across the seam if need be."""
        return (self.across - x + self.size / 2) % self.size - self.size / 2, self.down - y

    def spot(self, x, y, rx, ry, colour, inner=0.0, **more):
        """Ellipse, or ring from inner (0..1) outwards, with soft edges."""
        dx, dy = self.away(x, y)
        d = np.hypot(dx / rx, dy / ry)
        share = np.clip((1 - d) * ry + 0.5, 0, 1)
        self.put(share * np.clip((d - inner) * ry + 0.5, 0, 1) if inner else share, colour, **more)

    def arch(self, x, spring, rx, ry, foot, colour, **more):
        """Opening with a round head: spring is the row where the curve begins, foot the last row."""
        dx, dy = self.away(x, spring)
        d = np.hypot(dx / rx, np.minimum(dy, 0) / ry)
        self.put(np.clip((1 - d) * ry + 0.5, 0, 1) * (dy < foot - spring), colour, **more)

    def line(self, x0, y0, x1, y1, wide, colour, **more):
        dx, dy = x1 - x0, y1 - y0
        px, py = self.away((x0 + x1) / 2, y0)
        px = px + dx / 2
        f = np.clip((px * dx + py * dy) / (dx * dx + dy * dy), 0, 1)
        self.put(np.clip(wide / 2 + 0.5 - np.hypot(px - f * dx, py - f * dy), 0, 1), colour, **more)

    def room(self, chance=0.5):
        """A lamp for one window, or None."""
        return self.ROOMS[self.rng.integers(len(self.ROOMS))] if self.rng.random() < chance else None

    def pane(self, x, y, w, h, room=None, tone=1.0, blind=0.0, curtain=0.0, tilt=0.0):
        """Glass with the sky in it. blind, curtain and tilt (a light that leans open) are chances."""
        rng = self.rng
        x, y, w, h = (int(round(v)) for v in (x, y, w, h))
        f = np.clip(np.linspace(0, 1.5, h), 0, 1)[:, None, None]
        look = np.repeat((np.array((84, 101, 111)) * (1 - f) + np.array((34, 42, 49)) * f) * tone * rng.uniform(0.82, 1.18), w, 1)
        slope = np.arange(w) / max(w - 1, 1) + np.linspace(0, 0.4, h)[:, None] - rng.uniform(0.2, 1.1)
        look *= np.where(np.abs(slope) < 0.10, 1.18, 1.0)[..., None]
        light, rough = np.zeros((h, w)), np.full((h, w), 42.0)
        if room:
            look *= np.array(room[0])
            light += room[1] * np.linspace(1.0, 0.72, h)[:, None]
        if rng.random() < blind:  # drawn some way down
            n = max(int(h * rng.uniform(0.2, 0.8)), 2)
            look[:n] = np.array(self.CLOTH[rng.integers(3)]) * tone * np.where(np.arange(n) % 3, 1.0, 0.84)[:, None, None]
            look[n - 1] *= 0.7
            light[:n] *= 0.6
            rough[:n] = 110
        if rng.random() < curtain:
            n = max(int(w * rng.uniform(0.16, 0.34)), 2)
            cloth = np.array(self.CLOTH[rng.integers(len(self.CLOTH))]) * tone
            folds = (1 + 0.16 * np.sin(np.arange(n) * 1.5))[None, :, None]
            for part in (slice(0, n), slice(w - n, w)):
                look[:, part], rough[:, part] = cloth * folds, 110
                light[:, part] *= 0.65
        look[0] *= 0.6
        rows, cols = self.cut(x, y, w, h)
        n = rows.stop - rows.start
        self.box(x, y, w, h, (0, 0, 0), spec=138, metal=0, height=-2)
        self.colour[rows, cols], self.light[rows, cols], self.props[rows, cols, 3] = look[:n], light[:n], rough[:n]
        if rng.random() < tilt:
            n = max(h // 3, 3)
            self.box(x, y + h - n, w, n - 1, (112, 128, 136), rough=60, height=1)
            self.box(x, y + h - 1, w, 1, (16, 18, 20), rough=180, height=-3)

    def casement(self, x, y, w, h, frame, lights=2, bars=(), room=None, wide=4, sill=None, reveal=(70, 66, 60), over=6, **more):
        """Window in a reveal: lights side by side, bars across at the given shares of the height, a sill."""
        self.box(x, y, w, h, reveal, height=-1)
        self.box(x + wide / 2, y + 1, w - wide, h - 1, frame, rough=130, light=0, height=-1)
        step = (w - 2 * wide) / lights
        for i in range(lights):
            self.pane(x + wide + i * step + wide / 4, y + 2, step - wide / 2, h - 3, room, **more)
        for t in bars:
            self.box(x + wide, y + h * t, w - 2 * wide, 1, frame, rough=130, light=0, height=-1)
        if sill is not None:
            self.box(x - over, y + h, w + 2 * over, 2, sill, height=2)
            self.dim(x - over, y + h + 2, w + 2 * over, 2, 0.66)

    def steelwork(self, x, y, w, h, nx, ny, bar, glass=(50, 64, 72), lit=0.5, glow=170, worn=0.05, vents=0.6):
        """Many small panes in steel bars: some broken, boarded or replaced, and a group that leans open."""
        rng = self.rng
        x, y, w, h = (int(round(v)) for v in (x, y, w, h))
        lamp = glow * rng.uniform(0.40, 1) if rng.random() < lit else 0
        self.box(x, y, w, h, bar, 140, 110, 20, 0, -1)
        xs, ys = np.linspace(x + 1, x + w, nx + 1).round(), np.linspace(y + 1, y + h, ny + 1).round()
        sky = rng.integers(0, 3)
        for i in range(nx):
            for j in range(ny):
                a, b, c, d = xs[i], ys[j], xs[i + 1] - xs[i] - 1, ys[j + 1] - ys[j] - 1
                tone, fate = np.array(glass) * rng.uniform(0.76, 1.30) * (1.22 if j <= sky else 0.92), rng.random()
                if fate < worn:  # broken
                    self.box(a, b, c, d, (20, 21, 22), 150, 90, 0, lamp * 0.8, -3)
                    self.line(a, b + d - 1, a + c * 0.6, b + d * 0.5, 1.2, (104, 120, 126))
                elif fate < 1.7 * worn:  # boarded or painted over
                    self.box(a, b, c, d, ((108, 90, 66), (96, 104, 100), (74, 76, 74))[rng.integers(3)], 180, 90, 0, 0, -1)
                else:
                    self.box(a, b, c, d, tone * (np.array((1.2, 1.04, 0.84)) if lamp else 1), 48, 132, 0, lamp * rng.uniform(0.72, 1), -2)
        if ny > 2 and rng.random() < vents:
            i, j, n = int(rng.integers(0, max(nx - 2, 1))), 1, min(2, nx)
            a, b, c, d = xs[i], ys[j], xs[i + n] - xs[i] - 1, ys[j + 1] - ys[j]
            self.box(a, b, c, max(d * 0.62, 2), np.array((112, 128, 134)) * rng.uniform(0.9, 1.1), 55, 135, 0, lamp * 0.3, 2)
            self.box(a, b + max(d * 0.62, 2), c, max(d * 0.4, 1), (18, 20, 22), 170, 90, 0, lamp * 0.5, -3)

    def ribs(self, count, deep=0.10):
        """Corrugated or profiled sheet."""
        wave = np.cos(2 * np.pi * count * self.across / self.size)
        self.colour *= (1 + deep * wave)[None, :, None]
        self.height += 0.55 * np.roll(wave, self.size // count // 4)[None, :]

    def moulding(self, y, tones, colour):
        """Rows of a cornice or coping, lit from above, with the shadow it throws."""
        for i, tone in enumerate(tones):
            self.box(0, y + i, self.size, 1, np.array(colour) * tone, 175, light=0, height=2 if tone > 0.8 else 0)

    def courses(self, y0, y1, step, count, spread, joint=0.84, bed=0.86, lap=False):
        """Bricks, blocks, slates or tiles; count of them along the strip, each row half a piece on."""
        for i, y in enumerate(range(y0, y1, step)):
            edges = [int(round((k + 0.5 * (i % 2)) * self.size / count)) for k in range(count + 1)]
            tones = np.repeat(self.rng.uniform(1 - spread, 1 + spread, count), np.diff(edges))
            self.colour[y:y + step] *= np.roll(tones, edges[0])[None, :, None]
            self.colour[y:y + step, np.array(edges[:count]) % self.size] *= joint
            row = min(y + step, self.pixels) - 1 if lap else y
            self.colour[row] *= bed
            if lap:
                self.height[y:y + step] += np.linspace(0, 1, step)[: self.pixels - y, None]
            else:
                self.height[row] = -0.35

    def moss(self, strength=0.5, level=1.0):
        self.blots((78, 84, 48), level, strength, 40, 10)
        self.blots((128, 126, 108), 2.0, 0.5, 14, 5)

    def rivets(self, y, step=8, tone=1.25):
        cols = np.arange(step // 2, self.size, step)
        self.colour[y, cols] *= tone
        self.height[y, cols] = 2

    def machines(self):
        """Machines on a roof: sixteen pictures, 64 texels wide, drawn twice as wide as they are."""
        rng, h = self.rng, self.pixels
        for k in range(16):
            x, kind, tone = k * 64, k // 4, rng.uniform(0.88, 1.08)
            self.dim(x, 0, 64, h, tone)
            if kind == 0:
                self.box(x + 4, 3, 40, h - 6, (96, 99, 97), height=-1)
                m, r = h / 2, h / 2 - 3.5
                self.spot(x + 24, m, 18, r, (30, 31, 32), height=-2)
                for i in range(3):
                    f = (0.92, 0.62, 0.36)[i]
                    self.spot(x + 24, m, 18 * f, r * f, (138, 141, 137), inner=1 - 0.7 / (r * f), height=0)
                self.spot(x + 24, m, 4, 2, (150, 152, 148), height=1)
                for y in range(4, h - 4, 3):
                    self.box(x + 48, y, 11, 1, (62, 63, 62), height=-1)
            elif kind == 1:
                self.box(x + 4, 3, 56, h - 6, (74, 76, 75), height=-2)
                for y in range(4, h - 3, 2):
                    self.box(x + 4, y, 56, 1, (146, 148, 144), height=0)
                self.box(x + 31, 3, 2, h - 6, (128, 130, 126), height=1)
            elif kind == 2:
                self.colour[:, x:x + 64] *= np.interp(np.arange(h), (0, h * 0.25, h * 0.6, h - 1), (0.95, 1.20, 0.95, 0.55))[:, None, None]
                for a in (0, 32):
                    self.box(x + a, 0, 4, h, (116, 118, 114), height=2)
                    self.dim(x + a + 4, 0, 2, h, 0.72)
            else:
                self.colour[:, x:x + 64] *= np.array((0.98, 0.92, 0.80)) if k % 2 else np.array((0.78, 0.86, 0.80))
                for a in (6, 34):
                    self.box(x + a, 4, 24, h - 8, (112, 112, 104) if k % 2 else (92, 102, 96), height=1)
                    self.dim(x + a, h - 4, 24, 1, 0.6)
                self.box(x + 26, h // 2, 2, 3, (180, 178, 168), height=2)
            self.dim(x, 0, 64, 1, 1.18)
            self.dim(x, h - 2, 64, 2, 0.68)
            self.dim(x, 0, 1, h, 0.6)
        self.runs(60, self.RUST, 0.1, 0.5, 0.45, 2, 0.6)

    def cars(self, count, y0, y1, gaps=0.2):
        """Cars from above, nose up, one to a bay; some bays are empty."""
        wide, long = self.size / count, y1 - y0
        for k in range(count):
            x, w = k * wide + wide * 0.17, wide * 0.66
            if self.rng.random() < gaps:
                self.spot(x + w / 2, (y0 + y1) / 2, w * 0.3, long * 0.2, (52, 51, 50))
                continue
            y, n = y0 + self.rng.integers(0, 2), long - 1
            paint = np.array(self.CARS[self.rng.integers(len(self.CARS))]) * self.rng.uniform(0.9, 1.15)
            self.dim(x + 2, y + 1, w + 2, n, 0.55)
            self.box(x, y, w, n, paint, 80, 135, 20, 0, 2)
            for a in (x, x + w - 1):
                self.dim(a, y, 1, n, 0.7)
            self.dim(x, y, w, 1, 0.75)
            self.box(x + w * 0.10, y + n * 0.28, w * 0.8, n * 0.16, (40, 50, 58), 45, 138, 0, 0, 3)
            self.box(x + w * 0.12, y + n * 0.74, w * 0.76, n * 0.12, (36, 44, 50), 45, 138, 0, 0, 3)
            self.box(x + w * 0.12, y + n * 0.44, w * 0.76, n * 0.30, np.minimum(paint * 1.14 + 6, 200), 70, 138, 20, 0, 4)

    def foliage(self, long=12, tall=6, dark=0.72):
        """Clumps of leaves, sunlit at the top."""
        clump = self.noise(long, tall) + 0.6 * self.noise(max(long / 3, 3), 3)
        self.colour *= np.clip(1 + 0.20 * clump, 0.5, 1.7)[..., None] * np.linspace(1.16, dark, self.pixels)[:, None, None]
        self.height[:] = clump

    def heap(self, colours, long=5, tall=4, count=0):
        """Loose stuff; count adds larger lumps with a lit and a dark edge."""
        self.colour *= np.clip(1 + 0.28 * self.noise(long, tall) + 0.10 * self.noise(40, 12), 0.35, 1.8)[..., None]
        self.height[:] = self.noise(long, tall)
        for _ in range(count):
            x, y, w, h = self.rng.integers(self.size), self.rng.integers(0, self.pixels), self.rng.integers(4, 20), self.rng.integers(1, 4)
            colour = np.array(colours[self.rng.integers(len(colours))]) * self.rng.uniform(0.7, 1.15)
            if self.rng.random() < 0.3:
                self.line(x, y, x + w * 1.5, y + self.rng.integers(-5, 6), 1.6, colour, height=2)
            else:
                self.box(x, y, w, h, colour, height=2)
                self.dim(x, y + h, w, 1, 0.5)

    def track(self):
        """Railway track from above: rails at t 0.25 and 0.75, 64 sleepers."""
        h = self.pixels
        self.heap((), 4, 3)
        for k in range(64):
            self.box(k * 16 + 4, h * 0.08, 7, h * 0.84, np.array((84, 70, 56)) * self.rng.uniform(0.75, 1.1), 200, height=1)
        self.put(np.clip(self.noise(60, 8) - 0.6, 0, 1) * 0.6 * (abs(self.down / h - 0.5) < 0.2), (40, 37, 34), rough=110)  # oil between the rails
        for t in (0.25, 0.75):
            self.dim(0, h * t + 1, self.size, 1, 0.5)
            self.box(0, h * t - 1, self.size, 2, (104, 80, 62), 150, height=2)
            self.box(0, h * t - 1, self.size, 1, (164, 164, 160), 80, 135, 120, 0, 3)

    def stack(self, bands=4):
        """Brick chimney with iron bands; a ladder at s 0.5."""
        h = self.pixels
        self.courses(0, h, 3, 96, 0.12)
        self.weather(0.06, 80, 30)
        self.blots(self.SOOT, 1.0, 0.5, 60, 30)
        for i in range(bands):
            y = int((i + 0.5) * h / bands)
            self.box(0, y, self.size, 2, (72, 66, 60), 130, 115, 60, 0, 2)
            self.dim(0, y + 2, self.size, 1, 0.6)
            self.runs(20, self.RUST, y / h, 0.03, 0.5, 3, 0.2)
        for a in (496, 524):
            self.box(a, 0, 4, h, (58, 60, 60), 130, 115, 60, 0, 3)
            self.dim(a + 4, 0, 3, h, 0.7)
        for y in range(0, h, 3):
            self.box(496, y, 32, 1, (70, 72, 72), height=3)

    def hazard(self):
        """Slanting yellow and black stripes, 32 to a repeat."""
        band = ((self.across + self.down * 1.6) % 32 < 16)
        self.put(band, (30, 30, 30))
        self.blots((84, 76, 60), 1.0, 0.6, 26, 6)
        self.runs(30, self.RUST, 0, 0.4, 0.4, 3, 0.6)

    def gallery(self):
        """Side of a conveyor gallery: sheeting, small windows, a steel girder below."""
        h = self.pixels
        self.ribs(128, 0.08)
        for k in range(16):
            x = k * 64
            self.box(x, 0, 4, h, (62, 68, 66), height=2)
            if k % 8 != 5:
                self.steelwork(x + 16, h * 0.22, 34, h * 0.32, 3, 2, (112, 116, 110), lit=0.7, worn=0.08)
            a, b = (h * 0.76, h * 0.96) if k % 2 else (h * 0.96, h * 0.76)
            self.dim(x, h * 0.74, 64, h * 0.26, 0.42)
            self.line(x, a, x + 64, b, 2, (92, 98, 94), height=2)
        for y in (0, h * 0.70, h - 2):
            self.box(0, y, self.size, 2, (96, 102, 98), 140, 115, 40, 0, 2)
        self.blots(self.RUST, 1.2, 0.7, 26, 10)
        self.runs(60, self.RUST, 0.05, 0.6, 0.45, 3, 0.5)

    def doors(self, x, y, w, h, colour, count, lit=130, high=0.8, wide=3):
        """A row of door leaves; high is the share of glass, 0 for panels."""
        for i in range(count):
            left, broad = x + i * w / count, w / count
            self.box(left, y, broad, h, colour, 110, 120, 0, 0, -1)
            if high:
                self.box(left + wide, y + 2, broad - 2 * wide, h * high - 2, (72, 78, 78), 45, 135, 0, lit * self.rng.uniform(0.7, 1), -2)
                self.dim(left + wide, y + 2, broad - 2 * wide, 2, 0.7)
            else:
                for j in range(3):
                    self.box(left + wide + 1, y + 2 + j * h / 3, broad - 2 * wide - 2, h / 3 - 3, np.array(colour) * 0.74, height=-2)
            self.box(left + (broad - wide - 1 if i % 2 == 0 else 2), y + h * 0.45, 2, h * 0.16, (176, 164, 128), 70, 130, 120, 0, 1)
            self.dim(left, y, 1, h, 0.5)

    def shutter(self, x, y, w, h, colour, step=3):
        """Roller shutter or sectional door."""
        self.box(x, y, w, h, colour, 140, 112, 20, 0, -1)
        for i, row in enumerate(np.arange(y, y + h - 1, step)):
            self.dim(x, row, w, 1, 0.72)
            self.dim(x, row + 1, w, 1, 1.08)
        self.dim(x, y, w, 2, 0.6)


class Canvas(kit.Sheet):
    """A kit.Sheet whose strips are Brushes."""

    def strip(self, name, *args, **more):
        super().strip(name, *args, **more)
        return Brush(self, *self.strips[name])

    def done(self):
        """Nothing outside 0..255 before the smaller copies are averaged."""
        np.clip(self.colour, 0, 255, out=self.colour)
        np.clip(self.light, 0, 255, out=self.light)
        return self


def paint_masonry():
    """cwp_factory_01, 1024 texels square, top to bottom. s runs along a strip, t down it (0 top, 1 bottom).

    Old strips, 1.4 times as high as before (bays to a repeat in BAYS):
      brick      8 bays between piers: courses, stone coping, dentils, a sunk panel; no windows
      brickwin   8 bays: steel window of 30 panes under a flat arch, broken and open panes, stone sill, downpipes
      office     8 bays: window of three lights with a transom, blinds, sill, concrete band
      white      4 bays: ribbon window of six lights between white panels, bolts, stains below the sill
      north      16 bays of glazing in steel bars, dirty, some panes open or replaced
      roof       felt in 8 laps, patches and puddles; no objects, so any part of it may be used
      sheet      corrugated sheets for arched roofs, laps, patches, some clear sheets
      concrete   cast concrete, board marks, joint every 1/4
      dock       4 bays: shutter in a dark frame under a lamp; 1 stands half open, lit; bumpers and painted jambs
      hangar     8 sliding leaves with a window, rail above, hazard stripes at the foot; a small door in leaves 2 and 6
      entrance   4 bays of glazed doors, lit
      accent     painted steel sheet, pale edge at t 0..0.25, joint every 1/16
    New strips. Those with cells hold separate pictures: picture k of n is quad(points, strip, 1 / n, k / n). The
    pictures are squeezed: the proportion wide : high they are meant for is given.
      docks      8 cells, 1.5 : 1: 0 sectional door with bumpers, 1 the same open, lit, pallets inside, 2 lorry's rear doors in
                 a rubber seal, 3 wide roller shutter, 4 glazed folding doors, 5 steps and a small door with a lamp,
                 6 strip curtain, 7 louvred switch-room doors
      front      8 cells, 1.5 : 1: 0 glass lobby under a lit canopy, 1 brick arch with panelled doors, 2 tall stair window,
                 3 gatekeeper's window with counter and lamp, 4 round clock over double doors, 5 rack of bicycles under a
                 roof, 6 canteen windows, lit, 7 notice boards and a lamp
      machines   16 cells, 1 : 1: 0..3 fan in a case, 4..7 louvred ventilator, 8..11 duct with flanges, 12..15 cabinet
      duct       round or square sheet duct, lit from above, a flange every 1/16
      louvre     sloping slats, a post every 1/16
      hazard     yellow and black stripes, 32 to a repeat
      stack      brick chimney with 4 iron bands and a ladder at s 0.5; s once round, rows may stand on each other
      gallery    side of a conveyor gallery, 16 bays (a small window in most), girder at t 0.7..1
      coal       coal heap;   scrap   scrap metal heap
      goods      16 cells, 1.5 : 1: 0..3 crates, 4..7 sacks on a pallet, 8..11 drums, 12..15 stacked timber
      track      rails at t 0.25 and 0.75, 64 sleepers; for square sleepers a repeat is about 40 times as long as t is wide
      lorry      8 cells that fill the whole face: 0 box trailer side, 1 tarpaulin, 2 tank, 3 planked side, 4 and 5 cab side
                 (front to the left), 6 cab front with lamps, 7 rear doors. Sides 3 : 1, the rest 1 : 1
      cars       32 bays with cars from above, nose up, at t 0.04..0.62, road below; one bay is half as wide as long
      fence      steel railings on a low wall, dark behind; 128 bars, a post every 1/32
    """
    BAYS.update(gallery=16, docks=8, front=8, machines=16, goods=16, lorry=8, cars=32, fence=32, duct=16, louvre=16)
    sheet = Canvas(1024, seed=21)
    rng, size = sheet.rng, sheet.size
    brick, stone = np.array((121, 77, 61)), np.array((146, 138, 122))

    def pier(s, x, y, h, wide=18):
        s.box(x, y, wide, h, 0, height=2)
        s.colour[s.cut(x, y, wide, h)] = np.array((112, 66, 51)) * rng.uniform(0.86, 1.12, (s.colour[s.cut(x, y, wide, h)].shape[0], 1, 1))
        s.dim(x + wide - 3, y, 3, h, 0.80)
        s.dim(x + wide, y, 4, h, 0.66)

    s = sheet.strip("brick", 54, brick, grain=0.025)
    s.courses(0, 54, 3, 102, 0.13)
    for k in range(8):
        s.dim(k * 128 + 32, 13, 82, 30, 0.88)
        s.dim(k * 128 + 32, 13, 82, 2, 0.66)
        s.dim(k * 128 + 32, 42, 82, 1, 1.25)
        pier(s, k * 128, 8, 46)
        for i in range(8):
            s.box(k * 128 + i * 16, 6, 8, 3, brick * 1.05, height=2)
    s.moulding(0, (1.16, 1.08, 1.0, 0.92, 0.80), stone)
    s.dim(0, 5, size, 1, 0.6)
    s.weather(0.05, 70, 40)
    s.blots(s.SOOT, 1.0, 0.45, 50, 24)
    s.runs(80, s.SOOT, 0.1, 0.5, 0.42, 5, 0.5)
    s.runs(16, (160, 152, 136), 0.15, 0.4, 0.3, 4, 0.4)
    s.foot(0.18, 0.72)

    s = sheet.strip("brickwin", 90, brick, grain=0.025)
    s.courses(0, 90, 3, 102, 0.13)
    s.weather(0.05, 70, 40)
    for k in range(8):
        x = k * 128
        s.arch(x + 74, 14, 50, 6, 17, (134, 78, 56), height=1)  # flat arch of standing bricks
        for i in range(13):
            s.line(x + 74 + (i - 6) * 6.4, 16, x + 74 + (i - 6) * 7.6, 8, 1, (82, 54, 43))
        s.box(x + 69, 6, 10, 10, stone, height=2)
        s.box(x + 30, 15, 88, 48, (54, 50, 46), height=-1)
        s.steelwork(x + 33, 16, 82, 47, 6, 5, (128, 132, 124), lit=0.6, worn=0.045, vents=0.75)
        s.box(x + 28, 63, 92, 4, stone * rng.uniform(0.92, 1.06), height=2)
        s.dim(x + 28, 67, 92, 2, 0.58)
        if k % 4 == 1:  # cellar grating
            s.box(x + 56, 74, 36, 7, (34, 33, 32), height=-2)
            for i in range(6):
                s.box(x + 58 + i * 6, 74, 2, 7, (88, 86, 80), height=0)
        pier(s, x, 6, 78)
        if k % 2:
            s.box(x + 6, 6, 5, 80, (74, 84, 82), 140, metal=20, height=4)
            for y in (22, 46, 70):
                s.box(x + 4, y, 9, 2, (94, 102, 98), height=4)
    s.moulding(0, (1.16, 1.08, 1.0, 0.92, 0.86, 0.60), stone)
    s.box(0, 83, size, 7, (98, 93, 86), height=1)
    s.dim(0, 83, size, 1, 1.2)
    s.blots(s.SOOT, 1.1, 0.45, 40, 26)
    s.runs(110, s.SOOT, 0.06, 0.7, 0.42, 5, 0.3)
    s.runs(30, s.RUST, 0.72, 0.04, 0.4, 2, 0.18)
    s.foot(0.14, 0.72)

    s = sheet.strip("office", 78, (150, 139, 117), grain=0.025)
    s.weather(0.05, 60, 30)
    for k in range(8):
        x = k * 128
        s.dim(x, 5, 1, 73, 0.80)
        s.box(x + 14, 16, 100, 45, (164, 154, 132), height=1)
        s.casement(x + 18, 19, 92, 39, (160, 158, 146), 3, (0.28,), s.room(0.6), sill=(170, 161, 140), blind=0.4, curtain=0.1, tilt=0.15)
        s.box(x + 30, 66, 68, 7, (140, 129, 108), height=-1)
        s.dim(x + 30, 66, 68, 1, 0.76)
    s.moulding(0, (1.14, 1.04, 0.92, 0.80, 0.62), (138, 130, 113))
    s.box(0, 62, size, 2, (130, 121, 102), height=1)
    s.runs(90, s.SOOT, 0.06, 0.75, 0.32, 4, 0.35)
    s.foot(0.08, 0.82)

    s = sheet.strip("white", 68, (166, 165, 157), grain=0.02)
    s.weather(0.035, 80, 30)
    for k in range(4):
        x, room = k * 256, s.room(0.85)
        for i in range(2):
            s.dim(x + i * 128, 0, 128, 68, rng.uniform(0.95, 1.03))
            for y, h in ((0, 17), (51, 17)):
                s.box(x + i * 128, y, 2, h, (112, 112, 107), height=-1)
                for a in (8, 118):
                    s.box(x + i * 128 + a, y + h // 2, 3, 1, (122, 121, 116))
        s.box(x, 18, 256, 31, (98, 104, 106), 120, 120, 30, height=-1)
        for i in range(6):
            s.pane(x + 4 + i * 42, 20, 38, 27, room if rng.random() < 0.85 else None, 1.0, 0.35, 0.0, 0.16)
            s.box(x + 1 + i * 42, 18, 3, 31, (126, 131, 132), light=0, height=1)
    s.box(0, 48, size, 2, (182, 181, 173), 150, light=0, height=2)
    s.dim(0, 50, size, 3, 0.68)
    s.dim(0, 17, size, 1, 0.6)
    s.runs(120, (104, 100, 90), 0.74, 0.03, 0.40, 5, 0.25)
    s.runs(50, (112, 108, 98), 0.0, 0.03, 0.35, 5, 0.22)
    s.foot(0.10, 0.84)

    s = sheet.strip("north", 50, (92, 104, 104))
    for k in range(16):
        s.steelwork(k * 64, 3, 64, 44, 3, 4, (144, 149, 144), (84, 104, 111), 0.6, 110, 0.05, 0.4)
        s.box(k * 64, 0, 3, 50, (128, 134, 130), light=0, height=2)
    for y in (0, 47):
        s.box(0, y, size, 3, (118, 124, 120), light=0, height=2)
    s.put(np.clip(s.noise(40, 20) - 0.3, 0, 1) * 0.35, (78, 78, 68), rough=100)
    s.put(np.clip(s.down / 50 - 0.8, 0, 1) * 1.6, (70, 68, 58))

    s = sheet.strip("roof", 50, (86, 85, 82), rough=215, grain=0.05)
    s.weather(0.06, 70, 24)
    s.blots((112, 107, 98), 0.9, 0.5, 80, 26)
    s.blots((62, 64, 66), 1.6, 0.8, 50, 14, rough=80, spec=125)
    for x, y, w, h in ((180, 10, 60, 14), (300, 30, 74, 12), (690, 6, 52, 13), (850, 28, 66, 12)):
        s.dim(x, y, w, h, 0.84)
        s.dim(x, y + h, w, 1, 0.75)
    for k in range(8):
        s.dim(k * 128, 0, 3, 50, 0.74)
        s.dim(k * 128 + 3, 0, 2, 50, 1.12)
    s.runs(40, s.SOOT, 0, 0.5, 0.25, 5, 0.6)

    s = sheet.strip("sheet", 50, (106, 116, 108), rough=150, spec=112, grain=0.02)
    for k in range(16):
        s.dim(k * 64, 0, 64, 50, rng.uniform(0.88, 1.08))
    for k in (3, 11):  # clear sheets
        s.box(k * 64, 1, 64, 23, (132, 146, 144), 90, 125, light=60)
    s.ribs(128, 0.13)
    for x, y in ((130, 26), (460, 2), (840, 26)):
        s.box(x, y, 60, 22, (132, 134, 126))
        s.dim(x, y + 21, 60, 1, 0.7)
    s.dim(0, 0, size, 1, 0.7)
    s.dim(0, 24, size, 1, 0.66)
    s.blots(s.RUST, 1.0, 0.75, 34, 16)
    s.runs(90, s.RUST, 0.02, 0.6, 0.5, 4, 0.5)

    s = sheet.strip("concrete", 38, (130, 126, 116), grain=0.03)
    for y in range(4, 38, 5):  # board marks
        s.dim(0, y, size, 1, 0.94)
    s.weather(0.05, 60, 16)
    for k in range(4):
        s.dim(k * 256, 0, 3, 38, 0.72)
    s.dim(0, 0, size, 2, 1.10)
    s.blots(s.SOOT, 1.5, 0.35, 40, 14)
    s.runs(70, s.SOOT, 0, 0.3, 0.30, 5, 0.7)
    s.runs(16, s.RUST, 0.1, 0.4, 0.35, 2, 0.5)
    s.foot(0.2, 0.84)

    s = sheet.strip("dock", 68, (124, 119, 108), grain=0.025)
    s.weather(0.05, 60, 20)
    leaves = ((82, 106, 116), (126, 122, 108), (136, 118, 74), (92, 110, 96))
    for k in range(4):
        x = k * 256
        s.dim(x, 0, 2, 68, 0.74)
        s.box(x + 41, 11, 174, 57, (50, 50, 48), height=-1)
        s.box(x + 45, 12, 166, 4, (120, 118, 110), 140, height=1)  # roller box
        s.shutter(x + 53, 16, 150, 52, leaves[k])
        for i in range(3):
            s.box(x + 78 + i * 38, 31, 24, 5, (70, 84, 90), 48, 132, 0, 110 if k != 1 else 0, -2)
        if k == 1:  # half open: goods under lamps
            s.box(x + 53, 34, 150, 34, (92, 80, 58), 160, light=140, height=-3)
            s.dim(x + 53, 34, 150, 4, 0.5)
            for i in range(6):
                h = int(rng.integers(8, 20))
                s.box(x + 58 + i * 24, 68 - h, 19, h, np.array((128, 98, 62)) * rng.uniform(0.7, 1.1), light=70)
            s.box(x + 53, 32, 150, 2, (150, 134, 72), light=0, height=1)
        for a in (x + 41, x + 207):
            s.box(a, 40, 8, 28, (164, 138, 58), light=0, height=2)
            for y in range(42, 68, 8):
                s.box(a, y, 8, 4, (36, 35, 34))
            s.box(a - 9, 56, 9, 9, (32, 31, 31), 210, height=4)  # bumper
        s.box(x + 104, 3, 48, 2, (76, 78, 76), height=2)
        s.box(x + 108, 5, 40, 4, (214, 204, 170), light=225, height=2)
    s.runs(60, s.SOOT, 0, 0.2, 0.32, 5, 0.6)
    s.runs(24, s.RUST, 0.15, 0.1, 0.4, 3, 0.4)
    s.foot(0.16, 0.78)

    s = sheet.strip("hangar", 90, (88, 105, 112), rough=140, spec=112, grain=0.015)
    for k in range(8):
        s.dim(k * 128, 0, 128, 90, rng.uniform(0.92, 1.06))
    s.ribs(64, 0.09)
    s.weather(0.05, 70, 40)
    for k in range(8):
        x = k * 128
        s.steelwork(x + 16, 14, 97, 22, 6, 2, (122, 134, 136), lit=0.8, worn=0.04)
        s.dim(x + 14, 36, 101, 2, 0.6)
        for y in (54, 72):
            s.box(x + 7, y, 121, 2, (72, 86, 94), height=2)
            s.dim(x + 7, y + 2, 121, 1, 0.7)
        s.line(x + 10, 71, x + 124, 56, 2, (74, 88, 96), height=1)
        if k % 4 == 2:
            s.box(x + 40, 48, 44, 37, (70, 80, 84), height=1)
            s.box(x + 43, 50, 38, 35, (106, 118, 120), height=0)
            s.box(x + 48, 53, 28, 10, (70, 84, 90), 48, 132, light=120, height=-1)
            s.box(x + 74, 68, 4, 3, (180, 170, 130), metal=100, height=2)
        else:
            s.box(x + 112, 58, 5, 10, (40, 44, 46), height=2)
        s.box(x, 0, 6, 90, (42, 48, 52), light=0, height=-2)
        s.dim(x + 6, 0, 3, 90, 1.18)
    s.box(0, 0, size, 7, (62, 66, 67), 130, 115, 40, 0, 2)
    s.dim(0, 0, size, 1, 1.3)
    s.dim(0, 7, size, 2, 0.58)
    for k in range(32):  # hangers of the rail
        s.box(k * 32 + 10, 2, 10, 7, (84, 88, 88), height=3)
    s.runs(90, s.RUST, 0.08, 0.7, 0.38, 4, 0.3)
    s.box(0, 85, size, 5, (152, 128, 54), light=0, height=1)
    s.put((s.down > 85) & ((s.across + s.down * 2) % 32 < 16), (34, 34, 33))
    s.foot(0.10, 0.80)

    s = sheet.strip("entrance", 44, (148, 143, 131), grain=0.02)
    s.weather(0.04, 60, 20)
    for k in range(4):
        x = k * 256
        s.dim(x, 0, 2, 44, 0.76)
        s.box(x + 26, 4, 204, 40, (74, 76, 74), 120, height=-1)
        for i in range(6):
            s.box(x + 31 + i * 33, 6, 29, 8, (84, 92, 92), 45, 135, 0, 190 * rng.uniform(0.7, 1), -2)
        s.doors(x + 30, 15, 197, 29, (108, 112, 110), 6, 200, 0.92)
        s.box(x + 24, 3, 208, 2, (170, 164, 148), height=2)
        s.box(x + 9, 14, 8, 5, (220, 208, 172), light=215, height=2)
    s.dim(0, 0, size, 1, 1.12)

    s = sheet.strip("accent", 32, (72, 95, 102), rough=135, grain=0.015)
    s.weather(0.05, 60, 16)
    for k in range(16):
        s.dim(k * 64, 8, 1, 24, 0.72)
        s.dim(k * 64 + 1, 8, 1, 24, 1.12)
    s.box(0, 0, size, 8, (150, 150, 143), height=1)
    s.dim(0, 0, size, 1, 1.12)
    s.dim(0, 8, size, 1, 0.66)
    s.blots(s.RUST, 1.9, 0.6, 14, 7)
    s.runs(60, (52, 62, 64), 0.25, 0.3, 0.4, 4, 0.6)
    s.runs(24, s.RUST, 0.25, 0.4, 0.45, 2, 0.4)

    # Loading doors: eight pictures, 128 texels wide.
    s = sheet.strip("docks", 44, (124, 119, 108), grain=0.02)
    s.weather(0.04, 50, 16)
    for k in (0, 1):
        x = k * 128
        s.box(x + 14, 4, 100, 40, (48, 48, 46), height=-1)
        if k == 0:
            s.shutter(x + 20, 7, 88, 32, (152, 150, 140), 8)
            for i in range(3):
                s.box(x + 28 + i * 27, 17, 18, 4, (64, 78, 84), 48, 132, light=130, height=-2)
        else:
            s.box(x + 20, 7, 88, 32, (104, 92, 68), 150, light=165, height=-3)
            for i in range(4):
                s.box(x + 24 + i * 21, 11, 16, 1, (230, 222, 190), light=235)
                h = int(rng.integers(8, 19))
                s.box(x + 23 + i * 21, 39 - h, 18, h, np.array((130, 100, 64)) * rng.uniform(0.75, 1.1), light=80)
                s.dim(x + 23 + i * 21, 39 - h // 2, 18, 1, 0.6)
            s.box(x + 20, 7, 88, 3, (152, 150, 140), light=0, height=0)
        for a in (16, 98):
            s.box(x + a, 36, 14, 8, (30, 30, 30), 215, light=0, height=4)
        for a in (14, 109):
            for y in range(4, 36, 8):
                s.box(x + a, y, 5, 4, (166, 140, 58), height=1)
    s.box(256 + 10, 2, 108, 42, (34, 34, 34), 215, height=3)
    s.box(256 + 24, 8, 80, 33, (150, 146, 134), 110, light=0, height=0)
    for a in (24, 64):
        s.box(256 + a + 2, 10, 36, 29, (164, 160, 148), height=1)
        s.box(256 + a + 18, 8, 2, 33, (96, 96, 92), metal=80, height=2)
    s.box(256 + 63, 8, 2, 33, (56, 56, 54))
    s.box(384 + 8, 3, 112, 5, (112, 112, 106), height=2)
    s.shutter(384 + 12, 8, 104, 36, (106, 124, 128), 2)
    s.box(512 + 8, 3, 112, 41, (62, 70, 66), height=0)
    s.doors(512 + 12, 6, 104, 38, (92, 108, 96), 6, 120, 0.45, 2)
    s.box(640 + 38, 8, 46, 30, (92, 88, 80), height=1)
    s.doors(640 + 42, 10, 38, 28, (74, 90, 94), 1, 0, 0)
    s.box(640 + 50, 3, 22, 3, (226, 214, 176), light=220, height=2)
    for i in range(3):
        s.box(640 + 32 - i * 6, 38 + i * 2, 58 + i * 12, 2, np.array((150, 145, 132)) * (1 - 0.08 * i), height=3 - i)
    for a in (92, 108):
        s.box(640 + a, 26, 3, 14, (150, 130, 62), height=2)
    s.box(640 + 92, 26, 19, 2, (150, 130, 62), height=2)
    s.box(768 + 14, 4, 100, 40, (52, 52, 50), height=-1)
    s.box(768 + 18, 7, 92, 37, (112, 108, 84), 90, 125, light=120, height=-2)
    for i in range(15):
        s.dim(768 + 18 + i * 6, 7, 2, 37, 0.72)
    s.box(896 + 12, 5, 104, 39, (82, 92, 90), height=0)
    for a in (14, 66):
        s.box(896 + a, 7, 48, 37, (98, 110, 106), height=1)
        for y in range(10, 40, 3):
            s.box(896 + a + 5, y, 38, 1, (48, 54, 53), height=-1)
    s.runs(36, s.SOOT, 0, 0.15, 0.3, 4, 0.4)
    s.foot(0.12, 0.8)

    # Fronts of the offices and the gate: eight pictures.
    s = sheet.strip("front", 40, brick * 0.98, grain=0.025)
    s.courses(0, 40, 3, 102, 0.12)
    steel = np.array((130, 134, 130))
    s.box(8, 2, 112, 38, steel * 0.6, height=-1)
    for i in range(4):
        s.box(12 + i * 26.5, 4, 24, 8, (88, 96, 96), 45, 135, light=170, height=-2)
    s.doors(12, 17, 104, 23, steel, 4, 190, 0.9)
    s.box(2, 12, 124, 4, steel * 1.15, metal=30, height=4)
    s.box(6, 16, 116, 1, (232, 220, 184), light=230, height=3)
    s.arch(128 + 64, 17, 50, 14, 40, stone, height=2)
    s.arch(128 + 64, 17, 40, 11, 40, (54, 74, 66), height=-1)
    s.arch(128 + 64, 15, 36, 8, 16, (86, 88, 74), rough=50, light=150, height=-2)
    s.doors(128 + 26, 17, 76, 23, (56, 78, 70), 2, 0, 0)
    s.box(256 + 30, 1, 68, 39, stone, height=1)
    s.steelwork(256 + 36, 3, 56, 36, 4, 6, (134, 138, 130), lit=1, worn=0, vents=0)
    s.box(384 + 10, 8, 78, 21, stone, height=1)
    s.casement(384 + 14, 10, 70, 17, (150, 146, 132), 3, (), s.ROOMS[0], sill=stone * 1.05)
    s.box(384 + 100, 6, 14, 5, (226, 214, 176), light=225, height=3)
    s.doors(384 + 98, 14, 20, 26, (74, 88, 92), 1, 0, 0)
    s.box(512 + 24, 18, 80, 22, stone, height=1)
    s.doors(512 + 30, 20, 68, 20, (96, 70, 48), 2, 130, 0.6)
    s.spot(512 + 64, 9, 17, 8.5, stone, height=2)
    s.spot(512 + 64, 9, 14, 7, (212, 206, 188), light=140, height=1)
    s.line(512 + 64, 9, 512 + 64, 4, 1.6, (34, 33, 32), light=0)
    s.line(512 + 64, 9, 512 + 71, 11, 1.6, (34, 33, 32), light=0)
    s.box(640 + 4, 4, 120, 36, (62, 58, 54), height=-2)
    s.box(640 + 2, 2, 124, 4, (112, 120, 116), height=3)
    for i in range(7):
        a, tone = 640 + 14 + i * 16, ((128, 58, 48), (68, 88, 104), (52, 54, 52))[i % 3]
        for b in (-5, 5):
            s.spot(a + b, 33, 6, 5, (150, 150, 144), inner=0.74, height=0)
        s.line(a - 5, 33, a + 1, 27, 1.5, tone, height=1)
        s.line(a + 1, 27, a + 5, 33, 1.5, tone, height=1)
        s.box(a - 4, 24, 5, 1, (30, 29, 28))
    for i in range(2):
        s.casement(768 + 8 + i * 58, 9, 54, 20, (158, 154, 140), 2, (0.3,), s.ROOMS[i], sill=stone, curtain=0.9)
    for i in range(3):
        s.box(896 + 10 + i * 38, 12, 32, 18, (78, 60, 44), height=1)
        s.box(896 + 13 + i * 38, 14, 26, 14, (96, 92, 74))
        for j in range(5):
            s.box(896 + 14 + i * 38 + (j % 3) * 9, 15 + (j // 3) * 6, 7, 5, np.array((164, 158, 140)) * rng.uniform(0.8, 1.05))
    s.box(896 + 48, 6, 32, 3, (226, 214, 176), light=215, height=3)
    s.runs(40, s.SOOT, 0, 0.3, 0.3, 4, 0.4)

    s = sheet.strip("machines", 30, (134, 136, 131), rough=130, spec=115, metal=30, grain=0.015)
    s.machines()

    s = sheet.strip("duct", 12, (138, 142, 140), rough=110, spec=122, metal=70, grain=0.015)
    s.colour *= np.interp(np.arange(12), (0, 3, 7, 11), (0.86, 1.18, 0.92, 0.55))[:, None, None]
    for k in range(16):
        s.box(k * 64, 0, 5, 12, (112, 116, 114), height=2)
        s.dim(k * 64 + 5, 0, 3, 12, 0.7)
    s.runs(50, s.RUST, 0.2, 0.4, 0.4, 3, 0.6)

    s = sheet.strip("louvre", 12, (54, 58, 57), rough=150)
    for y in range(0, 12, 3):
        s.box(0, y, size, 1, (134, 140, 134), height=2)
        s.box(0, y + 1, size, 1, (92, 98, 94), height=1)
    for k in range(16):
        s.box(k * 64, 0, 5, 12, (116, 122, 116), height=2)
    s.runs(50, s.RUST, 0, 0.5, 0.4, 3, 0.6)

    s = sheet.strip("hazard", 8, (164, 138, 56), rough=150)
    s.hazard()

    s = sheet.strip("stack", 34, brick, grain=0.025)
    s.stack()

    s = sheet.strip("gallery", 24, (112, 118, 108), rough=150, grain=0.02)
    s.gallery()

    s = sheet.strip("coal", 12, (40, 40, 42), rough=130, spec=120, grain=0.10)
    s.heap(((62, 62, 66), (24, 24, 26)), 5, 4, 200)

    s = sheet.strip("scrap", 14, (84, 68, 56), rough=170, spec=115, grain=0.08)
    s.heap(((128, 82, 54), (132, 134, 132), (78, 92, 100), (62, 56, 52), (142, 120, 76)), 7, 4, 420)

    s = sheet.strip("goods", 14, (46, 44, 40), rough=190)
    for k in range(16):
        x, kind = k * 64, k // 4
        if kind == 0:
            for i in range(2):
                s.box(x + 1 + i * 32, 0, 30, 12, np.array((140, 110, 70)) * rng.uniform(0.8, 1.1), height=1)
                s.box(x + 1 + i * 32, 0, 30, 1, (156, 126, 84), height=2)
                s.box(x + 1 + i * 32, 6, 30, 1, (90, 70, 44))
                s.line(x + 3 + i * 32, 11, x + 29 + i * 32, 1, 1.6, (158, 128, 86), height=2)
        elif kind == 1:
            for j in range(3):
                for i in range(3):
                    s.spot(x + 12 + i * 20 + 4 * (j % 2), 2.2 + j * 3.9, 10, 2.3, np.array((158, 146, 118)) * rng.uniform(0.82, 1.08), height=1)
        elif kind == 2:
            for i in range(4):
                tone = np.array(((62, 86, 102), (128, 62, 46), (84, 96, 78), (142, 122, 66))[(k + i) % 4], float)
                s.box(x + 1 + i * 16, 0, 14, 13, tone, 110, 120, 30, height=2)
                s.dim(x + 3 + i * 16, 0, 3, 13, 1.25)
                s.dim(x + 11 + i * 16, 0, 4, 13, 0.7)
                for y in (4, 8):
                    s.dim(x + 1 + i * 16, y, 14, 1, 0.72)
        else:
            for j in range(4):
                for i in range(4):
                    s.box(x + i * 16, j * 3, 15, 2, np.array((160, 128, 86)) * rng.uniform(0.75, 1.1), height=1)
        s.box(x, 13, 64, 1, (104, 82, 54))

    s = sheet.strip("track", 14, (104, 99, 90), rough=215, grain=0.05)
    s.track()

    s = sheet.strip("lorry", 18, (150, 146, 134), rough=110, spec=120, grain=0.012)
    for i in range(32):
        s.dim(i * 4, 1, 1, 16, 0.82)
    s.box(0, 0, 128, 1, (112, 114, 112), metal=60, height=2)
    s.box(128, 0, 128, 18, (78, 96, 104), 190)
    s.colour[:, 128:256] *= (1 + 0.10 * np.sin(np.arange(128) * 0.35))[None, :, None]
    for i in range(9):
        s.box(134 + i * 14, 12, 2, 4, (168, 160, 132), height=2)
    s.colour[:, 256:384] = np.array((156, 158, 154)) * np.interp(np.arange(18), (0, 4, 10, 17), (0.9, 1.15, 0.85, 0.5))[:, None, None]
    s.props[:, 256:384] = (0, 130, 90, 90)
    for i in range(4):
        s.dim(256 + 30 * i + 4, 0, 2, 18, 0.72)
    s.box(256, 9, 128, 2, (132, 66, 50))
    for y in range(0, 16, 4):
        s.box(384, y, 128, 3, np.array((122, 96, 66)) * rng.uniform(0.85, 1.1), 190, height=1)
        s.box(384, y + 3, 128, 1, (56, 46, 36))
    for i in range(5):
        s.box(384 + i * 31, 0, 4, 18, (74, 76, 74), metal=30, height=2)
    s.box(0, 16, 512, 2, (52, 52, 51), 160, metal=0)
    for k, tone in ((4, (124, 56, 46)), (5, (74, 98, 88)), (6, (124, 56, 46))):
        x = k * 128
        s.box(x, 0, 128, 18, tone, 85, 130, height=0)
        s.dim(x, 0, 128, 1, 1.2)
        if k < 6:
            s.box(x + 14, 3, 48, 6, (56, 70, 78), 42, 138, height=-1)
            s.box(x + 64, 2, 2, 13, np.array(tone) * 0.55)
            s.box(x + 10, 2, 2, 13, np.array(tone) * 0.55)
            s.box(x + 56, 10, 6, 1, (170, 170, 162), metal=100)
            s.spot(x + 40, 18, 26, 6, (26, 26, 26), rough=210)
            s.spot(x + 40, 18, 12, 3, (128, 128, 122))
        else:
            s.box(x + 8, 2, 112, 6, (56, 70, 78), 42, 138, height=-1)
            for y in (10, 12):
                s.box(x + 34, y, 60, 1, (44, 40, 38))
            for a in (8, 100):
                s.box(x + a, 10, 20, 3, (224, 218, 196), 60, 135, light=120, height=1)
            s.box(x, 15, 128, 3, (112, 112, 108), metal=40, height=2)
    for a in (896, 960):
        s.box(a + 2, 1, 60, 15, (152, 148, 136), height=1)
        for b in (12, 48):
            s.box(a + b, 1, 2, 15, (92, 94, 92), metal=80, height=2)
        s.box(a + 4, 14, 12, 2, (140, 48, 40), light=90)
    s.runs(50, (84, 78, 68), 0.1, 0.5, 0.35, 3, 0.6)

    s = sheet.strip("cars", 24, (84, 83, 80), rough=210, grain=0.04)
    s.weather(0.06, 70, 12)
    for k in range(32):
        s.box(k * 32, 1, 2, 14, (160, 157, 145))
    s.cars(32, 1, 15)
    for k in range(16):
        s.box(k * 64 + 8, 20, 30, 1, (156, 153, 142))

    s = sheet.strip("fence", 10, (50, 50, 46), rough=190)
    for k in range(128):
        s.box(k * 8, 0, 3, 8, (92, 98, 94) if k % 4 else (124, 120, 110), 130, height=1 + (k % 4 == 0))
    s.box(0, 1, size, 1, (104, 110, 106), height=2)
    s.box(0, 7, size, 3, (126, 121, 110), 180, height=2)
    return sheet.done()


def paint_steel():
    """cwp_factory_02, 1024 texels square, top to bottom. s runs along a strip, t down it (0 top, 1 bottom).

    Old strips, 1.4 times as high as before (bays to a repeat in BAYS):
      clad       8 bays of ribbed sheet between posts, laps, replaced and rusty sheets, concrete foot
      cladwin    the same with a band of steel windows, 24 panes to a bay, broken and open ones
      rust       old sheets, rusted in patches, two laps with rows of bolts
      monitor    16 bays of dull glazing for roof lights, many panes replaced
      roof       ribbed roof sheets, sooty, patched; no objects, so any part of it may be used
      concrete   as in cwp_factory_01
      tank       pale plate: three courses of riveted or welded plates, rust from the seams, dirt at the foot
      column     bright cladding with two bands, straps, dents; lamps at s k/8 + 0.06 near the top
      pipe       ochre paint, a flange with bolts every 1/16
      steel      dark painted steel with rivets, rust at the edges
      furnace    sooty riveted plate with three hoops, cooling boxes between them
      control    8 bays of brick with a window of three lights, stone sill, coping
      signal     red over white bands, sooty
      glow       hot metal behind an open door: dark at t 0..0.25, brightest at the foot
    New strips. Those with cells hold separate pictures: picture k of n is quad(points, strip, 1 / n, k / n). The
    pictures are squeezed: the proportion wide : high they are meant for is given.
      shell      cooling tower: fine upright ribs, pale rim at t 0..0.06, algae and streaks; s once or twice round
      legs       foot of a cooling tower: slanting legs before the dark, water falling behind; 32 pairs
      stairs     tank side with rivets and two flights of stairs that climb to the right, each half a repeat long
      rack       side of a pipe rack: pipes in five colours over each other, a post every 1/8, dark behind
      flare      flame, tip at t 0, lit; may be used on both sides of crossed faces
      gallery, stack, machines, louvre, hazard, track, coal, scrap   as in cwp_factory_01
      ore        red-brown ore heap
      truss      lattice girder, dark behind, 32 fields
      doors      8 cells, 1.5 : 1: 0 tall sliding door with a glowing gap, 1 the same shut, 2 roller shutter, 3 small door
                 with a lamp, 4 louvred doors, 5 electric cabinets with lamps, 6 open bay with a ladle, lit, 7 brick arch,
                 dark inside
      lorry      8 cells that fill the whole face: 0..3 tank side 3 : 1 (white, ochre, grey, red), 4 cab side, front to the
                 left, 5 cab front, 6 tank end, 7 railway wagon side with ore
    """
    BAYS.update(gallery=16, legs=32, truss=32, rack=8, machines=16, louvre=16, doors=8, lorry=8)
    sheet = Canvas(1024, seed=33)
    rng, size = sheet.rng, sheet.size
    brick, stone = np.array((121, 79, 63)), np.array((142, 134, 120))

    def sheeting(name):
        s = sheet.strip(name, 78, (95, 111, 107), rough=155, spec=112, grain=0.02)
        for k in range(32):  # single sheets, some of them newer
            for y, h in ((5, 33), (38, 34)):
                s.dim(k * 32, y, 32, h, rng.uniform(0.88, 1.08) if rng.random() < 0.88 else 1.25)
        s.ribs(128, 0.12)
        s.dim(0, 37, size, 1, 0.62)
        s.dim(0, 38, size, 1, 1.12)
        for y in (6, 36, 66):
            s.colour[y, 4::16] *= 0.7
        s.weather(0.06, 60, 40)
        return s

    def frame(s):
        for k in range(8):
            s.box(k * 128, 0, 9, 78, (64, 72, 70), 140, 115, 30, 0, 2)
            s.dim(k * 128 + 2, 0, 2, 78, 1.25)
            s.dim(k * 128 + 9, 0, 4, 78, 0.64)
        s.box(0, 0, size, 5, (72, 80, 78), light=0, height=2)
        s.dim(0, 5, size, 2, 0.60)
        s.box(0, 70, size, 8, (114, 109, 99), 190, light=0, height=1)
        s.dim(0, 70, size, 1, 1.15)
        s.blots(s.RUST, 1.1, 0.75, 30, 16)
        s.runs(120, s.RUST, 0.05, 0.6, 0.42, 4, 0.4)
        s.runs(60, s.SOOT, 0.05, 0.4, 0.38, 6, 0.6)
        s.foot(0.2, 0.72)

    s = sheeting("clad")
    s.box(300, 20, 60, 17, (128, 126, 114))
    s.box(810, 39, 62, 30, (112, 122, 124))
    frame(s)

    s = sheeting("cladwin")
    for k in range(8):
        s.steelwork(k * 128 + 9, 15, 119, 23, 8, 3, (122, 130, 124), (62, 76, 80), 0.65, 160, 0.05, 0.6)
    s.dim(0, 38, size, 3, 0.56)
    s.box(0, 13, size, 2, (84, 92, 88), light=0, height=2)
    s.runs(80, s.RUST, 0.5, 0.03, 0.45, 4, 0.3)
    frame(s)

    s = sheet.strip("rust", 56, (112, 86, 70), rough=200, grain=0.04)
    for k in range(32):
        for y in (0, 28):
            s.dim(k * 32, y, 32, 28, rng.uniform(0.84, 1.12))
    s.ribs(128, 0.07)
    s.blots((128, 74, 46), 0.2, 0.7, 60, 30)
    s.blots((92, 97, 93), 0.9, 0.8, 70, 30)
    s.blots((74, 50, 38), 1.2, 0.7, 24, 12)
    for y in (0, 28):
        s.dim(0, y, size, 2, 0.62)
        s.dim(0, y + 2, size, 1, 1.15)
        s.rivets(y + 4, 16, 0.6)
    s.runs(120, (70, 46, 34), 0, 0.8, 0.4, 4, 0.4)
    s.foot(0.15, 0.8)

    s = sheet.strip("monitor", 50, (84, 92, 90))
    for k in range(16):
        s.steelwork(k * 64, 6, 64, 38, 4, 3, (106, 114, 109), (88, 98, 95), 0.7, 125, 0.06, 0.6)
        s.box(k * 64, 0, 3, 50, (92, 100, 96), light=0, height=2)
    s.put(np.clip(s.noise(36, 20), 0, 1) * 0.4, (72, 70, 62), rough=100)
    s.dim(0, 44, size, 2, 0.6)
    s.runs(50, s.RUST, 0, 0.1, 0.4, 3, 0.2)

    s = sheet.strip("roof", 56, (87, 82, 78), rough=195, grain=0.03)
    for k in range(16):
        for y in (0, 28):
            s.dim(k * 64, y, 64, 28, rng.uniform(0.86, 1.12))
    s.ribs(128, 0.09)
    s.dim(0, 28, size, 1, 0.68)
    for x, y in ((90, 6), (330, 32), (700, 4), (900, 30)):
        s.dim(x, y, 60, 20, (1.24, 1.22, 1.2))
    s.weather(0.08, 60, 40)
    s.blots(s.RUST, 1.2, 0.6, 40, 20)
    s.blots((52, 49, 47), 0.8, 0.5, 70, 40)
    s.runs(80, s.RUST, 0, 0.6, 0.35, 4, 0.5)

    s = sheet.strip("concrete", 34, (130, 126, 116), grain=0.03)
    for y in range(4, 34, 5):
        s.dim(0, y, size, 1, 0.94)
    s.weather(0.06, 60, 16)
    for k in range(4):
        s.dim(k * 256, 0, 2, 34, 0.76)
    s.dim(0, 0, size, 2, 1.08)
    s.blots(s.SOOT, 1.3, 0.4, 40, 14)
    s.runs(70, s.SOOT, 0, 0.3, 0.32, 5, 0.7)
    s.runs(24, s.RUST, 0.1, 0.4, 0.4, 3, 0.5)
    s.foot(0.2, 0.82)

    def plates(s, count=16):
        """Three courses of plates, joints staggered, rivets along the seams."""
        rows = [round(i * s.pixels / 3) for i in range(4)]
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            for k in range(count):
                x = (k + 0.5 * (i % 2)) * size / count
                s.dim(x, a, size / count, b - a, rng.uniform(0.94, 1.05))
                s.dim(x, a, 2, b - a, 0.78)
            if i:
                s.dim(0, a, size, 1, 0.70)
                s.dim(0, a + 1, size, 1, 1.08)
                s.rivets(a + 2, 8, 0.80)
        s.weather(0.05, 60, 40)
        for a in rows[:3]:
            s.runs(26, s.RUST, a / s.pixels, 0.04, 0.55, 5, 0.32)

    pale = (160, 157, 146)
    s = sheet.strip("tank", 56, pale, rough=135, spec=115, grain=0.015)
    plates(s)
    s.box(0, 0, size, 3, (116, 116, 109), height=2)
    s.dim(0, 3, size, 1, 0.66)
    s.blots(s.RUST, 1.9, 0.6, 16, 8)
    s.runs(70, s.SOOT, 0.04, 0.2, 0.28, 6, 0.8)
    s.foot(0.25, 0.70)

    s = sheet.strip("column", 56, (142, 145, 144), rough=105, spec=130, metal=70, grain=0.012)
    for k in range(16):
        s.dim(k * 64, 0, 64, 28, rng.uniform(0.92, 1.06))
        s.dim(k * 64 + 32, 28, 64, 28, rng.uniform(0.92, 1.06))
        s.dim(k * 64, 5, 1, 23, 0.72)
        s.dim(k * 64 + 32, 33, 1, 23, 0.72)
    for y in (0, 28):
        s.box(0, y, size, 5, (94, 98, 99), height=2)
        s.dim(0, y + 5, size, 1, 0.62)
        s.rivets(y + 2, 16, 1.3)
        s.dim(0, y + 16, size, 1, 0.76)
    s.weather(0.05, 60, 30)
    s.runs(80, s.SOOT, 0.05, 0.5, 0.32, 5, 0.5)
    s.runs(30, s.RUST, 0.1, 0.5, 0.45, 3, 0.4)
    for k in range(8):
        s.box(k * 128 + 51, 6, 20, 6, (212, 202, 168), light=230)

    s = sheet.strip("pipe", 28, (150, 134, 88), rough=135, grain=0.015)
    s.weather(0.05, 50, 14)
    s.dim(0, 20, size, 8, 0.86)
    s.blots(s.RUST, 1.5, 0.7, 20, 9)
    for k in range(16):
        s.box(k * 64, 0, 10, 28, (122, 110, 76), metal=30, height=3)
        s.dim(k * 64 + 4, 0, 2, 28, 0.55)
        s.dim(k * 64 + 10, 0, 3, 28, 0.66)
        for y in range(2, 28, 5):
            s.box(k * 64 + 2, y, 6, 2, (74, 68, 54), height=4)
    s.runs(40, s.RUST, 0.1, 0.4, 0.5, 3, 0.6)

    s = sheet.strip("steel", 30, (68, 72, 73), rough=145, spec=115, metal=40, grain=0.02)
    s.weather(0.07, 40, 12)
    s.dim(0, 0, size, 2, 1.25)
    s.dim(0, 26, size, 4, 0.78)
    s.rivets(4, 16, 1.35)
    s.rivets(24, 16, 1.25)
    s.blots(s.RUST, 1.3, 0.65, 22, 9)
    s.runs(50, s.RUST, 0, 0.5, 0.4, 3, 0.6)

    s = sheet.strip("furnace", 44, (80, 75, 73), rough=180, grain=0.03)
    s.blots((104, 74, 58), 0.4, 0.6, 60, 26)
    s.blots((48, 46, 46), 0.4, 0.7, 50, 30)
    for i in range(3):
        y = round(i * 44 / 3)
        for k in range(32):  # cooling boxes
            s.box(k * 32 + 8, y + 7, 14, 4, np.array((92, 80, 70)) * rng.uniform(0.75, 1.15), height=2)
            s.dim(k * 32 + 8, y + 11, 14, 1, 0.5)
        s.box(0, y, size, 4, (62, 57, 54), 140, metal=30, height=3)
        s.dim(0, y, size, 1, 1.35)
        s.dim(0, y + 4, size, 1, 0.55)
        s.rivets(y + 2, 8, 1.4)
    s.runs(90, (112, 76, 54), 0, 0.8, 0.45, 4, 0.3)
    s.runs(40, (40, 38, 38), 0, 0.5, 0.45, 6, 0.6)

    s = sheet.strip("control", 56, brick * 1.04, grain=0.025)
    s.courses(4, 56, 3, 102, 0.12)
    s.weather(0.05, 60, 40)
    for k in range(8):
        x = k * 128
        s.box(x + 18, 10, 92, 3, (150, 142, 126), height=2)
        s.casement(x + 20, 13, 88, 27, (156, 154, 143), 3, (0.3,), s.room(0.75), sill=(152, 144, 128), blind=0.4, tilt=0.2)
        if k % 4 == 3:
            s.box(x + 116, 5, 5, 51, (80, 88, 86), height=3)
    s.moulding(0, (1.14, 1.04, 0.92, 0.80, 0.60), stone)
    s.runs(60, s.SOOT, 0.08, 0.7, 0.38, 4, 0.35)
    s.foot(0.14, 0.76)

    s = sheet.strip("signal", 44, (158, 154, 144), grain=0.02)
    s.box(0, 0, size, 22, (136, 56, 45))
    for k in range(16):
        s.dim(k * 64, 0, 1, 44, 0.84)
    s.weather(0.06, 50, 30)
    s.blots(s.SOOT, 0.9, 0.5, 60, 30)
    s.runs(70, s.SOOT, 0, 0.5, 0.4, 6, 0.6)
    s.runs(40, (118, 60, 48), 0.5, 0.03, 0.35, 4, 0.35)

    s = sheet.strip("glow", 30, (84, 46, 34))
    heat = np.clip(s.down / 30 - 0.22 + 0.05 * s.noise(50, 8), 0, 1)
    s.put(heat * 3, (142, 66, 34))
    s.put(heat * 1.7 - 0.5, (196, 110, 46))
    s.put(heat * 2.4 - 1.35, (226, 168, 88))
    s.light[:] = np.clip(heat * 330, 0, 235)
    for k in range(32):
        s.dim(k * 32, 0, 3, 14, 0.7)

    # Cooling tower.
    s = sheet.strip("shell", 38, (146, 143, 133), grain=0.02)
    s.ribs(128, 0.05)
    s.dim(0, 13, size, 1, 0.90)
    s.dim(0, 26, size, 1, 0.90)
    s.weather(0.05, 80, 40)
    s.blots((92, 96, 80), 0.9, 0.45, 70, 30)
    s.runs(150, s.SOOT, 0.04, 0.4, 0.40, 9, 0.8)
    s.runs(50, (172, 170, 160), 0.1, 0.4, 0.35, 7, 0.6)
    s.box(0, 0, size, 2, (162, 159, 149), height=3)
    s.dim(0, 2, size, 1, 0.62)
    s.foot(0.2, 0.8)

    s = sheet.strip("legs", 12, (42, 46, 48), rough=150)
    s.put(np.clip(s.noise(4, 40) - 0.3, 0, 1) * 0.6, (104, 116, 120))
    for k in range(32):
        s.line(k * 32, 12, k * 32 + 16, 0, 4, (142, 138, 128), rough=180, height=3)
        s.line(k * 32 + 16, 0, k * 32 + 32, 12, 4, (126, 122, 113), rough=180, height=3)
    s.box(0, 0, size, 2, (146, 142, 132), 180, height=3)
    s.box(0, 11, size, 1, (120, 117, 107), 180, height=3)

    s = sheet.strip("stairs", 36, pale, rough=135, spec=115, grain=0.015)
    plates(s)
    s.foot(0.2, 0.72)
    for a in (0, 512):
        s.line(a + 14, 38, a + 494, 2, 4, (112, 110, 102), height=0)  # shadow
        s.line(a + 8, 36.5, a + 488, 0.5, 2.6, (64, 70, 70), rough=140, metal=30, height=3)
        s.line(a + 8, 31, a + 488, -5, 1.2, (84, 90, 88), rough=140, height=3)
        for i in range(20):
            x = a + 8 + i * 24
            s.box(x, 31 - i * 1.8, 2, 6, (76, 82, 80), height=3)
    s.box(0, 0, size, 2, (112, 112, 105), height=3)

    s = sheet.strip("rack", 26, (40, 42, 42), rough=170)
    s.weather(0.10, 40, 10)
    for y, h, tone in ((1, 5, (150, 134, 88)), (7, 3, (160, 157, 146)), (11, 4, (116, 82, 62)), (16, 5, (128, 134, 134)), (22, 2, (92, 104, 88))):
        s.box(0, y, size, h, tone, 120, 122, 30, 0, 2)
        s.colour[y:y + h] *= np.linspace(1.2, 0.62, h)[:, None, None]
        for x in rng.integers(0, size, 9):
            s.box(x, y - 0.4, 5, h + 0.8, np.array(tone) * 0.72, height=3)
            s.dim(x + 5, y, 2, h, 0.6)
    s.runs(60, s.RUST, 0, 0.8, 0.45, 4, 0.2)
    for k in range(8):
        s.box(k * 128, 0, 9, 26, (74, 79, 79), 140, 115, 30, 0, 4)
        s.dim(k * 128 + 9, 0, 4, 26, 0.55)
    for y in (6, 15, 21):
        s.box(0, y, size, 1, (30, 31, 31), height=0)

    s = sheet.strip("flare", 14, (150, 62, 30), rough=200, spec=40)
    fire = np.clip(s.down / 14 + 0.22 * s.noise(20, 14), 0, 1)
    s.put(fire * 1.5, (206, 112, 44))
    s.put(fire * 2 - 1, (240, 206, 130))
    s.light[:] = 120 + 130 * fire

    s = sheet.strip("gallery", 24, (108, 112, 104), rough=150, grain=0.02)
    s.gallery()
    s = sheet.strip("stack", 28, brick, grain=0.025)
    s.stack()
    s = sheet.strip("machines", 26, (128, 131, 127), rough=130, spec=115, metal=30, grain=0.015)
    s.machines()

    s = sheet.strip("louvre", 10, (52, 55, 54), rough=150)
    for y in range(0, 10, 3):
        s.box(0, y, size, 1, (124, 130, 124), height=2)
        s.box(0, y + 1, size, 1, (84, 90, 86), height=1)
    for k in range(16):
        s.box(k * 64, 0, 5, 10, (104, 110, 105), height=2)
    s.runs(60, s.RUST, 0, 0.5, 0.45, 3, 0.6)

    s = sheet.strip("hazard", 8, (160, 134, 56), rough=150)
    s.hazard()
    s = sheet.strip("coal", 12, (40, 40, 42), rough=130, spec=120, grain=0.10)
    s.heap(((62, 62, 66), (24, 24, 26)), 5, 4, 200)
    s = sheet.strip("scrap", 14, (84, 68, 56), rough=170, spec=115, grain=0.08)
    s.heap(((128, 82, 54), (132, 134, 132), (78, 92, 100), (62, 56, 52), (142, 120, 76)), 7, 4, 420)
    s = sheet.strip("ore", 10, (108, 68, 50), rough=210, grain=0.09)
    s.heap(((134, 88, 64), (78, 50, 40)), 6, 4, 160)
    s = sheet.strip("track", 14, (98, 92, 84), rough=215, grain=0.05)
    s.track()

    s = sheet.strip("truss", 12, (44, 46, 46), rough=170)
    for k in range(32):
        a, b = (10, 2) if k % 2 else (2, 10)
        s.line(k * 32, a, k * 32 + 32, b, 3, (92, 98, 97), rough=140, height=2)
        s.box(k * 32, 0, 3, 12, (86, 92, 91), height=2)
    s.box(0, 0, size, 2, (104, 110, 108), 140, height=3)
    s.box(0, 10, size, 2, (80, 85, 84), 140, height=3)
    s.runs(40, s.RUST, 0, 0.5, 0.45, 3, 0.6)

    # Doors: eight pictures, 128 texels wide.
    s = sheet.strip("doors", 30, (92, 107, 103), rough=155, spec=112, grain=0.02)
    s.ribs(128, 0.10)
    for k in (0, 1):
        x = k * 128
        s.box(x + 6, 0, 116, 30, (50, 54, 54), light=0, height=-1)
        for a, w in ((10, 40), (78, 40)) if k == 0 else ((10, 54), (64, 54)):
            s.box(x + a, 3, w, 27, (78, 90, 90), height=1)
            s.line(x + a + 2, 29, x + a + w - 2, 4, 2, (98, 110, 108), height=2)
            s.box(x + a, 3, 2, 27, (102, 112, 110), height=2)
        s.box(x + 2, 0, 124, 3, (104, 108, 104), height=3)
    s.box(50, 3, 28, 27, (178, 88, 40), light=190, height=-3)
    s.box(50, 15, 28, 15, (224, 156, 78), light=235, height=-3)
    s.box(256 + 8, 0, 112, 3, (120, 122, 116), height=2)
    s.shutter(256 + 12, 3, 104, 27, (136, 122, 84), 2)
    s.box(384 + 40, 7, 44, 23, (66, 70, 70), height=1)
    s.doors(384 + 44, 8, 36, 22, (128, 88, 58), 1, 0, 0)
    s.box(384 + 52, 3, 20, 3, (224, 212, 174), light=225, height=2)
    for a in (12, 66):
        s.box(512 + a, 2, 50, 28, (108, 116, 110), height=1)
        for y in range(5, 27, 3):
            s.box(512 + a + 5, y, 40, 1, (46, 50, 49), height=-1)
    for i in range(4):
        s.box(640 + 6 + i * 30, 4, 27, 26, np.array((126, 130, 120)) * rng.uniform(0.9, 1.05), height=2)
        s.box(640 + 12 + i * 30, 8, 14, 3, (60, 70, 70), light=90)
        s.box(640 + 27 + i * 30, 16, 2, 5, (50, 52, 50), height=3)
        s.box(640 + 12 + i * 30, 24, 14, 3, (70, 74, 70))
    s.box(768 + 6, 2, 116, 28, (74, 46, 34), light=70, height=-3)
    s.box(768 + 6, 20, 116, 10, (120, 66, 38), light=120, height=-3)
    s.box(768 + 44, 11, 40, 16, (44, 38, 36), light=0, height=0)
    s.box(768 + 46, 9, 36, 3, (240, 190, 104), light=240, height=0)
    s.box(768 + 62, 2, 3, 8, (38, 36, 35), light=0)
    s.box(896, 0, 128, 30, brick, light=0, height=0)
    for y in range(0, 30, 3):
        s.dim(896, y, 128, 1, 0.82)
    s.arch(896 + 64, 12, 52, 10, 30, stone, height=2)
    s.arch(896 + 64, 12, 42, 8, 30, (30, 29, 29), rough=190, height=-3)
    s.runs(50, s.RUST, 0, 0.3, 0.4, 3, 0.5)

    # Tank lorries and a wagon.
    s = sheet.strip("lorry", 14, (150, 146, 134), rough=95, spec=128, grain=0.012)
    round_ = np.interp(np.arange(14), (0, 3, 8, 13), (0.9, 1.18, 0.85, 0.48))[:, None, None]
    for k, tone in enumerate(((160, 160, 152), (156, 134, 82), (118, 124, 126), (132, 56, 46))):
        s.colour[:, k * 128:k * 128 + 128] = np.array(tone) * round_
        for i in range(4):
            s.dim(k * 128 + i * 32 + 2, 0, 2, 14, 0.72)
        s.dim(k * 128, 7, 128, 1, 0.62)
        s.box(k * 128 + 56, 0, 16, 1, (76, 78, 76), height=3)
    s.box(512, 0, 256, 14, (120, 60, 48), height=0)
    s.box(512 + 14, 2, 48, 5, (56, 70, 78), 42, 138, height=-1)
    s.box(512 + 64, 1, 2, 11, (66, 34, 28))
    s.spot(512 + 40, 14, 26, 5, (26, 26, 26), rough=210)
    s.spot(512 + 40, 14, 12, 2.5, (128, 128, 122))
    s.box(640 + 8, 1, 112, 5, (56, 70, 78), 42, 138, height=-1)
    for a in (8, 100):
        s.box(640 + a, 8, 20, 2, (224, 218, 196), 60, 135, light=120, height=1)
    s.box(640, 11, 128, 3, (112, 112, 108), metal=40, height=2)
    s.spot(768 + 64, 7, 62, 6.8, (158, 158, 150), height=1)
    s.spot(768 + 64, 7, 36, 4, (112, 114, 110), inner=0.8, height=2)
    s.box(896, 0, 128, 14, (94, 76, 64), 180, height=0)
    s.box(896, 0, 128, 2, (108, 68, 50), 210)
    for i in range(8):
        s.box(896 + i * 16, 2, 3, 10, (120, 98, 80), height=2)
        s.dim(896 + i * 16 + 3, 2, 2, 10, 0.6)
    s.box(896, 12, 128, 2, (44, 42, 41))
    s.runs(50, s.RUST, 0.1, 0.5, 0.4, 3, 0.5)
    return sheet.done()


# ---------------------------------------------------------------- shapes

class Part(kit.Part):
    """kit.Part with walls fitted to whole bays, plus round, sloping and arched shapes."""

    def __init__(self, sheet, level):
        super().__init__(sheet)
        self.level = level
        self.round = (12, 8, 6)[level]

    def fit(self, strip, length, height):
        """Repeats that keep the strip's texels square, rounded to whole bays."""
        pixels, bays = self.sheet.strips[strip][1], BAYS.get(strip, 0)
        raw = length * pixels / (self.sheet.size * height)
        return max(1, round(raw * bays)) / bays if bays else raw

    def side(self, a, b, z0, z1, strip, storeys=1):
        self.wall(a, b, z0, z1, strip, self.fit(strip, math.dist(a, b), (z1 - z0) / storeys), storeys)

    def box(self, x0, y0, x1, y1, z0, z1, strip, ends=None, back=None, top=None, storeys=1, below=False):
        ends, back = ends or strip, back or strip
        self.side((x0, y0), (x1, y0), z0, z1, strip, storeys)
        self.side((x1, y0), (x1, y1), z0, z1, ends, storeys)
        self.side((x1, y1), (x0, y1), z0, z1, back, storeys)
        self.side((x0, y1), (x0, y0), z0, z1, ends, storeys)
        if top:
            self.quad([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top, self.fit(top, x1 - x0, 0.2))
        if below:
            self.quad([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], top or strip, 0.2)

    def flat(self, x0, y0, x1, y1, z, strip, lip=0.012, high=0.03, roof="roof"):
        """Flat roof slab standing a little proud of the walls below it."""
        self.box(x0 - lip, y0 - lip, x1 + lip, y1 + lip, z, z + high, strip, top=roof, below=self.level == 0)

    def poly(self, points, strip, axis, span, z0, z1, repeat):
        """Flat upright face of any convex outline; axis 0 or 1 is the one that runs along it."""
        self.face(points, [self.sheet.uv(strip, (p[axis] - span[0]) / (span[1] - span[0]) * repeat,
                                         1 - (p[2] - z0) / (z1 - z0)) for p in points])

    def gabled(self, x0, y0, x1, y1, eave, ridge, roof, gable):
        """Pitched roof with its ridge along x."""
        ym, rep = (y0 + y1) / 2, self.fit(roof, x1 - x0, 0.2)
        self.quad([(x0, y0, eave), (x1, y0, eave), (x1, ym, ridge), (x0, ym, ridge)], roof, rep)
        self.quad([(x1, y1, eave), (x0, y1, eave), (x0, ym, ridge), (x1, ym, ridge)], roof, rep)
        self.poly([(x1, y0, eave), (x1, y1, eave), (x1, ym, ridge)], gable, 1, (y0, y1), eave - 0.1, ridge + 0.1, 0.5)
        self.poly([(x0, y1, eave), (x0, y0, eave), (x0, ym, ridge)], gable, 1, (y0, y1), eave - 0.1, ridge + 0.1, 0.5)

    def drum(self, x, y, z0, z1, r0, strip, r1=None, cap=None, rows=1, sides=None, repeat=None):
        self.cylinder(x, y, z0, z1, r0, r0 if r1 is None else r1, sides or self.round, strip, repeat or 1, cap, rows)

    def cone(self, x, y, z0, z1, r, strip, sides=None):
        self.band(x, y, (r, z0), (0, z1), sides or self.round, strip)

    def dome(self, x, y, z, r, high, strip):
        """Half ellipsoid on a drum of radius r."""
        rings, n = (3, 2, 1)[self.level], self.round
        for j in range(rings):
            e0, e1 = math.pi / 2 * j / rings, math.pi / 2 * (j + 1) / rings
            self.band(x, y, (r * math.cos(e0), z + high * math.sin(e0)), (r * math.cos(e1), z + high * math.sin(e1)), n, strip)

    def ball(self, x, y, z, r, strip):
        rings, n = (7, 4, 3)[self.level], (12, 8, 5)[self.level]
        for j in range(rings):
            e0, e1 = math.pi * j / rings, math.pi * (j + 1) / rings
            self.band(x, y, (r * math.sin(e0), z - r * math.cos(e0)), (r * math.sin(e1), z - r * math.cos(e1)), n, strip,
                      (1 - j / rings, 1 - (j + 1) / rings))

    def band(self, x, y, low, high, n, strip, rows=(1.0, 0.0)):
        """Ring of faces between two (radius, height) pairs; a radius of 0 makes triangles."""
        uv = self.sheet.uv
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            spots = [(low, a0, k, rows[0]), (low, a1, k + 1, rows[0]), (high, a1, k + 1, rows[1]), (high, a0, k, rows[1])]
            if low[0] < 1e-6:
                spots.pop(0)
            elif high[0] < 1e-6:
                spots.pop(2)
            self.face([(x + c[0] * math.cos(a), y + c[0] * math.sin(a), c[1]) for c, a, _, _ in spots],
                      [uv(strip, i / n, t) for _, _, i, t in spots])

    def tube(self, a, b, r, strip, sides=4, caps=None):
        """Bar or pipe between any two points, faces outwards; caps closes the ends."""
        a, b = np.array(a, float), np.array(b, float)
        length = np.linalg.norm(b - a)
        along = (b - a) / length
        guide = np.array([0, 0, 1.0]) if abs(along[2]) < 0.9 else np.array([0, 1.0, 0])
        u = np.cross(along, guide)
        u /= np.linalg.norm(u)
        v = np.cross(along, u)
        turn = math.pi / sides
        ring = [r * (math.cos(turn + 2 * math.pi * k / sides) * u + math.sin(turn + 2 * math.pi * k / sides) * v) for k in range(sides)]
        for k in range(sides):
            c, d = ring[k], ring[(k + 1) % sides]
            self.quad([a + c, a + d, b + d, b + c], strip, max(length, 0.2))
        if caps:
            spot = [self.sheet.uv(caps, 0.5 + 0.05 * math.cos(2 * math.pi * k / sides), 0.5 + 0.3 * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
            self.face([b + c for c in ring], spot)
            self.face([a + c for c in reversed(ring)], spot)

    def arch(self, x0, x1, eave, rise):
        """Outline of an arched roof from left to right; the middle piece is the skylight."""
        half = (5, 3, 2)[self.level]
        gap = math.radians(13)
        left = [(math.pi / 2 - gap) * i / half for i in range(half + 1)]
        angles = left + [math.pi - a for a in reversed(left)]
        xm, r = (x0 + x1) / 2, (x1 - x0) / 2
        return [(xm - r * math.cos(a), eave + rise * math.sin(a)) for a in angles]

    def vault(self, x0, y0, x1, y1, eave, rise, roof, light, front, back):
        line = self.arch(x0, x1, eave, rise)
        rep = self.fit(roof, y1 - y0, 0.2)
        for i, ((xa, za), (xb, zb)) in enumerate(zip(line, line[1:])):
            middle = i == len(line) // 2 - 1
            self.quad([(xa, y1, za), (xa, y0, za), (xb, y0, zb), (xb, y1, zb)], light if middle else roof,
                      self.fit(light, y1 - y0, 0.13) if middle else rep)
        rim = [line[0]] + line[:0:-1]
        self.poly([(x, y0, z) for x, z in rim], front, 0, (x0, x1), eave, eave + rise * 1.02, 0.5)
        rim = [line[-1]] + line[:-1]
        self.poly([(x, y1, z) for x, z in rim], back, 0, (x0, x1), eave, eave + rise * 1.02, 0.5)

    def portal(self, x0, x1, y0, y1, eave, rise, wide, strip):
        """Raised rim over the front of an arched hall."""
        inner = self.arch(x0, x1, eave, rise)
        outer = self.arch(x0 - wide, x1 + wide, eave, rise + wide)
        for (a, b), (c, d) in zip(zip(inner, inner[1:]), zip(outer, outer[1:])):
            self.quad([(a[0], y0, a[1]), (b[0], y0, b[1]), (d[0], y0, d[1]), (c[0], y0, c[1])], strip, 0.1)
            self.quad([(b[0], y1, b[1]), (a[0], y1, a[1]), (c[0], y1, c[1]), (d[0], y1, d[1])], strip, 0.1)
            self.quad([(c[0], y1, c[1]), (c[0], y0, c[1]), (d[0], y0, d[1]), (d[0], y1, d[1])], strip, 0.1)
            self.quad([(a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1])], strip, 0.1)

    def done(self):
        return [self.finish("part%d" % self.level, sharp=52)]


# ---------------------------------------------------------------- buildings

MODELS = {
    "cwp_factory_sawtooth_01": (kit.model("factory_sawtooth"), "cwp_factory_01"),
    "cwp_factory_heavy_01": (kit.model("factory_heavy"), "cwp_factory_02"),
    "cwp_factory_chemical_01": (kit.model("factory_chemical"), "cwp_factory_02"),
    "cwp_factory_light_01": (kit.model("factory_light"), "cwp_factory_01"),
    "cwp_factory_vehicle_01": (kit.model("factory_vehicle"), "cwp_factory_01"),
    "cwp_power_coal_01": (kit.model("power_coal"), "cwp_factory_02"),
    "cwp_power_nuclear_01": (kit.model("power_nuclear"), "cwp_factory_02"),
    "cwp_power_hydro_01": (kit.model("power_hydro"), "cwp_factory_01"),
}


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/cwp_industry"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheets = {"cwp_factory_01": paint_masonry(), "cwp_factory_02": paint_steel()}
    for name, sheet in sheets.items():
        sheet.save(out, name)
    for name, (build, texture) in MODELS.items():
        if not kit.wanted(name):
            continue
        levels = [build(sheets[texture], i) for i in range(3)]
        spots = levels[0][1]
        kit.publish(out, name, texture, [objects for objects, _ in levels], yard="factory", yard_half=1.0, world_half=1.4,
                    locators=spots, attach={key: SMOKE for key in spots} if spots else None, source="factories.py")


if __name__ == "__main__":
    main()
