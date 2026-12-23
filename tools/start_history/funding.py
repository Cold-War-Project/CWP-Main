"""Funding rule: every market starts with the banks its cities fund (deposits float; docs/agents/areas/deposits.md).

  python3 -m tools.start_history funding --measure SAVE --save-rev REV [--assume-own-market] [--table PATH]
  python3 -m tools.start_history funding [--table PATH] [--band 0.9,1.1] [--uc-throughput 1.245]
         [--bank-throughput 1.03] [--base REF] [--force] [--write] [--report OUT.md]

`deposits` is bank funding: urban centers (auto-placed by the game, not in the history) sell it, banks
(building_banks, in the history) buy it, it is not traded between markets and its price floats. The pass moves bank
levels by urban-center supply share until every market is inside the band, or as near as whole levels allow (not
guaranteed to be the fewest possible levels):

1. Supply per table row = urban-center levels by pmg_amenities method (the table) x the method's deposits output
   (read from common/production_methods) x the row's throughput at full staffing. The throughput is measured:
   the save's deposits output / (its nominal output at the recipes of the save's build x urban-center staffing),
   clamped to 0.8-2.0. A row without those figures, or with staffing under 0.5 (output there says little about
   full staffing), takes --uc-throughput (1.245, the world mean). The report lists every clamped and default row.
2. Demand = the history's bank levels, by owner and active pmg_banking_services method, x the method's deposits
   input x 1.03. A block that names no banking method counts at the best method its owner's technology allows
   (best_method; in the 1946.10.1 probe save most such blocks ran it, not all). --write names that method on every such block
   that is not locked, in every market, as a method line only (levels kept, listed as "methods named", no override
   row: override rows record resizes). A locked block that names none is left as it is and counted at that method.
3. A market (the table's market column) whose supply/demand is inside the band is not touched. Outside it, the
   market's bank levels change one level at a time, in order of supply share (step 4), until the ratio is inside. When
   that placement (step 4) still ends outside the band, a search (Market.refit) tries the placements up to three
   one-level moves away with the same level count or one off: blocks on different methods take different deposits
   a level, so a level moved between them can land inside. Gains go only to states with urban-center supply; locks
   and the new-block rules hold. Of those inside the band it takes the fewest levels changed against the history,
   then the ratio closest to 1.0, then the state names. Only where nothing fits does the count whose ratio is
   closest to 1.0 stand, and the market is listed. A market left with a single level keeps it only if that level
   gives supply/demand of 0.75 or more; otherwise it has none.
4. Where each level of the change goes. A level is added in the country furthest below its share of the market's
   levels (the share is the country's part of the market's urban-center supply; locked levels count), and inside
   the country in the state furthest below its share of the country's levels by the states' urban-center supply.
   A cut takes a level from the country, then the state, furthest above its share. Ties go to the larger current
   count, then the name. Levels that are not part of the change stay where they are. A block is removed only when
   it reaches 0. A new block is made only when the state that should gain has none: the state's supply must fund
   0.75 of a level of the method new blocks get in that country (the method the table says the country's banks
   run, else the best its technology allows; one reference per country, so a rerun cannot flip), the country needs
   the building's technology (economic_science) and no law_industry_banned, and the state an unlocked region_state
   block (locks.check_container, as the other passes call it).
   A country without state-level supply (a table with rows per country, as the provisional one: "country mode")
   spreads its change over its blocks by their current levels instead, no block more than doubles (a one-level
   block may reach 2), and gets a new block only if its market has supply and no unlocked bank block at all.
   That cap is measured from the levels a run starts with, so such a placement is not repeatable (3 -> 6 -> 12):
   it is a dry estimate, listed as "not placed (no state data)", and --write is refused for a table with rows per
   country and whenever a country without state-level supply would grow. Writes come from state-level placement.
   Blocks under locks.tsv (and blocks that do not render canonically) never move; what cannot be placed is
   reported. As in balance.py and shares.py the blame rule is not applied; the commits that last sized the changed
   blocks are listed as overrides.tsv rows.
5. A country that is not in the table has no urban-center data: it is left untouched and listed.
6. The table records the commit of its save (--save-rev) and each country's static urbanization there (history
   levels x building group urbanization, building_banks left out because this pass moves them). The pass refuses
   to run when a country's figure in the tree is more than 10% away (urban centers follow urbanization, so the
   table is stale); --force overrides and the report says so. A table without the record (the provisional one)
   only gets a warning.

--write rewrites the history through emit.py (tag comment `# start_history <TAG> funding: ...`), sets the
building_banks row of the spec that sizes each block (specs/<TAG>.tsv; the virtual tag PAK for HND's blocks in the
PAK states, asia.py) to class `fixed` with the total and the per-state distribution funding left, adding
"; funding rule" to the row's reason (`strip` with total 0 where none is left; a spec without the row gets one),
only for the countries of the markets the pass moved (a market it left alone leaves its specs alone), and appends the override rows (slice FUND) to overrides.tsv. Every file is rendered and every spec row parsed with
war_damaged.load_spec before the first one is written. --write is refused while the table is marked PROVISIONAL.
Without --write nothing changes. Rerunning on written history changes nothing.

--measure reads a debug-mode (plain text) save with tools/econ_bench/save.py's readers and writes the table: one row
per state and owner that has urban centers or banks. The table describes the 1946.1.1 start: a state whose save owner
does not own the region at start (common/history/states) goes to the region's start owner, the one with the most
provinces there when several share it, in that owner's market (start_tag); the measure prints these rows and the
table keeps them as `# start owner:` comment lines. It refuses a save it cannot trust: no market membership, or
more than 5% of the urban-center levels without one (--assume-own-market overrides); no deposits output; more than a
third of the rows without a usable throughput, or of the measured rows outside the clamp; bank levels more than 15%
(owners' absolute differences over the history's total, the save counted by start owner) from the history at
--save-rev (--force overrides). It was first run on the 1946.6.1 save of e18cf82a5 (4 Dec 2026): region names,
market owners (market_manager) and staffing read as read_save expects.
"""
from __future__ import annotations

import collections
import contextlib
import copy
import io
import math
import os
import re
import subprocess
import tarfile
import tempfile

from . import parse as P
from . import emit as E
from . import locks as L
from . import gamedata as GD
from .shares import _locked, _largest_remainder

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, "funding_uc_1946.tsv")
UC = "building_urban_center"
BANKS = "building_banks"
PMG_UC = "pmg_amenities"
PMG_BANKS = "pmg_banking_services"
GOOD = "deposits"
T_UC = 1.245          # urban-center throughput at full staffing (bg_service economy of scale), the measured world mean
T_UC_CLAMP = (0.8, 2.0)
MIN_STAFFING = 0.5    # under this the save's output says little about full staffing: the default applies
T_BANKS = 1.03        # bank throughput at full staffing
KEEP_ONE = 0.75       # a single level stays only at supply/demand >= this; a state holds banks from this share of one
PRICE_RANGE = 0.75
PRICE_CLAMP = (0.25, 1.75)
URBANIZATION_DRIFT = 0.10
BAN_LAW = "law_industry_banned"
PROVISIONAL = "PROVISIONAL"
TAG = "funding:"
SLICE = "FUND"
REASON = "funding rule"
ROUNDS = 20           # repeats of the rule on its own result (it stops at the first that moves nothing)
SEARCH_DEPTH = 3      # one-level moves the band search combines after the level-by-level placement
SEARCH_COMBOS = 200000    # the search takes fewer moves where the market has many blocks
NO_MARKET_SHARE = 0.05    # --measure refuses when more of the urban-center levels have no readable market
BANK_DIFF = 0.15      # --measure refuses when the save's bank levels are further from the history at --save-rev


# ---------------------------------------------------------------- recipes

def method_amounts(pms, groups, group, kind):
    """{method: deposits a level} for the methods of a group; kind is 'outputs' or 'inputs'."""
    return {p: pms.get(p, {}).get(kind, {}).get(GOOD, 0.0) for p in groups.get(group, [])}


def recipes(root):
    pms, groups, blds = GD.production_methods(root)
    for b, g in ((UC, PMG_UC), (BANKS, PMG_BANKS)):
        if g not in blds.get(b, []):
            raise SystemExit(f"funding: {b} has no {g} in common/buildings")
    uc_out = method_amounts(pms, groups, PMG_UC, "outputs")
    bank_in = method_amounts(pms, groups, PMG_BANKS, "inputs")
    if not any(uc_out.values()) or not any(bank_in.values()):
        raise SystemExit(f"funding: no {GOOD} in the {PMG_UC} outputs or the {PMG_BANKS} inputs")
    return pms, groups, uc_out, bank_in


@contextlib.contextmanager
def tree_at(root, rev):
    """A temporary folder holding the recipes and building definitions of git `rev` (git archive, as balance does)."""
    folders = ["common/production_methods", "common/production_method_groups", "common/buildings",
               "common/building_groups", "common/goods"]
    r = subprocess.run(["git", "-C", root, "archive", rev] + folders, capture_output=True)
    if r.returncode:
        raise SystemExit(f"funding: revision {rev[:12]} lacks one of {', '.join(folders)} (git archive failed)")
    data = r.stdout
    with tempfile.TemporaryDirectory() as td:
        tarfile.open(fileobj=io.BytesIO(data)).extractall(td)
        yield td


def resolve_rev(root, rev):
    """The full hash of a commit, or SystemExit with one line."""
    r = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}"],
                       capture_output=True, text=True)
    if r.returncode or not r.stdout.strip():
        raise SystemExit(f"funding: --save-rev {rev!r} is not a commit of this repository")
    return r.stdout.strip()


def best_method(group_pms, pms, techs):
    """The method a new bank block gets when the table names none for its country: the last method of the group
    whose unlocking technologies the owner has (the group's first without a country history)."""
    if techs is None:
        return group_pms[0]
    ok = [p for p in group_pms if set(pms.get(p, {}).get("techs", [])) <= techs]
    return ok[-1] if ok else group_pms[0]


def static_urbanization(files, info):
    """{tag: history levels x the building group's urbanization}: what the game's urban centers follow.
    building_banks are left out: this pass moves them, and its own output must not make its table stale."""
    out = collections.Counter()
    for bf in files:
        for r in bf.rows:
            if r.owner and r.building and r.building != BANKS:
                out[r.owner] += r.levels * info.get(r.building, {}).get("urbanization", 0.0)
    return dict(out)


def urbanization_drift(recorded, current, limit=URBANIZATION_DRIFT):
    """[(tag, recorded, current)] for the tags whose static urbanization moved more than `limit` from the record."""
    out = []
    for t, rec in sorted(recorded.items()):
        cur = current.get(t, 0.0)
        if rec > 0 and abs(cur / rec - 1) > limit + 1e-9:
            out.append((t, rec, cur))
    return out


# ---------------------------------------------------------------- table

