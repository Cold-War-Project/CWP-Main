#!/usr/bin/env python3
"""Self-test of check_bar_tooltips.py on a small made-up mod.

    python3 .claude/tools/tests/test_check_bar_tooltips.py
"""
import contextlib
import io
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..')))

import check_bar_tooltips as cb  # noqa: E402

BARS = '''cwp_x_bar = { monthly_progress = {
	progress_condition = { limit = { owner = { has_variable = cwp_patrols } } add = { value = 1 } }
	progress_condition = { limit = { owner = { NOT = { has_modifier = cwp_calm } } } add = { value = 1 } }
} }
'''
EFFECTS = 'cwp_push = { je:je_x ?= { add_progress = { name = $BAR$ value = 5 } } }\n'
LOC = '''l_english:
 cwp_x_bar: "Tension"
 cwp_up_tt: "$cwp_x_bar$ #v +5#!"
 cwp_words_tt: "Tension #v +5#!"
 cwp_vague_tt: "$cwp_x_bar$ rises"
'''


def run(effect, allow=''):
    with tempfile.TemporaryDirectory() as mod:
        for path, text in (('common/scripted_progress_bars/a.txt', BARS), ('common/scripted_effects/a.txt', EFFECTS),
                           ('common/scripted_buttons/a.txt', 'cwp_b = { effect = { %s } }\n' % effect),
                           ('localization/english/a_l_english.yml', LOC), ('allow.txt', allow)):
            full = os.path.join(mod, path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, 'w', encoding='utf-8-sig') as f:
                f.write(text)
        old = cb.cl.MOD, cb.ALLOW
        cb.cl.MOD, cb.ALLOW = mod, os.path.join(mod, 'allow.txt')
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                code = cb.main()
        finally:
            cb.cl.MOD, cb.ALLOW = old
        return code, out.getvalue()


PUSH = 'cwp_push = { BAR = cwp_x_bar }'


class BarTooltips(unittest.TestCase):
    def test_change_through_an_effect_needs_a_tooltip(self):
        code, out = run(PUSH)
        self.assertEqual(code, 1)
        self.assertIn('cwp_b moves cwp_x_bar', out)

    def test_named_bar_and_number_pass(self):
        self.assertEqual(run('custom_tooltip = cwp_up_tt ' + PUSH)[0], 0)
        self.assertEqual(run('custom_tooltip = { text = cwp_words_tt %s }' % PUSH)[0], 0)

    def test_no_number_or_hidden_tooltip_fails(self):
        self.assertEqual(run('custom_tooltip = cwp_vague_tt ' + PUSH)[0], 1)
        self.assertEqual(run('hidden_effect = { custom_tooltip = cwp_up_tt %s }' % PUSH)[0], 1)

    def test_monthly_term(self):
        code, out = run('set_variable = cwp_patrols')
        self.assertEqual(code, 1)
        self.assertIn('MONTHLY', out)
        self.assertEqual(run('add_modifier = { name = cwp_calm }')[0], 0)     # only forbidden by the bar

    def test_allow_list_and_stale_line(self):
        self.assertEqual(run(PUSH, 'cwp_b cwp_x_bar  # reviewed\n')[0], 0)
        self.assertEqual(run(PUSH, '* cwp_x_bar  # reviewed\n')[0], 0)
        self.assertEqual(run('custom_tooltip = cwp_up_tt ' + PUSH, 'cwp_b cwp_x_bar  # reviewed\n')[0], 1)


if __name__ == '__main__':
    unittest.main()
