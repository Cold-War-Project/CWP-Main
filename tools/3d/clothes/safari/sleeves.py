"""The safari jacket's sleeves: long, of one thickness of cotton, hanging from a natural shoulder. The arm in the sleeve is crossed and let down again
(bend.py), and what creases on the way stays, more and sharper than worsted keeps it. (From the double-breasted suit.)
`run.py safari sleeves` does this part alone again."""
import numpy as np

import bend
from folds import fold
from garment import common

# What the arm does, as degrees added at the elbow (flex, inward) and at the shoulder (lift, out): half way it is crossed, at the end only half down,
# because portraits seldom show a straight arm.
WAY = {1: [(0, {}), (0.34, dict(flex=66, inward=22, lift=24, out=-4)), (0.60, dict(flex=66, inward=22, lift=24, out=-4)), (0.88, dict(flex=13, inward=4, lift=4)), (1, dict(flex=13, inward=4, lift=4))],
       -1: [(0, {}), (0.34, dict(flex=72, inward=16, lift=30, out=-6)), (0.60, dict(flex=72, inward=16, lift=30, out=-6)), (0.88, dict(flex=14, inward=3, lift=5)), (1, dict(flex=14, inward=3, lift=5))]}
CLOTH = {1: dict(longer=(0.012, 0.030), bend=10.0, give=0.30, keep=0.65, seed=5), -1: dict(longer=(0.012, 0.034), bend=11.0, give=0.28, keep=0.65, seed=11)}

common(globals(), lines=[
    (("    h = drawn(", "    V, T, arm = body_under("), ""),
    (("    free = cast(", "    Q = opened("), "    Q = P + folded(J, X, P, N, s)\n"),
    ("    Q = opened(P + sunk[0][:, :-1], s, least=0.25, fixed=k)\n", "    Q = opened(Q, s, least=0.15, fixed=1)\n")],
       # The upper arm is flat outside and in front with a firm corner between, the forearm a flat blade.
       #      cm    outwards, inwards, front, back, how square
       FORM=[(-6, 6.35, 7.00, 7.95, 8.50, 2.50), (2, 6.05, 7.00, 7.25, 8.20, 2.80), (6, 5.65, 6.75, 6.65, 7.75, 3.20), (11, 5.15, 7.00, 5.95, 7.05, 3.70),
             (14, 5.05, 7.10, 5.75, 6.70, 3.70), (17, 5.00, 7.05, 5.65, 6.45, 3.50), (20, 4.95, 6.80, 5.60, 6.15, 3.20), (23, 4.95, 6.50, 5.45, 5.75, 3.00),
             (26, 4.90, 6.15, 5.25, 5.60, 2.90), (30, 4.80, 5.80, 5.15, 5.90, 2.80), (36, 4.65, 5.30, 5.05, 5.40, 2.60), (44, 4.30, 4.50, 4.85, 4.90, 2.30),
             (52, 4.15, 4.25, 4.80, 4.80, 2.10)])


