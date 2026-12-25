"""Paints a skin: runs every painter of a design module and writes the textures.

    python3 build.py [--design look] [--out <folder>] [--only buttons/ tabs/] [--list]

Into the skin goes only what a theme can swap: pictures that a .gui file names (named_by.tsv, written by places.py).
A painter marked both=True replaces the game's picture in both looks, below gfx/interface: a database names it, or it
belongs to a set with one that a database names. What nothing names isn't painted, but with --out everything is.

A design is a folder of modules (or one module). They register painters with
@tex("buttons/default_button_bg.dds", ...). A painter gets (w, h, name) and returns a paint.Tex or an
array (h, w, 4). Sizes come from vanilla_sizes.tsv; a texture that vanilla doesn't have there is
registered with a size: @tex("cwp_ui/lamp.dds", size=(64, 64)). A name registered twice stops the build.
"""
import argparse
import importlib
import multiprocessing
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dds  # noqa: E402
import paint  # noqa: E402
import places  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
PAINTERS = {}
BOTH = set()
NAMED = places.table()
# Read frame by frame or drawn pixel for pixel, so the size must stay as it is. All other large textures are
# stretched to the size of their widget and may be a few pixels larger, to let the graphics card compress them.
EXACT = ("buttons/button_disabled_stripes", "buttons/default_button_bg", "buttons/glow_button", "flag/flag_button_glow",
         "flag/flag_power_tiny", "icons/proposal_icons/envelope_anim", "main_hud/pause_button", "main_hud/play_button",
         "main_hud/speedometer_", "map_list/map_list_status", "menu/menu_top_corner.", "notifications/dec_frame",
         "tabs/tab_button_1")


def sizes():
    out = {}
    with open(os.path.join(HERE, "vanilla_sizes.tsv"), encoding="utf-8") as f:
        for line in f:
            if not line.startswith("#"):
                n, w, h = line.rstrip("\n").split("\t")[:3]
                out[n] = (int(w), int(h))
    return out


SIZES = sizes()


def fit(name, w, h):
    return (w, h) if w * h < dds.SMALL or name.endswith(".png") or name.startswith(EXACT) else (w + -w % 4, h + -h % 4)


def tex(*names, size=None, both=False):
    def add(fn):
        for n in names:
            if n in PAINTERS:
                raise SystemExit(f"{n} is painted twice: {PAINTERS[n][0].__module__} and {fn.__module__}")
            PAINTERS[n] = (fn, fit(n, *(size or SIZES[n])))
        if both:
            BOTH.update(names)
        return fn
    return add


def home(name):
    """The folder that a picture belongs to, None if nothing shows it."""
    who = NAMED.get(name, ())
    if name in BOTH:
        return places.PLAIN if who else None
    return places.SKIN if "gui" in who else None


def load(path):
    """Imports a design: every module of a folder, or one file."""
    folder = path if os.path.isdir(path) else os.path.dirname(os.path.abspath(path))
    files = sorted(os.listdir(path)) if os.path.isdir(path) else [os.path.basename(path)]
    sys.path.insert(0, folder)
    for f in files:
        if f.endswith(".py") and not f.startswith("_"):
            importlib.import_module(f[:-3])


def one(job):
    name, out = job
    fn, (w, h) = PAINTERS[name]
    t = time.time()
    try:
        pic = fn(w, h, name)
    except Exception:
        return name, traceback.format_exc(), 0
    path = os.path.join(out, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    paint.save(path, pic)
    got = (pic.h, pic.w) if isinstance(pic, paint.Tex) else pic.shape[:2]
    return name, got[::-1], time.time() - t


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--design", default=os.path.join(HERE, "look"))
    ap.add_argument("--out")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args()
    sys.modules["build"] = sys.modules["__main__"]
    load(a.design)
    names = [n for n in PAINTERS if (not a.only or any(o in n for o in a.only)) and (a.out or home(n))]
    if a.list:
        print(*names, sep="\n")
        sys.exit()
    failed = []
    with multiprocessing.get_context("fork").Pool(a.jobs) as pool:
        for name, got, dt in pool.imap_unordered(one, [(n, a.out or home(n)) for n in names]):
            want = PAINTERS[name][1]
            note = "" if tuple(got) == tuple(want) else f"  SIZE {got}, expected {want}"
            if isinstance(got, str):
                failed.append(name)
            if dt > 3 or note:
                print(f"{name}: {dt:.1f} s{note}")
    print(len(names) - len(failed), "textures written")
    if failed:
        sys.exit(f"{len(failed)} failed: " + " ".join(failed))
