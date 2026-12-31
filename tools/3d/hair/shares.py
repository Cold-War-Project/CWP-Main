"""How often each haircut and moustache is worn. Writes the marked blocks of common/genes/cwp_genes_hair.txt and of
cwp_hairstyles.txt and cwp_beards.txt in gfx/portraits/portrait_modifiers.
    python tools/3d/hair/shares.py            writes them
    python tools/3d/hair/shares.py --table    prints the shares in per cent

Between entries of a portrait modifier the game puts on the one with the HIGHEST weight and draws by lot only among equal ones
(seen in the game, December 2026), so weights are not shares. The numbers inside a gene template are. So every kind of man gets
one entry, and its template holds all he may wear, the game's own pieces included.
The years, ages and shares are estimates."""
import re
import sys
from pathlib import Path

MOD = Path(__file__).resolve().parents[3]
PM = MOD / "gfx/portraits/portrait_modifiers"
CIVIL, SOLDIER, FACE = 500, 1050, 500       # above everyday hair (100); soldiers above the military cut (1000), below monks (1100)

LIMIT = 255        # the numbers of one template may not add up to more, or the game logs an error and may never pick the last ones
ERAS = [(None, 1955), (1955, 1966), (1966, 1980), (1980, None)]
AGES = {"young": (None, 30), "middle": (30, 50), "old": (50, None)}
CUTS = ["male_hair_european_04", "male_hair_european_05", "male_hair_european_13"]          # the game's three modern cuts
TASHES = ["male_mustache_european_%s" % n for n in ("05", "06", "07", "08", "10", "12", "13")]  # its moustaches without the grand ones

# cut: share, eras, ages, groups
HAIR = [
    ("game", 90, (0, 1, 2, 3), "young middle old", "west usa britain latin east middle_east"),
    ("side_part_ivy", 120, (1,), "young middle", "west usa britain"),
    ("side_part_medium", 60, (0, 1, 2), "young middle old", "west usa britain latin"),
    ("swept_back_peak", 60, (0, 1, 2), "young middle old", "west usa britain latin east"),
    ("receding_low", 20, (0, 1, 2), "middle", "west usa britain latin east middle_east"),
    ("receding_low", 80, (0, 1, 2), "old", "west usa britain latin east middle_east"),
    ("wavy_short", 30, (1, 2, 3), "young middle old", "west usa britain latin middle_east"),
    ("receding_high", 50, (0, 1, 2, 3), "old", "west usa britain latin east middle_east"),
    ("bald_fringe_short", 30, (0, 1, 2, 3), "old", "west usa britain latin east middle_east"),
    # the barber chart of the 1950s
    ("crew", 60, (0, 1), "young middle", "west usa britain"),
    ("butch", 20, (0, 1), "young middle", "west usa britain"),
    ("flattop", 30, (1,), "young", "usa"),
    ("flattop_boogie", 20, (1,), "young", "usa britain"),
    ("forward_boogie", 20, (1,), "young", "usa britain"),
    ("college_contour", 60, (0, 1), "young middle", "west usa britain"),
    ("professional_contour", 60, (0, 1), "middle", "west usa britain latin"),
    ("hollywood", 40, (0,), "young middle", "west usa britain latin"),
    ("hollywood", 20, (1,), "young middle", "west usa britain latin"),
]
# name: mix, eras, from age, to age, group
SOLDIERS = [
    (dict(game=90, crew=45, butch=36), None, 1966, None, 50, "west"),
    (dict(game=90, crew=45, butch=36), None, 1955, None, 50, "usa"),
    (dict(game=90, crew=45, butch=36), 1955, 1966, 35, 50, "usa"),
    (dict(game=90, crew=45, butch=36, flattop=24), 1955, 1966, None, 35, "usa"),
    (dict(game=90, butch=36), None, 1966, None, 50, "east"),
]

NOT_AFRICAN = "NOT = { has_discrimination_trait = heritage_african_diaspora }"
LATIN = "cwp_portrait_culture_latin_american"
MIDDLE = ["cwp_portrait_culture_caucasian", "cwp_portrait_culture_arab", "cwp_portrait_culture_turko_persian"]


