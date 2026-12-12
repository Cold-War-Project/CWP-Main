"""Part 2 of the labour-density rule: the wage channel ("labor-intensive methods"), as rung -1 of the automation ladder.

  python3 -m tools.labour_density addon --w0 W0 [--write]

Generates, from the class table (classes.tsv, addon = yes) and the measured W0 (step 0(a): the median laborer wage
in below-median GDP-per-head countries at 1946.10, salary_rate / 10,000 a worker-week):

  common/production_methods/14_labour_intensity.txt         pm_labour_intensive_l / _m / _k (one per class, shared by
                                                             every group of the class) and pm_standard_staffing
                                                             (empty, is_default = yes)
  common/production_method_groups/14_labour_intensity.txt   pmg_staffing_<building>: [labour PM, pm_standard_staffing]
                                                             for each add-on building that has no automation group
  localization/english/cwp/production_methods/cwp_labour_intensity_l_english.yml
  and edits the hand-written files (rerunnable):
    - each automation group of an add-on building (common/production_method_groups/*.txt) gets its class's labour PM as
      FIRST entry, ahead of pm_no_automation (the rung -1: the inverse of automation); pm_no_automation carries
      is_default = yes (hand-written, 01_industry.txt) so it stays the group's default (without it the first PM is);
    - each add-on building without an automation group gets pmg_staffing_<building> as its last group;
    - the retired pmg_labour_intensity_* references are removed from the buildings.
  An automation group used by a building outside its class (or without the add-on) is an error: split it first.

Per class: dN = lambda x class headcount extra laborers a level; w* = mult x W0 (above it the PM loses money);
t = dN x w* / M as building_throughput_add, capped at 0.5 x lambda (the extra hands' marginal product is at most half
the average). No goods, no tech or law gate. M (MARGIN) is the class's market margin (goods_sales - goods_cost, what
throughput multiplies) a fully staffed level at throughput 1, i.e. net of economy of scale, measured on a post-rule save
by `python3 -m tools.labour_density margins SAVE`. A building breaks even at t x its own margin / dN, so the class w*
holds at the class's average margin. Until 2026-12 M was the base-price 1,500 (the rule's VA target).

AI: player-only. The PM carries ai_value = 1, below the engine's default (~1000 for an unscripted PM, see
docs/agents/areas/labour-density.md) so the AI does not pick it; player-only per D20. The automation groups have no
ai_selection (the default, most_profitable); the staffing groups say most_profitable as the retired groups did. The
AI's PM score counts goods and wages, not building throughput modifiers (1946.7 console probe) and penalises a change
in employment, so it does not move to the extra hands (decision D20).
"""
from __future__ import annotations

import os
import re

from . import rules as R

LAMBDA = {"L": 0.5, "M": 0.4, "K": 0.3}
WSTAR = {"L": 2.0, "M": 1.6, "K": 1.25}
# `margins` on the 1946.7.1 save of build dc2acf596 (production methods and buildings as CWP2's labour-density rule).
# Tied to that save; W0 (--w0, 0.0179) is the 1946.10 calibration's. Remeasure both together when the economy changes.
MARGIN = {"L": 1321.0, "M": 1487.0, "K": 1182.0}
PMG_FILE = "common/production_method_groups/14_labour_intensity.txt"
PM_FILE = "common/production_methods/14_labour_intensity.txt"
LOC_FILE = "localization/english/cwp/production_methods/cwp_labour_intensity_l_english.yml"
DEFAULT_PM = "pm_standard_staffing"
GROUP_TEX = "gfx/interface/icons/generic_icons/mixed_icon_base.dds"
DEFAULT_TEX = "gfx/interface/icons/production_method_icons/standard_labor.dds"
ADDON_TEX = "gfx/interface/icons/production_method_icons/home_workshops.dds"


def pm(c):
    return f"pm_labour_intensive_{c.lower()}"


def staffing_group(building):
    return f"pmg_staffing_{building.replace('building_', '')}"


RETIRED_GROUP = re.compile(r"^[ \t]*pmg_labour_intensity_[lmk][ \t]*\r?\n", re.M)
# Large negative base, not a small positive one. The engine scores a PM as (ai_value + profit...) x 0.75 stickiness x 1/(1+2*lambda).
# When the score is negative those multipliers shrink it toward zero, so in a loss-making building a small ai_value lets the rung win.
# A negative score times the penalty multipliers goes toward zero, so the base must be far below any plausible deficit: the max weekly
# deficit at start is about 137k (standard near -2.5e5), and the rung's final score is at most about -1.4e7. Player-only per D20.
AI_VALUE = -100000000


def numbers(w0):
    out = {}
    for c in "LMK":
        dn = LAMBDA[c] * R.HEADCOUNT[c]
        ws = WSTAR[c] * w0
        m = MARGIN[c]
        t = min(round(dn * ws / m, 3), 0.5 * LAMBDA[c])
        out[c] = dict(dn=dn, ws=ws, t=t, m=m, cap=0.5 * LAMBDA[c])
    return out


