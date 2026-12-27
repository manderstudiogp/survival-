"""Ground cabins from parts (Dec 27 d): 4 bodies (logs, stone and thatch, timber and slate, an upturned boat) x 3 porches x 3 yards, each body with its own furnished room and door;
and pieces for the trails: rock steps, mossy arches, a log crossing, rope bridge planks and posts. Uses the builders of housekit.py. python3 tools/blender/cabkit.py [prev]"""
import os
_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'housekit.py')).read()
exec(_src[:_src.index("for n,f in(('oak',tree_oak)")])
DK=.45;R.seed(77);Z0,Z1=-2.3,1.9;X0,X1=-2.7,2.7;PLA=(.62,.56,.44);STRAW=[(.50,.36,.14),(.43,.30,.12),(.56,.42,.18),(.38,.27,.11)];SLATE=[(.130,.165,.205),(.105,.135,.175),(.165,.195,.225),(.120,.150,.160)];META=dict(cab=[],porch=[],yard=[])
def cutrow(L,y,holes,pad=0):
    seg=[(0,L)]
    for c,a,b,h in holes:
        if y>a-.05 and y<b+.05:
            n=[]
            for s,e in seg:n+=[(s,min(e,c-h-pad)),(max(s,c+h+pad),e)]
            seg=[q for q in n if q[1]-q[0]>.08]
    return seg
def logwall(p,q,holes,EV,ext=.2):
    L=math.hypot(q[0]-p[0],q[1]-p[1]);d=((q[0]-p[0])/L,(q[1]-p[1])/L);y=DK+.10
    while y<EV:
        for s,e in cutrow(L,y,holes,.03):
            a=s-(ext+u(-.05,.05) if s<=0 else 0);b=e+(ext+u(-.05,.05) if e>=L else 0);tube([(p[0]+d[0]*a,y,p[1]+d[1]*a),(p[0]+d[0]*b,y,p[1]+d[1]*b)],.118,(.255,.158,.092),8,cr=True,vary=.2)
        y+=.212
def stonewall(p,q,holes,EV):   # courses of rough blocks
    L=math.hypot(q[0]-p[0],q[1]-p[1]);d=((q[0]-p[0])/L,(q[1]-p[1])/L);y=DK-.05;r=0
    while y<EV-.02:
        h=min(u(.22,.32),EV-y)
        for s,e in cutrow(L,y+h/2,holes,.0):
            t=s-(u(.0,.18) if r%2 else 0)
            while t<e-.02:
                w=u(.28,.55);a,b=max(t,s),min(t+w,e);t+=w
                if b-a<.05:continue
                m=(a+b)/2;beam((p[0]+d[0]*a,y+h/2,p[1]+d[1]*a),(p[0]+d[0]*b,y+h/2,p[1]+d[1]*b),.24+u(-.03,.05),h-.012,R.choice([STONE,(.36,.34,.29),(.25,.25,.235),(.34,.30,.235)]),cr=True,vary=.16,j=.02)
        y+=h;r+=1
def chimney(x,z,y0,y1,w=.62):
    y=y0
    while y<y1:
        h=u(.20,.28);k=1-.28*(y-y0)/(y1-y0)
        for a,b in((-1,-1),(1,-1),(1,1),(-1,1)):beam((x+a*w*k*.27,y,z+b*w*k*.27),(x+a*w*k*.27+u(-.01,.01),y+h-.01,z+b*w*k*.27),w*k*.53,w*k*.53,R.choice([STONE,(.36,.34,.29),(.25,.25,.235)]),j=.025,vary=.16)
        y+=h
    beam((x,y,z),(x,y+.09,z),w*.95,w*.95,(.22,.21,.19),j=.02);tube([(x-.1,y+.09,z),(x-.1,y+.3,z)],.09,(.42,.17,.09),7);tube([(x+.12,y+.09,z+.03),(x+.12,y+.24,z+.03)],.075,(.42,.17,.09),7)
def gables(W,EV,RG,zs,cols,rows,over=1.45,thick=.045,barge=WARM,sag=True):
    SL=math.hypot(W+.45,(RG-EV)*(W+.45)/W);cx=(X0+X1)/2
    for sd in(-1,1):shingles(V3((cx,RG,0)),V3((sd*W,-(RG-EV),0)).normalized(),V3((sd*(RG-EV),W,0)).normalized(),SL,rows,zs,cols,over,thick)
    n=11
    for i in range(n):z=zs[0]+(zs[1]-zs[0])*i/n;beam((cx,RG+.11,z-.03),(cx,RG+.13,z+(zs[1]-zs[0])/n+.03),.32,.07,cols[i%len(cols)],cr=True)
    for z in(zs[0]+.03,zs[1]-.03):
        for sd in(-1,1):beam((cx,RG-.02,z),(cx+sd*(W+.46),RG-.02-(RG-EV)*(W+.46)/W,z),.07,.19,barge,cr=True)
FR=lambda x:x-X0   # along the front wall
def body0():   # logs and shingles, a stone chimney outside
    CR[:]=[.015,.01,-.05,.01];EV,RG=DK+2.15,DK+3.75;W=(X1-X0)/2;L=[];top=lambda x,z:RG-(RG-EV)*abs(x)/W-.05;dx=-.9;piece('body_0')
    logwall((X0,Z1),(X1,Z1),[(FR(dx),DK-.2,DK+1.95,.50),(FR(1.35),DK+.8,DK+1.6,.50)],EV);logwall((X0,Z0),(X1,Z0),[(FR(.2),DK+.95,DK+1.6,.45)],EV);logwall((X0,Z0),(X0,Z1),[(2.1,DK+.85,DK+1.55,.45)],EV);logwall((X1,Z0),(X1,Z1),[(3.2,DK+.85,DK+1.55,.42)],EV)
    for z in(Z0,Z1):
        x=X0+.05
        while x<X1-.05:w=u(.2,.3);h=top(x+w/2,z);beam((x+w/2,EV-.03,z),(x+w/2,h,z),w-.004,.08,R.choice([WOOD,GREY,(.33,.215,.125)]),up=(1,0,0) if 0 else (0,0,1),cr=True,vary=.2,j=.006) if h>EV+.05 else None;x+=w
    swin((1.35,DK+1.2,Z1),.44,.38,(0,1),L);swin((.2,DK+1.28,Z0),.39,.31,(0,-1),L);swin((X0,DK+1.2,Z0+2.1),.39,.33,(-1,0),L);swin((X1,DK+1.2,Z0+3.2),.36,.33,(1,0),L);rwin((0,DK+2.85,Z1+.03),.27,.11,(0,1),L,9);doorframe(dx,1.0,1.95,WARM)
    gables(W,EV,RG,(Z0-.45,Z1+.75),SHIN,9);chimney(X1+.35,-.7,-.6,RG+.45,.95);lantern(dx+.85,DK+1.55,Z1+.42,.35,L=L);door(0,dx,1.0,1.95,(.38,.075,.05),'window');return dict(d=dx,w=L)
