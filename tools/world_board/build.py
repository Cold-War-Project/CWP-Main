#!/usr/bin/env python3
"""Draws the Big Board: the world map of the mod's own screens, as textures and .gui types.

Everything comes from map_data (the same provinces the game itself uses), so the board always agrees
with the real map. README.md in this folder says what is written where and how to change it.

    python3 tools/world_board/build.py                      rebuild from the tables in this folder
    python3 tools/world_board/build.py --vanilla <folder>   read the strategic regions again as well
"""
import argparse
import csv
import re
import struct
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage, sparse

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
TEXTURES = REPO / "gfx/interface/cwp_ui/world"
TEXTURE_PATH = "gfx/interface/cwp_ui/world"         # the same folder as .gui files name it
Image.MAX_IMAGE_PIXELS = None                       # provinces.png is larger than Pillow's safety limit

# Three resolutions: the board in screen pixels, textures at twice that, everything worked out at four times.
# To save space, the quiet layers and shapes wider than LARGE have textures at screen size: their outlines lie
# under the coast line, which is always drawn at double size.
BOARD_W, BOARD_H = 1160, 512
TEX = 2
WORK = 4
LARGE = 200

# How the raw coast becomes a drawn one (work pixels).
SMOOTH = 1.9                # blur before shapes are cut out: rounds off province corners and closes tiny fjords
SPECK = 26                  # land smaller than this many pixels is dropped
POND = 24 * WORK ** 2       # inland water smaller than this many pixels is filled: its coast line would be a blot
DOT_RADIUS = 3.3            # an island group that would vanish gets dots of this size
SMALL_STATE = 5 * WORK      # a state narrower and lower than this gets a dot as wide as this added to its shape
SMALL_ISLAND = 12 * WORK ** 2   # an island smaller than this shines beyond its coast line, which would hide it
LAMPS = 29                  # distance of the lamps behind the board (screen pixels): two in every field of the grid
SPOT = 44                   # size of the round place to click (screen pixels)
SITE = 44, 64               # box around the middle of a state, for marks that script switches on
SITE_EDGE = 13               # a mark of 26 x 26 stays on the board
SPOT_GAP = 40               # wanted distance between two of them

# Colours, 0 to 1 as in .gui files. Every layer on the sea is one colour with varying opacity: block compression
# keeps opacity smooth, while dark shades of colour would turn into visible steps.
SEA_DARK, SEA_LIGHT = (0.030, 0.043, 0.052), (0.055, 0.078, 0.093)
LAND = (0.205, 0.248, 0.255)   # clearly lighter than the sea: unlit land must not look like a hole
COAST = (0.62, 0.72, 0.74)
BORDER = (0.50, 0.60, 0.62)
GRID = (0.35, 0.45, 0.47)
WHITE = (1, 1, 1)
WEST, EAST = (0.31, 0.64, 0.85), (0.90, 0.22, 0.18)
NEUTRAL, CONTESTED = (0.91, 0.95, 0.93), (1.00, 0.69, 0.18)
# What the global variable of a state can say (1, 2, 3), with the name of its colour template and the meaning.
CAMPS = (("west", WEST, "West"), ("east", EAST, "East"), ("contested", CONTESTED, "not aligned, courted by both"))
CAMP_OPACITY = 0.70

AREAS = {
    "me": "Middle East and North Africa", "se": "Southeast Asia", "la": "Latin America",
    "af": "Africa south of the Sahara", "eu": "Europe without the Soviet Union", "ea": "East Asia",
    "sa": "South Asia", "na": "United States and Canada", "su": "Soviet Union", "oc": "Australia and Oceania",
}


# ---------------------------------------------------------------- reading the map

def script_blocks(path, prefix):
    """Top level `name = { ... }` blocks of a game script file whose name starts with the prefix."""
    text = re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))
    return re.findall(rf"^({prefix}\w+)\s*=\s*\{{(.*?)^\}}", text, re.S | re.M)


def read_state_regions(map_data):
    """All land state regions: {key: (number, [province colours])}."""
    states = {}
    for path in sorted((map_data / "state_regions").glob("*.txt")):
        if path.name == "99_seas.txt":
            continue
        for key, body in script_blocks(path, "STATE_"):
            number = int(re.search(r"\bid\s*=\s*(\d+)", body)[1])
            provinces = re.search(r"\bprovinces\s*=\s*\{([^}]*)\}", body)[1]
            states[key] = (number, [int(p, 16) for p in re.findall(r"x([0-9A-Fa-f]{6})", provinces)])
    return states


def read_lakes(map_data):
    text = re.sub(r"#.*", "", (map_data / "default.map").read_text(encoding="utf-8-sig"))
    return [int(p, 16) for p in re.findall(r"x([0-9A-Fa-f]{6})", re.search(r"lakes\s*=\s*\{([^}]*)\}", text)[1])]


def read_strategic_regions(vanilla, land_states):
    """{region: [states]} from the vanilla folder, where a file of the mod replaces the one of the same name."""
    files = {p.name: p for p in sorted((vanilla / "common/strategic_regions").glob("*.txt"))}
    files.update({p.name: p for p in sorted((REPO / "common/strategic_regions").glob("*.txt"))})
    regions = {}
    for path in files.values():
        for region, body in script_blocks(path, "region_"):
            states = re.findall(r"STATE_\w+", re.search(r"\bstates\s*=\s*\{([^}]*)\}", body)[1])
            if states[0] in land_states:
                regions[region] = states
    return regions