# ---------------------------------------------------------------- building and group files
def _read(path):
    raw = open(path, "rb").read()
    return raw, raw.decode("utf-8-sig")


def _write(path, raw, text):
    out = text.encode("utf-8")
    if raw.startswith(b"\xef\xbb\xbf"):
        out = b"\xef\xbb\xbf" + out
    open(path, "wb").write(out)


def scan_buildings(root, classes):
    """{building: (file, [its production_method_groups])} for every building."""
    out = {}
    d = os.path.join(root, "common/buildings")
    for f in sorted(os.listdir(d)):
        if not f.endswith(".txt"):
            continue
        _, text = _read(os.path.join(d, f))
        heads = list(re.finditer(r"^(building_\w+)\s*=\s*\{", text, re.M))
        for k, m in enumerate(heads):
            end = heads[k + 1].start() if k + 1 < len(heads) else len(text)
            lm = re.compile(r"production_method_groups\s*=\s*\{([^}]*)\}").search(text, m.end(), end)
            if lm:
                out[m.group(1)] = (os.path.join(d, f), lm.group(1).split())
    return out


def plan_layout(root, classes):
    """-> (automation, plain): automation = {group: class} for add-on buildings with an automation group,
    plain = {building: class} for those without. Fails when an automation group has a user outside its class."""
    blds = scan_buildings(root, classes)
    automation, plain, owner = {}, {}, {}
    for b, c in sorted(classes.items()):
        if c["addon"] != "yes":
            continue
        if b not in blds:
            raise SystemExit(f"{b}: not a building")
        autos = [g for g in blds[b][1] if "automation" in g]
        if len(autos) > 1:
            raise SystemExit(f"{b}: more than one automation group {autos}")
        if autos:
            automation[autos[0]] = c["class"]
            owner[autos[0]] = b
        else:
            plain[b] = c["class"]
    for g, c in automation.items():
        users = sorted(b for b, (_, gl) in blds.items() if g in gl)
        bad = [u for u in users if u != owner[g] and not (classes.get(u, {}).get("addon") == "yes" and classes[u]["class"] == c)]
        if bad:
            raise SystemExit(f"{g} (class {c}) is also used by {bad}: split it into per-building groups first")
    return automation, plain, blds


def edit_buildings(root, plain, blds, write):
    """Drop the retired groups; give each building in `plain` its staffing group (last)."""
    done = []
    files = sorted({f for f, _ in blds.values()})
    for path in files:
        raw, text = _read(path)
        new = RETIRED_GROUP.sub("", text)
        for b in plain:
            if blds[b][0] != path:
                continue
            m = re.search(r"^%s\s*=\s*\{" % re.escape(b), new, re.M)
            lm = re.compile(r"(production_method_groups\s*=\s*\{)([^}]*)(\})").search(new, m.end())
            if staffing_group(b) in lm.group(2):
                continue
            body = lm.group(2)
            nl = "\r\n" if "\r\n" in body else "\n"
            ind = re.search(r"\n([ \t]*)\S", body).group(1)
            stripped = body.rstrip(" \t")
            new = new[:lm.start(2)] + stripped + f"{ind}{staffing_group(b)}{nl}" + body[len(stripped):] + new[lm.end(2):]
            done.append(b)
        if new != text and write:
            _write(path, raw, new)
    return done


def ensure_default(root, write, pm_name="pm_no_automation", rel="common/production_methods/01_industry.txt"):
    """Make sure `pm_name` carries is_default = yes in the hand-written file (the tools that rebuild the file drop it).
    Idempotent. Returns True when the key had to be added."""
    path = os.path.join(root, rel)
    raw, text = _read(path)
    m = re.search(r"^%s\s*=\s*\{" % re.escape(pm_name), text, re.M)
    if not m:
        raise SystemExit(f"{pm_name}: not found in {rel}")
    depth, i = 1, m.end()
    while depth:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    body = text[m.end():i - 1]
    if re.search(r"^[ \t]*is_default\s*=\s*yes", body, re.M):
        return False
    nl = "\r\n" if "\r\n" in body else "\n"
    new = text[:m.end()] + f"{nl}\t# the default of every group that lists the labour-intensive rung first{nl}\tis_default = yes" + text[m.end():]
    if write:
        _write(path, raw, new)
    return True


