#!/usr/bin/env python3
"""Show every GDP and GDP per head a thousand times larger, roughly in 1990 dollars. Display only.

    python3 tools/gdp_display/make.py <game dir>           write or refresh the files
    python3 tools/gdp_display/make.py --check <game dir>   write nothing; exit 1 if a run would change a file

<game dir> holds the vanilla folders gui/ and localization/english/. Run it again after a game update, after
another script rewrote one of the interface files (gui/topbar.gui: tools/money_signs/make.py, once that branch is in), and after merging
a branch that shows GDP. Notes: docs/agents/areas/gdp-display.md.

What it does
  gui/*.gui               An amount of GDP written in an interface file is scaled. The mod's own copy of a file is
                          changed in place (so is an overwrite of ours
                          that holds a CWP-BEGIN block of somebody else; other edits to it are lost); without one, the vanilla file is copied as a same-name overwrite.
  localization            Vanilla texts with an amount of GDP are rewritten into two files under
                          localization/english/replace/interface/: OUT_LOC for texts that call a data function,
                          OUT_ENGINE for texts that the engine fills in ($VAL$). A text the mod already defines is
                          changed where it stands.
  LITERALS                Amounts of GDP typed into the mod's own texts ("5M"), listed by hand below.

It refuses to guess (exit 2): a data function or script value with GDP in its name that is not listed below, a listed
vanilla text that is gone, and a mod text with GDP beside a typed amount that is neither in LITERALS nor in
NOT_GDP stop the run before anything is written.
Self-test: python3 .claude/tools/tests/test_gdp_display.py
"""
import argparse
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT_LOC = 'localization/english/replace/interface/cwp_gdp_dollars_l_english.yml'
OUT_ENGINE = 'localization/english/replace/interface/cwp_gdp_dollars_engine_l_english.yml'
GUI_HEADER = ('# Cold War Project: same-name overwrite of the vanilla 1.15 file. Changes: GDP amounts are shown a '
              'thousand times larger. Written by tools/gdp_display/make.py.\n')
BOM = '\ufeff'

# ---- Data functions with GDP in their name ----
AMOUNTS = {
    'GetGDP', 'GetGdp', 'GetGDPPerCapita', 'GetGDPChangeOverPastYear', 'GetForeignOwnedGDP',
    'GetDomesticallyOwnedGDP', 'GetGDPOwnedInForeignCountries', 'GetGDPWithOwnershipsInForeignCountries',
    'GetYearlyGDP', 'GetWeeklyGDP', 'GetGDPContribution', 'GetGDPGoodsContribution', 'GetMarketGDPValue',
    'GetTotalGDP',
}
SHARES = {  # percentages, ranks, lists of other texts and graph points: nothing to scale
    'GetBlockadedGDPShare', 'GetDomesticallyOwnedGDPFraction', 'GetForeignOwnedGDPDesc',
    'GetForeignOwnedGDPFraction', 'GetGDPChangeSinceWarStart', 'GetGDPContributionPercentage',
    'GetGDPGoodsContributionBreakdown', 'GetGDPGoodsContributionPercentage', 'GetGDPGrowthOverPastYear',
    'GetGDPGrowthRanking', 'GetGDPOwnedInForeignCountriesDesc', 'GetGDPPerCapitaRanking', 'GetGDPRanking',
    'GetGdpDesc', 'GetGdpRatioOwnedBy', 'GetGdpRatioOwnedByDesc', 'GetGdpRatioOwnedByRaw',
    'GetGoodsSortedByGDP', 'GetInvestmentGdpFractionInCountry', 'GetGDPTrend',
}
PER_HEAD = 'GetGDPPerCapita'
SIGNED = {'GetGDPChangeOverPastYear', 'GetGoalProgressValue'}

# ---- Script values and variables with gdp in their name: amounts, and whether they are per head ----
SCRIPT_AMOUNTS = {
    'cwp_cw_west_gdp': False, 'cwp_cw_east_gdp': False,
    'revolutionary_bloc_gdp': False, 'revolutionary_bloc_gdp_target': False,
    'five_year_plan_gdp_per_capita_value': True, 'five_year_plan_gdp_per_capita_target_var': True,
}
SCRIPT_SHARES = {'cwp_cw_east_gdp_share'}  # shown without a percent sign in the format

