"""The model corvette_missile, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """Fast missile boat."""
    p = docks.Part(sheet)
    d = hull(p, 4.3, 0.62, 0.26, LEANER[level], 0.16)
    block(p, -0.95, 0.75, 0.40, d, d + 0.16, 0.36, 0.05, 0.03)
    block(p, -0.85, -0.25, 0.34, d + 0.16, d + 0.29, 0.30, 0.04, 0.02, "bridge")
    pole(p, level, -0.12, d + 0.16, d + 0.78, 0, 2)
    dome(p, level, 0, -0.42, d + 0.29, 0.075)
    for s in (-1, 1):  # big canisters pointing forward past the bridge
        for y in (0.25, 1.05):
            if level < 2 or y > 1:
                p.bar((s * 0.21, y + 0.40, d + 0.05), (s * 0.23, y - 0.32, d + 0.17), 0.10, "raft", 0.10, caps=True)
    close_in(p, level, 0, 1.72, d, 180)
    return p, {"gun_fore": (0, -1.32, d + 0.02), "missile_aft": (0.22, 0.00, d + 0.20)}
