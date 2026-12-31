"""The signs: one family of flat ivory drawings on keys, in the status line, on situations and alerts.

Everything is told by shape. A sign is a solid piece of ivory with lines cut out of it, lit from above
and with a dark lower edge, so that it stands on black lacquer and on lit green cloth. Colour is a
lamp: at most one small part of a sign burns, and only where the colour says something. Signs with
levels (plates, coins, hearts) may burn as a whole.

    red   anger, loss        amber  danger, attention        green  growth, consent        blue  influence, info

signs/*.tsv       which picture of the game shows which sign: path, width, height, how much of the
                  frame it fills (percent) and the sign itself. " | " splits frames in one file,
                  " || " rows of frames. signs.tsv is read here, the others by the modules signs_*.py.
signs/glyphs*.tsv outlines from game-icons.net (CC BY 3.0) with their authors, for hands and animals.
                  All other signs are drawn below, in a field of 100 by 100.

Writing of a sign:   crate + arrow!amber@r*50^90
    name      a function below or a glyph
    !colour   red amber green blue off: the lamp part of the drawing, or all of it if it has none
    @place    c t b l r tl tr bl br or x,y in percent; the first sign stands in the middle, the next bottom right
    *size     percent of the frame of the sign, 100 for the first and 52 for the next
              (a sign with another one in a corner makes room for it: 88 percent, in the opposite corner)
    ^turn     degrees clockwise; ~ mirrors
A sign on top of another cuts a gap around itself. A word before a sign says what it stands on:
"seat: " a black disc, "medal: " a badge, "card!blue: " a file card with a lamp (GROUNDS below).
PHRASES below are signs made of signs that are used as one word.
"""
import functools
import os
import re

import numpy as np
from scipy import ndimage

import build
from base import AMBER, GREEN, RED_LAMP, SIGN, SIGN_OFF, WEST, ring, seat
from paint import Tex, circle, clip, ellipse, grey, polygon, polyline, rgb, round_box, smooth, strip

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "signs")
tex = functools.partial(build.tex, both=True)      # one set of signs for both looks: databases name most of them
INKS = {"red": RED_LAMP, "amber": AMBER, "green": GREEN, "blue": WEST, "off": SIGN_OFF,
        "dim red": "#7A3228", "dim amber": "#7A5A24", "dim green": "#2C6A45"}     # the unlit rest of a lamp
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
    lit = range(step, 3) if step < 3 else range(4, step + 1) if step > 3 else (3,)     # from the middle to the needle
    return [("b", join(*[part[i] for i in range(7) if i not in lit])), ("c", join(*[part[i] for i in lit]) - 1.6),
            ("a", needle)]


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
    bar = stop(p.at(73, 73, 0.58)) * 0.58
    return [("a", less(freighter(p.at(43, 41, 0.90)) * 0.90, bar - 5)), ("c", bar)]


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


# --- second set: buildings, their owners, production ---------------------------------------------------
@sign
def four(p):
    """All of them."""
    return join(*[p.rect(9 + 44 * i, 9 + 44 * j, 47 + 44 * i, 47 + 44 * j, 4) for i in (0, 1) for j in (0, 1)])


@sign
def tree(p):
    """Sorted into groups: a heading and what belongs to it."""
    twigs = [p.rect(10, y - 3.5, 26, y + 3.5) for y in (44, 66, 88)]
    return join(p.rect(4, 6, 96, 25, 2), p.rect(10, 20, 17, 91.5), *twigs,
                *[p.rect(32, y - 7, 96, y + 7, 2) for y in (44, 66, 88)])


@sign
def lid(p):
    """It can't grow any more."""
    return p.rect(3, 42, 97, 58, 2)


@sign
def lid_open(p):
    return join(p.line((25, 66), (5, 36), w=14), p.line((75, 66), (95, 36), w=14))


@sign
def forbid(p):
    return join(p.ring(50, 50, 40, 11), p.line((22, 22), (78, 78), w=11))


@sign
def stop(p):
    """No entry."""
    return less(p.disc(50, 50, 46), p.rect(21, 40.5, 79, 59.5))


@sign
def remove(p):
    return ringed(p, p.rect(28, 43.5, 72, 56.5, 1))


@sign
def sprout(p):
    leaves = [p.at(50, 50, 1, 0, s < 0).egg(72, 27, 23, 11, -28) for s in (-1, 1)]
    return join(p.line((50, 98), (50, 38), w=8), *leaves)


@sign
def once(p):
    """Goes to the wall and no further."""
    return join(p.rect(4, 42, 48, 58), p.poly((78, 50), (42, 20), (42, 80)), p.rect(84, 12, 96, 88, 1))


@sign
def moneybag(p):
    bag = join(p.egg(50, 65, 40, 31), p.poly((42, 32), (58, 32), (82, 56), (18, 56), r=3))
    return less(join(bag, p.poly((34, 4), (44, 8), (50, 4), (56, 8), (66, 4), (59, 23), (41, 23), r=1.5)),
                dollar(p.at(50, 64, 0.44)) * 0.44)


@sign
def bond(p):
    """A debt on paper."""
    sheet = less(p.rect(4, 14, 96, 86, 3), np.abs(p.rect(12, 22, 88, 78)) - 1.8)
    return less(sheet, percent(p.at(50, 50, 0.44)) * 0.44)


@sign
def drum(p):
    """A drum of fuel."""
    body = join(p.rect(19, 5, 81, 95, 3), p.rect(14, 3, 86, 13, 2), p.rect(14, 87, 86, 97, 2),
                p.rect(15.5, 30, 84.5, 37, 2),
                p.rect(15.5, 72, 84.5, 79, 2))
    return less(body, p.disc(50, 58, 9.5), p.poly((50, 40), (58.4, 53), (41.6, 53)))


@sign
def brush(p):
    q = p.at(50, 50, 1.0, 40)
    hair = q.poly((24, 56), (76, 56), (76, 88), (66, 96), (56, 88), (44, 98), (34, 90), (24, 94), r=1)
    return join(q.poly((44, -12), (56, -12), (58, 24), (76, 30), (76, 50), (24, 50), (24, 30), (42, 24), r=2), hair)


# --- numbers that stand beside each other: one, two, three of a kind ------------------------------------
def several(p, what, spots, gap=5.5):
    """The same thing again and again, the last one in front."""
    d = None
    for x, y, k in spots:
        one = what(p.at(x, y, k)) * k
        d = one if d is None else over(one, d, gap)
    return d


