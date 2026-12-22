"""treekit: very far copies (<name>_xfar) from the rebuilt light mesh. python3 xfar.py"""
import bpy,json,numpy as np,bmesh
d=open('old/treekit.glb','rb').read();k=int.from_bytes(d[12:16],'little');j=json.loads(d[20:20+k]);C={m['name']:j['accessors'][m['primitives'][0]['indices']]['count']//3 for m in j['meshes']}
for n in [m for m in C if m+'_xfar' in C]:
    p=f'out/tree_Hi_{n}_lo.npz';Z=dict(np.load(p));bpy.ops.wm.read_factory_settings(use_empty=True);I=Z['lo_i'].reshape(-1,3)
    me=bpy.data.meshes.new(n);me.from_pydata(Z['lo_p'].tolist(),[],I.tolist());l=me.uv_layers.new(name='u');l.data.foreach_set('uv',Z['lo_uv'][I.ravel()].astype(np.float32).ravel())
    o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bm.to_mesh(me);bm.free()
    q=o.modifiers.new('d','DECIMATE');q.ratio=max(90,C[n+'_xfar'])/len(me.polygons);bpy.ops.object.modifier_apply(modifier='d');bpy.ops.object.shade_smooth();me=o.data;me.calc_loop_triangles()
    L=len(me.loops);P=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',P);li=np.empty(L,np.int32);me.loops.foreach_get('vertex_index',li);N=np.empty(L*3,np.float32);me.corner_normals.foreach_get('vector',N);U=np.empty(L*2,np.float32);me.uv_layers[0].data.foreach_get('uv',U);T=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',T)
    Z.update(xfar_p=P.reshape(-1,3)[li],xfar_n=N.reshape(-1,3),xfar_uv=U.reshape(-1,2),xfar_i=T);np.savez(p,**Z);print(n,len(T)//3,Z['xfar_p'].min(0).round(2),Z['xfar_p'].max(0).round(2))
