#!/usr/bin/env python3
"""Check the event pictures against the region and era catalogue.

    python3 .claude/tools/event_pictures.py          # check; exit 1 on a finding
    python3 .claude/tools/event_pictures.py --fix    # also give pictures their new names in events and script
    python3 .claude/tools/event_pictures.py --table  # how many pictures each region and era has

The catalogue is docs/agents/areas/event-pictures.tsv, the rules are in docs/agents/areas/event-art.md.

Checks
  1. every file in gfx/event_pictures/cwp is named <region>_<era>_<subject>.dds and listed, and the other way round;
     a picture marked set_aside is not in the mod
  2. every picture an event shows exists (our paintings) or is listed (vanilla's and our videos)
  3. in an event with several event_image blocks, every block has a trigger, nothing follows 'always = yes', and the
     last block is 'always = yes' or, in older events, the opposite of another block

--fix is for branches made before 28 December 2026, which still say cwp_cabinet_table and so on. Run it after merging one.
"""
import argparse, collections, glob, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
FOLDER = "gfx/event_pictures/cwp/"
CATALOGUE = "docs/agents/areas/event-pictures.tsv"
REGIONS = ("europenorthamerica", "southamerica", "middleeast", "africa", "asia", "unspecific")
ERAS = ("early", "late", "modern")
# names used before 28 December 2026
OLD_NAMES = {
    "cwp_cabinet_table": "europenorthamerica_early_cabinet_table",
    "cwp_committee_hearing": "europenorthamerica_early_committee_hearing",
    "cwp_council_vote": "unspecific_early_council_vote",
    "cwp_coup_announcement": "southamerica_early_coup_announcement",
    "cwp_diplomatic_signing": "unspecific_early_diplomatic_signing",
    "cwp_flag_lowering": "africa_early_flag_lowering",
    "cwp_freighter_unloading": "europenorthamerica_early_freighter_unloading",
    "cwp_lone_gunman": "europenorthamerica_early_lone_gunman",
    "cwp_midnight_in_berlin": "europenorthamerica_early_midnight_in_berlin",
    "cwp_newspaper_office": "europenorthamerica_early_newspaper_office",
    "cwp_night_arrests": "europenorthamerica_early_night_arrests",
    "cwp_private_dinner": "europenorthamerica_early_private_dinner",
    "cwp_soldiers_and_crowd": "europenorthamerica_early_soldiers_and_crowd",
    "cwp_strike_meeting": "europenorthamerica_early_strike_meeting",
    "cwp_troops_moving_up": "europenorthamerica_early_troops_moving_up",
}


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return f.read()


def blocks(text, pattern):
    """(start line, body) of every block whose opening matches the pattern."""
    for m in re.finditer(pattern, text):
        depth = 0
        for i in range(m.end() - 1, len(text)):
            depth += (text[i] == "{") - (text[i] == "}")
            if depth == 0:
                yield text.count("\n", 0, m.start()) + 1, text[m.end():i]
                break


def is_default(images):
    """The last block is 'always = yes', or a negated trigger, or 'x = yes' after a block with 'x = no'."""
    last = next(blocks(images[-1], r"\btrigger\s*=\s*\{"))[1]
    if re.search(r"\balways\s*=\s*yes\b|\b(NOT|NOR|NAND)\b|=\s*no\b", last):
        return True
    return any(re.search(rf"\b{k}\s*=\s*no\b", b) for k in re.findall(r"(\w+)\s*=\s*yes\b", last) for b in images[:-1])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--table", action="store_true")
    a = ap.parse_args()
    os.chdir(ROOT)
    lines = read(CATALOGUE).splitlines()
    rows = [dict(zip(lines[0].split("\t"), l.split("\t"))) for l in lines[1:]]
    paintings = {r["picture"] for r in rows if r["kind"] == "painting"}
    videos = {r["picture"] for r in rows if r["kind"] == "video"}
    aside = {r["picture"] for r in rows if r["kind"] == "set_aside"}
    bad = []

    for r in rows:
        if r["region"] not in REGIONS or r["era"] not in ERAS + ("any", "victorian"):
            bad.append(f"{CATALOGUE}: {r['picture']}: unknown region or era")
        if r["kind"] in ("painting", "set_aside") and not r["picture"].startswith(f"{r['region']}_{r['era']}_"):
            bad.append(f"{CATALOGUE}: {r['picture']}: the name does not match its region and era")
    on_disk = {os.path.basename(p)[:-4] for p in glob.glob(FOLDER + "*.dds")}
    bad += [f"{FOLDER}{p}.dds: " + ("set aside, do not ship" if p in aside else f"not in {CATALOGUE}")
            for p in sorted(on_disk - paintings)]
    bad += [f"{CATALOGUE}: {p}: no such file in {FOLDER}" for p in sorted(paintings - on_disk)]

    for path in sorted(glob.glob("events/**/*.txt", recursive=True) + glob.glob("common/**/*.txt", recursive=True)):
        text = read(path)
        if a.fix and FOLDER + "cwp_" in text:
            new = re.sub(re.escape(FOLDER) + r"(cwp_\w+)\.dds", lambda m: FOLDER + OLD_NAMES.get(m[1], m[1]) + ".dds", text)
            if new != text:
                with open(path, "w", encoding="utf-8-sig", newline="") as f:
                    f.write(new)
                print(f"renamed pictures in {path}")
                text = new
        if "event_image" not in text and FOLDER not in text:
            continue
        text = re.sub(r"#[^\n]*", "", text)
        for m in re.finditer(re.escape(FOLDER) + r"(\w+)\.dds", text):
            if m[1] not in on_disk:
                hint = f" (now {OLD_NAMES[m[1]]}, run --fix)" if m[1] in OLD_NAMES else ""
                bad.append(f"{path}:{text.count(chr(10), 0, m.start()) + 1}: no picture {m[1]}{hint}")
        for line, body in blocks(text, r"(?m)^\w+\.\d+\s*=\s*\{"):
            images = [b for _, b in blocks(body, r"\bevent_image\s*=\s*\{")]
            if not re.search(r"(?m)^\t?hidden\s*=\s*yes", body):
                for v in re.findall(r'\bvideo\s*=\s*"?([\w.\-]+)', " ".join(images)):
                    if v not in videos:
                        bad.append(f"{path}:{line}: video {v} is not in {CATALOGUE}")
            if len(images) > 1:
                if not all(re.search(r"\btrigger\s*=", b) for b in images):
                    bad.append(f"{path}:{line}: several event_image blocks, one without a trigger")
                elif not is_default(images):
                    bad.append(f"{path}:{line}: the last event_image is not a default (always = yes)")
                if any(re.search(r"trigger\s*=\s*\{\s*always\s*=\s*yes\s*\}", b) for b in images[:-1]):
                    bad.append(f"{path}:{line}: an event_image follows the default (always = yes)")

    if a.table:
        n = collections.Counter((r["region"], r["era"]) for r in rows if r["kind"] == "painting")
        print(f"{'paintings':20}" + "".join(f"{e:>8}" for e in ERAS))
        for g in REGIONS:
            print(f"{g:20}" + "".join(f"{n[g, e]:8}" for e in ERAS))
    print("\n".join(bad) if bad else "event pictures: OK")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
