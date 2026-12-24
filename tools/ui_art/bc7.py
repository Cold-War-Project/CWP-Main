#!/usr/bin/env python3
"""DDS files in BC7, one byte for each pixel: for the large pictures, where dds.py would write four times as much.

Every block uses mode 6 of the format: one line through the colours of its 4x4 pixels, opacity included, with 16 steps.
That is enough for renders and soft light, and shows no banding in dark pictures, unlike DXT. The game has pictures of
this kind itself. Width and height must be multiples of 4, or DirectX may refuse the picture. Needs numpy; the self test reads the file back with Pillow.

    python3 bc7.py file.dds [...]      prints size and mipmaps, and that Pillow can read the files
"""
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dds  # noqa: E402

STEPS = np.array([0, 4, 9, 13, 17, 21, 26, 30, 34, 38, 43, 47, 51, 55, 60, 64], np.float32) / 64
BC7_UNORM = 98


def lattice(ends, solid):
    """Endpoints as the format stores them: seven bits for each channel and one shared last bit. A solid block keeps
    the last bit set, or its opacity would be 254."""
    best, error = None, None
    for last in (0, 1):
        seven = np.clip(np.round((ends - last) / 2), 0, 127)
        value = seven * 2 + last
        wrong = ((value - ends) ** 2).sum(-1)
        if last == 0:
            wrong = np.where(solid, np.inf, wrong)
            best, error = value, wrong
        else:
            better = wrong < error
            best = np.where(better[:, None], value, best)
    return best


def nearest(pixels, first, second):
    """Step of every pixel between two ends, and the error of the block."""
    way = second - first
    length = np.maximum((way ** 2).sum(-1), 1e-6)
    t = ((pixels - first[:, None]) * way[:, None]).sum(-1) / length[:, None]
    index = np.abs(t[..., None] - STEPS).argmin(-1)
    shown = first[:, None] + way[:, None] * STEPS[index][..., None]
    return index, ((shown - pixels) ** 2).sum((-1, -2))


def blocks(level):
    """The 16 bytes of every 4x4 block of an HxWx4 picture, 0..1."""
    h, w = level.shape[:2]
    level = np.pad(level, ((0, -h % 4), (0, -w % 4), (0, 0)), mode='edge') * 255
    h, w = level.shape[:2]
    pixels = level.reshape(h // 4, 4, w // 4, 4, 4).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 4).astype(np.float32)
    solid = pixels[..., 3].min(-1) > 254.5
    middle = pixels.mean(1)
    around = pixels - middle[:, None]
    spread = np.einsum('nij,nik->njk', around, around)
    axis = np.ones((len(pixels), 4), np.float32) + spread.sum(-1) * 1e-3
    for _ in range(8):
        axis = np.einsum('njk,nk->nj', spread, axis) + 1e-6
        axis /= np.maximum(np.linalg.norm(axis, axis=-1, keepdims=True), 1e-9)
    t = np.einsum('nij,nj->ni', around, axis)
    first = np.clip(middle + axis * t.min(-1)[:, None], 0, 255)
    second = np.clip(middle + axis * t.max(-1)[:, None], 0, 255)
    a, b = lattice(first, solid), lattice(second, solid)
    index, error = nearest(pixels, a, b)
    # one better guess: the ends that fit the chosen steps best
    s = STEPS[index]
    aa, bb, ab = ((1 - s) ** 2).sum(-1), (s ** 2).sum(-1), (s * (1 - s)).sum(-1)
    pa, pb = np.einsum('ni,nij->nj', 1 - s, pixels), np.einsum('ni,nij->nj', s, pixels)
    det = aa * bb - ab * ab
    fits = np.abs(det) > 1e-4
    d = np.where(fits, det, 1)[:, None]
    a2 = lattice(np.clip((bb[:, None] * pa - ab[:, None] * pb) / d, 0, 255), solid)
    b2 = lattice(np.clip((aa[:, None] * pb - ab[:, None] * pa) / d, 0, 255), solid)
    index2, error2 = nearest(pixels, a2, b2)
    better = fits & (error2 < error)
    a, b = np.where(better[:, None], a2, a), np.where(better[:, None], b2, b)
    index = np.where(better[:, None], index2, index)
    # the first pixel's step has only three bits: turn the line round where it needs the fourth
    turned = index[:, 0] > 7
    a, b = np.where(turned[:, None], b, a), np.where(turned[:, None], a, b)
    index = np.where(turned[:, None], 15 - index, index).astype(np.uint64)

    a, b = a.astype(np.uint64), b.astype(np.uint64)
    low, high = np.full(len(a), 1 << 6, np.uint64), np.zeros(len(a), np.uint64)
    at = 7
    for channel in range(4):
        for end in (a, b):
            low |= (end[:, channel] >> np.uint64(1)) << np.uint64(at)
            at += 7
    low |= (a[:, 0] & np.uint64(1)) << np.uint64(63)
    high |= b[:, 0] & np.uint64(1)
    at = 1
    for pixel in range(16):
        high |= index[:, pixel] << np.uint64(at)
        at += 3 if pixel == 0 else 4
    return np.stack([low, high], -1).astype('<u8').tobytes()


def encode(img):
    img = dds.to_float(img)
    if img[..., 3].min() < 0.5 / 255 and img.shape[0] * img.shape[1] > 0:
        img = dds.bleed(img, 24)
    h, w = img.shape[:2]
    if h % 4 or w % 4:
        raise ValueError(f'{w} x {h}: width and height of a compressed picture must be multiples of 4')
    levels = [img]
    while max(levels[-1].shape[:2]) > 1:
        levels.append(dds.halve(levels[-1]))
    size = ((w + 3) // 4) * ((h + 3) // 4) * 16
    head = [124, 0xA1007, h, w, size, 0, len(levels)] + [0] * 11
    head += [32, 0x4, struct.unpack('<I', b'DX10')[0], 0, 0, 0, 0, 0]
    head += [dds.CAPS, 0, 0, 0, 0]
    head += [BC7_UNORM, 3, 0, 1, 0]
    return b'DDS ' + struct.pack('<36I', *head) + b''.join(blocks(level) for level in levels)


def write(path, img):
    """Write the picture. The file appears under its name only when it is complete."""
    data = encode(img)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    temp = path + '.tmp'
    with open(temp, 'wb') as f:
        f.write(data)
    os.replace(temp, path)


if __name__ == '__main__':
    from PIL import Image
    for name in sys.argv[1:]:
        with open(name, 'rb') as f:
            head = struct.unpack('<36I', f.read(148)[4:])
        with Image.open(name) as picture:
            picture.load()
            print(name, picture.size, 'mipmaps', head[6], 'format', head[31])
