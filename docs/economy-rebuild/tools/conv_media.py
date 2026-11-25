"""Phase 5 (build spec 7, decision O2): rename the good `media` to `entertainment` and `popneed_media` to
`popneed_entertainment`. `building_media_industry`, `bg_media`, `pmg_base_media_industry`, `pm_home_media_devices`
and the tech `home_media_devices` keep their keys [default, spec O2].

Only key uses are rewritten (the inventory of 2026-11-25 found 26 in game files, 90 buy-package lines and 10 text
lines). The icon file stays media.dds until art exists. Idempotent: a second run changes nothing.
common/buy_packages is written by gen_buy_packages.py from the pristine commit and is not touched here.
Usage: python conv_media.py --mod <mod root> [--dry]
"""
import argparse, os, re

FILES = {
    'common/goods/00_goods.txt': [(r'(?m)^media = \{', 'entertainment = {')],
    'common/pop_needs/00_pop_needs.txt': [(r'\bpopneed_media\b', 'popneed_entertainment'),
                                          (r'(?m)^(\s*(?:default|goods) = )media(?=[ \t]*\r?$)', r'\1entertainment')],
    'common/production_methods/06_urban.txt': [(r'\bgoods_output_media_add\b', 'goods_output_entertainment_add'),
                                               (r'\(media ', '(entertainment ')],
    'common/modifier_type_definitions/cwp_goods_modifier_types.txt': [(r'\bgoods_(input|output)_media_(add|mult)\b', r'goods_\1_entertainment_\2'),
                                                                      (r'(?m)^# Media(?=[ \t]*\r?$)', '# Entertainment')],
    'common/ai_strategies/01_admin_strategies.txt': [(r'(?m)^(\s*)media(\s*=\s*\{\s*stance\b)', r'\1entertainment\2')],
    'common/cultures/cwp_black_american_cultures.txt': [(r'(obsessions\s*=\s*\{[^}]*?)(?<![\w])media(?![\w])', r'\1entertainment')],
    'common/customizable_localization/ip3_custom_loc.txt': [(r'\bg:media\b', 'g:entertainment')],
    'common/scripted_buttons/zz_vanilla_scripted_buttons.txt': [(r'\bg:media\b', 'g:entertainment')],
    'common/scripted_triggers/zz_vanilla_scripted_triggers.txt': [(r'\bg:media\b', 'g:entertainment')],
    'gui/cwp_goods_texticons.gui': [(r'(?m)^(\s*icon = )media(?=[ \t]*\r?$)', r'\1entertainment')],
    'localization/english/cwp/interface/cwp_missing_modifier_loc_l_english.yml': [
        (r'(?m)^(\s*)media:(\d*) "Media"', r'\1entertainment:\2 "Entertainment"'),
        (r'(?m)^(\s*)popneed_media:(\d*) "Media"', r'\1popneed_entertainment:\2 "Entertainment"')],
    'localization/english/cwp/modifiers/cwp_goods_io_modifiers_l_english.yml': [
        (r'(?m)^(\s*goods_(?:input|output))_media_((?:add|mult)(?:_desc)?:\d* ".*)$', r'\1_entertainment_\2'),
        (r'@media!\[Nbsp\]Media', '@entertainment![Nbsp]Entertainment')],
    # generated files: the generator is changed instead (gen_econ_passes.py GOODS), then rerun
    'docs/economy-rebuild/tools/gen_econ_passes.py': [(r"'media': \(16, 20\),\s*#[^\n]*", "'entertainment': (16, 20),")],
}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--mod', required=True); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    total = 0
    for rel, subs in FILES.items():
        p = os.path.join(a.mod, rel)
        raw = open(p, 'rb').read()
        bom = raw.startswith(b'\xef\xbb\xbf')
        t = raw[3 if bom else 0:].decode('utf-8')
        n = 0
        for pat, rep in subs:
            t, k = re.subn(pat, rep, t); n += k
        total += n
        print(f'{n:4d}  {rel}')
        if n and not a.dry:
            open(p, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + t.encode('utf-8'))
    print(f'{total} replacements')

if __name__ == '__main__':
    main()
