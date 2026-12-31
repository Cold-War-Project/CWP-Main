"""The Panama canal of the Cold War: double locks with mitre gates, towing locomotives, control house, a ship in the chamber.

    blender --background --factory-startup -t 2 --python-exit-code 1 --python tools/3d/canal_panama.py -- [OUT_DIR]

Writes cwp_canal_panama_01.mesh and cwp_canal_panama_under_construction_01.mesh, with .asset files that carry vanilla's
names, so that they take the place of vanilla's by path. The bed with its banks, the water and the collision shape
fit the terrain: they are copied from the installed game node by node, not one vertex moved. Only the buildings are
ours, on the port sheet cwp_port_01, which docks.py paints and saves. Measured on vanilla:
  - the canal runs along x, water at 0.15 for |y| < 1.07, banks from there to |y| 2.98, crest 0.26 to 0.37 at |y| 1.5
  - lock walls from x -5.42 to 5.42, wings out to 6.38 / 2.86, the middle wall to x 8.05
"""
import copy
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np

import docks
import kit
import pdxblender
import pdxdata
from docks import QUAY, hammerhead
from models.port_centre_europe import CONCRETE, PALE, customs_office, oil_tank
from models.port_centre_latin import palm, water_tower
from models.port_container import BOXES, car, container_ship, high_mast, yard_gantry
from models.port_docks import coaster, hipped, lane, lorry_1950, slab, strut

VANILLA = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Victoria 3\game\gfx\models\buildings\canals")
SHEET = docks.TEXTURE
WATER, FOOT = 0.15, -0.06
# Top of the walls along x: a little above the crest of vanilla's bank, with the ramps the locomotives climb.
TOP = ((-8.05, 0.26), (-5.60, 0.28), (-2.30, 0.28), (-1.80, 0.31), (1.45, 0.31), (1.90, 0.39), (4.95, 0.39), (5.60, 0.33), (8.05, 0.28))
FACE, BACK, HALF = 1.02, 1.42, 0.20  # chamber side and land side of the outer walls, half the middle wall
GATES = ((-4.75, 1), (-2.05, 1), (1.62, 1), (4.35, -1))  # x and the way the mitre points
SHIP = (-0.18, 0.61, 1.72)  # container ship: x, y, scale
STEAMER = (-3.42, -0.61, 1.75)
YARD = (-5.10, -3.05, -2.16)  # workshop terrace on the south bank: x0, x1, y of its far edge
STORES = (-4.45, -3.22, 2.10)  # the staff's terrace on the north bank
OFFICE = (1.92, 3.58, 2.16)  # the administration's terrace on the north bank


def top(x):
    return float(np.interp(x, *zip(*TOP)))


class Site(docks.Part):
    """docks.Part whose pieces, made for a quay at 0.08 and 1:1, can be lifted, turned and enlarged as a whole."""

    def __init__(self, sheet):
        super().__init__(sheet)
        self.spot = (0, 0, 0, 0, 1)

    def put(self, x=0, y=0, z=0, turn=0, scale=1):
        self.at()
        self.spot = (x, y, z, np.radians(turn), scale)
        return self

    def on(self, x, y, turn=0, scale=1):
        """Stand what follows on the wall: its local quay level comes to the top of the wall at x."""
        return self.put(x, y, top(x) - QUAY * scale, turn, scale)

    def face(self, points, uvs):
        first = len(self.verts)
        super().face(points, uvs)
        x, y, z, a, s = self.spot
        c, d = np.cos(a), np.sin(a)
        self.verts[first:] = [(x + s * (c * u - d * v), y + s * (d * u + c * v), z + s * w) for u, v, w in self.verts[first:]]


# Lock walls

def ribbon(p, a, b, strip, rows=(0, 1), lift=0.0):
    """Paving between two lines of points; a lies on the right of the way they run."""
    for (q, r), (s, t) in zip(zip(a, a[1:]), zip(b, b[1:])):
        up = lambda v: (v[0], v[1], v[2] + lift)
        p.panel([up(q), up(r), up(t), up(s)], strip, q[0] * 0.3, rows)


