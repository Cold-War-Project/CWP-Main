"""Cuts the jacket shell and adds lapels, collar, pockets, buttons, shirt and tie. Run first."""
import os
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
WORK = os.environ.get("CWP_CLOTHES_WORK", "/tmp/cwp_clothes")
os.makedirs(WORK, exist_ok=True)

from jacket_shell import *
rng=np.random.default_rng(1)
VX=lambda y: np.interp(y,[106.5,107.2,115,125,134,141,150],[0,.25,2.5,5.1,7.2,8.2,8.6])   # half width of the opening
def grid(P,flip=False):
    n,m=P.shape[:2]; i=np.arange(n*m).reshape(n,m); a,b,c,d=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel()
    t=np.r_[np.c_[a,b,c],np.c_[a,c,d]]; return P.reshape(-1,3),(t[:,::-1] if flip else t)
def slab(P,th):
    """closed sheet: outer face P (n,m,3) pushed out by th along its normal, edge walls included"""
    dn=np.gradient(P,axis=0); dm=np.gradient(P,axis=1); n=np.cross(dn,dm); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
    c=np.array([0,P[...,1].mean(),-2.]); 
    if ((P-c)*n).sum()<0: n=-n
    nn,mm=P.shape[:2]; e=np.ones((nn,mm)); e[0]=e[-1]=.55; e[:,0]=e[:,-1]=.55
    O=P+n*(th*e)[...,None]
    v1,t1=grid(O); 
    fn=np.cross(v1[t1[:,1]]-v1[t1[:,0]],v1[t1[:,2]]-v1[t1[:,0]]).sum(0)
    q=(np.cross(v1[t1[:,1]]-v1[t1[:,0]],v1[t1[:,2]]-v1[t1[:,0]])*n.reshape(-1,3)[t1[:,0]]).sum()
    if q<0: t1=t1[:,::-1]
    k=nn*mm; id=np.arange(k).reshape(nn,mm); r=np.r_[id[0],id[1:,-1],id[-1,-2::-1],id[-2:0:-1,0]]; r2=np.roll(r,-1)
    s=np.r_[np.c_[r,r2,r2+k],np.c_[r,r2+k,r+k]]
    v=np.r_[v1,P.reshape(-1,3)]
    w=np.cross(v[s[:,1]]-v[s[:,0]],v[s[:,2]]-v[s[:,0]]); cen=v[s].mean(1)-v1.mean(0)
    if (w*cen).sum()<0: s=s[:,::-1]
    return v,np.r_[t1,s]
