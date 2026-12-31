"""The Kiel canal of about 1960: twin locks with sliding gates at both ends.

    blender --background --factory-startup -t 2 --python-exit-code 1 --python tools/3d/canal_kiel.py -- [OUT_DIR]

Writes cwp_canal_kiel_01.mesh and canal_kiel.asset, which has vanilla's file, mesh and entity names and so takes the
place of vanilla's. Bed, banks, water and the owner's flag are vanilla's own shapes, copied vertex for vertex from the
installed game because they fit the terrain. Vanilla's lock walls, huts and flag tripod with its ropes give way to
original pieces on the port sheet cwp_port_01, which docks.py paints into the folder next door.
"""
import copy
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import docks
import kit
import pdxblender
import pdxdata
from docks import QUAY
from models.port_container import container
from models.port_docks import COASTER, bollard, cells, lane, lorry_1950, quay_crane, quay_ladder, roll, sacks, shaped_hull, slab, strut, tug

VANILLA = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Victoria 3\game\gfx\models\buildings\canals")
NAME = "cwp_canal_kiel_01"
SHEET = docks.TEXTURE
PERCENT = (0.0, 48.0, 9.6)  # as Suez and Panama: the canal is 28 cells long, so it always fills much of the screen
LIMIT = (5200, 2400, 1100)

# Both ends share one plan: x runs along the canal towards the sea, y to the bank with the flag, z as on a quay of
# docks.py, so its cranes and lorries stand right. The middle of the locks on the map, and the direction of x:
ENDS = ((-11.46, -9.08, -140.4), (13.575, 8.65, -6.8))
DECK = 0.27                      # height of the lock walls above the sea of the map
WATER = 0.10 - (DECK - QUAY)     # vanilla's canal water, in the height of the plan
LOW, FOOT = -0.26, -0.45         # end of the painted quay wall; below it the wall only has to reach the ground
WALL, BACK, ISLE = 0.585, 0.98, 0.105
INNER, OUTER = -1.92, 1.50
GATES = (-1.15, 0.95)
YARD = [(-3.10, WALL), (-1.28, WALL), (-1.28, 1.55), (-2.54, 1.55), (-3.10, 1.05)]
STAFF = (-2.17, 1.25)


class Plan(docks.Part):
    """docks.Part whose pieces are placed in the plan of one end of the canal."""
    base = (0, 0, 0, 0)

    def at(self, x=0, y=0, z=0, turn=0):
        a, b, c, angle = self.base
        r = math.radians(angle)
        self.frame = (a + math.cos(r) * x - math.sin(r) * y, b + math.sin(r) * x + math.cos(r) * y, c + z, r + math.radians(turn))
        return self


# Concrete

def mass(p, level, ring, land=(), hidden=()):
    """Quay walls round a convex ring (anticlockwise). land: sides without fenders; hidden: those another wall covers."""
    for k, a in enumerate(ring):
        if k not in hidden:
            b = ring[(k + 1) % len(ring)]
            if k in land:
                p.panel([(*a, FOOT), (*b, FOOT), (*b, QUAY), (*a, QUAY)], "deck", rows=(0.25, 0.75))
            elif level == 2:
                p.wall_of(a, b, FOOT, QUAY, "quay")
            else:
                p.wall_of(a, b, LOW, QUAY, "quay")
                p.wall_of(a, b, FOOT, LOW, "dark")


def paving(p, points, strip, y0, y1, z=QUAY, rows=(0, 1)):
    """Level convex face between y0 and y1, the strip running along x."""
    scale = p.sheet.strips[strip][1] * (rows[1] - rows[0]) / (p.sheet.size * (y1 - y0))
    p.face([(x, y, z) for x, y in points],
           [p.sheet.uv(strip, x * scale, rows[1] - (rows[1] - rows[0]) * (y - y0) / (y1 - y0)) for x, y in points])


def railing(p, points, step=0.42):
    for (a, b), (c, d) in zip(points, points[1:]):
        count = max(round(math.hypot(c - a, d - b) / step), 1)
        for z in (0.030, 0.058):
            strut(p, (a, b, QUAY + z), (c, d, QUAY + z), 0.006, "steel")
        for k in range(count):
            x, y = a + (c - a) * k / count, b + (d - b) * k / count
            strut(p, (x, y, QUAY), (x, y, QUAY + 0.060), 0.007, "steel")


