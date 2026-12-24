#!/usr/bin/env python3
"""Generate and check the mod's same-name overwrite of the vanilla budget panel.

The Currency tab (gui/cwp_fx_currency_tab.gui) needs a fourth tab in the vanilla budget panel, and a tab
can only be added by overwriting the whole vanilla file gui/budget_panel.gui. The mod does not keep a
hand-edited copy. This tool writes the overwrite from the vanilla file of the installed game by inserting
two marked blocks and a header line, and proves afterwards that nothing else differs.

    # write gui/budget_panel.gui from the vanilla file
    python3 .claude/tools/make_budget_tab_override.py "<game>/gui/budget_panel.gui"

    # after every game patch: does the mod's overwrite still equal vanilla outside the marked blocks?
    python3 .claude/tools/make_budget_tab_override.py --check "<game>/gui/budget_panel.gui"

What is inserted (docs/agents/areas/currency.md):
  1. in the tab row, after the blocks of the third tab button: the seven "fourth_button" blockoverrides;
  2. inside blockoverride "scrollarea_content", after the flowcontainer of the 'assets' tab: one line that
     instantiates the mod's tab type, cwp_fx_currency_tab = {}.
Besides, every "@money!" becomes the stored sign of the player's currency (docs/agents/areas/money-signs.md);
--check turns that back before it compares.
Each insertion sits between "# CWP-BEGIN currency tab" and "# CWP-END". The first line of the output is the
header comment that the mod's same-name-overwrite rule asks for.

The vanilla file is ASCII without BOM and with LF line ends; the output keeps that. The tool does not guess:
if the file is not plain ASCII with LF, or an anchor is not found exactly once, it stops with exit code 2 and
writes nothing. --check exits 1 when the stripped overwrite differs from vanilla, and prints the diff.

Standard library only. Self-test: python3 .claude/tools/tests/test_make_budget_tab_override.py
"""
import argparse
import difflib
import os
import re
import sys

MONEY = "@money!"
SIGN = "[GetPlayer.MakeScope.Var('cwp_money_sign').GetFlagName]"    # docs/agents/areas/money-signs.md
BEGIN = "# CWP-BEGIN currency tab"
END = "# CWP-END"
HEADER = ("# Cold War Project: same-name overwrite of the vanilla {version} file. "
          "Only changes: the Currency tab (two marked blocks) and the country's money sign.")
HEADER_RE = re.compile(r"^# Cold War Project: same-name overwrite of the vanilla (\S+) file\. "
                       r"Only changes: the Currency tab \(two marked blocks\) and the country's money sign\.$")
TAB = "cwp_currency"
TAB_TYPE = "cwp_fx_currency_tab"
THIRD_RE = re.compile(r'^\s*blockoverride\s+"(third_button(?:_[a-z_]+)?)"')
ASSETS_VISIBLE = "visible = \"[InformationPanel.IsTabSelected('assets')]\""
SCROLLAREA = 'blockoverride "scrollarea_content"'

FOURTH_BUTTON = [
    'blockoverride "fourth_button" { text = "cwp_fx_tab_name" }',
    'blockoverride "fourth_button_tooltip" { tooltip = "cwp_fx_tab_name" }',
    'blockoverride "fourth_button_click" { onclick = "[InformationPanel.SelectTab(\'%s\')]" }' % TAB,
    'blockoverride "fourth_button_visibility" { visible = "[InformationPanel.IsTabSelected(\'%s\')]" }' % TAB,
    'blockoverride "fourth_button_visibility_checked" '
    '{ visible = "[Not( InformationPanel.IsTabSelected(\'%s\') )]" }' % TAB,
    'blockoverride "fourth_button_selected" { text = "cwp_fx_tab_name" }',
    'blockoverride "fourth_button_name" { name = "cwp_fx_tab_button" }',
]


class OverrideError(Exception):
    """An input that the tool refuses to guess about."""


def default_out():
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(root, "gui", "budget_panel.gui")