def cr(pts,n):
    from scipy.interpolate import PchipInterpolator
    p=np.array(pts,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; return PchipInterpolator(s,p)(np.linspace(0,s[-1],n))
def mirror(v,t): return v*[-1,1,1],t[:,::-1]
def join(L):
    V=[];T=[];k=0
    for v,t in L: V.append(v);T.append(t+k);k+=len(v)
    return np.concatenate(V),np.concatenate(T)
def refine(v,t,region,L):
    for _ in range(4):
        e=np.max([np.linalg.norm(v[t[:,i]]-v[t[:,(i+1)%3]],axis=1) for i in range(3)],0); f=np.where((e>L)&region(v[t]))[0]
        if not len(f): break
        v,t=trimesh.remesh.subdivide(v,t,face_index=f)
    m=trimesh.Trimesh(v,t); return np.array(m.vertices),np.array(m.faces)
out={}
# ---- jacket shell
v,t=decimate(J,7000)
v,t=clip(v,t,v[:,1]-(73+.0*v[:,0]))                                   # hem
for s in(1,-1):
    k=np.array([s,1,1]); d=(wri-elb)/np.linalg.norm(wri-elb)
    g=1.0-((v-wri*k)@(d*k)); g[(v[:,0]*s<35)]=5; v,t=clip(v,t,g)      # cuffs
v,t=refine(v,t,lambda q:(q[:,:,1].max(1)>138)&(((q[:,:,0]/8.4)**2+((q[:,:,2]+2.6)/8.6)**2).min(1)<1.5),1.3)
g=((v[:,0]/8.4)**2+((v[:,2]+2.6)/8.6)**2)-1; g=np.where(v[:,1]<138,3,g); v,t=clip(v,t,g)   # neck
v,t=refine(v,t,lambda q:(q[:,:,2].min(1)<-4)&(q[:,:,1].max(1)>105)&((abs(q[:,:,0])-VX(q[:,:,1])).min(1)<1),1.6)
g=abs(v[:,0])-VX(v[:,1]); g=np.where(v[:,2]>-4,3,g); v,t=clip(v,t,g)  # opening
out['jacket']=(v,t)
# ---- lapels: outline in the front view, laid on the jacket
off=lambda x,y,d: np.stack([x,y,jz(x,y)-d],-1)
n=26
inner=lambda y: VX(y)
yy=np.linspace(107,137.6,n)
ow=np.interp(yy,[107,109,114,122,129,132.2,137.6],[.35,1.5,4.0,7.6,10.4,11.6,9.2+.0])
lap=[]
m_=8
s=np.linspace(0,1,m_)
yin=np.linspace(107,140.0,n); ytop=np.linspace(107,134.6,n)
for sd_ in(1,-1):
  P=np.zeros((n,m_,3))
  for i in range(n):
    # rows rise towards the outside edge: the peak-free notch lapel's gorge line slopes down outward
    y0=yin[i]; y1=np.interp(i/(n-1),[0,.8,1],[107.2,128.2,133.6]); x0=VX(y0)-.15; x1=np.interp(i/(n-1),[0,.06,.25,.5,.8,1],[.5,1.8,4.7,7.8,10.9,11.9])
    x=x0+(x1-x0)*s; y=y0+(y1-y0)*s; roll=np.sin(np.pi*np.clip(s*1.05,0,1))*.35*np.clip(i/6,0,1)
    P[i]=off(x*sd_,y,.3+roll)
  lap.append(slab(P,.42))
# collar: from the gorge round the back of the neck
na=40; ph=np.linspace(0,np.pi,na)   # 0 = right front, pi = left front, through the back
C=np.zeros((na,7,3))
for i,a in enumerate(ph):
    c,sn=np.cos(a),np.sin(a); b=np.clip(sn,0,1)**.7
    inx,inz=8.35*c,-2.6+ (8.0*sn-3.8*(1-sn)); iny=140.4+4.4*b
    if abs(c)>.0: pass
    wd=np.interp(b,[0,.35,1],[4.6,4.8,4.9])
    ou=np.array([ (12.6)*c*(1-.05*b), 136.2+3.6*b, -2.6+(11.2*sn-6.8*(1-sn))])
    inn=np.array([inx,iny,inz]); mid=(inn+ou)/2+np.array([c*.5,1.05,sn*.8])
    fr=np.clip(1-b/.45,0,1)**1.5; sg=np.sign(c)
    F0=np.array([7.9*sg,140.2,0]); F1=np.array([12.1*sg,135.6,0]); F0[2]=jz(F0[0],F0[1])-.5; F1[2]=jz(F1[0],F1[1])-.7
    inn=inn*(1-fr)+F0*fr; ou=ou*(1-fr)+F1*fr; mid=mid*(1-fr)+((F0+F1)/2+[0,.2,-.7])*fr
    q=np.linspace(0,1,7)[:,None]; C[i]=(1-q)**2*inn+2*q*(1-q)*mid+q*q*ou
# rest on the jacket: push out of the shell
tree=trimesh.proximity.ProximityQuery(trimesh.Trimesh(*(np.asarray(J.vertices),np.asarray(J.faces))))
def lift(P,d):
    q=P.reshape(-1,3).copy(); cp,_,fi=tree.on_surface(q); nr=J.face_normals[fi]; sg=((q-cp)*nr).sum(1); need=np.maximum(0,d-sg); return (q+nr*need[:,None]).reshape(P.shape)
C=lift(C,.75); C=ni.gaussian_filter1d(C,.8,axis=0,mode='nearest'); 
lap.append(slab(C,.42))
out['lapel']=join(lap)
# ---- pockets: flap + welt; buttons; centre edge
pk=[]
for s_ in(1,-1):
    X,Y=np.meshgrid(np.linspace(6.6,14.2,8),np.linspace(89,84.6,4),indexing='ij'); Y=Y-(X-6.6)*-.05
    pk.append(slab(off(X*s_,Y,.05),.35))
X,Y=np.meshgrid(np.linspace(7.4,13.6,8),np.linspace(126.6,124.9,3),indexing='ij'); Y=Y+(X-7.4)*.12
pk.append(slab(off(X,Y,.1),.3))
X,Y=np.meshgrid(np.linspace(-.9,.8,3),np.linspace(107.0,73.3,20),indexing='ij'); pk.append(slab(off(X,Y,.02),.3))
out['pocket']=join(pk)
bt=[]
def button(c,nv,r=1.0,hh=.35):
    nv=nv/np.linalg.norm(nv); a=np.cross(nv,[0,1,0]); a/=np.linalg.norm(a); b=np.cross(nv,a); th=np.linspace(0,2*np.pi,13)[:-1]
    ring=lambda R,H:c+nv*H+R*(np.cos(th)[:,None]*a+np.sin(th)[:,None]*b)
    v=np.r_[ring(r,0),ring(r,hh*.8),ring(r*.8,hh),[c+nv*hh*.6]]; t=[]
    for k in range(2):
        for i in range(12): j=(i+1)%12; t+=[[k*12+i,k*12+j,k*12+12+j],[k*12+i,k*12+12+j,k*12+12+i]]
    t+=[[24+i,24+(i+1)%12,36] for i in range(12)]; t=np.array(t); w=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    if (w[-12:]@nv).sum()<0: t=t[:,::-1]
    return v,t
for y in(105.6,96.4): bt.append(button(np.array([-.1,y,jz(-.1,y)-.3]),np.array([0,0,-1.])))
D=(wri-elb)/np.linalg.norm(wri-elb)
for s_ in(1,-1):
    k=np.array([s_,1,1])
    for q in(3.0,5.0,7.0):
        c=(wri-D*q)*k; o=np.array([.45*s_,.35,.85]); o-=(o@(D*k))*(D*k); o/=np.linalg.norm(o); cp=c+o*5.4; pt,_,fi=tree.on_surface(cp[None]); bt.append(button(pt[0],J.face_normals[fi[0]],.6,.25))
out['button']=join(bt)
# ---- shirt front, collar, cuffs
fs_=ni.gaussian_filter(sd,2.0)-.75; SH=surf(fs_); v,t=decimate(SH,5000)
v,t=refine(v,t,lambda q:(q[:,:,1].max(1)>136)&(abs(q[:,:,0]).min(1)<13),1.3)
v,t=clip(v,t,VX(v[:,1])+4-abs(v[:,0])); v,t=clip(v,t,v[:,1]-103); v,t=clip(v,t,3-v[:,2])
g=((v[:,0]/7.2)**2+((v[:,2]+2.9)/7.2)**2)-1; g=np.where(v[:,1]<138,3,g); v,t=clip(v,t,g)
v,t=clip(v,t,np.where(v[:,2]<-7,142.2,143.6)-v[:,1]); sz=frontz(SH); sh=[(v,t)]
na=36; ph=np.linspace(-np.pi/2+.03,1.5*np.pi-.03,na); q=np.linspace(0,1,8)
C=np.zeros((na,8,3)); 
for i,a in enumerate(ph):
    c,sn=np.cos(a),np.sin(a); bk=(sn+1)/2; ex,ezf=7.5,7.6
    base=np.array([ex*c,140.6+3.9*bk,-2.9+ezf*sn]); top=np.array([(ex-.5)*c,144.0+4.6*bk,-2.9+(ezf-.4)*sn])
    front=np.clip(1-abs(((a+np.pi/2+np.pi)%(2*np.pi))-np.pi)/1.05,0,1)
    ou=np.array([(ex+1.7)*c+np.sign(c)*1.2*front,142.0+4.0*bk-3.6*front,-2.9+(ezf+1.7)*sn-1.0*front])
    for j,u in enumerate(q):
        C[i,j]= base+(top-base)*u/.4 if u<.4 else top+(ou-top)*(u-.4)/.6+np.array([c,.0,sn])*.55*np.sin(np.pi*(u-.4)/.6)
sh.append(slab(C,.25))
for s_ in(1,-1):
    k=np.array([s_,1,1]); a=np.cross(D,[0,0,1]); a/=np.linalg.norm(a); b=np.cross(D,a); th=np.linspace(0,2*np.pi,19); R=np.zeros((19,4,3))
    for j,(q_,r) in enumerate(((-3,4.1),(1.3,4.25),(2.2,4.2),(2.2,3.7))): R[:,j]=(wri+D*q_+r*(np.cos(th)[:,None]*a+np.sin(th)[:,None]*b))
    v,t=grid(R); w=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); 
    if (w*(v[t].mean(1)-wri))[t[:,0]%4<1].sum()<0: t=t[:,::-1]
    v=v*k; t=t if s_>0 else t[:,::-1]; sh.append((v,t))