# ---- Vanilla texts of Victorian content that is switched off in the mod: left as they are ----
UNUSED = {
    'je_tenpo_crisis_reason', 'je_grunderzeit_reason', 'grunderzeit_gdp_target_met', 'grunderzeit_gdp_target_not_met',
    'por_gdp_above_brz_gdp_tt', 'gdp_nameless_is_less_than_root', 'je_tp_pool_develop_frontier_gdp_tt',
    'je_tp_pool_develop_frontier_central_asia_gdp_tt', 'je_tp_pool_develop_frontier_caucasus_gdp_tt',
}

# ---- Texts the engine fills in: key (or a pattern for a family) -> its GDP parameters (?: not in every text) ----
ENGINE = {
    'FOREIGN_COUNTRY_OWNING_GDP_ITEM': 'GDP',
    'OWNED_GDP_COUNTRY_ITEM': 'GDP',
    'STATE_GDP_GOODS_ENTRY': 'VAL',
    'POWER_BLOC_GDP_ENTRY': 'VAL',
    'INVOLVEMENT_FROM_GDP_ENTRY': 'OWNED TOTAL',
    'GDP_OWNED_BY_ENTRY': 'PRODUCED',
    'GDP_OWNED_BY_STATE_ENTRY_THIS': 'PRODUCED',
    'GDP_LEADERBOARD_ITEM': 'VAL',
    'GDP_GROWTH_LEADERBOARD_ITEM': 'CHANGE',
    'GDP_GROWTH_LARGEST_ECONOMIES_ITEM': 'CHANGE GDP',
    # This tooltip compares a sum of goods with the country's weekly GDP, so the sum and its parts are scaled too.
    'GOODS_DEPENDENCE_INSUFFICIENCE_SATISFIED_SECTION_HEADER': 'VALUE',
    'GOODS_DEPENDENCE_INSUFFICIENCE_SATISFIED_ENTRY': 'VALUE',
}
ENGINE_FAMILIES = [
    (r'TRIGGER_(STATE|COUNTRY|GLOBAL)_GDP_(GREATER|LESS|EQUAL|NOT)\w*', 'TARGET_VALUE CURRENT_VALUE', False),
    (r'TRIGGER_GLOBAL_AVERAGE_GDP_PER_CAPITA_\w+', 'TARGET_VALUE CURRENT_VALUE', True),
    (r'TRIGGER_GDP_OWNED_BY(_\w+)?', 'NUM CURRENT_VALUE?', False),
]

# ---- Vanilla texts changed by hand: key -> (old, new) ----
VANILLA_LITERALS = {
    'DIPLOMATIC_ACCEPTANCE_HIGH_GDP': ('@money!2.0M', '@money!2.0B'),
    'ACHIEVEMENT_DESC_billionare': ('£1 billion', '£1 trillion'),
    'concept_gdp_desc': ('and [concept_budget_minting].',
                         'and [concept_budget_minting].\\n\\n$concept_gdp_short$ is shown in roughly 1990 dollars, '
                         'a thousand times larger than prices, wages and budgets.'),
}

# ---- Journal entries whose progress bar counts GDP: the bar's text is shared by all entries ----
JE_BARS = ['je_cwp_obj_west_reconstruction', 'je_cwp_obj_east_five_year_plan', 'je_cwp_obj_nam_development']
JE_BAR_KEYS = ['JOURNAL_ENTRY_PROGRESSBAR_FROM_ZERO', 'JOURNAL_ENTRY_PROGRESSBAR_FROM_BASE']
JE_AMOUNTS = {'JournalEntry.GetBaselineValue', 'JournalEntry.GetGoalProgressValue', 'JournalEntry.GetTotalGoalValue'}

