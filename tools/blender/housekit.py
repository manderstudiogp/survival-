"""Treehouses from parts (Dec 27): 4 trees x 4 cabins x 3 decks, each cabin furnished inside with its own swinging door. Any tree fits any cabin and deck:
all share the deck height, the spot where the trunk comes through and the ladder. python3 tools/blender/housekit.py [prev]   prev: pictures only (/tmp/house_*.png).
Writes models/housekit (cabins, insides, doors, decks), models/htreekit (trees) and /tmp/house_meta.json (lights, colliders, doors: the HOUSES table in index.html)"""
import sys,os,math,random,numpy as np,bpy,bmesh
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import packglb as pg
from mathutils import Vector as V3,noise,Matrix
PREV='prev' in sys.argv;R=random.Random(11);u=lambda a,b:R.uniform(a,b)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.use_denoising=False
DK=2.9   # top of the deck
P=[];F=[];C=[];G=[];S=[]   # points (game axes), faces, colour per face, grain per corner, material (0 wood and stuff, 1 glowing glass)
WOOD=(.300,.185,.100);WARM=(.400,.235,.115);DARK=(.150,.095,.058);GREY=(.330,.270,.200);SHIN=[(.255,.120,.070),(.300,.150,.080),(.215,.110,.075),(.270,.170,.100),(.190,.120,.085)];ROPE=(.55,.42,.24);IRON=(.085,.085,.09);BARK=(.190,.118,.075)
CR=[.04,.02,-.05,.03]   # lean x, lean z, sag, sway
SAG=[(0,1,9)]
def crook(p):   # a cabin leans and sags a little
    x,y,z=p;h=max(0,y-DK);return (x+CR[0]*h-CR[3]*h*math.sin(z*1.7),y+CR[2]*max(0,h-1.9)*(1-min(1,abs(z+.8)/1.7)),z+CR[1]*h)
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
# ===== pieces: every part is built round the same point (the middle of the plot), then baked side by side
PIECES=[];META=dict(cab=[],tree=[],deck=[]);NOW=None;CREAM=(.56,.47,.33);TEAL=(.105,.200,.165);STONE=(.30,.29,.26);BONE=(.62,.55,.42);RED=(.45,.09,.055);GOLD=(.62,.42,.14);LEAFG=(.16,.26,.07);GLASS=(1.,.72,.30)
def piece(name,off=None):
    global P,F,C,G,S,NOW
    P,F,C,G,S=[],[],[],[],[];NOW=dict(name=name,P=P,F=F,C=C,G=G,S=S,leaf=[],off=off or (0,0,0));PIECES.append(NOW)
def lantern(x,y,z,rope,s=1.,L=None):
    if rope>0:tube([(x,y+.36*s+rope,z),(x,y+.36*s,z)],.014,ROPE,4,caps=False)
    tube([(x,y+.38*s,z),(x,y+.27*s,z)],[.03*s,.15*s],IRON,6);tube([(x,y+.27*s,z),(x,y+.02*s,z)],[.095*s]*2,GLASS,6)
    for f in range(len(F)-8,len(F)):S[f]=1
    tube([(x,y+.02*s,z),(x,y-.04*s,z)],.13*s,IRON,6)
    for a in range(3):q=a/3*math.tau;beam((x+math.cos(q)*.115*s,y+.27*s,z+math.sin(q)*.115*s),(x+math.cos(q)*.115*s,y,z+math.sin(q)*.115*s),.022*s,.022*s,IRON,j=0)
    if L is not None:L.append([round(x,2),round(y+.14*s,2),round(z,2)])
# ----- trees. All come through the deck at (1.6, -1.2), no thicker than .72
def limb(ps,r0,r1,s,n=9,col=BARK,ro=.14):tube(curve(ps,3),lin(r0,r1,(len(ps)-1)*3+1),col,n,rough=ro,seed=s)
def roots(n,b,l0,l1,r,col,y=1.1):
    for i in range(n):
        a=i/n*math.tau+u(-.2,.2);l=u(l0,l1);c,s=math.cos(a),math.sin(a);k=u(-.35,.35);tube(curve([(b[0]+c*.35,y,b[1]+s*.35),(b[0]+c*.85,.42*y,b[1]+s*.85),(b[0]+c*l*.8+k*s*.5,.13,b[1]+s*l*.8-k*c*.5),(b[0]+c*l+k*s,-.24,b[1]+s*l-k*c)],3),lin(r,.09,10),col,7,rough=.16,seed=i*3)
def leaves(src,L):NOW['leaf']+=[(src,p,w,h) for p,w,h in L]
def tree_oak():
    T=curve([(.45,-.25,-.55),(.65,.9,-.65),(1.3,2.2,-1.02),(1.68,3.6,-1.25),(1.62,5.0,-1.37)],4);tube(T,[1.02,.92,.84,.78,.74,.71,.69,.67,.66,.66,.65,.64,.62,.60,.57,.52,.44,.34][:len(T)],BARK,13,rough=.17,seed=3);roots(9,(.5,-.57),1.35,2.05,.36,BARK)
    t=(1.66,4.15,-1.32);limb([t,(1.45,5.2,-1.5),(.9,6.5,-1.8),(-.3,7.3,-1.8),(-1.8,7.6,-1.1)],.52,.15,20);limb([t,(1.8,5.2,-1.2),(2.0,6.4,-.9),(2.5,7.0,.2),(2.65,7.25,1.2)],.50,.13,21);limb([t,(1.65,5.2,-1.4),(1.5,6.6,-1.6),(1.2,8.0,-1.7),(1.0,8.9,-1.2)],.54,.14,22)
    limb([(1.75,3.8,-1.3),(2.6,4.6,-1.75),(3.1,5.5,-2.0)],.30,.11,23,8);limb([(-.3,7.3,-1.8),(-.6,7.95,-.6),(-.5,8.2,.5)],.21,.09,24,7);limb([(1.05,6.3,-1.75),(.5,6.85,-2.4),(-.4,7.15,-2.9)],.24,.09,25,7);limb([(1.95,6.45,-.85),(1.3,7.45,-.1),(.9,7.85,.9)],.22,.09,26,7);limb([(-1.2,7.55,-1.35),(-2.1,7.55,-.2),(-2.3,7.5,.7)],.16,.07,27,6)
    leaves('oak',[((-2.0,8.0,-1.35),2.6,1),((-2.35,7.8,.55),2.2,1),((-.55,8.7,.45),2.7,1),((1.0,8.4,1.05),2.4,1),((2.6,7.7,1.25),2.4,1),((2.75,7.8,-.55),2.4,1),((1.0,9.5,-1.15),3.0,1),((-.5,9.25,-1.7),2.5,1),((2.35,8.8,-1.5),2.3,1),((-.55,7.6,-2.95),2.3,1),((3.15,5.95,-2.05),1.9,1),((1.35,7.5,-2.75),2.4,1),((2.3,7.2,2.0),2.1,1),((-1.0,8.35,-.7),2.8,1),((1.7,8.75,.1),2.7,1),((3.2,6.8,.3),1.9,1),((.2,9.85,-.4),2.3,1)])
    L=[];lantern(2.6,5.95,1.2,1.0,L=L);return L
def tree_maple():   # two trunks that wind round each other
    B=(.165,.105,.085)
    a=curve([(.1,-.25,-.75),(.55,.9,-.45),(1.25,2.0,-.75),(1.75,3.0,-1.35),(1.35,4.2,-1.75),(.85,5.4,-1.55),(.2,6.7,-1.7)],3);tube(a,lin(.74,.36,len(a)),B,11,rough=.16,seed=5);b=curve([(1.0,-.25,-.35),(1.05,.9,-.95),(1.35,2.0,-1.45),(1.45,3.0,-1.0),(1.95,4.2,-.95),(2.3,5.4,-1.3),(2.2,6.9,-1.6)],3);tube(b,lin(.66,.30,len(b)),B,11,rough=.16,seed=9);roots(8,(.55,-.58),1.3,2.0,.32,B)
    limb([(.3,6.5,-1.7),(-.6,7.2,-1.2),(-1.7,7.45,-.7),(-2.5,7.4,.1)],.34,.10,30,8,B);limb([(.25,6.5,-1.7),(.1,7.7,-1.7),(-.3,8.8,-1.3)],.33,.10,31,8,B);limb([(-.6,7.2,-1.2),(-.7,7.7,.0),(-.5,7.8,1.0)],.20,.07,32,7,B);limb([(2.2,6.6,-1.55),(2.6,7.4,-.6),(2.6,7.8,.7)],.29,.09,33,8,B);limb([(2.2,6.7,-1.6),(2.0,8.0,-1.8),(1.6,9.2,-1.5)],.29,.09,34,8,B);limb([(2.1,4.7,-1.05),(2.8,5.3,-.3),(3.0,5.9,.6)],.20,.07,35,7,B);limb([(.9,5.2,-1.6),(.6,6.0,-2.5),(-.3,6.7,-3.0)],.20,.07,36,7,B)
    leaves('maple_mid',[((-2.5,7.75,.1),2.5,1),((-1.7,8.1,-1.1),2.6,1),((-.5,8.15,1.0),2.5,1),((-.4,9.25,-1.3),2.9,1),((.7,8.7,.2),2.6,1),((1.5,9.75,-1.5),2.8,1),((2.6,8.2,.8),2.5,1),((2.7,8.7,-1.0),2.5,1),((3.05,6.2,.7),1.9,1),((-.4,7.05,-3.0),2.3,1),((1.5,7.9,-2.8),2.4,1),((1.5,7.9,1.6),2.2,1),((-1.1,8.6,.0),2.4,1),((.6,10.0,-.5),2.3,1),((3.0,7.5,-2.2),2.0,1)])
    L=[];lantern(3.0,4.75,.55,.8,L=L);lantern(-2.45,6.1,.1,.95,L=L);return L
