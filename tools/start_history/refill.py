"""State refill: urban-center jobs back as industry (deposits float; docs/agents/areas/start-situation.md).

  python3 -m tools.start_history refill --measure --save SAVE --save-rev REV --control CTL --control-rev CREV
         [--table TSV] [--provisional] [--force]
  python3 -m tools.start_history refill [--table TSV] [--state-cap 0.25] [--block-cap 0.5] [--cap-scale 4]
         [--band 0.9,1.1]
         [--majors T,T,..] [--write] [--report OUT.md] [--json OUT.json]

The deposits recipes cut urban-center jobs to 0.08 of the control's. Most states absorb the workers on their farms;
some cannot. This pass gives those states the lost jobs back as levels of the industry they already have.

1. Shortfall per state and start owner (the table, written by --measure):
   - static = max(0, uc_lost - farm_room), both from the control save CTL. uc_lost = the control's urban-center
     employment x (1 - jobs a level at REV / jobs a level at CREV), per building and its methods. farm_room =
     subsistence levels x war_damaged.SUBS_PLACES - employed, as model.state_labour reads them.
   - save = max(0, u_save - wf_save x rate_ctl) + filled_rev + refilled_rev: the unemployed in SAVE above the control's
     rate in the same state, plus the jobs that the market fill already put into REV's history (so a save of a filled
     tree gives the same gross figure). It is 0 under max(10k, 1% of wf_save). refilled_rev is always 0: the table is
     measured once, from a save of the tree WITHOUT refill levels (the pre-refill merged head), and --measure refuses
     a save whose history carries refill levels. Re-measuring on a save of the refilled tree is not a fixed point.
   - need = min(static, save): neither source alone can create a gap. target = max(0, need - filled), where filled
     is the market fill's jobs in the tree (step 2).
2. Market fill: the last `balance: market fill +N` note of each block x the block's jobs a level, per state and
   owner. A row the fill restored to its --base level carries no note (0, as the static measure also says); a row
   cut and then filled past its base counts its full +N. The report adds a static cross-check: jobs in the tree
   against REV's history, per state.
3. Blocks that may grow: the owner's existing canonical blocks under bg_manufacturing or bg_urban_facilities.
   Never: government-funded, subsistence, construction, urban-center, owner (bg_owner_buildings), company
   (building_company_*) and bank types; any type with deposits in any method's inputs or outputs; blocks whose main
   good is in the military category; blocks whose (spec tag, building) an `absorb` spec row sizes. Blocks under a
   `lock` or a `floor` row of locks.tsv, non-canonical blocks and state/owner pairs that locks.check_container
   closes are not touched (no blame rule; the floor row is not trusted because a floor row ahead of a tag lock would
   shadow it in locks.check). No new building type is added to a state.
   A block with a refill note that is no longer eligible (an absorb row, an excluded type, base 0) or is now locked
   is stranded: the report lists it; --write takes its refill levels off and drops the note unless it is locked (then
   it is reported only, and the world prediction counts its levels).
4. Allocation, one level at a time, states in order of target (largest first), then tag and state. Each step adds
   one level to the block with the largest t_i - a_i, t_i = target x E_i w_i / sum E_j w_j (E: base employment,
   levels x jobs a level; a: jobs added), w = clamp((band top - r) / (band top - band bottom), 0, 1), r the
   supply/demand of the block's main good: in its market (the table's per-market block from SAVE), per state for
   local goods, and for goods in balance's scope the larger of the market's and balance's predicted world ratio.
   r is recomputed after each level; the inputs of added levels count as demand in r. Hard limits: in a market (a
   state for local goods) added output at most max(0, band top x demand - supply) on the measured demand (added inputs
   do not add room); worldwide, for goods in balance's scope, added output at most the world room (band top x demand
   - supply, predicted with balance.solve's formula: save output x static supply now / static supply at REV). Ties:
   building, then file, then line.
5. Caps and rounding: a level only while the remaining target is at least half its jobs; a block grows by at most
   --block-cap of its base levels (at least 1); a state by at most --state-cap of its eligible employment.
   Need-scaled caps (--cap-scale, default 4; 1 = fixed caps): where a state's remaining target is more than
   --state-cap of its eligible employment, the state cap rises to the target (at most --cap-scale x --state-cap)
   and every block cap in that state to --cap-scale x --block-cap, so blocks with market room take the share of
   blocks without; room and the state cap still bound the state. What is left is not moved to other states; it is reported by state and country with its reasons (cap, lock, w = 0,
   room, rounding, no block). When the last step finds no block to grow, the reason joins the first stop of each
   free block, each block checked in the order w = 0, cap, room, rounding (e.g. "cap + w = 0"). The refill levels a
   locked stranded block keeps count as already added: against its state's target and state cap, in its market and
   in the world room.
6. Rerun: a note reads `refill +n from b`, and a block's base is b. The pass refuses to run when levels - n != b (a
   balance rerun without --base, or a hand edit, re-sized a refilled block) or when a refill note lacks `from b` (an
   old format), unless the block is locked: then it is reported as stranded and left as it is. No note is written
   for +0, and an earlier note is dropped then, so no note pins a base. So the pass is idempotent and can lower its
   own levels. Rerunning on its own output changes nothing.

Banks and every type that touches deposits are excluded, so bank rows and static deposits supply and demand do not
change. Refilled levels add urbanization (20 a level for the industrial groups), so the game places more urban
centers and deposits supply rises: the report shows urbanization drift by country against the funding table and
the predicted urban-center supply by market. It never refuses on it: `funding --measure` on a save of the refilled
tree, then `funding --write`, follow (docs/agents/areas/start-situation.md, "Bank funding").

--write rewrites the history through emit.py (`# start_history <TAG> ...; refill +n from b (state need Xk, market
fill Yk)`, ownership by emit.scale_ownership), sets the spec row of each (spec tag, building) it changed (class `fixed`,
the new total, the explicit distribution over all the tag's states, "; refill rule" after the reason; HND's blocks in
the PAK states go to PAK), and appends one overrides.tsv row per (building, commit) it re-sized, slice REFILL. Every
file is rendered and every spec row read back before the first write. --write is refused while the table is marked
PROVISIONAL. The write mode reads only the table and the tree (and REV's history for the report's cross-check).

--measure reads SAVE (a debug-mode save of REV, plain or .zst) and CTL (the control, of CREV) and writes the table:
both saves with dates and full revisions, the per-market (and per-state, for local goods) goods block from SAVE,
the world goods figures balance's prediction needs, and one row per state and start owner (funding.start_tag). It
refuses when the owners' absolute differences between the save's eligible levels and REV's history, summed over
owners, exceed 15% of the history's total, and likewise the control against CREV's history (--force overrides both;
the check is an aggregate, not per owner). It also refuses a --save-rev or --control-rev that is not a commit, an
urban-center method of the control save that is missing at REV or CREV (its jobs would read 0 and count a full
loss), and a history at REV with refill levels.
"""
from __future__ import annotations

import collections
import copy
import glob
import json
import math
import os
import re
import subprocess
import tarfile

from . import parse as P
from . import emit as E
from . import locks as L
from . import gamedata as GD
from . import balance as B
from . import funding as F
from .shares import _locked
from .war_damaged import SUBS_PLACES

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, "refill_1946.tsv")
GOOD = "deposits"
TOP_GROUPS = ("bg_manufacturing", "bg_urban_facilities")
OWNER_GROUP = "bg_owner_buildings"
NEVER = {F.UC, F.BANKS, "building_construction_sector"}
COMPANY_PREFIX = "building_company_"
MILITARY = "military"
STATE_CAP = 0.25
BLOCK_CAP = 0.5
CAP_SCALE = 4.0           # need-scaled caps (the CLI default): state cap up to the target, at most x4; block caps x4
HALF = 0.5                # a level is added only while the remaining target is at least this share of its jobs
SAVE_MIN = 10000          # the save term counts only from max(SAVE_MIN, SAVE_MIN_SHARE x wf_save)
SAVE_MIN_SHARE = 0.01
LEVEL_DIFF = 0.15         # --measure refuses when the save's eligible levels are further from REV's history
PROVISIONAL = "PROVISIONAL"
SLICE = "REFILL"
REASON = "refill rule"
SOURCE = "tools/start_history/refill.py"
FILL_RE = re.compile(r"balance: market fill \+(\d+)")
REFILL_RE = re.compile(r"\brefill \+(\d+) from (\d+)")
REFILL_NOTE_RE = re.compile(r"\brefill \+\d+ from \d+(?: \(state need [^)]*\))?")   # a whole note, to drop it
ANY_REFILL_RE = re.compile(r"\brefill \+(\d+)")   # any refill note, whatever its format
COLS = ["state", "tag", "market", "uc_lost", "farm_room", "u_save", "wf_save", "rate_ctl", "filled_rev",
        "refilled_rev"]


# ---------------------------------------------------------------- recipes and eligibility

def group_parents(root):
    """{building group: parent group or None} from common/building_groups."""
    out = {}
    for p in sorted(glob.glob(os.path.join(root, "common/building_groups/*.txt"))):
        for n in P.parse_tree(open(p, encoding="utf-8-sig").read()):
            if n.kind == "block":
                out[n.key] = next((P.unq(c.value) for c in n.value if c.key == "parent_group" and c.kind == "scalar"),
                                  None)
    return out


