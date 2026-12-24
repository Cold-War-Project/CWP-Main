"""PNG -> DXT5 .dds with full mipmaps (Pillow's BC3 encoder), header like the mod's other icons."""
import sys,struct
from PIL import Image
import io,numpy as np
def bc3(im):
    w,h=im.size; W,H=max(4,(w+3)//4*4),max(4,(h+3)//4*4)
    if (W,H)!=(w,h):
        a=np.asarray(im); a=np.pad(a,((0,H-h),(0,W-w),(0,0)),mode='edge'); im=Image.fromarray(a,'RGBA')
    b=io.BytesIO(); im.save(b,'DDS',pixel_format='DXT5'); return b.getvalue()[128:]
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
