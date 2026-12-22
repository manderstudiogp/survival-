"""Rebuild one Hi3D asset from the owner's sheet (cloud, bpy). python3 rebake2.py <hi/x.npz> <tris> <far> <bake px> <min island faces>
npz: v (y-up), uv (top-left), f, img (colour picture). Writes out/<kit>_<name>_{albedo,normal,ao}.png + _lo.npz"""
import bpy,sys,math,numpy as np,time,os
p,tris,far,S,MI=sys.argv[-5],*map(int,sys.argv[-4:]);t0=time.time();name=os.path.basename(p)[:-4]
bpy.ops.wm.read_factory_settings(use_empty=True);D=np.load(p);v=D['v'].astype(np.float32);f=D['f'];uv=D['uv'];SZ=float((v.max(0)-v.min(0)).max());IMG='/home/claude/bake/'+str(D['img'])
v=np.c_[v[:,0],-v[:,2],v[:,1]].astype(np.float32)   # y-up -> z-up
def mk(n,v,f,uv=None):
    me=bpy.data.meshes.new(n);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel().astype(np.int32));me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32))
    if uv is not None:l=me.uv_layers.new(name='u');q=uv[f.ravel()].copy();q[:,1]=1-q[:,1];l.data.foreach_set('uv',q.astype(np.float32).ravel())
    me.update();me.validate();o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);return o
hi=mk('hi',v,f,uv);hi.data.polygons.foreach_set('use_smooth',np.ones(len(hi.data.polygons),bool))
m=bpy.data.materials.new('h');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();im=bpy.data.images.load(IMG);im.colorspace_settings.name='sRGB'
ti=nt.nodes.new('ShaderNodeTexImage');ti.image=im;em=nt.nodes.new('ShaderNodeEmission');ou=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(ti.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],ou.inputs[0]);hi.data.materials.append(m)
import bmesh
def act(o):bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
lo=hi.copy();lo.data=hi.data.copy();lo.name='lo';bpy.context.scene.collection.objects.link(lo);lo.data.materials.clear()
bm=bmesh.new();bm.from_mesh(lo.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=min(.003,SZ*.0007));bm.faces.ensure_lookup_table();bm.faces.index_update()
seen=np.zeros(len(bm.faces),bool);kill=[]
for F in bm.faces:
    if seen[F.index]:continue
    st=[F];seen[F.index]=True;isl=[]
    while st:
        g=st.pop();isl.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if not seen[h.index]:seen[h.index]=True;st.append(h)
    if len(isl)<MI:kill+=isl
bmesh.ops.delete(bm,geom=kill,context='FACES');bm.to_mesh(lo.data);bm.free()
def dec(o,n):
    act(o);r=n/len(o.data.polygons)
    if r<1:q=o.modifiers.new('d','DECIMATE');q.ratio=r;bpy.ops.object.modifier_apply(modifier='d')
while lo.data.uv_layers:lo.data.uv_layers.remove(lo.data.uv_layers[0])
if 'lv' in D.files:   # a light mesh made elsewhere (catdump.py)
    lv=D['lv'];bpy.data.objects.remove(lo);lo=mk('lo',np.c_[lv[:,0],-lv[:,2],lv[:,1]].astype(np.float32),D['lf'])
else:dec(lo,tris)
act(lo);bpy.ops.object.shade_smooth()
try:bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
except Exception as e:print('sm',e)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(70),island_margin=0.0,area_weight=0.6)
bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=0.003,shape_method='CONCAVE' if tris<16000 else 'AABB');bpy.ops.object.mode_set(mode='OBJECT')
sc=bpy.context.scene;sc.render.threads_mode='FIXED';sc.render.threads=1;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.use_denoising=False;B=sc.render.bake;B.margin=12;B.cage_extrusion=SZ*.0125;B.max_ray_distance=SZ*.05
bmt=bpy.data.materials.new('b');bmt.use_nodes=True;lo.data.materials.append(bmt);sc.world=bpy.data.worlds.new('w')
for pas,typ,sp in(('albedo','EMIT',4),('normal','NORMAL',4),('ao','AO',24)):
    s=S if pas=='albedo' else S//2;img=bpy.data.images.new(pas,s,s,alpha=False);img.colorspace_settings.name='sRGB' if pas=='albedo' else 'Non-Color'
    tn=bmt.node_tree.nodes.new('ShaderNodeTexImage');tn.image=img;bmt.node_tree.nodes.active=tn;sc.cycles.samples=sp
    act(lo);lo.hide_render=False;hi.hide_render=pas=='ao'
    if pas!='ao':hi.select_set(True)
    B.use_selected_to_active=pas!='ao';bpy.ops.object.bake(type=typ);img.filepath_raw=f'/home/claude/bake/out/{name}_{pas}.png';img.file_format='PNG';img.save();bmt.node_tree.nodes.remove(tn);print(name,pas,round(time.time()-t0),flush=True)
fa=lo.copy();fa.data=lo.data.copy();fa.name='far';sc.collection.objects.link(fa);dec(fa,far)
def out(o):
    me=o.data;me.calc_loop_triangles();n=len(me.loops);P=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',P);P=P.reshape(-1,3);li=np.empty(n,np.int32);me.loops.foreach_get('vertex_index',li)
    N=np.empty(n*3,np.float32);me.corner_normals.foreach_get('vector',N);N=N.reshape(-1,3);U=np.empty(n*2,np.float32);me.uv_layers[0].data.foreach_get('uv',U);U=U.reshape(-1,2);T=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',T)
    A=np.c_[P[li],N,U].round(5);u,inv=np.unique(A,axis=0,return_inverse=True);inv=inv.ravel();c=lambda q:np.c_[q[:,0],q[:,2],-q[:,1]]
    return dict(p=c(u[:,:3]),n=c(u[:,3:6]),uv=np.c_[u[:,6],1-u[:,7]],i=inv[T])
a,b=out(lo),out(fa);np.savez(f'/home/claude/bake/out/{name}_lo.npz',**{'lo_'+k:x for k,x in a.items()},**{'far_'+k:x for k,x in b.items()})
print(name,'done',len(a['i'])//3,len(b['i'])//3,round(time.time()-t0),'s')
