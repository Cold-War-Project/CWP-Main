"""The tunic laid on the standing figure: heavier cloth than a suit's, closed by four buttons that share the pull. Step 1."""
import pickle

import numpy as np

from base import common
from form import BREAK_Y, BUTTONS

PULL = 0.035, 0.060, 0.045, 0.030                                    # by how much each button shortens the cloth round it, from the top

common(globals(), lines=[
    ("    but = np.sqrt(x ** 2 + ((y - BUTTON_Y) / 1.0) ** 2)\n", ""),
    ("    sc -= ~es * rnd * 0.13 * np.exp(-((but / 7.0) ** 2)) * fore       # the closed button pulls\n",
     "    for at, much in zip(BUTTONS, PULL):\n        sc -= ~es * rnd * much * np.exp(-(x ** 2 + (y - at) ** 2) / 25.0) * fore\n"),
    ("0.050 * bump(y, 106, 8) * rear + 0.045 * bump(y, 108, 9) * bump(x, 16, 5) + 0.022 * bump(y, 112, 10) * fore",
     "0.030 * bump(y, 106, 8) * rear + 0.030 * bump(y, 107, 9) * bump(x, 16, 5) + 0.008 * bump(y, 110, 10) * fore"),
    ("0.030 * bump(y, 122, 8) * bump(x, 15.5, 4) + 0.022 * bump(y, 124, 9) * rear + 0.012 * bump(y, 84, 9)",
     "0.022 * bump(y, 122, 8) * bump(x, 15.5, 4) + 0.016 * bump(y, 124, 9) * rear + 0.010 * bump(y, 84, 9)"),
    # behind, the stiff cloth bridges the small of the back
    ("    lo, hi, kt = -(1.7 * soft + 0.10), 0.35 * soft + 0.10, 8 + 4000 * canvas ** 2\n",
     "    lo, hi, kt = -(1.7 * soft * (1 - 0.7 * step((pz - 1) / 5) * bump(py, 99, 14)) + 0.10), 0.35 * soft + 0.10, 8 + 4000 * canvas ** 2\n"),
    ("q = bump(X0[e][..., 1], BUTTON_Y, 1.2)", "q = sum(bump(X0[e][..., 1], at, 1.2) for at in BUTTONS)"),
    ("600.0)      # the crown of the sleeve is padded", "900.0)      # the crown of the sleeve is padded, the front has canvas in it"),
    # the left front lies on the right one up to where the lapels part
    ("step((121 - y) / 6) * (z < 0)", "step((BREAK_Y + 3.0 - y) / 5) * (z < 0)")])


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
    pickle.dump(dict(jacket=J, laid=p, design=g, sleeves=folded, plain=plain), open(WORK + "/jacket.pkl", "wb"))      # noqa: F821


if __name__ == "__main__":
    import suit_drape                                                # so that the pickle names the modules, not __main__
    suit_drape.main()
