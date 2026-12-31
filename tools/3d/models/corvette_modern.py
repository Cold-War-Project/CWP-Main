"""The model corvette_modern, built by tools/3d/warships.py, which also paints its texture."""
from light_fittings import *
from models.arsenal import across, exhaust, flush, side_wall, slab_hatch, wedge_gun
from models.arsenal import drone as wing_drone
from models.carrier_super import box_launcher
from models.cruiser_modern import decoys
from models.destroyer_missile import mirrored_ring, raft_drums, whip
from models.destroyer_modern import boat_recess, cell_block, cut_wall, landing_pad, leaning_house, louvres, on_wall, plate, recess, rigid_boat, roller_door, side_nets

DECK, ROOF, TOP, HEAD = 0.37, 0.65, 0.82, 1.13  # flight deck, roof of the house, roof of the bridge, head of the mast
WET, CHINE = 0.125, 0.165  # underside of the platform where it leaves the middle hull and at its edge
# y on the water; half breadth of the middle hull on the water and under the platform; edge of the platform, its height; edge of the deck
RIBS = ((2.25, 0.150, 0.160, 0.318, CHINE, 0.292), (1.05, 0.155, 0.165, 0.330, CHINE, 0.300), (-0.25, 0.155, 0.165, 0.330, CHINE, 0.300), (-0.85, 0.140, 0.160, 0.212, 0.182, 0.185),
        (-1.15, 0.126, 0.150, 0.203, 0.196, 0.177), (-1.45, 0.108, 0.136, 0.192, 0.212, 0.166), (-1.75, 0.084, 0.110, 0.160, 0.226, 0.137), (-2.03, 0.055, 0.075, 0.112, 0.239, 0.095),
        (-2.28, 0.028, 0.040, 0.062, 0.251, 0.052), (-2.47, 0.008, 0.009, 0.012, 0.260, 0.010))
LINES = (RIBS, tuple(RIBS[i] for i in (0, 1, 2, 3, 5, 7, 8, 9)), tuple(RIBS[i] for i in (0, 2, 3, 5, 7, 9)))
FLOATS = ((1.98, 0.030), (1.70, 0.034), (0.25, 0.034), (-0.12, 0.022), (-0.44, 0.003))  # side hulls: y, half breadth
BAY = (0.02, 0.56)  # boat bays in the sides of the house, from y to y


