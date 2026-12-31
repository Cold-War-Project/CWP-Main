"""What the wide suit has on it and under it: lapels of 11 cm whose points nearly reach the sleeves, a collar to match, large flaps,
long shirt collar points, a tie of 11 cm with a big knot."""
import numpy as np

from form import BREAK_Y, EDGE_X
from run import like

POINT = np.array([16.6, 135.1])
like(globals(),
     GORGE=np.array([5.3, 140.0]), NOTCH=np.array([10.6, 136.4]), POINT=POINT, TIP2=np.array([13.9, 140.7]),
     LAPEL_EDGE=np.array([(EDGE_X, BREAK_Y - 0.4), (-0.2, 109.0), (2.75, 113.3), (7.9, 120.2), (12.9, 127.6), tuple(POINT)]),
     COLLAR_FRONT=(13.3, 143.3),
     COLLAR_EDGE=[(12.6, 145.8, -3.4), (11.9, 146.1, 0.8), (10.2, 145.7, 4.1), (6.9, 144.8, 6.5), (3.3, 144.2, 7.5), (0, 144.0, 7.8)],
     LOW_BUTTON_Y=93.8,
     FLAP=(8.8, 91.0, 16.8, 6.6, 1.0), WELT=((8.4, 123.6), (15.8, 125.4), 2.5, 0.42),
     CUFF=1.85, SHIRT=(11.2, 2.2, 0.55, None),
     FALL=[(4.8, 135.3, -13.5), (6.7, 139.6, -11.4), (7.3, 143.5, -7.9), (7.4, 146.3, -2.9), (6.4, 147.3, 1.6), (3.4, 147.5, 3.8), (0, 147.5, 4.4)],
     KNOT=(145.1, 5.2, [2.30, 2.85, 2.80, 2.35, 2.00, 1.85], [1.30, 1.80, 2.00, 1.95, 1.75, 1.55]),
     # 11 cm wide where it shows; from there down it narrows to its point behind the buttoned front, which it would come through
     BLADE=(140.9, [(0, 1.35), (1.0, 1.55), (2.2, 2.05), (4.5, 2.85), (9, 3.70), (16, 4.55), (22, 5.05), (25, 4.90), (28.5, 3.20), (31, 2.20), (34, 1.60)], 1.2, 0.25))
