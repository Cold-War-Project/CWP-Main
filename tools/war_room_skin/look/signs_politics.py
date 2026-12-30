"""Signs of politics: interest groups, their traits, convictions, parties, power blocs and religions."""
import numpy as np

from signs import INKS, Pen, SIGNS, join, less, meet, over, picture, register, several, sign, tex

# Players know the interest groups by their colours (common/interest_groups), here as bright as lamps.
INKS.update(army="#C4AA84", faith="#6FBDBB", business="#E68F5B", learned="#F0C552", estate="#A79BE8", office="#6F9FE0",
            fields="#7CC26F", labour="#EA6A63", files="#D989C4")


def rays(p, x, y, a, b, turns, w):
    """Rays round x, y, from a to b units away; turns in degrees, 0 points upwards."""
    at = lambda i, r: (x + r * np.sin(np.radians(i)), y - r * np.cos(np.radians(i)))
    return join(*[p.line(at(i, a), at(i, b), w=w) for i in turns])


# --- interest groups ------------------------------------------------------------------------------
@sign
def brass_cap(p):
    """Those who command."""
    top = p.poly((3, 40), (20, 15), (50, 6), (80, 15), (97, 40), (80, 56), (20, 56), r=3)
    visor = meet(p.egg(50, 76, 39, 22), 80 - p.y)
    return join(less(top, SIGNS["star"](p.at(50, 33, 0.40)) * 0.40), p.rect(18, 62, 82, 76, 2), visor)


@sign
def barnyard(p):
    """A large farm: barn and silo."""
    barn = p.poly((36, 95), (36, 55), (44, 36), (67, 20), (90, 36), (98, 55), (98, 95), r=1)
    braces = join(p.line((53, 61), (81, 95), w=6), p.line((81, 61), (53, 95), w=6))
    silo = join(p.rect(3, 24, 30, 95, 1), meet(p.disc(16.5, 24, 14.5), p.y - 26))
    silo = less(silo, p.rect(0, 40, 40, 45), p.rect(0, 59, 40, 64))
    return join(less(barn, less(p.rect(53, 61, 81, 100), braces)), silo)


@sign
def white_collar(p):
    """Those who work in offices and shops: collar and tie."""
    flap = lambda s: p.poly((50 + s * 5, 24), (50 + s * 22, 4), (50 + s * 44, 24), (50 + s * 30, 52), r=2)
    knot = p.poly((40, 27), (60, 27), (57, 43), (43, 43), r=1)
    blade = p.poly((43, 48), (57, 48), (68, 82), (50, 99), (32, 82), r=1)
    return over(join(knot, blade), join(flap(-1), flap(1)), 5)


@sign
def filing_cabinet(p):
    """The apparatus: a filing cabinet with three drawers, each with a label and a handle."""
    drawers = [less(p.rect(25, y, 75, y + 24, 1.5), p.rect(42, y + 5, 58, y + 9.5), p.rect(37, y + 14, 63, y + 18.5))
               for y in (8, 36, 64)]
    return join(less(p.rect(18, 1, 82, 95, 3), p.rect(22.5, 5.5, 77.5, 90.5, 1)), *drawers, p.rect(22, 94, 33, 100), p.rect(67, 94, 78, 100))


@sign
def ripe_ear(p):
    """A heavy ear of grain between its leaves."""
    q = Pen(50 + np.abs(p.x - 50), p.y)
    d = p.poly((46, 74), (54, 74), (55, 100), (45, 100), r=0.5)
    for h in (66, 46, 26):
        d = over(q.egg(65, h, 10, 17, 36), d, 3.6)
    ear = over(p.egg(50, 11, 9.5, 14), less(d, p.rect(48.2, 0, 51.8, 72)), 3.6)
    leaf = q.poly((54, 99), (60, 82), (74, 67), (97, 54), (93, 74), (79, 90), r=1.5)
    return join(ear, less(leaf, ear - 4.5))


