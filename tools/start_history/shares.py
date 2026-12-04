"""Real 1946 shares in the start history: hydro, electric-arc steel, natural gas (P1-11, econ audit 3 Dec 2026).

  python3 -m tools.start_history shares [--base REF] [--table shares_1946.tsv] [--write] [--report OUT.md]

One rule per share, applied to every country the table covers (shares_1946.tsv). Each rule changes the
composition of a country's supply, never its size:

1. Hydro. A country's hydro share of electricity (hydro + combustion) is set to its real 1946 share.
   Electricity is a local good, so the swap is made inside each state at equal electricity: hydro levels
   removed in a state become coal-fired combustion levels in the same state (the owner's combustion block
   grows, or a new one is created), and combustion levels become hydro only in states with spare hydro
   capacity on the map (the owner's own capacity: a split state region gets the owner's share by provinces,
   as the game caps it). Cuts are spread over the country's hydro blocks in proportion to their levels.
2. Gas power. The table's share of the country's thermal electricity moves from coal-fired to gas-fired
   plants: whole coal-fired blocks switch to pm_natural_gas_plant at equal electricity (levels x 130/165),
   states with discovered gas first.
3. Gas wells. Marketed gas = the table's gas/(coal + crude) energy ratio x the country's coal + crude output
   (the game's fuel units are energy-equivalent in the power plants; crude counts as crude / crude_output_scale,
   the refinery yield rule's x2.5 in tools/mining/ladders.json, ead1b6fc5, which raised crude per level, not its energy). Wells go to the country's states with
   discovered gas, in proportion to the undeveloped amount (the owner's share of a split region), and the country's coal mines lose the same
   number of units (at most half its coal), so the country's fossil energy supply is unchanged: the gas
   replaces coal in the converted plants and in heating.
4. Steel recipe carry (route and size). Every building_steelworks block at --base, locked included, is carried
   onto the tree's steel recipe at equal steel. Old steel = levels x per-level steel under the --base recipes
   (production methods, groups and buildings read from --base with git archive: 28 a level on the open hearth,
   73 with the old arc add-on); new steel per level is read from the tree's recipes (64), never hard-coded.
   Route: the blocks that ran pm_early_electric_arc_furnaces at --base are the candidates; per country they stay
   electric, largest first, while that stays nearest the table's electric-furnace share of the country's steel
   (world default ~6%, so a country with one big block can keep up to twice the share). Electric blocks get the
   base PM pm_early_electric_arc_furnaces, all others pm_early_steelmaking; arc steel is never added. Levels:
   the owner's total is round(sum of old steel / new steel per level) over its unlocked blocks; it is spread over
   those blocks by largest remainder weighted by their --base levels (the slices' sourced state shares, not the
   old output, which the legacy arc add-on inflated), at least 1 a block. Every block drops
   pm_no_electric_steelmaking (the old add-on group's opt-out).
5. Company floor (steelworks only). The company types whose `possible` holds cwp_company_scale = { BUILDING =
   building_steelworks } need N levels of it across the country, N read from the cwp_company_scale trigger
   (common/scripted_triggers/cwp_company_triggers.txt). An owner holding such a company's HQ state
   (cwp_company_hq_state; split regions included) whose steelworks total after rule 4 is 1 to N-1 has its block in
   the HQ state, else its largest unlocked block, raised to reach N. No block is created; balance keeps the floor.

Blocks under an explicit lock (locks.tsv: CCW, Indonesia, theatre armies...) are never changed by rules 1-3
and count in the country totals as they are. The one carve-out: an output-preserving recipe carry may touch a
locked block, and nothing else may. Rule 4 migrates a locked steelworks block on its own: its route is kept, its
levels become max(1, round(old steel / new steel per level)), its PMs change only by the carry, and it is
tagged `shares: recipe carry (locked block, output kept)` and listed in the report. The blame rule does not
apply: every change keeps the block's output (rule 4), the state's electricity (1, 2) or the country's fuel
energy (3), so no slice's sizing is undone.
Changes are tagged `# start_history <TAG> shares: ...`. The command reads the history at --base (required: the
commit before this rule) and writes every history file it parsed to the working tree, changed or not, so the tree
is a function of --base alone and a rerun from the same base gives the same result; run `balance` after it.
"""
from __future__ import annotations

import collections
import copy
import io
import json
import os
import re
import subprocess
import tarfile
import tempfile

from . import parse as P
from . import emit as E
from . import locks as L
from . import gamedata as GD

TABLE = os.path.join(os.path.dirname(__file__), "shares_1946.tsv")

HYDRO = "building_hydroelectric_power_plant"
COMB = "building_combustion_plant"
STEEL = "building_steelworks"
COAL = "building_coal_mine"
OIL = "building_oil_rig"
GAS = "building_natural_gas_well"
PM_COAL_PLANT = "pm_coal_fired_plant"
PM_GAS_PLANT = "pm_natural_gas_plant"
PM_EAF = "pm_early_electric_arc_furnaces"
PM_OH = "pm_early_steelmaking"
PM_NO_EAF = "pm_no_electric_steelmaking"   # the old arc add-on group's opt-out; gone from the tree's recipes
GAS_WELL_PMS = ["pm_natural_gas_pumps", "pm_tanker_trucks"]
TAG = "shares:"
LADDERS = os.path.join(os.path.dirname(__file__), "..", "mining", "ladders.json")


