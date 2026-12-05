#!/usr/bin/env python3
"""Self-test of tools/start_history/funding.py (and balance.py's untraded-goods exclusion).

No save exists in the repository, so the save here is synthetic: text built in the layout the econ_bench readers
expect (top-level sections with a `database`, one-tab fields). That tests that --measure reads the fields it names,
not that a real save has them. The history is synthetic too (small buildings files written to a temporary folder);
production method amounts, goods and technologies are read from the tree, never written here. One test pins the
per-market result of the provisional table on the tree's history (it runs `git blame`, about half a minute, and is
skipped once the table has been measured from a save).

    python3 .claude/tools/tests/test_start_history_funding.py
"""
import contextlib
import io
import math
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, REPO)

from tools.start_history import balance, emit, funding as F, parse  # noqa: E402
from tools.start_history import __main__ as cli  # noqa: E402

PMS, GROUPS, UC_OUT, BANK_IN = F.recipes(REPO)
UC_PMS, BANK_PMS = list(UC_OUT), list(BANK_IN)
OPEN, ARCADE = UC_PMS[0], UC_PMS[1]
TRAD, POSTWAR = BANK_PMS[0], BANK_PMS[1]
BAND = (0.9, 1.1)


def country(states, supply=None, by_levels=False):
    """states: {state: (supply, [(key, levels, intake)] or [(key, levels, intake, locked)], new)}; new is None, or
    (intake, ok) for a block the state may get."""
    out = {}
    for st, (sup, blocks, new) in states.items():
        out[st] = {"supply": sup, "blocks": [tuple(b) + (False,) * (4 - len(b)) for b in blocks],
                   "new": (("new", "X", st), new[0]) if new else None, "new_ok": bool(new and new[1])}
    return {"supply": sum(d["supply"] for d in out.values()) if supply is None else supply, "by_levels": by_levels,
            "states": out}


def one(supply, blocks, locked=()):
    """One country without state-level supply: blocks and locked are lists of (levels, intake), a state each."""
    st = {"S%d" % i: (0, [(i, lv, k)], None) for i, (lv, k) in enumerate(blocks)}
    st.update({"L%d" % i: (0, [("L%d" % i, lv, k, True)], None) for i, (lv, k) in enumerate(locked)})
    return {"AAA": country(st, supply, True)}


def solve(countries, band=(0.9, 1.1), **kw):
    kw.setdefault("ref_intake", 100)
    m = F.Market(countries)
    p = m.solve(band, **kw)
    p["free"] = {k: n for k, n in p["levels"].items() if k not in m.locked}
    return p


class Arithmetic(unittest.TestCase):
    def test_price_rule(self):
        self.assertEqual(F.implied_price(100, 100), 1.0)
        self.assertAlmostEqual(F.implied_price(110, 100), 1.075)
        self.assertAlmostEqual(F.implied_price(100, 125), 1 - 0.75 * 0.25)
        self.assertEqual(F.implied_price(200, 100), 1.75)
        self.assertEqual(F.implied_price(900, 100), 1.75)
        self.assertEqual(F.implied_price(100, 200), 0.25)
        self.assertEqual(F.implied_price(0, 50), 0.25)
        self.assertEqual(F.implied_price(50, 0), 1.75)
        self.assertIsNone(F.implied_price(0, 0))

    def test_ratio_and_band(self):
        self.assertIsNone(F.ratio(0, 0))
        self.assertEqual(F.ratio(5, 0), math.inf)
        self.assertEqual(F.ratio(90, 100), 0.9)
        self.assertTrue(F.in_band(0.9, BAND))
        self.assertTrue(F.in_band(1.1, BAND))
        self.assertTrue(F.in_band(None, BAND))
        self.assertFalse(F.in_band(1.11, BAND))
        self.assertFalse(F.in_band(math.inf, BAND))

    def test_spread_change_pro_rata(self):
        got, left = F.spread_change(10, {"A": 3, "B": 1}, {"A": None, "B": None})
        self.assertEqual((got, left), ({"A": 8, "B": 2}, 0))    # 7.5 / 2.5: the remainders tie, the first key wins
        got, left = F.spread_change(4, {"A": 88, "B": 12}, {"A": None, "B": None})
        self.assertEqual((got, left), ({"A": 4, "B": 0}, 0))

    def test_spread_change_caps(self):
        got, left = F.spread_change(6, {"A": 9, "B": 1}, {"A": 2, "B": 3})
        self.assertEqual((got, left), ({"A": 2, "B": 3}, 1))
        got, left = F.spread_change(5, {"A": 1, "B": 0}, {"A": 3, "B": 4})
        self.assertEqual((got, left), ({"A": 3, "B": 2}, 0))
        self.assertEqual(F.spread_change(3, {}, {}), ({}, 3))
        self.assertEqual(F.spread_change(0, {"A": 1}, {"A": None}), ({"A": 0}, 0))

    def test_spread_blocks(self):
        self.assertEqual(F.spread_blocks([6, 3, 1], 5), [3, 2, 0])
        self.assertEqual(F.spread_blocks([6, 3, 1], 20), [12, 6, 2])
        self.assertEqual(F.spread_blocks([0], 3), [3])
        self.assertEqual(F.spread_blocks([], 3), [])
        self.assertEqual(sum(F.spread_blocks([1, 1, 1], 2)), 2)

    def test_throughput(self):
        row = {"uc_deposits": 95729.0, "uc_nominal": 83750.0, "uc_staffing": 0.8}
        t, how, raw = F.row_throughput(row)
        self.assertAlmostEqual(t, 95729 / (83750 * 0.8))
        self.assertEqual((how, raw), ("measured", t))
        self.assertEqual(F.row_throughput({"uc_deposits": 10, "uc_nominal": 100, "uc_staffing": 1.0}),
                         (0.8, "clamped", 0.1))
        self.assertEqual(F.row_throughput({"uc_deposits": 500, "uc_nominal": 100, "uc_staffing": 1.0}),
                         (2.0, "clamped", 5.0))
        self.assertEqual(F.row_throughput({"uc_deposits": 190, "uc_nominal": 100, "uc_staffing": 1.0})[:2],
                         (1.9, "measured"))
        # staffing under 0.5: the output says little about full staffing, the default applies and the row is listed
        self.assertEqual(F.row_throughput({"uc_deposits": 60, "uc_nominal": 100, "uc_staffing": 0.4}, 1.3),
                         (1.3, "excluded", 1.5))
        for missing in ({"uc_deposits": None, "uc_nominal": 100, "uc_staffing": 1.0},
                        {"uc_deposits": 10, "uc_nominal": None, "uc_staffing": 1.0},
                        {"uc_deposits": 10, "uc_nominal": 100, "uc_staffing": None},
                        {"uc_deposits": 10, "uc_nominal": 100, "uc_staffing": 0.0}, {}):
            self.assertEqual(F.row_throughput(missing, 1.3), (1.3, "default", None))

    def test_urbanization_drift(self):
        rec = {"AAA": 100.0, "BBB": 200.0, "CCC": 50.0, "DDD": 0.0}
        cur = {"AAA": 110.0, "BBB": 175.0, "DDD": 40.0}
        self.assertEqual(F.urbanization_drift(rec, cur), [("BBB", 200.0, 175.0), ("CCC", 50.0, 0.0)])


class CountryMode(unittest.TestCase):
    """Countries without state-level supply: the change goes over the blocks by their current levels."""

    def test_inside_the_band_nothing_moves(self):
        p = solve(one(1000, [(10, 100)]))
        self.assertEqual((p["levels1"], p["free"], p["fits"]), (10, {0: 10}, True))
        self.assertEqual(solve(one(1100, [(10, 100)]))["levels1"], 10)
        self.assertEqual(solve(one(900, [(7, 100), (3, 100)]))["free"], {0: 7, 1: 3})

    def test_grows_by_the_smallest_change(self):
        # 2,000 over 10 levels of 100 = 2.0; 19 levels give 1.053 (18 give 1.111, outside)
        p = solve(one(2000, [(6, 100), (4, 100)]))
        self.assertEqual(p["levels1"], 19)
        self.assertEqual(p["free"], {0: 11, 1: 8})
        self.assertAlmostEqual(p["ratio1"], 2000 / 1900)
        self.assertTrue(p["fits"])
        self.assertEqual(p["unplaced"], 0)

    def test_cuts_by_the_smallest_change(self):
        p = solve(one(500, [(6, 100), (4, 100)]))
        self.assertEqual((p["levels1"], p["free"]), (5, {0: 3, 1: 2}))
        self.assertEqual(solve(one(540, [(10, 100)]))["levels1"], 6)     # 0.90 at 6 levels: the edge counts
        # a count far above what the supply funds is still cut (the growth bound does not stop a cut)
        self.assertEqual(solve(one(190, [(26, 30)]), n_max=9)["levels1"], 7)

    def test_no_whole_number_fits(self):
        p = solve(one(130, [(3, 100)]))          # 1 level 1.30, 2 levels 0.65: 1.30 is closer to 1.0
        self.assertEqual((p["levels1"], p["fits"]), (1, False))
        p = solve(one(160, [(1, 100)]))          # 1 level 1.60, 2 levels 0.80: 0.80 is closer
        self.assertEqual((p["levels1"], p["fits"]), (2, False))
        self.assertEqual(solve(one(160, [(2, 100)]))["levels1"], 2)      # ...and stays there on a rerun
        self.assertEqual(solve(one(130, [(1, 100)]))["levels1"], 1)

    def test_single_level_rule(self):
        p = solve(one(75, [(4, 100)]))           # one level gives exactly 0.75: it stays
        self.assertEqual((p["levels1"], p["single_dropped"]), (1, False))
        p = solve(one(74, [(4, 100)]))           # under 0.75: none
        self.assertEqual((p["levels1"], p["single_dropped"], p["demand1"]), (0, True, 0.0))
        self.assertEqual(p["ratio1"], math.inf)
        new = {"AAA": country({"S": (0, [], (100, True))}, 74, True)}
        self.assertEqual(solve(new)["levels1"], 0)
        new = {"AAA": country({"S": (0, [], (100, True))}, 95, True)}
        p = solve(new)
        self.assertEqual((p["levels1"], p["fits"]), (1, True))

    def test_no_supply_removes_every_free_level(self):
        p = solve(one(0, [(3, 100), (2, 50)]))
        self.assertEqual((p["levels1"], p["ratio1"], p["fits"]), (0, None, True))

    def test_empty_market(self):
        p = solve(one(0, []))
        self.assertEqual((p["levels1"], p["fits"], p["ratio1"]), (0, True, None))
        p = solve(one(500, []))                  # supply, no block: nothing to place on
        self.assertEqual((p["levels1"], p["ratio1"], p["unplaced"]), (0, math.inf, 5))

    def test_locked_levels_count_and_hold(self):
        # 14 locked levels of 30 against 324: 0.77; the rule wants 12 (0.90), -2, and can place none
        p = solve(one(324, [], locked=[(14, 30)]))
        self.assertEqual((p["levels1"], p["unplaced"], p["fits"]), (14, -2, False))
        # the free block absorbs what it can: 4 free + 6 locked of 100 against 500 -> the 4 go, 1 more is wanted
        p = solve(one(500, [(4, 100)], locked=[(6, 100)]))
        self.assertEqual((p["free"], p["levels1"], p["unplaced"]), ({0: 0}, 6, -1))
        # every block locked and more wanted
        p = solve(one(2000, [], locked=[(10, 100)]))
        self.assertEqual((p["levels1"], p["unplaced"]), (10, 9))

    def test_no_block_more_than_doubles(self):
        # 4,000 wants 37 levels; blocks of 6, 3 and 1 may reach 12, 6 and 2
        p = solve(one(4000, [(6, 100), (3, 100), (1, 100)]))
        self.assertEqual(p["free"], {0: 12, 1: 6, 2: 2})
        self.assertEqual((p["levels1"], p["fits"], p["unplaced"]), (20, False, 17))
        # under the cap the growth follows the blocks' levels, and no block takes it all
        self.assertEqual(solve(one(1500, [(6, 100), (3, 100), (1, 100)]))["free"], {0: 9, 1: 4, 2: 1})
        # a block that does not exist yet has no cap
        new = {"AAA": country({"S": (0, [], (100, True))}, 1000, True)}
        self.assertEqual(solve(new)["levels1"], 10)

    def test_countries_furthest_from_their_share_move_first(self):
        cs = {"AAA": country({"A": (0, [("a", 5, 100)], None)}, 1500, True),
              "BBB": country({"B": (0, [("b", 5, 100)], None)}, 500, True),
              "CCC": country({}, 0, True)}
        p = solve(cs)                            # +9: AAA is far below 3/4 of the market; it doubles, BBB takes 4
        self.assertEqual(p["free"], {"a": 10, "b": 9})
        cs = {"AAA": country({"A": (0, [("a", 5, 100)], None)}, 450, True),
              "BBB": country({"B": (0, [("b", 5, 100)], None)}, 50, True)}
        p = solve(cs)                            # 0.5 -> -5: BBB holds 5 against a share of 0.5 and gives first;
        self.assertEqual(p["free"], {"a": 4, "b": 1})       # at 4.5 each over its share the larger count gives

    def test_methods_with_different_intake(self):
        p = solve(one(1000, [(10, 30), (10, 45)]))           # 750 -> 1.33
        self.assertTrue(BAND[0] <= p["ratio1"] <= BAND[1])
        self.assertAlmostEqual(p["demand1"], sum(n * k for n, k in zip(p["free"].values(), (30, 45))))
        self.assertEqual(p, solve(one(1000, [(10, 30), (10, 45)])))


