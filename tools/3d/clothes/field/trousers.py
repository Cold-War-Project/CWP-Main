"""Field trousers: the suit's trousers without pressed creases, cut wider, in the jacket's cotton."""
import numpy as np

from run import like

#        height  inside  outside  front   back     (cm on the standing figure; inside counts below the fork)
like(globals(),
     CUT=np.array([(102, 0, 12.4, -14.0, 3.6), (97, 0, 13.4, -14.4, 5.0), (93.5, 0, 14.6, -13.7, 7.0), (89, 0, 15.8, -12.7, 8.9), (84, 0, 16.4, -12.0, 9.5),
                   (76.2, 0, 16.8, -11.6, 9.5), (72, 0.8, 17.1, -11.2, 9.8), (60, 2.6, 18.0, -10.0, 10.4), (45, 4.4, 18.8, -8.0, 11.2),
                   (30, 5.9, 19.0, -6.2, 12.2), (15, 6.4, 18.6, -5.4, 12.4), (4, 6.6, 18.4, -6.0, 12.0)], float)[::-1],
     PRESS=(0.0, 4.0), SHARP=0.0,
     CUTS=(19, 20, 48))
