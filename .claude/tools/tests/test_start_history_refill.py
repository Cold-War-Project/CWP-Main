#!/usr/bin/env python3
"""Self-test of tools/start_history/refill.py (the state refill of urban-center jobs).

As in test_start_history_funding.py, the history and the saves are synthetic: small buildings files written to a
temporary folder, and save text in the layout the econ_bench readers expect. Production method amounts, goods and
building groups are read from the tree, never written here. Nothing here writes to common/history.

    python3 .claude/tools/tests/test_start_history_refill.py
"""
import argparse
import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, REPO)

from tools.start_history import balance, emit, funding as F, locks as L, parse, refill as R  # noqa: E402
from tools.start_history import __main__ as cli  # noqa: E402

REC = R.Recipes(REPO)
BAND = (0.9, 1.1)
FOOD, TEXT, STEEL, ARMS = ("building_food_industry", "building_textile_manufactories", "building_steelworks",
                           "building_small_arms_manufactories")
JOBS = {b: REC.jobs(b, []) for b in (FOOD, TEXT, STEEL, ARMS)}
OUT = {b: REC.recipe(b, [])[1] for b in (FOOD, TEXT, STEEL, ARMS)}
GIT = subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"], capture_output=True, text=True)
HEAD = GIT.stdout.strip() if GIT.returncode == 0 else None


def block(building, tag, levels, comment=None, above=""):
    return (above + (("\t\t\t# start_history %s\n" % comment) if comment else "")
            + '\t\t\tcreate_building={\n\t\t\t\tbuilding="%s"\n\t\t\t\tadd_ownership={\n' % building
            + '\t\t\t\t\tcountry={\n\t\t\t\t\t\tcountry="c:%s"\n\t\t\t\t\t\tlevels=%d\n\t\t\t\t\t}\n' % (tag, levels)
            + "\t\t\t\t}\n\t\t\t\treserves=1\n\t\t\t}\n")


def bank(tag, levels):
    return block(F.BANKS, tag, levels)


def history(states):
    """states: [(STATE, TAG, body)] -> a buildings file's text."""
    return "BUILDINGS={\n" + "".join("\ts:%s={\n\t\tregion_state:%s={\n%s\t\t}\n\t}\n" % s for s in states) + "}\n"


def row(state, tag="AAA", market="AAA", uc_lost=0.0, farm_room=0.0, u_save=0.0, wf_save=1e6, rate_ctl=0.0,
        filled_rev=0.0, refilled_rev=0.0):
    return {"state": state, "tag": tag, "market": market, "uc_lost": uc_lost, "farm_room": farm_room,
            "u_save": u_save, "wf_save": wf_save, "rate_ctl": rate_ctl, "filled_rev": filled_rev,
            "refilled_rev": refilled_rev}


def goods(market=None, local=None, world=None):
    return {"world": dict(world or {}), "market": dict(market or {}), "local": dict(local or {})}


class NoBlame:
    def row_commits(self, bf, row):
        return {"a" * 40, "f61a8147b" + "0" * 31}


def floor(tag, state, building):
    return {"tag": tag, "state": state, "building": building, "commit": "*", "mode": "floor", "reason": "floor test"}


def lock(tag, state="*", building="*"):
    return {"tag": tag, "state": state, "building": building, "commit": "*", "mode": "lock", "reason": "lock test"}


# the default fixture: STATE_A of AAA, 140k eligible jobs, a target of 100k jobs
STATES = [("STATE_A", "AAA", block(FOOD, "AAA", 10) + block(TEXT, "AAA", 4) + bank("AAA", 3))]
ROWS = [row("STATE_A", uc_lost=100e3, u_save=100e3)]
MARKET = {("AAA", "groceries"): (1000.0, 1100.0), ("AAA", "clothes"): (1000.0, 1000.0)}


