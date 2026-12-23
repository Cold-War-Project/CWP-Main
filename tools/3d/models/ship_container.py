"""The model ship_container, built by tools/3d/ships.py, which also paints its texture."""
from cargo_fittings import *

STERN, BOW, HALF, DECK, BREAK = 4.2, -4.42, 0.58, 0.37, -3.36
STATIONS = ((4.2, 4.08, 3.9, 3.6, 3.1, 2.4, 1.0, -0.6, -1.5, -2.1, -2.6, -3.0, BREAK, -3.62, -3.85, -4.04, -4.19, -4.30, -4.38, BOW),
            (4.2, 3.95, 3.5, 2.6, 0.0, -1.7, -2.6, BREAK, -3.75, -4.1, -4.32, BOW), (4.2, 3.6, 2.2, -1.7, BREAK, -4.0, -4.3, BOW))
# z share as in cargo_fittings.LINES; stern: width of the transom, length and power of the curve; bow: length, power; breadth; cut back at stern, bow
LINES = ((KEEL, None, 0.10, 1.9, 1.0, 2.5, 1.35, 0.86, 0.45, 0.42), (BOOT, None, 0.50, 1.6, 0.8, 2.5, 1.10, 1.0, 0.16, 0.34),
         (None, 0.5, 0.82, 1.2, 0.7, 2.2, 0.95, 1.0, 0.05, 0.19), (None, 1.0, 0.92, 0.9, 0.6, 1.65, 0.70, 1.0, 0.0, 0.05),
         (None, 2.0, 0.92, 0.9, 0.6, 1.45, 0.62, 1.0, 0.0, 0.0))
WIDE, LONG, HIGH, COAMING = 0.135, 0.525, 0.125, 0.065
# Front end of each bay and its eight rows, starboard (-x) to port: tiers of 40-foot boxes, two digits for a pair of 20-foot
# stacks one behind the other, 0 for a bare hatch cover, - for a row whose cover is off
BAYS = ((-3.170, "0 1 2 22 2 1 1 0"), (-2.545, "2 3 3 2 21 3 3 2"), (-1.920, "3 3 4 4 3 33 2 3"), (-1.295, "4 3 22 4 4 4 3 3"),
        (-0.670, "3 4 4 1 0 0 3 4"), (-0.045, "- - - - 2 4 4 3"), (0.580, "4 4 32 3 4 4 33 4"), (1.205, "3 4 4 4 3 2 4 4"),
        (2.720, "3 2 3 3 33 1 3 3"))
SHORT = (3.335, "2 2 1 2 2 0 1 2")  # a bay for 20-foot boxes only
TOWER, STOREY = (1.83, 2.25), 0.14


class Liner(Shell):
    """Shell with a transom stern and a bulwark round the whole forecastle."""

    def _point(self, line, y, half, rail):
        fixed, share, wide_s, sl, sp, bl, bp, wide, cut_s, cut_b = line
        s, b = self.stern - y, y - self.bow
        w = min(wide_s + (1 - wide_s) * (1 - (1 - min(s / sl, 1)) ** 2) ** sp, (1 - (1 - min(b / bl, 1)) ** 2) ** bp)
        if fixed is not None:
            z = fixed
        elif share == 2:
            z = self.deck(y, self.islands[0][2]) + 0.012 + 0.065 * min(max((BREAK - self.bow - b) / 0.22, 0), 1)
        else:
            z = BOOT + (self.deck(y, 0) + rail - BOOT) * share
        return max(w * wide * half, 0.012), y - cut_s * max(0, 1 - s / 0.9) ** 1.5 + cut_b * max(0, 1 - b / 0.9) ** 1.5, z


