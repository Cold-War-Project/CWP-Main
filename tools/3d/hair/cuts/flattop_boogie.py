"""Flattop boogie: a short level top that stands, over long glossy sides combed back to meet behind."""
from cuts import common as c
from cuts import duck
from cuts import standing as s
from kinds import edge, recipe
from locks import scatter
from skull import angles

NAME = "cwp_male_hair_flattop_boogie_01"
LINE, RIGHT, UNEVEN, PART = s.LINE, None, 0.06, None
MESH, SHARE = 0.17, 0.80
ROWS = dict(stand=[(176 + 56 * i, 342, 231 + 56 * i, 460) for i in range(6)])
PLANE = (58.75, -0.05, 0.45, 0.10)
LEAN = [(0, 36, 36, 3.2), (40, 40, 28, 1.6), (-40, 40, 28, 1.6)]
HIGH = c.both([(0, 40, 6), (28, 42, 6), (0, 65, 5), (0, 88, 4), (50, 58, 4), (90, 68, 4), (180, 72, 3)]) + duck.FULL
RISE = c.both([(0, 40, 0.7), (30, 40, 0.8), (50, 15, 1.6), (72, -15, 1.0), (95, -5, 1.5), (180, -40, 3), (130, -35, 2.5)])
OVER = c.both([(0, 36, 0, .80, .30), (25, 40, .10, .75, .40), (0, 60, 0, .30, -.60), (0, 88, .1, 0, -1), (180, 72, 0, -.4, .8)]) + duck.SWEEP
LONG = [(0, 45, 2.5), (0, 88, 2.0)] + duck.LONG
GLOSS = dict(spec=0.23, rough=0.46)
DEPTH, GROUND = 0.15, 0.46         # the ground between the locks is nearly as light as they are
SEED = 31
TONES, HAT = duck.TONES, duck.HAT


def flat(f, d):
    az, el = angles(d)
    return (el > 58) | ((abs(az) < 36) & (el > 33))


def side(f, d):
    return ~flat(f, d) & (f.inside(d) > 0.5) & (f.high(d) > 0.55)


LOCKS, STRANDS = recipe(part=None, over=None, under=None, front=None, loose=None, strands=duck.STRANDS, short=None, sides=duck.sleek(1.5, side),
                        temples=dict(row="long", long=1.0, seg=5, roots=[edge(0.8, 37, 68, -20), edge(0.8, -68, -37, -20)]))
STRANDS["stand"] = dict(count=60, bend=0.02, point=0.14, ends=0.16, clump=0.35, tufts=7, shine=0.0, root=0.35, open=0.20, tail=-0.10, gap=0.35, thick=0.95)
LOCKS += [dict(name="brush", row="stand", stand=1, wide=1.0, over=(0.0, 0.14), seg=2, yaw=14, splay=0.06, roots=[edge(0.36, -40, 40, 28, (0.05, 0.4)), edge(0.5, -38, 38, 28, (0.3, 0.8))]),
          dict(name="top", row="stand", stand=1, wide=0.85, over=(0.0, 0.14), seg=1, yaw=60, splay=0.08, foot=0.3, roots=[lambda f, r: scatter(f, 0.8, flat, r)])]
