"""Armour, guns and aircraft of the armies at the fronts, 1946 to 2046, one model for each kind of combat unit.

    blender --background --factory-startup -t 2 --python-exit-code 1 --python tools/3d/army.py -- [OUT_DIR] [mesh names]
    blender --background --factory-startup -t 2 --python tools/3d/army.py -- look OUT_DIR MESH OUT.png [LEVEL] [views] [backs]

They stand beside vanilla's soldiers in the front dioramas, in place of its tank and siege gun of 1917. Meshes are
still; muzzle flash, smoke and sound come from vanilla's particle and sound events at the model's own locators.
Original models and textures. A model file that does not exist yet is skipped.

SPACE. x right, y back, z up, nose and gun towards -y; z = 0 is the ground. A soldier is 1.05 high; vehicles are built
smaller than true beside him, as vanilla does: 1 metre = 0.44 units, so a battle tank's hull is 3.0 long and 1.55 wide.
Aircraft: about 3.6 long whatever the type; they fly, so wheels up and the origin at the middle of the fuselage.

MODEL FILES. `from army import *`, then build(sheet, level) as in field.py: p = Part(sheet, level) ... return p.done().
Part is field.Part: at, cube, box, drum, cone, dome, ball, band, tube, poly, quad, beam, sheet2, sweep, wheel, pic, jerry...
SPOTS = {"loc_cannon": (x, y, z)} beside build(): the muzzle (guns, tanks) or the rocket tubes.

STRIPS of cwp_army_01, by p.quad(points, strip, repeats); one repeat is the strip's full length of 1024 pixels:
  olive, sand, winter     armour plate, green / desert / grey-green: weld seams, bolts, dust towards the foot, 48 high
  camo                    painted three-colour pattern (green, brown, black), 64 high
  silver, grey, night     aircraft skin with panel lines and rivets: bare metal / two-tone light grey / near-black, 64 high
  sky                     pale blue-grey underside, 32 high
  track                   links seen from outside, 16 to a repeat;   run    side of a track: road wheels between two bands
                          of links, 8 wheels to a repeat, for levels 1 and 2 (level 0 models its wheels)
  canopy                  tinted glass with frame every 1/8;   tarp, net   stowed canvas; dense camouflage garnish
  missile                 dirty white with bands;   steel, rubber, dark, brass   thin parts;   flame   lit, glowing exhaust
  CELLS of field.py by p.pic(points, name): grille glass headlamp ammo crate jerry jerry_side radio louvres wheel tail ...
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy
import numpy as np

import factories
import field
import kit
import pdxblender
import pdxdata
from field import CELLS, Part, contextmanager

SHEET = "cwp_army_01"
TANK, GUN, PLANE = (3800, 1400, 400), (3500, 1300, 380), (2800, 1000, 300)
FAR = (0.0, 9.0, 3.5)
# mesh: (file in models/, triangles, levels take over below, behaviour)
MODELS = {
    "cwp_army_tank_medium_01": ("army_tank_medium", TANK, "tank"),
    "cwp_army_tank_carrier_01": ("army_tank_carrier", TANK, "light"),
    "cwp_army_tank_battle_01": ("army_tank_battle", TANK, "tank"),
    "cwp_army_tank_heavy_01": ("army_tank_heavy", TANK, "tank"),
    "cwp_army_tank_modern_01": ("army_tank_modern", TANK, "tank"),
    "cwp_army_gun_towed_01": ("army_gun_towed", GUN, "gun"),
    "cwp_army_gun_tracked_01": ("army_gun_tracked", GUN, "gun"),
    "cwp_army_gun_rocket_01": ("army_gun_rocket", GUN, "salvo"),
    "cwp_army_gun_light_01": ("army_gun_light", GUN, "gun"),
    "cwp_army_gun_missile_01": ("army_gun_missile", GUN, "still"),
    "cwp_army_gun_strike_01": ("army_gun_strike", GUN, "gun"),
    "cwp_army_air_wartime_01": ("army_air_wartime", PLANE, "still"),
    "cwp_army_air_fighter_01": ("army_air_fighter", PLANE, "still"),
    "cwp_army_air_bomber_01": ("army_air_bomber", PLANE, "still"),
    "cwp_army_air_strike_01": ("army_air_strike", PLANE, "still"),
    "cwp_army_air_stealth_01": ("army_air_stealth", PLANE, "still"),
    "cwp_army_air_drone_01": ("army_air_drone", PLANE, "still"),
    "cwp_army_air_helicopter_01": ("army_air_helicopter", PLANE, "still"),
}


# ---------------------------------------------------------------- textures
def paint():
    sheet = factories.Canvas(1024, seed=1961)
    rng = sheet.rng
    for name, colour in (("olive", (78, 84, 54)), ("sand", (154, 136, 98)), ("winter", (92, 98, 88))):
        s = sheet.strip(name, 48, colour, 160, 100, 10)
        s.weather(0.08, 110, 30)
        for k in range(12):
            s.box(k * 85.33, 0, 1, 48, np.array(colour) * 0.55, height=-2)
            s.dim(k * 85.33 + 1, 0, 1, 48, 1.22)
        for k in range(10):  # hatches, plates and handles
            x, y = rng.integers(1000), rng.integers(6, 26)
            s.box(x, y, rng.integers(12, 34), rng.integers(8, 14), np.array(colour) * rng.uniform(0.9, 1.14), height=2)
        for y in (3, 43):
            s.rivets(y, 21)
        s.colour[0] *= 1.25
        s.blots(field.DUST, 1.0, 0.45, 60, 16)
        s.blots((104, 74, 50), 1.6, 0.35, 10, 5)
        s.runs(30, np.array(colour) * 0.55, 0, 0.5, 0.4, 3, 0.8)
        s.foot(0.35, 0.78)
    s = sheet.strip("camo", 64, (76, 84, 52), 175, 90)
    for colour, level in (((106, 82, 54), 0.35), ((38, 40, 34), 1.0)):
        s.blots(colour, level, 1.0, 46, 20)
    s.weather(0.06, 90, 30)
    for k in range(12):
        s.dim(k * 85.33, 0, 1, 64, 0.6)
    s.foot(0.25, 0.8)
    for name, colour, rough, metal in (("silver", (164, 168, 170), 70, 170), ("grey", (134, 142, 148), 140, 20), ("night", (50, 53, 58), 165, 20)):
        s = sheet.strip(name, 64, colour, rough, 120, metal, grain=0.02)
        for k in range(16):  # panels, each a little different
            for y, h in ((0, 21), (21, 22), (43, 21)):
                s.dim(k * 64, y, 64, h, rng.uniform(0.92, 1.07))
            s.box(k * 64, 0, 1, 64, np.array(colour) * 0.62, height=-2)
        for y in (21, 43):
            s.box(0, y, 1024, 1, np.array(colour) * 0.66, height=-2)
        for y in (2, 61):
            s.rivets(y, 12)
        for k in range(14):
            s.box(rng.integers(1010), rng.integers(4, 54), rng.integers(6, 16), 4, np.array(colour) * 0.75, height=-1)
        s.weather(0.05, 160, 20)
        s.runs(36, np.array(colour) * 0.5, 0, 0.6, 0.35, 3, 0.8)
    s = sheet.strip("sky", 32, (150, 162, 170), 140, 105, 20, grain=0.02)
    for k in range(16):
        s.box(k * 64, 0, 1, 32, (106, 116, 124), height=-2)
    s.blots((92, 92, 86), 1.6, 0.4, 60, 6)
    s = sheet.strip("track", 48, (58, 56, 52), 140, 110, 90)
    for k in range(16):
        s.box(k * 64, 0, 10, 48, (24, 23, 21), height=-5)
        s.box(k * 64 + 28, 2, 10, 44, (92, 88, 80), height=4)
        for y in (4, 36):
            s.box(k * 64 + 14, y, 40, 8, (42, 40, 37), height=2)
    s.blots(field.EARTH, 0.6, 0.7, 24, 14)
    s = sheet.strip("run", 80, (30, 30, 26), 200, 80)
    for y in (0, 70):
        s.box(0, y, 1024, 10, (66, 62, 56), height=3)
        for k in range(64):
            s.box(k * 16, y, 3, 10, (30, 28, 26))
    for k in range(8):
        x = k * 128 + 64
        s.spot(x, 42, 31, 31, (40, 39, 37), height=3)
        s.spot(x, 42, 24, 24, (84, 88, 62), height=4)
        s.spot(x, 42, 17, 17, (62, 66, 46), inner=0.86)
        s.spot(x, 42, 8, 8, (104, 106, 80), height=6)
    s.blots(field.DUST, 0.9, 0.5, 40, 16)
    s = sheet.strip("canopy", 32, (52, 70, 82), 30, 190, 0, grain=0.01)
    s.colour *= np.linspace(1.6, 0.7, 32)[:, None, None]
    for k in range(8):
        s.box(k * 128, 0, 5, 32, (96, 100, 98), height=3)
    s = sheet.strip("tarp", 32, (98, 92, 66), 215, 60)
    s.colour *= np.clip(1 + 0.16 * s.noise(20, 8), 0.6, 1.4)[..., None]
    for k in range(8):
        s.box(k * 128 + 60, 0, 4, 32, (56, 48, 34), height=3)
    s = sheet.strip("net", 32, (66, 74, 42), 225, 50, grain=0.08)
    s.foliage(9, 5, 0.9)
    for colour in ((108, 104, 62), (44, 50, 32), (104, 84, 54)):
        s.blots(colour, 0.8, 0.9, 16, 8)
    s = sheet.strip("missile", 32, (178, 178, 168), 120, 105)
    for x, w, colour in ((60, 14, (60, 60, 58)), (300, 20, (140, 58, 44)), (620, 14, (60, 60, 58)), (860, 90, (120, 122, 116))):
        s.box(x, 0, w, 32, colour)
    s.weather(0.06, 90, 10)
    s.colour *= np.linspace(1.12, 0.75, 32)[:, None, None]
    field.cells(sheet, rng)
    for name, high, colour, rough, metal in (("steel", 16, (92, 94, 90), 110, 120), ("rubber", 8, (42, 41, 39), 190, 0), ("dark", 8, (24, 24, 22), 210, 0),
                                             ("brass", 8, (166, 132, 66), 90, 150), ("flame", 8, (236, 176, 104), 90, 0)):
        s = sheet.strip(name, high, colour, rough, 110 if metal else 70, metal, grain=0.05)
        s.weather(0.10, 40, 6)
        if name == "steel":
            s.colour *= np.linspace(1.15, 0.8, high)[:, None, None]
        elif name == "flame":
            s.light[:] = 235
    return sheet.done()


# ---------------------------------------------------------------- export
SOLID = """		shader = "standard"
		additional_shader_defines = { "EMISSIVE_NIGHT" }
		shader_file = "gfx/FX/pdxmesh.shader\""""
