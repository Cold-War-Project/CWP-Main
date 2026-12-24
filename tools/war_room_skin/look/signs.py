"""The signs: one family of flat ivory drawings on keys, in the status line, on situations and alerts.

Everything is told by shape. A sign is a solid piece of ivory with lines cut out of it, lit from above
and with a dark lower edge, so that it stands on black lacquer and on lit green cloth. Colour is a
lamp: at most one small part of a sign burns, and only where the colour says something.

    red   anger, loss        amber  danger, attention        green  growth, consent        blue  influence, info

signs/signs.tsv   which picture of the game shows which sign: path, width, height, how much of the
                  frame it fills (percent) and the sign itself. " | " splits frames in one file,
                  " || " rows of frames.
signs/glyphs.tsv  outlines from game-icons.net (CC BY 3.0) with their authors, for hands and animals.
                  All other signs are drawn below, in a field of 100 by 100.

Writing of a sign:   crate + arrow!amber@r*50^90
    name      a function below or a glyph
    !colour   red amber green blue off: the lamp part of the drawing, or all of it if it has none
    @place    c t b l r tl tr bl br or x,y in percent; the first sign stands in the middle, the next bottom right
    *size     percent of the frame of the sign, 100 for the first and 52 for the next
              (a sign with another one in a corner makes room for it: 88 percent, in the opposite corner)
    ^turn     degrees clockwise; ~ mirrors
A sign on top of another cuts a gap around itself. "seat: " before a sign puts a black disc under it.
"""
import functools
import os
import re

import numpy as np
from scipy import ndimage

from base import AMBER, GREEN, RED_LAMP, SIGN, SIGN_OFF, WEST, seat
from build import tex
from paint import Tex, circle, clip, ellipse, grey, polygon, polyline, rgb, round_box, smooth, strip

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "signs")
INKS = {"red": RED_LAMP, "amber": AMBER, "green": GREEN, "blue": WEST, "off": SIGN_OFF}
SECOND = "#8F8C80"          # second tone of the large drawings


# --- the field a sign is drawn in ------------------------------------------------------------------
class Pen:
    """100 by 100, y down. Every method gives a distance, negative inside the shape."""

    def __init__(self, x, y):
        self.x, self.y = x, y

    def at(self, x, y, scale=1.0, turn=0.0, flip=False):
        """A field whose middle lies at x, y of this one. Distances in it must be multiplied by scale."""
        c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
        u, v = (self.x - x) / scale, (self.y - y) / scale
        a = u * c + v * s
        return Pen(50 + (-a if flip else a), 50 + v * c - u * s)

    def line(self, *pts, w=9.0):
        return polyline(self.x, self.y, pts) - w / 2

    def rect(self, x0, y0, x1, y1, r=0.0):
        return round_box(self.x, self.y, x0, y0, x1, y1, r)

    def disc(self, cx, cy, r):
        return circle(self.x, self.y, cx, cy, r)

    def egg(self, cx, cy, rx, ry, turn=0.0):
        c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
        u, v = self.x - cx, self.y - cy
        return ellipse(u * c + v * s, v * c - u * s, 0, 0, rx, ry)

    def ring(self, cx, cy, r, w):
        return np.abs(self.disc(cx, cy, r)) - w / 2

    def bow(self, cx, cy, r, w, a0, a1, ry=None):
        """Part of a ring; angles from up, clockwise."""
        a = np.radians(np.linspace(a0, a1, 25))
        return polyline(self.x, self.y, [(cx + r * np.sin(i), cy - (ry or r) * np.cos(i)) for i in a]) - w / 2

    def poly(self, *pts, r=0.0):
        """Polygon, corners rounded by r."""
        return polygon(self.x, self.y, pts) - r

    def wave(self, x0, x1, y0, y1, lift=5.0, turns=1.0):
        """Cloth in the wind."""
        a = np.linspace(0, 1, 17)
        top = [(x0 + (x1 - x0) * i, y0 - lift * np.sin(2 * np.pi * turns * i)) for i in a]
        return self.poly(*top, *[(x, y + y1 - y0) for x, y in top[::-1]])


def join(*d):
    return functools.reduce(np.minimum, d)


def meet(*d):
    return functools.reduce(np.maximum, d)


def less(a, *b):
    """a without b"""
    return functools.reduce(lambda p, q: np.maximum(p, -q), b, a)


def over(top, below, gap=5.0):
    """One piece in front of another, with a gap between them."""
    return join(top, less(below, top - gap))


SIGNS = {}


def sign(fn):
    """A drawing returns one distance, or layers from back to front: [(ink, distance)] with the inks
    'a' ivory, 'b' second tone and 'c' the part that burns if the table gives it a colour."""
    SIGNS[fn.__name__.rstrip("_")] = fn
    return fn


# --- marks -------------------------------------------------------------------------------------------
@sign
def arrow(p):
    return join(p.rect(8, 40, 60, 60), p.poly((94, 50), (50, 14), (50, 86)))


@sign
def head(p):
    """Head of an arrow, for the smallest pictures."""
    return p.poly((50, 14), (92, 82), (8, 82), r=2)


@sign
def heads(p):
    return join(p.poly((50, 6), (88, 46), (12, 46)), p.poly((50, 52), (88, 92), (12, 92)))


@sign
def back(p):
    return join(p.line((56, 84), (74, 74), (82, 56), (74, 40), (58, 32), (38, 32), w=12),
                p.poly((6, 32), (42, 6), (42, 58)))


@sign
def cross(p):
    return join(p.line((16, 16), (84, 84), w=15), p.line((84, 16), (16, 84), w=15))


@sign
def tick(p):
    return p.line((12, 54), (38, 80), (88, 20), w=15)


@sign
def plus(p):
    return join(p.rect(42, 10, 58, 90), p.rect(10, 42, 90, 58))


@sign
def minus(p):
    return p.rect(10, 42, 90, 58)


@sign
def side(p):
    """Triangle to the right."""
    return p.poly((78, 50), (24, 8), (24, 92))


@sign
def pause(p):
    return join(p.rect(18, 12, 42, 88, 2), p.rect(58, 12, 82, 88, 2))


@sign
def play(p):
    return p.poly((88, 50), (18, 10), (18, 90), r=2)


@sign
def play_next(p):
    return join(p.poly((70, 50), (10, 12), (10, 88), r=2), p.rect(74, 10, 88, 90, 2))


@sign
def ask(p):
    return join(p.line(*[(50 + 21 * np.sin(a), 32 - 20 * np.cos(a)) for a in np.radians(np.arange(-80, 141, 20))],
                       (50, 62), w=14), p.disc(50, 85, 9))


@sign
def alarm(p):
    """Exclamation mark."""
    return join(p.poly((38, 8), (62, 8), (57, 62), (43, 62), r=2), p.disc(50, 84, 10))


@sign
def dots(p):
    return join(*[p.disc(x, 50, 11) for x in (14, 50, 86)])


@sign
def dot(p):
    return p.disc(50, 50, 40)


@sign
def bars(p):
    return join(*[p.rect(10, y - 6.5, 90, y + 6.5, 2) for y in (18, 50, 82)])


@sign
def rows(p):
    return join(*[p.rect(10, y - 5, 90, y + 5, 1) for y in (15, 38, 62, 85)])


@sign
def squares(p):
    return join(*[p.rect(8 + 30 * i, 8 + 30 * j, 32 + 30 * i, 32 + 30 * j, 1.5) for i in range(3) for j in range(3)])


@sign
def tiles(p):
    return join(p.rect(8, 8, 48, 92), p.rect(56, 8, 92, 46), p.rect(56, 54, 71, 92), p.rect(79, 54, 92, 92))


@sign
def pie(p):
    slice_ = meet(p.disc(55, 45, 42), 55 - p.x, p.y - 45)
    return over(slice_, p.disc(48, 52, 41), 6)


def ringed(p, mark):
    return [("a", p.ring(50, 50, 42, 9)), ("c", mark)]


@sign
def info(p):
    return ringed(p, join(p.disc(50, 29, 7.5), p.rect(43, 42, 57, 77, 2)))


@sign
def maybe(p):
    q = p.at(50, 50, 0.56)
    return ringed(p, ask(q) * 0.56)


@sign
def warning(p):
    return ringed(p, join(p.poly((43, 23), (57, 23), (54, 56), (46, 56), r=2), p.disc(50, 72, 7)))


@sign
def undecided(p):
    return ringed(p, join(*[p.disc(x, 50, 6.5) for x in (30, 50, 70)]))


@sign
def refused(p):
    return ringed(p, join(p.line((33, 33), (67, 67), w=10), p.line((67, 33), (33, 67), w=10)))


@sign
def fetch(p):
    """Something that has to be loaded."""
    return ringed(p, join(p.rect(43, 24, 57, 52), p.poly((50, 78), (28, 50), (72, 50))))


@sign
def lamps(p):
    """The ring of lamps above the table: the sign of the room itself."""
    return join(p.disc(50, 50, 9), *[p.disc(50 + 40 * np.sin(a), 50 - 40 * np.cos(a), 7.2)
                                     for a in np.arange(12) * np.pi / 6])


@sign
def box(p):
    return less(p.rect(8, 8, 92, 92, 8), p.rect(18, 18, 82, 82, 4))


@sign
def box_tick(p):
    mark = p.line((28, 46), (46, 66), (88, 10), w=14)
    return [("a", less(box(p), mark - 6)), ("c", mark)]


@sign
def fork(p):
    """Two ways of doing it: the heads tell the kind."""
    heads_ = join(p.poly((14, 6), (44, 6), (10, 40)), p.poly((86, 6), (56, 6), (90, 40)))
    return [("a", join(p.rect(43, 52, 57, 96), p.line((50, 58), (27, 31), w=14), p.line((50, 58), (73, 31), w=14))),
            ("c", heads_ - 1)]


@sign
def merge(p):
    return join(p.line((8, 20), (30, 20), (50, 50), w=13), p.line((8, 80), (30, 80), (50, 50), w=13),
                p.rect(46, 43.5, 64, 56.5), p.poly((96, 50), (62, 24), (62, 76)))


@sign
def swap(p):
    """Two arrows past each other."""
    return join(p.rect(8, 24, 60, 40), p.poly((94, 32), (58, 6), (58, 58)), p.rect(40, 62, 92, 78),
                p.poly((6, 70), (42, 44), (42, 96)))


@sign
def crossing(p):
    """Two ways change places."""
    a = join(p.line((8, 26), (30, 26), (62, 74), (74, 74), w=12), p.poly((96, 74), (70, 54), (70, 94)))
    b = join(p.line((8, 74), (30, 74), (62, 26), (74, 26), w=12), p.poly((96, 26), (70, 6), (70, 46)))
    return over(a, b, 6)


