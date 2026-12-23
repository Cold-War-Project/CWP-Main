"""Merchant ships for the trade routes: war-built freighter, tanker, container ship.

    blender --background --factory-startup --python tools/3d/ships.py -- [OUT_DIR]

Original models and textures. Sizes follow vanilla's steam_transport_ship_01: about 7.5 long,
bow at -y (game -z), waterline at z = 0.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import docks
import kit
import pdxblender

TEXTURE = "cwp_ship_01"
BOXES = ("box_red", "box_blue", "box_green", "box_ochre", "box_grey")
KEEL, BOOT = -0.30, 0.07
FINE = ((0, 0.45, 0.10), (0.03, 0.68, 0.30), (0.08, 0.88, 0.62), (0.16, 0.98, 0.90), (0.26, 1, 1), (0.72, 1, 1),
        (0.82, 0.90, 0.80), (0.90, 0.68, 0.46), (0.96, 0.36, 0.18), (1, 0.04, 0.02))
MIDDLE = tuple(FINE[i] for i in (0, 2, 4, 5, 7, 9))
FAR = tuple(FINE[i] for i in (1, 4, 5, 7, 9))


def paint():
    sheet = kit.Sheet(1024, seed=52)
    rng = sheet.rng

    def plates(name, colour, pixels):
        s = sheet.strip(name, pixels, colour, rough=150)
        for i in range(4):
            for k in range(16):
                s.shade(k / 16, i / 4, (k + 1) / 16, (i + 1) / 4, rng.uniform(0.92, 1.06))
            s.shade(0, i / 4, 1, i / 4 + 0.02, 0.82)
        for _ in range(34):  # rust runs from the scuppers
            x, long, wide = rng.random() * 0.99, rng.uniform(0.15, 0.75), rng.uniform(0.0015, 0.004)
            s.colour[s._box(x, 0.03, x + wide, long)] = (104, 66, 46)
        s.shade(0, 0.9, 1, 1, 0.8)

    plates("side_black", (44, 47, 52), 80)
    plates("side_blue", (40, 74, 108), 80)
    plates("side_grey", (96, 104, 106), 80)
    s = sheet.strip("boot", 40, (124, 50, 40), rough=170, grain=0.05)
    s.shade(0, 0, 1, 0.12, 0.7)
    for name, colour in (("deck", (116, 66, 52)), ("deck_green", (78, 98, 84))):
        s = sheet.strip(name, 72, colour, rough=195, grain=0.05)
        for k in range(12):
            s.shade(k / 12, 0, k / 12 + 0.003, 1, 0.75)
        for i in range(4):
            s.shade(0, i / 4, 1, i / 4 + 0.02, 0.8)
    s = sheet.strip("house", 72, (206, 203, 190), rough=150)
    s.shade(0, 0.94, 1, 1, 0.8)
    s.shade(0, 0, 1, 0.05, 0.86)
    for k in range(24):
        if k % 8 == 5:
            s.rect(k / 24 + 0.008, 0.3, k / 24 + 0.026, 0.95, (118, 92, 66), height=-1)
        else:
            s.window(k / 24 + 0.012, 0.34, k / 24 + 0.028, 0.60, frame=(170, 168, 158), panes=1, lit=0.55, edge=0.002)
    s = sheet.strip("bridge", 48, (208, 205, 192), rough=140)
    for k in range(24):
        s.window(k / 24 + 0.002, 0.2, k / 24 + 0.040, 0.62, frame=(150, 146, 134), panes=1, lit=0.7, edge=0.002)
    sheet.strip("white", 24, (204, 201, 188), rough=150)
    s = sheet.strip("buff", 32, (184, 144, 80), rough=160)
    s = sheet.strip("funnel", 64, (184, 144, 80), rough=150)
    s.rect(0, 0, 1, 0.24, (34, 34, 36))
    s.rect(0, 0.40, 1, 0.58, (150, 48, 40))
    s = sheet.strip("tarpaulin", 40, (86, 92, 76), rough=215, grain=0.05)
    for k in range(16):
        s.shade(k / 16, 0, k / 16 + 0.004, 1, 0.75)
    sheet.strip("pipe", 24, (150, 150, 142), rough=140, metal=30)
    sheet.strip("yellow", 20, (196, 154, 56), rough=150)
    sheet.strip("dark", 16, (42, 42, 44), rough=190)
    s = sheet.strip("boat", 16, (196, 98, 44), rough=150)
    for name, colour in zip(BOXES, ((146, 62, 48), (54, 90, 128), (68, 108, 82), (178, 128, 60), (156, 158, 154))):
        s = sheet.strip(name, 36, colour, rough=160)
        for k in range(64):
            s.shade(k / 64, 0.06, k / 64 + 0.006, 0.94, 0.8)
        for k in range(4):  # corner posts, one container each quarter of the strip
            s.shade(k / 4, 0, k / 4 + 0.006, 1, 0.6)
            s.rect(k / 4 + 0.03, 0.2, k / 4 + 0.03 + rng.uniform(0.03, 0.08), 0.42, (206, 204, 194))
        s.shade(0, 0, 1, 0.07, 0.72)
        s.shade(0, 0.93, 1, 1, 0.6)
    return sheet


def hull(p, long, wide, deck, side, floor, stations, sheer):
    """Boot-topped hull with flare at the bow. stations: (0 stern to 1 bow, width on deck, on the water)."""
    rows = []
    for t, top, water in stations:
        y = long / 2 - t * long
        lift = sheer * max(0, (t - 0.7) / 0.3) ** 1.5 + sheer * 0.3 * max(0, (0.12 - t) / 0.12)
        rake = 0.22 * max(0, (t - 0.9) / 0.1)  # the stem leans forward above the water
        w, v = wide / 2 * top, wide / 2 * water
        rows.append((t, ((v * 0.75, y, KEEL), (v, y, BOOT), (w, y - rake, deck + lift))))
    uv = p.sheet.uv
    for (ta, a), (tb, b) in zip(rows, rows[1:]):
        for i, strip, count in ((0, "boot", 3.0), (1, side, 1.5)):
            u = [ta * count, tb * count]
            quad = [b[i], a[i], a[i + 1], b[i + 1]]
            p.face(quad, [uv(strip, u[1], 1), uv(strip, u[0], 1), uv(strip, u[0], 0), uv(strip, u[1], 0)])
            # starts at the same corner as its twin, so that both sides split along the same diagonal
            mirror = [(-x, y, z) for x, y, z in (b[i], b[i + 1], a[i + 1], a[i])]
            p.face(mirror, [uv(strip, u[1], 1), uv(strip, u[1], 0), uv(strip, u[0], 0), uv(strip, u[0], 1)])
        low = 0.035  # bulwark: the deck lies below the edge, whose inner side is modelled too
        (wa, ya, za), (wb, yb, zb) = a[2], b[2]
        ia, ib = max(wa - 0.02, 0.004), max(wb - 0.02, 0.004)
        p.panel([(ib, yb, zb - low), (ia, ya, za - low), (-ia, ya, za - low), (-ib, yb, zb - low)], floor)
        for s in (1, -1):
            rail = [(s * wb, yb, zb), (s * wa, ya, za), (s * ia, ya, za - low), (s * ib, yb, zb - low)]
            p.panel(rail if s > 0 else rail[::-1], "white")
    for i, strip in ((0, "boot"), (1, side)):  # transom
        low, high = rows[0][1][i], rows[0][1][i + 1]
        p.panel([low, (-low[0], *low[1:]), (-high[0], *high[1:]), high], strip)
    for i, strip in ((0, "boot"), (1, side)):  # stem
        low, high = rows[-1][1][i], rows[-1][1][i + 1]
        p.panel([(-low[0], *low[1:]), low, high, (-high[0], *high[1:])], strip)
    w, y, z = rows[0][1][2]
    p.panel([(-w, y - 0.02, z - 0.035), (w, y - 0.02, z - 0.035), (w, y, z), (-w, y, z)], "white")
    return deck - 0.035


def mast(p, level, y, foot, top, reach, arms=((-1, -1), (-1, 1), (1, -1), (1, 1))):
    """Mast with derricks, stowed raised."""
    p.bar((0, y, foot), (0, y, top), 0.07, "buff", width_b=0.04)
    p.bar((-0.20, y, foot + (top - foot) * 0.72), (0.20, y, foot + (top - foot) * 0.72), 0.035, "buff")
    if level == 0:
        for side, way in arms:
            p.bar((side * 0.05, y + way * 0.04, foot + 0.10), (side * 0.16, y + way * reach, foot + 0.62), 0.028, "buff")
            p.bar((side * 0.16, y + way * reach, foot + 0.62), (side * 0.19, y, foot + (top - foot) * 0.72), 0.008, "dark")


def deckhouse(p, level, y0, y1, wide, foot, floors, funnel=None, step=0.17):
    """Superstructure; the wheelhouse on top looks towards the bow (-y)."""
    z = foot
    for i in range(floors):
        inset = 0.05 * i
        w = wide / 2 - inset * 0.6
        p.box(-w, y0 + inset, w, y1 - inset * 0.6, z, z + step, "house", "white")
        if level == 0:  # deck edge that throws a shadow
            p.box(-w - 0.025, y0 + inset - 0.03, w + 0.025, y1 - inset * 0.6 + 0.02, z + step - 0.012, z + step + 0.006, "white")
        z += step
    inset = 0.05 * floors
    w = wide / 2 - inset * 0.6
    back = y0 + inset + min(0.34, (y1 - y0) * 0.45)
    p.box(-w, y0 + inset, w, back, z, z + 0.15, "bridge", "white")
    if level < 2:
        p.bar((0, back - 0.05, z + 0.15), (0, back - 0.05, z + 0.42), 0.022, "white")
        if level == 0:
            p.bar((-0.09, back - 0.05, z + 0.34), (0.09, back - 0.05, z + 0.34), 0.022, "dark")
            for s in (-1, 1):
                p.box(s * (w - 0.06) - 0.035, back + 0.04, s * (w - 0.06) + 0.035, back + 0.27, z + 0.03, z + 0.085, "boat", "white")
    if funnel:
        y, r, high = funnel
        p.cylinder(0, y, z - 0.02, z + high, r, r * 0.92, (12, 8, 4)[level], "funnel", 1, cap="dark")
        return (0, y, z + high)
    return (0, back, z + 0.15)


def freighter(sheet, level):
    p = docks.Part(sheet)
    d = hull(p, 7.2, 0.98, 0.42, "side_grey", "deck", (FINE, MIDDLE, FAR)[level], 0.24)
    smoke = deckhouse(p, level, -0.62, 0.42, 0.80, d, 2, (0.10, 0.13, 0.42))
    p.box(-0.26, 2.85, 0.26, 3.28, d, d + 0.20, "house", "white")
    for y in (-2.30, -1.72, -1.02, 0.82, 1.62, 2.42)[:: 1 if level < 2 else 2]:
        w = 0.20 if y < -2 else 0.27
        p.box(-w, y - 0.24, w, y + 0.24, d, d + 0.075, "pipe", "tarpaulin")
    for y in (-2.02, -1.38, 1.22, 2.05):
        if level < 2 or y in (-1.38, 1.22):
            mast(p, level, y, d, d + 1.15, 0.46)
    if level == 0:
        for y in (-2.02, -1.38, 1.22, 2.05):  # winch houses
            p.box(-0.16, y - 0.05, 0.16, y + 0.05, d, d + 0.11, "white", "pipe")
        p.box(-0.10, -2.92, 0.10, -2.78, d + 0.03, d + 0.16, "dark", "pipe")
    return p, {"funnel": smoke}


def tanker(sheet, level):
    p = docks.Part(sheet)
    d = hull(p, 7.8, 1.04, 0.34, "side_black", "deck_green", (FINE, MIDDLE, FAR)[level], 0.26)
    smoke = deckhouse(p, level, 1.95, 3.15, 0.84, d, 2, (2.62, 0.14, 0.46))
    deckhouse(p, level, -0.90, -0.30, 0.74, d, 2)
    p.box(-0.035, -0.30, 0.035, 1.95, d + 0.17, d + 0.20, "pipe", "yellow")  # catwalk between the houses
    p.box(-0.035, -2.75, 0.035, -0.90, d + 0.17, d + 0.20, "pipe", "yellow")
    if level < 2:
        for y in (-2.4, -1.9, -1.4, 0.2, 0.7, 1.2, 1.7):
            p.bar((0, y, d), (0, y, d + 0.17), 0.03, "pipe")
        for x in ((-0.17, -0.11, 0.11, 0.17) if level == 0 else (-0.14, 0.14)):
            p.bar((x, -2.55, d + 0.05), (x, -0.95, d + 0.05), 0.035, "pipe")
            p.bar((x, -0.25, d + 0.05), (x, 1.90, d + 0.05), 0.035, "pipe")
    if level == 0:
        for y in (0.62, 0.74, 0.86):  # loading manifold
            p.bar((-0.44, y, d + 0.08), (0.44, y, d + 0.08), 0.04, "boot")
        for s in (-1, 1):
            for y in (-2.2, -1.75, -1.3, 0.1, 0.45, 1.15, 1.6):
                p.cylinder(s * 0.32, y, d, d + 0.06, 0.05, 0.05, 6, "pipe", 1, cap="yellow")
            p.bar((s * 0.24, 0.74, d), (s * 0.24, 0.74, d + 0.62), 0.045, "buff", width_b=0.03)
            p.bar((s * 0.24, 0.72, d + 0.12), (s * 0.30, 0.18, d + 0.42), 0.028, "buff")
        p.bar((0, -2.75, d), (0, -2.75, d + 0.72), 0.045, "buff", width_b=0.025)
    return p, {"funnel": smoke}


def container(sheet, level):
    p = docks.Part(sheet)
    d = hull(p, 8.4, 1.16, 0.40, "side_blue", "deck", (FINE, MIDDLE, FAR)[level], 0.26)
    smoke = deckhouse(p, level, 1.90, 2.62, 0.96, d, 4, (2.44, 0.13, 0.20))
    rng = kit.np.random.default_rng(7)
    wide, long, high = 0.165, 0.50, 0.135
    bays = [(-2.95 + k * 0.56, 4 if k == 0 else 6, (2, 3, 3)[min(k, 2)]) for k in range(8)] + [(3.18, 5, 2)]
    for y, across, tiers in bays:
        y -= long / 2
        for row in range(across):
            x = (row - across / 2) * wide
            stack = tiers - int(rng.integers(0, 2)) if level == 0 else tiers
            colours = [BOXES[int(rng.integers(0, 5))] for _ in range(tiers)]
            offsets = [int(rng.integers(0, 4)) / 4 for _ in range(tiers)]
            if level == 2:
                if row % 2 == 0:
                    p.box(x + 0.002, y, x + min(2, across - row) * wide - 0.002, y + long, d + 0.02, d + 0.02 + stack * high, colours[0])
                continue
            for i in range(stack):
                if level == 1 and i:
                    continue
                z0, z1 = d + 0.02 + i * high, d + 0.02 + (i + 1 if level == 0 else stack) * high
                hidden = "" if level == 0 else ("l" if row else "") + ("r" if row < across - 1 else "")
                p.box(x + 0.003, y, x + wide - 0.003, y + long, z0, z1 - 0.003, colours[i], offset=offsets[i], open_sides=hidden)
    if level < 2:
        p.bar((0, -3.42, d + 0.1), (0, -3.42, d + 0.72), 0.04, "white", width_b=0.025)
    return p, {"funnel": smoke}


SHIP = """		shader = "standard"
		additional_shader_defines = { "EMISSIVE_NIGHT" }
		shader_file = "gfx/FX/pdxmesh.shader\""""

