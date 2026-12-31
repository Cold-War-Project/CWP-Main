"""Dossier on the map table: manila wallet with a string tie, typed sheets, clipped photograph, ballpoint pen.

    blender --background --factory-startup --python tools/3d/desk_folder.py -- [OUT_DIR]

Takes the place of the letter and fountain pen beside the paper map. The table's things are drawn with FLATLIGHT: the
game shows their diffuse texture as it is, without any light. So light, shadow and gloss are baked into the texture
here, and the shadow on the table is a see-through plane, like vanilla's. Normal and properties textures would do nothing.

Space: x right (east), y up the map (north), z up; the locator makes 1 unit 100 map units. The light comes from the upper left.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy
import numpy as np

import dds
import kit
import look
import pdxblender

NAME = "cwp_desk_folder_01"
SIZE, FINE = 1024, 2  # painted and baked at FINE times the size, then averaged
PAD = 0.16  # units round every picture; the sides of a plate are unfolded into it
SHADOW = (-17.0, -12.5, 28.5, 11.5)  # the plane of the shadow, x0 y0 x1 y1
SHADOW_Z = 0.05  # vanilla's height for it
FIT, ASIDE = 0.875, 1.4  # everything is built larger, then brought to vanilla's size and place; heights stay, to keep the layers apart
MANILA, PAPER, INK = (142, 112, 70), (154, 143, 119), (52, 51, 52)
RED, STRING, TEAL = (134, 34, 28), (150, 132, 98), (22, 78, 88)

# Pictures: width and height in units, and how fine they are against the rest
PICTURES = {"cover": (20.6, 14.0, 1), "flap": (6.3, 13.0, 1), "back": (20.6, 3.0, 0.8), "low1": (17.0, 3.2, 1), "low2": (17.0, 3.2, 1), "high": (13.0, 2.4, 0.9),
            "loose1": (7.0, 11.6, 1), "loose2": (7.0, 11.6, 0.75), "photo": (3.7, 4.7, 1.15), "pen": (12.0, 2.8, 1), "clasp": (3.6, 0.36, 1),
            "disc1": (1.7, 1.7, 1.1), "disc2": (1.7, 1.7, 1.1), "string": (28.0, 0.62, 1), "clip1": (10.5, 0.45, 1), "clip2": (10.5, 0.45, 1)}


# ---------------------------------------------------------------- texture

class Patch:
    """One picture on the sheet. x and y are in units from its lower left corner."""

    def __init__(self, sheet, left, top, size, scale):
        self.sheet, self.left, self.top, self.size, self.scale = sheet, left, top, size, scale
        w, h = (int(math.ceil((v + 2 * PAD) * scale)) for v in size)
        self.box = (slice(top * FINE, (top + h) * FINE), slice(left * FINE, (left + w) * FINE))
        self.colour, self.props, self.height = sheet.colour[self.box], sheet.props[self.box], sheet.height[self.box]
        self.fine = scale * FINE
        self.x = (np.arange(w * FINE) + 0.5)[None, :] / self.fine - PAD
        self.y = (h * FINE - np.arange(h * FINE) - 0.5)[:, None] / self.fine - PAD

    def uv(self, x, y):
        h = int(math.ceil((self.size[1] + 2 * PAD) * self.scale))
        return (self.left + (x + PAD) * self.scale) / SIZE, 1 - (self.top + h - (y + PAD) * self.scale) / SIZE

    def noise(self, long, tall=None):
        """Soft noise with blots of about long x tall units."""
        h, w = self.height.shape
        fx, fy = np.fft.fftfreq(w) * long * self.fine, np.fft.fftfreq(h)[:, None] * (tall or long) * self.fine
        n = np.fft.ifft2(np.fft.fft2(self.sheet.rng.normal(size=(h, w))) * np.exp(-9 * (fx ** 2 + fy ** 2))).real
        return n / n.std()

    def soft(self, mask, width):
        """Blur by about width units."""
        h, w = mask.shape
        fx, fy = np.fft.fftfreq(w) * width * self.fine, np.fft.fftfreq(h)[:, None] * width * self.fine
        return np.fft.ifft2(np.fft.fft2(mask) * np.exp(-9 * (fx ** 2 + fy ** 2))).real

    def put(self, share, colour, rough=None, metal=None, height=None):
        share = np.clip(np.broadcast_to(share, self.height.shape), 0, 1)
        self.colour += share[..., None] * (np.array(colour, float) - self.colour)
        for layer, value in ((self.props[..., 0], rough), (self.props[..., 1], metal), (self.height, height)):
            if value is not None:
                layer += share * (value - layer)

    def rect(self, x0, y0, x1, y1, turn=0.0, edge=None):
        """Share of a rectangle, turned about its middle."""
        cx, cy, c, s = (x0 + x1) / 2, (y0 + y1) / 2, math.cos(math.radians(turn)), math.sin(math.radians(turn))
        dx, dy = self.x - cx, self.y - cy
        far = np.maximum(np.abs(dx * c + dy * s) - (x1 - x0) / 2, np.abs(dy * c - dx * s) - (y1 - y0) / 2)
        return np.clip(0.5 - far * (1 / edge if edge else self.fine), 0, 1)

    def line(self, points, wide):
        share = np.zeros(self.height.shape)
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            dx, dy = bx - ax, by - ay
            f = np.clip(((self.x - ax) * dx + (self.y - ay) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
            share = np.maximum(share, np.clip((wide / 2 - np.hypot(self.x - ax - f * dx, self.y - ay - f * dy)) * self.fine + 0.5, 0, 1))
        return share

    def paper(self, colour, fibre=0.02, blot=0.035):
        self.put(1, colour, 0.85, 0, 0)
        self.colour *= np.clip(1 + fibre * self.noise(0.12, 0.05) + blot * self.noise(3.0) + 0.6 * blot * self.noise(0.7), 0.7, 1.3)[..., None]

    def typed(self, x0, x1, tops, colour=INK, strength=0.72, tall=0.20, wide=0.15, last=0.6):
        """Typewriting too small to read: each letter is a few random strokes, then all is blurred."""
        rng, mask = self.sheet.rng, np.zeros(self.height.shape)
        for number, top in enumerate(tops):
            end = x1 if number < len(tops) - 1 else x0 + (x1 - x0) * last
            x = x0
            while x < end - wide:
                n = int(rng.integers(2, 10))
                for _ in range(n):
                    if x > end:
                        break
                    ink = rng.uniform(0.6, 1)
                    rise = 0.05 if rng.random() < 0.25 else 0
                    for _ in range(3):
                        a, b = rng.uniform(0, 0.6), rng.uniform(0, 0.7)
                        upright = rng.random() < 0.5
                        w, h = (0.035, tall * 0.8) if upright else (wide * 0.6, 0.04)
                        cols = np.searchsorted(self.x[0], [x + a * wide, x + a * wide + w])
                        rows = np.searchsorted(-self.y[:, 0], [-(top + rise - b * tall * (0.2 if upright else 1)), -(top + rise - b * tall * (0.2 if upright else 1) - h)])
                        mask[rows[0]:rows[1], cols[0]:cols[1]] = ink
                    x += wide
                x += wide
        self.put(self.soft(mask, 0.06) * strength * 1.25, colour)

    def worn(self, width, height, colour, amount=0.5):
        """Rubbed and dirty along the edges of a plate."""
        near = np.minimum(np.minimum(self.x, width - self.x), np.minimum(self.y, height - self.y))
        self.colour *= (1 - 0.16 * np.exp(-np.maximum(near, 0) / 0.6) * np.clip(1 + 0.6 * self.noise(1.2), 0, 2))[..., None]
        self.put((near < 0.05 + 0.03 * self.noise(0.3)) * amount, colour)


class Table:
    """The sheet: finds a place for every picture, as fine as they will all fit."""

    def __init__(self):
        self.rng = np.random.default_rng(1962)
        n = SIZE * FINE
        self.colour, self.props, self.height = np.full((n, n, 3), 90.0), np.zeros((n, n, 2)), np.zeros((n, n))
        self.props[..., 0] = 0.85
        density, tries = 38.0, np.random.default_rng(7)
        while not any(self.pack(density, tries.uniform(0.6, 1.5, len(PICTURES)) if k else 1) for k in range(120)):
            density -= 0.5
        print("texels to a unit: %.2f" % density)

    def pack(self, density, shuffle):
        """Tallest first; shuffle bends that order, which now and then fits better."""
        sizes = {k: [int(math.ceil((v + 2 * PAD) * density * f)) + 2 for v in (w, h)] for k, (w, h, f) in PICTURES.items()}
        skyline, spots = np.zeros(SIZE, int), {}
        rank = dict(zip(sizes, np.array([h for _, h in sizes.values()]) * shuffle))
        for k in sorted(sizes, key=lambda k: -rank[k]):
            w, h = sizes[k]
            if w > SIZE:
                return False
            tops = np.lib.stride_tricks.sliding_window_view(skyline, w).max(1)
            left = int(tops.argmin())
            if tops[left] + h > SIZE:
                return False
            spots[k] = (left + 1, int(tops[left]) + 1)
            skyline[left:left + w] = tops[left] + h
        self.patches = {k: Patch(self, *spots[k], PICTURES[k][:2], density * PICTURES[k][2]) for k in spots}
        return True


def stamp(p, cx, cy, wide, tall, turn, colour, letters):
    """Rubber stamp, smudged past reading: frame, a row of heavy marks that are no letters, a thin row below."""
    rng = p.sheet.rng
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    a, b = (p.x - cx) * c + (p.y - cy) * s, (p.y - cy) * c - (p.x - cx) * s
    da, db = np.abs(a) - wide / 2 + 0.3, np.abs(b) - tall / 2 + 0.3
    far = np.hypot(np.maximum(da, 0), np.maximum(db, 0)) + np.minimum(np.maximum(da, db), 0) - 0.3  # below 0 inside the frame
    mask = ((np.abs(far + 0.06) < 0.085) | (np.abs(far + 0.32) < 0.03)).astype(float)
    step, bar = (wide - 1.2) / letters, tall * 0.045
    middle = tall * 0.13
    for k in range(letters):
        left = -wide / 2 + 0.6 + (k + 0.12) * step
        right, high = left + step * 0.70, tall * 0.23
        for x in (left, right) if rng.random() < 0.6 else (left,) if rng.random() < 0.6 else ((left + right) / 2,):
            mask[(np.abs(a - x) < bar) & (np.abs(b - middle) < high)] = 1
        for y in rng.choice((-1, 0, 0.35, 1), rng.integers(1, 3), replace=False):
            mask[(a > left - bar) & (a < right + bar) & (np.abs(b - middle - y * high) < bar)] = 1
    mask[(np.abs(b + tall * 0.27) < 0.10) & (np.abs(a) < wide * 0.36) & (np.sin(a * 17) + 0.6 * np.sin(a * 7.3) > -0.5)] = 0.8
    ink = np.clip(0.82 + 0.26 * p.noise(1.5) + 0.15 * p.noise(0.16), 0.15, 1)
    double = np.roll(mask, (int(0.07 * p.fine), int(0.10 * p.fine)), (0, 1))  # the hand slipped
    p.put((0.88 * p.soft(mask, 0.13) + 0.34 * p.soft(double, 0.22)) * ink, colour)


def ring(p, cx, cy, r, colour, strength):
    """Mark of a coffee cup."""
    d, turn = np.hypot(p.x - cx, p.y - cy), np.arctan2(p.y - cy, p.x - cx)
    edge = np.exp(-((d - r) / 0.09) ** 2) + 0.35 * np.exp(-((d - r + 0.16) / 0.16) ** 2) + 0.10 * (d < r)
    p.put(edge * strength * np.clip(0.65 + 0.45 * np.sin(turn + 0.8) + 0.2 * p.noise(0.8), 0.1, 1), colour)


def paint(t):
    q = t.patches
    rng = t.rng
    # Front of the wallet.
    p = q["cover"]
    p.paper(MANILA, 0.030, 0.045)
    p.put(np.clip(p.noise(0.10, 0.03) - 2.0, 0, 1) * 0.45, (96, 72, 44))  # fibres in the board
    p.put(np.clip(p.noise(0.03, 0.12) - 2.1, 0, 1) * 0.4, (172, 146, 100))
    for x in (0.55, 0.95):  # scored for the fold
        p.put(p.line([(x, -1), (x, 15)], 0.07) * 0.5, (92, 68, 40), height=-1)
    p.put(np.clip(p.noise(2.4) - 0.9, 0, 1) * 0.22, (92, 70, 42))
    p.put(p.line([(20.6, 2.6), (18.8, 1.1), (17.9, 0)], 0.06) * 0.5, (100, 76, 46), height=-1)
    p.put(p.line([(3.0, 0), (2.1, 0.9), (0.9, 1.5)], 0.06) * 0.55, (100, 76, 46), height=-1.5)
    # Typed label.
    p.put(p.soft(p.rect(6.1, 9.15, 14.0, 12.35, 0.8), 0.25) * 0.45, (74, 54, 32))
    p.put(p.rect(6.2, 9.3, 14.0, 12.5, 0.8), PAPER, height=1)
    p.put(p.rect(6.2, 9.3, 14.0, 12.5, 0.8) * np.clip(p.noise(1.0) * 0.12 + 0.1, 0, 1), (120, 104, 74))
    for y in (12.22, 9.58):
        p.put(p.line([(6.5, y - 0.05), (13.7, y + 0.05)], 0.06) * 0.8, (112, 44, 36))
    p.typed(6.8, 13.3, [11.85], tall=0.40, wide=0.28, last=0.8)
    p.typed(6.8, 13.3, [11.10, 10.65, 10.20], last=0.5)
    stamp(p, 9.4, 5.2, 9.4, 3.3, 9, RED, 9)
    stamp(p, 4.1, 2.6, 3.9, 1.5, -5, (46, 58, 92), 7)
    ring(p, 13.0, 2.7, 1.9, (80, 50, 26), 0.55)
    for k in range(3):  # a note in pencil
        w = np.linspace(0, 2.7 - 0.5 * k, 70)
        p.put(p.line(list(zip(11.2 + 0.1 * k + w + 0.06 * np.sin(w * 19), 8.45 - 0.42 * k + 0.04 * w + 0.10 * np.sin(w * 16 + k) * (0.6 + 0.4 * np.sin(w * 5.1 + 2 * k)))), 0.05) * 0.75, (44, 52, 78))
    p.worn(20.6, 14.0, (170, 144, 100))
    # Flap: x 0 is its free edge, x 4.6 the fold over the side.
    p = q["flap"]
    p.paper(tuple(v * 1.03 for v in MANILA), 0.030, 0.045)
    p.put(np.clip(p.noise(0.10, 0.03) - 2.0, 0, 1) * 0.45, (96, 72, 44))
    p.put(p.line([(4.5, -1), (4.5, 15)], 0.08) * 0.5, (176, 150, 106))
    p.put(np.clip(p.noise(2.0) - 0.9, 0, 1) * 0.22, (92, 70, 42))
    p.worn(9, 13.0, (172, 146, 102))
    # Back, seen above the wallet, with its index tab.
    p = q["back"]
    p.paper(tuple(v * 0.94 for v in MANILA), 0.03, 0.05)
    p.put(p.rect(12.4, 1.65, 17.4, 2.75), (58, 84, 74), height=1)
    p.put(p.rect(12.75, 1.85, 17.05, 2.6), PAPER)
    p.typed(13.0, 16.8, [2.36], tall=0.26, wide=0.2, last=0.95)
    p.worn(20.6, 3.0, (166, 140, 98), 0.3)
    # Sheets that stick out below and above.
    for name, tone in (("low1", 1.0), ("low2", 0.92), ("high", 0.95)):
        p = q[name]
        w, h = p.size
        p.paper(tuple(v * tone for v in PAPER), 0.012, 0.025)
        p.typed(1.1, w - 1.2, [h - 0.25 - 0.36 * k for k in range(int((h - 0.8) / 0.36) + 1)], last=0.45)
        p.worn(w, h, (160, 152, 130), 0.3)
    q["low1"].put(q["low1"].rect(6.0, 1.42, 9.4, 1.72), (24, 24, 26))
    # Loose sheets on the right: only their right parts are seen, x 7 is the outer edge.
    for name, tone in (("loose1", 1.0), ("loose2", 0.88)):
        p = q[name]
        p.paper(tuple(v * tone for v in PAPER), 0.012, 0.03)
        p.put(p.line([(-1, 5.9), (10, 5.8)], 0.07) * 0.35, (96, 88, 72), height=-1.2)  # was folded once
        p.typed(0, 5.9, [10.7], tall=0.30, wide=0.22, last=0.8)
        y = 9.9
        for count in (5, 6, 4, 5):
            p.typed(0, 5.8, [y - 0.38 * k for k in range(count)], last=rng.uniform(0.4, 0.8))
            y -= 0.38 * count + 0.35
        p.worn(7.0, 11.6, (160, 152, 130), 0.3)
    p = q["loose1"]
    for x0, y, x1 in ((1.9, 9.42, 5.2), (0.2, 6.95, 3.6), (2.6, 6.57, 5.7), (1.4, 3.6, 4.4)):  # struck out by the censor
        p.put(p.rect(x0, y - 0.12, x1, y + 0.18, 0.3), (22, 22, 24), 0.6)
    p.put(p.line([(6.15, 5.4), (6.4, 5.3), (6.42, 4.4), (6.55, 4.3), (6.42, 4.2), (6.4, 3.2), (6.15, 3.1)], 0.09) * 0.85, (150, 44, 34))
    p.put(p.line([(3.0 + 0.2 * i, 4.55 + 0.05 * math.sin(i * 1.9)) for i in range(13)], 0.08) * 0.8, (150, 44, 34))
    w = np.linspace(0, 1, 110)  # a scrawl for a signature
    p.put(p.line(list(zip(2.9 + 2.9 * w + 0.13 * np.sin(w * 44), 1.1 + 0.25 * w + (0.42 - 0.34 * w ** 0.5) * np.sin(w * 40 + 0.8))), 0.05) * 0.85, (34, 46, 86))
    # Photograph: somebody in a hat, out of focus.
    p = q["photo"]
    p.put(1, (142, 137, 122), 0.75, 0, 0)
    inner = p.rect(0.22, 0.22, 3.48, 4.48)
    back = np.zeros(p.colour.shape) + (86 + 13 * p.noise(1.6) + 14 * np.clip(p.x - 1.2, 0, 2))[..., None]
    p.colour += inner[..., None] * (back - p.colour)
    ell = lambda x, y, rx, ry: (np.hypot((p.x - x) / rx, (p.y - y) / ry) < 1).astype(float)
    coat = np.maximum(ell(1.85, 0.15, 1.42, 1.55), p.rect(1.45, 1.2, 2.25, 2.1))
    for mask, tone, blur in ((coat, 34, 0.14), (p.line([(1.5, 1.62), (1.85, 0.75), (2.2, 1.62)], 0.26), 126, 0.12), (p.line([(1.85, 1.35), (1.85, 0.3)], 0.17), 26, 0.1),
                             (ell(1.85, 2.42, 0.56, 0.78), 118, 0.18), (ell(2.12, 2.3, 0.34, 0.66), 74, 0.35), (p.rect(1.45, 2.52, 2.2, 2.68), 60, 0.22), (p.rect(1.62, 1.98, 2.05, 2.05), 78, 0.16),
                             (ell(1.85, 3.02, 1.02, 0.21), 24, 0.10), (ell(1.85, 3.28, 0.62, 0.50), 36, 0.10), (p.rect(1.25, 3.02, 2.45, 3.18), 18, 0.08)):
        p.put(p.soft(mask, blur) * inner, (tone, tone * 0.98, tone * 0.93))
    # Pen: x along it from the point, y once round.
    p = q["pen"]
    p.put(1, TEAL, 0.22, 0, 0)
    chrome = (176, 178, 178)
    for x0, x1 in ((-1, 1.75), (6.35, 13)):
        p.put(p.rect(x0, -2, x1, 5), chrome, 0.16, 1)
    p.put(p.rect(-1, -2, 0.35, 5), (120, 100, 62), 0.3, 1)
    for x in (6.5, 6.72, 10.75):
        p.put(p.rect(x, -2, x + 0.07, 5), (40, 42, 44), 0.4, 1)
    for k in range(9):  # ribs of the grip
        p.put(p.rect(2.05 + 0.17 * k, -2, 2.13 + 0.17 * k, 5) * 0.8, (12, 46, 54), 0.4)
    q["clasp"].put(1, (186, 188, 188), 0.2, 1, 0)
    for name in ("disc1", "disc2"):
        p = q[name]
        d = np.hypot(p.x - 0.85, p.y - 0.85)
        p.paper((112, 42, 32), 0.03, 0.05)
        p.put((d > 0.72) * 0.35, (150, 84, 64))
        p.put(np.clip((0.27 - d) * p.fine, 0, 1), (166, 136, 74), 0.3, 1)
        p.put(np.clip((0.12 - d) * p.fine, 0, 1), (60, 46, 26), 0.4, 1)
    p = q["string"]
    p.paper(STRING, 0.05, 0.04)
    p.colour *= (0.86 + 0.22 * np.sin((p.x * 5.2 + p.y / 0.62) * 2 * math.pi))[..., None]  # twist
    for name in ("clip1", "clip2"):
        q[name].put(1, (150, 152, 152), 0.38, 1, 0)
    np.clip(t.colour, 0, 255, out=t.colour)


# ---------------------------------------------------------------- shapes

class Mesh:
    def __init__(self, table):
        self.t, self.verts, self.faces, self.uvs = table, [], [], []

    def face(self, points, uvs):
        base = len(self.verts)
        self.verts.extend(tuple(map(float, p)) for p in points)
        self.faces.append(tuple(range(base, base + len(points))))
        self.uvs.extend(uvs)

    def plate(self, name, xs, ys, place, foot, sides="wens", shape=None):
        """Sheet over the grid xs, ys (units of its picture). place(x, y) gives the point in space, foot(x, y) the
        height its sides reach down to. shape(x, y) may move the grid points, for cut corners."""
        p = self.t.patches[name]
        shape = shape or (lambda x, y: (x, y))
        spot = lambda i, j: shape(xs[i], ys[j])
        for i in range(len(xs) - 1):
            for j in range(len(ys) - 1):
                ring = [spot(i, j), spot(i + 1, j), spot(i + 1, j + 1), spot(i, j + 1)]
                self.face([place(*c) for c in ring], [p.uv(*c) for c in ring])
        nx, ny = len(xs) - 1, len(ys) - 1
        runs = {"s": ([(i, 0) for i in range(nx + 1)], (0, -1)), "e": ([(nx, j) for j in range(ny + 1)], (1, 0)),
                "n": ([(i, ny) for i in range(nx, -1, -1)], (0, 1)), "w": ([(0, j) for j in range(ny, -1, -1)], (-1, 0))}
        for side in sides:
            line, out = runs[side]
            for a, b in zip(line, line[1:]):
                a, b = spot(*a), spot(*b)
                low = [(*place(*c)[:2], foot(*c)) for c in (a, b)]
                self.face([low[0], low[1], place(*b), place(*a)],
                          [p.uv(c[0] + out[0] * 0.11, c[1] + out[1] * 0.11) for c in (a, b)] + [p.uv(*b), p.uv(*a)])

    def tube(self, name, points, radius, sides, start=0.0):
        """Wire or string along points; its picture runs along x."""
        p = self.t.patches[name]
        pts = np.array(points, float)
        ahead = np.gradient(pts, axis=0)
        ahead /= np.linalg.norm(ahead, axis=1)[:, None]
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]) + start
        run *= min(1, PICTURES[name][0] / run[-1])
        tall = PICTURES[name][1]
        rings = []
        for c, d in zip(pts, ahead):
            u = np.cross(d, (0, 0, 1.0))
            u /= np.linalg.norm(u)
            v = np.cross(u, d)
            rings.append([c + radius * (math.cos(a) * u + math.sin(a) * v) for a in (-math.pi / 2 + 2 * math.pi * k / sides for k in range(sides + 1))])
        for i in range(len(pts) - 1):
            for k in range(sides):
                self.face([rings[i][k], rings[i + 1][k], rings[i + 1][k + 1], rings[i][k + 1]],
                          [p.uv(run[i], tall * k / sides), p.uv(run[i + 1], tall * k / sides), p.uv(run[i + 1], tall * (k + 1) / sides), p.uv(run[i], tall * (k + 1) / sides)])
        for end, order in ((0, 1), (-1, -1)):
            self.face(rings[end][:sides][::order], [p.uv(run[end], tall * k / sides) for k in range(sides)])
        return run[-1]

    def finish(self, name, sharp=48):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        layer = mesh.uv_layers.new(name="u0")
        for loop, uv in zip(layer.data, self.uvs):
            loop.uv = uv
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.remove_doubles(threshold=1e-4)
        bpy.ops.object.mode_set(mode="OBJECT")
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=math.radians(sharp))
        return obj


def turned(cx, cy, turn):
    """From a flat frame into the table's: turned about 0, then moved."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return lambda x, y: (cx + x * c - y * s, cy + x * s + y * c)


