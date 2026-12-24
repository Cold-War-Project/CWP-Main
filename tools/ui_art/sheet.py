#!/usr/bin/env python3
"""Contact sheet of all finished textures, on slate and on black, at texture size and at the size
they have on a 1080p screen (half).

    python3 sheet.py --to <folder> [--art <gfx/interface/cwp_ui>]
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post  # noqa: E402

GROUPS = ('sidebar', 'lamps', 'button', 'clock', 'marks', 'portrait')
# pictures that are only useful on top of others: what to lay under them in the preview
UNDER = {'lamps': {n: ['socket'] for n in ('green', 'amber', 'red', 'blue', 'white')},
         'clock': {'glass': ['face'], 'hour': ['face'], 'big_glass': ['big_face'], 'big_hour': ['big_face']},
         'portrait': {'frame': ['silhouette']}}
for _m in range(18):
    UNDER['clock']['big_minute_%02d' % _m] = ['big_face', 'big_hour']


def cells(folder, group):
    path = os.path.join(folder, group)
    out = []
    if not os.path.isdir(path):
        return out
    for name in sorted(n[:-4] for n in os.listdir(path) if n.endswith('.dds')):
        img = post.read(os.path.join(path, name + '.dds'))
        for below in reversed(UNDER.get(group, {}).get(name, [])):
            low = os.path.join(path, below + '.dds')
            if os.path.exists(low):
                img = post.over(img, post.read(low))
        out.append((name, img))
    return out


def sheet(items, back, scale, width, text=(200, 205, 205)):
    rows, row, x, high = [], [], 0, 0
    pad = 10
    for name, img in items:
        img = post.shrink(img, scale) if scale != 1 else img
        w = max(img.shape[1], 7 * len(name)) + pad
        if row and x + w > width:
            rows.append((row, high))
            row, x, high = [], 0, 0
        row.append((x, name, img))
        x += w
        high = max(high, img.shape[0])
    if row:
        rows.append((row, high))
    height = sum(h + 24 for _, h in rows) + pad
    page = np.ones((height, width, 3), np.float32) * np.asarray(back, np.float32)
    labels, y = [], pad
    for row, h in rows:
        for x, name, img in row:
            ih, iw = min(img.shape[0], height - y), min(img.shape[1], width - x - 4)
            part = img[:ih, :iw]
            page[y:y + ih, x + 4:x + 4 + iw] = post.flatten(part, back)
            labels.append((x + 4, y + h + 2, name))
        y += h + 24
    pic = Image.fromarray((np.clip(page, 0, 1) * 255 + 0.5).astype(np.uint8))
    d = ImageDraw.Draw(pic)
    for x, y, name in labels:
        d.text((x, y), name, fill=text)
    return np.asarray(pic).astype(np.float32) / 255


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--to', required=True)
    ap.add_argument('--art', default=post.OUT)
    a = ap.parse_args()
    small, large = [], []
    for g in GROUPS:
        for name, img in cells(a.art, g):
            (large if img.shape[0] > 200 else small).append((g + '/' + name, img))
    width = 2700
    for tag, items in (('small', small), ('large', large)):
        if not items:
            continue
        parts = [sheet(items, b, s, width) for s in (1, 0.5) for b in (post.SLATE, post.BLACK)]
        post.save_png(os.path.join(a.to, 'contact_%s.png' % tag), np.concatenate(parts, 0))
        print(os.path.join(a.to, 'contact_%s.png' % tag))