def tree_birch():   # three slim white stems
    W=(.60,.57,.50);K=(.10,.085,.075);TOPS=[]
    for i,q in enumerate([[(.15,-.2,-.3),(.75,1.2,-.7),(1.28,2.9,-1.05),(1.1,4.8,-1.35),(.6,6.8,-1.5),(-.4,8.8,-1.3)],[(.95,-.2,-.85),(1.3,1.2,-1.1),(1.72,2.9,-1.5),(1.8,4.8,-1.7),(1.9,7.0,-1.75),(1.6,9.9,-1.6)],[(1.0,-.2,-.1),(1.35,1.2,-.45),(1.85,2.9,-.95),(2.2,4.8,-.75),(2.6,6.8,-.35),(2.5,8.6,.4)]]):
        c=curve(q,4);tube(c,lin(.36-.02*i,.09,len(c)),W,9,rough=.08,seed=40+i);TOPS.append(c)
        for k in range(1,len(c)-2):   # dark bands
            for m in range(2):
                p=c[k].lerp(c[k+1],u(.05,.9));r=(.36-.02*i)+(.09-.36)*k/(len(c)-1);d=(c[k+1]-c[k]).normalized();a0=u(0,6.28);n=5;w=u(.35,.8);s=d.cross(V3((1,0,.2))).normalized();t=d.cross(s);R_=[tuple(p+(s*math.cos(a0+w*(j/n*2-1))+t*math.sin(a0+w*(j/n*2-1)))*(r*1.09)) for j in range(n+1)];h=d*u(.05,.10)
                for j in range(n):quad([R_[j],R_[j+1],tuple(V3(R_[j+1])+h),tuple(V3(R_[j])+h)],K,[(0,0,0)]*4)
        for j in range(5):a=j/5*math.tau+i;tube([(q[0][0]+math.cos(a)*.1,.45,q[0][2]+math.sin(a)*.1),(q[0][0]+math.cos(a)*.55,.1,q[0][2]+math.sin(a)*.55),(q[0][0]+math.cos(a)*.95,-.2,q[0][2]+math.sin(a)*.95)],[.2,.13,.05],W,6,rough=.1)
    for a,b,c in(((.7,6.4,-1.5),(-.5,7.0,-.8),(-1.6,7.2,-.2)),((-.1,8.2,-1.35),(-1.2,8.6,-1.8),(-1.9,8.7,-2.1)),((1.85,6.6,-1.75),(1.2,7.4,-2.6),(.4,7.7,-3.0)),((1.75,8.4,-1.7),(2.6,9.0,-2.0),(3.0,9.1,-2.2)),((2.5,6.4,-.4),(1.8,7.2,.6),(1.0,7.5,1.3)),((2.6,7.4,.0),(3.0,7.8,.9),(3.0,7.9,1.6)),((2.1,4.5,-.8),(2.8,5.2,-.4),(3.2,5.6,.2))):limb([a,b,c],.12,.05,50,6,W,.08)
    leaves('birch_mid',[((-1.6,7.5,-.2),2.3,1),((-.4,8.2,.0),2.2,1),((-1.9,9.0,-2.0),2.1,1),((-.4,9.2,-1.2),2.6,1),((.4,8.0,-3.0),2.1,1),((1.6,10.1,-1.6),2.7,1),((1.35,10.75,-1.5),1.9,1),((3.0,9.4,-2.2),2.0,1),((1.0,7.8,1.3),2.2,1),((2.5,8.9,.4),2.4,1),((3.0,8.1,1.6),1.9,1),((1.3,8.9,-.2),2.4,1),((3.2,5.9,.2),1.6,1),((-.9,9.6,-1.5),2.1,1),((2.2,7.3,-2.7),1.9,1),((2.6,10.0,-.7),2.0,1)])
    L=[];lantern(3.1,4.6,.15,.7,.9,L);return L
def tree_pine():   # one straight old redwood with cushions of green
    B=(.255,.115,.070);T=curve([(.75,-.25,-.7),(1.1,1.2,-.9),(1.5,2.9,-1.15),(1.62,5.0,-1.3),(1.55,7.5,-1.35),(1.4,10.4,-1.3)],4);tube(T,[.98,.88,.80,.75,.71,.69,.68,.67,.65,.62,.58,.54,.50,.45,.40,.34,.28,.22,.18,.14,.10][:len(T)],B,13,rough=.20,seed=61);roots(10,(.75,-.72),1.3,2.1,.34,B,1.3)
    for i,(p,w) in enumerate([((-1.4,7.3,-.6),2.7),((.2,7.0,1.4),2.5),((3.0,7.1,.3),2.3),((3.3,6.0,-1.9),2.0),((-.2,7.2,-3.0),2.4),((2.3,7.4,-3.0),2.2),((-.4,8.6,-2.0),2.5),((.3,8.7,.2),2.5),((2.5,8.7,-.4),2.4),((2.3,8.8,-2.2),2.1),((.7,9.9,-1.9),2.2),((1.6,10.0,-.6),2.3),((1.4,11.1,-1.3),2.2),((-1.9,6.6,-2.2),1.9)]):
        y=max(5.2,p[1]-.8);limb([(1.6,y,-1.3),((p[0]+1.6)/2,y+.45,(p[2]-1.3)/2),(p[0],p[1]-.05,p[2])],.24,.07,70+i,6,B);leaves('redwood_round',[(p,w,1)])
    L=[];lantern(3.2,4.7,-1.6,.75,L=L);lantern(.3,5.95,1.45,.55,L=L);return L
# ----- decks: same outline, same way up
LX=1.7;D=(-2.95,2.95,-2.65,2.95);LADG=(LX-.46,LX+.44)
PATH=[(LADG[0],2.86),(.1,2.88),(-1.3,2.86),(-2.86,2.86),(-2.88,1.4),(-2.88,-.1),(-2.88,-1.4),(-2.86,-2.58),(-1.2,-2.60),(.4,-2.58),(1.8,-2.60),(2.86,-2.56),(2.86,-1.1),(2.86,.3),(2.86,1.6),(2.86,2.86),(LADG[1],2.86)]
def frame():
    for z in(-2.35,-.1,2.62):beam((D[0]-.12,DK-.27,z),(D[1]+.12,DK-.27,z),.17,.2,DARK)
    for x in(-2.65,-1.0,.7,2.65):beam((x,DK-.13,D[2]-.08),(x,DK-.13,D[3]+.08),.13,.13,WOOD)
    for a,b in(((.62,1.0,-.45),(-2.5,DK-.36,2.5)),((.72,1.25,-.75),(-2.6,DK-.36,-.1)),((.95,1.35,-1.1),(-2.45,DK-.36,-2.3)),((.95,1.3,-.3),(2.45,DK-.36,2.55)),((1.2,1.6,-.85),(2.65,DK-.36,-.1)),((1.1,1.55,-1.3),(2.5,DK-.36,-2.3))):beam(a,b,.17,.17,GREY,j=.02)
HOLE=(1.6,-1.2,.74)
def planks(col,along):   # boards from side to side, cut round the trunk
    lo,hi,a,b=(D[0],D[1],D[2],D[3]) if along=='z' else (D[2],D[3],D[0],D[1]);hc,hd=(HOLE[0],HOLE[1]) if along=='z' else (HOLE[1],HOLE[0]);x=lo
    while x<hi:
        w=u(.25,.35);X=x+w/2;q=lambda t:(X,DK-.035,t) if along=='z' else (t,DK-.035,X);c=col[int(R.random()*len(col))];e=abs(X-hc)
        if e<HOLE[2]+w*.3:h=math.sqrt(max(.02,(HOLE[2]+.05)**2-min(e,HOLE[2])**2))+.05;beam(q(hd+h),q(b+u(-.1,.12)),w-.014,.07,c,vary=.2);beam(q(a+u(-.1,.1)),q(hd-h),w-.014,.07,c,vary=.2)
        else:beam(q(a+u(-.1,.1)),q(b+u(-.10,.12)),w-.014,.07,c,vary=.2)
        x+=w
def ladder(col,r=.085):
    for s in(-.24,.24):beam((LX+s,-.12,3.85),(LX+s*.92,DK+.82,2.90),r,r,col)
    for i in range(9):t=(i+.8)/10.4;beam((LX-.29,-.12+(DK+.94)*t,3.88-.95*t),(LX+.29,-.12+(DK+.94)*t+u(-.02,.02),3.88-.95*t),.07,.06,WOOD)
def pots(x,y,z,n,c):
    tube([(x,y,z),(x,y+.22,z)],[.11,.16],(.42,.17,.09),8);tube([(x,y+.20,z),(x,y+.225,z)],.13,(.07,.05,.035),8)
    for i in range(n):a=i/n*6.28+u(0,1);r=u(.02,.09);h=u(.18,.36);p=(x+math.cos(a)*r*2.2,y+.2+h,z+math.sin(a)*r*2.2);tube([(x+math.cos(a)*r,y+.2,z+math.sin(a)*r),p],[.022,.012],LEAFG,4,caps=False);tube([(p[0],p[1]-.02,p[2]),(p[0],p[1]+.035,p[2])],[.03,.055],c[i%len(c)],5)
def deck0():   # rope rail, bunting, bucket on a pulley
    frame();planks([WARM],'z');beam((-2.6,-.25,2.62),(-2.65,DK-.33,2.6),.21,.21,GREY,j=.025);beam((-2.62,1.7,2.6),(-1.7,DK-.36,2.6),.11,.11,GREY);ladder(WARM);L=[]
    for i,(x,z) in enumerate(PATH):beam((x,DK-.3,z),(x+u(-.03,.03),DK+.92+u(-.04,.05),z+u(-.03,.03)),.115,.115,GREY,j=.012);tube([(x,DK+.70,z),(x,DK+.78,z)],.095,ROPE,6)
    for a,b in zip(PATH,PATH[1:]):
        for y,s in((.75,.09),(.40,.07)):tube(curve([(a[0],DK+y,a[1]),((a[0]+b[0])/2,DK+y-s,(a[1]+b[1])/2),(b[0],DK+y,b[1])],3),.026,ROPE,5,caps=False)
    beam((-2.62,DK-.36,2.75),(-2.62,DK-.30,3.18),.08,.08,GREY);lantern(-2.62,DK-.95,3.06,.32,L=L)
    beam((2.6,DK+.95,1.0),(3.37,DK+1.12,1.0),.11,.11,GREY);beam((2.86,DK+.3,1.0),(3.24,DK+1.04,1.0),.08,.08,GREY);tube([(3.26,DK+.98,.96),(3.26,DK+.98,1.04)],.10,DARK,8);tube([(3.34,DK+.95,1.0),(3.34,1.0,1.0)],.018,ROPE,4,caps=False);tube([(3.17,DK+.95,1.0),(2.94,DK+.45,1.0)],.018,ROPE,4,caps=False)
    tube([(3.34,.62,1.0),(3.34,.92,1.0)],[.13,.18],WARM,8);tube([(3.34,.70,1.0),(3.34,.74,1.0)],.158,IRON,8);tube(curve([(3.17,.92,1.0),(3.34,1.10,1.0),(3.51,.92,1.0)],3),.014,IRON,4,caps=False)
    for x,z in((-2.86,2.86),(2.86,2.86)):beam((x,DK+.8,z),(x,DK+2.15,z),.08,.08,GREY)
    ln=curve([(-2.86,DK+2.08,2.86),(-1.0,DK+1.72,2.86),(.9,DK+1.74,2.86),(2.86,DK+2.08,2.86)],5);tube(ln,.012,ROPE,4,caps=False);FL=[(.62,.12,.08),(.80,.50,.12),(.12,.30,.30),(.70,.62,.45),(.24,.34,.12)]
    for i in range(1,len(ln)-1):a,b=ln[i],ln[i]+(ln[i+1]-ln[i])*.62;m_=(a+b)/2+V3((.03,-.27,.03));quad([tuple(a),tuple(b),tuple(m_)],FL[i%5],[(0,0,0),(.2,0,0),(.1,.3,0)])
    for x in(2.3,):tube([(x,DK,-2.1),(x,DK+.25,-2.1),(x,DK+.52,-2.1)],[.17,.205,.17],WOOD,9);tube([(x,DK+.10,-2.1),(x,DK+.14,-2.1)],.20,IRON,9);tube([(x,DK+.38,-2.1),(x,DK+.42,-2.1)],.20,IRON,9)
    for i in range(9):r_=i//4+(i==8);k=i%4;tube([(2.15,DK+.075+r_*.135,.3+k*.145+r_*.07),(2.6+u(-.04,.04),DK+.075+r_*.135,.3+k*.145+r_*.07)],.07,(.36,.24,.14),6)
    return L
