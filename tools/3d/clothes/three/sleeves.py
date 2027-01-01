"""The three-piece suit's sleeves, made as the double-breasted suit's are, on a softer shoulder. Nobody lays their folds out here: the arm in the sleeve is
crossed and let down again (bend.py), and what creases on the way stays as far as worsted keeps it. That gives long flat planes, sharp edges in the
crook and a corner at the elbow, each where the cloth needs it. `run.py three sleeves` does this part alone again."""
import numpy as np

import bend
from folds import fold
from garment import common

# What the arm does, as degrees added at the elbow (flex, inward) and at the shoulder (lift, out): half way it is crossed, at the end only half down,
# because portraits seldom show a straight arm.
WAY = {1: [(0, {}), (0.34, dict(flex=66, inward=22, lift=24, out=-4)), (0.60, dict(flex=66, inward=22, lift=24, out=-4)), (0.88, dict(flex=13, inward=4, lift=4)), (1, dict(flex=13, inward=4, lift=4))],
       -1: [(0, {}), (0.34, dict(flex=72, inward=16, lift=30, out=-6)), (0.60, dict(flex=72, inward=16, lift=30, out=-6)), (0.88, dict(flex=14, inward=3, lift=5)), (1, dict(flex=14, inward=3, lift=5))]}
CLOTH = {1: dict(longer=(0.012, 0.030), bend=16.0, give=0.30, keep=0.6, seed=3), -1: dict(longer=(0.012, 0.034), bend=18.0, give=0.28, keep=0.6, seed=8)}

common(globals(), lines=[
    (("    h = drawn(", "    V, T, arm = body_under("), ""),
    (("    free = cast(", "    Q = opened("), "    Q = P + folded(J, X, P, N, s)\n"),
    ("    Q = opened(P + sunk[0][:, :-1], s, least=0.25, fixed=k)\n", "    Q = opened(Q, s, least=0.15, fixed=1)\n")],
       # The upper arm is flat outside and in front with a firm corner between, the forearm a flat blade.
       #      cm    outwards, inwards, front, back, how square
       FORM=[(-6, 6.35, 7.00, 7.95, 8.50, 2.50), (2, 6.05, 7.00, 7.25, 8.20, 2.80), (6, 5.65, 6.75, 6.65, 7.75, 3.20), (11, 5.15, 7.00, 5.95, 7.05, 3.70),
             (14, 5.05, 7.10, 5.75, 6.70, 3.70), (17, 5.00, 7.05, 5.65, 6.45, 3.50), (20, 4.95, 6.80, 5.60, 6.15, 3.20), (23, 4.95, 6.50, 5.45, 5.75, 3.00),
             (26, 4.90, 6.15, 5.25, 5.60, 2.90), (30, 4.80, 5.80, 5.15, 5.90, 2.80), (36, 4.65, 5.30, 5.05, 5.40, 2.60), (44, 4.50, 4.70, 5.05, 5.10, 2.30),
             (52, 4.42, 4.50, 5.10, 5.10, 2.10)],
       HEAD=dict(reach=5.5, corner=(1.0, -1.4), sharp=1.6, wide=(4.0, 13.0)))


