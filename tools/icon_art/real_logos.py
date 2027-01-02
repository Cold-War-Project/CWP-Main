"""Company icons from the firms' real logos (256x256), lightly aged to sit beside the base game's own company logos.

  python3 real_logos.py <folder with originals> [key ...]     draw all, or only the named companies, set their icon lines and record the sources
  python3 real_logos.py --fetch <folder>                      download the originals that are missing (slow: Wikimedia rations downloads)

One row per firm in real_logos.tsv. `source` is a file name on Wikimedia Commons, `en:` + a file name on the English Wikipedia,
or `game:` + the name of one of the base game's historical company icons, which is then used as it is.
`look` is what the logo is put on:
  cut     the logo's own outline, as an enamelled or painted piece of metal (self-contained logos)
  sign    printed on an enamel sign    plate   raised on a metal plate    paper   printed on an aged label    panel   a clean modern sign (firms of the 1980s and later)
`shape` rect, round, oval, shield, diamond, pill; `ground` the colour of what it stands on (for plate: steel, brass, bronze, iron);
`ink` recolours the whole logo (a colour, or steel/brass/bronze for metal letters); `opts` are switches, see options().
"""
import csv,hashlib,os,re,subprocess,sys,time,urllib.error,urllib.parse,urllib.request
import cv2,numpy as np
from PIL import Image

HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE)); TABLE=f'{HERE}/real_logos.tsv'
OUT='gfx/interface/icons/company_icons/cwp/'; GAME='gfx/interface/icons/company_icons/historical_company_icons/'
COLUMNS='key source look shape ground ink opts author licence note'.split()
N=1024; M=940                                         # drawn at 4x; M is the widest an icon may be
METAL={'steel':((232,234,236),(116,122,130)),'brass':((244,216,146),(128,92,40)),'bronze':((214,160,112),(92,54,30)),'iron':((120,122,126),(48,49,54))}
GY,GX=np.mgrid[0:N,0:N].astype(np.float32)/N

def rgb(h): return np.float32([int(h.lstrip('#')[i:i+2],16) for i in (0,2,4)])
def noise(seed,scale,octaves=4):
    "soft cloud noise, 0 to 1"
    r=np.random.default_rng(seed); o=np.zeros((N,N),np.float32); w=1
    for i in range(octaves): k=max(2,int(N/scale*2**i)); o+=w*cv2.resize(r.random((k,k)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC); w*=.55
    return (o-o.min())/(o.max()-o.min())
def blur(m,s): return cv2.GaussianBlur(m,(0,0),s)
def inset(m,px): return np.clip(cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5)-px+.5,0,1)
def relief(m,width,k): h=blur(m,width); return np.clip((cv2.Sobel(h,cv2.CV_32F,0,1)*.8+cv2.Sobel(h,cv2.CV_32F,1,0)*.6)*k,-1,1)[...,None]
def over(a,b,m): m=m[...,None] if m.ndim==2 else m; return a*(1-m)+b*m
def metal(name,seed):
    a,b=(np.float32(c) for c in METAL[name]); t=np.clip(.7*GY+.3*GX+.10*np.sin((GX+GY)*8)+.12*(noise(seed,90)-.5),0,1)[...,None]
    brush=cv2.blur(np.random.default_rng(seed).random((N,N)).astype(np.float32),(61,1))[...,None]-.5; return (a*(1-t)+b*t)*(1+.35*brush)
