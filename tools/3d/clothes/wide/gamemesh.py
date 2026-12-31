"""The wide suit's mesh. Its tie lies wide behind the fronts: on the body shapes it needs more care than the common file takes."""
import pickle

import numpy as np

from run import like

name, __name__ = __name__, "gamemesh"                                # the common file's last lines wait for what is added here
like(globals(), LEG=())                                              # its flaps lie clear of the raised thigh as they are
__name__ = name
_shapes, _grain = shapes, grain


def grain(parts, pieces):
    """The knot shows two whole drops of the paisley: unshifted, the end of one stood in the middle of its lower edge like a ring."""
    cm = _grain(parts, pieces)
    cm["tie_knot"] = cm["tie_knot"] + 4.05
    return cm


def shapes(G, pieces):
    """Where the tie would come out through the fronts that are closed over it, it goes back behind them, whole rows alike."""
    _shapes(G, pieces)
    part, q, tri, key = np.array(G["names"])[G["piece"]].astype(str), G["p"], G["tri"], seams(G)
    N0, blade = vertex_normals(q, tri, key), np.where(part == "tie_blade")[0]
    row = np.unique(G["rc"][blade, 0], return_inverse=True)[1].ravel()
    fronts = tri[(np.char.startswith(part, "front") | np.char.startswith(part, "lapel"))[tri[:, 0]]]

    def before(P, deep=3.0):
        """How far the innermost cloth of the fronts lies before each point of the tie; below 0: behind it."""
        return cast(P[blade] + [0, 0, deep], np.tile([0, 0, -1.0], (len(blade), 1)), P, fronts, 2 * deep) - deep

    plain = before(q)
    under = (plain > 0) & (plain < 2.9)
    for s, (P, _) in G["shapes"].items():
        now = before(P)
        lack = np.where(under & (now < 2.9), np.clip(np.minimum(plain, 0.35) - now, 0, 2), 0)
        back = np.zeros(row.max() + 1)
        np.maximum.at(back, row, lack)
        for _ in range(2):                                           # whole rows, and the next ones with them: a tie does not bend sharply
            back = np.maximum(back, np.convolve(np.pad(back, 1, mode="edge"), (0.3, 0.4, 0.3), "valid"))
        P[blade, 2] += back[row]
        G["shapes"][s] = (P, unit(G["n"] + vertex_normals(P, tri, key) - N0))
        print("  %s: the tie goes back by up to %.2f cm" % (s, back.max()))


if __name__ == "__main__":
    pieces = pickle.load(open(WORK + "/pieces.pkl", "rb"))
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))
    G = build(pieces, d["jacket"], d["laid"])
    pickle.dump(G, open(WORK + "/game.pkl", "wb"))
    report(G, pieces)
