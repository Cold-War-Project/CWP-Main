"""Signs of the world: war goals, treaty articles, strategies of other governments, principles of power blocs,
traits of states and the weather of the harvest."""
import numpy as np

from base import WEST, ring
from paint import Tex, clip, rgb, round_box
from signs import (LAND, Pen, SIGNS, bolt, cloud, flames, glyph, house, join, land, less, meet, over, pawn, person,
                   porthole, register, several, shield, sign, snowflake, star, sun, tex, wheat)


# --- war goals and treaties -------------------------------------------------------------------------------
@sign
def breakaway(p):
    """A part of the country leaves; it is the lamp."""
    stays, leaves = Pen(p.x + 4, p.y - 2), Pen(p.x - 6, p.y + 4)
    crack = lambda q: q.poly((-20, -20), (54, -20), (44, 28), (60, 44), (46, 62), (58, 120), (-20, 120))
    return [("a", meet(stays.poly(*LAND, r=2), crack(stays))), ("c", less(leaves.poly(*LAND, r=2), crack(leaves)))]


# --- what other governments are after --------------------------------------------------------------------
@sign
def alike(p):
    """One person counts as much as the other."""
    return join(*[person(p.at(x, 33, 0.62)) * 0.62 for x in (26, 74)], p.rect(20, 69, 80, 78, 1), p.rect(20, 87, 80, 96, 1))


def borders(p, outward):
    """Arrows on all four sides: the country grows, or draws itself together."""
    tip, base = (0, 18) if outward else (20, 2)
    arrows = [p.at(50, 50, 1, a).poly((50, tip), (68, base), (32, base)) for a in (0, 90, 180, 270)]
    return [("a", land(p.at(50, 50, 0.55 if outward else 0.50)) * (0.55 if outward else 0.50)), ("c", join(*arrows))]


SIGNS.update(growing_land=lambda p: borders(p, True), firm_land=lambda p: borders(p, False))


@sign
def pawn_shield(p):
    """A subject that guards what is left to it."""
    return less(shield(p), pawn(p.at(50, 45, 0.60)) * 0.60)


# --- principles of power blocs -----------------------------------------------------------------------------
@sign
def pincer(p):
    """Two columns close behind the enemy."""
    def arm(q):
        return join(q.bow(50, 52, 39, 12, 200, 312), q.poly((44, 9), (28, 37), (10, 13)))
    return [("a", join(arm(p), arm(Pen(100 - p.x, p.y)))), ("c", p.disc(50, 53, 15))]


@sign
def badge(p):
    """Police."""
    return less(glyph("police-badge", p), star(p.at(50, 47, 0.54)) * 0.54)


@sign
def tin(p):
    """Food that is the same everywhere."""
    body = join(p.rect(16, 18, 84, 86), p.egg(50, 86, 34, 11))
    top = p.egg(50, 15, 34, 11)
    return join(top, less(body, top - 5, wheat(p.at(50, 62, 0.56)) * 0.56))


@sign
def canon(p):
    """Two people with one book."""
    q = Pen(50 - np.abs(p.x - 50), p.y)
    page = q.poly((8, 41), (18, 35), (30, 34), (40, 38), (47, 45), (47, 100), (39, 94), (29, 91), (18, 92), (8, 97), r=1)
    lines = [q.line((17, y), (29, y - 1), (38, y + 4), w=5) for y in (52, 64, 76)]
    return join(q.disc(27, 17, 14), less(page, *lines))


@sign
def boom_up(p):
    """The barrier at the border is open."""
    q = p.at(18, 66, 1, -48)
    bar = less(q.rect(50, 39, 154, 61, 2), *[q.poly((x + 7, 36), (x + 19, 36), (x + 9, 64), (x - 3, 64)) for x in (86, 120)])
    post = join(p.rect(0, 56, 36, 98, 2), p.disc(18, 66, 18))
    return [("a", post), ("c", less(bar, post - 5))]


@tex(*[f"icons/principles_icons/principle_tier_{n}.dds" for n in (1, 2, 3)], size=(208, 208))
def tier(w, h, name):
    """The plate a principle lies on: one, two or three of the lamps in its upper edge burn."""
    t = Tex(w, h, ss=2)
    d = round_box(t.x, t.y, 6, 6, w - 6, h - 6, 15)
    inside, v = clip(0.5 - d * t.ss), (t.y / h)[..., None]
    t.over("#000000", 0.7 * np.exp(-np.square(np.maximum(d, 0) / 4)))
    t.over(rgb("#2C2E2D") * (1 - v) + rgb("#0F1010") * v, inside)
    for i in range(3):
        x = 6 + 196 / 6 * (2 * i + 1)
        lamp = round_box(t.x, t.y, x - 28, -9, x + 28, 23, 2)
        if i < int(name[-5]):
            t.over(WEST, inside * 0.40 * np.exp(-np.maximum(lamp, 0) / 20))
            t.over(WEST, inside * clip(0.5 - lamp * t.ss))
        else:
            t.over("#070808", inside * clip(0.5 - lamp * t.ss))
    ring(t, d + 2.5, 5, 0.80, 0.30)
    return t


