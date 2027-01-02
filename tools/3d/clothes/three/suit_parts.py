"""What the three-piece suit has on it and under its waistcoat: notched lapels of 9 cm, flaps, a breast pocket, the jacket's two buttons on its open
right front, the waistcoat with its own six, a shirt with long collar points and a tie that goes in behind the waistcoat. Step 2; with `again` the
trousers of the last run are kept."""
import pickle
import sys

import numpy as np

import vest
from form import BREAK_Y, BUTTONS, EDGE_X, border, roll_x
from garment import common

GORGE = np.array([float(roll_x(139.9)) - 0.25, 139.9])
NOTCH, POINT, TIP2 = np.array([10.3, 136.3]), np.array([14.6, 135.0]), np.array([13.1, 139.3])
SHIRT_LOW = 112.5                                                    # so far down goes the front of the shirt, behind the waistcoat
LONG = 27.5                                                          # and this is what one needs of the tie
R_BUTTON = 1.0

common(globals(), lines=[
    # with rows of even height the rounding of a flap's corner ended in a corner of its own
    ("    u, v = np.linspace(0, 1, nc), np.linspace(0, 1, nr)\n    a0, y0, wide, high, drop = FLAP\n",
     "    a0, y0, wide, high, drop = FLAP\n    u, v = np.linspace(0, 1, nc), flap_row(np.linspace(0, 1, nr), high)\n"),
    # no lapel goes in under the other one
    ("        lap += -0.55 * f * base.height(lap.reshape(-1, 3))[1].reshape(lap.shape)\n", "        pass\n"),
    ("    y = top - 34.0 * v\n", "    y = top - LONG * v\n"),
    # flatter than the common one, and every fold of it gentle on the side that looks to his left: seen from his right those walls shone as pale stripes
    ("    dim = np.exp(-(dist / 6.5) ** 1.5) * 0.62 * drape\n", "    dim = np.exp(-(dist / 6.5) ** 1.5) * 0.29 * drape\n"),
    ("/ (0.34 + 0.05 * dist[:, None])) ** 2)", "/ (np.where(X < sway[:, None] + 0.05, 0.85, 0.42) + 0.05 * dist[:, None])) ** 2)"),
    ("for k, amp, spread in ((0.52, 0.20, 0.16), (-0.55, 0.17, 0.15)):", "for k, amp, spread in ((0.52, 0.16, np.where(u < 0.52, 0.16, 0.34)), (-0.55, 0.13, np.where(u < -0.55, 0.15, 0.34))):"),
    ("    Z = Z + 0.22 * e ** 2 ", "    Z = Z + 0.15 * e ** 2 "),
    ("np.exp(-((U - 0.15) / 0.75) ** 4)", "np.exp(-((U - 0.08) / 0.60) ** 4)"),      # the knot's crease ends before its side, where it glittered
    ("    sway = swings * np.sin(dist / 33 * np.pi) - 0.2 * swings           # it never hangs dead straight\n",
     "    sway = swings * np.sin(dist / 24 * np.pi) - 0.3 * swings           # it never hangs dead straight\n"),
    # the trousers stay under the waistcoat as well as under the jacket
    ('    T = triangles(J.quads(("low", "front", "back")))\n', '    T = triangles(J.quads(("low", "front", "back")))\n    v, t = vest.solid()\n    X, T = np.r_[X, v], np.r_[T, t + len(X)]\n'),
    # the waistcoat holds it to the chest
    ("[(BREAK_Y - 3.5, -14.6), (BREAK_Y + 0.5, -16.0), (BREAK_Y + 4, -17.0), (119, -17.15), (125, -16.65), (131, -15.75), (136, -14.75)]",
     "[(112, -15.9), (116, -16.15), (120, -16.3), (124, -16.15), (128, -15.9), (132, -15.45), (136, -14.75)]")],
       GORGE=GORGE, NOTCH=NOTCH, POINT=POINT, TIP2=TIP2,
       LAPEL_EDGE=np.array([(EDGE_X, BREAK_Y - 0.4), (6.9, 110.6), (8.6, 114.6), (11.3, 121.6), (13.4, 128.6), tuple(POINT)]),
       COLLAR_FRONT=(12.9, 141.9),
       COLLAR_EDGE=[(12.1, 145.8, -3.4), (11.2, 146.4, 0.6), (9.5, 146.2, 3.7), (6.3, 145.4, 5.95), (3.05, 144.9, 6.9), (0, 144.75, 7.2)],
       LOW_BUTTON_Y=BUTTONS[1][1],
       FLAP=(11.4, 91.8, 14.8, 5.4, 0.8), WELT=((10.6, 125.15), (16.2, 126.45), 2.35, 0.24), CUFF=1.85,
       FALL=[(4.8, 136.9, -13.0), (6.6, 140.4, -10.85), (7.25, 143.8, -7.7), (7.35, 146.4, -2.9), (6.4, 147.3, 1.6), (3.4, 147.5, 3.8), (0, 147.5, 4.4)],
       KNOT=(144.9, 4.7, [1.85, 2.15, 2.08, 1.72, 1.50, 1.40], [1.18, 1.58, 1.70, 1.60, 1.48, 1.36]),
       BLADE=(141.2, [(0, 1.05), (1.0, 1.18), (2.2, 1.48), (4.5, 1.95), (9, 2.60), (16, 3.25), (22, 3.60), (28, 3.80)], 1.0, 0.20))