def deck1():   # white picket rail, flower boxes, a spyglass, a flag
    frame();planks([GREY,(.38,.31,.23)],'x');ladder((.50,.45,.36));L=[];PW=(.55,.50,.40)
    for x,z in((-2.65,2.6),(2.65,2.6)):beam((x,-.25,z),(x,DK-.33,z),.2,.2,GREY,j=.025);beam((x*.99,1.7,z),(x*.62,DK-.36,z),.11,.11,GREY)
    for x,z in PATH:beam((x,DK-.3,z),(x,DK+.98,z),.13,.13,PW);tube([(x,DK+.98,z),(x,DK+1.06,z)],[.10,.03],PW,6)
    for a,b in zip(PATH,PATH[1:]):
        for y in(.80,.22):beam((a[0],DK+y,a[1]),(b[0],DK+y,b[1]),.05,.08,PW,up=(0,1,0))
        n=int(math.hypot(b[0]-a[0],b[1]-a[1])/.24)
        for i in range(1,n):t=i/n;x,z=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t;beam((x,DK+.12,z),(x,DK+.90+u(-.03,.03),z),.085,.03,PW,up=(1,0,0) if abs(b[0]-a[0])<.3 else (0,0,1),j=.006)
    for x0,x1 in((-2.6,-1.5),(-.9,.0)):
        beam((x0,DK+.62,3.03),(x1,DK+.62,3.03),.24,.22,(.33,.13,.08))
        for i in range(7):x=x0+.1+(x1-x0-.2)*i/6;h=u(.14,.26);tube([(x,DK+.70,3.03),(x+u(-.05,.05),DK+.72+h,3.03+u(-.06,.06))],[.05,.02],LEAFG,5,caps=False);tube([(x,DK+.70+h,3.03),(x,DK+.77+h,3.03)],[.035,.07],R.choice([(.70,.16,.14),(.80,.55,.14),(.72,.66,.55),(.42,.22,.48)]),6)
    x,z=2.35,.9
    for i in range(3):a=i/3*6.28+.5;beam((x+math.cos(a)*.3,DK,z+math.sin(a)*.3),(x,DK+.86,z),.04,.04,WARM,j=.003)
    tube([(x-.16,DK+.82,z-.16),(x+.10,DK+.97,z+.10),(x+.32,DK+1.09,z+.32)],[.045,.06,.075],GOLD,8);tube([(x+.30,DK+1.08,z+.30),(x+.34,DK+1.10,z+.34)],.088,IRON,8)
    beam((-2.86,DK+.9,2.86),(-2.86,DK+2.9,2.86),.07,.07,PW)
    for i in range(6):
        f=lambda k,y:(-2.83+k*.17,DK+y-.03*k+.02*math.sin(k*1.4),2.86+.07*math.sin(k*1.2));quad([f(i,2.35),f(i+1,2.35),f(i+1,2.82),f(i,2.82)],(.12,.27,.30) if i%2 else (.70,.60,.42),[(0,0,0),(.2,0,0),(.2,.4,0),(0,.4,0)])
    for x,z in((2.86,2.86),(-2.88,-.1)):beam((x,DK+.95,z),(x,DK+1.5,z),.06,.06,PW);beam((x,DK+1.48,z),(x+(.3 if x<0 else -.3),DK+1.52,z),.05,.05,PW);lantern(x+(.26 if x<0 else -.26),DK+1.02,z,.08,.9,L)
    pots(2.45,DK,-2.2,5,[(.70,.16,.14)]);pots(2.1,DK,-2.3,4,[(.80,.55,.14)]);return L
def deck2():   # rail of branches, string lights, a swing underneath
    BR=(.215,.135,.085);frame();planks([(.33,.19,.105),(.27,.155,.09)],'z');L=[]
    for s in(-.25,.25):tube(curve([(LX+s,-.15,3.85),(LX+s*1.1,1.5,3.45),(LX+s*.9,DK+.85,2.88)],3),.05,BR,7,rough=.2)
    for i in range(9):t=(i+.8)/10.4;y=-.15+(DK+1.0)*t;tube([(LX-.33,y+u(-.03,.03),3.9-1.0*t),(LX+.33,y+u(-.03,.03),3.9-1.0*t)],.035,BR,6)
    tube([(-2.6,-.25,2.62),(-2.75,1.4,2.5),(-2.6,DK-.33,2.6)],.13,BR,8,rough=.2);tube([(-2.7,1.5,2.5),(-1.6,DK-.36,2.6)],.07,BR,6,rough=.2)
    for i,(x,z) in enumerate(PATH):tube([(x,DK-.3,z),(x+u(-.05,.05),DK+.5,z+u(-.05,.05)),(x+u(-.06,.06),DK+1.0+u(-.05,.12),z+u(-.04,.04))],[.075,.065,.05],BR,7,rough=.2,seed=i)
    for a,b in zip(PATH,PATH[1:]):
        for y in(.84,.16):tube([(a[0],DK+y,a[1]),((a[0]+b[0])/2,DK+y+u(-.05,.05),(a[1]+b[1])/2),(b[0],DK+y+u(-.03,.03),b[1])],.038,BR,6)
        m=((a[0]+b[0])/2,(a[1]+b[1])/2);tube([(a[0],DK+.18,a[1]),(m[0],DK+.82,m[1])],.026,BR,5);tube([(m[0],DK+.82,m[1]),(b[0],DK+.18,b[1])],.026,BR,5);tube([(a[0],DK+.82,a[1]),(m[0],DK+.18,m[1])],.022,BR,5);tube([(m[0],DK+.18,m[1]),(b[0],DK+.82,b[1])],.022,BR,5)
    tp=[(-2.86,2.86),(.1,2.88),(2.86,2.86),(2.86,.3)]
    for x,z in tp:tube([(x,DK+.9,z),(x+.03,DK+1.6,z),(x,DK+2.2,z)],[.05,.045,.035],BR,6,rough=.2)
    for a,b in zip(tp,tp[1:]):
        c=curve([(a[0],DK+2.15,a[1]),((a[0]+b[0])/2,DK+1.80,(a[1]+b[1])/2),(b[0],DK+2.15,b[1])],4);tube(c,.012,IRON,4,caps=False)
        for k in range(1,len(c)-1):p=c[k];tube([(p.x,p.y-.02,p.z),(p.x,p.y-.08,p.z),(p.x,p.y-.15,p.z)],[.02,.05,.012],GLASS,6);[S.__setitem__(f,1) for f in range(len(F)-14,len(F))]
        L.append([round(c[4].x,2),round(c[4].y-.1,2),round(c[4].z,2)])
    for x in(-1.55,-.95):tube([(x,DK-.3,1.5),(x,.62,1.5)],.018,ROPE,4,caps=False)
    beam((-1.68,.58,1.5),(-.82,.58,1.5),.24,.05,WARM)
    tube([(2.3,DK,.9),(2.3,DK+.42,.9)],[.25,.21],BARK,10,rough=.12);tube([(2.3,DK+.42,.9),(2.3,DK+.45,.9)],.215,(.50,.36,.21),10);tube([(2.32,DK+.45,.95),(2.32,DK+.56,.95)],[.05,.06],BONE,7)
    for x,z,h in((2.35,-2.2,.34),(2.1,-2.3,.24),(2.5,-1.95,.2)):tube([(x,DK,z),(x,DK+h,z)],[.035,.025],BONE,6);tube([(x,DK+h-.02,z),(x,DK+h+.05,z),(x,DK+h+.12,z)],[h*.42,h*.30,.02],RED,9)
    return L
# ----- cabins. Front wall at z .62, a real doorway, windows, and a roof of its own
Z0,Z1=-2.2,.62
def holes_cut(cut,m,w,holes):
    for c,a,b,h in holes:
        if abs(m-c)<h+w*.3:
            n=[]
            for y0,y1 in cut:n+=[(y0,min(y1,a)),(max(y0,b),y1)]
            cut=[s for s in n if s[1]-s[0]>.06]
    return cut
def wall(p,q,holes,top,cols,cr=True):   # upright planks from p to q; top(x,z) = how high
    L=math.hypot(q[0]-p[0],q[1]-p[1]);t=0;dx,dz=(q[0]-p[0])/L,(q[1]-p[1])/L
    while t<L-.02:
        w=min(u(.19,.29),L-t)
        for c,a,b,h in holes:   # a plank ends where an opening begins
            for e in(c-h,c+h):
                if t+.05<e<t+w-.02:w=e-t
        m=t+w/2;xx,zz=p[0]+dx*m,p[1]+dz*m
        for y0,y1 in holes_cut([(DK,top(xx,zz))],m,0,holes):beam((xx,y0,zz),(xx,y1,zz),w-.002,.075,cols[int(R.random()*len(cols))],up=(-dz,0,dx),cr=cr,vary=.2,j=.007)
        t+=w
def rwin(c,r,w,nrm,L=None,n=10,col=WARM,cross=True):   # round window facing nrm
    N=V3((nrm[0],0,nrm[1])).normalized();s=V3((-N.z,0,N.x));c=V3(c);f=lambda a,q,o=0:tuple(c+s*(math.cos(a)*q)+V3((0,math.sin(a)*q,0))+N*o)
    for i in range(n):a,b=i/n*math.tau,(i+1)/n*math.tau;beam(f(a,r),f(b,r),.15,w,col,up=tuple(N),cr=True,j=.004)
    g=[crook(f(i/n*math.tau,r)) for i in range(n)];quad(g,GLASS,[(0,0,0)]*n,1)
    if cross:
        for k in(0,math.pi/2):beam(f(k,r),f(k+math.pi,r),.045,.10,DARK,up=tuple(N),cr=True,j=.002)
    if L is not None:q=V3(crook(f(0,0,.12)));L.append([round(q.x,2),round(q.y,2),round(q.z,2)])
def swin(c,hw,hh,nrm,L=None,col=WARM):   # square window with a sill box
    N=V3((nrm[0],0,nrm[1])).normalized();s=V3((-N.z,0,N.x));c=V3(c);f=lambda a,b,o=0:tuple(c+s*a+V3((0,b,0))+N*o)
    quad([crook(p) for p in(f(-hw,-hh),f(hw,-hh),f(hw,hh),f(-hw,hh))],GLASS,[(0,0,0)]*4,1)
    for a,b in(((-hw-.05,-hh),(hw+.05,-hh)),((-hw-.05,hh),(hw+.05,hh)),((-hw,-hh),(-hw,hh)),((hw,-hh),(hw,hh))):beam(f(*a),f(*b),.09,.13,col,up=tuple(N),cr=True,j=.004)
    beam(f(0,-hh),f(0,hh),.04,.10,DARK,up=tuple(N),cr=True,j=.002);beam(f(-hw,0),f(hw,0),.04,.10,DARK,up=tuple(N),cr=True,j=.002)
    beam(f(-hw-.06,-hh-.10,.13),f(hw+.06,-hh-.10,.13),.2,.14,col,cr=True)
    for i in range(5):k=-hw+.05+i*(2*hw-.1)/4;tube([f(k,-hh-.05,.13),f(k+u(-.03,.03),-hh+u(.10,.18),.16)],[.045,.015],LEAFG,5,cr=True,caps=False);tube([f(k,-hh+.10,.15),f(k,-hh+.17,.15)],[.03,.05],R.choice([(.78,.30,.22),(.85,.62,.18),(.80,.74,.62)]),5,cr=True)
    if L is not None:q=V3(crook(f(0,0,.12)));L.append([round(q.x,2),round(q.y,2),round(q.z,2)])
