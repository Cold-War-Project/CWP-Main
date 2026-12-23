"""The ten loading screens as scenes for loading_screen.py.

Each scene sets the mood, places models and returns the camera as (eye, target, lens). Apart from the port,
scenes are in metres; the scales below undo the different sizes the map models are drawn at. No people, no
real insignia and no particular real place are shown.
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

from loading_screen import MOOD, add_haze, model, nodes_of, plain, put, sheet_of, water

PORT = 2.95  # a container on the port's quay against one on the merchant ship
CITY, HOUSE, AIRPORT, PLANE, CAR, LORRY, ARTIC, TRAIN, SHIP = 107, 23, 128, 13.1, 4.3, 5.5, 6.6, 13.5, 26
FACTORIES = [("cwp_factory_light_01", "cwp_factory_01"), ("cwp_factory_sawtooth_01", "cwp_factory_01"),
             ("cwp_factory_chemical_01", "cwp_factory_02"), ("cwp_factory_vehicle_01", "cwp_factory_01")]
FLATS = [(n, "cwp_flats_01") for n in ("cwp_flats_slab_01", "cwp_flats_slab_02", "cwp_flats_tower_01")]
OFFICES = [(n, "cwp_offices_01") for n in ("cwp_office_slab_01", "cwp_office_campus_01", "cwp_centre_01")]

DAY = dict(haze=(0.50, 0.62, 0.74), sun=(0.55, -0.55, 0.62), sun_colour=(1.0, 0.90, 0.74), sun_power=4.2, exposure=0.1, lamps=0.0,
           sky=[(0.0, (0.62, 0.74, 0.84)), (0.10, (0.45, 0.62, 0.80)), (0.25, (0.20, 0.40, 0.68)), (0.5, (0.09, 0.24, 0.52)), (1.0, (0.05, 0.15, 0.40))],
           clouds=[(0.44, (0.95, 0.93, 0.90)), (0.60, (0.90, 0.88, 0.86)), (0.75, (0.50, 0.54, 0.62))], near=150, far=2200)
NIGHT = dict(haze=(0.030, 0.050, 0.075), sun=(-0.4, 0.5, 0.6), sun_colour=(0.55, 0.70, 1.0), sun_power=0.22, exposure=1.2, lamps=2.2,
             sky=[(0.0, (0.085, 0.105, 0.125)), (0.10, (0.040, 0.070, 0.105)), (0.30, (0.012, 0.028, 0.060)), (0.6, (0.006, 0.014, 0.035)), (1.0, (0.003, 0.008, 0.022))],
             clouds=[(0.44, (0.060, 0.075, 0.095)), (0.60, (0.035, 0.050, 0.075)), (0.75, (0.015, 0.022, 0.040))], near=120, far=1400)


# Simple shapes the models do not cover

def add(name, mesh, at=(0, 0, 0), turn=0.0, scale=(1, 1, 1)):
    obj = bpy.data.objects.new(name, mesh)
    obj.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Diagonal((*scale, 1))
    bpy.context.scene.collection.objects.link(obj)
    return obj


def shape(name, verts, faces, mat, smooth=False):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in verts], [], faces)
    mesh.materials.append(mat)
    if smooth:
        mesh.shade_smooth()
    return mesh


def box(mat, x0, y0, z0, x1, y1, z1, turn=0.0, at=(0, 0, 0)):
    v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return add("box", shape("box", v, f, mat), at, turn)


def lathe(mat, rows, sides=16, at=(0, 0, 0), smooth=True):
    """A turned shape from (radius, height) rows."""
    v = [(r * math.cos(2 * math.pi * k / sides), r * math.sin(2 * math.pi * k / sides), z) for r, z in rows for k in range(sides)]
    f = [(j * sides + k, j * sides + (k + 1) % sides, (j + 1) * sides + (k + 1) % sides, (j + 1) * sides + k) for j in range(len(rows) - 1) for k in range(sides)]
    return add("lathe", shape("lathe", v, f, mat, smooth), at)


def rod(mat, a, b, width):
    a, b = Vector(a), Vector(b)
    along = (b - a).normalized()
    side = along.cross((0, 0, 1) if abs(along.z) < 0.9 else (1, 0, 0)).normalized() * width / 2
    up = along.cross(side).normalized() * width / 2
    v = [p + s * side + u * up for p in (a, b) for s, u in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return add("rod", shape("rod", v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)], mat))


def ball(name, mat, detail=3, rough=0.0, grain=1.5, seed=0):
    """A sphere of radius 1, made lumpy by rough."""
    import bmesh
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1)
    for v in bm.verts:
        if rough:
            q = v.co * grain + Vector((seed * 7.3, seed * 3.1, 0))
            v.co *= 1 + rough * (noise.noise(q) + 0.55 * noise.noise(q * 2.3) + 0.3 * noise.noise(q * 5.1))
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    if rough:
        mesh.shade_smooth()
    return mesh


def hazed(name, colour, rough=0.9, far=None, most=0.93):
    mat = plain(name, colour, rough)
    add_haze(mat, None, far, most)
    return mat


def glowing(name, colour, power):
    mat = plain(name, colour)
    shader = next(n for n in nodes_of(mat)[0] if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Emission Color"].default_value = (*colour, 1)
    shader.inputs["Emission Strength"].default_value = power
    return mat


def light(at, colour, power, size=0.5):
    lamp = bpy.data.lights.new("lamp", "POINT")
    lamp.color, lamp.energy, lamp.shadow_soft_size = colour, power, size
    obj = bpy.data.objects.new("lamp", lamp)
    obj.location = at
    bpy.context.scene.collection.objects.link(obj)


def beam(at, to, colour, power, angle, blend=0.4):
    lamp = bpy.data.lights.new("beam", "SPOT")
    lamp.color, lamp.energy, lamp.spot_size, lamp.spot_blend = colour, power, math.radians(angle), blend
    obj = bpy.data.objects.new("beam", lamp)
    obj.location = at
    obj.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(obj)


def ground(mat, half=(3000, 3000), centre=(0, 0), z=0.0, cuts=0, height=None):
    sheet_of("ground", half, z, mat, cuts, height, centre)


def hills(mat, y, high, span=5000, deep=900, seed=0.0):
    def ridge(a, b):
        rise = max(0, 1 - abs(b - y) / deep)
        return high * rise * (0.55 + 0.9 * noise.noise((a / 900 + seed, b / 900, seed)) + 0.35 * noise.noise((a / 260, b / 260, seed)) + 0.12 * noise.noise((a / 80, b / 80, seed)))
    sheet_of("hills", (span, deep), -2, mat, 140, ridge, (0, y))


def conifers(places, rng, snow=0.0, low=9, high=17):
    green = hazed("needles", (0.025, 0.060, 0.035) if not snow else (0.10 + snow * 0.3, 0.15 + snow * 0.3, 0.15 + snow * 0.34))
    dark = hazed("needles below", (0.018, 0.045, 0.028))
    kinds = []
    for k in range(4):
        verts, faces, below = [], [], []
        for tier in range(5):
            z, r = 0.10 + tier * 0.17, 0.21 * (1 - tier * 0.17)
            start = len(verts)
            verts += [(r * (1 + rng.uniform(-0.25, 0.25)) * math.cos(a * math.pi / 5), r * (1 + rng.uniform(-0.25, 0.25)) * math.sin(a * math.pi / 5), z + rng.uniform(-0.03, 0.02)) for a in range(10)]
            verts += [(0, 0, z + 0.28), (0, 0, z + 0.06)]
            faces += [(start + a, start + (a + 1) % 10, start + 10) for a in range(10)]
            below += [(start + (a + 1) % 10, start + a, start + 11) for a in range(10)]
        mesh = shape("conifer", verts, faces + below, green)
        mesh.materials.append(dark)
        for i, poly in enumerate(mesh.polygons):
            poly.material_index = int(i >= len(faces) or i % 5 == 0)
        kinds.append(mesh)
    for x, y, z in places:
        size = rng.uniform(low, high)
        add("conifer", kinds[int(rng.integers(4))], (x, y, z), rng.uniform(0, 360), (size, size, size))


def trees(places, rng, colour=(0.085, 0.15, 0.035), low=1.7, high=2.6):
    leaf = [ball("leaf", hazed("leaves %d" % i, tuple(c * f for c in colour)), 4, 0.75, 3.2, i) for i, f in enumerate((0.8, 1.0, 1.35))]
    bark = hazed("bark", (0.07, 0.05, 0.035))
    for x, y in places:
        size = rng.uniform(low, high)
        rod(bark, (x, y, 0), (x, y, size * 1.5), 0.35)
        for _ in range(6):
            s = size * rng.uniform(0.40, 0.62)
            add("leaf", leaf[int(rng.integers(3))], (x + rng.uniform(-1, 1) * size * 0.5, y + rng.uniform(-1, 1) * size * 0.5, size * rng.uniform(1.4, 2.3)), rng.uniform(0, 360), (s, s, s))


def smoke(at, drift, count, start, grow, mat, rng):
    puffs = [ball("puff", mat, 4, 0.55, 1.6, s) for s in range(4)]
    for k in range(count):
        t = k / count
        s = start + grow * t
        p = Vector(at) + Vector(drift) * t + Vector(rng.normal(0, s * 0.35, 3))
        add("puff", puffs[k % 4], p, rng.uniform(0, 360), (s, s, s * 0.85))


def stacks(name, texture, x, y, z, turn, scale):
    """Tops of a model's chimneys, highest first, where smoke may start."""
    points = np.array([v.co for _, mesh in model(name, texture) for v in mesh.vertices])
    tall = points[points[:, 2] > 0.55 * points[:, 2].max()]
    tops = []
    for p in tall[np.argsort(-tall[:, 2])]:
        near = tall[np.hypot(*(tall[:, :2] - p[:2]).T) < 0.16]
        if np.ptp(near[:, 0]) < 0.17 and np.ptp(near[:, 1]) < 0.17 and all(math.hypot(*(p[:2] - q[:2])) > 0.16 for q in tops):
            tops.append(np.array([*((near[:, :2].min(0) + near[:, :2].max(0)) / 2), p[2]]))
    a = math.radians(turn)
    return [(x + scale * (u * math.cos(a) - v * math.sin(a)), y + scale * (u * math.sin(a) + v * math.cos(a)), z + scale * w) for u, v, w in tops]


