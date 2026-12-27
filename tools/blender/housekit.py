"""The treehouse, new (Dec 27): an old leaning tree with real branches, the oak's own leaf clumps, a crooked shingled cabin, braces, rope rail, ladder, lanterns, pulley.
python3 tools/blender/housekit.py [prev]   prev: only a quick picture (/tmp/house_*.png), nothing is written"""
import sys,os,math,random,numpy as np,bpy,bmesh
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import packglb as pg
from mathutils import Vector as V3,noise,Matrix
PREV='prev' in sys.argv;R=random.Random(11);u=lambda a,b:R.uniform(a,b)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.use_denoising=False
DK=2.9   # top of the deck
P=[];F=[];C=[];G=[];S=[]   # points (game axes), faces, colour per face, grain per corner, material (0 wood and stuff, 1 glowing glass)
WOOD=(.300,.185,.100);WARM=(.400,.235,.115);DARK=(.150,.095,.058);GREY=(.330,.270,.200);SHIN=[(.255,.120,.070),(.300,.150,.080),(.215,.110,.075),(.270,.170,.100),(.190,.120,.085)];ROPE=(.55,.42,.24);IRON=(.085,.085,.09);BARK=(.190,.118,.075)
def crook(p):   # the cabin leans and sags a little
    x,y,z=p;h=max(0,y-DK);return (x+.075*h-.02*h*math.sin(z*1.7),y-.05*max(0,h-1.7)*(1-abs(z+.5)/1.6)*1.4,z+.03*h)
def quad(ps,col,g,m=0):
    o=len(P);P.extend(ps);F.append(tuple(range(o,o+len(ps))));C.append(col);G.append(g);S.append(m)
def beam(a,b,w,h,col,up=(0,1,0),j=.012,cr=False,vary=.14,taper=1,caps=True,m=0):
    """a plank or post from a to b, w wide, h thick, each corner a touch off"""
    a,b=V3(a),V3(b);d=(b-a);L=d.length;d.normalize();U=V3(up)
    if abs(d.dot(U))>.95:U=V3((0,0,1))
    s=d.cross(U).normalized();U=s.cross(d).normalized();k=1+u(-vary,vary);c=tuple(min(1,q*k*(1+u(-.04,.04))) for q in col);o=u(0,50);q=[]
    for e,(t,f) in enumerate(((a,1),(b,taper))):
        for i,(x,y) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):q.append(tuple(t+s*(x*w/2*f+u(-j,j))+U*(y*h/2*f+u(-j,j))+d*u(-j,j)*2))
    if cr:q=[crook(p) for p in q]
    for f in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))+(((3,2,1,0),(4,5,6,7)) if caps else ()):quad([q[i] for i in f],c,[((L if i>3 else 0)+o,(i%4)*.37+o,o) for i in f],m)
def tube(pts,rad,col,n=7,g=1.,cr=False,rough=0,seed=0,caps=True,vary=.1):
    pts=[V3(p) for p in pts];k=1+u(-vary,vary);c=tuple(q*k for q in col);rings=[];L=0;o=u(0,50);ref=V3((.13,.2,.97)).normalized()
    for i,p in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized();s=d.cross(ref);s=(s if s.length>.1 else d.cross(V3((1,0,0)))).normalized();w=d.cross(s).normalized();L+=(p-pts[i-1]).length if i else 0;r=rad[i] if hasattr(rad,'__len__') else rad;rg=[]
        for a in range(n):
            t=a/n*math.tau;q=p+(s*math.cos(t)+w*math.sin(t))*r;q2=q
            if rough:q2=p+(q-p)*(1+rough*(noise.noise(V3((math.cos(t)*1.6+seed,math.sin(t)*1.6,L*.55)))*1.3+.35*(a%2)))
            q2=tuple(q2);rg.append((crook(q2) if cr else q2,(L*g+o,t*r*1.2+o,o)))
        rings.append(rg)
    for A,B in zip(rings,rings[1:]):
        for a in range(n):b=(a+1)%n;f=(A[a],A[b],B[b],B[a]);quad([x[0] for x in f],c,[x[1] for x in f])
    if caps:
        for A in(rings[0][::-1],rings[-1]):quad([x[0] for x in A],c,[x[1] for x in A])
def curve(ps,n):   # smooth line through the points
    ps=[V3(p) for p in ps];E=[ps[0]*2-ps[1]]+ps+[ps[-1]*2-ps[-2]];o=[]
    for i in range(1,len(E)-2):
        for k in range(n):
            t=k/n;a,b,c,d=E[i-1:i+3];o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[ps[-1]]
