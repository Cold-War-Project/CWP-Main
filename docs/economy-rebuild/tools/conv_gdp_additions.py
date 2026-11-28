"""Chain step gdp_additions (phase 12b, GDP doc 12.1-12.2): researched 1946 building additions for countries the level
scaling (step gdp_levels) cannot reach, from gdp-calibration/proposals/proposal_<TAG>.md.

Runs FIRST, on the pristine history (the technology check alone reads the working tree's country histories, so a
later edit to a country history or to the starting technology packages changes which rows are skipped: round 3 E): the proposals name the pristine buildings and methods (iron, lead, copper, bauxite
and sulfur mines, skyscrapers, the old coal-mine methods), so the later steps convert the added levels exactly as they
convert the 1946 ones (conv_mines to the four mine groups, conv_offices to office blocks x4, conv_agri...), and
gdp_levels then plans on the history with the additions in it.

Only the countries listed in gdp-calibration/additions_approved.json ({"tags": [...], "all_services": false}) are applied: none until the
user approves (designs/phase12b_additions.md). The environment variable CWP_ADDITIONS_PREVIEW=all applies all six for a
`chain.py --dry` preview. The applier (gdp-calibration/apply_additions.py) keeps its rules: service_sectors only in
the major-city states (decision 'core + city services' of the offline copy, to be confirmed), levels merged into an
existing building of the same owner type, else a new create_building block.
"""
import json, os, re, subprocess, sys, tarfile, io, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
GDP = os.path.normpath(os.path.join(HERE, '..', 'gdp-calibration'))
ALL = ['HND', 'THA', 'SPA', 'YUG', 'WAU', 'ETH', 'PER', 'DAI', 'AFH', 'NEP', 'BUL', 'MYY', 'WPP', 'BUG',   # the preview: the 14 applied
       'VNZ', 'ECU', 'BOL', 'URU', 'LEB', 'HKN', 'PAL', 'ALB', 'GUA',   # round 3's nine (approved 2026-11-28)
       'CZH', 'HUN', 'ROM']   # round 3 G: commercial farms (not approved)
PRISTINE = None   # set by chain.py
# round 3 G: commercial-farm proposals sized by the commercial share of 1946 farming, not by a GDP gap; step gdp_levels
# scales these countries as it did before (the rule 'no L3 scaling up after additions' does not apply to them)
L3_FREE = {'CZH', 'HUN', 'ROM'}

def approved():
    """(tags, all_services): option (a) adds service_sectors only in the major-city states, (b) every proposed row"""
    if os.environ.get('CWP_ADDITIONS_PREVIEW') == 'all':
        return ALL, bool(os.environ.get('ADD_ALL_SERVICES'))
    p = os.path.join(GDP, 'additions_approved.json')
    try:
        d = json.load(open(p, encoding='utf-8')) if os.path.exists(p) and os.path.getsize(p) else {}
    except ValueError as e:
        raise SystemExit(f'gdp_additions: {p} is not valid JSON ({e})')
    return d.get('tags', []), bool(d.get('all_services'))

def l3_up():
    """may step gdp_levels scale the countries given additions up further? ("l3_up" in the approval file; default no)"""
    if os.environ.get('CWP_ADDITIONS_PREVIEW') == 'all':
        return bool(os.environ.get('ADD_L3_UP'))
    p = os.path.join(GDP, 'additions_approved.json')
    try:
        return bool(json.load(open(p, encoding='utf-8')).get('l3_up')) if os.path.exists(p) and os.path.getsize(p) else False
    except ValueError:
        return False

ADDED_HISTORY = os.path.join(HERE, 'out', 'additions_history')   # read by conv_urban_center.estimate (and so gen_providers)

