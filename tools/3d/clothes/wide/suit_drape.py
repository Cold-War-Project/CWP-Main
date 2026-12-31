"""The wide suit on the figure: a thicker pad in the shoulder, its end built out to a corner, and a waist that keeps its cut."""
import pickle

import numpy as np
from scipy.ndimage import gaussian_filter

from run import like

like(globals(), PAD=0.9)


def tailored(J, X, sag=0.30, soft=5.0):
    """The trunk below the chest, nearer to its cut and smooth. Cloth that hangs freely sinks into a waist as narrow as this one
    and lies over the hip in a ledge, which the few triangles of the game mesh turn into a hard corner; a canvas and a lining
    prevent that. sag: how much of the sinking stays, all of it at the front edge, where button and overlap have their place;
    soft: width of the smoothing (grid lines of 0.6 cm). The creases come later, from folds.py."""
    X, a, b = X.copy(), J.g[1]["low"], J.g[-1]["low"]
    g = np.c_[a, b[:, -2::-1]]                                       # from front edge to front edge round the back
    way = np.r_[0, np.cumsum(np.linalg.norm(np.diff(J.X[g], axis=1), axis=2).mean(0))]
    near = np.exp(-(np.minimum(way, way[-1] - way) / 6.0) ** 2)
    sunk = np.stack([gaussian_filter(d, soft, mode="nearest") for d in np.moveaxis(X[g] - J.X[g], -1, 0)], -1)
    t = step((J.X[g][..., 1:2] - 111) / 10)                          # the chest stays as it was laid
    X[g] = t * X[g] + (1 - t) * (J.X[g] + sunk * (sag + (1 - sag) * near)[None, :, None])
    return X


def squared(X, s, at=(21.2, 141.6, -1.0), out=(0.75, 0.27), over=3.5):
    """The end of the shoulder built out to a corner, the same on trunk and sleeves (from the field uniforms' `shaped`, smaller): with
    crossed arms it was as round as a ball. at: where; out: cm outwards and up; over: how far it reaches."""
    k = np.exp(-(np.linalg.norm((X - np.multiply(at, [s, 1, 1])) * [1, 1, 0.7], axis=-1, keepdims=True) / over) ** 2)
    return X + k * np.array([out[0] * s, out[1], 0])


if __name__ == "__main__":
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))
    d["laid"] = tailored(d["jacket"], d["laid"])
    for s in (1, -1):
        d["laid"] = squared(d["laid"], s)
        for k in ("sleeves", "plain"):
            d[k][s] = squared(d[k][s], s)
    pickle.dump(d, open(WORK + "/jacket.pkl", "wb"))