def read_plain(path, what):
    """Read a file that must be ASCII, without BOM, with LF line ends. Returns its lines without '\\n'."""
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError as e:
        raise OverrideError("%s: cannot read %s: %s" % (what, path, e))
    if data.startswith(b"\xef\xbb\xbf"):
        raise OverrideError("%s: %s starts with a UTF-8 BOM; the vanilla file has none" % (what, path))
    if b"\r" in data:
        raise OverrideError("%s: %s has CR line ends; the vanilla file uses LF" % (what, path))
    try:
        text = data.decode("ascii")
    except UnicodeDecodeError as e:
        raise OverrideError("%s: %s is not plain ASCII (byte %d); the vanilla file is" % (what, path, e.start))
    if text.endswith("\n"):    # a missing final line end is accepted; the overwrite is always written with one
        text = text[:-1]
    return text.split("\n")


def brace_delta(line):
    """Net change of brace depth on one line, ignoring quoted strings and # comments."""
    depth = 0
    quoted = False
    for ch in line:
        if ch == '"':
            quoted = not quoted
        elif quoted:
            continue
        elif ch == "#":
            break
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
    return depth


def block_end(lines, start):
    """Index of the line on which the block opened on line `start` closes."""
    depth = 0
    opened = False
    for i in range(start, len(lines)):
        d = brace_delta(lines[i])
        if "{" in lines[i]:
            opened = True
        depth += d
        if opened and depth <= 0:
            if depth < 0:
                raise OverrideError("line %d: the block opened on line %d closes more braces than it opens"
                                    % (i + 1, start + 1))
            return i
    raise OverrideError("line %d: the block opened here never closes" % (start + 1))


def indent_of(line):
    return line[:len(line) - len(line.lstrip())]


def find_tab_row_anchor(lines):
    """Line index after which the fourth_button blocks go: the end of the last third_button block."""
    found = {}
    for i, line in enumerate(lines):
        m = THIRD_RE.match(line)
        if m:
            if m.group(1) in found:
                raise OverrideError('anchor 1: blockoverride "%s" occurs more than once (lines %d and %d)'
                                    % (m.group(1), found[m.group(1)] + 1, i + 1))
            found[m.group(1)] = i
    if "third_button" not in found:
        raise OverrideError('anchor 1: blockoverride "third_button" not found; the tab row has changed')
    click = found.get("third_button_click")
    if click is None or "SelectTab('assets')" not in "\n".join(lines[click:block_end(lines, click) + 1]):
        raise OverrideError('anchor 1: blockoverride "third_button_click" does not select the tab \'assets\'')
    last = max(found.values())
    end = block_end(lines, last)
    # The third tab's blocks must stand together: only blank lines and comments may sit between them.
    owned = set()
    for start in found.values():
        owned.update(range(start, block_end(lines, start) + 1))
    for i in range(min(found.values()), end + 1):
        s = lines[i].strip()
        if i not in owned and s and not s.startswith("#"):
            raise OverrideError("anchor 1: line %d sits between the third tab's blocks and is not one of them"
                                % (i + 1))
    return end, indent_of(lines[last])


def find_content_anchor(lines):
    """Line index after which the tab type goes: the closing line of the 'assets' flowcontainer."""
    # The third tab button carries the same line (blockoverride "third_button_visibility"), so only a hit that
    # opens a flowcontainer counts.
    hits = []
    for i, line in enumerate(lines):
        if line.strip() != ASSETS_VISIBLE:
            continue
        opener = i - 1
        while opener >= 0 and not lines[opener].strip():
            opener -= 1
        if opener >= 0 and lines[opener].strip() == "flowcontainer = {":
            hits.append(opener)
    if len(hits) != 1:
        raise OverrideError("anchor 2: a flowcontainer that starts with the line %s occurs %d times, expected "
                            "exactly once" % (ASSETS_VISIBLE, len(hits)))
    opener = hits[0]
    end = block_end(lines, opener)
    enclosing = []
    for i, line in enumerate(lines[:opener]):
        if SCROLLAREA in line and not line.strip().startswith("#"):
            if block_end(lines, i) > end:
                enclosing.append(i)
    if len(enclosing) != 1:
        raise OverrideError("anchor 2: the 'assets' flowcontainer lies inside %d %s blocks, expected exactly one"
                            % (len(enclosing), SCROLLAREA))
    return end, indent_of(lines[opener])