def build(sheet, level):
    p = docks.Part(sheet)
    lines = LINES if level == 0 else [LINES[k] for k in ((0, 1, 2, 3, 4), (0, 1, 3, 4))[level - 1]]
    hull = Liner(p, STATIONS[level], HALF, DECK, "side_blue", "deck", (0.06, 0.0), ((BOW, BREAK, 0.15),), 0.03, lines, level < 2)
    if level < 2:
        w = hull.edge(4.19)
        p.box(-w, 4.182, w, 4.197, DECK - 0.01, DECK + 0.031, "white")  # bulwark across the transom
        bulb(p, level)
    rng = np.random.default_rng(11)
    for k, (y, rows) in enumerate(BAYS + (SHORT,)):
        long = LONG if k < len(BAYS) else LONG / 2
        z = hull.deck(y + long / 2)
        hatch_cover(p, level, y, long, z, rows.split())
        stacks(p, level, y, long, z + COAMING + 0.004, rows.split(), rng)
        if level < 2 and k != 7:
            lashing_bridge(p, level, y + long + (0.05 if k < 8 else 0.04), z, 1 if k in (0, 8, 9) else 2)
    smoke = tower(p, level, DECK)
    if level < 2:
        forecastle(p, level, hull)
    if level == 0:
        after_deck(p, hull)
        sides(p, hull)
    return p, {"funnel": smoke}


def bulb(p, level):
    """Top of the bulbous bow, just awash."""
    n, rings = (8, 6)[level], []
    for y, r in ((-4.395, 0.040), (-4.37, 0.068), (-4.30, 0.086), (-4.10, 0.090), (-3.85, 0.080)):
        rings.append([(r * math.sin(a), y, -0.048 + r * math.cos(a)) for a in (2 * math.pi * k / n for k in range(n))])
    loft(p, rings, "boot", (0.75, 0.25), ("boot", None))


def hatch_cover(p, level, y, long, z, rows):
    """Coaming with steel cover; where the cover is off one looks down on boxes between their cell guides."""
    half, a, b, top = 0.475, y - 0.012, y + long + 0.012, z + COAMING
    left = -half
    count = rows.count("-") if level < 2 else 0
    if count:
        left = (count - 4) * WIDE + 0.004
        rim = 0.018
        for x0, y0, x1, y1 in ((-half, a, left, a + rim), (-half, b - rim, left, b), (-half, a + rim, rim - half, b - rim), (left - rim, a + rim, left, b - rim)):
            p.box(x0, y0, x1, y1, z - 0.02, top + 0.012, "pipe")
        p.flat(-half + rim, a + rim, left - rim, b - rim, z + 0.006, "dark")
        step = (left + half - 2 * rim) / count
        for k in range(count):
            x = -half + rim + k * step
            p.box(x + 0.012, a + rim + 0.012, x + step - 0.012, b - rim - 0.012, z, z + (0.045, 0.018, 0.032, 0.050)[k % 4], BOXES[(3, 0, 1, 4)[k % 4]])
            if level == 0:
                for q in (a + rim + 0.006, (a + b) / 2, b - rim - 0.006):
                    tube(p, (x + (0.008 if k == 0 else 0), q, z), (x + (0.008 if k == 0 else 0), q, top + 0.045), 0.0085, "yellow")
    p.box(left, a, half, b, z - 0.02, top, "pipe", "hatch_ribs", open_sides="fb" if level == 2 else "")


