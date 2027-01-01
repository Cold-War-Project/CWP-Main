"""What the padded suit has on it and under it: lapels of 9 cm with a low notch, flaps of middling size set low, and behind the long
opening a shirt and a tie that reach further down than on the other suits."""
import numpy as np

from form import BREAK_Y, BUTTON_Y, EDGE_X, roll_x
from own import last, like

POINT = np.array([14.2, 132.6])
like(globals(),
     GORGE=np.array([float(roll_x(138.0)), 138.0]), NOTCH=np.array([10.4, 134.3]), POINT=POINT, TIP2=np.array([13.3, 137.1]),
     LAPEL_EDGE=np.array([(EDGE_X, BREAK_Y - 0.4), (-0.2, 104.9), (2.2, 108.4), (6.5, 116.4), (10.9, 124.8), tuple(POINT)]),
     COLLAR_FRONT=(13.2, 140.8),
     COLLAR_EDGE=[(12.2, 145.8, -3.4), (11.4, 146.4, 0.7), (9.7, 146.1, 3.8), (6.5, 145.3, 6.1), (3.1, 144.8, 7.1), (0, 144.6, 7.4)],
     LOW_BUTTON_Y=BUTTON_Y - 10.5, CUFF=1.20,
     FLAP=(9.0, 88.6, 15.8, 5.7, 0.9), WELT=((7.8, 121.9), (15.7, 123.7), 2.35, 0.26),
     SHIRT=(12.0, 4.4, 0.45, 1.0),
     FALL=[(4.75, 136.9, -13.1), (6.45, 140.5, -11.0), (7.25, 143.9, -7.7), (7.35, 146.4, -2.9), (6.4, 147.3, 1.6), (3.4, 147.5, 3.8), (0, 147.5, 4.4)],
     KNOT=(145.0, 4.9, [2.00, 2.40, 2.34, 1.96, 1.68, 1.56], [1.22, 1.68, 1.82, 1.74, 1.58, 1.42]),
     # 9 cm wide at the end of the opening; behind the buttoned front it narrows, or it would come through there
     BLADE=(141.1, [(0, 1.15), (1.0, 1.32), (2.2, 1.66), (4.5, 2.20), (9, 2.85), (16, 3.55), (24, 4.15), (30, 4.40), (35, 4.30), (39, 3.70), (43, 2.90), (46, 2.30)], 1.1, 0.22))
# On a stout build the fronts part further down than on the plain one: there one sees all of this.
TIE_LONG = 46.0
SHIRT_LOW = 96.0                             # the lower end of the shirt's front

_cuff = cuff


def crest_line(skin, hug=0.32):
    """The common one with its points closer together where the roll bends off the edge."""
    up = np.r_[0, 1.0, 2.2, 3.8, 6.2, 10, np.linspace(15, 143.0 - BREAK_Y, 6)]
    x, y = roll_x(BREAK_Y + up), BREAK_Y - 0.4 * (1 - step(up / 2)) + up
    p = skin.drop(x, y)
    h, n = skin.height(p)
    p = p + n * np.interp(up, (0, 9, 24, 34), (0.35, 1.25, 1.25, 0.90))[:, None]      # a soft roll: it stands higher than on a pressed lapel
    neck = np.array([(7.0, 145.9, -5.9), (7.75, 147.9, -2.6), (7.65, 148.8, 0.5), (6.3, 149.25, 3.2), (3.6, 149.4, 4.9), (0, 149.4, 5.5)])
    line = to_centre(np.r_[p, neck], 241)
    shirt = refine(shirt_collar(1), 3)
    shirt = Skin(shirt, grid_normals(shirt, 1 if (grid_normals(shirt)[..., 0] * shirt[..., 0]).mean() > 0 else -1))
    for _ in range(3):
        h, n = shirt.height(line)
        line = line + n * ((hug - h) * step((line[:, 1] - 140.6) / 3.6))[:, None] * [1, 0, 1]
    # where it comes from the chest to the shirt's collar it made a small corner: one even bow, no closer to the shirt than before
    from scipy.ndimage import gaussian_filter1d
    k = (step((line[:, 1] - 138.5) / 3) * (1 - step((line[:, 1] - 147.5) / 1.5)))[:, None]
    for _ in range(3):
        line = line + (gaussian_filter1d(line, 4, axis=0, mode="nearest") - line) * k
        h, n = shirt.height(line)
        line = line + n * (np.clip(hug - 0.04 - h, 0, None) * step((line[:, 1] - 140.6) / 3.6))[:, None] * [1, 0, 1]
    line[-1, 0] = 0
    return to_centre(line[::3], 241)


def shirt_depth(x, y):
    """Depth of the shirt front: the common one above the waist, below it straight down behind the long opening."""
    f = np.interp(y, [95, 98, 102, 106, 110, 114, 118, 124, 130, 136, 139, 142, 145, 147], [-12.9, -13.4, -14.3, -15.1, -15.6, -15.75, -15.7, -15.25, -14.5, -13.2, -12.3, -11.4, -10.9, -10.8])
    k = np.interp(y, [104, 118, 130, 136, 142, 147], [0.018, 0.013, 0.012, 0.020, 0.050, 0.10])
    return f + k * np.asarray(x) ** 2


