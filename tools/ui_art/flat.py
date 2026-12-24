#!/usr/bin/env python3
"""The flat pieces of the shared screens, drawn without Blender: the sunken display, the ring around the chosen place on
the world map, the plate over an unused place in the sidebar, bars and rings in the colours of the two camps.

    python3 tools/ui_art/flat.py [output folder, default gfx/interface/cwp_ui]
"""
import pathlib
import sys

import numpy as np

import dds

SS = 4  # supersampling


def smooth(edge0, edge1, x):
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def shrink(img, size):
    """Average SS x SS blocks, colours weighted with their opacity."""
    h, w = size
    a = img[..., 3:4]
    block = (img * np.concatenate([a, a, a, np.ones_like(a)], -1)).reshape(h, SS, w, SS, 4).mean((1, 3))
    block[..., :3] /= np.maximum(block[..., 3:4], 1e-6)
    return block


def over(base, colour, alpha):
    """Lay a colour with an opacity map over a picture."""
    alpha = alpha[..., None]
    out_a = alpha + base[..., 3:4] * (1 - alpha)
    rgb = (np.asarray(colour) * alpha + base[..., :3] * base[..., 3:4] * (1 - alpha)) / np.maximum(out_a, 1e-6)
    return np.concatenate([rgb, out_a], -1)


def well(size=64, cut=8):
    """Dark glass under the surface: shadow from the upper edge, a light line on the lower one, cut corners.
    Used as Corneredtiled with a border of 12 screen pixels (24 here)."""
    n = size * SS
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / SS
    left, top = np.minimum(x, size - x), np.minimum(y, size - y)
    # Distance to the outline of a square whose corners are cut at 45 degrees
    d = np.minimum(np.minimum(left, top), (left + top - cut) / np.sqrt(2))
    img = np.zeros((n, n, 4), np.float32)
    img[..., :3] = (0.082, 0.094, 0.102)
    img[..., 3] = 0.94 * smooth(-0.5, 0.5, d)
    inside = smooth(-0.5, 0.5, d)
    img = over(img, (0, 0, 0), inside * 0.55 * (1 - smooth(0, 14, np.minimum(d, y))))
    img = over(img, (0, 0, 0), inside * 0.75 * (1 - smooth(1.0, 2.5, d)))
    lower = (y > size / 2) & (np.abs(x - size / 2) < size)
    img = over(img, (0.62, 0.66, 0.68), inside * 0.38 * lower * (smooth(1.6, 2.4, d) - smooth(3.0, 3.8, d)) * (size - y < cut))
    return shrink(img, (size, size))


def blank(size=76):
    """Steel cover plate with one screw, for a place in the sidebar that nothing uses."""
    n = size * SS
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / SS - size / 2
    r = np.hypot(x, y)
    img = np.zeros((n, n, 4), np.float32)
    disc = 1 - smooth(34.5, 35.5, r)
    light = 0.5 - 0.5 * y / 36                       # 1 at the top, 0 at the bottom
    img[..., :3] = (np.array((0.17, 0.19, 0.20)) * (0.75 + 0.5 * light)[..., None])
    img[..., 3] = disc
    rim = smooth(31.5, 32.5, r) * disc
    img = over(img, (0.52, 0.55, 0.56), rim * 0.55 * light)
    img = over(img, (0, 0, 0), rim * 0.6 * (1 - light))
    img = over(img, (0, 0, 0), 0.5 * (1 - smooth(0, 1.6, np.abs(r - 31))) * disc)
    screw = 1 - smooth(9.5, 10.3, r)
    img = over(img, (0, 0, 0), 0.6 * (1 - smooth(10, 13, np.hypot(x, y - 1.2))))
    img = over(img, (0.33, 0.35, 0.36), screw)
    img = over(img, (0.70, 0.73, 0.74), screw * 0.5 * smooth(8.2, 9.2, r) * light)
    along, across = (x + y) / np.sqrt(2), (x - y) / np.sqrt(2)
    slot = (1 - smooth(1.2, 1.9, np.abs(across))) * (1 - smooth(7.6, 8.4, np.abs(along)))
    img = over(img, (0.03, 0.035, 0.04), slot)
    return shrink(img, (size, size))


