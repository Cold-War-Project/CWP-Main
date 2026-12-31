"""The cut of the woman's suit jacket, about 1946 to 1960: natural shoulders with a light pad, the chest shaped by darts over the bust,
a close waist, a peplum that flares softly over the hip, four buttons. It closes high, over the bust, and leaves an opening that a
blouse's collar or a bow fills: with a man's deep one the neck looked as if a tie were missing. The common form.py with her numbers;
new are the bust and the front edge, which stays closed down to the lowest of the four buttons.

A woman's jacket closes right over left. Everything here is cut the other way round, as the man's, and export.py turns the finished
suit over: `front_l`, the front that lies on top, is on her right.
"""
import numpy as np

from hers import hers

LINE_Y = 117.5                                                       # the level where chest and back go over into the part below the arms
TIP = np.array([17.9, 132.6, -1.2])
FRONT = np.array([(15.0, 117.7, -6.2), (14.75, 121.0, -8.2), (15.0, 124.6, -8.0), (15.9, 128.1, -6.3), (17.2, 131.0, -3.8), TIP])
BACK = np.array([(15.9, 117.1, 3.5), (15.75, 120.4, 5.9), (16.15, 124.2, 6.4), (16.9, 128.1, 5.2), (17.75, 131.0, 2.2), TIP])
NAPE = [(6.3, 136.75, 1.6), (4.9, 136.4, 3.4), (2.6, 136.0, 4.5), (0, 135.8, 4.9)]        # the neck seam from the neck point round to the centre back
BUTTONS = 116.4, 110.4, 104.3, 98.2
hers(globals(),
     swap=[("(5.2, 146.9, 3.7), (0, 146.1, 5.3)\n        ctl[0", "NAPE[1], NAPE[3]\n        ctl[0"),
           ("curve([NECK, (7.1, 147.25, 1.7), (5.2, 146.9, 3.7), (2.7, 146.35, 4.9), (0, 146.1, 5.3)], nn + 1)", "curve([NECK, *NAPE], nn + 1)"),
           ("yr = np.linspace(125.0, 146.1, R)", "yr = np.linspace(LINE_Y, NAPE[3][1], R)"),
           ("np.linspace(125.0,", "np.linspace(LINE_Y,"), ("low_hole[-1, 1], 125.0,", "low_hole[-1, 1], LINE_Y,"), ("roll_x(125.0)", "roll_x(LINE_Y)"),
           ("[EDGE_X, 7.3]", "[EDGE_X, 6.3]"),
           ("np.array([0.25, 0.3, 0.15])", "np.array([0.30, 0.0, -0.35])")],      # the shoulder's line dips beside the neck and rounds over the pad
     #                  y     a     zs     f      b    nf   nb
     SECTION=np.array([(74.0, 20.9, -0.3, -15.9, 13.3, 2.30, 2.30),
                       (80.0, 20.2, -0.4, -15.5, 12.9, 2.30, 2.30),
                       (86.0, 18.9, -0.9, -15.1, 11.9, 2.25, 2.30),
                       (91.0, 17.1, -1.8, -14.7, 10.0, 2.20, 2.30),
                       (96.0, 15.0, -3.0, -14.4, 7.5, 2.15, 2.20),
                       (100.0, 13.5, -4.2, -14.2, 5.5, 2.10, 2.20),
                       (103.5, 12.8, -4.8, -14.2, 4.4, 2.10, 2.20),
                       (108.0, 13.2, -4.8, -14.8, 4.5, 2.15, 2.30),
                       (112.0, 14.1, -4.4, -15.7, 5.3, 2.25, 2.45),
                       (117.0, 15.0, -3.6, -16.7, 6.5, 2.40, 2.65),
                       (122.0, 15.4, -2.4, -15.4, 7.0, 2.50, 2.80)]),
     NECK=np.array([7.0, 136.9, -0.5]), TIP=TIP, EDGE_X=-1.8, BREAK_Y=118.0, BUTTON_Y=BUTTONS[0], HEM_Y=79.0, SWING=(0.150, 0.0045), CORNER=8.0,
     ARMHOLE_FRONT=FRONT, ARMHOLE_BACK=BACK,
     ARMHOLE_LOW=np.array([FRONT[0], (15.3, 116.4, -3.6), (15.6, 116.0, -1.0), (15.8, 116.1, 1.5), BACK[0]]),
     CHEST_X=np.array([1.5, 4.0, 7.5, 11.0, 13.5, 15.5, 17.5]), CHEST_Y=np.array([117.5, 121.0, 125.0, 129.0, 132.5]),
     CHEST_Z=np.array([(-16.6, -16.7, -16.6, -14.6, -11.6, -6.5, -2.0),
                       (-15.4, -15.7, -15.6, -13.8, -11.2, -7.6, -4.0),
                       (-13.4, -13.5, -13.1, -11.8, -10.0, -7.6, -5.0),
                       (-11.3, -11.2, -10.4, -9.2, -8.0, -6.4, -4.6),
                       (-9.4, -9.0, -7.8, -6.4, -5.3, -4.2, -2.6)]),
     BACK_X=np.array([0.0, 4.0, 8.0, 11.0, 13.5, 16.0, 18.0]), BACK_Y=np.array([117.5, 121.0, 125.0, 129.0, 132.5]),
     BACK_Z=np.array([(6.4, 6.8, 7.0, 6.6, 5.3, 2.6, -1.0),
                      (6.8, 7.3, 7.6, 7.3, 6.7, 5.5, 3.8),
                      (6.7, 7.3, 7.8, 7.6, 7.1, 6.3, 5.2),
                      (6.2, 6.8, 7.2, 6.9, 6.3, 5.3, 4.0),
                      (5.7, 6.1, 6.1, 5.4, 4.5, 3.0, 1.2)]),
     CAP=np.array([(19.8, 130.2, -1.2), (18.9, 128.7, -5.2), (17.2, 124.9, -7.6), (15.9, 119.6, -6.9), (14.9, 113.8, -1.0),
                   (16.5, 118.0, 5.4), (18.1, 123.6, 6.7), (19.3, 128.2, 3.9)]),
     SLEEVE=[((19.4, 113.0, 0.8), 5.05, 5.45, (-0.15, 1, 0.0)),
             ((21.1, 106.3, 1.5), 4.80, 5.10, (-0.17, 1, 0.0)),
             ((22.6, 99.4, 0.5), 4.40, 4.75, (-0.14, 1, 0.15)),
             ((23.9, 91.4, -2.2), 3.95, 4.35, (-0.10, 1, 0.33)),
             ((24.7, 83.9, -4.9), 3.60, 4.10, (-0.08, 1, 0.34))])

BUST = dict(at=(7.7, 116.4), much=1.15, wide=4.3, above=6.5, below=5.2)      # the bust under the cloth: where, how far forward, how it runs out
_level = section


def section(y, q):
    """The level section with the bust in front."""
    p = _level(y, q)
    x, h = np.abs(p[..., 0]), p[..., 1] - BUST["at"][1]
    tall = np.where(h > 0, BUST["above"], BUST["below"])
    p[..., 2] -= BUST["much"] * np.exp(-((x - BUST["at"][0]) / BUST["wide"]) ** 2 - (h / tall) ** 2) * (np.abs(np.asarray(q)) <= 1)
    return p


def swing(y):
    """How far the fronts part below the lowest button."""
    d = np.clip(BUTTONS[-1] - 0.8 - np.asarray(y, float), 0, None)
    return SWING[0] * d * d / (d + 1.2) + SWING[1] * np.clip(d - 10, 0, None) ** 2