def crude_output_scale(path=LADDERS):
    """Crude units per pre-yield-rule crude unit: the refinery yield rule (ead1b6fc5, audit P1-3) writes every oil rig
    and platform crude output x fuel.crude_output_scale (2.5) while a refinery level still makes the same fuel, so a
    crude unit now carries 1/scale of the energy it did. Rule 3 counts crude in coal-equivalent energy units with it."""
    with open(path, encoding="utf-8") as f:
        return float(json.load(f)["fuel"].get("crude_output_scale", 1.0))


def load_table(path=TABLE):
    rows, head = {}, None
    for line in open(path, encoding="utf-8"):
        if not line.strip() or (line.startswith("#") and not line.startswith("#tag")):
            continue
        cols = line.rstrip("\n").split("\t")
        if head is None:
            head = [c.lstrip("#") for c in cols]
            continue
        rows[cols[0]] = dict(zip(head, cols))
    world = rows.pop("*")

    def get(tag, col):
        v = rows.get(tag, {}).get(col, "-")
        if v in ("-", ""):
            v = world.get(col, "-")
        return None if v in ("-", "") else float(v)
    return rows, get


class Blk:
    """A create_building block, existing (row) or new, as the rules see it."""

    def __init__(self, bf, row, state, owner, building, levels, pms, locked=False, own=None):
        self.bf, self.row, self.state, self.owner, self.building = bf, row, state, owner, building
        self.levels0 = levels
        self.levels = levels
        self.pms0 = list(pms)
        self.pms = list(pms)
        self.locked = locked
        self.own = own          # new blocks: (kind, fields) of the single ownership entry
        self.notes = []


def _locked(bf, r, blame, locks):
    commits = None
    for lk in locks:
        if not (L._match(lk["tag"], r.owner) and L._match(lk["state"], r.state) and L._match(lk["building"], r.building)):
            continue
        if lk["commit"] != "*":
            commits = commits if commits is not None else blame.row_commits(bf, r)
            if not L._has(commits, lk["commit"]):
                continue
        return True
    return False


class World:
    def __init__(self, root, base):
        self.files = P.parse_all_at(root, base) if base else P.parse_all(root)
        self.pms, self.groups, self.blds = GD.production_methods(root)
        self.recipes0 = _recipes_at(root, base) if base else (self.pms, self.groups, self.blds)
        self.regions = GD.state_regions(root)
        self.techs = GD.country_techs(root)
        self.shares = GD.state_shares(root)
        locks = L.load_locks()
        blame = L.Blame(root, base)
        self.blocks = []
        self.by = collections.defaultdict(list)          # (owner, building) -> blocks
        self.at = {}                                      # (state, owner, building) -> block
        for bf in self.files:
            for r in bf.rows:
                if r.building not in (HYDRO, COMB, STEEL, COAL, OIL, GAS) or not r.owner:
                    continue
                b = Blk(bf, r, r.state, r.owner, r.building, r.levels, r.pms,
                        locked=(not r.canonical) or _locked(bf, r, blame, locks))
                self._add(b)
        self.containers = {}
        for bf in self.files:
            for i, c in enumerate(bf.containers):
                self.containers.setdefault((c.state, c.owner), (bf, i))
        self.container_locked = lambda st, ow: not L.check_container(st, ow, locks)[0]

    def _add(self, b):
        self.blocks.append(b)
        self.by[(b.owner, b.building)].append(b)
        self.at.setdefault((b.state, b.owner, b.building), b)

    def _rec(self, base):
        return self.recipes0 if base else (self.pms, self.groups, self.blds)

    def eff(self, b, base=False, pms=None):
        """The block's PMs with each group's first PM standing in where history names none (the game's default).
        base=True reads the --base recipes (groups and buildings) instead of the tree's."""
        _, groups, blds = self._rec(base)
        pms = b.pms if pms is None else pms
        out = []
        for g in blds.get(b.building, []):
            gp = groups.get(g, [])
            sel = [p for p in pms if p in gp]
            out += sel[:1] or gp[:1]
        return out

    def out(self, b, good, base=False, pms=None):
        rec = self._rec(base)[0]
        return sum(rec.get(p, {}).get("outputs", {}).get(good, 0.0) for p in self.eff(b, base, pms))

    def inp(self, b, good, base=False):
        rec = self._rec(base)[0]
        return sum(rec.get(p, {}).get("inputs", {}).get(good, 0.0) for p in self.eff(b, base))

    def jobs(self, b, base=False):
        rec = self._rec(base)[0]
        return sum(rec.get(p, {}).get("jobs", 0.0) for p in self.eff(b, base))

    def total(self, owner, building, good, kind="out", base=False):
        f = self.out if kind == "out" else self.inp
        return sum(f(b, good, base) * b.levels for b in self.by[(owner, building)])

    def cap(self, state, owner, building):
        """The owner's map capacity for `building` in a state: a split state region gets the owner's share of the
        region's amount by provinces, rounded to the nearest level, as the game does ("can only support N")."""
        total = GD.state_cap(self.regions, state, building)
        if total is None:
            return None
        share = self.shares.get((state, owner))
        return total if share is None else int(total * share + 0.5)

    def used(self, building):
        """Counter {(state, owner): levels} of `building` over every block."""
        used = collections.Counter()
        for b in self.blocks:
            if b.building == building:
                used[(b.state, b.owner)] += b.levels
        return used

    def new_block(self, state, owner, building, pms, own=None):
        """A new block for (state, owner), or None when the pair has no region_state block or is locked."""
        if (state, owner) not in self.containers or self.container_locked(state, owner):
            return None
        bf, _ = self.containers[(state, owner)]
        b = Blk(bf, None, state, owner, building, 0, pms, own=own or ("country", {"country": f'"c:{owner}"'}))
        self._add(b)
        return b


