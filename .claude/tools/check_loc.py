#!/usr/bin/env python3
"""Every localization key the mod uses must have English text. Read-only; exits 1 if a text is missing.

    python3 .claude/tools/check_loc.py             # check the mod (the check that runs on every pull request)
    python3 .claude/tools/check_loc.py --gaps      # also list keys that vanilla itself uses without a text
    python3 .claude/tools/check_loc.py --build-vanilla "<.../Victoria 3/game>"   # after a game update

What counts as "used"
  1. Names the engine builds from an object's key: goods, laws, technologies, countries, cultures, diplomatic
     plays, AI strategies... (DATABASE_RULES; each was derived by comparing vanilla's objects with vanilla's texts)
  2. Keys written in script: event titles and options, tooltips, modifier names, character names, bar and
     button texts, name lists (TEXT_FIELDS, NAME_PARENTS, NAME_LISTS). Parameters of scripted effects and triggers
     ($NAME$) are filled in from every call.
  3. Custom localization: each text, including the parent + suffix form, and each GetCustom('...') call
  4. Modifier types the script uses, or that the mod defines
  5. State region and hub names, and what a discovery notice calls each resource (map_data)
  6. Keys inside other texts ($key$, [concept_x], tooltips, Localize) and in the mod's gui files

It also reports data functions ([SCOPE.sCountry('x').GetName]) that vanilla never uses in any text or gui file, because
the game shows nothing, or an error, for a function it does not know. The names only: it does not check that a function
fits the object it is called on, or that a saved scope exists, and it does not see an expression that spans several
lines or the outer part of one with brackets inside ([A(Concept('concept_x','[concept_x]'))]). A function that the game has but vanilla never uses goes
in loc_allow.txt.

Where a text may come from
  The mod's localization/english, counting only lines the game can load (BOM, l_english header, file name, line
  syntax), or vanilla's English. Vanilla's files may not be in this public repo, so vanilla_loc.bin holds only short
  hashes of its key names. It also holds the keys vanilla itself uses without a text (engine parameters such as
  $VALUE$, hidden groups); those do not fail the check. And it names vanilla's custom localizations with their files,
  and the vanilla texts that call them: when the mod overwrites or drops such a file, those texts break too.

  .claude/tools/loc_allow.txt lists the keys that need no text, each with its reason. A stale line there fails.

It cannot see text built at run time by the engine, it does not report a hub without a name in a second language
(set_hub_names; vanilla leaves many of those out too), and it does not judge the wording. Only a note, never a failure:
a journal entry's status line that takes more than one line in the outliner.
"""
import argparse
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.abspath(os.path.join(HERE, '..', '..'))
VANILLA_BIN = os.path.join(HERE, 'vanilla_loc.bin')
ALLOW = os.path.join(HERE, 'loc_allow.txt')
WIDTH = 6           # bytes per hash; about one false match per billion lookups
SECTIONS = ('keys', 'gaps', 'functions')
MAGIC = b'CWPLOC3\n'


# ---------------------------------------------------------------- reading files

TOKEN = re.compile(r'#[^\n]*|"(?:[^"\\]|\\.)*"|<=|>=|!=|\?=|==|[{}=<>]|[^\s{}=<>"#]+')
OPS = {'=', '?=', '<', '>', '<=', '>=', '!=', '=='}
KEYWORD = re.compile(r'^(?:INJECT|REPLACE|TRY_INJECT|TRY_REPLACE|INJECT_OR_CREATE|REPLACE_OR_CREATE):')
# the text ends at the last quote of the line, or at the quote before a "# comment"
LOC_LINE = re.compile(r'^\s*([^\s:#"]+):\d*\s*"(?:(.*?)"\s*(?:#\s.*)?|(.*)"\s*#.*)$')
PLAIN = re.compile(r"^[^\s\[\]$:|@#]+$")


def read(path):
    with open(path, encoding='utf-8-sig', errors='replace') as f:
        return f.read()


def files(root, folder, ext):
    for base, dirs, names in os.walk(os.path.join(root, folder)):
        dirs.sort()
        for n in sorted(names):
            if n.endswith(ext):
                yield os.path.join(base, n)


