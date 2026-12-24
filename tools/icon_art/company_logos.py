"""Company logos: one enamel badge per company type (256x256), drawn from company_logos.tsv.

  python3 company_logos.py --add              add a row for every company type that has none (then edit the row to taste)
  python3 company_logos.py <game-icons> [key ...]   draw all badges, or only the named ones, and point the icon lines at them

A row whose company is not in the mod yet is drawn all the same, for firms still on another branch.
The tsv columns are key, name, glyph, shape, pattern, field, second, metal, font. A generic company has an empty name.
The badges are the mod's own designs: never copy a firm's real emblem (no lions for Peugeot, no shell for Shell).
"""
import csv,glob,hashlib,os,re,subprocess,sys
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
import glyph_icons as G
import sources
from to_dds import save

HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE))
TABLE=f'{HERE}/company_logos.tsv'; OUT='gfx/interface/icons/company_icons/cwp/'
COLUMNS='key name glyph shape pattern field second metal font'.split()
N=1024                                                # drawn at 4x
METAL={'gold':((250,222,150),(150,106,44)),'silver':((236,238,240),(122,128,136)),'bronze':((232,184,138),(120,72,40))}
SHAPES=['round','shield','gear','hexagon','oval','diamond','square','banner','octagon']
PATTERNS=['plain','ring','stripe','split','rays']
FIELDS=[('#7c1f1f','#c9a35a'),('#1f3f6e','#c9d4de'),('#1f5a40','#d8c58a'),('#2b2b30','#b8803a'),('#8a4b16','#ecd9a8'),('#1c5a66','#dfe3d2'),('#4d2a5c','#d9b8d0'),('#5b6a24','#e6dba6'),('#3b4a57','#d98a3c'),('#8c2f4b','#ead0c0')]
FONTS={'sans':'Inter Display:bold','serif':'Caladea:bold','plain':'Carlito:bold'}
# default glyph for a company whose table row does not exist yet: by its first building type
GLYPHS=dict(l.split() for l in '''wheat_farm wheat
rye_farm wheat
maize_farm corn
rice_farm bowl-of-rice
millet_farm grain-bundle
livestock_ranch bull-horns
fishing_wharf fishing-boat
coffee_plantation coffee-beans
tea_plantation teapot-leaves
tobacco_plantation cigar
sugar_plantation sugar-cane
banana_plantation banana-bunch
cotton_plantation cotton-flower
vineyard grapes
logging_camp circular-sawblade
paper_manufactories papers
coal_mine coal-wagon
iron_mine war-pick
ferroalloy_mine war-pick
copper_mine mine-wagon
lead_mine mine-wagon
bauxite_mine mine-truck
sulfur_mine minerals
gold_mine gold-stack
uranium_mine nuclear
rare_earth_elements_mine crystal-cluster
lithium_mine battery-pack
oil_rig oil-rig
oil_platform oil-rig
natural_gas_well flame
oil_refineries oil-drum
plastic_refineries plastic-duck
biofuel_refineries fuel-tank
chemical_plants round-bottom-flask
explosives_industry dynamite
synthetics_plant molecule
pharmaceutical_industry medicine-pills
steelworks melting-metal
aluminum_refinery metal-bar
cement_plants brick-wall
glassworks wine-glass
tool_manufactories gears
consumer_electronics_manufactories tv
electronic_components_manufactories light-bulb
semiconductor_fabs processor
computer_manufactories server-rack
telecommunications rotary-phone
automobile_manufactories steering-wheel
motor_industry gears
aircraft_manufactories jet-fighter
shipyard ship-bow
small_arms_manufactories lee-enfield
munitions_plants artillery-shell
tank_factory tank
food_industry opened-food-can
beverage_industries beer-bottle
textile_manufactories sewing-machine
furniture_manufactories wooden-chair
banks bank
skyscraper modern-city
media_industry film-projector
hotels bed-lamp
railway steam-locomotive
airport commercial-airplane
combustion_plant electric
hydroelectric_power_plant dam
nuclear_power_plant nuclear-plant
construction_sector crane'''.split('\n'))

def rgb(h): return np.float32([int(h[i:i+2],16) for i in (1,3,5)])
def picture(draw):
    im=Image.new('L',(N,N)); draw(ImageDraw.Draw(im)); return np.asarray(im).astype(np.float32)/255