def build(sheet, level):
    """Littoral combat ship of 1995 to 2046: needle bow, two side hulls under a broad platform, one faceted house from side to side
    with a slit of windows, mast pyramid, wide deck for drones above a stern ramp."""
    p = docks.Part(sheet)
    near, mid = level == 0, level < 2
    trimaran(p, level)

    # House, bridge and mast: the front planes run on without a step from the deck to the roof of the bridge
    ring = mirrored_ring((0.075, -1.04), (0.185, -0.85), (0.300, -0.25), (0.300, 1.05))
    roof, house = leaning_house(p, ring, DECK - 0.004, ROOF, [0.160, 0.120, 0.060, 0.041, 0.030, 0.041, 0.060, 0.120], skip=(3, 4, 5) if mid else ())
    a, b, c = roof[1:4]
    side = tuple(u + (v - u) * 0.72 for u, v in zip(b, c))
    ring = mirrored_ring(a, b, side, (side[0] - 0.01, 0.0))
    top, bridge = leaning_house(p, ring, ROOF, TOP, [0.097, 0.073, 0.036, 0.022, 0.030, 0.022, 0.036, 0.073])
    ring = mirrored_ring((0.035, -0.58), (0.115, -0.47), (0.115, -0.27), (0.055, -0.19))
    head, mast = leaning_house(p, ring, TOP - 0.004, HEAD, [0.150, 0.095, 0.067, 0.055, 0.045, 0.055, 0.067, 0.095], "composite" if mid else "house_plain", dense=2.5)
    y = (head[1][1] + head[4][1]) / 2
    p.cylinder(0, y, HEAD - 0.004, HEAD + 0.020, 0.046, 0.054, (10, 6, 4)[level], "steel", 0.2)
    p.cylinder(0, y, HEAD + 0.020, HEAD + 0.060, 0.054, 0.046, (10, 6, 4)[level], "white", 0.2)
    p.cylinder(0, y, HEAD + 0.060, HEAD + 0.082, 0.046, 0.020 if mid else 0.034, (10, 6, 4)[level], "white", 0.2, cap="white")
    p.bar((0, y, HEAD + 0.075), (0, y, 1.265), 0.020 if mid else 0.026, "steel", width_b=0.013)
    windows(p, level, bridge)
    panels(p, level, house, mast)

    if mid:
        for s in (-1, 1):
            flank(p, level, house[3 if s > 0 else 5], s)
            wedge_gun(p, level, s * 0.190, 0.62, ROOF, 180 - s * 28)
        hangar_wall(p, level, house[4])
        p.cylinder(0, -1.42, DECK - 0.03, DECK + 0.012, 0.158, 0.154, (16, 8)[level], "steel", 0.4, cap="deck")
        box_launcher(p, level, 0, 0.54, pedestal(p, level, 0, 0.54, ROOF, 0.085, 0.045), 180)
        rotor_drone(p, level, 0, 1.70, DECK + (0.014 if near else 0.017), 0, 0.62)
    else:
        p.box(-0.10, 0.44, 0.10, 0.66, ROOF, ROOF + 0.17, "house_plain")
    landing_pad(p, min(level, 1), 1.09, 2.19, 0.298, 0.290, DECK, 1.68, 0.215)
    exhaust(p, level, 0.14, 0.37, 0.105, ROOF)
    cell_block(p, level, -0.17, 0.74, 0.17, 1.00, ROOF, 2)
    if level == 1:
        for s in (-1, 1):
            p.bar((s * 0.205, 0.17, ROOF + 0.035), (s * 0.205, 0.46, ROOF + 0.035), 0.066, "white", caps=True)
            p.box(s * 0.178 - 0.045, 0.045, s * 0.178 + 0.045, 0.125, ROOF - 0.005, ROOF + 0.095, "dark")
            dome(p, 1, s * 0.150, -0.10, TOP - 0.004, 0.038)
            plate(p, house[2 if s > 0 else 6], 0, 0.045, 0.16, 0.17, "composite", 0.010)
            for y, w in ((1.92, 0.16), (0.40, 0.42), (-1.00, 0.16)):
                plate(p, side_wall(p, y - w / 2, y + w / 2, s), 0, 0.050, w, 0.10, "composite", 0.010)
    if near:
        for s in (-1, 1):
            quad_drone(p, s * 0.190, 1.31, DECK + 0.006, 0.105)
        roof_gear(p, bridge, mast, y)
        wall_gear(p, house)
        side_gear(p)
        deck_gear(p)
    return p, {"gun_fore": (0, -1.42, DECK + 0.012), "missile_aft": (0.128, 0.935 - 0.026, ROOF + 0.02)}


# Hull

def rib_rows(rib):
    """Points of one rib on the port side, from the bilge up to the edge of the deck; the stem leans back a little."""
    y, water, haunch, edge, chine, deck = rib
    back = 0.13 * max(0, (-1.2 - y) / 1.27) ** 1.5
    tuck = 0.12 * (y > 2)  # the transom leans
    return [np.array(q) for q in ((water * 0.94, y - 0.43 * tuck, -0.06), (water, y - 0.30 * tuck, 0.07), (haunch, y + 0.1 * back - 0.245 * tuck, WET),
                                  (edge, y + 0.4 * back - 0.205 * tuck, chine), (deck, y + back, DECK))]


