"""Who wears which haircut, moustache and beard, by culture, decade, age and office. Writes the marked blocks of
common/genes/cwp_genes_hair.txt and of cwp_hairstyles.txt and cwp_beards.txt in gfx/portraits/portrait_modifiers.
    python tools/3d/hair/shares.py            writes them
    python tools/3d/hair/shares.py --table    prints the shares in per cent

Between entries of a portrait modifier the game puts on the one with the HIGHEST weight and draws by lot only among equal ones
(seen in the game, December 2026), so weights are not shares. The numbers inside a gene template are. So every kind of person gets
one entry, and its template holds all he may wear, the game's own pieces included.
A beard needs a moustache of another gene with it. So men who may have one get a second entry of the same weight, always with a
moustache and for a part with a beard: half of these men wear that one.
The years, ages and shares are estimates from photographs and general knowledge, not from counts."""
import re
import sys
from pathlib import Path

MOD = Path(__file__).resolve().parents[3]
PM = MOD / "gfx/portraits/portrait_modifiers"
WEIGHT, CLERGY = 500, 2000        # above everyday hair (100); shaven monks have 1100, Sikhs and bearded clergy 2000
LIMIT = 255        # the numbers of one template may not add up to more, or the game logs an error and may never pick the last ones
SAFE = 253         # the most that the game has taken without an error; 255 itself gave one
TOP = 127          # the game's own genes end at index 125; not known what lies beyond 127

# ---------------------------------------------------------------- the pieces
GAME_HAIR = {"g04": "male_hair_european_04", "g05": "male_hair_european_05", "g13": "male_hair_european_13",   # its modern cuts
             "g16": "male_hair_european_16",        # long fringe, the 1960s and later
             "g10": "male_hair_european_10",        # full sides over the ears, the 1970s
             "g07": "male_hair_european_07",        # parted in the middle, the 1970s and 1990s
             "g12": "male_hair_european_12",        # big curls, the 1970s
             "i02": "male_hair_indian_02",          # combed back and long, the 1970s
             "a01": "male_hair_african_01", "a02": "male_hair_african_02", "a04": "male_hair_african_04"}      # short, fuller, receding
WOMEN = {"bun": "female_hair_european_04", "short": "female_hair_european_short_haircut_01",
         "low": "female_hair_indian_03",            # parted and tied low at the nape
         "loose": "female_hair_arabic_01", "afro": "female_hair_african_02"}
TASH = {"e01": "male_mustache_european_01", "e05": "male_mustache_european_05", "e06": "male_mustache_european_06",
        "a02": "male_mustache_african_02", "a03": "male_mustache_african_03", "i01": "male_mustache_indian_01",
        "pratap": "male_mustache_indian_pratap_singh", "as1": "male_mustache_asian_01"}
BEARD = {"stubble": "male_beard_african_04", "short": "male_beard_african_01", "goatee": "male_beard_european_02",
         "round": "male_beard_european_06", "curly": "male_beard_european_09", "medium": "male_beard_arabic_01",
         "long": "male_beard_arabic_02", "wisp": "male_beard_asian_02", "straight": "male_beard_asian_03",
         "sikh": "male_beard_indian_01", "sikh_long": "male_beard_indian_02"}
# Left out on purpose, the 19th century: hair 01, 03, 06, moustaches 03, 04, 07, 08, 10, 12, 13, beards without a moustache, mutton chops.

# ---------------------------------------------------------------- cultures: (traits, trait groups, traits taken out)
CULTURES = {
    "western": ((), ("european",), ("latin_american_settler", "east_slavic", "georgian", "north_caucasian")),
    "latin": (("latin_american_settler",), (), ()),
    "east_slavic": (("east_slavic",), (), ()),
    "caucasian": (("georgian", "north_caucasian"), (), ()),
    "arab": (("arab",), (), ()),
    "anatolian": (("anatolian",), (), ()),
    "iranian": (("iranian",), (), ()),
    "sephardic": (("sephardic",), (), ()),
    "african": (("melanesian",), ("african",), ("african_diaspora",)),
    "diaspora": (("african_diaspora",), (), ()),
    "south_asian": ((), ("south_asian",), ()),
    "southeast_asian": ((), ("southeast_asian",), ()),
    "east_asian": ((), ("east_asian", "north_asian"), ()),
    "central_asian": ((), ("central_asian",), ()),
    "american_indian": ((), ("indigenous_american",), ()),
    "oceanic": (("polynesian", "micronesian", "australian"), (), ()),
}
COUNTRIES = ("usa", "britain", "communist", "other")
ALL = frozenset(COUNTRIES)
NAMES = dict(usa="the USA", britain="Britain", communist="communist countries", other="other countries")


