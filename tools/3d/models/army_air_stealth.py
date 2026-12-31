"""The model army_air_stealth, a stealth strike aircraft of 1985 to 2046, built by tools/3d/army.py.

All flat facets: an arrowhead hull with a chine all round, a cranked wing, two tails canted outwards, slot exhausts on
the back. Every trailing edge and every door is saw-toothed. The right half is modelled, facet() mirrors it.
Seams and tapes are thin polygons cut to the facets below them (tape()), so they lie on the skin across every bend."""
from army import *

NIGHT, TAPE, DEEP = "night", "steel", "dark"
UP, DOWN = (0, 0, 1), (0, 0, -1)

# Hull from nose to exhaust: y, height of the spine, shoulder x z, chine x, edge of the flat belly x z.
HULL = [(-1.85, 0.000, 0.000, 0.000, 0.000, 0.000, 0.000),
        (-1.22, 0.150, 0.100, 0.125, 0.235, 0.115, -0.090),
        (-0.55, 0.270, 0.210, 0.210, 0.465, 0.290, -0.145),
        (0.20, 0.360, 0.270, 0.270, 0.620, 0.420, -0.155),
        (0.98, 0.195, 0.340, 0.135, 0.610, 0.420, -0.080)]
TEETH = [(0.590, 1.26, 0.0), (0.330, 1.74, 0.0), (0.0, 1.36, 0.0)]  # saw-toothed tail deck, from the outside in
# Wing: leading edge, thickest line, trailing edge; each from root to tip.
LEAD = [(0.400, -0.60, 0.0), (0.850, 0.12, 0.0), (1.680, 0.80, 0.0)]
RIDGE = [(0.480, 0.22, 0.120), (0.900, 0.50, 0.066), (1.655, 0.91, 0.010)]
TRAIL = [(0.560, 0.98, 0.0), (0.900, 1.20, 0.0), (1.250, 0.90, 0.0), (1.630, 1.05, 0.0)]


def unit(v):
    return v / max(np.linalg.norm(v), 1e-9)