# ---- Amounts typed into the mod's own texts: key -> [(old, new)]. Keys of branches not merged yet are skipped. ----
LITERALS = {
    'je_cwp_bureaucratic_authoritarianism_state_tt': [('@money!5M', '@money!5B')],
    'cwp_plan_big_enough_tt': [('#v 2M#!', '#v 2B#!')],
    'cwp_takeoff_farming_tt': [('#v 2M#!', '#v 2B#!')],
    'cwp_eur_iso_region_tt': [('#v 5M#! GDP', '#v 5B#! GDP')],
    'cwp_nuc_fissile_gdp_25_tt': [('25 million', '25 billion')],
    'cwp_nuc_fissile_gdp_75_tt': [('75 million', '75 billion')],
    'cwp_nuc_fissile_gdp_200_tt': [('200 million', '200 billion')],
    'cwp_nuc_start_programme_decision_tooltip': [('#v 200 million#!', '#v 200 billion#!'),
                                                 ('#v 100 million#!', '#v 100 billion#!'),
                                                 ('#v 25 million#!', '#v 25 billion#!')],
    'cwp_nuc_security_motive_tt': [('GDP of #v 20 million#!', 'GDP of #v 20 billion#!')],
    'cwp_nuc_design_ready_tt': [('GDP of at least #v 100 million#!', 'GDP of at least #v 100 billion#!')],
}
NOT_GDP = {'cwp_camp_country_tt'}  # GDP in the text, but the typed amount is something else (people)

AMOUNT_FORMAT = '2*'  # two decimals and K, M or B. The T is written by hand: the engine's own format stops at B.
TRILLION = "'(CFixedPoint)1000000000'"  # a trillion shown is a billion in the game
MARK = "'(CFixedPoint)1000')"  # stands in every scaled expression

LOC_LINE = re.compile(r'^(\s*)([A-Za-z0-9_.\-]+):(\d*)(\s*)"(.*)"(\s*(?:#.*)?)$')
CALL = re.compile(r'\[([^\[\]]*)\]')
SCALED_T = re.compile(r"AddTextIf\(GreaterThanOrEqualTo_CFixedPoint\(.*,'\(CFixedPoint\)1000000000'\),'T'\)(\|\w+)?")
GDP_NAME = re.compile(r'\bGet\w*G(?:DP|dp)\w*')
SCRIPT_NAME = re.compile(r"(?:ScriptValue|Var|Variable)\(\s*'(\w*gdp\w*)'\s*\)", re.I)
TYPED = re.compile(r'(?:@money!|#v )\s*[0-9][0-9.,]* ?[KMB]\b|\b[0-9][0-9.,]* ?(?:[KMB]\b|thousand|million|billion)|\b[0-9]{1,3}(?:,[0-9]{3})+\b')


class Refused(Exception):
    """Something the script does not know how to treat."""


def scaled(value, fmt, per_head=False, signed=False):
    """The text that shows value a thousand times larger, in the colors and signs of the original format."""
    marks = ''.join(c for c in fmt if c in '=+-')
    color = ''.join(c for c in fmt if c.islower() and c != 'k')
    if per_head:
        return "[Multiply_CFixedPoint(%s,'(CFixedPoint)1000')|0%s%s]" % (value, marks, color)
    size = 'Abs_CFixedPoint(%s)' % value if signed else value
    big = 'GreaterThanOrEqualTo_CFixedPoint(%s,%s)' % (size, TRILLION)
    return ("[Select_CFixedPoint(%s,Divide_CFixedPoint(%s,%s),Multiply_CFixedPoint(%s,'(CFixedPoint)1000'))|%s%s%s]"
            "[AddTextIf(%s,'T')%s]"
            % (big, value, TRILLION, value, marks, AMOUNT_FORMAT, color, big, '|' + color if color else ''))


def split_format(body):
    """'A.B|Dv' -> ('A.B', 'Dv'); without a format the second part is None."""
    value, bar, fmt = body.rpartition('|')
    return (value.strip(), fmt) if bar and re.fullmatch(r'[\w%*+=\-]+', fmt) else (body.strip(), None)


