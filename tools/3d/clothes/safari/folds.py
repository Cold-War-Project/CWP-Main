"""The folds of a light jacket that is closed with four buttons. Cotton creases where it is held and pushed: from every button slanting folds run up to the
armhole and out to the side, from the armhole they run down past the breast pocket, at the waist the arms push the cloth together between the
pockets, and the skirt falls from there in drapes. They are as deep and as close as on the game's own coats, and no two sides have the same. They are few and uneven: one or two
strong ones on each part with quiet cloth between. Many of nearly the same size made the light cloths look blotched.

They are drawn first, each with a flat side, an edge and a steep one like those of the sleeves, and between them a net of shallower hollows.
Then a sheet of cloth that has just the length for them settles over them (slack.py), which joins some and gives all of them the form of cloth.
"""
import numpy as np

import slack
from garment import common

# Soft ones; places are cm round from the front edge, and height. The third number of each is the side: 1 the wearer's left, -1 the right, 0 both.
common(globals(), HIGH=1.0,
       FRONT=[
           dict(path=[(2.6, 97.0), (3.5, 89.0), (3.7, 79.0), (3.2, 62.0)], height=0.36, steep=1.3, soft=2.0, grow=0.3, die=0.1),
           dict(path=[(7.6, 97.0), (6.9, 90.0), (6.3, 79.0), (6.4, 62.0)], height=0.22, steep=1.6, soft=1.3, grow=0.3, die=0.1),
           dict(path=[(26.6, 99.0), (28.2, 89.0), (28.9, 79.0), (28.6, 62.0)], height=0.72, steep=1.6, soft=1.9, grow=0.45, die=0.1),
           dict(path=[(32.4, 97.0), (33.4, 88.0), (33.8, 79.0), (33.6, 62.0)], height=0.58, steep=1.3, soft=1.9, grow=0.45, die=0.1)],
       BACK=[
           dict(path=[(37.6, 97.0), (39.4, 88.0), (40.4, 79.0), (40.6, 62.0)], height=0.62, steep=1.6, soft=2.3, grow=0.45, die=0.1),
           dict(path=[(46.0, 96.0), (47.4, 88.0), (48.0, 79.0), (48.2, 62.0)], height=0.44, steep=1.6, soft=2.2, grow=0.45, die=0.1)])