def load_table(path=TABLE):
    """(rows, meta). rows: [{market, state (None for a country row), tag, uc: {method: levels}, uc_deposits,
    uc_nominal, uc_staffing, bank: {method: levels}, bank_deposits}]; columns are found by the header: every `pm_*`
    column before `uc_deposits` is an urban-center method, every one after it a bank method. meta: {provisional,
    rev, urbanization: {tag: value}, market_source} from the comment lines (`#save-rev`, `#urbanization`,
    `#market-source`, `# start owner:` lines (the rows --measure gave to the owner at start), the word PROVISIONAL)."""
    rows, head = [], None
    meta = {"provisional": False, "rev": None, "urbanization": {}, "market_source": None, "start_owner": []}
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        if not line.strip():
            continue
        if line.startswith("#") and not line.startswith("#market\t"):
            if line.startswith("#save-rev"):
                meta["rev"] = line.split()[1] if len(line.split()) > 1 else None
            elif line.startswith("#market-source"):
                meta["market_source"] = line.rstrip("\n").partition("\t")[2] or None
            elif line.startswith("#urbanization"):
                for kv in line.split()[1:]:
                    t, _, v = kv.partition("=")
                    meta["urbanization"][t] = float(v)
            elif line.startswith("# start owner: "):
                meta["start_owner"].append(line.rstrip("\n")[len("# start owner: "):])
            elif PROVISIONAL in line:
                meta["provisional"] = True
            continue
        cols = line.rstrip("\n").split("\t")
        if head is None:
            head = [c.lstrip("#") for c in cols]
            if head[:3] != ["market", "state", "tag"] or "uc_deposits" not in head:
                raise ValueError(f"{path}:{n}: header must start with market, state, tag and have uc_deposits")
            continue
        if len(cols) < len(head):
            raise ValueError(f"{path}:{n}: {len(cols)} columns, header has {len(head)}")
        d = dict(zip(head, cols))
        split = head.index("uc_deposits")

        def num(k):
            v = d.get(k, "-")
            return None if v in ("-", "") else float(v)
        rows.append({"market": d["market"], "state": None if d["state"] in ("-", "") else d["state"], "tag": d["tag"],
                     "uc": {h: num(h) or 0.0 for h in head[3:split] if h.startswith("pm_")},
                     "uc_deposits": num("uc_deposits"), "uc_nominal": num("uc_nominal"),
                     "uc_staffing": num("uc_staffing"),
                     "bank": {h: num(h) or 0.0 for h in head[split + 1:] if h.startswith("pm_")},
                     "bank_deposits": num("bank_deposits")})
    return rows, meta


def _fmt(v, digits=1):
    if v is None:
        return "-"
    return str(int(v)) if float(v) == int(v) else f"{v:.{digits}f}"


def table_text(rows, uc_pms, bank_pms, comment, rev=None, urbanization=None, market_source=None):
    out = [f"# {c}" for c in comment]
    if rev:
        out.append(f"#save-rev\t{rev}")
    if market_source:
        out.append(f"#market-source\t{market_source}")
    items = [f"{t}={v:.0f}" for t, v in sorted((urbanization or {}).items())]
    for i in range(0, len(items), 12):
        out.append("#urbanization\t" + " ".join(items[i:i + 12]))
    out.append("\t".join(["#market", "state", "tag"] + list(uc_pms) + ["uc_deposits", "uc_nominal", "uc_staffing"]
                         + list(bank_pms) + ["bank_deposits"]))
    for r in sorted(rows, key=lambda r: (str(r["market"]), r["tag"], r["state"] or "")):
        out.append("\t".join([str(r["market"]), r["state"] or "-", r["tag"]] + [_fmt(r["uc"].get(p, 0)) for p in uc_pms]
                             + [_fmt(r["uc_deposits"]), _fmt(r.get("uc_nominal")), _fmt(r.get("uc_staffing"), 4)]
                             + [_fmt(r["bank"].get(p, 0)) for p in bank_pms] + [_fmt(r["bank_deposits"])]))
    return "\n".join(out) + "\n"


def row_throughput(row, default=T_UC, clamp=T_UC_CLAMP, min_staffing=MIN_STAFFING):
    """(urban-center throughput at full staffing, how, raw): the save's output / (nominal at the save's recipes x
    staffing), clamped. how is 'measured', 'clamped' (raw outside the clamp), 'excluded' (staffing under
    min_staffing: `default` applies, raw is what the figures gave) or 'default' (a figure missing or zero; raw None)."""
    dep, nom, st = row.get("uc_deposits"), row.get("uc_nominal"), row.get("uc_staffing")
    if not dep or not nom or not st or min(dep, nom, st) <= 0:
        return default, "default", None
    t = dep / (nom * st)
    if st < min_staffing:
        return default, "excluded", t
    if t < clamp[0] or t > clamp[1]:
        return min(clamp[1], max(clamp[0], t)), "clamped", t
    return t, "measured", t


def row_nominal(row, uc_out):
    """Deposits a week at the tree's recipes, no throughput; methods the recipes do not know are an error."""
    unknown = [p for p, lv in row["uc"].items() if lv and p not in uc_out]
    if unknown:
        raise ValueError(f"{row['tag']}: urban-center methods not in {PMG_UC}: {unknown}")
    return sum(lv * uc_out[p] for p, lv in row["uc"].items() if lv)


def row_supply(row, uc_out, default=T_UC):
    """Deposits a week the row's urban centers sell at full staffing."""
    return row_nominal(row, uc_out) * row_throughput(row, default)[0]


# ---------------------------------------------------------------- arithmetic

def ratio(s, d):
    """Supply/demand; None for an empty market (neither), inf for supply with no buyer."""
    if d <= 0:
        return None if s <= 0 else math.inf
    return s / d


def in_band(r, band):
    return r is None or band[0] - 1e-9 <= r <= band[1] + 1e-9


def implied_price(b, s):
    """Price over base by vanilla's rule, p = 1 + 0.75 (B - S) / min(B, S), clamped to 0.25-1.75; None when empty."""
    if b <= 0 and s <= 0:
        return None
    if min(b, s) <= 0:
        return PRICE_CLAMP[1] if b > s else PRICE_CLAMP[0]
    return min(PRICE_CLAMP[1], max(PRICE_CLAMP[0], 1 + PRICE_RANGE * (b - s) / min(b, s)))


def spread_change(n, weights, room):
    """Spread n whole levels over keys pro rata to weights by largest remainder. room[k] caps a key (None: no cap);
    what a capped key cannot take goes to the others, and when the keys left all have weight 0 they share by room
    (equally where uncapped). Returns ({key: levels}, levels not placed)."""
    alloc = {k: 0 for k in weights}
    left = int(n)
    active = [k for k in weights if room.get(k) is None or room[k] > 0]
    while left > 0 and active:
        w = [weights[k] for k in active]
        if sum(w) <= 0:
            w = [room[k] - alloc[k] if room.get(k) is not None else 1 for k in active]
            if any(room.get(k) is None for k in active):
                w = [1 if room.get(k) is None else 0 for k in active]
        tot = float(sum(w))
        give = _largest_remainder([left * x / tot for x in w], left)
        moved = 0
        for k, g in zip(active, give):
            if room.get(k) is not None:
                g = min(g, room[k] - alloc[k])
            alloc[k] += g
            moved += g
        left -= moved
        still = [k for k in active if room.get(k) is None or alloc[k] < room[k]]
        if moved == 0 and len(still) == len(active):
            break
        active = still
    return alloc, left


def spread_blocks(levels, total):
    """A total over blocks in proportion to their levels (largest remainder); blocks at 0 share equally."""
    if not levels:
        return []
    s = sum(levels)
    if s <= 0:
        return _largest_remainder([total / len(levels)] * len(levels), total)
    return _largest_remainder([lv * total / s for lv in levels], total)


def _is_new(key):
    return isinstance(key, tuple) and key[:1] == ("new",)


