#!/usr/bin/env python3
"""Self-test of check_mod.py rule 10 (journal entries opened by script), on fixture files.

    python3 .claude/tools/tests/test_check_mod_je_openers.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..')))

import check_mod  # noqa: E402

JE = 'common/journal_entries/cwp_x.txt'
EVENT = 'events/cwp_x_events.txt'
ADD = 'cwp_x.1 = {\n\toption = {\n\t\tadd_journal_entry = {\n\t\t\ttype = je_x\n\t\t}\n\t}\n}\n'


class JournalEntryOpeners(unittest.TestCase):
    def run_check(self, files):
        check_mod.findings.clear()
        with tempfile.TemporaryDirectory() as root:
            for name, text in files.items():
                path = os.path.join(root, name)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, 'w', encoding='utf-8-sig') as f:
                    f.write(text)
            mod, check_mod.MOD = check_mod.MOD, root
            try:
                check_mod.check_je_openers(root)
            finally:
                check_mod.MOD = mod
        found = list(check_mod.findings)
        check_mod.findings.clear()
        return found

    def test_conditions_and_script(self):
        found = self.run_check({JE: 'je_x = {\n\tis_shown_when_inactive = { always = no }\n\tpossible = { always = yes }\n}\n', EVENT: ADD})
        self.assertEqual(len(found), 1)
        self.assertIn('je_x', found[0])

    def test_script_only(self):
        self.assertEqual(self.run_check({JE: 'je_x = {\n\tgroup = je_group_x\n}\n', EVENT: ADD}), [])

    def test_conditions_only(self):
        self.assertEqual(self.run_check({JE: 'je_x = {\n\tpossible = { always = yes }\n}\n', EVENT: '# ' + ADD.replace('\n', ' ')}), [])

    def test_possible_only(self):
        self.assertEqual(self.run_check({JE: 'je_x = {\n\tpossible = { always = yes }\n}\n', EVENT: ADD}), [])

    def test_live_override(self):
        files = {EVENT: ADD, 'common/journal_entries/zz_vanilla.txt':
                 'REPLACE:je_x = { is_shown_when_inactive = { always = yes } possible = { always = yes } }\n'}
        self.assertEqual(len(self.run_check(files)), 1)

    def test_nested_and_commented_fields_do_not_count(self):
        je = 'je_x = {\n\t# is_shown_when_inactive = { }\n\tcustom = { is_shown_when_inactive = { always = yes } }\n}\n'
        self.assertEqual(self.run_check({JE: je, EVENT: ADD}), [])

    def test_switched_off_vanilla_entry(self):
        files = {JE: 'je_x = { is_shown_when_inactive = { always = yes } }\n', EVENT: ADD,
                 'common/journal_entries/zz_unwanted.txt': 'REPLACE:je_x = { is_shown_when_inactive = { always = no } possible = { always = no } }\n'}
        self.assertEqual(self.run_check(files), [])


if __name__ == '__main__':
    unittest.main()