class Recipes:
    """Production methods, building groups and goods of one tree."""

    def __init__(self, root):
        self.pms, self.groups, self.blds = GD.production_methods(root)
        self.info = GD.building_info(root)
        self.parents = group_parents(root)
        self.goods = {g["good"]: g for g in B.goods_table(root)}

    def chain(self, building):
        g, out = (self.info.get(building) or {}).get("group"), []
        while g and g not in out:
            out.append(g)
            g = self.parents.get(g)
        return out

    def eff(self, building, pms):
        """The active methods: the named one of each group, else the group's first (as balance.Model.eff)."""
        out = []
        for g in self.blds.get(building, []):
            gp = self.groups.get(g, [])
            sel = [p for p in pms if p in gp]
            out += sel[:1] or gp[:1]
        return out

    def jobs(self, building, pms):
        return sum(self.pms.get(p, {}).get("jobs", 0.0) for p in self.eff(building, pms))

    def recipe(self, building, pms):
        ins, outs = collections.Counter(), collections.Counter()
        for p in self.eff(building, pms):
            d = self.pms.get(p)
            if d:
                ins.update(d["inputs"])
                outs.update(d["outputs"])
        return ins, outs

    def main_good(self, building, pms):
        _, outs = self.recipe(building, pms)
        if not outs:
            return None
        return max(sorted(outs), key=lambda g: outs[g] * self.goods.get(g, {}).get("cost", 0.0))

    def touches_deposits(self, building):
        return any(GOOD in self.pms.get(p, {}).get(k, {}) for g in self.blds.get(building, [])
                   for p in self.groups.get(g, []) for k in ("inputs", "outputs"))

    def type_why(self, building):
        """None when the building type may grow, else why not."""
        i = self.info.get(building)
        if not building or not i:
            return "unknown type"
        ch = self.chain(building)
        if not ch or ch[-1] not in TOP_GROUPS:
            return "group"
        if i["government"]:
            return "government-funded"
        if i["subsistence"]:
            return "subsistence"
        if building in NEVER or building.startswith(COMPANY_PREFIX) or OWNER_GROUP in ch:
            return "excluded type"
        if self.touches_deposits(building):
            return "deposits recipe"
        return None

    def local(self, good):
        return bool(self.goods.get(good, {}).get("local"))

    def military(self, good):
        return self.goods.get(good, {}).get("category") == MILITARY


def spec_rows(spec_dir):
    """({(spec tag, building)} sized by an `absorb` spec row, {(spec tag, building)} with a row of another class)."""
    absorb, other = set(), set()
    for p in sorted(glob.glob(os.path.join(spec_dir, "*.tsv"))):
        tag = os.path.basename(p)[:-4]
        for line in open(p, encoding="utf-8"):
            q = line.rstrip("\r\n").split("\t")
            if not line.startswith("#") and len(q) >= 7:
                (absorb if q[4] == "absorb" else other).add((tag, q[0]))
    return absorb, other



def last_note(regex, tagged):
    """The number of the last match of `regex` in a block's tag comment, or 0."""
    m = regex.findall(tagged or "")
    return int(m[-1]) if m else 0


def refill_note(tagged):
    """(n, base) of the last `refill +n from base` note of a block's tag comment (the "(state need ...)" part may be
    missing), or None. A refill note without `from base` (an old format) raises ValueError: its base cannot be
    checked."""
    t = tagged or ""
    m = REFILL_RE.findall(t)
    if len(ANY_REFILL_RE.findall(t)) != len(m):
        raise ValueError("a refill note without `from <base>`")
    return (int(m[-1][0]), int(m[-1][1])) if m else None


def last_refill(tagged):
    """n of the last refill note in any format, or 0."""
    m = ANY_REFILL_RE.findall(tagged or "")
    return int(m[-1]) if m else 0


def refill_noted(files):
    """[(file, line, tag, state, building)] of the blocks whose last refill note (any format) added levels."""
    return [(bf.name, r.line, r.owner, r.state, r.building) for bf in files for r in bf.rows
            if last_refill(r.tagged)]


def note_jobs(files, rec, regex):
    """{(state, owner): jobs} of the last `regex` note per block x the block's jobs a level."""
    out = collections.Counter()
    for bf in files:
        for r in bf.rows:
            n = last_note(regex, r.tagged)
            if n and r.owner and r.building:
                out[(r.state, r.owner)] += n * rec.jobs(r.building, r.pms)
    return dict(out)


# ---------------------------------------------------------------- save (--measure)

def read_save(path, goods):
    """The pieces --measure needs from a debug-mode save, read with tools/econ_bench/save.py's readers: countries
    (tag, market), market owners, states (region, country, market, unemployed, salaried and subsisting workforce, as
    model.state_labour reads them) and buildings (type, state, levels, previous_staffing as employees, methods, goods
    in and out by the goods table of the save's build, sales)."""
    from tools.econ_bench.save import read_text, top_section, db_entries, field, fnum, sub_block
    text = read_text(path)
    names = [g["good"] for g in goods]
    m = re.search(r"^\s*(?:game_)?date=([\d.]+)", text[:5000], re.M)
    tag_of, cmarket = {}, {}
    for cid, b in db_entries(top_section(text, "country_manager")):
        t = field(b, "definition")
        if t:
            tag_of[cid] = t.strip('"')
            cmarket[cid] = field(b, "market")
    owner = {}
    for mid, b in db_entries(top_section(text, "market_manager")):
        o = field(b, "owner")
        if o:
            owner[mid] = o
    states = {}
    for sid, b in db_entries(top_section(text, "states")):
        ps = sub_block(b, "pop_statistics")
        states[sid] = {"region": (field(b, "region") or "").strip('"') or None, "country": field(b, "country"),
                       "market": field(b, "market"),
                       "u": fnum(ps, "population_unemployed_workforce", 2),
                       "wf": sum(fnum(ps, k, 2) for k in ("population_salaried_workforce",
                                                          "population_subsisting_workforce",
                                                          "population_unemployed_workforce"))}
    blds = []

    def goods_of(block):
        out = {}
        for g, v in re.findall(r"(\d+)=\{\s*value=([\d.eE+-]+)", block):
            if int(g) < len(names):
                out[names[int(g)]] = out.get(names[int(g)], 0.0) + float(v)
        return out
    for _, b in db_entries(top_section(text, "building_manager")):
        bt = field(b, "building")
        if not bt:
            continue
        pm = re.search(r"^\tproduction_methods=\{([^}]*)\}", b, re.M)
        blds.append({"type": bt.strip('"'), "state": field(b, "state"), "levels": fnum(b, "levels"),
                     "emp": fnum(b, "previous_staffing"), "pms": pm.group(1).replace('"', "").split() if pm else [],
                     "out": goods_of(sub_block(b, "output_goods")), "inp": goods_of(sub_block(b, "input_goods")),
                     "sales": fnum(b, "goods_sales")})
    return {"date": m.group(1) if m else None, "tag_of": tag_of, "cmarket": cmarket, "owner": owner,
            "states": states, "buildings": blds}


def _where(sv, sid, start_owner):
    """(region, start tag, save tag, market label) of a save state; the market label is the market owner's tag, m<id>
    where the save does not name the owner, the country's own tag where the save gives no market."""
    s = sv["states"].get(sid)
    if not s:
        return None
    tag = sv["tag_of"].get(s["country"])
    if not tag:
        return None
    mk = s["market"] or sv["cmarket"].get(s["country"])
    label = tag if mk is None else (sv["tag_of"].get(sv["owner"].get(mk)) or f"m{mk}")
    return s["region"], F.start_tag(tag, s["region"], start_owner), tag, label


def jobs_of(pms_data, pms):
    return sum(pms_data.get(p, {}).get("jobs", 0.0) for p in pms)


def eligible_levels(sv, rec, hist, start_owner):
    """funding.bank_difference of a save's eligible levels by start owner against a history's (both read with the
    recipes of the save's own revision)."""
    lv_save, lv_hist = collections.Counter(), collections.Counter()
    for b in sv["buildings"]:
        w = _where(sv, b["state"], start_owner)
        if w and rec.type_why(b["type"]) is None:
            lv_save[w[1]] += b["levels"]
    for bf in hist:
        for r in bf.rows:
            if r.owner and rec.type_why(r.building) is None:
                lv_hist[r.owner] += r.levels
    return F.bank_difference(dict(lv_save), dict(lv_hist))


def refuse_refilled(hist_rev):
    """SystemExit when REV's history carries refill levels (a refill note with n > 0)."""
    noted = refill_noted(hist_rev)
    if noted:
        raise SystemExit(f"refill --measure: the history at --save-rev carries {len(noted)} refill notes (first: "
                         + ", ".join(f"{f}:{ln} {t} {st} {b}" for f, ln, t, st, b in noted[:3])
                         + "). The table is measured once, from a save of the tree without refill levels (the "
                         "pre-refill merged head). No table written.")


