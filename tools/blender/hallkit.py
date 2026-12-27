"""Two old halls under the hills (Dec 27 f): the Root Crypt and the Drowned Temple. Built from blocks, slabs, pillars, roots and crystals, lit in Blender (torches, candles, crystals, a shaft of daylight) and the light painted
into the picture; walls face inward only, so the camera can look in from outside. Uses the builders of housekit.py. python3 tools/blender/hallkit.py [prev]"""
import os
_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'housekit.py')).read()
exec(_src[:_src.index("for n,f in(('oak',tree_oak)")])
DK=0;R.seed(311);CR[:]=[0,0,0,0];ST=[(.30,.285,.25),(.255,.245,.22),(.34,.315,.27),(.22,.215,.205)];BLUE=(.25,.55,1.);AQUA=(.25,.95,.85);FIREC=(1.,.62,.22);LIT=[];SH=None
def inside(q,c,col,g=None,m=0):   # one-sided: seen from c only
    a=[V3(p) for p in q];n=(a[1]-a[0]).cross(a[2]-a[0]);k=sum(a,V3())/len(a)
    if n.dot(V3(c)-k)<0:q=q[::-1]
    o=len(SH['P']);SH['P'].extend(q);SH['F'].append(tuple(range(o,o+len(q))));SH['C'].append(col);SH['G'].append(g or [(p[0]+p[2],p[1],0) for p in q]);SH['S'].append(m)
def wallq(p,q,y0,y1,c,gaps=()):   # courses of blocks, each a little proud of the next; gaps: (from, to, top) along the wall
    L=math.hypot(q[0]-p[0],q[1]-p[1]);d=((q[0]-p[0])/L,(q[1]-p[1])/L);n=(-d[1],d[0]);k=((p[0]+q[0])/2,(p[1]+q[1])/2);s=1 if (c[0]-k[0])*n[0]+(c[2]-k[1])*n[1]>0 else -1;n=(n[0]*s,n[1]*s);y=y0;r=0;pt=lambda t,y,o:(p[0]+d[0]*t+n[0]*o,y,p[1]+d[1]*t+n[1]*o)
    inside([pt(0,y0,-.03),pt(L,y0,-.03),pt(L,y1,-.03),pt(0,y1,-.03)],c,(.05,.045,.04)) if not gaps else None
    while y<y1-.03:
        h=min(u(.42,.66),y1-y);t=-u(0,.5) if r%2 else 0
        while t<L-.02:
            w=u(.6,1.25);a,b=max(t,0),min(t+w,L);t+=w
            seg=[(a,b)]
            for g0,g1,gt in gaps:
                if y<gt-.02:
                    m=[]
                    for e,f in seg:m+=[(e,min(f,g0)),(max(e,g1),f)]
                    seg=[x for x in m if x[1]-x[0]>.04]
            for a,b in seg:
                o=u(.0,.10);e=.025;top=min(y+h,y1);col=tuple(v*(1+u(-.14,.14)) for v in R.choice(ST));f=[pt(a+e,y+e,o),pt(b-e,y+e,o),pt(b-e,top-e,o),pt(a+e,top-e,o)];inside(f,c,col);bk=[pt(a,y,-.03),pt(b,y,-.03),pt(b,top,-.03),pt(a,top,-.03)]
                for i in range(4):j=(i+1)%4;inside([bk[i],bk[j],f[j],f[i]],c,tuple(v*.62 for v in col))
        y+=h;r+=1
def floorq(x0,x1,z0,z1,y=0,skip=None,big=1.):
    z=z0;c=((x0+x1)/2,y+50,(z0+z1)/2)
    while z<z1-.02:
        d=min(u(.75,1.15)*big,z1-z);x=x0-u(0,.6)
        while x<x1-.02:
            w=u(.8,1.5)*big;a,b=max(x,x0),min(x+w,x1);x+=w
            if b-a<.03 or(skip and skip((a+b)/2,z+d/2)):continue
            o=u(-.02,.02);inside([(a+.015,y+o,z+.015),(b-.015,y+o,z+.015),(b-.015,y+o,z+d-.015),(a+.015,y+o,z+d-.015)],c,tuple(v*(.95+u(-.14,.14)) for v in R.choice(ST)))
        z+=d
    if not skip:inside([(x0,y-.05,z0),(x1,y-.05,z0),(x1,y-.05,z1),(x0,y-.05,z1)],c,(.05,.045,.04))
def ceilq(x0,x1,z0,z1,y,rise=0.,n=8):   # a barrel vault along z
    cx=(x0+x1)/2;hw=(x1-x0)/2;f=lambda i:(cx-math.cos(math.pi*i/n)*hw,y+math.sin(math.pi*i/n)*rise);z=z0
    while z<z1-.02:
        d=min(u(.8,1.3),z1-z)
        for i in range(n):a,b=f(i),f(i+1);inside([(a[0],a[1],z),(b[0],b[1],z),(b[0],b[1],z+d),(a[0],a[1],z+d)],(cx,y-2,z+d/2),tuple(v*(.8+u(-.12,.12)) for v in R.choice(ST)))
        z+=d