@sign
def company_town(p):
    """The works and the head office."""
    hall = p.poly((1, 95), (1, 53), (20, 67), (20, 53), (39, 67), (39, 53), (54, 64), (54, 95))
    tower = less(p.rect(58, 5, 98, 95, 1), *[p.rect(x, y, x + 9, y + 13) for x in (66, 81) for y in (16, 39, 62)])
    return join(less(hall, p.rect(11, 76, 24, 86), p.rect(32, 76, 45, 86)), tower)


@sign
def union_fist(p):
    """The fist of labour round a wrench."""
    q = p.at(50, 50, 1.0, 38)
    jaw = less(q.disc(50, 0, 22), q.rect(41, -30, 59, 3))
    foot = less(q.disc(50, 106, 15), q.disc(50, 107, 5.5))
    tool = join(jaw, foot, q.rect(42, 14, 58, 96))
    hand = SIGNS["fist"](p.at(47, 53, 0.68)) * 0.68
    return over(hand, tool, 5)


@sign
def unspoken(p):
    """Has not said what it wants."""
    body = join(p.rect(3, 12, 97, 72, 11), p.poly((52, 66), (82, 66), (82, 96)))
    return less(body, *[p.disc(x, 42, 7.5) for x in (26, 50, 74)])


# --- traits of the groups -------------------------------------------------------------------------
@sign
def modern_art(p):
    """A picture without a face."""
    ball = p.disc(39, 40, 14)
    edge = less(p.poly((26, 77), (77, 77), (77, 28)), ball - 5)
    return join(less(p.rect(4, 4, 96, 96, 2), p.rect(15, 15, 85, 85)), ball, edge)


@sign
def family(p):
    return several(p, SIGNS["person"], ((25, 42, 0.68), (75, 42, 0.68), (50, 66, 0.54)))


def pages(p, y, high, x=4):
    """An open book: both halves curve down to the spine; y is their upper edge."""
    u = np.linspace(0, 1, 13)
    top = [(47.5 - (47.5 - x) * i, y + 12 - 12 * np.sin(1.95 * i)) for i in u]
    half = [*top, *[(a, b + high) for a, b in top[::-1]]]
    return join(p.poly(*half, r=0.5), p.poly(*[(100 - a, b) for a, b in half], r=0.5))


@sign
def scripture(p):
    """A holy book, whatever the religion."""
    return join(rays(p, 50, 47, 17, 45, (-70, -35, 0, 35, 70), 8), pages(p, 53, 34))


@sign
def idea(p):
    glass = join(p.disc(50, 34, 33), p.poly((27, 50), (73, 50), (64, 73), (36, 73)))
    wire = join(p.line((36, 36), (43, 50), (50, 36), (57, 50), (64, 36), w=5.5), p.rect(47.2, 48, 52.8, 80))
    return join(less(glass, wire), p.rect(35, 78, 65, 85, 2), p.rect(39, 90, 61, 98, 2))


@sign
def market_stall(p):
    """Fruit under an awning."""
    hem = [meet(p.disc(x, 33, 12), 32 - p.y) for x in (14, 38, 62, 86)]
    seams = [p.line((x, 0), (x + (x - 50) * 0.33, 50), w=5) for x in (27, 50, 73)]
    awning = less(join(p.poly((14, 6), (86, 6), (98, 34), (2, 34)), *hem), *seams)
    fruit = [meet(p.disc(x, 66, 8.5), p.y - 64) for x in (31, 50, 69)]
    return join(awning, *fruit, p.rect(4, 68, 96, 80, 1), p.rect(9, 44, 16, 97), p.rect(84, 44, 91, 97))


@sign
def clipboard(p):
    clip = join(p.rect(31, 8, 69, 23, 3), p.disc(50, 9, 9))
    rows = [join(p.line((25, y), (30, y + 5), (38, y - 5), w=5), p.rect(46, y - 3.5, 76, y + 3.5)) for y in (40, 59, 78)]
    return over(clip, less(p.rect(11, 12, 89, 99, 6), *rows), 5)