def _recipes_at(root, ref):
    """GD.production_methods as they are at git `ref` (git archive into a temporary directory, as balance does)."""
    data = subprocess.run(["git", "-C", root, "archive", ref, "common/production_methods",
                           "common/production_method_groups", "common/buildings"],
                          capture_output=True, check=True).stdout
    with tempfile.TemporaryDirectory() as td:
        tarfile.open(fileobj=io.BytesIO(data)).extractall(td)
        return GD.production_methods(td)


def _largest_remainder(xs, total):
    fl = [int(x) for x in xs]
    left = total - sum(fl)
    for i in sorted(range(len(xs)), key=lambda i: -(xs[i] - int(xs[i])))[:max(0, left)]:
        fl[i] += 1
    return fl


def rule_hydro(w, tag, share, log):
    hyd = w.by[(tag, HYDRO)]
    comb = w.by[(tag, COMB)]
    eh = sum(w.out(b, "electricity") * b.levels for b in hyd)
    ec = sum(w.out(b, "electricity") * b.levels for b in comb)
    if eh + ec <= 0:
        return
    delta = share * (eh + ec) - eh
    if delta < 0:
        cand = [b for b in hyd if not b.locked and b.levels > 0]
        cand = [b for b in cand if not (w.at.get((b.state, tag, COMB)) and w.at[(b.state, tag, COMB)].locked)]
        euh = sum(w.out(b, "electricity") * b.levels for b in cand)
        if euh <= 0:
            log.append(f"{tag}: hydro share {eh / (eh + ec):.2f} above {share:.2f}, no hydro block can give way")
            return
        k = min(1.0, -delta / euh)
        avg = euh / sum(b.levels for b in cand)
        n = int(round(min(-delta, euh) / avg))
        # largest remainder; among equal remainders the cut falls where the map's hydro potential is smallest
        xs = [b.levels * k for b in cand]
        fl = [int(x) for x in xs]
        order = sorted(range(len(cand)), key=lambda i: (-(round(xs[i] - fl[i], 6)),
                                                        w.cap(cand[i].state, tag, HYDRO) or 0))
        for i in order[:max(0, n - sum(fl))]:
            fl[i] += 1
        cut = fl
        for b, c in zip(cand, cut):
            c = min(c, b.levels)
            if c <= 0:
                continue
            el = c * w.out(b, "electricity")
            cb = w.at.get((b.state, tag, COMB))
            if cb is None:
                cb = w.new_block(b.state, tag, COMB, [PM_COAL_PLANT])
                if cb is None:
                    log.append(f"{tag} {b.state}: no region_state block for a combustion plant, hydro kept")
                    continue
            add = max(1, int(round(el / w.out(cb, "electricity"))))
            b.levels -= c
            cb.levels += add
            b.notes.append(f"hydro to {share:.2f} of power: -{c}")
            cb.notes.append(f"hydro to {share:.2f} of power: +{add} in place of {c} hydro")
    elif delta > 0:
        cap_used = w.used(HYDRO)
        default_pm = collections.Counter(p for b in hyd for p in b.pms for _ in range(b.levels)).most_common(1)
        default_pm = default_pm[0][0] if default_pm else "pm_hydroelectric_dam"
        conv = []
        for cb in comb:
            if cb.locked or cb.levels <= 0:
                continue
            cap = w.cap(cb.state, tag, HYDRO) or 0
            spare = cap - cap_used[(cb.state, tag)]
            hb = w.at.get((cb.state, tag, HYDRO))
            if spare <= 0 or (hb is not None and hb.locked):
                continue
            hout = w.out(hb, "electricity") if hb else w.pms[default_pm]["outputs"]["electricity"]
            conv.append((cb, hb, spare, hout, min(w.out(cb, "electricity") * cb.levels, spare * hout)))
        tot = sum(c[4] for c in conv)
        if tot <= 0:
            log.append(f"{tag}: hydro share {eh / (eh + ec):.2f} below {share:.2f}: no state has both combustion and spare "
                       f"hydro capacity (the swap stays inside a state; electricity is local)")
            return
        f = min(1.0, delta / tot)
        for cb, hb, spare, hout, el in conv:
            add = min(spare, int(round(el * f / hout)))
            if add <= 0:
                continue
            cout = w.out(cb, "electricity")
            rem = min(cb.levels, int(round(add * hout / cout)))
            if hb is None:
                hb = w.new_block(cb.state, tag, HYDRO, [default_pm])
                if hb is None:
                    continue
            hb.levels += add
            cap_used[(cb.state, tag)] += add
            cb.levels -= rem
            hb.notes.append(f"hydro to {share:.2f} of power: +{add} in place of {rem} combustion")
            cb.notes.append(f"hydro to {share:.2f} of power: -{rem}")
        if delta > tot * 1.05:
            log.append(f"{tag}: hydro reached {(eh + tot) / (eh + ec):.2f} of {share:.2f}: spare hydro capacity in states "
                       f"with combustion runs out (the swap stays inside a state)")