class Skin:
    """Draws facets on both halves and remembers them, so that tape can be laid on them."""

    def __init__(self, p):
        self.p, self.laid = p, {UP: [], DOWN: []}

    def facet(self, points, out, strip=NIGHT, keep=False, mirror=True, length=5.0):
        """A flat or slightly bent convex face, turned to look towards out. The strip runs along its longest edge."""
        points = [np.array(q, float) for q in points]
        normal = sum(np.cross(b - points[0], c - points[0]) for b, c in zip(points[1:], points[2:]))
        if normal @ np.array(out, float) < 0:
            points, normal = points[::-1], -normal
        edges = [b - a for a, b in zip(points, points[1:] + points[:1])]
        along = unit(max(edges, key=np.linalg.norm))
        across = np.cross(unit(normal), along)
        t = [q @ across for q in points]
        low, wide = min(t), max(max(t) - min(t), 0.16)
        uvs = [self.p.sheet.uv(strip, q @ along / length, 0.03 + 0.94 * (v - low) / wide) for q, v in zip(points, t)]
        for k in range(1, len(points) - 1):  # triangles, so that a bent face bends where tape() expects it
            three = [points[0], points[k], points[k + 1]]
            if np.linalg.norm(np.cross(three[1] - three[0], three[2] - three[0])) < 1e-7:
                continue
            uv = [uvs[0], uvs[k], uvs[k + 1]]
            self.p.face(three, uv)
            if mirror:
                self.p.face([q * (-1, 1, 1) for q in three[::-1]], uv[::-1])
            if keep:
                self.laid[out].append(three)

    def height(self, x, y, side):
        """Outermost skin at x, y."""
        found = [0.0]
        for a, b, c in self.laid[side]:
            m = np.array([(b - a)[:2], (c - a)[:2]]).T
            if abs(np.linalg.det(m)) < 1e-9:
                continue
            u, v = np.linalg.solve(m, np.array([x, y]) - a[:2])
            if u > -1e-6 and v > -1e-6 and u + v < 1 + 1e-6:
                found.append(a[2] + u * (b - a)[2] + v * (c - a)[2])
        return max(found) if side == UP else min(found)

    def patch(self, outline, side=UP, strip=DEEP, lift=0.003):
        """A convex outline in x, y laid on the skin, cut at every bend; both halves."""
        area = sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(outline, outline[1:] + outline[:1]))
        outline = outline if area > 0 else outline[::-1]
        for tri in list(self.laid[side]):
            corners = tri if np.cross(tri[1] - tri[0], tri[2] - tri[0])[2] > 0 else tri[::-1]
            shape = [np.array(q, float) for q in outline]
            for a, b in zip(corners, corners[1:] + corners[:1]):
                edge = lambda q: (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])
                kept = []
                for q, r in zip(shape, shape[1:] + shape[:1]):
                    e, f = edge(q), edge(r)
                    if e >= 0:
                        kept.append(q)
                    if (e > 0 > f) or (e < 0 < f):
                        kept.append(q + (r - q) * e / (e - f))
                shape = kept
                if len(shape) < 3:
                    break
            if len(shape) < 3 or abs(sum(q[0] * r[1] - q[1] * r[0] for q, r in zip(shape, shape[1:] + shape[:1]))) < 2e-5:
                continue
            n = np.cross(tri[1] - tri[0], tri[2] - tri[0])
            place = lambda q: tri[0][2] - (n[0] * (q[0] - tri[0][0]) + n[1] * (q[1] - tri[0][1])) / n[2]
            x, y = sum(shape) / len(shape)
            if abs(place((x, y)) - self.height(x, y, side)) > 0.004:
                continue  # another part of the aircraft covers it
            self.facet([(q[0], q[1], place(q) + lift * side[2]) for q in shape], side, strip)

    def tape(self, path, wide=0.012, side=UP, strip=DEEP, closed=False, lift=0.003):
        path = [np.array(q, float) for q in path]
        for a, b in zip(path, path[1:] + (path[:1] if closed else [])):
            d = unit(b - a)
            n = np.array([-d[1], d[0]]) * wide / 2
            a, b = a - d * wide * 0.3, b + d * wide * 0.3
            self.patch([a - n, b - n, b + n, a + n], side, strip, lift)


def door(x0, y0, x1, y1, teeth=3, deep=0.05):
    """Outline of a door whose front and rear edges are saws."""
    step = (x1 - x0) / teeth
    front = [(x0 + step * (k + f), y0 + g * deep) for k in range(teeth) for f, g in ((0, 0), (0.5, -1))] + [(x1, y0)]
    rear = [(x, y1 + (y0 - y)) for x, y in front][::-1]
    return front + rear


