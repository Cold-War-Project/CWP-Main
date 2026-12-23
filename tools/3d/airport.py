"""City airport: runway, apron, terminal, control tower, hangar and parked airliners.

    blender --background --factory-startup --python tools/3d/airport.py -- [OUT_DIR]

Original model and textures, on a 2 x 2 plot of the city grid.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import kit

TEXTURE = "cwp_airport_01"


def paint():
    sheet = kit.Sheet(512, seed=21)
    s = sheet.strip("runway", 72, (70, 70, 72), rough=205, grain=0.06)
    for k in range(8):  # centre line and edges run along the strip
        s.rect(k / 8 + 0.02, 0.48, k / 8 + 0.085, 0.53, (170, 168, 160))
    s.rect(0, 0.05, 1, 0.075, (156, 154, 146))
    s.rect(0, 0.925, 1, 0.95, (156, 154, 146))
    for t in (0.0, 0.985):
        for k in range(32):
            s.rect(k / 32, t, k / 32 + 0.004, t + 0.015, (200, 190, 150), light=220)
    s = sheet.strip("threshold", 72, (70, 70, 72), rough=205, grain=0.06)
    for i in range(8):
        s.rect(0.15, 0.09 + i * 0.105, 0.85, 0.14 + i * 0.105, (172, 170, 162))
    s = sheet.strip("apron", 48, (122, 120, 114), rough=210, grain=0.04)
    for k in range(8):
        s.shade(k / 8, 0, k / 8 + 0.004, 1, 0.8)
    s.shade(0, 0, 1, 0.03, 0.8)
    s.rect(0, 0.5, 1, 0.53, (168, 140, 60))
    s = sheet.strip("terminal", 64, (150, 146, 136))
    for k in range(4):
        s.window(k / 4 + 0.02, 0.18, k / 4 + 0.23, 0.86, frame=(150, 150, 146), panes=3, lit=1.0 if k != 2 else 0.0, glass=(44, 60, 66))
    s = sheet.strip("cab", 32, (112, 116, 116))
    for k in range(8):
        s.window(k / 8 + 0.005, 0.12, k / 8 + 0.12, 0.88, panes=1, lit=1.0, glass=(40, 62, 66), edge=0.006)
    sheet.strip("concrete", 32, (142, 138, 128))
    sheet.strip("roof", 32, (96, 94, 92), rough=215, grain=0.05)
    s = sheet.strip("hangar", 48, (108, 120, 118), rough=150, metal=30)
    for k in range(32):
        s.shade(k / 32, 0, k / 32 + 0.008, 1, 0.82)
    s = sheet.strip("doors", 32, (84, 96, 104), rough=150)
    for k in range(8):
        s.shade(k / 8, 0, k / 8 + 0.012, 1, 0.6)
        s.window(k / 8 + 0.03, 0.08, k / 8 + 0.10, 0.28, panes=2, lit=0.4, edge=0.004)
    s = sheet.strip("aircraft", 24, (182, 184, 184), rough=110, metal=40)
    s.rect(0, 0.42, 1, 0.58, (44, 70, 122))
    s = sheet.strip("red", 12, (150, 52, 40), rough=140)
    return sheet


def plane(p, x, y, turn, level):
    """Small parked airliner; turn is 1 or -1 along x."""
    long, z = 0.155, 0.040
    r = 0.0135
    if level == 2:
        p.block(x - long, y - r, x + long, y + r, 0.02, 0.05, "aircraft", top="aircraft")
    else:
        sides = 8 if level == 0 else 5
        import math
        rings = [(-1.0, 0.25, 0.008), (-0.8, 0.8, 0.002), (-0.6, 1.0, 0), (0.45, 1.0, 0), (0.8, 0.6, 0.004), (1.0, 0.15, 0.010)]
        for (a, ra, la), (b, rb, lb) in zip(rings, rings[1:]):
            for k in range(sides):
                t0, t1 = 2 * math.pi * k / sides - math.pi / 2, 2 * math.pi * (k + 1) / sides - math.pi / 2

                def at(share, radius, lift, t):
                    return (x + turn * share * long, y + r * radius * math.cos(t) * turn, z + lift + r * radius * math.sin(t))
                rows = (abs(k / sides - 0.5) * 2, abs((k + 1) / sides - 0.5) * 2)
                p.quad([at(a, ra, la, t1), at(a, ra, la, t0), at(b, rb, lb, t0), at(b, rb, lb, t1)], "aircraft", 0.2, rows=(0.15, 0.85) if rows[0] < 0.6 else (0.0, 0.3))

    def slab(points, low, high):
        top = [(x + turn * px, y + py, high) for px, py in points]
        under = [(px, py, low) for px, py, _ in top]
        ring = top if _ccw(top) else top[::-1]
        p.quad(ring, "aircraft", 0.2, rows=(0.0, 0.3))
        p.quad([(px, py, low) for px, py, _ in ring[::-1]], "aircraft", 0.2, rows=(0.0, 0.3))
        for i in range(4):
            c, d = ring[i], ring[(i + 1) % 4]
            p.quad([(*c[:2], low), (*d[:2], low), d, c], "aircraft", 0.1, rows=(0.0, 0.3))
        return under
    for side in (-1, 1):
        slab([(-0.045, side * 0.008), (0.030, side * 0.008), (0.075, side * 0.145), (0.050, side * 0.145)], 0.034, 0.039)
        slab([(0.115, side * 0.004), (0.150, side * 0.004), (0.160, side * 0.052), (0.143, side * 0.052)], 0.046, 0.049)
        if level == 0:
            for out in (0.055, 0.098):
                ex = x + turn * (-0.02 + out * 0.35)
                p.block(ex - 0.016, y + side * out - 0.005, ex + 0.016, y + side * out + 0.005, 0.021, 0.032, "roof", top="aircraft")
    fin = [(0.110, 0.05), (0.150, 0.05), (0.166, 0.10), (0.148, 0.10)]
    for off in (0.002, -0.002):
        pts = [(x + turn * fx, y + off, fz) for fx, fz in fin]
        if (off > 0) == (turn > 0):
            pts = pts[::-1]
        p.quad(pts, "aircraft", 0.05, rows=(0.45, 0.55))


def _ccw(ring):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1])) > 0


def airport(sheet, level):
    p = kit.Part(sheet)
    # Runway along the front, with a parallel taxiway.
    p.block(-0.93, -0.86, 0.93, -0.60, -0.12, 0.012, "roof")
    p.quad([(-0.83, -0.86, 0.012), (0.83, -0.86, 0.012), (0.83, -0.60, 0.012), (-0.83, -0.60, 0.012)], "runway", 1.75)
    p.quad([(-0.93, -0.86, 0.012), (-0.83, -0.86, 0.012), (-0.83, -0.60, 0.012), (-0.93, -0.60, 0.012)], "threshold")
    p.quad([(0.83, -0.86, 0.012), (0.93, -0.86, 0.012), (0.93, -0.60, 0.012), (0.83, -0.60, 0.012)], "threshold")
    p.block(-0.93, -0.44, 0.93, -0.34, -0.12, 0.012, "roof", top="apron", top_repeat=3)
    for x in (-0.86, 0.79):
        p.block(x, -0.60, x + 0.08, -0.44, -0.12, 0.012, "roof", top="apron", top_repeat=0.2)
    p.block(-0.85, -0.34, 0.85, 0.20, -0.12, 0.012, "roof", top="apron", top_repeat=2)

    # Terminal: long glazed hall with a raised centre, and a pier.
    p.block(-0.50, 0.28, 0.42, 0.50, -0.12, 0.13, "terminal", "concrete", top="roof", front_repeat=3, side_repeat=0.5)
    p.block(-0.52, 0.22, 0.44, 0.52, 0.13, 0.145, "concrete", top="roof", front_repeat=2)
    p.quad([(-0.52, 0.52, 0.13), (0.44, 0.52, 0.13), (0.44, 0.22, 0.13), (-0.52, 0.22, 0.13)], "concrete")
    p.block(-0.20, 0.30, 0.12, 0.48, 0.145, 0.23, "terminal", "concrete", top="roof", front_repeat=1, side_repeat=0.5)
    p.block(-0.07, 0.02, -0.01, 0.28, 0.0, 0.075, "cab", "terminal", top="roof", front_repeat=0.25, side_repeat=1)

    # Control tower.
    sides = (8, 6, 4)[level]
    p.cylinder(0.56, 0.36, -0.12, 0.40, 0.045, 0.036, sides, "concrete", 0.5)
    p.cylinder(0.56, 0.36, 0.40, 0.43, 0.036, 0.075, sides, "concrete", 0.5)
    p.cylinder(0.56, 0.36, 0.43, 0.49, 0.070, 0.082, sides, "cab", 1)
    p.cylinder(0.56, 0.36, 0.49, 0.505, 0.088, 0.088, sides, "red", 1, cap="roof")
    p.beam((0.56, 0.36, 0.50), (0.56, 0.36, 0.62), 0.008, "red")

    # Hangars with shallow gabled roofs, doors to the apron.
    for x in ((-0.72,) if level == 2 else (-0.80, -0.62)):
        w = 0.17 if level == 2 else 0.082
        y0, y1, eaves, ridge = 0.30, 0.66, 0.12, 0.17
        p.wall((x - w, y0), (x + w, y0), -0.12, eaves, "doors")
        p.wall((x + w, y0), (x + w, y1), -0.12, eaves, "hangar")
        p.wall((x + w, y1), (x - w, y1), -0.12, eaves, "hangar")
        p.wall((x - w, y1), (x - w, y0), -0.12, eaves, "hangar")
        p.face([(x - w, y0, eaves), (x + w, y0, eaves), (x, y0, ridge)], [sheet.uv("hangar", a, b) for a, b in ((0, 1), (0.5, 1), (0.25, 0))])
        p.face([(x + w, y1, eaves), (x - w, y1, eaves), (x, y1, ridge)], [sheet.uv("hangar", a, b) for a, b in ((0, 1), (0.5, 1), (0.25, 0))])
        p.quad([(x - w, y1, eaves), (x - w, y0, eaves), (x, y0, ridge), (x, y1, ridge)], "hangar")
        p.quad([(x + w, y0, eaves), (x + w, y1, eaves), (x, y1, ridge), (x, y0, ridge)], "hangar")

    p.block(-0.55, 0.60, 0.80, 0.86, -0.12, 0.010, "roof", top="roof", top_repeat=2)  # car park and access road
    if level == 0:
        for i in range(18):
            x, y = -0.49 + (i % 9) * 0.14, 0.66 + (i // 9) * 0.12
            p.block(x, y, x + 0.022, y + 0.045, 0.010, 0.025, "red" if i % 5 == 0 else ("hangar" if i % 2 else "concrete"), top="aircraft" if i % 3 else "cab", front_repeat=0.05, side_repeat=0.05, top_repeat=0.05)
        for x in (0.62, 0.70, 0.78):  # fuel tanks
            p.cylinder(x, 0.10, 0.0, 0.05, 0.030, 0.030, 10, "concrete", 0.5, cap="roof")
        for x in (-0.6, 0.0, 0.6):
            p.beam((x, 0.21, 0.0), (x, 0.21, 0.16), 0.006, "roof")
    plane(p, -0.33, -0.02, -1, level)
    plane(p, 0.28, 0.08, 1, level)
    plane(p, 0.30, -0.73, 1, level)
    if level < 2:
        plane(p, -0.36, -0.22, 1, level)
    return [p.finish("airport%d" % level)]


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/cwp_airport"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    kit.publish(out, "cwp_airport_01", TEXTURE, [airport(sheet, i) for i in range(3)], yard=None, world_half=1.4, source="airport.py")


if __name__ == "__main__":
    main()
