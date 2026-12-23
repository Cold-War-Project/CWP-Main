#!/usr/bin/env python3
"""Apply the mining rework's downstream recipe changes to consumer production methods.

Reads tools/mining/recipes.json and patches goods inputs and outputs of the
listed production methods IN PLACE, then rewrites each changed PM's
"# balance:" comment from the new numbers. Re-runnable: every change names the
value it expects to find ("from") and the value it writes ("to"); a value that
already equals "to" is left alone, a value that is neither stops the run so a
rebase that touched the same line is noticed instead of overwritten.

Only `goods_input_*_add` / `goods_output_*_add` lines inside a PM's
building_modifiers workforce_scaled block are touched. unlocking_technologies,
employment and every other line stay as they are.

    python3 -I tools/mining/gen_recipes.py            # apply
    python3 -I tools/mining/gen_recipes.py --check    # report what would change, exit 1 if anything
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ladder_check as L  # noqa: E402

GOODS_LINE = re.compile(r"^(\s*)goods_(input|output)_([a-z_]+?)_add\s*=\s*(-?[\d.]+)(.*)$")
EMP_LINE = re.compile(r"^\s*building_employment_[a-z_]+_add\s*=\s*(-?[\d.]+)")
BAL_LINE = re.compile(r"^(\s*)# balance: inputs [^;]*; (outputs [^;]*|[^;]*construction point[^;]*)(;.*)?$")


def fnum(v):
    v = float(v)
    return str(int(v)) if v == int(v) else ("%g" % v)


def find_block(lines, start, opener):
    """Index range [a, b] of the block whose header line matches opener, searching from start.
    b is the line holding the closing brace."""
    for i in range(start, len(lines)):
        if re.match(opener, lines[i]):
            depth = 0
            for j in range(i, len(lines)):
                code = lines[j].split("#", 1)[0]
                depth += code.count("{") - code.count("}")
                if depth == 0:
                    return i, j
            raise ValueError("unbalanced block at line %d" % (i + 1))
    return None


def pm_range(lines, pm):
    r = find_block(lines, 0, r"^%s\s*=\s*\{" % re.escape(pm))
    if not r:
        raise KeyError(pm)
    return r


def wf_range(lines, a, b):
    bm = find_block(lines, a, r"^\s*building_modifiers\s*=\s*\{")
    if not bm or bm[1] > b:
        raise ValueError("no building_modifiers")
    wf = find_block(lines, bm[0] + 1, r"^\s*workforce_scaled\s*=\s*\{")
    if not wf or wf[1] > bm[1]:
        raise ValueError("no building_modifiers.workforce_scaled")
    return wf


def eol_of(line):
    return "\r\n" if line.endswith("\r\n") else "\n"


def apply_pm(lines, ch, costs, problems, dry):
    """Patch one PM. Returns list of (good, old, new) actually changed."""
    pm = ch["pm"]
    a, b = pm_range(lines, pm)
    wa, wb = wf_range(lines, a, b)
    # guard: the goods must not be set in other blocks of the PM
    for i in range(a, b + 1):
        if wa <= i <= wb:
            continue
        m = GOODS_LINE.match(lines[i].rstrip("\r\n"))
        if m and ("%s:%s" % (m.group(2), m.group(3))) in ch["goods"]:
            problems.append("%s: %s set outside workforce_scaled (line %d)" % (pm, m.group(3), i + 1))
            return []
    present = {}
    for i in range(wa + 1, wb):
        m = GOODS_LINE.match(lines[i].rstrip("\r\n"))
        if m:
            present["%s:%s" % (m.group(2), m.group(3))] = (i, float(m.group(4)))
    changed = []
    edits = []  # (index, new_line or None to delete)
    inserts = []
    indent = "\t\t\t"
    eol = eol_of(lines[wa])
    for key, (frm, to) in ch["goods"].items():
        side, good = key.split(":")
        if good not in costs:
            problems.append("%s: good %s not in common/goods" % (pm, good))
            continue
        cur = present.get(key)
        curv = cur[1] if cur else 0.0
        if abs(curv - to) < 1e-9:
            continue
        # a later entry for the same PM and good (a later pass) starts from this entry's "to":
        # a value that pass already wrote belongs to it
        if any(abs(curv - v) < 1e-9 for v in ch.get("_later", {}).get(key, ())):
            continue
        if abs(curv - frm) > 1e-9:
            problems.append("%s: %s is %s, expected %s (from) or %s (to); rebase changed it?"
                            % (pm, key, fnum(curv), fnum(frm), fnum(to)))
            continue
        changed.append((key, curv, to))
        if cur:
            i = cur[0]
            m = GOODS_LINE.match(lines[i].rstrip("\r\n"))
            indent = m.group(1)
            if to == 0:
                edits.append((i, None))
            else:
                edits.append((i, "%sgoods_%s_%s_add = %s%s%s" % (m.group(1), side, good, fnum(to), m.group(5), eol_of(lines[i]))))
        else:
            inserts.append((side, good, to))
    if not changed or dry:
        return changed
    for i, new in edits:
        lines[i] = new
    # insert new goods lines after the last goods line of the same side (inputs before outputs)
    for side, good, to in inserts:
        last_same, last_input = None, None
        for i in range(wa + 1, wb):
            if lines[i] is None:
                continue
            m = GOODS_LINE.match(lines[i].rstrip("\r\n"))
            if m:
                indent = m.group(1)
                if m.group(2) == side:
                    last_same = i
                if m.group(2) == "input":
                    last_input = i
        pos = last_same if last_same is not None else (last_input if last_input is not None else wa)
        lines.insert(pos + 1, "%sgoods_%s_%s_add = %s%s" % (indent, side, good, fnum(to), eol))
        wb += 1
        b += 1
    # drop deleted lines
    keep = [x for x in lines[a:b + 1] if x is not None]
    lines[a:b + 1] = keep
    return changed


def rebalance_comment(lines, pm, costs):
    a, b = pm_range(lines, pm)
    wa, wb = wf_range(lines, a, b)
    ins, outs = [], []
    for i in range(wa + 1, wb):
        m = GOODS_LINE.match(lines[i].rstrip("\r\n"))
        if m:
            (ins if m.group(2) == "input" else outs).append((m.group(3), float(m.group(4))))
    emp = 0.0
    for i in range(a, b + 1):
        m = EMP_LINE.match(lines[i])
        if m:
            emp += float(m.group(1))
    vin = sum(v * costs[g] for g, v in ins)
    vout = sum(v * costs[g] for g, v in outs)

    def terms(lst):
        return " + ".join("%s %sx%s" % (g, fnum(v), fnum(costs[g])) for g, v in lst) or "none"

    for i in range(wa + 1, wb):
        raw = lines[i]
        m = BAL_LINE.match(raw.rstrip("\r\n"))
        if not m:
            continue
        tail = m.group(3) or ""
        mid = m.group(2)
        if mid.startswith("outputs"):
            mid = "outputs %s (%s)" % (fnum(vout), terms(outs))
            tail = re.sub(r"weekly productivity( per worker removed)? -?[\d.]+",
                          lambda mm: "weekly productivity%s %.3f" % (
                              mm.group(1) or "", ((vout - vin) / abs(emp)) if emp else 0.0),
                          tail)
        else:
            pts = re.search(r"(\d+) construction point", mid)
            mid = re.sub(r"\d+ goods per point",
                         lambda mm: "%d goods per point" % round(vin / float(pts.group(1))), mid)
        lines[i] = "%s# balance: inputs %s (%s); %s%s%s" % (m.group(1), fnum(vin), terms(ins), mid, tail, eol_of(raw))
        return True
    return False


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=".")
    ap.add_argument("--spec", default=os.path.join(HERE, "recipes.json"))
    ap.add_argument("--check", action="store_true", help="do not write; exit 1 if anything would change")
    args = ap.parse_args(argv)
    spec = json.load(open(args.spec, encoding="utf-8"))
    db = L.load_db(args.root)
    costs = {g: d["cost"] for g, d in db["goods"].items()}
    problems = []
    # every PM must exist, in the file named, and be used by the building named
    users = {}
    for bk, bd in db["buildings"].items():
        for g in bd["pmgs"]:
            for p in db["pmgs"].get(g, {}).get("pms", []):
                users.setdefault(p, set()).add(bk)
    for ch in spec["changes"]:
        if ch["pm"] not in db["pms"]:
            problems.append("%s: PM not defined" % ch["pm"])
        elif db["pms"][ch["pm"]]["file"] != ch["file"]:
            problems.append("%s: defined in %s, spec says %s" % (ch["pm"], db["pms"][ch["pm"]]["file"], ch["file"]))
        if ch["building"] not in users.get(ch["pm"], ()):
            problems.append("%s: not used by %s" % (ch["pm"], ch["building"]))
        if db["buildings"].get(ch["building"], {}).get("is_mining"):
            problems.append("%s: %s is an extraction building; out of scope" % (ch["pm"], ch["building"]))
    if problems:
        print("\n".join(problems))
        return 2
    # several entries may change the same PM and good in turn (a later pass lists the earlier "to" as its
    # "from"); each entry accepts the values later entries write, and they run in spec order
    for i, ch in enumerate(spec["changes"]):
        later = {}
        for nxt in spec["changes"][i + 1:]:
            if nxt["pm"] != ch["pm"]:
                continue
            for key, (frm, to) in nxt["goods"].items():
                if key in ch["goods"]:
                    if abs(frm - ch["goods"][key][1]) > 1e-9:
                        problems.append("%s: %s chained entry starts at %s, earlier entry ends at %s"
                                        % (ch["pm"], key, fnum(frm), fnum(ch["goods"][key][1])))
                    later.setdefault(key, set()).add(to)
        ch["_later"] = later
    if problems:
        print("\n".join(problems))
        return 2
    by_file = {}
    for ch in spec["changes"]:
        by_file.setdefault(ch["file"], []).append(ch)
    total = 0
    for f, chs in sorted(by_file.items()):
        path = os.path.join(args.root, f)
        with open(path, encoding="utf-8-sig", newline="") as fh:
            text = fh.read()
        lines = text.splitlines(keepends=True)
        for ch in chs:
            ch["goods"] = {k: tuple(v) for k, v in ch["goods"].items()}
            done = apply_pm(lines, ch, costs, problems, args.check)
            for key, old, new in done:
                print("%s %s: %s %s -> %s" % (f, ch["pm"], key, fnum(old), fnum(new)))
            total += len(done)
            # only a PM this run changed gets its comment rewritten: later passes (labour density,
            # construction tools) own the comments of PMs that are already at "to"
            if done and not args.check:
                rebalance_comment(lines, ch["pm"], costs)
        new_text = "".join(lines)
        for t in spec.get("text", []):
            if t["file"] == f and t["old"] in new_text:
                if args.check:
                    total += 1
                    print("%s: text %r would change" % (f, t["old"]))
                else:
                    new_text = new_text.replace(t["old"], t["new"])
        if not args.check and new_text != text:
            with open(path, "w", encoding="utf-8-sig", newline="") as fh:
                fh.write(new_text)
    if problems:
        print("\n".join(problems))
        return 2
    print("%d goods values %s" % (total, "would change" if args.check else "changed"))
    return 1 if (args.check and total) else 0


if __name__ == "__main__":
    sys.exit(main())
