"""Works out who names each picture, which decides where our version of it belongs. Writes named_by.tsv.

    python3 places.py --game <game folder>     after a game patch, or after new windows of the mod
    python3 places.py --check                  is every picture of the skin one that the theme can swap?
    python3 places.py --missing                pictures of the mod's own windows without a war room version

A theme swaps a picture only where a .gui file names it. Where a database or a text icon names it (journal entries,
alerts, traits, @money! in a text), the game shows the file below gfx/interface/ in every look.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TABLE = os.path.join(HERE, "named_by.tsv")
SIZES = os.path.join(HERE, "vanilla_sizes.tsv")
SKIN = os.path.join(ROOT, "gfx", "skins", "cwp_war_room")
PLAIN = os.path.join(ROOT, "gfx", "interface")
PICTURE = re.compile(r"gfx/interface/+([^\"'\s\[\]]+?\.(?:dds|png))")
# Folders whose pictures the game picks by itself, from the key of the thing
BY_CODE = ("icons/ai_attitude_icons/", "icons/infamy_icons/", "icons/relations_icons/", "icons/lens_toolbar_icons/lens_tabs/")


def files(root, folder, ending):
    for at, _, names in os.walk(os.path.join(root, folder)):
        for n in names:
            if n.endswith(ending):
                path = os.path.join(at, n)
                yield os.path.relpath(path, root).replace(os.sep, "/"), path


def text(path):
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        return re.sub(r"(?m)#.*$", "", f.read())


def split(gui):
    """A .gui file without its text icons, and the text icons alone."""
    rest, icons, end = [], [], 0
    for m in re.finditer(r"\btexticon\s*=\s*\{", gui):
        if m.start() < end:
            continue
        depth, i = 1, m.end()
        while depth and i < len(gui):
            depth += {"{": 1, "}": -1}.get(gui[i], 0)
            i += 1
        rest.append(gui[end:m.start()])
        icons.append(gui[m.start():i])
        end = i
    return "".join(rest + [gui[end:]]), "".join(icons)


def scan(game):
    """picture -> {"gui", "data"}, over all files that the game loads with this mod"""
    with open(os.path.join(ROOT, ".metadata", "metadata.json"), encoding="utf-8") as f:
        replaced = tuple(p.rstrip("/") for p in json.load(f)["game_custom_data"]["replace_paths"])
    out = {}
    for folder, ending in (("gui", ".gui"), ("common", ".txt"), ("events", ".txt"), ("gfx", ".txt")):
        ours = dict(files(ROOT, folder, ending))
        loaded = {n: p for n, p in files(game, folder, ending) if n not in ours and os.path.dirname(n) not in replaced}
        for path in list(ours.values()) + list(loaded.values()):
            window, data = split(text(path)) if ending == ".gui" else ("", text(path))
            for who, t in (("gui", window), ("data", data)):
                for m in PICTURE.finditer(t):
                    out.setdefault(m[1].replace("//", "/"), set()).add(who)
    for n, _ in list(files(os.path.join(game, "gfx", "interface"), "", ".dds")):
        if n.startswith(BY_CODE):
            out.setdefault(n, set()).add("data")
    return out


def table():
    with open(TABLE, encoding="utf-8") as f:
        return {n: set(who.split()) for n, who in (line.rstrip("\n").split("\t") for line in f if not line.startswith("#"))}


def ours():
    """The pictures that windows of the mod name, read afresh, because the table may be older than a window."""
    return {m[1].replace("//", "/") for _, p in files(ROOT, "gui", ".gui") for m in PICTURE.finditer(split(text(p))[0])}


def game():
    """Most pictures of the game; the table knows the rest."""
    with open(SIZES, encoding="utf-8") as f:
        return {line.split("\t")[0] for line in f if not line.startswith("#")}


def check():
    named, windows, vanilla, bad = table(), ours(), game(), []
    for n, _ in sorted(files(SKIN, "", (".dds", ".png"))):
        if "gui" not in named.get(n, ()) and n not in windows:
            bad.append(f"{n}: no .gui file names it, so no theme can swap it")
        if not (n in vanilla or n in named or os.path.exists(os.path.join(PLAIN, n))):
            bad.append(f"{n}: no original below gfx/interface, the game writes a line into the error log")
    print(*bad, sep="\n")
    print(len(bad), "findings")
    return len(bad)


def missing():
    """Fine for flat signs, which suit both looks. Frames, plates and backgrounds want a second version."""
    for n in sorted(ours()):
        if os.path.exists(os.path.join(PLAIN, n)) and not os.path.exists(os.path.join(SKIN, n)):
            print(n)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", help="folder with gui/, common/, events/ and gfx/ of the game")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--missing", action="store_true")
    a = ap.parse_args()
    if a.game:
        found = scan(a.game)
        with open(TABLE, "w", encoding="utf-8", newline="\n") as f:
            f.write("# Who names a picture below gfx/interface: a .gui file (a theme can swap it), a database or text icon (it can't). Written by places.py\n")
            f.writelines(f"{n}\t{' '.join(sorted(found[n], reverse=True))}\n" for n in sorted(found))
        print(len(found), "pictures")
    if a.missing:
        missing()
    if a.check:
        sys.exit(bool(check()))
