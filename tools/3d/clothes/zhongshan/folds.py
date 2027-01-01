"""The folds of a loose tunic that is closed with five buttons. It hangs from the shoulders: folds sag from the neck to the armpits and run on
down past the pockets; at the waist, where the arms press it in and the hips hold it up, slanting ones come from the side and die out
before they reach the buttons; the skirt falls in long drapes. None is level: level ones side by side are a row of belts.

They are drawn first, each with a flat side, an edge and a steep one like those of the sleeves, and between them a loose net of shallow hollows.
Then a sheet of cloth that has just the length for them settles over them (slack.py), which joins some and gives all of them the form of cloth.
"""
import numpy as np

import slack
from garment import common

common(globals(), HIGH=1.0,
       FRONT=[  # soft ones: between edge and pocket, behind the pocket (these run past the hem)
           dict(path=[(5.6, 98.0), (6.0, 89.0), (5.7, 79.0), (5.4, 62.0)], height=0.26, steep=1.6, soft=2.1, grow=0.5, die=0.1),
           dict(path=[(27.4, 98.0), (28.6, 88.0), (29.2, 79.0), (29.0, 62.0)], height=0.55, steep=2.3, soft=1.8, grow=0.5, die=0.1)],
       BACK=[
           dict(path=[(44.0, 138.6), (45.6, 132.0), (47.4, 125.0), (49.6, 118.0)], height=0.22, steep=1.5, soft=2.2, grow=0.35, die=0.65),
           dict(path=[(38.6, 98.0), (40.4, 88.0), (41.2, 79.0), (41.2, 62.0)], height=0.48, steep=2.0, soft=2.3, grow=0.5, die=0.1),
           dict(path=[(47.6, 97.0), (48.6, 88.0), (49.0, 79.0), (49.0, 62.0)], height=0.28, steep=2.0, soft=2.2, grow=0.5, die=0.1)])

# Those with an edge (`ledge`): three places (cm round from the front edge, height), height, then the widths of the flat side, of the steep one,
# the hollow's depth as a share, the way out of it. The steep side lies below the line where that runs away from the front edge.
EDGED = [
    # from the neck to the front of the arm; from the collar's point to the flap; from the shoulder down
    (((5.0, 141.2), (11.4, 134.6), (19.0, 131.0)), 0.44, 3.4, 1.0, 0.45, 2.4),
    (((2.8, 137.0), (8.2, 132.6), (15.6, 130.2)), 0.30, 2.8, 0.9, 0.45, 2.0),
    (((13.0, 142.4), (15.6, 137.4), (19.8, 134.2)), 0.32, 2.4, 0.9, 0.45, 1.8),
    # in front of the arm and under it, down past the breast pocket
    (((18.6, 130.4), (20.4, 119.0), (19.8, 106.8)), 0.62, 2.6, 1.3, 0.40, 2.6),
    (((22.6, 127.0), (25.4, 117.0), (30.6, 109.6)), 0.46, 2.8, 1.1, 0.45, 2.4),
    (((16.6, 114.2), (21.0, 116.4), (25.4, 122.6)), 0.28, 2.2, 0.8, 0.45, 1.8),
    # the waist: from the side forwards and down; from the breast pocket down into it; a short one under it; from two buttons
    (((12.0, 99.6), (22.4, 103.0), (34.4, 110.4)), 0.46, 3.2, 1.0, 0.45, 2.6),
    (((14.6, 112.8), (18.8, 108.8), (24.6, 106.6)), 0.34, 2.6, 0.9, 0.45, 2.0),
    (((20.4, 97.8), (26.4, 99.4), (34.6, 103.2)), 0.30, 2.4, 0.9, 0.45, 2.0),
    (((3.6, 108.7), (8.6, 109.4), (13.6, 112.0)), 0.18, 1.8, 0.6, 0.45, 1.4),
    (((3.8, 98.6), (7.6, 101.0), (10.8, 105.2)), 0.20, 1.8, 0.6, 0.45, 1.4),
    # the back: from the shoulder blades down and inwards, the small of the back
    (((31.4, 132.0), (35.0, 119.4), (42.0, 109.6)), 0.56, 3.2, 1.1, 0.45, 2.8),
    (((37.6, 137.6), (41.0, 124.4), (47.4, 113.6)), 0.38, 3.2, 1.1, 0.45, 2.8),
    (((29.8, 110.4), (39.4, 104.6), (53.0, 103.4)), 0.42, 3.2, 1.0, 0.45, 2.6),
    (((32.6, 100.2), (39.8, 100.4), (47.6, 103.6)), 0.30, 2.8, 1.0, 0.45, 2.4)]


def hollows(a, y, rng):
    """Shallow hollows in staggered rows, no two alike, where cloth is pushed together: at the waist, under the arm, in the small of the back."""
    h = np.zeros(a.shape)
    bump = lambda v, m, s: np.exp(-((v - m) / s) ** 2)
    for i, y0 in enumerate(np.arange(96.5, 127.5, 3.3)):
        for a0 in np.arange(9.0 + 4.6 * (i % 2), 97, 9.2):               # on the back from one side to the other
            u, v = a0 + rng.uniform(-2.2, 2.2), y0 + rng.uniform(-1.0, 1.0)
            w = min(u, 102 - u)
            low = 0.30 * max(bump(v, 104.5, 7.5) * min(1, max(0, (w - 6) / 10)), bump(v, 118, 8.5) * bump(w, 26, 8), 0.7 * bump(w, 34, 5) * bump(v, 122, 8)) * np.exp(rng.normal(0, 0.35))
            if low < 0.05:
                continue
            half, lean = rng.uniform(3.8, 6.0), (0.35 if u < 30 else -0.30 * np.sign(51 - u)) + rng.normal(0, 0.28)      # they fall towards the front edge, behind towards the middle
            x = (a - u) / half
            d = -(y - v) + lean * x * half - rng.uniform(0.3, 1.2) * (x * x - 0.33)      # cm below the crease
            steep, flat = np.clip(low / 0.42, 0.7, 1.4), rng.uniform(2.6, 4.2)
            wide = np.where(d < 0, steep, flat) * np.maximum(1 - np.abs(x), 0) ** 0.8
            h = np.maximum(h, low * np.maximum(1 - x * x, 0) * np.maximum(1 - np.abs(d) / np.maximum(wide, 1e-3), 0))
    return -h + 0.3 * h.mean()


def trunk(q, side, seed=11, waist=1.0):
    """All drawn folds of one half; both halves differ a little, as they do on a person."""
    a, y = q[..., 0], q[..., 1]
    rng, h = np.random.default_rng(seed + (0 if side > 0 else 50)), np.zeros(a.shape)
    for f in FRONT + BACK:                                           # noqa: F821
        p = np.asarray(f["path"], float)
        p = p + rng.normal(0, 0.55, 2) + np.outer(np.linspace(0, 1, len(p)), rng.normal(0, 0.9, 2))
        h += fold(q.reshape(-1, 2), **dict(f, path=p, height=f["height"] * rng.uniform(0.8, 1.15) * HIGH)).reshape(a.shape)      # noqa: F821
    for line, high, *widths in EDGED:
        p = np.asarray(line, float) + rng.normal(0, 0.45, 2) + rng.normal(0, 0.45, (3, 2))
        h += ledge(a, -y, p * [1, -1], high * rng.uniform(0.8, 1.15), *widths)      # noqa: F821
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

    def drawn(at, y):
        Q = lambda a: np.stack([a, y], -1)
        return trunk(Q(at), 1) + trunk(Q(102 - at), -1) if back else trunk(Q(at), side)      # the folds of one half run out in the other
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