@sign
def crown_key(p):
    """It opens doors that stay shut for others."""
    bow = SIGNS["crown"](p.at(50, 24, 0.66)) * 0.66
    return join(bow, p.rect(44, 44, 56, 99, 1), p.rect(54, 66, 73, 76, 1), p.rect(54, 84, 69, 94, 1))


@sign
def salute(p):
    cap = p.poly((25, 20), (34, 7), (50, 3), (66, 7), (75, 20), (67, 30), (33, 30), r=2)
    head_ = less(p.egg(50, 39, 16, 19), cap - 4)
    arm = p.line((85, 82), (94, 52), (68, 33), w=12)
    body = less(meet(p.rect(12, 64, 86, 130, 24), p.y - 97), head_ - 5)
    return join(cap, over(arm, join(head_, body), 4.5))


@sign
def three_fists(p):
    return several(p, SIGNS["fist"], ((50, 27, 0.52), (25, 72, 0.52), (75, 72, 0.52)))


@sign
def farmhand(p):
    """Straw hat and hoe."""
    hat = join(p.egg(44, 31, 41, 7.5), meet(p.egg(44, 30, 21, 25), p.y - 31))
    face = meet(less(p.egg(44, 40, 16, 20), hat - 4.5), 30 - p.y)
    hoe = join(p.line((92, 14), (83, 96), w=8), p.poly((94, 6), (97, 20), (74, 27), (64, 22), r=1.5))
    chest = less(meet(p.rect(4, 66, 84, 130, 24), p.y - 96), face - 4.5)
    return join(less(join(hat, face, chest), hoe - 4.5), hoe)


@sign
def strongbox(p):
    case = less(p.rect(4, 4, 96, 88, 5), np.abs(p.rect(16, 16, 84, 76, 2)) - 2.6, p.disc(44, 46, 20))
    wheel = join(p.disc(44, 46, 8.5), p.line((30, 32), (58, 60), w=6), p.line((58, 32), (30, 60), w=6))
    return join(less(case, p.rect(70, 34, 76, 58, 1)), wheel, p.rect(13, 84, 31, 98, 1), p.rect(69, 84, 87, 98, 1))


@sign
def order(p):
    """A decoration on its ribbon."""
    ribbon = join(p.poly((14, 2), (40, 2), (64, 44), (42, 52)), p.poly((86, 2), (60, 2), (36, 44), (58, 52)))
    disc = p.disc(50, 69, 28)
    return join(less(ribbon, disc - 5), less(disc, SIGNS["star"](p.at(50, 68, 0.38)) * 0.38))


@sign
def droplet(p):
    return join(p.disc(50, 66, 31), p.poly((50, 2), (77.5, 51), (22.5, 51), r=1))


# --- convictions ----------------------------------------------------------------------------------
@sign
def circled_a(p):
    return join(p.ring(50, 54, 36, 10), p.line((16, 97), (50, 5), (84, 97), w=11), p.rect(17, 57, 83, 67))


@sign
def chapel(p):
    """A church of any size and country that has one."""
    cross = join(p.rect(46.5, -2, 53.5, 22), p.rect(39, 4, 61, 11))
    tower = join(p.poly((31, 42), (50, 17), (69, 42)), p.rect(34, 40, 66, 97))
    tower = less(tower, p.rect(43, 74, 57, 100), p.disc(50, 43, 6))
    nave = join(p.poly((3, 97), (3, 73), (29, 53), (29, 97)), p.poly((97, 97), (97, 73), (71, 53), (71, 97)))
    return join(cross, tower, nave)


@sign
def no_pulpit(p):
    """The state keeps the clergy out."""
    bar = p.line((10, 92), (90, 8), w=11)
    return join(less(chapel(p), bar - 6), bar)


@sign
def equals(p):
    return join(p.rect(10, 24, 90, 43, 1), p.rect(10, 57, 90, 76, 1))


