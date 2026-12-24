#!/usr/bin/env python3
"""The figures of the window "The Military Balance": rows of small missiles, jets, tanks, soldiers, warships and
submarines, each standing for a round number. White with a thin dark edge, so that the game can tint them; the same
outlines empty, for those that one side lacks. All of them face right, the game mirrors them.
Also the flag pin and the signs for bombs, trouble and rivals, the sign of the window and the line of light
between the two armies.

    python3 tools/ui_art/figures.py [output folder, default gfx/interface/cwp_ui]

Drawn with Pillow, no Blender needed. Coordinates are texture pixels, twice the size on the screen."""
import math
import pathlib
import sys

import numpy as np

import dds
import flat
import marks
import post

SS = marks.SS
TALL, WIDE = (48, 92), (100, 64)


class Figure(marks.Sheet):
    """A sheet that need not be square."""

    def __init__(self, size):
        self.size = size
        self.img = marks.Image.new('L', (size[0] * SS, size[1] * SS), 0)
        self.d = marks.ImageDraw.Draw(self.img)

    def box(self, x0, y0, x1, y1, r=0.0, on=1):
        self.d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], radius=r * SS, fill=255 * on)

    def _spread(self, shape, reach):
        """Grow a shape by `reach` pixels."""
        out = shape.copy()
        for part in (0.5, 1.0):
            for i in range(24):
                turn = math.tau * i / 24
                out = np.maximum(out, post.shift(shape, round(reach * part * SS * math.cos(turn)),
                                                 round(reach * part * SS * math.sin(turn))))
        return out

    def _shape(self):
        return np.asarray(self.img).astype(np.float32) / 255

    def _down(self, rgb, alpha):
        w, h = self.size
        img = np.concatenate([rgb, alpha[..., None]], -1).astype(np.float32)
        a = img[..., 3:4]
        block = (img * np.concatenate([a, a, a, np.ones_like(a)], -1)).reshape(h, SS, w, SS, 4).mean((1, 3))
        block[..., :3] /= np.maximum(block[..., 3:4], 1e-6)
        return block

    def full(self):
        """White, darker toward the feet, with a dark edge."""
        shape = self._shape()
        wide = self._spread(shape, 1.5)
        shade = 1.0 - 0.22 * np.linspace(0, 1, shape.shape[0])[:, None, None]
        rgb = shade * shape[..., None] + np.array([0.03, 0.04, 0.05]) * (1 - shape[..., None])
        return self._down(rgb, np.maximum(shape, wide * 0.85))

    def empty(self):
        """Only the outline: a figure that is missing."""
        shape = self._shape()
        inner = 1 - self._spread(1 - shape, 2.0)
        return self._down(np.ones(shape.shape + (3,), np.float32), np.clip(shape - inner, 0, 1) * 0.95 + inner * 0.10)


def man(s):
    s.line([(37, 7), (31, 47)], 3.2)  # rifle on the shoulder
    s.poly([(29, 34), (36, 31), (37.5, 40), (31, 44)])
    s.disc(23, 13, 9.2)  # helmet
    s.box(8, 13.5, 38, 30, on=0)
    s.line([(12.5, 14), (33.5, 14)], 2.8)
    s.disc(23, 18, 5.8)
    s.line([(37, 7), (31.4, 44)], 3.2)
    s.poly([(14, 27), (20, 24.5), (27, 24.5), (32, 27), (32, 51), (14.5, 51)])
    s.line([(14.5, 30), (11.5, 41), (15, 50)], 6)  # left arm
    s.line([(31, 30), (34.5, 39), (31, 45)], 5.5)
    s.box(13, 48, 33, 52.5, 1)
    s.poly([(14.5, 52), (23, 52), (21.5, 84), (14, 84)])  # legs
    s.poly([(24.3, 52), (32.5, 52), (34.5, 84), (27.2, 84)])
    s.box(11.5, 82, 21.8, 89.5, 2)
    s.box(27, 82, 38.5, 89.5, 2)


