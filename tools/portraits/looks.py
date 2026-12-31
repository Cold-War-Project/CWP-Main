"""What invented people wear and how their hair looks, by culture and decade, worked out from the script itself.

    VIC3=<the game folder> python3 tools/portraits/looks.py [hair|beard|clothes|hats] [women] [pops] [soldiers]

VIC3 names the folder `game` of the installed game or a copy of its text files (read only). The rule is the game's: the highest weight in a
group of portrait_modifiers wins, equal weights are drawn by lot, and the numbers in a gene template are shares."""
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/3d/clothes/hats"))
import who_wears as w  # noqa: E402

MALE, FEMALE = {}, {}
for root in (w.GAME, w.MOD):
    for f in sorted((root / "common/genes").glob("*.txt")):
        for top, _, a in w.parse(f):
            for kind, _, genes in ([(top, None, a)] if top == "accessory_genes" else a if isinstance(a, list) else ()):
                for gene, _, body in genes if kind == "accessory_genes" else ():
                    for t, _, b in body:
                        if isinstance(b, list):
                            m, x = w.field(b, "male"), w.field(b, "female")
                            MALE[gene, t], FEMALE[gene, t] = x if m == "female" else m, m if x == "male" else x
CULTURES = {
    "USA": ("american", "heritage_christian", False), "Britain": ("english", "heritage_christian", False),
    "France": ("french", "heritage_christian", False), "West Germany": ("north_german", "heritage_christian", False),
    "black Americans": ("afro_american", "heritage_christian", False), "Poland": ("polish", "heritage_christian", True),
    "Russia": ("russian", "heritage_christian", True), "Mexico": ("mexican", "heritage_christian", False),
    "Peru, Quechua": ("andean", "heritage_christian", False), "Turkey": ("turkish", "heritage_islamic", False),
    "Iran": ("persian", "heritage_islamic", False), "Israel": ("sephardic", "heritage_jewish", False), "Georgia": ("georgian", "heritage_christian", True),
    "Egypt": ("arab", "heritage_islamic", False), "Kazakhs": ("kazak", "heritage_islamic", True),
    "Tibet": ("tibetan", "heritage_dharmic", False), "China": ("han", "heritage_dharmic", True), "Taiwan": ("han", "heritage_dharmic", False),
    "Japan": ("japanese", "heritage_dharmic", False), "Korea": ("korean", "heritage_dharmic", False),
    "Vietnam": ("vietnamese", "heritage_dharmic", False), "Thailand": ("thai", "heritage_dharmic", False),
    "Java": ("javan", "heritage_islamic", False), "India": ("bihari", "heritage_dharmic", False), "Pakistan": ("punjabi", "heritage_islamic", False),
    "Nigeria": ("yoruba", "heritage_christian", False), "Hausa": ("hausa", "heritage_islamic", False),
    "Ethiopia": ("amhara", "heritage_christian", False), "South African whites": ("boer", "heritage_christian", False),
    "Maori": ("maori", "heritage_christian", False),
}
YEARS = (1946, 1955, 1962, 1970, 1977, 1985, 2000)
FILES = {"hair": "cwp_hairstyles.txt", "beard": "cwp_beards.txt", "clothes": "cwp_clothes.txt", "hats": "cwp_headgear.txt"}


def cut(things, lo, hi):
    """The pieces of a template between the two ends of a range, with their shares of it."""
    total, at, out = sum(float(n) for n, _, _ in things) or 1, 0, collections.Counter()
    for n, _, t in things:
        a, b = at, at + float(n) / total
        at = b
        s = max(0, min(b, hi) - max(a, lo))
        if s > 1e-9 or lo == hi and a <= lo < b:
            out[t.strip('"') if isinstance(t, str) else "?"] += s / (hi - lo) if hi > lo else 1
    return out


def worn(entries, p, genes=None):
    got = w.weights(entries, p)
    if not got:
        return {"(own DNA)": 1}
    top = [k for k, v in got.items() if v == max(got.values())]
    out = collections.Counter()
    for k in top:
        some = collections.Counter()
        for kind, _, a in w.field(entries[k], "dna_modifiers"):
            if kind != "accessory" or genes and w.field(a, "gene") not in genes:
                continue
            g, t, acc = w.field(a, "gene"), w.field(a, "template"), w.field(a, "accessory")
            r = w.field(a, "range")
            lo, hi = (float(r[0][0]), float(r[1][0])) if r else (0, 1)
            things = [("1", "=", acc)] if acc else (FEMALE if p.get("is_female") else MALE).get((g, t))
            for x, s in cut(things or [], lo, hi).items():
                if x not in ("empty", "0"):
                    some[x] += s
        for x, s in some.items():
            out[x] += s / len(top)
        if not some or sum(some.values()) < 0.999:
            out["-"] += max(0, 1 - sum(some.values())) / len(top)
    return out


def person(name, year, age=50, month=6, **k):
    c, r, com = CULTURES[name]
    d = {"kind": "character", "roles": ("politician",), "ig": "ig_intelligentsia", "culture": c, "religion": r, "communist": com,
         "date": "%d.%d.1" % (year, month), "age": age}
    return {**d, **k}


def short(o):
    o = collections.Counter({re.sub(r"^(cwp_)?(fe)?male_|_entity$", "", k): v for k, v in o.items()})
    return ", ".join("%s %d" % (k, round(100 * v)) for k, v in o.most_common(12) if v > .004)


def main():
    what = [a for a in sys.argv[1:] if a in FILES] or list(FILES)
    for f in what:
        entries = w.group(FILES[f])
        print("==", f)
        last = {}
        for name in CULTURES:
            for age in (30, 60):
                line = None
                for y in YEARS:
                    k = {}
                    if "women" in sys.argv:
                        k["is_female"] = True
                    if "soldiers" in sys.argv:
                        k.update(roles=("general",), ig="ig_armed_forces")
                    s = short(worn(entries, person(name, y, age, **k)))
                    if s != line:
                        print("%-22s %d %d  %s" % (name, age, y, s))
                    line = s
        del last
    print("taken as no:", ", ".join(sorted(w.UNKNOWN)))


if __name__ == "__main__":
    main()