lin=lambda a,b,n:[a+(b-a)*i/(n-1) for i in range(n)]
# --- the tree
T=curve([(.45,-.25,-.55),(.62,.9,-.62),(1.2,2.2,-.95),(1.62,3.6,-1.2),(1.55,5.0,-1.32)],4);nT=len(T);tr=[1.02,.92,.84,.78,.74,.71,.69,.67,.66,.66,.65,.62,.60,.57,.52,.44,.34][:nT];tube(T,tr,BARK,13,rough=.17,seed=3)
for i in range(9):   # roots
    a=i/9*math.tau+u(-.2,.2);l=u(1.35,2.05);c,s=math.cos(a),math.sin(a);b=(.5,0,-.57);k=u(-.35,.35);tube(curve([(b[0]+c*.35,1.15,b[2]+s*.35),(b[0]+c*.85,.46,b[2]+s*.85),(b[0]+c*l*.8+k*s*.5,.13,b[2]+s*l*.8-k*c*.5),(b[0]+c*l+k*s,-.22,b[2]+s*l-k*c)],3),lin(.36,.09,10),BARK,7,rough=.16,seed=i*3)
top=(1.55,4.75,-1.32);TIP=[]
def limb(ps,r0,r1,s,n=9):tube(curve(ps,3),lin(r0,r1,(len(ps)-1)*3+1),BARK,n,rough=.14,seed=s)
top=(1.6,4.15,-1.27);limb([top,(1.45,5.0,-1.45),(.95,6.2,-1.75),(-.3,7.05,-1.75),(-1.7,7.35,-1.1)],.52,.15,20);limb([top,(1.72,5.05,-1.15),(1.95,6.2,-.9),(2.4,6.75,.2),(2.55,7.05,1.2)],.50,.13,21);limb([top,(1.6,5.1,-1.4),(1.5,6.4,-1.6),(1.2,7.8,-1.7),(1.0,8.7,-1.2)],.54,.14,22)
limb([(1.7,3.7,-1.25),(2.5,4.45,-1.7),(3.0,5.35,-1.95)],.30,.11,23,8);limb([(-.3,7.05,-1.75),(-.6,7.7,-.6),(-.5,7.95,.5)],.21,.09,24,7);limb([(1.05,6.15,-1.72),(.5,6.6,-2.4),(-.4,6.9,-2.9)],.24,.09,25,7);limb([(1.95,6.25,-.85),(1.3,7.2,-.1),(.9,7.6,.9)],.22,.09,26,7);limb([(-1.2,7.3,-1.35),(-2.1,7.3,-.2),(-2.3,7.25,.7)],.16,.07,27,6)
LEAF=[((-2.0,7.75,-1.35),2.6),((-2.35,7.55,.55),2.2),((-.55,8.45,.45),2.7),((1.0,8.15,1.05),2.4),((2.6,7.45,1.25),2.4),((2.75,7.55,-.55),2.4),((1.0,9.25,-1.15),3.0),((-.5,9.0,-1.7),2.5),((2.35,8.55,-1.5),2.3),((-.55,7.35,-2.95),2.3),((3.05,5.75,-2.0),1.9),((1.35,7.2,-2.75),2.4),((2.3,7.0,2.0),2.1),((-1.0,8.1,-.7),2.8),((1.7,8.5,.1),2.7),((3.2,6.5,.3),1.9),((.2,9.6,-.4),2.3)]
# --- the deck: beams, joists, planks, braces
D=(-2.75,2.7,-2.45,2.75)
for z in(-2.2,-.1,2.45):beam((D[0]-.12,DK-.27,z),(D[1]+.12,DK-.27,z),.17,.2,DARK)
for x in(-2.5,-.9,.7,2.45):beam((x,DK-.13,D[2]-.08),(x,DK-.13,D[3]+.08),.13,.13,WOOD)
x=D[0]
while x<D[1]:
    w=u(.24,.34);X=x+w/2;tz=T[8];z0,z1=D[2]+u(-.1,.1),D[3]+u(-.10,.12)
    if abs(X-1.42)<.62:beam((X,DK-.035,-.35+u(0,.1)),(X,DK-.035,z1),w-.03,.07,WARM,vary=.2);beam((X,DK-.035,z0),(X,DK-.035,-1.75),w-.03,.07,WARM,vary=.2)
    else:beam((X,DK-.035,z0),(X,DK-.035,z1),w-.03,.07,WARM,vary=.2)
    x+=w
