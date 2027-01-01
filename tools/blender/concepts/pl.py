import sys;sys.path.insert(0,'.')
from lib import *
from cre import imp,setm,mem,fan,claw,feeler,mossy,mirror
import cre
def leafm():
    for n,a,b in(('fern',(.05,.13,.02),(.16,.28,.05)),('grass',(.12,.19,.03),(.32,.36,.08)),('leafR',(.45,.10,.02),(.70,.28,.04)),('leafG',(.06,.15,.03),(.18,.30,.06)),('petP',(.40,.10,.42),(.62,.28,.60)),('petY',(.75,.42,.03),(.90,.62,.08)),('petW',(.75,.75,.68),(.90,.90,.82)),('kelp',(.05,.13,.05),(.17,.24,.06)),('cap',(.50,.08,.03),(.68,.20,.06)),('sand',(.42,.36,.24),(.60,.52,.36)),('earth',(.07,.05,.03),(.16,.11,.065))):mat(n,a,b,.75,.35,9)
    mat('bloom',(.1,.5,.5),CY,.5,.2,8,CY,emis=1.6)
    MT['moss_stone']=mossy(mat('ms',(.20,.19,.165),(.38,.36,.31),.85,.8,3.2,edge=(.50,.48,.42)));MT['moss_rune']=mossy(mat('mr',(.19,.185,.165),(.36,.345,.30),.85,.7,3.5,CY,veins=.014,ss=1.1,edge=(.48,.46,.41),gs=4))
def join(ob):
    import bmesh;bpy.context.view_layer.update();ms=[];vs=[];fs=[];mi=[]
    dg=bpy.context.evaluated_depsgraph_get()
    for o in ob:
        me=o.evaluated_get(dg).data;k=len(vs);mw=o.matrix_world
        for s in [q.original for q in me.materials]:
            if s not in ms:ms.append(s)
        vs+=[tuple(mw@v.co) for v in me.vertices];q=[ms.index(s.original) for s in me.materials] or [0]
        for p in me.polygons:fs.append([k+i for i in p.vertices]);mi.append(q[min(p.material_index,len(q)-1)])
    for o in ob:bpy.data.objects.remove(o)
    me=bpy.data.meshes.new('j');me.from_pydata(vs,[],fs)
    for s in ms:me.materials.append(s)
    me.polygons.foreach_set('material_index',mi);me.polygons.foreach_set('use_smooth',[True]*len(fs));me.validate();me.update();me.use_fake_user=True;return me
def grab(f):
    a=set(bpy.data.objects);f();return join([o for o in bpy.data.objects if o not in a])
def blade(p,d,l,w,m,droop=.5):
    p=V(p);d=V(d).normalized();s=d.cross(V((0,0,1))).normalized()*w;r=[]
    for i in range(6):u=i/5;c=p+d*l*u+V((0,0,-droop*l*u*u));k=math.sin(min(1,u*1.05+.12)*math.pi)**.7 if u<1 else .02;r.append([c-s*k,c+V((0,0,w*.3*k)),c+s*k])
    return mem(r,m,.004)
PL={}
def plants():
    PL.clear()
    def fern():
        for i in range(9):
            a=i*.698+R.uniform(-.2,.2);d=V((math.cos(a),math.sin(a),1.1)).normalized();L=R.uniform(.8,1.1);s=V((-math.sin(a),math.cos(a),0))
            for k in range(1,11):
                u=k/11;c=d*L*u+V((0,0,-.62*L*u*u))
                for q in(-1,1):blade(c,s*q+d*.45,.27*(1-u)*1.25+.03,.032,MT['fern'],.25)
            tube([(0,0,0),d*L*.5+V((0,0,-.155*L)),d*L+V((0,0,-.62*L))],[.014,.01,.004],6,MT['fern'])
    def grass():
        for i in range(26):a=R.uniform(0,6.28);r=R.uniform(0,.16);blade((math.cos(a)*r,math.sin(a)*r,0),(math.cos(a)*.5,math.sin(a)*.5,1),R.uniform(.4,.85),.018,MT['grass'],.35)
    def flower(m):
        def f():
            for i in range(8):
                x,y,h=R.uniform(-.25,.25),R.uniform(-.25,.25),R.uniform(.35,.75);tube([(x,y,0),(x+.03,y,h*.5),(x,y,h)],.009,6,MT['leafG']);ball((x,y,h),.030,mat=MT['petY'],seg=10)
                for k in range(6):a=k*1.047;ball((x+math.cos(a)*.062,y+math.sin(a)*.062,h),(.05,.030,.010),(0,-.3,a),m,10)
                blade((x,y,h*.3),(R.uniform(-1,1),R.uniform(-1,1),.6),.22,.03,MT['leafG'])
        return f
    def mush(m):
        def f():
            for i in range(6):x,y,h=R.uniform(-.2,.2),R.uniform(-.2,.2),R.uniform(.14,.42);tube([(x,y,0),(x+.02,y,h*.6),(x,y,h)],[.032,.022,.022],8,MT['bone']);ball((x,y,h),(h*.36,h*.36,h*.22),mat=m,seg=18)
        return f
    def bush(m):
        def f():
            tube([(0,0,0),(0,0,.5)],.03,6,MT['wood'])
            for i in range(150):d=V((R.gauss(0,1),R.gauss(0,1),abs(R.gauss(0,1)))).normalized();blade(d*R.uniform(.2,.42)+V((0,0,.22)),d+V((0,0,.2)),.16,.045,m)
        return f
    def tree(m):
        def f():
            tube([(0,0,-.1),(.05,0,.7),(-.04,.03,1.5),(.03,0,2.2)],[.11,.08,.055,.02],8,MT['wood'])
            for i in range(9):
                a=i*2.4;z=.9+i*.15;e=V((math.cos(a)*(.95-i*.07),math.sin(a)*(.95-i*.07),z+.35));tube([(0,0,z),e*.5+V((0,0,z*.5+.02)),e],[.035,.022,.008],6,MT['wood'])
                for k in range(34):d=V((R.gauss(0,1),R.gauss(0,1),R.gauss(.2,1))).normalized();blade(e+d*R.uniform(.05,.36),d,.17,.05,m)
        return f
    def kelp():
        for i in range(7):
            x,y=R.uniform(-.2,.2),R.uniform(-.2,.2);h=R.uniform(.9,1.9);q=R.uniform(0,6);r=[];a=R.uniform(0,3)
            for k in range(10):u=k/9;c=V((x+math.sin(q+u*5)*.13,y+math.cos(q+u*4)*.13,h*u));s=V((math.cos(a+u),math.sin(a+u),0))*.065*(1-u*.8);r.append([c-s,c,c+s])
            mem(r,MT['kelp'],.005)
            ball((x+math.sin(q+2)*.13,y+math.cos(q+1.6)*.13,h*.4),.035,mat=MT['bloom'],seg=10)
    def coral():
        for i in range(8):a=i*.785;d=V((math.cos(a)*.6,math.sin(a)*.6,1));tube([(0,0,0),d*.25,d*.42+V((.05,0,.08))],[.06,.045,.025],8,MT['coral']);tube([d*.25,d*.3+V((.1,-.1,.1))],[.035,.02],8,MT['coral'])
    for n,f in dict(fern=fern,grass=grass,fp=flower(MT['petP']),fy=flower(MT['petY']),fw=flower(MT['petW']),mush=mush(MT['cap']),glowm=mush(MT['bloom']),bush=bush(MT['leafG']),bushR=bush(MT['leafR']),tree=tree(MT['leafG']),treeR=tree(MT['leafR']),kelp=kelp,coral=coral).items():PL[n]=grab(f)
