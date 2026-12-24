#!/usr/bin/env python3
"""Self-test of check_mod.py rule 12 (has_law_or_variant takes the parent law), on fixture files.

    python3 .claude/tools/tests/test_check_mod_law_variants.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..')))

import check_mod  # noqa: E402

LAWS = 'law_monarchy = {\n\tgroup = x\n}\nlaw_colony = {\n\tgroup = x\n\tparent = law_monarchy\n}\n'


class LawVariants(unittest.TestCase):
    def run_check(self, trigger):
        check_mod.findings.clear()
        with tempfile.TemporaryDirectory() as root:
            for name, text in (('common/laws/a.txt', LAWS), ('events/b.txt', trigger)):
                path = os.path.join(root, name)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, 'w', encoding='utf-8-sig') as f:
                    f.write(text)
            check_mod.check_law_variants(root)
        found = list(check_mod.findings)
        check_mod.findings.clear()
        return found

    def test_variant(self):
        self.assertEqual(len(self.run_check('x = { has_law_or_variant = law_type:law_colony }\n')), 1)

    def test_parent(self):
        self.assertEqual(self.run_check('x = { has_law_or_variant = law_type:law_monarchy }\n'), [])

    def test_has_law_and_comments(self):
        self.assertEqual(self.run_check('x = { has_law = law_type:law_colony } # has_law_or_variant = law_type:law_colony\n'), [])


if __name__ == '__main__':
    unittest.main()
