"""The folds on the front of a tunic that is cut close: two soft pulls on each side of the waist button, and of the suit's own folds about
half. At their full depth they ran as many near-level waves down to the hem, and the white tunic looked crumpled. The dart's seam
holds the cloth flat, so they fade towards it: the small creases to nothing, the wide pulls to less than half.

The game's points lie almost 4 cm apart. Where one of their rows ran along the bottom of a pull, the mesh had an edge there that showed as a thin
level line. So the mesh gets the pulls' soft form only, and the texture the rest."""
import numpy as np
from scipy.ndimage import gaussian_filter

import folds
from form import BUTTON_Y

# As in folds.py: cm round the body from the front edge, height; drawn for a button at 107.4
PULLS = [dict(path=[(3.6, 109.0), (8.0, 111.4), (13.0, 115.6), (17.4, 122.0)], height=0.62, steep=1.4, soft=2.6, grow=0.34, die=0.66),
         dict(path=[(3.8, 104.6), (8.4, 101.6), (14.0, 98.6), (21.0, 96.6)], height=0.64, steep=2.6, soft=1.4, grow=0.32, die=0.68)]
TRUNK, CREASES, SKIRT = 0.60, 0.42, 0.12                             # how much is left of the drawn folds, of the fine creases, and of those below the waist
CLEAR, WIDE, LEFT = 2.6, 3.6, 0.40                                   # cm from the dart where creases and where pulls have their full height; what a pull keeps on it
STARTS = 4                                                           # the first folds of folds.FRONT start at the button too: ours take their place
NARROW = 1.2                                                         # and the others are nowhere steeper than over this width (cm): thinner ones looked like scratches
MESH = 1.9                                                           # cm over which the mesh's part is smoothed: half the way between its rows


def soft(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def front_folds(P, at, use, quiet, side, dart):
    """(large, small) folds of one front. P: its points; at: where they lie, as above; use, quiet: which exist, how much each may move;
    dart: its line as (x, y) on the figure."""
    kept, folds.FRONT = folds.FRONT, [dict(f, steep=max(f["steep"], NARROW), soft=max(f["soft"], NARROW)) for f in folds.FRONT[STARTS:]]
    big = TRUNK * folds.trunk(at, side, waist=0.6)
    folds.FRONT = kept
    small = (SKIRT + (CREASES - SKIRT) * soft((at[..., 1] - 88) / 9)) * folds.creases(at, use, quiet, side)
    q, pulled = at.reshape(-1, 2), np.zeros(big.shape)
    rng = np.random.default_rng(21 + (side > 0))
    for f in PULLS:                                                  # both sides differ a little
        p = np.asarray(f["path"], float) + [0, BUTTON_Y - 107.4] + np.outer(np.linspace(0, 1, len(f["path"])), rng.normal(0, 0.5, 2))
        pulled += folds.fold(q, **dict(f, path=p, height=f["height"] * rng.uniform(0.85, 1.1))).reshape(big.shape)
    cell = [np.nanmedian(np.linalg.norm(np.diff(P, axis=a), axis=-1)) for a in (0, 1)]
    pulled = gaussian_filter(pulled, [0.5 / c for c in cell], mode="nearest")
    line = np.array([q[np.nanargmin(np.linalg.norm(np.where(use[..., None], P, 1e3)[..., :2] - [x * side, y], axis=-1))] for x, y in dart])
    line = np.r_[line[:1] + [0, 4.0], line, line[-1:] - [0, 3.0]]      # the folds need some room above and below it
    away = folds.beside(q, line)[0].reshape(big.shape)
    near = soft((away - 0.2) / (CLEAR - 0.2))
    large = (big * near + pulled * (LEFT + (1 - LEFT) * soft((away - 0.2) / (WIDE - 0.2)))) * quiet
    even = lambda a: gaussian_filter(np.where(use, a, 0), [MESH / c for c in cell], mode="nearest")
    rest = np.where(use, even(large) / np.maximum(even(np.ones(large.shape)), 1e-3), 0) * quiet
    return rest, small * near + large - rest