def put(n,p,s=1.,rz=None,tilt=(0,0)):
    o=link(bpy.data.objects.new(n,PL[n]));o.location=p;o.scale=(s,s,s);o.rotation_euler=(tilt[0],tilt[1],R.uniform(0,6.28) if rz is None else rz);return o
def grow(o,mix,n,s=.3,nz=.55,zmin=-9,zmax=99):
    """plants on the upward faces of a mesh, spread by area"""
    bpy.context.view_layer.update();mw=o.matrix_world;me=o.data;P=[p for p in me.polygons if (mw.to_3x3()@p.normal).normalized().z>nz and zmin<(mw@p.center).z<zmax]
    if not P:return
    W=[p.area for p in P];K=list(mix);wt=[mix[k] for k in K]
    for p in R.choices(P,W,k=n):
        k=R.choices(K,wt)[0];a=[mw@me.vertices[i].co for i in p.vertices];c=a[0]
        u,v=sorted((R.random(),R.random()));c=a[0]*u+a[1]*(v-u)+a[2]*(1-v);put(k,c-V((0,0,.02*s)),s*R.uniform(.6,1.35)*(.8 if k=='tree' or k=='treeR' else 1))
def vine(p,l,m=None,leaf=True,sway=.12):
    p=V(p);a=[];q=R.uniform(0,6)
    for i in range(6):a.append(p+V((math.sin(q+i)*sway*i/5,math.cos(q+i*1.3)*sway*i/5,-l*i/5)))
    tube(a,[.022,.02,.017,.014,.01,.005],6,m or MT['root']);globals()['VE']=a[-1]
    if leaf:
        for i in range(int(l*16)):u=R.random()*4.99;k=int(u);c=a[k].lerp(a[k+1],u-k);blade(c,(R.uniform(-1,1),R.uniform(-1,1),-.1),.13,.045,MT['leafG'])
def rocks(c,r,n,s,m='moss_stone'):
    L=[]
    for i in range(n):a=R.uniform(0,6.28);d=r*math.sqrt(R.random());L.append(ball((c[0]+math.cos(a)*d,c[1]+math.sin(a)*d,c[2]),(s*R.uniform(.5,1.3),s*R.uniform(.5,1.3),s*R.uniform(.4,1.)),(R.uniform(-.4,.4),R.uniform(-.4,.4),R.uniform(0,3)),seg=16))
    return fuse(L,max(.03,s*.10),2,MT[m],s*.22,1.1/s)
def ground(r,m='earth',h=.25,seg=40,z=0):
    o=fuse([cyl((0,0,z-h/2),r,h,seg=seg,bev=0),ball((0,0,z-h*.55),(r*1.02,r*1.02,h*.95))],r/28,4,MT[m],h*.35,1.6/r*2);return o
WILD=dict(fern=3,grass=4,fp=1.2,fy=1.2,fw=1,mush=.7,bush=1,bushR=.4);DARK=dict(fern=2,glowm=2.2,mush=1,grass=1);SEA=dict(kelp=3,coral=2,glowm=.8)
def block(x,y,z,sx,sy,sz,m='moss_stone',j=.02):return box((x,y,z),(sx,sy,sz),(R.uniform(-j,j),R.uniform(-j,j),R.uniform(-j,j)),MT[m],.05)
def rootrun(P,r,m='root',side=5):
    L=[tube(P,[r*(1-.75*i/(len(P)-1)) for i in range(len(P))],10)];P=[V(p) for p in P]
    for i in range(side):k=R.randint(0,len(P)-2);c=P[k].lerp(P[k+1],R.random());d=V((R.uniform(-1,1),R.uniform(-1,.4),R.uniform(-1,.2)));L.append(tube([c,c+d*r*2.2,c+d*r*3.6+V((0,0,-r*1.4)),c+d*r*4.6+V((0,0,-r*2.6))],[r*.38,r*.27,r*.16,r*.03],8))
    return fuse(L,max(.02,r*.13),3,MT[m],r*.16,1.5/r)
