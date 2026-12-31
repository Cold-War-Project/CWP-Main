"""The models town_latin_mid 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *
from villages import _bare
from models.village_latin_mid import bars, lines, unfinished

RIM = 0.014  # parapet
CORNERS = {"f": (0, 1), "r": (1, 2), "b": (2, 3), "l": (3, 0)}


# ---------------------------------------------------------------- pieces of both

def ring(box):
    x0, y0, x1, y1 = box
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def crown(p, box, z, wall, cover, skip=""):
    """Flat roof inside a parapet. skip: sides where a higher neighbour stands. At level 1 the walls themselves run up to the
    rim, so only its inner face is added."""
    if p.level == 2:
        return lay(p, box, z + RIM, cover)
    wide = 0.008 if p.level == 0 else 0.0008
    x0, y0, x1, y1 = box
    inner = x0 + wide * ("l" not in skip), y0 + wide * ("f" not in skip), x1 - wide * ("r" not in skip), y1 - wide * ("b" not in skip)
    out, in_, top = ring(box), ring(inner), z + RIM
    for side, (i, j) in CORNERS.items():
        if side in skip:
            continue
        skin = plain(p, wall, math.dist(out[i], out[j]), RIM)
        upright(p, in_[j], in_[i], z, top, skin)
        if p.level == 0:
            upright(p, out[i], out[j], z, top, skin)
            skinned(p, [(*out[i], top), (*out[j], top), (*in_[j], top), (*in_[i], top)], ("concrete", 0.1, 0.1, (0, 0.3)))
    lay(p, inner, z, cover)


def roofing(p, cover, box):
    return cover_skin(p, cover, box[2] - box[0], box[3] - box[1], abs(box[0] + box[1] * 1.7))


def lay(p, box, z, cover):
    """Flat roof; a deep one in two bands, so that its paving is not drawn out."""
    x0, y0, x1, y1 = box
    n = 2 if y1 - y0 > 0.35 and p.level < 2 else 1
    for k in range(n):
        part = x0, y0 + (y1 - y0) * k / n, x1, y0 + (y1 - y0) * (k + 1) / n
        skinned(p, [(*q, z) for q in ring(part)], roofing(p, cover, part))


def rails(p, box, side, a, b, z, deep=0.030, rail="rail"):
    """balcony(), at level 1 without the inner faces of its ends, at level 2 only its front, for the shadow and the colour."""
    if p.level == 0:
        return balcony(p, box, side, a, b, z, deep, rail)
    at, long, _ = facing(box, side)
    u, v, low, high = long * a, long * b, z - 0.005, z + 0.024
    skin, end = ((rail, (v - u) * 0.9, 0.0), (rail, deep * 0.9, 0.3)) if rail == "rail" else (rail, rail)
    out = deep if p.level == 1 else 0.004
    skinned(p, [at(u, -out, low), at(v, -out, low), at(v, -out, high), at(u, -out, high)], skin)
    if p.level == 1:
        skinned(p, [at(v, -out, low), at(v, 0, low), at(v, 0, high), at(v, -out, high)], end)
        skinned(p, [at(u, 0, low), at(u, -out, low), at(u, -out, high), at(u, 0, high)], end)
        skinned(p, [at(u, -out, z), at(v, -out, z), at(v, 0, z), at(u, 0, z)], ("concrete", 0.1, 0.1))
        skinned(p, [at(v, 0.0015 - out, z), at(u, 0.0015 - out, z), at(u, 0.0015 - out, high), at(v, 0.0015 - out, high)], skin)


def yard_line(p, a, b, wall, high=0.036, gates=()):
    """Yard wall; court() with its coping close up, two bare faces and the leaves of the gate at level 1."""
    if p.level == 0:
        return court(p, [a, b], wall, high, gates)
    for c, d in ((a, b), (b, a)) if p.level == 1 else ():
        upright(p, *beside(c, d, 0.0008), -0.03, high, sunk(plain(p, wall, math.dist(a, b), high), -0.03, high))
        for _, f, wide_, leaf_ in gates:
            w = wide_ / 2 / math.dist(a, b)
            f = f if c == a else 1 - f
            upright(p, *beside(along(c, d, f - w), along(c, d, f + w), 0.004), -0.03, high, leaf_)


def hut_on_roof(p, box, z, high, wall, cover, doors="f", k=3):
    """Wash-house or maid's room on a roof, its slab standing out a little."""
    x0, y0, x1, y1 = box
    crate(p, *box, z, z + high, plain(p, wall, x1 - x0, high))
    if p.level:
        skinned(p, [(*q, z + high) for q in ring(box)], roofing(p, cover, box))
    else:
        lid = x0 - 0.007, y0 - 0.010, x1 + 0.007, y1 + 0.007
        crate(p, *lid, z + high, z + high + 0.006, "concrete", roofing(p, cover, lid), under="concrete")
    picture(p, box, doors, 0.3, z, 0.026, 0.044, cell("entries", k, 16), 0.002)


