"""The model manor_europe, built by tools/3d/villages.py, which also paints its texture."""
from villages import *
from models.manor_africa import balusters, shade

HIGH = 0.084  # a storey of the house; those of the annexe and the stables are lower
MAIN, FRONT = (-0.250, 0.020, 0.250, 0.240), (-0.075, -0.012, 0.075, 0.020)
EAVE, RISE = 2 * HIGH, 0.102
PITCH = RISE / 0.110
WINGS = (-0.520, 0.050, -0.250, 0.200), (0.250, 0.050, 0.520, 0.200)
LOW = 0.092  # eaves of the wings
ANNEXE = (0.640, -0.230, 0.800, 0.330)
FELT = ("flat", 0.1, 0.1)
STONE = ("concrete", 0.03, 0.2, (0.05, 0.4))


# ---------------------------------------------------------------- the house

def slated(p, box, eave, ridge, cover, turn=False, caps=True):
    """Hipped roof with lead on its ridge and hips."""
    hip_roof(p, box, eave, ridge, cover, None, turn)
    if p.level == 2 or not caps:
        return
    x0, y0, x1, y1 = box
    m, lip = min(x1 - x0, y1 - y0) / 2, 0.012
    low = eave - (ridge - eave) / m * lip
    a, b = ((x0 + m, y0 + m), (x1 - m, y1 - m))
    ends = (((x0, y0), a), ((x0, y1), a if not turn else b), ((x1, y0), b if not turn else a), ((x1, y1), b))
    rod(p, (*a, ridge), (*b, ridge), 0.0055, "silo")
    for (x, y), top in ends[::1 if p.level == 0 else 2]:  # further off only the hips on the front
        rod(p, (x + math.copysign(lip, x - (x0 + x1) / 2), y + math.copysign(lip, y - (y0 + y1) / 2), low), (*top, ridge), 0.0045, "silo")


def dormers(p, box, eave, pitch, places, back=False, size=0.034):
    for x in places:
        y = box[3] - 0.018 if back else box[1] + 0.018
        dormer(p, stand(x, y, 180 if back else 0, eave + 0.018 * pitch), size, size, pitch, "slate", "stucco")


def mansion(p):
    """Two tall storeys and an attic under slate, a middle bay with a pediment and a porch, a lower wing at each end."""
    L, foot = p.level, 0.0 if p.level == 0 else -0.03
    if L == 0:
        for box, skip in ((MAIN, ""), (WINGS[0], "r"), (WINGS[1], "l"), (FRONT, "b")):
            crate(p, *box, DEEP, 0.0, "concrete", skip=skip)
    walls(p, MAIN, foot, EAVE, "stucco", 2)
    walls(p, FRONT, foot, EAVE, "stucco", 2, blank="lr", skip="b")
    if L < 2:  # cornice under the eaves and a course between the storeys
        for z, out in ((EAVE - 0.009, 0.006), (HIGH - 0.003, 0.003))[:2 - L]:
            for (x0, y0, x1, y1), skip in ((MAIN, ""), (FRONT, "b")):
                crate(p, x0 - out, y0 - out, x1 + out, y1 + out * (not skip), z, z + 0.007, STONE, STONE, skip=skip, under=STONE if L == 0 else None)
    slated(p, MAIN, EAVE, EAVE + RISE, "slate")
    gable_roof(p, (FRONT[0], FRONT[1], FRONT[2], 0.088), EAVE, EAVE + 0.058, "slate", "stucco", True, 0.010)
    picture(p, FRONT, "f", 0.5, EAVE + 0.010, 0.030, 0.028, cell("panes", 3, 16))
    dormers(p, MAIN, EAVE, PITCH, (-0.160, -0.107, 0.107, 0.160))
    dormers(p, MAIN, EAVE, PITCH, (-0.135, -0.045, 0.045, 0.135) if L == 0 else (-0.090, 0.090), True)
    for x in (-0.150, 0.150):
        for y in (0.105, 0.155):
            top = EAVE + RISE * (1 - abs(y - 0.130) / 0.110)
            stack(p, x, y, top - 0.030, EAVE + RISE + 0.036, "brick", 0.013)
    # The wings; the right one has lost its slate.
    for s, box, cover in ((-1, WINGS[0], "slate"), (1, WINGS[1], "rust")):
        x0, y0, x1, y1 = box
        walls(p, box, foot, LOW, "stucco", skip="r" if s < 0 else "l", shift=1)
        ridge = LOW + 0.058
        inner = (x0, y0, x1 + 0.075, y1) if s < 0 else (x0 - 0.075, y0, x1, y1)
        slated(p, inner, LOW, ridge, cover, caps=L == 0)
        dormers(p, box, LOW, 0.058 / 0.075, [(x0 + x1) / 2 + d - s * 0.012 for d in (-0.050, 0.050)], size=0.028)
        if L == 0:
            dormers(p, box, LOW, 0.058 / 0.075, [(x0 + x1) / 2 - s * 0.012], True, 0.028)
        stack(p, s * 0.440, 0.125, ridge - 0.030, ridge + 0.036, "brick", 0.013)
    if L == 2:
        return
    porch(p)
    picture(p, MAIN, "b", 0.5, 0.0, 0.056, 0.066, cell("entries", 6, 16))
    picture(p, WINGS[0], "l", 0.5, 0.0, 0.048, 0.054, cell("entries", 0, 16))
    # A tarpaulin over a leak, roped down where the slates slid.
    if L == 0:
        o = (0.160, 0.226), (0.110, 0.226), (0.096, 0.160), (0.142, 0.160)
        skinned(p, [(x, y, EAVE + (MAIN[3] - y) * PITCH + 0.0035) for x, y in o], cell("cloth", 11, 16))
        for x, y in ((-0.253, 0.017), (0.253, 0.017), (-0.253, 0.243), (0.253, 0.243)):
            rod(p, (x, y, -0.03), (x, y, EAVE - 0.004), 0.005, "steel")
        aerial(p, 0.060, 0.130, EAVE + RISE - 0.004, 0.066)
        # Fire escape of the school, down the back.
        for z in (HIGH, EAVE - 0.006):
            crate(p, 0.170, 0.241, 0.222, 0.266, z - 0.004, z, "steel", "steel", under="steel", skip="f")
        for a, b in (((0.222, 0.262, EAVE - 0.006), (0.170, 0.262, HIGH)), ((0.170, 0.262, HIGH), (0.222, 0.262, 0.0))):
            for d in (0.0, 0.026):
                rod(p, (*a[:2], a[2] + d), (*b[:2], b[2] + d), 0.006 if not d else 0.003, "steel")