def trimaran(p, level):
    """Slender middle hull that widens into a platform, with a side hull under each edge. Sets p.rise, p.edge (edge of the deck,
    port side) and p.side(y, share of the leaning side, out)."""
    uv, flip = p.sheet.uv, np.array((-1, 1, 1))
    marks = ((1, 0), (0.80, 0.62), (0.95, 0.05), (0.62, 0.02))

    def skin(quad, i, strip=None):
        """Plate of row i and its mirror image."""
        strip = strip or ("boot", "side_plain", "side_plain", "side_plain")[i]
        for ring in (quad, [quad[j] * flip for j in (1, 0, 3, 2)]):
            p.face(ring, [uv(strip, -(q[1] + q[0] * (abs(quad[0][1] - quad[1][1]) < 1e-6)) * 0.1226, marks[i][k]) for q, k in zip(ring, (0, 0, 1, 1))])
    ribs = [rib_rows(rib) for rib in LINES[level]]
    for a, b in zip(ribs, ribs[1:]):  # b lies nearer the bow
        for i in range(4):
            under = i == 2 and b[3][1] > -0.9
            skin([b[i], a[i], a[i + 1], b[i + 1]], i, "steel" if under else None)
        q = [b[4] * flip, b[4], a[4], a[4] * flip]
        p.face(q, [uv("deck", v[1] * 0.056, 0.5 + v[0] / 0.75) for v in q])
        u, v = (rib[0] * (0, 1, 1) - (0, 0, 0.16 * min(1, (rib[0][1] + 2.47) / 0.6)) for rib in (a, b))  # keel
        for q in ([v, u, a[0], b[0]], [u, v, b[0] * flip, a[0] * flip]):
            p.face(q, [uv("boot", w[1] * 0.12, t) for w, t in zip(q, (0.95, 0.95, 0.6, 0.6))])
    for rib, way in ((ribs[0], 1), (ribs[-1], -1)):
        for i in range(3 if way > 0 and level < 2 else 4):
            quad = [rib[i], rib[i] * flip, rib[i + 1] * flip, rib[i + 1]]
            p.face(quad if way > 0 else [quad[j] for j in (1, 0, 3, 2)], [uv(("boot", "side_plain")[i > 0], v[0] * 0.12 + 0.3, marks[i][k]) for v, k in zip(quad, (0, 0, 1, 1))])
    a = ribs[0][0]
    p.face([a * (0, 1, 1) - (0, 0, 0.16), a * flip, a], [uv("boot", 0.01 * k, 0.8) for k in range(3)])
    if level < 2:
        stern_gate(p, level, [ribs[0][3], ribs[0][3] * flip, ribs[0][4] * flip, ribs[0][4]])

    hulls = [[np.array((0.285 + k * w * out, y - 0.26 * (z < 0.1) * max(0, -y - 0.12) / 0.32, z)) for out, z in ((0.5, -0.16), (1, 0.07), (1, 0.172)) for k in (1, -1)] for y, w in (FLOATS if level < 2 else FLOATS[::2])]
    for a, b in zip(hulls, hulls[1:]):
        for i, strip, rows in ((0, "boot", (1, 0)), (2, "side_plain", (0.80, 0.55))):
            for quad in ([b[i], a[i], a[i + 2], b[i + 2]], [a[i + 1], b[i + 1], b[i + 3], a[i + 3]]):
                for ring in (quad, [quad[j] * flip for j in (1, 0, 3, 2)]):
                    p.face(ring, [uv(strip, -q[1] * 0.1226, rows[k]) for q, k in zip(ring, (0, 0, 1, 1))])
    a = hulls[0]
    for i, strip in ((0, "boot"), (2, "side_plain")):
        for s in (1, -1):
            quad = [a[i] * (s, 1, 1), a[i + 1] * (s, 1, 1), a[i + 3] * (s, 1, 1), a[i + 2] * (s, 1, 1)]
            p.face(quad if s > 0 else [quad[j] for j in (1, 0, 3, 2)], [uv(strip, 0.01 * k, t) for k, t in ((0, 0.8), (1, 0.8), (1, 0.5), (0, 0.5))])

    p.edge = [tuple(rib[4]) for rib in ribs]
    p.rise = lambda y: 0.0
    fine = [[rib_rows(rib)[k] for rib in RIBS] for k in (3, 4)]

    def spot(y, share, out=0.0):
        low, high = ([float(np.interp(-y, [-q[1] for q in row], [q[i] for q in row])) for i in (0, 2)] for row in fine)
        return np.array((low[0] + (high[0] - low[0]) * share + out, y, low[1] + (high[1] - low[1]) * share))
    p.side = spot