def chosen(size=88):
    """Four bright corner arcs around the chosen place on the world map."""
    n = size * SS
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / SS - size / 2
    r = np.hypot(x, y)
    # Gaps at the top, right, bottom and left, like a gun sight
    arc = smooth(4.5, 6.5, np.minimum(np.abs(x), np.abs(y)))
    img = np.zeros((n, n, 4), np.float32)
    img = over(img, (0, 0, 0), 0.55 * arc * (1 - smooth(1.5, 5.0, np.abs(r - 36))))
    img = over(img, (0.91, 0.95, 0.93), arc * (1 - smooth(1.5, 2.3, np.abs(r - 36))))
    return shrink(img, (size, size))


WEST, EAST, PLAIN = (0.31, 0.64, 0.85), (0.90, 0.22, 0.18), (0.91, 0.95, 0.93)
WEST_NEW, EAST_NEW = (0.72, 0.91, 1.0), (1.0, 0.66, 0.58)    # what one side has gained lately
TRACK = (0.200, 0.226, 0.236)    # light enough to see on the slate cloth and on black how long the full bar is


def bar(colour, size=32):
    """Fill of a straight bar, tiled with a border of 4 screen pixels: a little light from above."""
    y = ((np.arange(size) + 0.5) / size)[:, None]
    shade = 0.80 - 0.10 * y + 0.20 * (1 - smooth(1.0, 3.0, y * size)) - 0.18 * smooth(size - 3.0, size - 1.0, y * size)
    img = np.ones((size, size, 4), np.float32)
    img[..., :3] = np.asarray(colour) * shade[..., None]
    return img


def hatch(size=16):
    """Stripes for land that both camps want: a tile for the game's opacity mask, 8 screen pixels wide."""
    y, x = np.mgrid[0:size, 0:size]
    img = np.ones((size, size, 4), np.float32)
    img[..., 3] = np.where((x + y) % size < 9, 1.0, 0.24)
    return img


def ring(colour, track, size=164):
    """Two frames for the game's round progress bar: the empty track and the full ring. Thinner than the game's own."""
    n = size * 2
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / 2 - size / 2
    r = np.hypot(x, y)
    frames = []
    for fill in (track, colour):
        img = np.zeros((n, n, 4), np.float32)
        if fill is not None:
            band = smooth(56.0, 57.0, r) * (1 - smooth(76.0, 77.0, r))
            img = over(img, (0, 0, 0), 0.75 * smooth(53.5, 55.5, r) * (1 - smooth(77.5, 80.0, r)))
            light = 0.86 - 0.14 * y / 77
            img = over(img, (0, 0, 0), band)
            img[..., :3] = np.where(band[..., None] > 0, np.asarray(fill) * light[..., None], img[..., :3])
        a = img[..., 3:4]
        block = (img * np.concatenate([a, a, a, np.ones_like(a)], -1)).reshape(size, 2, size, 2, 4).mean((1, 3))
        block[..., :3] /= np.maximum(block[..., 3:4], 1e-6)
        frames.append(block)
    return np.concatenate(frames, 1)


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parents[2] / 'gfx/interface/cwp_ui')
    (out / 'sidebar').mkdir(parents=True, exist_ok=True)
    (out / 'world').mkdir(exist_ok=True)
    dds.write(str(out / 'well.dds'), well())
    dds.write(str(out / 'world/chosen.dds'), chosen())
    dds.write(str(out / 'world/hatch.dds'), hatch())
    dds.write(str(out / 'sidebar/blank.dds'), blank())
    (out / 'bars').mkdir(exist_ok=True)
    for name, colour in (('west', WEST), ('east', EAST), ('west_new', WEST_NEW), ('east_new', EAST_NEW), ('white', PLAIN),
                         ('track', TRACK)):
        dds.write(str(out / f'bars/bar_{name}.dds'), bar(colour))
    # The red ring lies below and shows both shares together, the blue one on top shows only its own
    dds.write(str(out / 'bars/ring_east.dds'), ring(EAST, TRACK))
    dds.write(str(out / 'bars/ring_west.dds'), ring(WEST, None))
    dds.write(str(out / 'bars/ring_white.dds'), ring(PLAIN, TRACK))


if __name__ == '__main__':
    main()
