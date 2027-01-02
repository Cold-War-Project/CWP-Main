"""PNG -> DXT5 .dds with full mipmaps (Pillow's BC3 encoder), header like the mod's other icons."""
import sys,struct
from PIL import Image
import io,numpy as np
def bc3(im):
    w,h=im.size; W,H=max(4,(w+3)//4*4),max(4,(h+3)//4*4)
    if (W,H)!=(w,h):
        a=np.asarray(im); a=np.pad(a,((0,H-h),(0,W-w),(0,0)),mode='edge'); im=Image.fromarray(a,'RGBA')
    b=io.BytesIO(); im.save(b,'DDS',pixel_format='DXT5'); d=np.frombuffer(b.getvalue()[128:],np.uint8).reshape(-1,16).copy(); d[:,8:]=colour_blocks(im); return d.tobytes()
def colour_blocks(im):
    "colour halves of the blocks. Pillow picks the corners of the colour box, which turns red on yellow or green on white ragged; this fits a line through each block's colours"
    a=np.asarray(im).astype(np.float32); h,w=a.shape[:2]; a=a.reshape(h//4,4,w//4,4,4).swapaxes(1,2).reshape(-1,16,4); c,k=a[...,:3],a[...,3:]/255+1e-3; best=None
    mean=(c*k).sum(1,keepdims=True)/k.sum(1,keepdims=True); d=(c-mean)*np.sqrt(k); axis=np.linalg.eigh(np.einsum('nij,nik->njk',d,d))[1][...,2]; s=np.einsum('nij,nj->ni',c-mean,axis); s=np.where(k[...,0]>.02,s,0)
    e0,e1=mean[:,0]+axis*s.max(1,keepdims=True),mean[:,0]+axis*s.min(1,keepdims=True); top=np.float32([31,63,31])
    for _ in range(4):
        q0,q1=(np.clip(np.round(e*top/255),0,top).astype(np.int64) for e in (e0,e1)); v0,v1=(q[:,0]<<11|q[:,1]<<5|q[:,2] for q in (q0,q1)); f=v0<v1; v0,v1=np.where(f,v1,v0),np.where(f,v0,v1); q0,q1=np.where(f[:,None],q1,q0),np.where(f[:,None],q0,q1)
        g=lambda q:np.stack([q[:,0]<<3|q[:,0]>>2,q[:,1]<<2|q[:,1]>>4,q[:,2]<<3|q[:,2]>>2],1).astype(np.float32); p0,p1=g(q0),g(q1); pal=np.stack([p0,p1,(2*p0+p1)/3,(p0+2*p1)/3],1)
        err=((c[:,:,None]-pal[:,None])**2).sum(-1); i=np.where((v0==v1)[:,None],0,err.argmin(-1)); cost=(np.take_along_axis(err,i[...,None],2)[...,0]*k[...,0]).sum(1)
        new=(v0,v1,i,cost)
        if best is None: best=new
        else: m=cost<best[3]; best=tuple(np.where(m[:,None] if x.ndim==2 else m,x,y) for x,y in zip(new,best))
        u=np.float32([1,0,2/3,1/3])[i]; W=k[...,0]; A,B,D=(W*u*u).sum(1),(W*u*(1-u)).sum(1),(W*(1-u)**2).sum(1); X,Y=((W*u)[...,None]*c).sum(1),((W*(1-u))[...,None]*c).sum(1); det=A*D-B*B; ok=(det>1e-4)[:,None]; det=np.where(det>1e-4,det,1)[:,None]   # least squares for the next round
        e0,e1=np.where(ok,(D[:,None]*X-B[:,None]*Y)/det,p0),np.where(ok,(A[:,None]*Y-B[:,None]*X)/det,p1)
    v0,v1,i,_=best; bits=(i.astype(np.uint32)<<(2*np.arange(16,dtype=np.uint32))).sum(1).astype('<u4'); return np.concatenate([np.stack([v0,v1],1).astype('<u2').view(np.uint8).reshape(-1,4),bits.view(np.uint8).reshape(-1,4)],1)
def premul_resize(im,s):
    a=np.asarray(im).astype(np.float32); al=a[...,3:]/255; p=np.dstack([a[...,:3]*al,a[...,3]])
    c=[np.asarray(Image.fromarray(p[...,i]).resize(s,Image.BOX)) for i in range(4)]
    o=np.dstack(c); o[...,:3]/=np.maximum(o[...,3:]/255,1e-3); return Image.fromarray(np.clip(o,0,255).round().astype(np.uint8),'RGBA')
def save(im,path):
    im=im.convert('RGBA'); w,h=[(v+3)//4*4 for v in im.size]              # the game wants sides that divide by 4
    if (w,h)!=im.size: pad=Image.new('RGBA',(w,h)); pad.paste(im,((w-im.width)//2,(h-im.height)//2)); im=pad
    lv=[]; cur=im
    while 1:
        lv.append(bc3(cur))
        if cur.size==(1,1): break
        cur=premul_resize(cur,(max(1,cur.width//2),max(1,cur.height//2)))
    n=len(lv)
    hd=b'DDS '+struct.pack('<7I',124,0x1|0x2|0x4|0x1000|0x20000|0x80000,h,w,len(lv[0]),0,n)+b'\0'*44+struct.pack('<2I4s5I',32,4,b'DXT5',0,0,0,0,0)+struct.pack('<5I',0x1000|0x8|0x400000,0,0,0,0)
    assert len(hd)==128; open(path,'wb').write(hd+b''.join(lv))
if __name__=='__main__': save(Image.open(sys.argv[1]),sys.argv[2])