for a,b in(((.62,1.0,-.45),(-2.35,DK-.36,2.35)),((.72,1.25,-.75),(-2.45,DK-.36,-.1)),((.95,1.35,-1.1),(-2.3,DK-.36,-2.15)),((.95,1.3,-.3),(2.3,DK-.36,2.4)),((1.2,1.6,-.85),(2.5,DK-.36,-.1)),((1.1,1.55,-1.3),(2.35,DK-.36,-2.15))):beam(a,b,.17,.17,GREY,j=.02)
beam((-2.45,-.25,2.45),(-2.5,DK-.33,2.42),.21,.21,GREY,j=.025);beam((-2.47,1.7,2.43),(-1.55,DK-.36,2.43),.11,.11,GREY)
# --- the cabin: planks, a door, round windows, a shingled roof that sags
X0,X1,Z0,Z1=-2.15,.62,-1.95,.72;EV,RG=DK+1.72,DK+2.95;cx=(X0+X1)/2;W=(X1-X0)/2
roofy=lambda x:RG-(RG-EV)*abs(x-cx)/W
def wall(p,q,holes,gable):   # upright planks from p to q, cut round the holes (centre along, y0, y1, half width)
    L=math.hypot(q[0]-p[0],q[1]-p[1]);t=0;dx,dz=(q[0]-p[0])/L,(q[1]-p[1])/L
    while t<L-.02:
        w=min(u(.19,.29),L-t);m=t+w/2;xx,zz=p[0]+dx*m,p[1]+dz*m;hi=roofy(xx)-.05 if gable else EV;cut=[(DK,hi)]
        for c,a,b,h in holes:
            if abs(m-c)<h+w*.3:
                n=[]
                for y0,y1 in cut:n+=[(y0,min(y1,a)),(max(y0,b),y1)]
                cut=[s for s in n if s[1]-s[0]>.06]
        for y0,y1 in cut:beam((xx,y0,zz),(xx,y1,zz),w-.012,.075,WOOD if R.random()<.7 else GREY,up=(-dz,0,dx),cr=True,vary=.22,j=.009)
        t+=w
wall((X0,Z1),(X1,Z1),[(.72,DK,DK+1.5,.36),(1.98,DK+.62,DK+1.36,.36),(W,DK+2.05,DK+2.5,.21)],True);wall((X1,Z0),(X0,Z0),[(1.4,DK+.62,DK+1.36,.36)],True)
wall((X0,Z0),(X0,Z1),[(1.36,DK+.62,DK+1.3,.40)],False);wall((X1,Z1),(X1,Z0),[],False)
for x,z in((X0,Z0),(X1,Z0),(X0,Z1),(X1,Z1)):beam((x,DK,z),(x,EV,z),.17,.17,DARK,cr=True)
def ring(c,r,w,ax,glow=True,n=10):   # round window: frame, glass, cross
    f=(lambda a,q,o=0:(c[0]+math.cos(a)*q,c[1]+math.sin(a)*q,c[2]+o)) if ax=='z' else (lambda a,q,o=0:(c[0]+o,c[1]+math.sin(a)*q,c[2]+math.cos(a)*q));s=1 if c[2 if ax=='z' else 0]>(-.6 if ax=='z' else -.8) else -1
    for i in range(n):a,b=i/n*math.tau,(i+1)/n*math.tau;beam(f(a,r),f(b,r),.13,w,WARM,up=(0,0,1) if ax=='z' else (1,0,0),cr=True,j=.004)
    g=[crook(f(i/n*math.tau,r,.01*s)) for i in range(n)];quad(g if s>0 else g[::-1],(1.,.72,.30),[(0,0,0)]*n,1)
    for k in(0,math.pi/2):beam(f(k,r,.03*s),f(k+math.pi,r,.03*s),.045,.05,DARK,up=(0,0,1) if ax=='z' else (1,0,0),cr=True,j=.002)
