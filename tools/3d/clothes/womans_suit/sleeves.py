"""The woman's sleeves: set in smoothly over a light pad, a third slimmer than the man's: 31 cm round the upper arm and 21 at the end."""
import numpy as np

from hers import hers

hers(globals(),
     swap=[("step((t - 40) / 8)", "step((t - 38) / 8)"), ("step((F.t - 38) / 6)", "step((F.t - 36) / 6)"), ("step((46 - F.t) / 4)", "step((44 - F.t) / 4)"),      # her arm ends at 47.7 cm
           ("step((t - 38) / 6)) * step((46 - t) / 4)", "step((t - 36) / 6)) * step((44 - t) / 4)"),
           ("gap = 0.45 + 0.35 * step((y - 112) / 6) * step((132 - y) / 4) * (np.abs(Q[..., 0]) > 19)", "gap = np.full(y.shape, 0.45)")],
     #      cm    outwards, inwards, front, back, how square: as slim as vanilla's tailored jacket, 31 cm round the upper arm, 27 at the elbow, 21 at the end
     FORM=[(-6, 5.10, 5.5, 6.1, 6.7, 2.40), (2, 5.15, 5.4, 5.5, 6.3, 2.35), (6, 4.95, 5.2, 5.0, 5.8, 2.30), (11, 4.55, 5.2, 4.55, 5.3, 2.35),
           (14, 4.35, 5.1, 4.4, 5.0, 2.35), (17, 4.15, 4.9, 4.35, 4.7, 2.35), (20, 4.00, 4.7, 4.3, 4.5, 2.30), (23, 3.90, 4.5, 4.15, 4.3, 2.25),
           (26, 3.75, 4.3, 3.9, 4.2, 2.25), (30, 3.55, 4.0, 3.75, 4.1, 2.20), (35, 3.35, 3.65, 3.6, 3.75, 2.15), (42, 3.20, 3.35, 3.5, 3.55, 2.10),
           (50, 3.10, 3.20, 3.45, 3.5, 2.05)],
     HEAD=dict(reach=9.0, corner=(2.4, -1.15), sharp=0.85, wide=(5.5, 14.0)),
     # the man's folds, as much smaller as the sleeve is slimmer, and flatter: it is pressed and has less cloth to spare
     DEEP=lambda d: 0.66 * d, NET=lambda n: dict(n, first=5.8, last=36.0, gap=2.6, bow=(0.4, 1.5), steep=(0.9, 2.0)),
     RIDGES=lambda r: {s: [(line, 0.72 * high, 0.85 * flat, 0.90 * steep, deep, 0.85 * out) for line, high, flat, steep, deep, out in v] for s, v in r.items()})