def walls(p, level):
    south = [(INNER, -BACK), (OUTER, -BACK), (OUTER, -WALL), (INNER, -WALL)]
    north = [(-1.28, WALL), (OUTER, WALL), (OUTER, BACK), (-1.28, BACK)]
    isle = [(-1.62, -ISLE), (1.22, -ISLE), (1.42, 0), (1.22, ISLE), (-1.62, ISLE), (-1.82, 0)]
    mass(p, level, south, (0,))
    mass(p, level, north, (2,), (3,))
    mass(p, level, YARD, (1, 2, 3, 4))
    mass(p, level, isle)
    paving(p, isle, "deck", -ISLE, ISLE)
    for s, x0 in ((-1, INNER), (1, -1.28)):  # a walk of slabs at the water, a road behind it
        for a, b, strip in ((WALL, 0.76, "deck"), (0.76, BACK, "asphalt")):
            y0, y1 = sorted((s * a, s * b))
            paving(p, [(x0, y0), (OUTER, y0), (OUTER, y1), (x0, y1)], strip, y0, y1)
    for y0, y1, strip in ((WALL, 0.82, "deck"), (0.82, 1.05, "asphalt")):
        paving(p, [(-3.10, y0), (-1.28, y0), (-1.28, y1), (-3.10, y1)], strip, y0, y1)
    paving(p, [(-3.10, 1.05), (-1.28, 1.05), (-1.28, 1.55), (-2.54, 1.55)], "asphalt", 1.05, 1.55, rows=(0.15, 0.95))
    if level == 0:
        railing(p, [(INNER + 0.01, -BACK + 0.012), (OUTER - 0.01, -BACK + 0.012)])
        railing(p, [(-1.27, 1.0), (-1.27, BACK - 0.012), (OUTER - 0.01, BACK - 0.012)])
        railing(p, [(-1.29, 1.10), (-1.29, 1.54), (-2.54, 1.54), (-3.09, 1.045), (-3.09, 0.66)])
        for x in (-0.70, 0.55):
            for y in (-WALL - 0.02, -ISLE + 0.02, ISLE - 0.02, WALL + 0.02):
                bollard(p, level, x, y)
        for x in (-2.95, -2.00):
            bollard(p, level, x, WALL + 0.02)


def gate(p, level, x, side, shut=1.0):
    """Sliding gate: a steel caisson that rolls across the chamber out of a slot in the outer wall; a road runs on top."""
    half, long = 0.062, WALL - ISLE
    near = ISLE + long * (1 - shut)
    y0, y1 = sorted((side * near, side * (near + long + 0.03)))
    top = QUAY + 0.012
    s0, s1 = sorted((side * (WALL + 0.002), side * (BACK - 0.03)))
    lane(p, x - half - 0.014, s0, x + half + 0.014, s1, QUAY + 0.002, "dark")
    p.box(x - half, y0, x + half, y1, FOOT, top, "stained", "asphalt")
    if level < 2:
        for e in (-1, 1):  # warning stripes along the slot, and the walk on the seaward and inner edge of the gate
            a = x + e * (half + 0.022)
            lane(p, a - 0.008, s0, a + 0.008, s1, QUAY + 0.004, "hazard")
            strut(p, (x + e * (half - 0.005), y0, top + 0.05), (x + e * (half - 0.005), y1, top + 0.05), 0.008, "ochre")
            if level == 0:
                for k in range(3):
                    y = y0 + 0.01 + (y1 - y0 - 0.02) * k / 2
                    strut(p, (x + e * (half - 0.005), y, top), (x + e * (half - 0.005), y, top + 0.05), 0.007, "ochre")
                for k in range(3):  # ribs
                    y = y0 + (y1 - y0) * (k + 0.5) / 3
                    strut(p, (x + e * (half + 0.003), y, WATER - 0.03), (x + e * (half + 0.003), y, top - 0.02), 0.012, "steel")
    if level == 2:
        return
    # winch house behind the slot
    a, b = sorted((side * (BACK - 0.105), side * (BACK - 0.02)))
    p.box(x + half + 0.035, a, x + half + 0.165, b, QUAY, QUAY + 0.075, "house", "box_grey")


