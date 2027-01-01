"""The western officer's tunic, about 1946 to 1990: single-breasted, closed with four buttons, open collar with notched lapels,
close at the waist, with a short straight skirt. Only what differs from the suit's jacket stands here; form.py says what it is."""
import numpy as np

from base import common

BUTTONS = 118.6, 109.3, 100.0, 90.7                                  # heights of the front buttons, all closed
DART = (8.1, 111.5), (8.4, 106.0), (8.8, 100.0), (9.2, 96.0), (9.6, 92.5)      # its seam, from the breast pocket over the waist into the lower one
common(globals(),
       #                  y     a     zs     f      b    nf   nb
       SECTION=np.array([(69.0, 19.3, -0.6, -15.2, 12.7, 2.30, 2.65),      # behind it has to clear the seat of the trousers
                         (80.0, 18.9, -0.6, -15.8, 12.7, 2.30, 2.65),
                         (88.0, 17.8, -0.8, -16.2, 12.1, 2.25, 2.50),
                         (94.0, 16.9, -1.5, -16.45, 11.1, 2.20, 2.40),
                         (100.0, 16.1, -2.3, -16.65, 9.8, 2.15, 2.32),
                         (106.0, 15.7, -2.8, -16.85, 8.7, 2.12, 2.32),
                         (112.0, 15.8, -2.9, -17.2, 8.2, 2.15, 2.40),
                         (118.0, 16.5, -2.4, -17.45, 8.2, 2.22, 2.55),
                         (125.0, 17.2, -1.6, -16.8, 8.2, 2.35, 2.75),
                         (130.0, 17.6, -0.8, -15.9, 8.3, 2.50, 2.90)]),
       EDGE_X=-2.1, BREAK_Y=120.6, BUTTON_Y=BUTTONS[1], HEM_Y=71.0, CORNER=1.6)


def swing(y):
    """The fronts hang closed; below the last button they part by hardly anything."""
    d = np.clip(BUTTONS[-1] - 0.6 - np.asarray(y, float), 0, None)
    return 0.030 * d * d / (d + 4.0)


def edge_x(y):
    """x of the front edge below the break: straight down, its corner hardly rounded."""
    y, r = np.asarray(y, float), CORNER                              # noqa: F821
    k = np.clip(y - HEM_Y, 0, r)                                     # noqa: F821
    return EDGE_X + swing(y) + 0.92 * (r - np.sqrt(r * r - (r - k) ** 2))      # noqa: F821
