"""Building icons from the list in photo_options.json, "buildings": fetches the photo, draws the icon, installs it.

  python3 building_icons.py <icon name> ...     e.g. building_icons.py wheat_farm

An entry needs "photo" (file title on Wikimedia Commons, openly licensed) and "buildings" (the building keys that show the icon).
Optional: "crop" (cx, cy, size as fractions), "object" (goods/x, invention/x, event/x, or own/x for a PNG in own/), "scale" of the object, "warm" and "tint" (colour washed over the scene),
"light" (day, evening, grey, morning; otherwise taken from the name), "sky" (how far the photo's sky may vary and still be replaced by a painted one, 10 if absent, 0 keeps it), "sky_low" (lowest point of the sky, fraction of the height), "blue_sky" (true: everything blue that joins the top is sky), "fine" (true: weaker brush, for lattice, masts and blades).
The icon line of each building, the source row and the credits are updated as well."""
import glob,html,json,os,re,sys,time,zlib,urllib.error,urllib.parse,urllib.request
import numpy as np
from PIL import Image
import building_icon,sources
from scene_paint import SKIES
from to_dds import save
ROOT=sources.ROOT; ICONS='gfx/interface/icons/'; CACHE=os.environ.get('ICON_CACHE','/tmp/icon_photos')
OPTIONS=json.load(open(f'{os.path.dirname(os.path.abspath(__file__))}/photo_options.json',encoding='utf-8'))['buildings']
OBJECT={'goods':'goods_icons','invention':'invention_icons','event':'event_icons','own':'../../../tools/icon_art/own'}
def get(url):
    for _ in range(8):
        try: return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'cwp-icon-fetcher/1.0'}),timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            time.sleep(float(e.headers.get('Retry-After') or 5)+1)            # one request at a time, wait when asked
    raise SystemExit('still refused: '+url)
def information(titles,width=960):
    "title -> imageinfo; 50 titles per request"
    out={}
    for i in range(0,len(titles),50):
        q=dict(action='query',format='json',titles='|'.join('File:'+t for t in titles[i:i+50]),prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=width)
        r=json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(q)))['query']
        for p in r['pages'].values():
            if 'imageinfo' in p: out[p['title'].removeprefix('File:')]=p['imageinfo'][0]
    small=[n for n,i in out.items() if width>500 and i.get('width',0)>500 and '/thumb/' not in i.get('thumburl','')]
    if small: out.update(information(small,500))            # smaller than 960: whole originals are rationed to a few per ten minutes, scaled copies are not
    return out
def photo(title,info):
    os.makedirs(CACHE,exist_ok=True); path=f'{CACHE}/{re.sub(r"[^A-Za-z0-9]+","_",title)}'
    if not os.path.exists(path):
        data=get((info.get('thumburl') or info['url']).split('?')[0]); open(path,'wb').write(data)
    return Image.open(path).convert('RGB')
def wash(im,colour):
    a=np.asarray(im).astype(np.float32); c=np.float32([int(colour[i:i+2],16) for i in (1,3,5)]); g=a.mean(-1,keepdims=True)/150
    return Image.fromarray(np.clip(a*.35+c*g*.65,0,255).astype(np.uint8))
def draw(name,o,im):
    seed=zlib.crc32(name.encode()); look=dict(seed=seed%9999,light=o.get('light') or list(SKIES)[seed%len(SKIES)],tolerance=o.get('sky',10),low=o.get('sky_low',.8),blue=o.get('blue_sky',False),fine=o.get('fine',False))
    if o.get('tint'): im=wash(im,o['tint'])
    ob=o.get('object')
    if ob: kind,name=ob.split('/'); ob=Image.open(f'{ROOT}/{ICONS}{OBJECT[kind]}/{name}'+('.png' if kind=='own' else '.dds')).convert('RGBA')
    return building_icon.compose(building_icon.background(im,o.get('crop'),o.get('warm',.12),**look),ob,o.get('scale',.6))
def point_icon(building,icon):
    for f in glob.glob(f'{ROOT}/common/buildings/*.txt'):
        with open(f,encoding='utf-8',newline='') as h: t=h.read()
        new,n=re.subn(r'(^\ufeff?'+building+r'\s*=\s*\{(?:(?!^\}).)*?^\s*icon\s*=\s*)"[^"]*"',lambda m:f'{m[1]}"{icon}"',t,count=1,flags=re.M|re.S)
        if n:
            if new!=t:
                with open(f,'w',encoding='utf-8',newline='') as h: h.write(new)
            return
    raise SystemExit('no icon line found for '+building)
def source_row(file,title,info):
    x=info['extmetadata']; field=lambda n: ' '.join(html.unescape(re.sub('<[^>]+>','',x.get(n,{}).get('value') or '')).split())
    licence=field('LicenseShortName')
    if not sources.allowed(licence): raise SystemExit(f'{title}: licence {licence} is not one we use')
    author=re.sub(r'\s*https?://\S+','',field('Artist')); author=re.sub(r'^No machine-readable author provided\. (.*?)(~commonswiki)? assumed.*',r'\1',author); author=re.sub(r'\s*\(talk\)','',re.sub(r'^(Unknown( author)?)\1',r'\1',author),flags=re.I)
    return [file,title,author or 'unknown',licence,field('LicenseUrl').replace('http:','https:') or 'https://creativecommons.org/publicdomain/mark/1.0/',info['descriptionurl'],'background: repainted, sky replaced, framed']
def job(n): o=OPTIONS[n]; save(draw(n,o,photo(o['photo'],{})),f'{ROOT}/{ICONS}building_icons/{n}.dds')
if __name__=='__main__':
    names=sys.argv[1:]; info=information(sorted({OPTIONS[n]['photo'] for n in names}))
    absent=[OPTIONS[n]['photo'] for n in names if OPTIONS[n]['photo'] not in info]
    if absent: raise SystemExit('not on Wikimedia Commons under exactly this title: '+'; '.join(absent))
    rows=[source_row(f'{ICONS}building_icons/{n}.dds',OPTIONS[n]['photo'],info[OPTIONS[n]['photo']]) for n in names]     # stops on a licence we do not use, before anything is written
    for n in names: photo(OPTIONS[n]['photo'],info[OPTIONS[n]['photo']])          # one download at a time
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor() as p: list(p.map(job,names))
    files=[r[0] for r in rows]; kept=[r for r in sources.rows() if r[0] in files and r[6].startswith('object') and OPTIONS[names[files.index(r[0])]].get('object')]     # the source of the object itself
    sources.replace(rows+kept)
    for n,file in zip(names,files):
        for b in OPTIONS[n]['buildings']: point_icon(b,file)
    print(len(names),'icons drawn')
