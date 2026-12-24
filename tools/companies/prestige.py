"""Prestige goods that any fitting company can make: quality grades and origins (tools/companies/prestige.tsv).

Called by tools/companies/gen.py. Writes the goods, their triggers and names, and lists them in possible_prestige_goods of
every company type whose core makes the base good. Rules: docs/agents/areas/companies.md, "Quality grades and origins".
"""
import collections
import glob
import os
import re

TABLE = "tools/companies/prestige.tsv"
GOODS = "common/prestige_goods/cwp_quality_prestige_goods.txt"
TRIGGERS = "common/scripted_triggers/cwp_prestige_good_triggers.txt"
LOC = "localization/english/cwp/companies/cwp_quality_prestige_goods_l_english.yml"
OLD_GOODS = "common/prestige_goods/cwp_regional_prestige_goods.txt"  # hand-written origins; they go before a quality grade
MAX_PER_COMPANY = 5   # the companies list has room for five icons (gui/companies_panel.gui: 200 wide, 40 each)
SIX = {"company_cwp_basic_plantations", "company_cwp_basic_food"}  # already full with regional goods
MAX_PER_GOOD = 3      # engine limit
BY = "by `python3 -m tools.companies.gen --write` from tools/companies/prestige.tsv: edit the table, not this file."


def read(path):
    return open(path, encoding="utf-8-sig").read()


def slug(name):
    name = name.lower().replace("á", "a")
    return re.sub(r"[^a-z0-9]+", "_", name).strip("_")


def load():
    rows = []
    for line in read(TABLE).splitlines():
        if not line or line.startswith("#") or line.startswith("good|"):
            continue
        good, name, tech, states, buildings, firms = line.split("|")
        rows.append({"good": good, "name": name, "tech": tech, "states": ["STATE_" + s for s in states.split()],
                     "buildings": ["building_" + b for b in buildings.split()], "firms": firms.split(),
                     "key": "prestige_good_cwp_" + slug(name), "trigger": "cwp_can_make_" + slug(name)})
    return rows


def entries(text):
    return re.findall(r"^(\w+) = \{\n(.*?)^\}", text, re.M | re.S)


def old_origins():
    """Hand-written regional goods: {base good: [(key, country-scope condition)]}."""
    out = collections.defaultdict(list)
    for key, body in entries(read(OLD_GOODS)):
        condition = re.search(r"^\t\towner \?= \{\n(.*?)^\t\t\}", body, re.M | re.S).group(1)
        out[re.search(r"base_good = (\w+)", body).group(1)].append((key, re.sub(r"^\t\t", "", condition, flags=re.M)))
    return out


def condition(row, factors):
    """Country scope: the technology and the origin state."""
    out = [f"has_technology_researched = {row['tech']}"] if row["tech"] else []
    if row["states"]:
        building = row["buildings"][0]
        level = max(1, int(round(5 / factors.get(building, 1.0))))
        states = [f"state_region = s:{s}" for s in row["states"]]
        states = [f"\t{states[0]}"] if len(states) == 1 else ["\tOR = {", *(f"\t\t{s}" for s in states), "\t}"]
        out += ["any_scope_state = {", "\tis_incorporated = yes", *states, "\tany_scope_building = {",
                f"\t\tis_building_type = {building}", f"\t\tlevel >= {level}", "\t}", "}"]
    return out


def trigger(name, inner, excluded):
    """Country scope: the game asks a prestige good's `possible` of the country, so is_company_type fails there. Which
    company makes the good is decided by possible_prestige_goods alone."""
    return [f"{name} = {{", *(f"\t{line}" for line in inner), *(f"\t{t} = no" for t in excluded), "}", ""]


def firms_own(row):
    """An origin that only named firms list: they get no quality grade of the same good (attach), so it excludes none."""
    return bool(row["states"]) and not {"g", "*"} & set(row["firms"])


def files(rows, factors, companies):
    """The generated goods, triggers and names. A row fails where an earlier row of its good holds, except that an origin
    which only named firms list shuts no other row.
    companies: {path: text} after attach()."""
    texture = dict(re.findall(r'^(\w+) = \{[^}]*?texture = "([^"]+)"', read("common/goods/00_goods.txt"), re.M | re.S))
    listers = collections.defaultdict(list)
    for text in companies.values():
        for company, body in entries(text):
            block = re.search(r"^\tpossible_prestige_goods = \{\n(.*?)^\t\}", body, re.M | re.S)
            for good in block.group(1).split() if block else []:
                listers[good].append(company)
    head = "# Cold War Project: prestige goods that any fitting company can make (docs/agents/areas/companies.md).\n# Generated " + BY
    goods, triggers, before = [head, ""], [head, "# Country scope.", ""], collections.defaultdict(list)
    for good, olds in old_origins().items():
        if any(r["good"] == good for r in rows):
            for key, text in olds:
                name = "cwp_can_make_" + key.replace("prestige_good_cwp_", "")
                triggers += [f"# Same condition as {key} in {OLD_GOODS}.",
                             *trigger(name, [line[1:] for line in text.splitlines()], [])]
                if any(c.startswith("company_cwp_basic_") for c in listers[key]):
                    before[good].append(name)
    for r in rows:
        triggers += trigger(r["trigger"], condition(r, factors), [] if firms_own(r) else before[r["good"]])
        if not firms_own(r):
            before[r["good"]].append(r["trigger"])
        goods += [f"{r['key']} = {{", "\tpossible = {", f"\t\t{r['trigger']} = yes", "\t}",
                  f"\tbase_good = {r['good']}", "\tprestige_bonus = 0.1", f'\ttexture = "{texture[r["good"]]}"', "}", ""]
    names = "l_english:\n" + "".join(f' {r["key"]}: "{r["name"]}"\n' for r in rows)
    return {GOODS: "\n".join(goods), TRIGGERS: "\n".join(triggers), LOC: names}


