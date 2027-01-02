"""The three-piece suit, about 1946 to 1955 and on older men again in the 1970s: a single-breasted jacket worn open over its buttoned waistcoat,
a natural, lightly padded shoulder, an easy waist, a notched lapel of middling width. Only what differs from the two-button suit's jacket stands
here; the common form.py says what the numbers are. The jacket has to hang over a waistcoat: it is cut a little deeper in front and wider at the side."""
import numpy as np

from run import like

like(globals(),
     #                  y     a     zs     f      b    nf   nb
     SECTION=np.array([(69.0, 20.2, -0.6, -16.3, 12.8, 2.35, 2.35),
                       (80.0, 19.8, -0.6, -16.9, 12.9, 2.35, 2.35),
                       (88.0, 18.9, -0.8, -17.4, 12.2, 2.30, 2.35),
                       (94.0, 17.9, -1.6, -17.8, 10.7, 2.28, 2.30),
                       (100.0, 17.0, -2.4, -18.1, 8.9, 2.26, 2.25),
                       (106.0, 16.5, -2.9, -18.3, 7.7, 2.24, 2.25),
                       (112.0, 16.5, -2.9, -18.4, 7.5, 2.26, 2.35),
                       (118.0, 16.9, -2.4, -18.2, 8.0, 2.30, 2.55),
                       (125.0, 17.3, -1.6, -17.4, 8.2, 2.40, 2.75),
                       (130.0, 17.6, -0.8, -16.4, 8.3, 2.52, 2.90)]),
     EDGE_X=5.8, BREAK_Y=107.6, BUTTON_Y=105.6, HEM_Y=70.4,
     SWING=(0.030, 0.0007), CORNER=7.0,
     SLEEVE=[((21.95, 122.0, 0.4), 6.05, 6.75, (-0.13, 1, 0.02)),
             ((23.65, 115.0, 1.3), 5.80, 6.25, (-0.17, 1, 0.0)),
             ((25.05, 107.5, 0.8), 5.30, 5.85, (-0.14, 1, 0.15)),
             ((26.15, 99.0, -2.2), 4.85, 5.45, (-0.09, 1, 0.33)),
             ((26.9, 90.35, -5.4), 4.45, 5.10, (-0.08, 1, 0.36))])

BUTTONS = (1.9, BUTTON_Y), (1.9, BUTTON_Y - 10.6)                    # the jacket's own: on the right front, so far inside its edge, and how high. Both open


def roll_x(y):
    """x of the lapel's roll line. Of an open jacket it runs almost straight down, a little nearer to the throat than to the edge."""
    up = np.clip((np.asarray(y, float) - BREAK_Y) / (NECK[1] - BREAK_Y), 0, 1)
    return EDGE_X + (7.3 - EDGE_X) * up ** 0.8


def border(y):
    """x of a front's border at any height: the edge, above the break the fold of the lapel."""
    y = np.asarray(y, float)
    return np.where(y > BREAK_Y, roll_x(y), edge_x(np.minimum(y, BREAK_Y)))