def parse(text):
    """[(key or None, value string or list, line)]"""
    toks, line, pos = [], 1, 0
    for m in TOKEN.finditer(text):
        line += text.count('\n', pos, m.start())
        pos = m.start()
        if m.group()[0] != '#':
            toks.append((m.group(), line))
    root = []
    stack, cur, i, n = [], root, 0, len(toks)
    while i < n:
        t, ln = toks[i]
        if t == '}':
            if stack:
                cur = stack.pop()
            i += 1
        elif t == '{':
            sub = []
            cur.append((None, sub, ln))
            stack.append(cur)
            cur = sub
            i += 1
        elif i + 1 < n and toks[i + 1][0] in OPS:
            i += 2
            if i >= n:
                break
            v = toks[i][0]
            if v != '{' and i + 1 < n and toks[i + 1][0] == '{':    # color = hsv { ... }
                i += 1
                v = '{'
            i += 1
            if v == '{':
                sub = []
                cur.append((t, sub, ln))
                stack.append(cur)
                cur = sub
            elif v == '}':
                i -= 1
            else:
                cur.append((t, v.strip('"'), ln))
        else:
            cur.append((None, t.strip('"'), ln))
            i += 1
    return root


def load_loc(root):
    """key -> (text, file, line), only from lines the game can load"""
    out = {}
    for p in files(root, 'localization/english', '.yml'):
        with open(p, 'rb') as f:
            bom = f.read(3) == b'\xef\xbb\xbf'
        lines = read(p).splitlines()
        head = next((x.strip() for x in lines if x.strip() and not x.lstrip().startswith('#')), '')
        if not bom or not p.endswith('_l_english.yml') or not head.startswith('l_english:'):
            continue
        for i, l in enumerate(lines, 1):
            m = LOC_LINE.match(l)
            if m:
                out[m.group(1)] = (m.group(3) if m.group(2) is None else m.group(2), p, i)
    return out


# ---------------------------------------------------------------- the rules

def has(field, value=None):
    return lambda body: any(k == field and (value is None or v == value) for k, v, _ in body if isinstance(body, list))


def lacks(field, value=None):
    test = has(field, value)
    return lambda body: not test(body)


def bare_goal(body):
    """an outcome shows is_goal_complete, whose text is <key>_goal, without wrapping it in a tooltip of its own"""
    return any(k == 'is_goal_complete' or isinstance(v, list) and k not in ('custom_tooltip', 'hidden_trigger')
               and bare_goal(v) for k, v, _ in body)


def both(*tests):
    return lambda body: all(t(body) for t in tests)


def inside(field, test):
    """the object's block `field` passes the test"""
    return lambda body: any(k == field and isinstance(v, list) and test(v) for k, v, _ in body)


def listed(word):
    return lambda body: any(k is None and v == word for k, v, _ in body)


# making, having or ending a pact that turns a country into a subject; every one of vanilla's nine has all of these
SUBJECT_PACT = tuple((f'*_{x}', inside('pact', has('subject_type'))) for x in (
    [f'{a}_{b}' for a in ('effect_desc', 'trigger_desc', 'trigger_false_desc') for b in ('global', 'first', 'third')]
    + [f'{a}_{b}' for a in ('proposal_notification_break', 'proposal_break_accepted', 'proposal_break_declined',
                            'proposal_third_party_break_accepted', 'proposal_third_party_break_declined')
       for b in ('name', 'desc')] + ['action_ask_to_break_name']))
# the article's line in the draft and in the signed treaty; investment rights have a differently named one
OWN_TREATY_LINE = inside('flags', lambda flags: listed('show_in_lens')(flags)
                         and not listed('is_investment_rights')(flags))
DYNAMIC_NAME = has('uses_dynamic_naming', 'yes')

