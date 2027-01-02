# view.py : body + head + paws of a beast. python3 view.py <beast> <closed 0/1>
import bpy,sys,numpy as np,math
from mathutils import Vector
sys.path.insert(0,'.');from jaw import *
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
def mk(n,v,f,c=None,col=(.35,.34,.33)):
    v=np.c_[v[:,0],-v[:,2],v[:,1]].astype('f4');me=bpy.data.meshes.new(n);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel().astype('i4'));me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i4'));me.update();me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=.8
    if c is not None:
        a=me.attributes.new('c','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[(c/255.)**2.2*1.8,np.ones(len(c))].astype('f4').ravel());t=m.node_tree.nodes.new('ShaderNodeAttribute');t.attribute_name='c';m.node_tree.links.new(t.outputs['Color'],b.inputs['Base Color'])
    me.materials.append(m);o=bpy.data.objects.new(n,me);S.collection.objects.link(o)
def sub(v,f,m):
    k=m[f].all(1);f=f[k];u,i=np.unique(f,return_inverse=True);return u,i.reshape(-1,3)
D=np.load('/home/claude/bake/hi/cat_Wolf.npz',allow_pickle=True);v=D['v'];f=D['f'];c=np.load('wolf_vc.npy')
head=(v[:,2]>.395-(v[:,1]-.62).clip(0,.12)*.35)&(v[:,1]>.55);paw=v[:,1]<.072
u,g=sub(v,f,head);h=v[u];h=close(h,jawW(h),.31*float(sys.argv[-1]));mk('head',h,g,c[u]);u,g=sub(v,f,paw);mk('paw',v[u],g,c[u]);B=np.load('wolf_body.npz');mk('body',B['v'],B['f'])
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.7,1);w.node_tree.nodes['Background'].inputs[1].default_value=.6
s=bpy.data.lights.new('s','SUN');s.energy=3;so=bpy.data.objects.new('s',s);so.rotation_euler=(.7,.3,.6);S.collection.objects.link(so)
k=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',k);S.collection.objects.link(co);S.camera=co;S.render.engine='CYCLES';S.cycles.samples=10;S.cycles.use_denoising=False;S.render.resolution_x=800;S.render.resolution_y=560;S.view_settings.view_transform='Standard'
ce=Vector((0,0,.45))
for i,(a,e,d) in enumerate([(1.5,.04,2.3),(.6,.2,2.3),(0,.05,2.1),(3.6,.35,2.3)]):
    p=ce+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*d;co.location=p;co.rotation_euler=(ce-p).to_track_quat('-Z','Y').to_euler();S.render.filepath=f'/home/claude/ani/v_{i}.png';bpy.ops.render.render(write_still=True)
from PIL import Image
o=Image.new('RGB',(1600,1120))
for i in range(4):o.paste(Image.open(f'v_{i}.png').convert('RGB'),(800*(i%2),560*(i//2)))
o.save('o.jpg')
