#!/usr/bin/env python3
"""Points decrees and new features at icons of their own, listed in docs/agents/feature-icons.tsv.

    python3 .claude/tools/point_icons.py                           # show what would change
    python3 .claude/tools/point_icons.py --write                   # change the icon and texture lines in common/
    python3 .claude/tools/point_icons.py --draw <game-icons checkout> [key ...]   # draw icons (needs tools/icon_art)

The features are on branches of their own, so a key that is not in the tree yet is only counted. Run --write again after
merging a feature. Running it twice changes nothing.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
TABLE = ROOT / "docs/agents/feature-icons.tsv"
ICONS = "gfx/interface/icons/"
# pixels and colour per folder; the names are those of tools/icon_art/glyph_icons.py
STYLE = {
    "decree": (128, "law"),
    "alert_icons": (100, "law"),
    "diplomatic_action_icons": (100, "treaty"),
    "diplomatic_treaties_articles_icons": (100, "treaty"),
    "law_icons": (304, "law"),
    "event_icons": (152, "base"),
}


def table():
    rows = {}
    for line in TABLE.read_text("utf-8").splitlines():
        if line and not line.startswith("#"):
            key, icon, glyph = (line.split("\t") + [""])[:3]
            rows[key] = (f"{ICONS}{icon}.dds", glyph)
    return rows


def draw(checkout, keys):
    sys.path.insert(0, str(ROOT / "tools/icon_art"))
    import glyph_icons
    import sources
    from to_dds import save
    rows = table()
    done = {}
    for key in keys or rows:
        path, glyph = rows[key]
        if not glyph or path in done:
            continue
        size, colour = STYLE[path[len(ICONS):].split("/")[0]]
        (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
        save(glyph_icons.render(glyph, colour, checkout, len(done), size), str(ROOT / path))
        done[path] = glyph
    sources.replace([r for p, g in done.items() for r in sources.glyph_rows(p, g, checkout)], list(done))
    print(f"{len(done)} icon(s) drawn")


def point(write):
    rows = table()
    changed = 0
    seen = set()
    defined = set()
    for f in sorted((ROOT / "common").rglob("*.txt")):
        old = f.read_bytes().decode("utf-8-sig")
        if not any(k in old for k in rows):
            continue
        key = None
        out = []
        for line in old.split("\n"):
            m = re.match(r"(?:\w+:)?(\w+)\s*=\s*\{", line)
            if m:
                key = m.group(1) if m.group(1) in rows else None
                defined |= {key} - {None}
            m = re.match(r'((?:\t| {4})(?:icon|texture)\s*=\s*)"?[^"\s]+"?(.*)$', line, re.S)
            if m and key:
                path = rows[key][0]
                seen.add(key)
                if not (ROOT / path).exists():
                    print(f"NO PICTURE {key}: {path}")
                else:
                    new = f'{m.group(1)}"{path}"{m.group(2)}'
                    if new != line:
                        changed += 1
                        print(f"{key} -> {path[len(ICONS):]}")
                    line = new
                key = None
            out.append(line)
        new = "\n".join(out)
        if write and new != old:
            bom = b"\xef\xbb\xbf" if f.read_bytes().startswith(b"\xef\xbb\xbf") else b""
            f.write_bytes(bom + new.encode())
    print(f"{changed} line(s) {'changed' if write else 'to change'}, {len(set(rows) - defined)} key(s) not in this tree")
    for key in sorted(defined - seen):
        print(f"NO ICON LINE {key}: add one to its definition")


if __name__ == "__main__":
    if "--draw" in sys.argv:
        args = sys.argv[sys.argv.index("--draw") + 1:]
        if not args:
            sys.exit("--draw needs the path of a game-icons checkout")
        draw(args[0], args[1:])
    else:
        point("--write" in sys.argv[1:])
