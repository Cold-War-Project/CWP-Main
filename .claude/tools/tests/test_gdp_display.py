#!/usr/bin/env python3
"""Self-test of tools/gdp_display/make.py on a small made-up game and mod.

    python3 .claude/tools/tests/test_gdp_display.py
"""
import contextlib
import importlib.util
import io
import os
import re
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = importlib.util.spec_from_file_location(
    'gdp_display', os.path.join(HERE, '..', '..', '..', 'tools', 'gdp_display', 'make.py'))
make = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(make)

VANILLA_LOC = (
    '\ufeffl_english:\n'
    ' GDP_TOOLTIP: "@money![Country.GetGDP|Dv] and [Country.GetGDPPerCapita|2*v], [Country.GetGDPRanking]"\n'
    ' GDP_TOOLTIP_PAST_YEAR_CHANGE: "[Country.GetGDPChangeOverPastYear|=+D]"\n'
    ' TREASURY: "@money![Country.GetGoldReserves|D]"\n'
    ' SHARE: "[GetPlayer.MakeScope.ScriptValue(\'state_gdp_global_share\')|v%2]"\n'
    ' TRIGGER_GDP_OWNED_BY: "is $COMPARATOR$ $NUM|Dv$"\n'
    ' TRIGGER_GLOBAL_AVERAGE_GDP_PER_CAPITA_EQUAL: "is @money!$TARGET_VALUE|2v$ ($CURRENT_VALUE|2v$)"\n'
    + ''.join(' %s: "%s"\n' % (key, ' '.join('$%s|D$' % name.rstrip('?') for name in params.split()))
              for key, params in make.ENGINE.items())
    + ''.join(' %s: "x %s"\n' % (key, old) for key, (old, _) in make.VANILLA_LITERALS.items())
    + ''.join(' %s: "[JournalEntry.GetTotalGoalValue|D]"\n' % key for key in make.JE_BAR_KEYS))


def evaluate(text, values):
    """Work a scaled text out the way the game should: K, M, B with two decimals, T by hand."""
    def number(expr):
        expr = expr.strip()
        if expr in values:
            return values[expr]
        literal = re.fullmatch(r"'\(CFixedPoint\)([\d.]+)'", expr)
        if literal:
            return float(literal.group(1))
        name, rest = expr.split('(', 1)
        args, depth, start = [], 0, 0
        rest = rest[:-1]
        for i, char in enumerate(rest + ','):
            depth += (char == '(') - (char == ')')
            if char == ',' and depth == 0:
                args.append(number(rest[start:i]))
                start = i + 1
        return {'Select_CFixedPoint': lambda c, a, b: a if c else b,
                'GreaterThanOrEqualTo_CFixedPoint': lambda a, b: a >= b,
                'Abs_CFixedPoint': abs,
                'Divide_CFixedPoint': lambda a, b: a / b,
                'Multiply_CFixedPoint': lambda a, b: a * b}[name](*args)

    def one(match):
        body, fmt = make.split_format(match.group(1))
        if body.startswith('AddTextIf('):
            return 'T' if number(body[len('AddTextIf('):-len(",'T')")]) else ''
        value = number(body)
        if '*' not in fmt:
            return format(value, ',.0f')
        for size, letter in ((1e9, 'B'), (1e6, 'M'), (1e3, 'K')):
            if abs(value) >= size:
                return '%.2f%s' % (value / size, letter)
        return '%.2f' % value
    return make.CALL.sub(one, text)