NAME = ('*',)
NAME_DESC = ('*', '*_desc')
# common/<folder>: text keys built from the object's key (* = key, ^ = key in upper case,
# ~ = key without its institution_ prefix).
# A (template, test) pair applies only to objects that pass the test.
DATABASE_RULES = {
    'acceptance_statuses': NAME_DESC,
    'achievements': ('ACHIEVEMENT_*', 'ACHIEVEMENT_DESC_*'),
    'ai_regional_objectives': NAME_DESC,
    'ai_strategic_region_stance_types': NAME_DESC,
    'ai_strategies': NAME_DESC,
    'alert_groups': ('ag_*_name', 'ag_*_desc', 'ag_*_tooltip'),
    'alert_types': ('alert_*_name', 'alert_*_hint', 'alert_*_action', 'alert_*_desc', '*_setting_name'),
    'amendments': NAME_DESC,
    'battle_conditions': NAME_DESC,
    'building_groups': NAME,
    'buildings': ('*', ('*_lens_option', both(lacks('unique', 'yes'), lacks('expandable', 'no')))),
    'character_interactions': NAME,
    'character_roles': ('*', ('*_title', has('career_length'))),
    'character_traits': NAME_DESC,
    'cohesion_levels': NAME,
    'combat_unit_experience_levels': NAME,
    'combat_unit_groups': NAME_DESC,
    'combat_unit_types': NAME_DESC,
    'commander_orders': ('*', '*_gerund', '*_desc', '*_tooltip'),
    'commander_ranks': ('*', '*_fallback'),
    'company_charter_types': ('*', '*_desc', '*_type_desc', '*_effects'),
    'company_types': ('*', ('*_dynamic_name_tag_singular', DYNAMIC_NAME), ('*_dynamic_name_tag_plural', DYNAMIC_NAME)),
    'country_creation': ('*', '*_ADJ'),
    'country_definitions': ('*', '*_ADJ'),
    'country_formation': ('*', '*_ADJ'),
    'country_ranks': NAME_DESC,
    'country_types': NAME,
    'cultures': ('*', 'SINGULAR_DEMONYM_*', 'SINGULAR_DEMONYM_FEMALE_*', 'PLURAL_DEMONYM_*', 'PLURAL_DEMONYM_FEMALE_*'),
    'decisions': NAME_DESC,
    'decrees': NAME_DESC,
    'diplomatic_actions': ('*', '*_desc',
                           ('*_action_notification_name', lacks('requires_approval', 'yes')),
                           ('*_action_notification_desc', lacks('requires_approval', 'yes')),
                           ('*_action_propose_name', has('pact')), ('*_action_break_name', has('pact')),
                           ('*_pact_desc', has('pact')), ('*_action_notification_break_name', has('pact')),
                           ('*_action_notification_break_desc', has('pact'))) + SUBJECT_PACT,
    'diplomatic_catalysts': NAME_DESC,
    'diplomatic_plays': ('*', '*_desc', ('*_tooltip', lacks('war_goal', 'unification_leadership'))),
    'discrimination_trait_groups': NAME,
    'discrimination_traits': NAME,
    'dynamic_company_names': NAME,
    'dynamic_country_names': ('*', '*_ADJ'),
    'dynamic_treaty_names': NAME,
    'game_concepts': NAME_DESC,
    'game_rules': ('rule_*',),
    'geographic_regions': NAME,
    'glossary': NAME_DESC,
    'goods': NAME,
    'government_types': NAME_DESC,
    'harvest_condition_types': NAME_DESC,
    'ideologies': NAME_DESC,
    'institutions': ('*', '*_desc', 'INSTITUTION_FUNDING_LEVEL_~', 'NO_INSTITUTION_~'),
    'interest_group_traits': NAME_DESC,
    'interest_groups': ('*', '*_desc', '*_only_icon'),
    'interest_tier_types': NAME_DESC,
    'journal_entries': ('*', '*_reason', ('*_goal', bare_goal)),
    'journal_entry_groups': NAME,
    'labels': NAME_DESC,
    'law_groups': NAME_DESC,
    'laws': NAME_DESC,
    'legitimacy_levels': NAME,
    'liberty_desire_levels': NAME,
    'messages': ('notification_*_name', 'notification_*_desc'),
    'mobilization_option_groups': NAME_DESC,
    'mobilization_options': NAME_DESC,
    'naval_battle_conditions': NAME_DESC,
    'naval_mission_types': NAME_DESC,
    'objectives': ('*', '*_desc', '*_idle_header', '*_idle_hint'),
    'political_lobbies': ('*', '*_name', '*_icon'),
    'political_lobby_appeasement': NAME_DESC,
    'political_movement_categories': ('*_icon',),
    'political_movements': ('*', '*_name', '*_short'),
    'pop_needs': NAME,
    'pop_types': ('*', '*_no_icon', '*_only_icon', '^_QUALIFICATIONS_DESC'),
    'power_bloc_identities': NAME_DESC,
    'power_bloc_names': NAME,
    'power_bloc_principle_groups': NAME_DESC,
    'power_bloc_principles': ('*_desc',),
    'prestige_goods': NAME,
    'production_method_groups': NAME,
    'production_methods': NAME,
    'proposal_types': ('*_name', '*_desc', '*_tooltip'),
    'religions': NAME,
    'ship_groups': NAME_DESC,
    'ship_modification_slots': NAME,
    'ship_modifications': NAME,
    'ship_types': NAME_DESC,
    'ship_veterancy_levels': NAME,
    'social_classes': NAME_DESC,
    'social_hierarchies': NAME_DESC,
    'state_traits': NAME,
    'strait_definitions': NAME,
    'strategic_regions': NAME,
    'subject_types': ('*', '*_no_icon'),
    'technology/technologies': NAME_DESC,
    'terrain': NAME,
    'themes': NAME_DESC,
    'treaty_articles': ('*', '*_desc', '*_effects_desc', '*_article_short_desc',
                        ('TREATY_DRAFT_ARTICLE_FLAG_IS_^_EFFECT', OWN_TREATY_LINE),
                        ('TREATY_ARTICLE_FLAG_IS_^_EFFECT', OWN_TREATY_LINE)),
    'war_goal_types': ('war_goal_*', 'war_goal_*_desc', 'war_goal_*_type_name', 'war_goal_*_type_desc'),
}
# objects that must name their text themselves: folder -> fields
OWN_TEXT = {'scripted_buttons': ('name', 'desc'), 'scripted_progress_bars': ('name', 'desc')}

