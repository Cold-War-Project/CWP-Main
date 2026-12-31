"""What stands still at the fronts from 1946 to 2046: field positions, base camp, field hospital, first-aid post, siege gun.

    blender --background --factory-startup -t 2 --python-exit-code 1 --python tools/3d/field.py -- [OUT_DIR] [mesh names]
    blender --background --factory-startup -t 2 --python tools/3d/field.py -- look OUT_DIR MESH OUT.png [LEVEL] [views] [backs]

Use `look` here and not look.py: it shows the cut-out shapes (net, wire, grass) with their holes and stands grey
dummies of soldiers where the game puts real ones. Original models and textures; vanilla was measured, not copied.
A model file that does not exist yet is skipped.

SPACE. x right, y back, z up; the enemy and every front are at -y; z = 0 is the ground.
  1 metre = M = 0.594 units. A soldier is 1.05 high, a chest-high wall 0.60, a tent wall 1.0, a jeep 2.0 long, a lorry 3.8.
  Every vertex is lifted by the terrain below it, so nothing can be dug: a trench or foxhole is a parapet round a
  strip of `mud` at z 0.012. Walls start at LOW (-0.10) and need no bottom.

LANES, measured from gfx/map/army_dioramas/military_diorama_frontline.txt in this space. x, y of each:
  barricades      SOLDIERS below stand at y 0.45 to 1.0 between x -1.05 and 2.5, one at (-0.16, 1.82); they turn up to
                  30 degrees and shoot towards -y. Keep 0.35 round each free of anything over 0.12 high. The main wall
                  belongs at y -0.9 to 0.05 with its rear foot in front of y 0.12, top 0.45 to 0.66 where they shoot.
                  Free for bulky things: x -4 to -1.6 at y 0.3 to 3.4; x 3.0 to 5.5 at y -0.4 to 2.6; and x 0.3 to 1.3
                  at y 1.3 to 2.4. Wire at y -1.5 to -3.2. Reach x -4.4..5.5, y -3.2..3.5. Keep (-1, 3), (0, 3.1),
                  (2.25, 3.9), (4, 3.4) free: flag and horsemen.
  basecamp        reach x -3.1..3.4, y -2.35..2.8, height to 2.4. General at (-0.2, -2.4), flag at (-1.4, -2.0): keep
                  y < -1.7 free for x -1.9..0.3. Horsemen at (3.2, -1.0), guns at (-4.1, 0.3) and (-3.9, 2.7).
  field_hospital  reach x -5.4..4.2, y -3.0..3.0, height to 2.1; nothing at (1.3, -3.2), the first-aid post.
  first_aid       reach x -1.6..1.9, y -1.7..1.45, height to 1.5; a horseman stands at (1.25, -1.65).
  siege_howitzer  takes the place of ammunition lying beside the real, animated guns, turned any way, five times in
                  a front: reach 1.1 either way at most, so a gun must be short (trails folded) or leave the space.

MODEL FILES. `from field import *`, then
    def build(sheet, level):      # level 0, 1, 2
        p = Part(sheet, level)
        ...
        return p.done()
  SPOTS = {"fire_01": (x, y, z)} beside build() puts vanilla's camp fire with smoke there.
  p.at(x, y, turn=0, z=0, scale=1) moves what follows: `with p.at(2, 1, 30): p.crate(...)`, turn in degrees, anticlockwise.
  p.cut is a second Part for the cut-out sheet; draw on it with p.card() and the net and wire pieces only.
  Everything in factories.Part works too: box, side, drum, cone, dome, ball, band, tube, gabled, poly, quad, beam.
  The backs of faces are not drawn: p.sheet2(points, strip) lays a quad with both sides.

STRIPS of cwp_field_01, by p.quad(points, strip, repeats) or fit(strip, length, height); t 0 is the top of a wall:
  bags        4 courses x 10 sandbags; one repeat is 3.2 x 0.40 units
  bagtop      one row of 10 bags, 0.32 x 0.10 each; one bag is repeat 0.1, offset k / 10
  earth, clay, mud    dug soil with stones; cut clay with spade marks; trodden wet ground for floors
  planks      4 boards along the strip;   duck   duckboard, slats across;   logs   3 logs along;   logend   32 round ends
  iron        corrugated iron, ribs upright, rust
  canvas      olive tent wall, seams, 8 bays, pegged foot;   roof   olive tent roof, seams down the slope, ridge at t 0
  white       muted white canvas, 8 bays, for walls and roofs;   tarp   folded brown-green tarpaulin, 8 lengths with rope
  olive       painted steel with weld seams, rivets, dust;   concrete   stained
  drum        ribbed drum side, once round = repeat 1;   leaf   opaque camouflage garnish, for a net at level 2
  steel, rope, brass, pole, rubber, dark    thin parts, any length;   lamp   lit at night
  CELLS, single pictures: p.pic(points, name), points anticlockwise from bottom left:
    grille door glass headlamp ammo ammo_lid crate crate_top jerry jerry_side radio dials shells stove louvres case
    wheel drum_lid basket stretcher blanket map books cabinet reel kit bench_top tail firebox sheets box_open tyre_side
STRIPS of cwp_field_02 (alpha): net (camouflage net), wire (coils, seen from the side), strands (4 barbed strands),
  grass (tufts), brush (leafy branches). Night light is only in lamp, headlamp, dials and radio.

PIECES, methods of Part; triangles counted at levels 0 / 1 / 2:
  sandbags(path, high=0.6, deep=0.30, top=True)   wall along [(x, y), ...], enemy on the right-hand side of the walk, so
                                walk from -x to +x. 2 units long: 326 / 88 / 16, a third of it the single bags on top
  curve(points, step=0.4)       smooth path through a few points, coarser at levels 1 and 2: use it for every path
  bag(x, y, z, turn)            one bag 0.32 x 0.17 x 0.10: 18 / 10 / 6;   bagpile(x, y, count)  heap of them
  parapet(path, high=0.35, wide=0.7)   bank of earth along a path, 2 units: 54 / 16 / 10
  floor(points, strip="mud")    flat patch of trodden ground: 2 to 6
  foxhole(x, y, r=0.42, turn)   ring of bags, open to the rear, mud floor: 335 / 170 / 30;  kind="earth" 85 / 44 / 20
  trench(path, wide=0.7, high=0.5, revet="planks")   two banks, revetments (planks, logs, iron, clay) and duckboards,
                                3 units: 92 / 64 / 36
  bunker(x0, y0, x1, y1, high=0.75)    logs, earth roof, firing slit: 88 / 62 / 60
  coil(a, b, r=0.22)            concertina wire, 2 units: 24 / 12 / 4;   fence(points)  pickets and strands, 2 bays: 40 / 26 / 26
  hedgehog(x, y, size=0.75)     36 / 36 / 24;   tooth(x, y, high=0.55)  concrete, 10
  crate(x, y, long, wide, high, z=0, turn=0, kind="crate")   10, kind is any of CELLS;   ammo(x, y, turn, z)   10, open=True 20
  drum_can(x, y, z=0)           28 / 19 / 13;   jerry(x, y, turn, z)   16 / 10 / 10;   shell_pile(n=6)   132 / 84 / 10
  ridge_tent(long, wide, high, open=True)   112 / 84 / 14; ridge along y, entrance at -y
  frame_tent(long, wide, wall, high, strip="canvas", cover="roof")   198 / 72 / 14; the same; "white" for the hospital
  net(corners, high, sag)       camouflage net on poles over four (x, y): 192 / 84 / 16
  mast(x, y, high=3)            50 / 32 / 14;   lamp(x, y, high)  lit at night, 32 / 30 / 0;   guy(a, b)   6 / 6 / 0
  generator(), kitchen()        142 / 78 / 10 and 218 / 147 / 10;   wheel(x, y, z, r, wide)   44 / 28 / 20
  jeep(hood=False)              350 / 218 / 26;   lorry(tilt=True)   428 / 290 / 64; nose to -y, place them with p.at()
  stretcher(x, y, turn, z)      50 / 14 / 2;   table(long, wide, high)   36 / 36 / 2
  tuft(x, y, size)              4 / 4 / 0, also strip="brush" for leafy branches
  sweep(path, profile, strips)  any other bank or wall drawn along a path
"""
import math
import sys
from contextlib import contextmanager
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy
import numpy as np

import dds
import factories
import kit
import pdxblender
import pdxdata

M = 0.594
LOW = -0.10
SOLDIERS = [(0.17, 0.47), (0.87, 0.48), (1.64, 0.60), (2.21, 0.80), (0.44, 0.53), (2.45, 0.95), (0.04, 0.67), (-1.04, 0.60), (-0.16, 1.82), (1.62, 0.59), (-0.46, 1.00)]
SHEET, CUTS = "cwp_field_01", "cwp_field_02"
CELLS = ("grille door glass headlamp ammo ammo_lid crate crate_top jerry jerry_side radio dials shells stove louvres case "
         "wheel drum_lid basket stretcher blanket map books cabinet reel kit bench_top tail firebox sheets box_open tyre_side").split()

WALL, CAMP, HOSPITAL, AID, GUN = (5000, 2000, 600), (7000, 2500, 700), (4000, 1500, 450), (2500, 900, 300), (2200, 900, 300)
# mesh: (file in models/, triangles, levels take over below these shares of the screen, places of vanilla's worn ground)
SPREAD = ((0, 0, 1.5), (3, 0, 1.5), (-3, 1.5, 1.5))
MODELS = {"cwp_barricade_%s_01" % kind: ("barricade_" + kind, WALL, (0.0, 16.0, 6.0), SPREAD)
          for kind in ("irregular", "line", "skirmish", "trench", "squad", "mechanized")}
MODELS.update({
    "cwp_basecamp_01": ("basecamp", CAMP, (0.0, 10.0, 4.0), ((0, 0, 2), (3, 2, 2))),
    "cwp_field_hospital_01": ("field_hospital", HOSPITAL, (0.0, 10.0, 4.0), ((0, 0, 2),)),
    "cwp_first_aid_01": ("first_aid", AID, (0.0, 10.0, 4.0), ((0, 0, 1),)),
    "cwp_siege_howitzer_01": ("siege_howitzer", GUN, (0.0, 14.0, 5.0), ((0, 0, 1),)),
})
# The ground under a battle, one for each of the six battle dioramas; it takes the place of vanilla's mound, trench and wreck.
BATTLE = (7000, 2800, 700)
FIGHTS = ("irregular", "line", "skirmish", "squad", "trench", "mechanized")
MODELS.update({"cwp_battle_%s_01" % kind: ("battle_" + kind, BATTLE, (0.0, 14.0, 5.0), ((0, 0, 2.05), (-3, -5, 1.5), (3, -5, 1.5))) for kind in FIGHTS})
SOUND = {"cwp_basecamp_01": "event:/SFX/Ambience/3D/Hub/War/basecamp_diorama"}
SOUND.update({"cwp_battle_%s_01" % kind: "event:/SFX/Ambience/3D/Hub/War/battle_diorama" for kind in FIGHTS})


def standing(name):
    """Who stands on a battle's ground, from the diorama file, in this space: [(kind, x, y)]."""
    import re
    text = (HERE.parent.parent / "gfx/map/army_dioramas/military_diorama_battle.txt").read_text("utf-8-sig")
    block = text.split("diorama_battle_%s_01 = {" % name.split("_")[2])[1].split("\n}")[0]
    found = re.findall(r'name = "(\w+?)_\d+_loc"\s*position = \{\s*(\S+)\s+(\S+)\s+(\S+)', block)
    return [(kind, -float(x), -float(z)) for kind, x, _, z in found if kind in ("infantry", "cavalry", "artillery", "general", "flag")]


