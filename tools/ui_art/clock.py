#!/usr/bin/env python3
"""The doomsday clock: the case and the dial are a Blender model seen from the front, the hands with
their shadows and the highlight of the glass are drawn in two dimensions.

    PYTHONPATH=<folder with bpy> python3 -B clock.py --raw <folder>       renders case and dial
"""
import argparse
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post  # noqa: E402

RADIUS = 0.455            # outer radius of the ring as a share of the texture width
UNITS = 1.0 / RADIUS      # width of the picture when the ring has radius 1
DIAL = 0.865              # radius of the visible dial


def face(raw, res, samples):
    import bl
    from bl import camera, enamel, lathe, painted, plate, rad, sphere, steel
    bl.reset()
    bl.world(horizon=(0.38, 0.40, 0.44), floor=(0.07, 0.045, 0.03), band=0.8)
    bl.area((0, -2.4, 5.6), size=2.4, power=520, colour=(1.0, 0.96, 0.90))
    fill = bl.area((0, -9, 1.0), size=9, power=170, colour=(0.85, 0.92, 1.0))
    fill.visible_glossy = False
    camera(UNITS)
    turn = (90, 0, 0)
    metal = steel('ring', (0.62, 0.65, 0.69), 0.30, brush=0.10, crease=0.7, dist=0.12, edge=0.0)
    black = painted('dial', (0.0105, 0.0115, 0.0130), 0.0, 0.55, brush=0.25, crease=0.75, edge=0.0, dist=0.25,
                    spec=0.25, brush_scale=2.2)
    white = painted('dot', (0.92, 0.92, 0.88), 0.0, 0.4, brush=0.0, crease=0.2, edge=0.0, emission=(1.0, 0.98, 0.92),
                    emission_strength=0.55)
    dim = painted('dim', (0.085, 0.088, 0.092), 0.0, 0.5, brush=0.0, crease=0.35, edge=0.0)
    red = enamel('wedge', (0.62, 0.016, 0.012), 0.35, brush=0.10, crease=0.25, edge=0.0, coat=0.0,
                 emission=(1.0, 0.02, 0.01), emission_strength=0.18)
    bead = [(0.935 - 0.065 * math.cos(math.pi * i / 16), 0.120 * math.sin(math.pi * i / 16)) for i in range(17)]
    lathe([(DIAL, -0.12), *bead, (1.0, -0.1)], metal, rot=turn, seg=192, auto=None)
    lathe([(0.0001, -0.09), (DIAL + 0.02, -0.09), (DIAL + 0.02, -0.2), (0.0001, -0.2)], black, rot=turn, seg=192)

    def polar(r, minutes):
        a = rad(90 - minutes * 6)
        return r * math.cos(a), r * math.sin(a)

    # hour marks: the last quarter is bright
    for hour in range(1, 13):
        m = hour * 5
        bright = m >= 45
        x, z = polar(0.752, m)
        size = 0.056 if bright else 0.042
        if hour == 12:
            size = 0.068
        sphere(size, white if bright else dim, (x, 0.09, z), None, 32, 16, (1, 0.32, 1))
    # minutes of the last quarter
    for m in range(46, 60):
        if m % 5:
            x, z = polar(0.775, m)
            w, h = 0.010, 0.024
            plate([(-w, -h), (w, -h), (w, h), (-w, h)], 0.02, white, (x, 0.088, z), (0, m * 6 - 360, 0))
    # red field: the last five minutes
    outer = [polar(0.672, 55 + 5 * i / 12) for i in range(13)]
    inner = [polar(0.30, 60 - 5 * i / 12) for i in range(13)]
    plate(outer + inner, 0.016, red, (0, 0.086, 0))
    lathe([(0.0001, 0.02), (0.05, 0.018), (0.075, 0.0), (0.075, -0.02)], metal, (0, 0.085, 0), turn)
    bl.render(os.path.join(raw, 'clock_face.npz'), res, samples)


# ---------------------------------------------------------------- hands and glass, two dimensions