@sign
def cycle(p):
    ring = less(p.ring(50, 50, 33, 12), p.poly((50, 50), (100, 4), (104, 50)), p.poly((50, 50), (0, 96), (-4, 50)))
    return join(ring, p.poly((64, 53), (102, 53), (83, 28)), p.poly((36, 47), (-2, 47), (17, 72)))


@sign
def lens(p):
    return join(p.ring(40, 40, 27, 12), p.line((62, 62), (88, 88), w=17))


@sign
def target(p):
    ticks = [p.rect(45.5, y, 54.5, y + 24) for y in (4, 72)] + [p.rect(x, 45.5, x + 24, 54.5) for x in (4, 72)]
    return join(p.ring(50, 50, 29, 9), p.disc(50, 50, 7), *ticks)


@sign
def half_left(p):
    """Half of it goes that way."""
    return join(p.ring(72, 50, 20, 7), meet(p.disc(72, 50, 20), 72 - p.x), p.poly((4, 50), (28, 28), (28, 72)),
                p.rect(26, 43, 42, 57))


@sign
def all_left(p):
    return join(p.disc(72, 50, 23), p.poly((4, 50), (28, 28), (28, 72)), p.rect(26, 43, 42, 57))


@sign
def swirl(p):
    """Turn and look closer."""
    view = lens(p.at(50, 40, 0.62)) * 0.62
    way = less(join(p.bow(50, 62, 46, 9, -205, -58, 24), p.bow(50, 62, 46, 9, 58, 205, 24)), view - 5,
               p.rect(38, 78, 62, 96))
    return join(view, way, p.poly((36, 70), (36, 98), (58, 85)))


@sign
def percent(p):
    return join(p.line((80, 8), (20, 92), w=11), p.ring(24, 25, 14, 10), p.ring(76, 75, 14, 10))


@sign
def chosen(p):
    return ringed(p, p.line((30, 52), (45, 67), (71, 33), w=11))


@sign
def chevron(p):
    return p.poly((50, 14), (96, 62), (96, 88), (50, 42), (4, 88), (4, 62))


@sign
def chevrons(p):
    """The leading one is the lamp."""
    first, second = [p.poly((50, y), (92, y + 38), (92, y + 58), (50, y + 20), (8, y + 58), (8, y + 38)) for y in (4, 38)]
    return [("c", first), ("a", second)]


@sign
def podium(p):
    return join(p.rect(35, 14, 65, 94), p.rect(3, 40, 31, 94), p.rect(69, 58, 97, 94))


@sign
def rising(p):
    return join(*[p.rect(x, y, x + 19, 94, 1) for x, y in ((4, 66), (28.3, 46), (52.6, 26), (77, 6))])


@sign
def curve_up(p):
    return join(p.line((6, 6), (6, 94), (94, 94), w=9), p.line((20, 74), (42, 50), (56, 62), (78, 34), w=9),
                p.poly((92, 14), (90, 46), (62, 22)))


@sign
def ruler(p):
    return less(p.rect(2, 30, 98, 70, 3), *[p.rect(x - 2.6, 20, x + 2.6, 55 if i % 2 else 46) for i,
                                            x in enumerate((17, 33.5, 50, 66.5, 83))])


@sign
def pulse(p):
    """How it is doing."""
    return p.line((3, 54), (24, 54), (36, 18), (54, 86), (67, 54), (97, 54), w=10)


@sign
def pushpin(p):
    q = p.at(50, 50, 1.0, 40)
    return join(q.rect(28, 2, 72, 14, 3), q.poly((36, 18), (64, 18), (68, 44), (32, 44)), q.rect(20, 48, 80, 59, 3),
                q.poly((46, 63), (54, 63), (51, 100), (49, 100)))


@sign
def magnet(p):
    """Attraction."""
    bow = join(p.bow(50, 56, 31, 25, 90, 270), p.rect(6.5, 26, 31.5, 57), p.rect(68.5, 26, 93.5, 57))
    return join(bow, p.rect(6.5, 6, 31.5, 21), p.rect(68.5, 6, 93.5, 21))


@sign
def mood(p):
    return less(p.disc(50, 50, 45), p.egg(34, 38, 6, 9), p.egg(66, 38, 6, 9), p.bow(50, 46, 26, 8, 110, 250))


def level(n, p):
    """Roman numbers in a ring."""
    if n == 4:
        mark = join(p.rect(28, 31, 35.5, 69), p.line((44, 31), (56, 67), (68, 31), w=7.5))
    else:
        mark = join(*[p.rect(50 + (i - (n - 1) / 2) * 13.5 - 4, 31, 50 + (i - (n - 1) / 2) * 13.5 + 4, 69)
                      for i in range(n)])
    return join(p.ring(50, 50, 43, 8), mark)


SIGNS.update({f"level{n}": functools.partial(level, n) for n in (1, 2, 3, 4)})


def steps(p, n):
    """Low, high, highest: n of three lights burn."""
    bar = [p.rect(27, y, 73, y + 25, 2) for y in (71, 37.5, 4)]
    return [("b", join(*bar[n:])), ("c", join(*bar[:n]))] if n < 3 else [("c", join(*bar))]


SIGNS.update({f"steps{n}": functools.partial(steps, n=n) for n in (1, 2, 3)})


@sign
def zero(p):
    return less(p.egg(50, 50, 28, 42), p.egg(50, 50, 13, 27))


def gauge(p, step):
    """How two countries stand with each other, from hostile (0, left) to friendly (6, right)."""
    angle = np.degrees(np.arctan2(p.x - 50, 72 - p.y))
    band = p.ring(50, 72, 40, 17)
    part = [meet(band, np.radians(np.abs(angle - 26 * i + 78) - 10.5) * 40) for i in range(7)]
    a = np.radians(26 * step - 78)
    needle = join(p.poly((50 + 25 * np.sin(a), 72 - 25 * np.cos(a)), (50 + 7 * np.cos(a), 72 + 7 * np.sin(a)),
                         (50 - 7 * np.cos(a), 72 - 7 * np.sin(a)), r=1.5), p.disc(50, 72, 9))
    return [("b", join(*part[:step], *part[step + 1:])), ("c", part[step] - 2.4), ("a", needle)]


SIGNS.update({f"gauge{i}": functools.partial(gauge, step=i) for i in range(7)})


# --- people --------------------------------------------------------------------------------------------
@sign
def person(p):
    return join(p.disc(50, 27, 19), meet(p.rect(16, 52, 84, 130, 28), p.y - 94))


@sign
def pair(p):
    front = join(p.disc(35, 34, 16), meet(p.rect(6, 55, 64, 120, 24), p.y - 94))
    rear = join(p.disc(68, 26, 15), meet(p.rect(42, 46, 95, 120, 22), p.y - 94))
    return over(front, rear, 6)


@sign
def people(p):
    front = join(p.disc(50, 31, 15), meet(p.rect(25, 51, 75, 120, 21), p.y - 94))
    rear = join(p.disc(18, 36, 11.5), p.disc(82, 36, 11.5), p.rect(-1, 53, 36, 120, 15), p.rect(64, 53, 101, 120, 15))
    return over(front, meet(rear, p.y - 88), 5.5)


@sign
def assimilated(p):
    """Two people become one people: the second is only half drawn."""
    front = person(p.at(37, 50, 0.86)) * 0.86
    rear = person(p.at(66, 50, 0.86)) * 0.86
    return join(less(np.abs(rear + 3.5) - 3.5, front - 5), front)


@sign
def employed(p):
    return [("a", person(p.at(50, 50, 0.60)) * 0.60), ("c", p.ring(50, 50, 43, 9))]


@sign
def soldier(p):
    """Bust with a steel helmet, chin strap and rifle."""
    helmet = join(meet(p.egg(46, 38, 29, 33), p.y - 32), p.poly((17, 30), (75, 30), (80, 43), (12, 43), r=1.5))
    face = less(p.egg(46, 46, 18, 21), helmet - 4.5)
    rifle = join(p.line((90, 4), (79, 94), w=7.5), p.line((84, 58), (81, 84), w=14))
    chest = less(meet(p.rect(6, 70, 84, 130, 23), p.y - 94), face - 4.5, rifle - 4.5)
    return join(helmet, less(face, p.line((27, 40), (46, 64), (65, 40), w=3.5)), chest, rifle)


@sign
def recruit(p):
    """Bust with a side cap: called up, not yet a soldier."""
    cap = p.poly((24, 26), (34, 6), (66, 10), (78, 28), (74, 32), (28, 30), r=2)
    face = less(p.egg(50, 38, 19, 24), cap - 4.5)
    chest = less(meet(p.rect(12, 67, 88, 130, 23), p.y - 94), face - 4.5, p.line((22, 60), (74, 100), w=5.5))
    return join(cap, face, chest)


@sign
def speaker(p):
    """Someone behind a rostrum with microphones."""
    desk = p.poly((22, 62), (78, 62), (71, 96), (29, 96))
    mikes = join(p.line((30, 62), (36, 47), w=5), p.line((70, 62), (64, 47), w=5), p.disc(37, 44, 5.5), p.disc(63, 44, 5.5))
    body = join(p.disc(50, 20, 15), meet(p.rect(20, 40, 80, 100, 20), p.y - 58))
    return join(desk, mikes, less(body, mikes - 4))


@sign
def protester(p):
    """Raised fist: against the government."""
    arm = join(p.line((76, 66), (76, 32), w=14), p.rect(65, 6, 88, 30, 6))
    body = join(p.disc(38, 32, 16), meet(p.rect(8, 53, 70, 130, 24), p.y - 94))
    return join(over(arm, body, 5), p.rect(56, 62, 83, 76, 6))


@sign
def vacancy(p):
    """A place nobody has taken."""
    d = person(p)
    return np.abs(d + 4) - 4


@sign
def sliver(p):
    """The smallest share."""
    thin = p.poly((58, 46), (96, 14), (103, 42))
    return [("a", less(p.disc(46, 52, 42), p.poly((46, 52), (112, -6), (124, 42)))), ("c", meet(thin, p.disc(46, 52, 54)))]


def cell(p, cx, y0, y1, half, hollow):
    d = p.rect(cx - half, y0, cx + half, y1, 2)
    return np.abs(d + 3.2) - 3.2 if hollow else d