out['shirt']=join(sh)
# ---- tie
yb=np.linspace(138.8,103.5,22); wd=np.interp(yb,[103.5,120,138.8],[4.0,3.1,1.5]); X=np.linspace(-1,1,7); yb=np.linspace(138.8,107.6,22); wd=np.minimum(np.interp(yb,[107,120,138.8],[3.7,3.2,1.5]),VX(yb)+.25)
P=np.stack([wd[:,None]*X,np.repeat(yb[:,None],7,1),np.zeros((22,7))],-1); P[...,2]=sz(P[...,0]*0,P[...,1])-.55-.55*(1-X**2)-np.interp(yb,[130,138.8],[0,.8])[:,None]
kn=np.zeros((7,9,3)); th=np.linspace(0,np.pi,9)
for i,u in enumerate(np.linspace(0,1,7)):
    w=np.interp(u,[0,.15,.8,1],[1.25,1.55,2.5,2.3]); d=np.interp(u,[0,.2,.8,1],[1.0,1.5,1.6,.7]); y=138.3+u*5.0; zc=float(sz(0,min(y,140.5)))-.3+max(0,y-140.5)*.25
    kn[i]=np.c_[-w*np.cos(th),np.full(9,y),zc-d*np.sin(th)-.3]
out['tie']=join([slab(P,.3),slab(kn,.15)])
for k,(v,t) in out.items(): print(k,len(v),len(t))
import pickle; pickle.dump(out,open(WORK+'/suit.pkl','wb'))