def curtain(p, line, strip, rows=(0, 1), foot=FOOT):
    """Upright wall below a line of points, seen with its start on the left."""
    for a, b in zip(line, line[1:]):
        p.panel([(a[0], a[1], foot), (b[0], b[1], foot), b, a], strip, a[0] * 0.3, rows)


def crossing(line, off):
    """The points of the outer wall, off from its chamber side; line is that side, wings included."""
    wing = off / (BACK - FACE)
    out = []
    for i, (x, y, z) in enumerate(line):
        if i in (0, 1):
            out.append((x + 0.32 * wing, y - (0.08 * wing if i else 0), z))
        elif i in (len(line) - 1, len(line) - 2):
            out.append((x - 0.32 * wing, y - (0.08 * wing if i == len(line) - 2 else 0), z))
        else:
            out.append((x + {2: 0.30, len(line) - 3: -0.30}.get(i, 0) * wing, y + off, z))
    return out


def outer_wall(p, level, side):
    inner = [(-6.38, 2.86, 0.25), (-6.38, 2.38, 0.25)] + [(x, FACE, z) for x, z in TOP[1:-1]] + [(6.38, 2.38, 0.25), (6.38, 2.86, 0.25)]
    lines = [crossing(inner, off) for off in (0, 0.04, 0.115, 0.17, 0.33, BACK - FACE)]
    if side < 0:  # the mirrored wall runs the other way, so that its faces still look outwards
        lines = [[(x, -y, z) for x, y, z in line[::-1]] for line in lines]
    curtain(p, lines[0], "quay" if level < 2 else "deck", (0, 1) if level < 2 else CONCRETE)
    curtain(p, lines[-1][::-1], "deck", CONCRETE)
    for a, b, strip, rows in ((0, 1, "deck", (0.30, 0.42)), (1, 2, "rail", (0, 1)), (2, 3, "deck", CONCRETE), (3, 4, "asphalt", (0, 1)), (4, 5, "deck", CONCRETE)):
        ribbon(p, lines[a], lines[b], strip, rows)
    curtain(p, (lines[-1][0], lines[0][0]), "deck", CONCRETE)  # the ends of the wings
    curtain(p, (lines[0][-1], lines[-1][-1]), "deck", CONCRETE)


def middle_wall(p, level):
    xs = [x for x, _ in TOP]
    xs = xs[:1] + [-7.75] + xs[1:-1] + [7.75] + xs[-1:]
    ends = (0.02,) + (HALF,) * (len(xs) - 2) + (0.02,)
    line = lambda s, k=1.0: [(x, s * min(e, HALF * k), top(x)) for x, e in zip(xs, ends)]
    curtain(p, line(-1), "quay" if level < 2 else "deck", (0, 1) if level < 2 else CONCRETE)
    curtain(p, line(1)[::-1], "quay" if level < 2 else "deck", (0, 1) if level < 2 else CONCRETE)
    for i, s in ((0, 1), (-1, -1)):
        a = (xs[i], s * 0.02, top(xs[i]))
        curtain(p, (a, (a[0], -a[1], a[2])), "deck", CONCRETE)
    for a, b, strip, rows in ((-1.0, -0.88, "deck", (0.3, 0.42)), (-0.88, -0.52, "rail", (0, 1)), (-0.52, 0.52, "deck", CONCRETE), (0.52, 0.88, "rail", (0, 1)), (0.88, 1.0, "deck", (0.3, 0.42))):
        one, two = ([(x, min(max(k * HALF, -e), e), top(x)) for x, e in zip(xs, ends)] for k in (a, b))
        ribbon(p, one, two, strip, rows)


