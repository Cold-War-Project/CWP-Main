"""The double-breasted suit's sleeves: full, hanging from a square shoulder. Their creases come of themselves: the arm in the sleeve is crossed and let down
again (bend.py), and what creases on the way stays as far as worsted keeps it. The cloth is stiff and has some length to spare: so it makes few creases
across the crook, large ones that run into each other. Softer cloth made a net of small cells there, which looked like wet satin, and folds drawn by hand
looked like gills. Drawn are only those the movement leaves too low: hollows that spread from the elbow, which give the crossed arm its corner and
flat planes, long drags over the upper arm, from the armpit and from behind the shoulder, a roll along his right forearm, and the low point of the
elbow. `run.py double sleeves` does this part alone again."""
import numpy as np

import bend
from folds import hollow, pleat
from garment import common

# What the arm does, as degrees added at the elbow (flex, inward) and at the shoulder (lift, out): half way it is crossed, at the end only half down,
# because portraits seldom show a straight arm.
WAY = {1: [(0, {}), (0.34, dict(flex=66, inward=22, lift=24, out=-4)), (0.60, dict(flex=66, inward=22, lift=24, out=-4)), (0.88, dict(flex=13, inward=4, lift=4)), (1, dict(flex=13, inward=4, lift=4))],
       -1: [(0, {}), (0.34, dict(flex=72, inward=16, lift=30, out=-6)), (0.60, dict(flex=72, inward=16, lift=30, out=-6)), (0.88, dict(flex=14, inward=3, lift=5)), (1, dict(flex=14, inward=3, lift=5))]}
CLOTH = {1: dict(longer=(0.012, 0.055), bend=60.0, give=0.30, keep=0.6, seed=11), -1: dict(longer=(0.012, 0.045), bend=60.0, give=0.30, keep=0.6, seed=40)}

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


ROUND = 0.105                                                        # cm a degree
# The drawn hollows, few and large and no two alike, as `folds.hollow` takes them: the line of each from end to end as (degrees round the arm, cm along it), how
# wide and how deep (cm). 0 is outwards, 90 in front; the elbow is at 24.5 cm. On the back of the forearm there is only the long one from the elbow: a short
# shallow one beside it was seen by its paint alone, a dark spot without a fold.
HOLLOWS = {1: [
    dict(path=[(-88, 25.6), (-52, 28.4), (-22, 33.6), (-8, 39.5)], wide=3.3, deep=0.56, at=0.36),    # from the elbow along the forearm
    dict(path=[(34, 23.0), (0, 24.0), (-40, 26.2)], wide=1.7, deep=0.26, at=0.45),                   # the crook's lowest crease runs on towards the elbow
    dict(path=[(6, 33.4), (36, 36.0), (80, 42.0)], wide=3.0, deep=0.28, at=0.42)],                   # in front on the forearm
    -1: [
    dict(path=[(-84, 24.4), (-44, 26.0), (-10, 30.4), (10, 36.0)], wide=3.5, deep=0.60, at=0.40),
    dict(path=[(44, 22.6), (8, 23.0), (-34, 24.6)], wide=1.8, deep=0.24, at=0.45),
    dict(path=[(70, 36.0), (26, 36.6), (-14, 39.6)], wide=2.6, deep=0.24, at=0.45)]}
# Long drags over the upper arm, as `folds.pleat` takes them: one from the armpit in front outwards, one from behind the shoulder forwards to the crook. They
# meet at an angle, with flat planes between them: without the second the upper arm was a smooth ball when the arms are crossed. His right forearm, in front
# then, has a third one from the elbow's point towards the cuff, whose steep side looks down and so has a shade of its own: without it the arm was a plain
# tube. As a second hollow beside the first it was a claw mark, and a dark stroke without a fold when the arms are raised. The last one is the point of the
# elbow, low and wide: a higher one stood out like a beak on the hanging arm.
LONG = {1: [([(132, 5.0, 0, 0.8), (92, 7.4, 0.36, 1.1), (44, 11.4, 0.42, 1.2), (-4, 16.6, 0, 0.9)], 1, dict(flat=3.2, steep=1.5)),
            ([(-126, 5.6, 0, 0.8), (-90, 8.8, 0.50, 1.1), (-52, 12.2, 0.66, 1.2), (-16, 15.4, 0.40, 1.0), (10, 18.0, 0, 0.8)], -1, dict(flat=3.4, steep=1.7)),
            ([(-124, 23.8, 0, 0.9), (-98, 24.1, 0.34, 1.0), (-72, 24.3, 0.34, 1.0), (-46, 24.9, 0, 0.9)], 1, dict(flat=3.2, steep=3.0, dip=0.35, hangs=True))],
        -1: [([(118, 4.0, 0, 0.8), (78, 6.4, 0.36, 1.1), (36, 10.0, 0.40, 1.1), (2, 13.6, 0, 0.8)], 1, dict(flat=3.0, steep=1.5)),
             ([(-122, 4.2, 0, 0.8), (-82, 7.6, 0.62, 1.1), (-38, 11.8, 0.84, 1.25), (4, 16.2, 0.56, 1.1), (36, 19.4, 0, 0.8)], -1, dict(flat=3.6, steep=1.7)),
             ([(-102, 24.8, 0, 0.8), (-87, 27.6, 0.52, 0.9), (-66, 32.8, 0.80, 1.1), (-48, 38.2, 0.50, 1.0), (-37, 42.6, 0, 0.8)], -1, dict(flat=3.2, steep=2.0, dip=0.2)),
             ([(-116, 23.4, 0, 0.9), (-90, 23.9, 0.40, 1.0), (-62, 24.3, 0.40, 1.0), (-36, 25.0, 0, 0.9)], 1, dict(flat=3.4, steep=3.0, dip=0.35, hangs=True))]}
POCKET = {1: (-45, 65, 29.5, 0.75), -1: (-45, 75, 30.0, 0.70)}      # see `folded`: degrees from, to, cm down to, and how much of it goes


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
    """How far the sleeve P moves from its plain form: what the arm in it leaves when it goes its WAY, evened out where that is too fine, and the drawn
    folds on it. Every k-th line of the cloth takes part."""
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
    # where its creases end outside, the crook kept a round deep pocket: an eye with a light ring round it when the arms are crossed
    lo, hi, low, much = POCKET[s]
    d = eased(d, much * between(a, lo, hi, 32) * between(t, 19.5, low, 3), (3.6, 4.6))
    at, turn = np.c_[(a * ROUND).ravel(), t.ravel()], [360 * ROUND, 0]
    far = lambda path: [(x * ROUND, *rest) for x, *rest in path]
    h = sum(hollow(at + np.multiply(turn, i), **dict(f, path=far(f["path"]))) for f in HOLLOWS[s] for i in (-1, 0, 1))
    h += sum(pleat(at + np.multiply(turn, i), far(path), side, **how) for path, side, how in LONG[s] for i in (-1, 0, 1))
    size = [0.24 / np.median(np.linalg.norm(np.diff(p, axis=i), axis=-1)) for i in (0, 1)]      # no edge in worsted is sharper than that
    h = gaussian_filter(h.reshape(t.shape), size, mode=("nearest", "wrap"))      # noqa: F821
    d = d + (h * step((t - 2.5) / 4))[..., None] * N[::k, ::k]      # noqa: F821
    d = upright(p, N[::k, ::k], d)
    d = eased(d, step((t - 8) / 6), (0.7, 0.7))                      # noqa: F821  (and worsted has no edge)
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
