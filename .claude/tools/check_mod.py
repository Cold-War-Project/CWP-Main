"""Static checks for the mod's text files. Read-only; prints findings, exits 1 if any.

    python ".claude/tools/check_mod.py"                 # whole mod
    python ".claude/tools/check_mod.py" common/buildings localization   # only these paths (relative to the mod root)

Checks
  1. UTF-8 BOM on .txt / .yml / .gui (known exceptions excluded)
  2. Balanced braces per script file (comments and strings ignored)
  3. Localization files: header line, entry syntax, duplicate keys outside 'replace' folders
  4. Duplicate top-level keys inside one database folder (entries with a database keyword are skipped)
  5. PM ladders (check_ladders.py: same-tech rungs, backward rungs, step size, negative headcount and goods
     totals, add-on swaps, icons) when the targets include production methods, their groups, buildings,
     goods or technology, or the whole mod
  6. 1946 start rules (tools/character_roster/gen.py --rules): the roster's ruler/IG-leader rule for each start
     government type (elective: the ruler leads his IG; dictatorial/hereditary: he does not; parliamentary: no
     scripted ruler) and start laws the engine rejects at setup (disallowing_laws), when the targets include
     country or character history, character templates, laws, the starting law packages, the roster tool, or
     the whole mod (needs the vanilla game folder; skipped with a note without it)
  7. Grind buttons, a WARNING only (guideline, Jack 2026-12-19; docs/agents/je-design-patterns.md "Grind
     buttons"; warnings never fail the run, but break it only in very strong extenuating circumstances): a scripted
     button should not re-buy itself on a timer (a native cooldown, or a NOT has_variable / NOT has_modifier gate on
     something its own effect sets with a duration; *_lockout names and blocks marked '# cwp-grind-ok: <reason>'
     are exempt), and a scripted bar with no monthly/weekly progress must not be moved only by buttons.
     Known offenders may be listed in .claude/tools/grind_baseline.txt to silence the warning (a stale line is a warning)
  8. One modifier per act, a WARNING only (check_modifiers.py): two modifiers put on the same object by the same act
     for the same time should be one, when the targets include events or script that adds modifiers, or the whole mod
  9. Event weights: an event option's ai_chance (a mean-time-to-happen block: base, modifier, factor, add) that uses
     script value syntax (value, if, multiply, a named value ...), which drops the whole event, and a modifier inside
     random_list with a trigger outside if = { limit = { } }. ai_chance of scripted buttons and decisions is a script
     value and is not checked
 10. Build tabs (when the targets include buildings or building groups, or the whole mod): a buildable building needs
     a lens one of the build tabs shows (its own or its building group's), and a potential without 'always = no'
 11. Journal entries that scripts add (add_journal_entry) and that also declare is_shown_when_inactive,
     when the targets include common/ or events/: such an entry already exists inactive in every country, so the
     effect fails with "already has a journal entry". Vanilla entries switched off (possible = { always = no }) are
     exempt, and so are entries that declare only possible (vanilla adds those by script).
 12. has_law_or_variant with a law that is itself a variant (it has a parent), when the targets include common/ or
     events/: the game wants the parent there and logs an error each time. Use has_law for one variant.
 13. Calls of a scripted effect or trigger that leave out one of its $PARAMETERS$, when the targets include common/ or
     events/ (a merge can add a parameter that a caller on another branch never heard of). Only cwp_ definitions.
 14. Journal entries that wait for a cooldown before they open again, but have no script that adds them, a WARNING only.
     The engine gives each country one inactive copy at the start; once it has concluded, the entry never opens by
     itself again. The entry's ending sets a cwp_..._closed variable, and a monthly on_action adds the entry once its
     conditions hold (example: cwp_reopen_entries). Rule 11 lets such a call pass.
 15. Faults that used to show only in the game's log: arguments a definition never reads (rule 13 reports them),
     variable_list_size, unquoted relations with a saved scope, a value block after "=" in a trigger, can_build on a
     building, a building picture that isn't there, a building group modifier without a type, a message group with
     mixed kinds, a $concept$ in quotes without |q, an entry's _goal text that nothing shows, and an event video that
     is no media alias (or vanilla's unspecific_airplane, whose file name fails on Linux), a cwp_ journal entry that is
     asked for but defined nowhere, and an event whose every option has a trigger while none is the default_option.
 16. Running cost, a WARNING only: a pulse or an entry's opening conditions that read a lot, or a loop over pops every
     week or month (running_cost.py ranks them all; docs/agents/areas/performance.md has the cheaper forms).
 17. Modifier type colours: `color` is good, bad or neutral. The game shows any other word as bad (a bonus turns
     red)
 18. Portrait modifiers name genes, templates and accessories that exist (check_portraits.py), when the targets include
     gfx/portraits, common/genes, or the whole mod

It does not know game semantics. A clean run means "parses", not "works"; the game's error.log is the real test.
"""
import glob
import os
import re
import subprocess
import sys
from collections import defaultdict

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
NO_BOM_OK = {'common/coat_of_arms/template_lists/coa_templates.txt',
             'common/coat_of_arms/template_lists/colored_emblem_lists.txt',
             'map_data/province_terrains.txt',  # generated file, vanilla's has no BOM either
             'gui/budget_panel.gui'}  # generated by make_budget_tab_override.py exactly as vanilla saves it
# folders whose top-level keys may legitimately repeat or are not a keyed database
NO_DUP_CHECK = ('common/history', 'common/on_actions', 'common/defines', 'common/named_colors',
                'common/coat_of_arms', 'common/flag_definitions', 'common/dynamic_country_names',
                'common/genes', 'common/ethnicities', 'events', 'gfx', 'gui', 'map_data', 'tools', 'music')