def doorframe(dx,w,h,col,arch=False):
    for s in(-1,1):beam((dx+s*(w/2+.05),DK,Z1+.03),(dx+s*(w/2+.05),DK+h,Z1+.03),.12,.15,col,cr=True)
    if arch:
        for i in range(6):a,b=math.pi*i/6,math.pi*(i+1)/6;r=w/2+.05;beam((dx+math.cos(a)*r,DK+h+math.sin(a)*r*.55,Z1+.03),(dx+math.cos(b)*r,DK+h+math.sin(b)*r*.55,Z1+.03),.15,.12,col,up=(0,0,1),cr=True,j=.004)
    else:beam((dx-w/2-.18,DK+h+.05,Z1+.03),(dx+w/2+.18,DK+h+.05,Z1+.03),.15,.16,col,cr=True)
    beam((dx-w/2,DK+.02,Z1+.03),(dx+w/2,DK+.02,Z1+.03),.18,.05,DARK,cr=True)
def door(i,dx,w,h,col,deco,arch=False):   # its own piece: hangs on the left post, opens inward
    piece('door_%d'%i);n=4;hx=dx-w/2
    for k in range(n):x=hx+w*(k+.5)/n;t=h-.03+(math.sin(math.pi*(k+.5)/n)*w*.27 if arch else 0);beam((x,DK+.05,Z1),(x,DK+t,Z1),w/n-.008,.06,col,up=(0,0,1),cr=True,vary=.14,j=.004)
    for y in(.38,h-.42):
        for s in(-.04,.04):beam((hx+.02,DK+y,Z1+s),(hx+w-.06,DK+y,Z1+s),.07,.025,IRON,up=(0,0,1),cr=True,j=.002)
    for s in(-1,1):tube([(hx+w-.13,DK+.98,Z1+.03*s),(hx+w-.13,DK+.98,Z1+.10*s)],.035,GOLD,6,cr=True)
    y=DK+h-.18-(.0 if not arch else .02);c=(hx+w/2,DK+1.40,Z1)
    if deco=='heart':
        for s in(-1,1):tube([(c[0]+s*.05,c[1]+.03,Z1+.028),(c[0]+s*.05,c[1]+.03,Z1+.045)],.065,RED,8,cr=True)
        quad([crook(p) for p in((c[0]-.105,c[1]+.005,Z1+.045),(c[0],c[1]-.13,Z1+.045),(c[0]+.105,c[1]+.005,Z1+.045))],RED,[(0,0,0)]*3)
    else:
        q=[crook((c[0]+math.cos(a/8*6.283)*.12,c[1]+math.sin(a/8*6.283)*.12,Z1+.034)) for a in range(8)];quad(q,GLASS,[(0,0,0)]*8,1);quad([(a,b,z-.068) for a,b,z in q],GLASS,[(0,0,0)]*8,1)
        for a in range(8):p,p2=a/8*6.283,(a+1)/8*6.283;beam((c[0]+math.cos(p)*.13,c[1]+math.sin(p)*.13,Z1),(c[0]+math.cos(p2)*.13,c[1]+math.sin(p2)*.13,Z1),.10,.035,DARK,up=(0,0,1),cr=True,j=.002)
    NOW['piv']=crook((hx,DK,Z1))
def shingles(top,dn,nr,SL,rows,zs,cols,over=1.45,thick=.045):   # courses from the ridge down, along z
    q=[top+V3((0,0,zs[0]+.06)),top+V3((0,0,zs[1]-.06)),top+dn*(SL-.05)+V3((0,0,zs[1]-.06)),top+dn*(SL-.05)+V3((0,0,zs[0]+.06))];quad([crook(tuple(p)) for p in q],DARK,[(p.z,p.x*3,0) for p in q])
    for r in range(rows):
        t1=(r+1)/rows*SL+u(-.01,.01);t0=max(0,t1-SL/rows*over);z=zs[0]-(.12 if r%2 else 0)
        while z<zs[1]:
            w=u(.26,.42);za,zb=max(z,zs[0]-.03),min(z+w-.015,zs[1]+.03);z+=w
            if zb-za<.05:continue
            zm=(za+zb)/2;k=u(-.035,.045);A=top+dn*t0+nr*.045+V3((0,0,zm));B=top+dn*(t1+k)+nr*(.105+u(-.01,.02))+V3((0,0,zm));beam(tuple(A),tuple(B),zb-za,thick,R.choice(cols),up=tuple(nr),cr=True,vary=.18,j=.010)
def pipe(x,z,y0,y1):
    tube([(x,y0,z),(x-.02,(y0+y1)/2+.1,z),(x+.03,y1,z+.03)],.095,IRON,8,cr=True);tube([(x+.03,y1+.04,z+.03),(x+.03,y1+.08,z+.03),(x+.04,y1+.24,z+.03)],[.17,.17,.02],IRON,8,cr=True)
def cab_gable():
    CR[:]=[.045,.02,-.06,.02];X0,X1=-2.45,.62;EV,RG=DK+2.0,DK+3.25;cx=(X0+X1)/2;W=(X1-X0)/2;L=[];top=lambda x,z:RG-(RG-EV)*abs(x-cx)/W-.05;dx=-1.62
    piece('cab_0');cs=[WOOD,WOOD,GREY,(.33,.215,.125)];wall((X0,Z1),(X1,Z1),[(dx-X0,DK-.1,DK+1.9,.47),(2.25,DK+.72,DK+1.52,.36),(W,DK+2.25,DK+2.75,.2)],top,cs);wall((X1,Z0),(X0,Z0),[(1.5,DK+.95,DK+1.65,.33)],top,cs);wall((X0,Z0),(X0,Z1),[(1.7,DK+.82,DK+1.52,.42)],lambda x,z:EV,cs);wall((X1,Z1),(X1,Z0),[],lambda x,z:EV,cs)
    for x,z in((X0,Z0),(X1,Z0),(X0,Z1),(X1,Z1)):beam((x,DK,z),(x,EV,z),.17,.17,DARK,cr=True)
    rwin((X0+2.25,DK+1.12,Z1),.38,.12,(0,1),L);rwin((cx,DK+2.5,Z1),.21,.10,(0,1),L,8);rwin((X1-1.5,DK+1.3,Z0),.34,.12,(0,-1),L);swin((X0,DK+1.17,Z0+1.7),.38,.33,(-1,0),L);doorframe(dx,.94,1.9,WARM)
    zs=(Z0-.42,Z1+.45);SL=math.hypot(W+.38,(RG-EV)*(W+.38)/W)
    for sd in(-1,1):shingles(V3((cx,RG,0)),V3((sd*W,-(RG-EV),0)).normalized(),V3((sd*(RG-EV),W,0)).normalized(),SL,8,zs,SHIN)
    for i in range(9):z=zs[0]+(zs[1]-zs[0])*i/8.99;beam((cx,RG+.11,z-.03),(cx,RG+.13,z+.42 if i<8 else zs[1]+.04),.30,.06,SHIN[i%5],cr=True)
    for z in(zs[0]+.03,zs[1]-.03):
        for sd in(-1,1):beam((cx,RG-.02,z),(cx+sd*(W+.40),RG-.02-(RG-EV)*(W+.40)/W,z),.07,.17,WARM,cr=True)
    pipe(-2.0,-1.7,EV+.15,RG+.45);lantern(-.86,DK+1.45,Z1+.36,.25,L=L);door(0,dx,.94,1.9,TEAL,'window');return dict(d=dx,rect=[X0,X1,Z0,Z1],w=L)
def cab_hat():   # round hut under a bent witch's hat
    CR[:]=[.02,.03,0,.02];c=(-.86,-.80);RR=1.70;EV=DK+2.0;L=[];PL=[(.150,.135,.215),(.185,.150,.245),(.115,.130,.190),(.215,.165,.235),(.130,.170,.205)];dx=c[0];n=9;piece('cab_1');cs=[CREAM,(.50,.41,.28),(.60,.52,.38)]
    a0=math.asin(.62/RR);an=[math.pi/2+a0+(math.tau-2*a0)*i/n for i in range(n+1)];pt=lambda a,r=RR:(c[0]+math.cos(a)*r,c[1]+math.sin(a)*r);front=c[1]+math.cos(a0)*RR
    for i in range(n):
        p,q=pt(an[i]),pt(an[i+1]);m=((p[0]+q[0])/2,(p[1]+q[1])/2);ln=math.hypot(q[0]-p[0],q[1]-p[1]);nr=(m[0]-c[0],m[1]-c[1]);W_=i in(1,3,5,7)
        wall(p,q,[(ln/2,DK+.92,DK+1.52,.29)] if W_ else [],lambda x,z:EV+.05,cs)
        if W_:rwin((m[0],DK+1.22,m[1]),.31,.11,nr,L,9,(.26,.15,.085))
        beam((p[0],DK,p[1]),(p[0],EV,p[1]),.15,.15,DARK,cr=True)
        beam((p[0],DK+.55,p[1]),(q[0],DK+.55,q[1]),.10,.10,DARK,cr=True)
    p,q=pt(an[-1]),pt(an[0]);beam((q[0],DK,q[1]),(q[0],EV,q[1]),.15,.15,DARK,cr=True)
    # the porch box that carries the door out to the common front line
    for s in(-1,1):wall((dx+s*.60,front-.05),(dx+s*.60,Z1),[],lambda x,z:DK+2.12,cs)
    wall((dx-.62,Z1),(dx+.62,Z1),[(.62,DK-.1,DK+1.86,.47)],lambda x,z:DK+2.45-abs(x-dx)*.62,cs);doorframe(dx,.94,1.78,(.26,.15,.085),True)
    for s in(-1,1):shingles(V3((dx,DK+2.62,0)),V3((s,-.72,0)).normalized(),V3((s*.72,1,0)).normalized(),1.02,3,(front-.35,Z1+.32),PL)
    H=3.4;hat=lambda t:(c[0]+.75*t*t*t,EV+H*t,c[1]-.15*t*t);rad=lambda t:(RR+.52)*(1-t)**1.18+.05+.10*math.sin(t*9)*(1-t)
    N=11;K=18
    for k in range(N):
        t0,t1=k/N,min(1,(k+1.45)/N);A,B=V3(hat(t1)),V3(hat(t0));r1,r0=rad(t1),rad(t0)+.05;m=max(5,int(r0*7));o=u(0,1)
        for i in range(m):
            a=(i+o)/m*math.tau;d=V3((math.cos(a),0,math.sin(a)));w=math.tau*r0/m;p0=A+d*r1;p1=B+d*(r0+u(-.03,.04))-V3((0,.08 if k==0 else .02,0));beam(tuple(p0),tuple(p1),w*.99,.05,R.choice(PL),up=tuple((d+V3((0,.5,0))).normalized()),cr=True,vary=.2,j=.010,taper=1.0)
        A,B=V3(hat(min(1,(k+1)/N))),V3(hat(k/N));r1,r0=rad(min(1,(k+1)/N))-.05,rad(k/N)-.04
        for i in range(12):a,b=i/12*math.tau,(i+1)/12*math.tau;f=lambda O,r,a:crook(tuple(O+V3((math.cos(a),0,math.sin(a)))*max(.01,r)));quad([f(B,r0,a),f(B,r0,b),f(A,r1,b),f(A,r1,a)],DARK,[(0,0,0)]*4)
    tp=hat(1);tube([(tp[0]-.03,tp[1]-.1,tp[2]),(tp[0]+.20,tp[1]+.10,tp[2]),(tp[0]+.42,tp[1]-.02,tp[2])],[.11,.07,.03],PL[1],7,cr=True);lantern(tp[0]+.42,tp[1]-.62,tp[2],.22,.8,L)
    pipe(-.05,-1.55,EV+.5,EV+1.9);lantern(dx,DK+1.98,Z1+.30,.0,.8,L);door(1,dx,.94,1.78,(.30,.095,.12),'window',True);return dict(d=dx,ring=[c[0],c[1],RR],w=L,porch=[dx-.60,dx+.60,front-.1,Z1])