def front_row(p, a, b, z0, z1, pictures):
    """Ground floor of shops and gates side by side, from pictures of the strip "wide"."""
    n = len(pictures)
    for k, name in enumerate(pictures):
        c, d = along(a, b, k / n), along(a, b, (k + 1) / n)
        upright(p, c, d, z0, z1, sunk((*cell("wide", name, 8)[:3], (0.0, 1.0)), z0, z1))


def fascia(p, box, side, z, high=0.008, skin="concrete", out=0.003):
    """Band along a whole side: the edge of a floor slab."""
    picture(p, box, side, 0.5, z, facing(box, side)[1], high, skin, out)


def ground(p):
    """Street and yard, all paved."""
    e = 0.428
    patch(p, [(-e, -e), (e, -e), (e, e), (-e, e)], "gravel", far=True)


# ---------------------------------------------------------------- walk-up blocks

G = 0.068  # height of the shops


def walkup(p, box, wall, storeys, cover, blank, shops, over=0.030):
    """Block of flats whose upper storeys stand out over the pavement; returns the height of its roof."""
    x0, y0, x1, y1 = box
    L, low = p.level, (x0, y0 + over, x1, y1)
    top = G + storeys * STOREY
    z0 = 0.0 if L == 0 else -0.03
    if L == 0:
        crate(p, *low, DEEP, 0.0, "concrete")
    front_row(p, (x0, low[1]), (x1, low[1]), z0, G, shops)
    walls(p, low, z0, G, wall, 1, blank, skip="f")
    walls(p, box, G, top + (RIM if L else 0), wall, storeys, blank)
    skinned(p, [(*q, G) for q in ring((x0, y0, x1, low[1]))[::-1]], ("concrete", 0.2, 0.1))
    crown(p, box, top, wall, cover)
    if L == 0:
        for f in (0.03, 0.5, 0.97):  # posts under the overhang
            x = x0 + (x1 - x0) * f
            crate(p, x - 0.005, y0 + 0.003, x + 0.005, y0 + 0.013, -0.03, G, ("concrete", 0.02, 0.2))
    return top


def flat_front(p, box, storeys, spans, rail, k=11):
    """Balconies with a glazed door behind each, on every upper storey."""
    for j in range(storeys):
        for i, (a, b) in enumerate(spans):
            z = G + j * STOREY
            picture(p, box, "f", (a + b) / 2, z + 0.001, 0.040, 0.050, cell("panes", k, 16), 0.002)
            rails(p, box, "f", a, b, z + 0.002, 0.030, rail)