def rule_gas_power(w, tag, share, log):
    if share <= 0:
        return
    if "gas_turbine_power_plant" not in w.techs.get(tag, set()):
        log.append(f"{tag}: no gas_turbine_power_plant, no gas plants")
        return
    comb = w.by[(tag, COMB)]
    thermal = sum(w.out(b, "electricity") * b.levels for b in comb)
    target = share * thermal
    gas_states = {s: d["resource"].get(GAS, 0) for s, d in w.regions.items()}
    cand = [b for b in comb if not b.locked and b.levels > 0 and w.eff(b) == [PM_COAL_PLANT]]
    cand.sort(key=lambda b: (-gas_states.get(b.state, 0), -b.levels))
    acc = 0.0
    for b in cand:
        el = w.out(b, "electricity") * b.levels
        if acc >= target or acc + el > target + el / 2:
            continue
        g_out = w.pms[PM_GAS_PLANT]["outputs"]["electricity"]
        new = max(1, int(round(el / g_out)))
        b.notes.append(f"gas {share:.2f} of thermal power: coal {b.levels} -> gas {new}")
        b.pms = [PM_GAS_PLANT]
        b.levels = new
        acc += el
    if acc < 0.5 * target:
        log.append(f"{tag}: gas power {acc:.0f} of target {target:.0f}")


def rule_gas_wells(w, tag, ratio, log):
    if ratio <= 0:
        return
    t = w.techs.get(tag, set())
    if "mechanized_oil_and_gas_extraction" not in t or "automobiles" not in t:
        log.append(f"{tag}: lacks mechanized_oil_and_gas_extraction or automobiles, no gas wells")
        return
    # coal + crude in coal-equivalent energy units: crude / crude_output_scale (the yield rule's x2.5, ead1b6fc5)
    pool = w.total(tag, COAL, "coal") + w.total(tag, OIL, "oil") / crude_output_scale()
    per = sum(w.pms[p]["outputs"].get("natural_gas", 0) for p in GAS_WELL_PMS)
    want = int(round(ratio * pool / per))
    if want <= 0:
        return
    used = w.used(GAS)
    states = sorted({b.state for b in w.blocks if b.owner == tag} | {s for (s, o) in w.containers if o == tag})
    spare = {s: (w.cap(s, tag, GAS) or 0) - used[(s, tag)] for s in states}
    spare = {s: v for s, v in spare.items() if v > 0 and not w.container_locked(s, tag)}
    if not spare:
        log.append(f"{tag}: gas {want} levels wanted, no discovered gas in its states")
        return
    want_c = min(want, sum(spare.values()))
    ss = sorted(spare)
    alloc = _largest_remainder([want_c * spare[s] / sum(spare.values()) for s in ss], want_c)
    got = 0
    for s, n in zip(ss, alloc):
        n = min(n, spare[s])
        if n <= 0:
            continue
        gb = w.at.get((s, tag, GAS))
        if gb is None:
            tmpl = None
            for bt in (OIL, COAL):
                ob = w.at.get((s, tag, bt))
                if ob is not None and ob.row is not None and ob.row.ownership:
                    o = ob.row.ownership[0]
                    if o["kind"] in ("country", "building"):
                        tmpl = (o["kind"], {k: v for k, v in o["fields"].items() if k != "levels"})
                    break
            gb = w.new_block(s, tag, GAS, list(GAS_WELL_PMS), own=tmpl)
            if gb is None:
                continue
        if gb.locked:
            continue
        gb.levels += n
        gb.notes.append(f"1946 gas {ratio:g} of coal+crude energy: +{n}")
        got += n
    if want > want_c:
        log.append(f"{tag}: gas wells capped by discovered gas, {want_c} of {want} levels")
    # coal mines give up the same energy (1 gas unit = 1 coal unit), at most half the coal
    gas_units = got * per
    coal = [b for b in w.by[(tag, COAL)] if not b.locked and b.levels > 0]
    cu = sum(w.out(b, "coal") * b.levels for b in coal)
    if cu <= 0:
        log.append(f"{tag}: no unlocked coal to give way to gas")
        return
    cut = min(gas_units, 0.5 * cu)
    k = cut / cu
    n = int(round(sum(b.levels for b in coal) * k))
    done = 0.0
    for b, c in zip(coal, _largest_remainder([b.levels * k for b in coal], n)):
        c = min(c, b.levels - 1) if b.levels > 1 else 0
        if c > 0:
            b.levels -= c
            done += c * w.out(b, "coal")
            b.notes.append(f"coal gives way to 1946 gas: -{c}")
    if done < 0.8 * cut:
        log.append(f"{tag}: coal cut {done:.0f} of {cut:.0f} (one-level mines are kept)")
    if cut < gas_units:
        log.append(f"{tag}: coal cut capped at half the coal ({cut:.0f} of {gas_units:.0f})")


