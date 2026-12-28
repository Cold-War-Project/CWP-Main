#!/usr/bin/env python3
"""Check the event pictures against the region and era catalogue.

    python3 .claude/tools/event_pictures.py          # check; exit 1 on a finding
    python3 .claude/tools/event_pictures.py --fix    # also give pictures their new names in events and script
    python3 .claude/tools/event_pictures.py --table  # how many pictures each region and era has

The catalogue is docs/agents/areas/event-pictures.tsv, the rules are in docs/agents/areas/event-art.md.

Checks
  1. every file in gfx/event_pictures/cwp is named <region>_<era>_<subject>.dds and listed, and the other way round
  2. every picture an event shows exists (our paintings) or is listed (vanilla's and our videos)
  3. in an event with several event_image blocks, every block has a trigger, and nothing follows 'always = yes'

--fix is for branches made before 28 December 2026, which still say cwp_cabinet_table and so on. Run it after merging one.
"""
import argparse, collections, glob, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
FOLDER = "gfx/event_pictures/cwp/"
CATALOGUE = "docs/agents/areas/event-pictures.tsv"
REGIONS = ("europenorthamerica", "southamerica", "middleeast", "africa", "asia", "unspecific")
ERAS = ("early", "late", "modern")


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
    old = {"cwp_" + p.split("_", 2)[2]: p for p in paintings}
    bad = []

    for r in rows:
        if r["region"] not in REGIONS or r["era"] not in ERAS + ("any", "victorian"):
            bad.append(f"{CATALOGUE}: {r['picture']}: unknown region or era")
        if r["kind"] == "painting" and not r["picture"].startswith(f"{r['region']}_{r['era']}_"):
            bad.append(f"{CATALOGUE}: {r['picture']}: the name does not match its region and era")
    on_disk = {os.path.basename(p)[:-4] for p in glob.glob(FOLDER + "*.dds")}
    bad += [f"{FOLDER}{p}.dds: not in {CATALOGUE}" for p in sorted(on_disk - paintings)]
    bad += [f"{CATALOGUE}: {p}: no such file in {FOLDER}" for p in sorted(paintings - on_disk)]

    for path in sorted(glob.glob("events/**/*.txt", recursive=True) + glob.glob("common/**/*.txt", recursive=True)):
        text = read(path)
        if a.fix and FOLDER + "cwp_" in text:
            new = re.sub(re.escape(FOLDER) + r"(cwp_\w+)\.dds", lambda m: FOLDER + old.get(m[1], m[1]) + ".dds", text)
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
                hint = f" (now {old[m[1]]}, run --fix)" if m[1] in old else ""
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
