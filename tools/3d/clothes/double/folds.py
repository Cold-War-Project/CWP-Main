"""The folds of the double-breasted suit's trunk that are drawn by hand. The man's movement (suit_drape.trunk_folds) has left the creases round
buttons and armholes; here come the large forms between them. The same place has the same height on every piece, whichever it is: both
fronts lie one on the other, and the side seams are sewn.

In front they are few, deep and uneven, as on the game's own double-breasted coats: on each part one strong fold, perhaps a low one beside it, and
quiet cloth between. Many soft ones of one size, or paint where no fold is, looked blotched or like satin on light cloth and like nothing at all on
navy."""
from functools import lru_cache

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

from garment import common
from surface import spline

common(globals())

# Places: cm round the body from the middle of the front, or of the back; to the wearer's left more, to the right less; and the height. No fold has
# its like on the other side: nobody stands or buttons evenly.
#
# In front: the fold's edge as (place, height, cm it stands out there, how wide the fold is there), then on which side of it the cloth falls steeply into the
# crease (1: to the right of the way the edge runs, -1: to the left), and widths if they are not the usual ones (see `pleat`).
PLEATS = [
    # his left: the waist is taken in at the side, and from there the cloth fans out to the front in three rolls: the deepest level to the row of buttons, one
    # up over the chest, one below
    ([(31.0, 110.2, 0, 1.1), (25.0, 109.0, 0.80, 1.15), (18.4, 107.6, 0.95, 1.1), (12.8, 105.4, 0.55, 0.9), (8.6, 104.6, 0, 0.7)], -1, dict(flat=3.0, steep=1.7)),
    ([(30.0, 114.2, 0, 1.0), (24.2, 114.0, 0.56, 1.1), (18.9, 115.4, 0.66, 1.1), (14.6, 118.6, 0.34, 0.9), (12.2, 121.4, 0, 0.7)], -1, dict(flat=3.4, steep=1.7)),
    ([(30.5, 106.4, 0, 1.0), (24.6, 104.6, 0.55, 1.0), (18.8, 102.6, 0.58, 1.0), (14.2, 101.2, 0.24, 0.8), (10.8, 101.0, 0, 0.6)], -1, dict(flat=2.4, steep=1.5, out=2.0)),
    # the button that closes the coat holds the panel: two pulls spread from it, one under the other button into that roll, a short one down towards the
    # lower button. It ends before the cloth that lies stiff round that one, or it hooks round the button
    ([(-5.6, 106.0, 0, 0.6), (-1.5, 105.2, 0.30, 0.9), (3.5, 104.3, 0.40, 1.0), (8.5, 104.0, 0.24, 1.0), (12.0, 104.4, 0, 0.8)], 1, dict(flat=3.0, steep=1.5)),
    ([(-5.0, 104.8, 0, 0.5), (-2.2, 102.9, 0.32, 0.8), (0.9, 101.1, 0.42, 1.0), (3.8, 99.7, 0.24, 0.9), (6.2, 99.0, 0, 0.7)], 1, dict(flat=2.6, steep=1.4, out=2.2)),
    # out of the armhole one hangs down in front of the arm
    ([(20.4, 130.0, 0, 0.7), (19.2, 126.0, 0.55, 1.0), (17.9, 121.6, 0.50, 1.0), (17.4, 117.6, 0, 0.9)], 1, dict(flat=2.8, steep=1.5)),
    # the skirt drops from the front end of the flap: thin and shallow where it comes out from under that, or it has a blunt end like a finger's
    ([(9.4, 91.5, 0, 0.3), (10.0, 87.5, 0.20, 0.45), (11.2, 81.5, 0.58, 0.8), (12.4, 74.0, 0.92, 1.05), (13.2, 60.0, 1.02, 1.25)], -1, dict(flat=3.4, steep=3.0, out=3.0, dip=0.25, hangs=True)),
    # his right: the same button pulls up to the armpit, deep and long
    ([(-9.3, 108.8, 0, 0.6), (-12.2, 112.6, 0.55, 0.9), (-16.0, 118.2, 0.88, 1.15), (-19.4, 124.8, 0.55, 1.1), (-20.9, 129.4, 0, 0.8)], -1, dict(flat=3.2, steep=1.7)),
    # and lower round the waist to the side, dying away behind the seam
    ([(-10.0, 102.0, 0, 0.6), (-14.6, 101.4, 0.45, 0.9), (-20.4, 103.0, 0.82, 1.1), (-25.6, 105.6, 0.56, 1.1), (-30.6, 108.2, 0.20, 1.0), (-36.0, 110.6, 0, 0.8)], -1, dict(flat=3.0, steep=1.6)),
    # the chest, from the armhole under the lapel's point to the top button
    ([(-20.2, 134.0, 0, 0.8), (-16.8, 129.4, 0.50, 1.1), (-13.4, 124.2, 0.42, 0.9), (-11.3, 120.6, 0, 0.6)], 1, dict(flat=3.0, steep=1.6)),
    # the skirt on this side from the middle of the flap
    ([(-14.2, 91.5, 0, 0.3), (-14.7, 87.0, 0.26, 0.45), (-15.1, 81.0, 0.66, 0.8), (-15.0, 73.5, 1.02, 1.0), (-14.4, 60.0, 1.12, 1.15)], 1, dict(flat=3.4, steep=3.0, out=3.2, dip=0.25, hangs=True))]
