"""What is sewn on the woman's jacket and worn under it: lapels, collar, pocket flaps, buttons, blouse, skirt. Step 2."""
import pickle

import numpy as np

from form import BUTTONS
from hers import hers

hers(globals(), main=False,
     swap=[("np.linspace(BREAK_Y - 0.4, 143.0, 24)", "np.linspace(BREAK_Y - 0.4, 133.0, 24)"),
           ("neck = np.array([(7.0, 145.9, -5.9), (7.75, 147.9, -2.6), (7.65, 148.8, 0.5), (6.3, 149.25, 3.2), (3.6, 149.4, 4.9), (0, 149.4, 5.5)])", "neck = np.array(ROLL)"),
           ("(line[:, 1] - 140.6) / 3.6", "(line[:, 1] - 131.4) / 3.2")],
     GORGE=np.array([4.75, 131.6]), NOTCH=np.array([8.1, 128.5]), POINT=np.array([11.5, 127.3]), TIP2=np.array([10.4, 131.2]),
     LAPEL_EDGE=lambda _: np.array([(EDGE_X, BREAK_Y - 0.4), (-0.75, 114.2), (2.1, 117.6), (5.9, 121.7), (9.2, 124.9), (11.5, 127.3)]),
     COLLAR_FRONT=(10.55, 133.4),
     COLLAR_EDGE=[(10.35, 135.9, -2.6), (9.7, 136.3, 0.6), (8.1, 136.0, 3.2), (5.4, 135.35, 5.1), (2.7, 134.95, 6.0), (0, 134.85, 6.3)],
     FLAP=(7.4, 92.0, 11.6, 4.1, 1.0), CUFF=0.9,
     CREST=[(0.3, 135.1, -9.35), (2.65, 136.0, -8.4), (5.05, 137.4, -5.7), (5.9, 138.4, -2.65), (5.0, 139.15, 0.15), (2.7, 139.65, 1.75), (0, 139.8, 2.2)],
     FALL=[(4.1, 129.9, -11.6), (5.5, 131.9, -9.4), (6.4, 134.2, -6.5), (6.8, 135.9, -2.6), (5.85, 136.6, 1.1), (3.1, 137.0, 3.0), (0, 137.1, 3.55)])

# The neck moves about 0.8 cm within a collar in the game's poses, up to 1.9: the blouse's fold keeps half a centimetre off it.
# The fold of the jacket's collar round the neck, from the roll line to the centre back.
ROLL = [(6.3, 135.4, -5.5), (6.95, 136.9, -2.4), (6.75, 137.7, 0.4), (5.6, 138.2, 2.55), (3.1, 138.45, 3.95), (0, 138.5, 4.45)]
BUTTON = 1.12, 0.40                                                  # radius and height
# The blouse in the opening: its depth on the centre line, how fast it falls away to the sides, by height.
BLOUSE = np.array([(104, -13.4, 0.016), (108, -14.2, 0.014), (112, -14.9, 0.011), (116, -14.9, 0.008), (120, -14.0, 0.010), (124, -12.5, 0.014), (127, -11.3, 0.020),
                   (130, -10.2, 0.032), (132, -9.5, 0.042), (134, -8.95, 0.055), (137, -8.5, 0.09)])
# The skirt: height, half width, depth where it is widest, front, back, roundness of front and back. Close over hip and seat, a
# little narrower from there to the hem, which hangs just below the knee.
SKIRT = np.array([(36.0, 16.6, -0.6, -10.0, 10.6, 2.15, 2.2), (45.0, 16.9, -0.6, -10.3, 10.4, 2.15, 2.2), (54.0, 17.6, -0.7, -10.8, 10.5, 2.15, 2.2),
                  (62.0, 18.3, -0.7, -11.3, 10.9, 2.12, 2.2), (70.0, 19.0, -0.7, -11.9, 11.7, 2.10, 2.15), (77.0, 19.3, -0.7, -12.5, 12.2, 2.10, 2.15),
                  (83.0, 18.5, -1.0, -13.0, 12.0, 2.10, 2.15), (90.0, 16.2, -2.2, -13.4, 9.4, 2.15, 2.2), (96.0, 13.9, -3.6, -13.3, 6.2, 2.15, 2.2),
                  (99.0, 13.0, -4.2, -13.1, 4.9, 2.1, 2.2)])


def blouse_depth(x, y):
    k = [np.interp(y, BLOUSE[:, 0], BLOUSE[:, i]) for i in (1, 2)]
    return k[0] + k[1] * np.asarray(x) ** 2


_leaf = shirt_collar


def shirt_collar(s):
    """The common fold-down collar, its points laid on the blouse, softly curved."""
    P = _leaf(s)
    w = np.linspace(0, 1, P.shape[1])[None]
    on = blouse_depth(P[..., 0], P[..., 1]) - 0.30 - 0.32 * np.sin(np.pi * np.clip(w, 0, 1) ** 0.8)
    k = step((w - 0.10) / 0.5) * step((-4.2 - P[:, :1, 2]) / 3.2)       # in front only, not round the neck
    P[..., 2] += k * (on - P[..., 2])
    return P


