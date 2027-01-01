"""The folds of the three-piece suit's trunk that are drawn by hand. The man's movement (suit_drape.trunk_folds) has left the creases round the
armholes; here come the large soft forms. Nothing pulls at an open jacket: its fronts hang down from the shoulders, its back drapes between the
arms. The same place has the same height on every piece, because the side seams are sewn."""
import numpy as np

from garment import common

common(globals())

# Places: cm round the body from the middle of the front, or of the back; to the wearer's left more, to the right less; and the height. No fold has
# its like on the other side: nobody stands evenly.
FRONT = [
    # from the shoulder, past the lapel, down to the hem: an open front is one long fall of cloth
    dict(path=[(14.6, 131.0), (13.4, 121.0), (11.8, 109.0), (11.0, 96.0)], height=0.70, steep=1.0, soft=2.6, grow=0.35, die=0.60),
    dict(path=[(-13.8, 128.0), (-12.8, 118.0), (-12.0, 106.0), (-12.4, 93.0)], height=0.75, steep=2.6, soft=1.0, grow=0.35, die=0.60),
    dict(path=[(9.6, 108.0), (9.0, 98.0), (9.4, 86.0), (10.4, 62.0)], height=0.70, steep=1.4, soft=2.4, grow=0.45, die=0.25),
    dict(path=[(-9.2, 112.0), (-8.8, 101.0), (-9.8, 88.0), (-11.4, 62.0)], height=0.75, steep=2.5, soft=1.3, grow=0.45, die=0.25),
    # the fullness of the chest hangs in front of the arm
    dict(path=[(17.2, 129.5), (19.0, 121.5), (20.2, 113.0), (19.8, 103.0)], height=0.79, steep=2.8, soft=1.4, grow=0.35, die=0.65),
    dict(path=[(-18.0, 131.5), (-19.6, 122.5), (-19.8, 113.5), (-18.0, 104.0)], height=0.89, steep=1.3, soft=2.8, grow=0.30, die=0.70),
    # from under the arm into the front: the cloth's weight draws it down
    dict(path=[(20.6, 121.5), (17.4, 113.6), (14.4, 107.4), (11.4, 103.0)], height=0.61, steep=0.8, soft=2.0, grow=0.30, die=0.65),
    dict(path=[(-21.0, 119.5), (-18.0, 111.0), (-15.2, 104.8), (-12.6, 100.8)], height=0.70, steep=2.0, soft=0.8, grow=0.30, die=0.65),
    # the side of the waist
    dict(path=[(20.5, 104.4), (24.6, 101.8), (29.0, 101.0), (34.0, 102.8)], height=0.66, steep=0.8, soft=2.0, grow=0.40, die=0.55),
    dict(path=[(-20.0, 101.8), (-24.4, 100.0), (-29.0, 100.4), (-34.0, 103.0)], height=0.66, steep=2.0, soft=0.8, grow=0.40, die=0.55),
    # the skirt falls from the hip
    dict(path=[(19.6, 93.0), (21.4, 85.0), (22.4, 76.0), (22.6, 62.0)], height=0.66, steep=3.0, soft=1.9, grow=0.5, die=0.2),
    dict(path=[(-20.4, 91.0), (-21.8, 83.0), (-22.4, 75.0), (-22.4, 62.0)], height=0.66, steep=1.8, soft=3.0, grow=0.5, die=0.2),
    dict(path=[(28.0, 94.0), (29.6, 86.5), (30.4, 77.0), (30.4, 62.0)], height=0.52, steep=2.6, soft=2.0, grow=0.5, die=0.2),
    dict(path=[(-28.6, 95.0), (-30.2, 86.5), (-31.0, 77.0), (-31.0, 62.0)], height=0.61, steep=2.0, soft=2.8, grow=0.5, die=0.2),
    # the sleeve's weight pulls at the armhole
    dict(path=[(20.6, 127.0), (17.0, 121.6), (13.6, 117.4), (10.0, 115.0)], height=0.48, steep=0.8, soft=1.7, grow=0.25, die=0.70),
    dict(path=[(-20.4, 125.0), (-17.4, 118.0), (-14.6, 113.0), (-11.0, 109.6)], height=0.53, steep=1.7, soft=0.8, grow=0.25, die=0.70),
    dict(path=[(-19.2, 129.6), (-16.6, 125.4), (-13.8, 122.6), (-10.8, 121.2)], height=0.37, steep=1.5, soft=0.7, grow=0.25, die=0.70),
    # the waist: it breaks in short slanting folds from the side, which run out before the edge
    dict(path=[(20.0, 109.4), (16.0, 105.2), (12.0, 102.8), (8.4, 102.6)], height=0.53, steep=0.7, soft=1.8, grow=0.25, die=0.70),
    dict(path=[(19.4, 101.2), (16.2, 98.0), (12.8, 96.6), (9.2, 97.2)], height=0.44, steep=0.7, soft=1.6, grow=0.25, die=0.70),
    dict(path=[(-19.8, 106.4), (-16.0, 103.6), (-12.6, 103.0), (-9.0, 104.4)], height=0.51, steep=1.8, soft=0.7, grow=0.25, die=0.70),
    dict(path=[(-20.2, 99.4), (-16.8, 95.4), (-13.0, 93.6), (-9.8, 94.4)], height=0.48, steep=1.7, soft=0.7, grow=0.25, die=0.70),
    # drops in the skirt
    dict(path=[(14.2, 86.0), (15.0, 80.0), (15.6, 74.0), (16.0, 62.0)], height=0.57, steep=0.9, soft=1.9, grow=0.45, die=0.2),
    dict(path=[(-15.4, 85.4), (-15.8, 79.0), (-16.6, 73.0), (-17.2, 62.0)], height=0.62, steep=1.9, soft=0.9, grow=0.45, die=0.2)]
