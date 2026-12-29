"""Read the finished game files back and draw them the way the game would: body shape, then pose."""
import os
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
WORK = os.environ.get("CWP_CLOTHES_WORK", "/tmp/cwp_clothes")
os.makedirs(WORK, exist_ok=True)

from scene import *; from fit import *; import re
D=sys.argv[1]+'/'; NM='cwp_male_suit_two_button_01'; m=mesh(D+NM+'.mesh')[0]
A=mesh(ROOT+'attachments/props/male_prop_apron/male_prop_apron.mesh')[0]
assert m['bones']==A['bones'],'bone names'; print('same skeleton as the apron', max(abs(a.p['tx']-b.p['tx']).max() for a,b in zip(m['skel'].c,A['skel'].c)))
def out_frac(x): f=np.cross(x['p'][x['tri'][:,1]]-x['p'][x['tri'][:,0]],x['p'][x['tri'][:,2]]-x['p'][x['tri'][:,0]]); return ((f*x['n'][x['tri']].sum(1)).sum(1)>0).mean()
print('winding ours %.3f apron %.3f'%(out_frac(m),out_frac(A)))
bs={k:mesh(D+f'{NM}_bs_{k}.mesh')[0]['p']-m['p'] for k in('fat','thin','old','thick','gaunt','infant')}
W=full(m['ix'],m['w'])
setup(2000,1000,32)
cases=[('male_body_idle1_1',60,{'old':.4},'navy'),('male_body_idle6_1',90,{'thick':.6},'grey_pinstripe'),('male_body_idle4_1',60,{'fat':.6},'charcoal')]
def tmat(st):
    M=bpy.data.materials.new(st); M.use_nodes=True; N=M.node_tree.nodes; K=M.node_tree.links; b=N['Principled BSDF']; i=N.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{WORK}/tex_{st}.png'); K.new(i.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.85; return M
for i,(an,f,b,st) in enumerate(cases):
    M=pose(an,f); dx=(i-1)*86; q=m['p']+sum(bs[k]*x for k,x in b.items())
    o=add('jacket',skin(q,W,M),m['tri'],dx,m=tmat(st)); me=o.data; ul=me.uv_layers.new(name='u'); c=m['uv'][m['tri'][:,[0,2,1]]].reshape(-1,2).copy(); c[:,1]=1-c[:,1]; ul.data.foreach_set('uv',c.ravel())
    # keep the authored normals
    n=skin(m['n'],W,np.concatenate([np.concatenate([M[:,:3,:3],np.zeros((NB,3,1))],2),M[:,3:]],1)); me.normals_split_custom_set_from_vertices(n[:,[0,2,1]].tolist())
    p=B['p']+sum(BS[k]*x for k,x in b.items())+BS['shrink_arms']+BS['shrink_chest']+BS['shrink_belly']; add('skin',skin(p,BW,M),B['tri'][B['p'][B['tri']][:,:,1].min(1)>76],dx); add('skin',headskin(M),H['tri'],dx)
shot(WORK+'/look.png',(0,0,126),390)
