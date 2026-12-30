#!/usr/bin/env python3
"""Write the loading screens, menu backgrounds and politics panel picture from the team's paintings.

usage, from the mod root: loading_screens.py <folder with the original paintings> [more folders]
needs: Pillow, ImageMagick (convert)

Each painting is cropped to 16:9 (never stretched). SCREENS gives, per screen, the file and how far down
the crop starts, as a fraction of the picture's height. The order is the
slot number (victoria3_load_0 to _9).
"""
import glob, os, struct, subprocess, sys
from PIL import Image, ImageEnhance

SCREENS = [
    ("Diplomatic_Signing", 0),
    ("Freighter_Unloading", 0.19),
    ("Midnight_In_Berlin", 0.22),
    ("Decolonization_retouched", 0.22),  # flag repainted
    ("Roundup", 0.12),
    ("Coup_Announcement", 0.03),
    ("Lone_Gunman", 0),
    ("victoria3_load_7", 0),  # atomic test
    ("victoria3_load_8", 0),  # clearing rubble
    ("victoria3_load_9", 0),  # empty chairs after the conference
]
LOAD = "gfx/loadingscreens/"
FRONT = "gfx/frontend/interface/"


def crop(src, name, y, size):
    path = next(p for d in src for p in (os.path.join(d, name + x) for x in (".png", ".jpg")) if os.path.exists(p))
    im = Image.open(path).convert("RGB")
    h = round(im.width * size[1] / size[0])
    if h > im.height:  # wider than the picture: trim the sides
        w = round(im.height * size[0] / size[1])
        x = (im.width - w) // 2
        box = (x, 0, x + w, im.height)
    else:
        top = min(round(y * im.height), im.height - h)
        box = (0, top, im.width, top + h)
    return im.crop(box).resize(size, Image.LANCZOS)


def dxt1(im, out):
    png = out + ".png"
    im.save(png, compress_level=1)
    try:
        subprocess.run(["convert", png, "-define", "dds:compression=dxt1", "-define", "dds:mipmaps=0", out], check=True)
    finally:
        os.remove(png)
    with open(out, "rb") as f:
        return f.read()


def save(im, out, mips=False):
    data = bytearray(dxt1(im, out))
    if mips:  # ImageMagick skips mipmaps for sizes that are not powers of two, so add them here
        (w, h), n = im.size, 1
        while max(w, h) > 1:
            w, h, n = max(1, w // 2), max(1, h // 2), n + 1
            data += dxt1(im.resize((w, h), Image.LANCZOS), out)[128:]
        flags, = struct.unpack_from("<I", data, 8)
        struct.pack_into("<I", data, 8, flags | 0x20000)  # DDSD_MIPMAPCOUNT
        struct.pack_into("<I", data, 28, n)
        struct.pack_into("<I", data, 108, 0x401008)  # DDSCAPS complex, texture, mipmap
    with open(out, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src, big = sys.argv[1:], (2560, 1440)
    for i, screen in enumerate(SCREENS):
        save(crop(src, *screen, big), f"{LOAD}victoria3_load_{i}.dds")
    for i, out in enumerate(sorted(glob.glob(LOAD + "*_victoria3_load_*.dds"))):
        save(crop(src, *SCREENS[i % len(SCREENS)], (1920, 1080)), out)
    start = crop(src, *SCREENS[2], big)
    logo = Image.open("gfx/interface/menu/menu_logo_cwp.dds").convert("RGBA").resize((800, 451), Image.LANCZOS)
    start.paste(logo, (big[0] - 800 - 80, 60), logo)
    save(start, FRONT + "frontend/startscreen.dds")
    menu = crop(src, *SCREENS[1], big)
    # the credits are drawn straight over this one, so it is darkened
    save(ImageEnhance.Brightness(menu).enhance(0.5), FRONT + "illustrations/frontend/frontend_bg.dds")
    save(ImageEnhance.Brightness(menu).enhance(0.4), FRONT + "illustrations/frontend/pause_bg.dds")
    save(crop(src, *SCREENS[0], (1484, 820)).convert("L").convert("RGB"),
         "gfx/interface/illustrations/government/government_illustration.dds", mips=True)  # drawn small in panels
