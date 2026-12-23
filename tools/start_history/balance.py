"""Start-capacity rule: every traded industrial good's 1946 world supply covers its demand (P1-9 / P1-10b,
econ audit 3 Dec 2026).

  python3 -m tools.start_history balance --save SAVE --save-rev REV [--clamp-rev REF] [--base REF] [--band 0.9,1.1]
         [--goods g1,g2 (also limits the fill)] [--no-fill] [--write] [--report OUT.md] [--json OUT.json]
  python3 -m tools.start_history balance --measure SAVE [--report OUT.md]     # read a save only

SAVE is a debug-mode save from early in a new 1946 game (plain text; the load checks' 1946.10.1 autosave, nine
months in, so prices already include the AI's first construction), made from commit REV. The rule:

1. Demand at base price, from the save. The producer price p of a good is building sales / output over the
   buildings that make only that good (econ_bench's proxy; review-2: this, not the world-hub price, is what
   producers earn). Vanilla's price rule (PRICE_RANGE 0.75, BUY_SELL_DIFF_AT_MAX_FACTOR 2, both unchanged in
   the mod) gives p = 1 + 0.75 (B - S) / min(B, S), so the save's demand/supply ratio at base is
   r = 1 + (p - 1) / 0.75 for p >= 1 and 1 / (1 + (1 - p) / 0.75) below. Total demand D = max(r x output,
   building orders): where inputs are short, the buildings' orders exceed what the averaged producer price
   implies, and the flows (as in the audit's "steel 0.67") are the better reading. The part that is not building
   input (pops, government, exports) is P = D - building input. A good whose building input is under half of D is
   a pop-needs good and only measured.
2. What the history in the tree changes since REV, by the static model: supply and building demand of every
   good from every create_building block x its production methods' recipes (full staffing, no throughput).
   New output = save output x static supply (tree) / static supply (REV); new building demand likewise from
   building input, so PM changes (construction tools, arc furnaces, gas) carry into demand.
3. Rule: a good whose new supply/demand falls outside the band gets ONE world factor that moves it to the
   nearest edge of the band (the smallest change that meets the rule; clamped so the good's supply stays within 0.5-2x of --clamp-rev's: a fixed
   reference such as the CWP2 commit before shares and balance, so a rerun on a newer save cannot re-open the range; a
   good with no supply there, like gas before the shares rule, is clamped against --base) on the levels of every block whose main output (by base value) is that good. Inputs of
   the rescaled producers feed back (steel takes iron and coal), so the factors are solved together by
   fixed-point iteration. Levels move per country by largest remainder; capped resource buildings stop at
   the map cap; explicit locks (locks.tsv) apply.
   Settling: whole levels per country make a good's ratio jump, so a good near a band edge can cycle (oil flipped
   between 0.942, inside, and 0.945, over 1.1, and natural gas crept up to its next level and was cut back, for all
   60 rounds on the 1946.4.1 save). After ten rounds steps are damped (geometric mean); a step that reverses the
   good's last one takes the mean of the last two rounds' factors instead, or holds when the good is inside the band
   and within SETTLE (0.5%) of its last factor. The iteration has settled when no factor moves more than SETTLE (full
   step, except a reversal's averaged step inside the band) and no good is outside its band unless held at its clamp
   (a good outside the band never counts as settled, however small its step), and it keeps the factors of that last
   evaluated round. The log names the goods averaged; if it does not settle in ROUNDS (60), the goods whose step
   reversed in the last REVERSING_ROUNDS (5).

4. Staples (start-balance-staples, 4 Dec 2026; scope_goods below): the traded staple-category goods (grain,
   groceries, fabric, clothes, furniture, paper; not merchant marine, which the port rules size) and the main goods
   of the farms, ranches and plantations (meat, fruit, sugar, coffee, tea, tobacco, wine) are in scope too, so the
   "measured and reported only" in the scope paragraph below no longer covers them; military goods and the other
   luxuries stay measured only.

   military goods (start-balance-military, 5 Dec 2026): small_arms, ammunition and artillery (MILITARY_GOODS; tanks,
   missiles and aircraft stay measured only) are in step 3 too, see "Military goods" below.

Staples were left out at first because two things the static model did not carry decide their balance:

- **Subsistence output.** Subsistence buildings are not in the history (the engine fills a state's arable land
  not used by farms with them) but sell into the market: in the 1946 saves they make ~80% of the world's grain
  and a third of its fabric. The save's output of a good is therefore split: the commercial part moves with the
  static model (history blocks x recipes), the subsistence part stays, plus displacement: a commercial level the
  rule removes frees its workers (levels x jobs x the save's staffing of that building in that country), who go
  to the state's subsistence farms and make their output per worker (the save's, per state and owner); a level
  added takes them back. A state without a subsistence building absorbs nobody.
- **Substitution within pop needs.** Pops split a need (basic food: grain, meat, fruit, groceries, sugar) over
  its goods by weight x market sell-order share, clamped to the entry's min/max_supply_share (vanilla
  00_pop_needs.txt's header): demand follows supply, so a per-good factor that ignored it would overshoot.
  The non-building demand of a good moves with its share of every need it is in: P_new = P_save x M(new) / M(save),
  M = sum over needs of (the need's size in the save's pops: workforce + 0.5 x dependents, times the buy
  package of the pop's wealth) x the good's share at the supplies' base values. World level (the saves give one
  price per good); per-market and per-state substitution supply are not modelled.

With these terms a staple is balanced by the same rule (one world factor, nearest band edge, 0.5-2x clamp,
largest remainder, map caps, locks); the pop-needs exclusion (buildings under half of demand) applies only to
the goods outside this set.

Soft staples (the start-unemployment guard, 5 Dec 2026: the full 0.5 clamp released too many workers at start
once the deposits rule had cut urban centres): a staple's supply stays at least STAPLE_MIN_FACTOR (0.75) of
--clamp-rev's, so its factor is at least 0.75 / moved_before (staple_floor; moved_before = static supply at --base /
at --clamp-rev, as the 0.5-2x clamp divides by it), no country's total levels of a staple fall below that share
of its own levels at --clamp-rev by rounding (per country: 0.75 x levels at --clamp-rev / at --base of the good's
main producers; the map-capacity repair of blocks already over capacity can still cut further), and a staple's band reaches STAPLE_BAND_HI (1.3) at the top, so a glut up to 1.3 is
accepted (staple_band, staple_clamp). Relative to --clamp-rev, a rerun on an already balanced base does not
compound the floor (0.75 x 0.75 = 0.56): it is 1.0 there. The floor is at most 1 (world and per country): it only
limits a cut and never raises levels, even where a country's levels are already below 0.75 of --clamp-rev's (the
map-capacity repair). Other goods are unchanged.

5. Market fill (5 Dec 2026, the start-unemployment guard's fix (a); market_fill below). The world factors
   balance world supply, but a market can still be short of a good its own producers were cut on, while the cut
   workers sit unemployed in its states. After the world factors, every market whose own supply of a traded,
   good is under band[0] of its own demand gets levels of that good's producers back. Goods: only those the world
   factors rule on (fill_goods: in scope and not "measured only", so no pop-needs or luxury good such as consumer
   electronics, automobiles, clippers or tourism, whose price-implied demand a three-month save does not pin down;
   in --goods when given, so --goods limits the fill too), and of those only goods whose world factor is not a cut
   in this run (>= 1) nor relative to --clamp-rev (this run's factor x moved_before >= 1, as the clamp and the
   staple floor count it), not
   at the staple floor, and whose world supply/demand before the fill is not above the band's top, so the fill never
   works against the world factors, and a rerun on an already balanced base (factor 1 there) does not restore the
   goods an earlier run cut. It therefore no longer
   restores a good the factors cut (the glut goods: staples at the floor, groceries, clothes, tools, engines), nor
   one an earlier balance run in --base's history cut (9d9bfe995 carries aluminium and electronics x0.57, lead x0.60,
   copper x0.83, coal x0.84, explosives x0.90, chemicals x0.91 from the deposits branch's balance); it tops up
   markets short of goods the world is not glutted in. On the 1946.4.1 save that leaves ferroalloys, furniture,
   iron, refined fuel, sulfur, tea and wine (paper, at 0.99 of --clamp-rev's supply, is out). Then, per market:
   - market supply after = the save's subsistence output in the market + its other output x the members' static
     output of the good (tree recipes, every row's output of the good, main producer or not, as at the save's
     history; levels after the factors, plus this good's own fills so far) / the same at the save's history;
     market demand = the save's market output x the demand/supply its own producer price implies (the world
     price where it has no single-output sale) x the world model's demand change for the good (1 outside scope);
   - a level goes on an existing, unlocked block of the good's main producers in a member state, labour class L
     first, then M, then K (tools/labour_density/classes.tsv), within the state's map capacity, in the member state
     with the most workers out of work (the save's unemployed there + the workers the world factors released there
     - the jobs they added - jobs of levels already filled), which must hold FILL_STAFF of the level's jobs;
   - levels are added one at a time while the market is under band[0] and the level brings supply nearer to
     band[0] x demand than it was (whole levels, nearest to the edge), and in total at most the market's levels
     of the good after the factors (FILL_MAX: at most double), and, over all markets together, no level takes the
     good's world supply/demand past its band's top (world_room: the room before the fill, top x demand - supply,
     in the good's static output; a rerun on a balanced base, where a good sits just under the top, fills a level
     or two at most: steel +2 in GBR's market);
   - markets and goods are taken in a fixed order (the producers' best class, then market id, then good), so the
     rule is deterministic, and it runs from --base's history, so a rerun on the same base writes the same tree.
   The fill does not iterate with the world factors: its producers' extra inputs and the world supply it adds are
   reported (supply/demand after), not re-balanced. --no-fill skips it. Known behaviours:
   - it can push a market past its band: the last level may overshoot band[0] x demand by up to one level
     (furniture 1.12 in a small market); the world ratio is held under the top by world_room on the good's own
     output only (the level's displacement and inputs are not in it), and is reported after the fill, not re-balanced;
   - it can also push goods it did not fill slightly past their band, through displacement (the filled levels take
     workers back from subsistence) and the filled producers' inputs: glass 1.0999 -> 1.1012 on the 1946.4.1 save
     (glass 1.1013 and plastics 1.1011 with the wider fill before the cumulative test);
   - market supply counts the fills of the good's own main producers only: levels an earlier fill added to another
     good's producer that also makes this good (a by-product row) are not in supply(), so a market can get slightly
     more than band[0] x demand;
   - a market's demand is the save's, scaled by the world model: input demand of the levels earlier fills added
     (paper for furniture, chemicals for explosives, in the same or another market) is not counted;
   - a state needs FILL_STAFF (half) of a level's jobs out of work, but the level takes all its jobs from the
     state's budget, which can therefore go up to half a level's jobs negative (the rest are assumed hired from
     subsistence or other employers);
   - a row the world rule moved (per-country rounding, the map-capacity repair) and the fill brings back to
     exactly its --base level is not rewritten, so it carries no balance note (the notes mark changed rows only);
   - log lines name a market by its owner's tag (the save's market_manager), not the save's market id.

Military goods (MILITARY_BAND 1.0-1.1, own band; --band does not apply to them):

- Demand is the save's orders, not the price-implied r: army upkeep is a fixed order, and the producer price of a
  multi-output building (small arms and artillery) is not a producer price. D = every building's input_goods of the
  good in the save: the army and naval logistics centres and naval fortifications (the government-funded
  buildings, which are not in the history and carry the army upkeep) plus industrial buildings (aircraft
  manufactories). The government part is fixed (P); the industrial part moves with the static model like any
  building input. The save does not separate government orders from the army's: they are the logistics centres'.
  The orders are the buildings' input, i.e. what was ordered, so a shortage does not lower them. There is no pop-needs
  substitution for them and no "buildings under half of demand" exclusion.
- Producers: building_munitions_plants makes ammunition; building_small_arms_manufactories makes small_arms and
  artillery (main good small_arms; artillery has no producers of its own). A multi-output producer has ONE joint
  factor, held by its main good (joint_target): the smallest factor that brings every one of its goods to at least
  the band bottom (1.0), capped so no good passes the top (1.1) where both fit; when they cannot both (the scarcer
  good needs a larger factor than the other's top allows), the band bottom of the scarcer good wins and the other
  sits above the top. Once every good is at its bottom or above and no factor fits, the factor holds; an
  all-inside military good also holds (no other rescaled good consumes military goods, so nothing moves it).
- Everything else is the world rule: the 0.5-2x clamp against --clamp-rev (on the main good's supply), map caps,
  locks, largest remainder per country, the fixed-point iteration (the producers' steel, tools, explosives, lead
  and wood feed back). The market fill (rule 5) still excludes military goods. No per-country or per-tag terms.
- The report adds a military section: orders, output, supply/demand in the save, tree and after, the factor, and a
  per-country table (levels before -> after) for each producer, also in a dry run.

Goods in scope: the industrial category plus wood (construction input), traded (not local), with a producer
price in the save, excluding goods that have no 1946 consumer by design (P1-8: computers, semiconductors,
uranium, rare earths, lithium), fixed-price goods and untraded goods (`tradeable = no`: deposits, sized per market by
`funding`). Luxury goods and military goods other than MILITARY_GOODS are measured and
reported only: their imbalance is a pop-needs / recipe question (P1-1, P1-2, P1-12), not start capacity.
"""
from __future__ import annotations

