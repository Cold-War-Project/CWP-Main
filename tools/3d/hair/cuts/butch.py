"""Butch: a few millimetres everywhere, one even dark cap on the skull with a clean front line; sides thinning to the skin."""
from cuts import common as c
from cuts import standing as s

NAME = "cwp_male_hair_butch_01"
LINE, RIGHT, UNEVEN, PART = s.LINE, None, 0.05, None
CAP, ROWS, FRINGE, OVER = s.CAP, s.ROWS, s.FRINGE, s.UP
MESH, SHARE = 0.145, 0.80
HIGH = c.both([(0, 40, 0.55), (0, 88, 0.55), (90, 60, 0.5), (180, 60, 0.5), (90, 30, 0.4), (90, 8, 0.28), (60, 5, 0.24), (72, -16, 0.18), (180, 20, 0.36), (180, -30, 0.18), (130, -25, 0.2)])
RISE = c.both([(0, 40, 0.7), (50, 15, 1.2), (95, -5, 1.5), (180, -40, 3)])
LONG = [(0, 40, 2.0), (180, 0, 2.0)]
STUB = [(0, 40, 0.5), (0, 88, 0.42), (90, 30, 0.42), (-90, 30, 0.42), (180, 0, 0.42)]
STRAY = 20
HAIRS, FINE, DEPTH, GROUND, SEED = 46000, 0.60, 0.0, 0.40, 23
GLOSS = dict(spec=0.10, rough=0.62, light=1.48)
STRANDS = dict(stand=dict(count=26, bend=0.02, point=0.2, ends=0.5, clump=0.2, tufts=6, shine=0.0, root=0.2, tail=0.0, gap=0.1, thick=0.8))
LOCKS = [dict(name="fuzz", row="stand", stand=1, wide=0.8, over=(0.0, 0.08), seg=1, yaw=60, splay=0.25, foot=0.2, roots=[s.standing(0.75, s.above(0.42)), s.crest(0.5)])]