def shape_mask(shape,w,h):
    im=np.zeros((N*2,N*2),np.uint8); c=N; w2,h2=int(2*w),int(2*h)            # drawn at twice the size
    if shape in('round','oval'): cv2.ellipse(im,(c,c),(w2,h2),0,0,360,255,-1)
    elif shape=='diamond': cv2.fillPoly(im,[np.int32([(c,c-h2),(c+w2,c),(c,c+h2),(c-w2,c)])],255)
    elif shape=='shield':
        t=np.linspace(0,1,40); s=[(c+w2*(1-u**2.7),c-h2*.15+h2*1.15*u) for u in t]; cv2.fillPoly(im,[np.int32([(c-w2,c-h2),(c+w2,c-h2)]+s+[(2*c-x,y) for x,y in s[::-1]])],255)
    else:
        r=min(w2,h2) if shape=='pill' else int(min(w2,h2)*.10); cv2.rectangle(im,(c-w2+r,c-h2),(c+w2-r,c+h2),255,-1); cv2.rectangle(im,(c-w2,c-h2+r),(c+w2,c+h2-r),255,-1)
        for x in (c-w2+r,c+w2-r):
            for y in (c-h2+r,c+h2-r): cv2.circle(im,(x,y),r,255,-1)
    m=cv2.resize(im,(N,N),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    return np.clip((blur(m,7)-.5)*9+.5,0,1) if shape in('shield','diamond') else m
def options(row):
    """scale=.. size of the logo on its ground; bg keep the picture's own background (default: a plain border colour is made clear); hole also clear that colour inside the logo
    crop=x0,y0,x1,y1 part of the picture, in shares; rot=.. degrees; tol=.. how near the border colour still counts as background; aspect=.. width by height of the ground; clean no wear
    poly=x,y,x,y,.. keep only this outline of the picture, in shares (emblems cut from photos), or poly=ellipse; hull=#colour put a solid piece of this colour behind the logo's outline; rim=steel/brass/..; color keep the logo's colours on a plate"""
    o={}
    for w in row['opts'].split(): k,_,v=w.partition('='); o[k]=v or True
    return o
def load(path,row):
    "logo as premultiplied-free RGB and alpha, trimmed to its content"
    o=options(row); im=Image.open(path); im=im.convert('RGBA')
    if 'crop' in o: a=[float(x) for x in o['crop'].split(',')]; im=im.crop((int(a[0]*im.width),int(a[1]*im.height),int(a[2]*im.width),int(a[3]*im.height)))
    if 'poly' in o: from PIL import ImageDraw,ImageFilter; k=Image.new('L',im.size); v=[0,0,1,1] if o['poly']=='ellipse' else [float(x) for x in o['poly'].split(',')]; d=ImageDraw.Draw(k); d.ellipse((0,0,im.width-1,im.height-1),fill=255) if o['poly']=='ellipse' else d.polygon([(v[i]*im.width,v[i+1]*im.height) for i in range(0,len(v),2)],fill=255); im.putalpha(k.filter(ImageFilter.GaussianBlur(1)))
    if 'rot' in o: im=im.rotate(float(o['rot']),Image.BICUBIC,expand=True)
    k=900/max(im.size)
    if k>1: im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
    a=np.asarray(im).astype(np.float32); c,al=a[...,:3],a[...,3]/255
    if 'bg' not in o and al[[0,0,-1,-1],[0,-1,0,-1]].min()>.9:                      # opaque picture: clear the plain colour at its border
        edge=np.concatenate([c[0],c[-1],c[:,0],c[:,-1]]); g=np.median(edge,0); tol=float(o.get('tol',36)); d=np.abs(c-g).max(-1); near=(d<tol).astype(np.uint8)
        if 'hole' not in o:
            p=cv2.copyMakeBorder(near,1,1,1,1,cv2.BORDER_CONSTANT,value=1); _,lab=cv2.connectedComponents(p,connectivity=4); near=(lab==lab[0,0])[1:-1,1:-1].astype(np.uint8)
        soft=np.clip(d/max(tol*1.6,1),0,1); ring=cv2.dilate(near,np.ones((5,5),np.uint8)); al=np.where(near>0,np.clip((soft-.45)*2,0,1)*0,np.where(ring>0,soft,1)).astype(np.float32)
        c=np.clip((c-g*(1-al[...,None]))/np.maximum(al[...,None],.15),0,255)
    if 'hull' in o:
        h=np.zeros(al.shape,np.uint8); cv2.fillConvexPoly(h,cv2.convexHull(cv2.findNonZero((al>.5).astype(np.uint8))),255); h=blur(h.astype(np.float32)/255,1.2); c=over(np.broadcast_to(rgb(o['hull']),c.shape).astype(np.float32),c,al); al=np.maximum(al,h)
    ys,xs=np.where(al>.08); s=slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1); return c[s],al[s]
