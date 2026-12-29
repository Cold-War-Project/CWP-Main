"""Three spans of concrete girders on wall piers."""
from bridges import DEEP, ROAD, Part

EDGE, FACE, PIER = 0.420, 1.055, 0.385


def build(sheet, level):
    p = Part(sheet, level, "road_medium")
    p.surface(ROAD, "road", (-FACE, -PIER, PIER, FACE))
    p.abutment(FACE, EDGE, 0.145, [(0.445, 1.14, p.z(1.14) + 0.08), (0.470, 1.26, 0.075), (0.490, p.end, -0.01)])

    start = p.mark()
    faces = p.pick("rltbe", "rlte", "rt")
    p.ribbon(p.along(0.370, 0.004 - p.end, p.end - 0.004, p.pick(0.016, 0.016, 0)), 0.110, lambda y: p.z(y) - 0.034, "fascia", "top", faces, 0.10)
    # concrete upstand with a steel rail on top
    p.ribbon(p.along(0.388, -1.12, 1.12, 0.066), 0.036, lambda y: p.z(y) + 0.012, "parapet", "top", "rlte" if level < 2 else "rlt", 0.054)
    p.handrail(p.along(0.388, -1.10, 1.10, 0.066), 0.056, rails=2, every=0.115, thin=3)
    # outer girder; the inner ones are never seen
    p.ribbon(p.along(0.365, -FACE, FACE, -0.034), 0.05, lambda y: p.z(y) - 0.135, "fascia", None, "r", 0.12)
    if level == 0:  # bottom flange of the girder and cross ribs
        p.ribbon(p.along(0.372, -FACE, FACE, -0.112), 0.060, lambda y: p.z(y) - 0.135, "fascia", "top", "rt", 0.1)
        for k in range(1, 6):
            for a, b in ((-FACE, -PIER), (-PIER, PIER), (PIER, FACE)):
                y = a + (b - a) * k / 6
                p.box(0.388, y - 0.008, 0.400, y + 0.008, p.z(y) - 0.114, p.z(y) - 0.036, "fascia")
    for y in (-FACE, -PIER, PIER, FACE):
        if level == 0:  # joint in the parapet
            p.box(0.401, y - 0.02, 0.4275, y + 0.02, p.z(y) - 0.036, p.z(y) + 0.070, "pale", top="top")
        if level == 0 and abs(y) == PIER:
            p.rod((0.440, y + 0.05, -0.10), (0.440, y + 0.05, p.z(y) - 0.02), 0.008, "galv", 4)
            p.plate(0.4285, y, p.z(y) + 0.016, 0.034, 0.05, 0, 1)
    p.twin(start, x=-1)

    for y in (-PIER, PIER):
        z = p.z(y) - 0.135
        if level < 2:
            p.box(-0.415, y - 0.058, 0.415, y + 0.058, z - 0.055, z + 0.012, "pale", top="top")  # pier cap
            nose, ring = 0.035, []
            for x, d in ((0.30, 1), (0.375, 0.45), (0.395, 0), (0.375, -0.45), (0.30, -1)) if level == 0 else ((0.31, 1), (0.39, 0), (0.31, -1)):
                ring.append((x, y + d * nose))
            ring += [(-a, 2 * y - b) for a, b in ring]
            for a, b in zip(ring, ring[1:] + ring[:1]):  # clockwise ring, so b comes first
                p.wall(b, a, DEEP, z - 0.055, "wall", max(abs(a[0] - b[0]), 0.05) * 0.4)
            p.rubble(0.40, y - 0.05, y + 0.05, -0.08, 0.06)
        else:
            p.box(-0.36, y - 0.032, 0.36, y + 0.032, DEEP, z, "wall")
        if level == 0:
            for x in (-0.36, 0.36):
                p.box(x - 0.03, y - 0.03, x + 0.03, y + 0.03, z + 0.012, z + 0.024, "dark")
    for x, y in ((0.425, -0.77), (-0.425, 0.0), (0.425, 0.77))[:p.pick(3, 3, 1)]:
        p.lamp(x, y, p.z(y) + 0.01, 0.46, 0.10)
    if level < 2:
        for way in (-1, 1):
            p.rubble(0.44, *sorted((way * FACE, way * (FACE - 0.03))), top=-0.02, spread=0.08)
    return [p.finish("road_medium%d" % level)]
