#!/usr/bin/env python3
"""Self-test of .claude/tools/make_budget_tab_override.py.

The vanilla file is not in the repository, so the fixture is synthetic: a small budget panel with the shape
of the 1.15.3 file (the tab row with three buttons, and three content flowcontainers inside
blockoverride "scrollarea_content"), built from the snippets recorded when the real file was read.

    python3 .claude/tools/tests/test_make_budget_tab_override.py
"""
import importlib.util
import os
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("tool", os.path.join(HERE, "..", "make_budget_tab_override.py"))
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


def tab(slot, name, text):
    return [
        '\t\t\t\tblockoverride "%s_button" { text = "%s" }' % (slot, text),
        '\t\t\t\tblockoverride "%s_button_tooltip" { tooltip = "%s" }' % (slot, text),
        '\t\t\t\tblockoverride "%s_button_click" { onclick = "[InformationPanel.SelectTab(\'%s\')]" }'
        % (slot, name),
        '\t\t\t\tblockoverride "%s_button_visibility" { visible = "[InformationPanel.IsTabSelected(\'%s\')]" }'
        % (slot, name),
        '\t\t\t\tblockoverride "%s_button_visibility_checked" '
        '{ visible = "[Not( InformationPanel.IsTabSelected(\'%s\') )]" }' % (slot, name),
        '\t\t\t\tblockoverride "%s_button_selected" { text = "%s" }' % (slot, text),
        '\t\t\t\tblockoverride "%s_button_name" { name = "tutorial_highlight_%s" }' % (slot, name),
    ]


def spread(lines):
    """The shape of the real file: every tab block on several lines, so the 'assets' visibility line stands alone
    twice, once in the third button and once in the content."""
    out = []
    for l in lines:
        if "third_button" in l and "{ " in l:
            head, body = l.split(" { ", 1)
            out += [head, "\t\t\t\t{", "\t\t\t\t\t" + body[:-2].rstrip(), "\t\t\t\t}"]
        else:
            out.append(l)
    return out


def content(name, header):
    return [
        '\t\t\tflowcontainer = {',
        '\t\t\t\tvisible = "[InformationPanel.IsTabSelected(\'%s\')]"' % name,
        '\t\t\t\tusing = default_content_fade',
        '\t\t\t\tdirection = vertical',
        '\t\t\t\tusing = default_list_position',
        '\t\t\t\tspacing = 10',
        '\t\t\t\tdefault_header = { blockoverride "text" { text = "%s" } }' % header,
        '\t\t\t\ttextbox = { text = "a brace } in a string, and a # too" }\t# a comment with a brace {',
        '\t\t\t}',
    ]


def fixture():
    lines = [
        '@panel_width = 540',
        'types budget {',
        '\ttype budget_panel = default_block_window {',
        '\t\tblockoverride "fixed_top" {',
        '\t\t\ttab_buttons = {',
    ]
    lines += tab("first", "default", "OVERVIEW") + tab("second", "states", "STATES")
    lines += tab("third", "assets", "ASSETS")
    lines += [
        '\t\t\t}',
        '\t\t}',
        '\t\tblockoverride "scrollarea_content" {',
    ]
    lines += content("default", "OVERVIEW") + content("states", "STATES")
    lines += content("assets", "[concept_gold_reserves]")
    lines += [
        '\t\t}',
        '\t}',
        '\ttype tax_exp_frame = widget {',
        '\t\tsize = { 530 40 }',
        '\t}',
        '}',
    ]
    return lines


