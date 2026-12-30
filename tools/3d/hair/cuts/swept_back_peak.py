"""Combed back from a strong peak, deep bare temples, waves and gloss, flat sides with sideburns (1950s to 1970s)."""
from cuts import common as c
from kinds import crown, edge, recipe

NAME = "cwp_male_hair_swept_back_peak_01"
LINE = [(0, 28), (6, 28.6), (12, 31.5), (17, 36.5), (22, 43), (28, 48.5), (34, 49), (39, 43), (42, 34), (44, 25), (46, 16), (49, 8.5)] + c.EAR
RIGHT = None
UNEVEN = 0.08
PART = None
HIGH = c.both([(0, 34, 1.7), (0, 46, 2.7), (14, 48, 2.5), (0, 66, 2.6), (30, 58, 2.0), (0, 88, 2.1), (60, 60, 1.6), (180, 68, 1.9), (50, 34, 1.0), (62, 24, 0.85), (90, 42, 1.3)]) + c.HIGH
LEAN = [(0, 36, 26, 0.8)]
WAVES = [(90, 4.4, 0.10, 0.6), (70, 3.1, 0.06, 2.0)]
RISE = c.RISE + [(0, 30, 1.3)]
OVER = c.both([(0, 30, 0, .80, .60), (12, 38, .12, .72, .68), (0, 48, 0, .55, .83), (25, 50, .20, .30, .93), (0, 70, 0, .15, .98), (0, 88, 0, -.05, 1), (42, 40, .10, -.02, .99),
               (60, 50, .10, -.25, .95), (90, 60, .05, -.40, .90), (180, 75, 0, -.25, .95)]) + c.DOWN
LONG = c.both([(0, 32, 8.5), (0, 60, 8.0), (30, 52, 7.0), (0, 88, 7.0), (45, 35, 5.0)]) + c.LONG
GLOSS = dict(spec=0.27, rough=0.42)
SEED = 3
LOCKS, STRANDS = recipe(part=None, front=dict(roots=[edge(0.5, -37, 37, 24)]), loose=dict(level=(1.0, 1.1), free=0.2, stray=0.6, roots=[crown(2.6, -30, 30)]),
                        temples=dict(roots=[edge(0.8, 37, 68, -20, high=46), edge(0.8, -68, -37, -20, high=46)]))