def norm(o,size):
    me=o.data;lo=V([min(v.co[i] for v in me.vertices) for i in range(3)]);hi=V([max(v.co[i] for v in me.vertices) for i in range(3)]);k=size/max(hi-lo);c=(lo+hi)/2
    for v in me.vertices:v.co=V(((v.co.x-c.x)*k,(v.co.y-c.y)*k,(v.co.z-lo.z)*k))
    return o
# ---------------------------------------------------------------- CRYPT
def crypt_gate():
    g=ground(3.2);L=[]
    for s in(-1,1):
        for i in range(6):block(s*1.25,0,.30+i*.5,.62-.02*i,.75,.48)
    for i in range(7):a=math.pi*(i+.5)/7;box((math.cos(a)*1.25,0,3.25+math.sin(a)*1.1),(.55,.75,.62),(0,-a+math.pi/2,0),MT['moss_rune'],.05)
    box((0,.25,1.9),(1.95,.16,3.8),mat=MT['stonev'],bev=.03);torus((0,.14,2.3),.55,.06,(1.57,0,0),MT['glow']);ball((0,.14,2.3),(.20,.05,.20),mat=MT['glow'],seg=24)
    for s in(-1,1):rootrun([(s*.2,.35,4.75),(s*1.3,-.25,4.35),(s*1.95,-.45,2.9),(s*1.75,-.55,1.3),(s*2.3,-.95,.15)],.34);rootrun([(s*1.1,.2,4.6),(s*.75,-.50,3.7),(s*1.05,-.55,2.2),(s*.95,-.6,.9),(s*1.25,-1.1,.0)],.17,side=3)
    for i in range(9):vine((R.uniform(-.95,.95),-.28,R.uniform(3.9,4.3)),R.uniform(.5,1.6))
    grow(g,WILD,90,.38);put('treeR',(-.5,.5,4.7),.7);put('bush',(.7,.4,4.7),.8);put('fern',(1.3,.1,4.5),.6);rocks((1.9,-1.4,.05),.6,4,.25);rocks((-1.9,-1.5,.05),.6,4,.25)
def root_pillar():
    g=ground(1.7)
    for k in range(6):
        P=[];q=k*1.047;
        for i in range(9):u=i/8;a=q+u*3.6;r=.30+.75*abs(u-.5)**2*3.2;P.append((math.cos(a)*r,math.sin(a)*r,u*4.2-.05))
        fuse([tube(P,[.20,.17,.15,.13,.13,.14,.15,.18,.22],10)],.025,3,MT['root'],.03,4)
    for i in range(5):ball((math.cos(i*2.1)*.24,math.sin(i*2.1)*.24,.9+i*.55),(.12,.12,.16),mat=MT['ember'] if 0 else MT['glow'],seg=14)
    cyl((0,0,4.35),1.25,.3,mat=MT['moss_stone'],seg=9);grow(g,DARK,45,.42)
    for i in range(10):a=R.uniform(0,6.28);vine((math.cos(a)*1.05,math.sin(a)*1.05,4.2),R.uniform(.5,1.5),leaf=i%2==0)
def root_curtain():
    fuse([tube([(-2.,0,3.1),(-.8,-.1,3.3),(.6,.1,3.2),(2.,0,3.0)],[.30,.26,.28,.32]),tube([(-2.,.2,3.3),(0,.25,3.05),(2.,.1,3.3)],.2)],.04,3,MT['root'],.06,3)
    for i in range(34):
        x=R.uniform(-1.85,1.85);l=R.uniform(1.2,3.0) if abs(x)>.45 else R.uniform(.5,1.1);vine((x,R.uniform(-.15,.2),3.05),l,leaf=i%4==0,sway=.16)
        if i%3==0:ball(VE,.055,mat=MT['glow'],seg=12)
    for i in range(6):put('glowm',(R.uniform(-1.7,1.7),0,3.35),.5);put('fern',(R.uniform(-1.7,1.7),.1,3.35),.4)