class Market:
    """One market's bank blocks and the rule that moves its levels by supply share until the market is in the band.

    countries: {tag: {"supply": deposits a week, "by_levels": True when the country has no state-level supply,
    "states": {state: {"supply": deposits a week, "blocks": [(key, levels, intake a level, locked)],
    "new": (key, intake a level) or None (the block the state may get when it has none), "new_ok": the state
    funds one}}}}.
    self.lv holds the levels per key (new keys at 0 until they gain)."""

    def __init__(self, countries, keep_one=KEEP_ONE):
        self.cs, self.keep_one = countries, keep_one
        self.S = sum(c["supply"] for c in countries.values())
        self.lv, self.lv0, self.intake, self.locked, self.dead = {}, {}, {}, set(), set()
        self.fallback = set()       # countries whose move went by current levels: no supply in the states that could take it
        self.where = {}             # key -> (tag, state)
        for t, c in countries.items():
            for st, d in c["states"].items():
                for k, _, _, _ in d["blocks"]:
                    self.where[k] = (t, st)
                if d.get("new"):
                    self.where[d["new"][0]] = (t, st)
        for c in countries.values():
            for d in c["states"].values():
                for k, n, i, lk in d["blocks"]:
                    self.lv[k] = self.lv0[k] = n
                    self.intake[k] = i
                    if lk:
                        self.locked.add(k)
                if d.get("new"):
                    self.lv[d["new"][0]] = self.lv0[d["new"][0]] = 0
                    self.intake[d["new"][0]] = d["new"][1]

    # -- counts
    def _keys(self, t, st):
        d = self.cs[t]["states"][st]
        return [k for k, _, _, _ in d["blocks"]] + ([d["new"][0]] if d.get("new") else [])

    def state_levels(self, t, st):
        return sum(self.lv[k] for k in self._keys(t, st))

    def country_levels(self, t):
        return sum(self.state_levels(t, st) for st in self.cs[t]["states"])

    def total(self):
        return sum(self.lv.values())

    def demand(self):
        return sum(n * self.intake[k] for k, n in self.lv.items())

    def ratio(self):
        return ratio(self.S, self.demand())

    def _weights(self, t):
        c = self.cs[t]
        if c["by_levels"]:
            return {st: sum(self.lv0[k] for k in self._keys(t, st)) for st in c["states"]}
        return {st: d["supply"] for st, d in c["states"].items()}

    # -- one level
    def _gain_key(self, t, st):
        """The key in a state that takes one more level, or None."""
        d = self.cs[t]["states"][st]
        live = [k for k in self._keys(t, st) if self.lv[k] > 0 and k not in self.locked and k not in self.dead]
        if self.cs[t]["by_levels"]:      # no block more than doubles (a one-level block may reach 2)
            live = [k for k in live if _is_new(k) or self.lv[k] < max(2 * self.lv0[k], self.lv0[k] + 1)]
        if live:
            return max(live, key=lambda k: (self.lv[k], str(k)))
        if (d.get("new") and d.get("new_ok") and self.lv[d["new"][0]] == 0
                and all(k in self.dead for k, _, _, _ in d["blocks"])):
            return d["new"][0]      # the state has no block (or lost it in an earlier pass, as a rerun would see it)
        return None

    def _cut_key(self, t, st):
        live = [k for k in self._keys(t, st) if self.lv[k] > 0 and k not in self.locked]
        return max(live, key=lambda k: (self.lv[k], str(k))) if live else None

    def _step(self, sign):
        """Move one level: +1 to the country and state furthest below their share, -1 from those furthest above.
        Returns False when no unlocked block (or state that may hold one) can take it."""
        pick = self._gain_key if sign > 0 else self._cut_key
        n = self.total() + sign
        best = None
        for t in sorted(self.cs):
            opts = [(st, k) for st in sorted(self.cs[t]["states"]) for k in [pick(t, st)] if k is not None]
            if not opts:
                continue
            cur = self.country_levels(t)
            share = n * self.cs[t]["supply"] / self.S if self.S > 0 else 0.0
            key = (-sign * (share - cur), -cur, t)
            if best is None or key < best[0]:
                best = (key, t, opts, cur)
        if best is None:
            return False
        _, t, opts, cur = best
        w = self._weights(t)
        if not self.cs[t]["by_levels"] and sum(w[st] for st, _ in opts) <= 0:
            # none of the states that can take the level has urban-center supply: by current levels among them,
            # never all into one state
            w = {st: sum(self.lv0[k] for k in self._keys(t, st)) for st, _ in opts}
            w.update({st: 0.0 for st in self.cs[t]["states"] if st not in w})
            self.fallback.add(t)
        tot = sum(w.values())

        def gap(st):
            return ((cur + sign) * w[st] / tot if tot > 0 else 0.0) - self.state_levels(t, st)
        st, k = min(opts, key=lambda o: (-sign * gap(o[0]), -self.state_levels(t, o[0]), o[0]))
        self.lv[k] += sign
        return True

    # -- the rule
    def _solve_once(self, band, n_max):
        """One pass from the current levels. Returns (moved, stuck)."""
        start = dict(self.lv)
        r0 = self.ratio()
        if in_band(r0, band):
            return False, False
        sign = 1 if r0 > band[1] else -1
        cands, stuck = [(dict(self.lv), r0)], False
        while self.total() < n_max if sign > 0 else self.total() > 0:
            if not self._step(sign):
                stuck = True
                break
            r = self.ratio()
            cands.append((dict(self.lv), r))
            if in_band(r, band) or (r > band[1] if sign < 0 else r < band[0]):
                break
        fit = [c for c in cands if in_band(c[1], band)]
        if fit:
            best = fit[0]
        else:
            # closest to 1.0; on a tie the count that has not crossed the band, and of those the one furthest
            # along (with no supply every count reads 0, and every free level goes)
            order = {id(c): i for i, c in enumerate(cands)}
            best = min(cands, key=lambda c: (abs(c[1] - 1), (c[1] > 1) != (r0 > 1), -order[id(c)]))
        self.lv = dict(best[0])
        free = [k for k, n in self.lv.items() if n > 0 and k not in self.locked]
        if self.total() == 1 and free and not in_band(self.ratio(), (self.keep_one, math.inf)):
            self.lv[free[0]] = 0
            self.single = True
        return self.lv != start, stuck and best is cands[-1]

    def _ops(self):
        """[(key, +1 | -1)]: the one-level moves the band search may combine. Only blocks of countries with
        state-level supply; never a locked block; a cut only where a level is left; a gain only in a state with
        urban-center supply (as the level-by-level placement gives them), on an existing block (one the history
        has, even if the rule cut it to 0) or on the new block the state may get."""
        ops = []
        for k in sorted(self.lv, key=str):
            t, st = self.where[k]
            if self.cs[t]["by_levels"] or k in self.locked:
                continue
            if self.lv[k] > 0:
                ops.append((k, -1))
            if self.cs[t]["states"][st]["supply"] > 0 and (not _is_new(k) or self._new_ok(k)):
                ops.append((k, 1))
        return ops

    def _new_ok(self, k):
        t, st = self.where[k]
        d = self.cs[t]["states"][st]
        return bool(d.get("new") and d.get("new_ok") and d["new"][0] == k)

    def refit(self, band, max_combos=SEARCH_COMBOS):
        """When the level-by-level placement ends outside the band: search the placements within up to SEARCH_DEPTH
        one-level moves of it (fewer where the market has many blocks, so that at most max_combos are tried) whose
        level count is the same or one off. Moves combine blocks on different methods, whose demand per level
        differs. Of the placements inside the band take the one with the fewest levels changed against the history,
        then supply/demand closest to 1.0, then the state names of the blocks it moves (sorted). Locks are kept, a
        state gets a new block only where it may hold one and has no other block left, and a market never ends with
        no bank while it has supply. Returns True and sets self.lv when one is found."""
        import itertools
        ops = self._ops()
        if not ops:
            return False
        depth = SEARCH_DEPTH
        while depth > 1 and math.comb(len(ops) + depth - 1, depth) > max_combos:
            depth -= 1
        base, d0, n0 = dict(self.lv), self.demand(), self.total()
        changed0 = sum(abs(base[k] - self.lv0[k]) for k in base)
        best = None
        for size in range(1, depth + 1):
            for combo in itertools.combinations_with_replacement(ops, size):
                delta = collections.Counter()
                for k, sg in combo:
                    delta[k] += sg
                if any((k, -sg) in combo for k, sg in combo):
                    continue            # a cut and a gain on one block cancel: a smaller combination has it
                if abs(sum(delta.values())) > 1:
                    continue
                lv = {k: base[k] + delta.get(k, 0) for k in delta}
                if any(v < 0 for v in lv.values()):
                    continue
                n = n0 + sum(delta.values())
                if n <= 0 and self.S > 0:
                    continue
                d = d0 + sum(v * self.intake[k] for k, v in delta.items())
                r = ratio(self.S, d)
                if r is None or not in_band(r, band):
                    continue
                changed = changed0 + sum(abs(v - self.lv0[k]) - abs(base[k] - self.lv0[k]) for k, v in lv.items())
                if best is not None and changed > best[0][0]:
                    continue
                full = dict(base)
                full.update(lv)
                if not self._placement_ok(full):
                    continue
                names = tuple(sorted(self.where[k][1] for k in delta if delta[k]))
                key = (changed, abs(r - 1), names)
                if best is None or key < best[0]:
                    best = (key, full)
        if best is None:
            return False
        self.lv = best[1]
        return True

    def _placement_ok(self, lv):
        """A new block only in a state whose other blocks are all at 0."""
        for k, n in lv.items():
            if _is_new(k) and n > 0:
                t, st = self.where[k]
                if any(lv[x] > 0 for x, _, _, _ in self.cs[t]["states"][st]["blocks"]):
                    return False
        return True

    def solve(self, band=(0.9, 1.1), n_max=None, ref_intake=0.0, rounds=ROUNDS):
        """Apply the rule; self.lv holds the result. The pass is repeated from its own result until it moves nothing
        (each repeat is strictly closer to 1.0), so the result is a fixed point: a rerun on the written history
        starts from it and stays. A block that reached 0 is gone for the repeats, as it is for a rerun. Returns
        {"levels", "supply", "demand1", "ratio1", "levels1", "fits", "unplaced" (levels the rule still wanted when
        no block could take one, signed, at the market's average intake), "single_dropped", "capped" (the pass was
        still moving in round `rounds`)}."""
        self.single = False
        if n_max is None:
            n_max = self.total() + 10 ** 6
        stuck, self.capped = False, False
        for _ in range(rounds):
            moved, stuck = self._solve_once(band, max(n_max, self.total()))
            if not moved:
                break
            self.dead |= {k for k, n in self.lv.items() if n == 0 and self.lv0[k] > 0}
        else:
            self.capped = True      # still moving in the last round: the result may not be a fixed point
        self.refitted = False
        if not in_band(self.ratio(), band) and not self.single and not stuck and self.S > 0:
            self.refitted = self.refit(band)
        d, n, r = self.demand(), self.total(), self.ratio()
        unplaced = 0
        if stuck and not self.single and not in_band(r, band):
            per = d / n if n and d > 0 else ref_intake
            if per > 0 and r > band[1]:
                unplaced = int(math.ceil((self.S / band[1] - d) / per - 1e-9))
            elif per > 0 and r < band[0]:
                unplaced = -min(n, int(math.ceil((d - self.S / band[0]) / per - 1e-9)))
        return {"levels": dict(self.lv), "supply": self.S, "demand1": d, "ratio1": r, "levels1": n,
                "fits": in_band(r, band), "unplaced": unplaced, "single_dropped": self.single,
                "capped": self.capped, "refitted": self.refitted}


# ---------------------------------------------------------------- save (--measure)

def parse_building(body, deposits_index, field, fnum, sub_block):
    """One building_manager entry -> {type, state, levels, staffing, pms, out, inp} (deposits a week; staffing is
    the save's occupied levels, None when the field is absent), or None when the entry has no building type.
    field/fnum/sub_block are tools/econ_bench/save.py's readers."""
    bt = field(body, "building")
    if not bt:
        return None
    m = re.search(r"^\tproduction_methods=\{([^}]*)\}", body, re.M)
    pms = m.group(1).replace('"', "").split() if m else []

    def good(block):
        return sum(float(v) for g, v in re.findall(r"(\d+)=\{\s*value=([\d.eE+-]+)", sub_block(body, block))
                   if int(g) == deposits_index)
    return {"type": bt, "state": field(body, "state"), "levels": fnum(body, "levels"),
            "staffing": fnum(body, "staffing") if field(body, "staffing") is not None else None, "pms": pms,
            "out": good("output_goods"), "inp": good("input_goods")}


def start_tag(tag, region, start_owner):
    """The tag a save row belongs to at the 1946.1.1 start. The save's owner keeps it when it owns the state region
    (or part of it) at start. Otherwise (a country released, or a state transferred, during play) the region's start
    owner takes it, and of several the one holding the most provinces there (ties by tag). Without start data for the
    region the save's owner keeps it."""
    owners = (start_owner or {}).get(region) if region else None
    if not owners or tag in owners:
        return tag
    return min(owners, key=lambda t: (-owners[t], t))