ring((X0+1.98,DK+.99,Z1+.03),.36,.12,'z');ring((cx,DK+2.28,Z1+.03),.20,.10,'z',n=8);ring((X1-1.4,DK+.99,Z0-.03),.36,.12,'z')
zc=Z0+1.36;q=[crook((X0-.01,y,z)) for y,z in((DK+.64,zc-.36),(DK+.64,zc+.36),(DK+1.28,zc+.36),(DK+1.28,zc-.36))];quad(q,(1.,.72,.30),[(0,0,0)]*4,1)
for a,b in(((DK+.62,zc-.42),(DK+.62,zc+.42)),((DK+1.30,zc-.42),(DK+1.30,zc+.42)),((DK+.6,zc-.38),(DK+1.32,zc-.38)),((DK+.6,zc+.38),(DK+1.32,zc+.38)),((DK+.96,zc-.36),(DK+.96,zc+.36)),((DK+.62,zc),(DK+1.30,zc))):beam((X0-.05,a[0],a[1]),(X0-.05,b[0],b[1]),.08,.07,WARM,cr=True,j=.004)
beam((X0-.12,DK+.52,zc-.45),(X0-.12,DK+.52,zc+.45),.2,.05,WARM,cr=True)
for i in range(5):zz=zc-.34+i*.17;tube([(X0-.15,DK+.54,zz),(X0-.17,DK+.72+u(-.03,.05),zz+u(-.04,.04))],[.05,.015],(.16,.26,.07),5,cr=True);tube([(X0-.17,DK+.68,zz),(X0-.18,DK+.79+u(-.02,.03),zz)],[.055,.045],R.choice([(.78,.30,.22),(.85,.62,.18),(.80,.74,.62)]),5,cr=True)
dx=X0+.72   # the door, ajar in the frame, round top
for i in range(4):x=dx-.27+i*.18;beam((x,DK+.03,Z1+.02),(x,DK+1.44,Z1+.02),.172,.06,(.105,.200,.165),up=(0,0,1),cr=True,vary=.16,j=.006)
for y in(.35,1.05):beam((dx-.33,DK+y,Z1+.065),(dx+.30,DK+y,Z1+.065),.06,.03,IRON,up=(0,0,1),cr=True,j=.002)
for s in(-1,1):beam((dx+s*.41,DK,Z1+.05),(dx+s*.40,DK+1.42,Z1+.05),.12,.12,WARM,cr=True)
beam((dx-.50,DK+1.50,Z1+.05),(dx+.50,DK+1.50,Z1+.05),.13,.13,WARM,cr=True);tube([(dx+.22,DK+.72,Z1+.05),(dx+.22,DK+.72,Z1+.13)],.035,(.62,.42,.14),6,cr=True)
OV=.42;zs=(Z0-OV,Z1+OV);SL=math.hypot(W+.38,(RG-EV)*(W+.38)/W);rows=8
for sd in(-1,1):   # shingles in courses, each laid over the one below
    dn=V3((sd*W,-(RG-EV),0)).normalized();nr=V3((sd*(RG-EV),W,0)).normalized()
    a0=V3((cx,RG,0));q=[a0-nr*.0+V3((0,0,zs[0]+.06)),a0+V3((0,0,zs[1]-.06)),a0+dn*(SL-.05)+V3((0,0,zs[1]-.06)),a0+dn*(SL-.05)+V3((0,0,zs[0]+.06))];quad([crook(tuple(p)) for p in q],DARK,[(p.z,p.x*3,0) for p in q])
    for r in range(rows):
        t1=(r+1)/rows*SL+u(-.01,.01);t0=max(0,t1-SL/rows*1.45);z=zs[0]-(.12 if r%2 else 0)
        while z<zs[1]:
            w=u(.24,.38);za,zb=max(z,zs[0]-.03),min(z+w-.015,zs[1]+.03);z+=w
            if zb-za<.05:continue
            zm=(za+zb)/2;k=u(-.035,.045);A=a0+dn*t0+nr*.045+V3((0,0,zm));B=a0+dn*(t1+k)+nr*(.105+u(-.01,.02))+V3((0,0,zm));beam(tuple(A),tuple(B),zb-za,.045,R.choice(SHIN),up=tuple(nr),cr=True,vary=.18,j=.010)
for i in range(9):z=zs[0]+(zs[1]-zs[0])*i/8.99;beam((cx,RG+.11,z-.03),(cx,RG+.13,z+.40 if i<8 else zs[1]+.04),.30,.06,SHIN[i%5],cr=True)
for z in(zs[0]+.03,zs[1]-.03):
    for sd in(-1,1):beam((cx,RG-.02,z),(cx+sd*(W+.40),RG-.02-(RG-EV)*(W+.40)/W,z),.07,.17,WARM,up=(0,1,0),cr=True)
tube([(X0+.62,EV+.25,-1.25),(X0+.60,RG+.10,-1.25),(X0+.66,RG+.48,-1.22)],.095,IRON,8,cr=True);tube([(X0+.66,RG+.52,-1.22),(X0+.66,RG+.56,-1.22),(X0+.67,RG+.72,-1.22)],[.17,.17,.02],IRON,8,cr=True);tube([(X0+.60,EV+.72,-1.25),(X0+.60,EV+.80,-1.25)],.14,(.16,.10,.07),8,cr=True)
# --- rope rail on crooked posts, a gap for the ladder
LX=1.55
def rail(pt):
    for i,(x,z) in enumerate(pt):beam((x,DK-.3,z),(x+u(-.03,.03),DK+.92+u(-.04,.05),z+u(-.03,.03)),.115,.115,GREY,j=.012);tube([(x,DK+.70,z),(x,DK+.78,z)],.095,ROPE,6)
    for a,b in zip(pt,pt[1:]):
        for y,s in((.75,.09),(.40,.07)):tube(curve([(a[0],DK+y,a[1]),((a[0]+b[0])/2,DK+y-s,(a[1]+b[1])/2),(b[0],DK+y,b[1])],3),.026,ROPE,5,caps=False)
