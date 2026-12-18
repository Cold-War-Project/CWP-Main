#!/usr/bin/env python3
"""Self-test of check_mod.py rule 7 (no grind buttons), on fixture strings.

    python3 .claude/tools/tests/test_check_mod_regrind.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..')))

import check_mod  # noqa: E402

REBUY = '''b_rebuy = {
	possible = { NOT = { has_modifier = m_x } }
	effect = { add_modifier = { name = m_x months = 12 } }
}
'''
NATIVE = '''b_native = {
	cooldown = { months = 12 }
	possible = { always = yes }
	effect = { add_progress = { value = 5 name = some_bar } }
}
'''
STANCE = '''b_stance = {
	possible = { NOT = { has_variable = cwp_stance_x_lockout } }
	selected = { has_variable = cwp_stance_x }
	effect = {
		if = { limit = { has_variable = cwp_stance_x } remove_variable = cwp_stance_x }
		else = { set_variable = cwp_stance_x add_modifier = { name = m_x } }
		set_variable = { name = cwp_stance_x_lockout months = 12 }
	}
}
'''
ONCE = '''b_once = {
	possible = { scope:journal_entry ?= { NOT = { has_variable = b_done } } }
	effect = { scope:journal_entry ?= { set_variable = b_done } }
}
'''
MARKED = '''b_marked = {
	# cwp-grind-ok: one press per election campaign
	possible = { NOT = { has_modifier = m_y } }
	effect = { add_modifier = { name = m_y months = 24 } }
}
'''

NOR_GATE = '''b_nor = {
	possible = { NOR = { has_variable = v_t } }
	effect = { set_variable = { name = v_t months = 6 } }
}
'''
GLOBAL_GATE = '''b_global = {
	possible = { NOT = { has_global_variable = gv_t } }
	effect = { set_global_variable = { name = gv_t months = 6 } }
}
'''
JE_GATE = '''b_je = {
	possible = { scope:journal_entry ?= { NOT = { has_variable = v_je } } }
	effect = { scope:journal_entry ?= { set_variable = { name = v_je months = 6 } } }
}
'''
NESTED = '''b_nested = {
	possible = { NOT = { has_modifier = m_n } }
	effect = { add_modifier = { name = m_n multiplier = { value = cwp_cost_s } months = 12 } }
}
'''
NESTED_STANCE = '''b_nested_ok = {
	possible = { NOT = { has_modifier = m_n } }
	effect = { add_modifier = { name = m_n multiplier = { value = cwp_cost_s } } }
}
'''


def hits(text):
    out = []
    check_mod.check_button_regrind('x.txt', text, out)
    return out


class Regrind(unittest.TestCase):
    def setUp(self):
        check_mod.findings.clear()

    def test_modifier_rebuy_flagged(self):
        h = hits(REBUY)
        self.assertEqual([x[0] for x in h], ['b_rebuy'])

    def test_native_cooldown_with_bar(self):
        h = hits(NATIVE)
        self.assertEqual(len(h), 1)
        self.assertIn('pushes a bar', h[0][3])

    def test_stance_clean(self):
        self.assertEqual(hits(STANCE), [])

    def test_once_clean(self):
        self.assertEqual(hits(ONCE), [])

    def test_marker_clean(self):
        self.assertEqual(hits(MARKED), [])

    def test_nor_gate_flagged(self):
        self.assertEqual([h[0] for h in hits(NOR_GATE)], ['b_nor'])

    def test_global_variable_gate_flagged(self):
        self.assertEqual([h[0] for h in hits(GLOBAL_GATE)], ['b_global'])

    def test_je_scoped_timed_variable_flagged(self):
        self.assertEqual([h[0] for h in hits(JE_GATE)], ['b_je'])

    def test_nested_brace_timed_modifier_flagged(self):
        self.assertEqual([h[0] for h in hits(NESTED)], ['b_nested'])

    def test_nested_brace_untimed_clean(self):
        self.assertEqual(hits(NESTED_STANCE), [])

    def test_stale_baseline(self):
        with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as f:
            f.write('# header\nb_gone\nb_rebuy\n')
        old = check_mod.GRIND_BASELINE
        check_mod.GRIND_BASELINE = f.name
        try:
            check_mod.apply_grind_baseline(hits(REBUY), full_run=True)
        finally:
            check_mod.GRIND_BASELINE = old
            os.unlink(f.name)
        self.assertEqual(len(check_mod.findings), 1)
        self.assertIn("stale baseline entry 'b_gone'", check_mod.findings[0])

    def test_bar_moved_only_by_buttons(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, 'common', 'scripted_buttons'))
            os.makedirs(os.path.join(d, 'common', 'scripted_progress_bars'))
            bar = os.path.join(d, 'common', 'scripted_progress_bars', 'b.txt')
            btn = os.path.join(d, 'common', 'scripted_buttons', 'b.txt')
            with open(bar, 'w') as f:
                f.write('only_buttons_bar = {\n\tstart_value = 0\n}\nlive_bar = {\n\tmonthly_progress = { }\n}\n')
            with open(btn, 'w') as f:
                f.write(NATIVE.replace('some_bar', 'only_buttons_bar'))
            old = check_mod.MOD
            check_mod.MOD = d
            try:
                check_mod.check_bar_currency([bar], {btn})
            finally:
                check_mod.MOD = old
        self.assertEqual(len(check_mod.findings), 1)
        self.assertIn("'only_buttons_bar' is moved only by buttons", check_mod.findings[0])


if __name__ == '__main__':
    unittest.main()