def chart_of_ranks(p, own):
    """Patron above clients; the part that is meant is solid."""
    lines = join(p.rect(46.5, 36, 53.5, 60), p.rect(12, 50, 88, 57), p.rect(12, 50, 19, 66), p.rect(81, 50, 88, 66))
    top = cell(p, 50, 4, 40, 25, own != "patron")
    low = join(*[cell(p, x, 65, 95, 13.5, own == "patron") for x in (15.5, 50, 84.5)])
    return less(join(lines, top, low), *([p.rect(31, 10.4, 69, 33.6)] if own != "patron" else []))


SIGNS.update(patron=lambda p: chart_of_ranks(p, "patron"), client=lambda p: chart_of_ranks(p, "client"))


@sign
def cake(p):
    """Age."""
    return join(p.rect(45.5, 22, 54.5, 42), p.poly((50, 2), (56, 12), (50, 18), (44, 12), r=1), p.rect(16, 44, 84, 64, 4),
                p.rect(6, 69, 94, 94, 4))


# --- hands, hearts, signs of consent and anger -------------------------------------------------------
@sign
def thumb(p):
    """Thumb up; the cuff is the lamp."""
    fingers = less(p.rect(38, 44, 92, 94, 10), *[p.rect(62, y, 100, y + 4.5) for y in (54, 66.5, 79)])
    up = p.poly((38, 52), (48, 12), (58, 8), (66, 16), (62, 50), r=3)
    return [("a", join(fingers, up)), ("c", p.rect(8, 46, 29, 94, 3))]


@sign
def thumb_down(p):
    return thumb(Pen(p.x, 100 - p.y))


@sign
def heart(p):
    return join(p.disc(29, 34, 23), p.disc(71, 34, 23), p.poly((11.9, 49.4), (50, 92), (88.1, 49.4), (50, 20)))


@sign
def popular(p):
    return less(heart(p), join(*[d for _, d in thumb(p.at(50, 42, 0.44))]) * 0.44)


@sign
def fist(p):
    fingers = less(p.rect(14, 8, 86, 52, 10), *[p.rect(x - 2.3, 0, x + 2.3, 40) for x in (32, 50, 68)])
    thumb_ = p.line((22, 58), (60, 56), w=16)
    return join(thumb_, less(join(fingers, p.rect(20, 40, 86, 74, 9), p.rect(28, 66, 78, 96)), thumb_ - 4.5))


@sign
def flat_hand(p):
    """An open hand from the right."""
    return join(p.poly((4, 78), (20, 70), (40, 70), (52, 76), (66, 74), (92, 58), (97, 65), (70, 88), (50, 94), (4, 94),
                       r=1.5))


@sign
def owed(p):
    """A favour in the open hand."""
    return [("a", flat_hand(p)), ("c", heart(p.at(52, 34, 0.62)) * 0.62)]


@sign
def owned(p):
    """Money in the open hand: private."""
    return [("a", join(flat_hand(p), dollar(p.at(50, 32, 0.62)) * 0.62))]


@sign
def handshake(p):
    return glyph("shaking-hands", p)


@sign
def bribe(p):
    """Money above clasped hands: corruption."""
    return [("a", glyph("shaking-hands", p.at(50, 64, 1.0))), ("c", dollar(p.at(50, 18, 0.40)) * 0.40)]


@sign
def prayer(p):
    """Two hands, palm to palm."""
    q = Pen(50 - np.abs(p.x - 50), p.y)         # the left one, mirrored
    hand = q.poly((47.5, 3), (47.5, 72), (38, 72), (27, 60), (30, 40), (41, 8), r=0.5)
    thumb_ = q.line((47.5, 46), (38, 60), w=5)
    arm = less(q.poly((26, 62), (38, 75), (21, 97), (2, 84), r=1), hand - 4)
    return join(less(hand, thumb_), arm)


@sign
def mask(p):
    face = meet(p.egg(50, 42, 39, 52), 13 - p.y + 0.004 * np.square(p.x - 50))
    eyes = join(p.bow(33, 44, 9, 7.5, -80, 80), p.bow(67, 44, 9, 7.5, -80, 80))
    return less(face, eyes, meet(p.disc(50, 56, 21), 62 - p.y))


@sign
def masks(p):
    """Two of them: more than one culture."""
    rear = p.at(68, 38, 0.66, 12)
    face = meet(rear.egg(50, 42, 39, 52), 13 - rear.y)
    sad = less(face, join(rear.bow(33, 38, 8, 8, 100, 260), rear.bow(67, 38, 8, 8, 100, 260)),
               rear.bow(50, 82, 16, 9, -70, 70)) * 0.66
    return over(mask(p.at(33, 57, 0.76, -8)) * 0.76, sad, 5)


def flames(p, inner):
    outer = p.poly((52, 2), (70, 26), (76, 40), (84, 34), (90, 60), (80, 84), (62, 96), (38, 96), (18, 82), (12, 58),
                   (22, 36), (30, 48), (40, 26), r=2)
    return outer, p.poly((52, 47), (66, 67), (62, 83), (50, 88), (38, 81), (38, 67), r=inner)


@sign
def fire(p):
    return less(*flames(p, 1))


@sign
def flame(p):
    """Fire with a burning core: turmoil."""
    outer, core = flames(p, 0)
    return [("a", less(outer, core - 5)), ("c", core)]


@sign
def dove(p):
    """The twig is the lamp."""
    d, twig = glyph("peace-dove", p), (p.x > 74) & (p.y < 40) | (p.y < 27) & (p.x > 66)
    return [("a", np.where(twig, 9.0, d)), ("c", np.where(twig, d, 9.0))]


@sign
def meal(p):
    fork_ = join(p.rect(9, 40, 18, 96, 3), *[p.rect(x, 6, x + 6, 34, 2) for x in (2, 10.5, 19)], p.rect(2, 28, 25, 42, 5))
    knife = join(p.poly((82, 6), (90, 6), (96, 20), (96, 56), (82, 56), r=1), p.rect(82, 50, 91, 96, 3))
    return join(p.disc(53, 50, 14), p.ring(53, 50, 22, 6), fork_, knife)


@sign
def empty_bowl(p):
    """Broken and empty: hunger."""
    bowl = meet(p.disc(50, 34, 46), 36 - p.y)
    return join(less(bowl, p.poly((40, 20), (47, 50), (37, 60), (52, 74), (50, 56), (60, 48), (54, 20))),
                p.rect(32, 84, 68, 95, 2))


@sign
def placard(p):
    """They say no."""
    board = less(p.rect(10, 4, 90, 62, 4), p.line((36, 19), (64, 47), w=9), p.line((64, 19), (36, 47), w=9))
    return join(board, p.rect(45, 66, 55, 98, 1))


@sign
def skull(p):
    top = join(p.egg(50, 40, 40, 36), p.rect(28, 60, 72, 92, 6))
    eyes = join(p.disc(33, 45, 11), p.disc(67, 45, 11), p.poly((50, 56), (44, 68), (56, 68)))
    return less(top, eyes, *[p.rect(x - 2.3, 78, x + 2.3, 100) for x in (39, 50, 61)])


# --- state -------------------------------------------------------------------------------------------
@sign
def capitol(p):
    dome = meet(p.disc(50, 47, 22), p.y - 44)
    return join(p.rect(4, 84, 96, 94), p.rect(9, 48, 91, 57), dome, p.rect(44, 15, 56, 28), p.rect(47.5, 3, 52.5, 16),
                *[p.rect(c - 4.5, 61, c + 4.5, 80) for c in (18, 34, 50, 66, 82)])


@sign
def stamp(p):
    """Authority: a rubber stamp, its print is the lamp."""
    tool = join(p.disc(50, 19, 16), p.poly((43, 28), (57, 28), (63, 52), (37, 52)), p.rect(14, 50, 86, 72, 5))
    return [("a", tool), ("c", p.rect(14, 80, 86, 93, 2))]


@sign
def typewriter(p):
    paper = less(p.rect(28, 2, 72, 33), p.rect(36, 10, 64, 15), p.rect(36, 21, 56, 26))
    keys = [p.disc(x, y, 4.2) for y, xs in ((67, (28, 42.7, 57.3, 72)), (81, (21, 35.5, 50, 64.5, 79))) for x in xs]
    return join(paper, p.rect(4, 36, 96, 50, 5), less(p.poly((18, 55), (82, 55), (96, 94), (4, 94), r=0), *keys))


@sign
def rosette(p):
    """Seal with ribbons: legitimacy."""
    a = np.arctan2(p.y - 36, p.x - 50)
    seal = np.hypot(p.x - 50, p.y - 36) - 32 - 2.2 * np.cos(12 * a)
    tails = join(p.poly((30, 60), (48, 66), (38, 97), (30, 86), (16, 88)),
                 p.poly((70, 60), (52, 66), (62, 97), (70, 86), (84, 88)))
    return less(join(seal, less(tails, seal - 5)), tick(p.at(50, 37, 0.36)) * 0.36)


@sign
def ballot(p):
    paper = less(p.poly((32, 2), (74, 8), (68, 60), (26, 60)), p.line((40, 22), (48, 32), (62, 18), w=7))
    case = less(p.rect(6, 50, 94, 96, 3), p.rect(18, 57, 82, 63))
    return join(meet(paper, p.y - 60), less(case, paper - 4.5))


@sign
def gavel(p):
    q = p.at(45, 36, 1.0, -40)
    tool = join(q.rect(28, 26, 72, 62, 2), q.rect(20, 22, 26, 66, 2), q.rect(74, 22, 80, 66, 2), q.rect(45, 66, 55, 122, 3))
    return join(less(tool, p.rect(-9, 78, 54, 200)), p.rect(6, 82, 50, 95, 3))


@sign
def scales(p):
    pans = [join(meet(p.disc(x, 58, 20), 58 - p.y), p.line((x, 24), (x - 17, 58), w=4.5),
                 p.line((x, 24), (x + 17, 58), w=4.5)) for x in (22, 78)]
    return join(p.rect(45, 6, 55, 88), p.rect(16, 18, 84, 27, 3), p.rect(26, 85, 74, 95, 3), *pans)


@sign
def treaty(p):
    """Two signatures under a text."""
    sheet = less(p.rect(16, 4, 84, 96, 3), p.rect(27, 16, 73, 22), p.rect(27, 30, 73, 36), p.rect(27, 44, 60, 50))
    return less(sheet, p.line((26, 74), (32, 64), (36, 78), (44, 68), (50, 76), w=5), p.line((56, 74), (74, 74), w=5),
                p.rect(26, 84, 50, 88), p.rect(56, 84, 74, 88))


@sign
def paper(p):
    return less(p.poly((16, 4), (62, 4), (84, 26), (84, 96), (16, 96)), p.poly((60, 2), (60, 28), (88, 28)) - 1,
                *[p.rect(28, y, 72, y + 7) for y in (40, 55, 70)])


