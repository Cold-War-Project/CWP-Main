"""Road and rail traffic: saloon cars, lorries, diesel, electric and high-speed trains, coaches.

    blender --background --factory-startup --python tools/3d/vehicles.py -- [OUT_DIR]

Original models and textures, in map units (vanilla's car is about 1.0 long, its diesel engine 2.05,
its coach 1.73). Front at -y (game -z), wheels on z = 0. The wheels do not turn.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import docks
import kit
import pdxblender

TEXTURE = "cwp_vehicle_01"
PAINTS = {"red": (142, 48, 42), "blue": (88, 124, 142), "cream": (196, 186, 156)}


def paint():
    sheet = kit.Sheet(1024, seed=61)
    rng = sheet.rng
    for name, colour in PAINTS.items():
        s = sheet.strip("paint_" + name, 24, colour, rough=70, spec=150, grain=0.015)
        s.shade(0, 0.9, 1, 1, 0.7)
    sheet.strip("glass", 24, (40, 52, 60), rough=35, spec=150, grain=0.01)
    sheet.strip("chrome", 12, (176, 178, 178), rough=60, spec=160, metal=190)
    sheet.strip("tyre", 16, (36, 35, 34), rough=215)
    sheet.strip("hub", 12, (150, 150, 146), rough=90, metal=120)
    sheet.strip("lamp", 12, (232, 224, 190), rough=60).light[:] = 235
    sheet.strip("tail", 10, (150, 30, 26), rough=70).light[:] = 90
    sheet.strip("dark", 16, (44, 43, 42), rough=190)
    s = sheet.strip("cab", 24, (56, 92, 74), rough=95)
    s = sheet.strip("cargo", 64, (182, 178, 164), rough=140)
    for k in range(24):
        s.shade(k / 24, 0, k / 24 + 0.004, 1, 0.8)
    s.shade(0, 0, 1, 0.05, 0.8)
    s.shade(0, 0.88, 1, 1, 0.72)
    s = sheet.strip("tilt", 48, (104, 110, 84), rough=215, grain=0.05)
    for k in range(16):
        s.shade(k / 16, 0, k / 16 + 0.012, 1, 0.78)
    sheet.strip("roof", 32, (104, 104, 102), rough=170, grain=0.04)
    s = sheet.strip("bogie", 32, (52, 48, 45), rough=200, grain=0.06)
    for k in range(16):
        s.shade(k / 16, 0.2, k / 16 + 0.03, 0.9, 0.6)

    # Sides of rail vehicles: one repeat is one vehicle.
    s = sheet.strip("side_diesel", 80, (138, 44, 38), rough=110)
    s.rect(0, 0.50, 1, 0.74, (196, 184, 150))
    s.rect(0, 0.47, 1, 0.50, (44, 42, 40))
    s.shade(0, 0.92, 1, 1, 0.65)
    for k in (0.30, 0.42, 0.54, 0.66, 0.78):  # engine room grilles
        s.rect(k, 0.12, k + 0.08, 0.38, (60, 52, 48), 180, height=-1)
        for i in range(5):
            s.rect(k, 0.14 + i * 0.05, k + 0.08, 0.155 + i * 0.05, (104, 92, 84))
    s.window(0.19, 0.12, 0.225, 0.40, panes=1, lit=1, edge=0.003)
    s = sheet.strip("side_electric", 80, (44, 84, 72), rough=110)
    s.rect(0, 0.62, 1, 0.70, (200, 176, 92))
    s.shade(0, 0.92, 1, 1, 0.65)
    for k in range(6):
        s.rect(0.20 + k * 0.1, 0.16, 0.20 + k * 0.1 + 0.07, 0.42, (38, 58, 54), 170, height=-1)
        for i in range(4):
            s.rect(0.20 + k * 0.1, 0.19 + i * 0.06, 0.27 + k * 0.1, 0.205 + i * 0.06, (74, 104, 96))
    for x in (0.09, 0.87):
        s.window(x, 0.12, x + 0.04, 0.44, panes=1, lit=1, edge=0.003)
    for name, base, band in (("side_fast", (206, 206, 200), (40, 72, 132)), ("side_green", (58, 82, 58), (190, 172, 110)),
                             ("side_blue", (52, 78, 110), (194, 190, 178)), ("side_coach_fast", (206, 206, 200), (40, 72, 132))):
        s = sheet.strip(name, 64, base, rough=100)
        s.shade(0, 0.92, 1, 1, 0.65)
        if name.endswith("fast"):
            s.rect(0, 0.12, 1, 0.56, band)
            s.rect(0, 0.86, 1, 0.92, band)
        else:
            s.rect(0, 0.62, 1, 0.67, band)
        for k in range(12):
            if name == "side_fast" and k < 6:
                continue
            x = 0.09 + k * 0.07
            s.window(x, 0.17, x + 0.05, 0.50, frame=(170, 170, 162), panes=1, lit=0.85, edge=0.003)
        for x in (0.945,) if name == "side_fast" else (0.025, 0.945):
            s.rect(x, 0.12, x + 0.035, 0.92, [c * 0.8 for c in base], height=-1)
            s.window(x + 0.008, 0.18, x + 0.027, 0.45, panes=1, lit=0.6, edge=0.002)
    return sheet


def loft(p, stations, strips, front, back, over=None):
    """Body through cross-sections. stations: front (-y) to back, each (y, [(x, z), ...]) with the right
    half of the section from the sill up to the centre line. strips: (name, top row, bottom row) for
    each step of the section; over = {interval: strips} for intervals that differ."""
    uv = p.sheet.uv
    start, long = stations[0][0], stations[-1][0] - stations[0][0]
    for n, ((yb, b), (ya, a)) in enumerate(zip(stations, stations[1:])):  # b lies nearer the front
        sa, sb = (ya - start) / long, (yb - start) / long
        for i, (name, t0, t1) in enumerate((over or {}).get(n, strips)):
            for side in (1, -1):
                pts = [(side * b[i][0], yb, b[i][1]), (side * a[i][0], ya, a[i][1]),
                       (side * a[i + 1][0], ya, a[i + 1][1]), (side * b[i + 1][0], yb, b[i + 1][1])]
                tex = [uv(name, sb, t1), uv(name, sa, t1), uv(name, sa, t0), uv(name, sb, t0)]
                if pts[2] == pts[3] or pts[0] == pts[1]:
                    continue
                p.face(pts if side > 0 else pts[::-1], tex if side > 0 else tex[::-1])
    for (y, ring), name, way in ((stations[0], front, 1), (stations[-1], back, -1)):
        half = [(x, z) for x, z in ring if x > 1e-6]
        outline = half + [(0, z) for x, z in ring if x <= 1e-6] + [(-x, z) for x, z in half[::-1]]
        low, high = min(z for _, z in outline), max(z for _, z in outline)
        wide = max(abs(x) for x, _ in outline)
        outline = outline if way > 0 else [(-x, z) for x, z in outline]
        p.face([(x, y, z) for x, z in outline],
               [uv(name, 0.04 + 0.03 * x / wide, 0.95 - 0.9 * (z - low) / (high - low)) for x, z in outline])


def wheel(p, x, y, r, wide, sides):
    """Wheel with its hub on the outside; x is the outer face."""
    way = 1 if x > 0 else -1
    ring = [(r * math.cos(2 * math.pi * k / sides), r * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
    ring = ring if way > 0 else ring[::-1]
    uv = p.sheet.uv
    for radius, name, out in ((1.0, "tyre", 0.0), (0.55, "hub", 0.003)):
        p.face([(x + way * out, y + a * radius, r + b * radius) for a, b in ring],
               [uv(name, 0.1 + 0.01 * a / r, 0.5 + 0.4 * b / r) for a, b in ring])
    for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
        inner = x - way * wide
        p.face([(x, y + c, r + d), (x, y + a, r + b), (inner, y + a, r + b), (inner, y + c, r + d)],
               [uv("tyre", s, t) for s, t in ((0, 0), (0.02, 0), (0.02, 1), (0, 1))])


def wheels(p, level, places, half, r, wide=0.05):
    for y in places:
        for side in (-1, 1):
            if level == 2:
                a, b = sorted((side * half, side * (half - wide)))
                p.box(a, y - r * 0.85, b, y + r * 0.85, 0, r * 1.7, "tyre")
                continue
            wheel(p, side * half, y, r, wide, 12 if level == 0 else 7)


def saloon(colour):
    def build(sheet, level):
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
    return build


def cabin(p, level, y0, y1, half, foot, high, bonnet=0.0):
    """Lorry cab, optionally with a bonnet in front."""
    if bonnet:
        p.box(-half * 0.62, y0 - bonnet, half * 0.62, y0, foot, foot + (high - foot) * 0.48, "cab")
        if level < 2:
            p.box(-half * 0.5, y0 - bonnet - 0.006, half * 0.5, y0 - bonnet, foot + 0.02, foot + (high - foot) * 0.42, "dark")
            for side in (-1, 1):
                p.box(side * half * 0.8 - 0.045, y0 - bonnet, side * half * 0.8 + 0.045, y0, foot, foot + 0.07, "cab")
    lamp_y = y0 - bonnet
    middle = foot + (high - foot) * 0.50
    loft(p, [(y0, [(half, foot), (half, middle), (half * 0.93, high - 0.02), (0, high)]),
             (y1, [(half, foot), (half, middle), (half * 0.93, high - 0.02), (0, high)])],
         [("cab", 0.3, 1), ("glass" if level == 2 else "cab", 0, 0.3), ("cab", 0, 0.1)], "cab", "cab")
    p.panel([(-half * 0.88, y0 - 0.004, middle + 0.01), (half * 0.88, y0 - 0.004, middle + 0.01),
             (half * 0.82, y0 - 0.004, high - 0.035), (-half * 0.82, y0 - 0.004, high - 0.035)], "glass")
    if level < 2:
        for side in (-1, 1):
            pts = [(side * (half + 0.004), y0 + 0.03, middle + 0.01), (side * (half + 0.004), y1 - 0.07, middle + 0.01),
                   (side * (half * 0.94 + 0.004), y1 - 0.07, high - 0.045), (side * (half * 0.94 + 0.004), y0 + 0.03, high - 0.045)]
            p.panel(pts if side > 0 else pts[::-1], "glass")
            p.box(side * half * 0.78 - 0.025, lamp_y - 0.010, side * half * 0.78 + 0.025, lamp_y + 0.01, foot + 0.015, foot + 0.055, "lamp")
        p.box(-half, lamp_y - 0.028, half, lamp_y - 0.008, foot - 0.03, foot + 0.005, "dark")


def lorry(sheet, level):
    p = docks.Part(sheet)
    cabin(p, level, -0.50, -0.24, 0.185, 0.115, 0.46, 0.20)
    p.box(-0.10, -0.66, 0.10, 0.70, 0.085, 0.125, "dark")
    w, foot, eave = 0.205, 0.165, 0.46
    side = [(w, foot), (w, eave), (w * 0.72, eave + 0.07), (0, eave + 0.09)]
    p.box(-w, -0.20, w, 0.72, 0.125, 0.166, "dark")
    loft(p, [(-0.20, side), (0.72, side)], [("tilt", 0, 1), ("tilt", 0, 0.3), ("tilt", 0, 0.2)], "tilt", "tilt")
    wheels(p, level, (-0.52, 0.34, 0.52), 0.200, 0.085, 0.06)
    if level < 2:
        for s in (-1, 1):
            p.box(s * 0.16 - 0.02, 0.70, s * 0.16 + 0.02, 0.728, 0.13, 0.16, "tail")
    return p


def artic(sheet, level):
    p = docks.Part(sheet)
    cabin(p, level, -1.12, -0.80, 0.205, 0.115, 0.60)
    p.box(-0.10, -1.10, 0.10, -0.25, 0.085, 0.130, "dark")
    p.box(-0.215, -0.74, 0.215, 1.12, 0.185, 0.665, "cargo", "roof")
    p.box(-0.11, -0.70, 0.11, 1.10, 0.125, 0.186, "dark")
    wheels(p, level, (-0.94, -0.46, -0.28, 0.66, 0.85), 0.210, 0.085, 0.07)
    if level < 2:
        for s in (-1, 1):
            p.box(s * 0.17 - 0.025, 1.11, s * 0.17 + 0.025, 1.128, 0.195, 0.225, "tail")
            p.box(s * 0.15 - 0.012, -0.36, s * 0.15 + 0.012, -0.32, 0.02, 0.185, "dark")
    return p


def bogies(p, level, places, half=0.135):
    for y in places:
        p.box(-half, y - 0.20, half, y + 0.20, 0.035 if level < 2 else 0.0, 0.115, "bogie")
        if level < 2:
            wheels(p, level, (y - 0.12, y + 0.12), half + 0.006, 0.055, 0.03)


def section(w, foot, eave, top):
    return [(w * 0.97, foot), (w, foot + 0.05), (w, eave), (w * 0.66, top - 0.02), (0, top)]


def rail_strips(name):
    return [(name, 0.86, 1), (name, 0, 0.86), ("roof", 0, 0.5), ("roof", 0.5, 1)]


def diesel(sheet, level):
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


def pantograph(p, level, y, foot, high):
    if level == 2:
        return
    for s in (-1, 1):
        p.bar((s * 0.08, y + 0.10, foot), (s * 0.05, y - 0.08, foot + high * 0.5), 0.010, "dark")
        p.bar((s * 0.05, y - 0.08, foot + high * 0.5), (s * 0.07, y + 0.06, foot + high), 0.010, "dark")
    p.box(-0.13, y + 0.05, 0.13, y + 0.07, foot + high, foot + high + 0.010, "chrome")


def electric(sheet, level):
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


def fast(sheet, level):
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


def coach(side):
    def build(sheet, level):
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
    return build


VEHICLE = """		shader = "standard"
		additional_shader_defines = { "EMISSIVE_NIGHT" }
		shader_file = "gfx/FX/pdxmesh.shader\""""