def light(p,col,e,r=.12):LIT.append((p,col,e,r))
def torch(x,y,z,nx,nz,e=55):
    beam((x+nx*.05,y-.35,z+nz*.05),(x+nx*.30,y+.05,z+nz*.30),.06,.06,WOOD);tube([(x+nx*.30,y+.02,z+nz*.30),(x+nx*.32,y+.16,z+nz*.32)],[.05,.10],IRON,7);tube([(x+nx*.32,y+.14,z+nz*.32),(x+nx*.32,y+.30,z+nz*.32),(x+nx*.32,y+.52,z+nz*.32)],[.07,.10,.01],FIREC,6);[S.__setitem__(f,1) for f in range(len(F)-14,len(F))];light((x+nx*.55,y+.35,z+nz*.55),FIREC,e)
def cndl(x,y,z,h=.18,e=9):
    tube([(x,y,z),(x,y+h,z)],[.04,.032],BONE,6);tube([(x,y+h,z),(x,y+h+.04,z),(x,y+h+.11,z)],[.008,.022,.002],FIREC,5);[S.__setitem__(f,1) for f in range(len(F)-12,len(F))]
    if e:light((x,y+h+.18,z),FIREC,e,.05)
def crystal(x,y,z,s,col,n=6,e=40):
    for i in range(n):
        a=i/n*6.283+u(-.3,.3);t=u(.15,.65) if i else 0;h=s*(u(.5,.95) if i else 1.25);r=h*.16;tip=(x+math.cos(a)*math.sin(t)*h,y+math.cos(t)*h,z+math.sin(a)*math.sin(t)*h);md=tuple(p+(q-p)*.72 for p,q in zip((x,y,z),tip));tube([(x+math.cos(a)*.1*s*(i>0),y-.1,z+math.sin(a)*.1*s*(i>0)),md,tip],[r*.8,r,.01],col,6);[S.__setitem__(f,1) for f in range(len(F)-14,len(F))]
    light((x,y+s*.9,z),col,e,.2)
def pillar(x,z,h,r=.52,col=None):
    c=col or ST[2]
    for y0,y1,k in((0,.28,1.5),(.28,.48,1.25),(h-.55,h-.28,1.25),(h-.28,h,1.55)):tube([(x,y0,z),(x,y1,z)],r*k,c,8)
    y=.48
    while y<h-.56:q=min(u(.7,1.1),h-.55-y);tube([(x,y,z),(x,y+.04,z),(x,y+q-.04,z),(x,y+q,z)],[r*.93,r,r,r*.93],R.choice(ST),10,vary=.12);y+=q
def root(ps,r0,r1,s=0):tube(curve(ps,4),lin(r0,r1,(len(ps)-1)*4+1),(.165,.105,.068),7,rough=.22,seed=s)
def rubble(x,z,n,w=.8):
    for i in range(n):a=u(0,6.28);d=u(0,w);s=u(.12,.34);p=(x+math.cos(a)*d,z+math.sin(a)*d);beam((p[0]-s,s*.45,p[1]),(p[0]+s,s*.45+u(-.05,.05),p[1]+u(-.1,.1)),s*1.3,s*.95,R.choice(ST),j=.05)
def watcher(x,z,ry,h,lamp=None):   # a seated Watcher in stone: hood, mask with round eyes, folded hands
    c,s=math.cos(ry),math.sin(ry);f=lambda a,y,b:(x+(a*c+b*s)*h,y*h,z+(-a*s+b*c)*h);C_=ST[2];tube([f(0,0,0),f(0,.16,0),f(0,.55,-.02),f(0,.86,-.02)],[.52*h,.50*h,.34*h,.22*h],C_,10,rough=.06)
    for q in(-1,1):tube(curve([f(q*.30,.66,0),f(q*.36,.44,.24),f(q*.10,.36,.42)],3),lin(.12*h,.08*h,7),C_,7);tube(curve([f(q*.18,.14,.1),f(q*.38,.18,.42),f(q*.16,.10,.58)],3),lin(.15*h,.12*h,7),C_,7)
    tube([f(0,.80,.0),f(0,.92,.01),f(0,1.12,.0),f(0,1.30,-.06),f(0,1.42,-.12)],[.22*h,.30*h,.30*h,.17*h,.02*h],C_,10);tube([f(0,1.03,.22),f(0,1.03,.30)],[.25*h,.235*h],BONE,12)
    for q in(-1,1):tube([f(q*.10,1.06,.295),f(q*.10,1.06,.315)],.062*h,(.02,.018,.015) if not lamp else lamp,8);[S.__setitem__(k,1) for k in range(len(F)-10,len(F))] if lamp else None
