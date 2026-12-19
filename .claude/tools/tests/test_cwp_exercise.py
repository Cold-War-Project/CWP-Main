#!/usr/bin/env python3
"""Self-test of .claude/tools/forge/cwp-exercise (the exercise harness: plan, attribute).

Builds a tiny synthetic mod tree in a temporary git repo (a base commit and a member commit), plans it, then feeds
the attribution an error window in the format error.log uses. No game, no Forge.

    python3 .claude/tools/tests/test_cwp_exercise.py
"""
import argparse
import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
_loader = importlib.machinery.SourceFileLoader("cwp_exercise", str(HERE.parent / "forge" / "cwp-exercise"))
_spec = importlib.util.spec_from_loader("cwp_exercise", _loader)
X = importlib.util.module_from_spec(_spec)
_loader.exec_module(X)

BASE_EVENTS = """namespace = cwp_t
cwp_t.1 = {
\ttype = country_event
\timmediate = { save_scope_as = cwp_t_me }
\toption = { name = a  scope:cwp_t_me = { add_treasury = 1 } }
}
"""
# Member: changes cwp_t.1, adds cwp_t.2 (reads a scope only cwp_t.1's effect saves) and cwp_t.3 (reads an unsaved one)
MEMBER_EVENTS = """namespace = cwp_t
# a comment with { braces } and "quotes"
cwp_t.1 = {
\ttype = country_event
\timmediate = { save_scope_as = cwp_t_me  cwp_t_save_other = yes }
\toption = {
\t\tname = a
\t\tscope:cwp_t_me = { add_treasury = 2 }
\t\ttrigger_event = { id = cwp_t.2 days = 1 }
\t}
}
cwp_t.2 = {
\ttype = country_event
\toption = { name = a  scope:cwp_t_other = { c:FRA = { add_treasury = 1 } } }
}
cwp_t.3 = {
\ttype = country_event
\toption = { name = a  scope:cwp_t_nowhere = { add_treasury = 1 } }
}
"""
EFFECTS = """cwp_t_save_other = {
\tc:GBR = { save_scope_as = cwp_t_other }
}
REPLACE:cwp_t_changed_effect = {
\tadd_treasury = 3
}
"""
BASE_EFFECTS = """cwp_t_save_other = {
\tc:GBR = { save_scope_as = cwp_t_other }
}
REPLACE:cwp_t_changed_effect = {
\tadd_treasury = 1
}
"""
JE = """je_cwp_t = {
\ton_monthly_pulse = { effect = { cwp_t_changed_effect = yes  scope:journal_entry = { } } }
}
"""
STATES = "STATES = { s:STATE_A = { create_state = { country = c:USA } } s:STATE_B = { create_state = { country = c:FRA } } }\n"


def sh(cwd, *args):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


def write(root, rel, text):
    p = Path(root) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


class ExerciseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        t = cls.root = Path(cls.tmp.name) / "tree"
        t.mkdir()
        sh(t, "git", "init", "-q", "-b", "main")
        write(t, "events/cwp_t.txt", BASE_EVENTS)
        write(t, "common/scripted_effects/cwp_t.txt", BASE_EFFECTS)
        write(t, "common/journal_entries/cwp_t.txt", JE)
        write(t, "common/history/states/00_states.txt", STATES)
        sh(t, "git", "add", "-A")
        sh(t, "git", "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "base")
        sh(t, "git", "branch", "basebr")
        write(t, "events/cwp_t.txt", MEMBER_EVENTS)
        write(t, "common/scripted_effects/cwp_t.txt", EFFECTS)
        sh(t, "git", "add", "-A")
        sh(t, "git", "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "member")
        cls.out = Path(cls.tmp.name) / "out"
        with contextlib.redirect_stdout(io.StringIO()):
            X.main(["plan", "--tree", str(t), "--out", str(cls.out), "--base", "basebr", "--item", "feat=HEAD"])
        cls.plan = json.loads((cls.out / "exercise-plan.json").read_text())

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_parse_blocks_lines(self):
        b = {k: (s, e) for k, s, e, _ in X.parse_blocks(MEMBER_EVENTS)}
        self.assertEqual(b["cwp_t.1"], (3, 11))
        self.assertEqual(b["cwp_t.2"], (12, 15))
        self.assertNotIn("namespace", [k for k in b if k == "namespace" and b[k][0] > 1])

    def test_changed_keys(self):
        ch = set(self.plan["members"][0]["changed"])
        self.assertEqual(ch, {"events:cwp_t.1", "events:cwp_t.2", "events:cwp_t.3",
                              "scripted_effects:cwp_t_changed_effect"})   # REPLACE: prefix dropped; unchanged effect not listed

    def test_routes(self):
        T = self.plan["targets"]
        self.assertEqual(T["events:cwp_t.1"]["how"], "direct")
        # cwp_t.2 reads cwp_t_other, which cwp_t.1 saves through its effect: fired through cwp_t.1
        self.assertEqual((T["events:cwp_t.2"]["how"], T["events:cwp_t.2"]["fire"]), ("via", "events:cwp_t.1"))
        # cwp_t.3 reads a scope nobody saves: fired bare, flagged
        self.assertEqual(T["events:cwp_t.3"]["how"], "direct")
        self.assertEqual(T["events:cwp_t.3"]["needs_context"], ["cwp_t_nowhere"])
        # the changed effect runs from the JE's pulse (the JE gets scope:journal_entry from the engine)
        self.assertEqual(T["scripted_effects:cwp_t_changed_effect"]["fire"], "journal_entries:je_cwp_t")

    def test_tags_and_commands(self):
        cmds = (self.out / "exercise-commands.txt").read_text().splitlines()
        self.assertIn("add_journal_entry je_cwp_t", cmds)
        self.assertIn("event cwp_t.1", cmds)
        self.assertNotIn("event cwp_t.2", cmds)   # reached through cwp_t.1, not fired itself
        self.assertEqual(cmds[0], "tag USA")       # defaults first; RUS owns no state here, so it is dropped
        self.assertIn("tag FRA", cmds)             # cwp_t.2 names c:FRA, which owns a state at start; via cwp_t.1

    def test_attribution(self):
        d = Path(self.tmp.name) / "attr"
        d.mkdir(exist_ok=True)
        (d / "exercise-plan.json").write_text(json.dumps(self.plan))
        sent = [dict(c, rc=0) for c in self.plan["commands"]]
        (d / "exercise-sent.json").write_text(json.dumps({"date": "1952.3.1", "sent": sent}))
        err = ("[10:00:01][jomini_script_system.cpp:247]: Script system error!\n  Error: Undefined event target 'cwp_t_nowhere'\n"
               "  Script location: events/cwp_t.txt:18\n"
               "[10:00:02][jomini_script_system.cpp:247]: Script system error!\n  Error: wrong scope\n"
               "  Script location: common/scripted_effects/cwp_t.txt:5\n"
               "[10:00:03][jomini_script_system.cpp:247]: Script system error!\n  Error: seen before\n"
               "  Script location: events/cwp_t.txt:8\n"
               "[10:00:04][x.cpp:1]: something in a file no member touched\n  Script location: events/other.txt:3\n")
        (d / "errors_exercise.txt").write_text(err)
        (d / "errors_exercise_baseline.txt").write_text(
            "[09:00:00][jomini_script_system.cpp:247]: Script system error!\n  Error: seen before\n"
            "  Script location: events/cwp_t.txt:8\n")
        with contextlib.redirect_stdout(io.StringIO()):
            X.cmd_attribute(argparse.Namespace(dir=str(d)))
        j = json.loads((d / "exercised.json").read_text())
        self.assertEqual(set(j["errors"]), {"events:cwp_t.3", "scripted_effects:cwp_t_changed_effect"})
        self.assertEqual(j["possible_harness_artefact"], ["events:cwp_t.3"])
        self.assertIn("events:cwp_t.1@USA@1952", j["ok"])
        self.assertNotIn("events:cwp_t.3@USA@1952", j["ok"])
        self.assertEqual(j["other_errors"].get("baseline (also in the no-command window)"), 1)
        self.assertEqual(j["other_errors"].get("baseline/other (no tested member's file)"), 1)
        rep = (d / "exercise-report.md").read_text()
        self.assertIn("possible harness artefact", rep)

    def test_brace_move_is_a_change(self):
        a = X.parse_blocks("k = {\n\tif = { limit = { a = yes } } b = yes\n}\n")[0][3]
        b = X.parse_blocks("k = {\n\tif = { limit = { a = yes } b = yes }\n}\n")[0][3]
        c = X.parse_blocks('k = {\n\tname = "y"  # comment\n\tif = { limit = { a = yes } } b = yes\n}\n')[0][3]
        self.assertNotEqual(a, b)
        self.assertNotEqual(a, c)
        self.assertEqual(a, X.parse_blocks("k = { # moved\n  if = { limit = { a = yes } }\n b = yes }")[0][3])

    def attribute(self, name, window, immediate="", baseline="", verified=True):
        d = Path(self.tmp.name) / name
        d.mkdir(exist_ok=True)
        (d / "exercise-plan.json").write_text(json.dumps(self.plan))
        sent = [dict(c, rc=0) for c in self.plan["commands"]]
        (d / "exercise-sent.json").write_text(json.dumps({"date": "1952.3.1", "sent": sent, "verified": verified,
                                                          "problems": [] if verified else ["test"]}))
        (d / "errors_exercise.txt").write_text(window)
        (d / "errors_exercise_immediate.txt").write_text(immediate)
        (d / "errors_exercise_baseline.txt").write_text(baseline)
        with contextlib.redirect_stdout(io.StringIO()):
            X.cmd_attribute(argparse.Namespace(dir=str(d)))
        return json.loads((d / "exercised.json").read_text())

    def test_immediate_not_counted_twice(self):
        imm = "[10:00:00][x.cpp:1]: Script system error!\n  Error: e\n  Script location: events/cwp_t.txt:18\n"
        j = self.attribute("dup", imm + "[10:00:05][x.cpp:1]: later\n  Script location: events/cwp_t.txt:17\n", imm)
        self.assertEqual(len(j["errors"]["events:cwp_t.3"]), 2)

    def test_parent_error_not_blamed_on_child(self):
        # an error inside cwp_t.1 (fired as itself and as cwp_t.2's parent) is cwp_t.1's, not cwp_t.2's
        j = self.attribute("par", "[10:00:00][x.cpp:1]: e\n  Script location: events/cwp_t.txt:8\n")
        self.assertEqual(list(j["errors"]), ["events:cwp_t.1"])
        self.assertIn("events:cwp_t.2", j["fired_via"])
        self.assertNotIn("events:cwp_t.2", " ".join(j["fired"]))

    def test_unverified_counts_nothing_clean(self):
        j = self.attribute("unv", "", verified=False)
        self.assertEqual((j["ok"], j["fired"]), ([], []))
        self.assertTrue(j["fired_unverified"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