@sign
def kin_shield(p):
    """One people behind one shield."""
    return less(SIGNS["shield"](p), SIGNS["people"](p.at(50, 45, 0.66)) * 0.66)


@sign
def fasces(p):
    """Rods bound round an axe."""
    rods = join(*[p.rect(x, 1, x + 13, 99, 2) for x in (14, 31, 48)])
    edge = less(p.poly((72, 14), (92, -5), (100, 20), (92, 46), (72, 27), r=1), p.disc(79, -2, 9), p.disc(79, 43, 9))
    blade = join(p.rect(46, 14, 74, 27), edge)
    band = p.rect(7, 53, 68, 66, 1)
    return over(band, join(less(rods, blade - 4), blade), 4)


@sign
def pyramid(p):
    return less(p.poly((50, 2), (102, 96), (-2, 96)), p.rect(-9, 33, 109, 39.5), p.rect(-9, 64, 109, 70.5))


def crescent(p, x, y, r, turn=0.0):
    """Points upwards; turn: clockwise."""
    a = np.radians(turn)
    return less(p.disc(x, y, r), p.disc(x + 0.42 * r * np.sin(a), y - 0.42 * r * np.cos(a), 0.80 * r))


@sign
def mosque(p):
    dome = join(meet(p.disc(50, 57, 25), p.y - 66), p.poly((50, 20), (62, 38), (38, 38), r=1))
    hall = less(p.rect(22, 70, 78, 97), p.rect(42, 80, 58, 100), p.disc(50, 81, 8))
    towers = [join(p.rect(x - 5, 34, x + 5, 97), p.poly((x, 16), (x + 6, 31), (x - 6, 31), r=1)) for x in (10, 90)]
    return join(dome, hall, *towers, crescent(p, 50, 9, 9.5))


@sign
def strongman(p):
    """Rules with cap and dark glasses."""
    top = p.poly((17, 24), (30, 7), (50, 1), (70, 7), (83, 24), (72, 33), (28, 33), r=2)
    cap = join(top, meet(p.egg(50, 37, 27, 12), 38 - p.y))
    glasses = join(p.rect(28, 53, 48, 64, 4), p.rect(52, 53, 72, 64, 4), p.rect(26, 53, 74, 57))
    face = less(meet(p.egg(50, 56, 21, 27), 45 - p.y), glasses)
    body = less(meet(p.rect(4, 78, 96, 130, 20), p.y - 99), p.egg(50, 56, 21, 27) - 5)
    return join(less(cap, p.rect(20, 34, 80, 37.5)), face, body)


@sign
def skyline(p):
    """Concrete, glass and an aerial."""
    mid = less(join(p.rect(34, 20, 64, 97, 1), p.rect(46, 1, 52, 24)), *[p.rect(42, y, 56, y + 8) for y in (32, 48, 64)])
    left = less(p.rect(3, 48, 29, 97, 1), p.rect(11, 58, 21, 66), p.rect(11, 74, 21, 82))
    right = less(p.rect(69, 36, 97, 97, 1), *[p.rect(77, y, 89, y + 8) for y in (47, 63, 79)])
    return join(mid, left, right)


@sign
def gravity_bomb(p):
    q = p.at(50, 50, 1.0, 38)
    fins = q.poly((41, 30), (24, 10), (24, -8), (76, -8), (76, 10), (59, 30), r=1)
    fins = less(fins, q.rect(35, -20, 41, 9), q.rect(59, -20, 65, 9))
    return join(less(q.egg(50, 66, 21, 41), q.rect(20, 40, 80, 45)), fins)


@sign
def column(p):
    """Institutions that carry the house."""
    shaft = less(p.rect(28, 24, 72, 80), p.rect(38.5, 30, 43, 76), p.rect(57, 30, 61.5, 76))
    head_ = join(p.rect(12, 3, 88, 14, 1), p.poly((18, 12), (82, 12), (72, 27), (28, 27)))
    return join(head_, shaft, p.rect(20, 78, 80, 88), p.rect(12, 86, 88, 98, 1))


