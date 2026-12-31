"""The wide suit's mesh. Its tie has the paisley, whose drops are to sit whole on the knot."""
import pickle

import numpy as np

from run import like

name, __name__ = __name__, "gamemesh"                                # the common file's last lines wait for what is added here
like(globals(), LEG=(), SUNK=(0.15, 0, 0),                           # its flaps lie clear of the raised thigh as they are, and its fronts of the collar
     PATTERN=None, SIDES=0)                                          # made before the others had these two; they would do it good as well
__name__ = name
_grain = grain


def grain(parts, pieces):
    """The knot shows two whole drops of the paisley: unshifted, the end of one stood in the middle of its lower edge like a ring."""
    cm = _grain(parts, pieces)
    cm["tie_knot"] = cm["tie_knot"] + 4.05
    return cm


if __name__ == "__main__":
    pieces = pickle.load(open(WORK + "/pieces.pkl", "rb"))
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))
    G = build(pieces, d["jacket"], d["laid"])
    pickle.dump(G, open(WORK + "/game.pkl", "wb"))
    report(G, pieces)