ROUND = 0.105                                                        # cm a degree
# Long soft folds that the simulation does not give, (degrees round the arm, cm along it): few, across the arm, uneven in depth and distance, left and
# right unlike each other. None crosses another: creases in a zigzag closed a net of small light and dark cells on light cloth, like blotched wet satin,
# and where several met beside the hand of a crossed arm they were rings like a fingerprint. None starts on the elbow's point, and the one beside it rises
# slowly: with its full height there the elbow was a hard spur in the outline of a hanging arm.
LONG = {1: [dict(path=[(68, 5.0), (46, 9.0), (20, 12.4), (-8, 14.4)], height=0.40, steep=1.0, soft=2.8, grow=0.35, die=0.65),
            dict(path=[(-100, 8.0), (-80, 11.4), (-60, 14.4), (-40, 16.6)], height=0.80, steep=2.6, soft=1.0, grow=0.40, die=0.60),
            dict(path=[(-136, 17.0), (-118, 18.4), (-100, 20.2), (-82, 22.0)], height=0.66, steep=1.0, soft=1.9, grow=0.55, die=0.70),
            dict(path=[(114, 15.0), (74, 17.4), (32, 20.2), (-6, 21.6)], height=0.95, steep=1.7, soft=1.3, grow=0.25, die=0.65),
            dict(path=[(120, 22.6), (84, 24.6), (48, 27.4), (16, 29.2)], height=1.20, steep=1.8, soft=1.3, grow=0.25, die=0.65),
            dict(path=[(-52, 28.4), (-28, 30.4), (-4, 33.0), (14, 36.6)], height=0.75, steep=0.9, soft=2.3, grow=0.50, die=0.60),
            dict(path=[(112, 32.0), (84, 33.2), (56, 35.6), (36, 37.8)], height=0.50, steep=0.8, soft=2.0, grow=0.30, die=0.60)],
        -1: [dict(path=[(74, 7.4), (46, 10.2), (18, 12.4), (-10, 14.0)], height=0.46, steep=2.5, soft=1.0, grow=0.35, die=0.65),
             dict(path=[(-94, 5.4), (-78, 7.8), (-62, 10.2), (-46, 12.4)], height=0.62, steep=1.0, soft=2.8, grow=0.40, die=0.60),
             dict(path=[(-130, 20.6), (-104, 20.8), (-80, 19.2), (-58, 16.8)], height=0.72, steep=1.9, soft=1.0, grow=0.55, die=0.70),
             dict(path=[(110, 18.0), (72, 19.8), (32, 19.6), (-8, 18.2)], height=0.90, steep=2.0, soft=1.0, grow=0.25, die=0.65),
             dict(path=[(120, 24.6), (82, 26.8), (42, 26.2), (6, 23.8)], height=1.20, steep=1.2, soft=1.9, grow=0.25, die=0.65),
             dict(path=[(-46, 27.2), (-22, 28.8), (4, 31.4), (26, 35.0)], height=0.95, steep=0.9, soft=2.3, grow=0.50, die=0.60),
             dict(path=[(116, 33.8), (92, 35.0), (68, 36.4), (44, 38.2)], height=0.46, steep=0.8, soft=2.0, grow=0.30, die=0.60)]}
GAIN = 0.70                                                          # all that is narrower than the arm so much deeper: the game's coats have deeper creases than the simulation gives


def eased(d, much, size, least=0.0):
    """Offsets d with their fine detail taken out as far as `much` says: what the cloth does within `size` cells. With `least` only detail lower than that
    (cm) goes, and sharp creases stay sharp."""
    soft = np.stack([gaussian_filter(x, size, mode=("nearest", "wrap")) for x in np.moveaxis(d, -1, 0)], -1)      # noqa: F821
    if least:
        r = ((d - soft) ** 2).sum(-1, keepdims=True)
        soft = soft + (d - soft) * r / (r + least ** 2)
    return d + (soft - d) * much[..., None]


def upright(p, n, d, lie=0.42, steep=0.72):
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
    # from above the elbow to the middle of the forearm the creases crossed in a net of small cells: the large ones across the arm stay
    d = eased(d, between(a, -120, 110, 30) * between(t, 15, 42, 4), (1.3, 3.6), 0.05)
    # and an upright ridge broke the crease at the elbow into two such cells: evened out round the arm it goes through
    d = eased(d, between(a, -75, 135, 30) * between(t, 15, 36, 4), (0.9, 7.0))
    at = np.c_[(a * ROUND).ravel(), t.ravel()]
    h = sum(fold(at, **dict(f, path=[(x * ROUND, y) for x, y in f["path"]])) for f in LONG[s]).reshape(t.shape)
    d += (h * step((t - 2.5) / 4))[..., None] * N[::k, ::k]          # noqa: F821
    d += GAIN * (d - eased(d, np.ones(d.shape[:2]), (7, 7))) * (step((t - 2.5) / 4) * step((46 - t) / 6))[..., None]      # noqa: F821
    d = upright(p, N[::k, ::k], d)
    d = eased(d, step((t - 8) / 6), (0.7, 0.7))                      # noqa: F821  (and worsted has no edge)
    # on the inside of the forearm a round dimple was left between the last folds, a dark smudge that belonged to none of them when the arms are crossed
    d = eased(d, between(a, 45, 135, 20) * between(t, 33, 44, 3), (2.6, 4.0))
    if s < 0:                                                        # where two folds end in his right crook a pit was left, a small closed dark oval: most of it is filled
        d += 0.55 * np.exp(-((a - 122) * ROUND / 1.9) ** 2 - ((t - 27.0) / 1.9) ** 2)[..., None] * N[::k, ::k]
    return refine(d, k, True)[:, :-1]                                # noqa: F821


if __name__ == "__main__":                                           # this part alone again
    import sleeves
    d = sleeves.pickle.load(open(sleeves.WORK + "/jacket.pkl", "rb"))
    d["sleeves"], d["plain"] = sleeves.both(d["jacket"], d["first"])
    sleeves.pickle.dump(d, open(sleeves.WORK + "/jacket.pkl", "wb"))