KEYWORD = re.compile(r'^(INJECT|REPLACE|TRY_INJECT|TRY_REPLACE|INJECT_OR_CREATE|REPLACE_OR_CREATE):')
TOKEN = re.compile(r'#[^\n]*|"(?:[^"\\\n]|\\.)*"|[{}]|[^\s{}"#]+')
LOC_LINE = re.compile(r'^ +([A-Za-z0-9_.\-\']+):\d* +"(.*)"\s*(#.*)?$')

findings = []
warnings = []   # advisory only: printed, never fail the run (grind buttons are a guideline, Jack 2026-12-19)


def rel(p):
    return os.path.relpath(p, MOD).replace('\\', '/')


def report(path, line, msg):
    findings.append(f"{rel(path)}:{line}: {msg}")


def warn(path, line, msg):
    warnings.append(f"{rel(path)}:{line}: warning: {msg}")


def read(path):
    with open(path, 'rb') as f:
        raw = f.read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    try:
        text = raw[3 if bom else 0:].decode('utf-8')
    except UnicodeDecodeError as e:
        report(path, 1, f"not valid UTF-8 ({e.reason} at byte {e.start})")
        text = raw.decode('utf-8', errors='replace')
    return bom, text


def check_script(path, text, top_keys):
    depth = 0
    line = 1
    pos = 0
    prev_atom = None
    for m in TOKEN.finditer(text):
        line += text.count('\n', pos, m.start())
        pos = m.start()
        t = m.group(0)
        if t[0] == '#':
            continue
        if t == '{':
            if depth == 0 and prev_atom:
                top_keys.append((prev_atom, line))
            depth += 1
            prev_atom = None
        elif t == '}':
            depth -= 1
            prev_atom = None
            if depth < 0:
                report(path, line, "closing brace without an opening brace")
                depth = 0
        elif t[0] != '"':
            if depth == 0 and t not in ('=', '?='):
                prev_atom = t.rstrip('=') or prev_atom
            elif depth == 0:
                pass
    if depth != 0:
        report(path, line, f"{depth} unclosed opening brace(s) at end of file")


def check_modifier_colors(path, text):
    for i, line in enumerate(text.splitlines(), 1):
        m = re.search(r'\bcolor\s*=\s*([^\s}]+)', line.split('#', 1)[0])
        if m and m.group(1) not in ('good', 'bad', 'neutral'):
            report(path, i, f"modifier type color '{m.group(1)}' is not good, bad or neutral")


def check_je_bars(path, text):
    """Journal list rows lay the native bar and the scripted bars side by side (vanilla gui/journal.gui,
    type journal_entry): a JE with both overflows the row and clips its whole group. Vanilla never combines
    them and never shows more than 3 scripted bars (docs/agents/je-gui-purposes.md, sections 6 and 7h)."""
    # drop comments, but not a # inside a quoted string
    clean = re.sub(r'("[^"\n]*")|#[^\n]*', lambda m: m.group(1) or '', text)
    depth, start, name = 0, 0, None
    for m in re.finditer(r'([\w.:]+)\s*\??=\s*\{|\{|\}', clean):
        if m.group(0).endswith('{'):
            if depth == 0:
                name, start = m.group(1), m.start()
            depth += 1
        else:
            depth -= 1
            if depth == 0 and name:
                body = clean[start:m.end()]
                bars = len(re.findall(r'\bscripted_progress_bar\s*\??=', body))
                line = clean.count('\n', 0, start) + 1
                if bars and re.search(r'\bprogressbar\s*\??=\s*yes\b', body):
                    report(path, line, f"journal entry '{name}' has a native bar and a scripted bar (breaks the journal list row)")
                if bars > 3:
                    report(path, line, f"journal entry '{name}' has {bars} scripted bars (vanilla max 3)")
                name = None


GRIND_BASELINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'grind_baseline.txt')


def _top_blocks(clean):
    """Top-level 'key = { ... }' blocks of a comment-stripped script: (name, start, end)."""
    depth, start, name = 0, 0, None
    for m in re.finditer(r'([\w.:]+)\s*\??=\s*\{|\{|\}', clean):
        if m.group(0).endswith('{'):
            if depth == 0:
                name, start = m.group(1), m.start()
            depth += 1
        else:
            depth -= 1
            if depth == 0 and name:
                yield name, start, m.end()
                name = None


def _inner(body, key):
    """Text inside every 'key = { ... }' found in body (concatenated)."""
    out = []
    for m in re.finditer(r'\b' + key + r'\s*\??=\s*\{', body):
        i, depth = m.end(), 1
        while depth and i < len(body):
            depth += {'{': 1, '}': -1}.get(body[i], 0)
            i += 1
        out.append(body[m.end():i - 1])
    return '\n'.join(out)


def check_je_outcomes(path, text):
    """The engine takes at most one invalid and one timeout outcome per journal entry (error.log: "has multiple invalid
    outcomes, only one is allowed"), and an invalid outcome must also be hidden (vanilla journal_entries.md)."""
    clean = re.sub(r'("[^"\n]*")|#[^\n]*', lambda m: m.group(1) or '', text)
    for name, start, end in _top_blocks(clean):
        flags = [m.split() for m in re.findall(r'\bflags\s*=\s*\{([^{}]*)\}', clean[start:end])]
        line = clean.count('\n', 0, start) + 1
        for flag in ('invalid_outcome', 'timeout'):
            n = sum(flag in f for f in flags)
            if n > 1:
                report(path, line, f"journal entry '{name}' has {n} {flag} outcomes (the engine takes one: join them)")
        if any('invalid_outcome' in f and 'hidden' not in f for f in flags):
            report(path, line, f"journal entry '{name}' has an invalid_outcome that is not hidden")


