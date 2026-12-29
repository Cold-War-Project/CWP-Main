"""The model construction_yard, built by tools/3d/civic.py, which also paints its texture."""
from civic import *

YELLOW, DARK = tone("yellow"), tone("dark")
FLOOR = 0.082  # storey of the unfinished building
SITE = (-0.50, 0.08, 0.20, 0.42)  # x0, y0, x1, y1


# ---------------------------------------------------------------- machines

def tower_crane(p, x, y, high, turn, jib=0.62, tail=0.20, hook=0.7, load=0.25, body="lattice"):
    """Tower crane with its jib towards +u; hook is the trolley's share of the jib, load the height of what hangs from it.
    About 190 triangles, 80 at level 1, 40 at level 2."""
    at, L, w = stand(x, y, turn, 0), p.level, 0.036
    crate(p, x - 0.055, y - 0.055, x + 0.055, y + 0.055, -0.03, 0.030, "concrete", "concrete") if L < 2 else None
    n = 3 if L == 0 else 1
    for k in range(n):
        girder(p, (x, y, high * k / n), (x, y, high * (k + 1) / n), w, body)
    peak = high + 0.135
    girder(p, at(-tail, 0, high + 0.018), at(jib, 0, high + 0.018), 0.034, body, wide=0.026)
    crate(p, -tail - 0.030, -0.022, -tail + 0.034, 0.022, high - 0.040, high + 0.036, "concrete", "concrete", at=at, under="concrete")
    if L == 2:
        return bar(p, at(0, 0, high), at(0, 0, peak), 0.030, YELLOW, 3, 0.008)
    girder(p, at(0, 0, high + 0.034), at(0, 0, peak), 0.022, body)
    for u in (jib * 0.62, -tail):  # ties
        bar(p, at(0, 0, peak), at(u, 0, high + 0.034), 0.006, DARK)
    if L == 0:
        crate(p, 0.010, -0.052, 0.052, -0.014, high - 0.046, high + 0.004, tone("glass"), YELLOW, at=at, under=YELLOW)
    u, z = jib * hook, high - load
    bar(p, at(u, 0, z + 0.012), at(u, 0, high), 0.0045, DARK)
    skin = cell("panels", 1, 8)
    if L:
        return
    crate(p, -0.055, -0.006, 0.055, 0.006, z - 0.082, z, skin, skin, at=stand(*at(u, 0, 0)[:2], turn + 25), under=skin)
    for s in (-1, 1):
        q = stand(*at(u, 0, 0)[:2], turn + 25)
        bar(p, q(0.045 * s, 0, z), at(u, 0, z + 0.030), 0.003, DARK)
    crate(p, u - 0.018, -0.016, u + 0.018, 0.016, high - 0.010, high + 0.002, DARK, DARK, at=at, under=DARK)
    crate(p, -tail * 0.62, -0.018, -tail * 0.30, 0.018, high + 0.034, high + 0.060, cell("machines", 5, 16), YELLOW, at=at)
    for z in (high * 0.34, high * 0.67):
        crate(p, x - 0.027, y - 0.027, x + 0.027, y + 0.027, z - 0.005, z + 0.005, YELLOW, YELLOW, under=YELLOW)
    lathe(p, *at(0, 0, 0)[:2], [(0, peak - 0.002), (0.008, peak + 0.006), (0, peak + 0.015)], 4, "tones", 0.004, tone("beacon")[2], (0.3, 0.7))


def mixer(p, x, y, turn, cab=0, drum="white"):
    """Cement lorry. About 110 triangles."""
    if p.level == 2:
        return
    at, L = stand(x, y, turn, LOW), p.level
    lorry(p, x, y, turn, None, cab, 0.165)
    spun(p, at(0, -0.034, 0.040), at(0, 0.088, 0.058), [(0, 0.010), (0.14, 0.022), (0.52, 0.029), (1, 0.013), (1, 0)][::1 + L], (8, 5)[L], tone(drum))
    if L == 0:
        spun(p, at(0, 0.012, 0.0465), at(0, 0.022, 0.0482), [(0, 0.0298), (1, 0.0302)], 8, tone("red"))
        bar(p, at(0, 0.080, 0.052), at(0, 0.108, 0.026), 0.012, tone("grey"), 4)
        crate(p, -0.016, 0.066, 0.016, 0.074, 0.018, 0.052, DARK, DARK, at=at)


