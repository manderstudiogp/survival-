"""phone copies (<name>_lite) of trees, plants and cliff pieces: the rebuilt light mesh with fewer triangles, same picture. python3 lite.py"""
import bpy,json,numpy as np,bmesh
for kit,n,src in json.load(open('jobs.json')):
    r={'treekit':.72,'plantkit':.6,'cliffkit':.62}.get(kit)
    if not r:continue
    p=f'out/{src}_lo.npz';Z=dict(np.load(p));bpy.ops.wm.read_factory_settings(use_empty=True);I=Z['lo_i'].reshape(-1,3)
    me=bpy.data.meshes.new(n);me.from_pydata(Z['lo_p'].tolist(),[],I.tolist());l=me.uv_layers.new(name='u');l.data.foreach_set('uv',Z['lo_uv'][I.ravel()].astype(np.float32).ravel())
    o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bm.to_mesh(me);bm.free()
    q=o.modifiers.new('d','DECIMATE');q.ratio=r;bpy.ops.object.modifier_apply(modifier='d');bpy.ops.object.shade_smooth();bpy.ops.object.shade_smooth_by_angle(angle=.7);me=o.data;me.calc_loop_triangles()
    L=len(me.loops);P=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',P);li=np.empty(L,np.int32);me.loops.foreach_get('vertex_index',li);N=np.empty(L*3,np.float32);me.corner_normals.foreach_get('vector',N);U=np.empty(L*2,np.float32);me.uv_layers[0].data.foreach_get('uv',U);T=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',T)
    A=np.c_[P.reshape(-1,3)[li],N.reshape(-1,3),U.reshape(-1,2)].round(5);u,v=np.unique(A,axis=0,return_inverse=True);Z.update(lite_p=u[:,:3],lite_n=u[:,3:6],lite_uv=u[:,6:],lite_i=v.ravel()[T]);np.savez(p,**Z);print(n,len(T)//3,Z['lite_p'].min(0).round(2),Z['lite_p'].max(0).round(2))
