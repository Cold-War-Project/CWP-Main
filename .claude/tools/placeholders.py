#!/usr/bin/env python3
"""List the placeholder art and text that is still in the mod.

Reads docs/agents/placeholders/images.tsv and text.tsv. An item counts as replaced when its
picture or wording differs from the recorded sha1, or when it is gone, so nobody has to tick items off.
A moved picture also counts as replaced: update its path in images.tsv. A moved text key stays open.

    python3 .claude/tools/placeholders.py            # counts by kind and by file
    python3 .claude/tools/placeholders.py --list     # every item still open
    python3 .claude/tools/placeholders.py --shown    # only pictures shown in game (also with --list)
"""
import argparse
import collections
import csv
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "docs/agents/placeholders"
LOC_LINE = re.compile(r'^\s*([\w.\-\']+):\d*\s*"(.*)"')


def sha1(data):
    return hashlib.sha1(data).hexdigest()


def rows(name):
    with open(REGISTRY / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def loc_hashes():
    """Every wording of every key, whichever file it is in, so moving a key keeps its item open."""
    found = collections.defaultdict(set)
    for path in (ROOT / "localization/english").rglob("*.yml"):
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            match = LOC_LINE.match(line)
            if match:
                found[match[1]].add(sha1(match[2].encode()))
    return found


def open_images():
    for row in rows("images.tsv"):
        path = ROOT / row["path"]
        if path.is_file() and sha1(path.read_bytes()) == row["sha1"]:
            yield row


def open_text():
    hashes = loc_hashes()
    return [row for row in rows("text.tsv") if row["sha1"] in hashes.get(row["key"], ())]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--list", action="store_true", help="print every open item")
    parser.add_argument("--shown", action="store_true", help="only pictures shown in game, no text")
    args = parser.parse_args()

    images = [r for r in open_images() if not args.shown or r["shown_in_game"] == "yes"]
    text = [] if args.shown else open_text()
    print(f"images: {len(images)} open of {len(rows('images.tsv'))} listed")
    if args.list:
        for r in images:
            print(f"  {r['path']}")
    else:
        for kind, n in collections.Counter(r["kind"] for r in images).most_common():
            print(f"  {n:4} {kind}")
    if args.shown:
        return
    print(f"text: {len(text)} open of {len(rows('text.tsv'))} listed")
    if args.list:
        for r in text:
            print(f"  {r['file']} {r['key']}")
    else:
        for file, n in collections.Counter(r["file"] for r in text).most_common():
            print(f"  {n:4} {file}")


if __name__ == "__main__":
    main()