class GdpDisplay(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.game, self.mod = os.path.join(folder.name, 'game'), os.path.join(folder.name, 'mod')
        self.write(self.game, 'localization/english/a_l_english.yml', VANILLA_LOC)
        self.write(self.game, 'gui/topbar.gui', 'text = "[Country.GetGDP|1*]"\ntext = "[Country.GetGoldReserves|D]"\n')
        self.write(self.game, 'gui/other.gui', 'text = "[Country.GetGDPRanking]"\n')

    def write(self, root, rel, text):
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8', newline='') as handle:
            handle.write(text)

    def run_tool(self, *flags):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as problem:
            code = make.main([self.game, '--mod', self.mod, *flags])
        self.problem = problem.getvalue()
        return code

    def test_numbers(self):
        for value, shown in ((1.34e9, '1.34T'), (62e9, '62.00T'), (9.1234e8, '912.34B'), (5e6, '5.00B'), (12000, '12.00M')):
            self.assertEqual(evaluate(make.scaled('X', 'Dv'), {'X': value}), shown)
        self.assertEqual(evaluate(make.scaled('X', '=+D', signed=True), {'X': -2e9}), '-2.00T')
        self.assertEqual(evaluate(make.scaled('X', '2*v', per_head=True), {'X': 9.2}), '9,200')

    def test_formats_keep_color_and_sign(self):
        self.assertIn('|2*v][AddTextIf', make.scaled('X', 'vk0'))
        self.assertIn("'T')|b]", make.scaled('X', 'Db'))
        self.assertIn('|=+2*]', make.scaled('X', '=+D'))

    def test_writes_once_and_checks(self):
        self.assertEqual(self.run_tool('--check'), 1)
        self.assertFalse(os.path.exists(self.mod))
        self.assertEqual(self.run_tool(), 0)
        self.assertEqual(self.run_tool('--check'), 0)
        topbar = make.read(os.path.join(self.mod, 'gui/topbar.gui'))
        self.assertTrue(topbar.startswith(make.BOM + make.GUI_HEADER))
        self.assertIn('"[Country.GetGoldReserves|D]"', topbar)
        self.assertFalse(os.path.exists(os.path.join(self.mod, 'gui/other.gui')))
        calls = make.read(os.path.join(self.mod, make.OUT_LOC))
        self.assertIn('GDP_TOOLTIP:', calls)
        self.assertIn('[Country.GetGDPRanking]', calls)
        self.assertNotIn('TREASURY', calls)
        self.assertNotIn('SHARE', calls)
        engine = make.read(os.path.join(self.mod, make.OUT_ENGINE))
        self.assertIn("'(CFixedPoint)$NUM|q$'", engine)
        self.assertIn("[Multiply_CFixedPoint('(CFixedPoint)$TARGET_VALUE|q$','(CFixedPoint)1000')|0v]", engine)

    def test_changes_the_mods_own_copy_in_place(self):
        self.write(self.mod, 'gui/topbar.gui', make.BOM + '# other change\r\ntext = "[Country.GetGDP|1*]"\r\n')
        self.write(self.mod, 'localization/english/m_l_english.yml',
                   '\ufeffl_english:\n GDP_TOOLTIP: "ours [Country.GetGDP|D]" # note\n'
                   ' je_cwp_bureaucratic_authoritarianism_state_tt: "GDP of @money!5M or more"\n')
        self.assertEqual(self.run_tool(), 0)
        topbar = make.read(os.path.join(self.mod, 'gui/topbar.gui'))
        self.assertTrue(topbar.startswith(make.BOM + '# other change\r\n'))
        self.assertIn('Select_CFixedPoint', topbar)
        own = make.read(os.path.join(self.mod, 'localization/english/m_l_english.yml'))
        self.assertRegex(own, r'GDP_TOOLTIP: "ours \[Select_.*" # note\n')
        self.assertIn('GDP of @money!5B or more', own)
        self.assertNotIn(' GDP_TOOLTIP:', make.read(os.path.join(self.mod, make.OUT_LOC)))
        self.assertEqual(self.run_tool('--check'), 0)

    def test_keeps_a_marked_block_in_our_overwrite(self):
        self.assertEqual(self.run_tool(), 0)
        path = os.path.join(self.mod, 'gui/topbar.gui')
        text = make.read(path) + '# CWP-BEGIN money sign\n# CWP-END\n'
        self.write(self.mod, 'gui/topbar.gui', text)
        self.assertEqual(self.run_tool(), 0)
        self.assertEqual(make.read(path), text)

    def test_refuses_to_guess(self):
        for text in ('GDP over 7M', "[GetPlayer.MakeScope.ScriptValue('cwp_new_gdp')|D]", '[Country.GetNewGDP|D]',
                     '[Country.GetGDP]', '[GetTrendValue(Country.GetGDPTrend)|K]',
                     "[Divide_CFixedPoint(Country.GetGDP,'(CFixedPoint)1000000')|D]",
                     "[GetPlayer.MakeScope.ScriptValue('cwp_GDP_x')|K]"):
            self.write(self.mod, 'localization/english/m_l_english.yml', '\ufeffl_english:\n cwp_new: "%s"\n' % text)
            self.assertEqual(self.run_tool(), 2, text)
            self.assertIn('cwp_new', self.problem)
            self.assertFalse(os.path.exists(os.path.join(self.mod, 'gui')))


if __name__ == '__main__':
    unittest.main()
