"""The wide suit's mesh. Its lapels rise out of the front edge in a short clean line, and its tie lies deeper behind the buttoned front."""
import numpy as np

from run import like
from stand import step
from suit_parts import jacket_skin

like(globals(), LAP=0.30, FLAP_LINES=(0.0, 0.55, 0.70, 0.86, 0.96))       # flaps this large show their round corners: one line more there
_build, _sunken = build, sunken


def build(d, parts):
    """The common file sinks a lapel's lower end into the front, 1.2 cm deep and over 34 fine rows. So low and so slanted, the front
    came out again between the fold and the edge of the left one: that one grows out of the front edge instead."""
    parts, i = dict(parts), np.arange(len(parts["lapel_l"]))[:, None] * 3
    parts["lapel_l"] = parts["lapel_l"] - np.array([0, 0, 1.2]) * (np.clip(1 - i / 34, 0, 1) ** 2)[..., None]
    for k, s in (("collar_l", 1), ("collar_r", -1)):
        parts[k] = settled(parts[k], jacket_skin(d, s))
    pieces = _build(d, parts)
    by = {p.name: p for p in pieces}
    grow(by["lapel_l"], by["front_l"])
    return pieces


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


def sunken(pieces):
    """The common file's; and behind the fronts that are closed over it, the tie goes back."""
    _sunken(pieces)
    by = {p.name: p for p in pieces}
    behind(by["tie_blade"], [by[k] for k in ("front_l", "front_r", "lapel_l", "lapel_r")])


def behind(tie, fronts, room=0.35, deep=3.0):
    """Where the fronts are closed over it, the tie goes back until it lies `room` behind their innermost cloth, whole rows alike."""
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d
    V, T, n = [], [], 0
    for p in fronts:
        v, t = triangles_of(p)
        if p.name.startswith("lapel"):                               # its lower end dives behind the other front, where nobody looks
            t = t[v[t][..., 1].min(1) > BREAK_Y + 4]
        V.append(v)
        T.append(t + n)
        n += len(v)
    P, ok = tie.P, tie.use
    far = np.full(ok.shape, 9.0)
    far[ok] = cast(P[ok] + [0, 0, deep], np.tile([0, 0, -1.0], (ok.sum(), 1)), np.concatenate(V), np.concatenate(T), 2 * deep) - deep
    low = np.nanmean(np.where(ok, P[..., 1], np.nan), 1) < BREAK_Y + 7.5
    back = np.where(low, np.where(far < 2.9, np.clip(room - far, 0, 2), 0).max(1), 0)
    back = gaussian_filter1d(maximum_filter1d(back, 13, mode="nearest"), 6, mode="nearest")
    P[..., 2] += back[:, None]
    print("the tie goes back by up to %.2f cm behind the fronts" % back.max())