def run(work, mod):
    if os.path.exists(ADDED_HISTORY): shutil.rmtree(ADDED_HISTORY)   # never a stale copy
    tags, all_services = approved()
    if not tags:
        print('  no approved additions (gdp-calibration/additions_approved.json): nothing to do'); return
    if os.environ.get('CWP_ADDITIONS_PREVIEW') and not os.environ.get('CWP_CHAIN_DRY'):
        raise SystemExit('gdp_additions: CWP_ADDITIONS_PREVIEW is for chain.py --dry only (it would write unapproved additions into the mod)')
    unknown = [t for t in tags if not os.path.exists(os.path.join(GDP, 'proposals', f'proposal_{t}.md'))]
    if unknown:
        raise SystemExit(f'gdp_additions: no proposal for {unknown} (gdp-calibration/proposals/proposal_<TAG>.md)')
    hist = os.path.join(work, 'common', 'history', 'buildings')
    # a model of the pristine mod: the proposals' buildings and methods exist there
    pm_dir = os.path.join(HERE, 'out', 'pristine_mod')
    if os.path.exists(pm_dir): shutil.rmtree(pm_dir)
    os.makedirs(pm_dir)
    # common and the state regions: researchers read the pristine caps here (BRIEF_12b.md rule 6); the review found it missing
    data = subprocess.run(['git', '-C', mod, 'archive', '--format=tar', PRISTINE, 'common', 'map_data/state_regions'], capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as tf: tf.extractall(pm_dir)
    model = os.path.join(HERE, 'out', 'model_pristine.json')
    env = dict(os.environ, HISTORY_DIR=os.path.join(pm_dir, 'common', 'history', 'buildings'), MODEL_OUT=model, GDP_MODEL=model,
               ADD_TAGS=','.join(tags))
    # 1946 technologies by tag, so rows the owner cannot build are skipped (launch 2026-11-28); read from the working tree,
    # which the game loads (round 3 E, user 2026-11-28: India's Telephone and Radio, Spain's Vacuum Tubes added there)
    import conv_agri
    conv_agri.PRISTINE = PRISTINE
    techs = os.path.join(HERE, 'out', 'owner_techs_1946.json')
    json.dump({k: sorted(v) for k, v in conv_agri.techs_by_tag(mod, worktree=True).items()}, open(techs, 'w', encoding='utf-8'))
    env['ADD_TECHS'] = techs
    # the working tree's databases only (what the game checks): a pristine name the later steps convert (skyscrapers to
    # office blocks) is not in them and is not checked; with the pristine databases too, Spain's skyscrapers and two
    # Yugoslav shipyards were skipped, which the game builds without complaint
    env['ADD_DB'] = os.path.abspath(mod)   # absolute: the applier runs in gdp-calibration/
    if not os.path.isdir(os.path.join(env['ADD_DB'], 'common', 'buildings')):
        raise SystemExit(f'gdp_additions: no common/buildings under {env["ADD_DB"]}')
    env.pop('ADD_ALL_SERVICES', None)
    if all_services: env['ADD_ALL_SERVICES'] = '1'
    def sh(args):
        r = subprocess.run([sys.executable] + args, cwd=GDP, env=env, capture_output=True, text=True)
        if r.returncode:
            print(r.stdout); print(r.stderr); raise SystemExit(f'gdp_additions: {args[0]} failed')
        return r.stdout.strip()
    sh(['model.py', pm_dir])
    print(f'  tags {",".join(tags)}; service_sectors: {"every proposed row (b)" if all_services else "major-city states only (a)"}')
    if 'WAU' in tags:
        # user 2026-11-28 (question 4): Dakar's economy, given to the Gambia in the history, moves to French West Africa first
        # (gdp-calibration/fix_ownership.py, as the offline copy did); the West African proposal's Senegal bank and oil-mill
        # rows, which would duplicate what moves, are trimmed to 0 in gdp-calibration/additions_trim.json
        tmp = os.path.join(HERE, 'out', 'before_dakar')
        if os.path.exists(tmp): shutil.rmtree(tmp)
        shutil.copytree(hist, tmp)
        print('  ' + sh(['fix_ownership.py', tmp, hist]).replace('\n', '\n  '))
    def total():
        return sum(int(x) for f in os.listdir(hist) for x in re.findall(r'\blevels?\s*=\s*(\d+)', open(os.path.join(hist, f), encoding='utf-8-sig').read()))
    before = total()
    print('  ' + sh(['apply_additions.py', hist]).replace('\n', '\n  '))
    print(f'  history building levels {before} -> {total()}')
    shutil.copytree(hist, ADDED_HISTORY)
