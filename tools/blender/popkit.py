"""Dec 29 f: popkit.glb: what flies when something is shot. Paper-cut feathers, fluff, blood drops and splats, and the little pile of loot a bird leaves.
python3 popkit.py <out dir> [preview.png]     colours are vertex colours; feathers are pale and get their colour in the game"""
import bpy,sys,math,random
from mathutils import Vector as V,Matrix
OUT=sys.argv[1];PRE=sys.argv[2] if len(sys.argv)>2 else None
bpy.ops.wm.read_factory_settings(use_empty=True);R=random.Random(11)
hx=lambda h:tuple(((h>>s&255)/255) for s in(16,8,0));mul=lambda c,k:tuple(min(1,a*k) for a in c);mix=lambda a,b,t:tuple(x*(1-t)+y*t for x,y in zip(a,b))
class M:   # y up; every face has its own colour, like cut paper
    def __init__(s,n):s.n=n;s.v=[];s.f=[];s.c=[]
    def add(s,vs,c):
        i=len(s.v);s.v+=[V(p) for p in vs];s.f.append(tuple(range(i,i+len(vs))));s.c.append(c)
    def done(s):
        me=bpy.data.meshes.new(s.n);me.from_pydata([(p.x,-p.z,p.y) for p in s.v],[],s.f);a=me.color_attributes.new('Color','FLOAT_COLOR','CORNER')
        for p,c in zip(me.polygons,s.c):
            for l in p.loop_indices:a.data[l].color=(*c,1)
        me.color_attributes.active_color=a;o=bpy.data.objects.new(s.n,me);bpy.context.collection.objects.link(o);return o
def feather(n,L,W,curl,notch,q):
    m=M(n);N=7;st=[]
    for i in range(N+1):
        t=i/N;w=W*math.sin(math.pi*min(1,.10+t*.93))**.7*(1-.25*t);st.append((V((0,curl*math.sin(t*2.2)*L,(t-.42)*L)),w if 0<i<N else 0))
    for s in(-1,1):
        for i in range(N):
            (a,wa),(b,wb)=st[i],st[i+1];cut=notch and (i==4 and s>0 or i==2 and s<0)
            wb2=wb*(.55 if cut else 1);A=a+V((s*wa,.16*wa,-.25*wa));B=b+V((s*wb2,.16*wb2,-.25*wb2));sh=(1.0 if s>0 else .84)*(1-.05*(i%2));c=(sh,sh,sh)
            if wa<1e-6:m.add([a,b,B],c)
            elif wb<1e-6:m.add([a,b,A],c)
            else:m.add([a,b,B,A],c)
    r=W*.055;up=V((0,.004,0))   # quill
    P=[V((0,curl*math.sin(-.25)*L,-.60*L))]+[p for p,_ in st[:-1]]
    for i in range(len(P)-1):
        a,b=P[i]+up,P[i+1]+up;k=r*(1-i/len(P)*.7);m.add([a+V((-k,0,0)),b+V((-k*.85,0,0)),b+V((k*.85,0,0)),a+V((k,0,0))],q)
    return m.done()