FINE = 0.28                                                          # no edge in worsted is sharper: so far (cm) it is evened out
MESH = 1.1                                                           # and the game's mesh, whose points stand further apart than a crease is wide, has only the broad form of it; the rest is relief
BACK = [
    # from the collar over the blades to below the arm
    dict(path=[(4.8, 141.5), (9.6, 135.5), (14.0, 128.5), (17.2, 120.0)], height=0.34, steep=3.2, soft=1.5, grow=0.40, die=0.60),
    dict(path=[(-3.8, 138.5), (-8.0, 131.5), (-13.0, 125.0), (-17.6, 120.6)], height=0.40, steep=1.4, soft=3.2, grow=0.40, die=0.60),
    # the room for the arms hangs down behind them: a long fold to the waist, and a shorter one beside it
    dict(path=[(18.8, 132.0), (16.6, 122.0), (12.8, 112.0), (7.4, 102.5)], height=0.60, steep=1.1, soft=3.0, grow=0.35, die=0.60),
    dict(path=[(-18.9, 136.0), (-16.8, 125.0), (-12.4, 113.5), (-5.4, 103.5)], height=0.66, steep=2.9, soft=1.0, grow=0.35, die=0.60),
    dict(path=[(12.8, 127.0), (10.6, 119.5), (7.4, 112.0), (3.0, 105.8)], height=0.34, steep=1.1, soft=2.6, grow=0.45, die=0.55),
    dict(path=[(-11.4, 133.0), (-9.8, 123.5), (-6.8, 114.5), (-2.2, 107.8)], height=0.30, steep=2.6, soft=1.1, grow=0.45, die=0.55),
    # the small of the back sinks together
    dict(path=[(14.8, 108.6), (8.4, 104.0), (1.0, 102.0), (-6.6, 103.4)], height=0.44, steep=0.9, soft=2.3, grow=0.35, die=0.50),
    dict(path=[(-14.9, 105.4), (-9.0, 100.0), (-1.8, 97.4), (5.8, 98.2)], height=0.44, steep=2.3, soft=0.9, grow=0.35, die=0.50),
    dict(path=[(14.4, 101.0), (10.4, 96.8), (5.4, 94.6), (-0.4, 94.8)], height=0.30, steep=0.8, soft=2.1, grow=0.40, die=0.55),
    # the skirt falls from the seat
    dict(path=[(6.6, 95.0), (8.4, 86.5), (9.4, 77.0), (9.6, 62.0)], height=0.32, steep=1.8, soft=3.0, grow=0.5, die=0.2),
    dict(path=[(-9.6, 93.0), (-11.2, 84.5), (-12.0, 76.0), (-12.2, 62.0)], height=0.34, steep=3.0, soft=1.8, grow=0.5, die=0.2),
    dict(path=[(-1.8, 91.0), (-1.4, 83.5), (-1.4, 75.0), (-1.8, 62.0)], height=0.16, steep=2.4, soft=1.6, grow=0.5, die=0.2)]


def places(J, X):
    """For each half, for all points of the mesh: cm round the body from the middle of the front, and from the middle of the back; to the
    wearer's left counts as more, to the right as less. Both fronts so have the same places where they lie one over the other."""
    out = {}
    for s in (1, -1):
        low, front, back = (J.g[s][k] for k in ("low", "front", "back"))
        def run(g):
            return np.c_[np.zeros(len(g)), np.cumsum(np.linalg.norm(np.diff(X[g], axis=1), axis=2), 1)]
        def middle(g, a):                                            # the front's middle: where x is 0, or as far before the first point as that lies outside it
            x = X[g][..., 0] * s
            return np.array([np.interp(0, q[:30], r[:30]) if q[0] < 0 else -q[0] for q, r in zip(x, a)])[:, None]
        S, V = np.zeros(J.count), np.zeros(J.count)
        r = run(low)
        at = r - middle(low, r)
        mid = at[:, -1:]
        S[low], V[low] = at, mid - at
        r = run(front)
        S[front] = r - middle(front, r)
        V[front] = mid[-1] - S[front]
        r = run(back)
        V[back] = r[:, -1:] - r
        S[back] = mid[-1] - V[back]
        out[s] = np.stack([s * S, s * V], 1)
    return out