FOLDER = turned(-2.2, 0.3, 4.5)  # frame of the wallet: x -10.3 to 10.3, y -7 to 7


def swell(x, y):
    """Height of the wallet's front: thick with paper in the middle, rounded at the fold on the left."""
    a, b = np.clip((x + 10.3) / 20.6, 0, 1), np.clip((y + 7) / 14, 0, 1)
    fold = min(1.0, math.sqrt(max(a, 0) / 0.045)) if a < 0.045 else 1.0
    return 0.30 + 0.26 * fold + 0.34 * (math.sin(math.pi * min(a * 1.1, 1)) ** 0.7) * math.sin(math.pi * (0.12 + 0.76 * b)) + 0.05 * math.sin(x * 0.7 + 1.0) * (1 - b) ** 2


FLAP_X = 6.0  # its free edge in the wallet's frame


def over(x, y):
    """Highest surface of the wallet at a point of its frame."""
    return swell(x, y) + (0.13 if x > FLAP_X else 0)


def clip_path(n=7):
    """A paper clip 3 long and 0.8 wide from its outer end, standing along y, the round outer end at the top."""
    arc = lambda cx, cy, r, a0, a1: [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    return [(-0.44, 0.9)] + arc(0, 2.6, 0.44, 180, 0) + arc(0.08, 0.42, 0.36, 0, -180) + arc(0.02, 2.05, 0.30, 180, 0) + [(0.32, 1.0)]


def build(t):
    m = Mesh(t)
    grid = lambda a, b, n: [a + (b - a) * k / n for k in range(n + 1)]
    ground = lambda x, y: 0.0

    # Loose sheets under the wallet, to its right.
    for name, frame, z, lift in (("loose2", turned(5.6, 0.8, 5.5), 0.10, 0.0), ("loose1", turned(6.9, -0.75, -7.5), 0.20, 0.34)):
        def place(x, y, frame=frame, z=z, lift=lift):
            curl = max(0, (x - 4.2) / 2.8) ** 2 * max(0, 1 - y / 5.5) ** 2  # the lower corner turns up
            return (*frame(x, y - 5.8), z + lift * curl * 1.6 + 0.02 * math.sin(y * 1.1) * max(0, x - 3) / 4)
        m.plate(name, [0, 2, 4, 5, 6, 7], grid(0, 11.6, 8), place, ground, "ens")

    # Back of the wallet with its tab; the front hides all but the upper edge.
    back = lambda x, y: (*FOLDER(x - 10.3, y + 5.6), 0.20)
    m.plate("back", [0, 11.7, 12.1, 17.7, 18.1, 20.6], [0, 1.75], back, ground, "ewn")
    tab = lambda x, y: (*FOLDER(x - 10.3, y + 5.6), 0.215)
    m.plate("back", [12.1, 17.7], [1.5, 2.95], tab, ground, "ewn", lambda x, y: (x + (0.3 if x < 15 else -0.3) * (y > 2), y))

    # Sheets that slip out of it.
    for name, frame, z in (("high", turned(-3.4, 7.75, -1.6), 0.30), ("low2", turned(-2.1, -8.2, 1.7), 0.26), ("low1", turned(-1.3, -7.75, -1.4), 0.35)):
        w, h = PICTURES[name][:2]
        def place(x, y, frame=frame, z=z, w=w, name=name):
            a, b = frame(x - w / 2, y if name != "high" else y - 2.4)
            wave = 0.05 * math.sin(x * 0.55 + (2 if name == "low1" else 0)) * (1 - y / 3.2) if name != "high" else 0
            corner = 0.35 * max(0, 1 - x / 2.6) ** 2 * max(0, 1 - y / 2.6) ** 2 if name == "low1" else 0
            return (*FOLDER(a + 2.2, b), z + wave + corner)
        m.plate(name, [0, 0.8, 1.7, 2.8] + grid(4.5, w, 7), [0, 0.8, 1.7, h] if name != "high" else [0, h], place, ground, "ewn" if name == "high" else "esw")

    # Front of the wallet.
    front = lambda x, y: (*FOLDER(x - 10.3, y - 7), swell(x - 10.3, y - 7))
    m.plate("cover", [0, 0.12, 0.4, 0.93, 2.2, 3.8, 5.6, 7.6, 9.8, 12, 14, 16, 18.0, 20.0], grid(0, 14, 10), front, ground, "wns")

    # Flap: comes round the right side and lies on the front.
    def bend(x, y):
        """x 0..4.5 lies on the front, then it turns down over the side."""
        yy = y - 6.5
        if x <= 4.0:
            return (*FOLDER(FLAP_X + x, yy), over(FLAP_X + x + 0.001, yy) + 0.10 * max(0, 1 - x / 1.6) ** 2)
        a = (x - 4.0) / 2.1
        top = over(FLAP_X + 4.0, yy)
        return (*FOLDER(FLAP_X + 4.0 + 0.62 * math.sin(a * math.pi / 2), yy), top * math.cos(a * math.pi / 2) if a < 1 else 0)
    under = lambda x, y: max(0, bend(x, y)[2] - 0.17) if x <= 3.9 else 0
    m.plate("flap", [0, 0.8, 1.9, 3.0, 4.0, 4.5, 5.0, 5.55, 6.1], grid(0, 13, 8), bend, under, "wns", lambda x, y: (x, 6.5 + (y - 6.5) * (0.80 + 0.20 * min(1, x / 1.9))))

    # Two card washers with the string round them.
    discs = [(FLAP_X + 1.55, 0.6), (FLAP_X - 2.3, 0.2)]
    for name, (x, y) in zip(("disc1", "disc2"), discs):
        p, n = t.patches[name], 20
        z = over(x, y) + 0.36
        rim = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)]
        at = lambda r, c, h: (*FOLDER(x + r * c[0], y + r * c[1]), h)
        uv = lambda r, c: p.uv(0.85 + r * c[0], 0.85 + r * c[1])
        for a, b in zip(rim, rim[1:] + rim[:1]):
            m.face([at(0.26, a, z + 0.02), at(0.8, a, z), at(0.8, b, z), at(0.26, b, z + 0.02)], [uv(0.26, a), uv(0.8, a), uv(0.8, b), uv(0.26, b)])
            m.face([at(0.8, a, z - 0.09), at(0.8, b, z - 0.09), at(0.8, b, z), at(0.8, a, z)], [uv(0.9, a), uv(0.9, b), uv(0.8, b), uv(0.8, a)])
        eyelet = rim[::2]
        for a, b in zip(eyelet, eyelet[1:] + eyelet[:1]):
            m.face([at(0.28, a, z), at(0.28, b, z), at(0.17, b, z + 0.10), at(0.17, a, z + 0.10)], [uv(0.27, a), uv(0.27, b), uv(0.17, b), uv(0.17, a)])
        m.face([at(0.17, c, z + 0.10) for c in eyelet], [uv(0.17, c) for c in eyelet])
    (ax, ay), (bx, by) = discs
    flat = []
    for r in (0.50, 0.66):  # twice in a figure of eight
        flat += [(ax + r * math.cos(a), ay + r * math.sin(a)) for a in np.radians(np.linspace(-115, 115, 8))]
        flat += [(bx - r * math.cos(a), by + r * math.sin(a)) for a in np.radians(np.linspace(-115, 115, 8))]
    tail = np.array([flat[-1], (4.9, 0.25), (5.2, -0.9), (4.5, -2.1), (3.7, -3.2), (3.9, -4.4), (4.9, -5.0), (5.6, -5.8), (5.3, -6.7), (4.7, -7.5), (4.9, -8.4), (5.7, -8.8)])
    points = []
    for (x0, y0), (x1, y1) in zip(flat, flat[1:]):  # the long parts need points where the flap's edge lifts them
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 0.55))
        points += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
    padded = np.vstack([tail[:1], tail, tail[-1:]])
    for a, b, c, d in zip(padded, padded[1:], padded[2:], padded[3:]):  # the loose end hangs in curves
        points += [tuple(0.5 * (2 * b + (c - a) * w + (2 * a - 5 * b + 4 * c - d) * w * w + (3 * b - a - 3 * c + d) * w ** 3)) for w in (0, 0.25, 0.5, 0.75)]
    points.append(tuple(tail[-1]))
    r = 0.095
    def rest(x, y):
        if y < -7:
            return 0.44 + r
        step = np.clip((x - FLAP_X + 0.35) / 0.5, 0, 1)
        return swell(x, y) + 0.17 * step + r + (0.05 if y > -0.6 else 0.0)
    m.tube("string", [(*FOLDER(x, y), rest(x, y) + 0.03 * math.sin(k * 0.9) * (y > -0.6)) for k, (x, y) in enumerate(points)], r, 5)

    # Photograph under a clip.
    pf = turned(-8.1, 4.35, -5)
    def photo(x, y):
        a, b = pf(x - 1.85, y - 2.35)
        return (*FOLDER(a, b), swell(a, b) + 0.09 + 0.16 * max(0, 1 - y / 3) ** 2)
    m.plate("photo", [0, 1.2, 2.5, 3.7], grid(0, 4.7, 4), photo, lambda x, y: photo(x, y)[2] - 0.2)
    cf = turned(-9.0, 5.25, 7)
    wire = []
    for x, y in clip_path():
        a, b = cf(x, y)
        wire.append((*FOLDER(a, b), swell(a, min(b, 6.9)) + 0.18))
    m.tube("clip1", wire, 0.06, 5)
    # A second one holds the loose sheets together.
    cf = turned(12.15, 2.7, -12)
    m.tube("clip2", [(*cf(x, y), 0.31) for x, y in clip_path()], 0.06, 5)

    pen(m)
    return m.finish("folder")


