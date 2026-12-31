"""What the short standing cuts share: a clean front line with a corner at the temple, sides that thin out to the skin, and
almost all of the texture for the hair on the skull. Numbers as explained in hairform.py."""
from cuts import common as c
from kinds import edge
from locks import scatter
from skull import angles

LINE = [(0, 35), (12, 35), (24, 35.5), (33, 35), (39, 32), (42, 26), (44, 19), (48, 11)] + c.EAR
CAP = (0, 0, 512, 412)
ROWS = dict(stand=[(1 + 64 * i, 416, 63 + 64 * i, 511) for i in range(8)])
# how fast the hair thins out to its edge, cm: clean in front, a long fade round ear and nape
FRINGE = c.both([(0, 36, 0.3), (20, 38, 0.2), (32, 38, 0.1), (40, 36, 0.0), (46, 36, 0.1), (44, 27, 0.3), (52, 12, 1.6), (62, 4, 3.0), (74, -18, 2.0), (92, 6, 5.2), (115, 0, 5.4), (130, -20, 5.0), (180, -25, 6.0), (90, 42, 0.8), (180, 50, 0.6), (0, 80, 0.4)])
UP = c.both([(0, 36, 0, .80, .30), (30, 38, .10, .80, .30), (0, 60, 0, .30, -.60), (45, 26, 0, .35, .60), (0, 88, .1, 0, -1), (90, 60, .3, -.7, -.2), (180, 70, 0, -.4, .8)]) + c.DOWN


def standing(gap, where):
    return lambda f, rng: scatter(f, gap, where, rng)


def crest(gap, el=23, az=60):
    """Along the front and the corners."""
    return edge(gap, -az, az, el, (0.05, 0.45))


def above(high):
    return lambda f, d: (f.high(d) > high) & (f.inside(d) > 0.3) & (angles(d)[1] > 25)