def tomb():
    cyl((0,0,.07),1.9,.14,mat=MT['stonev'],seg=9);block(0,0,.5,1.25,2.5,.75,'stone',0);box((.10,.05,.97),(1.38,2.65,.18),(0,.04,.08),MT['stonev'],.05)
    sm=mat('sg',(.15,.15,.135),(.32,.31,.27),.85,.6,5,edge=(.48,.47,.41))
    fuse([tube([(.1,-1.0,1.16),(.1,-.3,1.22),(.1,.35,1.24),(.1,.62,1.20)],[.36,.30,.33,.22]),ball((.1,.86,1.30),(.24,.27,.22)),tube([(.1,.55,1.36),(.1,.95,1.50),(.1,1.17,1.26)],[.17,.19,.11]),*[tube([(.1+s*.33,.45,1.25),(.1+s*.44,.05,1.28),(.1+s*.12,-.12,1.52)],[.13,.11,.09]) for s in(-1,1)]],.022,2,sm,.02,4)
    for s in(-1,1):torus((.1+s*.085,.86,1.50),.060,.018,(0,0,0),sm,20);ball((.1+s*.085,.86,1.48),(.05,.05,.03),mat=MT['chitin2'],seg=14)
    cyl((.1,-.14,1.60),.13,.04,mat=MT['brass'],seg=6);cyl((.1,-.14,1.73),.08,.22,mat=MT['glow'],seg=10);cyl((.1,-.14,1.87),.15,.06,mat=MT['brass'],r2=.04,seg=6)
    for s in(-1,1):
        for y in(-1.45,1.45):
            for k in range(3):cyl((s*.95+.07*k,y+.1*(k%2),.14+.12+.06*k),.055,.24+.12*k,mat=MT['bone'],seg=10);spike((s*.95+.07*k,y+.1*(k%2),.26+.12*k+.06),(0,0,1),.12,.03,mat=MT['ember'])
    for x,y in((-.9,-.6),(.95,.3),(-1.,.8),(1.1,-1.),(-.3,-1.6),(.4,-1.65),(-1.3,.1),(1.35,.9)):put(R.choice(['glowm','fern','fw','fp','mush']),(x,y,.14),.5)
    for i in range(5):rootrun([(-1.7+.2*i,1.6,.1),(-1.1,1.+.1*i,.25),(-.72,.2-.3*i,.5),(-.45,-.1-.2*i,1.08)],.07,side=2)
def egg_nest():
    g=ground(1.5)
    for i in range(13):
        a=i*2.4;r=.22*math.sqrt(i);z=.30-.02*i;ball((math.cos(a)*r,math.sin(a)*r,z+.22),(.22,.22,.32),(R.uniform(-.3,.3),R.uniform(-.3,.3),0),MT['pale'],24)
    wm=mat('webm',(.7,.75,.74),(.85,.88,.86),.5,.1,9)
    T=[V((math.cos(i*1.047)*1.38,math.sin(i*1.047)*1.38,z)) for i in range(6) for z in(.35,.7,1.05,1.4)]
    for i in range(40):a,b=R.sample(T,2);m=(a+b)/2;m.z=max(.62,min(a.z,b.z)*.75);tube([a,m,b],.006,4,wm)
    for i in range(6):
        for q in(.25,.5,.75,1.,1.25):a,b=V((math.cos(i*1.047)*1.42,math.sin(i*1.047)*1.42,q+.1)),V((math.cos(i*1.047+1.047)*1.42,math.sin(i*1.047+1.047)*1.42,q+.1));tube([a,(a+b)/2*.93-V((0,0,.14)),b],.006,4,wm)
    for i in range(6):a=i*1.047;rootrun([(math.cos(a)*1.45,math.sin(a)*1.45,-.1),(math.cos(a)*1.55,math.sin(a)*1.55,.8),(math.cos(a)*1.25,math.sin(a)*1.25,1.7)],.13,side=2)
    grow(g,DARK,16,.35)
def memory_wall():
    for r in range(4):
        for c in range(6):block(-2.5+c+(.25 if r%2 else -.25),0,.35+r*.72,.98,.45,.70)
    for i in range(5):
        x=-2.1+i*1.05;z=1.65+.22*math.cos((i-2)*.9);cyl((x,-.28,z),.47,.14,(1.57,0,0),MT['stone'],seg=32);torus((x,-.36,z),.40,.035,(1.57,0,0),MT['glow'] if i==0 else MT['stone'],32)
        m=MT['glow'] if i==0 else MT['bone'];y=-.37
        if i==0:ball((x,y,z-.06),(.10,.03,.19),(0,.2,0),m,16);[ball((x-.10+.055*k,y,z+.17-.015*k),.032,mat=m,seg=10) for k in range(5)]
        if i==1:tube([(x-.16,y,z-.24),(x+.08,y,z+.10),(x+.05,y,z+.22)],.045,8,m);tube([(x+.05,y,z+.18),(x-.16,y,z+.02)],.045,8,m)
        if i==2:ball((x,y,z-.10),(.13,.03,.13),mat=m,seg=16);[tube([(x-.10+.05*k,y,z-.04),(x-.16+.08*k,y,z+.24-.04*abs(k-2))],.024,8,m) for k in range(5)]
        if i==3:ball((x,y,z),(.20,.03,.26),mat=m,seg=20);[ball((x+s*.08,y-.02,z+.05),(.05,.02,.018),mat=MT['stone'],seg=10) for s in(-1,1)];tube([(x-.07,y-.02,z-.13),(x+.07,y-.02,z-.13)],.014,6,MT['stone'])
        if i==4:ball((x-.05,y,z-.05),(.10,.03,.17),mat=m,seg=16);ball((x-.05,y,z+.15),.07,mat=m,seg=14);tube([(x+.02,y,z+.05),(x+.19,y,z+.10)],.018,6,m);ball((x+.20,y,z+.02),.05,mat=m,seg=12)
    for i in range(3):rootrun([(-3.1+i*.3,-.1,3.4),(-2.9,-.42,2.5-.2*i),(-2.6+.4*i,-.42,1.-.1*i),(-2.2+.7*i,-.75,.0)],.13,side=4)
    for i in range(8):vine((R.uniform(.5,2.7),-.27,3.05),R.uniform(.4,1.3))
    for i in range(14):put(R.choice(['fern','glowm','fw','grass','mush']),(R.uniform(-2.8,2.8),R.uniform(-.8,-.35),0),.45)
    for x in(-2.,-.6,.8,2.1):put(R.choice(['fern','bush','fp']),(x,0,2.9),.55)
