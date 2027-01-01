"""The Soviet officer's closed tunic, 1943 to 1969 (the kitel): the western tunic's cut, but buttoned with five buttons up to a stand
collar. The front edge therefore turns at the neck and runs on along the neck line to the shoulder seam."""
import numpy as np

from base import common

BUTTONS = 138.4, 128.0, 117.6, 107.2, 96.8                           # heights of the front buttons
DART = (8.1, 123.5), (8.5, 112.0), (9.0, 101.0), (9.7, 91.0)         # from under the breast pocket over the waist
MINE = [("        X[self.front] = net(ctl, s_at, t_at, np.linspace(0, 1, nf + 1), np.linspace(0, 1, nu + 1))\n",
         "        X[self.front] = closed_front(X[self.low[-1, :nf + 1]], hf, seam)\n"),
        ("ctl[-1, 5], ctl[-1, 6] = (5.2, 146.9, 3.7), (0, 146.1, 5.3)", "ctl[-1, 5], ctl[-1, 6] = NECK_BACK[2], NECK_BACK[4]"),
        ("curve([NECK, (7.1, 147.25, 1.7), (5.2, 146.9, 3.7), (2.7, 146.35, 4.9), (0, 146.1, 5.3)], nn + 1)", "curve(NECK_BACK, nn + 1)")]
common(globals(), of="officer_west", BUTTONS=BUTTONS, DART=DART, lines=[("BREAK_Y=120.6, BUTTON_Y=BUTTONS[1]", "BREAK_Y=142.8, BUTTON_Y=BUTTONS[3], lines=MINE")])

NECK_FRONT = np.array([(EDGE_X, 142.9, -11.5), (0, 142.9, -11.5), (3.4, 143.5, -10.8), (6.4, 145.2, -7.7), (7.9, 146.9, -3.2), tuple(NECK)])      # noqa: F821
NECK_BACK = np.array([tuple(NECK), (7.0, 147.25, 1.3), (5.2, 147.0, 3.1), (2.7, 146.6, 4.2), (0, 146.4, 4.5)])      # noqa: F821
TURN = 20                                                            # row of the front's grid at which its edge turns into the neck line
SLEEVE = SLEEVE[:-1] + [((27.13, 87.9, -6.35), 4.3, 5.0, (-0.08, 1, 0.36))]      # noqa: F821  (no shirt cuff comes out of it: it reaches the hand by itself)


def roll_x(y):
    """x of the front's border at height y: the edge, then the neck line."""
    return np.interp(y, [BREAK_Y, 143.2, 144.0, 145.3, 146.6, 147.2], [EDGE_X, 2.0, 4.6, 6.7, 7.8, 8.0])      # noqa: F821


def closed_front(low, hole, seam):
    """The front above the armhole's line, spanned between its four borders: the edge and the neck line, the row below, the
    armhole, the shoulder seam. The chest's own form below; up at the neck `fair` finds the form."""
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