class StateMode(unittest.TestCase):
    """Countries with state-level supply: the fewest levels move, each to the state furthest from its share."""

    def test_inside_the_band_nothing_moves_however_the_banks_sit(self):
        cs = {"X": country({"A": (600, [("a", 2, 100)], None), "B": (400, [("b", 8, 100)], None),
                            "C": (0, [("c", 0 + 1, 100)], None)})}
        self.assertEqual(solve(cs)["free"], {"a": 2, "b": 8, "c": 1})      # 1,000 / 1,100: inside, untouched

    def test_growth_goes_to_the_state_furthest_below_its_share(self):
        # 15 levels sit in C (no cities); the cities are in A (no block) and B (1 level); 3,000 funds about 28
        cs = {"X": country({"A": (2000, [], (100, True)), "B": (1000, [("b", 1, 100)], None),
                            "C": (0, [("c", 15, 100)], None)})}
        p = solve(cs)
        self.assertEqual(p["levels1"], 28)
        self.assertEqual(p["free"]["c"], 15)                 # what is not part of the change stays where it is
        self.assertEqual((p["free"][("new", "X", "A")], p["free"]["b"]), (11, 2))    # +12, towards 2 : 1 of 13
        self.assertTrue(p["fits"])

    def test_cut_comes_from_the_state_furthest_above_its_share(self):
        cs = {"X": country({"A": (800, [("a", 4, 100)], None), "B": (200, [("b", 3, 100)], None),
                            "C": (0, [("c", 13, 100)], None)})}
        p = solve(cs)                            # 1,000 against 2,000: -9, all from C, which has no cities
        self.assertEqual((p["levels1"], p["free"]), (11, {"a": 4, "b": 3, "c": 4}))
        cs = {"X": country({"A": (450, [("a", 9, 100)], None), "B": (50, [("b", 1, 100)], None)})}
        p = solve(cs)                            # -5: A's share of 5 is 4.5, B's 0.5; A gives 4, and on the tie
        self.assertEqual((p["levels1"], p["free"]), (5, {"a": 4, "b": 1}))      # (0.5 over each) the larger count

    def test_band_search_moves_levels_to_another_method(self):
        # C3: 61 a week against one post-war (46) and one traditional (31) level: 0.79. Cutting either level crosses
        # the band (1.33, 1.97); two traditional levels fit (0.98). The search finds them, a rerun moves nothing.
        cs = {"X": country({"A": (36.6, [("a", 1, 46)], None), "B": (24.4, [("b", 1, 31)], None)})}
        p = solve(cs)
        self.assertEqual((p["free"], p["fits"], p["refitted"]), ({"a": 0, "b": 2}, True, True))
        self.assertAlmostEqual(p["ratio1"], 61 / 62)
        again = solve({"X": country({"A": (36.6, [], None), "B": (24.4, [("b", 2, 31)], None)})})
        self.assertEqual((again["free"], again["refitted"]), ({"b": 2}, False))

    def test_band_search_prefers_fewest_levels_then_ratio_then_state(self):
        cs = {"X": country({"A": (36.6, [("a", 1, 46)], None), "B": (24.4, [("b", 1, 31)], None)})}
        m = F.Market(cs)
        m.lv = {"a": 1, "b": 1}
        self.assertTrue(m.refit(BAND))
        self.assertEqual(m.lv, {"a": 0, "b": 2})       # 2 levels changed; no 1-level change fits
        # a gain needs urban-center supply in the state: B without cities cannot take the level
        cs = {"X": country({"A": (61, [("a", 1, 46)], None), "B": (0, [("b", 1, 31)], None)})}
        p = solve(cs)
        self.assertFalse(p["refitted"])
        self.assertFalse(p["fits"])

    def test_band_search_finds_nothing_and_says_so(self):
        cs = {"X": country({"A": (70, [("a", 1, 46)], None)})}        # 1 level 1.52, 2 levels 0.76
        p = solve(cs)
        self.assertEqual((p["fits"], p["refitted"]), (False, False))
        m = F.Market({"X": country({"A": (70, [("a", 1, 46)], None)})})
        self.assertFalse(m.refit(BAND))

    def test_band_search_respects_locks_and_new_blocks(self):
        # the traditional level sits in a locked block: the search may not add to it; a state with no block may
        # get its new one only when it has supply and permission
        cs = {"X": country({"A": (36.6, [("a", 1, 46)], None), "B": (24.4, [("b", 1, 31, True)], None)})}
        p = solve(cs)
        self.assertEqual(p["levels"]["b"], 1)
        cs = {"X": country({"A": (36.6, [("a", 1, 46)], None), "B": (24.4, [], (31, True))})}
        p = solve(cs)
        self.assertTrue(p["fits"])
        self.assertEqual(p["levels"][("new", "X", "B")] * 31 + p["levels"]["a"] * 46, 62)

    def test_new_block_needs_the_states_supply_and_permission(self):
        # A funds a level but may not hold a block (new_ok False): the growth stays on the existing block
        cs = {"X": country({"A": (1900, [], (100, False)), "B": (100, [("b", 10, 100)], None)})}
        p = solve(cs)
        self.assertEqual((p["free"]["b"], p["free"][("new", "X", "A")]), (19, 0))
        # nothing can grow at all: reported
        cs = {"X": country({"A": (2000, [], (100, False))})}
        p = solve(cs)
        self.assertEqual((p["levels1"], p["unplaced"]), (0, 19))
        # a state with a locked block gets no second block and no levels
        cs = {"X": country({"A": (1000, [("a", 2, 100, True)], None), "B": (1000, [("b", 2, 100)], None)})}
        p = solve(cs)
        self.assertEqual((p["levels"]["a"], p["levels"]["b"], p["levels1"]), (2, 17, 19))

    def test_countries_by_supply_with_locked_levels_counting(self):
        cs = {"X": country({"A": (300, [("a", 9, 100, True)], None), "A2": (0, [("a2", 1, 100)], None)}),
              "Y": country({"B": (1700, [("b", 2, 100)], None)})}
        p = solve(cs)                            # 2,000 against 1,200: +7, all to Y (X is over its share already)
        self.assertEqual((p["levels1"], p["levels"]), (19, {"a": 9, "a2": 1, "b": 9}))

    def test_single_level_and_no_supply(self):
        self.assertEqual(solve({"X": country({"A": (0, [("a", 3, 100)], None)})})["free"], {"a": 0})
        p = solve({"X": country({"A": (70, [("a", 3, 100)], None)})})
        self.assertEqual((p["levels1"], p["single_dropped"]), (0, True))

    def test_no_supply_in_the_bank_states_spreads_by_current_levels(self):
        # N8: the cities are in A, which may not hold a block; the banks sit in B and C, which have no cities
        cs = {"X": country({"A": (2000, [], (100, False)), "B": (0, [("b", 6, 100)], None),
                            "C": (0, [("c", 3, 100)], None)})}
        m = F.Market(cs)
        p = m.solve(BAND, ref_intake=100)
        self.assertEqual((p["levels1"], p["levels"]["b"], p["levels"]["c"]), (19, 13, 6))    # +10 at 6 : 3
        self.assertEqual(m.fallback, {"X"})
        cs = {"X": country({"A": (500, [], (100, False)), "B": (0, [("b", 6, 100)], None),
                            "C": (0, [("c", 3, 100)], None)})}
        p = solve(cs)                            # -4, again by the levels: neither state is emptied
        self.assertEqual((p["levels1"], p["free"]["b"], p["free"]["c"]), (5, 3, 2))

    def test_second_round_is_needed(self):
        # growth goes to A (the cities, intake 100), a cut comes from C (no cities, intake 30): the first pass can
        # only cross the band (1.38 -> 0.78), the second takes C's level and lands on 0.90. One round would leave
        # a result that a rerun moves.
        def cs():
            return {"X": country({"A": (180, [("a", 1, 100)], None), "C": (0, [("c", 1, 30)], None)})}
        p = solve(cs())
        self.assertEqual((p["free"], p["fits"], p["capped"]), ({"a": 2, "c": 0}, True, False))
        m = F.Market(cs())
        one = m.solve(BAND, ref_intake=100, rounds=1)
        # one round crosses the band (a 2, c 1: 0.78); the band search then takes C's level, the same fixed point
        self.assertEqual((one["levels"], one["fits"], one["capped"], one["refitted"]),
                         ({"a": 2, "c": 0}, True, True, True))
        self.assertFalse(p["refitted"])

    def test_result_is_a_fixed_point_with_mixed_methods(self):
        """N1: whatever the supply, running the rule on its own result moves nothing (blocks of three intakes, a
        new block at a fourth, a locked block)."""
        def build(levels, sup):
            new_lv = levels.get("n", 0)
            a = [("a", levels["a"], 30)] if levels["a"] else []
            b = [("b", levels["b"], 45)] if levels["b"] else []
            n = [("n", new_lv, 55)] if new_lv else []            # the new block, once written, is a block
            return {"X": country({"A": (sup * 0.5, a, (55, True) if not a else None),
                                  "B": (sup * 0.2, b, (55, True) if not b else None),
                                  "C": (sup * 0.3, n, (55, True) if not n else None),
                                  "D": (0, [("d", 2, 85, True)], None)})}
        moved = 0
        for sup in range(0, 2600, 37):
            p = solve(build({"a": 6, "b": 9}, sup), ref_intake=55)
            lv = {"a": p["levels"].get("a", 0), "b": p["levels"].get("b", 0),
                  "n": p["levels"].get("n", 0) + sum(v for k, v in p["levels"].items() if k[:1] == ("new",) and k[2] == "C")}
            for k, v in p["levels"].items():                     # new blocks in A or B after their old one went
                if k[:1] == ("new",) and k[2] in ("A", "B") and v:
                    self.fail("a block was removed and made again in one run: %r" % (p["levels"],))
            moved += (lv["a"], lv["b"], lv["n"]) != (6, 9, 0)
            q = solve(build(lv, sup), ref_intake=55)
            again = {"a": q["levels"].get("a", 0), "b": q["levels"].get("b", 0),
                     "n": q["levels"].get("n", 0) + sum(v for k, v in q["levels"].items() if k[:1] == ("new",))}
            self.assertEqual(again, lv, "supply %d: a rerun moved levels" % sup)
            self.assertEqual(q["ratio1"], p["ratio1"])
        self.assertGreater(moved, 40)


class Table(unittest.TestCase):
    def rows(self):
        return [{"market": "AAA", "state": "STATE_B", "tag": "BBB", "uc": {OPEN: 3, ARCADE: 5}, "uc_deposits": 12.5,
                 "uc_nominal": 10.0, "uc_staffing": 0.95, "bank": {POSTWAR: 2}, "bank_deposits": None},
                {"market": "AAA", "state": None, "tag": "AAA", "uc": {OPEN: 10}, "uc_deposits": 0, "uc_nominal": None,
                 "uc_staffing": None, "bank": {}, "bank_deposits": 4}]

    def load(self, text):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "t.tsv")
            open(p, "w", encoding="utf-8").write(text)
            return F.load_table(p)

    def test_round_trip(self):
        text = F.table_text(self.rows(), UC_PMS, BANK_PMS, ["a comment", "another"], "abc1234",
                            {"AAA": 1234.4, "BBB": 20}, "state field; owners from market_manager")
        self.assertTrue(text.startswith("# a comment\n# another\n#save-rev\tabc1234\n#market-source\tstate field; "
                                        "owners from market_manager\n#urbanization\tAAA=1234 BBB=20\n"
                                        "#market\tstate\ttag\t"))
        got, meta = self.load(text)
        self.assertEqual(meta, {"provisional": False, "rev": "abc1234", "urbanization": {"AAA": 1234.0, "BBB": 20.0},
                                "market_source": "state field; owners from market_manager", "start_owner": []})
        self.assertEqual([(r["tag"], r["state"]) for r in got], [("AAA", None), ("BBB", "STATE_B")])
        b = got[1]
        self.assertEqual((b["uc"][OPEN], b["uc"][ARCADE], b["uc_deposits"], b["uc_nominal"], b["uc_staffing"]),
                         (3, 5, 12.5, 10, 0.95))
        self.assertEqual(b["bank"][POSTWAR], 2)
        self.assertIsNone(b["bank_deposits"])
        self.assertIsNone(got[0]["uc_nominal"])
        self.assertEqual(set(got[0]["uc"]), set(UC_PMS))
        self.assertEqual(set(got[0]["bank"]), set(BANK_PMS))

    def test_provisional_marker_and_missing_record(self):
        _, meta = self.load(F.table_text(self.rows(), UC_PMS, BANK_PMS, ["PROVISIONAL. typed in"]))
        self.assertEqual(meta, {"provisional": True, "rev": None, "urbanization": {}, "market_source": None,
                                "start_owner": []})

    def test_supply(self):
        r = self.rows()[0]
        nominal = 3 * UC_OUT[OPEN] + 5 * UC_OUT[ARCADE]
        self.assertAlmostEqual(F.row_supply(r, UC_OUT), nominal * 12.5 / (10 * 0.95))
        self.assertAlmostEqual(F.row_supply(self.rows()[1], UC_OUT, 1.3), 10 * UC_OUT[OPEN] * 1.3)
        r["uc"]["pm_not_a_method"] = 1
        with self.assertRaises(ValueError):
            F.row_supply(r, UC_OUT)

    def test_bad_header(self):
        with self.assertRaises(ValueError):
            self.load("#market\ttag\tuc_deposits\nAAA\tAAA\t1\n")

    def test_provisional_table(self):
        raw = open(F.TABLE, "rb").read()
        self.assertFalse(raw.startswith(b"\xef\xbb\xbf"))
        self.assertNotIn(b"\r", raw)
        rows, meta = F.load_table(F.TABLE)
        if not meta["provisional"]:
            self.skipTest("the table has been measured from a save")
        self.assertIn("funding --measure", raw.decode("utf-8"))
        self.assertIn("typed in", meta["market_source"])
        self.assertEqual(len(rows), 20)
        self.assertEqual(len({r["tag"] for r in rows}), 20)
        self.assertTrue(all(r["state"] is None for r in rows))
        mk = {r["tag"]: r["market"] for r in rows}
        self.assertEqual(len(set(mk.values())), 14)
        self.assertEqual({t for t, m in mk.items() if m == "USA"}, {"USA", "JAP"})
        self.assertEqual({t for t, m in mk.items() if m == "GBR"}, {"GBR", "CAN", "BOZ", "AST", "SAF"})
        self.assertEqual({t for t, m in mk.items() if m == "RUS"}, {"RUS", "DDR"})
        usa = next(r for r in rows if r["tag"] == "USA")
        self.assertEqual((usa["uc"][OPEN], usa["uc"][ARCADE], usa["uc_deposits"], usa["uc_nominal"]),
                         (606, 1372, 95729, 606 * 25 + 1372 * 50))
        self.assertAlmostEqual(F.row_throughput(usa)[0], 1.4286, 3)
        how = [F.row_throughput(r)[1] for r in rows]
        self.assertEqual((how.count("measured"), how.count("clamped"), how.count("default") + how.count("excluded")),
                         (19, 1, 0))
        for r in rows:
            F.row_nominal(r, UC_OUT)             # every method column is a method of the tree