def crawler(p, at, long, wide, high):
    """The pair of tracks below a machine."""
    if p.level:
        return crate(p, -wide / 2, -long / 2, wide / 2, long / 2, 0, high, ("trucks", 0.055, 0.940, (0.1, 1)), at=at)
    for s in (-1, 1):
        a, b = sorted((s * wide * 0.5, s * wide * 0.24))
        crate(p, a, -long / 2, b, long / 2, 0, high, ("trucks", 0.055, 0.940, (0.1, 1)), DARK, at=at)


def excavator(p, x, y, turn, reach=1.0):
    """Digger, its bucket to -y before the turn."""
    if p.level == 2:
        return
    at, L = stand(x, y, turn, LOW), p.level
    crawler(p, at, 0.095, 0.070, 0.021)
    crate(p, -0.030, -0.024, 0.030, 0.050, 0.024, 0.050, YELLOW, YELLOW, at=at, b=cell("machines", 4, 16))
    crate(p, -0.030, -0.030, -0.004, 0.008, 0.024, 0.070, tone("glass"), YELLOW, at=at)
    a, b, c = at(0.010, -0.022, 0.044), at(0.010, -0.080 * reach, 0.108), at(0.010, -0.150 * reach, 0.060)
    bar(p, a, b, 0.016, YELLOW, 4, 0.012)
    bar(p, b, c, 0.012, YELLOW, 4, 0.009)
    crate(p, -0.004, -0.150 * reach - 0.012, 0.024, -0.150 * reach + 0.012, 0.028, 0.060, DARK, DARK, at=at, under=DARK)
    if L == 0:
        bar(p, at(0.010, -0.018, 0.040), at(0.010, -0.052, 0.080), 0.006, tone("silver"))
        bar(p, at(0.010, -0.060, 0.106), at(0.010, -0.112, 0.092), 0.006, tone("silver"))


def bulldozer(p, x, y, turn):
    if p.level == 2:
        return
    at = stand(x, y, turn, LOW)
    crawler(p, at, 0.080, 0.064, 0.024)
    crate(p, -0.014, -0.040, 0.014, 0.010, 0.012, 0.042, YELLOW, YELLOW, at=at, f=cell("machines", 5, 16))
    crate(p, -0.018, 0.002, 0.018, 0.034, 0.024, 0.066, tone("glass"), YELLOW, at=at)
    crate(p, -0.042, -0.064, 0.042, -0.056, 0.002, 0.034, YELLOW, YELLOW, at=at)
    if p.level == 0:
        for s in (-1, 1):
            bar(p, at(0.034 * s, -0.056, 0.012), at(0.034 * s, 0.005, 0.014), 0.007, YELLOW)


# ---------------------------------------------------------------- the unfinished building