def flood(p, level, x, y, high=0.62):
    """Floodlight mast with a frame of lamps to both sides."""
    top = QUAY + high
    if level == 2:
        return
    roll(p, (x, y, QUAY), (x, y, top), 0.010, 5 if level == 0 else 3, "steel", 0.006, "")
    p.box(x - 0.038, y - 0.008, x + 0.038, y + 0.008, top - 0.010, top + 0.016, "lamp", "steel")
    p.panel([(x - 0.038, y + 0.008, top - 0.010), (x + 0.038, y + 0.008, top - 0.010),
             (x + 0.038, y - 0.008, top - 0.010), (x - 0.038, y - 0.008, top - 0.010)], "dark")


def tower(p, level, x):
    """Control tower on the island: plain shaft, glazed cabin that leans out over both chambers, radar on the roof."""
    p.at(x, 0)
    w, d, z = 0.085, 0.070, QUAY
    slab(p, -0.20, -0.075, 0.20, 0.075, z, z + 0.085, "house", "asphalt")  # switch rooms at the foot
    floors = 4
    step = 0.40 / floors
    for k in range(floors):
        a, b = z + 0.03 + k * step, z + 0.03 + (k + 1) * step
        for i, (u, v) in enumerate((((-w, -d), (w, -d)), ((w, -d), (w, d)), ((w, d), (-w, d)), ((-w, d), (-w, -d)))):
            cells(p, u, v, a, b, "bw" if i % 2 == 0 else "b", k + i)
    z += 0.43
    low = [(-0.110, -0.095), (0.110, -0.095), (0.110, 0.095), (-0.110, 0.095)]
    high = [(-0.145, -0.125), (0.145, -0.125), (0.145, 0.125), (-0.145, 0.125)]
    p.panel([(*q, z) for q in low[::-1]], "dark")
    for k in range(4):
        a, b, c, e = low[k], low[(k + 1) % 4], high[(k + 1) % 4], high[k]
        p.panel([(*a, z), (*b, z), (*[(i * 2 + j) / 3 for i, j in zip(b, c)], z + 0.03), (*[(i * 2 + j) / 3 for i, j in zip(a, e)], z + 0.03)], "box_grey")
        g, h = [(i * 2 + j) / 3 for i, j in zip(a, e)], [(i * 2 + j) / 3 for i, j in zip(b, c)]
        p.quad([(*g, z + 0.03), (*h, z + 0.03), (*c, z + 0.095), (*e, z + 0.095)], "cab", 8 / 32, k * 8 / 32)
    p.panel([(-0.165, 0.145, z + 0.095), (0.165, 0.145, z + 0.095), (0.165, -0.145, z + 0.095), (-0.165, -0.145, z + 0.095)], "dark")
    p.box(-0.165, -0.145, 0.165, 0.145, z + 0.095, z + 0.118, "box_grey", "asphalt")
    if level < 2:
        roll(p, (0, 0, z + 0.118), (0, 0, z + 0.235), 0.009, 4, "steel", 0.005, "")
        p.bar((-0.06, 0, z + 0.175), (0.06, 0, z + 0.175), 0.012, "house", 0.020, caps=True)  # radar scanner
    p.at()


def office(p, level):
    """Flat-roofed canal office in three storeys with a lower wing."""
    x0, y0, x1, y1, step = -1.86, 1.14, -1.40, 1.36, 0.072
    count = 3
    for k in range(count):
        a, b = QUAY + k * step, QUAY + (k + 1) * step
        cells(p, (x0, y0), (x1, y0), a, b, "wwdww" if not k else "wwwww", k)
        cells(p, (x1, y0), (x1, y1), a, b, "ww", k + 2)
        cells(p, (x1, y1), (x0, y1), a, b, "wwwww", k + 3)
        cells(p, (x0, y1), (x0, y0), a, b, "ww", k + 1)
    top = QUAY + count * step
    p.box(x0 - 0.008, y0 - 0.008, x1 + 0.008, y1 + 0.008, top, top + 0.014, "stained", "asphalt")
    p.panel([(x0 - 0.008, y1 + 0.008, top), (x1 + 0.008, y1 + 0.008, top), (x1 + 0.008, y0 - 0.008, top), (x0 - 0.008, y0 - 0.008, top)], "dark")
    p.box(-1.72, 1.20, -1.56, 1.30, top + 0.012, top + 0.050, "box_grey", "stained")
    if level == 0:
        p.box(-1.70, 1.09, -1.56, y0 + 0.002, QUAY + 0.055, QUAY + 0.063, "stained")  # porch
        for x in (-1.69, -1.57):
            strut(p, (x, 1.10, QUAY), (x, 1.10, QUAY + 0.055), 0.008, "steel")


