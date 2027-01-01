"""The jacket of the safari suit, about 1965 to 1990: light, unlined and straight, closed with four buttons up to a short open V, worn without a
tie. At the break the front edge turns into the neck line, where the collar is sewn on; that runs up the V, beside the neck to the shoulder seam
and round behind. Only what differs from the suit's jacket stands here; the common form.py says what the numbers are."""
import numpy as np

from garment import common

BUTTONS = 132.6, 121.3, 110.0, 98.7                                  # heights of the front buttons
common(globals(),
       #                  y     a     zs     f      b    nf   nb
       SECTION=np.array([(69.0, 19.9, -0.6, -15.8, 12.9, 2.32, 2.45),
                         (80.0, 19.7, -0.6, -16.2, 12.9, 2.32, 2.45),
                         (88.0, 19.1, -0.8, -16.6, 12.2, 2.30, 2.42),
                         (94.0, 18.3, -1.2, -16.9, 11.1, 2.27, 2.38),
                         (100.0, 17.5, -1.8, -17.1, 9.8, 2.24, 2.36),
                         (106.0, 17.0, -2.2, -17.25, 8.8, 2.22, 2.36),
                         (112.0, 16.9, -2.4, -17.4, 8.4, 2.22, 2.42),
                         (118.0, 17.1, -2.2, -17.4, 8.4, 2.25, 2.55),
                         (125.0, 17.4, -1.6, -16.8, 8.3, 2.35, 2.75),
                         (130.0, 17.8, -0.8, -15.9, 8.3, 2.50, 2.90)]),
       NECK=np.array([7.6, 147.55, -0.6]),
       BREAK_Y=136.2, BUTTON_Y=BUTTONS[2], HEM_Y=72.4, CORNER=0.35,
       # The shoulder's top is a little lower than the suits' and hardly built up: no padding. The armhole beside it and the sleeve's head go down with
       # it: where they kept their height, the head of a crossed arm stood up beside the shoulder like an ear.
       TIP=np.array([21.05, 142.4, -1.7]),
       ARMHOLE_FRONT=np.array([(16.95, 126.1, -7.0), (17.35, 129.6, -9.7), (18.45, 133.9, -10.4), (19.7, 138.0, -8.8), (20.7, 140.9, -5.2), (21.05, 142.4, -1.7)]),
       ARMHOLE_BACK=np.array([(17.65, 126.1, 4.0), (18.2, 129.9, 7.0), (19.2, 134.5, 7.8), (20.2, 138.6, 6.5), (20.85, 141.2, 3.0), (21.05, 142.4, -1.7)]),
       CAP=np.array([(23.05, 140.1, -1.6), (22.3, 138.5, -6.8), (20.8, 133.8, -9.9), (18.8, 127.6, -8.6), (17.0, 122.6, -1.2), (18.6, 127.4, 6.6), (20.8, 133.8, 8.4), (22.4, 138.5, 5.0)]),
       # no shirt cuff comes out of the sleeve: it reaches the hand by itself
       SLEEVE=lambda rings: rings[:-1] + [((27.13, 87.9, -6.35), 4.25, 4.9, (-0.08, 1, 0.36))],
       lines=[("        X[self.front] = net(ctl, s_at, t_at, np.linspace(0, 1, nf + 1), np.linspace(0, 1, nu + 1))\n",
               "        X[self.front] = closed_front(X[self.low[-1, :nf + 1]], hf, seam)\n"),
              ("ctl[-1, 5], ctl[-1, 6] = (5.2, 146.9, 3.7), (0, 146.1, 5.3)", "ctl[-1, 5], ctl[-1, 6] = NECK_BACK[2], NECK_BACK[4]"),
              ("curve([NECK, (7.1, 147.25, 1.7), (5.2, 146.9, 3.7), (2.7, 146.35, 4.9), (0, 146.1, 5.3)], nn + 1)", "curve(NECK_BACK, nn + 1)")])

# The V: it lies 1 to 2 cm off the skin, as light cloth does that only the collar holds.
NECK_FRONT = np.array([(EDGE_X, BREAK_Y, -14.35), (-0.3, 137.7, -13.65), (2.2, 140.1, -12.2), (4.5, 142.8, -10.2), (6.45, 145.35, -7.1), (7.5, 147.05, -3.4), tuple(NECK)])      # noqa: F821
NECK_BACK = np.array([tuple(NECK), (6.75, 147.9, 1.1), (5.1, 148.0, 2.75), (2.7, 147.95, 3.85), (0, 147.95, 4.15)])      # noqa: F821
TURN = 13                                                            # row of the front's grid at which its edge turns into the neck line


def roll_x(y):
    """x of the front's border at height y: the edge, then the neck line."""
    return np.interp(y, *NECK_FRONT[:, 1::-1].T)


def swing(y):
    """The fronts hang closed; below the last button they part by little."""
    d = np.clip(BUTTONS[-1] - 0.6 - np.asarray(y, float), 0, None)
    return 0.020 * d * d / (d + 4.0)


def border(y):
    """x of a front's border at any height."""
    y = np.asarray(y, float)
    return np.where(y > BREAK_Y, roll_x(y), edge_x(np.minimum(y, BREAK_Y)))      # noqa: F821


def covered(x, y):
    """How far (cm) a place on one front, x counted from the middle towards its own side, lies inside the other front's border: where this is
    more than 0 the two fronts lie one over the other."""
    return -np.asarray(x, float) - border(y)


def closed_front(low, hole, seam):
    """The front above the armhole's line, spanned between its four borders: the edge and the neck line, the row below, the armhole, the
    shoulder seam. The chest's own form below; up at the neck `fair` finds the form. (From the Zhongshan suit.)"""
    nu, nf = len(hole) - 1, len(low) - 1
    y = np.linspace(low[0, 1], BREAK_Y, TURN + 1)                    # noqa: F821
    z = np.interp(y, [low[0, 1], 130, 134, BREAK_Y], [low[0, 2], -16.1, -15.0, NECK_FRONT[0, 2]])      # noqa: F821
    L = np.r_[np.stack([np.full(TURN + 1, EDGE_X), y, z], 1), curve(NECK_FRONT, nu - TURN + 1)[1:]]      # noqa: F821
    S = curve(seam, nf + 1)                                          # noqa: F821
    u, v = np.linspace(0, 1, nf + 1)[None, :, None], np.linspace(0, 1, nu + 1)[:, None, None]
    P = (1 - u) * L[:, None] + u * hole[:, None] + (1 - v) * low[None] + v * S[None]
    P -= (1 - u) * (1 - v) * low[0] + u * (1 - v) * low[-1] + (1 - u) * v * S[0] + u * v * S[-1]
    soft = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    b = np.maximum(soft((u[..., 0] - 0.80) / 0.2), soft((P[..., 1] - 135) / 5))
    P[..., 2] = P[..., 2] * b + chest_z.ev(np.clip(P[..., 1], 125, 142), P[..., 0]) * (1 - b)      # noqa: F821
    P[0], P[-1], P[:, 0], P[:, -1] = low, S, L, hole
    return P