def cab_aframe():   # one steep roof down to the deck
    CR[:]=[.0,.02,-.04,.015];cx=-.92;W=1.98;RG=DK+3.85;L=[];MO=[(.165,.190,.070),(.215,.215,.085),(.260,.190,.085),(.140,.165,.075),(.300,.225,.110)];top=lambda x,z:RG-3.85*abs(x-cx)/W-.06;piece('cab_2');cs=[(.40,.23,.11),(.45,.27,.13),(.36,.205,.10)]
    wall((cx-W,Z1),(cx+W,Z1),[(W,DK-.1,DK+1.9,.47),(W-.93,DK+.55,DK+1.05,.20),(W+.93,DK+.55,DK+1.05,.20),(W,DK+2.18,DK+2.98,.40)],top,cs);wall((cx+W,Z0),(cx-W,Z0),[(W,DK+.95,DK+1.75,.37)],top,cs)
    q=[(cx-.42,DK+2.16,Z1),(cx+.42,DK+2.16,Z1),(cx+.42,DK+2.55,Z1),(cx,DK+3.15,Z1),(cx-.42,DK+2.55,Z1)];quad([crook(p) for p in q],GLASS,[(0,0,0)]*5,1);L.append([cx,DK+2.6,Z1+.12])
    for a,b in zip(q,q[1:]+q[:1]):beam(a,b,.14,.10,WARM,up=(0,0,1),cr=True,j=.004)
    beam((cx,DK+2.16,Z1),(cx,DK+3.12,Z1),.10,.045,DARK,up=(0,0,1),cr=True)
    for s in(-1,1):rwin((cx+s*.93,DK+.80,Z1),.21,.08,(0,1),L,8)
    rwin((cx,DK+1.35,Z0),.38,.12,(0,-1),L);doorframe(cx,.94,1.9,WARM);zs=(Z0-.30,Z1+.62);SL=math.hypot(W+.12,3.85*(W+.12)/W)
    for sd in(-1,1):shingles(V3((cx,RG,0)),V3((sd*W,-3.85,0)).normalized(),V3((sd*3.85,W,0)).normalized(),SL,11,zs,MO,1.4,.05)
    for i in range(9):z=zs[0]+(zs[1]-zs[0])*i/8.99;beam((cx,RG+.13,z-.03),(cx,RG+.15,z+.42 if i<8 else zs[1]+.04),.26,.07,MO[i%5],cr=True)
    for z in(zs[0]+.03,zs[1]-.03):
        for sd in(-1,1):beam((cx-sd*.17,RG+.36,z),(cx+sd*(W+.14),RG-3.85*(W+.14)/W,z),.09,.19,(.27,.15,.08),cr=True)
    for sd in(-1,1):   # antlers of driftwood on the gable
        tube(curve([(cx,RG+.05,zs[1]+.04),(cx+sd*.30,RG+.42,zs[1]+.08),(cx+sd*.62,RG+.60,zs[1]+.04)],3),lin(.055,.02,7),BONE,6,cr=True);tube([(cx+sd*.30,RG+.42,zs[1]+.08),(cx+sd*.36,RG+.72,zs[1]+.08)],[.035,.012],BONE,5,cr=True)
    pipe(.12,-.85,DK+1.3,RG+.1);lantern(cx-.75,DK+1.50,Z1+.36,.32,L=L);door(2,cx,.94,1.9,(.62,.37,.08),'heart');return dict(d=cx,rect=[cx-1.55,cx+1.55,Z0,Z1],w=L,low=1)
def cab_burrow():   # logs, a round front and a meadow on the roof
    CR[:]=[.0,.015,-.05,.01];X0,X1=-2.45,.62;cx=(X0+X1)/2;W=(X1-X0)/2;EV=DK+1.45;HH=1.55;L=[];dx=-1.58;top=lambda x,z:EV+HH*math.sqrt(max(0,1-((x-cx)/(W+.02))**2))-.04;piece('cab_3');cs=[(.44,.33,.20),(.50,.39,.25),(.38,.28,.17)];LG=(.250,.155,.090)
    wall((X0,Z1),(X1,Z1),[(dx-X0,DK-.1,DK+1.9,.47),(2.18,DK+.65,DK+1.55,.42)],top,cs);wall((X1,Z0),(X0,Z0),[(W,DK+.95,DK+1.65,.33)],top,cs)
    for x in(X0,X1):
        for k in range(7):y=DK+.11+k*.215;tube([(x,y,Z0-.18+u(-.05,.05)),(x,y,Z1+.18+u(-.05,.05))],.115,LG,8,cr=True,vary=.18)
    rwin((X0+2.18,DK+1.10,Z1),.45,.14,(0,1),L,12);rwin((cx,DK+1.3,Z0),.34,.12,(0,-1),L);doorframe(dx,.94,1.72,(.23,.13,.07),True)
    m=12;f=lambda a,r,z:(cx+math.cos(a)*(W+.18+r),EV-.05+math.sin(a)*(HH+.18+r),z);zs=lin(Z0-.32,Z1+.42,8);rn=[[u(-.06,.07) for _ in range(9)] for _ in range(m+1)]
    for i in range(m):
        a,b=math.pi*i/m,math.pi*(i+1)/m
        for k in range(7):quad([crook(f(a,.06+rn[i][k],zs[k])),crook(f(b,.06+rn[i+1][k],zs[k])),crook(f(b,.06+rn[i+1][k+1],zs[k+1])),crook(f(a,.06+rn[i][k+1],zs[k+1]))][::-1],R.choice([(.120,.170,.040),(.150,.195,.050),(.180,.200,.060),(.100,.150,.045)]),[(0,0,0)]*4)
        quad([crook(f(a,-.14,zs[0])),crook(f(b,-.14,zs[0])),crook(f(b,-.14,zs[-1])),crook(f(a,-.14,zs[-1]))],DARK,[(0,0,0)]*4)
        for z in(zs[0],zs[-1]):beam(f(a,-.03,z),f(b,-.03,z),.12,.26,(.28,.165,.09),up=(0,0,1),cr=True,j=.004) if 0 else beam(f(a,-.04,z),f(b,-.04,z),.26,.10,(.28,.165,.09),up=(0,0,1),cr=True,j=.004)
    for i in range(46):   # grass and flowers
        a=u(.35,math.pi-.35);z=u(Z0-.2,Z1+.3);p=V3(crook(f(a,.05,z)));d=V3((math.cos(a),1.2,0)).normalized();h=u(.12,.28);fl=i%3==0;tube([tuple(p),tuple(p+d*h*.6+V3((u(-.05,.05),0,u(-.05,.05)))),tuple(p+d*h+V3((u(-.1,.1),0,u(-.1,.1))))],[.05,.03,.008],R.choice([(.20,.27,.06),(.15,.23,.05)]),4,caps=False)
        if fl:q=p+d*(h+.02);tube([tuple(q),tuple(q+d*.05)],[.03,.065],R.choice([(.78,.62,.16),(.74,.70,.60),(.62,.20,.18),(.45,.28,.52)]),6)
    for k in range(5):   # stone chimney
        for a in range(5):b=a/5*6.283+k*.6;y=EV+HH*.55+k*.24;tube([(.02+math.cos(b)*.17,y,-1.65+math.sin(b)*.17),(.02+math.cos(b)*.17,y+.23,-1.65+math.sin(b)*.17)],[.15,.13],STONE,6,cr=True,vary=.25)
    tube([(.02,EV+HH*.55+1.18,-1.65),(.02,EV+HH*.55+1.24,-1.65)],.33,(.22,.21,.19),8,cr=True)
    lantern(-.55,DK+1.72,Z1+.42,.20,L=L);door(3,dx,.94,1.72,(.13,.225,.075),'window',True);return dict(d=dx,rect=[X0,X1,Z0,Z1],w=L)
# ----- insides
def bed(x0,x1,z0,z1,quilt,head='x-'):
    lx,lz=x1-x0,z1-z0;y=DK
    for x in(x0+.05,x1-.05):
        for z in(z0+.05,z1-.05):beam((x,y,z),(x,y+(.78 if (x<x0+.1)==(head=='x-') and head[0]=='x' or (z<z0+.1 and head=='z-') else .52),z),.09,.09,WARM)
    beam((x0,y+.30,(z0+z1)/2),(x1,y+.30,(z0+z1)/2),lz-.04,.12,WOOD);beam((x0+.05,y+.42,(z0+z1)/2),(x1-.05,y+.42,(z0+z1)/2),lz-.10,.15,(.62,.56,.46),j=.02)
    n=5
    if head[0]=='x':
        h=x0 if head=='x-' else x1;s=1 if head=='x-' else -1;beam((h+s*.05,y+.62,z0+.05),(h+s*.05,y+.62,z1-.05),.05,.26,WARM);beam((h+s*.28,y+.55,z0+.14),(h+s*.28,y+.55,z1-.14),.30,.13,BONE,j=.03)
        for i in range(n):a=h+s*(.52+(lx-.55)*i/n);b=h+s*(.52+(lx-.55)*(i+1)/n);beam((a,y+.47,(z0+z1)/2),(b,y+.47,(z0+z1)/2),lz+.02,.14,quilt[i%len(quilt)],j=.012,vary=.05)
    else:
        beam((x0+.05,y+.62,z0+.05),(x1-.05,y+.62,z0+.05),.05,.26,WARM);beam((x0+.14,y+.55,z0+.28),(x1-.14,y+.55,z0+.28),.30,.13,BONE,j=.03)
        for i in range(n):a=z0+.52+(lz-.55)*i/n;b=z0+.52+(lz-.55)*(i+1)/n;beam(((x0+x1)/2,y+.47,a),((x0+x1)/2,y+.47,b),lx+.02,.14,quilt[i%len(quilt)],j=.012,vary=.05)