def gate(p, level, x, way, y0, y1):
    """A pair of mitre leaves: riveted steel, a walkway with rails on top, their machinery in the walls."""
    p.put()
    z, mid = top(x) - 0.012, (y0 + y1) / 2
    tip = x + way * 0.13
    for y, s in ((y0, 1), (y1, -1)):
        a, b = np.array((x, y)), np.array((tip, mid))
        along = (b - a) / np.linalg.norm(b - a)
        n = np.array((-along[1], along[0])) * 0.022
        b = b + along * 0.010  # the leaves lap over each other, or a slit stays between them
        for q, r in ((a - n, b - n), (b + n, a + n)):
            p.panel([(*q, FOOT), (*r, FOOT), (*r, z), (*q, z)], "plates" if level < 2 else "steel", 0.1)
        p.panel([(*(a - n), z), (*(b - n), z), (*(b + n), z), (*(a + n), z)], "steel")
        if level < 2:
            for m in (-n, n):
                for h in ((0.030, 0.016) if level == 0 else (0.030,)):
                    strut(p, (*(a + m), z + h), (*(b + m), z + h), 0.006, "ochre")
                if level == 0:
                    for t in (0.08, 0.36, 0.64, 0.94):
                        q = a + (b - a) * t + m
                        strut(p, (*q, z), (*q, z + 0.031), 0.006, "ochre")
            for k in (0.055, 0.105):  # walings show above the water
                for m in (-n * 1.25, n * 1.25):
                    if z - k > WATER + 0.02:
                        strut(p, (*(a + m), z - k), (*(b + m), z - k), 0.014, "stained")


def mule(p, level, x, y, rope=None):
    """Electric towing locomotive: low silver body, a glazed cab at both ends, winches between them."""
    p.on(x, y)
    slab(p, -0.088, -0.029, 0.088, 0.029, QUAY + 0.006, QUAY + 0.040, "stained", "box_grey")
    if level == 2:
        return p.put()
    for s in (-1, 1):
        a, b = sorted((s * 0.045, s * 0.084))
        slab(p, a, -0.026, b, 0.026, QUAY + 0.040, QUAY + 0.078, "cab" if level == 0 else "house", "ochre")
    slab(p, -0.026, -0.018, 0.026, 0.018, QUAY + 0.040, QUAY + 0.060, "box_green", sides="fb")
    if rope:
        p.put()
        strut(p, (x, y, top(x) + 0.055), rope, 0.006, "dark")
    p.put()


# What stands on the walls

def control_house(p, level, x0=2.05, x1=3.45):
    """The control house on the middle wall: two long storeys, the glazed control room across the top, a stair tower."""
    p.put()
    z, w, floor = top(2.7), 0.098, 0.105
    for k in range(2):
        a, b = z + k * floor, z + (k + 1) * floor
        slab(p, x0 + k * 0.10, -w, x1 - k * 0.10, w, a, b, "render" if level < 2 else "house", "stained", offset=(2 + 3 * k) / 24)
        if level < 2:
            slab(p, x0 + k * 0.10 - 0.014, -w - 0.012, x1 - k * 0.10 + 0.014, w + 0.012, b - 0.003, b + 0.007, "house", "deck", PALE)
    z += 2 * floor + 0.007
    a, b = x0 + 0.30, x1 - 0.42
    slab(p, a, -w - 0.022, b, w + 0.022, z, z + 0.020, "house", "", PALE)
    slab(p, a + 0.005, -w - 0.018, b - 0.005, w + 0.018, z + 0.020, z + 0.074, "cab" if level < 2 else "glass", "")
    hipped(p, a - 0.016, -w - 0.034, b + 0.016, w + 0.034, z + 0.074, z + 0.150, "roof")
    if level < 2:
        p.panel([(a - 0.022, w + 0.036, z + 0.074), (b + 0.022, w + 0.036, z + 0.074), (b + 0.022, -w - 0.036, z + 0.074), (a - 0.022, -w - 0.036, z + 0.074)], "stained")
        strut(p, (a + 0.10, 0, z + 0.10), (a + 0.10, 0, z + 0.30), 0.011, "steel", 0.006)
        strut(p, (a + 0.10, -0.045, z + 0.24), (a + 0.10, 0.045, z + 0.24), 0.007, "steel")
    slab(p, x1 - 0.36, -0.062, x1 - 0.25, 0.062, z - 0.007, z + 0.175, "render" if level < 2 else "house", "deck", (0.15, 0.78), offset=0.0)


