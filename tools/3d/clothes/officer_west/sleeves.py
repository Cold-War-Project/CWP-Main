"""The tunic's sleeves: the suit's form, cut from heavier cloth that is pressed flat, so its folds are fewer, wider and lower."""
import pickle

from base import common

# Folds of the outer and the back side of the upper arm (as RIDGES of the common file). Crossed arms show them from their shaded side, which
# was a smooth tube without them; on hanging arms they lie behind the outline.
MORE = {1: [(((-78, 15.6), (-34, 13.4), (18, 8.6)), 0.62, 3.4, 1.0, 0.6, 2.4), (((-92, 19.4), (-44, 19.0), (6, 14.6)), 0.58, 3.6, 1.1, 0.55, 2.4),
            (((-62, 7.6), (-24, 6.8), (22, 3.0)), 0.42, 3.0, 1.0, 0.55, 2.4)],
        -1: [(((-84, 14.4), (-38, 12.6), (16, 7.8)), 0.62, 3.4, 1.0, 0.6, 2.4), (((-88, 20.2), (-40, 18.4), (12, 13.6)), 0.60, 3.6, 1.1, 0.55, 2.4),
             (((-58, 8.2), (-18, 6.4), (26, 2.6)), 0.40, 3.0, 1.0, 0.55, 2.4)]}
CROOK = 3, 4                                                         # the two that meet in the bend of the elbow: between them light cloth showed a black notch


def calm(ridges):
    """The hand-drawn folds of the suit's sleeve lower, and MORE."""
    return {s: [(line, high * (0.55 if i in CROOK else 0.78), *rest) for i, (line, high, *rest) in enumerate(folds)] + MORE[s] for s, folds in ridges.items()}


common(globals(), DEEP=lambda deep: 0.62 * deep, RIDGES=calm, SEED={1: 5, -1: 3},
       NET=lambda net: dict(net, gap=3.5, long=(0.90, 1.15), bow=(0.7, 2.0)))
laid = fine_sleeve                                                   # noqa: F821


def fine_sleeve(J, X, s, much=0.70, wide=1.1):
    """The common one with the creases in the bend of the elbow pressed out for the most part: short and steep, they were a black mark on
    light cloth. much: by how much; wide: what is narrower than this (cm) goes."""
    Q, P = laid(J, X, s)
    t, a, _, _ = place(Q, s)                                         # noqa: F821
    k = step((t - 16.5) / 3) * step((29.5 - t) / 3) * step((100 - np.abs(a - 80)) / 40)      # noqa: F821
    d = Q - P
    rows, columns = (np.median(np.linalg.norm(np.diff(P, axis=i), axis=-1)) for i in (0, 1))      # noqa: F821
    soft = np.stack([gaussian_filter(d[..., i], (wide / rows, wide / columns), mode=("nearest", "wrap")) for i in range(3)], -1)      # noqa: F821
    return Q + (much * k)[..., None] * (soft - d), P


def again():
    """The sleeves alone, on the cloth that is laid already."""
    d = pickle.load(open(WORK + "/jacket.pkl", "rb"))                # noqa: F821
    d["sleeves"], d["plain"] = both(d["jacket"], d["laid"])          # noqa: F821
    pickle.dump(d, open(WORK + "/jacket.pkl", "wb"))                 # noqa: F821


if __name__ == "__main__":
    again()
