"""The folds of the double-breasted suit's trunk that are drawn by hand. The man's movement (suit_drape.trunk_folds) has left the creases round
buttons and armholes; here come the large soft forms between them. The same place has the same height on every piece, whichever it is: both
fronts lie one on the other, and the side seams are sewn."""
import numpy as np

from garment import common

common(globals())

# Places: cm round the body from the middle of the front, or of the back; to the wearer's left more, to the right less; and the height. No fold has
# its like on the other side: nobody stands or buttons evenly.
FRONT = [
    # the fullness of the chest hangs in front of the arm
    dict(path=[(17.2, 129.5), (19.0, 121.5), (20.2, 113.0), (19.8, 103.0)], height=0.30, steep=2.8, soft=1.5, grow=0.35, die=0.65),
    dict(path=[(-18.4, 131.5), (-19.8, 122.5), (-19.6, 113.5), (-17.6, 104.5)], height=0.36, steep=1.4, soft=2.8, grow=0.30, die=0.70),
    # the fastened button pulls: up to the armpit, to the side, and the row below it to the hip
    dict(path=[(9.2, 108.2), (12.8, 110.4), (17.2, 114.6), (20.8, 120.6)], height=0.32, steep=0.8, soft=2.3, grow=0.22, die=0.70),
    dict(path=[(9.0, 105.4), (13.6, 104.8), (19.0, 106.0), (25.4, 109.6)], height=0.28, steep=0.8, soft=2.0, grow=0.25, die=0.70),
    dict(path=[(9.4, 98.8), (13.8, 100.4), (18.8, 101.0), (24.0, 99.6)], height=0.22, steep=1.8, soft=0.8, grow=0.35, die=0.60),
    dict(path=[(-9.6, 109.4), (-12.6, 112.8), (-16.4, 118.0), (-19.0, 124.4)], height=0.34, steep=2.2, soft=0.9, grow=0.25, die=0.65),
    dict(path=[(-9.4, 105.2), (-14.0, 103.2), (-19.6, 102.6), (-26.6, 104.8)], height=0.30, steep=0.8, soft=2.2, grow=0.22, die=0.75),
    dict(path=[(-9.6, 100.2), (-14.4, 99.6), (-20.4, 97.6), (-27.4, 97.0)], height=0.20, steep=1.8, soft=0.9, grow=0.35, die=0.65),
    # the two closed buttons hold the left front: a pull from the upper one to the waist on his left, and from the lower one a sag into the skirt
    dict(path=[(-5.2, 106.7), (0.8, 105.0), (6.4, 103.6), (13.6, 103.4)], height=0.25, steep=0.9, soft=2.5, grow=0.12, die=0.70),
    dict(path=[(-5.2, 95.8), (-0.8, 93.8), (3.0, 90.4), (5.6, 84.6)], height=0.17, steep=1.0, soft=2.4, grow=0.15, die=0.75),
    # and the skirt drops from the row that is only for show, and beside the edge
    dict(path=[(7.0, 94.2), (7.9, 86.5), (9.0, 77.0), (9.5, 62.0)], height=0.26, steep=1.5, soft=2.9, grow=0.30, die=0.2),
    dict(path=[(-3.2, 88.0), (-2.6, 81.0), (-2.2, 74.0), (-2.0, 62.0)], height=0.13, steep=2.5, soft=1.7, grow=0.6, die=0.2),
    # from the arm down into the waist
    dict(path=[(18.4, 127.0), (16.2, 121.6), (14.6, 116.4), (13.2, 112.2)], height=0.20, steep=1.0, soft=2.0, grow=0.35, die=0.60),
    # the side of the waist
    dict(path=[(21.5, 103.6), (25.2, 101.2), (29.4, 100.6), (34.0, 102.4)], height=0.26, steep=0.8, soft=2.0, grow=0.40, die=0.55),
    # the skirt falls from the hip
    dict(path=[(21.6, 92.0), (23.4, 84.5), (24.2, 76.0), (24.2, 62.0)], height=0.26, steep=3.0, soft=2.0, grow=0.5, die=0.2),
    dict(path=[(-17.4, 90.0), (-18.8, 83.0), (-19.4, 75.0), (-19.4, 62.0)], height=0.24, steep=1.9, soft=3.0, grow=0.5, die=0.2),
    dict(path=[(-28.0, 95.0), (-29.8, 86.5), (-30.6, 77.0), (-30.6, 62.0)], height=0.26, steep=2.0, soft=2.8, grow=0.5, die=0.2)]