def terrace(p, x0, x1, y, side):
    """Level ground carried out over the bank on retaining walls, at the height of the lock wall."""
    p.put()
    z = max(top(x0 + 0.02), top(x1 - 0.02))
    a, b = sorted((side * (BACK - 0.02), y))
    slab(p, x0, a, x1, b, FOOT, z, "stained", "", rows=(0, 1))
    lane(p, x0, a, x1, b, z, "deck", CONCRETE)
    return z


def workshops(p, level):
    """South bank: repair shop, fuel tanks and the crane that lifts out the leaves of the gates."""
    x0, x1, y = YARD
    z = terrace(p, x0, x1, y, -1)
    p.put(0, 0, z - QUAY)
    if level < 2:
        p.gable(x0 + 0.06, -2.10, x0 + 0.34, -1.52, QUAY, QUAY + 0.125, QUAY + 0.185, "shed", "roof_grey")
        p.gable(x0 + 0.37, -2.10, x0 + 0.65, -1.52, QUAY, QUAY + 0.125, QUAY + 0.185, "shed", "roof_grey")
    else:
        slab(p, x0 + 0.06, -2.10, x0 + 0.65, -1.52, QUAY, QUAY + 0.15, "shed", "roof_grey")
    for x in (x1 - 0.14, x1 - 0.38):
        oil_tank(p, level, x, -1.98, 0.095, 0.13)
    p.put(-4.05, -1.72, z - QUAY * 1.5, 90, 1.5)
    yard_gantry(p, level, -0.24, 0.24, 0, "ochre", 0.45, 0.10, None)
    p.put(0, 0, z - QUAY)
    if level < 2:  # a spare leaf on trestles below the crane
        slab(p, -4.32, -1.79, -3.80, -1.65, QUAY + 0.02, QUAY + 0.055, "plates")
        slab(p, -3.52, -1.60, -3.38, -1.53, QUAY, QUAY + 0.05, "box_red")
    p.put()


def administration(p, level):
    """North bank: the canal company's offices above a forecourt with cars and palms."""
    x0, x1, y = OFFICE
    z = terrace(p, x0, x1, y, 1)
    p.put(2.75, 1.93, z - QUAY * 1.15, 0, 1.15)
    customs_office(p, level, -0.46, -0.10, 0.46, 0.13)
    p.put(0, 0, z - QUAY)
    for x in (x0 + 0.10, x0 + 0.36, x1 - 0.36, x1 - 0.12):
        palm(p, level, x, 1.60, 0.19, 0.085)
        p.put(0, 0, z - QUAY)
    if level == 0:
        for k in range(5):
            car(p, 2.45 + k * 0.10, 1.56, BOXES[k])
    p.put()


def stores(p, level):
    """North bank, lower end: two stores and the water tower of the lock staff."""
    x0, x1, y = STORES
    z = terrace(p, x0, x1, y, 1)
    p.put(0, 0, z - QUAY)
    for x in (x0 + 0.08, x0 + 0.44):
        if level < 2:
            p.gable(x, 1.56, x + 0.30, 1.98, QUAY, QUAY + 0.095, QUAY + 0.150, "render", "roof")
        else:
            slab(p, x, 1.56, x + 0.30, 1.98, QUAY, QUAY + 0.12, "house", "roof")
    p.put(0, 0, z - QUAY)
    water_tower(p, level, x1 - 0.20, 1.86, 0.34, 0.085)
    p.put(0, 0, z - QUAY)
    for x in (x0 + 0.41, x1 - 0.10):
        palm(p, level, x, 1.52, 0.17, 0.080)
        p.put(0, 0, z - QUAY)
    p.put()


