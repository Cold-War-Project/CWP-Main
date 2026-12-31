"""Reads the game's own body, poses and body shapes (never copied into the repo).

CWP_PORTRAITS points at the unpacked game/gfx/models/portraits folder, or at that folder of the installed game.
"""
import os
import struct
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path += [p for p in (str(Path(__file__).parent), str(Path(__file__).parent.parent)) if p not in sys.path]      # behind a garment's own folder (run.py)
WORK = os.environ.get("CWP_CLOTHES_WORK") or ("/tmp/cwp_clothes" if os.name == "posix" else os.path.join(tempfile.gettempdir(), "cwp_clothes"))
os.makedirs(WORK, exist_ok=True)

ROOT = Path(os.environ.get("CWP_PORTRAITS") or "game/gfx/models/portraits").as_posix() + "/"      # forward slashes on Windows too


class N:
    def __init__(s,name): s.name=name; s.p={}; s.c=[]
    def find(s,n):
        return next((x for x in s.c if x.name==n),None)
def load(path):
    b=open(path,'rb').read(); assert b[:4]==b'@@b@',b[:8]
    i=4; root=N('root'); st=[root]
    while i<len(b):
        c=b[i:i+1]
        if c==b'!':
            n=b[i+1]; name=b[i+2:i+2+n].rstrip(b'\0').decode('latin1'); i+=2+n; t=b[i:i+1]; i+=1
            cnt=struct.unpack_from('<I',b,i)[0]; i+=4
            if t==b'i': v=np.frombuffer(b,'<i4',cnt,i); i+=4*cnt
            elif t==b'f': v=np.frombuffer(b,'<f4',cnt,i); i+=4*cnt
            elif t==b's':
                v=[]
                for _ in range(cnt):
                    l=struct.unpack_from('<I',b,i)[0]; i+=4; v.append(b[i:i+l].rstrip(b'\0').decode('latin1')); i+=l
                v=v[0] if len(v)==1 else v
            else: raise ValueError((t,i))
            st[-1].p[name]=v
        elif c==b'[':
            d=0
            while b[i:i+1]==b'[': d+=1; i+=1
            e=b.index(b'\0',i); node=N(b[i:e].decode('latin1')); i=e+1
            st=st[:d]; st[-1].c.append(node); st.append(node)
        else: raise ValueError((c,i))
    return root
def q2m(q):
    q=q/np.linalg.norm(q,axis=-1,keepdims=True); x,y,z,w=np.moveaxis(q,-1,0)
    return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
def anim(path):
    r=load(path); inf=r.find('info'); n=int(inf.p['sa'][0]); J=[c for c in inf.c]; s=r.find('samples')
    T=[];Q=[];S=[]; it=iq=is_=0
    nt=sum('t' in c.p['sa'] for c in J); nq=sum('q' in c.p['sa'] for c in J); ns=sum('s' in c.p['sa'] for c in J)
    st=s.p.get('t'); st=st.reshape(n,nt,3) if nt else None; sq=s.p['q'].reshape(n,nq,4) if nq else None; ss=s.p['s'].reshape(n,ns,-1) if ns else None
    for c in J:
        f=c.p['sa']
        if 't' in f: T.append(st[:,it]); it+=1
        else: T.append(np.repeat(c.p['t'][None],n,0))
        if 'q' in f: Q.append(sq[:,iq]); iq+=1
        else: Q.append(np.repeat(c.p['q'][None],n,0))
        if 's' in f: S.append(ss[:,is_,:1]); is_+=1
        else: S.append(np.ones((n,1))*c.p['s'][:1])
    return [c.name for c in J],np.stack(T,1).astype(float),np.stack(Q,1).astype(float),np.stack(S,1).astype(float)
def world(names,T,Q,S,parent):
    n=T.shape[0]; W=np.zeros((n,len(names),4,4)); idx={b:i for i,b in enumerate(names)}
    L=np.zeros_like(W); L[...,:3,:3]=q2m(Q)*S[...,None]; L[...,:3,3]=T; L[...,3,3]=1
    done=set()
    def go(b):
        i=idx[b]
        if b in done: return
        p=parent.get(b)
        if p is None or p not in idx: W[:,i]=L[:,i]
        else: go(p); W[:,i]=W[:,idx[p]]@L[:,i]
        done.add(b)
    for b in names: go(b)
    return idx,W