def stern_gate(p, level, wall):
    """Transom under the flight deck: boat on its ramp behind the port opening, closed cargo port to starboard, water jets below."""
    at, hole = on_wall(wall), (-0.275, -0.035, 0.018, 0.158)  # port side is on the left, seen from astern
    hole = tuple(-v for v in hole[1::-1]) + hole[2:] if wall[0][0] < 0 else hole
    cut_wall(p, wall, [hole], "side_plain")
    inside = recess(p, wall, hole, 0.45, back="dark")
    x0, x1, z0, z1 = hole
    x = (x0 + x1) / 2
    q = inside(x, z0, 0.13)
    rigid_boat(p, level, q[0], q[1], q[2] + 0.012, 0.36, 180)
    a, b = at(x, z0 + 0.002, 0), at(x, 0, 0) + (0, 0.105, -0.052)  # ramp, let down
    p.bar(a, b, x1 - x0 - 0.016, "nonskid", 0.012, caps=True)
    if level:
        return
    for u in (x0 + 0.012, x1 - 0.012):
        wire(p, at(u, z1 - 0.01, 0), b + (at(u, 0) - at(x, 0)), 0.012)
    for u in (-0.05, 0.05):  # rollers of the ramp
        way = at(u, 0) - at(0, 0)
        p.bar(a + way + (0, 0, 0.010), b + way + (0, 0, 0.010), 0.014, "yellow")
    for z in (z0 - 0.012, z1):
        plate(p, wall, x, z, x1 - x0 + 0.024, 0.012, "steel", 0.006)
    for u in (x0 - 0.006, x1 + 0.006):
        plate(p, wall, u, z0, 0.012, z1 - z0, "steel", 0.006)
    flush(p, wall, [(-x - 0.105, z0), (-x + 0.105, z0), (-x + 0.105, z1), (-x - 0.105, z1)], "composite", 2)
    plate(p, wall, -x, z0 + 0.004, 0.21, 0.014, "hazard", 0.013)
    for u in (-0.105, -0.036, 0.036, 0.105):  # water jets
        p.at(u, 2.21, 0.050)
        hoops = [[(r * math.cos(t), v, r * math.sin(t)) for t in (math.pi * k / 4 for k in range(8))] for r, v in ((0.031, -0.01), (0.028, 0.050), (0.021, 0.050), (0.019, 0.015))]
        for (c, e), strip in zip(zip(hoops, hoops[1:]), ("steel", "dark", "dark")):
            loft(p, e, c, strip)
        p.face(hoops[3][::-1], [p.sheet.uv("dark", 0.01 * math.cos(k), 0.5 + 0.3 * math.sin(k)) for k in range(8)])
        p.at()


# House

def windows(p, level, walls):
    """Slit of windows wrapped round the bridge, hardly standing out of the walls."""
    uv, at_s = p.sheet.uv, 0.0
    for i in (6, 7, 0, 1, 2) if level < 2 else (7, 0, 1):
        ring = across(walls[i], 0.062, 0.118, -0.002)
        if i in (2, 6):  # ends slanting on the shoulders
            ring[1 if i == 2 else 0] = (ring[1][0] - 0.10, ring[1][1]) if i == 2 else (ring[0][0] + 0.10, ring[0][1])
            ring[2 if i == 2 else 3] = (ring[2][0] - 0.06, ring[2][1]) if i == 2 else (ring[3][0] + 0.06, ring[3][1])
        at = on_wall(walls[i])
        long = (ring[1][0] - ring[0][0]) * 0.60
        p.face([at(*q, 0.007 if level < 2 else 0.012) for q in ring], [uv("bridge", at_s + s, t) for s, t in ((0, 0.62), (long, 0.62), (long, 0.18), (0, 0.18))])
        at_s += long