QU=hx(0xcbb48c);feather('feather_0',.17,.030,.16,1,QU);feather('feather_1',.12,.028,.30,0,QU);feather('feather_2',.24,.034,.10,1,QU)
def fluff(n,k,r):
    m=M(n)
    for i in range(k):
        d=V((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized();e=d.cross(V((.3,1,.2))).normalized()*r*.17;s=R.uniform(.82,1);l=r*R.uniform(.7,1.1);m.add([d*l*.12-e*.5,d*l*.62-e,d*l,d*l*.62+e,d*l*.12+e*.5],(s,s,s))
    return m.done()
fluff('fluff',11,.055)
# blood: thick paper drops and splats; a dark heart, a lighter cut rim
B0,B1,B2=hx(0x6d1414),hx(0x9c1f1b),hx(0xc23a2c)
def drop(n,r,l):
    m=M(n);K=6;rg=[(-.9*r,0),(-.55*r,.85*r),(.15*r,.95*r),(.8*r+l*.4,.45*r),(r+l,0)]
    for j in range(4):
        (z0,a),(z1,b)=rg[j],rg[j+1]
        for i in range(K):
            p,q=i/K*math.tau,(i+1)/K*math.tau;f=lambda z,rr,t:V((math.cos(t)*rr,math.sin(t)*rr,z));sh=mix(B1,B2,.5+.5*math.sin((p+q)/2))
            vs=[f(z0,a,p),f(z0,a,q),f(z1,b,q),f(z1,b,p)] if a and b else ([f(z0,0,0),f(z1,b,q),f(z1,b,p)] if b else [f(z0,a,p),f(z0,a,q),f(z1,0,0)]);m.add(vs,mul(sh,R.uniform(.93,1.07)))
    return m.done()
drop('drop_0',.016,.020);drop('drop_1',.022,.0)
def blot(m,cx,cz,r,n,sp,h):
    ph=R.uniform(0,6.28);o=[];big=n>12;n=38 if big else 9   # round and runny (stars looked like maple leaves): soft lobes, a few fingers with fat round ends
    F=[(R.uniform(0,6.28),R.uniform(.12,.12+sp*.55),R.uniform(.17,.27)) for _ in range(5)] if big else []
    for i in range(n):
        a=ph+i/n*math.tau;k=.74+.07*math.sin(3*a+ph)+.05*math.sin(5*a+2*ph) if big else R.uniform(.85,1.05)
        for f,l,w in F:
            d=abs((a-f+math.pi)%math.tau-math.pi);k+=l*math.exp(-(d/w)**4)
        o.append((math.cos(a),math.sin(a),r*k))
    for i in range(n):
        a,b=o[i],o[(i+1)%n];P=lambda q,k,y:V((cx+q[0]*q[2]*k,y,cz+q[1]*q[2]*k))
        m.add([V((cx,h,cz)),P(b,.62,h*.95),P(a,.62,h*.95)],mul(B0,R.uniform(.95,1.12)));m.add([P(a,.62,h*.95),P(b,.62,h*.95),P(b,.90,h*.6),P(a,.90,h*.6)],mul(B1,R.uniform(.95,1.06)));m.add([P(a,.90,h*.6),P(b,.90,h*.6),P(b,1,0),P(a,1,0)],mul(B2,R.uniform(.92,1.0)))
def splat(n,k,sp,sat):
    m=M(n);blot(m,0,0,.5,k,sp,.030)
    for i in range(sat):
        a=R.uniform(0,6.28);d=R.uniform(.72,1.05);r=R.uniform(.045,.12);blot(m,math.cos(a)*d,math.sin(a)*d,r,7,.25,.014)
    return m.done()
splat('splat_0',18,.55,6);splat('splat_1',14,.9,8);splat('splat_2',20,.30,3)
m=M('splat_3')   # a flung streak, points to +z
for i in range(7):
    t=i/6;blot(m,R.uniform(-.05,.05),-.45+t*1.45,.20*(1-t)**.8+.035,9,.35,.022*(1-t)+.006)
m.done()
# the loot: a small joint of meat with a ribbon of twine, on a bed of feathers
m=M('loot_bird');FE=[hx(c) for c in(0xe9e2d2,0xb98a57,0x8d97a3,0xd8cdb8)]
for i in range(5):
    a=i/5*math.tau+.9+R.uniform(-.3,.3);L=R.uniform(.17,.24);W=.034;d=V((math.cos(a),0,math.sin(a)));e=V((-d.z,0,d.x));c=FE[i%4];y=.012+.006*(i%3)
    for s in(-1,1):m.add([d*.03+V((0,y,0)),d*(.03+L*.55)+e*s*W+V((0,y+.012,0)),d*(.03+L)+V((0,y+.03,0)),d*(.03+L*.5)+V((0,y+.02,0))],mul(c,1 if s>0 else .84))
def tube(m,P,r,col,K=8):
    fr=[]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();u=d.cross(V((0,1,.01))).normalized();w=u.cross(d);fr.append([p+(u*math.cos(k/K*math.tau)+w*math.sin(k/K*math.tau))*r[i] for k in range(K)])
    for i in range(len(P)-1):
        for k in range(K):m.add([fr[i][k],fr[i][(k+1)%K],fr[i+1][(k+1)%K],fr[i+1][k]],mul(col(i),R.uniform(.93,1.07)*(1.08 if math.sin((k+.5)/K*math.tau)>0 else .86)))
    m.add(fr[0][::-1],mul(col(0),.9));m.add(fr[-1],mul(col(len(P)-1),1.05))
MT,FT,BN=hx(0xc4574a),hx(0xe8b9a0),hx(0xf0e6d0)
k=1.55;Y=lambda x,y,z:V((x*k,y*k-.02,z*k))   # a fat drumstick
tube(m,[Y(-.115,.070,0),Y(-.095,.074,0),Y(-.05,.080,0),Y(.0,.080,.004),Y(.045,.072,.008),Y(.085,.062,.012)],[r*k for r in(.018,.046,.062,.058,.036,.017)],lambda i:mix(MT,FT,(.0,.08,.16,.30,.50,.75)[i]),9)
tube(m,[Y(.080,.062,.012),Y(.150,.056,.016)],[.012*k,.011*k],lambda i:BN,6)
for s in(-1,1):tube(m,[Y(.144,.054+s*.011,.016),Y(.168,.056+s*.015,.016)],[.014*k,.011*k],lambda i:BN,6)
m.done()
for o in bpy.data.objects:print(o.name,len(o.data.polygons),[round(x,3) for x in o.dimensions])
bpy.ops.export_scene.gltf(filepath=OUT+'/popkit.glb',export_format='GLB',export_yup=True,export_normals=True,export_texcoords=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_materials='PLACEHOLDER',export_animations=False)
if PRE:
    mt=bpy.data.materials.new('p');mt.use_nodes=True;nt=mt.node_tree;at=nt.nodes.new('ShaderNodeVertexColor');at.layer_name='Color';b=nt.nodes['Principled BSDF'];nt.links.new(at.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.9
    pos={'feather_0':(-.9,.55,3),'feather_1':(-.45,.55,3),'feather_2':(.05,.55,3),'fluff':(.5,.55,4),'drop_0':(.8,.6,6),'drop_1':(1.05,.6,6),'splat_0':(-.95,-.25,.55),'splat_1':(-.2,-.25,.5),'splat_2':(.5,-.25,.5),'splat_3':(1.1,-.2,.5),'loot_bird':(1.05,.35,.0)}
    for o in bpy.data.objects:
        o.data.materials.clear();o.data.materials.append(mt);p=pos[o.name];s=p[2] or 1.3;o.location=(p[0],p[1],.02);o.scale=(s,)*3
    bpy.ops.mesh.primitive_plane_add(size=9);g=bpy.context.object;gm=bpy.data.materials.new('g');gm.use_nodes=True;gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.32,.33,.14,1);g.data.materials.append(gm)
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(co);co.location=(.1,-2.1,2.5);co.rotation_euler=(math.radians(41),0,0);c.lens=38;s=bpy.context.scene;s.camera=co
    l=bpy.data.lights.new('l','SUN');l.energy=3.5;lo=bpy.data.objects.new('l',l);lo.rotation_euler=(.7,.3,.4);bpy.context.collection.objects.link(lo);w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.75,1)
    s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.device='CPU';s.view_settings.view_transform='Standard';s.render.resolution_x=1200;s.render.resolution_y=760;s.render.filepath=PRE;bpy.ops.render.render(write_still=True)
