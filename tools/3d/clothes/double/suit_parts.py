"""What the double-breasted suit has on it and under it: peaked lapels of 11 cm, the right one going in under the left front; a collar whose
short ends lie close beside the points; flaps, a breast pocket, six buttons; shirt and tie as far as the short opening shows them. Step 2;
with `again` the trousers of the last run are kept."""
import pickle
import sys

import numpy as np
from scipy.ndimage import gaussian_filter

from form import BREAK_Y, BUTTONS, EDGE_X, covered
from garment import common

GORGE, NOTCH = np.array([4.8, 139.6]), np.array([10.3, 135.4])
POINT, TIP2 = np.array([15.5, 138.6]), np.array([13.0, 138.4])
SHIRT_LOW = 119.0                                                    # so far down goes the front of the shirt
LONG = 21.5                                                          # the tie goes on behind the closed fronts for a hand's breadth
# How high over the right front its lapel may stand, far from the left front's border and under it: it is pressed flat there.
ROLLS, PRESSED, SOFT = 0.95, 0.36, 3.6

common(globals(), lines=[
    # with rows of even height the rounding of a flap's corner ended in a corner of its own
    ("    u, v = np.linspace(0, 1, nc), np.linspace(0, 1, nr)\n    a0, y0, wide, high, drop = FLAP\n",
     "    a0, y0, wide, high, drop = FLAP\n    u, v = np.linspace(0, 1, nc), flap_row(np.linspace(0, 1, nr), high)\n"),
    # the right lapel goes in under the left front, not under a single button
    ("        f = np.clip(1 - t / 0.30, 0, 1)[:, None, None]\n        lap += -0.55 * f * base.height(lap.reshape(-1, 3))[1].reshape(lap.shape)\n",
     "        lap = pressed(lap, base)\n"),
    ("    X = u * (SHIRT[0] + SHIRT[1] * step((v * 39 - 22) / 9))\n    Y = 106.0 + v * (39 - SHIRT[2] * np.clip(np.abs(X) - 7, 0, None))\n",
     "    X = u * (SHIRT[0] + SHIRT[1] * step((v * (145 - SHIRT_LOW) - 3) / 15))\n    Y = SHIRT_LOW + v * (145 - SHIRT_LOW - SHIRT[2] * np.clip(np.abs(X) - 7, 0, None))\n"),
    ("    f = np.interp(y, [104, 108, 112, 118, 124, 130, 136, 139, 142, 145, 147], [-13.6, -14.8, -15.8, -16.1, -15.6, -14.7, -13.2, -12.3, -11.4, -10.9, -10.8])\n",
     "    f = np.interp(y, [104, 118, 121, 124, 127, 130, 136, 139, 142, 145, 147], [-13.6, -14.3, -14.7, -14.85, -14.75, -14.45, -13.2, -12.3, -11.4, -10.9, -10.8])\n"),
    ("    y = top - 34.0 * v\n", "    y = top - LONG * v\n"),
    # flatter than the common one, and every fold of it gentle on the side that looks to his left: seen from his right those walls shone as pale stripes
    ("    dim = np.exp(-(dist / 6.5) ** 1.5) * 0.62 * drape\n", "    dim = np.exp(-(dist / 6.5) ** 1.5) * 0.29 * drape\n"),
    ("/ (0.34 + 0.05 * dist[:, None])) ** 2)", "/ (np.where(X < sway[:, None] + 0.05, 0.85, 0.42) + 0.05 * dist[:, None])) ** 2)"),
    ("for k, amp, spread in ((0.52, 0.20, 0.16), (-0.55, 0.17, 0.15)):", "for k, amp, spread in ((0.52, 0.16, np.where(u < 0.52, 0.16, 0.34)), (-0.55, 0.13, np.where(u < -0.55, 0.15, 0.34))):"),
    ("    Z = Z + 0.22 * e ** 2 ", "    Z = Z + 0.15 * e ** 2 "),
    ("np.exp(-((U - 0.15) / 0.75) ** 4)", "np.exp(-((U - 0.08) / 0.60) ** 4)"),      # the knot's crease ends before its side, where it glittered
    ("    sway = swings * np.sin(dist / 33 * np.pi) - 0.2 * swings           # it never hangs dead straight\n",
     "    sway = swings * np.sin(dist / 24 * np.pi) - 0.3 * swings           # it never hangs dead straight\n"),
    ("[(BREAK_Y - 3.5, -14.6), (BREAK_Y + 0.5, -16.0), (BREAK_Y + 4, -17.0), (119, -17.15), (125, -16.65), (131, -15.75), (136, -14.75)]",
     "[(118, -14.9), (121, -15.35), (124, -15.85), (127, -16.05), (130, -15.80), (133, -15.35), (136, -14.75)]")],
       GORGE=GORGE, NOTCH=NOTCH, POINT=POINT, TIP2=TIP2,
       LAPEL_EDGE=np.array([(EDGE_X, BREAK_Y - 0.4), (-3.7, 111.8), (0.7, 115.9), (5.5, 121.3), (9.8, 127.2), (13.4, 133.3), tuple(POINT)]),
       COLLAR_FRONT=(13.1, 141.9),
       COLLAR_EDGE=[(12.4, 145.8, -3.4), (11.4, 146.3, 0.7), (9.7, 146.0, 3.85), (6.5, 145.2, 6.15), (3.15, 144.65, 7.1), (0, 144.5, 7.4)],
       LOW_BUTTON_Y=BUTTONS["low"][1],
       FLAP=(11.2, 96.6, 15.4, 5.7, 0.7), WELT=((7.5, 124.9), (15.3, 126.7), 2.4, 0.24), CUFF=1.85,
       SHIRT=(7.0, 8.4, 0.55, None),
       FALL=[(4.9, 136.9, -13.05), (6.65, 140.4, -10.9), (7.25, 143.8, -7.7), (7.35, 146.4, -2.9), (6.4, 147.3, 1.6), (3.4, 147.5, 3.8), (0, 147.5, 4.4)],
       KNOT=(144.9, 4.8, [1.95, 2.30, 2.22, 1.82, 1.58, 1.48], [1.20, 1.62, 1.75, 1.66, 1.52, 1.40]),
       BLADE=(141.1, [(0, 1.10), (1.0, 1.25), (2.2, 1.58), (4.5, 2.10), (9, 2.85), (16, 3.60), (22, 4.00)], 1.0, 0.22))