def measure(sv, ctl, rec_rev, rec_crev, hist_rev, start_owner, cost, hist_crev=None):
    """(rows, goods block, notes, level check of SAVE against REV's history, level check of CTL against CREV's history
    or None without hist_crev) from the save SAVE (sv) and the control CTL (ctl).

    SystemExit when REV's history carries refill notes (the table is measured once, from a save of the tree without
    refill levels) or when an urban-center method of the control save is missing in either revision (its jobs a level
    would read 0 and count a full loss)."""
    refuse_refilled(hist_rev)
    missing = collections.defaultdict(set)
    for b in ctl["buildings"]:
        if b["type"] == F.UC:
            for p in b["pms"]:
                if p not in rec_crev.pms:
                    missing["--control-rev"].add(p)
                if p not in rec_rev.pms:
                    missing["--save-rev"].add(p)
    if missing:
        raise SystemExit("refill --measure: urban-center methods of the control save are missing in "
                         + "; ".join(f"the tree at {k}: {', '.join(sorted(v))}" for k, v in sorted(missing.items()))
                         + ". A wrong --control-rev, or methods renamed since: uc_lost cannot be measured. No table "
                         "written.")
    rows = collections.defaultdict(lambda: dict.fromkeys(COLS[3:], 0.0))
    market_of = {}
    notes = collections.Counter()
    # control: urban-center jobs lost, farm room, its unemployment rate
    room = collections.Counter()
    ctl_u, ctl_wf = collections.Counter(), collections.Counter()
    for sid, s in ctl["states"].items():
        w = _where(ctl, sid, start_owner)
        if w and w[0]:
            ctl_u[(w[0], w[1])] += s["u"]
            ctl_wf[(w[0], w[1])] += s["wf"]
    for b in ctl["buildings"]:
        w = _where(ctl, b["state"], start_owner)
        if not w or not w[0]:
            continue
        key = (w[0], w[1])
        if b["type"] == F.UC:
            jc = jobs_of(rec_crev.pms, b["pms"])
            jd = jobs_of(rec_rev.pms, b["pms"])
            if jc > 0:
                rows[key]["uc_lost"] += b["emp"] * max(0.0, 1 - jd / jc)
            else:
                notes["control urban-center levels whose methods have no jobs at CREV"] += b["levels"]
        elif rec_crev.info.get(b["type"], {}).get("subsistence"):
            room[key] += b["levels"] * SUBS_PLACES.get(b["type"], 25000) - b["emp"]
    for key, v in room.items():
        rows[key]["farm_room"] = max(0.0, v)
    for key in ctl_wf:
        rows[key]["rate_ctl"] = ctl_u[key] / ctl_wf[key] if ctl_wf[key] > 0 else 0.0
    # the save: unemployed and workforce; markets
    for sid, s in sv["states"].items():
        w = _where(sv, sid, start_owner)
        if w and w[0]:
            rows[(w[0], w[1])]["u_save"] += s["u"]
            rows[(w[0], w[1])]["wf_save"] += s["wf"]
            if w[1] == w[2]:
                market_of.setdefault(w[1], w[3])
    # REV's history: market fill notes (refilled_rev stays 0: a history with refill notes is refused above)
    for key, v in note_jobs(hist_rev, rec_rev, FILL_RE).items():
        rows[key]["filled_rev"] += v
    out = []
    for (st, tag), d in sorted(rows.items()):
        if not any(d[k] for k in ("uc_lost", "u_save", "wf_save", "filled_rev", "refilled_rev")):
            continue
        out.append(dict(d, state=st, tag=tag, market=market_of.get(tag, tag)))
    # goods: world, per market, per state for local goods
    world = collections.defaultdict(lambda: {"out": 0.0, "out_subs": 0.0, "inp": 0.0, "sales": 0.0, "sq": 0.0})
    mk = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])      # (market, good) -> out, inp, sales, single qty
    loc = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])     # (state, tag, good)
    for b in sv["buildings"]:
        w = _where(sv, b["state"], start_owner)
        subs = rec_rev.info.get(b["type"], {}).get("subsistence")
        pos = [(g, v) for g, v in b["out"].items() if v > 0]
        single = pos[0] if len(pos) == 1 and b["sales"] > 0 else None
        for g, v in b["out"].items():
            world[g]["out"] += v
            if subs:
                world[g]["out_subs"] += v
        for g, v in b["inp"].items():
            world[g]["inp"] += v
        if single:
            world[single[0]]["sales"] += b["sales"]
            world[single[0]]["sq"] += single[1]
        if not w:
            continue
        for g, v in b["out"].items():
            tgt = loc[(w[0], w[1], g)] if rec_rev.local(g) and w[0] else mk[(w[3], g)]
            tgt[0] += v
        for g, v in b["inp"].items():
            tgt = loc[(w[0], w[1], g)] if rec_rev.local(g) and w[0] else mk[(w[3], g)]
            tgt[1] += v
        if single:
            g = single[0]
            tgt = loc[(w[0], w[1], g)] if rec_rev.local(g) and w[0] else mk[(w[3], g)]
            tgt[2] += b["sales"]
            tgt[3] += single[1]
    wprice = {g: d["sales"] / d["sq"] / cost[g] for g, d in world.items() if d["sq"] > 0 and cost.get(g)}

    def demand(q, i, sales, sq, g):
        p = sales / sq / cost[g] if sq > 0 and cost.get(g) else wprice.get(g)
        return max(q * B.implied_ratio(p), i) if p is not None else i
    goods = {"world": {}, "market": {}, "local": {}}
    S0, D0 = static_flows(hist_rev, rec_rev)
    for g, d in sorted(world.items()):
        if d["out"] > 0 or d["inp"] > 0:
            goods["world"][g] = {"out": d["out"], "out_subs": d["out_subs"], "inp": d["inp"], "price": wprice.get(g),
                                 "s0": S0.get(g, 0.0), "d0": D0.get(g, 0.0)}
    for (m_, g), (q, i, sl, sq) in sorted(mk.items(), key=lambda kv: (str(kv[0][0]), kv[0][1])):
        if q > 0 or i > 0:
            goods["market"][(m_, g)] = (q, demand(q, i, sl, sq, g))
    for (st, t, g), (q, i, sl, sq) in sorted(loc.items()):
        if q > 0 or i > 0:
            goods["local"][(st, t, g)] = (q, demand(q, i, sl, sq, g))
    # eligible levels by start owner: the save against REV's history, the control against CREV's
    chk_c = eligible_levels(ctl, rec_crev, hist_crev, start_owner) if hist_crev is not None else None
    return out, goods, dict(notes), eligible_levels(sv, rec_rev, hist_rev, start_owner), chk_c


def static_flows(files, rec, levels=None):
    """(supply, demand) Counters of every history block x its recipes at full staffing (balance.Model.flows)."""
    S, D = collections.Counter(), collections.Counter()
    for bf in files:
        for r in bf.rows:
            lv = levels.get(r.id, r.levels) if levels is not None else r.levels
            if lv <= 0 or not r.building:
                continue
            ins, outs = rec.recipe(r.building, r.pms)
            for g, a in ins.items():
                D[g] += a * lv
            for g, a in outs.items():
                S[g] += a * lv
    return S, D


# ---------------------------------------------------------------- table

def _n(v, digits=0):
    if v is None:
        return "-"
    return f"{v:.{digits}f}"


def table_text(rows, goods, comment, save=None, control=None, provisional=False):
    out = [f"# {c}" for c in comment]
    if provisional:
        out.append(f"#status\t{PROVISIONAL}")
    for k, v in (("save", save), ("control", control)):
        if v:
            out.append("\t".join([f"#{k}", v["file"], v["date"] or "-", v["rev"]]))
    out.append("#world-head\tgood\tout\tout_subs\tinp\tprice\tstatic_out\tstatic_in")
    for g, d in sorted(goods["world"].items()):
        out.append("\t".join(["#world", g, _n(d["out"], 1), _n(d["out_subs"], 1), _n(d["inp"], 1),
                              _n(d["price"], 4), _n(d["s0"], 2), _n(d["d0"], 2)]))
    out.append("#market-head\tmarket\tgood\tsupply\tdemand")
    for (m, g), (q, d) in sorted(goods["market"].items(), key=lambda kv: (str(kv[0][0]), kv[0][1])):
        out.append("\t".join(["#market", str(m), g, _n(q, 1), _n(d, 1)]))
    out.append("#local-head\tstate\ttag\tgood\tsupply\tdemand")
    for (st, t, g), (q, d) in sorted(goods["local"].items()):
        out.append("\t".join(["#local", st, t, g, _n(q, 1), _n(d, 1)]))
    out.append("#" + "\t".join(COLS))
    for r in sorted(rows, key=lambda r: (r["tag"], r["state"])):
        out.append("\t".join([r["state"], r["tag"], str(r["market"])]
                             + [_n(r[k], 5 if k == "rate_ctl" else 0) for k in COLS[3:]]))
    return "\n".join(out) + "\n"


def load_table(path=TABLE):
    """(rows, goods, meta). meta: provisional, save and control ({file, date, rev}), start_owner lines."""
    rows, head = [], None
    goods = {"world": {}, "market": {}, "local": {}}
    meta = {"provisional": False, "save": None, "control": None, "start_owner": []}

    def f(x):
        return None if x in ("-", "") else float(x)
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        line = line.rstrip("\n")
        if not line.strip():
            continue
        p = line.split("\t")
        if p[0] == "#status":
            meta["provisional"] = PROVISIONAL in p[1:]
        elif p[0] in ("#save", "#control"):
            meta[p[0][1:]] = {"file": p[1], "date": None if p[2] == "-" else p[2], "rev": p[3]}
        elif p[0] == "#world":
            goods["world"][p[1]] = {"out": f(p[2]), "out_subs": f(p[3]), "inp": f(p[4]), "price": f(p[5]),
                                    "s0": f(p[6]), "d0": f(p[7])}
        elif p[0] == "#market":
            goods["market"][(p[1], p[2])] = (f(p[3]), f(p[4]))
        elif p[0] == "#local":
            goods["local"][(p[1], p[2], p[3])] = (f(p[4]), f(p[5]))
        elif line.startswith("# start owner: "):
            meta["start_owner"].append(line[len("# start owner: "):])
        elif p[0] == "#" + COLS[0]:
            head = [c.lstrip("#") for c in p]
            if head != COLS:
                raise ValueError(f"{path}:{n}: header must be {' '.join(COLS)}")
        elif line.startswith("#"):
            continue
        else:
            if head is None:
                raise ValueError(f"{path}:{n}: a row before the header")
            if len(p) < len(COLS):
                raise ValueError(f"{path}:{n}: {len(p)} columns, header has {len(COLS)}")
            d = dict(zip(COLS, p))
            rows.append(dict(state=d["state"], tag=d["tag"], market=d["market"],
                             **{k: float(d[k]) for k in COLS[3:]}))
    return rows, goods, meta