def town(rng, kinds, xs, ys, scale, turns=(0, 90, 180), jitter=6):
    for y in ys:
        for x in xs:
            name, texture = kinds[int(rng.integers(len(kinds)))]
            put(name, texture, x + rng.uniform(-jitter, jitter), y + rng.uniform(-jitter, jitter), 0, float(rng.choice(turns)), scale)


SALOONS = ("cwp_car_saloon_01", "cwp_car_saloon_02", "cwp_car_saloon_03")


def headlamps(x, y, turn, long=2.2, power=60, on=True, tails=True):
    """Lamps for a road vehicle facing -y before its turn."""
    white, red = glowing("headlamp", (1.0, 0.86, 0.62), 14), glowing("tail lamp", (1.0, 0.05, 0.02), 6)
    a = math.radians(turn)
    for side in (-0.6, 0.6):
        for end, mat in ((-long - 0.04, white), (long + 0.04, red)):
            px, py = x + side * math.cos(a) - end * math.sin(a), y + side * math.sin(a) + end * math.cos(a)
            add("lamp", ball("lamp", mat, 2), (px, py, 0.65), 0, (0.13, 0.13, 0.13))
    d = Vector((math.sin(a), -math.cos(a), 0))
    beam(Vector((x, y, 0.8)) + d * (long + 0.2), Vector((x, y, 0)) + d * 22, (1.0, 0.86, 0.62), power * 40, 60)


def container_port():
    water()
    rng = np.random.default_rng(1968)
    stone = plain("stone", (0.17, 0.155, 0.135))
    add_haze(stone, 14, 75)
    sheet_of("land", (150, 60), 0.26, stone, centre=(0, 59.9))
    sheet_of("quay wall", (150, 0.02), 0.255, stone, centre=(0, -0.08))
    hill = plain("hill", (0.10, 0.12, 0.10))
    add_haze(hill, 20, 105, 0.90)

    def ridge(x, y):
        return max(0, (y - 38) * 0.17) * (1 + 0.55 * math.sin(x * 0.055 + 1) + 0.3 * math.sin(x * 0.14 + y * 0.05) + 0.1 * math.sin(x * 0.4))

    sheet_of("hills", (190, 45), 0.2, hill, 110, ridge, (0, 82))

    # Quays: the container pier in front with a ship on each side, older piers behind it
    put("cwp_port_container_01", "cwp_port_01", 0, 0, 0, 0, PORT, pick=0)
    put("cwp_ship_container_01", "cwp_ship_01", 1.52, -4.6)
    put("cwp_port_docks_01", "cwp_port_01", -6.6, 0, 0, 0, PORT, pick=0)
    put("cwp_ship_freighter_01", "cwp_ship_01", -4.95, -4.2)
    put("cwp_port_shipyard_01", "cwp_port_01", -13.5, 0, 0, 0, PORT)
    put("cwp_port_docks_01", "cwp_port_01", 15.5, 0, 0, 0, PORT, pick=0)
    put("cwp_ship_tanker_01", "cwp_ship_01", -13.0, -13.5, 0, 62)
    put("cwp_ship_freighter_01", "cwp_ship_01", 12.6, -4.6)

    # The town: works by the water, flats behind, offices in the middle
    works = [("cwp_factory_light_01", "cwp_factory_01"), ("cwp_factory_sawtooth_01", "cwp_factory_01"), ("cwp_factory_chemical_01", "cwp_factory_02"), ("cwp_factory_vehicle_01", "cwp_factory_01")]
    homes = [("cwp_flats_slab_01", "cwp_flats_01"), ("cwp_flats_slab_02", "cwp_flats_01"), ("cwp_flats_tower_01", "cwp_flats_01")]
    offices = [("cwp_office_slab_01", "cwp_offices_01"), ("cwp_office_campus_01", "cwp_offices_01"), ("cwp_centre_01", "cwp_offices_01")]
    for row, (y, step) in enumerate(((3.6, 5.6), (8.6, 4.6), (13.0, 4.4), (17.8, 4.4), (23.0, 4.6), (29.0, 5.0))):
        for k in range(-9, 12):
            x = k * step + rng.uniform(-0.5, 0.5) + (row % 2) * step / 2
            middle = abs(x + 7) < 9
            kind = works if row == 0 else offices if middle and row > 1 else homes
            name, texture = kind[int(rng.integers(len(kind)))]
            put(name, texture, x, y + rng.uniform(-0.3, 0.3), 0.26, float(rng.choice([0, 90, 180])) if kind is not homes else float(rng.choice([0, 12, -12, 90])), 2.4)
    put("cwp_centre_tower_01", "cwp_offices_01", -9.5, 15.5, 0.26, 0, 2.4)

    put("cwp_port_fishing_01", "cwp_port_01", 5.4, -1.4, 0, 24, PORT, pick=1)  # trawlers heading out

    return (7.7, -13.9, 1.85), (-0.55, 0.2, 1.38), 34


