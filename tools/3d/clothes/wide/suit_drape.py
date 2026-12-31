"""The wide suit on the figure: a thicker pad in the shoulder, its end built out to a corner, and its narrow waist nearer to the cut."""
import pickle

import numpy as np

from run import like

like(globals(), PAD=0.9, SAG=(0.30, 5.0))


def squared(X, s, at=(21.2, 141.6, -1.0), out=(0.75, 0.27), over=3.5):
    """The end of the shoulder built out to a corner, the same on trunk and sleeves (from the field uniforms' `shaped`, smaller): with
    crossed arms it was as round as a ball. at: where; out: cm outwards and up; over: how far it reaches."""
    k = np.exp(-(np.linalg.norm((X - np.multiply(at, [s, 1, 1])) * [1, 1, 0.7], axis=-1, keepdims=True) / over) ** 2)
    return X + k * np.array([out[0] * s, out[1], 0])


if __name__ == "__main__":
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))
    for s in (1, -1):
        d["laid"] = squared(d["laid"], s)
        for k in ("sleeves", "plain"):
            d[k][s] = squared(d[k][s], s)
    pickle.dump(d, open(WORK + "/jacket.pkl", "wb"))
