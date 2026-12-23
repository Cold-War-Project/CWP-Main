"""The model airliner_prop, built by tools/3d/airliner_prop.py, which also paints its texture."""
from airliner_prop import *


def build(level):
    sides = (16, 10, 6)[level]
    foil = jet.FOIL if level == 0 else jet.FOIL_FAR
    keep = range(13) if level == 0 else ((0, 2, 4, 6, 7, 9, 11, 12) if level == 1 else (0, 3, 6, 7, 10, 12))
    hull = [HULL[i] for i in keep]
    parts = [jet.tube("hull%d" % level, [(s * LENGTH, r, z) for s, r, z in hull], sides, jet.R_HULL, start=-LENGTH / 2)]
    fin = [(0.06, 0.74, 0, 0.40, 0.045), (0.46, 0.96, 0, 0.19, 0.020)]
    parts.append(jet.surface("fin%d" % level, fin, foil, jet.R_FIN, jet.R_FIN, upright=True))
    for side in (-1, 1):
        wing = WING if level == 0 else [WING[0], WING[1], WING[3]]
        parts.append(jet.surface("wing%d_%d" % (level, side), wing, foil, jet.R_WING_TOP, jet.R_WING_LOW, side))
        tail = [(0.02, 0.86, 0.050, 0.27, 0.030), (0.50, 0.96, 0.066, 0.15, 0.014)]
        parts.append(jet.surface("tail%d_%d" % (level, side), tail, foil, jet.R_TAIL, jet.R_TAIL, side))
        for out, lead, height in ((0.42, -0.24, -0.052), (0.80, -0.20, -0.016)):
            engine(parts, level, side * out, lead, height)
    return parts
