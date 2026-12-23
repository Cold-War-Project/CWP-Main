"""The model flats_slab_02, built by tools/3d/flats.py, which also paints its texture."""
from flats import *
from models.flats_slab_01 import *

PLINTH, STOREY = 0.040, 0.060
WIDE, DEEP, OUT = 0.280, 0.185, 0.034  # a section of five bays; how far its loggias stand out
BAY = WIDE / 5
GREY, SAND, PALE, YELLOW, ROSE, LIME, BLUE, BROWN = range(8)  # cells of the strip plain
# Sections, each set back from the one before: left end, front, storeys, colours of the loggias and of the stairs.
SECTIONS = ((-0.42, -0.195, 9, BLUE, YELLOW), (-0.14, -0.100, 11, YELLOW, BLUE), (0.14, -0.005, 10, ROSE, BLUE))
# Mosaics on the ends, top row first: cells of the strip plain, a dot is bare concrete.
ENDS = {0: ("..66", ".663", "6633", "633.", "33.."), 2: ("6226", "2332", "2332", "6226", "6666")}


def tone(k, wide=0.115):
    """Front of one colour, as in balcony()."""
    return "plain", wide, k / 8 + 0.005


def mosaic(p, a, b, z0, z1, rows):
    """Wall of coloured panels, equal neighbours in one piece."""
    step = (z1 - z0) / len(rows)
    for i, row in enumerate(rows):
        z, k = z1 - (i + 1) * step, 0
        while k < len(row):
            n = k + 1
            while n < len(row) and row[n] == row[k]:
                n += 1
            u, v = along(a, b, k / len(row)), along(a, b, n / len(row))
            if row[k] == ".":
                upright(p, u, v, z, z + step, "gable", (n - k) / 6, i / 3)
            else:
                upright(p, u, v, z, z + step, *tone(int(row[k]), 0.028 * (n - k)))
            k = n


def loggias(p, lod, a, b, storeys, colour, seed, top):
    """Column of loggias between two fins on the wall line a-b, some closed with windows. 4 triangles a storey and 22."""
    c, d = beside(a, b, OUT)
    if lod == 2:
        for u, v in ((a, c), (c, d), (d, b)):
            upright(p, u, v, -0.05, top, *tone(colour, 0.05))
        return p.quad([(*c, top), (*d, top), (*b, top), (*a, top)], "roof", 0.08, 0.3)
    for i in range(storeys):
        z, shut = PLINTH + i * STOREY, (i * 7 + seed * 5) % 11 in (1, 4, 5, 9)
        front = tone(PALE if (i + seed) % 3 == 0 else colour)
        if lod:  # bands of windows before one coloured wall
            upright(p, *beside(a, b, OUT + 0.005), z + STOREY * 0.42, z + STOREY * 0.98, "balcony", 0.115, 3 / 8 * shut + 0.005, (0.08, 0.56))
            continue
        if shut:
            upright(p, c, d, z + STOREY * 0.42, z + STOREY, "balcony", 0.115, 3 / 8 + 0.005, (0.08, 0.56))
        else:
            p.quad([(*c, z + 0.010), (*d, z + 0.010), (*b, z + 0.010), (*a, z + 0.010)], "edge", 0.08, 0.02)
        upright(p, c, d, z, z + STOREY * 0.42, *front)
    if lod:
        upright(p, c, d, -0.05, top, *tone(colour))
    e, f = beside(along(a, b, 0.07), along(a, b, 0.93), OUT - 0.001)
    g, h = along(a, b, 0.07), along(a, b, 0.93)
    for u, v in ((a, c), (d, b)) + (((e, g), (h, f)) if lod == 0 else ()):
        tall(p, u, v, -0.012 if lod == 0 else -0.05, top, "edge", 0.8, 0.1)
    if lod == 0:
        upright(p, c, d, -0.012, PLINTH, "edge", 0.1, 0.5)
    c, d = beside(a, b, OUT + (0.006 if lod else 0.004))
    if lod:
        return p.quad([(*c, top), (*d, top), (*b, top), (*a, top)], "edge", 0.1, 0.3)
    upright(p, c, d, top - 0.008, top + 0.008, "edge", 0.1, 0.1)
    for u, v in ((a, c), (d, b)):
        upright(p, u, v, top, top + 0.008, "edge", 0.05, 0.2)
    p.quad([(*c, top + 0.008), (*d, top + 0.008), (*b, top + 0.008), (*a, top + 0.008)], "edge", 0.1, 0.3)