def airport():
    MOOD.update(DAY, haze=(0.72, 0.58, 0.48), sun=(0.75, -0.30, 0.30), sun_colour=(1.0, 0.74, 0.46), sun_power=5.0, exposure=0.35, lamps=0.4,
                sky=[(0.0, (0.95, 0.66, 0.42)), (0.08, (0.82, 0.68, 0.56)), (0.20, (0.40, 0.54, 0.68)), (0.45, (0.14, 0.30, 0.52)), (1.0, (0.06, 0.16, 0.36))],
                clouds=[(0.44, (1.0, 0.78, 0.58)), (0.60, (0.85, 0.66, 0.58)), (0.75, (0.42, 0.42, 0.52))], near=120, far=1900)
    rng = np.random.default_rng(1959)
    ground(hazed("grass", (0.115, 0.125, 0.050)))
    slab = hazed("concrete", (0.36, 0.34, 0.31), 0.55)
    ground(slab, (190, 62), (20, 20), 0.02)
    seam, paint = hazed("seam", (0.20, 0.19, 0.175)), hazed("yellow", (0.75, 0.50, 0.08))
    for k in range(-24, 34):
        box(seam, k * 7.5 - 0.06, -42, 0.03, k * 7.5 + 0.06, 82, 0.035)
    for k in range(-5, 11):
        box(seam, -170, k * 7.5 - 0.06, 0.03, 210, k * 7.5 + 0.06, 0.035)
    box(paint, -170, -11.2, 0.04, 210, -10.8, 0.045)
    box(paint, 1.8, -11, 0.04, 2.2, 82, 0.045)
    put("cwp_airport_01", "cwp_airport_01", 25, 208, 0, 0, AIRPORT)
    metal, tyre = hazed("undercarriage", (0.45, 0.45, 0.45), 0.4), hazed("tyre", (0.025, 0.025, 0.025))
    for name, x, y, turn, z, legs in (("cwp_airliner_jet_01", -6, 10, -48, 4.1, ((0, -13), (-3.2, 2.5), (3.2, 2.5))), ("cwp_airliner_prop_01", 47, 42, -62, 3.4, ((0, -10), (-4.4, 0), (4.4, 0)))):
        put(name, "cwp_airliner_01", x, y, z, turn, PLANE)  # the map model flies, so it gets wheels here
        a = math.radians(turn)
        for u, v in legs:
            px, py = x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)
            rod(metal, (px, py, 0.5), (px, py, z - 0.4), 0.28)
            for w in (-0.42, 0.42):
                hub = Vector((px + w * math.cos(a), py + w * math.sin(a), 0.58))
                add("wheel", ball("wheel", tyre, 2), hub, turn, (0.17, 0.56, 0.56))
    put("cwp_truck_lorry_01", "cwp_vehicle_01", 24, 6, 0.03, 60, LORRY)
    put("cwp_car_saloon_02", "cwp_vehicle_01", 31, -4, 0.03, 100, CAR)
    town(rng, FLATS + OFFICES, range(-700, 900, 120), (620, 760, 900), CITY)
    hills(hazed("hill", (0.12, 0.15, 0.10)), 2300, 330, seed=2.0)
    return (-33, -27, 3.6), (3, 14, 6.4), 31


def suburb():
    MOOD.update(DAY, exposure=0.45, sun=(-0.75, -0.55, 0.62))
    rng = np.random.default_rng(1955)
    ground(hazed("grass", (0.10, 0.19, 0.045)))
    tar, kerb = hazed("asphalt", (0.095, 0.095, 0.10), 0.8), hazed("pavement", (0.40, 0.38, 0.35))
    box(kerb, -8, -80, 0, 8, 700, 0.12)
    box(tar, -5, -80, 0.13, 5, 700, 0.16)
    white = hazed("line", (0.7, 0.7, 0.68))
    for k in range(-8, 60):
        box(white, -0.1, k * 9, 0.17, 0.1, k * 9 + 4, 0.18)
    kinds = [("cwp_houses_close_01", "cwp_houses_01"), ("cwp_houses_garden_01", "cwp_houses_01"), ("cwp_houses_terrace_01", "cwp_houses_01")]
    for column in range(-7, 8):
        if column == 0:
            continue
        for row in range(-1, 16):
            name, texture = kinds[int(rng.choice([0, 0, 1, 2]))]
            put(name, texture, column * 23 - math.copysign(3.0, column), row * 23.5 + 5, 0.0, 90 if column > 0 else -90, HOUSE)
    trees([(s * 9.6 + rng.uniform(-0.4, 0.4), y + rng.uniform(-2, 2)) for s in (-1, 1) for y in range(8, 330, 15)], rng)
    trees([(rng.choice([-1, 1]) * rng.uniform(12, 170), rng.uniform(20, 480)) for _ in range(150)], rng)
    for x, y, turn, name in ((3.9, 9, 180, 0), (-3.9, 21, 0, 1), (3.9, 42, 180, 2), (-1.8, 58, 0, 0), (3.9, 74, 180, 1), (-3.9, 88, 0, 2), (1.8, 110, 180, 0), (-3.9, 130, 0, 1)):
        put(SALOONS[name], "cwp_vehicle_01", x, y, 0.16, turn, CAR)
    put("cwp_truck_lorry_01", "cwp_vehicle_01", 1.9, 26, 0.16, 180, LORRY)
    post = hazed("post", (0.20, 0.15, 0.11))
    for y in range(-8, 330, 30):
        rod(post, (-7.4, y, 0), (-7.4, y, 8.6), 0.26)
        rod(post, (-8.6, y, 7.9), (-6.2, y, 7.9), 0.16)
        for x in (-8.4, -6.4):
            for k in range(6):
                a, b = k / 6, (k + 1) / 6
                rod(post, (x, y + 30 * a, 8.0 - 3.2 * a * (1 - a)), (x, y + 30 * b, 8.0 - 3.2 * b * (1 - b)), 0.045)
    town(rng, FLATS + OFFICES, range(-420, 500, 110), (820, 950, 1080), CITY)
    hills(hazed("hill", (0.12, 0.17, 0.10)), 2400, 260, seed=5.0)
    return (5.5, -27, 11.5), (-0.6, 30, 3.6), 30


