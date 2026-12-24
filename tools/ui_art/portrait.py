#!/usr/bin/env python3
"""Frame for a character portrait, an empty chair for a vacant post, an unknown person.

    PYTHONPATH=<folder with bpy> python3 -B portrait.py --raw <folder> [names]
"""
import argparse
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post  # noqa: E402

SIZE = 144
OUTER, BAND, CUT = 67.0, 6.5, 17.0      # half width of the frame, width of its band, cut corner (pixels)
UNITS = SIZE / OUTER


def octagon(half, cut):
    a, c = half, cut
    return [(-a + c, -a), (a - c, -a), (a, -a + c), (a, a - c), (a - c, a), (-a + c, a), (-a, a - c), (-a, -a + c)]


def opening(size=SIZE, grow=1.5, ss=8):
    """Opacity of the picture behind the frame: the opening, a little larger so that no gap shows."""
    n = size * ss
    y, x = np.abs((np.mgrid[0:n, 0:n] + 0.5) / ss - size / 2)
    half = OUTER - BAND + grow
    cut = CUT - BAND * (2 - math.sqrt(2)) - grow * 0.0
    d = np.maximum(np.maximum(x, y) - half, (x + y - (2 * half - cut)) / math.sqrt(2))
    a = np.clip(0.5 - d * ss, 0, 1).astype(np.float32)
    return post.resize(a, (size, size), how=post.Image.BOX)


def studio_front(bl):
    bl.world(horizon=(0.36, 0.38, 0.42), floor=(0.07, 0.045, 0.03), band=0.8)
    bl.area((0, -2.0, 5.6), size=2.4, power=520, colour=(1.0, 0.96, 0.90))
    f = bl.area((0, -9, 1.0), size=9, power=150, colour=(0.85, 0.92, 1.0))
    f.visible_glossy = False


def frame(bl):
    studio_front(bl)
    bl.camera(UNITS)
    b, c = BAND / OUTER, CUT / OUTER
    k = 2 - math.sqrt(2)
    metal = bl.steel('metal', (0.42, 0.45, 0.48), 0.32, brush=0.16, crease=0.7, dist=0.05, edge=0.5, brush_scale=7)
    warm = bl.bronze('warm', (0.66, 0.40, 0.18), 0.32, brush=0.14, crease=0.6, dist=0.05, edge=0.4)
    bl.plate(octagon(1, c), 0.10, metal, (0, 0, 0), bevelled=0.026, seg=3, holes=[octagon(1 - b * 0.62, c - b * 0.62 * k)])
    bl.plate(octagon(1 - b * 0.55, c - b * 0.55 * k), 0.09, warm, (0, -0.012, 0), bevelled=0.016, seg=3,
             holes=[octagon(1 - b, c - b * k)])
    q = 1 - c * 0.5 - b * 0.30
    for x in (-1, 1):
        for z in (-1, 1):
            bl.sphere(0.030, warm, (x * q, -0.055, z * q), None, 24, 12, (1, 0.6, 1))


