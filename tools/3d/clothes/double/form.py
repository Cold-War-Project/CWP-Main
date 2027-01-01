"""The double-breasted suit, about 1946 to 1958 and again about 1980 to 1992: six buttons, two rows to fasten, the left front 16 cm over the
right one; a padded, fairly broad shoulder, a full chest and a close waist, and an edge that hangs straight down to a square hem. Only what
differs from the two-button suit's jacket stands here; the common form.py says what the numbers are."""
import numpy as np

from garment import common

TIP = np.array([22.4, 143.85, -1.7])
FRONT = np.array([(17.4, 126.05, -7.05), (17.82, 129.65, -9.8), (19.0, 134.15, -10.5), (20.55, 138.75, -8.9), (21.8, 142.2, -5.25), TIP])
BACK = np.array([(18.1, 126.05, 4.1), (18.68, 129.95, 7.15), (19.77, 134.75, 8.0), (21.1, 139.35, 6.65), (22.05, 142.5, 3.05), TIP])
common(globals(),
       #                  y     a     zs     f      b    nf   nb
       SECTION=np.array([(68.0, 19.9, -0.6, -15.5, 12.9, 2.30, 2.35),
                         (80.0, 19.7, -0.6, -16.0, 12.9, 2.30, 2.35),
                         (88.0, 18.8, -0.8, -16.5, 12.2, 2.25, 2.35),
                         (94.0, 17.5, -1.6, -16.9, 10.7, 2.22, 2.30),
                         (100.0, 16.1, -2.6, -17.2, 8.8, 2.20, 2.25),
                         (106.0, 15.3, -3.2, -17.4, 7.4, 2.18, 2.25),
                         (112.0, 15.7, -3.1, -17.6, 7.3, 2.20, 2.35),
                         (118.0, 16.8, -2.5, -17.6, 8.1, 2.24, 2.55),
                         (125.0, 17.7, -1.6, -17.0, 8.4, 2.35, 2.75),
                         (130.0, 18.1, -0.8, -16.1, 8.5, 2.50, 2.90)]),
       TIP=TIP, ARMHOLE_FRONT=FRONT, ARMHOLE_BACK=BACK,
       ARMHOLE_LOW=np.array([FRONT[0], (17.55, 124.85, -4.1), (17.75, 124.65, -1.3), (17.95, 124.95, 1.65), BACK[0]]),
       CHEST_X=lambda x: 1.04 * x, BACK_X=lambda x: 1.04 * x,
       EDGE_X=-8.2, BREAK_Y=108.4, BUTTON_Y=107.0, HEM_Y=69.6, CORNER=0.4,
       CAP=np.array([(24.4, 141.8, -1.6), (23.45, 139.65, -6.8), (21.55, 134.05, -9.95), (19.4, 127.65, -8.6), (17.45, 122.5, -1.2),
                     (19.2, 127.45, 6.6), (21.55, 134.05, 8.45), (23.55, 139.65, 5.05)]),
       SLEEVE=[((22.15, 122.0, 0.4), 6.05, 6.75, (-0.12, 1, 0.02)),
               ((23.8, 115.0, 1.3), 5.80, 6.25, (-0.16, 1, 0.0)),
               ((25.15, 107.5, 0.8), 5.30, 5.85, (-0.13, 1, 0.15)),
               ((26.2, 99.0, -2.2), 4.85, 5.45, (-0.09, 1, 0.33)),
               ((26.95, 90.3, -5.45), 4.45, 5.10, (-0.08, 1, 0.36))],
       # the fronts reach 6 cm further round: as many columns more as keep the cells as wide as on the other suits
       lines=[("self.nf, self.ns, self.nn = int(26 * k), int(20 * k), int(14 * k)", "self.nf, self.ns, self.nn = int(34 * k), int(20 * k), int(14 * k)")])

BUTTONS = {"top": (10.2, 117.8), "fast": (6.4, BUTTON_Y), "low": (6.4, 96.2)}      # noqa: F821  how far from the middle on both sides, and how high: the top pair is for show
SOON = 1.5, 2.4                                                      # the roll leaves the edge faster than a straight line: by so many cm, most of it over so many above the break


def roll_x(y):
    """x of the lapel's roll line at height y. It rolls over the button: so the two lines cross a hand's breadth below the knot, at 126."""
    up = np.clip(np.asarray(y, float) - BREAK_Y, 0, NECK[1] - BREAK_Y)      # noqa: F821
    start = EDGE_X + SOON[0]                                         # noqa: F821
    return start + (7.3 - start) * (up / (NECK[1] - BREAK_Y)) ** 0.90 - SOON[0] * np.exp(-up / SOON[1])      # noqa: F821


def swing(y):
    """The edge hangs straight down; below the last button it gives way by next to nothing."""
    d = np.clip(BUTTONS["low"][1] - 0.6 - np.asarray(y, float), 0, None)
    return 0.012 * d * d / (d + 4.0)


def border(y):
    """x of a front's border at any height: the edge, above the break the fold of the lapel."""
    y = np.asarray(y, float)
    return np.where(y > BREAK_Y, roll_x(y), edge_x(np.minimum(y, BREAK_Y)))      # noqa: F821


def covered(x, y):
    """How far (cm) a place on one front, x counted from the middle towards its own side, lies inside the other front's border: where this is
    more than 0 the two fronts lie one over the other."""
    return -np.asarray(x, float) - border(y)