def stairs(p, lod, n, x, y, top, colour):
    """Glazed stair tower on the back wall at y, rising through the roof as the lift machine house."""
    w, out, back, head = 0.030, y + 0.034, y - 0.050, top + 0.052
    foot = -0.012 if lod == 0 else -0.05
    a, b, c, d = (x + w, out), (x - w, out), (x - w, back), (x + w, back)
    rows = (round((top - PLINTH) / STOREY), 3, 1)[lod]
    step = (top - PLINTH) / rows
    if lod < 2:
        upright(p, a, b, foot, PLINTH, "edge", 0.1, 0.3)
    for i in range(rows):
        upright(p, a, b, PLINTH + i * step if i or lod < 2 else foot, PLINTH + (i + 1) * step, "stairs", 132 / 1024, 318 / 1024)
    upright(p, a, b, top, head, *tone(colour, 0.06))
    for u, v in ((b, c), (d, a)):
        upright(p, u, v, foot, head, *tone(colour, 0.08))
    upright(p, c, d, top, head, *tone(colour, 0.06))
    if lod:
        return level(p, x - w, back, x + w, out, head, "roof", 0.1, 0.4)
    crate(p, x - w - 0.005, back - 0.005, x + w + 0.005, out + 0.005, head, head + 0.008, ("edge", 0.12, 0.5, (0, 0.3)), ("roof", 0.10, 0.4))
    upright(p, (x - 0.014, back - 0.003), (x + 0.014, back - 0.003), top, top + 0.044, "machines", 1 / 16, (12 + n) / 16)
    entrance(p, along(a, b, 0.05), along(a, b, 0.95), (1, 4, 0)[n], 0.052, 0.036)


def section(p, lod, n):
    x0, y0, storeys, colour, second = SECTIONS[n]
    x1, y1, top = x0 + WIDE, y0 + DEEP, PLINTH + storeys * STOREY + (0.018 if lod == 2 else 0)
    a, b, c, d = (x0, y0), (x1, y0), (x1, y1), (x0, y1)
    foot = -0.012 if lod == 0 else -0.05
    for u, v, strip in ((a, b, "panel"), (c, d, "stairs")):
        rows = (storeys, storeys, 2)[lod]
        step = (top - PLINTH) / rows
        if lod < 2:
            upright(p, u, v, foot, PLINTH, "edge", 0.3, 0.1)
        for i in range(rows):
            # Windows in bays 1, 3 and 5; on the back the stairs hide the middle bay.
            upright(p, u, v, PLINTH + i * step if i or lod < 2 else foot, PLINTH + (i + 1) * step, strip, 1.25, i % 2 / 2 if strip == "panel" else 0.75)
    # The ends: whole on the outside, elsewhere what stands out from the neighbour in front, behind and above.
    for u, v, m in ((d, a, n - 1), (b, c, n + 1)):
        if not 0 <= m <= 2:
            if lod < 2:
                upright(p, u, v, foot, PLINTH, "edge", 0.26)
            mosaic(p, u, v, PLINTH if lod < 2 else foot, top, ENDS[n] if lod < 2 else ("6", "3"))
            continue
        near, far, high = SECTIONS[m][1], SECTIONS[m][1] + DEEP, PLINTH + SECTIONS[m][2] * STOREY
        if m < n:  # the part behind the neighbour
            parts = [((x0, y1), (x0, far), foot, top)] + ([((x0, far), (x0, y0), high, top)] if high < top else [])
        else:
            parts = [((x1, y0), (x1, near), foot, top)] + ([((x1, near), (x1, y1), high, top)] if high < top else [])
        for e, f, z0, z1 in parts:
            upright(p, e, f, z0, z1, *tone(GREY if z0 > 0 else second, 0.1))
    if lod < 2:
        parapet(p, x0, y0 - 0.004, x1, y1 + 0.004, top, 0.018, 0.010, lod)
    else:
        level(p, x0, y0, x1, y1, top, "roof", 0.36, x0)
    for k in (1, 3):
        loggias(p, lod, (x0 + (k + 0.03) * BAY, y0), (x0 + (k + 0.97) * BAY, y0), storeys, colour, n * 3 + k, top)
    stairs(p, lod, n, (x0 + x1) / 2, y1, top, second)


def shelter(p, x, y):
    """Bus shelter, open to the front: glass at the back and on the left, a post, a roof, a bench. 28 triangles."""
    w, d, z, high = 0.050, 0.030, 0.004, 0.052
    for u, v, wide, k in (((x - w, y + d), (x + w, y + d), 0.10, 0), ((x - w, y), (x - w, y + d), 0.04, 1)):
        upright(p, u, v, z, high, "entrance", wide, 1 / 8 + 0.014)
        s, t = beside(u, v, -0.003)
        upright(p, t, s, z, high, "entrance", wide, 1 / 8 + 0.014)
    crate(p, x - w - 0.006, y - 0.010, x + w + 0.006, y + d + 0.006, high, high + 0.008, tone(ROSE), tone(ROSE))
    rod(p, (x + w, y, z), (x + w, y, high), 0.006)
    crate(p, x - 0.030, y + 0.012, x + 0.030, y + 0.022, z, 0.018, tone(BROWN), tone(BROWN), "rbl")


def kiosk(p, x, y, lod):
    """Newspaper stand with a wide lid. 22 triangles."""
    w, d, high = 0.034, 0.026, 0.050
    crate(p, x - w, y - d, x + w, y + d, 0.002, high, tone(YELLOW, 0.06), ("roof", 0.1, 0.2) if lod else None)
    if lod == 0:
        crate(p, x - w - 0.010, y - d - 0.016, x + w + 0.010, y + d + 0.006, high, high + 0.010, tone(BLUE), ("roof", 0.1, 0.2))
        upright(p, (x - w * 0.85, y - d - 0.003), (x + w * 0.85, y - d - 0.003), 0.020, high, "balcony", 0.115, 3 / 8 + 0.005, (0.08, 0.56))


