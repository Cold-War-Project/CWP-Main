"""Forward-combed boogie: the top swept forwards and across to the brow, the sides combed back over the ears."""
from cuts import common as c
from cuts import duck
from kinds import recipe, top
from locks import scatter
from skull import angles

NAME = "cwp_male_hair_forward_boogie_01"
LINE = [(0, 31), (12, 31), (24, 32), (33, 33), (39, 31), (43, 25), (45, 17), (48, 9)] + c.EAR
RIGHT, UNEVEN, PART = None, 0.07, None
HIGH = [(0, 36, 1.7), (-28, 36, 1.8), (28, 36, 1.6), (0, 55, 2.2), (-35, 55, 2.2), (35, 55, 2.1), (0, 88, 2.1), (90, 65, 2.0), (-90, 65, 2.0), (180, 70, 1.9)] + [(a, e, h * 0.8) for a, e, h in duck.FULL]
RISE = c.RISE
OVER = [(0, 34, -.42, -.80, -.30), (25, 36, -.45, -.75, -.40), (-25, 36, -.40, -.85, -.20), (0, 55, -.45, -.25, -.85), (35, 55, -.45, -.10, -.88), (-35, 55, -.30, -.50, -.80), (0, 78, -.50, 0, -.86), (60, 68, -.50, .25, -.75),
        (-60, 68, -.35, -.35, -.80), (180, 78, -.40, .10, -.90), (180, 58, 0, -.60, .75)] + duck.SWEEP
LONG = [(0, 40, 5.5), (0, 60, 7.0), (0, 88, 8.0), (180, 70, 6.0)] + duck.LONG
GLOSS = dict(spec=0.27, rough=0.42)
DEPTH, GROUND = 0.15, 0.46         # the ground between the locks is nearly as light as they are
SEED = 32
TONES, HAT = duck.TONES, duck.HAT


def brow(lo, hi):
    """Roots behind the front edge, so that the ends come forward over it."""
    return lambda f, r: scatter(f, 0.95, lambda f, d: (f.inside(d) > lo) & (f.inside(d) < hi) & (abs(angles(d)[0]) < 48) & (angles(d)[1] > 30), r)


LOCKS, STRANDS = recipe(part=None, front=dict(wide=1.4, long=0.75, seg=6, over=1.5, tuck=0.1, early=1.2, bury=0.8, level=(0.9, 1.08), roots=[brow(1.0, 4.4)]), loose=dict(level=(1.0, 1.1), free=0.15, stray=0.5, over=0.9, roots=[lambda f, r: scatter(f, 2.6, top, r)]),
                        over=dict(over=0.8), strands=duck.STRANDS, sides=duck.sleek(1.55))
