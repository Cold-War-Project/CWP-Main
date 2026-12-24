"""Signs of people: cards of traits, steps of acceptance, and what a mobilized army takes along."""
import functools

import numpy as np

from base import AMBER, CORE, GREEN, LAMP, RED_LAMP, STEEL, WEST, cov, dither, line, ring
from build import tex
from gauges import ROLE, blurred, bokeh, room
from paint import Tex, box, circle, clip, ellipse, fbm, polygon, polyline, rgb, smooth
from signs import (Pen, SIGNS, boot, burst, carve, escort, fire, glyph, handshake, heart, join, less, meet, mind,
                   missile, over, padlock, person, protester, register, running, shapes, shield, sign, skull, star,
                   submarine, tick)


# --- rank and skill ----------------------------------------------------------------------------------
def rank(p, n):
    """Chevrons above the sign of a skill: basic, experienced, expert."""
    return join(*[p.poly((50, y), (90, y + 20), (90, y + 32), (50, y + 12), (10, y + 32), (10, y + 20))
                  for y in (10 + 19 * i for i in range(n))])


SIGNS.update({f"rank{n}": functools.partial(rank, n=n) for n in (1, 2, 3)})


@sign
def breakthrough(p):
    """The arrow of an attack goes through the front."""
    front = join(p.rect(30, -2, 47, 30, 1), p.rect(30, 70, 47, 102, 1))
    return join(front, p.rect(-2, 41, 62, 59), p.poly((102, 50), (60, 19), (60, 81)))


@sign
def howitzer(p):
    q = p.at(50, 42, 1, -30)
    barrel = join(q.rect(4, 45, 108, 54), q.rect(98, 40.5, 111, 58.5, 1), q.rect(0, 39, 44, 60, 2))
    plate = p.poly((52, 34), (62, 40), (56, 76), (44, 76), r=1)
    wheel = less(p.disc(44, 78, 18), p.disc(44, 78, 6))
    return over(wheel, join(over(plate, barrel, 4), p.line((40, 80), (-6, 92), w=9)), 4.5)


@sign
def rook(p):
    """Holds the corner of the board: a strategist of the defence."""
    top = less(p.rect(14, 2, 86, 32, 1), p.rect(32, -5, 41, 15), p.rect(59, -5, 68, 15))
    return join(top, p.poly((30, 38), (70, 38), (75, 74), (25, 74)), p.rect(12, 80, 88, 98, 2))


@sign
def in_depth(p):
    """One line behind the other."""
    d = shield(p)
    return join(np.abs(d + 4.5) - 4.5, np.abs(d + 19.5) - 4.5, d + 30)


@sign
def dry_dock(p):
    """A ship between the walls of a dock."""
    dock = p.poly((0, 48), (15, 48), (15, 62), (24, 62), (24, 84), (76, 84), (76, 62), (85, 62), (85, 48),
                  (100, 48), (100, 98), (0, 98))
    return join(dock, escort(p.at(50, 40, 0.72)) * 0.72)


@sign
def theodolite(p):
    q = p.at(50, 28, 1, -10)
    scope = join(q.rect(12, 41, 84, 59, 2), q.rect(82, 36, 98, 64, 2), q.rect(2, 44, 14, 56, 2))
    legs = [p.line((50, 54), (x, 97), w=8) for x in (18, 50, 82)]
    return join(scope, p.rect(38, 41, 62, 54, 2), *legs)


@sign
def lowland(p):
    """Open country: long low hills."""
    near = meet(p.egg(24, 118, 74, 56), p.y - 96)
    far = meet(p.egg(84, 112, 62, 62), p.y - 96)
    return meet(over(near, far, 6), -p.x, p.x - 100)


@sign
def longbow(p):
    """Takes from the rich: Robin Hood."""
    q = p.at(50, 50, 1, -45)
    bow = q.bow(26, 50, 48, 9.5, 18, 162)
    string = q.line((42, 5), (8, 50), (42, 95), w=4.5)
    arrow_ = join(q.rect(8, 46, 90, 54), q.poly((110, 50), (86, 36), (86, 64)))
    return join(over(arrow_, bow, 4), string)


@sign
def nib(p):
    """Writes."""
    q = p.at(50, 50, 1, 38)
    tip = q.poly((50, 106), (24, 54), (33, 14), (67, 14), (76, 54), r=1)
    return join(less(tip, q.disc(50, 52, 7), q.rect(47.4, 52, 52.6, 120)), q.rect(31, -8, 69, 8, 2))


@sign
def elder(p):
    """Leans on a stick."""
    body = join(p.line((52, 34), (40, 48), (36, 62), w=20), p.line((36, 64), (32, 96), w=11),
                p.line((40, 64), (54, 80), (54, 96), w=11), p.line((52, 38), (66, 56), (80, 56), w=9))
    return join(p.disc(65, 14, 12.5), body, p.line((82, 50), (82, 97), w=8))


