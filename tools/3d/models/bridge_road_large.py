"""Low cable-stayed bridge with two pairs of concrete pylons."""
from bridges import DEEP, ROAD, RUN, Part

EDGE, FACE, PYLON, TOP = 0.405, 1.46, 0.64, 1.06


def build(sheet, level):
    p = Part(sheet, level, "road_large")
    p.surface(ROAD, "road", (-FACE, FACE))
    p.abutment(FACE, 0.425, 0.080, [(0.450, 1.56, p.z(1.56) + 0.10), (0.475, 1.72, 0.085), (0.500, p.end, -0.01)])

    start = p.mark()
    # edge beam with a sharp nose against the wind
    p.ribbon(p.along(0.355, 0.004 - p.end, p.end - 0.004, p.pick(0.018, 0.018, 0)), 0.080, lambda y: p.z(y) - 0.020, "fascia", "top", p.pick("lte", "lte", "t"), 0.05)
    line = p.stations(-p.end, p.end)
    upper, lower = ((EDGE + 0.012, -0.022), (0.395, 0.018), (0, 0.4)), ((0.340, -0.085), (EDGE + 0.012, -0.022), (0.4, 1))
    flush = ((0.385, -0.075), (0.395, p.pick(0.018, 0.018, 0)), (0, 1))
    for a, b in zip(line, line[1:]):
        za, zb = p.z(a), p.z(b)
        for (x0, d0), (x1, d1), rows in p.pick((upper, lower), (flush,), (flush,)):
            p.quad([(x0, a, za + d0), (x0, b, zb + d0), (x1, b, zb + d1), (x1, a, za + d1)], "fascia", (b - a) * RUN, a * RUN, rows)
    p.handrail(p.along(0.386, -1.62, 1.62, 0.016), 0.085, rails=p.pick(2, 1, 1), every=0.20, thin=2.5)
    if level == 0:  # guard rail
        p.ribbon(p.along(0.334, -1.72, 1.72, 0.050), 0.016, lambda y: p.z(y) + 0.012, "galv", faces="lrte", tall=0.04)

    for way in (-1, 1):
        y = way * PYLON
        # pylon: a leg that narrows upwards and leans over the deck, on a pier with cutwaters
        rows = p.pick(((DEEP, 0.475, 0.052, 0.080), (0.16, 0.468, 0.044, 0.066), (0.62, 0.452, 0.034, 0.050), (TOP, 0.436, 0.026, 0.040)),
                      ((DEEP, 0.475, 0.052, 0.080), (TOP, 0.436, 0.026, 0.040)),
                      ((DEEP, 0.470, 0.050, 0.076), (TOP, 0.436, 0.026, 0.040)))
        for (z0, x0, w0, d0), (z1, x1, w1, d1) in zip(rows, rows[1:]):
            low = [(x0 - w0, y - d0, z0), (x0 + w0, y - d0, z0), (x0 + w0, y + d0, z0), (x0 - w0, y + d0, z0)]
            high = [(x1 - w1, y - d1, z1), (x1 + w1, y - d1, z1), (x1 + w1, y + d1, z1), (x1 - w1, y + d1, z1)]
            for k in range(4):
                j = (k + 1) % 4  # the strip runs up the leg
                p.quad([low[j], high[j], high[k], low[k]], "pale", (z1 - z0) * 0.5, z0 * 0.5 + 0.23 * k)
        p.quad(high, "top", 0.03)
        if level == 0:
            p.box(0.415, y - 0.062, 0.457, y + 0.062, 0.17, 0.205, "pale", top="top", below=False)  # collar at the deck
            for q in (-1, 1):  # recess that holds the cables
                a, b = (0.446, 0.434) if q > 0 else (0.434, 0.446)
                p.quad([(a, y + q * 0.0465, 0.72), (b, y + q * 0.0465, 0.72), (b, y + q * 0.0425, 1.02), (a, y + q * 0.0425, 1.02)], "dark", 0.1)
        if level == 0:
            p.box(0.427, y - 0.012, 0.445, y + 0.012, TOP, TOP + 0.024, "galv")
            for k, q in enumerate((-1, 1)):
                p.plate(0.436 + q * 0.0095, y, TOP + 0.014, 0.024, 0.02, 10, q)
            p.plate(0.5195, y, 0.10, 0.05, 0.05, 11, 1)
            for z in (0.34, 0.60):
                p.box(0.40, y - 0.060, 0.505, y + 0.060, z, z + 0.012, "pale", top="top")
        # cables: harp of stays from the leg to the edge of the deck
        count = p.pick(5, 3, 2)
        for q in (-1, 1):
            reach = (PYLON - 0.03) if q * way < 0 else (1.38 - PYLON)
            for k in range(count):
                f = (k + 1) / count
                foot = y + q * reach * (0.08 + 0.92 * f)
                head = 0.42 + 0.58 * f
                a, b = (0.437, y + q * 0.04, head), (0.403, foot, p.z(foot) + 0.012)
                if level < 2:
                    p.rod(a, b, p.pick(0.0052, 0.0062), "cable")
                else:  # from afar a flat band with two faces
                    band = [(*a[:2], a[2] - 0.012), (*b[:2], b[2] - 0.012), b, a]
                    p.quad(band, "cable")
                    p.quad(band[::-1], "cable")
                if level == 0 and k > 1:
                    p.box(0.392, foot - 0.012, 0.414, foot + 0.012, p.z(foot) + 0.010, p.z(foot) + 0.034, "bar_blue", top="bar_blue")
    p.twin(start, x=-1)

    for way in (-1, 1):  # beam under the deck between the legs, foundation
        y = way * PYLON
        if level < 2:
            p.box(-0.44, y - 0.045, 0.44, y + 0.045, 0.02, p.z(y) - 0.05, "pale")
            p.box(-0.53, y - 0.095, 0.53, y + 0.095, DEEP, -0.045, "wall", top="top")
            if level == 0:
                p.rubble(0.44, *sorted((way * FACE, way * (FACE - 0.03))), top=-0.03, spread=0.08)
    for x, y in ((0.41, -1.22), (0.41, 1.22), (-0.41, 0.0), (-0.41, -1.05), (-0.41, 1.05))[:p.pick(4, 2, 0)]:
        p.lamp(x, y, p.z(y) + 0.01, 0.44, 0.085)
    return [p.finish("road_large%d" % level)]
