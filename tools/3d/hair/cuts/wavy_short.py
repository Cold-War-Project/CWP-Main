"""Short tight waves over a high round forehead, full at the sides (1950s to 1980s)."""
from cuts import common as c
from kinds import crown, edge, recipe

NAME = "cwp_male_hair_wavy_short_01"
LINE = [(0, 44), (11, 43.5), (22, 42.5), (32, 39), (39, 33), (43, 25), (46, 16), (49, 8.5)] + c.EAR
RIGHT = [(0, 44), (11, 44.5), (22, 43.5), (32, 40), (39, 33.5), (43, 25), (46, 16), (49, 8.5)] + c.EAR
UNEVEN = 0.14
PART = None
THICK = 1.3
HIGH = c.both([(0, 50, 2.1), (22, 48, 2.2), (0, 68, 2.2), (0, 88, 2.1), (40, 44, 2.1), (60, 60, 2.2), (180, 68, 2.0), (54, 28, 1.7), (68, 22, 1.75), (90, 42, 2.0), (90, 20, 1.55), (62, 8, 1.0), (120, 20, 1.5)]) \
    + [h for h in c.HIGH if h[:2] not in ((60, 4), (-60, 4), (90, 16), (-90, 16))]
WAVES = [(8, 2.9, 0.20, 0.4), (-28, 3.4, 0.10, 1.4)]
CURL = [(8, 2.9, 38, 1.9), (-28, 3.4, 16, 2.9)]
TONES = (1.08, 0.88, 1.0)
WAVES_FROM = 0.5
RISE = c.both([(0, 46, 0.9), (30, 42, 0.9), (50, 15, 1.2), (72, -15, 1.0), (95, -5, 1.5), (180, -40, 3.0), (130, -35, 2.5)])
OVER = [(0, 46, -.35, .60, .72), (25, 44, .05, .50, .86), (-25, 44, -.60, .35, .72), (0, 70, -.40, .10, .90), (0, 88, -.35, 0, .93), (44, 36, .20, .10, .97), (-44, 36, -.25, .02, .97), (60, 55, .25, -.25, .93),
        (-60, 55, -.35, -.35, .87), (180, 75, 0, -.25, .95)] + c.DOWN
LONG = c.both([(0, 48, 4.6), (0, 88, 4.6), (35, 50, 4.4), (45, 35, 4.0)]) + [(a, e, min(l, 3.8)) for a, e, l in c.LONG]
GLOSS = dict(spec=0.20, rough=0.50)
SEED = 6
curl = dict(bend=0.10, clump=0.7)
LOCKS, STRANDS = recipe(part=None, over=dict(wide=1.8, level=(0.88, 1.08), tilt=0.10, seg=7, cols=1), under=dict(level=(0.7, 0.9), seg=6), sides=dict(tilt=0.10, level=(0.7, 1.06), seg=4),
                        front=dict(row="long", wide=1.3, level=(0.88, 1.06), seg=7, roots=[edge(0.55, -42, 42, 26)]), loose=dict(level=(1.0, 1.1), free=0.12, stray=0.4, roots=[crown(2.6, -60, 60)]),
                        temples=dict(roots=[edge(0.8, 40, 68, -20, high=33), edge(0.8, -68, -40, -20, high=33)]), strands=dict(long=curl, mid=curl, big=curl))