def state_picture(map_data, states):
    """The province map as numbers: 0 for water, otherwise the position of the state in the list plus one."""
    lookup = np.zeros(1 << 24, np.uint16)
    for index, (_, provinces) in enumerate(states.values(), 1):
        lookup[provinces] = index
    lookup[read_lakes(map_data)] = 0
    rgb = np.asarray(Image.open(map_data / "provinces.png").convert("RGB")).astype(np.uint32)
    return lookup[(rgb[..., 0] << 16) | (rgb[..., 1] << 8) | rgb[..., 2]]


# ---------------------------------------------------------------- from provinces to clean shapes

def area_weights(size_in, size_out):
    """Matrix that averages size_in samples into size_out cells, each sample weighted by its overlap."""
    step = size_in / size_out
    low = np.arange(size_out) * step
    rows, cols, weights = [], [], []
    for k in range(int(np.ceil(step)) + 1):
        col = np.floor(low).astype(int) + k
        overlap = np.minimum(low + step, col + 1) - np.maximum(low, col)
        keep = (overlap > 1e-9) & (col < size_in)
        rows.append(np.flatnonzero(keep))
        cols.append(col[keep])
        weights.append(overlap[keep] / step)
    shape = (size_out, size_in)
    return sparse.csr_matrix((np.concatenate(weights), (np.concatenate(rows), np.concatenate(cols))), shape, np.float32)


def small_parts(mask, limit, connectivity):
    """The connected parts of a mask that have fewer pixels than the limit."""
    _, part, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=connectivity)
    small = stats[:, cv2.CC_STAT_AREA] < limit
    small[0] = False
    return small[part]


def clean_states(picture, count):
    """The state picture at work resolution with smooth outlines.

    Every state is averaged down and blurred on its own; a pixel goes to the state that covers most of it. So
    neighbours share one smooth line, and shapes, borders and coast all come from the same picture.
    """
    height, width = BOARD_H * WORK, BOARD_W * WORK
    rows, cols = area_weights(picture.shape[0], height), area_weights(picture.shape[1], width)
    step_y, step_x = picture.shape[0] / height, picture.shape[1] / width
    margin = int(4 * SMOOTH)
    best = np.zeros((height, width), np.float32)
    total = np.zeros((height, width), np.float32)
    clean = np.zeros((height, width), np.uint16)
    boxes = ndimage.find_objects(picture, count)
    for index, box in enumerate(boxes, 1):
        y0, y1 = max(0, int(box[0].start / step_y) - margin), min(height, int(box[0].stop / step_y) + margin)
        x0, x1 = max(0, int(box[1].start / step_x) - margin), min(width, int(box[1].stop / step_x) + margin)
        mask = (picture[box] == index).astype(np.float32)
        cover = cols[x0:x1, box[1]] @ (rows[y0:y1, box[0]] @ mask).T
        cover = cv2.GaussianBlur(cover.T, (0, 0), SMOOTH, borderType=cv2.BORDER_REPLICATE)
        here = np.s_[y0:y1, x0:x1]
        total[here] += cover
        wins = cover > best[here]
        best[here][wins] = cover[wins]
        clean[here][wins] = index

    land = total >= 0.5
    land &= ~small_parts(land, SPECK, 8)
    land |= small_parts(~land, POND, 4)
    unnamed = land & (clean == 0)           # the middle of a filled lake: take the nearest state
    if unnamed.any():
        nearest = ndimage.distance_transform_edt(clean == 0, return_distances=False, return_indices=True)
        clean[unnamed] = clean[tuple(nearest[:, unnamed])]
    clean[~land] = 0

    # Island groups too small to survive (Hawaii, Malta, the Azores) are marked by a dot per larger island.
    pixels = np.bincount(clean.ravel(), minlength=count + 1)
    for index in np.flatnonzero(pixels[1:] < np.pi * DOT_RADIUS ** 2) + 1:
        box = boxes[index - 1]
        _, _, stats, middle = cv2.connectedComponentsWithStats((picture[box] == index).astype(np.uint8), connectivity=8)
        size = stats[1:, cv2.CC_STAT_AREA]
        for island in np.argsort(-size)[:6]:
            if size[island] >= size.max() / 5:
                x = (middle[island + 1][0] + box[1].start + 0.5) / step_x
                y = (middle[island + 1][1] + box[0].start + 0.5) / step_y
                draw_dot(clean, x, y, DOT_RADIUS, int(index))
    return clean


def lit_states(clean):
    """The clean picture as the shapes need it: what shines when a state is lit.

    Small islands are hidden by their own coast line, so they shine a little beyond it. And Alaska has a speck
    beyond the date line, at the other edge of the board: it stays dark, because it would stretch the box of Alaska
    over the whole board. (Eastern Siberia and the Pacific really lie on both sides.)
    """
    disc = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3 * WORK + 1, 3 * WORK + 1))
    islands = np.where(small_parts(clean > 0, SMALL_ISLAND, 8), clean, 0)
    lit = np.where(clean > 0, clean, cv2.dilate(islands, disc))
    for index, box in enumerate(ndimage.find_objects(lit), 1):
        if box[1].stop - box[1].start > lit.shape[1] // 2:
            columns = (lit == index).sum(0)
            middle = np.average(np.arange(len(columns)), weights=columns)
            far = np.abs(np.arange(len(columns)) - middle) > len(columns) / 2
            if columns[far].sum() < columns.sum() / 100:
                lit[(lit == index) & far] = 0
    return lit


