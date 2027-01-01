"""The safari suit's trousers: straight, of the jacket's light cloth, with a pressed crease and a little wider below the knee, as about 1970."""
import numpy as np

from run import like

#        height  inside  outside  front   back
CUT = np.array([(102, 0, 12.4, -14.0, 3.6), (97, 0, 13.4, -14.4, 5.6), (93.5, 0, 14.6, -13.7, 8.1), (89, 0, 15.9, -12.7, 10.4), (84, 0, 17.0, -12.0, 11.2),
                (76.2, 0, 17.6, -11.4, 10.8), (72, 0.7, 17.8, -10.7, 10.3), (60, 2.7, 18.0, -8.7, 9.8), (45, 4.7, 18.5, -6.5, 10.7),
                (30, 5.6, 18.9, -5.2, 12.0), (15, 5.6, 19.1, -5.0, 12.8), (4, 5.6, 19.1, -5.6, 12.8)], float)[::-1]
like(globals(), CUT=CUT, PRESS=(1.35, 3.8), SHARP=0.66)
