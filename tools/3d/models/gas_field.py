"""The model gas_field, built by tools/3d/extraction.py, which also paints its texture."""
from extraction import *

FLARE = (0.80, 0.80, 0.98)
WELLS = ((-0.80, -0.78), (-0.44, -0.80), (-0.80, -0.46), (-0.44, -0.48))
CATCHER = (-0.10, -0.86, 0.84, -0.50)  # slug catcher
RACK = (-0.62, 0.90, -0.14)  # pipe rack: ends, y
SPHERES = ((0.36, 0.34), (0.70, 0.34))
HALL = (-0.90, 0.36, -0.30, 0.68)


def well(p, x, y, k):
    """Wellhead: a Christmas tree of valves inside its fence, a flow line leaving it. About 110, 26 and 10 triangles."""
    L, tone = p.level, (RED, YELLOW)[k % 2]
    if L == 2:
        return crate(p, x - 0.022, y - 0.022, x + 0.022, y + 0.022, DEEP, 0.120, tone, tone)
    crate(p, x - 0.050, y - 0.050, x + 0.050, y + 0.050, DEEP, 0.014, "concrete", "concrete")
    rod(p, (x, y, 0.010), (x, y, 0.150), 0.026, tone[0])
    rod(p, (x - 0.052, y, 0.092), (x + 0.052, y, 0.092), 0.022, tone[0])
    if L:
        return
    for a, b, z in ((-0.052, 0, 0.092), (0.052, 0, 0.092), (0, 0, 0.150)):
        lathe(p, x + a, y + b, [(0.016, z - 0.012), (0.016, z + 0.012)], 6, "steel", 0.1, cap="steel")
    for z in (0.050,):
        lathe(p, x, y, [(0.022, z), (0.022, z + 0.012), (0, z + 0.014)], 6, "steel", 0.1)
    pipe(p, ((x + 0.052, y, 0.092), (x + 0.085, y, 0.092), (x + 0.085, y, 0.0)), 0.009, 4, "pipe")
    wire(p, ((x - 0.10, y - 0.10), (x + 0.12, y - 0.10), (x + 0.12, y + 0.10), (x - 0.10, y + 0.10), (x - 0.10, y - 0.10)), 0.040)


def wells(p):
    for k, (x, y) in enumerate(WELLS):
        well(p, x, y, k)
    if p.level < 2:
        for x, y in ((-0.18, -0.66), (-0.23, -0.34)):
            duct(p, cut(((-0.88, y, 0.020), (x - 0.04, y, 0.020), (x, y + 0.04, 0.020), (x, -0.15, 0.020)), 0.35), 0.013, (4, 3)[p.level], "tank" if y < -0.5 else "pipe", 0.3)


def slug_catcher(p):
    """Fingers of wide pipe that fall towards the far end, where the liquid gathers."""
    L, (x0, y0, x1, y1) = p.level, CATCHER
    n = (8, 6, 4)[L]
    if L == 2:
        for k in range(n):
            y = y0 + (y1 - y0) * k / (n - 1)
            crate(p, x0, y - 0.036, x1, y + 0.036, DEEP, 0.075, "column", ("tank", 0.8, 0.2 * k))
        return
    step = (y1 - y0) / (n - 1)
    for k in range(n):
        y = y0 + step * k
        main_pipe(p, ((x0, y, 0.098), (x1, y, 0.050)), 0.0185 if L == 0 else 0.022, (6, 4)[L], "tank" if k % 2 else "column")
    for x, z, r in ((x0, 0.100, 0.026), (x1, 0.050, 0.026)):
        main_pipe(p, ((x, y0 - 0.035, z), (x, y1 + 0.035, z)), r, (7, 4)[L], "column")
        for y, s in ((y0 - 0.0355, 1), (y1 + 0.0355, -1)):  # blind flanges
            turns = [2 * math.pi * (k + 0.5) / (7, 4)[L] for k in range((7, 4)[L])]
            p.face([(x + s * 1.1 * r * math.cos(a), y, z + 1.1 * r * math.sin(a)) for a in turns],
                   [p.sheet.uv("steel", 0.3 + 0.02 * math.cos(a), 0.5 + 0.2 * math.sin(a)) for a in turns])
    for f in (0.12, 0.40, 0.68, 0.92)[::1 + L]:
        x = x0 + (x1 - x0) * f
        crate(p, x - 0.012, y0 - 0.026, x + 0.012, y1 + 0.026, DEEP, 0.078 - 0.048 * f, "concrete", "concrete")
    pipe(p, ((x0, y1 + 0.03, 0.100), (x0, y1 + 0.10, 0.100), (x0, RACK[2] - 0.02, 0.130)), 0.020, (5, 3)[L], "column", BRIGHT)
    if L == 0:
        pipe(p, ((x1, y1 + 0.03, 0.050), (x1, -0.20, 0.050), (x1, -0.15, 0.125)), 0.014, 5, "pipe")
        deck(p, x0 - 0.075, y0 + 0.02, x0 - 0.035, y1 - 0.02, 0.070, "l", 3)


