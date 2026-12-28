"""'Paper Trails' with a vine and 'Studios', carved like the Riftwood letters of the intro (Fraunces, SIL Open Font License). python3 tools/intro/letters.py <font.ttf>  ->  /tmp/iv/name.png, studios.png (3x)"""
import bpy,sys,math,random
from mathutils import Vector as V
FT=sys.argv[1];R=random.Random(5)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.use_denoising=True;sc.view_settings.view_transform='Standard';sc.render.film_transparent=True
def mat(n,c,c2,sc_,rough,bump=0,stretch=(1,1,1)):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=.25;tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=sc_;no.inputs['Detail'].default_value=5;mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(*c,1);mx.inputs[7].default_value=(*c2,1);L=nt.links.new;L(tc.outputs['Object'],mp.inputs[0]);L(mp.outputs[0],no.inputs[0]);L(no.outputs[0],mx.inputs[0]);L(mx.outputs[2],b.inputs['Base Color'])
    if bump:bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.02;L(no.outputs[0],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal'])
    return m
WD=mat('wood',(.50,.150,.062),(.68,.245,.115),3.2,.62,.22,(1,2.6,1));BK=mat('bark',(.085,.045,.024),(.13,.075,.04),9,.8,.4);LF=[mat('l%d'%i,c,tuple(v*1.35 for v in c),4,.6) for i,c in enumerate(((.10,.17,.035),(.135,.21,.05),(.075,.135,.035)))]
def text(t,size,sp,ex,bv):
    c=bpy.data.curves.new(t,'FONT');c.body=t;c.font=bpy.data.fonts.load(FT);c.size=size;c.space_character=sp;c.align_x='CENTER';c.extrude=ex;c.bevel_depth=bv;c.bevel_resolution=2;c.materials.append(WD);o=bpy.data.objects.new(t,c);sc.collection.objects.link(o);return o
def vine(ps,r):
    q=[V(p) for p in ps];q=[q[0]*2-q[1]]+q+[q[-1]*2-q[-2]];o=[]
    for i in range(1,len(q)-2):
        for t in range(8):t/=8;a,b,d,e=q[i-1:i+3];o.append(.5*((2*b)+(d-a)*t+(2*a-5*b+4*d-e)*t*t+(3*b-a-3*d+e)*t**3))
    o.append(q[-2]);c=bpy.data.curves.new('v','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;s=c.splines.new('POLY');s.points.add(len(o)-1)
    for i,p in enumerate(o):s.points[i].co=(*p,1);s.points[i].radius=1-.6*i/(len(o)-1)+.12*math.sin(i*1.7)
    c.materials.append(BK);o=bpy.data.objects.new('v',c);sc.collection.objects.link(o);return o
def leaf(p,a,s):
    v=[(0,0,0),(.30,.22,.07),(.62,.20,.06),(1,0,.0),(.62,-.20,.06),(.30,-.22,.07),(.5,0,-.02)];f=[(0,6,1),(1,6,2),(2,6,3),(3,6,4),(4,6,5),(5,6,0)];me=bpy.data.meshes.new('l');me.from_pydata(v,[],f);me.materials.append(R.choice(LF));o=bpy.data.objects.new('l',me);o.location=p;o.scale=(s,s,s);o.rotation_euler=(R.uniform(-.5,.5),R.uniform(-.35,.35),a);sc.collection.objects.link(o)
def light(n,t,e,loc,size,c=(1,1,1)):l=bpy.data.lights.new(n,'AREA');l.energy=e;l.size=size;l.color=c;o=bpy.data.objects.new(n,l);o.location=loc;o.rotation_euler=(-V(loc)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
light('k','',520,(-4,6,7),4,(1,.93,.86));light('f','',170,(5,-2,8),6,(.72,.82,1.));light('r','',150,(0,7,-1.5),5,(.8,.9,1.));w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.14,.20,1)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));c.data.type='ORTHO';c.location=(0,0,20);sc.collection.objects.link(c);sc.camera=c
def shot(n,W,H,units,cy):sc.render.resolution_x,sc.render.resolution_y=W,H;c.data.ortho_scale=units;c.location=(0,cy,20);sc.render.filepath='/tmp/iv/%s.png'%n;bpy.ops.render.render(write_still=True)
a=text('Paper Trails',2.0,1.0,.09,.024);bpy.context.view_layer.update();print('SIZE',a.dimensions[:]);X=a.dimensions[0]/2
# a vine wanders through the word, in front of some letters and behind others
P=[(-X*.90,-.14,-.16),(-X*.80,.20,.24),(-X*.68,.52,.28),(-X*.56,.80,-.12),(-X*.43,.98,-.20),(-X*.30,.80,.26),(-X*.18,.40,.32),(-X*.05,.16,.30),(X*.07,.30,-.02),(X*.19,.72,-.20),(X*.31,1.02,-.20),(X*.44,.86,.28),(X*.56,.46,.32),(X*.68,.26,.30),(X*.79,.52,-.10),(X*.89,1.00,-.18),(X*.97,1.36,-.05),(X*1.045,1.50,.05),(X*1.10,1.44,.05)]
B1=[P[4],(-X*.40,1.28,-.05),(-X*.345,1.50,0),(-X*.33,1.70,0)];B2=[P[10],(X*.335,1.32,-.05),(X*.385,1.54,0),(X*.44,1.62,0)];B3=[P[1],(-X*.80,-.10,.26),(-X*.765,-.36,.2),(-X*.775,-.56,.12)];B4=[P[13],(X*.70,-.04,.3),(X*.675,-.30,.25),(X*.69,-.48,.2)]
vine(P,.036);[vine(b,.022) for b in(B1,B2,B3,B4)]
for p,q,s in((P[2],2.3,.26),(P[4],2.7,.26),(P[5],.7,.24),(P[7],-1.2,.25),(P[9],2.5,.24),(P[11],.5,.25),(P[13],-2.4,.24),(P[14],.1,.25),(P[15],2.5,.26),(P[16],2.2,.24),(P[18],-.5,.30),(B1[1],2.6,.22),(B1[2],.3,.23),(B1[3],1.9,.29),(B2[2],2.2,.22),(B2[3],.2,.28),(B3[2],-.3,.21),(B3[3],-1.9,.27),(B4[2],3.5,.21),(B4[3],-1.1,.27)):leaf((p[0],p[1],p[2]+.05),q,s)
shot('name',2400,1020,X*2.32,.42)
for o in list(sc.objects):
    if o.type in('FONT','CURVE','MESH'):o.hide_render=True
b=text('Studios',2.0,1.14,.09,.026);bpy.context.view_layer.update();print('S',b.dimensions[:]);shot('studios',960,360,b.dimensions[0]*1.12,.55)