@sign
def mandate(p):
    """A paper under the stamp."""
    seal = join(p.disc(66, 40, 12), p.poly((61, 48), (71, 48), (76, 68), (56, 68)), p.rect(42, 68, 92, 84, 4))
    sheet = less(p.rect(6, 6, 66, 92, 3), *[p.rect(16, y, 56, y + 7) for y in (18, 33, 48)])
    return [("a", over(seal, sheet, 5)), ("c", p.rect(42, 89, 92, 98, 2))]


@sign
def dossier(p):
    folder = p.poly((6, 16), (40, 16), (48, 28), (94, 28), (94, 88), (6, 88), r=1)
    return less(folder, *[p.rect(20, y, x, y + 6.5) for y, x in ((43, 80), (57, 80), (71, 56))])


@sign
def book(p):
    return join(p.poly((6, 18), (46, 27), (46, 88), (6, 78)), p.poly((94, 18), (54, 27), (54, 88), (94, 78)))


@sign
def crown(p):
    return join(p.poly((10, 28), (31, 50), (50, 14), (69, 50), (90, 28), (82, 70), (18, 70), r=1),
                p.rect(18, 77, 82, 90, 2), *[p.disc(x, y, 6) for x, y in ((9, 24), (50, 11), (91, 24))])


@sign
def shield(p):
    return p.poly((10, 8), (90, 8), (90, 48), (76, 74), (50, 95), (24, 74), (10, 48))


@sign
def star(p):
    return p.poly(*[(50 + r * np.sin(a), 53 - r * np.cos(a)) for i in range(10) for r,
                    a in ((49 if i % 2 == 0 else 20.5, i * np.pi / 5),)])


@sign
def star_ring(p):
    return join(p.ring(50, 50, 43, 8), star(p.at(50, 49, 0.64)) * 0.64)


@sign
def laurels(p):
    leaves = [p.egg(50 + s * 40 * np.sin(a), 48 - 40 * np.cos(a), 6, 12.5, s * (np.degrees(a) - 28)) for s in (-1, 1)
              for a in np.radians((38, 68, 98, 128, 156))]
    return join(*leaves)


@sign
def prestige(p):
    return join(laurels(p), star(p.at(50, 47, 0.52)) * 0.52)


@sign
def flag(p):
    return [("a", p.rect(8, 4, 19, 97, 3)), ("c", p.wave(24, 94, 14, 60, 6))]


@sign
def white_flag(p):
    """Torn and hanging: they give up."""
    return join(p.line((22, 96), (40, 6), w=9), p.poly((45, 9), (88, 22), (80, 38), (86, 50), (74, 56), (76, 70), (62, 62),
                                                       (52, 68), (37, 52)))


@sign
def flag_on_land(p):
    ground = less(meet(p.egg(50, 98, 46, 28), p.y - 95), p.rect(34, 0, 50, 84))
    return [("a", join(ground, p.rect(37, 4, 47, 88, 2))), ("c", p.wave(51, 94, 10, 46, 4))]


@sign
def flags(p):
    """Two countries face each other."""
    a = join(p.line((66, 97), (30, 5), w=7.5), p.poly((27, 8), (3, 16), (14, 57), (24, 50), (43, 50)))
    b = join(p.line((34, 97), (70, 5), w=7.5), p.poly((73, 8), (97, 16), (86, 57), (76, 50), (57, 50)))
    return over(a, b, 4.5)


@sign
def eagle(p):
    return glyph("eagle-emblem", p)


@sign
def bloc(p):
    """A leader and the countries around it."""
    around = [p.disc(50 + 40 * np.sin(a), 50 - 40 * np.cos(a), 9) for a in np.arange(8) * np.pi / 4 + np.pi / 8]
    return [("a", join(*around)), ("c", star(p.at(50, 51, 0.52)) * 0.52)]


@sign
def chain(p):
    q = p.at(50, 50, 1.0, -40)
    link = [less(q.rect(x, 33, x + 54, 67, 17), q.rect(x + 12, 45, x + 42, 55, 5)) for x in (0, 46)]
    return over(*link, 3.6)


@sign
def peace(p):
    """The sign of the marches against the bomb, 1958."""
    return join(p.ring(50, 50, 42, 11), p.line((50, 10), (50, 90), w=10),
                *[p.line((50, 50), (50 + s * 29, 80), w=10) for s in (-1, 1)])


# --- money and trade ---------------------------------------------------------------------------------
@sign
def dollar(p):
    s = join(p.bow(50, 34, 21, 13, -180, 72, 16.5), p.bow(50, 67, 21, 13, 0, 252, 16.5))
    return join(s, p.rect(45, 2, 55, 18), p.rect(45, 83, 55, 99))


@sign
def coin_big(p):
    return less(p.disc(50, 50, 46), dollar(p.at(50, 50, 0.66)) * 0.66)


def stack(p, x, n, w=30, h=9.0, gap=3.6):
    """n coins on each other, seen from above: the front edge of each is a bow, the last shows its face."""
    r, b = w / 2, w * 0.17
    front = b * np.sqrt(np.maximum(1 - np.square((p.x - x - r) / r), 0))
    sides = np.maximum(x - p.x, p.x - x - w)
    foot = 97 - b
    edge = [meet(sides, p.y - front - (foot - i * (h + gap)), (foot - i * (h + gap) - h) + front - p.y) for i in range(n)]
    return join(*edge, p.egg(x + r, foot - n * (h + gap) + gap - b * 0.12, r, b + 1))


@sign
def coins(p):
    return join(stack(p, 1, 1, 31), stack(p, 34.5, 3, 31), stack(p, 68, 5, 31))


def wealth(n, p):
    """1 to 13 coins: one stack, then a second one."""
    return stack(p, 29, n, 42) if n < 7 else join(stack(p, 5, n - 6, 42), stack(p, 53, 6 if n < 13 else 7, 42))


SIGNS.update({f"coins{n}": functools.partial(wealth, n) for n in range(1, 14)})


@sign
def banknotes(p):
    rear = p.rect(16, 14, 98, 58, 3)
    note = less(p.rect(2, 32, 84, 82, 3), p.disc(43, 57, 14), p.rect(10, 40, 18, 48), p.rect(68, 66, 76, 74))
    return join(over(note, rear, 5), p.disc(43, 57, 8))


@sign
def crate(p):
    return join(p.poly((50, 4), (91, 25), (50, 46), (9, 25)), p.poly((6, 32), (46, 53), (46, 97), (6, 76)),
                p.poly((94, 32), (54, 53), (54, 97), (94, 76)))


@sign
def basket(p):
    grip = p.bow(50, 44, 30, 9, -90, 90, 38)
    body = less(p.poly((14, 52), (86, 52), (77, 94), (23, 94), r=2),
                *[p.rect(x - 2.5, 60, x + 2.5, 86) for x in (35, 50, 65)])
    return join(grip, p.rect(4, 40, 96, 51, 3), body)


@sign
def tag(p):
    """Price tag."""
    return less(p.poly((50, 4), (80, 26), (80, 94), (20, 94), (20, 26), r=3), p.disc(50, 25, 7),
                dollar(p.at(50, 62, 0.46)) * 0.46)


@sign
def shop(p):
    roof = less(p.poly((16, 10), (84, 10), (97, 40), (3, 40)), p.line((37, 8), (31, 42), w=5),
                p.line((63, 8), (69, 42), w=5), p.line((50, 8), (50, 42), w=5))
    walls = less(p.rect(10, 47, 90, 94), p.rect(20, 56, 54, 78), p.rect(63, 56, 80, 100))
    return join(roof, walls)


@sign
def briefcase(p):
    case = less(p.rect(3, 28, 97, 90, 7), p.rect(0, 54, 41, 59.5), p.rect(59, 54, 100, 59.5))
    return join(less(case, p.rect(41, 50, 59, 67, 2)), p.rect(45, 53, 55, 64),
                less(p.rect(30, 9, 70, 40, 7), p.rect(39, 18, 61, 50, 3)))


@sign
def suitcase(p):
    """Someone leaves for good."""
    case = less(p.rect(4, 30, 96, 92, 8), p.rect(20, 20, 26, 100), p.rect(74, 20, 80, 100))
    return join(case, less(p.rect(32, 10, 68, 42, 7), p.rect(41, 19, 59, 50, 3)))


@sign
def puzzle(p):
    """One piece that fits the next."""
    piece = join(p.rect(4, 26, 74, 96, 2), p.disc(39, 17, 12.5), p.rect(33, 20, 45, 30), p.disc(83, 61, 12.5),
                 p.rect(70, 55, 80, 67))
    return less(piece, p.disc(11, 61, 11), p.rect(0, 56, 8, 66), p.disc(39, 90, 11), p.rect(34, 92, 44, 100))


# --- industry and building ------------------------------------------------------------------------------
@sign
def factory(p):
    hall = p.poly((4, 94), (4, 46), (29, 62), (29, 46), (54, 62), (54, 48), (62, 53), (65, 6), (82, 6), (85, 53), (96, 53),
                  (96, 94))
    return less(hall, *[p.rect(x, 72, x + 13, 83) for x in (14, 35, 56, 77)])


@sign
def smoke(p):
    """A works that fouls the air: the cloud is the lamp."""
    hall = less(p.poly((4, 96), (4, 58), (26, 70), (26, 58), (48, 70), (52, 34), (66, 34), (70, 66), (96, 66), (96, 96)),
                *[p.rect(x, 78, x + 13, 87) for x in (15, 43, 71)])
    cloud = join(p.disc(62, 18, 11), p.disc(76, 13, 13), p.disc(90, 20, 10), p.rect(60, 16, 92, 29, 6))
    return [("a", hall), ("c", cloud)]


@sign
def gear(p):
    teeth = [p.line((50 + 26 * np.cos(a), 50 + 26 * np.sin(a)), (50 + 48 * np.cos(a), 50 + 48 * np.sin(a)), w=16)
             for a in np.arange(8) * np.pi / 4]
    return less(meet(join(p.disc(50, 50, 36), *teeth), p.disc(50, 50, 48)), p.disc(50, 50, 16))


@sign
def gear_ring(p, r=32):
    teeth = [p.line((50 + 34 * np.cos(a), 50 + 34 * np.sin(a)), (50 + 50 * np.cos(a), 50 + 50 * np.sin(a)), w=13)
             for a in np.arange(10) * np.pi / 5]
    return less(meet(join(p.disc(50, 50, 41), *teeth), p.disc(50, 50, 49)), p.disc(50, 50, r))


@sign
def gdp(p):
    return join(gear_ring(p), dollar(p.at(50, 50, 0.52)) * 0.52)


