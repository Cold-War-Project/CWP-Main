"""The model mount_gun, built by tools/3d/warships.py, which also paints its texture."""
from fittings import *

# Gun house from the foot to the roof: height, y of front and back, half breadth, size of the front and back corners
SHELL = ((0.030, -0.136, 0.126, 0.102, 0.056, 0.026), (0.085, -0.150, 0.130, 0.110, 0.062, 0.028), (0.138, -0.120, 0.130, 0.104, 0.060, 0.030),
         (0.174, -0.070, 0.118, 0.086, 0.048, 0.028), (0.190, -0.026, 0.094, 0.060, 0.030, 0.020))
FOOT, TIP = (-0.10, 0.115), (-0.46, 0.140)  # axis of the barrel
# Barrel as (y, radius): recoil sleeve, tube, fume extractor, muzzle ring
BARREL = ((-0.160, 0.0185), (-0.236, 0.0170), (-0.242, 0.0128), (-0.306, 0.0122), (-0.314, 0.0172), (-0.350, 0.0165), (-0.362, 0.0112),
          (-0.440, 0.0098), (-0.442, 0.0140), (-0.460, 0.0135))


def tube(p, stations, strip, n=6):
    """Round body on the axis of the barrel. Returns the last ring."""
    slope = (TIP[1] - FOOT[1]) / (TIP[0] - FOOT[0])
    turns = [2 * math.pi * (i + 0.5) / n for i in range(n)]
    rings = [[(r * math.cos(a), y, FOOT[1] + (y - FOOT[0]) * slope + r * math.sin(a)) for a in turns] for y, r in stations]
    for a, b in zip(rings, rings[1:]):
        loft(p, a, b, strip)
    return rings[-1]


def outline(z, y0, y1, w, f, b):
    """Ring of the gun house, anticlockwise: front corners in two facets, back corners in one."""
    half = [(w - f, y0), (w - f * 0.29, y0 + f * 0.42), (w, y0 + f * 1.25), (w, y1 - b), (w - b, y1)]
    return [(x, y, z) for x, y in half] + [(-x, y, z) for x, y in half[::-1]]


def fitting(p, x0, x1, y0, y1, z0, z1, side, top="steel", front=None, a=0.0):
    """Box without a floor whose front leans back by a."""
    low = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    high = [(x0, y0 + a, z1), (x1, y0 + a, z1), (x1, y1, z1), (x0, y1, z1)]
    for i in range(4):
        j = (i + 1) % 4
        p.panel([low[i], low[j], high[j], high[i]], front if front and i == 0 else side)
    p.panel(high, top)


def build(sheet, level):
    """Automatic gun in a smooth closed house, with one long barrel."""
    p = docks.Part(sheet)
    uv = sheet.uv
    # Flange on the deck with its warning edge, bolted ring
    p.cylinder(0, 0, -0.02, 0.010, 0.146, 0.142, 12, "yellow", 0.6, cap="steel")
    ring = [(0.101 * math.cos(math.pi * k / 5), 0.101 * math.sin(math.pi * k / 5)) for k in range(10)]
    loft(p, [(*q, 0.009) for q in ring], [(*q, 0.034) for q in ring], "gun", (0.35, 0.0))

    # Gun house, the plating running unbroken round it and up to the roof
    rings = [outline(*row) for row in SHELL]
    run, up = [0], [0]
    for a, b in zip(rings[1], rings[1][1:] + rings[1][:1]):
        run.append(run[-1] + math.dist(a, b) * 0.19)
    for a, b in zip(rings, rings[1:]):
        up.append(up[-1] + math.dist(a[0], b[0]))
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        t, v = 1 - up[k] / up[-1], 1 - up[k + 1] / up[-1]
        for i in range(10):
            j = (i + 1) % 10
            p.face([a[i], a[j], b[j], b[i]], [uv("house_plain", *q) for q in ((run[i], t), (run[i + 1], t), (run[i + 1], v), (run[i], v))])
    slab_top(p, [q[:2] for q in rings[-1]], SHELL[-1][0], "house_plain")

    # Barrel slot up the sloping front in its frame, canvas boot, barrel with its bore
    front = [(row[1], row[0]) for row in SHELL[1:]]
    slot = [(y - by, z + by * 0.7) for (y, z), by in zip(front, (0.001, 0.007, 0.007, -0.002))]
    for i in range(3):
        low, high = [[(-w, *front[k]), (0.009 - w, *slot[k]), (w - 0.009, *slot[k]), (w, *front[k])] for k, w in ((i, 0.036), (i + 1, (0.036, 0.036, 0.029)[i]))]
        for j, strip in enumerate(("steel", "dark" if i < 2 else "steel", "steel")):
            p.panel([low[j], low[j + 1], high[j + 1], high[j]], strip)
    tube(p, ((-0.112, 0.036), (-0.158, 0.030), (-0.180, 0.0175)), "dark")
    end = tube(p, BARREL, "steel")
    p.face(end, [uv("dark", 0.01 * i, 0.5) for i in range(6)])

    # Side door from the painted deckhouse, vent on the other side, ammunition hatch at the back, sight hood
    fitting(p, 0.098, 0.115, 0.022, 0.078, 0.042, 0.134, "steel")
    ring = [(0.1155, y, z) for y, z in ((0.026, 0.046), (0.074, 0.046), (0.074, 0.130), (0.026, 0.130))]
    p.face(ring, [uv("house", (204.8 + u) / 2048, v / 144) for u, v in ((21, 138), (66, 138), (66, 48), (21, 48))])
    fitting(p, -0.114, -0.098, 0.012, 0.086, 0.070, 0.112, "grille")
    fitting(p, -0.050, 0.050, 0.120, 0.137, 0.044, 0.112, "gun")
    fitting(p, 0.044, 0.080, -0.026, 0.022, 0.166, 0.202, "house_plain", "steel", "glass", 0.012)
    for x, y in ((-0.046, 0.004), (-0.046, 0.078), (0.046, 0.078)):  # lifting eyes
        thin(p, [(x, y - 0.007, 0.187), (x, y + 0.007, 0.187), (x, y + 0.004, 0.198), (x, y - 0.004, 0.198)], "steel")
    return p, {"gun": (0, *TIP)}
