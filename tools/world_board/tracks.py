#!/usr/bin/env python3
"""Lines on the world map of the window "Cold War": from every dial to the part of the world it stands for, and the
bomber tracks of both superpowers, which light up when a crisis comes close to war.

    python3 tools/world_board/tracks.py [folder for a preview]

Writes gfx/interface/cwp_ui/world/leads.dds and tracks_west_1..3.dds, tracks_east_1..3.dds: white, the .gui file gives the
colour. The three pictures of a side show the same dots, each a third of a step further, so that lights run along the tracks
when the window shows them in turn. Positions are pixels on the board of 1160 x 512, taken from cwp_ui_world_sites."""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import build

FINE = 4                    # drawn larger, then averaged
STEP = 13.5                 # from dot to dot
# middle of a dial (gui/cwp_coldwar_board.gui), and the place it is about
LEADS = [((512, 120), (604, 124)), ((1096, 164), (1030, 172)), ((860, 316), (832, 262)), ((1032, 232), (926, 240)),
         ((780, 282), (736, 226)), ((572, 320), (628, 300)), ((288, 348), (392, 336))]
DIAL = 34
# start, bend, target. Tracks that leave the board on one side come back on the other
WEST = [((256, 156), (470, -96), (701, 95)), ((357, 140), (520, -60), (716, 62)), ((576, 116), (636, 58), (701, 95)),
        ((667, 156), (716, 128), (775, 108)), ((85, 46), (40, 44), (-30, 74)), ((1245, 46), (1120, 60), (1012, 138)),
        ((1030, 175), (1010, 128), (930, 112))]
EAST = [((709, 61), (560, -34), (451, 13)), ((751, 78), (520, -150), (332, 167)), ((672, 121), (630, 142), (576, 116)),
        ((880, 88), (700, -200), (256, 156)), ((1100, 84), (1190, 40), (1290, 118)), ((-60, 84), (30, 60), (190, 132)),
        ((990, 118), (1030, 128), (1030, 175))]


def curve(start, bend, end, pieces=400):
    t = np.linspace(0, 1, pieces)[:, None]
    return (1 - t) ** 2 * np.array(start, float) + 2 * t * (1 - t) * np.array(bend, float) + t ** 2 * np.array(end, float)


class Sheet:
    def __init__(self):
        self.picture = Image.new("L", (build.BOARD_W * FINE, build.BOARD_H * FINE), 0)
        self.draw = ImageDraw.Draw(self.picture)

    def dot(self, x, y, radius, value):
        self.draw.ellipse([(x - radius) * FINE, (y - radius) * FINE, (x + radius) * FINE, (y + radius) * FINE], fill=value)

    def line(self, points, width, value):
        self.draw.line([(x * FINE, y * FINE) for x, y in points], fill=value, width=round(width * FINE), joint="curve")

    def ring(self, x, y, radius, width, value):
        self.draw.ellipse([(x - radius) * FINE, (y - radius) * FINE, (x + radius) * FINE, (y + radius) * FINE],
                          outline=value, width=round(width * FINE))

    def small(self):
        """Opacity, 0 to 255, at the size of the board."""
        full = np.asarray(self.picture, np.float32)
        return np.floor(full.reshape(build.BOARD_H, FINE, build.BOARD_W, FINE).mean((1, 3)) + 0.5).astype(np.uint8)


def leads():
    sheet = Sheet()
    for (x0, y0), (x1, y1) in LEADS:
        length = math.hypot(x1 - x0, y1 - y0)
        dx, dy = (x1 - x0) / length, (y1 - y0) / length
        sheet.line([(x0 + dx * DIAL, y0 + dy * DIAL), (x1, y1)], 1.2, 190)
        sheet.dot(x1, y1, 2.6, 255)
    return sheet.small()


def tracks(routes, phase):
    """`phase`: 0 to 1, how far the lights have run from one dot to the next."""
    sheet = Sheet()
    for start, bend, end in routes:
        points = curve(start, bend, end)
        sheet.line(points, 0.9, 70)
        way = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(points, axis=0).T))])
        for at in np.arange(phase * STEP, way[-1] - 5, STEP):
            x, y = (np.interp(at, way, points[:, axis]) for axis in (0, 1))
            sheet.dot(x, y, 1.9, 255)
        x, y = end
        sheet.ring(x, y, 5.5, 1.3, 255)
        sheet.dot(x, y, 1.6, 255)
    return sheet.small()


def main():
    pictures = {"leads": leads()}
    for side, routes in (("west", WEST), ("east", EAST)):
        for number in range(3):
            pictures[f"tracks_{side}_{number + 1}"] = tracks(routes, number / 3)
    for name, alpha in pictures.items():
        build.write_texture(build.TEXTURES / f"{name}.dds", alpha, (1.0, 1.0, 1.0), True)
    print(f"{len(pictures)} pictures in {build.TEXTURES}")
    if len(sys.argv) > 1:
        board = np.zeros((build.BOARD_H, build.BOARD_W, 3), np.float32) + 0.1
        for name, tint in (("leads", (1, 1, 1)), ("tracks_west_1", (0.31, 0.64, 0.85)), ("tracks_east_1", (0.9, 0.22, 0.18))):
            board += (np.array(tint) - board) * (pictures[name][..., None] / 255.0)
        Image.fromarray((board * 255).astype(np.uint8)).save(Path(sys.argv[1]) / "tracks.png")


if __name__ == "__main__":
    main()
