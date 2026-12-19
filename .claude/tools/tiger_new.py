"""New vic3-tiger reports on a branch: what the branch adds over its CWP2 merge-base. Read-only, advisory.

    python3 .claude/tools/tiger_new.py --game <vanilla dir> [<branch or sha>] [--base <sha>] [--all-severities]

vic3-tiger (https://github.com/amtep/tiger, `cargo install vic3-tiger`) is a static validator for Victoria 3 mods.
Its tables are for game 1.13.x, and on CWP2 it prints about 22,000 reports (much of it missing vanilla art or
fields added since 1.13), so its whole-mod output is noise. Comparing the branch with its own base leaves only
what the branch introduced, which is short enough to read: in a trial on two 18 Dec branches it gave 91 and 130
new reports, among them unknown journal-entry fields, undefined media aliases and scopes that may not exist.
Treat every line as a lead to check against the modding guide reference, not as a verdict: a field that 1.15 added
shows as "unknown field" here. A clean result is not a test either; the game's error.log stays the acceptance test.

<vanilla dir> is a folder holding the game's `game/` text (common, events, gui, localization). In the cloud,
unpack /mnt/project-files/vanilla-1.15.3-text.tar.zst into <dir>/game; the script creates the empty
`clausewitz` and `jomini` folders tiger insists on. On Forge, pass the Steam install's `Victoria 3` folder.
Tiger's output quotes vanilla paths: keep it out of commits and GitHub comments.

Exit status: 0 no new errors, 1 new errors (warnings and lower never fail), 2 setup problem.
"""
import argparse
import collections
import json
import os
import shutil
import subprocess
import sys
import re
import tempfile

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ORDER = {'error': 0, 'warning': 1, 'untidy': 2, 'tips': 3}


def git(*args):
    return subprocess.run(['git', '-C', MOD, *args], capture_output=True, text=True, check=True).stdout.strip()


def tiger(game, tree):
    r = subprocess.run(['vic3-tiger', '--game', game, '--json', tree], capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        print(f'tiger_new: vic3-tiger failed on {tree}:\n{r.stderr[-2000:]}', file=sys.stderr)
        raise SystemExit(2)
    reports = collections.Counter()
    for x in json.loads(r.stdout):
        loc = x['locations'][0] if x.get('locations') else {}
        # Line numbers shift with any edit above, so a report is keyed by its text and the line's content instead.
        reports[(x.get('severity'), x.get('key'), x.get('message'), loc.get('path'), (loc.get('line') or '').strip(),
                 loc.get('linenr'))] += 1
    return reports


_vanilla_fields = {}


def known_in_vanilla(game, path, field):
    """True if vanilla 1.15 uses `field` as a key in the same folder: tiger's 1.13 tables just don't know it yet."""
    folder = os.path.dirname(path or '')
    root = os.path.join(game, 'game', folder)
    if folder not in _vanilla_fields:
        keys = set()
        for dirpath, _dirs, files in os.walk(root):
            for f in files:
                if f.endswith('.txt'):
                    try:
                        with open(os.path.join(dirpath, f), encoding='utf-8-sig', errors='replace') as fh:
                            keys.update(re.findall(r'(?m)^\s+([A-Za-z_][\w]*)\s*[?]?=', fh.read()))
                    except OSError:
                        pass
        _vanilla_fields[folder] = keys
    return field in _vanilla_fields[folder]


def version_noise(game, k):
    """Reports that only say tiger is older than 1.15, or that the cloud snapshot has no art."""
    sev, key, msg, path, _line = k[:5]
    m = re.match(r'unknown (?:field|token) `([^`]+)`', msg or '')
    if key == 'unknown-field' and m and known_in_vanilla(game, path, m.group(1)):
        return True
    no_gfx = not os.path.isdir(os.path.join(game, 'game', 'gfx'))
    if no_gfx and (key == 'missing-file' or (msg or '').startswith('media alias ')):
        return True
    return False


def strip_linenr(c):
    out = collections.Counter()
    for k, v in c.items():
        out[k[:5]] += v
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('ref', nargs='?', default='HEAD')
    ap.add_argument('--game', required=True)
    ap.add_argument('--base', help='compare with this commit instead of the merge-base with origin/CWP2')
    ap.add_argument('--all-severities', action='store_true', help='also list untidy and tips reports')
    a = ap.parse_args()
    if not shutil.which('vic3-tiger'):
        print('tiger_new: vic3-tiger is not on PATH (cargo install vic3-tiger)', file=sys.stderr)
        sys.exit(2)
    for d in ('clausewitz', 'jomini'):
        os.makedirs(os.path.join(a.game, d), exist_ok=True)
    if not a.base:   # a stale origin/CWP2 would list other threads' landed work as "new"
        subprocess.run(['git', '-C', MOD, 'fetch', '-q', 'origin', 'CWP2'], capture_output=True, timeout=300)
    sha = git('rev-parse', a.ref)
    base = a.base or git('merge-base', 'origin/CWP2', sha)
    if base == sha:
        print(f'tiger_new: {a.ref} is already in origin/CWP2, so there is nothing to compare; pass --base <sha>',
              file=sys.stderr)
        sys.exit(2)
    tmp = tempfile.mkdtemp(prefix='tiger-new-')
    trees = {}
    try:
        for name, rev in (('base', base), ('branch', sha)):
            trees[name] = os.path.join(tmp, name)
            git('worktree', 'add', '-q', '--detach', trees[name], rev)
        old = strip_linenr(tiger(a.game, trees['base']))
        new_full = tiger(a.game, trees['branch'])
    finally:
        for t in trees.values():
            subprocess.run(['git', '-C', MOD, 'worktree', 'remove', '--force', t], capture_output=True)
        shutil.rmtree(tmp, ignore_errors=True)
        subprocess.run(['git', '-C', MOD, 'worktree', 'prune'], capture_output=True)
    added = strip_linenr(new_full) - old
    noise = collections.Counter({k: v for k, v in added.items() if version_noise(a.game, k)})
    added -= noise
    linenr = {}
    for k in new_full:
        linenr.setdefault(k[:5], k[5])
    shown = [(k, v) for k, v in added.items() if a.all_severities or ORDER.get(k[0], 9) <= 1]
    shown.sort(key=lambda kv: (ORDER.get(kv[0][0], 9), kv[0][3] or '', linenr.get(kv[0]) or 0))
    print(f'tiger_new: {sha[:9]} vs base {base[:9]}: {sum(old.values())} reports on base, '
          f'{sum(added.values())} new on the branch ({sum(v for k, v in added.items() if k[0] == "error")} errors); '
          f'{sum(noise.values())} more dropped as tiger-1.13 or missing-art noise'
          + (' (no gfx folder: missing-file reports are hidden, so check new icon paths by hand)'
             if not os.path.isdir(os.path.join(a.game, 'game', 'gfx')) else ''))
    for (sev, key, msg, path, _line), n in shown:
        print(f'{sev:7} {path}:{linenr.get((sev, key, msg, path, _line)) or "?"}  [{key}] {msg}' + (f'  (x{n})' if n > 1 else ''))
    sys.exit(1 if any(k[0] == 'error' for k in added) else 0)


if __name__ == '__main__':
    main()