@sign
def fallen_column(p):
    """Nothing is left standing."""
    q = p.at(56, 44, 1.0, 32)
    top = join(q.rect(16, 0, 84, 11, 1), q.poly((21, 9), (79, 9), (70, 22), (30, 22)), q.rect(30, 20, 70, 78))
    crack = q.poly((20, 90), (80, 90), (80, 66), (66, 76), (56, 62), (44, 74), (36, 60), (20, 66))
    stump = p.poly((18, 90), (18, 66), (28, 74), (38, 62), (48, 74), (58, 82), (58, 90))
    foot = join(p.rect(8, 88, 80, 100, 1), stump)
    return join(less(top, q.rect(40.5, 27, 45, 90), q.rect(55, 27, 59.5, 90), crack, foot - 5), foot)


@sign
def signpost(p):
    boards = join(p.poly((26, 8), (80, 8), (97, 21), (80, 34), (26, 34)),
                  p.poly((74, 41), (20, 41), (3, 54), (20, 67), (74, 67)))
    return over(boards, p.rect(44, 0, 56, 99, 1), 0) - 0.5


@sign
def rose_bloom(p):
    """Social democracy."""
    q = p.at(50, 50, 1.0, 14)
    cup = join(q.egg(50, 17, 26, 17), q.poly((25, 15), (75, 15), (80, 34), (71, 53), (50, 62), (29, 53), (20, 34), r=2))
    cuts = join(np.abs(q.egg(50, 17, 15, 8)) - 2.3, q.line((22, 27), (33, 45), (52, 60), w=4.6),
                q.line((79, 25), (66, 40), (45, 48), w=4.6))
    leaves = [q.at(50, 50, 1, 0, s < 0).egg(72, 78 + 4 * s, 20, 9, -32) for s in (-1, 1)]
    return join(less(cup, cuts), q.rect(45.5, 58, 54.5, 106, 1), *leaves)


@sign
def greatest_number(p):
    """One against many."""
    pan = lambda x, y: join(meet(p.disc(x, y, 20), y - p.y), p.line((x - 17, y), (x, y - 34), (x + 17, y), w=4.5))
    stand = join(p.rect(45.5, 10, 54.5, 92), p.rect(27, 87, 73, 97, 3), p.line((20, 16), (80, 32), w=8), p.disc(50, 24, 7))
    heads = [p.disc(x, y, 6) for x, y in ((20, 40), (73, 57), (87, 57), (80, 46))]
    return join(stand, pan(20, 50), pan(80, 66), *heads)


@sign
def new_dawn(p):
    """A better world rises."""
    ball = less(meet(p.disc(50, 108, 54), p.y - 96), np.abs(p.disc(50, 108, 32)) - 2.6, np.abs(p.x - 50) - 2.6)
    return join(ball, rays(p, 50, 108, 65, 96, (-66, -44, -22, 0, 22, 44, 66), 8.5))


@sign
def venus_fist(p):
    fist = SIGNS["fist"](p.at(50, 34, 0.40)) * 0.40
    return join(p.ring(50, 34, 29, 9), p.rect(44.5, 64, 55.5, 101), p.rect(29, 77, 71, 87), fist)


@sign
def mars(p):
    """Men first."""
    return join(p.ring(38, 62, 27, 13), p.line((58, 42), (86, 14), w=12), p.line((60, 11), (90, 11), (90, 40), w=12))


@sign
def broken_gear(p):
    """No machine takes our work."""
    crack = lambda q: q.poly((-40, -40), (50, -40), (52, 12), (42, 34), (60, 48), (42, 66), (50, 84), (48, 140), (-40, 140))
    wheel = lambda q: SIGNS["gear"](q.at(50, 50, 1, 22.5))
    left, right = p.at(44, 51, 1.0, -7), p.at(56, 49, 1.0, 8)
    return join(meet(wheel(left), crack(left)), less(wheel(right), crack(right)))


