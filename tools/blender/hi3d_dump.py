"""every <name>_hi in a .blend -> hi/<name>.npz (y-up, metres, base at 0) + its texture once. python3 dump.py x.blend prefix"""
import bpy,sys,os,numpy as np
f,pre=sys.argv[-2:];bpy.ops.wm.open_mainfile(filepath=f);done={}
for o in list(bpy.data.objects):
    if o.type!='MESH' or not o.name.endswith('_hi'):continue
    n=o.name[:-3];me=o.data;kit=o.users_collection[0].name.replace('_hi','');me.calc_loop_triangles();V=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',V);V=V.reshape(-1,3)
    T=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',T);lv=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',lv);U=np.empty(len(me.loops)*2,np.float32);me.uv_layers[0].data.foreach_get('uv',U);U=U.reshape(-1,2)
    A=np.c_[V[lv],U].astype(np.float32);u,inv=np.unique(A,axis=0,return_inverse=True);inv=inv.ravel();img=None
    for m in me.materials:
        if m and m.node_tree:
            b=[x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED']
            if b and b[0].inputs['Base Color'].links:
                q=b[0].inputs['Base Color'].links[0].from_node
                while q.type!='TEX_IMAGE':q=[i.links[0].from_node for i in q.inputs if i.links][0]
                img=q.image
    if img.name not in done:
        p=f'{pre}_{len(done)}.img';open(p,'wb').write(bytes(img.packed_file.data));done[img.name]=p
    s=np.array(o.scale);P=u[:,:3]*s
    np.savez(f'hi/{pre}_{kit}_{n}.npz',v=np.c_[P[:,0],P[:,2],-P[:,1]].astype(np.float32),uv=np.c_[u[:,3],1-u[:,4]].astype(np.float32),f=inv[T].reshape(-1,3).astype(np.int32),img=done[img.name],kit=kit,rot=np.array(o.rotation_euler))
    if any(abs(r)>1e-4 for r in o.rotation_euler) or any(abs(x-1)>1e-4 for x in o.scale):print('XF',n,tuple(o.rotation_euler),tuple(o.scale))
print(f,len(done),done)
