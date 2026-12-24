"""Repaints a photo as a small landscape painting: painted sky, brush strokes, one palette and one light for all scenes, canvas grain."""
import numpy as np,cv2
from unit_picture import strokes
N=512
SKIES={'day':((74,106,122),(168,176,160),(236,210,160)),'evening':((66,80,104),(190,150,122),(244,190,116)),'grey':((86,98,104),(150,154,146),(206,196,168)),'morning':((92,124,132),(196,188,158),(246,222,172))}
def levels(a):
    "stretch the light so that every photo starts from the same range"
    f=a.astype(np.float32); lo,hi=np.percentile(f.mean(-1),(1,99)); return np.clip((f-lo)/(hi-lo+1e-3)*235+12,0,255).astype(np.uint8)
def dabs(a,r,sectors=8,q=9):
    "Kuwahara filter with soft sectors: each spot takes the calmest colour around it, which wipes out photographic texture and keeps the shapes"
    f=a.astype(np.float32)/255; yy,xx=np.mgrid[-r:r+1,-r:r+1]; rad,th=np.hypot(xx,yy),np.arctan2(yy,xx); num=den=0
    for i in range(sectors):
        d=np.angle(np.exp(1j*(th-2*np.pi*i/sectors))); w=np.exp(-(rad/(r*.55))**2/2)*np.clip(1-abs(d)/(np.pi/sectors*1.5),0,1)*(rad<=r+.1); w[r,r]=.12*w.max(); w=(w/w.sum()).astype(np.float32)
        m=cv2.filter2D(f,-1,w); v=np.sqrt(np.clip((cv2.filter2D(f*f,-1,w)-m*m).sum(-1),0,None)); c=1/(1+(v*22)**q); num=num+m*c[...,None]; den=den+c[...,None]
    return np.clip(num/np.maximum(den,1e-9)*255,0,255).astype(np.uint8)
def noise(seed):
    r=np.random.default_rng(seed); octaves=((4,1),(8,.5),(16,.28),(32,.14))
    return sum(cv2.resize(r.random((k+3,k+3)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)*w for k,w in octaves)/sum(w for _,w in octaves)
def sky(seed,kind):
    top,mid,low=[np.float32(c) for c in SKIES[kind]]; y=np.linspace(0,1,N,dtype=np.float32)[:,None,None]; h=.62
    base=np.broadcast_to(np.where(y<h,top*(1-y/h)+mid*(y/h),mid*(1-(y-h)/(1-h))+low*(y-h)/(1-h)),(N,N,3))
    c=cv2.resize(noise(seed),(int(N*1.8),N))[:,:N]; dense=np.clip((c-.5)*5.5,0,1)[...,None]*.9
    light=np.clip((c-np.roll(c,(15,11),(0,1)))*4+.62,0,1)[...,None]; cloud=(top*.45+np.float32([84,80,80]))*(1-light)+(low*.4+np.float32([152,144,130]))*light
    return base*(1-dense)+cloud*dense
def sky_mask(a,tolerance,low,blue=False):
    "sky = what joins the top edge without crossing an outline and has nearly the colour found there, or with `blue` anything blue; never below `low` (fraction of the height)"
    s=cv2.bilateralFilter(cv2.GaussianBlur(a,(0,0),1.5),9,40,9); lab=cv2.cvtColor(s,cv2.COLOR_RGB2LAB); out=np.zeros((N,N),np.uint8)
    walls=np.ones((N+2,N+2),np.uint8); walls[1:-1,1:-1]=cv2.morphologyEx(cv2.cvtColor(s,cv2.COLOR_RGB2GRAY),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))>max(14,tolerance*1.4); walls[1+int(low*N):]=1
    for x in range(4,N,N//24):
        r,g,b=[int(v) for v in s[4,x]]
        if (r+g+b)/3<95 or b<r-12 or g>b+10 or walls[5,x+1] or out[4,x]: continue      # dark, brown or green: not sky
        m=walls.copy(); cv2.floodFill(lab.copy(),m,(x,4),0,(tolerance*3,tolerance,tolerance),(tolerance*3,tolerance,tolerance),4|cv2.FLOODFILL_MASK_ONLY|cv2.FLOODFILL_FIXED_RANGE|(255<<8)); out[m[1:-1,1:-1]==255]=255
    if blue:
        near=((lab[...,2]<122)&(lab[...,0]>70)).astype(np.uint8); near[int(low*N):]=0; _,parts=cv2.connectedComponents(near); out[np.isin(parts,[i for i in np.unique(parts[:6]) if i])]=255
    out=cv2.dilate(out,np.ones((3,3),np.uint8),iterations=2); n,lab,st,_=cv2.connectedComponentsWithStats((out==0).astype(np.uint8))
    out[np.isin(lab,[i for i in range(1,n) if st[i,4]<140])]=255
    return out
def scene(a,seed=0,light='day',tolerance=10,low=.8,blue=False,fine=False):
    "a: RGB photo, N x N; tolerance 0 keeps the photo's own sky; fine keeps thin things such as lattice, masts and blades"
    x=levels(a); colourless=float((x.max(-1).astype(np.float32)-x.min(-1)).mean())<16
    if tolerance:
        m=sky_mask(x,tolerance,low,blue)
        if (m>0).mean()>.05:
            m=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3),np.uint8)),(0,0),1.2).astype(np.float32)[...,None]/255; x=(x*(1-m)+sky(seed,light)*m).astype(np.uint8)
    x=strokes(dabs(dabs(x,4),3) if fine else dabs(dabs(x,7),4),seed)
    f=x.astype(np.float32)/255; l=(f@np.float32([.3,.59,.11]))[...,None]
    dark,mid,pale=[np.float32(c) for c in ((.10,.13,.17),(.52,.44,.33),(1,.93,.76))]; g=np.where(l<.5,dark+(mid-dark)*l*2,mid+(pale-mid)*(l-.5)*2)
    if colourless:         # a black and white photo is coloured by its light: slate shadows, ochre middle, pale gold light, bluer towards the top
        a,b,c,d=[np.float32(v) for v in ((.09,.15,.20),(.36,.31,.24),(.74,.56,.34),(1,.92,.72))]; f=np.where(l<.35,a+(b-a)*l/.35,np.where(l<.7,b+(c-b)*(l-.35)/.35,c+(d-c)*(l-.7)/.3)); up=np.linspace(.42,0,N,dtype=np.float32)[:,None,None]; f=f*(1-up)+up*(np.float32([.10,.20,.25])*(1-l)+np.float32([.78,.90,.88])*l)
    else: f=(l+(f-l)*1.18)*.68+g*.32
    f=f+.38*(f-.5)*(1-abs(2*f-1))
    yy,xx=np.mgrid[0:1:N*1j,0:1:N*1j].astype(np.float32)
    f=f+.17*np.exp(-((xx-.12)**2+(yy-.05)**2)/.24)[...,None]*np.float32([1,.82,.5])*(.35+l*.65)       # sun from the upper left
    f*=(1-.32*np.clip(np.hypot((xx-.46)*1.25,(yy-.44)*1.25)-.4,0,1))[...,None]
    r=np.random.default_rng(3).normal(0,1,(N,N)).astype(np.float32); weave=cv2.GaussianBlur(r,(0,0),sigmaX=2.6,sigmaY=.6)+cv2.GaussianBlur(r,(0,0),sigmaX=.6,sigmaY=2.6); f*=(1+.028*weave/weave.std())[...,None]
    return np.clip(f*255,0,255).astype(np.uint8)
