"""The three-piece suit's trousers: high and full, a sharp pressed crease, hardly narrower down to a hem of 47 cm round, as they were worn from the war's
end on. Under the waistcoat they lie closer to the waist. (The cut is that of the double-breasted suit.)"""
import numpy as np

from run import like

#        height  inside  outside  front   back
CUT = np.array([(102, 0, 12.3, -13.9, 3.6), (97, 0, 13.3, -14.2, 5.4), (93.5, 0, 14.5, -13.6, 7.8), (89, 0, 15.9, -12.9, 9.8), (84, 0, 17.0, -12.1, 10.5),
                (76.2, 0, 17.6, -11.4, 10.2), (72, 0.6, 17.8, -10.8, 9.9), (60, 2.2, 18.3, -9.1, 9.9), (45, 4.0, 18.8, -7.2, 10.9),
                (30, 5.5, 18.8, -5.7, 11.8), (15, 6.0, 18.6, -5.2, 12.1), (4, 6.2, 18.5, -5.8, 11.9)], float)[::-1]
like(globals(), CUT=CUT, PRESS=(1.50, 3.6), SHARP=0.72,
     FOLDS=lambda common: {s: [(line, 0.85 * high, 1.1 * flat, 1.1 * steep, dip) for line, high, flat, steep, dip in folds] for s, folds in common.items()})