ROAD = (0.0, 1.5, 0.5)  # vanilla's car changes at the same sizes


def publish(folder, name, build, sheet, sound=None, particle=None, spot=None, percent=(0.0, 6.0, 3.0), scale=None):
    shapes, settings = [], []
    files = ["%s_%s.dds" % (TEXTURE, end) for end in ("diffuse", "normal", "properties")]
    for level in range(3):
        shape = "%s_LOD_%dShape" % (name, level)
        shapes.append((shape, level, [build(sheet, level).finish("%s%d" % (name, level))], files, "standard"))
        settings.append(kit.SETTING.format(shape=shape, texture=TEXTURE, shading=VEHICLE))
    pdxblender.export_shapes(folder / (name + ".mesh"), shapes, percent, {"loc_light": spot} if spot else None)
    levels = "".join("\t\tlod = { index = %d percent = %s }\n" % (i, p) for i, p in enumerate(percent) if i)
    text = "# Cold War Project: generated by tools/3d/vehicles.py\n\npdxmesh = {\n\tname = \"%s_mesh\"\n\tfile = \"%s.mesh\"\n\n" % (name, name)
    text += "\tlod_percentages = {\n" + levels + "\t}\n" + "".join(settings) + "}\n"
    text += "\nentity = {\n\tname = \"%s_entity\"\n\tpdxmesh = \"%s_mesh\"\n\n\tdefault_state = \"moving\"\n\tstate = {\n\t\tname = \"moving\"\n" % (name, name)
    if particle:
        node = 'node = "loc_light" ' if spot else ""
        text += "\n\t\tstart_event = { time = 0 %sparticle = \"%s\" trigger_once = yes }\n" % (node, particle)
    if sound:
        text += "\t\tstart_event = { sound = { soundeffect = \"event:/SFX/Vehicles/%s\" } keep_sound = yes }\n" % sound
    (folder / (name + ".asset")).write_bytes((text + "\t}\n" + ("\n\tscale = %s\n" % scale if scale else "") + "}\n").encode("utf-8"))


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/infrastructure/vehicles"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    for i, colour in enumerate(PAINTS, 1):
        publish(out, "cwp_car_saloon_%02d" % i, saloon(colour), sheet, "car", percent=ROAD, scale=0.4)
    publish(out, "cwp_truck_lorry_01", lorry, sheet, "flatbed_truck", percent=ROAD, scale=0.45)
    publish(out, "cwp_truck_artic_01", artic, sheet, "flatbed_truck", percent=ROAD, scale=0.45)
    publish(out, "cwp_train_diesel_01", diesel, sheet, "train/diesel", "trains/diesel_lights", (0, -1.03, 0.33))
    publish(out, "cwp_train_electric_01", electric, sheet, "train/electric", "trains/electric_lights_01", (0, -0.92, 0.22))
    publish(out, "cwp_train_fast_01", fast, sheet, "train/electric", "trains/electric_lights_01", (0, -1.0, 0.18))
    for name in ("green", "blue", "coach_fast"):
        publish(out, "cwp_train_coach_" + name.replace("coach_", ""), coach("side_" + name), sheet, None, "trains/passenger_lights")


if __name__ == "__main__":
    main()