def missile(s):
    top = [(24 + 6.6 * math.sin(math.pi / 2 * t), 26 - 23 * math.cos(math.pi / 2 * t)) for t in np.linspace(0, 1, 14)]
    s.poly(top + [(30.6, 80), (17.4, 80)] + [(48 - x, y) for x, y in reversed(top)])
    s.poly([(18, 60), (7, 82), (7, 88), (18, 80)])
    s.poly([(30, 60), (41, 82), (41, 88), (30, 80)])
    s.poly([(20, 80), (28, 80), (30.5, 88), (17.5, 88)])
    s.box(16, 28, 32, 30.4, on=0)
    s.box(16, 55, 32, 57.4, on=0)


def bomb(s):
    """A gravity bomb of the first generation, nose down, with its box tail."""
    s.d.ellipse([(24 - 15.5) * SS, 36 * SS, (24 + 15.5) * SS, 89 * SS], fill=255)
    s.poly([(17, 24), (31, 24), (35, 50), (13, 50)])
    s.box(10, 6, 38, 25, 1.5)
    s.box(14, 9.4, 22.3, 21.6, on=0)
    s.box(25.7, 9.4, 34, 21.6, on=0)
    s.box(9, 43, 39, 45.2, on=0)


def propeller(s):
    s.poly([(91, 32), (87, 28.4), (74, 26.6), (52, 27), (8, 30.4), (8, 33.6), (52, 37), (74, 37.4), (87, 35.6)])
    s.poly([(72, 32), (68, 24), (62, 3), (52, 3), (47, 24), (47, 40), (52, 61), (62, 61), (68, 40)])
    s.poly([(20, 32), (18, 21), (10, 21), (8, 32), (10, 43), (18, 43)])
    s.line([(93.5, 18), (93.5, 46)], 2.0)
    s.disc(91, 32, 2.6)
    s.box(52, 30.2, 63, 33.8, 1.6, on=0)


def flying_wing(s):
    half = [(90, 32), (30, 2), (20, 8), (41, 20), (29, 26.5), (36, 29.6), (27, 32)]
    s.poly(half)
    s.poly([(x, 64 - y) for x, y in half])
    s.box(68, 29.8, 77, 31.2, 0.6, on=0)
    s.box(68, 32.8, 77, 34.2, 0.6, on=0)


def jet(s):
    s.poly([(98, 32), (90, 29.4), (78, 27.6), (60, 26.6), (24, 27), (6, 28.6), (6, 35.4), (24, 37), (60, 37.4), (78, 36.4), (90, 34.6)])
    for side in (1, -1):
        def m(points):
            return [(x, 32 + side * (y - 32)) for x, y in points]
        s.poly(m([(66, 28), (56, 23.5), (30, 3), (21, 3), (31, 28)]))
        s.poly(m([(21, 28), (9, 14), (3, 14), (8, 28)]))
        s.line(m([(72, 26.2), (54, 25.0)]), 4)
    s.box(73, 30.6, 84, 33.4, 1.4, on=0)


def tank(s):
    s.box(7, 42, 87, 59, 8)
    for x in range(17, 80, 12):
        s.disc(x + 1, 50.8, 4.2, on=0)
        s.disc(x + 1, 50.8, 1.7)
    s.poly([(4, 39), (12, 32), (78, 32), (92, 39.5), (88, 44.5), (7, 44.5)])
    s.poly([(24, 32.5), (28, 21), (38, 16.5), (57, 16.5), (66, 22), (67, 32.5)])
    s.box(36, 11.5, 49, 18, 2.5)
    s.line([(64, 24), (97, 21.6)], 3.8)
    s.box(80, 20, 86, 25.4, 1.4)
    s.line([(29, 21), (24, 3)], 1.3)


def old_tank(s):
    s.box(6, 41, 90, 59, 9)
    for x in range(17, 82, 15):
        s.disc(x + 1, 50, 6.0, on=0)
        s.disc(x + 1, 50, 3.0)
    s.poly([(4, 40), (17, 30.5), (74, 30.5), (93, 41), (88, 44.5), (7, 44.5)])
    s.poly([(30, 31), (32, 21), (39, 15.5), (56, 15), (64, 20), (66, 31)])
    s.box(40, 11.5, 49, 17, 2)
    s.line([(62, 24.5), (90, 23.4)], 3.4)