class Base(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.addCleanup(self.td.cleanup)
        self.specs = os.path.join(self.td.name, "specs")
        os.makedirs(self.specs)

    def files(self, text):
        p = os.path.join(self.td.name, "00_test.txt")
        open(p, "wb").write(b"\xef\xbb\xbf" + text.encode("utf-8"))
        bf = parse.parse_file(p)
        for i, r in enumerate(bf.rows):
            r.id = i
        self.assertTrue(emit.roundtrip(bf)[0])
        return [bf]

    def plan(self, states=STATES, rows=ROWS, market=MARKET, locks=(), text=None, **kw):
        g = kw.pop("goods", None) or goods(market)
        return R.Plan(REPO, self.files(text or history(states)), rows, g, BAND, locks=list(locks), blame=NoBlame(),
                      spec_dir=self.specs, **kw)

    def emit(self, plan):
        out = plan.render_files()
        bf = plan.files[0]
        return out[bf.path].decode("utf-8-sig") if bf.path in out else bf.text

    @staticmethod
    def added(plan):
        return {(b.r.state, b.r.building): plan.added.get(b.r.id, 0) for bl in plan.blocks.values() for b in bl}


class Need(unittest.TestCase):
    def test_min_picks_the_smaller_branch(self):
        self.assertEqual(R.row_need(row("S", uc_lost=300e3, farm_room=100e3, u_save=80e3)), (200e3, 80e3, 80e3))
        self.assertEqual(R.row_need(row("S", uc_lost=150e3, farm_room=100e3, u_save=80e3)), (50e3, 80e3, 50e3))
        self.assertEqual(R.row_need(row("S", uc_lost=50e3, farm_room=100e3, u_save=80e3))[2], 0.0)
        # the control's rate in the same state is subtracted
        self.assertEqual(R.row_need(row("S", uc_lost=1e6, u_save=80e3, wf_save=1e6, rate_ctl=0.05))[1], 30e3)

    def test_threshold(self):
        # under max(10k, 1% of the workforce) the save term is 0
        self.assertEqual(R.row_need(row("S", uc_lost=1e6, u_save=9e3, wf_save=1e5))[1], 0.0)
        self.assertEqual(R.row_need(row("S", uc_lost=1e6, u_save=10e3, wf_save=1e5))[1], 10e3)
        self.assertEqual(R.row_need(row("S", uc_lost=1e6, u_save=15e3, wf_save=2e6))[1], 0.0)     # 1% is 20k
        self.assertEqual(R.row_need(row("S", uc_lost=1e6, u_save=25e3, wf_save=2e6))[1], 25e3)

    def test_post_refill_save_gives_the_same_gross_need(self):
        pre = row("S", uc_lost=300e3, farm_room=100e3, u_save=150e3)
        # the refilled tree employs 90k of them; its history notes say so
        post = row("S", uc_lost=300e3, farm_room=100e3, u_save=60e3, refilled_rev=90e3)
        self.assertEqual(R.row_need(pre), R.row_need(post))
        filled = row("S", uc_lost=300e3, farm_room=100e3, u_save=110e3, filled_rev=40e3)
        self.assertEqual(R.row_need(pre), R.row_need(filled))

    def test_weights(self):
        self.assertEqual(R.weight(0.9, BAND), 1.0)
        self.assertAlmostEqual(R.weight(1.0, BAND), 0.5)
        self.assertEqual(R.weight(1.1, BAND), 0.0)
        self.assertEqual(R.weight(0.5, BAND), 1.0)
        self.assertEqual(R.weight(1.5, BAND), 0.0)
        self.assertEqual(R.weight(None, BAND), 0.0)


class FillParse(Base):
    def test_last_note_wins(self):
        self.assertEqual(R.last_note(R.FILL_RE, "# start_history GBR x; balance: market fill +2 (a); "
                                                "balance: market fill +5 (b)"), 5)
        self.assertEqual(R.last_note(R.FILL_RE, None), 0)
        self.assertEqual(R.refill_note("# start_history GBR refill +3 from 10 (state need 40k, market fill 0k)"),
                         (3, 10))
        self.assertIsNone(R.refill_note("balance: market fill +3 (its market short of tools)"))
        self.assertEqual(R.refill_note("refill +1 from 4 (state need 1k, market fill 0k); balance: market fill +2 (x); "
                                       "refill +2 from 4 (state need 2k, market fill 0k)"), (2, 4))
        with self.assertRaises(ValueError):          # a note without its base cannot be checked
            R.refill_note("# start_history GBR refill +3 (state need 40k, market fill 0k)")

    def test_several_blocks_and_restored_rows(self):
        text = history([("STATE_A", "AAA", block(FOOD, "AAA", 12, "AAA s5; balance: market fill +2 (x)")
                         + block(TEXT, "AAA", 4, "AAA balance: market fill +1 (y); balance: market fill +3 (z)")
                         + block(FOOD, "AAA", 7)),        # restored to its base: no note, nothing counted
                        ("STATE_B", "AAA", block(STEEL, "AAA", 5, "AAA balance: market fill +1 (s)"))])
        got = R.note_jobs(self.files(text), REC, R.FILL_RE)
        self.assertEqual(got, {("STATE_A", "AAA"): 2 * JOBS[FOOD] + 3 * JOBS[TEXT], ("STATE_B", "AAA"): JOBS[STEEL]})

    def test_fill_is_subtracted_from_the_need(self):
        states = [("STATE_A", "AAA", block(FOOD, "AAA", 10, "AAA balance: market fill +3 (x)") + block(TEXT, "AAA", 4))]
        p = self.plan(states)
        s = p.states[("STATE_A", "AAA")]
        self.assertEqual((s["need"], s["filled"], s["target"]), (100e3, 3 * JOBS[FOOD], 100e3 - 3 * JOBS[FOOD]))
        states = [("STATE_A", "AAA", block(FOOD, "AAA", 20, "AAA balance: market fill +11 (x)") + block(TEXT, "AAA", 4))]
        p = self.plan(states)
        self.assertEqual((p.states[("STATE_A", "AAA")]["target"], dict(p.added)), (0.0, {}))


class Eligibility(Base):
    def test_types(self):
        self.assertIsNone(REC.type_why(FOOD))
        self.assertEqual(REC.type_why(F.BANKS), "excluded type")
        self.assertEqual(REC.type_why(F.UC), "group")
        self.assertEqual(REC.type_why("building_construction_sector"), "group")
        self.assertEqual(REC.type_why("building_financial_district"), "excluded type")    # an owner building
        self.assertEqual(REC.type_why("building_no_such_thing"), "unknown type")
        rec = R.Recipes(REPO)                      # a recipe with deposits makes the type ineligible
        pm = rec.groups[rec.blds[FOOD][0]][0]
        rec.pms[pm] = dict(rec.pms[pm], inputs=dict(rec.pms[pm]["inputs"], deposits=1.0))
        self.assertEqual(rec.type_why(FOOD), "deposits recipe")
        self.assertTrue(REC.military("small_arms"))

    def test_banks_military_and_absorb_do_not_grow(self):
        open(os.path.join(self.specs, "AAA.tsv"), "w", encoding="utf-8").write(
            "%s\t40\tscale\t-\tabsorb\tre-employs\tprobe\n" % TEXT)
        states = [("STATE_A", "AAA", block(FOOD, "AAA", 10) + block(TEXT, "AAA", 4) + bank("AAA", 3)
                   + block(ARMS, "AAA", 6))]
        p = self.plan(states, market={**MARKET, ("AAA", "small_arms"): (10.0, 100.0)})
        names = {b.r.building for b in p.blocks[("STATE_A", "AAA")]}
        self.assertEqual(names, {FOOD})
        self.assertEqual((p.skipped["absorb row"], p.skipped["military good"], p.skipped["excluded type"]), (1, 1, 1))
        self.assertGreater(p.added[p.blocks[("STATE_A", "AAA")][0].r.id], 0)

    def test_no_new_type(self):
        # a state with a target and no eligible block gets nothing, said as "no block"
        states = [("STATE_A", "AAA", bank("AAA", 3))]
        p = self.plan(states)
        s = p.states[("STATE_A", "AAA")]
        self.assertEqual((s["added"], s["reason"], s["remainder"]), (0.0, "no block", 100e3))
        self.assertEqual(p.render_files(), {})


class Allocation(Base):
    def test_step_rule_and_caps(self):
        p = self.plan()
        s = p.states[("STATE_A", "AAA")]
        # state cap: 25% of 140k = 35k, three levels of 10k. Food has the larger E x w (groceries 0.91, w 0.95,
        # against clothes 1.0, w 0.5) and stays ahead as its ratio rises: 0.96 (w 0.68), 1.02 (w 0.41)
        self.assertEqual(s["cap"], 35e3)
        self.assertEqual(self.added(p), {("STATE_A", FOOD): 3, ("STATE_A", TEXT): 0})
        self.assertEqual((s["added"], s["levels"], s["reason"]), (30e3, 3, "cap"))
        self.assertEqual(s["remainder"], 70e3)

    def test_block_cap(self):
        p = self.plan(state_cap=1.0, market={("AAA", "groceries"): (100.0, 1000.0), ("AAA", "clothes"): (100.0, 1000.0)})
        # +50% of the base, at least 1: food +5, textiles +2, then the caps stop it
        self.assertEqual(self.added(p), {("STATE_A", FOOD): 5, ("STATE_A", TEXT): 2})
        self.assertEqual(p.states[("STATE_A", "AAA")]["reason"], "cap")
        one = [("STATE_A", "AAA", block(FOOD, "AAA", 1))]
        self.assertEqual(self.added(self.plan(one, state_cap=10.0)), {("STATE_A", FOOD): 1})

    def test_need_scaled_caps(self):
        room = {("AAA", "groceries"): (100.0, 1000.0), ("AAA", "clothes"): (100.0, 1000.0)}
        # fixed caps (scale 1): 25% of 140k
        p = self.plan(market=room)
        self.assertEqual((p.states[("STATE_A", "AAA")]["cap"], p.states[("STATE_A", "AAA")]["scale"]), (35e3, 1.0))
        # scale 4: the 100k target is 2.86 x the 35k cap, so the state cap rises to the target, and the block cap to
        # 4 x 50% of the base: food may add 20, textiles 8; the 100k target is met in full
        p = self.plan(market=room, cap_scale=4.0)
        s = p.states[("STATE_A", "AAA")]
        self.assertAlmostEqual(s["scale"], 100e3 / 35e3)
        self.assertAlmostEqual(s["cap"], 100e3)
        self.assertEqual((s["added"], s["remainder"], s["reason"]), (100e3, 0.0, None))
        self.assertEqual(p.bcap, {0: 20, 1: 8})
        # the factor stops at the scale: a 300k target with scale 2 gets a 70k state cap
        p = self.plan(rows=[row("STATE_A", uc_lost=300e3, u_save=300e3)], market=room, cap_scale=2.0)
        s = p.states[("STATE_A", "AAA")]
        self.assertEqual((s["scale"], s["cap"], s["added"], s["reason"]), (2.0, 70e3, 70e3, "cap"))
        # a target under the fixed state cap keeps the fixed caps, whatever the scale
        p = self.plan(rows=[row("STATE_A", uc_lost=20e3, u_save=20e3)], market=room, cap_scale=4.0)
        self.assertEqual((p.states[("STATE_A", "AAA")]["scale"], p.bcap), (1.0, {0: 5, 1: 2}))
        # blocks with room take the share of a block without: clothes at the band top, food grows past +50%
        p = self.plan(market={("AAA", "groceries"): (100.0, 1000.0), ("AAA", "clothes"): (1100.0, 1000.0)},
                      cap_scale=4.0)
        self.assertEqual(self.added(p), {("STATE_A", FOOD): 10, ("STATE_A", TEXT): 0})

    def test_rounding(self):
        # 4k left of a 10k level: no level (under half), the remainder is rounding
        p = self.plan(rows=[row("STATE_A", uc_lost=4e3, u_save=4e5, wf_save=1e5)])
        self.assertEqual((dict(p.added), p.states[("STATE_A", "AAA")]["reason"]), ({}, "rounding"))
        p = self.plan(rows=[row("STATE_A", uc_lost=16e3, u_save=4e5, wf_save=1e5)])
        self.assertEqual(sum(p.added.values()), 2)          # 16k: one level, then 6k >= half a level: a second

    def test_weights_follow_the_market(self):
        # groceries at 1.1 (w 0): every level goes to textiles
        p = self.plan(market={("AAA", "groceries"): (1100.0, 1000.0), ("AAA", "clothes"): (900.0, 1000.0)},
                      state_cap=1.0)
        self.assertEqual(self.added(p), {("STATE_A", FOOD): 0, ("STATE_A", TEXT): 2})
        # no market data for either good: w = 0
        p = self.plan(market={})
        self.assertEqual((dict(p.added), p.states[("STATE_A", "AAA")]["reason"]), ({}, "w = 0"))

    def test_market_room(self):
        # groceries at 0.95: room 1.1 x 1000 - 950 = 150, two levels of 60
        p = self.plan(market={("AAA", "groceries"): (950.0, 1000.0)}, state_cap=1.0)
        self.assertEqual(self.added(p)[("STATE_A", FOOD)], 2)
        # clothes have no market figure here, so textiles stop at w = 0: both stops are reported
        self.assertEqual(p.states[("STATE_A", "AAA")]["reason"], "room + w = 0")

    def test_market_room_ignores_added_inputs(self):
        # the judged room: added output <= 1.1 x the measured demand - supply; added inputs count in r only
        p = self.plan(market={("AAA", "groceries"): (950.0, 1000.0)}, state_cap=1.0)
        food = [b for b in p.blocks[("STATE_A", "AAA")] if b.r.building == FOOD][0]
        self.assertFalse(p._room_ok(food))                    # 950 + 2 x 60 + 60 > 1,100
        p.add_in[("market", "AAA", "groceries")] += 1e6       # demand from added levels makes no room
        self.assertFalse(p._room_ok(food))
        r0 = p.ratio(food, "groceries")
        self.assertLess(r0, 0.01)                             # but it does count in r

    def test_by_products_are_room_checked(self):
        # every good a block makes is judged, not only its main one: a by-product past 1.1 x its market's demand
        # stops the block; a by-product nothing in the market makes or buys is not measured and does not
        p = self.plan(market={("AAA", "groceries"): (950.0, 1000.0), ("AAA", "military_aircraft"): (100.0, 100.0)},
                      state_cap=1.0)
        food = [b for b in p.blocks[("STATE_A", "AAA")] if b.r.building == FOOD][0]
        p.add_out.clear()
        self.assertTrue(p._room_ok(food))                     # 950 + 60 <= 1,100
        food.outs["military_aircraft"] = 5.0
        self.assertTrue(p._room_ok(food))                     # 100 + 5 <= 110
        food.outs["military_aircraft"] = 20.0
        self.assertFalse(p._room_ok(food))                    # 100 + 20 > 110
        del food.outs["military_aircraft"]
        food.outs["explosives"] = 20.0                        # no supply or demand in AAA: not measured
        self.assertTrue(p._room_ok(food))

    def test_reasons_list_every_stop(self):
        # groceries short (food grows to its block cap), clothes at 1.1 (w = 0): "cap + w = 0", not "cap"
        p = self.plan(market={("AAA", "groceries"): (100.0, 1000.0), ("AAA", "clothes"): (1100.0, 1000.0)},
                      state_cap=1.0)
        s = p.states[("STATE_A", "AAA")]
        self.assertEqual((self.added(p)[("STATE_A", FOOD)], s["reason"]), (5, "cap + w = 0"))
        # food takes a level, then has under half a level left; textiles have no room: both stops
        p = self.plan(rows=[row("STATE_A", uc_lost=14e3, u_save=4e5, wf_save=1e5)],
                      market={("AAA", "groceries"): (100.0, 1000.0), ("AAA", "clothes"): (1060.0, 1000.0)},
                      state_cap=1.0)
        s = p.states[("STATE_A", "AAA")]
        self.assertEqual(self.added(p), {("STATE_A", FOOD): 1, ("STATE_A", TEXT): 0})
        self.assertEqual(s["reason"], "room + rounding")

    def world(self, price):
        states = [("STATE_B", "AAA", block(STEEL, "AAA", 10) + block(ARMS, "AAA", 10))]
        s1 = 10 * OUT[STEEL]["steel"]
        d1 = 10 * REC.recipe(ARMS, [])[0]["steel"]
        w = {"steel": {"out": s1, "out_subs": 0.0, "inp": 800.0, "price": price, "s0": s1, "d0": d1}}
        return self.plan(states, rows=[row("STATE_B", uc_lost=100e3, u_save=100e3)], state_cap=1.0,
                         goods=goods({("AAA", "steel"): (1000.0, 2000.0)}, world=w))

    def test_world_ratio_and_room_for_balance_goods(self):
        self.assertTrue(balance.in_scope({g["good"]: g for g in balance.goods_table(REPO)}["steel"]))
        # price 0.9625: world demand 1,523.8 against 1,600: 1.05, room 76 < one level's 160 steel
        p = self.world(0.9625)
        self.assertIn("steel", p.scope)
        qn, dn = p.world0["steel"]
        self.assertAlmostEqual(qn / dn, 1.05, places=3)
        self.assertAlmostEqual(p.room["steel"], 1.1 * dn - qn)
        b = p.blocks[("STATE_B", "AAA")][0]
        self.assertAlmostEqual(p.ratio(b, "steel"), 1.05, places=3)     # the larger of 0.5 (market) and 1.05
        self.assertEqual((dict(p.added), p.states[("STATE_B", "AAA")]["reason"]), ({}, "room"))
        # price 0.9: the world ratio is 1.13, w = 0 though the market reads 0.5
        p = self.world(0.9)
        self.assertEqual((dict(p.added), p.states[("STATE_B", "AAA")]["reason"]), ({}, "w = 0"))
        # balance's formula: the whole save output scales by static supply now / at REV (subsistence part included)
        s1 = 10 * OUT[STEEL]["steel"]
        w = {"steel": {"out": 2 * s1, "out_subs": s1, "inp": 4 * s1, "price": 0.9625, "s0": 2 * s1, "d0": 1.0}}
        p = self.plan([("STATE_B", "AAA", block(STEEL, "AAA", 10))], rows=[row("STATE_B")],
                      goods=goods({("AAA", "steel"): (1000.0, 2000.0)}, world=w))
        self.assertAlmostEqual(p.world0["steel"][0], 2 * s1 * s1 / (2 * s1))
        self.assertAlmostEqual(p.k["steel"], 1.0)
        # without world figures the market decides
        p = self.plan([("STATE_B", "AAA", block(STEEL, "AAA", 10))], rows=[row("STATE_B", uc_lost=5e3, u_save=4e5,
                                                                                wf_save=1e5)],
                      goods=goods({("AAA", "steel"): (1000.0, 2000.0)}))
        self.assertEqual(sum(p.added.values()), 2)

    def test_inputs_count_as_demand(self):
        # textiles buy fabric: their added levels raise fabric demand in the market
        # clothes short, so the textile block takes levels (a test with 0 levels would prove nothing)
        p = self.plan(market={**MARKET, ("AAA", "clothes"): (500.0, 1000.0), ("AAA", "fabric"): (100.0, 100.0)})
        n = p.added[[b for b in p.blocks[("STATE_A", "AAA")] if b.r.building == TEXT][0].r.id]
        self.assertGreater(n, 0)
        self.assertEqual(p.add_in[("market", "AAA", "fabric")], n * REC.recipe(TEXT, [])[0]["fabric"])

    def test_local_goods_per_state(self):
        sv = "building_service_sectors"
        states = [("STATE_A", "AAA", block(sv, "AAA", 4)), ("STATE_B", "AAA", block(sv, "AAA", 4))]
        loc = {("STATE_A", "AAA", "services"): (100.0, 200.0), ("STATE_B", "AAA", "services"): (300.0, 200.0)}
        p = self.plan(states, rows=[row("STATE_A", uc_lost=20e3, u_save=4e5, wf_save=1e5),
                                    row("STATE_B", uc_lost=20e3, u_save=4e5, wf_save=1e5)],
                      goods=goods({("AAA", "services"): (400.0, 400.0)}, local=loc), state_cap=1.0)
        self.assertEqual(self.added(p), {("STATE_A", sv): 2, ("STATE_B", sv): 0})


COMPANY_BLOCK = ('\t\t\tcreate_building={\n\t\t\t\tbuilding="%s"\n\t\t\t\tadd_ownership={\n'
                 '\t\t\t\t\tbuilding={\n\t\t\t\t\t\ttype="building_financial_district"\n\t\t\t\t\t\tcountry="c:AAA"\n'
                 '\t\t\t\t\t\tlevels=%d\n\t\t\t\t\t\tregion="STATE_A"\n\t\t\t\t\t}\n'
                 '\t\t\t\t\tcompany={\n\t\t\t\t\t\ttype=company_test\n\t\t\t\t\t\tcountry="c:AAA"\n'
                 '\t\t\t\t\t\tlevels=%d\n\t\t\t\t\t}\n'
                 '\t\t\t\t}\n\t\t\t\treserves=1\n\t\t\t}\n')


class Companies(Base):
    def levels_of(self, node):
        own = emit._get(node, "add_ownership")
        return [(c.key, int(emit._get(c, "levels").value)) for c in emit._children(own)]

    def test_company_entry_keeps_its_claim(self):
        bf = self.files(history([("STATE_A", "AAA", COMPANY_BLOCK % (FOOD, 3, 5))]))[0]
        r = bf.rows[0]
        self.assertEqual(self.levels_of(R.scale_keep_companies(r, 12)), [("building", 7), ("company", 5)])
        self.assertEqual(self.levels_of(R.scale_keep_companies(r, 6)), [("building", 1), ("company", 5)])
        # too few levels left for the other owner: every entry scales, as emit.scale_ownership does
        self.assertEqual(self.levels_of(R.scale_keep_companies(r, 4)), self.levels_of(emit.scale_ownership(r, 4)))
        # the row itself is untouched
        self.assertEqual(self.levels_of(r.node), [("building", 3), ("company", 5)])

    def test_refill_write_leaves_the_company_entry(self):
        text = history([("STATE_A", "AAA", COMPANY_BLOCK % (FOOD, 5, 5) + block(TEXT, "AAA", 4))])
        p = self.plan(text=text, market={("AAA", "groceries"): (500.0, 1000.0)}, state_cap=1.0)
        self.assertGreater(p.added[0], 0)
        out = self.emit(p)
        self.assertIn("type=company_test\n\t\t\t\t\t\tcountry=\"c:AAA\"\n\t\t\t\t\t\tlevels=5\n", out)
        self.assertIn("levels=%d\n\t\t\t\t\t\tregion" % (5 + p.added[0]), out)


class Locks(Base):
    def test_floor_row_is_not_shadowed(self):
        # a floor row ahead of a tag lock: locks.check allows the block (the first matching row is the floor), but
        # refill keeps it, as it keeps the locked one
        locks = [floor("AAA", "STATE_A", FOOD), lock("AAA", "STATE_A", TEXT)]
        bf = self.files(history(STATES))[0]
        food = [r for r in bf.rows if r.building == FOOD][0]
        self.assertEqual(L.check(bf, food, NoBlame(), locks, [{"building": "*", "commit": "a", "slice": "*",
                                                                "reason": ""}])[:2], (True, "floor"))
        p = self.plan(locks=locks)
        s = p.states[("STATE_A", "AAA")]
        self.assertEqual((dict(p.added), s["reason"], s["remainder"]), ({}, "lock", 100e3))
        self.assertEqual(p.render_files(), {})
        # a tag lock closes the pair to every change (check_container)
        p = self.plan(locks=[lock("AAA")])
        self.assertTrue(all(b.locked for b in p.blocks[("STATE_A", "AAA")]))

    def test_override_rows_once(self):
        class Blame:
            def row_commits(self, bf, r):
                return {"abc123def" + "0" * 31, "f61a8147b" + "0" * 31}
        p = R.Plan(REPO, self.files(history(STATES)), ROWS, goods(MARKET), BAND, locks=[], blame=Blame(),
                   spec_dir=self.specs)
        rows = p.override_rows()
        self.assertEqual(rows, [(FOOD, "abc123def", "REFILL", rows[0][3])])     # textiles did not grow
        text, add = F.overrides_text(rows, "#building\tcommit\tslice\treason\n")
        self.assertEqual(len(add), 1)
        self.assertEqual(F.overrides_text(rows, text), (text, []))
        self.assertNotIn("*", "".join(r[0] for r in rows))

    def test_blame_failure_stops_a_write(self):
        class Broken:
            def row_commits(self, bf, r):
                raise RuntimeError("no git")
        p = R.Plan(REPO, self.files(history(STATES)), ROWS, goods(MARKET), BAND, locks=[], blame=Broken(),
                   spec_dir=self.specs)
        self.assertEqual(p.override_rows(), [])                               # a dry run notes it and goes on
        self.assertTrue(any("git blame not available" in x for x in p.log))
        with self.assertRaises(SystemExit) as e:
            p.override_rows(strict=True)                                      # --write stops before writing
        self.assertIn("nothing written", str(e.exception))


class Specs(Base):
    SPEC = ("# AAA\n%s\t9\tSTATE_A:9\t-\telastic\tcanneries\tAAA.md\n" % FOOD
            + "%s\t3\tscale\t-\tabsorb\tre-employs\tprobe\n" % TEXT)

    def test_rows_are_read_back(self):
        from tools.start_history import war_damaged
        open(os.path.join(self.specs, "AAA.tsv"), "w", encoding="utf-8").write(self.SPEC)
        states = [("STATE_A", "AAA", block(FOOD, "AAA", 10) + block(STEEL, "AAA", 2)),
                  ("STATE_B", "AAA", block(FOOD, "AAA", 4))]
        p = self.plan(states, market={**MARKET, ("AAA", "steel"): (100.0, 1000.0)}, state_cap=1.0)
        tot = p.spec_totals()
        self.assertEqual(tot[FOOD]["AAA"], (17, {"STATE_A": 13, "STATE_B": 4}, True))
        texts = {}
        for bld, t in sorted(tot.items()):
            up, no_spec, added = F.spec_updates(t, self.specs, building=bld, reason=R.REASON, source=R.SOURCE,
                                                who="refill", texts=texts)
            texts.update(up)
        new = texts[os.path.join(self.specs, "AAA.tsv")]
        with open(os.path.join(self.specs, "AAA.tsv"), "w", encoding="utf-8") as f:
            f.write(new)
        rows = {(r["building"], r["class"]): r for r in war_damaged.load_spec("AAA", self.specs)}
        food = rows[(FOOD, "fixed")]
        self.assertEqual((food["total"], food["distribution"], food["reason"]),
                         (17, "STATE_A:13 STATE_B:4", "canneries; refill rule"))
        self.assertEqual(rows[(STEEL, "fixed")]["reason"], "refill rule")          # a row is added
        self.assertEqual(rows[(STEEL, "fixed")]["source"], R.SOURCE)
        self.assertEqual(rows[(TEXT, "absorb")]["total"], 3)                       # absorb rows are left alone

    def test_funding_spec_output_is_unchanged(self):
        row_ = "building_banks\t72\tscale\t-\telastic\tbanks\tGBR.md 3\n"
        dist = {"STATE_HOME_COUNTIES": 40, "STATE_LANCASHIRE": 15}
        self.assertEqual(F.spec_text(row_, 55, dist),
                         ("building_banks\t55\tSTATE_HOME_COUNTIES:40 STATE_LANCASHIRE:15\t-\tfixed\tbanks; funding "
                          "rule\tGBR.md 3\n", "set"))
        self.assertEqual(F.spec_text("x\n", 3, {"STATE_A": 3}),
                         ("x\nbuilding_banks\t3\tSTATE_A:3\t-\tfixed\tfunding rule\ttools/start_history/funding.py\n",
                          "added"))
        self.assertEqual(F.spec_text(row_, 55, dist), F.spec_text(row_, 55, dist, building=F.BANKS, reason=F.REASON))
        # another building's row is not touched by funding's defaults
        other = "%s\t9\tscale\t-\telastic\tx\ty\n" % FOOD
        self.assertEqual(F.spec_text(other, 0, {}), (other, "none"))


class Deposits(Base):
    def test_bank_rows_and_static_deposits_unchanged(self):
        p = self.plan(state_cap=1.0)
        S0, D0, S1, D1 = p.flows_after()
        self.assertEqual((S0["deposits"], D0["deposits"]), (S1["deposits"], D1["deposits"]))
        self.assertGreater(D0["deposits"], 0)
        before = [r for r in p.files[0].rows if r.building == F.BANKS][0]
        text = self.emit(p)
        bf = self.files(text)[0]
        after = [r for r in bf.rows if r.building == F.BANKS][0]
        self.assertEqual(bf.text[after.span[0]:after.span[1]], p.files[0].text[before.span[0]:before.span[1]])
        self.assertNotIn(F.BANKS, {b.r.building for b, _, _, _ in p.changed()})


class Rerun(Base):
    def test_rerun_on_its_own_output_changes_nothing(self):
        p = self.plan()
        text = self.emit(p)
        self.assertIn("# start_history AAA refill +3 from 10 (state need 100k, market fill 0k)", text)
        bf = self.files(text)[0]
        self.assertEqual(sorted(r.levels for r in bf.rows), [3, 4, 13])
        again = self.plan(text=text)
        self.assertEqual(again.changed(), [])
        self.assertEqual(dict(again.added), dict(p.added))
        self.assertEqual(self.emit(again), text)

    def test_rerun_keeps_a_later_note_after_the_refill_note(self):
        # companies --write appends its note after refill's; a rerun replaces the refill note where it stands
        text = self.emit(self.plan()).replace("market fill 0k)\n", "market fill 0k); companies: start company x\n")
        self.assertIn("refill +3 from 10 (state need 100k, market fill 0k); companies: start company x", text)
        again = self.plan(text=text)
        self.assertEqual(again.changed(), [])
        self.assertEqual(self.emit(again), text)
        # and when the levels change, the new refill note takes the old one's place
        low = self.plan(text=text, rows=[row("STATE_A", uc_lost=20e3, u_save=20e3)])
        self.assertIn("# start_history AAA refill +2 from 10 (state need 20k, market fill 0k); companies: start company x",
                      self.emit(low))

    def test_rerun_can_lower_its_own_levels_and_keeps_prior_notes(self):
        text = history([("STATE_A", "AAA", block(FOOD, "AAA", 10, "AAA s5 spec: canneries")
                         + block(TEXT, "AAA", 4) + bank("AAA", 3))])
        p = self.plan(text=text)
        out = self.emit(p)
        self.assertIn("# start_history AAA s5 spec: canneries; refill +3 from 10 (state need 100k", out)
        # a smaller need on the rerun: the levels go back down, the earlier note stays
        small = self.plan(text=out, rows=[row("STATE_A", uc_lost=10e3, u_save=4e5, wf_save=1e5)])
        out2 = self.emit(small)
        lv = {r.building: r.levels for r in self.files(out2)[0].rows}
        self.assertEqual((lv[FOOD], lv[TEXT]), (11, 4))
        self.assertIn("# start_history AAA s5 spec: canneries; refill +1 from 10 (state need 10k", out2)
        none = self.plan(text=out2, rows=[row("STATE_A")])
        out3 = self.emit(none)
        lv = {r.building: r.levels for r in self.files(out3)[0].rows}
        self.assertEqual((lv[FOOD], lv[TEXT]), (10, 4))
        # +0 writes no refill note: the earlier notes alone, so no note pins the base
        self.assertIn("# start_history AAA s5 spec: canneries\n", out3)
        self.assertNotIn("refill +", out3)
        self.assertEqual(self.plan(text=out3, rows=[row("STATE_A")]).changed(), [])

    def test_an_existing_plus_zero_note_is_dropped(self):
        text = history([("STATE_A", "AAA", block(FOOD, "AAA", 10, "AAA refill +0 from 10 (state need 0k, market fill "
                                                                     "0k)") + block(TEXT, "AAA", 4))])
        out = self.emit(self.plan(text=text, rows=[row("STATE_A")]))
        self.assertNotIn("refill +", out)
        self.assertIn("# start_history AAA refill levels removed (no need left)", out)
        self.assertEqual(self.emit(self.plan(text=out, rows=[row("STATE_A")])), out)

    def test_a_resized_refilled_block_is_refused(self):
        # balance without --base scales a refilled row (levels and all) and keeps the note: 13 -> 14 levels
        out = self.emit(self.plan())
        bad = out.replace("levels=13", "levels=14", 1)
        with self.assertRaises(SystemExit) as e:
            self.plan(text=bad)
        self.assertIn("refill +3 from 10, the block has 14 levels", str(e.exception))
        self.assertIn("balance --base", str(e.exception))
        # an old-format note (no base) is refused too, with its own message
        old = out.replace("refill +3 from 10 (", "refill +3 (", 1)
        with self.assertRaises(SystemExit) as e:
            self.plan(text=old)
        self.assertIn("in an old format, without `from <base>`", str(e.exception))
        self.assertNotIn("balance run without --base", str(e.exception))
        # a note with its base but without the "(state need ...)" part is read, not refused
        short = out.replace(" (state need 100k, market fill 0k)", "", 1)
        self.assertEqual(R.refill_note("AAA refill +3 from 10"), (3, 10))
        self.assertEqual(self.emit(self.plan(text=short)), out)

    def test_a_locked_resized_block_is_reported_not_refused(self):
        out = self.emit(self.plan())
        bad = out.replace("levels=13", "levels=14", 1)
        p = self.plan(text=bad, locks=[lock("AAA", "STATE_A", FOOD)])
        b, = p.stranded
        self.assertEqual((b.locked, b.r.levels, b.prev), ("locks.tsv", 14, 3))
        self.assertIn("the note says refill +3 from 10, the block has 14 levels", b.why)
        self.assertEqual(self.emit(p), bad)                   # its levels and note are left as they are


class Stranded(Base):
    def refilled(self):
        out = self.emit(self.plan())
        self.assertIn("levels=13", out)
        return out

    def test_absorb_row_strands_the_levels_and_write_removes_them(self):
        out = self.refilled()
        open(os.path.join(self.specs, "AAA.tsv"), "w", encoding="utf-8").write(
            "%s\t10\tscale\t-\tabsorb\tre-employs\tprobe\n" % FOOD)
        p = self.plan(text=out)
        b, = p.stranded
        self.assertEqual((b.r.building, b.why, b.locked, b.base, b.prev), (FOOD, "absorb row", None, 10, 3))
        self.assertEqual(p.kept[b.r.id], 10)                   # the world counts the base: the levels go
        self.assertEqual(p.final_levels()[b.r.id], 10)
        self.assertNotIn(FOOD, p.spec_totals())                # the absorb row sizes the pair
        out2 = self.emit(p)
        lv = {r.building: (r.levels, r.tagged) for r in self.files(out2)[0].rows}
        self.assertEqual((lv[FOOD][0], lv[FOOD][1].strip()),
                         (10, "# start_history AAA refill levels removed (absorb row)"))
        again = self.plan(text=out2)
        self.assertEqual((again.stranded, again.changed()), ([], []))

    def test_removal_keeps_earlier_notes(self):
        text = history([("STATE_A", "AAA", block(FOOD, "AAA", 10, "AAA s5 spec: canneries") + block(TEXT, "AAA", 4))])
        out = self.emit(self.plan(text=text))
        open(os.path.join(self.specs, "AAA.tsv"), "w", encoding="utf-8").write(
            "%s\t10\tscale\t-\tabsorb\tre-employs\tprobe\n" % FOOD)
        out2 = self.emit(self.plan(text=out))
        lv = {r.building: (r.levels, r.tagged) for r in self.files(out2)[0].rows}
        self.assertEqual((lv[FOOD][0], lv[FOOD][1].strip()), (10, "# start_history AAA s5 spec: canneries"))

    def test_a_locked_stranded_block_is_reported_and_counted(self):
        out = self.refilled()
        p = self.plan(text=out, locks=[lock("AAA", "STATE_A", FOOD)], rows=[row("STATE_A")])
        b, = p.stranded
        self.assertEqual((b.why, b.locked), ("locked", "locks.tsv"))
        self.assertEqual(p.final_levels()[b.r.id], 13)        # its levels stay
        # and its three refill levels count as already added, in the market and the state
        self.assertEqual(p.add_out[("market", "AAA", "groceries")], 3 * OUT[FOOD]["groceries"])
        self.assertEqual(p.states[("STATE_A", "AAA")]["added"], 3 * JOBS[FOOD])
        self.assertEqual(p.render_files(), {})
        self.assertNotIn(b.r.id, {x.r.id for x, _, _, _ in p.changed()})

    def test_scaled_state_cap_counts_kept_levels_once(self):
        # food keeps 3 refill levels (30k) under a lock; textiles (40k eligible) are free. A 100k target is 10 x the
        # 10k fixed cap, so the scaled cap is the target, 100k: the kept 30k plus 70k more, seven textile levels
        out = self.refilled()
        room = {("AAA", "groceries"): (100.0, 1000.0), ("AAA", "clothes"): (100.0, 1000.0)}
        p = self.plan(text=out, locks=[lock("AAA", "STATE_A", FOOD)], market=room, cap_scale=20.0)
        s = p.states[("STATE_A", "AAA")]
        self.assertEqual((s["cap"], s["added"], s["remainder"]), (100e3, 100e3, 0.0))
        self.assertEqual(self.added(p)[("STATE_A", TEXT)], 7)

    def test_a_locked_stranded_block_is_not_counted_twice(self):
        # +3 food (30k) before the lock; the rerun must not give the full target to the state's other blocks again
        out = self.refilled()
        p = self.plan(text=out, locks=[lock("AAA", "STATE_A", FOOD)])
        s = p.states[("STATE_A", "AAA")]
        self.assertEqual(self.added(p).get(("STATE_A", TEXT)), 0)     # cap: 25% of textiles' 40k < the 30k kept
        self.assertEqual((s["added"], s["levels"], s["remainder"]), (30e3, 3, 70e3))
        # with a larger state cap textiles share only what is left of the target
        p = self.plan(text=out, locks=[lock("AAA", "STATE_A", FOOD)], state_cap=10.0, block_cap=10.0,
                      market={**MARKET, ("AAA", "clothes"): (100.0, 1000.0)},
                      rows=[row("STATE_A", uc_lost=50e3, u_save=4e5, wf_save=1e5)])
        s = p.states[("STATE_A", "AAA")]
        self.assertEqual((self.added(p)[("STATE_A", TEXT)], s["added"], s["remainder"]), (2, 50e3, 0.0))


def section(name, entries):
    return "%s={\ndatabase={\n%s}\n}\n" % (name, "".join(entries))


GOODS = balance.goods_table(REPO)
GI = {g["good"]: i for i, g in enumerate(GOODS)}
UC_PM = REC.groups["pmg_amenities"][0]


def gblock(name, d):
    if not d:
        return ""
    return "\t%s={\n\t\tgoods={\n%s\t\t}\n\t}\n" % (
        name, "".join("\t\t\t%d={\n\t\t\t\tvalue=%s\n\t\t\t}\n" % (GI[g], v) for g, v in d.items()))


def building(bid, btype, state, levels, emp, pms=(), out=None, inp=None, sales=0):
    s = '%d={\n\tbuilding="%s"\n\tstate=%d\n\tlevels=%s\n\tprevious_staffing=%s\n' % (bid, btype, state, levels, emp)
    if sales:
        s += "\tgoods_sales=%s\n" % sales
    if pms:
        s += "\tproduction_methods={ %s }\n" % " ".join('"%s"' % p for p in pms)
    return s + gblock("output_goods", out) + gblock("input_goods", inp) + "}\n"


def save_text(unemployed, uc_emp, subs_levels=1, subs_emp=20000, food_levels=10, uc_pms=None):
    countries = ['1={\n\tdefinition="AAA"\n\tmarket=10\n}\n']
    ps = ("\tpop_statistics={\n\t\tpopulation_salaried_workforce=800000\n\t\tpopulation_subsisting_workforce=100000\n"
          "\t\tpopulation_unemployed_workforce=%d\n\t}\n" % unemployed)
    states = ['101={\n\tcountry=1\n\tregion="STATE_A1"\n%s}\n' % ps]
    bl = [building(1, F.UC, 101, 10, uc_emp, uc_pms or (UC_PM,)),
          building(2, "building_subsistence_farm", 101, subs_levels, subs_emp),
          building(3, FOOD, 101, food_levels, 100000, out={"groceries": 600}, inp={"grain": 200}, sales=600 * 30)]
    return ("SAV010\ndate=1946.4.1\n" + section("country_manager", countries) + section("states", states)
            + section("market_manager", ['10={\n\towner=1\n}\n']) + section("building_manager", bl))


class Measure(unittest.TestCase):
    def test_measure_reads_both_saves(self):
        with tempfile.TemporaryDirectory() as td:
            a, c = os.path.join(td, "s.v3"), os.path.join(td, "c.v3")
            open(a, "w", encoding="utf-8").write(save_text(150000, 0))
            open(c, "w", encoding="utf-8").write(save_text(50000, 100000))
            sv, ctl = R.read_save(a, GOODS), R.read_save(c, GOODS)
        crev = R.Recipes(REPO)                     # the control's build: twice the urban-center jobs a level
        crev.pms[UC_PM] = dict(crev.pms[UC_PM], jobs=2 * REC.pms[UC_PM]["jobs"])
        cost = {g["good"]: g["cost"] for g in GOODS}
        rows, g, notes, (ls, lh, off, diff), chk_c = R.measure(sv, ctl, REC, crev, [], {}, cost)
        self.assertIsNone(chk_c)
        r, = rows
        self.assertEqual((r["state"], r["tag"], r["market"]), ("STATE_A1", "AAA", "AAA"))
        self.assertAlmostEqual(r["uc_lost"], 50000)                     # 100k employed x (1 - 1/2)
        self.assertAlmostEqual(r["farm_room"], 25000 - 20000)
        self.assertEqual((r["u_save"], r["wf_save"]), (150000, 1050000))
        self.assertAlmostEqual(r["rate_ctl"], 50000 / 950000)
        q, d = g["market"][("AAA", "groceries")]
        p = 30 / cost["groceries"]
        self.assertEqual(q, 600)
        self.assertAlmostEqual(d, max(600 * balance.implied_ratio(p), 0))
        self.assertEqual(g["market"][("AAA", "grain")], (0.0, 200.0))
        self.assertEqual(g["world"]["groceries"]["out"], 600)
        self.assertEqual((ls, lh, off), (10, 0, float("inf")))
        # the control against CREV's history: a history with 10 food levels matches it
        hist = self.files(history([("STATE_A1", "AAA", block(FOOD, "AAA", 10))]))
        self.assertEqual(R.measure(sv, ctl, REC, crev, [], {}, cost, hist)[4][2], 0.0)

    def files(self, text):
        self.td = tempfile.TemporaryDirectory()
        self.addCleanup(self.td.cleanup)
        return Base.files(self, text)

    def saves(self, uc_pms=None):
        with tempfile.TemporaryDirectory() as td:
            a, c = os.path.join(td, "s.v3"), os.path.join(td, "c.v3")
            open(a, "w", encoding="utf-8").write(save_text(150000, 0))
            open(c, "w", encoding="utf-8").write(save_text(50000, 100000, uc_pms=uc_pms))
            return R.read_save(a, GOODS), R.read_save(c, GOODS)

    def test_missing_urban_center_methods_stop_the_run(self):
        # a method the control save names but a tree lacks would read 0 jobs and count a full loss
        sv, ctl = self.saves(("pm_renamed_amenities",))
        cost = {g["good"]: g["cost"] for g in GOODS}
        with self.assertRaises(SystemExit) as e:
            R.measure(sv, ctl, REC, REC, [], {}, cost)
        self.assertIn("missing in the tree at --control-rev: pm_renamed_amenities", str(e.exception))
        self.assertIn("the tree at --save-rev: pm_renamed_amenities", str(e.exception))
        rev = R.Recipes(REPO)                      # renamed in the save's build only
        rev.pms["pm_renamed_amenities"] = REC.pms[UC_PM]
        with self.assertRaises(SystemExit) as e:
            R.measure(sv, ctl, rev, REC, [], {}, cost)
        self.assertNotIn("--save-rev", str(e.exception))

    def test_a_refilled_history_is_refused(self):
        # the table is measured once, from a save of the tree without refill levels
        sv, ctl = self.saves()
        cost = {g["good"]: g["cost"] for g in GOODS}
        hist = self.files(history([("STATE_A1", "AAA", block(FOOD, "AAA", 13, "AAA refill +3 from 10 (state need "
                                                                              "30k, market fill 0k)"))]))
        with self.assertRaises(SystemExit) as e:
            R.measure(sv, ctl, REC, REC, hist, {}, cost)
        self.assertIn("measured once", str(e.exception))
        # a +0 note carries no refill levels
        hist = self.files(history([("STATE_A1", "AAA", block(FOOD, "AAA", 10, "AAA refill +0 from 10 (state need "
                                                                              "0k, market fill 0k)"))]))
        self.assertEqual(len(R.measure(sv, ctl, REC, REC, hist, {}, cost)[0]), 1)

    def test_table_round_trip(self):
        rows = [dict(row("STATE_A1", uc_lost=50000, farm_room=5000, u_save=150000, wf_save=1050000,
                         rate_ctl=0.05263), market="AAA")]
        g = goods({("AAA", "groceries"): (600.0, 640.5)}, {("STATE_A1", "AAA", "services"): (10.0, 12.0)},
                  {"steel": {"out": 1.5, "out_subs": 0.0, "inp": 2.0, "price": 0.95, "s0": 3.0, "d0": 4.0}})
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "t.tsv")
            open(p, "w", encoding="utf-8").write(R.table_text(rows, g, ["c"], {"file": "s", "date": "1946.4.1",
                                                                              "rev": "a" * 40}, None, True))
            got, g2, meta = R.load_table(p)
        self.assertEqual(got, rows)
        self.assertEqual(g2, g)
        self.assertTrue(meta["provisional"])
        self.assertEqual(meta["save"], {"file": "s", "date": "1946.4.1", "rev": "a" * 40})

    @staticmethod
    def _pre_refill_rev():
        """The newest commit at or before HEAD whose buildings history has no refill note (measure-once rule:
        --measure refuses a REV with refill levels, so this test needs a pre-refill rev once a write exists)."""
        for i in range(200):
            rev = "HEAD~%d" % i
            r = subprocess.run(["git", "-C", REPO, "grep", "-q", "refill +", rev, "--", "common/history/buildings"],
                               capture_output=True)
            if r.returncode == 1:
                return rev
            if r.returncode not in (0, 1):
                return None
        return None

    def test_save_rev_mismatch_is_refused(self):
        if not HEAD:
            self.skipTest("not a git checkout")
        rev = self._pre_refill_rev()
        if rev is None:
            self.skipTest("no pre-refill commit within reach")
        with tempfile.TemporaryDirectory() as td:
            a, c, t = (os.path.join(td, x) for x in ("s.v3", "c.v3", "t.tsv"))
            open(a, "w", encoding="utf-8").write(save_text(150000, 0))
            open(c, "w", encoding="utf-8").write(save_text(50000, 100000))
            base = ["--root", REPO, "refill", "--measure", "--save", a, "--save-rev", rev, "--control", c,
                    "--control-rev", rev, "--table", t]
            with self.assertRaises(SystemExit) as e:
                cli.main(base)
            self.assertIn("eligible levels", str(e.exception))
            self.assertIn("a wrong --save-rev", str(e.exception))
            self.assertIn("a wrong --control-rev", str(e.exception))     # the control is checked against CREV too
            self.assertFalse(os.path.exists(t))
            # a control rev that is not a commit: the message names --control-rev, not --save-rev
            bad = list(base)
            bad[bad.index("--control-rev") + 1] = "no-such-rev"
            with self.assertRaises(SystemExit) as e:
                cli.main(bad)
            self.assertIn("--control-rev 'no-such-rev' is not a commit", str(e.exception))
            self.assertNotIn("--save-rev", str(e.exception))
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(base + ["--force", "--provisional"]), 0)
            self.assertTrue(R.load_table(t)[2]["provisional"])
            self.assertIn("refilled_rev = 0 always", open(t, encoding="utf-8").read())