def wall():
    MOOD.update(NIGHT, lamps=1.6, exposure=1.35)
    rng = np.random.default_rng(1961)
    ground(hazed("street", (0.055, 0.055, 0.060), 0.28))
    stone, pipe, sand = hazed("wall", (0.44, 0.43, 0.41)), hazed("pipe", (0.36, 0.36, 0.35)), hazed("sand", (0.30, 0.26, 0.19))
    ground(sand, (700, 19), (0, 40), 0.03)
    ground(hazed("patrol road", (0.12, 0.12, 0.12)), (700, 2.5), (0, 45), 0.05)
    for k in range(-90, 170):
        x = k * 1.2
        box(stone, x + 0.012, 19.94, 0, x + 1.188, 20.09, 3.45 + rng.uniform(-0.015, 0.015))
        if k % 4 == 0:
            rod(pipe, (x, 20.0, 3.55), (x + 4.77, 20.0, 3.55), 0.38)
    steel, lamp = hazed("steel", (0.16, 0.17, 0.17), 0.6), glowing("sodium", (1.0, 0.62, 0.24), 30)
    for k in range(-5, 12):
        x = k * 22 + 4
        rod(steel, (x, 30, 0), (x, 30, 8.5), 0.16)
        rod(steel, (x, 30, 8.5), (x, 28.6, 8.7), 0.11)
        add("lamp", ball("lamp", lamp, 2), (x, 28.5, 8.55), 0, (0.42, 0.22, 0.13))
        light((x, 28.3, 8.2), (1.0, 0.60, 0.24), 2600, 0.3)
    for k in range(-60, 110):  # signal fence on the far side
        rod(steel, (k * 2.5, 58, 0), (k * 2.5, 58, 2.6), 0.08)
    for z in (0.6, 1.2, 1.8, 2.4):
        rod(steel, (-150, 58, z), (275, 58, z), 0.03)
    # Watchtower
    glass, warm = hazed("glass", (0.03, 0.05, 0.06), 0.1), glowing("tower window", (1.0, 0.80, 0.48), 1.1)
    tx, ty = 17, 38
    box(stone, tx - 1.0, ty - 1.0, 0, tx + 1.0, ty + 1.0, 9.5)
    box(stone, tx - 2.2, ty - 2.2, 9.5, tx + 2.2, ty + 2.2, 10.7)
    box(warm, tx - 2.05, ty - 2.05, 10.7, tx + 2.05, ty + 2.05, 12.0)
    for a in (-2.1, -0.7, 0.7, 2.1):
        for b in (-2.1, 2.1):
            rod(stone, (tx + a, ty + b, 10.6), (tx + a, ty + b, 12.1), 0.18)
            rod(stone, (tx + b, ty + a, 10.6), (tx + b, ty + a, 12.1), 0.18)
    box(stone, tx - 2.5, ty - 2.5, 12.0, tx + 2.5, ty + 2.5, 12.4)
    rod(steel, (tx, ty, 12.4), (tx, ty, 14.6), 0.08)
    head = glowing("searchlight", (0.95, 0.97, 1.0), 60)
    add("searchlight", ball("searchlight", head, 2), (tx - 1.2, ty - 2.6, 13.0), 0, (0.42, 0.42, 0.42))
    beam((tx - 1.2, ty - 2.9, 13.0), (-7, 25, 0), (0.92, 0.96, 1.0), 90000, 15, 0.3)
    # Houses and flats on both sides
    town(rng, FLATS, range(-330, 460, 95), (120, 215, 320, 430), CITY, (0, 0, 180), 9)
    put("cwp_car_saloon_01", "cwp_vehicle_01", 4.5, 5.5, 0, 78, CAR)
    headlamps(4.5, 5.5, 78)
    put("cwp_car_saloon_03", "cwp_vehicle_01", -9, 12.5, 0, 92, CAR)
    for x in (-13, 10, 33):
        rod(steel, (x, 14, 0), (x, 14, 6.5), 0.13)
        add("lamp", ball("lamp", glowing("street lamp", (1.0, 0.86, 0.62), 26), 2), (x, 14, 6.6), 0, (0.24, 0.24, 0.3))
        light((x, 14, 6.2), (1.0, 0.84, 0.60), 900, 0.3)
    return (-19, -7.5, 5.2), (9, 28, 5.4), 28