def round_(p):
    """One round for a gun."""
    return join(p.poly((50, 3), (59, 14), (64, 32), (64, 38), (36, 38), (36, 32), (41, 14), r=1), p.rect(35, 44, 65, 84),
                p.rect(31, 89, 69, 97, 1.5))


SIGNS.update(
    shell=round_, shells2=lambda p: several(p, round_, ((29, 50, 1), (71, 50, 1))),
    shells3=lambda p: several(p, round_, ((13, 50, 1), (50, 50, 1), (87, 50, 1))),
    shields2=lambda p: several(p, shield, ((68, 38, 0.68), (35, 58, 0.76))),
    shields3=lambda p: several(p, shield, ((19, 62, 0.56), (81, 62, 0.56), (50, 45, 0.80))),
)


def dial(p, n):
    """Slow, half, full speed: how much of the scale is passed, and the needle."""
    a = (-62, 0, 62)[n - 1]
    band, angle = meet(p.ring(50, 70, 39, 15), p.y - 72), np.degrees(np.arctan2(p.x - 50, 70 - p.y))
    part = [meet(band, np.radians(np.abs(angle - c) - 27.5) * 39) for c in (-62, 0, 62)]
    s, c = np.sin(np.radians(a)), np.cos(np.radians(a))
    needle = join(p.poly((50 + 27 * s, 70 - 27 * c), (50 + 6 * c, 70 + 6 * s), (50 - 6 * c, 70 - 6 * s), r=1.5),
                  p.disc(50, 70, 9))
    return join(needle, *[d if i < n else np.abs(d + 3) - 2.2 for i, d in enumerate(part)])


def stores(p, n):
    """What a ship carries: one, two or three crates."""
    places = {1: ((50, 50, 0.62),), 2: ((25, 50, 0.54), (75, 50, 0.54)), 3: ((50, 26, 0.50), (26, 74, 0.50), (74, 74, 0.50))}[n]
    return join(*[SIGNS["crate"](p.at(x, y, s)) * s for x, y, s in places])


def scope(p, n):
    """How well a ship sees: a radar screen with one, two or three echoes."""
    a = np.degrees(np.arctan2(p.x - 50, 50 - p.y))
    beam = meet(p.disc(50, 50, 33), np.radians(np.abs(a - 38) - 27) * np.maximum(np.hypot(p.x - 50, p.y - 50), 1))
    echoes = [p.disc(x, y, 7.5) for x, y in ((31, 59), (56, 74), (31, 34))[:n]]
    return [("a", join(p.ring(50, 50, 43, 9), beam)), ("c", join(*echoes))]


def reach(p, n):
    """How well a ship commands and is commanded: a mast that sends one, two or three waves."""
    beside = 0.75 * np.abs(p.y - 36) - 0.66 * np.abs(p.x - 50)
    wave = [meet(p.ring(50, 36, 18 + 15.5 * i, 9 if i < n else 3), beside) for i in range(3)]
    mast = join(p.disc(50, 36, 8), p.line((50, 40), (31, 96), w=7), p.line((50, 40), (69, 96), w=7),
                p.line((39, 76), (61, 76), w=6))
    return [("b", w) for w in wave[n:]] + [("a", join(mast, *wave[:n]))]


def pips(p, n):
    """Strata: one bar below a profession for the lower, two for the middle, three for the upper classes."""
    return [("b", join(*[p.rect(50 + (i - (n - 1) / 2) * 31 - 11, 90, 50 + (i - (n - 1) / 2) * 31 + 11, 100, 1)
                         for i in range(n)]))]


def strata(p, n):
    """The pyramid of society: the storey that is meant is solid, the others are empty."""
    whole = p.poly((50, 2), (101, 97), (-1, 97))
    storey = [meet(whole, a - p.y, p.y - b) for a, b in ((69, 97), (37, 63), (-9, 31))]
    return [("b", join(*[np.abs(d + 2.5) - 2.2 for i, d in enumerate(storey) if i != n - 1])), ("a", storey[n - 1])]


def plate(p, n):
    """Standard of living: how full the plate is, 0 to 10. The empty one is broken."""
    fork_ = join(p.rect(2.5, 38, 9.5, 91, 3), *[p.rect(x, 9, x + 4, 38, 1.5) for x in (-1.5, 4, 9.5)],
                 p.rect(-1.5, 32, 13.5, 43, 4))
    knife = join(p.poly((90, 9), (95, 9), (101, 24), (101, 54), (90, 54), r=1), p.rect(92, 50, 100, 91, 3))
    cx, rim = 51.7, p.ring(51.7, 50, 31.5, 6)
    if not n:
        crack = p.line((60, 13), (49, 34), (58, 50), (43, 64), (48, 88), w=6)
        return [("a", join(fork_, knife)), ("c", less(p.disc(cx, 50, 34.5), crack))]
    a = np.degrees(np.arctan2(p.x - cx, 50 - p.y)) % 360
    r = np.hypot(p.x - cx, p.y - 50)
    food = p.disc(cx, 50, 24.5)
    if n < 10:
        food = np.maximum(food, np.where(a > 36 * n + 90, np.minimum(np.radians(a - 36 * n), np.radians(360 - a)) * r,
                                         np.radians(a - 36 * n) * r) - 0.5)
    return [("a", join(fork_, knife, rim)), ("c", food)]


def lit_plate(p, n):
    """The same with rim and plate alight, so that the colour shows at 24 pixels. The rest of the plate glows faintly."""
    food = dict(plate(p, n))["c"]
    cutlery = less(dict(plate(p, n))["a"], p.disc(51.7, 50, 36))
    return [("a", cutlery), ("d", less(p.disc(51.7, 50, 25.5), food - 1.5)), ("c", join(p.ring(51.7, 50, 31.5, 6), food))]


SIGNS.update({f"dial{n}": functools.partial(dial, n=n) for n in (1, 2, 3)})
SIGNS.update({f"stores{n}": functools.partial(stores, n=n) for n in (1, 2, 3)})
SIGNS.update({f"scope{n}": functools.partial(scope, n=n) for n in (1, 2, 3)})
SIGNS.update({f"reach{n}": functools.partial(reach, n=n) for n in (1, 2, 3)})
SIGNS.update({f"pips{n}": functools.partial(pips, n=n) for n in (1, 2, 3)})
SIGNS.update({f"strata{n}": functools.partial(strata, n=n) for n in (1, 2, 3)})
SIGNS.update({f"plate{n}": functools.partial(plate, n=n) for n in range(11)})
SIGNS.update({f"lit_plate{n}": functools.partial(lit_plate, n=n) for n in range(1, 11)})