@sign
def made(p):
    """Goods inside a gear: production."""
    return join(gear_ring(p, 33), crate(p.at(50, 50, 0.46)) * 0.46)


@sign
def crane(p):
    mast = less(p.rect(28, 14, 44, 96), *[p.poly((32, y), (40, y + 6), (32, y + 12)) for y in (34, 50, 66, 82)])
    jib = join(p.rect(4, 16, 96, 27, 1), p.poly((36, 2), (92, 17), (40, 17)), p.poly((36, 2), (6, 17), (34, 17)))
    return join(mast, jib, p.rect(80, 26, 85, 56), p.rect(70, 56, 95, 78, 2), p.rect(16, 88, 56, 97, 2))


@sign
def house(p):
    return join(p.poly((50, 4), (97, 46), (87, 56), (50, 23), (13, 56), (3, 46)),
                less(p.poly((50, 31), (83, 61), (83, 94), (17, 94), (17, 61)), p.rect(41, 66, 59, 100)))


@sign
def key(p):
    return join(less(p.disc(26, 50, 23), p.disc(20, 50, 8)), p.rect(44, 43, 96, 57), p.rect(68, 50, 78, 74),
                p.rect(86, 50, 96, 74))


@sign
def wrench(p):
    q = p.at(50, 50, 1.0, 45)
    jaw = less(q.disc(50, 14, 21), q.rect(42.5, -20, 57.5, 17))
    foot = less(q.disc(50, 88, 17), q.disc(50, 89, 7))
    return join(jaw, foot, q.rect(42, 28, 58, 78))


@sign
def repair(p):
    return join(p.ring(50, 50, 44, 8), wrench(p.at(50, 50, 0.60)) * 0.60)


@sign
def derrick(p):
    """Raw materials: an oil derrick."""
    legs = [p.line((42, 14), (22, 96), w=7), p.line((58, 14), (78, 96), w=7)]
    braces = [p.line((39, 34), (66, 54), w=5), p.line((61, 34), (34, 54), w=5), p.line((33, 56), (72, 78), w=5),
              p.line((67, 56), (28, 78), w=5)]
    return join(p.rect(36, 4, 64, 15), *legs, *braces, p.rect(12, 88, 88, 97))


@sign
def hourglass(p):
    glass = p.poly((22, 18), (78, 18), (54, 50), (78, 82), (22, 82), (46, 50))
    return join(p.rect(12, 3, 88, 13, 2), p.rect(12, 87, 88, 97, 2),
                less(glass, p.poly((35, 24), (65, 24), (58, 34), (42, 34))))


@sign
def clock(p):
    return join(p.ring(50, 50, 42, 10), p.line((50, 24), (50, 52), (68, 62), w=9))


@sign
def rails(p):
    track = join(p.poly((38, 4), (45, 4), (29, 97), (12, 97)), p.poly((62, 4), (55, 4), (71, 97), (88, 97)))
    sleepers = join(*[p.rect(50 - w, y, 50 + w, y + h) for y, w,
                      h in ((13, 21, 6), (31, 28, 8), (53, 37, 10), (79, 47, 12))])
    return over(track, sleepers, 3.4)


# --- nature ------------------------------------------------------------------------------------------------
@sign
def wheat(p):
    grains = [p.egg(50 + s * 15, y, 8, 15, s * 32) for s in (-1, 1) for y in (30, 48, 66)]
    return join(p.egg(50, 13, 8.5, 13), *grains, p.rect(46.5, 30, 53.5, 98, 2))


@sign
def snowflake(p):
    arms = []
    for a in np.radians((0, 60, 120, 180, 240, 300)):
        s, c = np.sin(a), -np.cos(a)
        at = lambda r, o: (50 + r * s - o * c, 50 + r * c + o * s)
        arms += [p.line((50, 50), at(46, 0), w=8), p.line(at(24, 0), at(40, 15), w=7), p.line(at(24, 0), at(40, -15), w=7)]
    return join(*arms)


@sign
def sun(p):
    rays = [p.line((50 + 34 * np.sin(a), 50 - 34 * np.cos(a)), (50 + 46 * np.sin(a), 50 - 46 * np.cos(a)), w=10)
            for a in np.arange(8) * np.pi / 4]
    return join(p.disc(50, 50, 24), *rays)


@sign
def morning(p):
    """The day runs from left to right: the sun comes up on the left."""
    rays = [p.line((8 + 56 * np.sin(a), 92 - 56 * np.cos(a)), (8 + 82 * np.sin(a), 92 - 82 * np.cos(a)), w=13)
            for a in np.radians((8, 45, 82))]
    return join(meet(p.disc(8, 92, 40), 4 - p.x, p.y - 96), *rays)


@sign
def evening(p):
    return morning(Pen(100 - p.x, p.y))


@sign
def moon(p):
    return less(p.disc(48, 50, 42), p.disc(68, 38, 36))


# --- land and world --------------------------------------------------------------------------------------
@sign
def globe(p):
    inside = p.disc(50, 50, 46)
    cuts = join(np.abs(p.y - 50) - 2.6, np.abs(p.disc(50, -14, 46)) - 2.6, np.abs(p.disc(50, 114, 46)) - 2.6,
                np.abs(p.x - 50) - 2.6, np.abs(p.egg(50, 50, 23, 46)) - 2.6)
    return less(inside, cuts)


@sign
def sphere(p):
    """An interest: a flag planted on the globe."""
    ball = less(meet(p.disc(50, 112, 58), p.y - 96), p.rect(26, 0, 44, 70), np.abs(p.disc(50, 112, 38)) - 2.5,
                np.abs(p.x - 50) - 2.5)
    return [("a", join(ball, p.rect(30, 4, 40, 72, 2))), ("c", p.wave(44, 92, 9, 42, 4))]


LAND = (12, 30), (34, 12), (58, 20), (76, 10), (94, 34), (84, 52), (90, 74), (62, 88), (44, 78), (22, 88), (6, 62)


@sign
def state(p):
    """A place on the map."""
    land = Pen(p.x, (p.y - 72) / 0.5 + 50).poly(*LAND, r=2) * 0.5
    pin = less(join(p.disc(50, 27, 25), p.poly((27.5, 38), (72.5, 38), (50, 78))), p.disc(50, 27, 9.5))
    return over(pin, land, 5)


@sign
def states(p):
    return less(p.poly(*LAND, r=2), p.line((44, 0), (40, 40), (56, 58), (52, 100), w=6), p.line((40, 40), (0, 48), w=6),
                p.line((56, 58), (100, 46), w=6))


@sign
def land(p):
    return p.poly(*LAND, r=2)


@sign
def land_open(p):
    """Land that isn't a full part of the country."""
    return np.abs(p.poly(*LAND, r=2) + 4.5) - 4.5


@sign
def split_state(p):
    left, right = Pen(p.x + 5, p.y + 3), Pen(p.x - 5, p.y - 3)
    crack = lambda q: q.poly((-20, -20), (50, -20), (40, 28), (58, 44), (42, 62), (54, 120), (-20, 120))
    land = lambda q: q.poly(*LAND, r=2)
    return join(meet(land(left), crack(left)), less(land(right), crack(right)))


@sign
def map_sheets(p):
    return join(p.poly((50, 4), (97, 30), (50, 56), (3, 30)), p.line((4, 51), (50, 76), (96, 51), w=10),
                p.line((4, 71), (50, 96), (96, 71), w=10))


@sign
def folded_map(p):
    parts = [p.poly((3, 20), (31, 8), (31, 80), (3, 92)), p.poly((36, 8), (64, 20), (64, 92), (36, 80)),
             p.poly((69, 20), (97, 8), (97, 80), (69, 92))]
    route = join(p.line((14, 70), (22, 52), w=5), p.line((44, 44), (54, 54), w=5), p.line((76, 40), (86, 28), w=5))
    return less(join(*parts), route)


# --- things that talk --------------------------------------------------------------------------------------
@sign
def telephone(p):
    handset = join(p.bow(50, 82, 62, 15, -41, 41), p.rect(2, 30, 27, 48, 6), p.rect(73, 30, 98, 48, 6))
    body = p.poly((37, 44), (63, 44), (88, 74), (90, 92), (10, 92), (12, 74), r=2)
    return join(handset, less(body, p.disc(50, 70, 14.5)), p.disc(50, 70, 7))


@sign
def television(p):
    case = less(p.rect(3, 30, 97, 86, 8), p.rect(12, 39, 68, 77, 8), p.disc(83, 49, 6), p.disc(83, 66, 6))
    return join(case, p.line((50, 32), (28, 6), w=6), p.line((50, 32), (72, 6), w=6), p.rect(14, 84, 26, 95),
                p.rect(74, 84, 86, 95))


@sign
def megaphone(p):
    horn = p.poly((40, 34), (84, 8), (84, 84), (40, 62), r=2)
    return join(p.rect(6, 34, 34, 62, 5), horn, p.poly((14, 68), (30, 68), (36, 94), (20, 94), r=1),
                p.rect(89, 34, 97, 60, 3))


@sign
def bubbles(p):
    front = less(join(p.rect(4, 6, 70, 52, 7), p.poly((16, 48), (38, 48), (16, 70))),
                 *[p.disc(x, 29, 4.6) for x in (20, 37, 54)])
    rear = join(p.rect(34, 34, 96, 78, 7), p.poly((86, 74), (64, 74), (86, 96)))
    return [("c", less(rear, p.rect(-2, 0, 76, 58, 9), p.poly((10, 48), (46, 48), (10, 80)))), ("a", front)]


@sign
def envelope(p):
    return less(p.rect(4, 18, 96, 82, 3), p.line((2, 20), (50, 56), (98, 20), w=7))


@sign
def note(p):
    return join(p.egg(24, 80, 17, 12, -20), p.egg(76, 72, 17, 12, -20), p.rect(32, 20, 41, 80), p.rect(84, 10, 93, 72),
                p.poly((32, 14), (93, 4), (93, 24), (32, 34)))


@sign
def pencil(p):
    q = p.at(50, 50, 1.0, 45)
    return join(q.rect(38, -8, 62, 4, 3), q.rect(38, 10, 62, 72), q.poly((38, 78), (62, 78), (50, 106)))


@sign
def die(p):
    return less(p.rect(8, 8, 92, 92, 14), *[p.disc(x, y, 8.5) for x,
                                            y in ((29, 29), (71, 29), (50, 50), (29, 71), (71, 71))])


@sign
def camera_reset(p):
    body = join(p.rect(3, 26, 97, 92, 8), p.poly((32, 12), (68, 12), (74, 30), (26, 30)))
    return join(less(body, p.disc(50, 58, 29)), cycle(p.at(50, 58, 0.50)) * 0.50)