def pen(m):
    """Ballpoint of about 1960: brass point, coloured barrel, chromed top with a clasp and a push button."""
    t, sides = m.t, 14
    p = t.patches["pen"]
    a, b = np.array((15.1, -5.6)), np.array((24.6, 1.4))
    along = (b - a) / np.linalg.norm(b - a)
    aside = np.array((-along[1], along[0]))
    profile = [(0, 0.05), (0.28, 0.09), (0.36, 0.15), (1.0, 0.27), (1.75, 0.37), (1.85, 0.41), (4.2, 0.45), (6.35, 0.44), (6.4, 0.475), (6.85, 0.475), (6.9, 0.44), (9.0, 0.42), (10.7, 0.36),
               (10.9, 0.33), (10.95, 0.23), (11.7, 0.23), (11.85, 0.15)]
    def at(x, r, angle):
        axis = 0.07 + 0.475  # lies on its thickest ring
        xy = a + along * x + aside * r * math.sin(angle)
        return (*xy, axis - r * math.cos(angle))
    ring = [2 * math.pi * k / sides for k in range(sides + 1)]
    for (x0, r0), (x1, r1) in zip(profile, profile[1:]):
        for k in range(sides):
            v0, v1 = 2.8 * k / sides, 2.8 * (k + 1) / sides
            m.face([at(x0, r0, ring[k + 1]), at(x0, r0, ring[k]), at(x1, r1, ring[k]), at(x1, r1, ring[k + 1])][::-1], [p.uv(x0, v1), p.uv(x0, v0), p.uv(x1, v0), p.uv(x1, v1)][::-1])
    for (x, r), order in ((profile[0], 1), (profile[-1], -1)):
        m.face([at(x, r, c) for c in ring[:sides]][::order], [p.uv(x, 2.8 * k / sides) for k in range(sides)][::order])
    def clasp(x, y):
        z = 0.545 + 0.56 - 0.05 * x / 3.6 - (0.10 if x < 0.2 else 0)
        return (*(a + along * (7.0 + x) + aside * (y - 0.18) * (0.75 + 0.25 * x / 3.6)), z)
    m.plate("clasp", [0, 0.25, 0.5, 2.0, 3.3, 3.6], [0, 0.18, 0.36], lambda x, y: (*clasp(x, y)[:2], clasp(x, y)[2] + (0.04 if y == 0.18 else 0)), lambda x, y: 0.85 if x > 3.2 or x < 0.3 else 0.545 + 0.41)