# ---------------------------------------------------------------- TEMPLE
def temple_gate():
    g=ground(3.4,'sand');cyl((0,.1,.15),2.7,.3,mat=MT['moss_stone'],seg=12);cyl((0,.1,.40),2.3,.25,mat=MT['moss_stone'],seg=12)
    for s in(-1,1):
        for x in(1.05,1.75):
            cyl((s*x,0,.66),.33,.24,mat=MT['stone'],seg=12);cyl((s*x,0,2.0),.24,2.6,mat=MT['stonev'] if x<1.5 else MT['moss_stone'],r2=.20,seg=12);cyl((s*x,0,3.36),.34,.18,mat=MT['stone'],seg=12)
    block(0,0,3.62,4.5,.75,.36,'moss_rune',0)
    for i in range(9):a=(i/8-.5)*2.2;tube([(math.sin(a)*.25,-.1,3.8),(math.sin(a)*1.,-.16,3.8+math.cos(a)*.75),(math.sin(a)*1.35,-.1,3.8+math.cos(a)*1.25)],[.12,.17,.05],10,MT['moss_stone'])
    ball((0,-.35,4.05),.26,mat=MT['glow'],seg=28)
    for s in(-1,1):vine((s*.6,-.3,3.5),1.3,MT['kelp']);vine((s*1.4,-.35,3.5),1.7,MT['kelp']);vine((s*2.0,-.3,3.5),1.1,MT['kelp'])
    grow(g,dict(kelp=3,coral=2,grass=2,glowm=1),70,.55);[put('kelp',(x,-.25,.5),.9) for x in(-2.2,-1.4,1.4,2.2)];put('fern',(1.4,0,3.8),.7);put('fern',(-1.5,0,3.8),.7);rocks((2.5,-1.3,.0),.5,4,.28);rocks((-2.4,-1.6,.0),.5,4,.28)
def tide_bell():
    g=ground(1.9,'sand')
    for s in(-1,1):
        tube([(s*1.35,0,0),(s*1.45,0,1.3),(s*1.1,0,2.5),(s*.2,0,3.0)],[.22,.19,.17,.14],12,MT['moss_stone'])
    prof=[(.16,2.55),(.42,2.50),(.56,2.25),(.60,1.85),(.68,1.45),(.90,1.10),(.92,1.02),(.78,1.05)];vs=[];fs=[];n=40
    for r,z in prof:
        for i in range(n):a=i/n*6.2832;vs.append((math.cos(a)*r,math.sin(a)*r,z))
    for j in range(len(prof)-1):
        for i in range(n):fs.append((j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n))
    me=bpy.data.meshes.new('bell');me.from_pydata(vs,[],fs);o=link(bpy.data.objects.new('bell',me));me.materials.append(MT['brass']);o.modifiers.new('s','SUBSURF').render_levels=2;q=o.modifiers.new('t','SOLIDIFY');q.thickness=.05
    for z,r in((1.32,.77),(2.12,.60)):torus((0,0,z),r,.028,mat=MT['glow'])
    for i in range(10):a=i*.628;ball((math.cos(a)*.65,math.sin(a)*.65,1.7),(.05,.05,.09),mat=MT['glow'],seg=12)
    tube([(0,0,1.9),(0,0,.95)],.04,8,MT['iron']);ball((0,0,.85),.15,mat=MT['iron']);torus((0,0,2.72),.16,.05,(1.57,0,0),MT['iron'])
    for i in range(7):a=R.uniform(0,6.28);vine((math.cos(a)*.45,math.sin(a)*.45,2.5),R.uniform(.5,1.1),MT['kelp'])
    for s in(-1,1):vine((s*.9,-.1,2.7),1.1,MT['kelp']);put('coral',(s*1.1,0,2.55),.5)
    grow(g,SEA,32,.5)
def drowned_king():
    g=ground(1.9,'sand');block(0,.55,1.3,1.7,.45,2.6,'moss_rune',0);block(0,0,.45,1.6,1.3,.9,'moss_stone',0)
    fuse([tube([(0,.2,.9),(0,.22,1.5),(0,.15,1.95)],[.36,.44,.24]),ball((0,.02,2.35),(.30,.32,.38)),*[tube([(s*.42,.2,1.75),(s*.72,-.05,1.35),(s*.68,-.50,1.10)],[.17,.14,.13]) for s in(-1,1)],*[tube([(s*.22,.1,1.0),(s*.28,-.62,.98),(s*.28,-.72,.15)],[.22,.19,.16]) for s in(-1,1)],*[ball((s*.28,-.85,.10),(.16,.28,.10)) for s in(-1,1)],*[ball((s*.68,-.60,1.10),(.13,.18,.09)) for s in(-1,1)]],.03,3,MT['moss_stone'],.03,3.5)
    for s in(-1,1):ball((s*.11,-.27,2.40),(.06,.035,.03),mat=MT['glow'],seg=14)
    for i in range(7):a=(i/6-.5)*2.4;spike((math.sin(a)*.28,.03-math.cos(a)*.16,2.62),(math.sin(a)*.5,0,1),.42-.1*abs(a),.05,mat=MT['brass'])
    ball((0,-.55,1.42),.24,mat=MT['glow'],seg=28);tube([(-.66,-.66,1.12),(-.2,-.72,1.20),(0,-.60,1.22)],.06,8,MT['moss_stone']);tube([(.66,-.66,1.12),(.2,-.72,1.20),(0,-.60,1.22)],.06,8,MT['moss_stone'])
    for i in range(12):vine((R.uniform(-.28,.28),-.25,2.12),R.uniform(.4,.9),MT['kelp'])
    for s in(-1,1):vine((s*.8,.3,2.6),1.6,MT['kelp']);put('coral',(s*.6,.5,2.6),.55);put('kelp',(s*.75,-.4,.85),.4)
    grow(g,SEA,42,.5)
