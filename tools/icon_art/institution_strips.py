#!/usr/bin/env python3
"""The strips behind the institutions in the politics panel, cut from the mod's own event pictures.

    python3 tools/icon_art/institution_strips.py [name ...]     needs numpy, Pillow and etcpak 0.9.13
    python3 tools/icon_art/institution_strips.py --paintings FOLDER [name ...]     those of PAINTINGS, from the full-size pictures

The panel shows a strip about 1575 x 103: the name and the effects lie on its left third, the lamps of the levels on its
right quarter. So the painting stands in the middle and fades into the dark on both sides. common/institutions names the files.
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools", "war_room_skin"))
import dds  # noqa: E402

# institution: (event picture, upper edge of the 1700 x 190 band cut from it)
STRIPS = {
    "voting": ("unspecific_early_council_vote", 286),
    "citizenship": ("europenorthamerica_early_protest_march", 314),
    "economic_system": ("europenorthamerica_early_assembly_line", 339),
    "land_reform": ("southamerica_early_estate_and_tenants", 232),
    "free_speech": ("europenorthamerica_early_newspaper_office", 161),
    "workplace_safety": ("europenorthamerica_early_strike_meeting", 400),
    "corporate_affairs": ("europenorthamerica_early_closed_factory", 240),
    "border_control": ("europenorthamerica_early_exile_returns", 329),
    "administration": ("europenorthamerica_early_cabinet_table", 236),
    "judiciary": ("europenorthamerica_early_committee_hearing", 350),
    "lobbying": ("europenorthamerica_early_private_dinner", 246),
    "home_affairs": ("unspecific_early_officers_meeting", 270),
    "police": ("europenorthamerica_early_soldiers_and_crowd", 118),
    "social_security": ("europenorthamerica_early_veterans", 330),
}
# institution: (painting of ours that the mod does not use as an event picture, or a closer look at one; left and upper edge
# and width of the band, as shares of the painting's width)
PAINTINGS = {
    "schools": ("europenorthamerica_early_occupied_university.jpg", 0.0, 0.172, 1.0),
    "health_system": ("unspecific_early_poor_tenement.jpg", 0.05, 0.262, 0.70),
    "church_and_state": ("europenorthamerica_early_protest_march.jpg", 0.03, 0.238, 0.48),
}
WIDE, HIGH, PAINTED = 2352, 148, 1320    # the strip, and how much of its width the painting takes
LEFT = 520                               # where the painting begins
DARK = np.array([0.055, 0.057, 0.060], np.float32)


def strip(picture, top):
    whole = dds.read(os.path.join(ROOT, "gfx/event_pictures/cwp", picture + ".dds"))
    return fade(dds.resize(whole[top:top + round(1700 * HIGH / PAINTED)], PAINTED, HIGH))


def closer(folder, picture, left, top, width):
    from PIL import Image
    with Image.open(os.path.join(folder, picture)) as whole:
        w = whole.width
        box = [left * w, top * w, (left + width) * w, (top + width * HIGH / PAINTED) * w]
        part = whole.convert("RGB").resize((PAINTED, HIGH), Image.LANCZOS, box=box)
    return fade(np.asarray(part, np.float32) / 255)


def fade(part):
    out = np.ones((HIGH, WIDE, 4), np.float32)
    out[..., :3] = DARK
    x = np.arange(PAINTED) / PAINTED
    ramp = np.clip(np.minimum(x / 0.22, (1 - x) / 0.22), 0, 1)
    ramp = (ramp * ramp * (3 - 2 * ramp))[None, :, None] * 0.92
    out[:, LEFT:LEFT + PAINTED, :3] = part[..., :3] * ramp + DARK * (1 - ramp)
    return out


if __name__ == "__main__":
    names = sys.argv[1:]
    folder = names[1] if names[:1] == ["--paintings"] else None
    if folder:
        names = names[2:]
    for name in names or (PAINTINGS if folder else STRIPS):
        done = closer(folder, *PAINTINGS[name]) if folder else strip(*STRIPS[name])
        dds.write(os.path.join(ROOT, f"gfx/interface/illustrations/institutions/cwp_{name}.dds"), done)
        print(name)