def body1():   # stone walls, deep thatch, roses by the door
    CR[:]=[0,.0,-.12,.0];EV,RG=DK+1.95,DK+4.1;W=(X1-X0)/2;L=[];top=lambda x,z:RG-(RG-EV)*abs(x)/W-.10;dx=.0;piece('body_1')
    stonewall((X0,Z1),(X1,Z1),[(FR(dx),DK-.2,DK+1.92,.50),(FR(-1.6),DK+.75,DK+1.55,.42),(FR(1.6),DK+.75,DK+1.55,.42)],EV);stonewall((X1,Z0),(X0,Z0),[(FR(.0),DK+.9,DK+1.6,.45)],EV);stonewall((X0,Z0),(X0,Z1),[(2.1,DK+.85,DK+1.55,.42)],EV);stonewall((X1,Z1),(X1,Z0),[(2.1,DK+.85,DK+1.55,.42)],EV)
    for z in(Z0,Z1):
        x=X0+.05
        while x<X1-.05:w=u(.22,.32);h=top(x+w/2,z);beam((x+w/2,EV-.03,z),(x+w/2,h,z),w-.004,.10,PLA,up=(0,0,1),cr=True,vary=.08,j=.006) if h>EV+.05 else None;x+=w
        for a,b in(((X0,EV),(X1,EV)),((0,EV),(0,RG-.3)),((-1.35,EV),(0,EV+1.05)),((1.35,EV),(0,EV+1.05))):s=.06 if z==Z1 else -.06;beam((a[0],a[1],z+s),(b[0],b[1],z+s),.13,.07,DARK,up=(0,0,1),cr=True)
    for x,z,n in((-1.6,Z1,(0,1)),(1.6,Z1,(0,1)),(0,Z0,(0,-1)),(X0,-.2,(-1,0)),(X1,-.2,(1,0))):swin((x,DK+1.17,z),.36,.34,n,L,(.13,.27,.30))
    rwin((0,DK+2.75,Z1+.03),.22,.10,(0,1),L,8);doorframe(dx,1.0,1.75,(.30,.18,.10),True);gables(W,EV,RG,(Z0-.5,Z1+.55),STRAW,5,1.9,.15,(.42,.30,.13))
    for s in(-1,1):   # climbing roses
        c=curve([(dx+s*.78,DK-.4,Z1+.22),(dx+s*.70,DK+.9,Z1+.2),(dx+s*.62,DK+1.75,Z1+.2),(dx+s*.15,DK+2.2,Z1+.22)],4);tube(c,.03,(.18,.12,.06),5)
        for p in c[1:]:
            for k in range(3):q=p+V3((u(-.16,.16),u(-.1,.1),u(.0,.1)));tube([tuple(q),tuple(q+V3((0,.05,.03)))],[.09,.03],LEAFG,5);tube([tuple(q+V3((u(-.05,.05),.05,.07))),tuple(q+V3((0,.07,.12)))],[.05,.035],R.choice([(.70,.13,.16),(.78,.40,.38),(.75,.68,.58)]),6) if k<2 else None
    chimney(-1.5,-1.55,EV+.7,RG+.75,.72);lantern(.85,DK+1.35,Z1+.32,.12,L=L);door(1,dx,1.0,1.75,(.12,.25,.30),'heart',True);return dict(d=dx,w=L)
def body2():   # white walls in a dark frame, tall slate roof with a dormer
    CR[:]=[.02,.015,-.03,.015];EV,RG=DK+2.35,DK+5.0;W=(X1-X0)/2;L=[];top=lambda x,z:RG-(RG-EV)*abs(x)/W-.05;dx=1.3;piece('body_2');cs=[PLA,(.58,.52,.40)]
    fh=[(FR(dx),DK-.2,DK+1.95,.50),(FR(-1.1),DK+.75,DK+1.65,.55),(FR(0),DK+3.0,DK+3.8,.36)];wall((X0,Z1),(X1,Z1),fh,top,cs);wall((X1,Z0),(X0,Z0),[(FR(0),DK+.95,DK+1.65,.42)],top,cs);wall((X0,Z0),(X0,Z1),[(2.1,DK+.85,DK+1.6,.42)],lambda x,z:EV,cs);wall((X1,Z1),(X1,Z0),[(2.9,DK+.85,DK+1.6,.42)],lambda x,z:EV,cs)
    T=(.105,.068,.045)
    for x in(X0,X1):
        for z in(Z0,Z1):beam((x,DK-.1,z),(x,EV,z),.21,.21,T,cr=True)
        for y in(DK+.05,EV-.05,DK+.66):beam((x+(.05 if x>0 else -.05),y,Z0),(x+(.05 if x>0 else -.05),y,Z1),.12,.13,T,cr=True)
    for z,s in((Z0,-.05),(Z1,.05)):
        for y in(EV,DK+.05):beam((X0,y,z+s),(X1,y,z+s),.14,.16,T,cr=True) if y>1 else None
        for a,b in(((X0,DK+.66),(dx-.62,DK+.66)),((-2.2,EV),(-1.0,EV+1.45)),((2.2,EV),(1.0,EV+1.45)),((0,EV+1.62),(0,RG-.2)),((X0,DK+.66),(-1.8,EV)),((.0,DK),(.0,EV)),((-1.15,EV+1.55),(1.15,EV+1.55))):beam((a[0],a[1],z+s),(b[0],b[1],z+s),.12,.08,T,up=(0,0,1),cr=True)
    swin((-1.1,DK+1.2,Z1),.50,.42,(0,1),L,T);swin((0,DK+3.4,Z1),.32,.36,(0,1),L,T);swin((0,DK+1.3,Z0),.38,.32,(0,-1),L,T);swin((X0,DK+1.2,-.2),.38,.34,(-1,0),L,T);swin((X1,DK+1.2,-1.0),.38,.34,(1,0),L,T);doorframe(dx,1.0,1.95,T);gables(W,EV,RG,(Z0-.4,Z1+.6),SLATE,11,barge=T)
    # the dormer on the left slope
    y0=EV+.55;x0=-W*(1-.55/(RG-EV))-.15
    for z in(-.75,.35):beam((x0,y0-.2,z),(x0,y0+.95,z),.1,.1,T);beam((x0,y0+.9,z),(x0+1.05,y0+.9,z),.08,.08,T);quad([(x0,y0-.2,z),(x0,y0+.95,z),(x0+1.05,y0+.95,z),(x0+.1,y0-.2,z)],PLA,[(0,0,0)]*4)
    wall((x0,-.75),(x0,.35),[(.55,0,99,.34)],lambda x,z:y0+.95,cs,False) if 0 else None;swin((x0,y0+.42,-.2),.40,.38,(-1,0),L,T)
    for s in(-1,1):
        for k in range(4):a=k/4;b=(k+1.4)/4;beam((x0+.45,y0+1.62-a*.78,-.2+s*a*.85),(x0+.45,y0+1.62-b*.78+.05,-.2+s*b*.85),1.5,.05,R.choice(SLATE),up=(0,1,s*.9),j=.01)
    pipe(1.7,-1.5,EV+.9,RG+.35);lantern(dx-.85,DK+1.6,Z1+.42,.35,L=L);door(2,dx,1.0,1.95,(.60,.36,.08),'window');return dict(d=dx,w=L)
