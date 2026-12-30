"""What the narrow suit has on it and under it: lapels of 6 cm with a small notch high up, slim flaps, a white handkerchief folded
straight, a small shirt collar and a tie of 5 cm with a small knot."""
import numpy as np

from form import BREAK_Y, EDGE_X
from run import like

POINT = np.array([11.2, 139.4])
like(globals(),
     GORGE=np.array([6.0, 142.2]), NOTCH=np.array([8.9, 140.3]), POINT=POINT, TIP2=np.array([10.5, 142.1]),
     LAPEL_EDGE=np.array([(EDGE_X, BREAK_Y - 0.4), (-0.95, 113.7), (1.6, 118.0), (5.1, 124.5), (8.35, 132.0), tuple(POINT)]),
     COLLAR_FRONT=(10.9, 143.9),
     COLLAR_EDGE=[(10.9, 146.1, -3.2), (10.4, 146.8, 0.6), (8.9, 146.6, 3.55), (6.0, 145.85, 5.7), (2.95, 145.35, 6.6), (0, 145.25, 6.9)],
     LOW_BUTTON_Y=98.7,
     FLAP=(8.2, 93.4, 14.2, 3.9, 0.8), WELT=((8.2, 126.6), (15.0, 128.1), 2.15, 0), SQUARE=(0.06, 0.90, 1.05),
     CUFF=1.95, SHIRT=(11.2, 6.4, 0.25, 1.1), BAND_DEEP=3.0,
     FALL=[(4.2, 139.5, -12.35), (6.1, 142.0, -10.2), (7.1, 144.4, -7.4), (7.35, 146.5, -2.9), (6.4, 147.3, 1.6), (3.4, 147.5, 3.8), (0, 147.5, 4.4)],
     KNOT=(144.7, 3.7, [1.30, 1.50, 1.44, 1.18, 1.00, 0.92], [1.05, 1.35, 1.42, 1.34, 1.24, 1.14]),
     BLADE=(141.8, [(0, 0.72), (1.0, 0.82), (2.2, 1.00), (4.5, 1.28), (9, 1.62), (16, 1.95), (24, 2.25), (33, 2.50)], 0.6, 0.10))