def hull(s, level):
    rows = HULL if level < 2 else HULL[:2] + HULL[3:]
    for a, b in zip(rows, rows[1:]):
        (spine, shoulder, chine, belly, keel), (spine2, shoulder2, chine2, belly2, keel2) = (
            [(0, r[0], r[1]), (r[2], r[0], r[3]), (r[4], r[0], 0), (r[5], r[0], r[6]), (0, r[0], r[6])] for r in (a, b))
        s.facet([spine, shoulder, shoulder2, spine2], UP, keep=True)
        s.facet([shoulder, chine, chine2, shoulder2], UP, keep=True)
        s.facet([chine, belly, belly2, chine2], DOWN, keep=True)
        s.facet([belly, keel, keel2, belly2], DOWN, keep=True)
    # Tail deck: the back steps down behind the exhaust slots and runs out in teeth.
    y, top, sx, sz, cx, bx, bz = HULL[-1]
    low = 0.035
    out, tooth, middle = TEETH
    s.facet([(0, y, low), (sx, y, low), tooth, middle], UP, keep=True)
    s.facet([(sx, y, sz), (cx, y, 0), out], UP, keep=True)
    s.facet([(sx, y, sz), out, tooth], UP, keep=True)
    s.facet([(sx, y, sz), tooth, (sx, y, low)], (-1, 0, 0), strip=DEEP)
    s.facet([(0, y, top), (sx, y, sz), (sx, y, low), (0, y, low)], (0, 1, 0), strip=DEEP)
    s.facet([(cx, y, 0), (bx, y, bz), out], DOWN, keep=True)
    s.facet([(bx, y, bz), out, tooth], DOWN, keep=True)
    s.facet([(bx, y, bz), tooth, middle, (0, y, bz)], DOWN, keep=True)
    # Two slots with a glow, split by vanes, under a saw-toothed lip.
    s.facet([(0.045, y + 0.004, low + 0.018), (sx - 0.03, y + 0.004, low + 0.018), (sx - 0.03, y + 0.004, low + 0.058), (0.045, y + 0.004, low + 0.066)], (0, 1, 0), strip="flame")
    if level == 0:
        for k in range(1, 5):
            x = 0.045 + k * (sx - 0.075) / 5
            s.facet([(x - 0.007, y + 0.007, low), (x + 0.007, y + 0.007, low), (x + 0.007, y + 0.007, low + 0.08), (x - 0.007, y + 0.007, low + 0.08)], (0, 1, 0), strip=DEEP)
    if level < 2:
        n = 5 if level == 0 else 3
        for k in range(n):
            x0, x1 = sx * k / n, sx * (k + 1) / n
            z = lambda x: top + (sz - top) * x / sx
            lip = [(x0, y, z(x0)), (x1, y, z(x1)), ((x0 + x1) / 2, y + 0.075, z((x0 + x1) / 2) - 0.022)]
            s.facet(lip, UP)
            s.facet([(a, b, c - 0.004) for a, b, c in lip], DOWN, strip=DEEP)


def canopy(s, level):
    """One faceted hood of tinted panes in dark frames, its foot saw-toothed."""
    front, rear = (0, -1.24, 0.140), (0, -0.20, 0.300)
    peak, back = (0, -0.84, 0.400), (0, -0.62, 0.412)
    sill, sill2 = (0.150, -0.86, 0.150), (0.165, -0.50, 0.205)
    brow, brow2 = (0.075, -0.83, 0.375), (0.080, -0.62, 0.385)
    if level == 2:
        s.facet([front, sill, brow, peak], (0.3, -1, 1), strip="canopy")
        s.facet([sill, sill2, brow2, brow], (1, 0, 0.5), strip="canopy")
        s.facet([peak, brow, brow2, back], UP)
        s.facet([back, brow2, sill2, rear], (0.4, 1, 1))
        return
    s.facet([front, sill, brow, peak], (0.3, -1, 1), strip="canopy", length=8)
    s.facet([sill, sill2, brow2, brow], (1, 0, 0.5), strip="canopy", length=8)
    s.facet([peak, brow, brow2, back], UP)
    s.facet([back, brow2, rear], (0.2, 0.6, 1))
    s.facet([brow2, sill2, rear], (1, 0.4, 0.6))
    n = 4 if level == 0 else 3
    bars = [(front, brow), (sill, brow), (sill2, brow2), (brow, brow2), (front, sill), (sill, sill2)]
    for a, b in bars:
        for side in (1, -1):
            s.p.tube((a[0] * side, *a[1:]), (b[0] * side, *b[1:]), 0.010, NIGHT, n)
    if level == 0:
        s.p.tube(front, peak, 0.009, NIGHT, 4)
        for k in range(5):  # saw along the foot of the panes
            f = k / 5
            a, b = (np.array(sill) + (np.array(sill2) - sill) * g for g in (f, f + 0.2))
            mid = (a + b) / 2 + (0.045, 0, 0.004)
            s.facet([a + (0, 0, 0.012), b + (0, 0, 0.012), mid], UP)
        s.tape([(0.0, -0.24), (0.05, -0.16), (0.10, -0.24), (0.15, -0.16)], 0.014)