GAIN = 0.65
ROUND = 0.105                                                        # cm a degree
# Long soft folds that the simulation does not give, (degrees round the arm, cm along it): what falls from the shoulder outside on the upper arm, without
# which it was round and smooth, and what the bent elbow (-90, 25) has pulled, which shows when the arms are crossed.
LONG = {1: [
            dict(path=[(-130, 18.0), (-104, 20.0), (-80, 24.0), (-60, 28.0)], height=0.49, steep=0.6, soft=1.6, grow=0.25, die=0.70),
            dict(path=[(40, 16.0), (16, 19.0), (-10, 21.0), (-36, 21.5)], height=0.45, steep=0.7, soft=1.6, grow=0.30, die=0.70),
            dict(path=[(66, 5.0), (44, 10.0), (14, 15.0), (-26, 19.0)], height=0.49, steep=1.0, soft=2.8, grow=0.35, die=0.65),
            dict(path=[(-100, 8.5), (-74, 12.5), (-46, 16.5), (-14, 20.5)], height=0.48, steep=2.6, soft=1.0, grow=0.40, die=0.60),
            dict(path=[(22, 4.5), (6, 8.5), (-16, 12.0), (-44, 14.5)], height=0.30, steep=0.9, soft=2.2, grow=0.40, die=0.60),
            dict(path=[(-84, 25.5), (-50, 28.5), (-18, 33.0), (4, 39.5)], height=0.47, steep=0.7, soft=1.9, grow=0.22, die=0.78),
            dict(path=[(-74, 22.5), (-44, 21.0), (-18, 17.5), (-4, 13.5)], height=0.42, steep=0.6, soft=1.6, grow=0.25, die=0.75),
            dict(path=[(-104, 27.5), (-84, 32.0), (-64, 37.0), (-52, 42.0)], height=0.31, steep=0.6, soft=1.5, grow=0.25, die=0.75)],
        -1: [
             dict(path=[(-126, 21.0), (-100, 22.0), (-76, 19.5), (-58, 15.0)], height=0.51, steep=1.6, soft=0.6, grow=0.25, die=0.70),
             dict(path=[(48, 17.5), (22, 19.0), (-4, 22.0), (-28, 25.0)], height=0.41, steep=0.7, soft=1.6, grow=0.30, die=0.70),
             dict(path=[(72, 7.0), (42, 11.5), (8, 15.0), (-32, 17.5)], height=0.50, steep=2.6, soft=1.0, grow=0.35, die=0.65),
             dict(path=[(-92, 6.0), (-80, 11.0), (-60, 16.0), (-34, 20.0)], height=0.47, steep=1.0, soft=2.8, grow=0.40, die=0.60),
             dict(path=[(-18, 3.5), (-6, 8.0), (12, 12.0), (38, 15.0)], height=0.29, steep=2.2, soft=0.9, grow=0.40, die=0.60),
             dict(path=[(-78, 24.5), (-42, 26.5), (-6, 31.0), (20, 37.0)], height=0.57, steep=0.7, soft=2.0, grow=0.22, die=0.78),
             dict(path=[(-98, 26.5), (-72, 30.5), (-46, 35.5), (-28, 41.0)], height=0.37, steep=0.6, soft=1.6, grow=0.25, die=0.75),
             dict(path=[(-86, 22.5), (-62, 19.0), (-46, 15.0), (-40, 10.5)], height=0.35, steep=1.5, soft=0.6, grow=0.25, die=0.75)]}


def eased(d, much, size, least=0.0):
    """Offsets d with their fine detail taken out as far as `much` says: what the cloth does within `size` cells. With `least` only detail lower than that
    (cm) goes, and sharp creases stay sharp."""
    soft = np.stack([gaussian_filter(x, size, mode=("nearest", "wrap")) for x in np.moveaxis(d, -1, 0)], -1)      # noqa: F821
    if least:
        r = ((d - soft) ** 2).sum(-1, keepdims=True)
        soft = soft + (d - soft) * r / (r + least ** 2)
    return d + (soft - d) * much[..., None]