def new_tank(s):
    s.box(8, 43, 88, 59, 7)
    for x in range(17, 82, 11):
        s.disc(x + 1, 53.2, 3.7, on=0)
        s.disc(x + 1, 53.2, 1.5)
    s.poly([(2, 41), (7, 33.5), (80, 33.5), (97, 40.5), (90, 47.5), (6, 47.5)])
    s.poly([(17, 32.6), (21, 19.5), (56, 18), (77, 27), (66, 32.6)])
    s.box(40, 12.5, 49, 19, 1.5)
    s.line([(68, 25.6), (98, 24.0)], 3.6)
    s.box(80, 22.4, 85, 27.4, 1.2)
    s.line([(25, 20), (22, 4)], 1.2)
    s.line([(31, 20), (30, 8)], 1.2)


def old_warship(s):
    s.poly([(1, 40), (30, 40.5), (62, 39.5), (99, 33), (91, 55), (8, 55)])
    s.poly([(26, 41), (26, 32), (45, 32), (45, 26), (60, 26), (64, 41)])
    s.poly([(31, 33), (33, 21), (41, 21), (42, 33)])
    s.line([(50, 28), (50, 6)], 2.2)
    s.line([(43.5, 13), (56.5, 13)], 1.8)
    s.line([(46, 19), (54, 19)], 1.8)
    s.line([(50, 8), (31, 32)], 0.9)
    s.box(68, 33.5, 78, 41, 1.6)
    s.line([(76, 35.5), (90, 31)], 2.2)
    s.box(11, 35, 20, 41, 1.6)
    s.line([(12, 36.5), (1.5, 33.5)], 2.0)
    s.box(47, 29, 59, 30.6, on=0)


def new_warship(s):
    s.poly([(2, 41.5), (30, 41.5), (66, 40.5), (99, 33.5), (90, 55), (8, 55)])
    s.poly([(38, 42), (41, 25), (47, 21), (59, 21), (65, 30), (68, 42)])
    s.poly([(22, 42), (24, 28), (33, 28), (35, 42)])
    s.line([(50, 22), (45, 4)], 2.2)
    s.line([(42, 11.5), (53, 11.5)], 1.7)
    s.disc(55.5, 18.5, 3.4)
    s.poly([(7, 42), (8, 33.5), (18, 31), (18, 42)])
    s.box(73, 34.5, 81, 41, 1.8)
    s.line([(79, 36.5), (91, 33.6)], 1.9)
    s.box(46, 28, 62, 29.8, on=0)


def submarine(s):
    xs = np.linspace(0, 1, 40)
    half = [7.6 * min(1.0, (t / 0.36) ** 0.72 if t < 0.36 else 1.0, ((1 - t) / 0.13) ** 0.5 if t > 0.87 else 1.0) for t in xs]
    s.poly([(5 + 92 * t, 40 - h) for t, h in zip(xs, half)] + [(5 + 92 * t, 40 + h) for t, h in reversed(list(zip(xs, half)))])
    s.poly([(49, 34), (51.5, 19), (65, 19), (68.5, 34)])
    s.line([(45, 25), (73, 25)], 2.2)
    s.line([(57, 20), (57, 9)], 1.8)
    s.line([(61, 20), (61, 13)], 1.6)
    s.poly([(5, 40), (3, 28), (10, 28), (17, 38), (17, 42), (10, 52), (3, 52)])


def pin():
    """A pole with a round head, 48x64: its foot stands at 6,62. The game draws a small flag beside it."""
    s = Figure((48, 64))
    s.line([(6, 8), (6, 58)], 2.6)
    s.poly([(4.7, 56), (7.3, 56), (6, 63)])
    s.disc(6, 6.5, 4.4)
    return s.full()


def balance():
    """The sign of the window: a pair of scales, 96x96."""
    s = Figure((96, 96))
    s.line([(48, 14), (48, 80)], 6)
    s.line([(12, 27), (84, 17)], 5)
    s.disc(48, 13, 6.5)
    s.poly([(30, 88), (34, 79), (62, 79), (66, 88)])
    for x, y in ((14, 27), (82, 17)):
        s.line([(x, y), (x - 11, y + 30)], 2.4)
        s.line([(x, y), (x + 11, y + 30)], 2.4)
        s.d.pieslice([(x - 15) * SS, (y + 14) * SS, (x + 15) * SS, (y + 44) * SS], 0, 180, fill=255)
    return s.full()