def stove(x,z,top,f=(0,1)):
    for a,b in((-.18,-.16),(.18,-.16),(-.18,.16),(.18,.16)):beam((x+a,DK,z+b),(x+a,DK+.2,z+b),.05,.05,IRON)
    tube([(x,DK+.18,z),(x,DK+.24,z),(x,DK+.66,z),(x,DK+.70,z)],[.24,.28,.28,.30],IRON,9);tube([(x,DK+.70,z),(x,top,z)],.075,IRON,8)
    fx,fz=x+f[0]*.265,z+f[1]*.265;q=(-f[1],f[0]);quad([(fx+q[0]*a+f[0]*.03,DK+b,fz+q[1]*a+f[1]*.03) for a,b in((-.12,.32),(.12,.32),(.12,.54),(-.12,.54))],(1.,.62,.22),[(0,0,0)]*4,1);tube([(x-.07,DK+.71,z),(x-.07,DK+.80,z),(x-.07,DK+.86,z)],[.09,.10,.04],(.42,.17,.09),8)
def rug(x,z,r,cols):   # rings, each a flat closed disc on the one below
    n=16
    for k,c in enumerate(cols):
        rr=r*(1-k/len(cols));f=lambda i,y:(x+math.cos(i/n*6.283185)*rr*1.15,DK+y,z+math.sin(i/n*6.283185)*rr*.85);y=.018+k*.007;quad([f(i,y) for i in range(n)][::-1],c,[(i*.2,0,0) for i in range(n)]);quad([f(i,.004) for i in range(n)],c,[(i*.2,0,0) for i in range(n)])
        for i in range(n):quad([f(i,.004),f(i+1,.004),f(i+1,y),f(i,y)],c,[(0,0,0)]*4)
def table(x,z,w,d,h=.62):
    beam((x-w/2,DK+h,z),(x+w/2,DK+h,z),d,.05,WARM)
    for a in(-1,1):
        for b in(-1,1):beam((x+a*(w/2-.07),DK,z+b*(d/2-.07)),(x+a*(w/2-.07),DK+h,z+b*(d/2-.07)),.06,.06,WOOD)
def stool(x,z,c=WARM):
    tube([(x,DK+.38,z),(x,DK+.43,z)],.17,c,9)
    for a in range(3):q=a/3*6.283+.4;beam((x+math.cos(q)*.15,DK,z+math.sin(q)*.15),(x+math.cos(q)*.09,DK+.38,z+math.sin(q)*.09),.04,.04,WOOD)
def books(a,b,y,n=9):   # a row of books between two points
    a,b=V3(a),V3(b);d=(b-a);t=0;L=d.length;d.normalize()
    while t<L-.05:
        w=u(.035,.065);h=u(.15,.24)
        if R.random()<.8:p=a+d*(t+w/2);beam((p.x,y,p.z),(p.x+u(-.01,.01),y+h,p.z),w*.94,.15,R.choice([(.34,.09,.07),(.10,.18,.24),(.42,.29,.10),(.14,.20,.09),(.45,.38,.28),(.24,.13,.25)]),up=(-d.z,0,d.x),j=.002)
        t+=w
def shelf(a,b,y,out,n=2,d=.22):
    for k in range(n):yy=y+k*.36;beam((a[0]+out[0]*d/2,yy,a[1]+out[1]*d/2),(b[0]+out[0]*d/2,yy,b[1]+out[1]*d/2),d,.035,WARM);books((a[0]+out[0]*d/2,0,a[1]+out[1]*d/2),(b[0]+out[0]*d/2,0,b[1]+out[1]*d/2),yy+.018) if k==0 else [tube([(p.x,yy+.02,p.z),(p.x,yy+.10,p.z),(p.x,yy+.15,p.z)],[.05,.055,.03],R.choice([(.30,.42,.40),(.55,.30,.12),(.50,.46,.36),(.38,.14,.12)]),7) for p in [V3((a[0]+out[0]*d/2,0,a[1]+out[1]*d/2)).lerp(V3((b[0]+out[0]*d/2,0,b[1]+out[1]*d/2)),t) for t in(.12,.38,.62,.86)]]
def candle(x,y,z,L):tube([(x,y,z),(x,y+.015,z)],.06,GOLD,7);tube([(x,y+.01,z),(x,y+.13,z)],.022,BONE,6);tube([(x,y+.13,z),(x,y+.16,z),(x,y+.21,z)],[.006,.020,.002],GLASS,6);[S.__setitem__(f,1) for f in range(len(F)-14,len(F))]
def pic(p,q,y0,y1,out,cols):   # a painting: hills under a sky
    o=V3((out[0]*.03,0,out[1]*.03));a,b=V3((p[0],0,p[1]))+o,V3((q[0],0,q[1]))+o;f=lambda t,y,k=0:tuple(a.lerp(b,t)+V3((out[0]*k,y,out[1]*k)));quad([f(0,y0),f(1,y0),f(1,y1),f(0,y1)],cols[0],[(0,0,0)]*4);h=y1-y0;quad([f(0,y0,.004),f(1,y0,.004),f(1,y0+h*.35,.004),f(.62,y0+h*.62,.004),f(.35,y0+h*.4,.004),f(0,y0+h*.55,.004)],cols[1],[(0,0,0)]*6)
    for m,n in((f(0,y0),f(1,y0)),(f(0,y1),f(1,y1)),(f(0,y0),f(0,y1)),(f(1,y0),f(1,y1))):beam(m,n,.05,.04,GOLD,up=(out[0],0,out[1]),j=.002)
def floor(col,ring=None,x0=-2.40,x1=.57):   # clean boards of its own
    z=-2.15
    while z<.60:
        w=min(u(.2,.28),.62-z);zz=z+w/2;a,b=x0,x1
        if ring:
            h=ring[2]**2-(abs(zz-ring[1])+w/2)**2
            if h<=0:h=0
            a,b=ring[0]-math.sqrt(h),ring[0]+math.sqrt(h)
            if zz>.2:a,b=ring[0]-.55,ring[0]+.55
        if b-a>.2:beam((a,DK+.003,zz),(b,DK+.003,zz),w-.012,.016,col,vary=.16,j=.003)
        z+=w
def insides():
    # 0 the gable: quilt bed at the back, desk under the round window
    piece('in_0');floor((.36,.215,.115));bed(-1.30,.50,-2.08,-1.22,[(.45,.10,.07),(.62,.46,.20),(.12,.24,.26)],'x+');stove(-2.05,-1.72,DK+2.2);rug(-.95,-.35,.72,[(.36,.09,.06),(.60,.44,.22),(.13,.22,.22),(.55,.40,.20)]);table(.12,.20,.80,.55);stool(-.02,-.35);candle(.36,DK+.645,.15,0);beam((-.15,DK+.65,.22),(.12,DK+.65,.24),.2,.02,BONE);shelf((.55,-1.0),(.55,-.25),DK+1.15,(-1,0));pic((-2.38,.05),(-2.38,-.35),DK+.95,DK+1.25,(1,0),[(.45,.52,.50),(.20,.25,.10)]) if 0 else None
    lantern(-.9,DK+1.36,-1.05,1.0);yield dict(bed=[-.40,-1.65,1,0],f=[[-2.05,-1.72,.30],[-1.0,-1.65,.42],[-.4,-1.65,.42],[.2,-1.65,.42],[.12,.25,.33]],l=[-.9,1.5,-1.05])
    # 1 the hat: cauldron, herbs, a round nest of a bed
    piece('in_1');floor((.30,.20,.13),(-.86,-.80,1.62));bed(-1.62,-.02,-2.24,-1.44,[(.24,.12,.30),(.16,.13,.27),(.55,.42,.16)],'x-');rug(-.86,-.55,.68,[(.17,.12,.27),(.55,.42,.16),(.24,.13,.31)])
    for a in range(3):q=a/3*6.283+.3;beam((.28+math.cos(q)*.22,DK,-.72+math.sin(q)*.22),(.28+math.cos(q)*.20,DK+.2,-.72+math.sin(q)*.20),.05,.05,IRON)
    tube([(.28,DK+.16,-.72),(.28,DK+.24,-.72),(.28,DK+.42,-.72),(.28,DK+.56,-.72),(.28,DK+.60,-.72)],[.12,.24,.29,.25,.28],IRON,10);tube([(.28,DK+.55,-.72),(.28,DK+.565,-.72)],.24,(.16,.42,.20),10);table(-2.02,-.80,.55,.85)
    for k,(z,c) in enumerate(((-1.08,(.20,.42,.44)),(-.90,(.50,.14,.30)),(-.68,(.62,.44,.12)))):tube([(-2.05,DK+.645,z),(-2.05,DK+.70,z),(-2.05,DK+.77,z),(-2.05,DK+.80,z),(-2.05,DK+.88,z)],[.04,.075,.05,.025,.03],c,7)
    candle(-1.88,DK+.645,-.52,0);stool(-1.5,-.12,(.24,.12,.30));ln=curve([(-2.1,DK+1.95,-1.3),(-.86,DK+1.80,-1.5),(.4,DK+1.95,-1.3)],4);tube(ln,.012,ROPE,4,caps=False)
    for p in ln[1:-1]:tube([tuple(p),(p.x,p.y-.10,p.z),(p.x,p.y-.30,p.z)],[.015,.03,.075],R.choice([(.20,.27,.08),(.34,.28,.10),(.30,.18,.32)]),6)
    lantern(-.86,DK+1.36,-1.25,1.2);yield dict(bed=[-.82,-1.84,-1,0],f=[[.28,-.72,.32],[-2.02,-.98,.33],[-2.02,-.62,.33],[-1.3,-1.90,.40],[-.8,-1.90,.40],[-.3,-1.90,.40]],l=[-.86,1.5,-1.25])
    # 2 the A-frame: bed under the back window, maps and gear along the slopes
    piece('in_2');floor((.42,.27,.14),None,-2.8,.95);bed(-1.83,-.01,-2.08,-1.26,[(.17,.23,.08),(.58,.40,.12),(.44,.30,.14)],'x-');stove(.12,-.85,DK+1.6,(-1,0));rug(-.92,-.35,.70,[(.20,.24,.09),(.60,.47,.24),(.50,.28,.10),(.62,.52,.32)]);table(-2.05,-.45,.55,.85,.52);beam((-2.05,DK+.555,-.75),(-2.05,DK+.555,-.20),.42,.012,(.62,.53,.34));quad([(-2.2,DK+.566,-.65),(-1.95,DK+.566,-.60),(-1.9,DK+.566,-.35),(-2.15,DK+.566,-.30)][::-1],(.22,.30,.13),[(0,0,0)]*4);stool(-1.48,-.10);candle(-1.92,DK+.54,-.12,0)
    beam((.22,DK+.18,.10),(.22,DK+.18,.48),.42,.34,(.30,.17,.09));beam((.22,DK+.37,.09),(.22,DK+.37,.49),.44,.06,(.24,.13,.07));beam((.0,DK+.24,.29),(.0,DK+.32,.29),.08,.03,GOLD);tube([(-1.95,DK+.02,.35),(-2.0,DK+.25,.35),(-2.0,DK+.42,.35)],[.17,.18,.10],(.42,.17,.09),8)
    beam((-1.35,DK+2.35,-2.1),(-1.35,DK+2.35,.55),.12,.12,WOOD);beam((-.49,DK+2.35,-2.1),(-.49,DK+2.35,.55),.12,.12,WOOD);lantern(-.92,DK+1.36,-1.05,1.4);yield dict(bed=[-.92,-1.67,-1,0],f=[[.12,-.85,.30],[-2.02,-.65,.33],[-2.02,-.25,.33],[-1.5,-1.68,.42],[-.9,-1.68,.42],[-.35,-1.68,.42],[.2,.28,.26]],l=[-.92,1.5,-1.05])
    # 3 the burrow: hearth, armchair, box bed along the logs
    piece('in_3');floor((.31,.185,.10));bed(-2.30,-1.45,-2.08,-.30,[(.50,.36,.14),(.17,.24,.10),(.56,.50,.38)],'z-');rug(-.65,-.40,.72,[(.44,.30,.12),(.17,.24,.10),(.58,.50,.34)])
    for k in range(4):
        for i in range(4):
            if k<2 and i in(1,2):continue
            tube([(-.42+i*.26,DK+k*.24,-1.92),(-.42+i*.26,DK+k*.24+.235,-1.92)],[.165,.15],STONE,6,vary=.3)
    beam((-.62,DK+1.0,-1.90),(.55,DK+1.0,-1.90),.42,.09,WARM);quad([(-.26,DK+.03,-1.86),(.18,DK+.03,-1.86),(.12,DK+.40,-1.86),(-.04,DK+.46,-1.86),(-.20,DK+.38,-1.86)],(1.,.60,.20),[(0,0,0)]*5,1);tube([(-.25,DK+.06,-1.76),(.15,DK+.08,-1.74)],.05,BARK,6);tube([(-.22,DK+.06,-1.68),(.20,DK+.05,-1.72)],.05,BARK,6);tube([(-.25,DK+1.05,-1.88),(-.25,DK+1.14,-1.88),(-.25,DK+1.22,-1.88)],[.06,.07,.04],(.30,.42,.40),7);candle(.25,DK+1.05,-1.86,0)
    beam((.20,DK+.24,-.95),(.20,DK+.24,-.35),.58,.26,(.36,.15,.09),j=.03);beam((.44,DK+.34,-.95),(.50,DK+.86,-.95),.02,.02,WOOD);beam((.46,DK+.62,-.98),(.46,DK+.62,-.32),.16,.62,(.36,.15,.09),j=.04)
    for z in(-1.0,-.30):beam((-.05,DK+.42,z),(.45,DK+.42,z),.13,.16,(.32,.13,.08),j=.03)
    table(.22,.28,.55,.45,.55);tube([(.22,DK+.575,.28),(.22,DK+.66,.28)],[.08,.12],BONE,8);tube([(.22,DK+.66,.28),(.22,DK+.70,.28)],[.09,.05],(.55,.18,.10),7);shelf((-2.32,-.15),(-2.32,.35),DK+1.0,(1,0));lantern(-.9,DK+1.36,-1.25,1.2);yield dict(bed=[-1.88,-1.2,0,-1],f=[[-1.88,-1.75,.42],[-1.88,-1.2,.42],[-1.88,-.65,.42],[-.3,-1.9,.33],[.2,-1.9,.33],[.25,-.65,.40],[.22,.28,.28]],l=[-.9,1.5,-1.25])