def pleat(q, path, side, flat=3.2, steep=1.6, dip=0.5, out=2.4, hangs=False):
    """Height at places q (n, 2) of one fold as cloth has it where it is pulled: a round roll with a long slope behind it and a short one before it, which
    falls more and more steeply into a crease, and the way out of that. Their widths are in cm, times the path's fourth number. dip: the crease's
    depth as a share of the height. hangs: cloth that only hangs has no crease there, it goes up and down in a round wave."""
    c = spline(np.asarray(path, float), 80)
    far = (flat + steep + out) * c[:, 3].max()
    m = ((q > c[:, :2].min(0) - far) & (q < c[:, :2].max(0) + far)).all(1)
    h = np.zeros(len(q))
    way = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[:, :2], axis=0), axis=1))]
    dist, left, share = beside(q[m], c[:, :2])                       # noqa: F821
    high, wide = (np.interp(share, way / way[-1], v) for v in (np.maximum(c[:, 2], 0), np.maximum(c[:, 3], 0.2)))
    z = -left * dist * side / wide
    rise, fall, leave = np.clip(1 + z / flat, 0, 1), np.clip(z / steep, 0, 1), np.clip(1 - (z - steep) / out, 0, 1)
    wave = lambda x: 0.5 - 0.5 * np.cos(np.pi * x)
    down, up = (wave(fall), wave(leave)) if hangs else (1 - np.cos(np.pi / 2 * fall), leave ** 1.5)
    h[m] = high * np.where(z < 0, wave(rise), np.where(z < steep, 1 - (1 + dip) * down, -dip * up))
    return h


def hollow(q, path, wide, deep, steep=0.34, at=0.5):
    """Height (below 0) at places q (n, 2) of one hollow with pointed ends: cloth pushed together along a tube does not lie in rolls but in such hollows, each
    beside the gap between two others, and what stands between them is a sharp thin edge. path: its line from end to end; wide, deep: cm where it is
    widest, `at` a share of the line; steep: where across it is deepest, as a share from the left of the way the line runs."""
    c = spline(np.asarray(path, float), 80)
    m = ((q > c.min(0) - wide) & (q < c.max(0) + wide)).all(1)
    h = np.zeros(len(q))
    dist, left, share = beside(q[m], c)                              # noqa: F821
    full = np.sin(np.pi * np.clip(share, 0, 1) ** (np.log(0.5) / np.log(at))) ** 0.75
    z = np.clip(0.5 - left * dist / np.maximum(wide * full, 1e-3), 0, 1) ** (np.log(0.5) / np.log(steep))
    h[m] = -deep * full * 4 * z * (1 - z)
    return h


@lru_cache(None)
def front(cell=0.15, x0=-42.0, y0=56.0, wide=84.0, high=96.0):
    """All PLEATS on one even sheet: as the cloth has them, and as the mesh does."""
    x, y = x0 + np.arange(int(wide / cell) + 1) * cell, y0 + np.arange(int(high / cell) + 1) * cell
    q = np.stack(np.meshgrid(x, y), -1)
    h = sum(pleat(q.reshape(-1, 2), path, side, **how) for path, side, how in PLEATS).reshape(q.shape[:2])
    return tuple(gaussian_filter(h, cm / cell, mode="nearest") for cm in (FINE, MESH)), lambda s, v: np.stack([(v - y0) / cell, (s - x0) / cell])


def trunk(at, quiet):
    """All drawn folds at places at (rows, columns, 3): cm from the front's middle, cm from the back's middle, height. quiet: 0..1 (rows, columns), how
    much of them there may be. Returns what the mesh has of them, and what only the relief has."""
    S, V, y = np.moveaxis(at, -1, 0).reshape(3, -1)
    near = lambda x, far: (lambda t: t * t * (3 - 2 * t))(np.clip((far - np.abs(x)) / 6, 0, 1))      # far: there they have died away, before they come to where the places jump
    (fine, broad), to = front()
    fine, broad = (map_coordinates(h, to(S, y), order=1, mode="nearest") * near(S, 39.0) for h in (fine, broad))
    back = near(V, 30.0) * sum(fold(np.c_[V, y], **k) for k in BACK)      # noqa: F821
    return ((a.reshape(at.shape[:2]) * quiet) for a in (back + broad, fine - broad))