def pair(p):
    """Two walk-up blocks a passage apart: four storeys with a stair tower in front, and three storeys, deeper, of bare brick.
    Shops below, washing and tanks on the roofs, behind them a row of garages and the yard."""
    L = p.level
    a, b = (-0.425, -0.340, -0.045, 0.060), (0.020, -0.345, 0.420, 0.150)
    ground(p)
    # The higher block, green, its stair in a tower.
    top = walkup(p, a, "sage", 3, "felt", "r", (4, 5, 3, 4))
    flat_front(p, a, 3, ((0.03, 0.40), (0.60, 0.97)), "rail")
    m, z = (a[0] + a[2]) / 2, top + 0.058
    tower = m - 0.032, a[1] - 0.012, m + 0.032, a[1] + 0.110
    for j in range(4 if L < 2 else 0):
        low, high = (G + (j - 1) * STOREY, G + j * STOREY) if j else (-0.03, G)
        upright(p, (tower[0], tower[1]), (tower[2], tower[1]), low, high, cell("panes", 5, 16) if j else sunk(plain(p, "cream", 0.064, G), low, high))
    base = -0.03 if L == 0 else G
    bare = plain(p, "cream", 0.12, 0.10)
    if L == 2:
        crate(p, *tower, G, z, bare, "concrete")
    else:
        upright(p, (tower[0], tower[1]), (tower[2], tower[1]), top, z, bare)
        crate(p, *tower, base, top, bare, skip="fb")  # up to the roof
        crate(p, tower[0], tower[1], tower[2], tower[3], top, z, bare, None if L == 0 else "concrete", skip="f")
        if L == 0:
            crate(p, tower[0] - 0.007, tower[1] - 0.007, tower[2] + 0.007, tower[3] + 0.007, z, z + 0.007, "concrete", "concrete", under="concrete")
        else:
            crate(p, *tower, -0.03, G, bare, skip="fb")
        picture(p, tower, "f", 0.5, 0.0, 0.040, 0.054, cell("entries", 6, 16), 0.002)
        picture(p, tower, "b", 0.5, top, 0.028, 0.046, cell("entries", 3, 16), 0.002)
    # Roof of the higher block.
    pier = (-0.330, -0.030, -0.250, 0.020)
    if L < 2:
        crate(p, *pier, top, top + 0.030, plain(p, "sage", 0.08, 0.03), "concrete")
    tank(p, -0.312, -0.005, top + 0.030, "concrete", 0.019, 0.036)
    tank(p, -0.268, -0.005, top + 0.030, "concrete", 0.019, 0.036)
    hut_on_roof(p, (-0.150, -0.060, -0.065, 0.030), top, 0.052, "cream", "rust", "l")
    lines(p, (-0.395, -0.150), (-0.255, -0.170), top, 0)
    if L == 0:
        lines(p, (-0.395, -0.220), (-0.300, -0.232), top, 3)
        aerial(p, -0.385, 0.020, top, 0.070)
        aerial(p, -0.075, -0.280, top, 0.060)
    # The lower and deeper block, brick between bands of concrete.
    low = walkup(p, b, "newbrick", 2, "terrace", "l", (4, 5, 4, 1))
    flat_front(p, b, 2, ((0.04, 0.46), (0.54, 0.96)) if L == 0 else ((0.04, 0.96),), plain(p, "orange", 0.16, 0.03))
    if L < 2:
        for j in range(3):
            for side in "fr" if L else "frb":
                fascia(p, b, side, G + j * STOREY - 0.005, 0.010)
    if L == 0:  # one tenant has glazed the balcony in
        at, wide_, _ = facing(b, "f")
        low_, high_, glass = G + STOREY + 0.024, G + 2 * STOREY - 0.004, cell("panes", 6, 16)
        panels_ = [((u, -0.029), (u + 0.1025, -0.029)) for u in (0.545, 0.6475, 0.75, 0.8525)] + [((0.955, -0.029), (0.955, 0.0)), ((0.545, 0.0), (0.545, -0.029))]
        for c, d in panels_:
            c, d = (at(wide_ * q[0], q[1], 0)[:2] for q in (c, d))
            upright(p, c, d, low_, high_, glass)
            upright(p, *beside(d, c, 0.0008), low_, high_, glass)
        skinned(p, [at(wide_ * u, v, high_) for u, v in ((0.54, -0.032), (0.96, -0.032), (0.96, 0.0), (0.54, 0.0))], cover_skin(p, "tin", 0.17, 0.03))
    # A roof terrace under tin, tanks on a frame, washing.
    hut_on_roof(p, (0.250, -0.050, 0.404, 0.070), low, 0.056, "cream", "felt", "f")
    if L < 2:
        o = [(0.246, -0.170, low + 0.046), (0.408, -0.170, low + 0.046), (0.408, -0.050, low + 0.054), (0.246, -0.050, low + 0.054)]
        slab(p, o, cover_skin(p, "tin", 0.13, 0.12))
        for x in (0.252, 0.402):
            rod(p, (x, -0.164, low), (x, -0.164, low + 0.046), 0.006, "steel")
    tank(p, 0.075, 0.095, low, "blue", 0.021, 0.036, legs=0.026 if L == 0 else 0)
    tank(p, 0.128, 0.095, low, "blue", 0.021, 0.036, legs=0.026 if L == 0 else 0)
    lines(p, (0.060, -0.270), (0.200, -0.240), low, 1)
    well_ = 0.090, -0.110, 0.165, 0.030  # light well for the bathrooms, its kerb and the dark below
    if L < 2:
        crate(p, *well_, low, low + 0.016, plain(p, "cream", 0.1, 0.03))
        skinned(p, [(*q, low + 0.016) for q in ring(well_)], ("concrete", 0.05, 0.1))
        skinned(p, [(*q, low + 0.0168) for q in ring((well_[0] + 0.007, well_[1] + 0.007, well_[2] - 0.007, well_[3] - 0.007))], dark(p))
    if L == 0:
        lines(p, (0.060, -0.170), (0.200, -0.140), low, 4)
        aerial(p, 0.300, 0.030, low + 0.060, 0.060)
        dish(p, 0.375, 0.120, low, 30)
    # Awnings over the shops, in the shade of the balconies.
    for box, f, k in ((a, 0.125, 9), (a, 0.875, 10), (b, 0.125, 11), (b, 0.62, 8)):
        awning(p, box, "f", f - 0.10, f + 0.10, 0.056, 0.034, k, poles=False)
    # Yard: garages, wash-house, a tree.
    garages = (-0.425, 0.300, -0.060, 0.420)
    if L < 2:
        crate(p, *garages, DEEP if L == 0 else -0.03, 0.058, sunk(plain(p, "grey", 0.36, 0.058), -0.03, 0.058), cover_skin(p, "tin", 0.36, 0.12), skip="f")
        front_row(p, (garages[0], garages[1]), (garages[2], garages[1]), -0.03, 0.058, (0, 2, 0, 1))
        rear = (0.120, 0.150, 0.420, 0.270)
        crate(p, *rear, DEEP if L == 0 else -0.03, 0.062, sunk(plain(p, "cream", 0.3, 0.062), -0.03, 0.062), cover_skin(p, "rust", 0.3, 0.12), skip="f")
        picture(p, rear, "b", 0.30, 0.0, 0.080, 0.050, cell("wide", 5, 8))
        picture(p, rear, "b", 0.75, 0.018, 0.034, 0.030, cell("panes", 12, 16))
    tree(p, 0.015, 0.345, 0.066, 1)
    tree(p, 0.350, 0.350, 0.056, 2)
    car(p, 0.190, 0.350, 82, 10)
    car(p, -0.330, -0.405, 90, 1)
    car(p, 0.260, -0.408, 91, 9)
    if L == 0:
        car(p, -0.215, 0.235, 60, 4)
        lines(p, (-0.360, 0.150), (-0.140, 0.150), 0.0, 5)


