"""What is sewn on the woman's jacket and worn under it: lapels, collar, pocket flaps, buttons, blouse, skirt. Step 2."""
import pickle
from functools import lru_cache

import numpy as np
from scipy.ndimage import gaussian_filter1d

import bow
from form import BUTTONS
from hers import hers

hers(globals(), main=False,
     swap=[("np.linspace(BREAK_Y - 0.4, 143.0, 24)", "np.linspace(BREAK_Y - 0.4, 133.0, 24)"),
           ("neck = np.array([(7.0, 145.9, -5.9), (7.75, 147.9, -2.6), (7.65, 148.8, 0.5), (6.3, 149.25, 3.2), (3.6, 149.4, 4.9), (0, 149.4, 5.5)])", "neck = np.array(ROLL)"),
           ("(line[:, 1] - 140.6) / 3.6", "(line[:, 1] - 129.4) / 6.0")],
     GORGE=np.array([4.4, 132.2]), NOTCH=np.array([7.7, 129.6]), POINT=np.array([10.7, 128.7]), TIP2=np.array([9.7, 132.1]),
     LAPEL_EDGE=lambda _: np.array([(EDGE_X, BREAK_Y - 0.4), (-0.7, 119.4), (2.0, 121.8), (5.5, 124.7), (8.6, 127.0), (10.7, 128.7)]),
     COLLAR_FRONT=(10.0, 134.0),
     COLLAR_EDGE=[(10.35, 135.9, -2.6), (9.7, 136.3, 0.6), (8.1, 136.0, 3.2), (5.4, 135.35, 5.1), (2.7, 134.95, 6.0), (0, 134.85, 6.3)],
     FLAP=(7.4, 92.0, 11.6, 4.1, 1.0), CUFF=0.9,
     CREST=[(0.02, 134.75, -9.75), (2.35, 135.6, -8.7), (5.0, 137.35, -5.75), (5.9, 138.4, -2.65), (5.0, 139.15, 0.15), (2.7, 139.65, 1.75), (0, 139.8, 2.2)])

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


# The blouse's collar: one line from the throat down its front edge, round the point, along its outer edge to the centre back. Its
# halves meet at the throat and part below in soft points, so that nothing is missing there without a tie.
OUTLINE = [(-0.04, 134.40, -9.95), (-0.03, 133.6, -10.2), (0.24, 132.35, -10.7), (1.05, 131.1, -11.1), (2.25, 130.5, -11.2), (3.55, 130.75, -10.8), (4.9, 131.95, -9.4),
           (6.05, 133.75, -7.0), (6.8, 135.9, -2.6), (5.85, 136.6, 1.1), (3.1, 137.0, 3.0), (0, 137.1, 3.55)]
FAN = [(0, 0), (2.0, 0.35), (4.0, 1.5), (6.2, 3.4), (8.5, 5.2), (11.0, 7.0)]      # cm along that line, and along the fold where the same row starts


def shirt_collar(s):
    """One half of it: rows from the throat to the centre back, fanned out round the throat, columns from the fold to the edge."""
    from scipy.interpolate import PchipInterpolator
    nr, nw = 73, 15
    long = lambda p: np.linalg.norm(np.diff(to_centre(p, 400), axis=0), axis=1).sum()
    Lf, Lc = long(OUTLINE), long(CREST)
    t = np.linspace(0, 1, nr)
    f = to_centre(OUTLINE, t=t)
    c = to_centre(CREST, t=PchipInterpolator(*zip(*[(a / Lf, b / Lc) for a, b in FAN], (1, 1)))(t))
    w = np.linspace(0, 1, nw)[None, :, None]
    d = (f - c)[:, None]
    wide = np.linalg.norm(d, axis=2)
    small = np.minimum(wide / 3.4, 1)[..., None]                         # where the leaf begins it has no room to swell
    P = c[:, None] + d * w + unit(d * [1, 0, 1]) * np.sin(np.pi * w ** 0.75) * (0.42 - 0.10 * t[:, None, None]) * small + [0, 0.14, 0] * np.sin(np.pi * w ** 0.6) * small
    v = w[..., 0]
    on = blouse_depth(P[..., 0], P[..., 1]) - 0.26
    fall = c[:, None, 2] * (1 - v) + on[:, -1:] * v - 0.27 * np.sin(np.pi * v ** 0.55) * small[..., 0]      # in one soft curve, without a hollow under the fold
    k = step((-4.2 - P[:, :1, 2]) / 3.2)                                 # laid on the blouse in front, not round the neck
    soft = 0.2 * (1.02 - v)                                              # the two cross close to the fold: a hard change left a dent, painted as a stain
    P[..., 2] += k * (np.minimum(fall, on) - soft * np.log1p(np.exp(-np.abs(fall - on) / soft)) - P[..., 2])
    return P * [s, 1, 1]