def flap_row(t, high=5.7, r=2.2, share=0.45):
    """How far down on a flap its rows lie, as shares of its height: the last ones (`share` of them) at even steps round its lower corner of radius r."""
    a = np.clip((t - 1 + share) / share, 0, 1) * np.pi / 2
    return (np.minimum(t / (1 - share), 1) * (high - r) + r * np.sin(a)) / high


R_BUTTON = 1.08
#            name      which front it lies on, from the middle to the wearer's left, height
SEWN = [("button_0", 1, -BUTTONS["fast"][0], BUTTONS["fast"][1]), ("button_1", 1, BUTTONS["fast"][0], BUTTONS["fast"][1]),
        ("button_2", 1, -BUTTONS["low"][0], BUTTONS["low"][1]), ("button_3", 1, BUTTONS["low"][0], BUTTONS["low"][1]),
        ("button_4", 1, BUTTONS["top"][0], BUTTONS["top"][1]), ("button_5", -1, -BUTTONS["top"][0], BUTTONS["top"][1])]


def pressed(lap, base):
    """The right lapel, flat where the left front lies on it, and already flatter where it comes near that."""
    q = lap.reshape(-1, 3)
    h, n = base.height(q)
    c = covered(q[:, 0], q[:, 1])
    most = PRESSED + (ROLLS - PRESSED) * step((-c - 0.2) / SOFT)     # noqa: F821
    soft = 0.06
    less = -soft * np.logaddexp(-h / soft, -most / soft)             # the lower of the two, without a corner between them
    return (q + n * (less - h)[:, None]).reshape(lap.shape)


def ironed(P, order=4, rest=0.15):
    """A flap laid on the simulated cloth showed every triangle of that as a ripple. It follows the large form only: a smooth surface through its points
    and a small share of what these differ from it. It moves out and in, so the outline stays as it was cut."""
    Q, unit = P.reshape(-1, 3), lambda v: v / np.linalg.norm(v)
    down, along = (np.gradient(P, axis=k).mean((0, 1)) for k in (0, 1))
    n, e = unit(np.cross(down, along)), unit(along)
    x, y = ((Q - Q.mean(0)) @ v for v in (e, np.cross(n, e)))
    x, y, h = x / np.abs(x).max(), y / np.abs(y).max(), Q @ n
    A = np.stack([x ** i * y ** j for i in range(order + 1) for j in range(order + 1 - i)], -1)
    return P + ((A @ np.linalg.lstsq(A, h, rcond=None)[0] - h) * (1 - rest)).reshape(P.shape[:2])[..., None] * n


def sewn_on(c, n, r, thick, lift, into=0.20):
    """A button, its lower rim in the cloth: where that bends under it, one saw between the two and in at the button's back."""
    P = button(c + n * lift, n, r, thick)                            # noqa: F821
    P[-1] -= n * (lift + into)
    return P


def main():
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))                # noqa: F821
    parts, skins = {}, {s: jacket_skin(d, s) for s in (1, -1)}       # noqa: F821
    for s, t in ((1, "l"), (-1, "r")):
        parts["lapel_" + t], parts["collar_" + t] = lapel_and_collar(d, s)      # noqa: F821
        parts["flap_" + t] = ironed(flap(d, s, skins[s]))            # noqa: F821
        parts["shirt_collar_" + t], parts["cuff_" + t] = shirt_collar(s), cuff(d, s)      # noqa: F821
    parts["welt"] = ironed(welt(d, skins[1]))                        # noqa: F821
    for name, s, x, y in SEWN:
        c = skins[s].drop(np.array([x]), np.array([y]))
        parts[name] = sewn_on(c[0], skins[s].height(c)[1][0], R_BUTTON, 0.36, 0.08)
    middle = (parts["collar_l"][-1] + parts["collar_r"][-1]) / 2     # the two halves of the collar are one piece of cloth
    parts["collar_l"], parts["collar_r"] = (blend_row(parts["collar_" + t], -1, middle, 14) for t in "lr")      # noqa: F821
    a, b = np.linalg.norm(NOTCH - GORGE), np.linalg.norm(POINT - NOTCH)
    parts["marks"] = (tuple(GORGE), float(a / (a + b)), tuple(POINT))
    parts["shirt_front"], parts["stand"] = shirt_front(d), stand_band()      # noqa: F821
    parts["tie_blade"], parts["tie_knot"] = tie_blade(), tie_knot()  # noqa: F821
    store = WORK + "/parts.pkl"                                      # noqa: F821
    if "again" in sys.argv:                                          # same jacket: the trousers of the last run still fit under it
        last = pickle.load(open(store, "rb"))
        legs = {t: last["trousers_" + t] for t in "lr"}
    else:
        legs = trouser_legs(d)                                       # noqa: F821
    parts.update({"trousers_" + t: leg for t, leg in legs.items()})
    pickle.dump(parts, open(store, "wb"))


if __name__ == "__main__":
    main()