def numeral(p, n):
    """Roman numbers from 0 to 5, 40 high."""
    if n == 0:
        return less(p.egg(50, 50, 15, 20), p.egg(50, 50, 7, 12))
    v = lambda x: p.line((x - 9, 31), (x, 68), (x + 9, 31), w=7)
    if n > 3:
        return join(p.rect(27, 30, 34.5, 70), v(57)) if n == 4 else p.line((37, 30), (50, 67), (63, 30), w=8.5)
    return join(*[p.rect(50 + (i - (n - 1) / 2) * 13 - 4, 30, 50 + (i - (n - 1) / 2) * 13 + 4, 70) for i in range(n)])


def interest(p, n):
    """Degree of an interest: a number on a sign of the staff map."""
    return join(np.abs(p.poly((50, 2), (98, 50), (50, 98), (2, 50))) - 3.5, numeral(p.at(50, 50, 0.96), n) * 0.96)


def grade(p, n):
    """Number in a ring that burns."""
    return [("c", p.ring(50, 50, 43, 9)), ("a", numeral(p, n))]


SIGNS.update({f"interest{n}": functools.partial(interest, n=n) for n in range(6)})
SIGNS.update({f"grade{n}": functools.partial(grade, n=n) for n in range(6)})


# --- people at work -------------------------------------------------------------------------------------
@sign
def mortarboard(p):
    board = p.poly((50, 14), (99, 37), (50, 60), (1, 37))
    cap = less(p.poly((23, 50), (77, 50), (77, 76), (50, 87), (23, 76), r=1), board - 5)
    return join(over(p.line((52, 37), (89, 47), (89, 70), w=5.5), join(board, cap), 3.6),
                p.poly((85, 68), (93, 68), (96, 88), (82, 88)))


@sign
def necktie(p):
    """Works in an office."""
    knot = p.poly((34, 2), (66, 2), (58, 23), (42, 23), r=1)
    blade = p.poly((42, 29), (58, 29), (73, 79), (50, 100), (27, 79), r=1)
    return join(knot, less(blade, p.line((20, 71), (80, 41), w=6), p.line((24, 90), (84, 60), w=6)))


@sign
def dividers(p):
    """Compasses of a draughtsman."""
    legs = join(p.poly((45, 18), (52, 22), (24, 97), (17, 88)), p.poly((55, 18), (48, 22), (76, 97), (83, 88)))
    return join(p.rect(45, 0, 55, 12, 2), p.disc(50, 18, 11), legs, p.bow(50, 18, 47, 7, 148, 212))


@sign
def pitchfork(p):
    q = p.at(50, 50, 1.0, 38)
    tines = [q.line((x, -6), (x, 28), w=6.5) for x in (22, 40.5, 59.5, 78)]
    return join(*tines, q.bow(50, 27, 28, 7, 90, 270, 14), q.rect(46, 38, 54, 108, 3))


@sign
def shovel(p):
    q = p.at(50, 50, 1.0, 38)
    grip_ = less(q.poly((36, -10), (64, -10), (55, 10), (45, 10), r=2), q.poly((44, -4), (56, -4), (50, 7)))
    return join(grip_, q.rect(46, 6, 54, 62), q.poly((30, 58), (70, 58), (70, 86), (50, 110), (30, 86), r=2))


@sign
def helmet(p):
    """Steel helmet."""
    dome = meet(p.egg(50, 56, 41, 48), p.y - 56)
    rim = p.poly((3, 60), (97, 60), (97, 69), (76, 67), (24, 67), (3, 69), r=1)
    return join(dome, rim, p.line((25, 72), (34, 90), (50, 95), (66, 90), (75, 72), w=6))


def trooper(p):
    """Bust with a steel helmet, without a weapon."""
    steel = join(meet(p.egg(50, 37, 29, 33), p.y - 31), p.poly((20, 30), (80, 30), (87, 42), (13, 42), r=1.5))
    face = less(p.egg(50, 45, 18, 21), steel - 4.5)
    return join(steel, face, less(meet(p.rect(8, 70, 92, 130, 23), p.y - 94), face - 4.5))


@sign
def squad(p):
    """Men under arms."""
    return several(p, trooper, ((70, 38, 0.66), (36, 56, 0.78)))


@sign
def called_up(p):
    """A citizen who is given a helmet: conscript."""
    q = p.at(40, 50, 0.92)
    return over(helmet(p.at(73, 73, 0.52)) * 0.52, person(q) * 0.92, 5.5)


@sign
def running(p):
    body = join(p.line((58, 30), (45, 57), w=15), p.line((60, 32), (78, 46), (92, 36), w=8),
                p.line((53, 31), (32, 32), (22, 48), w=8), p.line((47, 58), (68, 68), (62, 95), w=10),
                p.line((43, 58), (34, 77), (8, 80), w=10))
    return join(p.disc(69, 13, 11), body)


@sign
def doorway(p):
    return p.line((10, 4), (90, 4), (90, 96), (10, 96), w=10)


@sign
def bowed(p):
    """Someone has to bow."""
    trunk = p.poly((30, 32), (70, 20), (84, 32), (80, 48), (40, 52), (30, 46), r=3)
    legs = join(p.line((74, 40), (66, 68), (68, 95), w=11), p.line((78, 40), (84, 68), (84, 95), w=11),
                p.line((70, 95), (58, 95), w=8))
    return join(p.disc(15, 51, 12.5), trunk, legs, p.line((38, 48), (32, 72), w=7))


@sign
def lobbyist(p):
    """Someone in a suit."""
    body = less(meet(p.rect(10, 53, 90, 130, 26), p.y - 94), p.line((33, 50), (50, 82), (67, 50), w=5))
    return join(p.disc(50, 27, 19), less(body, p.rect(47.6, 80, 52.4, 100)),
                p.poly((46, 58), (54, 58), (55, 68), (50, 75), (45, 68)))


@sign
def mind(p):
    """A head full of an idea."""
    head_ = join(p.egg(48, 38, 36, 35), p.poly((78, 36), (93, 58), (82, 60), (81, 76), (66, 78), (66, 97), (26, 97),
                                               (28, 66), (40, 50), r=1.5))
    return less(head_, star(p.at(46, 37, 0.44)) * 0.44)


# --- how a country stands to another --------------------------------------------------------------------
@sign
def ally(p):
    """Two flags on one pole."""
    return [("a", join(p.rect(45.5, 1, 54.5, 99, 2), Pen(100 - p.x, p.y).wave(59, 101, 11, 50, 4))),
            ("a", less(p.wave(59, 101, 11, 50, 4), p.wave(66, 94, 19, 42, 3.4)))]


