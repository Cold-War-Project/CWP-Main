"""Unit picture (512x512) for gfx/unit_illustrations: a photo repainted with brush strokes that follow its shapes.

unit_picture.py <photo> <out.png> ['{"crop":[cx,cy,size],"tint":"sky"}']
crop: centre and size as fractions of width, height and the shorter side; tint: colours a black and white photo
("sky" blue, "field" olive and earth); erase: a box (x0,y0,x1,y1, fractions of the picture) to paint over, for company names."""
import sys,json
import numpy as np,cv2
from PIL import Image
N=512
def square(im,crop=None):
    w,h=im.size; cx,cy,z=crop or (.5,.5,1); s=min(w,h)*z; x=min(max(cx*w-s/2,0),w-s); y=min(max(cy*h-s/2,0),h-s)
    return np.asarray(im.convert('RGB').resize((N,N),Image.LANCZOS,box=(x,y,x+s,y+s)))
TINT={'sky':((38,62,96),(196,214,226)),'field':((42,40,30),(222,206,172))}
def tint(a,name):
    g=a.astype(np.float32).mean(-1,keepdims=True)/255; d,l=[np.float32(c) for c in TINT[name]]
    return np.clip(d*(1-g)+l*g,0,255).astype(np.uint8)
def strokes(a,seed=0):
    "three passes of strokes, large to small, laid along the edges; fine strokes only where there is detail"
    rng=np.random.default_rng(seed); K=2; ref=cv2.resize(a,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC); g=cv2.cvtColor(ref,cv2.COLOR_RGB2GRAY).astype(np.float32)
    s=cv2.GaussianBlur(g,(0,0),4); gx,gy=cv2.Sobel(s,cv2.CV_32F,1,0),cv2.Sobel(s,cv2.CV_32F,0,1)
    J=[cv2.GaussianBlur(v,(0,0),9) for v in (gx*gx,gy*gy,gx*gy)]; ang=.5*np.arctan2(2*J[2],J[0]-J[1])+np.pi/2
    detail=cv2.GaussianBlur(np.hypot(cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1)),(0,0),5)
    out=cv2.GaussianBlur(ref,(0,0),12)
    for w,step,cut in ((15,11,0),(8,6,14),(4,3.4,30)):
        src=cv2.GaussianBlur(ref,(0,0),w/3); h=ref.shape[0]; n=int(h/step); yy,xx=np.mgrid[0:n,0:n]*step+rng.uniform(-step/2,step/2,(2,n,n)); P=np.stack([xx.ravel(),yy.ravel()],1).clip(0,h-1).astype(int); P=P[detail[P[:,1],P[:,0]]>=cut]; rng.shuffle(P)
        for x,y in P:
            c=src[y,x].astype(int)+rng.integers(-7,8); t=ang[y,x]+rng.normal(0,.12); l=w*rng.uniform(1,1.9)
            if cut: l*=.8
            dx,dy=l*np.cos(t),l*np.sin(t); cv2.line(out,(int(x-dx),int(y-dy)),(int(x+dx),int(y+dy)),tuple(int(v) for v in np.clip(c,0,255)),w,cv2.LINE_AA)
    out=cv2.resize(out,(N,N),interpolation=cv2.INTER_AREA)
    return cv2.addWeighted(out,.72,cv2.bilateralFilter(a,7,30,5),.28,0)
def picture(im,crop=None,tint_name=None,erase=None,seed=0):
    a=square(im,crop)
    if erase:
        m=np.zeros((N,N),np.uint8); x0,y0,x1,y1=[int(v*N) for v in erase]; m[y0:y1,x0:x1]=255; a=cv2.inpaint(a.copy(),m,5,cv2.INPAINT_TELEA)
    if tint_name: a=tint(a,tint_name)
    o=strokes(a,seed).astype(np.float32); g=o.mean(-1,keepdims=True); o=g+(o-g)*1.12; o=127+(o-127)*1.06
    yy,xx=np.mgrid[-1:1:N*1j,-1:1:N*1j]; o*=(1-.22*np.clip(np.hypot(xx,yy)-.55,0,1))[...,None]
    return Image.fromarray(np.clip(o,0,255).astype(np.uint8))
if __name__=='__main__':
    o=json.loads(sys.argv[3]) if len(sys.argv)>3 else {}; picture(Image.open(sys.argv[1]),o.get('crop'),o.get('tint'),o.get('erase')).save(sys.argv[2])