@sign
def grove(p):
    """A wood, seen from outside."""
    def tree(x, y, k):
        q = p.at(x, y, k)
        leaves = join(q.disc(50, 26, 22), q.disc(30, 44, 19), q.disc(70, 44, 19), q.rect(30, 40, 70, 63, 8))
        return join(leaves, q.rect(43, 60, 57, 98)) * k
    return over(tree(34, 50, 0.92), tree(76, 61, 0.70), 5.5)


# --- character -----------------------------------------------------------------------------------------
def profile(p):
    return join(mind(p), p.disc(46, 37, 24))


@sign
def closed_mind(p):
    return less(profile(p), padlock(p.at(46, 40, 0.48)) * 0.48)


def turned(p, x, y, a):
    """The field turned clockwise around a point."""
    q = p.at(x, y, 1, a)
    return Pen(q.x - 50 + x, q.y - 50 + y)


@sign
def open_mind(p):
    """The lid is up."""
    lid = turned(p, 14, 28, -34)
    return join(meet(profile(p), 31 - p.y), meet(profile(lid), lid.y - 26), star(p.at(64, 12, 0.40)) * 0.40)


@sign
def fading_mind(p):
    """The memory crumbles away."""
    lost = [p.rect(x, y, x + 15, y + 15) for x, y in ((8, 0), (23, 0), (8, 15), (38, 0), (23, 15), (8, 30))]
    away = [p.rect(x, y, x + s, y + s)
            for x, y, s in ((26, 14, 12), (9, 28, 12), (13, 6, 10), (-3, 16, 10), (30, -6, 9), (-6, -4, 8))]
    return join(less(profile(p), *[d - 2 for d in lost]), *away)


@sign
def star_stairs(p):
    """A star at the top of the stairs."""
    stairs = p.poly((3, 97), (3, 77), (31, 77), (31, 59), (59, 59), (59, 41), (97, 41), (97, 97))
    return join(stairs, star(p.at(78, 17, 0.46)) * 0.46)


@sign
def akimbo(p):
    """Stands there, hands on hips."""
    limbs = [d for s in (-1, 1) for d in (
        p.line((50 + s * 24, 36), (50 + s * 44, 52), (50 + s * 20, 64), w=10),
        p.poly((50 + s * 2, 62), (50 + s * 17, 62), (50 + s * 22, 98), (50 + s * 7, 98), r=1))]
    return join(p.disc(50, 13, 12.5), p.poly((26, 30), (74, 30), (67, 66), (33, 66), r=2), *limbs)


@sign
def decoration(p):
    """An order on its ribbon."""
    ribbon = join(p.poly((14, 0), (38, 0), (58, 38), (38, 46)), p.poly((86, 0), (62, 0), (42, 38), (62, 46)))
    seal = less(p.disc(50, 68, 29), star(p.at(50, 67, 0.40)) * 0.40)
    return join(seal, less(ribbon, p.disc(50, 68, 29) - 5))


@sign
def cocktail(p):
    glass = p.poly((4, 10), (96, 10), (50, 60), r=1)
    olive = p.disc(60, 25, 9)
    pick = p.line((60, 25), (78, -4), w=5)
    drink = less(glass, less(p.poly((20, 16), (80, 16), (74, 23), (26, 23)), olive - 4), olive - 4)
    return join(less(drink, pick - 3), olive, pick, p.rect(46, 52, 54, 92), p.rect(26, 89, 74, 98, 2))


@sign
def examined(p):
    """Checked under the lens."""
    return join(p.ring(40, 40, 34, 11), p.line((66, 66), (90, 90), w=17), tick(p.at(40, 41, 0.40)) * 0.40)


@sign
def uphill(p):
    """Pushes the stone up again and again."""
    slope = p.poly((0, 99), (100, 99), (100, 60), r=0)
    man = join(p.disc(29, 40, 9), p.line((30, 54), (18, 72), w=13), p.line((31, 55), (50, 47), w=8),
               p.line((19, 72), (32, 80), (30, 88), w=8.5), p.line((18, 72), (4, 92), w=8.5))
    return join(over(p.disc(73, 41, 25), slope, 4), less(man, slope - 3.5))


@sign
def foolhardy(p):
    """Runs on where the ground ends."""
    return join(running(p.at(60, 40, 0.80)) * 0.80, p.poly((-2, 62), (30, 62), (30, 78), (24, 98), (-2, 98), r=1))


@sign
def discreet(p):
    """A word under lock and key."""
    bubble = join(p.rect(2, 6, 98, 76, 10), p.poly((20, 72), (48, 72), (20, 99)))
    return less(bubble, padlock(p.at(50, 41, 0.56)) * 0.56)


@sign
def child_balloon(p):
    """With a balloon."""
    small = join(p.disc(33, 48, 19), meet(p.rect(10, 72, 56, 130, 19), p.y - 97))
    balloon = join(p.egg(80, 20, 19, 22), p.poly((80, 40), (87, 49), (73, 49)))
    return join(small, balloon, p.line((80, 46), (74, 64), (62, 82), w=4.5))