def body3():   # an old fishing boat turned over on plank walls
    CR[:]=[0,0,0,.02];EV=DK+1.75;L=[];dx=-1.2;cs=[(.115,.225,.235),(.135,.255,.255),(.10,.195,.215)];HB=[(.42,.085,.055),(.36,.070,.045),(.47,.11,.07)];W=(X1-X0)/2;piece('body_3')
    lo,hi=Z0-1.0,Z1+1.15;hb=lambda z:max(.02,1-abs((z-(lo+hi)/2)/((hi-lo)/2))**3.1);hx=lambda t,z:(math.sin(t*1.5708)**.72)*(W+.42)*hb(z)**.75;hy=lambda t,z:EV-.12+2.05*(max(0,math.cos(t*1.5708))**.85)*(.80+.20*hb(z))+.50*abs((z-(lo+hi)/2)/((hi-lo)/2))**3
    top=lambda x,z:next((hy(t/20,z)-.05 for t in range(20) if hx(t/20,z)>=abs(x)),EV-.1)
    wall((X0,Z1),(X1,Z1),[(FR(dx),DK-.2,DK+1.9,.50),(FR(1.1),DK+.72,DK+1.62,.46)],top,cs);wall((X1,Z0),(X0,Z0),[(FR(.0),DK+.9,DK+1.6,.42)],top,cs);wall((X0,Z0),(X0,Z1),[(2.1,DK+.85,DK+1.5,.40)],lambda x,z:EV+.1,cs);wall((X1,Z1),(X1,Z0),[(2.1,DK+.85,DK+1.5,.40)],lambda x,z:EV+.1,cs)
    n,m=11,14
    for sd in(-1,1):
        for i in range(n):   # planks run from bow to stern, each lapped over the next
            t0,t1=i/n,(i+1.12)/n;col=R.choice(HB) if i<n-3 else (.60,.55,.45) if i==n-3 else R.choice([(.12,.20,.23),(.10,.17,.20)])
            for k in range(m):
                za,zb=lo+(hi-lo)*k/m,lo+(hi-lo)*(k+1)/m;f=lambda t,z,o:(sd*(hx(min(1,t),z)+o),hy(min(1,t),z)+o*.6,z);q=[f(t0,za,.03),f(t0,zb,.03),f(t1,zb,.075),f(t1,za,.075)];quad(q if sd<0 else q[::-1],col,[(za,0,i),(zb,0,i),(zb,.2,i),(za,.2,i)]);q=[f(t0,za,-.03),f(t0,zb,-.03),f(t1,zb,-.02),f(t1,za,-.02)];quad(q[::-1] if sd<0 else q,DARK,[(za,0,i),(zb,0,i),(zb,.2,i),(za,.2,i)])
    kc=[(0,hy(0,z)+.06,z) for z in lin(lo,hi,13)]
    for a,b in zip(kc,kc[1:]):beam(a,b,.16,.26,(.30,.19,.11),j=.008)
    beam((0,hy(0,hi)-.75,hi+.02),(0,hy(0,hi)+.25,hi+.02),.14,.16,(.30,.19,.11));beam((0,hy(0,lo)-.75,lo-.02),(0,hy(0,lo)+.25,lo-.02),.14,.16,(.30,.19,.11))
    rwin((1.1,DK+1.17,Z1),.42,.13,(0,1),L,12,(.62,.46,.16));rwin((0,DK+1.25,Z0),.34,.12,(0,-1),L,10,(.62,.46,.16));rwin((X0,DK+1.18,-.2),.33,.12,(-1,0),L,10,(.62,.46,.16));rwin((X1,DK+1.18,-.2),.33,.12,(1,0),L,10,(.62,.46,.16));doorframe(dx,1.0,1.9,(.55,.50,.40))
    tube([(2.2,EV+.3,-1.4),(2.2,EV+1.6,-1.4),(2.35,EV+2.1,-1.35)],.10,IRON,8);tube([(2.35,EV+2.12,-1.35),(2.36,EV+2.3,-1.35)],[.19,.03],IRON,8);an=curve([(2.05,DK+.15,Z1+.16),(2.05,DK+1.0,Z1+.16)],1)
    for p,q in(((2.15,DK+.2,Z1+.14),(2.15,DK+1.15,Z1+.14)),((1.85,DK+1.0,Z1+.14),(2.45,DK+1.0,Z1+.14)),((2.15,DK+.2,Z1+.14),(1.80,DK+.45,Z1+.14)),((2.15,DK+.2,Z1+.14),(2.50,DK+.45,Z1+.14))):tube([p,q],.035,IRON,6)
    lantern(dx+.85,DK+1.42,Z1+.40,.3,L=L);door(3,dx,1.0,1.9,(.62,.52,.36),'window');return dict(d=dx,w=L)
