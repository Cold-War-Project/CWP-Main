"""The model train_fast, built by tools/3d/vehicles.py, which also paints its texture."""
from vehicles import *


def build(sheet, level):
    """High-speed power car with a long nose."""
    p = docks.Part(sheet)
    w = 0.190
    full = section(w, 0.07, 0.42, 0.50)
    nose = [(-1.04, section(w * 0.30, 0.11, 0.17, 0.19)), (-0.96, section(w * 0.62, 0.08, 0.21, 0.25)),
            (-0.80, section(w * 0.86, 0.07, 0.27, 0.325)), (-0.60, section(w * 0.97, 0.07, 0.35, 0.425)), (-0.40, full), (1.00, full)]
    if level == 2:
        nose = [nose[1], nose[3], nose[5]]
    loft(p, nose, [("side_fast", 0.86, 1), ("side_fast", 0, 0.86), ("side_fast", 0.6, 0.84), ("side_fast", 0.6, 0.84)], "side_fast", "dark")
    if level < 2:
        for s in (-1, 1):
            pts = [(0, -0.775, 0.3425), (s * 0.080, -0.775, 0.328), (s * 0.095, -0.605, 0.412), (0, -0.605, 0.4275)]
            p.panel(pts if s > 0 else [pts[1], pts[0], pts[3], pts[2]], "glass")
            p.box(s * 0.095 - 0.022, -0.975, s * 0.095 + 0.022, -0.92, 0.165, 0.190, "lamp")
    pantograph(p, level, 0.55, 0.495, 0.27)
    bogies(p, level, (-0.48, 0.62))
    return p
