"""The model mount_gun_twin, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """Gun house of the 1940s with two barrels."""
    p = docks.Part(sheet)
    p.cylinder(0, 0, -0.02, 0.03, 0.14, 0.14, 10, "steel", 0.4)
    block(p, -0.14, 0.17, 0.27, 0.025, 0.20, 0.25, 0.05, 0.01, "house_plain", "house_plain")
    for x in (-0.055, 0.055):
        p.bar((x, -0.10, 0.115), (x, -0.42, 0.135), 0.028, "steel", width_b=0.020, caps=True)
    return p, {"gun": (0, -0.42, 0.135)}
