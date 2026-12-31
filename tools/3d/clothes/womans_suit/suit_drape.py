"""The jacket on the woman. Step 1. A fitted jacket hangs in no folds of its own round the trunk: it is laid on the figure as it is
cut, and folds.py draws the few creases it has. The sleeves come from sleeves.py, as the man's."""
import pickle

import numpy as np

from form import BREAK_Y, LINE_Y
from hers import hers

hers(globals(), swap=[("step((X[:, 1] - 134) / 6)", "step((X[:, 1] - 124) / 6)")], main=False, PAD=0.5)


def cut():
    """The design surface, smoothed; both halves. The bust is held a little, or the smoothing flattens it."""
    h = Half()
    w = np.full(h.count, 0.012)
    w[h.hole] = 1.0
    w[h.front[-1]] = 0.3
    w[h.sleeve[1:]] = 0.01
    w[h.sleeve[-3:]] = 0.2
    w[h.low[:, 0]] = w[h.front[:, 0]] = 0.3
    return Jacket(h, h.fair(h.X, w))


def clear(J):
    """Room under the design: for the blouse, and below the waist for the skirt."""
    J.X = lift(J, J.X, matrices(), 0.55 + 0.75 * step((92 - J.X[:, 1]) / 10))
    return J


def bent(J):
    """The cut with its sleeves bent as the arms are."""
    X, slv, arm = J.X.copy(), np.zeros(J.count, bool), np.zeros((J.count, NB))
    for s in (1, -1):
        k = J.g[s]["sleeve"][1:].ravel()
        arm[k], slv[k] = arm_weights(J.X[k], s), True
    B = blend(arm[slv], matrices(**FLEX)) @ np.linalg.inv(blend(arm[slv], matrices()))
    X[slv] = np.einsum("vij,vj->vi", B[:, :3, :3], J.X[slv]) + B[:, :3, 3]
    return X


def overlap(J, p):
    """One front lies on the other from where their lapels cross down to the last button: part them there."""
    p = p.copy()
    n = normals(p, triangles(J.quads()))
    for s, a in ((1, 0.20), (-1, -0.42)):
        i = np.unique(np.r_[J.g[s]["low"].ravel(), J.g[s]["front"].ravel()])      # both at once: they share a row
        x, y, z = p[i, 0] * s, p[i, 1], p[i, 2]
        f = step((6.0 - x) / 4.0) * step((BREAK_Y + 6.3 - y) / 5) * (z < 0)
        p[i] += n[i] * (a * f)[:, None]
    return p


if __name__ == "__main__":
    import sleeves                                                   # here, because it needs this module
    J = clear(cut())
    g = bent(J)
    p = padded(overlap(J, g), at=(15.2, -1.0), size=4.8)
    folded, plain = sleeves.both(J, p)
    pickle.dump(dict(jacket=J, laid=p, design=g, sleeves=folded, plain=plain), open(WORK + "/jacket.pkl", "wb"))