def scale_keep_companies(row, total):
    """emit.scale_ownership, except that company entries keep their levels: the start companies' claims
    (companies.tsv) are carved by `companies --write`, and refill must not grow a company past its claim. The other
    owners take the change. Falls back to scaling every entry when the block has no other owner or too few levels
    are left for them."""
    own = E._get(row.node, "add_ownership")
    if own is None:
        return E.scale_ownership(row, total)
    entries = [c for c in E._children(own) if c.kind == "block" and E._get(c, "levels") is not None]
    comp = [e for e in entries if e.key == "company"]
    others = [e for e in entries if e.key != "company"]
    fixed = sum(int(E._get(e, "levels").value) for e in comp)
    if not comp or not others or total - fixed < len(others):
        return E.scale_ownership(row, total)
    tmp = copy.copy(row)
    tmp.node = copy.deepcopy(row.node)
    t_own = E._get(tmp.node, "add_ownership")
    t_own.value = [c for c in t_own.value if c.key != "company"]
    nd = E.scale_ownership(tmp, total - fixed)
    n_own = E._get(nd, "add_ownership")
    # total - fixed >= len(others): every other owner keeps at least one level, so the scaled entries match the
    # originals one to one, in order; the company entries go back in their places
    scaled = iter([c for c in n_own.value if c.kind == "block" and E._get(c, "levels") is not None])
    n_own.value = [copy.deepcopy(c) if c.key == "company" else next(scaled)
                   if (c.kind == "block" and E._get(c, "levels") is not None) else copy.deepcopy(c)
                   for c in own.value]
    return nd


def row_need(row):
    """(static, save, need) of a table row (decision a of the judgment)."""
    static = max(0.0, row["uc_lost"] - row["farm_room"])
    save = max(0.0, row["u_save"] - row["wf_save"] * row["rate_ctl"]) + row["filled_rev"] + row["refilled_rev"]
    if save < max(SAVE_MIN, SAVE_MIN_SHARE * row["wf_save"]):
        save = 0.0
    return static, save, min(static, save)


# ---------------------------------------------------------------- the rule on the history

def weight(r, band):
    """w = clamp((top - r) / (top - bottom), 0, 1); 0 without a ratio."""
    if r is None:
        return 0.0
    return min(1.0, max(0.0, (band[1] - r) / (band[1] - band[0])))


def _ratio(q, d):
    if d <= 0:
        return None if q <= 0 else math.inf
    return q / d


class Block:
    __slots__ = ("bf", "r", "key", "base", "prev", "jobs", "good", "ins", "outs", "locked", "why", "market",
                 "spec_tag")

    def __init__(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)