# the lens values of vanilla 1.15.3's buildable buildings that a tab shows; "special" (monuments) has none, as the
# launch of 24 December 2026 showed
BUILD_LENSES = {'agriculture', 'development', 'fishing', 'forestry', 'heavy_industry', 'light_industry', 'mine',
                'plantation'}
# On a lens without a tab in vanilla too: the trade center, the power bloc statue, and canals and monuments that
# already stand in 1946
NO_BUILD_TAB_OK = {'building_trade_center', 'building_power_bloc_statue', 'building_panama_strait',
                   'building_suez_strait', 'building_kiel_canal', 'building_big_ben', 'building_eiffel_tower', 'building_mosque_of_djenne',
                   'building_statue_of_liberty', 'building_cristo_redentor'}


def check_build_tabs():
    """Every buildable building must be reachable from a build tab."""
    def blocks(folder):
        for f in sorted(glob.glob(os.path.join(MOD, 'common', folder, '*.txt'))):
            clean = re.sub(r'#[^\n]*', lambda m: ' ' * len(m.group(0)), read(f)[1])
            for name, start, end in _top_blocks(clean):
                yield f, clean.count('\n', 0, start) + 1, name, clean[start:end]

    def field(body, key):
        m = re.search(r'\b' + key + r'\s*=\s*(\w+)', body)
        return m and m.group(1)

    groups = {name: body for _, _, name, body in blocks('building_groups')}
    for path, line, name, body in blocks('buildings'):
        if field(body, 'buildable') == 'no' or name in NO_BUILD_TAB_OK:
            continue
        lens, group, seen = field(body, 'lens'), field(body, 'building_group'), set()
        while not lens and group in groups and group not in seen:
            seen.add(group)
            lens, group = field(groups[group], 'lens'), field(groups[group], 'parent_group')
        if lens not in BUILD_LENSES:
            report(path, line, f"{name} is buildable but no build tab shows it (lens = {lens})")
        if re.search(r'\balways\s*=\s*no\b', _inner(body, 'potential')):
            report(path, line, f"{name} is buildable but its potential has 'always = no'; set buildable = no to hide it")


_SCRIPTS = {}


def _script_defs():
    """Scripted effects and triggers of the mod: name -> comment-stripped body (cached)."""
    if not _SCRIPTS:
        for sub in ('scripted_effects', 'scripted_triggers'):
            d = os.path.join(MOD, 'common', sub)
            for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
                if f.endswith('.txt'):
                    _, t = read(os.path.join(d, f))
                    c = re.sub(r'("[^"\n]*")|#[^\n]*', lambda m: m.group(1) or '', t)
                    for n, a, b in _top_blocks(c):
                        _SCRIPTS[n] = c[c.index('{', a) + 1:b - 1]
    return _SCRIPTS


def _block_at(text, i):
    """Text inside the braces whose '{' is the first one at or after i, and the index after its '}'."""
    i = text.index('{', i) + 1
    j, depth = i, 1
    while depth and j < len(text):
        depth += {'{': 1, '}': -1}.get(text[j], 0)
        j += 1
    return text[i:j - 1], j


def _expand(text, defs, levels=2):
    """Inline calls to scripted effects/triggers (name = yes, or name = { PARAM = value }), $PARAM$ substituted."""
    for _ in range(levels):
        out, pos, changed = [], 0, False
        for m in re.finditer(r'\b([A-Za-z_]\w*)\s*\??=\s*(yes\b|\{)', text):
            if m.start() < pos or m.group(1) not in defs:
                continue
            if m.group(2) == '{':
                args, end = _block_at(text, m.end() - 1)
            else:
                args, end = '', m.end()
            body = defs[m.group(1)]
            for k, v in re.findall(r'(\w+)\s*=\s*([\w.:@|]+)', args):
                body = body.replace('$' + k + '$', v)
            out += [text[pos:m.start()], body]
            pos, changed = end, True
        text = ''.join(out) + text[pos:]
        if not changed:
            break
    return text


def check_button_regrind(path, text, hits):
    """Rule 7: a button that re-buys itself on a timer. Collects (button, path, line, message) in hits."""
    clean = re.sub(r'("[^"\n]*")|#[^\n]*', lambda m: m.group(1) or '', text)
    for name, start, end in _top_blocks(clean):
        # the marker is a comment, so look for it in the raw block
        m = re.search(r'^' + re.escape(name) + r'\s*=\s*\{', text, re.M)
        raw = ''
        if m:
            depth, j = 0, m.end() - 1
            while j < len(text):
                c = text[j]
                if c == '#':
                    j = text.find('\n', j)
                    if j < 0:
                        break
                    continue
                depth += {'{': 1, '}': -1}.get(c, 0)
                j += 1
                if depth == 0:
                    break
            raw = text[m.start():j]
        if '# cwp-grind-ok:' in raw:
            continue
        body = clean[start:end]
        defs = _script_defs()
        # gates sit in possible and visible; scripted triggers and effects are expanded one or two levels
        possible = _expand(_inner(body, 'possible') + '\n' + _inner(body, 'visible'), defs)
        effect = _expand(_inner(body, 'effect'), defs)
        gates = set()
        for neg in re.finditer(r'\b(NOT|NOR)\s*=\s*\{', possible):
            seg, _ = _block_at(possible, neg.start())
            gates |= set(re.findall(r'has_(?:global_)?(?:variable|modifier)\s*\??=\s*([\w.]+)', seg))
        timed = set()
        for t in re.finditer(r'\b(?:add_modifier|set_variable|set_global_variable)\s*=\s*\{', effect):
            # balanced block, so nested braces (multiplier = { value = ... }) do not hide the timer
            blk, _ = _block_at(effect, t.start())
            if re.search(r'\b(?:days|months|years)\s*=', blk):
                n = re.search(r'\bname\s*=\s*([\w.]+)', blk)
                if n:
                    timed.add(n.group(1))
        loop = {g for g in gates & timed if not g.endswith('_lockout')}
        native = re.search(r'^\t?cooldown\s*=\s*\{', body[body.find('{') + 1:], re.M) is not None
        if loop or native:
            what = ', '.join(sorted(loop)) or 'cooldown'
            msg = f"button '{name}' re-buys itself on a timer ({what})"
            if re.search(r'\b(?:add_progress|set_bar_progress)\b', effect):
                msg += " and pushes a bar"
            hits.append((name, path, clean.count('\n', 0, start) + 1, msg))


