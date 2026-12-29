"""Concrete viaduct: a slim box girder on pairs of round columns."""
from bridges import DEEP, RUN, TRACK, Part

FACE, PIERS, EDGE = 1.03, (-0.52, 0.0, 0.52), 0.455


def build(sheet, level):
    p = Part(sheet, level, "viaduct")
    p.surface(TRACK, "track", (-FACE, FACE), 0.37, FACE, "top")
    p.abutment(FACE, 0.44, 0.110, [(0.460, 1.12, p.z(1.12) + 0.09), (0.470, 1.36, 0.055), (0.480, 1.785, -0.03)], 0.05, 0.06, inner=TRACK - 0.01)

    start = p.mark()
    ends = 1.10
    # upstand, then the wing of the box girder, sloping in to its web
    p.ribbon(p.along(0.408, -ends, ends, 0.055), 0.094, lambda y: p.z(y) - 0.022, "parapet", "top", "rlte" if level < 2 else "rlt", 0.08)
    line = p.stations(-ends, ends)
    wing, web = ((0.300, -0.052), (EDGE, -0.022), (0.2, 0.5)), ((0.290, -0.130), (0.330, -0.040), (0.4, 1))
    for a, b in zip(line, line[1:]):
        za, zb = p.z(a), p.z(b)
        for (x0, d0), (x1, d1), rows in p.pick((wing, web), (web,), ()):
            p.quad([(x0, a, za + d0), (x0, b, zb + d0), (x1, b, zb + d1), (x1, a, za + d1)], "fascia", (b - a) * RUN, a * RUN, rows)
    p.handrail(p.along(0.430, -ends, ends, 0.055), 0.115, "galv", 3, 0.105, 0.005, 3)
    for y in PIERS:
        z = p.z(y) - 0.130
        p.drum(0.345, y, DEEP, z - 0.040, 0.054, "pale", 0.044, sides=p.pick(10, 7, 4), repeat=0.3)
        if level < 2:  # refuge over each pier
            p.box(0.452, y - 0.065, 0.496, y + 0.065, p.z(y) - 0.030, p.z(y) + 0.056, "parapet", top="walk")
            foot = p.z(y) + 0.056
            for d in (-0.060, 0.060) if level == 0 else ():
                p.rod((0.488, y + d, foot), (0.488, y + d, foot + 0.115), 0.005, "galv")
                p.rod((0.430, y + d, foot + 0.115), (0.488, y + d, foot + 0.115), 0.005, "galv")
                p.rod((0.488, y - 0.060, foot + 0.10 + d / 4), (0.488, y + 0.060, foot + 0.10 + d / 4), 0.005, "galv")
        if level == 0:
            p.rod((0.412, y + 0.07, -0.10), (0.412, y + 0.07, p.z(y) - 0.02), 0.008, "galv", 4)
            p.plate(0.5005, y, p.z(y) + 0.014, 0.060, 0.036, 0, 1)
    if level == 0:  # duct for cables, clipped to the outer face
        p.ribbon(p.along(0.462, -FACE, FACE, 0.004), 0.014, lambda y: p.z(y) - 0.016, "galv", faces="rt", tall=0.02)
        for y in (-0.78, 0.78):
            p.box(0.340, y - 0.028, 0.366, y + 0.028, p.z(y), p.z(y) + 0.105, "galv", top="galv")
            p.plate(0.3355, y, p.z(y) + 0.054, 0.054, 0.098, 9, -1)
    p.twin(start, x=-1, slide=0)

    for y in PIERS:
        z = p.z(y) - 0.130
        p.box(-0.415, y - 0.056, 0.415, y + 0.056, z - 0.042, z + 0.016, "pale", top="top" if level < 2 else None)
        if level < 2:
            p.box(-0.430, y - 0.085, 0.430, y + 0.085, DEEP, -0.085, "wall", top="top")
    if level < 2:
        for way in (-1, 1):
            p.rubble(0.44, *sorted((way * FACE, way * (FACE - 0.03))), top=-0.04, spread=0.08)
    return [p.finish("viaduct%d" % level)]