# --- illness and vice --------------------------------------------------------------------------------------
@sign
def spirits(p):
    """A bottle and a glass."""
    bottle = join(p.rect(20, 0, 38, 30, 2), p.poly((20, 26), (38, 26), (52, 44), (6, 44)), p.rect(6, 42, 52, 98, 4))
    tumbler = less(p.poly((62, 54), (98, 54), (93, 98), (67, 98), r=1), p.poly((69, 60), (91, 60), (90, 72), (70, 72)))
    return join(less(bottle, p.rect(14, 56, 44, 80)), tumbler)


@sign
def powder(p):
    """Lines of powder below a razor blade."""
    blade = less(p.rect(4, 4, 96, 54, 4), p.rect(22, 25.5, 78, 32.5), *[p.disc(x, 29, 7.5) for x in (27, 50, 73)],
                 *[p.rect(x, 23, x + 9, 35) for x in (-1, 92)])
    return join(blade, p.rect(4, 66, 96, 76, 4), p.rect(4, 87, 70, 97, 4))


@sign
def poppy_head(p):
    """The capsule of the opium poppy under its flat crown, cut so that the juice runs out."""
    crown_ = join(p.rect(22, 6, 78, 16, 4), *[p.disc(x, 6, 7.5) for x in (22, 36, 50, 64, 78)])
    pod = join(p.egg(50, 50, 34, 26), p.rect(41, 20, 59, 36))
    cuts = [p.line((x, 38), (x - 12, 62), w=5) for x in (47, 67)]
    leaf_ = meet(p.disc(50, 80, 30), p.disc(80, 106, 30))
    return join(crown_, less(pod, *cuts), p.rect(45.5, 74, 54.5, 112), leaf_)


def drop(p):
    return join(p.disc(50, 66, 30), p.poly((50, 2), (77, 53), (23, 53)))


@sign
def blood_drops(p):
    """Bleeds and doesn't stop."""
    big = less(drop(p.at(38, 48, 0.98)) * 0.98, p.bow(38, 64, 19, 7, 180, 262))
    return join(big, drop(p.at(83, 70, 0.52)) * 0.52)


@sign
def kidney_and_stones(p):
    """A kidney and the stones it has made."""
    bean = join(p.disc(46, 21, 21), p.disc(46, 55, 21), p.egg(37, 38, 27, 37))
    tube = p.line((62, 38), (76, 44), (82, 58), (80, 76), w=9)
    stones = [p.poly((18, 87), (28, 82), (36, 90), (30, 101), (18, 99)),
              p.poly((46, 90), (56, 84), (64, 92), (57, 101), (46, 100)),
              p.poly((74, 87), (86, 84), (93, 93), (84, 102), (73, 99))]
    return join(less(bean, tube - 4.5), tube, *stones)


@sign
def sickbed(p):
    bed = join(p.rect(0, 22, 11, 90, 2), p.rect(0, 64, 100, 77), p.rect(89, 64, 100, 90, 2))
    return join(bed, p.disc(29, 45, 13), meet(p.poly((48, 40), (84, 48), (97, 66), (44, 66), r=4), p.y - 59))


@sign
def deadly_love(p):
    return less(heart(p), skull(p.at(50, 44, 0.56)) * 0.56)


# --- fame of one person ---------------------------------------------------------------------------------
@sign
def bicorne(p):
    """Someone who plays Napoleon."""
    hat = less(meet(p.egg(50, 44, 56, 43), p.y - 50), p.egg(50, 72, 70, 30))
    flap = meet(np.abs(p.egg(50, 51, 47, 36)) - 2.4, p.y - 48)
    cockade = join(p.disc(71, 21, 7), p.line((71, 22), (75, 40), w=6))
    face = less(p.egg(50, 50, 20, 23), hat - 4)
    body = less(meet(p.rect(8, 76, 92, 130, 24), p.y - 104), face - 4)
    return join(less(hat, flap, cockade), face, body)


@sign
def chrysanthemum(p):
    """The seal of the emperors of Japan: sixteen petals."""
    step = np.pi / 8
    turn, r = np.arctan2(p.x - 50, 50 - p.y) / step, np.hypot(p.x - 50, p.y - 50)
    side = (0.5 - np.abs((turn + 0.5) % 1 - 0.5)) * step * r
    tips = [p.disc(50 + 39 * np.sin(a), 50 - 39 * np.cos(a), 8) for a in np.arange(16) * step]
    petals = join(p.disc(50, 50, 40), *tips)
    return join(less(petals, side - 1.7, p.disc(50, 50, 15)), p.disc(50, 50, 10.5))