rail([(LX-.46,2.66),(-.35,2.68),(-1.6,2.66),(-2.66,2.66),(-2.68,1.35),(-2.68,-.1),(-2.68,-1.3),(-2.66,-2.38),(-1.2,-2.40),(.3,-2.38),(1.6,-2.40),(2.62,-2.36),(2.62,-1.1),(2.62,.2),(2.62,1.45),(2.62,2.66),(LX+.44,2.66)])
for s in(-.24,.24):beam((LX+s,-.12,3.62),(LX+s*.92,DK+.82,2.72),.085,.085,WARM)
for i in range(9):t=(i+.8)/10.4;y=-.12+(DK+.94)*t;z=3.62-.90*t;beam((LX-.29,y,z+.03),(LX+.29,y+u(-.02,.02),z+.03),.07,.06,WOOD)
# --- lanterns, pulley and bucket, bunting, small things on the porch
def lantern(x,y,z,rope):
    tube([(x,y+.36+rope,z),(x,y+.36,z)],.014,ROPE,4,caps=False);tube([(x,y+.38,z),(x,y+.27,z)],[.03,.15],IRON,6);tube([(x,y+.27,z),(x,y+.02,z)],[.095,.095],(1.,.72,.30),6);
    for f in range(len(F)-8,len(F)):S[f]=1
    tube([(x,y+.02,z),(x,y-.04,z)],.13,IRON,6)
    for a in range(3):q=a/3*math.tau;beam((x+math.cos(q)*.115,y+.27,z+math.sin(q)*.115),(x+math.cos(q)*.115,y,z+math.sin(q)*.115),.022,.022,IRON,j=0)
LAN=[(-2.45,DK-.95,2.86),(2.55,5.72,1.2),(-.86,DK+1.30,1.10)];beam((-2.45,DK-.36,2.55),(-2.45,DK-.30,2.98),.08,.08,GREY);lantern(*LAN[0],.32);lantern(*LAN[1],1.0);lantern(*LAN[2],.18)
beam((2.35,DK+.95,1.0),(3.12,DK+1.12,1.0),.11,.11,GREY);beam((2.62,DK+.3,1.0),(3.0,DK+1.04,1.0),.08,.08,GREY);tube([(3.02,DK+.98,.96),(3.02,DK+.98,1.04)],.10,DARK,8);tube([(3.10,DK+.95,1.0),(3.10,1.0,1.0)],.018,ROPE,4,caps=False);tube([(2.93,DK+.95,1.0),(2.72,DK+.45,1.0)],.018,ROPE,4,caps=False)
tube([(3.10,.62,1.0),(3.10,.92,1.0)],[.13,.18],WARM,8);tube([(3.10,.70,1.0),(3.10,.74,1.0)],.158,IRON,8);tube(curve([(2.93,.92,1.0),(3.10,1.10,1.0),(3.27,.92,1.0)],3),.014,IRON,4,caps=False)
ln=curve([(-2.55,DK+1.55,2.66),(-1.2,DK+1.32,2.45),(.1,DK+1.30,2.2),(1.75,DK+1.72,-.2)],5);beam((-2.66,DK+.8,2.66),(-2.6,DK+1.62,2.66),.08,.08,GREY);tube(ln,.012,ROPE,4,caps=False)
FL=[(.62,.12,.08),(.80,.50,.12),(.12,.30,.30),(.70,.62,.45),(.24,.34,.12)]
for i in range(1,len(ln)-2):a,b=ln[i],ln[i]+(ln[i+1]-ln[i])*.62;m_=(a+b)/2+V3((.03,-.27,.03));quad([tuple(a),tuple(b),tuple(m_)],FL[i%5],[(0,0,0),(.2,0,0),(.1,.3,0)])
tube([(-2.28,DK,1.55),(-2.28,DK+.25,1.55),(-2.28,DK+.52,1.55)],[.17,.205,.17],WOOD,9);tube([(-2.28,DK+.10,1.55),(-2.28,DK+.14,1.55)],.20,IRON,9);tube([(-2.28,DK+.38,1.55),(-2.28,DK+.42,1.55)],.20,IRON,9)
for i in range(9):r_=i//4+(i==8);k=i%4;tube([(.98+.0,DK+.075+r_*.135,.10+k*.145+r_*.07),(1.0+u(-.04,.04)+.45,DK+.075+r_*.135,.10+k*.145+r_*.07)],.07,(.36,.24,.14),6)
beam((-.35,DK+.33,.98),(.42,DK+.33,.98),.28,.06,WARM);beam((-.25,DK,.98),(-.25,DK+.31,.98),.22,.07,WOOD,up=(1,0,0));beam((.32,DK,.98),(.32,DK+.31,.98),.22,.07,WOOD,up=(1,0,0));tube([(.05,DK+.36,.98),(.05,DK+.47,.98)],[.05,.06],(.62,.55,.42),7)
# --- into Blender
def mesh(name,p,f):
    me=bpy.data.meshes.new(name);me.from_pydata([(a[0],-a[2],a[1]) for a in p],[],f);o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);return o
ho=mesh('house',P,F);me=ho.data;ca=me.color_attributes.new('col','FLOAT_COLOR','CORNER');ga=me.attributes.new('g','FLOAT_VECTOR','CORNER');k=0
for f,c,g in zip(F,C,G):
    for i in range(len(f)):ca.data[k].color=(*c,1);ga.data[k].vector=g[i];k+=1
