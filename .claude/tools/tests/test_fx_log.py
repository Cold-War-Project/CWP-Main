#!/usr/bin/env python3
"""Self-test of tools/econ_bench/fx_log.py.

No game log exists in the repository, so the fixture is synthetic: fixtures/fx_log_synthetic.log, ten January
counts of twelve invented authorities and two locked subjects, with every line type (C, A, L, W with and
without a key currency, X, M, E) and every event code. Its numbers mean nothing; the test is that the parser
reads every line type and prints every section to the end, and that the fixture still has the fields the
mod's debug_log strings write.

    python3 .claude/tools/tests/test_fx_log.py
"""
import contextlib
import importlib.util
import io
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..")
FIXTURE = os.path.join(HERE, "fixtures", "fx_log_synthetic.log")
spec = importlib.util.spec_from_file_location("fx_log", os.path.join(REPO, "tools", "econ_bench", "fx_log.py"))
fx_log = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fx_log)


def run(paths):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = fx_log.main(paths)
    return code, out.getvalue()


class FxLog(unittest.TestCase):
    def test_runs_to_the_end(self):
        code, text = run([FIXTURE])
        self.assertEqual(code, 0)
        for head in ("---- stage 2b (spec 9.2) ----", "---- stage 2c (spec 9.2c) ----",
                     "---- stage 3 (spec 9.3) ----", "events logged:"):
            self.assertIn(head, text)
        for line in ("2  target of price stability", "13 ", "6  AI: monetary financing", "7  states in default",
                     "6  the credit boom term", "7  the scarce reserves term"):
            self.assertIn(line, text)

    def test_every_event_code_is_named(self):
        code, text = run([FIXTURE])
        tail = text[text.index("events logged:"):]
        self.assertNotIn("code ", tail)
        for name in fx_log.EVENTS.values():
            self.assertIn(name, tail)

    def test_every_line_type_is_read(self):
        rows = fx_log.parse([FIXTURE])
        self.assertEqual(sorted(rows), ["A", "C", "E", "L", "M", "W", "X"])

    def test_two_runs(self):
        code, text = run([FIXTURE, FIXTURE])
        self.assertEqual(code, 0)

    def test_no_lines(self):
        code, text = run([os.path.abspath(__file__)])
        self.assertEqual(code, 1)

    def test_fixture_has_the_fields_the_mod_writes(self):
        path = os.path.join(REPO, "common", "scripted_effects", "cwp_fx_dynamics_effects.txt")
        with open(path, encoding="utf-8-sig") as f:
            script = f.read()
        written = {}
        for m in re.finditer(r'debug_log = "CWPFX;(\w);([^"]*)"', script):
            keys = tuple(part.split("=")[0] for part in m.group(2).split(";"))
            written.setdefault(m.group(1), set()).add(keys)
        self.assertEqual(sorted(written), ["A", "C", "E", "L", "M", "W", "X"])
        seen = {}
        with open(FIXTURE, encoding="utf-8") as f:
            for line in f:
                at = line.find("CWPFX;")
                if at >= 0:
                    parts = line[at:].strip().split(";")
                    seen.setdefault(parts[1], set()).add(tuple(p.split("=")[0] for p in parts[2:]))
        self.assertEqual(seen, written)


if __name__ == "__main__":
    unittest.main()