def halls():
    # ---------- the Root Crypt: stairs (z 16..23), nave (x -6..6, z -6..16), crystal grotto (x 6..12, z 8..14), shrine (x -13..-6, z -2..5), gate at z -6, round sanctum at (0,-13)
    yield 'hall_0';H=6.2
    for i in range(12):z=16+i*.5;y=(i+1)*.17;inside([(-2,y,z),(2,y,z),(2,y,z+.5),(-2,y,z+.5)],(0,50,z),R.choice(ST));inside([(-2,y-.17,z),(2,y-.17,z),(2,y,z),(-2,y,z)],(0,y,z-9),tuple(v*.8 for v in ST[1]))
    floorq(-2,2,22,24,2.04);wallq((-2,16),(-2,24),0,5.2,(0,2,20));wallq((2,16),(2,24),0,5.2,(0,2,20));wallq((-2,24),(2,24),2,5.2,(0,3,20),[(1.1,2.9,4.3)]);ceilq(-2,2,16,24,4.6,.9,6);inside([(-.9,2.04,24.3),(.9,2.04,24.3),(.9,4.4,24.3),(-.9,4.4,24.3)],(0,3,20),(.55,.72,.80),m=1);light((0,3.6,23.2),(.6,.8,1.),70,.5)
    floorq(-6,6,-6,4);floorq(-6,6,6,16);floorq(-1.2,1.2,4,6);C=(0,2,5);wallq((-6,-6),(-6,16),-.9,H,C,[(4,11,3.4)]);wallq((6,-6),(6,16),-.9,H,C,[(14,20,3.6)]);wallq((-6,16),(6,16),0,H+2.6,C,[(4,8,4.9)]);wallq((-6,-6),(6,-6),0,H+2.6,C,[(4.4,7.6,3.5)]);ceilq(-6,6,-6,16,H,2.6,10)
    for x in(-3.9,3.9):
        for i in range(8):inside([(x-2.1+i*.525,-.9,4),(x-2.1+(i+1)*.525,-.9,4),(x-2.1+(i+1)*.525,-.9,6),(x-2.1+i*.525,-.9,6)],(x,9,5),(.10,.13,.12))
        for z,s in((4,1),(6,-1)):inside([(x-2.7 if x>0 else x-2.1,-.9,z),(x+2.1 if x>0 else x+2.7,-.9,z),(x+2.1 if x>0 else x+2.7,0,z),(x-2.7 if x>0 else x-2.1,0,z)],(x,-.4,5),ST[1])
    beam((-1.2,-.12,5),(1.2,-.12,5),2.3,.24,ST[2],j=.03)
    for z in(12.6,8.0,1.4,-3.4):
        for x in(-3.5,3.5):pillar(x,z,H+.9)
    for z in(12.6,1.4,-3.4):torch(-5.95,2.3,z-2,1,0) if z!=1.4 else None;torch(5.95,2.3,z-2,-1,0)
    root([(-1.2,H+2.6,9.5),(-2.2,H+.4,9.2),(-3.0,4.2,8.6),(-3.6,2.0,8.9),(-4.6,.35,9.6),(-5.6,.0,10.6)],.42,.12,1);root([(-1.0,H+2.6,9.0),(.6,H+1.2,8.0),(2.4,H-.2,7.2),(3.2,3.2,7.5),(3.9,.8,7.2),(5.2,.05,6.8)],.36,.10,2);root([(-1.4,H+2.6,9.6),(-1.0,H-.4,10.6),(-1.6,3.6,11.4),(-1.2,1.2,11.0),(-.9,-.05,11.6)],.24,.08,3);root([(1.5,H+2.4,-1),(2.6,H,-1.8),(3.2,3.6,-2.8),(4.1,1.2,-2.6),(5.0,.0,-1.6)],.34,.10,4);root([(-3.6,H+1.6,-.5),(-4.6,4.4,-.8),(-5.6,2.6,-1.6),(-5.8,.2,-2.6)],.26,.09,5)
    for i in range(16):x,z=u(-3,3),u(-4,14);y=H+2.6*math.sqrt(max(0,1-(x/6)**2));l=u(.6,2.0);root([(x,y,z),(x+u(-.2,.2),y-l*.5,z+u(-.2,.2)),(x+u(-.3,.3),y-l,z+u(-.3,.3))],.07,.012,i+9)
    rubble(-4.7,13.8,9);rubble(4.9,-4.6,8);rubble(1.9,14.6,4,.5)
    G0=(9,2,11);floorq(6,12,8,14);wallq((6,8),(12,8),0,4.6,G0);wallq((12,8),(12,14),0,4,G0);wallq((12,14),(6,14),0,4.6,G0);ceilq(6,12,8,14,3.6,.9,6);crystal(10.6,0,12.6,1.5,BLUE,7,95);crystal(11.2,0,9.4,1.0,AQUA,6,45);crystal(8.2,0,13.4,.7,BLUE,5,24);crystal(7.4,0,8.6,.5,AQUA,4,10)
    S0=(-9.5,2,1.5);floorq(-13,-6,-2,5);wallq((-13,-2),(-6,-2),0,4.6,S0);wallq((-13,5),(-6,5),0,4.6,S0);wallq((-13,-2),(-13,5),0,4,S0);ceilq(-13,-6,-2,5,3.7,.8,6)
    beam((-12.3,.45,.2),(-12.3,.45,2.8),.75,.9,ST[2],j=.03);beam((-12.3,.94,0),(-12.3,.94,3.0),.95,.12,ST[0],j=.02);[cndl(-12.25+u(-.2,.2),1.0,.3+i*.4,u(.10,.34),16 if i%3==1 else 0) for i in range(7)];watcher(-11.9,-1.0,1.2,.75);watcher(-11.9,4.0,1.95,.75)
    for i in range(5):t=i/4;quad([(-8.9+i*.52,1.3,-1.86),(-8.5+i*.52,1.3,-1.86),(-8.5+i*.52,2.5,-1.86),(-8.9+i*.52,2.5,-1.86)],[(.50,.22,.10),(.55,.42,.20),(.18,.32,.34),(.42,.16,.12),(.24,.30,.16)][i],[(0,0,0)]*4)
    A0=(0,2,-13);n=16;pt=lambda i:(math.sin(i/n*math.tau+math.pi/n)*6.5,-13+math.cos(i/n*math.tau+math.pi/n)*6.5)
    for i in range(n):
        a,b=pt(i),pt(i+1)
        if i==n-1:continue
        wallq(a,b,0,5.2,A0)
        for k in range(5):t0,t1=k/5*1.5708,(k+1)/5*1.5708;f=lambda p,t:(p[0]*math.cos(t),5.2+math.sin(t)*3.4,-13+(p[1]+13)*math.cos(t));inside([f(a,t0),f(b,t0),f(b,t1),f(a,t1)],(0,3,-13),tuple(v*(.8+u(-.1,.1)) for v in R.choice(ST)))
        inside([(0,0,-13),(a[0],0,a[1]),(b[0],0,b[1])],(0,50,-13),tuple(v*(.9+u(-.12,.12)) for v in R.choice(ST)))
    a,b=pt(n-1),pt(0);inside([(0,0,-13),(a[0],0,a[1]),(b[0],0,b[1])],(0,50,-13),ST[1]);inside([(-1.6,0,-6),(1.6,0,-6),(1.6,0,-7),(-1.6,0,-7)],(0,50,-6),ST[0])
    for k in range(5):t0,t1=k/5*1.5708,(k+1)/5*1.5708;f=lambda p,t:(p[0]*math.cos(t),5.2+math.sin(t)*3.4,-13+(p[1]+13)*math.cos(t));inside([f(a,t0),f(b,t0),f(b,t1),f(a,t1)],(0,3,-13),ST[1])
    wallq((-1.6,-6),(-1.6,-6.9),0,3.5,(0,1,-6.4));wallq((1.6,-6),(1.6,-6.9),0,3.5,(0,1,-6.4));inside([(a[0],3.4,a[1]),(b[0],3.4,b[1]),(b[0],5.2,b[1]),(a[0],5.2,a[1])],A0,ST[2])
    for r,y in((2.6,.18),(2.0,.36)):tube([(0,0,-15.6),(0,y,-15.6)],r,ST[0] if y<.3 else ST[2],14)
    watcher(0,-15.7,0,2.2,FIREC);tube([(0,.36,-14.55),(0,.95,-14.55)],[.42,.34],ST[2],8);lantern(0,1.0,-14.55,0,1.8);light((0,1.6,-14.2),FIREC,120,.2);[cndl(math.sin(a)*3.4,0,-15.6+math.cos(a)*3.4,u(.12,.4),12 if i%4==0 else 0) for i,a in enumerate([-1.6+k*.27 for k in range(13)])];torch(-5.6,2.4,-10.4,.85,-.5,40);torch(5.6,2.4,-10.4,-.85,-.5,40)
    root([(3.0,7.6,-15),(4.2,5.4,-16),(4.9,3.0,-15.6),(5.3,.6,-14.6),(4.6,.0,-13.4)],.36,.10,40);root([(-2.0,8.2,-14),(-3.8,6.0,-15.6),(-4.8,3.2,-15.4),(-5.4,.4,-14.0)],.30,.10,41)
    # ---------- the Drowned Temple: corridor (z 11..22), round hall r 12, water between r 5.6 and 8.8, three bridges
    yield 'hall_1';floorq(-1.6,1.6,11.4,22);wallq((-1.6,11.6),(-1.6,22),0,3.6,(0,1,16));wallq((1.6,11.6),(1.6,22),0,3.6,(0,1,16));wallq((-1.6,22),(1.6,22),0,3.9,(0,1,16),[(.7,2.5,2.5)]);ceilq(-1.6,1.6,11.2,22,3.3,.7,6);inside([(-.95,0,22.3),(.95,0,22.3),(.95,2.6,22.3),(-.95,2.6,22.3)],(0,1,18),(.55,.72,.80),m=1);light((0,1.8,21.3),(.6,.8,1.),45,.4);torch(-1.55,2.0,17.5,1,0,26);torch(1.55,2.0,14.0,-1,0,26)
    n=28;O=(0,2,0);pt=lambda i,r=12.:(math.sin(i/n*math.tau+math.pi/n)*r,math.cos(i/n*math.tau+math.pi/n)*r)
    BA=[0,2.0944,4.1888]
    def onb(x,z):return any(abs(x*math.cos(a)-z*math.sin(a))<1.0 and x*math.sin(a)+z*math.cos(a)>0 for a in BA)
    for i in range(n):
        a,b=pt(i),pt(i+1)
        if i!=n-1:wallq(a,b,0,5.6,O)
        else:inside([(a[0],3.9,a[1]),(b[0],3.9,b[1]),(b[0],5.6,b[1]),(a[0],5.6,a[1])],O,ST[1])
        for k in range(6):
            t0,t1=k/6*1.42,(k+1)/6*1.42;f=lambda p,t:(p[0]*math.cos(t),5.6+math.sin(t)*6.2,p[1]*math.cos(t));inside([f(a,t0),f(b,t0),f(b,t1),f(a,t1)],(0,3,0),tuple(v*(.8+u(-.1,.1)) for v in R.choice(ST)))
        for r0,r1,y in((8.8,10.3,0),(10.3,12.,0),(0,2.6,.0),(2.6,5.6,0)):
            for s in range(1 if r0<3 else 2):e=lambda t:i+t;p=lambda t,r:(math.sin((i+t)/n*math.tau+math.pi/n)*r,y,math.cos((i+t)/n*math.tau+math.pi/n)*r);m=1 if r0<3 else 2;inside([p(s/m,r0),p((s+1)/m,r0),p((s+1)/m,r1),p(s/m,r1)] if r0>0 else [p(0,.01),p(0,r1),p(1,r1)],(0,50,0),tuple(v*(.95+u(-.14,.14)) for v in R.choice(ST)))
        for r,q in((8.8,(0,-.5,0)),(5.6,None)):a2,b2=pt(i,r),pt(i+1,r);inside([(a2[0],-1.3,a2[1]),(b2[0],-1.3,b2[1]),(b2[0],0,b2[1]),(a2[0],0,a2[1])],q or (a2[0]*1.4,-.5,a2[1]*1.4),ST[1])
        a2,b2,c2,d2=pt(i,5.6),pt(i+1,5.6),pt(i+1,8.8),pt(i,8.8);inside([(a2[0],-1.3,a2[1]),(b2[0],-1.3,b2[1]),(c2[0],-1.3,c2[1]),(d2[0],-1.3,d2[1])],(0,50,0),(.08,.12,.11))
    for a in BA:
        f=lambda r,o,y:(math.sin(a)*r+math.cos(a)*o,y,math.cos(a)*r-math.sin(a)*o)
        for i in range(6):r=5.5+i*.56;beam(f(r+.28,-1.0,-.10),f(r+.28,1.0,-.10),.54,.22,R.choice(ST),j=.02)
        for s in(-1,1):
            for r in(5.6,8.8):beam(f(r,s*1.15,-.2),f(r,s*1.15,.75),.34,.34,ST[2],j=.02);tube([f(r,s*1.15,.75),f(r,s*1.15,.98)],[.10,.17],ST[0],7)
    for i in range(6):
        a=math.pi/6+i*math.pi/3+(.0);x,z=math.sin(a)*10.7,math.cos(a)*10.7;pillar(math.sin(a+.30)*11.2,math.cos(a+.30)*11.2,6.4,.42);watcher(x,z,a+math.pi,1.25,AQUA if i%2 else FIREC);light((math.sin(a)*9.6,1.5,math.cos(a)*9.6),AQUA if i%2 else FIREC,24)
    for a in(.0,2.2,4.2):root([(math.sin(a)*3,11.4,math.cos(a)*3),(math.sin(a+.2)*7,10.0,math.cos(a+.2)*7),(math.sin(a+.32)*10.4,6.2,math.cos(a+.32)*10.4),(math.sin(a+.40)*11.6,2.6,math.cos(a+.40)*11.6),(math.sin(a+.44)*11.5,.1,math.cos(a+.44)*11.5)],.40,.10,60+int(a*3))
    for r,y,c in((3.0,.16,ST[0]),(2.3,.32,ST[2])):tube([(0,0,0),(0,y,0)],r,c,16)
    crystal(0,.3,0,2.6,(.55,.80,1.),9,240);light((0,10.4,0),(.75,.88,1.),900,.6);[cndl(math.sin(k*.7)*2.7,.16,math.cos(k*.7)*2.7,u(.1,.3),0) for k in range(9)];rubble(-9.8,-3.0,7,.6);rubble(9.6,3.6,6,.6)