# ---------------------------------------------------------------- the street row

def home(p, box, wall, high, cover, near, storeys=2, blank="", crowned=True):
    """One house of the row. near: side -> height of the neighbour that stands against it; only what rises above is drawn."""
    L, top = p.level, storeys * high
    hidden = "".join(near)
    if L == 0:
        crate(p, *box, DEEP, 0.0, "concrete", skip=hidden)
    walls(p, box, 0.0 if L == 0 else -0.03, top + (RIM if L else 0), wall, storeys, blank, skip=hidden)
    for side, there in near.items():
        end = top + (RIM if L else 0)
        if there - RIM < end - 0.002:  # the lower roof has no parapet on this side
            at, a, _ = facing(box, side)
            _bare(p, at, 0, a, there - RIM - 0.004, end, wall)
    if crowned:
        crown(p, box, top, wall, cover, "".join(s for s, there in near.items() if there > top + RIM + 0.001))
    return top


def wing(p, box, wall, cover, high=0.056, skip="", side="r"):
    """Kitchen and rooms behind a house, one storey, reached from the patio."""
    if p.level == 2:
        return
    z0 = DEEP if p.level == 0 else -0.03
    crate(p, *box, z0, high, sunk(plain(p, wall, 0.15, high), z0, high), cover_skin(p, cover, box[2] - box[0], box[3] - box[1]), skip=skip)
    picture(p, box, side, 0.30, 0.0, 0.028, 0.045, cell("entries", 1, 16))
    picture(p, box, side, 0.70, 0.018, 0.032, 0.026, cell("panes", 7, 16))


