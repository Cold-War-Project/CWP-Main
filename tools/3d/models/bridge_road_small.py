"""Prestressed concrete slab over a brook, with steel guard rails."""
from bridges import ROAD, Part

EDGE = 0.405  # half width of the slab
FACE = 0.50  # where the abutments begin


def build(sheet, level):
    p = Part(sheet, level, "road_small")
    p.surface(ROAD, "road", (-FACE, FACE))
    p.abutment(FACE, EDGE + 0.02, 0.075, [(0.445, 0.60, p.z(0.60) + 0.035), (0.465, 0.72, p.z(0.72) + 0.03), (0.485, p.end, -0.01)])

    start = p.mark()
    p.ribbon(p.along(0.36, 0.004 - p.end, p.end - 0.004, p.pick(0.018, 0.018, 0)), 0.09, lambda y: p.z(y) - 0.075, "fascia", "top", "rlte" if level < 2 else "rt", 0.10)
    # guard rail: a steel beam on posts, turned down at both ends
    ends, up = 0.70, 0.100
    beam = p.along(0.352, -ends, ends, up)
    p.ribbon(beam, 0.014, lambda y: p.z(y) + up - 0.042, "galv", faces="lrte" if level < 2 else "lrt", tall=0.042)
    if level < 2:
        for way in (-1, 1):
            a, b = (0.352, way * ends, p.z(ends) + up - 0.02), (0.372, way * 0.805, p.z(0.805) + 0.012)
            p.bar(a, b, 0.014, 0.040, "galv")
        for i in range(p.pick(13, 7)):
            y = ends * (2 * i / p.pick(12, 6) - 1) * 0.985
            p.box(0.360, y - 0.007, 0.376, y + 0.007, p.z(y) + 0.012, p.z(y) + up - 0.004, "galv", top="galv" if level == 0 else None)
    # striped markers at the ends of the parapet
    for y in (-0.60, 0.60) if level < 2 else ():
        z = p.z(y) + 0.018
        p.box(0.383, y - 0.014, 0.399, y + 0.014, z, z + 0.15, "galv", top="galv")
        p.plate(0.4005, y, z + 0.112, 0.028, 0.07, 7, 1)
        p.plate(0.3815, y, z + 0.112, 0.028, 0.07, 7, -1)
    if level == 0:
        for y in (-0.36, -0.12, 0.12, 0.36):  # drain spouts
            p.box(0.402, y - 0.012, 0.424, y + 0.012, p.z(y) - 0.060, p.z(y) - 0.042, "dark", top="top")
    p.twin(start, x=-1)

    if level < 2:  # water main along one side
        x = 0.432
        p.rod((x, -0.56, p.z(0.56) - 0.040), (x, 0, 0.140), 0.017, "bar_blue", p.pick(6, 4))
        p.rod((x, 0, 0.140), (x, 0.56, p.z(0.56) - 0.040), 0.017, "bar_blue", p.pick(6, 4))
        for y in (-0.44, -0.22, 0, 0.22, 0.44) if level == 0 else ():
            p.box(0.402, y - 0.006, 0.452, y + 0.006, p.z(y) - 0.080, p.z(y) - 0.030, "galv", top="galv")
        p.plate(0.4275 + 0.024, 0.60, 0.075, 0.06, 0.036, 0, 1)
    p.lamp(0.415, -0.42, p.z(0.42), 0.44, 0.09)
    p.lamp(-0.415, 0.42, p.z(0.42), 0.44, 0.09)
    if level < 2:
        for way in (-1, 1):
            p.rubble(0.42, *sorted((way * FACE, way * (FACE - 0.03))), top=-0.03, spread=0.09)
    return [p.finish("road_small%d" % level)]