# The upper edge of the blouse: its neckline under collar or band, and from there the shoulder seam out under the jacket.
NECKLINE = [(0, 133.9, -9.45), (2.7, 134.5, -8.65), (5.2, 136.1, -5.85), (6.0, 137.0, -2.9), (6.5, 136.95, -0.9), (7.6, 136.35, 0.2), (9.2, 135.7, 0.6)]


def shirt_front(d):
    """The front of the blouse: from its neckline down behind the jacket, wide enough to vanish under it on both sides."""
    from scipy.ndimage import gaussian_filter
    n = np.array(NECKLINE)
    top = spline(np.r_[n[::-1] * [-1, 1, 1], n[1:]], 121)[None]
    u, s = np.meshgrid(np.linspace(-1, 1, 121), np.linspace(1, 0, 118))  # rows upwards
    X, Y = top[..., 0] + (8.6 * u - top[..., 0]) * s ** 0.8, top[..., 1] + (116.0 - top[..., 1]) * s
    down = top[..., 1] - Y
    Z = blouse_depth(X, Y) + (top[..., 2] - blouse_depth(top[..., 0], top[..., 1])) * np.exp(-(down / 2.6) ** 2)
    Z = gaussian_filter1d(Z, 4, axis=0, mode="nearest")
    over = np.minimum(Z, skin_depth(X, Y) - 0.5)                         # in front of the skin
    Z = np.where(np.abs(X) > 3.0, Z + gaussian_filter(over - Z, 2.0), Z)
    k = np.exp(-(down / 0.9) ** 2)
    Z = Z * (1 - k) + top[..., 2] * k
    need = np.zeros_like(Z)                                              # and behind the jacket
    for side in (1, -1):
        skin = jacket_skin(d, side)
        on = (X * side > roll_x(Y) + 0.8) & (X * side > 0)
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
    P = np.concatenate([to_skin(a, (1.0, 0.5)), a[None] * (1 - w) + b[None] * w])
    return np.concatenate([P, P[:, -2::-1] * [-1, 1, 1]], 1)


@lru_cache(maxsize=None)
def body():
    from stand import matrices
    from suit_drape import FLEX, body_under
    return body_under(matrices(**FLEX), ("arms", "chest", "belly", "legs"))[:2]


def to_skin(ring, shares, deep=0.6):
    """A ring of points round the neck led in to the skin and `deep` cm into it, for each share of that way: closes a collar from
    within, else one looks down between neck and collar and out through the back of the blouse, which is not drawn."""
    from occlusion import cast
    way = unit(unit(([0, 0, -3.4] - ring) * [1, 0, 1]) - [0, 0.45, 0])
    far = cast(ring, way, *body(), 4.0)
    far = gaussian_filter1d(np.where(far < 4, far, 1.2), 1.5, mode="nearest") + deep
    return ring + way * (far[None] * np.array(shares)[:, None])[..., None]


