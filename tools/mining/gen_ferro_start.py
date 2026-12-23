#!/usr/bin/env python3
"""Ferroalloy mines in the 1946 start history (mining rework, BUILD item 8).

Writes one `building_ferroalloy_mine` create_building per state listed in START
below into common/history/buildings/*.txt, in place and idempotently:

- an existing ferroalloy create_building in the same region_state block is
  replaced, so the script can be re-run after a rebase;
- New Caledonia (STATE_KANAK): the French-owned `building_copper_mine` that
  stood in for nickel is converted (its ownership is kept);
- ownership follows the state: a mine already in the region_state block, else
  a building there owned by a financial district, else government ownership;
- production methods: mechanized extraction with conventional blasting and
  rail haulage where the owner starts with `industrial_shaft_mining`
  (production tiers 1-2), otherwise manual extraction. Bulk explosives need
  `tunnel_boring` (1950s) in the 2046 tech tree, which no owner has in 1946.

Standard library only. Usage (from the mod root):

    python3 -I tools/mining/gen_ferro_start.py            # write
    python3 -I tools/mining/gen_ferro_start.py --check    # report only; exit 1 if history or START.md is stale

The levels and their sources are listed in tools/mining/START.md.
"""

import argparse
import glob
import os
import re
import sys

# state, owner tag, levels, metals (for START.md), note
# Levels are CWP2's 1946 history as the start balance left it (python3 -m tools.start_history balance,
# docs/agents/areas/start-situation.md): the 52 levels this table first held, x1.80 for the steel recipe and
# x1.04 on the labour-density base, rounded per state = 99. Re-read them from the history after a later balance
# pass instead of restoring older numbers here.
START = [
    # nickel (with copper, cobalt and platinum-group by-products)
    ("STATE_ONTARIO", "CAN", 15, "Ni, Cu, Co, PGM", "Sudbury: Inco and Falconbridge, about 80% of world nickel in the 1940s"),
    ("STATE_KANAK", "FRA", 3, "Ni, Cr", "New Caledonia laterites (Thio) and Tiebaghi chromite; converts the copper stand-in"),
    ("STATE_UPPER_YENISEYSK", "RUS", 3, "Ni, PGM", "Norilsk combine, first matte 1942"),
    ("STATE_KOLA", "RUS", 2, "Ni", "Pechenga (Petsamo) nickel, Soviet from 1944"),
    ("STATE_EASTERN_CUBA", "CUB", 2, "Ni, Co, Mn", "Nicaro plant (1943) and Oriente manganese"),
    # chromium
    ("STATE_TRANSVAAL", "SAF", 14, "Cr, PGM, V", "Bushveld chromite (Steelpoort) and Rustenburg platinum"),
    ("STATE_ZAMBEZI", "MTB", 3, "Cr", "Great Dyke chromite (Selukwe)"),
    ("STATE_DIYARBAKIR", "TUR", 2, "Cr", "Guleman chromite (Elazig)"),
    ("STATE_AYDIN", "TUR", 2, "Cr", "Fethiye and Mugla chromite"),
    ("STATE_AKTOBE", "RUS", 2, "Cr", "Kempirsai (Donskoy) chromite"),
    ("STATE_LUZON", "PHI", 2, "Cr", "Masinloc (Zambales) refractory chromite"),
    ("STATE_PERM", "RUS", 2, "Cr", "Saranovsky Ural chromite"),
    ("STATE_CENTRAL_CUBA", "CUB", 2, "Cr", "Camaguey chromite"),
    # manganese
    ("STATE_TAURIDA", "RUS", 5, "Mn", "Nikopol manganese basin"),
    ("STATE_GREATER_CAUCASUS", "RUS", 3, "Mn", "Chiatura manganese"),
    ("STATE_GOLD_COAST", "GLC", 3, "Mn", "Nsuta manganese"),
    ("STATE_CENTRAL_PROVINCES", "HND", 3, "Mn", "Balaghat and Nagpur-Bhandara manganese belt"),
    ("STATE_MINAS_GERAIS", "BRZ", 2, "Mn", "Lafaiete (Morro da Mina) manganese"),
    ("STATE_ORISSA", "HND", 2, "Mn", "Joda-Barbil (Bonai) manganese"),
    ("STATE_NORTHERN_CAPE", "SAF", 3, "Mn", "Postmasburg manganese field"),
    # cobalt
    ("STATE_KATANGA", "CNG", 4, "Co", "Union Miniere copper-cobalt, Katanga"),
    ("STATE_ZAMBIA", "LZO", 2, "Co", "Copperbelt cobalt (Nkana)"),
    ("STATE_INNER_MOROCCO", "MOR", 2, "Co", "Bou Azzer cobalt (Ouarzazate)"),
    # molybdenum
    ("STATE_COLORADO", "USA", 5, "Mo", "Climax molybdenum mine"),
    ("STATE_UTAH", "USA", 2, "Mo", "Bingham Canyon by-product molybdenum"),
    ("STATE_NEW_MEXICO", "USA", 2, "Mo", "Questa molybdenum"),
    # tungsten, vanadium, titanium
    ("STATE_JIANGXI", "ROC", 1, "W", "Dayu and Ganzhou wolframite"),
    ("STATE_BEIRA", "POR", 2, "W", "Panasqueira tungsten"),
    ("STATE_CHELYABINSK", "RUS", 2, "V", "Kusa titanomagnetite vanadium"),
    ("STATE_TRAVANCORE", "HND", 2, "Ti", "Travancore ilmenite beach sands"),
]