class Plan:
    """The rule applied to parsed history files; nothing is written here."""

    def __init__(self, root, files, rows, goods, band=(0.9, 1.1), state_cap=STATE_CAP, block_cap=BLOCK_CAP,
                 locks=None, blame=None, spec_dir=None, cap_scale=1.0):
        self.root, self.files, self.band = root, files, band
        self.state_cap, self.block_cap, self.cap_scale = state_cap, block_cap, cap_scale
        self.bcap = {}                              # row.id -> the block cap in levels (report)
        self.rec = Recipes(root)
        self.locks = L.load_locks() if locks is None else locks
        self.blame = blame or L.Blame(root)
        self.spec_dir = spec_dir or os.path.join(HERE, "specs")
        self.absorb, self.spec_other = spec_rows(self.spec_dir)
        self.goods = goods
        self.log = []
        self.table = {(r["state"], r["tag"]): r for r in rows}
        self.market_of = {}
        for r in rows:
            self.market_of.setdefault(r["tag"], r["market"])
        # bases: levels minus the last refill note, which must say the base it was added to. A note that cannot be
        # checked (old format) or does not match the levels stops the run, unless the block is locked: then it is
        # reported and left as it is (_blocks)
        self.base, self.prev, self.noted = {}, {}, set()
        self.bad = {}                                   # row id -> ("format" | "levels", text)
        for bf in files:
            for r in bf.rows:
                where = f"{bf.name}:{r.line} {r.owner} {r.state} {r.building}"
                try:
                    nb = refill_note(r.tagged)
                except ValueError:
                    n = last_refill(r.tagged)
                    self.bad[r.id] = ("format", f"{where}: refill +{n} has no `from <base>`")
                    nb = (n, max(0, r.levels - n))
                if nb:
                    self.noted.add(r.id)
                n, b = nb or (0, r.levels)
                if r.id not in self.bad and r.levels - n != b:
                    self.bad[r.id] = ("levels", f"{where}: the note says refill +{n} from {b}, the block has "
                                                f"{r.levels} levels")
                    b = max(0, r.levels - n)
                self.prev[r.id] = n
                self.base[r.id] = b
        self.filled = note_jobs(files, self.rec, FILL_RE)
        self._blocks()
        self._world()
        self._solve()

    # -- blocks
    def _blocks(self):
        self.blocks = collections.defaultdict(list)     # (state, owner) -> [Block], eligible types only
        self.stranded = []                              # [Block] with a refill note that may no longer grow
        self.closed = {}
        self.skipped = collections.Counter()            # why -> blocks not eligible (types in the groups)
        for bf in self.files:
            for r in bf.rows:
                if not r.owner or not r.building:
                    continue
                prev = self.prev[r.id]
                why = self.rec.type_why(r.building)
                st = F.spec_tag(r.owner, r.state)
                g = self.rec.main_good(r.building, r.pms)
                jobs = self.rec.jobs(r.building, r.pms)
                if why is None and g is not None and self.rec.military(g):
                    why = "military good"
                if why is None and (st, r.building) in self.absorb:
                    why = "absorb row"
                if why is None and (jobs <= 0 or g is None):
                    why = "no jobs or output"
                if why is None and self.base[r.id] <= 0:
                    why = "base 0"
                noted = r.id in self.noted
                if why and not noted:
                    if why not in ("group", "unknown type", "base 0"):
                        self.skipped[why] += 1
                    continue
                key = (r.state, r.owner)
                locked = self._lock(bf, r, key)
                ins, outs = self.rec.recipe(r.building, r.pms)
                b = Block(bf=bf, r=r, key=key, base=self.base[r.id], prev=prev, jobs=jobs, good=g, ins=ins,
                          outs=outs, locked=locked, why=why, market=self.market_of.get(r.owner, r.owner), spec_tag=st)
                if why is None:
                    self.blocks[key].append(b)
                if noted and (why or locked):
                    if why is None:
                        b.why = "locked"
                    self.stranded.append(b)
        # a bad note on a block refill may change stops the run; on a locked block it is reported only
        stop = collections.defaultdict(list)
        locked_bad = {b.r.id for b in self.stranded if b.locked}
        for bf in self.files:
            for r in bf.rows:
                if r.id in self.bad and r.id not in locked_bad:
                    stop[self.bad[r.id][0]].append(self.bad[r.id][1])
        for b in self.stranded:
            if b.r.id in self.bad:
                b.why = f"{b.why}; note: {self.bad[b.r.id][1].split(': ', 1)[1]}"
        msg = []
        if stop["levels"]:
            msg.append(f"{len(stop['levels'])} blocks carry a refill note that does not match their levels ("
                       + "; ".join(stop["levels"][:5]) + ("; ..." if len(stop["levels"]) > 5 else "") + "). "
                       "Something re-sized them after refill: balance run without --base, or a hand edit")
        if stop["format"]:
            msg.append(f"{len(stop['format'])} blocks carry a refill note in an old format, without `from <base>` ("
                       + "; ".join(stop["format"][:5]) + ("; ..." if len(stop["format"]) > 5 else "") + "). "
                       "Their base cannot be checked")
        if msg:
            raise SystemExit("refill: " + ". ".join(msg) + ". Regenerate from the pre-refill commit (balance --base "
                             "<pre-refill commit>), then run refill again. Nothing written.")
        # the world prediction counts the bases; the refill levels a locked stranded block keeps are counted as
        # already added (_solve), in its market, the world room and its state
        self.kept = {r.id: self.base[r.id] for bf in self.files for r in bf.rows}

    def _lock(self, bf, r, key):
        """None, or why the block may not change: not canonical, a closed state/owner pair, a lock or floor row."""
        if key not in self.closed:
            here = [x for x in bf.rows if x.state == r.state and x.owner == r.owner]
            ok, _, reason = L.check_container(r.state, r.owner, self.locks, here, bf, self.blame)
            self.closed[key] = None if ok else reason
        if not r.canonical:
            return "not canonical"
        if self.closed[key]:
            return f"state closed: {self.closed[key]}"
        if _locked(bf, r, self.blame, self.locks):
            return "locks.tsv"
        return None

    # -- goods
    def _world(self):
        """Balance's prediction of world supply/demand for its goods (balance.solve's formula: q0 x S1 / S0, building
        demand i0 x D1 / D0, plus the save's non-building demand) at the levels that stay without this run's refill
        (the bases, and a locked stranded block's whole levels), and the world room: static output that may be added
        before a good passes the band's top."""
        S1, D1 = static_flows(self.files, self.rec, self.kept)
        self.scope, self.k, self.room, self.world0 = set(), {}, {}, {}
        for g, d in self.goods["world"].items():
            q0 = d["out"] or 0.0
            s0 = d["s0"] or 0.0
            # save units per static unit: the save's whole output over REV's static output, as balance.solve scales
            # it (q0 x S1 / S0); the table's out_subs column is not used
            self.k[g] = q0 / s0 if q0 > 0 and s0 > 0 else 1.0
            gd = self.rec.goods.get(g)
            if not gd or not B.in_scope(gd) or d["price"] is None or not d["out"]:
                continue
            q0, i0 = d["out"], d["inp"] or 0.0
            dd = B.implied_ratio(d["price"]) * q0
            if i0 < B.MIN_BUILDING_SHARE * max(dd, i0):
                continue                     # a pop-needs good: balance measures it only
            pop = max(0.0, dd - i0)
            qn = q0 * S1[g] / s0 if s0 > 0 else S1[g]
            d0 = d["d0"] or 0.0
            dn = pop + (i0 * D1[g] / d0 if d0 > 0 else D1[g] * self.k[g])
            self.scope.add(g)
            self.world0[g] = (qn, dn)
            self.room[g] = max(0.0, self.band[1] * dn - qn) / self.k[g] if self.k[g] > 0 else 0.0

    def _qd(self, b, g):
        """(supply, demand) of good g where block b sells it: its state for local goods, else its market."""
        if self.rec.local(g):
            return self.goods["local"].get((b.r.state, b.r.owner, g), (0.0, 0.0)), ("local", b.r.state, b.r.owner, g)
        return self.goods["market"].get((b.market, g), (0.0, 0.0)), ("market", b.market, g)

    def ratio(self, b, g, extra_out=0.0, extra_in=0.0):
        (q, d), key = self._qd(b, g)
        k = self.k.get(g, 1.0)
        r = _ratio(q + (self.add_out[key] + extra_out) * k, d + (self.add_in[key] + extra_in) * k)
        if g in self.scope and not self.rec.local(g):
            qn, dn = self.world0[g]
            rw = _ratio(qn + (self.w_out[g] + extra_out) * k, dn + (self.w_in[g] + extra_in) * k)
            r = rw if r is None else (r if rw is None else max(r, rw))
        return r

    def _room_ok(self, b):
        # the judged room, for every good the block makes (the main good and its by-products, such as
        # military_aircraft from aircraft plants): added output <= max(0, band top x demand - supply) on the measured
        # demand. Added inputs count as demand in r (the weight) only, so the levels refill adds cannot make room for
        # more of themselves.
        for g, a in b.outs.items():
            if a <= 0:
                continue
            (q, d), key = self._qd(b, g)
            k = self.k.get(g, 1.0)
            if g != b.good and q <= 0 and d <= 0:
                continue                     # a by-product nothing in this market makes or buys: not measured
            s = q + (self.add_out[key] + a) * k
            if s > self.band[1] * d + 1e-9:
                return False
            if g in self.scope and not self.rec.local(g) and self.w_out[g] + a > self.room[g] + 1e-9:
                return False
        return True

    def _add(self, b):
        for g, a in b.outs.items():
            self.add_out[self._qd(b, g)[1]] += a
            self.w_out[g] += a
        for g, a in b.ins.items():
            self.add_in[self._qd(b, g)[1]] += a
            self.w_in[g] += a

    # -- the rule
    def _solve(self):
        band = self.band
        self.add_out, self.add_in = collections.Counter(), collections.Counter()
        self.w_out, self.w_in = collections.Counter(), collections.Counter()
        self.added = collections.Counter()          # row.id -> levels added
        self.states = {}
        for key, row in self.table.items():
            static, save, need = row_need(row)
            filled = self.filled.get(key, 0.0)
            self.states[key] = {"static": static, "save": save, "need": need, "filled": filled,
                                "target": max(0.0, need - filled), "added": 0.0, "levels": 0, "remainder": 0.0,
                                "reason": None, "eligible": 0.0, "cap": 0.0}
        for key in self.filled:
            if key not in self.states:
                self.states[key] = {"static": 0.0, "save": 0.0, "need": 0.0, "filled": self.filled[key], "target": 0.0,
                                    "added": 0.0, "levels": 0, "remainder": 0.0, "reason": None, "eligible": 0.0,
                                    "cap": 0.0}
        # refill levels a locked stranded block keeps: already added for its state (against the target and the state
        # cap) and in its market and the world room
        for b in self.stranded:
            if b.locked and b.prev:
                s = self.states.setdefault(b.key, {"static": 0.0, "save": 0.0, "need": 0.0, "filled": 0.0,
                                                   "target": 0.0, "added": 0.0, "levels": 0, "remainder": 0.0,
                                                   "reason": None, "eligible": 0.0, "cap": 0.0})
                for _ in range(b.prev):
                    self._add(b)
                s["added"] += b.prev * b.jobs
                s["levels"] += b.prev
                s["kept"] = s.get("kept", 0.0) + b.prev * b.jobs
        order = sorted(self.states, key=lambda k: (-self.states[k]["target"], k[1], k[0]))
        for key in order:
            s = self.states[key]
            allb = self.blocks.get(key, [])
            free = [b for b in allb if not b.locked]
            E_ = {id(b): b.base * b.jobs for b in free}
            s["eligible"] = sum(E_.values())
            remaining = s["target"] - s.get("kept", 0.0)
            # need-scaled caps: where the state's target is a larger share of its eligible employment than the state
            # cap, the state cap rises to the target, at most cap_scale x the fixed cap (1 = the fixed caps). The
            # target, not the remaining target: kept stranded levels already count in s["added"]
            f = 1.0
            if s["eligible"] > 0 and self.state_cap > 0:
                f = min(max(1.0, self.cap_scale), max(1.0, s["target"] / (self.state_cap * s["eligible"])))
            s["scale"] = f
            s["cap"] = f * self.state_cap * s["eligible"]
            share = max(0.0, remaining)              # what the free blocks share
            if remaining <= 0:
                continue
            if not allb:
                s["reason"], s["remainder"] = "no block", remaining
                continue
            if not free:
                s["reason"], s["remainder"] = "lock", remaining
                continue
            # in such a state every block cap rises to the full scale (not by f), on purpose: blocks with market room
            # take the share of blocks without (w = 0, no room), and the state cap still bounds the state's growth by
            # its target. A state just over the threshold gets the full block caps too
            fb = max(1.0, self.cap_scale) if f > 1.0 else 1.0
            bcap = {id(b): max(1, int(math.floor(fb * self.block_cap * b.base + 1e-9))) for b in free}
            for b in free:
                self.bcap[b.r.id] = bcap[id(b)]
            add = collections.Counter()
            while remaining > 0:
                w = {id(b): weight(self.ratio(b, b.good), band) for b in free}
                tot = sum(E_[id(b)] * w[id(b)] for b in free)
                if tot <= 0:
                    s["reason"] = "w = 0"
                    break
                cands, why = [], set()
                for b in free:
                    # each block's first stop, in this order (a block without room could not take a level at any
                    # target, so room comes before rounding); the state's reason joins these first stops
                    if w[id(b)] <= 0:
                        why.add("w = 0")
                    elif add[id(b)] >= bcap[id(b)] or s["added"] + b.jobs > s["cap"] + 1e-9:
                        why.add("cap")
                    elif not self._room_ok(b):
                        why.add("room")
                    elif remaining < HALF * b.jobs:
                        why.add("rounding")
                    else:
                        cands.append(b)
                if not cands:
                    s["reason"] = " + ".join(sorted(why))
                    break
                b = min(cands, key=lambda b: (-(share * E_[id(b)] * w[id(b)] / tot - add[id(b)] * b.jobs),
                                              b.r.building, b.bf.name, b.r.line))
                add[id(b)] += 1
                self.added[b.r.id] += 1
                self._add(b)
                s["added"] += b.jobs
                s["levels"] += 1
                remaining -= b.jobs
            s["remainder"] = max(0.0, remaining)
            if s["remainder"] <= 0:
                s["reason"] = None

    # -- figures
    def new_levels(self, b):
        return b.base + self.added.get(b.r.id, 0)

    def final_levels(self):
        """{row id: levels after this run} for every row: grown blocks, stranded blocks whose refill levels go, the
        rest as they are."""
        out = {r.id: r.levels for bf in self.files for r in bf.rows}
        for b, n, _, _ in self.changed():
            out[b.r.id] = n
        return out

    def changed(self):
        """[(Block, new levels, tag, note)] for every block whose levels or refill note change: eligible blocks that
        grow or carry an earlier refill note, and stranded blocks (a refill note, no longer eligible) that are not
        locked, which go back to their base without the note."""
        out = []
        for key, bl in sorted(self.blocks.items()):
            s = self.states.get(key)
            for b in bl:
                if b.locked:
                    continue
                n = self.added.get(b.r.id, 0)
                if n == 0 and b.r.id not in self.noted:
                    continue
                # no refill note for +0: an earlier one is dropped, so no note pins the base
                tag, spec = self.comment(b.r, self.note(n, b.base, s) if n else None)
                spec = spec or "refill levels removed (no need left)"
                if b.base + n == b.r.levels and (b.r.tagged or "").strip() == f"{P.TAG_COMMENT} {tag} {spec}":
                    continue
                out.append((b, b.base + n, tag, spec))
        for b in self.stranded:
            if not b.locked:
                tag, spec = self.comment(b.r, None)
                out.append((b, b.base, tag, spec or f"refill levels removed ({b.why})"))
        return out

    @staticmethod
    def note(n, base, s):
        need = s["need"] if s else 0.0
        fill = s["filled"] if s else 0.0
        return f"refill +{n} from {base} (state need {need / 1e3:.0f}k, market fill {fill / 1e3:.0f}k)"

    @staticmethod
    def comment(r, note):
        """(tag, text) of a block's tag comment: the earlier notes kept in front, an earlier refill note dropped. With
        note None the text is the earlier notes alone (possibly empty)."""
        st = F.spec_tag(r.owner, r.state)
        prior = (r.tagged or "").strip()
        if prior.startswith(P.TAG_COMMENT):
            prior = prior[len(P.TAG_COMMENT):].strip()
            for t in (st, r.owner):
                if prior.startswith(t + " "):
                    st, prior = t, prior[len(t) + 1:]
                    break
            m = re.search(REFILL_NOTE_RE.pattern, prior)
            if m and note:
                # an earlier refill note is replaced where it stands, so a later pass's note (companies) that
                # follows it keeps its place and a rerun does not reorder the comment
                return st, prior[:m.start()] + note + prior[m.end():]
            prior = re.sub(r"(; )?" + REFILL_NOTE_RE.pattern, "", prior).strip()
            if prior.startswith("; "):
                prior = prior[2:]
            if prior:
                return st, f"{prior}; {note}" if note else prior
        return st, note or ""

    def changes(self):
        ch = collections.defaultdict(dict)
        for b, n, tag, spec in self.changed():
            node = (copy.deepcopy(b.r.node) if n == b.r.levels else scale_keep_companies(b.r, n) if n > 0 else None)
            ch[b.bf.name][b.r.id] = (node, tag, spec)
        return ch

    def render_files(self):
        ch = self.changes()
        return {bf.path: E.emit_file(bf, ch[bf.name], {}) for bf in self.files if bf.name in ch}

    def spec_totals(self):
        """{building: {spec tag: (total, {state: levels}, True)}} for each (spec tag, building) refill changed. For a
        pair an `absorb` row sizes (a stranded block whose refill levels go) only an existing row of another class is
        set (the one an earlier refill wrote); none is added."""
        ch = self.changed()
        changed = {(b.spec_tag, b.r.building) for b, n, _, _ in ch if n != b.r.levels}
        changed -= self.absorb - self.spec_other
        new = {b.r.id: n for b, n, _, _ in ch}
        out = collections.defaultdict(dict)
        for st, bld in sorted(changed):
            tot, dist = 0, collections.Counter()
            for bf in self.files:
                for r in bf.rows:
                    if r.building == bld and r.owner and F.spec_tag(r.owner, r.state) == st:
                        n = new.get(r.id, r.levels)
                        tot += n
                        if n:
                            dist[r.state] += n
            out[bld][st] = (tot, dict(dist), True)
        return dict(out)

    def override_rows(self, strict=False):
        """REFILL override rows for the non-bulk commits that last sized the blocks this pass re-sizes. With
        strict=True (--write) a git blame failure stops the run: writing without the rows would leave re-sized blocks
        that the blame rule reads as hand edits."""
        seen = set()
        try:
            for b, n, _, _ in self.changed():
                if n == b.r.levels:
                    continue
                for c in self.blame.row_commits(b.bf, b.r):
                    if not any(c.startswith(g) for g in L.BULK_GENERATORS) and set(c) != {"0"}:
                        seen.add((b.r.building, c[:9]))
        except Exception as e:      # no git, or the files are not committed
            if strict:
                raise SystemExit(f"refill: git blame failed ({type(e).__name__}: {e}); --write needs the override "
                                 "rows, nothing written")
            self.log.append(f"overrides: git blame not available ({type(e).__name__}); no override rows listed")
            return []
        return [(bld, c, SLICE, f"{REASON}: urban-center jobs the deposits recipes removed, refilled as industry")
                for bld, c in sorted(seen)]

    def country(self, tag):
        """Sums over the tag's states."""
        out = collections.Counter()
        for (st, t), s in self.states.items():
            if t != tag:
                continue
            row = self.table.get((st, t))
            for k in ("static", "save", "need", "filled", "target", "added", "levels", "remainder"):
                out[k] += s[k]
            if row:
                out["uc_lost"] += row["uc_lost"]
                out["farm_room"] += min(row["farm_room"], row["uc_lost"])
                out["u_save"] += row["u_save"]
                out["wf_save"] += row["wf_save"]
                out["u_ctl"] += row["wf_save"] * row["rate_ctl"]
                out["u_after"] += max(0.0, row["u_save"] - s["added"])
        return out

    def flows_after(self):
        """Static (supply, demand) over the whole history without this run's refill levels (as the world prediction
        counts them) and after the run."""
        S0, D0 = static_flows(self.files, self.rec, self.kept)
        S1, D1 = static_flows(self.files, self.rec, self.final_levels())
        return S0, D0, S1, D1


