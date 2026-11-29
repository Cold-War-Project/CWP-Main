"""The economy rebuild's history chain (docs/economy-rebuild/CLAUDE.md section 5.5).

common/history/buildings and map_data/state_regions are generated: this driver exports both folders from a
pristine commit, applies every step in order, prints each step's totals, and writes the result into the mod.
Hand edits to those folders are lost at the next run: make them a step, or commit them to the pristine source.

Usage: python chain.py --mod <mod root> --pristine <commit> [--until <step>] [--dry]
The pristine commit is recorded in PROGRESS.md ("History chain"). Steps are listed in STEPS, in order.
"""
import argparse, io, os, shutil, subprocess, sys, tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FOLDERS = ['common/history/buildings', 'map_data/state_regions']

import conv_gdp_additions, conv_mines, conv_urban_center, gen_providers, conv_offices, conv_tourism_traits, conv_agri, conv_agri_water, conv_agri_org, conv_construction, conv_mechanization, conv_gdp_levels, conv_gdp_removals, conv_gdp_cuts
STEPS = [
    ('gdp_additions', conv_gdp_additions.run),   # phase 12b: researched 1946 additions (approved tags only), on the pristine names; first
    ('mines', conv_mines.run),   # phase 1: old mines to the four mine groups; process PMs remapped
    ('urban_center', conv_urban_center.run),   # phase 2: Urban Center retail jobs and deposits to building_retail
    ('providers', gen_providers.run),   # phase 3: 1946 hospitals, schools and police stations from demand (C6)
    ('offices', conv_offices.run),   # phase 5: skyscrapers to office blocks (levels x4), 1946 landmark towers
    ('tourism_traits', conv_tourism_traits.run),   # phase 5: natural-beauty and heritage state traits (FP 15.2)
    ('agri', conv_agri.run),   # phase 7a: farm mechanization remap; chemical-plant capacity to fertilizer plants
    ('agri_water', conv_agri_water.run),   # phase 7b: 1946 irrigation, Irrigation Works entries, irrigation caps
    ('agri_org', conv_agri_org.run),   # phase 7e: Farm Organization PMs by 1946 land law; small-farm mechanization twins
    ('construction', conv_construction.run),   # phase 12b round 3 A: construction inputs at most 3% of other value added
    ('mechanization', conv_mechanization.run),   # phase 12 L2: Labor-Saving Mechanization where labour is used up and GDP short
    ('gdp_levels', conv_gdp_levels.run),   # phase 12 (L3): 1946 building levels per country towards Maddison 1946 GDP
    ('construction_after', conv_construction.run_after),   # round 3 A again: L3 lowered the other value added of the countries it cut
    ('gdp_removals', conv_gdp_removals.run),   # phase 12b round 3 B: approved single-entry removals in the too-rich countries
    ('gdp_cuts', conv_gdp_cuts.run),   # phase 12b round 3 H: researched cuts of multi-level entries (approved tags only); last
]

def export(mod, commit, dest):
    if os.path.exists(dest): shutil.rmtree(dest)
    os.makedirs(dest)
    data = subprocess.run(['git', '-C', mod, 'archive', '--format=tar', commit] + FOLDERS, capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as tf:
        tf.extractall(dest)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mod', required=True); ap.add_argument('--pristine', required=True)
    ap.add_argument('--until'); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    if a.dry: os.environ['CWP_CHAIN_DRY'] = '1'   # steps that keep a record in the repo skip it (gdp_levels)
    work = os.path.join(HERE, 'out', 'work')
    export(a.mod, a.pristine, work)
    conv_urban_center.PRISTINE = a.pristine
    conv_agri.PRISTINE = a.pristine
    conv_agri_org.PRISTINE = a.pristine
    conv_gdp_additions.PRISTINE = a.pristine
    print(f'pristine {a.pristine} exported to {work}')
    # outputs one step leaves for a later one: never read a stale copy (review 2026-11-29)
    stale = os.path.join(HERE, 'out', 'mech_tags.json')
    if os.path.exists(stale): os.remove(stale)
    for name, fn in STEPS:
        print(f'== step {name}')
        fn(work, a.mod)
        if name == a.until: break
    for folder in FOLDERS:
        src = os.path.join(work, folder)
        for f in sorted(os.listdir(src)):
            s, d = os.path.join(src, f), os.path.join(a.mod, folder, f)
            new = open(s, 'rb').read().replace(b'\r\n', b'\n')
            # keep the working copy's line endings (git normalises them; a checkout on Windows has CRLF)
            if os.path.exists(d) and b'\r\n' in open(d, 'rb').read(8192):
                new = new.replace(b'\n', b'\r\n')
            if not os.path.exists(d) or open(d, 'rb').read() != new:
                print(f'{"(dry) would write" if a.dry else "write"} {folder}/{f}')
                if not a.dry: open(d, 'wb').write(new)

if __name__ == '__main__':
    main()