# ---------------------------------------------------------------- light

def picture(name, data, colour=False):
    image = bpy.data.images.new(name, data.shape[1], data.shape[0], float_buffer=True)
    image.colorspace_settings.name = "Linear Rec.709" if colour else "Non-Color"
    flat = np.ones((*data.shape[:2], 4), np.float32)
    flat[..., :data.shape[2]] = data
    image.pixels.foreach_set(flat[::-1].ravel())
    return image


def linear(c):
    c = c / 255
    return np.where(c < 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def screen(c):
    c = np.clip(c, 0, 1)
    return 255 * np.where(c < 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def bake(obj, material, size, samples):
    nodes = material.node_tree.nodes
    target = nodes.new("ShaderNodeTexImage")
    target.image = bpy.data.images.new("baked", *size, float_buffer=True)
    nodes.active = target
    for o in bpy.context.selected_objects:
        o.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    scene = bpy.context.scene
    scene.cycles.samples = samples
    bpy.ops.object.bake(type="COMBINED", margin=5)
    out = np.empty(size[0] * size[1] * 4, np.float32)
    target.image.pixels.foreach_get(out)
    return out.reshape(size[1], size[0], 4)[::-1, :, :3].astype(float)


def lit(table, obj, out):
    """Bake the light into the sheet, then the shadow on the table; saves both textures."""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    look.graphics_card(scene)
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    world = scene.world = bpy.data.worlds.new("room")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.36, 0.38, 0.42, 1)
    lamp = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "SUN"))
    lamp.data.energy, lamp.data.angle, lamp.data.color = 3.0, math.radians(9), (1.0, 0.96, 0.88)
    lamp.rotation_euler = (math.radians(-38), math.radians(-26), 0)  # from the upper left, as on vanilla's table
    scene.collection.objects.link(lamp)
    # A window for the chrome to mirror; it gives no other light.
    bpy.ops.mesh.primitive_plane_add(size=1, location=(-6, 26, 34), rotation=(math.radians(-38), 0, 0))
    window = bpy.context.object
    window.scale = (60, 12, 1)
    glow = bpy.data.materials.new("window")
    glow.use_nodes = True
    glow.node_tree.nodes.clear()
    shine, end = glow.node_tree.nodes.new("ShaderNodeEmission"), glow.node_tree.nodes.new("ShaderNodeOutputMaterial")
    shine.inputs[1].default_value = 2.6
    glow.node_tree.links.new(shine.outputs[0], end.inputs[0])
    window.data.materials.append(glow)
    window.visible_diffuse = window.visible_shadow = False
    # Gloss is baked as the player sees it: from above, a little from the south.
    eye = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    eye.location, eye.rotation_euler = (4, -40, 86), (math.radians(25), 0, 0)
    scene.collection.objects.link(eye)
    scene.camera = eye
    scene.render.bake.view_from = "ACTIVE_CAMERA"

    x0, y0, x1, y1 = SHADOW
    plain = bpy.data.materials.new("table")
    plain.use_nodes = True
    shader = plain.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value, shader.inputs["Roughness"].default_value, shader.inputs["Specular IOR Level"].default_value = (0.045, 0.018, 0.012, 1), 1, 0
    mesh = bpy.data.meshes.new("table")
    mesh.from_pydata([(x0, y0, SHADOW_Z), (x1, y0, SHADOW_Z), (x1, y1, SHADOW_Z), (x0, y1, SHADOW_Z)], [], [(0, 1, 2, 3)])
    for loop, uv in zip(mesh.uv_layers.new(name="u0").data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop.uv = uv
    top = bpy.data.objects.new("table", mesh)
    scene.collection.objects.link(top)
    top.data.materials.append(plain)

    mat = bpy.data.materials.new("folder")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Specular IOR Level"].default_value = 0.35
    base, props, relief = (nodes.new("ShaderNodeTexImage") for _ in range(3))
    base.image = picture("colour", linear(table.colour), True)
    props.image = picture("props", np.dstack([table.props, np.zeros_like(table.height)]))
    relief.image = picture("relief", np.repeat(table.height[..., None], 3, 2))
    split, bump = nodes.new("ShaderNodeSeparateColor"), nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.03
    links.new(base.outputs[0], shader.inputs["Base Color"])
    links.new(props.outputs[0], split.inputs[0])
    links.new(split.outputs[0], shader.inputs["Roughness"])
    links.new(split.outputs[1], shader.inputs["Metallic"])
    links.new(relief.outputs[0], bump.inputs["Height"])
    links.new(bump.outputs[0], shader.inputs["Normal"])
    obj.data.materials.append(mat)

    n = SIZE * FINE
    light = np.minimum(bake(obj, mat, (n, n), 160), 1.0)
    light = light.reshape(SIZE, FINE, SIZE, FINE, 3).mean((1, 3))
    dds.save(out / (NAME + "_diffuse.dds"), screen(light), "DXT1")

    # Shadow: how much of the open table's light is missing.
    size = (512, 256)
    shade = bake(top, plain, size, 1200).mean(2)
    open_light = np.percentile(shade, 97)
    alpha = np.clip(1.12 * (1 - shade / open_light) - 0.02, 0, 0.94)
    u, v = (np.arange(size[0]) + 0.5) / size[0], (np.arange(size[1])[:, None] + 0.5) / size[1]
    alpha *= np.clip(np.minimum(np.minimum(u, 1 - u) * 24, np.minimum(v, 1 - v) * 14), 0, 1)  # nothing at the plane's own edge
    dds.save(out / (NAME + "_shadow_diffuse.dds"), np.dstack([np.zeros((*alpha.shape, 3)), alpha * 255]), "DXT5")
    return top


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/papermap/cwp_desk"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    table = Table()
    paint(table)
    obj = build(table)
    shadow = lit(table, obj, out)
    for part in (obj, shadow):
        for v in part.data.vertices:
            v.co.x, v.co.y = v.co.x * FIT + ASIDE, v.co.y * FIT
    # The shape names must be repeated by the meshsettings in papermap_letter.asset.
    pdxblender.export_shapes(out / (NAME + ".mesh"), [
        (NAME + "Shape", 0, [obj], [NAME + "_diffuse.dds", "nonormal.dds", "noproperties.dds"], "standard"),
        (NAME + "_shadowShape", 0, [shadow], [NAME + "_shadow_diffuse.dds", "nonormal.dds", "noproperties.dds"], "standard_alpha_blend")], [0.0])


if __name__ == "__main__":
    main()
