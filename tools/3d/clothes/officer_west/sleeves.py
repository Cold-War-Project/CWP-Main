"""The tunic's sleeves: the suit's form, cut from heavier cloth that is pressed flat, so its folds are fewer, wider and lower."""
from base import common


def lower(share):
    """The hand-drawn folds of the suit's sleeve at a share of their height."""
    return lambda ridges: {s: [(line, share * high, *rest) for line, high, *rest in folds] for s, folds in ridges.items()}


common(globals(), DEEP=lambda deep: 0.62 * deep, RIDGES=lower(0.78), SEED={1: 5, -1: 3},
       NET=lambda net: dict(net, gap=3.5, long=(0.90, 1.15), bow=(0.7, 2.0)))
