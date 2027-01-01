#!/usr/bin/env python3
"""How many recurring choices the game puts in front of a player, per game year, by era.

    python3 .claude/tools/click_load.py                       # this mod
    python3 .claude/tools/click_load.py --root <vanilla game>  # any folder with a common/
    python3 .claude/tools/click_load.py --detail               # which technologies ask for the most switches
    python3 .claude/tools/click_load.py --check                # fail when a change adds more than the mod may have

It counts from script what an era's technologies ask of a player who keeps up:

    techs      technologies to pick
    switches   production method switches: one per building type and method group that gets a new method
    units      new unit types, ship types and mobilization options
    refits     technologies that bring new ship modifications (one round of design changes each)

A switch is counted once per building type and group, because the building panel changes a whole type in
one go. A country that owns fewer building types has fewer. Orders players really gave come from saves:
docs/agents/areas/click-load.md. Reads only; standard library only.
"""
import argparse
import collections
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vanilla_census import parse, read  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# Years in which an era's technologies come in. Vanilla's four playable eras cover 100 years.
MOD_ERAS = {2: ("1940s", 4), 3: ("1950s", 10), 4: ("1960s", 10), 5: ("1970s", 10), 6: ("1980s", 10),
            7: ("1990s", 10), 8: ("2000s", 10), 9: ("2010s", 10), 10: ("2020s", 10), 11: ("2030s", 10),
            12: ("2040s", 6)}
VANILLA_ERAS = {2: ("1836-61", 25), 3: ("1861-86", 25), 4: ("1886-1911", 25), 5: ("1911-36", 25)}
COLUMNS = ("techs", "switches", "units", "refits")
# What each era may ask for: the counts of the test build after its long lines were compressed (January 2027). They only go
# down. Vanilla's busiest era (1836-61) has 1.6 technologies and 3.2 switches a year, so the switches of the 1940s to 1980s
# are still two to five times too many. An era under vanilla's rate has room up to that rate.
CEILING = {"1940s": (33, 67, 18, 2), "1950s": (35, 65, 9, 6), "1960s": (32, 82, 10, 7),
           "1970s": (25, 69, 6, 6), "1980s": (23, 66, 6, 6), "1990s": (21, 49, 6, 4),
           "2000s": (19, 32, 6, 4), "2010s": (20, 43, 6, 4), "2020s": (19, 32, 6, 4),
           "2030s": (19, 32, 6, 5), "2040s": (10, 19, 3, 3)}


def load(root, sub):
    out = {}
    for path in sorted(glob.glob(os.path.join(root, "common", sub, "*.txt"))):
        for key, _op, value in parse(read(path)):
            if key and isinstance(value, list):
                out[key.split(":")[-1]] = value
    return out


def names(block, field):
    return [v for k, _o, val in block if k == field and isinstance(val, list) for _k, _op, v in val
            if isinstance(v, str)]


def scalar(block, field):
    return next((v for k, _o, v in block if k == field and isinstance(v, str)), None)


class Database:
    def __init__(self, root):
        self.techs = {k: v for k, v in load(root, "technology/technologies").items()
                      if scalar(v, "can_research") != "no"}
        self.era = {k: int(scalar(v, "era").split("_")[1]) for k, v in self.techs.items()}
        self.methods = load(root, "production_methods")
        self.groups = load(root, "production_method_groups")
        self.buildings = load(root, "buildings")
        self.root = root

    def when(self, block):
        """Era and technology that finish unlocking an entry; (0, None) when it needs none."""
        return max(((self.era[t], t) for t in names(block, "unlocking_technologies") if t in self.era),
                   default=(0, None))

    def switches(self):
        """(era, technology, building, group, method) for each method that is a later alternative in its group."""
        for building, block in self.buildings.items():
            start = self.when(block)[0]
            for group in names(block, "production_method_groups"):
                methods = [m for m in names(self.groups.get(group, []), "production_methods") if m in self.methods]
                if len(methods) < 2:
                    continue
                for method in methods:
                    era, tech = self.when(self.methods[method])
                    if tech and era >= max(start, 1):
                        yield era, tech, building, group, method

    def unlocked(self, folder):
        for key, block in load(self.root, folder).items():
            era, tech = self.when(block)
            if tech:
                yield era, tech, key


def table(db, eras):
    count = collections.defaultdict(collections.Counter)
    for era in db.era.values():
        count["techs"][era] += 1
    # two methods of one group in the same era still come one after the other: count technologies, not methods
    for era, _tech, _b, _g in {(e, t, b, g) for e, t, b, g, _m in db.switches()}:
        count["switches"][era] += 1
    for folder in ("combat_unit_types", "ship_types", "mobilization_options"):
        for era, _t, _k in db.unlocked(folder):
            count["units"][era] += 1
    for era, _t in {(e, t) for e, t, _k in db.unlocked("ship_modifications")}:
        count["refits"][era] += 1
    return [(name, years, {k: count[k][era] for k in COLUMNS})
            for era, (name, years) in eras.items()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=REPO)
    ap.add_argument("--detail", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    db = Database(a.root)
    eras = MOD_ERAS if max(db.era.values()) > 5 else VANILLA_ERAS
    print(f"{'era':<10}{'years':>6}" + "".join(f"{k:>18}" for k in COLUMNS))
    bad = []
    for name, years, row in table(db, eras):
        print(f"{name:<10}{years:>6}" + "".join(f"{v:>9} ({v / years:4.1f}/y)" for v in row.values()))
        bad += [f"{name}: {row[k]} {k}, at most {most}" for k, most in zip(COLUMNS, CEILING.get(name, ()))
                if row[k] > most]
    if a.detail:
        per = collections.defaultdict(set)
        for era, tech, building, group, _m in db.switches():
            per[(era, tech)].add((building, group))
        print("\nTechnologies that ask for the most switches:")
        for (era, tech), pairs in sorted(per.items(), key=lambda x: -len(x[1]))[:25]:
            print(f"  era {era:>2}  {len(pairs):>3}  {tech}")
    if a.check:
        for line in bad:
            print("TOO MANY CLICKS:", line)
        return 1 if bad else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