def place(c,al,w,h,cy=.5):
    "scale into a box of w by h, centred on the canvas"
    k=min(w/al.shape[1],h/al.shape[0]); W,H=max(1,round(al.shape[1]*k)),max(1,round(al.shape[0]*k)); f=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC
    p=cv2.resize(c*al[...,None],(W,H),interpolation=f); a=np.clip(cv2.resize(al,(W,H),interpolation=f),0,1); C=np.zeros((N,N,3),np.float32); A=np.zeros((N,N),np.float32); y=round(N*cy-H/2); x=(N-W)//2
    A[y:y+H,x:x+W]=a; C[y:y+H,x:x+W]=p; return np.clip(C/np.maximum(A,1e-3)[...,None],0,255),A
def grade(c): "printing inks and enamel of the time: a little less saturated, no pure white or black"; g=(c@np.float32([.3,.59,.11]))[...,None]; c=g+(c-g)*.90; return c*np.float32([.925,.905,.865])+np.float32([14,13,13])
def wear(img,mask,seed,amount):
    "fading, grime towards the edge, a few chips down to dark metal"
    if not amount: return img
    img=img*(1-.16*amount*noise(seed,260)[...,None])*(1-.07*amount*(noise(seed+1,16,3)[...,None]-.5)); d=cv2.distanceTransform((mask>.5).astype(np.uint8),cv2.DIST_L2,5)
    grime=np.exp(-d/46)*(.35+.65*noise(seed+2,150)); img=over(img,np.float32([74,58,40]),np.clip(grime*.42*amount,0,1))
    near=np.exp(-d/34); chip=np.clip((noise(seed+3,42)*(.72+.42*near)-.90+.035*amount)*26,0,1)*amount; chip*=(d>1); rust=over(np.full_like(img,1)*np.float32([62,44,34]),np.float32([122,70,38]),noise(seed+4,30)*.7)
    img=over(img,rust*.95,np.clip(blur(chip,1.2),0,1)); return img*(1+.35*relief(1-chip,1.5,1.4)*(blur(chip,4)[...,None]>.02))