def draw_dot(picture, x, y, radius, value):
    y0, y1 = max(0, int(y - radius) - 1), int(y + radius) + 2
    x0, x1 = max(0, int(x - radius) - 1), int(x + radius) + 2
    part = picture[y0:y1, x0:x1]
    yy, xx = np.mgrid[y0:y0 + part.shape[0], x0:x0 + part.shape[1]]
    part[(xx + 0.5 - x) ** 2 + (yy + 0.5 - y) ** 2 <= radius ** 2] = value


# ---------------------------------------------------------------- shapes

def distance_inside(mask):
    """Distance from the outline in screen pixels, for the pixels inside the mask. The edge of the map is no outline.
    Rounded, because the last digits differ from run to run, which would move a middle between two equal places."""
    distance = cv2.distanceTransform(mask.astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    return np.round(np.maximum(distance - 0.5, 0) / WORK, 3)


def shrink(alpha, density=TEX):
    """From work resolution to texture pixels (density of them per screen pixel), 0..1 to 0..255."""
    height, width = alpha.shape
    size = width * density // WORK, height * density // WORK
    return np.floor(cv2.resize(alpha.astype(np.float32), size, interpolation=cv2.INTER_AREA) * 255 + 0.5).astype(np.uint8)


def lamp_light():
    """The light of the lamps behind the board for every work pixel, 1 in front of a lamp and less between them."""
    def wave(size):
        return 0.5 + 0.5 * np.cos(2 * np.pi * ((np.arange(size * WORK) + 0.5) / WORK - size / 2 - LAMPS / 2) / LAMPS)
    return (0.87 + 0.13 * np.outer(wave(BOARD_H), wave(BOARD_W))).astype(np.float32)


def box_of(mask):
    """The box of a mask on the board: x, y, width, height in screen pixels. It is one pixel wider on every side, so
    that soft edges fit, and as long as the texture needs: compressed ones have sizes that divide by four."""
    sides = []
    for used, limit in ((mask.any(0), BOARD_W), (mask.any(1), BOARD_H)):
        places = np.flatnonzero(used)
        sides.append((max(0, places[0] // WORK - 1), min(limit, places[-1] // WORK + 2), limit))
    step = 4 // (1 if sides[0][1] - sides[0][0] > LARGE else TEX)
    lengths = [-(-(high - low) // step) * step for low, high, _ in sides]
    x, y = (min(low, limit - length) for (low, _, limit), length in zip(sides, lengths))
    return int(x), int(y), int(lengths[0]), int(lengths[1])


def density_of(box):
    """Texture pixels per screen pixel."""
    return 1 if box[2] > LARGE else TEX


def inside_box(picture, box):
    x, y, width, height = (value * WORK for value in box)
    return picture[y:y + height, x:x + width]


def lit_shape(mask, light, density):
    """Opacity of a region: full at the outline and less inside, so that a tinted shape looks like lit glass."""
    edge = np.exp(-distance_inside(mask) / 2.6)
    return shrink(np.where(mask, edge + (1 - edge) * 0.86 * light, 0), density)


def seamed_shape(mask, light, density):
    """Opacity of a state: a darker seam along the outline keeps neighbours of the same colour apart."""
    inner = np.clip((distance_inside(mask) - 0.55) / 0.4, 0, 1)
    return shrink(np.where(mask, 0.55 + inner * (light - 0.55), 0), density)


# ---------------------------------------------------------------- middles

def main_land(mask, clean):
    """Distance from the outline, one value per screen pixel, within the land mass that holds most states of a shape:
    Scandinavia rather than Greenland, Borneo rather than New Guinea. The larger one wins if two hold as many."""
    count, part, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    middle = np.s_[WORK // 2::WORK, WORK // 2::WORK]
    inside = mask[middle]
    pairs = np.unique(part[middle][inside].astype(np.int64) * 10000 + clean[middle][inside])
    states = np.bincount(pairs // 10000, minlength=count)
    best = max(range(1, count), key=lambda number: (states[number], stats[number, cv2.CC_STAT_AREA]))
    return distance_inside(part == best)[middle]


def place_spots(masks, clean):
    """The middle of every shape: near the centre of its main land mass, but as deep inside that a spot fits, and
    moved as little as needed to keep SPOT_GAP between two. Returns {name: (x, y)} and the pairs that are still closer."""
    places, home, spots = {}, {}, {}
    for name, mask in masks.items():
        depth = main_land(mask, clean)
        centre = np.argwhere(depth > 0).mean(0)[::-1]
        half = SPOT // 2
        depth[:half] = depth[-half:] = depth[:, :half] = depth[:, -half:] = 0       # a spot must not leave the board
        deep = np.argwhere(depth >= min(half, 0.8 * depth.max()))[:, ::-1]
        home[name] = spots[name] = deep[np.argmin(np.hypot(*(deep - centre).T))]
        places[name] = np.argwhere(depth >= min(8, 0.5 * depth.max()))[:, ::-1]
    # One spot at a time goes to its best place while the others stand still; after a few rounds nothing moves.
    for _ in range(30):
        for name, points in places.items():
            others = np.array([spot for other, spot in spots.items() if other != name])
            too_close = np.maximum(SPOT_GAP - np.hypot(*(points[:, None] - others).transpose(2, 0, 1)), 0)
            cost = np.hypot(*(points - home[name]).T) ** 2 + 1000 * (too_close ** 2).sum(1)
            spots[name] = points[np.argmin(cost)]
    spots = {name: (int(x), int(y)) for name, (x, y) in spots.items()}
    names = sorted(spots)
    pairs = [(a, b, float(np.hypot(*np.subtract(spots[a], spots[b])))) for i, a in enumerate(names) for b in names[i + 1:]]
    return spots, [pair for pair in pairs if pair[2] < SPOT_GAP]


# ---------------------------------------------------------------- layers of the board

def sea_layer():
    """The sea with a very soft pool of light in the middle of the wall. A quarter of the usual texture size is
    enough for that; a trace of noise keeps the few dark shades from showing as rings."""
    height, width = BOARD_H // 2, BOARD_W // 2
    y, x = (np.mgrid[0:height, 0:width] + 0.5) / np.array([height, width])[:, None, None] - 0.5
    pool = np.exp(-((x / 0.36) ** 2 + (y / 0.42) ** 2))[..., None]
    colour = SEA_DARK + np.subtract(SEA_LIGHT, SEA_DARK) * pool
    noise = np.random.default_rng(1).uniform(0, 1, (height, width, 1))
    return np.floor(colour * 255 + noise).astype(np.uint8)


def land_layer(land):
    """Land is quiet, and a little lighter towards the coast, as if light came round the edge."""
    return shrink(np.where(land, 0.70 + 0.30 * np.exp(-distance_inside(land) / 5.0), 0), 1)


def coast_layer(land):
    """A thin line on the coast with a faint glow on both sides."""
    distance = np.where(land, distance_inside(land), distance_inside(~land))
    line = np.clip((1.25 / 2 - distance) * WORK + 0.5, 0, 1)
    glow = 0.30 * np.clip(1 - distance / 4, 0, 1) ** 2.2
    return shrink(np.maximum(line, glow))


def border_layer(regions):
    """Dotted lines between strategic regions. Each line is walked once, from the side of the lower number."""
    canvas = np.zeros(regions.shape, np.uint8)
    highest = cv2.dilate(regions, np.ones((3, 3), np.uint8))
    for number in range(1, regions.max() + 1):
        outlines, _ = cv2.findContours((regions == number).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        for outline in outlines:
            points = outline[:, 0]
            shared = highest[points[:, 1], points[:, 0]] > number
            if not shared.any():
                continue
            if not shared.all():            # start outside a shared stretch, so that none is cut in two
                start = np.argmin(shared)
                points, shared = np.roll(points, -start, 0), np.roll(shared, -start)
            stretch, _ = ndimage.label(shared)
            for part in range(1, stretch.max() + 1):
                dot_line(canvas, points[stretch == part].astype(np.float32))
    return shrink(canvas / 255.0 * 0.75, 1)


def dot_line(canvas, points, every=3.0, radius=0.55):
    """Dots of the same size and distance (screen pixels) along a line of work pixels."""
    if len(points) < 2 * WORK:
        return
    points = ndimage.uniform_filter1d(points, 9, axis=0, mode="nearest")
    length = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(points, axis=0).T))])
    stops = np.arange(every * WORK / 2, length[-1], every * WORK)
    for x, y in zip(np.interp(stops, length, points[:, 0]), np.interp(stops, length, points[:, 1])):
        cv2.circle(canvas, (round(x * 16), round(y * 16)), round(radius * WORK * 16), 255, -1, cv2.LINE_AA, 4)


def grid_layer():
    """Straight lines like degrees on a chart, counted from the middle; every fourth is stronger, crossings are marked."""
    alpha = np.zeros((BOARD_H, BOARD_W))
    rows, columns = ([(size // 2 + 58 * k, 0.17 if k % 4 == 0 else 0.10) for k in range(-(size // 116), size // 116 + 1)
                      if size // 2 + 58 * k < size] for size in (BOARD_H, BOARD_W))
    for y, strength in rows:
        alpha[y] = strength
    for x, strength in columns:
        alpha[:, x] = np.maximum(alpha[:, x], strength)
    for y, _ in rows:
        for x, _ in columns:
            alpha[y, max(0, x - 3):x + 4] = alpha[max(0, y - 3):y + 4, x] = 0.34
    return np.floor(alpha * 255 + 0.5).astype(np.uint8)


# ---------------------------------------------------------------- DDS files

def blocks(pixels):
    """A picture cut into 4 x 4 blocks, one row of 16 values each; the edge is repeated to fill the last block."""
    height, width = pixels.shape
    pixels = np.pad(pixels, ((0, -height % 4), (0, -width % 4)), mode="edge")
    height, width = pixels.shape
    return pixels.reshape(height // 4, 4, width // 4, 4).swapaxes(1, 2).reshape(-1, 16)


def pack(codes, bits):
    """16 small codes per block as one little endian number per block."""
    return (codes.astype(np.uint64) << (np.arange(16, dtype=np.uint64) * bits)).sum(1, dtype=np.uint64)


def rgb565(colour):
    return (round(colour[0] * 31) << 11) | (round(colour[1] * 63) << 5) | round(colour[2] * 31)


def encode_dxt5(alpha, colour):
    """One mipmap of a one-coloured DXT5 texture.

    A block of DXT5 stores two opacities and picks from steps between them. There are two ways to do that: eight
    steps, or six steps plus the exact values 0 and 255, which suits edges. Each block takes the better one.
    """
    pixels = blocks(alpha).astype(np.int16)
    high, low = pixels.max(1), pixels.min(1)
    middle = (pixels > 0) & (pixels < 255)
    low6 = np.where(middle, pixels, 255).min(1)
    high6 = np.maximum(np.where(middle, pixels, 0).max(1), low6)
    steps8 = [high, low] + [((7 - i) * high + i * low + 3) // 7 for i in range(1, 7)]
    steps6 = [low6, high6] + [((5 - i) * low6 + i * high6 + 2) // 5 for i in range(1, 5)] + [0 * low, 0 * low + 255]
    error8 = np.abs(pixels[:, :, None] - np.stack(steps8, 1)[:, None])
    error6 = np.abs(pixels[:, :, None] - np.stack(steps6, 1)[:, None])
    # The order of the two stored values tells the graphics card which way was used: high > low means eight steps.
    use8 = (high > low) & ((error8.min(2) ** 2).sum(1) <= (error6.min(2) ** 2).sum(1))
    codes = np.where(use8[:, None], error8.argmin(2), error6.argmin(2))
    out = np.zeros(len(pixels), np.dtype([("ends", "u1", 2), ("codes", "u1", 6), ("colour", "<u2", 2), ("pick", "<u4")]))
    out["ends"][:, 0] = np.where(use8, high, low6)
    out["ends"][:, 1] = np.where(use8, low, high6)
    out["codes"] = pack(codes, 3).astype("<u8").view(np.uint8).reshape(-1, 8)[:, :6]
    out["colour"] = rgb565(colour)
    return out.tobytes()


def write_dds(path, width, height, levels, compressed=True):
    """A DDS file: header, then the mipmaps from large to small. DXT5, or plain 32 bit pixels."""
    flags = 0x1007 | (0x80000 if compressed else 0x8) | (0x20000 if len(levels) > 1 else 0)
    pitch = len(levels[0]) if compressed else width * 4
    pixels = ((4, b"DXT5", 0, 0, 0, 0, 0) if compressed
              else (0x41, bytes(4), 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000))
    caps = 0x1000 | (0x400008 if len(levels) > 1 else 0)
    header = struct.pack("<4s7I44x2I4s5I5I", b"DDS ", 124, flags, height, width, pitch, 0, len(levels),
                         32, *pixels, caps, 0, 0, 0, 0)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(header + b"".join(levels))


def write_texture(path, alpha, colour, mipmaps):
    """Fine lines need mipmaps, or they flicker when the interface is scaled down. Shapes do without, to save space."""
    height, width = alpha.shape
    levels = [encode_dxt5(alpha, colour)]
    while mipmaps and max(alpha.shape) > 1:
        size = max(1, alpha.shape[1] // 2), max(1, alpha.shape[0] // 2)
        alpha = cv2.resize(alpha, size, interpolation=cv2.INTER_AREA).reshape(size[1], size[0])
        levels.append(encode_dxt5(alpha, colour))
    write_dds(path, width, height, levels)


# ---------------------------------------------------------------- tables

def read_table(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file, delimiter="\t"))


def write_table(path, columns, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, delimiter="\t", lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(rows)


def read_areas(states, region_of):
    """{state: area} from areas.tsv, which is edited by hand. A state the table does not know yet (a new one after a
    game update) goes to the area of most states of its strategic region, and the table is written again with it."""
    path = HERE / "areas.tsv"
    areas = {row["state"]: row["area"] for row in read_table(path) if row["state"] in states}
    unknown = {area for area in areas.values() if area not in AREAS}
    if unknown:
        raise SystemExit(f"areas.tsv names areas that do not exist: {sorted(unknown)}")
    for state in states:
        if state not in areas:
            neighbours = [areas[s] for s in areas if region_of[s] == region_of[state]]
            areas[state] = max(set(neighbours), key=neighbours.count)
            print(f"{state} is new: put into area {areas[state]}, please check areas.tsv")
    write_table(path, ["state", "area", "region"], [(s, areas[s], region_of[s]) for s in states])
    return areas


# ---------------------------------------------------------------- .gui files

GUI_HEADER = """# Generated by tools/world_board/build.py from map_data. Do not edit: change the generator and run
#     python3 tools/world_board/build.py
"""


def write_gui(name, text):
    """The game wants a byte order mark and the mod uses plain line feeds."""
    (REPO / "gui" / name).write_bytes(b"\xef\xbb\xbf" + (GUI_HEADER + text).encode("utf-8"))


def colour(rgb, alpha):
    return "{ " + " ".join(f"{value:.2f}" for value in (*rgb, alpha)) + " }"


def shape_type(name, box, texture):
    return (f"\ttype cwp_ui_world_{name} = cwp_ui_world_shape {{ position = {{ {box[0]} {box[1]} }} "
            f"size = {{ {box[2]} {box[3]} }} texture = \"{TEXTURE_PATH}/{texture}.dds\" }}\n")


def types_gui(shapes, spots):
    """The board, the base types, and one shape and one spot per region and area."""
    def layer(name):
        return ("\t\ticon = {\n\t\t\tsize = { 100% 100% }\n"
                f"\t\t\ttexture = \"{TEXTURE_PATH}/{name}.dds\"\n\t\t\talwaystransparent = yes\n\t\t}}\n")

    text = f"""#
# The Big Board: a world map of {BOARD_W} x {BOARD_H}. All positions are screen pixels on it.
#     cwp_ui_world                    the empty board. "world_areas": lit shapes, under the coast lines.
#                                     "world_marks": marks, spots and texts, on top
#     cwp_ui_world_region_<x>         a strategic region, at its place. "shape_color", "shape_visible"
#     cwp_ui_world_area_<a>           a group of regions ({', '.join(AREAS)}), the same way
#     cwp_ui_world_spot_region_<x>    a place to click in the middle of it, {SPOT} x {SPOT}. "spot_mark": what is seen,
#     cwp_ui_world_spot_area_<a>      "spot_on": the `visible` of the ring around it while chosen, "spot_visible",
#                                     "spot_click", "spot_tooltip"
# One shape per state: cwp_ui_world_camps.gui.
#
# When a window with the board opens, the board is switched on: the colors light up first, then the marks.

template cwp_ui_world_colors_on {{
	state = {{
		name = _show
		next = cwp_ui_world_lit
		duration = 0
		alpha = 0
	}}
	state = {{
		name = cwp_ui_world_lit
		delay = 0.15
		duration = 0.5
		alpha = 1
		using = Animation_Curve_Default
	}}
}}
template cwp_ui_world_marks_on {{
	state = {{
		name = _show
		next = cwp_ui_world_lit
		duration = 0
		alpha = 0
	}}
	state = {{
		name = cwp_ui_world_lit
		delay = 0.55
		duration = 0.4
		alpha = 1
		using = Animation_Curve_Default
	}}
}}

types cwp_ui_world_types {{

	type cwp_ui_world = widget {{
		size = {{ {BOARD_W} {BOARD_H} }}
		scissor = yes

{layer("sea")}{layer("land")}
		widget = {{
			size = {{ 100% 100% }}
			using = cwp_ui_world_colors_on
			block "world_areas" {{}}
		}}

{layer("borders")}{layer("coast")}{layer("grid")}
		widget = {{
			size = {{ 100% 100% }}
			using = cwp_ui_world_marks_on
			block "world_marks" {{}}
		}}
	}}

	# Shapes never catch the mouse, because their boxes overlap: clicks and tooltips belong to the spots.
	type cwp_ui_world_shape = icon {{
		alwaystransparent = yes
		block "shape_visible" {{}}
		block "shape_color" {{ color = {colour(NEUTRAL, 0.35)} }}
	}}

	# The spot is the button itself, so that a tooltip can simply be set on it
	type cwp_ui_world_spot = button {{
		using = glow_button
		size = {{ {SPOT} {SPOT} }}
		block "spot_visible" {{}}
		block "spot_click" {{}}
		block "spot_tooltip" {{}}

		icon = {{
			size = {{ 100% 100% }}
			alwaystransparent = yes
			texture = "gfx/interface/cwp_ui/world/chosen.dds"
			block "spot_on" {{ visible = no }}
		}}
		block "spot_mark" {{}}
	}}
"""
    for kind, title in (("region", "Strategic regions"), ("area", "Areas")):
        text += f"\n\t# {title}\n"
        for name, box in shapes[kind].items():
            text += shape_type(name, box, f"{kind}/{name.removeprefix('area_')}")
        for name, (x, y) in spots[kind].items():
            text += (f"\ttype cwp_ui_world_spot_{name} = cwp_ui_world_spot "
                     f"{{ position = {{ {x - SPOT // 2} {y - SPOT // 2} }} }}\n")
    return text + "}\n"


def camps_gui(states, shapes):
    """One shape type per state, and the layer that colours all of them by their owners.

    Every state is there once per camp, each with a fixed colour and a strength that script has stored on the owner. A
    single icon that works out its colour would need data functions that return our colours, and the game only has them
    for its own. The widget around them asks once who owns the state. A state that is being fought over flashes white,
    and so does every state of a country with the variable cwp_wb_alert.
    """
    text = """#
# cwp_ui_world_camps lights every state in the colours of its owner's camp. It goes into the block "world_areas" of
# cwp_ui_world. Script sets three variables on a country, how brightly its land is lit, 0 to 1:
#     """ + ", ".join(f"cwp_wb_{camp} = {title}" for camp, _, title in CAMPS) + """. Not set = unlit.
# A state region that is divided shows the owner of its largest part. White flashes: a state under occupation, and all
# land of a country with the variable cwp_wb_alert.
# To light the land by other variables, override "camp_west", "camp_east", "camp_contested" (visible and alpha, the owner
# is the Country) and "camp_west_color" ... (color).
# cwp_ui_world_state_<x> can also be used on its own, like the regions in cwp_ui_world_types.gui.

"""
    for camp, rgb, _ in CAMPS:
        text += (f"template cwp_ui_world_camp_{camp} {{\n"
                 f"\tvisible = \"[Country.MakeScope.Var('cwp_wb_{camp}').IsSet]\"\n"
                 f"\talpha = \"[FixedPointToFloat(Country.MakeScope.Var('cwp_wb_{camp}').GetValue)]\"\n}}\n"
                 f"template cwp_ui_world_camp_{camp}_color {{\n\tcolor = {colour(rgb, 1)}\n}}\n")
    text += "\ntypes cwp_ui_world_camps_types {\n\n"
    for state, box in shapes["state"].items():
        text += shape_type(state, box, f"state/{state}")
    text += f"""
	type cwp_ui_world_camps = widget {{
		size = {{ {BOARD_W} {BOARD_H} }}
		alwaystransparent = yes
		max_update_rate = 1

"""
    for state in states:
        shape = f"cwp_ui_world_{state.lower()}"
        text += ("\t\twidget = { size = { 100% 100% } alwaystransparent = yes "
                 f"datacontext = \"[GetStateRegion('{state}').GetLargestStateOwner]\" visible = \"[Country.IsValid]\"\n")
        for camp, _, _ in CAMPS:
            text += (f"\t\t\t{shape} = {{ block \"camp_{camp}\" {{ using = cwp_ui_world_camp_{camp} }} "
                     f"blockoverride \"shape_color\" {{ block \"camp_{camp}_color\" "
                     f"{{ using = cwp_ui_world_camp_{camp}_color }} }} }}\n")
        text += (f"\t\t\t{shape} = {{ datacontext = \"[GetStateRegion('{state}')]\" visible = \"[Or(StateRegion.GetLargestStateInRegion.HasOccupation, "
                 "Country.MakeScope.Var('cwp_wb_alert').IsSet)]\" "
                 "using = cwp_ui_blink }\n\t\t}\n")
    return text + "\t}\n}\n"


def sites_gui(middles):
    """One small widget over the middle of every state, all with the same content."""
    w, h = SITE
    text = f"""#
# cwp_ui_world_sites puts the same content over the middle of every state. It goes into the block "world_marks" of
# cwp_ui_world. "site": a widget of {w} x {h} whose middle, {{ {w // 2} {h // 2} }}, is the place on the map. The StateRegion is set as
# datacontext; what is inside asks with `visible` whether it has something to show there:
#     visible = "[StateRegion.MakeScope.Var('x').IsSet]"

types cwp_ui_world_sites_types {{

	type cwp_ui_world_sites = widget {{
		size = {{ {BOARD_W} {BOARD_H} }}
		max_update_rate = 1

"""
    for state, (x, y) in middles.items():
        # the board cuts off what lies beyond its edge
        x, y = min(max(x, SITE_EDGE), BOARD_W - SITE_EDGE), min(max(y, SITE_EDGE), BOARD_H - SITE_EDGE)
        text += (f"\t\twidget = {{ position = {{ {x - w // 2} {y - h // 2} }} size = {{ {w} {h} }} "
                 f"datacontext = \"[GetStateRegion('{state}')]\" visible = \"[StateRegion.GetLargestStateOwner.IsValid]\" "
                 "block \"site\" {} }\n")
    return text + "\t}\n}\n"


# ---------------------------------------------------------------- preview

def example_regions():
    """The colours of the first preview: the strategic regions as they might stand around 1960."""
    tints = {camp: (*rgb, CAMP_OPACITY) for camp, rgb, _ in CAMPS} | {"neutral": (*NEUTRAL, 0.22)}
    return {row["region"]: tints[row["camp"]] for row in read_table(HERE / "preview_1960.tsv")}


def example_states(states):
    """The colours of the second preview: the value that a state's global variable would have is its number modulo 4."""
    return {state.lower(): (*CAMPS[number % 4 - 1][1], CAMP_OPACITY) for state, (number, _) in states.items() if number % 4}


def enlarge(texture, width, height):
    """A texture at the size it has in the preview, blended like the graphics card does it."""
    return cv2.resize(texture, (width * TEX, height * TEX), interpolation=cv2.INTER_LINEAR)


def lay_over(picture, box, alpha, tint):
    """Draws one texture (opacity 0..255) in a colour with opacity into its box, as the game does."""
    x, y, width, height = box
    part = picture[y * TEX:(y + height) * TEX, x * TEX:(x + width) * TEX]
    part += (np.array(tint[:3], np.float32) - part) * (enlarge(alpha, width, height)[..., None] / 255 * tint[3])


def preview(path, sea, layers, shapes, pictures, tints):
    """The finished board, drawn from the pictures in memory. check.py draws the same from the files."""
    board = 0, 0, BOARD_W, BOARD_H
    picture = enlarge(sea, BOARD_W, BOARD_H).astype(np.float32) / 255
    lay_over(picture, board, layers["land"][0], (*LAND, 1))
    for name, tint in tints.items():
        lay_over(picture, shapes[name], pictures[name], tint)
    for name in ("borders", "coast", "grid"):
        lay_over(picture, board, layers[name][0], (*layers[name][1], 1))
    Image.fromarray(np.floor(picture * 255 + 0.5).astype(np.uint8)).save(path)


# ---------------------------------------------------------------- putting it together

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--vanilla", type=Path, help="folder with the game's own common/, to renew regions.tsv")
    parser.add_argument("--table", type=Path, help="also write boxes and middles of regions and areas to this file")
    parser.add_argument("--preview", type=Path, help="folder for two pictures of the finished board")
    options = parser.parse_args()

    states = read_state_regions(REPO / "map_data")
    if options.vanilla:
        regions = read_strategic_regions(options.vanilla, states)
        write_table(HERE / "regions.tsv", ["region", "states"], [(r, " ".join(s)) for r, s in sorted(regions.items())])
    regions = {row["region"]: row["states"].split() for row in read_table(HERE / "regions.tsv")}
    region_of = {state: region for region, members in regions.items() for state in members}
    if set(region_of) != set(states):
        raise SystemExit(f"regions.tsv is out of date, run again with --vanilla: {sorted(set(region_of) ^ set(states))}")
    areas = read_areas(states, region_of)

    clean = clean_states(state_picture(REPO / "map_data", states), len(states))
    land, lit, light = clean > 0, lit_states(clean), lamp_light()

    members = {
        "region": regions,
        "area": {f"area_{a}": {s for s in states if areas[s] == a} for a in AREAS},
    }
    shapes, spots, pictures = {}, {}, {}

    def add_shape(kind, name, mask, draw):
        box = shapes.setdefault(kind, {})[name] = box_of(mask)
        pictures.setdefault(kind, {})[name] = draw(inside_box(mask, box), inside_box(light, box), density_of(box))

    for kind, groups in members.items():
        choose = {name: np.array([False] + [state in group for state in states]) for name, group in groups.items()}
        for name in groups:
            add_shape(kind, name, choose[name][lit], lit_shape)
        spots[kind], crowded = place_spots({name: choose[name][clean] for name in groups}, clean)
        for first, second, distance in crowded:
            print(f"crowded: {first} and {second}, {distance:.1f} px")

    middles = {}            # of the states: the point deepest inside
    for index, (state, extent) in enumerate(zip(states, ndimage.find_objects(lit)), 1):
        mask = np.zeros_like(land)
        mask[extent] = lit[extent] == index
        box = box_of(mask)
        inside = distance_inside(inside_box(mask, box))
        y, x = np.unravel_index(np.argmax(inside), inside.shape)
        x, y = box[0] + (x + 0.5) / WORK, box[1] + (y + 0.5) / WORK
        middles[state] = int(x), int(y)
        if max(side.stop - side.start for side in extent) < SMALL_STATE:
            draw_dot(mask, x * WORK, y * WORK, SMALL_STATE / 2, True)
        add_shape("state", state.lower(), mask, seamed_shape)

    if options.table:
        write_table(options.table, ["kind", "key", "x", "y", "w", "h", "middle_x", "middle_y", "states"],
                    [(kind, name.removeprefix("area_"), *shapes[kind][name], *spots[kind][name], len(groups[name]))
                     for kind, groups in members.items() for name in groups])
    write_table(HERE / "states.tsv",
                ["state", "number", "x", "y", "w", "h", "middle_x", "middle_y", "region", "area"],
                [(state, number, *shapes["state"][state.lower()], *middles[state], region_of[state], areas[state])
                 for state, (number, _) in states.items()])
    write_gui("cwp_ui_world_types.gui", types_gui(shapes, spots))
    write_gui("cwp_ui_world_camps.gui", camps_gui(states, shapes))
    write_gui("cwp_ui_world_sites.gui", sites_gui(middles))

    number_of = {region: i for i, region in enumerate(sorted(regions), 1)}
    region_picture = np.array([0] + [number_of[region_of[s]] for s in states], np.uint8)[clean]
    layers = {"land": (land_layer(land), LAND), "borders": (border_layer(region_picture), BORDER),
              "coast": (coast_layer(land), COAST), "grid": (grid_layer(), GRID)}
    sea = sea_layer()
    opaque = np.dstack([sea[..., ::-1], np.full(sea.shape[:2], 255, np.uint8)])
    write_dds(TEXTURES / "sea.dds", sea.shape[1], sea.shape[0], [opaque.tobytes()], compressed=False)
    for name, (alpha, rgb) in layers.items():
        write_texture(TEXTURES / f"{name}.dds", alpha, rgb, mipmaps=name != "land")
    for kind, shapes_of_kind in pictures.items():
        for name, alpha in shapes_of_kind.items():
            write_texture(TEXTURES / kind / f"{name.removeprefix('area_')}.dds", alpha, WHITE, mipmaps=False)

    if options.preview:
        options.preview.mkdir(parents=True, exist_ok=True)
        for kind, tints in (("region", example_regions()), ("state", example_states(states))):
            preview(options.preview / f"board_{kind}.png", sea, layers, shapes[kind], pictures[kind], tints)


if __name__ == "__main__":
    main()
