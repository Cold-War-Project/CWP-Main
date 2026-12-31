"""Who wears which hat and which glasses, worked out from the script itself.

    python3 who_wears.py            a table of sample people
    python3 who_wears.py --all      every kind of person: names where two entries of different weight meet, and entries nobody can win

VIC3 names the folder `game` of the installed game (read only). Rule: within a group of portrait_modifiers the highest weight wins,
equal weights draw lots; then the numbers in the gene template are the shares. Everybody owns every DLC here; --no-dlc: none.
Laws count as no unless the person says otherwise (`theocracy`), single religions too (`faith`), so the tables here try neither.
"""
import collections
import glob
import itertools
import os
import re
import sys
from pathlib import Path

MOD, GAME = Path(__file__).resolve().parents[4], Path(os.environ["VIC3"])
TOKEN = re.compile(r'"[^"]*"|\?=|>=|<=|!=|[={}<>]|[^\s={}<>?!"]+')
OPS = {"=": lambda a, b: a == b, "?=": lambda a, b: a == b, "<": lambda a, b: a < b, ">": lambda a, b: a > b, "<=": lambda a, b: a <= b, ">=": lambda a, b: a >= b}


def parse(path):
    toks, i = TOKEN.findall(re.sub(r"#[^\n]*", "", Path(path).read_text(encoding="utf-8-sig"))), 0

    def block():
        nonlocal i
        out = []
        while i < len(toks) and toks[i] != "}":
            key, op, val = toks[i], None, None
            i += 1
            if i < len(toks) and toks[i] in (*OPS, "!="):
                op, val = toks[i], toks[i + 1]
                i += 2
                if val == "{":
                    val = block()
                    i += 1
            out.append((key, op, val))
        return out
    out = block()
    while i < len(toks):                                             # vanilla has a file with one bracket too many
        i += 1
        out += block()
    return out


def every(root, folder):
    return [x for f in sorted((root / folder).glob("*.txt")) for x in parse(f)]


def field(body, key):
    return next((v for k, _, v in body if k == key), None)


TRIGGERS = {k: v for k, _, v in every(MOD, "common/scripted_triggers")}
GROUP = {k: field(v, "trait_group") for root in (GAME, MOD) for k, _, v in every(root, "common/discrimination_traits")}
HERITAGE = {k: field(v, "heritage") for k, _, v in every(MOD, "common/cultures")}
TEMPLATES = {}
for root in (GAME, MOD):
    for f in glob.glob(str(root / "common/genes/*.txt")):
        for _, _, a in parse(f):
            for kind, _, genes in a if isinstance(a, list) else ():
                for gene, _, body in genes if kind == "accessory_genes" else ():
                    TEMPLATES.update({(gene, t): field(b, "male") for t, _, b in body if isinstance(b, list)})
UNKNOWN, SEEN = collections.Counter(), {}


def day(s):
    return tuple(int(x) for x in s.split("."))


def holds(body, w, scope="root"):
    return all(one(k, op, v, w, scope) for k, op, v in body)


def one(k, op, v, w, scope):
    if k in ("AND", "OR", "NOT", "NOR", "NAND"):
        r = [one(*x, w, scope) for x in v]
        return {"AND": all(r), "OR": any(r), "NOT": not any(r), "NOR": not any(r), "NAND": not all(r)}[k]
    if k == "cwp_portrait_country_communist":
        return w.get("communist", False) == (v == "yes")
    if k == "cwp_crown_is_royal":
        return (v == "yes") == w.get("royal", False)
    if k in TRIGGERS:
        if (k, scope, w["culture"]) not in SEEN:
            SEEN[k, scope, w["culture"]] = holds(TRIGGERS[k], w, scope)
        return SEEN[k, scope, w["culture"]] == (v == "yes")
    if k in ("scope:character", "scope:pop"):
        return w["kind"] == k[6:] and holds(v, w, "person")
    if k == "exists":
        return w["kind"] == v[6:]
    if k in ("culture", "religion", "owner") and isinstance(v, list):
        return holds(v, w, k)
    if k == "any_primary_culture":
        return holds(v, w | {"culture": w.get("country", w["culture"])}, "culture")
    if k == "game_date":
        return OPS[op](day(w["date"]), day(v))
    if k == "month":                                                 # counted from 0
        return OPS[op](day(w["date"])[1] - 1, int(v))
    if k in ("has_discrimination_trait", "has_discrimination_trait_group"):
        t = HERITAGE[w["culture"]] if scope == "culture" else w.get("religion", "heritage_christian")
        return v == (t if k == "has_discrimination_trait" else GROUP.get(t))
    if k == "this":
        return v[3:] == w["culture"]
    if k.startswith("cu:"):
        return k[3:] == w["culture"]
    if k.startswith("c:") and v == "this":
        return k[2:] == w.get("tag")
    if v == "this" and k.startswith("rel:") or k == "religion":
        return (k[4:] if v == "this" else v[4:]) == w.get("faith")
    if k == "has_law_or_variant" and v == "law_type:law_theocracy":
        return w.get("theocracy", False)
    if k == "is_pop_type":
        return w.get("pop") == v
    if k == "has_role_of_type":
        return v in w.get("roles", ())
    if k == "has_trait":
        return v in w.get("traits", ())
    if k == "has_template":
        return w.get("template") == v
    if k == "is_interest_group_type":
        return w.get("ig") == v
    if k == "age":
        return OPS[op](w.get("age", 50), int(v))
    if k == "has_dlc_feature":
        return "--no-dlc" not in sys.argv
    if k == "is_adult":
        return w.get("is_adult", True) == (v == "yes")
    if k in ("is_historical", "is_female", "is_ruler_of_own_country"):
        return w.get(k, False) == (v == "yes")
    UNKNOWN[k] += 1                                                  # no for everybody
    return v == "no"


