"""The model mount_missile, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """Twin-arm launcher with two missiles on the rails."""
    p = docks.Part(sheet)
    p.cylinder(0, 0, -0.01, 0.06, 0.12, 0.10, 10, "steel", 0.4, cap="steel")
    p.box(-0.055, -0.05, 0.055, 0.06, 0.05, 0.22, "house_plain")
    p.bar((-0.15, 0, 0.19), (0.15, 0, 0.19), 0.05, "steel", caps=True)
    for x in (-0.15, 0.15):
        p.bar((x, 0.16, 0.18), (x, -0.20, 0.25), 0.030, "steel", caps=True)
        p.bar((x, 0.22, 0.215), (x, -0.24, 0.305), 0.042, "white", caps=True)
        p.bar((x, -0.24, 0.305), (x, -0.32, 0.321), 0.042, "dark", width_b=0.010)
        for s in (-1, 1):
            blade(p, [(x, 0.08, 0.242), (x + s * 0.065, 0.16, 0.226), (x + s * 0.065, 0.21, 0.217), (x, 0.21, 0.217)], "white")
    return p, {"gun": (0, -0.32, 0.32)}