def region(culture, country):
    """The fashion he follows."""
    if culture == "western":
        return {"communist": "red", "other": "west"}.get(country, country)
    if culture in ("southeast_asian", "east_asian"):
        return "asia_red" if country == "communist" else "asia"
    return {"latin": "latin", "east_slavic": "red", "central_asian": "red", "south_asian": "south", "african": "african",
            "diaspora": "diaspora", "american_indian": "islands", "oceanic": "islands"}.get(culture, "middle")


def split(culture):
    """The countries told apart for a culture."""
    if culture == "western":
        return [frozenset([c]) for c in COUNTRIES]
    if culture in ("southeast_asian", "east_asian"):
        return [frozenset(["communist"]), ALL - {"communist"}]
    return [ALL]


# ---------------------------------------------------------------- haircuts
ERAS = [(None, 1955), (1955, 1966), (1966, 1980), (1980, None)]
AGES = {"young": (None, 30), "middle": (30, 50), "old": (50, None)}
W = "west usa britain latin"
FINE = W + " red middle south asia asia_red islands"      # straight or wavy hair: everyone but Africans and their descendants
Y, M, O = "young", "middle", "old"
# cut: share, eras, ages, regions
HAIR = [
    ("g04", 30, (0, 1, 2, 3), "young middle old", FINE),
    ("g05", 30, (0, 1, 2, 3), "middle old", FINE),
    ("g13", 30, (0, 1, 2, 3), "young middle old", FINE),
    ("side_part_ivy", 120, (1,), "young middle", "west usa britain"),
    ("side_part_ivy", 60, (3,), "young middle", W + " asia"),
    ("side_part_ivy", 40, (3,), "young middle", "red middle south islands asia_red"),
    ("side_part_medium", 60, (0, 1, 2, 3), "young middle old", W + " south asia"),
    ("side_part_medium", 40, (0, 1, 2, 3), "young middle old", "red middle asia_red islands"),
    ("swept_back_peak", 60, (0, 1, 2), "young middle old", W + " red middle"),
    ("swept_back_peak", 40, (0, 1, 2), "young middle old", "south asia asia_red islands"),
    ("swept_back_peak", 20, (3,), "middle old", FINE),
    ("receding_low", 20, (0, 1, 2), "middle", FINE),
    ("receding_low", 70, (0, 1, 2, 3), "old", FINE),
    ("wavy_short", 30, (1, 2, 3), "young middle old", W),
    ("wavy_short", 50, (0, 1, 2, 3), "young middle old", "middle south"),
    ("wavy_short", 30, (0, 1), "young middle", "diaspora"),                       # straightened waves
    ("receding_high", 50, (0, 1, 2, 3), "old", FINE),
    ("bald_fringe_short", 30, (0, 1, 2, 3), "old", FINE),
    # the barber chart of the 1950s, and short sides again from the 1980s
    ("crew", 60, (0, 1), "young middle", "west usa britain"),
    ("crew", 30, (3,), "young middle", W + " red middle asia"),
    ("butch", 20, (0, 1), "young middle", "west usa britain asia"),
    ("butch", 40, (0, 1, 2, 3), "young", "red asia_red"),
    ("butch", 25, (3,), "young middle", W + " middle asia islands"),
    ("flattop", 30, (1,), "young", "usa"),
    ("flattop_boogie", 20, (1,), "young", "usa britain"),
    ("forward_boogie", 20, (1,), "young", "usa britain"),
    ("college_contour", 60, (0, 1), "young middle", "west usa britain"),
    ("college_contour", 50, (3,), "young middle", W + " red middle asia"),
    ("professional_contour", 60, (0, 1), "middle", "west usa britain latin asia"),
    ("professional_contour", 40, (0, 1), "middle", "middle south red"),
    ("hollywood", 40, (0,), "young middle", "west usa britain latin"),
    ("hollywood", 20, (1,), "young middle", "west usa britain latin"),
    ("hollywood", 30, (0, 1), "young middle", "middle south"),
    # the 1960s and 1970s: hair over the ears
    ("g16", 25, (1,), "young", "britain asia"),
    ("g16", 60, (2,), "young", W + " asia"),
    ("g16", 25, (2,), "middle", W + " asia"),
    ("g16", 25, (2,), "young", "red middle south islands"),
    ("g16", 30, (3,), "young", FINE),
    ("g10", 50, (2,), "young middle", W + " middle south"),
    ("g10", 20, (2,), "old", W + " middle south"),
    ("g10", 25, (2,), "young middle", "red asia islands"),
    ("g07", 20, (2,), "young", W),
    ("g07", 20, (3,), "young", W + " red asia"),
    ("g12", 12, (2,), "young", W + " middle"),
    ("i02", 25, (2,), "young middle", "latin middle south islands"),
    ("i02", 12, (2,), "young", "west usa britain"),
    ("i02", 12, (3,), "young middle", "latin middle south islands"),
    # tightly curled hair
    ("a01", 100, (0, 1, 2, 3), "young middle old", "african diaspora"),
    ("a02", 25, (0, 1), "young middle old", "african diaspora"),
    ("a02", 70, (2,), "young middle", "african"),
    ("a02", 90, (2,), "young middle", "diaspora"),                                # the Afro
    ("a02", 30, (2,), "old", "african diaspora"),
    ("a02", 15, (3,), "young middle old", "african diaspora"),
    ("a04", 25, (0, 1, 2, 3), "middle", "african diaspora"),
    ("a04", 90, (0, 1, 2, 3), "old", "african diaspora"),
    ("butch", 50, (0, 1, 2), "young middle old", "african"),
    ("butch", 25, (0, 1, 2), "young middle old", "diaspora"),
    ("butch", 90, (3,), "young middle old", "african diaspora"),
]
# soldiers, without g05, which has no flat version for caps: cut, share, eras, ages, regions
SOLDIERS = [
    ("g13", 45, (0, 1, 2, 3), "young middle old", FINE),
    ("g04", 20, (0, 1, 2, 3), "young middle old", FINE),
    ("butch", 36, (0, 1, 2, 3), "young middle", FINE),
    ("crew", 45, (0, 1), "young middle", W),
    ("crew", 25, (2, 3), "young middle", W),
    ("flattop", 24, (1,), "young", "usa"),
    ("college_contour", 40, (1, 2, 3), "young middle", W + " asia middle south"),
    ("side_part_medium", 25, (0, 1, 2, 3), "middle old", FINE),
    ("receding_low", 50, (0, 1, 2, 3), "old", FINE),
    ("receding_high", 30, (0, 1, 2, 3), "old", FINE),
    ("bald_fringe_short", 20, (0, 1, 2, 3), "old", FINE),
    ("a01", 90, (0, 1, 2, 3), "young middle old", "african diaspora"),
    ("butch", 90, (0, 1, 2, 3), "young middle old", "african diaspora"),
    ("a04", 60, (0, 1, 2, 3), "old", "african diaspora"),
]
# women: cut, share, eras, ages, regions
HERS = [
    ("bun", 50, (0, 1), "young middle old", W + " red"),
    ("short", 50, (0, 1), "young middle old", W + " red"),
    ("bun", 15, (2, 3), "young", W + " red"), ("bun", 25, (2,), "middle old", W + " red"), ("bun", 15, (3,), "middle old", W + " red"),
    ("short", 40, (2, 3), "young", W + " red"), ("short", 65, (2, 3), "middle", W + " red"), ("short", 80, (2, 3), "old", W + " red"),
    ("loose", 45, (2, 3), "young", W), ("loose", 25, (2, 3), "young", "red"), ("loose", 25, (3,), "middle", W + " red"),
    ("bun", 35, (0, 1, 2), "young middle old", "middle"), ("low", 30, (0, 1, 2, 3), "young middle old", "middle"),
    ("short", 25, (0, 1, 2, 3), "young middle old", "middle"), ("bun", 20, (3,), "young middle old", "middle"),
    ("loose", 20, (2, 3), "young", "middle"),
    ("low", 75, (0, 1, 2, 3), "young middle old", "south"), ("bun", 25, (0, 1, 2, 3), "young middle old", "south"),
    ("short", 15, (2, 3), "middle old", "south"), ("loose", 20, (3,), "young", "south"),
    ("low", 30, (0, 1, 2, 3), "young middle old", "asia"), ("bun", 30, (0, 1), "young middle old", "asia"), ("bun", 15, (2, 3), "young middle old", "asia"),
    ("short", 40, (0, 1), "young middle old", "asia"), ("short", 60, (2, 3), "young middle old", "asia"), ("loose", 25, (2, 3), "young", "asia"),
    ("short", 70, (0, 1, 2, 3), "young middle old", "asia_red"), ("low", 30, (0, 1, 2, 3), "young middle old", "asia_red"),
    ("loose", 20, (3,), "young", "asia_red"),
    ("low", 60, (0, 1), "young middle old", "african"), ("afro", 25, (0, 1), "young middle old", "african"), ("short", 15, (0, 1), "young middle old", "african"),
    ("afro", 55, (2,), "young middle", "african"), ("afro", 25, (2,), "old", "african"), ("low", 40, (2, 3), "young middle old", "african"),
    ("afro", 25, (3,), "young middle old", "african"), ("short", 20, (2, 3), "young middle old", "african"),
    ("short", 50, (0, 1), "young middle old", "diaspora"), ("bun", 25, (0, 1), "young middle old", "diaspora"), ("low", 25, (0, 1, 2, 3), "young middle old", "diaspora"),
    ("afro", 50, (2,), "young middle", "diaspora"), ("afro", 25, (2,), "old", "diaspora"), ("afro", 25, (3,), "young middle old", "diaspora"),
    ("short", 40, (2, 3), "young middle old", "diaspora"), ("loose", 15, (3,), "young", "diaspora"),
    ("low", 40, (0, 1, 2, 3), "young middle old", "islands"), ("loose", 30, (0, 1, 2, 3), "young middle", "islands"),
    ("bun", 20, (0, 1, 2, 3), "young middle old", "islands"), ("short", 15, (2, 3), "young middle old", "islands"),
]