def no(*keys):
    return ["%s = no" % k for k in keys]


def any_of(*rows):
    return ["OR = {"] + ["\t" + r for r in rows] + ["}"]


COUNTRY = "cwp_portrait_character_%s = %s"
WESTERN = ["cwp_portrait_culture_western = yes"] + no("cwp_portrait_culture_east_slavic", LATIN, *MIDDLE) + [NOT_AFRICAN]
# group: conditions on his culture. No man is in two groups; the western ones are told apart by country.
CULTURES = {
    "west": WESTERN, "usa": WESTERN, "britain": WESTERN, "east_other": WESTERN,
    "latin": [LATIN + " = yes"] + no(*MIDDLE) + [NOT_AFRICAN],
    "east_slavic": ["cwp_portrait_culture_east_slavic = yes"] + no(LATIN, *MIDDLE),
    "middle_east": any_of(*(k + " = yes" for k in MIDDLE)) + [NOT_AFRICAN],
}


def countries(groups):
    """The conditions that pick these of the groups west (all others), usa, britain."""
    if groups == {"east_other"}:
        return [COUNTRY % ("communist_country", "yes")]
    if not groups & {"west", "usa", "britain"}:
        return []
    r = [COUNTRY % ("communist_country", "no")]
    if "west" in groups:
        return r + [COUNTRY % (k, "no") for k in ("usa", "britain") if k not in groups]
    return r + (any_of(*(COUNTRY % (k, "yes") for k in sorted(groups))) if len(groups) > 1 else [COUNTRY % (*groups, "yes")])


PARTS = {"east": ("east_slavic", "east_other"), "west": ("west", "britain")}


def when(a, b):
    return (["game_date >= %d.1.1" % a] if a else []) + (["game_date < %d.1.1" % b] if b else [])


def years(a, b):
    return (["age >= %d" % a] if a else []) + (["age < %d" % b] if b else [])


def man(k, clergy=True):
    """The conditions of one weight modifier: an invented man. Clergy have beards of their own or none."""
    culture, groups, dates, ages, soldiers = k
    r = when(*dates) + ["cwp_portrait_character_adult_male = yes"]
    if len(soldiers) == 1:
        r += ["cwp_portrait_character_military = " + ("yes" if True in soldiers else "no")]
    if not clergy:
        r += ["cwp_portrait_character_clergy = no"]
    r += countries(groups) + ["scope:character ?= {", "\tis_historical = no"] + ["\t" + a for a in years(*ages)]
    return r + ["\tculture = {"] + ["\t\t" + c for c in culture] + ["\t}", "}"]


def label(k):
    _, groups, dates, ages, soldiers = k
    who = {(True,): "soldiers, ", (False,): "civilians, "}.get(tuple(soldiers), "")
    age = "" if ages == (None, None) else ", under %d" % ages[1] if not ages[0] else ", %d and over" % ages[0] if not ages[1] else ", %d to %d" % (ages[0], ages[1] - 1)
    return who + " and ".join(sorted(g.replace("_", " ") for g in groups)) + age + ", " + span(*dates)


def joined(a, b):
    """One kind of man for two that differ in one thing only, or None."""
    d = [i for i in range(5) if a[i] != b[i]]
    if len(d) != 1 or d[0] == 0:
        return None
    i = d[0]
    if i in (1, 4):
        new = a[i] | b[i]
    else:
        lo, hi = (a[i], b[i]) if a[i][1] is not None and a[i][1] == b[i][0] else (b[i], a[i])
        if lo[1] is None or lo[1] != hi[0]:
            return None
        new = (lo[0], hi[1])
    return a[:i] + (new,) + a[i + 1:]