# ----- what it stands on: a stone foot, a boarded floor, a porch to the front (z 1.9 .. 3.7) and steps
def foot(col,zf):
    for (a,b) in(((-2.85,-2.45),(2.85,-2.45)),((2.85,-2.45),(2.85,zf)),((2.85,zf),(-2.85,zf)),((-2.85,zf),(-2.85,-2.45))):
        L=math.hypot(b[0]-a[0],b[1]-a[1]);t=0
        while t<L-.05:
            w=min(u(.4,.7),L-t);p=lambda k:(a[0]+(b[0]-a[0])*k/L,a[1]+(b[1]-a[1])*k/L);q,r=p(t+.01),p(t+w-.01);beam((q[0],-.22,q[1]),(r[0],-.22,r[1]),.34,1.12,R.choice(col),j=.03,vary=.16);t+=w
def boards(x0,x1,z0,z1,col):
    x=x0
    while x<x1-.03:w=min(u(.22,.32),x1-x);beam((x+w/2,DK-.03,z0+u(-.03,.03)),(x+w/2,DK-.03,z1+u(-.03,.06)),w-.012,.07,col,vary=.18);x+=w
def steps(x,z,col,w=1.3):
    for i in range(3):beam((x-w/2,DK-.13-i*.15,z+.16+i*.30),(x+w/2,DK-.13-i*.15,z+.16+i*.30),.34,.12,col,j=.015);beam((x-w/2+.1,DK-.3-i*.15,z+.1+i*.3),(x+w/2-.1,DK-.3-i*.15,z+.1+i*.3),.28,.22,DARK)
SX=0.   # the steps are in the middle of the porch
STN=[STONE,(.36,.34,.29),(.25,.25,.235),(.33,.30,.24)]
def porch0():   # boards, turned posts, a bench, a barrel
    foot(STN,3.7);boards(-2.95,2.95,-2.5,3.82,WARM);steps(SX,3.8,WOOD);L=[]
    for x,z in((-2.8,3.65),(-.85,3.65),(.85,3.65),(2.8,3.65),(-2.8,2.1),(2.8,2.1)):beam((x,DK,z),(x,DK+.95,z),.12,.12,GREY)
    for a,b in(((-2.8,3.65),(-.85,3.65)),((.85,3.65),(2.8,3.65)),((-2.8,2.1),(-2.8,3.65)),((2.8,2.1),(2.8,3.65))):
        for y in(.88,.15):beam((a[0],DK+y,a[1]),(b[0],DK+y,b[1]),.09,.07,GREY)
        n=int(math.hypot(b[0]-a[0],b[1]-a[1])/.24)
        for i in range(1,n):t=i/n;tube([(a[0]+(b[0]-a[0])*t,DK+.15,a[1]+(b[1]-a[1])*t),(a[0]+(b[0]-a[0])*t,DK+.5,a[1]+(b[1]-a[1])*t),(a[0]+(b[0]-a[0])*t,DK+.88,a[1]+(b[1]-a[1])*t)],[.025,.04,.025],GREY,5,caps=False)
    for x in(-.85,.85):beam((x,DK+.9,3.65),(x,DK+1.7,3.65),.09,.09,GREY);beam((x,DK+1.68,3.65),(x*1.42,DK+1.72,3.65),.07,.07,GREY);lantern(x*1.38,DK+1.22,3.65,.06,.95,L)
    beam((1.5,DK+.40,2.35),(2.6,DK+.40,2.35),.38,.06,WARM);beam((1.5,DK+.75,2.17),(2.6,DK+.75,2.17),.05,.34,WARM)
    for x in(1.58,2.52):beam((x,DK,2.35),(x,DK+.38,2.35),.32,.07,WOOD,up=(1,0,0));beam((x,DK+.38,2.18),(x,DK+.92,2.15),.06,.06,WOOD)
    x,z=-2.45,3.25;tube([(x,DK,z),(x,DK+.28,z),(x,DK+.58,z)],[.19,.23,.19],WOOD,9);tube([(x,DK+.12,z),(x,DK+.16,z)],.225,IRON,9);tube([(x,DK+.42,z),(x,DK+.46,z)],.225,IRON,9);return dict(w=L)
def porch1():   # a flagged terrace with low walls and flower beds
    foot(STN,3.7);boards(-2.95,2.95,-2.5,1.95,WOOD);z=1.95;L=[]
    while z<3.8:
        x=-2.95;d=min(u(.42,.6),3.86-z)
        while x<2.95:w=min(u(.45,.85),2.95-x);beam((x+.01,DK-.05,z+d/2),(x+w-.01,DK-.05,z+d/2),d-.02,.11,R.choice(STN),j=.018,vary=.15);x+=w
        z+=d
    for i in range(3):beam((SX-.75,DK-.12-i*.15,3.96+i*.3),(SX+.75,DK-.12-i*.15,3.96+i*.3),.34,.15,R.choice(STN),j=.03)
    for a,b in(((-2.85,3.7),(-.85,3.7)),((.85,3.7),(2.85,3.7)),((-2.85,2.1),(-2.85,3.7)),((2.85,2.1),(2.85,3.7))):
        n=max(2,int(math.hypot(b[0]-a[0],b[1]-a[1])/.42))
        for r in range(2):
            for i in range(n):p=lambda t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t);q,s=p((i+.02)/n),p((i+.98)/n);beam((q[0],DK+.12+r*.22,q[1]),(s[0],DK+.12+r*.22,s[1]),.28,.21,R.choice(STN),j=.03,vary=.16)
    for x in(-.85,.85):
        for k in range(4):beam((x,DK+k*.26,3.7),(x,DK+k*.26+.25,3.7),.40-.02*k,.40-.02*k,R.choice(STN),j=.025)
        lantern(x,DK+1.10,3.7,0,1.15,L)
    for sx in(-1,1):
        for i in range(12):x=sx*(1.05+i*.145);h=u(.16,.34);tube([(x,DK+.44,3.7),(x+u(-.05,.05),DK+.44+h,3.7+u(-.07,.07))],[.055,.02],LEAFG,5,caps=False);tube([(x,DK+.42+h,3.7),(x,DK+.50+h,3.7)],[.035,.075],R.choice([(.45,.25,.55),(.70,.16,.14),(.80,.55,.14),(.72,.66,.55)]),6)
    tube([(2.35,DK,2.6),(2.35,DK+.42,2.6)],[.30,.26],BARK,10,rough=.12);tube([(2.35,DK+.42,2.6),(2.35,DK+.45,2.6)],.265,(.50,.36,.21),10);pots(-2.4,DK,2.45,5,[(.70,.16,.14),(.80,.55,.14)]);return dict(w=L)
