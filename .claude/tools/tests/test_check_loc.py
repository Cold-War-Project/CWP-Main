#!/usr/bin/env python3
"""Self-test of check_loc.py on a small made-up mod.

    python3 .claude/tools/tests/test_check_loc.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..')))

import check_loc  # noqa: E402

SCRIPT = {
    'common/goods/a.txt': 'tanks = { cost = 10 }\n',
    'common/institutions/a.txt': 'institution_courts = { }\n',
    'common/scripted_effects/a.txt': 'say = { custom_tooltip = { text = say_$WHAT$_tt } }\n',
    'common/customizable_localization/a.txt':
        'names = { type = country text = { localization_key = nm trigger = { always = yes } } }\n'
        'names_long = { parent = names suffix = "_long" }\n',
    'map_data/state_regions/a.txt': 'STATE_X = { id = 1 city = x000001\n'
        '\tresource = { type = "building_iron_mine" undiscovered_amount = 4 } }\n',
    'events/a.txt': 'namespace = t\nt.1 = {\n\ttype = country_event\n\ttitle = t.1.t\n\tdesc = t.1.d\n'
                    '\timmediate = { say = { WHAT = hello } }\n\toption = { name = t.1.a }\n}\n'
                    't.2 = { hidden = yes }\n',
}
TEXT = '''l_english:
 tanks: "Tanks"
 institution_courts: "Courts"
 institution_courts_desc: "The [concept_law] is upheld by $tanks$."
 INSTITUTION_FUNDING_LEVEL_courts: "x"
 NO_INSTITUTION_courts: "x"
 say_hello_tt: "Hello, [ROOT.GetCustom('names_long')]"
 nm_long: "N"
 STATE_X: "X"
 building_iron_mine_discovered_resource: "Iron"
 HUB_NAME_STATE_X_city: "X City"
 t.1.t: "T"
 t.1.d: "D"
 t.1.a: "A"
'''
VANILLA = {'keys': {check_loc.digest('concept_law')}, 'gaps': {check_loc.digest('VALUE')},
           'functions': {check_loc.digest(f) for f in ('ROOT', 'SCOPE', 'GetCustom', 'gsInterestGroup', 'GetName', 'A', 'Is', 'Get',
                                                       'Not', 'GreaterThan', 'SelectLocalization', 'AddLocalizationIf', 'int')},
           'defined': {'old': ['common/customizable_localization/old.txt']}, 'calls': {'vanilla_text': ['old']}}


class CheckLoc(unittest.TestCase):
    def run_check(self, text=TEXT, script=None, allow=None, bom=True, name='a_l_english.yml'):
        with tempfile.TemporaryDirectory() as root:
            for path, body in {**SCRIPT, **(script or {}), f'localization/english/{name}': text}.items():
                full = os.path.join(root, path)
                os.makedirs(os.path.dirname(full), exist_ok=True)
                is_text = path.endswith('.yml')
                with open(full, 'w', encoding='utf-8-sig' if bom or not is_text else 'utf-8') as f:
                    f.write(body)
            return [msg for _, msg in check_loc.check(root, VANILLA, allow or {})[0]]

    def missing(self, key, **kw):
        found = self.run_check(**kw)
        self.assertEqual(len(found), 1, found)
        self.assertIn(key, found[0])

    def without(self, key):
        return ''.join(line for line in TEXT.splitlines(True) if not line.startswith(f' {key}:'))

    def test_complete_mod_passes(self):
        self.assertEqual(self.run_check(), [])

    def test_each_kind_of_missing_text_is_found(self):
        for key in ('INSTITUTION_FUNDING_LEVEL_courts',     # built from a key
                    'institution_courts_desc',
                    'say_hello_tt',                         # parameter of a scripted effect
                    'nm_long',                              # custom localization, parent + suffix
                    'HUB_NAME_STATE_X_city', 'STATE_X',     # map
                    'building_iron_mine_discovered_resource',
                    't.1.t', 't.1.a'):                      # event
            with self.subTest(key):
                self.missing(f"'{key}'", text=self.without(key))

    def test_reference_inside_a_text(self):
        self.missing("'planes'", text=TEXT + ' extra: "$planes$ $VALUE$"\n')

    def test_file_the_game_cannot_load_does_not_count(self):
        self.assertGreater(len(self.run_check(bom=False)), 5)
        self.assertGreater(len(self.run_check(name='a.yml')), 5)
        self.assertGreater(len(self.run_check(text=TEXT.replace('l_english:', 'l_french:'))), 5)

    def test_broken_line_does_not_count(self):
        self.missing("'STATE_X'", text=TEXT.replace(' STATE_X: "X"', ' STATE_X: "X'))

    def test_event_without_a_title_and_undefined_custom_localization(self):
        self.missing('has no title', script={'events/b.txt': 't.3 = { desc = t.1.d }\n'})
        self.missing("GetCustom('nope')", text=TEXT + " extra: \"[ROOT.GetCustom('nope')]\"\n")

    def test_vanilla_custom_localization_lost_in_an_overwrite(self):
        self.assertEqual(self.run_check(text=TEXT + " extra: \"[ROOT.GetCustom('old')]\"\n"), [])
        lost = {'common/customizable_localization/old.txt': '# emptied\n'}
        self.missing("'vanilla_text' calls", script=lost)
        self.assertEqual(self.run_check(script=lost, text=TEXT + ' vanilla_text: "New"\n'), [])
        self.assertEqual(len(self.run_check(script=lost, text=TEXT + " extra: \"[ROOT.GetCustom('old')]\"\n")), 2)

    def test_choice_between_two_texts(self):
        text = TEXT + " extra: \"[SelectLocalization(GreaterThan(A.Get('x'), '(int)0'), 'tanks', 'zz_2')]\"\n"
        self.missing("'zz_2'", text=text)
        self.missing("'zz_3'", text=TEXT + " extra: \"[AddLocalizationIf(Not(A.Is('x')), 'zz_3')]\"\n")

    def test_unknown_data_function(self):
        text = TEXT + " extra: \"The [SCOPE.%s('landowners_ig').GetName|v] and [concept_law]\"\n"
        self.assertEqual(self.run_check(text=text % 'gsInterestGroup'), [])
        self.missing("'sInterestGroup'", text=text % 'sInterestGroup')
        self.assertEqual(self.run_check(text=text % 'sInterestGroup', allow={'sInterestGroup': (1, 'why')}), [])

    def test_gui_file(self):
        self.assertEqual(self.run_check(script={'gui/a.gui': 'a = {\n\t# text = "[Old.Gone]"\n\tsize = { @[width*2] 10 }\n'
                                                '\ttext = "#v [ROOT.GetName]#!" # was [Old.Gone]\n}\n'}), [])
        self.missing("'GetNam'", script={'gui/a.gui': 'a = { visible = yes tooltip = "#v [ROOT.GetNam]#!" }\n'})

    def test_comment_after_a_text(self):
        self.assertEqual(self.run_check(text=TEXT + ' extra: "x" # was "$zz$"\n'), [])
        self.missing("'zz'", text=TEXT + ' extra: "a "b" #bold $zz$#!"\n')

    def test_wrong_case_is_named(self):
        self.missing('upper and lower case differ', text=TEXT.replace(' tanks:', ' Tanks:').replace('$tanks$', 'tanks'))

    def test_allow_list(self):
        text = self.without('STATE_X')
        self.assertEqual(self.run_check(text=text, allow={'STATE_X': (1, 'why')}), [])
        self.missing('no reason', text=text, allow={'STATE_X': (1, '')})
        self.missing('no longer missing', allow={'STATE_X': (1, 'why')})

    def test_vanilla_hash_file_is_readable_and_filled(self):
        vanilla = check_loc.load_vanilla()
        self.assertGreater(len(vanilla['keys']), 100000)
        self.assertIn(check_loc.digest('concept_law'), vanilla['keys'])


if __name__ == '__main__':
    unittest.main()