def weights(entries, w):
    SEEN.clear()
    out = {}
    for name, body in entries.items():
        s = 0.0
        for k, _, v in field(body, "weight"):
            if k == "base":
                s = float(v)
            elif holds([x for x in v if x[0] not in ("add", "factor")], w):
                add, factor = field(v, "add"), field(v, "factor")
                s = (s + float(add or 0)) * float(factor or 1)
        if s > 0:
            out[name] = s
    return out


def group(name):
    return {k: v for k, _, v in parse(MOD / "gfx/portraits/portrait_modifiers" / name)[0][2] if isinstance(v, list)}


def outcome(entries, w):
    """{thing worn: share}"""
    got = weights(entries, w)
    top = [k for k, v in got.items() if v == max(got.values())]
    out = collections.Counter()
    for k in top:
        worn = {}
        for _, _, a in field(entries[k], "dna_modifiers"):
            gene, tpl, acc = field(a, "gene"), field(a, "template"), field(a, "accessory")
            if gene == "hairstyles":
                continue
            things = TEMPLATES.get((gene, tpl))
            assert things is not None, (k, gene, tpl)
            if acc:
                things = [("1", "=", acc)]
            total = sum(float(n) for n, _, _ in things)
            for n, _, t in things:
                if t not in ("empty", '"empty"', "0"):
                    worn[t] = float(n) / total
        for t, n in worn.items():
            out[t] += n / len(top)
        out["-"] += (1 - sum(worn.values())) / len(top)
    return top, out


def short(out, colours):
    c = collections.Counter()
    for k, v in out.items():
        k = re.sub(r"^(cwp_hat|cwp_glasses|male_headgear)_", "", k)
        c[re.sub("_(%s)$" % "|".join(colours), "", k)] += v
    return ", ".join("%s %.0f%%" % ("none" if k == "-" else k, 100 * v) for k, v in sorted(c.items(), key=lambda x: -x[1]) if v > 0.001)


COLOURS = ("black", "dark_grey", "grey", "brown", "charcoal", "navy", "natural", "tortoise")
HATS, GLASSES = group("cwp_headgear.txt"), group("cwp_eyewear.txt")
MUSLIM = "heritage_islamic"


def man(name, culture, date, **k):
    return name, {"kind": "character", "roles": ("politician",), "ig": "ig_intelligentsia", "culture": culture, "date": date, **k}


def pop(name, kind, culture, date, **k):
    return name, {"kind": "pop", "pop": kind, "culture": culture, "date": date, **k}


def samples():
    for d in ("1950.6.1", "1970.6.1", "1990.6.1"):
        yield man("USA, politician of 50", "american", d)
        yield man("Java, Muslim politician", "javan", d, religion=MUSLIM)
        yield man("Mexico, politician of 50", "mexican", d)
        yield man("Brazil, politician of 50", "brazilian", d)
        yield man("Russia, summer, politician of 50", "russian", d, communist=True)
        yield man("Russia, winter, politician of 50", "russian", d[:5] + "12.1", communist=True)
    yield man("USA, politician of 35", "american", "1950.6.1", age=35)
    yield man("USA, engineer by trait", "american", "1950.6.1", traits=("engineer",))
    yield man("USA, engineer by trait", "american", "1970.6.1", traits=("engineer",))
    yield man("USA, engineer by trait", "american", "1990.6.1", traits=("engineer",))
    yield man("USA, business leader", "american", "1950.6.1", roles=("politician",), ig="ig_industrialists")
    yield man("France, trade union agitator", "french", "1950.6.1", roles=("agitator",), ig="ig_trade_unions")
    yield man("Russia, winter, politician of 35", "russian", "1950.12.1", age=35, communist=True)
    yield man("Mongolia, winter, politician", "mongol", "1950.12.1", communist=True)
    yield man("Jamaica, politician of 50", "afro_caribbean", "1950.6.1")
    yield man("Philippines, Catholic politician", "filipino", "1950.6.1")
    for k, c, t, d in (("Sukarno", "javan", "IDS_sukarno", "1950.6.1"), ("Tunku", "malay", "MYY_abdul_rahman", "1957.9.1"), ("Goldwater", "american", "cwp_fig_USA_barry_goldwater", "1964.6.1"),
                       ("Kissinger", "american", "cwp_fig_USA_henry_kissinger", "1973.6.1"), ("Kim Jong Il", "korean", "cwp_fig_NRK_jong_il_kim", "2003.6.1"), ("Truman (nothing by name)", "american", "USA_harry_truman", "1950.6.1")):
        yield man(k, c, d, template=t, is_historical=True, religion=MUSLIM if c in ("javan", "malay") else "heritage_christian")
    yield pop("USA, clerks", "clerks", "american", "1955.6.1")
    yield pop("Britain, capitalists", "capitalists", "english", "1955.6.1")
    yield pop("USA, laborers", "laborers", "american", "1955.6.1")
    yield pop("Mexico, clerks", "clerks", "mexican", "1955.6.1")
    yield pop("Mexico, peasants", "peasants", "mexican", "1955.6.1")
    yield pop("Java, peasants", "peasants", "javan", "1955.6.1", religion=MUSLIM)
    yield pop("Russia, winter, clerks", "clerks", "russian", "1955.12.1", communist=True)
    yield pop("Russia, winter, peasants", "peasants", "russian", "1955.12.1", communist=True)
    yield pop("Russia, winter, peasants", "peasants", "russian", "1970.12.1", communist=True)
    yield pop("Soviet army, winter, Kazakhs", "soldiers", "kazak", "1955.12.1", communist=True, country="russian")
    yield pop("Soviet army, summer", "soldiers", "russian", "1955.6.1", communist=True)
    yield pop("Cuban army, winter", "soldiers", "caribeno", "1965.12.1", communist=True)


