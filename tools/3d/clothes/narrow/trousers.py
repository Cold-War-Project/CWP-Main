"""The narrow suit's trousers: slim in the thigh, tapered to a hem of 37 cm round, the crease pressed sharper."""
import numpy as np

from run import like

#        height  inside  outside  front   back
CUT = np.array([(102, 0, 12.2, -13.8, 3.6), (97, 0, 12.9, -14.1, 5.4), (93.5, 0, 13.8, -13.4, 7.8), (89, 0, 15.0, -12.4, 9.8), (84, 0, 16.0, -11.6, 10.5),
                (76.2, 0, 16.7, -10.8, 9.9), (72, 0.9, 16.8, -10.0, 9.2), (60, 3.5, 16.8, -7.6, 8.7), (45, 5.8, 16.9, -5.2, 9.5),
                (30, 7.3, 16.9, -3.5, 10.1), (15, 7.7, 16.8, -3.0, 10.3), (4, 7.9, 16.7, -3.9, 10.1)], float)[::-1]
like(globals(), CUT=CUT, PRESS=(1.45, 3.4), SHARP=0.75)