class Methods(unittest.TestCase):
    def test_amounts_come_from_the_tree(self):
        self.assertEqual(UC_PMS, GROUPS[F.PMG_UC])
        self.assertEqual(BANK_PMS, GROUPS[F.PMG_BANKS])
        self.assertTrue(all(v > 0 for v in UC_OUT.values()))
        self.assertTrue(all(v > 0 for v in BANK_IN.values()))

    def test_best_method(self):
        pms = {"a": {"techs": []}, "b": {"techs": ["t1"]}, "c": {"techs": ["t2"]}}
        g = ["a", "b", "c"]
        self.assertEqual(F.best_method(g, pms, set()), "a")
        self.assertEqual(F.best_method(g, pms, {"t1"}), "b")
        self.assertEqual(F.best_method(g, pms, {"t1", "t2"}), "c")
        self.assertEqual(F.best_method(g, pms, None), "a")

    def test_spec_tag(self):
        self.assertEqual(F.spec_tag("HND", "STATE_PUNJAB"), "PAK")
        self.assertEqual(F.spec_tag("HND", "STATE_BOMBAY"), "HND")
        self.assertEqual(F.spec_tag("USA", "STATE_PUNJAB"), "USA")


# ---------------------------------------------------------------- synthetic save

def goods(name, d):
    if not d:
        return ""
    return "\t%s={\n\t\tgoods={\n%s\t\t}\n\t}\n" % (
        name, "".join("\t\t\t%d={\n\t\t\t\tvalue=%s\n\t\t\t}\n" % kv for kv in d.items()))


def building(bid, btype, state, levels, pms=(), out=None, inp=None, staffing=None):
    s = '%d={\n\tbuilding="%s"\n\tstate=%d\n\tlevels=%s\n' % (bid, btype, state, levels)
    if staffing is not None:
        s += "\tstaffing=%s\n" % staffing
    if pms:
        s += "\tproduction_methods={ %s }\n" % " ".join('"%s"' % p for p in pms)
    return s + goods("output_goods", out) + goods("input_goods", inp) + "}\n"


def section(name, entries):
    return "%s={\ndatabase={\n%s}\n}\n" % (name, "".join(entries))


GOODS = balance.goods_table(REPO)
DEP = [g["good"] for g in GOODS].index("deposits")
OTHER = 0 if DEP else 1
REGIONS = {101: "STATE_A1", 102: "STATE_A2", 201: "STATE_B1", 301: "STATE_C1", 401: "STATE_D1"}


def save_text(owners=True, state_market=False, regions=True, country_market=True, sound=False, output=True):
    """A save in the layout the readers expect. sound=True gives every urban center staffing and an output of 1.2 x
    the tree's nominal (what --measure accepts); the default leaves half of the rows without a usable throughput."""
    mk = (lambda n: "\tmarket=%d\n" % n) if country_market else (lambda n: "")
    countries = ['1={\n\tdefinition="AAA"\n%s}\n' % mk(10), '2={\n\tdefinition="BBB"\n%s}\n' % mk(20),
                 '3={\n\tdefinition="CCC"\n%s}\n' % mk(10), '4={\n\tdefinition="DDD"\n}\n', "5=none\n"]
    states = ["%d={\n\tcountry=%d\n%s%s}\n" % (sid, cid, "\tmarket=%d\n" % m if state_market else "",
                                               '\tregion="%s"\n' % REGIONS[sid] if regions else "")
              for sid, cid, m in ((101, 1, 10), (102, 1, 10), (201, 2, 20), (301, 3, 10), (401, 4, 40))]
    states.append("999={\n}\n")
    if sound:
        def uc(bid, st, lv, pm, staff):
            dep = lv * UC_OUT[pm] * (staff / lv) * 1.2 if output else 0
            return building(bid, F.UC, st, lv, (pm,), out={DEP: dep, OTHER: 3}, staffing=staff)
        bl = [uc(1, 101, 30, OPEN, 24), uc(2, 102, 4, ARCADE, 4), uc(4, 201, 2, OPEN, 2), uc(7, 401, 1, OPEN, 1),
              building(3, F.BANKS, 101, 3, (POSTWAR,), inp={DEP: 130.5, OTHER: 70}),
              building(5, F.BANKS, 301, 1, (TRAD,), inp={DEP: 30})]
    else:
        bl = [building(1, F.UC, 101, 10, (OPEN, "pm_other"), out={DEP: 24.5, OTHER: 3}, staffing=8),
              building(2, F.UC, 102, 4, (ARCADE,), out={DEP: 19}, staffing=4),
              building(3, F.BANKS, 101, 3, (POSTWAR,), inp={DEP: 130.5, OTHER: 70}),
              building(4, F.UC, 201, 2, (OPEN,), out={DEP: 4}),
              building(5, F.BANKS, 301, 1, (TRAD,), inp={DEP: 30}),
              building(6, "building_steelworks", 101, 50, ("pm_x",), out={DEP: 999}),
              building(7, F.UC, 401, 1, (OPEN,), out={DEP: 2}),
              building(8, F.UC, 999, 5, (OPEN,), out={DEP: 9}),
              building(9, F.UC, 201, 3, ("pm_other",), out={DEP: 1}),
              "10=none\n"]
    text = "SAV010\ndate=1946.6.1\n" + section("country_manager", countries) + section("states", states)
    if owners:
        text += section("market_manager", ['10={\n\towner=1\n}\n', '20={\n\towner=2\n}\n'])
    return text + section("building_manager", bl)


REV_OUT = {OPEN: 25.0, ARCADE: 50.0}     # the "save's recipes", unlike the tree's
GIT = subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"], capture_output=True, text=True)
HEAD = GIT.stdout.strip() if GIT.returncode == 0 else None