def measure_rows(buildings, state_country, country_tag, country_market, market_owner, uc_pms, bank_pms,
                 state_market=None, state_region=None, rev_out=None, stats=None, start_owner=None):
    """Table rows from the save's pieces, one per state region and owner. buildings: parse_building dicts;
    state_country: {state id: country id}; country_tag: {country id: tag}; country_market: {country id: market id or
    None}; market_owner: {market id: country id}; state_market: {state id: market id} where the save puts the market
    on the state (it then wins over the country's); state_region: {state id: STATE_X}; rev_out: {method: deposits a
    level at the recipes of the save's build} for the nominal output. The market column is the market owner's tag,
    the market id (`m<id>`) when the owner cannot be resolved, and the country's own tag when the save gives neither
    state nor country a market. If any state has no region name, every row is a country row (state `-`): the rule
    then runs in country mode. A country in two markets keeps the market of its first building and is noted.
    Urban-center levels whose amenity method is not a method of the tree, or (with rev_out) not one of the save's
    build, are left out whole: levels, output and nominal. start_owner ({STATE_X: {tag: provinces}} at the 1946.1.1
    start, gamedata.start_provinces) re-attributes a state row whose save owner does not own the region at start to
    the region's start owner (start_tag), in the start owner's market as the save reports it; rows that end on the
    same tag and state are summed. stats (a dict, filled when given): "uc" urban-center levels counted, "no_market_uc"
    those of them with no market on state or country, "no_market_tags" their owners, "reattributed" {(save tag,
    state, start tag): {"uc": levels, "bank": levels}}. Returns (rows, notes)."""
    rows, notes = {}, collections.Counter()
    todo = [b for b in buildings if b is not None and b["type"] in (UC, BANKS)]
    by_state = bool(state_region) and all((state_region or {}).get(b["state"]) for b in todo
                                          if country_tag.get(state_country.get(b["state"])))
    tag_market = {}
    cid_of = {}             # tag -> country id, for the market of a start owner (the first id with a market wins)
    for cid, t in sorted(country_tag.items(), key=lambda kv: (country_market.get(kv[0]) is None, str(kv[0]))):
        cid_of.setdefault(t, cid)
    for b in todo:
        cid = state_country.get(b["state"])
        tag = country_tag.get(cid)
        if tag is None:
            notes[f"{b['type']} levels in a state with no owner country"] += b["levels"]
            continue
        region = (state_region or {}).get(b["state"]) if by_state else None
        new = start_tag(tag, region, start_owner)
        mk = (state_market or {}).get(b["state"]) or country_market.get(cid)
        if new != tag:
            if stats is not None:
                ra = stats.setdefault("reattributed", {}).setdefault((tag, region, new), {"uc": 0, "bank": 0})
                ra["uc" if b["type"] == UC else "bank"] += b["levels"]
            if new in cid_of:
                cid = cid_of[new]
                mk = country_market.get(cid)
            else:
                notes[f"{new} (start owner of {region}, taking {tag}'s rows) is not in the save: counted in "
                      f"{tag}'s market"] += b["levels"]
            tag = new
        market = tag if mk is None else (country_tag.get(market_owner.get(mk)) or f"m{mk}")
        if stats is not None and b["type"] == UC:
            stats["uc"] = stats.get("uc", 0) + b["levels"]
            if mk is None:
                stats["no_market_uc"] = stats.get("no_market_uc", 0) + b["levels"]
                stats.setdefault("no_market_tags", set()).add(tag)
        if tag_market.setdefault(tag, market) != market:
            notes[f"{tag}: buildings in a second market ({market}), counted under {tag_market[tag]}"] += b["levels"]
            market = tag_market[tag]
        st = state_region[b["state"]] if by_state else None
        r = rows.setdefault((tag, st), {"market": market, "state": st, "tag": tag, "uc": collections.Counter(),
                                        "uc_deposits": 0.0, "uc_nominal": 0.0, "bank": collections.Counter(),
                                        "bank_deposits": 0.0, "_staff": 0.0, "_staff_lv": 0.0})
        kind, group = ("uc", uc_pms) if b["type"] == UC else ("bank", bank_pms)
        pm = next((p for p in b["pms"] if p in group), None)
        if pm is not None and kind == "uc" and rev_out is not None and not rev_out.get(pm):
            notes[f"{b['type']} levels on {pm}, which sells no {GOOD} at the save's revision (left out, with their "
                  f"output)"] += b["levels"]
            continue
        if pm is None:
            notes[f"{b['type']} levels without a {PMG_UC if kind == 'uc' else PMG_BANKS} method of the tree "
                  f"(left out{', with their output' if kind == 'uc' else ''})"] += b["levels"]
            if kind == "uc":
                continue
        else:
            r[kind][pm] += b["levels"]
        if kind == "bank":
            r["bank_deposits"] += b["inp"]
            continue
        r["uc_deposits"] += b["out"]
        if rev_out is not None:
            r["uc_nominal"] += b["levels"] * rev_out[pm]
        if b.get("staffing") is not None:
            r["_staff"] += b["staffing"]
            r["_staff_lv"] += b["levels"]
    out = []
    for r in rows.values():
        if not (sum(r["uc"].values()) or sum(r["bank"].values())):
            continue
        r["uc_staffing"] = r["_staff"] / r["_staff_lv"] if r["_staff_lv"] > 0 else None
        if rev_out is None or r["uc_nominal"] <= 0:
            r["uc_nominal"] = None
        del r["_staff"], r["_staff_lv"]
        out.append(r)
    if not by_state and todo:
        notes["states without a region name in the save: rows are per country (country mode)"] += 1
    return out, dict(notes)


def read_save(path, goods):
    """The pieces measure_rows needs, read as balance.read_save and econ_bench.save.extract read them:
    building_manager entries (building, state, levels, staffing, production_methods, output_goods, input_goods by
    goods index; `goods` is the goods table of the save's build), states (country; market and region if the save
    has them there), country_manager (definition, market). Confirmed on the 1946.6.1 save of e18cf82a5: the state's region name
    is `region="STATE_X"` on the states entry (without it the table is per country); the market owner is
    read from the top-level `market_manager` database's `owner` field (a `markets` database is also tried, as
    tools/econ_bench/funding.py does), and without it the market column is `m<market id>`, which still groups the
    countries of one market correctly. "market_source" says where market membership came from: `state field`,
    `country field` or `none`."""
    from tools.econ_bench.save import read_text, top_section, db_entries, field, fnum, sub_block
    text = read_text(path)
    names = [g["good"] for g in goods]
    idx = names.index(GOOD)
    m = re.search(r"^\s*(?:game_)?date=([\d.]+)", text[:5000], re.M)
    country_tag, country_market = {}, {}
    for cid, b in db_entries(top_section(text, "country_manager")):
        tag = field(b, "definition")
        if tag:
            country_tag[cid] = tag
            country_market[cid] = field(b, "market")
    state_country, state_market, state_region = {}, {}, {}
    for sid, b in db_entries(top_section(text, "states")):
        c, mk, rg = field(b, "country"), field(b, "market"), field(b, "region")
        if c:
            state_country[sid] = c
        if mk:
            state_market[sid] = mk
        if rg and rg.startswith("STATE_"):
            state_region[sid] = rg
    market_owner, owner_src = {}, None
    for name in ("market_manager", "markets"):
        for mid, b in db_entries(top_section(text, name)):
            o = field(b, "owner")
            if o:
                market_owner[mid] = o
        if market_owner:
            owner_src = name
            break
    buildings = [parse_building(b, idx, field, fnum, sub_block)
                 for _, b in db_entries(top_section(text, "building_manager"))]
    source = "state field" if state_market else "country field" if any(country_market.values()) else "none"
    return {"date": m.group(1) if m else None, "buildings": buildings, "state_country": state_country,
            "country_tag": country_tag, "country_market": country_market, "market_owner": market_owner,
            "state_market": state_market, "state_region": state_region, "market_source": source,
            "owner_source": owner_src}


def measure_check(rows, default=T_UC):
    """Why a measured table cannot be trusted, or None: urban centers that sell no deposits at all (the goods index
    or the output field is not what the reader expects), or more than a third of the urban-center rows without a
    usable throughput."""
    uc = [r for r in rows if sum(r["uc"].values()) > 0]
    if not uc:
        return None
    if sum(r["uc_deposits"] or 0 for r in uc) <= 0:
        return ("urban centers exist and their measured deposits output is 0: the goods index of the save's build "
                "or the output_goods field is not what this reader expects")
    how = [row_throughput(r, default)[1] for r in uc]
    bad = how.count("default") + how.count("excluded")
    if 3 * bad > len(uc):
        return (f"{bad} of {len(uc)} urban-center rows have no usable throughput (staffing or nominal output "
                "missing, or staffing under 0.5): the staffing field or the save revision's recipes do not fit")
    clamped, measured = how.count("clamped"), how.count("clamped") + how.count("measured")
    if 3 * clamped > measured:
        return (f"{clamped} of {measured} measured urban-center rows are outside the throughput clamp "
                f"{T_UC_CLAMP[0]:g}-{T_UC_CLAMP[1]:g}: the recipes of the save revision do not fit the save")
    return None


def bank_levels(buildings, state_country, country_tag, state_region=None, start_owner=None):
    """{tag: bank levels} of a save's building entries, by the owner at start (start_tag) when state_region and
    start_owner are given, so that a state released or transferred during play does not read as a history
    difference."""
    out = collections.Counter()
    for b in buildings:
        if b is not None and b["type"] == BANKS:
            tag = country_tag.get(state_country.get(b["state"]))
            if tag:
                out[start_tag(tag, (state_region or {}).get(b["state"]), start_owner)] += b["levels"]
    return dict(out)


def bank_difference(save, hist):
    """(save total, history total, sum of the owners' absolute differences / history total, [(tag, save, history)]
    for the owners that differ, largest difference first)."""
    diff = sorted(((t, save.get(t, 0), hist.get(t, 0)) for t in set(save) | set(hist)
                   if save.get(t, 0) != hist.get(t, 0)), key=lambda x: (-abs(x[1] - x[2]), x[0]))
    st, ht = sum(save.values()), sum(hist.values())
    off = sum(abs(a - b) for _, a, b in diff)
    return st, ht, (off / ht if ht else (math.inf if off else 0.0)), diff