@sign
def golden_gate(p):
    """San Francisco."""
    towers = join(*[p.rect(x, 2, x + 10, 97) for x in (20, 70)])
    cable = join(p.bow(50, 10, 25, 6, 90, 270, 46), p.line((-4, 52), (24, 8), w=6), p.line((104, 52), (76, 8), w=6))
    ropes = join(*[p.rect(x - 1.8, y, x + 1.8, 68) for x, y in ((38, 44), (50, 54), (62, 44), (10, 34), (90, 34))])
    return join(towers, cable, ropes, p.rect(-4, 66, 104, 76))


@sign
def straight_finger(p):
    """Points straight ahead."""
    curled = [p.rect(38, y, x, y + 13, 6) for y, x in ((54, 68), (69, 66), (84, 60))]
    fist_ = join(p.rect(20, 36, 48, 97, 9), *curled)
    index = p.rect(30, 34, 102, 50, 8)
    thumb_ = p.line((30, 38), (52, 22), w=13)
    cuts = [p.rect(46, y, 80, y + 4) for y in (50.5, 66, 81)]
    return join(p.rect(-2, 40, 14, 93, 2), less(join(fist_, index, thumb_), *cuts))


@sign
def scarred_hand(p):
    fingers = [p.line((x, 58), (x + s, y), w=13) for x, s, y in ((26, -7, 20), (42, -2, 8), (58, 2, 9), (74, 6, 22))]
    hand = less(join(p.rect(19.5, 46, 80.5, 98, 13), p.line((74, 80), (98, 54), w=13)),
                *[p.rect(x - 1.8, 30, x + 1.8, 50) for x in (34, 50, 66)])
    q = p.at(50, 73, 1, -62)
    scar = join(q.rect(47, 22, 53, 78), *[q.rect(39, y, 61, y + 5.5) for y in (31, 47, 63)])
    return less(join(hand, *fingers), scar)


@sign
def nurse(p):
    cap = less(p.poly((26, 2), (74, 2), (80, 28), (20, 28), r=2), cross_(p, 50, 15.5, 9.5, 3.5))
    face = less(p.egg(50, 34, 19, 23), cap - 4)
    body = less(meet(p.rect(8, 60, 92, 130, 25), p.y - 98), face - 4.5)
    return join(cap, face, less(body, p.rect(30, 70, 35, 110), p.rect(65, 70, 70, 110)))


@sign
def slashes(p):
    """The marks of a claw."""
    return glyph("triple-scratches", p) - 2.4


@sign
def press_camera(p):
    body = join(p.rect(0, 24, 100, 92, 8), p.poly((30, 8), (70, 8), (78, 28), (22, 28), r=1))
    return join(less(body, p.disc(50, 58, 27), p.rect(8, 34, 20, 42, 2)), p.disc(50, 58, 18))


# --- how a society treats a people: the majority is ivory, the others are grey until they are accepted ------
def bust(p, x, y, k, turn=0):
    return person(p.at(x, y, k, turn)) * k


@sign
def treated1(p):
    """Beaten."""
    blow = burst(p.at(66, 33, 0.32)) * 0.32
    fist_ = protester(p.at(26, 50, 0.78)) * 0.78
    return [("b", less(bust(p, 78, 68, 0.54, 42), blow - 3, fist_ - 4)), ("a", less(fist_, blow - 3)), ("c", blow)]


@sign
def treated2(p):
    """Rubbed out bit by bit."""
    lost = [p.rect(x - 1, y - 1, x + 10, y + 10)
            for x, y in ((71, 20), (80, 20), (80, 29), (89, 29), (80, 38), (89, 38), (71, 47), (80, 47), (89, 47),
                         (80, 56), (89, 56), (89, 65), (80, 74), (89, 74))]
    away = [p.rect(x, y, x + s, y + s)
            for x, y, s in ((84, 25, 7), (95, 34, 6), (82, 37, 6), (74, 50, 7), (87, 49, 7), (97, 50, 5), (84, 60, 7),
                            (95, 62, 6), (88, 73, 7), (99, 74, 5))]
    return [("b", join(less(bust(p, 73, 51, 0.66), *lost), *away)), ("a", bust(p, 23, 51, 0.66))]


@sign
def treated3(p):
    """On the other side of a wall."""
    return [("b", bust(p, 80, 57, 0.56)), ("a", bust(p, 23, 51, 0.68)), ("c", p.rect(50, 10, 58, 84, 1))]


@sign
def treated4(p):
    """One step lower."""
    steps_ = p.poly((1, 69), (51, 69), (51, 86), (99, 86), (99, 92), (1, 92))
    return [("b", bust(p, 77, 57, 0.56)), ("a", join(bust(p, 26, 38, 0.62), steps_))]


@sign
def treated5(p):
    """Equals shake hands."""
    hands = handshake(p.at(50, 67, 0.56)) * 0.56
    return [("a", less(join(bust(p, 23, 46, 0.70), bust(p, 77, 46, 0.70)), hands - 4)), ("c", hands)]