def everybody():
    one_each = {}
    for c, h in HERITAGE.items():
        one_each.setdefault(h, c)
    cultures = sorted({*one_each.values(), "afro_caribbean", "afro_caribeno", "afro_antillean", "afro_brazilian", "afro_american"})
    traits = ((), ("erudite",))
    for c, d, r, com in itertools.product(cultures, ("1950.6.1", "1950.12.1", "1967.6.1", "1975.12.1", "1990.6.1", "2005.1.1"), ("heritage_christian", MUSLIM), (False, True)):
        base = dict(culture=c, date=d, religion=r, communist=com)
        for roles, ig, age, t, f in itertools.product((("politician",), ("agitator",)), ("ig_intelligentsia", "ig_rural_folk", "ig_industrialists", "ig_devout", "ig_armed_forces"), (30, 60), traits, (False, True)):
            yield {"kind": "character", "roles": roles, "ig": ig, "age": age, "traits": t, "is_female": f, **base}
        for p in ("aristocrats", "capitalists", "bureaucrats", "clerks", "engineers", "shopkeepers", "academics", "clergymen", "officers", "soldiers", "farmers", "peasants", "laborers", "machinists"):
            yield {"kind": "pop", "pop": p, **base}


def check():
    mine = [k for k, v in HATS.items() if any(field(a, "gene") == "cwp_hats" for _, _, a in field(v, "dna_modifiers"))]
    ties, wrong, won, meets, n = collections.Counter(), collections.Counter(), set(), collections.Counter(), 0
    people = [w for w in everybody()] + [w for _, w in samples()]
    for d in ("1950.6.1", "1962.6.1", "1974.6.1", "1984.6.1", "1996.6.1", "2003.6.1"):
        for t in sorted({m for entries in (HATS, GLASSES) for m in re.findall(r"has_template', '=', '(\w+)", str(entries))}):
            people.append({"kind": "character", "roles": ("politician",), "ig": "ig_intelligentsia", "culture": "american", "date": d, "template": t, "is_historical": True, "traits": ("erudite",)})
    for w in people:
        n += 1
        for what, entries in (("hats", HATS), ("glasses", GLASSES)):
            got = weights(entries, w)
            top = sorted(k for k, v in got.items() if v == max(got.values()))
            won.update(top)
            if len(top) > 1:
                ties[what, *top] += 1
            if what == "glasses" and len(top) != 1:
                wrong["glasses", *top] += 1
            if what == "hats" and len([k for k in got if k in mine]) > 1:
                wrong["two of ours", *[k for k in got if k in mine]] += 1
            if what == "hats":
                for k in got:
                    if k not in top and k != "no_headgear" and (k in mine or set(top) & set(mine)):
                        meets[k + " loses to " + " / ".join(top)] += 1
    print(n, "people")
    for title, c in (("WRONG", wrong), ("drawn by lot", ties), ("our hats against others", meets)):
        print("\n" + title + ("" if c else ": nothing"))
        for k, v in c.most_common():
            print("  %6d  %s" % (v, k if isinstance(k, str) else " + ".join(k)))
    print("\nnever won here:", ", ".join(k for k in (*HATS, *GLASSES) if k not in won))
    return bool(wrong)


def main():
    if "--all" in sys.argv:
        bad = check()
    else:
        bad = False
        for name, w in samples():
            print("%-34s %-10s  %-58s %s" % (name, w["date"], short(outcome(HATS, w)[1], COLOURS), short(outcome(GLASSES, w)[1], COLOURS) if w["kind"] == "character" else ""))
    print("\ntaken as no:", ", ".join(sorted(UNKNOWN)) or "nothing")
    sys.exit(bad)


if __name__ == "__main__":
    main()