def cmd_measure(args):
    from .balance import goods_table
    if not args.save_rev:
        raise SystemExit("funding --measure: --save-rev REV is required (the commit the save was made from: the "
                         "nominal urban-center output is counted at that build's recipes, and its static "
                         "urbanization is recorded in the table)")
    rev = resolve_rev(args.root, args.save_rev)
    _, groups, uc_out, bank_in = recipes(args.root)
    with tree_at(args.root, rev) as td:
        pms_rev, groups_rev, _ = GD.production_methods(td)
        info_rev = GD.building_info(td)
        goods_rev = goods_table(td)     # the goods index of the save's build, not the tree's
    rev_out = method_amounts(pms_rev, groups_rev, PMG_UC, "outputs")
    if GOOD not in [g["good"] for g in goods_rev]:
        raise SystemExit(f"funding --measure: no `{GOOD}` good at {rev[:9]}")
    try:
        hist_rev = P.parse_all_at(args.root, rev)
    except (subprocess.CalledProcessError, OSError, tarfile.TarError):
        raise SystemExit(f"funding --measure: revision {rev[:12]} has no common/history/buildings")
    urb = static_urbanization(hist_rev, info_rev)
    sv = read_save(args.measure, goods_rev)
    source = sv["market_source"]
    if source == "none":
        if not args.assume_own_market:
            raise SystemExit("funding --measure: the save gives no market membership (no `market` field on states "
                             "or countries), so customs unions cannot be told apart. Fix the reader, or pass "
                             "--assume-own-market to write every country as its own market.")
        source = "none: every country its own market (--assume-own-market)"
    else:
        source += (f"; owners from {sv['owner_source']}" if sv["owner_source"] else "; owners not found (m<id> labels)")
    stats = {}
    start_owner = GD.start_provinces(args.root)     # the table describes the world at the 1946.1.1 start
    rows, notes = measure_rows(sv["buildings"], sv["state_country"], sv["country_tag"], sv["country_market"],
                               sv["market_owner"], list(uc_out), list(bank_in), sv["state_market"],
                               sv["state_region"], rev_out, stats, start_owner)
    if not rows:
        raise SystemExit("funding --measure: no urban centers or banks found; the save's structure is not the one "
                         "this reader expects (see read_save)")
    bad = measure_check(rows)
    if bad:
        raise SystemExit(f"funding --measure: {bad}. No table written.")
    warn = []
    # partial market membership
    lone = sorted(stats.get("no_market_tags", ()))
    if lone and sv["market_source"] != "none":
        share = stats["no_market_uc"] / stats["uc"]
        txt = (f"{len(lone)} countries with no readable market ({stats['no_market_uc']:g} of {stats['uc']:g} "
               f"urban-center levels, {share:.1%}), each written as its own market: {' '.join(lone)}")
        if share > NO_MARKET_SHARE and not args.assume_own_market:
            raise SystemExit(f"funding --measure: {txt}. More than {NO_MARKET_SHARE:.0%} of the urban-center levels: "
                             "fix the reader, or pass --assume-own-market. No table written.")
        source += f"; {txt}"
        warn.append(txt)
    # the save's banks against the history at the revision
    by_state = all(r["state"] for r in rows)
    st, ht, off, diff = bank_difference(bank_levels(sv["buildings"], sv["state_country"], sv["country_tag"],
                                                    sv["state_region"] if by_state else None, start_owner),
                                        _history_banks(hist_rev))
    bank_txt = f"bank levels: save {st:g}, history at {rev[:9]} {ht:g}"
    if diff:
        txt = (f"{bank_txt}; {len(diff)} owners differ by {off:.1%} of the history's levels in all (save / "
               "history): " + ", ".join(f"{t} {a:g}/{b:g}" for t, a, b in diff[:10])
               + (" ..." if len(diff) > 10 else ""))
        if off > BANK_DIFF and not args.force:
            raise SystemExit(f"funding --measure: {txt}. More than {BANK_DIFF:.0%}: a wrong --save-rev or a save made "
                             "late in the game. Pass --force to write the table anyway. No table written.")
        warn.append(txt + " (a wrong --save-rev, or a save made after banks were built)")
    per_country = not all(r["state"] for r in rows)
    if per_country:
        warn.append("the save's states have no region name, so the rows are per country: `funding --write` "
                    "refuses a table without state rows")
    tags = {r["tag"] for r in rows}
    comment = [f"start_history funding: urban-center and bank levels by method, measured from a save dated "
               f"{sv['date']} ({os.path.basename(args.measure)}) with `funding --measure`.",
               "market = the tag of the market's owner (m<id> where the save does not give it); state = the state "
               "region (`-`: a row per country). uc_deposits = the save's weekly urban-center deposits output, "
               "uc_nominal = levels x deposits a level at the save's recipes, uc_staffing = occupied / levels: "
               "throughput at full staffing = uc_deposits / (uc_nominal x uc_staffing). bank_deposits = the save's "
               "weekly bank deposits input (not used by the rule).",
               "#urbanization = static urbanization per country at the save's commit (history levels x group "
               "urbanization, building_banks left out); `funding` refuses when the tree is more than 10% away."]
    reatt = [f"{a} {s} -> {b} (urban-center levels {v['uc']:g}, bank levels {v['bank']:g})"
             for (a, s, b), v in sorted(stats.get("reattributed", {}).items())]
    comment += [f"start owner: {x}" for x in reatt]
    comment += [f"note: {k}: {v:g}" for k, v in sorted(notes.items())]
    comment += [f"WARNING: {w}" for w in warn]
    path = args.table or TABLE
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(table_text(rows, list(uc_out), list(bank_in), comment, rev,
                           {t: v for t, v in urb.items() if t in tags}, source))
    ucn = sum(sum(r["uc"].values()) for r in rows)
    bkn = sum(sum(r["bank"].values()) for r in rows)
    nominal = sum(r["uc_nominal"] or 0 for r in rows)
    out = sum(r["uc_deposits"] for r in rows)
    print(f"{path}: {len(rows)} rows ({'per state' if all(r['state'] for r in rows) else 'per country'}), "
          f"{len(tags)} countries in {len({r['market'] for r in rows})} markets; urban-center levels {ucn:g}, bank "
          f"levels {bkn:g}; urban-center deposits {out:.0f} a week = {out / nominal if nominal else 0:.3f} of nominal "
          f"at the recipes of {rev[:9]} (not corrected for staffing)")
    print(f"save date {sv['date']}; {bank_txt}")
    print(f"market source: {source}")
    if reatt:
        print(f"rows attributed to the owner at the 1946.1.1 start ({len(reatt)}; save owner -> start owner):")
        for x in reatt:
            print(f"  {x}")
    for k, v in sorted(notes.items()):
        print(f"note: {k}: {v:g}")
    for w in warn:
        print(f"\n*** WARNING: {w} ***")
    return 0


def _history_banks(files):
    out = collections.Counter()
    for bf in files:
        for r in bf.rows:
            if r.building == BANKS and r.owner:
                out[r.owner] += r.levels
    return dict(out)


# ---------------------------------------------------------------- the rule on the history

def spec_tag(owner, state):
    """The tag whose spec sizes a block: the owner, or a slice's virtual tag (PAK for HND's blocks in the PAK states)."""
    from .asia import virtual_owner
    return virtual_owner(owner, state)


def _banned(root):
    """Tags whose country history names law_industry_banned."""
    import glob
    out = set()
    for p in glob.glob(os.path.join(root, "common/history/countries/*.txt")):
        t = re.sub(r"#[^\n]*", "", open(p, encoding="utf-8-sig").read())
        if BAN_LAW in t:
            out.add(os.path.basename(p).split(" ")[0])
    return out


