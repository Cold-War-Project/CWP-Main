"""Keeps gfx/interface/icons/icon_sources.csv and the icon block of credits.txt in step with the icons.

python3 sources.py    rewrites the credits block from icon_sources.csv (the other tools call it themselves)"""
import collections,csv,os,re
import glyph_icons
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TABLE=f'{ROOT}/gfx/interface/icons/icon_sources.csv'
OPEN=('Public domain','CC0','No restrictions','Attribution','CC BY 1','CC BY 2','CC BY 3','CC BY 4','CC BY-SA','PDM')          # not NC or ND
def allowed(licence): return licence.startswith(OPEN) and not re.search(r'\bNC\b|\bND\b|non.?commercial|no.?deriv',licence,re.I)
def glyph_rows(file,glyph,icons,changes='recoloured, embossed, resized'):
    "rows for the game-icons.net glyphs in a glyph spec; the mod's own glyphs need none"
    out=[]
    for g in glyph.split('+')[-1].split('&'):
        if g.startswith('own/'): continue
        artist,name=glyph_icons.find(icons,g)[:-4].split('/')[-2:]
        out.append([file,name,artist.replace('-',' ').title(),'CC BY 3.0','https://creativecommons.org/licenses/by/3.0/',f'https://game-icons.net/1x1/{artist}/{name}.html',changes])
    return out
def rows():
    with open(TABLE,encoding='utf-8',newline='') as f: return [r for r in csv.reader(f) if r]
def replace(new,files=()):
    "swap in the rows of every file named in new, and drop those of the other files, which were redrawn without outside art"
    files={r[0] for r in new}|set(files); old=rows()
    with open(TABLE,'w',encoding='utf-8',newline='') as f: w=csv.writer(f,lineterminator='\n'); w.writerow(old[0]); w.writerows(sorted([r for r in old[1:] if r[0] not in files]+new))
    credits()
def credits():
    path=f'{ROOT}/credits.txt'
    with open(path,encoding='utf-8-sig',newline='') as f: text=f.read()
    nl='\r\n' if '\r\n' in text else '\n'; start=text.index('$TITLE_PROJECT_ICON_SOURCES$'); end=text.index('$HEADER_PROJECT_LEADS$')
    glyphs=collections.defaultdict(set); photos=collections.defaultdict(set)
    for _,title,author,licence,_,page,_ in rows()[1:]:
        if 'game-icons.net' in page: glyphs[author].add(title)
        elif licence.startswith('CC BY') or licence=='Attribution': photos[author].add((title.rsplit('.',1)[0].replace('_',' '),licence))
    block=['$TITLE_PROJECT_ICON_SOURCES$','Production method, mobilization option, law, institution and treaty icons and the emblems on the drawn company badges from https://game-icons.net, recoloured, embossed and resized. Licence: CC BY 3.0, https://creativecommons.org/licenses/by/3.0/','Full list with sources: gfx/interface/icons/icon_sources.csv']
    block+=[f'{a}: '+', '.join(sorted(v)) for a,v in sorted(glyphs.items(),key=lambda x:(-len(x[1]),x[0]))]
    block+=['The logos of real companies are trademarks of their owners and are shown only to name those companies. Each one\'s source is in gfx/interface/icons/icon_sources.csv; most come from https://commons.wikimedia.org, set on a sign, aged and resized, and those under a CC licence are credited below.']
    block+=['Technology, building, goods, state trait and journal entry icons from photographs on https://commons.wikimedia.org, cut out or cropped, recoloured and resized; building icons are also repainted, most with a new sky. The licence texts are at https://creativecommons.org/licenses/. Our versions of CC BY-SA pictures are under the same licence. Public domain and CC0 pictures are listed in gfx/interface/icons/icon_sources.csv.']
    block+=[f'{a}: '+'; '.join(f'"{t}" ({l})' for t,l in sorted(v)) for a,v in sorted(photos.items(),key=lambda x:x[0].lower())]
    with open(path,'w',encoding='utf-8-sig',newline='') as f: f.write(text[:start]+nl.join(block)+nl*2+text[end:])
if __name__=='__main__': credits()
