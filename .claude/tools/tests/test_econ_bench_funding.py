#!/usr/bin/env python3
"""Self-test of tools/econ_bench/funding.py.

No save exists in the repository, so the saves are synthetic: text built here in the layout the econ_bench readers
expect (top-level sections with a `database`, one-tab fields). Goods ids, base prices and production method amounts
are read from the tree, never written here. The numbers mean nothing; the tests are that each metric reads the
fields it should, that the bands and gates sit at their thresholds, and that a save with fields missing gives None
and no error.

    python3 .claude/tools/tests/test_econ_bench_funding.py
"""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, REPO)

from tools.econ_bench import aggregate, funding, save  # noqa: E402

IDS, FIXED = funding.goods_table()
DEP, TR, GOLD = IDS["deposits"][0], IDS["transportation"][0], IDS["gold"][0]
BASE = IDS["deposits"][1]
PMS = funding.pm_table()
UC_PLAIN = ("pm_open_air_markets", "pm_no_public_transport", "pm_free_churches")
UC_TRAM = ("pm_open_air_markets", "pm_bus_tramways_for_urban_center", "pm_free_churches")
BANK_PM = ("pm_traditional_financial_services",)


def jobs(pms):
    return sum(PMS[p]["jobs"] for p in pms)


def goods(name, d):
    if d is None:
        return ""
    return "\t%s={\n\t\tgoods={\n%s\t\t}\n\t}\n" % (name, "".join("\t\t\t%d={\n\t\t\t\tvalue=%s\n\t\t\t}\n" % kv for kv in d.items()))


def building(bid, btype, state, levels, pms=None, out=None, inp=None, **fields):
    s = '%d={\n\tbuilding="%s"\n\tstate=%d\n\tlevels=%s\n' % (bid, btype, state, levels)
    if pms:
        s += "\tproduction_methods={ %s }\n" % " ".join('"%s"' % p for p in pms)
    for k, v in fields.items():
        s += "\t%s=%s\n" % (k, v)
    return s + goods("output_goods", out) + goods("input_goods", inp) + "}\n"


def pop(pid, ptype, workplace, workforce, location):
    return '%d={\n\ttype="%s"\n\tworkplace=%d\n\tworkforce=%s\n\tlocation=%d\n\twealth=10\n}\n' % (
        pid, ptype, workplace, workforce, location)


def country(cid, tag, gdp, market=None):
    return ('%d={\n\tdefinition="%s"\n%s\tgdp={\n\t\tsample_rate=7\n\t\tchannels={\n\t\t\t0={\n\t\t\t\tindex=1\n'
            '\t\t\t\tvalues={ %s }\n\t\t\t}\n\t\t}\n\t}\n}\n' % (cid, tag, "\tmarket=%s\n" % market if market else "", gdp))


def state(sid, cid, market=None):
    return "%d={\n\tcountry=%d\n%s}\n" % (sid, cid, "\tmarket=%s\n" % market if market else "")


def section(name, entries):
    return "%s={\ndatabase={\n%s}\n}\n" % (name, "".join(entries))


def world(buildings, pops=(), state_market=True, owners=True, country_market=False):
    """Two markets: 10 (AAA, GDP 900, with subject CCC, GDP 50) and 20 (BBB, GDP 500)."""
    cs = [country(1, "AAA", 900, 10 if country_market else None), country(2, "BBB", 500, 20 if country_market else None),
          country(3, "CCC", 50, 10 if country_market else None)]
    ss = [state(1, 1, 10 if state_market else None), state(2, 2, 20 if state_market else None),
          state(3, 3, 10 if state_market else None)]
    t = "date=1947.1.1\n" + section("country_manager", cs) + section("states", ss)
    if owners:
        t += section("market_manager", ["10={\n\towner=1\n}\n", "20={\n\towner=2\n}\n"])
    return t + section("building_manager", buildings) + section("pops", pops)