def rack(p):
    """Pipe rack that joins everything."""
    L, (x0, x1, y) = p.level, RACK
    if L == 2:
        for x in (x0 + 0.03, (x0 + x1) / 2, x1 - 0.03):
            crate(p, x - 0.014, y - 0.040, x + 0.014, y + 0.040, DEEP, 0.112, "steel")
        return crate(p, x0, y - 0.045, x1, y + 0.045, 0.110, 0.160, "pipe", ("tank", 1.5, 0))
    for off, r, strip in ((-0.036, 0.013, "pipe"), (-0.004, 0.016, "tank"), (0.032, 0.014, "column")):
        main_pipe(p, ((x0, y + off, 0.125 + r), (x1, y + off, 0.125 + r)), r, (5, 3)[L], strip)
    n = (6, 3)[L]
    for k in range(n):
        x = x0 + 0.03 + (x1 - x0 - 0.06) * k / (n - 1)
        for v in (-0.052, 0.052):
            rod(p, (x, y + v, -0.04), (x, y + v, 0.150 if L == 0 else 0.125), 0.013, "steel")
        beam(p, (x, y - 0.056, 0.112), (x, y + 0.056, 0.112), 0.014, 0.012, "steel")


def dehydration(p):
    """Glycol columns with their reboiler."""
    L = p.level
    if L < 2:
        crate(p, -0.58, 0.00, 0.10, 0.24, DEEP, 0.016, "concrete", "concrete")
    column(p, -0.46, 0.12, [(0.044, 0), (0.044, 0.620)], 0.060, ((0.540, -170, -20),), (0.150, (-0.46, -0.10, 0.150)), side=-90, ladders=180, first=0.016)
    column(p, -0.30, 0.12, [(0.044, 0), (0.044, 0.560)], 0.060, ((0.480, -170, -20),), (0.150, (-0.30, -0.10, 0.150)), side=-90, ladders=0, first=0.016)
    if L == 2:
        return
    column(p, -0.16, 0.12, [(0.030, 0), (0.030, 0.360)], 0.050)
    vessel(p, (-0.09, 0.10, 0.082), (0.06, 0.10, 0.082), 0.036, "tank", (8, 4)[L], 0.6, L == 0)
    if L == 0:
        for x in (-0.06, 0.03):
            crate(p, x - 0.010, 0.072, x + 0.010, 0.128, 0.014, 0.060, "concrete")
        lathe(p, 0.03, 0.10, [(0.012, 0.110), (0.010, 0.300)], 6, "steel", 0.1, cap="coal")
        beam(p, (-0.43, 0.12, 0.470), (-0.33, 0.12, 0.470), 0.028, 0.008, YELLOW, "steel", "steel")


def spheres(p):
    """Two pressure spheres on legs, their crowns joined by a gangway."""
    L, r, z = p.level, 0.128, 0.190
    n, rings = ((10, 6), (7, 4), (5, 3))[L]
    for x, y in SPHERES:
        profile = [(r * math.sin(math.pi * k / rings), z - r * math.cos(math.pi * k / rings)) for k in range(rings + 1)]
        profile[0], profile[-1] = (0, z - r), (0, z + r)
        lathe(p, x, y, profile, n, "tank", 1, x)
        if L == 2:
            crate(p, x - 0.07, y - 0.07, x + 0.07, y + 0.07, DEEP, z - 0.05, "steel")
            continue
        for k in range((8, 4)[L]):
            a = 2 * math.pi * (k + 0.5) / (8, 4)[L]
            q = x + r * 0.98 * math.cos(a), y + r * 0.98 * math.sin(a)
            rod(p, (*q, -0.04), (*q, z + 0.010), (0.015, 0.018)[L], "steel")
    if L:
        return
    (x0, y), (x1, _) = SPHERES
    top = z + r
    beam(p, (x0 - 0.02, y, top - 0.002), (x1 + 0.02, y, top - 0.002), 0.030, 0.009, YELLOW, "steel", None, YELLOW)
    for v in (-0.013, 0.013):
        rail(p, (x0 - 0.02, y + v, top + 0.007), (x1 + 0.02, y + v, top + 0.007), 4)
    m = (x0 + x1) / 2
    stairs(p, (m, y - 0.210, -0.005), (m, y - 0.012, top - 0.002), 0.026)
    crate(p, x0 - 0.165, y - 0.160, x1 + 0.160, y + 0.160, DEEP, 0.010, "concrete", "concrete")