# --- landscapes ----------------------------------------------------------------------------------------------
def landscape(fn):
    """A view through a round window: the land fills the glass, the rim is the lamp."""
    def drawn(p):
        return [("c", porthole(p)), ("a", meet(p.disc(50, 50, 38), fn(p.at(50, 50, 0.76)) * 0.76))]
    SIGNS[fn.__name__] = drawn
    return fn


def water(p, *lines):
    return join(*[p.wave(-2, 102, y, y + 8, 3, 2.5) for y in lines])


@landscape
def desert(p):
    cactus = join(p.line((50, 80), (50, 24), w=16), p.line((50, 60), (29, 60), (29, 42), w=11),
                  p.line((50, 52), (71, 52), (71, 34), w=11))
    return join(cactus, p.disc(23, 24, 9), p.poly((-9, 80), (30, 72), (62, 74), (109, 84), (109, 109), (-9, 109)))


@landscape
def fjord(p):
    left = p.poly((-9, -9), (22, 2), (32, 26), (42, 42), (45, 64), (-9, 64), r=1)
    right = p.poly((109, -9), (84, -2), (71, 18), (65, 40), (56, 64), (109, 64), r=1)
    return join(left, right, water(p, 71, 86))


@landscape
def fertile(p):
    """Something grows at once."""
    leaves = [p.at(50, 50, 1, 0, s < 0).egg(72, 28, 24, 13, -28) for s in (-1, 1)]
    return join(*leaves, p.line((50, 80), (50, 38), w=8), 68 - p.y)


@landscape
def grassland(p):
    blades = [p.poly((x - 6, 80), (x + 6, 80), (tx, ty), r=0.5) for x, tx, ty in
              ((18, 5, 42), (31, 19, 24), (44, 40, 8), (57, 63, 14), (70, 84, 28), (83, 97, 46))]
    return join(*blades, 76 - p.y)


@landscape
def dam(p):
    """High water, the wall, low water, and the current it makes."""
    lake = less(meet(34 - p.y, p.x - 35), p.wave(-9, 40, 46, 53, 3, 1))
    wall = p.poly((40, 14), (57, 14), (84, 109), (40, 109), r=1)
    return join(lake, wall, p.rect(88, 82, 120, 90), bolt(p.at(80, 34, 0.50)) * 0.50)


@landscape
def reeds(p):
    stalks = [join(p.line((x, 84), (x, y), w=6), p.rect(x - 7, y - 22, x + 7, y + 12, 7)) for x, y in ((36, 32), (62, 48))]
    leaves = [p.poly((46, 84), (56, 84), (90, 26), r=0.5), p.poly((14, 84), (25, 84), (12, 40), r=0.5)]
    return join(over(join(*stalks), join(*leaves), 4), water(p, 76, 90))


@landscape
def river(p):
    """Winds towards us out of the hills."""
    y = np.linspace(36, 108, 27)
    mid = 50 + (7 + 0.26 * (y - 36)) * np.sin((y - 36) / 52 * 2 * np.pi)
    half = 2.5 + 0.20 * (y - 36)
    bed = p.poly(*zip(mid - half, y), *zip((mid + half)[::-1], y[::-1]))
    return less(join(38 - p.y, p.egg(20, 40, 28, 16), p.egg(82, 40, 30, 24)), bed)


@landscape
def narrows(p):
    """A ship between two coasts."""
    left = p.poly((-9, 26), (8, 20), (20, 40), (25, 68), (-9, 68), r=1)
    right = p.poly((109, 22), (94, 14), (81, 38), (75, 68), (109, 68), r=1)
    ship = join(p.poly((31, 48), (69, 48), (61, 68), (39, 68), r=1), p.rect(40, 30, 60, 44), p.rect(46, 14, 54, 32))
    return join(left, right, ship, water(p, 75, 90))


