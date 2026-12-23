"""Paint the interface pictures listed below, in the style of the loading screens.

    blender --background --factory-startup --python tools/3d/pictures.py -- NAME [draft OUT.png | OUT_DIR]

Without a last argument the .dds goes to its place in the mod. A draft is smaller, quicker and always a .png.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np

import company_scenes
import dds
import loading_screen
import picture_scenes

PLAYS, WAR, UNITS, STATES = "gfx/interface/illustrations/diplomatic_plays/", "gfx/interface/illustrations/war/", "gfx/unit_illustrations/", "gfx/state_pictures/"
# name: scene, file, size, look, mipmaps
PICTURES = {
    "opening_moves": ("conference", PLAYS + "phase_opening_moves_big.dds", (1860, 1160), "torn grey", False),
    "maneuvers": ("map_table", PLAYS + "phase_diplomatic_maneuvers_big.dds", (1860, 1160), "torn grey", False),
    "countdown": ("countdown", PLAYS + "phase_countdown_to_war_big.dds", (1860, 1160), "torn grey", False),
    "fronts": ("fronts", "gfx/interface/illustrations/top_illus/top_illu_fronts_2.dds", (1860, 1160), "torn grey", False),
    "army": ("army", "gfx/interface/illustrations/top_illus/top_illu_army.dds", (1108, 300), "faint", False),
    "defeat_navy": ("defeat_at_sea", WAR + "defeat_navy.dds", (1110, 550), "", False),
    "victory": ("victory", WAR + "victory.dds", (1112, 552), "", True),
}
PICTURES.update({n: (n, UNITS + n + ".dds", (512, 512), "", True) for n in ("main_battle_tank", "modern_battle_tank", "stealth_aircraft")})
PICTURES.update({n: (n, STATES + n + ".dds", (1020, 500), "", False) for n in ("docks", "ocean", "urban_african", "urban_arabic", "urban_asian", "urban_european", "urban_latin_american")})

COMPANIES = "gfx/interface/icons/company_icons/company_backgrounds/comp_illu_cwp_"
PICTURES.update({"company_" + n: (n, COMPANIES + n + ".dds", (1028, 496), "company", True) for n in company_scenes.SCENES})


def shrink(a, n):
    h, w = a.shape[0] // n, a.shape[1] // n
    return a[:h * n, :w * n].reshape(h, n, w, n, -1).mean((1, 3))


def torn(h, w, seed=5):
    """Opacity of a picture painted onto rough paper: solid inside, with a dry-brush edge."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    edge = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / h
    corner = np.hypot(np.maximum(0.10 - np.minimum(x, w - 1 - x) / h, 0), np.maximum(0.10 - np.minimum(y, h - 1 - y) / h, 0))
    edge = np.where(corner > 0, np.minimum(edge, 0.10 - corner), edge)

    def rough(rx, ry):
        a = rng.standard_normal((h, w)).astype(np.float32)
        a = loading_screen.blur(a, rx) if rx == ry else np.apply_along_axis(np.convolve, 1, loading_screen.blur(a, ry), np.ones(rx, np.float32) / rx, "same")
        return a / a.std()
    ragged = edge + 0.010 * rough(22, 22) + 0.006 * rough(61, 1)
    return np.clip((ragged - 0.030) / 0.012, 0, 1)[..., None]


def behind_text(picture, h, w):
    """Dim and grey like the company backgrounds of the game, whose left side stays empty for the text."""
    grey = picture @ np.float32((0.30, 0.59, 0.11))[:, None]
    level = 0.135 / max(0.05, float(np.median(grey)))
    picture = np.clip((grey + (picture - grey) * 0.62) * min(level, 0.52) * 1.35, 0, 1)
    picture = 0.46 * (1 - np.exp(-picture / 0.46)) * 1.12  # no glaring lights behind text
    full = np.zeros((h, w, 3), np.float32)
    full[:, w - picture.shape[1]:] = picture
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)

    def ease(t):
        t = np.clip(t, 0, 1)
        return t * t * (3 - 2 * t)
    show = ease((x / w - 0.24) / 0.34) * (0.55 + 0.45 * ease((w - x) / 90)) * (0.55 + 0.45 * ease(y / 60)) * (0.5 + 0.5 * ease((h - y) / 90))
    empty = np.float32((0.157, 0.159, 0.161))  # a grey that DXT5 can hold without a tint
    return empty * (1 - show[..., None]) + (full * 0.9 + empty * 0.22) * show[..., None]


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    scene, file, (w, h), look, mips = PICTURES[args[0]]
    draft = len(args) > 1 and args[1] == "draft"
    out = Path(args[2]) if draft else (Path(args[1]) / Path(file).name if len(args) > 1 else HERE.parent.parent / file)
    times = 1 if draft else 3 if w < 1000 else 2  # painted larger, so that the strokes stay fine
    raw = out.with_name(args[0] + "_raw.png")
    company = look == "company"
    wide = 800 if company else w  # a company's picture fills the right side only
    loading_screen.render((company_scenes if company else picture_scenes).SCENES[scene], raw, wide * times, h * times)
    picture = loading_screen.finish(loading_screen.load(raw), max(w, 1100) / 1100)
    raw.unlink()
    done = shrink(picture, times)
    if "grey" in look:
        done = np.repeat(done @ np.float32((0.30, 0.59, 0.11))[:, None], 3, -1)
    alpha = np.ones((h, w, 1), np.float32)
    if company:
        done = behind_text(done, h, w)
        done = done + np.random.default_rng(1).uniform(-3 / 255, 3 / 255, (h, w, 1))  # grain: hides the steps of DXT5 in the dark fade
    if "torn" in look:
        alpha = torn(h, w)
    elif look == "faint":  # lies behind the text of the army panel
        done = done @ np.float32((0.30, 0.59, 0.11))[:, None] * np.float32((1.0, 0.90, 0.76)) * 0.42 + 0.065
    if draft:
        loading_screen.save(done * alpha + 0.12 * (1 - alpha), out)
        return
    full = np.rint(np.clip(np.concatenate([done, alpha], -1), 0, 1) * 255).astype(np.uint8)
    if w % 4 or h % 4:
        dds.save_plain(out, full)
    else:
        dds.save(out, full, "DXT5", mips=mips)
    loading_screen.save(done * alpha + 0.12 * (1 - alpha), out.with_suffix(".png")) if len(args) > 1 else None


if __name__ == "__main__":
    main()