def yoke(d, s, band, rows=61, columns=21):
    """The blouse on top of the shoulder, from inside its collar out under the jacket. Rows go round the neck from the front to the
    back, columns outwards. When she moves an arm or her head, jacket and collar part there, and one would see her skin."""
    from occlusion import cast
    from scipy.ndimage import gaussian_filter
    # her skin from the neck down over the shoulder, seen from a point inside the chest
    a, e = np.radians(np.linspace(52, 162, rows))[:, None], np.radians(np.linspace(62, 6, 90))[None]
    way = np.stack([s * np.sin(a) * np.cos(e), 0 * a + np.sin(e), -np.cos(a) * np.cos(e)], -1)
    hub, start = np.array([0, 129.0, -2.5]), 12.2 + 3.0 * step((np.radians(50) - e[0]) / 0.25)
    far = cast((hub + way * start[:, None]).reshape(-1, 3), -way.reshape(-1, 3), *body(), 12.0).reshape(way.shape[:2])
    skin = np.array([np.interp(-e[0], -e[0][ok], (start - f)[ok]) for f, ok in zip(far, far < 9)])
    skin = hub + way * gaussian_filter(skin, (2.5, 1.5), mode="nearest")[..., None]
    P = np.empty((rows, columns, 3))
    for i, q in enumerate(skin):
        q = q[np.argmax(q[:, 1] < min(137.4, 136.2 + 0.06 * i)):]                # it begins well below the fold of collar and band
        far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        P[i] = np.stack([np.interp(np.linspace(0, 3.9, columns), far, q[:, k]) for k in range(3)], -1)
    P = gaussian_filter(P, (2, 1, 0), mode="nearest")
    n = grid_normals(P)
    n *= np.sign((n * (P - hub)).sum(-1, keepdims=True))
    J, X = d["jacket"], d["laid"]
    over = [X[J.g[s][k]] for k in ("front", "back")] + [shirt_collar(s), band]
    room = [cast(P.reshape(-1, 3), n.reshape(-1, 3), *mesh_of(Q), 3.0).reshape(rows, columns) for Q in over]
    high = 0.90 - 0.42 * step(np.arange(columns) / (0.6 * columns))[None]      # beside the neck her skin rises up to 8 mm when she turns her head
    high = np.minimum(high, np.minimum(np.minimum(room[0], room[1]) - 0.15, np.minimum(room[2], room[3]) - 0.20))      # and below both blouses' collars
    high = gaussian_filter(np.clip(high, 0.06, None), 1.5, mode="nearest")
    high *= 0.35 + 0.65 * step(np.arange(rows) / 10)[:, None]            # its front edge lies on the blouse's front
    P = P + n * high[..., None]
    # but everywhere outside the band within the collar: in front, where all lie close on her skin, it came through into the neck
    axis = P * [0, 1, 0] + [0, 0, -3.4]
    out = P - axis
    far = np.linalg.norm(out, axis=-1)
    band = cast(axis.reshape(-1, 3), (out / far[..., None]).reshape(-1, 3), *mesh_of(stand_band()), 14.0).reshape(far.shape)
    lack = np.where(band < 13.9, np.clip(band + 0.14 - far, 0, 0.6), 0)
    lack = np.maximum(gaussian_filter(lack, 1.5, mode="nearest"), lack)
    return P + out * (lack / far)[..., None]


def mesh_of(Q):
    """A grid of points as points and triangles; cells without points are left out."""
    r, c = Q.shape[:2]
    g = np.arange(r * c).reshape(r, c)
    q = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4)
    q = q[np.isfinite(Q.reshape(-1, 3)[q]).all((1, 2))]
    return np.nan_to_num(Q.reshape(-1, 3)), np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]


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
    parts["bow_band"], parts["bow_knot"] = bow.neckband(to_centre, to_skin), bow.knot()
    parts["shirt_yoke_l"], parts["shirt_yoke_r"] = (yoke(d, s, parts["bow_band"][:15]) for s in (1, -1))
    # the bow lies on all that is there
    J, X = d["jacket"], d["laid"]
    parts.update(bow.tied([parts[k] for k in ("shirt_front", "bow_band")], [X[J.g[s][k]] for s in (1, -1) for k in ("front", "low")] + [parts[k] for k in ("lapel_l", "lapel_r", "collar_l", "collar_r")]))
    pickle.dump(parts, open(WORK + "/parts.pkl", "wb"))