def atoll():
    MOOD.update(DAY, haze=(0.72, 0.52, 0.42), sun=(-0.75, -0.42, 0.34), sun_colour=(1.0, 0.70, 0.44), sun_power=4.6, exposure=0.30,
                sky=[(0.0, (0.98, 0.62, 0.36)), (0.07, (0.86, 0.62, 0.48)), (0.18, (0.44, 0.50, 0.60)), (0.40, (0.13, 0.27, 0.46)), (1.0, (0.05, 0.13, 0.30))],
                clouds=[(0.46, (1.0, 0.74, 0.54)), (0.60, (0.80, 0.58, 0.52)), (0.75, (0.38, 0.38, 0.48))], near=500, far=9000)
    rng = np.random.default_rng(1946)
    water((0.015, 0.075, 0.085), 14, 1.0, 12000)
    cloud, hot = hazed("cloud", (0.80, 0.74, 0.70), 1.0, 14000), hazed("cloud below", (0.80, 0.50, 0.34), 1.0, 14000)
    puffs = [ball("puff", cloud, 4, 0.60, 1.7, s) for s in range(6)] + [ball("puff", hot, 4, 0.60, 1.7, s) for s in range(3)]

    def puff(at, s, kinds=(0, 6)):
        add("puff", puffs[int(rng.integers(*kinds))], (cx + at[0], cy + at[1], at[2]), rng.uniform(0, 360), (s, s, s * rng.uniform(0.75, 0.95)))

    cx, cy = 420, 5900
    for k in range(150):  # cap: a thick ring with a domed top
        a, b = rng.uniform(0, 2 * math.pi), rng.uniform(0, 2 * math.pi)
        r = 560 + 260 * math.cos(b)
        puff((r * math.cos(a), r * math.sin(a), 2050 + 230 * math.sin(b)), rng.uniform(130, 220), (6, 9) if math.sin(b) < -0.65 else (0, 6))
    for k in range(60):
        a, r = rng.uniform(0, 2 * math.pi), 620 * math.sqrt(rng.random())
        puff((r * math.cos(a), r * math.sin(a), 2470 - 300 * (r / 620) ** 2), rng.uniform(140, 230))
    for k in range(90):  # stem, wider at the foot and under the cap
        t = k / 90
        r = 130 + 170 * (1 - t) ** 4 + 160 * max(0, t - 0.8) * 5
        a = rng.uniform(0, 2 * math.pi)
        puff((r * 0.75 * math.cos(a), r * 0.75 * math.sin(a), 40 + 1950 * t), r * rng.uniform(0.50, 0.75))
    for k in range(110):  # base surge over the lagoon
        a, r = rng.uniform(0, 2 * math.pi), 1050 * math.sqrt(rng.random())
        puff((r * math.cos(a), r * math.sin(a), 30 + 60 * rng.random()), rng.uniform(80, 170) * (1.2 - r / 1800))
    light((cx, cy - 900, 1500), (1.0, 0.55, 0.28), 1.4e8, 200)
    for name, x, y, turn in (("cwp_ship_freighter_01", -330, 1150, 70), ("cwp_ship_tanker_01", 120, 1500, 100), ("cwp_ship_freighter_01", 560, 1350, 118), ("cwp_ship_freighter_01", -760, 1900, 80), ("cwp_ship_tanker_01", 980, 2100, 60), ("cwp_ship_freighter_01", 330, 2500, 95)):
        put(name, "cwp_ship_01", x, y, 0, turn, SHIP)
    beach = hazed("beach", (0.62, 0.50, 0.36))

    def shore(a, b):
        return 7.6 - (b + 40) * 0.062 - 0.0006 * max(0, a + 60) ** 2 + 0.5 * noise.noise((a / 14, b / 14, 0))

    ground(beach, (240, 90), (0, 45), 0, 70, shore)
    bark, frond = hazed("palm", (0.16, 0.12, 0.085)), hazed("frond", (0.045, 0.085, 0.025))
    for x, y, high, lean in ((-52, 42, 17, 6), (-46, 52, 14, -3), (-64, 56, 19, 4), (-38, 62, 12, 5), (-78, 70, 16, -4), (-90, 48, 18, 5), (-30, 34, 9, 4)):
        foot = shore(x, y) - 0.5
        spine = [Vector((x + lean * (t / 6) ** 2, y, foot + high * t / 6)) for t in range(7)]
        for a, b in zip(spine, spine[1:]):
            rod(bark, a, b, 0.55)
        top = spine[-1]
        for k in range(15):
            a, drop, long = k * 2.4 + rng.uniform(-0.2, 0.2), rng.uniform(0.2, 1.2), rng.uniform(4.2, 5.8)
            out, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            line = [top + out * long * s + Vector((0, 0, 1.6 * s - (1.6 + 3.0 * drop) * s * s)) for s in (0, 0.3, 0.6, 0.85, 1.0)]
            v = [p + side * w * e + Vector((0, 0, -abs(w * e) * 0.6)) for p, w in zip(line, (0.1, 0.75, 0.8, 0.5, 0.05)) for e in (-1, 0, 1)]
            f = [(j * 3 + e, j * 3 + e + 1, j * 3 + e + 4, j * 3 + e + 3) for j in range(4) for e in (0, 1)]
            add("frond", shape("frond", v, f, frond))
    return (-22, -12, 10.5), (6, 300, 52), 27


def winter_train():
    MOOD.update(DAY, haze=(0.62, 0.66, 0.74), sun=(0.70, -0.45, 0.32), sun_colour=(1.0, 0.80, 0.58), sun_power=3.8, exposure=-0.15,
                sky=[(0.0, (0.88, 0.78, 0.70)), (0.10, (0.66, 0.70, 0.78)), (0.25, (0.34, 0.48, 0.68)), (0.5, (0.14, 0.28, 0.52)), (1.0, (0.07, 0.17, 0.40))], near=90, far=2400)
    rng = np.random.default_rng(1964)
    snow = hazed("snow", (0.78, 0.81, 0.86), 0.7)

    def land(a, b):
        bank = 1 / (1 + math.exp(-(abs(a - 0) - 7.5) * 0.9))
        return bank * (-2.6 + 1.6 * noise.noise((a / 40, b / 40, 0)) + 0.5 * noise.noise((a / 9, b / 9, 0)) + max(0, a - 35) * 0.16 + max(0, -a - 90) * 0.10)

    ground(snow, (420, 800), (0, 700), 0, 330, land)
    stone, sleeper, rail = hazed("ballast", (0.30, 0.29, 0.29)), hazed("sleeper", (0.10, 0.08, 0.07)), hazed("rail", (0.30, 0.27, 0.25), 0.3)
    for track in (-2.3, 2.3):
        box(stone, track - 1.7, -60, 0, track + 1.7, 900, 0.22)
        for k in range(-60, 340):
            box(sleeper, track - 1.25, k * 0.75, 0.22, track + 1.25, k * 0.75 + 0.25, 0.30)
        for side in (-0.72, 0.72):
            box(rail, track + side - 0.04, -60, 0.30, track + side + 0.04, 900, 0.45)
    put("cwp_train_diesel_01", "cwp_vehicle_01", 2.3, 24, 0.45, 0, TRAIN)
    for k in range(9):
        put("cwp_train_coach_green", "cwp_vehicle_01", 2.3, 24 + 13.9 + 12.3 + k * 24.3, 0.45, 0, TRAIN)
    places = []
    while len(places) < 900:
        x, y = rng.uniform(-330, 330), rng.uniform(5, 900)
        if abs(x) > 15 + 9 * noise.noise((y / 60, 3, 0)) and not (-75 < x < -15 and y < 70) and not (15 < x < 24 and y < 30):
            places.append((x, y, land(x, y) - 0.6))
    conifers(places, rng, 0.75)
    post, wire = hazed("post", (0.14, 0.11, 0.09)), hazed("wire", (0.10, 0.10, 0.11))
    for y in range(26, 520, 35):
        rod(post, (-7.6, y, -1), (-7.6, y, 7.2), 0.24)
        for z in (6.2, 6.9):
            rod(post, (-8.5, y, z), (-6.7, y, z), 0.12)
            for x in (-8.3, -6.9):
                rod(wire, (x, y, z + 0.1), (x, y + 17.5, z - 0.5), 0.035)
                rod(wire, (x, y + 17.5, z - 0.5), (x, y + 35, z + 0.1), 0.035)
    hills(hazed("mountain", (0.62, 0.66, 0.74), 0.9, 3600, 0.75), 2200, 900, seed=1.4)
    smoke((2.3, 23, 5.2), (2.5, 26, 7), 14, 0.35, 1.7, hazed("exhaust", (0.32, 0.31, 0.32), 1.0), rng)
    return (-9.5, -3.5, 2.6), (1.6, 30, 4.6), 27


