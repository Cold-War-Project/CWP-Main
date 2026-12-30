#!/usr/bin/env python3
"""Self-test of check_variables.py on fixture files.

    python3 .claude/tools/tests/test_check_variables.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..')))

import check_variables as cv  # noqa: E402

EFFECTS = '''cwp_store = {
	set_variable = { name = cwp_$X$_a value = flag:$F$ months = 3 }	# cwp_in_a_comment
	change_global_variable = { name = cwp_total add = 1 }
}
cwp_no_caller = { set_variable = cwp_from_no_caller }
cwp_no_caller_with = { set_variable = cwp_never_$X$ }
'''
TRIGGERS = '''cwp_asks = { has_variable = cwp_asked }
cwp_no_caller_asks = { has_variable = cwp_lonely }
'''
EVENTS = '''cwp_t.1 = {
	trigger = { cwp_asks = yes always = no var:cwp_one_b ?= flag:yes }
	immediate = {
		cwp_store = { X = one F = yes }
		cwp_store = { X = two F = no }
		set_variable = cwp_lonely
		set_global_variable = { name = cwp_total value = 0 }
		add_to_global_variable_list = { name = cwp_list target = this }
		remove_variable = cwp_gone
		set_variable = { name = cwp_one_b value = flag:no }
	}
}
'''


class Counting(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        for path, text in (('common/scripted_effects/e.txt', EFFECTS), ('common/scripted_triggers/t.txt', TRIGGERS), ('events/e.txt', EVENTS)):
            full = os.path.join(self.dir.name, path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, 'w', encoding='utf-8-sig') as f:
                f.write(text)
        self.script = cv.Script(self.dir.name)
        self.names = self.script.open_names()

    def tearDown(self):
        self.dir.cleanup()

    def test_unread(self):
        # by call values; an effect without parameters counts without a caller, a trigger does not
        self.assertEqual(set(self.names['unread']), {'cwp_one_a', 'cwp_two_a', 'cwp_from_no_caller', 'cwp_lonely', 'cwp_list'})

    def test_unset(self):
        self.assertEqual(set(self.names['unset']), {'cwp_asked', 'cwp_gone'})

    def test_flag(self):
        self.assertEqual(set(self.names['flag']), {'no'})

    def test_register_closes_everything(self):
        rows = [('unread', 'cwp_*', 'x'), ('unset', 'cwp_*', 'x'), ('flag', 'cwp_*:n*', 'x'), ('flag', 'old', 'x')]
        register, faults, idle = cv.sort_out(self.script, {'cwp_list'}, {'cwp_list': 'gui/a.gui'}, rows)
        self.assertEqual((faults, idle), ([], [('flag', 'old', 'x')]))
        self.script.add_effects(cv.text_of(register), cv.REGISTER)
        self.assertEqual({k: v for k, v in self.script.open_names().items() if v}, {})

    def test_fault(self):
        faults = cv.sort_out(self.script, {'cwp_list'}, {'cwp_deleted': 'gui/a.gui'}, [('flag', 'cwp_other:no', 'x')])[1]
        self.assertIn(('unread', 'cwp_lonely', 'events/e.txt'), faults)
        self.assertIn(('blank', 'cwp_deleted', 'gui/a.gui'), faults)
        self.assertIn('cwp_one_b:no', [f[1] for f in faults])
        self.assertNotIn('cwp_list', [f[1] for f in faults])


if __name__ == '__main__':
    unittest.main()
