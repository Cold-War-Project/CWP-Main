"""The model barricade_mechanized, a strongpoint against tanks of 1950 to 2000, built by tools/3d/field.py.

Ditch and wreck in front of the left half, dragon's teeth and hedgehogs in front of the right half, a bulldozed bank
with iron sheets behind them, an open hull-down scrape at the right end and the fuel and track dump at the rear left."""
from field import *


@contextmanager
def tilted(p, pitch, roll=0.0):
    """What follows leans: pitch lifts -y, roll lifts +x, in degrees. Part.at only turns about z."""
    a, b = math.radians(pitch), math.radians(roll)
    keep = p.face

    def lean(points, uvs):
        out = []
        for x, y, z in points:
            y, z = y * math.cos(a) + z * math.sin(a), z * math.cos(a) - y * math.sin(a)
            x, z = x * math.cos(b) - z * math.sin(b), z * math.cos(b) + x * math.sin(b)
            out.append((x, y, z))
        keep(out, uvs)
    p.face = lean
    try:
        yield
    finally:
        del p.face  # the method of the class shows again


def disc(p, x, y, z, r, high, picture="tyre_side"):
    """A wheel lying flat."""
    n = (12, 8, 5)[p.level]
    ring = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)]
    c = CELLS.index(picture)
    for (a, b), (c0, d) in zip(ring, ring[1:] + ring[:1]):
        p.quad([(x + r * a, y + r * b, z), (x + r * c0, y + r * d, z), (x + r * c0, y + r * d, z + high), (x + r * a, y + r * b, z + high)], "rubber", 0.1)
    p.face([(x + r * a, y + r * b, z + high) for a, b in ring],
           [p.sheet.uv("cells%d" % (c // 16), (c % 16 + 0.5 + 0.485 * a) / 16, 0.5 - 0.485 * b) for a, b in ring])


def links(p, count, wide=0.27, step=0.125):
    """A length of tank track lying along x, its shoes apart enough to read as links."""
    long = count * step
    if p.level == 2:
        p.box(-long / 2, -wide / 2, long / 2, wide / 2, 0, 0.06, "steel", top="dark")
        return
    p.box(-long / 2, -wide * 0.3, long / 2, wide * 0.3, 0, 0.035, "dark", top="dark")
    for i in range(count):
        x = -long / 2 + (i + 0.5) * step
        p.box(x - step * 0.36, -wide / 2, x + step * 0.36, wide / 2, 0.0, 0.055, "steel", top="steel")
        if p.level == 0:
            p.box(x - 0.018, -0.025, x + 0.018, 0.025, 0.055, 0.10, "steel", top="steel")  # guide horn


def ruts(p, path):
    """Prints of one track: pressed mud between two low ridges."""
    if p.level == 2:
        p.sweep(path, [(0.17, 0.012), (-0.17, 0.012)], [("mud", 0, 1)])
        return
    p.sweep(path, [(0.30, -0.02), (0.19, 0.036), (0.14, 0.013), (-0.14, 0.013), (-0.19, 0.036), (-0.30, -0.02)],
            [("earth", 0.6, 0.8), ("mud", 0, 0.2), ("mud", 0, 1), ("mud", 0.2, 0), ("earth", 0.8, 0.6)])


def slump(p, path, high, wide):
    """Loose earth at the open end of a bank, so that it does not stop like a cut cake."""
    if p.level < 2:
        p.parapet(path, high, wide)


def clods(p, spots):
    """Lumps the bulldozer dropped."""
    for x, y, r in spots:
        p.dome(x, y, -0.02, r, r * 0.8, "earth")


def wreck(p):
    """Burnt-out light lorry, 2.5 x 1.0, nose to -y: no glass, no tilt, bare hoops, a wheel gone."""
    fine, shown = p.level == 0, p.level < 2
    p.box(-0.20, -1.15, 0.20, 1.22, 0.24, 0.34, "dark", below=shown)
    p.box(-0.33, -1.20, 0.33, -0.48, 0.32, 0.66, "steel", top="steel", below=shown)  # bonnet
    p.pic([(-0.30, -1.206, 0.34), (0.30, -1.206, 0.34), (0.30, -1.206, 0.64), (-0.30, -1.206, 0.64)], "grille")
    p.box(-0.47, -0.48, 0.47, 0.10, 0.30, 0.68, "olive", top="dark", below=shown)  # cab up to the doors
    roof = [(-0.42, -0.36, 1.06), (0.42, -0.36, 1.03), (0.44, 0.10, 1.06), (-0.44, 0.10, 1.09)]
    p.sheet2(roof, "steel", 0.3, back="dark")
    p.sheet2([(-0.45, 0.10, 0.66), (0.45, 0.10, 0.66), (0.44, 0.10, 1.06), (-0.44, 0.10, 1.09)], "dark", 0.3)
    p.box(-0.50, 0.16, 0.50, 1.25, 0.42, 0.48, "steel", top="dark", below=shown)  # bed
    for s in (-1, 1):
        side = [(s * 0.50, 0.16, 0.48), (s * 0.50, 1.25, 0.48), (s * 0.50, 1.25, 0.68), (s * 0.50, 0.16, 0.70)]
        p.sheet2(side if s > 0 else [side[1], side[0], side[3], side[2]], "olive", 0.4, back="dark")
        if shown:
            p.tube((s * 0.45, -0.46, 0.66), (s * 0.41, -0.35, 1.05), 0.025, "dark", 4 if fine else 3)
            a, b = sorted((s * 0.29, s * 0.50))
            p.box(a, -1.12, b, -0.50, 0.50, 0.54, "clay", top="clay", below=True)  # wings
    if not shown:
        return
    for y, x in ((-0.80, 0.42), (0.78, 0.42), (0.78, -0.42)):  # the fourth lies beside it
        p.wheel(x, y, 0.20, 0.20, 0.13)
    hoops = ((0.24, 0.0), (0.72, 0.03), (1.20, -0.10))
    for y, lean in hoops:
        line = [(-0.50, y, 0.66), (-0.48, y + lean, 1.10), (0, y + lean * 1.5, 1.24), (0.48, y + lean, 1.08), (0.50, y, 0.66)]
        for a, b in zip(line, line[1:]):
            p.tube(a, b, 0.022, "dark", 4 if fine else 3)
    p.box(-0.48, -1.28, 0.48, -1.22, 0.30, 0.38, "steel", top="steel", below=True)


def build(sheet, level):
    p = Part(sheet, level)
    shown = level < 2

    # The bulldozed bank: a long slope to the enemy, iron sheets on our side, bags on its crest with gaps to shoot through.
    bank = p.curve([(-1.95, 0.16), (-1.0, -0.12), (0.2, -0.22), (1.5, -0.16), (2.5, 0.05), (3.1, 0.18)])
    p.sweep(bank, [(0.74, LOW), (0.44, 0.34), (0.20, 0.50), (-0.06, 0.48), (-0.06, LOW)] if shown else [(0.74, LOW), (0.20, 0.50), (-0.06, 0.48), (-0.06, LOW)],
            [("earth", 0.4, 1), ("earth", 0, 0.4), ("earth", 0, 0.3), ("iron", 0, 1)] if shown else [("earth", 0, 1), ("earth", 0, 0.3), ("iron", 0, 1)],
            caps="earth", wobble=0.05 if shown else 0)
    slump(p, [(-2.22, 0.22), (-1.85, 0.0)], 0.32, 0.66)
    for line in ([(-1.6, -0.06), (-0.85, -0.24), (-0.35, -0.30)], [(0.0, -0.34), (0.6, -0.34), (1.15, -0.30)], [(1.5, -0.27), (2.1, -0.16), (2.6, -0.02)]):
        p.sandbags(p.curve(line), 0.17, 0.27, low=0.44)
    if shown:
        for x, y in bank[1:-1:2]:
            p.tube((x, y + 0.085, LOW), (x, y + 0.085, 0.58), 0.018, "steel", 4, "steel")  # pickets hold the sheets

    # Hull-down scrape at the right end, open to the rear, its tracks running out.
    p.parapet(p.curve([(3.05, 0.72), (3.2, 0.05), (3.75, -0.36), (4.4, -0.40), (4.9, 0.0), (4.97, 0.8), (4.9, 1.5), (4.8, 1.95)], 0.5), 0.72, 0.86)
    slump(p, [(4.84, 1.75), (4.76, 2.15), (4.66, 2.5)], 0.46, 0.80)
    slump(p, [(3.02, 0.55), (3.0, 0.98)], 0.42, 0.62)
    p.floor([(3.35, 0.35), (3.9, 0.0), (4.4, 0.0), (4.7, 0.5), (4.65, 2.2), (3.3, 2.2)])
    for x in (3.62, 4.32):
        ruts(p, p.curve([(x, 0.25), (x, 1.3), (x - 0.08, 2.3), (x - 0.35, 3.25)], 0.5))
    p.sandbags(p.curve([(3.55, -0.33), (4.05, -0.45), (4.6, -0.30)]), 0.16, 0.27, low=0.60)

    # The ditch: clay walls, water-dark floor, most of the earth thrown to our side.
    ditch = p.curve([(-4.1, -1.15), (-3.2, -1.42), (-1.8, -1.58), (-0.4, -1.62), (0.7, -1.50)], 0.45)
    p.sweep(ditch, [(0.92, LOW), (0.66, 0.20), (0.46, 0.18), (0.24, 0.012), (-0.20, 0.012), (-0.36, 0.38), (-0.52, 0.40), (-0.78, LOW)],
            [("earth", 0.4, 1), ("earth", 0.1, 0.4), ("clay", 0, 1), ("mud", 0, 1), ("clay", 1, 0), ("earth", 0, 0.3), ("earth", 1, 0.3)], caps="earth", wobble=0.10 if shown else 0)

    slump(p, [(-4.32, -0.85), (-3.95, -0.78)], 0.24, 0.7)
    slump(p, [(0.55, -1.02), (1.0, -0.98)], 0.24, 0.6)

    # A lorry that did not get over it.
    with p.at(-2.55, -1.92, 140, 0.02):
        with tilted(p, -4, 4):
            wreck(p)
    if shown:
        disc(p, -1.35, -2.75, 0, 0.20, 0.12)

    # Dragon's teeth in staggered rows, hedgehogs where they end.
    for row, (y, xs) in enumerate(((-1.35, (1.35, 2.1, 2.85, 3.6)), (-1.95, (1.7, 2.45, 3.2, 3.95)), (-2.55, (1.35, 2.1, 2.85, 3.6)))):
        for k, x in enumerate(xs):
            p.tooth(x, y + 0.10 * math.sin(3 * k + row), 0.52, 0.46, 7 * math.sin(5 * k + 2 * row))
    for x, y, turn in ((4.55, -1.35, 10), (4.85, -2.25, 50), (0.55, -2.65, 25), (-3.75, -2.35, 80)):
        p.hedgehog(x, y, 0.86, turn)

    # Fuel, spare track and wheels at the rear left, under a tarpaulin on poles.
    with p.at(-3.0, 1.75, 8):
        roof = [(-0.95, -0.55, 0.80), (0.75, -0.55, 0.80), (0.75, 0.75, 1.16), (-0.95, 0.75, 1.16)]
        p.sheet2(roof, "roof", 0.35)
        p.sheet2([(-0.95, -0.55, 0.0), (0.75, -0.55, 0.0), (0.75, -0.55, 0.80), (-0.95, -0.55, 0.80)], "canvas", 0.35)
        if shown:
            for x in (-0.92, 0.72):
                p.tube((x, 0.72, LOW), (x, 0.72, 1.20), 0.025, "pole", 4, "pole")
                p.guy((x, 0.75, 1.16), (x * 1.15, 1.25, 0))
        p.crate(-0.55, -0.15, 0.56, 0.36, 0.28)
        if shown:
            p.crate(0.10, -0.15, 0.56, 0.36, 0.28, turn=5)
            p.crate(-0.25, -0.15, 0.56, 0.34, 0.26, 0.28, -4)
            p.crate(0.42, 0.35, 0.50, 0.28, 0.20, turn=80, kind="ammo")
    for x, y in ((-1.72, 1.55), (-1.70, 1.93), (-1.98, 2.25)):
        p.drum_can(x, y)
    if shown:
        for k in range(5):
            p.jerry(-2.10 + 0.17 * k, 2.72 + 0.03 * k, 84 + 4 * k)
    disc(p, -3.55, 0.62, 0, 0.24, 0.13)
    if shown:
        disc(p, -3.52, 0.65, 0.13, 0.24, 0.13)
    with p.at(-2.75, 0.62, 12):
        links(p, 9)
    if shown:
        if level == 0:
            with p.at(-2.72, 0.66, 5, 0.10):
                links(p, 6)
        with p.at(0.85, 1.85, 24):
            links(p, 7)
        p.ammo(1.28, 0.22, 8, 0, True)
        p.ammo(-0.62, 0.18, -8)
        p.ammo(2.85, 1.45, 70, 0, True)
        p.bagpile(0.55, 2.25, 6, 20)
    p.foxhole(-2.95, -0.18, 0.44, 12)

    if level == 0:
        clods(p, ((-3.6, -2.2, 0.13), (-0.9, -2.45, 0.11), (0.2, -2.3, 0.14), (1.15, -0.95, 0.10), (2.9, 2.3, 0.10), (5.1, 2.35, 0.13), (4.75, 2.95, 0.09), (-2.35, 0.32, 0.10), (3.4, -0.98, 0.11), (-1.75, -2.4, 0.12)))
        p.foxhole(-0.25, -2.72, 0.20, 90, 0.12, "earth")  # shell hole
        with p.at(0.95, 2.28, 30):
            p.shell_pile(6, 0.36, 0.04)
        with p.at(-1.62, -2.85, 20, 0.01):
            p.sheet2([(-0.2, -0.17, 0), (0.2, -0.17, 0.05), (0.2, 0.17, 0.05), (-0.2, 0.17, 0)], "olive", 0.15, back="dark")  # a door blown off
        p.coil((-1.3, -3.02), (0.6, -3.0), 0.17)
        p.jerry(-2.62, 2.62, 30)
        p.drum_can(-1.72, 2.36)
    if shown:
        p.coil((1.1, -3.0), (3.9, -3.02), 0.19)
        for x, y in ((-4.2, -0.3), (-3.9, 2.9), (-0.4, -2.75), (0.9, -1.1), (2.45, -1.35), (3.3, -2.5), (5.2, -1.5), (4.3, -2.7), (5.35, 2.4), (2.9, 2.6), (1.7, 2.3), (-1.4, 2.9), (-3.9, -1.9), (-1.0, -2.5))[::1 if level == 0 else 2]:
            p.tuft(x, y, 0.28)
    return p.done()