def standard():
    """Market 10 balanced at base price, market 20 glutted at the floor with a bank at a loss."""
    b = [
        # AAA: 10 levels selling only deposits at base, fully staffed
        building(101, funding.UC, 1, 10, UC_PLAIN, {DEP: 20}, staffing=10, goods_sales=20 * BASE, profit_after_reserves=100),
        # CCC (same market): 5 levels with transport, dearer sales: must not enter the price
        building(102, funding.UC, 3, 5, UC_TRAM, {DEP: 10, TR: 2}, staffing=5, goods_sales=9999, profit_after_reserves=5),
        building(103, funding.BANK, 1, 1, BANK_PM, {IDS["financial_services"][0]: 25}, {DEP: 30, IDS["paper"][0]: 10},
                 staffing=1, goods_sales=2500, profit_after_reserves=400),
        # BBB: at the floor, half staffed; one bank level at a loss, three in profit
        building(201, funding.UC, 2, 4, UC_PLAIN, {DEP: 8}, staffing=2, goods_sales=8 * BASE * 0.25, profit_after_reserves=1),
        building(202, funding.BANK, 2, 1, BANK_PM, {}, {DEP: 1}, staffing=1, goods_sales=10, profit_after_reserves=-5),
        building(203, funding.BANK, 2, 3, BANK_PM, {}, {DEP: 3}, staffing=3, goods_sales=10, profit_after_reserves=30),
        # the rest of the economy: transport, gold (fixed price) and plain sales
        building(301, "building_railway", 1, 2, None, {TR: 18}, staffing=2, goods_sales=540),
        building(302, "building_gold_mine", 2, 1, None, {GOLD: 1}, staffing=1, goods_sales=IDS["gold"][1]),
        building(303, "building_food_industry", 1, 1, None, {IDS["wood"][0]: 5}, staffing=1, goods_sales=6000),
    ]
    cap = jobs(UC_PLAIN)
    p = [pop(1, "clerks", 101, 10 * cap - 80, 1), pop(2, "clergymen", 101, 80, 1),
         pop(3, "laborers", 102, 5 * jobs(UC_TRAM), 3), pop(4, "clerks", 103, jobs(BANK_PM), 1),
         pop(5, "clerks", 201, 2 * cap, 2), pop(6, "clerks", 202, jobs(BANK_PM), 2),
         pop(7, "clerks", 203, 3 * jobs(BANK_PM), 2), pop(8, "laborers", 301, 500, 1)]
    return b, p


def read(text, market_field=False):
    owned = {}
    for sid, body in save.db_entries(save.top_section(text, "states")):
        owned[sid] = save.field(body, "country")
    countries, cmk = {}, {}
    for cid, body in save.db_entries(save.top_section(text, "country_manager")):
        countries[cid] = {"tag": save.field(body, "definition"), "gdp": save.channel_last(body, "gdp") or 0.0}
        cmk[cid] = save.field(body, "market")
    return funding.extract_funding(text, countries, owned, cmk)


class Bands(unittest.TestCase):
    def test_thresholds(self):
        for r, b in ((0.25, "floor"), (0.26, "floor"), (0.27, "cheap"), (0.75, "cheap"), (0.76, "normal"), (1.0, "normal"),
                     (1.24, "normal"), (1.25, "dear"), (1.49, "dear"), (1.5, "very dear"), (1.73, "very dear"),
                     (1.74, "cap"), (1.75, "cap")):
            self.assertEqual(funding.band(r), b, r)
        self.assertIsNone(funding.band(None))


class Tree(unittest.TestCase):
    def test_reads_the_tree(self):
        self.assertGreater(PMS["pm_open_air_markets"]["out"]["deposits"], 0)
        self.assertGreater(PMS["pm_traditional_financial_services"]["in"]["deposits"], 0)
        self.assertGreater(jobs(UC_PLAIN), 0)
        self.assertIn("gold", FIXED)
        self.assertNotIn("deposits", FIXED)
        from tools.econ_bench.sectors import goods_list
        self.assertEqual([g for g, _ in goods_list()][DEP], "deposits")


