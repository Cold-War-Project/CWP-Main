"""Long sides combed back that meet behind the head, shared by the boogies, the Hollywood and the professional contour."""
from cuts import common as c
from kinds import sides
from locks import scatter

SWEEP = c.both([(48, 30, .02, .05, 1), (50, 14, 0, -.15, 1), (62, 25, .02, .02, 1), (62, 2, 0, -.60, .80), (72, -16, 0, -1, .15), (90, 40, -.02, -.08, 1), (90, 18, 0, -.18, .98), (100, 0, 0, -.45, .90), (125, 40, -.55, -.30, .75),
                (130, 12, -.62, -.38, .66), (130, -20, -.50, -.80, .30), (155, 30, -.80, -.45, .35), (158, 5, -.75, -.65, .15), (160, -25, -.45, -.90, 0), (180, 30, 0, -1, .1), (180, 0, 0, -1, -.1), (180, -35, 0, -1, -.1)])
# full sides with a shallow groove where they meet
FULL = c.both([(50, 26, 0.95), (60, 28, 1.35), (52, 8, 0.6), (62, 2, 0.6), (72, -18, 0.35), (90, 45, 1.9), (90, 24, 1.6), (92, 6, 1.0), (102, -3, 0.6), (130, 35, 1.9), (130, 8, 1.5), (128, -18, 0.8), (150, 20, 1.6), (155, -10, 1.15), (145, -36, 0.4),
               (180, 40, 1.6), (180, 12, 1.0), (180, -12, 0.75), (180, -38, 0.35)])
LONG = c.both([(50, 26, 6.0), (60, 25, 6.5), (55, 5, 3.6), (72, -16, 1.8), (90, 25, 6.5), (95, 5, 5.0), (130, 20, 5.0), (130, -20, 3.0), (180, 15, 4.0), (180, -20, 2.8), (180, -38, 1.8)])


def sleek(gap=1.6, where=sides, **change):
    """Long locks lying close in the direction of the comb, little lighter or darker than their neighbours."""
    return {**dict(row="long", wide=1.30, long=1.25, seg=5, round=0.18, tilt=0.03, thin=0.6, tuck=0.25, level=(0.93, 1.03), roots=[lambda f, r: scatter(f, gap, where, r)]), **change}


STRANDS = dict(long=dict(gap=0.08, tail=0.10, root=0.10, clump=0.35, bend=0.03, ends=0.6, point=0.85), big=dict(root=0.28, open=0.06))
TONES = (1.03, 0.96, 1.0)
HAT = [(-36, 0.9), (-22, 0.5), (-10, 0.36), (0, 0.28), (10, 0.22), (22, 0.16), (90, 0.10)]      # the full nape too goes flat under a low hat