@sign
def shield_halved(p):
    """Two countries behind one shield."""
    d = shield(p)
    return join(meet(d, p.x - 47), np.abs(meet(d, 53 - p.x) + 4) - 4)


@sign
def umbrella(p):
    """Protection."""
    top = less(meet(p.disc(50, 50, 47), p.y - 50), *[p.egg(x, 52, 15.6, 9) for x in (18.7, 50, 81.3)])
    return join(top, p.rect(46.5, 0, 53.5, 8, 2), p.line((50, 48), (50, 84), w=7), p.bow(41, 84, 9, 7, 90, 270))


@sign
def pawn(p):
    return join(p.disc(50, 20, 18), p.rect(31, 38, 69, 46, 3), p.poly((42, 46), (58, 46), (68, 76), (32, 76)),
                p.rect(20, 80, 80, 95, 3))


@sign
def puppet(p):
    """Hangs on strings."""
    strings = [p.line(a, b, w=4) for a, b in (((13, 12), (22, 58)), ((50, 12), (50, 36)), ((87, 12), (78, 58)))]
    body = join(p.disc(50, 42, 11.5), p.poly((40, 57), (60, 57), (58, 76), (42, 76)), p.line((42, 61), (23, 62), w=8),
                p.line((58, 61), (77, 62), w=8), p.line((45, 76), (36, 96), w=9), p.line((55, 76), (64, 96), w=9))
    return join(p.rect(4, 3, 96, 13, 2), *strings, body)


@sign
def ensign(p):
    """The flag of the mother country in the corner of another one."""
    cloth = p.rect(20, 8, 100, 66)
    corner = p.rect(20, 8, 60, 38)
    return join(p.rect(3, 3, 13, 98, 2), less(corner, star(p.at(40, 23, 0.24)) * 0.24),
                less(np.abs(cloth + 4) - 4, corner - 5))


@sign
def rings(p):
    a, b = p.ring(33, 50, 26, 11), p.ring(67, 50, 26, 11)
    front = np.where(p.y < 50, 99.0, less(a, b - 5))        # each one lies once over the other
    return join(np.where(p.y < 50, a, front), np.where(p.y < 50, less(b, a - 5), b))


@sign
def boot(p):
    """Steps on foreign ground."""
    top = p.poly((20, 3), (56, 3), (55, 38), (66, 50), (90, 57), (97, 73), (20, 73), r=2)
    laces = [p.line((44, y), (60, y + 3), w=5) for y in (15, 27, 39)]
    return join(less(top, *laces), p.rect(18, 78, 99, 88, 2), p.rect(18, 78, 46, 97, 2))


@sign
def claw(p):
    """A hand from above that takes hold."""
    fingers = [p.line((x, 40), (x + s, 66), w=12) for x, s in ((19, -3), (37, -1), (55, 1), (73, 3))]
    back = join(p.rect(28, -4, 66, 18), p.poly((26, 14), (68, 14), (80, 32), (79, 46), (13, 46), (14, 32), r=2))
    return join(less(back, *[p.rect(x - 2.2, 36, x + 2.2, 70) for x in (28, 46, 64)]),
                less(join(*fingers), *[p.rect(x - 2.2, 36, x + 2.2, 70) for x in (28, 46, 64)]),
                p.line((80, 28), (97, 46), (93, 62), w=11))


def link(p, x, w):
    return less(p.rect(x, 35, x + w, 65, 15), p.rect(x + 11, 46, x + w - 11, 54, 4))


@sign
def fetters(p):
    """Three links lying flat."""
    return over(p.rect(30, 45, 70, 55, 5), join(link(p, -6, 46), link(p, 60, 46)), 3.4)


@sign
def fetters_open(p):
    """The link in the middle has burst."""
    sparks = [p.line(a, b, w=7) for a, b in (((50, 30), (50, 12)), ((38, 34), (28, 20)), ((62, 34), (72, 20)))]
    stubs = join(p.poly((30, 45), (43, 45), (39, 55), (30, 55), r=1.5),
                 p.poly((57, 45), (70, 45), (70, 55), (61, 55), r=1.5))
    return [("a", over(stubs, join(link(p, -6, 46), link(p, 60, 46)), 3.4)), ("c", join(*sparks))]


@sign
def torn(p):
    """A treaty in two pieces."""
    tear = lambda q: q.poly((-30, -20), (56, -20), (44, 16), (58, 34), (42, 52), (56, 70), (46, 120), (-30, 120))
    left, right = p.at(41, 52, 1, -5), p.at(59, 48, 1, 7)
    return join(meet(treaty(left), tear(left)), less(treaty(right), tear(right)))


@sign
def speech(p):
    """Language."""
    body = join(p.rect(4, 8, 96, 70, 9), p.poly((20, 66), (48, 66), (20, 95)))
    return less(body, p.rect(18, 22, 82, 30), p.rect(18, 35, 82, 43), p.rect(18, 48, 58, 56))


@sign
def members(p):
    """The countries of a bloc, with room for what they are told to do."""
    return join(*[p.disc(50 + 43 * np.sin(a), 50 - 43 * np.cos(a), 7.4) for a in np.arange(12) * np.pi / 6])


@sign
def broken_heart(p):
    return less(heart(p), p.line((52, 8), (40, 34), (58, 50), (43, 66), (51, 98), w=7.5))


@sign
def slash(p):
    return p.line((82, 6), (18, 94), w=8)


@sign
def soil(p):
    """Foreign ground, seen from the side."""
    return Pen(p.x, (p.y - 50) / 0.42 + 50).poly(*LAND, r=2) * 0.42


@sign
def porthole(p):
    """The sea outside: the rim says whether it is kind."""
    return p.ring(50, 50, 46, 7)


@sign
def flag_shield(p):
    """A guaranteed country."""
    return less(shield(p), p.rect(30, 21, 36, 76, 1), p.wave(40, 74, 24, 50, 4))


@sign
def land_shield(p):
    return less(shield(p), land(p.at(50, 45, 0.56)) * 0.56)


# --- war -------------------------------------------------------------------------------------------------
@sign
def morale(p):
    outer, _ = flames(p, 0)
    core = heart(p.at(50, 68, 0.44)) * 0.44
    return [("a", less(outer, core - 5)), ("c", core)]