def porch2():   # a boardwalk, a pergola over the steps with a hanging sign
    foot([DARK,(.17,.11,.07)],3.7);boards(-2.95,2.95,-2.5,3.82,(.36,.28,.20));steps(SX,3.8,(.36,.28,.20));L=[];BR=(.23,.145,.09)
    for x in(-.95,.95):
        for z in(3.0,3.68):beam((x,DK-.1,z),(x,DK+2.15,z),.13,.13,BR)
        beam((x,DK+2.18,2.7),(x,DK+2.18,4.0),.10,.14,BR)
    for i in range(6):z=2.75+i*.24;beam((-1.3,DK+2.30,z),(1.3,DK+2.30,z),.07,.10,BR)
    for i in range(34):x,z=u(-1.25,1.25),u(2.75,3.95);y=DK+2.36-(.0 if R.random()<.6 else u(.1,.45));tube([(x,y,z),(x+u(-.06,.06),y-.12,z+u(-.06,.06))],[.12,.03],R.choice([LEAFG,(.21,.30,.08),(.12,.21,.06)]),5);tube([(x,y-.08,z),(x,y-.2,z)],[.05,.02],(.42,.24,.50),5) if i%3==0 else None
    beam((-.36,DK+1.72,3.68),(.36,DK+1.72,3.68),.05,.30,(.42,.27,.14),up=(0,1,0));tube([(-.28,DK+1.87,3.68),(-.28,DK+2.2,3.68)],.012,IRON,4);tube([(.28,DK+1.87,3.68),(.28,DK+2.2,3.68)],.012,IRON,4)
    for a,b in(((-2.85,3.68),(-1.0,3.68)),((1.0,3.68),(2.85,3.68)),((-2.85,2.05),(-2.85,3.68)),((2.85,2.05),(2.85,3.68))):
        for t in(0,.5,1):beam((a[0]+(b[0]-a[0])*t,DK-.1,a[1]+(b[1]-a[1])*t),(a[0]+(b[0]-a[0])*t,DK+.85,a[1]+(b[1]-a[1])*t),.10,.10,BR)
        for y,s in((.78,.06),(.42,.05)):tube(curve([(a[0],DK+y,a[1]),((a[0]+b[0])/2,DK+y-s,(a[1]+b[1])/2),(b[0],DK+y,b[1])],3),.026,ROPE,5,caps=False)
    for x in(-.95,.95):lantern(x*1.25,DK+1.62,3.68,.30,.95,L)
    x,z=2.2,2.75   # rocking chair
    beam((x-.25,DK+.40,z),(x+.25,DK+.40,z),.46,.05,WARM);beam((x,DK+.42,z-.24),(x,DK+1.02,z-.38),.46,.05,WARM,up=(1,0,0) if 0 else (0,0,1))
    for s in(-.24,.24):tube(curve([(x+s,DK+.14,z-.45),(x+s,DK+.03,z),(x+s,DK+.12,z+.42)],3),.028,WOOD,5);beam((x+s,DK+.05,z+.2),(x+s,DK+.62,z+.2),.045,.045,WOOD);beam((x+s,DK+.05,z-.2),(x+s,DK+.45,z-.22),.045,.045,WOOD);beam((x+s,DK+.62,z+.24),(x+s,DK+.64,z-.28),.06,.04,WOOD)
    return dict(w=L)
# ----- the yard, to the left of the house (x -5.2 .. -3.2), on the ground
def yard0():   # firewood under a lean-to, chopping block
    for z in(-1.9,.3):beam((-3.25,-.3,z),(-3.25,1.7,z),.1,.1,WOOD);beam((-4.3,-.3,z),(-4.3,1.25,z),.1,.1,WOOD);beam((-3.1,1.74,z),(-4.5,1.22,z),.08,.09,WOOD)
    for i in range(6):t=i/6;beam((-3.05-t*1.45,1.80-t*.53,-2.1),(-3.05-t*1.45,1.80-t*.53,.5),.30,.04,R.choice(SHIN),up=(.35,1,0),vary=.2)
    for r in range(6):
        for k in range(11):tube([(-3.35-r*.0,.02+r*.155,-1.8+k*.19+(r%2)*.09),(-4.15+u(-.05,.05),.02+r*.155,-1.8+k*.19+(r%2)*.09)],.082,R.choice([(.36,.24,.14),(.30,.19,.11),(.42,.29,.17)]),6)
    tube([(-4.1,-.2,1.5),(-4.1,.42,1.5)],[.30,.25],BARK,10,rough=.12);tube([(-4.1,.42,1.5),(-4.1,.45,1.5)],.255,(.52,.38,.22),10);beam((-4.1,.42,1.5),(-3.72,.95,1.62),.05,.04,WARM);beam((-4.18,.47,1.40),(-3.98,.47,1.58),.05,.17,(.30,.31,.33),up=(0,1,0))
    for i in range(6):a=i*1.1;tube([(-4.1+math.cos(a)*.6,.04,1.5+math.sin(a)*.55),(-4.1+math.cos(a)*.6+.28,.07,1.5+math.sin(a)*.55+.1)],.07,(.42,.29,.17),5)
    return dict(c=[[-3.8,-1.4,.6],[-3.8,-.4,.6],[-4.1,1.5,.32]])