@tex(*(f"icons/acceptance_icons/acceptance_tier{n}.dds" for n in range(1, 6)), size=(256, 256))
def treated(w, h, name):
    """Black glass that fits into acceptance_frame, lit in the colour of the number below it."""
    n, t = int(name[-5]), Tex(w, h, ss=2)
    d, lamp = circle(t.x, t.y, 127, 128, 101), (RED_LAMP, AMBER, LAMP, GREEN, WEST)[n - 1]
    inside, y = clip(0.5 - d * t.ss), clip((t.y - 27) / 202)
    t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(d, 0) / 5)))
    t.over(rgb("#2C2E2D") * (1 - y)[..., None] + rgb("#0B0C0C") * y[..., None], inside)
    t.over(lamp, inside * 0.40 * np.exp(-y * 3.4))
    ring(t, d + 1.5, 3, 0.7, 0.2)
    return carve(t, shapes(t, 62, f"treated{n}" + ("!red" if n == 1 else ""), -8))


# --- what an army takes along ---------------------------------------------------------------------------
def cross_(p, x, y, r, w):
    return join(p.rect(x - w, y - r, x + w, y + r), p.rect(x - r, y - w, x + r, y + w))


@sign
def aid_kit(p):
    case = less(p.rect(2, 26, 98, 94, 8), cross_(p, 50, 60, 23, 8))
    return join(case, less(p.rect(30, 6, 70, 34, 7), p.rect(40, 15, 60, 50, 2)))


@sign
def tent_hospital(p):
    cloth = less(p.poly((44, 12), (56, 12), (100, 96), (0, 96)), cross_(p, 50, 65, 19, 6.5))
    return join(cloth, p.line((53, 16), (43, -2), w=6), p.line((47, 16), (57, -2), w=6))


@sign
def army_loaf(p):
    q = p.at(50, 50, 1, -24)
    return less(q.rect(-2, 26, 102, 74, 24), *[q.line((x + 8, 32), (x - 6, 58), w=6) for x in (26, 50, 74)])


@sign
def fine_dinner(p):
    """Served under a silver cover."""
    cover_ = less(meet(p.disc(50, 70, 42), p.y - 70), p.bow(50, 70, 30, 6, 292, 342))
    return join(cover_, p.disc(50, 20, 8), p.rect(-2, 76, 102, 88, 4))


@sign
def chocolate_ration(p):
    q = p.at(50, 50, 1, 24)
    pieces = [q.rect(x, y, x + 17, y + 14.5, 1.5) for x in (20, 41.5, 63) for y in (2, 21, 40)]
    paper_ = q.poly((14, 52), (25, 60), (36, 50), (50, 60), (64, 50), (75, 60), (86, 52), (86, 102), (14, 102), r=1)
    return join(paper_, *[less(d, paper_ - 4) for d in pieces])


@sign
def flame_projector(p):
    """The tanks on the back, the lance and the flame."""
    tanks = join(p.rect(0, 34, 21, 94, 9), p.rect(26, 34, 47, 94, 9), p.rect(8, 24, 39, 31, 2))
    lance = join(p.line((52, 88), (66, 94), (78, 74), w=6), p.line((64, 84), (84, 50), w=11))
    burn = fire(p.at(84, 24, 0.50, 16)) * 0.50
    return join(tanks, over(lance, tanks, 4), burn)


@sign
def quick_march(p):
    shoe = boot(p.at(60, 50, 0.92)) * 0.92
    return join(shoe, *[p.rect(x, y, 24, y + 8.5, 2) for x, y in ((0, 22), (6, 40), (-4, 58))])


@sign
def machine_gun(p):
    gun = join(p.rect(0, 24, 40, 46, 2), p.rect(38, 28, 74, 42, 1), p.rect(70, 31.5, 102, 38.5, 1),
               p.poly((4, 44), (16, 44), (10, 64), (-2, 64)))
    legs = join(*[p.line((54, 44), (x, 96), w=8) for x in (32, 56, 82)])
    return join(gun, over(p.rect(20, 51, 44, 70, 2), less(legs, gun - 3), 4))


@sign
def airdrop(p):
    canopy = less(meet(p.egg(50, 46, 49, 45), p.y - 40), *[p.egg(x, 42, 10.5, 7) for x in (14, 38, 62, 86)])
    lines = join(*[p.line((x, 41), (y, 72), w=4.5) for x, y in ((4, 40), (50, 50), (96, 60))])
    load = p.rect(33, 71, 67, 100, 2)
    return join(canopy, load, less(lines, load - 1))


def wheels(p, y, r, *xs):
    return join(*[less(p.disc(x, y, r), p.disc(x, y, r * 0.36)) for x in xs])


@sign
def scout_jeep(p):
    body = p.poly((2, 48), (54, 48), (58, 52), (90, 54), (98, 60), (98, 76), (2, 76), r=1)
    window = p.line((58, 52), (48, 24), w=7)
    rear = join(p.rect(-2, 34, 9, 60, 3), p.rect(18, 34, 34, 52, 3))
    return join(over(wheels(p, 78, 15, 23, 77), join(body, window), 4), rear)


