"""Law and institution icons from law_glyphs.txt.

  python3 law_icons.py <game-icons checkout> [key ...]

Draws every icon, or only the named ones, points the icon lines in common/laws and common/institutions at them and records the sources."""
import glob,os,re,sys
import glyph_icons,sources
from company_logos import point_icon
from to_dds import save
ROOT=sources.ROOT; FOLDER={'law':'gfx/interface/icons/law_icons/cwp/','institution':'gfx/interface/icons/institution_icons/cwp/'}; DATABASE={'law':'laws','institution':'institutions'}
SPEC=f'{os.path.dirname(os.path.abspath(__file__))}/law_glyphs.txt'
def path(key): kind,name=key.split('_',1); return f'{FOLDER[kind]}{name}.dds'
def job(a): i,key,glyph,icons=a; save(glyph_icons.render(glyph,key.split('_')[0],icons,i),f'{ROOT}/{path(key)}')
if __name__=='__main__':
    icons=sys.argv[1]; spec=dict(l.strip().split('|') for l in open(SPEC) if l.strip() and l[0]!='#'); keys=sys.argv[2:] or list(spec)
    for f in FOLDER.values(): os.makedirs(f'{ROOT}/{f}',exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor() as p: list(p.map(job,[(i,k,spec[k],icons) for i,k in enumerate(keys)]))
    sources.replace([r for k in keys for r in sources.glyph_rows(path(k),spec[k],icons)],[path(k) for k in keys])
    for k in keys:
        files=[f for f in glob.glob(f"{ROOT}/common/{DATABASE[k.split('_')[0]]}/*.txt") if re.search(rf'^\ufeff?(\w+:)?{k}\s*=\s*\{{',open(f,encoding='utf-8').read(),re.M)]
        if not files: raise SystemExit(f'{k} is not defined in common/{DATABASE[k.split("_")[0]]}')
        for f in files: point_icon(k,f,path(k))
    print(len(keys),'icons drawn')