def lamp(p, x, y, dx, high=0.115):
    """Street lamp with an arm towards dx. 13 triangles."""
    lathe(p, x, y, [(0.0045, 0.002), (0.0035, high)], 3, "metal", 0.03, 0.1)
    rod(p, (x, y, high - 0.003), (x + dx, y, high + 0.004), 0.009, "plain", 2 / 8 + 0.04)


def grounds(p, lod):
    """Street with bus shelter and kiosk in front, playground on the right, parking and garages at the back."""
    E = EDGE
    crate(p, -E, -E, E, E, -0.12, 0.0, ("edge", 1, 0))
    if lod == 2:
        level(p, -E, -E, E, 0.250, 0.0, "lawn", 0.3)
        level(p, -E, 0.250, E, E, 0.0, "roof", 0.8, 0.1)
        return garages(p, -0.300, 0.395, 0.300, 0.460, 0.064, 8)  # so high that the roof is not cut
    for y0, y1, strip in ((-E, -0.385, "roof"), (-0.385, -0.250, "lawn"), (-0.250, 0, "lawn"), (0, 0.250, "lawn"), (0.250, E, "roof")):
        level(p, -E, y0, E, y1, 0.0, strip, 0.8 if strip == "roof" else 0.2, y0)
    garages(p, -0.300, 0.395, 0.300, 0.460, 0.052, 8)
    if lod == 0:
        level(p, -E + 0.004, 0.040, -0.250, 0.250, 0.003, "roof", 0.2, 0.5)  # parking behind the low section
    level(p, -E + 0.004, -0.385, E - 0.004, -0.352, 0.003, "paving", 0.8)
    playground(p, 0.175, -0.300, 0.440, -0.135, 0.004, lod)
    kiosk(p, -0.400, -0.318, lod)
    cars = ((-0.300, -0.430, 1, 90), (0.330, -0.430, 7, -90), (-0.425, 0.120, 11, 90), (-0.425, 0.185, 29, 90), (-0.330, 0.150, 24, -90), (0.130, 0.330, 25, 90), (-0.180, 0.320, 20, -90))
    for x, y, k, turn in cars[:7 if lod == 0 else 2]:
        car(p, x, y, k, turn, 0.003, lod)
    trees = ((-0.060, -0.255, 0.052, 2), (0.435, -0.070, 0.050, 2), (0.120, -0.180, 0.036, 1), (-0.440, -0.180, 0.040, 1), (0.420, 0.225, 0.036, 1))
    for x, y, size, crowns in trees[:5 if lod == 0 else 2]:
        tree(p, x, y, size, 0.0, lod, crowns)
    if lod:
        return
    shelter(p, 0.040, -0.372)
    for x, y, dx in ((-0.180, -0.378, -0.03), (0.200, -0.378, 0.03), (-0.120, 0.250, 0.03), (0.400, 0.300, -0.03)):
        lamp(p, x, y, dx)
    for x in (-0.300, -0.210):  # washing lines
        lathe(p, x, -0.285, [(0.004, 0.0), (0.0035, 0.046)], 3, "metal", 0.03, 0.1)
    cloth(p, (-0.296, -0.285), (-0.214, -0.285), 0.014, 0.044, 9, 7)
    level(p, -0.022, 0.085, 0.022, 0.250, 0.004, "paving", 0.08)  # path to the middle door
    hedge(p, 0.180, -0.345, 0.440, -0.328, 0.022)
    hedge(p, -0.246, 0.226, -0.030, 0.242, 0.022)


def build(sheet, lod):
    """Estate of about 1975: three panel blocks of nine to eleven storeys, each set back from the one before."""
    p = kit.Part(sheet)
    for n in range(3):
        section(p, lod, n)
    grounds(p, lod)
    if lod == 0:
        roofs = [PLINTH + s[2] * STOREY + 0.002 for s in SECTIONS]
        for x, y, n, k in ((-0.375, -0.150, 0, 0), (-0.190, -0.060, 0, 5), (-0.095, -0.055, 1, 1), (0.090, 0.040, 1, 6), (0.185, 0.130, 2, 2), (0.375, 0.050, 2, 4)):
            vent(p, x, y, roofs[n], k, 0.013, 0.022)
        for x, y, n, top, turn, kind in ((-0.350, -0.060, 0, 0.690, 0.4, 0), (-0.215, -0.150, 0, 0.675, 1.2, 1), (0.055, -0.050, 1, 0.770, 2.2, 1), (0.240, 0.040, 2, 0.745, 0.2, 0), (0.380, 0.140, 2, 0.735, 1.0, 1)):
            aerial(p, x, y, roofs[n], top, turn, kind)
        dish(p, -0.045, 0.035, roofs[1], 0.018, -0.9)
        dish(p, 0.330, 0.030, roofs[2], 0.018, -1.3)
    return [finish(p, "slab%d" % lod)]