@sign
def scout_car(p):
    hull = p.poly((8, 46), (74, 46), (100, 58), (92, 76), (10, 76), (0, 60), r=1)
    turret = join(p.poly((28, 41), (34, 24), (58, 24), (64, 41), r=1), p.line((56, 31), (96, 27), w=6))
    return join(over(wheels(p, 78, 15.5, 24, 76), hull, 4), turret)


@sign
def mrap(p):
    """High above the road, so that a mine does less harm."""
    cabin = less(p.poly((4, 14), (66, 14), (76, 38), (98, 44), (98, 68), (78, 74), (18, 74), (4, 62), r=1),
                 p.poly((50, 23), (60, 23), (66, 38), (50, 38)), p.rect(14, 24, 24, 36), p.rect(32, 24, 42, 36))
    return join(over(wheels(p, 80, 16, 24, 76), cabin, 4), p.rect(22, 4, 40, 10, 1))


@sign
def locomotive(p):
    """A locomotive comes along the line."""
    front = less(p.poly((24, 14), (34, 2), (66, 2), (76, 14), (80, 66), (72, 76), (28, 76), (20, 66), r=2),
                 p.rect(29, 16, 47, 38, 2), p.rect(53, 16, 71, 38, 2), p.disc(34, 56, 6), p.disc(66, 56, 6))
    rails_ = join(p.line((33, 82), (16, 101), w=8), p.line((67, 82), (84, 101), w=8), p.rect(24, 90, 76, 96.5))
    return join(front, rails_)


@sign
def staff_computer(p):
    """Thinks for the staff."""
    pins = join(*[p.rect(x - 4, 0, x + 4, 100, 1) for x in (30, 50, 70)],
                *[p.rect(0, y - 4, 100, y + 4, 1) for y in (30, 50, 70)])
    core = p.rect(20, 20, 80, 80, 4)
    return join(less(core, star(p.at(50, 49, 0.42)) * 0.42), less(pins, core - 0.5) - 0.6)


@sign
def small_drone(p):
    """A small drone with four rotors, seen from ahead."""
    blades = join(p.rect(-3, 22, 41, 30, 4), p.rect(59, 22, 103, 30, 4), p.rect(15, 26, 23, 46), p.rect(77, 26, 85, 46))
    body = p.poly((36, 34), (64, 34), (70, 46), (62, 64), (38, 64), (30, 46), r=2)
    return join(blades, p.rect(15, 42, 85, 52), body)


@sign
def bomb_drone(p):
    bomb = join(p.poly((42, 76), (58, 76), (58, 92), (50, 102), (42, 92), r=1), p.rect(38, 68, 62, 74, 1))
    return join(small_drone(p), bomb)


@sign
def drone_swarm(p):
    return join(*[small_drone(p.at(x, y, 0.5)) * 0.5 for x, y in ((50, 18), (22, 52), (78, 52), (50, 86))])


@sign
def armed_drone(p):
    """Long wings and a thick head: it stays up for a day."""
    body = join(p.egg(50, 14, 11, 17), p.poly((44, 12), (56, 12), (54, 90), (46, 90)))
    wings = p.poly((50, 35), (106, 41), (106, 46), (50, 49), (-6, 46), (-6, 41))
    tail = join(p.line((50, 76), (74, 96), w=8.5), p.line((50, 76), (26, 96), w=8.5))
    arms_ = [p.poly((x, 20), (x + 4, 29), (x + 4, 56), (x - 4, 56), (x - 4, 29), r=0.5) for x in (20, 80)]
    return join(body, wings, tail, *arms_)


@sign
def delta_drone(p):
    """A flying bomb with a triangular wing."""
    return p.poly((50, 0), (58, 18), (98, 78), (98, 88), (60, 84), (60, 96), (40, 96), (40, 84), (2, 88), (2, 78),
                  (42, 18), r=1)


@sign
def wire_guided(p):
    """The tube of an antitank missile on its tripod."""
    q = p.at(50, 34, 1, -10)
    tube = join(q.rect(0, 41, 100, 60, 1), q.rect(-4, 37, 8, 64, 1), q.rect(92, 37, 104, 64, 1),
                q.rect(34, 25, 62, 36, 1))
    return join(tube, less(join(*[p.line((50, 48), (x, 98), w=8.5) for x in (18, 50, 82)]), tube - 3.5))


@sign
def shoulder_missile(p):
    q = p.at(44, 56, 1, -45)
    tube = join(q.rect(-8, 42, 78, 58, 1), q.rect(70, 38, 80, 62, 1), q.rect(52, 58, 62, 72, 1),
                q.poly((34, 58), (45, 58), (41, 78), (32, 78)))
    return join(tube, q.rect(86, 44, 104, 56), q.poly((104, 44), (120, 50), (104, 56)))


