"""The model train_diesel, built by tools/3d/vehicles.py, which also paints its texture."""
from vehicles import *


def build(sheet, level):
    """Streamlined diesel with a raised nose cab."""
    p = docks.Part(sheet)
    w = 0.185
    full = section(w, 0.10, 0.44, 0.525)
    nose = [(-1.02, section(w * 0.55, 0.12, 0.24, 0.28)), (-0.99, section(w * 0.80, 0.10, 0.28, 0.335)),
            (-0.86, section(w * 0.96, 0.10, 0.32, 0.385)), (-0.74, full), (1.02, full)]
    if level == 2:
        nose = [nose[1], nose[3], nose[4]]
    red = rail_strips("side_diesel")[:2] + [("side_diesel", 0.02, 0.10)] * 2
    loft(p, nose, rail_strips("side_diesel"), "side_diesel", "dark", {0: red, 1: red} if level < 2 else {0: red})
    if level < 2:
        for s in (-1, 1):  # windscreen halves on the slope behind the nose
            pts = [(s * 0.012, -0.845, 0.392), (s * 0.115, -0.838, 0.372), (s * 0.105, -0.752, 0.488), (s * 0.012, -0.756, 0.522)]
            p.panel(pts if s > 0 else [pts[1], pts[0], pts[3], pts[2]], "glass")
        p.cylinder(0, -1.0, 0.30, 0.355, 0.032, 0.032, 8 if level == 0 else 5, "lamp", 1, cap="chrome")
        for y in (0.0, 0.35, 0.70):
            p.box(-0.075, y - 0.10, 0.075, y + 0.10, 0.51, 0.548, "dark")
    bogies(p, level, (-0.62, 0.62))
    p.box(-0.12, -0.32, 0.12, 0.32, 0.05, 0.115, "dark")
    return p