def compressors(p):
    """Compressor hall with exhaust stacks and gas coolers beside it."""
    L, (x0, y0, x1, y1) = p.level, HALL
    barn(p, corner_ring(*HALL), 0.170, 0.235, "cladwin", "clad")
    if L == 2:
        return
    door(p, (x0 + 0.08, y0), (x0 + 0.20, y0), 0.125, 2)
    door(p, (x0, y0 + 0.22), (x0, y0 + 0.10), 0.125, 1)
    n = (4, 2)[L]
    for k in range(n):
        x = x0 + 0.09 + (x1 - x0 - 0.18) * k / (n - 1)
        lathe(p, x, y1 + 0.045, [(0.022, DEEP), (0.022, 0.150), (0.013, 0.170), (0.013, 0.330)][::1 + 2 * L], (6, 5)[L], "column", 0.2, cap="coal")
    for k in range(2 if L == 0 else 1):  # coolers
        a, b = (x1 + 0.07 + 0.155 * k, x1 + 0.21 + 0.155 * k) if L == 0 else (x1 + 0.07, x1 + 0.365)
        crate(p, a, y0 + 0.08, b, y1 + 0.02, 0.050 if L == 0 else DEEP, 0.100, ("louvre", 0.12 * (1 + 2 * L), 0.005), "steel", under="steel" if L == 0 else None)
        for y in (y0 + 0.145, y1 - 0.045) if L == 0 else ():
            lathe(p, (a + b) / 2, y, [(0.054, 0.100), (0.050, 0.118)], 8, "tank", 0.2, 0.1)
            disc(p, (a + b) / 2, y, 0.1175, 0.050, 3, 8)
            for x in (a + 0.008, b - 0.008):
                rod(p, (x, y, -0.03), (x, y, 0.052), 0.012, "steel")
    if L == 0:
        for x in (x0 + 0.18, x0 + 0.42):
            roof_vent(p, x, (y0 + y1) / 2, 0.235, 0.024, 0.055, "box", 0.02)
        pipe(p, ((x0 + 0.30, y0, 0.060), (x0 + 0.30, 0.02, 0.060), (x0 + 0.30, -0.10, 0.140)), 0.015, 5, "column", BRIGHT)


def flare(p):
    """Tall flare, red and white towards its tip."""
    L, (x, y, top) = p.level, FLARE
    n, r = (7, 5, 3)[L], (0.016, 0.018, 0.022)[L]
    for a, b, s, rows in ((DEEP, 0.52, "column", (0.55, 0.95)), (0.52, 0.76, "signal", (0.0, 1.0)), (0.76, top, "signal", (0.0, 1.0)))[:3 if L < 2 else 2]:
        lathe(p, x, y, [(r, a), (r, b if L < 2 or a < 0.5 else top)], n, s, 0.2, a, rows, cap="coal" if b == top else None)
    flame(p, x, y, top, 0.030, 0.130)
    if L == 0:
        crate(p, x - 0.036, y - 0.036, x + 0.036, y + 0.036, DEEP, 0.028, "concrete", "concrete")
        ladder(p, (x - 0.024, y, 0.028), (x - 0.024, y, top - 0.02), 180, 0.018, 0.16)
        for k in range(3):
            a = math.radians(90 + 120 * k)
            c, s = math.cos(a), math.sin(a)
            rod(p, (x + 0.125 * c, y + 0.125 * s, -0.02), (x + r * c, y + r * s, 0.76), 0.006, "coal")


def yard(p):
    """Control building, valve manifold, road, fence."""
    L = p.level
    block(p, 0.52, 0.02, 0.86, 0.13, None, 0.095, "control", 1)
    if L == 2:
        return
    road(p, ((-0.96, -0.24), (0.96, -0.30)), 0.095)
    lorry(p, 0.36, -0.275, 88, 2 if L else 0, 0.18)
    if L:
        return
    door(p, (0.66, 0.02), (0.72, 0.02), 0.070, 3)
    rod(p, (0.80, 0.08, 0.090), (0.80, 0.08, 0.300), 0.009, "signal")
    for k in range(2):  # manifold by the wells
        x = -0.12 + 0.080 * k
        rod(p, (x, -0.41, 0.0), (x, -0.41, 0.075), 0.015, "pipe")
        lathe(p, x, -0.41, [(0.018, 0.075), (0, 0.084)], 6, "signal", 0.05, rows=(0.1, 0.4))
    duct(p, ((-0.18, -0.41, 0.045), (0.02, -0.41, 0.045)), 0.012, 4, "pipe", 0.2)
    wire(p, ((-0.30, -0.93), (0.93, -0.93), (0.93, 0.92), (0.30, 0.92)), 0.040)
    wire(p, ((-0.94, 0.00), (-0.94, 0.86), (-0.40, 0.86)), 0.040)
    mast(p, 0.17, 0.10, 0.260, 30)


def build(sheet, level):
    """Gas field: wellheads, slug catcher, dehydration columns, spheres, compressor hall, flare."""
    p = Part(sheet, level)
    for piece in (wells, slug_catcher, rack, dehydration, spheres, compressors, flare, yard):
        piece(p)
    return p.done(), {"locator_chimney": FLARE}
