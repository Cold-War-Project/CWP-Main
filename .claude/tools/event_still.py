#!/usr/bin/env python3
"""Turn a painting into an event picture: 1700x1200 DXT1 .dds, the size of vanilla's event videos.

The event window puts its text over the right half of the picture, so the focal point (fx, fy, as
fractions of the source) is placed over the left part. Where the source runs out on the right it is
continued by a blurred mirror image, which sits under the text.

usage: event_still.py source.png gfx/event_pictures/cwp/cwp_name.dds [fx fy [zoom]]
needs: Pillow, ImageMagick (convert)
"""
import argparse, os, subprocess
from PIL import Image, ImageFilter, ImageOps

W, H, CX = 1700, 1200, 470  # CX: where the focal point goes


def soften(im):
    return im.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BICUBIC)


def compose(im, fx, fy, zoom):
    w, h = im.size
    s = max(H / h, 2 * CX / w) * zoom
    im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    w, h = im.size
    x = max(min(0, round(CX - fx * w)), 2 * CX - w)
    y = min(0, max(H - h, round(H / 2 - fy * h)))
    if x + w >= W:
        return im.crop((-x, -y, W - x, H - y))
    seen = im.crop((-x, -y, w, H - y))
    vw, blend = seen.width, 180
    back = Image.new("RGB", (W, H))
    back.paste(seen, (0, 0))
    back.paste(ImageOps.mirror(seen), (vw, 0))
    back = soften(back)
    mask = Image.new("L", (vw, H), 255)
    for i in range(blend):
        mask.paste(round(255 * (1 - (i + 1) / blend)), (vw - blend + i, 0, vw - blend + i + 1, H))
    back.paste(seen, (0, 0), mask)
    return back


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("src")
    p.add_argument("out")
    p.add_argument("fx", nargs="?", type=float, default=0.5)
    p.add_argument("fy", nargs="?", type=float, default=0.5)
    p.add_argument("zoom", nargs="?", type=float, default=1.0)
    a = p.parse_args()
    png = a.out + ".png"
    compose(Image.open(a.src).convert("RGB"), a.fx, a.fy, a.zoom).save(png, compress_level=1)
    try:
        subprocess.run(["convert", png, "-define", "dds:compression=dxt1", "-define", "dds:mipmaps=0", a.out], check=True)
    finally:
        os.remove(png)