class Mixes:
    """Kinds of men with the same mix share one template and one entry."""

    def __init__(self, prefix):
        self.prefix, self.found = prefix, []

    def add(self, mix, weight, *kind):
        mix = {k: v for k, v in mix.items() if v}
        for m in self.found:
            if m[0] == mix and m[1] == weight:
                m[2].append(kind)
                return
        self.found.append((mix, weight, [kind]))

    def named(self):
        for _, _, kinds in self.found:
            again = True
            while again:
                again = False
                for i, a in enumerate(kinds):
                    for b in kinds[i + 1:]:
                        j = joined(a, b)
                        if j:
                            kinds.remove(a)
                            kinds.remove(b)
                            kinds.insert(i, j)
                            again = True
                            break
                    if again:
                        break
        return [("%s_%02d" % (self.prefix, i + 1), mix, w, [(label(k), man(k, self.prefix != "cwp_face_mix")) for k in kinds]) for i, (mix, w, kinds) in enumerate(self.found)]


def men_hair():
    m = Mixes("cwp_hair_mix")
    for g in ("west", "usa", "britain", "latin", "east_slavic", "east_other", "middle_east"):
        for e, (a, b) in enumerate(ERAS):
            for n, (lo, hi) in AGES.items():
                mix = {}
                for cut, share, eras, ages, groups in HAIR:
                    if e in eras and n in ages.split() and (g.split("_")[0] if g.startswith("east") else g) in groups.split():
                        mix[cut] = mix.get(cut, 0) + share
                m.add(mix, CIVIL, CULTURES[g], frozenset([g]), (a, b), (lo, hi), frozenset([False]))
    for mix, a, b, lo, hi, group in SOLDIERS:
        for g in PARTS.get(group, (group,)):
            m.add(mix, SOLDIER, CULTURES[g], frozenset([g]), (a, b), (lo, hi), frozenset([True]))
    return m


def span(a, b):
    return "%s to %s" % (a or 1946, b - 1 if b else 2046)


OLD_CULTURES = ["cwp_portrait_culture_chinese", "cwp_portrait_culture_korean"]
ARAB = any_of("cwp_portrait_culture_arab = yes", "cwp_portrait_culture_steppe = yes")
VIET = "has_discrimination_trait = heritage_vietnamese"
EAST_ASIA = any_of(*(k + " = yes" for k in OLD_CULTURES), VIET)
AFRICAN = "cwp_portrait_culture_african"
BEARDS = {k: ["male_beard_%s_0%d" % (k, i + 1) for i in range(n)] for k, n in (("arabic", 2), ("african", 4), ("asian", 3))}