import collections
import json
import math
import os
import re

from . import parse as P
from . import emit as E
from . import locks as L
from . import gamedata as GD
from .shares import _locked, _largest_remainder

PRICE_RANGE = 0.75
NO_CONSUMER = {"computers", "semiconductors", "uranium", "rare_earth_elements", "lithium"}
# a service sold to buildings, sized by the services rules (P1-3, P1-14), not a start-capacity good
SERVICES = {"professional_services"}
MIN_BUILDING_SHARE = 0.5
EXTRA = {"wood"}
CLAMP = (0.5, 2.0)
# staples: shipping capacity is sized by the port rules, not here
STAPLE_EXCLUDE = {"merchant_marine"}
# military goods (start-balance-military, 5 Dec 2026): in the world rule with their own band; demand is the save's
# orders (army upkeep is a fixed order), not price-implied; producers of several of them take one joint factor
MILITARY_GOODS = ("small_arms", "ammunition", "artillery")
MILITARY_BAND = (1.0, 1.1)
# staples, soft (start-unemployment guard): a staple's levels are cut
# to no less than x0.75 (not the 0.5 clamp), and a glut up to supply/demand 1.3 is accepted (band's top edge for
# staples); the cuts released ~33M employed workers at start, most of them into unemployment or subsistence
STAPLE_MIN_FACTOR = 0.75
STAPLE_BAND_HI = 1.3
# rule 5, market fill (module docstring): labour-density classes in order of preference, the most a market's levels of
# a good may grow, the categories left out, and the share of a level's jobs its state must have out of work
FILL_CLASSES = ("L", "M", "K")
FILL_MAX = 2.0
FILL_EXCLUDE_CATEGORIES = {"military"}
FILL_STAFF = 0.5
# the iteration has settled when no factor moves more than this share in a round (oscillation damping: solve)
SETTLE = 0.005
ROUNDS = 60
# the "still reversing" log line names the goods whose step reversed in this many final rounds
REVERSING_ROUNDS = 5
DEPENDENT_CONSUMPTION_RATIO = 0.5      # vanilla define (unchanged in the mod): dependents' share of a pop's needs


def goods_table(root):
    s = open(os.path.join(root, "common/goods/00_goods.txt"), encoding="utf-8-sig").read()
    out = []
    for m in re.finditer(r"^(\w+) = \{(.*?)^\}", s, re.M | re.S):
        b = m.group(2)
        out.append({"good": m.group(1), "cost": float(re.search(r"cost = ([\d.]+)", b).group(1)),
                    "category": (re.search(r"category = (\w+)", b) or [None, None])[1],
                    "local": bool(re.search(r"local = yes", b)), "fixed": "fixed_price" in b,
                    "tradeable": not re.search(r"tradeable\s*=\s*no", b)})
    return out


def in_scope(g):
    # an untraded good (deposits: bank funding, sized per market by funding.py) has no world balance to set
    return ((g["category"] == "industrial" or g["good"] in EXTRA) and not g["local"] and not g["fixed"]
            and g.get("tradeable", True) and g["good"] not in NO_CONSUMER and g["good"] not in SERVICES)


def staple_goods(root, goods, files=None):
    """The staples in scope: traded staple-category goods (not STAPLE_EXCLUDE) plus the main goods of the history's
    rural buildings (farms, ranches, plantations; gamedata.Caps.rural, subsistence excluded)."""
    files = files if files is not None else P.parse_all(root)
    out = {g["good"] for g in goods if g["category"] == "staple" and not g["local"] and not g["fixed"]
           and g.get("tradeable", True) and g["good"] not in STAPLE_EXCLUDE}
    rural = GD.Caps(root).rural
    m = Model(root, files)
    for bf in files:
        for r in bf.rows:
            if r.building in rural and r.levels > 0:
                g = m.main_good(r.building, r.pms)
                if g:
                    out.add(g)
    return out - STAPLE_EXCLUDE