def check_bar_currency(bar_files, button_files):
    """Rule 7: a scripted bar with no monthly/weekly progress that only buttons move."""
    bars = {}
    for path in bar_files:
        _, text = read(path)
        clean = re.sub(r'("[^"\n]*")|#[^\n]*', lambda m: m.group(1) or '', text)
        for name, start, end in _top_blocks(clean):
            if not re.search(r'\b(?:monthly_progress|weekly_progress)\b', clean[start:end]):
                bars[name] = (path, clean.count('\n', 0, start) + 1)
    if not bars:
        return
    moved_by_buttons, moved_elsewhere = set(), set()
    for dp, dn, fn in os.walk(os.path.join(MOD, 'common')):
        for f in fn:
            if not f.endswith('.txt'):
                continue
            path = os.path.join(dp, f)
            _, text = read(path)
            names = set(re.findall(r'\bname\s*=\s*(\w+)', ' '.join(
                re.findall(r'(?:add_progress|set_bar_progress)\s*=\s*\{[^{}]*\}', text))))
            (moved_by_buttons if path in button_files else moved_elsewhere).update(names & set(bars))
    for b in sorted(moved_by_buttons - moved_elsewhere):
        report(bars[b][0], bars[b][1], f"bar '{b}' is moved only by buttons")


def _reopens(clean, i, key):
    """The add_journal_entry at i first checks that the country holds no copy: a cwp_..._closed variable that the ending
    sets, or has_inactive_journal_entry (also inside a scripted trigger)."""
    before = clean[max(0, i - 1500):i].rpartition('add_journal_entry')[2]
    if re.search(r'\bhas_inactive_journal_entry\s*=\s*' + key + r'\b', _expand(before, _script_defs())):
        return True
    return bool(re.search(r'\bhas_(?:global_)?variable\s*=\s*\w+_closed\b', before)
                and re.search(r'\bhas_journal_entry\s*=\s*' + key + r'\b', before))


def check_je_openers(root=MOD):
    """A country journal entry has one way to open: its own conditions, or add_journal_entry (rule 11)."""
    declared, added = {}, defaultdict(list)
    for sub in ('common', 'events'):
        for dp, _, fn in os.walk(os.path.join(root, sub)):
            for f in sorted(fn):
                if not f.endswith('.txt'):
                    continue
                path = os.path.join(dp, f)
                _, text = read(path)
                in_je = os.path.basename(dp) == 'journal_entries'
                if not in_je and 'add_journal_entry' not in text:
                    continue
                clean = re.sub(r'("[^"\n]*")|#[^\n]*', lambda m: m.group(1) or '', text)
                for m in re.finditer(r'\badd_journal_entry\s*=\s*\{([^{}]*)\}', clean):
                    key = re.search(r'\btype\s*=\s*(\w+)', m.group(1))
                    # an entry that has concluded is gone, so script may add it again: limit with a ..._closed marker
                    if key and not _reopens(clean, m.start(), key.group(1)):
                        added[key.group(1)].append(f"{rel(path)}:{clean.count(chr(10), 0, m.start()) + 1}")
                if not in_je:
                    continue
                for name, a, b in _top_blocks(clean):
                    # one level deep only: drop every nested block's content
                    top, depth = [], 0
                    for part in re.split(r'([{}])', clean[clean.index('{', a) + 1:b - 1]):
                        if part == '{':
                            depth += 1
                        elif part == '}':
                            depth -= 1
                        elif depth == 0:
                            top.append(part)
                    shown = re.search(r'\bis_shown_when_inactive\s*\??=', ' '.join(top))
                    switched_off = _inner(clean[a:b], 'possible').split() == ['always', '=', 'no']
                    # zz_ files load last, so the walk order leaves the definition the game uses
                    declared[KEYWORD.sub('', name)] = (path, clean.count('\n', 0, a) + 1, shown and not switched_off)
    for key in sorted(added):
        path, line, clash = declared.get(key, ('', 0, False))
        if clash:
            report(path, line, f"journal entry '{key}' declares is_shown_when_inactive but {added[key][0]} adds it: "
                               f"add_journal_entry fails, the entry already exists inactive")