def gloss(mask,k): return 1+k*((.62-GY)*.42+.30*np.exp(-(((GX-.34)/.30)**2+((GY-.24)/.13)**2)))[...,None]*mask[...,None]
def draw(row,path):
    o=options(row); seed=int(hashlib.md5(row['key'].encode()).hexdigest()[:6],16); look,shape=row['look'],row['shape'] or 'rect'; c,al=load(path,row); ink=row['ink']; worn=0 if 'clean' in o else {'panel':0,'cut':.55,'plate':.45}.get(look,1)
    aspect=al.shape[1]/al.shape[0]
    if look=='cut':
        k=float(o.get('scale',1)); C,A=place(c,al,M*k,min(M,M*1.0)*k)
        C=metal(ink,seed) if ink in METAL else np.broadcast_to(rgb(ink),(N,N,3)).astype(np.float32) if ink else C
        solid=np.clip(A*1.15,0,1); img=C if ink in METAL else grade(C); img=wear(img,solid,seed,worn)*gloss(solid,.5); e=relief(solid,5,2.4); img=np.clip(img*(1+.55*e)+np.maximum(e,0)*58,0,255); outer=solid
    else:
        k=float(o.get('scale',.80 if shape=='rect' else .66)); W=M/2; asp=float(o.get('aspect',1 if shape in('round','shield','diamond') else np.clip(aspect*(.82 if aspect>1 else 1.15),.80,2.6))); H=W/asp
        if H>M/2: W,H=W*(M/2/H),M/2
        outer=shape_mask(shape,W,H); C,A=place(c,al,2*W*k,2*H*(k if shape!='rect' else min(k*(1.0 if aspect<1.4 else .92),.9)),.5-(.03 if shape=='shield' else 0))
        if look=='plate':
            g=row['ground'] or 'steel'; img=metal(g,seed); e=relief(outer,8,3); img=img*(1+.5*e); groove=np.clip(inset(outer,24)-inset(outer,33),0,1); img=img*(1-.45*blur(groove,1.5)[...,None]); img=img*(1+.4*relief(1-groove,2,1.5))
            art=metal(ink or ('iron' if g!='iron' else 'steel'),seed+9) if (ink in METAL or not ink and 'color' not in o) else grade(np.broadcast_to(rgb(ink),(N,N,3)).astype(np.float32) if ink else C)
            img=img*(1-.5*np.clip(blur(np.roll(A,(8,6),(0,1)),7)-A,0,1))[...,None]; r=relief(A,3.5,2.4); img=over(img,np.clip(art*(1+.6*r)+np.maximum(r,0)*46,0,255),A); img=wear(img,outer,seed,worn)
        else:
            ground=rgb(row['ground'] or '#f1ead8'); img=np.broadcast_to(ground,(N,N,3)).astype(np.float32)
            art=metal(ink,seed+9) if ink in METAL else grade(np.broadcast_to(rgb(ink),(N,N,3)).astype(np.float32) if ink else C)
            if look=='paper':
                fibre=(noise(seed+7,9,2)-.5)[...,None]; img=img*(1+.05*fibre); img=over(img,img*art/246,A*(.90+.10*noise(seed+8,7,2))); img=wear(img,outer,seed,.0); d=cv2.distanceTransform((outer>.5).astype(np.uint8),cv2.DIST_L2,5)
                stain=np.clip(np.exp(-d/70)*.55+.42*np.clip(noise(seed,220)-.45,0,1),0,1); img=over(img,img*np.float32([.80,.66,.45]),stain); line=np.clip(inset(outer,26)-inset(outer,31),0,1)*.55; img=over(img,np.float32([70,52,38]),line*.8 if 'line' in o else 0*line)
                img=img*(1+.22*relief(outer,4,2))
            else:
                img=over(img,art,A); img=wear(img,outer,seed,worn); img=img*(1+.16*relief(A,3,1.6))*gloss(outer,.55 if look=='sign' else .35)
                rim=outer-inset(outer,20 if look=='sign' else 13); rimc=metal(o.get('rim','steel' if look=='panel' else 'iron'),seed+5); e=relief(np.clip(blur(rim,1),0,1),4,2.6); img=over(img,np.clip(rimc*(1+.6*e),0,255),rim); img=img*(1-.30*np.clip(blur(rim,10)-rim,0,1))[...,None]
                if look=='sign' and shape=='rect' and 'clean' not in o:                                   # screws
                    for x in (-1,1):
                        for y in (-1,1):
                            X,Y=N/2+x*(W-46),N/2+y*(H-46); s=np.clip(13-np.hypot(GX*N-X,GY*N-Y),0,1)
                            img=img*(1-.4*np.clip(1-np.abs(np.hypot(GX*N-X,GY*N-Y)-13)/5,0,1))[...,None]; img=over(img,metal('steel',seed+6)*(.75+.5*relief(s,3,2)),s)
    shadow=np.roll(blur(outer,13),9,0)*.62; a=outer+shadow*(1-outer); img=np.clip(img,0,255)*outer[...,None]
    s=cv2.resize(np.dstack([img,a*255]),(256,256),interpolation=cv2.INTER_AREA); s[...,:3]/=np.maximum(s[...,3:]/255,1e-3); return Image.fromarray(np.clip(s,0,255).astype(np.uint8),'RGBA')