def panels(p, level, house, mast):
    """Aerials flush with the faces of the mast and with the house."""
    if level == 2:
        return
    for i, k in ((1, 0), (3, 1), (5, 2), (7, 3)):
        flush(p, mast[i], across(mast[i], 0.075, 0.215, 0.018), "array", k, level)
    if level == 0:
        for i, k in ((1, 4), (7, 5)):
            flush(p, house[i], across(house[i], 0.115, 0.255, 0.030), "array", k)
        for i in (2, 6):
            flush(p, house[i], across(house[i], 0.045, 0.235, 0.215), "composite", i)
        flush(p, mast[0], across(mast[0], 0.06, 0.24, 0.010), "composite", 5)
        for i in (1, 3, 5, 7):
            flush(p, mast[i], across(mast[i], 0.245, 0.295, 0.012), "radar", i)


def flank(p, level, wall, s):
    """Side of the house with its boat bay, port one open."""
    a, b = sorted(s * (y - 0.40) for y in BAY)
    hole = (a, b, 0.030, 0.205)
    cut_wall(p, wall, [hole])
    boat_recess(p, level, wall, hole, 0.165, 0.24 if s > 0 else 0.62)
    if level:
        return plate(p, wall, s * 0.40, 0.09, 0.24, 0.11, "grille", 0.008)
    for z in (0.018, 0.205):
        plate(p, wall, (a + b) / 2, z, b - a + 0.024, 0.012, "steel", 0.006)
    for x in (a - 0.006, b + 0.006):
        plate(p, wall, x, 0.030, 0.012, 0.175, "steel", 0.006)
    for x in (0.31, 0.49):  # air intakes
        flush(p, wall, [(s * x - 0.075, 0.105), (s * x + 0.075, 0.105), (s * x + 0.060, 0.215), (s * x - 0.060, 0.215)], "grille", 0, 0, 0.004)
    for x in (-0.50, 0.215):
        door(p, wall, s * x)


def door(p, wall, x):
    """Watertight door level with the wall, a lamp above it."""
    flush(p, wall, [(x - 0.030, 0.022), (x + 0.030, 0.022), (x + 0.030, 0.142), (x - 0.030, 0.142)], "gun")
    plate(p, wall, x, 0.160, 0.026, 0.012, "lamp", 0.008)


def hangar_wall(p, level, wall):
    """After wall: broad door half up with a drone behind it, narrow one shut."""
    holes = [(-0.225, -0.085, 0.010, 0.170), (-0.045, 0.235, 0.010, 0.215)]
    cut_wall(p, wall, holes)
    for hole, down in zip(holes, (1, 0.34)):
        recess(p, wall, hole, 0.05 if down == 1 else 0.36, back="house" if level == 0 else "dark")
        roller_door(p, level, wall, hole, down, 6)
        if level == 0:
            for x in hole[:2]:
                plate(p, wall, x, 0.010, 0.014, hole[3] - 0.010, "steel", 0.007)
            plate(p, wall, (hole[0] + hole[1]) / 2, hole[3], hole[1] - hole[0] + 0.014, 0.014, "hazard", 0.009)
    if level == 0:
        wing_drone(p, 1, -0.095, 1.00, DECK + 0.010, 0, 0.42)
        plate(p, wall, 0.09, 0.245, 0.20, 0.012, "lamp", 0.008)
        plate(p, wall, -0.155, 0.205, 0.10, 0.040, "grille", 0.008)


