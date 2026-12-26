"""Icons of the mod's own diplomatic actions in the lens toolbar (100x100), painted in grey, bronze and teal like vanilla's.

  python3 lens_icons.py        draws own/<drawing>.svg for every line of ICONS"""
import io,os
import cv2,numpy as np,resvg_py
from PIL import Image
from to_dds import save
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=f'{HERE}/../../gfx/interface/icons/lens_toolbar_icons/'
ICONS={'cwp_cw_broadcasting':'broadcasting','cwp_cw_technical_assistance':'technical_assistance'}
def icon(drawing):
    svg=open(f'{HERE}/own/{drawing}.svg',encoding='utf-8').read(); a=np.asarray(Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg,width=800,height=800)))).convert('RGBA')).astype(np.float32); m=a[...,3]/255; c=a[...,:3]
    g=cv2.GaussianBlur(c.mean(-1),(0,0),5); e=np.clip((cv2.Sobel(g,cv2.CV_32F,0,1)+.6*cv2.Sobel(g,cv2.CV_32F,1,0))*.02,-.22,.22); n=np.random.default_rng(1).normal(0,1,(100,100)).astype(np.float32); n=cv2.resize(n,(800,800),interpolation=cv2.INTER_CUBIC)      # light from the upper left, uneven paint
    c=c*(1+e+.05*n)[...,None]; shadow=np.roll(cv2.GaussianBlur(m,(0,0),14),(10,8),(0,1))*.7; shadow[:10]=0; shadow[:,:8]=0; al=m+shadow*(1-m); q=cv2.resize(np.dstack([c*m[...,None],al*255]),(94,94),interpolation=cv2.INTER_AREA); q[...,:3]/=np.maximum(q[...,3:]/255,1e-3)
    im=Image.new('RGBA',(100,100)); im.paste(Image.fromarray(np.clip(q,0,255).astype(np.uint8),'RGBA'),(3,3)); return im
if __name__=='__main__':
    for name,drawing in ICONS.items(): save(icon(drawing),f'{OUT}{name}.dds')
