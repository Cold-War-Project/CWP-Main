"""UVs, painted textures (Blender bake) and game files for the suit."""
import os
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
WORK = os.environ.get("CWP_CLOTHES_WORK", "/tmp/cwp_clothes")
os.makedirs(WORK, exist_ok=True)

from scene import *; from fit import *; import os,sys,dds,pdxdata
from PIL import Image
OUT=sys.argv[1]; SZ=1024; NAME='cwp_male_suit_two_button_01'
R=pickle.load(open(WORK+'/rigged.pkl','rb')); ORDER=['jacket','lapel','pocket','button','shirt','tie']
sho=np.array([17.0,136.6,-1.6]); elb=np.array([34.2,117.2,.6]); wri=np.array([49.9,98.6,-5.6])
def box(u,v,b): return np.stack([b[0]+np.clip(u,0,1)*(b[2]-b[0]),b[1]+np.clip(v,0,1)*(b[3]-b[1])],-1)
def uvs(n,v,t):
    """uv for each triangle corner (v counts from the top, as in the game)"""
    q=v[t]; c=q.mean(1); o=np.zeros((len(t),3,2)); pad=.006
    def wrap(a,ref): return ref+(a-ref+np.pi)%(2*np.pi)-np.pi
    if n=='jacket':
        ax_=(wri-sho)/np.linalg.norm(wri-sho)
        for s in(1,-1):
            k=np.array([s,1,1]); w=R['jacket'][2]; ar=w[:,[i for i,b in enumerate(BN) if ('_l_' if s>0 else '_r_') in b and any(z in b for z in('elbow','forearm','wrist','sleeve','shoulder','deltoid'))]].sum(1)
            sel=(ar[t].mean(1)>.6)&(c[:,0]*s>17)
            p=q[sel]-sho*k; al=p@(ax_*k); ce=np.interp(al,[0,25,48],[0,1,0])[...,None]*np.array([0,0,2.2]); p=p-ce; a=np.arctan2(p[...,2],p @ np.cross(ax_*k,[0,0,1])); m_=np.arctan2(np.sin(a).mean(1),np.cos(a).mean(1))[:,None]; a=wrap(a,m_)
            o[sel]=box((a/(2*np.pi)+.5)*.92+.04,(al+9)/66,(0 if s>0 else .5,.44,.5 if s>0 else 1,.70)); 
            if s>0: done=sel.copy()
            else: done|=sel
        p=q[~done]; a=np.arctan2(p[...,0],-(p[...,2]+2.5)); m_=np.arctan2(np.sin(a).mean(1),np.cos(a).mean(1))[:,None]; a=wrap(a,m_)
        o[~done]=box((a/(2*np.pi)+.5)*.92+.04,(148-p[...,1])/77,(0,0,1,.44))
    elif n=='lapel':
        back=c[:,2]>1.; o[~back]=box((q[~back][...,0]+16)/32,(147-q[~back][...,1])/42,(.01,.71,.37,.99)); o[back]=box((q[back][...,0]+16)/32,(q[back][...,2])/16,(.01,.97,.37,.998))
    elif n=='pocket': o=box((q[...,0]+16)/32,(130-q[...,1])/60,(.38,.71,.58,.99))
    elif n=='shirt':
        cu=abs(c[:,0])>30; o[~cu]=box((q[~cu][...,0]+13)/26,(149-q[~cu][...,1]+np.clip(q[~cu][...,2],0,9)*0)/47,(.59,.71,.80,.94)); o[cu]=box((abs(q[cu][...,0])-44)/14,(q[cu][...,2]+12)/14,(.59,.95,.80,.995))
    elif n=='tie': o=box((q[...,0]+5)/10,(145-q[...,1])/40,(.81,.71,.90,.995))
    else: o=box((q[...,0]*0+.5)+(q[...,2]*0),q[...,1]*0+.5,(.92,.8,.98,.9)); 
    return o
setup(64,64,16); s=bpy.context.scene
V=[];T=[];UV=[];PI=[];k=0
for i,n in enumerate(ORDER):
    v,t=R[n][:2]; V.append(v);T.append(t+k);UV.append(uvs(n,v,t));PI+= [i]*len(t);k+=len(v)
