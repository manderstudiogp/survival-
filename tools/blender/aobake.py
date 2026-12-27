"""Bakes soft light (sky light that corners, eaves and rooms do not get) into a kit's colour sheet with Blender Cycles (Dec 26 u).
python3 tools/blender/aobake.py kit out.png [size=2048] [samples=24] [distance=1.4] [ground=1]      then aoapply.py"""
import sys,os,time,numpy as np,bpy
sys.path.insert(0,os.path.dirname(__file__));from packglb import rd,arr
kit,out=sys.argv[1:3];opt=dict(a.split('=') for a in sys.argv[3:]);SZ=int(opt.get('size',2048));SM=int(opt.get('samples',24));DI=float(opt.get('distance',1.4));GR=int(opt.get('ground',1))
from PIL import Image
j,b=rd('models/%s.glb'%kit);cw,ch=Image.open('models/'+(kit+'_color.webp')).size;W,H=SZ,SZ*ch//cw
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=SM;sc.cycles.use_denoising=False;sc.render.threads_mode='FIXED';sc.render.threads=os.cpu_count()
w=bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=DI;sc.render.bake.use_clear=False;sc.render.bake.margin=0;sc.render.bake.target='IMAGE_TEXTURES'
im=bpy.data.images.new('ao',W,H,float_buffer=True,alpha=True);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(np.zeros(W*H*4,np.float32))
mt=bpy.data.materials.new('m');mt.use_nodes=True;t=mt.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;mt.node_tree.nodes.active=t
gm=bpy.data.meshes.new('g');s=60;gm.from_pydata([(-s,-s,0),(s,-s,0),(s,s,0),(-s,s,0)],[],[(0,1,2,3)]);go=bpy.data.objects.new('g',gm);sc.collection.objects.link(go);gmt=bpy.data.materials.new('gm');gm.materials.append(gmt)
t0=time.time();cov=np.zeros((H,W),bool)
for m in j['meshes']:
    p=m['primitives'][0];at=p['attributes'];q=p.get('extras',{}).get('q',{})
    if 'TEXCOORD_0' not in at:continue
    def g(K):
        x=arr(j,b,at[K]).astype(np.float64);s=q.get(K)
        if s:c=len(s)//2;x=x[:,:c]*np.array(s[c:])+np.array(s[:c])
        elif x.dtype!=float:pass
        return x
    P=g('POSITION')[:,:3];uv=g('TEXCOORD_0')[:,:2];I=arr(j,b,p['indices']).ravel().reshape(-1,3).astype(int);n=(m.get('name') or kit)
    d=DI
    ext=np.ptp(P,0).max();w.light_settings.distance=min(DI,max(.12,ext*.35))
    me=bpy.data.meshes.new(n);me.from_pydata([(a[0],-a[2],a[1]) for a in P],[],I.tolist());ul=me.uv_layers.new();vi=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);u=uv[vi].copy();u[:,1]=1-u[:,1];ul.data.foreach_set('uv',u.ravel().astype(np.float32));me.materials.append(mt)
    # smooth over the seams: normals averaged per place
    key=np.round(P*2000).astype(int);_,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel();T=P[I];fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);N=np.zeros((inv.max()+1,3))
    for k in range(3):np.add.at(N,inv[I[:,k]],fn)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;V=N[inv];me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));fl=fn/(np.linalg.norm(fn,axis=1)[:,None]+1e-12);L=V[I]*.6+fl[:,None]*.4;L/=np.linalg.norm(L,axis=2)[...,None]+1e-12;L=L.reshape(-1,3)
    me.normals_split_custom_set([(a[0],-a[2],a[1]) for a in L])
    ob=bpy.data.objects.new(n,me);sc.collection.objects.link(ob);go.hide_render=not GR or n.startswith('lamp');go.location=(0,0,float(P[:,1].min()) if P[:,1].min()>-.05 or GR==2 else 0.0)
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.object.bake(type='AO');bpy.data.objects.remove(ob);print(n,len(I),round(time.time()-t0,1),flush=True)
px=np.zeros(W*H*4,np.float32);im.pixels.foreach_get(px);px=px.reshape(H,W,4)[::-1];a=px[...,0]
import cv2
c=(px[...,3]>.5).astype(np.float32)
def bl(s):return cv2.GaussianBlur(a*c,(0,0),s)/np.maximum(cv2.GaussianBlur(c,(0,0),s),1e-4)
A=np.where(c>0,bl(1.1),0);
for s in(2,5,12):A=np.where((A==0)&(cv2.GaussianBlur(c,(0,0),s)>1e-3),bl(s),A)
A[(A==0)]=1;cv2.imwrite(out,np.clip(A*255,0,255).astype(np.uint8));print('covered',c.mean(),'mean',a[c>0].mean())