ENTITY = """
entity = {
	name = "%(name)s_entity"
	pdxmesh = "%(name)s_mesh"

	cull_radius = 10

	default_state = "moving"
	state = {
		name = "moving"

		start_event = { time = 0 node = "funnel" particle = "infrastructure/ship_chimney" trigger_once = yes keep_particle = yes }
		start_event = { time = 0 node = "bow" particle = "ships/ship_water_front_01" trigger_once = yes keep_particle = yes }
		start_event = { time = 0 sound = { soundeffect = "event:/SFX/Vehicles/ships/steamboat" } keep_sound = yes }
	}
}
"""


def publish(folder, name, build, sheet, long, percent=(0.0, 8.0, 4.0)):
    shapes, settings, spots = [], [], None
    files = ["%s_%s.dds" % (TEXTURE, end) for end in ("diffuse", "normal", "properties")]
    for level in range(3):
        part, found = build(sheet, level)
        spots = spots or found
        shape = "%s_LOD_%dShape" % (name, level)
        shapes.append((shape, level, [part.finish("%s%d" % (name, level))], files, "standard"))
        settings.append(kit.SETTING.format(shape=shape, texture=TEXTURE, shading=SHIP))
    spots["bow"] = (0, -long / 2 + 0.1, 0.05)
    pdxblender.export_shapes(folder / (name + ".mesh"), shapes, percent, spots)
    levels = "".join("\t\tlod = { index = %d percent = %s }\n" % (i, p) for i, p in enumerate(percent) if i)
    text = "# Cold War Project: generated by tools/3d/ships.py\n\npdxmesh = {\n\tname = \"%s_mesh\"\n\tfile = \"%s.mesh\"\n\n" % (name, name)
    text += "\tlod_percentages = {\n" + levels + "\t}\n" + "".join(settings) + "}\n" + ENTITY % {"name": name}
    (folder / (name + ".asset")).write_bytes(text.encode("utf-8"))


def main():
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(extra[0]) if extra else HERE.parent.parent / "gfx/models/infrastructure/ships"
    out.mkdir(parents=True, exist_ok=True)
    kit.start()
    sheet = paint()
    sheet.save(out, TEXTURE)
    publish(out, "cwp_ship_freighter_01", freighter, sheet, 7.2)
    publish(out, "cwp_ship_tanker_01", tanker, sheet, 7.8)
    publish(out, "cwp_ship_container_01", container, sheet, 8.4)


if __name__ == "__main__":
    main()