# ---------------------------------------------------------------- moustaches and beards
FACES = [(None, 1955), (1955, 1967), (1967, 1983), (1983, 2008), (2008, None)]
STYLES = {
    "classic": dict(pencil=4, pyramid=3, e01=3, a03=3), "fifties": dict(pencil=3, e01=3, a03=3),
    "seventies": dict(e06=4, e01=3, e05=2, thick=2, a02=2), "eighties": dict(e01=4, e06=2, thick=2, a02=2), "modern": dict(e01=3, a02=3),
    "thin": dict(a03=5, a02=3, pencil=2), "full": dict(thick=5, e01=2, a02=3, i01=2, a03=1), "indian": dict(i01=4, thick=3, a02=3, a03=1),
    "stalin": dict(late_stalin=3, pyramid=3, e01=2), "clergy": dict(e01=2, a02=1), "sikh": dict(i01=2, e06=2, pratap=1), "elder": dict(as1=1, a02=1, a03=1), "asian_clergy": dict(none=2, a03=3),
}
BEARDS = {
    "hippie": dict(short=2, medium=2, round=1, curly=1), "barbudo": dict(medium=2, short=2, curly=1), "trimmed": dict(stubble=3, short=2),
    "gulf": dict(goatee=2, short=2, stubble=2, medium=1), "iranian": dict(stubble=2, short=2, medium=2), "african": dict(goatee=2, stubble=2, short=2),
    "elder": dict(wisp=2, straight=1), "village": dict(medium=2, round=1, curly=1),
    "muslim_clergy": dict(medium=2, long=2, short=1), "asian_muslim_clergy": dict(goatee=2, wisp=3), "full_clergy": dict(long=2, curly=2, straight=2, medium=1),
    "sikh": dict(sikh=2, sikh_long=2, medium=1),
}
FIVE = lambda *styles: styles if len(styles) == 5 else styles * 5
WEST_YEARS = [(10, 22, 15), (8, 15, 12), (22, 15, 18), (14, 10, 12), (4, 6, 3)]
WEST_STYLES = ("classic", "fifties", "seventies", "eighties", "modern")
# cultures, countries: style of each span; per cent with a moustache under 50, over 50, soldiers
LIP = [
    (("western", "sephardic"), ALL - {"britain"}, WEST_STYLES, WEST_YEARS),
    (("western", "sephardic"), frozenset(["britain"]), WEST_STYLES, [(14, 28, 40), (10, 20, 25)] + WEST_YEARS[2:]),
    (("latin",), ALL, WEST_STYLES, [(28, 35, 35), (28, 35, 35), (35, 30, 35), (25, 22, 25), (8, 10, 6)]),
    (("east_slavic",), ALL, ("stalin",) + WEST_STYLES[1:], [(10, 30, 18), (5, 12, 6), (12, 12, 8), (12, 12, 8), (4, 6, 3)]),
    (("caucasian",), ALL, FIVE("full"), [(45, 55, 50)] * 3 + [(40, 45, 40), (15, 25, 15)]),
    (("arab", "iranian", "anatolian"), ALL, FIVE("full"), [(12, 12, 60)] * 4 + [(12, 12, 40)]),
    (("south_asian",), ALL, FIVE("indian"), [(12, 12, 65)] * 4 + [(12, 12, 50)]),
    (("african",), ALL, FIVE("thin"), [(20, 30, 25)] * 4 + [(10, 20, 10)]),
    (("diaspora",), ALL, FIVE("thin"), [(35, 40, 40)] * 4 + [(15, 25, 15)]),
    (("southeast_asian", "central_asian", "oceanic", "american_indian"), ALL, FIVE("thin"), [(12, 18, 12)] * 4 + [(6, 10, 6)]),
    (("east_asian",), ALL, FIVE("thin"), [(4, 8, 4)] * 5),
]
# Half of these civilians always have a moustache, and of that half this many per cent a beard too.
# cultures, years, ages, who, pops as well, moustache, beard, per cent
CHIN = [
    (("western", "sephardic", "east_slavic"), (1967, 1983), (None, 60), "radical", True, "seventies", "hippie", 60),
    (("latin",), (1955, 1995), (None, 60), "radical", True, "seventies", "barbudo", 65),
    (("western", "sephardic", "east_slavic", "latin", "caucasian"), (2008, None), (25, 50), "", True, "modern", "trimmed", 85),
    (("arab",), (None, 1980), (None, None), "", True, "full", "gulf", 15),
    (("arab",), (1980, None), (None, None), "", True, "full", "gulf", 40),
    (("iranian",), (None, None), (None, None), "not_theocracy", True, "full", "iranian", 12),
    (("iranian",), (None, None), (None, None), "theocracy", True, "full", "iranian", 60),       # the beard of the Islamic Republic, whenever it comes
    (("anatolian",), (None, 2008), (None, None), "", True, "full", "trimmed", 8),
    (("anatolian",), (2008, None), (None, None), "", True, "full", "trimmed", 60),
    (("south_asian",), (None, None), (None, None), "muslim", True, "indian", "iranian", 30),
    (("south_asian",), (None, None), (None, None), "not_muslim", True, "indian", "trimmed", 6),
    (("african",), (1955, 1995), (None, None), "radical", True, "thin", "african", 60),
    (("diaspora",), (1965, 1985), (None, 60), "radical", True, "thin", "african", 60),
    (("african", "diaspora"), (2008, None), (25, 50), "", True, "thin", "trimmed", 70),
    (("east_asian", "southeast_asian"), (None, 1975), (60, None), "radical", False, "elder", "elder", 40),
    (("central_asian",), (None, 1995), (60, None), "", False, "elder", "elder", 50),
    (("east_slavic",), (None, 1955), (55, None), "rural", True, "stalin", "village", 40),
]
WHO = {     # the conditions of a character and of a pop
    "": ([], []),
    "radical": (["OR = {", "\thas_role_of_type = agitator", "\tis_interest_group_type = ig_intelligentsia", "}"], ["is_pop_type = academics"]),
    "rural": (["is_interest_group_type = ig_rural_folk"], ["OR = {", "\tis_pop_type = farmers", "\tis_pop_type = peasants", "}"]),
    "theocracy": (["owner ?= { has_law_or_variant = law_type:law_theocracy }"],) * 2,
    "not_theocracy": (["NOT = {", "\towner ?= { has_law_or_variant = law_type:law_theocracy }", "}"],) * 2,
    "muslim": (["religion = { has_discrimination_trait = heritage_islamic }"],) * 2,
    "not_muslim": (["religion = {", "\tNOT = { has_discrimination_trait = heritage_islamic }", "}"],) * 2,
}
# Entries written by hand in cwp_beards.txt use these pairs of templates: moustache, beard, per cent with a beard.
FIXED = {"cwp_muslim_clergy": ("clergy", "muslim_clergy", 100), "cwp_asian_muslim_clergy": ("asian_clergy", "asian_muslim_clergy", 60),
         "cwp_full_clergy": ("clergy", "full_clergy", 100), "cwp_sikh": ("sikh", "sikh", 100)}