# script fields whose value is always a localization key
TEXT_FIELDS = set('''title desc flavor text header effect_header conclusion_desc status_desc second_desc header_info
short_desc button_text custom_tooltip custom_tooltip_no_bullet custom_text custom_label qualifications_growth_desc
first_name last_name adjective male_ruler female_ruler male_heir female_heir set_first_name set_last_name
set_state_name set_interest_group_name title_preposition add_modifier'''.split())
# 'name' is a localization key only inside these
NAME_PARENTS = set('''option add_modifier add_enactment_modifier dynamic_country_name set_hub_name create_treaty
create_military_formation create_power_bloc create_ship create_diplomatic_play'''.split())
NAME_TOP = {'political_movement_pop_support', 'scripted_buttons', 'scripted_progress_bars', 'ship_name_definitions'}
# bare words in these lists are localization keys
NAME_LISTS = set('''name_list common_last_names noble_last_names regal_last_names male_common_first_names
female_common_first_names male_noble_first_names female_noble_first_names male_regal_first_names
female_regal_first_names female_common_last_names female_noble_last_names female_regal_last_names
dynamic_company_type_names modifiers_while_active'''.split())
DEFINITION_FOLDERS = ('customizable_localization', 'trigger_localization', 'effect_localization')
HUBS = ('city', 'port', 'farm', 'mine', 'wood')
# families of modifier types that vanilla defines for every culture and never gives a text
SILENT_MODIFIERS = re.compile(r'^(?:country_(.+)_cultural_acceptance_add|country_fervor_target_(.+)_add|'
                              r'state_(.+)_standard_of_living_add)$')

LOC_REF = re.compile(r"\$([\w.\-']+)(?:\|[^$\n]*)?\$")
CONCEPT_REF = re.compile(r"\[(concept_\w+)|Concept\(\s*'([\w.\-]+)'")
TOOLTIP_REF = re.compile(r"tooltip:(?:\[[^\]]*\]|[\w:]+),([\w.\-]+)")
LOCALIZE_REF = re.compile(r"\bLocalize\(\s*'([\w.\-]+)'")
CHOICE_CALL = re.compile(r'\b(SelectLocalization|AddLocalizationIf)\(')
QUOTED_KEY = re.compile(r"^\s*'([\w.\-]+)'\s*$")
CUSTOM_REF = re.compile(r"GetCustom\(\s*'([\w.\-]+)'")
GUI_FIELD = re.compile(r'\b(?:text|tooltip)\s*=\s*(?:"([^"\n]*)"|([\w.\-]+))')
GUI_CODE = re.compile(r'(?:"[^"]*"|[^"#])*"?')          # a gui line up to its comment
EXPRESSION = re.compile(r'(?<!@)\[([^\[\]\n]+)\]')
NOT_CODE = re.compile(r"'[^']*'|\|[^,()]*$")       # quoted arguments and the number format at the end
FUNCTION = re.compile(r'\b(?!concept_)[A-Za-z_]\w*')
PARAM = re.compile(r'\$(\w+)\$')


def arguments(text, pos):
    """the arguments of a data function call whose opening bracket is just before pos"""
    out, depth, quoted, start = [], 0, False, pos
    for i in range(pos, len(text)):
        c = text[i]
        if c == "'":
            quoted = not quoted
        elif quoted:
            continue
        elif c in '()' or c == ',' and depth == 0:
            if c == '(':
                depth += 1
            elif c == ')' and depth:
                depth -= 1
            else:
                out.append(text[start:i])
                start = i + 1
                if c == ')':
                    break
    return out


