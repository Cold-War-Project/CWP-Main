#!/usr/bin/env python3
"""Names the artists of the outlines from game-icons.net (signs/glyphs*.tsv) in credits.txt. Run it after adding one."""
import collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
PEOPLE = {"andymeneely": "Andy Meneely"}  # the rest follow from the names in the addresses
HEAD, NEXT = "$TITLE_PROJECT_WAR_ROOM_SOURCES$", "$TITLE_PROJECT_FLAG_SOURCES$"
INTRO = ("Outlines in the signs of the war room look from https://game-icons.net, recoloured, cut and combined. "
         "Licence: CC BY 3.0, https://creativecommons.org/licenses/by/3.0/")

outlines = collections.defaultdict(set)
for table in sorted((HERE / "signs").glob("glyphs*.tsv")):
    for line in table.read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            name, author = line.split("\t")[:2]
            outlines[PEOPLE.get(author, author.replace("-", " ").title())].add(name)
block = [HEAD, INTRO] + [f"{a}: " + ", ".join(sorted(n)) for a, n in sorted(outlines.items(), key=lambda x: (-len(x[1]), x[0]))]

path = HERE.parents[1] / "credits.txt"
text = path.read_bytes().decode("utf-8-sig")
nl = "\r\n" if "\r\n" in text else "\n"
start, end = text.index(HEAD), text.index(NEXT)
path.write_bytes((text[:start] + nl.join(block) + nl * 2 + text[end:]).encode("utf-8-sig"))
print({a: len(n) for a, n in outlines.items()})