# ---------------------------------------------------------------- kinds of people
def any_of(rows):
    return list(rows) if len(rows) == 1 and isinstance(rows[0], str) else \
        ["OR = {"] + ["\t" + x for r in rows for x in ([r] if isinstance(r, str) else ["AND = {"] + ["\t" + y for y in r] + ["}"])] + ["}"]


def of_cultures(names):
    taken = {t for n in names for t in CULTURES[n][0]}
    held = {t for n in names for t in CULTURES[n][2]} & taken          # taken out of a group, but in this list by itself: leave it in
    rows = []
    for n in CULTURES:
        if n in names:
            traits, groups, out = CULTURES[n]
            rows += ["has_discrimination_trait = heritage_" + t for t in traits if t not in held]
            out = ["NOT = { has_discrimination_trait = heritage_%s }" % t for t in out if t not in held]
            for g in groups:
                r = "has_discrimination_trait_group = heritage_group_" + g
                rows.append([r] + out if out else r)
    return rows[0] if len(rows) == 1 and isinstance(rows[0], list) else any_of(rows)


def of_countries(c, who):
    t = "cwp_portrait_%s_%s = %s"
    name = lambda k: "communist_country" if k == "communist" else k
    if c == ALL:
        return []
    if c == {"communist"}:
        return [t % (who, name("communist"), "yes")]
    if "other" in c:
        return [t % (who, name(k), "no") for k in ("communist", "usa", "britain") if k not in c]
    assert "communist" not in c
    return [t % (who, name("communist"), "no")] + any_of([t % (who, k, "yes") for k in sorted(c)])