def bomb_sign():
    """A country with nuclear weapons: the three blades of the radiation sign on a dark disc, 48x48."""
    s = Figure((48, 48))
    s.disc(24, 24, 20)
    disc = s.full()
    s = Figure((48, 48))
    s.d.pieslice([5 * SS, 5 * SS, 43 * SS, 43 * SS], 0, 360, fill=0)
    for turn in (30, 150, 270):
        s.d.pieslice([6 * SS, 6 * SS, 42 * SS, 42 * SS], turn - 30, turn + 30, fill=255)
    s.disc(24, 24, 7.4, on=0)
    s.disc(24, 24, 4.2)
    blades = s._down(np.ones((48 * SS, 48 * SS, 3), np.float32), s._shape())
    alpha = blades[..., 3:4]
    disc[..., :3] = np.array([0.035, 0.042, 0.050]) * (1 - alpha) + alpha
    return disc


def rival():
    """A rival country: two crossed swords, 48x48."""
    s = Figure((48, 48))
    for side in (1, -1):
        def at(x, y, side=side):
            return 24 + side * (x - 24), y
        s.poly([at(8.4, 5), at(12.6, 7), at(34.4, 31.4), at(31.4, 34.4), at(7, 12.6), at(5, 8.4)])
        s.line([at(25.6, 38.4), at(38.4, 25.6)], 4.2)
        s.line([at(33, 33), at(41, 41)], 4.6)
        s.disc(*at(42.2, 42.2), 3.4)
    return s.full()


def alert():
    """Trouble at a place on the map: an amber triangle with an exclamation mark, 48x48."""
    s = Figure((48, 48))
    corners = [(24, 8), (41, 39), (7, 39)]
    s.poly(corners)
    s.line(corners + corners[:1], 5.2)
    sign = s.full()
    s = Figure((48, 48))
    s.poly([(21, 15), (27, 15), (25.6, 29), (22.4, 29)])
    s.disc(24, 34.2, 2.6)
    mark = s._down(np.ones((48 * SS, 48 * SS, 3), np.float32), s._shape())[..., 3:4]
    dark = np.array([0.035, 0.042, 0.050])
    lit = sign[..., :3].max(-1, keepdims=True) * np.array([1.0, 0.69, 0.18])
    sign[..., :3] = np.where(sign[..., :3].max(-1, keepdims=True) > 0.3, lit, dark) * (1 - mark) + dark * mark
    return sign


def light(size=(64, 64)):
    """The line where the two armies meet: a bright core that fades to both sides; stretched upward by the game."""
    w, h = size
    x = np.abs(np.arange(w) + 0.5 - w / 2)
    a = np.clip(np.exp(-(x / 1.7) ** 2) + 0.34 * np.exp(-(x / 9.0) ** 2) * np.clip(1 - x / (w / 2), 0, 1), 0, 1)
    img = np.ones((h, w, 4), np.float32)
    img[..., 3] = a[None, :]
    return img


# One picture per kind of weapon. Its frames are the looks of different times: the window shows the one that the leader
# of a camp has the technology for
FIGURES = {'warhead': ((bomb, missile), TALL), 'soldier': ((man,), TALL),
           'aircraft': ((propeller, jet, flying_wing), WIDE), 'tank': ((old_tank, tank, new_tank), WIDE),
           'warship': ((old_warship, new_warship), WIDE), 'submarine': ((submarine,), WIDE)}


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'gfx/interface/cwp_ui')
    (out / 'figures').mkdir(parents=True, exist_ok=True)
    for name, (looks, size) in FIGURES.items():
        full, empty = [], []
        for paint in looks:
            s = Figure(size)
            paint(s)
            full.append(s.full())
            empty.append(s.empty())
        dds.write(str(out / 'figures' / f'{name}.dds'), np.concatenate(full, 1))
        dds.write(str(out / 'figures' / f'{name}_empty.dds'), np.concatenate(empty, 1))
    dds.write(str(out / 'figures' / 'light.dds'), light())
    dds.write(str(out / 'marks' / 'pin.dds'), pin())
    dds.write(str(out / 'marks' / 'balance.dds'), balance())
    dds.write(str(out / 'marks' / 'bomb.dds'), bomb_sign())
    dds.write(str(out / 'marks' / 'alert.dds'), alert())
    dds.write(str(out / 'marks' / 'rival.dds'), rival())
    print(f'{len(FIGURES) * 2 + 6} pictures in {out}')


if __name__ == '__main__':
    main()