def yard1():   # vegetable beds and a scarecrow
    for z in(-1.5,.2):
        for a,b in(((-5.0,z-.55),(-3.3,z-.55)),((-5.0,z+.55),(-3.3,z+.55)),((-5.0,z-.55),(-5.0,z+.55)),((-3.3,z-.55),(-3.3,z+.55))):beam((a[0],.06,a[1]),(b[0],.06,b[1]),.09,.42,WOOD)
        beam((-4.98,.12,z),(-3.32,.12,z),1.02,.24,(.085,.058,.038),j=.03)
        for i in range(5):
            for k in(-.28,.28):
                x=-4.75+i*.31
                if z<0:tube([(x,.22,z+k),(x,.34,z+k),(x,.44,z+k)],[.07,.16,.06],R.choice([(.20,.32,.10),(.25,.36,.13),(.33,.16,.30)]),7)
                else:
                    for q in range(4):a=q*1.57+i;tube([(x,.22,z+k),(x+math.cos(a)*.12,.46+u(-.05,.05),z+k+math.sin(a)*.12)],[.03,.01],LEAFG,4,caps=False)
                    tube([(x,.20,z+k),(x,.28,z+k)],[.06,.05],(.72,.27,.05),6)
    x,z=-4.2,1.6;beam((x,-.3,z),(x,1.75,z),.07,.07,WOOD);beam((x-.62,1.28,z),(x+.62,1.28,z),.06,.06,WOOD);beam((x,.72,z),(x,1.36,z),.44,.24,(.45,.09,.055),j=.03);tube([(x,1.40,z),(x,1.55,z),(x,1.70,z)],[.10,.15,.10],(.62,.50,.30),8);tube([(x,1.66,z),(x,1.70,z)],.27,STRAW[0],9);tube([(x,1.70,z),(x,1.90,z)],[.15,.10],STRAW[1],8)
    for s in(-1,1):tube([(x+s*.25,1.28,z),(x+s*.62,1.25,z)],.085,(.45,.09,.055),6);tube([(x+s*.62,1.25,z),(x+s*.78,1.15,z)],[.06,.09],STRAW[2],5)
    return dict(c=[[-4.6,-1.5,.65],[-3.8,-1.5,.65],[-4.6,.2,.65],[-3.8,.2,.65],[-4.2,1.6,.2]])
def yard2():   # a well with a little roof, a wheelbarrow of pumpkins
    x,z=-4.2,-.6
    for r in range(4):
        for i in range(10):a=(i+.5*(r%2))/10*math.tau;b=a+math.tau/10*.96;p=lambda t:(x+math.cos(t)*.66,z+math.sin(t)*.66);q,s=p(a),p(b);beam((q[0],-.12+r*.22,q[1]),(s[0],-.12+r*.22,s[1]),.24,.215,R.choice(STN),j=.02,vary=.16)
    tube([(x,.30,z),(x,.32,z)],.56,(.03,.055,.065),12)
    for s in(-1,1):beam((x+s*.72,-.2,z),(x+s*.70,1.85,z),.10,.10,WOOD)
    tube([(x-.78,1.45,z),(x+.78,1.45,z)],.07,WARM,8);tube([(x+.78,1.45,z),(x+.84,1.25,z+.1)],.02,IRON,5);tube([(x,1.40,z),(x,.95,z)],.018,ROPE,4,caps=False);tube([(x,.68,z),(x,.95,z)],[.11,.15],WARM,8)
    for s in(-1,1):
        for k in range(3):a=k/3;b=(k+1.3)/3;beam((x,2.32-a*.52,z+s*a*.72),(x,2.32-b*.52,z+s*b*.72),1.75,.045,R.choice(SHIN),up=(0,1,s*.7),j=.01)
    x,z=-3.8,1.5;beam((x-.35,.42,z),(x+.35,.36,z),.55,.05,WOOD);beam((x-.38,.55,z),(x-.32,.40,z),.5,.05,WOOD)
    for s in(-.27,.27):beam((x-.38,.55,z+s),(x+.42,.50,z+s),.04,.26,WOOD);beam((x-.9,.62,z+s*.8),(x+.1,.36,z+s*.8),.045,.045,WOOD);beam((x-.30,.0,z+s*.8),(x-.25,.38,z+s*.8),.05,.05,WOOD)
    tube([(x+.52,.18,z-.05),(x+.52,.18,z+.05)],.19,DARK,10)
    for a,b,c,r in((-.14,.60,-.1,.17),(.14,.60,.1,.18),(.02,.76,.02,.14),(.75,.13,.65,.17)):
        q=(x+a,b,z+c);tube([(q[0],q[1]-r*.72,q[2]),(q[0],q[1]-r*.3,q[2]),(q[0],q[1]+r*.35,q[2]),(q[0],q[1]+r*.70,q[2])],[r*.55,r,r*.95,r*.4],(.62,.25,.04),9);tube([(q[0],q[1]+r*.66,q[2]),(q[0]+.02,q[1]+r*1.05,q[2])],.022,(.20,.22,.07),5)
    return dict(c=[[-4.2,-.6,.75],[-3.8,1.5,.5]])
# ----- insides: x -2.5..2.5, z -2.1..1.75
def room(col):
    z=-2.2
    while z<1.8:w=min(u(.2,.28),1.82-z);beam((-2.62,DK+.012,z+w/2),(2.62,DK+.012,z+w/2),w-.010,.018,col,vary=.16,j=.003);z+=w
def hearth(x,z,w=1.1):
    for k in range(5):
        for i in range(5):
            if k<3 and i in(1,2,3):continue
            tube([(x-w/2+.11+i*(w-.22)/4,DK+k*.23,z),(x-w/2+.11+i*(w-.22)/4,DK+k*.23+.225,z)],[.17,.155],R.choice(STN),6,vary=.1)
    beam((x-w/2-.12,DK+1.20,z+.02),(x+w/2+.12,DK+1.20,z+.02),.46,.10,WARM);quad([(x-.27,DK+.04,z+.06),(x+.27,DK+.04,z+.06),(x+.18,DK+.48,z+.06),(x+.04,DK+.60,z+.06),(x-.16,DK+.46,z+.06)],(1.,.60,.20),[(0,0,0)]*5,1);tube([(x-.3,DK+.07,z+.14),(x+.25,DK+.09,z+.16)],.06,BARK,6);tube([(x-.24,DK+.07,z+.24),(x+.3,DK+.06,z+.20)],.055,BARK,6)
    tube([(x-.35,DK+1.25,z),(x-.35,DK+1.36,z),(x-.35,DK+1.45,z)],[.06,.075,.04],(.30,.42,.40),7);candle(x+.30,DK+1.25,z,0);candle(x+.42,DK+1.25,z,0)
def armchair(x,z,s,col):   # s: which way its back is (-1 left, 1 right)
    beam((x,DK+.26,z-.32),(x,DK+.26,z+.32),.60,.28,col,j=.03);beam((x+s*.30,DK+.66,z-.35),(x+s*.30,DK+.66,z+.35),.17,.72,col,j=.04)
    for q in(-.36,.36):beam((x-.26,DK+.44,z+q),(x+.28,DK+.44,z+q),.14,.18,tuple(c*.9 for c in col),j=.03)