def upright(p, n, d, lie=0.42, steep=0.60):
    """Folds that lie over so far that they are slits, or show their underside, stand up: there the cloth keeps how far it moved out or in, not how far
    it moved aside. Then what is still steeper than `steep` (a cosine) is evened out, and only that: a narrow deep crease looked like a cut, a wide one
    does not. p: the plain sleeve, n: its normals, d: the offsets."""
    even = lambda a, *size: gaussian_filter(a, size, mode=("nearest", "wrap", "nearest")[:a.ndim])      # noqa: F821

    def lean(d):
        q = p + d
        m = unit(np.cross(np.gradient(q, axis=0), np.roll(q, -1, 1) - np.roll(q, 1, 1)))      # noqa: F821
        c = (m * n).sum(-1)
        return c * np.sign(np.median(c))
    h = (d * n).sum(-1, keepdims=True) * n
    aside, back, was = d - h, np.zeros(d.shape[:2]), lean(d)
    for _ in range(8):
        bad = np.clip((lie - lean(h + aside * (1 - back[..., None]))) / 0.25, 0, 1)
        back = np.maximum(back, np.clip(even(bad, 2.0, 2.0) * 2.5, 0, 1))
    d = h + aside * (1 - even(back, 1.2, 1.2)[..., None])
    for _ in range(60):
        bad = np.clip((steep - lean(d)) / 0.25, 0, 1)
        d += (even(d, 1.0, 1.0, 0) - d) * np.clip(even(bad, 1.5, 1.5) * 2.0, 0, 1)[..., None]
    print("  folds stood up: %.1f %% of the sleeve steeper than 60 degrees before, %.1f %% after" % (100 * (was < 0.5).mean(), 100 * (lean(d) < 0.5).mean()))
    return d


def folded(J, X, P, N, s, k=2):
    """How far the sleeve P moves from its plain form when the arm in it goes its WAY. Every k-th line of the cloth takes part."""
    import gamemesh
    gamemesh.armhole(J, X)
    p = P[::k, ::k]
    W = gamemesh.weights(p.reshape(-1, 3), SimpleNamespace(name="sleeve_" + "lr"[s < 0], side=s))      # noqa: F821
    d = bend.worn(p, N[::k, ::k], s, FLEX, WAY[s], W, **CLOTH[s]) - p      # noqa: F821
    t, a, _, _ = place(p, s)                                         # noqa: F821
    between = lambda x, lo, hi, soft: step((x - lo) / soft) * step((hi - x) / soft)      # noqa: F821
    # outside on the upper arm the cloth, pressed together a little, lay in faint upright ripples a cell wide: there only its broad forms stay
    d = eased(d, between(a, -125, 85, 30) * step((20 - t) / 6), (1.5, 2.6))      # noqa: F821
    # behind the elbow, where the bent arm had stretched it, it hung in short pleats side by side, like a sleeve gathered there; the corner stays
    d = eased(d, between(a, -165, -20, 25) * between(t, 9, 37, 4), (0.8, 7.0))
    # in the crook small crumbs lay between the creases
    d = eased(d, between(a, 25, 165, 25) * between(t, 15, 33, 3), (1.5, 1.7), 0.09)
    at = np.c_[(a * ROUND).ravel(), t.ravel()]
    h = sum(fold(at, **dict(f, path=[(x * ROUND, y) for x, y in f["path"]])) for f in LONG[s]).reshape(t.shape)
    d += (h * step((t - 2.5) / 4))[..., None] * N[::k, ::k]          # noqa: F821
    # the game's coats have them half as deep again as the simulation gives them
    d += GAIN * (d - eased(d, np.ones(d.shape[:2]), (7, 7))) * (step((t - 2.5) / 4) * step((46 - t) / 6))[..., None]      # noqa: F821
    d = upright(p, N[::k, ::k], d)
    d = eased(d, step((t - 8) / 6), (0.5, 0.5))                      # noqa: F821  (and worsted has no edge)
    return refine(d, k, True)[:, :-1]                                # noqa: F821


def squared_off(J, X):
    """Both sleeves in their folds and plain, the shoulder's end built out on them as on the trunk."""
    from suit_drape import squared
    return [{s: squared(a, s) for s, a in d.items()} for d in both(J, X)]      # noqa: F821


if __name__ == "__main__":                                           # this part alone again
    import sleeves
    d = sleeves.pickle.load(open(sleeves.WORK + "/jacket.pkl", "rb"))
    d["sleeves"], d["plain"] = sleeves.squared_off(d["jacket"], d["first"])
    sleeves.pickle.dump(d, open(sleeves.WORK + "/jacket.pkl", "wb"))