MOV=[]
def movers():   # pieces that move, lit where they hang
    piece('gate_0');[beam((x,0,-6.3),(x,3.45,-6.3),.09,.09,IRON,j=.004) for x in(-1.4,-.93,-.47,0,.47,.93,1.4)];[beam((-1.55,y,-6.3),(1.55,y,-6.3),.09,.07,IRON,j=.004) for y in(.4,1.3,2.2,3.1)];[tube([(x,.02,-6.3),(x,-.18,-6.3)],[.06,.005],IRON,5) for x in(-1.4,-.93,-.47,0,.47,.93,1.4)]
    piece('lever_0',(-6.6,1.1,-1.7));tube([(-6.6,1.1,-1.7),(-6.6,1.62,-1.42)],[.045,.035],IRON,7);tube([(-6.6,1.58,-1.44),(-6.6,1.74,-1.35)],.07,WOOD,7);beam((-6.6,.8,-1.86),(-6.6,1.4,-1.86),.34,.18,ST[2])
    piece('chest_0',(0,0,0));beam((-.45,.26,0),(.45,.26,0),.60,.48,(.30,.17,.09));[beam((x,.26,0),(x+.01,.26,0),.64,.52,GOLD) for x in(-.4,0,.4)]
    piece('lid_0',(0,.5,-.30));beam((-.47,.58,0),(.47,.58,0),.62,.18,(.34,.19,.10));[beam((x,.58,0),(x+.01,.58,0),.66,.22,GOLD) for x in(-.4,0,.4)];beam((0,.45,.32),(0,.58,.32),.14,.05,GOLD)
    for i,s in enumerate((1.25,1.,.78)):piece('bell_%d'%i,(0,2.0,0));tube([(0,2.0,0),(0,1.92,0),(0,1.75,0),(0,1.45,0),(0,1.30,0)],[.05*s,.16*s,.20*s,.27*s,.36*s],GOLD,12);tube([(0,1.45,0),(0,1.24,0)],[.03,.06],IRON,6)
    piece('bellpost');beam((-.55,0,0),(-.55,2.35,0),.16,.16,WOOD);beam((.55,0,0),(.55,2.35,0),.16,.16,WOOD);beam((-.8,2.3,0),(.8,2.3,0),.18,.18,WOOD);tube([(0,2.22,0),(0,1.98,0)],.02,ROPE,5)
    piece('barrow')   # outside: a grassy mound with a stone doorway
    n,m=18,6
    for i in range(n):
        for k in range(m):
            f=lambda a,t:(math.cos(a)*math.cos(t)*4.6,-.5+math.sin(t)*3.7+.18*noise.noise(V3((a*2,t*3,1))),-3.4+math.sin(a)*math.cos(t)*4.2);a,b=i/n*math.tau,(i+1)/n*math.tau;t0,t1=k/m*1.5708,(k+1)/m*1.5708;q=[f(a,t0),f(a,t1),f(b,t1),f(b,t0)];c=V3(q[0])
            if abs(c.x)<1.6 and c.z>.1 and c.y<2.5:continue
            quad(q,R.choice([(.13,.17,.045),(.16,.20,.055),(.19,.20,.06),(.11,.15,.04)]),[(0,0,0)]*4)
    OST=[(.40,.41,.40),(.34,.35,.35),(.46,.46,.44),(.30,.33,.31)]
    for s in(-1,1):
        y=-.4
        while y<2.3:q=u(.42,.6);beam((s*1.15-.32,y+q/2,.55),(s*1.15+.32,y+q/2,.55),q*.98,.95,R.choice(OST),j=.05);y+=q
        for i in range(5):
            y=-.4;x=s*(1.72+i*.52);z=.42-i*.42;top=1.75-i*.33+u(-.1,.1)
            while y<top:q=u(.30,.48);beam((x-.30-u(0,.05),y+q/2,z+u(-.06,.06)),(x+.30+u(0,.05),y+q/2+u(-.03,.03),z+u(-.06,.06)),q*1.02,u(.44,.62),R.choice(OST),j=.05);y+=q
    beam((-1.75,2.48,.55),(1.75,2.48,.55),.55,1.05,OST[2],j=.05);beam((-1.2,2.92,.62),(1.2,2.92,.62),.4,.7,OST[0],j=.05);quad([(-.85,-.2,.15),(.85,-.2,.15),(.85,2.25,.15),(-.85,2.25,.15)],(.012,.011,.012),[(0,0,0)]*4)
    for k in(0,math.pi/2,math.pi/4,-math.pi/4):beam((math.cos(k)*.26,2.48+math.sin(k)*.2,1.10),(-math.cos(k)*.26,2.48-math.sin(k)*.2,1.10),.045,.03,AQUA,up=(0,0,1),j=.002);S[-6:]=[1]*6
    lantern(-1.15,2.2-.9,1.25,.35,1.);beam((-1.15,1.98,.9),(-1.15,2.02,1.3),.07,.07,WOOD)
    for i in range(22):a=u(.2,2.9);x=math.cos(a)*u(1.3,3.6);y=2.6+u(-.2,.4)-abs(x)*.42;tube([(x,y,.62-abs(x)*.2),(x+u(-.05,.05),y-u(.3,.9),.75-abs(x)*.2)],[.09,.012],R.choice([LEAFG,(.21,.27,.07)]),5)
    # ---- things the Watchers use in their village; held things hang from the hand at (0,0,0)
    piece('v_ladle');tube([(0,.12,0),(0,-.62,0)],.022,WOOD,6);tube([(0,-.60,0),(0,-.66,.03),(0,-.74,.05)],[.03,.09,.05],WOOD,8)
    piece('v_rod');tube([(0,-.05,-.18),(0,.35,.8),(0,.62,1.75)],[.028,.018,.007],WOOD,6);tube([(0,.62,1.75),(0,.1,1.80),(0,-.75,1.82)],.005,BONE,4);tube([(0,-.75,1.82),(0,-.83,1.82)],[.035,.02],FIREC,6)
    piece('v_broom');tube([(0,.45,0),(0,-.62,.06)],.02,WOOD,6);[tube([(u(-.03,.03),-.58,.06+u(-.03,.03)),(u(-.15,.15),-.98,.10+u(-.09,.12))],[.02,.012],(.42,.31,.13),4) for _ in range(16)]
    piece('v_lamp');lantern(0,-.42,0,0,.85);tube([(0,.02,0),(0,-.12,0)],.012,ROPE,4)
    piece('v_mat');beam((0,.04,-.72),(0,.04,.72),.80,.07,(.33,.26,.13),j=.01);tube([(-.32,.11,-.55),(-.26,.12,-.55),(0,.13,-.55),(.26,.12,-.55),(.32,.11,-.55)],[.03,.09,.10,.09,.03],(.62,.55,.42),8);[tube([(-.40,.07,z),(-.34,.13,z),(0,.17+.02*math.sin(z*9),z),(.34,.13,z),(.40,.07,z)],[.03,.075,.085,.075,.03],c,7) for z,c in((-.02,(.15,.24,.10)),(.12,(.15,.24,.10)),(.26,(.52,.40,.16)),(.40,(.15,.24,.10)),(.54,(.15,.24,.10)),(.66,(.45,.15,.08)))]
    piece('v_rack');beam((-.7,0,0),(-.62,1.15,0),.06,.06,WOOD);beam((.7,0,0),(.62,1.15,0),.06,.06,WOOD);beam((-.8,1.12,0),(.8,1.12,0),.05,.05,WOOD)
    for i in range(4):x=-.42+i*.28;tube([(x,1.1,0),(x,.98,0)],.007,ROPE,4);tube([(x,.98,0),(x,.90,0),(x,.74,0),(x,.60,0),(x,.55,0),(x,.46,0)],[.01,.045,.062,.03,.022,.07],[(.42,.46,.48),(.55,.38,.30)][i%2],6)
    piece('v_basket');tube([(0,0,0),(0,.06,0),(0,.28,0),(0,.30,0)],[.17,.20,.25,.24],(.42,.30,.14),10);[tube([(u(-.1,.1),.24,u(-.1,.1)),(u(-.2,.2),.38,u(-.2,.2))],[.05,.02],(.42,.46,.48),6) for _ in range(5)]
    piece('water_0');[quad([(x,-.32,4),(x+1.2,-.32,4),(x+1.2,-.32,6),(x,-.32,6)][::-1],(.05,.22,.24),[(0,0,0)]*4) for x in(-6,-4.8,-3.6,-2.4,1.2,2.4,3.6,4.8)]
    piece('water_1');n=28;pt=lambda i,r:(math.sin(i/n*math.tau)*r,-.30,math.cos(i/n*math.tau)*r);[quad([pt(i,r0),pt(i,r1),pt(i+1,r1),pt(i+1,r0)],(.05,.24,.28),[(0,0,0)]*4) for i in range(n) for r0,r1 in((5.6,7.2),(7.2,8.8))]
