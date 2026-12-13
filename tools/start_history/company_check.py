"""Company-type industry rule (Jack, 11 and 13 Dec 2026; docs/agents/areas/companies.md "Industry cap").

Run from the repo root: python3 -m tools.company_check   (exit 1 on any violation)

- Core (building_types): at most 3 industries, or 4 if every core building shares one family group
  (bg_mining, bg_plantations, bg_fossil_fuels, bg_electronics, bg_power). building_oil_rig and
  building_oil_platform count as one industry.
- Charter industries (extension_building_types, the industry-charter options): 1 or 2, none in the core.
- Generics (company_cwp_basic_*): every building in a generic core is in exactly one generic core.
"""
import collections
import glob
import re
import sys

FAMILY = {"bg_mining", "bg_plantations", "bg_fossil_fuels", "bg_electronics", "bg_power"}
ONE_INDUSTRY = [{"building_oil_rig", "building_oil_platform"}]


def blocks(text):
    for m in re.finditer(r"^(\w+) = \{", text, re.M):
        j = m.end()
        depth = 1
        while depth:
            depth += (text[j] == "{") - (text[j] == "}")
            j += 1
        yield m.group(1), text[m.end():j - 1]


def read(path):
    return open(path, encoding="utf-8-sig", errors="replace").read()


def main():
    group = {}
    for p in glob.glob("common/buildings/*.txt"):
        for k, b in blocks(read(p)):
            m = re.search(r"^\tbuilding_group\s*=\s*(\w+)", b, re.M)
            if m:
                group[k] = m.group(1)
    parent = {}
    for k, b in blocks(read("common/building_groups/00_building_groups.txt")):
        m = re.search(r"^\tparent_group\s*=\s*(\w+)", b, re.M)
        parent[k] = m.group(1) if m else None

    def chain(g):
        out = []
        while g:
            out.append(g)
            g = parent.get(g)
        return out

    errors = []
    generic = collections.Counter()
    n = 0
    for p in sorted(glob.glob("common/company_types/*.txt")):
        for k, b in blocks(read(p)):
            if not k.startswith("company_"):
                continue
            n += 1
            core_m = re.search(r"\tbuilding_types = \{(.*?)\}", b, re.S)
            ext_m = re.search(r"\textension_building_types = \{(.*?)\}", b, re.S)
            core = list(dict.fromkeys(core_m.group(1).split())) if core_m else []
            ext = list(dict.fromkeys(ext_m.group(1).split())) if ext_m else []
            for x in core + ext:
                if x not in group:
                    errors.append(f"{k}: unknown building {x}")
            count = len(core)
            for one in ONE_INDUSTRY:
                count -= max(0, len(one & set(core)) - 1)
            chains = [chain(group.get(x)) for x in core]
            fam = any(all(f in c for c in chains) for f in FAMILY) if chains else False
            cap = 4 if fam else 3
            if not core:
                errors.append(f"{k}: no core building")
            if count > cap:
                errors.append(f"{k}: {count} core industries, cap {cap}")
            if not 1 <= len(ext) <= 2:
                errors.append(f"{k}: {len(ext)} charter industries (1-2 required)")
            if set(ext) & set(core):
                errors.append(f"{k}: charter industry also in core: {sorted(set(ext) & set(core))}")
            if k.startswith("company_cwp_basic_"):
                generic.update(core)
    for b, c in generic.items():
        if c > 1:
            errors.append(f"{b}: in {c} generic cores")
    for e in errors:
        print(e)
    print(f"company_check: {n} company types, {len(generic)} generic core buildings, {len(errors)} error(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