def chest(x,z,w=.7):beam((x-w/2,DK+.17,z),(x+w/2,DK+.17,z),.42,.32,(.30,.17,.09));beam((x-w/2-.01,DK+.36,z),(x+w/2+.01,DK+.36,z),.44,.08,(.24,.13,.07));beam((x,DK+.24,z+.22),(x,DK+.34,z+.22),.08,.03,GOLD)
def insides():
    piece('in_0');room((.36,.215,.115));bed(-2.48,-1.48,-2.08,-.10,[(.45,.10,.07),(.62,.46,.20),(.12,.24,.26)],'z-');hearth(1.35,-1.98,1.2);rug(.25,-.35,.95,[(.36,.09,.06),(.60,.44,.22),(.13,.22,.22),(.55,.40,.20)]);armchair(2.05,-.75,1,(.36,.15,.09));table(1.55,1.05,1.0,.65,.68);stool(.85,1.1);stool(1.6,.45);candle(1.7,DK+.705,1.05,0);tube([(1.35,DK+.70,1.1),(1.35,DK+.78,1.1)],[.09,.14],BONE,8);shelf((-2.56,.35),(-2.56,1.25),DK+1.15,(1,0));chest(-.75,-1.85);lantern(-.3,DK+1.42,-1.2,1.0);yield dict(bed=[-1.98,-1.1,0,-1],f=[[-1.98,-1.7,.48],[-1.98,-1.1,.48],[-1.98,-.5,.48],[1.0,-1.95,.35],[1.6,-1.95,.35],[2.1,-.75,.40],[1.3,1.05,.36],[1.8,1.05,.36],[-.75,-1.9,.32]],l=[-.3,1.55,-1.2])
    piece('in_1');room((.30,.19,.11));bed(.75,2.48,-2.10,-1.15,[(.17,.24,.10),(.58,.50,.36),(.50,.36,.14)],'x+');hearth(-1.5,-1.98,1.25);rug(-.55,-.45,.95,[(.17,.24,.10),(.58,.50,.34),(.44,.30,.12),(.56,.48,.32)]);armchair(-2.10,-.80,-1,(.20,.27,.12));table(-1.75,1.0,.95,.62,.68);stool(-1.05,.95);stool(-1.8,.42);candle(-1.95,DK+.705,1.0,0);tube([(-1.55,DK+.70,1.0),(-1.55,DK+.80,1.0),(-1.55,DK+.90,1.0)],[.07,.10,.05],(.42,.17,.09),8);shelf((2.56,-.75),(2.56,.45),DK+1.15,(-1,0));chest(2.1,1.35);lantern(.0,DK+1.42,-1.3,1.1);yield dict(bed=[1.6,-1.62,1,0],f=[[1.1,-1.6,.46],[1.6,-1.6,.46],[2.1,-1.6,.46],[-1.15,-1.95,.36],[-1.85,-1.95,.36],[-2.15,-.8,.40],[-1.5,1.0,.35],[-2.0,1.0,.35],[2.1,1.4,.34]],l=[.0,1.55,-1.3])
    piece('in_2');room((.42,.27,.14));bed(-2.48,-1.52,-2.08,-.12,[(.12,.20,.34),(.58,.52,.42),(.45,.09,.07)],'z-');stove(1.7,-1.5,DK+2.4);rug(-.25,-.30,.95,[(.12,.20,.34),(.62,.55,.42),(.45,.09,.07)]);table(-1.1,1.25,1.15,.62,.70);stool(-1.1,.68);beam((-1.4,DK+.735,1.25),(-1.0,DK+.735,1.25),.30,.012,BONE);candle(-.75,DK+.725,1.3,0);shelf((-.9,-2.17),(.5,-2.17),DK+1.05,(0,1),3)
    for i in range(8):beam((2.42-i*.0,DK+.25+i*.26,1.55-i*.20),(1.75,DK+.25+i*.26,1.55-i*.20),.18,.05,WARM) if 0 else None
    armchair(2.05,-.35,1,(.13,.20,.30));chest(.35,-1.85,.8);tube([(2.2,DK+.02,.55),(2.2,DK+.3,.55),(2.2,DK+.5,.55)],[.16,.17,.09],(.42,.17,.09),8);lantern(-.4,DK+1.42,-1.2,1.0);yield dict(bed=[-2.0,-1.1,0,-1],f=[[-2.0,-1.7,.48],[-2.0,-1.1,.48],[-2.0,-.5,.48],[1.7,-1.5,.36],[2.1,-.35,.40],[-1.4,1.3,.33],[-.8,1.3,.33],[.35,-1.95,.34]],l=[-.4,1.55,-1.2])
    piece('in_3');room((.33,.25,.17));NET=(.50,.44,.30);bed(.70,2.48,-2.08,-1.12,[(.12,.24,.26),(.62,.56,.46),(.45,.09,.07)],'x+');stove(-1.95,-1.6,DK+2.0);rug(.1,-.30,.92,[(.12,.24,.26),(.60,.52,.38),(.12,.24,.26),(.60,.52,.38)]);table(1.55,1.10,.95,.60,.68);stool(.9,1.05);stool(2.25,.55);candle(1.75,DK+.705,1.1,0);armchair(-2.05,-.45,-1,(.12,.24,.26))
    tube([(.35,DK+.02,-1.75),(.35,DK+.38,-1.75),(.35,DK+.42,-1.75)],[.22,.20,.21],NET,10);tube([(-.55,DK+.02,-1.95),(-.55,DK+.55,-1.95)],[.20,.20],WOOD,9);tube([(-2.56,DK+1.55,.2),(-2.56,DK+1.55,1.3)],.02,ROPE,4)
    for k in range(6):z=.25+k*.2;tube([(-2.55,DK+1.55,z),(-2.52,DK+1.25+.1*math.sin(k*2),z+.05)],.012,NET,4);tube([(-2.52,DK+1.25+.1*math.sin(k*2),z+.05),(-2.52,DK+1.17+.1*math.sin(k*2),z+.05)],[.05,.045],R.choice([RED,GOLD,(.62,.56,.46)]),6)
    lantern(.0,DK+1.40,-1.25,.9);yield dict(bed=[1.6,-1.6,1,0],f=[[1.05,-1.6,.46],[1.6,-1.6,.46],[2.1,-1.6,.46],[-1.95,-1.6,.36],[-2.1,-.45,.40],[1.3,1.1,.34],[1.8,1.1,.34],[-.1,-1.85,.42]],l=[.0,1.55,-1.25])