class Usage:
    """Collects every key a game folder (the mod, or vanilla when building the hashes) uses."""

    def __init__(self, root):
        self.root = root
        self.need = {}                      # key -> (where, why), first use
        self.custom_used = {}
        self.custom_defs = set()
        self.functions = {}                 # name of a data function or object -> its uses, (where, why)
        self.sentences = {}
        self.unnamed = []                   # (id, where, message): objects without the field that names their text
        self.trees = {}
        for top in ('common', 'events'):
            for p in files(root, top, '.txt'):
                self.trees[os.path.relpath(p, root).replace('\\', '/')] = parse(read(p))
        self.loc = load_loc(root)
        self.macros = self._macros()
        self.seen_calls = set()
        self._database()
        self._script()
        self._custom()
        self._modifier_types()
        self._map()
        self._texts()

    def add(self, key, where, why):
        if key and key not in self.need:
            self.need[key] = (where, why)

    def objects(self, folder):
        """(key, body, 'file:line') of each top-level object; a later duplicate replaces an earlier one"""
        out = {}
        prefix = f'common/{folder}/'
        for f, tree in self.trees.items():
            if f.startswith(prefix):
                for k, v, ln in tree:
                    if k and k[0] != '@':
                        out[KEYWORD.sub('', k)] = (v if isinstance(v, list) else [], f'{f}:{ln}')
        return out

    # 1. names built from an object's key
    def _database(self):
        for folder, rules in DATABASE_RULES.items():
            for key, (body, where) in self.objects(folder).items():
                for rule in rules:
                    template, test = rule if isinstance(rule, tuple) else (rule, None)
                    if test is None or test(body):
                        text = template.replace('*', key).replace('^', key.upper())
                        self.add(text.replace('~', key.removeprefix('institution_')), where, f'{folder} {key}')
        for key, (body, where) in self.objects('game_rules').items():
            for k, v, ln in body:
                if k and isinstance(v, list):
                    self.add(f'setting_{k}', where, f'game rule {key}')
                    self.add(f'setting_{k}_desc', where, f'game rule {key}')
        for folder, fields in OWN_TEXT.items():
            for key, (body, where) in self.objects(folder).items():
                never = any(k == 'visible' and has('always', 'no')(v) for k, v, _ in body if isinstance(v, list))
                for f in fields:
                    if body and not never and not has(f)(body):
                        self.unnamed.append((f'{key}#{f}', where, f'{folder} {key} has no {f}'))

    # 2. keys written in script
    def _macros(self):
        out = {}
        for f, tree in self.trees.items():
            if f.startswith(('common/scripted_effects/', 'common/scripted_triggers/')):
                for k, v, ln in tree:
                    if k and isinstance(v, list):
                        out[KEYWORD.sub('', k)] = (v, f)
        return out

    def _script(self):
        for f, tree in self.trees.items():
            folder = f.split('/')[1]
            if folder == 'modifier_type_definitions':
                continue
            self._walk(tree, f, '', folder, 0, {})
            if f.startswith('events/'):
                for k, v, ln in tree:
                    if k and isinstance(v, list) and '.' in k:
                        self._event(k, v, f'{f}:{ln}')

    def _walk(self, body, f, parent, folder, depth, args):
        for k, v, ln in body:
            if args and isinstance(v, str) and '$' in v:
                v = PARAM.sub(lambda m: args.get(m.group(1), m.group()), v)
            if args and k and '$' in k:
                k = PARAM.sub(lambda m: args.get(m.group(1), m.group()), k)
            if isinstance(v, list):
                if k in self.macros:
                    self._call(k, v, args)
                self._walk(v, f, k or parent, folder, depth + 1, args)
                continue
            if k is None:
                if parent in NAME_LISTS and v and '$' not in v:
                    self.add(v, f'{f}:{ln}', parent)
                continue
            if k == 'text' and parent.startswith('custom_description') and '$' not in v:
                self.sentences.setdefault(v, (f'{f}:{ln}', parent))     # names a trigger or effect localization
            elif (k in TEXT_FIELDS or k == 'name' and (parent in NAME_PARENTS or depth == 1 and folder in NAME_TOP)) \
                    and '$' not in v and ':' not in v:
                self.add(v, f'{f}:{ln}', k if k != 'name' else f'name in {parent}')

    def _call(self, name, body, outer):
        """Read a scripted effect or trigger again with the parameters of this call filled in."""
        args = {}
        for k, v, ln in body:
            if k and isinstance(v, str):
                args[k] = PARAM.sub(lambda m: outer.get(m.group(1), m.group()), v)
        key = (name, tuple(sorted(args.items())))
        if not args or key in self.seen_calls:
            return
        self.seen_calls.add(key)
        macro, f = self.macros[name]
        self._walk(macro, f, name, f.split('/')[1], 1, args)

    def _event(self, key, body, where):
        if has('hidden', 'yes')(body):
            return
        for f in ('title', 'desc'):
            if not has(f)(body):
                self.unnamed.append((f'{key}#{f}', where, f'event {key} has no {f}'))
        for k, v, ln in body:
            if k == 'option' and isinstance(v, list) and not has('name')(v):
                self.unnamed.append((f'{key}#option', where, f'event {key} has an option without a name'))

    # 3. custom localization
    def _custom(self):
        objects = self.objects('customizable_localization')
        self.custom_defs = set(objects)
        self.sentence_defs = set(self.objects('trigger_localization')) | set(self.objects('effect_localization'))

        def texts(body):
            for k, v, ln in body:
                if k == 'text' and isinstance(v, list):
                    for kk, vv, _ in v:
                        if kk == 'localization_key' and isinstance(vv, str):
                            yield vv, has('fallback', 'yes')(v)

        parents = {v for body, _ in objects.values() for k, v, _ in body if k == 'parent' and isinstance(v, str)}
        for key, (body, where) in objects.items():
            field = {k: v for k, v, _ in body if isinstance(v, str)}
            own = list(texts(body))
            if key not in parents:
                for text, _ in own:
                    if PLAIN.match(text):
                        self.add(text, where, f'custom localization {key}')
            if 'parent' in field and field['parent'] in objects:
                quiet = field.get('log_loc_errors') == 'no'     # a missing text falls through to the fallback
                for text, fallback in texts(objects[field['parent']][0]):
                    if fallback or not quiet:
                        self.add(text + field.get('suffix', ''), where, f'custom localization {key}')

    # 4. modifier types
    def _modifier_types(self):
        types = self.objects('modifier_type_definitions')
        silent = set(self.objects('cultures')) | set(self.objects('religions'))
        for key, (body, where) in types.items():
            m = SILENT_MODIFIERS.match(key)
            if has('script_only', 'yes')(body) or has('hidden', 'yes')(body) or m and set(m.groups()) & silent:
                continue
            self.add(key, where, 'modifier type')
            self.add(key + '_desc', where, 'modifier type')

    # 5. map
    def _map(self):
        for p in files(self.root, 'map_data/state_regions', '.txt'):
            f = os.path.relpath(p, self.root).replace('\\', '/')
            for k, v, ln in parse(read(p)):
                if k and isinstance(v, list):
                    self.add(k, f'{f}:{ln}', 'state region')
                    for hub in HUBS:
                        if has(hub)(v):
                            self.add(f'HUB_NAME_{k}_{hub}', f'{f}:{ln}', f'{hub} hub')
                    for name, body, line in v:
                        if name == 'resource' and isinstance(body, list) and has('undiscovered_amount')(body):
                            for building in (x.strip('"') for n, x, _ in body if n == 'type'):
                                self.add(f'{building}_discovered_resource', f'{f}:{line}', 'discovery notice')

    # 6. keys inside other texts and in gui files
    def _refs(self, text, where, why):
        for m in EXPRESSION.finditer(text):
            for name in FUNCTION.findall(NOT_CODE.sub('', m.group(1))):
                self.functions.setdefault(name, []).append((where, why))
        for m in LOC_REF.finditer(text):
            self.add(m.group(1), where, why)
        for rx in (CONCEPT_REF, TOOLTIP_REF, LOCALIZE_REF):
            for m in rx.finditer(text):
                for g in m.groups():
                    self.add(g, where, why)
        for m in CHOICE_CALL.finditer(text):
            for arg in arguments(text, m.end())[1:]:        # the first one is the condition
                key = QUOTED_KEY.match(arg)
                if key:
                    self.add(key.group(1), where, why)
        for m in CUSTOM_REF.finditer(text):
            self.custom_used.setdefault(m.group(1), (where, why))

    def _texts(self):
        for key, (text, p, ln) in self.loc.items():
            self._refs(text, f'{os.path.relpath(p, self.root)}:{ln}'.replace('\\', '/'), f'used in the text of {key}')
        for p in files(self.root, 'gui', '.gui'):
            f = os.path.relpath(p, self.root).replace('\\', '/')
            for i, line in enumerate(read(p).splitlines(), 1):
                line = GUI_CODE.match(line).group()
                self._refs(line, f'{f}:{i}', 'gui')
                for m in GUI_FIELD.finditer(line):
                    v = m.group(1) if m.group(1) is not None else m.group(2)
                    if v and PLAIN.match(v) and re.search(r'[A-Za-z]', v):
                        self.add(v, f'{f}:{i}', 'gui')


