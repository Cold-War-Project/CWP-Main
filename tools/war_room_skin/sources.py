#!/usr/bin/env python3
"""Whose work is in the war room look: the table beside the skin's icons, and its part of credits.txt.

    CWP_ICONS=<folder> python3 sources.py      after a glyph was added or build.py repainted icons of the mod

Two kinds of outside work are in the skin: outlines from game-icons.net (signs/glyphs*.tsv), and what
look/mod_icons.py repaints, whose artists are taken from the table of tools/icon_art.
"""
import collections
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE / "look")]

import mod_icons  # noqa: E402

SKIN, PLAIN = "gfx/skins/cwp_war_room/", "gfx/interface/"
TABLE = ROOT / SKIN / "icons/icon_sources.csv"
PEOPLE = {"andymeneely": "Andy Meneely"}  # the rest follow from the names in the addresses
HEAD, NEXT = "$TITLE_PROJECT_WAR_ROOM_SOURCES$", "$TITLE_PROJECT_FLAG_SOURCES$"


def person(name):
    return PEOPLE.get(name, name.replace("-", " ").title())


def repainted():
    """The rows of the originals, under the names that their second versions have in the skin."""
    rows = {}
    for root in mod_icons.ROOTS[::-1]:
        table = Path(root, PLAIN, "icons/icon_sources.csv")
        if table.exists():
            with open(table, encoding="utf-8-sig", newline="") as f:
                new = collections.defaultdict(list)
                for r in csv.DictReader(f):
                    new[r["file"].removeprefix(PLAIN)].append(r)
                rows.update(new)
    signs = {n for names in mod_icons.GLYPHS.values() for n in names}
    out = []
    for name in sorted(signs | set(mod_icons.SCENES) | set(mod_icons.OWN)):
        found = rows.get(name, [])
        if name in mod_icons.OWN:  # the goods on these are our own (goods_models.py)
            found = [r for r in found if not r["changes"].startswith("object")]
        if not found and name not in signs:
            print("no source known:", name)
        how = "redrawn as a flat sign" if name in signs else "made black and white"
        out += [{**r, "file": SKIN + name, "changes": f"{r['changes']}; {how}"} for r in found]
    return out


def credits(rows):
    outlines, photos = collections.defaultdict(set), collections.defaultdict(set)
    for table in sorted((HERE / "signs").glob("glyphs*.tsv")):
        for line in table.read_text(encoding="utf-8").splitlines():
            if line and not line.startswith("#"):
                name, author = line.split("\t")[:2]
                outlines[person(author)].add(name)
    for r in rows:
        if "game-icons.net" in r["source"]:
            outlines[person(r["author"].lower())].add(r["original"])
        elif r["licence"].startswith(("CC BY", "Attribution")):
            photos[r["author"]].add((r["original"].rsplit(".", 1)[0].replace("_", " "), r["licence"]))
    block = [HEAD,
             "Outlines in the signs of the war room look from https://game-icons.net, recoloured, cut and combined. Licence: CC BY 3.0, https://creativecommons.org/licenses/by/3.0/"]
    block += [f"{a}: " + ", ".join(sorted(n)) for a, n in sorted(outlines.items(), key=lambda x: (-len(x[1]), x[0]))]
    block += ["Pictures of buildings in the war room look from photographs on https://commons.wikimedia.org, cropped, repainted, made black and white, most with a new sky. The licence texts are at https://creativecommons.org/licenses/. "
              f"Public domain and CC0 pictures are listed in {SKIN}icons/icon_sources.csv."]
    block += [f"{a}: " + "; ".join(f'"{t}" ({l})' for t, l in sorted(v)) for a, v in sorted(photos.items(), key=lambda x: x[0].lower())]

    path = ROOT / "credits.txt"
    text = path.read_bytes().decode("utf-8-sig")
    nl = "\r\n" if "\r\n" in text else "\n"
    start, end = text.index(HEAD), text.index(NEXT)
    path.write_bytes((text[:start] + nl.join(block) + nl * 2 + text[end:]).encode("utf-8-sig"))


def main():
    rows = repainted()
    if not rows:
        raise SystemExit("no originals found: name the folder with the icons of the mod in CWP_ICONS")
    with open(TABLE, "w", encoding="utf-8", newline="") as f:
        table = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        table.writeheader()
        table.writerows(rows)
    credits(rows)
    print(len(rows), "rows for", len({r["file"] for r in rows}), "pictures")


if __name__ == "__main__":
    main()