class Standard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b, p = standard()
        cls.f = read(world(b, p))

    def test_markets_and_owners(self):
        f = self.f
        self.assertNotIn("error", f)
        self.assertEqual(list(f["markets"]), ["AAA", "BBB"])          # by GDP
        self.assertEqual(f["markets"]["AAA"]["tags"], ["AAA", "CCC"])
        self.assertEqual(f["markets"]["AAA"]["gdp"], 950)
        self.assertEqual((f["market_source"], f["market_owner_source"]), ("state field", "market_manager"))

    def test_supply_demand_and_price(self):
        a, b, w = self.f["markets"]["AAA"], self.f["markets"]["BBB"], self.f["world"]
        self.assertEqual((a["uc"]["deposits_out"], a["banks"]["deposits_in"]), (30, 30))
        self.assertAlmostEqual(a["supply_demand"], 1.0)
        self.assertAlmostEqual(a["price_ratio"], 1.0)                 # the building with transport is left out
        self.assertEqual(a["price_quantity"], 20)
        self.assertEqual(a["band"], "normal")
        self.assertAlmostEqual(b["supply_demand"], 2.0)
        self.assertAlmostEqual(b["price_ratio"], 0.25)
        self.assertEqual(b["band"], "floor")
        self.assertAlmostEqual(w["supply_demand"], 38 / 34)
        self.assertAlmostEqual(w["price_ratio"], (20 * BASE + 2 * BASE) / 28 / BASE)
        self.assertEqual(w["deposits_out_other"], 0)

    def test_staffing(self):
        a, b, w = self.f["markets"]["AAA"], self.f["markets"]["BBB"], self.f["world"]
        self.assertTrue(self.f["pops_read"])
        self.assertEqual(a["uc"]["levels"], 15)
        self.assertEqual(a["uc"]["capacity"], 10 * jobs(UC_PLAIN) + 5 * jobs(UC_TRAM))
        self.assertAlmostEqual(a["uc"]["staffing"], 1.0)
        self.assertAlmostEqual(b["uc"]["staffing"], 0.5)
        self.assertAlmostEqual(b["uc"]["staffing_save"], 0.5)
        self.assertEqual(b["uc"]["buildings_understaffed"], 1)
        self.assertAlmostEqual(b["banks"]["staffing"], 1.0)
        self.assertAlmostEqual(w["uc"]["staffing"], (15 + 2) / 19, places=2)
        nominal = PMS["pm_open_air_markets"]["out"]["deposits"]
        self.assertAlmostEqual(a["uc"]["output_over_nominal"], 30 / (15 * nominal))

    def test_bank_profit(self):
        a, b, w = self.f["markets"]["AAA"], self.f["markets"]["BBB"], self.f["world"]
        self.assertEqual(a["banks"]["profit_per_level"], 400)
        self.assertEqual(a["banks"]["loss_share"], 0)
        self.assertAlmostEqual(b["banks"]["profit_per_level"], 25 / 4)
        self.assertAlmostEqual(b["banks"]["loss_share"], 0.25)
        self.assertAlmostEqual(w["banks"]["loss_share"], 0.2)
        self.assertAlmostEqual(w["bank_profit_per_level_median_market"], (400 + 25 / 4) / 2)

    def test_fixed_price_transport_and_pop_types(self):
        a, w = self.f["markets"]["AAA"], self.f["world"]
        fp = w["fixed_price"]
        self.assertEqual(list(fp["by_good"]), ["gold"])
        self.assertAlmostEqual(fp["share"], IDS["gold"][1] / w["building_sales"])
        self.assertEqual(fp["share_ex_gold"], 0)
        self.assertEqual(a["transport"]["urban_center"], 2)
        self.assertEqual(a["transport"]["other"], 18)
        self.assertAlmostEqual(a["transport"]["urban_center_share"], 0.1)
        self.assertEqual(w["transport_by_type"], {"building_railway": 18, funding.UC: 2})
        self.assertEqual(w["uc_pop_types"]["clergymen"], 80)
        self.assertEqual(w["uc_pop_types"]["clerks"], 10 * jobs(UC_PLAIN) - 80 + 2 * jobs(UC_PLAIN))

    def test_gates(self):
        g = {x["key"]: x for x in self.f["gates"]}
        self.assertEqual(len(g), len(funding.GATES))
        self.assertFalse(g["funding_supply_demand"]["ok"])            # 38 / 34 = 1.12
        self.assertEqual(g["funding_top20_out_of_band"]["value"], 1)
        self.assertIn("BBB 0.25", g["funding_top20_out_of_band"]["detail"])
        self.assertEqual(g["funding_markets_clamped"]["value"], 1)
        self.assertFalse(g["funding_markets_clamped"]["ok"])
        self.assertFalse(g["funding_uc_staffing"]["ok"])              # 0.89
        self.assertFalse(g["funding_bank_loss_share"]["ok"])          # 20%
        self.assertTrue(g["funding_fixed_price_ex_gold_share"]["ok"])


