"""Concrete trough: two deep edge beams that hold the ballast, in one span."""
from bridges import DEEP, TRACK, Part

FACE, X, WIDE, UP = 0.50, 0.420, 0.090, 0.160


def build(sheet, level):
    p = Part(sheet, level, "trough")
    p.surface(TRACK, "track", wide=X - 0.03, face=FACE, edge="top")
    p.abutment(FACE, 0.44, 0.12, [(0.470, 0.61, p.z(0.61) + 0.10), (0.485, 0.72, 0.09), (0.495, p.end, -0.01)], 0.05, UP - 0.02, inner=TRACK - 0.01)

    start = p.mark()
    ends = 0.60
    p.ribbon(p.along(X, -ends, ends, UP), WIDE, lambda y: p.z(y) - 0.110, "wall", "top", p.pick("rltb", "rlt", "rlt"), 0.42)
    # coping, a little wider than the beam
    if level < 2:
        p.ribbon(p.along(X, -0.52, 0.52, UP + 0.022), WIDE + 0.030, lambda y: p.z(y) + UP, "pale", "top", "rlt", 0.05)
    for k in range(p.pick(9, 5, 0)):  # ribs on the outer face
        y = 0.54 * (2 * k / p.pick(8, 4, 1) - 1)
        p.box(X + 0.044, y - 0.020, X + 0.064, y + 0.020, p.z(y) - 0.100, p.z(y) + UP, "pale", top="top")
    # end pillars
    for y in (-FACE - 0.075, FACE + 0.075):
        p.box(X - 0.052, y - 0.058, X + 0.084, y + 0.058, DEEP, p.z(y) + 0.205, "wall", top="top" if level == 2 else None)
        if level < 2:
            p.box(X - 0.059, y - 0.065, X + 0.091, y + 0.065, p.z(y) + 0.205, p.z(y) + 0.220, "pale", top="top")
            p.plate(X + 0.0855, y, p.z(y) + 0.130, 0.075, 0.048, 0, 1)
    if level < 2:
        p.handrail(p.along(X, -0.50, 0.50, UP + 0.022), 0.095, "galv", 2, 0.125, 0.0052)
        # cable pipe with clips along the inner face
        p.ribbon(p.along(X - 0.052, -0.50, 0.50, 0.115), 0.016, lambda y: p.z(y) + 0.085, "galv", faces="lte", tall=0.03)
    if level == 0:
        for y in (-0.40, -0.135, 0.135, 0.40):  # drain spouts
            p.box(X + 0.044, y - 0.013, X + 0.078, y + 0.013, p.z(y) - 0.050, p.z(y) - 0.028, "dark", top="top")
    p.twin(start, x=-1, slide=0)

    if level < 2:
        for way in (-1, 1):
            p.rubble(0.45, *sorted((way * FACE, way * (FACE - 0.03))), top=-0.03, spread=0.09)
    if level == 0:  # ladder down to the water
        for y in (0.445, 0.475):
            p.rod((X + 0.078, y, -0.14), (X + 0.078, y, 0.30), 0.0045, "galv")
        for k in range(10):
            z = -0.12 + k * 0.042
            p.rod((X + 0.078, 0.445, z), (X + 0.078, 0.475, z), 0.0035, "galv")
    return [p.finish("trough%d" % level)]