class Case(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.vanilla = os.path.join(self.dir.name, "vanilla_budget_panel.gui")
        self.out = os.path.join(self.dir.name, "budget_panel.gui")
        self.write(self.vanilla, fixture())

    def tearDown(self):
        self.dir.cleanup()

    def write(self, path, lines, raw=None):
        with open(path, "wb") as f:
            f.write(raw if raw is not None else ("\n".join(lines) + "\n").encode("ascii"))

    def read(self, path):
        with open(path, "rb") as f:
            return f.read()

    def run_tool(self, *args):
        return tool.main([self.vanilla, "--out", self.out] + list(args))

    def test_generate_and_check(self):
        self.assertEqual(self.run_tool(), 0)
        data = self.read(self.out)
        self.assertFalse(data.startswith(b"\xef\xbb\xbf"))
        self.assertNotIn(b"\r", data)
        data.decode("ascii")
        lines = data.decode("ascii").split("\n")
        self.assertEqual(lines[0], tool.HEADER.format(version="1.15.3"))
        self.assertEqual(sum(1 for l in lines if l.strip() == tool.BEGIN), 2)
        self.assertEqual(sum(1 for l in lines if l.strip() == tool.END), 2)
        self.assertEqual(sum(1 for l in lines if "fourth_button" in l), 7)
        # the seven blocks follow the third tab's last block, inside tab_buttons
        i = lines.index('\t\t\t\tblockoverride "third_button_name" { name = "tutorial_highlight_assets" }')
        self.assertEqual(lines[i + 1], "\t\t\t\t" + tool.BEGIN)
        self.assertEqual(lines[i + 9], "\t\t\t\t" + tool.END)
        self.assertEqual(lines[i + 10], "\t\t\t}")
        # the tab type follows the closing brace of the assets container, inside scrollarea_content
        j = lines.index("\t\t\t" + tool.TAB_TYPE + " = {}")
        self.assertEqual(lines[j - 2], "\t\t\t}")
        self.assertEqual(lines[j - 1], "\t\t\t" + tool.BEGIN)
        self.assertEqual(lines[j + 1], "\t\t\t" + tool.END)
        self.assertEqual(lines[j + 2], "\t\t}")
        self.assertIn("IsTabSelected('assets')", lines[j - 9])
        # nothing removed or changed
        self.assertEqual(len(lines) - 1, len(fixture()) + 1 + 9 + 3)
        self.assertEqual(self.run_tool("--check"), 0)

    def test_check_finds_a_change_outside_the_blocks(self):
        self.assertEqual(self.run_tool(), 0)
        text = self.read(self.out).replace(b'text = "STATES"', b'text = "REGIONS"', 1)
        self.write(self.out, None, raw=text)
        self.assertEqual(self.run_tool("--check"), 1)

    def test_check_finds_a_vanilla_patch(self):
        self.assertEqual(self.run_tool(), 0)
        patched = fixture()
        patched.insert(3, "\t\t# added by a game patch")
        self.write(self.vanilla, patched)
        self.assertEqual(self.run_tool("--check"), 1)

    def test_check_finds_edited_blocks(self):
        self.assertEqual(self.run_tool(), 0)
        text = self.read(self.out).replace(b"cwp_fx_currency_tab = {}", b"cwp_fx_other_tab = {}")
        self.write(self.out, None, raw=text)
        self.assertEqual(self.run_tool("--check"), 1)

    def test_check_needs_two_blocks_and_the_header(self):
        self.assertEqual(self.run_tool(), 0)
        lines = self.read(self.out).decode("ascii").split("\n")[:-1]
        self.write(self.out, lines[1:])
        self.assertEqual(self.run_tool("--check"), 2)
        self.write(self.out, [l for l in lines if tool.TAB_TYPE not in l and "CWP-" not in l or "fourth" in l])
        self.assertEqual(self.run_tool("--check"), 2)

    def test_does_not_replace_without_force(self):
        self.assertEqual(self.run_tool(), 0)
        self.assertEqual(self.run_tool(), 2)
        self.assertEqual(self.run_tool("--force"), 0)

    def assert_refused(self, lines=None, raw=None):
        self.write(self.vanilla, lines, raw=raw)
        self.assertEqual(self.run_tool(), 2)
        self.assertFalse(os.path.exists(self.out))

    def test_missing_third_button(self):
        self.assert_refused([l for l in fixture() if "third_button" not in l])

    def test_duplicate_third_button(self):
        lines = fixture()
        i = lines.index('\t\t\t\tblockoverride "third_button" { text = "ASSETS" }')
        lines.insert(i, lines[i])
        self.assert_refused(lines)

    def test_third_button_selects_another_tab(self):
        self.assert_refused([l.replace("SelectTab('assets')", "SelectTab('gold')") for l in fixture()])

    def test_stray_line_between_third_blocks(self):
        lines = fixture()
        i = lines.index('\t\t\t\tblockoverride "third_button_name" { name = "tutorial_highlight_assets" }')
        lines.insert(i, '\t\t\t\tblockoverride "some_other_block" { visible = no }')
        self.assert_refused(lines)

    def test_fourth_slot_taken(self):
        lines = fixture()
        i = lines.index('\t\t\t\tblockoverride "third_button_name" { name = "tutorial_highlight_assets" }')
        lines.insert(i + 1, '\t\t\t\tblockoverride "fourth_button" { text = "NEW" }')
        self.assert_refused(lines)

    def test_missing_assets_container(self):
        self.assert_refused([l for l in fixture() if "IsTabSelected('assets')]\"" not in l or "button" in l])

    def test_duplicate_assets_container(self):
        lines = fixture()
        i = lines.index('\t\t}', lines.index('\t\tblockoverride "scrollarea_content" {'))
        self.assert_refused(lines[:i] + content("assets", "AGAIN") + lines[i:])

    def test_assets_container_outside_scrollarea(self):
        self.assert_refused([l.replace('"scrollarea_content"', '"other_content"') for l in fixture()])

    def test_assets_line_not_in_a_flowcontainer(self):
        lines = fixture()
        i = lines.index("\t\t\t\tvisible = \"[InformationPanel.IsTabSelected('assets')]\"")
        lines[i - 1] = "\t\t\tscrollarea = {"
        self.assert_refused(lines)

    def test_button_visibility_on_its_own_line(self):
        self.write(self.vanilla, spread(fixture()))
        self.assertEqual(self.run_tool(), 0)
        self.assertEqual(self.run_tool("--check"), 0)

    def test_multi_line_third_blocks(self):
        lines = []
        for l in fixture():
            if 'blockoverride "third_button_name"' in l:
                lines += ['\t\t\t\tblockoverride "third_button_name"', '\t\t\t\t{',
                          '\t\t\t\t\tname = "tutorial_highlight_assets"', '\t\t\t\t}']
            else:
                lines.append(l)
        self.write(self.vanilla, lines)
        self.assertEqual(self.run_tool(), 0)
        out = self.read(self.out).decode("ascii").split("\n")
        i = out.index('\t\t\t\t\tname = "tutorial_highlight_assets"')
        self.assertEqual(out[i + 1:i + 3], ["\t\t\t\t}", "\t\t\t\t" + tool.BEGIN])
        self.assertEqual(self.run_tool("--check"), 0)

    def test_encoding_is_not_guessed(self):
        plain = ("\n".join(fixture()) + "\n").encode("ascii")
        self.assert_refused(raw=b"\xef\xbb\xbf" + plain)
        self.assert_refused(raw=plain.replace(b"\n", b"\r\n"))
        self.assert_refused(raw=plain.replace(b"OVERVIEW", b"\xc3\x9cBERSICHT", 1))

    def test_missing_final_line_end_is_accepted(self):
        plain = ("\n".join(fixture()) + "\n").encode("ascii")
        self.write(self.vanilla, None, raw=plain[:-1])
        self.assertEqual(self.run_tool(), 0)
        self.assertTrue(self.read(self.out).endswith(b"}\n"))
        self.assertEqual(self.run_tool("--check"), 0)

    def test_input_is_already_an_overwrite(self):
        self.assertEqual(self.run_tool(), 0)
        os.replace(self.out, self.vanilla)
        self.assertEqual(self.run_tool(), 2)


if __name__ == "__main__":
    unittest.main()
