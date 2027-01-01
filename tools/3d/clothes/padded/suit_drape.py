"""The padded suit on the figure: a thick pad, and the shoulder's end built out to a corner on trunk and sleeves together."""
import pickle

import numpy as np

from run import like

like(globals(), PAD=1.1, SAG=(0.40, 4.0))


def squared(X, s, at=(22.0, 142.0, -1.0), out=(0.75, 0.30), over=3.6):
    """The end of the shoulder built out to a corner, the same on trunk and sleeves: with crossed arms it is else as round as a ball.
    at: where; out: cm outwards and up; over: how far it reaches."""
    k = np.exp(-(np.linalg.norm((X - np.multiply(at, [s, 1, 1])) * [1, 1, 0.7], axis=-1, keepdims=True) / over) ** 2)
    return X + k * np.array([out[0] * s, out[1], 0])


if __name__ == "__main__":
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))
    for s in (1, -1):
        d["laid"] = squared(d["laid"], s)
        for k in ("sleeves", "plain"):
            d[k][s] = squared(d[k][s], s)
    pickle.dump(d, open(WORK + "/jacket.pkl", "wb"))
