"""fit.py: one coefficient k per country on its spec's `elastic` rows (judge plan 2.1).

With the `fixed` and `strip` rows set, `fit` solves k in [lo, hi] so that the predicted GDP equals target x aim.
A tag whose solution lies outside the range is clamped and returned with `clamped` set: it is printed for a spec
fix (more or fewer fixed levels), never forced. After a slice's quick 1946.7 probe, refit once with
k' = k x target / actual (`refit`).

`predict(k)` must be non-decreasing in k (elastic levels are round(k x nominal)); rounding makes it a step
function, so the result is the k whose prediction is closest to the aim after bisection.
"""
from __future__ import annotations

K_LO, K_HI = 0.3, 2.0


def fit(predict, goal, lo=K_LO, hi=K_HI, iters=40):
    """(k, predicted, clamped) with predict(k) closest to goal on [lo, hi]. clamped is 'lo', 'hi' or None."""
    p_lo, p_hi = predict(lo), predict(hi)
    if p_lo >= goal:
        return lo, p_lo, "lo" if p_lo > goal else None
    if p_hi <= goal:
        return hi, p_hi, "hi" if p_hi < goal else None
    a, b = lo, hi
    best = (abs(p_lo - goal), lo, p_lo)
    for _ in range(iters):
        m = (a + b) / 2
        p = predict(m)
        if abs(p - goal) < best[0]:
            best = (abs(p - goal), m, p)
        if p < goal:
            a = m
        else:
            b = m
        if b - a < 1e-4:
            break
    return round(best[1], 4), best[2], None


def refit(k, target, actual, lo=K_LO, hi=K_HI):
    """The one correction after the probe: k' = k x target / actual, clamped (judge plan 2.1, step 3)."""
    k2 = k * target / actual if actual else k
    return min(hi, max(lo, k2)), (k2 < lo or k2 > hi)