V=np.concatenate(V);T=np.concatenate(T);UV=np.concatenate(UV);PI=np.array(PI)
W=np.concatenate([R[n][2] for n in ORDER]); DL={b:np.concatenate([R[n][3][b] for n in ORDER]) for b in('fat','gaunt','infant','old','thick','thin')}
e=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1)>1e-6; T,UV,PI=T[e],UV[e],PI[e]
STYLES={'navy':((.012,.017,.034),(.20,.012,.02),(.75,.76,.78),0),'charcoal':((.022,.022,.024),(.02,.035,.10),(.75,.76,.78),0),'grey_pinstripe':((.060,.063,.07),(.055,.012,.03),(.56,.66,.80),1)}
me=bpy.data.meshes.new(NAME); me.from_pydata(V[:,[0,2,1]].tolist(),[],T[:,[0,2,1]].tolist()); ob=bpy.data.objects.new(NAME,me); s.collection.objects.link(ob)
assert len(me.polygons)==len(T)
ul=me.uv_layers.new(name='u0'); L=np.zeros((len(T)*3,2)); L[0::3]=UV[:,0];L[1::3]=UV[:,2];L[2::3]=UV[:,1]; L[:,1]=1-L[:,1]; ul.data.foreach_set('uv',L.ravel()); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(52))
st_=UV[...,0]*0; jk=PI==0; tor=jk&(UV[...,1].max(1)<=.4401); st_[tor]=UV[tor][...,0]*108; slv=jk&~tor; st_[slv]=UV[slv][...,0]*92; oth=~jk; st_[oth]=V[T[oth]][...,0]
u2=me.uv_layers.new(name='stripe'); L=np.zeros((len(T)*3,2)); L[0::3,0]=st_[:,0];L[1::3,0]=st_[:,2];L[2::3,0]=st_[:,1]; u2.data.foreach_set('uv',L.ravel()); me.uv_layers.active=me.uv_layers['u0']
def fabric(part,style):
    c,tie,sh,pin=STYLES[style]; m=bpy.data.materials.new(part+style); m.use_nodes=True; N=m.node_tree.nodes; K=m.node_tree.links; b=N['Principled BSDF']; g=N.new('ShaderNodeNewGeometry')
    col={'tie':tie,'shirt':sh,'button':tuple(x*.35 for x in c)}.get(part,c)
    no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.22; no.inputs['Detail'].default_value=8; K.new(g.outputs['Position'],no.inputs['Vector'])
    fi=N.new('ShaderNodeTexNoise'); fi.inputs['Scale'].default_value=3.0; fi.inputs['Detail'].default_value=2; K.new(g.outputs['Position'],fi.inputs['Vector'])
    ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=5; ao.samples=8
    def math_(op,a,b_): x=N.new('ShaderNodeMath'); x.operation=op; [K.new(z,x.inputs[i]) if hasattr(z,'links') else setattr(x.inputs[i],'default_value',z) for i,z in enumerate((a,b_))]; return x.outputs[0]
    f=math_('ADD',.72,math_('ADD',math_('MULTIPLY',no.outputs['Fac'],.35),math_('MULTIPLY',fi.outputs['Fac'],.22))); f=math_('MULTIPLY',f,math_('ADD',.42,math_('MULTIPLY',ao.outputs['AO'],.62)))
    base=N.new('ShaderNodeRGB'); base.outputs[0].default_value=(*col,1); cur=base.outputs[0]
    sp_=N.new('ShaderNodeSeparateXYZ'); K.new(g.outputs['Position'],sp_.inputs[0])
    def stripe(axis,period,width,colour):
        nonlocal cur
        w=math_('LESS_THAN',math_('MODULO',math_('ADD',axis,1000*period),period),width); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; K.new(w,mx.inputs['Factor']); K.new(cur,mx.inputs[6]); mx.inputs[7].default_value=(*colour,1); cur=mx.outputs[2]
    if part=='tie' and style!='navy': stripe(math_('ADD',sp_.outputs['X'],math_('MULTIPLY',sp_.outputs['Z'],-1.)),3.2,.7,tuple(min(1,x*4+.03) for x in tie))
    if pin and part in('jacket','lapel','pocket'):
        um=N.new('ShaderNodeUVMap'); um.uv_map='stripe'; sx=N.new('ShaderNodeSeparateXYZ'); K.new(um.outputs[0],sx.inputs[0]); stripe(sx.outputs['X'],1.35,.13,(.17,.175,.19))
    mu=N.new('ShaderNodeVectorMath'); mu.operation='SCALE'; K.new(cur,mu.inputs[0]); K.new(f,mu.inputs['Scale']); em=N.new('ShaderNodeEmission'); K.new(mu.outputs[0],em.inputs[0]); K.new(em.outputs[0],N['Material Output'].inputs[0])
    im=N.new('ShaderNodeTexImage'); im.name='BAKE'; m['f']=1; return m
