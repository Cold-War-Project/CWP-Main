"""Bone weights and body-shape offsets for a garment, taken from the body under it. Run second."""
import os
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
WORK = os.environ.get("CWP_CLOTHES_WORK", "/tmp/cwp_clothes")
os.makedirs(WORK, exist_ok=True)

from body import *; import pickle,trimesh
from scipy.spatial import cKDTree
import scipy.sparse as sp
B=mesh(ROOT+'male_body/male_body.mesh')[0]; H=mesh(ROOT+'male_head/male_head.mesh')[0]
BN=B['bones']; NB=len(BN); OFF=np.array([0,114.8,-5.9])
parent={b.name:(BN[int(b.p['pa'][0])] if 'pa' in b.p else None) for b in B['skel'].c}
bind=np.zeros((NB,4,4))
for i,b in enumerate(B['skel'].c):
    tx=b.p['tx'].reshape(4,3); bind[i,:3,:3]=tx[:3].T; bind[i,:3,3]=tx[3]; bind[i,3,3]=1   # inverse bind
def full(ix,w):
    W=np.zeros((len(ix),NB)); 
    for k in range(4): np.add.at(W,(np.arange(len(ix)),np.clip(ix[:,k],0,None)),np.where(ix[:,k]<0,0,w[:,k]))
    return W/W.sum(1,keepdims=True)
BW=full(B['ix'],B['w'])
BS={k:mesh(ROOT+f'male_body/blendshapes/male_body_bs_{k}.mesh')[0]['p']-B['p'] for k in('fat','gaunt','infant','old','thick','thin','shrink_arms','shrink_chest','shrink_belly')}
armb=np.array([any(s in b for s in('elbow','forearm','wrist','fi_','sleeve','prop','shoulder','deltoid')) for b in BN]); fing=np.array(['fi_' in b or 'wrist' in b for b in BN])
leg=np.array([any(s in b for s in('hip','knee','ankle','ftBall','ftToe','skirt')) for b in BN])
def transfer(v,arm=None):
    """weights and body-shape offsets for a garment vertex, from the body near it"""
    usable=BW[:,fing].sum(1)<.6
    isarm=BW[:,armb].sum(1)>.5
    src=np.where(usable)[0]; tr=cKDTree(B['p'][src]); d,i=tr.query(v,12); i=src[i]; wt=1/(d+.6)**2; wt/=wt.sum(1,keepdims=True)
    W=(BW[i]*wt[...,None]).sum(1); D={k:(b[i]*wt[...,None]).sum(1) for k,b in BS.items()}
    return W,D
def smooth(v,t,X,n,lock=None):
    key=np.unique(np.round(v,3),axis=0,return_inverse=True)[1].ravel(); m=key.max()+1; T=key[t]; e=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; e=np.r_[e,e[:,::-1]]
    A=sp.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(m,m)); A.data[:]=1; A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    Y=np.zeros((m,X.shape[1])); Y[key]=X
    for _ in range(n): Y=.5*Y+.5*(A@Y)
    return Y[key]
def rig(out):
    R={}; J=out['jacket']
    for n,(v,t) in out.items():
        base=v; 
        if n in('lapel','pocket','button'):    # ride on the jacket cloth under them
            pass
        W,D=transfer(v)
        s=np.where(v[:,0]>=0,1,-1)
        W[:,leg]*=.35; W/=W.sum(1,keepdims=True)
        R[n]=[v,t,W,D]
    for n in('jacket','shirt'):
        v,t,W,D=R[n]; W=smooth(v,t,W,6); D={k:smooth(v,t,d,8) for k,d in D.items()}; R[n]=[v,t,W,D]
    v,t,W,D=R['jacket']; tr=cKDTree(v)
    for n in('lapel','pocket','button'):
        q=R[n][0]; d,i=tr.query(q,6); wt=1/(d+.1)**2; wt/=wt.sum(1,keepdims=True); R[n][2]=(W[i]*wt[...,None]).sum(1); R[n][3]={k:(x[i]*wt[...,None]).sum(1) for k,x in D.items()}
    v2,t2,W2,D2=R['shirt']; tr2=cKDTree(v2); q=R['tie'][0]; d,i=tr2.query(q,8); wt=1/(d+.3)**2; wt/=wt.sum(1,keepdims=True); R['tie'][2]=(W2[i]*wt[...,None]).sum(1); R['tie'][3]={k:(x[i]*wt[...,None]).sum(1) for k,x in D2.items()}
    for n in R:   # the file holds four bones a vertex
        W=R[n][2]; ix=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,ix,1); w/=w.sum(1,keepdims=True); W4=np.zeros_like(W); np.put_along_axis(W4,ix,w,1); R[n][2]=W4; R[n]+= [ix,w]
    return R
def pose(name,frame=0):
    names,T,Q,S=anim(ROOT+f'male_body/{name}.anim'); names=[n.split(':')[-1] for n in names]; f=min(frame,len(T)-1)
    idx,Wd=world(names,T[f:f+1],Q[f:f+1],S[f:f+1],parent); M=np.zeros((NB,4,4))
    for i,b in enumerate(BN): M[i]=Wd[0,idx[b]]@bind[i] if b in idx else np.eye(4)
    return M
def skin(v,W,M): return np.einsum('vb,bij,vj->vi',W,M[:,:3],np.c_[v,np.ones(len(v))])
def headskin(M):
    return (H['p']+OFF)@M[BN.index('bn_sp_thoracic'),:3,:3].T+M[BN.index('bn_sp_thoracic'),:3,3]

if __name__ == "__main__":
    pickle.dump(rig(pickle.load(open(WORK+"/suit.pkl", "rb"))), open(WORK+"/rigged.pkl", "wb"))