BACK = [
    # from the collar over the blades to below the arm
    dict(path=[(4.4, 140.5), (9.0, 134.5), (13.6, 127.5), (17.0, 119.0)], height=0.34, steep=3.2, soft=1.5, grow=0.40, die=0.60),
    dict(path=[(-4.2, 139.5), (-8.6, 132.5), (-13.2, 126.0), (-17.4, 121.0)], height=0.38, steep=1.4, soft=3.2, grow=0.40, die=0.60),
    # the room for the arms hangs down behind them: a long fold to the waist, and a shorter one beside it
    dict(path=[(18.8, 134.0), (16.8, 123.5), (12.8, 112.8), (6.6, 102.8)], height=0.62, steep=1.1, soft=3.0, grow=0.35, die=0.60),
    dict(path=[(-18.9, 133.0), (-16.4, 122.0), (-12.0, 111.0), (-6.4, 101.5)], height=0.62, steep=2.9, soft=1.0, grow=0.35, die=0.60),
    dict(path=[(12.4, 130.0), (10.4, 121.5), (7.2, 113.5), (2.6, 107.0)], height=0.32, steep=1.1, soft=2.6, grow=0.45, die=0.55),
    dict(path=[(-11.8, 129.0), (-9.8, 120.0), (-6.6, 111.5), (-2.8, 105.0)], height=0.34, steep=2.6, soft=1.1, grow=0.45, die=0.55),
    # the small of the back sinks together
    dict(path=[(14.6, 106.4), (8.6, 101.6), (1.4, 99.4), (-6.0, 100.4)], height=0.46, steep=0.9, soft=2.3, grow=0.35, die=0.50),
    dict(path=[(-15.0, 107.6), (-9.2, 103.0), (-2.2, 101.4), (4.6, 102.8)], height=0.42, steep=2.3, soft=0.9, grow=0.35, die=0.50),
    dict(path=[(-14.0, 99.6), (-9.6, 96.0), (-4.6, 94.6), (1.0, 95.2)], height=0.30, steep=2.1, soft=0.8, grow=0.40, die=0.55),
    # the skirt falls from the seat
    dict(path=[(8.6, 94.0), (10.2, 86.0), (11.0, 77.0), (11.2, 62.0)], height=0.34, steep=1.8, soft=3.0, grow=0.5, die=0.2),
    dict(path=[(-7.4, 94.0), (-9.0, 85.5), (-9.8, 77.0), (-10.0, 62.0)], height=0.34, steep=3.0, soft=1.8, grow=0.5, die=0.2)]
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