def empty_chair(bl):
    """High-backed leather chair in an office at night, turned a little aside, one weak lamp above."""
    from bl import box, empty, painted, rad, sphere, subdivide, tube
    bl.world(top=(0.016, 0.021, 0.028), horizon=(0.012, 0.017, 0.024), floor=(0.004, 0.004, 0.006))
    bl.camera(loc=(0, -9.0, 2.3), target=(0, 0, -0.13), lens=98)
    lamp = bl.area((-0.3, -1.1, 4.4), (0, 0.1, -0.2), size=0.7, power=120, colour=(1.0, 0.80, 0.54))
    lamp.data.spread = rad(70)
    wall = painted('wall', (0.050, 0.078, 0.086), 0.0, 0.8, brush=0.25, brush_scale=1.2, crease=0.3, edge=0)
    floor = painted('floor', (0.045, 0.030, 0.022), 0.0, 0.5, brush=0.25, brush_scale=1.5, crease=0.4, edge=0)
    leather = painted('leather', (0.105, 0.026, 0.015), 0.0, 0.42, brush=0.30, brush_scale=3.5, crease=0.85, dist=0.25,
                      edge=0.0, coat=0.12)
    wood = painted('wood', (0.14, 0.068, 0.030), 0.0, 0.38, brush=0.25, crease=0.7, edge=0.0, coat=0.2)
    brass = bl.gold('brass', (0.70, 0.47, 0.21), 0.34, crease=0.6, edge=0.0)
    box((14, 0.1, 9), wall, (0, 2.2, 2))
    for i in range(-4, 5):                                    # panelled wall
        box((0.05, 0.08, 9), wall, (i * 0.95 + 0.3, 2.12, 2), bevelled=0.015)
    box((14, 14, 0.1), floor, (0, 0, -1.55))
    # light of the street through a blind: slanted stripes on the wall behind the chair
    n = bl.Nodes('blind')
    sep = n.new('SeparateXYZ')
    n.link(n.new('TexCoord').outputs['Object'], sep.inputs[0])
    t = n.math('FRACT', n.math('MULTIPLY_ADD', sep.outputs[0], 0.35, n.math('MULTIPLY', sep.outputs[2], 3.4)))
    e = n.new('Emission')
    n.set(e, Color=(0.11, 0.21, 0.30))
    n.link(n.math('MULTIPLY', n.ramp(t, [(0.0, 0.0), (0.18, 1.0), (0.48, 1.0), (0.66, 0.0)]), 0.42), e.inputs[1])
    tr = n.new('BsdfTransparent')
    ad = n.new('AddShader')
    n.link(e.outputs[0], ad.inputs[0])
    n.link(tr.outputs[0], ad.inputs[1])
    bl.obj('blind', bl.mesh_from([(-0.62, 0, -0.62), (0.62, 0, -0.62), (0.62, 0, 0.62), (-0.62, 0, 0.62)],
                                 [(0, 1, 2, 3)]), n.out(ad.outputs[0])).location = (1.02, 2.0, 0.62)
    chair = empty('chair', rot=(0, 0, -26))

    def cushion(size, at, rot=(0, 0, 0), puff=0.16):
        o = box(size, leather, at, rot, chair)
        bl.bevel(o, puff, 5)
        subdivide(o, 1)
        return o
    lean = -9
    cushion((1.26, 0.30, 1.52), (0, 0.42, 0.44), (lean, 0, 0), 0.13)          # back
    for x in (-0.36, 0.0, 0.36):                                             # padded rolls
        cushion((0.35, 0.20, 1.16), (x, 0.235, 0.33), (lean, 0, 0), 0.095)
    cushion((1.12, 0.27, 0.34), (0, 0.345, 1.05), (lean, 0, 0), 0.12)         # head roll
    cushion((1.16, 1.06, 0.30), (0, -0.16, -0.46), (4, 0, 0), 0.13)           # seat
    box((1.10, 0.96, 0.10), wood, (0, -0.12, -0.66), parent=chair, bevelled=0.03)
    for s in (-1, 1):
        pts = [(s * 0.66, 0.34, -0.02), (s * 0.70, -0.10, 0.03), (s * 0.70, -0.52, 0.00), (s * 0.69, -0.66, -0.10),
               (s * 0.67, -0.62, -0.30), (s * 0.60, -0.42, -0.60)]
        tube(pts, 0.062, wood, chair, smooth=True)
        cushion((0.17, 0.62, 0.11), (s * 0.70, -0.14, 0.085), (2, 0, 0), 0.05)
    tube([(0, -0.10, -0.70), (0, -0.10, -1.22)], 0.085, brass, chair)
    for i in range(5):
        a = rad(90 + 72 * i + 20)
        tube([(0, -0.10, -1.18), (0.66 * math.cos(a), -0.10 + 0.66 * math.sin(a), -1.36)], 0.058, brass, chair,
             radii=[1.2, 0.8])
        sphere(0.085, wood, (0.68 * math.cos(a), -0.10 + 0.68 * math.sin(a), -1.44), chair, 16, 8)