@sign
def siren(p, rays=1.0):
    """Mobilisation: the lamp of the siren burns."""
    dome = join(meet(p.disc(50, 56, 25), p.y - 60), p.rect(25, 56, 75, 74))
    light = [p.line((50 + 34 * np.sin(a), 56 - 34 * np.cos(a)),
                    (50 + (34 + 18 * rays) * np.sin(a), 56 - (34 + 18 * rays) * np.cos(a)), w=8)
             for a in np.radians((-72, -36, 0, 36, 72))] if rays else []
    return [("c", join(dome, *light)), ("a", p.rect(12, 79, 88, 95, 3))]


SIGNS.update({f"siren{i}": functools.partial(siren, rays=i / 4) for i in range(6)})


@sign
def padlock(p):
    bow = join(p.bow(50, 34, 20, 11, -90, 90), p.line((30, 34), (30, 50), w=11), p.line((70, 34), (70, 50), w=11))
    return join(bow, less(p.rect(14, 45, 86, 95, 5), p.disc(50, 64, 7.5), p.rect(46, 66, 54, 82)))


@sign
def padlock_open(p):
    bow = join(p.bow(50, 27, 20, 11, -90, 90), p.line((30, 27), (30, 50), w=11), p.line((70, 27), (70, 33), w=11))
    return join(bow, less(p.rect(14, 45, 86, 95, 5), p.disc(50, 64, 7.5), p.rect(46, 66, 54, 82)))


@sign
def way_out(p):
    """Out of the door."""
    return join(p.line((58, 10), (12, 10), (12, 90), (58, 90), w=11), p.rect(34, 42, 68, 58),
                p.poly((97, 50), (62, 24), (62, 76)))


@sign
def atom(p):
    return join(p.disc(50, 50, 9.5), *[np.abs(p.egg(50, 50, 46, 17, a)) - 3.3 for a in (30, 90, 150)])


@sign
def mouse(p):
    """Right button of the mouse."""
    whole = p.rect(16, 4, 84, 96, 32)
    right = meet(whole, p.y - 44, 54 - p.x)
    left = meet(whole, p.y - 44, p.x - 46)
    return [("a", join(left, meet(whole, 52 - p.y))), ("c", right)]


@sign
def eye(p):
    lid = meet(p.disc(50, 92, 62), p.disc(50, 8, 62))
    return join(less(lid, p.disc(50, 50, 21)), p.disc(50, 50, 12))


# --- armed forces ----------------------------------------------------------------------------------------
@sign
def tank(p):
    track = less(p.rect(2, 62, 90, 92, 15), *[p.disc(c, 77, 7) for c in (18, 37, 56, 75)])
    return join(track, p.poly((10, 57), (20, 45), (76, 45), (86, 57)), p.poly((26, 41), (33, 20), (60, 20), (67, 41)),
                p.line((58, 30), (98, 24), w=8))


@sign
def unit(p):
    """Infantry on a staff map."""
    frame = np.abs(p.rect(4, 22, 96, 78)) - 4.5
    return join(frame, meet(p.rect(4, 22, 96, 78), join(p.line((4, 22), (96, 78), w=8), p.line((96, 22), (4, 78), w=8))))


@sign
def rifle(p):
    """Lies level, muzzle to the right."""
    return join(p.rect(34, 44, 99, 49.5), p.rect(34, 44, 72, 55, 2),
                p.poly((40, 44), (40, 56), (26, 56), (4, 72), (1, 54), (26, 44), r=1),
                p.poly((44, 55), (54, 55), (50, 70), (42, 70)))


@sign
def rifles(p):
    a, b = p.at(50, 50, 1.2, -45), Pen(100 - p.x, p.y).at(50, 50, 1.2, -45)
    return over(rifle(a) * 1.2, rifle(b) * 1.2, 5)


@sign
def freighter(p):
    boxes = [p.rect(x, y, x + 15, y + 14) for x, y in ((8, 42), (26, 42), (44, 42), (8, 25), (26, 25))]
    return join(p.poly((2, 60), (98, 60), (84, 90), (18, 90)), p.rect(68, 22, 84, 56), p.rect(74, 8, 79, 24), *boxes)


def loaded(p, n):
    """The same ship with little, some and full cargo."""
    boxes = [p.rect(x, y, x + 15, y + 14) for x, y in ((44, 42), (26, 42), (8, 42), (26, 25), (8, 25), (8, 8), (26, 8))][:n]
    return join(p.poly((2, 60), (98, 60), (84, 90), (18, 90)), p.rect(68, 22, 84, 56), p.rect(74, 8, 79, 24), *boxes)


SIGNS.update(ship_low=lambda p: loaded(p, 1), ship_med=lambda p: loaded(p, 3), ship_high=lambda p: loaded(p, 7))


@sign
def warship(p):
    """Seen from the side, guns fore and aft."""
    hull = p.poly((2, 64), (30, 64), (32, 60), (98, 58), (87, 88), (12, 88), r=1)
    bridge = join(p.rect(36, 42, 64, 56), p.rect(48, 27, 61, 44), p.poly((37, 26), (44, 26), (46, 44), (37, 44)))
    radar = join(p.rect(52.5, 10, 57, 30), p.rect(43, 5, 66.5, 11.5))
    guns = join(p.rect(69, 45, 82, 54, 2), p.line((76, 48), (96, 38), w=5.5), p.rect(16, 50, 30, 59.5, 2),
                p.line((22, 53), (4, 43), w=5.5))
    return join(hull, bridge, radar, guns)


@sign
def closed_sea(p):
    """No ship gets through: blockade."""
    bar = join(p.ring(50, 50, 43, 9), p.line((20, 20), (80, 80), w=9))
    return [("a", less(freighter(p.at(50, 49, 0.62)) * 0.62, bar - 3.5)), ("c", bar)]


@sign
def anchor(p):
    arms = join(p.bow(50, 52, 37, 11, 100, 260), p.poly((3, 66), (24, 50), (26, 74)), p.poly((97, 66), (76, 50), (74, 74)))
    return join(p.ring(50, 14, 9, 7), p.rect(44.5, 22, 55.5, 94), p.rect(26, 30, 74, 40, 3), arms)


@sign
def peaked_cap(p):
    """Officer's cap."""
    crown_ = p.poly((4, 40), (24, 14), (50, 8), (76, 14), (96, 40), (78, 54), (22, 54), r=3)
    band = p.poly((22, 60), (78, 60), (78, 74), (22, 74), r=1)
    visor = meet(p.egg(50, 74, 36, 20), 80 - p.y)
    return join(less(crown_, star(p.at(50, 33, 0.26)) * 0.26), band, visor)


@sign
def burst(p):
    pts = [(50 + r * np.sin(a), 50 - r * np.cos(a)) for i in range(20) for r,
           a in ((49 if i % 2 == 0 else 25, i * np.pi / 10),)]
    return p.poly(*pts)


@sign
def bolt(p):
    return p.poly((60, 2), (18, 56), (46, 56), (36, 98), (82, 40), (54, 40), (70, 2))


@sign
def infamy(p):
    rim = np.abs(p.poly((50, 14), (88, 82), (12, 82))) - 6.5
    return [("a", rim), ("c", bolt(p.at(50, 60, 0.42)) * 0.42)]


@sign
def tent(p):
    """Camp: waits behind the front."""
    cloth = less(p.poly((46, 20), (54, 20), (98, 92), (2, 92)), p.poly((50, 44), (68, 95), (32, 95)))
    return join(cloth, p.line((53, 24), (42, 6), w=6), p.line((47, 24), (58, 6), w=6))


@sign
def truck(p):
    """Supplies on the road."""
    canvas = join(p.rect(38, 14, 98, 60, 9), p.rect(38, 40, 98, 66))
    cab = less(p.poly((2, 72), (2, 52), (12, 47), (17, 28), (34, 28), (34, 72), r=1),
               p.poly((17, 47), (20.5, 35), (29, 35), (29, 47)))
    wheels = [(19, 78), (59, 78), (84, 78)]
    body = join(canvas, cab, p.rect(30, 62, 98, 72))
    return less(join(less(body, *[p.disc(x, y, 14.5) for x, y in wheels]), *[p.disc(x, y, 11) for x, y in wheels]),
                *[p.disc(x, y, 3.6) for x, y in wheels])


# --- situations: larger, in two tones --------------------------------------------------------------------
def scene(*parts):
    """Layers from back to front: ink, distance and the gap it cuts into what lies behind."""
    out = []
    for ink, d, *gap in parts:
        out = [(i, less(e, d - (gap[0] if gap else 3.6))) for i, e in out] + [(ink, d)]
    return out


@sign
def officer_cap(p):
    """The army takes over."""
    top = p.poly((4, 42), (20, 17), (50, 9), (80, 17), (96, 42), (80, 57), (20, 57), r=2)
    band = p.poly((21, 58), (79, 58), (79, 77), (21, 77))
    visor = meet(p.egg(50, 76, 37, 21), 78 - p.y - 0.004 * np.square(p.x - 50) + 1)
    return scene(("a", top), ("b", band, 2.6), ("a", visor, 3), ("a", star(p.at(50, 48, 0.42)) * 0.42, 3.4))


@sign
def beret(p):
    """Guerrilla."""
    crown = p.poly((10, 56), (12, 38), (32, 22), (62, 18), (90, 30), (98, 52), (88, 66), (70, 58), (40, 58), r=5)
    band = p.poly((11, 59), (40, 61), (70, 61), (71, 71), (40, 73), (13, 71), r=2)
    stalk = p.line((52, 20), (55, 10), w=5)
    return scene(("a", join(crown, stalk)), ("b", band, 2.6), ("c", star(p.at(30, 45, 0.34, -6)) * 0.34, 3.6))


@sign
def letter(p):
    """A sealed dispatch."""
    sheet = p.rect(3, 14, 97, 86, 3)
    flap = p.poly((3, 14), (97, 14), (50, 58))
    lines = join(p.line((4, 84), (38, 50), w=3.6), p.line((96, 84), (62, 50), w=3.6))
    seal = p.disc(50, 55, 13)
    return scene(("a", less(sheet, lines)), ("b", meet(flap, sheet), 3.6),
                 ("a", less(seal, star(p.at(50, 55, 0.15)) * 0.15), 4))


@sign
def ballot_box(p):
    paper_ = less(p.poly((30, 2), (74, 7), (69, 60), (25, 55)), tick(p.at(50, 26, 0.30)) * 0.30)
    front = p.rect(8, 56, 92, 97, 2)
    lid = p.poly((18, 40), (82, 40), (95, 54), (5, 54))
    slot = p.rect(20, 45, 80, 50)
    return scene(("b", less(lid, slot)), ("a", meet(paper_, p.y - 49), 3),
                 ("a", less(front, p.rect(42, 70, 58, 74), p.disc(50, 81, 4)), 0))