def bake(kind,mats):
    img=bpy.data.images.new('b',SZ,SZ,float_buffer=(kind=='EMIT')); me.materials.clear()
    for m in mats: me.materials.append(m); m.node_tree.nodes['BAKE'].image=img; m.node_tree.nodes.active=m.node_tree.nodes['BAKE']
    me.polygons.foreach_set('material_index',PI.astype(np.int32)); bpy.context.view_layer.objects.active=ob; ob.select_set(True); bpy.ops.object.bake(type=kind,margin=8); a=np.array(img.pixels[:]).reshape(SZ,SZ,4)[::-1]; return a
s.cycles.samples=16
for st in STYLES:
    a=np.clip(bake('EMIT',[fabric(p,st) for p in ORDER])[...,:3],0,1); a=np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055); dds.save(f'{OUT}/{NAME}_{st}_diffuse.dds',np.dstack([a*255,np.full((SZ,SZ),255.)])[...,:3],'DXT1'); Image.fromarray((a*255).astype('uint8')).save(f'{WORK}/tex_{st}.png')
# fine cloth grain and soft creases for the normal map, made in texture space
rg=np.random.default_rng(3); from scipy import ndimage as ni
hgt=ni.gaussian_filter(rg.normal(size=(SZ,SZ)),(.7,.7),mode='wrap')*.5+ni.gaussian_filter(rg.normal(size=(SZ,SZ)),(5,14),mode='wrap')*14
gy,gx=np.gradient(hgt); nx,ny=np.clip(-gx*.16,-.5,.5),np.clip(-gy*.16,-.5,.5); y0,x0=np.mgrid[0:SZ,0:SZ]/SZ; plain=(y0>.71)&(x0>.80); nx[plain]*=.25; ny[plain]*=.25
X=(nx*.5+.5)*255; Y=(ny*.5+.5)*255; dds.save(f'{OUT}/{NAME}_normal.dds',np.dstack([X,X,X*0,Y]),'DXT5')
P=np.zeros((SZ,SZ,4)); P[...,3]=240; P[plain,3]=170; tie=(y0>.705)&(x0>.805)&(x0<.905); P[tie,1]=40; P[tie,3]=135; dds.save(f'{OUT}/{NAME}_properties.dds',P,'DXT5')
# ---- vertices: one for each distinct source vertex, uv and normal
cn=np.zeros(len(T)*9); me.corner_normals.foreach_get('vector',cn); cn=cn.reshape(-1,3,3)[:,[0,2,1]][...,[0,2,1]]
key=np.concatenate([T[...,None],np.round(UV,5),np.round(cn,3)],-1).reshape(-1,6); _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); tri=inv.reshape(-1,3); src=T.reshape(-1)[first]; uv=UV.reshape(-1,2)[first]; nor=cn.reshape(-1,3)[first]
print('vertices',len(src),'triangles',len(tri))
def tang(p,n):
    a,b,c=(p[tri[:,i]] for i in range(3)); d1,d2=uv[tri[:,1]]-uv[tri[:,0]],uv[tri[:,2]]-uv[tri[:,0]]; det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]; ok=abs(det)>1e-12; q=np.where(ok,det,1)[:,None]; e1,e2=b-a,c-a; tg=(e1*d2[:,1:]-e2*d1[:,1:])/q; bt=(e2*d1[:,:1]-e1*d2[:,:1])/q; tg[~ok]=e1[~ok]; bt[~ok]=0
    X=np.zeros_like(p);Y=np.zeros_like(p)
    for i in range(3): np.add.at(X,tri[:,i],tg/(np.linalg.norm(tg,axis=1)[:,None]+1e-12)); np.add.at(Y,tri[:,i],bt)
    X-=n*(X*n).sum(1)[:,None]; w=np.linalg.norm(X,axis=1)<1e-5; X[w]=np.cross(n[w],np.where(abs(n[w][:,:1])<.9,[[1,0,0]],[[0,1,0]])); X/=np.linalg.norm(X,axis=1)[:,None]; sg=np.sign((np.cross(n,X)*Y).sum(1)); sg[sg==0]=1; return np.c_[X,sg]
