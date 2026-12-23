"""The model mount_gun, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """Enclosed gun house with one long barrel."""
    p = docks.Part(sheet)
    p.cylinder(0, 0, -0.02, 0.03, 0.125, 0.125, 10, "steel", 0.4)
    block(p, -0.15, 0.13, 0.22, 0.025, 0.19, 0.13, 0.09, 0.03, "house_plain", "house_plain")
    p.bar((0, -0.10, 0.115), (0, -0.46, 0.140), 0.034, "steel", width_b=0.024, caps=True)
    return p, {"gun": (0, -0.46, 0.14)}