BUILDING = "building_ferroalloy_mine"
PM_MECH = ["pm_mechanized_extraction_ferroalloy", "pm_conventional_blasting_ferroalloy", "pm_bulk_rail_transportation_mines"]
PM_MANUAL = ["pm_manual_resource_extraction_ferroalloy", "pm_standard_process", "pm_manual_transportation_mines"]
SHAFT_TIERS = {"1", "2"}  # effect_starting_production_technologies_tier_N that grant industrial_shaft_mining


def match_brace(t, i):
    """t[i] == '{'; return index of the matching '}'."""
    d = 0
    for j in range(i, len(t)):
        c = t[j]
        if c == "{":
            d += 1
        elif c == "}":
            d -= 1
            if d == 0:
                return j
    raise ValueError("unbalanced braces")


def find_block(t, key, start=0, end=None):
    """Find `key={` at or after start (before end); return (key_start, open, close) or None."""
    end = len(t) if end is None else end
    m = re.compile(r"(?m)^[ \t]*" + re.escape(key) + r"=\{").search(t, start, end)
    if not m:
        return None
    o = t.index("{", m.start())
    return m.start(), o, match_brace(t, o)


def create_buildings(t, lo, hi):
    """Yield (start, open, close, building) of create_building blocks directly in t[lo:hi]."""
    pos = lo
    while True:
        b = find_block(t, "create_building", pos, hi)
        if not b:
            return
        s, o, c = b
        m = re.search(r'building="([^"]+)"', t[o:c])
        yield s, o, c, (m.group(1) if m else None)
        pos = c + 1


def ownership_entry(block_text):
    """First ownership entry inside an add_ownership block, as (kind, dict)."""
    m = re.search(r"add_ownership=\{", block_text)
    if not m:
        return None
    o = block_text.index("{", m.start())
    inner = block_text[o + 1:match_brace(block_text, o)]
    b = re.search(r"building=\{([^{}]*)\}", inner)
    if b:
        f = dict(re.findall(r'(\w+)="?([^"\s]+)"?', b.group(1)))
        return "building", f
    c = re.search(r"country=\{([^{}]*)\}", inner)
    if c:
        return "country", dict(re.findall(r'(\w+)="?([^"\s]+)"?', c.group(1)))
    return None


