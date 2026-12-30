"""Bald over the crown, very short thin hair at the sides and behind, a few strands combed over the top."""
import numpy as np

from cuts import common as c
from kinds import edge, recipe
from skull import direction

NAME = "cwp_male_hair_bald_fringe_short_01"
# the edge begins behind the crown and comes forward along the side
LINE = [(180, 60), (150, 60), (120, 59), (95, 55), (74, 49), (57, 42), (46, 32), (42, 21), (45, 11)] + c.EAR
RIGHT = None
UNEVEN = 0.25
TONES = (1.05, 0.93, 1.0)
DEPTH = 0.0
FRINGE = 2.7
HAIRS = 15000
FINE = 0.52
CAP = (0, 0, 480, 512)            # hardly any locks: the texture goes to the hair on the skull
ROWS = dict(wisp=[(482, 2, 496, 150), (497, 2, 511, 150)])
PART = None
HIGH = c.both([(180, 55, 0.35), (120, 50, 0.4), (76, 40, 0.38), (60, 25, 0.42), (90, 30, 0.6), (90, 14, 0.6), (60, 4, 0.38), (100, -2, 0.38), (72, -18, 0.28), (180, 35, 0.65), (180, 14, 0.6), (140, 35, 0.65),
               (140, 10, 0.6), (130, -18, 0.32), (180, -16, 0.35), (180, -38, 0.18), (140, -36, 0.18)])
RISE = c.both([(180, 55, 2.6), (90, 48, 2.4), (60, 30, 2.0), (50, 15, 1.6), (72, -15, 1.0), (95, -5, 1.5), (180, -40, 3.0), (130, -35, 2.5)])
OVER = [(0, 60, -.90, .10, .35), (0, 88, -.85, 0, .50), (60, 65, -.80, .40, .40), (-60, 65, -.70, -.40, .50), (180, 75, -.75, -.1, .60), (45, 60, -.80, .55, .20), (75, 62, -.80, .55, .10), (100, 66, -.85, .45, .10), (30, 75, -.95, .20, .20), (90, 78, -.95, .20, .15), (-45, 75, -.90, -.25, .30), (-80, 70, -.80, -.50, .30)] \
    + c.both([(76, 42, .05, -.45, .88), (56, 26, 0, -.35, .93), (120, 50, -.05, -.65, .75)]) + c.DOWN
LONG = [(0, 80, 7.0), (60, 65, 7.0), (-60, 65, 5.0)] + [(a, e, min(l, 2.4)) for a, e, l in c.LONG]
GLOSS = dict(spec=0.12, rough=0.60, light=1.25)
GROUND = 0.56                      # short hair has no dark depth under it
SEED = 9


def across(f, rng):
    """Roots of the strands over the bald crown, on his left."""
    n = 15
    return direction(rng.uniform(52, 112, n), rng.uniform(52, 64, n))


LOCKS, STRANDS = recipe(part=None, over=None, under=None, front=None, loose=None, temples=None, sides=None, short=None, wisps=None,
                        across=dict(row="wisp", wide=1.2, long=2.0, level=(1, 1), seg=9, stray=0.3, free=0.10, lift=0.12, over=99, bury=0.3, tuck=0, roots=[across]),
                        strands=dict(wisp=dict(count=7, thick=0.62)))
