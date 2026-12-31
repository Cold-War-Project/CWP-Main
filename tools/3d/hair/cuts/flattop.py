"""Flattop: hair on top stands and is cut to a level plane with slightly rounded corners; sides very short, fading to the skin."""
from cuts import common as c
from cuts import standing as s

NAME = "cwp_male_hair_flattop_01"
LINE, RIGHT, UNEVEN, PART = s.LINE, None, 0.05, None
CAP, ROWS, FRINGE, OVER = s.CAP, s.ROWS, s.FRINGE, s.UP
MESH, SHARE = 0.125, 0.93
PLANE = (58.55, -0.08, 0.9, 0.07)
LEAN = [(0, 36, 36, 3.2), (40, 40, 28, 1.6), (-40, 40, 28, 1.6)]
HIGH = c.both([(0, 40, 6), (30, 42, 6), (0, 65, 5), (0, 88, 4), (55, 55, 4), (90, 62, 4), (180, 70, 3), (180, 55, 1.6), (48, 28, 0.7), (60, 30, 0.7), (90, 42, 1.3), (90, 28, 0.6), (90, 10, 0.4), (60, 5, 0.3),
               (72, -16, 0.2), (130, 45, 1.2), (130, 25, 0.6), (130, 0, 0.35), (180, 35, 0.8), (180, 10, 0.4), (180, -30, 0.2), (130, -30, 0.2)])
RISE = c.both([(0, 40, 0.7), (30, 40, 0.8), (50, 15, 1.2), (95, -5, 1.5), (180, -40, 3), (180, 60, 1.0)])
LONG = [(0, 40, 3.0), (180, 0, 2.0)]
STUB = c.both([(0, 38, 1.3), (30, 38, 1.2), (0, 62, 0.35), (0, 88, 0.35), (90, 60, 0.45), (90, 30, 0.6), (90, 0, 0.45), (180, 60, 0.5), (180, 10, 0.55), (180, -30, 0.4)])
HAIRS, FINE, DEPTH, GROUND, SEED = 42000, 0.62, 0.02, 0.40, 21
GLOSS = dict(spec=0.10, rough=0.62, light=1.48)
STRANDS = dict(stand=dict(count=60, bend=0.02, point=0.12, ends=0.10, clump=0.35, tufts=7, shine=0.0, root=0.35, open=0.20, tail=-0.10, gap=0.35, thick=0.95))
LOCKS = [dict(name="front", row="stand", stand=1, wide=1.0, over=(0.0, 0.14), seg=2, yaw=14, splay=0.05, roots=[s.crest(0.34), s.crest(0.5)]),
         dict(name="top", row="stand", stand=1, wide=0.9, over=(0.0, 0.08), seg=1, yaw=60, splay=0.07, foot=0.35, roots=[s.standing(0.85, lambda f, d: s.above(0.6)(f, d) & (s.angles(d)[1] > 48))])]