def men_faces():
    m = Mixes("cwp_face_mix")
    none = 100
    # group: culture, ages, [(from, to, moustaches of the game before 1980 and after, other pieces)]
    west = ["cwp_portrait_culture_western = yes"] + no("cwp_portrait_culture_east_slavic", LATIN, *MIDDLE, "cwp_portrait_culture_steppe") + [NOT_AFRICAN]
    slav = ["cwp_portrait_culture_east_slavic = yes"] + no(LATIN, *MIDDLE, "cwp_portrait_culture_steppe")
    latin = [LATIN + " = yes"] + no(*MIDDLE, "cwp_portrait_culture_steppe") + [NOT_AFRICAN]
    cauc = ["cwp_portrait_culture_caucasian = yes"] + no(*MIDDLE[1:], "cwp_portrait_culture_steppe")
    arab, turk = ["cwp_portrait_culture_arab = yes"], ["cwp_portrait_culture_turko_persian = yes"] + no("cwp_portrait_culture_arab")
    steppe = ["cwp_portrait_culture_steppe = yes"] + no("cwp_portrait_culture_arab", MIDDLE[2])
    african = [AFRICAN + " = yes"] + no("cwp_portrait_culture_arab", MIDDLE[2], "cwp_portrait_culture_steppe")
    asia = EAST_ASIA + no("cwp_portrait_culture_steppe")
    # all others: whoever is in none of the lists above
    rest = no("cwp_portrait_culture_western", "cwp_portrait_culture_east_slavic", LATIN, *MIDDLE, "cwp_portrait_culture_steppe", AFRICAN)
    diaspora = ["has_discrimination_trait = heritage_african_diaspora"] + no(*MIDDLE, "cwp_portrait_culture_steppe", AFRICAN)
    rest_young = rest + [NOT_AFRICAN]
    rest_old = rest + [NOT_AFRICAN] + ["NOT = { %s = yes }" % k for k in OLD_CULTURES] + ["NOT = { %s }" % VIET]
    P, Y, T, S = "pencil", "pyramid", "thick", "late_stalin"
    rows = [
        ("western", west, (None, None), [(None, 1955, 40, {P: 15, Y: 15}), (1955, 1960, 40, {P: 15}), (1960, 1980, 40, {}), (1980, None, 0, {})]),
        ("latin", latin, (None, None), [(None, 1960, 40, {P: 15}), (1960, 1980, 40, {}), (1980, None, 0, {})]),
        ("east slavic", slav, (None, 50), [(None, 1955, 40, {Y: 15}), (1955, 1980, 40, {}), (1980, None, 0, {})]),
        ("east slavic", slav, (50, None), [(None, 1955, 40, {Y: 15, S: 20}), (1955, 1960, 40, {S: 20}), (1960, 1980, 40, {}), (1980, None, 0, {})]),
        ("caucasian", cauc, (None, 50), [(None, 1980, 40, {T: 100}), (1980, None, 0, {T: 100})]),
        ("caucasian", cauc, (50, None), [(None, 1960, 40, {T: 100, S: 20}), (1960, 1980, 40, {T: 100}), (1980, None, 0, {T: 100})]),
        ("arab", arab, (None, None), [(None, 1980, 40, {T: 100, "arabic": 70}), (1980, None, 0, {T: 100, "arabic": 70})]),
        ("turkey, iran", turk, (None, None), [(None, 1980, 140, {T: 100}), (1980, None, 100, {T: 100})]),
        ("steppe", steppe, (None, None), [(None, 1980, 40, {"arabic": 70}), (1980, None, 0, {"arabic": 70})]),
        ("african", african, (None, None), [(None, 1980, 40, {"african": 40}), (1980, None, 0, {"african": 40})]),
        ("african diaspora", diaspora, (None, None), [(None, 1980, 40, {}), (1980, None, 0, {})]),
        ("east asian", asia, (50, None), [(None, 1980, 40, {"asian": 10}), (1980, None, 0, {"asian": 10})]),
        ("others", rest_young, (None, 50), [(None, 1980, 40, {}), (1980, None, 0, {})]),
        ("others", rest_old, (50, None), [(None, 1980, 40, {}), (1980, None, 0, {})]),
    ]
    for name, culture, ages, spans in rows:
        for a, b, game, own in spans:
            for soldier in (False, True):
                mix = dict(own, none=none, game=game + 40 * soldier)
                if set(k for k, v in mix.items() if v) == {"none"}:
                    continue                                       # clean-shaven: cwp_clean_shaven does it
                m.add(mix, FACE, culture, frozenset([name]), (a, b), ages, frozenset([soldier]))
    return m


