"""The model mount_cell, built by tools/3d/warships.py, which also paints its texture."""
from fittings import *

HINGE = (-0.031, 0.0195)  # x and z of the axis on which both lids turn
LONG, TOP = 0.0505, 0.017  # length of a lid from its hinge, top of the coaming
WELL = (-0.023, -0.027, 0.018, 0.008)  # open cell: x0, y0, x1, y1
LIDS = ((-0.031, 0.012, 90), (0.026, 0.069, 0))  # y0, y1 and opening angle
# Missile in its canister, from the shoulder to the tip: radius, height, strip of the ring above
NOSE = ((0.0118, 0.004, "white"), (0.0118, 0.012, "yellow"), (0.0112, 0.0145, "white"), (0.0070, 0.0235, "white"), (0.0, 0.0310, None))
SCALE = 1.4


def turned(angle):
    """Places points of a lid: along it from the hinge, across, and up from its lower face when shut."""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return lambda q: (HINGE[0] + q[0] * c - q[2] * s, q[1], HINGE[1] + q[0] * s + q[2] * c)


def solid(p, x0, y0, x1, y1, z0, z1, side, top=None, slope=0.0, place=tuple):
    """Box without a floor, its head smaller by slope; it hangs down if z1 lies below z0."""
    rings = [[(x0 + d, y0 + d, z), (x1 - d, y0 + d, z), (x1 - d, y1 - d, z), (x0 + d, y1 - d, z)] for d, z in ((0, z0), (slope, z1))]
    low, high = [[place(q) for q in (ring if z1 > z0 else ring[::-1])] for ring in rings]
    loft(p, low, high, side)
    p.panel(high, top or side)


def lid(p, y0, y1, angle):
    """Thick armoured lid with ribs outside, seal and scorched lining inside, and two hinge blocks."""
    on, m = turned(angle), (y0 + y1) / 2
    solid(p, 0.002, y0, LONG, y1, 0, 0.005, "steel", "house_plain", place=on)
    solid(p, 0.004, y0 + 0.002, LONG - 0.002, y1 - 0.002, 0.0049, 0.0068, "house_plain", slope=0.0016, place=on)
    for y in (y0 + 0.009, m, y1 - 0.009):
        solid(p, 0.006, y - 0.0016, LONG - 0.005, y + 0.0016, 0.0066, 0.0098, "steel", slope=0.0004, place=on)
    if angle:
        p.panel([on(q) for q in ((0.002, y1, 0), (LONG, y1, 0), (LONG, y0, 0), (0.002, y0, 0))], "house_plain")
        solid(p, 0.006, y0 + 0.004, LONG - 0.004, y1 - 0.004, 0, -0.0022, "yellow", "dark", 0.001, on)
    else:
        solid(p, 0.004, y0 + 0.002, LONG - 0.002, y1 - 0.002, TOP - HINGE[1] - 0.001, 0.0005, "dark", place=on)
    for y in (y0 + 0.007, y1 - 0.007):
        solid(p, -0.0365, y - 0.004, -0.0265, y + 0.004, TOP - 0.001, 0.0235, "gun", "steel", 0.0008)


def build(sheet, level):
    """Two hatches of a vertical launcher with the uptake between them, the front one open; the shot goes straight up."""
    p = docks.Part(sheet)
    uv = sheet.uv
    solid(p, -0.041, -0.035, 0.035, 0.073, -0.004, 0.005, "steel", "deck", 0.001)
    x0, y0, x1, y1 = WELL
    a, b, c, d = -0.0385, -0.033, 0.0325, 0.071
    foot = [(a, b), (c, b), (c, d), (a, d)]
    loft(p, [(*q, 0.004) for q in foot], [(*q, TOP) for q in foot], "house_plain")
    for box in ((a, b, c, y0), (a, y0, x0, y1), (x1, y0, c, y1), (a, y1, c, d)):
        p.flat(*box, TOP, "steel")

    # Open cell: seal round the edge, dark shaft, canister and the nose of the missile
    well = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    rim = grow(well, 0.0022)
    loft(p, [(*q, TOP) for q in rim], [(*q, TOP + 0.002) for q in rim], "dark")
    loft(p, [(*q, TOP + 0.002) for q in rim], [(*q, TOP + 0.002) for q in well], "yellow")
    loft(p, [(*q, TOP + 0.002) for q in well], [(*q, 0.0055) for q in well], "dark")
    p.flat(*WELL, 0.0055, "dark")
    x, y = (x0 + x1) / 2, (y0 + y1) / 2

    def ring(r, z, n=8):
        return [(x + r * math.cos(math.pi * (2 * k + 1) / n), y + r * math.sin(math.pi * (2 * k + 1) / n), z) for k in range(n)]
    for (r, z), (s, t), strip in (((0.0168, 0.0145), (0.0140, 0.0145), "white"), ((0.0140, 0.0145), (0.0140, 0.005), "dark")):
        loft(p, ring(r, z), ring(s, t), strip)
    for (r, z, strip), (s, t, _) in zip(NOSE, NOSE[1:]):
        if s:
            loft(p, ring(r, z), ring(s, t), strip)
        else:
            low = ring(r, z)
            for q, w in zip(low, low[1:] + low[:1]):
                p.face([q, w, (x, y, t)], [uv(strip, 0, 1), uv(strip, 0.004, 1), uv(strip, 0.002, 0)])

    # Uptake grille between the cells, warning stripes on its frame
    solid(p, -0.024, 0.0135, 0.021, 0.0245, TOP - 0.001, TOP + 0.003, "hazard", "grille", 0.0008)

    for row in LIDS:
        lid(p, *row)
        y = (row[0] + row[1]) / 2  # clamp that holds the lid down
        solid(p, 0.0225, y - 0.004, 0.0305, y + 0.004, TOP - 0.001, TOP + 0.005, "gun", "steel", 0.0008)
    # Actuator arms beside the open lid
    for y in (LIDS[0][0] + 0.0004, LIDS[0][1] - 0.0004):
        p.bar((-0.008, y, TOP - 0.001), (-0.030, y, 0.050), 0.0034, "steel", 0.006)
    # Drawn at half the size of the hatches on the ships' decks, shown closer to it
    p.verts = [(x * SCALE, y * SCALE, max(z, 0) * SCALE + min(z, 0)) for x, y, z in p.verts]
    return p, {"gun": (0, 0, 0.03 * SCALE, "up")}