def pedestal(p, level, x, y, z, r, high):
    p.cylinder(x, y, z - 0.005, z + high, r, r * 0.82, (8, 6)[level], "house_plain", 0.4, cap="deck")
    return z + high


def rotor_drone(p, level, x, y, z, turn, size):
    """Unmanned helicopter with a pointed nose and three blades, on skids, nose to local -y."""
    p.at(x, y, z, turn)

    def at(u, v, w):
        return u * size, v * size, w * size
    if level:
        p.bar(at(0, 0.10, 0.13), at(0, -0.34, 0.09), 0.13 * size, "white", 0.13 * size, width_b=0.04 * size, caps=True)
        p.bar(at(0, 0.09, 0.15), at(0, 0.48, 0.17), 0.05 * size, "white")
        blade(p, [at(-0.38, -0.08, 0.26), at(0.38, 0.0, 0.26), at(0.38, 0.05, 0.26), at(-0.38, -0.03, 0.26)], "dark")
        return p.at()
    hoops = [[at(a * w, v, h) for a, h in ((1, low), (1, top), (0.45, roof), (-0.45, roof), (-1, top), (-1, low))]
             for v, w, low, top, roof in ((0.17, 0.030, 0.125, 0.165, 0.185), (0.06, 0.072, 0.060, 0.150, 0.215), (-0.13, 0.076, 0.050, 0.130, 0.190), (-0.29, 0.046, 0.055, 0.100, 0.125), (-0.36, 0.014, 0.070, 0.088, 0.095))]
    for i, (a, b) in enumerate(zip(hoops, hoops[1:])):
        loft(p, a, b, "jet" if i else "steel", (0.7, 0.2))
    p.face(hoops[-1], [p.sheet.uv("dark", 0.01 * k, 0.5) for k in range(6)])
    p.face(hoops[0][::-1], [p.sheet.uv("dark", 0.01 * k, 0.5) for k in range(6)])
    p.bar(at(0, 0.15, 0.155), at(0, 0.50, 0.175), 0.045 * size, "jet", width_b=0.022 * size, caps=True)
    blade(p, [at(0, 0.43, 0.12), at(0, 0.50, 0.12), at(0, 0.55, 0.28), at(0, 0.50, 0.28)], "orange")
    thin(p, [at(0.02, 0.44, 0.19), at(0.02, 0.45, 0.18), at(0.02, 0.56, 0.23), at(0.02, 0.55, 0.24)], "dark")
    p.bar(at(0, -0.02, 0.20), at(0, -0.02, 0.275), 0.034 * size, "dark")
    for k in range(3):
        c, e = math.cos(2.1 * k + 0.5), math.sin(2.1 * k + 0.5)
        blade(p, [at(c * u - e * w, -0.02 + e * u + c * w, 0.268) for u, w in ((0, -0.014), (0.40, -0.016), (0.40, 0.016), (0, 0.014))], "dark")
    p.bar(at(0, -0.24, 0.055), at(0, -0.24, 0.015), 0.045 * size, "glass", caps=True)  # camera
    for s in (-1, 1):
        p.bar(at(s * 0.095, 0.14, 0.012), at(s * 0.095, -0.24, 0.012), 0.022 * size, "dark")
        for v in (0.06, -0.14):
            p.bar(at(s * 0.060, v, 0.080), at(s * 0.095, v, 0.012), 0.020 * size, "dark")
    p.at()