for f in(body0,body1,body2,body3):q=f();d=[p for p in PIECES if p['name'].startswith('door_')][-1];q['p']=[round(v,3) for v in d['piv']];d['off']=d['piv'];q['rect']=[X0,X1,Z0,Z1];META['cab'].append(q)
CR[:]=[0,0,0,0]
for i,q in enumerate(insides()):META['cab'][i]['i']=q
for i,f in enumerate((porch0,porch1,porch2)):piece('porch_%d'%i);META['porch'].append(f())
for i,f in enumerate((yard0,yard1,yard2)):piece('yard_%d'%i);META['yard'].append(f())
# ===== for the trails
def slab(w,d,h,c,n=7,mossy=True):
    r=[(math.cos((i+.5)/n*6.283)*w/2*(1+u(-.10,.10)),math.sin((i+.5)/n*6.283)*d/2*(1+u(-.10,.10))) for i in range(n)];t=[(x*.93,h,z*.93) for x,z in r];b=[(x,-.28,z) for x,z in r];e=[(x,h-.05,z) for x,z in r];quad(t[::-1],c,[(p[0],p[2],0) for p in t])
    for i in range(n):j=(i+1)%n;quad([e[i],e[j],t[j],t[i]],c,[(0,0,0)]*4);quad([b[i],b[j],e[j],e[i]],c,[(0,0,0)]*4)
for i in range(3):piece('step_%d'%i);slab(1.45+.12*i,.62,.10,STN[i],8+i)
for i in range(2):   # rough stone arches, moss on top
    piece('arch_%d'%i);r0,h=(1.75,1.5) if i==0 else (1.55,1.9);n=9
    for s in(-1,1):
        y=-.5
        while y<h:q=u(.38,.55);beam((s*(r0+.34),y,0),(s*(r0+.32),y+q-.01,u(-.03,.03)),.72,.80,R.choice(STN),j=.06,vary=.14);y+=q
    for k in range(n):a,b=math.pi*k/n,math.pi*(k+1)/n;f=lambda a:(math.cos(a)*(r0+.34),y-.1+math.sin(a)*(r0*.72),0);beam(f(a),f(b),.78,.60+(.14 if k==n//2 else 0),R.choice(STN),up=(0,0,1) if 0 else (0,1,.001),j=.05,vary=.14)
    for k in range(16):a=u(.3,2.84);p=(math.cos(a)*(r0+.55),y+.12+math.sin(a)*(r0*.72+.18),u(-.3,.3));tube([p,(p[0]+u(-.05,.05),p[1]-u(.25,.7),p[2]+(.38 if p[2]>0 else -.38)*.4)],[.09,.012],R.choice([LEAFG,(.21,.27,.07)]),5)
piece('logx');tube(curve([(-3.3,.02,0),(0,.12,.05),(3.3,.0,-.04)],4),lin(.44,.34,9),BARK,11,rough=.16,seed=8)
for i in range(18):x=-2.9+i*.34;beam((x,.40,-.02),(x+.02,.44,.02),.30,.05,(.38,.25,.14),j=.01) if 0 else None
for s in(-1,1):
    for x in(-3.0,-1.0,1.0,3.0):beam((x,.15,s*.30),(x,1.15,s*.42),.07,.07,WOOD)
    tube(curve([(-3.0,1.1,s*.42),(-1.0,1.02,s*.42),(1.0,1.02,s*.42),(3.0,1.1,s*.42)],3),.026,ROPE,5,caps=False)
piece('rb_plank');beam((-.55,0,0),(.55,0,0),.23,.05,WARM,j=.012);[tube([(s*.5,.03,-.16),(s*.5,.03,.16)],.022,ROPE,5,caps=False) for s in(-1,1)]
piece('rb_plank2');beam((-.52,0,0),(.54,.01,.02),.21,.05,GREY,j=.014);[tube([(s*.5,.03,-.16),(s*.5,.03,.16)],.022,ROPE,5,caps=False) for s in(-1,1)]
piece('rb_side');[(tube([(s*.56,.92,-.5),(s*.56,.92,.5)],.026,ROPE,5,caps=False),tube([(s*.54,.03,-.02),(s*.56,.92,0)],.014,ROPE,4,caps=False),tube([(s*.54,.03,0),(s*.56,.92,.5)],.012,ROPE,4,caps=False)) for s in(-1,1)]
piece('rb_post');[beam((s*.66,-.5,0),(s*.66,1.15,0),.13,.13,WOOD) for s in(-1,1)];[tube([(s*.66,.86,0),(s*.66,.98,0)],.10,ROPE,7) for s in(-1,1)]
exec(_src[_src.index("# ===== into Blender"):_src.index("if PREV:\n")].replace('/tmp/house_meta.json','/tmp/cab_meta.json'))
_p=_src[_src.index("if PREV:\n"):_src.index("def bake(")];_a=_p.index("    todo=")
exec(_p[:_a]+"""    if 'icon' in sys.argv:pl.hide_render=True;sc.render.film_transparent=True;shot('icon',['body_1','door_1','porch_1','yard_1'],-28,15,19,(-.9,2.2,.6),50,(768,528));Image.open('/tmp/house_icon.png').resize((192,132),Image.LANCZOS).save('models/icons/yard_cabin.png');sys.exit()
    for i in range(4):shot(str(i),['body_%d'%i,'door_%d'%i,'porch_%d'%(i%3),'yard_%d'%(i%3)],-24 if i%2 else 30,16,17,(-.7,2.0,.6),42)
    for i in range(4):shot('i%d'%i,['in_%d'%i],8,58,9,(0,.6,-.1),45,(520,480))
    shot('t',['arch_0'],25,12,11,(0,1.6,0),42);shot('t1',['logx'],25,20,11,(0,.5,0),42);sys.exit()""")
exec(_src[_src.index("def bake("):_src.index("trees=[p['name']")])
names=[p['name'] for p in PIECES];bake(names,'cabkit',3072,.0007,8);OH=[];GH=[]
for n in names:
    o=BY[n]['ob'];OH.append((n,dump(o,BY[n]['off'])))
    if n[:4] in('body','porc','yard','arch','logx'):q=far(o,.24);OH.append((n+'_far',q));GH.append((n,q)) if n in('body_0','porch_0','yard_0') else None
V=[];I=[];c=0
for n,(v,i) in GH:V.append(v);I.append(i+c);c+=len(v)
OH.append(('yard_cabin',(np.vstack(V),np.concatenate(I))));write('cabkit',OH);import fillsheet;fillsheet.do('cabkit',True);print('ALL DONE')
