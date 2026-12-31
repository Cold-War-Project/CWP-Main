"""The folds of the woman's jacket. A fitted jacket has few: the four buttons pull a little, the waist creases at the sides and in
the small of the back, the cloth drapes round the armholes, and below the waist it falls in soft flutes over the hips.
Positions as in the common folds.py: cm from the front edge round the body (side seam to the back at 25 in the waist and at 30 to 32
elsewhere, centre back at 38 and 47 to 52), height above the ground."""
import numpy as np

from form import BUTTONS, LINE_Y
from hers import hers

QUIET = 0.72                                                         # how high the folds stand, of what is written here: she is well fitted


hers(globals(),
     FRONT=[dict(f, height=f["height"] * QUIET) for f in [
         # the buttons pull
         dict(path=[(3.2, 116.9), (6.0, 117.9), (9.2, 118.5), (12.0, 117.8)], height=0.12, steep=0.7, soft=1.6, grow=0.3, die=0.7),
         dict(path=[(3.2, 111.0), (6.0, 111.9), (9.0, 113.0), (12.6, 113.2)], height=0.15, steep=0.7, soft=1.6, grow=0.3, die=0.7),
         dict(path=[(3.4, 104.7), (7.5, 105.6), (12.0, 107.0), (16.5, 109.2)], height=0.20, steep=0.7, soft=1.7, grow=0.26, die=0.7),
         dict(path=[(3.4, 103.4), (7.0, 101.9), (11.5, 100.8), (16.8, 100.7)], height=0.20, steep=1.6, soft=0.7, grow=0.28, die=0.7),
         dict(path=[(3.4, 97.6), (7.5, 96.2), (12.5, 95.0), (18.0, 94.6)], height=0.17, steep=1.7, soft=0.8, grow=0.3, die=0.7),
         # drape in front of the arm
         dict(path=[(12.4, 127.5), (13.7, 122.5), (15.2, 117.0), (15.7, 111.5)], height=0.30, steep=2.1, soft=1.4, grow=0.3, die=0.75),
         # creases at the side of the waist
         dict(path=[(12.8, 105.6), (17.0, 104.5), (21.5, 104.8), (26.0, 106.4)], height=0.25, steep=0.5, soft=1.2, grow=0.45, die=0.5),
         dict(path=[(14.5, 101.7), (18.5, 100.5), (22.5, 100.7), (27.5, 102.3)], height=0.21, steep=0.55, soft=1.2, grow=0.45, die=0.5),
         dict(path=[(16.4, 108.9), (20.0, 107.9), (24.5, 108.6)], height=0.13, steep=0.5, soft=1.1, grow=0.45, die=0.5),
         # flutes over the hip: these run past the hem
         dict(path=[(20.6, 97.5), (21.8, 91.5), (22.6, 85.0), (23.0, 70.0)], height=0.42, steep=2.3, soft=2.1, grow=0.5, die=0.1),
         dict(path=[(26.6, 98.0), (28.8, 91.5), (30.2, 85.0), (30.8, 70.0)], height=0.40, steep=2.2, soft=1.9, grow=0.5, die=0.1)]],
     BACK=[dict(f, height=f["height"] * QUIET) for f in [
         # small of the back
         dict(path=[(25.5, 106.8), (29.0, 105.0), (33.0, 104.1), (36.8, 104.3)], height=0.27, steep=0.6, soft=1.4, grow=0.5, die=0.5),
         dict(path=[(26.6, 102.7), (30.2, 101.0), (34.2, 100.3), (38.2, 100.9)], height=0.22, steep=0.6, soft=1.4, grow=0.5, die=0.5),
         dict(path=[(28.0, 109.9), (31.5, 108.7), (35.8, 108.3)], height=0.14, steep=0.6, soft=1.3, grow=0.5, die=0.5),
         # drape behind the arm
         dict(path=[(31.0, 128.0), (32.0, 122.5), (33.4, 117.0), (35.6, 111.0)], height=0.32, steep=0.9, soft=1.9, grow=0.25, die=0.75),
         dict(path=[(34.4, 131.0), (35.4, 125.0), (37.0, 119.0), (39.0, 113.5)], height=0.16, steep=1.0, soft=2.0, grow=0.3, die=0.7),
         # flutes
         dict(path=[(35.6, 98.0), (38.6, 91.5), (40.6, 85.0), (41.4, 70.0)], height=0.36, steep=2.3, soft=2.1, grow=0.5, die=0.1)]])