def span(a, b):
    return "%s to %s" % (a or 1946, b - 1 if b else 2046)


class Kind(tuple):
    """who (man, woman, pop), cultures, countries, years, ages, soldiers, office"""

    def rows(self, clergy):
        who, cultures, countries, (a, b), (lo, hi), soldiers, office = self
        thing = "pop" if who == "pop" else "character"
        r = (["game_date >= %d.1.1" % a] if a else []) + (["game_date < %d.1.1" % b] if b else [])
        if who != "pop":
            r += ["cwp_portrait_character_adult_%s = yes" % ("male" if who == "man" else "female")]
        if len(soldiers) == 1:
            r += ["cwp_portrait_%s_military = %s" % (thing, "yes" if True in soldiers else "no")]
        r += of_countries(countries, thing)
        inner = [] if who == "pop" else ["is_historical = no"]
        if who != "pop":
            inner += (["age >= %d" % lo] if lo else []) + (["age < %d" % hi] if hi else [])
        inner += WHO[office][who == "pop"]
        if cultures != frozenset(CULTURES):
            inner += ["culture = {"] + ["\t" + x for x in of_cultures(cultures)] + ["}"]
        return r + ["scope:%s ?= {" % thing] + ["\t" + x for x in inner] + ["}"] + ([] if clergy else ["cwp_portrait_%s_clergy = no" % thing])  # last: it compares many names

    def label(self):
        who, cultures, countries, years, (lo, hi), soldiers, office = self
        s = {(True,): "soldiers", (False,): "civilians"}.get(tuple(soldiers), "")
        c = "" if countries == ALL else "in " + ", ".join(NAMES[k] for k in COUNTRIES if k in countries)
        age = "" if not lo and not hi else "under %d" % hi if not lo else "%d and over" % lo if not hi else "%d to %d" % (lo, hi - 1)
        return ", ".join(x for x in ({"man": "men", "woman": "women", "pop": "pops"}[who], s, " and ".join(k.replace("_", " ") for k in CULTURES if k in cultures),
                                     c, age, office.replace("_", " "), span(*years)) if x)

    def joined(self, o):
        """One kind for two that differ in one thing only, or None."""
        d = [i for i in range(7) if self[i] != o[i]]
        if len(d) != 1 or d[0] in (0, 6):
            return None
        i = d[0]
        if i in (1, 2, 5):
            new = self[i] | o[i]
            if i == 2 and "communist" in new and new != ALL and "other" not in new:
                return None
        else:
            lo, hi = (self[i], o[i]) if self[i][1] is not None and self[i][1] == o[i][0] else (o[i], self[i])
            if lo[1] is None or lo[1] != hi[0]:
                return None
            new = (lo[0], hi[1])
        return Kind(self[:i] + (new,) + self[i + 1:])