# ---------------------------------------------------------------- textures
OLIVE, DUST, EARTH, WOOD, RUST = (84, 88, 58), (134, 122, 94), (104, 84, 60), (126, 104, 74), (108, 66, 42)


def bag_row(s, y, h, shift=0.0, tone=1.0):
    """Ten filled bags side by side: round shoulders, tied ends, sag, weave."""
    w = s.size / 10
    u = ((s.across / w + shift) % 1.0)[None, :]
    k = np.floor(s.across / w + shift).astype(int) % 10
    v = np.clip((s.down - y) / h, 0, 1)
    inside = (s.down >= y) & (s.down < y + h)
    tones = s.rng.uniform(0.84, 1.12, 10)[k][None, :]
    warm = s.rng.uniform(-1, 1, 10)[k][None, :]
    edge = np.minimum(np.minimum(u, 1 - u) * w / (h * 0.42), 1)
    round_ = np.sqrt(np.clip(1 - (1 - edge) ** 2, 0, 1)) * np.sqrt(np.clip(1 - (2 * v - 1) ** 2, 0, 1))
    light = 0.40 + 0.78 * np.clip(round_ * (1.16 - 0.46 * v), 0, 1)
    base = np.stack([146 + 7 * warm, 130 + 2 * warm, 98 - 4 * warm], -1) * (tones * light * tone)[..., None]
    s.colour[:] = np.where(inside[..., None], base, s.colour)
    s.height[:] = np.where(inside, 5 * round_, s.height)


