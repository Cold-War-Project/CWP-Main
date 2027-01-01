"""The Zhongshan tunic laid on the standing figure: it hangs loose, closed by five buttons, and is held at the neck line, where the
collar will be sewn on. Step 1."""
import pickle

import numpy as np

from form import BUTTONS
from garment import common

PULL = 0.010, 0.018, 0.026, 0.034, 0.020                             # by how much each button shortens the cloth round it, from the top

common(globals(), PAD=0.35, SAG=(0.55, 3.0), lines=[
    ("    but = np.sqrt(x ** 2 + ((y - BUTTON_Y) / 1.0) ** 2)\n", ""),
    ("    sc -= ~es * rnd * 0.13 * np.exp(-((but / 7.0) ** 2)) * fore       # the closed button pulls\n",
     "    for at, much in zip(BUTTONS, PULL):\n        sc -= ~es * rnd * much * np.exp(-(x ** 2 + (y - at) ** 2) / 25.0) * fore\n"),
    ("0.050 * bump(y, 106, 8) * rear + 0.045 * bump(y, 108, 9) * bump(x, 16, 5) + 0.022 * bump(y, 112, 10) * fore",
     "0.026 * bump(y, 106, 8) * rear + 0.030 * bump(y, 107, 9) * bump(x, 16, 5) + 0.010 * bump(y, 110, 10) * fore"),
    ("q = bump(X0[e][..., 1], BUTTON_Y, 1.2)", "q = sum(bump(X0[e][..., 1], at, 1.2) for at in BUTTONS)"),
    # the left front lies on the right one all the way up; both carry one collar, so they part less there
    ('        for k in ("low", "front"):\n            i = np.unique(J.g[s][k])', '        for i in (np.unique(np.r_[J.g[s]["low"].ravel(), J.g[s]["front"].ravel()]),):'),
    ("step((121 - y) / 6) * (z < 0)", "(z < 0) * (1 - 0.4 * step((y - 134) / 8) * (a < 0))")])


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


def main():
    import sleeves
    J = clear(cut())                                                 # noqa: F821
    p, g = lay(J)                                                    # noqa: F821
    p = overlap(J, open_folds(J, p))                                 # noqa: F821
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    ball = np.exp(-(((x - 18) / 4) ** 2 + ((y - 139.8) / 4) ** 2 + ((z + 7) / 4) ** 2))      # the shoulder comes forward here when the arms do
    gap = 0.45 + 0.40 * step((y - 128) / 8) + 0.95 * ball + 0.35 * step((y - 112) / 6) * step((132 - y) / 4) * (x > 19)      # noqa: F821
    p = padded(lift(J, p, matrices(**FLEX), gap))                    # noqa: F821
    folded, plain = sleeves.both(J, p)
    pickle.dump(dict(jacket=J, laid=tailored(J, p, *SAG), design=g, sleeves=folded, plain=plain), open(WORK + "/jacket.pkl", "wb"))      # noqa: F821


if __name__ == "__main__":
    import suit_drape                                                # so that the pickle names the modules, not __main__
    suit_drape.main()