class Mixes:
    """Kinds of people with the same mix share one template and one entry."""

    def __init__(self, prefix):
        self.prefix, self.found = prefix, {}

    def add(self, mix, *kind):
        self.found.setdefault(mix, []).append(Kind(kind))

    def named(self):
        for kinds in self.found.values():
            again = True
            while again:
                again = False
                for i, a in enumerate(kinds):
                    j = next(((k, a.joined(b)) for k, b in enumerate(kinds) if k > i and a.joined(b)), None)
                    if j:
                        del kinds[j[0]]
                        kinds[i], again = j[1], True
                        break
        return [("%s_%02d" % (self.prefix, i + 1), mix, k) for i, (mix, k) in enumerate(self.found.items())]


def frozen(mix):
    return tuple((k, v) for k, v in mix.items() if v)


def shares(table, e, age, reg):
    mix = {}
    for cut, share, eras, ages, regions in table:
        if e in eras and age in ages.split() and reg in regions.split():
            mix[cut] = mix.get(cut, 0) + share
    return mix


def all_ages(table, e, reg):
    """A pop has no age in script: a mix of the three."""
    out = {}
    for age, part in ((Y, .35), (M, .4), (O, .25)):
        m = shares(table, e, age, reg)
        for k, v in m.items():
            out[k] = out.get(k, 0) + 100 * part * v / sum(m.values())
    return {k: round(v, 1) for k, v in out.items()}


