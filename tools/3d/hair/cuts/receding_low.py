"""Slicked straight back and flat: a blunt middle, bare corners, tight sides (1930s to 1970s)."""
from cuts import common as c
from kinds import SOFT, SOFT_SIDES, SOFT_STRANDS, edge, recipe

NAME = "cwp_male_hair_receding_low_01"
LINE = [(0, 38), (9, 38.2), (17, 39.2), (24, 42), (30, 45.5), (35, 46), (39, 41), (42, 33), (44.5, 25), (47, 16), (49.5, 8.5)] + c.EAR
RIGHT = None
UNEVEN = 0.10
TONES = (1.03, 0.95, 1.0)
DEPTH = 0.16
FRINGE = 0.6
PART = None
THICK = 0.75
HIGH = c.both([(0, 44, 0.95), (0, 58, 1.15), (0, 88, 1.2), (30, 60, 1.0), (60, 60, 1.0), (180, 68, 1.3), (50, 36, 0.65), (62, 24, 0.55), (90, 42, 0.9), (90, 20, 0.6)]) \
    + [h for h in c.HIGH if h[:2] not in ((90, 16), (-90, 16))]
RISE = c.RISE + [(0, 40, 1.8)]
OVER = c.both([(0, 40, 0, .75, .66), (14, 44, .04, .65, .75), (0, 55, 0, .42, .90), (28, 54, .08, .25, .96), (0, 70, 0, .15, .98), (0, 88, 0, -.05, 1), (42, 40, .05, -.02, 1), (60, 50, .05, -.25, .96),
               (90, 60, 0, -.40, .90), (180, 75, 0, -.25, .95)]) + c.DOWN
LONG = c.both([(0, 42, 8.5), (0, 60, 8.0), (30, 56, 7.0), (0, 88, 7.0), (45, 35, 4.5)]) + c.LONG
GLOSS = dict(spec=0.27, rough=0.42)
SEED = 8
LOCKS, STRANDS = recipe(part=None, sides=SOFT_SIDES, over=dict(SOFT, wide=1.15, thin=0.65, cols=1, seg=6, level=(0.92, 1.05)), under=dict(SOFT, wide=1.3, thin=0.6, level=(0.75, 0.88)), front=dict(row="long", wide=1.3, level=(0.9, 1.05), roots=[edge(0.5, -35, 35, 36)]), loose=None,
                        temples=dict(roots=[edge(0.8, 36, 68, -20, high=50), edge(0.8, -68, -36, -20, high=50)]), strands={r: SOFT_STRANDS for r in ("long", "mid", "short", "big")})
