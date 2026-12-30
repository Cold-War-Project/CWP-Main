#!/usr/bin/env python3
"""The crisis room (gui/cwp_crisis_room.gui): a dark hall with a big board on the wall, a round table with a green cloth
under a ring of light, and a red telephone. It is rendered in layers, because the game's own map, faces and flags stand
between them: `hall` and the same hall under red `alarm` light, the ring of `light`, and the `table`.

    PYTHONPATH=<folder with bpy> python3 -B room.py --raw <folder>       renders the layers, four minutes on four cores
    python3 -B room.py --raw <folder> --build                            writes the textures from them, no Blender needed
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'gfx', 'interface', 'cwp_ui', 'crisis')

# The picture is 620 x 600 on a 1080p screen. Distances in metres, the camera looks along +Y from the eye level of
# somebody who sits at the table.
WIDTH, HEIGHT = 620, 600
FOCAL = 934.0            # pixels for one metre at a distance of one metre
EYE, BACK = 1.83, 7.5    # height of the eye, distance to the middle of the table
HORIZON = 326            # line of the picture where things at eye level stand
MIDDLE = 281             # the event's text covers the picture from x 562 on
BOARD = (8, 12, 545, 241)   # where the live map goes
ZOOM = 2                 # texture pixels for one pixel of the screen
WALL = 14.5              # distance of the wall
TABLE, TOP = 2.12, 0.78  # radius and height of the table


def up(y, distance):
    """Height above the floor of a point that the picture shows on line y."""
    return EYE + (HORIZON - y) * distance / FOCAL


def right(x, distance):
    return (x - MIDDLE) * distance / FOCAL


def scene(layer):
    import bpy
    import bl
    from bl import area, box, enamel, glow, lathe, painted, ring, sphere, steel, tube
    sc = bl.reset()
    w = bpy.data.worlds.new('dark')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.012, 0.016, 0.022, 1)
    cam = bl.camera(loc=(0, -BACK, EYE), target=(0, 0, EYE), lens=50)
    cam.data.sensor_width = 36
    cam.data.lens = FOCAL / WIDTH * 36
    cam.data.shift_x = (WIDTH / 2 - MIDDLE) / WIDTH
    cam.data.shift_y = (HORIZON - HEIGHT / 2) / WIDTH

    def seen(o, camera=True):
        """Objects of the other layers stay in the scene for light, shadow and reflection."""
        o.visible_camera = camera
        return o

    hall, light, table = layer in ('hall', 'alarm'), layer == 'light', layer == 'table'

    # ---- hall
    concrete = painted('concrete', (0.050, 0.055, 0.062), 0.0, 0.8, brush=0.22, crease=0.6, edge=0.10, dist=0.5,
                       brush_scale=0.9, spec=0.25, stretch=(1, 1, 0.35))
    dark = painted('dark', (0.016, 0.018, 0.021), 0.0, 0.6, brush=0.1, crease=0.6, edge=0.25, dist=0.2, spec=0.3)
    y = WALL - BACK
    seen(box((14, 0.2, 9), concrete, (0, y + 0.45, 4.2)), hall)
    seen(box((14, 16, 0.1), painted('floor', (0.010, 0.011, 0.013), 0.0, 0.22, brush=0.1, crease=0.0, edge=0.0,
                                    spec=0.6), (0, 1.5, -0.05)), hall)
    x0, y0, bw, bh = BOARD
    left, rightmost = right(x0, WALL), right(x0 + bw, WALL)
    top, bottom = up(y0, WALL), up(y0 + bh, WALL)
    cx, cz, sw, sh = (left + rightmost) / 2, (top + bottom) / 2, rightmost - left, top - bottom
    screen = bl.glow('screen', (0.06, 0.16, 0.24), 0.9)
    seen(box((sw, 0.05, sh), screen, (cx, y + 0.12, cz)), hall)
    frame = 0.13
    for sx, sz, lx, lz in ((sw + 2 * frame, frame, cx, top + frame / 2), (sw + 2 * frame, frame, cx, bottom - frame / 2),
                           (frame, sh, left - frame / 2, cz), (frame, sh, rightmost + frame / 2, cz)):
        seen(box((sx, 0.35, sz), steel('frame', (0.16, 0.17, 0.19), 0.35, edge=0.5, dist=0.1), (lx, y, lz),
                 bevelled=0.03), hall)
    # ribs of the wall below the board
    for i in range(-9, 10):
        seen(box((0.10, 0.22, 2.9), concrete, (i * 0.62, y + 0.25, 1.2), bevelled=0.02), hall)
    seen(box((14, 0.5, 0.35), concrete, (0, y + 0.1, bottom - 0.42), bevelled=0.04), hall)

    # people on the far side of the table: shapes in the dark with the board's light on their shoulders, because the
    # two portraits in front of them are the only faces that count
    cloth = painted('cloth', (0.0050, 0.0054, 0.0064), 0.0, 0.85, brush=0.0, crease=0.0, edge=0.0, spec=0.03)
    skin = painted('skin', (0.020, 0.0135, 0.0105), 0.0, 0.70, brush=0.0, crease=0.0, edge=0.0, spec=0.06)
    hair = painted('hair', (0.0060, 0.0052, 0.0046), 0.0, 0.55, brush=0.0, crease=0.0, edge=0.0, spec=0.10)
    collar = painted('collar', (0.075, 0.075, 0.075), 0.0, 0.8, brush=0.0, crease=0.0, edge=0.0, spec=0.0)
    white = painted('paper', (0.70, 0.70, 0.66), 0.0, 0.7, brush=0.04, crease=0.2, edge=0.0)
    for k, turn in enumerate((-50, -34, -20, 20, 34, 50)):
        if k in (0, 5):    # their heads would stand right behind the faces of the two leaders
            continue
        a = math.radians(turn)
        r = TABLE + 0.20
        size = (1.0, 0.97, 1.03, 0.99, 1.02, 0.96)[k]
        g = bl.empty('person', loc=(r * math.sin(a), r * math.cos(a), 0), rot=(0, 0, -turn), scale=size)
        # shoulders and chest: rounded slices, broad at the shoulders
        slices = [(0.205, 0.120, 0.55), (0.212, 0.128, 0.95), (0.222, 0.130, 1.10), (0.226, 0.122, 1.17),
                  (0.214, 0.108, 1.215), (0.180, 0.092, 1.248), (0.125, 0.076, 1.278), (0.078, 0.066, 1.308),
                  (0.060, 0.060, 1.335)]
        verts, faces, n = [], [], 40
        for hx, hy, hz in slices:
            for i in range(n):
                t = math.tau * i / n
                c, d = math.cos(t), math.sin(t)
                verts.append((hx * math.copysign(abs(c) ** 0.72, c), hy * math.copysign(abs(d) ** 0.72, d), hz))
        for j in range(len(slices) - 1):
            for i in range(n):
                m = (i + 1) % n
                faces.append((j * n + i, j * n + m, (j + 1) * n + m, (j + 1) * n + i))
        seen(bl.obj('chest', bl.mesh_from(verts, faces), cloth, g, auto=None), hall)
        for side in (-1, 1):
            arm = [(side * 0.185, 0.0, 1.170), (side * 0.224, -0.01, 1.08), (side * 0.238, -0.05, 0.96),
                   (side * 0.240, -0.10, 0.60)]
            seen(tube(arm, 0.062, cloth, g, radii=[0.95, 1.0, 0.95, 0.85], smooth=True, res=8), hall)
        turned = (14, -10, 6, -8, 12, -16)[k]
        h = bl.empty('head', g, (0, -0.02, 1.445), (6, 0, turned))
        seen(sphere(0.093, skin, (0, 0, 0), h, 32, 20, (0.80, 0.96, 1.20)), hall)
        seen(sphere(0.098, hair, (0, 0.020, 0.024), h, 32, 20, (0.86, 0.96, 1.08)), hall)
        for side in (-1, 1):
            seen(sphere(0.020, skin, (side * 0.076, 0.004, 0.0), h, 16, 10, (0.45, 0.8, 1.3)), hall)
        seen(sphere(0.014, skin, (0, -0.093, -0.014), h, 16, 10, (0.85, 1.0, 1.9)), hall)
        seen(lathe([(0.0001, 0.02), (0.050, 0.02), (0.056, -0.13), (0.0001, -0.13)], skin, (0, 0.01, -0.03), parent=h,
                   seg=24), hall)
        if k in (1, 4):    # caps
            seen(lathe([(0.0001, 0.052), (0.098, 0.048), (0.118, 0.030), (0.092, 0.006), (0.090, -0.030)], cloth,
                       (0, 0.0, 0.082), (6, 0, 0), h, 40), hall)
        shirt = [(-0.046, -0.112, 1.262), (0.046, -0.112, 1.262), (0.0, -0.140, 1.105)]
        seen(bl.obj('shirt', bl.mesh_from(shirt, [(0, 1, 2)]), collar, g, smooth=False), hall)
        tie = [(-0.012, -0.118, 1.250), (0.012, -0.118, 1.250), (0.015, -0.146, 1.12), (-0.015, -0.146, 1.12)]
        seen(bl.obj('tie', bl.mesh_from(tie, [(0, 1, 2, 3)]), hair, g, smooth=False), hall)

    # ---- the ring of light
    z = up(268, BACK)
    lamp = ring(TABLE * 0.98, 0.027, glow('lamp', (1.0, 0.97, 0.90), 30.0), (0, 0, z), seg=160)
    seen(lamp, light)
    seen(ring(TABLE * 0.98 + 0.07, 0.028, steel('rail', (0.3, 0.31, 0.33), 0.3), (0, 0, z + 0.05), seg=160), light)

    # ---- table
    felt = painted('felt', (0.018, 0.070, 0.045), 0.0, 0.95, brush=0.10, crease=0.25, edge=0.0, spec=0.08,
                   brush_scale=7, stretch=(1, 1, 1))
    wood = enamel('rim', (0.020, 0.013, 0.010), 0.16, brush=0.10, crease=0.3, edge=0.12)
    seen(lathe([(0.0001, TOP), (TABLE - 0.30, TOP)], felt, seg=192), table)
    seen(lathe([(TABLE - 0.31, TOP - 0.004), (TABLE - 0.30, TOP + 0.012), (TABLE - 0.27, TOP + 0.020),
                (TABLE - 0.04, TOP + 0.020), (TABLE, TOP - 0.01), (TABLE + 0.005, TOP - 0.05), (TABLE, TOP - 0.10),
                (TABLE - 0.06, TOP - 0.13), (TABLE - 0.10, TOP - 0.60), (TABLE - 0.12, 0.0)], wood, seg=192), table)
    # papers in front of the chairs
    for k, turn in enumerate((-50, -34, -20, 20, 34, 50)):
        a = math.radians(turn)
        r = TABLE - 0.50
        seen(box((0.21, 0.29, 0.006), white, (r * math.sin(a), r * math.cos(a), TOP + 0.004),
                 (0, 0, -turn + (3, -5, 2, 6, -4, 3)[k])), table)

    # the telephone
    red = enamel('red', (0.62, 0.010, 0.010), 0.14, brush=0.05, crease=0.55, edge=0.35, dist=0.10, coat=1.0,
                 edge_colour=(1.0, 0.20, 0.14))
    black = painted('black', (0.012, 0.012, 0.013), 0.0, 0.35, brush=0.0, crease=0.3, edge=0.3)
    g = bl.empty('phone', loc=(0, -1.72, TOP + 0.02), rot=(0, 0, 0), scale=2.15)
    layers = [(0.150, 0.110, 0.000), (0.152, 0.112, 0.012), (0.146, 0.106, 0.022), (0.128, 0.090, 0.050),
              (0.104, 0.070, 0.085), (0.086, 0.052, 0.108), (0.078, 0.044, 0.114)]
    verts, faces, n = [], [], 48
    for hx, hy, hz in layers:
        for i in range(n):
            t = math.tau * i / n
            c, s = math.cos(t), math.sin(t)
            p = 0.42
            verts.append((hx * math.copysign(abs(c) ** p, c), hy * math.copysign(abs(s) ** p, s), hz))
    for j in range(len(layers) - 1):
        for i in range(n):
            k = (i + 1) % n
            faces.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
    faces.append(tuple(range(n))[::-1])
    faces.append(tuple((len(layers) - 1) * n + i for i in range(n)))
    seen(bl.obj('body', bl.mesh_from(verts, faces), red, g, auto=50), table)
    # dial without numbers: a line that only knows one other end
    tilt = 58
    seen(lathe([(0.0001, 0.010), (0.040, 0.010), (0.046, 0.006), (0.050, 0.0), (0.0001, 0.0)], red, (0, -0.0815, 0.058),
               (tilt, 0, 0), g, 64), table)
    seen(lathe([(0.0001, 0.013), (0.020, 0.0125), (0.022, 0.010), (0.0001, 0.010)], steel('cap', (0.75, 0.76, 0.78), 0.2),
               (0, -0.0815, 0.058), (tilt, 0, 0), g, 48), table)
    # cradle and receiver
    for s in (-1, 1):
        seen(box((0.022, 0.070, 0.030), red, (s * 0.052, 0.0, 0.123), (0, 0, 0), g, 0.008), table)
    arc = [(-0.150, 0, 0.118), (-0.140, 0, 0.146), (-0.100, 0, 0.166), (-0.045, 0, 0.176), (0.045, 0, 0.176),
           (0.100, 0, 0.166), (0.140, 0, 0.146), (0.150, 0, 0.118)]
    seen(tube(arc, 0.0205, red, g, radii=[1.15, 1.2, 1.05, 0.92, 0.92, 1.05, 1.2, 1.15], smooth=True, res=10), table)
    for s in (-1, 1):
        seen(lathe([(0.0001, 0.030), (0.026, 0.028), (0.036, 0.012), (0.039, -0.008), (0.037, -0.020), (0.0001, -0.020)],
                   red, (s * 0.148, 0, 0.118), (0, s * 12, 0), g, 48), table)
    # cord
    cord = []
    for i in range(241):
        t = i / 240
        x = 0.150 + 0.085 * math.sin(math.pi * t) + 0.02 * t
        yy = -0.02 + 0.16 * t
        zz = 0.10 * (1 - t) ** 2 + 0.010
        cord.append((x + 0.009 * math.cos(t * 46 * math.pi), yy, zz + 0.009 * math.sin(t * 46 * math.pi)))
    seen(tube(cord, 0.0042, black, g, res=4), table)

    # ---- light: the lamp itself, a soft pool on the table, a cold glow from the board
    area((0, 0, z + 0.02), (0, 0, 0), 3.6, 62, (1.0, 0.95, 0.86)).visible_camera = False
    area((cx, y - 0.3, cz), (0, -2, 0.5), 6.0, 60, (0.45, 0.72, 1.0), 2.6).visible_camera = False
    if hall:    # from behind on the heads and shoulders of the people at the table
        rim = (1.0, 0.10, 0.06) if layer == 'alarm' else (0.55, 0.78, 1.0)
        area((0, 4.0, 2.9), (0, 1.9, 1.3), 5.5, 420, rim, 0.4).visible_camera = False
    if layer == 'alarm':
        for side in (-1, 1):
            area((side * 2.75, y - 1.15, 2.05), (side * 2.0, y + 1, 1.45), 0.5, 150, (1.0, 0.030, 0.012)).visible_camera = False
            area((side * 4.6, y - 1.6, 4.4), (side * 4.4, y, 4.2), 0.8, 60, (1.0, 0.030, 0.012)).visible_camera = False
        area((0, 1.2, 4.6), (0, 2.6, 1.0), 1.2, 26, (1.0, 0.035, 0.015)).visible_camera = False
    front = area((0.25, -3.1, 2.05), (0, -1.72, 1.0), 0.45, 7.5, (1.0, 0.96, 0.9))
    front.visible_camera = False
    return sc


def load(raw, name, zoom=ZOOM):
    import cv2
    import numpy as np
    img = cv2.imread(os.path.join(raw, name + '.png'), cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535
    img = img[..., [2, 1, 0, 3]]
    if img.shape[1] != WIDTH * zoom:
        img = cv2.resize(img, (WIDTH * zoom, HEIGHT * zoom), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    return img


def soft(a, sigma):
    """Wide blurs at a quarter of the size."""
    import cv2
    h, w = a.shape[:2]
    small = cv2.resize(a, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(small, (0, 0), sigma / 4), (w, h), interpolation=cv2.INTER_CUBIC)


def build(raw, out):
    """The layers as textures, twice the size on the screen; alarm and the shades, which have no fine lines, once the size."""
    import bc7
    import cv2
    import numpy as np
    rng = np.random.default_rng(1962)

    def ramp(first, last, count, zoom=ZOOM):
        """0 before the first line or column, 1 after the last, smooth in between."""
        at = (((np.arange(count) + 0.5) / zoom - first) / (last - first)).clip(0, 1).astype(np.float32)
        return at * at * (3 - 2 * at)

    # Below the event's text the picture sinks into the dark and then fades out
    def dark(zoom):
        return 1 - 0.9 * ramp(528, 574, WIDTH * zoom, zoom)

    def fade(zoom):
        return 1 - ramp(562, 618, WIDTH * zoom, zoom)

    # the hall: a little grain keeps the dark walls from showing bands
    hall = load(raw, 'hall')[..., :3].clip(0, 1) ** 1.06
    hall *= dark(ZOOM)[None, :, None]
    hall += rng.normal(0, 1.1 / 255, hall.shape[:2]).astype(np.float32)[..., None]
    bc7.write(f'{out}/hall.dds', np.dstack([hall.clip(0, 1), np.tile(fade(ZOOM), (len(hall), 1))]))

    # the ring of light with its halo, lines 216 to 316
    light = load(raw, 'light')
    shine = light[..., :3] * light[..., 3:]
    bright = np.clip((shine.max(-1) - 0.6) / 0.4, 0, 1)
    halo = (0.55 * soft(bright, 5 * ZOOM) + 0.55 * soft(bright, 16 * ZOOM) + 0.45 * soft(bright, 34 * ZOOM)).clip(0, 1)
    top, tall = 216, 100
    lines = HEIGHT * ZOOM
    halo *= (ramp(top, top + 26, lines) * (1 - ramp(top + tall - 26, top + tall, lines)))[:, None]
    alpha = 1 - (1 - light[..., 3]) * (1 - halo)
    warm = np.array([1.0, 0.95, 0.86], np.float32)
    colour = (shine + warm * (halo * (1 - light[..., 3]))[..., None]) / np.maximum(alpha, 1e-4)[..., None]
    alpha *= fade(ZOOM)
    bc7.write(f'{out}/light.dds', np.dstack([colour.clip(0, 1), alpha])[top * ZOOM:(top + tall) * ZOOM])

    # the table, lines 400 to 600
    table = load(raw, 'table')
    table[..., 3] *= fade(ZOOM)
    bc7.write(f'{out}/table.dds', table[400 * ZOOM:HEIGHT * ZOOM])

    # the same dark over the shoulder of the leader on the right, from 528, 300 on: 92 x 300, once the size
    shade = np.zeros((HEIGHT, WIDTH, 4), np.float32)
    shade[..., 3] = 0.96 * ramp(300, 360, HEIGHT, 1)[:, None] * ramp(528, 574, WIDTH, 1) * fade(1)
    bc7.write(f'{out}/shade.dds', shade[300:, 528:])

    # and under the table on the left, where a wide coat would hang down beside it: from 0, 420 on, 72 x 180
    shade = np.zeros((HEIGHT, WIDTH, 4), np.float32)
    shade[..., 3] = 0.96 * ramp(420, 456, HEIGHT, 1)[:, None] * (1 - ramp(28, 72, WIDTH, 1))
    bc7.write(f'{out}/shade_left.dds', shade[420:, :72])

    # the hall under red alarm light, for the last steps before war. It fades in and out over the other one
    alarm = load(raw, 'alarm', 1)[..., :3].clip(0, 1) ** 1.06
    alarm *= dark(1)[None, :, None]
    alarm += rng.normal(0, 0.8 / 255, alarm.shape[:2]).astype(np.float32)[..., None]
    bc7.write(f'{out}/alarm.dds', np.dstack([alarm.clip(0, 1), np.tile(fade(1), (HEIGHT, 1))]))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--raw', required=True)
    p.add_argument('--zoom', type=float, default=2.0)
    p.add_argument('--samples', type=int, default=64)
    p.add_argument('--build', action='store_true')
    p.add_argument('layers', nargs='*', default=[])
    o = p.parse_args()
    if o.build:
        build(o.raw, OUT)
        return
    os.makedirs(o.raw, exist_ok=True)
    import bpy
    for name in o.layers or ('hall', 'light', 'table', 'alarm'):
        sc = scene(name)
        zoom = o.zoom / 2 if name == 'alarm' else o.zoom
        sc.render.resolution_x, sc.render.resolution_y = round(WIDTH * zoom), round(HEIGHT * zoom)
        sc.render.resolution_percentage = 100
        sc.cycles.samples = o.samples
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 5
        sc.render.film_transparent = name in ('light', 'table')
        sc.render.threads_mode = 'AUTO'
        sc.render.image_settings.file_format = 'PNG'
        sc.render.image_settings.color_mode = 'RGBA'
        sc.render.image_settings.color_depth = '16'
        sc.view_settings.view_transform = 'Standard'
        sc.render.filepath = os.path.join(o.raw, name + '.png')
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()