@landscape
def parched(p):
    """The sun stands over ground that has cracked."""
    cracks = [p.line(*q, w=6) for q in (((48, 44), (42, 62), (56, 78), (50, 104)), ((42, 62), (18, 72), (4, 90)),
                                        ((56, 78), (80, 70), (98, 80)), ((18, 72), (20, 44)), ((80, 70), (76, 44)))]
    rays = [p.at(68, 44, 1, a).rect(46, 9, 54, 22) for a in (-66, -33, 0, 33)]
    return join(less(52 - p.y, *cracks), meet(p.disc(68, 44, 20), p.y - 46), *rays)


@landscape
def wilted(p):
    stem = join(p.line((44, 82), (42, 56), (46, 36), (57, 25), (69, 29), (74, 42), w=8),
                p.line((43, 62), (31, 53), (23, 60), w=7))
    return join(stem, p.egg(75, 54, 9.5, 16), p.egg(20, 67, 8, 12, 10), 80 - p.y)


@landscape
def quake(p):
    """One crack runs through the house and the ground."""
    crack = p.line((52, -6), (44, 26), (56, 44), (42, 62), (56, 80), (46, 110), w=7)
    return less(join(house(p.at(50, 36, 0.72)) * 0.72, 74 - p.y), crack)


@landscape
def seismogram(p):
    """Ground or air that never rests."""
    return p.line((-9, 50), (12, 50), (22, 34), (34, 80), (48, 8), (62, 92), (74, 26), (84, 62), (90, 50), (109, 50), w=9)


@landscape
def flooded(p):
    return over(water(p, 62, 80), meet(house(p.at(50, 38, 0.80)) * 0.80, p.y - 64), 5)


@landscape
def waterfall(p):
    """The river goes over an edge."""
    rock = p.poly((-9, 50), (36, 50), (40, 66), (34, 80), (40, 109), (-9, 109), r=1)
    fall = [join(p.line((-9, 50 - r), (40, 50 - r), w=11), p.bow(40, 50, r, 11, 0, 90),
                 p.line((40 + r, 50), (40 + r, 82), w=11)) for r in (18, 36)]
    return join(rock, *fall, p.disc(52, 98, 12), p.disc(68, 94, 15), p.disc(88, 98, 14))


@landscape
def summit(p):
    ridge = p.poly((-9, 96), (36, 16), (55, 52), (69, 34), (112, 100), (112, 120), (-9, 120), r=1)
    return less(ridge, p.line((10, 54), (26, 44), (36, 55), (46, 43), (58, 58), w=6))


@sign
def hot_spring(p):
    steam = [p.line(*[(x + 5 * np.sin((y - 4) / 50 * 2 * np.pi), y + dy) for y in range(4, 55, 5)], w=9)
             for x, dy in ((28, 8), (50, 0), (72, 8))]
    return join(*steam, p.bow(50, 60, 45, 11, 104, 256, 34))


# --- plants, animals and what the ground holds ---------------------------------------------------------------
def pine(p):
    tiers = [p.poly((50, y), (50 + w, y + h), (50 - w, y + h), r=1) for y, w, h in ((2, 25, 34), (21, 33, 39), (43, 41, 42))]
    return join(*tiers, p.rect(43, 84, 57, 99))


@sign
def woods(p):
    return several(p, pine, ((21, 58, 0.72), (79, 58, 0.72), (50, 47, 0.92)))


@sign
def miners(p):
    """Hammer and pick, the sign for a mine on every map."""
    a, b = p.at(50, 50, 1, 45), p.at(50, 50, 1, -45)
    hammer = join(a.rect(44.5, 10, 55.5, 114, 2), a.rect(27, -6, 73, 18, 2))
    head = meet(less(b.disc(50, 50, 54), b.disc(50, 74, 66)), 4 - b.x, b.x - 96)
    return over(hammer, join(b.rect(44.5, 0, 55.5, 114, 2), head), 4.5)


@sign
def catch(p):
    """Fish."""
    body = meet(p.disc(42, 84, 52), p.disc(42, 16, 52))
    tail = p.poly((74, 50), (99, 24), (92, 50), (99, 76), r=1)
    return join(less(body, p.disc(18, 45, 4.5), p.bow(20, 50, 16, 5, 50, 130)), less(tail, body - 1))


@sign
def mosquito(p):
    q = Pen(50 - np.abs(p.x - 50), p.y)
    legs = [q.line((46, 36), (28, 26), (20, 4), w=5), q.line((45, 41), (18, 40), (2, 24), w=5),
            q.line((45, 46), (20, 58), (6, 92), w=5)]
    wing = less(q.egg(31, 70, 9, 25, 28), p.egg(50, 68, 8, 24) - 4, *[d - 3.4 for d in legs])
    return join(p.egg(50, 70, 7.5, 24), p.disc(50, 40, 10.5), p.disc(50, 25, 7), p.line((50, 22), (50, 0), w=5), *legs, wing)


