"""Dec 25 m: flockkit.glb: the owner's sparrow, robin and jay slimmed to ~430-590 triangles in Blender, colours baked from their own picture into the corners, for whole flocks far away; plus a feather and a
small grave of stones. python3 -I flockkit.py <models dir>"""
src=open(__file__.replace('flockkit','naturekit')).read();exec(src.split("BARK,DARK,WOOD,MOSS=")[0]);TAIL=src[src.index("bb=b'';bv=[]"):].replace('naturekit.glb','flockkit.glb')
import bpy
from PIL import Image
MD=sys.argv[1];d=open(MD+'/birdkit.glb','rb').read();k=int.from_bytes(d[12:16],'little');j=json.loads(d[20:20+k]);b=d[28+k:]
im=np.asarray(Image.open(MD+'/birdkit_color.jpg').convert('RGB')).astype(float)/255
def A(i):
    q=j['accessors'][i];v=j['bufferViews'][q['bufferView']];c={'VEC3':3,'VEC2':2,'SCALAR':1}[q['type']];return np.frombuffer(b,{5126:'<f4',5123:'<u2',5125:'<u4'}[q['componentType']],q['count']*c,v.get('byteOffset',0)+q.get('byteOffset',0)).reshape(-1,c)
bpy.ops.wm.read_factory_settings(use_empty=True)
for me_ in j['meshes']:
    p=me_['primitives'][0];P=A(p['attributes']['POSITION']);U=A(p['attributes']['TEXCOORD_0']);I=A(p['indices']).ravel() if 'indices' in p else np.arange(len(P))
    kd={};ix=np.array([kd.setdefault(tuple(np.round(q,5)),len(kd)) for q in P]);W=np.array(list(kd));F=ix[I].reshape(-1,3);F=[f for f in F.tolist() if len(set(f))==3]
    me=bpy.data.meshes.new('b');me.from_pydata(W.tolist(),[],F);o=bpy.data.objects.new('b',me);bpy.context.scene.collection.objects.link(o);mo=o.modifiers.new('d','DECIMATE');mo.ratio=430/len(F)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();e.calc_loop_triangles();V_=np.array([v.co[:] for v in e.vertices])
    cen=P[I].reshape(-1,3,3).mean(1);uv=U[I].reshape(-1,3,2).mean(1);h,w=im.shape[:2];col=im[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1)]
    m=M('flock_'+me_['name'][5:])
    for t in e.loop_triangles:
        q=V_[list(t.vertices)];c=q.mean(0);dd=((cen-c)**2).sum(1);nr=np.argsort(dd)[:14];cc=col[nr].mean(0);n=np.cross(q[1]-q[0],q[2]-q[0]);m.tri(V(*q[0]),V(*q[1]),V(*q[2]),np.clip(cc*1.1,0,.97),c-n/(np.linalg.norm(n)+1e-9))
    print(me_['name'],len(F),'->',len(e.loop_triangles))
m=M('feather')
for s in(-1,1):m.tri(V(0,0,-.05),V(s*.013,.006,.0),V(0,0,.05),hx(0xd9d2c4)*(1 if s>0 else .86),V(0,-1,0))
m=M('bird_grave')
for k_ in range(9):a=k_*.698;m.blob(V(np.cos(a)*.13,.012,np.sin(a)*.16),V(.045,.03,.04),hx(0x9a958a)*R.uniform(.85,1.1),6,rows=3)
m.blob(V(0,.0,0),V(.12,.05,.15),hx(0x5d4632),8,rows=3)
for k_ in range(3):m.tube([V(-.02+.03*k_,.03,.02),V(-.02+.03*k_,.15+.02*k_,.03)],[.004,.004],hx(0x6c8440),3,jit=0);m.blob(V(-.02+.03*k_,.16+.02*k_,.03),V(.022,.014,.022),hx([0xf2efe6,0xf0c04a,0xb58ad6][k_]),6,rows=3)
exec(TAIL)
