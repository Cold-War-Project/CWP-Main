"""The model replenishment, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """Fleet oiler with its transfer posts."""
    p = docks.Part(sheet)
    d = hull(p, 10.2, 1.42, 0.52, BLUFFER[level], 0.28)
    block(p, 2.10, 4.10, 1.16, d, d + 0.34, 1.12)
    block(p, 2.20, 3.80, 1.02, d + 0.34, d + 0.64, 0.98)
    block(p, 2.26, 3.10, 0.96, d + 0.64, d + 0.84, 0.92, 0.03, 0, "bridge")
    funnel(p, level, 3.48, 0.40, 0.50, d + 0.64, d + 1.16, 0.04)
    pole(p, level, 2.85, d + 0.84, d + 1.42)
    for y in (-2.55, -1.35, -0.15, 1.05):  # gallows for hoses and stores
        for s in (-1, 1):
            p.bar((s * 0.46, y, d), (s * 0.46, y, d + 0.92), 0.075, "house_plain", width_b=0.05)
            if level < 2:
                p.bar((s * 0.46, y, d + 0.80), (s * 0.80, y, d + 0.94), 0.035, "steel")
                if level == 0:
                    p.bar((s * 0.80, y, d + 0.92), (s * 0.50, y, d + 0.22), 0.020, "dark")
        p.bar((-0.46, y, d + 0.89), (0.46, y, d + 0.89), 0.055, "house_plain")
    for x in ((-0.20, -0.10, 0.10, 0.20) if level == 0 else (0,)):
        if level < 2:
            p.bar((x, -3.0, d + 0.06), (x, 2.05, d + 0.06), 0.045, "steel")
    if level == 0:
        for y in (-1.95, -0.75, 0.45):
            p.box(-0.26, y - 0.22, 0.26, y + 0.22, d + 0.09, d + 0.22, "raft", "deck")
    landing_spot(p, level, 4.55, d, 0.25)
    return p, {"gun_fore": (0, -3.70, d + 0.04)}