def lights(p, level):
    if level == 2:  # only the shafts, which mark the line of the walls from afar
        for x, y in ((x, y) for x in (-5.0, -1.3, 1.35, 5.2) for y in (-BACK + 0.045, 0, BACK - 0.045)):
            p.put()
            strut(p, (x, y, top(x)), (x, y, top(x) + 0.44), 0.020, "steel")
        return
    for x in (-5.0, -3.35, -1.30, 0.15, 1.35, 4.25, 5.2):
        for y in (-BACK + 0.045, BACK - 0.045):
            p.on(x, y)
            high_mast(p, level, 0, 0, 0.44)
    for x in (-7.2, -5.6, -3.9, -2.55, -1.1, 0.6, 4.6, 6.2, 7.4):
        p.on(x, 0)
        high_mast(p, level, 0, 0, 0.40)
    p.put()


def huts(p, level):
    """Machinery houses beside the gates, on the middle wall and on the outer walls."""
    for x, _ in GATES:
        p.on(x + 0.22, 0)
        slab(p, -0.07, -0.050, 0.07, 0.050, QUAY - 0.01, QUAY + 0.070, "render" if level < 2 else "house", "box_grey", (0.15, 0.78) if level else (0, 1))
        if level < 2:
            slab(p, -0.08, -0.060, 0.08, 0.060, QUAY + 0.068, QUAY + 0.078, "hull_red", "stained", (0.43, 0.58))
    p.put()


def ships(p, level):
    """A container ship in the northern chamber between its locomotives, an old steamer in the southern one."""
    x, y, s = SHIP
    p.put(x, y, WATER, 90, s)
    container_ship(p, level, 0, 0, np.random.default_rng(7))
    rail = FACE + 0.0775
    for k in (-1.02, 0.98):
        for wall, edge in ((rail, 0.15), (HALF * 0.70, -0.15)):
            mule(p, level, x + k * 1.18, wall, (x + k * 0.92, y + edge, WATER + 0.24) if level < 2 else None)
    x, y, s = STEAMER
    p.put(x, y, WATER, -90, s)
    coaster(p, level, 0, 0)
    for k in (-1, 1):
        for wall, edge in ((-rail, -0.11), (-HALF * 0.70, 0.11)):
            mule(p, level, x + k * 0.86, wall, (x + k * 0.60, y + edge, WATER + 0.20) if level < 2 else None)
    for x, y in ((4.75, rail), (-6.4, HALF * 0.7), (5.6, -HALF * 0.7), (0.9, -rail)):
        mule(p, level, x, y)


def traffic(p, level):
    if level == 0:
        for x, y, turn, strip in ((-2.9, 1.27, 90, "box_green"), (0.7, 1.27, 90, "box_blue"), (-0.9, -1.27, -90, "box_red"), (3.0, -1.27, -90, "box_ochre")):
            p.on(x, y, turn)
            lorry_1950(p, level, 0, 0, 0, strip, "tilt")
    p.put()