def stacks(p, level, y, long, base, rows, rng):
    """The boxes on one bay; walls hidden by the neighbours are left out."""
    paint, high, columns = [], [], []
    for r, token in enumerate(rows):
        token = token.replace("-", "0")
        tall = [int(token[0]), int(token[-1])]
        colours = [[int(rng.choice(6, p=(0.19, 0.23, 0.16, 0.15, 0.15, 0.12))) for _ in range(4)] for _ in range(2)]
        if r and rng.random() < 0.35:  # boxes of one owner side by side
            colours = [list(c) for c in paint[-1]]
        paint.append(colours)
        high.append(tall if len(token) > 1 and level == 0 else [max(tall)] * 2)
        columns.append(len(token) > 1 and level == 0)
    pictures = rng.integers(0, 8, (8, 2, 4))
    if level == 2:  # rows in pairs
        high = [[max(high[r][0], high[r ^ 1][0])] * 2 for r in range(8)]
    names = BOXES + ("hatch_ribs",)  # the last: brown boxes
    step = 2 if level == 2 else 1
    for r in range(0, 8, step):
        x0, x1 = (r - 4) * WIDE + 0.002, (r - 4 + step) * WIDE - 0.002
        parts = ((0, y, y + long / 2 - 0.004), (1, y + long / 2 + 0.004, y + long)) if columns[r] else ((None, y, y + long),)
        for part, a, b in parts:
            h = high[r][part or 0]
            if not h:
                continue
            tints, shots = paint[r][part or 0], pictures[r][part or 0]

            def beside(k):
                if not 0 <= k < 8:
                    return 0
                return min(high[k]) if part is None else high[k][part]

            def slabs(low, merge):
                """(bottom, top, tier) of the walls to draw above the tier low."""
                if low >= h:
                    return []
                return [(low, h, h - 1)] if merge else [(i, i + 1, i) for i in range(low, h)]

            def z(i, top=False):
                return base + i * HIGH - (0.003 if top else 0)

            for way, x, low, outer in ((1, x1, beside(r + step), r + step == 8), (-1, x0, beside(r - 1), r == 0)):
                for i, j, k in slabs(low, level == 2 and not outer):
                    ring = [(x, a, z(i)), (x, b, z(i)), (x, b, z(j, True)), (x, a, z(j, True))]
                    p.quad(ring if way > 0 else [ring[1], ring[0], ring[3], ring[2]], names[tints[k]], 1 / 8, shots[k] / 8)
            for way, q in ((-1, a), (1, b)):
                low = high[r][1 - part] if part is not None and (way > 0) == (part == 0) else 0
                for i, j, k in slabs(low, level > 0):
                    m, n = (x0, x1) if way < 0 else (x1, x0)
                    ring = [(m, q, z(i)), (n, q, z(i)), (n, q, z(j, True)), (m, q, z(j, True))]
                    if way > 0:
                        p.quad(ring, "box_doors", 1 / 40, (tints[k] % 5 + 5 * shots[k]) / 40)
                    else:
                        p.quad(ring, names[tints[k]], 0.028, shots[k] / 8)
            t = z(h, True)
            p.quad([(x1, a, t), (x1, b, t), (x0, b, t), (x0, a, t)], names[tints[h - 1]], 1 / 8, shots[h - 1] / 8)
    if level == 0:  # posts under the rows that stand outboard of the hatch
        for r, side in ((0, -1), (7, 1)):
            for q in (y + 0.02, y + long - 0.02) if min(high[r]) else ():
                tube(p, (side * 0.523, q, base - COAMING - 0.01), (side * 0.523, q, base + 0.002), 0.010, "pipe")


def lashing_bridge(p, level, y, z, tiers):
    """Gangway on posts between two bays, from which the boxes are lashed."""
    top = z + COAMING + tiers * HIGH + 0.01
    p.box(-0.55, y - 0.027, 0.55, y + 0.027, top - 0.014, top, "pipe", "grating")
    for x in (-0.537, 0, 0.537) if level == 0 else (-0.53, 0.53):
        p.bar((x, y, z - 0.01), (x, y, top - 0.013), 0.022, "pipe", width_b=0.022)
    if level:
        return
    tube(p, (-0.545, y, top + 0.062), (0.545, y, top + 0.062), 0.0075, "yellow")
    for x in (-0.545, -0.18, 0.18, 0.545):
        tube(p, (x, y, top - 0.004), (x, y, top + 0.062), 0.0075, "yellow")


def prism(cx, cy, z, a, b, cut):
    """Ring of a rectangle with cut corners, for loft()."""
    return [(cx + x, cy + y, z) for x, y in ((a, cut - b), (a, b - cut), (a - cut, b), (cut - a, b), (-a, b - cut), (-a, cut - b), (cut - a, -b), (a - cut, -b))]