def porch(p):
    """Four columns under a balcony, with steps."""
    L = p.level
    x0, x1, y0, y1, z = -0.066, 0.066, -0.066, FRONT[1], HIGH - 0.004
    crate(p, x0 - 0.006, y0 - 0.006, x1 + 0.006, y1, -0.03, 0.010, STONE, STONE, skip="b")
    if L == 0:
        crate(p, x0 + 0.012, y0 - 0.018, x1 - 0.012, y0 - 0.006, -0.03, 0.005, STONE, STONE, skip="b")
    crate(p, x0 - 0.003, y0 - 0.003, x1 + 0.003, y1, z - 0.009, z, STONE, STONE, skip="b", under=STONE if L == 0 else None)
    for x in (x0 + 0.006, -0.024, 0.024, x1 - 0.006):
        lathe(p, x, y0 + 0.006, [(0.0062, 0.010), (0.0052, z - 0.008)], 6 if L == 0 else 3, "concrete", 0.03, 0.2, (0.05, 0.4))
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x0, y1), (x0, y0))):
        balusters(p, a, b, z)
    picture(p, FRONT, "f", 0.5, 0.010, 0.046, 0.058, cell("entries", 11, 16), 0.003)
    picture(p, FRONT, "f", 0.5, HIGH, 0.034, 0.054, cell("panes", 11, 16), 0.003)


# ---------------------------------------------------------------- what the new age added