for n,f in(('oak',tree_oak),('maple',tree_maple),('birch',tree_birch),('pine',tree_pine)):piece('tree_%d'%len(META['tree']));META['tree'].append(dict(w=f()))
for f in(deck0,deck1,deck2):piece('deck_%d'%len(META['deck']));META['deck'].append(dict(w=f()))
for f in(cab_gable,cab_hat,cab_aframe,cab_burrow):q=f();d=[p for p in PIECES if p['name'].startswith('door_')][-1];q['p']=[round(v,3) for v in d['piv']];d['off']=d['piv'];META['cab'].append(q)
CR[:]=[0,0,0,0]
for i,q in enumerate(insides()):META['cab'][i]['i']=q
# ===== into Blender
from PIL import Image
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
MT={n:bpy.data.materials.new(n) for n in('wood','glow','leaf_grovekit','leaf_giantkit')}
def shade_all():
    N,M,ramp,mix,out=nodes(MT['wood']);col=N('ShaderNodeVertexColor',layer_name='col').outputs[0];g=N('ShaderNodeAttribute',attribute_name='g').outputs[1];co=N('ShaderNodeTexCoord').outputs[3];ge=N('ShaderNodeNewGeometry');nz=N('ShaderNodeSeparateXYZ',{0:ge.outputs[1]}).outputs[2];hz=N('ShaderNodeSeparateXYZ',{0:ge.outputs[0]}).outputs[2];ins=N('ShaderNodeAttribute',attribute_name='ins').outputs[2]
    st=N('ShaderNodeVectorMath',{0:g,1:(1.1,11,11)},operation='MULTIPLY').outputs[0];gr=N('ShaderNodeTexNoise',{'Vector':st,'Scale':1.6,'Detail':4,'Roughness':.6}).outputs[0];b1=N('ShaderNodeTexNoise',{'Vector':co,'Scale':1.5,'Detail':5}).outputs[0];b2=N('ShaderNodeTexNoise',{'Vector':co,'Scale':6,'Detail':4,'Roughness':.65}).outputs[0]
    k=mix(M('MULTIPLY',ramp(gr,.42,.62),.42),col,mix(1,col,(.42,.38,.36,1),'MULTIPLY'));k=mix(M('MULTIPLY',ramp(b1,.48,.68),.38),k,mix(1,k,(1.55,1.42,1.22,1),'MULTIPLY'));k=mix(M('MULTIPLY',ramp(b2,.55,.70),.30),k,mix(1,k,(.55,.52,.52,1),'MULTIPLY'))
    be=N('ShaderNodeBevel',{'Radius':.03},samples=4).outputs[0];ed=N('ShaderNodeVectorMath',{0:be,1:ge.outputs[1]},operation='DOT_PRODUCT').outputs[1];k=mix(M('MULTIPLY',ramp(M('SUBTRACT',1.0,ed),.015,.12),.42),k,mix(1,k,(1.9,1.75,1.5,1),'MULTIPLY'))
    mo=M('ADD',M('MULTIPLY',nz,.30),M('ADD',b1,M('MULTIPLY',b2,.35)));mo=M('MULTIPLY',M('MULTIPLY',ramp(mo,.90,1.04),.75),M('SUBTRACT',1.0,ins));k=mix(mo,k,mix(ramp(b2,.45,.6),(.105,.135,.030,1),(.21,.21,.045,1)));k=mix(M('MULTIPLY',M('SUBTRACT',1.0,ramp(hz,.0,1.1)),.40),k,(.10,.085,.04,1))
    a=N('ShaderNodeAmbientOcclusion',{'Distance':.8},samples=6).outputs[1];k=mix(1.0,k,N('ShaderNodeCombineColor',{0:M('POWER',a,.70),1:M('POWER',a,.82),2:M('POWER',a,.9)}).outputs[0],'MULTIPLY');out(mix(1.0,k,(1.25,1.25,1.25,1),'MULTIPLY'))
    N,M,ramp,mix,out=nodes(MT['glow']);c=N('ShaderNodeVertexColor',layer_name='col').outputs[0];out(mix(ramp(N('ShaderNodeTexNoise',{'Vector':N('ShaderNodeTexCoord').outputs[3],'Scale':3.5}).outputs[0],.35,.65),c,mix(1,c,(.95,.78,.6,1),'MULTIPLY')))
    for kit in('grovekit','giantkit'):
        N,M,ramp,mix,out=nodes(MT['leaf_'+kit]);im=bpy.data.images.load(os.path.abspath('models/%s_color.webp'%kit));c=N('ShaderNodeTexImage',{0:N('ShaderNodeUVMap',uv_map='src').outputs[0]},image=im).outputs[0];rn=N('ShaderNodeAttribute',attribute_name='rn').outputs[2]
        c=mix(ramp(rn,.0,1.),mix(1,c,(1.10,.82,.86,1),'MULTIPLY'),mix(1,c,(1.18,1.34,.95,1) if kit=='grovekit' else (1.10,1.05,.80,1),'MULTIPLY'));a=N('ShaderNodeAmbientOcclusion',{'Distance':1.1},samples=6).outputs[1];c=mix(1.0,c,N('ShaderNodeCombineColor',{0:M('POWER',a,.42),1:M('POWER',a,.6),2:M('POWER',a,.65)}).outputs[0],'MULTIPLY');out(mix(1.0,c,(1.28,1.28,1.28,1) if kit=='grovekit' else (2.0,1.9,1.7,1),'MULTIPLY'))
shade_all()
KC={}
def clumps(kit,name,test,k,seed=4):
    if name in KC:return KC[name]
    j,b=pg.rd('models/%s.glb'%kit);m={m['name']:m['primitives'][0] for m in j['meshes']}[name];q=m.get('extras',{}).get('q',{})
    def get(K):
        a=pg.arr(j,b,m['attributes'][K]).astype(float);s=q.get(K)
        if s:c=len(s)//2;a=a[:,:c]*np.array(s[c:])+np.array(s[:c])
        return a
    OP,OU=get('POSITION'),get('TEXCOORD_0');OI=pg.arr(j,b,m['indices']).ravel().reshape(-1,3).astype(int);tx=np.asarray(Image.open('models/%s_color.webp'%kit).convert('RGB')).astype(float);uv=OU[OI].mean(1)%1;c=tx[(uv[:,1]*(tx.shape[0]-1)).astype(int),(uv[:,0]*(tx.shape[1]-1)).astype(int)]
    lf=test(c,OP[OI].mean(1));cl=OP[OI].mean(1)[lf];rs=np.random.RandomState(seed);km=cl[rs.choice(len(cl),k,False)]
    for _ in range(40):lb=((cl[:,None]-km[None])**2).sum(2).argmin(1);km=np.array([cl[lb==i].mean(0) if (lb==i).any() else km[i] for i in range(k)])
    dd=np.linalg.norm(cl-km[lb],axis=1);kk=np.array([dd[lb==i].std()*2+dd[lb==i].mean() if (lb==i).any() else 0 for i in range(k)]);lb=np.where(dd>kk[lb],-1,lb);ok=sorted([i for i in range(k) if (lb==i).sum()>150],key=lambda i:-(lb==i).sum()/dd[lb==i].mean()**2)[:7];print(name,'leaves',lf.sum(),[(int((lb==i).sum())) for i in ok],flush=True)
    KC[name]=[(OP,OU,OI[lf][lb==i]) for i in ok];return KC[name]