def pearl_altar():
    g=ground(1.9,'sand')
    for i in range(3):cyl((0,0,.12+.2*i),1.3-.28*i,.22,mat=MT['moss_rune'] if i==1 else MT['moss_stone'],seg=8)
    for up in(0,1):
        L=[]
        for i in range(13):
            a=(i/12-.5)*2.7;d=V((math.sin(a),-math.cos(a)*(.9 if not up else .15),(.28 if not up else 1.05*math.cos(a)+.15)));tube([(0,.35,.72),V((0,.35,.72))+d*.45+V((0,0,.02)),V((0,.35,.72))+d*.95],[.06,.115,.10],10,MT['pale'] if i%2 else MT['petW'])
    ball((0,-.05,1.08),.27,mat=MT['glow'],seg=32)
    for i in range(8):a=i*.785;tube([(math.cos(a)*1.5,math.sin(a)*1.5,0),(math.cos(a)*1.55,math.sin(a)*1.55,.6),(math.cos(a+.2)*1.35,math.sin(a+.2)*1.35,.95)],[.08,.06,.02],8,MT['coral'])
    grow(g,SEA,40,.45)
# ---------------------------------------------------------------- BIG PLACES
def sea(s):bpy.ops.mesh.primitive_plane_add(size=s,location=(0,0,0));bpy.context.object.data.materials.append(MT['water'])
def foot_island():
    F=norm([o for o in imp('footkit.glb',lambda o:o.name=='foot_foot')][0],8);mossy(MT['footkit']);F.location=(0,0,-.5)
    bpy.context.view_layer.update();bb=[V(c) for c in F.bound_box];sea(10.2)
    b=fuse([ball((R.uniform(-4,4),R.uniform(-4,4),-.25),(R.uniform(.7,1.5),R.uniform(.7,1.5),R.uniform(.3,.6))) for i in range(24)],.10,3,MT['sand'],.12,1.2)
    grow(b,dict(grass=4,bush=1,coral=1,fy=1),110,.34,.5,.03);grow(F,dict(fern=3,grass=5,fp=1.5,fy=1.5,fw=1,bush=2,bushR=1,mush=.5),330,.34,.5,.3);grow(F,dict(tree=3,treeR=1.5),17,.62,.72,1.2)
    bpy.context.view_layer.update();hi=max(c.z for c in bb)
    for i in range(7):a=i*.9;torus((3.1+math.cos(a)*.3*i*.3,-3.6+i*.33,.14),.26,.075,(1.57*(i%2),.3,.6),MT['iron'],20)
    for x,y in((-2.6,-3.9),(-1.6,-4.3)):rocks((x,y,.05),.4,4,.25)
    fuse([tube([(-3.9,-3.6,.10),(-3.5,-4.2,.07),(-3.1,-4.75,.10)],[.10,.20,.10])],.02,2,MT['wood'])
def wreck():
    G=norm(imp('galleonkit.glb')[0],9);import bmesh
    sea(9.6);ax=0 if (max(v.co.x for v in G.data.vertices)-min(v.co.x for v in G.data.vertices))>(max(v.co.y for v in G.data.vertices)-min(v.co.y for v in G.data.vertices)) else 1;n=[0,0,0];n[ax]=1
    wd=mossy(MT['galleonkit'])
    for k in(0,1):
        o=G if k else link(bpy.data.objects.new('h',G.data.copy()));bm=bmesh.new();bm.from_mesh(G.data if k else o.data)
        for v in bm.verts:
            pass
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=n,clear_outer=bool(k),clear_inner=not k);bm.to_mesh(o.data);bm.free();setm(o,wd)
        s=-1 if k else 1;L=[0,0,0];L[ax]=s*.95;L[2]=-.75 if k else -.35;o.location=L;o.rotation_euler=((.16,-.20*s,.10*s) if ax==0 else (.20*s,.16,.10*s));grow(o,dict(grass=3,fern=2,kelp=1,fy=1,mush=1,bush=1),60,.3,.6,.1)
    for i in range(9):
        p=[0,0,0];p[ax]=R.uniform(-.7,.7);p[1-ax]=R.uniform(-.9,.9);d=[0,0,.5];d[ax]=R.choice((-1,1));tube([(p[0],p[1],-.2),(p[0]+d[0]*.3,p[1]+d[1]*.3,.5),(p[0]+d[0]*.35,p[1]+d[1]*.35,1.1)],[.05,.045,.03],6,MT['wood'])
    r=rocks((0,0,-.1),2.9,24,.62);grow(r,dict(grass=3,fern=2,fy=1,fp=1,coral=1,bush=1),110,.32,.5,.05);put('tree',(.3,.5,.45),.8);put('tree',(-2.3,1.2,.2),.6)
    for i in range(5):a=R.uniform(0,6.28);q=(math.cos(a)*3.6,math.sin(a)*3.,.05);box(q,(.28,.28,.28),(.3,.2,a),MT['wood'],.02);cyl((q[0]+.5,q[1],.05),.13,.34,(1.3,0,a),MT['wood'],seg=12)
    for x in(-.9,.9):p=[0,-.9,1.0];p[ax]=x*1.4;ball(p,.09,mat=MT['ember'],seg=14)