FIRE = {  # kind: (particle at the muzzle, seconds between shots, sound)
    "tank": ("arms/heavy_tank_firing", (1.0, 5.5), "event:/SFX/Animation/weapons/artillery/heavy_tank/wpn_artillery_heavy_tank_shot"),
    "light": ("arms/light_tank_firing", (1.0, 2.1, 3.2), "event:/SFX/Animation/weapons/cavalry/renault-ft/wpn_artillery_light_tank_shot"),
    "salvo": ("arms/siege_firing", (0.8, 1.1, 1.4, 1.7, 2.0, 2.3), "event:/SFX/Animation/weapons/artillery/heavy_tank/wpn_artillery_heavy_tank_shot"),
    "gun": ("arms/siege_firing", (1.2,), "event:/SFX/Animation/weapons/artillery/heavy_tank/wpn_artillery_heavy_tank_shot"),
}


def states(kind):
    if kind not in FIRE:
        return ""
    particle, times, sound = FIRE[kind]
    text = "\n\tget_state_from_parent = yes\n\tdefault_state = \"idle\"\n\n\tstate = { name = \"idle\" state_time = 10 looping = yes }\n\tstate = { name = \"defeat\" state_time = 10 looping = no\n\t\tevent = { time = 0.0 particle = \"arms/heavy_tank_defeat\" keep_particle = no trigger_once = no keep_sound = no sound = { soundeffect = \"event:/SFX/Animation/weapons/artillery/heavy_tank/anm_heavy_tank_defeat_animation\" } }\n\t}\n"
    for name in ("defend", "advance"):
        text += "\tstate = { name = \"%s\" state_time = %d time_offset = { 0.0 10.0 }\n" % (name, 11 if name == "defend" else 9)
        for t in times:
            text += "\t\tevent = { time = %s node = \"loc_cannon\" particle = \"%s\" trigger_once = no keep_particle = no keep_sound = no sound = { soundeffect = \"%s\" } }\n" % (t, particle, sound)
        text += "\t}\n"
    return text


