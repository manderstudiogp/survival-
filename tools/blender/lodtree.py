"""lighter copies of rebaked pieces, same picture: adds lite_* (phones) and far_* to out/<name>_lo.npz.  python3 lodtree.py <lite ratio> <far ratio> <name>..."""
import bpy,bmesh,sys,numpy as np
ra,rf=float(sys.argv[1]),float(sys.argv[2])
def mk(Z,r):
    I=Z['lo_i'].reshape(-1,3);me=bpy.data.meshes.new('m');me.from_pydata(Z['lo_p'].tolist(),[],I.tolist());l=me.uv_layers.new(name='u');l.data.foreach_set('uv',Z['lo_uv'][I.ravel()].astype(np.float32).ravel())
    o=bpy.data.objects.new('m',me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4*float(np.ptp(Z['lo_p'],0).max())/8);bm.to_mesh(me);bm.free()
    q=o.modifiers.new('d','DECIMATE');q.ratio=r;bpy.ops.object.modifier_apply(modifier='d');bpy.ops.object.shade_smooth();bpy.ops.object.shade_smooth_by_angle(angle=.7);me=o.data;me.calc_loop_triangles()
    L=len(me.loops);P=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',P);li=np.empty(L,np.int32);me.loops.foreach_get('vertex_index',li);N=np.empty(L*3,np.float32);me.corner_normals.foreach_get('vector',N);U=np.empty(L*2,np.float32);me.uv_layers[0].data.foreach_get('uv',U);T=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',T)
    A=np.c_[P.reshape(-1,3)[li],N.reshape(-1,3),U.reshape(-1,2)].round(5);u,v=np.unique(A,axis=0,return_inverse=True);v=v.ravel();bpy.data.objects.remove(o);return dict(p=u[:,:3],n=u[:,3:6],uv=u[:,6:],i=v[T])
for n in sys.argv[3:]:
    p=f'/home/claude/bake/out/{n}_lo.npz';Z=dict(np.load(p));bpy.ops.wm.read_factory_settings(use_empty=True)
    for s,r in(('lite',ra),('far',rf)):
        if r>0:
            for k,x in mk(Z,r).items():Z[f'{s}_{k}']=x
    np.savez(p,**Z);print(n,*[len(Z[s+'_i'])//3 for s in('lo','lite','far') if s+'_i' in Z],flush=True)
