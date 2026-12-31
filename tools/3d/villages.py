"""Village and manor houses of the Cold War countryside, in five regions.

    blender --background --factory-startup -t 5 --python-exit-code 1 --python tools/3d/villages.py -- [OUT_DIR] [mesh names]

Original models and textures. Two trim sheets: cwp_village_01 (Europe, Latin America) and cwp_village_02 (East Asia, Middle
East and South Asia, Africa). A model file that does not exist yet is skipped.

WALLS. A wall name picks a stretch of a strip, one storey high, 16 bays to the strip, a window in most bays:
  sheet 01  brick, newbrick (1960s, wide windows), stone (grey rubble), whitestone; cream, grey, yellow, sage (render);
            pink, turquoise, orange, white (blue foot), for Latin America; adobe, lime (whitewashed adobe, red foot);
            planks (bare), paintplanks (faded blue-green); stucco (grand, tall windows), estate (brick and stone, tall
            windows), hacienda (white, barred windows), annexe (concrete panels, ribbon windows)
  sheet 02  greybrick, redbrick; limewash, ochre, cement, sky (render with a painted foot); tilewhite, tilepink (ceramic
            tiles, blue glass); timber (dark boards, paper windows), framed (plaster in a timber frame); infill (concrete
            frame, hollow brick), sandrender (the same, plastered); mud, laterite (small holes, 1 bay in 2); villa, sandvilla
            (round-headed windows); hall (red posts and lattice doors), colonial (white boards, louvred doors)
  A stretch is 8 bays long, 4 for cream..sage, pink..white, limewash..sky and the four last ones of sheet 01. Every wall also
  has a blank picture for gables, sides and yard walls: plain(p, wall, long, high) is its skin.
COVERS (roofs), names for every argument "cover":
  sheet 01  tile (red), oldtile (brown), slate, cement (asbestos cement), tin (grey), rust, felt, terrace (paving)
  sheet 02  kawara (grey East Asian tile), tile (red), glazed (green), tin, rust, screed (cement flat roof), earth (mud flat
            roof), thatch
PICTURES. cell(strip, k, n) is the skin of picture k of n:
  entries (16, house doors)  0 green panels, 1 brown with glass, 2 grey planks, 3 blue planks, 4 turquoise sheet steel, 5 brown
            steel with ornament, 6 red-brown double door, 7 white and blue double door, 8 sliding glass, 9 open, lit, 10 open
            behind a curtain, 11 round-headed double door, 12 white with a side light, 13 fly screen, 14 privy, 15 louvres
  wide (8, two or three times as wide as a door)  0 white garage door, 1 timber garage doors, 2 open garage, 3 glazed garden
            door, lit, 4 open shop, lit, 5 blue shop shutters, 6 green steel yard gate, 7 round-headed timber gate
  panes (16, windows)  0 white casement, 1 with green shutters, 2 dormer, 3 round, 4 frosted, 5 stair window, tall, 6 aluminium
            slider, 7 barred, 8 round-headed, 9 wooden lattice, 10 hole with a lintel, 11 glazed door, lit, 12 wide, three
            lights, 13 closed blue shutters, 14 louvred vent, 15 loft hatch
  arches (8, 1.4 : 1, open and dark inside)  0..3 round arches: white, cream, ochre, brick; 4 pointed segment in stone, 5 mud
            arch, 6 square opening between posts, 7 two slender arches
  cloth (16)  0 white, 1 cream, 2 red, 3 blue, 4 green, 5 yellow, 6 pink, 7 dark, 8 blue stripes, 9 red stripes, 10 green
            stripes, 11 canvas, 12 blue tarpaulin, 13 sacking, 14 carpet, 15 reed
  garden (8, seen from above)  0 cabbages, 1 beans, 2 bare soil, 3 maize, 4 lettuce, 5 flowers, 6 tomatoes on poles, 7 onions
  doors (8), goods (16), vehicles (16), coats (16): as in rural.py. goods 8..10 sawn timber, 0..2 sacks, 6 and 7 drums.
OTHER STRIPS  concrete, steel, wood, leaves, bark, palm, silo (galvanised), earth, hay (also grain laid out to dry), panels
  (solar, 16 to a repeat), hide (cattle), rail (balustrade, 32 bays), plain; only 01: conifer, pasture, gravel; only 02: screen (pierced
  blocks), mats (woven reed). There is no "sheet", "boards", "villa" or "block" strip: give rural.shed and open_shed walls such as
  "roof" or "concrete".

PIECES. p is the Part; box is (x0, y0, x1, y1); side is one of f(ront) r b l; levels 0/1/2 give the triangles.
  Houses
    walls(p, box, z0, z1, wall, storeys=1, blank="", skip="", shift=0)        8 a storey, more for long blank walls; blank: sides without windows
    house(p, box, wall, cover, storeys=1, turn=False, rise=0.5, blank="", hip=0, lip=0.012, high=STOREY, chimney=None, foot=True)
              30/14/14, 8 a further storey, a chimney 10 more, returns the height of the ridge. turn: ridge along y. hip: share of the half depth, 1 for a full hip.
              chimney: place along the ridge 0..1
    block(p, box, wall, storeys=1, cover=None, blank="", high=STOREY, parapet=0.014, z=0.0)    flat-roofed, 42/26/10
              returns the height of the roof. z above 0: an upper storey set on another block
    gable_roof, hip_roof(p, box, eave, ridge, cover, wall, turn=False, lip=0.012, hip=1)    6; 6 and 2 at the ends
    sweeping(p, box, eave, ridge, cover, wall, turn=False, lip=0.022, lift=0.010)    East Asian: hollow slopes, ridge, 40/6/6
    leanto(p, box, side, low, high, wall, cover, blank="", open=False, back=False)   side: the low side. 14/10/10; open: on
              posts, wall may be None; back: closes the high side too, for a shed that stands alone
    veranda(p, box, side, low, high, cover, posts=4, floor=0.010, rail=False)   40/22/2
    flat_top(p, box, z, wall, cover, high=0.014, wide=0.008)   roof inside a parapet, 26/18/2
    hut(p, x, y, r=0.085, wall="mud", cover="thatch", high=0.050, top=0.150, face=0)   round, 47/23/15, with its door
    granary(p, x, y, r=0.032)   on legs, 48/15/0
    stub(p, places, z, high=0.022)   column stumps with rods for the next storey, 22/6/0 each
    stack(p, x, y, z0, z1, wall="brick", w=0.012)   chimney, 10/10/0
    dormer(p, at, wide, high, pitch, cover, wall, k=2)   9/9/0; at: stand(x, y, turn, z) at the foot of its front;
              pitch: rise of the main roof per unit of depth
  On a wall. walls() paints bays(p, box, side, wall) windows on a side, about one every 0.09, in the middle of equal bays. Put a door
  between them, at f = joint(p, box, side, wall, k), or make it 0.048 wide so that it hides the window behind it.
    picture(p, box, side, f, z, wide, high, skin, out=0.004)   2/2/0, at place f 0..1 along the side
    door(p, box, side, f, k, wide=0.030, high=0.048, hood=None)   hood: a cover, 6/2/0
    window(p, box, side, f, z, k, wide=0.030, high=0.030)
    awning(p, box, side, f0, f1, z, deep=0.045, k=9, poles=True)   16/4/0
    balcony(p, box, side, f0, f1, z, deep=0.030, rail="rail")   16/14/0
    arcade(p, box, side, z0, z1, n, k)   n arched pictures side by side, 2 each /2/0
    stair(p, x, y, turn, long, high, wide=0.032, wall="cement")   solid outside stair rising to +y before the turn, 42/8/0
  On a roof or in the yard
    tank(p, x, y, z, kind="steel", r=0.020, high=0.034, legs=0.0)   kind: steel, black, blue,
              concrete, drum; 38/13/0, with legs 66/23/0
    water_tower(p, x, y, high=0.20, r=0.036)   73/34/7
    aerial(p, x, y, z, high=0.055)   30/0/0     dish(p, x, y, z, turn=0, r=0.020)   20/4/0
    solar(p, x, y, z, turn=0, wide=0.05)   tank and glass, 36/14/0
    laundry(p, a, b, z=0.0, high=0.036, seed=0)   38/8/0     woodpile(p, box, high=0.03, roof=None)   10/10/0
    outhouse(p, x, y, turn=0, wall="planks", cover="tin")   16/14/0     well(p, x, y)   50/13/0
    straw(p, x, y, r=0.04, high=0.05, strip="hay")   21/5/0     sacks: rural.pile(p, x0, y0, x1, y1, high, k)
    court(p, points, wall, high=0.036, gates=(), wide=0.008)   yard wall, 14 for a length of 0.25, longer ones
              more /6/4, 4 more for the ends; gates: (length, place 0..1, wide, skin) stand in it, a little higher than the wall
    patch(p, points, strip="earth", z=0.001, turn=False, edge=True, far=False)   ground in any convex
              outline: 2 a side for the bank (edge) and 2 and more a grid cell, so give paths and lawns inside a yard edge=False
    beds(p, box, kinds=(0, 1, 4), turn=False)   vegetable beds side by side along x, along y with turn; 10/2/0 a bed
    hedge(p, a, b, high=0.026, wide=0.020)   10/10/0     shrub(p, x, y, size=0.02)   15/5/0
    pickup(p, x, y, turn=0, k=7)   46/20/0
  From rural.py: tree, trees, fir (sheet 01), palm_tree, windbreak, fence, car, tractor, trailer, lorry, pile, bale, herd, shed,
  open_shed, steel_silo, windpump, field, grown. From factory_sawtooth.py: crate, lathe, pipe, rod, skinned, upright, stand,
  along, beside, cell, ladder, dark. Triangles there: tree 46/15/0, fir 24/5/3, palm_tree 34/16/0, car 36/20/0, tractor 84/18/0,
  trailer 44/10/0, lorry 76/20/0, a cow 34/10/0, bale 16/10/0, pile 10/10/10, open_shed 32/28/10, steel_silo 120/33/23,
  windpump 76/44/0, 0.25 of fence 11/2/0.
Level 1 needs no foot: its walls start at -0.03 and Part.done runs them down. Pieces that vanish at level 2 need no test.
"""
import math
import sys
from contextlib import contextmanager
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np

import factories
import kit
import rural
from factories import DEEP, Canvas
from models.factory_sawtooth import (along, beside, cell, crate, dark, ladder, lathe, pipe, rod, skinned, stand, upright)
from rural import (bale, car, coat, field, fir, grown, herd, lorry, open_shed, palm_tree, pile, shed, spread,
                   steel_silo, tractor, trailer, tree, trees, wheel, windbreak, windpump)

STOREY = 0.064
BAY = 64  # texels

# name: (strip, first bay, bays, cell of the strip plain)
WALLS = {
    "cwp_village_01": {
        "brick": ("brick", 0, 8, 0), "newbrick": ("brick", 8, 8, 1), "stone": ("stone", 0, 8, 2), "whitestone": ("stone", 8, 8, 3),
        "cream": ("render", 0, 4, 4), "grey": ("render", 4, 4, 5), "yellow": ("render", 8, 4, 6), "sage": ("render", 12, 4, 7),
        "pink": ("bright", 0, 4, 8), "turquoise": ("bright", 4, 4, 9), "orange": ("bright", 8, 4, 10), "white": ("bright", 12, 4, 11),
        "adobe": ("adobe", 0, 8, 12), "lime": ("adobe", 8, 8, 13), "planks": ("planks", 0, 8, 14), "paintplanks": ("planks", 8, 8, 15),
        "stucco": ("manor", 0, 4, 4), "estate": ("manor", 4, 4, 0), "hacienda": ("manor", 8, 4, 11), "annexe": ("manor", 12, 4, 5)},
    "cwp_village_02": {
        "greybrick": ("brick", 0, 8, 0), "redbrick": ("brick", 8, 8, 1), "limewash": ("render", 0, 4, 2), "ochre": ("render", 4, 4, 3),
        "cement": ("render", 8, 4, 4), "sky": ("render", 12, 4, 5), "tilewhite": ("tiled", 0, 8, 6), "tilepink": ("tiled", 8, 8, 7),
        "timber": ("timber", 0, 8, 8), "framed": ("timber", 8, 8, 9), "infill": ("frame", 0, 8, 10), "sandrender": ("frame", 8, 8, 11),
        "mud": ("mud", 0, 8, 12), "laterite": ("mud", 8, 8, 13), "villa": ("villa", 0, 8, 14), "sandvilla": ("villa", 8, 8, 15),
        "hall": ("manor", 0, 8, 0), "colonial": ("manor", 8, 8, 2)},
}
# name: (strip, where its stretch begins and ends)
COVERS = {
    "cwp_village_01": {"tile": ("tile", 0, 0.5), "oldtile": ("tile", 0.5, 1), "slate": ("slate", 0, 1), "cement": ("pale", 0, 1),
                       "tin": ("roof", 0, 0.5), "rust": ("roof", 0.5, 1), "felt": ("flat", 0, 0.5), "terrace": ("flat", 0.5, 1)},
    "cwp_village_02": {"kawara": ("kawara", 0, 1), "tile": ("tile", 0, 0.5), "glazed": ("tile", 0.5, 1), "tin": ("roof", 0, 0.5),
                       "rust": ("roof", 0.5, 1), "screed": ("flat", 0, 0.5), "earth": ("flat", 0.5, 1), "thatch": ("thatch", 0, 1)},
}


