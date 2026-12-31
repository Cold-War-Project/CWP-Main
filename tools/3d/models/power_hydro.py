"""The model power_hydro, built by tools/3d/factories.py, which also paints its texture."""
from models.factory_light import *

# The rock is a horseshoe round the lake, open to the front. Each station, from the left tip round the back to the right
# tip, gives the foot outside, the outer and inner edge of the ridge, and the foot inside (under water behind the dam).
ROCK = (
    ((-0.800, -0.500, -0.12), (-0.745, -0.440, 0.030), (-0.700, -0.430, 0.030), (-0.640, -0.420, -0.12)),
    ((-0.925, -0.270, -0.12), (-0.800, -0.250, 0.250), (-0.720, -0.240, 0.230), (-0.560, -0.270, -0.12)),
    ((-0.950, -0.030, -0.12), (-0.830, -0.010, 0.450), (-0.720, -0.020, 0.430), (-0.515, -0.060, -0.12)),
    ((-0.945, 0.130, -0.12), (-0.830, 0.130, 0.540), (-0.690, 0.110, 0.515), (-0.500, 0.120, -0.12)),
    ((-0.945, 0.260, -0.12), (-0.820, 0.250, 0.610), (-0.720, 0.250, 0.590), (-0.600, 0.215, 0.340)),
    ((-0.940, 0.520, -0.12), (-0.800, 0.490, 0.640), (-0.700, 0.470, 0.610), (-0.560, 0.460, 0.360)),
    ((-0.850, 0.830, -0.12), (-0.690, 0.730, 0.560), (-0.620, 0.670, 0.530), (-0.480, 0.600, 0.360)),
    ((-0.480, 0.945, -0.12), (-0.400, 0.840, 0.480), (-0.360, 0.770, 0.470), (-0.300, 0.680, 0.360)),
    ((0.050, 0.950, -0.12), (0.040, 0.850, 0.462), (0.040, 0.780, 0.462), (0.030, 0.690, 0.360)),
    ((0.520, 0.940, -0.12), (0.430, 0.830, 0.500), (0.390, 0.760, 0.490), (0.320, 0.670, 0.360)),
    ((0.860, 0.820, -0.12), (0.700, 0.720, 0.620), (0.620, 0.660, 0.590), (0.490, 0.590, 0.360)),
    ((0.945, 0.500, -0.12), (0.810, 0.480, 0.720), (0.710, 0.460, 0.680), (0.570, 0.450, 0.360)),
    ((0.945, 0.270, -0.12), (0.820, 0.270, 0.620), (0.730, 0.260, 0.580), (0.600, 0.215, 0.340)),
    ((0.945, 0.130, -0.12), (0.800, 0.190, 0.500), (0.690, 0.090, 0.500), (0.500, 0.120, -0.12)),
    ((0.945, -0.080, -0.12), (0.800, -0.080, 0.400), (0.715, -0.080, 0.400), (0.545, -0.080, -0.12)),
    ((0.945, -0.350, -0.12), (0.835, -0.350, 0.255), (0.750, -0.350, 0.255), (0.610, -0.350, -0.12)),
    ((0.945, -0.620, -0.12), (0.865, -0.620, 0.115), (0.780, -0.620, 0.115), (0.690, -0.620, -0.12)),
    ((0.945, -0.900, -0.12), (0.885, -0.900, 0.008), (0.800, -0.900, 0.008), (0.760, -0.900, -0.12)),
)
CLIMB = 13  # from this station on the ridge carries the road up to the crest
WET, LOW = 0.430, 0.012  # level of the lake and of the river
CREST, BACK, FRONT = 0.500, 0.220, 0.095  # height of the dam's crest, y of its edges
KNEE, SLOPE = 0.420, 0.62  # the downstream face leans out below this height
END = 0.700  # the dam runs into the rock on both sides
SPILL = (0.075, 0.495)  # x of the spillway's training walls
HALL = (-0.500, -0.380, 0.000, -0.170, 0.190)  # powerhouse: x0, y0, x1, y1, roof
BAY = -0.375  # left of it is the erection bay, right of it are the turbines
MAINS = (-0.315, -0.225, -0.135, -0.045)  # x of the penstocks
RIVER = ((-0.150, 0.075, 0.495), (-0.380, 0.000, 0.535), (-0.520, 0.000, 0.560), (-0.680, 0.090, 0.540), (-0.945, 0.130, 0.560))  # y, x0, x1
YARD = (-0.440, -0.790, 0.030, -0.560)
MASTS = ((-0.660, -0.660, 0.000, 0.330), (-0.765, 0.420, 0.590, 0.300))  # x, y, foot, height