BACK = [
    # from the collar over the blades to below the arm
    dict(path=[(4.8, 141.5), (9.6, 135.5), (14.0, 128.5), (17.2, 120.0)], height=0.34, steep=3.2, soft=1.5, grow=0.40, die=0.60),
    dict(path=[(-3.8, 138.5), (-8.0, 131.5), (-13.0, 125.0), (-17.6, 120.6)], height=0.40, steep=1.4, soft=3.2, grow=0.40, die=0.60),
    # the room for the arms hangs down behind them: a long fold to the waist, and a shorter one beside it
    dict(path=[(18.8, 132.0), (16.6, 122.0), (12.8, 112.0), (7.4, 102.5)], height=0.60, steep=1.1, soft=3.0, grow=0.35, die=0.60),
    dict(path=[(-18.9, 136.0), (-16.8, 125.0), (-12.4, 113.5), (-5.4, 103.5)], height=0.66, steep=2.9, soft=1.0, grow=0.35, die=0.60),
    dict(path=[(12.8, 127.0), (10.6, 119.5), (7.4, 112.0), (3.0, 105.8)], height=0.34, steep=1.1, soft=2.6, grow=0.45, die=0.55),
    dict(path=[(-11.4, 133.0), (-9.8, 123.5), (-6.8, 114.5), (-2.2, 107.8)], height=0.30, steep=2.6, soft=1.1, grow=0.45, die=0.55),
    # the small of the back sinks together
    dict(path=[(14.8, 108.6), (8.4, 104.0), (1.0, 102.0), (-6.6, 103.4)], height=0.44, steep=0.9, soft=2.3, grow=0.35, die=0.50),
    dict(path=[(-14.9, 105.4), (-9.0, 100.0), (-1.8, 97.4), (5.8, 98.2)], height=0.44, steep=2.3, soft=0.9, grow=0.35, die=0.50),
    dict(path=[(14.4, 101.0), (10.4, 96.8), (5.4, 94.6), (-0.4, 94.8)], height=0.30, steep=0.8, soft=2.1, grow=0.40, die=0.55),
    # the skirt falls from the seat
    dict(path=[(6.6, 95.0), (8.4, 86.5), (9.4, 77.0), (9.6, 62.0)], height=0.32, steep=1.8, soft=3.0, grow=0.5, die=0.2),
    dict(path=[(-9.6, 93.0), (-11.2, 84.5), (-12.0, 76.0), (-12.2, 62.0)], height=0.34, steep=3.0, soft=1.8, grow=0.5, die=0.2),
    dict(path=[(-1.8, 91.0), (-1.4, 83.5), (-1.4, 75.0), (-1.8, 62.0)], height=0.16, steep=2.4, soft=1.6, grow=0.5, die=0.2)]


def places(J, X):
    """For each half, for all points of the mesh: cm round the body from the middle of the front, and from the middle of the back; to the
    wearer's left counts as more, to the right as less. Both fronts so have the same places where they lie one over the other."""
    out = {}
    for s in (1, -1):
        low, front, back = (J.g[s][k] for k in ("low", "front", "back"))
        def run(g):
            return np.c_[np.zeros(len(g)), np.cumsum(np.linalg.norm(np.diff(X[g], axis=1), axis=2), 1)]
        def middle(g, a):                                            # the front's middle: where x is 0, or as far before the first point as that lies outside it
            x = X[g][..., 0] * s
            return np.array([np.interp(0, q[:30], r[:30]) if q[0] < 0 else -q[0] for q, r in zip(x, a)])[:, None]
        S, V = np.zeros(J.count), np.zeros(J.count)
        r = run(low)
        at = r - middle(low, r)
        mid = at[:, -1:]
        S[low], V[low] = at, mid - at
        r = run(front)
        S[front] = r - middle(front, r)
        V[front] = mid[-1] - S[front]
        r = run(back)
        V[back] = r[:, -1:] - r
        S[back] = mid[-1] - V[back]
        out[s] = np.stack([s * S, s * V], 1)
    return out


def trunk(at):
    """All drawn folds at places at (rows, columns, 3): cm from the front's middle, cm from the back's middle, height."""
    S, V, y = np.moveaxis(at, -1, 0).reshape(3, -1)
    h = np.zeros(len(S))
    for folds, x, far in ((FRONT, S, 39.0), (BACK, V, 30.0)):        # far: there they have died away, before they come to where the places jump
        near = np.clip((far - np.abs(x)) / 6, 0, 1)
        h += near * near * (3 - 2 * near) * sum(fold(np.c_[x, y], **k) for k in folds)      # noqa: F821
    return h.reshape(at.shape[:2])