class Measure(unittest.TestCase):
    def read(self, **kw):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "s.v3")
            open(p, "w", encoding="utf-8").write(save_text(**kw))
            sv = F.read_save(p, GOODS)
        rows, notes = F.measure_rows(sv["buildings"], sv["state_country"], sv["country_tag"], sv["country_market"],
                                     sv["market_owner"], UC_PMS, BANK_PMS, sv["state_market"], sv["state_region"],
                                     REV_OUT)
        return sv, {(r["tag"], r["state"]): r for r in rows}, notes

    def test_rows_per_state(self):
        sv, rows, notes = self.read()
        self.assertEqual(sv["date"], "1946.6.1")
        self.assertEqual((sv["market_source"], sv["owner_source"]), ("country field", "market_manager"))
        self.assertEqual(set(rows), {("AAA", "STATE_A1"), ("AAA", "STATE_A2"), ("BBB", "STATE_B1"),
                                     ("CCC", "STATE_C1"), ("DDD", "STATE_D1")})
        a = rows[("AAA", "STATE_A1")]
        self.assertEqual((a["market"], a["uc"][OPEN], a["uc"][ARCADE]), ("AAA", 10, 0))
        self.assertAlmostEqual(a["uc_deposits"], 24.5)        # deposits only, not the other good
        self.assertEqual(a["uc_nominal"], 250)                # at the save's recipes, not the tree's
        self.assertAlmostEqual(a["uc_staffing"], 0.8)
        t, how, raw = F.row_throughput(a)                     # 24.5 / (250 x 0.8) = 0.1225: under the clamp
        self.assertEqual((t, how), (0.8, "clamped"))
        self.assertAlmostEqual(raw, 0.1225)
        self.assertEqual(a["bank"][POSTWAR], 3)
        self.assertAlmostEqual(a["bank_deposits"], 130.5)
        a2 = rows[("AAA", "STATE_A2")]
        self.assertEqual((a2["uc"][ARCADE], a2["uc_nominal"], a2["uc_staffing"]), (4, 200, 1.0))
        self.assertEqual(rows[("CCC", "STATE_C1")]["market"], "AAA")      # in AAA's market, by the owner
        self.assertEqual(rows[("CCC", "STATE_C1")]["bank"][TRAD], 1)
        b = rows[("BBB", "STATE_B1")]
        self.assertEqual((b["market"], b["uc"][OPEN]), ("BBB", 2))        # 3 levels without an amenity method left out
        self.assertAlmostEqual(b["uc_deposits"], 4)                       # ...and so is their output
        self.assertIsNone(b["uc_staffing"])                               # the save gave no staffing: the default applies
        self.assertEqual(F.row_throughput(b, 1.3), (1.3, "default", None))
        self.assertEqual(rows[("DDD", "STATE_D1")]["market"], "DDD")      # no market field: its own
        self.assertTrue(any("no owner country" in k and v == 5 for k, v in notes.items()))
        self.assertTrue(any("without a" in k and v == 3 for k, v in notes.items()))

    def test_rows_go_to_the_owner_at_start(self):
        # C1: a state whose save owner does not own its region at start goes to the region's start owner, in that
        # owner's market; of several start owners the one with the most provinces (ties by tag); a save owner that
        # owns part of the region at start keeps its row
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "s.v3")
            open(p, "w", encoding="utf-8").write(save_text())
            sv = F.read_save(p, GOODS)
        start = {"STATE_C1": {"BBB": 3}, "STATE_D1": {"CCC": 2, "AAA": 2}, "STATE_B1": {"AAA": 5, "BBB": 1},
                 "STATE_A1": {"AAA": 9}}
        stats = {}
        rows, notes = F.measure_rows(sv["buildings"], sv["state_country"], sv["country_tag"], sv["country_market"],
                                     sv["market_owner"], UC_PMS, BANK_PMS, sv["state_market"], sv["state_region"],
                                     REV_OUT, stats, start)
        got = {(r["tag"], r["state"]): r for r in rows}
        self.assertEqual(set(got), {("AAA", "STATE_A1"), ("AAA", "STATE_A2"), ("BBB", "STATE_B1"),
                                    ("BBB", "STATE_C1"), ("AAA", "STATE_D1")})
        self.assertEqual(got[("BBB", "STATE_C1")]["market"], "BBB")     # BBB's market, not CCC's (AAA's)
        self.assertEqual(got[("BBB", "STATE_C1")]["bank"][TRAD], 1)
        self.assertEqual(got[("AAA", "STATE_D1")]["market"], "AAA")     # DDD had none of its own: AAA's
        self.assertEqual(got[("BBB", "STATE_B1")]["market"], "BBB")     # BBB owns part of B1 at start: kept
        self.assertEqual(stats["reattributed"], {("CCC", "STATE_C1", "BBB"): {"uc": 0, "bank": 1},
                                                 ("DDD", "STATE_D1", "AAA"): {"uc": 1, "bank": 0}})
        self.assertEqual(F.bank_levels(sv["buildings"], sv["state_country"], sv["country_tag"],
                                       sv["state_region"], start), {"AAA": 3, "BBB": 1})
        self.assertEqual(F.bank_levels(sv["buildings"], sv["state_country"], sv["country_tag"]),
                         {"AAA": 3, "CCC": 1})
        # rows that end on the same tag and state are summed
        start["STATE_A2"] = {"CCC": 1}
        rows, _ = F.measure_rows(sv["buildings"], sv["state_country"], sv["country_tag"], sv["country_market"],
                                 sv["market_owner"], UC_PMS, BANK_PMS, sv["state_market"], sv["state_region"],
                                 REV_OUT, {}, start)
        self.assertEqual([(r["tag"], r["uc"][ARCADE]) for r in rows if r["state"] == "STATE_A2"], [("CCC", 4)])

    def test_start_tag(self):
        own = {"STATE_X": {"AAA": 3, "BBB": 5}, "STATE_Y": {"AAA": 2, "BBB": 2}}
        self.assertEqual(F.start_tag("AAA", "STATE_X", own), "AAA")     # owns part of it at start
        self.assertEqual(F.start_tag("CCC", "STATE_X", own), "BBB")     # most provinces
        self.assertEqual(F.start_tag("CCC", "STATE_Y", own), "AAA")     # tie: by tag
        self.assertEqual(F.start_tag("CCC", "STATE_Z", own), "CCC")     # no start data: kept
        self.assertEqual(F.start_tag("CCC", None, own), "CCC")

    def test_start_owners_of_the_tree(self):
        from tools.start_history import gamedata
        own = gamedata.start_provinces(REPO)
        for st in ("STATE_PUNJAB", "STATE_SINDH", "STATE_EAST_BENGAL", "STATE_PASHTUNISTAN"):
            self.assertEqual(list(own[st]), ["HND"])                    # PAK is released during play
        self.assertEqual(F.start_tag("PAK", "STATE_PUNJAB", own), "HND")
        self.assertIn("LUX", own["STATE_WALLONIA"])                     # a split state: both owners

    def test_market_owner_missing(self):
        sv, rows, _ = self.read(owners=False)
        self.assertEqual((rows[("AAA", "STATE_A1")]["market"], rows[("CCC", "STATE_C1")]["market"],
                          rows[("BBB", "STATE_B1")]["market"]), ("m10", "m10", "m20"))
        self.assertIsNone(sv["owner_source"])

    def test_state_market(self):
        sv, rows, _ = self.read(state_market=True)
        self.assertEqual(sv["market_source"], "state field")
        self.assertEqual((rows[("AAA", "STATE_A1")]["market"], rows[("CCC", "STATE_C1")]["market"]), ("AAA", "AAA"))
        self.assertEqual(rows[("DDD", "STATE_D1")]["market"], "m40")      # the state's market, owner not known

    def test_no_market_membership_is_said(self):
        sv, rows, _ = self.read(country_market=False)
        self.assertEqual(sv["market_source"], "none")
        self.assertEqual({r["market"] for r in rows.values()}, {"AAA", "BBB", "CCC", "DDD"})

    def test_no_region_names_gives_country_rows(self):
        _, rows, notes = self.read(regions=False)
        self.assertEqual(set(rows), {("AAA", None), ("BBB", None), ("CCC", None), ("DDD", None)})
        a = rows[("AAA", None)]
        self.assertEqual((a["uc"][OPEN], a["uc"][ARCADE], a["uc_nominal"]), (10, 4, 450))
        self.assertAlmostEqual(a["uc_staffing"], 12 / 14)
        self.assertTrue(any("per country" in k for k in notes))

    def test_parse_building_without_fields(self):
        from tools.econ_bench.save import field, fnum, sub_block
        self.assertIsNone(F.parse_building("\tstate=1\n", DEP, field, fnum, sub_block))
        b = F.parse_building('\tbuilding="%s"\n' % F.UC, DEP, field, fnum, sub_block)
        self.assertEqual((b["levels"], b["pms"], b["out"], b["inp"], b["state"], b["staffing"]),
                         (0.0, [], 0, 0, None, None))

    def test_sanity_check(self):
        def uc(dep, nom, st):
            return {"uc": {OPEN: 5}, "uc_deposits": dep, "uc_nominal": nom, "uc_staffing": st}
        good = uc(12, 10, 1.0)
        self.assertIsNone(F.measure_check([good, good, uc(12, 10, None)]))          # one in three: still accepted
        self.assertIsNone(F.measure_check([{"uc": {}, "uc_deposits": 0, "uc_nominal": None, "uc_staffing": None}]))
        self.assertIn("output is 0", F.measure_check([uc(0, 10, 1.0), uc(0, 10, 1.0)]))
        self.assertIn("2 of 4", F.measure_check([good, good, uc(12, 10, None), uc(12, 10, 0.3)]))
        low = uc(1, 10, 1.0)                                 # raw 0.1: clamped
        self.assertIsNone(F.measure_check([good, good, low]))
        self.assertIn("2 of 4 measured urban-center rows are outside the throughput clamp",
                      F.measure_check([good, good, low, low, uc(12, 10, None)]))

    def measure(self, td, *extra, text=None, force=True, **kw):
        """--force: the synthetic save's banks are nothing like the history's (test_bank_levels_... runs without)."""
        p, t = os.path.join(td, "s.v3"), os.path.join(td, "out.tsv")
        open(p, "w", encoding="utf-8").write(text or save_text(**kw))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = cli.main(["--root", REPO, "funding", "--measure", p, "--table", t, *extra]
                          + (["--force"] if force else []))
        return rc, buf.getvalue(), t

    def refused(self, *extra, **kw):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(SystemExit) as e:
                self.measure(td, *extra, **kw)
            self.assertFalse(os.path.exists(os.path.join(td, "out.tsv")))
        return str(e.exception)

    def test_measure_command(self):
        self.assertIn("--save-rev REV is required", self.refused(sound=True))       # the save's commit is required
        if not HEAD:
            self.skipTest("not a git checkout")
        msg = self.refused("--save-rev", "no-such-revision", sound=True)             # one line, no traceback
        self.assertIn("is not a commit", msg)
        self.assertNotIn("\n", msg)
        with tempfile.TemporaryDirectory() as td:
            rc, out, t = self.measure(td, "--save-rev", "HEAD", sound=True)
            self.assertEqual(rc, 0)
            rows, meta = F.load_table(t)
            self.assertFalse(meta["provisional"])
            self.assertEqual(meta["rev"], HEAD)                                      # the full hash, whatever was typed
            self.assertEqual(set(meta["urbanization"]), {"AAA", "BBB", "CCC", "DDD"} & set(meta["urbanization"]))
            self.assertTrue(all(r["state"] for r in rows))
            self.assertTrue(meta["market_source"].startswith(
                "country field; owners from market_manager; 1 countries with no readable market (1 of 37 "
                "urban-center levels, 2.7%), each written as its own market: DDD"))                    # F2: counted
            self.assertIn("4 countries in 3 markets", out)
            self.assertIn("market source: country field; owners from market_manager; 1 countries with no", out)
            self.assertIn("*** WARNING: 1 countries with no readable market", out)
            self.assertIn("save date 1946.6.1; bank levels: save 4, history at %s " % HEAD[:9], out)
            self.assertIn("*** WARNING: bank levels: save 4, history at", out)
            self.assertIn("WARNING: bank levels: save 4", open(t, encoding="utf-8").read())
            self.assertIn("of nominal at the recipes of %s" % HEAD[:9], out)
            for r in rows:
                if sum(r["uc"].values()):
                    t_, how, _ = F.row_throughput(r)
                    self.assertEqual(how, "measured")
                    self.assertAlmostEqual(t_, 1.2, 2)

    def test_measure_refuses_without_market_membership(self):
        if not HEAD:
            self.skipTest("not a git checkout")
        msg = self.refused("--save-rev", "HEAD", sound=True, country_market=False)   # N2
        self.assertIn("no market membership", msg)
        self.assertIn("--assume-own-market", msg)
        with tempfile.TemporaryDirectory() as td:
            rc, out, t = self.measure(td, "--save-rev", "HEAD", "--assume-own-market", sound=True, country_market=False)
            self.assertEqual(rc, 0)
            rows, meta = F.load_table(t)
            self.assertEqual(meta["market_source"], "none: every country its own market (--assume-own-market)")
            self.assertTrue(all(r["market"] == r["tag"] for r in rows))
            self.assertIn("4 countries in 4 markets", out)
            self.assertIn("market source: none: every country its own market", out)

    def test_partial_market_membership(self):
        # F2: more than 5% of the urban-center levels in countries without a market: refused, or assumed
        if not HEAD:
            self.skipTest("not a git checkout")
        text = save_text(sound=True).replace('3={\n\tdefinition="CCC"\n\tmarket=10\n}', '3={\n\tdefinition="CCC"\n}')
        text = text.replace('1={\n\tdefinition="AAA"\n\tmarket=10\n}', '1={\n\tdefinition="AAA"\n}', 1)
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(SystemExit) as e:
                self.measure(td, "--save-rev", "HEAD", text=text)
            self.assertIn("2 countries with no readable market (35 of 37 urban-center levels, 94.6%)", str(e.exception))
            self.assertIn("AAA DDD", str(e.exception))
            self.assertFalse(os.path.exists(os.path.join(td, "out.tsv")))
            rc, out, t = self.measure(td, "--save-rev", "HEAD", "--assume-own-market", text=text)
            self.assertEqual(rc, 0)
            self.assertIn("2 countries with no readable market", F.load_table(t)[1]["market_source"])

    def test_bank_levels_are_compared_with_the_history(self):
        # F3: a save whose banks are not the history's at --save-rev is a wrong revision or a late save
        self.assertEqual(F.bank_difference({"A": 10, "B": 5}, {"A": 10, "B": 5}), (15, 15, 0.0, []))
        st, ht, off, diff = F.bank_difference({"A": 12, "C": 1}, {"A": 10, "B": 5})
        self.assertEqual((st, ht, diff), (13, 15, [("B", 0, 5), ("A", 12, 10), ("C", 1, 0)]))
        self.assertAlmostEqual(off, 8 / 15)                  # the owners' differences, not the totals'
        if not HEAD:
            self.skipTest("not a git checkout")
        msg = self.refused("--save-rev", "HEAD", sound=True, force=False)
        self.assertIn("bank levels: save 4, history at %s" % HEAD[:9], msg)
        self.assertIn("Pass --force", msg)
        self.assertNotIn("\n", msg)
        # a save that holds the history's banks passes without --force
        hist = F._history_banks(parse.parse_all_at(REPO, HEAD))
        tags = sorted(hist)
        countries = ['%d={\n\tdefinition="%s"\n\tmarket=%d\n}\n' % (i, t, i) for i, t in enumerate(tags, 1)]
        states = ['%d={\n\tcountry=%d\n\tregion="STATE_T%d"\n}\n' % (1000 + i, i, i) for i in range(1, len(tags) + 1)]
        bl = [building(i, F.BANKS, 1000 + i, hist[t] + (2 if t == tags[0] else 0), (TRAD,), inp={DEP: 1})
              for i, t in enumerate(tags, 1)]
        bl += [building(5000 + i, F.UC, 1000 + i, 4, (OPEN,), out={DEP: 4 * UC_OUT[OPEN] * 1.2}, staffing=4)
               for i in range(1, len(tags) + 1)]
        text = ("SAV010\ndate=1946.1.8\n" + section("country_manager", countries) + section("states", states)
                + section("building_manager", bl))
        with tempfile.TemporaryDirectory() as td:
            rc, out, t = self.measure(td, "--save-rev", "HEAD", text=text, force=False)
            self.assertEqual(rc, 0)
            total = sum(hist.values())
            self.assertIn("save date 1946.1.8; bank levels: save %d, history at %s %d" % (total + 2, HEAD[:9], total), out)
            self.assertIn("*** WARNING: bank levels: save %d" % (total + 2), out)      # small, loud, not refused
            self.assertIn("%s %d/%d" % (tags[0], hist[tags[0]] + 2, hist[tags[0]]), out)
            self.assertIn("%d countries in %d markets" % (len(tags), len(tags)), out)

    def test_country_rows_are_said_prominently(self):
        # F1: without region names the table is per country, and --write will refuse it
        if not HEAD:
            self.skipTest("not a git checkout")
        with tempfile.TemporaryDirectory() as td:
            rc, out, t = self.measure(td, "--save-rev", "HEAD", sound=True, regions=False)
            self.assertIn("*** WARNING: the save's states have no region name, so the rows are per country: "
                          "`funding --write` refuses", out)
            self.assertIn("WARNING: the save's states have no region name", open(t, encoding="utf-8").read())
            with self.assertRaises(SystemExit) as e:
                cli.main(["--root", REPO, "funding", "--table", t, "--force", "--write"])
            self.assertIn("rows per country (no state data)", str(e.exception))
            self.assertNotIn("\n", str(e.exception))

    def test_goods_index_of_the_revision_is_the_one_used(self):
        # the save's goods index is the one of its build: a tree whose goods moved must not change what is read
        if not HEAD:
            self.skipTest("not a git checkout")
        real = balance.goods_table
        moved = DEP + 3 if DEP + 3 < len(GOODS) else DEP - 3

        def at_rev(root):
            g = list(real(root))
            if os.path.abspath(root) != REPO:                # the revision's folder: deposits sits elsewhere there
                g[DEP], g[moved] = g[moved], g[DEP]
            return g
        text = save_text(sound=True).replace("\t\t\t%d={" % DEP, "\t\t\t%d={" % moved)
        balance.goods_table = at_rev
        try:
            with tempfile.TemporaryDirectory() as td:
                rc, out, t = self.measure(td, "--save-rev", "HEAD", text=text)
                rows, _ = F.load_table(t)
                self.assertAlmostEqual(sum(r["uc_deposits"] for r in rows),
                                       1.2 * UC_OUT[OPEN] * (24 + 2 + 1) + 1.2 * UC_OUT[ARCADE] * 4, 0)
            self.assertIn("output is 0", self.refused("--save-rev", "HEAD", sound=True))   # the tree's index: nothing
        finally:
            balance.goods_table = real

    def test_revision_without_the_folders(self):
        if not HEAD:
            self.skipTest("not a git checkout")
        empty = subprocess.run(["git", "-C", REPO, "hash-object", "-t", "tree", "/dev/null"], capture_output=True,
                               text=True).stdout.strip()
        with self.assertRaises(SystemExit) as e:
            with F.tree_at(REPO, empty):
                pass
        self.assertIn("lacks one of common/production_methods", str(e.exception))
        self.assertNotIn("\n", str(e.exception))

    def test_measure_refuses_a_save_it_cannot_read(self):
        if not HEAD:
            self.skipTest("not a git checkout")
        self.assertIn("output is 0", self.refused("--save-rev", "HEAD", sound=True, output=False))
        self.assertIn("no usable throughput", self.refused("--save-rev", "HEAD"))    # half of the rows without staffing

    def test_goods_index_comes_from_the_save_revision(self):
        if not HEAD:
            self.skipTest("not a git checkout")
        with F.tree_at(REPO, HEAD) as td:
            self.assertTrue(os.path.isdir(os.path.join(td, "common", "goods")))
            self.assertIn("deposits", [g["good"] for g in balance.goods_table(td)])
        self.assertEqual(F.resolve_rev(REPO, "HEAD"), HEAD)