# Those with an edge (`ledge`): three places (cm round from the front edge, height), height, then the widths of the flat side, of the steep one,
# the hollow's depth as a share, the way out of it. The steep side lies below the line where that runs away from the front edge.
EDGED = {1: [
    # chest: one from the lapel to the front of the arm, the rest is quiet
    (((4.6, 134.2), (11.0, 131.8), (18.4, 133.4)), 0.60, 3.0, 0.9, 0.5, 2.0),
    # in front of the arm and under it
    (((18.0, 131.0), (20.6, 120.0), (19.6, 107.6)), 0.84, 2.6, 1.1, 0.5, 2.4),
    (((21.8, 126.6), (24.0, 118.0), (28.8, 111.0)), 0.56, 2.6, 1.0, 0.5, 2.2),
    # the waist: a strong one from the side forwards and down, a low one under it, that of the button
    (((6.0, 104.2), (17.0, 107.4), (28.6, 112.8)), 0.98, 2.8, 0.9, 0.5, 2.2),
    (((18.0, 98.4), (25.0, 100.4), (33.4, 105.2)), 0.60, 2.6, 0.9, 0.5, 2.2),
    (((1.9, 108.6), (5.4, 105.4), (10.6, 103.4)), 0.34, 2.0, 0.7, 0.5, 1.6),
    # the skirt under the lowest button
    (((1.4, 96.6), (3.2, 91.0), (5.0, 84.6)), 0.34, 1.9, 0.8, 0.45, 1.6),
    # the back: a long one from the shoulder blade down and inwards, the small of the back
    (((31.6, 131.0), (35.6, 119.0), (41.0, 109.6)), 1.05, 3.0, 1.1, 0.5, 2.6),
    (((28.0, 122.0), (32.0, 115.6), (39.6, 112.0)), 0.60, 2.6, 1.0, 0.5, 2.3),
    (((29.0, 111.0), (38.0, 106.4), (50.6, 106.4)), 0.95, 2.8, 0.9, 0.5, 2.3),
    (((36.0, 97.6), (41.6, 97.2), (48.6, 99.0)), 0.40, 2.4, 0.9, 0.5, 2.0)],
    -1: [
    # lower and steeper than on the other side: from under the collar's point to the arm
    (((6.0, 139.0), (12.4, 134.6), (19.0, 130.6)), 0.66, 3.0, 1.0, 0.5, 2.2),
    (((1.8, 127.0), (4.0, 124.6), (5.4, 119.6)), 0.26, 1.5, 0.6, 0.45, 1.3),
    (((19.0, 129.4), (20.2, 117.0), (17.2, 105.4)), 0.66, 2.4, 1.1, 0.5, 2.3),
    (((22.8, 127.0), (26.4, 119.6), (32.4, 114.0)), 0.74, 2.6, 1.0, 0.5, 2.2),
    (((3.4, 101.0), (14.4, 104.0), (26.0, 110.2)), 1.00, 3.0, 0.9, 0.5, 2.3),
    (((9.6, 110.4), (15.6, 111.2), (21.4, 114.0)), 0.40, 2.4, 0.8, 0.5, 1.9),
    (((20.4, 97.6), (27.2, 99.4), (35.6, 103.0)), 0.52, 2.6, 0.9, 0.5, 2.1),
    (((2.0, 93.4), (3.8, 87.0), (4.8, 79.4)), 0.30, 1.9, 0.8, 0.45, 1.6),
    # the back: nothing like the other side's: a short flat one out of the armhole, one that hangs beside the middle
    (((26.8, 126.4), (33.0, 121.4), (42.0, 118.6)), 0.95, 2.8, 1.0, 0.5, 2.4),
    (((42.6, 129.0), (45.4, 121.0), (46.4, 111.4)), 0.55, 2.6, 1.0, 0.5, 2.4),
    (((30.4, 117.4), (35.4, 111.6), (43.6, 109.0)), 0.84, 2.6, 1.0, 0.5, 2.3),
    (((31.0, 105.2), (38.6, 103.0), (47.4, 104.4)), 1.00, 2.8, 0.9, 0.5, 2.3),
    (((30.2, 99.2), (35.4, 98.2), (41.0, 99.6)), 0.46, 2.6, 0.9, 0.5, 2.1)]}


ROUND = 102                                                          # cm round the jacket, both halves


def hollows(a, y, rng):
    """Shallow hollows in staggered rows, no two alike, where cloth is pushed together: at the waist, under the arm, in the small of the back."""
    h = np.zeros(a.shape)
    bump = lambda v, m, s: np.exp(-((v - m) / s) ** 2)
    for i, y0 in enumerate(np.arange(96.5, 127.5, 3.3)):
        for a0 in np.arange(3.0 + 3.9 * (i % 2), 97, 7.8):               # on the back from one side to the other
            u, v = a0 + rng.uniform(-2.2, 2.2), y0 + rng.uniform(-1.0, 1.0)
            w = min(u, ROUND - u)
            low = 0.22 * max(bump(v, 104.5, 7.5) * min(1, max(0, (w - 1) / 7)), bump(v, 118, 8.5) * bump(w, 26, 8), 0.7 * bump(w, 34, 5) * bump(v, 122, 8)) * np.exp(rng.normal(0, 0.35)) * (0.2 if rng.random() < 0.6 else 0.75)
            if low < 0.03:
                continue
            half, lean = rng.uniform(3.8, 6.0), (0.35 if u < 30 else -0.30 * np.sign(ROUND / 2 - u)) + rng.normal(0, 0.28)      # they fall towards the front edge, behind towards the middle
            x = (a - u) / half
            d = -(y - v) + lean * x * half - rng.uniform(0.3, 1.2) * (x * x - 0.33)      # cm below the crease
            steep, flat = np.clip(low / 0.42, 0.7, 1.4), rng.uniform(2.6, 4.2)
            wide = np.where(d < 0, steep, flat) * np.maximum(1 - np.abs(x), 0) ** 0.8
            h = np.maximum(h, low * np.maximum(1 - x * x, 0) * np.maximum(1 - np.abs(d) / np.maximum(wide, 1e-3), 0))
    return -h + 0.3 * h.mean()