@sign
def command(p):
    """Who leads whom: organization."""
    lines = join(p.rect(46.5, 44, 53.5, 60), p.rect(11, 53, 89, 60), p.rect(11, 53, 18, 68), p.rect(82, 53, 89, 68))
    return join(star(p.at(50, 24, 0.50)) * 0.50, lines, *[p.rect(x - 13.5, 67, x + 13.5, 95, 2) for x in (14.5, 50, 85.5)])


@sign
def sinking(p):
    q = p.at(52, 44, 1, 34)
    ship = join(q.poly((-4, 52), (96, 52), (84, 80), (8, 80), r=1), q.rect(30, 30, 66, 47, 1), q.rect(42, 10, 55, 27, 1))
    sea = [p.wave(-2, 102, y, y + 9, 3.5, 2.5) for y in (71, 88)]
    return join(meet(less(ship, sea[0] - 5), p.y - 74), *sea)


@sign
def bullseye(p):
    return join(p.ring(50, 50, 40, 11), p.ring(50, 50, 20.5, 9.5), p.disc(50, 50, 6.5))


@sign
def reticle(p):
    """Crosshair with room for what is hit."""
    ticks = [p.rect(44, y, 56, y + 16) for y in (0, 84)] + [p.rect(x, 44, x + 16, 56) for x in (0, 84)]
    return join(p.ring(50, 50, 37, 8), *ticks)


@sign
def radar(p):
    """The beam has found something."""
    a = np.degrees(np.arctan2(p.x - 50, 50 - p.y))
    beam = meet(p.disc(50, 50, 33), np.radians(np.abs(a - 38) - 27) * np.maximum(np.hypot(p.x - 50, p.y - 50), 1))
    return [("a", join(p.ring(50, 50, 43, 9), beam)), ("c", join(p.disc(31, 60, 7), p.disc(54, 74, 5)))]


@sign
def hidden(p):
    bar = p.line((16, 90), (84, 10), w=10)
    return [("a", less(eye(p), bar - 5)), ("c", bar)]


@sign
def troopship(p):
    """Carries men, not goods."""
    men = [join(meet(p.disc(x, 44, 11), p.y - 43), p.rect(x - 14, 42, x + 14, 47.5, 1), p.rect(x - 7, 50, x + 7, 60))
           for x in (22, 52, 82)]
    return join(*men, p.poly((0, 64), (100, 64), (86, 92), (14, 92)))


@sign
def submarine(p):
    hull = join(p.egg(52, 66, 46, 17), p.poly((22, 58), (1, 46), (1, 86), (22, 74)))
    tower = p.poly((36, 52), (38, 30), (60, 30), (64, 52), r=2)
    return join(hull, tower, p.line((48, 32), (48, 12), (60, 12), w=6))


@sign
def flattop(p):
    isle = join(p.poly((60, 45), (63, 26), (82, 26), (84, 45)), p.rect(69, 12, 75, 28), p.rect(61, 9, 77, 15, 1))
    hull = p.poly((-4, 50), (104, 50), (104, 58), (90, 63), (80, 86), (20, 86), (6, 63), (-4, 58), r=1)
    return join(less(hull, p.rect(12, 63, 88, 67)), isle)


@sign
def escort(p):
    """A small warship seen from ahead."""
    tower = join(p.poly((33, 37), (67, 37), (73, 54), (27, 54)), p.rect(40, 18, 60, 33), p.rect(47, 4, 53, 20),
                 p.rect(35, 2, 65, 9))
    return join(tower, p.poly((13, 58), (87, 58), (68, 90), (50, 98), (32, 90), r=1))


@sign
def missile(p):
    fins = Pen(50 - np.abs(p.x - 50), p.y).poly((36, 58), (18, 78), (18, 92), (36, 84))
    return join(p.poly((50, 0), (60, 14), (63, 30), (63, 86), (37, 86), (37, 30), (40, 14), r=1), fins,
                p.rect(43, 90, 57, 99, 1))


@sign
def sea_mine(p):
    horns = [p.line((50 + 30 * np.sin(a), 50 - 30 * np.cos(a)), (50 + 45 * np.sin(a), 50 - 45 * np.cos(a)), w=8)
             for a in np.arange(8) * np.pi / 4]
    return less(join(p.disc(50, 50, 31), *horns), p.bow(50, 50, 20, 6, -80, -10))


@sign
def lifebuoy(p):
    cuts = [p.line((50 + 12 * np.sin(a), 50 - 12 * np.cos(a)), (50 + 50 * np.sin(a), 50 - 50 * np.cos(a)), w=7)
            for a in np.radians((20, 70, 110, 160, 200, 250, 290, 340))]
    return less(p.ring(50, 50, 32, 24), *cuts)


@sign
def compass(p):
    return p.poly(*[(50 + r * np.sin(a), 50 - r * np.cos(a)) for r, a in (((49, 13, 28, 13)[i % 4], i * np.pi / 8)
                                                                         for i in range(16))])


@sign
def trident(p):
    prongs = [p.poly((x, 0), (x + 9, 18), (x + 4, 18), (x + 4, 36), (x - 4, 36), (x - 4, 18), (x - 9, 18), r=0.5)
              for x in (18, 50, 82)]
    return join(*prongs, p.bow(50, 34, 32, 8, 90, 270, 22), p.rect(46, 30, 54, 99, 1))


@sign
def peaks(p):
    ridge = p.poly((0, 88), (34, 20), (54, 58), (66, 38), (100, 88), r=1)
    snow = p.line((16, 52), (28, 44), (36, 54), (44, 44), (52, 54), w=5)
    return less(ridge, snow)


@sign
def three_stars(p):
    return join(*[star(p.at(x, y, 0.46)) * 0.46 for x, y in ((50, 23), (24, 70), (76, 70))])


# Badges of armies and fleets. The game tints them, so they are plain light plates with the sign cut out.
ARMY_BADGES = dict(rifles=0.60, tank=0.62, fist=0.52, three_stars=0.62, peaks=0.62, helmet=0.58, helicopter=0.66,
                   parachute=0.60, missile=0.62, scorpion=0.62, lion=0.60, bolt=0.60, atom=0.62)
ARMY_BADGES.update({"field-gun": 0.64, "eagle-emblem": 0.64})
FLEET_BADGES = dict(anchor=0.62, carrier=0.60, three_stars=0.60, lifebuoy=0.62, sea_mine=0.62, escort=0.62, trident=0.62,
                    octopus=0.62, submarine=0.62, bolt=0.62, compass=0.66)
FLEET_BADGES.update({"jet-fighter": 0.60, "boat-propeller": 0.60, "shark-jaws": 0.58, "eagle-emblem": 0.60})