# Named firms that make an older, hand-written origin (cwp_regional_prestige_goods.txt) instead of a grade of the same good.
OLDER_ORIGINS = {"john_brown": ["prestige_good_cwp_clyde_built_ships"]}


def attach(text, rows, base):
    """List the goods in the company types of one file. Drops what an earlier run listed first, so it can be rerun."""
    mine = {r["key"] for r in rows} | {k for k, _ in entries(read(GOODS) if os.path.exists(GOODS) else "")}

    def one(match):
        key, body = match.group(1), match.group(2)
        name = key.replace("company_", "", 1)
        core = set(re.findall(r"building_\w+", re.search(r"^\tbuilding_types = \{(.*?)\}", body, re.M | re.S).group(1)))
        block = re.search(r"^\tpossible_prestige_goods = \{\n(.*?)^\t\}\n\n?", body, re.M | re.S)
        own = [g for g in block.group(1).split() if g not in mine] if block else []
        own += [g for g in OLDER_ORIGINS.get(name, []) if g not in own]
        generic = name.startswith("cwp_basic_")
        taken = set() if generic else {base[g] for g in own}  # a firm with a brand in this good makes the brand
        origins = {r["good"] for r in rows if firms_own(r) and name in r["firms"]}  # and a firm with an origin the origin
        add = [r["key"] for r in rows if core & set(r["buildings"]) and r["good"] not in taken
               and (r["states"] or r["good"] not in origins)
               and ("*" in r["firms"] or name in r["firms"] or generic and "g" in r["firms"])]
        if not generic:
            for good in add[MAX_PER_COMPANY - len(own):]:
                print(f"{key}: no room for {good}")
            add = add[:MAX_PER_COMPANY - len(own)]
        if block:
            body = body.replace(block.group(0), "")
        if own or add:
            new = "\tpossible_prestige_goods = {\n" + "".join(f"\t\t{g}\n" for g in own + add) + "\t}\n\n"
            body, n = re.subn(r"^\textension_building_types = \{.*?^\t\}\n\n", lambda m: m.group(0) + new, body, count=1,
                              flags=re.M | re.S)
            assert n == 1, key
        return f"{key} = {{\n{body}}}"

    return re.sub(r"^(company_\w+) = \{\n(.*?)^\}", one, text, flags=re.M | re.S)


def check(rows, companies, base):
    """companies: {path: text}. Returns the problems found."""
    bad, per_good = [], collections.Counter(base.values())
    bad += [f"{g}: {n} prestige goods, engine maximum {MAX_PER_GOOD}" for g, n in per_good.items() if n > MAX_PER_GOOD]
    known = "\n".join(read(p) for p in glob.glob("common/technology/technologies/*.txt"))
    regions = "\n".join(read(p) for p in glob.glob("map_data/state_regions/*.txt"))
    for r in rows:
        if r["tech"] and not re.search(rf"^{r['tech']} = \{{", known, re.M):
            bad.append(f"{r['name']}: unknown technology {r['tech']}")
        bad += [f"{r['name']}: unknown state region {s}" for s in r["states"] if not re.search(rf"^{s}\s*=\s*\{{", regions, re.M)]
    listed, keys = collections.Counter(), set()
    for text in companies.values():
        for key, body in entries(text):
            block = re.search(r"^\tpossible_prestige_goods = \{\n(.*?)^\t\}", body, re.M | re.S)
            goods = block.group(1).split() if block else []
            keys.add(key.replace("company_", "", 1))
            listed.update(goods)
            if len(goods) > MAX_PER_COMPANY + (key in SIX):
                bad.append(f"{key}: {len(goods)} prestige goods, maximum {MAX_PER_COMPANY}")
            bad += [f"{key}: unknown prestige good {g}" for g in goods if g not in base]
    bad += [f"{r['name']}: no company lists it" for r in rows if not listed[r["key"]]]
    bad += [f"{r['name']}: unknown firm {f}" for r in rows for f in r["firms"] if f not in ("*", "g") and f not in keys]
    bad += [f"{r['name']}: company_{f} does not make it" for r in rows for f in r["firms"] if f in keys
            and not re.search(rf"^company_{f} = \{{(?:(?!^\}}).)*?\b{r['key']}\b", "\n".join(companies.values()), re.M | re.S)]
    return bad
