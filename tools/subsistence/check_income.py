#!/usr/bin/env python3
"""Subsistence income rule check (P1-1, docs/agents/areas/subsistence.md).

For every subsistence building and every land-reform law, exactly one PM the building can run sets
building_subsistence_output_add, its value is >= 0, and it equals the units the rule sets
(4 under homesteading and peasant proprietorship, 3 otherwise; under collectivized agriculture two PMs to choose
from, collective farms 2.7 and state farms 3). PMs in groups
other than the land-law group (pmg_serfdom_*) must not set it.

A PM is available under a law when its unlocking_laws is empty or names the law, and its disallowing_laws
does not name it. Technologies are ignored (subsistence PMs have none). Standard library only.

    python3 -I tools/subsistence/check_income.py    # exit 1 on a violation
"""
import glob
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FOUR = {"law_homesteading", "law_peasant_proprietorship"}
# Laws under which the player chooses between land-law PMs: the units each one sets.
CHOICE = {"law_collectivized_agriculture": {"pm_cwp_collective_farm": 2.7, "pm_cwp_state_farm": 3.0}}


def blocks(path_glob, prefix):
    out = {}
    for f in glob.glob(os.path.join(ROOT, path_glob)):
        t = open(f, encoding="utf-8-sig", errors="replace").read()
        t = re.sub(r"#[^\n]*", "", t)
        for m in re.finditer(r"^(%s\w+)\s*=\s*\{(.*?)^\}" % prefix, t, re.M | re.S):
            out[m.group(1)] = m.group(2)
    return out


def keylist(body, key):
    m = re.search(r"\b%s\s*=\s*\{([^}]*)\}" % key, body)
    return set(m.group(1).split()) if m else set()


def main():
    laws_txt = open(os.path.join(ROOT, "common/laws/00_land_reform.txt"), encoding="utf-8-sig").read()
    laws = re.findall(r"^(law_\w+)\s*=\s*\{", laws_txt, re.M)
    pms = blocks("common/production_methods/*.txt", "pm_")
    pmgs = blocks("common/production_method_groups/*.txt", "pmg_")
    blds = blocks("common/buildings/*.txt", "building_")
    errors = []
    for bt, body in sorted(blds.items()):
        if not bt.startswith("building_subsistence"):
            continue
        groups = sorted(keylist(body, "production_method_groups"))
        for law in laws:
            setters = []
            for g in groups:
                for pm in sorted(keylist(pmgs.get(g, ""), "production_methods")):
                    pb = pms.get(pm, "")
                    unl, dis = keylist(pb, "unlocking_laws"), keylist(pb, "disallowing_laws")
                    if (unl and law not in unl) or law in dis:
                        continue
                    v = re.search(r"building_subsistence_output_add\s*=\s*(-?[\d.]+)", pb)
                    if v:
                        setters.append((g, pm, float(v.group(1))))
            want = 4 if law in FOUR else 3
            land = [s for s in setters if s[0].startswith("pmg_serfdom")]
            other = [s for s in setters if not s[0].startswith("pmg_serfdom")]
            if other:
                errors.append(f"{bt} / {law}: income set outside the land-law group: {other}")
            if law in CHOICE:
                got = {pm.removesuffix("_rice"): v for _, pm, v in land}
                if got != CHOICE[law] or len(land) != len(got):
                    errors.append(f"{bt} / {law}: {land}, the rule sets {CHOICE[law]}")
            elif len(land) != 1:
                errors.append(f"{bt} / {law}: {len(land)} land-law PMs set the income {land}")
            elif land[0][2] < 0 or land[0][2] != want:
                errors.append(f"{bt} / {law}: {land[0][1]} sets {land[0][2]}, the rule sets {want}")
    for e in errors:
        print(e)
    print(f"{len(errors)} violation(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