def scale_calls(text, where, extra=frozenset()):
    """Scale every [data function] in text that shows an amount of GDP."""
    def one(match):
        body = match.group(1)
        names = GDP_NAME.findall(body)
        script = SCRIPT_NAME.search(body)
        value, fmt = split_format(body)
        if (not names and not script and value not in extra) or MARK in body or SCALED_T.fullmatch(body):
            return match.group(0)
        unknown = [n for n in names if n not in AMOUNTS and n not in SHARES]
        if unknown:
            raise Refused('%s: is %s an amount or a share?' % (where, ', '.join(unknown)))
        if script and script.group(1) not in SCRIPT_SHARES and '%' not in (fmt or ''):
            if script.group(1) not in SCRIPT_AMOUNTS:
                raise Refused('%s: is %s an amount or a share?' % (where, script.group(1)))
            if fmt is None:
                raise Refused('%s: [%s] shows an amount without a format' % (where, body))
            return scaled(value, fmt, SCRIPT_AMOUNTS[script.group(1)])
        last = re.search(r'(\w+)(?:\([^()]*\))?$', value)
        last = last.group(1) if last else ''
        trend = 'GetGDPTrend' in names and re.match(r'(GetMax|GetMin|Subtract_CFixedPoint)\(', value)
        if last in AMOUNTS or value in extra or (trend and fmt):
            if fmt is None:
                raise Refused('%s: [%s] shows an amount without a format' % (where, body))
            return scaled(value, fmt, last == PER_HEAD, last in SIGNED)
        if fmt and '%' not in fmt and (AMOUNTS.intersection(names) or 'GetGDPTrend' in names):
            raise Refused('%s: cannot tell what [%s] shows' % (where, body))
        return match.group(0)
    return CALL.sub(one, text)


def scale_params(text, params, per_head, where):
    """Scale the engine's own $PARAMETERS|format$ in text."""
    done, needed = set(), {name for name in params.split() if not name.endswith('?')}
    known = {name.rstrip('?') for name in params.split()}

    def one(match):
        name, fmt = match.groups()
        if name not in known or fmt == 'q':
            return match.group(0)
        done.add(name)
        return scaled("'(CFixedPoint)$%s|q$'" % name, fmt, per_head, name == 'CHANGE')
    text = re.sub(r'\$([A-Z_]+)\|([^$|]+)\$', one, text)
    if needed - done:
        raise Refused('%s: parameter %s not found' % (where, ', '.join(sorted(needed - done))))
    return text


def engine_params(key):
    if key in ENGINE:
        return ENGINE[key], False
    for pattern, params, per_head in ENGINE_FAMILIES:
        if re.fullmatch(pattern, key):
            return params, per_head
    return None


def read(path):
    with open(path, encoding='utf-8', newline='') as handle:
        return handle.read()


def walk(root, folder, ending):
    for base, dirs, names in sorted(os.walk(os.path.join(root, folder))):
        dirs.sort()
        for name in sorted(names):
            if name.endswith(ending):
                yield os.path.relpath(os.path.join(base, name), root).replace(os.sep, '/')


def loc_entries(text):
    for number, line in enumerate(text.lstrip(BOM).splitlines()):
        match = LOC_LINE.match(line)
        if match:
            yield number, match.group(2), match.group(5)


def scale_loc(key, value, where):
    """(new text, whether the engine fills it in)"""
    if key in VANILLA_LITERALS:
        old, new = VANILLA_LITERALS[key]
        if new not in value:
            if old not in value:
                raise Refused('%s: %s no longer holds "%s"' % (where, key, old))
            value = value.replace(old, new)
    params = engine_params(key)
    if params and MARK not in value:
        value = scale_params(value, params[0], params[1], '%s: %s' % (where, key))
    return scale_calls(value, '%s: %s' % (where, key)), bool(params)


def scale_mod_loc(rel, text):
    """The mod's own loc file with its amounts of GDP scaled where they stand."""
    lines = text.splitlines(keepends=True)
    for number, key, value in loc_entries(text):
        new, listed = value, key in NOT_GDP or key in VANILLA_LITERALS
        for old, better in LITERALS.get(key, []):  # a branch may word the text differently: then nothing matches
            new = new.replace(old, better)
            listed = listed or better in new
        new, _ = scale_loc(key, new, rel)
        if (re.search(r'\bGDP\b|concept_gdp|GDP_SHORT', new) and TYPED.search(new) and not listed):
            raise Refused('%s: %s has a typed amount beside GDP: add it to LITERALS or NOT_GDP' % (rel, key))
        if new != value:
            lines[number] = lines[number].replace('"%s"' % value, '"%s"' % new, 1)
    return ''.join(lines)