def creases(q, use, quiet, side, reach=0.12, much=0.85, back=False, cell=0.25, **how):
    """Heights of the finer creases of one front (side 1 or -1) or of the back (side 0), as in the common file, with the places of
    this cut: under the arms, in the waist, round the buttons."""
    from scipy.ndimage import map_coordinates
    from scipy.spatial import cKDTree
    p = q[use]
    lo = p.min(0) - cell
    n = np.ceil((p.max(0) + cell - lo) / cell).astype(int) + 1
    y, at = np.meshgrid(lo[1] + np.arange(n[1]) * cell, lo[0] + np.arange(n[0]) * cell, indexing="ij")
    far, k = cKDTree(p).query(np.stack([at, y], -1), k=4)
    on = far[..., 0] < 0.8 * cell
    w = 1 / (far + 0.02) ** 2
    quiet = (quiet[use][k] * w).sum(-1) / w.sum(-1) * np.clip((128 - y) / 7, 0, 1) * on
    bump = lambda a, m, s: np.exp(-((a - m) / s) ** 2)
    base = 0.001 + 0.002 * np.clip((y - 88) / 8, 0, 1)
    if back:                                                         # x runs from side seam to side seam, MIDDLE is the centre back
        both = lambda m, s: bump(at, m, s) + bump(at, 2 * MIDDLE - m, s)
        across = base + 0.020 * both(MIDDLE - 14, 4) * bump(y, 115, 7)
        upright = base + 0.024 * bump(at, MIDDLE, 12) * bump(y, 103, 5) + 0.016 * both(MIDDLE - 12, 5) * bump(y, 102.5, 5)
        slant = np.zeros_like(at)
    else:
        across = base + 0.018 * (bump(at, 15, 4) * bump(y, 114, 7) + bump(at, 25, 4) * bump(y, 113, 7))
        upright = base + 0.027 * bump(at, 19, 7) * bump(y, 103, 5)
        slant = np.zeros_like(at)
        for b in BUTTONS:                                            # length round each button, so that folds run out from it
            dx, dy = at - 1.8, y - b
            r = np.hypot(dx, dy) + 1e-6
            pull = 0.020 * bump(r, 5, 4)
            across, upright, slant = across + pull * (dy / r) ** 2, upright + pull * (dx / r) ** 2, slant - pull * dx * dy / r ** 2
    extra = np.stack([across, upright, slant], -1) * much * quiet[..., None]
    how = dict(dict(bend=80.0, seed=5 + (side < 0) * 4 + back * 9), **how)
    h = crumple(np.stack([at, y], -1), on, extra, reach * quiet, **how)
    r, c = (np.where(use, q[..., 1], lo[1]) - lo[1]) / cell, (np.where(use, q[..., 0], lo[0]) - lo[0]) / cell
    return map_coordinates(h, [r, c], order=3, mode="nearest") * use


MIDDLE = 45.0                                                        # the centre back's place on the sheet of the back


def draped(x, down, folds_):
    """Heights of long soft folds on hanging cloth: x cm across, `down` cm down; each fold: its line, height, flat side, steep side."""
    h = np.zeros(x.shape)
    for line, high, flat, steep in folds_:
        line = np.asarray(line, float)
        # `ledge` lays its steep side below a line that runs across; these run down, so its axes are exchanged
        h += ledge(down, x, line[:, ::-1], high, flat, steep, 0.45, 1.6 * steep)
    from scipy.ndimage import gaussian_filter
    return gaussian_filter(h, 1.0, mode="nearest") if h.ndim > 1 else h      # on a grid; bake.py asks for single points


