"""Dec 25: single models (lighthouse, watcher, spaceship, canoe): light mesh + baked colour, normal and glow maps from the heavy version in the repo.
python3 hqbake.py <name> <tris> <px> [extra glow png:out name]   -> hq/<name>.glb + <name>_color.jpg, _normal.jpg, _glow_*.png"""
import bpy,sys,json,numpy as np,time,math,os
n,tris,S=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);ex=sys.argv[4:];M=os.environ.get('SRC','/home/claude/bake/hqsrc/');O='/home/claude/bake/hq/';t0=time.time()
d=open(M+n+'.glb','rb').read();k=int.from_bytes(d[12:16],'little');j=json.loads(d[20:20+k]);b=d[28+k:]
def A(i):q=j['accessors'][i];v=j['bufferViews'][q['bufferView']];c={'VEC3':3,'VEC2':2,'SCALAR':1}[q['type']];return np.frombuffer(b,{5126:'<f4',5125:'<u4',5123:'<u2'}[q['componentType']],q['count']*c,v.get('byteOffset',0)+q.get('byteOffset',0)).reshape(-1,c)
p=j['meshes'][0]['primitives'][0];P=A(p['attributes']['POSITION']);U=A(p['attributes']['TEXCOORD_0']);I=A(p['indices']).reshape(-1,3).astype(np.int32);SZ=float(np.ptp(P,0).max());z=lambda q:np.c_[q[:,0],-q[:,2],q[:,1]].astype(np.float32)
_,w=np.unique(np.round(P/SZ*2e5).astype(int),axis=0,return_inverse=True);w=w.ravel();V=np.zeros((w.max()+1,3),np.float32);V[w]=P;F=w[I];ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);F=F[ok];UU=U[I[ok]].reshape(-1,2)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def mk(nm,v,f):
    me=bpy.data.meshes.new(nm);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32));me.update();o=bpy.data.objects.new(nm,me);sc.collection.objects.link(o);return o
hi=mk('hi',z(V),F);l=hi.data.uv_layers.new(name='u');l.data.foreach_set('uv',np.c_[UU[:,0],1-UU[:,1]].astype(np.float32).ravel());hi.data.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
def act(o):bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
lo=mk('lo',z(V),F);act(lo);q=lo.modifiers.new('d','DECIMATE');q.ratio=tris/len(F);bpy.ops.object.modifier_apply(modifier='d')
bpy.ops.object.shade_smooth()
try:bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50))
except Exception as e:print(e)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(70),island_margin=0.0,area_weight=0.6);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=0.0015,shape_method='AABB');bpy.ops.object.mode_set(mode='OBJECT');print('uv',len(lo.data.polygons),round(time.time()-t0),flush=True)
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.render.threads_mode='FIXED';sc.render.threads=1;sc.cycles.use_denoising=False;B=sc.render.bake;B.margin=12;B.cage_extrusion=SZ*.006;B.max_ray_distance=SZ*.02;B.use_selected_to_active=True
hm=bpy.data.materials.new('h');hm.use_nodes=True;nt=hm.node_tree;nt.nodes.clear();ti=nt.nodes.new('ShaderNodeTexImage');em=nt.nodes.new('ShaderNodeEmission');ou=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(ti.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],ou.inputs[0]);hi.data.materials.append(hm)
bm=bpy.data.materials.new('b');bm.use_nodes=True;lo.data.materials.append(bm)
def bake(src,out,typ,s,sp,q=None):
    if src:ti.image=bpy.data.images.load(src);ti.image.colorspace_settings.name='sRGB'
    im=bpy.data.images.new('x',s,s,alpha=False);im.colorspace_settings.name='Non-Color' if typ=='NORMAL' else 'sRGB';tn=bm.node_tree.nodes.new('ShaderNodeTexImage');tn.image=im;bm.node_tree.nodes.active=tn;sc.cycles.samples=sp;act(lo);hi.select_set(True);bpy.context.view_layer.objects.active=lo;bpy.ops.object.bake(type=typ);im.filepath_raw=out;im.file_format='PNG';im.save();bm.node_tree.nodes.remove(tn);print(out,round(time.time()-t0),flush=True)
bake(M+n+'_color.jpg',O+n+'_c.png','EMIT',S,3);bake(None,O+n+'_n.png','NORMAL',S//2,4)
for g in ex:bake(M+g,O+g,'EMIT',S//2,3)
me=lo.data;me.calc_loop_triangles();L=len(me.loops);g=lambda c,a,m,t=np.float32:(lambda x:(c.foreach_get(a,x),x)[1])(np.empty(m,t));Q=g(me.vertices,'co',len(me.vertices)*3).reshape(-1,3);li=g(me.loops,'vertex_index',L,np.int32);N=g(me.corner_normals,'vector',L*3).reshape(-1,3);T2=g(me.uv_layers[0].data,'uv',L*2).reshape(-1,2);T=g(me.loop_triangles,'loops',len(me.loop_triangles)*3,np.int32)
X=np.c_[Q[li],N,T2].round(5);u,inv=np.unique(X,axis=0,return_inverse=True);inv=inv.ravel();c=lambda q:np.c_[q[:,0],q[:,2],-q[:,1]].astype('<f4')
arr=[c(u[:,:3]),c(u[:,3:6]),np.c_[u[:,6],1-u[:,7]].astype('<f4'),inv[T].astype('<u4')];bb=b'';bv=[];ac=[]
for i,a in enumerate(arr):bv.append(dict(buffer=0,byteOffset=len(bb),byteLength=a.nbytes,target=34963 if i==3 else 34962));bb+=a.tobytes();ac.append(dict(bufferView=i,componentType=5125 if i==3 else 5126,count=a.size if i==3 else len(a),type='SCALAR' if i==3 else 'VEC2' if i==2 else 'VEC3',**({'min':a.min(0).tolist(),'max':a.max(0).tolist()} if i==0 else {})))
j['accessors']=ac;j['bufferViews']=bv;j['buffers']=[dict(byteLength=len(bb))];p['attributes']={'POSITION':0,'NORMAL':1,'TEXCOORD_0':2};p['indices']=3
j['images'].append({'uri':n+'_normal.jpg'});j.setdefault('textures',[]).append({'source':len(j['images'])-1,**({'sampler':0} if j.get('samplers') else {})});j['materials'][0]['normalTexture']={'index':len(j['textures'])-1}
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4);open(O+n+'.glb','wb').write(b'glTF'+(2).to_bytes(4,'little')+(28+len(js)+len(bb)).to_bytes(4,'little')+len(js).to_bytes(4,'little')+b'JSON'+js+len(bb).to_bytes(4,'little')+b'BIN\0'+bb)
import cv2
cv2.imwrite(O+n+'_color.jpg',cv2.imread(O+n+'_c.png'),[1,90]);cv2.imwrite(O+n+'_normal.jpg',cv2.imread(O+n+'_n.png'),[1,90]);print(n,'done',len(T)//3,round(time.time()-t0))