def annexe(p):
    """Classrooms or wards of the 1960s: a flat box of concrete panels, joined to the old house by a glazed passage."""
    L = p.level
    top = block(p, ANNEXE, "annexe", 2, "felt", blank="fb", high=0.066, parapet=0.010)
    x0, y0, x1, y1 = ANNEXE
    link = WINGS[1][2] * 1.10, 0.095, x0, 0.150
    walls(p, link, 0.0 if L == 0 else -0.03, 0.056, "annexe", skip="lr")
    roof = link[0], link[1] - 0.008, link[2], link[3] + 0.008
    crate(p, *roof, 0.054, 0.062, STONE, FELT, skip="lr", under=STONE if L == 0 else None)
    if L == 2:
        return
    crate(p, x0 + 0.040, y1 - 0.130, x1 - 0.040, y1 - 0.060, top, top + 0.034, plain(p, "annexe", 0.08, 0.034), FELT)  # stair head
    picture(p, ANNEXE, "f", 0.5, 0.0, 0.050, 0.050, cell("entries", 8, 16))
    picture(p, ANNEXE, "f", 0.5, 0.072, 0.030, 0.050, cell("panes", 5, 16))
    crate(p, x0 + 0.040, y0 - 0.042, x1 - 0.040, y0, 0.054, 0.059, STONE, STONE, skip="b", under=STONE if L == 0 else None)
    if L == 0:
        for x in (x0 + 0.044, x1 - 0.044):
            rod(p, (x, y0 - 0.038, -0.03), (x, y0 - 0.038, 0.055), 0.004, "steel")
        for y in (-0.150, -0.060, 0.030):
            crate(p, x0 + 0.060, y - 0.012, x0 + 0.084, y + 0.012, top, top + 0.010, "steel", "steel")
        aerial(p, x1 - 0.050, 0.100, top, 0.060)
        for k in range(6):  # bicycles stand under a tin roof beside the door
            crate(p, 0.590, -0.206 + 0.016 * k, 0.622, -0.203 + 0.016 * k, -0.01, 0.018, "coats")
        leanto(p, (0.582, -0.214, 0.632, -0.112), "l", 0.034, 0.042, None, "tin", open=True)


def boilers(p):
    """Boiler house for the whole estate, with its tall chimney and coal."""
    box = 0.600, 0.520, 0.760, 0.640
    top = block(p, box, "newbrick", 1, "felt", blank="lb", high=0.074)
    picture(p, box, "l", 0.5, 0.0, 0.060, 0.056, cell("wide", 6, 8))
    x, y = 0.800, 0.590
    n = (8, 5, 3)[p.level]
    skin, m = plain(p, "brick", 0.09, 0.064), (5, 2, 1)[p.level]
    for k in range(m):  # in lengths, because the picture of a bare wall is short
        z = [(-0.03 * (e == 0) + 0.330 * e, 0.021 - 0.007 * e) for e in (k / m, (k + 1) / m)]
        lathe(p, x, y, [(q[1], q[0]) for q in z], n, "plain", skin[1], skin[2], (0.05, 0.75), cap="wood" if p.level < 2 and k == m - 1 else None)
    if p.level == 0:
        lathe(p, x, y, [(0.0160, 0.312), (0.0156, 0.322)], n, "steel", 0.1)
        rod(p, (0.758, 0.590, 0.050), (0.800, 0.590, 0.058), 0.012, "steel")
        tank(p, 0.720, 0.605, top - 0.012, "steel", 0.018, 0.026)
    if p.level == 0:
        for a, b, r, h in ((0.545, 0.500, 0.034, 0.024), (0.560, 0.455, 0.024, 0.016)):
            lathe(p, a, b, [(r, -0.01), (r * 0.5, h * 0.8), (0, h)], 7, *dark(p)[:1], 0.02, dark(p)[2], (0.3, 0.7))


# ---------------------------------------------------------------- the stable court

def arch_doors(p, box, side, places, k=7, high=0.058):
    for f in places:
        picture(p, box, side, f, 0.0, 0.062, high, cell("wide", k, 8))


