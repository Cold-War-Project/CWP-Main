#!/usr/bin/env python3
"""Write the loading screens, menu backgrounds and politics panel picture from the team's paintings.

usage: loading_screens.py <folder with the original paintings>
needs: Pillow, ImageMagick (convert)

Each painting is cropped to 16:9 (never stretched). SCREENS gives, per screen, the file and how far down
the crop starts, as a fraction of the picture's height. Slots without a painting of their own repeat an
earlier one and have weight 0 in loadingscreen_settings.txt; when a new painting arrives, add it here and
remove that slot's weight entries.
"""
import glob, os, subprocess, sys
from PIL import Image, ImageEnhance

SCREENS = [
    ("Diplomatic_Signing", 0),
    ("Freighter_Unloading", 0.19),
    ("Midnight_In_Berlin", 0.22),
    ("Decolonization", 0.22),
    ("Roundup", 0.12),
    ("Coup_Announcement", 0.03),
    ("Lone_Gunman", 0),
]
LOAD = "gfx/loadingscreens/"
FRONT = "gfx/frontend/interface/"


def crop(src, name, y, size):
    im = Image.open(os.path.join(src, name + ".png")).convert("RGB")
    h = round(im.width * size[1] / size[0])
    if h > im.height:  # wider than the picture: trim the sides
        w = round(im.height * size[0] / size[1])
        x = (im.width - w) // 2
        box = (x, 0, x + w, im.height)
    else:
        top = min(round(y * im.height), im.height - h)
        box = (0, top, im.width, top + h)
    return im.crop(box).resize(size, Image.LANCZOS)


def save(im, out):
    png = out + ".png"
    im.save(png, compress_level=1)
    try:
        subprocess.run(["convert", png, "-define", "dds:compression=dxt1", "-define", "dds:mipmaps=0", out], check=True)
    finally:
        os.remove(png)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src, big = sys.argv[1], (2560, 1440)
    for i in range(10):
        save(crop(src, *SCREENS[i % len(SCREENS)], big), f"{LOAD}victoria3_load_{i}.dds")
    for i, out in enumerate(sorted(glob.glob(LOAD + "*_victoria3_load_*.dds"))):
        save(crop(src, *SCREENS[i % len(SCREENS)], (1920, 1080)), out)
    save(crop(src, *SCREENS[2], big), FRONT + "frontend/startscreen.dds")
    menu = crop(src, *SCREENS[1], big)
    save(menu, FRONT + "illustrations/frontend/frontend_bg.dds")
    save(ImageEnhance.Brightness(menu).enhance(0.55), FRONT + "illustrations/frontend/pause_bg.dds")
    save(crop(src, *SCREENS[0], (1484, 820)).convert("L").convert("RGB"),
         "gfx/interface/illustrations/government/government_illustration.dds")
