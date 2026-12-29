"""Original two-button lounge suit jacket + shirt + tie, shaped around the game's body (which is only measured)."""
import os
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
WORK = os.environ.get("CWP_CLOTHES_WORK", "/tmp/cwp_clothes")
os.makedirs(WORK, exist_ok=True)

import numpy as np, trimesh
from body import *
from scipy.spatial import cKDTree, ConvexHull
from scipy import ndimage as ni
from skimage import measure
from matplotlib.path import Path as MP
B=mesh(ROOT+'male_body/male_body.mesh')[0]; H=mesh(ROOT+'male_head/male_head.mesh')[0]
OFF=np.array([0,114.8,-5.9]); hp=H['p']+OFF
dom=np.array([B['bones'][B['ix'][i,B['w'][i].argmax()]] for i in range(len(B['p']))])
isarm=np.array([any(s in d for s in('elbow','forearm','wrist','fi_','sleeve','prop','shoulder','deltoid')) for d in dom])
bm=trimesh.Trimesh(B['p'],B['tri'],process=False)
def dense(v,t,n,seed=0):
    m=trimesh.Trimesh(v,t,process=False); return trimesh.sample.sample_surface(m,n,seed=seed)[0]
tt=B['tri'][~isarm[B['tri']].all(1)]
S=np.r_[dense(B['p'],tt,60000),dense(hp,H['tri'],40000)]
S=S[(abs(S[:,0])<17.8)]
# ---- grid
h=.6; lo=np.array([-62,60,-26.]); hi=np.array([62,152,22.]); N=((hi-lo)/h).astype(int)+1
ax=[lo[i]+h*np.arange(N[i]) for i in range(3)]
XZ=np.stack(np.meshgrid(ax[0],ax[2],indexing='ij'),-1).reshape(-1,2)
occ=np.zeros(N,bool); hullcache=[]
for j,y in enumerate(ax[1]):
    q=S[abs(S[:,1]-y)<1.2][:,[0,2]]
    if y>141: q=q[(abs(q[:,0])<max(6,17.8-(y-141)*2.2))]
    if len(q)<8: hullcache.append(None); continue
    hu=q[ConvexHull(q).vertices]; hullcache.append(hu)
    occ[:,j,:]=MP(hu).contains_points(XZ).reshape(N[0],N[2])
def seg(a,b,ra,rb,G):
    ab=b-a; t=np.clip(((G-a)@ab)/(ab@ab),0,1); return np.linalg.norm(G-a-t[...,None]*ab,axis=-1)-(ra+(rb-ra)*t)
G=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
sd=(ni.distance_transform_edt(~occ)-ni.distance_transform_edt(occ))*h
ey=np.interp(G[...,1],[60,75,90,104,112,125,137,150],[3.2,2.8,2.2,1.9,2.0,1.7,1.3,1.0])
f=ni.gaussian_filter(sd,2.0)-ey
sho=np.array([17.0,136.6,-1.6]); elb=np.array([34.2,117.2,.6]); wri=np.array([49.9,98.6,-5.6]); end=wri+(wri-elb)*.02
arms=[]
for s in(1,-1):
    k=np.array([s,1,1]); arms.append(np.minimum(seg(sho*k,elb*k,7.6,6.5,G),seg(elb*k,end*k,6.5,4.9,G)))
a=np.minimum(*arms)
kk=2.6; m=np.clip(.5+.5*(a-f)/kk,0,1); f=a*(1-m)+f*m-kk*m*(1-m)
f=ni.gaussian_filter(f,1.0)
# folds: gentle, asymmetrical, at elbow, forearm, waist
def fold(G):
    d=0
    for s in(1,-1):
        k=np.array([s,1,1]); ab=(end-elb)*k; u=((G-elb*k)@ab)/np.linalg.norm(ab)
        w=np.exp(-((u-1)/6.5)**2)*(s*G[...,0]>27); w2=np.exp(-((u-17)/6)**2)*(s*G[...,0]>38)
        d=d+.34*w*np.sin(u*1.1+G[...,2]*.55+s*.6+.8*np.sin(G[...,2]*.4+s))+.16*w2*np.sin(u*.9-G[...,2]*.6+s)
    wy=np.exp(-((G[...,1]-107)/8)**2)*np.clip((22-abs(G[...,0]))/4,0,1)
    d=d+.22*wy*np.sin((G[...,1]-107)*.75-abs(G[...,0])*.42)
    return d
f=f+fold(G)
def surf(f,step=1):
    v,t,_,_=measure.marching_cubes(f,0,spacing=(h,)*3); v=v+lo
    m=trimesh.Trimesh(v,t); m=max(m.split(only_watertight=False),key=lambda c:len(c.faces)); m.fix_normals(); return m
J=surf(f)
print('jacket raw',len(J.vertices),J.bounds.round(1).tolist())
def clip(v,t,g):
    """keep g>0, cutting triangles exactly on g=0"""
    g=np.where(abs(g)<1e-6,1e-6,g); ins=g[t]>0; n=ins.sum(1); out=[t[n==3]]; V=list(v); cache={}
    def cut(a,b):
        k=(min(a,b),max(a,b))
        if k not in cache:
            u=g[a]/(g[a]-g[b]); cache[k]=len(V); V.append(v[a]+(v[b]-v[a])*u)
        return cache[k]
    new=[]
    for q,ii in zip(t[(n>0)&(n<3)],ins[(n>0)&(n<3)]):
        if ii.sum()==1:
            r=ii.argmax(); a,b,c=np.roll(q,-r); new.append([a,cut(a,b),cut(a,c)])
        else:
            r=(~ii).argmax(); a,b,c=np.roll(q,-r); x,y=cut(a,b),cut(a,c); new+= [[x,b,c],[x,c,y]]
    t=np.r_[out[0],np.array(new,int).reshape(-1,3)]; V=np.array(V); u,inv=np.unique(t,return_inverse=True); return V[u],inv.reshape(-1,3)
def decimate(m,n):
    import fast_simplification as fs
    v,t=fs.simplify(np.asarray(m.vertices,np.float32),np.asarray(m.faces),target_count=n); return np.array(v,float),np.array(t)
def frontz(m):
    """z of the front (-z) surface over an xy grid, as a function"""
    gx=np.arange(-26,26.01,.4); gy=np.arange(70,152,.4); X,Y=np.meshgrid(gx,gy,indexing='ij')
    v,t=np.asarray(m.vertices),np.asarray(m.faces); D=dense(v,t,400000)
    D=D[(abs(D[:,0])<26)&(D[:,2]<4)]; ix=((D[:,0]+26)/.4).round().astype(int); iy=((D[:,1]-70)/.4).round().astype(int); ok=(iy>=0)&(iy<len(gy))
    Z=np.full(X.shape,99.); np.minimum.at(Z,(ix[ok],iy[ok]),D[ok,2]); bad=Z>90; i=ni.distance_transform_edt(bad,return_distances=False,return_indices=True); Z=Z[tuple(i)]; Z=ni.gaussian_filter(Z,.8)
    def q(x,y):
        x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); r=ni.map_coordinates(Z,[(x.ravel()+26)/.4,(y.ravel()-70)/.4],order=1,mode='nearest').reshape(x.shape); return r if r.ndim else float(r)
    return q
jz=frontz(J)
# neck ellipse from the head, per height
def neck(y):
    q=hp[abs(hp[:,1]-y)<1.3]; q=q[(abs(q[:,0])<9)]
    return q[:,0].max(),q[:,2].min(),q[:,2].max()
for y in range(140,156,2): print('neck',y,np.round(neck(y),1))