@sign
def recoilless(p):
    q = p.at(50, 44, 1, -16)
    tube = join(q.rect(10, 44, 108, 56, 1), q.poly((12, 44), (-6, 36), (-6, 64), (12, 56)), q.rect(22, 40, 46, 60, 2),
                q.rect(36, 30, 56, 38, 1))
    grip_ = q.poly((40, 58), (50, 58), (48, 76), (39, 76))
    legs = join(p.line((68, 44), (56, 88), w=7), p.line((68, 44), (88, 86), w=7))
    return join(tube, grip_, less(legs, tube - 3))


@sign
def radiation(p):
    a = np.degrees(np.arctan2(p.x - 50, p.y - 50)) % 120
    r = np.hypot(p.x - 50, p.y - 50)
    blade = meet(np.radians(np.abs(a - 60) - 30) * r, r - 46, 17 - r)
    return join(blade, r - 10)


@sign
def laser_beam(p):
    """Burns what flies. The beam is the lamp."""
    dish = p.at(34, 56, 1, 45)
    turret = join(p.disc(34, 58, 19), dish.poly((36, 26), (64, 26), (60, 44), (40, 44), r=1))
    mount = p.poly((10, 84), (58, 84), (66, 100), (2, 100), r=1)
    ray = less(p.line((50, 42), (80, 14), w=7), turret - 4)
    return [("a", join(less(turret, p.disc(34, 60, 7)), mount)), ("c", join(ray, burst(p.at(84, 12, 0.42)) * 0.42))]


@sign
def layers_above(p):
    """One roof above the other, and what they keep out."""
    roofs = [meet(p.ring(50, 100, r, 9), p.y - 98) for r in (18, 34, 50)]
    falls = Pen(p.x, 100 - p.y).at(50, 80, 0.46)
    return join(*roofs, missile(falls) * 0.46)


@sign
def interceptors(p):
    """Interceptors on their launcher."""
    q = p.at(40, 46, 1, -38)
    tubes = less(q.rect(2, 34, 60, 66, 1), q.rect(-4, 48, 66, 52))
    first = join(q.rect(66, 36, 88, 47), q.poly((88, 36), (102, 41.5), (88, 47)))
    base = join(p.rect(4, 72, 92, 82, 1), p.line((40, 74), (40, 56), w=12))
    tyres = less(join(*[p.disc(x, 90, 8.5) for x in (16, 36, 60, 80)]), p.rect(0, 70, 100, 83.5))
    return join(over(tubes, base, 4), first, tyres)


@sign
def falling_bomb(p):
    """Falls with its nose down."""
    body = join(p.rect(30, 34, 70, 78, 12), meet(p.egg(50, 72, 20, 30), 72 - p.y),
                p.poly((42, 14), (58, 14), (68, 42), (32, 42)))
    fins = less(p.rect(24, -4, 76, 22, 1), p.rect(33, -6, 43, 14), p.rect(57, -6, 67, 14))
    return join(body, fins)


@sign
def spy_satellite(p):
    q = p.at(42, 38, 1, -38)
    panels = less(join(q.rect(-14, 38, 32, 62), q.rect(68, 38, 114, 62)), q.rect(7, 30, 11, 70), q.rect(89, 30, 93, 70))
    body = join(q.rect(38, 32, 62, 68, 3), q.rect(30, 46.5, 70, 53.5))
    return join(panels, body, *[p.bow(50, 46, r, 7.5, 108, 160) for r in (34, 50)])


@sign
def shock_wave(p):
    waves = [p.bow(50, 50, r, w, a, a + 76) for r, w in ((40, 7.5), (53, 5.5)) for a in (52, 232)]
    return join(burst(p.at(50, 50, 0.66)) * 0.66, *waves)


@sign
def observation_balloon(p):
    bag = join(p.disc(50, 34, 34), p.poly((20, 50), (80, 50), (61, 77), (39, 77)))
    return join(less(bag, np.abs(p.egg(50, 36, 14, 46)) - 2.2), p.rect(38, 85, 62, 101, 2))


@sign
def gas_cloud(p):
    puffs = [p.disc(x, y, r) for x, y, r in ((20, 58, 20), (38, 32, 25), (66, 30, 23), (82, 56, 19), (50, 74, 14))]
    return less(join(p.rect(20, 44, 82, 78, 10), *puffs), skull(p.at(51, 46, 0.62)) * 0.62)


@sign
def cigarette_smoke(p):
    cigarette = less(join(p.rect(0, 72, 84, 90, 1), p.rect(89, 72, 98, 90, 1)), p.rect(22, 60, 27, 100))
    path = [(90 - 13 * np.sin(i * 2.1 * np.pi) - 14 * i, 60 - 58 * i) for i in np.linspace(0, 1, 25)]
    return join(cigarette, p.line(*path, w=8.5))