def motor_ship(p, level, x, y, turn, hull, boxes=False):
    """Motor coaster of about 1960: engine and bridge aft, long hatches or a deck cargo of containers."""
    p.at(x, y, WATER, turn)
    long, wide = 0.96, 0.175
    shaped_hull(p, 2 if level else 0, long, wide, 0.082, hull, "timber", COASTER, 0.034, 0.014, (2, 5), 0.66)
    p.box(-0.070, 0.225, 0.070, 0.400, 0.075, 0.140, "house", "box_grey")
    p.box(-0.060, 0.235, 0.060, 0.330, 0.140, 0.190, "house", "stained")
    if level < 2:
        p.box(-0.078, 0.232, 0.078, 0.282, 0.190, 0.232, "house", "box_grey")  # wheelhouse with its wings
        p.box(-0.026, 0.335, 0.026, 0.385, 0.140, 0.225, "ochre", "dark")
        p.bar((0, 0.262, 0.232), (0, 0.262, 0.330), 0.010, "ochre", width_b=0.006)
        p.bar((0, -0.375, 0.090), (0, -0.375, 0.230), 0.011, "ochre", width_b=0.007)
    for k, (a, b) in enumerate(((-0.285, -0.055), (-0.035, 0.195))):
        p.box(-0.056, a, 0.056, b, 0.066, 0.100, "stained", ("box_red", "box_blue")[k] if boxes and level == 2 else "box_grey" if boxes else "box_ochre")
        if boxes and level < 2:
            for i, dx in enumerate((-0.050, 0, 0.050)):
                for t in range(1 + (i + k) % 2):
                    container(p, dx, (a + b) / 2, 0.100 + t * 0.048, (i * 2 + k + t) % 5, i + k * 3, sides="frbl" + "t")
    p.at()


def station(p, level, number):
    """Everything at one end of the canal."""
    p.base = (*ENDS[number][:2], DECK - QUAY, ENDS[number][2])
    p.at()
    walls(p, level)
    for side in (-1, 1):
        for x in GATES:
            gate(p, level, x, side, 0.45 if side < 0 and x > 0 else 1.0)
    tower(p, level, -0.12)
    office(p, level)
    for x in (-0.72, 0.52):
        flood(p, level, x, 0)
    for y in (-0.90, 0.90):
        for x in (-0.55, 0.45, 1.35):
            flood(p, level, x, y)
    flood(p, level, -2.98, 0.98)
    # staff of vanilla's flag
    roll(p, (*STAFF, QUAY), (*STAFF, QUAY + 0.69), 0.011, 6 if level == 0 else 3, "steel", 0.007, "b")
    p.box(STAFF[0] - 0.035, STAFF[1] - 0.035, STAFF[0] + 0.035, STAFF[1] + 0.035, QUAY, QUAY + 0.018, "deck")
    # workshop and quay
    p.gable(-2.74, 1.00, -2.42, 1.31, QUAY, QUAY + 0.115, QUAY + 0.165, "shed", "roof_grey")
    quay_crane(p, level, -2.48, 0.70, 14 if number else -18, "ochre")
    p.at()
    motor_ship(p, level, -2.48, WALL - 0.105, 90 if number else -90, "hull_blue" if number else "hull_red")
    motor_ship(p, level, -0.02, 0.35, -90 if number else 90, "hull" if number else "hull_blue", not number)
    if number:
        tug(p, level, 0.35, -0.33, 90)
    if level < 2:
        for k, (x, y, z, kind) in enumerate(((-2.93, 0.76, 0, 0), (-2.93, 0.82, 0, 1), (-2.93, 0.79, 1, 3), (-1.62, 0.90, 0, 4))):
            p.at(x, y, 0, 90)
            container(p, 0, 0, QUAY + z * 0.048, kind, k)
        p.at()
        for x in (-2.02, -2.32):  # dolphins that lead ships to the island
            roll(p, (x, 0, FOOT), (x, 0, QUAY + 0.03), 0.045, 7 if level == 0 else 5, "timber", None, "b", "deck")
        for x in (-1.72, 1.32):  # entry signals
            p.bar((x, 0, QUAY), (x, 0, QUAY + 0.22), 0.010, "steel")
            p.box(x - 0.012, -0.045, x + 0.012, 0.045, QUAY + 0.17, QUAY + 0.215, "lamp", "dark")
    if level == 0:
        for x, y, turn, strip, load in ((-2.05, 0.93, 90, "box_green", "crate"), (0.10, -0.87, -90, "box_blue", "tilt")):
            lorry_1950(p, level, x, y, turn, strip, load)
            p.at()
        for x in (-2.20, -2.14):
            sacks(p, level, x, 0.72)
        p.at()
        for x in (-0.5, 0.5):
            quay_ladder(p, x, WALL, "f", z0=WATER - 0.03)
    p.at()