# ---------------------------------------------------------------- textures: walls

@contextmanager
def only(s, x0, x1):
    """What is painted inside keeps to these columns."""
    layers = s.colour, s.props, s.light, s.height
    kept = [layer.copy() for layer in layers]
    yield
    for layer, old in zip(layers, kept):
        layer[:, :x0], layer[:, x1:] = old[:, :x0], old[:, x1:]


def rubble(s, spread=0.16):
    """Field stones in lime mortar: soft lumps with darker joints."""
    y = 0
    while y < s.pixels:
        x, h = -s.rng.integers(0, 9), s.rng.integers(3, 6)
        while x < s.size:
            w = s.rng.integers(4, 12)
            s.dim(x, y, w, h, s.rng.uniform(1 - spread, 1 + spread))
            s.dim(x, y + h - 1, w - 1, 1, 0.76)
            s.dim(x, y + s.rng.integers(0, 2), 1, h - 1, 0.78)
            x += w
        y += h


def upright_boards(s, step=8, lap=False):
    if lap:  # weatherboards, lying
        for y in range(0, s.pixels, 4):
            s.dim(0, y, s.size, 4, s.rng.uniform(0.94, 1.06))
            s.dim(0, y + 3, s.size, 1, 0.66)
        return
    for x in range(0, s.size, step):
        s.dim(x, 0, step, s.pixels, s.rng.uniform(0.80, 1.18))
        s.dim(x, 0, 1, s.pixels, 0.6)


def ceramic(s):
    """Small glazed tiles, a joint every 4 texels."""
    for y in range(0, s.pixels, 4):
        s.dim(0, y, s.size, 1, 0.90)
    s.colour[:, ::4] *= 0.93


def straw_mud(s):
    s.colour *= np.clip(1 + 0.09 * s.noise(26, 10) + 0.05 * s.noise(4, 3), 0.6, 1.4)[..., None]
    for y in range(0, s.pixels, 5):
        s.dim(0, y, s.size, 1, 0.91)
    s.runs(120, (92, 72, 52), 0, 0.5, 0.35, 5, 0.7)


# The bare face of every wall: (colour, what it is made of, colour of the painted foot or None)
BRICKS, BOARDS = "bricks", "boards"
FACES = {
    "brick": ((134, 84, 66), BRICKS, None), "newbrick": ((156, 116, 86), BRICKS, None), "stone": ((134, 128, 114), rubble, None),
    "whitestone": ((190, 184, 166), rubble, None), "cream": ((184, 170, 138), None, (128, 120, 104)), "grey": ((150, 146, 134), None, (116, 112, 104)),
    "yellow": ((188, 156, 92), None, (124, 108, 86)), "sage": ((148, 158, 130), None, (108, 110, 98)), "pink": ((186, 118, 104), None, (128, 66, 58)),
    "turquoise": ((110, 150, 144), None, (62, 96, 104)), "orange": ((182, 130, 80), None, (128, 70, 48)), "white": ((194, 188, 172), None, (74, 102, 132)),
    "adobe": ((146, 114, 82), straw_mud, None), "lime": ((188, 178, 156), straw_mud, (140, 78, 58)), "planks": ((128, 108, 84), BOARDS, None),
    "paintplanks": ((108, 136, 128), "laps", None),
    "greybrick": ((122, 122, 116), BRICKS, None), "redbrick": ((146, 88, 66), BRICKS, None), "limewash": ((184, 180, 164), None, (112, 112, 106)),
    "ochre": ((184, 148, 92), None, (126, 84, 62)), "cement": ((142, 139, 130), None, None), "sky": ((130, 160, 170), None, (86, 108, 116)),
    "tilewhite": ((188, 190, 184), ceramic, None), "tilepink": ((190, 164, 146), ceramic, (136, 92, 78)), "timber": ((98, 76, 58), BOARDS, None),
    "framed": ((182, 174, 154), None, None), "infill": ((158, 96, 70), BRICKS, None), "sandrender": ((180, 158, 122), None, None),
    "mud": ((152, 122, 88), straw_mud, None), "laterite": ((156, 98, 68), straw_mud, (112, 72, 54)), "villa": ((192, 184, 164), None, None),
    "sandvilla": ((184, 160, 120), BRICKS, None),
}


def face(s, name):
    """Colour and make of a bare wall, from edge to edge."""
    colour, make, foot = FACES[name]
    s.colour[:] = np.array(colour) * (1 + s.rng.normal(0, 0.03, s.colour.shape[:2]))[..., None]
    s.props[..., 3] = 175
    if make is BRICKS:
        s.courses(0, s.pixels, 3, 102, 0.14)
    elif make is BOARDS:
        upright_boards(s)
    elif make == "laps":
        upright_boards(s, lap=True)
    elif make:
        make(s)
    if make is ceramic:
        s.props[..., 3], s.props[..., 1] = 85, 122
    s.weather(0.05, 60, 30)
    if foot:
        s.put((s.down / s.pixels - 0.80) * 40, foot)
    if make is None:  # plaster comes off in places
        s.blots(np.array(colour) * 0.72, 1.7, 0.6, 26, 12)