@sign
def plague_disc(p):
    """The whole window is red."""
    return less(p.disc(50, 50, 50), mosquito(p.at(50, 50, 0.80)) * 0.80)


@sign
def locust(p):
    body = p.poly((14, 50), (22, 38), (40, 36), (99, 62), (97, 70), (62, 70), (34, 68), (17, 63), r=2)
    knee = join(p.poly((46, 66), (58, 70), (79, 24), (71, 18), r=2), p.line((75, 22), (92, 90), (99, 92), w=6.5))
    feet = join(p.line((26, 66), (18, 90), w=6.5), p.line((42, 68), (38, 90), w=6.5), p.line((20, 42), (4, 18), w=5.5))
    return join(over(knee, body, 4), feet)


@sign
def blight(p):
    """A leaf eaten by disease."""
    q = p.at(54, 46, 1, 45)
    leaf = less(meet(q.disc(18, 46, 62), q.disc(82, 46, 62)), q.disc(80, 70, 9))
    spots = [q.disc(x, y, r) for x, y, r in ((36, 30, 7), (63, 38, 8), (37, 62, 8))]
    return join(less(leaf, q.line((50, 14), (50, 100), w=4.5), *spots), q.line((50, 88), (50, 116), w=9))


@sign
def shrine(p):
    """A famous or holy place, whoever built it."""
    dome = join(meet(p.egg(50, 44, 29, 31), p.y - 42), p.rect(47, 2, 53, 18, 2))
    hall = less(p.rect(14, 57, 86, 88), p.rect(38, 74, 62, 99), p.disc(50, 74, 12))
    return join(dome, p.rect(16, 46, 84, 53), hall, p.rect(4, 92, 96, 99))


@sign
def mast(p):
    """A transmitter and its waves."""
    tower = join(p.line((50, 30), (29, 98), w=7), p.line((50, 30), (71, 98), w=7), p.line((41, 60), (59, 60), w=6),
                 p.line((35, 80), (65, 80), w=6))
    return [("a", join(tower, p.disc(50, 26, 9))),
            ("c", join(*[p.bow(50, 26, r, 7, a, a + 80) for r in (23, 40) for a in (50, 230)]))]


@sign
def turbine(p):
    blades = [p.at(50, 38, 1, a).poly((46, 46), (54, 46), (57, 32), (51, 4), (48, 4), (45, 30), r=1) for a in (0, 120, 240)]
    tower = p.poly((47.5, 40), (52.5, 40), (56, 99), (44, 99))
    return join(p.disc(50, 38, 7), over(join(*blades), tower, 4))


@sign
def solar(p):
    panel = p.poly((4, 86), (24, 46), (98, 46), (78, 86))
    cuts = [p.line((x + 23, 44), (x + 1, 88), w=4.5) for x in (25.5, 50)] + [p.line((10, 66), (92, 66), w=4.5)]
    return join(less(panel, *cuts), p.rect(46, 86, 54, 99), sun(p.at(26, 20, 0.44)) * 0.44)


# --- weather ---------------------------------------------------------------------------------------------------
def above(p):
    return cloud(p.at(50, 36, 0.92)) * 0.92


@sign
def hail(p):
    return join(above(p), *[p.disc(x, y, 7) for x, y in ((20, 72), (50, 70), (80, 72), (35, 90), (65, 90))])


@sign
def showers(p):
    drop = lambda x, y: join(p.disc(x, y, 7.5), p.poly((x, y - 18), (x + 6.8, y - 3), (x - 6.8, y - 3)))
    return join(above(p), drop(24, 82), drop(50, 92), drop(76, 82))


@sign
def downpour(p):
    return join(above(p), *[p.line((x, 62), (x - 15, 98), w=8) for x in (28, 46, 64, 82)])


def thermometer(p, empty):
    return less(join(p.rect(17, 3, 39, 72, 11), p.disc(28, 78, 20)), p.rect(24.5, 11, 31.5, empty, 3))


@sign
def heat(p):
    return join(thermometer(p, 22), sun(p.at(72, 32, 0.56)) * 0.56)


@sign
def chill(p):
    return join(thermometer(p, 66), snowflake(p.at(72, 32, 0.60)) * 0.60)


@sign
def wildfire(p):
    outer, _ = flames(p, 1)
    return less(outer, pine(p.at(50, 66, 0.52)) * 0.52)


register("world.tsv")
