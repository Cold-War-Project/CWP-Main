"""Building icon: painted scene + brass frame + the building's good in the lower right (256x256, like the mod's older building icons)."""
import numpy as np,cv2
from PIL import Image,ImageDraw
from scene_paint import N,scene
def rr(box,r,n=256,s=4):
    m=Image.new('L',(n*s,n*s)); ImageDraw.Draw(m).rounded_rectangle([v*s for v in box],r*s,fill=255); return np.asarray(m.resize((n,n),Image.BOX)).astype(np.float32)/255
OUT,INN=rr((4,4,252,252),22),rr((8,8,248,248),18)
def background(im,crop=None,warm=.12,**look):
    "crop = (cx, cy, size) as fractions of width, height and the shorter side; look = seed, light, tolerance and low of scene_paint.scene"
    w,h=im.size; cx,cy,z=crop or (.5,.5,1); s=min(w,h)*z; x=min(max(cx*w-s/2,0),w-s); y=min(max(cy*h-s/2,0),h-s)
    a=np.asarray(im.convert('RGB').resize((N,N),Image.LANCZOS,box=(x,y,x+s,y+s))); a=cv2.resize(scene(a,**look),(240,240),interpolation=cv2.INTER_AREA).astype(np.float32)
    g=a.mean(-1,keepdims=True); a=a*(1-warm)+warm*(g*np.float32([1.12,1.0,.80])); return np.clip(a,0,255)
def compose(bg,obj=None,scale=.60,pos=(1.0,1.0)):
    C=np.zeros((256,256,3),np.float32); C[8:248,8:248]=bg
    sh=cv2.GaussianBlur(1-INN,(0,0),7); C*=(1-np.clip(sh*1.15,0,.8))[...,None]
    if obj is not None:
        o=obj.convert('RGBA'); o=o.crop(o.getchannel('A').point(lambda v:255*(v>110)).getbbox()); k=256*scale/max(o.size); o=o.resize((round(o.width*k),round(o.height*k)),Image.LANCZOS)
        L=Image.new('RGBA',(256,256)); L.paste(o,(int(12+(232-o.width)*pos[0]),int(12+(232-o.height)*pos[1]))); L=np.asarray(L).astype(np.float32); al=L[...,3]/255
        s2=cv2.GaussianBlur(al,(0,0),9)*.75; C*=(1-s2)[...,None]; C=C*(1-al[...,None])+L[...,:3]*al[...,None]
    t=np.linspace(0,1,256,dtype=np.float32)[:,None,None]; brass=np.float32([112,96,75])*(1-t)+np.float32([98,82,60])*t
    C=C*INN[...,None]+brass*(1-INN[...,None])
    drop=cv2.GaussianBlur(OUT,(0,0),2.2)*.75; al=OUT+drop*(1-OUT); C=C*(OUT/np.maximum(al,1e-4))[...,None]
    return Image.fromarray(np.clip(np.dstack([C,al*255]),0,255).astype(np.uint8),'RGBA')