def on_badge(p, name, x, y, k):
    cx, cy, wide = extent(name)
    q = p.at(x, y, 100 * k / wide)
    return join(*[d for _, d in layers(name, Pen(q.x + cx - 50, q.y + cy - 50))]) * 100 * k / wide


def army_badge(p, name):
    plate = p.poly((7, 9), (28, 8), (50, 2), (72, 8), (93, 9), (93, 46), (82, 74), (50, 99), (18, 74), (7, 46), r=1)
    return less(plate, np.abs(plate + 6.5) - 1.6, on_badge(p, name, 50, 45, ARMY_BADGES[name]))


def fleet_badge(p, name):
    """Below the chevrons of a sleeve."""
    plate = p.poly((50, 23), (91, 42), (91, 80), (50, 99), (9, 80), (9, 42))
    bands = [p.poly((50, y), (91, y + 19), (91, y + 26), (50, y + 7), (9, y + 26), (9, y + 19)) for y in (0, 11.5)]
    return join(*bands, less(plate, on_badge(p, name, 50, 60, FLEET_BADGES[name])))


SIGNS.update({f"army-{n}": functools.partial(army_badge, name=n) for n in ARMY_BADGES})
SIGNS.update({f"fleet-{n}": functools.partial(fleet_badge, name=n) for n in FLEET_BADGES})


def stripes(p, n, stars=0):
    """Chevrons of a veteran, later with a star."""
    top = 50 - (17 * (n - 1) + 36 + 34 * stars) / 2
    d = [p.poly((50, y), (88, y + 24), (88, y + 36), (50, y + 12), (12, y + 36), (12, y + 24))
         for y in (top + 17 * i for i in range(n))]
    return join(*d, *([star(p.at(50, top + 17 * n + 34, 0.46)) * 0.46] if stars else []))


def general(p, n):
    """One to five stars."""
    k = (0.98, 0.52, 0.50, 0.46, 0.42)[n - 1]
    ring_ = [(50 + 29 * np.sin(a), 52 - 29 * np.cos(a)) for a in np.arange(5) * 2 * np.pi / 5]
    at = {1: [(50, 48)], 2: [(24, 50), (76, 50)], 3: [(50, 25), (24, 71), (76, 71)],
          4: [(50, 21), (21, 50), (79, 50), (50, 79)], 5: ring_}[n]
    return join(*[star(p.at(x, y, k)) * k for x, y in at])


SIGNS.update({f"veteran{i}": functools.partial(stripes, n=n, stars=s) for i, (n, s) in enumerate(
    ((1, 0), (2, 0), (3, 0), (1, 1), (2, 1)))})
SIGNS.update({f"general{n}": functools.partial(general, n=n) for n in range(1, 6)})


@sign
def trench(p):
    """Behind sandbags."""
    bags = [p.rect(x, y, x + 29, y + 17, 7) for y, xs in ((60, (3, 35.5, 68)), (81, (-13, 19.2, 51.6, 84))) for x in xs]
    head_ = join(meet(p.egg(50, 36, 25, 29), p.y - 35), p.rect(19, 35, 81, 43, 2), p.rect(37, 46.5, 63, 56))
    return join(head_, *[meet(b, -p.x, p.x - 100) for b in bags])


@sign
def camouflage(p):
    """A helmet painted in patches."""
    dome = meet(p.egg(50, 56, 41, 48), p.y - 56)
    patches = join(p.egg(28, 34, 14, 8, -40), p.egg(37, 41, 7, 11, 20), p.egg(62, 20, 16, 7, 14), p.egg(72, 26, 7, 10, -30),
                   p.egg(66, 47, 15, 7, -14), p.egg(17, 55, 9, 6), p.egg(46, 60, 8, 7))
    rim = join(p.poly((3, 60), (97, 60), (97, 69), (76, 67), (24, 67), (3, 69), r=1),
               p.line((25, 72), (34, 90), (50, 95), (66, 90), (75, 72), w=6))
    return join(less(dome, meet(patches, dome + 5)), rim)


@sign
def spent(p):
    """The last bit of power."""
    case = less(p.rect(2, 24, 88, 76, 6), p.rect(11, 33, 79, 67, 2))
    return [("a", join(case, p.rect(91, 40, 99, 60, 2))), ("c", p.rect(17, 39, 31, 61, 1))]


@sign
def mud(p):
    """A wheel sinks in."""
    ground = less(p.wave(-2, 102, 62, 98, 4, 1.5), p.line((14, 82), (34, 82), w=5), p.line((50, 86), (84, 86), w=5))
    wheel = join(p.ring(50, 44, 36, 13), p.ring(50, 44, 13, 9),
                 *[p.at(50, 44, 1, a).rect(46.5, 17, 53.5, 38) for a in range(0, 360, 60)])
    return over(ground, wheel, 5)


@sign
def forward(p):
    return join(*[p.poly((x + 34, 50), (x, 16), (x, 84)) for x in (0, 33, 66)])


@sign
def step_by_step(p):
    return join(p.rect(0, 42, 12, 58), p.rect(18, 42, 32, 58), p.rect(38, 42, 56, 58), p.poly((99, 50), (60, 17), (60, 83)))


# Battle conditions with a lamp: green helps the side that has the condition, red hurts it.
def split(d, lamp):
    """One drawing, alight where the second shape covers it."""
    return [("a", less(d, lamp)), ("c", meet(d, lamp))]


@sign
def lit_mud(p):
    return split(mud(p), p.wave(-6, 106, 59.5, 104, 4, 1.5))


@sign
def lit_camouflage(p):
    dome = meet(p.egg(50, 56, 41, 48) + 5, p.y - 54)
    return [("a", camouflage(p)), ("c", less(dome, camouflage(p) - 1.5))]


@sign
def lit_trench(p):
    return split(trench(p), 58 - p.y)


@sign
def lit_step_by_step(p):
    return split(step_by_step(p), 58 - p.x)


@sign
def lit_forward(p):
    head_ = p.poly((100, 50), (66, 16), (66, 84))
    return [("a", less(forward(p), head_)), ("c", head_)]


@sign
def lit_eye(p):
    return split(eye(p), p.disc(50, 50, 16))


@sign
def surprise(p):
    return less(burst(p.at(50, 50, 1.04)) * 1.04, alarm(p.at(50, 50, 0.46)) * 0.46)


# --- sea and weather --------------------------------------------------------------------------------------
@sign
def waves(p):
    return join(p.wave(0, 100, 40, 51, 5, 2), p.wave(0, 100, 61, 72, 5, 2))