def scope_goods(root, goods, files=None):
    """(goods in scope, staples): in_scope's goods plus the staples and MILITARY_GOODS; an untraded good is never a
    staple."""
    st = staple_goods(root, goods, files)
    tradeable = {g["good"] for g in goods if g.get("tradeable", True) and not g["local"] and not g["fixed"]
                 and g["good"] not in NO_CONSUMER and g["good"] not in SERVICES}
    st &= tradeable
    mil = {g["good"] for g in goods if g["good"] in MILITARY_GOODS and g.get("tradeable", True)
           and not g["local"] and not g["fixed"]}
    return {g["good"] for g in goods if in_scope(g)} | st | mil, st


def staple_band(g, band, staples):
    """The band a good is balanced to: MILITARY_BAND for a military good, a staple's top edge is STAPLE_BAND_HI (soft
    staples), others' --band."""
    if g in MILITARY_GOODS:
        return MILITARY_BAND
    return (band[0], max(band[1], STAPLE_BAND_HI)) if g in staples else band


def staple_floor(moved_before=1.0):
    """A staple's lowest factor (soft staples): STAPLE_MIN_FACTOR of its supply at --clamp-rev, so relative to the
    clamp reference as the 0.5-2x clamp is (moved_before = static supply at --base / at --clamp-rev): a rerun on an
    already balanced base cannot compound the floor (0.75 x 0.75 = 0.56). At most 1: the floor only limits a cut, it
    never raises levels (a country the map-capacity repair took below 0.75 of --clamp-rev, FRA sugar at 0.571 of it,
    would otherwise get a floor of 1.31 on a rerun)."""
    f = STAPLE_MIN_FACTOR / moved_before if moved_before > 0 else STAPLE_MIN_FACTOR
    return min(1.0, f)


def staple_clamp(g, lo, hi, staples, moved_before=1.0):
    """A staple's lowest factor is staple_floor (soft staples: no staple's supply cut below x0.75 of --clamp-rev's),
    on top of the 0.5-2x clamp against --clamp-rev; others keep the clamp."""
    return (max(lo, staple_floor(moved_before)), hi) if g in staples else (lo, hi)


# ---------------------------------------------------------------- pop needs (substitution)

def pop_needs(root):
    """{need: [(good, weight, max_supply_share, min_supply_share)]} (defaults 1, 1, 0 as a single-good need)."""
    s = open(os.path.join(root, "common/pop_needs/00_pop_needs.txt"), encoding="utf-8-sig").read()
    s = re.sub(r"#[^\n]*", "", s)
    out = {}
    for m in re.finditer(r"^(\w+) = \{(.*?)^\}", s, re.M | re.S):
        ents = []
        for e in re.finditer(r"entry = \{(.*?)\}", m.group(2), re.S):
            b = e.group(1)
            num = lambda k, d: float(re.search(k + r" = ([\d.]+)", b).group(1)) if re.search(k + r" = ([\d.]+)", b) else d
            ents.append((re.search(r"goods = (\w+)", b).group(1), num("weight", 1.0), num("max_supply_share", 1.0),
                         num("min_supply_share", 0.0)))
        out[m.group(1)] = ents
    return out


def buy_packages(root):
    """{wealth level: {need: amount}}."""
    s = open(os.path.join(root, "common/buy_packages/00_buy_packages.txt"), encoding="utf-8-sig").read()
    s = re.sub(r"#[^\n]*", "", s)
    out = {}
    for m in re.finditer(r"^wealth_(\d+) = \{(.*?)^\}", s, re.M | re.S):
        out[int(m.group(1))] = {k: float(v) for k, v in re.findall(r"(popneed_\w+) = ([\d.]+)", m.group(2))}
    return out


def need_index(needs, mass, value):
    """{good: sum over needs of mass[need] x the good's share of the need}, shares by weight x clamped sell share
    (value: {good: supply at base value})."""
    M = collections.Counter()
    for n, ents in needs.items():
        if not mass.get(n):
            continue
        tot = sum(value.get(g, 0.0) for g, *_ in ents)
        eff = {}
        for g, w, mx, mn in ents:
            sh = value.get(g, 0.0) / tot if tot > 0 else 0.0
            eff[g] = w * min(mx, max(mn, sh))
        z = sum(eff.values())
        if z <= 0:
            continue
        for g, e in eff.items():
            M[g] += mass[n] * e / z
    return M


# ---------------------------------------------------------------- save

def read_save(path, goods, root=None):
    """Producer prices, outputs and inputs per good from a save. With root (the mod, for building groups, pop needs
    and buy packages): also the subsistence buildings' output (total, and per worker by (state, owner)), employees
    and throughput by (owner, building), and the size of each pop need in the save's pops."""
    from tools.econ_bench.save import read_text, top_section, db_entries, field, fnum, sub_block
    text = read_text(path)
    G = [g["good"] for g in goods]
    cost = {g["good"]: g["cost"] for g in goods}
    out, inp = collections.Counter(), collections.Counter()
    sales, sq = collections.Counter(), collections.Counter()
    inb = collections.defaultdict(collections.Counter)
    out_subs = collections.Counter()
    subs_state = collections.defaultdict(lambda: [0.0, collections.Counter()])   # (state, owner) -> [employees, out]
    emp = collections.Counter()           # "owner|building" -> employees
    tp = collections.defaultdict(lambda: [0.0, 0.0])   # "owner|building" -> [sum levels x throughput, sum levels]
    bi = GD.building_info(root) if root else {}
    tag_of, region_of, mk_of = {}, {}, {}
    per_market = collections.defaultdict(lambda: [0.0, 0.0, 0.0])   # (market, good) -> [output, single sales, qty]
    subs_market = collections.Counter()   # (market, good) -> subsistence buildings' output
    unemployed = collections.Counter()    # "state|owner" -> unemployed workforce (pop_statistics)
    if root:
        for cid, b in db_entries(top_section(text, "country_manager")):
            t = field(b, "definition")
            if t:
                tag_of[cid] = t.strip('"')
                mk_of[tag_of[cid]] = field(b, "market")
        for sid, b in db_entries(top_section(text, "states")):
            region_of[sid] = ((field(b, "region") or "").strip('"'), tag_of.get(field(b, "country")))
            if region_of[sid][1]:
                unemployed["|".join(region_of[sid])] += fnum(sub_block(b, "pop_statistics"),
                                                             "population_unemployed_workforce", 2)
    date = None
    m = re.search(r"^\s*game_date=([\d.]+)", text[:5000], re.M)
    if m:
        date = m.group(1)
    for _, b in db_entries(top_section(text, "building_manager")):
        bt = field(b, "building")
        if not bt:
            continue
        bt = bt.strip('"')
        outs = [(G[int(g)], float(v)) for g, v in re.findall(r"(\d+)=\{\s*value=([\d.eE+-]+)", sub_block(b, "output_goods"))]
        for g, v in re.findall(r"(\d+)=\{\s*value=([\d.eE+-]+)", sub_block(b, "input_goods")):
            inp[G[int(g)]] += float(v)
            inb[G[int(g)]][bt] += float(v)
        for g, v in outs:
            out[g] += v
        s = fnum(b, "goods_sales")
        pos = [(g, v) for g, v in outs if v > 0]
        if len(pos) == 1 and s > 0:
            sales[pos[0][0]] += s
            sq[pos[0][0]] += pos[0][1]
        if root:
            st, tag = region_of.get(field(b, "state", default=""), (None, None))
            mk_out_sales(per_market, mk_of.get(tag, tag), outs, s)
            e, lv = fnum(b, "previous_staffing"), fnum(b, "levels")
            if tag:
                emp[f"{tag}|{bt}"] += e
                x = tp[f"{tag}|{bt}"]
                x[0] += lv * fnum(b, "throughput", default=1.0)
                x[1] += lv
            if bi.get(bt, {}).get("subsistence"):
                for g, v in outs:
                    out_subs[g] += v
                    subs_market[(mk_of.get(tag, tag), g)] += v
                if tag:
                    y = subs_state[f"{st}|{tag}"]
                    y[0] += e
                    for g, v in outs:
                        y[1][g] += v
    price = {g: sales[g] / sq[g] / cost[g] for g in sq if sq[g] > 0}
    market = {}
    for _, b in db_entries(top_section(text, "country_manager")):
        tag, mk = field(b, "definition"), field(b, "market")
        if tag and mk is not None:
            market[tag] = mk
    res = {"date": date, "out": dict(out), "inp": dict(inp), "price": price, "single_qty": dict(sq),
           "inp_by": {g: dict(c) for g, c in inb.items()}, "market": market}
    if root:
        pkg = buy_packages(root)
        mass = collections.Counter()
        for _, b in db_entries(top_section(text, "pops")):
            w = field(b, "wealth")
            if w is None:
                continue
            n = fnum(b, "workforce") + DEPENDENT_CONSUMPTION_RATIO * fnum(b, "dependents")
            for need, a in pkg.get(int(float(w)), {}).items():
                mass[need] += n * a
        res["demand_base"] = market_demand(per_market, price, cost)
        res.update({"out_subs": dict(out_subs), "employees": dict(emp),
                    "throughput": {k: v[0] / v[1] for k, v in tp.items() if v[1] > 0},
                    "save_levels": {k: v[1] for k, v in tp.items()},
                    "subs_per_worker": {k: {g: v / y[0] for g, v in y[1].items()} for k, y in subs_state.items()
                                        if y[0] > 0},
                    "need_mass": dict(mass), "unemployed": dict(unemployed),
                    # per market (rule 5, market fill): "market|good" -> [output, single-output sales, their qty]
                    "per_market": {f"{mk}|{g}": list(v) for (mk, g), v in per_market.items() if mk is not None},
                    "subs_market": {f"{mk}|{g}": v for (mk, g), v in subs_market.items() if mk is not None},
                    # market id -> its owner's tag (log lines name a market by it)
                    "market_owner": {mid: tag_of[field(b, "owner")] for mid, b in
                                     db_entries(top_section(text, "market_manager")) if field(b, "owner") in tag_of}})
    return res


