import bpy,math,sys
from mathutils import Vector as V
nm=sys.argv[1];sc_=float(sys.argv[2]);M='/home/claude/m19/w/';bpy.ops.wm.open_mainfile(filepath=M+nm+'.blend');o=bpy.data.objects['low'];print('BB',[tuple(round(c,2) for c in q) for q in(o.bound_box[0],o.bound_box[6])],len(o.data.vertices))
m=o.data.materials[0];n=m.node_tree.nodes;t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(M+nm+'_color.png');e=n.new('ShaderNodeEmission');m.node_tree.links.new(t.outputs[0],e.inputs[0]);m.node_tree.links.new(e.outputs[0],[q for q in n if q.type=='OUTPUT_MATERIAL'][0].inputs[0])
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=4;s.view_settings.view_transform='Standard';s.render.resolution_x=s.render.resolution_y=1000
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
cz=(o.bound_box[0][2]+o.bound_box[6][2])/2;c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=sc_;k=bpy.data.objects.new('c',c);s.collection.objects.link(k);s.camera=k
from PIL import Image,ImageDraw
W=Image.new('RGB',(2000,2000));L=(('F',(0,-5,cz),(90,0,0),'x'),('S',(5,0,cz),(90,0,90),'+y'),('T',(0,0,5),(0,0,0),'x/y'),('B',(0,5,cz),(90,0,180),'-x'))
for i,(q,p,r,h) in enumerate(L):
    k.location=p;k.rotation_euler=[math.radians(a) for a in r];s.render.filepath='/tmp/or.png';bpy.ops.render.render(write_still=True);im=Image.open('/tmp/or.png').convert('RGB');d=ImageDraw.Draw(im);st=.1 if sc_<2.6 else .2
    for g in range(-12,13):
        px=500+g*st/sc_*1000;col=(255,60,60) if g%5==0 else (150,150,200);d.line((px,0,px,1000),fill=col);d.line((0,1000-px,1000,1000-px),fill=col);hv=g*st*(-1 if h=='-x' else 1);d.text((px+1,1),'%.1f'%hv,fill=(200,0,0));d.text((1,1001-px),'%.2f'%(g*st+(0 if q=='T' else cz)),fill=(200,0,0))
    d.text((440,980),q+' '+h,fill=(0,0,255));W.paste(im,((i%2)*1000,(i//2)*1000))
W.save('/home/claude/sw/'+nm+'_o.jpg',quality=86)
