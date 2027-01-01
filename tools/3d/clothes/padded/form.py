"""The padded suit of about 1980 to 2004: a wide, nearly level shoulder past the natural one, an easy chest, sides that hang almost
straight, a long skirt, buttoned low. Only the numbers that differ stand here; form.py says what they are."""
import numpy as np

from run import like

TIP = np.array([22.9, 144.1, -1.7])
FRONT = np.array([(17.65, 125.9, -7.1), (18.1, 129.6, -9.9), (19.35, 134.2, -10.6), (20.95, 138.9, -9.0), (22.25, 142.4, -5.3), TIP])
BACK = np.array([(18.35, 125.9, 4.2), (18.95, 129.9, 7.3), (20.1, 134.8, 8.2), (21.5, 139.5, 6.8), (22.5, 142.7, 3.1), TIP])
like(globals(),
     #                  y     a     zs     f      b    nf   nb
     SECTION=np.array([(68.0, 19.7, -0.6, -15.6, 12.9, 2.25, 2.35),
                       (80.0, 19.4, -0.6, -16.1, 12.9, 2.25, 2.35),
                       (88.0, 18.9, -0.8, -16.6, 12.4, 2.20, 2.35),
                       (94.0, 18.3, -1.5, -17.0, 11.1, 2.15, 2.30),
                       (100.0, 17.5, -2.3, -17.4, 9.7, 2.12, 2.28),
                       (106.0, 17.0, -2.8, -17.7, 8.7, 2.12, 2.28),
                       (112.0, 17.1, -2.8, -17.9, 8.4, 2.15, 2.36),
                       (118.0, 17.5, -2.4, -17.8, 8.7, 2.22, 2.55),
                       (125.0, 17.95, -1.5, -17.2, 8.8, 2.35, 2.75),
                       (130.0, 18.35, -0.8, -16.3, 8.8, 2.50, 2.90)]),
     TIP=TIP, ARMHOLE_FRONT=FRONT, ARMHOLE_BACK=BACK,
     ARMHOLE_LOW=np.array([FRONT[0], (17.8, 124.7, -4.1), (18.0, 124.5, -1.3), (18.2, 124.8, 1.7), BACK[0]]),
     CHEST_X=lambda x: 1.06 * x, BACK_X=lambda x: 1.06 * x,
     BREAK_Y=103.6, BUTTON_Y=101.4, HEM_Y=68.4,
     SWING=(0.158, 0.0002), CORNER=8.5,
     CAP=np.array([(24.9, 142.0, -1.6), (23.95, 139.8, -6.8), (22.0, 134.1, -10.0), (19.75, 127.6, -8.7), (17.7, 122.4, -1.2),
                   (19.55, 127.4, 6.7), (22.0, 134.1, 8.6), (24.05, 139.8, 5.1)]),
     SLEEVE=[((22.5, 122.0, 0.4), 6.25, 7.05, (-0.12, 1, 0.02)),
             ((24.1, 115.0, 1.3), 6.05, 6.60, (-0.15, 1, 0.0)),
             ((25.4, 107.5, 0.8), 5.60, 6.20, (-0.12, 1, 0.15)),
             ((26.4, 99.0, -2.2), 5.15, 5.80, (-0.08, 1, 0.33)),
             ((27.03, 89.78, -5.55), 4.70, 5.35, (-0.07, 1, 0.36))])
SOON = 1.6, 2.2                              # the roll leaves the front's edge faster than a straight line: by so many cm, most of it over so many above the break


def roll_x(y):
    """x of the lapel's roll line. Straight from edge to neck the two lines would cross 9 cm above the button; on a man they do so a hand's
    breadth lower, because the lapel rolls over the button: the opening is that much longer."""
    up = np.clip(np.asarray(y, float) - BREAK_Y, 0, NECK[1] - BREAK_Y)
    start = EDGE_X + SOON[0]
    return start + (7.3 - start) * (up / (NECK[1] - BREAK_Y)) ** 0.87 - SOON[0] * np.exp(-up / SOON[1])