# On the skirt, as (cm round from the middle of the front, cm down from its upper edge, which lies 20 cm under the jacket): two long
# flutes in front of each thigh, drags from the hip bone inwards, soft hollows under the seat. Hers left and right differ a little.
SKIRT = [([(9.6, 17), (11.4, 36), (11.0, 62)], 0.36, 5.0, 2.2), ([(-10.2, 17), (-11.9, 38), (-11.6, 62)], 0.33, 5.0, 2.2),
         ([(3.4, 22), (4.6, 40), (4.2, 60)], 0.20, 4.2, 2.6), ([(-4.4, 20), (-5.0, 38), (-4.9, 58)], 0.22, 4.4, 2.4),
         ([(17.6, 15), (18.6, 34), (18.8, 62)], 0.30, 4.6, 2.4), ([(-17.2, 15), (-18.9, 36), (-18.4, 62)], 0.32, 4.6, 2.4),
         ([(30.0, 20), (30.8, 38), (30.4, 62)], 0.30, 5.0, 2.4), ([(-29.6, 20), (-31.0, 38), (-30.6, 62)], 0.28, 5.0, 2.4),
         ([(38.0, 26), (39.0, 42), (38.6, 60)], 0.22, 4.4, 2.4), ([(-38.6, 26), (-39.4, 44), (-39.0, 60)], 0.24, 4.4, 2.4)]
LAP = [([(-13.0, 24.0), (-5.5, 26.4), (1.0, 25.4)], 0.13, 2.4, 1.1), ([(0.5, 27.6), (6.5, 28.4), (13.6, 25.6)], 0.14, 2.6, 1.1),
       ([(-12.0, 30.2), (-6.0, 31.8), (-0.5, 31.2)], 0.09, 2.4, 1.2), ([(26.0, 33.0), (33.0, 35.4), (41.0, 34.2)], 0.15, 3.0, 1.4),
       ([(-42.0, 34.6), (-34.0, 35.8), (-26.5, 33.4)], 0.14, 3.0, 1.4)]


def skirt_folds(P):
    """Heights on the grid of the skirt (rows down, columns round from the middle of the back over her left side)."""
    round_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[len(P) // 2], axis=0), axis=1))]
    x = np.broadcast_to(round_[-1] / 2 - round_, P.shape[:2])
    down = P[:1, :1, 1] - P[..., 1]
    h = draped(x, down, SKIRT)
    for line, high, flat, steep in LAP:                              # creases of sitting, level in the lap and under the seat
        h += ledge(x, down, line, high, flat, steep, 0.5, 2.0)
    return h * np.clip((round_[-1] / 2 - np.abs(x)) / 4, 0, 1)       # none across the seam behind


# On the blouse, as (x, cm down from the throat): it is drawn from the collar to the bust.
BLOUSE = [([(2.0, 3.0), (3.4, 9.0), (4.4, 17.0)], 0.13, 1.5, 0.7), ([(-2.1, 3.0), (-3.5, 9.5), (-4.3, 17.0)], 0.12, 1.5, 0.7),
          ([(3.6, 1.5), (5.4, 7.0), (6.8, 14.0)], 0.13, 1.6, 0.8), ([(-3.7, 1.5), (-5.6, 7.0), (-6.9, 14.0)], 0.13, 1.6, 0.8),
          ([(1.6, 12.0), (2.2, 17.0), (1.9, 23.0)], 0.10, 1.2, 0.7), ([(-1.7, 11.0), (-2.4, 16.0), (-2.0, 22.0)], 0.10, 1.2, 0.7)]


def blouse_folds(P):
    return draped(P[..., 0], 134.0 - P[..., 1], BLOUSE)