SHELL={}
for nm in halls():
    piece(nm);NOW['shell']=SH=dict(P=[],F=[],C=[],G=[],S=[]);LIT=[];NOW['lit']=LIT
movers()

from PIL import Image
_t=_src[_src.index("def nodes(m):"):_src.index("KC={}\n")];_t=_t.replace("for kit in('grovekit','giantkit'):","for kit in():");exec(_t);BY={}
for a,b in((" ",),) if 0 else ():pass
def mk(name,D,fix):
    me=bpy.data.meshes.new(name);o=D.get('off',(0,0,0));me.from_pydata([(a[0],-a[2],a[1]) for a in D['P']],[],D['F']);ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob);ca=me.color_attributes.new('col','FLOAT_COLOR','CORNER');ga=me.attributes.new('g','FLOAT_VECTOR','CORNER');k=0
    for f,c,g in zip(D['F'],D['C'],D['G']):
        for i in range(len(f)):ca.data[k].color=(*c,1);ga.data[k].vector=g[i];k+=1
    for m in('wood','glow'):me.materials.append(MT[m])
    me.polygons.foreach_set('material_index',D['S']);iv=me.attributes.new('ins','FLOAT','POINT');iv.data.foreach_set('value',[.55 if name.startswith(('hall','barrow')) else 1.]*len(me.vertices))
    if fix:
        bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.0008);bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
    return ob