def silhouette(bl):
    """Nobody in particular: head and shoulders in a suit, dark against a dim blue light."""
    from bl import area, painted, rad, sphere
    bl.world(top=(0.010, 0.013, 0.018), horizon=(0.006, 0.008, 0.012), floor=(0.002, 0.002, 0.003))
    bl.camera(loc=(0, -10, 0.0), target=(0, 0, 0.0), lens=128)
    skin = painted('shape', (0.020, 0.023, 0.029), 0.0, 0.95, brush=0.2, crease=0.6, edge=0.0, dist=0.3, spec=0.03)
    cloth = painted('cloth', (0.016, 0.019, 0.026), 0.0, 0.7, brush=0.25, crease=0.7, edge=0.35, dist=0.2,
                    edge_colour=(0.06, 0.08, 0.11), spec=0.2)
    shirt = painted('shirt', (0.10, 0.115, 0.14), 0.0, 0.7, brush=0.1, crease=0.6, edge=0.0)
    # cranium with hair, face, chin, ears, neck
    parts = [((0, 0.06, 0.63), (0.370, 0.43, 0.365)), ((0, -0.02, 0.41), (0.330, 0.36, 0.30)),
             ((0, -0.08, 0.24), (0.275, 0.27, 0.175)), ((0, -0.16, 0.13), (0.165, 0.16, 0.105)),
             ((0.012, 0.05, 0.700), (0.388, 0.42, 0.320)), ((-0.05, 0.02, 0.86), (0.265, 0.36, 0.170)),
             ((-0.358, 0.05, 0.45), (0.045, 0.09, 0.105)), ((0.358, 0.05, 0.45), (0.045, 0.09, 0.105)),
             ((0, 0.08, -0.02), (0.250, 0.25, 0.46))]
    body = [((0, 0.12, -0.17), (0.46, 0.26, 0.17)), ((0, 0.10, -0.57), (0.94, 0.36, 0.42)),
            ((0, 0.0, -1.12), (0.86, 0.38, 0.62))]
    for s in (-1, 1):
        body += [((s * 0.70, 0.10, -0.47), (0.27, 0.28, 0.17)), ((s * 0.81, 0.10, -0.92), (0.21, 0.28, 0.56))]
    for name, group, mat, voxel in (('head', parts, skin, 0.030), ('body', body, cloth, 0.035)):
        balls = [sphere(1.0, None, at, None, 32, 16, size) for at, size in group]
        for o in bl.bpy.context.selected_objects:
            o.select_set(False)
        for o in balls:
            o.select_set(True)
        bl.bpy.context.view_layer.objects.active = balls[0]
        bl.bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        bl.bpy.ops.object.join()
        o = balls[0]
        m = o.modifiers.new('remesh', 'REMESH')
        m.mode, m.voxel_size, m.use_smooth_shade = 'VOXEL', voxel, True
        m = o.modifiers.new('smooth', 'SMOOTH')
        m.factor, m.iterations = 0.6, 9
        o.data.materials.append(mat)
    # shirt, collar and lapels, only just to be seen
    bl.plate([(-0.20, -0.20), (0.0, -0.86), (0.20, -0.20)], 0.03, shirt, (0, -0.34, 0.08), (-14, 0, 0))
    bl.plate([(-0.045, -0.28), (0.045, -0.28), (0.075, -0.95), (0.0, -1.05), (-0.075, -0.95)], 0.05, cloth,
             (0, -0.37, 0.08), (-14, 0, 0), bevelled=0.01)
    for s in (-1, 1):
        bl.plate([(s * x, z) for x, z in ((0.17, -0.06), (0.30, -0.16), (0.40, -0.52), (0.30, -0.56), (0.36, -0.64),
                                          (0.03, -1.12), (0.02, -0.92))],
                 0.045, cloth, (0, -0.40, 0.06), (-12, 0, 0), bevelled=0.012)
        bl.plate([(s * x, z) for x, z in ((0.03, -0.24), (0.17, -0.06), (0.23, -0.20), (0.13, -0.38))],
                 0.03, shirt, (0, -0.42, 0.10), (-14, 0, 0), bevelled=0.01)
    # back light: a dim blue field on the wall, thin rims from above
    n = bl.Nodes('field')
    sep = n.new('SeparateXYZ')
    n.link(n.new('TexCoord').outputs['Object'], sep.inputs[0])
    x, z = sep.outputs[0], n.math('ADD', sep.outputs[2], -0.25)
    r = n.math('SQRT', n.math('ADD', n.math('POWER', x, 2.0), n.math('POWER', z, 2.0)))
    mist = n.math('MULTIPLY_ADD', n.noise(1.3, 4), 0.5, 0.75)
    glow = n.math('POWER', 2.718, n.math('MULTIPLY', n.math('POWER', r, 2.0), -1.1))
    col = n.mix(glow, (0.016, 0.040, 0.074), (0.125, 0.265, 0.400))
    e = n.new('Emission')
    n.link(col, e.inputs[0])
    n.link(n.math('MULTIPLY', mist, 1.15), e.inputs[1])
    bl.box((9, 0.05, 9), n.out(e.outputs[0]), (0, 2.5, 0))
    area((0, 1.9, 3.6), (0, 0, 0.0), size=1.8, power=260, colour=(0.62, 0.82, 1.0))
    area((0, -3.0, 4.6), (0, 0, 0.0), size=1.2, power=26, colour=(0.75, 0.85, 1.0))


PICTURES = {'frame': frame, 'empty': empty_chair, 'silhouette': silhouette}

if __name__ == '__main__':
    import bl
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('names', nargs='*')
    ap.add_argument('--raw', required=True)
    ap.add_argument('--res', type=int, default=SIZE * 3)
    ap.add_argument('--samples', type=int, default=64)
    a = ap.parse_args()
    for name in a.names or PICTURES:
        bl.reset()
        PICTURES[name](bl)
        bl.render(os.path.join(a.raw, 'portrait_' + name + '.npz'), a.res, a.samples)
        print('rendered', name)