def intakes(s, level):
    """Slanted mouths beside the cockpit behind a grid that keeps radar out."""
    a, b, c, d = (0.200, -0.50, 0.060), (0.545, -0.24, 0.012), (0.475, -0.26, 0.225), (0.215, -0.44, 0.325)
    rear, side = ((x, y, s.height(x, y, UP) - 0.003) for x, y in ((0.250, 0.50), (0.540, 0.42)))  # sinks into the back
    s.facet([d, c, side, rear], UP, keep=True)
    s.facet([c, b, (0.612, 0.32, 0.010), side], (1, 0, 0.3))
    s.facet([d, rear, (0.200, 0.40, 0.200), a], (-1, 0, 0.2))
    mouth = [np.array(q) for q in (a, b, c, d)]
    if level == 2:
        s.facet(mouth, (0.3, -1, 0), strip=DEEP)
        return
    centre = sum(mouth) / 4
    inner = [centre + (q - centre) * 0.86 for q in mouth]
    deep = [q + (0, 0.09, 0) for q in inner]
    for k in range(4):
        j = (k + 1) % 4
        s.facet([mouth[k], mouth[j], inner[j], inner[k]], (0.3, -1, 0), strip=TAPE)
        s.facet([inner[k], inner[j], deep[j], deep[k]], centre - (inner[k] + inner[j]) / 2, strip=DEEP)
    s.facet(deep, (0.3, -1, 0), strip=DEEP)
    if level == 0:
        for k in range(1, 7):
            low, high = (inner[0] + (inner[1] - inner[0]) * k / 7, inner[3] + (inner[2] - inner[3]) * k / 7)
            for side in (1, -1):
                s.p.tube((low[0] * side, low[1] + 0.02, low[2]), (high[0] * side, high[1] + 0.02, high[2]), 0.006, TAPE, 3)


def wings(s, level):
    under = [(x, y, -z * 0.55) for x, y, z in RIDGE]
    for ridge, out in ((RIDGE, UP), (under, DOWN)):
        for k in (0, 1):
            s.facet([LEAD[k], LEAD[k + 1], ridge[k + 1], ridge[k]], out, keep=True)
        s.facet([ridge[0], ridge[1], TRAIL[1], TRAIL[0]], out, keep=True)
        s.facet([ridge[1], TRAIL[2], TRAIL[1]], out, keep=True)
        s.facet([ridge[1], ridge[2], TRAIL[3], TRAIL[2]], out, keep=True)
        s.facet([LEAD[2], TRAIL[3], ridge[2]], out, keep=True)


def tails(s, level):
    """Canted 40 degrees outwards; the rudder is the rear half, with a tooth in its edge."""
    outline = [(0.390, 0.66, 0.110), (0.800, 1.36, 0.610), (0.850, 1.62, 0.660), (0.640, 1.50, 0.400), (0.560, 1.60, 0.300), (0.440, 1.24, 0.030)]
    lean = unit(np.array([0.50, -0.08, -0.41]))  # outwards and down, square to the blade
    foot = np.array((0.410, 0.95, 0.080))
    head, *outline = [np.array(q) - lean * ((q - foot) @ lean) for q in [(0.812, 1.50, 0.625)] + outline]  # all in one plane
    for way in (1, -1):
        low, high = foot + lean * way * 0.030, head + lean * way * 0.006
        waist = (low + high) / 2
        s.facet([outline[0], outline[1], high, low], lean * way)
        s.facet([outline[1], outline[2], high], lean * way)
        s.facet([high, outline[2], outline[3], waist], lean * way)
        s.facet([waist, outline[3], outline[4], outline[5], low], lean * way)
        if level == 0:  # hinge line of the rudder and a tape on the leading edge
            n = lean * way * 0.004
            along = unit(high - low)
            back = unit(np.cross(along, lean)) * 0.007
            s.facet([low - back + n, low + back + n, high + back + n, high - back + n], lean * way, strip=DEEP)
        if level < 2:
            n = lean * way * 0.004
            e0, e1 = outline[0], outline[1]
            i0, i1 = e0 + (low - e0) * 0.20, e1 + (high - e1) * 0.35
            s.facet([e0 + n, e1 + n, i1 + n, i0 + n], lean * way, strip=DEEP)