def build(vanilla_lines, version):
    """The lines of the overwrite."""
    for i, line in enumerate(vanilla_lines):
        if "fourth_button" in line:
            raise OverrideError("line %d: the vanilla file already uses the fourth tab slot" % (i + 1))
        if BEGIN in line or END in line or TAB_TYPE in line or TAB in line:
            raise OverrideError("line %d: the input already carries the mod's blocks; give the vanilla file"
                                % (i + 1))
    if vanilla_lines and HEADER_RE.match(vanilla_lines[0]):
        raise OverrideError("line 1: the input is the mod's overwrite, not the vanilla file")
    tab_end, tab_indent = find_tab_row_anchor(vanilla_lines)
    content_end, content_indent = find_content_anchor(vanilla_lines)
    if not tab_end < content_end:
        raise OverrideError("the tab row (line %d) does not come before the 'assets' content (line %d)"
                            % (tab_end + 1, content_end + 1))
    out = [HEADER.format(version=version)]
    for i, line in enumerate(vanilla_lines):
        out.append(line.replace(MONEY, SIGN))
        if i == tab_end:
            out.append(tab_indent + BEGIN)
            out.extend(tab_indent + b for b in FOURTH_BUTTON)
            out.append(tab_indent + END)
        if i == content_end:
            out.append(content_indent + BEGIN)
            out.append(content_indent + TAB_TYPE + " = {}")
            out.append(content_indent + END)
    return out


def strip(override_lines):
    """The overwrite without its header line and its marked blocks."""
    if not override_lines or not HEADER_RE.match(override_lines[0]):
        raise OverrideError("the overwrite does not start with the header line of the same-name-overwrite rule")
    out = []
    blocks = 0
    inside = False
    for i, line in enumerate(override_lines[1:], 2):
        s = line.strip()
        if s == BEGIN:
            if inside:
                raise OverrideError("line %d: %s inside a marked block" % (i, BEGIN))
            inside = True
            blocks += 1
        elif s == END:
            if not inside:
                raise OverrideError("line %d: %s without %s" % (i, END, BEGIN))
            inside = False
        elif not inside:
            out.append(line.replace(SIGN, MONEY))
    if inside:
        raise OverrideError("the last marked block is not closed with %s" % END)
    if blocks != 2:
        raise OverrideError("the overwrite has %d marked blocks, expected exactly 2" % blocks)
    return out


def write_plain(path, lines):
    data = ("\n".join(lines) + "\n").encode("ascii")
    with open(path, "wb") as f:
        f.write(data)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("vanilla", help="path of the vanilla gui/budget_panel.gui")
    ap.add_argument("--out", default=default_out(), help="the mod's overwrite (default: gui/budget_panel.gui)")
    ap.add_argument("--check", action="store_true",
                    help="strip the marked blocks from the overwrite and diff it against vanilla")
    ap.add_argument("--game-version", default="1.15.3", help="version named in the header line")
    ap.add_argument("--force", action="store_true", help="replace an existing overwrite")
    args = ap.parse_args(argv)
    try:
        vanilla = read_plain(args.vanilla, "vanilla file")
        if args.check:
            override = read_plain(args.out, "overwrite")
            stripped = strip(override)
            diff = list(difflib.unified_diff(vanilla, stripped, "vanilla", "overwrite without the marked blocks",
                                             lineterm=""))
            if diff:
                print("\n".join(diff))
                print("FAIL: %s differs from vanilla outside the marked blocks. Regenerate it with --force "
                      "and re-check the tab in game." % args.out)
                return 1
            # The same blocks must also be what this version of the tool would write.
            if build(vanilla, HEADER_RE.match(override[0]).group(1)) != override:
                print("FAIL: the marked blocks of %s are not the ones this tool writes. Regenerate it with "
                      "--force." % args.out)
                return 1
            print("OK: %s equals vanilla outside its two marked blocks and the money sign (ASCII, no BOM, LF). Its header names "
                  "game version %s." % (args.out, HEADER_RE.match(override[0]).group(1)))
            return 0
        lines = build(vanilla, args.game_version)
        if os.path.exists(args.out) and not args.force:
            raise OverrideError("%s exists; pass --force to replace it" % args.out)
        write_plain(args.out, lines)
        print("Wrote %s: %d vanilla lines, %d added." % (args.out, len(vanilla), len(lines) - len(vanilla)))
        return 0
    except OverrideError as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