# Degrees a barrel is raised, so that flash and smoke leave along it
RAISED = {"tank_carrier": 5, "gun_towed": 19, "gun_tracked": 25, "gun_rocket": 28, "gun_light": 20, "gun_strike": 35}


def publish(folder, name, lods, kind, spots):
    shapes, settings = [], []
    files = ["%s_%s.dds" % (SHEET, end) for end in ("diffuse", "normal", "properties")]
    for level, objects in enumerate(lods):
        shape = "%s_LOD_%d_meshShape" % (name, level)
        shapes.append((shape, level, objects, files, "standard"))
        settings.append(kit.SETTING.format(shape=shape, texture=SHEET, shading=SOLID))
    up = RAISED.get(name[9:-3])
    spots = {key: (*spot, ("raised", up)) if up else spot for key, spot in spots.items()}
    pdxblender.export_shapes(folder / (name + ".mesh"), shapes, FAR, spots or None)
    text = "# Cold War Project: generated by tools/3d/army.py\n\npdxmesh = {\n\tname = \"%s_mesh\"\n\tfile = \"%s.mesh\"\n\n\tlod_percentages = {\n" % (name, name)
    text += "".join("\t\tlod = { index = %d percent = %s }\n" % (i, q) for i, q in enumerate(FAR) if i) + "\t}\n" + "".join(settings)
    text += "}\n\nentity = {\n\tname = \"%s_entity\"\n\tpdxmesh = \"%s_mesh\"\n" % (name, name) + states(kind) + "}\n"
    (folder / (name + ".asset")).write_bytes(text.encode("utf-8"))


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if extra and extra[0] == "look":
        import look
        sys.argv = [sys.argv[0], "--"] + extra[1:]
        return look.main()
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/military/cwp_army"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, SHEET)
    for name, (file, limit, kind) in MODELS.items():
        if not kit.wanted(name):
            continue
        if not (HERE / "models" / (file + ".py")).exists():
            print("SKIPPED %s: no models/%s.py yet" % (name, file), flush=True)
            continue
        cuts = sheet  # field.Part wants a second sheet; nothing may be drawn on it here
        lods = []
        for level in range(3):
            solid, holed = kit.model(file)((sheet, cuts), level)
            assert not holed, "no cut-outs here"
            lods.append(solid)
        publish(out, name, lods, kind, getattr(sys.modules["models." + file], "SPOTS", {}))
        count, points = [0, 0, 0], []
        for path, node in field.walk(pdxdata.parse((out / (name + ".mesh")).read_bytes())):
            if node.get("tri") is not None and "_LOD_" in path:
                level = int(path.split("_LOD_")[1][0])
                count[level] += len(node.get("tri")) // 3
                points += [np.array(node.get("p")).reshape(-1, 3)] if level == 0 else []
        points = np.concatenate(points)  # the game's axes: y is up
        print("BUILT %s %s x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f%s" % (
            name, count, *(m(points[:, i]) for i in (0, 2, 1) for m in (min, max)),
            "" if all(a <= b for a, b in zip(count, limit)) else "  OVER BUDGET %s" % (limit,)), flush=True)


if __name__ == "__main__":
    sys.modules["army"] = sys.modules["__main__"]  # the model files import this very module
    main()
