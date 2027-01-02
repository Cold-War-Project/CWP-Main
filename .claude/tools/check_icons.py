#!/usr/bin/env python3
"""Every building, company type, law and institution must have a picture of its own, made for this mod.

  python3 .claude/tools/check_icons.py            list what is missing, from vanilla, without a source, or shared
  python3 .claude/tools/check_icons.py --unused   also list pictures of these kinds nothing refers to

Exit code 1 when something needs a picture. How to make one: tools/icon_art/README.md.
"""
import collections
import csv
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
ICONS = "gfx/interface/icons/"
LOGOS = ICONS + "company_icons/"  # our badges, real logos, or the logos the game ships with
# buildings that share one picture on purpose
SHARED = {ICONS + "building_icons/st_lawrence_seaway.dds"}
HOW = {
    "building": "add it to \"buildings\" in tools/icon_art/photo_options.json and run tools/icon_art/building_icons.py",
    "law": "add it to tools/icon_art/law_glyphs.txt and run tools/icon_art/law_icons.py",
    "institution": "add it to tools/icon_art/law_glyphs.txt and run tools/icon_art/law_icons.py",
    "company": "add its logo to tools/icon_art/real_logos.tsv and run real_logos.py; for an invented firm run tools/icon_art/company_logos.py --add, edit the new row, then run it with the key",
}


def entries(folder, prefix):
    """(key, icon path or None) for every top-level object of a database folder"""
    for path in sorted((ROOT / folder).glob("*.txt")):
        text = re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))
        starts = list(re.finditer(rf"^(?:\w+:)?({prefix}\w+)\s*=\s*\{{", text, re.M))
        for i, m in enumerate(starts):
            body = text[m.end():starts[i + 1].start() if i + 1 < len(starts) else len(text)]
            icon = re.search(r'^\s*icon\s*=\s*"([^"]+)"', body, re.M)
            hidden = "bg_monuments_hidden" in body or (prefix == "law_" and not re.search(r"^\s*group\s*=", body, re.M))
            yield m[1], icon[1] if icon else None, hidden


def main():
    with open(ROOT / ICONS / "icon_sources.csv", encoding="utf-8", newline="") as f:
        sourced = {row["file"] for row in csv.DictReader(f)}
    findings = collections.defaultdict(list)
    users = collections.defaultdict(list)
    for kind, folder in (("building", "common/buildings"), ("company", "common/company_types"),
                         ("law", "common/laws"), ("institution", "common/institutions")):
        for key, icon, hidden in entries(folder, kind + "_"):
            if icon is None:
                if not hidden:
                    findings[kind].append(f"{key}: no icon line")
                continue
            if (kind, key) not in users[icon]:  # a law can be defined twice, once by REPLACE
                users[icon].append((kind, key))
            if kind == "company" and icon.startswith(LOGOS) and not icon.startswith(LOGOS + "cwp/"):
                continue  # a logo of the game's own, or a real one
            if not (ROOT / icon).is_file():
                findings[kind].append(f"{key}: {icon} is not in the mod (a vanilla picture, or missing)")
            elif kind == "company" and icon != f"{LOGOS}cwp/{key}.dds":
                findings[kind].append(f"{key}: uses {icon}, not a logo of its own")
            elif kind in ("building", "company") and icon not in sourced:
                findings[kind].append(f"{key}: {icon} has no row in icon_sources.csv (old placeholder art?)")
    for icon in sorted(sourced):
        if icon.startswith(LOGOS) and not (ROOT / icon).is_file():
            findings["company"].append(f"{icon} has a row in icon_sources.csv but no file")
    for icon, who in users.items():
        if len(who) > 1 and icon not in SHARED:
            findings[who[0][0]].append(f"{icon} is shared by " + ", ".join(k for _, k in who))
    for kind, lines in findings.items():
        print(f"{len(lines)} {kind} findings. To fix: {HOW[kind]}")
        print(*("  " + line for line in lines), sep="\n")
    if "--unused" in sys.argv:
        text = "\n".join(
            p.read_text(encoding="utf-8-sig", errors="ignore")
            for folder in ("common", "gui", "events", "gfx", "localization")
            for p in (ROOT / folder).rglob("*")
            if p.suffix in (".txt", ".gui", ".yml", ".asset", ".gfx")
        )
        for folder in ("building_icons", "company_icons", "law_icons", "institution_icons"):
            for p in sorted((ROOT / ICONS / folder).rglob("*.dds")):
                if p.name not in text:
                    print("unused:", p.relative_to(ROOT).as_posix())
    if not findings:
        print("Every building, company type, law and institution has its own picture.")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