def under_hats(mix):
    """Women of soldiers' pops wear hats, and the hair tied low has no flat version for them."""
    m = dict(mix)
    low = m.pop("low", 0)
    return frozen({**m, "bun": round(m.get("bun", 0) + low, 1)})


def hair():
    men, women, pops = Mixes("cwp_hair_mix"), Mixes("cwp_womens_hair_mix"), Mixes("cwp_pop_hair_mix")
    both = frozenset([False, True])
    for c in CULTURES:
        for lands in split(c):
            reg = region(c, sorted(lands)[-1] if len(lands) == 1 else "other")
            for e, years in enumerate(ERAS):
                for age, (lo, hi) in AGES.items():
                    for soldier, table in ((False, HAIR), (True, SOLDIERS)):
                        men.add((frozen(shares(table, e, age, reg)), ()), "man", frozenset([c]), lands, years, (lo, hi), frozenset([soldier]), "")
                    women.add(((), frozen(shares(HERS, e, age, "west" if reg in ("usa", "britain") else reg))), "woman", frozenset([c]), lands, years, (lo, hi), both, "")
                for soldier, table in ((False, HAIR), (True, SOLDIERS)):
                    hers = frozen(all_ages(HERS, e, "west" if reg in ("usa", "britain") else reg))
                    pops.add((frozen(all_ages(table, e, reg)), under_hats(hers) if soldier else hers),
                             "pop", frozenset([c]), lands, years, (None, None), frozenset([soldier]), "")
    return men, women, pops


def part_of(style, per_cent):
    s = sum(style.values())
    return {k: round(per_cent * v / s, 2) for k, v in style.items()}


def faces():
    lip, chin = Mixes("cwp_face_mix"), Mixes("cwp_beard_mix")
    for cultures, lands, styles, per_cent in LIP:
        for years, style, (young, old, soldiers) in zip(FACES, styles, per_cent):
            for who, ages, soldier, p in (("man", (None, 50), False, young), ("man", (50, None), False, old), ("man", (None, None), True, soldiers),
                                          ("pop", (None, None), False, round((3 * young + old) / 4)), ("pop", (None, None), True, soldiers)):
                lip.add((frozen({"none": 100 - p, **part_of(STYLES[style], p)}), ()), who, frozenset(cultures), lands, years, ages, frozenset([soldier]), "")
    for cultures, years, ages, office, pops, style, beard, p in CHIN:
        mix = frozen(part_of(STYLES[style], 100)), frozen({"none": 100 - p, **part_of(BEARDS[beard], p)})
        for who in ("man", "pop") if pops else ("man",):
            chin.add(mix, who, frozenset(cultures), ALL, years, ages if who == "man" else (None, None),
                     frozenset([False, True] if office == "theocracy" else [False]), office)
    return lip, chin


