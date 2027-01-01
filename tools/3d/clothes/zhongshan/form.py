"""The tunic of the Zhongshan suit ("Mao suit"), about 1946 to 1990: closed with five buttons up to a turn-down collar, straight and
loose, with hardly any waist, natural shoulders, a straight hem. The front edge turns at the throat and runs on along the neck line to
the shoulder seam. Only what differs from the suit's jacket stands here; the common form.py says what the numbers are."""
import numpy as np

from garment import common

BUTTONS = 139.9, 129.3, 118.7, 108.1, 97.5                           # heights of the front buttons: the first between the collar's points
common(globals(),
       #                  y     a     zs     f      b    nf   nb
       SECTION=np.array([(69.0, 20.0, -0.6, -15.8, 12.9, 2.32, 2.50),
                         (80.0, 19.9, -0.6, -16.3, 12.9, 2.32, 2.50),
                         (88.0, 19.4, -0.8, -16.8, 12.3, 2.30, 2.48),
                         (94.0, 18.9, -1.2, -17.1, 11.4, 2.27, 2.45),
                         (100.0, 18.4, -1.7, -17.3, 10.5, 2.24, 2.43),
                         (106.0, 18.0, -2.0, -17.45, 9.8, 2.22, 2.43),
                         (112.0, 17.7, -2.2, -17.6, 9.2, 2.22, 2.48),
                         (118.0, 17.5, -2.1, -17.5, 8.7, 2.25, 2.58),
                         (125.0, 17.5, -1.6, -16.8, 8.3, 2.35, 2.75),
                         (130.0, 17.8, -0.8, -15.9, 8.3, 2.50, 2.90)]),
       NECK=np.array([7.6, 147.55, -0.6]),                             # close to the neck: there the collar begins
       BREAK_Y=142.8, BUTTON_Y=BUTTONS[3], HEM_Y=71.2, CORNER=1.3,
       # no shirt cuff comes out of the sleeve: it reaches the hand by itself
       SLEEVE=lambda rings: rings[:-1] + [((27.13, 87.9, -6.35), 4.2, 4.85, (-0.08, 1, 0.36))],
       lines=[("        X[self.front] = net(ctl, s_at, t_at, np.linspace(0, 1, nf + 1), np.linspace(0, 1, nu + 1))\n",
               "        X[self.front] = closed_front(X[self.low[-1, :nf + 1]], hf, seam)\n"),
              ("ctl[-1, 5], ctl[-1, 6] = (5.2, 146.9, 3.7), (0, 146.1, 5.3)", "ctl[-1, 5], ctl[-1, 6] = NECK_BACK[2], NECK_BACK[4]"),
              ("curve([NECK, (7.1, 147.25, 1.7), (5.2, 146.9, 3.7), (2.7, 146.35, 4.9), (0, 146.1, 5.3)], nn + 1)", "curve(NECK_BACK, nn + 1)")])

NECK_FRONT = np.array([(EDGE_X, 142.9, -11.5), (0, 142.9, -11.5), (3.4, 143.5, -10.8), (6.2, 145.3, -7.7), (7.5, 147.1, -3.3), tuple(NECK)])      # noqa: F821
NECK_BACK = np.array([tuple(NECK), (6.75, 147.9, 1.1), (5.1, 148.0, 2.75), (2.7, 147.95, 3.85), (0, 147.95, 4.15)])      # noqa: F821
TURN = 20                                                            # row of the front's grid at which its edge turns into the neck line


def roll_x(y):
    """x of the front's border at height y: the edge, then the neck line."""
    return np.interp(y, [BREAK_Y, 143.2, 144.0, 145.4, 146.9, 147.55], [EDGE_X, 2.0, 4.6, 6.5, 7.45, 7.6])      # noqa: F821


def swing(y):
    """The fronts hang closed; below the last button they part by hardly anything."""
    d = np.clip(BUTTONS[-1] - 0.6 - np.asarray(y, float), 0, None)
    return 0.016 * d * d / (d + 4.0)


def closed_front(low, hole, seam):
    """The front above the armhole's line, spanned between its four borders: the edge and the neck line, the row below, the armhole, the
    shoulder seam. The chest's own form below; up at the neck `fair` finds the form."""
    nu, nf = len(hole) - 1, len(low) - 1
    y = np.linspace(low[0, 1], NECK_FRONT[0, 1], TURN + 1)
    z = np.interp(y, [low[0, 1], 130, 135, 139, NECK_FRONT[0, 1]], [low[0, 2], -16.2, -14.95, -13.4, NECK_FRONT[0, 2]])
    L = np.r_[np.stack([np.full(TURN + 1, EDGE_X), y, z], 1), curve(NECK_FRONT, nu - TURN + 1)[1:]]      # noqa: F821
    S = curve(seam, nf + 1)                                          # noqa: F821
    u, v = np.linspace(0, 1, nf + 1)[None, :, None], np.linspace(0, 1, nu + 1)[:, None, None]
    P = (1 - u) * L[:, None] + u * hole[:, None] + (1 - v) * low[None] + v * S[None]
    P -= (1 - u) * (1 - v) * low[0] + u * (1 - v) * low[-1] + (1 - u) * v * S[0] + u * v * S[-1]
    soft = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    b = np.maximum(soft((u[..., 0] - 0.80) / 0.2), soft((P[..., 1] - 136) / 5))
    P[..., 2] = P[..., 2] * b + chest_z.ev(np.clip(P[..., 1], 125, 142), P[..., 0]) * (1 - b)      # noqa: F821
    P[0], P[-1], P[:, 0], P[:, -1] = low, S, L, hole
    return P