# ---------------------------------------------------------------- report

def _k(x):
    return f"{x / 1e3:,.0f}k"


def _pct(a, b):
    return f"{a / b:.1%}" if b else "-"


def _r(x):
    return "-" if x is None else "inf" if x == math.inf else f"{x:.2f}"


def goods_effect(plan, market):
    """[(good, kind, supply, r before, r after, supply change, room used)] for the goods the added levels touch in a
    market (local goods summed over the market's states with additions)."""
    out = []
    gs = sorted({g for (kind, *rest), v in plan.add_out.items() if v and kind == "market" and rest[0] == market
                 for g in [rest[1]]} | {g for (kind, *rest), v in plan.add_in.items() if v and kind == "market"
                                        and rest[0] == market for g in [rest[1]]})
    for g in gs:
        key = ("market", market, g)
        q, d = plan.goods["market"].get((market, g), (0.0, 0.0))
        k = plan.k.get(g, 1.0)
        ao, ai = plan.add_out[key] * k, plan.add_in[key] * k
        rb, ra = _ratio(q, d), _ratio(q + ao, d + ai)
        wb = wa = None
        if g in plan.scope:
            qn, dn = plan.world0[g]
            wb, wa = _ratio(qn, dn), _ratio(qn + plan.w_out[g] * k, dn + plan.w_in[g] * k)
        room = max(0.0, plan.band[1] * d - q)
        out.append((g, "traded" + (" (balance scope)" if g in plan.scope else ""), q, rb, ra,
                    ao / q if q and ao else None, ao / room if room and ao else None, wb, wa))
    loc = {key[1:] for key in list(plan.add_out) + list(plan.add_in)
           if key[0] == "local" and plan.market_of.get(key[2], key[2]) == market}
    agg = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])
    for (st, t, g) in loc:
        key = ("local", st, t, g)
        q, d = plan.goods["local"].get((st, t, g), (0.0, 0.0))
        k = plan.k.get(g, 1.0)
        a = agg[g]
        a[0] += q
        a[1] += d
        a[2] += plan.add_out[key] * k
        a[3] += plan.add_in[key] * k
    for g, (q, d, ao, ai) in sorted(agg.items()):
        room = max(0.0, plan.band[1] * d - q)
        out.append((g, "local (states touched)", q, _ratio(q, d), _ratio(q + ao, d + ai),
                    ao / q if q and ao else None, ao / room if room and ao else None, None, None))
    return out