def mk_out_sales(per_market, mk, outs, sales):
    """Per market: every building's output, and sales / quantity of the single-output ones (the market's price)."""
    pos = [(g, v) for g, v in outs if v > 0]
    for g, v in pos:
        per_market[(mk, g)][0] += v
    if len(pos) == 1 and sales > 0:
        per_market[(mk, pos[0][0])][1] += sales
        per_market[(mk, pos[0][0])][2] += pos[0][1]


def market_demand(per_market, world_price, cost):
    """{good: demand at base} summed over markets: each market's output x the demand/supply its own producer price
    implies (the world price where the market has no single-output sale). Markets differ: in the 1946.9 save the
    big grain markets sat at the -75% floor (USA, FRA, HND 0.25-0.27) while the world quantity-weighted price read
    0.47, so the world price alone understates a glut. A market at the floor implies 2.0, a lower bound."""
    D = collections.Counter()
    for (mk, g), (q, sl, sq) in per_market.items():
        p = sl / sq / cost[g] if sq > 0 else world_price.get(g)
        if p is not None and q > 0:
            D[g] += q * implied_ratio(p)
    return dict(D)


def implied_ratio(p):
    """Demand/supply at base price implied by a producer price (vanilla's linear price rule)."""
    if p >= 1:
        return 1 + (p - 1) / PRICE_RANGE
    return 1 / (1 + (1 - p) / PRICE_RANGE)


# ---------------------------------------------------------------- static model

class Model:
    def __init__(self, root, files):
        self.pms, self.groups, self.blds = GD.production_methods(root)
        self.files = files
        self.cost = {g["good"]: g["cost"] for g in goods_table(root)}

    def eff(self, row_building, pms):
        out = []
        for g in self.blds.get(row_building, []):
            gp = self.groups.get(g, [])
            sel = [p for p in pms if p in gp]
            out += sel[:1] or ([GD.default_pm(gp)] if gp else [])
        return out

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
        return max(outs, key=lambda g: outs[g] * self.cost.get(g, 0))

    def flows(self, levels=None):
        """(supply, demand) Counters; levels: optional {row.id: levels} overriding history levels."""
        S, D = collections.Counter(), collections.Counter()
        for bf in self.files:
            for r in bf.rows:
                lv = levels.get(r.id, r.levels) if levels else r.levels
                if lv <= 0 or not r.building:
                    continue
                ins, outs = self.recipe(r.building, r.pms)
                for g, a in ins.items():
                    D[g] += a * lv
                for g, a in outs.items():
                    S[g] += a * lv
        return S, D


def clamp_level_units(root, rev, files):
    """{row.id: levels} of --clamp-rev's history in the tree's level units, or None. The clamp model reads REV's
    history with the tree's recipes, which is right for a unit change paired on both sides (crude x2.5 with its
    demand) but not for one paired with the history: labour density (tools/labour_density/factors.tsv, generated)
    multiplies a building's goods a level by f and divides its 1946 levels by f, so a REV before that rule is
    counted at levels / f (output-equivalent), not as a supply move of x f."""
    rel = os.path.join("tools", "labour_density", "factors.tsv")
    path = os.path.join(root, rel)
    if not os.path.exists(path):
        return None
    import subprocess
    if subprocess.run(["git", "-C", root, "cat-file", "-e", f"{rev}:{rel}"], capture_output=True).returncode == 0:
        return None   # REV already carries the rule
    f = {}
    head = None
    for ln in open(path, encoding="utf-8"):
        if not ln.strip() or ln.startswith("#"):
            continue
        cols = ln.rstrip("\n").split("\t")
        if head is None:
            head = cols
            continue
        r = dict(zip(head, cols))
        f[r["building"]] = float(r["f"])
    return {r.id: r.levels / f[r.building] for bf in files for r in bf.rows if r.building in f}


# ---------------------------------------------------------------- rule

def row_jobs(m, r):
    """Jobs a level of a history row under its production methods (static recipes of model m)."""
    return sum(m.pms[p]["jobs"] for p in m.eff(r.building, r.pms) if p in m.pms)