def flap_row(t, high=5.4, r=2.2, share=0.45):
    """How far down on a flap its rows lie, as shares of its height: the last ones (`share` of them) at even steps round its lower corner of radius r."""
    a = np.clip((t - 1 + share) / share, 0, 1) * np.pi / 2
    return (np.minimum(t / (1 - share), 1) * (high - r) + r * np.sin(a)) / high


def shirt_front(d=None):
    """The front of the shirt, as far as the waistcoat's opening shows it and a hand's breadth further on both sides, at the top over the shoulders' round front:
    with a raised arm one looks in there past the collar, and saw skin. It is made before the waistcoat, which lies on it."""
    from scipy.ndimage import gaussian_filter, gaussian_filter1d, minimum_filter
    u, v = np.meshgrid(np.linspace(-1, 1, 97), np.linspace(0, 1, 100))
    high = 145 - SHIRT_LOW
    X = u * (np.minimum(4.2 + vest.v_edge(SHIRT_LOW + v * high), 10.6) + 7.9 * step((SHIRT_LOW + v * high - 132) / 6))      # noqa: F821
    Y = SHIRT_LOW + v * (high - 0.55 * np.clip(np.abs(X) - 7, 0, 3.6) - 0.12 * np.clip(np.abs(X) - 10.6, 0, None) - 0.3 * np.clip(np.abs(X) - 15.5, 0, None))
    Z = gaussian_filter1d(shirt_depth(X, Y), 5, axis=0, mode="nearest") + 0.25 * step((130 - Y) / 10)      # noqa: F821
    # long soft folds hanging from the collar points to where the waistcoat holds them
    for x0, y0, x1, y1, w, h in ((3.6, 137, 2.3, 120, 0.9, 0.16), (5.3, 139, 4.2, 124, 1.0, 0.20), (-3.3, 137, -2.0, 119, 0.9, 0.18), (-5.5, 139, -4.0, 125, 1.0, 0.18)):
        t = np.clip((y0 - Y) / (y0 - y1), 0, 1)
        c = x0 + (x1 - x0) * t
        Z -= h * np.sin(np.pi * t) ** 0.7 * np.exp(-((X - c) / w) ** 2)
    skin = skin_depth(X, Y)                                          # noqa: F821
    across = minimum_filter(skin, (9, 17), mode="nearest")           # between chest and shoulder the body has a hollow: cloth goes straight across
    k = step((np.abs(X) - 8.5) / 2.5) * step((Y - 130) / 4)          # noqa: F821
    across = np.minimum(across, -5.0)                                # past the shoulder's top there is none, and the corner went through to the back
    over = np.minimum(Z, skin * (1 - k) + across * k - 0.6 + 0.2 * k)      # in front of the skin
    Z = np.where(np.abs(X) > 4.5, Z + gaussian_filter(over - Z, 2.0), Z)
    return np.stack([X, Y, Z], -1)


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
        parts["vest_" + t], parts["at_" + t] = vest.front(s)
    parts["welt"] = ironed(welt(d, skins[1]))                        # noqa: F821
    for i, (inside, y) in enumerate(BUTTONS):
        c = skins[-1].drop(np.array([-float(border(y)) - inside]), np.array([y]))
        parts["button_%d" % i] = sewn_on(c[0], skins[-1].height(c)[1][0], R_BUTTON, 0.36, 0.08)
    for i, (s, y) in enumerate(vest.BUTTONS):
        side = 1 if i < 5 else -1
        P, q = parts["vest_" + "rl"[side > 0]], parts["at_" + "rl"[side > 0]]
        k = np.unravel_index(np.argmin(((q - [s, y]) ** 2).sum(-1)), q.shape[:2])
        n = grid_normals(P)[k]                                       # noqa: F821
        n = n * -np.sign(n[2])
        parts["vest_button_%d" % i] = sewn_on(P[k], n, vest.R_BUTTON, 0.30, 0.06)
    middle = (parts["collar_l"][-1] + parts["collar_r"][-1]) / 2     # the two halves of the collar are one piece of cloth
    parts["collar_l"], parts["collar_r"] = (blend_row(parts["collar_" + t], -1, middle, 14) for t in "lr")      # noqa: F821
    a, b = np.linalg.norm(NOTCH - GORGE), np.linalg.norm(POINT - NOTCH)
    parts["marks"] = (tuple(GORGE), float(a / (a + b)), tuple(POINT))
    parts["shirt_front"], parts["stand"] = shirt_front(), stand_band()      # noqa: F821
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