def _route_pms(w, b, route):
    """b.pms carried onto the tree's recipe: the base-group PM set to `route` (in place of the first base-group PM
    the block lists, else first), every other base-group PM and pm_no_electric_steelmaking dropped."""
    base_group = set(w.groups.get(w.blds[STEEL][0], [])) | {PM_EAF, PM_OH}
    out, placed = [], False
    for p in b.pms:
        if p == PM_NO_EAF:
            continue
        if p in base_group:
            if not placed:
                out.append(route)
                placed = True
            continue
        out.append(p)
    return out if placed else [route] + out


def rule_steel_carry(w, tag, share, log, carry):
    """Rule 4: every steelworks block of `tag` onto the tree's recipe at equal steel (see the module docstring)."""
    steel = [b for b in w.by[(tag, STEEL)] if b.levels > 0]
    if not steel:
        return
    old = {id(b): w.out(b, "steel", base=True) * b.levels for b in steel}
    was_eaf = {id(b): PM_EAF in w.eff(b, base=True) for b in steel}
    s_tot = sum(old.values())
    # route: unlocked arc blocks stay electric, largest first, while that stays nearest the share
    budget = share * s_tot - sum(old[id(b)] for b in steel if b.locked and was_eaf[id(b)])
    electric = {id(b) for b in steel if b.locked and was_eaf[id(b)]}
    kept = 0.0
    for b in sorted([b for b in steel if not b.locked and was_eaf[id(b)]], key=lambda b: (-old[id(b)], b.state)):
        e = old[id(b)]
        if kept + e <= budget + e / 2 and kept < budget:
            kept += e
            electric.add(id(b))
    for b in steel:
        b.pms = _route_pms(w, b, PM_EAF if id(b) in electric else PM_OH)
    per = {id(b): w.out(b, "steel") for b in steel}
    for b in steel:
        if per[id(b)] <= 0:
            raise SystemExit(f"shares: {tag} {b.state} steelworks makes no steel on the tree's recipe ({b.pms})")
    # levels: locked blocks one by one, unlocked blocks per owner by largest remainder (at least 1 a block)
    # the owner's total keeps its old steel; it is spread over the blocks by their --base levels (the slices'
    # sourced state shares), not by their old output, which the legacy arc add-on inflated 2.6x on some blocks
    unl = [b for b in steel if not b.locked]
    total = int(round(sum(old[id(b)] / per[id(b)] for b in unl)))
    lv0 = sum(b.levels0 for b in unl)
    q = [total * b.levels0 / lv0 for b in unl] if lv0 else []
    floored = set()
    for b, n in zip(unl, _largest_remainder(q, total)):
        if n < 1:
            floored.add(id(b))
        b.levels = max(1, n)
        b.notes.append("steel recipe carry")
    for b in steel:
        if b.locked:
            n = int(round(old[id(b)] / per[id(b)]))
            if n < 1:
                floored.add(id(b))
            b.levels = max(1, n)
            b.notes.append("recipe carry (locked block, output kept)")
    for b in steel:
        carry.append((tag, b, b.levels0, old[id(b)], b.levels * per[id(b)], was_eaf[id(b)], id(b) in electric,
                      id(b) in floored))


COMPANY_TYPES = os.path.join("common", "company_types")
COMPANY_TRIGGERS = os.path.join("common", "scripted_triggers", "cwp_company_triggers.txt")


def _strip_comments(txt):
    return "\n".join(line.split("#", 1)[0] for line in txt.splitlines())


def _block_after(txt, pos):
    """The text inside the braces that open at or after `pos` (balanced), and the offset past the close."""
    i = txt.index("{", pos) + 1
    start, depth = i, 1
    while depth:
        depth += (txt[i] == "{") - (txt[i] == "}")
        i += 1
    return txt[start:i - 1], i