def enclosed_boat(p, x, y, z, level):
    """Closed lifeboat hung in its davits. The side follows from x."""
    side, long = 1 if x > 0 else -1, 0.31
    shape = ((0, 1.0, 0.02), (0.62, 0.80, 0.16), (1.0, 0.10, 0.44), (0.80, -0.45, 0.72), (0, -0.85, 1.0))
    ends = ((-0.5, 0.25, 0.45), (-0.40, 0.72, 0.80), (-0.12, 1, 1), (0.30, 1, 1), (0.5, 0.62, 0.72))
    if level:
        ends = ends[::2]
    rings = [[(x + s * w * 0.056 * f, y + g * long, z + v * 0.062 * u, t) for s, w, v, t in
              [(1, *q) for q in shape] + [(-1, *q) for q in shape[3:0:-1]]] for g, f, u in ends]
    uv, n = p.sheet.uv, 8
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for k in range(n):
            m = (k + 1) % n
            p.face([q[:3] for q in (a[k], a[m], b[m], b[k])], [uv("boat", 0.1 * (i + e), q[3]) for q, e in ((a[k], 0), (a[m], 0), (b[m], 1), (b[k], 1))])
    for ring in (rings[0][::-1], rings[-1]):
        p.face([q[:3] for q in ring], [uv("boat", 0.05 + (q[0] - x) * 0.3, q[3]) for q in ring])
    if level:
        return
    p.box(x - 0.026, y + 0.045, x + 0.026, y + 0.115, z + 0.050, z + 0.082, "boat")  # steering cupola
    for q in (y - 0.115, y + 0.125):
        foot, head = (x - side * 0.070, q, z - 0.085), (x - side * 0.045, q, z + 0.095)
        p.bar(foot, head, 0.018, "white")
        p.bar(head, (x + side * 0.012, q, z + 0.098), 0.016, "white", caps=True)
        tube(p, (x, q, z + 0.092), (x, q, z + 0.035), 0.0065, "dark")