class Plan:
    """The rule applied to parsed history files; nothing is written here."""

    def __init__(self, root, files, table, band, t_uc=T_UC, t_banks=T_BANKS, blame_rev=None,
                 locks=None, blame=None):
        self.root, self.files, self.band = root, files, band
        self.pms, self.groups, self.uc_out, self.bank_in = recipes(root)
        self.group = self.groups[PMG_BANKS]
        self.techs = GD.country_techs(root)
        self.need = set(GD.building_info(root).get(BANKS, {}).get("techs", []))
        self.banned = _banned(root)
        self.t_uc, self.t_banks = t_uc, t_banks
        self.locks = L.load_locks() if locks is None else locks
        self.blame = blame or L.Blame(root, blame_rev)
        self.log = []
        # table
        self.mode = "state" if table and all(r["state"] for r in table) else "country"
        if self.mode == "country" and any(r["state"] for r in table):
            self.log.append("the table mixes state rows and country rows: country mode, states ignored")
        self.market_of, self.supply, self.nominal = {}, collections.Counter(), collections.Counter()
        self.state_supply = collections.Counter()
        self.table_banks = collections.defaultdict(collections.Counter)    # tag -> {banking method: levels}
        self.throughput_how = collections.Counter()
        self.clamped, self.defaulted = [], []
        for r in table:
            if r["tag"] in self.market_of and self.market_of[r["tag"]] != r["market"]:
                raise SystemExit(f"funding: {r['tag']} is in two markets in the table")
            self.market_of[r["tag"]] = r["market"]
            nom = row_nominal(r, self.uc_out)
            t, src, raw = row_throughput(r, t_uc)
            self.nominal[r["tag"]] += nom
            self.supply[r["tag"]] += nom * t
            if self.mode == "state":
                self.state_supply[(r["tag"], r["state"])] += nom * t
            for pm, lv in r["bank"].items():
                if lv and pm in self.bank_in:
                    self.table_banks[r["tag"]][pm] += lv
            if not nom:
                continue
            self.throughput_how[src] += 1
            where = f"{r['tag']} {r['state'] or '(country)'}"
            if src == "clamped":
                self.clamped.append(f"{where}: raw throughput {raw:.3f}, counted at {t:g}; supply {nom * t:,.0f} "
                                    f"instead of {nom * raw:,.0f} ({nom * (t - raw):+,.0f})")
            elif src == "excluded":
                self.defaulted.append(f"{where}: staffing {r['uc_staffing']:.2f} is under {MIN_STAFFING:g} (raw "
                                      f"throughput {raw:.3f}); default {t:g}, supply {nom * t:,.0f}")
            elif src == "default":
                self.defaulted.append(f"{where}: no measured output, nominal output or staffing; default {t:g}, "
                                      f"supply {nom * t:,.0f}")
        # bank blocks
        self.rows = []          # (bf, row, method, intake a level, locked)
        self.unnamed = {}       # row.id -> the method --write names on an unlocked block that names none
        self.unnamed_locked = {}    # row.id -> the method a locked block that names none is counted at
        for bf in files:
            for r in bf.rows:
                if r.building != BANKS or not r.owner or r.levels <= 0:
                    continue
                # a block that names no banking method runs the best its owner's technology allows (the 1946.10.1
                # probe save, deposits.md); --write names that method on every such block that is not locked
                pm = next((p for p in r.pms if p in self.group), None)
                locked = (not r.canonical) or _locked(bf, r, self.blame, self.locks)
                if pm is None:
                    pm = best_method(self.group, self.pms, self.techs.get(r.owner))
                    (self.unnamed_locked if locked else self.unnamed)[r.id] = pm
                self.rows.append((bf, r, pm, self.bank_in[pm] * t_banks, locked))
        self.by_tag = collections.defaultdict(list)
        for x in self.rows:
            self.by_tag[x[1].owner].append(x)
        self.containers = {}
        for bf in files:
            for i, c in enumerate(bf.containers):
                self.containers.setdefault((c.state, c.owner), (bf, i))
        self.new = {}           # ("new", tag, state) -> (bf, container index, method, intake)
        self.markets = {}
        self.result = {}        # row.id -> new levels (changed rows only)
        self.new_levels = {}    # ("new", tag, state) -> levels
        self.no_block = []      # states that fund a bank and may not hold a new block
        self.by_levels = []     # countries whose change is spread by current levels (no state-level supply)
        self.no_state_data = [] # (tag, levels before, after): changes placed by current levels under the doubling cap
        self._solve()

    # -- new blocks
    def new_method(self, tag):
        """The method a new block gets, and the one reference for "a state funds a bank" in this country: the
        method the table says most of the country's bank levels run, else the best its technology allows. It does
        not depend on the history's blocks, so a rerun reads the same."""
        named = self.table_banks.get(tag)
        if named:
            return min(named, key=lambda p: (-named[p], self.group.index(p)))
        return best_method(self.group, self.pms, self.techs.get(tag))

    def _may_hold(self, tag, state=None):
        """(True, None) when `tag` may get a new bank block (in `state`), else (False, why)."""
        if tag not in self.techs:
            return False, "no country history"
        if not self.need <= self.techs[tag]:
            return False, f"lacks {', '.join(sorted(self.need - self.techs[tag]))}"
        if tag in self.banned:
            return False, BAN_LAW
        if state is not None:
            if (state, tag) not in self.containers:
                return False, "no region_state block in the history"
            bf, _ = self.containers[(state, tag)]
            here = [r for r in bf.rows if r.state == state and r.owner == tag]
            ok, _, why = L.check_container(state, tag, self.locks, here, bf, self.blame)
            if not ok:
                return False, f"locked: {why}"
        return True, None

    def _new_key(self, tag, state):
        key = ("new", tag, state)
        pm = self.new_method(tag)
        bf, ci = self.containers[(state, tag)]
        self.new[key] = (bf, ci, pm, self.bank_in[pm] * self.t_banks)
        return key, self.new[key][3]

    def _first_block(self, tags):
        """Where a market without any block that can grow gets its first one when its countries have no state-level
        supply: the country with the most supply that may hold one, in its state with the most history levels."""
        why = []
        for t in sorted(tags, key=lambda t: (-self.supply[t], t)):
            if self.supply[t] <= 0:
                continue
            ok, w = self._may_hold(t)
            if not ok:
                why.append(f"{t}: {w}")
                continue
            lv = collections.Counter()
            for bf in self.files:
                for r in bf.rows:
                    if r.owner == t and r.building:
                        lv[r.state] += r.levels
            states = [s for (s, o) in sorted(self.containers) if o == t and self._may_hold(t, s)[0]
                      and not any(x[1].state == s for x in self.by_tag.get(t, []))]
            if not states:
                why.append(f"{t}: no unlocked region_state block without a bank")
                continue
            return (t, min(states, key=lambda s: (-lv[s], s))), why
        return None, why

    def _market_countries(self, tags):
        cs = {}
        for t in tags:
            blocks = collections.defaultdict(list)
            for _, r, _, i, lk in self.by_tag.get(t, []):
                blocks[r.state].append((r.id, r.levels, i, lk))
            sup = {s: v for (tg, s), v in self.state_supply.items() if tg == t and v > 0}
            c = {"supply": self.supply[t], "by_levels": not sup, "states": {}}
            ref = self.bank_in[self.new_method(t)] * self.t_banks
            for s in sorted(set(blocks) | set(sup)):
                d = {"supply": sup.get(s, 0.0), "blocks": blocks.get(s, []), "new": None, "new_ok": False}
                funds = d["supply"] >= KEEP_ONE * ref
                if not any(lk for _, _, _, lk in d["blocks"]) and funds:
                    ok, why = self._may_hold(t, s)
                    if ok:
                        d["new"], d["new_ok"] = self._new_key(t, s), True
                    elif not d["blocks"]:
                        self.no_block.append(f"{t} {s}: supply {d['supply']:,.0f}, no new block ({why})")
                c["states"][s] = d
            if c["by_levels"] and c["supply"] > 0 and self.mode == "state" and blocks:
                self.by_levels.append(t)
            cs[t] = c
        return cs

    def _solve(self):
        by_market = collections.defaultdict(list)
        for t, mk in self.market_of.items():
            by_market[mk].append(t)
        min_intake = min(v for v in self.bank_in.values() if v > 0) * self.t_banks
        for mk in sorted(by_market, key=str):
            tags = sorted(by_market[mk])
            cs = self._market_countries(tags)
            S = sum(c["supply"] for c in cs.values())
            note = []
            m = Market(cs)
            D0, n0 = m.demand(), m.total()
            can_grow = any(m._gain_key(t, s) is not None for t in tags for s in cs[t]["states"])
            if S > 0 and not can_grow and ratio(S, D0) > self.band[1]:
                cand, why = (None, [])
                if all(c["by_levels"] for c in cs.values() if c["supply"] > 0):
                    cand, why = self._first_block(tags)
                if cand:
                    t, s = cand
                    cs[t]["states"][s] = {"supply": 0.0, "blocks": [], "new": self._new_key(t, s), "new_ok": True}
                    m = Market(cs)
                else:
                    note.append("supply but no block that can grow and no state that can take a bank block"
                                + (f" ({'; '.join(why)})" if why else ""))
            p = m.solve(self.band, int(math.ceil(S / (self.band[0] * min_intake))) + 1, min_intake)
            moved = 0
            for k, n in p["levels"].items():
                moved += n != m.lv0[k]
                if _is_new(k):
                    if n > 0:
                        self.new_levels[k] = n
                elif n != m.lv0[k]:
                    self.result[k] = n
            self.by_levels += sorted(m.fallback)
            if p["capped"]:
                note.append(f"the rule was still moving after {ROUNDS} rounds: a rerun may move more")
            for t in tags:
                if not cs[t]["by_levels"]:
                    continue
                keys = [k for st in cs[t]["states"] for k in m._keys(t, st)]
                # with country rows every change is by current levels; in a state table a cut is not capped
                if any(p["levels"][k] > m.lv0[k] or (self.mode == "country" and p["levels"][k] != m.lv0[k])
                       for k in keys):
                    self.no_state_data.append((t, sum(m.lv0[k] for k in keys), sum(p["levels"][k] for k in keys)))
            p.update(tags=tags, countries=cs, notes=note, demand0=D0, levels0=n0, ratio0=ratio(S, D0), moved=moved)
            self.markets[mk] = p

    # -- figures
    def country(self, tag):
        """(levels before, after, demand before, after, locked levels) of a tag's bank blocks."""
        b = a = db = da = lk = 0
        for _, r, _, i, locked in self.by_tag.get(tag, []):
            n = self.result.get(r.id, r.levels)
            b, a, db, da = b + r.levels, a + n, db + r.levels * i, da + n * i
            lk += r.levels if locked else 0
        for k, n in self.new_levels.items():
            if k[1] == tag:
                a += n
                da += n * self.new[k][3]
        return b, a, db, da, lk

    def untouched(self):
        """Tags with bank blocks that the table does not cover."""
        return sorted(t for t in self.by_tag if t not in self.market_of)

    def doubled(self):
        """[(tag, state, before, after)] for the blocks that more than double."""
        return sorted((r.owner, r.state, r.levels, self.result[r.id]) for _, r, _, _, _ in self.rows
                      if r.id in self.result and self.result[r.id] > 2 * r.levels)

    def removed(self):
        return sorted((r.owner, r.state, r.levels) for _, r, _, _, _ in self.rows if self.result.get(r.id) == 0)

    def methods_named(self):
        """[(tag, state, levels after, method)] for the unlocked blocks that name no banking method and keep a
        level: --write adds the method line (levels unchanged unless the block is also resized)."""
        return sorted((r.owner, r.state, self.result.get(r.id, r.levels), self.unnamed[r.id])
                      for _, r, _, _, _ in self.rows if r.id in self.unnamed and self.result.get(r.id, r.levels) > 0)

    def methods_locked(self):
        """[(tag, state, levels, method)]: locked blocks that name no banking method, counted at that method and
        left as they are."""
        return sorted((r.owner, r.state, r.levels, self.unnamed_locked[r.id])
                      for _, r, _, _, _ in self.rows if r.id in self.unnamed_locked)

    def spec_totals(self):
        """{spec tag: (bank levels after, {state: levels after}, changed)} over the blocks of the countries in the
        markets the pass moved (a market it left alone leaves its specs alone), by the spec that sizes each block."""
        tot, dist, changed = collections.Counter(), collections.defaultdict(collections.Counter), set()
        for t in self.market_of:
            if not self.markets[self.market_of[t]]["moved"]:
                continue
            for _, r, _, _, _ in self.by_tag.get(t, []):
                st = spec_tag(r.owner, r.state)
                n = self.result.get(r.id, r.levels)
                tot[st] += n
                if n:
                    dist[st][r.state] += n
                if r.id in self.result:
                    changed.add(st)
        for (_, t, s), n in self.new_levels.items():
            st = spec_tag(t, s)
            tot[st] += n
            dist[st][s] += n
            changed.add(st)
        return {st: (tot[st], dict(dist[st]), st in changed) for st in tot}

    def changes(self):
        """(changes, inserts, raw) for emit.emit_file, each keyed by file name: changes {row.id: (node, tag, spec)}
        for the resized blocks, inserts {container index: [(node, tag, spec)]} for the new ones, raw [(start, end,
        "")] for the removed ones (the block, its tag comment and the plain comment lines directly above it)."""
        market_note = {}
        for mk, p in self.markets.items():
            for t in p["tags"]:
                market_note[t] = (f"{TAG} market {mk} bank levels {p['levels0']} -> {p['levels1']}, deposits "
                                  f"supply/demand {_r(p['ratio0'])} -> {_r(p['ratio1'])} ({REASON})")
        ch = collections.defaultdict(dict)
        ins = collections.defaultdict(lambda: collections.defaultdict(list))
        raw = collections.defaultdict(list)
        for bf, r, _, _, _ in self.rows:
            pm = self.unnamed.get(r.id)
            if r.id not in self.result:
                if pm:          # a method line only: the levels and the ownership stay as they are
                    tag, spec = method_comment(r, pm)
                    ch[bf.name][r.id] = (E.set_pms(copy.deepcopy(r.node), list(r.pms) + [pm]), tag, spec)
                continue
            n = self.result[r.id]
            if n > 0:
                note = market_note[r.owner] + (f"; bank method named {pm}" if pm else "")
                tag, spec = comment(r, note)
                node = E.scale_ownership(r, n)
                ch[bf.name][r.id] = (E.set_pms(node, list(r.pms) + [pm]) if pm else node, tag, spec)
            else:
                raw[bf.name].append((comment_start(bf.text, r.span[0]), r.span[1], ""))
        for key, n in sorted(self.new_levels.items()):
            _, t, st = key
            bf, ci, pm, _ = self.new[key]
            ins[bf.name][ci].append((E.new_block(BANKS, self._new_ownership(t, st, n), [pm]), spec_tag(t, st),
                                     market_note[t]))
        return ch, ins, raw

    def render_files(self, every=False):
        """{path: bytes} of the buildings files that change (all of them with every=True)."""
        ch, ins, raw = self.changes()
        out = {}
        for bf in self.files:
            if every or bf.name in ch or bf.name in ins or bf.name in raw:
                out[bf.path] = E.emit_file(bf, ch.get(bf.name, {}), ins.get(bf.name, {}), raw.get(bf.name, []))
        return out

    def _new_ownership(self, tag, state, levels):
        """The form of the country's other bank blocks (the first one's first entry); for a country without banks
        its financial district where its other blocks are owned that way, else the country."""
        kind = None
        for _, r, _, _, _ in self.by_tag.get(tag, []):
            if r.ownership and r.ownership[0]["kind"] in ("building", "country"):
                kind = r.ownership[0]["kind"]
                break
        if kind is None:
            fd = any(o["kind"] == "building" and "financial_district" in o["fields"].get("type", "")
                     for f in self.files for r in f.rows if r.owner == tag for o in r.ownership)
            kind = "building" if fd else "country"
        if kind == "building":
            return [("building", {"type": '"building_financial_district"', "country": f'"c:{tag}"',
                                  "levels": str(levels), "region": f'"{state}"'})]
        return [("country", {"country": f'"c:{tag}"', "levels": str(levels)})]

    def override_rows(self):
        """overrides.tsv rows (building, commit, slice, reason) for the non-bulk commits that last sized the blocks
        this pass changes; [] when git cannot blame the files."""
        seen = set()
        try:
            for bf, r, _, _, _ in self.rows:
                if r.id in self.result:
                    for c in self.blame.row_commits(bf, r):
                        if not any(c.startswith(g) for g in L.BULK_GENERATORS) and set(c) != {"0"}:
                            seen.add(c[:9])
        except Exception as e:      # no git, or the files are not committed
            self.log.append(f"overrides: git blame not available ({type(e).__name__}); no override rows listed")
            return []
        return [(BANKS, c, SLICE, f"{REASON}: bank levels sized to the market's urban-center deposits")
                for c in sorted(seen)]


