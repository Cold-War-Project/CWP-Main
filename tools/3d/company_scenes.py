"""Scenes behind the company panels, one for each line of business; pictures.py renders them, dims them and fades the left side.

In metres. No people, no real insignia and no brand names are shown.
"""
import math

import bpy
import numpy as np
from mathutils import Vector, noise

import loading_scenes
from loading_screen import MOOD, put, water
from loading_scenes import (CAR, CITY, DAY, FACTORIES, FLATS, LORRY, NIGHT, OFFICES, PLANE, SALOONS, SHIP, add, ball, beam, box, conifers, glowing, ground, hazed, headlamps, hills,
                            lathe, light, rod, smoke, stacks, town, trees)
from picture_scenes import Pile, fighting_ship, palm, rough_ground, tank

DUSK = dict(DAY, haze=(0.52, 0.45, 0.42), sun=(-0.75, -0.35, 0.30), sun_colour=(1.0, 0.76, 0.50), sun_power=4.2, exposure=0.5, near=120, far=1500,
            sky=[(0.0, (0.86, 0.62, 0.42)), (0.10, (0.62, 0.54, 0.50)), (0.28, (0.30, 0.37, 0.46)), (1.0, (0.08, 0.14, 0.26))],
            clouds=[(0.44, (0.95, 0.74, 0.56)), (0.60, (0.60, 0.50, 0.48)), (0.75, (0.26, 0.27, 0.32))])


def yard(mood=DUSK, earth=(0.17, 0.155, 0.13), slab=(0.25, 0.24, 0.225), **changes):
    MOOD.update(mood, **changes)
    ground(hazed("yard earth", earth))
    ground(hazed("yard slab", slab, 0.6), (150, 60), (0, 10), 0.03)
    return hazed("steel", (0.19, 0.21, 0.21), 0.5), hazed("dark", (0.045, 0.045, 0.048), 0.6)


def works(name, texture, x, y, turn=0, rng=None, mat=None, scale=CITY, z=0.0):
    put(name, texture, x, y, z, turn, scale)
    if mat:
        for at in stacks(name, texture, x, y, z, turn, scale)[:4]:
            smoke(at, (rng.uniform(60, 100), 30, rng.uniform(55, 85)), 20, 2.4, 13, mat, rng)


def fence(steel, y, x0, x1, step=3.0, high=2.4):
    for x in np.arange(x0, x1, step):
        rod(steel, (x, y, 0), (x, y, high), 0.07)
    for z in (0.3, high / 2, high):
        rod(steel, (x0, y, z), (x1, y, z), 0.035)


def chemicals():
    steel, dark = yard()
    rng = np.random.default_rng(1)
    white = hazed("vapour", (0.62, 0.60, 0.58), 1.0, 900)
    works("cwp_factory_chemical_01", "cwp_factory_02", -30, 150, 0, rng, white, 85)
    works("cwp_factory_chemical_01", "cwp_factory_02", 190, 210, 90, rng, white)
    tankage, band = hazed("tank white", (0.52, 0.52, 0.49), 0.4), hazed("tank band", (0.30, 0.12, 0.07), 0.5)
    for x, y, r in ((52, 58, 11), (80, 66, 11), (62, 88, 11)):
        lathe(tankage, [(r, 0), (r, 12), (r * 0.6, 13.6), (0, 14.4)], 32, (x, y, 0))
        lathe(band, [(r + 0.05, 10.2), (r + 0.05, 11)], 32, (x, y, 0))
    for x, y in ((22, 48), (31, 50)):  # gas spheres
        add("sphere", ball("sphere", tankage, 4), (x, y, 7.5), 0, (4.2, 4.2, 4.2))
        for k in range(6):
            a = k * math.pi / 3
            rod(steel, (x + 4 * math.cos(a), y + 4 * math.sin(a), 0), (x + 4 * math.cos(a), y + 4 * math.sin(a), 7.5), 0.35)
    for z, w in ((4.2, 0.6), (4.9, 0.4), (5.5, 0.4)):  # pipe bridge
        rod(steel, (-80, 34, z), (110, 34, z), w)
    for x in range(-78, 110, 9):
        rod(dark, (x, 33.4, 0), (x, 33.4, 5.6), 0.25)
        rod(dark, (x, 34.7, 0), (x, 34.7, 5.6), 0.25)
        rod(dark, (x, 33.2, 3.8), (x, 34.9, 3.8), 0.2)
    put("cwp_truck_artic_01", "cwp_vehicle_01", 6, 16, 0.05, 68, 6.6)
    return (-22, -34, 7), (18, 60, 12), 30


def oil():
    MOOD.update(DUSK, near=150, far=1600)
    rng = np.random.default_rng(2)
    ground(hazed("desert", (0.30, 0.215, 0.13)))
    steel, dark, red = hazed("steel", (0.12, 0.115, 0.11), 0.6), hazed("dark", (0.045, 0.045, 0.048), 0.6), hazed("pump red", (0.30, 0.075, 0.04), 0.5)
    for x, y, tilt, s in ((9, 24, 0.20, 1.35), (-13, 62, -0.2, 1.35), (30, 72, 0.05, 1.35), (2, 118, 0.2, 1.35), (52, 130, -0.15, 1.35), (-40, 140, 0.1, 1.35)):  # nodding donkeys, side-on
        p = Pile()
        p.box(dark, -4.2, -0.9, 0, 4.4, 0.9, 0.5)
        for a in (-0.8, 0.8):
            p.tube(red, (-1.6, a, 0.5), (0, a * 0.3, 5.2), 0.16, sides=6)
            p.tube(red, (1.6, a, 0.5), (0, a * 0.3, 5.2), 0.16, sides=6)
        c, q = math.cos(tilt), math.sin(tilt)
        p.tube(red, (-4.0 * c, 0, 5.4 - 4.0 * q), (3.2 * c, 0, 5.4 + 3.2 * q), 0.30, sides=6)
        head = (-4.2 * c, 5.4 - 4.2 * q)
        p.prism(red, [(head[0] - 0.7, head[1] - 1.7), (head[0] + 0.3, head[1] - 0.9), (head[0] + 0.3, head[1] + 0.8), (head[0] - 0.3, head[1] + 1.0)], -0.25, 0.25, "y")
        p.tube(dark, (head[0] - 0.6, 0, head[1] - 1.4), (head[0] - 0.6, 0, 0.4), 0.05)
        p.tube(steel, (head[0] - 0.6, 0, 0), (head[0] - 0.6, 0, 1.4), 0.22)
        p.tube(dark, (3.0 * c, 0.4, 5.4 + 3.0 * q), (3.0, 0.4, 1.8), 0.12)
        p.tube(red, (3.0, -0.35, 1.8), (3.0, 0.35, 1.8), 1.1, sides=12)
        p.box(dark, 3.6, -0.6, 0.5, 4.4, 0.6, 1.5)
        p.finish().place(x, y, 0, rng.uniform(-14, 14), s)
    for x, y, high in ((26, 160, 46), (-30, 230, 46), (95, 260, 46)):  # drilling rigs
        for a in (-1, 1):
            for b in (-1, 1):
                rod(steel, (x + a * 4.2, y + b * 4.2, 0), (x + a * 0.9, y + b * 0.9, high), 0.45)
        for k in range(9):
            w, v = 4.2 - 3.3 * k / 9, 4.2 - 3.3 * (k + 1) / 9
            z, u = high * k / 9, high * (k + 1) / 9
            for b in (-1, 1):
                rod(steel, (x - w, y + b * w, z), (x + v, y + b * v, u), 0.2)
                rod(steel, (x + w, y + b * w, z), (x - v, y + b * v, u), 0.2)
                rod(steel, (x - w, y + b * w, z), (x + w, y + b * w, z), 0.22)
        box(dark, x - 7, y - 5, 0, x + 9, y + 5, 4)
    flame = glowing("flare", (1.0, 0.42, 0.08), 12)
    rod(steel, (70, 190, 0), (70, 190, 36), 0.7)
    for k in range(8):
        add("flare", ball("flare", flame, 3, 0.5, 2, k % 4), (70 + k * 0.9, 190, 37 + k * 1.1), 0, (2.0 - k * 0.12,) * 3)
    smoke((78, 190, 47), (70, 20, 30), 22, 1.6, 9, hazed("soot", (0.06, 0.055, 0.05), 1.0, 1200), rng)
    for a in (0.0, 0.9):
        rod(steel, (-70, 14 + a, 0.6), (100, 17 + a, 0.6), 0.5)
    works("cwp_factory_chemical_01", "cwp_factory_02", -120, 420, 0)
    hills(hazed("mesa", (0.27, 0.18, 0.12)), 1500, 150, seed=3.0)
    return (-7, -13, 4.2), (6, 40, 10), 29


