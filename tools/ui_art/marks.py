"""Flat signs for the world map, 48x48: white with a thin dark edge, so that the game can tint them.
Drawn with Pillow at sixteen times the size, no Blender needed. Coordinates are texture pixels."""
import math

import numpy as np
from PIL import Image, ImageDraw

import post

SIZE, SS = 48, 16


class Sheet:
    def __init__(self):
        self.img = Image.new('L', (SIZE * SS, SIZE * SS), 0)
        self.d = ImageDraw.Draw(self.img)

    @staticmethod
    def _p(pts):
        return [(x * SS, y * SS) for x, y in pts]

    def poly(self, pts, on=1):
        self.d.polygon(self._p(pts), fill=255 * on)

    def disc(self, x, y, r, on=1, ry=None):
        ry = ry or r
        self.d.ellipse([(x - r) * SS, (y - ry) * SS, (x + r) * SS, (y + ry) * SS], fill=255 * on)

    def ring(self, x, y, r, width, on=1):
        """`r` is the middle of the line."""
        old = np.asarray(self.img)
        yy, xx = (np.mgrid[0:SIZE * SS, 0:SIZE * SS] + 0.5) / SS
        q = np.abs(np.hypot(xx - x, yy - y) - r) <= width / 2
        self._put(np.where(q, 255 * on, old))

    def line(self, pts, width, on=1):
        """Line with round ends and corners."""
        r = width / 2
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = math.hypot(x1 - x0, y1 - y0) or 1
            nx, ny = -(y1 - y0) / n * r, (x1 - x0) / n * r
            self.poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], on)
        for x, y in pts:
            self.disc(x, y, r, on)

    def _put(self, a):
        self.img = Image.fromarray(a.astype(np.uint8), 'L')
        self.d = ImageDraw.Draw(self.img)

    def mirror(self):
        """Copy the left half to the right."""
        a = np.asarray(self.img)
        self._put(np.maximum(a, a[:, ::-1]))

    def turn(self, angle):
        self._put(np.asarray(self.img.rotate(angle, Image.BICUBIC)))

    def add(self, other):
        self._put(np.maximum(np.asarray(self.img), np.asarray(other.img)))

    def finish(self, edge=1.7):
        shape = np.asarray(self.img).astype(np.float32) / 255
        wide = shape.copy()
        n = 40
        for ring_r in (edge * 0.5, edge):
            for i in range(n):
                dx = round(ring_r * SS * math.cos(math.tau * i / n))
                dy = round(ring_r * SS * math.sin(math.tau * i / n))
                wide = np.maximum(wide, post.shift(shape, dx, dy))
        # white, a trace darker at the lower end
        ys = np.where(shape.max(1) > 0)[0]
        t = np.clip((np.arange(SIZE * SS) - ys.min()) / max(1, ys.max() - ys.min()), 0, 1)
        white = (1.0 - 0.13 * t)[:, None, None] * np.ones((1, SIZE * SS, 3))
        img = np.concatenate([white * shape[..., None] + np.array([0.035, 0.042, 0.050]) * (1 - shape[..., None]),
                              (np.maximum(shape, wide * 0.90))[..., None]], -1).astype(np.float32)
        return post.place(img, SIZE, scale=SS * 1.05)      # a little air, so that no edge is cut off


