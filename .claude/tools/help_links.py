#!/usr/bin/env python3
"""Links a feature's own text to its help entry (common/game_concepts/cwp_help_*.txt).

    python3 .claude/tools/help_links.py            # show what would change
    python3 .claude/tools/help_links.py --write    # change the localization files

docs/agents/help-links.tsv lists: localization key, phrase in its text, concept key. The features are on branches of their
own, so a row waits until both its text and its concept are in the tree. Run it again after merging a feature. A row whose
text already links the concept is left alone, so running it twice changes nothing.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
TABLE = ROOT / "docs/agents/help-links.tsv"
LINE = re.compile(r'^( *([\w.\-]+):\d* ")(.*)("\s*(?:#.*)?)$')


def link(text, phrase, concept):
    """The text with the first free occurrence of phrase linked, or None if there is none."""
    # Parts in [...], $...$ and after # are data functions, references and format tags: never touch those.
    parts = re.split(r"(\[[^\]]*\]|\$[^$]*\$|#\S+)", text)
    for i in range(0, len(parts), 2):
        if phrase in parts[i]:
            parts[i] = parts[i].replace(phrase, f"[Concept('{concept}', '{phrase}')]", 1)
            return "".join(parts)
    return None


def main():
    write = "--write" in sys.argv[1:]
    concepts = set()
    for f in (ROOT / "common/game_concepts").glob("*.txt"):
        concepts |= set(re.findall(r"^(concept_\w+)\s*=", f.read_text("utf-8-sig"), re.M))
    rows = {}
    for n, line in enumerate(TABLE.read_text("utf-8").splitlines(), 1):
        if not line or line.startswith("#"):
            continue
        key, phrase, concept = line.split("\t")
        if "'" in phrase:
            sys.exit(f"{TABLE.name}:{n}: an apostrophe would end the link's text early")
        if concept in concepts:
            rows.setdefault(key, []).append((phrase, concept))
    changed = 0
    gone = []
    for f in sorted((ROOT / "localization/english").rglob("*_l_english.yml")):
        raw = f.read_bytes().decode("utf-8-sig")
        out = []
        for line in raw.split("\n"):
            m = LINE.match(line.rstrip("\r"))
            if m and m.group(2) in rows:
                text = m.group(3)
                for phrase, concept in rows[m.group(2)]:
                    if f"'{concept}'" in text:
                        continue
                    new = link(text, phrase, concept)
                    if new is None:
                        gone.append(f"{m.group(2)} does not say '{phrase}' (feature not merged, or reworded)")
                        continue
                    text = new
                    changed += 1
                    print(f"{m.group(2)}: {phrase} -> {concept}")
                end = "\r" if line.endswith("\r") else ""
                line = m.group(1) + text + m.group(4) + end
            out.append(line)
        new = "\n".join(out)
        if write and new != raw:
            f.write_bytes(b"\xef\xbb\xbf" + new.encode("utf-8"))
    print(f"{changed} link(s) {'written' if write else 'to write'}")
    for g in gone:
        print("WAITS", g)
    return 0


if __name__ == "__main__":
    sys.exit(main())
