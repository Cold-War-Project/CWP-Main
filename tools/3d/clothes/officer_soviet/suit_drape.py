"""The closed tunic laid on the standing figure: as the western one, with five buttons and with the neck line held where the collar
will be sewn on. Step 1."""
import numpy as np

from base import common

MINE = [("p[i] += n[i] * (a * f)[:, None]", "p[i] += n[i] * (a * f * (1 - 0.4 * step((y - 134) / 8) * (a < 0)))[:, None]"),      # both fronts carry one collar
        ('for k in ("low", "front"):\n            i = np.unique(J.g[s][k])', 'for i in (np.unique(np.r_[J.g[s]["low"].ravel(), J.g[s]["front"].ravel()]),):')]      # one row belongs to both
common(globals(), of="officer_west", PULL=(0.012, 0.022, 0.036, 0.050, 0.030),
       lines=[('common(globals(), lines=[\n    ("    but', 'common(globals(), lines=MINE + [\n    ("    but'), ("(BREAK_Y + 3.0 - y) / 5", "(BREAK_Y + 6.0 - y) / 5")])


def cut():
    """The design surface, smoothed; both halves. The cloth between chest and neck line is left to find its form."""
    h = Half()                                                       # noqa: F821
    y = h.X[:, 1]
    w = np.full(h.count, 0.012)
    top = np.unique(h.front[:, :-1])
    w[top] *= 10 ** (-3 * step((y[top] - 133) / 7))                  # noqa: F821
    w[h.hole] = 1.0
    w[h.front[-1]] = 3.0
    w[h.sleeve[1:]] = 0.01
    w[h.sleeve[-3:]] = 0.2
    w[h.low[:, 0]] = 0.3
    w[h.front[:, 0]] = 1000.0
    w[h.back[-1, h.nf + 1:]] = 10.0
    return Jacket(h, h.fair(h.X, w))                                 # noqa: F821


if __name__ == "__main__":
    import suit_drape                                                # so that the pickle names the modules, not __main__
    suit_drape.main()
