"""Paints a skin: runs every painter of a design module and writes the textures.

    python3 build.py [--design look] [--out <skin folder>] [--only buttons/ tabs/] [--list]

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

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paint  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
PAINTERS = {}


def sizes():
    out = {}
    with open(os.path.join(HERE, "vanilla_sizes.tsv"), encoding="utf-8") as f:
        for line in f:
            if not line.startswith("#"):
                n, w, h = line.rstrip("\n").split("\t")[:3]
                out[n] = (int(w), int(h))
    return out


SIZES = sizes()


def tex(*names, size=None):
    def add(fn):
        for n in names:
            if n in PAINTERS:
                raise SystemExit(f"{n} is painted twice: {PAINTERS[n][0].__module__} and {fn.__module__}")
            PAINTERS[n] = (fn, size or SIZES[n])
        return fn
    return add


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
    pic = fn(w, h, name)
    path = os.path.join(out, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    paint.save(path, pic)
    got = (pic.h, pic.w) if isinstance(pic, paint.Tex) else pic.shape[:2]
    return name, got[::-1], time.time() - t


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--design", default=os.path.join(HERE, "look"))
    ap.add_argument("--out", default=os.path.join(ROOT, "gfx", "skins", "cwp_war_room"))
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args()
    sys.modules["build"] = sys.modules["__main__"]
    load(a.design)
    names = [n for n in PAINTERS if not a.only or any(o in n for o in a.only)]
    if a.list:
        print(*names, sep="\n")
        sys.exit()
    with multiprocessing.get_context("fork").Pool(a.jobs) as pool:
        for name, got, dt in pool.imap_unordered(one, [(n, a.out) for n in names]):
            want = PAINTERS[name][1]
            note = "" if tuple(got) == tuple(want) else f"  SIZE {got}, expected {want}"
            if dt > 3 or note:
                print(f"{name}: {dt:.1f} s{note}")
    print(len(names), "textures written to", os.path.relpath(a.out, ROOT))