LINKS = ("common/production_methods", "common/production_method_groups", "common/buildings", "common/building_groups",
         "common/goods", "common/scripted_effects", "common/history/countries", "common/history/states", "map_data")


class Write(unittest.TestCase):
    """`refill --write` and `funding --write` on a small git repository: one buildings file of its own, the game data
    linked from the tree, its own specs, overrides and tables."""

    STATES = [("STATE_A", "AAA", block(FOOD, "AAA", 10) + block(TEXT, "AAA", 4) + bank("AAA", 3)),
              ("STATE_B", "AAA", block(FOOD, "AAA", 6) + bank("AAA", 1))]

    def setUp(self):
        if not HEAD or not hasattr(os, "symlink"):
            self.skipTest("needs git and symbolic links")
        self.td = tempfile.TemporaryDirectory()
        self.addCleanup(self.td.cleanup)
        self.root = os.path.join(self.td.name, "root")
        os.makedirs(os.path.join(self.root, "common", "history", "buildings"))
        for rel in LINKS:
            os.makedirs(os.path.dirname(os.path.join(self.root, rel)), exist_ok=True)
            os.symlink(os.path.join(REPO, rel), os.path.join(self.root, rel))
        self.hist = os.path.join(self.root, "common", "history", "buildings", "00_test.txt")
        open(self.hist, "wb").write(b"\xef\xbb\xbf" + history(self.STATES).encode("utf-8"))
        git = ["git", "-C", self.root, "-c", "user.name=test", "-c", "user.email=test@example.com",
               "-c", "commit.gpgsign=false"]
        for cmd in (["init", "-q"], ["add", "common/history/buildings/00_test.txt"], ["commit", "-q", "-m", "h"]):
            subprocess.run(git + cmd, check=True, capture_output=True)
        self.specs = os.path.join(self.td.name, "specs")
        os.makedirs(self.specs)
        open(os.path.join(self.specs, "AAA.tsv"), "w", encoding="utf-8").write(
            "%s\t16\tSTATE_A:10 STATE_B:6\t-\telastic\tcanneries\tAAA.md\n" % FOOD)
        self.ov = os.path.join(self.td.name, "overrides.tsv")
        open(self.ov, "w", encoding="utf-8").write("#building\tcommit\tslice\treason\n")
        self.table = os.path.join(self.td.name, "refill.tsv")
        self.write_table(False)
        self.ftable = os.path.join(self.td.name, "funding.tsv")
        frows = [{"market": "AAA", "state": s, "tag": "AAA", "uc": {UC_PM: 40}, "uc_deposits": None,
                  "uc_nominal": None, "uc_staffing": None, "bank": {}, "bank_deposits": None}
                 for s in ("STATE_A", "STATE_B")]
        _, _, uc_out, bank_in = F.recipes(REPO)
        open(self.ftable, "w", encoding="utf-8").write(F.table_text(frows, list(uc_out), list(bank_in), ["t"]))
        self.files_ = [self.hist, os.path.join(self.specs, "AAA.tsv"), self.ov]

    def write_table(self, provisional):
        rows = [row("STATE_A", uc_lost=100e3, u_save=100e3), row("STATE_B", uc_lost=30e3, u_save=50e3)]
        g = goods({("AAA", "groceries"): (1000.0, 1100.0), ("AAA", "clothes"): (1000.0, 1000.0)})
        open(self.table, "w", encoding="utf-8").write(R.table_text(rows, g, ["test"], provisional=provisional))

    def state(self):
        return tuple(open(p, "rb").read() for p in self.files_)

    def refill(self, write=True, majors="AAA", cap_scale=1.0):
        args = argparse.Namespace(root=self.root, measure=False, table=self.table, band="0.9,1.1", state_cap=0.25,
                                  block_cap=0.5, cap_scale=cap_scale, majors=majors, write=write, report=None,
                                  json=None)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(R.cmd_refill(args, self.specs, self.ov, self.ftable), 0)
        return buf.getvalue()

    def funding(self):
        args = argparse.Namespace(root=self.root, measure=None, table=self.ftable, band="0.9,1.1",
                                  uc_throughput=F.T_UC, bank_throughput=F.T_BANKS, save_rev=None,
                                  assume_own_market=False, force=False, base=None, report=None, write=True)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(F.cmd_funding(args, self.specs, self.ov), 0)
        return buf.getvalue()

    def test_write_is_refused_while_provisional(self):
        self.write_table(True)
        before = self.state()
        with self.assertRaises(SystemExit) as e:
            self.refill()
        self.assertIn("PROVISIONAL", str(e.exception))
        self.assertIn("(PROVISIONAL TABLE)", self.refill(write=False))
        self.assertEqual(self.state(), before)

    def test_cli_cap_scale_reaches_the_plan_and_reruns_clean(self):
        txt = self.refill(cap_scale=4.0)
        self.assertIn("cap scale up to 4, write", txt)
        self.assertIn("| AAA | STATE_A | building_textile_manufactories | 4 | +1 | 8 | 10000 | clothes |  |", txt)
        self.assertIn("2 blocks changed.", txt)
        before = self.state()
        self.assertIn("0 blocks changed.", self.refill(cap_scale=4.0))
        self.assertEqual(self.state(), before)

    def test_write_rerun_and_chain(self):
        from tools.start_history import war_damaged
        before = self.state()
        self.assertIn("(dry run: nothing written)", self.refill(write=False))
        self.assertEqual(self.state(), before)
        txt = self.refill()
        self.assertIn("overrides.tsv: 1 rows appended", txt)
        bf = parse.parse_file(self.hist)
        self.assertTrue(emit.roundtrip(bf)[0])
        lv = {(r.state, r.building): r.levels for r in bf.rows}
        self.assertEqual(lv[("STATE_A", F.BANKS)], 3)
        self.assertGreater(lv[("STATE_A", FOOD)], 10)
        rows = {r["building"]: r for r in war_damaged.load_spec("AAA", self.specs)}
        self.assertEqual(rows[FOOD]["class"], "fixed")
        self.assertEqual(rows[FOOD]["total"], lv[("STATE_A", FOOD)] + lv[("STATE_B", FOOD)])
        self.assertIn("\tREFILL\t", open(self.ov, encoding="utf-8").read())
        after = self.state()
        self.assertIn("0 blocks changed.", self.refill())
        self.assertEqual(self.state(), after)
        # the chain refill -> funding, twice from the same start, gives the same files
        self.funding()
        chain1 = self.state()
        self.assertIn("0 blocks changed.", self.refill())                  # refill does not move funding's banks
        for p, data in zip(self.files_, before):
            open(p, "wb").write(data)
        self.refill()
        self.funding()
        self.assertEqual(self.state(), chain1)

    def test_measure_refuses_a_refilled_history_before_reading_the_saves(self):
        open(self.hist, "wb").write(b"\xef\xbb\xbf" + history([("STATE_A", "AAA", block(
            FOOD, "AAA", 13, "AAA refill +3 from 10 (state need 30k, market fill 0k)"))]).encode("utf-8"))
        git = ["git", "-C", self.root, "-c", "user.name=test", "-c", "user.email=test@example.com",
               "-c", "commit.gpgsign=false"]
        for rel in ("common/production_methods", "common/production_method_groups", "common/buildings",
                    "common/building_groups", "common/goods"):   # git archive needs them as files, not links
            os.unlink(os.path.join(self.root, rel))
            shutil.copytree(os.path.join(REPO, rel), os.path.join(self.root, rel))
        for cmd in (["add", "-A", "common"], ["commit", "-q", "-m", "refilled"]):
            subprocess.run(git + cmd, check=True, capture_output=True)
        missing = os.path.join(self.td.name, "no-such-save.v3")              # never opened: the refusal comes first
        with self.assertRaises(SystemExit) as e:
            cli.main(["--root", self.root, "refill", "--measure", "--save", missing, "--save-rev", "HEAD",
                      "--control", missing, "--control-rev", "HEAD", "--table", self.table])
        self.assertIn("measured once", str(e.exception))

    def test_majors_only_when_given(self):
        self.assertIn("No majors given", self.refill(write=False, majors=None))
        txt = self.refill(write=False)
        self.assertIn("| AAA |", txt.split("## 3. Majors")[1].split("## 4.")[0])
        self.assertIn("not the guard's control", txt)

    def test_stranded_levels_are_removed_on_write(self):
        self.refill()
        lv = {(r.state, r.building): r.levels for r in parse.parse_file(self.hist).rows}
        self.assertGreater(lv[("STATE_A", FOOD)], 10)
        with open(os.path.join(self.specs, "AAA.tsv"), "a", encoding="utf-8") as f:
            f.write("%s\t16\tscale\t-\tabsorb\tre-employs\tprobe\n" % FOOD)
        food_rows = [x for x in open(os.path.join(self.specs, "AAA.tsv"), encoding="utf-8") if x.startswith(FOOD)]
        dry = self.refill(write=False)
        self.assertIn("## 6. Stranded refill levels", dry)
        self.assertIn("removed on --write", dry)
        txt = self.refill()
        self.assertIn("| absorb row | removed |", txt)
        lv = {(r.state, r.building): (r.levels, r.tagged) for r in parse.parse_file(self.hist).rows}
        self.assertEqual(lv[("STATE_A", FOOD)][0], 10)
        self.assertNotIn("refill +", lv[("STATE_A", FOOD)][1])
        # the fixed food row the first run set goes back to the history's total; the absorb row is left alone
        rows = [x.split("\t") for x in open(os.path.join(self.specs, "AAA.tsv"), encoding="utf-8")
                if x.startswith(FOOD)]
        self.assertEqual([(r[1], r[2], r[4]) for r in rows], [("16", "STATE_A:10 STATE_B:6", "fixed"),
                                                              ("16", "scale", "absorb")])
        self.assertEqual(rows[1], food_rows[1].split("\t"))
        self.assertIn("0 blocks changed.", self.refill())


if __name__ == "__main__":
    unittest.main(warnings="ignore")
