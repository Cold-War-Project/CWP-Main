#!/usr/bin/env python3
"""Turns raw renders into the DDS textures under gfx/interface/cwp_ui (normal python3, no Blender).

    python3 build.py --raw <folder> [--out <folder>] [group ...]

Groups: sidebar lamps button clock marks portrait. Without a group everything is built for which
raw renders exist. `python3 sheet.py` makes the contact sheets.
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clock  # noqa: E402
import dds  # noqa: E402
import lamps  # noqa: E402
import marks  # noqa: E402
import portrait  # noqa: E402
import post  # noqa: E402

# ---------------------------------------------------------------- sidebar, 76x76

# texture name: raw render, larger side of the object without its halo (the game's own: 42 to 48;
# the halo adds about 11), settings for post.grade
LOOK = {'brush': 0.8, 'bloom': 0.35, 'fall': 0.25, 'saturation': 1.02, 'contrast': 0.28}
SIDEBAR = {
    'orgs': ('orgs', 52, {}),
    'space': ('space', 53, {}),
    'nuclear': ('nuclear', 46, {}),
    'coldwar': ('coldwar', 47, {}),
    'arms': ('arms', 52, {}),
    'intel': ('intel_hat', 48, {}),
    'intel_alt': ('intel_dossier', 46, {}),
}


def icon(raw, name, size, fit, **grade):
    rgba, aux = post.load(os.path.join(raw, name + '.npz'))
    x0, y0, x1, y1 = post.solid_box(rgba[..., 3])
    img = post.grade(rgba, aux, unit=max(x1 - x0, y1 - y0) / fit, **grade)
    img = post.contour(post.sharpen(post.place(img, size, fit=fit), 0.4))
    return post.halo(img)


def sidebar(raw, out):
    for name, (source, fit, grade) in SIDEBAR.items():
        if os.path.exists(os.path.join(raw, source + '.npz')):
            yield 'sidebar/' + name, icon(raw, source, 76, fit, **{**LOOK, **grade})


# ---------------------------------------------------------------- signal lamps, 64x64 and 128x128

def lamp_layers(raw, out):
    path = os.path.join(raw, 'lamp_socket.npz')
    if os.path.exists(path):
        rgba, aux = post.load(path)
        scale = rgba.shape[0] / lamps.TEXTURE
        img = post.place(post.grade(rgba, aux, unit=scale, ink=0.3, brush=0.5), lamps.TEXTURE, scale=scale)
        yield 'lamps/socket', post.halo(post.contour(post.sharpen(img, 0.3), 0.35, 0.2), 2.0, 0.6)
    for name in lamps.COLOURS:
        yield 'lamps/' + name, lamps.dome(name)
        yield 'lamps/glow_' + name, lamps.glow(name)


# ---------------------------------------------------------------- red button, 112 and 480

BUTTON = {'brush': 0.6, 'bloom': 0.40, 'saturation': 1.06, 'contrast': 0.30, 'ink': 0.4, 'heat': 0.35}


def button_picture(raw, name, size, dull=False):
    rgba, aux = post.load(os.path.join(raw, name + '.npz'))
    unit = rgba.shape[0] / size
    look = dict(BUTTON, brush=0.6 if size < 200 else 0.9)
    if dull:
        look.update(exposure=0.74, saturation=0.62, bloom=0.0)
    # a trace smaller and lower than rendered: the open cover must not touch the upper border
    img = post.place(post.grade(rgba, aux, unit=unit, **look), size, scale=unit * 1.03, centre=(0, size * 0.006))
    big = size > 200
    img = post.contour(post.sharpen(img, 0.25 if big else 0.35), 0.35, 0.2, 1.6 if big else 1.0)
    return post.halo(img, 7.0 if big else 2.4, 0.72, 3 if big else 1)


def button(raw, out):
    have = lambda n: os.path.exists(os.path.join(raw, n + '.npz'))  # noqa: E731
    frames = ['button_cover_%d' % (i + 1) for i in range(8)]
    if all(have(n) for n in frames):
        yield 'button/cover_strip', np.concatenate([button_picture(raw, n, 112) for n in frames], 1)
    for name in ('pressed', 'off'):
        if have('button_' + name):
            yield 'button/' + name, button_picture(raw, 'button_' + name, 112, name == 'off')
    for name in ('closed', 'open', 'pressed', 'off'):
        if have('button_big_' + name):
            yield 'button/big_' + name, button_picture(raw, 'button_big_' + name, 480, name == 'off')
    if have('button_big_glow'):
        yield 'button/big_glow', button_glow(raw)


def button_glow(raw, size=480):
    """The red light alone: what the lamp in the button throws on its surroundings, and its bloom."""
    rgba, _ = post.load(os.path.join(raw, 'button_big_glow.npz'))
    unit = rgba.shape[0] / size
    light = post.place(np.concatenate([np.zeros_like(rgba[..., :3]), rgba[..., :1] / 8], -1), size,
                       scale=unit * 1.03, centre=(0, size * 0.006))
    light = light[..., 3] * 8
    source = np.clip(light, 0, 2.5)
    wide = post.blur(source, 16) * 0.42 + post.blur(source, 44) * 0.85 + post.blur(source, 80) * 0.8
    total = source * 0.16 + wide * 0.62          # little on the cap itself, so that its shading stays
    alpha = np.clip(1 - np.exp(-1.25 * total), 0, 0.9)
    cap = post.blur(np.clip((light - 0.12) / 0.3, 0, 1), 2.0)
    alpha = alpha * (1 - 0.42 * cap)
    y, x = np.mgrid[0:size, 0:size] + 0.5
    border = np.clip(np.minimum(np.minimum(x, size - x), np.minimum(y, size - y)) / 40, 0, 1)
    alpha = alpha * border * border * (3 - 2 * border)
    hot = post.blur(np.clip((light - 0.7) / 1.8, 0, 1), 5)[..., None]
    rgb = np.array([1.0, 0.075, 0.035]) * (1 - hot) + np.array([1.0, 0.42, 0.26]) * hot
    return np.concatenate([rgb, alpha[..., None]], -1)


# ---------------------------------------------------------------- doomsday clock, 148 and 360

def clock_layers(raw, out):
    path = os.path.join(raw, 'clock_face.npz')
    for prefix, size in (('', 148), ('big_', 360)):
        if os.path.exists(path):
            rgba, aux = post.load(path)
            unit = rgba.shape[0] / size
            img = post.place(post.grade(rgba, aux, unit=unit, ink=0.25, brush=0.5, contrast=0.3), size, scale=unit)
            big = size > 200
            img = post.contour(post.sharpen(img, 0.3), 0.3, 0.2, 1.4 if big else 1.0)
            yield 'clock/' + prefix + 'face', post.halo(img, 5.0 if big else 2.6, 0.7, 2 if big else 1)
        yield 'clock/' + prefix + 'glass', clock.glass(size)
        yield 'clock/' + prefix + 'hour', clock.hour_hand(size)
        hands = [clock.minute_hand(size, m) for m in range(18)]
        if prefix:
            for m, img in enumerate(hands):
                yield 'clock/big_minute_%02d' % m, img
        else:
            yield 'clock/minute_strip', np.concatenate(hands[::-1], 1)


# ---------------------------------------------------------------- signs for the world map, 48x48

def mark_signs(raw, out):
    for name in marks.MARKS:
        yield 'marks/' + name, marks.draw(name)


# ---------------------------------------------------------------- portrait frame, 144x144

def portrait_pictures(raw, out):
    size = portrait.SIZE
    shape = portrait.opening()
    white = np.ones((size, size, 4), np.float32)
    white[..., 3] = shape
    yield 'portrait/mask', white
    for name in ('frame', 'empty', 'silhouette'):
        path = os.path.join(raw, 'portrait_' + name + '.npz')
        if not os.path.exists(path):
            continue
        rgba, aux = post.load(path)
        unit = rgba.shape[0] / size
        if name == 'frame':
            img = post.place(post.grade(rgba, aux, unit=unit, ink=0.3, brush=0.5, contrast=0.3), size, scale=unit)
            yield 'portrait/frame', post.halo(post.contour(post.sharpen(img, 0.35), 0.35, 0.2), 1.8, 0.75)
        else:
            look = dict(ink=0.25, brush=1.0, contrast=0.25, saturation=1.0, exposure=0.82 if name == 'empty' else 1.0)
            img = post.sharpen(post.place(post.grade(rgba, aux, unit=unit, **look), size, scale=unit), 0.4)
            y, x = (np.mgrid[0:size, 0:size] + 0.5) / size * 2 - 1
            edge = 1 - 0.55 * np.clip(np.hypot(x, y) - 0.62, 0, 1) ** 1.3 * 1.6     # darker corners
            img = np.concatenate([img[..., :3] * np.clip(edge, 0, 1)[..., None], shape[..., None]], -1)
            yield 'portrait/' + name, img


GROUPS = {'sidebar': sidebar, 'lamps': lamp_layers, 'button': button, 'clock': clock_layers, 'marks': mark_signs,
          'portrait': portrait_pictures}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('groups', nargs='*')
    ap.add_argument('--raw', default=os.path.join(post.ROOT, '..', 'ui_art_raw'))
    ap.add_argument('--out', default=post.OUT)
    a = ap.parse_args()
    for group in a.groups or GROUPS:
        for name, img in GROUPS[group](a.raw, a.out):
            path = os.path.join(a.out, name + '.dds')
            dds.write(path, img)
            print('%-32s %dx%d' % (name + '.dds', img.shape[1], img.shape[0]))


if __name__ == '__main__':
    main()