def quad_drone(p, x, y, z, half):
    """Small freight drone with four rotors, on z; half is the distance of the rotors from its middle along x and y."""
    half *= 0.55
    p.box(x - 0.022, y - 0.036, x + 0.022, y + 0.036, z + 0.014, z + 0.042, "white", "composite")
    for s in (-1, 1):
        p.bar((x + s * half, y - s * half, z + 0.044), (x - s * half, y + s * half, z + 0.0442), 0.014, "dark")
        p.bar((x + s * 0.026, y - 0.040, z + 0.006), (x + s * 0.026, y + 0.040, z + 0.006), 0.012, "dark")
        p.bar((x + s * 0.026, y, z + 0.006), (x + s * 0.016, y, z + 0.018), 0.012, "dark")
    for k in range(4):
        u, v = x + half * (1, -1, -1, 1)[k], y + half * (1, 1, -1, -1)[k]
        ring = [(u + 0.034 * math.cos(math.pi * i / 4), v + 0.034 * math.sin(math.pi * i / 4), z + 0.056) for i in range(8)]
        p.bar((u, v, z + 0.040), (u, v, z + 0.055), 0.014, "orange")
        for way in (1, -1):
            p.face([(*q[:2], q[2] - 0.001 * (way < 0)) for q in ring[::way]], [p.sheet.uv("grille", 0.004 * i, 0.5) for i in range(8)])


# Gear

def roof_gear(p, bridge, mast, y):
    """Sights, satellite domes, navigation radar, whips, decoys, rafts, hatches."""
    for s in (-1, 1):
        dome(p, 1, s * 0.145, -0.44, TOP - 0.004, 0.030)
        dome(p, 1, s * 0.150, -0.10, TOP - 0.004, 0.038)
        whip(p, s * 0.175, -0.20, TOP, 0.34, (s * 0.06, 0.05))
        decoys(p, s * 0.178, 0.085, ROOF, s * 65)
        raft_drums(p, s * 0.205, 0.245, ROOF, s, 2)
        slab_hatch(p, s * 0.105, -0.06, TOP, 0.030, 0.035)
        z = HEAD - 0.055
        p.bar((s * 0.030, y - 0.010, z), (s * 0.125, y + 0.015, z + 0.012), 0.024, "composite", 0.018, width_b=0.014, caps=True)  # short yard
        p.cylinder(s * 0.118, y + 0.013, z + 0.015, z + 0.055, 0.013, 0.010, 6, "white", 0.1, cap="white")
        line(p, (s * 0.245, 0.72), (s * 0.243, 1.00), ROOF + 0.005, 0.012, "yellow")
        louvres(p, bridge[3 if s > 0 else 5], 0, 0.045, 0.16, 0.070, 1)
    p.box(-0.030, -0.690, 0.030, -0.630, TOP - 0.004, TOP + 0.022, "gun", "steel")  # navigation radar
    p.bar((0, -0.660, TOP + 0.02), (0, -0.660, TOP + 0.045), 0.022, "dark")
    p.bar((-0.085, -0.655, TOP + 0.056), (0.085, -0.665, TOP + 0.056), 0.022, "white", 0.024, caps=True)
    door(p, bridge[4], -0.08)
    plate(p, bridge[4], 0.06, 0.02, 0.045, 0.135, "mast", 0.007)
    p.box(-0.035, 0.050, 0.035, 0.105, ROOF - 0.004, ROOF + 0.035, "gun", "steel")


def wall_gear(p, house):
    """Seam and door on the front of the house."""
    flush(p, house[0], across(house[0], 0.040, 0.200, 0.022), "composite", 3)
    for i, s in ((2, 1), (6, -1)):
        door(p, house[i], s * 0.215)