@sign
def star_shield(p):
    """Serves the state."""
    return less(SIGNS["shield"](p), SIGNS["star"](p.at(50, 44, 0.66)) * 0.66)


@sign
def law_tablets(p):
    """Moral law."""
    slab = lambda x: less(join(p.rect(x, 24, x + 41, 96, 1), meet(p.disc(x + 20.5, 25, 20.5), p.y - 26)),
                          *[p.rect(x + 9, y, x + 32, y + 6) for y in (36, 53, 70)])
    return join(slab(5), slab(54))


@sign
def parent(p):
    """The big one speaks for the small one."""
    return several(p, SIGNS["person"], ((38, 45, 0.92), (74, 66, 0.56)))


@sign
def clock_back(p):
    """Back to the old days."""
    a = np.radians(-52)
    x, y, u, v = 50 + 38 * np.sin(a), 52 - 38 * np.cos(a), -np.cos(a), -np.sin(a)
    tip = p.poly(*[(x + a * u - b * v, y + a * v + b * u) for a, b in ((26, 0), (-4, 19), (-4, -19))])
    return join(p.bow(50, 52, 38, 11, -52, 236), tip, p.line((50, 30), (50, 54), (66, 64), w=10))


@sign
def three_crowns(p):
    """The rule of a few."""
    return several(p, SIGNS["crown"], ((50, 24, 0.50), (24, 72, 0.50), (76, 72, 0.50)))


@sign
def burst_chain(p):
    """A chain that has given way."""
    q = p.at(50, 50, 1.0, -45)
    link = lambda x: less(q.rect(x, 33, x + 50, 67, 17), q.rect(x + 12, 45, x + 38, 55, 5))
    sparks = [q.line((50 + 9 * s, 50 + 26 * t), (50 + 15 * s, 50 + 44 * t), w=7.5) for s in (-1, 1) for t in (-1, 1)]
    return join(less(link(-10), q.rect(15, 44, 75, 56)), less(link(60), q.rect(25, 44, 85, 56)), *sparks)


@sign
def candlestick(p):
    """The light of the old days."""
    flame = less(p.poly((50, -3), (60, 12), (62, 24), (56, 33), (44, 33), (38, 24), (42, 14), r=1.5),
                 p.poly((50, 16), (54, 25), (50, 30), (46, 25), r=0.5))
    dish = join(p.poly((8, 75), (78, 75), (68, 96), (18, 96), r=2), p.ring(82, 78, 11, 7.5))
    return join(flame, p.rect(47.5, 32, 52.5, 42), p.rect(37, 41, 63, 71, 2), dish)


@sign
def hammer(p):
    q = p.at(50, 50, 1.0, -45)
    return join(q.rect(24, -2, 72, 22, 2), q.poly((72, -2), (84, 10), (72, 22), r=1), q.rect(43, 26, 57, 108, 2))


@sign
def crossed_tools(p):
    return over(hammer(p), SIGNS["wrench"](p), 5)


# --- parties and power blocs ----------------------------------------------------------------------
@sign
def lucky_clover(p):
    """Four leaves: the old sign of farmers' parties, green enough for the Greens."""
    leaves = [SIGNS["heart"](p.at(50 + 25 * np.sin(a), 46 - 25 * np.cos(a), 0.50, np.degrees(a))) * 0.50
              for a in np.pi / 4 + np.arange(4) * np.pi / 2]
    stalk = p.line((50, 50), (52, 72), (62, 97), w=8)
    return join(*leaves, less(stalk, join(*leaves[1:3]) - 3.5))


@sign
def pact_shield(p):
    """Who attacks one attacks all."""
    return less(SIGNS["shield"](p), SIGNS["handshake"](p.at(50, 45, 0.70)) * 0.70)


@sign
def convocation(p):
    """Hands in prayer, light above them."""
    return join(SIGNS["prayer"](p.at(50, 63, 0.74)) * 0.74, rays(p, 50, 60, 46, 62, (-58, -29, 0, 29, 58), 8))


