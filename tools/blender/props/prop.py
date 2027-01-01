"""One of the owner's Hi3D models made ready for the game: thin, new picture layout, colour + relief baked. python3 prop.py NAME TRIS TEX [loose_min]   -> w/NAME.blend, w/NAME_color.png, w/NAME_normal.png. Size afterwards: height (Blender z) = 1, standing on 0, middle at 0"""
import bpy,sys,numpy as np,bmesh,xatlas,scipy.sparse as sp,scipy.sparse.csgraph as cg
from mathutils import Matrix
nm,TR,TX=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);KEEP=float(sys.argv[4]) if len(sys.argv)>4 else .002;W='/home/claude/m19/w/'
def only(*o):
    bpy.ops.object.select_all(action='DESELECT')
    for q in o:q.select_set(True)
    bpy.context.view_layer.objects.active=o[-1]
def co(o):a=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=nm+'.glb');H=[o for o in bpy.data.objects if o.type=='MESH'][0];H.parent=None;H.name='hi';me=H.data;me.transform(H.matrix_world);H.matrix_world=Matrix.Identity(4);P=co(H);lo,hi=P.min(0),P.max(0);k=1/(hi[2]-lo[2]);P=(P-[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]])*k;me.vertices.foreach_set('co',P.astype('f4').ravel());me.update()
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5);bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));print(nm,'welded',len(me.vertices),len(me.polygons))
e=np.empty(len(me.edges)*2,'i4');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);n=len(me.vertices);c,l=cg.connected_components(sp.coo_matrix((np.ones(len(e),'i1'),(e[:,0],e[:,1])),shape=(n,n)),directed=False);cn=np.bincount(l);P=co(H)
for i in np.argsort(-cn)[:12]:print('  part',i,cn[i],P[l==i].min(0).round(2),P[l==i].max(0).round(2))
bad=np.where(cn<KEEP*n)[0];print('  parts',c,'dropped',len(bad))
if len(bad) and c>1:
    bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();kl=np.isin(l,bad);bmesh.ops.delete(bm,geom=[v for v in bm.verts if kl[v.index]],context='VERTS');bm.to_mesh(me);bm.free()
L=H.copy();L.data=me.copy();L.name='low';bpy.context.scene.collection.objects.link(L)
for r in(300000,4*TR,TR):
    if len(L.data.polygons)<r*1.05:continue
    d=L.modifiers.new('d','DECIMATE');d.ratio=r/len(L.data.polygons);d.use_collapse_triangulate=True;only(L);bpy.ops.object.modifier_apply(modifier='d')
while L.data.uv_layers:L.data.uv_layers.remove(L.data.uv_layers[0])
l=L.data.uv_layers.new(name='UVMap');L.data.materials.clear();Q=co(L);F=np.empty(len(L.data.loops),'i4');L.data.loops.foreach_get('vertex_index',F);F=F.reshape(-1,3);at=xatlas.Atlas();at.add_mesh(Q,F.astype('u4'));c=xatlas.ChartOptions();c.max_cost=5.;c.normal_deviation_weight=1.2;c.max_iterations=3;p=xatlas.PackOptions();p.resolution=TX;p.padding=3;p.bilinear=True;at.generate(c,p);vm,ix,uv=at[0];l.data.foreach_set('uv',uv[ix].reshape(-1).astype('f4'));print('  tris',len(F),'charts',at.chart_count,'use',round(at.utilization,2))
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=4;b=s.render.bake;b.use_selected_to_active=True;b.margin=5;b.cage_extrusion=.006;b.max_ray_distance=.02;s.view_settings.view_transform='Standard'
hm=H.data.materials[0];nt=hm.node_tree;bs=[q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'][0];lk=bs.inputs['Base Color'].links;src=lk[0].from_socket if lk else [q for q in nt.nodes if q.type=='TEX_IMAGE'][0].outputs[0];em=nt.nodes.new('ShaderNodeEmission');nt.links.new(src,em.inputs[0]);out=[q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'][0];keep=out.inputs[0].links[0].from_socket
m=bpy.data.materials.new('low');m.use_nodes=True;L.data.materials.append(m);nd=m.node_tree.nodes.new('ShaderNodeTexImage');m.node_tree.nodes.active=nd
for k,t,cs in(('color','EMIT','sRGB'),('normal','NORMAL','Non-Color')):
    nt.links.new(em.outputs[0] if t=='EMIT' else keep,out.inputs[0]);im=bpy.data.images.new(k,TX,TX);im.colorspace_settings.name=cs;nd.image=im;only(H,L);bpy.ops.object.bake(type=t);im.filepath_raw=W+nm+'_'+k+'.png';im.file_format='PNG';im.save()
bpy.data.objects.remove(H);bpy.data.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=W+nm+'.blend');print('done',nm,flush=True)