def build(sheet, level):
    p = Plan(sheet)
    for number in range(2):
        station(p, level, number)
    return p


# Files

def publish(out, parts):
    """Our own shapes through pdxblender, then vanilla's shapes for every level, untouched but for the name."""
    shader = docks.FIXED.replace(' "EMISSIVE_NIGHT_RANDOM" "SOL_VISUALS" "HUB_BUILDING"', "")  # no hub to ask for its colours
    files = ["%s_%s.dds" % (SHEET, end) for end in ("diffuse", "normal", "properties")]
    names = ["LOD_%d|cwp_canal_kiel_locks|cwp_canal_kiel_locksShape" % i for i in range(3)]
    path = out / (NAME + ".mesh")
    pdxblender.export_shapes(path, [(n, i, [part.finish("locks%d" % i)], files, "standard") for i, (n, part) in enumerate(zip(names, parts))], PERCENT)
    root = pdxdata.parse(path.read_bytes())
    holder = root.child("object")
    old = pdxdata.parse((VANILLA / "canal_kiel.mesh").read_bytes()).child("object")
    text = (VANILLA / "canal_kiel.asset").read_text("utf-8-sig")
    blocks = {}
    for block in text.split("meshsettings = {")[1:]:
        blocks[block.split('"')[1]] = "\tmeshsettings = {" + block[:block.index("\n\t}")] + "\n\t}\n"
    settings = "".join(kit.SETTING.format(shape=n, texture=SHEET, shading=shader) for n in names)
    for level in range(3):
        for key in ("m_canal", "m_water", "m_flag"):
            shape = next(c for c in old.children if key in c.name)
            twin = copy.deepcopy(shape)
            twin.name = shape.name.replace("LOD_0", "LOD_%d" % level)
            twin.props = [(k, t, [level] if k == "lod" else v) for k, t, v in twin.props]
            holder.children.append(twin)
            settings += blocks[shape.name].replace("LOD_0", "LOD_%d" % level)
    path.write_bytes(pdxdata.serialise(root))
    levels = "".join("\t\tlod = { index = %d percent = %s }\n" % (i, v) for i, v in enumerate(PERCENT) if i)
    (out / "canal_kiel.asset").write_bytes((
        '# Cold War Project: generated by tools/3d/canal_kiel.py; replaces vanilla\'s file of this name\n\n'
        'pdxmesh = {\n\tname = "canal_kiel_mesh"\n\tfile = "%s.mesh"\n\n\tlod_percentages = {\n%s\t}\n%s}\n\n'
        'entity = {\n\tname = "canal_kiel_entity"\n\tpdxmesh = "canal_kiel_mesh"\n}\n' % (NAME, levels, settings)).encode("utf-8"))


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/canals"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = docks.paint()  # only for the places of its strips; docks.py saves the textures
    parts = [build(sheet, level) for level in range(3)]
    count = [sum(len(f) - 2 for f in p.faces) for p in parts]
    publish(out, parts)
    print("BUILT %s %s%s" % (NAME, count, "" if all(a <= b for a, b in zip(count, LIMIT)) else "  OVER BUDGET %s" % (LIMIT,)), flush=True)


if __name__ == "__main__":
    main()