def trunk(q, side, seed=11, waist=1.0):
    """All drawn folds of one half; both halves have their own, as on a person."""
    a, y = q[..., 0], q[..., 1]
    rng, h = np.random.default_rng(seed + (0 if side > 0 else 50)), np.zeros(a.shape)
    for f in FRONT + BACK:                                           # noqa: F821
        p = np.asarray(f["path"], float)
        p = p + rng.normal(0, 0.55, 2) + np.outer(np.linspace(0, 1, len(p)), rng.normal(0, 0.9, 2))
        h += fold(q.reshape(-1, 2), **dict(f, path=p, height=f["height"] * rng.uniform(0.8, 1.15) * HIGH)).reshape(a.shape)      # noqa: F821
    for line, high, *widths in EDGED[1 if side > 0 else -1]:
        p = np.asarray(line, float) + rng.normal(0, 0.45, 2) + rng.normal(0, 0.45, (3, 2))
        h += ledge(a, -y, p * [1, -1], high * rng.uniform(0.75, 1.1), *(np.array(widths) * [1.2, 1.25, 1, 1.15]))      # noqa: F821
    return h


def creases(q, use, quiet, side, back=False, cell=0.25):
    """What the cloth makes of the drawn folds of one front (side 1 or -1) or of the back (side 0): a flat sheet with their length, laid
    over them on an even grid of its own."""
    from scipy.ndimage import gaussian_filter, map_coordinates
    from scipy.spatial import cKDTree
    from surface import refine
    p = q[use]
    lo = p.min(0) - 6 * cell
    n = (np.ceil((p.max(0) + 6 * cell - lo) / cell / 2).astype(int)) * 2 + 1
    y, at = np.meshgrid(lo[1] + np.arange(n[1]) * cell, lo[0] + np.arange(n[0]) * cell, indexing="ij")
    far, k = cKDTree(p).query(np.stack([at, y], -1), k=4)
    w = 1 / (far + 0.02) ** 2
    still = (quiet[use][k] * w).sum(-1) / w.sum(-1)
    if back:                                                         # the half belt is double cloth, sewn down: it folds less
        soft = lambda v: 1 / (1 + np.exp(-v / 0.35))
        still = still * (1 - 0.7 * soft(y - 98.4) * soft(103.2 - y) * soft(at - 34) * soft(ROUND - 34 - at))

    def drawn(at, y):
        Q = lambda a: np.stack([a, y], -1)
        return trunk(Q(at), 1) + trunk(Q(ROUND - at), -1) if back else trunk(Q(at), side)      # the folds of one half run out in the other
    rng = np.random.default_rng(3 + (side < 0) * 4 + back * 9)
    net = hollows(at, y, rng)
    h = gaussian_filter((drawn(at, y) + net) * still, 0.8)
    P = np.stack([at, y, np.zeros_like(y)], -1)
    more = slack.longer(P, P + [0, 0, 1.0] * h[..., None])
    more = np.stack([gaussian_filter(e, 1.6 / cell) for e in np.moveaxis(more, -1, 0)], -1) * 1.15 + np.array([0.002, 0.003, 0]) * still[..., None]
    room = 0.03 + 0.12 * still
    held = np.zeros(h.shape)
    held[[0, -1]] = held[:, [0, -1]] = 1
    x = None
    for m, bend, dt in ((2, 6.0, 1 / 1200), (1, 1.2, 1 / 2000)):
        g = np.arange(held[::m, ::m].size).reshape(held[::m, ::m].shape)
        thin = lambda a: [a[::m, ::m]]
        x = slack.lay(slack.Net([g], [(g[:, :1], g[:, -1:])]), thin(P), thin(np.zeros_like(P) + [0, 0, 1.0]), thin(more), thin(np.minimum(h, 0) - room), thin(np.maximum(h, 0) + room),
                      thin(h) if x is None else [refine(x[0], 2)], held=thin(held), pull=300.0, aim=thin(h), firm=2500.0, bend=bend, steps=1200, dt=dt, g=0.0)
    r, c = (np.where(use, q[..., 1], lo[1]) - lo[1]) / cell, (np.where(use, q[..., 0], lo[0]) - lo[0]) / cell
    return map_coordinates(x[0][..., 2], [r, c], order=3, mode="nearest") * use


def calm(P, parts, near=0.5, far=2.0):
    """As in the common file; the folds run a little closer to what is sewn on."""
    from scipy.spatial import cKDTree
    d, _ = cKDTree(np.concatenate([p.reshape(-1, 3) for p in parts])).query(P.reshape(-1, 3), distance_upper_bound=far)
    t = np.clip((np.minimum(d, far) - near) / (far - near), 0, 1)
    return (t * t * (3 - 2 * t)).reshape(P.shape[:-1])
