"""The Zhongshan suit's trousers: plain and straight, a little wider in the leg than the two-button suit's, one soft crease."""
import numpy as np

from run import like

#        height  inside  outside  front   back
CUT = np.array([(102, 0, 12.4, -14.0, 3.6), (97, 0, 13.4, -14.4, 5.6), (93.5, 0, 14.6, -13.7, 8.2), (89, 0, 16.0, -12.7, 10.8), (84, 0, 17.3, -12.0, 11.7),
                (76.2, 0, 18.1, -11.4, 11.2), (72, 0.7, 18.3, -10.7, 10.5), (60, 2.7, 18.5, -8.7, 10.0), (45, 4.6, 18.8, -6.6, 10.9),
                (30, 5.8, 18.8, -5.1, 11.8), (15, 6.0, 18.7, -4.8, 12.3), (4, 6.1, 18.6, -5.4, 12.1)], float)[::-1]
like(globals(), CUT=CUT, PRESS=(1.15, 4.2), SHARP=0.60)