me.polygons.foreach_set('material_index',S)
# the oak's own leaf clumps
j,b=pg.rd('models/grovekit.glb');ms={m['name']:m['primitives'][0] for m in j['meshes']};m=ms['oak'];q=m.get('extras',{}).get('q',{})
def get(K):
    a=pg.arr(j,b,m['attributes'][K]).astype(float);s=q.get(K)
    if s:c=len(s)//2;a=a[:,:c]*np.array(s[c:])+np.array(s[:c])
    return a
OP,OU=get('POSITION'),get('TEXCOORD_0');OI=pg.arr(j,b,m['indices']).ravel().reshape(-1,3).astype(int)
from PIL import Image
tx=np.asarray(Image.open('models/grovekit_color.webp').convert('RGB')).astype(float);uv=OU[OI].mean(1)%1;c=tx[(uv[:,1]*(tx.shape[0]-1)).astype(int),(uv[:,0]*(tx.shape[1]-1)).astype(int)]
lf=(c[:,0]-c[:,2]>75)&(c[:,0]>105);cen=OP[OI].mean(1);cl=cen[lf];rs=np.random.RandomState(4);km=cl[rs.choice(len(cl),13,False)]
for _ in range(40):lb=((cl[:,None]-km[None])**2).sum(2).argmin(1);km=np.array([cl[lb==i].mean(0) if (lb==i).any() else km[i] for i in range(len(km))])
LI=OI[lf];dd=np.linalg.norm(cl-km[lb],axis=1);kk=np.array([dd[lb==i].std()*2+dd[lb==i].mean() for i in range(13)]);lb=np.where(dd>kk[lb],-1,lb);ok=sorted([i for i in range(13) if (lb==i).sum()>230],key=lambda i:-(lb==i).sum()/dd[lb==i].mean()**2)[:6];print('oak leaves',lf.sum(),'clumps',[(lb==i).sum() for i in ok])
LV=[]
for n,(ps,wd) in enumerate(LEAF):
    I=LI[lb==ok[(n*5+1)%len(ok)]];vi,inv=np.unique(I,return_inverse=True);p=OP[vi];p=p-p.mean(0);s=wd/max(np.ptp(p[:,0]),np.ptp(p[:,2]));a=u(0,6.28);ca_,sa=math.cos(a),math.sin(a);p=np.c_[p[:,0]*ca_+p[:,2]*sa,p[:,1]*1.08,-p[:,0]*sa+p[:,2]*ca_]*s+np.array(ps)
    o=mesh('leaf%d'%n,p.tolist(),inv.reshape(-1,3).tolist());l=o.data.uv_layers.new(name='src');t=OU[I.ravel()];l.data.foreach_set('uv',np.c_[t[:,0],1-t[:,1]].astype(np.float32).ravel());bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.004);bm.to_mesh(o.data);bm.free()
    want=330;dc=o.modifiers.new('d','DECIMATE');dc.ratio=min(1,want/len(o.data.polygons));LV.append(o);print(n,len(o.data.polygons))
def nodes(m):
    m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');t.links.new(e.outputs[0],o.inputs[0]);L=t.links
    def N(ty,inp={},**k):
        q=t.nodes.new(ty)
        for a,b_ in k.items():setattr(q,a,b_)
        for a,b_ in inp.items():
            if hasattr(b_,'is_output'):L.new(b_,q.inputs[a])
            else:q.inputs[a].default_value=b_
        return q
    Ma=lambda op,a,b_:N('ShaderNodeMath',{0:a,1:b_},operation=op).outputs[0];ramp=lambda x,a,b_:N('ShaderNodeMapRange',{0:x,1:a,2:b_},interpolation_type='SMOOTHSTEP').outputs[0]
    def mix(f,a,b_,bt='MIX'):
        q=N('ShaderNodeMix',data_type='RGBA',blend_type=bt)
        for i,v in((0,f),(6,a),(7,b_)):
            if hasattr(v,'is_output'):L.new(v,q.inputs[i])
            else:q.inputs[i].default_value=v
        return q.outputs[2]
    return N,Ma,ramp,mix,(lambda s:L.new(s,e.inputs[0]))