ix=np.argsort(-W[src],1)[:,:4]; wt=np.take_along_axis(W[src],ix,1); wt/=wt.sum(1,keepdims=True); ix=np.where(wt<1e-6,-1,ix); wt=np.where(ix<0,0,wt)
def write(path,name,p,skinned,n=nor):
    r=pdxdata.Node('').set('pdxasset','i',[1,0]); m=r.add('object').add(name); g=m.add('mesh')
    for k_,ty,a in(('p','f',p),('n','f',n),('ta','f',tang(p,n)),('u0','f',uv),('u1','f',uv),('tri','i',tri)): g.set(k_,ty,np.asarray(a).ravel().tolist())
    lo,hi=p.min(0),p.max(0); c=(lo+hi)/2; g.set('boundingsphere','f',[*c.tolist(),float(np.linalg.norm(p-c,axis=1).max())]); g.add('aabb').set('min','f',lo.tolist()).set('max','f',hi.tolist())
    g.add('material').set('shader','s',['portrait_attachment']).set('diff','s',[NAME+'_navy_diffuse.dds']).set('n','s',[NAME+'_normal.dds']).set('spec','s',[NAME+'_properties.dds'])
    if skinned:
        g.add('skin').set('bones','i',[4]).set('ix','i',ix.ravel().tolist()).set('w','f',wt.ravel().tolist()); sk=m.add('skeleton')
        for i,b in enumerate(B['skel'].c):
            q=sk.add('male_body_rig_01:'+b.name).set('ix','i',[i]); 
            if 'pa' in b.p: q.set('pa','i',[int(b.p['pa'][0])])
            q.set('tx','f',b.p['tx'].tolist())
    r.add('locator'); open(path,'wb').write(pdxdata.serialise(r))
def soft(p):
    f=np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]); n=np.zeros_like(p)
    for i in range(3): np.add.at(n,T[:,i],f)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def turned(d):
    """the normals after a body shape has moved the cloth by d"""
    n=nor+(soft(V+d)-soft(V))[src]; return n/np.linalg.norm(n,axis=1,keepdims=True)
p=V[src]; write(f'{OUT}/{NAME}.mesh',NAME+'Shape',p,True)
for b_,d in DL.items(): write(f'{OUT}/{NAME}_bs_{b_}.mesh',f'{NAME}_bs_{b_}Shape',p+d[src],False,turned(d))
bl=lambda f: '\n'.join(f(b_) for b_ in DL)
txt='# Original model of the Cold War Project (tools/3d/clothes). One mesh, one entity for each cloth.\n'
for st in STYLES:
    txt+=f'''
pdxmesh = {{
	name = "{NAME}_{st}_mesh"
	file = "{NAME}.mesh"

{bl(lambda b_:f'	blend_shape = {{ id = "{NAME}_bs_{b_}" type = "{NAME}_bs_{b_}.mesh" }}')}

	meshsettings = {{
		name = "{NAME}Shape"
		index = 0
		texture_diffuse = "{NAME}_{st}_diffuse.dds"
		texture_normal = "{NAME}_normal.dds"
		texture_specular = "{NAME}_properties.dds"
		shader = "portrait_attachment"
		shader_file = "gfx/FX/jomini/portrait.shader"
	}}
}}

entity = {{
	name = "{NAME}_{st}_entity"
	pdxmesh = "{NAME}_{st}_mesh"

{bl(lambda b_:f'	attribute = {{ name = "body_bs_{b_}" blend_shape = "{NAME}_bs_{b_}" }}')}
}}
'''
open(f'{OUT}/{NAME}.asset','w',encoding='utf-8-sig').write(txt)