def original(folder,source): return os.path.join(folder,re.sub('[/ ]','_',source.removeprefix('en:')))
def fetch(folder,rows):
    "one request at a time, about one a minute; never raise the pace"
    os.makedirs(folder,exist_ok=True)
    for r in rows:
        if r['source'].startswith('game:') or os.path.exists(original(folder,r['source'])): continue
        host,name=('en.wikipedia.org',r['source'][3:]) if r['source'].startswith('en:') else ('commons.wikimedia.org',r['source'])
        for _ in range(8):
            try:
                b=urllib.request.urlopen(urllib.request.Request(f'https://{host}/wiki/Special:FilePath/{urllib.parse.quote(name)}?width=500',headers={'User-Agent':'logo-finder/1.0'}),timeout=40).read()
                open(original(folder,r['source']),'wb').write(b); print(name,flush=True); time.sleep(45); break
            except urllib.error.HTTPError as e:
                if e.code!=429: print(e.code,name,flush=True); time.sleep(45); break
                time.sleep(int(e.headers.get('retry-after') or 10)+8)
def table():
    with open(TABLE,encoding='utf-8',newline='') as f: return {r['key']:r for r in csv.DictReader(f,delimiter='\t')}
def firm(key):
    "the firm's name as the game shows it"
    for d,_,fs in os.walk(f'{ROOT}/localization/english'):
        for f in fs:
            m=re.search(rf'^ {key}: *"([^"]+)"',open(f'{d}/{f}',encoding='utf-8-sig').read(),re.M)
            if m: return m[1]
    return key[8:]
def logo_row(r):
    host='en.wikipedia.org' if r['source'].startswith('en:') else 'commons.wikimedia.org'; name=r['source'].split(':',1)[-1] if host[:2]=='en' else r['source']; licence=r['licence'] or 'Trademark'
    url={'CC0':'https://creativecommons.org/publicdomain/zero/1.0/'}.get(licence) or ('https://creativecommons.org/licenses/'+'/'.join(licence[3:].lower().split()[:2])+'/' if licence.startswith('CC BY') else 'https://creativecommons.org/publicdomain/mark/1.0/' if licence.startswith('Public') else '')
    return [f"{OUT}{r['key']}.dds",name,r['author'] or firm(r['key']),licence,url,f'https://{host}/wiki/File:'+name.replace(' ','_'),'company logo: '+('cropped, ' if 'crop' in r['opts'] or 'poly' in r['opts'] else '')+('' if r['look']=='cut' else 'set on a '+{'sign':'sign','plate':'metal plate','paper':'paper label','panel':'panel'}[r['look']]+', ')+'aged, resized']
def icon(row): return GAME+row['source'][5:]+'.dds' if row['source'].startswith('game:') else f"{OUT}{row['key']}.dds"
def job(a): from to_dds import save; row,folder=a; save(draw(row,original(folder,row['source'])),f"{ROOT}/{OUT}{row['key']}.dds")
if __name__=='__main__':
    sys.path.insert(0,HERE); rows=table()
    if sys.argv[1]=='--fetch': fetch(sys.argv[2],rows.values())
    else:
        import company_logos as B,sources
        from concurrent.futures import ProcessPoolExecutor
        folder,keys=sys.argv[1],sys.argv[2:] or list(rows); types=B.company_types(); os.makedirs(f'{ROOT}/{OUT}',exist_ok=True); mine=[k for k in keys if not rows[k]['source'].startswith('game:')]
        gone=[k for k in mine if not os.path.exists(original(folder,rows[k]['source']))]; mine=[k for k in mine if k not in gone]
        with ProcessPoolExecutor() as p: list(p.map(job,[(rows[k],folder) for k in mine]))
        sources.replace([logo_row(rows[k]) for k in mine],[f'{OUT}{k}.dds' for k in keys if k not in gone])
        for k in keys:
            if k not in mine and k not in gone and os.path.exists(f'{ROOT}/{OUT}{k}.dds'): os.remove(f'{ROOT}/{OUT}{k}.dds')            # the drawn badge it had before
            if k in types and k not in gone: B.point_icon(k,types[k][0],icon(rows[k]))
        print(len(mine),'drawn;',len(keys)-len(mine)-len(gone),'from the game; original missing:',*gone)