def owner_tiers(root):
    tiers = {}
    for f in glob.glob(os.path.join(root, "common/history/countries/*.txt")):
        tag = os.path.basename(f)[:3]
        m = re.search(r"effect_starting_production_technologies_tier_(\d)", open(f, encoding="utf-8-sig").read())
        if m:
            tiers[tag] = m.group(1)
    return tiers


def render(indent, levels, own, pms):
    i = indent
    lines = [i + "create_building={", i + '\tbuilding="%s"' % BUILDING, i + "\tadd_ownership={"]
    kind, f = own
    if kind == "building":
        lines += [i + "\t\tbuilding={",
                  i + '\t\t\ttype="%s"' % f["type"],
                  i + '\t\t\tcountry="%s"' % f["country"],
                  i + "\t\t\tlevels=%d" % levels,
                  i + '\t\t\tregion="%s"' % f["region"],
                  i + "\t\t}"]
    else:
        lines += [i + "\t\tcountry={", i + '\t\t\tcountry="%s"' % f["country"], i + "\t\t\tlevels=%d" % levels, i + "\t\t}"]
    lines += [i + "\t}", i + "\treserves=1",
              i + "\tactivate_production_methods={ %s }" % " ".join('"%s"' % p for p in pms),
              i + "}"]
    return "\n".join(lines) + "\n"


def apply(root, write):
    tiers = owner_tiers(root)
    files = sorted(glob.glob(os.path.join(root, "common/history/buildings/*.txt")))
    texts = {f: open(f, encoding="utf-8-sig", newline="").read() for f in files}
    report = []
    for state, tag, levels, metals, note in START:
        f = next((f for f in files if re.search(r"(?m)^\ts:%s=\{" % state, texts[f])), None)
        if not f:
            sys.exit("no history block for %s" % state)
        t = texts[f]
        s = find_block(t, "\ts:" + state)
        rs = find_block(t, "region_state:" + tag, s[1], s[2])
        if not rs:
            sys.exit("no region_state:%s in %s" % (tag, state))
        lo, hi = rs[1] + 1, rs[2]
        cbs = list(create_buildings(t, lo, hi))
        own = None
        replace = None
        for cs, co, cc, bk in cbs:
            if bk == BUILDING:
                replace = (cs, cc)
                own = own or ownership_entry(t[co:cc + 1])
        if state == "STATE_KANAK" and not replace:
            for cs, co, cc, bk in cbs:
                if bk == "building_copper_mine":
                    replace = (cs, cc)
                    own = ownership_entry(t[co:cc + 1])
        if not own:
            for cs, co, cc, bk in cbs:
                if bk and bk.endswith("_mine"):
                    own = ownership_entry(t[co:cc + 1])
                    if own:
                        break
        if not own:
            for cs, co, cc, bk in cbs:
                e = ownership_entry(t[co:cc + 1])
                if e and e[0] == "building" and e[1].get("type") == "building_financial_district" \
                        and e[1].get("country") == "c:" + tag:
                    own = e
                    break
        if not own:
            own = ("country", {"country": "c:" + tag})
        pms = PM_MECH if tiers.get(tag) in SHAFT_TIERS else PM_MANUAL
        indent = "\t\t\t"
        block = render(indent, levels, own, pms)
        if replace:
            a, b = replace
            line_start = t.rfind("\n", 0, a) + 1
            end = b + 1
            if t[end:end + 1] == "\n":
                end += 1
            t = t[:line_start] + block + t[end:]
        else:
            ins = t.rfind("\n", 0, hi) + 1
            t = t[:ins] + block + t[ins:]
        texts[f] = t
        owner_desc = own[1].get("region") and "%s financial district (%s)" % (own[1]["country"], own[1]["region"]) \
            or "%s government" % own[1]["country"]
        report.append((state, tag, levels, pms[0], owner_desc, metals, note, os.path.basename(f)))
    pending = []
    for f in files:
        old = open(f, encoding="utf-8-sig", newline="").read()
        if texts[f] != old:
            pending.append(os.path.relpath(f, root))
            if write:
                with open(f, "w", encoding="utf-8-sig", newline="") as h:
                    h.write(texts[f])
    return report, pending