def star_ship():
    S=norm(imp('spaceship.glb')[0],6);mossy(MT['spaceship']);S.rotation_euler=(.10,.22,.3);S.location=(0,0,-.35);g=ground(4.4,'earth',.5)
    bpy.context.view_layer.update();b=[S.matrix_world@V(c) for c in S.bound_box];top=max(c.z for c in b)
    for i in range(10):
        a=i*.628+R.uniform(-.2,.2);h=R.uniform(.8,1.7);rootrun([(math.cos(a)*3.9,math.sin(a)*3.9,-.1),(math.cos(a)*3.2,math.sin(a)*3.2,.35),(math.cos(a)*2.7,math.sin(a)*2.7,h*.7),(math.cos(a)*1.9,math.sin(a)*1.9,h*1.05)],.16,side=3)
    grow(g,WILD,210,.42);grow(S,dict(fern=3,grass=3,fw=1,glowm=1,bush=1,fp=1),120,.34,.55,.4);put('treeR',(2.9,2.2,0),1.5);put('tree',(-3.1,1.7,0),1.7);put('tree',(-2.3,2.9,0),1.3)
    for i in range(9):a=i*.698;c=V((math.cos(a)*4.,math.sin(a)*4.,.2));spike(c,(math.cos(a)*.3,math.sin(a)*.3,1),R.uniform(.5,1.),.13,mat=MT['bloom'])
def dream_engine():
    cyl((0,0,.12),1.5,.24,mat=MT['hull'],seg=6);cyl((0,0,.34),1.15,.22,mat=MT['hull'],seg=6)
    for i in range(6):a=i*1.047;tube([(math.cos(a)*1.0,math.sin(a)*1.0,.4),(math.cos(a)*1.35,math.sin(a)*1.35,1.4),(math.cos(a)*.95,math.sin(a)*.95,2.5),(math.cos(a)*.3,math.sin(a)*.3,2.9)],[.12,.10,.085,.05],10,MT['hull'])
    ball((0,0,1.6),.52,mat=MT['glow'],seg=40);torus((0,0,1.6),.82,.035,(.5,.2,0),MT['brass']);torus((0,0,1.6),.98,.025,(-.6,.5,0),MT['brass']);ball((0,0,2.95),(.34,.34,.16),mat=MT['hull'])
    for i in range(6):a=i*1.047+.5;tube([(math.cos(a)*.9,math.sin(a)*.9,.45),(math.cos(a)*1.3,math.sin(a)*1.3,.3),(math.cos(a)*1.9,math.sin(a)*1.9,.03)],[.06,.06,.04],8,MT['root']);put(['fern','glowm','fw'][i%3],(math.cos(a)*1.4,math.sin(a)*1.4,.1),.5)
    for i in range(5):vine((math.cos(i*1.3)*.3,math.sin(i*1.3)*.3,2.85),.9)
def dream_jar():
    gl=bpy.data.materials.new('gl');gl.use_nodes=True;p=gl.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.75,.95,.95,1);p.inputs['Alpha'].default_value=.22;p.inputs['Roughness'].default_value=.05
    for x,y,s,w in((0,0,1,0),(.95,.25,.72,1),(-.85,.35,.62,2)):
        cyl((x,y,.07*s),.44*s,.14*s,mat=MT['hull'],seg=8);cyl((x,y,.75*s),.34*s,1.2*s,mat=gl,seg=32);cyl((x,y,1.40*s),.38*s,.12*s,mat=MT['hull'],seg=8);torus((x,y,1.55*s),.14*s,.03*s,(1.57,0,0),MT['brass'])
        for i in range(8):ball((x+R.uniform(-.2,.2)*s,y+R.uniform(-.2,.2)*s,(.3+R.random()*.9)*s),R.uniform(.02,.045)*s,mat=MT['glow'],seg=10)
        if w==0:put('treeR',(x,y,.15),.42);put('grass',(x,y,.14),.25)
        elif w==1:tube([(x-.1,y,.25),(x+.1,y,.45),(x-.08,y,.65),(x+.05,y,.82)],[.02,.05,.045,.01],8,MT['ember'])
        else:put('fp',(x,y,.1),.55)
    for i in range(9):a=R.uniform(0,6.28);put(R.choice(['glowm','fern','grass','mush']),(math.cos(a)*1.2,math.sin(a)*.8,0),.3)
def knee_climb():
    fuse([ball((0,0,1.2),(1.9,1.6,2.3)),ball((.2,-.5,2.5),(1.35,1.2,1.15)),tube([(-.4,.6,2.6),(-1.6,1.7,1.4),(-2.6,2.6,0)],[1.2,1.1,1.1])],.07,3,MT['moss_rune'],.14,1.2);K=bpy.data.objects[-1] if 0 else [o for o in bpy.data.objects if o.name.startswith('m') or o.name.startswith('f')][-1]
    g=ground(3.9);grow(g,WILD,130,.4)
    for i in range(15):a=-2.5+i*.17;z=.15+i*.21;r=2.0-.030*i*i*.3;box((math.cos(a)*r,math.sin(a)*r-.1,z),(.62,.42,.13),(0,0,a),MT['moss_stone'],.04)
    grow(K,dict(fern=3,grass=4,fp=1,fy=1,fw=1,bush=2,bushR=1),150,.36,.45,.3);put('treeR',(.3,-.2,3.5),1.);put('tree',(-.9,.9,3.2),.9);put('tree',(-2.3,2.2,1.5),.9)
    for i in range(10):a=R.uniform(-2.6,-.4);vine((math.cos(a)*1.35+.2,math.sin(a)*1.2-.45,2.5),R.uniform(.6,1.5))
