"""The model submarine_diesel, built by tools/3d/warships.py, which also paints its texture."""
from warships import *


def build(sheet, level):
    """War-built hull with a streamlined tower, like the rebuilt boats of about 1950."""
    p = docks.Part(sheet)
    p.sheet = sheet
    stations = ((0, 0.10, 0.05), (0.10, 0.45, 0.50), (0.30, 0.86, 1), (0.70, 0.86, 1), (0.88, 0.52, 0.55), (0.96, 0.26, 0.20), (1, 0.04, 0.02))
    keep = stations if level < 2 else stations[::2]
    rows = []
    for t, deck, water in keep:
        y = 3.05 - 6.1 * t
        rows.append(((0.24 * water, y, -0.30), (0.31 * water, y, 0.02), (0.20 * deck, y - 0.10 * max(0, t - 0.9) * 10, 0.16 + 0.08 * max(0, t - 0.7) / 0.3)))
    uv = p.sheet.uv
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        ta, tb = keep[i][0] * 2, keep[i + 1][0] * 2
        for j, (va, vb) in ((0, (1, 0.55)), (1, (0.55, 0.12))):
            p.face([b[j], a[j], a[j + 1], b[j + 1]], [uv("sub", tb, va), uv("sub", ta, va), uv("sub", ta, vb), uv("sub", tb, vb)])
            q = [(-x, y, z) for x, y, z in (b[j], b[j + 1], a[j + 1], a[j])]
            p.face(q, [uv("sub", tb, va), uv("sub", tb, vb), uv("sub", ta, vb), uv("sub", ta, va)])
        p.panel([b[2], a[2], (-a[2][0], *a[2][1:]), (-b[2][0], *b[2][1:])], "dark")
    for row, order in ((rows[0], 1), (rows[-1], -1)):
        for j in (0, 1):
            q = [row[j], (-row[j][0], *row[j][1:]), (-row[j + 1][0], *row[j + 1][1:]), row[j + 1]]
            p.panel(q[::order], "sub")
    sail(p, level, -0.75, 0.55, 0.24, 0.15, 0.62, 0.10, 0.14, False)
    if level == 0:
        p.bar((0, -0.05, 0.62), (0, -0.05, 1.02), 0.022, "steel")
        for s in (-1, 1):  # folded bow planes
            blade(p, [(s * 0.12, -2.55, 0.14), (s * 0.34, -2.45, 0.16), (s * 0.34, -2.25, 0.16), (s * 0.15, -2.15, 0.14)], "sub")
        dome(p, 0, 0, -2.45, 0.18, 0.07, "dark")
    return p, {}
