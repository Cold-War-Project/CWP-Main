"""The model mount_gun_twin, built by tools/3d/warships.py, which also paints its texture."""
from fittings import *

# Side view of the gun house as (y, z), from the foot of the front round the back and over the roof
SHELL = [(-0.140, 0.022), (0.170, 0.022), (0.170, 0.203), (0.140, 0.232), (-0.012, 0.232), (-0.080, 0.206), (-0.121, 0.150), (-0.140, 0.080)]
WIDE, CROWN = 0.125, 0.107  # half breadth at the flanks and between the bevels
FOOT, TIP = (-0.10, 0.115), (-0.42, 0.135)  # axis of the barrels


def tube(p, x, stations, strip, n=6):
    """Round body on the axis of a barrel; stations are (y, radius). Returns the last ring."""
    slope = (TIP[1] - FOOT[1]) / (TIP[0] - FOOT[0])
    turns = [2 * math.pi * (i + 0.5) / n for i in range(n)]
    rings = [[(x + r * math.cos(a), y, FOOT[1] + (y - FOOT[0]) * slope + r * math.sin(a)) for a in turns] for y, r in stations]
    for a, b in zip(rings, rings[1:]):
        loft(p, a, b, strip)
    return rings[-1]


def lump(p, s, x0, x1, y0, y1, z0, z1, side, front=None, top=None, a=0.0, skip=""):
    """Box on side s whose front leans back by a. skip leaves out faces: f, b, i(nner), o(uter), t(op)."""
    low, high = sorted((s * x0, s * x1))
    q = [(low, y0, z0), (high, y0, z0), (high, y1, z0), (low, y1, z0), (low, y0 + a, z1), (high, y0 + a, z1), (high, y1, z1), (low, y1, z1)]
    for key, ring, strip in (("f", (0, 1, 5, 4), front), ("o" if s > 0 else "i", (1, 2, 6, 5), side), ("b", (2, 3, 7, 6), side),
                             ("i" if s > 0 else "o", (3, 0, 4, 7), side), ("t", (4, 5, 6, 7), top)):
        if key not in skip:
            p.panel([q[i] for i in ring], strip or side)


def build(sheet, level):
    """Gun house of the 1940s with two barrels."""
    p = docks.Part(sheet)
    uv = sheet.uv
    p.cylinder(0, 0, -0.02, 0.036, 0.122, 0.122, 10, "steel", 0.4)

    # Gun house: curved front, bevelled along both flanks, open below
    flank = [(y, max(z, 0.022) if i > 1 else 0.022) for i, (y, z) in enumerate(grow(SHELL, -0.015))]
    for i in range(1, 8):
        (a, b), (c, d), (e, f), (g, h) = SHELL[i], SHELL[(i + 1) % 8], flank[i], flank[(i + 1) % 8]
        p.panel([(CROWN, a, b), (-CROWN, a, b), (-CROWN, c, d), (CROWN, c, d)], "house_plain" if i in (1, 3) else "gun", 0.045)
        for s in (1, -1):
            edge = [(s * CROWN, a, b), (s * CROWN, c, d), (s * WIDE, g, h), (s * WIDE, e, f)]
            p.panel(edge[::s], "house_plain", rows=(0.1, 0.3))
    for s in (1, -1):
        p.face([(s * WIDE, y, z) for y, z in flank[::s]], [uv("house_plain", 0.095 + y * 0.18, 1 - (z - 0.022) / 0.2) for y, z in flank[::s]])

    # Gun ports with their frames, blast bags, barrels with sleeve and bore
    for x in (-0.055, 0.055):
        slot = [grow(SHELL, by)[i] for i, by in ((7, 0.003), (6, 0.008), (5, 0.003))]
        for i in (0, 1):
            low, high = [[(x - 0.038, *SHELL[7 - k]), (x - 0.028, *slot[k]), (x + 0.028, *slot[k]), (x + 0.038, *SHELL[7 - k])] for k in (i, i + 1)]
            for j, strip in enumerate(("steel", "dark", "steel")):
                p.panel([low[j], low[j + 1], high[j + 1], high[j]], strip)
        tube(p, x, ((-0.115, 0.031), (-0.165, 0.027), (-0.185, 0.016)), "dark")
        tube(p, x, ((-0.170, 0.0175), (-0.262, 0.0165), (-0.270, 0.0135), (-0.420, 0.0115)), "steel")
        end = tube(p, x, ((-0.420, 0.0115), (-0.412, 0.0065)), "dark")
        p.face(end, [uv("dark", 0.01 * i, 0.5) for i in range(6)])

    for s in (1, -1):
        # Side door from the painted deckhouse, standing proud of the flank
        y0, y1, z0, z1, x = 0.062, 0.116, 0.040, 0.150, WIDE + 0.006
        lump(p, s, WIDE - 0.001, x, y0, y1, z0, z1, "steel", skip="o")
        ring = [(s * x, y, z) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))]
        marks = [uv("house", (204.8 + u) / 2048, v / 144) for u, v in ((21, 138), (66, 138), (66, 48), (21, 48))]
        p.face(ring[::s], marks[::s])
        # Sight hoods of layer and trainer, vents on the roof
        lump(p, s, WIDE - 0.001, 0.139, -0.072, -0.020, 0.128, 0.176, "house_plain", "glass", "steel", 0.008, "i")
        lump(p, s, 0.030, 0.072, 0.088, 0.122, 0.230, 0.246, "grille", top="steel")
        lump(p, s, WIDE - 0.001, WIDE + 0.008, 0.010, 0.148, 0.172, 0.180, "steel", skip="i")  # rain gutter over the door
    # Hood of the mount captain, hatch, ladder up the back
    lump(p, 1, 0.034, 0.086, 0.006, 0.062, 0.230, 0.257, "house_plain", "glass", "steel", 0.012)
    lump(p, -1, 0.030, 0.086, 0.004, 0.064, 0.230, 0.239, "steel", top="house_plain")
    p.bar((0, 0.176, 0.035), (0, 0.176, 0.205), 0.034, "mast", 0.014)
    return p, {"gun": (0, *TIP)}
