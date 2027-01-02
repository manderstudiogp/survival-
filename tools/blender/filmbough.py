# Jan 1 y: real boughs for the near trees. Every needle and leaf is a folded strip of paper in Blender; rendered from above: R light, G wood, A shape + a normal picture. 2 x 2 tiles
import bpy,sys,math,numpy as np,random
from mathutils import Vector,Matrix
OUT=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '/home/claude/film/';RES=768
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=40;S.cycles.use_denoising=False;S.render.resolution_x=S.render.resolution_y=RES;S.render.film_transparent=True;S.view_settings.view_transform='Raw';S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.image_settings.color_depth='8';S.cycles.max_bounces=3
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(cam);S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=1.0;cam.location=(0,.5,3)
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True
sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));S.collection.objects.link(sun);sun.data.energy=1.9;sun.data.angle=.35;sun.rotation_euler=(-.55,.45,0)
class M:
    def __init__(s):s.v=[];s.f=[];s.m=[]
    def strip(s,p,d,n,l,w,mi,fold=.35,pts=((0,.35),(.35,1),(.75,.8),(1,0))):
        d=d.normalized();sd=d.cross(n).normalized();n=sd.cross(d).normalized();b=len(s.v)
        for t,k in pts:
            c=p+d*l*t-n*l*.10*t*t;s.v+=[c,c+sd*w*k+n*w*k*fold,c-sd*w*k+n*w*k*fold]
        for i in range(len(pts)-1):
            a=b+i*3;s.f+=[(a,a+1,a+4,a+3),(a,a+3,a+5,a+2)];s.m+=[mi,mi]
    def leaf(s,p,d,n,l,mi,o):
        d=d.normalized();sd=d.cross(n).normalized();n=sd.cross(d).normalized();b=len(s.v);u=[q[0] for q in o]
        for t in u:s.v.append(p+d*l*t-n*l*.22*t*t)
        for sg in(1,-1):
            k=len(s.v)
            for t,w in o:s.v.append(p+d*l*t-n*l*.22*t*t+sd*sg*w*l+n*w*l*.45)
            for i in range(len(o)-1):
                q=(b+i,b+i+1,k+i+1,k+i);s.f.append(q if sg>0 else q[::-1]);s.m.append(mi)
    def tube(s,P,r0,r1,mi,N=6):
        b=len(s.v);n=len(P)
        for i,p in enumerate(P):
            d=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized();a=d.orthogonal().normalized();c=d.cross(a);r=r0+(r1-r0)*i/(n-1)
            for k in range(N):t=k/N*6.2832;s.v.append(p+(a*math.cos(t)+c*math.sin(t))*r)
        for i in range(n-1):
            for k in range(N):a=b+i*N+k;c=b+i*N+(k+1)%N;s.f.append((a,c,c+N,a+N));s.m.append(mi)
    def obj(s,mats):
        me=bpy.data.meshes.new('m');me.from_pydata([tuple(v) for v in s.v],[],s.f);me.polygons.foreach_set('material_index',s.m)
        for m in mats:me.materials.append(m)
        o=bpy.data.objects.new('m',me);S.collection.objects.link(o);return o
def mat(kind,wood=0):
    m=bpy.data.materials.new('m');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial')
    if kind=='lit':
        b=nt.nodes.new('ShaderNodeBsdfDiffuse');t=nt.nodes.new('ShaderNodeBsdfTranslucent');x=nt.nodes.new('ShaderNodeMixShader');x.inputs[0].default_value=0 if wood else .35
        g=nt.nodes.new('ShaderNodeNewGeometry');r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.5,.5,.5,1) if not wood else (.34,.34,.34,1);r.color_ramp.elements[1].color=(.95,.95,.95,1) if not wood else (.6,.6,.6,1)
        nt.links.new(g.outputs['Random Per Island'],r.inputs[0])
        for q in(b,t):nt.links.new(r.outputs[0],q.inputs['Color'])
        nt.links.new(b.outputs[0],x.inputs[1]);nt.links.new(t.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],o.inputs[0])
    else:
        e=nt.nodes.new('ShaderNodeEmission');nt.links.new(e.outputs[0],o.inputs[0])
        if kind=='wood':e.inputs[0].default_value=(wood,wood,wood,1)
        elif kind=='hue':g=nt.nodes.new('ShaderNodeNewGeometry');nt.links.new(g.outputs['Random Per Island'],e.inputs[0])
        else:
            g=nt.nodes.new('ShaderNodeNewGeometry');v=nt.nodes.new('ShaderNodeVectorMath');v.operation='MULTIPLY_ADD';v.inputs[1].default_value=(.5,.5,.5);v.inputs[2].default_value=(.5,.5,.5);nt.links.new(g.outputs['Normal'],v.inputs[0]);nt.links.new(v.outputs[0],e.inputs[0])
    return m
def path(p,d,L,n,droop,rng,wig=.10):
    P=[p.copy()];d=d.normalized()
    for i in range(n):d=(d+Vector((rng.uniform(-wig,wig),rng.uniform(-wig,wig),-droop/n+rng.uniform(-wig,wig)*.3))).normalized();P.append(P[-1]+d*L/n)
    return P
def along(P,t):
    x=t*(len(P)-1);i=min(int(x),len(P)-2);f=x-i;return P[i].lerp(P[i+1],f),(P[i+1]-P[i]).normalized()
