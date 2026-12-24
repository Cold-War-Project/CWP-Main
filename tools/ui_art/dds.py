#!/usr/bin/env python3
"""Uncompressed 32-bit DDS files with a full mipmap chain, as the game stores its interface pictures.

The colours are written straight (nothing is premultiplied). Before writing, the colour of the
nearest visible pixels is spread into the fully transparent ones, and every mipmap is averaged
with the opacity as weight, so that no dark or light fringe appears when the game filters the
picture. Needs numpy; Pillow is only used by the self test.

    python3 dds.py file.dds [...]      prints size, mipmaps and pixel format of the files
"""
import os
import struct
import sys

import numpy as np

HEADER_FLAGS = 0x2100F      # caps, height, width, pitch, pixel format, mipmap count
PIXEL_FLAGS = 0x41          # rgb with alpha
CAPS = 0x401008             # texture, mipmaps, complex


def to_float(img):
    """Any HxWx4 array to float 0..1."""
    img = np.asarray(img)
    if img.dtype == np.uint8:
        return img.astype(np.float32) / 255.0
    return np.clip(img.astype(np.float32), 0.0, 1.0)


def bleed(img, steps=None):
    """Spread colours into pixels whose opacity is zero. The opacity itself is not changed."""
    img = img.copy()
    known = img[..., 3] > (0.5 / 255.0)
    if known.all() or not known.any():
        if not known.any():
            img[..., :3] = 0.0
        return img
    colour = np.where(known[..., None], img[..., :3], 0.0)
    known = known.astype(np.float32)
    h, w = known.shape
    steps = steps or max(h, w)
    for _ in range(steps):
        if known.min() > 0:
            break
        total = np.zeros_like(colour)
        count = np.zeros_like(known)
        pc = np.pad(colour * known[..., None], ((1, 1), (1, 1), (0, 0)))
        pk = np.pad(known, 1)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                total += pc[1 + dy:1 + dy + h, 1 + dx:1 + dx + w]
                count += pk[1 + dy:1 + dy + h, 1 + dx:1 + dx + w]
        new = (known == 0) & (count > 0)
        colour[new] = total[new] / count[new][:, None]
        known[new] = 1.0
    img[..., :3] = colour
    return img


def halve(img):
    """Next mipmap: 2x2 average weighted with the opacity."""
    h, w = img.shape[:2]
    nh, nw = max(1, h // 2), max(1, w // 2)
    pre = np.concatenate([img[..., :3] * img[..., 3:4], img[..., 3:4], img[..., :3]], axis=-1)

    def shrink(a, n, new, axis):
        if n == 1:
            return a
        if n % 2 == 0:
            a = np.moveaxis(a, axis, 0)
            a = 0.5 * (a[0::2] + a[1::2])
            return np.moveaxis(a, 0, axis)
        # odd length: exact area average
        a = np.moveaxis(a, axis, 0)
        edges = np.linspace(0, n, new + 1)
        out = np.zeros((new,) + a.shape[1:], a.dtype)
        for i in range(new):
            lo, hi = edges[i], edges[i + 1]
            for k in range(int(np.floor(lo)), int(np.ceil(hi))):
                part = min(hi, k + 1) - max(lo, k)
                out[i] += a[k] * part
            out[i] /= hi - lo
        return np.moveaxis(out, 0, axis)

    pre = shrink(pre, h, nh, 0)
    pre = shrink(pre, w, nw, 1)
    alpha = pre[..., 3:4]
    colour = np.where(alpha > 1e-4, pre[..., :3] / np.maximum(alpha, 1e-4), pre[..., 4:7])
    return np.concatenate([np.clip(colour, 0, 1), np.clip(alpha, 0, 1)], axis=-1)


def encode(img):
    """The bytes of a DDS file for an HxWx4 picture (RGBA, uint8 or float 0..1)."""
    img = bleed(to_float(img))
    h, w = img.shape[:2]
    levels = [img]
    while max(levels[-1].shape[:2]) > 1:
        levels.append(halve(levels[-1]))
    head = [124, HEADER_FLAGS, h, w, w * 4, 0, len(levels)] + [0] * 11
    head += [32, PIXEL_FLAGS, 0, 32, 0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000]
    head += [CAPS, 0, 0, 0, 0]
    out = [b'DDS ', struct.pack('<31I', *head)]
    for level in levels:
        data = np.floor(level * 255.0 + 0.5).astype(np.uint8)
        out.append(data[..., [2, 1, 0, 3]].tobytes())
    return b''.join(out)


def write(path, img):
    """Write the picture. The file appears under its name only when it is complete."""
    data = encode(img)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    temp = path + '.tmp'
    with open(temp, 'wb') as f:
        f.write(data)
    os.replace(temp, path)


def info(path):
    with open(path, 'rb') as f:
        data = f.read()
    head = struct.unpack('<31I', data[4:128])
    size = sum(max(1, head[3] >> i) * max(1, head[2] >> i) * 4 for i in range(head[6]))
    return {'width': head[3], 'height': head[2], 'mipmaps': head[6], 'bits': head[21],
            'complete': len(data) == 128 + size}


if __name__ == '__main__':
    for name in sys.argv[1:]:
        print(name, info(name))