def steelworks():
    MOOD.update(NIGHT, lamps=1.5, exposure=0.75, haze=(0.13, 0.065, 0.040), near=250, far=2300,
                sky=[(0.0, (0.42, 0.16, 0.055)), (0.08, (0.24, 0.105, 0.060)), (0.22, (0.075, 0.055, 0.065)), (0.5, (0.018, 0.024, 0.045)), (1.0, (0.006, 0.010, 0.025))],
                clouds=[(0.44, (0.34, 0.14, 0.065)), (0.60, (0.16, 0.080, 0.060)), (0.75, (0.045, 0.038, 0.050))])
    rng = np.random.default_rng(1952)
    water((0.010, 0.018, 0.022), 12, 0.7, 4000)
    bank = hazed("bank", (0.12, 0.10, 0.09))
    box(bank, -1500, 60, -2, 1500, 3000, 3.0)
    heavy, chemical = ("cwp_factory_heavy_01", "cwp_factory_02"), ("cwp_factory_chemical_01", "cwp_factory_02")
    chimneys = []
    for k, x in enumerate(range(-620, 720, 205)):
        name, texture = heavy if k % 3 != 2 else chemical
        put(name, texture, x, 175, 3, 0, CITY)
        chimneys += stacks(name, texture, x, 175, 3, 0, CITY)[:2]
    town(rng, [heavy, chemical, heavy] + FACTORIES[:2], range(-700, 900, 215), (390, 600, 820), CITY, (0, 90, 180), 12)
    glow = glowing("molten", (1.0, 0.36, 0.07), 26)
    for x in range(-560, 700, 205):
        if rng.random() < 0.8:
            box(glow, x + 18, 74, 3.5, x + 44, 75, 13)
            light((x + 31, 66, 12), (1.0, 0.40, 0.10), 1.6e5, 5)
        light((x - 40, 110, 95), (1.0, 0.50, 0.20), 1.6e5, 8)
        light((x + 60, 300, 130), (1.0, 0.36, 0.12), 6.0e5, 12)
    lamp = glowing("yard lamp", (1.0, 0.78, 0.46), 40)
    for x in range(-600, 640, 40):
        add("lamp", ball("lamp", lamp, 2), (x, 64, 12), 0, (0.8, 0.8, 0.8))
        light((x, 63, 11), (1.0, 0.76, 0.44), 4200, 0.6)
        rod(bank, (x, 64.6, 3), (x, 64.6, 12), 0.35)
    plume = hazed("plume", (0.22, 0.19, 0.18), 1.0, 1100)
    for x, y, z in chimneys:
        smoke((x, y, z), (rng.uniform(150, 230), 40, rng.uniform(110, 190)), 26, 6, 34, plume, rng)
    put("cwp_ship_freighter_01", "cwp_ship_01", 66, 20, 0, 86, SHIP * 0.55)
    return (-120, -190, 24), (30, 120, 56), 30


def rocket_pad():
    MOOD.update(NIGHT, lamps=1.5, exposure=0.95, haze=(0.17, 0.15, 0.20), sun=(-0.6, 0.55, 0.12), sun_colour=(1.0, 0.55, 0.32), sun_power=0.7,
                sky=[(0.0, (0.85, 0.36, 0.14)), (0.06, (0.50, 0.27, 0.19)), (0.16, (0.15, 0.16, 0.24)), (0.38, (0.030, 0.060, 0.13)), (1.0, (0.008, 0.018, 0.050))],
                clouds=[(0.46, (0.60, 0.26, 0.15)), (0.58, (0.22, 0.14, 0.15)), (0.72, (0.045, 0.050, 0.080))], near=200, far=3000)
    rng = np.random.default_rng(1957)
    ground(hazed("steppe", (0.095, 0.080, 0.055)), (6000, 6000))
    concrete = hazed("concrete", (0.26, 0.25, 0.24), 0.5)
    ground(concrete, (34, 34), (0, 0), 0.05)
    box(concrete, -5, -140, 0.02, 5, -30, 0.08)
    hull, band, bare = hazed("hull", (0.60, 0.61, 0.58), 0.35), hazed("band", (0.20, 0.24, 0.22), 0.4), hazed("bare", (0.42, 0.40, 0.38), 0.3)
    base = 4.0
    lathe(hull, [(1.1, base + 1), (1.15, base + 8), (1.55, base + 19), (1.35, base + 26.5), (1.3, base + 28), (1.3, base + 34), (1.45, base + 34.5), (1.45, base + 38), (0.95, base + 41), (0.0, base + 43)], 28)
    lathe(band, [(1.37, base + 26.4), (1.37, base + 27.6)], 28)
    lathe(band, [(1.47, base + 34.6), (1.47, base + 35.3)], 28)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        x, y = 2.35 * math.cos(a), 2.35 * math.sin(a)
        verts, sides, rows = [], 20, ((1.35, 0.6, 0), (1.35, 5, 0.02), (0.95, 12, 0.35), (0.10, 19.6, 0.78))
        for r, z, lean in rows:
            verts += [(x * (1 - lean * 0.55) + r * math.cos(t * 2 * math.pi / sides), y * (1 - lean * 0.55) + r * math.sin(t * 2 * math.pi / sides), base + z) for t in range(sides)]
        add("booster", shape("booster", verts, [(j * sides + t, j * sides + (t + 1) % sides, (j + 1) * sides + (t + 1) % sides, (j + 1) * sides + t) for j in range(3) for t in range(sides)], hull, True))
        for u in (-0.55, 0.55):
            for v in (-0.55, 0.55):
                lathe(bare, [(0.42, base - 0.5), (0.22, base + 0.7)], 10, (x + u, y + v, 0))
    # Service tower and support arms
    steel, rust = hazed("tower", (0.22, 0.23, 0.22), 0.6), hazed("tower red", (0.36, 0.10, 0.06), 0.6)
    tx, wide, step = 9.5, 2.6, 4.0
    for level in range(13):
        z = level * step
        for a in (-1, 1):
            for b in (-1, 1):
                rod(rust, (tx + a * wide, b * wide, z), (tx + a * wide, b * wide, z + step), 0.32)
            rod(steel, (tx - wide, a * wide, z), (tx + wide, a * wide, z + step), 0.16)
            rod(steel, (tx + a * wide, -wide, z), (tx + a * wide, wide, z + step), 0.16)
            rod(steel, (tx - wide, a * wide, z + step), (tx + wide, a * wide, z + step), 0.22)
            rod(steel, (tx + a * wide, -wide, z + step), (tx + a * wide, wide, z + step), 0.22)
        if level in (3, 5, 7, 9):
            box(steel, 1.7, -1.4, z + 3.6, tx - wide, 1.4, z + 3.8)
            for b in (-1.4, 1.4):
                rod(rust, (1.7, b, z + 4.9), (tx - wide, b, z + 4.9), 0.1)
            light((tx - 3.4, -2.4, z + 6), (1.0, 0.80, 0.52), 700, 0.2)
    for a in (150, 210, 270, 90):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        rod(rust, (13 * c, 13 * s, 0.3), (2.6 * c, 2.6 * s, base + 14), 0.6)
        rod(steel, (13 * c, 13 * s, 5), (2.6 * c, 2.6 * s, base + 14), 0.3)
        rod(steel, (13 * c, 13 * s, 0.3), (13 * c, 13 * s, 5), 0.5)
    lathe(concrete, [(7, 0.0), (6, 3.2), (3.8, 3.4)], 24)
    vapour = hazed("vapour", (0.80, 0.82, 0.86), 1.0)
    smoke((-1.5, -1.0, base + 0.5), (-17, -3, -2.5), 34, 0.5, 1.5, vapour, rng)
    smoke((-1.4, 0, base + 22), (-8, -2, -2.5), 12, 0.3, 1.0, vapour, rng)
    lamp = glowing("floodlight", (0.92, 0.96, 1.0), 45)
    for x, y in ((-42, -22), (40, -30), (-34, 40), (44, 38)):
        for a in (-0.7, 0.7):
            rod(steel, (x + a, y, 0), (x + a * 0.4, y, 24), 0.28)
        for a in (-1.2, 0, 1.2):
            add("lamp", ball("lamp", lamp, 2), (x + a, y, 24.5), 0, (0.5, 0.5, 0.5))
        beam((x, y, 24.2), (0, 0, 20), (0.92, 0.96, 1.0), 4.0e5, 62)
    put("cwp_truck_artic_01", "cwp_vehicle_01", -21, -15, 0.08, -62, ARTIC)
    put("cwp_truck_lorry_01", "cwp_vehicle_01", 9, -31, 0.08, 120, LORRY)
    for x, y, turn in ((-120, 160, 0), (150, 230, 90)):
        put("cwp_factory_light_01", "cwp_factory_01", x, y, 0, turn, 45)
    return (-31, -58, 3.4), (0.5, 0, 21.0), 27


