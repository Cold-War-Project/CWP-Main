#!/usr/bin/env python3
"""Signal lamp: the socket (ring and dark glass) is a Blender model seen exactly from the front;
the lit glass and the light around it are computed, so that their colours are exactly the ones asked for.

    PYTHONPATH=<folder with bpy> python3 -B lamps.py --raw <folder>       renders the socket
"""
import argparse
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post  # noqa: E402

TEXTURE = 64
RING = 26.0       # outer radius of the ring in texture pixels
GLASS = 19.6      # radius of the visible glass in texture pixels
UNITS = 2.0 * 32 / RING   # width of the texture when the ring has radius 1

# core and fill colours, as shown on the screen
COLOURS = {
    'green': ((0.84, 1.00, 0.89), (0.31, 0.82, 0.49)),
    'amber': ((1.00, 0.91, 0.69), (1.00, 0.69, 0.18)),
    'red': ((1.00, 0.76, 0.72), (0.90, 0.22, 0.18)),
    'blue': ((0.75, 0.90, 1.00), (0.31, 0.64, 0.85)),
    'white': ((1.00, 1.00, 1.00), (0.91, 0.95, 0.93)),
}


def grooves(name, x, y):
    """Distance (in glass radii) to the nearest groove cut into the glass. y points down."""
    r = np.hypot(x, y)
    far = np.full_like(r, 9.0)
    if name == 'red':        # cross cut
        s = np.sqrt(0.5)
        return np.minimum(np.abs(x + y) * s, np.abs(x - y) * s)
    if name == 'green':      # ring cut
        return np.abs(r - 0.56)
    if name == 'amber':      # two bars
        return np.minimum(np.abs(y - 0.33), np.abs(y + 0.33))
    if name == 'blue':       # diamond cut
        return np.abs(np.abs(x) + np.abs(y) - 0.74) * np.sqrt(0.5)
    return far


def dome(name, super_sampling=8):
    """The lit glass, straight-alpha display picture, 64x64."""
    core, fill = (np.array(c) for c in COLOURS[name])
    n = TEXTURE * super_sampling
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / super_sampling - TEXTURE / 2
    x, y = x / GLASS, y / GLASS
    r = np.hypot(x, y)
    d = grooves(name, x, y)
    width = 0.085
    cut = np.exp(-(d / width) ** 2)
    # height of the glass and its slope: a shallow dome with the grooves cut in
    height = np.sqrt(np.clip(1.6 ** 2 - np.minimum(r, 1) ** 2, 0, None)) - 0.13 * np.exp(-(d / (width * 1.5)) ** 2)
    gy, gx = np.gradient(height, 1.0 / (GLASS * super_sampling))
    nz = 1 / np.sqrt(1 + gx ** 2 + gy ** 2)
    nx, ny = -gx * nz, -gy * nz
    # the lamp behind the glass: bright core, full colour, darker towards the rim
    t = np.clip(r, 0, 1)
    k = np.exp(-(t / 0.50) ** 2.2)[..., None]
    rgb = fill * (1 - k) + core * k
    rim = np.clip((t - 0.66) / 0.34, 0, 1) ** 1.6
    rgb = rgb * (1 - 0.50 * rim[..., None])
    # facets: every face turned to the light above is lighter, the lower ones darker
    light = (-ny * 0.92 + 0.02) * 0.62
    rgb = rgb * (1 + np.clip(light, -0.42, 0.40))[..., None]
    # grooves: dark line in the deep colour
    rgb = rgb * (1 - 0.56 * cut[..., None]) + fill * 0.35 * 0.56 * cut[..., None]
    # light that collects at the lower edge of the glass
    low = np.exp(-((r - 0.80) / 0.13) ** 2) * np.clip(y - 0.25, 0, 1)
    rgb = rgb + (0.55 * core + 0.45 * fill - rgb) * (0.60 * low * (1 - cut))[..., None]
    # mirror image of the lamp above: a soft bright cap under the upper edge
    wx, wy = x / 0.52, (y + 0.66) / 0.17
    cap = np.clip(1.25 - (np.abs(wx) ** 2.4 + np.abs(wy + 0.55 * wx * wx * 0.6) ** 2.4), 0, 1)
    rgb = rgb + (1 - rgb) * (0.72 * cap * (1 - 0.5 * cut))[..., None]
    alpha = np.clip((1 - r) * GLASS * super_sampling + 0.5, 0, 1)
    img = np.concatenate([np.clip(rgb, 0, 1), alpha[..., None]], -1)
    return post.place(img, TEXTURE, scale=super_sampling)