# ---------------------------------------------------------------- COZY + LINKS
def refuge():
    g=ground(3.2);
    for s in(-1,1):tube([(s*1.5,1.2,0),(s*1.35,1.1,1.1),(0,1.,2.3)],[.13,.11,.09],8,MT['root']);tube([(s*1.5,-.7,0),(s*1.35,-.7,1.1),(0,-.7,2.3)],[.13,.11,.09],8,MT['root'])
    tube([(0,-.9,2.3),(0,1.3,2.25)],.09,8,MT['root']);rows=[[V((s*(1.62*(1-u)),y,2.38*u**.8+.10)) for u in(0,.35,.7,1)] for y in(-.8,0,.7,1.3) for s in(1,)]
    for s in(1,-1):mem([[V((s*1.62*(1-u),y,2.42*(1-(1-u)**1.5)+.12)) for u in(0,.3,.65,1)] for y in(-.8,-.1,.6,1.3)],MT['cloth'],.03)
    for i in range(9):a=i*.698;ball((math.cos(a)*.42,-1.9+math.sin(a)*.42,.06),(.13,.13,.10),mat=MT['stone'],seg=12)
    for i in range(5):a=i*1.256;tube([(math.cos(a)*.32,-1.9+math.sin(a)*.32,.03),(0,-1.9,.34)],.05,8,MT['wood']);spike((math.cos(a)*.08,-1.9+math.sin(a)*.08,.15),(0,0,1),.45+.05*i,.09,mat=MT['ember'])
    tube([(-1.5,-1.5,.16),(-1.1,-2.5,.16)],.16,10,MT['wood']);box((.1,.2,.14),(.8,1.6,.16),mat=MT['red'],bev=.06);tube([(1.7,-1.5,0),(1.72,-1.5,1.6),(1.4,-1.6,1.75)],[.06,.05,.04],8,MT['wood']);cyl((1.4,-1.62,1.48),.10,.24,mat=MT['ember'],seg=8);cyl((1.4,-1.62,1.63),.14,.05,mat=MT['brass'],seg=8)
    grow(g,dict(fern=3,grass=5,fy=2,fw=2,fp=1,mush=1,bush=1),120,.34);put('tree',(-2.3,1.6,0),1.3);put('treeR',(2.2,1.5,0),1.2)
def way_lamp():
    g=ground(1.2);block(0,0,.25,.75,.75,.5,'moss_stone',.02);tube([(0,0,.4),(.06,0,1.3),(-.04,0,2.1),(.22,-.12,2.65),(.6,-.3,2.6)],[.20,.15,.12,.09,.05],12,MT['moss_rune']);
    cyl((.6,-.3,2.14),.17,.05,mat=MT['brass'],seg=6);cyl((.6,-.3,2.30),.10,.28,mat=MT['ember'],seg=12);cyl((.6,-.3,2.47),.20,.07,mat=MT['brass'],r2=.05,seg=6)
    for i in range(6):a=i*1.047;tube([(.6+math.cos(a)*.14,-.3+math.sin(a)*.14,2.15),(.6+math.cos(a)*.14,-.3+math.sin(a)*.14,2.45)],.010,6,MT['brass'])
    grow(g,WILD,40,.36);[vine((.05,-.08,1.9-.3*i),.5) for i in range(3)]
def dream_garden():
    g=ground(2.4)
    for y in(-1.1,0,1.1):
        box((0,y,.14),(3.2,.62,.24),mat=MT['wood'],bev=.03);box((0,y,.20),(3.05,.48,.2),mat=MT['earth'],bev=.03)
        for i in range(6):x=-1.3+i*.52;k=['fern','fy','glowm','bush','fp','mush'][(i//2+int(y+1.1))%6];put(k,(x,y,.28),.42 if k!='bush' else .5)
    for x in(-1.9,1.9):tube([(x,-1.5,0),(x,-1.5,1.3)],.06,8,MT['wood']);ball((x,-1.5,1.4),.13,mat=MT['bloom'],seg=16)
    put('treeR',(1.9,1.5,0),1.2);grow(g,dict(grass=6,fw=1),40,.3)
def nature_set():
    x=-3.6
    for i,k in enumerate(['fern','grass','fp','fy','fw','mush','glowm']):put(k,(-3.+i*1.,-1.2,0),.9)
    for i,k in enumerate(['bush','bushR','tree','treeR','kelp','coral']):put(k,(-2.9+i*1.15,.8,0),1.0)
    vine((3.4,-1.2,1.7),1.6)
    cyl((0,0,-.06),4.1,.1,mat=MT['earth'],seg=48)
A=dict(crypt_gate=(18,8),root_pillar=(20,10),root_curtain=(14,2),tomb=(36,32),egg_nest=(25,38),memory_wall=(14,10),temple_gate=(18,9),tide_bell=(20,8),drowned_king=(24,10),pearl_altar=(20,28),foot_island=(32,20),wreck=(48,16),star_ship=(25,20),dream_engine=(20,14),dream_jar=(14,12),knee_climb=(10,16),refuge=(28,18),way_lamp=(20,8),dream_garden=(28,30),nature_set=(8,18))
if __name__=='__main__':
    for n in(sys.argv[1:] or A):
        try:reset();mats();leafm();plants();globals()[n]();render(n,*A[n])
        except Exception as e:
            import traceback;print('FAIL',n,traceback.format_exc().splitlines()[-3:])
