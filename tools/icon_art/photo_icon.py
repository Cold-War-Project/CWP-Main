"""Photo -> cut-out icon (256x256) with a drop shadow, like the mod's older technology icons.

photo_icon.py <photo> <isnet.onnx> <out.png> ['{"soft":330}']
The background is removed with ISNet (isnet-general-use.onnx from the rembg releases)."""
import sys,os,json,numpy as np,cv2
from PIL import Image
_s={}
def net(model):
    import onnxruntime as o
    if model not in _s:
        so=o.SessionOptions(); so.intra_op_num_threads=int(os.environ.get('THREADS','4')); _s[model]=o.InferenceSession(model,so,providers=['CPUExecutionProvider'])
    return _s[model]
def mask(im,model):
    s=net(model); n=s.get_inputs()[0]; a=np.asarray(im.convert('RGB').resize((1024,1024),3)).astype(np.float32)/255
    if 'isnet' in model: a=a-.5
    else: a=(a-np.float32([.485,.456,.406]))/np.float32([.229,.224,.225])
    m=s.run(None,{n.name:a.transpose(2,0,1)[None].astype(np.float32)})[0].squeeze()
    if 'isnet' not in model: m=1/(1+np.exp(-m))
    else: m=(m-m.min())/(m.max()-m.min()+1e-6)
    return cv2.resize(m,im.size,interpolation=cv2.INTER_LINEAR)
def paint(rgb):
    "flatten texture into brush-like areas, then lift contrast and colour a little"
    a=cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR)
    a=cv2.edgePreservingFilter(a,flags=1,sigma_s=12,sigma_r=.18)
    b=cv2.GaussianBlur(a,(0,0),1.4); a=cv2.addWeighted(a,1.7,b,-.7,0)
    l=cv2.cvtColor(a,cv2.COLOR_BGR2LAB); l[...,0]=cv2.addWeighted(cv2.createCLAHE(1.6,(4,4)).apply(l[...,0]),.6,l[...,0],.4,0); a=cv2.cvtColor(l,cv2.COLOR_LAB2BGR)
    h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV); h[...,1]=np.clip(h[...,1]*1.18,0,255).astype(np.uint8)
    return cv2.cvtColor(h,cv2.COLOR_HSV2RGB)
def icon(im,m,size=256,box=232,keep=.08):
    m=np.clip((m-.12)/.76,0,1); n,lab,st,_=cv2.connectedComponentsWithStats((m>.5).astype(np.uint8))
    if n>2:
        big=st[1:,4].max(); bad=np.isin(lab,[i for i in range(1,n) if st[i,4]<keep*big]); m[cv2.dilate(bad.astype(np.uint8),np.ones((5,5)))>0]*=0
    ys,xs=np.where(m>.4); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    a=np.asarray(im.convert('RGB'))[y0:y1,x0:x1]; m=m[y0:y1,x0:x1]; k=box/max(m.shape)
    s=(max(1,round(m.shape[1]*k)),max(1,round(m.shape[0]*k))); it=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC
    a=paint(cv2.resize(a,s,interpolation=it)); m=np.clip(cv2.resize(m.astype(np.float32),s,interpolation=it),0,1)
    # pull edge colours from inside, so no background halo stays
    core=(m>.93).astype(np.uint8); f=cv2.GaussianBlur(a.astype(np.float32)*core[...,None],(0,0),2.5); w=cv2.GaussianBlur(core.astype(np.float32),(0,0),2.5)[...,None]
    a=np.where((core[...,None]==0)&(w>.02),f/np.maximum(w,.02),a)
    A=np.zeros((size,size),np.float32); C=np.zeros((size,size,3),np.float32); y=(size-s[1])//2-3; x=(size-s[0])//2-3
    A[y:y+s[1],x:x+s[0]]=m; C[y:y+s[1],x:x+s[0]]=a
    sh=cv2.GaussianBlur(np.roll(A,(6,6),(0,1)),(0,0),5)*.85; al=A+sh*(1-A); C=C*(A/np.maximum(al,1e-4))[...,None]
    return Image.fromarray(np.clip(np.dstack([C,al*255]),0,255).astype(np.uint8),'RGBA')

def is_bw(im):
    a=np.asarray(im.convert('RGB').resize((64,64))).astype(int); return (a.max(-1)-a.min(-1)).mean()<14
def tint(im):
    "black and white photos get the cool shadows and warm lights of a hand-coloured print"
    g=np.asarray(im.convert('RGB')).astype(np.float32).mean(-1,keepdims=True); k=g/255
    return Image.fromarray(np.clip(g*(np.float32([.90,.98,1.10])*(1-k)+np.float32([1.10,1.01,.86])*k),0,255).astype(np.uint8))
def cutout(im,model,crop=None,soft=None,only=None,one=False,bright=None,keep=.08,poly=None):
    """crop: part of the photo to use (x0,y0,x1,y1 as fractions); only: same, but applied to the mask after detection;
    soft: find the subject on a copy this many pixels wide (keeps lattices, towers and machines whole);
    one: keep only the largest piece; bright: gamma; keep: drop pieces smaller than this share of the largest;
    poly: outlines drawn by hand, lists of (x,y) fractions, used instead of ISNet."""
    im=im.convert('RGB'); w,h=im.size
    if crop: im=im.crop((int(crop[0]*w),int(crop[1]*h),int(crop[2]*w),int(crop[3]*h)))
    im.thumbnail((1000,1000)); w,h=im.size
    if poly:
        m=np.zeros((h,w),np.uint8)
        for p in poly: cv2.fillPoly(m,[np.int32([(x*w,y*h) for x,y in p])],255)
        m=cv2.GaussianBlur(m,(0,0),2).astype(np.float32)/255
    elif soft: m=mask(im.resize((soft,round(h*soft/w))),model); m=np.asarray(Image.fromarray(m.astype(np.float32)).resize((w,h),3)).clip(0,1)
    else: m=mask(im,model)
    if only:
        z=np.zeros_like(m); q=np.s_[int(only[1]*h):int(only[3]*h),int(only[0]*w):int(only[2]*w)]; z[q]=m[q]; m=z
    if one:
        n,lab,st,_=cv2.connectedComponentsWithStats((m>.25).astype(np.uint8)); m=m*(cv2.dilate((lab==1+st[1:,4].argmax()).astype(np.uint8),np.ones((5,5)))>0)
    if is_bw(im): im=tint(im)
    if bright: im=Image.fromarray(np.clip((np.asarray(im)/255.)**(1/bright)*255,0,255).astype(np.uint8))
    return icon(im,m,keep=keep)
if __name__=='__main__': cutout(Image.open(sys.argv[1]),sys.argv[2],**json.loads(sys.argv[4] if len(sys.argv)>4 else '{}')).save(sys.argv[3])