def city_night():
    MOOD.update(NIGHT, lamps=1.7, exposure=1.2, haze=(0.060, 0.070, 0.115), near=150, far=1700,
                sky=[(0.0, (0.30, 0.17, 0.15)), (0.07, (0.16, 0.13, 0.18)), (0.20, (0.050, 0.075, 0.145)), (0.5, (0.015, 0.032, 0.080)), (1.0, (0.006, 0.014, 0.040))])
    rng = np.random.default_rng(1972)
    ground(hazed("pavement", (0.11, 0.11, 0.115), 0.35))
    ground(hazed("asphalt", (0.035, 0.036, 0.040), 0.16), (15, 1500), (0, 1300), 0.03)
    ground(hazed("asphalt cross", (0.035, 0.036, 0.040), 0.16), (1200, 9), (0, 96), 0.031)
    white = hazed("line", (0.55, 0.55, 0.53))
    for k in range(-5, 90):
        for x in (-7.5, 7.5):
            box(white, x - 0.1, k * 12, 0.04, x + 0.1, k * 12 + 5, 0.05)
    box(hazed("reserve", (0.03, 0.06, 0.025)), -1.2, -150, 0, 1.2, 1400, 0.35)
    for row, y in enumerate((-10, 200, 405, 610, 815, 1020)):
        for side in (-1, 1):
            for column in range(row == 0 and side < 0, 4):
                name, texture = (OFFICES + FLATS[:1])[int(rng.integers(4))] if row else FLATS[0]
                put(name, texture, side * (124 + column * 210), y, 0, 90 * side, CITY)
    put("cwp_centre_tower_01", "cwp_offices_01", -124, 405 + 10, 0, 0, CITY * 1.02)
    put("cwp_centre_tower_01", "cwp_offices_01", 330, 640, 0, 90, CITY)
    lamp, post = glowing("street lamp", (1.0, 0.80, 0.50), 40), hazed("post", (0.12, 0.13, 0.14), 0.5)
    for y in range(-60, 800, 28):
        for side in (-1, 1):
            rod(post, (side * 17, y, 0), (side * 17, y, 9), 0.16)
            rod(post, (side * 17, y, 9), (side * 14, y, 9.6), 0.12)
            add("lamp", ball("lamp", lamp, 2), (side * 13.8, y, 9.5), 0, (0.55, 0.28, 0.16))
            if y < 420:
                light((side * 13.6, y, 9.1), (1.0, 0.78, 0.48), 1700, 0.4)
    for lane, turn in ((-11, 0), (-4.4, 0), (4.4, 180), (11, 180)):
        y = -28 + rng.uniform(0, 10)
        while y < 560:
            if not 82 < y < 110:
                if rng.random() < 0.16:
                    put("cwp_truck_lorry_01", "cwp_vehicle_01", lane, y, 0.04, turn, LORRY)
                    headlamps(lane, y, turn, 4.0)
                else:
                    put(SALOONS[int(rng.integers(3))], "cwp_vehicle_01", lane, y, 0.04, turn, CAR)
                    headlamps(lane, y, turn)
            y += rng.uniform(9, 30)
    trees([(s * 22.5, y) for s in (-1, 1) for y in range(-46, 500, 28) if not 80 < y < 112], rng, (0.05, 0.085, 0.030), 1.8, 2.3)
    return (-9, -64, 15), (-14, 120, 32), 27