STONE = ("concrete", 0.3, 0.02, (0.15, 0.75))
ROAD = ("cars", 0.35, 0.10, (0.71, 0.79))
STEEL = ("accent", 0.04, 0.01, (0.35, 0.9))
DULL = ("hangar", 0.008, 0.001, (0.2, 0.7))  # dark bar of the sliding doors: rods and lattice
YELLOW = ("dock", 40 / 1024, 600 / 1024, slat(12))
RED = ("lorry", 0.012, 0.607, (0.12, 0.70))
STILL = ("white", 0.010, 0.305, (0.58, 0.66))  # a corner of a dark pane, so that no reflection repeats across the water
FALL = ("lorry", 0.11, 0.005, (0.10, 0.80))  # ribs of a pale trailer: threads of falling water
FOAM = ("white", 0.08, 0.140, (0.80, 0.94))
PANES = (0.06, 0.94)
GAP = tuple((q + 0.5 - 1) / 66 for q in (48.9, 49.1))  # the shadow between two slats of a shutter: its darkest plain colour
WOOD = ("dock", 0.03, 900 / 1024, GAP)  # dark green
HEATH = ("dock", 0.03, 600 / 1024, GAP)  # brown like the game's own grass, and unlit at night


# ---------------------------------------------------------------- pieces

def bar(p, a, b, w=0.007, skin=DULL):
    """Thin rod in one plain colour. 6 triangles."""
    n = len(p.uvs)
    pipe(p, (a, b), w * 0.6, 3, skin[0])
    for k in range(n, len(p.uvs)):
        p.uvs[k] = p.sheet.uv(skin[0], skin[2] + skin[1] * (k % 4 in (1, 2)), skin[3][k % 4 < 2])


def handrail(p, a, b, posts=3, high=0.026):
    """6 triangles and 6 a post."""
    a, b = np.array(a, float), np.array(b, float)
    up = np.array((0, 0, high))
    bar(p, a + up, b + up, 0.006, YELLOW)
    for k in range(posts):
        q = a + (b - a) * (k + 0.5) / posts
        bar(p, q, q + up, 0.006, YELLOW)


def extrude(p, x0, x1, line, skin, ends=None):
    """Bent sheet between x0 and x1 through (y, z) points, listed from the front foot upwards, seen from the front and above.
    ends: skin for the sides, which are closed straight down from the line."""
    for (y0, z0), (y1, z1) in zip(line, line[1:]):
        skinned(p, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], skin)
    if ends:
        for (y0, z0), (y1, z1) in zip(line, line[1:]):
            if y0 != y1:
                skinned(p, [(x1, y0, DEEP), (x1, y1, DEEP), (x1, y1, z1), (x1, y0, z0)], ends)
                skinned(p, [(x0, y1, DEEP), (x0, y0, DEEP), (x0, y0, z0), (x0, y1, z1)], ends)


def face_y(z):
    """y of the downstream face of the dam at a height."""
    return FRONT - max(KNEE - z, 0) * SLOPE


def fir(p, x, y, z, size=0.05, k=0):
    """Conifer: two cones, one at levels 1 and 2. 15 triangles, 4 at level 1."""
    skin = WOOD
    if p.level:
        return lathe(p, x, y, [(size * 0.52, z - 0.02), (0, z + size * 2.2)], 4, *skin, turn=k)
    lathe(p, x, y, [(size * 0.52, z + size * 0.1), (size * 0.26, z + size * 1.0)], 5, *skin, turn=k)
    lathe(p, x, y, [(size * 0.40, z + size * 0.9), (0, z + size * 2.3)], 5, *skin, turn=k + 0.6)


# ---------------------------------------------------------------- rock and water

def ridge(level=1):
    """ROCK with a ledge half way up the outside: stations of six points each, four at level 2."""
    rows = []
    for i, (a, b, c, d) in enumerate(ROCK):
        a, b, c, d = (np.array(q, float) for q in (a, b, c, d))
        if level == 2:
            rows.append([a, b, c, d])
            continue
        f = 0.42 + 0.20 * ((i * 5) % 7) / 7  # the ledge climbs and falls from station to station
        m = a + (b - a) * (f * 0.35, f * 0.35, f)
        n = a + (b - a) * (f * 0.35 + 0.42, f * 0.35 + 0.42, f + 0.05)
        rows.append([a, m, n, b, c, d])
    return np.array(rows)


