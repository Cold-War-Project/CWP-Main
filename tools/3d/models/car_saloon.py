"""The model car_saloon, built by tools/3d/vehicles.py, which also paints its texture."""
from vehicles import *


def build(colour):
    def shape(sheet, level):
        p = docks.Part(sheet)
        name = "paint_" + colour
        low = 0.055 if level < 2 else 0.02

        def ring(w, belt, top):
            return [(w * 0.94, low), (w, belt * 0.72), (w * 0.93, belt), (0, top)]
        body = [(-0.50, ring(0.165, 0.145, 0.150)), (-0.46, ring(0.185, 0.170, 0.180)), (-0.16, ring(0.195, 0.195, 0.210)),
                (0.26, ring(0.195, 0.195, 0.205)), (0.46, ring(0.180, 0.180, 0.186)), (0.50, ring(0.165, 0.150, 0.155))]
        if level == 2:
            body = [body[i] for i in (0, 2, 3, 5)]
        loft(p, body, [(name, 0.4, 1), (name, 0.2, 0.4), (name, 0.0, 0.2)], name, name)
        glass = [(-0.17, [(0.170, 0.19), (0.168, 0.192), (0, 0.205)]), (-0.05, [(0.172, 0.19), (0.138, 0.300), (0, 0.308)]),
                 (0.16, [(0.172, 0.19), (0.138, 0.300), (0, 0.308)]), (0.31, [(0.165, 0.19), (0.160, 0.192), (0, 0.200)])]
        screen = [("glass", 0, 1), ("glass", 0.1, 0.9)]
        loft(p, glass, [("glass", 0, 1), (name, 0.0, 0.2)], "glass", "glass", {0: screen, 2: screen})
        wheels(p, level, (-0.31, 0.31), 0.198, 0.075)
        if level < 2:
            for y0, y1 in ((-0.525, -0.495), (0.495, 0.525)):
                p.box(-0.175, y0, 0.175, y1, 0.070, 0.095, "chrome")
            for side in (-1, 1):
                p.box(side * 0.125 - 0.022, -0.503, side * 0.125 + 0.022, -0.47, 0.105, 0.140, "lamp")
                p.box(side * 0.140 - 0.016, 0.47, side * 0.140 + 0.016, 0.503, 0.105, 0.135, "tail")
            if level == 0:
                p.box(-0.085, -0.506, 0.085, -0.48, 0.102, 0.135, "chrome")
                for side in (-1, 1):
                    p.box(side * 0.198 - 0.002, -0.44, side * 0.198 + 0.002, 0.44, 0.128, 0.134, "chrome")
        return p
    return shape