def radar_station():
    MOOD.update(NIGHT, lamps=1.5, exposure=1.15, haze=(0.045, 0.085, 0.105), sun=(0.5, -0.55, 0.45), sun_colour=(0.60, 0.76, 1.0), sun_power=0.50, near=150, far=3500,
                sky=[(0.0, (0.085, 0.150, 0.165)), (0.10, (0.040, 0.085, 0.115)), (0.30, (0.012, 0.032, 0.062)), (0.6, (0.005, 0.014, 0.034)), (1.0, (0.003, 0.008, 0.022))], cover=(0.62, 0.80))
    rng = np.random.default_rng(1958)
    snow = hazed("snow", (0.72, 0.78, 0.86), 0.65)

    def land(a, b):
        flat = min(1, max(0, (math.hypot(a, b - 40) - 75) / 120))
        return flat * (9 * noise.noise((a / 170, b / 170, 0)) + 1.5 * noise.noise((a / 30, b / 30, 0))) + 0.25 * noise.noise((a / 11, b / 5, 0))

    ground(snow, (900, 900), (0, 700), 0, 330, land)
    hills(hazed("mountain", (0.42, 0.50, 0.60), 0.9, 6000, 0.75), 2700, 560, seed=3.1)
    shell, seam = hazed("radome", (0.70, 0.72, 0.70), 0.5), hazed("radome seam", (0.36, 0.40, 0.42), 0.6)
    steel, red, warm = hazed("steel", (0.20, 0.22, 0.24), 0.6), hazed("orange paint", (0.55, 0.13, 0.04), 0.6), glowing("window", (1.0, 0.70, 0.34), 7)
    for x, y, r, base in ((0, 40, 13, 9), (41, 62, 9.5, 7), (-38, 74, 9.5, 7)):
        dome = ball("radome", shell, 3)
        add("radome", dome, (x, y, base + r * 0.72), rng.uniform(0, 90), (r, r, r))
        frame = ball("radome frame", seam, 3)
        ribs = add("frame", frame, (x, y, base + r * 0.72), 0, (r * 1.002,) * 3)
        ribs.matrix_world = bpy.context.scene.collection.objects[-2].matrix_world.copy()
        ribs.modifiers.new("ribs", "WIREFRAME").thickness = 0.012
        lathe(red, [(r * 0.74, 0), (r * 0.74, base)], 20, (x, y, 0), False)
        lathe(steel, [(r * 0.90, base - 0.6), (r * 0.90, base + 0.3), (0, base + 0.3)], 20, (x, y, 0), False)
        light((x - r * 0.5, y - r * 1.5, 3), (1.0, 0.72, 0.40), 1500, 0.4)
    for x0, y0, x1, y1, high in ((-30, 26, -8, 34, 5), (9, 36, 32, 44, 5), (-70, 40, -48, 50, 6), (-14, 58, 28, 66, 7)):  # huts, linked by a covered way
        box(red if y0 != 58 else steel, x0, y0, 0, x1, y1, high)
        box(snow, x0 - 0.4, y0 - 0.4, high, x1 + 0.4, y1 + 0.4, high + 0.5)
        for k in range(int((x1 - x0) // 4)):
            box(warm, x0 + 1.4 + k * 4, y0 - 0.06, 1.9, x0 + 3.0 + k * 4, y0, 3.1)
        light(((x0 + x1) / 2, y0 - 4, 3), (1.0, 0.68, 0.34), 1100, 1.0)
    for x, y in ((66, 96), (98, 110)):  # billboard antennas of a scatter link
        curve = [(x + a, y + 0.018 * (z - 9) ** 2 + 0.012 * a * a, 2 + z) for z in range(0, 21, 4) for a in range(-12, 13, 4)]
        add("billboard", shape("billboard", curve, [(j * 7 + i, j * 7 + i + 1, j * 7 + i + 8, j * 7 + i + 7) for j in range(5) for i in range(6)], shell))
        for a in (-11, -4, 4, 11):
            rod(steel, (x + a, y + 14, 0), (x + a, y + 3, 21), 0.5)
            rod(steel, (x + a, y + 3, 0), (x + a, y + 3, 21), 0.5)
    for level in range(12):  # mast
        z, w = level * 4, 1.6 - level * 0.09
        for a in (-1, 1):
            rod(red if level % 2 else shell, (-72 + a * w, 84 - w, z), (-72 + a * (w - 0.09), 84 - w, z + 4), 0.3)
            rod(red if level % 2 else shell, (-72 + a * w, 84 - w, z), (-72 - a * (w - 0.09), 84 - w, z + 4), 0.16)
    add("beacon", ball("beacon", glowing("beacon", (1.0, 0.06, 0.03), 50), 2), (-72, 83, 48.6), 0, (0.7, 0.7, 0.7))
    put("cwp_truck_lorry_01", "cwp_vehicle_01", -13, 9, 0.1, -65, LORRY)
    headlamps(-13, 9, -65, 4.0, 90)
    # Northern lights: hanging curtains that fade upwards
    mat = bpy.data.materials.new("aurora")
    nodes, links = nodes_of(mat)
    out = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
    where, split = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeSeparateXYZ")
    links.new(where.outputs["UV"], split.inputs[0])
    fade = nodes.new("ShaderNodeValToRGB")
    while len(fade.color_ramp.elements) < 4:
        fade.color_ramp.elements.new(0.5)
    for e, (at, v) in zip(fade.color_ramp.elements, ((0, 0), (0.12, 1), (0.45, 0.35), (1.0, 0))):
        e.position, e.color = at, (v, v, v, 1)
    tint = nodes.new("ShaderNodeValToRGB")
    for e, (at, v) in zip(tint.color_ramp.elements, ((0.1, (0.10, 1.0, 0.45)), (0.7, (0.30, 0.25, 0.80)))):
        e.position, e.color = at, (*v, 1)
    streak, rays = nodes.new("ShaderNodeTexNoise"), nodes.new("ShaderNodeMapping")
    rays.inputs["Scale"].default_value = (60, 0.6, 1)
    links.new(where.outputs["UV"], rays.inputs[0])
    links.new(rays.outputs[0], streak.inputs["Vector"])
    links.new(split.outputs[1], fade.inputs[0])
    links.new(split.outputs[1], tint.inputs[0])
    power = nodes.new("ShaderNodeMath")
    power.operation = "MULTIPLY"
    links.new(fade.outputs[0], power.inputs[0])
    links.new(streak.outputs[0], power.inputs[1])
    glow, clear, both = nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeBsdfTransparent"), nodes.new("ShaderNodeAddShader")
    more = nodes.new("ShaderNodeMath")
    more.operation, more.inputs[1].default_value = "MULTIPLY", 0.55
    links.new(power.outputs[0], more.inputs[0])
    links.new(more.outputs[0], glow.inputs[1])
    links.new(tint.outputs[0], glow.inputs[0])
    links.new(glow.outputs[0], both.inputs[0])
    links.new(clear.outputs[0], both.inputs[1])
    links.new(both.outputs[0], out.inputs[0])
    for y, low, high, seed in ((3600, 700, 1500, 0.0), (4300, 900, 2000, 4.0), (5200, 800, 2100, 9.0)):
        count = 280
        verts, faces = [], []
        for k in range(count + 1):
            x = -7500 + 15000 * k / count
            b = y + 900 * noise.noise((x / 1500, seed, 0)) + 260 * noise.noise((x / 420, seed, 1))
            z = low + 500 * noise.noise((x / 2100, seed, 2))
            verts += [(x, b, z), (x + 200, b, z + high)]
        faces = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(count)]
        mesh = shape("aurora", verts, faces, mat)
        layer = mesh.uv_layers.new(name="uv")
        for loop, data in zip(mesh.loops, layer.data):
            data.uv = (loop.vertex_index // 2 / count + seed, loop.vertex_index % 2)
        add("aurora", mesh)
    return (-31, -34, 5.0), (6, 52, 21.5), 26


SCENES = dict(port=container_port, airport=airport, suburb=suburb, wall=wall, atoll=atoll, train=winter_train,
              steelworks=steelworks, rocket=rocket_pad, city=city_night, radar=radar_station)
