#!/usr/bin/env python3
"""Tooltips say who does what to whom, and until when. Read-only; exits 1 on a finding.

    python3 .claude/tools/check_tooltip_voice.py            # the whole mod, a few seconds
    python3 .claude/tools/check_tooltip_voice.py cwp_nuc    # only keys that start with this

Reads the mod's English text of every tooltip: keys used in custom_tooltip, tooltip or selected_tooltip, button
descriptions, and keys that end in _tt, _tooltip or _tt_<something>. Vanilla's own tooltips are not checked. It flags
  PASSIVE  a form of "to be" or "get" with a past participle ("has been released"): name who does it
  UNTIL    "while in force" and the like: say what ends the effect ("until we end the policy or the war ends")
  VAGUE    "strengthens", "weakens", "boosts"... in a text with no amount

It guesses from the words, so it misses participles without "to be" ("Elections held") and passives of rare verbs. A
wrong guess goes in .claude/tools/tooltip_voice_allow.txt, one "key  # reason" a line; a word that is an adjective
wherever tooltips use it goes in ADJECTIVES below. The rule: docs/agents/loc-style.md.
"""
import os
import re
import sys

import check_loc as cl

ALLOW = os.path.join(cl.HERE, 'tooltip_voice_allow.txt')
USES = re.compile(r'\b(?:custom_tooltip|custom_tooltip_no_bullet|tooltip|selected_tooltip)\s*=\s*'
                  r'(?:"?([\w.\-]+)"?|\{\s*text\s*=\s*"?([\w.\-]+))')
BUTTON = re.compile(r'\bdesc\s*=\s*"?([\w.\-]+)')
NAMES = re.compile(r'_(?:tt|tooltip)(?:_\w+)?$')

IRREGULAR = ('begun|bought|bound|broken|brought|built|burnt|caught|chosen|cut|done|drawn|driven|elected|fed|forbidden|'
             'fought|found|forgotten|given|granted|heard|held|hidden|hit|hurt|kept|known|laid|led|left|lent|let|lost|made|'
             'met|overrun|overthrown|paid|put|read|rebuilt|run|seen|sent|set|shot|shown|shut|sold|sought|spent|split|'
             'spread|stolen|struck|sung|sworn|taken|taught|thrown|told|torn|understood|undone|withdrawn|won|worn|written')
ADVERBS = r"(?:(?:not|no longer|also|only|still|already|now|never|both|all|fully|then|once|always|yet|again|\w+ly)\s+)*"
PASSIVE = re.compile(r"\b(?:is|are|was|were|be|been|being|gets?|got|isn't|aren't|wasn't|weren't)\s+" + ADVERBS +
                     r'(\w+ed|' + IRREGULAR + r')\b', re.I)
ADJECTIVES = {'outdated', 'devastated', 'embed', 'need', 'indeed', 'red', 'united', 'unsettled'}
UNTIL = re.compile(r'\b(?:while|as long as)\b[^.;:]{0,60}?\b(?:in force|active|in effect|under way)\b(?! of)|'
                   r'^While (?:in force|active|under way)', re.I)
VAGUE = re.compile(r'\b(?:strengthen|weaken|boost|bolster|hamper|speed|slow)s?\b', re.I)
DURATION = re.compile(r'\d+ (?:to \d+ )?(?:year|month|week|day)s?')
MARKUP = re.compile(r'\[[^\]]*\]|\$[^$]*\$|#!|#[A-Za-z_]+(?:;[^ ]*)?\s|@\w+!')


def tooltips(root, texts):
    keys = {k for k in texts if NAMES.search(k)}
    for folder in ('common', 'events', 'gui'):
        for ext in ('.txt', '.gui'):
            for path in cl.files(root, folder, ext):
                text = re.sub(r'#.*', '', cl.read(path))
                keys.update(a or b for a, b in USES.findall(text))
                if 'scripted_buttons' in path:
                    keys.update(BUTTON.findall(text))
    return keys & set(texts)


def judge(text, key=''):
    plain = re.sub(r'\s+', ' ', MARKUP.sub(lambda m: 'X' if m[0][0] in '[$' else '', text)).strip()
    out = [('PASSIVE', m[0]) for m in PASSIVE.finditer(plain) if m[1].lower() not in ADJECTIVES]
    if not key.endswith('_desc'):       # a button's description tells the story; its _tt line has the numbers
        out += [('UNTIL', m[0]) for m in UNTIL.finditer(plain)]
        if not re.search(r'\d', DURATION.sub('', plain)):
            out += [('VAGUE', m[0]) for m in VAGUE.finditer(plain)]
    return out


def allowed():
    if not os.path.exists(ALLOW):
        return set()
    return {line.split('#')[0].strip() for line in cl.read(ALLOW).splitlines()} - {''}


def check(root, prefix='', allow=frozenset()):
    texts = {}
    for path in cl.files(root, 'localization/english', '.yml'):
        for line in cl.read(path).splitlines():
            m = cl.LOC_LINE.match(line)
            if m:
                texts[m[1]] = m[2] if m[2] is not None else m[3]
    keys = sorted(k for k in tooltips(root, texts) if k.startswith(prefix))
    return len(keys), [(k, kind, words, texts[k]) for k in keys if k not in allow for kind, words in judge(texts[k], k)]


def main():
    prefix = sys.argv[1] if len(sys.argv) > 1 else ''
    count, found = check(cl.MOD, prefix, allowed())
    for key, kind, words, text in found:
        print('%-7s %s: "%s" in: %s' % (kind, key, words, text))
    print('check_tooltip_voice: %d tooltips, %d finding(s)' % (count, len(found)))
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main())