# ---------------------------------------------------------------- synthetic history

def bank(levels, pm=None, own="fd", tag="USA", state="STATE_X", comment=None, above=""):
    if own == "fd":
        o = ('\t\t\t\t\tbuilding={\n\t\t\t\t\t\ttype="building_financial_district"\n\t\t\t\t\t\tcountry="c:%s"\n'
             '\t\t\t\t\t\tlevels=%d\n\t\t\t\t\t\tregion="%s"\n\t\t\t\t\t}\n' % (tag, levels, state))
    else:
        o = '\t\t\t\t\tcountry={\n\t\t\t\t\t\tcountry="c:%s"\n\t\t\t\t\t\tlevels=%d\n\t\t\t\t\t}\n' % (tag, levels)
    return (above + (("\t\t\t# start_history %s\n" % comment) if comment else "")
            + '\t\t\tcreate_building={\n\t\t\t\tbuilding="building_banks"\n\t\t\t\tadd_ownership={\n' + o
            + "\t\t\t\t}\n\t\t\t\treserves=1\n"
            + ('\t\t\t\tactivate_production_methods={ "%s" }\n' % pm if pm else "") + "\t\t\t}\n")


def other(levels, tag, above=""):
    return (above + '\t\t\tcreate_building={\n\t\t\t\tbuilding="building_food_industry"\n\t\t\t\tadd_ownership={\n'
            '\t\t\t\t\tcountry={\n\t\t\t\t\t\tcountry="c:%s"\n\t\t\t\t\t\tlevels=%d\n\t\t\t\t\t}\n\t\t\t\t}\n'
            "\t\t\t\treserves=1\n\t\t\t}\n" % (tag, levels))


def history(states):
    """states: [(STATE, TAG, body)] -> a buildings file's text (BOM added by the caller)."""
    return "BUILDINGS={\n" + "".join("\ts:%s={\n\t\tregion_state:%s={\n%s\t\t}\n\t}\n" % s for s in states) + "}\n"


class NoBlame:
    def row_commits(self, bf, row):
        return {"a" * 40, "f61a8147b" + "0" * 31}


PER = BANK_IN[POSTWAR] * F.T_BANKS / UC_OUT[OPEN]        # open-air levels (throughput 1) that fund one post-war level


def row(tag, market, open_levels, state=None, throughput=1.0, staffing=1.0, bank=None):
    """A table row whose measured throughput is `throughput` (None: no figures, the default applies)."""
    nom = open_levels * 25.0
    return {"market": market, "state": state, "tag": tag, "uc": {OPEN: open_levels},
            "uc_deposits": nom * throughput * staffing if throughput else None,
            "uc_nominal": nom if throughput else None, "uc_staffing": staffing if throughput else None,
            "bank": dict(bank or {}), "bank_deposits": None}


def lock(state, commit="*", tag="USA"):
    return {"tag": tag, "state": state, "building": "*", "commit": commit, "mode": "lock", "reason": "test"}


