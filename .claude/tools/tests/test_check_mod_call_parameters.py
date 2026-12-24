#!/usr/bin/env python3
"""Self-test of check_mod.py rule 13 (callers give every parameter), on fixture files.

    python3 .claude/tools/tests/test_check_mod_call_parameters.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..')))

import check_mod  # noqa: E402

EFFECT = 'cwp_move = {\n\tadd = $FEAR$\n\tcustom_tooltip = cwp_$TT$_tt\n}\n'


class CallParameters(unittest.TestCase):
    def run_check(self, call):
        check_mod.findings.clear()
        with tempfile.TemporaryDirectory() as root:
            for name, text in (('common/scripted_effects/a.txt', EFFECT), ('events/b.txt', call)):
                path = os.path.join(root, name)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, 'w', encoding='utf-8-sig') as f:
                    f.write(text)
            check_mod.check_call_parameters(root)
        found = list(check_mod.findings)
        check_mod.findings.clear()
        return found

    def test_one_missing(self):
        found = self.run_check('x = { cwp_move = { FEAR = 5 } }\n')
        self.assertEqual(len(found), 1)
        self.assertIn('without TT', found[0])

    def test_all_given(self):
        self.assertEqual(self.run_check('x = {\n\tcwp_move = {\n\t\tFEAR = 5\n\t\tTT = up\n\t}\n}\n'), [])

    def test_yes(self):
        self.assertEqual(len(self.run_check('x = { cwp_move = yes }\n')), 1)


if __name__ == '__main__':
    unittest.main()
