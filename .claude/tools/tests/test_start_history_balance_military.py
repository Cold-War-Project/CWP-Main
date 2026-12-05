#!/usr/bin/env python3
"""Self-test of the military goods in tools/start_history/balance.py (band, scope, joint factor).

    python3 .claude/tools/tests/test_start_history_balance_military.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, REPO)

from tools.start_history import balance as B  # noqa: E402

BAND = B.MILITARY_BAND


class JointTarget(unittest.TestCase):
    def test_band_is_one_to_one_point_one(self):
        self.assertEqual(BAND, (1.0, 1.1))
        for g in B.MILITARY_GOODS:
            self.assertEqual(B.staple_band(g, (0.9, 1.1), set()), BAND)
        self.assertEqual(B.staple_band("steel", (0.9, 1.1), set()), (0.9, 1.1))

    def test_both_short_smallest_factor_that_fits(self):
        # 0.9 and 0.95: [1.111, 1.222] and [1.0526, 1.158] -> [1.111, 1.158]: the smallest factor, 1.111
        f = B.joint_target(1.0, [0.9, 0.95], BAND)
        self.assertAlmostEqual(f, 1 / 0.9)
        self.assertGreaterEqual(0.9 * f, 1.0 - 1e-12)
        self.assertLessEqual(0.95 * f, 1.1)

    def test_conflict_scarcest_bottom_wins(self):
        f = B.joint_target(1.0, [0.77, 0.95], BAND)
        self.assertAlmostEqual(f, 1 / 0.77)
        self.assertAlmostEqual(0.77 * f, 1.0)
        self.assertGreater(0.95 * f, 1.1)      # the other good passes the top: the conflict

    def test_over_supply_comes_down_to_the_top(self):
        f = B.joint_target(1.0, [1.4, 1.3], BAND)
        self.assertAlmostEqual(f, 1.1 / 1.4)   # both under 1.1 needs the larger glut to reach the top
        self.assertLessEqual(1.4 * f, 1.1 + 1e-12)
        self.assertGreaterEqual(1.3 * f, 1.0)

    def test_single_good_matches_the_edge_rule(self):
        self.assertAlmostEqual(B.joint_target(1.0, [0.84], BAND), 1 / 0.84)
        self.assertAlmostEqual(B.joint_target(1.0, [1.5], BAND), 1.1 / 1.5)

    def test_inside_holds(self):
        # inside the joint interval the factor holds (no relaxing toward 1 for military goods)
        self.assertEqual(B.joint_target(1.25, [1.05, 1.08], BAND), 1.25)

    def test_conflict_steps_down_to_a_when_above_it(self):
        # ratios 1.05 and 1.5: A = 0.952 x cur > B = 0.733 x cur; the factor steps to A, not holds
        f = B.joint_target(1.0, [1.05, 1.5], BAND)
        self.assertAlmostEqual(f, 1 / 1.05)


class Scope(unittest.TestCase):
    def test_military_goods_in_scope_and_excluded_from_fill(self):
        goods = B.goods_table(REPO)
        sc, st = B.scope_goods(REPO, goods)
        for g in B.MILITARY_GOODS:
            self.assertIn(g, sc)
            self.assertNotIn(g, st)
        for g in ("tanks", "missiles", "military_aircraft"):
            self.assertNotIn(g, sc)
        self.assertIn("military", B.FILL_EXCLUDE_CATEGORIES)

    def test_small_arms_manufactories_make_small_arms_and_artillery(self):
        from tools.start_history import parse as P
        m = B.Model(REPO, P.parse_all(REPO))
        row = next(r for bf in m.files for r in bf.rows if r.building == "building_small_arms_manufactories"
                   and r.levels > 0)
        ins, outs = m.recipe(row.building, row.pms)
        self.assertEqual(m.main_good(row.building, row.pms), "small_arms")
        self.assertIn("artillery", outs)


class EndToEnd(unittest.TestCase):
    def test_solve_joint_factor(self):
        """The tree's own history and recipes, a synthetic save: small arms 0.77 and artillery 0.95 of the army's orders,
        ammunition 0.84: one joint factor lifts small arms to its bottom (artillery over the top: the conflict), the
        ammunition factor lifts ammunition into the band, artillery follows small arms, and nothing else moves."""
        from tools.start_history import parse as P
        m = B.Model(REPO, P.parse_all(REPO))
        S0, _ = m.flows()
        ratio = {"small_arms": 0.77, "artillery": 0.95, "ammunition": 0.84}
        out = {g: S0[g] for g in ratio}
        inp = {g: out[g] / r for g, r in ratio.items()}
        save = {"out": out, "inp": inp, "price": {}, "inp_by": {g: {"building_army_logistics_center": inp[g]}
                                                               for g in ratio},
                "market": {}}
        log = []
        scope = set(ratio)
        factor, levels, rows_out, pop, prod, first, terms, filled = B.solve(save, m, m, scope, (0.9, 1.1), REPO, "HEAD",
                                                                              log, None, frozenset(), scope, fill=False)
        self.assertEqual(factor["artillery"], factor["small_arms"])
        # locked rows (PRC, ROC) and whole levels make the factor a little larger than 1 / ratio
        self.assertTrue(1 / 0.77 - 0.01 <= factor["small_arms"] <= 1 / 0.77 + 0.1, factor)
        self.assertTrue(1 / 0.84 - 0.01 <= factor["ammunition"] <= 1 / 0.84 + 0.1, factor)
        q, d, _ = rows_out["small_arms"]
        self.assertGreaterEqual(q / d, 1.0 - 0.01)
        q, d, _ = rows_out["ammunition"]
        self.assertTrue(1.0 - 0.01 <= q / d <= 1.1)
        self.assertEqual(filled, {})
        self.assertTrue(any("iteration settled" in x for x in log), log)


if __name__ == "__main__":
    unittest.main()
