"""The model mount_cell, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """One open hatch of a vertical launcher; the shot goes straight up."""
    p = docks.Part(sheet)
    p.box(-0.035, -0.035, 0.035, 0.035, 0, 0.008, "dark")
    p.bar((-0.036, 0.036, 0.005), (-0.036, 0.036, 0.07), 0.010, "steel", 0.07)
    return p, {"gun": (0, 0, 0.03, "up")}