def check_je_reopen(root=MOD, defs=None):
    """An entry that opens by itself never comes back, so a cooldown in its conditions does nothing (rule 14)."""
    defs = _script_defs() if defs is None else defs
    timed, added, entries = set(), set(), {}
    for sub in ('common', 'events'):
        for dp, _, fn in os.walk(os.path.join(root, sub)):
            for f in sorted(fn):
                if not f.endswith('.txt'):
                    continue
                path = os.path.join(dp, f)
                _, text = read(path)
                clean = re.sub(r'("[^"\n]*")|#[^\n]*', lambda m: m.group(1) or '', text)
                added |= set(re.findall(r'\badd_(?:contextless_)?journal_entry\s*=\s*\{[^{}]*?\btype\s*=\s*(\w+)', clean))
                for m in re.finditer(r'\bset_(?:global_)?variable\s*=\s*\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}', clean):
                    name = re.search(r'\bname\s*=\s*(\w+)', m.group(1))
                    if name and re.search(r'\b(days|weeks|months|years)\s*=', m.group(1)):
                        timed.add(name.group(1))
                if os.path.basename(dp) == 'journal_entries':
                    for name, a, b in _top_blocks(clean):
                        entries[KEYWORD.sub('', name)] = (path, clean.count('\n', 0, a) + 1, clean[a:b])
    for key, (path, line, body) in sorted(entries.items()):
        if not key.startswith('je_cwp_') or key in added or not _inner(body, 'is_shown_when_inactive'):
            continue
        conditions = _expand(_inner(body, 'possible') + ' ' + _inner(body, 'is_shown_when_inactive'), defs)
        waits = set(re.findall(r'\bNO[TR]\s*=\s*\{\s*has_(?:global_)?variable\s*=\s*(\w+)', conditions)) & timed
        if waits:
            warn(path, line, f"journal entry '{key}' waits for {', '.join(sorted(waits))} to run out, but an entry that "
                             f"has concluded never opens by itself again: script must add it (see cwp_reopen_entries)")


def check_law_variants(root=MOD):
    """has_law_or_variant takes the parent law, never a variant (rule 12)."""
    parent, uses = {}, []
    for sub in ('common', 'events'):
        for dp, _, fn in os.walk(os.path.join(root, sub)):
            for f in sorted(fn):
                if not f.endswith('.txt'):
                    continue
                path = os.path.join(dp, f)
                _, text = read(path)
                in_laws = os.path.basename(dp) == 'laws'
                if not in_laws and 'has_law_or_variant' not in text:
                    continue
                clean = re.sub(r'("[^"\n]*")|#[^\n]*', lambda m: m.group(1) or '', text)
                for m in re.finditer(r'\bhas_law_or_variant\s*=\s*law_type:(\w+)', clean):
                    uses.append((path, clean.count('\n', 0, m.start()) + 1, m.group(1)))
                if in_laws:
                    for name, a, b in _top_blocks(clean):
                        up = re.search(r'^\s*parent\s*=\s*(\w+)', clean[a:b], flags=re.M)
                        if up:
                            parent[KEYWORD.sub('', name)] = up.group(1)
    for path, line, law in uses:
        if law in parent:
            report(path, line, f"has_law_or_variant with '{law}', a variant of {parent[law]}: use has_law")


def check_call_parameters(root=MOD):
    """Every $PARAMETER$ of a cwp_ scripted effect or trigger is given by every caller (rule 13)."""
    params, texts = {}, []
    for sub in ('common', 'events'):
        for dp, _, fn in os.walk(os.path.join(root, sub)):
            for f in sorted(fn):
                if not f.endswith('.txt'):
                    continue
                path = os.path.join(dp, f)
                _, text = read(path)
                if 'cwp_' not in text:
                    continue
                clean = re.sub(r'("[^"\n]*")|#[^\n]*', lambda m: m.group(1) or '', text)
                texts.append((path, clean))
                if os.path.basename(dp) in ('scripted_effects', 'scripted_triggers'):
                    for name, a, b in _top_blocks(clean):
                        need = set(re.findall(r'\$(\w+)\$', clean[a:b]))
                        if need and name.startswith('cwp_'):
                            params[name] = need
    def check(path, line, name, given):
        need = params[name]
        if need - given:
            report(path, line, f"{name} is called without {', '.join(sorted(need - given))}")
        extra = {g for g in given - need if g.isupper()}
        if extra:
            report(path, line, f"{name} never reads {', '.join(sorted(extra))}: the game drops a call with an "
                               "argument that the definition doesn't use (rule 13)")

    # A table such as cwp_emp_new_rows calls whatever its caller names: $DO$ = { TAG = ... }.
    rows = defaultdict(set)
    for path, clean in texts:
        if os.path.basename(os.path.dirname(path)) in ('scripted_effects', 'scripted_triggers'):
            for name, a, b in _top_blocks(clean):
                for m in re.finditer(r'\$(\w+)\$\s*=\s*\{([^{}]*)\}', clean[a:b]):
                    rows[name].add((m.group(1), frozenset(re.findall(r'(\w+)\s*=', m.group(2)))))
    for path, clean in texts:
        depth = pos = 0
        for m in re.finditer(r'\b(cwp_\w+)\s*=\s*(?:\{([^{}]*)\}|(?:yes|no)\b)', clean):
            depth += clean.count('{', pos, m.start()) - clean.count('}', pos, m.start())
            pos = m.start()
            if not depth:   # at depth 0 it is the definition itself, or another object of the same name
                continue
            line = clean.count('\n', 0, m.start()) + 1
            given = dict(re.findall(r'(\w+)\s*=\s*([\w.:]+)', m.group(2) or ''))
            if m.group(1) in params:
                check(path, line, m.group(1), set(re.findall(r'(\w+)\s*=', m.group(2) or '')))
            for slot, args in rows.get(m.group(1), ()):
                if given.get(slot) in params:
                    check(path, line, given[slot], set(args))


