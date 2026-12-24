#!/usr/bin/env python3
"""Self-test of check_mod.py rule 14 (entries that wait to open again) and its exemption in rule 11, on fixture files.

    python3 .claude/tools/tests/test_check_mod_reopen.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..')))

import check_mod  # noqa: E402

ENTRY = '''je_cwp_x = {
	is_shown_when_inactive = { is_subject = no }
	possible = {
		NOT = { has_variable = cwp_x_cd }
	}
	outcome = {
		effect = {
			set_variable = { name = cwp_x_cd %s }
			set_variable = cwp_x_closed
		}
	}
}
'''
REOPEN = '''cwp_x_reopen = {
	effect = {
		if = {
			limit = {
				has_variable = cwp_x_closed
				NOT = { has_journal_entry = je_cwp_x }
			}
			add_journal_entry = { type = je_cwp_x }
		}
	}
}
'''


class Reopen(unittest.TestCase):
    def run_check(self, entry, action=''):
        check_mod.findings.clear()
        check_mod.warnings.clear()
        with tempfile.TemporaryDirectory() as root:
            for name, text in (('common/journal_entries/a.txt', entry), ('common/on_actions/b.txt', action)):
                path = os.path.join(root, name)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, 'w', encoding='utf-8-sig') as f:
                    f.write(text)
            check_mod.check_je_openers(root)
            check_mod.check_je_reopen(root, {})
        out = len(check_mod.findings), len(check_mod.warnings)
        check_mod.findings.clear()
        check_mod.warnings.clear()
        return out

    def test_cooldown_without_script(self):
        self.assertEqual(self.run_check(ENTRY % 'years = 5'), (0, 1))

    def test_never_again_is_fine(self):
        self.assertEqual(self.run_check(ENTRY % 'value = 1'), (0, 0))

    def test_script_adds_it_again(self):
        self.assertEqual(self.run_check(ENTRY % 'years = 5', REOPEN), (0, 0))

    def test_added_while_inactive(self):
        plain = 'x = { effect = { add_journal_entry = { type = je_cwp_x } } }\n'
        self.assertEqual(self.run_check(ENTRY % 'years = 5', plain), (1, 0))


if __name__ == '__main__':
    unittest.main()