# ---------------------------------------------------------------- vanilla's key names, as hashes

def digest(key):
    return hashlib.blake2b(key.encode('utf-8'), digest_size=WIDTH).digest()


def load_vanilla():
    """keys, gaps, functions: hashes. defined: custom localization or trigger/effect localization name -> its files.
    calls: vanilla text key -> custom localizations it calls."""
    with open(VANILLA_BIN, 'rb') as f:
        data = f.read()
    if not data.startswith(MAGIC):
        sys.exit(f'{VANILLA_BIN} is not a hash file of this version; rebuild it with --build-vanilla')
    pos, out = len(MAGIC), {}
    for name in SECTIONS:
        n = int.from_bytes(data[pos:pos + 4], 'big')
        pos += 4
        out[name] = {data[pos + i * WIDTH:pos + (i + 1) * WIDTH] for i in range(n)}
        pos += n * WIDTH
    out['defined'], out['calls'] = {}, {}
    for line in data[pos:].decode('utf-8').splitlines():
        section, name, value = line.split('\t')
        out[section].setdefault(name, []).append(value)
    return out


def build_vanilla(game):
    if not os.path.isdir(os.path.join(game, 'localization', 'english')):
        sys.exit(f'no localization/english in {game}')
    u = Usage(game)
    gaps = {k for k in u.need if k not in u.loc} | {name for name, _, _ in u.unnamed}
    sets = {'keys': u.loc, 'gaps': gaps, 'functions': u.functions}
    lines = {f'defined\t{name}\t{where.rsplit(":", 1)[0]}' for folder in DEFINITION_FOLDERS
             for name, (_, where) in u.objects(folder).items()}
    lines |= {f'calls\t{key}\t{m.group(1)}' for key, (text, _, _) in u.loc.items() for m in CUSTOM_REF.finditer(text)
              if m.group(1) in u.custom_defs}
    with open(VANILLA_BIN, 'wb') as f:
        f.write(MAGIC)
        for name in SECTIONS:
            h = sorted({digest(k) for k in sets[name]})
            f.write(len(h).to_bytes(4, 'big') + b''.join(h))
        f.write('\n'.join(sorted(lines)).encode('utf-8'))
    print(f'{len(u.loc)} vanilla texts, {len(gaps)} keys vanilla uses without a text, '
          f'{len(u.custom_defs)} custom localizations, {len(u.sentence_defs)} trigger and effect localizations')