def render(plan, table_path, meta, args_txt, written, overrides, spec_notes, majors, nchg, static_diff=None,
           funding=None):
    S = plan.states
    out = ["# start_history refill: urban-center jobs back as industry"
           + (f" ({PROVISIONAL} TABLE)" if meta["provisional"] else ""), ""]
    if meta["provisional"]:
        out += [f"**{PROVISIONAL} TABLE.** `{os.path.basename(table_path)}` is marked provisional: the figures below "
                "are a dry estimate and `--write` is refused.", ""]
    sv, ct = meta.get("save") or {}, meta.get("control") or {}
    out += ["## 1. Source and arguments", "",
            f"- Table: `{os.path.basename(table_path)}`; save `{sv.get('file')}` ({sv.get('date')}, rev "
            f"{(sv.get('rev') or '-')[:9]}), control `{ct.get('file')}` ({ct.get('date')}, rev "
            f"{(ct.get('rev') or '-')[:9]}).",
            f"- Arguments: {args_txt}.",
            "- static = max(0, uc_lost - farm_room); save = max(0, u_save - wf_save x rate_ctl) + filled_rev + "
            f"refilled_rev, 0 under max({SAVE_MIN / 1e3:.0f}k, {SAVE_MIN_SHARE:.0%} of wf_save); need = min(static, "
            "save); target = max(0, need - filled).",
            "- The table is measured once, from a save of the tree without refill levels (the pre-refill merged "
            "head). `refill --measure` refuses a save whose history carries refill levels, so refilled_rev is 0.", ""]
    # 2. world
    tot = collections.Counter()
    reasons = collections.Counter()
    for key, s in S.items():
        for k in ("static", "save", "need", "filled", "target", "added", "levels", "remainder"):
            tot[k] += s[k]
        if s["remainder"] > 0:
            reasons[s["reason"] or "rounding"] += s["remainder"]
    lost = sum(r["uc_lost"] for r in plan.table.values())
    room = sum(min(r["uc_lost"], r["farm_room"]) for r in plan.table.values())
    sd = sum(static_diff.values()) if static_diff is not None else None
    out += ["## 2. World", "",
            "| measure | jobs |", "|---|---|",
            f"| urban-center jobs lost (control) | {_k(lost)} |",
            f"| absorbed by farm room in the same state | {_k(room)} |",
            f"| static shortfall | {_k(tot['static'])} |",
            f"| save shortfall (gross) | {_k(tot['save'])} |",
            f"| need = min(static, save) | {_k(tot['need'])} |",
            f"| filled by the market fill (note parse) | {_k(tot['filled'])} |",
            "| filled, static cross-check (tree - REV history, all non-government blocks) | "
            + ("-" if sd is None else _k(sd)) + " |",
            f"| target | {_k(tot['target'])} |",
            f"| added | {_k(tot['added'])} in {int(tot['levels'])} levels |",
            f"| remainder | {_k(tot['remainder'])} |", ""]
    if reasons:
        out += ["Remainder by reason: " + "; ".join(f"{k} {_k(v)}" for k, v in sorted(reasons.items())) + ".", ""]
    out += [f"States with a target: {sum(1 for s in S.values() if s['target'] > 0)}; with levels added: "
            f"{sum(1 for s in S.values() if s['levels'])}.", ""]
    # 3. majors
    out += ["## 3. Majors", ""]
    if not majors:
        out += ["No majors given (`--majors T,T,..`)."]
    else:
        out += ["Predicted rate = sum over states of max(0, u_save - added) / wf_save. Rate control is the table's "
                "control save (CTL) in the same states, not the guard's control: the guard compares with a "
                "deposits-alone save at the same date, which this table does not hold. GBR decides.", "",
                "| tag | uc lost | farm room used | static | save | need | filled | added | levels | remainder | "
                "rate save | rate control | predicted rate |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for t in majors:
        c = plan.country(t)
        wf = c["wf_save"]
        out.append(f"| {t} | {_k(c['uc_lost'])} | {_k(c['farm_room'])} | {_k(c['static'])} | {_k(c['save'])} | "
                   f"{_k(c['need'])} | {_k(c['filled'])} | {_k(c['added'])} | {int(c['levels'])} | "
                   f"{_k(c['remainder'])} | {_pct(c['u_save'], wf)} | {_pct(c['u_ctl'], wf)} | "
                   f"{_pct(c['u_after'], wf)} |")
    # countries with additions or remainders
    tags = sorted({t for (_, t), s in S.items() if s["levels"] or s["remainder"] > 0})
    out += ["", "Countries with levels added or a remainder:", "",
            "| tag | need | added | levels | remainder | remainder reasons |", "|---|---|---|---|---|---|"]
    for t in sorted(tags, key=lambda t: (-plan.country(t)["added"], t)):
        c = plan.country(t)
        rs = collections.Counter()
        for (st, tt), s in S.items():
            if tt == t and s["remainder"] > 0:
                rs[s["reason"] or "rounding"] += s["remainder"]
        out.append(f"| {t} | {_k(c['need'])} | {_k(c['added'])} | {int(c['levels'])} | {_k(c['remainder'])} | "
                   + "; ".join(f"{k} {_k(v)}" for k, v in sorted(rs.items())) + " |")
    # 4. states
    out += ["", "## 4. States", "",
            "Every state with a static or save shortfall, or a fill.", "",
            "| tag | state | uc lost | farm room | static | save | need | filled | target | added | levels | "
            "remainder | reason | eligible employment | state cap |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for key in sorted(S, key=lambda k: (k[1], k[0])):
        s = S[key]
        if not (s["static"] or s["save"] or s["filled"]):
            continue
        row = plan.table.get(key, {})
        out.append(f"| {key[1]} | {key[0]} | {_k(row.get('uc_lost', 0))} | {_k(row.get('farm_room', 0))} | "
                   f"{_k(s['static'])} | {_k(s['save'])} | {_k(s['need'])} | {_k(s['filled'])} | {_k(s['target'])} | "
                   f"{_k(s['added'])} | {s['levels']} | {_k(s['remainder'])} | "
                   f"{s['reason'] or '-' if s['remainder'] > 0 else '-'} | {_k(s['eligible'])} | {_k(s['cap'])} |")
    # 5. blocks
    out += ["", "## 5. Blocks", "",
            "Blocks that grow, and the blocks of states with a target that could not (locked).", "",
            "| tag | state | building | base levels | +n | block cap | jobs a level | main good | note |",
            "|---|---|---|---|---|---|---|---|---|"]
    for key in sorted(plan.blocks, key=lambda k: (k[1], k[0])):
        s = S.get(key)
        for b in sorted(plan.blocks[key], key=lambda b: (b.r.building, b.bf.name, b.r.line)):
            n = plan.added.get(b.r.id, 0)
            if not n and not (b.locked and s and s["target"] > 0) and not b.prev:
                continue
            cap = plan.bcap.get(b.r.id, max(1, int(math.floor(plan.block_cap * b.base + 1e-9))))
            note = b.locked or ("at cap" if n >= cap else "")
            out.append(f"| {key[1]} | {key[0]} | {b.r.building} | {b.base} | +{n} | {cap} | {b.jobs:g} | "
                       f"{b.good} | {note} |")
    # 6. stranded
    out += ["", "## 6. Stranded refill levels", "",
            "Blocks with a refill note that may no longer grow (an absorb row, an excluded type, a lock, base 0). "
            "Unlocked ones go back to their base and lose the note on `--write`; locked ones keep their levels and "
            "note, and their refill levels count as already added for the state, the market and the world room. "
            "Removal is not a full undo: the spec rows refill set stay class `fixed` and the override rows stay. "
            "Only regenerating from the pre-refill commit is.", ""]
    if plan.stranded:
        out += ["| tag | state | building | levels | refill +n | base | why | action |",
                "|---|---|---|---|---|---|---|---|"]
        for b in sorted(plan.stranded, key=lambda b: (b.r.owner, b.r.state, b.r.building, b.bf.name, b.r.line)):
            act = f"kept ({b.locked})" if b.locked else ("removed" if written else "removed on --write")
            out.append(f"| {b.r.owner} | {b.r.state} | {b.r.building} | {b.r.levels} | +{b.prev} | {b.base} | "
                       f"{b.why} | {act} |")
    else:
        out.append("None.")
    # 7. goods
    mks = sorted({b.market for bl in plan.blocks.values() for b in bl if plan.added.get(b.r.id)}, key=str)
    out += ["", "## 7. Goods by market", "",
            "Static goods effect of the added levels in save units (static amounts x the good's world scale, the "
            "save's output / static output at REV). r = supply/demand. For goods in balance's scope the world ratio "
            "is shown too; the weight used the larger of the two. Room used = added supply / (band top x demand - "
            "supply) before.", ""]
    for mk in mks:
        out += [f"**{mk}**", "", "| good | kind | supply | r before | r after | supply change | room used | "
                "world r before | world r after |", "|---|---|---|---|---|---|---|---|---|"]
        for g, kind, q, rb, ra, ch, ru, wb, wa in goods_effect(plan, mk):
            out.append(f"| {g} | {kind} | {q:,.0f} | {_r(rb)} | {_r(ra)} | "
                       f"{'-' if ch is None else f'{ch:+.1%}'} | {'-' if ru is None else f'{ru:.0%}'} | {_r(wb)} | "
                       f"{_r(wa)} |")
        out.append("")
    out += ["World room for balance's goods (static units; used / room): "
            + ", ".join(f"{g} {plan.w_out[g]:,.0f}/{plan.room[g]:,.0f}" for g in sorted(plan.scope) if plan.w_out[g])
            + ".", ""]
    # 8. deposits
    S0, D0, S1, D1 = plan.flows_after()
    banks = [b for b, _, _, _ in plan.changed() if b.r.building == F.BANKS]
    out += ["## 8. Deposits", "",
            f"- Bank rows changed: {len(banks)} (banks and every type that touches deposits are excluded).",
            f"- Static deposits supply {S0[GOOD]:,.1f} -> {S1[GOOD]:,.1f}, demand {D0[GOOD]:,.1f} -> {D1[GOOD]:,.1f}."]
    if funding:
        out += [f"- Urbanization drift against `{funding['table']}` (record at {funding['rev'] or '-'}), countries "
                "whose levels change: " + (", ".join(f"{t} {a:,.0f} -> {b:,.0f} ({b / a - 1:+.1%})"
                                                   for t, a, b in funding["drift"]) or "none")
                + f". funding refuses past {F.URBANIZATION_DRIFT:.0%}; refill only reports it.",
                "- Predicted urban-center deposits supply by market (funding table supply x the urbanization change "
                "of its countries): " + (", ".join(f"{m} {a:,.0f} -> {b:,.0f} ({b / a - 1:+.1%})"
                                                     for m, a, b in funding["markets"] if a) or "none") + ".",
                "- Banks stay as they are through refill. `funding --measure` on a settled save of the refilled tree, "
                "then `funding --write`, resize them."]
    out.append("")
    # 9. overrides and specs
    out += ["## 9. Override and spec rows", ""]
    out += [f"- `{chr(9).join(r)}`" for r in overrides] or ["No override rows."]
    out += [f"- {x}" for x in spec_notes] or ["No spec rows."]
    out += ["", "## Notes", ""] + [f"- {x}" for x in plan.log]
    skipped = ", ".join(f"{k} {v}" for k, v in sorted(plan.skipped.items()))
    out += [f"- Blocks in the industrial and urban groups not eligible: {skipped or 'none'}."]
    out += ["", f"{nchg} blocks changed{'' if written else ' (dry run: nothing written)'}."]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- commands

def cmd_measure(args):
    for a in ("save", "save_rev", "control", "control_rev"):
        if not getattr(args, a):
            raise SystemExit(f"refill --measure: --{a.replace('_', '-')} is required")
    revs, recs, goods_at, hists = {}, {}, {}, {}
    for opt, ref in (("--save-rev", args.save_rev), ("--control-rev", args.control_rev)):
        # funding's helpers name --save-rev in their messages; here each message names the option it is about
        try:
            revs[opt] = rv = F.resolve_rev(args.root, ref)
        except SystemExit:
            raise SystemExit(f"refill --measure: {opt} {ref!r} is not a commit of this repository")
        try:
            with F.tree_at(args.root, rv) as td:
                recs[opt] = Recipes(td)
                goods_at[opt] = B.goods_table(td)
        except SystemExit:
            raise SystemExit(f"refill --measure: {opt} {rv[:12]} lacks the recipes, building definitions or goods "
                             "(git archive failed)")
        try:
            hists[opt] = P.parse_all_at(args.root, rv)
        except (subprocess.CalledProcessError, OSError, tarfile.TarError):
            raise SystemExit(f"refill --measure: {opt} {rv[:12]} has no common/history/buildings")
    rev, crev = revs["--save-rev"], revs["--control-rev"]
    rec_rev, rec_crev = recs["--save-rev"], recs["--control-rev"]
    goods_rev = goods_at["--save-rev"]
    refuse_refilled(hists["--save-rev"])           # before the saves are read
    start_owner = GD.start_provinces(args.root)
    sv = read_save(args.save, goods_rev)
    ctl = read_save(args.control, goods_at["--control-rev"])
    cost = {g["good"]: g["cost"] for g in goods_rev}
    rows, goods, notes, chk, chk_c = measure(sv, ctl, rec_rev, rec_crev, hists["--save-rev"], start_owner, cost,
                                             hists["--control-rev"])
    if not rows:
        raise SystemExit("refill --measure: no state rows; the saves' structure is not the one this reader expects")

    def level_text(who, r, c):
        ls, lh, off, diff = c
        return (f"eligible levels: {who} {ls:g}, history at {r[:9]} {lh:g}; the owners' differences sum to {off:.1%} "
                "of the history's levels: " + ", ".join(f"{t} {a:g}/{b:g}" for t, a, b in diff[:10])
                + (" ..." if len(diff) > 10 else ""))
    txt = level_text("save", rev, chk)
    txt_c = level_text("control", crev, chk_c)
    bad = [f"{t}. More than {LEVEL_DIFF:.0%}: a wrong {opt} or a late {who}"
           for t, c, opt, who in ((txt, chk, "--save-rev", "save"), (txt_c, chk_c, "--control-rev", "control save"))
           if c[2] > LEVEL_DIFF]
    if bad and not args.force:
        raise SystemExit("refill --measure: " + "; ".join(bad) + ". Pass --force to write the table anyway. No "
                         "table written.")
    comment = [f"start_history refill: shortfall of urban-center jobs per state and start owner, measured with "
               f"`refill --measure` from the save {os.path.basename(args.save)} ({sv['date']}) and the control "
               f"{os.path.basename(args.control)} ({ctl['date']}).",
               "uc_lost = control urban-center employment x (1 - jobs a level at the save's rev / at the control's); "
               "farm_room = control subsistence levels x places - employed; u_save, wf_save = the save's unemployed "
               "and workforce; rate_ctl = the control's unemployed / workforce; filled_rev = jobs of the market fill "
               "notes in the save rev's history; refilled_rev = 0 always (measure once: a history with refill levels "
               "is refused).",
               "world lines: the save's building output (subsistence part), input, producer price and the static output "
               "and input of the save rev's history; market and local lines: supply = building output, demand = "
               "max(output x the demand/supply its producer price implies, building input), per market and per "
               "state for local goods.",
               txt, txt_c]
    comment += [f"note: {k}: {v:g}" for k, v in sorted(notes.items())]
    path = args.table or TABLE
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(table_text(rows, goods, comment,
                           {"file": os.path.basename(args.save), "date": sv["date"], "rev": rev},
                           {"file": os.path.basename(args.control), "date": ctl["date"], "rev": crev},
                           args.provisional))
    tot = collections.Counter()
    for r in rows:
        s, v, n = row_need(r)
        tot["static"] += s
        tot["save"] += v
        tot["need"] += n
    print(f"{path}: {len(rows)} rows; save {sv['date']} ({rev[:9]}), control {ctl['date']} ({crev[:9]}); "
          f"static {_k(tot['static'])}, save {_k(tot['save'])}, need {_k(tot['need'])}"
          + (f"; marked {PROVISIONAL}" if args.provisional else ""))
    print(txt)
    print(txt_c)
    return 0


def static_diff_by_state(root, rev, files, rec):
    """{(state, owner): jobs in the tree - jobs in REV's history} over every non-government block (tree recipes)."""
    try:
        old = P.parse_all_at(root, rev)
    except Exception:
        return None
    out = collections.Counter()
    for sign, fs in ((1, files), (-1, old)):
        for bf in fs:
            for r in bf.rows:
                if r.owner and r.building and not rec.info.get(r.building, {}).get("government"):
                    out[(r.state, r.owner)] += sign * r.levels * rec.jobs(r.building, r.pms)
    return {k: v for k, v in out.items() if v}


def funding_effect(plan, path=F.TABLE):
    """Urbanization drift by country against the funding table's record and the predicted urban-center supply per
    market, or None without a funding table."""
    if not os.path.exists(path):
        return None
    rows, meta = F.load_table(path)
    _, _, uc_out, _ = F.recipes(plan.root)
    info = plan.rec.info
    cur = F.static_urbanization(plan.files, info)
    add = collections.Counter()
    for b, n, _, _ in plan.changed():
        add[b.r.owner] += (n - b.r.levels) * info.get(b.r.building, {}).get("urbanization", 0.0)
    rec = meta["urbanization"] or cur
    tags = sorted(t for t, v in add.items() if v)
    drift = [(t, rec.get(t, cur.get(t, 0.0)), cur.get(t, 0.0) + add[t]) for t in tags if rec.get(t, cur.get(t))]
    sup = collections.Counter()
    sup1 = collections.Counter()
    for r in rows:
        s = F.row_supply(r, uc_out)
        base = cur.get(r["tag"], 0.0)
        sup[r["market"]] += s
        sup1[r["market"]] += s * ((base + add[r["tag"]]) / base if base > 0 else 1.0)
    mks = sorted((m for m in sup if abs(sup1[m] - sup[m]) > 1e-9), key=lambda m: -(sup1[m] - sup[m]))
    return {"table": os.path.basename(path), "rev": (meta["rev"] or "")[:9] or None, "drift": drift,
            "markets": [(m, sup[m], sup1[m]) for m in mks]}


def cmd_refill(args, spec_dir=None, overrides_path=None, funding_table=None):
    """spec_dir, overrides_path and funding_table default to this folder's (the tests pass their own)."""
    if args.measure:
        return cmd_measure(args)
    band = tuple(float(x) for x in args.band.split(","))
    if len(band) != 2 or not 0 < band[0] < 1 < band[1]:
        raise SystemExit("refill: --band LOW,HIGH with LOW < 1 < HIGH")
    path = args.table or TABLE
    rows, goods, meta = load_table(path)
    if args.write and meta["provisional"]:
        raise SystemExit(f"refill: {os.path.basename(path)} is marked {PROVISIONAL}; --write is refused. Measure the "
                         "table from a save of this build first (refill --measure ...).")
    root = args.root
    files = P.parse_all(root)
    plan = Plan(root, files, rows, goods, band, args.state_cap, args.block_cap, spec_dir=spec_dir,
                cap_scale=args.cap_scale)
    out = plan.render_files()
    overrides = plan.override_rows(strict=bool(args.write))
    updates, no_spec, added, texts = {}, [], [], {}
    for bld, totals in sorted(plan.spec_totals().items()):
        u, ns, ad = F.spec_updates(totals, plan.spec_dir, building=bld, reason=REASON, source=SOURCE, who="refill",
                                   texts=texts)
        texts.update(u)
        no_spec += [f"{t} ({bld})" for t in ns]
        added += [f"{t} ({bld})" for t in ad]
    updates = texts
    spec_notes = []
    if updates:
        spec_notes.append(f"{len(updates)} spec files change: "
                          + ", ".join(os.path.basename(p)[:-4] for p in sorted(updates)))
    for bld, totals in sorted(plan.spec_totals().items()):
        for t, (n, dist, _) in sorted(totals.items()):
            spec_notes.append(f"{t} {bld}: fixed {n} ({F.distribution_text(dist)})")
    if added:
        spec_notes.append("spec had no row for the building, one is added: " + ", ".join(added))
    if no_spec:
        spec_notes.append("no spec file (nothing to set): " + ", ".join(no_spec))
    ov_path = overrides_path or os.path.join(HERE, "overrides.tsv")
    ov_text, ov_added = F.overrides_text(overrides, open(ov_path, encoding="utf-8", newline="").read())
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
    majors = [t for t in (args.majors or "").split(",") if t]
    sd = None
    if meta.get("save") and meta["save"].get("rev"):
        sd = static_diff_by_state(root, meta["save"]["rev"], files, plan.rec)
        if sd is None:
            plan.log.append(f"static cross-check: the history at {meta['save']['rev'][:9]} cannot be read")
    fe = funding_effect(plan, funding_table or F.TABLE)
    args_txt = (f"band {band[0]:g}-{band[1]:g}, state cap {args.state_cap:g}, block cap {args.block_cap:g}, "
                f"cap scale up to {args.cap_scale:g}"
                f"{', write' if args.write else ', dry run'}")
    nchg = len(plan.changed())
    txt = render(plan, path, meta, args_txt, args.write, overrides, spec_notes, majors, nchg, sd, fe)
    if args.report:
        with open(args.report, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
    if args.json:
        res = {"states": {f"{k[1]} {k[0]}": v for k, v in sorted(plan.states.items())},
               "blocks": [{"tag": b.r.owner, "state": b.r.state, "building": b.r.building, "base": b.base,
                           "added": plan.added.get(b.r.id, 0)} for bl in plan.blocks.values() for b in bl
                          if plan.added.get(b.r.id)],
               "static_diff": {f"{k[1]} {k[0]}": v for k, v in sorted((sd or {}).items())}}
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=1, sort_keys=True)
    print(txt)
    return 0
