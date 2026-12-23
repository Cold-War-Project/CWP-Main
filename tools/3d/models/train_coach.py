"""The model train_coach, built by tools/3d/vehicles.py, which also paints its texture."""
from vehicles import *


def build(side):
    def shape(sheet, level):
        p = docks.Part(sheet)
        body = section(0.18, 0.09, 0.42, 0.50)
        loft(p, [(-0.85, body), (0.85, body)], rail_strips(side), "dark", "dark")
        if level < 2:
            for y0, y1 in ((-0.875, -0.85), (0.85, 0.875)):
                p.box(-0.09, y0, 0.09, y1, 0.10, 0.44, "dark")
            if level == 0:
                for y in (-0.6, -0.2, 0.2, 0.6):
                    p.box(-0.04, y - 0.05, 0.04, y + 0.05, 0.49, 0.518, "roof")
        bogies(p, level, (-0.55, 0.55))
        return p
    return shape