def tower(p, level, d):
    """Accommodation with the bridge on top, engine casing and funnel behind it; returns where the smoke starts."""
    y0, y1 = TOWER
    top = d + 5 * STOREY
    if level == 2:
        ring = [(-0.36, y0), (0.36, y0), (0.36, y1), (-0.36, y1)]
        for k in range(4):
            p.wall(ring[k], ring[(k + 1) % 4], d - 0.01, top, "house", 0.28 if k % 2 == 0 else 0.16, 5)
        p.flat(-0.36, y0, 0.36, y1, top, "deck_green")
    else:
        for k in range(5):
            edge = (0.385, y0 - 0.022, y1 + 0.022)
            tier(p, 0.36, y0, y1, d + k * STOREY - (0.01 if k == 0 else 0), d + (k + 1) * STOREY, "house", None, 0, "deck_green", edge)
    roof = top + 0.145
    p.box(-0.585, y0 - 0.03, 0.585, y0 + 0.15, top - 0.018, top + 0.010, "white", "deck_green")  # wings to the ship's side
    tier(p, 0.29, y0 - 0.022, y0 + 0.27, top, roof, "bridge", "bridge", 0.05 if level < 2 else 0, "deck_green", (0.315, y0 - 0.045, y0 + 0.29) if level < 2 else None, 0.055)
    # casing and funnel
    a, b, floor = y1 - 0.01, 2.62, d + 4 * STOREY - 0.02
    if level == 2:
        p.box(-0.23, a, 0.23, b, d, floor, "white", "deck", open_sides="f")
    else:
        for k in range(4):
            tier(p, 0.23, a, b, d - 0.01 + k * (floor - d + 0.01) / 4, d - 0.01 + (k + 1) * (floor - d + 0.01) / 4, "bulkhead", None, 0, "deck_green", (0.25, a, b + 0.02) if k in (1, 3) else None)
    y, high = 2.44, 1.235
    foot = floor + 0.002
    if level == 2:
        p.box(-0.12, y - 0.13, 0.12, y + 0.13, foot, high, "funnel", "dark")
        return (0, y, high)
    loft(p, [prism(0, y, foot, 0.125, 0.145, 0.045), prism(0, y + 0.008, high - 0.012, 0.118, 0.132, 0.042)], "funnel", rows=(0.95, 0.04))
    loft(p, [prism(0, y + 0.008, high - 0.012, 0.128, 0.142, 0.045), prism(0, y + 0.008, high, 0.128, 0.142, 0.045)], "dark", caps=(None, "dark"))
    for x, q, r, up in ((-0.045, -0.05, 0.028, 0.045), (0.045, -0.05, 0.028, 0.045), (0, 0.045, 0.034, 0.055), (-0.07, 0.07, 0.014, 0.035), (0.07, 0.07, 0.014, 0.035))[:5 if level == 0 else 3]:
        tube(p, (x, y + q, high - 0.004), (x, y + q + 0.012, high + up), r, "dark", 6 if level == 0 else 4, cap=True)
    for side in (-1, 1):
        x0, x1 = sorted((side * 0.355, side * 0.555))
        boats = d + 2 * STOREY
        p.box(x0, y0 + 0.02, x1, y1 + 0.03, boats - 0.014, boats + 0.006, "white", "deck_green")  # boat deck
        p.panel([(x0, y0 + 0.02, boats - 0.014), (x0, y1 + 0.03, boats - 0.014), (x1, y1 + 0.03, boats - 0.014), (x1, y0 + 0.02, boats - 0.014)], "white")
        enclosed_boat(p, side * 0.482, (y0 + y1) / 2 + 0.03, boats + 0.090, level)
        x0, x1 = sorted((side * 0.575, side * 0.585))
        p.box(x0, y0 - 0.03, x1, y0 + 0.15, top + 0.010, top + 0.075, "white")
        x0, x1 = sorted((side * 0.27, side * 0.574))
        p.box(x0, y0 - 0.030, x1, y0 - 0.020, top + 0.010, top + 0.075, "white")
        p.panel([(side * 0.585, y0 + (0.15 if side < 0 else -0.03), top - 0.018), (side * 0.585, y0 + (-0.03 if side < 0 else 0.15), top - 0.018),
                 (side * 0.36, y0 + (-0.03 if side < 0 else 0.15), top - 0.018), (side * 0.36, y0 + (0.15 if side < 0 else -0.03), top - 0.018)][::-1], "white")
    mast = y0 + 0.17
    tube(p, (0, mast, roof), (0, mast, 1.475), 0.018, "white", (6, 4)[level], 0.010, cap=True)
    if level:
        p.bar((-0.10, mast, 1.40), (0.10, mast, 1.40), 0.022, "white", caps=True)
        return (0, y, high)
    fittings(p, d, top, roof, mast, floor, high)
    return (0, y, high)