# --- behind a portrait ------------------------------------------------------------------------------------
def staff_board(t):
    """A map of the ground with its contour lines, the front and the units on both sides of it."""
    x0, y0, x1, y1 = 130, 330, 950, 830
    d = box(t.x, t.y, x0, y0, x1, y1)
    t.over("#000000", 0.7 * np.exp(-np.square(np.maximum(d, 0) / 14)))
    t.over("#0C0E0D", cov(t, d))
    land = fbm(t.w, t.h, 330, 21, 3) * 15
    slope = np.hypot(*np.gradient(land)) + 1e-4
    for step, wide, power in ((1, 1.8, 0.30), (5, 3.4, 0.34)):
        t.over(LAMP, line(t, np.abs((land / step + 0.5) % 1 - 0.5) * step / slope, wide) * power * cov(t, d))
    front = polyline(t.x, t.y, [(560, 330), (520, 420), (548, 500), (470, 590), (505, 690), (452, 760), (470, 830)])
    t.over(AMBER, line(t, front, 9) * 0.62)
    # The figure hides the middle: beside its head only the left edge of the board and the front are in sight.
    units = {WEST: ((200, 408, 0), (350, 486, 1), (200, 546, 0), (322, 690, 0)),
             RED_LAMP: ((690, 400, 0), (846, 470, 1), (668, 610, 1), (838, 700, 0))}
    for color, x, y, tank in ((c, *unit) for c, side in units.items() for unit in side):
        u, v = np.abs(t.x - x), np.abs(t.y - y)
        frame = np.maximum(u - 52, v - 33)
        mark = np.abs(ellipse(u, v, 0, 0, 34, 17)) if tank else np.maximum(np.abs(u * 33 - v * 52) / 61.6, frame)
        t.over("#070808", cov(t, frame) * 0.8)
        t.over(color, np.maximum(line(t, frame, 7), line(t, mark, 6)) * 0.80)
    return t.over(STEEL, line(t, d - 5, 5) * 0.42)


def wall_staff(w, h):
    """Staff of an army in the field: a board, and lamps that hang from the ceiling."""
    t = staff_board(room(w, h, light=0.14))
    for x in (265, 540, 815):
        cone = np.exp(-np.square((t.x - x) / (60 + 0.42 * np.maximum(t.y - 250, 0))))
        t.over(LAMP, 0.16 * cone * smooth(236, 300, t.y) * smooth(1000, 420, t.y))
        t.over("#050606", cov(t, polygon(t.x, t.y, [(x - 3, -5), (x + 3, -5), (x + 3, 190), (x - 3, 190)])))
        t.over("#3A3B38", cov(t, polygon(t.x, t.y, [(x - 26, 190), (x + 26, 190), (x + 84, 246), (x - 84, 246)])))
        t.over(CORE, cov(t, ellipse(t.x, t.y, x, 249, 62, 13)))
        glow = np.exp(-np.square(np.maximum(ellipse(t.x, t.y, x, 252, 62, 13), 0) / 34))
        t.over(LAMP, 0.35 * glow * smooth(244, 276, t.y))
    return blurred(t, 3.5)


def wall_deep(w, h):
    """The window of a submarine, far below the light."""
    t = room(w, h, light=0.08, lean=False)
    d = circle(t.x, t.y, 540, 590, 330)
    down = clip((t.y - 260) / 660)
    t.over("#000000", 0.6 * np.exp(-np.square(np.maximum(d, 0) / 60)))
    t.over("#2A2C2B", cov(t, d - 62))
    ring(t, d - 60, 6, 0.75, 0.15)
    for a in np.arange(16) * np.pi / 8 + np.pi / 16:
        t.over("#0B0C0C", cov(t, circle(t.x, t.y, 540 + 362 * np.sin(a), 590 - 362 * np.cos(a), 13)))
        t.over(STEEL, cov(t, circle(t.x, t.y, 540 + 362 * np.sin(a), 587 - 362 * np.cos(a), 9)) * 0.55)
    day = ((1 - down) ** 1.6)[..., None]
    t.over(rgb("#2F7F92") * day + rgb("#04090C") * (1 - day), cov(t, d))
    for x, lean, wide in ((380, 0.34, 34), (520, 0.10, 52), (690, -0.22, 40)):
        ray = np.exp(-np.square((t.x - x + lean * (t.y - 260)) / (wide + 0.10 * (t.y - 260))))
        t.over("#9FE0EA", 0.15 * ray * (1 - down) ** 1.3 * cov(t, d))
    boat = submarine(Pen(t.x, t.y).at(430, 700, 2.3)) * 2.3
    t.over("#03080A", cov(t, np.maximum(boat, d)) * 0.62)
    for x, y, r in ((690, 760, 12), (712, 690, 9), (680, 620, 14), (704, 540, 8), (690, 470, 10), (300, 520, 7),
                    (318, 460, 9)):
        bokeh(t, x, y, r, "#A9DCE2", 0.42)
    t.over("#000000", line(t, d, 12) * 0.8)
    return blurred(t, 4)


@tex(ROLE + "char_role_general.dds", ROLE + "char_role_admiral_nemo.dds")
def wall(w, h, name):
    return dither(wall_staff(w, h) if "general" in name else wall_deep(w, h), 3)


register("people.tsv")