def cuff(d, s):
    """The common cuff, further inside the sleeve: this one is wide at its end, and a shirt's cuff is not."""
    return _cuff(d, s, less=1.05)


def shirt_front(d):
    """The front of the shirt as in the common file, from SHIRT_LOW up, with its folds as long as the opening."""
    from scipy.ndimage import gaussian_filter, gaussian_filter1d
    high = 145 - SHIRT_LOW
    u, v = np.meshgrid(np.linspace(-1, 1, 97), np.linspace(0, 1, 142))
    X = u * (SHIRT[0] + SHIRT[1] * step((v * high + SHIRT_LOW - 128) / 9))
    Y = SHIRT_LOW + v * (high - SHIRT[2] * np.clip(np.abs(X) - 7, 0, None))
    Z = gaussian_filter1d(shirt_depth(X, Y), 5, axis=0, mode="nearest")
    # long soft folds hanging from the collar points towards the waist
    for x0, y0, x1, y1, w, h in ((3.9, 136, 2.0, 108, 0.9, 0.20), (5.6, 138, 4.8, 113, 1.0, 0.24), (-3.6, 136, -1.6, 107, 0.9, 0.20), (-5.8, 138, -4.4, 114, 1.0, 0.22),
                                 (7.2, 136, 6.9, 116, 1.1, 0.2), (-7.1, 136, -6.7, 117, 1.1, 0.2)):
        t = np.clip((y0 - Y) / (y0 - y1), 0, 1)
        c = x0 + (x1 - x0) * t
        Z -= h * np.sin(np.pi * t) ** 0.7 * np.exp(-((X - c) / w) ** 2)
    over = np.minimum(Z, skin_depth(X, Y) - 0.6)                         # in front of the skin
    Z = np.where(np.abs(X) > 4.5, Z + gaussian_filter(over - Z, 2.0), Z)
    need = np.zeros_like(Z)                                              # and behind the jacket
    for s in (1, -1):
        skin = jacket_skin(d, s)
        on = (X * s > roll_x(Y) + 0.8) & (X * s > 0)
        q = skin.drop(X[on], Y[on])
        need[on] = np.maximum(q[:, 2] + 0.65 + 0.5 * step((np.abs(X[on]) - 9) / 4) - Z[on], 0)
        Z[on] += np.minimum(q[:, 2] + SHIRT[3] - Z[on], 0) * step((np.abs(X[on]) - 8) / 4) * step((Y[on] - 130) / 6)
    for _ in range(30):
        need = np.maximum(gaussian_filter(need, 1.5), need * (np.abs(X) > roll_x(Y) + 0.8))
    return np.stack([X, Y, Z + gaussian_filter(need, 1.5)], -1)


def tie_blade():
    """The hanging blade as in the common file, TIE_LONG cm of it."""
    from scipy.ndimage import gaussian_filter1d
    nr, nc = 117, 33
    v, u = np.linspace(0, 1, nr), np.linspace(-1, 1, nc)
    top, wide, drape, swings = BLADE
    y = top - TIE_LONG * v
    dist = top - y
    half = gaussian_filter1d(np.interp(dist, *zip(*wide)), 4, mode="nearest")
    sway = swings * np.sin(dist / 40 * np.pi) - 0.2 * swings           # it never hangs dead straight
    X = sway[:, None] + half[:, None] * u[None]
    Y = np.repeat(y[:, None], nc, 1)
    Z = np.interp(y, *zip(*[(95, -13.9), (100, -14.9), (104, -15.8), (108, -16.5), (112, -16.8), (118, -16.8), (125, -16.25), (131, -15.55), (136, -14.75)]
                           + [(h + (top - 141.2), z) for h, z in ((138.4, -14.15), (139.6, -13.70), (140.4, -13.30), (141.2, -12.80))]))
    Z = gaussian_filter1d(Z, 3, mode="nearest")[:, None] + 0.035 * X ** 2      # its upper end is inside the knot
    e = np.clip((np.abs(u) - 0.82) / 0.18, 0, 1)
    Z = Z + 0.22 * e ** 2                                                # folded edges
    # The dimple. Seen from the wearer's right the light from behind glances off its right wall: as steep as the other one it shone white, like the
    # shirt through a slit, and where it ran down the tie it was a pale stripe. So that wall is long and gentle, and both are gone a hand below the knot.
    a = X - sway[:, None] - 0.05
    dim = np.exp(-(dist / 6.0) ** 2) * 0.50 * drape
    Z = Z + dim[:, None] * np.exp(-(a / (np.where(a < 0, 1.70, 0.50) + np.where(a < 0, 0.150, 0.055) * dist[:, None])) ** 2)
    # and on the other side of it a pleat that runs out of the knot
    Z -= drape * 0.10 * step((dist[:, None] - 0.5) / 1.8) * np.exp(-(dist[:, None] / 7.0) ** 1.6) * np.exp(-((u[None] - 0.52) / 0.15) ** 2)
    return np.stack([X, Y, Z], -1)


last(globals())