def fittings(p, d, top, roof, mast, floor, high):
    """What stands on and round the accommodation, near the eye only."""
    y0, y1 = TOWER
    deck = roof + 0.004
    # radar mast: legs, platforms, scanners, yard with lamps
    for side in (-1, 1):
        tube(p, (side * 0.055, mast + 0.055, deck - 0.004), (0, mast, 1.36), 0.009, "white", 4)
    for z, w, q in ((1.315, 0.085, -0.030), (1.395, 0.065, 0.0)):
        p.box(-0.030, mast - 0.045, 0.030, mast + 0.020, z - 0.022, z - 0.012, "white")
        p.box(-0.013, mast - 0.040, 0.013, mast - 0.014, z - 0.012, z + 0.006, "white")
        p.bar((-w, mast - 0.027, z + 0.013), (w, mast - 0.027, z + 0.013), 0.014, "white", 0.018, caps=True)
    p.bar((-0.13, mast + 0.012, 1.425), (0.13, mast + 0.012, 1.425), 0.012, "white", caps=True)
    for x, z in ((0.115, 1.431), (-0.115, 1.431)):
        p.box(x - 0.010, mast + 0.002, x + 0.010, mast + 0.022, z, z + 0.022, "lamp", "dark")
    for x, y, r in ((-0.20, mast + 0.02, 0.040), (0.205, mast + 0.045, 0.028)):  # aerials under domes
        tube(p, (x, y, deck - 0.004), (x, y, deck + 0.03), 0.012, "white", 4)
        loft(p, [circle((x, y, deck + 0.022), r * 0.7, 7), circle((x, y, deck + 0.022 + r * 0.55), r, 7), circle((x, y, deck + 0.022 + r * 1.25), r * 0.72, 7),
                 circle((x, y, deck + 0.022 + r * 1.58), r * 0.22, 7)], "white", caps=(None, "white"), repeat=0.2)
    railing(p, [(-0.305, y0 - 0.035, deck), (0.305, y0 - 0.035, deck), (0.305, y0 + 0.28, deck), (-0.305, y0 + 0.28, deck), (-0.305, y0 - 0.035, deck)], 0.055, 0.32, (1.0,))
    # behind the wheelhouse
    railing(p, [(-0.375, y0 + 0.16, top + 0.004), (-0.375, y1 + 0.015, top + 0.004), (0.375, y1 + 0.015, top + 0.004), (0.375, y0 + 0.16, top + 0.004)], 0.06, 0.24)
    p.box(-0.11, y0 + 0.31, 0.02, y0 + 0.39, top, top + 0.05, "bulkhead", "deck_green")
    for side in (-1, 1):
        railing(p, [(side * 0.575, y0 + 0.145, top + 0.010), (side * 0.39, y0 + 0.145, top + 0.010)], 0.062, 0.2)
        tube(p, (side * 0.555, y0 + 0.06, top - 0.014), (side * 0.375, y0 + 0.06, top - 0.16), 0.012, "white", 4)  # wing brace
        p.box(side * 0.545 - 0.018, y0 - 0.008, side * 0.545 + 0.018, y0 + 0.030, top + 0.010, top + 0.064, "white", "glass")  # console
        x0, x1 = sorted((side * 0.562, side * 0.592))  # side lights
        p.box(x0, y0 + 0.035, x1, y0 + 0.085, top + 0.074, top + 0.100, "box_green" if side < 0 else "box_red", "dark")
        p.box(side * 0.30 - 0.03, y0 - 0.035, side * 0.30 + 0.03, y0 - 0.021, top - 0.055, top - 0.030, "lamp")  # floods over the cargo
        stair(p, side * 0.32, y1 + 0.13, d, y1 + 0.02, d + STOREY, 0.045)
        # provision crane with its jib stowed aft
        x, q = side * 0.43, 2.36
        tube(p, (x, q, d - 0.01), (x, q, d + 0.36), 0.026, "buff", 8, 0.022)
        p.box(x - 0.032, q - 0.035, x + 0.032, q + 0.030, d + 0.355, d + 0.415, "buff")
        p.bar((x, q + 0.02, d + 0.40), (x, q + 0.31, d + 0.45), 0.032, "buff", width_b=0.018, caps=True)
        tube(p, (x, q - 0.02, d + 0.41), (x, q - 0.02, d + 0.50), 0.010, "buff", 4)
        tube(p, (x, q - 0.02, d + 0.495), (x, q + 0.29, d + 0.452), 0.0065, "dark")
        tube(p, (x, q + 0.30, d + 0.44), (x, q + 0.30, d + 0.27), 0.0065, "dark")
        cowl(p, side * 0.185, 2.575, floor, 0.020, 0.06, 180)
        p.box(side * 0.18 - 0.035, 2.30, side * 0.18 + 0.035, 2.40, floor, floor + 0.05, "pipe")  # fans
    railing(p, [(-0.24, 2.29, floor + 0.004), (-0.24, 2.63, floor + 0.004), (0.24, 2.63, floor + 0.004), (0.24, 2.29, floor + 0.004)], 0.055, 0.25, (1.0,))