def hand(size, angle, length, tail, w_tip, w_root, colour=(0.96, 0.96, 0.93), hub=0.055, ss=4):
    """Hand with a ridge along the middle, hub and soft shadow. `angle` in degrees clockwise from 12;
    lengths and widths as shares of the ring radius. Straight-alpha picture."""
    n = size * ss
    unit = RADIUS * n                       # pixels in one ring radius
    y, x = np.mgrid[0:n, 0:n] + 0.5 - n / 2
    a = math.radians(angle)
    ux, uy = math.sin(a), -math.cos(a)      # along the hand on the screen (y down)

    def shape(dx, dy):
        px, py = (x - dx * unit) / unit, (y - dy * unit) / unit
        along = px * ux + py * uy
        across = -px * uy + py * ux
        t = np.clip((along + tail) / (length + tail), 0, 1)
        half = w_root + (w_tip - w_root) * t
        # pointed tip and rounded tail
        d = np.maximum(np.abs(across) - half, np.maximum(along - length - 0, -along - tail))
        point = np.abs(across) * 0.95 + (along - length) * 0.32
        d = np.maximum(d, point)
        r = np.hypot(px, py)
        return np.minimum(d, r - hub), across, r

    d, across, r = shape(0, 0)
    alpha = np.clip(0.5 - d * unit, 0, 1)
    # shading: light from above; the side of the ridge that looks up is lighter
    normal_up = np.where(across * ux < 0, 1.0, -1.0) * np.minimum(1, np.abs(across) / 0.006) * abs(ux)
    shade = 0.90 + 0.10 * normal_up - 0.05 * np.clip(across * 0, 0, 1)
    in_hub = r < hub
    hub_shade = 0.78 - 0.42 * np.clip(y / unit / hub, -1, 1)
    shade = np.where(in_hub, hub_shade, shade)
    cap = r < hub * 0.42
    shade = np.where(cap, 0.62 + 0.38 * np.clip(-y / unit / (hub * 0.42), -1, 1), shade)
    rgb = np.clip(np.array(colour) * shade[..., None], 0, 1)
    img = np.concatenate([rgb, alpha[..., None]], -1).astype(np.float32)
    sd, _, _ = shape(0.0, 0.040)
    shadow = np.zeros_like(img)
    shadow[..., 3] = post.blur(np.clip(0.5 - sd * unit, 0, 1), 0.017 * unit) * 0.80
    # the shadow stays on the dial
    shadow[..., 3] *= np.clip((DIAL - np.hypot(x, y) / unit) * unit, 0, 1)
    return post.place(post.over(img, shadow), size, scale=ss)


def minute_hand(size, minutes_to_midnight):
    thick = 1.0 if size > 200 else 1.5
    return hand(size, -6.0 * minutes_to_midnight, 0.69, 0.18, 0.012 * thick, 0.027 * thick)


def hour_hand(size):
    thick = 1.0 if size > 200 else 1.3
    return hand(size, 0.0, 0.42, 0.13, 0.020 * thick, 0.036 * thick, hub=0.070)


def glass(size, ss=4):
    """Only the reflections: a window-like cap at the top, a thin light line at the lower edge."""
    n = size * ss
    unit = RADIUS * n
    y, x = (np.mgrid[0:n, 0:n] + 0.5 - n / 2) / unit
    r = np.hypot(x, y) / DIAL
    inside = np.clip((1 - r) * DIAL * unit + 0.5, 0, 1)
    # crescent: inside the glass, outside a circle that is shifted down
    r2 = np.hypot(x, y - 0.62) / 1.16
    cap = np.clip((r2 - 1) * 9, 0, 1) * np.clip((0.965 - r) * 26, 0, 1)
    cap = cap * np.clip(0.10 + 0.95 * (-y - 0.10), 0, 1) * 0.24
    low = np.exp(-((r - 0.955) / 0.018) ** 2) * np.clip((y - 0.30) * 1.6, 0, 1) * 0.22
    top = np.exp(-((r - 0.975) / 0.014) ** 2) * np.clip((-y - 0.25) * 1.5, 0, 1) * 0.30
    alpha = np.clip(cap + low + top, 0, 1) * inside
    img = np.ones((n, n, 4), np.float32)
    img[..., :3] = (0.90, 0.96, 1.0)
    img[..., 3] = alpha
    return post.place(img, size, scale=ss)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--raw', required=True)
    ap.add_argument('--res', type=int, default=720)
    ap.add_argument('--samples', type=int, default=64)
    a = ap.parse_args()
    face(a.raw, a.res, a.samples)