def pieces(mix, own, game):
    """Names and whole numbers. A share of the game's pieces is divided among them."""
    out = []
    for k, v in mix.items():
        if k == "none":
            out.append(("empty", v))
        elif k == "game":
            out += [(g, v / len(game)) for g in game]
        elif k in BEARDS:
            out += [(g, v / len(BEARDS[k])) for g in BEARDS[k]]
        else:
            out.append((own % k, v))
    for q in (1, 2, 3, 4, 5, 6, 7, 8, 12, 14, 21, 28, 42, 84):
        if all(abs(v * q - round(v * q)) < 1e-6 for _, v in out):
            break
    w = [round(v * q) for _, v in out]
    from math import gcd
    d = gcd(*w)
    w = [x // d for x in w]
    top, exact = LIMIT, w
    while sum(w) > LIMIT:
        w = [max(1, round(x * top / sum(exact))) for x in exact]
        top -= 1
    return [(n, x) for (n, _), x in zip(out, w)]


def template(name, index, rows, female=(("empty", 1),)):
    t = "\t\t\t%s = {\n\t\t\t\tindex = %d\n" % (name, index)
    for sex, r in (("male", rows), ("female", female)):
        t += "\t\t\t\t%s = {\n%s\t\t\t\t}\n" % (sex, "".join("\t\t\t\t\t%d = %s\n" % (x, n) for n, x in r))
    boys = "girl" if female[0][0] != "empty" else "female"
    return t + ("\t\t\t\tboy = male\n\t\t\t\tgirl = female\n" if boys == "girl" else "\t\t\t\tboy = female\n\t\t\t\tgirl = female\n") + "\t\t\t}\n"


def accessory(mode, gene, temp):
    return "\t\t\taccessory = {\n\t\t\t\tmode = %s\n\t\t\t\tgene = %s\n\t\t\t\ttemplate = %s\n\t\t\t\trange = { 0 1 }\n\t\t\t}\n" % (mode, gene, temp)


def entry(name, parts, weight, kinds):
    t = "\t%s = {\n\t\tdna_modifiers = {\n%s\t\t}\n\t\tweight = {\n\t\t\tbase = 0\n" % (name, "".join(parts))
    for label, rows in kinds:
        t += "\t\t\tmodifier = { # %s\n\t\t\t\tadd = %d\n%s\t\t\t}\n" % (label[0].upper() + label[1:], weight, "".join("\t\t\t\t" + r + "\n" for r in rows))
    return t + "\t\t}\n\t}\n"


def block(path, name, text, indent):
    """Replaces what stands between the two marker lines."""
    raw = path.read_bytes().decode("utf-8")
    a, b = "%s# >>> %s: written by tools/3d/hair/shares.py, do not edit by hand\n" % (indent, name), "%s# <<< %s\n" % (indent, name)
    i, j = raw.index(a) + len(a), raw.index(b)
    path.write_bytes((raw[:i] + text + raw[j:]).encode("utf-8"))


WOMEN = [("female_hair_european_04", 1), ("female_hair_european_short_haircut_01", 3)]

if __name__ == "__main__":
    hair, face = men_hair(), men_faces()
    lists = [(n, pieces(mix, "cwp_male_hair_%s_01", CUTS), w, k) for n, mix, w, k in hair.named()], \
            [(n, pieces(mix, "cwp_male_mustache_%s_01", TASHES), w, k) for n, mix, w, k in face.named()]
    if "--table" in sys.argv:
        for l in lists:
            for n, rows, w, kinds in l:
                s = sum(x for _, x in rows)
                print(n, "|", "; ".join(k for k, _ in kinds))
                print("   ", ", ".join("%s %d%%" % (re.sub(r"^cwp_male_(?:hair|mustache)_(.*)_01$", r"\1", r), round(100 * x / s)) for r, x in rows))
        sys.exit()
    genes = MOD / "common/genes/cwp_genes_hair.txt"
    text = "\n".join(template(n, 16 + i, rows) for i, (n, rows, _, _) in enumerate(lists[0]))
    text += "\n" + template("cwp_womens_later_hair", 16 + len(lists[0]), [("empty", 1)], WOMEN)
    block(genes, "haircuts", text, "\t\t\t")
    block(genes, "moustaches", "\n".join(template(n, 5 + i, rows) for i, (n, rows, _, _) in enumerate(lists[1])), "\t\t\t")
    empty = accessory("replace", "hairstyles", "no_hairstyles")
    block(PM / "cwp_hairstyles.txt", "shares", "\n".join(entry(n, [empty, accessory("add", "cwp_hairstyles", n)], w, k) for n, _, w, k in lists[0]), "\t")
    empty = accessory("replace", "beards", "no_beard") + accessory("replace", "mustaches", "no_mustache")
    block(PM / "cwp_beards.txt", "shares", "\n".join(entry(n, [empty, accessory("add", "cwp_mustaches", n)], w, k) for n, _, w, k in lists[1]), "\t")