def forecastle(p, level, hull):
    z = hull.deck
    # breakwater: two plates in a shallow V, stiffened behind
    m, w, y = -3.60, 0.43, -3.44
    for side in (-1, 1):
        a, b = (0, m), (side * w, y)
        for e, thick in ((1, 0), (-1, 0.012)):
            q, r = (a, b) if side * e > 0 else (b, a)
            p.panel([(q[0], q[1] + thick, z(m) - 0.01), (r[0], r[1] + thick, z(m) - 0.01), (r[0], r[1] + thick, z(m) + 0.115), (q[0], q[1] + thick, z(m) + 0.115)], "white")
        ring = [(a[0], a[1]), (b[0], b[1]), (b[0], b[1] + 0.012), (a[0], a[1] + 0.012)]
        p.panel([(*q, z(m) + 0.115) for q in (ring if side > 0 else ring[1::-1] + ring[:1:-1])], "white")
        if level == 0:
            for f in (0.25, 0.62, 0.95):
                x, q = side * w * f, m + (y - m) * f + 0.012
                for e in (-1, 1):
                    tri = [(x + e * 0.005, q - 0.004, z(m) - 0.01), (x + e * 0.005, q + 0.065, z(m) - 0.01), (x + e * 0.005, q - 0.004, z(m) + 0.105)]
                    p.face(tri if e > 0 else tri[::-1], [p.sheet.uv("white", 0.02 * k, t) for k, t in ((0, 0.9), (1, 0.9), (0, 0.1))])
    y = -3.70  # foremast
    tube(p, (0, y, z(y) - 0.01), (0, y, 1.085), 0.024, "white", (8, 4)[level], 0.012, cap=True)
    if level:
        p.box(-0.13, -3.92, 0.13, -3.80, z(-3.86) - 0.01, z(-3.86) + 0.06, "rusty")
        return
    p.bar((-0.09, y, 0.96), (0.09, y, 0.96), 0.014, "white", caps=True)
    p.box(-0.014, y - 0.034, 0.014, y - 0.008, 1.02, 1.05, "lamp", "dark")
    for x in (-0.08, 0.08):
        p.box(x - 0.014, y - 0.012, x + 0.014, y + 0.012, 0.966, 0.99, "lamp", "dark")
    for side in (-1, 1):
        x, q = side * 0.125, -3.86  # windlass, one for each anchor
        p.box(x - 0.085, q - 0.04, x + 0.085, q + 0.045, z(q) - 0.01, z(q) + 0.010, "dark")
        tube(p, (x - 0.080, q, z(q) + 0.045), (x + 0.080, q, z(q) + 0.045), 0.016, "rusty", 6, cap=True)
        tube(p, (x + 0.080, q, z(q) + 0.045), (x - 0.080, q, z(q) + 0.045), 0.0155, "rusty", 6, cap=True)
        for a, r, name in ((-0.050, 0.036, "rusty"), (0.020, 0.030, "rope")):
            tube(p, (x + a, q, z(q) + 0.045), (x + a + 0.034, q, z(q) + 0.045), r, name, 8, cap=True)
            tube(p, (x + a + 0.034, q, z(q) + 0.045), (x + a, q, z(q) + 0.045), r - 0.0005, name, 8, cap=True)
        p.box(x - 0.012, q + 0.012, x + 0.018, q + 0.075, z(q), z(q) + 0.062, "box_green")
        a, v = (x - 0.033, q - 0.034, z(q) + 0.045), -4.03
        b = (x * 0.85, v, z(v) + 0.008)
        p.panel([(c[0] + e, *c[1:]) for c, e in ((b, 0.011), (a, 0.011), (a, -0.011), (b, -0.011))], "chain")
        tube(p, (x * 0.85, v - 0.01, z(v) - 0.01), (x * 0.85, v - 0.01, z(v) + 0.016), 0.020, "dark", 6, cap=True)
        anchor(p, hull, side, -4.02, 0.43)
        for v, turn in ((-3.72, 14), (-4.10, 32)):
            bollards(p, side * (hull.edge(v) - 0.075), v, z(v), side * -turn)
        stair(p, side * 0.40, BREAK + 0.095, z(BREAK + 0.09), BREAK + 0.008, z(BREAK - 0.01), 0.05)
    railing(p, [(-0.52, BREAK - 0.012, z(-3.4)), (0.52, BREAK - 0.012, z(-3.4))], 0.06, 0.21)
    p.box(-0.045, -4.09, 0.045, -4.03, z(-4.06) - 0.01, z(-4.06) + 0.022, "white", "dark")  # store hatch
    tube(p, (0, -4.32, z(-4.3) - 0.01), (0, -4.36, z(-4.3) + 0.20), 0.008, "white", 4)


