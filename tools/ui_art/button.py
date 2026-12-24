#!/usr/bin/env python3
"""The red button under its hinged clear cover: a mushroom push button on a hazard plate.

    PYTHONPATH=<folder with bpy> python3 -B button.py --raw <folder> [--res 448] [names]

Names: cover_1 .. cover_8 (cover closed to fully open, button lit), pressed, off, and for the light
layer: glow. `--big` renders closed, open, pressed, off and glow in the size for the large window.
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bl  # noqa: E402
from bl import (TAU, box, empty, gold, lathe, painted, plate, rad, ring, steel, tube)  # noqa: E402

TILT = 27           # the plate leans back by this many degrees
OPEN = 94           # opening angle of the cover in the last frame
HINGE_Z, HINGE_Y = 0.715, -0.085
HALF, DEPTH = 0.61, 0.48     # clear cover: half its width, its height above the plate


def hazard(n):
    """Yellow and black diagonal stripes with chipped paint and scratches."""
    s = n.new('SeparateXYZ')
    n.link(n.new('TexCoord').outputs['Object'], s.inputs[0])
    d = n.math('ADD', s.outputs[0], s.outputs[2])
    t = n.math('FRACT', n.math('MULTIPLY_ADD', d, 2.05, 20.27))
    stripe = n.ramp(t, [(0.0, 0.0), (0.485, 0.0), (0.50, 1.0), (0.985, 1.0), (1.0, 0.0)])
    col = n.mix(stripe, (0.90, 0.50, 0.012), (0.013, 0.013, 0.015))
    chips = n.ramp(n.noise(4.6, 7, None, 0.72), [(0.655, 0.0), (0.675, 1.0)])
    mp = n.new('Mapping')
    mp.inputs['Rotation'].default_value = (0, rad(-31), 0)
    mp.inputs['Scale'].default_value = (0.9, 1, 34)
    n.link(n.new('TexCoord').outputs['Object'], mp.inputs[0])
    tex = n.new('TexNoise')
    n.set(tex, Vector=mp.outputs[0], Scale=1.5, Detail=2.0, Roughness=0.4)
    scratch = n.ramp(tex.outputs[0], [(0.70, 0.0), (0.72, 0.8)])
    f = n.math('MULTIPLY', n.math('MAXIMUM', chips, scratch), 0.75)
    return n.mix(f, col, (0.20, 0.18, 0.16))


def clear(streak=0.16):
    """Thin acrylic: lets light through, mirrors at flat angles, one soft diagonal reflection."""
    n = bl.Nodes('clear')
    tr = n.new('BsdfTransparent')
    n.set(tr, Color=(0.90, 0.95, 0.96))
    gl = n.new('BsdfGlossy')
    n.set(gl, Color=(0.15, 0.165, 0.175), Roughness=0.10)
    fr = n.new('Fresnel')
    n.set(fr, IOR=1.46)
    m = n.new('MixShader')
    n.link(n.math('MULTIPLY_ADD', fr.outputs[0], 0.9, 0.03, clamp=True), m.inputs[0])
    n.link(tr.outputs[0], m.inputs[1])
    n.link(gl.outputs[0], m.inputs[2])
    s = n.new('SeparateXYZ')
    n.link(n.new('TexCoord').outputs['Object'], s.inputs[0])
    d = n.math('ADD', s.outputs[0], n.math('MULTIPLY', s.outputs[2], -0.55))
    band = n.ramp(n.math('MULTIPLY_ADD', d, 0.5, 0.5),
                  [(0.18, 0.0), (0.24, 1.0), (0.40, 0.75), (0.44, 0.0), (0.485, 0.0), (0.50, 0.55), (0.545, 0.4),
                   (0.56, 0.0)])
    e = n.new('Emission')
    n.set(e, Color=(0.86, 0.94, 1.0), Strength=0.9)
    m2 = n.new('MixShader')
    n.link(n.math('MULTIPLY', band, streak), m2.inputs[0])
    n.link(m.outputs[0], m2.inputs[1])
    n.link(e.outputs[0], m2.inputs[2])
    return n.out(m2.outputs[0])


def cap_material(light):
    """Red plastic; `light` 0 = lamp off, 1 = lit from inside, more = pressed."""
    if light <= 0:
        return painted('cap', (0.150, 0.014, 0.012), 0.0, 0.42, brush=0.12, edge=0.0, crease=0.6, coat=0.25,
                       dist=0.2)
    n = bl.Nodes('cap')
    # brighter where one looks straight into the cap, darker at its rim
    lw = n.new('LayerWeight')
    lw.inputs['Blend'].default_value = 0.35
    s = n.new('SeparateXYZ')
    n.link(n.new('TexCoord').outputs['Object'], s.inputs[0])
    r = n.math('SQRT', n.math('ADD', n.math('POWER', s.outputs[0], 2.0), n.math('POWER', s.outputs[1], 2.0)))
    core = n.ramp(r, [(0.0, 1.0), (0.16, 0.80), (0.33, 0.26), (0.46, 0.05)])
    col = n.mix(core, (0.78, 0.006, 0.004), (1.0, 0.17, 0.05) if light < 1.4 else (1.0, 0.21, 0.07))
    p = n.new('BsdfPrincipled')
    n.set(p, Base_Color=(0.50, 0.010, 0.008), Roughness=0.30, Coat_Weight=0.35, Coat_Roughness=0.10,
          Specular_IOR_Level=0.35,
          Emission_Color=col, Emission_Strength=n.math('MULTIPLY_ADD', core, 1.25 * light, 0.22 * light))
    return n.out(p.outputs[0])


def scene(opening=0.0, light=1.0, down=0.0, cover=True, dull=False, lamps=True):
    """`opening` 0..1, `down` 0..1 how far the button is pushed in."""
    bl.reset()
    bl.world(horizon=(0.22, 0.24, 0.28), floor=(0.05, 0.035, 0.025), strength=1.0 if lamps else 0.0)
    if lamps:
        key = bl.area((0, -1.5, 5.8), size=3.4, power=640, colour=(1.0, 0.96, 0.89))
        f = bl.area((0, -8.5, 2.0), size=5.0, power=150, colour=(0.84, 0.92, 1.0))
        f.visible_glossy = False
    cam = bl.camera(loc=(0, -11.0, 0.0), target=(0, 0, 0), lens=131)
    cam.data.shift_y = 0.148

    top = empty('panel', loc=(0, 0, 0), rot=(-TILT, 0, 0))
    grey = 0.55 if dull else 1.0
    paint = painted('hazard', (1, 1, 1), 0.0, 0.42, brush=0.14, crease=0.8, edge=0.55, dist=0.14, coat=0.12,
                    edge_colour=(0.62, 0.56, 0.44), colour_socket=hazard)
    inner = steel('inner', (0.060 * grey, 0.064 * grey, 0.072 * grey), 0.46, brush=0.22, crease=0.8, dist=0.16,
                  edge=0.5, edge_colour=(0.30, 0.32, 0.35))
    collar = steel('collar', (0.26, 0.275, 0.295), 0.36, brush=0.12, crease=0.75, dist=0.12, edge=0.3,
                   edge_colour=(0.70, 0.72, 0.75))
    metal = steel('metal', (0.48, 0.51, 0.54), 0.32, brush=0.10, crease=0.75, dist=0.10, edge=0.35)
    frame = steel('frame', (0.44, 0.47, 0.50), 0.40, brush=0.12, crease=0.5, dist=0.08, edge=0.0)
    grip = painted('grip', (0.030, 0.031, 0.034), 0.0, 0.62, brush=0.15, crease=0.4, dist=0.08, edge=0.5, spec=0.3,
                   edge_colour=(0.20, 0.21, 0.22))
    brass = gold('hinge', (0.80, 0.52, 0.20), 0.30, crease=0.7, dist=0.08, edge=0.2)
    dark = painted('dark', (0.012, 0.012, 0.013), 0.0, 0.6, brush=0, edge=0, crease=0)

    # plate with chamfered corners, screws, inner panel
    a, c = 1.0, 0.24
    outline = [(-a + c, -a), (a - c, -a), (a, -a + c), (a, a - c), (a - c, a), (-a + c, a), (-a, a - c), (-a, -a + c)]
    plate(outline, 0.14, paint, (0, 0.07, 0), parent=top, bevelled=0.035)
    s = 0.715
    k = 0.10
    panel = [(-s + k, -s), (s - k, -s), (s, -s + k), (s, s - k), (s - k, s), (-s + k, s), (-s, s - k), (-s, -s + k)]
    plate(panel, 0.06, inner, (0, -0.015, 0), parent=top, bevelled=0.02)
    for i, (x, z) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        at = (x * 0.835, 0.0, z * 0.835)
        lathe([(0.0001, 0.050), (0.055, 0.047), (0.085, 0.030), (0.098, 0.0)], metal, at, (90, 0, 0), top, 40)
        box((0.15, 0.03, 0.028), dark, (at[0], -0.045, at[2]), (0, 25 + 40 * i, 0), top)

    # button: steel collar, red cap
    lathe([(0.38, 0.0), (0.38, 0.105), (0.490, 0.150), (0.530, 0.152), (0.560, 0.128), (0.585, 0.080),
           (0.595, 0.03)], collar,
          (0, -0.02, 0), (90, 0, 0), top, auto=30)
    for i in range(24):
        t = TAU * i / 24
        box((0.040, 0.10, 0.026), dark, (0.572 * math.cos(t), -0.095, 0.572 * math.sin(t)), (0, -math.degrees(t), 0), top)
    push = 0.145 * down
    prof = [(0.0001, 0.430), (0.10, 0.427), (0.20, 0.417), (0.30, 0.398), (0.38, 0.370), (0.44, 0.334),
            (0.480, 0.290), (0.494, 0.245), (0.482, 0.205), (0.44, 0.182), (0.36, 0.175), (0.36, 0.0)]
    lathe(prof, cap_material(light), (0, push, 0), (90, 0, 0), top, 128, auto=None)
    # light that leaks out round the cap
    seam = bl.glow('seam', (1.0, 0.045, 0.02), 2.6 * light) if light > 0 else dark
    ring(0.503, 0.017, seam, (0, -0.150, 0), (90, 0, 0), top, 128)
    # shallow turned groove on the cap
    ring(0.300, 0.007, dark if light <= 0 else bl.glow('groove', (0.55, 0.010, 0.006), 0.8), (0, push - 0.3965, 0),
         (90, 0, 0), top, 128)

    if not cover:
        return top
    # cover: turns round the hinge at its upper edge
    lid = empty('lid', top, (0, HINGE_Y, HINGE_Z), (-OPEN * opening, 0, 0))
    h, d = HALF, DEPTH
    z0, z1 = -0.115, -0.115 - 2 * h     # upper and lower edge, seen from the hinge
    y0, y1 = 0.045, 0.045 - d          # foot on the plate, front face
    walls = [((-h, y1, z0), (h, y1, z0), (h, y1, z1), (-h, y1, z1)),
             ((-h, y0, z0), (-h, y1, z0), (-h, y1, z1), (-h, y0, z1)),
             ((h, y0, z0), (h, y1, z0), (h, y1, z1), (h, y0, z1)),
             ((-h, y0, z0), (h, y0, z0), (h, y1, z0), (-h, y1, z0)),
             ((-h, y0, z1), (h, y0, z1), (h, y1, z1), (-h, y1, z1))]
    front, side = clear(0.17), clear(0.05)
    for i, w in enumerate(walls):
        o = bl.obj('clear%d' % i, bl.mesh_from(w, [(0, 1, 2, 3)]), front if i == 0 else side, lid, smooth=False)
        o.visible_shadow = False
    t = 0.062

    def bar(p, q, w=t):
        lo = [min(a, b) - w / 2 for a, b in zip(p, q)]
        hi = [max(a, b) + w / 2 for a, b in zip(p, q)]
        box([b - a for a, b in zip(lo, hi)], frame, [(a + b) / 2 for a, b in zip(lo, hi)], parent=lid, bevelled=0.016)
    for y, w in ((y0, 0.075), (y1, 0.062)):
        for z in (z0, z1):
            bar((-h, y, z), (h, y, z), w)
        for x in (-h, h):
            bar((x, y, z0), (x, y, z1), w)
    for x in (-h, h):
        for z in (z0, z1):
            bar((x, y0, z), (x, y1, z), 0.05)
    # handle at the free edge
    box((0.42, 0.20, 0.06), grip, (0, y1 + 0.04, z1 - 0.06), parent=lid, bevelled=0.02)
    # hinge: rod and knuckles
    tube([(-0.58, 0, 0), (0.58, 0, 0)], 0.036, metal, lid)
    for i in range(5):
        x = -0.46 + 0.23 * i
        lathe([(0.0001, -0.098), (0.078, -0.098), (0.086, -0.084), (0.086, 0.084), (0.078, 0.098), (0.0001, 0.098)],
              brass if i % 2 == 0 else metal, (x, 0, 0), (0, 90, 0), lid, 32)
    for x in (-0.46, 0.0, 0.46):
        box((0.19, 0.05, 0.15), brass, (x, HINGE_Y + 0.045, HINGE_Z + 0.085), parent=top, bevelled=0.014)
    if lamps:
        # the clear panes do not mirror the lamp: while the cover turns it would flash all white
        lit = bl.bpy.data.collections.new('lit')
        for o in bl.bpy.context.scene.objects:
            if not o.name.startswith('clear'):
                lit.objects.link(o)
        key.light_linking.receiver_collection = lit
    return top


STATES = {'pressed': dict(opening=1.0, light=1.5, down=1.0),
          'off': dict(opening=0.0, light=0.0, dull=True),
          'glow': dict(cover=False, light=1.6, down=0.0, lamps=False)}
for i in range(8):
    # the cover starts slowly and swings through
    x = i / 7
    STATES['cover_%d' % (i + 1)] = dict(opening=x * x * (3 - 2 * x) * 0.5 + x * 0.5, light=1.0)
STATES['closed'], STATES['open'] = STATES['cover_1'], STATES['cover_8']

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('names', nargs='*')
    ap.add_argument('--raw', required=True)
    ap.add_argument('--big', action='store_true')
    ap.add_argument('--res', type=int)
    ap.add_argument('--samples', type=int, default=64)
    a = ap.parse_args()
    names = a.names or (['closed', 'open', 'pressed', 'off', 'glow'] if a.big else
                        ['cover_%d' % (i + 1) for i in range(8)] + ['pressed', 'off'])
    for name in names:
        scene(**STATES[name])
        bl.render(os.path.join(a.raw, ('button_big_' if a.big else 'button_') + name + '.npz'),
                  a.res or (760 if a.big else 448), a.samples, bounces=8)
        print('rendered', name)