def build(game, mod):
    """{relative path: text} of every file as it should be, only for files that hold a change."""
    out = {}
    own_gui = set(walk(mod, 'gui', '.gui'))
    for rel in own_gui:
        text = read(os.path.join(mod, rel))
        # Ours: start again from the vanilla file, unless another change was merged into it as a marked block.
        if text.lstrip(BOM).startswith(GUI_HEADER) and 'CWP-BEGIN' not in text:
            if not os.path.exists(os.path.join(game, rel)):
                raise Refused('%s: the vanilla file is gone' % rel)
            continue
        out[rel] = scale_calls(text, rel)
    for rel in walk(game, 'gui', '.gui'):
        if rel in out:
            continue
        text = read(os.path.join(game, rel)).lstrip(BOM)
        new = scale_calls(text, rel)
        if new != text:
            out[rel] = BOM + GUI_HEADER + new
        elif rel in own_gui:
            raise Refused('%s: vanilla no longer shows GDP there; delete the overwrite' % rel)

    ours, hidden = set(), set()
    for rel in walk(mod, 'localization/english', '.yml'):
        if rel in (OUT_LOC, OUT_ENGINE):
            continue
        text = read(os.path.join(mod, rel))
        ours.update(key for _, key, _ in loc_entries(text))
        hidden.add(rel)
        out[rel] = scale_mod_loc(rel, text)

    calls, engine, wanted = [], [], set(VANILLA_LITERALS) | set(ENGINE) | set(JE_BAR_KEYS)
    bar_test = "EqualTo_string(JournalEntry.GetType.GetKey,'%s')"
    is_gdp = bar_test % JE_BARS[0]
    for name in JE_BARS[1:]:
        is_gdp = 'Or(%s,%s)' % (is_gdp, bar_test % name)
    for rel in walk(game, 'localization/english', '.yml'):
        for _, key, value in loc_entries(read(os.path.join(game, rel))):
            wanted.discard(key)
            if key in ours or key in UNUSED or rel in hidden:
                continue
            if key in JE_BAR_KEYS:
                plain = 'cwp_' + key.lower()
                calls.append((key, "[SelectLocalization(%s,'%s_gdp','%s')]" % (is_gdp, plain, plain)))
                calls.append((plain, value))
                calls.append((plain + '_gdp', scale_calls(value, key, JE_AMOUNTS)))
                continue
            new, from_engine = scale_loc(key, value, rel)
            if new != value:
                (engine if from_engine else calls).append((key, new))
    if wanted:
        raise Refused('gone from vanilla: %s' % ', '.join(sorted(wanted)))
    for rel, entries, what in (
            (OUT_LOC, calls, 'Texts that call a data function.'),
            (OUT_ENGINE, engine, 'Texts the engine fills in: a parameter such as $VAL$ is turned back into a number.')):
        out[rel] = (BOM + 'l_english:\n'
                    ' # Cold War Project: vanilla 1.15 texts with GDP shown a thousand times larger (roughly 1990 dollars).\n'
                    ' # %s\n # Written by tools/gdp_display/make.py: change the script, not this file.\n' % what
                    + ''.join(' %s: "%s"\n' % entry for entry in entries))
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('game', help='folder with the vanilla gui/ and localization/')
    parser.add_argument('--check', action='store_true', help='write nothing, exit 1 if a file would change')
    parser.add_argument('--mod', default=ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if not os.path.isdir(os.path.join(args.game, 'gui')):
        parser.error('no gui/ folder in %s' % args.game)
    try:
        out = build(args.game, args.mod)
    except Refused as problem:
        print('refused: %s' % problem, file=sys.stderr)
        return 2
    changed = []
    for rel, text in sorted(out.items()):
        path = os.path.join(args.mod, rel)
        if os.path.exists(path) and read(path) == text:
            continue
        changed.append(rel)
        if not args.check:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8', newline='') as handle:
                handle.write(text)
    print('\n'.join(changed) or 'nothing to change')
    return 1 if args.check and changed else 0


if __name__ == '__main__':
    sys.exit(main())