# ---------------------------------------------------------------- writing
def pieces(mix, own, names):
    """Names and whole numbers that add up to LIMIT at most."""
    if not mix:
        return [("empty", 1)]
    out = [("empty" if k == "none" else names.get(k) or own % k, v) for k, v in mix]
    from math import gcd
    w = [v for _, v in out]
    if all(v == int(v) for v in w) and sum(w) // gcd(*map(int, w)) <= SAFE:
        d = gcd(*map(int, w))
        return [(n, int(v) // d) for n, v in out]
    top = LIMIT - len(w)
    return [(n, max(1, round(v * top / sum(w)))) for n, v in out]


def template(name, index, his, hers=(("empty", 1),), children=False):
    assert index <= TOP and all(sum(x for _, x in r) <= SAFE for r in (his, hers)), name
    t = "\t\t\t%s = {\n\t\t\t\tindex = %d\n" % (name, index)
    for sex, r in (("male", his), ("female", hers)):
        t += "\t\t\t\t%s = {\n%s\t\t\t\t}\n" % (sex, "".join("\t\t\t\t\t%d = %s\n" % (x, n) for n, x in r))
    return t + "\t\t\t\tboy = %s\n\t\t\t\tgirl = female\n\t\t\t}\n" % ("male" if children else "female")


def accessory(mode, gene, temp):
    return "\t\t\taccessory = {\n\t\t\t\tmode = %s\n\t\t\t\tgene = %s\n\t\t\t\ttemplate = %s\n\t\t\t\trange = { 0 1 }\n\t\t\t}\n" % (mode, gene, temp)


def entry(name, parts, kinds, clergy):
    t = "\t%s = {\n\t\tdna_modifiers = {\n%s\t\t}\n\t\tweight = {\n\t\t\tbase = 0\n" % (name, "".join(parts))
    for k in kinds:
        t += "\t\t\tmodifier = { # %s\n\t\t\t\tadd = %d\n%s\t\t\t}\n" % (k.label()[0].upper() + k.label()[1:], WEIGHT, "".join("\t\t\t\t" + r + "\n" for r in k.rows(clergy)))
    return t + "\t\t}\n\t}\n"


def block(path, name, text, indent):
    """Replaces what stands between the two marker lines."""
    raw = path.read_bytes().decode("utf-8")
    a, b = "%s# >>> %s: written by tools/3d/hair/shares.py, do not edit by hand\n" % (indent, name), "%s# <<< %s\n" % (indent, name)
    i, j = raw.index(a) + len(a), raw.index(b)
    path.write_bytes((raw[:i] + text + raw[j:]).encode("utf-8"))


HIS_HAIR = "cwp_male_hair_%s_01", GAME_HAIR
HER_HAIR = "%s", WOMEN
LIPS = "cwp_male_mustache_%s_01", TASH
CHINS = "%s", BEARD
# Children, and whoever the lists leave out.
PLAIN = {"cwp_plain_hair": ((("g04", 1), ("g13", 2), ("g16", 2)), (("short", 2), ("bun", 1), ("loose", 1))),
         "cwp_plain_hair_african": ((("a01", 3), ("butch", 1)), (("low", 1), ("afro", 1)))}


def main():
    men, women, pops = (m.named() for m in hair())
    lip, chin = (m.named() for m in faces())
    if "--table" in sys.argv:
        for l, his, hers in ((men, HIS_HAIR, HER_HAIR), (women, HIS_HAIR, HER_HAIR), (pops, HIS_HAIR, HER_HAIR), (lip, LIPS, CHINS), (chin, LIPS, CHINS)):
            for n, (a, b), kinds in l:
                print(n, "|", "; ".join(k.label() for k in kinds))
                for mix, names in ((a, his), (b, hers)):
                    if mix:
                        r = pieces(mix, *names)
                        s = sum(x for _, x in r)
                        print("   ", ", ".join("%s %d%%" % (re.sub(r"^cwp_male_(?:hair|mustache)_(.*)_01$", r"\1", p), round(100 * x / s)) for p, x in r))
        return
    genes = MOD / "common/genes/cwp_genes_hair.txt"
    text = [template(n, 16 + i, pieces(a, *HIS_HAIR), pieces(b, *HER_HAIR), True) for i, (n, (a, b)) in enumerate(PLAIN.items())]
    text += [template(n, 18 + i, pieces(a, *HIS_HAIR), pieces(b, *HER_HAIR)) for i, (n, (a, b), _) in enumerate(men)]
    block(genes, "haircuts", "\n".join(text), "\t\t\t")
    for name, l in (("haircuts of women", women), ("haircuts of pops", pops)):
        text = [template(n, 1 + i, pieces(a, *HIS_HAIR), pieces(b, *HER_HAIR), l is pops) for i, (n, (a, b), _) in enumerate(l)]
        block(genes, name, "\n".join(text), "\t\t\t")
    fixed = [(n, (frozen(part_of(STYLES[s], 100)), frozen({"none": 100 - p, **part_of(BEARDS[b], p)}))) for n, (s, b, p) in FIXED.items()]
    bearded = fixed + [(n, mix) for n, mix, _ in chin]
    text = [template(n, 5 + i, pieces(a, *LIPS)) for i, (n, (a, _)) in enumerate(bearded + [(n, mix) for n, mix, _ in lip])]
    block(genes, "moustaches", "\n".join(text), "\t\t\t")
    block(genes, "beards", "\n".join(template(n, 1 + i, pieces(b, *CHINS)) for i, (n, (_, b)) in enumerate(bearded)), "\t\t\t")
    empty = accessory("replace", "hairstyles", "no_hairstyles")
    block(PM / "cwp_hairstyles.txt", "shares", "\n".join(entry(n, [empty, accessory("add", gene, n)], k, True)
          for l, gene in ((men, "cwp_hairstyles"), (women, "cwp_womens_hairstyles"), (pops, "cwp_pop_hairstyles")) for n, _, k in l), "\t")
    empty = accessory("replace", "beards", "no_beard") + accessory("replace", "mustaches", "no_mustache")
    block(PM / "cwp_beards.txt", "shares", "\n".join(
        [entry(n, [empty, accessory("add", "cwp_mustaches", n)], k, False) for n, _, k in lip]
        + [entry(n, [empty, accessory("add", "cwp_mustaches", n), accessory("add", "cwp_beards", n)], k, False) for n, _, k in chin]), "\t")
    print("templates:", len(men), "haircuts,", len(women), "for women,", len(pops), "for pops,", len(lip), "moustaches,", len(chin), "beards")


if __name__ == "__main__":
    main()