def fill_classes(root):
    """{building: labour-density class} from tools/labour_density/classes.tsv (L labour-heavy, M, K capital-heavy)."""
    path = os.path.join(root, "tools", "labour_density", "classes.tsv")
    out, head = {}, None
    if not os.path.exists(path):
        return out
    for line in open(path, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        cols = line.rstrip("\n").split("\t")
        if head is None:
            head = cols
            continue
        r = dict(zip(head, cols))
        out[r["building"]] = r["class"]
    return out


def _mkey(mk):
    """Sort key of a save's market id (numeric ids in number order)."""
    s = str(mk)
    return (0, int(s), s) if s.isdigit() else (1, 0, s)


def fill_goods(factor, staples, moved_before, ratio=None, band=(0.9, 1.1)):
    """The goods rule 5 may fill: those the world factors rule on (factor's keys: in scope, not measured only, in
    --goods) whose factor is not a cut (>= 1), neither this run's nor the cumulative one relative to --clamp-rev
    (factor x moved_before, as the clamp and the staple floor count it), that are not at the staple floor, and whose world supply/demand before the fill (ratio:
    {good: ratio}) is not above the band's top (staple_band), so the fill never works against the world factors: a
    rerun on an already balanced base, where this run's factor is 1, does not restore what an earlier run cut."""
    ratio = ratio or {}
    out = set()
    for g, f in factor.items():
        mb = moved_before.get(g, 1.0)
        if f < 1 - 1e-9 or f * mb < 1 - 1e-9:
            continue
        if g in staples and f <= staple_floor(mb) + 1e-9:
            continue
        if g in ratio and ratio[g] > staple_band(g, band, staples)[1]:
            continue
        out.add(g)
    return out


def market_fill(save, m0, m1, levels, band, root, goods, staff, is_locked, caps, d_scale, log, eligible=None,
                world_room=None):
    """Rule 5 (module docstring). Returns ({row.id: levels added}, [(market, good, levels, jobs, ratio after)]).
    levels: {row.id: levels} after the world factors (rows absent keep their history levels); not changed here.
    eligible: the goods it may fill (fill_goods); None, every traded non-military good (tests only).
    world_room: {good: static output (tree recipes) the fill may add in all markets together before the good's world
    supply/demand passes its band's top}; a good absent from it is not limited."""
    per = save.get("per_market") or {}
    if not per:
        return {}, []
    mk_name = {str(k): v for k, v in (save.get("market_owner") or {}).items()}
    cls = fill_classes(root)
    gtab = {g["good"]: g for g in goods}
    mk_of = {t: str(m) for t, m in save.get("market", {}).items() if m is not None}
    subs_mk = save.get("subs_market", {})
    cost = m1.cost

    def lv(r):
        return levels.get(r.id, r.levels)

    # producers: rows whose main good (by base value) is g, by market; jobs a level per row
    prod = collections.defaultdict(lambda: collections.defaultdict(list))   # good -> market -> [(bf, r)]
    budget = collections.Counter()                                           # "state|owner" -> workers out of work
    for k, u in save.get("unemployed", {}).items():
        budget[k] += u
    for bf in m1.files:
        for r in bf.rows:
            if not r.building or not r.owner or r.levels <= 0:
                continue
            g = m1.main_good(r.building, r.pms)
            if g and r.owner in mk_of:
                prod[g][mk_of[r.owner]].append((bf, r))
            dl = r.levels - lv(r)
            if dl:
                # released (+) or taken (-) by the world factors, at the save's staffing of the building
                budget[f"{r.state}|{r.owner}"] += dl * row_jobs(m1, r) * staff.get(f"{r.owner}|{r.building}", 1.0)
    out0 = collections.Counter()      # (market, good) -> static output at the save's history (m0), every row
    for bf in m0.files:
        for r in bf.rows:
            if r.building and r.owner in mk_of and r.levels > 0:
                _, o = m0.recipe(r.building, r.pms)
                for g, v in o.items():
                    out0[(mk_of[r.owner], g)] += v * r.levels
    out1 = collections.Counter()      # the same after the world factors (m1, every row, main producer or not)
    for bf in m1.files:
        for r in bf.rows:
            if r.building and r.owner in mk_of and lv(r) > 0:
                _, o = m1.recipe(r.building, r.pms)
                for g, v in o.items():
                    out1[(mk_of[r.owner], g)] += v * lv(r)
    used = caps.usage(m1.files, levels)
    add = collections.Counter()
    out_lv = {}                       # row id -> output of its main good a level (tree recipes)

    def per_level(r, g):
        if r.id not in out_lv:
            out_lv[r.id] = m1.recipe(r.building, r.pms)[1][g]
        return out_lv[r.id]

    cands = []
    for key, (q, sl, sq) in per.items():
        mk, g = key.rsplit("|", 1)
        gi = gtab.get(g)
        if (q <= 0 or not gi or not gi.get("tradeable", True) or gi["local"] or gi["fixed"] or g in NO_CONSUMER
                or g in SERVICES or gi["category"] in FILL_EXCLUDE_CATEGORIES or out0.get((mk, g), 0) <= 0
                or (eligible is not None and g not in eligible)):
            continue
        rows = prod.get(g, {}).get(mk, [])
        ranks = [FILL_CLASSES.index(cls[r.building]) for _, r in rows if cls.get(r.building) in FILL_CLASSES]
        if not ranks:
            continue
        p = sl / sq / cost[g] if sq > 0 else save["price"].get(g)
        if p is None:
            continue
        cands.append((min(ranks), _mkey(mk), g, mk, q, implied_ratio(p)))
    done = []
    world_add = collections.Counter()     # good -> static output added by the fill so far, all markets
    for _, _, g, mk, q, r_dem in sorted(cands):
        rows = prod[g][mk]
        qs = min(q, subs_mk.get(f"{mk}|{g}", 0.0))
        demand = q * r_dem * d_scale.get(g, 1.0)
        target = band[0] * demand

        def supply():
            # every row's output of g in the market (out1, as out0 counts it) plus the levels filled so far
            o = out1[(mk, g)] + sum(per_level(r, g) * add[r.id] for _, r in rows)
            return qs + (q - qs) * o / out0[(mk, g)]
        lv_mk = sum(lv(r) for _, r in rows)
        n_max = int((FILL_MAX - 1) * lv_mk)
        # candidate blocks: existing (levels > 0 after the factors), unlocked, a labour class; best class first
        elig = sorted(((FILL_CLASSES.index(cls[r.building]), r) for bf, r in rows
                       if lv(r) > 0 and cls.get(r.building) in FILL_CLASSES and not is_locked(bf, r)
                       and per_level(r, g) > 0), key=lambda x: (x[0], x[1].id))
        n_add = jobs = 0
        sup = supply()
        while sup < target and n_add < n_max:
            best = None
            for c, r in elig:
                if best is not None and c > best[0][0]:
                    break       # a better class was found: K never before M, M never before L
                jl = row_jobs(m1, r)
                b = budget[f"{r.state}|{r.owner}"]
                if jl <= 0 or b < FILL_STAFF * jl:
                    continue
                k = caps.key(r.state, r.owner, r.building)
                if k is not None and used[k] >= caps.cap(k):
                    continue
                gain = (q - qs) * per_level(r, g) / out0[(mk, g)]
                if sup + gain - target >= target - sup:
                    continue    # the level would overshoot the edge by more than the shortfall it closes
                if world_room is not None and g in world_room and world_add[g] + per_level(r, g) > world_room[g]:
                    continue    # the level would take the good's world supply/demand past its band's top
                kk = (c, -b, -(lv(r) + add[r.id]), r.state, r.owner, r.id)
                if best is None or kk < best[0]:
                    best = (kk, r, jl, k, gain)
            if best is None:
                break
            _, r, jl, k, gain = best
            add[r.id] += 1
            world_add[g] += per_level(r, g)
            budget[f"{r.state}|{r.owner}"] -= jl
            if k is not None:
                used[k] += 1
            n_add += 1
            jobs += jl
            sup = supply()
        if n_add:
            done.append((mk, g, n_add, jobs, sup / demand))
            name = f"{mk_name[mk]}'s market" if mk in mk_name else f"market {mk}"
            log.append(f"market fill: {name} {g} +{n_add} levels, {jobs / 1e3:.0f}k jobs "
                       f"(market supply/demand {sup / demand:.2f} after)")
    for bf in m1.files:
        for r in bf.rows:
            if add.get(r.id):
                assert not is_locked(bf, r) and lv(r) > 0, r.id
    return dict(add), done


def joint_target(cur, ratios, band):
    """A joint producer's one factor (military goods): ratios are the supply/demand of each good it makes, cur the
    factor that produced them. The factors that bring each good into the band are [cur x lo / r, cur x hi / r]; the
    joint one must lie in the intersection [A, B], A = the smallest factor that lifts every good to the band's bottom,
    B = the largest that keeps every good under its top. Outside [A, B] it goes to the nearest edge; inside it holds
    (military goods do not relax toward 1 as other goods do: nothing else rescaled consumes them, and relaxing would
    chase the band's bottom across whole levels); with no intersection (A > B) the band bottom of the scarcest good
    wins: A."""
    A = max(cur * band[0] / r for r in ratios)
    B = min(cur * band[1] / r for r in ratios)
    if A > B:
        return A
    if cur < A:
        return A
    if cur > B:
        return B
    return cur


def solve(save, m0, m1, scope, band, root, base, log, mc=None, staples=frozenset(), ruled=None, fill=True):
    """Factors per good and new levels per row id (tree model m1). ruled: the goods that get a factor (--goods;
    default every good in scope); the other goods in scope are predicted at factor 1."""
    ruled = scope if ruled is None else ruled
    S0, D0 = m0.flows()
    locks = L.load_locks()
    blame = L.Blame(root, base)
    prod = collections.defaultdict(list)       # good -> [(bf, row)]
    for bf in m1.files:
        for r in bf.rows:
            if not r.building or r.levels <= 0 or not r.owner:
                continue
            g = m1.main_good(r.building, r.pms)
            if g in ruled:
                prod[g].append((bf, r))
    # P: non-building demand from the save, constant through the iteration
    pop = {}
    bld_inp = {}        # military goods: the building input that follows the static model (not government orders)
    gov = {b for b, i in GD.building_info(root).items() if i["government"]}
    for g in sorted(scope):
        q = save["out"].get(g, 0)
        if g in MILITARY_GOODS:
            # demand = the save's orders: army upkeep (logistics centres, naval fortifications: government-funded
            # buildings, not in the history) is fixed; other buildings' input moves with the static model
            by = save.get("inp_by", {}).get(g, {})
            fixed = sum(v for b, v in by.items() if b in gov)
            bld_inp[g] = sum(v for b, v in by.items() if b not in gov)
            if q > 0 and fixed + bld_inp[g] > 0:
                pop[g] = fixed
            else:
                log.append(f"{g}: no output or no orders in the save; measured only")
            continue
        if g not in save["price"] or q <= 0:
            continue
        d = save["demand_base"][g] if g in save.get("demand_base", {}) else implied_ratio(save["price"][g]) * q
        i = save["inp"].get(g, 0)
        # building orders can exceed the price-implied total where inputs are short; then pops count as 0
        if g not in staples and i < MIN_BUILDING_SHARE * max(d, i):
            log.append(f"{g}: buildings take {i / max(d, i):.0%} of demand; a pop-needs good, measured only")
            continue
        pop[g] = max(0.0, d - i)
    # joint producers: a producer's military goods share one factor, held by its main good (small arms makes small
    # arms and artillery); the others follow it and have no factor of their own
    joint = {}
    for g, rows_ in prod.items():
        if g in MILITARY_GOODS and g in pop:
            mem = {g}
            for bf, r in rows_:
                mem |= {o for o in m1.recipe(r.building, r.pms)[1] if o in MILITARY_GOODS and o in pop}
            if len(mem) > 1:
                joint[g] = sorted(mem, key=lambda x: (x != g, x))
    follower = {o: g for g, mem in joint.items() for o in mem[1:]}
    factor = {g: 1.0 for g in pop if g in ruled and g not in follower}
    # supply already moved since the clamp reference (mc: --clamp-rev's history with the tree's recipes, in the tree's
    # level units (clamp_level_units); default the
    # save's commit): the clamp is on the total, so reruns cannot compound it
    S1_pre, _ = m1.flows()
    Sc, _ = (mc or m0).flows(getattr(mc, "unit_levels", None) if mc else None)
    moved_before = {g: (S1_pre[g] / Sc[g]) if Sc[g] and S1_pre[g] else 1.0 for g in pop}
    # the same per country for the staples' per-country floor, on levels: (owner, good) -> levels of the good's main
    # producers at --base / at the clamp reference (its unit levels), so the floor is the country's own 0.75 of then
    lv_b, lv_c = collections.Counter(), collections.Counter()
    for m_, ul, acc in ((m1, None, lv_b), (mc or m0, getattr(mc, "unit_levels", None) if mc else None, lv_c)):
        for bf in m_.files:
            for r in bf.rows:
                n = ul.get(r.id, r.levels) if ul else r.levels
                if r.building and r.owner and n > 0:
                    g = m_.main_good(r.building, r.pms)
                    if g in staples:
                        acc[(r.owner, g)] += n
    moved_tag = {k: lv_b[k] / lv_c[k] for k in lv_b if lv_c.get(k, 0) > 0}
    levels = {}
    caps = GD.Caps(root)
    market = save.get("market", {})
    locked_cache = {}

    def is_locked(bf, r):
        if r.id not in locked_cache:
            locked_cache[r.id] = (not r.canonical) or _locked(bf, r, blame, locks)
        return locked_cache[r.id]

    # goods whose producers draw on a map capacity: rescaled even at factor 1 when a block is over its cap
    over0 = {k for k, _, _ in caps.violations(m1.files)}
    unplaced = {}
    moves = {}      # good -> {owner: levels moved in (+) or out (-) by the excess spread across borders}

    def apply():
        lv = {}
        used = caps.usage(m1.files)
        for g, rows in prod.items():
            f = factor.get(g, 1.0)
            free = [(bf, r) for bf, r in rows if not is_locked(bf, r)]
            capped = [(bf, r) for bf, r in free if caps.key(r.state, r.owner, r.building) is not None]
            if abs(f - 1) < 1e-9 and not any(caps.key(r.state, r.owner, r.building) in over0 for _, r in capped):
                continue
            # 1. the world factor per country, largest remainder (as before)
            want = {}
            want0 = {}
            by_tag = collections.defaultdict(list)
            for bf, r in free:
                by_tag[r.owner].append((bf, r))
            for tag, rs in by_tag.items():
                tot = sum(r.levels for _, r in rs)
                n_tot = int(round(tot * f))
                fc = f
                if g in staples:
                    # soft staples: no country's levels fall below the floor by rounding; the floor is relative to
                    # --clamp-rev (staple_floor of the country's own levels then), so reruns do not compound it
                    n_fl = math.ceil(tot * staple_floor(moved_tag.get((tag, g), 1.0)) - 1e-9)
                    if n_fl > n_tot:
                        # spread the floor's total itself: largest remainder adds at most one level a row, so rows
                        # scaled by f could not reach it (CZH groceries came out 89 for a floor of 90)
                        n_tot, fc = n_fl, n_fl / tot
                new = _largest_remainder([r.levels * fc for _, r in rs], n_tot)
                for (bf, r), n in zip(rs, new):
                    want[r.id] = max(1, n)
                    want0[r.id] = (r.owner, max(1, n))
            # 2. no block above its state's map capacity (the owner's share of a split region; arable land is
            #    shared with the state's farms): the excess is collected per market
            excess = collections.Counter()
            for bf, r in free:
                n = want[r.id]
                k = caps.key(r.state, r.owner, r.building)
                if k is not None:
                    room = caps.cap(k) - (used[k] - r.levels)
                    if n > room:
                        excess[market.get(r.owner, r.owner)] += n - max(0, room)
                        n = max(0, room)
                    used[k] += n - r.levels
                lv[r.id] = n
            # 3. the excess goes to the same good's other capped blocks with spare capacity, same market first,
            #    then the world, in proportion to their spare capacity
            def spread(cands, amount):
                spare = {}
                for _, r in cands:
                    k = caps.key(r.state, r.owner, r.building)
                    sp = caps.cap(k) - used[k]
                    if sp > 0 and lv[r.id] > 0:
                        spare[r.id] = (r, k, sp)
                tot = sum(sp for _, _, sp in spare.values())
                if tot <= 0 or amount <= 0:
                    return amount
                give = min(amount, tot)
                ids = list(spare)
                alloc = _largest_remainder([give * spare[i][2] / tot for i in ids], give)
                for i, a in zip(ids, alloc):
                    r, k, sp = spare[i]
                    a = min(a, caps.cap(k) - used[k])
                    lv[i] += a
                    used[k] += a
                    give -= a
                return amount - (min(amount, tot) - give)
            left = 0
            for mk, e in sorted(excess.items(), key=lambda kv: str(kv[0])):
                left += spread([(bf, r) for bf, r in capped if market.get(r.owner, r.owner) == mk], e)
            if left:
                left = spread(capped, left)
            unplaced[g] = left
            mv = collections.Counter()
            for i, (own, n) in want0.items():
                mv[own] += lv[i] - n
            moves[g] = {o: d for o, d in sorted(mv.items()) if d}
        return lv

    # staples' model terms (module docstring): subsistence output and displacement, substitution within pop needs
    subs_out = save.get("out_subs", {})
    spw = save.get("subs_per_worker", {})
    mass = save.get("need_mass", {})
    needs = pop_needs(root) if mass else {}
    cost = m1.cost
    # staffing of a building in a country: the save's employees / (the save's levels x the history's jobs a level)
    static_jobs, static_lv = collections.Counter(), collections.Counter()
    for bf in m0.files:
        for r in bf.rows:
            if r.building and r.owner and r.levels > 0:
                static_jobs[f"{r.owner}|{r.building}"] += r.levels * row_jobs(m0, r)
                static_lv[f"{r.owner}|{r.building}"] += r.levels
    save_lv = save.get("save_levels", {})
    staff = {}
    for k, v in static_jobs.items():
        jl = v / static_lv[k]
        n = save_lv.get(k, static_lv[k]) * jl
        if n > 0:
            staff[k] = min(1.0, save.get("employees", {}).get(k, 0.0) / n)

    def displaced(lv):
        """Subsistence output gained (+) or lost (-) per good when the rule removes (adds) commercial levels."""
        d = collections.Counter()
        for rows in prod.values():
            for _, r in rows:
                dl = lv.get(r.id, r.levels) - r.levels
                per = spw.get(f"{r.state}|{r.owner}") if dl else None
                if not per:
                    continue
                w = -dl * row_jobs(m1, r) * staff.get(f"{r.owner}|{r.building}", 1.0)
                for g2, v in per.items():
                    d[g2] += w * v
        return d

    value0 = {g: v * cost.get(g, 0.0) for g, v in save["out"].items()}
    M0 = need_index(needs, mass, value0)
    terms = {}

    def predict(lv, S1, D1):
        ds = displaced(lv)
        q = {}
        for g in pop:
            q0 = save["out"][g]
            qs = subs_out.get(g, 0.0)
            qc = q0 - qs
            q[g] = max(0.0, (qc * (S1[g] / S0[g]) if S0[g] > 0 else S1[g]) + qs + ds.get(g, 0.0))
        value = dict(value0)
        for g, v in ds.items():
            value[g] = value.get(g, 0.0) + v * cost.get(g, 0.0)
        for g, v in q.items():
            value[g] = v * cost.get(g, 0.0)
        M1 = need_index(needs, mass, value)
        out = {}
        for g in pop:
            q0 = save["out"][g]
            i0 = bld_inp[g] if g in bld_inp else save["inp"].get(g, 0)
            if g in bld_inp:
                dn_b = i0 * (D1[g] / D0[g]) if D0[g] > 0 else i0
            else:
                dn_b = i0 * (D1[g] / D0[g]) if D0[g] > 0 else D1[g] * (q0 / S0[g] if S0[g] else 1)
            # military orders are fixed (army upkeep): no substitution within pop needs
            sub = M1[g] / M0[g] if M0.get(g, 0) > 0 and g not in MILITARY_GOODS else 1.0
            out[g] = (q[g], pop[g] * sub + dn_b, dn_b)
            terms[g] = {"subsistence": subs_out.get(g, 0.0), "displaced": ds.get(g, 0.0), "substitution": sub}
        return out

    rows_out, first = {}, None
    last = {}       # good -> (factor before its last step, direction of that step): the oscillation damping
    osc = set()
    rev_last = {}   # good -> last round its step reversed (the "still reversing" log line)
    for it in range(ROUNDS):
        levels = apply()
        S1, D1 = m1.flows(levels)
        new = predict(levels, S1, D1)
        evaluated = dict(factor)
        moved = 0.0
        for g, (qn, dn, _) in new.items():
            if g not in factor:
                continue
            ratio = qn / dn if dn > 0 else float("inf")
            cur = factor[g]
            b_lo, b_hi = staple_band(g, band, staples)
            ratios = [new[x][0] / new[x][1] if new[x][1] > 0 else float("inf") for x in joint.get(g, [g])]
            if all(b_lo <= x <= b_hi for x in ratios):
                # inside the band a military good's factor holds: no other rescaled good consumes military goods, so
                # nothing moves it there, and relaxing toward 1 would chase the band's bottom edge across whole levels
                if abs(cur - 1) < 1e-9 or g in MILITARY_GOODS:
                    continue
            mb = moved_before.get(g, 1.0)
            lo, hi = staple_clamp(g, CLAMP[0] / mb, CLAMP[1] / mb, staples, mb)
            if g in joint and all(0 < x < float("inf") for x in ratios) and min(ratios) >= b_lo and \
                    max(cur * b_lo / x for x in ratios) > min(cur * b_hi / x for x in ratios) and \
                    abs(b_lo / min(ratios) - 1) < SETTLE:
                # no joint factor fits the band and the scarcest good already sits at the band bottom (the factor is
                # A within SETTLE): the rule is met as well as it can be; above that, the factor steps down to A
                continue
            if g in joint:
                nf = joint_target(cur, ratios, (b_lo, b_hi)) if all(0 < x < float("inf") for x in ratios) else cur
                ratio = min(ratios, key=lambda x: abs(x - 1))
                inside = all(b_lo <= x <= b_hi for x in ratios)
            elif b_lo <= ratio <= b_hi:
                # inside the band with a factor: other goods' factors moved it there (producers' inputs,
                # substitution between pop-needs goods), so relax toward 1 as far as the band allows
                nf = min(1.0, cur * b_hi / ratio) if cur < 1 else max(1.0, cur * b_lo / ratio)
            else:
                # to the nearest edge of the band, not to 1.0: the smallest move that meets the rule
                edge = b_hi if ratio > b_hi else b_lo
                nf = cur * edge / ratio if qn > 0 else cur
            nf = min(hi, max(lo, nf))
            if abs(nf - cur) < 1e-12:
                continue
            if g not in joint:
                inside = b_lo <= ratio <= b_hi
            prev = last.get(g)
            if prev and (nf - cur) * prev[1] < 0:
                # the step reverses the last one: a cycle across a whole-level edge (on the 1946.4.1 save oil
                # flipped between 0.942 (inside) and 0.945 (over 1.1) for good, natural gas crept up to its next level
                # and was cut back). Inside the band and within SETTLE of the last factor: hold. Otherwise take the mean
                # of the last two rounds' factors (bisects the edge); a good outside the band never counts as settled
                osc.add(g)
                rev_last[g] = it
                if inside and abs(cur - prev[0]) / cur < SETTLE:
                    continue
                nf = (cur + prev[0]) / 2
                moved = max(moved, abs(nf - cur) / cur if inside else SETTLE)
            else:
                if nf not in (lo, hi):
                    # settled is judged on the full step, so a damped step cannot stop a good outside the band; and a
                    # good outside its band never counts as settled, however small its step (tools sat at 1.1008)
                    moved = max(moved, abs(nf - cur) / cur if inside else max(SETTLE, abs(nf - cur) / cur))
                if it >= 10:
                    # whole levels per country make small producers' ratios jump; damp so the iteration settles
                    nf = math.sqrt(nf * cur)
            last[g] = (cur, 1 if nf > cur else -1)
            factor[g] = nf
        for o, k in follower.items():
            if k in factor:
                evaluated[o] = evaluated[k]
        rows_out = new
        if first is None:
            first = dict(new)
        if moved < SETTLE:
            # keep the factors this round evaluated: a step under SETTLE can still cross a whole level unseen
            factor.clear()
            factor.update(evaluated)
            log.append(f"balance: iteration settled in {it + 1} rounds"
                       + (f" (step reversals averaged: {', '.join(sorted(osc))})" if osc else ""))
            break
    else:
        still = sorted(g for g, i in rev_last.items() if i >= ROUNDS - REVERSING_ROUNDS)
        log.append(f"balance: iteration did not settle in {ROUNDS} rounds"
                   + (f" (still reversing in the last {REVERSING_ROUNDS}: {', '.join(still)})" if still else ""))
    levels = apply()
    for o, k in follower.items():
        if k in factor:
            factor[o] = factor[k]
    for k, mem in joint.items():
        log.append(f"joint factor x{factor.get(k, 1.0):.3f} on {', '.join(mem)} (one producer: the smallest factor "
                   f"bringing every good to the band's {MILITARY_BAND[0]}, under {MILITARY_BAND[1]} where possible; "
                   "on a conflict the scarcest good's bottom wins)")
    S1, D1 = m1.flows(levels)
    for g, n in sorted(unplaced.items()):
        if n:
            log.append(f"{g}: {n} levels found no spare map capacity in the world; its supply stays below the factor")
    for g, mv in sorted(moves.items()):
        if mv:
            log.append(f"{g}: levels moved by the map-capacity spread (owner: levels vs its own world factor): "
                       + ", ".join(f"{o} {d:+d}" for o, d in mv.items()))
    rows_out = predict(levels, S1, D1)
    filled = {}
    if fill:
        d_scale = {g: rows_out[g][1] / save["demand_base"][g] for g in rows_out
                   if save.get("demand_base", {}).get(g)}
        ratio0 = {g: (q / dn if dn > 0 else float("inf")) for g, (q, dn, _) in rows_out.items()}
        eligible = fill_goods(factor, staples, moved_before, ratio0, band) - set(MILITARY_GOODS)
        log.append(f"market fill: eligible goods (world factor >= 1, in this run and relative to --clamp-rev; not at "
                   f"the staple floor; world supply/demand not above the band): "
                   f"{', '.join(sorted(eligible)) or 'none'}")
        # world room: static output the fill may add before a good's world ratio passes its band's top (predict:
        # world output moves by the save's commercial output / S0 per static unit)
        room = {}
        for g in eligible:
            qn, dn, _ = rows_out[g]
            qc = save["out"][g] - subs_out.get(g, 0.0)
            if qc > 0 and S0[g] > 0:
                room[g] = max(0.0, staple_band(g, band, staples)[1] * dn - qn) * S0[g] / qc
        filled, _ = market_fill(save, m0, m1, levels, band, root, goods_table(root), staff, is_locked, caps,
                                d_scale, log, eligible, room)
        base_lv = {r.id: r.levels for bf in m1.files for r in bf.rows}
        for i, n in filled.items():
            levels[i] = levels.get(i, base_lv[i]) + n
        if filled:
            S1, D1 = m1.flows(levels)
            rows_out = predict(levels, S1, D1)
    return factor, levels, rows_out, pop, prod, first, terms, filled


def cap_check(root, files=None, out=print):
    """Static check: no state's buildings above its map capacity (gamedata.Caps). A violation on a building type this
    rule rescales (the main producer of an in-scope good; arable land holding logging camps) is an error; others
    (farms and plantations in CWP2's history, outside this rule) are listed as warnings. Returns the error count."""
    files = files if files is not None else P.parse_all(root)
    caps = GD.Caps(root)
    m = Model(root, files)
    scope, _ = scope_goods(root, goods_table(root), files)
    ruled, where = set(), collections.defaultdict(set)
    for bf in files:
        for r in bf.rows:
            if not r.building or r.levels <= 0:
                continue
            k = caps.key(r.state, r.owner, r.building)
            if k is not None:
                where[k].add(r.building)
            if m.main_good(r.building, r.pms) in scope:
                ruled.add(r.building)
    bad = 0
    viol = caps.violations(files)
    for k, n, c in viol:
        err = bool(where[k] & ruled)
        bad += err
        out(f"{'ERROR' if err else 'warning'}: {k[0]} ({k[1]}) {k[2]}: {n} levels, map capacity {c}"
            f" [{', '.join(sorted(where[k]))}]")
    n_keys = len(caps.usage(files))
    out(f"caps: {n_keys} capped state/owner/resource pairs checked, {len(viol)} over capacity, {bad} on buildings "
        f"this rule scales")
    return bad


def report(save, scope_goods, factor, rows_out, pop, prod, levels, goods, title, first=None, m1=None, terms=None):
    out = [f"# {title}", "", f"Save: {save.get('date')}. Producer price = sales / output over single-output buildings, "
           "r = implied demand/supply at base (vanilla price rule). 'tree' = the save's supply/demand moved by the "
           "history and recipe changes since the save's commit, before this rule.", "",
           "| good | producer price | supply/demand (save) | supply/demand (tree) | factor | supply/demand after | levels before | levels after | jobs change |",
           "|---|---|---|---|---|---|---|---|---|"]
    for g in goods:
        gg = g["good"]
        if gg not in save["price"] and gg not in rows_out:
            continue
        p = save["price"].get(gg)
        r = implied_ratio(p) if p is not None else None
        if gg in rows_out:
            qn, dn, _ = rows_out[gg]
            rows = prod.get(gg, [])
            lb = sum(r_.levels for _, r_ in rows)
            la = sum(levels.get(r_.id, r_.levels) for _, r_ in rows)
            q1, d1, _ = first[gg] if first and gg in first else (qn, dn, 0)
            jobs = 0.0
            if m1 is not None:
                for _, r_ in rows:
                    dl = levels.get(r_.id, r_.levels) - r_.levels
                    if dl:
                        jobs += dl * sum(m1.pms[x]["jobs"] for x in m1.eff(r_.building, r_.pms) if x in m1.pms)
            q0, i0 = save["out"].get(gg, 0), save["inp"].get(gg, 0)
            dq = save.get("demand_base", {}).get(gg, r * q0 if r else q0)
            if gg in MILITARY_GOODS:
                dq = i0       # the save's orders
            out.append(f"| {gg} | {f'{p:.2f}' if p is not None else '-'} | {q0 / max(dq, i0):.2f} | {q1 / d1 if d1 else 0:.2f} | {factor.get(gg, 1):.2f} | "
                       f"{qn / dn if dn else 0:.2f} | {lb} | {la} | {jobs / 1000:+.0f}k |")
        else:
            out.append(f"| {gg} ({g['category']}, measured only) | {p:.2f} | {1 / r:.2f} | - | - | - | - | - | - |")
    mil = sorted((g for g in rows_out if g in MILITARY_GOODS), key=MILITARY_GOODS.index)
    if mil:
        out += ["", f"Military goods (band {MILITARY_BAND[0]}-{MILITARY_BAND[1]}; demand = the save's orders, one joint "
                "factor per producer): supply/demand in the save, in the tree and after the rule, with the factor.", "",
                "| good | orders (save) | of which fixed (government) | output (save) | supply/demand (save) | supply/demand (tree) | factor | supply/demand after |",
                "|---|---|---|---|---|---|---|---|"]
        for gg in mil:
            qn, dn, _ = rows_out[gg]
            q1, d1, _ = first[gg] if first and gg in first else (qn, dn, 0)
            q0, i0 = save["out"].get(gg, 0), save["inp"].get(gg, 0)
            out.append(f"| {gg} | {i0:.0f} | {pop.get(gg, 0):.0f} | {q0:.0f} | {q0 / i0 if i0 else 0:.2f} | {q1 / d1 if d1 else 0:.2f} | "
                       f"{factor.get(gg, 1):.3f} | {qn / dn if dn else 0:.2f} |")
        for g in mil:
            rows = prod.get(g, [])
            if not rows:
                continue
            per = collections.defaultdict(lambda: [0, 0])
            for _, r_ in rows:
                x = per[(r_.owner, r_.building)]
                x[0] += r_.levels
                x[1] += levels.get(r_.id, r_.levels)
            out += ["", f"Levels of {g}'s producers by country (main good {g}; a producer of several military goods "
                    "takes one joint factor), largest first:", "", "| country | building | levels before | levels after | change |",
                    "|---|---|---|---|---|"]
            for (own, bt), (b_, a_) in sorted(per.items(), key=lambda kv: (-kv[1][0], kv[0])):
                out.append(f"| {own} | {bt} | {b_} | {a_} | {a_ - b_:+d} |")
    if terms:
        out += ["", "Model terms after the rule: subsistence output in the save (not in the history; stays), its change "
                "from displacement (workers the rule frees or takes), and the substitution factor on the good's "
                "non-building demand (its share of the pop needs it is in, after / in the save).", "",
                "| good | save output | subsistence output | displaced subsistence | substitution | non-building demand (save) |",
                "|---|---|---|---|---|---|"]
        for g in goods:
            t = terms.get(g["good"])
            if t:
                out.append(f"| {g['good']} | {save['out'].get(g['good'], 0):.0f} | {t['subsistence']:.0f} | "
                           f"{t['displaced']:+.0f} | {t['substitution']:.3f} | {pop.get(g['good'], 0):.0f} |")
    return "\n".join(out) + "\n"


def cmd_balance(args):
    root = args.root
    goods = goods_table(root)
    if args.measure:
        save = read_save(args.measure, goods)
        sc, _ = scope_goods(root, goods)
        lines = [f"# Producer prices, {args.measure}", "", f"date {save['date']}", "",
                 "| good | category | producer price | demand/supply at base (r) | supply/demand | building output | building input |",
                 "|---|---|---|---|---|---|---|"]
        for g in goods:
            p = save["price"].get(g["good"])
            if p is None:
                continue
            r = implied_ratio(p)
            lines.append(f"| {g['good']} | {g['category']}{' (in scope)' if g['good'] in sc else ''} | {p:.2f} | {r:.2f} | {1 / r:.2f} | "
                         f"{save['out'].get(g['good'], 0):.0f} | {save['inp'].get(g['good'], 0):.0f} |")
        txt = "\n".join(lines) + "\n"
        if args.report:
            open(args.report, "w", encoding="utf-8").write(txt)
        if args.json:
            json.dump(save, open(args.json, "w"), indent=0)
        print(txt)
        return 0
    band = tuple(float(x) for x in args.band.split(","))
    files0 = P.parse_all_at(root, args.save_rev)
    files1 = P.parse_all_at(root, args.base) if args.base else P.parse_all(root)
    scope, staples = scope_goods(root, goods, files1)
    ruled = scope & set(args.goods.split(",")) if args.goods else scope
    save = read_save(args.save, goods, root)
    m0, m1 = Model(root, files0), Model(root, files1)
    mc = Model(root, P.parse_all_at(root, args.clamp_rev)) if args.clamp_rev else None
    if mc:
        mc.unit_levels = clamp_level_units(root, args.clamp_rev, mc.files)
    if True:
        # the save's PM recipes (e.g. construction before tools): read them from the save's commit
        import io
        import subprocess
        import tarfile
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            data = subprocess.run(["git", "-C", root, "archive", args.save_rev, "common/production_methods",
                                   "common/production_method_groups", "common/buildings", "common/goods"],
                                  capture_output=True, check=True).stdout
            tarfile.open(fileobj=io.BytesIO(data)).extractall(td)
            m0 = Model(td, files0)
    log = []
    factor, levels, rows_out, pop, prod, first, terms, filled = solve(save, m0, m1, scope, band, root, args.base, log,
                                                                      mc, staples, ruled,
                                                                      fill=not getattr(args, "no_fill", False))
    txt = report(save, scope, factor, rows_out, pop, prod, levels, goods,
                 "start_history balance: 1946 start capacity by one world factor per good", first, m1, terms)
    txt += "\n" + "\n".join(f"- {x}" for x in log) + "\n"
    changes = collections.defaultdict(dict)
    n = 0
    for bf in files1:
        for r in bf.rows:
            if r.id in levels and levels[r.id] != r.levels:
                g = m1.main_good(r.building, r.pms)
                node = E.scale_ownership(r, levels[r.id]) if levels[r.id] > 0 else None
                prior = (r.tagged or "").strip()
                spec = (f"balance: 1946 {g} supply x{factor.get(g, 1.0):.2f} (world start capacity rule; "
                        "no state above its map capacity)")
                if r.id in filled:
                    fill = (f"balance: market fill +{filled[r.id]} (its market short of {g}, workers out of work in "
                            "the state)")
                    spec = f"{spec}; {fill}" if levels[r.id] - filled[r.id] != r.levels else fill
                if prior.startswith(P.TAG_COMMENT):
                    prior = prior[len(P.TAG_COMMENT):].strip()
                    if prior.startswith(r.owner + " "):
                        prior = prior[len(r.owner) + 1:]
                    # a balance note already in --base's history stays: --base was balanced before (e.g. a
                    # regeneration of a later rule on balanced history), so this factor compounds on it
                    if prior:
                        spec = f"{prior}; {spec}"
                changes[bf.name][r.id] = (node, r.owner, spec)
                n += 1
    for bf in files1:
        # with --base, every file is regenerated from REF's history (files the rule leaves alone included)
        if bf.name in changes or args.base:
            data = E.emit_file(bf, changes.get(bf.name, {}), {})
            if args.write:
                open(bf.path, "wb").write(data)
    if args.report:
        open(args.report, "w", encoding="utf-8").write(txt)
    if args.json:
        json.dump({"factor": factor, "rows": rows_out, "pop": pop, "terms": terms, "filled": filled,
                   "price_save": save["price"]}, open(args.json, "w"), indent=1, sort_keys=True)
    print(txt)
    print(f"{n} blocks rescaled{'' if args.write else ' (dry run)'}")
    if args.write:
        return 1 if cap_check(root) else 0
    return 0
