"""The padded suit's pieces. Its lapels start low and slanted, so they rise out of the front's edge as on the wide suit."""
import numpy as np

from own import last, like
from stand import step
from suit_parts import jacket_skin

# From the right one looks in between the fronts past the low button: their inner side reaches one grid line further in, the left one's two.
# The lower button lies a little further from the left front, which runs straighter down than on the other suits.
like(globals(), FACING=(0, 5, 9, 13, 17), ASIDE=0.60)
_build, _closed, _facing, _normals = build, closed, facing, grid_normals
# The game mesh's lines up to the waist: as many as the common file has, closer together round the low corner, which was seen to be made of straight
# pieces. One lies a little below the flaps' second line (FLAP_LINES).
HEMS = np.r_[68.9, 69.6, 70.5, 71.7, 73.3, 75.4, 78.3, 82.1, 86.0, 89.7, 93.2, HEMS[HEMS > 96]]


def grid_normals(P, flip=1):
    """The common ones. At the lower corner of a front and at a flap's two edges run into each other in one straight line, and a cell there has no
    width to take a direction from: the turned edge stood up as a light fleck. Such cells take the direction of the nearest sound one."""
    from scipy.ndimage import distance_transform_edt
    n, a, b = _normals(P, flip), np.gradient(P, axis=0), np.gradient(P, axis=1)
    flat = np.linalg.norm(np.cross(a, b), axis=-1) < 0.25 * np.linalg.norm(a, axis=-1) * np.linalg.norm(b, axis=-1)
    far = [np.minimum(np.arange(k), np.arange(k)[::-1]) for k in flat.shape]
    flat &= (far[0][:, None] < 9) & (far[1] < 9)                     # only there: elsewhere a sharp angle is meant
    if flat.any() and not flat.all():
        n = n[tuple(distance_transform_edt(flat, return_distances=False, return_indices=True))]
    return n


def build(d, parts):
    """The common file sinks a lapel's lower end into the front. So low and so slanted, the front would come out again between the fold
    and the edge of the left one: that one grows out of the front's edge instead."""
    parts, i = dict(parts), np.arange(len(parts["lapel_l"]))[:, None] * 3
    parts["lapel_l"] = parts["lapel_l"] - np.array([0, 0, 1.2]) * (np.clip(1 - i / 34, 0, 1) ** 2)[..., None]
    for k, s in (("collar_l", 1), ("collar_r", -1)):
        parts[k] = settled(parts[k], jacket_skin(d, s))
    pieces = _build(d, parts)
    by = {p.name: p for p in pieces}
    grow(by["lapel_l"], by["front_l"])
    return pieces


def facing(p):
    global FACING
    was = FACING
    if p.side > 0:
        FACING = was + (21,)
    out, FACING = _facing(p), was
    return out


def closed(pieces):
    """What the common file closes, and the edges of lapels and collar besides."""
    by = {p.name: p for p in _closed(pieces)}
    for p, under in ((by["lapel_l"], ("front_l",)), (by["lapel_r"], ("front_r",)), (by["collar"], ("front_l", "front_r", "back"))):
        rooted(p, [by[k] for k in under])
    return pieces


def rooted(p, jacket, deep=0.20, reach=1.6):
    """The last line of a turned edge goes down into the jacket. It ended up to 0.25 cm above it: along the shoulder of a stout man, or past
    the far lapel, one saw the background in between."""
    V, T, n = [], [], 0
    for q in jacket:
        v, t = triangles_of(q)
        V, T, n = V + [v], T + [t + n], n + len(v)
    edge, m = p.c0 + p.core[1] - 1, None
    good = p.use[:, -1] & np.isfinite(p.P[:, -1]).all(1) & np.isfinite(p.n[:, edge]).all(1)
    q, m = p.P[good, -1], p.n[good, edge]
    high = cast(q + m, -m, np.concatenate(V), np.concatenate(T), 4.0) - 1
    down = np.where(high < reach, np.clip(high + deep, 0, None), 0)[:, None, None] * m[:, None]
    past = np.arange(1, p.P.shape[1] - edge)
    p.P[np.ix_(good, past + edge)] -= down * (past / past[-1])[None, :, None] ** 2


def grow(lapel, front, over=18, inside=2):
    """The lapel's first `over` rows run straight from a point on the front's edge to the first full section, turned edge and all.
    Within the roll the front's own turned edge goes on for some lines of the game mesh, or one looks in between the two."""
    c, P = lapel.c0, lapel.P
    end = np.where(front.use[:, 0])[0][-1]
    start = np.repeat(front.P[end, front.c0][None], P.shape[1], 0)
    start[:c] = front.P[end, :c]
    f = (np.arange(over) / over)[:, None, None]
    P[:over] = start * (1 - f) + P[over] * f
    a = np.where(lapel.use[..., None], P, np.nan)[:over + 3]
    n = unit(np.cross(np.gradient(a, axis=0), np.gradient(a, axis=1)) * lapel.flip)
    n[0] = n[1]                                                      # a point has none of its own
    good = np.isfinite(n[:over]).all(-1)
    lapel.n[:over][good] = n[:over][good]
    front.use[end:int(front.r[front.r > end][inside - 1]) + 1, :c] = True


def settled(P, skin, rows=14):
    """The collar's first row bends round the notch. The common file pulls the next ones along on straight lines, under the round
    chest: a crease ran up from the notch. Here they lie as high above it as the rows before and after them."""
    P, k = P.copy(), rows + 1
    f = step(np.arange(k) / rows)[:, None]
    high = lambda a: skin.height(a.reshape(-1, 3))
    want = high(P[0])[0] * (1 - f) + high(P[rows])[0] * f
    for _ in range(4):
        h, n = high(P[:k])
        P[:k] += n.reshape(k, -1, 3) * (want - h.reshape(k, -1))[..., None]
    return P


last(globals())
