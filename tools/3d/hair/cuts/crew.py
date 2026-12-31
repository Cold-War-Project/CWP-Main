"""Crew cut: short all over, longer towards the front and brushed up there, round corners; sides thinning to the skin."""
from cuts import common as c
from cuts import standing as s

NAME = "cwp_male_hair_crew_01"
LINE, RIGHT, UNEVEN, PART = s.LINE, None, 0.07, None
CAP, ROWS, FRINGE, OVER = s.CAP, s.ROWS, s.FRINGE, s.UP
MESH, SHARE = 0.135, 0.85
LEAN = [(0, 38, 38, 1.7)]
HIGH = c.both([(0, 40, 3.0), (25, 42, 2.7), (38, 40, 1.7), (0, 60, 2.1), (0, 88, 1.15), (55, 55, 1.2), (90, 62, 0.95), (180, 70, 0.95), (180, 50, 0.8), (48, 28, 0.5), (60, 30, 0.5), (90, 42, 0.6), (90, 28, 0.45),
               (90, 10, 0.35), (60, 5, 0.28), (72, -16, 0.2), (130, 45, 0.7), (130, 25, 0.5), (130, 0, 0.32), (180, 35, 0.65), (180, 10, 0.38), (180, -30, 0.2), (130, -30, 0.2)])
RISE = c.both([(0, 40, 0.9), (30, 40, 1.0), (50, 15, 1.2), (95, -5, 1.5), (180, -40, 3), (180, 60, 1.0)])
LONG = [(0, 40, 2.5), (180, 0, 2.0)]
STUB = c.both([(0, 38, 1.3), (30, 38, 1.1), (0, 62, 0.8), (0, 88, 0.65), (90, 60, 0.6), (90, 30, 0.6), (90, 0, 0.45), (180, 60, 0.6), (180, 10, 0.55), (180, -30, 0.4)])
HAIRS, FINE, DEPTH, GROUND, SEED = 40000, 0.62, 0.02, 0.40, 22
GLOSS = dict(spec=0.10, rough=0.62, light=1.48)
STRANDS = dict(stand=dict(count=48, bend=0.03, point=0.30, ends=0.5, clump=0.5, tufts=5, shine=0.0, root=0.35, open=0.20, tail=-0.05, gap=0.35, thick=0.95))
LOCKS = [dict(name="front", row="stand", stand=1, wide=0.95, over=(-0.1, 0.30), seg=2, yaw=18, splay=0.10, roots=[s.crest(0.42), s.crest(0.6)]),
         dict(name="top", row="stand", stand=1, wide=0.8, over=(0.0, 0.16), seg=1, yaw=60, splay=0.12, foot=0.35, roots=[s.standing(0.72, s.above(0.8))])]