def row(p):
    """Joined houses of two storeys round a street corner, each its owner's colour; one of them is getting a third storey."""
    L = p.level
    ground(p)
    y0, y1, x0, x1 = -0.415, -0.165, 0.205, 0.435
    # x from, x to, wall, storey, roof
    front = ((-0.435, -0.275, "cream", 0.062, "felt"), (-0.275, -0.120, "pink", 0.069, "terrace"), (-0.120, 0.055, "grey", 0.064, "felt"),
             (0.055, 0.205, "turquoise", 0.060, "terrace"), (0.205, 0.435, "yellow", 0.067, "felt"))
    side = ((-0.165, 0.030, "brick", 0.062, "terrace"), (0.030, 0.220, "white", 0.066, "felt"), (0.220, 0.420, "sage", 0.061, "terrace"))
    rim = lambda q: 2 * q[3] + RIM
    boxes, tops = [], []
    for i, q in enumerate(front):
        near = {s: rim(front[j]) for s, j in (("l", i - 1), ("r", i + 1)) if 0 <= j < 5}
        if i == 4:
            near["b"] = rim(side[0])
        boxes.append((q[0], y0, q[1], y1))
        tops.append(home(p, boxes[-1], q[2], q[3], q[4], near, blank="l", crowned=i != 2))
    for i, q in enumerate(side):
        near = {"f": rim(side[i - 1] if i else front[4])}
        if i < 2:
            near["b"] = rim(side[i + 1])
        boxes.append((x0, q[0], x1, q[1]))
        tops.append(home(p, boxes[-1], q[2], q[3], q[4], near))
    # Two more that look to the street behind.
    r1, r2 = (-0.435, 0.215, -0.265, 0.420), (-0.265, 0.215, -0.095, 0.420)
    boxes += [r1, r2]
    tops.append(home(p, r1, "grey", 0.066, "felt", {"r": 2 * 0.061 + RIM}, blank="l"))
    tops.append(home(p, r2, "orange", 0.061, "terrace", {"l": 2 * 0.066 + RIM}, blank="r"))
    cream, pink, grey, blue, yellow, brick, white, sage, _, _ = boxes

    # Street doors, garages, shops.
    for box, s, f, k in ((cream, "f", 0.68, 0), (grey, "f", 0.30, 1), (blue, "f", 0.32, 5), (yellow, "f", 0.70, 4), (yellow, "r", 0.36, 5), (white, "r", 0.70, 0), (sage, "r", 0.30, 6), (r1, "b", 0.70, 1), (r2, "b", 0.35, 0)):
        picture(p, box, s, f, 0.0, 0.082, 0.053, cell("wide", k, 8), 0.003)
    for box, s, f, k in ((cream, "f", 0.20, 5), (pink, "f", 0.50, 12), (grey, "f", 0.80, 1), (blue, "f", 0.84, 4), (brick, "r", 0.50, 6), (white, "r", 0.22, 5), (sage, "r", 0.80, 1), (r1, "b", 0.20, 3), (r2, "b", 0.82, 4)):
        door(p, box, s, f, k)
    awning(p, yellow, "f", 0.48, 0.92, 0.062, 0.036, 10, poles=False)
    awning(p, yellow, "r", 0.18, 0.56, 0.062, 0.022, 10, poles=False)
    # Balconies, each house with its own.
    red, lime = plain(p, "newbrick", 0.12, 0.03), plain(p, "white", 0.12, 0.03)
    for box, s, a, b, z, rail in ((cream, "f", 0.10, 0.90, 0.062, "rail"), (pink, "f", 0.20, 0.80, 0.069, red), (blue, "f", 0.08, 0.92, 0.060, lime), (yellow, "f", 0.06, 0.40, 0.067, "rail"), (white, "r", 0.12, 0.88, 0.066, red)):
        deep = 0.026 if s == "f" else 0.020
        picture(p, box, s, (a + b) / 2, z + 0.002, 0.036, 0.050, cell("panes", 11, 16), 0.002)
        rails(p, box, s, a, b, z, deep, rail)
    if L == 0:
        for box, s, z in ((pink, "f", 0.069), (brick, "r", 0.062), (sage, "r", 0.061), (yellow, "r", 0.067), (blue, "b", 0.060), (r1, "b", 0.066), (r2, "b", 0.061)):
            fascia(p, box, s, z - 0.004, 0.007)

    # The house that is being raised: brick front room under its new slab, the walls behind it half way up.
    z, room = tops[2], (grey[0], grey[1], grey[2], -0.285)
    if L == 2:
        z += RIM
        skinned(p, [(*q, z) for q in ring(grey)], roofing(p, "felt", grey))
        crate(p, *room, z, z + 0.060, plain(p, "newbrick", 0.17, 0.06), "concrete")
    else:
        z += RIM if L else 0
        skinned(p, [(*q, z) for q in ring((grey[0], room[3], *grey[2:]))], roofing(p, "felt", grey))
        crate(p, *room, z, z + 0.060, plain(p, "newbrick", 0.17, 0.06), None)
        lid = room[0] - 0.004, room[1] - 0.012, room[2] + 0.004, room[3] + 0.004
        crate(p, *lid, z + 0.060, z + 0.069, "concrete", "concrete", under="concrete" if L == 0 else None)
        for f in (0.27, 0.73):
            picture(p, room, "f", f, z + 0.014, 0.040, 0.034, cell("panes", 10, 16), 0.002)
        picture(p, room, "b", 0.4, z, 0.032, 0.046, cell("entries", 9, 16), 0.002)
        unfinished(p, [(grey[2] - 0.0005, room[3]), (grey[2] - 0.0005, grey[3] - 0.0005), (grey[0] + 0.0005, grey[3] - 0.0005), (grey[0] + 0.0005, room[3])], z, ([0.044, 0.030], [0.022, 0.022, 0.034], [0.034, 0.050]))
        for x in (lid[0] + 0.012, lid[2] - 0.012):
            for y in (lid[1] + 0.012, lid[3] - 0.012) if L == 0 else (lid[1] + 0.012,):
                bars(p, x, y, z + 0.069, 0.036)
    if L == 0:
        for x in (-0.105, -0.032, 0.040):  # scaffold of poles before the front
            rod(p, (x, y0 - 0.030, -0.03), (x, y0 - 0.030, z + 0.050), 0.005, "wood")
        for h in (0.062, 0.128):
            slab(p, [(-0.118, y0 - 0.034, h), (0.052, y0 - 0.034, h), (0.052, y0 - 0.012, h), (-0.118, y0 - 0.012, h)], ("wood", 0.3, 0.1))
        crate(p, -0.075, -0.255, -0.045, -0.230, z, z + 0.016, ("brick", 0.04, 0.55), ("brick", 0.04, 0.55))  # bricks for the next wall
        straw(p, -0.010, -0.215, 0.018, 0.012, "gravel")

    # Roofs: wash-houses, tanks, washing.
    hut_on_roof(p, (-0.420, -0.255, -0.345, -0.180), tops[0], 0.050, "cream", "rust", "r")
    hut_on_roof(p, (0.330, 0.120, 0.420, 0.200), tops[6], 0.052, "white", "tin", "l")
    tank(p, -0.300, -0.200, tops[0], "concrete", 0.018, 0.034)
    tank(p, -0.150, -0.200, tops[1], "blue", 0.020, 0.034, legs=0.022 if L == 0 else 0)
    tank(p, 0.250, 0.385, tops[7], "concrete", 0.018, 0.034)
    lines(p, (0.245, -0.290), (0.400, -0.310), tops[4], 1)
    if L == 0:
        lines(p, (-0.255, -0.320), (-0.140, -0.330), tops[1], 2)
        lines(p, (-0.415, 0.310), (-0.290, 0.300), tops[8], 4)
        aerial(p, -0.385, -0.215, tops[0] + 0.054, 0.056)
        aerial(p, 0.100, -0.380, tops[3], 0.066)
        aerial(p, -0.130, 0.250, tops[9], 0.060)
        tank(p, 0.175, -0.200, tops[3], "steel", 0.018, 0.034)
        tank(p, 0.245, 0.000, tops[5], "black", 0.019, 0.032)
        tank(p, -0.235, 0.250, tops[9], "blue", 0.018, 0.032)

    # Patios behind, divided by walls and wings.
    wing(p, (-0.435, y1, -0.345, 0.060), "cream", "rust", skip="f")
    wing(p, (-0.120, y1, -0.030, 0.090), "brick", "tin", skip="f")
    if L < 2:
        for a, b in (((-0.198, y1), (-0.198, 0.215)), ((0.080, y1), (0.080, 0.415)), ((-0.095, 0.410), (x0, 0.410))):
            yard_line(p, a, b, "brick", 0.036, ((0, 0.72, 0.070, cell("wide", 6, 8)),) if a[1] > 0 else ())
        for box in ((-0.345, y1, -0.200, 0.040), (0.084, y1, x0, 0.100)) if L == 0 else ():
            covered(p, [(*q, 0.004) for q in ring(box)], "terrace")
    tree(p, -0.262, 0.125, 0.056, 1)
    tree(p, 0.140, 0.200, 0.066, 3)
    if L == 0:
        shrub(p, 0.020, 0.340, 0.022)
    car(p, 0.020, 0.200, 4, 5)


def build(variant):
    """Homes of clerks, teachers and shopkeepers from Mexico City to Montevideo, 1946 to about 2000: walk-up flats and a row of town houses."""
    def one(sheet, level):
        p = Part(sheet, level)
        (pair, row)[variant - 1](p)
        return p.done()
    return one