# --- religions: the sign that believers use themselves --------------------------------------------
@sign
def life_spiral(p):
    """Spiral and sun, cut into rocks on every continent."""
    a = np.linspace(0.2, 3.7 * np.pi, 60)
    r = 2.0 + 2.05 * a
    return join(p.line(*zip(50 + r * np.sin(a), 50 - r * np.cos(a)), w=8), rays(p, 50, 50, 38, 48, range(0, 360, 45), 10))


@sign
def crossed_keys(p):
    """Keys of Saint Peter."""
    def one(q):
        bit = less(q.rect(53, -12, 80, 18, 1), q.rect(66, -6, 72, -1), q.rect(66, 6, 72, 11))
        return join(q.rect(44, -14, 56, 80, 1), bit, q.ring(50, 92, 15, 10))
    return over(one(p.at(50, 50, 0.92, 38)) * 0.92, one(p.at(50, 50, 0.92, -38, True)) * 0.92, 4.5)


@sign
def water_sign(p):
    """The sign for water, which stands for the teaching of Confucius."""
    strokes = (((44, 2), (56, 4), (56, 90), (50, 99), (28, 86), (33, 79), (44, 84)),
               ((8, 25), (39, 23), (38, 34), (8, 35)), ((28, 28), (39, 28), (31, 58), (7, 84), (2, 76), (19, 54)),
               ((83, 13), (93, 22), (66, 46), (54, 46), (54, 40)),
               ((54, 40), (62, 40), (76, 58), (99, 76), (93, 87), (68, 70), (54, 52)))
    return join(*[p.poly(*s, r=1) for s in strokes])


@sign
def coptic_cross(p):
    """Every arm ends in three points."""
    arm = lambda q: join(q.rect(43.5, 14, 56.5, 52), q.disc(50, 9, 8.5), q.disc(37, 20, 8.5), q.disc(63, 20, 8.5))
    return join(*[arm(p.at(50, 50, 1, a)) for a in (0, 90, 180, 270)], p.disc(50, 50, 13))


@sign
def endless_knot(p):
    """One line without beginning or end."""
    q, g, e, w = p.at(50, 50, 0.92, 45), 17.0, 25.0, 8.0
    across = [q.rect(50 - e, 50 + i * g - w / 2, 50 + e, 50 + i * g + w / 2) for i in (-1, 0, 1)]
    down = [q.rect(50 + i * g - w / 2, 50 - e, 50 + i * g + w / 2, 50 + e) for i in (-1, 0, 1)]
    loops = [q.bow(50 + e, 50 - g / 2, g / 2, w, 0, 180), q.bow(50 - e, 50 + g / 2, g / 2, w, 180, 360),
             q.bow(50 + g / 2, 50 - e, g / 2, w, -90, 90), q.bow(50 - g / 2, 50 + e, g / 2, w, 90, 270),
             q.bow(50 + e, 50 + e, e - g, w, 0, 270), q.bow(50 - e, 50 - e, e - g, w, 180, 450)]
    gap, d = 3.6, join(*loops)
    for i in range(3):
        d = join(d, less(across[i], *[down[k] - gap for k in range(3) if (i + k) % 2]))
        d = join(d, less(down[i], *[across[k] - gap for k in range(3) if not (i + k) % 2]))
    return d * 0.92


@sign
def om_sign(p):
    upper = p.bow(31, 32, 17, 11, -75, 175, 15)
    lower = p.bow(33, 66, 22, 12, -8, 235, 20)
    tail = join(p.line((40, 47), (52, 47), w=10), p.bow(69, 62, 19, 11, -75, 185, 17), p.line((52, 48), (57, 66), w=9))
    moon_ = less(p.disc(70, 16, 18), p.disc(70, 6, 19))
    return join(upper, lower, tail, moon_, p.poly((70, -4), (78, 5), (70, 14), (62, 5), r=0.5))


