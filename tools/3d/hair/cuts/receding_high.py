"""High bare forehead far back to the crown, thin fine hair combed back, fuller sides standing out over the ears."""
from cuts import common as c
from kinds import SOFT, SOFT_SIDES, SOFT_STRANDS, crown, edge, recipe

NAME = "cwp_male_hair_receding_high_01"
LINE = [(0, 60), (14, 59.5), (27, 56.5), (37, 50), (43, 41), (45.5, 30), (47, 19), (50, 9.5)] + c.EAR
RIGHT = [(0, 60), (14, 60.5), (27, 58), (37, 51.5), (43, 42), (45.5, 31), (47, 20), (50, 10)] + c.EAR
UNEVEN = 0.16
TONES = (1.02, 0.97, 1.0)
DEPTH = 0.14
FRINGE = 1.7                    # cm from the edge within which only single strands stand
PART = None
THICK = 0.8
HIGH = c.both([(0, 66, 0.55), (0, 88, 1.15), (35, 58, 0.65), (180, 68, 1.6), (50, 40, 0.8), (56, 26, 1.35), (68, 22, 1.75), (90, 40, 1.8), (90, 20, 1.75), (102, 6, 1.15), (62, 8, 0.95), (72, -4, 0.7),
               (120, 20, 1.5)]) + [h for h in c.HIGH if h[:2] not in ((60, 4), (-60, 4), (90, 16), (-90, 16), (100, -2), (-100, -2))]
WAVES = [(80, 5.0, 0.05, 0.6)]
RISE = c.RISE + [(0, 62, 3.0), (30, 56, 2.6), (-30, 56, 2.6), (45, 35, 2.4), (-45, 35, 2.4)]
OVER = c.both([(0, 62, -.15, .25, .96), (0, 88, -.10, -.05, 1), (30, 56, .10, .10, .98), (44, 40, .10, -.08, .98), (60, 50, .10, -.20, .96), (90, 60, .05, -.35, .92), (180, 75, 0, -.25, .95)]) + c.DOWN
LONG = c.both([(0, 62, 6.5), (0, 88, 6.5), (35, 55, 5.5), (45, 35, 5.0)]) + c.LONG
GLOSS = dict(spec=0.20, rough=0.50)
SEED = 5
LOCKS, STRANDS = recipe(part=None, sides=SOFT_SIDES, over=dict(SOFT, wide=1.05, thin=0.65, cols=1, seg=6), under=dict(SOFT, wide=1.2, thin=0.6, level=(0.72, 0.86)), front=dict(row="wisp", wide=1.3, level=(0.9, 1.3), bury=0.6, roots=[edge(0.42, -40, 40, 45, (-0.2, 1.6))]), loose=dict(level=(1.0, 1.2), free=0.15, stray=0.5, roots=[crown(2.6, -60, 60)]),
                        temples=dict(wide=1.1, roots=[edge(0.9, 38, 68, -20, (0.3, 0.9), high=49), edge(0.9, -68, -38, -20, (0.3, 0.9), high=50)]),
                        wisps=dict(long=0.8, roots=[edge(0.5, -68, 68, -20, (-0.4, 0.6))]),
                        strands={r: dict(SOFT_STRANDS, thick=0.8, root=0.08) for r in ("long", "mid", "short", "big")})