def opening(s, x, kind, name, k):
    """One window in the bay that begins at x."""
    h, plain = s.pixels, np.array(FACES[name][0], float)
    pale, room = np.minimum(plain * 1.15, 200), s.room(0.6)
    top, tall = h * 0.24, h * 0.46
    if kind == "old":
        s.casement(x + 19, top, 26, tall, (184, 180, 166), 2, (0.4,), room, 3, pale, over=3, curtain=0.6, blind=0.1)
    elif kind == "wide":
        s.casement(x + 9, top, 46, tall * 0.92, (186, 182, 170), 3, (), room, 3, pale, over=3, curtain=0.6, blind=0.2)
    elif kind == "shutter":
        tone = np.array(((74, 100, 82), (122, 78, 56), (78, 94, 112), (128, 118, 92))[k // 4 % 4])
        s.casement(x + 19, top, 26, tall, (184, 180, 166), 2, (0.4,), room, 3, pale, over=12, curtain=0.5)
        for a in (x + 9, x + 46):
            s.box(a, top - 1, 9, tall + 2, tone, 150, height=2)
            for y in range(int(top) + 1, int(top + tall), 3):
                s.dim(a + 1, y, 7, 1, 0.74)
    elif kind == "barred":
        s.box(x + 15, top - 2, 34, tall + 4, pale, height=2)
        s.casement(x + 18, top, 28, tall, (120, 88, 60), 2, (), room, 2, pale, over=4)
        for a in range(20, 46, 5):
            s.box(x + a, top + 1, 1, tall - 2, (40, 40, 40), light=0, height=2)
        s.box(x + 18, top + tall * 0.5, 28, 1, (40, 40, 40), light=0, height=2)
    elif kind == "hole":
        s.box(x + 21, top + 1, 22, 3, (96, 72, 50), height=2)
        s.box(x + 24, top + 4, 16, tall * 0.62, (44, 36, 30), 190, 60, light=70 if room else 0, height=-3)
        if k % 4 == 0:
            s.box(x + 24, top + 4, 8, tall * 0.62, (96, 112, 110), light=0, height=1)  # a leaf stands ajar
    elif kind == "slider":
        s.box(x + 9, top - 2, 46, tall + 4, pale, height=2)
        s.casement(x + 11, top, 42, tall, (172, 176, 176), 2, (), room, 2, None, tone=1.0, curtain=0.4)
        s.colour[s.cut(x + 13, top + 2, 38, tall - 4)] *= (0.84, 1.08, 1.16)
        s.box(x + 7, top - 4, 50, 3, pale * 0.95, height=3)
        s.dim(x + 9, top - 1, 46, 1, 0.55)
    elif kind == "round":
        s.arch(x + 32, top + 6, 17, 9, top + tall + 1, pale, height=2)
        s.arch(x + 32, top + 6, 13, 7, top + tall, (56, 70, 78), rough=45, light=room[1] if room else 0, height=-2)
        s.box(x + 31, top - 1, 2, tall + 1, (122, 92, 64), light=0)
        s.box(x + 19, top + tall * 0.42, 26, 1, (122, 92, 64), light=0)
        s.box(x + 15, top + tall + 1, 34, 2, pale, height=2)
    elif kind == "paper":
        s.box(x + 6, h * 0.20, 52, h * 0.60, (72, 54, 42), height=1)
        for i in range(3):
            s.box(x + 9 + i * 16, h * 0.22, 14, h * 0.56, (188, 180, 158), 150, light=130 if room else 0, height=-1)
            for a in (4, 9):
                s.box(x + 9 + i * 16 + a, h * 0.22, 1, h * 0.56, (110, 88, 66), light=0)
            for t in (0.36, 0.50, 0.64):
                s.box(x + 9 + i * 16, h * t, 14, 1, (110, 88, 66), light=0)
    elif kind == "tall":
        s.box(x + 15, h * 0.10, 34, h * 0.74, (182, 174, 152), height=2)
        s.box(x + 12, h * 0.07, 40, 3, (190, 182, 160), height=3)
        s.dim(x + 13, h * 0.07 + 3, 38, 1, 0.6)
        s.casement(x + 19, h * 0.16, 26, h * 0.62, (188, 184, 172), 2, (0.25, 0.5, 0.75), room, 3, None, curtain=0.5)
    elif kind == "ribbon":
        s.box(x, top - 1, BAY, tall, (112, 114, 108), height=-1)
        for i in range(2):
            s.casement(x + 1 + i * 32, top, 30, tall - 2, (168, 168, 158), 1, (), s.room(0.6), 3, None, blind=0.4, tilt=0.15)
    elif kind == "lattice":
        s.box(x, h * 0.06, BAY, h * 0.10, (84, 98, 84), height=2)
        s.box(x + 7, h * 0.18, 50, h * 0.68, (112, 62, 48), height=1)
        for i in range(4):
            a = x + 9 + i * 12
            s.box(a, h * 0.21, 10, h * 0.36, (150, 134, 104), 150, light=110 if room else 0, height=-1)
            for y in range(int(h * 0.22), int(h * 0.56), 3):
                s.box(a, y, 10, 1, (106, 60, 46), light=0)
            s.box(a + 5, h * 0.21, 1, h * 0.36, (106, 60, 46), light=0)
        s.box(x - 3, 0, 7, h, (126, 58, 44), height=3)
        s.dim(x + 4, 0, 2, h, 0.7)
    elif kind == "louvre":
        for a, w in ((x + 14, 17), (x + 33, 17)):
            s.box(a, h * 0.16, w, h * 0.70, (92, 118, 104), height=1)
            for y in range(int(h * 0.19), int(h * 0.82), 3):
                s.dim(a + 2, y, w - 4, 1, 0.66)
        s.box(x + 28, h * 0.22, 8, h * 0.6, (50, 48, 42), light=90 if room else 0, height=-2)
        s.box(x + 11, h * 0.12, 42, 2, pale, height=2)


def walls_of(*parts):
    """Painter of a wall strip. parts: (name of the face, kind of window, bays, a window in every how many bays, extra)."""
    def painter(s):
        first, h = 0, s.pixels
        for name, kind, count, every, extra in parts:
            with only(s, first * BAY, (first + count) * BAY):
                face(s, name)
                if extra:
                    extra(s)
                for k in range(first, first + count):
                    if k % every == 0:
                        opening(s, k * BAY, kind, name, k)
                s.blots(s.SOOT, 1.5, 0.3, 40, 20)
                s.runs(70, s.SOOT, 0.7, 0.05, 0.28, 4, 0.25)
                s.dim(0, 0, s.size, 2, 0.74)  # under the eaves
                s.foot(0.2, 0.76)
            first += count
    return painter


def concrete_frame(s):
    """Columns and ring beams of a house built by its owner."""
    tone = (150, 146, 134)
    for k in range(0, 17, 2):
        s.box(k * BAY - 4, 0, 8, s.pixels, tone, height=2)
        s.dim(k * BAY + 4, 0, 1, s.pixels, 0.7)
    s.box(0, 0, s.size, 5, tone, height=2)
    s.dim(0, 5, s.size, 1, 0.65)


def timber_frame(s):
    for k in range(16):
        s.box(k * BAY - 3, 0, 6, s.pixels, (92, 70, 54), height=1)
    for y in (0, s.pixels * 0.9):
        s.box(0, y, s.size, 4, (92, 70, 54), height=1)


def cornice(s):
    s.moulding(0, (1.12, 1.0, 0.84, 0.64), (176, 168, 146))


def quoins(s):
    cornice(s)
    for y in range(4, s.pixels, 6):
        s.box(4 * BAY - 2, y, 12, 4, (176, 166, 142), height=2)
        s.box(8 * BAY - 10, y, 9, 4, (176, 166, 142), height=2)


def panel_joints(s):
    for k in range(0, 17, 2):
        s.dim(k * BAY, 0, 2, s.pixels, 0.7)


def grey_foot(s):
    s.box(0, s.pixels * 0.84, s.size, s.pixels * 0.16, (128, 124, 114), height=1)


def plain_faces(names):
    """16 bare walls, one for every wall name, without a foot so that they fit gables, sides and yard walls."""
    def painter(s):
        for k, name in enumerate(names):
            with only(s, k * BAY, (k + 1) * BAY):
                face(s, name)
                if FACES[name][2]:
                    s.colour[int(s.pixels * 0.78):] = s.colour[:s.pixels - int(s.pixels * 0.78)]
                if name in ("infill", "framed"):
                    tone = (150, 146, 134) if name == "infill" else (92, 70, 54)
                    s.box(k * BAY, 0, 64, 3, tone, height=1)
                    s.box(k * BAY + 30, 0, 5, s.pixels, tone, height=1)
                s.runs(60, s.SOOT, 0, 0.3, 0.25, 4, 0.7)
                s.foot(0.25, 0.80)
    return painter


# ---------------------------------------------------------------- textures: roofs

def halves(first, second, tone):
    """Two roofs in one strip; tone is the colour of the second."""
    def painter(s):
        with only(s, 0, s.size // 2):
            first(s)
        with only(s, s.size // 2, s.size):
            s.colour[:] = np.array(tone) * (1 + s.rng.normal(0, 0.03, s.colour.shape[:2]))[..., None]
            second(s)
    return painter


def rusty(s):
    rural.tin(s)
    s.blots((132, 78, 48), -0.2, 0.75, 60, 24)
    s.blots((146, 142, 130), 1.0, 0.6, 26, 12)


def slate(s):
    s.courses(0, s.pixels, 3, 128, 0.14, lap=True, bed=0.74)
    s.weather(0.06, 60, 20)
    s.moss(0.35, 1.3)


def kawara(s):
    """Rolls and pans of East Asian roof tile, running down the slope."""
    x = np.arange(s.size) % 8
    s.colour *= np.where(x < 3, 1.22, np.where(x == 3, 0.62, 0.90))[None, :, None]
    s.height += np.where(x < 3, 1.5, 0)[None, :]
    for y in range(0, s.pixels, 4):
        s.dim(0, y + 3, s.size, 1, 0.76)
    s.weather(0.07, 40, 24)
    s.moss(0.35, 1.3)
    s.dim(0, s.pixels - 3, s.size, 3, 1.18)  # pale edge of the eaves


def paving(s):
    s.courses(0, s.pixels, 4, 170, 0.10)
    s.weather(0.05, 50, 16)
    s.blots(s.SOOT, 1.5, 0.3, 30, 10)


def screed(s):
    s.weather(0.06, 60, 20)
    s.blots((112, 108, 100), 0.8, 0.5, 50, 14)
    s.blots((88, 84, 78), 1.7, 0.5, 26, 10)  # where water stood


def mud_top(s):
    straw_mud(s)
    s.blots((122, 100, 74), 0.8, 0.5, 40, 14)


def thatch(s):
    s.colour *= np.clip(1 + 0.13 * s.noise(3, 9) + 0.04 * s.noise(70, 30), 0.6, 1.5)[..., None]
    s.height[:] = s.noise(3, 9)
    for y in range(0, s.pixels, 6):  # courses of bundles, their lower ends uneven
        s.put(np.clip(1 - np.abs(s.down - y - 5 - 0.8 * s.noise(9, 60)), 0, 1) * 0.35, (88, 74, 50))
    s.blots((112, 100, 78), 1.2, 0.4, 34, 12)
    s.dim(0, 0, s.size, 3, 0.8)


# ---------------------------------------------------------------- textures: pictures

def leaf(s, x, y, w, h, tone, boards=0, glass=0.0, light=0):
    """One door leaf: boards upright, or panels, with glass above."""
    s.box(x, y, w, h, tone, 130, 112, height=0)
    if boards:
        for a in range(0, int(w), boards):
            s.dim(x + a, y, 1, h, 0.66)
        for t in (0.15, 0.8):
            s.box(x, y + h * t, w, 2, np.array(tone) * 0.78, height=1)
    else:
        for t0, t1 in ((0.08, 0.46), (0.54, 0.92)):
            s.box(x + 3, y + h * t0, w - 6, h * (t1 - t0), np.array(tone) * 0.80, height=-1)
    if glass:
        s.box(x + 3, y + 3, w - 6, h * glass, (72, 86, 88), 45, 135, light=light, height=-2)
    s.dim(x, y, 1, h, 0.5)
    s.box(x + w - 5, y + h * 0.5, 2, 3, (170, 160, 128), 80, 130, height=1)


def entries(s):
    h = s.pixels
    frame, stone, steel_, dark_ = (150, 140, 118), (164, 156, 138), (96, 100, 98), (36, 32, 28)
    for k in range(16):
        x = k * BAY
        s.box(x, 0, 64, h, stone if k not in (2, 3, 6, 8, 14) else (104, 82, 62), height=1)
        s.box(x + 5, 3, 54, h - 3, dark_, height=-1)
        s.box(x, h - 3, 64, 3, (146, 141, 128), height=2)
    leaf(s, 8, 5, 48, h - 8, (66, 96, 76))
    s.box(22, 1, 20, 3, (226, 212, 172), light=220)
    leaf(s, 64 + 8, 5, 48, h - 8, (112, 78, 52), glass=0.42, light=120)
    leaf(s, 128 + 8, 5, 48, h - 8, (124, 112, 94), 8)
    leaf(s, 192 + 8, 5, 48, h - 8, (76, 106, 126), 8)
    leaf(s, 256 + 8, 5, 48, h - 8, (82, 140, 132))
    leaf(s, 320 + 8, 5, 24, h - 8, (110, 72, 50))
    leaf(s, 320 + 32, 5, 24, h - 8, (110, 72, 50))
    for a in (20, 44):
        s.spot(320 + a, h * 0.36, 7, 5, (178, 146, 88), inner=0.4, height=2)
        s.spot(320 + a, h * 0.70, 7, 5, (178, 146, 88), inner=0.4, height=2)
    for a, k, tone in ((8, 6, (118, 56, 44)), (32, 6, (118, 56, 44)), (8, 7, (188, 186, 174)), (32, 7, (188, 186, 174))):
        leaf(s, k * 64 + a, 5, 24, h - 8, tone)
    s.box(7 * 64 + 5, 3, 54, 2, (70, 100, 134), height=2)
    s.box(8 * 64 + 5, 4, 54, h - 7, (150, 156, 154), height=0)
    for a in (8, 33):
        s.box(8 * 64 + a, 6, 23, h - 11, (76, 96, 102), 45, 136, light=140, height=-2)
    s.box(9 * 64 + 7, 4, 50, h - 7, (74, 58, 42), light=120, height=-3)
    s.box(9 * 64 + 7, 4, 12, h - 7, (108, 86, 62), light=0, height=1)
    s.box(10 * 64 + 7, 4, 50, h - 7, (126, 60, 48), light=60)
    for a in range(0, 50, 6):
        s.dim(10 * 64 + 7 + a, 4, 2, h - 7, 0.7)
    s.arch(11 * 64 + 32, 14, 25, 11, h - 3, (104, 72, 48), height=-1)
    for a in range(9, 57, 6):
        s.dim(11 * 64 + a, 4, 1, h - 7, 0.72)
    s.box(11 * 64 + 31, 3, 2, h - 6, dark_)
    leaf(s, 12 * 64 + 8, 5, 34, h - 8, (190, 188, 178))
    s.box(12 * 64 + 45, 6, 11, h - 11, (84, 100, 104), 45, 135, light=150, height=-2)
    leaf(s, 13 * 64 + 8, 5, 48, h - 8, (156, 158, 146), glass=0.80, light=70)
    for y in range(8, int(h * 0.8), 3):
        s.dim(13 * 64 + 11, y, 42, 1, 0.7)
    leaf(s, 14 * 64 + 8, 3, 48, h - 5, (132, 114, 88), 8)
    s.spot(14 * 64 + 32, h * 0.22, 5, 3, dark_)
    s.box(15 * 64 + 8, 5, 48, h - 8, (120, 132, 120), height=0)
    for y in range(6, h - 4, 3):
        s.dim(15 * 64 + 10, y, 44, 1, 0.62)
    s.runs(50, s.SOOT, 0.1, 0.6, 0.3, 3, 0.4)


def wide(s):
    h = s.pixels
    for k in range(8):
        s.box(k * 128, 0, 128, h, (156, 149, 132), height=1)
        s.box(k * 128 + 6, 3, 116, h - 3, (34, 31, 28), 200, 60, height=-3)
    s.shutter(8, 4, 112, h - 5, (176, 176, 166), 7)
    s.box(8, h * 0.18, 112, 5, (96, 108, 110), 45, 135, light=40)
    for a in (136, 193):
        leaf(s, a, 4, 56, h - 5, (112, 84, 58), 7)
        s.box(a + 8, 7, 40, 6, (76, 88, 88), 45, 135, light=60, height=-1)
    s.box(256 + 24, h * 0.40, 80, h * 0.42, (112, 50, 42), 95, 130, height=-1)  # a car's tail
    s.box(256 + 34, h * 0.24, 60, h * 0.18, (56, 68, 74), 45, 135, light=30)
    for a in (28, 92):
        s.box(256 + a, h * 0.5, 8, 4, (156, 44, 34), light=80)
    for a in (20, 88):
        s.box(256 + a, h * 0.82, 20, h * 0.18, (30, 30, 30))
    s.box(384 + 6, 3, 116, h - 4, (182, 178, 166), height=0)
    for i in range(4):
        s.pane(384 + 9 + i * 28, 5, 25, h - 9, s.ROOMS[i % 4], curtain=0.5)
    s.box(512 + 6, 3, 116, h - 3, (76, 62, 48), light=90, height=-3)
    for j in range(3):
        s.box(512 + 10, 11 + j * 8, 108, 1, (120, 96, 68), light=60)
        for i in range(13):
            t = s.rng.integers(3, 7)
            s.box(512 + 11 + i * 8, 11 + j * 8 - t, 6, t, np.array(s.CARS[s.rng.integers(8)]) * 1.1 + 15, light=110)
    s.box(512 + 6, h - 8, 116, 8, (124, 104, 76), light=20, height=2)
    s.shutter(640 + 8, 4, 112, h - 4, (82, 116, 134), 3)
    s.box(640 + 62, 4, 4, h - 4, (64, 88, 100), height=2)
    for a in (8, 65):
        s.box(768 + a, 2, 55, h - 3, (76, 110, 88), 120, 118, height=1)
        for b in range(0, 55, 9):
            s.dim(768 + a + b, 2, 2, h - 3, 0.72)
        for t in (0.12, 0.5, 0.86):
            s.box(768 + a, h * t, 55, 2, (62, 90, 74), height=2)
    s.arch(896 + 64, 16, 56, 13, h - 1, (106, 76, 52), height=-1)
    for a in range(10, 120, 8):
        s.dim(896 + a, 3, 1, h - 4, 0.7)
    for t in (0.5, 0.8):
        s.box(896 + 9, h * t, 110, 2, (78, 56, 40), height=2)
    s.box(896 + 63, 3, 2, h - 4, (40, 32, 26))
    s.runs(60, s.RUST, 0.1, 0.6, 0.3, 3, 0.4)
    s.foot(0.12, 0.8)


def panes(s):
    h, white = s.pixels, (184, 180, 168)
    for k in range(16):
        s.box(k * 64, 0, 64, h, (170, 163, 146), height=1)
        s.box(k * 64, h - 3, 64, 3, (180, 173, 156), height=2)

    def glazed(k, lights, bars=(), frame=white, x=3, w=58, chance=0.7, **more):
        s.casement(k * 64 + x, 2, w, h - 5, frame, lights, bars, s.room(chance), 4, None, **more)

    glazed(0, 2, (0.4,), curtain=0.7)
    glazed(1, 2, (0.4,), x=17, w=30, curtain=0.7)
    for a in (2, 48):
        s.box(64 + a, 1, 14, h - 3, (78, 104, 84), height=2)
        for y in range(3, h - 4, 3):
            s.dim(64 + a + 2, y, 10, 1, 0.72)
    glazed(2, 2, (0.5,), curtain=0.5)
    s.spot(3 * 64 + 32, h / 2, 30, h * 0.46, (176, 168, 150), height=2)
    s.spot(3 * 64 + 32, h / 2, 23, h * 0.35, (60, 74, 82), rough=45, light=120, height=-2)
    s.box(3 * 64 + 31, 5, 2, h - 10, white, light=0)
    glazed(4, 1, blind=1)
    glazed(5, 3, (0.2, 0.4, 0.6, 0.8), chance=1)
    glazed(6, 2, frame=(170, 174, 174), curtain=0.4)
    glazed(7, 2, frame=(112, 84, 60))
    for a in range(6, 60, 8):
        s.box(7 * 64 + a, 2, 2, h - 5, (42, 42, 42), light=0, height=2)
    s.arch(8 * 64 + 32, 12, 27, 10, h - 3, (58, 72, 80), rough=45, light=130, height=-2)
    for a in (31, 18, 45):
        s.box(8 * 64 + a, 2, 2, h - 5, (122, 92, 64), light=0)
    s.box(9 * 64 + 2, 1, 60, h - 4, (100, 72, 52))
    for i in range(8):
        for j in range(4):
            s.box(9 * 64 + 4 + i * 7, 2 + j * (h - 5) / 4, 5, (h - 5) / 4 - 2, (178, 168, 142), light=90, height=-1)
    s.box(10 * 64, 0, 64, h, (150, 120, 88))
    s.box(10 * 64 + 4, 2, 56, 4, (92, 70, 50), height=2)
    s.box(10 * 64 + 9, 6, 46, h - 10, (42, 34, 28), 190, 60, light=50, height=-3)
    glazed(11, 2, (0.6,), chance=1)
    glazed(12, 3, curtain=0.8)
    for a in (3, 33):
        leaf(s, 13 * 64 + a, 2, 28, h - 5, (76, 108, 128), 7)
    s.box(14 * 64 + 4, 2, 56, h - 5, (112, 110, 98))
    for y in range(3, h - 4, 3):
        s.dim(14 * 64 + 4, y, 56, 1, 0.55)
    leaf(s, 15 * 64 + 6, 2, 52, h - 5, (112, 88, 64), 8)


def arches(tones):
    """Eight openings, 128 texels wide; tones colours the walls of 0..3."""
    def painter(s):
        h, black = s.pixels, dict(rough=205, spec=50, light=26, height=-4)
        for k in range(8):
            x, tone = k * 128, np.array((*tones, (150, 142, 124), (150, 120, 86), (180, 172, 152), (188, 180, 160))[k], float)
            s.box(x, 0, 128, h, tone, height=1)
            for a in (0, 2, 4):
                s.dim(x, h - 1 - a, 128, 1, 0.92)
            if k == 6:
                s.box(x + 9, h * 0.14, 110, h * 0.86, (50, 44, 38), **black)
                s.box(x + 9, h * 0.14, 110, 3, tone * 0.6)
                continue
            for c, half in (((64, 47),) if k != 7 else ((33, 24), (95, 24))):
                spring = h * (0.50 if k not in (4, 7) else 0.34)
                rise = h * (0.36 if k != 4 else 0.18)
                s.arch(x + c, spring, half + 5, rise + 3, h, np.minimum(tone * 1.14, 200), height=2)
                s.arch(x + c, spring, half, rise, h, (52, 46, 40), **black)
                s.dim(x + c + half * 0.45, spring, half * 0.5, h - spring, 1.35)  # light falls in on one side
        s.weather(0.04, 50, 20)
        s.runs(50, s.SOOT, 0, 0.3, 0.3, 4, 0.5)
        s.foot(0.12, 0.8)
    return painter


CLOTHS = [(190, 188, 178), (184, 170, 138), (148, 58, 48), (74, 98, 128), (86, 112, 84), (186, 154, 80), (178, 118, 112), (66, 62, 64),
          (76, 106, 136), (150, 64, 52), (84, 116, 92), (160, 148, 116), (66, 98, 128), (146, 122, 86), (126, 58, 50), (164, 140, 94)]


def cloth(s):
    h = s.pixels
    for k, tone in enumerate(CLOTHS):
        x = k * 64
        s.box(x, 0, 64, h, tone)
        if 8 <= k <= 10:
            for a in range(0, 64, 16):
                s.box(x + a, 0, 8, h, (186, 180, 162))
        if k == 14:
            s.box(x + 5, 2, 54, h - 4, (164, 132, 92))
            s.box(x + 9, 4, 46, h - 8, (94, 48, 46))
        if k == 15:
            for y in range(0, h, 2):
                s.dim(x, y, 64, 1, 0.78)
    s.weather(0.07, 14, 20)
    s.colour *= np.linspace(1.08, 0.84, h)[:, None, None]


def garden(s):
    h, rng = s.pixels, s.rng
    s.colour *= np.clip(1 + 0.12 * s.noise(5, 3) + 0.10 * np.cos(2 * np.pi * 4 * s.down / h), 0.5, 1.6)[..., None]
    leaves = ((104, 134, 84), (78, 112, 52), None, (116, 134, 62), (128, 154, 74), (92, 118, 60), (76, 104, 52), (104, 128, 82))
    for k, tone in enumerate(leaves):
        if tone is None:
            continue
        for j in range(4):
            y = (j + 0.5) * h / 4
            for a in range(4, 126, (9, 4, 0, 6, 7, 5, 8, 5)[k]):
                r = (3.6, 3.0, 0, 2.8, 2.8, 2.8, 3.2, 1.8)[k] * rng.uniform(0.75, 1.15)
                s.spot(k * 128 + a, y + rng.uniform(-0.8, 0.8), r * 1.1, r, np.array(tone) * rng.uniform(0.8, 1.2), height=2)
                if k == 5 and rng.random() < 0.75:
                    s.spot(k * 128 + a, y, 1.6, 1.4, ((176, 62, 54), (196, 168, 74), (190, 184, 172), (156, 88, 128))[rng.integers(4)], height=3)
                if k == 6:
                    s.box(k * 128 + a, y, 2, 2, (170, 62, 44), height=3)
                if k == 0:
                    s.spot(k * 128 + a, y, 1.4, 1.2, (150, 172, 124), height=3)


def panels(s):
    h = s.pixels
    for k in range(16):
        x = k * 64
        s.box(x, 0, 64, h, (150, 154, 152), 90, 125)
        s.box(x + 2, 1, 60, h - 2, (38, 50, 74), 48, 138)
        for a in range(2, 62, 6):
            s.box(x + a, 1, 1, h - 2, (86, 98, 116))
        s.line(x + 8, h, x + 34, 0, 4, (70, 88, 116))


def rail(s):
    """Balusters between a handrail and a slab; the gaps are dark, as nothing can be cut out here."""
    h = s.pixels
    s.colour[:] = (74, 70, 64)
    for k in range(128):
        s.box(k * 8, 0, 3, h, (170, 164, 146), height=1)
    for y in (0, h - 3):
        s.box(0, y, s.size, 3, (178, 172, 154), height=2)


def hay(s):
    s.colour *= np.clip(1 + 0.16 * s.noise(9, 3) + 0.08 * s.noise(3, 2), 0.5, 1.6)[..., None]


def gravel(s):
    s.colour *= np.clip(1 + 0.06 * s.noise(3, 2) + 0.06 * s.noise(60, 20), 0.6, 1.5)[..., None]
    for t in (0.3, 0.7):
        s.dim(0, s.pixels * t, s.size, 2, 0.92)


def screen(s):
    """Pierced concrete blocks."""
    h = s.pixels
    for k in range(64):
        for j in range(2):
            s.box(k * 16 + 3, 1 + j * h / 2, 10, h / 2 - 3, (62, 56, 48), light=20, height=-3)
            s.line(k * 16 + 3, 1 + j * h / 2, k * 16 + 13, (j + 1) * h / 2 - 2, 2, (176, 168, 148), height=1)


def mats(s):
    x, y = np.arange(s.size) // 4, np.arange(s.pixels)[:, None] // 3
    s.colour *= np.where((x + y) % 2, 1.12, 0.84)[..., None]
    for k in range(16):
        s.box(k * 64, 0, 3, s.pixels, (112, 88, 58), height=2)
    s.weather(0.08, 40, 8)


# name: (texels high, colour, painter, extra options of Sheet.strip)
COMMON = {
    "roof": (34, (138, 138, 132), halves(rural.tin, rusty, (140, 122, 108)), dict(rough=150, spec=112)),
    "doors": (40, (100, 100, 96), rural.doors, dict(grain=0.02)),
    "entries": (40, (100, 100, 96), entries, dict(grain=0.02)),
    "wide": (40, (100, 100, 96), wide, dict(grain=0.02)),
    "panes": (32, (100, 100, 96), panes, dict(grain=0.02)),
    "concrete": (16, (146, 141, 128), rural.concrete, {}),
    "steel": (12, (92, 98, 96), rural.steel, dict(rough=145, spec=115, metal=30)),
    "coats": (12, (120, 120, 120), rural.coats, dict(rough=95, spec=128, grain=0.015)),
    "wood": (12, (142, 124, 98), rural.wood, {}),
    "goods": (26, (100, 90, 70), rural.goods, {}),
    "vehicles": (34, (100, 100, 96), rural.vehicles, dict(grain=0.015)),
    "leaves": (20, (84, 104, 58), rural.leaves, dict(rough=210, grain=0.07)),
    "bark": (8, (112, 86, 62), rural.bark, dict(rough=215)),
    "palm": (12, (106, 122, 66), rural.palm, dict(rough=190)),
    "silo": (20, (164, 168, 164), rural.silo, dict(rough=95, spec=130, metal=70, grain=0.015)),
    "hide": (10, (120, 80, 60), rural.hide, {}),
    "cloth": (14, (160, 150, 130), cloth, dict(rough=205)),
    "garden": (30, (112, 86, 62), garden, dict(rough=215, grain=0.05)),
    "earth": (26, (146, 126, 98), rural.earth, dict(rough=215, grain=0.04)),
    "hay": (12, (178, 150, 92), hay, dict(rough=215, grain=0.07)),
    "panels": (14, (60, 70, 90), panels, dict(grain=0.01)),
    "rail": (10, (150, 144, 128), rail, {}),
}
STRIPS = {
    "cwp_village_01": {
        "brick": (44, (134, 84, 66), walls_of(("brick", "old", 8, 1, None), ("newbrick", "wide", 8, 1, None)), {}),
        "stone": (40, (134, 128, 114), walls_of(("stone", "old", 8, 1, None), ("whitestone", "shutter", 8, 1, None)), {}),
        "render": (44, (184, 170, 138), walls_of(("cream", "old", 4, 1, None), ("grey", "wide", 4, 1, None), ("yellow", "old", 4, 1, None), ("sage", "wide", 4, 1, None)), {}),
        "bright": (44, (190, 120, 104), walls_of(*((n, "barred", 4, 1, None) for n in ("pink", "turquoise", "orange", "white"))), {}),
        "adobe": (40, (146, 114, 82), walls_of(("adobe", "hole", 8, 1, None), ("lime", "barred", 8, 1, None)), {}),
        "planks": (40, (128, 108, 84), walls_of(("planks", "hole", 8, 1, None), ("paintplanks", "old", 8, 1, None)), {}),
        "manor": (48, (184, 170, 138), walls_of(("cream", "tall", 4, 1, cornice), ("brick", "tall", 4, 1, quoins), ("white", "barred", 4, 1, cornice),
                                                ("grey", "ribbon", 4, 1, panel_joints)), {}),
        "plain": (28, (150, 140, 120), plain_faces([n for n, v in list(WALLS["cwp_village_01"].items())[:16]]), {}),
        "arches": (40, (180, 172, 152), arches(((194, 188, 172), (184, 170, 138), (188, 140, 84), (138, 88, 68))), {}),
        "tile": (34, (146, 82, 60), halves(rural.tile, rural.tile, (122, 88, 68)), dict(rough=190)),
        "slate": (24, (96, 100, 106), slate, dict(rough=150)),
        "pale": (28, (142, 141, 133), rural.pale, dict(rough=185)),
        "flat": (22, (112, 110, 104), halves(rural.flat_roof, paving, (158, 112, 84)), dict(rough=205)),
        "conifer": (18, (56, 80, 58), rural.conifer, dict(rough=210, grain=0.07)),
        "pasture": (22, (112, 122, 72), rural.pasture, dict(rough=215, grain=0.05)),
        "gravel": (18, (150, 142, 124), gravel, dict(rough=215, grain=0.06)),
    },
    "cwp_village_02": {
        "brick": (42, (122, 122, 116), walls_of(("greybrick", "old", 8, 1, None), ("redbrick", "wide", 8, 1, None)), {}),
        "render": (44, (184, 180, 164), walls_of(("limewash", "old", 4, 1, None), ("ochre", "barred", 4, 1, None), ("cement", "slider", 4, 1, None), ("sky", "barred", 4, 1, None)), {}),
        "tiled": (42, (188, 190, 184), walls_of(("tilewhite", "slider", 8, 1, None), ("tilepink", "slider", 8, 1, None)), {}),
        "timber": (42, (98, 76, 58), walls_of(("timber", "paper", 8, 1, None), ("framed", "paper", 8, 1, timber_frame)), {}),
        "frame": (44, (158, 96, 70), walls_of(("infill", "slider", 8, 1, concrete_frame), ("sandrender", "barred", 8, 1, concrete_frame)), {}),
        "mud": (40, (152, 122, 88), walls_of(("mud", "hole", 8, 2, None), ("laterite", "hole", 8, 2, None)), {}),
        "villa": (44, (192, 184, 164), walls_of(("villa", "round", 8, 1, cornice), ("sandvilla", "round", 8, 1, cornice)), {}),
        "manor": (46, (122, 122, 116), walls_of(("greybrick", "lattice", 8, 1, None), ("limewash", "louvre", 8, 1, grey_foot)), {}),
        "plain": (28, (150, 140, 120), plain_faces([n for n, v in list(WALLS["cwp_village_02"].items())[:16]]), {}),
        "arches": (40, (180, 172, 152), arches(((192, 184, 164), (184, 170, 138), (184, 160, 120), (146, 88, 66))), {}),
        "kawara": (30, (94, 98, 100), kawara, dict(rough=140)),
        "tile": (26, (146, 82, 60), halves(rural.tile, rural.tile, (82, 108, 84)), dict(rough=175)),
        "flat": (22, (150, 145, 132), halves(screed, mud_top, (152, 126, 92)), dict(rough=210)),
        "thatch": (30, (150, 128, 88), thatch, dict(rough=215, grain=0.06)),
        "screen": (14, (164, 156, 138), screen, {}),
        "mats": (14, (164, 136, 90), mats, dict(rough=205)),
    },
}
# Beside the game's own ground, which is darker than all this looks in Blender (see rural.TONE).
TONE = {"garden": 0.78, "pasture": 0.68, "earth": 0.70, "gravel": 0.74, "hay": 0.82, "thatch": 0.88}
SEEDS = {"cwp_village_01": 71, "cwp_village_02": 72}


def paint(name):
    factories.BAYS.clear()
    factories.BAYS.update(rural.BAYS)
    sheet = Canvas(1024, seed=SEEDS[name])
    for strip, (pixels, colour, painter, more) in {**STRIPS[name], **COMMON}.items():
        painted = sheet.strip(strip, pixels, colour, **more)
        painter(painted)
        painted.colour *= TONE.get(strip, 1.0)
    sheet.walls, sheet.covers = WALLS[name], COVERS[name]
    return sheet.done()


# ---------------------------------------------------------------- shapes: skins and frames

GROWTH = 1.0  # one number to make every house larger; the farmhouses of rural.py stand 1.25 times as large as they are drawn


class Part(rural.Part):
    """rural.Part; level 1 also runs its walls down into the ground by itself, which saves every foot."""

    def done(self):
        self.verts = [(x * GROWTH, y * GROWTH, z * GROWTH if z > 0 else z) for x, y, z in self.verts]
        if self.level == 1:
            self.deepen(DEEP)
        return super().done()


def facing(box, side):
    """Frame of one side of a box: at(u along the side from its left end, v inwards, w up), its length and the depth behind it."""
    x0, y0, x1, y1 = box
    wide, deep = (x1 - x0, y1 - y0) if side in "fb" else (y1 - y0, x1 - x0)
    at = {"f": lambda u, v, w: (x0 + u, y0 + v, w), "r": lambda u, v, w: (x1 - v, y0 + u, w),
          "b": lambda u, v, w: (x1 - u, y1 - v, w), "l": lambda u, v, w: (x0 + v, y1 - u, w)}[side]
    return at, wide, deep


def plain(p, wall, long=0.1, high=STOREY):
    """Skin of a bare piece of this wall."""
    k, pixels = p.sheet.walls[wall][3], p.sheet.strips["plain"][1]
    share = min(high / STOREY, 1) * 0.9 + 0.1
    return "plain", min(long / high * share * pixels / p.sheet.size, 0.94 / 16), (k + 0.03) / 16, (1 - share if high > 0.03 else 0.05, 1.0 if high > 0.03 else 0.05 + share)


def cover_skin(p, cover, long, deep, seed=0.0):
    strip, lo, hi = p.sheet.covers[cover]
    fine = 1.6 if strip in ("roof", "pale") else 1.0  # corrugations are narrow
    repeat = min(long / max(deep, 1e-4) * p.sheet.strips[strip][1] / p.sheet.size * fine, (hi - lo) * 0.98)
    return strip, repeat, lo + (seed * 3.7 % 1) * (hi - lo - repeat)


def sunk(skin, low, high):
    """The skin of a wall whose foot is at low, under the ground: its picture ends at the ground and only runs on below it,
    so that windows keep their size and place at every level of detail. finish() lifts all but the foot by kit.GROUND_LIFT."""
    if low > -0.012:
        return skin
    strip, repeat, s, (t0, t1) = skin if len(skin) == 4 else (*skin, (0.0, 1.0))
    return strip, repeat, s, (t0, t1 + (t1 - t0) * -low / (high + kit.GROUND_LIFT))


def covered(p, points, cover, rows=(0.0, 1.0)):
    """Roof slope, bottom left first."""
    long, deep = math.dist(points[0], points[1]), math.dist(points[1], points[2]) / (rows[1] - rows[0])
    p.quad(points, *cover_skin(p, cover, long, deep, abs(points[0][0] + points[0][1] * 1.7)), rows)


def slab(p, points, skin):
    """A thin sheet, drawn from both sides."""
    skinned(p, points, skin)
    skinned(p, [(q[0], q[1], q[2] - 0.0008) for q in (points[1], points[0], points[3], points[2])], skin)


def triangle(p, points, wall):
    """Gable of a bare wall: foot left, foot right, top."""
    strip, repeat, s, (t0, t1) = plain(p, wall, math.dist(points[0], points[1]), max(points[2][2] - points[0][2], 0.02))
    p.face(points, [p.sheet.uv(strip, *q) for q in ((s, t1), (s + repeat, t1), (s + repeat / 2, t0))])


# ---------------------------------------------------------------- shapes: houses

def bays(p, box, side, wall):
    """How many windows walls() puts on this side."""
    return max(1, round(facing(box, side)[1] * p.sheet.strips[p.sheet.walls[wall][0]][1] / (p.sheet.size * STOREY) * 16))


def joint(p, box, side, wall, k=1):
    """Place 0..1 of the k-th joint between two painted windows, where a door 0.030 wide covers neither."""
    n = bays(p, box, side, wall)
    return min(k, n - 0.5) / n if n > 1 else 0.5


def walls(p, box, z0, z1, wall, storeys=1, blank="", skip="", shift=0):
    strip, first, count, _ = p.sheet.walls[wall]
    base = max(z0, 0)
    step = (z1 - base) / storeys
    for i, side in enumerate("frbl"):
        if side in skip:
            continue
        at, wide_, _ = facing(box, side)
        n = bays(p, box, side, wall)
        for j in range(storeys):
            low, high = base + j * step if j else z0, base + (j + 1) * step
            if side in blank or wide_ < 0.055:
                _bare(p, at, 0, wide_, low, high, wall)
                continue
            done = 0
            while done < n:  # a wall longer than the stretch begins it again
                m = min(count, n - done)
                a, b = wide_ * done / n, wide_ * (done + m) / n
                start = first + (shift + i + j * 2) % (count - m + 1)
                skinned(p, [at(a, 0, low), at(b, 0, low), at(b, 0, high), at(a, 0, high)], sunk((strip, m / 16, start / 16), low, high))
                done += m


def _bare(p, at, u0, u1, low, high, wall):
    """Windowless wall. Close up it is laid in pieces, because the picture of a bare wall is short."""
    n = max(1, round((u1 - u0) / 0.14)) if p.level == 0 else 1
    for k in range(n):
        u, v = (u0 + (u1 - u0) * f / n for f in (k, k + 1))
        skinned(p, [at(u, 0, low), at(v, 0, low), at(v, 0, high), at(u, 0, high)], sunk(plain(p, wall, v - u, high - max(low, 0)), low, high))


def _shell(p, box, z, top, wall, storeys, blank, foot):
    if z > 0:
        return walls(p, box, z, top, wall, storeys, blank)
    if foot and p.level == 0:
        crate(p, *box, DEEP, 0.0, "concrete")
    walls(p, box, 0.0 if p.level == 0 and foot else -0.03, top, wall, storeys, blank)


def _slopes(box, turn):
    """Frame in which the ridge runs along u: at, length, width."""
    x0, y0, x1, y1 = box
    if turn:
        return (lambda u, v, w: (x1 - v, y0 + u, w)), y1 - y0, x1 - x0
    return (lambda u, v, w: (x0 + u, y0 + v, w)), x1 - x0, y1 - y0


def gable_roof(p, box, eave, ridge, cover, wall, turn=False, lip=0.012):
    at, long, deep = _slopes(box, turn)
    lip = 0 if p.level == 2 else lip
    m, low = deep / 2, eave - (ridge - eave) / deep * 2 * lip
    covered(p, [at(-lip, -lip, low), at(long + lip, -lip, low), at(long + lip, m, ridge), at(-lip, m, ridge)], cover)
    covered(p, [at(long + lip, deep + lip, low), at(-lip, deep + lip, low), at(-lip, m, ridge), at(long + lip, m, ridge)], cover)
    triangle(p, [at(long, 0, eave), at(long, deep, eave), at(long, m, ridge)], wall)
    triangle(p, [at(0, deep, eave), at(0, 0, eave), at(0, m, ridge)], wall)
    if p.level == 0:  # underside of the verges, which stand clear of the gable
        for u, v in ((-lip, 0), (long, long + lip)):
            for a, b in ((-lip, m), (m, deep + lip)):
                z = (low, ridge) if a < m else (ridge, low)
                skinned(p, [at(u, b, z[1] - 0.001), at(v, b, z[1] - 0.001), at(v, a, z[0] - 0.001), at(u, a, z[0] - 0.001)], ("wood", 0.05, 0.3))


def hip_roof(p, box, eave, ridge, cover, wall=None, turn=False, lip=0.012, hip=1):
    """hip is the share of the half depth by which the ridge stops short of each end."""
    at, long, deep = _slopes(box, turn)
    lip = 0 if p.level == 2 else lip
    m, low = deep / 2, eave - (ridge - eave) / deep * 2 * lip
    a = min(m * hip, long / 2)
    b = long - a
    strip = p.sheet.covers[cover][0]
    for o in ([at(-lip, -lip, low), at(long + lip, -lip, low), at(b, m, ridge), at(a, m, ridge)],
              [at(long + lip, deep + lip, low), at(-lip, deep + lip, low), at(a, m, ridge), at(b, m, ridge)]):
        _, repeat, s = cover_skin(p, cover, long + 2 * lip, math.dist(o[0], o[3]), abs(o[0][0]))
        f = a / long  # the picture is not squeezed towards the ridge
        uv = [(s, 1), (s + repeat, 1), (s + repeat * (1 - f), 0), (s + repeat * f, 0)]
        n = 3 if b - a < 0.001 else 4  # a square house has a point, not a ridge
        p.face(o[:n], [p.sheet.uv(strip, *q) for q in uv[:n]])
    for o in ([at(long + lip, -lip, low), at(long + lip, deep + lip, low), at(b, m, ridge)], [at(-lip, deep + lip, low), at(-lip, -lip, low), at(a, m, ridge)]):
        _, repeat, s = cover_skin(p, cover, deep + 2 * lip, math.dist(o[0], o[2]), abs(o[0][1]))
        p.face(o, [p.sheet.uv(strip, *q) for q in ((s, 1), (s + repeat, 1), (s + repeat / 2, 0))])


def stack(p, x, y, z0, z1, wall="brick", w=0.012):
    if p.level == 2:
        return
    crate(p, x - w, y - w * 0.8, x + w, y + w * 0.8, z0, z1, plain(p, wall, 2 * w, z1 - z0), dark(p) if p.level == 0 else None)
    if p.level == 1:
        skinned(p, [(x - w, y - w * 0.8, z1), (x + w, y - w * 0.8, z1), (x + w, y + w * 0.8, z1), (x - w, y + w * 0.8, z1)], dark(p))


def house(p, box, wall, cover, storeys=1, turn=False, rise=0.5, blank="", hip=0, lip=0.012, high=STOREY, chimney=None, foot=True):
    """Dwelling with a pitched roof; returns the height of its ridge."""
    top = high * storeys
    _shell(p, box, 0, top, wall, storeys, blank, foot)
    ridge = top + rise * (box[2] - box[0] if turn else box[3] - box[1])
    if hip:
        hip_roof(p, box, top, ridge, cover, wall, turn, lip, hip)
    else:
        gable_roof(p, box, top, ridge, cover, wall, turn, lip)
    if chimney is not None:
        at, long, deep = _slopes(box, turn)
        x, y, _ = at(long * chimney, deep * 0.5, 0)
        stack(p, x, y, ridge - 0.03, ridge + 0.030, "brick" if "brick" in p.sheet.walls else "redbrick")
    return ridge


def flat_top(p, box, z, wall, cover, high=0.014, wide=0.008):
    x0, y0, x1, y1 = box
    if p.level == 2:
        return covered(p, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], cover)
    rim, wide = p.level == 0, wide if p.level == 0 else 0.001
    inner = x0 + wide, y0 + wide, x1 - wide, y1 - wide
    for side in "frbl":
        at, a, _ = facing(box, side)
        skin = plain(p, wall, a, high)
        skinned(p, [at(0, 0, z), at(a, 0, z), at(a, 0, z + high), at(0, 0, z + high)], skin)
        skinned(p, [at(a - wide, wide, z), at(wide, wide, z), at(wide, wide, z + high), at(a - wide, wide, z + high)], skin)
        if rim:
            skinned(p, [at(0, 0, z + high), at(a, 0, z + high), at(a - wide, wide, z + high), at(wide, wide, z + high)], ("concrete", 0.1, 0.1, (0, 0.3)))
    covered(p, [(inner[0], inner[1], z), (inner[2], inner[1], z), (inner[2], inner[3], z), (inner[0], inner[3], z)], cover)


def block(p, box, wall, storeys=1, cover=None, blank="", high=STOREY, parapet=0.014, z=0.0):
    """Flat-roofed house, or an upper storey on another one; returns the height of its roof."""
    top = z + high * storeys
    if p.level == 2:
        top += parapet
    _shell(p, box, z, top, wall, storeys, blank, True)
    flat_top(p, box, top, wall, cover or ("felt" if "felt" in p.sheet.covers else "screed"), parapet)
    return top


def sweeping(p, box, eave, ridge, cover, wall, turn=False, lip=0.022, lift=0.010):
    """East Asian roof: each slope hollow, its corners turned up, a heavy ridge."""
    if p.level:
        return gable_roof(p, box, eave, ridge, cover, wall, turn, lip * 0.8)
    at, long, deep = _slopes(box, turn)
    m = deep / 2
    low, mid, zm = eave - 0.004, m * 0.46, eave + (ridge - eave) * 0.36
    e = long * 0.16
    for flip in (False, True):
        def spot(u, v, w):
            return at(long - u, deep - v, w) if flip else at(u, v, w)
        us, zs = (-lip, e, long - e, long + lip), (low + lift, low, low, low + lift)
        for k in range(3):
            covered(p, [spot(us[k], -lip, zs[k]), spot(us[k + 1], -lip, zs[k + 1]), spot(us[k + 1], mid, zm), spot(us[k], mid, zm)], cover, (0.5, 1.0))
        covered(p, [spot(-lip, mid, zm), spot(long + lip, mid, zm), spot(long + lip, m, ridge), spot(-lip, m, ridge)], cover, (0.0, 0.5))
        # Gable: three corners below the hollow slope.
        strip, repeat, s, (t0, t1) = plain(p, wall, deep, ridge - eave)
        o = [spot(long, 0, eave), spot(long, deep, eave), spot(long, deep - mid, zm - 0.001), spot(long, m, ridge - 0.002), spot(long, mid, zm - 0.001)]
        f = mid / deep
        p.face(o, [p.sheet.uv(strip, s + repeat * a, t1 + (t0 - t1) * b) for a, b in ((0, 0), (1, 0), (1 - f, 0.36), (0.5, 1), (f, 0.36))])
        skinned(p, [spot(long, m, ridge - 0.002), spot(long + lip, m, ridge - 0.002), spot(long + lip, mid, zm - 0.002), spot(long, mid, zm - 0.002)], ("wood", 0.05, 0.3))
        skinned(p, [spot(-lip, m, ridge - 0.002), spot(0, m, ridge - 0.002), spot(0, mid, zm - 0.002), spot(-lip, mid, zm - 0.002)], ("wood", 0.05, 0.3))
    w = 0.004
    a, b = at(-lip * 0.8, m - w, 0), at(long + lip * 0.8, m + w, 0)
    crate(p, min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]), ridge - 0.006, ridge + 0.007, ("concrete", 0.3, 0.1), ("concrete", 0.3, 0.1))


def leanto(p, box, side, low, high, wall, cover, blank="", open=False, back=False, lip=0.008):
    """Sloping roof against a house; side is where it is low. The wall opposite is left out unless back is set."""
    at, a, d = facing(box, side)
    z = -0.03 if p.level else DEEP
    drop = (high - low) / d * lip
    lip = 0 if p.level == 2 else lip
    if not open:
        strip, first, count, _ = p.sheet.walls[wall]
        n = min(max(1, round(a * p.sheet.strips[strip][1] / (p.sheet.size * STOREY) * 16)), count)
        if side in blank:
            skinned(p, [at(0, 0, z), at(a, 0, z), at(a, 0, low), at(0, 0, low)], plain(p, wall, a, low))
        else:
            if z == DEEP:
                skinned(p, [at(0, 0, z), at(a, 0, z), at(a, 0, 0), at(0, 0, 0)], "concrete")
            z0 = 0 if z == DEEP else z
            skinned(p, [at(0, 0, z0), at(a, 0, z0), at(a, 0, low), at(0, 0, low)], sunk((strip, n / 16, first / 16), z0, low))
        for u, way in ((0, 1), (a, -1)):
            o = [at(u, d, z), at(u, 0, z), at(u, 0, low), at(u, d, high)]
            strip_, repeat, s, (t0, t1) = plain(p, wall, d, high)
            uv = [(s, t1), (s + repeat, t1), (s + repeat, t1 + (t0 - t1) * low / high), (s, t0)]
            p.face(o[::way], [p.sheet.uv(strip_, *q) for q in uv][::way])
    if back:
        skinned(p, [at(a, d, z), at(0, d, z), at(0, d, high), at(a, d, high)], plain(p, wall, a, high))
        if open:
            skinned(p, [at(0, d - 0.001, z), at(a, d - 0.001, z), at(a, d - 0.001, high), at(0, d - 0.001, high)], plain(p, wall, a, high))
    if open and p.level < 2:
        for k in range(3 if p.level == 0 else 2):
            u = 0.004 + (a - 0.008) * k / (2 if p.level == 0 else 1)
            rod(p, at(u, 0.004, -0.03), at(u, 0.004, low), 0.008, "wood")
    points = [at(-lip, -lip, low - drop), at(a + lip, -lip, low - drop), at(a + lip, d, high), at(-lip, d, high)]
    covered(p, points, cover)
    if p.level == 0:
        skinned(p, [(q[0], q[1], q[2] - 0.001) for q in (points[1], points[0], points[3], points[2])], ("wood", 0.1, 0.2))


def veranda(p, box, side, low, high, cover, posts=4, floor=0.010, rail=False):
    """Roof on posts along one side of a house: box is the ground it covers, side its open side."""
    at, a, d = facing(box, side)
    if p.level < 2 and floor:
        x0, y0, x1, y1 = box
        crate(p, x0, y0, x1, y1, DEEP if p.level == 0 else -0.03, floor, "concrete", "concrete", skip={"f": "b", "b": "f", "l": "r", "r": "l"}[side])
    n = posts if p.level == 0 else 2 if p.level == 1 else 0
    for k in range(n):
        u = 0.005 + (a - 0.010) * k / (n - 1)
        rod(p, at(u, 0.005, floor), at(u, 0.005, low), 0.008, "wood")
    lip = 0.008 if p.level < 2 else 0
    drop = (high - low) / d * lip
    points = [at(-lip, -lip, low - drop), at(a + lip, -lip, low - drop), at(a + lip, d, high), at(-lip, d, high)]
    covered(p, points, cover)
    if p.level == 0:
        skinned(p, [(q[0], q[1], q[2] - 0.001) for q in (points[1], points[0], points[3], points[2])], ("wood", 0.1, 0.2))
    if rail and p.level == 0:
        for u, v in ((0.0, 0.004), (0.002, 0.002)):
            o = [at(0, v, floor), at(a, v, floor), at(a, v, floor + 0.022), at(0, v, floor + 0.022)]
            skinned(p, o if u == 0 else [o[1], o[0], o[3], o[2]], ("rail", a * 0.9, 0.0))


def hut(p, x, y, r=0.085, wall="mud", cover="thatch", high=0.050, top=0.150, face=0):
    sides, turn = (10, 7, 5)[p.level], math.radians(face - 90) + math.pi / (10, 7, 5)[p.level]
    k = p.sheet.walls[wall][3]
    lathe(p, x, y, [(r, DEEP if p.level == 0 else -0.03), (r, high)], sides, "plain", 0.94 / 16, (k + 0.03) / 16, turn=turn)
    strip, lo, hi = p.sheet.covers[cover]
    d = r * 0.32 if p.level < 2 else r * 0.2
    lathe(p, x, y, [(r + d, high - d * 0.55), (0, top)], sides, strip, min(0.45, (hi - lo) * 0.9), lo + (x + y) % 0.05, turn=turn)
    if p.level == 2:
        return
    at = stand(x, y, face)
    v = -r * math.cos(math.pi / sides) - 0.003
    skinned(p, [at(-0.013, v, 0.0), at(0.013, v, 0.0), at(0.013, v, 0.040), at(-0.013, v, 0.040)], cell("entries", 9, 16))
    if p.level == 0:
        lathe(p, x, y, [(0.012, top - 0.016), (0, top + 0.008)], 5, "hay", 0.05)
        crate(p, -0.018, v - 0.014, 0.018, v + 0.004, -0.03, 0.005, "earth", "earth", at=at)


def granary(p, x, y, r=0.032):
    if p.level == 2:
        return
    n = 8 if p.level == 0 else 5
    lathe(p, x, y, [(r * 0.8, 0.018), (r, 0.066)] if p.level == 0 else [(r * 0.8, -0.03), (r, 0.066)], n, "mats", 0.25)
    lathe(p, x, y, [(r * 1.45, 0.056), (0, 0.105)], n, "thatch", 0.2)
    if p.level == 0:
        for k in range(4):
            a = math.pi * (k + 0.5) / 2
            q = x + r * 0.7 * math.cos(a), y + r * 0.7 * math.sin(a)
            rod(p, (*q, -0.03), (*q, 0.022), 0.008, "wood")


def stub(p, places, z, high=0.022):
    """Stumps of columns whose rods wait for the next storey."""
    if p.level == 2:
        return
    for x, y in places:
        if p.level:
            rod(p, (x, y, z), (x, y, z + high * 1.2), 0.009, "concrete")
            continue
        crate(p, x - 0.005, y - 0.005, x + 0.005, y + 0.005, z, z + high * 0.5, ("concrete", 0.02, 0.2), ("concrete", 0.02, 0.2))
        for d in (-0.0035, 0.0035):
            rod(p, (x + d, y + d, z + high * 0.4), (x + d * 1.3, y + d, z + high * 1.5), 0.003, "steel")


def dormer(p, at, wide, high, pitch, cover, wall, k=2):
    if p.level == 2:
        return
    h, up = wide / 2, wide * 0.42
    e, lip, back = high / pitch, 0.004, (high + up) / pitch
    skinned(p, [at(-h, 0, 0), at(h, 0, 0), at(h, 0, high), at(-h, 0, high)], cell("panes", k, 16))
    triangle(p, [at(-h, 0, high), at(h, 0, high), at(0, 0, high + up)], wall)
    skin = plain(p, wall, e, high)
    for s, way in ((h, 1), (-h, -1)):
        o = [at(s, 0, 0), at(s, e, high), at(s, 0, high)]
        p.face(o[::way], [p.sheet.uv("plain", skin[2] + skin[1] * a, b) for a, b in ((0, 1), (1, 0.2), (0, 0.2))][::way])
    d = lip * up / h
    covered(p, [at(h + lip, -lip, high - d), at(h + lip, e, high - d), at(0, back, high + up), at(0, -lip, high + up)], cover)
    covered(p, [at(-h - lip, e, high - d), at(-h - lip, -lip, high - d), at(0, -lip, high + up), at(0, back, high + up)], cover)


# ---------------------------------------------------------------- shapes: on a wall

def picture(p, box, side, f, z, wide, high, skin, out=0.004):
    if p.level == 2:
        return
    at, a, _ = facing(box, side)
    u = a * f - wide / 2
    skinned(p, [at(u, -out, z), at(u + wide, -out, z), at(u + wide, -out, z + high), at(u, -out, z + high)], skin)


def door(p, box, side, f, k, wide=0.030, high=0.048, hood=None):
    picture(p, box, side, f, 0.0, wide, high, cell("entries", k, 16))
    if p.level or not hood:
        return
    at, a, _ = facing(box, side)
    u, v = a * f - wide * 0.8, a * f + wide * 0.8
    o = [at(u, -0.026, high + 0.002), at(v, -0.026, high + 0.002), at(v, 0, high + 0.013), at(u, 0, high + 0.013)]
    covered(p, o, hood)
    skinned(p, [(q[0], q[1], q[2] - 0.001) for q in (o[1], o[0], o[3], o[2])], ("wood", 0.05, 0.3))


def window(p, box, side, f, z, k, wide=0.030, high=0.030):
    picture(p, box, side, f, z, wide, high, cell("panes", k, 16))


def awning(p, box, side, f0, f1, z, deep=0.045, k=9, poles=True):
    """Cloth, reed or tin over a door or a stall; k: picture of the strip cloth, or a skin."""
    if p.level == 2:
        return
    at, a, _ = facing(box, side)
    u, v = a * f0, a * f1
    skin = cell("cloth", k, 16) if isinstance(k, int) else k
    slab(p, [at(u, -deep, z - deep * 0.3), at(v, -deep, z - deep * 0.3), at(v, 0, z), at(u, 0, z)], skin)
    if poles and p.level == 0:
        for q in (u + 0.003, v - 0.003):
            rod(p, at(q, -deep + 0.003, -0.03), at(q, -deep + 0.003, z - deep * 0.3), 0.005, "wood")


def balcony(p, box, side, f0, f1, z, deep=0.030, rail="rail"):
    if p.level == 2:
        return
    at, a, _ = facing(box, side)
    u, v, h = a * f0, a * f1, 0.024
    skin, end = ((rail, (v - u) * 0.9, 0.0), (rail, deep * 0.9, 0.3)) if rail == "rail" else (rail, rail)
    front = [at(u, -deep, z - 0.005), at(v, -deep, z - 0.005), at(v, -deep, z + h), at(u, -deep, z + h)]
    skinned(p, front, skin)
    skinned(p, [at(v, -deep, z - 0.005), at(v, 0, z - 0.005), at(v, 0, z + h), at(v, -deep, z + h)], end)
    skinned(p, [at(u, 0, z - 0.005), at(u, -deep, z - 0.005), at(u, -deep, z + h), at(u, 0, z + h)], end)
    skinned(p, [at(u, -deep, z), at(v, -deep, z), at(v, 0, z), at(u, 0, z)], ("concrete", 0.1, 0.1))
    d = 0.0015
    skinned(p, [at(v, d - deep, z), at(u, d - deep, z), at(u, d - deep, z + h), at(v, d - deep, z + h)], skin)
    skinned(p, [at(v - d, 0, z), at(v - d, -deep, z), at(v - d, -deep, z + h), at(v - d, 0, z + h)], end)
    skinned(p, [at(u + d, -deep, z), at(u + d, 0, z), at(u + d, 0, z + h), at(u + d, -deep, z + h)], end)
    if p.level == 0:
        skinned(p, [at(u, 0, z - 0.005), at(v, 0, z - 0.005), at(v, -deep, z - 0.005), at(u, -deep, z - 0.005)], ("concrete", 0.1, 0.1))


def arcade(p, box, side, z0, z1, n, k):
    if p.level == 2:
        return
    for i in range(n):
        picture(p, box, side, (i + 0.5) / n, z0, facing(box, side)[1] / n, z1 - z0, cell("arches", k, 8))


def stair(p, x, y, turn, long, high, wide=0.032, wall="cement"):
    """Solid stair; its foot is at x, y and it climbs to +y before the turn."""
    if p.level == 2:
        return
    at, h, n = stand(x, y, turn), wide / 2, 6 if p.level == 0 else 1
    skin = plain(p, wall if wall in p.sheet.walls else "grey", long, high)
    for s, way in ((h, 1), (-h, -1)):
        o = [at(s, 0, -0.03), at(s, long, -0.03), at(s, long, high), at(s, 0, 0.0)]
        p.face(o[::way], [p.sheet.uv("plain", skin[2] + skin[1] * a, b) for a, b in ((0, 1), (1, 1), (1, 0.05), (0, 0.8))][::way])
    skinned(p, [at(h, long, -0.03), at(-h, long, -0.03), at(-h, long, high), at(h, long, high)], skin)
    if n == 1:
        return skinned(p, [at(-h, 0, 0), at(h, 0, 0), at(h, long, high), at(-h, long, high)], ("concrete", 0.1, 0.0))
    for k in range(n):
        v0, v1, z0, z1 = long * k / n, long * (k + 1) / n, high * k / n - 0.004, high * (k + 1) / n
        skinned(p, [at(-h, v0, z0), at(h, v0, z0), at(h, v0, z1), at(-h, v0, z1)], ("concrete", 0.05, 0.1, (0.5, 0.9)))
        skinned(p, [at(-h, v0, z1), at(h, v0, z1), at(h, v1, z1), at(-h, v1, z1)], ("concrete", 0.05, 0.1, (0.05, 0.3)))
        for s, way in ((h, 1), (-h, -1)):  # the end of each step above the slope of the side
            o = [at(s, v0, high * k / n), at(s, v1, z1), at(s, v0, z1)]
            p.face(o[::way], [p.sheet.uv("plain", skin[2] + 0.01 * a, 0.4 + 0.1 * b) for a, b in ((0, 1), (1, 0), (0, 0))][::way])


# ---------------------------------------------------------------- shapes: on roofs and in yards

TANKS = {"steel": ("silo", 0.4, 0.1), "black": ("coats", 0.05, 6.1 / 16), "blue": ("coats", 0.05, 2.1 / 16), "concrete": ("concrete", 0.3, 0.1),
         "drum": ("coats", 0.05, 8.1 / 16)}


def tank(p, x, y, z, kind="steel", r=0.020, high=0.034, legs=0.0):
    """Round water tank, on legs if wanted."""
    if p.level == 2:
        return
    strip, wide_, s = TANKS[kind]
    sides = 8 if p.level == 0 else 5
    low = z + legs
    profile = [(r, low), (r, low + high), (r * 0.35, low + high * 1.18)] if p.level == 0 else [(r, low), (r, low + high)]
    lathe(p, x, y, profile, sides, strip, wide_, s, cap=strip if kind in ("steel", "concrete") else "steel")
    if legs:
        d = r * 0.75
        if p.level:
            return crate(p, x - d, y - d, x + d, y + d, z, low, ("wood", 0.05, 0.1), "wood")
        slab(p, [(x - r, y - r, low), (x + r, y - r, low), (x + r, y + r, low), (x - r, y + r, low)], ("wood", 0.05, 0.1))
        for a, b in ((-d, -d), (d, -d), (d, d), (-d, d)):
            rod(p, (x + a, y + b, z - 0.03 * (z <= 0)), (x + a, y + b, low), 0.006, "steel")


def water_tower(p, x, y, high=0.20, r=0.036):
    n, body = (9, 6, 5)[p.level], high - 0.060
    if p.level == 2:
        return lathe(p, x, y, [(r * 0.7, -0.03), (r, high)], 3, "silo", 0.5, cap="silo")
    lathe(p, x, y, [(r, body), (r, high), (0, high + r * 0.5)], n, "silo", 0.6)
    slab(p, [(x - r, y - r, body), (x + r, y - r, body), (x + r, y + r, body), (x - r, y + r, body)], "steel")
    d = r * 0.8
    for a, b in ((-d, -d), (d, -d), (d, d), (-d, d)) if p.level == 0 else ((-d, -d), (d, d)):
        rod(p, (x + a * 1.25, y + b * 1.25, -0.03), (x + a, y + b, body), 0.008, "steel")
    if p.level == 0:
        rod(p, (x, y, -0.03), (x, y, body), 0.008, "steel")
        rod(p, (x - d, y - d, body * 0.15), (x + d, y - d, body * 0.85), 0.005, "steel")
        rod(p, (x - d, y + d, body * 0.85), (x - d, y - d, body * 0.15), 0.005, "steel")


def aerial(p, x, y, z, high=0.055):
    """Television aerial: a mast and three bars."""
    if p.level:
        return
    rod(p, (x, y, z), (x, y, z + high), 0.0035, "steel")
    rod(p, (x - 0.019, y, z + high * 0.92), (x + 0.019, y, z + high * 0.92), 0.0026, "steel")
    for u, w in ((-0.017, 0.015), (-0.004, 0.012), (0.012, 0.009)):
        rod(p, (x + u, y - w, z + high * 0.92), (x + u, y + w, z + high * 0.92), 0.0026, "steel")


def dish(p, x, y, z, turn=0, r=0.020):
    if p.level == 2:
        return
    at, n = stand(x, y, turn, z), 7 if p.level == 0 else 4
    ring = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    white = [p.sheet.uv("coats", (7.5 + 0.3 * c / r) / 16, 0.4 + 0.25 * d / r) for c, d in ring]
    front = [at(c, -0.004 + d * 0.5, r * 1.1 + d * 0.86) for c, d in ring]
    if p.level:
        p.face(front, white)
        return p.face([(q[0], q[1], q[2] - 0.001) for q in front[::-1]], white[::-1])
    hub = at(0, 0.004, r * 1.1 - 0.004)
    for k in range(n):
        j = (k + 1) % n
        uv = [white[k], white[j], p.sheet.uv("coats", 7.5 / 16, 0.6)]
        p.face([front[k], front[j], hub], uv)
        p.face([front[j], front[k], (hub[0], hub[1], hub[2] - 0.001)], [uv[1], uv[0], uv[2]])
    rod(p, at(0, 0.006, -0.004), at(0, 0.004, r * 1.1 - 0.004), 0.005, "steel")


def solar(p, x, y, z, turn=0, wide=0.05):
    """Solar water heater: a sloping glass and a lying tank above it."""
    if p.level == 2:
        return
    at, h = stand(x, y, turn, z), wide / 2
    glass = [at(-h, -0.020, 0.003), at(h, -0.020, 0.003), at(h, 0.012, 0.027), at(-h, 0.012, 0.027)]
    slab(p, glass, ("panels", 0.98 / 16, 0.01 / 16))
    if p.level:
        return crate(p, -h, 0.012, h, 0.024, 0.018, 0.032, ("silo", 0.1, 0.1), at=at, top=("silo", 0.1, 0.1))
    ring = [(0.016 - 0.008 * math.cos(math.pi * k / 3), 0.029 + 0.008 * math.sin(math.pi * k / 3)) for k in range(6)]
    for k in range(6):
        (a, b), (c, d) = ring[k - 1], ring[k]
        skinned(p, [at(-h - 0.003, a, b), at(h + 0.003, a, b), at(h + 0.003, c, d), at(-h - 0.003, c, d)], ("silo", 0.1, 0.1, (0.1, 0.5)))
    for u, way in ((h + 0.003, -1), (-h - 0.003, 1)):
        p.face([at(u, *q) for q in ring[::way]], [p.sheet.uv("silo", 0.1 + q[0], 0.3 + q[1]) for q in ring[::way]])
    for s in (-h * 0.8, h * 0.8):
        rod(p, at(s, 0.018, 0.0), at(s, 0.016, 0.026), 0.004, "steel")


def laundry(p, a, b, z=0.0, high=0.036, seed=0):
    if p.level == 2:
        return
    n = 5 if p.level == 0 else 2
    for k in range(n):
        f, w = (k + 0.5) / n, 0.38 / n * (1 + 0.2 * math.sin(k * 5 + seed))
        c, d = along(a, b, f - w), along(a, b, f + w)
        skin = cell("cloth", (0, 3, 1, 6, 0, 2, 5, 4)[(k + seed) % 8], 16)
        low = z + high * (0.22 + 0.2 * ((k * 3 + seed) % 3) / 2)
        upright(p, c, d, low, z + high * 0.95, skin)
        upright(p, *beside(d, c, 0.0008), low, z + high * 0.95, skin)
    if p.level == 0:
        for q in (a, b):
            rod(p, (*q, z - 0.03 * (z <= 0)), (*q, z + high), 0.005, "wood")
        rod(p, (*a, z + high * 0.96), (*b, z + high * 0.96), 0.002, "steel")


def woodpile(p, box, high=0.03, roof=None):
    """Split logs, their ends to the front; roof: a cover laid over them."""
    if p.level == 2:
        return
    x0, y0, x1, y1 = box
    crate(p, x0, y0, x1, y1, -0.03, high, cell("goods", 9, 16), None if roof else "wood")
    if roof:
        covered(p, [(x0 - 0.005, y0 - 0.006, high), (x1 + 0.005, y0 - 0.006, high), (x1 + 0.005, y1 + 0.003, high + 0.003), (x0 - 0.005, y1 + 0.003, high + 0.003)], roof)


def outhouse(p, x, y, turn=0, wall="planks", cover="tin"):
    if p.level == 2:
        return
    at, h, z, low = stand(x, y, turn), 0.015, DEEP if p.level == 0 else -0.03, 0.046
    bare = plain(p, wall, 0.03, STOREY)
    crate(p, -h, -h, h, h, z, low, bare, at=at)
    skinned(p, [at(-h, -h, low), at(h, -h, low), at(h, -h, low + 0.008), at(-h, -h, low + 0.008)], bare)
    d = h + 0.004
    covered(p, [at(d, d, low), at(-d, d, low), at(-d, -d, low + 0.010), at(d, -d, low + 0.010)], cover)
    skinned(p, [at(-0.010, -h - 0.002, 0.0), at(0.010, -h - 0.002, 0.0), at(0.010, -h - 0.002, 0.042), at(-0.010, -h - 0.002, 0.042)], cell("entries", 14, 16))
    if p.level == 0:
        for s, way in ((h, 1), (-h, -1)):
            o = [at(s, -h, low), at(s, h, low), at(s, -h, low + 0.008)]
            p.face(o[::way], [p.sheet.uv("plain", bare[2] + a, t) for a, t in ((0, 0.4), (0.02, 0.4), (0, 0.3))][::way])


def well(p, x, y):
    if p.level == 2:
        return
    n = 8 if p.level == 0 else 5
    lathe(p, x, y, [(0.018, -0.03), (0.018, 0.018)], n, "concrete", 0.2, cap="steel")
    if p.level == 0:
        for s in (-0.018, 0.018):
            rod(p, (x + s, y, -0.03), (x + s, y, 0.046), 0.006, "wood")
        rod(p, (x - 0.021, y, 0.043), (x + 0.021, y, 0.043), 0.008, "wood")
        crate(p, x + 0.022, y - 0.008, x + 0.032, y + 0.002, -0.01, 0.010, "silo", dark(p))


def straw(p, x, y, r=0.04, high=0.05, strip="hay"):
    """Heap of straw, dung or sand."""
    if p.level == 2:
        return
    n = 7 if p.level == 0 else 5
    lathe(p, x, y, [(r, -0.02), (r * 0.78, high * 0.55), (0, high)] if p.level == 0 else [(r, -0.02), (0, high)], n, strip, 0.2, (x + y) % 1, turn=x * 9)


def fence(p, points, high=0.030, step=0.125, rails=2, span=0.25):
    """rural.fence, which leaves its rails hanging in the air at level 2; a house does without."""
    if p.level < 2:
        rural.fence(p, points, high, step, rails, span)


def court(p, points, wall, high=0.036, gates=(), wide=0.008):
    """Yard wall along a line, seen from both sides, with gates in it."""
    h = wide / 2 if p.level < 2 else 0.0005
    for i, (a, b) in enumerate(zip(points, points[1:])):
        long = math.dist(a, b)
        c, d = beside(a, b, h)
        e, f = beside(b, a, h)
        foot = -0.05 if p.level == 0 else -0.03
        for u, v in ((c, d), (e, f)):
            _bare(p, lambda w, _, z: (*along(u, v, w / long), z), 0, long, foot, high, wall)
        if p.level < 2:
            top = high + 0.0004 * (i % 2)  # two copings meet at a corner
            skinned(p, [(*c, top), (*d, top), (*e, top), (*f, top)], ("concrete", long * 0.6, 0.1, (0.05, 0.4)))
        if p.level == 0 or p.level == 1 and i == 0:
            upright(p, f, c, foot, high, plain(p, wall, wide, high))
        if p.level == 0 or p.level == 1 and i == len(points) - 2:
            upright(p, d, e, foot, high, plain(p, wall, wide, high))
        for n, place, w, leaf_ in gates if p.level < 2 else ():
            if n != i:
                continue
            u, v = along(a, b, place - w / 2 / long), along(a, b, place + w / 2 / long)
            top, tone = high * 1.18, ("concrete", 0.03, 0.1)
            for s, t in ((u, v), (v, u)):
                upright(p, *beside(s, t, h + 0.003), -0.03, top, leaf_)
            q, r = beside(u, v, h + 0.003), beside(v, u, h + 0.003)
            skinned(p, [(*q[0], top), (*q[1], top), (*r[0], top), (*r[1], top)], tone)
            if p.level == 0:
                upright(p, r[1], q[0], -0.03, top, tone)
                upright(p, q[1], r[0], -0.03, top, tone)


def patch(p, points, strip="earth", z=0.001, turn=False, edge=True, far=False):
    """Yard, path or lawn in any convex outline, anticlockwise, with a low bank round it (edge). It is laid in bands between the grid lines that finish() cuts along
    anyway. far: also at level 2, as one flat piece."""
    if p.level == 2 and not far:
        return
    step = 0.25 if p.level < 2 else 0.5
    k = 0 if turn else 1
    dense = p.sheet.strips[strip][1] / p.sheet.size / 0.25
    lines = spread(min(q[k] for q in points), max(q[k] for q in points), step)

    def clip(shape, value, way):
        out = []
        for a, b in zip(shape, shape[1:] + shape[:1]):
            u, v = (a[k] - value) * way, (b[k] - value) * way
            if u >= -1e-9:
                out.append(a)
            if u * v < -1e-14:
                f = u / (u - v)
                out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
        return out

    for i, (low, high) in enumerate(zip(lines, lines[1:])):
        shape = clip(clip(list(points), low, 1), high, -1)
        if len(shape) > 2:
            base = math.floor(low / step + 1e-6) * step
            p.face([(*q, z) for q in shape], [p.sheet.uv(strip, q[1 - k] * dense + i * 0.29, 0.06 + 0.88 * min(max((q[k] - base) / step, 0), 1)) for q in shape])
    if edge and p.level < 2:
        out = 0.030  # a low bank, so that the yard does not lie there like a slab
        cx, cy = (sum(q[j] for q in points) / len(points) for j in (0, 1))
        rim = [(x + (x - cx) / math.hypot(x - cx, y - cy) * out, y + (y - cy) / math.hypot(x - cx, y - cy) * out) for x, y in points]
        for i in range(len(points)):
            j = (i + 1) % len(points)
            skinned(p, [(*rim[i], -0.021), (*rim[j], -0.021), (*points[j], z), (*points[i], z)], (strip, math.dist(points[i], points[j]) * dense, i * 0.2, (0.62, 0.82)))


def beds(p, box, kinds=(0, 1, 4), turn=False):
    """Vegetable beds side by side."""
    if p.level == 2:
        return
    x0, y0, x1, y1 = box
    n = len(kinds)
    for i, k in enumerate(kinds):
        a, b = (0.94 * (i + e) / n + 0.03 for e in (0.05, 0.95))
        bed = (x0, y0 + (y1 - y0) * a, x1, y0 + (y1 - y0) * b) if turn else (x0 + (x1 - x0) * a, y0, x0 + (x1 - x0) * b, y1)
        high = (0.010, 0.024, 0.004, 0.034, 0.008, 0.012, 0.022, 0.008)[k] if p.level == 0 else 0.005
        skin = ("garden", 0.98 / 8, (k + 0.01) / 8)
        x, y, u, v = bed
        top = [(x, y, high), (u, y, high), (u, v, high), (x, v, high)]
        skinned(p, top if u - x > v - y else top[1:] + top[:1], skin)
        if p.level == 0:
            crate(p, *bed, -0.02, high, ("garden", 0.98 / 8, (k + 0.01) / 8, (0.0, 0.3)))


def hedge(p, a, b, high=0.026, wide=0.020):
    if p.level == 2:
        return
    c, d = beside(a, b, wide / 2)
    e, f = beside(b, a, wide / 2)
    long, s = math.dist(a, b) * 0.7, (a[0] + a[1]) % 1
    m = [along(q, r, 0.2) for q, r in ((c, f), (d, e), (e, d), (f, c))]
    for i, (u, v, w, x) in enumerate(((c, d, m[1], m[0]), (e, f, m[3], m[2]), (d, e, m[2], m[1]), (f, c, m[0], m[3]))):
        skinned(p, [(*u, -0.03), (*v, -0.03), (*w, high), (*x, high)], ("leaves", long if i < 2 else 0.02, s + i * 0.3))
    skinned(p, [(*q, high) for q in m], ("leaves", long, s, (0.0, 0.3)))


def shrub(p, x, y, size=0.02):
    if p.level == 2:
        return
    n = 5
    lathe(p, x, y, [(size, -0.01), (size * 0.8, size), (0, size * 1.7)] if p.level == 0 else [(size, -0.01), (0, size * 1.7)], n, "leaves", 0.1, (x * 3 + y) % 1, turn=x * 20)


def pickup(p, x, y, turn=0, k=7):
    """Pickup, nose to -y before the turn, 0.088 long."""
    if p.level == 2:
        return
    at, c, L = stand(x, y, turn), coat(k), p.level
    low = 0.006 if L == 0 else -0.01
    crate(p, -0.018, -0.044, 0.018, 0.044, low, 0.022, c, c if L else None, at=at)
    if L == 0:
        skinned(p, [at(-0.018, -0.044, 0.022), at(0.018, -0.044, 0.022), at(0.018, 0.008, 0.022), at(-0.018, 0.008, 0.022)], c)
        skinned(p, [at(-0.018, 0.008, 0.014), at(0.018, 0.008, 0.014), at(0.018, 0.044, 0.014), at(-0.018, 0.044, 0.014)], dark(p))
        skinned(p, [at(0.018, 0.008, 0.014), at(-0.018, 0.008, 0.014), at(-0.018, 0.008, 0.022), at(0.018, 0.008, 0.022)], c)
        for s, way in ((0.0172, 1), (-0.0172, -1)):
            o = [at(s, 0.044, 0.014), at(s, 0.008, 0.014), at(s, 0.008, 0.022), at(s, 0.044, 0.022)]
            skinned(p, o if way > 0 else [o[1], o[0], o[3], o[2]], c)
        skinned(p, [at(-0.018, 0.0432, 0.014), at(0.018, 0.0432, 0.014), at(0.018, 0.0432, 0.022), at(-0.018, 0.0432, 0.022)], c)
    lower, upper = [(-0.016, -0.018), (0.016, -0.018), (0.016, 0.008), (-0.016, 0.008)], [(-0.013, -0.007), (0.013, -0.007), (0.013, 0.006), (-0.013, 0.006)]
    for i in range(4):
        j = (i + 1) % 4
        p.quad([at(*lower[i], 0.022), at(*lower[j], 0.022), at(*upper[j], 0.038), at(*upper[i], 0.038)], "vehicles", 0.05, 5.1 / 16, (0.15, 0.8))
    skinned(p, [at(*q, 0.038) for q in upper], c)
    if L == 0:
        for s in (-1, 1):
            for v in (-0.028, 0.027):
                wheel(p, at, s * 0.019, v, 0.009, 0)


# ---------------------------------------------------------------- output

HOUSES, MANOR = 0.62, 1.15  # half width of the ground decal
REGIONS = {"europe": "cwp_village_01", "latin": "cwp_village_01", "asia": "cwp_village_02", "arab": "cwp_village_02", "africa": "cwp_village_02"}
# mesh: (file in models/, arguments of its build() or None, texture, decal)
MODELS = {"cwp_village_%s_%s_%02d" % (region, rank, i): ("village_%s_%s" % (region, rank), i, sheet, HOUSES)
          for region, sheet in REGIONS.items() for rank in ("poor", "mid", "rich") for i in (1, 2)}
MODELS.update({"cwp_manor_%s_01" % region: ("manor_%s" % region, None, sheet, MANOR) for region, sheet in REGIONS.items()})
# Town houses for the poor, middle and rich of city hubs: one grid cell, taller and closer than in the village.
TOWN = 0.5
MODELS.update({"cwp_town_%s_%s_%02d" % (region, rank, i): ("town_%s_%s" % (region, rank), i, sheet, TOWN)
               for region, sheet in REGIONS.items() for rank in ("poor", "mid", "rich") for i in (1, 2)})
# Power stations of the open country: they need the sheet's solar panels and pasture.
POWER = 1.0
MODELS.update({"cwp_power_%s_01" % kind: ("power_" + kind, None, "cwp_village_01", POWER) for kind in ("solar", "wind")})
LIMITS = {HOUSES: (900, 320, 90), MANOR: (4000, 1400, 400), TOWN: (1600, 600, 200), POWER: (2800, 900, 250)}


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/cwp_village"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    kit.GROUND_CELL = 0.75
    farm, city = "generic_rural_farm_worlddecal", kit.WORLD_DECAL  # vanilla's own grounds, which fade into the grass
    sheets = {}
    for name, (file, variant, texture, half) in MODELS.items():
        if not kit.wanted(name):
            continue
        if not (HERE / "models" / (file + ".py")).exists():
            print("SKIPPED %s: no models/%s.py yet" % (name, file), flush=True)
            continue
        if texture not in sheets:
            sheets[texture] = paint(texture)
            sheets[texture].save(out, texture)
        build = kit.model(file)
        if variant:
            build = build(variant)
        levels = [build(sheets[texture], i) for i in range(3)]
        count = [sum(len(f.vertices) - 2 for o in level for f in o.data.polygons) for level in levels]
        spots = [v.co for v in levels[0][0].data.vertices]
        limit = LIMITS[half]
        note = "" if all(a <= b for a, b in zip(count, limit)) else "  OVER BUDGET %s" % (limit,)
        print("BUILT %s %s x %.2f..%.2f y %.2f..%.2f top %.2f%s" % (
            name, count, *(m(q[i] for q in spots) for i in (0, 1) for m in (min, max)), max(q.z for q in spots), note), flush=True)
        kit.WORLD_DECAL = city if half == TOWN else farm
        kit.publish(out, name, texture, levels, percent=(0.0, 12.0, 6.0), world_half=0.8 if half == TOWN else half, source="villages.py")


if __name__ == "__main__":
    main()