def still_loaded(root, vanilla):
    """vanilla's custom, trigger and effect localizations whose file the mod neither overwrites nor drops"""
    meta = os.path.join(root, '.metadata', 'metadata.json')
    dropped = ()
    if os.path.exists(meta):
        dropped = tuple(p.rstrip('/') + '/' for p in json.loads(read(meta))['game_custom_data']['replace_paths'])
    return {name for name, paths in vanilla['defined'].items()
            if any(not p.startswith(dropped) and not os.path.exists(os.path.join(root, p)) for p in paths)}


# ---------------------------------------------------------------- the check

def load_allow():
    out = {}
    if os.path.exists(ALLOW):
        for i, l in enumerate(read(ALLOW).splitlines(), 1):
            l = l.strip()
            if l and not l.startswith('#'):
                key, _, reason = l.partition('#')
                out[key.strip()] = (i, reason.strip())
    return out


def check(root, vanilla, allow):
    """(findings, gaps): findings fail the check"""
    u = Usage(root)
    findings, gaps, used_allow = [], [], set()
    lower = {k.lower(): k for k in u.loc}
    for key, (where, why) in u.need.items():
        if key in u.loc:
            continue
        h = digest(key)
        if h in vanilla['keys']:
            continue
        if key in allow:
            used_allow.add(key)
            continue
        if h in vanilla['gaps']:
            gaps.append((where, key, why))
            continue
        hint = ''
        if key.lower() in lower:
            hint = f' (upper and lower case differ from {lower[key.lower()]})'
        findings.append((where, f"no English text for '{key}' [{why}]{hint}"))
    loaded = still_loaded(root, vanilla)
    for name, (where, why) in u.custom_used.items():
        if name not in u.custom_defs and name not in loaded:
            if name in allow:
                used_allow.add(name)
            else:
                findings.append((where, f"GetCustom('{name}') is not defined in common/customizable_localization [{why}]"))
    for name, uses in u.functions.items():
        if digest(name) in vanilla['functions']:
            continue
        if name in allow:
            used_allow.add(name)
        else:
            findings += [(where, f"vanilla never uses the data function '{name}': check its name [{why}]")
                         for where, why in dict.fromkeys(uses)]
    for name, (where, why) in u.sentences.items():
        if name not in u.sentence_defs and name not in loaded:
            findings.append((where, f"'{name}' is not defined in common/trigger_localization or effect_localization [{why}]"))
    for key, names in vanilla['calls'].items():
        for name in names:
            if key in u.loc or name in u.custom_defs or name in loaded:
                continue
            if key in allow:
                used_allow.add(key)
            else:
                findings.append((vanilla['defined'][name][0], f"the mod's version of this file no longer defines "
                                 f"'{name}', which vanilla's text '{key}' calls"))
    for name, where, msg in u.unnamed:
        if name in allow:
            used_allow.add(name)
        elif digest(name) not in vanilla['gaps']:
            findings.append((where, msg))
    for key, (line, reason) in allow.items():
        if key not in used_allow:
            findings.append((f'.claude/tools/loc_allow.txt:{line}', f"'{key}' is no longer missing or no longer used: remove the line"))
        elif not reason:
            findings.append((f'.claude/tools/loc_allow.txt:{line}', f"'{key}' has no reason after a #"))
    return findings, gaps, u