# Forms that parse here and that the game refuses (menu log of 24 Dec 2026).
BAD_FORMS = [
    (re.compile(r'\b(?:global_|local_)?variable_list_size\s*=\s*\{[^{}]*\btarget\s*[<>=]'),
     "variable_list_size fails to read its target: use any_in_list = { variable = X count >= N always = yes }"),
    (re.compile(r'\brelations:\w+:\w+'), 'a relation with a saved scope is written "relations(scope:name)", in quotes'),
    (re.compile(r'\bvar:\w+\s*=\s*\{\s*value\s*='), "a value block after = is read as triggers: use >= and <="),
]


def check_log_faults(root=MOD):
    """Faults that only the game's log showed until now (rule 15)."""
    building_keys, seen_mods, defined, videos = {'can_build'}, [], set(), []
    je_uses, je_keys = [], set()
    for sub in ('common', 'events'):
        for dp, _, fn in os.walk(os.path.join(root, sub)):
            for f in sorted(fn):
                if not f.endswith('.txt'):
                    continue
                path = os.path.join(dp, f)
                r = rel(path)
                _, text = read(path)
                clean = re.sub(r'("[^"\n]*")|#[^\n]*', lambda m: m.group(1) or '', text)

                def at(i):
                    return clean.count('\n', 0, i) + 1
                for rx, msg in BAD_FORMS:
                    if rx.pattern.startswith(r'\bvar:') and not r.startswith('common/scripted_triggers'):
                        continue
                    for m in rx.finditer(clean):
                        report(path, at(m.start()), msg)
                if r.startswith('common/journal_entries/'):
                    je_keys |= set(re.findall(r'(?m)^(je_cwp_\w+)\s*=', clean))
                je_uses += [(path, at(m.start()), m.group(1)) for m in re.finditer(
                    r'(?:\b(?:has|remove)_journal_entry\s*=\s*|\bje:|\badd_journal_entry\s*=\s*\{[^{}]*?\btype\s*=\s*)'
                    r'(je_cwp_\w+)\b(?!\$)', clean)]
                if r.startswith('events/'):
                    for name, a, b in _top_blocks(clean):
                        opts = [_block_at(clean, m.end() - 1)[0]
                                for m in re.compile(r'(?m)^\s+option\s*=\s*\{').finditer(clean, a, b)]
                        if opts and all(re.search(r'(?m)^\t\ttrigger\s*=', o) for o in opts) \
                                and not any(re.search(r'\bdefault_option\b', o) for o in opts):
                            report(path, at(a), f"{name}: every option has a trigger, so one needs default_option = yes")
                    videos += [(path, at(m.start()), m.group(1))
                               for m in re.finditer(r'\bvideo\s*=\s*"([^"/]+)"', clean)]
                if r.startswith('common/buildings/'):
                    for m in re.finditer(r'(?m)^\t(\w+)\s*=', clean):
                        if m.group(1) in building_keys:
                            report(path, at(m.start()), "a building has no can_build: use can_build_government or can_build_private")
                    for m in re.finditer(r'(?m)^\ticon\s*=\s*"(gfx/[^"]+)"', clean):
                        if not os.path.exists(os.path.join(root, m.group(1))):
                            report(path, at(m.start()), f"no such picture in the mod: {m.group(1)}")
                if r.startswith('common/modifier_type_definitions/'):
                    defined |= set(re.findall(r'(?m)^(?:\w+:)?(building_group_\w+)\s*=', clean))
                else:
                    seen_mods += [(path, at(m.start()), m.group(1))
                                  for m in re.finditer(r'\b(building_group_bg_\w+_throughput_add)\s*=', clean)]
                if r.startswith('common/messages/'):
                    kinds = defaultdict(set)
                    for _, a, b in _top_blocks(clean):
                        g = re.search(r'group\s*=\s*"?(\w+)', clean[a:b])
                        n = re.search(r'notification_type\s*=\s*(\w+)', clean[a:b])
                        if g and n:
                            kinds[g.group(1)].add(n.group(1))
                    for g, k in kinds.items():
                        if len(k) > 1:
                            report(path, 1, f"message group {g} mixes {', '.join(sorted(k))}: one kind for each group")
    # The game's own types: listed in the guide's reference.
    ref = os.path.join(root, 'Claude-Vic3-Modding-Guide', 'reference')
    for dp, _, fn in os.walk(ref):
        for f in fn:
            if f.startswith('modifier'):
                defined |= set(re.findall(r'\bbuilding_group_bg_\w+_throughput_add\b', read(os.path.join(dp, f))[1]))
    for path, line, name in seen_mods:
        if name not in defined:
            report(path, line, f"{name} has no entry in common/modifier_type_definitions")
    for path, line, name in je_uses:
        if name not in je_keys:
            report(path, line, f"no journal entry {name} in common/journal_entries")
    # Vanilla's media aliases as the guide lists them, plus our own.
    media = os.path.join(root, 'Claude-Vic3-Content-Design-Guide', 'reference', 'generated', 'event_media.md')
    known = set(re.findall(r'(?m)^\| `(\w+)`', read(media)[1])) if os.path.exists(media) else set()
    for f in glob.glob(os.path.join(root, 'gfx', 'media_aliases', '*.txt')):
        known |= set(re.findall(r'(?m)^(\w+)\s*=\s*\{', read(f)[1]))
    for path, line, name in videos:
        if name == 'unspecific_airplane':
            report(path, line, "unspecific_airplane is not found on Linux (file name in other case): use cwp_airplane")
        elif known and name not in known:
            report(path, line, f"no media alias {name}: see event_media.md or gfx/media_aliases")
    goals = {}
    for dp, _, fn in os.walk(os.path.join(root, 'localization', 'english')):
        for f in fn:
            if f.endswith('.yml'):
                path = os.path.join(dp, f)
                _, text = read(path)
                for i, l in enumerate(text.split('\n'), 1):
                    m = re.match(r'\s*(je_\w+)_goal:', l)
                    if m:
                        goals[m.group(1)] = (path, i)
                    if re.search(r"'\$concept_\w+\$'", l):
                        report(path, i, "a $concept_...$ inside quotes needs |q: '$concept_x|q$'")
    folder = os.path.join(root, 'common', 'journal_entries')
    for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        clean = re.sub(r'#[^\n]*', '', read(os.path.join(folder, f))[1])
        for name, a, b in _top_blocks(clean):
            if name in goals and 'is_goal_complete' not in clean[a:b]:
                report(*goals[name], f"{name}_goal is never shown: no outcome of the entry asks is_goal_complete")