@sign
def blaze(p):
    """Violence, a crisis that spreads."""
    outer = p.poly((50, 1), (66, 20), (74, 40), (82, 30), (93, 58), (84, 82), (64, 98), (36, 98), (16, 83), (7, 60),
                   (17, 32), (28, 46), (38, 26), r=2)
    middle = p.poly((52, 34), (66, 54), (72, 50), (77, 68), (66, 90), (36, 90), (23, 70), (31, 54), (38, 62), r=1)
    core = p.poly((50, 60), (62, 76), (56, 90), (42, 90), (37, 77), r=1)
    return scene(("a", outer), ("b", middle), ("c", core, 3))


@sign
def arms(p):
    """An empire, a dynasty: the eagle on the shield."""
    plate = shield(p.at(50, 50, 1.0))
    return scene(("b", plate), ("a", glyph("eagle-emblem", p.at(50, 46, 0.72)) * 0.72, 3))


@sign
def works(p):
    wheel = gear(p.at(68, 33, 0.64)) * 0.64
    hall = less(p.poly((2, 97), (2, 56), (24, 70), (24, 56), (46, 70), (46, 56), (68, 70), (97, 70), (97, 97), r=0),
                *[p.rect(x, 80, x + 12, 88) for x in (12, 34, 56, 78)])
    return scene(("b", wheel), ("a", hall, 4.5))


@sign
def staff_map(p):
    """A map on the table and a border drawn across it."""
    panels = [p.poly((2, 32), (32, 22), (32, 86), (2, 96)), p.poly((32, 22), (68, 32), (68, 96), (32, 86)),
              p.poly((68, 32), (98, 22), (98, 86), (68, 96))]
    border = [p.line(a, b, w=4.5) for a, b in (((9, 78), (17, 70)), ((23, 64), (31, 62)), ((38, 66), (47, 72)),
                                               ((54, 74), (62, 70)), ((69, 63), (76, 54)), ((82, 47), (90, 42)))]
    pin = join(p.rect(45.5, 6, 51, 62), p.poly((51, 6), (82, 15), (51, 26)))
    return scene(("a", less(join(panels[0], panels[2]), *border)), ("b", less(panels[1] + 1.4, *border), 0),
                 ("c", pin, 3.4))


@sign
def armour(p):
    """War and soldiers."""
    track = less(p.rect(1, 63, 91, 95, 16), *[p.disc(c, 79, 9.5) for c in (18, 37, 56, 75)])
    wheels = join(*[p.disc(c, 79, 6) for c in (18, 37, 56, 75)])
    hull = p.poly((6, 58), (18, 45), (78, 45), (88, 58), r=1)
    turret = join(p.poly((25, 40), (32, 20), (60, 20), (68, 40), r=1), p.rect(36, 11, 52, 20))
    return scene(("b", track), ("a", join(wheels, hull, turret, p.line((58, 30), (99, 23), w=8)), 0))


@sign
def newspaper(p):
    rear = p.poly((14, 4), (97, 4), (97, 84), (84, 96), (14, 96))
    page = p.rect(3, 12, 82, 97, 1)
    print_ = [p.rect(11, 20, 74, 34)] + [p.rect(45, y, 74, y + 5.5)
                                         for y in (42, 52, 62)] + [p.rect(11, y, 74, y + 5.5) for y in (75, 85)]
    return scene(("b", rear), ("a", less(page, *print_, p.rect(11, 42, 38, 67.5))), ("b", p.rect(13.5, 44.5, 35.5, 65), 0))


@sign
def statesman(p):
    """Someone who counts: suit, tie and a parting in the hair."""
    suit = p.poly((8, 97), (11, 76), (34, 63), (66, 63), (89, 76), (92, 97), r=3)
    shirt = p.poly((36, 57), (64, 57), (50, 90))
    tie = p.poly((46, 60), (54, 60), (56.5, 77), (50, 88), (43.5, 77))
    face = p.egg(50, 30, 20, 25)
    hair = meet(p.egg(50, 27, 22, 25), join(p.poly((20, -5), (60, -5), (58, 14), (30, 25), (26, 40), (20, 40)),
                                            p.poly((56, -5), (80, -5), (80, 38), (74, 38), (70, 22), (58, 13))))
    return scene(("b", suit), ("a", less(shirt, tie), 3), ("a", face, 3.6), ("b", hair, 2.4))


@sign
def loudhailer(p):
    """The street speaks."""
    q = p.at(46, 40, 1.0, -14)
    horn = q.poly((40, 36), (88, 10), (88, 82), (40, 58), r=2)
    rear = q.rect(10, 34, 35, 60, 5)
    fist_ = join(p.rect(24, 60, 47, 78, 5), p.poly((26, 82), (46, 82), (49, 98), (18, 98)))
    return scene(("a", join(horn, rear)), ("b", fist_, 3.6), ("c", p.bow(66, 32, 31, 6, 38, 100), 3))


@sign
def burning_house(p):
    walls = less(p.poly((50, 44), (80, 68), (80, 98), (20, 98), (20, 68)), p.rect(41, 76, 59, 101), p.rect(27, 74, 35, 84),
                 p.rect(65, 74, 73, 84))
    roof = p.poly((50, 31), (96, 68), (88, 76), (50, 46), (12, 76), (4, 68))
    flames = p.poly((18, 52), (10, 30), (22, 36), (27, 13), (39, 26), (52, -3), (66, 20), (74, 9), (80, 28), (90, 22),
                    (84, 52), (50, 28), r=2)
    return scene(("c", flames), ("b", walls), ("a", roof, 3.4))


@sign
def red_flag(p):
    pole = join(p.rect(6, 6, 14, 98, 2), p.disc(10, 6, 6))
    cloth = less(p.wave(18, 97, 14, 66, 8), p.line((44, 12), (47, 38), (41, 62), w=3),
                 p.line((71, 22), (74, 46), (69, 70), w=3))
    return scene(("c", cloth), ("a", pole, 3))


@sign
def banner(p):
    """A country: light and shade on the cloth."""
    pole = join(p.rect(6, 6, 14, 98, 2), p.disc(10, 6, 6))
    cloth = p.wave(18, 97, 14, 66, 8)
    fold = meet(cloth, 40 - p.x, p.x - 64)
    return scene(("a", cloth), ("b", fold + 1.4, 3), ("a", pole, 3))


@sign
def wreath_east(p):
    """The two camps: a red star here, the points of a compass in the west."""
    return scene(("b", laurels(p)), ("c", star(p.at(50, 46, 0.56)) * 0.56, 4))


@sign
def wreath_west(p):
    points = [(50 + r * np.sin(a), 46 - r * np.cos(a)) for r,
              a in ((33 if i % 2 == 0 else 9.5, i * np.pi / 4) for i in range(8))]
    return scene(("b", laurels(p)), ("c", p.poly(*points), 4))


@sign
def balance(p):
    """A question of law, of give and take."""
    foot = join(p.rect(45.5, 14, 54.5, 90), p.rect(24, 88, 76, 97, 3))
    cords = join(*[p.line((x + s * 17, 60), (x, 23), w=4.5) for x in (20, 80) for s in (-1, 1)])
    pans = join(*[meet(p.disc(x, 60, 20), 61 - p.y) for x in (20, 80)])
    beam = join(p.rect(12, 15, 88, 24, 3), p.disc(50, 10, 8))
    return scene(("b", join(foot, cords)), ("a", join(pans, beam), 3))


@sign
def death(p):
    bones = join(p.line((6, 62), (94, 94), w=10), p.line((94, 62), (6, 94), w=10),
                 *[p.disc(x, y, 7) for x, y in ((5, 57), (3, 68), (95, 57), (97, 68), (3, 89), (8, 98), (97, 89),
                                                (92, 98))])
    return scene(("b", bones), ("a", skull(p.at(50, 42, 0.80)) * 0.80, 4))


@sign
def cargo(p):
    """Goods on the hook of a crane."""
    ropes = join(p.line((50, 18), (14, 38), w=4), p.line((50, 18), (86, 38), w=4), p.line((50, 2), (50, 18), w=6))
    front = less(p.rect(4, 38, 96, 96, 1), *[p.rect(x, 48, x + 4.5, 86) for x in (16, 29, 42, 54, 67, 80)])
    return scene(("b", ropes), ("a", front, 0), ("b", join(p.rect(4, 38, 96, 43), p.rect(4, 91, 96, 96)), 2.4))


@sign
def manual(p):
    left, right = p.poly((8, 14), (47, 24), (47, 84), (8, 74)), p.poly((92, 14), (53, 24), (53, 84), (92, 74))
    lines = [p.line((61, 36 + i), (84, 30 + i), w=4.5) for i in (0, 12, 24)] + [p.line((39, 36 + i), (16, 30 + i), w=4.5)
                                                                                for i in (0, 12, 24)]
    cover_ = p.poly((2, 24), (50, 36), (98, 24), (98, 84), (50, 96), (2, 84))
    return scene(("b", cover_), ("a", less(join(left, right), *lines), 3.6))


# --- outlines from game-icons.net ---------------------------------------------------------------------
NUMBER = re.compile(r"[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?", re.I)
MARGIN, GRID = 0.14, 704            # room around a glyph, samples along its side


def curve(points):
    """Bezier curve of any degree without its first point."""
    n = int(clip(sum(abs(b - a) for a, b in zip(points, points[1:])) / 9, 3, 24))
    t = np.linspace(0, 1, n + 1)[1:]
    q = [np.full(n, z, complex) for z in points]
    while len(q) > 1:
        q = [a * (1 - t) + b * t for a, b in zip(q, q[1:])]
    return list(q[0])


def arc_to(z, rx, ry, turn, large, sweep, end):
    """Elliptical arc of the SVG path language."""
    if not rx or not ry or z == end:
        return [end]
    rot = np.exp(1j * np.radians(turn))
    half = (z - end) / 2 / rot
    grow = max(1.0, np.sqrt((half.real / rx) ** 2 + (half.imag / ry) ** 2))
    rx, ry = rx * grow, ry * grow
    u = complex(half.real / rx, half.imag / ry)
    c = u * 1j * np.sqrt(max(0.0, 1 / max(abs(u) ** 2, 1e-12) - 1)) * (-1 if large != sweep else 1)
    a0, a1 = np.angle(u - c), np.angle(-u - c)
    da = (a1 - a0) % (2 * np.pi) - (0 if sweep else 2 * np.pi)
    n = int(clip(abs(da) * max(rx, ry) / 8, 3, 60))
    a = a0 + da * np.arange(1, n + 1) / n
    x, y = np.cos(a) + c.real, np.sin(a) + c.imag
    return list((x * rx + 1j * y * ry) * rot + (z + end) / 2)[:-1] + [end]


