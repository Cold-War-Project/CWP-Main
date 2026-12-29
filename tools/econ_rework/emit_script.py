#!/usr/bin/env python3
"""Turn economy-spec.json into draft Victoria 3 script.

Usage:
    python3 emit_script.py economy-spec.json OUTDIR [--status new,changed] [--building building_x ...]

Writes OUTDIR/production_methods.txt, production_method_groups.txt, and buildings.txt (UTF-8 with BOM).
Uses per-building ownership_type, named required_construction script values, and routes building_group_*
modifiers to state_modifiers so state-level building-group bonuses work as intended.
"""
import json, os, sys


def num(v):
    return f"{v:g}" if abs(v) < 1e6 else str(v)


def icon(p, kind):
    if not p:
        return ""
    if p.endswith(".dds"):
        return p if p.startswith("gfx") else "gfx/interface/icons/" + p
    p = p.split(" (")[0].strip()
    if not p:
        return ""
    if p.startswith("building: "):
        return "gfx/interface/icons/building_icons/" + p[10:] + ".dds"
    if p.startswith("goods: "):
        return "gfx/interface/icons/goods_icons/" + p[7:] + ".dds"
    return f"gfx/interface/icons/{kind}/{p}.dds"


def block(name, lines, ind):
    t = "\t" * ind
    return [f"{t}{name} = {{"] + [f"{t}\t{l}" for l in lines] + [f"{t}}}"] if lines else []


def modifier_target(m):
    if "scope_block" in m:
        return m["scope_block"]
    n = m["modifier"]
    if n.startswith("country_"):
        return "country"
    if n.startswith("state_") or n.startswith("building_group_"):
        return "state"
    return "building"


def pm(k, q):
    o = [f"{k} = {{"]
    ic = icon(q.get("icon") or "", "production_method_icons")
    if ic:
        o.append(f'\ttexture = "{ic}"')
    if q.get("is_default"):
        o.append("\tis_default = yes")
    if q.get("is_hidden_when_unavailable"):
        o.append("\tis_hidden_when_unavailable = yes")
    if q.get("ai_value") is not None:
        o.append(f"\tai_value = {num(q['ai_value'])}")
    for f in ("unlocking_technologies", "unlocking_laws", "disallowing_laws", "unlocking_production_methods"):
        o += block(f, q.get(f, []), 1)
    buckets = {
        "country": {s: [] for s in ("workforce_scaled", "level_scaled", "unscaled")},
        "state": {s: [] for s in ("workforce_scaled", "level_scaled", "unscaled")},
        "building": {s: [] for s in ("workforce_scaled", "level_scaled", "unscaled")},
    }
    buckets["building"]["workforce_scaled"] += (
        [f"goods_input_{g}_add = {num(v)}" for g, v in q["inputs"].items()]
        + [f"goods_output_{g}_add = {num(v)}" for g, v in q["outputs"].items()]
    )
    buckets["building"]["level_scaled"] += [
        f"building_employment_{g}_add = {num(v)}" for g, v in q["jobs"].items()
    ]
    if q.get("throughput"):
        buckets["building"]["unscaled"].append(f"building_throughput_add = {num(q['throughput'])}")
    for m in q.get("modifiers", []):
        tgt = modifier_target(m)
        buckets[tgt][m["scale"]].append(f"{m['modifier']} = {num(m['value'])}")
    for label, key in (("country_modifiers", "country"), ("state_modifiers", "state"), ("building_modifiers", "building")):
        inner = []
        for s, lines in buckets[key].items():
            inner += block(s, lines, 2)
        if inner:
            o += [f"\t{label} = {{"] + inner + ["\t}"]
    return o + ["}", ""]


def main():
    a = sys.argv[1:]
    st = None
    only = None
    if "--building" in a:
        i = a.index("--building")
        only = a[i + 1 :]
        a = a[:i]
    if "--status" in a:
        i = a.index("--status")
        st = set(a[i + 1].split(","))
        a = a[:i] + a[i + 2 :]
    D = json.load(open(a[0], encoding="utf-8"))
    out = a[1]
    os.makedirs(out, exist_ok=True)
    blds = {b: x for b, x in D["buildings"].items() if not only or b in only}
    gk = list(dict.fromkeys(g for x in blds.values() for g in x["production_method_groups"]))
    pk = list(dict.fromkeys(p for g in gk for p in D["production_method_groups"][g]["production_methods"]))
    P, G, L = [], [], []
    for k in pk:
        q = D["production_methods"][k]
        if st and q["status"] not in st:
            continue
        P += pm(k, q)
    for k in gk:
        g = D["production_method_groups"][k]
        ic = icon(g.get("icon") or "", "production_method_icons")
        lines = [f"{k} = {{"]
        if ic:
            lines.append(f'\ttexture = "{ic}"')
        if g.get("ai_selection"):
            lines.append(f"\tai_selection = {g['ai_selection']}")
        if g.get("is_hidden_when_unavailable"):
            lines.append("\tis_hidden_when_unavailable = yes")
        lines += block("production_methods", g["production_methods"], 1) + ["}", ""]
        G += lines
    for k, x in blds.items():
        ic = icon(x.get("icon") or "", "building_icons")
        lines = [f"{k} = {{", f"\tbuilding_group = {x['building_group']}"]
        if ic:
            lines.append(f'\ticon = "{ic}"')
        lines += block("unlocking_technologies", x.get("unlocking_technologies", []), 1)
        lines += block("production_method_groups", x["production_method_groups"], 1)
        rc_key = x.get("required_construction_key")
        if rc_key:
            lines.append(f"\trequired_construction = {rc_key}")
        elif x.get("required_construction"):
            lines.append(f"\trequired_construction = {num(x['required_construction'])}")
        own = x.get("ownership_type")
        if own:
            lines.append(f"\townership_type = {own}")
        lines += ["}", ""]
        L += lines
    for f, lines in (("production_methods", P), ("production_method_groups", G), ("buildings", L)):
        with open(os.path.join(out, f + ".txt"), "w", encoding="utf-8-sig", newline="\n") as h:
            h.write("\n".join(lines))
    print(
        len(blds), "buildings,",
        len(gk), "groups,",
        sum(1 for l in P if l.endswith(" = {") and not l.startswith("\t")), "methods",
    )


if __name__ == "__main__":
    main()