START_MD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "START.md")


def start_md(report):
    """START.md, generated from the START table and the history it writes."""
    lv = {r[0]: r[2] for r in report}
    tot = sum(lv.values())
    mech = sum(r[2] for r in report if r[3] == PM_MECH[0])
    w = ["# Ferroalloy mines in the 1946 start history", "",
         "Written by `tools/mining/gen_ferro_start.py` together with the history blocks (re-run it after a rebase; it "
         "replaces its own blocks and this file). Levels are sized to the 1946 world output of the metals the "
         "`ferroalloys` good covers, weighted by rough value: nickel about 30%, chromium and manganese about 15% each, "
         "platinum-group metals about 13%, molybdenum 7%, cobalt 6%, titanium 5%, tungsten and vanadium 3% each. The "
         "mining rework first trimmed the start to 52 levels so that 1946 ferroalloy supply met the steel and alloy "
         "demand of the recipes builder (supply / demand 1.00; BUILD item 4, Rule 2). The start balance "
         "(`python3 -m tools.start_history balance`, docs/agents/areas/start-situation.md) has since rescaled the "
         "blocks: x1.80 when the steel recipe doubled ferroalloy demand (52 -> 96), then x1.04 on the labour-density "
         "base; the levels below are that pass's, so a re-run leaves the history as it is. Size the start with the "
         "balance tool, then copy its levels into the START table.", "",
         "Owners with `industrial_shaft_mining` at start (production tiers 1-2) get mechanized extraction with "
         "conventional blasting and rail haulage (bulk explosives need `tunnel_boring`, a 1950s tech in the 2046 "
         "tree, as for every other 1946 mine); the others (production tiers 3-5) get manual extraction, because a PM whose "
         "technology the owner lacks is invalid in history.", "",
         "| State | Owner | Levels | Extraction PM | Ownership | Metals | Deposit |",
         "|---|---|---|---|---|---|---|"]
    for state, tag, levels, pm, owner, metals, note, f in report:
        w.append("| `%s` | %s | %d | `%s` | %s | %s | %s |" % (state, tag, levels, pm, owner, metals, note))
    w += ["", "**Total: %d levels in %d states** (%d mechanized, %d manual)." % (tot, len(report), mech, tot - mech), "",
          "New Caledonia (`STATE_KANAK`): the French-owned copper mine (1 level, the CWP2 stand-in for nickel) is "
          "converted into the ferroalloy mine and set to %d levels; Kanak keeps a small copper pool on the map."
          % lv.get("STATE_KANAK", 0), "",
          "Shares are approximate (USGS Minerals Yearbook era figures and the deposit pages cited in `deposits.csv`); "
          "Sudbury's %d levels reflect Inco and Falconbridge's dominance of nickel and their copper, cobalt and "
          "platinum by-products." % lv.get("STATE_ONTARIO", 0)]
    return "\n".join(w) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=".")
    ap.add_argument("--check", action="store_true", help="report only, write nothing")
    a = ap.parse_args(argv)
    rep, pending = apply(a.root, not a.check)
    tot = 0
    for state, tag, lv, pm, owner, metals, note, f in rep:
        tot += lv
        print("%-26s %-3s %3d  %-42s %s" % (state, tag, lv, pm, owner))
    print("total levels: %d in %d states" % (tot, len(rep)))
    md = start_md(rep)
    old = open(START_MD, encoding="utf-8").read() if os.path.exists(START_MD) else ""
    if md != old:
        pending.append(os.path.relpath(START_MD, os.path.abspath(a.root)))
        if not a.check:
            with open(START_MD, "w", encoding="utf-8", newline="") as h:
                h.write(md)
    print("%s: %s" % ("pending" if a.check else "written", ", ".join(pending) or "none"))
    return 1 if a.check and pending else 0


if __name__ == "__main__":
    sys.exit(main())
