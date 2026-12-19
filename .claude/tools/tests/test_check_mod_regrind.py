#!/usr/bin/env python3
"""Self-test of check_mod.py rule 7 (grind buttons, warning only), on fixture strings.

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
VISIBLE_GATE = '''b_visible = {
	visible = { NOT = { has_modifier = m_v } }
	effect = { add_modifier = { name = m_v months = 120 } }
}
'''
NO_SPACE_NOT = '''b_nospace = {
	possible = { NOT={ has_modifier = m_s } }
	effect = { add_modifier = { name = m_s months = 12 } }
}
'''
HIDDEN_ADD = '''b_hidden = {
	possible = { NOT = { has_modifier = m_h } }
	effect = { cwp_add_timed = { MOD = m_h } }
}
'''
HIDDEN_GATE = '''b_hgate = {
	possible = { cwp_not_running = yes }
	effect = { add_modifier = { name = m_g months = 12 } }
}
'''
HIDDEN_BOTH = '''b_both = {
	possible = { cwp_not_running_g = yes }
	effect = { cwp_add_nested = yes }
}
'''


def hits(text):
    out = []
    check_mod.check_button_regrind('x.txt', text, out)
    return out


class Regrind(unittest.TestCase):
    def setUp(self):
        check_mod.findings.clear()
        check_mod.warnings.clear()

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

    def test_gate_in_visible_flagged(self):
        self.assertEqual([h[0] for h in hits(VISIBLE_GATE)], ['b_visible'])

    def test_not_without_spaces_flagged(self):
        self.assertEqual([h[0] for h in hits(NO_SPACE_NOT)], ['b_nospace'])

    def test_timed_add_in_scripted_effect_flagged(self):
        check_mod._SCRIPTS.clear()
        check_mod._SCRIPTS['cwp_add_timed'] = 'add_modifier = { name = $MOD$ months = 12 }'
        try:
            self.assertEqual([h[0] for h in hits(HIDDEN_ADD)], ['b_hidden'])
        finally:
            check_mod._SCRIPTS.clear()

    def test_gate_in_scripted_trigger_flagged(self):
        check_mod._SCRIPTS.clear()
        check_mod._SCRIPTS['cwp_not_running'] = 'NOT = { has_modifier = m_g }'
        try:
            self.assertEqual([h[0] for h in hits(HIDDEN_GATE)], ['b_hgate'])
        finally:
            check_mod._SCRIPTS.clear()

    def test_two_levels_of_expansion(self):
        check_mod._SCRIPTS.clear()
        check_mod._SCRIPTS['cwp_not_running_g'] = 'NOT = { has_modifier = m_n2 }'
        check_mod._SCRIPTS['cwp_add_nested'] = 'cwp_add_inner = yes'
        check_mod._SCRIPTS['cwp_add_inner'] = 'add_modifier = { name = m_n2 months = 6 }'
        try:
            self.assertEqual([h[0] for h in hits(HIDDEN_BOTH)], ['b_both'])
        finally:
            check_mod._SCRIPTS.clear()

    def test_scripted_effect_without_gate_clean(self):
        check_mod._SCRIPTS.clear()
        check_mod._SCRIPTS['cwp_add_timed'] = 'add_modifier = { name = $MOD$ months = 12 }'
        try:
            self.assertEqual(hits(HIDDEN_ADD.replace('NOT = { has_modifier = m_h }', 'always = yes')), [])
        finally:
            check_mod._SCRIPTS.clear()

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
        self.assertEqual(len(check_mod.findings), 0)   # grind is a warning, never a failure
        self.assertEqual(len(check_mod.warnings), 1)
        self.assertIn("stale baseline entry 'b_gone'", check_mod.warnings[0])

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