def outline(path):
    """SVG path data as closed polygons of complex numbers."""
    out, cur, z, start, handle, last = [], [], 0j, 0j, 0j, ""
    for cmd, args in re.findall(r"([MLHVCSQTAZ])([^MLHVCSQTAZ]*)", path, re.I):
        up = cmd.upper()
        if up == "A":           # flags may stand without a separator
            v = []
            while args.strip(" ,\n"):
                args = args.lstrip(" ,\n")
                m = args[0] if len(v) % 7 in (3, 4) else NUMBER.match(args).group()
                v.append(float(m))
                args = args[len(m):]
        else:
            v = [float(s) for s in NUMBER.findall(args)]
        if up == "Z":
            out.append(cur)
            cur, z, last = [], start, up
            continue
        step = {"H": 1, "V": 1, "A": 7}.get(up) or {"M": 2, "L": 2, "T": 2, "S": 4, "Q": 4, "C": 6}[up]
        for i in range(0, len(v), step):
            o, a = (z if cmd.islower() else 0j), v[i:i + step]
            if up == "H":
                pts = [complex(a[0] + o.real, z.imag)]
            elif up == "V":
                pts = [complex(z.real, a[0] + o.imag)]
            elif up == "A":
                pts = arc_to(z, abs(a[0]), abs(a[1]), a[2], a[3], a[4], complex(a[5], a[6]) + o)
            else:
                q = [complex(a[j], a[j + 1]) + o for j in range(0, step, 2)]
                if up in "ST":
                    q.insert(0, 2 * z - handle if last in ("CS" if up == "S" else "QT") else z)
                pts = curve([z] + q) if up in "CSQT" else q
                handle = q[-2] if up in "CSQT" else handle
            if up == "M" and i == 0:
                if cur:
                    out.append(cur)
                cur, start = [], pts[0]
            elif not cur:
                cur = [z]
            cur += pts
            z, last = pts[-1], up
    return out + ([cur] if cur else [])


def filled(polygons, n):
    """n by n samples, True where the winding number of the outlines isn't zero."""
    a = np.concatenate([np.array(q) for q in polygons])
    b = np.concatenate([np.roll(np.array(q), -1) for q in polygons])
    way = np.where(b.imag > a.imag, 1, -1)
    r0 = clip(np.ceil(np.minimum(a.imag, b.imag) - 0.5), 0, n).astype(int)
    r1 = clip(np.ceil(np.maximum(a.imag, b.imag) - 0.5), 0, n).astype(int)
    e = np.repeat(np.arange(len(a)), r1 - r0)
    row = np.concatenate([np.arange(*r) for r in zip(r0, r1)])
    x = a.real[e] + (row + 0.5 - a.imag[e]) / (b.imag - a.imag)[e] * (b.real - a.real)[e]
    turns = np.zeros((n, n + 1), np.int32)
    np.add.at(turns, (row, clip(np.ceil(x - 0.5), 0, n).astype(int)), way[e])
    return np.cumsum(turns, 1)[:, :n] != 0


def table(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return [line.rstrip("\n").split("\t") for line in f if line.strip() and not line.startswith("#")]


GLYPHS = {name: path for name, author, path in table("glyphs.tsv")}


@functools.lru_cache(maxsize=None)
def glyph_field(name):
    """Distances of a glyph, in hundredths of its frame, with a margin around it."""
    k = GRID * (1 - 2 * MARGIN) / 512
    m = filled([[z * k + GRID * MARGIN * (1 + 1j) for z in q] for q in outline(GLYPHS[name]) if len(q) > 2], GRID)
    d = ndimage.distance_transform_edt(~m) - ndimage.distance_transform_edt(m)
    return ((d + np.where(m, 0.5, -0.5)) * (100 / k / 512)).astype(np.float32)


def glyph(name, p):
    k = GRID * (1 - 2 * MARGIN) / 100
    at = [p.y * k + GRID * MARGIN - 0.5, p.x * k + GRID * MARGIN - 0.5]
    return ndimage.map_coordinates(glyph_field(name), at, order=1, mode="nearest")


# --- from the writing to the picture -----------------------------------------------------------------
PLACES = {"c": (50, 50), "t": (50, 0), "b": (50, 100), "l": (0, 50), "r": (100, 50), "tl": (0, 0), "tr": (100, 0),
          "bl": (0, 100), "br": (100, 100)}
AWAY = {"tl": "br", "tr": "bl", "bl": "tr", "br": "tl"}
WORD = re.compile(r"(?P<name>[\w-]+)(?P<mirror>~)?(?:!(?P<ink>\w+))?(?:@(?P<place>[a-z]+|-?\d+,-?\d+))?"
                  r"(?:\*(?P<size>\d+))?(?:\^(?P<turn>-?\d+))?$")


def layers(name, p):
    d = SIGNS[name](p) if name in SIGNS else glyph(name, p)
    return d if isinstance(d, list) else [("a", d)]


@functools.lru_cache(maxsize=None)
def extent(name):
    """Middle and size of a drawing. A full square looks bigger than a long or open shape of the same
    length, so it gets a bit smaller. Series that grow (coins, cargo, light) keep one scale."""
    if re.match(r"coins\d|ship_|siren\d", name):
        return 50, 50, 100
    g = np.linspace(-20, 120, 281, dtype=np.float32)
    d = join(*[d for _, d in layers(name, Pen(*np.meshgrid(g, g)))]) < 0
    x, y = g[d.any(0)], g[d.any(1)]
    w, h = x[-1] - x[0], y[-1] - y[0]
    return (x[0] + x[-1]) / 2, (y[0] + y[-1]) / 2, max(w, h, 1.08 * np.sqrt(w * h))


def shapes(t, fill, spec):
    """Layers of a sign from back to front: colour and distance in texture pixels."""
    out = []
    full = min(t.w, t.h) * fill / 100
    words = [WORD.match(word) for word in spec.split(" + ")]
    if None in words:
        raise SystemExit(f"signs.tsv: can't read '{spec}'")
    corner = AWAY.get(words[1]["place"] or "br") if len(words) > 1 else None
    for i, m in enumerate(words):
        size = float(m["size"] or (52 if i else 88 if corner else 100)) / 100
        place = m["place"] or ("br" if i else corner or "c")
        if place in PLACES:         # inside the frame of the whole sign
            fx, fy = [50 + (v - 50) * (1 - size) for v in PLACES[place]]
        else:
            fx, fy = map(float, place.split(","))
        cx, cy, wide = extent(m["name"])
        k = full * size / wide          # texture pixels per unit of the drawing
        p = Pen(t.x, t.y).at(t.w / 2 + (fx - 50) / 100 * full, t.h / 2 + (fy - 50) / 100 * full, k, float(m["turn"] or 0),
                             bool(m["mirror"]))
        p = Pen(p.x + cx - 50, p.y + cy - 50)
        parts = [(ink, d * k) for ink, d in layers(m["name"], p)]
        own = [ink for ink, _ in parts]
        if i:
            gap = full * 0.052
            edge = join(*[d for _, d in parts]) - gap
            out = [(c, less(d, edge)) for c, d in out]
        for ink, d in parts:
            lit = m["ink"] and (ink == "c" or "c" not in own)
            out.append((INKS[m["ink"]] if lit else SECOND if ink == "b" else SIGN, d))
    return out


def shift(d, pixels):
    """The same field, moved down."""
    n = int(round(pixels))
    return np.concatenate([np.repeat(d[:1], n, 0), d[:-n]]) if n else d


def carve(t, parts):
    """Flat ivory: the upper edge a little lighter, a dark lower edge, a soft contact shadow."""
    whole = join(*[d for _, d in parts])
    size, e = min(t.w, t.h), max(1.0, min(t.w, t.h) * 0.018)
    t.over("#000000", 0.42 * np.exp(-np.square(np.maximum(shift(whole, e * t.ss), 0) / (size * 0.03))))
    t.over("#000000", 0.85 * clip(0.5 - shift(whole, e * t.ss) * t.ss))
    inside = whole < 0
    y = t.y[inside.any(1), 0] if inside.any() else np.array([0.0, t.h])
    light = 1 - smooth(0.08, 0.22, (t.y - y[0]) / max(y[-1] - y[0], 1))
    for color, d in parts:
        c = rgb(color)
        top = c + (rgb("#FFFCF2") - c) * 0.30
        t.over(c + (top - c) * light[..., None], clip(0.5 - d * t.ss))
    return t


def picture(w, h, fill, spec):
    t = Tex(w, h, ss=int(np.ceil(300 / max(w, h))))
    if spec.startswith("seat: "):       # signs that lie on the map or on a portrait bring their own ground
        spec = spec[6:]
        seat(t, w / 2, h / 2, min(w, h) * 0.465, 0.75)
    return carve(t, shapes(t, fill, spec))


# --- into the skin -----------------------------------------------------------------------------------
def register():
    for name, w, h, fill, spec in table("signs.tsv"):
        rows = [row.split(" | ") for row in spec.split(" || ")]

        def paint(w, h, name, fill=float(fill), rows=rows):
            return np.concatenate([strip([picture(w // len(row), h // len(rows), fill, f) for f in row]) for row in rows])
        tex(name + ".dds", size=(int(w), int(h)))(paint)


register()
GENERIC = "icons/generic_icons/"


@tex("buttons/button_icons/icon_button_mouse_enter.dds")
def mouse_enter(w, h, name):
    """Lies over the sign in overlay mode: the whole sign gets lighter."""
    return grey(np.full((h, w), 0.66))


@tex(GENERIC + "arrow_left.dds", GENERIC + "arrow_right.dds", size=(36, 174))
def wedge(w, h, name):
    """Stands beside the law in force and points to its neighbour."""
    t = Tex(w, h, ss=2)
    x = t.x if "right" in name else w - t.x
    return carve(t, [(SIGN, polygon(x, t.y, ((w - 7, h / 2), (10, h * 0.14), (10, h * 0.86))))])


@tex(GENERIC + "inactive_building.dds", size=(255, 256))
def inactive(w, h, name):
    """A dark film over the picture of a building that waits."""
    t = Tex(w, h, ss=2)
    t.over("#060606", 0.55 * clip(0.5 - round_box(t.x, t.y, 9, 9, w - 9, h - 9, 14)))
    return carve(t, shapes(t, 46, "hourglass"))
