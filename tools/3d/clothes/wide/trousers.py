"""The wide suit's trousers: close at the thigh, from the knee on wider down to a hem of 57 cm round."""
import numpy as np

from run import like

#        height  inside  outside  front   back
CUT = np.array([(102, 0, 12.3, -13.9, 3.6), (97, 0, 13.0, -14.2, 5.4), (93.5, 0, 14.0, -13.5, 7.9), (89, 0, 15.2, -12.5, 10.0), (84, 0, 16.2, -11.7, 10.7),
                (76.2, 0, 16.9, -10.9, 10.1), (72, 0.9, 17.0, -10.1, 9.4), (60, 3.3, 17.0, -7.8, 8.9), (47, 5.5, 17.2, -5.6, 9.6),
                (40, 5.9, 17.5, -5.2, 10.4), (30, 5.8, 18.3, -5.3, 11.5), (15, 5.2, 19.4, -6.2, 12.9), (4, 4.9, 20.0, -6.9, 13.4)], float)[::-1]
like(globals(), CUT=CUT, PRESS=(1.45, 3.6), SHARP=0.70)

THIGH = 0.55, 78.0, 5.0                                              # beside the fly: how much of what the hips hold goes with the thigh, around which height, how far up and down
_weights = weights


def weights(q, s):
    """Beside the fly the skin goes with the thigh almost alone, the cloth did so by a half only: with a raised leg the smallest
    build's skin came out through cloth that had stayed with the hips. The fly itself stays with them."""
    W, (much, y, reach) = _weights(q, s), THIGH
    x, hips, thigh = np.abs(q[:, 0]), BONES.index("body_root"), BONES.index("bn_%s_hip" % ("l" if s > 0 else "r"))
    k = much * step((x - 0.8) / 2.2) * (1 - step((x - 7) / 4)) * np.exp(-((q[:, 1] - y) / reach) ** 2) * step((-3 - q[:, 2]) / 4)
    W[:, thigh] += W[:, hips] * k
    W[:, hips] *= 1 - k
    return W
