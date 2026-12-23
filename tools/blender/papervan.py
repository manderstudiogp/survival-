"""Dec 22 h: PAPERVAN. The camper as a folded-paper model, built from scratch: flat creased panels, no textures; every face carries its own paper colour (vertex colours).
   Same size, place and direction as models/van.glb (front = -y here, +z in the game; door on the -x side). Objects: body, glass (windows, lit at night), lamps_f, lamps_r, wheel_fl/fr/rl/rr.
   python3 tools/blender/papervan.py [preview.jpg]   ->  models/papervan.glb"""
import bpy,sys,os,math,random
from mathutils import Vector as V
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));R=random.Random(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
C=dict(green=(.17,.29,.22),green2=(.13,.23,.19),cream=(.80,.73,.57),cream2=(.70,.62,.47),must=(.88,.60,.12),orange=(.87,.36,.09),rust=(.52,.20,.10),frame=(.90,.84,.70),glass=(.60,.70,.68),glass2=(.72,.80,.74),
  screen=(.42,.55,.56),screen2=(.55,.66,.63),lamp=(.98,.90,.66),red=(.80,.13,.08),amber=(.95,.55,.10),tyre=(.16,.15,.15),tyre2=(.23,.21,.20),hub=(.80,.72,.55),hub2=(.62,.52,.38),dark=(.12,.13,.12))
class M:
    def __init__(s,n):s.n=n;s.v=[];s.f=[];s.c=[]
    def tri(s,a,b,c,col,k=.07):
        o=len(s.v);s.v+=[tuple(a),tuple(b),tuple(c)];s.f.append((o,o+1,o+2));t=1+R.uniform(-k,k);s.c.append(tuple(min(1,x*t) for x in C[col]))
    def quad(s,a,b,c,d,col,flip=0,k=.07):
        if flip:s.tri(a,b,d,col,k);s.tri(b,c,d,col,k)
        else:s.tri(a,b,c,col,k);s.tri(a,c,d,col,k)
    def fan(s,m,ring,cols,k=.05):
        for i in range(len(ring)):s.tri(m,ring[i],ring[(i+1)%len(ring)],cols[i%len(cols)],k)
    def box(s,lo,hi,col,inset=0,top=None):
        """a folded box, its top smaller by inset; every side creased on the diagonal"""
        (x0,y0,z0),(x1,y1,z1)=lo,hi;b=[V((x0,y0,z0)),V((x1,y0,z0)),V((x1,y1,z0)),V((x0,y1,z0))];t=[V((x0+inset,y0+inset,z1)),V((x1-inset,y0+inset,z1)),V((x1-inset,y1-inset,z1)),V((x0+inset,y1-inset,z1))]
        for i in range(4):s.quad(b[i],b[(i+1)%4],t[(i+1)%4],t[i],col,i%2)
        s.fan((t[0]+t[2])/2,t,[top or col]);s.quad(b[3],b[2],b[1],b[0],col)
body,glass,lf,lr=M('body'),M('glass'),M('lamps_f'),M('lamps_r')
# ---- shell: stations along the van (y, half width, roof height, where the wall turns into the roof)
ST=[(-1.99,.76,1.17,1.05),(-1.88,.87,1.27,1.16),(-1.42,.90,2.02,1.78),(-1.22,.91,2.19,1.86),(-.52,.91,2.22,1.88),(.25,.91,2.20,1.88),(.98,.91,2.22,1.88),(1.52,.90,2.17,1.84),(1.87,.85,1.98,1.66),(2.05,.74,1.62,1.36)]
BELT=1.10
def ring(i):
    y,w,t,s=ST[i];b=min(BELT,s-.07)
    return [V((w*.88,y,.40)),V((w,y,.58)),V((w,y,b)),V((w*(.955 if s>1.3 else .97),y,s)),V((w*.74,y,t)),V((0,y,t+.045))]
mir=lambda p:V((-p.x,p.y,p.z))
for sd in(1,-1):
    f=(lambda p:p) if sd>0 else mir
    for i in range(len(ST)-1):
        A,B=ring(i),ring(i+1)
        for j in range(5):
            col=['green2','green','cream','cream','cream2'][j];a,b,c,d=A[j],B[j],B[j+1],A[j+1]
            if i==0 and j>=3:col='green'
            if i==0 and j==2:col='green'
            if i==1:col={3:'green',4:'screen'}.get(j,col)
            q=[f(x) for x in(a,b,c,d)];q=q if sd>0 else q[::-1]
            if i==1 and j==4:continue      # the windscreen goes here
            if j in(1,2,3,4) and 2<=i<=6:  # large panels get a soft fold: the middle point stands out a little
                m=sum(q,V())/4;n=(q[1]-q[0]).cross(q[3]-q[0]).normalized();m=m+n*(.022 if (i+j)%2 else -.012);body.fan(m,q,[col],.06)
            else:body.quad(*q,col,(i+j)%2)
# floor, nose and tail
for i in range(len(ST)-1):
    a,b=ring(i)[0],ring(i+1)[0];body.quad(mir(a),mir(b),b,a,'dark')
for i,rev in((0,0),(len(ST)-1,1)):
    r=ring(i);loop=[p for p in r]+[mir(p) for p in r[-2::-1]];m=V((0,r[0].y+(-.05 if not rev else .05),.82 if not rev else .95))
    if rev:loop=loop[::-1]
    for k in range(len(loop)):
        a,b=loop[k],loop[(k+1)%len(loop)];hi=(a.z+b.z)/2;body.tri(m,b,a,'green' if hi<1.2 else 'cream')
# ---- helpers on the side walls
def side(sd,y,z,o=0):
    """a point on the side wall at (y,z), o out of it"""
    for i in range(len(ST)-1):
        if ST[i][0]<=y<=ST[i+1][0]:
            t=(y-ST[i][0])/(ST[i+1][0]-ST[i][0]);A,B=ring(i),ring(i+1);P=[a.lerp(b,t) for a,b in zip(A,B)]
            for j in range(4):
                if P[j].z<=z<=P[j+1].z:
                    u=(z-P[j].z)/(P[j+1].z-P[j].z);x=P[j].x+(P[j+1].x-P[j].x)*u;return V((sd*(x+o),y,z))
    raise SystemExit((y,z))
def orient(q,sd):return q if sd>0 else q[::-1]
def panel(m,sd,y0,y1,z0,z1,o,cols,cut=.05,rim=None,rimw=0,base=.03):
    """a raised paper panel with clipped corners on a side wall, creased towards its middle"""
    def oct_(e,off):
        a,b,c,d=y0-e,y1+e,z0-e,z1+e;k=cut+e*.5;return orient([side(sd,*p,off) for p in((a+k,c),(b-k,c),(b,c+k),(b,d-k),(b-k,d),(a+k,d),(a,d-k),(a,c+k))],sd)
    if rim:
        out,inn=oct_(rimw,o),oct_(0,o+.004);w=oct_(rimw,-base)
        for i in range(8):j=(i+1)%8;body.quad(w[i],w[j],out[j],out[i],rim,i%2);body.quad(out[i],out[j],inn[j],inn[i],rim,i%2)
        g=oct_(0,o-.018)
        for i in range(8):j=(i+1)%8;body.quad(inn[i],inn[j],g[j],g[i],rim)
        r=g
    else:
        r=oct_(0,o);w=oct_(0,-base)
        for i in range(8):j=(i+1)%8;body.quad(w[i],w[j],r[j],r[i],cols[0],i%2)
    c=side(sd,(y0+y1)/2+.03,(z0+z1)/2+.02,o-.006);m.fan(c,r,cols)
# stripe: a zigzag paper ribbon along both sides, door side broken by the door
def ribbon(sd,y0,y1,n):
    z0,z1=1.02,1.17
    for i in range(n):
        a,b=y0+(y1-y0)*i/n,y0+(y1-y0)*(i+1)/n;m=(a+b)/2;up=.10 if i%2 else 0
        A,B,Cc,D=side(sd,a,z0,.014),side(sd,b,z0,.014),side(sd,b,z1,.014),side(sd,a,z1,.014);T=side(sd,m,z1+.11,.020);L=side(sd,m,z0-.09,.020);mm=side(sd,m,(z0+z1)/2,.030)
        for q in orient([A,B,Cc,D],sd),:body.fan(mm,q,['must','must','orange','must'],.06)
        body.tri(*orient([D,Cc,T],sd),'must');body.tri(*orient([B,A,L],sd),'orange')
ribbon(1,-1.7,1.75,11);ribbon(-1,-1.7,-.42,4);ribbon(-1,.42,1.75,4)
G=['glass','glass2','glass','glass2','glass2','glass','glass2','glass']
for y0,y1 in((-1.22,-.62),(-.22,.32),(.72,1.30)):panel(glass,1,y0,y1,1.30,1.76,.035,G,.07,'frame',.05)
for y0,y1 in((-1.22,-.66),(.72,1.32)):panel(glass,-1,y0,y1,1.30,1.76,.035,G,.07,'frame',.05)
# door: orange, creased like a star, with a little window, a handle and a step
panel(body,-1,-.30,.28,.50,1.80,.085,['orange','rust','orange','orange','rust','orange','orange','orange'],.05,'frame',.035)
panel(glass,-1,-.17,.15,1.38,1.68,.115,G,.05,'frame',.03,0)
h=side(-1,.20,1.10,.115);body.box((h.x-.03,h.y-.05,h.z-.02),(h.x+.03,h.y+.05,h.z+.02),'must',.01);body.box((-1.06,-.30,.33),(-.82,.28,.40),'rust',.02)
# vent on the far side
for k in range(4):
    z=.68+k*.055;a,b=side(1,.36,z,.0),side(1,.66,z,.0);c,d=side(1,.66,z+.045,.035),side(1,.36,z+.045,.035);body.quad(a,b,c,d,'cream2');e,g=side(1,.66,z+.05,0),side(1,.36,z+.05,0);body.quad(d,c,e,g,'dark')
# wheel arches: a folded flap over every wheel
WY=(-1.23,1.17);WR=.36
for sd in(1,-1):
    for wy in WY:
        n=6;I=[];O=[]
        for k in range(n+1):
            a=math.pi*k/n;I.append((wy-math.cos(a)*(WR+.05),.36+math.sin(a)*(WR+.05)));O.append((wy-math.cos(a)*(WR+.16),.36+math.sin(a)*(WR+.15)))
        for k in range(n):
            def P(p,o):
                z=max(.405,p[1]);return side(sd,p[0],z,o)
            q=orient([P(I[k],.085),P(O[k],.02),P(O[k+1],.02),P(I[k+1],.085)],-sd);body.quad(*q,'rust' if k%2 else 'orange',k%2)
            q=orient([P(I[k],-.05),P(I[k],.085),P(I[k+1],.085),P(I[k+1],-.05)],-sd);body.quad(*q,'dark')
# windscreen: two creased panes in a paper frame, following the slope
A,B=ring(1),ring(2);a,b,c=A[4],B[4],B[5];d=A[5]
for sd in(1,-1):
    f=(lambda p:p) if sd>0 else mir
    lo0,hi0=V((A[4].x,A[4].y,A[4].z)),V((B[4].x,B[4].y,B[4].z));lo1,hi1=A[5],B[5];side0,side1=A[3],B[3]
    n=(hi0-lo0).cross(lo1-lo0).normalized();n=n if n.y<0 else -n
    fr=[lo1,lo0,hi0,hi1];body.quad(*[f(p) for p in (fr if sd<0 else fr[::-1])],'frame')
    cx=[lo1.lerp(lo0,.07).lerp(hi1.lerp(hi0,.07),.10),lo1.lerp(lo0,.93).lerp(hi1.lerp(hi0,.93),.10),lo1.lerp(lo0,.93).lerp(hi1.lerp(hi0,.93),.80),lo1.lerp(lo0,.07).lerp(hi1.lerp(hi0,.07),.80)]
    cx=[p+n*.022 for p in cx];m=(cx[0]+cx[2])/2+n*.02+V((.05,0,.03));q=[f(p) for p in (cx if sd<0 else cx[::-1])];glass.fan(f(m),q,['screen','screen2','screen','screen2'])
# visor: a pleated paper awning
n=10
for k in range(n):
    x0,x1=-.80+1.6*k/n,-.80+1.6*(k+1)/n;e=lambda x:.10*(abs(x)/.8)**2;up=lambda i:.0 if i%2 else .035
    p=lambda x,i:(V((x,-1.36+e(x),2.12-e(x)*.6+up(i))),V((x*1.06,-1.88+e(x)*1.2,1.90-e(x)*.5+up(i))),V((x*1.06,-1.90+e(x)*1.2,1.80-e(x)*.5+up(i))))
    a,b=p(x0,k),p(x1,k+1);col='must' if k%2 else 'cream';body.quad(a[0],a[1],b[1],b[0],col,k%2);body.quad(a[1],a[2],b[2],b[1],col,k%2);body.quad(b[0],b[1],a[1],a[0],col);body.quad(b[1],b[2],a[2],a[1],col)
for sd in(1,-1):
    f=(lambda p:p) if sd>0 else mir;body.tri(f(V((.80,-1.26,2.05))),f(V((.848,-1.78,1.87))),f(V((.848,-1.80,1.75))),'cream2');body.tri(f(V((.848,-1.80,1.75))),f(V((.848,-1.78,1.87))),f(V((.80,-1.26,2.05))),'cream2')
# roof: two folded hatches and a rack roll
body.box((-.36,.42,2.19),(.36,1.14,2.40),'cream',.09,'cream2');body.box((-.28,-.62,2.20),(.28,-.10,2.31),'cream',.05,'cream2')
# nose: grille, lamps, bumper, plate
def disc(m,c,r,d,n,cols,rim,ny):
    y=c[1];a=[V((c[0]+math.cos(k/n*6.283+.39)*r,y,c[2]+math.sin(k/n*6.283+.39)*r)) for k in range(n)];b=[V((c[0]+(p.x-c[0])*.82,y+ny*d,c[2]+(p.z-c[2])*.82)) for p in a]
    a,b=(a,b) if ny<0 else (a[::-1],b[::-1])
    for k in range(n):j=(k+1)%n;body.quad(a[k],a[j],b[j],b[k],rim,k%2)
    m.fan(V((c[0],y+ny*(d+.035),c[2])),b,cols)
for x in(.55,-.55):disc(lf,(x,-1.97,.86),.17,.09,8,['lamp'],'frame',-1)
body.box((-.30,-2.045,.72),(.30,-1.96,1.02),'rust',.0)
for k in range(5):
    x=-.24+k*.12;body.tri((x-.055,-2.05,.75),(x+.055,-2.05,.75),(x,-2.085,.87),'orange');body.tri((x+.055,-2.05,.99),(x-.055,-2.05,.99),(x,-2.085,.87),'must');body.tri((x+.055,-2.05,.75),(x+.055,-2.05,.99),(x,-2.085,.87),'orange');body.tri((x-.055,-2.05,.99),(x-.055,-2.05,.75),(x,-2.085,.87),'must')
def bumper(s):
    P=[(-.90,-1.80),(-.66,-2.10),(0,-2.14),(.66,-2.10),(.90,-1.80)]
    for i in range(4):
        (x0,y0),(x1,y1)=P[i],P[i+1];y0*=s;y1*=s;q=lambda x,y,z,e=0:V((x,y+e*s,z));Z=(.42,.51,.60)
        for a,b,ea,eb in((0,1,0,-.035),(1,2,-.035,0)):
            w=[q(x0,y0,Z[a],ea),q(x1,y1,Z[a],ea),q(x1,y1,Z[b],eb),q(x0,y0,Z[b],eb)];body.quad(*(w if s>0 else w[::-1]),'rust',i%2)
        w=[q(x0,y0,Z[2]),q(x1,y1,Z[2]),q(x1,y1,Z[2],.12),q(x0,y0,Z[2],.12)];body.quad(*(w if s>0 else w[::-1]),'rust')
        w=[q(x0,y0,Z[0],.12),q(x1,y1,Z[0],.12),q(x1,y1,Z[0]),q(x0,y0,Z[0])];body.quad(*(w if s>0 else w[::-1]),'dark')
bumper(1);bumper(-1)
body.box((-.17,-2.19,.43),(.17,-2.15,.58),'must',0)
# tail: window, lamps, plate, all lying on the back
def back(x0,x1,z0,z1,o,m,cols,rim):
    y=2.115;r=[V((x0+.04,y+o,z0)),V((x0,y+o,z0+.04)),V((x0,y+o,z1-.04)),V((x0+.04,y+o,z1)),V((x1-.04,y+o,z1)),V((x1,y+o,z1-.04)),V((x1,y+o,z0+.04)),V((x1-.04,y+o,z0))]
    c=V(((x0+x1)/2,y,(z0+z1)/2));w=[V((c.x+(p.x-c.x)*1.16,2.03,c.z+(p.z-c.z)*1.2)) for p in r]
    for i in range(8):j=(i+1)%8;body.quad(w[i],w[j],r[j],r[i],rim,i%2)
    m.fan(V((c.x+.03,y+o+.012,c.z+.02)),r,cols)
back(-.36,.36,1.12,1.42,.0,glass,G,'frame');back(-.17,.17,.68,.82,.0,body,['cream'],'rust')
for x in(.55,-.55):
    disc(lr,(x,2.03,.90),.085,.05,8,['red'],'frame',1);disc(lr,(x,2.03,.72),.075,.05,8,['amber'],'frame',1)
# wheels: drums of folded paper, fan-creased tyres, star hubs
def wheel(name,sd,wy):
    m=M(name);n=14;w=.13;cx=sd*.80;pt=lambda x,r,k:V((x,math.cos(k/n*6.283)*r,math.sin(k/n*6.283)*r))
    for k in range(n):
        a,b=pt(-w,WR,k),pt(-w,WR,k+1);c,d=pt(w,WR,k+1),pt(w,WR,k);mid=(a+c)/2*1.0;mid=V((0,mid.y*1.035,mid.z*1.035));q=[a,d,c,b];
        for u in range(4):m.tri(q[u],q[(u+1)%4],mid,'tyre' if (k+u)%2 else 'tyre2')
        for s in(1,-1):
            o0,o1=pt(s*w,WR,k),pt(s*w,WR,k+1);i0,i1=pt(s*(w+.028 if k%2 else w+.004),.215,k),pt(s*(w+.004 if k%2 else w+.028),.215,k+1);q=[o0,o1,i1,i0] if s>0 else [i0,i1,o1,o0];m.quad(*q,'tyre2' if k%2 else 'tyre',k%2)
            c_=V((s*(w+.055),0,0));t=[c_,i0,i1] if s<0 else [c_,i1,i0];t=[c_,i0,i1] if s>0 else [c_,i1,i0];m.tri(*t,'hub' if k%2 else 'hub2')
    m.at=(cx,wy,WR);return m
WH=[wheel('wheel_fl',1,WY[0]),wheel('wheel_fr',-1,WY[0]),wheel('wheel_rl',1,WY[1]),wheel('wheel_rr',-1,WY[1])]
mat=bpy.data.materials.new('paper');mat.use_nodes=True;nt=mat.node_tree;at=nt.nodes.new('ShaderNodeVertexColor');at.layer_name='Col';bs=nt.nodes['Principled BSDF'];nt.links.new(at.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=1
OB=[]
for m in[body,glass,lf,lr]+WH:
    me=bpy.data.meshes.new(m.n);me.from_pydata(m.v,[],m.f);me.update();ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER')
    for p in me.polygons:
        for li in p.loop_indices:ca.data[li].color=(*m.c[p.index],1)
    me.materials.append(mat);o=bpy.data.objects.new(m.n,me);o.location=getattr(m,'at',(0,0,0));bpy.context.collection.objects.link(o);OB.append(o)
print('PAPERVAN tris',{m.n:len(m.f) for m in[body,glass,lf,lr]+WH},'total',sum(len(m.f) for m in[body,glass,lf,lr]+WH))
if len(sys.argv)>1:
    from PIL import Image
    sc=bpy.context.scene;mat.use_backface_culling=False
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=.65;w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.90,.95,1)
    l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));l.data.energy=3.1;l.data.angle=.04;l.data.color=(1,.93,.80);l.rotation_euler=(.75,.35,.5);sc.collection.objects.link(l)
    c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(c);sc.camera=c;c.data.lens=62
    g=bpy.data.meshes.new('g');g.from_pydata([(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[],[(0,1,2,3)]);gm=bpy.data.materials.new('g');gm.use_nodes=True;gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.42,.40,.22,1);gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1;g.materials.append(gm);sc.collection.objects.link(bpy.data.objects.new('g',g))
    sc.render.engine='CYCLES';sc.cycles.samples=40;sc.cycles.use_denoising=False;sc.render.resolution_x=760;sc.render.resolution_y=520;sc.view_settings.view_transform='Standard'
    A=Image.new('RGB',(1520,1560))
    for i,(x,y,z) in enumerate([(-6,-7.4,2.6),(6,-7.4,2.6),(-6,7.4,2.8),(6,7.4,2.8),(0,-9.6,1.3),(-9,-.5,7)]):
        c.location=(x,y,z);c.rotation_euler=(V((0,0,1.1))-c.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/pv.png';bpy.ops.render.render(write_still=True);A.paste(Image.open('/tmp/pv.png').convert('RGB'),(i%2*760,i//2*520))
    A.save(sys.argv[1],quality=92)
else:bpy.ops.export_scene.gltf(filepath=ROOT+'/models/papervan.glb',export_format='GLB',export_yup=True,export_normals=True,export_vertex_color='ACTIVE',export_animations=False)
