"""Company-type industry rule (Jack, 11 and 13 Dec 2026; docs/agents/areas/companies.md "Industry cap").

Run from the repo root: python3 -m tools.start_history.company_check   (exit 1 on any violation)

- Core (building_types): at most 3 industries, or 4 if every core building shares one family group
  (bg_mining, bg_plantations, bg_fossil_fuels, bg_electronics, bg_power). building_oil_rig and
  building_oil_platform count as one industry.
- Charter industries (extension_building_types, the industry-charter options): 1 or 2, none in the core.
- Generics (company_cwp_basic_*): no building is in two generic cores, and every building a real firm has in its core
  is in a generic core unless it belongs to a group without generics (power, telecom, services, infrastructure).
- No duplicate entries, and one building_types / extension_building_types block per type.
- Prestige goods: at most 3 per base good (engine limit: 'Exceeding maximum amount of Prestige Goods per Goods').
"""
import collections
import glob
import re
import sys

FAMILY = {"bg_mining", "bg_plantations", "bg_fossil_fuels", "bg_electronics", "bg_power"}
ONE_INDUSTRY = [{"building_oil_rig", "building_oil_platform"}]
NO_GENERIC = {"bg_power", "bg_telecommunications", "bg_service", "bg_urban_facilities", "bg_infrastructure",
              "bg_private_infrastructure", "bg_government", "bg_military", "bg_monuments"}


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
    real_core = set()
    n = 0
    for p in sorted(glob.glob("common/company_types/*.txt")):
        for k, b in blocks(read(p)):
            if not k.startswith("company_"):
                continue
            n += 1
            core_all = re.findall(r"^\tbuilding_types\s*=\s*\{(.*?)\}", b, re.S | re.M)
            ext_all = re.findall(r"^\textension_building_types\s*=\s*\{(.*?)\}", b, re.S | re.M)
            if len(core_all) > 1 or len(ext_all) > 1:
                errors.append(f"{k}: more than one building_types or extension_building_types block")
            core_raw = core_all[0].split() if core_all else []
            ext_raw = ext_all[0].split() if ext_all else []
            if len(set(core_raw)) != len(core_raw) or len(set(ext_raw)) != len(ext_raw):
                errors.append(f"{k}: duplicate building entry")
            core = list(dict.fromkeys(core_raw))
            ext = list(dict.fromkeys(ext_raw))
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
            else:
                real_core.update(core)
    for b, c in generic.items():
        if c > 1:
            errors.append(f"{b}: in {c} generic cores")
    for b in sorted(real_core - set(generic)):
        if not any(g in NO_GENERIC for g in chain(group.get(b))):
            errors.append(f"{b}: in a real firm's core but in no generic core")
    per_good = collections.defaultdict(list)
    for p in glob.glob("common/prestige_goods/*.txt"):
        for k, b in blocks(read(p)):
            m = re.search(r"base_good\s*=\s*(\w+)", b)
            if m:
                per_good[m.group(1)].append(k)
    for good, keys in sorted(per_good.items()):
        if len(keys) > 3:
            errors.append(f"prestige goods: {len(keys)} for base good {good} (engine maximum 3)")
    for e in errors:
        print(e)
    print(f"company_check: {n} company types, {len(generic)} generic core buildings, {len(errors)} error(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
