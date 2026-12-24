#!/usr/bin/env python3
"""Self-test of check_tooltip_voice.py.

    python3 .claude/tools/tests/test_check_tooltip_voice.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..')))

import check_tooltip_voice as cv  # noqa: E402


def kinds(text, key='x_tt'):
    return [kind for kind, _ in cv.judge(text, key)]


class Voice(unittest.TestCase):
    def test_passive(self):
        for text in ('Political prisoners have been released', 'No withdrawal has not yet been announced',
                     'It can be signed once both are in', 'The rising is #v broken#!', 'Our $ig_x$ are being paid'):
            self.assertEqual(kinds(text), ['PASSIVE'], text)

    def test_active(self):
        for text in ('We have released our political prisoners', 'The Communists are in government',
                     'We are independent', 'None of our states is heavily devastated', 'The war has ended'):
            self.assertEqual(kinds(text), [], text)

    def test_until(self):
        self.assertEqual(kinds('While in force: unit offense #v +10%#!'), ['UNTIL'])
        self.assertEqual(kinds('#v +1#! a month while the policy is in force'), ['UNTIL'])
        self.assertEqual(kinds('A land reform law is in force'), [])

    def test_vague(self):
        self.assertEqual(kinds('Strengthens our army'), ['VAGUE'])
        self.assertEqual(kinds('Strengthens our army for #v 2#! years'), ['VAGUE'])
        self.assertEqual(kinds('Strengthens our army: offense #v +10%#!'), [])
        self.assertEqual(kinds('Strengthens our army', 'x_button_desc'), [])

    def test_which_keys(self):
        with tempfile.TemporaryDirectory() as mod:
            for path, text in (('common/scripted_buttons/a.txt', 'b = { desc = "b_text" }'),
                               ('events/a.txt', 'e.1 = { option = { custom_tooltip = e.1.effect } }'),
                               ('localization/english/a_l_english.yml',
                                'l_english:\n b_text: "It is done"\n e.1.effect: "It is done"\n x_tt: "It is done"\n'
                                ' e.1.d: "It is done"\n')):
                full = os.path.join(mod, path)
                os.makedirs(os.path.dirname(full), exist_ok=True)
                with open(full, 'w', encoding='utf-8-sig') as f:
                    f.write(text)
            count, found = cv.check(mod, allow={'x_tt'})
        self.assertEqual((count, [f[0] for f in found]), (3, ['b_text', 'e.1.effect']))


if __name__ == '__main__':
    unittest.main()