def company_scale_floor(root):
    """N in the cwp_company_scale scripted trigger (`value >= N`): the country-total levels a scale-gated
    company needs (vanilla's COMPANY_MINIMUM_LEVELS_PER_HQ). Read from the tree, never hard-coded."""
    txt = _strip_comments(open(os.path.join(root, COMPANY_TRIGGERS), encoding="utf-8-sig").read())
    m = re.search(r"^cwp_company_scale\s*=\s*\{", txt, re.M)
    if not m:
        raise SystemExit(f"shares: no cwp_company_scale trigger in {COMPANY_TRIGGERS}")
    body, _ = _block_after(txt, m.start())
    v = re.search(r"value\s*>=\s*(\d+)", body)
    if not v:
        raise SystemExit("shares: cwp_company_scale has no `value >= N`")
    return int(v.group(1))


def company_scale_gates(root):
    """[(company type, building, [HQ states])] for every company type whose `possible` block holds
    cwp_company_scale = { BUILDING = X } (HQ states from cwp_company_hq_state = { STATE = S })."""
    out = []
    d = os.path.join(root, COMPANY_TYPES)
    for name in sorted(os.listdir(d)):
        if not name.endswith(".txt"):
            continue
        txt = _strip_comments(open(os.path.join(d, name), encoding="utf-8-sig").read())
        for m in re.finditer(r"^(\w+)\s*=\s*\{", txt, re.M):
            body, _ = _block_after(txt, m.start())
            pm = re.search(r"\bpossible\s*=\s*\{", body)
            if not pm:
                continue
            poss, _ = _block_after(body, pm.start())
            hq = re.findall(r"cwp_company_hq_state\s*=\s*\{\s*STATE\s*=\s*(\w+)", poss)
            for bld in re.findall(r"cwp_company_scale\s*=\s*\{\s*BUILDING\s*=\s*(\w+)", poss):
                out.append((m.group(1), bld, hq))
    return out


def company_floor_owners(root, files, building):
    """{owner: [(company, HQ state)]}: the countries that hold a region_state block in the HQ state of a company
    gated on `building` by cwp_company_scale (split regions included)."""
    owners = collections.defaultdict(list)
    states = collections.defaultdict(set)
    for bf in files:
        for c in bf.containers:
            if c.owner:
                states[c.state].add(c.owner)
    for comp, bld, hqs in company_scale_gates(root):
        if bld != building:
            continue
        for st in hqs:
            for o in sorted(states.get(st, ())):
                owners[o].append((comp, st))
    return owners


def floor_target(blocks, hq_states):
    """The block a company floor raises: the owner's unlocked block in a company HQ state, else its largest
    unlocked block (ties by state name); None when every block is locked. `blocks` carry .state/.levels/.locked."""
    free = [b for b in blocks if not b.locked and b.levels > 0]
    hq = sorted([b for b in free if b.state in hq_states], key=lambda b: (-b.levels, b.state))
    if hq:
        return hq[0]
    return min(free, key=lambda b: (-b.levels, b.state)) if free else None


def rule_company_floor(w, root, log, lifts, building=STEEL):
    """Rule 5 (company floor, steelworks only): an owner whose country total of `building` after rule 4 is between
    1 and N-1, where N is cwp_company_scale's floor and the owner holds the HQ state of a company gated on it, has
    its HQ-state block (else its largest block) raised to reach N. No block is ever created."""
    n = company_scale_floor(root)
    for owner, comps in sorted(company_floor_owners(root, w.files, building).items()):
        blocks = [b for b in w.by[(owner, building)] if b.levels > 0]
        tot = sum(b.levels for b in blocks)
        if not 1 <= tot <= n - 1:
            continue
        names = sorted({c for c, _ in comps})
        b = floor_target(blocks, {s for _, s in comps})
        if b is None:
            log.append(f"{owner}: {building} {tot} < company floor {n} ({', '.join(names)}), every block locked; not lifted")
            continue
        lv = b.levels
        b.levels += n - tot
        b.notes.append(f"company floor ({', '.join(names)}: country total {n})")
        lifts.append((owner, b.state, lv, b.levels, tot, n, names))
        log.append(f"{owner}: company floor for {', '.join(names)}: {b.state} {lv} -> {b.levels} ({building} {tot} -> {n})")


def measures(w, tags, base=False):
    """Per-country measures; base=True reads the blocks' recipes at --base (the 'before' column)."""
    rec = w._rec(base)[0]
    m = {}
    for tag in tags:
        eh = w.total(tag, HYDRO, "electricity", base=base)
        ec = w.total(tag, COMB, "electricity", base=base)
        st = w.total(tag, STEEL, "steel", base=base)
        eaf = sum(rec[PM_EAF]["outputs"]["steel"] * b.levels for b in w.by[(tag, STEEL)] if PM_EAF in w.eff(b, base))
        m[tag] = {"hydro_el": eh, "comb_el": ec, "steel": st, "eaf_steel": eaf,
                  "gas": w.total(tag, GAS, "natural_gas", base=base),
                  "gas_el": sum(w.out(b, "electricity", base) * b.levels for b in w.by[(tag, COMB)] if PM_GAS_PLANT in b.pms),
                  "coal": w.total(tag, COAL, "coal", base=base), "steel_levels": sum(b.levels for b in w.by[(tag, STEEL)]),
                  "steel_jobs": sum(w.jobs(b, base) * b.levels for b in w.by[(tag, STEEL)]),
                  "coal_dem": sum(w.inp(b, "coal", base) * b.levels for b in w.blocks if b.owner == tag),
                  "iron_dem": sum(w.inp(b, "iron", base) * b.levels for b in w.blocks if b.owner == tag),
                  "el_dem_steel": sum(w.inp(b, "electricity", base) * b.levels for b in w.by[(tag, STEEL)])}
    return m


