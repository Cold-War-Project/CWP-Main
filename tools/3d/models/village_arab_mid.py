"""The models village_arab_mid 01 and 02, built by tools/3d/villages.py, which also paints their texture."""
from villages import *


def court_house(p):
    """Concrete frame filled with hollow brick, round two sides of a walled court; the roof is a terrace and waits for a storey."""
    L = p.level
    main, wing = (-0.230, 0.020, 0.150, 0.170), (0.150, -0.110, 0.260, 0.170)
    patch(p, [(-0.25, -0.24), (0.04, -0.29), (0.24, -0.26), (0.285, -0.16), (0.28, 0.16), (0.18, 0.19), (-0.22, 0.19), (-0.26, 0.12)], "earth")
    top = block(p, main, "infill", high=0.070, blank="b")
    block(p, wing, "sandrender", high=0.070, blank="rb", parapet=0.012)
    # Head of the stair and the stair itself, up from the court.
    hut_ = (-0.225, 0.090, -0.140, 0.165)
    block(p, hut_, "sandrender", z=top, high=0.052, blank="fbrl", parapet=0.006)
    picture(p, hut_, "r", 0.5, top, 0.026, 0.042, cell("entries", 4, 16))
    stair(p, -0.120, 0.002, 90, 0.110, 0.070, 0.030)
    door(p, main, "f", joint(p, main, "f", "infill", 3), 4)
    awning(p, main, "f", 0.48, 0.98, 0.062, 0.060, 15)
    door(p, wing, "l", joint(p, wing, "l", "sandrender", 2), 10)
    stub(p, [(-0.080, 0.028), (0.030, 0.028), (0.140, 0.028), (0.140, 0.160), (0.030, 0.160)][:None if L == 0 else 3], top + 0.012)
    tank(p, 0.215, 0.120, top, "steel", 0.022, 0.032, legs=0.020)
    aerial(p, -0.180, 0.130, top + 0.052, 0.050)
    laundry(p, (-0.110, 0.120), (0.010, 0.120), top, 0.036, 2)
    if L == 0:
        crate(p, 0.170, -0.090, 0.215, -0.050, top, top + 0.006, cell("cloth", 14, 16), cell("cloth", 14, 16))
        pile(p, 0.060, 0.120, 0.115, 0.150, top + 0.020, 1, top)
    court(p, [(-0.225, 0.020), (-0.225, -0.215), (0.255, -0.215), (0.255, -0.110)], "infill", 0.040,
          ((1, 0.62, 0.066, cell("wide", 6, 8)),))
    palm_tree(p, -0.165, -0.150, 0.120, 0.068)
    beds(p, (-0.200, -0.095, -0.120, -0.025), (4, 6))
    shrub(p, 0.215, -0.170, 0.022)
    car(p, 0.040, -0.120, 25, 7)


def shop_house(p):
    """Two storeys at the roadside: a shop below, rooms above with a balcony, a low kitchen and goat shed behind."""
    L = p.level
    main, back = (-0.150, -0.140, 0.090, 0.040), (-0.150, 0.040, -0.020, 0.170)
    patch(p, [(-0.20, -0.24), (0.20, -0.27), (0.28, -0.20), (0.26, 0.12), (0.20, 0.20), (-0.14, 0.21), (-0.23, 0.10), (-0.24, -0.16)], "earth")
    first = STOREY + 0.006
    walls(p, main, 0.0 if L == 0 else -0.03, first, "sandrender", blank="frb")
    if L == 0:
        crate(p, *main, DEEP, 0.0, "concrete")
    # The upper storey stands out over the shop.
    upper = (-0.156, -0.158, 0.096, 0.040)
    top = block(p, upper, "ochre", z=first, high=0.066, cover="screed", blank="b")
    if L == 0:
        skinned(p, [(-0.156, -0.140, first), (0.096, -0.140, first), (0.096, -0.158, first), (-0.156, -0.158, first)], ("concrete", 0.3, 0.1))
    low = block(p, back, "mud", high=0.056, cover="earth", blank="f", parapet=0.008)
    for f, k in ((0.20, 5), (0.52, 4), (0.84, 5)):
        picture(p, main, "f", f, 0.0, 0.066, 0.050, cell("wide", k, 8))
    awning(p, main, "f", 0.36, 0.68, 0.056, 0.055, 8)
    balcony(p, upper, "f", 0.29, 0.71, first + 0.006, 0.026)
    picture(p, upper, "f", 0.5, first + 0.006, 0.048, 0.044, cell("entries", 8, 16))
    door(p, main, "r", 0.72, 5)
    stair(p, 0.112, -0.135, 0, 0.135, first, 0.030)
    picture(p, upper, "r", 0.75, first, 0.048, 0.046, cell("entries", 1, 16))
    # On the roof: stumps along one side, a reed shelter to sleep under, tank, heater and dish.
    stub(p, [(-0.148, -0.150), (-0.030, -0.150), (0.088, -0.150)], top + 0.012)
    tank(p, 0.060, 0.010, top, "black", 0.019, 0.034, legs=0.014)
    solar(p, -0.010, -0.010, top, 0, 0.056)
    dish(p, 0.070, -0.100, top, 25, 0.019)
    if L < 2:
        slab(p, [(-0.142, -0.095, top + 0.042), (-0.055, -0.095, top + 0.042), (-0.055, 0.030, top + 0.048), (-0.142, 0.030, top + 0.048)], ("mats", 0.12, 0.1))
        for x, y in ((-0.138, -0.090), (-0.059, -0.090), (-0.059, 0.025), (-0.138, 0.025))[:4 - 2 * L]:
            rod(p, (x, y, top), (x, y, top + 0.043), 0.006, "wood")
    straw(p, -0.095, 0.115, 0.034, low + 0.030) if L == 0 else None
    court(p, [(-0.020, 0.170), (0.215, 0.170), (0.215, -0.020), (0.130, -0.020)][::-1], "mud", 0.034, ((0, 0.5, 0.040, cell("doors", 1, 8)),))
    tree(p, 0.150, 0.105, 0.054, 3)
    if L == 0:
        laundry(p, (0.010, 0.060), (0.010, 0.155), seed=4)
        with grown(p, (0.07, 0.09), f=0.7):  # goats
            herd(p, 0.03, 0.05, 0.11, 0.13, 3, 2, 5)
    pickup(p, 0.185, -0.150, 10, 10)
    pile(p, -0.215, -0.120, -0.160, -0.085, 0.030, 1)


def build(variant):
    """Owner-built concrete houses of the 1960s to 1990s, from North Africa to the Ganges."""
    def one(sheet, level):
        p = Part(sheet, level)
        (court_house, shop_house)[variant - 1](p)
        return p.done()
    return one