def seams(s, level):
    """What tells the eye it is a stealth aircraft: absorbent edges, saw-toothed doors, taped joints."""
    # Dark absorbent edge round the whole plan, both sides.
    for side in (UP, DOWN):
        edge = [(0.505, -0.432), LEAD[1][:2], LEAD[2][:2]]
        inner = [(0.505, -0.350), (0.845, 0.195), (1.655, 0.845)]
        for k in (0, 1):
            s.patch([edge[k], edge[k + 1], inner[k + 1], inner[k]], side)
        s.patch([(0.0, -1.85), (0.235, -1.22), (0.200, -1.22), (0.0, -1.76)], side)  # chine of the nose
        s.patch([(0.235, -1.22), (0.465, -0.55), (0.430, -0.55), (0.200, -1.22)], side)
        s.patch([TRAIL[1][:2], TRAIL[2][:2], (1.247, 0.868), (0.900, 1.166)], side)
        s.patch([TRAIL[2][:2], TRAIL[3][:2], (1.632, 1.020), (1.247, 0.868)], side)
        s.patch([(0.590, 1.26), TEETH[1][:2], (0.332, 1.69), (0.580, 1.225)], side)
        s.patch([TEETH[1][:2], TEETH[2][:2], (0.0, 1.320), (0.330, 1.69)], side)
        if level == 0:  # saw-toothed joint between absorber and metal, as on the doors
            for a, b, n in ((inner[0], inner[1], 5), (inner[1], inner[2], 8)):
                a, b = np.array(a), np.array(b)
                out = np.array([a[1] - b[1], b[0] - a[0]]) / np.linalg.norm(b - a) * 0.030
                for i in range(n):
                    s.patch([a + (b - a) * i / n, a + (b - a) * (i + 1) / n, a + (b - a) * (i + 0.5) / n + out], side)
    # Flaps: hinge lines and gaps.
    for side in (UP, DOWN) if level == 0 else (UP,):
        s.tape([(0.63, 0.86), (0.90, 1.03), (1.23, 0.75), (1.58, 0.955)], 0.012, side)
        s.tape([(0.90, 1.03), (0.90, 1.20)], 0.012, side)
        s.tape([(1.23, 0.75), (1.25, 0.90)], 0.012, side)
    # Belly: one large weapon bay in two leaves, wheel doors, nose wheel door.
    wide = 0.014 if level == 0 else 0.020
    s.tape(door(0.0, -0.35, 0.25, 0.62, 2, 0.07), wide, DOWN, TAPE)
    s.tape([(0.0, -0.35), (0.0, 0.62)], wide, DOWN, TAPE)
    if level == 0:
        s.tape(door(0.29, 0.10, 0.40, 0.50, 1, 0.05), 0.010, DOWN, TAPE, closed=True)
        s.tape(door(0.0, -1.10, 0.07, -0.70, 1, 0.05), 0.010, DOWN, TAPE)
    # Back: spine doors, a tape across the nose, access panels between spine and wing.
    s.tape([(0.0, -1.46), (0.05, -1.40), (0.10, -1.46), (0.16, -1.40)], wide, UP, TAPE)
    s.tape([(0.0, 0.10), (0.06, 0.02), (0.13, 0.10), (0.13, 0.52), (0.06, 0.60), (0.0, 0.52)], wide, UP, TAPE)
    s.tape([(0.0, 1.12), (0.085, 1.17), (0.17, 1.12), (0.255, 1.17), (0.33, 1.12)], wide, UP, TAPE)  # heat tiles
    s.patch([(0.03, 1.0), (0.31, 1.0), (0.31, 1.09), (0.03, 1.09)], UP, TAPE)
    s.tape([(0.0, 0.80), (0.085, 0.72), (0.17, 0.80), (0.255, 0.72), (0.34, 0.80)], wide, UP, TAPE)
    if level == 0:
        s.patch([(0.0, 0.18), (0.035, 0.22), (0.035, 0.36), (0.0, 0.40)])  # refuelling socket
        s.tape([(0.0, -1.46), (0.05, -1.40), (0.10, -1.46), (0.16, -1.40)], 0.012, DOWN, TAPE)
        for x, y in ((0.70, 0.32), (1.00, 0.52)):
            s.tape([(x, y), (x + 0.06, y - 0.05), (x + 0.12, y), (x + 0.12, y + 0.12), (x + 0.06, y + 0.17), (x, y + 0.12)], 0.009, UP, TAPE, closed=True)
        s.tape([(0.66, 0.46), (0.88, 0.62), (1.24, 0.80)], 0.009, UP, DEEP)
        s.tape([(0.17, 1.12), (0.17, 1.54)], 0.010)
        s.tape([(0.19, -1.08), (0.24, -1.02), (0.29, -0.86), (0.24, -0.80), (0.19, -0.86)], 0.009, UP, TAPE, closed=True)  # avionics
        s.tape(door(0.46, 0.00, 0.58, 0.30, 1, 0.04), 0.010, DOWN, TAPE, closed=True)  # small bays outside the wheels
        s.tape([(0.0, 0.86), (0.07, 0.80), (0.14, 0.86), (0.21, 0.80), (0.28, 0.86), (0.35, 0.80), (0.42, 0.86)], 0.010, DOWN, TAPE)
        for side in (UP, DOWN):  # position lights sunk into the tips
            s.patch([(1.60, 0.885), (1.655, 0.925), (1.650, 0.960), (1.595, 0.920)], side, "flame", 0.005)
        for y in (0.60, 0.80):
            s.tape([(0.36, y), (0.41, y - 0.05), (0.46, y), (0.51, y - 0.05), (0.56, y)], 0.009, UP, TAPE)