def ngon(n,r,turn=0,cx=N/2,cy=N/2): return [(cx+r*np.sin(2*np.pi*(i/n)+turn),cy-r*np.cos(2*np.pi*(i/n)+turn)) for i in range(n)]
def shape_mask(shape):
    c=N/2; r=N*.455
    if shape=='round': return picture(lambda d:d.ellipse((c-r,c-r,c+r,c+r),fill=255))
    if shape=='oval': return picture(lambda d:d.ellipse((c-N*.48,c-N*.37,c+N*.48,c+N*.37),fill=255))
    if shape=='hexagon': return soften(picture(lambda d:d.polygon(ngon(6,N*.49),fill=255)),18)
    if shape=='octagon': return soften(picture(lambda d:d.polygon(ngon(8,N*.49,np.pi/8),fill=255)),14)
    if shape=='diamond': return soften(picture(lambda d:d.polygon(ngon(4,N*.485),fill=255)),16)
    if shape=='square': return picture(lambda d:d.rounded_rectangle((c-N*.42,c-N*.42,c+N*.42,c+N*.42),N*.11,fill=255))
    if shape=='gear':
        teeth=[(c+(r*(1.03 if (i//2)%2 else .93))*np.sin(2*np.pi*i/48),c-(r*(1.03 if (i//2)%2 else .93))*np.cos(2*np.pi*i/48)) for i in range(48)]
        return soften(picture(lambda d:d.polygon(teeth,fill=255)),6)
    if shape=='banner': return soften(picture(lambda d:d.polygon([(c-N*.40,N*.05),(c+N*.40,N*.05),(c+N*.40,N*.95),(c,N*.84),(c-N*.40,N*.95)],fill=255)),14)
    t=np.linspace(0,1,40); side=[(c+N*.41*(1-u**2.6),N*(.42+.53*u)) for u in t]          # shield
    pts=[(c-N*.41,N*.07),(c+N*.41,N*.07)]+side+[(2*c-x,y) for x,y in side[::-1]]
    return soften(picture(lambda d:d.polygon(pts,fill=255)),14)
def soften(m,k): return np.clip((cv2.GaussianBlur(m,(0,0),k)-.5)*k*1.2+.5,0,1)          # rounds the corners
def inset(m,px): return np.clip(cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5)-px+.5,0,1)
def metal_fill(name):
    a,b=(np.float32(c) for c in METAL[name]); y,x=np.mgrid[0:N,0:N].astype(np.float32)/N
    t=np.clip(.75*y+.35*x-.05+.10*np.sin((x+y)*9),0,1)[...,None]; return a*(1-t)+b*t
def relief(m,width,strength):
    "light from the upper left on a raised shape"
    h=cv2.GaussianBlur(m,(0,0),width); return np.clip((cv2.Sobel(h,cv2.CV_32F,0,1)+.6*cv2.Sobel(h,cv2.CV_32F,1,0))*strength,-.5,.5)[...,None]
def over(base,colour,m): return base*(1-m[...,None])+colour*m[...,None]
def raise_metal(img,m,name,width=5,strength=3.2,shadow=.55):
    s=np.roll(cv2.GaussianBlur(m,(0,0),9),(10,6),(0,1)); img=img*(1-shadow*np.clip(s,0,1)*(1-m))[...,None]
    e=relief(m,width,strength); return over(img,np.clip(metal_fill(name)*(1+e)+np.maximum(e,0)*50,0,255),m)
def pattern_mask(kind):
    c=N/2
    if kind=='ring': return picture(lambda d:d.ellipse((c-N*.34,c-N*.34,c+N*.34,c+N*.34),fill=255))
    if kind=='stripe': return picture(lambda d:d.polygon([(0,N*.80),(N*.80,0),(N*1.12,0),(0,N*1.12)],fill=255))
    if kind=='split': return picture(lambda d:d.rectangle((c,0,N,N),fill=255))
    if kind=='rays': return picture(lambda d:[d.polygon([(c,c),*[(c+N*np.sin(a),c-N*np.cos(a)) for a in (2*np.pi*i/12,2*np.pi*(i+.5)/12)]],fill=255) for i in range(12)])
    return np.zeros((N,N),np.float32)
def script(text):
    "font for names outside the Latin and Cyrillic alphabets"
    if re.search('[\u0600-\u06ff]',text): return 'DejaVu Sans:bold'
    if re.search('[\u3000-\u9fff\uac00-\ud7af]',text): return 'WenQuanYi Zen Hei'
def font(kind,size,text=''):
    want=script(text) or ('Inter Display:bold' if re.search('[\u0400-\u04ff]',text) else FONTS[kind])
    f,family=subprocess.run(['fc-match','-f','%{file}|%{family}',want],capture_output=True,text=True).stdout.split('|')
    if want.split(':')[0] not in family: raise SystemExit(f'font {want} is not installed')
    return ImageFont.truetype(f,size)
def text_mask(text,kind,width,height,y):
    cap=text if script(text) else 'H'; f=font(kind,200,text); l,t,r,b=f.getbbox(text); k=min(width/(r-l),height*(1.25 if script(text) else 1)/(f.getbbox(cap)[3]-f.getbbox(cap)[1]),height*1.25/(b-t)); f=font(kind,int(200*k),text)
    return picture(lambda d:d.text((N/2,y),text,font=f,fill=255,anchor='mm'))
def glyph_mask(name,icons,box,cy):
    m=G.mask(G.find(icons,name),N); ys,xs=np.where(m>.3); m=m[ys.min():ys.max()+1,xs.min():xs.max()+1]; k=min(box*1.18/m.shape[1],box/m.shape[0])
    m=cv2.resize(m,(round(m.shape[1]*k),round(m.shape[0]*k)),interpolation=cv2.INTER_AREA); o=np.zeros((N,N),np.float32)
    y=round(cy-m.shape[0]/2); x=(N-m.shape[1])//2; o[y:y+m.shape[0],x:x+m.shape[1]]=m; return o
def badge(row,icons):
    outer=shape_mask(row['shape']); inner=inset(outer,46); field,second=rgb(row['field']),rgb(row['second'])
    y,x=np.mgrid[0:N,0:N].astype(np.float32)/N; img=np.zeros((N,N,3),np.float32)
    lum=field@np.float32([.3,.59,.11]); tint=field*.72+(second if lum<90 else field*.5)*.28   # pattern: a second tone of the field, so the glyph stays readable
    enamel=over(np.broadcast_to(field,(N,N,3)),tint,pattern_mask(row['pattern']))
    enamel=enamel*(1.22-.55*y)[...,None]+38*np.exp(-(((x-.34)/.30)**2+((y-.22)/.16)**2))[...,None]
    rng=np.random.default_rng(int(hashlib.md5(row['key'].encode()).hexdigest()[:8],16)); n=cv2.resize(rng.normal(0,1,(N//8,N//8)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC); enamel=enamel*(1+.022*n[...,None])
    img=raise_metal(img,outer,row['metal'],9,2.6,0); edge=np.clip(cv2.GaussianBlur(1-inner,(0,0),16)*1.1,0,.75); img=over(img,enamel*(1-edge)[...,None],inner)
    line=inset(outer,66)-inset(outer,74); img=over(img,metal_fill(row['metal'])*.9,np.clip(line,0,1)*.8)
    name=row['name']; oval=row['shape']=='oval'; tight=row['shape'] in('diamond','hexagon')
    if name:
        cy,bh=(N*.70,N*.15) if not tight else (N*.665,N*.145)
        if oval: cy,bh=N*.665,N*.135
        band=picture(lambda d:d.rounded_rectangle((N*.03,cy-bh/2,N*.97,cy+bh/2),N*.022,fill=255)); face=inset(band,13)
        g=glyph_mask(row['glyph'],icons,N*(.34 if oval else .40),N*(.385 if oval else .375 if not tight else .365))
        img=raise_metal(img,g,row['metal'])
        img=raise_metal(img,band,row['metal'],6,3); img=over(img,np.broadcast_to(field*.32+np.float32([10,9,8]),(N,N,3)),face)
        img=raise_metal(img,text_mask(name,row['font'],N*.85,bh*.62,cy),row['metal'],2.5,2.2,.4); outer=np.maximum(outer,band)
    else: img=raise_metal(img,glyph_mask(row['glyph'],icons,N*(.46 if oval or tight else .54),N*(.52 if row['shape']!='shield' else .47)),row['metal'])
    shadow=np.roll(cv2.GaussianBlur(outer,(0,0),14),10,0)*.6; al=outer+shadow*(1-outer); img=img*outer[...,None]              # premultiplied
    out=cv2.resize(np.dstack([img,al*255]),(256,256),interpolation=cv2.INTER_AREA); out[...,:3]/=np.maximum(out[...,3:]/255,1e-3)
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8),'RGBA')

def company_types():
    "key -> (file, building types)"
    d={}
    for f in sorted(glob.glob(f'{ROOT}/common/company_types/*.txt')):
        for m in re.finditer(r'^(company_\w+)\s*=\s*\{(.*?)^\}',open(f,encoding='utf-8-sig',newline='').read(),re.M|re.S):
            b=re.search(r'building_types\s*=\s*\{(.*?)\}',m[2],re.S); d[m[1]]=(f,re.findall(r'building_(\w+)',re.sub('#.*','',b[1])) if b else [])
    return d
def table():
    if not os.path.exists(TABLE): return {}
    return {r['key']:r for r in csv.DictReader(open(TABLE,encoding='utf-8'),delimiter='\t')}
def write(rows):
    with open(TABLE,'w',encoding='utf-8',newline='') as o: w=csv.DictWriter(o,COLUMNS,delimiter='\t',lineterminator='\n'); w.writeheader(); w.writerows(rows.values())
def default_row(key,buildings):
    h=hashlib.md5(key.encode()).digest(); field,second=FIELDS[h[0]%len(FIELDS)]; generic=key.startswith('company_cwp_basic_'); names={}
    for f in glob.glob(f'{ROOT}/localization/english/**/*.yml',recursive=True): names.update(re.findall(r'^\s*('+key+r'):\d*\s+"(.*)"',open(f,encoding='utf-8-sig').read(),re.M))
    name='' if generic else re.sub(r'\b(company|corporation|co|inc|ltd|limited|works|group|the)\b\.?','',names.get(key,key[8:].replace('cwp_','').replace('_',' ')),flags=re.I); name=' '.join(name.split()).upper()
    return dict(key=key,name=name,glyph=next((GLYPHS[b] for b in buildings if b in GLYPHS),'factory'),shape=SHAPES[h[1]%len(SHAPES)],pattern=PATTERNS[h[2]%len(PATTERNS)],field=field,second=second,metal=list(METAL)[h[3]%3],font=list(FONTS)[h[4]%3])
def point_icon(key,path,icon=None):
    "set the icon line of an object; keeps BOM and line endings"
    icon=icon or f'{OUT}{key}.dds'
    with open(path,encoding='utf-8',newline='') as f: t=f.read()
    new,n=re.subn(r'(^\ufeff?(?:\w+:)?'+key+r'\s*=\s*\{(?:(?!^\}|^\S).)*?^\s+icon\s*=\s*)"[^"]*"',lambda m:f'{m[1]}"{icon}"',t,count=1,flags=re.M|re.S)
    if not n: raise SystemExit(f'{key} has no icon line in {path}: add one with any path and run this again')
    if new!=t:
        with open(path,'w',encoding='utf-8',newline='') as f: f.write(new)
def job(a): row,icons=a; save(badge(row,icons),f'{ROOT}/{OUT}{row["key"]}.dds')
if __name__=='__main__':
    types,rows=company_types(),table()
    if sys.argv[1:]==['--add']:
        new=[k for k in types if k not in rows]; rows.update({k:default_row(k,types[k][1]) for k in new}); write(rows); print(len(new),'rows added:',*new)
    else:
        from concurrent.futures import ProcessPoolExecutor
        icons,keys=sys.argv[1],sys.argv[2:] or list(rows); os.makedirs(f'{ROOT}/{OUT}',exist_ok=True)
        with ProcessPoolExecutor() as p: list(p.map(job,[(rows[k],icons) for k in keys]))
        sources.replace([r for k in keys for r in sources.glyph_rows(f'{OUT}{k}.dds',rows[k]['glyph'],icons)],[f'{OUT}{k}.dds' for k in keys])
        for k in keys:
            if k in types: point_icon(k,types[k][0])
        print(len(keys),'badges drawn; no row yet:',*[k for k in types if k not in rows])
