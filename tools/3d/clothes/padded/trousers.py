"""The padded suit's trousers: full in the thigh and nearly straight down to a hem of 44 cm round."""
import numpy as np

from run import like

#        height  inside  outside  front   back
CUT = np.array([(102, 0, 12.5, -14.1, 3.6), (97, 0, 13.5, -14.5, 5.4), (93.5, 0, 14.7, -13.8, 7.8), (89, 0, 16.1, -12.8, 9.9), (84, 0, 17.3, -12.1, 10.7),
                (76.2, 0, 18.1, -11.6, 10.5), (72, 0.6, 18.3, -11.0, 10.2), (60, 2.3, 18.7, -9.2, 10.0), (45, 4.1, 18.9, -7.0, 10.8),
                (30, 5.6, 18.7, -5.3, 11.5), (15, 6.1, 18.4, -4.6, 11.7), (4, 6.4, 18.1, -5.3, 11.4)], float)[::-1]
like(globals(), CUT=CUT, PRESS=(1.40, 3.8), SHARP=0.68,
     FOLDS=lambda common: {s: [(line, 0.8 * high, 1.15 * flat, 1.2 * steep, dip) for line, high, flat, steep, dip in folds] for s, folds in common.items()})