MT=[bpy.data.materials.new(n) for n in('wood','glow','leaf')]
def shade(ao=True):
    N,M,ramp,mix,out=nodes(MT[0]);col=N('ShaderNodeVertexColor',layer_name='col').outputs[0];g=N('ShaderNodeAttribute',attribute_name='g').outputs[1];co=N('ShaderNodeTexCoord').outputs[3];ge=N('ShaderNodeNewGeometry');nz=N('ShaderNodeSeparateXYZ',{0:ge.outputs[1]}).outputs[2];hz=N('ShaderNodeSeparateXYZ',{0:ge.outputs[0]}).outputs[2]
    st=N('ShaderNodeVectorMath',{0:g,1:(1.1,11,11)},operation='MULTIPLY').outputs[0];gr=N('ShaderNodeTexNoise',{'Vector':st,'Scale':1.6,'Detail':4,'Roughness':.6}).outputs[0];b1=N('ShaderNodeTexNoise',{'Vector':co,'Scale':1.5,'Detail':5}).outputs[0];b2=N('ShaderNodeTexNoise',{'Vector':co,'Scale':6,'Detail':4,'Roughness':.65}).outputs[0]
    k=mix(M('MULTIPLY',ramp(gr,.42,.62),.42),col,mix(1,col,(.42,.38,.36,1),'MULTIPLY'));k=mix(M('MULTIPLY',ramp(gr,.56,.72),.0),k,k);k=mix(M('MULTIPLY',ramp(b1,.48,.68),.38),k,mix(1,k,(1.55,1.42,1.22,1),'MULTIPLY'));k=mix(M('MULTIPLY',ramp(b2,.55,.70),.30),k,mix(1,k,(.55,.52,.52,1),'MULTIPLY'))
    be=N('ShaderNodeBevel',{'Radius':.03},samples=6).outputs[0];ed=N('ShaderNodeVectorMath',{0:be,1:ge.outputs[1]},operation='DOT_PRODUCT').outputs[1];k=mix(M('MULTIPLY',ramp(M('SUBTRACT',1.0,ed),.015,.12),.42),k,mix(1,k,(1.9,1.75,1.5,1),'MULTIPLY'))
    mo=M('ADD',M('MULTIPLY',nz,.30),M('ADD',b1,M('MULTIPLY',b2,.35)));mo=M('MULTIPLY',ramp(mo,.86,1.0),.8);k=mix(mo,k,mix(ramp(b2,.45,.6),(.105,.135,.030,1),(.21,.21,.045,1)));k=mix(M('MULTIPLY',M('SUBTRACT',1.0,ramp(hz,.0,1.1)),.40),k,(.10,.085,.04,1))
    if ao:a=N('ShaderNodeAmbientOcclusion',{'Distance':.9},samples=8).outputs[1];k=mix(1.0,k,N('ShaderNodeCombineColor',{0:M('POWER',a,.75),1:M('POWER',a,.88),2:M('POWER',a,.95)}).outputs[0],'MULTIPLY');k=mix(1.0,k,(1.18,1.18,1.18,1),'MULTIPLY')
    out(k)
    N,M,ramp,mix,out=nodes(MT[1]);c=N('ShaderNodeVertexColor',layer_name='col').outputs[0];out(mix(ramp(N('ShaderNodeTexNoise',{'Vector':N('ShaderNodeTexCoord').outputs[3],'Scale':3.5}).outputs[0],.35,.65),c,mix(1,c,(.95,.72,.5,1),'MULTIPLY')))
    N,M,ramp,mix,out=nodes(MT[2]);im=bpy.data.images.load(os.path.abspath('models/grovekit_color.webp'));c=N('ShaderNodeTexImage',{0:N('ShaderNodeUVMap',uv_map='src').outputs[0]},image=im).outputs[0];rn=N('ShaderNodeAttribute',attribute_name='rn').outputs[2]
    c=mix(ramp(rn,.0,1.),mix(1,c,(1.12,.80,.85,1),'MULTIPLY'),mix(1,c,(1.18,1.42,.95,1),'MULTIPLY'));a=N('ShaderNodeAmbientOcclusion',{'Distance':1.1},samples=8).outputs[1];nz=N('ShaderNodeSeparateXYZ',{0:N('ShaderNodeNewGeometry').outputs[1]}).outputs[2]
    if ao:c=mix(1.0,c,N('ShaderNodeCombineColor',{0:M('POWER',a,.42),1:M('POWER',a,.6),2:M('POWER',a,.65)}).outputs[0],'MULTIPLY');c=mix(1.0,c,(1.28,1.28,1.28,1),'MULTIPLY')
    out(c)