class OnHistory(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.addCleanup(self.td.cleanup)

    def files(self, text):
        p = os.path.join(self.td.name, "00_test.txt")
        open(p, "wb").write(b"\xef\xbb\xbf" + text.encode("utf-8"))
        bf = parse.parse_file(p)
        for i, r in enumerate(bf.rows):
            r.id = i
        self.assertTrue(emit.roundtrip(bf)[0])
        return [bf]

    def plan(self, text, table, locks=(), **kw):
        return F.Plan(REPO, self.files(text), table, BAND, locks=list(locks), blame=NoBlame(), **kw)

    def emit(self, plan):
        out = plan.render_files(every=True)
        return out[plan.files[0].path].decode("utf-8-sig")

    def levels(self, plan):
        """{state: bank levels after} of the plan's file."""
        got = {r.state: plan.result.get(r.id, r.levels) for _, r, _, _, _ in plan.rows}
        for (_, _, st), n in plan.new_levels.items():
            got[st] = got.get(st, 0) + n
        return got

    def stable(self, plan, table, **kw):
        """A rerun on the plan's own output moves nothing."""
        again = self.plan(self.emit(plan), table, **kw)
        self.assertEqual((again.result, again.new_levels), ({}, {}))
        return again

    # ---- country mode
    def test_country_mode_grow_and_emit(self):
        text = history([("STATE_A", "USA", bank(4, POSTWAR, state="STATE_A", comment="USA S6 spec: banks")
                         + other(9, "USA")),
                        ("STATE_B", "USA", bank(2, POSTWAR, state="STATE_B")),
                        ("STATE_C", "CAN", bank(5, TRAD, own="country", tag="CAN"))])
        table = [row("USA", "USA", int(round(12 * PER)))]              # supply for 12 post-war levels
        plan = self.plan(text, table)
        self.assertEqual(plan.mode, "country")
        m = plan.markets["USA"]
        self.assertEqual((m["levels0"], m["levels1"], m["fits"], m["moved"]), (6, 11, True, 2))   # the smallest change
        self.assertEqual(plan.country("USA")[:2], (6, 11))
        self.assertEqual(self.levels(plan), {"STATE_A": 7, "STATE_B": 4, "STATE_C": 5})   # by the blocks' levels
        self.assertEqual(plan.untouched(), ["CAN"])                    # not in the table: untouched and listed
        out = self.emit(plan)
        self.assertIn("# start_history USA S6 spec: banks; funding: market USA bank levels 6 -> 11", out)
        self.assertIn("(funding rule)", out)
        self.assertIn("levels=7", out)
        self.assertIn("levels=4", out)
        self.assertIn('country="c:CAN"\n\t\t\t\t\t\tlevels=5', out)     # CAN as it was
        self.stable(plan, table)
        self.assertEqual(plan.override_rows(), [(F.BANKS, "a" * 9, F.SLICE,
                                                 "funding rule: bank levels sized to the market's urban-center deposits")])

    def test_market_inside_the_band_is_not_touched(self):
        text = history([("STATE_A", "USA", bank(9, POSTWAR, state="STATE_A")),
                        ("STATE_B", "USA", bank(1, TRAD, state="STATE_B"))])
        files = self.files(text)
        before = open(files[0].path, "rb").read()
        plan = F.Plan(REPO, files, [row("USA", "USA", int(round(10 * PER)))], BAND, locks=[], blame=NoBlame())
        self.assertEqual((plan.result, plan.new_levels, plan.markets["USA"]["moved"]), ({}, {}, 0))
        self.assertEqual(plan.render_files(), {})                      # no file to write
        self.assertEqual(plan.render_files(every=True)[files[0].path], before)
        self.assertEqual(plan.spec_totals(), {})                       # F4: its specs are left alone too
        self.assertEqual(plan.no_state_data, [])

    def test_throughput_per_row_and_default(self):
        text = history([("STATE_A", "USA", bank(2, POSTWAR, state="STATE_A"))])
        plan = self.plan(text, [row("USA", "USA", 100, throughput=1.5)], t_banks=1.0)
        self.assertAlmostEqual(plan.markets["USA"]["supply"], 100 * UC_OUT[OPEN] * 1.5)
        self.assertAlmostEqual(plan.markets["USA"]["demand0"], 2 * BANK_IN[POSTWAR])
        self.assertEqual((plan.clamped, plan.defaulted), ([], []))
        plan = self.plan(text, [row("USA", "USA", 100, throughput=None)], t_uc=2.0)
        self.assertAlmostEqual(plan.markets["USA"]["supply"], 100 * UC_OUT[OPEN] * 2.0)
        self.assertEqual(plan.throughput_how["default"], 1)

    def test_clamped_and_default_rows_are_listed(self):
        # N5: every clamped row with its raw throughput and what the clamp does to supply; every default row
        text = history([("STATE_A", "USA", bank(2, POSTWAR, state="STATE_A"))])
        table = [row("USA", "USA", 100, "STATE_A", throughput=3.0), row("USA", "USA", 50, "STATE_B", throughput=0.5),
                 row("USA", "USA", 40, "STATE_C", throughput=1.9), row("USA", "USA", 30, "STATE_D", throughput=None),
                 row("USA", "USA", 20, "STATE_E", throughput=1.5, staffing=0.4)]
        plan = self.plan(text, table)
        n = UC_OUT[OPEN]
        self.assertAlmostEqual(plan.supply["USA"], n * (100 * 2.0 + 50 * 0.8 + 40 * 1.9 + 30 * F.T_UC + 20 * F.T_UC))
        self.assertEqual(dict(plan.throughput_how), {"clamped": 2, "measured": 1, "default": 1, "excluded": 1})
        self.assertEqual(len(plan.clamped), 2)
        self.assertTrue(any(x.startswith("USA STATE_A: raw throughput 3.000, counted at 2;")
                            and "(%+d)" % (-100 * n) in x for x in plan.clamped))
        self.assertTrue(any(x.startswith("USA STATE_B: raw throughput 0.500, counted at 0.8;")
                            and "(%+d)" % (50 * n * 0.3) in x for x in plan.clamped))
        self.assertEqual(len(plan.defaulted), 2)
        self.assertTrue(any(x.startswith("USA STATE_D: no measured output") for x in plan.defaulted))
        self.assertTrue(any(x.startswith("USA STATE_E: staffing 0.40 is under 0.5 (raw throughput 1.500)")
                            for x in plan.defaulted))
        txt = F.render(plan, "t.tsv", [], [], 0, 0, False)
        sec = txt.split("## Rows whose measured throughput is clamped")[1]
        self.assertIn("- USA STATE_A: raw throughput 3.000", sec.split("##")[0])
        self.assertIn("- USA STATE_E: staffing 0.40", sec.split("## Rows at the default throughput")[1].split("##")[0])
        self.assertIn("1 rows measured, 2 clamped, 2 at the default", txt)

    def test_block_without_method(self):
        # a block that names no banking method runs the best its owner's technology allows (the 1946.10.1 probe)
        text = history([("STATE_A", "USA", bank(2, None, state="STATE_A"))])
        plan = self.plan(text, [row("USA", "USA", 0)])
        best = F.best_method(BANK_PMS, PMS, plan.techs["USA"])
        self.assertNotEqual(best, BANK_PMS[0])
        self.assertAlmostEqual(plan.markets["USA"]["demand0"], 2 * BANK_IN[best] * F.T_BANKS)
        self.assertEqual(plan.rows[0][2], best)

    def test_unnamed_blocks_get_their_method_named(self):
        # every unlocked block that names no method gets the method line, in a market the pass does not resize too;
        # a locked one is left as it is and counted at the same method; a rerun names nothing
        text = history([("STATE_A", "USA", bank(2, None, state="STATE_A", comment="USA S6 spec: banks")),
                        ("STATE_B", "USA", bank(3, None, state="STATE_B"))])
        table = [row("USA", "USA", int(round(5 * PER)), "STATE_A")]
        plan = self.plan(text, table, locks=[lock("STATE_B")])
        best = F.best_method(BANK_PMS, PMS, plan.techs["USA"])
        self.assertEqual((plan.result, plan.new_levels), ({}, {}))       # inside the band: no level moves
        self.assertAlmostEqual(plan.markets["USA"]["demand0"], 5 * BANK_IN[best] * F.T_BANKS)
        self.assertEqual(plan.methods_named(), [("USA", "STATE_A", 2, best)])
        self.assertEqual(plan.methods_locked(), [("USA", "STATE_B", 3, best)])
        self.assertEqual(plan.override_rows(), [])                     # a method line is not a resize
        out = self.emit(plan)
        a, b = out.split("s:STATE_B")
        self.assertIn('activate_production_methods={ "%s" }' % best, a)
        self.assertIn("# start_history USA S6 spec: banks; funding: bank method named %s (levels unchanged)" % best, a)
        self.assertIn("levels=2", a)
        self.assertEqual(b, text.split("s:STATE_B")[1])                 # the locked block as it was
        self.assertTrue(emit.roundtrip(self.files(out)[0])[0])
        txt = F.render(plan, "t.tsv", [], [], 0, 0, False)
        self.assertIn("## Methods named (1 blocks", txt)
        self.assertIn("- USA STATE_A: 2 levels, %s" % best, txt)
        self.assertIn("- USA STATE_B: 3 levels, %s" % best, txt.split("## Locked blocks that name no banking")[1])
        self.assertIn("0 blocks changed, 0 new, 0 removed, 1 methods named", txt)
        again = self.plan(out, table, locks=[lock("STATE_B")])
        self.assertEqual((again.result, again.new_levels, again.methods_named()), ({}, {}, []))
        self.assertEqual(self.emit(again), out)

    def test_resized_unnamed_block_gets_its_method_too(self):
        text = history([("STATE_A", "USA", bank(2, None, state="STATE_A"))])
        table = [row("USA", "USA", int(round(6 * PER)), "STATE_A")]
        plan = self.plan(text, table)
        best = F.best_method(BANK_PMS, PMS, plan.techs["USA"])
        self.assertEqual(list(plan.result.values()), [6])
        self.assertEqual(plan.methods_named(), [("USA", "STATE_A", 6, best)])
        out = self.emit(plan)
        self.assertIn('activate_production_methods={ "%s" }' % best, out)
        self.assertIn("levels=6", out)
        self.assertIn("; bank method named %s" % best, out)
        again = self.stable(plan, table)
        self.assertEqual(again.methods_named(), [])

    def test_country_mode_cut_removes_blocks_and_their_comment_lines(self):
        text = history([("STATE_A", "USA", other(3, "USA", above="\t\t\t# canneries\n")
                         + bank(6, POSTWAR, state="STATE_A", comment="USA S6 spec: banks",
                                above="\t\t\t# Wall Street\n\t\t\t# and the regional houses\n")),
                        ("STATE_B", "USA", bank(1, TRAD, state="STATE_B", above="\t\t\t# a branch\n")
                         + other(2, "USA", above="\t\t\t# mills\n"))])
        plan = self.plan(text, [row("USA", "USA", 0)])
        self.assertAlmostEqual(plan.markets["USA"]["demand0"], (6 * BANK_IN[POSTWAR] + BANK_IN[TRAD]) * F.T_BANKS)
        self.assertEqual(plan.markets["USA"]["levels1"], 0)
        self.assertEqual(plan.removed(), [("USA", "STATE_A", 6), ("USA", "STATE_B", 1)])
        out = self.emit(plan)
        self.assertNotIn("building_banks", out)
        for gone in ("Wall Street", "regional houses", "a branch", "S6 spec"):     # the blocks' own comment lines
            self.assertNotIn(gone, out)
        self.assertIn("\t\t\t# canneries\n\t\t\tcreate_building={", out)             # other blocks keep theirs
        self.assertIn("\t\t\t# mills\n\t\t\tcreate_building={", out)
        self.assertEqual(out, history([("STATE_A", "USA", other(3, "USA", above="\t\t\t# canneries\n")),
                                       ("STATE_B", "USA", other(2, "USA", above="\t\t\t# mills\n"))]))

    def test_country_rows_are_a_dry_estimate(self):
        # F1: the doubling cap is measured from the levels a run starts with, so a rerun doubles again (3 -> 6 ->
        # 12): such changes are listed as not placed (no state data) and never written
        table = [row("USA", "USA", int(40 * PER))]
        plan = self.plan(history([("STATE_A", "USA", bank(3, POSTWAR, state="STATE_A"))]), table)
        self.assertEqual(self.levels(plan), {"STATE_A": 6})
        again = self.plan(self.emit(plan), table)
        self.assertEqual(self.levels(again), {"STATE_A": 12})          # not a fixed point
        self.assertEqual((plan.no_state_data, again.no_state_data), ([("USA", 3, 6)], [("USA", 6, 12)]))
        txt = F.render(plan, "t.tsv", [], [], 1, 0, False)
        self.assertIn("## Changes not placed (no state data)", txt)
        self.assertIn("- USA: 3 -> 6 bank levels", txt)
        # a state table: a country without state-level supply that would grow is the same case; a cut is not
        text = history([("STATE_A", "USA", bank(3, POSTWAR, state="STATE_A")),
                        ("STATE_C", "CAN", bank(4, POSTWAR, tag="CAN", state="STATE_C"))])
        grow = self.plan(text, [row("USA", "USA", int(40 * PER), "STATE_A"), row("CAN", "USA", 0, "STATE_C")],
                         locks=[lock("STATE_A")])
        self.assertEqual(grow.mode, "state")
        self.assertEqual(grow.no_state_data, [("CAN", 4, 8)])
        cut = self.plan(text, [row("USA", "USA", int(4 * PER), "STATE_A"), row("CAN", "USA", 0, "STATE_C")])
        self.assertEqual((self.levels(cut), cut.no_state_data), ({"STATE_A": 3, "STATE_C": 1}, []))
        self.stable(cut, [row("USA", "USA", int(4 * PER), "STATE_A"), row("CAN", "USA", 0, "STATE_C")])

    def test_country_mode_locks_and_doubling_cap(self):
        text = history([("STATE_A", "USA", bank(6, POSTWAR, state="STATE_A")),
                        ("STATE_B", "USA", bank(1, POSTWAR, state="STATE_B"))])
        plan = self.plan(text, [row("USA", "USA", int(20 * PER))], locks=[lock("STATE_A")])
        m = plan.markets["USA"]
        self.assertEqual((m["levels1"], m["fits"]), (8, False))        # the free block may only double
        self.assertGreater(m["unplaced"], 0)
        self.assertEqual(plan.country("USA")[4], 6)
        txt = F.render(plan, "t.tsv", [], [], 1, 0, False)
        self.assertIn("levels not placed", txt)
        self.assertIn("country mode", txt)
        self.assertEqual(plan.doubled(), [])

    def test_country_mode_new_block_only_when_the_market_has_none(self):
        text = history([("STATE_A", "USA", other(3, "USA")), ("STATE_B", "USA", other(8, "USA"))])
        table = [row("USA", "USA", int(5 * PER))]
        plan = self.plan(text, table)
        best = F.best_method(BANK_PMS, PMS, plan.techs["USA"])
        key = ("new", "USA", "STATE_B")                                # the state with the most levels
        self.assertEqual(list(plan.new_levels), [key])
        self.assertEqual(plan.new[key][2], best)
        self.assertTrue(BAND[0] <= plan.markets["USA"]["ratio1"] <= BAND[1])
        out = self.emit(plan)
        self.assertIn('building="building_banks"', out)
        self.assertIn("levels=%d" % plan.new_levels[key], out)
        self.assertTrue(emit.roundtrip(self.files(out)[0])[0])
        self.stable(plan, table)
        small = self.plan(text, [row("USA", "USA", 1)])                # too little for one level: none, listed
        self.assertEqual(small.new_levels, {})
        self.assertTrue(small.markets["USA"]["single_dropped"])
        held = self.plan(text, table, locks=[lock("*")])               # a locked country takes no new block
        self.assertEqual(held.new_levels, {})
        self.assertTrue(held.markets["USA"]["notes"])
        # while the market has a block that can grow, no country gets a new one
        text = history([("STATE_A", "USA", bank(1, POSTWAR, state="STATE_A")), ("STATE_C", "CAN", other(3, "CAN"))])
        plan = self.plan(text, [row("USA", "USA", 0), row("CAN", "USA", int(10 * PER))])
        self.assertEqual(plan.new_levels, {})

    def test_new_block_method_follows_the_table(self):
        text = history([("STATE_A", "USA", other(3, "USA"))])
        plan = self.plan(text, [row("USA", "USA", int(5 * PER), bank={TRAD: 7, POSTWAR: 2})])
        self.assertEqual(plan.new_method("USA"), TRAD)                 # what the save says most of its banks run
        self.assertEqual(plan.new[("new", "USA", "STATE_A")][2], TRAD)
        plan = self.plan(text, [row("USA", "USA", int(5 * PER))])
        self.assertEqual(plan.new_method("USA"), F.best_method(BANK_PMS, PMS, plan.techs["USA"]))

    # ---- state mode
    STATES = [("STATE_A", "USA", other(9, "USA")),
              ("STATE_B", "USA", bank(1, POSTWAR, state="STATE_B", comment="USA S6 spec: banks")),
              ("STATE_C", "USA", bank(15, POSTWAR, state="STATE_C")),
              ("STATE_D", "CAN", bank(5, TRAD, own="country", tag="CAN"))]

    def state_table(self, a, b):
        return [row("USA", "USA", int(round(a * PER)), "STATE_A", bank={POSTWAR: 16}),
                row("USA", "USA", int(round(b * PER)), "STATE_B")]

    def test_state_mode_leaves_a_market_in_the_band_where_it_is(self):
        # 15 levels sit in STATE_C (no cities), the cities are in STATE_A (no block) and STATE_B (1 level): the
        # market's ratio is inside the band, so nothing is re-placed
        plan = self.plan(history(self.STATES), self.state_table(10, 5))
        self.assertEqual(plan.mode, "state")
        self.assertEqual((plan.result, plan.new_levels), ({}, {}))
        self.assertEqual(plan.markets["USA"]["levels1"], 16)

    def test_state_mode_growth_goes_to_the_states_short_of_their_share(self):
        table = self.state_table(20, 10)                               # supply for 30 levels against 16
        plan = self.plan(history(self.STATES), table)
        m = plan.markets["USA"]
        self.assertEqual((m["levels0"], m["levels1"], m["fits"]), (16, 28, True))
        key = ("new", "USA", "STATE_A")
        self.assertEqual(self.levels(plan), {"STATE_A": 11, "STATE_B": 2, "STATE_C": 15, "STATE_D": 5})
        self.assertEqual(plan.removed(), [])                           # what is not part of the change stays
        self.assertEqual(m["moved"], 2)
        self.assertEqual(plan.new[key][2], POSTWAR)                    # the method the table names
        out = self.emit(plan)
        self.assertEqual(out.count('building="building_banks"'), 4)    # A new, B grown, C and CAN as they were
        self.assertIn('type="building_financial_district"\n\t\t\t\t\t\tcountry="c:USA"\n\t\t\t\t\t\tlevels=11\n'
                      '\t\t\t\t\t\tregion="STATE_A"', out)             # the ownership form of the other blocks
        self.assertIn("# start_history USA funding: market USA", out)
        self.assertIn("# start_history USA S6 spec: banks; funding: market USA", out)
        self.assertTrue(emit.roundtrip(self.files(out)[0])[0])
        self.stable(plan, table)
        txt = F.render(plan, "t.tsv", [], [], 1, 1, False)
        for part in ("state mode", "## New bank blocks", "USA STATE_A: 11 levels", "| blocks moved |"):
            self.assertIn(part, txt)
        self.assertEqual(plan.spec_totals()["USA"], (28, {"STATE_A": 11, "STATE_B": 2, "STATE_C": 15}, True))

    def test_state_mode_cut_comes_from_the_state_over_its_share(self):
        table = self.state_table(5, 3)                                 # supply for 8 levels against 16
        plan = self.plan(history(self.STATES), table)
        self.assertEqual(self.levels(plan), {"STATE_B": 1, "STATE_C": 7, "STATE_D": 5})
        self.assertEqual((plan.new_levels, plan.removed()), ({}, []))
        self.stable(plan, table)

    def test_state_mode_is_idempotent_with_several_methods(self):
        """N1: blocks of three methods, new blocks at a fourth reference; a rerun on the written file moves nothing."""
        states = [("STATE_A", "USA", other(9, "USA")), ("STATE_B", "USA", bank(1, TRAD, state="STATE_B")),
                  ("STATE_C", "USA", bank(7, POSTWAR, state="STATE_C")),
                  ("STATE_D", "USA", bank(3, BANK_PMS[2], state="STATE_D")), ("STATE_E", "USA", other(1, "USA")),
                  ("STATE_F", "USA", bank(2, None, state="STATE_F"))]
        moved = 0
        for a, b, c, e in ((30, 4, 0, 3), (2, 1, 1, 0.8), (0.8, 0.9, 0, 0.7), (9, 0, 9, 9), (0, 0, 3, 0), (60, 1, 1, 1),
                           (1, 1, 1, 1), (4, 4, 4, 4)):
            table = [row("USA", "USA", int(round(n * PER)), st, bank={BANK_PMS[3]: 1})
                     for n, st in ((a, "STATE_A"), (b, "STATE_B"), (c, "STATE_C"), (e, "STATE_E"))]
            plan = self.plan(history(states), table)
            moved += bool(plan.result or plan.new_levels)
            again = self.stable(plan, table)
            self.assertEqual(again.markets["USA"]["ratio0"], plan.markets["USA"]["ratio1"])
            self.stable(again, table)
        self.assertGreaterEqual(moved, 6)

    def test_state_mode_locks_and_states_that_may_not_hold_a_block(self):
        # N3: a new block respects the locks the other passes apply to a region_state block (check_container)
        text = history([("STATE_A", "USA", bank(6, POSTWAR, state="STATE_A")),
                        ("STATE_B", "USA", bank(4, POSTWAR, state="STATE_B")),
                        ("STATE_C", "USA", other(2, "USA")), ("STATE_E", "USA", other(2, "USA"))])
        locks = [lock("STATE_A"), lock("STATE_C"), lock("STATE_E", commit="aaaaaaaaa", tag="*")]
        table = [row("USA", "USA", int(4 * PER), "STATE_A"), row("USA", "USA", int(3 * PER), "STATE_B"),
                 row("USA", "USA", int(3 * PER), "STATE_C"), row("USA", "USA", int(2 * PER), "STATE_NOWHERE"),
                 row("USA", "USA", int(3 * PER), "STATE_E")]
        plan = self.plan(text, table, locks=locks)
        self.assertEqual(plan.country("USA")[4], 6)
        self.assertEqual(plan.new_levels, {})                          # C and E are locked, NOWHERE is not in the history
        self.assertEqual(len(plan.no_block), 3)
        self.assertTrue(any("STATE_C" in x and "locked: test" in x for x in plan.no_block))
        self.assertTrue(any("STATE_E" in x and "locked: test" in x for x in plan.no_block))    # a commit lock, by blame
        self.assertTrue(any("STATE_NOWHERE" in x and "region_state" in x for x in plan.no_block))
        m = plan.markets["USA"]
        self.assertTrue(m["fits"])
        self.assertEqual(self.levels(plan)["STATE_A"], 6)              # the locked block holds
        self.assertEqual(plan.country("USA")[1], m["levels1"])
        self.assertGreater(self.levels(plan)["STATE_B"], 4)
        txt = F.render(plan, "t.tsv", [], [], 1, 0, False)
        sec = txt.split("may not hold a new block")[1].split("##")[0]
        for st in ("STATE_C", "STATE_E", "STATE_NOWHERE"):
            self.assertIn("- USA %s: supply" % st, sec)
        free = self.plan(text, table, locks=[lock("STATE_A")])         # without the locks the states get their blocks
        self.assertEqual(set(free.new_levels), {("new", "USA", "STATE_C"), ("new", "USA", "STATE_E")})

    def test_state_table_without_supply_in_the_bank_states(self):
        # N8: USA's cities are in a state the history does not have; its banks spread by their levels and it is said
        text = history([("STATE_A", "USA", bank(6, POSTWAR, state="STATE_A")),
                        ("STATE_B", "USA", bank(3, POSTWAR, state="STATE_B"))])
        table = [row("USA", "USA", int(round(19 * PER)), "STATE_NOWHERE")]
        plan = self.plan(text, table)
        self.assertEqual(plan.mode, "state")
        self.assertEqual(self.levels(plan), {"STATE_A": 12, "STATE_B": 6})
        self.assertEqual(sorted(set(plan.by_levels)), ["USA"])
        txt = F.render(plan, "t.tsv", [], [], 2, 0, False)
        self.assertIn("spread over their blocks by current levels)\n\n- USA\n", txt)
        self.stable(plan, table)

    def test_virtual_spec_tag(self):
        text = history([("STATE_BOMBAY", "HND", bank(6, TRAD, state="STATE_BOMBAY", tag="HND",
                                                     comment="HND S8 spec: elastic k=2.00: agency houses")),
                        ("STATE_PUNJAB", "HND", bank(2, TRAD, state="STATE_PUNJAB", tag="HND",
                                                     comment="PAK S8 spec: elastic k=2.00: Lahore branches")),
                        ("STATE_SINDH", "HND", bank(2, TRAD, state="STATE_SINDH", tag="HND"))])
        per = BANK_IN[TRAD] * F.T_BANKS / UC_OUT[OPEN]
        plan = self.plan(text, [row("HND", "HND", int(round(5 * per)))])
        self.assertEqual(plan.country("HND")[:2], (10, 5))             # counted under the owner
        self.assertEqual(self.levels(plan), {"STATE_BOMBAY": 3, "STATE_PUNJAB": 1, "STATE_SINDH": 1})
        tot = plan.spec_totals()                                       # set in the spec that sizes each block
        self.assertEqual(tot, {"HND": (3, {"STATE_BOMBAY": 3}, True),
                               "PAK": (2, {"STATE_PUNJAB": 1, "STATE_SINDH": 1}, True)})
        out = self.emit(plan)
        self.assertIn("# start_history PAK S8 spec: elastic k=2.00: Lahore branches; funding: market HND", out)
        self.assertIn("# start_history HND S8 spec: elastic k=2.00: agency houses; funding: market HND", out)
        self.assertNotIn("HND PAK", out)
        self.assertNotIn("PAK HND", out)

    def test_report_has_the_named_parts(self):
        text = history([("STATE_A", "USA", bank(4, POSTWAR, state="STATE_A")),
                        ("STATE_C", "CAN", bank(5, TRAD, own="country", tag="CAN"))])
        plan = self.plan(text, [row("USA", "USA", 400)])
        txt = F.render(plan, "t.tsv", plan.override_rows(), ["x"], 1, 0, False, notes=["a note"])
        for part in ("## World", "## Markets", "## Countries", "no whole number", "could not be placed",
                     "not in the table", "- CAN 5", "overrides.tsv rows", "Spec rows", "dry run", "- a note",
                     "more than double", "| blocks moved |", "may not hold a new block",
                     "## Rows whose measured throughput is clamped", "## Rows at the default throughput",
                     "1 blocks changed, 0 new, 0 removed"):
            self.assertIn(part, txt)
        self.assertNotIn("PROVISIONAL", txt)
        txt = F.render(plan, "t.tsv", [], [], 1, 0, False, provisional=True)
        self.assertIn("(PROVISIONAL TABLE)", txt.split("\n")[0])

    def test_urbanization_leaves_the_banks_out(self):
        # N7: the pass moves building_banks, so its own output must not make its table stale
        from tools.start_history import gamedata
        info = gamedata.building_info(REPO)
        self.assertGreater(info["building_banks"]["urbanization"], 0)
        a = self.files(history([("STATE_A", "USA", bank(4, POSTWAR, state="STATE_A") + other(9, "USA"))]))
        b = self.files(history([("STATE_A", "USA", bank(40, POSTWAR, state="STATE_A") + other(9, "USA"))]))
        ua, ub = F.static_urbanization(a, info), F.static_urbanization(b, info)
        self.assertEqual(ua, ub)
        self.assertEqual(ua, {"USA": 9 * info["building_food_industry"]["urbanization"]})


class Specs(unittest.TestCase):
    ROW = "building_banks\t72\tscale\t-\telastic\tbanks\tGBR.md 3\n"
    HOTEL = "building_hotels\t3\tscale\t-\telastic\thotels\tx\n"
    DIST = {"STATE_HOME_COUNTIES": 40, "STATE_LANCASHIRE": 15}

    def parsed(self, text, tag="XXX"):
        from tools.start_history import war_damaged
        with tempfile.TemporaryDirectory() as td:
            open(os.path.join(td, tag + ".tsv"), "w", encoding="utf-8", newline="").write(text)
            return [r for r in war_damaged.load_spec(tag, td) if r["building"] == F.BANKS]

    def test_spec_text(self):
        # N4: total, class, the distribution funding left, and the reason kept with "; funding rule" after it
        text = "# head\n" + self.HOTEL + self.ROW
        new, how = F.spec_text(text, 55, self.DIST)
        self.assertEqual(how, "set")
        want = "building_banks\t55\tSTATE_HOME_COUNTIES:40 STATE_LANCASHIRE:15\t-\tfixed\tbanks; funding rule\tGBR.md 3\n"
        self.assertEqual(new, text.replace(self.ROW, want))
        self.assertEqual(F.spec_text(new, 55, self.DIST), (new, "set"))             # a rerun adds nothing
        r, = self.parsed(new)
        self.assertEqual((r["total"], r["class"], r["distribution"], r["reason"]),
                         (55, "fixed", "STATE_HOME_COUNTIES:40 STATE_LANCASHIRE:15", "banks; funding rule"))
        # funding moved none of the spec's blocks: the distribution it has stays
        kept, _ = F.spec_text(text, 72, self.DIST, keep=True)
        self.assertIn("building_banks\t72\tscale\t-\tfixed\tbanks; funding rule\tGBR.md 3\n", kept)
        expl = self.ROW.replace("scale", "STATE_HOME_COUNTIES:50 STATE_LANCASHIRE:22")       # sums to 72: stays
        self.assertIn("\tSTATE_HOME_COUNTIES:50 STATE_LANCASHIRE:22\t", F.spec_text(expl, 72, self.DIST, keep=True)[0])
        off, _ = F.spec_text(expl, 55, self.DIST, keep=True)           # F4: it would not sum to the total: the result
        self.assertIn("building_banks\t55\tSTATE_HOME_COUNTIES:40 STATE_LANCASHIRE:15\t", off)
        weights = self.ROW.replace("scale", "STATE_HOME_COUNTIES:0.7 STATE_LANCASHIRE:0.3")  # weights, not levels
        self.assertIn("\tSTATE_HOME_COUNTIES:0.7 STATE_LANCASHIRE:0.3\t", F.spec_text(weights, 55, self.DIST, keep=True)[0])
        geo = self.ROW.replace("scale", "geo:finance")
        self.assertIn("\tgeo:finance\t", F.spec_text(geo, 72, self.DIST, keep=True)[0])
        self.assertNotIn("geo:finance", F.spec_text(geo, 55, self.DIST)[0])
        zero, _ = F.spec_text(text, 0, {})
        self.assertIn("building_banks\t0\t-\t-\tstrip\tbanks; funding rule\tGBR.md 3\n", zero)   # C4: no distribution
        self.assertEqual(self.parsed(zero)[0]["class"], "strip")
        crlf, _ = F.spec_text(self.ROW.replace("\n", "\r\n"), 5, {"STATE_X": 5})
        self.assertTrue(crlf.endswith("GBR.md 3\r\n"))
        eight = self.ROW.rstrip("\n") + "\tmedian\n"
        self.assertTrue(F.spec_text(eight, 9, {"STATE_X": 9})[0].endswith("\tbanks; funding rule\tGBR.md 3\tmedian\n"))
        for none in ("", "-"):                                         # no reason to keep: the bare one
            bare = self.ROW.replace("\tbanks\t", "\t%s\t" % none)
            self.assertIn("\tfixed\tfunding rule\t", F.spec_text(bare, 9, {"STATE_X": 9})[0])

    def test_row_with_a_dash_distribution(self):
        # a strip row (distribution `-`) that funding gives levels: `-` would be read as a state name by the refits
        strip = "building_banks\t0\t-\t-\tstrip\tno banks under the plan\tRUS.md\n"
        for keep in (False, True):
            new, _ = F.spec_text(strip, 4, {"STATE_MOSCOW": 3, "STATE_LENINGRAD": 1}, keep=keep)
            r, = self.parsed(new)
            self.assertEqual((r["total"], r["class"], r["distribution"], r["reason"]),
                             (4, "fixed", "STATE_MOSCOW:3 STATE_LENINGRAD:1", "no banks under the plan; funding rule"))
        still, _ = F.spec_text(strip, 0, {})
        self.assertEqual(self.parsed(still)[0]["class"], "strip")
        self.assertTrue(F._distribution_ok("scale!STATE_A,STATE_B"))
        self.assertTrue(F._distribution_ok("geo:finance"))
        self.assertTrue(F._distribution_ok("STATE_A:3 STATE_B"))
        self.assertFalse(F._distribution_ok("-"))
        self.assertFalse(F._distribution_ok(""))

    def test_missing_row_is_added_in_the_parser_format(self):
        new, how = F.spec_text("# head\n" + self.HOTEL, 115, {"STATE_NEW_YORK": 100, "STATE_ILLINOIS": 15})
        self.assertEqual(how, "added")
        self.assertTrue(new.startswith("# head\n" + self.HOTEL + "building_banks\t115\tSTATE_NEW_YORK:100 "
                                       "STATE_ILLINOIS:15\t-\tfixed\tfunding rule\t"))
        self.assertEqual(F.spec_text(self.HOTEL.rstrip("\n"), 2, {"STATE_X": 2})[0].count("\n"), 2)   # no last newline
        self.assertEqual(F.spec_text(self.HOTEL, 0, {}), (self.HOTEL, "none"))        # nothing to add for no banks
        r, = self.parsed(new)                                          # the refit's own parser reads it
        self.assertEqual((r["building"], r["total"], r["class"], r["reason"]),
                         ("building_banks", 115, "fixed", "funding rule"))

    def test_spec_updates_and_overrides(self):
        with tempfile.TemporaryDirectory() as td:
            open(os.path.join(td, "GBR.tsv"), "w", encoding="utf-8").write(self.ROW)
            open(os.path.join(td, "USA.tsv"), "w", encoding="utf-8").write(self.HOTEL)
            open(os.path.join(td, "FRA.tsv"), "w", encoding="utf-8").write(self.ROW)
            up, no_spec, added = F.spec_updates({"GBR": (55, self.DIST, True), "USA": (100, {"STATE_NEW_YORK": 100}, True),
                                                 "ROC": (14, {"STATE_SUZHOU": 14}, False),
                                                 "FRA": (72, {"STATE_ILE_DE_FRANCE": 72}, False)}, td)
            self.assertEqual(sorted(up), [os.path.join(td, x) for x in ("FRA.tsv", "GBR.tsv", "USA.tsv")])
            self.assertEqual((no_spec, added), (["ROC"], ["USA"]))
            self.assertIn("\tSTATE_HOME_COUNTIES:40 STATE_LANCASHIRE:15\t", up[os.path.join(td, "GBR.tsv")])
            self.assertIn("building_banks\t72\tscale\t-\tfixed\tbanks; funding rule", up[os.path.join(td, "FRA.tsv")])
            self.assertEqual(open(os.path.join(td, "GBR.tsv"), encoding="utf-8").read(), self.ROW)   # not written here
            for p, text in up.items():
                open(p, "w", encoding="utf-8", newline="").write(text)
            self.assertEqual(F.spec_updates({"GBR": (55, self.DIST, True), "FRA": (72, {"STATE_X": 72}, False)}, td),
                             ({}, [], []))                             # a rerun has nothing to set
            open(os.path.join(td, "ITA.tsv"), "w", encoding="utf-8").write(self.ROW + self.ROW)
            with self.assertRaises(SystemExit) as e:                   # a spec the refits cannot read stops the run
                F.spec_updates({"ITA": (5, {"STATE_LAZIO": 5}, True)}, td)
            self.assertIn("ITA.tsv does not parse", str(e.exception))
        text = "# head\nbuilding_banks\tabc123def\tS5\told\n"
        rows = [(F.BANKS, "abc123def", F.SLICE, "r"), (F.BANKS, "fff000111", F.SLICE, "r")]
        new, add = F.overrides_text(rows, text)
        self.assertEqual((len(add), new.count("\tFUND\t")), (2, 2))
        self.assertTrue(new.startswith(text))
        self.assertEqual(F.overrides_text(rows, new), (new, []))


class Balance(unittest.TestCase):
    def test_untraded_goods_are_out_of_scope(self):
        g = {x["good"]: x for x in GOODS}
        self.assertFalse(g["deposits"]["tradeable"])
        self.assertTrue(g["steel"]["tradeable"])
        self.assertFalse(balance.in_scope(g["deposits"]))
        self.assertTrue(balance.in_scope(g["steel"]))
        self.assertFalse(balance.in_scope(dict(g["steel"], tradeable=False)))
        self.assertTrue(balance.in_scope({k: v for k, v in g["steel"].items() if k != "tradeable"}))


class Command(unittest.TestCase):
    def run_cli(self, *args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = cli.main(["--root", REPO, "funding", *args])
        return rc, buf.getvalue()

    def test_band_is_checked(self):
        with self.assertRaises(SystemExit):
            self.run_cli("--band", "1.2,1.5")

    def test_write_is_refused_on_a_provisional_table(self):
        with tempfile.TemporaryDirectory() as td:
            t = os.path.join(td, "t.tsv")
            open(t, "w", encoding="utf-8").write(F.table_text([row("USA", "USA", 10)], UC_PMS, BANK_PMS,
                                                              ["PROVISIONAL. not measured"]))
            before = subprocess.run(["git", "-C", REPO, "status", "--porcelain"], capture_output=True).stdout
            with self.assertRaises(SystemExit) as e:
                self.run_cli("--table", t, "--write")
            self.assertIn("PROVISIONAL", str(e.exception))
            self.assertIn("--write is refused", str(e.exception))
            after = subprocess.run(["git", "-C", REPO, "status", "--porcelain"], capture_output=True).stdout
            self.assertEqual(before, after)

    def test_stale_table_is_refused_unless_forced(self):
        with tempfile.TemporaryDirectory() as td:
            t = os.path.join(td, "t.tsv")
            # a country that is not in the history at all: nothing to blame, the run is quick
            r = row("ZZQ", "ZZQ", 10)
            open(t, "w", encoding="utf-8").write(F.table_text([r], UC_PMS, BANK_PMS, ["test"], "abc1234", {"ZZQ": 500}))
            with self.assertRaises(SystemExit) as e:
                self.run_cli("--table", t)
            self.assertIn("static urbanization (banks left out)", str(e.exception))
            self.assertIn("ZZQ 500 -> 0", str(e.exception))
            rc, txt = self.run_cli("--table", t, "--force")
            self.assertEqual(rc, 0)
            self.assertIn("FORCED: static urbanization moved", txt)
            self.assertIn("market membership: not recorded in the table", txt)

    def test_provisional_table_result_is_pinned(self):
        """The per-market result of the provisional table on the tree's history. A change here is a change of the
        rule, of the recipes (06_urban.txt) or of the bank blocks in the history: update the figures knowingly."""
        _, meta = F.load_table(F.TABLE)
        if not meta["provisional"]:
            self.skipTest("the table has been measured from a save")
        if not HEAD:
            self.skipTest("not a git checkout (the commit locks need git blame)")
        rc, txt = self.run_cli()
        self.assertEqual(rc, 0)
        self.assertIn("(PROVISIONAL TABLE)", txt.split("\n")[0])
        self.assertIn("**country mode**", txt)
        self.assertIn("WARNING: the table records no save commit", txt)
        self.assertIn("market membership: the funding verdict's groupings, typed in", txt)
        self.assertIn("dry run: nothing written", txt)
        got = {}
        for line in txt.split("## Markets")[1].split("## Countries")[0].split("\n"):
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if len(c) >= 12 and c[9].isdigit():
                got[c[0]] = (int(c[9]), int(c[10]), c[6])
        self.assertEqual(got, PINNED)
        self.assertEqual(got["ARG"][:2], (17, 17))
        self.assertIn("| ARG | ARG |", txt)
        arg = next(l for l in txt.split("\n") if l.startswith("| ARG | ARG |"))
        self.assertEqual(arg.split("|")[12].strip(), "0")              # inside the band: no block moved


# market: (bank levels before, after, supply/demand after) -- provisional table, country mode, defaults; blocks
# that name no banking method count at the group's first method (C2)
PINNED = {"USA": (127, 221, "1.09"), "GBR": (83, 99, "1.09"), "RUS": (52, 67, "1.09"), "FRA": (17, 26, "1.07"),
          "ARG": (17, 17, "1.09"), "ITA": (9, 18, "1.30"), "NET": (6, 7, "3.27"), "AOZ": (3, 6, "1.93"),
          "MEX": (16, 11, "0.91"), "SPA": (8, 12, "1.06"), "BEL": (2, 4, "2.09"), "BRZ": (12, 8, "0.98"),
          "ROC": (14, 14, "0.62"), "HND": (26, 6, "1.03")}


# ---------------------------------------------------------------- --write, end to end, on a synthetic tree

LINKS = ("common/production_methods", "common/production_method_groups", "common/buildings", "common/building_groups",
         "common/goods", "common/scripted_effects", "common/history/countries", "common/history/states", "map_data")


class Write(unittest.TestCase):
    """`funding --write` on a small git repository: one buildings file of its own, the game data linked from the
    tree, its own specs folder and overrides.tsv."""

    STATES = [("STATE_A", "USA", other(9, "USA")),
              ("STATE_B", "USA", bank(1, POSTWAR, state="STATE_B", comment="USA S6 spec: banks")),
              ("STATE_C", "USA", bank(15, POSTWAR, state="STATE_C", above="\t\t\t# the old houses\n")),
              ("STATE_D", "CAN", bank(5, TRAD, own="country", tag="CAN")),
              ("STATE_E", "MEX", bank(6, TRAD, own="country", tag="MEX", above="\t\t\t# Mexico City\n")
               + other(2, "MEX")),
              ("STATE_F", "FRA", bank(10, POSTWAR, tag="FRA", state="STATE_F"))]
    FRA = "building_banks\t9\tscale\t-\telastic\tParis\tFRA.md\n"
    SPEC = ("# USA\nbuilding_hotels\t3\tscale\t-\telastic\thotels\tx\n"
            "building_banks\t16\tSTATE_C:15 STATE_B:1\t-\telastic\tWall Street and the regional houses\tUSA.md 4\n")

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
        for cmd in (["init", "-q"], ["add", "common/history/buildings/00_test.txt"], ["commit", "-q", "-m", "history"]):
            subprocess.run(git + cmd, check=True, capture_output=True)
        self.commit = subprocess.run(git + ["rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        self.specs = os.path.join(self.td.name, "specs")
        os.makedirs(self.specs)
        open(os.path.join(self.specs, "USA.tsv"), "w", encoding="utf-8").write(self.SPEC)
        open(os.path.join(self.specs, "FRA.tsv"), "w", encoding="utf-8").write(self.FRA)
        self.ov = os.path.join(self.td.name, "overrides.tsv")
        open(self.ov, "w", encoding="utf-8").write("#building\tcommit\tslice\treason\n")
        self.table = os.path.join(self.td.name, "t.tsv")
        rows = [row("USA", "USA", int(round(20 * PER)), "STATE_A", bank={POSTWAR: 16}),
                row("USA", "USA", int(round(10 * PER)), "STATE_B"),
                row("MEX", "MEX", 0, "STATE_E"), row("FRA", "FRA", int(round(10 * PER)), "STATE_F")]
        self.rows = rows
        open(self.table, "w", encoding="utf-8").write(F.table_text(rows, UC_PMS, BANK_PMS, ["test table"]))

    def run_funding(self, write=True):
        import argparse
        args = argparse.Namespace(root=self.root, measure=None, table=self.table, band="0.9,1.1",
                                  uc_throughput=F.T_UC, bank_throughput=F.T_BANKS,
                                  save_rev=None, assume_own_market=False, force=False, base=None, report=None,
                                  write=write)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = F.cmd_funding(args, self.specs, self.ov)
        self.assertEqual(rc, 0)
        return buf.getvalue()

    def state(self):
        return (open(self.hist, "rb").read(), open(os.path.join(self.specs, "USA.tsv"), "rb").read(),
                open(self.ov, "rb").read(), open(os.path.join(self.specs, "FRA.tsv"), "rb").read())

    def test_write_and_rerun(self):
        from tools.start_history import war_damaged
        before = self.state()
        dry = self.run_funding(write=False)
        self.assertIn("1 blocks changed, 1 new, 1 removed, 0 methods named (dry run: nothing written).", dry)
        self.assertEqual(self.state(), before)
        txt = self.run_funding()
        self.assertIn("1 blocks changed, 1 new, 1 removed, 0 methods named.", txt)
        self.assertIn("1 spec files change: USA", txt)
        self.assertIn("no spec file (nothing to set): MEX", txt)
        self.assertIn("overrides.tsv: 1 rows appended", txt)
        # the history: USA 16 -> 28 (A new 11, B 1 -> 2, C as it was), MEX's block and its comment line gone, CAN kept
        raw = open(self.hist, "rb").read()
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
        bf = parse.parse_file(self.hist)
        self.assertTrue(emit.roundtrip(bf)[0])
        got = {(r.owner, r.state): r.levels for r in bf.rows if r.building == F.BANKS}
        self.assertEqual(got, {("USA", "STATE_A"): 11, ("USA", "STATE_B"): 2, ("USA", "STATE_C"): 15,
                               ("CAN", "STATE_D"): 5, ("FRA", "STATE_F"): 10})
        # F4: FRA's market is inside the band: not moved, and its spec (elastic, another total) is left alone
        self.assertEqual(open(os.path.join(self.specs, "FRA.tsv"), encoding="utf-8").read(), self.FRA)
        text = raw.decode("utf-8-sig")
        self.assertNotIn("Mexico City", text)
        self.assertIn("# the old houses", text)
        self.assertIn("# start_history USA S6 spec: banks; funding: market USA bank levels 16 -> 28", text)
        self.assertIn("building_food_industry", text.split("s:STATE_E")[1])
        # the spec: total, class, the distribution that results, the hand-written reason kept
        rows = {r["building"]: r for r in war_damaged.load_spec("USA", self.specs)}
        b = rows["building_banks"]
        self.assertEqual((b["total"], b["class"], b["distribution"], b["reason"], b["source"]),
                         (28, "fixed", "STATE_C:15 STATE_A:11 STATE_B:2",
                          "Wall Street and the regional houses; funding rule", "USA.md 4"))
        self.assertEqual(rows["building_hotels"]["total"], 3)
        # overrides: the commit that last sized the changed blocks
        ov = open(self.ov, encoding="utf-8").read()
        self.assertEqual(ov.count("\n"), 2)
        self.assertIn("building_banks\t%s\tFUND\tfunding rule" % self.commit[:9], ov)
        # a second and a third run change nothing
        after = self.state()
        for _ in range(2):
            again = self.run_funding()
            self.assertIn("0 blocks changed, 0 new, 0 removed, 0 methods named.", again)
            self.assertIn("overrides.tsv: 0 rows appended", again)
            self.assertEqual(self.state(), after)

    def test_write_is_refused_without_state_data(self):
        # F1: rows per country: one line, nothing written (a country of a state table that would grow by its
        # current levels needs locks on the others: OnHistory.test_country_rows_are_a_dry_estimate)
        before = self.state()
        country = [dict(r, state=None) for r in self.rows]
        open(self.table, "w", encoding="utf-8").write(F.table_text(country, UC_PMS, BANK_PMS, ["test table"]))
        with self.assertRaises(SystemExit) as e:
            self.run_funding()
        self.assertIn("rows per country (no state data)", str(e.exception))
        self.assertNotIn("\n", str(e.exception))
        self.assertIn("## Changes not placed (no state data)", self.run_funding(write=False))
        self.assertEqual(self.state(), before)

    def test_nothing_is_written_when_a_spec_does_not_read_back(self):
        open(os.path.join(self.specs, "USA.tsv"), "a", encoding="utf-8").write(
            "building_banks\t3\tscale\t-\telastic\ta second row\tx\n")
        before = self.state()
        with self.assertRaises(SystemExit) as e:
            self.run_funding()
        self.assertIn("nothing written", str(e.exception))
        self.assertEqual(self.state(), before)                         # not the history either


if __name__ == "__main__":
    unittest.main(warnings="ignore")