class Passing(unittest.TestCase):
    def test_all_gates_pass(self):
        b = [building(101, funding.UC, 1, 10, UC_PLAIN, {DEP: 20}, staffing=9.5, goods_sales=20 * BASE * 1.1),
             building(103, funding.BANK, 1, 1, BANK_PM, {}, {DEP: 21}, staffing=1, goods_sales=2500, profit_after_reserves=1),
             building(201, funding.UC, 2, 4, UC_PLAIN, {DEP: 8}, staffing=4, goods_sales=8 * BASE * 0.8),
             building(202, funding.BANK, 2, 1, BANK_PM, {}, {DEP: 8}, staffing=1, goods_sales=10, profit_after_reserves=2)]
        f = read(world(b))
        self.assertEqual([g["ok"] for g in f["gates"]], [True] * len(funding.GATES), f["gates"])
        md, bad = funding.gate_lines("run-1", "1947.1.1", f)
        self.assertEqual(bad, 0)
        self.assertTrue(all("PASS" in x for x in md))

    def test_gate_edges(self):
        self.assertTrue(funding._judge(0.9, 0.9, 1.1, False))
        self.assertTrue(funding._judge(1.1, 0.9, 1.1, False))
        self.assertFalse(funding._judge(0.15, None, 0.15, True))      # "< 15%" is strict
        self.assertTrue(funding._judge(0, None, 0, False))
        self.assertIsNone(funding._judge(None, 0.9, None, False))

    def test_bank_without_supply_fails(self):
        b = [building(103, funding.BANK, 1, 1, BANK_PM, {}, {DEP: 0}, staffing=1, profit_after_reserves=1)]
        f = read(world(b))
        self.assertEqual(f["markets"]["AAA"]["band"], "no supply")
        g = {x["key"]: x for x in f["gates"]}
        self.assertEqual(g["funding_top20_out_of_band"]["value"], 1)
        self.assertEqual(g["funding_markets_clamped"]["value"], 1)