def vehicles():
    steel, dark = yard(DAY, near=120, far=1500, exposure=0.2, sun=(-0.65, -0.5, 0.45))
    rng = np.random.default_rng(3)
    line = hazed("line", (0.62, 0.62, 0.60))
    for row in range(8):  # new cars waiting for delivery
        for k in range(-12, 13):
            if rng.random() < 0.95:
                put(SALOONS[(row // 2 + k // 9) % 3], "cwp_vehicle_01", k * 3.0 + 1.5, row * 6.6 + (3 if row % 2 else 0), 0.05, 0, CAR)
            box(line, k * 3.0 - 0.05, row * 6.6 - 2.4, 0.035, k * 3.0 + 0.05, row * 6.6 + 2.4, 0.045)
    put("cwp_factory_vehicle_01", "cwp_factory_01", 0, 210, 0, 0, CITY)
    put("cwp_factory_sawtooth_01", "cwp_factory_01", -230, 230, 0, 0, CITY)
    put("cwp_factory_sawtooth_01", "cwp_factory_01", 230, 240, 0, 0, CITY)
    town(rng, FACTORIES[:2] + FLATS, range(-500, 560, 150), (480, 640), CITY)
    return (-13, -15, 6.0), (4, 40, 7), 28


def aircraft():
    MOOD.update(DUSK, exposure=0.55)
    rng = np.random.default_rng(4)
    ground(hazed("grass", (0.115, 0.125, 0.050)))
    ground(hazed("concrete", (0.34, 0.32, 0.29), 0.45), (240, 80), (0, 40), 0.02)
    seam = hazed("seam", (0.20, 0.19, 0.175))
    for k in range(-30, 31):
        box(seam, k * 8 - 0.06, -40, 0.03, k * 8 + 0.06, 120, 0.035)
    metal, tyre = hazed("undercarriage", (0.45, 0.45, 0.45), 0.4), hazed("tyre", (0.025, 0.025, 0.025))
    for name, x, y, turn, z, legs in (("cwp_airliner_jet_01", 12, 34, -74, 4.1, ((0, -13), (-3.2, 2.5), (3.2, 2.5))), ("cwp_airliner_jet_01", 66, 84, -74, 4.1, ((0, -13), (-3.2, 2.5), (3.2, 2.5))),
                                      ("cwp_airliner_prop_01", -34, 88, -74, 3.4, ((0, -10), (-4.4, 0), (4.4, 0)))):
        put(name, "cwp_airliner_01", x, y, z, turn, PLANE)
        a = math.radians(turn)
        for u, v in legs:
            px, py = x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)
            rod(metal, (px, py, 0.5), (px, py, z - 0.4), 0.28)
            for w in (-0.42, 0.42):
                add("wheel", ball("wheel", tyre, 2), (px + w * math.cos(a), py + w * math.sin(a), 0.58), turn, (0.17, 0.56, 0.56))
    wall, roof, glow = hazed("hangar", (0.30, 0.33, 0.33)), hazed("hangar roof", (0.20, 0.21, 0.21)), glowing("hangar light", (1.0, 0.80, 0.52), 0.9)
    for k in range(-2, 3):  # assembly halls with open doors
        p = Pile()
        p.prism(roof, [(-32, 14), (32, 14), (28, 19), (16, 23), (0, 24.5), (-16, 23), (-28, 19)], 0, 90, "y")
        p.box(wall, -32, 0.5, 0, 32, 90, 14)
        p.box(glow, -25, 0.3, 0, 25, 0.5, 13)
        for a in (-25, -12.5, 12.5, 25):
            p.box(wall, a - 0.5, 0, 0, a + 0.5, 0.6, 13)
        p.finish().place(k * 68 + 20, 135)
    put("cwp_truck_lorry_01", "cwp_vehicle_01", 38, 22, 0.03, 100, LORRY)
    town(rng, FACTORIES[:2] + FLATS, range(-500, 560, 150), (420, 560), CITY)
    return (-14, -14, 3.6), (9, 40, 8.0), 30


def machinery():
    """Inside an engineering works: a long hall with lathes and an overhead crane."""
    MOOD.update(NIGHT, exposure=0.9, sun_power=0.0, near=30, far=170, haze=(0.10, 0.095, 0.085))
    rng = np.random.default_rng(5)
    floor, wall, green, steel, yellow = hazed("floor", (0.13, 0.12, 0.11), 0.35), hazed("wall", (0.24, 0.20, 0.16)), hazed("machine green", (0.09, 0.17, 0.13), 0.45), hazed("steel", (0.40, 0.40, 0.40), 0.25), hazed("crane", (0.52, 0.34, 0.05), 0.5)
    dark, pane = hazed("dark", (0.05, 0.05, 0.055), 0.6), glowing("skylight", (0.80, 0.90, 1.0), 1.1)
    ground(floor, (60, 160), (0, 80))
    p = Pile()
    for s in (-1, 1):
        p.box(wall, min(s * 12, s * 12.5), -20, 0, max(s * 12, s * 12.5), 160, 13)
        for y in range(-20, 160, 8):
            p.box(pane, min(s * 11.9, s * 12), y + 1, 5, max(s * 11.9, s * 12), y + 7, 11)
            p.box(dark, min(s * 11, s * 11.6), y - 0.3, 0, max(s * 11, s * 11.6), y + 0.3, 13)
            for k in range(1, 5):
                p.box(dark, min(s * 11.8, s * 11.9), y + 1 + k * 1.2, 5, max(s * 11.8, s * 11.9), y + 1.08 + k * 1.2, 11)
        p.box(yellow, min(s * 10.4, s * 11.0), -20, 8.3, max(s * 10.4, s * 11.0), 160, 9.0)
    p.box(wall, -12, 160, 0, 12, 161, 16)
    for y in range(-20, 160, 8):
        for a, b in (((-11.5, 13), (0, 16)), ((0, 16), (11.5, 13)), ((-11.5, 13), (11.5, 13)), ((-5.7, 13), (-5.7, 14.5)), ((5.7, 13), (5.7, 14.5)), ((0, 13), (0, 16))):
            p.tube(dark, (a[0], y, a[1]), (b[0], y, b[1]), 0.13, sides=5)
        for s in (-1, 1):
            p.prism(pane if y % 16 else wall, [(s * 1.5, 15.7), (s * 11, 13.2), (s * 11, 13.3), (s * 1.5, 15.8)], y + 0.3, y + 7.7, "y")
    p.box(yellow, -10.7, 41, 8.9, 10.7, 42.2, 10.1)
    p.box(yellow, -10.7, 44, 8.9, 10.7, 45.2, 10.1)
    p.box(dark, 1.5, 41, 10.0, 4.5, 45.2, 11.2)
    p.tube(dark, (3, 43, 10), (3, 43, 5.4), 0.06)
    p.box(steel, 2.2, 41.6, 3.6, 3.8, 44.4, 5.2)
    p.finish().place()
    q = Pile()  # lathe
    q.box(green, -2.4, -0.5, 0, -1.2, 0.5, 1.75)
    q.box(green, 1.3, -0.4, 0, 2.2, 0.4, 0.8)
    q.box(green, -1.3, -0.45, 0.65, 2.3, 0.45, 1.0)
    q.tube(steel, (-1.2, 0, 1.35), (-0.85, 0, 1.35), 0.42, sides=16)
    q.tube(steel, (-0.85, 0, 1.35), (1.5, 0, 1.35), 0.15, sides=12)
    q.box(green, 1.4, -0.3, 1.0, 2.1, 0.3, 1.55)
    q.box(steel, -0.1, -0.7, 1.0, 0.5, 0.3, 1.2)
    q.tube(dark, (0.3, -0.7, 0.8), (0.3, -0.85, 0.8), 0.2)
    q.finish()
    for y in range(3, 110, 6):
        for x in (-7.2, 5.4):
            q.place(x, y, 0, 90 + rng.uniform(-3, 3), 1.25)
        light((0, y * 1.5, 11), (1.0, 0.92, 0.78), 900, 2)
    return (-2.6, -8, 3.0), (1.0, 22, 4.2), 25


def armaments():
    steel, dark = yard(DUSK, (0.20, 0.17, 0.13), (0.27, 0.25, 0.225), exposure=0.45)
    rng = np.random.default_rng(6)
    old = tank(False, (0.095, 0.105, 0.060))
    for row in range(7):
        for k in range(-5, 8):
            old(k * 5.4 + 1.5, row * 11.5 + 3, 0.05, -14, aim=0)
    works("cwp_factory_heavy_01", "cwp_factory_02", 60, 200, 0, rng, hazed("smoke", (0.20, 0.18, 0.17), 1.0, 1000), CITY)
    put("cwp_factory_sawtooth_01", "cwp_factory_01", -165, 190, 0, 0, CITY)
    fence(steel, 92, -90, 110)
    return (-9, -11, 3.7), (5, 26, 4.6), 28


def shipyard():
    MOOD.update(DUSK, exposure=0.45, near=160, far=1700)
    rng = np.random.default_rng(7)
    water((0.018, 0.045, 0.052), 8, 0.6, 4000)
    stone, steel, yellow, red = hazed("quay", (0.22, 0.21, 0.19), 0.6), hazed("crane", (0.15, 0.20, 0.22), 0.5), hazed("gantry", (0.50, 0.30, 0.06), 0.5), hazed("red lead", (0.30, 0.085, 0.050), 0.6)
    box(stone, -400, 60, -3, 500, 900, 2.4)
    box(stone, 62, -40, -3, 500, 60, 2.4)
    for z in (36,):  # gantry crane over the slip
        for x in (-30, 58):
            for y in (120, 142):
                rod(yellow, (x, y, 2.4), (x, y, z), 2.4)
            rod(yellow, (x, 120, z * 0.55), (x, 142, z * 0.55), 1.4)
        box(yellow, -40, 121, z, 70, 128, z + 5)
        box(yellow, -40, 134, z, 70, 141, z + 5)
        box(steel, 8, 119, z + 5, 20, 143, z + 9)
    # Hull on the slip, plated at the stern and still in frames at the bow
    p = Pile()

    def section(t):
        w = 13 * math.sin(math.pi * min(1, 0.22 + 0.62 * t)) ** 0.7 if t < 0.95 else 11
        return [(-w, 17), (-w * 0.97, 8), (-w * 0.6, 1.5), (0, 0), (w * 0.6, 1.5), (w * 0.97, 8), (w, 17)]
    for k in range(17):
        t, u = k / 17, (k + 1) / 17
        a, b = section(t), section(u)
        if k > 4:
            v = [(x, k * 7, z) for x, z in a] + [(x, k * 7 + 7, z) for x, z in b]
            p.add(red, v, [(i, i + 1, i + 8, i + 7) for i in range(6)])
        else:
            for y in (0, 3.5):
                for (xa, za), (xb, zb) in zip(a, a[1:]):
                    p.tube(red, (xa, k * 7 + y, za), (xb, k * 7 + y, zb), 0.28, sides=5)
    p.box(red, -12, 38, 12, 12, 115, 12.4)
    p.finish().place(14, 76, 4.5)
    for x in range(-8, 40, 6):  # scaffolding
        for y in (72, 100, 128):
            rod(steel, (x if y == 72 else (-2 if x < 14 else 31), y + (0 if y == 72 else x * 0.4), 2.4), (x if y == 72 else (-2 if x < 14 else 31), y + (0 if y == 72 else x * 0.4), 23), 0.3)
    for z in (8, 13, 18, 23):
        rod(steel, (-8, 72, z), (36, 72, z), 0.3)
    fighting_ship("destroyer_gun", 44, 0, 0, 176)
    for x, y in ((74, 6), (74, 48), (100, 90), (-60, 100)):
        rod(steel, (x, y, 2.4), (x, y, 34), 2.0)
        rod(steel, (x + 13, y - 3, 34), (x - 36, y + 9, 36), 1.3)
        rod(steel, (x, y, 43), (x - 30, y + 8, 36.5), 0.3)
        rod(steel, (x, y, 34), (x, y, 43), 1.0)
        rod(steel, (x - 28, y + 7.5, 36), (x - 28, y + 7.5, 20), 0.15)
    spark = glowing("welding", (0.75, 0.88, 1.0), 60)
    for x, y, z in ((9, 77, 12), (22, 77, 17), (4, 83, 8)):
        add("spark", ball("spark", spark, 2), (x, y, z), 0, (0.45,) * 3)
        light((x, y - 2, z), (0.7, 0.85, 1.0), 9000, 0.4)
    town(rng, [("cwp_factory_heavy_01", "cwp_factory_02")] + FACTORIES[:2], range(-400, 460, 150), (330, 480), CITY)
    return (-16, -34, 11), (17, 80, 19), 27


def mining():
    steel, dark = yard(DUSK, (0.15, 0.125, 0.10), (0.16, 0.14, 0.12))
    rng = np.random.default_rng(8)
    brick, grit = hazed("brick", (0.26, 0.12, 0.075)), hazed("spoil", (0.095, 0.088, 0.085))
    for x, y, high in ((20, 62, 34), (62, 104, 30)):  # headframes
        for a in (-3, 3):
            for b in (-3, 3):
                rod(steel, (x + a, y + b, 0), (x + a * 0.8, y + b * 0.8, high), 0.6)
            rod(steel, (x + a * 0.8, y - 2, high * 0.92), (x + a * 0.8 + 0.0, y - 22, 0), 0.7)
        for k in range(7):
            for b in (-3, 3):
                rod(steel, (x - 3, y + b, k * high / 7), (x + 3, y + b, (k + 1) * high / 7), 0.25)
                rod(steel, (x - 3, y + b, k * high / 7), (x + 3, y + b, k * high / 7), 0.25)
        box(steel, x - 4, y - 4, high - 0.5, x + 4, y + 4, high)
        for s in (-1.3, 1.3):  # winding wheels
            for k in range(20):
                a, b = k * math.pi / 10, (k + 1) * math.pi / 10
                rod(dark, (x + s, y + 3 * math.cos(a), high + 3.4 + 3 * math.sin(a)), (x + s, y + 3 * math.cos(b), high + 3.4 + 3 * math.sin(b)), 0.35)
            for k in range(6):
                a = k * math.pi / 3
                rod(dark, (x + s, y, high + 3.4), (x + s, y + 3 * math.cos(a), high + 3.4 + 3 * math.sin(a)), 0.14)
            rod(dark, (x + s, y - 2.9, high + 3.8), (x + s, y - 34, 7), 0.10)
        box(brick, x - 7, y - 42, 0, x + 7, y - 30, 8)
        for k in range(-2, 3):
            box(glowing("winding house", (1.0, 0.74, 0.42), 0.8), x + k * 2.6 - 0.7, y - 42.1, 2, x + k * 2.6 + 0.7, y - 42, 6)
    box(brick, -34, 74, 0, -8, 100, 22)
    box(steel, -34.5, 73.5, 22, -7.5, 100.5, 23)
    for k in range(5):
        for z in (4, 10, 16):
            box(dark, -32 + k * 5, 73.9, z, -29.5 + k * 5, 74, z + 3.4)
    rod(steel, (-10, 86, 19), (15, 64, 8), 3.0)
    rod(steel, (-32, 90, 21), (-95, 130, 52), 2.6)
    for x, y, high, wide in ((-110, 160, 62, 120), (40, 260, 85, 170), (190, 230, 60, 130)):  # spoil heaps
        v = [(x + wide * r * math.cos(a * math.pi / 14) * (1 + 0.1 * noise.noise((a, r * 3, x))), y + wide * r * math.sin(a * math.pi / 14), high * (1 - r) ** 1.05 + 1.5 * noise.noise((a * 0.7, r * 6, x))) for r in np.linspace(0.02, 1, 9) for a in range(28)]
        add("heap", loading_scenes.shape("heap", v, [(j * 28 + i, j * 28 + (i + 1) % 28, (j + 1) * 28 + (i + 1) % 28, (j + 1) * 28 + i) for j in range(8) for i in range(28)], grit, True))
    rail = hazed("rail", (0.30, 0.28, 0.26), 0.3)
    for x in (-6, -4.5, 0, 1.5):
        box(rail, x - 0.06, -40, 0.05, x + 0.06, 60, 0.2)
    for k in range(5):  # tubs of coal
        q = Pile()
        q.prism(dark, [(-1.1, 0.7), (1.1, 0.7), (1.4, 2.3), (-1.4, 2.3)], -2.1, 2.1, "y")
        q.dome(grit, 0, 0, 2.2, 1.3, 2.0, 0.8, 12, 4)
        for a in (-1.2, 1.2):
            q.tube(steel, (-0.8, a, 0.55), (0.8, a, 0.55), 0.42)
        q.finish().place(0.75, 4 + k * 4.8, 0.1)
    return (-15, -26, 5.0), (12, 40, 15), 28


def power():
    MOOD.update(DUSK, near=250, far=2400, exposure=0.55)
    rng = np.random.default_rng(9)
    ground(hazed("field", (0.13, 0.155, 0.065)))
    shell, steel, white = hazed("tower", (0.42, 0.40, 0.37)), hazed("pylon", (0.20, 0.21, 0.21), 0.5), hazed("vapour", (0.72, 0.68, 0.64), 1.0, 1900)
    for x, y in ((60, 330), (165, 350), (110, 440), (215, 460)):
        rows = [(44 * math.sqrt(1 + ((z - 78) / 62) ** 2) * 0.62, z) for z in np.linspace(6, 108, 14)]
        lathe(shell, rows, 40, (x, y, 0))
        for k in range(30):
            a = k * math.pi / 15
            r = rows[0][0]
            rod(shell, (x + (r + 2) * math.cos(a), y + (r + 2) * math.sin(a), 0), (x + r * math.cos(a), y + r * math.sin(a), 6.5), 0.9)
        smoke((x, y, 112), (90, 30, 95), 26, 20, 26, white, rng)
    box(hazed("turbine hall", (0.30, 0.27, 0.24)), -110, 380, 0, 20, 430, 38)
    box(hazed("boiler house", (0.24, 0.22, 0.21)), -100, 430, 0, 10, 470, 62)
    lathe(shell, [(7, 0), (4.6, 150)], 24, (-40, 500, 0))
    smoke((-40, 500, 153), (120, 30, 60), 26, 6, 20, white, rng)
    for k in range(-1, 6):  # pylons marching to the works
        x, y = 34 - k * 9, 48 + k * 62
        for a in (-1, 1):
            for b in (-1, 1):
                rod(steel, (x + a * 4, y + b * 4, 0), (x + a * 0.9, y + b * 0.9, 26), 0.32)
                rod(steel, (x + a * 0.9, y + b * 0.9, 26), (x, y, 44), 0.26)
        for j in range(5):
            w, v = 4 - 3.1 * j / 5, 4 - 3.1 * (j + 1) / 5
            for b in (-1, 1):
                rod(steel, (x - w, y + b * w, 26 * j / 5), (x + v, y + b * v, 26 * (j + 1) / 5), 0.17)
                rod(steel, (x + w, y + b * w, 26 * j / 5), (x - v, y + b * v, 26 * (j + 1) / 5), 0.17)
        for z, w in ((27, 9), (33, 7), (39, 5)):
            rod(steel, (x - w, y, z), (x + w, y, z), 0.4)
            for s in (-1, 1):
                for j in range(8):
                    t, u = j / 8, (j + 1) / 8
                    rod(steel, (x + s * w - 9 * t, y + 62 * t, z - 1.2 - 14 * t * (1 - t)), (x + s * w - 9 * u, y + 62 * u, z - 1.2 - 14 * u * (1 - u)), 0.09)
    trees([(rng.uniform(-150, 220), rng.uniform(120, 300)) for _ in range(90)], rng, low=3, high=5)
    return (-26, -40, 6), (38, 200, 52), 27


def electronics():
    """A clean, low plant in a green park."""
    MOOD.update(DAY, near=150, far=1700, exposure=0.15, sun=(-0.6, -0.55, 0.5))
    rng = np.random.default_rng(10)
    ground(hazed("lawn", (0.095, 0.165, 0.045)))
    white, glass, frame, dark = hazed("panel", (0.62, 0.63, 0.62), 0.4), hazed("glass", (0.04, 0.10, 0.13), 0.06), hazed("frame", (0.20, 0.22, 0.23), 0.4), hazed("tar", (0.10, 0.10, 0.105))
    p = Pile()
    for x0, x1, y0, y1, high in ((-36, 62, 60, 130, 12), (20, 58, 40, 60, 16)):
        p.box(white, x0, y0, 0, x1, y1, high)
        for z in range(1, int(high) - 2, 4):
            p.box(glass, x0 + 1, y0 - 0.1, z, x1 - 1, y0, z + 2.6)
            p.box(glass, x0 - 0.1, y0 + 1, z, x0, y1 - 1, z + 2.6)
            for x in np.arange(x0 + 1, x1, 2.4):
                p.box(frame, x - 0.07, y0 - 0.2, z, x + 0.07, y0, z + 2.6)
        p.box(white, x0 - 0.6, y0 - 0.6, high, x1 + 0.6, y1 + 0.6, high + 0.9)
    for k in range(7):
        p.box(frame, -28 + k * 12, 80, 12.9, -22 + k * 12, 88, 16)
        p.tube(white, (-25 + k * 12, 100, 12.9), (-25 + k * 12, 100, 18), 1.4, sides=14)
    p.box(white, 26, 32, 5, 50, 41, 5.6)
    for x in (27, 38, 49):
        p.tube(white, (x, 33, 0), (x, 33, 5), 0.3)
    p.finish().place()
    ground(dark, (70, 8), (15, 20), 0.05)
    for k, x in enumerate(range(-30, 60, 4)):
        if rng.random() < 0.6:
            put(SALOONS[k % 3], "cwp_vehicle_01", x, 25, 0.06, 0, CAR)
    trees([(rng.uniform(-70, 100), rng.choice([rng.uniform(2, 10), rng.uniform(31, 37)])) for _ in range(12)], rng)
    trees([(rng.uniform(-240, 260), rng.uniform(150, 300)) for _ in range(120)], rng, low=3, high=5)
    hills(hazed("hill", (0.13, 0.17, 0.09)), 1900, 230, seed=7.0)
    return (-14, -22, 5), (20, 50, 8), 28


def computers():
    """A machine room of the 1960s."""
    MOOD.update(NIGHT, exposure=0.8, sun_power=0.0, near=16, far=70, haze=(0.10, 0.12, 0.13))
    rng = np.random.default_rng(11)
    ground(hazed("tiles", (0.30, 0.31, 0.31), 0.12), (20, 40), (0, 20))
    wall, blue, grey, dark, reel = hazed("wall", (0.34, 0.36, 0.36)), hazed("cabinet blue", (0.045, 0.13, 0.21), 0.3), hazed("cabinet grey", (0.42, 0.43, 0.42), 0.3), hazed("dark", (0.025, 0.028, 0.032), 0.3), hazed("reel", (0.50, 0.42, 0.32), 0.3)
    tube, p = glowing("strip light", (0.86, 0.95, 1.0), 5), Pile()
    p.box(wall, -7, 24, 0, 7, 24.2, 3.2)
    for s in (-1, 1):
        p.box(wall, min(s * 6.8, s * 7), -8, 0, max(s * 6.8, s * 7), 24, 3.2)
    p.box(wall, -7, -8, 3.2, 7, 24, 3.3)
    for y in range(-6, 24, 3):
        for x in (-3.6, 0, 3.6):
            p.box(tube, x - 0.7, y - 0.12, 3.14, x + 0.7, y + 0.12, 3.2)
    for k in range(17):
        p.box(dark, -6.8, k * 1.4 - 0.004, 0.001, 6.8, k * 1.4 + 0.004, 0.002)
    lamps = [glowing("lamp %d" % i, c, 4) for i, c in enumerate(((1.0, 0.25, 0.08), (1.0, 0.70, 0.20), (0.30, 1.0, 0.45)))]
    for s in (-1, 1):
        for k in range(15):  # tape drives and cabinets along both sides
            y, x = 0.5 + k * 1.35, s * 4.4
            p.box(blue if k % 5 != 3 else grey, x - 0.45, y, 0.08, x + 0.45, y + 1.2, 2.05)
            face = x - s * 0.46
            if k % 5 < 3:
                p.box(dark, min(face, face - s * 0.02), y + 0.1, 0.95, max(face, face - s * 0.02), y + 1.1, 1.95)
                for a in (0.34, 0.86):
                    p.tube(reel, (face - s * 0.02, y + a, 1.55), (face - s * 0.05, y + a, 1.55), 0.22, sides=20)
                    p.tube(dark, (face - s * 0.05, y + a, 1.55), (face - s * 0.06, y + a, 1.55), 0.08, sides=12)
            else:
                for i in range(9):
                    for j in range(5):
                        if rng.random() < 0.55:
                            p.box(lamps[int(rng.integers(3))], min(face, face - s * 0.02), y + 0.15 + i * 0.105, 1.2 + j * 0.13, max(face, face - s * 0.02), y + 0.19 + i * 0.105, 1.24 + j * 0.13)
    p.box(grey, 0.2, 4.6, 0.68, 2.9, 5.6, 0.76)  # console
    p.box(blue, 0.3, 4.8, 0, 0.9, 5.5, 0.68)
    p.box(blue, 2.2, 4.8, 0, 2.8, 5.5, 0.68)
    p.prism(blue, [(5.35, 0.76), (5.75, 0.76), (5.75, 1.45), (5.55, 1.45)], 0.3, 2.8)
    for i in range(20):
        for j in range(4):
            if rng.random() < 0.6:
                p.box(lamps[int(rng.integers(3))], 0.45 + i * 0.115, 5.36 + j * 0.045, 0.88 + j * 0.14, 0.49 + i * 0.115, 5.38 + j * 0.045, 0.92 + j * 0.14)
    p.box(dark, 1.3, 3.7, 0.42, 1.8, 4.2, 0.50)
    p.box(dark, 1.3, 3.65, 0.6, 1.8, 3.72, 1.0)
    p.tube(dark, (1.55, 3.95, 0), (1.55, 3.95, 0.42), 0.04)
    p.finish().place()
    for y in range(0, 24, 4):
        light((0, y, 2.9), (0.88, 0.95, 1.0), 45, 0.6)
    return (-1.2, -1.6, 1.75), (0.7, 7, 1.25), 25


def laboratory():
    """Pharmaceuticals: a bench with glassware and stainless vessels."""
    MOOD.update(NIGHT, exposure=0.8, sun_power=0.0, near=14, far=60, haze=(0.12, 0.13, 0.13))
    rng = np.random.default_rng(12)
    ground(hazed("tiles", (0.36, 0.37, 0.36), 0.15), (20, 40), (0, 20))
    wall, bench, steel, dark = hazed("wall", (0.44, 0.46, 0.44)), hazed("bench", (0.30, 0.31, 0.30), 0.3), hazed("steel", (0.52, 0.53, 0.54), 0.14), hazed("dark", (0.05, 0.05, 0.055), 0.4)
    tube, p = glowing("strip light", (0.90, 0.97, 1.0), 5), Pile()
    p.box(wall, -7, 16, 0, 7, 16.2, 3.6)
    for s in (-1, 1):
        p.box(wall, min(s * 6.8, s * 7), -8, 0, max(s * 6.8, s * 7), 16, 3.6)
    p.box(wall, -7, -8, 3.6, 7, 16, 3.7)
    for y in range(-6, 16, 3):
        for x in (-3, 3):
            p.box(tube, x - 0.8, y - 0.1, 3.5, x + 0.8, y + 0.1, 3.6)
    for k in range(5):  # vessels with domed ends
        x, y = 4.7, 3 + k * 2.6
        p.tube(steel, (x, y, 0.8), (x, y, 2.4), 0.95, sides=28)
        p.dome(steel, x, y, 2.4, 0.95, 0.95, 0.4, 28, 5)
        for a in range(4):
            c, s = math.cos(a * math.pi / 2 + 0.7), math.sin(a * math.pi / 2 + 0.7)
            p.tube(steel, (x + 0.8 * c, y + 0.8 * s, 0), (x + 0.8 * c, y + 0.8 * s, 0.85), 0.05)
        p.tube(steel, (x, y, 2.8), (x, y, 3.2), 0.07)
        p.tube(steel, (x, y, 3.2), (x, y + 2.6, 3.2), 0.05)
        p.tube(dark, (x - 0.96, y, 1.9), (x - 1.0, y, 1.9), 0.13, sides=16)
    p.box(bench, -0.6, 1.0, 0.86, 1.5, 13, 0.94)
    p.box(wall, -0.5, 1.1, 0, 1.4, 12.9, 0.86)
    p.box(steel, 0.42, 1.4, 1.45, 0.48, 12.6, 1.48)
    p.box(bench, 0.25, 1.2, 1.5, 0.65, 12.8, 1.54)
    colours = [glowing("liquid %d" % i, c, 0.35) for i, c in enumerate(((0.85, 0.42, 0.06), (0.10, 0.45, 0.60), (0.20, 0.55, 0.22), (0.70, 0.12, 0.10)))]
    glass = hazed("glassware", (0.55, 0.62, 0.62), 0.05)
    for k in range(70):
        y = rng.uniform(1.3, 12.6)
        low = rng.random() < 0.55
        x, z = (rng.choice([rng.uniform(-0.45, 0.1), rng.uniform(0.8, 1.35)]), 0.94) if low else (rng.uniform(0.32, 0.58), 1.54)
        c = colours[int(rng.integers(4))]
        if rng.random() < 0.5:  # flask
            p.tube(c, (x, y, z), (x, y, z + 0.09), 0.075, 0.045, 14)
            p.tube(glass, (x, y, z + 0.09), (x, y, z + 0.15), 0.045, 0.022, 14)
            p.tube(glass, (x, y, z + 0.15), (x, y, z + 0.22), 0.022, 0.026, 12)
        else:
            p.tube(c, (x, y, z), (x, y, z + 0.13), 0.05, sides=12)
            p.tube(dark, (x, y, z + 0.13), (x, y, z + 0.17), 0.026, sides=10)
    p.finish().place()
    for y in range(0, 16, 4):
        light((0, y, 3.2), (0.92, 0.97, 1.0), 50, 0.6)
    return (-1.7, -1.5, 1.95), (1.0, 5, 1.20), 26


def textiles():
    """A weaving shed with rows of looms."""
    MOOD.update(NIGHT, exposure=0.85, sun_power=0.0, near=20, far=110, haze=(0.13, 0.12, 0.10))
    rng = np.random.default_rng(13)
    ground(hazed("boards", (0.16, 0.11, 0.07), 0.4), (40, 100), (0, 50))
    iron, wall, pane = hazed("loom", (0.06, 0.085, 0.075), 0.45), hazed("wall", (0.40, 0.37, 0.31)), glowing("north light", (0.85, 0.93, 1.0), 1.5)
    cloth = [hazed("cloth %d" % i, c, 0.95) for i, c in enumerate(((0.55, 0.52, 0.44), (0.42, 0.08, 0.06), (0.07, 0.17, 0.32), (0.52, 0.36, 0.09)))]
    thread, p = hazed("thread", (0.60, 0.57, 0.50)), Pile()
    p.box(wall, -26, 90, 0, 26, 91, 8)
    for x in (-26.3, 26):
        p.box(wall, x, -12, 0, x + 0.3, 90, 8)
    for k in range(-2, 16):  # saw-tooth roof
        y = k * 6
        p.add(pane, [(-26, y, 4.8), (26, y, 4.8), (26, y + 1.6, 7.4), (-26, y + 1.6, 7.4)], [(0, 1, 2, 3)])
        p.add(wall, [(-26, y + 1.6, 7.4), (26, y + 1.6, 7.4), (26, y + 6, 4.8), (-26, y + 6, 4.8)], [(0, 1, 2, 3)])
        p.tube(iron, (-26, y, 4.75), (26, y, 4.75), 0.10, sides=6)
        for x in (-18.5, -7.5, 3.6, 14.7):
            p.tube(iron, (x, y, 0), (x, y, 4.75), 0.08, sides=8)
    p.finish().place()
    kinds = []
    for c in cloth:
        q = Pile()
        for s in (-1.25, 1.25):
            q.box(iron, s - 0.08, -0.8, 0, s + 0.08, 0.9, 1.05)
            q.box(iron, s - 0.06, 0.1, 1.05, s + 0.06, 0.3, 1.85)
        q.box(iron, -1.3, 0.1, 1.75, 1.3, 0.3, 1.9)
        q.tube(c, (-1.15, -0.7, 0.55), (1.15, -0.7, 0.55), 0.28, sides=16)
        q.add(c, [(-1.1, -0.75, 0.95), (1.1, -0.75, 0.95), (1.1, 0.05, 1.05), (-1.1, 0.05, 1.05)], [(0, 1, 2, 3)])
        q.box(iron, -1.2, 0.0, 0.95, 1.2, 0.1, 1.35)
        for k in range(22):
            q.tube(thread, (-1.05 + k * 0.1, 0.1, 1.08), (-1.05 + k * 0.1, 0.95, 0.9), 0.006, sides=3)
        q.tube(thread, (-1.15, 1.0, 0.6), (1.15, 1.0, 0.6), 0.34, sides=16)
        kinds.append(q.finish())
    for row in range(26):
        for k in range(-5, 7):
            kinds[(k + 6) // 3 % 4].place(k * 3.7 + (0.9 if k > 0 else -0.9), 1.5 + row * 3.2, 0, 0)
    for y in range(0, 80, 8):
        light((0, y, 4.4), (1.0, 0.95, 0.85), 260, 1)
    return (-0.6, -3.6, 2.7), (2.2, 12, 1.5), 24


def food():
    steel, dark = yard(DAY, (0.21, 0.19, 0.10), near=130, far=1500, exposure=0.15, sun=(-0.65, -0.5, 0.42))
    rng = np.random.default_rng(14)
    silo, cap, brick = hazed("silo", (0.56, 0.54, 0.49), 0.6), hazed("cap", (0.36, 0.37, 0.37), 0.4), hazed("brick", (0.34, 0.17, 0.11))
    for r in range(2):  # grain silos
        for k in range(7):
            lathe(silo, [(5, 0), (5, 34), (0, 35)], 28, (2 + k * 9.6, 66 + r * 9.6, 0))
    box(cap, -4, 66, 35, 66, 75, 40)
    box(silo, -12, 60, 0, -3, 80, 50)
    for z in range(6, 48, 6):
        box(dark, -9.5, 59.9, z, -5.5, 60, z + 2.5)
    rod(steel, (-12, 66, 46), (-44, 60, 14), 1.8)
    box(brick, -62, 52, 0, -34, 90, 16)
    for k in range(6):
        for z in (3, 9):
            box(hazed("pane", (0.05, 0.08, 0.10), 0.1), -60 + k * 4.5, 51.9, z, -57 + k * 4.5, 52, z + 4)
    for x, y, turn in ((4, 22, 75), (22, 27, 75), (42, 32, 75)):
        put("cwp_truck_artic_01", "cwp_vehicle_01", x, y, 0.05, turn, 6.6)
    wheat = hazed("wheat", (0.42, 0.30, 0.09))
    ground(wheat, (400, 60), (0, 170), 0.6)
    trees([(rng.uniform(-200, 240), rng.uniform(230, 330)) for _ in range(90)], rng, low=3, high=5)
    return (-20, -28, 4.5), (14, 45, 17), 28


def grain():
    """Tractor and combine country."""
    MOOD.update(DAY, haze=(0.66, 0.62, 0.52), sun=(-0.7, -0.35, 0.34), sun_colour=(1.0, 0.82, 0.55), near=120, far=1500, exposure=0.2)
    rng = np.random.default_rng(15)
    ground(hazed("stubble", (0.36, 0.26, 0.10)))
    ripe = [hazed("ripe %d" % i, c, 1.0) for i, c in enumerate(((0.52, 0.36, 0.10), (0.44, 0.30, 0.085), (0.60, 0.44, 0.15)))]
    verts, faces = [[], [], []], [[], [], []]
    for _ in range(60000):  # standing crop to the right of the machine
        y = 3 + 130 * rng.random() ** 1.6
        x = rng.uniform(-60, 1.5 + y * 0.0)
        i = int(rng.integers(3))
        n, w, h = len(verts[i]), 0.05 + y * 0.0015, rng.uniform(0.75, 1.1)
        lean = rng.uniform(-0.2, 0.2)
        verts[i] += [(x - w, y, 0), (x + w, y, 0), (x + lean, y + lean, h)]
        faces[i].append((n, n + 1, n + 2))
    for i in range(3):
        add("crop", loading_scenes.shape("crop", verts[i], faces[i], ripe[i]))
    red, dark, glass, steel = hazed("harvester", (0.46, 0.055, 0.030), 0.4), hazed("tyre", (0.03, 0.03, 0.03)), hazed("cab", (0.04, 0.07, 0.08), 0.1), hazed("steel", (0.35, 0.34, 0.32), 0.4)
    p = Pile()  # combine, front at -y
    p.box(red, -1.6, -1.2, 1.3, 1.6, 4.6, 3.6)
    p.prism(red, [(4.6, 1.6), (6.0, 1.6), (5.6, 3.1), (4.6, 3.6)], -1.6, 1.6)
    p.box(glass, -1.1, -2.7, 2.2, 1.1, -1.2, 3.9)
    p.box(red, -1.3, -2.9, 3.9, 1.3, -0.9, 4.1)
    p.prism(red, [(-4.4, 0.4), (-1.2, 1.4), (-1.2, 2.2), (-4.4, 1.1)], -0.8, 0.8)
    p.box(red, -3.4, -4.7, 0.25, 3.4, -4.3, 1.25)
    for s in (-3.4, 3.4):
        p.box(red, s - 0.06, -6.0, 0.25, s + 0.06, -4.3, 1.1)
    for k in range(6):
        a = k * math.pi / 3
        y, z = -5.6 + 0.75 * math.cos(a), 1.3 + 0.75 * math.sin(a)
        p.tube(steel, (-3.3, y, z), (3.3, y, z), 0.05)
        for s in (-3.3, 0, 3.3):
            p.tube(steel, (s, -5.6, 1.3), (s, y, z), 0.04)
    for s in (-1, 1):
        p.tube(dark, (s * 1.35, -1.0, 1.05), (s * 2.05, -1.0, 1.05), 1.05, sides=24)
        p.tube(red, (s * 1.33, -1.0, 1.05), (s * 2.08, -1.0, 1.05), 0.5, sides=16)
        p.tube(dark, (s * 1.2, 4.6, 0.6), (s * 1.6, 4.6, 0.6), 0.6, sides=20)
    p.tube(red, (1.5, 1.5, 3.4), (4.6, 2.2, 4.3), 0.24)
    p.finish().place(3.2, 17, 0, -24, 1.15)
    smoke((4, 22, 0.6), (5, 14, 1.5), 22, 0.5, 2.2, hazed("chaff", (0.60, 0.49, 0.30), 1.0), rng)
    put("cwp_truck_lorry_01", "cwp_vehicle_01", 17, 28, 0, -22, LORRY)
    p = Pile()  # farm beyond
    barn, roof, silo = hazed("barn", (0.30, 0.085, 0.055)), hazed("barn roof", (0.17, 0.16, 0.15)), hazed("silo", (0.56, 0.55, 0.52), 0.4)
    p.box(barn, 0, 0, 0, 14, 24, 6)
    p.prism(roof, [(-0.6, 6), (14.6, 6), (12, 9), (7, 11), (2, 9)], -0.5, 24.5, "y")
    for k in range(3):
        p.tube(silo, (20 + k * 7, 6, 0), (20 + k * 7, 6, 15), 3, sides=22)
        p.dome(silo, 20 + k * 7, 6, 15, 3, 3, 2.4, 22, 5)
    p.finish().place(14, 118, 0, 8)
    trees([(rng.uniform(-200, 240), rng.uniform(150, 260)) for _ in range(80)], rng, low=3, high=5)
    return (-5.5, -8, 3.4), (3.4, 22, 3.6), 30


def livestock():
    MOOD.update(DAY, haze=(0.62, 0.66, 0.66), sun=(-0.65, -0.45, 0.42), near=110, far=1300, exposure=0.2)
    rng = np.random.default_rng(16)

    def land(x, y):
        return 1.8 * noise.noise((x / 45, y / 45, 0)) + max(0, y - 60) * 0.03
    ground(hazed("pasture", (0.10, 0.17, 0.045)), (420, 420), (0, 380), 0, 200, land)
    hides = [(hazed("hide %d" % i, c, 0.8), hazed("patch %d" % i, d, 0.8)) for i, (c, d) in enumerate((((0.22, 0.085, 0.040), (0.60, 0.56, 0.50)), ((0.60, 0.57, 0.52), (0.03, 0.028, 0.026)), ((0.035, 0.030, 0.028), (0.60, 0.57, 0.52))))]
    horn, dark, udder = hazed("horn", (0.50, 0.44, 0.33), 0.5), hazed("muzzle", (0.030, 0.024, 0.022), 0.4), hazed("udder", (0.50, 0.29, 0.24), 0.7)
    kinds = []
    for main, patch in hides:
        for down in (0, 1):  # grazing or looking up; side-on along x
            p = Pile()
            rows = [(-1.05, 0.10, 1.25, 0.10), (-0.95, 0.30, 1.10, 0.34), (-0.4, 0.38, 1.02, 0.42), (0.2, 0.40, 1.00, 0.44), (0.75, 0.33, 1.08, 0.38), (1.05, 0.20, 1.18, 0.25)]
            v = [(x, w * math.cos(a * math.pi / 6), z + h * math.sin(a * math.pi / 6)) for x, w, z, h in rows for a in range(12)]
            p.add(main, v, [(j * 12 + a, j * 12 + (a + 1) % 12, j * 12 + 12 + (a + 1) % 12, j * 12 + 12 + a) for j in range(5) for a in range(12)] + [tuple(range(60, 72))], True)
            head = (1.62, 0.26) if down else (1.72, 1.62)
            p.tube(main, (0.95, 0, 1.22), (head[0] - 0.18, 0, head[1] + 0.12), 0.26, 0.15, 10)
            p.tube(patch, (head[0] - 0.25, 0, head[1] + 0.12), (head[0] + 0.22, 0, head[1] - 0.12), 0.16, 0.10, 10)
            for s in (-1, 1):
                p.tube(main, (head[0] - 0.22, s * 0.1, head[1] + 0.18), (head[0] - 0.30, s * 0.30, head[1] + 0.20), 0.05, 0.02, 6)
                for x in (-0.82, 0.74):
                    p.tube(main, (x, s * 0.22, 0.95), (x + 0.04, s * 0.22, 0.45), 0.13, 0.07, 8)
                    p.tube(patch, (x + 0.04, s * 0.22, 0.45), (x, s * 0.22, 0.0), 0.06, 0.07, 8)
            for s in (-1, 1):
                p.tube(horn, (head[0] - 0.20, s * 0.08, head[1] + 0.24), (head[0] - 0.14, s * 0.24, head[1] + 0.42), 0.035, 0.012, 6)
                p.tube(dark, (head[0] - 0.04, s * 0.10, head[1] + 0.06), (head[0] - 0.04, s * 0.150, head[1] + 0.07), 0.028, sides=8)
            p.tube(dark, (head[0] + 0.16, 0, head[1] - 0.09), (head[0] + 0.235, 0, head[1] - 0.13), 0.105, 0.085, 10)  # muzzle
            p.dome(udder, -0.55, 0, 0.62, 0.20, 0.17, -0.18, 10, 4)
            p.tube(main, (-1.02, 0, 1.38), (-1.15, 0, 0.55), 0.035, sides=5)
            kinds.append(p.finish())
    for x, y, turn, kind in ((1.8, 5, 195, 1), (6.2, 9, 20, 0), (-3, 12, 170, 4), (11, 15, 200, 1), (3.5, 17, 10, 3)):
        kinds[kind].place(x, y, land(x, y) - 0.02, turn, 1.15)
    for _ in range(55):
        x, y = rng.uniform(-50, 70), rng.uniform(22, 130)
        kinds[int(rng.integers(6))].place(x, y, land(x, y) - 0.02, rng.uniform(0, 360), 1.15)
    wood = hazed("fence", (0.23, 0.19, 0.15))
    for k in range(-30, 40):
        a, b = k * 3.2, (k + 1) * 3.2
        rod(wood, (a, 3 + a * 0.02 - 3.4, land(a, 0) - 0.2), (a, 3 + a * 0.02 - 3.4, land(a, 0) + 1.25), 0.14) if a > 4.5 else None
        for z in (0.55, 1.05):
            rod(wood, (a, 3 + a * 0.02 - 3.4, land(a, 0) + z), (b, 3 + b * 0.02 - 3.4, land(b, 0) + z), 0.09) if a > 4.5 else None
    trees([(rng.uniform(-220, 260), rng.uniform(150, 280)) for _ in range(120)], rng, low=3, high=6)
    hills(hazed("hill", (0.11, 0.17, 0.075)), 1300, 260, seed=9.0)
    return (-1.6, -6.5, 2.3), (2.8, 14, 1.9), 28


def plantation():
    MOOD.update(DAY, haze=(0.34, 0.44, 0.50), sun=(-0.55, -0.45, 0.55), near=110, far=1300, exposure=0.2)
    rng = np.random.default_rng(17)

    def land(x, y):
        return 0.10 * max(0, y - 20) + 7 * noise.noise((x / 110, y / 110, 2)) * min(1, max(0, y - 10) / 40)
    ground(hazed("red earth", (0.30, 0.135, 0.065)), (300, 300), (0, 280), 0, 200, land)
    leaf = [ball("bush", hazed("bush %d" % i, c), 3, 0.7, 2.6, i) for i, c in enumerate(((0.050, 0.115, 0.030), (0.065, 0.14, 0.035), (0.080, 0.16, 0.045)))]
    for row in range(70):  # contour rows of bushes
        for k in range(-70, 100):
            y = 1 + row * 2.6
            x = k * 1.25 + (row % 2) * 0.6
            if abs(x - 1.5 - 0.15 * y) < 1.8 or abs(x) > 14 + y * 0.9:
                continue
            s = rng.uniform(0.62, 0.85)
            add("bush", leaf[int(rng.integers(3))], (x, y + 0.6 * math.sin(x * 0.12), land(x, y) + 0.45), rng.uniform(0, 360), (s, s, s * 0.95))
    bark, frond = hazed("palm", (0.20, 0.15, 0.10)), hazed("frond", (0.055, 0.12, 0.030))
    for x, y in ((8.5, 14), (13, 26), (-9, 34), (19, 44), (4, 60), (30, 62), (-22, 66), (42, 90), (14, 96)):
        palm(x, y, land(x, y), rng.uniform(9, 13), rng.uniform(-1.5, 1.5), rng, bark, frond)
    p = Pile()  # drying sheds
    wall, tin = hazed("shed", (0.50, 0.46, 0.38)), hazed("tin", (0.36, 0.17, 0.10), 0.5)
    for k in range(3):
        p.box(wall, k * 17, 0, -4, k * 17 + 14, 26, 5)
        p.prism(tin, [(k * 17 - 1, 5), (k * 17 + 15, 5), (k * 17 + 7, 9)], -1, 27, "y")
        for a in range(3):
            p.box(hazed("shade", (0.03, 0.03, 0.03)), k * 17 + 1.5 + a * 4.2, -0.1, 0, k * 17 + 4 + a * 4.2, 0, 3.4)
    p.finish().place(18, 112, land(30, 118), -6)
    put("cwp_truck_lorry_01", "cwp_vehicle_01", 5.1, 24, land(5.1, 24) + 0.05, 172, LORRY)
    hills(hazed("mountain", (0.075, 0.14, 0.070)), 1300, 420, seed=4.0, deep=700)
    return (-1.5, -8, 4.6), (4.2, 26, 5.5), 27


def fishing():
    MOOD.update(DUSK, near=100, far=1300, exposure=0.5)
    rng = np.random.default_rng(18)
    water((0.020, 0.050, 0.056), 6, 0.7, 4000)
    stone, wood, dark = hazed("quay", (0.24, 0.23, 0.21), 0.6), hazed("wood", (0.22, 0.15, 0.09)), hazed("dark", (0.04, 0.04, 0.042))
    hulls = [hazed("hull %d" % i, c, 0.5) for i, c in enumerate(((0.05, 0.17, 0.27), (0.34, 0.06, 0.04), (0.06, 0.21, 0.13), (0.10, 0.10, 0.11)))]
    white, cream, red, rope = hazed("wheelhouse", (0.62, 0.61, 0.57), 0.5), hazed("mast", (0.52, 0.38, 0.16), 0.5), hazed("bottom", (0.26, 0.05, 0.035)), hazed("rope", (0.10, 0.10, 0.10))
    boats = []
    for hull in hulls:  # trawler, bow at -y
        p, rows = Pile(), [(-9.5, 0.15, 3.6), (-7.5, 1.5, 3.1), (-4, 2.6, 2.4), (1, 2.9, 1.9), (6, 2.8, 1.9), (9, 2.2, 2.2)]
        for low, high, mat in ((-0.6, 0.15, red), (0.15, None, hull)):
            v = []
            for y, w, top in rows:
                z = high if high is not None else top
                a, b = w * (0.80 + 0.2 * (low + 0.6) / top), w * (0.80 + 0.2 * (z + 0.6) / top)
                v += [(-a, y, low), (a, y, low), (b, y, z), (-b, y, z)]
            p.add(mat, v, [(j * 4 + i, j * 4 + (i + 1) % 4, j * 4 + 4 + (i + 1) % 4, j * 4 + 4 + i) for j in range(5) for i in (1, 3)] + [(20, 21, 22, 23), (0, 1, 2, 3)])
        p.add(wood, [(-w * 0.95, y, top - 0.6) for y, w, top in rows] + [(w * 0.95, y, top - 0.6) for y, w, top in rows], [(i, i + 6, i + 7, i + 1) for i in range(5)])
        p.box(white, -1.5, 2.2, 1.3, 1.5, 6.4, 3.6)
        p.box(white, -1.3, 2.2, 3.6, 1.3, 4.6, 5.6)
        p.box(dark, -1.15, 2.15, 4.4, 1.15, 2.2, 5.2)
        for s in (-1.31, 1.31):
            p.box(dark, s - 0.01, 2.5, 4.4, s + 0.01, 4.2, 5.2)
        p.box(hull, -1.5, 2.0, 5.6, 1.5, 4.8, 5.75)
        p.tube(dark, (0, 5.6, 3.6), (0, 5.7, 5.4), 0.32)
        p.tube(cream, (0, -3.5, 1.3), (0, -3.5, 9.5), 0.12)
        p.tube(cream, (0, -3.4, 3), (0, 1.8, 7.5), 0.08)
        p.tube(cream, (0, 6.8, 1.3), (0, 6.8, 7.5), 0.10)
        for a, b in (((0, -3.5, 9.4), (0, -9.3, 3.7)), ((0, -3.5, 9.4), (0, 6.8, 7.4)), ((0, -3.5, 9.4), (2.4, -1, 2)), ((0, -3.5, 9.4), (-2.4, -1, 2)), ((0, 6.8, 7.4), (0, 9, 2.3))):
            p.tube(rope, a, b, 0.025, sides=4)
        p.dome(rope, 0, 0.3, 1.3, 1.3, 1.2, 0.7, 12, 4)
        boats.append(p.finish())
    box(stone, 14, -80, -3, 60, 400, 2.2)
    for x, y, turn, k in ((9.6, 12, 4, 0), (9.6, 34, 2, 1), (3.0, 37, -3, 3), (9.6, 57, 3, 2), (9.8, 80, 0, 0), (-24, 60, 40, 1), (-60, 130, 60, 2)):
        boats[k].place(x, y, 0.0, turn, 1.0)
    for k in range(26):
        x, y, s = rng.uniform(16, 20), rng.uniform(0, 70), rng.uniform(0.35, 0.6)
        box(wood, -s, -s * 0.7, 0, s, s * 0.7, s * rng.uniform(0.7, 2.2), rng.uniform(-10, 10), (x, y, 2.2))
    p = Pile()
    for k, c in enumerate(((0.46, 0.40, 0.30), (0.40, 0.12, 0.08), (0.50, 0.49, 0.45), (0.17, 0.27, 0.32), (0.46, 0.33, 0.14)) * 2):
        wall = hazed("shed %d" % k, c)
        y = k * 15
        p.box(wall, 26, y, 0, 40, y + 13.6, 6)
        p.prism(hazed("roof", (0.13, 0.12, 0.12)), [(y - 0.5, 6), (y + 14.1, 6), (y + 6.8, 10.5)], 25.5, 40)
        for a in (3, 9):
            p.box(dark, 25.9, y + a - 1.2, 0, 26, y + a + 1.2, 3.2)
    p.finish().place(0, 0, 2.2)
    gull = hazed("gull", (0.70, 0.70, 0.70))
    for _ in range(26):
        x, y, z, s = rng.uniform(-20, 30), rng.uniform(15, 80), rng.uniform(9, 24), rng.uniform(0.5, 0.75)
        add("gull", loading_scenes.shape("gull", [(-s, 0, 0.25), (0, -0.15, 0), (s, 0, 0.25), (0, 0.18, 0)], [(0, 1, 3), (1, 2, 3)], gull), (x, y, z), rng.uniform(0, 360))
    hills(hazed("headland", (0.12, 0.15, 0.10)), 900, 190, seed=6.0, deep=400)
    return (-9, -15, 5.0), (7.5, 28, 5.0), 29


def forestry():
    MOOD.update(DAY, haze=(0.36, 0.44, 0.48), sun=(-0.6, -0.45, 0.45), near=70, far=700, exposure=0.25)
    rng = np.random.default_rng(19)
    ground(hazed("forest floor", (0.17, 0.125, 0.075)))
    bark, cut = hazed("log bark", (0.17, 0.105, 0.065)), hazed("cut end", (0.55, 0.38, 0.20))
    for x0, y0, layers, wide in ((3, 8, 9, 15), (13, 20, 10, 16), (-24, 34, 8, 12)):  # log piles, ends to the viewer
        p = Pile()
        for layer in range(layers):
            for k in range(wide - layer):
                r = rng.uniform(0.30, 0.36)
                x, z, d = (k + layer / 2) * 0.70, 0.34 + layer * 0.60, rng.uniform(-0.35, 0.35)
                p.tube(bark, (x, d, z), (x, d + 9, z), r, r * 0.93, 12)
                p.tube(cut, (x, d - 0.01, z), (x, d + 0.02, z), r * 0.90, sides=12)
        p.finish().place(x0, y0, 0, -8)
    conifers([(x, y, 0) for x, y in ((rng.uniform(-160, 170), rng.uniform(46, 220)) for _ in range(800))], rng, low=12, high=22)
    conifers([(-9, 24, 0), (-14, 17, 0), (30, 32, 0)], rng, low=14, high=20)
    put("cwp_truck_lorry_01", "cwp_vehicle_01", -3.5, 21, 0.02, 14, LORRY)
    for _ in range(18):
        x, y = rng.uniform(-14, 20), rng.uniform(-2, 38)
        lathe(cut, [(0.36, 0.0), (0.33, 0.45), (0.0, 0.46)], 12, (x, y, 0)) if abs(x + 3) > 3 else None
    mist = hazed("mist", (0.66, 0.69, 0.70), 1.0, 300)
    smoke((60, 120, 14), (60, 20, 36), 20, 3, 12, mist, rng)
    hills(hazed("wooded hill", (0.055, 0.10, 0.060)), 800, 260, seed=8.0, deep=400)
    return (-3.6, -8, 3.4), (5.4, 16, 3.8), 27


def media():
    """A television studio before the broadcast."""
    MOOD.update(NIGHT, exposure=1.5, sun_power=0.0, near=14, far=60, haze=(0.06, 0.07, 0.09))
    rng = np.random.default_rng(20)
    ground(hazed("studio floor", (0.10, 0.10, 0.105), 0.45), (30, 40), (0, 20))
    dark, grey, metal, curtain = hazed("black", (0.018, 0.018, 0.020), 0.4), hazed("camera", (0.20, 0.23, 0.23), 0.4), hazed("metal", (0.35, 0.35, 0.35), 0.3), hazed("curtain", (0.05, 0.10, 0.17))
    p = Pile()
    p.box(dark, -20, 16, 0, 26, 16.2, 9)
    p.box(dark, 25, -10, 0, 25.2, 16, 9)
    p.box(dark, -20, -10, 0, -19.8, 16, 9)
    p.box(dark, -20, -10, 9, 26, 16.2, 9.2)
    for k in range(106):  # cyclorama curtain
        p.tube(curtain, (-19 + k * 0.42, 15 + 0.15 * (k % 2), 0), (-19 + k * 0.42, 15 + 0.15 * (k % 2), 7), 0.26, sides=8)
    p.box(hazed("stage", (0.24, 0.17, 0.10), 0.25), -1.5, 7.5, 0, 9, 14, 0.25)
    p.box(hazed("desk", (0.20, 0.10, 0.05), 0.25), 1.9, 9.6, 0.25, 5.3, 10.5, 1.30)
    p.box(metal, 1.8, 9.5, 1.30, 5.4, 10.6, 1.36)
    for x in (2.7, 4.3):
        p.box(dark, x - 0.3, 11, 0.7, x + 0.3, 11.6, 0.8)
        p.box(dark, x - 0.3, 11.5, 0.8, x + 0.3, 11.6, 1.7)
        p.tube(metal, (x, 9.9, 1.36), (x, 9.9, 1.62), 0.012)
        p.tube(dark, (x, 9.9, 1.60), (x, 9.8, 1.68), 0.03)
    for k in range(9):
        p.box(hazed("flat %d" % (k % 3), ((0.42, 0.40, 0.34), (0.30, 0.10, 0.06), (0.10, 0.24, 0.30))[k % 3]), -1 + k * 1.1, 13.4, 0.25, -0.1 + k * 1.1, 13.5, 2.2 + 1.3 * ((k * 5) % 4) / 3)
    for y in (2, 5, 8, 11):
        p.tube(dark, (-10, y, 6.0), (12, y, 6.0), 0.05)
    for x in (-8, -3, 2, 7):
        p.tube(dark, (x, 0, 6.1), (x, 14, 6.1), 0.05)
    p.finish().place()
    hot = glowing("lens lamp", (1.0, 0.90, 0.72), 30)
    for x, y in ((-4, 4), (0, 5), (4.2, 5), (8, 5), (-1.5, 8), (6.6, 8)):  # hanging lamps
        q = Pile()
        q.tube(dark, (0, 0, 0), (0, 0.55, 0.38), 0.24, 0.17, 14)
        q.tube(dark, (0, 0.2, 0.15), (0, 0.2, 0.75), 0.02)
        q.finish().place(x, y, 5.2, 180)
        add("lens", ball("lens", hot, 2), (x, y + 0.05, 5.18), 0, (0.16, 0.05, 0.16))
        beam((x, y + 0.1, 5.15), (3.6, 10.5, 0.9), (1.0, 0.90, 0.74), 700, 42, 0.5)
    for x, y, turn in ((3.0, 3.4, 178), (6.4, 3.6, 205)):  # cameras facing the desk
        q = Pile()
        q.box(grey, -0.24, -0.55, 1.35, 0.24, 0.55, 1.92)
        q.box(dark, -0.2, 0.55, 1.55, 0.2, 0.85, 1.90)
        for a, b, r in ((-0.1, 1.72, 0.07), (0.1, 1.72, 0.055), (0, 1.50, 0.09)):
            q.tube(dark, (a, -0.55, b), (a, -0.85, b), r, sides=14)
        q.tube(metal, (0, 0, 0.45), (0, 0, 1.35), 0.09, sides=12)
        for k in range(3):
            c, s = math.cos(k * 2.094 + 0.5), math.sin(k * 2.094 + 0.5)
            q.tube(grey, (0, 0, 0.5), (0.62 * c, 0.62 * s, 0.14), 0.05)
            q.tube(dark, (0.62 * c - 0.05, 0.62 * s, 0.10), (0.62 * c + 0.05, 0.62 * s, 0.10), 0.10, sides=12)
        q.tube(metal, (0.2, 0.5, 1.45), (0.45, 1.05, 1.25), 0.025)
        q.finish().place(x, y, 0, turn)
        add("tally", ball("tally", glowing("tally", (1.0, 0.04, 0.02), 10), 2), (x, y, 1.97), 0, (0.045,) * 3)
    light((-3, -1, 4), (0.55, 0.70, 1.0), 900, 2)
    light((4, 12.5, 4.5), (0.45, 0.65, 1.0), 700, 2)
    return (-1.7, -2.2, 1.9), (2.7, 8, 1.75), 26


SCENES = dict(steel=loading_scenes.steelworks, railways=loading_scenes.winter_train, finance=loading_scenes.city_night, telecom=loading_scenes.radar_station,
              chemicals=chemicals, oil=oil, vehicles=vehicles, aircraft=aircraft, machinery=machinery, armaments=armaments, shipyard=shipyard, mining=mining, power=power,
              electronics=electronics, computers=computers, laboratory=laboratory, textiles=textiles, food=food, grain=grain, livestock=livestock, plantation=plantation,
              fishing=fishing, forestry=forestry, media=media)