def building_site(p, level):
    """Steel scaffolding in the chambers and along the walls, two tower cranes; no ships and no water yet."""
    thick = (0.010, 0.012, 0.022)[level]
    rows = ((-1.5, 1.3, 0.92), (-4.4, -2.4, -0.92), (2.1, 4.0, -0.92), (-4.4, -3.0, 0.30), (-0.8, 1.2, -0.30))
    for x0, x1, y in rows:
        n = (int((x1 - x0) / 0.2), int((x1 - x0) / 0.28), 3)[level]
        for d in (-0.06, 0.06) if level < 2 else (0,):
            for k in range(n + 1):
                x = x0 + (x1 - x0) * k / n
                strut(p, (x, y + d, 0.0), (x, y + d, 0.56), thick, "stained")
            for z in (0.18, 0.34, 0.50):
                strut(p, (x0 - 0.03, y + d, z + 0.03), (x1 + 0.03, y + d, z + 0.03), thick, "ochre")
        for z in (0.18, 0.34, 0.50) if level < 2 else (0.34,):  # planks, seen from above and below
            slab(p, x0, y - 0.055, x1, y + 0.055, z, z + 0.008, "timber")
            p.panel([(x0, y + 0.055, z), (x1, y + 0.055, z), (x1, y - 0.055, z), (x0, y - 0.055, z)], "timber")
    for x, y, turn in ((0.2, 1.24, 35), (-1.6, -1.24, 200)):
        p.on(x, y, 0, 1.25)
        hammerhead(p, level, 0, 0, turn, 0.62)
    p.put()


def build(sheet, level, site=False):
    p = Site(sheet)
    for side in (1, -1):
        outer_wall(p, level, side)
    middle_wall(p, level)
    for i, (x, way) in enumerate(GATES):
        for j, (y0, y1) in enumerate(((HALF, FACE), (-FACE, -HALF))):
            if not site or (i + j) % 2:
                gate(p, level, x, way, y0, y1)
    control_house(p, level)
    huts(p, level)
    workshops(p, level)
    administration(p, level)
    stores(p, level)
    lights(p, level)
    traffic(p, level)
    building_site(p, level) if site else ships(p, level)
    return p


# Files

def publish(folder, ours, theirs, lods):
    """Our buildings beside vanilla's own bed, water and collision; vanilla's .asset with our shape in the place of its buildings."""
    source = pdxdata.parse((VANILLA / (theirs + ".mesh")).read_bytes())
    held = next(c for c in source.children if c.name == "object")
    percent = held.get("lodperc")
    shape = lambda level: "%s_LOD_%d_meshShape" % (ours, level)
    files = ["%s_%s.dds" % (SHEET, end) for end in ("diffuse", "normal", "properties")]
    path = folder / (ours + ".mesh")
    pdxblender.export_shapes(path, [(shape(i), i, [part.finish("m%d" % i)], files, "standard") for i, part in enumerate(lods)], percent)
    made = pdxdata.parse(path.read_bytes())
    holder = next(c for c in made.children if c.name == "object")
    for node in held.children:
        if "buildings" not in node.name and "scaffolding" not in node.name:
            holder.children.append(copy.deepcopy(node))
    holder.children.sort(key=lambda c: c.get("lod")[0])
    path.write_bytes(pdxdata.serialise(made))

    text = (VANILLA / (theirs + ".asset")).read_text("utf-8-sig").replace("\r\n", "\n")
    text = re.sub(r'\n\tmeshsettings = \{\n\t\tname = "[^"]*(?:buildings|scaffolding)[^"]*".*?\n\t\}\n', "", text, flags=re.S)
    shading = docks.FIXED.replace(' "EMISSIVE_NIGHT_RANDOM" "SOL_VISUALS" "HUB_BUILDING"', "")
    blocks = "".join(kit.SETTING.format(shape=shape(i), texture=SHEET, shading=shading) for i in range(len(lods)))
    text = text.replace('file = "%s.mesh"' % theirs, 'file = "%s.mesh"' % ours).replace("\n}\n", blocks + "}\n", 1)
    (folder / (theirs + ".asset")).write_text("# Cold War Project: generated by tools/3d/canal_panama.py\n\n" + text, "utf-8", newline="\n")


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/buildings/canals"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = docks.paint()
    for site, middle in ((False, ""), (True, "under_construction_")):
        publish(out, "cwp_canal_panama_%s01" % middle, "canal_panamacanal_%s01" % middle, [build(sheet, i, site) for i in range(3)])


if __name__ == "__main__":
    main()
