#!/usr/bin/env python3
"""Self-test of check_modifiers.py (one act, one modifier) on a small fixture mod.

    python3 .claude/tools/tests/test_check_modifiers.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..')))

import check_modifiers  # noqa: E402

STATIC = 'm_a = { x = 1 }\nm_b = { x = 1 }\nm_cost = { country_expenses_add = 1 }\n'
EFFECTS = ('fx = { add_modifier = { name = $MOD$ years = 1 } }\n'
           'gx = { if = { limit = { has_variable = $MOD$ } add_modifier = { name = $MOD$ years = 1 } } }\n')


def scan(option):
    with tempfile.TemporaryDirectory() as d:
        for path, text in (('common/static_modifiers/s.txt', STATIC), ('common/scripted_effects/e.txt', EFFECTS),
                           ('events/t.txt', 't.1 = { option = { ' + option + ' } }\n')):
            full = os.path.join(d, path)
            os.makedirs(os.path.dirname(full))
            with open(full, 'w', encoding='utf-8-sig') as f:
                f.write(text)
        found, scaled = check_modifiers.run(d)
        return len(found), len(scaled)


A = 'add_modifier = { name = m_a years = 1 }'
B = 'add_modifier = { name = m_b years = 1 }'


class OneModifier(unittest.TestCase):
    def test_decision_and_play_blocks(self):
        for key in ('when_taken', 'on_war_begins'):
            tree = check_modifiers.parse(f'd = {{ {key} = {{ {A} {B} }} }}')
            self.assertEqual(len(list(check_modifiers.effect_blocks(tree))), 1)

    def test_pair(self):
        self.assertEqual(scan(f'{A} {B}'), (1, 0))

    def test_other_duration(self):
        self.assertEqual(scan(f'{A} add_modifier = {{ name = m_b years = 2 }}'), (0, 0))

    def test_other_scope(self):
        self.assertEqual(scan(f'{A} c:USA = {{ {B} }}'), (0, 0))

    def test_root_and_hidden_are_the_same_scope(self):
        self.assertEqual(scan(f'{A} hidden_effect = {{ root = {{ {B} }} }}'), (1, 0))

    def test_scaled_cost(self):
        self.assertEqual(scan(f'{A} add_modifier = {{ name = m_cost years = 1 multiplier = cwp_cost_s }}'), (0, 1))

    def test_if_inside(self):
        self.assertEqual(scan(f'{A} if = {{ limit = {{ x = yes }} {B} }}'), (1, 0))

    def test_if_and_else(self):
        self.assertEqual(scan(f'if = {{ limit = {{ x = yes }} {A} }} else = {{ {B} }}'), (0, 0))

    def test_scripted_effect(self):
        self.assertEqual(scan(f'{A} fx = {{ MOD = m_b }}'), (1, 0))

    def test_two_calls_two_ifs(self):
        # the if inside gx is a new branch at each call
        self.assertEqual(scan('gx = { MOD = m_a }\n gx = { MOD = m_b }'), (0, 0))

    def test_marked(self):
        self.assertEqual(scan(f'{A}\n# cwp-mods-ok: test\n{B}'), (0, 0))


if __name__ == '__main__':
    unittest.main()