UP=Vector((0,0,1))
def needles(m,P,rng,l,w,dens,t0=0.,tip=1):
    L=sum((P[i+1]-P[i]).length for i in range(len(P)-1));n=int(L*dens)
    for i in range(n):
        t=t0+(1-t0)*(i+rng.random())/n;p,d=along(P,t);sd=d.cross(UP).normalized();a=rng.uniform(-1.9,1.9);r=(sd*math.sin(a)+UP*math.cos(a)*.75).normalized()
        q=(d*rng.uniform(.75,1.15)+r).normalized();m.strip(p,q,(r+UP*.6).normalized(),l*rng.uniform(.7,1.1)*(1-.35*t),w*rng.uniform(.8,1.2),0)
    if tip:
        p,d=along(P,1)
        for k in range(9):
            r=Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-.2,1)));m.strip(p,(d*1.3+r*.55).normalized(),UP,l*.75,w,0)
def pine(seed,n,full):
    rng=random.Random(seed);m=M();A=path(Vector((0,.015,0)),Vector((rng.uniform(-.06,.06),1,.10)),.92,12,.42,rng,.05);m.tube(A,.0105,.003,1)
    for i in range(n):
        t=.10+.84*(i+.5*rng.random())/n;p,d=along(A,t);sg=1 if i%2 else -1;sd=d.cross(UP)*sg;L=(.44*(1-t)**.75+.075)*rng.uniform(.80,1.1)*full
        B=path(p,d*rng.uniform(.55,.85)+sd+UP*.05,L,7,.45,rng,.07);m.tube(B,.0052,.0018,1,4)
        k=int(3+L*14)
        for j in range(k):
            tt=.22+.7*(j+.5*rng.random())/k;q,e=along(B,tt);s2=1 if j%2 else -1;l2=L*(.42*(1-tt)+.10);C=path(q,e*1.0+e.cross(UP)*s2*.9,l2,4,.35,rng,.06);needles(m,C,rng,.042,.0034,190)
        needles(m,B,rng,.045,.0035,175,.06)
    needles(m,A,rng,.045,.0036,150,.12);return m
OAK=[(0,.02),(.10,.10),(.2,.17),(.28,.13),(.4,.26),(.5,.17),(.62,.27),(.72,.16),(.84,.18),(.94,.08),(1,0)]
MAP=[(0,.02),(.08,.18),(.16,.40),(.26,.26),(.36,.50),(.46,.30),(.58,.42),(.66,.20),(.82,.16),(1,0)]
BIR=[(0,.02),(.12,.22),(.30,.33),(.5,.29),(.75,.14),(1,0)]
def leafy(seed,sh,l,n):   # Jan 2: three times as many, smaller leaves on finer twigs (they read as leaves, not as paint strokes)
    rng=random.Random(seed);m=M();A=path(Vector((0,.015,0)),Vector((0,1,.1)),.80,10,.35,rng,.10);m.tube(A,.010,.003,1);T=[]
    for i in range(10):
        t=.12+.82*i/10;p,d=along(A,t);sg=1 if i%2 else -1;B=path(p,d*.8+d.cross(UP)*sg,(.43*(1-t)+.12)*rng.uniform(.85,1.1),6,.4,rng,.14);m.tube(B,.0055,.0018,1,5);T.append((B,.25))
        for j in range(4):q,e=along(B,.25+.2*j);C=path(q,e*.9+e.cross(UP)*(1 if j%2 else -1)*.9,.15*rng.uniform(.7,1.1),4,.3,rng,.14);m.tube(C,.0028,.0012,1,4);T.append((C,.15));T.append((C,.3))
    for k in range(3):q,e=along(A,.9);C=path(q,e+e.cross(UP)*(k-1)*.7,.14,4,.3,rng,.12);m.tube(C,.0028,.0012,1,4);T.append((C,.1));T.append((C,.1))
    for i in range(n):
        B,t0=rng.choice(T);t=t0+(1-t0)*rng.random()**.6;p,d=along(B,t);sd=d.cross(UP).normalized()*rng.choice((1,-1));q=(d*rng.uniform(.3,1.1)+sd*rng.uniform(.2,1.1)+UP*rng.uniform(-.45,.35)).normalized();st=rng.uniform(.006,.022);z=UP*rng.uniform(-.04,.05)
        nn=(UP+Vector((rng.uniform(-.75,.75),rng.uniform(-.75,.75),0))).normalized();a=p+q*st+z;L_=l*rng.choice((.7,.85,1,1,1.15));e=a+q*L_
        if abs(e.x)>.485 or not .01<e.y<.985:continue
        m.strip(p,(a-p).normalized(),nn,(a-p).length,.0011,1,0,((0,1),(1,.7)));m.leaf(a,q,nn,L_,0,sh)
    return m
def shots(name,m):
    lit=[mat('lit'),mat('lit',1)];o=m.obj(lit);W.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
    for kind,ms in(('lit',lit),('wood',[mat('wood',0.),mat('wood',1.)]),('nor',[mat('nor')]*2),('hue',[mat('hue')]*2)):
        for i,q in enumerate(ms):o.data.materials[i]=q
        W.node_tree.nodes['Background'].inputs[1].default_value=.55 if kind=='lit' else 0;sun.hide_render=kind!='lit';S.cycles.samples=40 if kind=='lit' else 12
        S.render.filepath=OUT+name+'_'+kind+'.png';bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(o)
if __name__=='__main__':
    import time;t=time.time()
    for n,f in(('pineA',lambda:pine(3,20,1.)),('pineB',lambda:pine(8,15,1.12)),('maple',lambda:leafy(5,MAP,.088,330)),('birch',lambda:leafy(9,BIR,.064,520))):
        m=f();print(n,len(m.f),'faces',flush=True);shots(n,m);print(n,round(time.time()-t),'s',flush=True)