def apply_grind_baseline(hits, full_run):
    base = set()
    if os.path.exists(GRIND_BASELINE):
        with open(GRIND_BASELINE, encoding='utf-8') as f:
            base = {l.strip() for l in f if l.strip() and not l.startswith('#')}
    names = {h[0] for h in hits}
    for name, path, line, msg in hits:
        if name not in base:
            warn(path, line, msg)
    if full_run:
        for b in sorted(base - names):
            warnings.append(f".claude/tools/grind_baseline.txt: warning: stale baseline entry '{b}' (no longer re-buys itself; delete the line)")


MTTH_WRONG = {'value', 'if', 'else_if', 'else', 'multiply', 'divide', 'subtract', 'min', 'max', 'limit'}
NOT_A_VALUE = re.compile(r'(trigger|exists|factor|always|AND|OR|NOT|NOR|NAND|(has|is|any|custom)_\w+)$')


def check_event_weights(path, text, is_event):
    """ai_chance of event options takes base/modifier/factor/add only (check 9), and a modifier of a random_list entry
    is a script value, one block with if = { limit = { } add = } inside, so trigger = { } or a bare trigger does not
    work there. The engine can lose the rest of the event after the first, and logs "Unexpected token" for the second."""
    stack, prev, line, pos = [], [], 1, 0
    for m in re.finditer(r'#[^\n]*|"(?:[^"\\\n]|\\.)*"|[{}]|[<>!?]?=|[<>]|[^\s{}"#=<>!?]+', text):
        line += text.count('\n', pos, m.start())
        pos = m.start()
        t = m.group(0)
        if t[0] == '#':
            continue
        if t == '{':
            stack.append(prev[-2] if len(prev) > 1 and prev[-1].endswith('=') else None)
            prev = []
        elif t == '}':
            if stack:
                stack.pop()
            prev = []
        else:
            if t.endswith('=') and prev:
                if is_event and stack and stack[-1] == 'ai_chance' and prev[-1] in MTTH_WRONG:
                    report(path, line, f"'{prev[-1]}' in an event option's ai_chance (takes base and modifier only; "
                                       "the engine can drop the event)")
                elif NOT_A_VALUE.match(prev[-1]) and stack[-1:] == ['modifier'] and stack[-3:-2] == ['random_list']:
                    report(path, line, f"'{prev[-1]}' in a random_list modifier (a script value: use "
                                       "if = { limit = { } add = })")
            elif (len(prev) == 2 and prev[0] in ('base', 'add', 'factor') and prev[1] == '='
                  and ('weight' in stack and any(k and k.startswith('random') for k in stack) or is_event and 'ai_chance' in stack)
                  and not re.fullmatch(r'-?\d*\.?\d+', t)):
                report(path, line, f"'{prev[0]} = {t}' in a weight that takes numbers only (ai_chance of an event "
                                   "option, weight of a random_ effect)")
            prev = (prev + [t])[-2:]


def check_loc(path, text, loc_keys):
    lines = text.split('\n')
    first = next((l for l in lines if l.strip() and not l.strip().startswith('#')), '')
    if not re.match(r'^l_[a-z_]+:\s*$', first.rstrip('\r')):
        report(path, 1, f"first line should be 'l_english:' (found {first.strip()[:40]!r})")
    in_replace = '/replace/' in '/' + rel(path)
    for n, l in enumerate(lines, 1):
        s = l.rstrip('\r')
        if not s.strip() or s.strip().startswith('#') or re.match(r'^l_[a-z_]+:', s):
            continue
        m = LOC_LINE.match(s)
        if not m:
            report(path, n, "malformed localization line (need: one space, key:, space, \"text\")")
            continue
        if s.startswith('\t'):
            report(path, n, "tab before key")
        key = m.group(1)
        if not in_replace:
            if key in loc_keys:
                report(path, n, f"duplicate loc key '{key}' (also {loc_keys[key]})")
            else:
                loc_keys[key] = f"{rel(path)}:{n}"