def _spec(b):
    prior = (b.row.tagged or "").strip() if b.row is not None else ""
    spec = f"{TAG} " + "; ".join(b.notes)
    if prior.startswith(P.TAG_COMMENT):
        prior = prior[len(P.TAG_COMMENT):].strip()
        if prior.startswith(b.owner + " "):
            prior = prior[len(b.owner) + 1:]
        prior = prior.split(f"; {TAG} ")[0]
        if prior.startswith(TAG):
            prior = ""
        if prior:
            spec = f"{prior}; {spec}"
    return spec


def cmd_shares(args):
    rows, get = load_table(args.table or TABLE)
    if not args.base:
        raise SystemExit("shares: --base REF is required (the history before this rule; the rules add gas and "
                         "swap power on top of what is there, so a rerun must start from the same base)")
    w = World(args.root, args.base)
    tags = sorted({b.owner for b in w.blocks})
    before = measures(w, tags, base=True)
    log = []
    for tag in tags:
        h = get(tag, "hydro") if tag in rows else None
        if h is not None:
            rule_hydro(w, tag, h, log)
    for tag in tags:
        if tag in rows:
            rule_gas_power(w, tag, get(tag, "gas_power") or 0, log)
            rule_gas_wells(w, tag, get(tag, "gas") or 0, log)
    carry = []
    for tag in tags:
        rule_steel_carry(w, tag, get(tag, "eaf"), log, carry)
    lifts = []
    rule_company_floor(w, args.root, log, lifts)
    after = measures(w, tags)

    changes, inserts = collections.defaultdict(dict), collections.defaultdict(lambda: collections.defaultdict(list))
    nchg = nnew = 0
    for b in w.blocks:
        if b.row is not None:
            if b.levels == b.levels0 and b.pms == b.pms0:
                continue
            if b.levels <= 0:
                node = None
            else:
                node = E.scale_ownership(b.row, b.levels) if b.levels != b.levels0 else copy.deepcopy(b.row.node)
                if b.pms != b.pms0:
                    E.set_pms(node, b.pms)
            changes[b.bf.name][b.row.id] = (node, b.owner, _spec(b))
            nchg += 1
        elif b.levels > 0:
            kind, fields = b.own
            fields = dict(fields)
            fields["levels"] = str(b.levels)
            node = E.new_block(b.building, [(kind, fields)], b.pms)
            _, ci = w.containers[(b.state, b.owner)]
            inserts[b.bf.name][ci].append((node, b.owner, _spec(b)))
            nnew += 1
    # every file parsed at --base is written, changed or not, so the tree is a function of --base alone (a file
    # left over from an earlier run cannot survive)
    for bf in w.files:
        data = E.emit_file(bf, changes.get(bf.name, {}), inserts.get(bf.name, {}))
        if args.write:
            open(bf.path, "wb").write(data)
    report = render(before, after, log, nchg, nnew, carry_report(carry, before, after, get, lifts))
    if args.report:
        open(args.report, "w", encoding="utf-8").write(report)
    print(report)
    print(f"{nchg} blocks changed, {nnew} new{'' if args.write else ' (dry run)'}")
    return 0


def carry_report(carry, before, after, get, lifts=()):
    """Rule 4's section: per-country steelworks before/after, locked blocks, floor lifts, arc shares below the table."""
    out = ["## Steel recipe carry (rule 4)", "",
           "| tag | levels | jobs | steel | arc share (table) |", "|---|---|---|---|---|"]
    tags = sorted({c[0] for c in carry}, key=lambda t: (-before[t]["steel"], t))
    below = []
    for t in tags:
        a, b = before[t], after[t]
        sh = b["eaf_steel"] / b["steel"] if b["steel"] else 0.0
        tb = get(t, "eaf") or 0.0
        out.append(f"| {t} | {a['steel_levels']:.0f} -> {b['steel_levels']:.0f} | {a['steel_jobs']:.0f} -> "
                   f"{b['steel_jobs']:.0f} | {a['steel']:.0f} -> {b['steel']:.0f} | "
                   f"{a['eaf_steel'] / a['steel'] if a['steel'] else 0:.2f} -> {sh:.2f} ({tb:.2f}) |")
        had = any(c[5] for c in carry if c[0] == t)
        if had and sh < tb - 1e-9:
            below.append(f"{t} {sh:.2f} of {tb:.2f}")
    out += ["", "**Locked blocks** (recipe carry, route kept, levels max(1, round(old / new))):", "",
            "| tag | state | levels | steel | route |", "|---|---|---|---|---|"]
    for t, b, lv0, s0, s1, e0, e1, fl in sorted(carry, key=lambda c: (c[0], c[1].state)):
        if b.locked:
            out.append(f"| {t} | {b.state} | {lv0} -> {b.levels} | {s0:.0f} -> {s1:.0f} ({s1 / s0 - 1:+.0%}) | "
                       f"{'arc' if e1 else 'open hearth'} |")
    lifted = [c for c in carry if c[7]]
    out += ["", f"**Blocks the 1-level floor lifts** (their share of the owner's total rounds to 0; {len(lifted)}):", ""]
    out += [f"- {t} {b.state}: {lv0} -> {b.levels} levels, steel {s0:.0f} -> {s1:.0f}"
            f"{' (locked)' if b.locked else ''}" for t, b, lv0, s0, s1, e0, e1, fl in sorted(lifted, key=lambda c: (c[0], c[1].state))]
    rel = [c for c in carry if c[4] > 1.5 * c[3]]
    out += ["", f"Blocks above 1.5x their old steel (the floor, the 64 a level rounding, or the base-level weights moving "
            f"steel off old arc add-on blocks): {len(rel)}."]
    out += ["", "**Countries below the table's arc share** (blocks are whole): " + (", ".join(below) or "none") + "."]
    out += ["", f"**Company floor (rule 5, steelworks)** ({len(lifts)}):", ""]
    out += [f"- {o} {st}: {a} -> {b} levels (country {t} -> {n}; {', '.join(c)})"
            for o, st, a, b, t, n, c in lifts] or ["- none"]
    return out