def anchor(p, hull, side, y, h):
    """Stockless anchor housed in its hawse."""
    x, low = hull.skin(y, h), h - 0.080
    foot = hull.skin(y, low) + 0.016
    tube(p, (side * (x - 0.04), y, h + 0.03), (side * (x + 0.022), y, h + 0.03), 0.032, "dark", 8, cap=True)
    p.bar((side * (x + 0.024), y, h + 0.03), (side * foot, y, low), 0.018, "rusty")
    p.bar((side * foot, y - 0.045, low), (side * foot, y + 0.045, low), 0.026, "rusty", caps=True)
    for way in (-1, 1):
        p.bar((side * foot, y + way * 0.038, low), (side * (foot + 0.018), y + way * 0.050, low + 0.066), 0.024, "rusty", width_b=0.008)


def after_deck(p, hull):
    """Mooring gear at the transom."""
    z = DECK
    for x in (-0.25, 0.25):
        winch(p, x, 3.80, z + 0.004, 180 if x > 0 else 0)
        p.cylinder(x * 0.5, 3.97, z - 0.005, z + 0.026, 0.036, 0.032, 8, "rope", 0.3, cap="rope")
    p.box(-0.075, 3.74, 0.075, 3.84, z - 0.01, z + 0.06, "bulkhead", "deck_green")
    for side in (-1, 1):
        bollards(p, side * 0.22, 4.09, z, 90)
        bollards(p, side * (hull.edge(3.92) - 0.065), 3.92, z, side * 6)
        railing(p, [(side * (hull.edge(3.66) - 0.012), 3.66, z + 0.026), (side * (hull.edge(4.0) - 0.012), 4.0, z + 0.026), (side * (hull.edge(4.185) - 0.012), 4.188, z + 0.026)], 0.062, 0.24)
    w = hull.edge(4.185) - 0.012
    railing(p, [(-w, 4.189, z + 0.026), (w, 4.189, z + 0.026)], 0.062, 0.26)
    tube(p, (0, 4.17, z - 0.004), (0, 4.20, z + 0.24), 0.008, "white", 4)


def sides(p, hull):
    """Rails along the main deck and stowed gangways."""
    for side in (-1, 1):
        path = [(side * (hull.edge(y) - 0.010), y, hull.deck(y) + 0.028) for y in (BREAK + 0.03, -2.6, 0.0, 1.80)]
        railing(p, path, 0.055, 0.50, (1.0,))
        x0, x1 = sorted((side * 0.545, side * 0.572))  # accommodation ladder, stowed on the rail
        y0, y1, z = 2.66, 3.22, DECK + 0.03
        p.box(x0, y0, x1, y1, z - 0.004, z + 0.045, "ladder", "grating")