def _r(x):
    return "-" if x is None else "inf" if x == math.inf else f"{x:.2f}"


def comment_start(text, start):
    """Where a removed block's lines begin: `start` (the block, or its tag comment), moved up over the plain
    comment lines directly above it. A comment that follows another block's closing brace without a blank line is
    still that next block's comment, so it goes with the block it sits on."""
    while start > 0:
        ps = text.rfind("\n", 0, start - 1) + 1
        if not text[ps:start].strip().startswith("#"):
            break
        start = ps
    return start


def method_comment(r, pm):
    """(tag, text) of a block that only gets its banking method named: every earlier note is kept in front."""
    st = spec_tag(r.owner, r.state)
    note = f"{TAG} bank method named {pm} (levels unchanged)"
    prior = (r.tagged or "").strip()
    if prior.startswith(P.TAG_COMMENT):
        prior = prior[len(P.TAG_COMMENT):].strip()
        for t in (st, r.owner):
            if prior.startswith(t + " "):
                st, prior = t, prior[len(t) + 1:]
                break
        if prior:
            return st, f"{prior}; {note}"
    return st, note


def comment(r, note):
    """(tag, text) of the block's tag comment. The tag is the one the block's comment already carries when that is
    its owner or the tag of the spec that sizes it (PAK on HND's blocks), else the spec tag; an earlier rule's note
    is kept in front and an earlier funding note replaced."""
    st = spec_tag(r.owner, r.state)
    prior = (r.tagged or "").strip()
    if prior.startswith(P.TAG_COMMENT):
        prior = prior[len(P.TAG_COMMENT):].strip()
        for t in (st, r.owner):
            if prior.startswith(t + " "):
                st, prior = t, prior[len(t) + 1:]
                break
        prior = prior.split(f"; {TAG} ")[0]
        if prior.startswith(TAG):
            prior = ""
        if prior:
            return st, f"{prior}; {note}"
    return st, note


# ---------------------------------------------------------------- specs and overrides (--write)

def distribution_text(dist):
    """{state: levels} in the spec's explicit form, `STATE_X:n STATE_Y:m` (largest first)."""
    return " ".join(f"{s}:{n}" for s, n in sorted(dist.items(), key=lambda kv: (-kv[1], kv[0])) if n > 0)


def spec_text(text, total, dist=None, keep=False, building=BANKS, reason=REASON,
              source="tools/start_history/funding.py"):
    """(text with the `building` row set (default building_banks), 'set' | 'added' | 'none'). refill.py passes its own
    building, reason and source; the defaults are funding's. The row gets the total, class `fixed`
    (`strip`, 0 and the empty distribution `-` where the total is 0), "; funding rule" after its reason (the bare "funding rule" where it had
    none) and the distribution `STATE_X:n ...` of `dist` ({state: levels}: the levels funding left). With
    keep=True (funding moved none of the spec's blocks) a distribution the row already has stays, unless it is
    an explicit one whose levels do not add up to the total; a row whose distribution is `-` always gets the
    explicit one, because the refits read `-` as a state name. Other columns
    and line endings are kept. A spec without the row gets one at the end unless the total is 0."""
    lines = text.split("\n")
    hit = False
    d = distribution_text(dist) if dist else ""
    for i, line in enumerate(lines):
        cr = line.endswith("\r")
        p = line.rstrip("\r").split("\t")
        if line.startswith("#") or len(p) < 7 or p[0] != building or p[4] == "absorb":
            continue
        hit = True
        p[1], p[4] = str(total), ("fixed" if total > 0 else "strip")
        if total <= 0:
            p[2] = "-"          # strip: no levels left, so no distribution (the refits give a strip row no weights)
        elif d and not (keep and p[2].strip() not in ("", "-") and _sums_to(p[2], total)):
            p[2] = d
        if p[5].strip() in ("", "-"):
            p[5] = reason
        elif p[5] != reason and not p[5].endswith(f"; {reason}"):
            p[5] = f"{p[5]}; {reason}"
        lines[i] = "\t".join(p) + ("\r" if cr else "")
    if hit:
        return "\n".join(lines), "set"
    if total <= 0:
        return text, "none"
    nl = "\r\n" if "\r\n" in text else "\n"
    row = "\t".join([building, str(total), d or "scale", "-", "fixed", reason, source])
    return text + ("" if text.endswith("\n") or not text else nl) + row + nl, "added"


def spec_updates(totals, spec_dir=None, building=BANKS, reason=REASON, source="tools/start_history/funding.py",
                 who="funding", texts=None):
    """({path: new text}, tags with no spec file, tags whose spec gets a new row) for {spec tag: (total, {state:
    levels}, changed)}. Every new text is read back with war_damaged.load_spec (the refits' parser) first.
    building, reason, source and who (the prefix of the error lines) default to funding's; texts ({path: text}) stands
    in for the files on disk, so refill.py can set several buildings' rows of one spec in turn."""
    from .war_damaged import load_spec
    spec_dir = spec_dir or os.path.join(HERE, "specs")
    out, no_spec, added = {}, [], []
    for tag, (total, dist, changed) in sorted(totals.items()):
        path = os.path.join(spec_dir, f"{tag}.tsv")
        if not os.path.exists(path):
            no_spec.append(tag)
            continue
        text = (texts or {}).get(path)
        if text is None:
            text = open(path, encoding="utf-8", newline="").read()
        new, how = spec_text(text, total, dist, keep=not changed, building=building, reason=reason, source=source)
        if how == "added":
            added.append(tag)
        if new != text:
            with tempfile.TemporaryDirectory() as td:
                with open(os.path.join(td, f"{tag}.tsv"), "w", encoding="utf-8", newline="") as f:
                    f.write(new)
                try:
                    rows = [r for r in load_spec(tag, td) if r["building"] == building and r["class"] != "absorb"]
                except ValueError as e:
                    raise SystemExit(f"{who}: specs/{tag}.tsv does not parse with the {building} row set "
                                     f"({str(e).split(': ', 1)[-1]}); nothing written")
            if (len(rows) != 1 or rows[0]["total"] != total or rows[0]["class"] != ("fixed" if total > 0 else "strip")
                    or (total > 0 and not _distribution_ok(rows[0]["distribution"]))):
                raise SystemExit(f"{who}: the {building} row written to {tag}.tsv does not read back")
            out[path] = new
    return out, no_spec, added


def _sums_to(d, total):
    """False only for an explicit `STATE_X:n ...` distribution whose whole numbers do not add up to the total."""
    parts = [x.partition(":")[2] for x in d.split()]
    if d.startswith(("geo:", "scale")) or d == "*" or not parts or not all(x.isdigit() for x in parts):
        return True
    return sum(int(x) for x in parts) == total


def _distribution_ok(d):
    """A distribution war_damaged.weights reads: geo:<sector>, scale, scale!STATE,..., or STATE_X:n ..."""
    if d.startswith("geo:") or d in ("scale", "*") or d.startswith("scale!"):
        return True
    return bool(d.split()) and all(re.fullmatch(r"STATE_\w+(:\d+(\.\d+)?)?", part) for part in d.split())


def overrides_text(rows, text):
    """(overrides.tsv text with the rows it does not have yet (same building, commit and slice), the rows added)."""
    have = {tuple(l.rstrip("\r").split("\t")[:3]) for l in text.split("\n") if l and not l.startswith("#")}
    add = [r for r in rows if tuple(r[:3]) not in have]
    if add:
        if not text.endswith("\n"):
            text += "\n"
        text += "".join("\t".join(r) + "\n" for r in add)
    return text, add


# ---------------------------------------------------------------- report

