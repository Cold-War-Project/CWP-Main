#!/usr/bin/env python3
"""The title bar of the wide windows, in both looks: its frame, and the globe of the window "Cold War" without the wide
empty rim it has in the sidebar. The game's own frame has a disc at each end for the
round keys of a side panel; a wide window is lower and wider, and there the discs lay squashed beside the closing cross.

    python3 tools/ui_art/head.py [mod folder]

62 screen pixels high and stretched to any width between two ends of 8: only the lamps of the second look change with
the width, and they are long already.
"""
import pathlib
import sys

import numpy as np

from PIL import Image

import dds
from flat import over, shrink, smooth, SS

WIDTH, HEIGHT = 1024, 124      # two texture pixels for one of the screen
LAMPS = 27
END = 16                       # `spriteborder` of the picture
GLOBE = 10, 10, 66, 66         # the globe in the picture for the sidebar, which has a wide empty rim


def grid():
    return (np.mgrid[0:HEIGHT * SS, 0:WIDTH * SS] + 0.5) / SS


def plain():
    """Thin steel with light from above."""
    y, x = grid()
    img = np.zeros(y.shape + (4,), np.float32)
    d = np.minimum(np.minimum(x, WIDTH - x), np.minimum(y, HEIGHT - y))
    img = over(img, (0, 0, 0), 0.42 * (1 - smooth(3, 16, d)))
    img = over(img, (0, 0, 0), 0.9 * (1 - smooth(3.5, 5.0, d)))
    light = 0.62 - 0.26 * y / HEIGHT
    steel = 1 - smooth(2.6, 3.4, d)
    img = over(img, np.stack([light * 0.96, light * 0.98, light], -1), steel)
    img = over(img, (0, 0, 0), 0.8 * (1 - smooth(0.6, 1.4, d)))
    return shrink(img, (HEIGHT, WIDTH))


def war_room():
    """A straight row of lamps along the top, above the keys, and their light on the cloth."""
    y, x = grid()
    img = np.zeros(y.shape + (4,), np.float32)
    band = 15.0
    pitch = (WIDTH - 2 * END) / LAMPS                 # only between the two ends, or the outermost gaps would not stretch
    along = ((x - END) % pitch) - pitch / 2
    img = over(img, (0, 0, 0), 0.50 * smooth(band, HEIGHT, y))
    img = over(img, (1.0, 0.95, 0.82), 0.11 * np.exp(-np.maximum(y - band, 0) / 20) * (0.55 + 0.45 * np.cos(2 * np.pi * along / pitch)))
    img = over(img, (0, 0, 0), 0.8 * (1 - smooth(0, 7, y - band)) * (y > band))
    img = over(img, (0.025, 0.025, 0.024), 1 - smooth(band - 0.6, band + 0.6, y))
    img = over(img, (0.40, 0.40, 0.38), 0.9 * (1 - smooth(0.7, 1.3, np.abs(y - band))))
    inside = (x > END) & (x < WIDTH - END)
    glow = np.exp(-(along / 9.0) ** 2 - ((y - 7.0) / 4.5) ** 2)
    img = over(img, (1.0, 0.93, 0.78), 0.34 * glow * (y < band) * inside)
    lamp = np.hypot(along / 5.2, (y - 7.0) / 2.6)
    img = over(img, (1.0, 0.98, 0.92), (1 - smooth(0.75, 1.1, lamp)) * inside)
    side = np.minimum(x, WIDTH - x)
    img = over(img, (0, 0, 0), 0.9 * (1 - smooth(1.2, 2.0, np.minimum(side, HEIGHT - y))))
    img = over(img, (0.40, 0.40, 0.38), 0.45 * (1 - smooth(0.7, 1.3, np.abs(HEIGHT - 3 - y))))
    return shrink(img, (HEIGHT, WIDTH))


def main():
    root = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[2]
    dds.write(str(root / 'gfx/interface/cwp_ui/head.dds'), plain())
    dds.write(str(root / 'gfx/skins/cwp_war_room/cwp_ui/head.dds'), war_room())
    for look in ('gfx/interface', 'gfx/skins/cwp_war_room'):
        globe = Image.open(root / look / 'cwp_ui/sidebar/coldwar.dds').convert('RGBA').crop(GLOBE)
        dds.write(str(root / look / 'cwp_ui/globe.dds'), np.asarray(globe))


if __name__ == '__main__':
    main()