# How wide each sign from space to ~ is in the outliner's font, in hundredths of the font size (fonts/cwe/Cabin-Regular.ttf)
WIDTHS = [22, 24, 40, 70, 51, 84, 61, 18, 26, 26, 43, 46, 22, 42, 20, 53, 71, 36, 52, 55, 56, 54, 57, 50, 61, 57, 20,
          22, 40, 50, 40, 44, 72, 62, 60, 62, 73, 55, 52, 67, 75, 26, 26, 58, 50, 81, 70, 77, 57, 77, 60, 58, 53, 72,
          64, 97, 60, 57, 55, 33, 52, 33, 51, 57, 30, 48, 56, 45, 56, 51, 33, 50, 54, 21, 21, 45, 24, 88, 56, 55, 56,
          56, 32, 41, 34, 52, 49, 72, 47, 50, 47, 30, 23, 30, 46]
OUTLINER = 280 * 100 / 14  # 275 pixels, and some for kerning


def long_status(root, loc):
    """Status lines of journal entries that surely wrap in the outliner: numbers count as two digits, names as five signs"""
    def shown(text, depth=0):
        text = re.sub(r'\$([\w.]+)(?:\|\w+)?\$', lambda m: shown(loc.get(m[1], ('',))[0], depth + 1) if depth < 5 else '', text)
        text = re.sub(r'#tooltippable;\S*\[[^\]]*\]\S* |#!|#\w+ ', '', text)
        text = re.sub(r'\[[^\]]*(?:GetValue|ScriptValue)[^\]]*\]', '00', text)
        return re.sub(r'\[[^\]]*\]', 'China', text)

    seen = set()
    for p in files(root, 'common/journal_entries', '.txt'):
        text = re.sub(r'#[^\n]*', '', read(p))
        for start in re.finditer(r'\bstatus_desc\s*=\s*\{', text):
            end, depth = start.end(), 1
            while depth and end < len(text):
                depth += {'{': 1, '}': -1}.get(text[end], 0)
                end += 1
            for key in re.findall(r'\bdesc\s*=\s*"?([\w.]+)', text[start.end():end]):
                if key in loc and key not in seen:
                    seen.add(key)
                    line = shown(loc[key][0])
                    if sum(WIDTHS[ord(c) - 32] if ' ' <= c <= '~' else 24 if c == '·' else 50 for c in line) > OUTLINER:
                        yield f'{os.path.relpath(loc[key][1], root)}:{loc[key][2]}', key, line


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--gaps', action='store_true', help='also list keys vanilla itself uses without a text')
    ap.add_argument('--build-vanilla', metavar='GAME', help="rebuild vanilla_loc.bin from the game's files")
    args = ap.parse_args()
    if args.build_vanilla:
        build_vanilla(args.build_vanilla)
        return 0
    findings, gaps, u = check(MOD, load_vanilla(), load_allow())
    if args.gaps:
        for where, key, why in sorted(gaps):
            print(f"{where}: note: vanilla has no text for '{key}' either [{why}]")
    for where, msg in sorted(findings):
        print(f'{where}: {msg}')
    for where, key, line in long_status(MOD, u.loc):
        print(f"{where}: note: status line '{key}' takes two lines in the outliner: {line}")
    print(f'check_loc: {len(u.need)} keys used, {len(u.loc)} English texts in the mod, {len(findings)} problem(s)')
    if findings:
        print('Add the text under localization/english/cwp/ (docs/agents/loc-style.md), or fix the name.')
    return 1 if findings else 0


if __name__ == '__main__':
    sys.exit(main())