def edit_automation_groups(root, automation, write):
    """Put the class's labour PM first in each automation group."""
    d = os.path.join(root, "common/production_method_groups")
    todo, done = dict(automation), []
    for f in sorted(os.listdir(d)):
        if not f.endswith(".txt") or f == os.path.basename(PMG_FILE):
            continue
        path = os.path.join(d, f)
        raw, text = _read(path)
        new = text
        for g, c in list(todo.items()):
            m = re.search(r"^%s\s*=\s*\{" % re.escape(g), new, re.M)
            if not m:
                continue
            del todo[g]
            lm = re.compile(r"(production_methods\s*=\s*\{)([ \t]*\r?\n)([ \t]*)(\S+)").search(new, m.end())
            if lm.group(4) == pm(c):
                continue
            if lm.group(4).startswith("pm_labour_intensive_"):
                raise SystemExit(f"{g}: first PM {lm.group(4)} is another class's labour rung")
            new = new[:lm.start(4)] + pm(c) + lm.group(2) + lm.group(3) + new[lm.start(4):]
            done.append(g)
        if new != text and write:
            _write(path, raw, new)
    if todo:
        raise SystemExit(f"automation groups not found: {sorted(todo)}")
    return done


# ---------------------------------------------------------------- generated files
def render(w0, classes, plain):
    n = numbers(w0)
    head = ("# Cold War Project: labor-intensive methods, the labour-density rule's wage channel "
            "(docs/agents/areas/labour-density.md).\n"
            "# Generated by `python3 -m tools.labour_density addon --w0 %s --write`; edit tools/labour_density, "
            "not this file.\n" % w0)
    g = [head, "# Buildings with an add-on but no automation group: [labour rung, standard staffing]. The other add-on\n"
               "# buildings carry the same PM as the first entry of their automation group.\n"]
    for b, c in sorted(plain.items()):
        g.append(f"{staffing_group(b)} = {{\n\ttexture = \"{GROUP_TEX}\"\n\tai_selection = most_profitable\n"
                 f"\tproduction_methods = {{\n\t\t{pm(c)}\n\t\t{DEFAULT_PM}\n\t}}\n}}\n")
    p = [head, f"# the default of every staffing group: no extra hands\n"
               f"{DEFAULT_PM} = {{\n\ttexture = \"{DEFAULT_TEX}\"\n\tis_default = yes\n}}\n"]
    for c in "LMK":
        x = n[c]
        users = sorted(b for b, y in classes.items() if y["class"] == c and y["addon"] == "yes")
        p.append(
            f"# class {c}: {', '.join(u.replace('building_', '') for u in users)}\n"
            f"{pm(c)} = {{\n\ttexture = \"{ADDON_TEX}\"\n\tai_value = {AI_VALUE}\n\tbuilding_modifiers = {{\n"
            f"\t\t# balance: class {c} ({R.HEADCOUNT[c]:,} jobs a level): +{x['dn']:g} laborers (lambda {LAMBDA[c]}); "
            f"throughput t = {x['dn']:g} x w* {x['ws']:.4f} / market margin a level {x['m']:g} = {x['t']:g} (cap 0.5 lambda = "
            f"{x['cap']:g}); w* = {WSTAR[c]:g} x W0 {w0} (median laborer wage, below-median GDP-per-head countries, "
            f"1946.10 calibration): pays below w*, loses above it\n"
            f"\t\tlevel_scaled = {{\n\t\t\tbuilding_employment_laborers_add = {x['dn']:g}\n\t\t}}\n"
            f"\t\tunscaled = {{\n\t\t\tbuilding_throughput_add = {x['t']:g}\n\t\t}}\n\t}}\n}}\n")
    loc = ["l_english:\n", f" {DEFAULT_PM}: \"Standard Staffing\"\n",
           f" {DEFAULT_PM}_desc: \"The usual crew for the works, no more and no fewer.\"\n"]
    for c in "LMK":
        loc.append(f" {pm(c)}: \"Labor-Intensive Methods\"\n")
        loc.append(f" {pm(c)}_desc: \"Extra hands in place of machines. The works takes on more laborers for a larger "
                   f"output, the reverse of automation.\"\n")
    for b in sorted(plain):
        loc.append(f" {staffing_group(b)}: \"Labor Intensity\"\n")
    return "\n".join(g), "\n".join(p), "".join(loc)


def run(args):
    classes = R.load_classes()
    automation, plain, blds = plan_layout(args.root, classes)
    g, p, loc = render(args.w0, classes, plain)
    n = numbers(args.w0)
    for c in "LMK":
        x = n[c]
        print(f"class {c}: +{x['dn']:g} laborers, w* {x['ws']:.4f}, margin {x['m']:g}, t {x['t']:g} (cap {x['cap']:g})")
    if args.write:
        for path, txt in ((PMG_FILE, g), (PM_FILE, p), (LOC_FILE, loc)):
            full = os.path.join(args.root, path)
            open(full, "wb").write(b"\xef\xbb\xbf" + txt.encode("utf-8"))
    ga = edit_automation_groups(args.root, automation, args.write)
    gb = edit_buildings(args.root, plain, blds, args.write)
    if ensure_default(args.root, args.write):
        print("pm_no_automation: is_default = yes restored")
    print(f"labour rung added to {len(ga)} automation groups; staffing group added to {len(gb)} buildings: "
          f"{', '.join(d.replace('building_', '') for d in gb)}")
    return 0
