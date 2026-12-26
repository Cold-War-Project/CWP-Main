#!/usr/bin/env python3
"""List modifiers that fade (is_decaying = yes) on a whole country.

A fading modifier changes a little every day, and the game then works out the country's modifiers again, with those of all its
states and buildings. See docs/agents/areas/performance-trade.md, "Fading country modifiers".

    python3 .claude/tools/check_fading.py [paths]      # default: common and events

Only a list to look through, not a test: it guesses the scope from the script around each modifier. Modifiers on states,
characters, movements and interest groups are cheap and left out.
"""
import glob
import os
import re
import sys

SMALL_SCOPES = re.compile(
    r"^(\w+:)?(ig:|\w*interest_group\w*$|\w*scope_state$|\w*neighbouring_state$|capital$|ruler$|\w*scope_character$|"
    r"\w*political_movement\w*$|scope:\w*(state|character|leader|movement|_ig)\w*$)")
CHEAP_FIELDS = {"interest", "character", "political"}
TOKEN = re.compile(r"([\w:.?$@\-]+)\s*\??=\s*\{|\{|\}|is_decaying\s*=\s*yes")


def read(path):
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        return re.sub(r"#[^\n]*", "", f.read())


def modifier_fields():
    """Static modifier -> the first words of its fields (country, state, building ...)."""
    out = {}
    for path in glob.glob("common/static_modifiers/*.txt"):
        for m in re.finditer(r"(?ms)^(?:\w+:)?(\w+)\s*=\s*\{(.*?)^\}", read(path)):
            out[m.group(1)] = {k.split("_")[0] for k in re.findall(r"(\w+)\s*=\s*-?[\d.]", m.group(2))}
    return out


def main():
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    files = []
    for path in sys.argv[1:] or ["common", "events"]:
        files += [path] if os.path.isfile(path) else glob.glob(path + "/**/*.txt", recursive=True)
    fields = modifier_fields()
    found = 0
    for path in sorted(files):
        text = read(path)
        if "is_decaying" not in text:
            continue
        stack = []
        for m in TOKEN.finditer(text):
            if m.group(0) == "}":
                if stack:
                    stack.pop()
            elif not m.group(0).startswith("is_decaying"):
                stack.append((m.group(1) or "", m.start()))
            elif stack:
                block = text[stack[-1][1]:text.find("}", m.end())]
                name = re.search(r"\bname\s*=\s*(\S+)", block)
                name = name.group(1) if name else "?"
                kinds = fields.get(name)
                if kinds and kinds <= CHEAP_FIELDS:
                    continue
                if any(SMALL_SCOPES.match(s) for s, _ in stack):
                    continue
                print(f"{path}:{text.count(chr(10), 0, m.start()) + 1}: {name}")
                found += 1
    print(f"\n{found} fading modifiers on countries")


if __name__ == "__main__":
    main()