def paint():
    """The opaque sheet. The strips are listed at the top of this file."""
    sheet = factories.Canvas(1024, seed=1950)
    rng = sheet.rng

    s = sheet.strip("bags", 128, (60, 52, 40), 215, 70)
    for i in range(4):
        bag_row(s, i * 32, 32, 0.5 * (i % 2) + 0.07 * i)
    s.colour *= (1 + 0.05 * np.sin(s.across * 2.1) * np.sin(s.down * 2.1))[..., None]
    s.weather(0.07, 90, 40)
    s.blots((92, 96, 58), 1.3, 0.35, 50, 24)
    s = sheet.strip("bagtop", 32, (60, 52, 40), 215, 70)
    bag_row(s, 0, 32, 0, 1.08)
    s.weather(0.06, 60, 20)

    def soil(name, high, colour, stones, rough=225):
        s = sheet.strip(name, high, colour, rough, 60, grain=0.08)
        s.colour *= np.clip(1 + 0.20 * s.noise(9, 7) + 0.12 * s.noise(50, 24), 0.45, 1.6)[..., None]
        s.height[:] = 2.2 * s.noise(9, 7)
        for _ in range(stones):
            r = rng.uniform(1.5, 4)
            x, y = rng.integers(1024), rng.integers(high)
            s.spot(x + 1, y + 1, r * 1.3, r, np.array(colour) * 0.55)
            s.spot(x, y, r * 1.3, r, np.array((146, 134, 112)) * rng.uniform(0.7, 1.05), height=3)
        return s
    s = soil("earth", 64, EARTH, 150)
    s.blots((88, 94, 50), 1.1, 0.5, 40, 12)
    s = soil("clay", 32, (128, 100, 68), 30)
    for _ in range(70):
        x, y = rng.integers(1024), rng.integers(0, 20)
        s.line(x, y, x + rng.integers(-3, 4), y + 10, 1.5, (92, 70, 48), height=-2)
    s = soil("mud", 32, (86, 70, 52), 24, 195)
    s.blots((56, 48, 40), 0.7, 0.6, 26, 8, rough=120)

    def boards(name, high, count, colour, gap=(30, 26, 20)):
        s = sheet.strip(name, high, colour, 200, 70, grain=0.05)
        s.colour *= np.clip(1 + 0.12 * s.noise(150, 2), 0.6, 1.4)[..., None]
        for i in range(count):
            y, h = i * high / count, high / count
            s.dim(0, y, 1024, h, rng.uniform(0.82, 1.12))
            for x in np.arange(rng.integers(120), 1024, 256):
                s.box(x, y, 1, h, gap, height=-2)
                for d in (-4, 5):
                    s.box(x + d, y + h / 2, 2, 2, (60, 50, 42), height=1)
            s.box(0, y + h - 1.4, 1024, 1.4, gap, height=-3)
        return s
    s = boards("planks", 32, 4, WOOD)
    s.blots((74, 66, 50), 0.9, 0.6, 50, 8)
    s = sheet.strip("duck", 48, (34, 29, 23), 210, 60)
    for k in range(64):
        s.box(k * 16 + 2, 1, 11, 46, np.array(WOOD) * rng.uniform(0.7, 1.05), height=3)
        s.dim(k * 16 + 2, 1, 1, 46, 1.2)
    s.colour *= np.clip(1 + 0.12 * s.noise(3, 30), 0.6, 1.4)[..., None]
    s.blots((72, 60, 44), 0.8, 0.75, 40, 14)
    s = sheet.strip("logs", 48, (104, 84, 60), 210, 60, grain=0.06)
    s.colour *= np.clip(1 + 0.18 * s.noise(90, 3), 0.5, 1.5)[..., None]
    v = (s.down % 16) / 16
    s.colour *= (0.42 + 0.76 * np.sqrt(np.clip(1 - (2 * v - 0.9) ** 2, 0, 1)))[..., None]
    s.height[:] = 6 * np.sqrt(np.clip(1 - (2 * v - 1) ** 2, 0, 1))
    for _ in range(26):
        s.spot(rng.integers(1024), rng.integers(3) * 16 + 7, 3, 2, (66, 50, 36))
    s = sheet.strip("logend", 32, (40, 33, 26), 210, 60)
    for k in range(32):
        tone = rng.uniform(0.8, 1.1)
        s.spot(k * 32 + 16, 16, 15.5, 15.5, np.array((82, 64, 46)) * tone, height=3)
        s.spot(k * 32 + 16, 16, 13, 13, np.array((168, 140, 98)) * tone)
        for r in (10, 6.5, 3):
            s.spot(k * 32 + 16, 16, r, r, np.array((130, 102, 68)) * tone, inner=1 - 1.3 / r)

    s = sheet.strip("iron", 48, (112, 112, 104), 150, 110, 40)
    s.ribs(64, 0.22)
    s.weather(0.08, 60, 30)
    s.blots(RUST, 0.6, 0.8, 34, 20)
    s.runs(70, RUST, 0, 0.5, 0.6, 5, 0.8)
    s.foot(0.25, 0.7)

    def cloth(name, high, colour, wall, step=128, seam=0.72):
        s = sheet.strip(name, high, colour, 205, 70, grain=0.025)
        x = s.across[None, :]
        s.colour *= (1 + 0.10 * np.sin(2 * np.pi * x / step + 0.6) + 0.05 * s.noise(26, 60))[..., None]
        s.height[:] = 2.4 * np.sin(2 * np.pi * x / step) + 0.8 * s.noise(24, 60)
        for k in range(1024 // step):
            s.box(k * step, 0, 2, high, np.array(colour) * seam, height=1)
            s.box(k * step + 2, 0, 1, high, np.array(colour) * 1.16, height=2)
        if wall:
            s.box(0, 0, 1024, 3, np.array(colour) * 0.62)
            s.box(0, high * 0.86, 1024, 1.5, np.array(colour) * 0.70, height=1)
            for k in range(1024 // (step // 2)):
                s.box(k * step // 2 + 6, high * 0.88, 3, high * 0.12, np.array(colour) * 0.5)
            s.foot(0.30, 0.72)
        else:
            s.colour *= np.linspace(1.12, 0.92, high)[:, None, None]
            s.box(0, high - 3, 1024, 3, np.array(colour) * 0.66)
        s.blots(np.array(colour) * 0.72, 1.3, 0.4, 60, 20)
        return s
    cloth("canvas", 64, (98, 98, 68), True)
    s = cloth("roof", 48, (112, 111, 78), False)
    s.blots((132, 126, 98), 1.4, 0.4, 70, 30)
    s = cloth("white", 48, (166, 162, 146), True, seam=0.8)
    s.runs(40, (120, 114, 96), 0, 0.3, 0.3, 4, 0.8)
    s = cloth("tarp", 32, (94, 86, 62), False)
    s.height[:] += 3 * s.noise(20, 8)
    s.colour *= np.clip(1 + 0.14 * s.noise(20, 8), 0.6, 1.4)[..., None]
    for k in range(8):
        s.box(k * 128 + 62, 0, 4, 32, (150, 134, 98), height=4)
        s.dim(k * 128 + 66, 0, 3, 32, 0.6)

    s = sheet.strip("olive", 48, OLIVE, 150, 105, 10)
    s.weather(0.08, 120, 30)
    for k in range(8):
        s.box(k * 128, 0, 1, 48, (46, 48, 34), height=-2)
        s.dim(k * 128 + 1, 0, 1, 48, 1.25)
    for y in (3, 44):
        s.rivets(y, 16)
    s.colour[0] *= 1.25
    s.blots(DUST, 1.0, 0.5, 60, 16)
    s.blots(RUST, 1.9, 0.6, 12, 6)
    s.foot(0.35, 0.80)

    cells(sheet, rng)
    s = sheet.strip("drum", 32, (82, 88, 60), 130, 110, 30)
    s.colour *= (1 + 0.16 * np.cos(2 * np.pi * s.across / 512))[None, :, None]
    for y in (0, 10, 20, 30):
        s.box(0, y, 1024, 2, (106, 112, 80), height=4)
        s.dim(0, y + 2, 1024, 1, 0.6)
    s.blots(RUST, 1.2, 0.7, 60, 6)
    s.runs(30, RUST, 0, 0.5, 0.5, 14, 0.5)
    s = sheet.strip("concrete", 32, (128, 124, 112), 205, 80, grain=0.05)
    s.weather(0.10, 60, 12)
    s.runs(60, (84, 80, 70), 0, 0.3, 0.5, 6, 0.8)
    s.blots((92, 88, 74), 1.1, 0.6, 30, 10)
    s = sheet.strip("leaf", 32, (64, 72, 42), 225, 50, grain=0.08)
    s.foliage(9, 5, 0.9)
    for colour in ((108, 104, 62), (44, 50, 32), (104, 84, 54)):
        s.blots(colour, 0.8, 0.9, 16, 8)
    for name, high, colour, rough, metal in (("steel", 16, (92, 94, 90), 110, 120), ("rope", 8, (150, 132, 96), 220, 0), ("brass", 8, (166, 132, 66), 90, 150),
                                             ("pole", 8, (112, 90, 62), 205, 0), ("rubber", 8, (42, 41, 39), 190, 0), ("dark", 8, (26, 25, 22), 210, 0), ("lamp", 8, (226, 208, 160), 80, 0)):
        s = sheet.strip(name, high, colour, rough, 110 if metal else 70, metal, grain=0.05)
        s.weather(0.10, 40, 6)
        if name in ("steel", "pole"):
            s.colour *= np.linspace(1.15, 0.8, high)[:, None, None]
            s.blots(RUST if name == "steel" else (70, 56, 40), 1.3, 0.6, 30, 4)
        elif name in ("rope", "rubber"):
            s.colour *= np.where((s.across + s.down * 1.5) % 8 < 3, 0.66, 1.1)[..., None]
        elif name == "lamp":
            s.light[:] = 230
    return sheet.done()


def cells(sheet, rng):
    """Two strips of sixteen pictures, 64 texels square."""
    size = 64
    strips = [sheet.strip("cells%d" % i, size, OLIVE, 150, 100, 10) for i in range(2)]

    def boards(s, x, colour, count, across=False, frame=True):
        s.box(x, 0, 64, 64, np.array(colour) * 0.4, 200, 70, 0)
        for i in range(count):
            a, w = i * 64 / count, 64 / count - 1
            tone = np.array(colour) * rng.uniform(0.84, 1.12)
            s.box(x, a, 64, w, tone, height=0) if across else s.box(x + a, 0, w, 64, tone, height=0)
        if frame:
            for box in ((0, 0, 64, 7), (0, 57, 64, 7), (0, 0, 7, 64), (57, 0, 7, 64)):
                s.box(x + box[0], box[1], box[2], box[3], np.array(colour) * 1.12, height=3)
            s.dim(x + 7, 7, 50, 2, 0.55)
            s.dim(x + 7, 7, 2, 50, 0.65)

    def rim(s, x, light=1.2, dark=0.65):
        for box, f in (((0, 0, 64, 2), light), ((0, 0, 2, 64), light), ((0, 62, 64, 2), dark), ((62, 0, 2, 64), dark)):
            s.dim(x + box[0], box[1], box[2], box[3], f)

    for number, name in enumerate(CELLS):
        s, x = strips[number // 16], number % 16 * 64
        put = lambda a, b, w, h, colour, **look: s.box(x + a, b, w, h, colour, **look)
        ring = lambda a, b, r, colour, inner=0.0, **look: s.spot(x + a, b, r, r, colour, inner, **look)
        if name == "grille":
            put(6, 8, 52, 50, (24, 25, 20), height=-4)
            for i in range(9):
                put(8 + i * 5.6, 8, 3, 50, (96, 100, 68), height=1)
        elif name == "door":
            put(2, 2, 60, 60, (74, 78, 52)); put(6, 6, 52, 22, (52, 60, 62), rough=60)
            s.line(x + 8, 26, x + 30, 8, 5, (84, 94, 94)); put(6, 28, 52, 2, (110, 114, 80), height=2)
            put(48, 34, 8, 3, (40, 42, 32), height=3); put(4, 2, 1, 60, (40, 42, 30)); put(59, 2, 1, 60, (40, 42, 30))
        elif name == "glass":
            put(0, 0, 64, 64, (60, 64, 44)); put(4, 5, 56, 54, (46, 56, 60), rough=45, spec=135)
            s.line(x + 12, 52, x + 40, 12, 8, (76, 88, 92), rough=45); put(31, 4, 2, 56, (60, 64, 44))
        elif name == "headlamp":
            ring(32, 32, 31, (58, 60, 44), height=3); ring(32, 32, 25, (196, 190, 168), rough=50, light=110); ring(26, 24, 8, (226, 222, 206), light=150)
        elif name in ("ammo", "ammo_lid", "case"):
            put(0, 0, 64, 64, (88, 92, 58) if name != "case" else (76, 80, 54)); rim(s, x)
            if name == "ammo":
                put(0, 13, 64, 2, (46, 48, 32), height=-2); put(24, 6, 16, 16, (64, 66, 46), height=3); put(27, 9, 10, 9, (108, 112, 82), height=4)
                put(8, 32, 26, 3, (150, 142, 84)); put(8, 38, 18, 3, (150, 142, 84)); put(8, 44, 22, 2, (150, 142, 84))
            elif name == "ammo_lid":
                put(22, 29, 20, 6, (54, 56, 40), height=4); put(5, 5, 54, 1, (62, 64, 44), height=-1); put(5, 58, 54, 1, (62, 64, 44), height=-1)
            else:
                for a in (12, 30, 48):
                    put(a, 0, 4, 64, (92, 96, 66), height=3)
                put(24, 30, 16, 4, (40, 40, 34), height=3)
        elif name == "crate":
            boards(s, x, WOOD, 5, True); s.line(x + 8, 55, x + 56, 8, 6, np.array(WOOD) * 1.05, height=2)
        elif name == "crate_top":
            boards(s, x, WOOD, 6)
        elif name == "bench_top":
            boards(s, x, (134, 112, 80), 4, frame=False)
        elif name == "tail":
            boards(s, x, (84, 86, 56), 4, True, False); put(10, 0, 4, 64, (50, 52, 38), height=3); put(50, 0, 4, 64, (50, 52, 38), height=3)
        elif name in ("jerry", "jerry_side"):
            put(0, 0, 64, 64, (82, 88, 54)); rim(s, x)
            if name == "jerry":
                for a, b, c, d in ((10, 12, 54, 54), (54, 12, 10, 54)):
                    s.line(x + a, b, x + c, d, 6, (100, 106, 70), height=3)
                    s.line(x + a + 3, b + 2, x + c + 3, d + 2, 2, (54, 58, 36), height=0)
            else:
                put(30, 0, 4, 64, (60, 64, 40), height=-2)
        elif name in ("radio", "dials"):
            put(0, 0, 64, 64, (70, 74, 52)); rim(s, x)
            for i, (a, b, r) in enumerate(((14, 16, 9), (38, 14, 6), (54, 14, 5), (12, 44, 6), (28, 44, 6), (44, 44, 6))):
                ring(a, b, r + 1.5, (36, 38, 30)); ring(a, b, r, (168, 160, 126) if i == 0 or name == "dials" else (52, 54, 46), light=90 if i == 0 or name == "dials" else 0, height=3)
                s.line(x + a, b, x + a + r * 0.6, b - r * 0.5, 1.4, (30, 30, 26))
            put(8, 28, 48, 7, (190, 160, 84) if name == "radio" else (40, 42, 34), light=120 if name == "radio" else 0)
            for a in range(8, 56, 5):
                put(a, 55, 3, 5, (36, 38, 32), height=2)
        elif name == "shells":
            put(0, 0, 64, 64, (30, 28, 24))
            for j in range(4):
                for i in range(4):
                    a, b = 8 + i * 16, 8 + j * 16
                    ring(a, b, 7.6, (150, 120, 62), rough=90, metal=140, height=4); ring(a, b, 5.8, (120, 94, 48)); ring(a, b, 2.4, (190, 164, 104))
        elif name in ("stove", "firebox"):
            put(0, 0, 64, 64, (62, 64, 54)); rim(s, x); put(10, 14, 44, 34, (34, 34, 30), height=3)
            if name == "firebox":
                put(14, 18, 36, 26, (190, 84, 26), light=150); s.blots((60, 30, 16), 9)
                for a in range(14, 50, 6):
                    put(a, 18, 2, 26, (34, 34, 30), height=4)
            put(28, 50, 8, 4, (140, 140, 130), height=4)
        elif name == "louvres":
            put(0, 0, 64, 64, (84, 88, 58)); rim(s, x)
            for b in range(10, 54, 6):
                put(8, b, 48, 3, (30, 32, 24), height=-4); put(8, b + 3, 48, 1, (120, 124, 86), height=2)
        elif name in ("wheel", "tyre_side"):
            put(0, 0, 64, 64, (34, 33, 31), rough=200, metal=0); ring(32, 32, 31.5, (46, 45, 42), rough=200, metal=0, height=4)
            ring(32, 32, 28, (58, 56, 51), 0.93)
            if name == "wheel":
                ring(32, 32, 19, (84, 88, 58), height=0); ring(32, 32, 14, (56, 58, 40), height=-3); ring(32, 32, 6, (96, 100, 70), height=3)
                for i in range(6):
                    ring(32 + 10.5 * math.cos(i * math.pi / 3), 32 + 10.5 * math.sin(i * math.pi / 3), 1.8, (130, 130, 110), height=3)
            else:
                ring(32, 32, 16, (20, 20, 18), height=-6)
        elif name == "drum_lid":
            ring(32, 32, 32, (108, 112, 82), height=2); ring(32, 32, 28, (82, 88, 60), height=0); ring(16, 26, 4, (120, 122, 100), height=3); ring(46, 40, 2.5, (120, 122, 100), height=3)
        elif name == "basket":
            put(0, 0, 64, 64, (128, 104, 66), rough=210, metal=0)
            rows, cols = s.cut(x, 0, 64, 64)
            s.colour[rows, cols] *= np.where((np.arange(64)[None, :] // 4 + np.arange(64)[:, None] // 4) % 2, 0.66, 1.1)[..., None]
        elif name in ("stretcher", "blanket"):
            put(0, 0, 64, 64, (112, 106, 78) if name == "stretcher" else (104, 92, 76), rough=215, metal=0)
            if name == "stretcher":
                put(0, 0, 5, 64, (120, 94, 62), height=4); put(59, 0, 5, 64, (120, 94, 62), height=4); s.dim(x + 5, 0, 3, 64, 0.7); s.dim(x + 56, 0, 3, 64, 0.7)
            else:
                for b in (6, 54):
                    put(0, b, 64, 3, (142, 130, 104))
                for a in (13, 30, 47):
                    s.dim(x + a, 0, 5, 64, 0.82)
        elif name == "map":
            put(0, 0, 64, 64, (108, 88, 62)); put(3, 3, 58, 58, (178, 172, 142), rough=200)
            for _ in range(7):
                a, b = rng.uniform(6, 50, 2); s.line(x + a, b, x + rng.uniform(10, 56), rng.uniform(8, 56), 1.4, (112, 128, 92))
            s.line(x + 8, 20, x + 56, 40, 2, (96, 122, 138)); s.line(x + 10, 50, x + 54, 14, 1.6, (150, 74, 54))
        elif name == "books":
            put(0, 0, 64, 64, (60, 52, 40))
            for i in range(12):
                put(2 + i * 5.1, rng.integers(8, 20), 4, 56, np.array(((108, 96, 70), (84, 92, 80), (116, 78, 58))[i % 3]) * rng.uniform(0.8, 1.1), height=2)
        elif name == "cabinet":
            put(0, 0, 64, 64, (118, 116, 98)); rim(s, x)
            for b in (4, 24, 44):
                put(4, b, 56, 16, (136, 134, 116), height=2); s.dim(x + 4, b + 16, 56, 2, 0.6); put(26, b + 6, 12, 3, (62, 62, 54), height=4)
        elif name == "reel":
            ring(32, 32, 31, (84, 88, 60), height=2); ring(32, 32, 24, (44, 42, 38)); ring(32, 32, 9, (104, 106, 80), height=3)
            for r in (22, 18, 14):
                ring(32, 32, r, (70, 66, 58), 1 - 1.4 / r)
        elif name == "kit":  # medical chest without any emblem
            put(0, 0, 64, 64, (150, 146, 126)); rim(s, x); put(0, 20, 64, 2, (84, 80, 66), height=-2); put(14, 14, 8, 13, (96, 94, 84), height=4); put(42, 14, 8, 13, (96, 94, 84), height=4)
        elif name == "sheets":
            put(0, 0, 64, 64, (164, 160, 146), rough=215, metal=0); put(6, 3, 52, 14, (178, 174, 160), height=4); s.dim(x + 6, 17, 52, 2, 0.7)
            for b in (26, 38, 51):
                s.dim(x, b, 64, 2, 0.86)
        elif name == "box_open":
            put(0, 0, 64, 64, (90, 94, 60)); put(5, 5, 54, 54, (28, 26, 22), height=-4)
            for i in range(8):
                put(8 + i * 6.2, 9, 4, 46, (160, 128, 66), rough=90, metal=140, height=0); put(8 + i * 6.2, 9, 4, 12, (122, 78, 48))
    for s in strips:
        s.weather(0.05, 30, 20)
        s.blots(DUST, 1.5, 0.35, 24, 12)


class CutSheet(factories.Canvas):
    """Strips with holes: `mask` is 1 where there is something."""

    def __init__(self, size, seed):
        super().__init__(size, seed)
        self.mask = np.zeros((size, size))

    def lay(self, name, share, colour):
        top, high = self.strips[name]
        view = self.mask[top:top + high]
        s = factories.Brush(self, top, high)
        s.put(share, colour)
        np.maximum(view, np.clip(share, 0, 1), out=view)

    def save(self, folder, name):
        super().save(folder, name)
        dds.save(Path(folder) / (name + "_diffuse.dds"), np.dstack([self.colour, self.mask * 255]), "DXT5")


def paint_cuts():
    sheet = CutSheet(512, seed=77)
    rng = sheet.rng

    def stroke(s, x0, y0, x1, y1, wide):
        dx, dy = x1 - x0, y1 - y0
        px, py = s.away((x0 + x1) / 2, y0)
        px = px + dx / 2
        f = np.clip((px * dx + py * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)
        return np.clip(wide / 2 + 0.5 - np.hypot(px - f * dx, py - f * dy), 0, 1)

    s = sheet.strip("net", 256, (70, 74, 46), 225, 50)
    cord = np.minimum((s.across + s.down) % 16, (s.across - s.down) % 16)
    sheet.lay("net", (cord < 1.6).astype(float), (70, 66, 46))
    for colour, level in (((62, 72, 38), 0.05), ((104, 100, 60), 0.55), ((42, 48, 30), 0.75), ((106, 84, 54), 1.0)):
        blob = s.noise(20, 20) + 0.7 * s.noise(6, 6)
        sheet.lay("net", np.clip((blob - level) * 4, 0, 1), np.array(colour))
    s.colour *= np.clip(1 + 0.16 * s.noise(6, 6), 0.6, 1.5)[..., None]

    s = sheet.strip("wire", 80, (104, 92, 78), 130, 110, 90)
    for k in range(32):  # leaning rings, so that the coil reads as a spiral
        x, lean = k * 16 + rng.uniform(-2, 2), rng.uniform(-3, 9)
        dy = (s.down - 40) / 38
        dx = (s.across - x - lean * dy + 256) % 512 - 256
        d = np.hypot(dx / 17, dy)
        sheet.lay("wire", np.clip(1.5 - abs(d - 1) * 17, 0, 1) * (abs(dy) <= 1.02), np.array((118, 104, 88)) * rng.uniform(0.75, 1.1))
        for a in np.arange(0, 6.3, 0.7):
            x1, y1 = x + 17 * math.cos(a) + lean * math.sin(a), 40 + 37 * math.sin(a)
            sheet.lay("wire", stroke(s, x1 - 2.5, y1 - 2, x1 + 2.5, y1 + 2, 1.3), (140, 126, 108))
    s = sheet.strip("strands", 48, (104, 92, 78), 130, 110, 90)
    for i in range(4):
        y = 6 + i * 12 + 1.5 * np.sin(2 * np.pi * s.across / 128 + i)
        sheet.lay("strands", np.clip(1.5 - abs(s.down - y), 0, 1), (118, 104, 88))
        for x in range(4 + 5 * i, 512, 16):
            b = 6 + i * 12 + 1.5 * math.sin(2 * math.pi * x / 128 + i)
            sheet.lay("strands", np.maximum(stroke(s, x - 2, b - 3, x + 2, b + 3, 1.4), stroke(s, x + 2, b - 3, x - 2, b + 3, 1.4)), (142, 128, 110))
    for name, high, colour in (("grass", 48, (106, 108, 56)), ("brush", 80, (72, 82, 42))):
        s = sheet.strip(name, high, colour, 225, 50)
        for k in range(8):
            for _ in range(46 if name == "grass" else 20):
                x, lean = k * 64 + 32 + rng.normal(0, 9), rng.normal(0, 11)
                tip = high * rng.uniform(0.05, 0.6)
                tone = np.array(colour) * rng.uniform(0.6, 1.35)
                x1 = np.clip(x + lean, k * 64 + 3, k * 64 + 61)
                sheet.lay(name, stroke(s, x, high, x1, tip, 1.8), tone)
                if name == "brush":
                    for f in np.arange(0.2, 1.05, 0.13):
                        a, b = x + (x1 - x) * f + rng.normal(0, 3), high + (tip - high) * f
                        dx, dy = s.away(np.clip(a, k * 64 + 6, k * 64 + 58), b)
                        sheet.lay(name, np.clip((1 - np.hypot(dx / 5, dy / 3)) * 3, 0, 1), tone * rng.uniform(0.7, 1.4))
    return sheet.done()


# ---------------------------------------------------------------- pieces
class Part(factories.Part):
    """factories.Part that can be moved and turned, carries its cut-outs, and knows the pieces of the field."""

    def __init__(self, sheet, level, cut=True):
        super().__init__(sheet[0] if isinstance(sheet, tuple) else sheet, level)
        self.round = (10, 7, 5)[level]
        self.moves = [(0.0, 0.0, 0.0, 1.0, 0.0, 1.0)]
        self.rng = np.random.default_rng(7)
        self.cut = None
        if cut:
            self.cut = Part(sheet[1], level, cut=False)
            self.cut.moves = self.moves  # moves with its owner

    # -------- places
    @contextmanager
    def at(self, x, y, turn=0.0, z=0.0, scale=1.0):
        ox, oy, oz, c, s, k = self.moves[-1]
        a = math.radians(turn)
        cc, ss = math.cos(a), math.sin(a)
        self.moves.append((ox + k * (x * c - y * s), oy + k * (x * s + y * c), oz + k * z, c * cc - s * ss, s * cc + c * ss, k * scale))
        try:
            yield self
        finally:
            self.moves.pop()

    def face(self, points, uvs):
        ox, oy, oz, c, s, k = self.moves[-1]
        super().face([(ox + k * (x * c - y * s), oy + k * (x * s + y * c), oz + k * z) for x, y, z in points], uvs)

    def done(self):
        """(objects of the opaque sheet, objects of the cut-outs)"""
        return [self.close("part%d" % self.level)], [self.cut.close("cut%d" % self.level)] if self.cut.faces else []

    def close(self, name):
        """Part.finish without the lift and the cuts for city ground: vanilla's camps lie straight on the terrain."""
        keep, kit.split_ground = kit.split_ground, lambda mesh: None
        try:
            return self.finish(name, sharp=50)
        finally:
            kit.split_ground = keep

    # -------- faces
    def pic(self, points, name):
        """One of CELLS on a quad, anticlockwise from bottom left."""
        k = CELLS.index(name)
        e = 0.012 / 16
        self.quad(points, "cells%d" % (k // 16), 1 / 16 - 2 * e, k % 16 / 16 + e)

    def sheet2(self, points, strip, repeat=1.0, offset=0.0, rows=(0.0, 1.0), back=None):
        """A quad with both sides, the back a hair behind."""
        self.quad(points, strip, repeat, offset, rows)
        a, b, c = (np.array(points[i], float) for i in (0, 1, 3))
        n = np.cross(b - a, c - a)
        n *= -0.002 / max(np.linalg.norm(n), 1e-9)
        self.quad([tuple(np.array(points[i], float) + n) for i in (1, 0, 3, 2)], back or strip, -repeat, offset + repeat, rows)

    def fit(self, strip, length, height):
        if strip == "bags":
            return length / 3.2
        return super().fit(strip, length, height)

    def cube(self, x0, y0, x1, y1, z0, z1, sides, top=None, ends=None, below=False):
        """Box of CELLS pictures (or strips): sides on front and back, ends left and right, top."""
        ends, top = ends or sides, top or sides
        put = lambda pts, name, wide, high: self.pic(pts, name) if name in CELLS else self.quad(pts, name, self.fit(name, wide, high))
        w, d, h = x1 - x0, y1 - y0, z1 - z0
        put([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], sides, w, h)
        put([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], sides, w, h)
        put([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], ends, d, h)
        put([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], ends, d, h)
        put([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top, w, d)
        if below:
            put([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], "dark", w, d)

    def curve(self, points, step=0.4):
        """Points of a smooth line through the given ones, about step apart (wider at levels 1 and 2)."""
        step *= (1, 1.7, 3)[self.level]
        p = [np.array(q, float) for q in points]
        p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
        out = []
        for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
            n = max(1, round(np.linalg.norm(c - b) / step))
            for i in range(n):
                t = i / n
                out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
        return out + [tuple(p[-2])]

    def sweep(self, path, profile, strips, closed=False, caps=None, wobble=0.0):
        """Draw a profile along a path. profile: [(offset, z)], offset > 0 is towards the enemy, from his foot over the top
        to ours; strips: one (name, top row, bottom row) for each piece of it. Returns the points by path and profile."""
        path = [np.array(q[:2], float) for q in path]
        n, rows, run = len(path), [], [0.0]
        for i in range(n):
            a, b = path[(i - 1) % n] if closed or i else path[0], path[(i + 1) % n] if closed or i < n - 1 else path[-1]
            d = (b - a) / max(np.linalg.norm(b - a), 1e-9)
            side = np.array((d[1], -d[0]))
            near = path[(i + 1) % n] - path[i] if closed or i < n - 1 else path[i] - path[i - 1]
            near = near / max(np.linalg.norm(near), 1e-9)
            wide = 1 / max(0.6, abs(d @ near))  # the wall keeps its thickness round corners
            w = 1 + (self.rng.uniform(-wobble, wobble) if wobble else 0)
            rows.append([(*(path[i] + side * o * wide), z * w if z > 0 else z) for o, z in profile])
            if i:
                run.append(run[-1] + np.linalg.norm(path[i] - path[i - 1]))
        if closed:
            rows.append(rows[0])
            run.append(run[-1] + np.linalg.norm(path[0] - path[-1]))
        total = {}
        for j, (strip, t0, t1) in enumerate(strips):
            high = max(math.dist(profile[j], profile[j + 1]), 0.02) / max(abs(t1 - t0), 0.05)
            total[j] = self.fit(strip, 1.0, high)
            if closed:
                total[j] = max(round(total[j] * run[-1]), 1) / run[-1]
        uv = self.sheet.uv
        for i in range(len(rows) - 1):
            for j, (strip, t0, t1) in enumerate(strips):
                a, b = run[i] * total[j], run[i + 1] * total[j]
                self.face([rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]], [uv(strip, a, t1), uv(strip, b, t1), uv(strip, b, t0), uv(strip, a, t0)])
        if caps and not closed:
            high = max(z for _, z in profile)
            for row, turn in ((rows[0], 1), (rows[-1], -1)):
                spots = [uv(caps, 0.1 * o / 0.32 * turn, min(max(1 - z / max(high, 0.4), 0), 1)) for o, z in profile]
                self.face(row[::turn], spots[::turn])
        return rows

    # -------- earth and sandbags
    def bag(self, x, y, z=0.0, turn=0.0, long=0.32, wide=0.17, high=0.10, k=None):
        """One bag, its long side along x before the turn."""
        k = int(self.rng.integers(10)) if k is None else k
        a, b, uv = long / 2, wide / 2, self.sheet.uv
        c = lambda s, t: uv("bagtop", (k + s) / 10, t)
        with self.at(x, y, turn, z):
            if self.level == 2:
                self.face([(-a, -b, 0), (a, -b, 0), (a * 0.9, 0, high), (-a * 0.9, 0, high)], [c(0, 1), c(1, 1), c(1, 0.3), c(0, 0.3)])
                self.face([(a, b, 0), (-a, b, 0), (-a * 0.9, 0, high), (a * 0.9, 0, high)], [c(1, 1), c(0, 1), c(0, 0.3), c(1, 0.3)])
                self.face([(a, -b, 0), (a, b, 0), (a * 0.9, 0, high)], [c(0.9, 1), c(1, 1), c(0.95, 0.3)])
                self.face([(-a, b, 0), (-a, -b, 0), (-a * 0.9, 0, high)], [c(0, 1), c(0.1, 1), c(0.05, 0.3)])
                return
            low, mid, top = [(-a * .9, -b * .85, 0), (a * .9, -b * .85, 0), (a * .9, b * .85, 0), (-a * .9, b * .85, 0)], [(-a, -b, high * .45), (a, -b, high * .45), (a, b, high * .45), (-a, b, high * .45)], \
                [(-a * .8, -b * .55, high), (a * .8, -b * .55, high), (a * .8, b * .55, high), (-a * .8, b * .55, high)]
            for i in range(4):
                j, (s0, s1) = (i + 1) % 4, ((0, 1), (0.9, 1), (1, 0), (0, 0.1))[i]
                if self.level == 0:
                    self.face([low[i], low[j], mid[j], mid[i]], [c(s0, 1), c(s1, 1), c(s1, 0.7), c(s0, 0.7)])
                    self.face([mid[i], mid[j], top[j], top[i]], [c(s0, 0.7), c(s1, 0.7), c(s1 * .8 + .1, 0.3), c(s0 * .8 + .1, 0.3)])
                else:
                    self.face([low[i], low[j], top[j], top[i]], [c(s0, 1), c(s1, 1), c(s1, 0.3), c(s0, 0.3)])
            self.face(top, [c(0.1, 0.75), c(0.9, 0.75), c(0.9, 0.2), c(0.1, 0.2)])

    def bagpile(self, x, y, count=6, turn=0.0):
        """Loose heap, two or three courses."""
        with self.at(x, y, turn):
            left, z = count, 0.0
            while left > 0:
                n = max(1, min(left, max(1, round(left * 0.6))))
                for i in range(n):
                    self.bag((i // 2 - (n - 1) / 4) * 0.33, (i % 2 - 0.5) * 0.19 if n > 1 else 0, z, self.rng.uniform(-14, 14))
                left, z = left - n, z + 0.09

    def sandbags(self, path, high=0.6, deep=0.30, top=True, closed=False, slope=0.06, low=0.0):
        """Wall of sandbags along a path; top lays single bags on it, but not at level 2. low lifts its foot, for a wall on something."""
        courses = max(2, round(high / 0.10))
        steps = {0: courses // 2 + 1, 1: 2, 2: 1}[self.level]
        half, front, tile = deep / 2, [], []
        foot = low + (LOW if low == 0 else 0)
        for i in range(steps):  # up the front: each pair of courses bulges
            z0, z1 = low + high * i / steps, low + high * (i + 1) / steps
            o = half + slope * (1 - i / steps)
            row = high / steps / 0.40
            front.append((o, foot if i == 0 else z0))
            if self.level == 0:
                front.append((o + 0.022, (z0 + z1) / 2))
                tile += [(0.5 * row, row), (0, 0.5 * row)]
            else:
                tile += [(0, min(row, 1))]
        front.append((half * 0.86, low + high))
        tile = [(t0 % 1.0, t0 % 1.0 + (t1 - t0)) for t0, t1 in tile]
        tile = [(t0 - max(0, t1 - 1), min(t1, 1)) for t0, t1 in tile]
        profile = front + [(-o, z) for o, z in reversed(front)]
        strips = [("bags", *t) for t in tile] + [("bagtop", 0.1, 0.9)] + [("bags", t[1], t[0]) for t in reversed(tile)]
        if self.level == 2:  # one slope on each side, the deepest part of the strip
            strips = [("bags", 0, min(high / 0.40, 1)), ("bagtop", 0.1, 0.9), ("bags", min(high / 0.40, 1), 0)]
        self.sweep(path, profile, strips, closed, caps="bags")
        if not top or self.level == 2:
            return
        line = [np.array(q[:2], float) for q in path] + ([np.array(path[0][:2], float)] if closed else [])
        run = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(line, line[1:])])])
        n = max(int(run[-1] / 0.36), 1)
        for i in range(n):
            if self.rng.random() < 0.12:
                continue  # a gap to shoot through
            s = (i + 0.5) * run[-1] / n
            j = min(np.searchsorted(run, s) - 1, len(line) - 2)
            a, b = line[j], line[j + 1]
            q, d = a + (b - a) * (s - run[j]) / max(run[j + 1] - run[j], 1e-9), b - a
            self.bag(*q, low + high - 0.012, math.degrees(math.atan2(d[1], d[0])) + self.rng.uniform(-9, 9), 0.34, deep * 0.72, 0.09)

    def parapet(self, path, high=0.35, wide=0.7, closed=False, strip="earth", steep=0.12):
        """Bank of thrown-up earth, gentle towards the enemy, steep towards us."""
        f, r = wide * 0.62, wide * 0.38
        if self.level == 2:
            profile, strips = [(f, LOW), (0, high), (-r, LOW)], [(strip, 0, 1), (strip, 1, 0)]
        elif self.level == 1:
            profile, strips = [(f, LOW), (f * 0.3, high * 0.92), (-r + steep, high * 0.86), (-r, LOW)], [(strip, 0.3, 1), (strip, 0, 0.3), (strip, 1, 0)]
        else:
            profile = [(f, LOW), (f * 0.62, high * 0.55), (f * 0.15, high), (-r + steep, high * 0.88), (-r, LOW)]
            strips = [(strip, 0.5, 1), (strip, 0, 0.5), (strip, 0, 0.35), (strip, 1, 0)]
        self.sweep(path, profile, strips, closed, caps=strip, wobble=0.12)

    def floor(self, points, strip="mud", z=0.012, repeat=1.0):
        """Flat convex patch of ground, given anticlockwise."""
        mid = np.mean([q[:2] for q in points], 0)
        size = max(math.dist(q[:2], mid) for q in points)
        self.face([(q[0], q[1], z) for q in points], [self.sheet.uv(strip, repeat * (0.5 + (q[0] - mid[0]) / size * 0.028), 0.5 + 0.45 * (q[1] - mid[1]) / size) for q in points])

    def foxhole(self, x, y, r=0.42, turn=0.0, high=0.30, kind="bags"):
        """Ring round a dark floor, open to the rear for the man to get in; kind bags or earth."""
        n = (9, 6, 4)[self.level]
        with self.at(x, y, turn):
            line = [(r * math.cos(a), r * math.sin(a)) for a in (math.radians(148 + 244 * i / n) for i in range(n + 1))]
            self.floor([(r * 1.02 * math.cos(2 * math.pi * i / n), r * 1.02 * math.sin(2 * math.pi * i / n)) for i in range(n)])
            if kind == "bags":
                self.sandbags(line, high, 0.22)
            if kind == "earth" or self.level < 2:
                out = [(1.42 * a, 1.42 * b) for a, b in line] if kind == "bags" else line
                self.parapet(out, high * (0.62 if kind == "bags" else 1), 0.5)

    def trench(self, path, wide=0.7, high=0.5, revet="planks", floor="duck", front=0.7, rear=0.55):
        """Two banks with an upright revetment (planks, logs, iron, bags) and a floor between them. The path is its middle."""
        half = wide / 2
        fine = self.level < 2
        self.sweep(path, [(half, 0.012), (-half, 0.012)], [("mud" if self.level == 2 else floor, 0, 1)])
        bank = [(half + front, LOW), (half + front * 0.45, high), (half, high * 0.94), (half, 0)]
        self.sweep(path, bank, [("earth", 0, 1), ("earth", 0, 0.5), (revet, 1, 0)], caps="earth", wobble=0.07 if fine else 0)
        bank = [(-half, 0), (-half, high * 0.80), (-half - rear * 0.5, high * 0.84), (-half - rear, LOW)]
        self.sweep(path, bank, [(revet, 0, 1), ("earth", 0, 0.5), ("earth", 1, 0)], caps="earth", wobble=0.07 if fine else 0)

    def bunker(self, x0, y0, x1, y1, high=0.75):
        """Log bunker, its slit to the front, earth and turf on the roof, entrance at the rear right."""
        slit, t = high * 0.66, 0.10
        self.box(x0, y0, x1, y1, LOW, slit - 0.10, "logs", top="mud")
        self.box(x0, y0 + 0.12, x1, y1, slit - 0.10, slit + 0.02, "dark")
        for x in (x0 + 0.05, (x0 + x1) / 2, x1 - 0.05):
            self.box(x - 0.045, y0, x + 0.045, y0 + 0.13, slit - 0.10, slit + 0.02, "pole")
        lip = 0.16
        self.box(x0 - lip, y0 - lip, x1 + lip, y1 + lip, slit + 0.02, high, "logs", below=self.level == 0)
        if self.level == 0:
            n = max(int((x1 - x0) / 0.14), 3)
            for i in range(n):  # round ends of the roof logs
                x = x0 - 0.06 + (x1 - x0 + 0.12) * (i + 0.5) / n
                self.quad([(x - 0.06, y0 - lip - 0.006, slit + 0.02), (x + 0.06, y0 - lip - 0.006, slit + 0.02), (x + 0.06, y0 - lip - 0.006, high), (x - 0.06, y0 - lip - 0.006, high)], "logend", 1 / 32, (i * 5 % 32) / 32)
        rise, a, b, c, d = high + 0.20, x0 - lip, x1 + lip, y0 - lip, y1 + lip
        e = 0.32
        top = [(a + e, c + e, rise), (b - e, c + e, rise), (b - e, d - e, rise), (a + e, d - e, rise)]
        low = [(a, c, high), (b, c, high), (b, d, high), (a, d, high)]
        for i in range(4):
            j = (i + 1) % 4
            self.quad([low[i], low[j], top[j], top[i]], "earth", self.fit("earth", math.dist(low[i], low[j]), 0.38), 0.3 * i)
        self.quad(top, "earth", self.fit("earth", x1 - x0, y1 - y0))
        if self.level < 2:
            self.quad([(x1 - 0.12, y1 + 0.004, 0), (x1 - 0.50, y1 + 0.004, 0), (x1 - 0.50, y1 + 0.004, slit), (x1 - 0.12, y1 + 0.004, slit)], "dark", 0.3)

    # -------- wire and obstacles
    def card(self, points, strip, repeat=1.0, offset=0.0, rows=(0.0, 1.0)):
        """Cut-out quad with both sides."""
        self.cut.sheet2(points, strip, repeat, offset, rows)

    def coil(self, a, b, r=0.22, z=0.0):
        """Concertina wire from a to b: crossed cards."""
        a, b = np.array(a, float), np.array(b, float)
        long = np.linalg.norm(b - a)
        side = np.array((b[1] - a[1], a[0] - b[0])) / long * r
        n, rep = max(1, round(long / (0.8 if self.level == 0 else 2))), long / (r * 2) * 80 / 512
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            self.card([(*p, z), (*q, z), (*q, z + 2 * r), (*p, z + 2 * r)], "wire", rep / n, i * rep / n)
            if self.level < 2:
                for s in (-0.8, 0.8):
                    self.card([(*(p + s * side), z), (*(q + s * side), z), (*(q - s * side), z + 1.8 * r), (*(p - s * side), z + 1.8 * r)], "wire", rep / n, i * rep / n + 0.3)

    def fence(self, points, high=0.6, picket="steel"):
        """Barbed wire on pickets, with a slanting strand to the front and rear at level 0."""
        for x, y in points:
            self.tube((x, y, LOW), (x, y, high + 0.05), 0.014, picket, 3 if self.level else 4)
        for a, b in zip(points, points[1:]):
            rep = math.dist(a, b) / high * 48 / 512
            self.card([(*a, 0.05), (*b, 0.05), (*b, high), (*a, high)], "strands", rep)
            if self.level == 0:
                d = np.array((b[1] - a[1], a[0] - b[0])) / math.dist(a, b) * 0.35
                self.card([(a[0] + d[0], a[1] + d[1], 0.0), (b[0] + d[0], b[1] + d[1], 0.0), (*b, high), (*a, high)], "strands", rep, 0.2)

    def hedgehog(self, x, y, size=0.75, turn=0.0, strip="steel"):
        """Three crossed girders."""
        h = size / 2 * 0.62
        with self.at(x, y, turn):
            for k in range(3):
                a = 2 * math.pi * k / 3
                d = np.array((math.cos(a) * h, math.sin(a) * h, h))
                self.tube(np.array((0, 0, h - 0.02)) - d, np.array((0, 0, h - 0.02)) + d, size * 0.055, strip, 4 if self.level < 2 else 3, strip)

    def tooth(self, x, y, high=0.55, wide=0.46, turn=0.0):
        with self.at(x, y, turn):
            a, b = wide / 2, wide * 0.18
            low, top = [(-a, -a, LOW), (a, -a, LOW), (a, a, LOW), (-a, a, LOW)], [(-b, -b, high), (b, -b, high), (b, b, high), (-b, b, high)]
            for i in range(4):
                self.quad([low[i], low[(i + 1) % 4], top[(i + 1) % 4], top[i]], "concrete", 0.12, 0.23 * i)
            self.quad(top, "concrete", 0.05)

    def tuft(self, x, y, size=0.22, strip="grass", k=None):
        if self.level == 2:
            return
        k = int(self.rng.integers(8)) if k is None else k
        a = self.rng.uniform(0, math.pi)
        c, s = size / 2 * math.cos(a), size / 2 * math.sin(a)
        self.card([(x - c, y - s, -0.01), (x + c, y + s, -0.01), (x + c, y + s, size * 0.8), (x - c, y - s, size * 0.8)], strip, 1 / 8, k / 8)

    # -------- stores
    def crate(self, x, y, long=0.5, wide=0.3, high=0.25, z=0.0, turn=0.0, kind="crate", top=None):
        """Any box of pictures: kind crate, ammo, case, kit, cabinet ..."""
        with self.at(x, y, turn, z):
            self.cube(-long / 2, -wide / 2, long / 2, wide / 2, 0, high, kind, top or {"crate": "crate_top", "ammo": "ammo_lid"}.get(kind, kind))

    def ammo(self, x, y, turn=0.0, z=0.0, open=False, size=1.0):
        """Steel ammunition box 0.28 x 0.13 x 0.17; open shows the rounds and the lid leaning back."""
        with self.at(x, y, turn, z, size):
            self.cube(-0.14, -0.065, 0.14, 0.065, 0, 0.17, "ammo", "box_open" if open else "ammo_lid")
            if open and self.level < 2:
                self.cube(-0.14, 0.068, 0.14, 0.09, 0.12, 0.26, "ammo_lid")

    def drum_can(self, x, y, z=0.0, r=0.17, high=0.52, turn=0.0):
        with self.at(x, y, turn, z):
            n = self.round
            self.drum(0, 0, 0, high, r, "drum", sides=n)
            k = CELLS.index("drum_lid") % 16
            self.face([(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), high) for i in range(n)],
                      [self.sheet.uv("cells1", (k + 0.5 + 0.48 * math.cos(2 * math.pi * i / n)) / 16, 0.5 + 0.48 * math.sin(2 * math.pi * i / n)) for i in range(n)])

    def jerry(self, x, y, turn=0.0, z=0.0):
        """Petrol can 0.20 wide, 0.10 deep, 0.28 high."""
        with self.at(x, y, turn, z):
            self.cube(-0.10, -0.05, 0.10, 0.05, 0, 0.25, "jerry", "jerry_side", "jerry_side")
            if self.level == 0:
                self.tube((-0.05, 0, 0.27), (0.06, 0, 0.27), 0.012, "olive", 3)

    def shell_pile(self, n=6, long=0.42, r=0.045, strip="brass", tip="olive"):
        """Shells lying side by side along y, in a stack that narrows by one."""
        if self.level == 2:
            w = n * r
            self.cube(-w / 2 - r, -long / 2, w / 2 + r, long / 2, 0, 3 * r, strip, strip, strip)
            return
        left, row, z = n, max(1, int((math.sqrt(8 * n + 1) - 1) / 2 + 0.999)), r
        while left > 0 and row > 0:
            for i in range(min(row, left)):
                x = (i - (row - 1) / 2) * 2.05 * r
                sides = 6 if self.level == 0 else 4
                self.tube((x, long * 0.5, z), (x, -long * 0.12, z), r, strip, sides, None)
                for k in range(sides):  # the pointed end
                    a, b = (math.pi / sides + 2 * math.pi * q / sides for q in (k, k + 1))
                    self.face([(x + r * math.cos(b), -long * 0.12, z + r * math.sin(b)), (x + r * math.cos(a), -long * 0.12, z + r * math.sin(a)), (x, -long * 0.5, z)][::-1], [self.sheet.uv(tip, s, t) for s, t in ((0.02, 0.5), (0, 1), (0.02, 1))])
                self.face([(x + r * math.cos(math.pi / sides + 2 * math.pi * k / sides), long * 0.5, z + r * math.sin(math.pi / sides + 2 * math.pi * k / sides)) for k in range(sides)][::-1], [self.sheet.uv(strip, 0.01 * k, 0.5) for k in range(sides)])
            left, row, z = left - row, row - 1, z + 1.76 * r

    # -------- canvas
    def guy(self, a, b):
        """Guy rope with its peg."""
        if self.level < 2:
            self.tube(a, b, 0.006, "rope", 3)

    def ridge_tent(self, long=1.9, wide=1.5, high=1.15, open=True, strip="roof", wall="canvas"):
        """Two-slope tent, ridge along y, entrance at -y. Centre at the origin."""
        w, l, n = wide / 2, long / 2, (5, 3, 1)[self.level]
        eave, rep = 0.10, self.fit(strip, long, math.hypot(w, high))
        for i in range(n):  # the ridge sags between the poles
            y0, y1 = -l + long * i / n, -l + long * (i + 1) / n
            z = [high - 0.05 * math.sin(math.pi * q / n) if n > 1 else high for q in (i, i + 1)]
            m = [0.62 * w - (0.03 if self.level == 0 else 0) * math.sin(math.pi * q / n) for q in (i, i + 1)]
            o, r = rep * i / n, rep / n
            if self.level == 0:
                g = high * 0.40
                self.quad([(w, y0, eave), (w, y1, eave), (m[1], y1, g), (m[0], y0, g)], strip, r, o, (0.62, 1))
                self.quad([(m[0], y0, g), (m[1], y1, g), (0, y1, z[1]), (0, y0, z[0])], strip, r, o, (0, 0.62))
                self.quad([(-w, y1, eave), (-w, y0, eave), (-m[0], y0, g), (-m[1], y1, g)], strip, r, o, (0.62, 1))
                self.quad([(-m[1], y1, g), (-m[0], y0, g), (0, y0, z[0]), (0, y1, z[1])], strip, r, o, (0, 0.62))
            else:
                self.quad([(w, y0, eave), (w, y1, eave), (0, y1, z[1]), (0, y0, z[0])], strip, r, o)
                self.quad([(-w, y1, eave), (-w, y0, eave), (0, y0, z[0]), (0, y1, z[1])], strip, r, o)
        for s in (-1, 1):
            y = (-l, l)[::s]
            self.quad([(s * (w + 0.01), y[0], LOW), (s * (w + 0.01), y[1], LOW), (s * w, y[1], eave), (s * w, y[0], eave)], wall, rep, 0, (0.6, 1))
        self.poly([(w, l, LOW), (-w, l, LOW), (-w, l, eave), (0, l, high), (w, l, eave)], wall, 0, (-w, w), LOW, high, 0.25)
        if open and self.level < 2:
            self.poly([(-w * 0.8, -l + 0.30, LOW), (w * 0.8, -l + 0.30, LOW), (0, -l + 0.30, high * 0.88)], "dark", 0, (-w, w), 0, high, 0.1)
            for s in (-1, 1):  # flaps laid back
                foot, edge, tip, hem = (s * w, -l, LOW), (s * w, -l, eave), (0, -l, high), (s * w * 0.34, -l - 0.12, LOW)
                self.sheet2([hem, foot, edge, tip] if s > 0 else [foot, hem, tip, edge], wall, 0.12)
        else:
            self.poly([(-w, -l, LOW), (w, -l, LOW), (w, -l, eave), (0, -l, high), (-w, -l, eave)], wall, 0, (-w, w), LOW, high, 0.25)
            if self.level < 2:
                self.quad([(-w * 0.3, -l - 0.004, 0), (w * 0.3, -l - 0.004, 0), (w * 0.05, -l - 0.004, high * 0.78), (-w * 0.05, -l - 0.004, high * 0.78)], "dark", 0.2)
        if self.level < 2:
            for y in (-l, l):
                self.tube((0, y, high - 0.04), (0, y, high + 0.07), 0.018, "pole", 4, "pole")
                self.guy((0, y, high), (0, y * 1.0 + math.copysign(0.42, y), 0))
                for s in (-1, 1):
                    self.guy((s * w, y * 0.96, eave), (s * (w + 0.25), y, 0))

    def frame_tent(self, long=3.0, wide=2.0, wall=0.95, high=1.5, strip="canvas", cover="roof", open=True, windows=True):
        """Big tent with upright walls, ridge along y, entrance at -y. Centre at the origin."""
        w, l, n, lip = wide / 2, long / 2, (6, 3, 1)[self.level], 0.05
        rep = self.fit(cover, long, math.hypot(w, high - wall))
        dark = 0.72
        self.side((w, -l), (w, l), LOW, wall, strip)
        self.side((-w, l), (-w, -l), LOW, wall, strip)
        for y, s in ((-l, 1), (l, -1)):
            self.side((-s * w, y), (s * w, y), LOW, wall, strip)
            self.poly([(-s * w, y, wall), (s * w, y, wall), (0, y, high)], strip, 0, (-w, w), LOW, high, 0.3)
        for i in range(n):
            y0, y1 = -l - lip + (long + 2 * lip) * i / n, -l - lip + (long + 2 * lip) * (i + 1) / n
            z = [high + 0.02 - 0.05 * math.sin(2 * math.pi * q / n) ** 2 for q in (i, i + 1)] if n > 1 else [high + 0.02] * 2
            o, r, e = rep * i / n, rep / n, wall - 0.03
            self.quad([(w + lip, y0, e), (w + lip, y1, e), (0, y1, z[1]), (0, y0, z[0])], cover, r, o)
            self.quad([(-w - lip, y1, e), (-w - lip, y0, e), (0, y0, z[0]), (0, y1, z[1])], cover, r, o)
            if self.level == 0:  # hanging edge
                for s in (-1, 1):
                    a, b = ((y0, y1), (y1, y0))[s < 0]
                    self.quad([(s * (w + lip), a, e - 0.07), (s * (w + lip), b, e - 0.07), (s * (w + lip), b, e), (s * (w + lip), a, e)], cover, r, o, (0.8, 1))
                    self.quad([(s * (w + lip - 0.002), b, e - 0.07), (s * (w + lip - 0.002), a, e - 0.07), (s * (w + lip - 0.002), a, e), (s * (w + lip - 0.002), b, e)], cover, r, o, (0.8, 1))
        if self.level == 2:
            return
        if open:
            d, h = min(0.34, w * 0.4), wall * 0.96
            self.quad([(-d, -l - 0.004, 0), (d, -l - 0.004, 0), (d, -l - 0.004, h), (-d, -l - 0.004, h)], "dark", 0.2)
            if self.level == 0:
                for s in (-1, 1):  # curtains tied back
                    self.tube((s * (d + 0.02), -l - 0.03, 0), (s * (d + 0.02), -l - 0.03, h), 0.035, strip, 5)
                self.tube((-d - 0.05, -l - 0.04, h), (d + 0.05, -l - 0.04, h), 0.028, strip, 5)
        if windows:
            m = max(int(long / 0.9), 1)
            for i in range(m):
                y = -l + long * (i + 0.5) / m
                for s in (-1, 1):
                    a, b = ((y - 0.13, y + 0.13), (y + 0.13, y - 0.13))[s < 0]
                    self.quad([(s * (w + 0.004), a, wall * 0.48), (s * (w + 0.004), b, wall * 0.48), (s * (w + 0.004), b, wall * 0.74), (s * (w + 0.004), a, wall * 0.74)], "dark", 0.1)
        for i in range((4, 3)[self.level]):
            y = -l + long * i / (3, 2)[self.level]
            for s in (-1, 1):
                self.guy((s * (w + lip), y, wall - 0.03), (s * (w + 0.42), y, 0))
        if self.level == 0:
            for y in (-l, l):
                self.tube((0, y, high), (0, y, high + 0.10), 0.018, "pole", 4, "pole")

    def net(self, corners, high=1.15, sag=0.16, poles=True, drop=0.35):
        """Camouflage net over four (x, y) corners, given anticlockwise from the front left; its edge hangs by drop."""
        n = (6, 3, 2)[self.level]
        q = [np.array(c, float) for c in corners]
        at = lambda u, v: (q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[3] * (1 - u) + q[2] * u) * v
        z = lambda u, v: high - sag * (abs(math.sin(2 * math.pi * u)) + abs(math.sin(2 * math.pi * v))) / 2 - drop * max(0, abs(2 * u - 1) - 0.67, abs(2 * v - 1) - 0.67) * 3
        size = max(math.dist(q[0], q[1]), math.dist(q[1], q[2])) / 1.8
        grid = [[(*at(i / n, j / n), z(i / n, j / n)) for i in range(n + 1)] for j in range(n + 1)]
        for shift, turn in ((0, False), (-0.004, True)):
            for j in range(n):
                for i in range(n):
                    for a in ([(i, j), (i + 1, j), (i + 1, j + 1)], [(i, j), (i + 1, j + 1), (i, j + 1)]):  # both sides fold alike
                        a = a[::-1] if turn else a
                        self.cut.face([(*grid[r][c][:2], grid[r][c][2] + shift) for c, r in a], [self.sheet_cut(c / n * size, r / n) for c, r in a])
        if poles:
            for u, v in ((0.25, 0.25), (0.75, 0.25), (0.75, 0.75), (0.25, 0.75), (0.5, 0.5)):
                x, y = at(u, v)
                if (u, v) == (0.5, 0.5) or self.level == 2:
                    continue
                self.tube((x, y, LOW), (x, y, z(u, v) + 0.03), 0.018, "pole", 4, "pole")

    def sheet_cut(self, s, t):
        return self.cut.sheet.uv("net", s, t)

    # -------- machines
    def mast(self, x, y, high=3.0, strip="steel"):
        """Aerial on guys."""
        self.tube((x, y, LOW), (x, y, high * 0.55), 0.022, strip, 4)
        self.tube((x, y, high * 0.55), (x, y, high), 0.012, strip, 3)
        if self.level == 2:
            return
        for k in range(3):
            a = math.pi / 2 + 2 * math.pi * k / 3
            self.guy((x, y, high * 0.6), (x + high * 0.24 * math.cos(a), y + high * 0.24 * math.sin(a), 0))
            if self.level == 0:
                self.tube((x, y, high * 0.96), (x + 0.30 * math.cos(a), y + 0.30 * math.sin(a), high * 0.80), 0.007, strip, 3)

    def lamp(self, x, y, high=1.3, turn=0.0):
        """Lamp on a pole, lit at night."""
        if self.level == 2:
            return
        with self.at(x, y, turn):
            self.tube((0, 0, LOW), (0, 0, high), 0.018, "pole", 4, "pole")
            self.tube((0, 0, high - 0.04), (0, -0.16, high), 0.010, "steel", 3)
            self.cone(0, -0.16, high - 0.05, high + 0.02, 0.07, "olive", 6 if self.level == 0 else 4)
            self.ball_lamp(0, -0.16, high - 0.07)

    def ball_lamp(self, x, y, z, r=0.035):
        for s in (1, -1):
            for k in range(4):
                a, b = math.pi / 2 * k, math.pi / 2 * (k + 1)
                tri = [(x + r * math.cos(a), y + r * math.sin(a), z), (x + r * math.cos(b), y + r * math.sin(b), z), (x, y, z + s * r)]
                self.face(tri[::s], [self.sheet.uv("lamp", 0.1, 0.5)] * 3)

    def wheel(self, x, y, z, r, wide):
        """Wheel across x."""
        n = (12, 8, 6)[self.level]
        ring = [(y + r * math.cos(2 * math.pi * (k + 0.5) / n), z + r * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
        a, b = x - wide / 2, x + wide / 2
        for k in range(n):
            (y0, z0), (y1, z1) = ring[k], ring[(k + 1) % n]
            self.quad([(a, y0, z0), (a, y1, z1), (b, y1, z1), (b, y0, z0)], "rubber", 0.1)
        c = CELLS.index("wheel") % 16
        spot = [self.sheet.uv("cells1", (c + 0.5 + 0.485 * math.cos(2 * math.pi * (k + 0.5) / n)) / 16, 0.5 - 0.485 * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
        self.face([(b, *q) for q in ring], spot)
        self.face([(a, *q) for q in ring[::-1]], spot[::-1])

    def generator(self):
        """Two-wheeled generator trailer, 1.1 x 0.75; drawbar to -y."""
        self.cube(-0.30, -0.50, 0.30, 0.50, 0.22, 0.74, "louvres", "olive", "louvres", below=self.level == 0)
        if self.level == 2:
            return
        for x in (-0.36, 0.36):
            self.wheel(x, 0.02, 0.18, 0.18, 0.10)
        self.tube((0, -0.5, 0.26), (0, -1.0, 0.20), 0.025, "steel", 4, "steel")
        if self.level == 0:
            self.tube((0, -0.95, LOW), (0, -0.95, 0.24), 0.018, "steel", 4)
            self.tube((0.16, 0.30, 0.74), (0.16, 0.30, 0.95), 0.028, "steel", 6, "dark")
            self.pic([(-0.18, -0.505, 0.36), (0.18, -0.505, 0.36), (0.18, -0.505, 0.64), (-0.18, -0.505, 0.64)], "dials")

    def kitchen(self):
        """Field kitchen on two wheels, 1.5 x 0.8, three boilers and a stove pipe."""
        self.cube(-0.33, -0.55, 0.33, 0.55, 0.24, 0.62, "stove", "steel", "stove", below=self.level == 0)
        if self.level == 2:
            return
        for x in (-0.40, 0.40):
            self.wheel(x, 0.0, 0.22, 0.22, 0.09)
        for y in (-0.34, 0.0, 0.34):
            self.drum(0, y, 0.62, 0.70, 0.15, "olive", cap="steel", repeat=0.4)
        self.tube((0.24, 0.48, 0.60), (0.24, 0.48, 1.35), 0.040, "steel", 6 if self.level == 0 else 4, "dark")
        self.tube((0, -0.55, 0.30), (0, -1.0, 0.22), 0.025, "steel", 4, "steel")
        if self.level == 0:
            self.pic([(0.335, -0.10, 0.28), (0.335, 0.10, 0.28), (0.335, 0.10, 0.46), (0.335, -0.10, 0.46)], "firebox")

    def jeep(self, hood=False):
        """Light car of 1945 to 1975, 2.0 x 0.95, nose to -y, centre at the origin."""
        w, fine = 0.40, self.level == 0
        z0, z1 = 0.24, 0.58
        self.cube(-w, -0.30, w, 0.96, z0, z1, "olive", "dark", "olive", below=fine)  # tub
        self.box(-0.32, -0.96, 0.32, -0.30, z0, 0.54, "olive", top="olive")  # bonnet
        self.pic([(-0.32, -0.965, 0.26), (0.32, -0.965, 0.26), (0.32, -0.965, 0.52), (-0.32, -0.965, 0.52)], "grille")
        if self.level < 2:
            for s in (-1, 1):
                a, b = sorted((s * 0.30, s * 0.46))
                self.box(a, -0.98, b, -0.34, 0.44, 0.47, "olive", top="olive", below=True)  # wings
                for y in (-0.66, 0.62):
                    self.wheel(s * 0.40, y, 0.215, 0.215, 0.13)
                self.pic([(s * 0.22 - 0.05, -0.972, 0.40), (s * 0.22 + 0.05, -0.972, 0.40), (s * 0.22 + 0.05, -0.972, 0.50), (s * 0.22 - 0.05, -0.972, 0.50)], "headlamp")
            self.box(-0.46, -1.03, 0.46, -0.98, 0.26, 0.33, "steel", top="steel", below=True)
            for y in (0.02, 0.52):  # seats
                self.cube(-0.32, y, 0.32, y + 0.26, 0.40, 0.62 if fine else 0.64, "tarp")
                self.cube(-0.32, y + 0.22, 0.32, y + 0.28, 0.60, 0.82, "tarp")
            if fine:
                self.wheel_flat(0.2, 1.02, 0.52, 0.20)
                self.tube((-0.18, -0.12, 0.60), (-0.18, -0.02, 0.72), 0.012, "dark", 3)
                self.jerry(-0.24, 1.02, 0, 0.36)
        a = [(-w, -0.28, z1 - 0.04), (w, -0.28, z1 - 0.04), (w, -0.22, 0.88), (-w, -0.22, 0.88)]
        self.pic(a, "glass")
        self.pic([(x, y + 0.012, z) for x, y, z in (a[1], a[0], a[3], a[2])], "glass")
        if hood:
            t = [(-w, -0.24, 0.90), (w, -0.24, 0.90), (w, 0.96, 0.94), (-w, 0.96, 0.94)]
            self.sheet2(t, "roof", 0.5)
            for s in (-1, 1):
                q = [(s * w, 0.50, z1), (s * w, 0.96, z1), (s * w, 0.96, 0.94), (s * w, 0.50, 0.92)]
                self.sheet2(q if s > 0 else [q[1], q[0], q[3], q[2]], "roof", 0.2)
            self.sheet2([(w, 0.96, z1), (-w, 0.96, z1), (-w, 0.96, 0.94), (w, 0.96, 0.94)], "roof", 0.4)

    def wheel_flat(self, x, y, z, r):
        """Spare wheel on a tail board, facing +y."""
        with self.at(x, y, 90):
            self.wheel(0, 0, z, r, 0.10)

    def lorry(self, tilt=True):
        """Six-wheeled army lorry of 1950 to 1980, 3.8 x 1.3, nose to -y, centre at the origin; 1.65 high with its tilt."""
        fine = self.level == 0
        w = 0.62
        self.box(-0.24, -1.70, 0.24, 1.88, 0.36, 0.50, "dark", below=False)
        if self.level < 2:
            for y, two in ((-1.18, 0), (0.62, 1), (1.36, 1)):
                for s in (-1, 1):
                    self.wheel(s * (0.52 if not two else 0.48), y, 0.31, 0.31, 0.17 if not two else 0.27)
        self.box(-0.40, -1.86, 0.40, -0.92, 0.46, 0.92, "olive", top="olive", below=fine)  # bonnet
        self.pic([(-0.38, -1.865, 0.50), (0.38, -1.865, 0.50), (0.38, -1.865, 0.90), (-0.38, -1.865, 0.90)], "grille")
        self.box(-0.62, -0.94, 0.62, -0.18, 0.44, 0.96, "olive", below=fine)  # cab
        b, t, z0, z1 = 0.62, 0.55, 0.96, 1.36
        lo, hi = [(-b, -0.94, z0), (b, -0.94, z0), (b, -0.18, z0), (-b, -0.18, z0)], [(-t, -0.84, z1), (t, -0.84, z1), (t, -0.20, z1), (-t, -0.20, z1)]
        for i, name in enumerate(("glass", "glass", "olive", "glass")):
            q = [lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]]
            self.pic(q, name) if name == "glass" else self.quad(q, name, 0.4)
        self.quad([(-t - 0.02, -0.87, z1), (t + 0.02, -0.87, z1), (t + 0.02, -0.18, z1 + 0.03), (-t - 0.02, -0.18, z1 + 0.03)], "olive", 0.4)
        self.box(-w, -0.10, w, 1.90, 0.62, 0.92, "olive", top="planks", below=fine)  # body
        self.pic([(w, 1.904, 0.62), (-w, 1.904, 0.62), (-w, 1.904, 0.92), (w, 1.904, 0.92)], "tail")
        if self.level < 2:
            for s in (-1, 1):
                a, c = sorted((s * 0.40, s * 0.66))
                self.box(a, -1.62, c, -0.80, 0.63, 0.67, "olive", top="olive", below=True)
                self.quad([(a, -1.72, 0.44), (c, -1.72, 0.44), (c, -1.62, 0.67), (a, -1.62, 0.67)], "olive", 0.1)
                x = s * 0.30
                self.pic([(x - 0.07, -1.872, 0.74), (x + 0.07, -1.872, 0.74), (x + 0.07, -1.872, 0.88), (x - 0.07, -1.872, 0.88)], "headlamp")
                q = [(s * 0.625, -0.80, 0.50), (s * 0.625, -0.26, 0.50), (s * 0.625, -0.26, 0.96), (s * 0.625, -0.80, 0.96)]
                self.pic(q if s > 0 else [q[1], q[0], q[3], q[2]], "door")
            self.box(-0.64, -1.95, 0.64, -1.89, 0.44, 0.56, "steel", top="steel", below=True)
        if tilt:
            line = [(w, 0.92), (w, 1.40), (0.50, 1.58), (0, 1.64), (-0.50, 1.58), (-w, 1.40), (-w, 0.92)] if fine else [(w, 0.92), (w, 1.42), (0, 1.62), (-w, 1.42), (-w, 0.92)]
            n = (4, 2, 1)[self.level]
            for i in range(n):
                y0, y1 = -0.10 + 2.0 * i / n, -0.10 + 2.0 * (i + 1) / n
                for j, ((xa, za), (xb, zb)) in enumerate(zip(line, line[1:])):
                    self.quad([(xa, y0, za), (xa, y1, za), (xb, y1, zb), (xb, y0, zb)], "canvas" if j in (0, len(line) - 2) else "roof", 0.5 / n, i * 0.5 / n)
            self.poly([(x, -0.10, z) for x, z in line], "canvas", 0, (-w, w), 0.90, 1.64, 0.25)
            self.poly([(x, 1.90, z) for x, z in line[::-1]], "canvas", 0, (-w, w), 0.90, 1.64, 0.25)
            if self.level < 2:
                self.quad([(0.34, 1.905, 0.94), (-0.34, 1.905, 0.94), (-0.34, 1.905, 1.46), (0.34, 1.905, 1.46)], "dark", 0.2)

    # -------- small furniture
    def stretcher(self, x, y, turn=0.0, z=0.12, blanket=True):
        """0.40 x 1.25, poles along y."""
        with self.at(x, y, turn, z):
            top = [(-0.17, -0.48, 0.03), (0.17, -0.48, 0.03), (0.17, 0.48, 0.03), (-0.17, 0.48, 0.03)]
            self.pic(top, "stretcher")
            if self.level == 2:
                return
            self.quad([(q[0], q[1], 0.026) for q in top[::-1]], "dark", 0.2)
            if blanket:
                self.cube(-0.15, -0.44, 0.15, 0.22, 0.03, 0.07, "blanket")
            if self.level == 0:
                for s in (-1, 1):
                    self.tube((s * 0.18, -0.62, 0.02), (s * 0.18, 0.62, 0.02), 0.014, "pole", 3)
                    for v in (-0.42, 0.42):
                        self.tube((s * 0.18, v, -z), (s * 0.18, v, 0.01), 0.010, "steel", 3)

    def table(self, long=0.9, wide=0.5, high=0.45, top="bench_top"):
        """Folding table, centre at the origin."""
        if self.level == 2:
            self.quad([(-long / 2, -wide / 2, high), (long / 2, -wide / 2, high), (long / 2, wide / 2, high), (-long / 2, wide / 2, high)], "planks", 0.2)
            return
        self.cube(-long / 2, -wide / 2, long / 2, wide / 2, high - 0.03, high, "pole", top, below=True)
        for x in (-long / 2 + 0.06, long / 2 - 0.06):
            for y in (-wide / 2 + 0.05, wide / 2 - 0.05):
                self.tube((x, y, 0), (x, y, high - 0.03), 0.014, "pole", 3)


# ---------------------------------------------------------------- export
SOLID = """		shader = "standard"
		additional_shader_defines = { "PDX_MESH_SNAP_VERTICES_TO_TERRAIN" "EMISSIVE_NIGHT" }
		shader_file = "gfx/FX/pdxmesh.shader\""""
HOLED = """		shader = "standard_alpha_to_coverage"
		additional_shader_defines = { "PDX_MESH_SNAP_VERTICES_TO_TERRAIN" }
		shader_file = "gfx/FX/pdxmesh.shader\""""


def publish(folder, name, lods, percent, ground, spots):
    """The mesh, and an entity that carries vanilla's worn-ground decals and camp fire by name."""
    shapes, settings = [], []
    for level, pair in enumerate(lods):
        for label, objects, texture, shading in (("mesh", pair[0], SHEET, SOLID), ("cut", pair[1], CUTS, HOLED)):
            if not objects:
                continue
            shape = "%s_LOD_%d_%sShape" % (name, level, label)
            files = ["%s_%s.dds" % (texture, end) for end in ("diffuse", "normal", "properties")]
            shapes.append((shape, level, objects, files, "standard" if label == "mesh" else "standard_alpha_to_coverage"))
            settings.append(kit.SETTING.format(shape=shape, texture=texture, shading=shading))
    pdxblender.export_shapes(folder / (name + ".mesh"), shapes, percent, spots or None)
    text = "# Cold War Project: generated by tools/3d/field.py\n\npdxmesh = {\n\tname = \"%s_mesh\"\n\tfile = \"%s.mesh\"\n\n\tlod_percentages = {\n" % (name, name)
    text += "".join("\t\tlod = { index = %d percent = %s }\n" % (i, q) for i, q in enumerate(percent) if i) + "\t}\n" + "".join(settings)
    text += "}\n\nentity = {\n\tname = \"%s_entity\"\n\tpdxmesh = \"%s_mesh\"\n\n" % (name, name)
    for i, (x, y, scale) in enumerate(ground, 1):
        text += "\tlocator = { name = \"decal_%02d\" position = { %s 0 %s } rotation = { 0 0 0 } scale = %s }\n" % (i, x, y, scale)
        text += "\tattach = { decal_%02d = \"military_diorama_decal_6x6_entity\" }\n" % i
    text += "".join("\tattach = { %s = \"vfx_entity_campfire\" }\n" % key for key in spots)
    if name in SOUND:
        text += "\n\tdefault_state = \"audio\"\n\tstate = {\n\t\tname = \"audio\"\n\t\tstart_event = { keep_sound = yes sound = { soundeffect = \"%s\" } }\n\t}\n" % SOUND[name]
    (folder / (name + ".asset")).write_bytes((text + "}\n").encode("utf-8"))


def walk(node, path=""):
    yield path, node
    for child in getattr(node, "children", []):
        yield from walk(child, path + "/" + child.name)


def look(args):
    """look.py with the holes of the second sheet and dummies of soldiers at the places the game uses."""
    import look as viewer
    import preview
    folder, name = Path(args[0]), args[1]
    if "nosoldiers" in args:
        args.remove("nosoldiers")
        dummies = False
    else:
        dummies = "barricade" in name
    load = pdxblender.import_mesh

    def load_with_holes(path):
        objects = load(path)
        holed = preview.material(*[str(folder / ("%s_%s.dds" % (CUTS, end))) for end in ("diffuse", "normal", "properties")])
        nodes, links = holed.node_tree.nodes, holed.node_tree.links
        picture = nodes.new("ShaderNodeTexImage")
        picture.image = bpy.data.images.load(str(folder / (CUTS + "_diffuse.dds")))
        shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
        links.new(picture.outputs["Alpha"], shader.inputs["Alpha"])
        grey = bpy.data.materials.new("soldier")
        grey.use_nodes = True
        for obj in objects:
            if "_cutShape" in obj.name:
                obj.data.materials.append(holed)
        for kind, x, y in standing(name) if "battle" in name else ():
            if kind in ("cavalry", "artillery"):
                bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 0.45), scale=(1.6, 3.0, 0.7))
                bpy.context.object.data.materials.append(grey)
        for x, y in SOLDIERS if dummies else [q[1:] for q in standing(name) if q[0] in ("infantry", "general")] if "battle" in name else ():
            for r, z0, z1 in ((0.10, 0.0, 0.52), (0.13, 0.52, 0.86), (0.075, 0.88, 1.05)):
                bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=r, depth=z1 - z0, location=(x, y, (z0 + z1) / 2))
                bpy.context.object.data.materials.append(grey)
        return objects
    pdxblender.import_mesh = load_with_holes
    sys.argv = [sys.argv[0], "--"] + args
    viewer.main()


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if extra and extra[0] == "look":
        return look(extra[1:])
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/military/cwp_field"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheets = paint(), paint_cuts()
    sheets[0].save(out, SHEET)
    sheets[1].save(out, CUTS)
    for name, (file, limit, percent, ground) in MODELS.items():
        if not kit.wanted(name):
            continue
        if not (HERE / "models" / (file + ".py")).exists():
            print("SKIPPED %s: no models/%s.py yet" % (name, file), flush=True)
            continue
        lods = [kit.model(file)(sheets, level) for level in range(3)]
        publish(out, name, lods, percent, ground, getattr(sys.modules["models." + file], "SPOTS", {}))
        count, points = [0, 0, 0], []
        for path, node in walk(pdxdata.parse((out / (name + ".mesh")).read_bytes())):
            if node.get("tri") is not None and "_LOD_" in path:
                level = int(path.split("_LOD_")[1][0])
                count[level] += len(node.get("tri")) // 3
                points += [np.array(node.get("p")).reshape(-1, 3)] if level == 0 else []
        points = np.concatenate(points)  # the game's axes: y is up
        print("BUILT %s %s x %.2f..%.2f y %.2f..%.2f top %.2f%s" % (
            name, count, *(m(points[:, i]) for i in (0, 2) for m in (min, max)), points[:, 1].max(),
            "" if all(a <= b for a, b in zip(count, limit)) else "  OVER BUDGET %s" % (limit,)), flush=True)


if __name__ == "__main__":
    sys.modules["field"] = sys.modules["__main__"]  # the model files import this very module
    main()