def render(before, after, log, nchg, nnew, extra=()):
    def share(a, b):
        return a / b if b else 0.0

    W0, W1 = collections.Counter(), collections.Counter()
    for t in before:
        W0.update(before[t])
        W1.update(after[t])
    out = ["# start_history shares: real 1946 hydro, arc-steel and gas shares", "",
           "## World", "",
           "| measure | before | after |", "|---|---|---|",
           f"| hydro share of electricity | {share(W0['hydro_el'], W0['hydro_el'] + W0['comb_el']):.3f} | {share(W1['hydro_el'], W1['hydro_el'] + W1['comb_el']):.3f} |",
           f"| electricity (hydro + combustion) | {W0['hydro_el'] + W0['comb_el']:.0f} | {W1['hydro_el'] + W1['comb_el']:.0f} |",
           f"| arc share of steel | {share(W0['eaf_steel'], W0['steel']):.3f} | {share(W1['eaf_steel'], W1['steel']):.3f} |",
           f"| steel | {W0['steel']:.0f} | {W1['steel']:.0f} |",
           f"| steelworks levels | {W0['steel_levels']:.0f} | {W1['steel_levels']:.0f} |",
           f"| steelworks jobs | {W0['steel_jobs']:.0f} | {W1['steel_jobs']:.0f} |",
           f"| natural gas | {W0['gas']:.0f} | {W1['gas']:.0f} |",
           f"| gas-fired electricity | {W0['gas_el']:.0f} | {W1['gas_el']:.0f} |",
           f"| coal supply | {W0['coal']:.0f} | {W1['coal']:.0f} |",
           f"| coal demand (these buildings' recipes, all buildings) | {W0['coal_dem']:.0f} | {W1['coal_dem']:.0f} |",
           f"| iron demand (all buildings) | {W0['iron_dem']:.0f} | {W1['iron_dem']:.0f} |",
           f"| steelworks electricity demand | {W0['el_dem_steel']:.0f} | {W1['el_dem_steel']:.0f} |",
           "", "## Countries that changed", "",
           "| tag | hydro share | power | arc share | steel | steel levels | gas | gas power | coal | coal demand | iron demand |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for t in sorted(before, key=lambda t: -(before[t]["hydro_el"] + before[t]["comb_el"])):
        a, b = before[t], after[t]
        if all(abs(a[k] - b[k]) < 1e-6 for k in a):
            continue
        out.append(f"| {t} | {share(a['hydro_el'], a['hydro_el'] + a['comb_el']):.2f} -> "
                   f"{share(b['hydro_el'], b['hydro_el'] + b['comb_el']):.2f} | {a['hydro_el'] + a['comb_el']:.0f} -> "
                   f"{b['hydro_el'] + b['comb_el']:.0f} | {share(a['eaf_steel'], a['steel']):.2f} -> {share(b['eaf_steel'], b['steel']):.2f} | "
                   f"{a['steel']:.0f} -> {b['steel']:.0f} | {a['steel_levels']:.0f} -> {b['steel_levels']:.0f} | "
                   f"{b['gas']:.0f} | {b['gas_el']:.0f} | {a['coal']:.0f} -> {b['coal']:.0f} | "
                   f"{a['coal_dem']:.0f} -> {b['coal_dem']:.0f} | {a['iron_dem']:.0f} -> {b['iron_dem']:.0f} |")
    out += [""] + list(extra)
    out += ["", "## Notes", ""] + [f"- {x}" for x in log] + ["", f"{nchg} blocks changed, {nnew} new blocks."]
    return "\n".join(out) + "\n"
