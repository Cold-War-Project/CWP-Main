"""The model train_electric, built by tools/3d/vehicles.py, which also paints its texture."""
from vehicles import *


def build(sheet, level):
    p = docks.Part(sheet)
    w = 0.185
    full, end = section(w, 0.10, 0.44, 0.515), section(w * 0.86, 0.12, 0.42, 0.485)
    loft(p, [(-0.90, end), (-0.80, full), (0.80, full), (0.90, end)] if level < 2 else [(-0.90, full), (0.90, full)],
         rail_strips("side_electric"), "side_electric", "side_electric")
    for way in (-1, 1):
        y = way * 0.904
        for s in (-1, 1):
            x0, x1 = sorted((s * 0.018, s * 0.135))
            pts = [(x0, y, 0.33), (x1, y, 0.33), (x1, y, 0.42), (x0, y, 0.42)]
            p.panel(pts if way < 0 else [pts[1], pts[0], pts[3], pts[2]], "glass")
            if level < 2:
                p.box(s * 0.10 - 0.02, y - 0.008, s * 0.10 + 0.02, y + 0.008, 0.20, 0.235, "lamp")
    for y in (-0.52, 0.52):
        pantograph(p, level, y, 0.51, 0.26)
    if level < 2:
        p.box(-0.08, -0.28, 0.08, 0.28, 0.505, 0.545, "dark")
    bogies(p, level, (-0.52, 0.52))
    return p