shade()
for m_ in MT[:2]:me.materials.append(m_)
bpy.context.view_layer.objects.active=ho;ho.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.0008);bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
for n,o in enumerate(LV):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='d');o.data.materials.append(MT[2]);r=o.data.attributes.new('rn','FLOAT','POINT');v=u(0,1);r.data.foreach_set('value',[v]*len(o.data.vertices))
for o in LV:o.select_set(True)
ho.select_set(True);bpy.context.view_layer.objects.active=ho;bpy.ops.object.join();lo=ho;lo.data.calc_loop_triangles();print('tris',len(lo.data.loop_triangles),flush=True);bpy.ops.object.shade_smooth_by_angle(angle=.62)
def look(n,az,el,d=15,t=(.2,3.9),mats=True,f=38,s=(760,820)):
    if 'cam' not in bpy.data.objects:
        c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(c);sc.camera=c;l=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN'));l.data.energy=3.4;l.data.angle=.05;l.rotation_euler=(.75,.15,.6);sc.collection.objects.link(l);w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.60,.68,.74,1);w.node_tree.nodes['Background'].inputs[1].default_value=.75
        bpy.ops.mesh.primitive_plane_add(size=60);bpy.context.object.name='floor';fm=bpy.data.materials.new('f');fm.use_nodes=True;fm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.22,.24,.09,1);bpy.context.object.data.materials.append(fm)
        for m_ in MT:   # lit picture: the painted colour under a sun
            tr=m_.node_tree;e=[q for q in tr.nodes if q.type=='EMISSION'][0];o=[q for q in tr.nodes if q.type=='OUTPUT_MATERIAL'][0]
            if m_.name!='glow':b=tr.nodes.new('ShaderNodeBsdfDiffuse');tr.links.new(e.inputs[0].links[0].from_socket,b.inputs[0]);tr.links.new(b.outputs[0],o.inputs[0])
    c=bpy.data.objects['cam'];a,e_=math.radians(az),math.radians(el);T_=V3((t[0],.0,t[1]));c.location=T_+V3((math.sin(a)*math.cos(e_),-math.cos(a)*math.cos(e_),math.sin(e_)))*d;c.rotation_euler=(T_-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=f;sc.render.resolution_x,sc.render.resolution_y=s;sc.cycles.samples=20;sc.view_settings.view_transform='Standard';sc.render.filepath='/tmp/house_%s.png'%n;bpy.ops.render.render(write_still=True)
if PREV:
    sc.cycles.use_denoising=True
    for a in(('a',28,14),('b',-48,18),('c',160,16)):look(*a)
    look('d',10,8,6.2,(-.6,4.2),s=(760,560));sys.exit()
# --- one sheet for everything
SZ=2048;bpy.ops.object.select_all(action='DESELECT');lo.select_set(True);bpy.context.view_layer.objects.active=lo;un=lo.data.uv_layers.new(name='uv');lo.data.uv_layers.active=un;un.active_render=True
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0012,area_weight=.4);bpy.ops.object.mode_set(mode='OBJECT')
im=bpy.data.images.new('c',SZ,SZ);im.colorspace_settings.name='sRGB'
for m_ in MT:t=m_.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;m_.node_tree.nodes.active=t
sc.cycles.samples=12;bpy.ops.object.bake(type='EMIT',margin=6);im.filepath_raw='/tmp/house_color.png';im.file_format='PNG';im.save()
def dump(o):
    m=o.data;m.calc_loop_triangles();L=np.array([l for t_ in m.loop_triangles for l in t_.loops]);vi=np.array([l.vertex_index for l in m.loops])[L];co=np.array([v.co for v in m.vertices])[vi];uv=np.array([q.uv for q in m.uv_layers['uv'].data])[L];ln=np.array([c.vector for c in m.corner_normals])[L]
    V=np.c_[co[:,0],co[:,2],-co[:,1],ln[:,0],ln[:,2],-ln[:,1],uv[:,0],1-uv[:,1]].round(4);q,i=np.unique(V,axis=0,return_inverse=True);return q.astype(np.float32),i.ravel()
OUT=[('yard_treehouse',dump(lo))]
for n,r in(('_mid',.45),('_far',.28)):
    d=lo.modifiers.new('x','DECIMATE');d.ratio=r;d.use_collapse_triangulate=True;bpy.context.view_layer.objects.active=lo;bpy.ops.object.modifier_apply(modifier='x');OUT.append(('yard_treehouse'+n,dump(lo)))
geo=b'';bv=[];acc=[];mm=[]
def add(a,tg):
    global geo
    geo+=b'\0'*(-len(geo)%4);bv.append(dict(buffer=0,byteOffset=len(geo),byteLength=a.nbytes,target=tg));geo+=a.tobytes();return len(bv)-1
for n,(V,I) in OUT:
    K=[]
    for a,ty in((V[:,:3],'VEC3'),(V[:,3:6],'VEC3'),(V[:,6:8],'VEC2')):
        a=np.ascontiguousarray(a);e=dict(bufferView=add(a,34962),componentType=5126,count=len(a),type=ty)
        if not K:e.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        acc.append(e);K.append(len(acc)-1)
    I=I.astype('<u2' if len(V)<65536 else '<u4');acc.append(dict(bufferView=add(I,34963),componentType=5123 if len(V)<65536 else 5125,count=I.size,type='SCALAR'));mm.append(dict(name=n,primitives=[dict(attributes=dict(POSITION=K[0],NORMAL=K[1],TEXCOORD_0=K[2]),indices=len(acc)-1,material=0)]));print(n,len(I)//3,len(V),V[:,:3].min(0),V[:,:3].max(0))
Image.open('/tmp/house_color.png').convert('RGB').save('models/housekit_color.webp',quality=86,method=5)
pg.wr('models/housekit.glb',dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0,1,2])],nodes=[dict(mesh=i,name=o[0]) for i,o in enumerate(OUT)],meshes=mm,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(geo))],images=[dict(uri='housekit_color.webp')],samplers=[dict(magFilter=9729,minFilter=9987)],textures=[dict(source=0,sampler=0)],materials=[dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),doubleSided=True)]),geo);pg.glb('models/housekit.glb')
