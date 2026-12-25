"""Production method glyph icons: game-icons.net SVG (CC BY 3.0 / CC0) -> embossed 104x104 icon in the mod's style."""
import sys,os,glob,re,io,csv
import numpy as np, cv2, resvg_py
from PIL import Image
W=104; S=4  # drawn at W*S pixels, then scaled to the size the game uses for that kind of icon
SIZE={'mobilization':208,'law':304,'institution':128,'treaty':100}
COL={'base':((206,186,156),(132,98,62)),'automation':((150,182,112),(70,118,48)),'refining':((178,138,176),(122,62,140)),'military':((226,112,108),(170,58,58)),'ownership':((150,196,232),(84,146,204)),'mobilization':((208,164,138),(160,62,30)),'law':((232,196,160),(140,96,64)),'institution':((232,196,160),(140,96,64)),'treaty':((214,206,190),(128,108,88)),'capital':((226,204,84),(140,98,28)),'cruiser':((150,186,240),(58,88,168)),'escort':((226,128,214),(140,50,112)),'support':((190,142,88),(118,76,42))}
def mask(svg,size):
    t=open(svg,encoding='utf-8').read()
    # drop the black 512x512 background, keep the drawing
    t=re.sub(r'<path d="M0 0h512v512H0z?"[^>]*/>','',t)
    b=bytes(resvg_py.svg_to_bytes(svg_string=t,width=size,height=size))
    return np.asarray(Image.open(io.BytesIO(b)).convert('RGBA'))[...,3].astype(np.float32)/255
def fit(m,box):
    ys,xs=np.where(m>.3); m=m[ys.min():ys.max()+1,xs.min():xs.max()+1]
    k=box/max(m.shape); m=cv2.resize(m,(max(1,round(m.shape[1]*k)),max(1,round(m.shape[0]*k))),interpolation=cv2.INTER_AREA)
    o=np.zeros((W*S,W*S),np.float32); y=(W*S-m.shape[0])//2; x=(W*S-m.shape[1])//2; o[y:y+m.shape[0],x:x+m.shape[1]]=m; return o
def no_sign(g):
    "glyph inside a ring with a diagonal bar, like the mod's own no_* icons"
    c=W*S/2; yy,xx=np.mgrid[0:W*S,0:W*S]-c; r=np.hypot(xx,yy)
    ring=(abs(r-43*S)<4*S); d=abs(xx+yy)/2**.5; bar=(d<3.5*S)&(r<43*S); gap=(d<7*S)
    g=cv2.resize(g,None,fx=.66,fy=.66,interpolation=cv2.INTER_AREA); o=np.zeros((W*S,W*S),np.float32); p=(W*S-g.shape[0])//2; o[p:p+g.shape[0],p:p+g.shape[1]]=g
    return cv2.GaussianBlur(np.maximum(np.where(gap,0,o),(ring|bar).astype(np.float32)),(0,0),1)
def find(root,n):
    "'glyph', 'artist/glyph' (some names exist twice) or 'own/glyph' (drawn for the mod, next to this script)"
    if n.startswith('own/'): return f'{os.path.dirname(os.path.abspath(__file__))}/{n}.svg'
    if '/' in n: return f'{root}/{n}.svg'
    return sorted(glob.glob(f'{root}/*/{n}.svg'),key=lambda p:('/badges/' in p,p))[0]     # "badges" draws everything on a disc
def badge(m,b):
    "small glyph b in the lower right corner of m, with a gap cut around it"
    n=W*S; k=round(n*.46); b=cv2.resize(b,(k,k),interpolation=cv2.INTER_AREA); o=np.zeros((n,n),np.float32); o[n-k:,n-k:]=b
    m=cv2.resize(m,None,fx=.86,fy=.86,interpolation=cv2.INTER_AREA); a=np.zeros((n,n),np.float32); a[:m.shape[0],:m.shape[1]]=m
    solid=(o>.4).astype(np.uint8); hull=np.zeros_like(solid); cv2.drawContours(hull,cv2.findContours(solid,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0],-1,1,-1)
    gap=cv2.dilate(hull,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(6*S+1,6*S+1))); return np.maximum(np.where(gap>0,0,a),o)
def render(glyph,colour,root,seed=0,size=None):
    "size: 104 by default, others in SIZE. 'a&b' puts a small b on a, 'cancel+a' puts a behind a no sign"
    size=size or SIZE.get(colour,W)
    glyph,_,small=glyph.partition('&'); ps=glyph.split('+'); f=lambda n: find(root,n)
    m=fit(mask(f(ps[-1]),1024),W*S*.86)
    if len(ps)>1: m=no_sign(m)
    if small: m=badge(m,fit(mask(f(small),1024),W*S*.92))
    if colour=='institution': k=round(W*S*.72); q=cv2.resize(m,(k,k),interpolation=cv2.INTER_AREA); m=np.zeros_like(m); p=(W*S-k)//2; m[p:p+k,p:p+k]=q      # sits on a round plate
    rng=np.random.default_rng(seed); n=cv2.GaussianBlur(rng.normal(0,1,(W*S,W*S)).astype(np.float32),(0,0),3); n/=n.std()
    t=np.linspace(0,1,W*S,dtype=np.float32)[:,None,None]; a,b=[np.float32(c) for c in COL[colour]]
    rgb=np.broadcast_to(a*(1-t)+b*t,(W*S,W*S,3))*(1+.045*n[...,None])
    h=cv2.GaussianBlur(m,(0,0),2.2*S/4*1.6); gy=cv2.Sobel(h,cv2.CV_32F,0,1,scale=.25); gx=cv2.Sobel(h,cv2.CV_32F,1,0,scale=.25)
    e=np.clip((gy*.9+gx*.45)*3.2,-.42,.42)[...,None]           # light from the upper left
    rgb=np.clip(rgb*(1+e)+np.maximum(e,0)*38,0,255)
    sh=np.clip(cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5))),(0,0),1.6*S)*1.0,0,1)*.72; sh=np.roll(sh,S,0); sh[:S]=0
    al=m+sh*(1-m); out=rgb*(m/np.maximum(al,1e-4))[...,None]
    q=np.dstack([out,al*255]); pm=q.copy(); pm[...,:3]*=al[...,None]
    d=cv2.resize(pm,(size,size),interpolation=cv2.INTER_AREA); d[...,:3]/=np.maximum(d[...,3:]/255,1e-3)
    return Image.fromarray(np.clip(d,0,255).astype(np.uint8),'RGBA')
def job(a):
    i,l,root,out=a; n,g,c,*_=l.split('|'); render(g,c,root,i).save(f'{out}/{n}.png')
if __name__=='__main__':
    spec,root,out=sys.argv[1:4]; os.makedirs(out,exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor() as p: list(p.map(job,[(i,l,root,out) for i,l in enumerate(open(spec).read().splitlines())]))