@sign
def calm(p):
    """The sun over flat water."""
    return join(meet(p.disc(50, 52, 27), p.y - 50), p.rect(4, 57, 96, 65, 1), p.rect(16, 72, 84, 80, 1),
                p.rect(30, 87, 70, 95, 1),
                *[p.at(50, 52, 1, a).rect(46.5, 7, 53.5, 17) for a in (-60, -20, 20, 60)])


@sign
def cyclone(p):
    return join(p.ring(50, 50, 18, 13), p.bow(76, 50, 44, 11, 270, 343), p.bow(24, 50, 44, 11, 90, 163))


@sign
def cloud(p):
    return join(p.disc(28, 42, 20), p.disc(54, 30, 25), p.disc(78, 44, 18), p.rect(26, 40, 80, 62, 8))


@sign
def fog(p):
    return join(less(cloud(Pen(p.x, p.y + 4)), 100 - p.y - 44), p.rect(2, 60, 66, 68, 2), p.rect(76, 60, 98, 68, 2),
                p.rect(6, 75, 26, 83, 2), p.rect(36, 75, 96, 83, 2), p.rect(16, 90, 74, 98, 2))


@sign
def iceberg(p):
    """Most of it is below the water."""
    top = p.poly((14, 44), (28, 20), (44, 26), (56, 2), (74, 22), (88, 44), r=1)
    below = p.poly((8, 58), (92, 58), (82, 78), (56, 98), (28, 86), r=1)
    return [("b", below), ("a", join(top, p.rect(-1, 48, 101, 53.5)))]


@sign
def surge(p):
    """High waves."""
    return join(p.wave(-2, 102, 52, 66, 13, 1.5), p.wave(-2, 102, 76, 88, 9, 1.5))


@sign
def wind(p):
    return join(p.line((6, 36), (56, 36), w=9), p.bow(56, 23, 13, 9, -70, 180), p.line((2, 54), (80, 54), w=9),
                p.bow(80, 68, 14, 9, 0, 250), p.line((18, 72), (46, 72), w=9),
                p.bow(46, 84, 12, 9, 0, 250))


@sign
def storm(p):
    rain = [p.line((x, 70), (x - 10, 94), w=7) for x in (28, 88)]
    return [("a", join(cloud(p), *rain)),
            ("c", p.poly((61, 67), (45, 67), (34, 86), (48, 86), (41, 103), (68, 79), (54, 79)))]


# --- infamy ---------------------------------------------------------------------------------------------
def notoriety(p, n):
    """From a clean record to a country nobody talks to."""
    whole = p.poly((50, 7), (94, 86), (6, 86), r=5)
    rim = np.abs(whole + 4) - 4.2
    spark = lambda x, y, k: bolt(p.at(x, y, k)) * k
    if n == 0:
        return join(rim, p.rect(35, 57, 65, 66, 1))
    if n == 3:
        return [("c", less(whole, spark(50, 57, 0.56)))]
    return [("a", rim), ("c", spark(50, 58, 0.54) if n == 1 else join(spark(39, 60, 0.46), spark(61, 60, 0.46)))]


SIGNS.update({f"infamy{n}": functools.partial(notoriety, n=n) for n in range(4)})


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


GLYPHS = {name: path for f in sorted(os.listdir(HERE)) if f.startswith("glyphs") for name, author, path in table(f)}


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
    if re.match(r"coins\d|ship_|siren\d|pips\d|(lit_)?plate\d", name):
        return 50, 50, 100
    g = np.linspace(-20, 120, 281, dtype=np.float32)
    d = join(*[d for _, d in layers(name, Pen(*np.meshgrid(g, g)))]) < 0
    x, y = g[d.any(0)], g[d.any(1)]
    w, h = x[-1] - x[0], y[-1] - y[0]
    return (x[0] + x[-1]) / 2, (y[0] + y[-1]) / 2, max(w, h, 1.08 * np.sqrt(w * h))


def compose(p, spec):
    """Layers of a sign from back to front: ink and distance."""
    out = []
    words = [WORD.match(word) for word in spec.split(" + ")]
    if None in words:
        raise SystemExit(f"can't read the sign '{spec}'")
    corner = AWAY.get(words[1]["place"] or "br") if len(words) > 1 else None
    for i, m in enumerate(words):
        size = float(m["size"] or (52 if i else 88 if corner else 100))
        place = m["place"] or ("br" if i else corner or "c")
        if place in PLACES:         # inside the frame of the whole sign
            fx, fy = [50 + (v - 50) * (1 - size / 100) for v in PLACES[place]]
        else:
            fx, fy = map(float, place.split(","))
        cx, cy, wide = extent(m["name"])
        k = size / wide
        q = p.at(fx, fy, k, float(m["turn"] or 0), bool(m["mirror"]))
        parts = [(ink, d * k) for ink, d in layers(m["name"], Pen(q.x + cx - 50, q.y + cy - 50))]
        own = [ink for ink, _ in parts]
        if i:
            edge = join(*[d for _, d in parts]) - 5.2
            out = [(c, less(d, edge)) for c, d in out]
        out += [(f"dim {m['ink']}" if ink == "d" else m["ink"] if m["ink"] and (ink == "c" or "c" not in own) else ink, d)
                for ink, d in parts]
    return out


def shapes(t, fill, spec, down=0.0):
    """The same as colours and distances in texture pixels; fill: percent of the picture; down: how far
    below its middle."""
    k = min(t.w, t.h) * fill / 10000
    return [(INKS.get(ink) or (SECOND if ink == "b" else SIGN), d * k)
            for ink, d in compose(Pen(t.x, t.y).at(t.w / 2, t.h / 2 + down, k), spec)]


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


# --- what a sign stands on ---------------------------------------------------------------------------
def on_seat(t, ink):
    """Signs that lie on the map or on a portrait bring their own ground."""
    seat(t, t.w / 2, t.h / 2, min(t.w, t.h) * 0.465, 0.75)
    return 0


def on_medal(t, ink):
    """Badge of a conviction: black glass; green baize for that of a person who sits at the table."""
    r = min(t.w, t.h) * 0.455
    d = circle(t.x, t.y, t.w / 2, t.h / 2, r)
    t.over("#000000", 0.7 * np.exp(-np.square(np.maximum(d, 0) / (r * 0.05))))
    top, bottom = ("#2A6A4B", "#12301F") if ink == "green" else ("#2B2D2C", "#0B0C0C")
    v = clip((t.y - t.h / 2 + r) / (2 * r))[..., None]
    t.over(rgb(top) * (1 - v) + rgb(bottom) * v, clip(0.5 - d * t.ss))
    ring(t, d + r * 0.03, r * 0.06, 0.95, 0.30)
    return 0