def stables(p):
    """Two old ranges round a yard, now full of machines, and a tin shed of the state farm."""
    L = p.level
    north, east = (-0.900, 0.760, -0.250, 0.900), (-0.394, 0.480, -0.264, 0.760)
    ridge = house(p, north, "brick", "oldtile", rise=0.56, high=0.080, blank="frbl")
    house(p, (east[0], east[1], east[2], 0.830), "brick", "oldtile", turn=True, rise=0.50, high=0.074, blank="frbl")
    arch_doors(p, north, "f", (0.09, 0.23, 0.60, 0.72))
    arch_doors(p, east, "l", (0.70,))
    picture(p, east, "l", 0.30, 0.0, 0.066, 0.054, cell("wide", 2, 8))
    # Gateway with a turret over it, where the coach once stood.
    gate = -0.660, 0.735, -0.550, 0.830
    if L < 2:
        walls(p, gate, -0.03, 0.100, "brick", blank="flr", skip="b")
        gable_roof(p, (gate[0], gate[1], gate[2], 0.850), 0.100, 0.142, "oldtile", "brick", True, 0.010)
        picture(p, gate, "f", 0.5, 0.0, 0.076, 0.072, cell("wide", 1, 8))
        picture(p, gate, "f", 0.5, 0.098, 0.022, 0.022, cell("panes", 15, 16))
    x, y, w = -0.605, 0.830, 0.018
    crate(p, x - w, y - w, x + w, y + w, ridge - 0.020, ridge + 0.030, plain(p, "stucco", 0.036, 0.040))
    hip_roof(p, (x - w, y - w, x + w, y + w), ridge + 0.030, ridge + 0.064, "slate", None, False, 0.006)
    if L == 0:
        for f in (0.33, 0.85, 0.93):
            window(p, north, "f", f, 0.030, 15, 0.024, 0.026)
        for f in (0.12, 0.30, 0.48, 0.66, 0.84):
            window(p, north, "b", f, 0.034, 12, 0.034, 0.026)
        for f in (0.25, 0.60):
            window(p, east, "r", f, 0.030, 12, 0.034, 0.026)
        window(p, north, "l", 0.5, 0.076, 15, 0.028, 0.026)
        window(p, east, "f", 0.5, 0.070, 15, 0.028, 0.026)
    picture(p, east, "f", 0.5, 0.0, 0.040, 0.050, cell("entries", 2, 16))
    court(p, [(-0.900, 0.760), (-0.900, 0.560)], "brick", 0.040)
    # Machine shed.
    x0, y0, x1, y1 = shed_ = -0.120, 0.720, 0.400, 0.880
    open_shed(p, *shed_, 0.106, 0.076, 5, cover_skin(p, "rust", 0.52, 0.16), "concrete")
    tractor(p, -0.560, 0.610, 60, 0)
    tractor(p, 0.145, 0.760, 8, 1)
    trailer(p, -0.760, 0.690, 100, "hay")
    lorry(p, -0.055, 0.590, 74, 6, load=("goods", 0.98 / 16, 1.01 / 16))
    lorry(p, 0.250, 0.610, 24, 7, cab=1)
    if L == 0:
        trailer(p, 0.340, 0.790, 0, None)
        tractor(p, -0.660, 0.560, 150, 3)
        pile(p, x0 + 0.018, 0.800, x0 + 0.075, 0.860, 0.034, 6)
        tank(p, 0.465, 0.840, 0.0, "drum", 0.022, 0.040, 0.034)
        for k in range(6):  # disc harrow and a roller, left in the weeds
            crate(p, -0.850 + 0.014 * k, 0.600, -0.847 + 0.014 * k, 0.622, -0.01, 0.018, "steel")
        rod(p, (-0.856, 0.611, 0.018), (-0.774, 0.611, 0.018), 0.006, "coats")
        for x in (-0.425, -0.400):
            woodpile(p, (x - 0.012, 0.500, x + 0.010, 0.560), 0.026)


# ---------------------------------------------------------------- grounds

def ground(p):
    """Gravel before the house and down the avenue, earth in the yards; between them the grass of the map."""
    patch(p, [(-0.056, -1.130), (0.056, -1.130), (0.056, -0.360), (-0.056, -0.360)], "gravel", 0.001, True, far=True)
    patch(p, [(-0.340, -0.300), (-0.200, -0.400), (0.200, -0.400), (0.430, -0.320), (0.560, -0.200), (0.560, -0.040), (0.360, 0.020), (-0.340, 0.020), (-0.440, -0.080)],
          "gravel", 0.002, far=True)
    patch(p, [(-0.840, 0.560), (-0.620, 0.440), (0.300, 0.420), (0.560, 0.440), (0.580, 0.620), (0.420, 0.740), (-0.250, 0.760), (-0.880, 0.760)], "earth", 0.001, far=True)
    if p.level < 2:
        patch(p, [(0.460, 0.230), (0.560, 0.230), (0.560, 0.450), (0.440, 0.450)], "earth", 0.0015)
        patch(p, [(0.190, -0.900), (0.560, -0.930), (0.640, -0.520), (0.250, -0.500)], "pasture", 0.001)


