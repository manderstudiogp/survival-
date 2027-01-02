import bpy,sys,time
W='/home/claude/wd/';TX=4096;t=time.time();P=lambda *a:print(*a,round(time.time()-t),flush=True)
bpy.ops.wm.open_mainfile(filepath=W+'low.blend');L=bpy.data.objects['low'];S='/mnt/user-data/uploads/Downloads/Hi3D_Realistic 3D Armored Skeletal Wendigo Monster_allparts_20270101_120712.glb'
b4=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=S);H=[o for o in bpy.data.objects if o not in b4 and o.type=='MESH'];print(len(H),[len(h.data.polygons) for h in H][:5],[tuple(i.size) for i in bpy.data.images]);H=H[0];me=H.data
import numpy as np
def bb(o):
    a=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);return a.min(0).round(4),a.max(0).round(4)
P('low',bb(L),L.matrix_world.to_translation(),'hi',bb(H),H.matrix_world)
H.parent=None;H.matrix_world.identity();P('hi after',bb(H))
if len(sys.argv)>1 and sys.argv[1]=='bake':
    [setattr(p,'use_smooth',True) for p in me.polygons]
    if len(me.polygons)>1400000:
        d=H.modifiers.new('d','DECIMATE');d.ratio=1300000/len(me.polygons);bpy.context.view_layer.objects.active=H;bpy.ops.object.modifier_apply(modifier='d');me=H.data;P('dec',len(me.polygons))
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=3;b=s.render.bake;b.use_selected_to_active=True;b.margin=6;b.cage_extrusion=.004;b.max_ray_distance=.012;s.view_settings.view_transform='Standard'
    nt=H.data.materials[0].node_tree;tx=[q for q in nt.nodes if q.type=='TEX_IMAGE'][0];print([ (q.image.name,tuple(q.image.size)) for q in nt.nodes if q.type=='TEX_IMAGE']);em=nt.nodes.new('ShaderNodeEmission');nt.links.new(tx.outputs[0],em.inputs[0]);out=[q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'][0];nt.links.new(em.outputs[0],out.inputs[0])
    L.data.materials.clear();m=bpy.data.materials.new('low4');m.use_nodes=True;L.data.materials.append(m);nd=m.node_tree.nodes.new('ShaderNodeTexImage');m.node_tree.nodes.active=nd
    for k,t_,cs in(('color4','EMIT','sRGB'),('normal4','NORMAL','Non-Color')):
        im=bpy.data.images.new(k,TX,TX);im.colorspace_settings.name=cs;nd.image=im;bpy.ops.object.select_all(action='DESELECT');H.select_set(True);L.select_set(True);bpy.context.view_layer.objects.active=L;bpy.ops.object.bake(type=t_);im.filepath_raw=W+k+'.png';im.file_format='PNG';im.save();P('baked',k)