def on_card(t, ink):
    """Card of a file: the lamp in its upper edge says what kind of entry it is."""
    w, h = t.w, t.h
    d = round_box(t.x, t.y, w * 0.04, w * 0.04, w * 0.96, h - w * 0.04, w * 0.07)
    inside, y = clip(0.5 - d * t.ss), t.y - w * 0.04
    t.over("#000000", 0.7 * np.exp(-np.square(np.maximum(d, 0) / (w * 0.03))))
    t.over(rgb("#2C2E2D") * (1 - y / h)[..., None] + rgb("#0F1010") * (y / h)[..., None], inside)
    lamp = INKS.get(ink, "#F2EBDB")
    t.over(lamp, inside * 0.34 * np.exp(-clip(y / (h * 0.26), 0, 9)))
    t.over(lamp, inside * clip((w * 0.075 - y) * t.ss + 0.5))
    ring(t, d + w * 0.012, w * 0.024, 0.0, 0.30)
    return w * 0.05


GROUNDS = {"seat": on_seat, "medal": on_medal, "card": on_card}
GROUND = re.compile(r"(?P<name>seat|medal|card)(?:!(?P<ink>\w+))?: ")


def picture(w, h, fill, spec):
    t = Tex(w, h, ss=int(np.ceil(300 / max(w, h))))
    m = GROUND.match(spec)
    down = GROUNDS[m["name"]](t, m["ink"]) if m else 0
    return carve(t, shapes(t, fill, spec[m.end():] if m else spec, down))


# --- signs made of signs ---------------------------------------------------------------------------------
HAND = "flat_hand@50,88*96 + "      # what a country gives away or supports lies in its hand
SOIL = "soil@50,82*96 + "           # what is done to a country stands on its ground
PHRASES = {
    "subsidy": "dollar + plus!green@br*50", "growing": "factory + plus!green@tr*46",
    "shrinking": "factory + minus!red@tr*46",
    "for_sale": "factory + tag@br*60", "monopoly": "factory@50,68*84 + claw@50,20*60",
    "investment": "factory@bl*88 + coin_big@tr*50", "blockading": "warship + stop!red@br*56",
    "colony": "house + flag@tr*52", "chartered": "briefcase + flag@tr*52", "colonial_right": "paper@tr*90 + house@bl*58",
    "tribute": "coin_big@50,68*66 + arrow@50,16*42^-90", "union": "crown@50,24*62 + rings@50,75*76",
    "crown_land": SOIL + "crown@50,32*62", "occupied": SOIL + "helmet@50,34*68", "trespass": SOIL + "boot@52,35*70",
    "taken": SOIL + "claw@50,32*66", "invaded": SOIL + "arrow!red@50,30*58^90", "settled": SOIL + "house@50,34*64",
    "given": HAND + "state@50,36*70", "regime_aid": HAND + "capitol@50,38*70", "lessons": HAND + "book@50,38*68",
    "arms_aid": HAND + "tank@50,42*74", "goods_aid": HAND + "crate@50,37*66", "expert_aid": HAND + "wrench@50,37*66",
    "reactor_aid": HAND + "atom@50,37*70", "comrades_aid": HAND + "star!red@50,37*68",
    "rebels_aid": HAND + "flag!red@50,36*64",
    "separatists_aid": HAND + "split_state@50,38*70", "own_market": HAND + "shop@50,38*68",
    "statute": "treaty@bl*92 + helmet@tr*60", "statute_east": "treaty@bl*92 + star!red@tr*52",
    "governor": "capitol@bl*88 + person@tr*50", "embassy": "house@bl*86 + bloc@tr*56",
    "invitation": "bloc@bl*88 + envelope@tr*54",
    "lobby_money": "lobbyist@bl*88 + moneybag@tr*54", "trade_pact": "handshake@bl*92 + crate@tr*48",
    "exchanged": "state@22,66*48 + state@78,66*48 + swap@50,22*60", "way_through": "soldier@tl*90 + arrow!red@br*56",
    "bound": "pawn@50,40*80 + fetters@50,78*100", "freed": "pawn@50,40*80 + fetters_open!green@50,72*100",
    "crowned": "pawn@50,66*68 + crown@50,17*46",
    "rivals": "person@l*66 + person@r*66 + bolt!red@c*70", "expelled": "doorway@r*92 + running~@36,54*78",
    "carrier": "flattop@50,68*100 + jet-fighter@27,27*62^-45", "heirless": "crown@50,72*76 + claw@50,21*62",
    "seamen": "pair@l*92 + anchor@br*54",
    "grasp": "globe@50,66*68 + claw@50,20*60", "pan_national": "people@50,70*88 + flag@52,20*46",
}
SIGNS.update({name: functools.partial(compose, spec=spec) for name, spec in PHRASES.items()})


# --- into the skin -----------------------------------------------------------------------------------
def register(file):
    for name, w, h, fill, spec in table(file):
        rows = [row.split(" | ") for row in spec.split(" || ")]

        def paint(w, h, name, fill=float(fill), rows=rows):
            return np.concatenate([strip([picture(w // len(row), h // len(rows), fill, f) for f in row]) for row in rows])
        tex(name + ".dds", size=(int(w), int(h)))(paint)


register("signs.tsv")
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


@tex("icons/military_icons/offense_strip.dds", "icons/military_icons/defense_strip.dds", size=(400, 720))
def strength(w, h, name):
    """Nine frames: one side of a battle has 1 to 5 signs in steps of a half. The game mirrors the attack."""
    attack = "offense" in name
    one = picture(80, 80, 88, "shell^-45" if attack else "shield").out()
    half = one * ((np.arange(80) >= 40) == attack)[None, :, None]
    out = np.zeros((h, w, 4), np.float32)
    for frame in range(9):
        cells = [one] * (frame // 2 + 1) + [half] * (frame % 2)
        out[frame * 80:frame * 80 + 80, :80 * len(cells)] = np.concatenate(cells, 1)
    return out


@tex("icons/acceptance_icons/acceptance_frame.dds", size=(256, 256))
def acceptance_frame(w, h, name):
    t = Tex(w, h, ss=2)
    d = circle(t.x, t.y, 127, 128, 105)
    t.over("#000000", 0.6 * np.exp(-np.square(d / 6)))
    ring(t, d, 4, 0.75, 0.22)
    return t