def shirt_front(d):
    """The front of the blouse, wide enough to vanish under the jacket on both sides."""
    from scipy.ndimage import gaussian_filter, gaussian_filter1d
    u, v = np.meshgrid(np.linspace(-1, 1, 97), np.linspace(0, 1, 118))
    X = u * (9.6 + 1.2 * step((v * 31 - 16) / 8))
    Y = 105.0 + v * (29.2 - 0.55 * np.clip(np.abs(X) - 5, 0, None))      # its upper edge lies under the collar
    Z = gaussian_filter1d(blouse_depth(X, Y), 5, axis=0, mode="nearest")
    over = np.minimum(Z, skin_depth(X, Y) - 0.6)                         # in front of the skin
    Z = np.where(np.abs(X) > 4.0, Z + gaussian_filter(over - Z, 2.0), Z)
    need = np.zeros_like(Z)                                              # and behind the jacket
    for s in (1, -1):
        skin = jacket_skin(d, s)
        on = (X * s > roll_x(Y) + 0.8) & (X * s > 0)
        q = skin.drop(X[on], Y[on])
        need[on] = np.maximum(q[:, 2] + 0.65 + 0.5 * step((np.abs(X[on]) - 8) / 3) - Z[on], 0)
    for _ in range(30):
        need = np.maximum(gaussian_filter(need, 1.5), need * (np.abs(X) > roll_x(Y) + 0.8))
    return np.stack([X, Y, Z + gaussian_filter(need, 1.5)], -1)


def stand_band():
    """Neck band inside the blouse's collar, all round: rows upwards, columns from the left front round the back."""
    lo = [(0, 133.4, -9.1), (2.9, 134.0, -8.2), (5.3, 135.4, -5.5), (6.1, 136.5, -2.6), (5.3, 136.9, 0.55), (2.95, 137.1, 2.4), (0, 137.2, 2.95)]
    hi = [(0, 134.9, -9.35), (2.5, 135.9, -8.3), (4.9, 137.35, -5.6), (5.75, 138.35, -2.65), (4.85, 139.05, 0.1), (2.6, 139.55, 1.6), (0, 139.7, 2.05)]
    n = 41
    a, b = to_centre(lo, n), to_centre(hi, n)
    w = np.linspace(0, 1, 9)[:, None, None]
    P = a[None] * (1 - w) + b[None] * w
    return np.concatenate([P, P[:, -2::-1] * [-1, 1, 1]], 1)


def skirt(rows=121, columns=193):
    """The skirt as a tube: rows downwards, columns round from the centre back over the wearer's left to the front and on."""
    from scipy.interpolate import PchipInterpolator
    y = np.linspace(SKIRT[-1, 0], SKIRT[0, 0], rows)
    a, zs, f, b, nf, nb = (c[:, None] for c in PchipInterpolator(SKIRT[:, 0], SKIRT[:, 1:])(y).T)
    t = np.linspace(0, 2 * np.pi, 1441)[None]
    sn, cs = np.sin(t), -np.cos(t)                                       # cs: 1 in front
    n = np.where(cs > 0, nf, nb)
    e = lambda q: np.sign(q) * np.abs(q) ** (2 / n)
    X, Z = a * e(sn), zs + np.where(cs > 0, (f - zs) * np.abs(e(cs)), (b - zs) * np.abs(e(cs)))
    P = np.stack([X, np.broadcast_to(y[:, None], X.shape), Z], -1)
    out = np.empty((rows, columns, 3))
    for i in range(rows):
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[i], axis=0), axis=1))]
        out[i] = np.stack([np.interp(np.linspace(0, s[-1], columns), s, P[i, :, k]) for k in range(3)], -1)
    return out


if __name__ == "__main__":
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))
    parts = {}
    for s, n in ((1, "l"), (-1, "r")):
        parts["lapel_" + n], parts["collar_" + n] = lapel_and_collar(d, s)
        sk = jacket_skin(d, s)
        parts["flap_" + n] = flap(d, s, sk)
        parts["shirt_collar_" + n] = shirt_collar(s)
        parts["cuff_" + n] = cuff(d, s)
        if s > 0:
            for i, y in enumerate(BUTTONS):
                c = sk.drop(np.array([float(swing(y))]), np.array([y]))
                parts["button_%d" % i] = button(c[0] + sk.height(c)[1][0] * 0.10, sk.height(c)[1][0], *BUTTON)
    middle = (parts["collar_l"][-1] + parts["collar_r"][-1]) / 2             # the two halves of the collar are one piece of cloth
    parts["collar_l"], parts["collar_r"] = (blend_row(parts["collar_" + n], -1, middle, 14) for n in "lr")
    k = np.linalg.norm(NOTCH - GORGE) / (np.linalg.norm(NOTCH - GORGE) + np.linalg.norm(POINT - NOTCH))
    parts["marks"] = (tuple(GORGE), float(k), tuple(POINT))
    parts["shirt_front"], parts["stand"], parts["skirt"] = shirt_front(d), stand_band(), skirt()
    pickle.dump(parts, open(WORK + "/parts.pkl", "wb"))