def park(p):
    L = p.level
    x, y = 0.0, -0.225
    if L < 2:  # the round lawn with a dry basin
        n = 14 if L == 0 else 9
        lathe(p, x, y, [(0.092, -0.02), (0.092, 0.007)], n, "concrete", 0.3)
        lathe(p, x, y, [(0.092, 0.007), (0, 0.013)], n, "pasture", 0.3)
        lathe(p, x, y, [(0.030, 0.0), (0.032, 0.020), (0.026, 0.020), (0.024, 0.013)], 8 if L == 0 else 5, "concrete", 0.2)
        lathe(p, x, y, [(0.007, 0.0), (0.005, 0.036), (0.014, 0.044), (0, 0.046)] if L == 0 else [(0.010, 0.0), (0.012, 0.046)], 6 if L == 0 else 3, "concrete", 0.1)
    if L == 0:
        for k in range(5):
            a = 1.26 * k + 0.4
            shrub(p, x + 0.070 * math.cos(a), y + 0.070 * math.sin(a), 0.010 + 0.003 * (k % 2))
    for i, y in enumerate((-1.020, -0.850, -0.680, -0.510)):  # the avenue has gaps by now
        for s in (-1, 1):
            if (i, s) != (1, 1):
                shade(p, s * 0.125, y + 0.012 * s, 0.066 + 0.006 * ((i * 2 + s) % 3))
    if L < 2:  # gate to the road
        for s in (-1, 1):
            x = s * 0.078
            crate(p, x - 0.013, -1.153, x + 0.013, -1.127, -0.03, 0.058, STONE, STONE)
            if L == 0:
                crate(p, x - 0.016, -1.156, x + 0.016, -1.124, 0.058, 0.063, STONE, STONE, under=STONE)
                lathe(p, x, -1.140, [(0.008, 0.063), (0.009, 0.071), (0, 0.079)], 6, "concrete", 0.1)
            u, v = sorted((x + s * 0.013, x + s * 0.190))
            court(p, [(u, -1.140), (v, -1.140)], "brick", 0.032)
    # Left: the lawn dug up for potatoes and cabbages. Right: long grass and the goals of the school.
    beds(p, (-0.600, -0.860, -0.250, -0.560), (0, 2, 1, 7, 6, 4), turn=True)
    if L == 0:
        fence(p, [(-0.625, -0.890), (-0.225, -0.890)], 0.026)
        fence(p, [(-0.625, -0.530), (-0.625, -0.890)], 0.026)
        outhouse(p, -0.690, -0.600, 90, "planks", "tin")
    if L < 2:
        for y, t in ((-0.880, 0.034), (-0.550, 0.034)):
            for a, b in (((0.355, y, -0.02), (0.355, y, t)), ((0.455, y, -0.02), (0.455, y, t)), ((0.353, y, t), (0.457, y, t))):
                rod(p, a, b, 0.005, "concrete")
    for a, b, h in (((-0.420, -0.420), (-0.220, -0.450), 0.030), ((0.230, -0.450), (0.400, -0.410), 0.024), ((0.430, -0.400), (0.560, -0.320), 0.034)):
        hedge(p, a, b, h, 0.024)
    wild = ((0.175, -0.960), (0.590, -0.880), (0.655, -0.700), (0.610, -0.560), (0.230, -0.600), (0.480, -0.470), (0.700, -0.450), (0.625, -0.800),
            (-0.200, -0.560), (-0.480, -0.470), (-0.540, -0.300), (-0.590, -0.360), (-0.500, -0.170))
    for i, (x, y) in enumerate(wild if L == 0 else ()):
        shrub(p, x, y, 0.014 + 0.014 * (i * 0.37 % 1))
    for x in (-0.485, -0.400, -0.300, 0.300, 0.395, 0.490) if L == 0 else ():
        shrub(p, x, 0.034, 0.013 + 0.004 * (x * 13 % 1))
    # Cars and the bus.
    rural.bus(p, -0.235, -0.165, 62)
    for x, y, turn, k in ((0.300, -0.090, 4, 7), (0.352, -0.086, -3, 4), (0.456, -0.092, 2, 1)):
        car(p, x, y, turn, k)
    if L == 0:
        car(p, 0.150, -0.330, 100, 10)
        car(p, -0.370, -0.060, 190, 5)


def build(sheet, level):
    """Country house in reduced times, 1946 to about 2000, in Europe, Russia and North America: a school, a sanatorium or the office
    of a state farm, with a flat-roofed annexe, a boiler house and machines in the stable yard."""
    p = Part(sheet, level)
    ground(p)
    with grown(p, (0.0, 0.130), f=1.10):  # the house should rule over what was added
        mansion(p)
    for piece in (annexe, boilers, stables, park):
        piece(p)
    for x, y, size in ((-0.700, 0.170, 0.096), (-0.700, -0.220, 0.088), (0.930, -0.120, 0.086), (0.420, 0.420, 0.070), (-0.120, 0.420, 0.074)):
        shade(p, x, y, size)
    for x, y, size in ((0.900, 0.330, 0.084), (0.960, 0.440, 0.070), (0.900, 0.760, 0.090), (-0.960, 0.330, 0.086), (-0.900, 0.240, 0.068)):
        fir(p, x, y, size)
    return p.done()