@sign
def octagram(p):
    """Two squares: the eight-pointed star of Islamic art."""
    a, b = p.at(50, 50, 1, 0), p.at(50, 50, 1, 45)
    ring_ = lambda q: np.abs(q.rect(17, 17, 83, 83)) - 4.6
    return over(p.disc(50, 50, 13), join(ring_(a), ring_(b)), 0)


@sign
def star_of_david(p):
    up = np.abs(p.poly(*[(50 + 45 * np.sin(a), 50 - 45 * np.cos(a)) for a in np.radians((0, 120, 240))])) - 5
    down = np.abs(p.poly(*[(50 + 45 * np.sin(a), 50 - 45 * np.cos(a)) for a in np.radians((60, 180, 300))])) - 5
    return join(up, down)


@sign
def three_bar_cross(p):
    bars = join(p.rect(31, 12, 69, 22), p.rect(16, 31, 84, 43), p.line((32, 65), (68, 81), w=11))
    return join(p.rect(43.5, 0, 56.5, 100), bars)


@sign
def latin_cross(p):
    return join(p.rect(42, 0, 58, 100, 1), p.rect(17, 24, 83, 40, 1))


@sign
def crescent_hand(p):
    """The hand of the five holy persons, rising from the crescent."""
    fingers = (((36, 41), (31, 17)), ((45.4, 39), (43.6, 6)), ((55, 39), (57, 7)), ((64.2, 41), (69.5, 18)))
    palm = p.poly((33, 41), (67, 41), (66, 58), (58, 70), (43, 70), (35, 58), r=1.5)
    hand = join(palm, p.line((65, 60), (81, 42), w=8.6), *[p.line(a, b, w=7.8) for a, b in fingers])
    return join(hand, less(p.disc(50, 51, 48), p.disc(50, 33, 45), hand - 6))


@sign
def torii(p):
    lintel = p.poly((0, 4), (20, 9), (50, 11), (80, 9), (100, 4), (96, 24), (50, 27), (4, 24), r=0.5)
    return join(lintel, p.rect(12, 41, 88, 51), p.rect(45, 26, 55, 42), p.poly((22, 25), (34, 25), (31, 98), (17, 98)),
                p.poly((78, 25), (66, 25), (69, 98), (83, 98)))


@sign
def khanda(p):
    blade = p.poly((50, -2), (57, 10), (55, 34), (58, 62), (50, 72), (42, 62), (45, 34), (43, 10), r=0.5)
    grip_ = join(p.rect(46, 70, 54, 98, 1), p.rect(39, 80, 61, 87, 1))
    wheel = p.ring(50, 42, 21, 7.5)
    sword = lambda q: join(less(meet(q.disc(47, 42, 43), q.x - 47), q.disc(54, 35, 40)), q.line((44, 80), (66, 92), w=7.5))
    return over(join(blade, grip_), join(wheel, sword(p), sword(Pen(100 - p.x, p.y))), 3.6)


@sign
def crescent_star(p):
    return join(crescent(p, 43, 50, 43, 62), SIGNS["star"](p.at(77, 34, 0.40, 14)) * 0.40)


@sign
def dharma_wheel(p):
    """Eight spokes: the eightfold path."""
    a = np.arange(8) * np.pi / 4
    at = lambda i, r, o: (50 + r * np.sin(i) + o * np.cos(i), 50 - r * np.cos(i) + o * np.sin(i))
    spokes = [p.poly(at(i, 8, -2), at(i, 23, -5), at(i, 40, -2), at(i, 40, 2), at(i, 23, 5), at(i, 8, 2)) for i in a]
    return join(p.ring(50, 50, 42.5, 11), less(p.disc(50, 50, 12), p.disc(50, 50, 4)), *spokes)


register("politics.tsv")


@tex("icons/ig_trait_icons/unknown.dds", size=(160, 160))
def unknown_trait(w, h, name):
    """A card like the others in the middle of a square."""
    return np.pad(picture(124, h, 60, "card: ask").out(), ((0, 0), (18, 18), (0, 0)))
