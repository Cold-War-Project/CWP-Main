"""The model airliner_jet, built by tools/3d/airliner_jet.py, which also paints its texture."""
from airliner_jet import *


def build(level):
    """All parts of one level of detail."""
    sides = (16, 10, 6)[level]
    foil = FOIL if level == 0 else FOIL_FAR
    hull = HULL if level == 0 else [HULL[i] for i in ((0, 2, 4, 6, 7, 9, 11, 12) if level == 1 else (0, 3, 6, 7, 10, 12))]
    parts = [tube("hull%d" % level, [(s * LENGTH, r, z) for s, r, z in hull], sides, R_HULL, start=-LENGTH / 2)]
    fin = [(0.08, 0.90, 0, 0.50, 0.050), (0.56, 1.29, 0, 0.21, 0.022)]
    parts.append(surface("fin%d" % level, fin, foil, R_FIN, R_FIN, upright=True))
    for side in (-1, 1):
        parts.append(surface("wing%d_%d" % (level, side), wing_stations(4 if level == 0 else 3), foil, R_WING_TOP, R_WING_LOW, side))
        tail = [(0.02, 1.10, 0.055, 0.30, 0.030), (0.52, 1.42, 0.095, 0.13, 0.014)]
        parts.append(surface("tail%d_%d" % (level, side), tail, foil, R_TAIL, R_TAIL, side))
        for out, lead, height in ((0.46, -0.08, -0.140), (0.90, 0.235, -0.100)):
            pod(parts, level, side * out, lead, height)
    return parts