class Soft(unittest.TestCase):
    def test_missing_fields_give_none(self):
        # no sales, profit, staffing or production methods; no pops; no market field anywhere; no market section
        b = [building(101, funding.UC, 1, 10, None, {DEP: 20}), building(103, funding.BANK, 1, 2, None, {}, {DEP: 20}),
             building(104, funding.UC, 2, 1), "105={\n}\n", "106=none\n"]
        f = read(world(b, state_market=False, owners=False))
        self.assertNotIn("error", f)
        a = f["markets"]["AAA"]
        self.assertEqual((f["market_source"], f["market_owner_source"], f["pops_read"]), ("none", None, False))
        self.assertEqual(sorted(f["markets"]), ["AAA", "BBB", "CCC"])
        self.assertAlmostEqual(a["supply_demand"], 1.0)
        for v in (a["price_ratio"], a["band"], a["uc"]["staffing"], a["uc"]["employed"], a["uc"]["capacity"],
                  a["uc"]["nominal_out"], a["banks"]["profit_per_level"], a["banks"]["loss_share"],
                  f["world"]["uc_pop_types"], f["world"]["fixed_price"]["share"], f["markets"]["BBB"]["supply_demand"]):
            self.assertIsNone(v)
        g = {x["key"]: x["ok"] for x in f["gates"]}
        self.assertTrue(g["funding_supply_demand"])
        # no sales reading: the top-20 gate falls back to the price that supply/demand 1.0 implies
        self.assertTrue(g["funding_top20_out_of_band"])
        for k in ("funding_markets_clamped", "funding_uc_staffing",
                  "funding_bank_loss_share", "funding_fixed_price_ex_gold_share"):
            self.assertIsNone(g[k], k)
        self.assertTrue(any("not evaluated" in x for x in funding.gate_lines("r", "d", f)[0]))
        json.dumps(f)

    def test_country_market_field(self):
        b, p = standard()
        f = read(world(b, p, state_market=False, owners=False, country_market=True))
        self.assertEqual(f["market_source"], "country field")
        self.assertEqual(f["markets"]["AAA"]["tags"], ["AAA", "CCC"])   # label: largest member by GDP
        self.assertAlmostEqual(f["markets"]["AAA"]["supply_demand"], 1.0)

    def test_empty_and_broken_input(self):
        f = funding.extract_funding("", {}, {}, {})
        self.assertNotIn("error", f)
        self.assertEqual(f["markets"], {})
        self.assertIsNone(f["world"]["supply_demand"])
        self.assertEqual([g["ok"] for g in f["gates"]], [None] * len(funding.GATES))
        self.assertIn("error", funding.extract_funding(None, {}, {}, {}))   # never raises
        self.assertTrue(funding.section([("run-1", {"date": "1947.1.1", "funding": {"error": "x"}}),
                                         ("run-1", {"date": "1946.1.1"})]))


class Hooks(unittest.TestCase):
    """save.extract records the block; the report section, the subcommand and the comparison rows read it."""

    @classmethod
    def setUpClass(cls):
        b, p = standard()
        cls.tmp = tempfile.TemporaryDirectory()
        cls.path = os.path.join(cls.tmp.name, "1947.1.1.v3")
        with open(cls.path, "wb") as fh:
            fh.write(b"SAV0100\n" + world(b, p).encode("utf-8"))
        cls.sample = save.extract(cls.path)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_extract_records_the_block(self):
        f = self.sample["funding"]
        self.assertNotIn("error", f)
        self.assertAlmostEqual(f["markets"]["AAA"]["price_ratio"], 1.0)
        json.dumps(self.sample)

    def test_section_and_exit_code(self):
        flags = []
        text = "\n".join(funding.section([("run-1", self.sample)], flags))
        self.assertEqual(flags, [5])
        self.assertIn("## Funding", text)
        self.assertIn("| AAA |", text)
        self.assertIn("**FAIL run-1, 1947.1.1: Bank levels at a loss: 20.0%, gate < 15%.**", text)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = funding.main(self.path)
        self.assertEqual(code, 1)
        self.assertIn("| BBB |", out.getvalue())

    def test_first_sample_is_gated(self):
        later = json.loads(json.dumps(self.sample))
        later["date"] = "1948.1.1"
        for g in later["funding"]["gates"]:
            g["ok"], g["value"] = True, 0
        flags = []
        funding.section([("run-1", later), ("run-1", self.sample)], flags)
        self.assertEqual(flags, [5])                                   # by parsed date, not by order

    def test_comparison_rows(self):
        series = {"run-1": {1947: {"funding": funding.world_view(self.sample)}, 1948: {"funding": {}}},
                  "run-2": {1947: {}}}
        agg = {"funding": funding.aggregate(series, [1947, 1948], aggregate.summary)}
        self.assertEqual(list(agg["funding"]), [1947])
        rows = {r["metric"]: r for r in funding.gate_rows(agg)}
        self.assertEqual(rows["funding_supply_demand"]["verdict"], "high")
        self.assertEqual(rows["funding_uc_staffing"]["verdict"], "low")
        self.assertEqual(rows["funding_fixed_price_ex_gold_share"]["verdict"], "ok")
        self.assertEqual(rows["funding_bank_loss_share"]["year"], 1947)
        self.assertEqual(funding.gate_rows({}), [])


if __name__ == "__main__":
    unittest.main(warnings="ignore")   # the tree readers of econ_bench leave files to the collector