for pc in PIECES:
    ob=mk(pc['name'],pc,not pc['name'].startswith('water'))
    if 'shell' in pc:
        sh=mk(pc['name']+'s',pc['shell'],False);bpy.ops.object.select_all(action='DESELECT');sh.select_set(True);ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.join()
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.shade_smooth_by_angle(angle=.62);ob.data.calc_loop_triangles();pc['ob']=ob;BY[pc['name']]=pc;print(pc['name'],len(ob.data.loop_triangles),flush=True)
# lit: the painted colour becomes a surface, flames and crystals shine
def lit(on,GL=3.):
    for n in('wood','glow'):
        tr=MT[n].node_tree;e=[q for q in tr.nodes if q.type=='EMISSION'][0];o=[q for q in tr.nodes if q.type=='OUTPUT_MATERIAL'][0];b=[q for q in tr.nodes if q.type=='BSDF_DIFFUSE'] or [tr.nodes.new('ShaderNodeBsdfDiffuse')]
        if n=='wood' and not b[0].inputs[0].links:tr.links.new(e.inputs[0].links[0].from_socket,b[0].inputs[0])
        e.inputs[1].default_value=GL if on and n=='glow' else 1.;tr.links.new((b[0] if on and n=='wood' else e).outputs[0],o.inputs[0])