def rock(p):
    """The horseshoe: bare stone where it is steep, grass where it is not, a road on the right-hand ridge."""
    L, grid, rng = p.level, ridge(p.level), np.random.default_rng(5)
    top = grid.shape[1] - 4  # row of the outer edge of the ridge
    if L < 2:  # halve every field and shake the new corners; at level 1 along the ridge only
        n, m = grid.shape[:2]
        fine = np.zeros((2 * n - 1, 2 * m - 1, 3))
        fine[::2, ::2] = grid
        fine[1::2, ::2] = (grid[:-1] + grid[1:]) / 2
        fine[:, 1::2] = (fine[:, :-1:2] + fine[:, 2::2]) / 2
        shake = rng.uniform(-1, 1, fine.shape) * (0.024, 0.024, 0.030)
        shake[::2, ::2] = 0
        shake[:, 0] = shake[:, -1] = 0  # feet stay inside the plot
        shake[2 * CLIMB - 1:, 2 * top + 2:] = 0  # the road stays even
        shake[4:10, 2 * top + 2:] = shake[2 * CLIMB - 4:, 2 * top + 4:] = 0  # and the rock meets the dam as drawn
        fine += shake
        fine[..., :2] = np.clip(fine[..., :2], -0.95, 0.95)
        grid = fine if L == 0 else fine[:, ::2]
    long, step = (2, 2, 1)[L], (2, 1, 1)[L]  # fields to a station, fields to a row
    ridge_ = (top + 1) if L < 2 else 1
    for i in range(len(grid) - 1):
        for j in range(grid.shape[1] - 1):
            q = [grid[i + 1, j], grid[i, j], grid[i, j + 1], grid[i + 1, j + 1]]
            level = np.cross(q[2] - q[0], q[3] - q[1])
            level = level[2] / np.linalg.norm(level)
            if i >= CLIMB * long and j // step == ridge_:
                skin = ROAD
            elif level > 0.60:
                skin = HEATH if (i // long + j) % 3 == 0 else WOOD
            else:  # the parts of the felt without laps and patches
                skin = ("roof", 0.075, (0.010, 0.390, 0.515, 0.030, 0.405)[(i * 2 + j * 3) % 5], (0.06, 0.94) if (i + j) % 2 else (0.94, 0.06))
            skinned(p, q, skin)
    for tip, way in ((grid[0], 1), (grid[-1], -1)):  # close both tips
        a, b, c, d = tip[0], tip[ridge_ * step], tip[(ridge_ + 1) * step], tip[-1]
        skinned(p, [a, d, c, b][::way], ("roof", 0.075, 0.01, (0.1, 0.9)))


def woods(p):
    """Firs in clumps on the grass of the ridge."""
    grid, rng = ridge(), np.random.default_rng(11)
    spots = [(i + rng.uniform(0.1, 0.9), rng.uniform(0.1, 0.9), rng.uniform(0.036, 0.056)) for i in (5, 9, 10, 4, 6, 1, 11, 9, 5, 10, 2, 6, 8, 1, 10, 5, 11, 7, 9, 6, 1, 2)]
    for k, (f, g, size) in enumerate(spots[:(17, 11, 4)[p.level]]):
        i, f = int(f), f % 1
        if i == 5 and f < 0.25:
            f += 0.4  # not into the pylon
        a, b = (grid[i, j] * (1 - f) + grid[i + 1, j] * f for j in (3, 4))
        x, y, z = a + (b - a) * g
        fir(p, x, y, z - 0.012, size * (1.0 + 0.25 * p.level), k)
    for k in range((12, 8, 0)[p.level]):  # and on the ledge
        f = 1.4 + 11.2 * (k + rng.uniform(0.1, 0.9)) / (12, 8)[p.level]
        i, f = int(f), f % 1
        a, b = (grid[i, j] * (1 - f) + grid[i + 1, j] * f for j in (1, 2))
        x, y, z = a + (b - a) * 0.55
        fir(p, x, y, z - 0.015, rng.uniform(0.032, 0.050), k)


def lake(p):
    """Still water behind the dam, a boom before the spillway."""
    if p.level == 2:
        shore = ((-0.70, 0.21), (0.70, 0.21), (0.64, 0.57), (0.42, 0.75), (-0.42, 0.77), (-0.66, 0.58))
        return p.face([(x, y, WET) for x, y in shore], [p.sheet.uv(STILL[0], STILL[2] + 0.005 * x, 0.62) for x, _ in shore])
    xs, ys = (-0.72, -0.24, 0.24, 0.72), (0.21, 0.50, 0.80)
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            if c > 0.4:  # the far corners lie under the rock
                a, b = max(a, -0.60), min(b, 0.60)
                d = 0.765
            skinned(p, [(a, c, WET), (b, c, WET), (b, d, WET), (a, d, WET)], STILL)
    if p.level == 0:
        for k in range(10):
            a = math.pi * (k + 0.5) / 10
            x, y = 0.285 - 0.235 * math.cos(a), 0.225 + 0.115 * math.sin(a)
            crate(p, -0.011, -0.004, 0.011, 0.004, WET - 0.004, WET + 0.008, RED, RED, at=stand(x, y, math.degrees(math.pi / 2 - a)))


def river(p):
    """Pool below the spillway, tailrace of the turbines, river to the front edge between stone banks."""
    L = p.level
    for (y0, a0, b0), (y1, a1, b1) in zip(RIVER, RIVER[1:]):
        skinned(p, [(a1, y1, LOW), (b1, y1, LOW), (b0, y0, LOW), (a0, y0, LOW)], STILL)
    skinned(p, [(BAY, -0.520, LOW), (0.0, -0.520, LOW), (0.0, HALL[1], LOW), (BAY, HALL[1], LOW)], STILL)
    # Banks: a stone kerb by the water that slopes away on the land side.
    left = [(BAY, -0.380), (BAY, -0.520), (0.000, -0.520), (0.090, -0.680), (0.130, -0.945)]
    right = [(0.560, -0.945), (0.540, -0.680), (0.560, -0.520), (0.535, -0.380), (0.495, -0.150)]
    for line, wide in ((left, 0.034), (right, 0.050)):
        for a, b in zip(line, line[1:]):
            c, d = beside(a, b, wide * 0.45)
            e, f = beside(a, b, wide)
            if L < 2:
                upright(p, b, a, -0.02, 0.034, ("roof", 0.08, 0.02, (0.2, 0.6)))
            for (u, v, z0), (w, x, z1) in (((e, f, -0.03), (c, d, 0.036)), ((c, d, 0.036), (a, b, 0.034)))[:2 if L < 2 else 1]:
                skinned(p, [(*u, z0), (*v, z0), (*x, z1), (*w, z1)], ("roof", 0.12, 0.27, (0.1, 0.5)))
    crate(p, 0.110, -0.950, 0.580, -0.935, -0.06, 0.018, STONE, STONE)
    # White water: the foot of the fall, and threads that thin out downstream.
    z = LOW + 0.006
    for k in range((6, 3, 1)[L]):
        a, w = SPILL[0] + 0.012, (SPILL[1] - SPILL[0] - 0.024) / (6, 3, 1)[L]
        a, y, thin = a + w * k, -0.400 - 0.075 * ((k * 2) % 3), w * 0.32
        skinned(p, [(a, -0.310, z), (a + w, -0.310, z), (a + w, -0.200, z), (a, -0.200, z)], FALL)
        skinned(p, [(a + thin, y, z), (a + w - thin, y, z), (a + w, -0.310, z), (a, -0.310, z)], FALL)
    if L == 0:  # boulders on the banks
        rng = np.random.default_rng(8)
        for k, (x, y, s) in enumerate(((0.600, -0.300, 0.030), (0.575, -0.235, 0.020), (0.625, -0.480, 0.024), (0.610, -0.650, 0.032), (0.655, -0.700, 0.018),
                                       (0.075, -0.560, 0.018), (0.470, -0.600, 0.022), (0.420, -0.745, 0.017), (-0.600, -0.470, 0.026), (-0.560, -0.400, 0.018))):
            lathe(p, x, y, [(s, -0.02), (s * 0.8, s * rng.uniform(0.6, 0.9)), (0, s * rng.uniform(0.9, 1.2))], 5, "roof", 0.08, 0.39 + 0.004 * k, (0.1, 0.8), turn=k * 1.3)
    if L < 2:  # the roller where the fall dives in
        rng, n = np.random.default_rng(3), (9, 4)[L]
        rows = [[(SPILL[0] + 0.012 + (SPILL[1] - SPILL[0] - 0.024) * k / n, y + rng.uniform(-0.012, 0.012), z * rng.uniform(0.7, 1.25)) for k in range(n + 1)]
                for y, z in ((-0.300, 0.014), (-0.262, 0.040), (-0.222, 0.050), (-0.185, 0.030))]
        for low, high in zip(rows, rows[1:]):
            for k in range(n):
                skinned(p, [low[k], low[k + 1], high[k + 1], high[k]], (FOAM[0], 0.05, 0.130 + 0.010 * (k % 5), FOAM[3]))


# ---------------------------------------------------------------- the dam

def dam(p):
    """Gravity dam: straight crest with parapets, leaning face in blocks, piers and gates of the spillway."""
    L, (s0, s1) = p.level, SPILL
    toe = (face_y(DEEP), DEEP)
    line = [toe, (FRONT, KNEE), (FRONT, CREST)]
    for x0, x1, n in ((-END, s0, 5), (s1, END, 1)):
        for k in range(n if L == 0 else 1):  # a block to each construction joint
            a, b = x0 + (x1 - x0) * k / (n if L == 0 else 1), x0 + (x1 - x0) * (k + 1) / (n if L == 0 else 1)
            for (y0, z0), (y1, z1), rows in ((line[0], line[1], (0.12, 1.0)), (line[1], line[2], (0.0, 0.25))):
                p.quad([(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)], "concrete", 0.24 if L == 0 else (b - a) * 1.5, 0.255 * k + 0.005, rows)
            if k:
                y, z = face_y(0), 0
                skinned(p, [(a - 0.004, y - 0.0015, z), (a + 0.004, y - 0.0015, z), (a + 0.004, FRONT - 0.0015, KNEE), (a - 0.004, FRONT - 0.0015, KNEE)], ("roof", 0.01, 0.05, (0.3, 0.6)))
        upright(p, (x1, BACK), (x0, BACK), WET - 0.03, CREST, "concrete")
    # Crest road from rock to rock, over the spillway as a bridge.
    if L == 0:
        crate(p, s0, FRONT + 0.005, s1, BACK, CREST - 0.016, CREST, "concrete", under="concrete", skip="lr")
    elif L == 1:
        crate(p, s0, FRONT + 0.005, s1, BACK, CREST - 0.016, CREST, "concrete", skip="lr")
    skinned(p, [(-END, FRONT, CREST), (END, FRONT, CREST), (END, BACK, CREST), (-END, BACK, CREST)], ("roof", 1.1, 0.02, (0.55, 0.95)))
    if L < 2:
        for y in (FRONT - 0.004, BACK - 0.006):
            crate(p, -0.690, y, 0.690, y + 0.010, CREST - 0.012, CREST + 0.020, ("concrete", 2.0, 0.02, (0.0, 0.45)), STONE, "lr")
    if L == 0:
        for y in (0.127, 0.187):  # rails of the gantry crane
            crate(p, -0.640, y - 0.002, 0.640, y + 0.002, CREST, CREST + 0.003, DULL, DULL, "lr")
        for k in range(7):  # lamps
            x = -0.60 + 0.2 * k
            bar(p, (x, FRONT - 0.002, CREST), (x, FRONT - 0.002, CREST + 0.070), 0.006)
            crate(p, x - 0.005, FRONT - 0.006, x + 0.005, FRONT + 0.016, CREST + 0.068, CREST + 0.074, ("docks", 0.01, 692 / 1024, (0.07, 0.12)), DULL)


def spillway(p):
    """Three gates between piers, white water down a curved face between training walls."""
    L, (s0, s1) = p.level, SPILL
    chute = [(-0.250, LOW + 0.014), (-0.185, 0.032), (-0.115, 0.100), (-0.020, 0.245), (0.050, 0.350), (0.105, 0.405), (0.215, WET - 0.004)]
    chute = chute if L == 0 else chute[::2]
    way, long = [0.0], 0
    for a, b in zip(chute, chute[1:]):
        way.append(way[-1] + math.dist(a, b))
    bays_ = [s0 + (s1 - s0) * k / 3 for k in range(4)]
    for k in range(3 if L < 2 else 1):
        a, b = (bays_[k], bays_[k + 1]) if L < 2 else (s0, s1)
        for (q, r), (u, v) in zip(zip(chute, chute[1:]), zip(way, way[1:])):
            t0, t1 = (0.80 - 0.70 * w / way[-1] for w in (u, v))
            p.quad([(a, *q), (b, *q), (b, *r), (a, *r)], "lorry", 0.10 if k != 1 else -0.10, 0.008 if k != 1 else 0.112, (t1, t0))
    for x in bays_[1:3] if L < 2 else ():  # low walls that part the three falls
        extrude(p, x - 0.006, x + 0.006, [(-0.170, DEEP), (-0.170, 0.075), (0.045, 0.375)], STONE, STONE)
    for x in (s0, s1):  # training walls
        w = 0.011
        low = [(-0.330, DEEP), (-0.330, 0.075), (-0.180, 0.085), (FRONT - 0.022, 0.430), (FRONT + 0.01, 0.445)]
        extrude(p, x - w, x + w, low, "concrete", STONE)
    for k, x in enumerate(bays_):  # piers with round noses downstream
        w = 0.013
        if L == 2 and k in (0, 3):
            continue
        crate(p, x - w, 0.045, x + w, BACK + 0.035, 0.330, CREST - 0.016 if L == 0 else CREST, STONE, STONE)
        if L < 2:
            crate(p, x - w * 0.8, 0.050, x + w * 0.8, FRONT - 0.006, CREST - 0.02, CREST + 0.050, STONE, STEEL)  # winch houses
    for a, b in zip(bays_, bays_[1:]):  # gates, half open
        a, b = a + 0.013, b - 0.013
        gate = [(0.068, 0.420), (0.056, 0.450), (0.060, 0.482)] if L == 0 else [(0.062, 0.420), (0.060, 0.482)]
        extrude(p, a, b, gate, RED)
        if L == 0:
            extrude(p, b, a, [(y + 0.0005, z) for y, z in gate], DULL)
            for z in (0.436, 0.466):
                crate(p, a, 0.050, b, 0.060, z - 0.003, z + 0.003, RED, RED, "blr")
    if L == 0:
        handrail(p, (s0 + 0.01, -0.325, 0.076), (s0 + 0.01, -0.185, 0.086), 2)
        for k in range(5):  # teeth that break the water
            x = 0.125 + 0.080 * k
            crate(p, x - 0.014, -0.372, x + 0.014, -0.350, -0.02, 0.036, STONE, STONE)


def intakes(p):
    """Gate towers over the penstocks, a round tower out in the lake, the gantry crane on the crest."""
    L = p.level
    for x in (-0.270, -0.090):
        x0, x1, y0, y1, top = x - 0.062, x + 0.062, BACK - 0.004, BACK + 0.080, 0.610
        crate(p, x0, y0, x1, y1, WET - 0.04, top - 0.055 if L < 2 else top, "concrete", "roof" if L == 2 else None)
        if L < 2:
            glass = ("white", 0.25, 0.25 if x < -0.2 else 0.5, (0.22, 0.78))
            crate(p, x0, y0, x1, y1, top - 0.055, top, STONE, f=glass, b=glass)
        if L < 2:
            parapet(p, x0 - 0.006, y0 - 0.006, x1 + 0.006, y1 + 0.006, top, 0.012, 0.010)
        if L == 0:
            upright(p, (x - 0.020, y0 - 0.002), (x + 0.020, y0 - 0.002), CREST, CREST + 0.050, cell("docks", 7, 8))
            crate(p, x - 0.020, y0 + 0.030, x + 0.020, y0 + 0.060, top, top + 0.022, cell("machines", 5, 16), cell("machines", 1, 16))
            for s in (-0.03, 0.03):  # trash racks
                upright(p, (x + s + 0.022, y1 + 0.002), (x + s - 0.022, y1 + 0.002), WET - 0.01, WET + 0.06, ("louvre", 0.05, 0.006))
    x, y, r, n = -0.400, 0.460, 0.042, (12, 8, 5)[L]
    glazed = 0.560 if L < 2 else 0.612
    lathe(p, x, y, [(r, WET - 0.03), (r, glazed)], n, "concrete", 1, rows=(0.1, 0.8))
    if L == 0:
        lathe(p, x, y, [(r, 0.560), (r + 0.010, 0.564), (r + 0.010, 0.574), (r - 0.004, 0.574)], n, STONE[0], 0.3)
    if L < 2:
        lathe(p, x, y, [(r - 0.004, 0.574), (r - 0.004, 0.615)] if L == 0 else [(r, 0.560), (r, 0.615)], n, "white", 1, rows=GLASS)
    lathe(p, x, y, [(r + 0.008, 0.612), (0, 0.650)], n, "accent", 0.5, rows=(0.35, 0.9))
    if L < 2:
        a, b = (x, BACK, CREST - 0.004), (x, y - r + 0.004, 0.560)
        mid = [(x - 0.013, a[1], a[2]), (x + 0.013, a[1], a[2]), (x + 0.013, b[1], b[2]), (x - 0.013, b[1], b[2])]
        skinned(p, mid, STEEL)
        skinned(p, [tuple(np.array(q) - (0, 0, 0.010)) for q in (mid[1], mid[0], mid[3], mid[2])], STEEL)
        for i, j in ((3, 0), (1, 2)):
            skinned(p, [tuple(np.array(mid[k]) - (0, 0, 0.010 * f)) for k, f in ((i, 1), (j, 1), (j, 0), (i, 0))], STEEL)
        if L == 0:
            for s in (-0.012, 0.012):
                handrail(p, (x + s, a[1], a[2]), (x + s, b[1], b[2]), 3)
    # Gantry crane, parked by the spillway.
    x, z, w = -0.480, CREST, 0.010 if L == 0 else 0.013
    for y in (0.127, 0.187) if L < 2 else (0.157,):
        for s in (-0.042, 0.042):
            crate(p, x + s - w / 2, y - w / 2, x + s + w / 2, y + w / 2, z, z + 0.120, YELLOW)
        if L < 2:
            crate(p, x - 0.056, y - 0.008, x + 0.056, y + 0.008, z + 0.003, z + 0.017, YELLOW, YELLOW)
    crate(p, x - 0.056, 0.060, x + 0.056, 0.205, z + 0.118, z + 0.140, YELLOW, STEEL, under=YELLOW)
    if L < 2:
        crate(p, x - 0.030, 0.120, x + 0.030, 0.180, z + 0.140, z + 0.172, ("louvre", 0.06, 0.005), STEEL)
    if L == 0:
        for s in (-0.02, 0.02):
            bar(p, (x + s, 0.075, z + 0.118), (x + s, 0.075, z + 0.040), 0.004)
        crate(p, x - 0.030, 0.068, x + 0.030, 0.082, z + 0.030, z + 0.042, YELLOW, YELLOW, under=YELLOW)
        handrail(p, (x - 0.054, 0.062, z + 0.140), (x + 0.054, 0.062, z + 0.140), 2)


def penstocks(p):
    """Four steel mains down the face of the dam into the powerhouse, on saddles."""
    L, r = p.level, 0.025
    for x in MAINS:
        at = lambda z, out=0.020: (x, face_y(z) - 0.85 * out, z + 0.53 * out)
        n = len(p.uvs)
        pipe(p, ((x, FRONT + 0.03, 0.385), at(0.350), at(0.130), (x, HALL[3] + 0.01, 0.085)) if L == 0 else (at(0.385, 0.0), at(0.085)), r, (6, 5, 4)[L], "accent", (0.35, 0.95))
        if L == 0:
            for z in (0.345, 0.270, 0.195):  # collars on concrete saddles
                y, h = at(z)[1:]
                crate(p, x - 0.033, y - 0.006, x + 0.033, y + 0.040, h - 0.024, h - 0.004, STONE, STONE, "b")
    if L == 0:  # inspection stairs beside them, doors of the galleries
        a = (BAY - 0.015, face_y(0.02) - 0.004, 0.020)
        b = (BAY - 0.015, FRONT - 0.004, KNEE)
        skinned(p, [(a[0] - 0.013, *a[1:]), (a[0] + 0.013, *a[1:]), (b[0] + 0.013, *b[1:]), (b[0] - 0.013, *b[1:])], ("louvre", 0.05, 0.006))
        handrail(p, a, b, 6)


# ---------------------------------------------------------------- works at the foot

def powerhouse(p):
    """Long glazed hall over the turbines, with draft tube openings above the tailrace and the erection bay at the left."""
    L, (x0, y0, x1, y1, top) = p.level, HALL
    if L == 2:
        crate(p, x0, y0, x1, y1, DEEP, top, STONE, "roof", "b", f=("north", 0.5, 0, (0.0, 1.0)))
        return
    crate(p, x0, y0, x1, y1, DEEP, 0.060, STONE, None, "b")
    crate(p, x0, y0, x1, y1, 0.060, top, "concrete", None, "b", r=("north", 0.25, 0.5, PANES))
    parapet(p, x0 - 0.006, y0 - 0.006, x1 + 0.006, y1 + 0.006, top, 0.018, 0.012)
    wide = (x1 - BAY) / 4
    for k in range(4):
        a, b = BAY + wide * k, BAY + wide * (k + 1)
        upright(p, (a + 0.010, y0 - 0.002), (b - 0.010, y0 - 0.002), 0.075, 0.172, ("north", 0.125, 0.125 * k, PANES))
        upright(p, (a + 0.018, y0 - 0.003), (b - 0.018, y0 - 0.003), LOW, 0.044, dark(p))  # draft tubes
        if L == 0:
            crate(p, a - 0.008, y0 - 0.016, a + 0.008, y0, -0.03, top + 0.006, STONE, STONE, "b")
            crate(p, a + 0.014, y0 - 0.040, b - 0.014, y0, 0.048, 0.056, STEEL, STEEL, under=STEEL)
            skinned(p, [(a + 0.024, y0 - 0.080, LOW + 0.003), (b - 0.024, y0 - 0.080, LOW + 0.003), (b - 0.020, y0 - 0.004, LOW + 0.003), (a + 0.020, y0 - 0.004, LOW + 0.003)], FALL)
    upright(p, (x0 + 0.018, y0 - 0.003), (BAY - 0.018, y0 - 0.003), 0.0, 0.110, cell("docks", 3, 8))
    if L:
        crate(p, -0.300, -0.310, -0.080, -0.240, top, top + 0.034, ("north", 0.375, 0, PANES), "roof")
        return
    crate(p, x1 - 0.008, y0 - 0.016, x1 + 0.006, y0, -0.03, top + 0.006, STONE, STONE, "b")
    crate(p, -0.330, -0.310, -0.050, -0.240, top, top + 0.030, ("north", 0.375, 0, PANES))  # roof light
    crate(p, -0.338, -0.318, -0.042, -0.232, top + 0.030, top + 0.040, STEEL, "roof", under=STEEL)
    for y in (-0.330, -0.270, -0.215):
        roof_vent(p, -0.440, y, top + 0.002, 0.016, 0.026, "fan", 0)
    canopy(p, x0 + 0.010, BAY - 0.010, y0, 0.050, 0.120, 2)
    handrail(p, (BAY + 0.01, y0 - 0.038, 0.056), (x1 - 0.01, y0 - 0.038, 0.056), 5, 0.022)


def pylon(p, x, y, foot, high):
    """Lattice mast with three pairs of arms along x. 102 triangles, 42 at level 1, 18 at level 2."""
    L, w0, w1 = p.level, 0.034, 0.005
    if L == 2:
        for s in (-1, 1):
            bar(p, (x + w0 * s, y, foot - 0.03), (x, y, foot + high), 0.014)
        return bar(p, (x - 0.06, y, foot + high * 0.72), (x + 0.06, y, foot + high * 0.72), 0.012)
    turns = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    at = lambda s, t, f: (x + (w0 + (w1 - w0) * f) * s, y + (w0 + (w1 - w0) * f) * t, foot + high * f)
    for i, (s, t) in enumerate(turns):
        bar(p, (*at(s, t, 0)[:2], foot - 0.04), at(s, t, 1), 0.008 if L == 0 else 0.010)
        if L == 0:
            u = turns[(i + 1) % 4]
            for a, b in ((0.02, 0.32), (0.32, 0.58)):
                bar(p, at(s, t, a), at(*u, b), 0.005)
    for f, half in ((0.62, 0.066), (0.77, 0.053), (0.91, 0.040)):
        bar(p, (x - half, y, foot + high * f), (x + half, y, foot + high * f), 0.009)


def cable(p, a, b, sag=0.03):
    """12 triangles, 6 at level 1."""
    a, b = np.array(a, float), np.array(b, float)
    n = len(p.uvs)
    pipe(p, (a, (a + b) / 2 - (0, 0, sag), b) if p.level == 0 and sag else (a, b), 0.0018, 3, DULL[0])
    p.uvs[n:] = [p.sheet.uv(DULL[0], 0.004, 0.4)] * (len(p.uvs) - n)


def switchyard(p):
    """Transformers, breakers and two gantries by the river; the line leaves over the left-hand rock."""
    L, (x0, y0, x1, y1) = p.level, YARD
    for q in MASTS:
        pylon(p, *q)
    if L == 2:
        return crate(p, x0 + 0.04, -0.72, x1 - 0.10, -0.64, DEEP, 0.070, cell("machines", 5, 16), STEEL)
    skinned(p, [(x0, y0, 0.004), (x1, y0, 0.004), (x1, y1, 0.004), (x0, y1, 0.004)], ("roof", 0.35, 0.01, (0.1, 0.8)))
    for y, z in ((-0.590, 0.150), (-0.740, 0.150)):  # gantries
        for x in (x0 + 0.03, (x0 + x1) / 2, x1 - 0.04):
            bar(p, (x, y, -0.03), (x, y, z + 0.02), 0.012)
        crate(p, x0 + 0.02, y - 0.006, x1 - 0.03, y + 0.006, z - 0.012, z, DULL, DULL, under=DULL)
    for k in range(3):  # transformers with cooling fins and bushings
        x, y = x0 + 0.085 + 0.140 * k, -0.665
        crate(p, x - 0.036, y - 0.026, x + 0.036, y + 0.026, -0.03, 0.062, ("louvre", 0.06, 0.005), STEEL)
        if L == 0:
            for s in (-1, 0, 1):
                lathe(p, x + 0.022 * s, y, [(0.006, 0.060), (0.003, 0.096)], 4, RED[0], 0.008, 0.607, (0.12, 0.6), cap="roof")
            crate(p, x + 0.056, y - 0.034, x + 0.064, y + 0.034, -0.03, 0.085, STONE, STONE)
    if L == 0:
        for k in range(6):
            x = x0 + 0.060 + 0.066 * k
            cable(p, (x, -0.590, 0.138), (x, -0.740, 0.138), 0.010)
        for x in MAINS:
            cable(p, (x, HALL[1], 0.180), (x - 0.02, -0.590, 0.146), 0.014)
        fence(p, [(x0 - 0.01, y0 - 0.008), (x1 + 0.01, y0 - 0.008), (x1 + 0.01, y1 + 0.01)], 0.036)
        fence(p, [(x0 - 0.01, y1 + 0.01), (x0 - 0.01, y0 - 0.008)], 0.036)
    a, b = MASTS
    for f, half in ((0.62, 0.066), (0.77, 0.053), (0.91, 0.040))[:3 if L == 0 else 1]:
        for s in (-1, 1):
            cable(p, (a[0] + half * s, a[1], a[2] + a[3] * f - 0.006), (b[0] + half * s, b[1], b[2] + b[3] * f - 0.006), 0.050)
            if L == 0:
                cable(p, (x0 + 0.02, -0.590 if s > 0 else -0.740, 0.150), (a[0] + half * s, a[1], a[2] + a[3] * f - 0.006), 0.008)


def access(p):
    """Road along the front, over the river and up the ridge on the right; spur to the erection bay, office, lorries."""
    L, y0, y1 = p.level, -0.900, -0.830
    if L == 2:
        crate(p, 0.090, y0, 0.600, y1, 0.030, 0.050, STONE, ROAD, "lr")
        return crate(p, -0.880, -0.780, -0.740, -0.600, DEEP, 0.100, ("office", 0.25, 0), "roof")
    skinned(p, [(-0.900, y0, 0.006), (0.060, y0, 0.006), (0.060, y1, 0.006), (-0.900, y1, 0.006)], ("cars", 1.4, 0, (0.66, 0.95)))
    skinned(p, [(-0.545, y1, 0.005), (-0.465, y1, 0.005), (-0.395, -0.385, 0.005), (-0.490, -0.385, 0.005)], ("cars", 0.4, 0, (0.66, 0.80)))
    # Bridge: ramps, deck, one pier in the river.
    deck_ = [(0.060, 0.004), (0.150, 0.052), (0.540, 0.052), (0.640, 0.010), (0.885, 0.010)]
    for (a, u), (b, v) in zip(deck_, deck_[1:]):
        skinned(p, [(a, y0, u), (b, y0, v), (b, y1, v), (a, y1, u)], ROAD)
        if u > 0.02 or v > 0.02:
            for c, d, y, s, t in ((a, b, y0, u, v), (b, a, y1, v, u)):
                skinned(p, [(c, y, s - 0.022 if s > 0.02 else -0.03), (d, y, t - 0.022 if t > 0.02 else -0.03), (d, y, t + 0.006), (c, y, s + 0.006)], STONE)
    skinned(p, [(0.150, y1, 0.030), (0.540, y1, 0.030), (0.540, y0, 0.030), (0.150, y0, 0.030)], STONE)
    crate(p, 0.335, y0 + 0.006, 0.355, y1 - 0.006, -0.03, 0.032, STONE)
    # Office at the left end of the road.
    a, b, c, d, top = -0.900, -0.780, -0.755, -0.610, 0.110
    crate(p, a, b, c, d, DEEP, 0.010, STONE)
    p.box(a, b, c, d, 0.010, top, "office")
    parapet(p, a - 0.005, b - 0.005, c + 0.005, d + 0.005, top, 0.014, 0.010)
    lorry(p, 0.430, -0.865, 90, 1, 0.130, 0.052)
    lorry(p, -0.500, -0.600, 8, 0, 0.130, 0.004)
    if L:
        return
    for y in (y0 + 0.003, y1 - 0.003):
        handrail(p, (0.150, y, 0.052), (0.540, y, 0.052), 6)
    upright(p, (c + 0.0015, -0.715), (c + 0.0015, -0.675), 0.0, 0.054, cell("front", 1, 8))
    roof_vent(p, -0.830, -0.660, top + 0.002, 0.018, 0.026, "fan", 0)
    for k, x in enumerate((-0.700, -0.655, -0.610)):
        car(p, x, -0.795, (0, 9, 15)[k], 180, 0.002)
    # Guard rail along the climbing road, on the side of the drop.
    edge = [(np.array(q[1]) + (-0.006, 0, 0)) for q in ROCK[CLIMB:]]
    for q, r in zip(edge, edge[1:]):
        handrail(p, q, r, 2, 0.020)


def build(sheet, level):
    """Hydroelectric station: concrete gravity dam in a horseshoe of rock, lake, spillway, powerhouse and switchyard."""
    p = Part(sheet, level)
    for piece in (rock, woods, lake, river, dam, spillway, intakes, penstocks, powerhouse, switchyard, access):
        piece(p)
    return [p.finish("part%d" % level, sharp=36)], {}  # sharper than done(), so that the rock shows its facets