def glow(name, size=128):
    """Round soft light, strongest in the middle, gone before the border."""
    core, fill = (np.array(c) for c in COLOURS[name])
    y, x = np.mgrid[0:size, 0:size] + 0.5 - size / 2
    r = np.hypot(x, y) / (size / 2 - 1.0)
    fall = np.clip(1 - r, 0, 1)
    alpha = 0.62 * np.exp(-(r / 0.30) ** 2) + 0.36 * np.exp(-(r / 0.55) ** 2)
    alpha = alpha * np.clip(fall / 0.35, 0, 1) ** 1.4 * 0.95
    k = np.exp(-(r / 0.22) ** 2)[..., None]
    rgb = fill * (1 - k) + core * k
    return np.concatenate([rgb, alpha[..., None]], -1).astype(np.float32)


def socket(raw, res, samples):
    import bl
    bl.reset()
    bl.world(horizon=(0.40, 0.42, 0.46), floor=(0.07, 0.04, 0.025), band=0.8)
    bl.area((0, -3.2, 5.0), size=2.2, power=560, colour=(1.0, 0.96, 0.90))
    fill = bl.area((0, -9, 0.8), size=9, power=170, colour=(0.85, 0.92, 1.0))
    fill.data.shape = 'DISK'
    fill.visible_glossy = False
    bl.camera(UNITS)
    chrome = bl.steel('chrome', (0.66, 0.69, 0.72), 0.34, brush=0.10, crease=0.8, dist=0.16, edge=0.0)
    warm = bl.bronze('warm', (0.86, 0.50, 0.21), 0.38, brush=0.12, crease=0.25, dist=0.06, edge=0.0)
    dark = bl.painted('dark', (0.01, 0.01, 0.012), 0.0, 0.6, brush=0, edge=0, crease=0)
    glass = bl.painted('glass', (0.026, 0.034, 0.038), 0.0, 0.16, brush=0.0, edge=0, crease=0.4, coat=0.7,
                       dist=0.2, spec=0.35)
    g = GLASS / RING
    turn = (90, 0, 0)
    # outer ring: a broad half-round bead, bright above and dark below, with a thin warm ring inside
    bead = [(0.905 - 0.095 * math.cos(math.pi * i / 16), 0.135 * math.sin(math.pi * i / 16)) for i in range(17)]
    bl.lathe([(0.81, -0.1), *bead, (1.0, -0.1)], chrome, rot=turn, auto=None)
    bl.lathe([(g, -0.02), (g + 0.004, 0.070), (g + 0.018, 0.108), (g + 0.034, 0.108), (g + 0.050, 0.070),
              (g + 0.056, -0.02)], warm, rot=turn, auto=None)
    bl.lathe([(0.0001, 0.0), (0.99, 0.0), (0.99, -0.12), (0.0001, -0.12)], dark, rot=turn)
    prof = [(max(0.0001, g * 1.02 * math.sin(a)), 0.30 * math.cos(a)) for a in
            [math.pi / 2 * i / 24 for i in range(25)]]
    bl.lathe(prof, glass, rot=turn, auto=None)
    bl.render(os.path.join(raw, 'lamp_socket.npz'), res, samples)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--raw', required=True)
    ap.add_argument('--res', type=int, default=TEXTURE * 6)
    ap.add_argument('--samples', type=int, default=96)
    a = ap.parse_args()
    socket(a.raw, a.res, a.samples)