LO=[]
def lamps(pc):
    for o in LO:bpy.data.objects.remove(o)
    LO.clear()
    for i,(p,c,e,r) in enumerate(pc['lit']):l=bpy.data.lights.new('l%d'%i,'POINT');l.energy=e*2.4;l.color=c;l.shadow_soft_size=r;o=bpy.data.objects.new('l%d'%i,l);o.location=(p[0],-p[2],p[1]);sc.collection.objects.link(o);LO.append(o)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.13,.18,1);w.node_tree.nodes['Background'].inputs[1].default_value=.35;ALL=[p['ob'] for p in PIECES]
if PREV:
    lit(True,1.25);sc.cycles.samples=40;sc.cycles.use_denoising=True;sc.view_settings.view_transform='Standard';c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(c);sc.camera=c
    def shot(n,show,at,to,f=20,s=(760,520)):
        for o in ALL:o.hide_render=o.name not in show
        c.location=(at[0],-at[2],at[1]);T_=V3((to[0],-to[2],to[1]));c.rotation_euler=(T_-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=f;sc.render.resolution_x,sc.render.resolution_y=s;sc.render.filepath='/tmp/house_%s.png'%n;bpy.ops.render.render(write_still=True)
    lamps(BY['hall_0']);shot('h0',['hall_0','gate_0','lever_0','water_0'],(0,3.2,15),(0,1.6,0));shot('h1',['hall_0','water_0'],(0,2.2,-7.6),(0,2.4,-16));shot('h2',['hall_0','water_0'],(4,3,3),(11,1,12));lamps(BY['hall_1']);shot('h3',['hall_1','water_1'],(0,4.2,11.4),(0,1.8,-2));sys.exit()
SZ=2048
def bakeim(names,SZ,fn,smp,lite):
    im=bpy.data.images.new(fn,SZ,SZ,float_buffer=lite is not None);im.colorspace_settings.name='sRGB' if lite is None else 'Non-Color';obs=[BY[n]['ob'] for n in names]
    for o in ALL:o.hide_render=o not in obs and not(lite and o.name in lite);o.location=(0,0,0)
    if lite is None:
        for i,o in enumerate(obs):o.location=((i%4)*14,40+(i//4)*14,0)
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True);l=o.data.uv_layers.new(name='uv');o.data.uv_layers.active=l;l.active_render=True
    bpy.context.view_layer.objects.active=obs[0];bpy.context.view_layer.update();bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0010,area_weight=.4);bpy.ops.object.mode_set(mode='OBJECT')
    for n in('wood','glow'):t=MT[n].node_tree.nodes.new('ShaderNodeTexImage');t.image=im;MT[n].node_tree.nodes.active=t
    sc.cycles.samples=smp;sc.cycles.max_bounces=5;bpy.ops.object.bake(type='COMBINED' if lite is not None else 'EMIT',margin=3)
    if lite is not None:a=np.zeros(SZ*SZ*4,np.float32);im.pixels.foreach_get(a);np.save('/tmp/%s.npy'%fn,a.reshape(SZ,SZ,4)[::-1,:,:3].copy());print('baked',fn,flush=True);return
    im.filepath_raw='/tmp/%s.png'%fn;im.file_format='PNG';im.save();print('baked',fn,flush=True)
import cv2,numpy as np
def soft(fn):   # from the float bake: smooth the grain within a stone, lift the darks (phones show them as black), save with fine noise so soft light has no steps
    a=np.load('/tmp/%s.npy'%fn);a=np.clip(a,0,4)**(1/2.2);a=cv2.bilateralFilter(a,5,.10,2.);a=cv2.bilateralFilter(a,5,.06,2.);l=a.mean(2,keepdims=True);a=l+(a-l)*.86;a=np.clip(a,0,1.15);a=a**.74;a=a/(1+.12*a**4);rg=np.random.default_rng(1)
    a=a*255+rg.uniform(-.5,.5,a.shape[:2])[:,:,None];cv2.imwrite('/tmp/%s.png'%fn,np.clip(a,0,255).round().astype(np.uint8)[:,:,::-1])
ONLY='rest' in sys.argv
if not ONLY:lit(True,1.25);lamps(BY['hall_0']);bakeim(['hall_0','gate_0','lever_0'],SZ,'hall0',40,[]);lamps(BY['hall_1']);bakeim(['hall_1'],SZ,'hall1',40,[]);soft('hall0');soft('hall1')
lit(False);lamps(dict(lit=[]));REST=['chest_0','lid_0','bell_0','bell_1','bell_2','bellpost','barrow','water_0','water_1','v_ladle','v_rod','v_broom','v_lamp','v_mat','v_rack','v_basket'];bakeim(REST,1024,'hall2',14,None)
exec(_src[_src.index("def dump(o"):_src.index("def far(o,r)")])
import fillsheet
for i,(nm,ns) in enumerate((('hallkit0',['hall_0','gate_0','lever_0']),('hallkit1',['hall_1']),('hallkit2',REST))):
    if ONLY and i<2:continue
    Image.open('/tmp/hall%d.png'%i).convert('RGB').save('models/%s_color.webp'%nm,quality=88 if i==2 else 93,method=6);write(nm,[(n,dump(BY[n]['ob'],BY[n]['off'])) for n in ns]);fillsheet.do(nm,True)
print('ALL DONE')
