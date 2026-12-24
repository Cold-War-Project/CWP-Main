"""Who owns the economy, read from a debug-mode (plain-text) save: the state, private owners or the workers.

    python3 -m tools.econ_bench.ownership SAVE [--tags USA,GBR,..] [--sectors TAG] [--json OUT]

Every ownership entry in the save's `building_ownership_manager` gives a number of levels of one building to a
country (state-owned) or to a building: the building itself (worker-owned), a manor house, a financial district
or a company headquarters (private). Shares are weighted by value added (sales less goods bought), so a coal
field counts for what it makes, not for its number of levels. Offices, universities, barracks and the other
buildings that sell nothing are left out: they are the state itself, not state-owned industry.
"""
from __future__ import annotations

import argparse
import json
import re

from .save import db_entries, field, fnum, read_text, top_section

CLASSES = ("state", "foreign_state", "private", "foreign", "worker")
SELLS_NOTHING = {"building_government_administration", "building_university", "building_barrack", "building_naval_administration",
                 "building_construction_sector", "building_urban_center", "building_financial_district", "building_manor_house"}


def owners(text: str) -> dict:
    """{tag: {"law": economic law, "sectors": {building type: {class: value added, ..., "levels": {class: levels},
    "state_dividends": weekly profit after reserves on state-owned levels}}}}"""
    tags, laws, state_cid = {}, {}, {}
    for cid, b in db_entries(top_section(text, "country_manager")):
        m = re.search(r'^\tdefinition="?(\w+)"?', b, re.M)
        if m:
            tags[cid] = m.group(1)
    for sid, b in db_entries(top_section(text, "states")):
        state_cid[sid] = field(b, "country")
    for _, b in db_entries(top_section(text, "laws")):
        if "active=yes" in b:
            laws.setdefault(field(b, "country"), set()).add(field(b, "law"))
    bld = {}
    for bid, b in db_entries(top_section(text, "building_manager")):
        ty = (field(b, "building") or "").strip('"')
        bld[bid] = (ty, state_cid.get(field(b, "state")), fnum(b, "levels"),
                    fnum(b, "goods_sales") - fnum(b, "goods_cost"), fnum(b, "profit_after_reserves"))
    out = {}
    for _, b in db_entries(top_section(text, "building_ownership_manager")):
        tb = field(b, "building")
        # `building=` occurs twice when a building is the owner: the owned one is the entry's own field
        tops = re.findall(r"^\tbuilding=(\d+)", b, re.M)
        tb = tops[-1] if tops else tb
        idm = re.search(r"identity=\{\s*(country|building)=(\d+)", b)
        if not idm or tb not in bld:
            continue
        ty, cid, lv, va, prof = bld[tb]
        if cid not in tags or ty in SELLS_NOTHING or ty.startswith("building_company_") or ty.startswith("building_subsistence") or not lv:
            continue
        n = fnum(b, "levels")
        if idm.group(1) == "country":
            c = "state" if idm.group(2) == cid else "foreign_state"
        elif idm.group(2) == tb:
            c = "worker"
        else:
            own = bld.get(idm.group(2))
            c = "private" if own and own[1] == cid else "foreign"
        d = out.setdefault(tags[cid], {"law": ",".join(sorted(x for x in laws.get(cid, ()) if x in ECON)), "sectors": {}})
        s = d["sectors"].setdefault(ty, {**{k: 0.0 for k in CLASSES}, "levels": {k: 0.0 for k in CLASSES}, "state_dividends": 0.0,
                                         "profit": 0.0})
        s[c] += max(va, 0.0) * n / lv
        s["levels"][c] += n
        s["profit"] += prof * n / lv
        if c == "state":
            s["state_dividends"] += prof * n / lv
    return out


ECON = {"law_traditionalism", "law_interventionism", "law_agrarianism", "law_industry_banned", "law_extraction_economy",
        "law_laissez_faire", "law_cooperative_ownership", "law_command_economy"}


def shares(sectors: dict) -> dict:
    t = {c: sum(s[c] for s in sectors.values()) for c in CLASSES}
    tot = sum(t.values())
    return {**{c: (t[c] / tot if tot else 0.0) for c in CLASSES}, "value_added": tot}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="tools.econ_bench.ownership", description=__doc__.splitlines()[0])
    ap.add_argument("save")
    ap.add_argument("--tags")
    ap.add_argument("--sectors", metavar="TAG", help="one country, by building type")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    o = owners(read_text(a.save))
    if a.json:
        json.dump(o, open(a.json, "w", encoding="utf-8"))
    if a.sectors:
        for ty, s in sorted(o[a.sectors]["sectors"].items(), key=lambda i: -sum(i[1][c] for c in CLASSES)):
            sh = shares({ty: s})
            print(f"{ty[9:]:36}" + "".join(f"{sh[c] * 100:7.0f}%" for c in CLASSES) + f"{sh['value_added']:12.0f}"
                  f"{sum(s['levels'].values()):6.0f} lv")
        return 0
    want = a.tags.split(",") if a.tags else sorted(o, key=lambda t: -shares(o[t]["sectors"])["value_added"])[:40]
    print(f"{'':5}" + "".join(f"{c:>14}" for c in CLASSES) + "   value added  law")
    for t in want:
        if t in o:
            sh = shares(o[t]["sectors"])
            print(f"{t:5}" + "".join(f"{sh[c] * 100:13.0f}%" for c in CLASSES) + f"{sh['value_added']:14.0f}  {o[t]['law']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