def frame(p):
    """Six floors on columns: walls in place below, bare slabs and starter bars on top, scaffolding on the left half."""
    L, (x0, y0, x1, y1) = p.level, SITE
    n, floors = 6, 6
    xs = [x0 + 0.018 + (x1 - x0 - 0.036) * k / n for k in range(n + 1)]
    done = 2 if L == 0 else 3  # storeys that have their wall panels
    p.box(x0 + 0.010, y0 + 0.010, x1 - 0.010, y1 - 0.010, -0.03, FLOOR * done, "panels", storeys=done)
    if L == 2:
        p.side((x0, y0), (x1, y0), FLOOR * done, FLOOR * floors, "scaffold", 2)
        for a, b in (((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            p.side(a, b, FLOOR * done, FLOOR * floors, "scaffold", 2)
        return skinned(p, [(x0, y0, FLOOR * 6), (x1, y0, FLOOR * 6), (x1, y1, FLOOR * 6), (x0, y1, FLOOR * 6)], "concrete")
    for k in range(done, floors + 1):
        z = FLOOR * k
        end = x1 - (0, 0, 0.22, 0.45)[max(k - floors + 3, 0)]  # the top floors are only begun
        slab(p, x0 - 0.008, y0 - 0.008, end + 0.008, y1 + 0.008, z - 0.013, z, "concrete", "concrete", L == 0)
    for k in range(done, floors):
        z = FLOOR * k
        for i, x in enumerate(xs[:: 1 if L == 0 else 2]):
            if k == floors - 1 and x > x1 - 0.22:
                continue
            for y, hidden in ((y0 + 0.014, "b"), (y1 - 0.014, "f"))[: 2 - L]:
                crate(p, x - 0.009, y - 0.009, x + 0.009, y + 0.009, z, z + FLOOR - 0.013, tone("stone"),
                      tone("stone") if k >= floors - 2 and L == 0 else None, hidden if L else "")
        if k < floors - 1:  # lift core seen between the floors
            crate(p, x1 - 0.30, y0 + 0.09, x1 - 0.18, y1 - 0.09, z, z + FLOOR - 0.013, "concrete")
    z = FLOOR * floors
    crate(p, x1 - 0.30, y0 + 0.09, x1 - 0.18, y1 - 0.09, z - FLOOR, z + 0.055, "concrete", tone("dark"))
    # Panels already standing on the third and fourth floor.
    skin = [cell("panels", k, 8) for k in range(4)]
    w = (x1 - x0 - 0.036) / n
    for k, i in ((2, 0), (2, 1), (2, 5)) if L == 0 else ():
        a, b = xs[i] + 0.004, xs[i] + w - 0.004
        crate(p, a, y0 - 0.004, b, y0 + 0.006, FLOOR * k, FLOOR * (k + 1) - 0.013, skin[(i + k) % 4], None)
    for k in (2, 3)[L:]:
        upright(p, (x1 + 0.004, y0 + 0.02), (x1 + 0.004, y1 - 0.02), FLOOR * k, FLOOR * (k + 1) - 0.013, ("panels", 3 / 8, 0.25))
        if L == 0:
            upright(p, (x1 - 0.002, y1 - 0.02), (x1 - 0.002, y0 + 0.02), FLOOR * k, FLOOR * (k + 1) - 0.013, tone("stone"))
    # Scaffolding: an outer curtain of tubes with netting, planks on top.
    a, b, y, d = x0 - 0.045, x0 + 0.005, y0 - 0.045, 0.036
    for k in range(2, 6):
        z0, z1 = FLOOR * k, FLOOR * (k + 1)
        upright(p, (a, y1 - 0.03), (a, y0 - 0.01), z0 if k > 2 else 0.0, z1, ("scaffold", 8 / 32, 0.3 * k))
        upright(p, (a + 0.004, y0 - 0.01), (a + 0.004, y1 - 0.03), z0 if k > 2 else 0.0, z1, ("scaffold", 8 / 32, 0.3 * k))
    if L == 0:
        for k in range(1, 7):
            slab(p, a, y0 - 0.01, x0 - 0.008, y1 - 0.03, FLOOR * k - 0.006, FLOOR * k, tone("wood"), "boards", False)
        for i, x in enumerate(xs):  # starter bars, one storey lower where the top floor is missing
            z = FLOOR * (floors if i < 3 else floors - 1)
            for y in (y0 + 0.014, y1 - 0.014):
                for s in (-0.006, 0.006):
                    bar(p, (x + s, y, z), (x + s, y, z + 0.040), 0.0035, tone("rust"))
        z = FLOOR * floors
        stock(p, -0.30, 0.33, 0, z, 0.08, 0.05, 0.035)
        stock(p, 0.02, 0.15, 5, FLOOR * 5, 0.06, 0.05, 0.030)
        stock(p, 0.15, 0.32, 1, FLOOR * 4, 0.05, 0.05, 0.030)
    crate(p, -0.44, y0 + 0.05, -0.36, y1 - 0.06, z, z + 0.014, "boards", "boards")
    # Rubbish chute and hoist on the front.
    girder(p, (0.105, y0 - 0.030, 0), (0.105, y0 - 0.030, FLOOR * 6 + 0.05), 0.034, "truss")
    if L == 0:
        crate(p, 0.085, y0 - 0.050, 0.125, y0 - 0.010, FLOOR * 6 + 0.045, FLOOR * 6 + 0.055, tone("dark"), tone("grey"))
    crate(p, 0.125, y0 - 0.052, 0.170, y0 - 0.010, FLOOR * 3 + 0.01, FLOOR * 3 + 0.065, tone("orange"), tone("orange"), under=tone("orange"))


# ---------------------------------------------------------------- concrete works

def plant(p):
    """Three silos, the mixing tower over a lorry way, bunkers of sand and gravel and the belt that empties them."""
    L = p.level
    silos = ((0.50, 0.62), (0.655, 0.62), (0.81, 0.62))
    for i, (x, y) in enumerate(silos):
        r, foot, top = 0.066, 0.135, 0.56 if i != 1 else 0.60
        n = (10, 7, 4)[L]
        if L < 2:
            lathe(p, x, y, [(0.014, foot - 0.045) if L == 0 else (0.045, 0), (r, foot + 0.03), (r, top), (0.020, top + 0.028)], n, "silo", 1, 0.1 + 0.2 * i, cap="steel")
            for k in range(4 if L == 0 else 0):
                a = 2 * math.pi * (k + 0.5) / 4
                q = x + (r + 0.002) * math.cos(a), y + (r + 0.002) * math.sin(a)
                bar(p, (*q, -0.02), (*q, foot + 0.05), 0.013, tone("grey"))
        else:
            lathe(p, x, y, [(r, -0.03), (r, top)], n, "silo", 1, cap="steel")
        if L == 0:
            crate(p, x - 0.020, y - 0.014, x + 0.020, y + 0.014, top + 0.022, top + 0.060, cell("machines", 13, 16), tone("silver"))
            bar(p, (x + 0.055, y - 0.045, 0.02), (x + 0.055, y - 0.045, top + 0.02), 0.008, tone("ochre"))
    if L < 2:
        slab(p, 0.46, 0.545, 0.85, 0.572, 0.563, 0.570, "steel", "steel")
        for z in (0.592,):
            bar(p, (0.46, 0.547, z), (0.85, 0.547, z), 0.005, YELLOW)
    # Mixing tower.
    x0, x1, y0, y1, low, top = 0.56, 0.76, 0.26, 0.44, 0.105, 0.36
    for x in (x0 + 0.01, x1 - 0.01) if L < 2 else ():
        for y in (y0 + 0.01, y1 - 0.01):
            crate(p, x - 0.010, y - 0.010, x + 0.010, y + 0.010, -0.03, low, tone("grey"))
    p.box(x0, y0, x1, y1, low if L < 2 else -0.03, top, "clad", storeys=2 if L < 2 else 1, below=L < 2)
    house_roof(p, x0, y0, x1, y1, top, top + 0.045)
    for x, y in silos:  # screws from the silos into the tower
        if L == 0:
            bar(p, (x, y, 0.100), (0.66 + (x - 0.655) * 0.35, y1, 0.31), 0.022, tone("ochre"), (5, 3)[L])
    # Bunkers in front.
    a, b, c, d, n = 0.30, 0.90, -0.62, -0.36, 4
    for k in range(0, n + 1, 1 if L < 2 else 4):
        x = a + (b - a) * k / n
        crate(p, x - 0.008, c, x + 0.008, d, -0.03, 0.080, "concrete", "concrete")
    crate(p, a, d, b, d + 0.018, -0.03, 0.092, "concrete", "concrete")
    for k in range(n):
        x = a + (b - a) * (k + 0.5) / n
        name = ("sand", "gravel")[k % 2]
        if L == 2:
            skinned(p, [(x - 0.066, c, 0.0), (x + 0.066, c, 0.0), (x + 0.066, d, 0.075), (x - 0.066, d, 0.075)], (name, 0.02, 0.2 * k, (0.3, 0.7)))
        else:
            mound(p, x, -0.475, 0.064, 0.115, 0.076 + 0.012 * (k % 2), name, 7, seed=k + 3)
    # Belt from the bunkers to the top of the tower.
    q, r = (0.60, -0.29, 0.030), (0.64, 0.27, 0.335)
    girder(p, q, r, 0.040, "lattice" if L else "truss", wide=0.044)
    if L < 2:
        u, v = np.array(q) + (0, 0, 0.022), np.array(r) + (0, 0, 0.022)
        side = np.array((0.017, 0, 0))
        skinned(p, [u - side, u + side, v + side, v - side], ("gravel", 0.5, 0.1))
        for f in (0.35, 0.7)[L:]:
            m = np.array(q) + (np.array(r) - q) * f
            for s in (-0.03, 0.03):
                bar(p, (m[0] + s * 1.3, m[1], -0.02), (m[0] + s * 0.6, m[1], m[2] - 0.015), 0.009, tone("grey"))
        crate(p, 0.555, -0.335, 0.645, -0.250, 0, 0.040, tone("ochre"), "gravel")
    # Control cabin on stilts.
    if L == 0:
        crate(p, 0.785, 0.30, 0.875, 0.40, 0.085, 0.150, ("timber", 2 / 16, 0), "roof", under="steel")
        for x in (0.795, 0.865):
            bar(p, (x, 0.31, 0), (x, 0.31, 0.088), 0.010, tone("grey"))
            bar(p, (x, 0.39, 0), (x, 0.39, 0.088), 0.010, tone("grey"))


def house_roof(p, x0, y0, x1, y1, z, top):
    """Lean-to roof, high at the back."""
    d = 0.010
    skinned(p, [(x0 - d, y0 - d, z), (x1 + d, y0 - d, z), (x1 + d, y1 + d, top), (x0 - d, y1 + d, top)], "corr")
    upright(p, (x1, y1), (x0, y1), z, top, "corr")
    for a, b, c in (((x1, y0, z), (x1, y1, z), (x1, y1, top)), ((x0, y1, z), (x0, y0, z), (x0, y1, top))):
        p.face([a, b, c], [p.sheet.uv("corr", *q) for q in ((0, 0.9), (0.1, 0.9), (0.1 if a[0] == x1 else 0.0, 0.2))])


# ---------------------------------------------------------------- the yard

def cabin(p, x, y, z, skin, long=0.17, wide=0.070, high=0.066, turn=0):
    """Site hut like a container, with a door and windows."""
    at = stand(x, y, turn, z)
    crate(p, -long / 2, -wide / 2, long / 2, wide / 2, 0, high, tone(skin), "roof" if p.level else tone("silver"), at=at)
    if p.level:
        return
    for u, w in ((-0.050, 0.034), (0.045, 0.050)):
        skinned(p, [at(u - w / 2, -wide / 2 - 0.002, 0.026), at(u + w / 2, -wide / 2 - 0.002, 0.026), at(u + w / 2, -wide / 2 - 0.002, 0.050), at(u - w / 2, -wide / 2 - 0.002, 0.050)], ("naval", 0.05, 0.10, (0.24, 0.62)))
    skinned(p, [at(-0.016, -wide / 2 - 0.002, 0.004), at(0.010, -wide / 2 - 0.002, 0.004), at(0.010, -wide / 2 - 0.002, 0.052), at(-0.016, -wide / 2 - 0.002, 0.052)], tone("white"))


def stacks(p):
    """Precast wall panels in racks, pipes, bricks, steel."""
    L = p.level
    if L == 2:
        for x, name in ((-0.60, "panels"), (-0.32, "concrete")):
            crate(p, x - 0.10, -0.62, x + 0.10, -0.46, 0, 0.075, name, name)
        return
    for x in (-0.66, -0.50):  # panels leaning on a rack
        n = 5 if L == 0 else 1
        for k in range(n):
            y = -0.56 + 0.022 * k
            wide = 0.007 if L == 0 else 0.05
            crate(p, x - 0.070, y - wide, x + 0.070, y + wide, 0.004, 0.092, cell("panels", k % 4, 8), "concrete")
        for u in (-0.074, 0.074) if L == 0 else ():
            crate(p, x + u - 0.005, -0.60, x + u + 0.005, -0.44, 0, 0.060, YELLOW, YELLOW)
    for k in range(3):  # flat piles of floor slabs
        x = -0.63 + 0.17 * k
        crate(p, x - 0.070, -0.835, x + 0.070, -0.745, 0.0, 0.030 + 0.016 * (k % 2), cell("panels", 6 + k % 2, 8), "concrete")
    r = 0.021
    for j in range(3 if L == 0 else 1):  # pipes
        for k in range(4 - j if L == 0 else 2):
            q = 0.019 + (0 if L == 0 else 0.012)
            x, z = -0.335 + (k + j / 2) * 2 * q, q + j * 1.72 * q
            spun(p, (x, -0.60, z), (x, -0.44, z), [(0, q * 0.7), (0, q), (1, q), (1, q * 0.7)][:: 1], (7, 5)[L], tone("stone"))
            for y, turn in ((-0.598, 1), (-0.442, -1)):
                ring = [(x + q * 0.72 * math.cos(2 * math.pi * i / 6), y, z + q * 0.72 * math.sin(2 * math.pi * i / 6)) for i in range(6)]
                p.face(ring[::turn], [p.sheet.uv("tones", tone("tyre")[2], 0.5)] * 6)
    for k in range(3 if L == 0 else 0):
        stock(p, -0.32 + 0.085 * k, -0.79, (5, 6, 1)[k], wide=0.07, deep=0.06, high=0.045)
    if L == 0:
        for k in range(5):
            bar(p, (-0.10 + 0.010 * k, -0.86, 0.010), (-0.10 + 0.010 * k, -0.64, 0.010), 0.006, tone("rust"))


def yard(p):
    L = p.level
    mound(p, 0.10, -0.37, 0.165, 0.130, 0.105, "earth", 10, seed=8)
    if L == 0:
        mound(p, -0.08, -0.25, 0.095, 0.070, 0.052, "earth", 7, seed=9)
    excavator(p, 0.16, -0.17, 165 - 180, 1.0)
    bulldozer(p, -0.24, -0.28, 65)
    tower_crane(p, 0.29, 0.50, 0.92, 168, 0.72, 0.21, 0.62, 0.22)
    tower_crane(p, -0.70, 0.20, 0.68, 62, 0.60, 0.19, 0.72, 0.18)
    for z in (0.0, 0.068) if L < 2 else (0.034,):
        cabin(p, -0.80, -0.32, z, "ochre" if z else "teal", turn=-90)
        cabin(p, -0.80, -0.12, z, "teal" if z else "cream", turn=-90)
    mixer(p, 0.66, 0.35, 0, 0)
    mixer(p, 0.43, 0.22, 18, 1, "cream")
    if L == 0:
        mixer(p, 0.12, -0.70, 90, 3)
    lorry(p, -0.42, -0.345, -90, 3, 1)
    lorry(p, 0.46, -0.76, 90, 3, 0)
    if L == 2:
        return
    if L == 0:
        mound(p, 0.448, -0.76, 0.050, 0.020, 0.074, "sand", 6, 0.044, 4)
    for k in range(4 if L == 0 else 2):
        motor(p, -0.86 + 0.065 * k, 0.80, 2 + 5 * k, 0, LOW)
    for k in range(2):
        tree(p, -0.86 + 0.12 * k, 0.62, 0.052)
    if L == 0:
        tree(p, 0.86, 0.86, 0.05)
        tree(p, 0.76, 0.87, 0.042)
    e = 0.915
    wire(p, [(0.02, -e), (-e, -e), (-e, e), (e, e), (e, -e), (0.24, -e)], 0.052, 0.62)
    gatehouse(p, -0.03, -0.83, 0, 0.15, "timber")
    if L == 0:
        for q in ((-0.55, -0.32), (0.27, -0.20), (0.40, 0.62)):
            lamp(p, *q, 0.15)
        for k in range(6):
            stock(p, -0.30 + 0.10 * k, 0.60, (0, 5, 9, 1, 6, 12)[k], turn=7 * k)


def build(sheet, level):
    p = Part(sheet, level)
    plot(p, "earth")
    floor(p, 0.03, -EDGE, 0.24, -0.62, "concrete", MID, (0.1, 0.9), 0.16)
    floor(p, 0.24, -EDGE, EDGE, -0.62, "concrete", MID, (0.1, 0.9), 0.16)
    floor(p, 0.40, -0.10, EDGE, 0.74, "concrete", MID, (0.1, 0.9), 0.21)
    frame(p)
    plant(p)
    stacks(p)
    yard(p)
    return p.done()