def star(cx, cy, outer, inner, n=5, start=-90):
    pts = []
    for i in range(2 * n):
        r = outer if i % 2 == 0 else inner
        a = math.radians(start + 180 * i / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def base(s):
    s.ring(24, 24, 17.6, 3.4)
    s.poly(star(24, 24.6, 12.0, 4.9))


def airbase(s):
    s.poly([(24, 3.5), (21.6, 9), (20.6, 16), (6, 35), (6, 38.6), (20.2, 36.2), (20.8, 40), (17.2, 42.8), (17.2, 45),
            (24, 43.4)])
    s.poly([(24, 3), (24, 45), (24.5, 45), (24.5, 3)])
    s.mirror()


def silo(s):
    # missile
    s.poly([(24.2, 3), (21.6, 6.8), (19.9, 11.2), (19.3, 15.5), (19.3, 33), (24.2, 33)])
    s.poly([(19.3, 22), (14.4, 28.4), (14.4, 34.6), (19.8, 31.8)])
    s.poly([(20.8, 34.2), (22.3, 40.6), (24.2, 37.8), (24.2, 34.2)])
    # rim of the silo
    s.poly([(4.5, 39.6), (16.4, 39.6), (18.6, 44.6), (4.5, 44.6)])
    s.mirror()
    s.poly([(19.0, 14.6), (29.0, 14.6), (29.0, 16.2), (19.0, 16.2)], 0)


def submarine(s):
    pts = []
    for i in range(41):                       # hull: blunt bow on the right, thin stern on the left
        t = i / 40
        x = 6 + 38 * t
        h = 6.6 * (math.sin(math.pi * min(1, t ** 0.72 * 0.93)) ** 0.62 if 0 < t < 1 else 0.12)
        pts.append((x, h))
    s.poly([(x, 28 - h) for x, h in pts] + [(x, 28 + h * 0.96) for x, h in reversed(pts)])
    s.poly([(21.2, 23), (22.6, 13.8), (30.4, 13.8), (31.4, 23)])           # sail
    s.line([(27.4, 14), (27.4, 8.4), (30.0, 8.4)], 1.9)                    # periscope
    s.poly([(5.6, 20.2), (9.6, 20.2), (12.6, 27.5), (12.6, 28.8), (9.6, 36), (5.6, 36)])   # rudders
    for x in (18.5, 24.2, 29.9, 35.6):
        s.disc(x, 28.4, 1.35, 0)


def spy(s):
    a, b = [], []
    for i in range(49):                       # almond
        t = i / 48
        x = 3.6 + 40.8 * t
        h = 12.6 * math.sin(math.pi * t) ** 0.88
        a.append((x, 24 - h))
        b.append((x, 24 + h))
    s.poly(a + b[::-1])
    a, b = [], []
    for i in range(49):
        t = i / 48
        x = 9.4 + 29.2 * t
        h = 8.9 * math.sin(math.pi * t) ** 0.88
        a.append((x, 24 - h))
        b.append((x, 24 + h))
    s.poly(a + b[::-1], 0)
    s.disc(24, 24, 7.0)
    s.disc(24, 24, 2.9, 0)
    s.disc(26.4, 21.4, 1.5)


def satellite(s):
    s.poly([(19.2, 16.6), (28.8, 16.6), (28.8, 31.4), (19.2, 31.4)])        # body
    for x in (2.4, 32.2):
        s.poly([(x, 18.2), (x + 13.4, 18.2), (x + 13.4, 29.8), (x, 29.8)])  # solar panels
        s.poly([(x + 5.9, 17), (x + 7.5, 17), (x + 7.5, 31), (x + 5.9, 31)], 0)
        s.poly([(x - 1, 23.2), (x + 14.4, 23.2), (x + 14.4, 24.8), (x - 1, 24.8)], 0)
    s.poly([(15, 22.9), (33, 22.9), (33, 25.1), (15, 25.1)])
    s.line([(24, 31), (24, 36)], 2.0)                                     # dish below
    pts = [(24 + 7.4 * math.cos(math.radians(a)), 41.6 - 6.4 * math.sin(math.radians(a))) for a in range(0, 181, 10)]
    s.poly(pts)
    s.line([(24, 17), (24, 9)], 1.9)
    s.disc(24, 8.4, 2.1)
    s.turn(38)


def crisis(s):
    lengths = [21.5, 16.5, 20.5, 15.5, 21.5, 16.8, 20.2, 15.8, 21.6, 16.2, 20.6, 16.4]
    pts = []
    n = len(lengths)
    for i in range(n):
        a = math.radians(-90 + 360 * i / n + (4 if i % 3 == 1 else -3 if i % 3 == 2 else 0))
        pts.append((24 + lengths[i] * math.cos(a), 24.4 + lengths[i] * math.sin(a)))
        a = math.radians(-90 + 360 * (i + 0.5) / n)
        pts.append((24 + 11.8 * math.cos(a), 24.4 + 11.8 * math.sin(a)))
    s.poly(pts)
    s.poly([(21.5, 14.6), (26.5, 14.6), (25.3, 26.6), (22.7, 26.6)], 0)
    s.disc(24, 31.4, 2.35, 0)


def coup(s):
    """Raised fist seen from the front."""
    s.poly([(16.2, 30), (32.6, 30), (31.4, 45.4), (17.2, 45.4)])            # wrist
    # palm
    s.line([(15.5, 22), (15.5, 27), (18.5, 32), (30.5, 32), (34.0, 26.5), (34.0, 20)], 5.0)
    s.poly([(14, 18), (36, 18), (35.4, 27.5), (31.5, 33.8), (17.6, 33.8), (13.6, 27.5)])
    # four fingers folded over
    for i, (x, y) in enumerate(((13.6, 11.2), (20.2, 8.6), (26.8, 8.8), (33.2, 11.4))):
        s.line([(x + 0.2, y), (x + 0.1, 20.5)], 6.5)
    for x in (16.95, 23.5, 30.0):
        s.poly([(x - 0.75, 4), (x + 0.75, 4), (x + 0.75, 21.4), (x - 0.75, 21.4)], 0)
    # thumb across, with a dark line around it
    s.line([(11.4, 24.6), (17.0, 24.0), (26.2, 25.4)], 9.4, 0)
    s.line([(11.4, 22.0), (12.0, 26.4)], 5.0)
    s.line([(12.4, 25.0), (17.6, 24.4), (25.4, 25.6)], 5.9)


def target(s):
    s.ring(24, 24, 13.6, 3.0)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        s.line([(24 + dx * 9.2, 24 + dy * 9.2), (24 + dx * 20.2, 24 + dy * 20.2)], 2.9)
    s.disc(24, 24, 2.7)


def dot(s):
    s.disc(24, 24, 10.5)


def ring(s):
    s.ring(24, 24, 17.6, 3.8)


def summit(s):
    """Two hands shaking."""
    # clasped hands as one body
    s.poly([(9.5, 13.6), (18.6, 13.6), (23.6, 15.2), (30.2, 13.2), (38.4, 13.6), (38.8, 28.0), (33.4, 30.6),
            (27.8, 36.6), (23.4, 38.4), (17.6, 34.6), (9.4, 28.2)])
    for a, b in (((15.0, 30.2), (18.2, 33.6)), ((19.0, 33.2), (22.2, 36.8)), ((25.4, 37.0), (28.2, 34.6)),
                 ((29.4, 34.4), (32.4, 31.6))):
        s.line([a, b], 5.2)
    # gaps between the fingers
    for a, b in (((18.2, 29.6), (15.6, 32.4)), ((22.4, 32.4), (19.6, 35.6)), ((26.2, 33.0), (29.2, 36.6)),
                 ((29.8, 29.6), (33.0, 33.0))):
        s.line([a, b], 1.5, 0)
    # thumb and index finger of the right hand lie over the left one
    s.line([(25.6, 15.2), (18.0, 21.6), (19.6, 25.0), (24.2, 24.2), (28.6, 20.8)], 1.7, 0)
    # cuffs with a gap
    s.poly([(8.0, 8), (12.4, 8), (12.4, 34), (8.0, 34)], 0)
    s.poly([(35.6, 8), (40.0, 8), (40.0, 34), (35.6, 34)], 0)
    s.poly([(2.4, 10.6), (9.4, 10.6), (10.4, 30.4), (2.4, 30.4)])
    s.poly([(45.6, 10.6), (38.6, 10.6), (37.6, 30.4), (45.6, 30.4)])


def table(s):
    """Round table with seats, the other sign for a summit (not used)."""
    s.disc(24, 24, 11)
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        s.disc(24 + 17.6 * math.cos(a), 24 + 17.6 * math.sin(a), 3.4)


def doctrine(s):
    """Shield: we protect our friends there."""
    s.poly([(24.2, 3.4), (18.0, 6.8), (7.0, 8.6), (7.0, 21.0), (9.4, 30.4), (15.4, 38.4), (24.2, 44.8)])
    s.mirror()
    s.poly(star(24, 23.0, 10.4, 4.25), 0)


def development(s):
    """Cogwheel: a development program."""
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        c, d = math.cos(a), math.sin(a)
        s.poly([(24 + r * c - w * d, 24 + r * d + w * c) for r, w in ((13, 5.2), (20.6, 3.7), (20.6, -3.7), (13, -5.2))])
    s.disc(24, 24, 15.4)
    s.disc(24, 24, 7.2, 0)


def pillar(s):
    """Column: a regional pillar is built up."""
    s.poly([(8.4, 4.4), (24.2, 4.4), (24.2, 9.6), (8.4, 9.6)])
    s.poly([(12.0, 11.2), (24.2, 11.2), (24.2, 14.8), (13.6, 14.8)])
    s.poly([(14.6, 14.6), (24.2, 14.6), (24.2, 35.4), (14.0, 35.4)])
    s.poly([(12.0, 35.0), (24.2, 35.0), (24.2, 38.4), (12.0, 38.4)])
    s.poly([(7.4, 39.8), (24.2, 39.8), (24.2, 44.6), (7.4, 44.6)])
    s.poly([(18.4, 17.2), (20.4, 17.2), (20.2, 33.0), (18.0, 33.0)], 0)
    s.mirror()
    s.poly([(23.0, 17.2), (25.0, 17.2), (25.0, 33.0), (23.0, 33.0)], 0)


def restraint(s):
    """Open hand: stay out of the quarrels there."""
    s.poly([(13.6, 25.0), (33.4, 23.0), (34.6, 34.0), (30.6, 42.0), (28.6, 45.4), (17.6, 45.4), (14.6, 39.0)])
    for (x0, y0), (x1, y1), w in (((16.6, 27), (13.9, 11.4), 5.3), ((22.4, 26), (21.5, 6.6), 5.4),
                                  ((28.2, 26), (29.3, 7.6), 5.4), ((32.2, 27), (36.3, 12.6), 4.9),
                                  ((15.4, 38.5), (6.4, 28.6), 5.6)):
        s.line([(x0, y0), (x1, y1)], w)


def push(s):
    """Two arrow heads to the right: which way the balance moves."""
    for x in (8.0, 22.0):
        s.poly([(x, 6), (x + 7.4, 6), (x + 19.0, 24), (x + 7.4, 42), (x, 42), (x + 11.6, 24)])


def push_left(s):
    push(s)
    s._put(np.asarray(s.img)[:, ::-1])


def choose(s):
    """Question mark: nothing has been chosen yet."""
    arc = [math.radians(a) for a in range(-170, 76, 5)]
    s.line([(24 + 10.4 * math.cos(a), 16.4 + 10.4 * math.sin(a)) for a in arc] + [(24, 29.6)], 6.0)
    s.disc(24, 39.6, 3.7)


MARKS = {f.__name__: f for f in (base, airbase, silo, submarine, spy, satellite, crisis, coup, target, dot, ring,
                                 summit, doctrine, development, pillar, restraint, push, push_left, choose)}


def draw(name):
    s = Sheet()
    MARKS[name](s)
    return s.finish()