def side_gear(p):
    """Doors, overflows and marks in the plating; anchor pocket."""
    for s in (-1, 1):
        for y, w, z0, z1, strip in ((1.92, 0.16, 0.06, 0.15, "composite"), (1.20, 0.10, 0.05, 0.165, "gun"), (0.40, 0.42, 0.05, 0.16, "composite"), (-0.13, 0.10, 0.05, 0.165, "gun"),
                                    (-1.00, 0.16, 0.045, 0.125, "composite"), (-1.95, 0.13, 0.045, 0.095, "composite")):
            wall = side_wall(p, y - w * 0.55, y + w * 0.55, s)
            flush(p, wall, [(-w / 2, z0), (w / 2, z0), (w / 2, z1), (-w / 2, z1)], strip, 1, 0, 0.005)
        for y in (1.60, 0.90, -0.02, -1.30):
            plate(p, side_wall(p, y - 0.06, y + 0.06, s), 0, 0.018, 0.055, 0.015, "dark", 0.006)
        for y in (2.12, -2.12):
            wall = side_wall(p, y - 0.04, y + 0.04, s)
            for z in (0.02, 0.055, 0.09):
                plate(p, wall, 0, z, 0.026, 0.012, "white", 0.007)
        wall = side_wall(p, -1.80, -1.62, s)
        flush(p, wall, [(-0.050, 0.030), (0.050, 0.030), (0.038, 0.120), (-0.038, 0.120)], "dark", 0, 0, 0.008)
        at = on_wall(wall)
        for a, b in (((0, 0.115), (0, 0.045)), ((-0.036, 0.060), (0, 0.040)), ((0, 0.040), (0.036, 0.060))):
            p.bar(at(*a, 0.016), at(*b, 0.016), 0.017, "steel")


def deck_gear(p):
    """Nets, rails lying flat, sunk bollards, hatches, lights, marks."""
    def rim(y):
        return float(np.interp(-y, [-q[1] for q in p.edge], [q[0] for q in p.edge]))
    for s in (-1, 1):
        side_nets(p, 1.12, 2.16, s, 5, 0.028)
        ys = (-1.08, -1.38, -1.68, -1.98)
        for a, b in zip(ys, ys[1:]):  # folded rails
            a, b = a - 0.015, b + 0.015
            for w in (0.010, 0.040):
                line(p, (s * (rim(a) - w), a), (s * (rim(b) - w), b), DECK + 0.014, 0.012, "steel")
            for t in (0, 0.5, 1):
                y = a + (b - a) * t
                line(p, (s * (rim(y) - 0.006), y), (s * (rim(y) - 0.050), y), DECK + 0.017, 0.013, "steel")
        for y in (-2.03, 2.215):
            x = s * (rim(y) - (0.040 if y < 0 else 0.055))
            p.box(x - 0.022, y - 0.028 * (1 + (y < 0)), x + 0.022, y + 0.018 * (1 + (y < 0)), DECK - 0.005, DECK + 0.007, "steel")
            for v in (-0.030, 0.012) if y < 0 else (-0.005,):
                p.cylinder(x, y + v, DECK + 0.006, DECK + 0.026, 0.011, 0.015, 6, "dark", 0.1, cap="steel")
        slab_hatch(p, s * 0.075, -1.70, DECK, 0.026, 0.040)
        for k in range(4):
            y = 1.20 + 0.30 * k
            p.box(s * (rim(y) - 0.010) - 0.007, y - 0.012, s * (rim(y) - 0.010) + 0.007, y + 0.012, DECK - 0.004, DECK + 0.013, "lamp")
        line(p, (s * 0.135, 1.42), (s * 0.245, 1.42), DECK + 0.014, 0.016, "yellow")  # parking places
        line(p, (s * 0.245, 1.20), (s * 0.245, 1.42), DECK + 0.015, 0.016, "yellow")
    ring = [(0.196 * math.cos(math.pi * k / 10), -1.42 + 0.196 * math.sin(math.pi * k / 10)) for k in range(20)]
    for k in range(20):  # swept circle of the gun
        a, b = ring[k], ring[(k + 1) % 20]
        if max(abs(a[0]), abs(b[0])) < 0.13:
            line(p, a, b, DECK + 0.007, 0.012, "yellow")
    slab_hatch(p, 0, -1.90, DECK, 0.032, 0.050, "composite")
    slab_hatch(p, 0, -2.14, DECK, 0.022, 0.035)
    p.bar((0, -2.30, DECK + 0.010), (0, -2.19, DECK + 0.012), 0.014, "steel")  # jackstaff laid down
