"""Dec 26 i: the tent icon (the sleeping bag confused players). python3 icon_tent.py out.png"""
import bpy,sys,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
def mat(n,c,e=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*[(v/255)**2.2 for v in c],1);b.inputs['Roughness'].default_value=1
    if e:b.inputs['Emission Color'].default_value=b.inputs['Base Color'].default_value;b.inputs['Emission Strength'].default_value=e
    return m
def me(n,V,F,m):
    d=bpy.data.meshes.new(n);d.from_pydata(V,[],F);o=bpy.data.objects.new(n,d);d.materials.append(m);S.collection.objects.link(o);return o
O=mat('o',(232,128,52));O2=mat('o2',(205,96,36));C=mat('c',(244,226,184));D=mat('d',(62,40,30));W=mat('w',(150,98,58));G=mat('g',(98,140,84));Y=mat('y',(255,196,96),1.2)
w,h,l=1.15,1.55,1.25
me('L',[(-w,-l,0),(0,-l-.12,h),(0,l,h),(-w,l,0)],[(0,1,2,3)],O);me('R',[(w,-l,0),(0,-l-.12,h),(0,l,h),(w,l,0)],[(0,3,2,1)],O2)
me('in',[(-w*.93,-l+.12,.01),(w*.93,-l+.12,.01),(0,-l+.12,h*.93)],[(0,1,2)],D)
me('glow',[(-.42,-l+.10,.02),(.42,-l+.10,.02),(0,-l+.10,h*.62)],[(0,1,2)],Y)
me('f1',[(-w,-l,0),(-.62,-l-.42,0),(-.16,-l-.16,h*.80),(0,-l-.12,h)],[(0,1,2,3)],C);me('f2',[(w,-l,0),(.62,-l-.42,0),(.16,-l-.16,h*.80),(0,-l-.12,h)],[(0,3,2,1)],C)
def rod(a,b,r,m):
    a,b=Vector(a),Vector(b);bpy.ops.mesh.primitive_cylinder_add(vertices=7,radius=r,depth=(b-a).length,location=(a+b)/2);o=bpy.context.object;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
rod((-.16,-l-.14,h+.26),(w+.03,-l-.10,-.02),.05,W);rod((.16,-l-.14,h+.26),(-w-.03,-l-.10,-.02),.05,W)
for s in(-1,1):rod((s*(w+.42),-.2,.02),(s*(w+.30),-.2,.22),.045,W)
bpy.ops.mesh.primitive_cylinder_add(vertices=11,radius=2.05,depth=.12,location=(0,-.05,-.07));bpy.context.object.data.materials.append(G)
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);co.location=(-3.6,-6.2,3.5);co.rotation_euler=(Vector((0,-.1,.62))-co.location).to_track_quat('-Z','Y').to_euler();c.type='ORTHO';c.ortho_scale=4.5;S.camera=co
s=bpy.data.lights.new('s','SUN');s.energy=3.4;s.angle=.1;so=bpy.data.objects.new('s',s);so.rotation_euler=(.75,.1,-.75);S.collection.objects.link(so)
S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.75,.85,1,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.75
S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.device='CPU';S.render.film_transparent=True;S.render.resolution_x=S.render.resolution_y=256;S.view_settings.view_transform='Standard';S.render.filepath=sys.argv[-1];bpy.ops.render.render(write_still=True)