def main():
    targets = [os.path.join(MOD, a) for a in sys.argv[1:]] or [MOD]
    folder_keys = defaultdict(dict)
    loc_keys = {}
    n_files = 0
    grind_hits, button_files, bar_files = [], set(), []
    script_seen = False
    for target in targets:
        walker = os.walk(target) if os.path.isdir(target) else [(os.path.dirname(target), [], [os.path.basename(target)])]
        for dp, dn, fn in walker:
            # the two Claude-Vic3-* folders are guides with their own example mod, not part of this mod
            dn[:] = [d for d in dn if d not in ('.claude', '.git', '.metadata') and not d.startswith('Claude-Vic3-')]
            for f in sorted(fn):
                ext = os.path.splitext(f)[1].lower()
                if ext not in ('.txt', '.yml', '.gui'):
                    continue
                path = os.path.join(dp, f)
                r = rel(path)
                n_files += 1
                bom, text = read(path)
                if not bom and r not in NO_BOM_OK:
                    report(path, 1, "missing UTF-8 BOM")
                if ext == '.yml':
                    check_loc(path, text, loc_keys)
                    continue
                keys = []
                check_script(path, text, keys)
                if ext == '.txt' and r.startswith(('events/', 'common/')):
                    check_event_weights(path, text, r.startswith('events/'))
                script_seen = script_seen or r.startswith(('common/', 'events/'))
                if os.path.dirname(r).startswith('common/journal_entries'):
                    check_je_bars(path, text)
                    check_je_outcomes(path, text)
                if os.path.dirname(r).startswith('common/modifier_type_definitions'):
                    check_modifier_colors(path, text)
                if os.path.dirname(r).startswith('common/scripted_buttons'):
                    check_button_regrind(path, text, grind_hits)
                    button_files.add(path)
                if os.path.dirname(r).startswith('common/scripted_progress_bars'):
                    bar_files.append(path)
                folder = os.path.dirname(r)
                if folder.startswith(NO_DUP_CHECK) or ext == '.gui':
                    continue
                seen = folder_keys[folder]
                for k, line in keys:
                    if KEYWORD.match(k) or k.startswith('@') or k == 'namespace':
                        continue
                    if k in seen:
                        report(path, line, f"duplicate key '{k}' in folder (also {seen[k]})")
                    else:
                        seen[k] = f"{r}:{line}"
    full_buttons = not sys.argv[1:] or any(rel(t) in ('.', 'common', 'common/scripted_buttons') for t in targets)
    apply_grind_baseline(grind_hits, full_buttons)
    if bar_files:
        check_bar_currency(bar_files, button_files)
    acts = ('events', 'common/scripted_buttons', 'common/scripted_effects', 'common/journal_entries',
            'common/on_actions', 'common/decisions', 'common/diplomatic_plays',
            'common/treaty_articles', 'common/laws', 'common/character_interactions', 'common/static_modifiers')
    if not sys.argv[1:] or any(rel(t) in ('.', 'common') or rel(t).startswith(acts) for t in targets):
        import check_modifiers
        warnings.extend(f'{p}:{l}: warning: {m}' for p, l, m in check_modifiers.run(MOD)[0])
    tabs = ('common/buildings', 'common/building_groups')
    if not sys.argv[1:] or any(rel(t) in ('.', 'common') or rel(t).startswith(tabs) for t in targets):
        check_build_tabs()
    if script_seen:
        check_je_openers()
        check_je_reopen()
        check_law_variants()
        check_call_parameters()
        check_log_faults()
        import running_cost
        warnings.extend(f'{f}:1: warning: {m}' for f, m in running_cost.faults())
    looks = ('gfx/portraits', 'common/genes')
    if not sys.argv[1:] or any(rel(t) in ('.', 'gfx', 'common') or rel(t).startswith(looks) for t in targets):
        import check_portraits
        for p, line, msg in check_portraits.check():
            report(p, line, msg)
    for f in findings + warnings:
        print(f)
    print(f"\n{n_files} files checked, {len(findings)} finding(s), {len(warnings)} warning(s)", flush=True)
    ladder_rc = 0
    econ = ('common/production_methods', 'common/production_method_groups', 'common/buildings', 'common/goods',
            'common/technology')
    if not sys.argv[1:] or any(rel(t) == '.' or rel(t).startswith(econ) or econ[0].startswith(rel(t) + '/')
                               for t in targets):
        ladder_rc = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                 'check_ladders.py')]).returncode
    start_rc = 0
    start = ('common/history/countries', 'common/history/characters', 'common/history/governments',
             'common/character_templates', 'common/laws', 'common/scripted_effects/00_starting_law_packages.txt',
             'common/scripted_effects/cwp_1946_school_system_effects.txt', 'tools/character_roster')
    if not sys.argv[1:] or any(rel(t) == '.' or rel(t).startswith(start) or any(s.startswith(rel(t) + '/') for s in start)
                               for t in targets):
        game = os.environ.get('VIC3_GAME', os.path.expanduser('~/.steam/steam/steamapps/common/Victoria 3/game'))
        if not os.path.isdir(game):
            print('1946 start rules skipped: no vanilla game folder (set VIC3_GAME)')
        else:
            r = subprocess.run([sys.executable, os.path.join(MOD, 'tools', 'character_roster', 'gen.py'), '--rules'],
                               capture_output=True, text=True)
            errs = [l for l in r.stdout.splitlines() if l.startswith('ERR ')]
            for l in errs:
                print(l)
            # gen.py ends with a "<n> rows <n> errors <n> warnings" line; without it (a crash) the check failed
            summary = re.search(r'^\d+ rows (\d+) errors \d+ warnings$', r.stdout, re.M)
            if summary is None or r.returncode not in (0, 1):
                print('1946 start rules: FAILED, gen.py --rules did not finish (exit %d): %s' % (r.returncode, r.stderr.strip()[-300:]))
                start_rc = 1
            else:
                print(f"1946 start rules: {len(errs)} error(s)")
                start_rc = 0 if r.returncode == 0 else 1
    sys.exit(1 if findings or ladder_rc or start_rc else 0)


if __name__ == '__main__':
    main()
