"""Hollywood: long hair without a parting, broad waves combed back all over, full sides that meet at a full nape."""
from cuts import common as c
from cuts import duck
from kinds import crown, edge, recipe, top
from locks import scatter

NAME = "cwp_male_hair_hollywood_01"
LINE = [(0, 34), (10, 34.5), (20, 37), (28, 39.5), (35, 39), (40, 33), (43, 25), (45, 16), (48, 7), (52, 0), (57, -7), (62, -14), (66, -22), (70, -26), (76, -26), (80, -19), (83, -11), (89, -6), (98, -6), (108, -10), (115, -17),
        (119, -26), (123, -35), (130, -43), (142, -47), (160, -48), (180, -48)]
RIGHT, UNEVEN, PART = None, 0.09, None
HIGH = c.both([(0, 40, 3.0), (18, 42, 3.0), (32, 46, 2.7), (0, 56, 3.0), (30, 60, 2.8), (0, 88, 2.7), (90, 66, 2.7), (180, 68, 2.7)] + [(a, e, h * 1.3 + (0.25 if e < 0 and a > 120 else 0)) for a, e, h in duck.FULL if a >= 0])
LEAN = [(0, 36, 30, 0.8)]
WAVES = [(6, 5.0, 0.25, 1.2)]
WAVES_FROM = 0.7
CURL = [(6, 5.0, 32, 0.4)]
RISE = c.RISE + [(0, 36, 1.4)]
OVER = c.both([(0, 36, -.05, .78, .62), (14, 40, .10, .72, .68), (0, 52, 0, .45, .89), (28, 50, .15, .30, .94), (0, 70, 0, .15, .98), (0, 88, 0, -.05, 1), (45, 42, .08, .05, .99), (90, 62, .02, -.20, .97), (180, 75, 0, -.25, .95)]) + duck.SWEEP
LONG = c.both([(0, 38, 9.0), (0, 60, 8.0), (30, 52, 8.0), (0, 88, 7.0), (180, 65, 6.0)]) + duck.LONG
GLOSS = dict(spec=0.27, rough=0.42)
DEPTH, GROUND = 0.15, 0.46         # the ground between the locks is nearly as light as they are
SEED = 36
TONES, HAT = duck.TONES, duck.HAT
LOCKS, STRANDS = recipe(part=None, strands=duck.STRANDS, short=None, under=None, over=dict(row="long", wide=1.6, cols=1, seg=8, calm=1, thin=0.75, tuck=0.45, level=(0.9, 1.03), roots=[lambda f, r: scatter(f, 1.75, top, r)]), front=dict(seg=8, roots=[edge(0.48, -40, 40, 22, (0.0, 0.3))]), loose=dict(level=(1.0, 1.1), free=0.25, stray=0.7, roots=[crown(2.6, -35, 35)]), sides=duck.sleek(1.8, wide=1.6, seg=7, calm=1, long=1.2, thin=0.8, tuck=0.45))