def kit_of_nose(s, level):
    """Air data probes and the two faceted windows of the sights."""
    if level == 2:
        return
    y, x = -1.36, 0.060
    z = s.height(x, y, DOWN)
    s.facet([(0, -1.46, z + 0.005), (0.05, -1.36, z - 0.03), (0, -1.36, z - 0.045)], (0.3, -1, -0.6), strip="canopy")
    s.facet([(0, -1.36, z - 0.045), (0.05, -1.36, z - 0.03), (0.04, -1.20, z - 0.02), (0, -1.20, z - 0.02)], DOWN)
    s.facet([(0.05, -1.36, z - 0.03), (0, -1.46, z + 0.005), (0.055, -1.20, z + 0.01), (0.04, -1.20, z - 0.02)], (1, 0, -0.3), strip="canopy")
    if level == 0:
        for x, y in ((0.045, -1.72), (0.13, -1.50)):
            for side in (1, -1):
                s.p.tube((side * x, y + 0.02, 0.005), (side * (x + 0.012), y - 0.15, 0.006), 0.006, TAPE, 3, TAPE)


def build(sheet, level):
    p = Part(sheet, level)
    s = Skin(p)
    hull(s, level)
    wings(s, level)
    intakes(s, level)
    if level < 2:
        seams(s, level)
    canopy(s, level)
    tails(s, level)
    kit_of_nose(s, level)
    solid, holed = p.done()
    for obj in solid:  # done() rounds every bend under 50 degrees; here each facet must catch the light on its own
        obj.data.set_sharp_from_angle(angle=math.radians(5))
    return solid, holed