SRC=dict(oak=('grovekit',lambda c,p:(c[:,0]-c[:,2]>75)&(c[:,0]>105),13),maple_mid=('grovekit',lambda c,p:(c[:,0]>c[:,1]*1.9)&(c[:,0]>70),13),birch_mid=('grovekit',lambda c,p:(c[:,0]>c[:,2]*1.9)&(c[:,1]>c[:,0]*.45)&(p[:,1]>2.5),13),redwood_round=('giantkit',lambda c,p:(c[:,1]>c[:,0]*1.02)&(p[:,1]>5),11))
OBJ=[]
for n_,pc in enumerate(PIECES):
    X=(n_%6)*16-40;Y=(n_//6)*16-20;me=bpy.data.meshes.new(pc['name']);o=pc['off'];me.from_pydata([(a[0],-a[2],a[1]) for a in pc['P']],[],pc['F']);ob=bpy.data.objects.new(pc['name'],me);sc.collection.objects.link(ob);ca=me.color_attributes.new('col','FLOAT_COLOR','CORNER');ga=me.attributes.new('g','FLOAT_VECTOR','CORNER');k=0
    for f,c,g in zip(pc['F'],pc['C'],pc['G']):
        for i in range(len(f)):ca.data[k].color=(*c,1);ga.data[k].vector=g[i];k+=1
    for m in('wood','glow'):me.materials.append(MT[m])
    me.polygons.foreach_set('material_index',pc['S']);iv=me.attributes.new('ins','FLOAT','POINT');iv.data.foreach_set('value',[1. if pc['name'][:3] in('in_',) else 0.]*len(me.vertices))
    bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.0008);bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
    LV=[]
    for n,(src,ps,wd,hk) in enumerate(pc['leaf']):
        kit,test,kk=SRC[src];cs=clumps(kit,src,test,kk);OP,OU,I=cs[(n*3+1)%len(cs)];vi,inv=np.unique(I,return_inverse=True);p=OP[vi];p=p-p.mean(0);s=wd/max(np.ptp(p[:,0]),np.ptp(p[:,2]));a=u(0,6.28);c_,sa=math.cos(a),math.sin(a);p=np.c_[p[:,0]*c_+p[:,2]*sa,p[:,1]*1.08*hk,-p[:,0]*sa+p[:,2]*c_]*s+np.array(ps)
        l_=bpy.data.meshes.new('leaf');l_.from_pydata([(q[0],-q[2],q[1]) for q in p.tolist()],[],inv.reshape(-1,3).tolist());o_=bpy.data.objects.new('leaf',l_);sc.collection.objects.link(o_);l=l_.uv_layers.new(name='src');t=OU[I.ravel()];l.data.foreach_set('uv',np.c_[t[:,0],1-t[:,1]].astype(np.float32).ravel());bm=bmesh.new();bm.from_mesh(l_);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.004);bm.to_mesh(l_);bm.free()
        dc=o_.modifiers.new('d','DECIMATE');dc.ratio=min(1,330/len(l_.polygons));bpy.ops.object.select_all(action='DESELECT');o_.select_set(True);bpy.context.view_layer.objects.active=o_;bpy.ops.object.modifier_apply(modifier='d');l_=o_.data;l_.materials.append(MT['leaf_'+kit]);v=u(0,1);r=l_.attributes.new('rn','FLOAT','POINT');r.data.foreach_set('value',[v]*len(l_.vertices));LV.append(o_)
    bpy.ops.object.select_all(action='DESELECT')
    for q in LV:q.select_set(True)
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    if LV:bpy.ops.object.join()
    bpy.ops.object.shade_smooth_by_angle(angle=.62);ob.data.calc_loop_triangles();pc['ob']=ob;pc['at']=(X,Y,0);OBJ.append(ob);print(pc['name'],len(ob.data.loop_triangles),flush=True)
import json;json.dump(META,open('/tmp/house_meta.json','w'));BY={pc['name']:pc for pc in PIECES}
if PREV:
    c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(c);sc.camera=c;l=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN'));l.data.energy=3.4;l.data.angle=.05;l.rotation_euler=(.75,.15,.6);sc.collection.objects.link(l);w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.60,.68,.74,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
    bpy.ops.mesh.primitive_plane_add(size=80);fm=bpy.data.materials.new('f');fm.use_nodes=True;fm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.22,.24,.09,1);bpy.context.object.data.materials.append(fm);pl=bpy.context.object
    for n,m_ in MT.items():
        tr=m_.node_tree;e=[q for q in tr.nodes if q.type=='EMISSION'][0];o=[q for q in tr.nodes if q.type=='OUTPUT_MATERIAL'][0]
        if n!='glow':b=tr.nodes.new('ShaderNodeBsdfDiffuse');tr.links.new(e.inputs[0].links[0].from_socket,b.inputs[0]);tr.links.new(b.outputs[0],o.inputs[0])
    sc.cycles.samples=14;sc.cycles.use_denoising=True;sc.view_settings.view_transform='Standard'
    def shot(n,show,az,el,d,t,f=38,s=(620,680),clip=None):
        for o in OBJ:o.hide_render=o.name not in show
        a,e_=math.radians(az),math.radians(el);T_=V3((t[0],-t[2],t[1]));c.location=T_+V3((math.sin(a)*math.cos(e_),-math.cos(a)*math.cos(e_),math.sin(e_)))*d;c.rotation_euler=(T_-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=f;c.data.clip_start=clip or .05;sc.render.resolution_x,sc.render.resolution_y=s;sc.render.filepath='/tmp/house_%s.png'%n;bpy.ops.render.render(write_still=True)
    todo=os.environ.get('SHOTS','0123i')
    for i in range(4):
        if str(i) in todo:shot(str(i),['tree_%d'%i,'cab_%d'%i,'door_%d'%i,'deck_%d'%(i%3)],24,14,17.5,(.1,5.1,0))
    if 'i' in todo:
        for i in range(4):shot('i%d'%i,['in_%d'%i,'deck_0'],15,62,7.5,(-.9,DK+.3,-.8),45,(520,480))
    sys.exit()
def bake(names,fn,SZ,marg,smp):
    obs=[BY[n]['ob'] for n in names];im=bpy.data.images.new(fn,SZ,SZ);im.colorspace_settings.name='sRGB'
    for o in OBJ:o.hide_render=o not in obs;o.location=(0,0,0)
    for n in names:BY[n]['ob'].location=BY[n]['at']
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True);l=o.data.uv_layers.new(name='uv');o.data.uv_layers.active=l;l.active_render=True
    bpy.context.view_layer.objects.active=obs[0];bpy.context.view_layer.update();bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=marg,area_weight=.4);bpy.ops.object.mode_set(mode='OBJECT')
    for m_ in MT.values():t=m_.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;m_.node_tree.nodes.active=t
    sc.cycles.samples=smp
    bpy.ops.object.bake(type='EMIT',margin=4);im.filepath_raw='/tmp/%s.png'%fn;im.file_format='PNG';im.save();Image.open('/tmp/%s.png'%fn).convert('RGB').save('models/%s_color.webp'%fn,quality=86,method=5);print('baked',fn,flush=True)
def dump(o,off=(0,0,0)):
    m=o.data;m.calc_loop_triangles();L=np.array([l for t_ in m.loop_triangles for l in t_.loops]);vi=np.array([l.vertex_index for l in m.loops])[L];co=np.array([v.co for v in m.vertices])[vi];uv=np.array([q.uv for q in m.uv_layers['uv'].data])[L];ln=np.array([c.vector for c in m.corner_normals])[L]
    V=np.c_[co[:,0]-off[0],co[:,2]-off[1],-co[:,1]-off[2],ln[:,0],ln[:,2],-ln[:,1],uv[:,0],1-uv[:,1]].round(4);q,i=np.unique(V,axis=0,return_inverse=True);return q.astype(np.float32),i.ravel()
def write(fn,OUT):
    geo=b'';bv=[];acc=[];mm=[]
    def add(a,tg):
        nonlocal geo
        geo+=b'\0'*(-len(geo)%4);bv.append(dict(buffer=0,byteOffset=len(geo),byteLength=a.nbytes,target=tg));geo+=a.tobytes();return len(bv)-1
    for n,(V,I) in OUT:
        K=[]
        for a,ty in((V[:,:3],'VEC3'),(V[:,3:6],'VEC3'),(V[:,6:8],'VEC2')):
            a=np.ascontiguousarray(a);e=dict(bufferView=add(a,34962),componentType=5126,count=len(a),type=ty)
            if not K:e.update(min=a.min(0).tolist(),max=a.max(0).tolist())
            acc.append(e);K.append(len(acc)-1)
        big=len(V)>65535;I=I.astype('<u4' if big else '<u2');acc.append(dict(bufferView=add(I,34963),componentType=5125 if big else 5123,count=I.size,type='SCALAR'));mm.append(dict(name=n,primitives=[dict(attributes=dict(POSITION=K[0],NORMAL=K[1],TEXCOORD_0=K[2]),indices=len(acc)-1,material=0)]));print(n,len(I)//3,len(V),V[:,:3].min(0),V[:,:3].max(0))
    pg.wr('models/%s.glb'%fn,dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(OUT))))],nodes=[dict(mesh=i,name=o[0]) for i,o in enumerate(OUT)],meshes=mm,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(geo))],images=[dict(uri=fn+'_color.webp')],samplers=[dict(magFilter=9729,minFilter=9987)],textures=[dict(source=0,sampler=0)],materials=[dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),doubleSided=True)]),geo);pg.glb('models/%s.glb'%fn)
def far(o,r):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;d=o.modifiers.new('x','DECIMATE');d.ratio=r;d.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='x')
    if len(o.data.polygons)>2800:   # loose leaves can't be merged: fewer of them, each larger
        bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();seen=set();rr=random.Random(5);kill=[]
        for v in bm.verts:
            if v.index in seen:continue
            st=[v];seen.add(v.index);isl=[]
            while st:
                q=st.pop();isl.append(q)
                for e in q.link_edges:
                    w=e.other_vert(q)
                    if w.index not in seen:seen.add(w.index);st.append(w)
            if len(isl)>40 or not all(f.material_index>=2 for w in isl for f in w.link_faces):continue
            if rr.random()<.66:kill+=isl
            else:
                c=sum((w.co for w in isl),V3())/len(isl)
                for w in isl:w.co=c+(w.co-c)*1.6
        bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(o.data);bm.free()
    return dump(o)
trees=[p['name'] for p in PIECES if p['name'].startswith('tree')];rest=[p['name'] for p in PIECES if not p['name'].startswith('tree')]
bake(trees,'htreekit',2048,.0011,10);bake(rest,'housekit',3072,.0007,8)
OT=[];OH=[];GH=[]
for n in trees+rest:
    o=BY[n]['ob'];T=OT if n in trees else OH;T.append((n,dump(o,BY[n]['off'])))
    if n[:3] not in('in_','doo'):q=far(o,.24);T.append((n+'_far',q));GH.append((n,q)) if n in('deck_0','cab_0','tree_0') else None
V=[];I=[];c=0
for n,(v,i) in GH:V.append(v);I.append(i+c);c+=len(v)
OH.append(('yard_treehouse',(np.vstack(V),np.concatenate(I))));write('htreekit',OT);write('housekit',OH)
import fillsheet;[fillsheet.do(k,True) for k in('housekit','htreekit')];print('ALL DONE')