def render(plan, table_path, overrides, spec_notes, nchg, nnew, written, provisional=False, notes=(), nrem=0,
           start_rows=()):
    def price(d, s):
        p = implied_price(d, s)
        return "-" if p is None else f"{p:.2f}"

    def ratio_txt(s, d):
        return _r(ratio(s, d))

    th = plan.throughput_how
    out = ["# start_history funding: bank levels sized to urban-center deposits"
           + (f" ({PROVISIONAL} TABLE)" if provisional else ""), ""]
    if provisional:
        out += [f"**{PROVISIONAL} TABLE.** `{os.path.basename(table_path)}` is not measured from a save of this "
                "build: the figures below are a dry estimate and `--write` is refused.", ""]
    out += [f"Table: `{os.path.basename(table_path)}`, **{plan.mode} mode** ("
            + ("a market's change goes level by level to the country, then the state, furthest from its share of "
               "urban-center supply" if plan.mode == "state" else
               "no per-state figures: a market's change goes to the country furthest from its share of supply and "
               "over that country's blocks by their current levels, no block more than doubles") + "). Markets "
            "inside the band are not touched. "
            f"Supply = urban-center levels x the method's deposits x the row's measured throughput at full staffing "
            f"(clamped to {T_UC_CLAMP[0]:g}-{T_UC_CLAMP[1]:g}; {th['measured']} rows measured, {th['clamped']} "
            f"clamped, {th['default'] + th['excluded']} at the default {plan.t_uc:g}); demand = history bank levels "
            f"x the method's deposits x {plan.t_banks:g}; band {plan.band[0]:g}-{plan.band[1]:g}; price = 1 + 0.75 "
            f"(B - S) / min(B, S), clamped to 0.25-1.75. Deposits a level: urban centers "
            + ", ".join(f"{p} {v:g}" for p, v in plan.uc_out.items())
            + "; banks " + ", ".join(f"{p} {v:g}" for p, v in plan.bank_in.items()) + ".", ""]
    out += [f"- {x}" for x in notes] + ([""] if notes else [])
    # world
    S = sum(plan.supply.values())
    tb0 = tb1 = td0 = td1 = 0
    for t in plan.market_of:
        b, a, db, da, _ = plan.country(t)
        tb0, tb1, td0, td1 = tb0 + b, tb1 + a, td0 + db, td1 + da
    ub = ud = 0
    for t in plan.untouched():
        b, _, db, _, _ = plan.country(t)
        ub, ud = ub + b, ud + db
    out += ["## World", "",
            "| scope | supply | demand before | demand after | supply/demand before | after | price before | after "
            "| bank levels before | after |", "|---|---|---|---|---|---|---|---|---|---|",
            f"| markets in the table ({len(plan.markets)} markets, {len(plan.market_of)} countries) | {S:,.0f} | "
            f"{td0:,.0f} | {td1:,.0f} | {ratio_txt(S, td0)} | {ratio_txt(S, td1)} | {price(td0, S)} | {price(td1, S)} "
            f"| {tb0} | {tb1} |",
            f"| countries not in the table ({len(plan.untouched())}, untouched, no supply data) | - | {ud:,.0f} | "
            f"{ud:,.0f} | - | - | - | - | {ub} | {ub} |",
            f"| history total | {S:,.0f} | {td0 + ud:,.0f} | {td1 + ud:,.0f} | - | - | - | - | {tb0 + ub} | "
            f"{tb1 + ub} |", ""]
    # markets
    out += ["## Markets", "",
            "| market | countries | supply | demand before | after | supply/demand before | after | price before | "
            "after | bank levels before | after | blocks moved | note |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    order = sorted(plan.markets, key=lambda m: (-plan.markets[m]["supply"], str(m)))
    for mk in order:
        p = plan.markets[mk]
        note = list(p["notes"])
        if p.get("refitted"):
            note.append("placed by the band search")
        if not p["fits"] and not p["single_dropped"]:
            note.append("no whole number fits the band" if not p["unplaced"] else "outside the band")
        if p["unplaced"]:
            note.append(f"{p['unplaced']:+d} levels not placed")
        if p["single_dropped"]:
            note.append(f"no bank: one level would give supply/demand under {KEEP_ONE:g}")
        out.append(f"| {mk} | {' '.join(p['tags'])} | {p['supply']:,.0f} | {p['demand0']:,.0f} | {p['demand1']:,.0f} | "
                   f"{_r(p['ratio0'])} | {_r(p['ratio1'])} | {price(p['demand0'], p['supply'])} | "
                   f"{price(p['demand1'], p['supply'])} | {p['levels0']} | {p['levels1']} | {p['moved']} | "
                   f"{'; '.join(note)} |")
    out += ["", "## Countries", "",
            "| market | tag | urban-center supply | throughput | bank levels before | after | locked levels | "
            "demand before | after |", "|---|---|---|---|---|---|---|---|---|"]
    for mk in order:
        for t in plan.markets[mk]["tags"]:
            b, a, db, da, lk = plan.country(t)
            tp = f"{plan.supply[t] / plan.nominal[t]:.3f}" if plan.nominal[t] else "-"
            out.append(f"| {mk} | {t} | {plan.supply[t]:,.0f} | {tp} | {b} | {a} | {lk} | {db:,.0f} | {da:,.0f} |")

    def section(title, items, none="none"):
        return ["", f"## {title}", ""] + ([f"- {x}" for x in items] or [none + "."])

    def locked_txt(mk):
        return ", ".join(f"{t} {plan.country(t)[4]}" for t in plan.markets[mk]["tags"] if plan.country(t)[4]) or "none"

    out += section("Markets where no whole number of levels fits the band (closest to 1.0 taken)",
                   [f"{mk}: {plan.markets[mk]['levels1']} levels, supply/demand {_r(plan.markets[mk]['ratio1'])}"
                    for mk in order if not plan.markets[mk]["fits"] and not plan.markets[mk]["unplaced"]
                    and not plan.markets[mk]["single_dropped"] and not plan.markets[mk]["notes"]])
    out += section("Markets placed by the band search (level by level by supply share ended outside the band)",
                   [f"{mk}: {plan.markets[mk]['levels1']} levels, supply/demand {_r(plan.markets[mk]['ratio1'])}"
                    for mk in order if plan.markets[mk].get("refitted")])
    out += section("Levels that could not be placed (locked blocks, the doubling cap, or no block to hold them)",
                   [f"{mk}: {plan.markets[mk]['unplaced']:+d} levels; supply/demand stays "
                    f"{_r(plan.markets[mk]['ratio1'])} (locked levels: {locked_txt(mk)})"
                    for mk in order if plan.markets[mk]["unplaced"]])
    out += section("Markets with supply and no block that can grow",
                   [f"{mk}: supply {plan.markets[mk]['supply']:,.0f}; {'; '.join(plan.markets[mk]['notes'])}"
                    for mk in order if plan.markets[mk]["notes"]])
    out += section("Markets left without a bank because one level would give supply/demand under 0.75",
                   [f"{mk}: supply {plan.markets[mk]['supply']:,.0f}" for mk in order
                    if plan.markets[mk]["single_dropped"]])
    out += section("Blocks that more than double",
                   [f"{t} {s}: {b} -> {a}" for t, s, b, a in plan.doubled()])
    out += section("New bank blocks",
                   [f"{k[1]} {k[2]}: {n} levels, {plan.new[k][2]}" for k, n in sorted(plan.new_levels.items())])
    out += section("Bank blocks removed", [f"{t} {s}: {b} -> 0" for t, s, b in plan.removed()])
    named = plan.methods_named()
    out += section(f"Methods named ({len(named)} blocks that named no banking method; a method line only, not counted "
                   "as moved; the levels shown are after the pass)",
                   [f"{t} {s}: {n} levels, {pm}" for t, s, n, pm in named])
    out += section("Locked blocks that name no banking method (left as they are, counted at the method shown)",
                   [f"{t} {s}: {n} levels, {pm}" for t, s, n, pm in plan.methods_locked()])
    out += section("States whose supply funds a bank and that may not hold a new block", sorted(set(plan.no_block)))
    out += section("Countries in a state table with no urban-center supply in the states that could take their "
                   "change (it is spread over their blocks by current levels)",
                   [", ".join(sorted(set(plan.by_levels)))] if plan.by_levels else [])
    out += section("Changes not placed (no state data): placed above by current levels as a dry estimate only, "
                   "--write is refused",
                   [f"{t}: {b} -> {a} bank levels" for t, b, a in sorted(plan.no_state_data)])
    out += section("Table rows attributed to the owner at the 1946.1.1 start (save owner -> start owner)",
                   list(start_rows))
    out += section("Rows whose measured throughput is clamped", plan.clamped)
    out += section("Rows at the default throughput", plan.defaulted)
    unt = plan.untouched()
    out += section("Countries with banks that are not in the table (left untouched)",
                   [", ".join(f"{t} {plan.country(t)[0]}" for t in unt)] if unt else [])
    nob = sorted(t for t in plan.market_of if plan.country(t)[1] == 0 and plan.supply[t] > 0)
    out += section("Countries in the table with supply and no bank after the rule",
                   [", ".join(nob)] if nob else [])
    out += section("overrides.tsv rows (blame rule; commits that last sized the changed blocks)",
                   ["`" + "\t".join(r) + "`" for r in overrides])
    out += section("Spec rows (specs/<TAG>.tsv, building_banks -> fixed, \"funding rule\")", spec_notes)
    out += ["", "## Notes", ""] + [f"- {x}" for x in plan.log]
    out += ["", f"{nchg} blocks changed, {nnew} new, {nrem} removed, {len(named)} methods named"
            f"{'' if written else ' (dry run: nothing written)'}."]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- command

def cmd_funding(args, spec_dir=None, overrides_path=None):
    """spec_dir and overrides_path default to this folder's specs/ and overrides.tsv (the tests pass their own)."""
    if args.measure:
        return cmd_measure(args)
    root = args.root
    band = tuple(float(x) for x in args.band.split(","))
    if len(band) != 2 or not 0 < band[0] <= 1 <= band[1]:
        raise SystemExit("funding: --band LOW,HIGH with LOW <= 1 <= HIGH")
    path = args.table or TABLE
    table, meta = load_table(path)
    if args.write and meta["provisional"]:
        raise SystemExit(f"funding: {os.path.basename(path)} is marked {PROVISIONAL}; --write is refused. Measure "
                         "the table from a save of this build first (funding --measure SAVE --save-rev REV).")
    files = P.parse_all_at(root, args.base) if args.base else P.parse_all(root)
    notes = [f"market membership: {meta['market_source'] or 'not recorded in the table'}"]
    if meta["urbanization"]:
        drift = urbanization_drift(meta["urbanization"], static_urbanization(files, GD.building_info(root)))
        if drift:
            txt = ", ".join(f"{t} {rec:.0f} -> {cur:.0f} ({cur / rec - 1:+.0%})" for t, rec, cur in drift)
            if not args.force:
                raise SystemExit(f"funding: static urbanization (banks left out) moved more than "
                                 f"{URBANIZATION_DRIFT:.0%} since the table's commit {meta['rev']}: {txt}. Urban "
                                 "centers follow urbanization, so the table is stale: measure it again, or pass "
                                 "--force.")
            notes.append(f"FORCED: static urbanization moved more than {URBANIZATION_DRIFT:.0%} since the table's "
                         f"commit {meta['rev']}: {txt}")
        else:
            notes.append(f"static urbanization (banks left out) of every country is within "
                         f"{URBANIZATION_DRIFT:.0%} of the table's record (commit {meta['rev']})")
    else:
        notes.append("WARNING: the table records no save commit and no static urbanization; the staleness check "
                     "did not run")
    plan = Plan(root, files, table, band, args.uc_throughput, args.bank_throughput, blame_rev=args.base)
    if args.write and plan.mode == "country":
        raise SystemExit(f"funding: {os.path.basename(path)} has rows per country (no state data): levels placed by "
                         "current levels are not repeatable, --write is refused. Measure a per-state table.")
    if args.write and plan.no_state_data:
        raise SystemExit("funding: --write is refused: no state-level supply for "
                         + ", ".join(t for t, _, _ in sorted(plan.no_state_data))
                         + ", whose growth would be placed by current levels (not repeatable). Give the table their "
                         "state rows.")
    # everything is rendered (and the spec rows read back) before the first file is written
    out = plan.render_files(every=bool(args.base))      # with --base every file is regenerated, as balance does
    nrem = len(plan.removed())
    nchg, nnew = len(plan.result) - nrem, len(plan.new_levels)
    overrides = plan.override_rows()
    updates, no_spec, added = spec_updates(plan.spec_totals(), spec_dir)
    spec_notes = [f"{len(updates)} spec files change: " + ", ".join(
        os.path.basename(p)[:-4] for p in sorted(updates))] if updates else []
    if added:
        spec_notes.append("spec had no building_banks row, one is added: " + ", ".join(added))
    if no_spec:
        spec_notes.append("no spec file (nothing to set): " + ", ".join(no_spec))
    ov_path = overrides_path or os.path.join(HERE, "overrides.tsv")
    ov_text, ov_added = overrides_text(overrides, open(ov_path, encoding="utf-8", newline="").read())
    if args.write:
        for p, data in out.items():
            with open(p, "wb") as f:
                f.write(data)
        for p, text in updates.items():
            with open(p, "w", encoding="utf-8", newline="") as f:
                f.write(text)
        if ov_added:
            with open(ov_path, "w", encoding="utf-8", newline="") as f:
                f.write(ov_text)
        plan.log.append(f"overrides.tsv: {len(ov_added)} rows appended")
    txt = render(plan, path, overrides, spec_notes, nchg, nnew, args.write, meta["provisional"], notes, nrem,
                 meta["start_owner"])
    if args.report:
        with open(args.report, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
    print(txt)
    return 0
