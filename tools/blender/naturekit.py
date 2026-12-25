"""Dec 25: naturekit.glb: folded-paper nature and story pieces with their own vertex colours. python3 -I naturekit.py <out dir>
log_big_* fallen giants, lily_*, drift_*, vine_*, fire_logs, flame_*, rune_stone_*, ruin_*, shrine, cave, wreck, butterfly, fish, frog, rabbit"""
import sys,json,numpy as np
R=np.random.default_rng(25);K={}
hx=lambda h:np.array([(h>>16)&255,(h>>8)&255,h&255])/255
V=lambda *a:np.array(a,float)
class M:
    def __init__(s,n):s.P=[];s.C=[];s.N=[];K[n]=s
    def tri(s,a,b,c,col,out=None):
        a,b,c=map(lambda q:np.asarray(q,float),(a,b,c));n=np.cross(b-a,c-a);l=np.linalg.norm(n)
        if l<1e-10:return
        n/=l
        if out is not None and np.dot(n,(a+b+c)/3-out)<0:b,c=c,b;n=-n
        s.P+=[a,b,c];s.N+=[n]*3;s.C+=[np.clip(col,0,1)]*3
    def quad(s,a,b,c,d,col,out=None):s.tri(a,b,c,col,out);s.tri(a,c,d,np.asarray(col)*R.uniform(.96,1.04),out)
    def tube(s,path,rad,col,n=8,cap=None,moss=None,jit=.12,capn=0):
        path=[np.asarray(p,float) for p in path];rings=[];ph=R.uniform(0,6);prev=None
        J=1+jit*R.uniform(-1,1,n)
        for i,p in enumerate(path):
            t=path[min(i+1,len(path)-1)]-path[max(i-1,0)];t/=np.linalg.norm(t);u=np.cross(t,V(0,1,0) if abs(t[1])<.9 else V(1,0,0)) if prev is None else prev-t*np.dot(prev,t);u/=np.linalg.norm(u);prev=u;v=np.cross(t,u)
            rings.append([p+rad[i]*J[k]*(1+jit*.5*R.uniform(-1,1))*(np.cos(ph+k*6.2832/n)*u+np.sin(ph+k*6.2832/n)*v) for k in range(n)])
        for i in range(len(path)-1):
            c0=(path[i]+path[i+1])/2
            for k in range(n):
                a,b,c,d=rings[i][k],rings[i][(k+1)%n],rings[i+1][(k+1)%n],rings[i+1][k];m=(a+b+c+d)/4-c0;up=m[1]/(np.linalg.norm(m)+1e-9);cl=np.asarray(col)*R.uniform(.78,1.12)*(.78+.25*(up*.5+.5))
                if moss and up>moss+R.uniform(-.25,.25):cl=hx(R.choice([0x74863e,0x637a36,0x84934a]))*R.uniform(.85,1.1)
                s.quad(a,b,c,d,cl,c0)
        if cap is not None:
            for e,r in ((0,rings[0]),(-1,rings[-1])):
                c=path[e]
                for k in range(n):
                    a,b=r[k],r[(k+1)%n];A,B=c+(a-c)*.62,c+(b-c)*.62;o=path[1] if e==0 else path[-2]
                    s.quad(a,b,B,A,np.asarray(cap)*.72,o);s.tri(A,B,c,np.asarray(cap)*R.uniform(.92,1.06),o)
        return rings
    def blob(s,c,r,col,n=8,top=None,jit=.16,rows=4,flat=0,tw=.4):
        c=np.asarray(c,float);r=np.ones(3)*r if np.isscalar(r) else np.asarray(r,float);G=[]
        for i in range(rows+1):
            t=np.pi*i/rows;G.append([c+r*V(np.sin(t)*np.cos(k*6.2832/n+i*tw),np.cos(t),np.sin(t)*np.sin(k*6.2832/n+i*tw))*(1+jit*R.uniform(-1,1)) for k in range(n)] if 0<i<rows else [c+r*V(0,np.cos(t),0)]*n)
        for i in range(rows):
            for k in range(n):
                q=[G[i][k],G[i][(k+1)%n],G[i+1][(k+1)%n],G[i+1][k]];y=(sum(q)/4-c)[1]/r[1];cl=np.asarray(top if top is not None and y>.35+R.uniform(-.2,.2) else col)*R.uniform(.88,1.08)*(.8+.22*y)
                s.quad(*q,cl,c)
    def box(s,c,h,col,rot=0,tilt=0,jit=.06):
        c=np.asarray(c,float);h=np.asarray(h,float);q=[]
        for x in(-1,1):
            for y in(-1,1):
                for z in(-1,1):p=V(x,y,z)*h*(1+jit*R.uniform(-1,1,3));p=V(p[0]*np.cos(tilt)-p[1]*np.sin(tilt),p[0]*np.sin(tilt)+p[1]*np.cos(tilt),p[2]);q.append(c+V(p[0]*np.cos(rot)+p[2]*np.sin(rot),p[1],-p[0]*np.sin(rot)+p[2]*np.cos(rot)))
        for f in((0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)):s.quad(*[q[i] for i in f],np.asarray(col)*R.uniform(.86,1.08)*(1.08 if f==(2,3,7,6) else 1),c)
    def shroom(s,p,h,cap,stem=0xe9dcc0):
        p=np.asarray(p,float);s.tube([p,p+V(.01,h*.75,0)],[h*.13,h*.1],hx(stem),5,jit=.05);t=p+V(.01,h*.7,0);n=7;w=h*.42;ring=[t+V(np.cos(k*6.2832/n)*w,R.uniform(-.02,.02)*h,np.sin(k*6.2832/n)*w) for k in range(n)];tp=t+V(0,h*.34,0)
        for k in range(n):s.tri(ring[k],ring[(k+1)%n],tp,hx(cap)*R.uniform(.85,1.1),t);s.tri(ring[k],ring[(k+1)%n],t-V(0,.02*h,0),hx(0xf0e2c4)*.8,tp)
    def leaf(s,p,a,L,w,tilt,col,fold=.25):
        p=np.asarray(p,float);u=V(np.cos(a)*np.cos(tilt),np.sin(tilt),np.sin(a)*np.cos(tilt));v=V(-np.sin(a),0,np.cos(a));m=p+u*L*.45;e=p+u*L;l=m+v*w+V(0,w*fold,0);q=m-v*w+V(0,w*fold,0);col=np.asarray(col)
        for A,B,C,k in((p,l,m,1),(l,e,m,.95),(p,m,q,.82),(q,m,e,.78)):s.tri(A,B,C,col*k,p-V(0,5,0))
BARK,DARK,WOOD,MOSS=hx(0x6d5743),hx(0x4d3d31),hx(0xc9a374),hx(0x74863e)
# fallen giants
for v,(L,r0) in enumerate(((4.6,.42),(3.4,.34),(5.6,.5))):
    m=M(f'log_big_{v}');n=9;xs=np.linspace(-L/2,L/2,9);path=[V(x,r0*.78+.05*np.sin(x*1.7+v),.13*np.sin(x*.9+v)) for x in xs];m.tube(path,[r0*(1.12-.34*i/8) for i in range(9)],BARK,n,cap=WOOD,moss=.25,jit=.1)
    for q in range(7):   # root plate
        a=q*.9+R.uniform(-.2,.2);b=path[0]+V(.05,0,0);e=b+V(-R.uniform(.25,.7),np.sin(a)*r0*R.uniform(1.4,2),np.cos(a)*r0*R.uniform(1.4,2.1));e[1]=max(e[1],.02);m.tube([b,(b+e)/2+V(-.1,.04,0),e],[r0*.3,r0*.18,r0*.05],DARK,5,moss=.5)
    for q in range(3):x=R.uniform(-.1,.42)*L;b=V(x,r0*1.3,0);m.tube([b,b+V(R.uniform(-.1,.3),R.uniform(.25,.5),R.uniform(-.35,.35))],[.09,.045],BARK,5,cap=WOOD)
    for q in range(6):   # shelf fungus on the side
        x=R.uniform(-.35,.4)*L;sd=R.choice([-1,1]);y=r0*R.uniform(.6,1.2);c=V(x,y,sd*r0*.86);w=R.uniform(.1,.2);h=[c+V(np.cos(k)*w,0,sd*np.sin(k)*w) for k in np.linspace(0,np.pi,6)];o=c-V(0,1,0)
        for k in range(5):m.tri(h[k],h[k+1],c+V(0,w*.34,0),hx(0xd98a4a)*R.uniform(.85,1.1),o);m.tri(h[k],h[k+1],c-V(0,w*.1,0),hx(0xf0dcb4)*.85,c+V(0,1,0))
    for q in range(9):x=R.uniform(-.45,.45)*L;m.shroom(V(x,r0*1.5,R.uniform(-.12,.12)),R.uniform(.09,.2),int(R.choice([0xd9482f,0xe8a23a,0xc9713a])))
    for q in range(12):x=R.uniform(-.48,.48)*L;z=R.uniform(-.8,.8)*r0;[m.leaf(V(x,r0*1.45-abs(z)*.5,z),R.uniform(0,6.28),R.uniform(.16,.32),.035,R.uniform(.3,1.1),hx(R.choice([0x6f8f3c,0x88a548]))) for _ in range(4)]
# lily pads
for v in range(3):
    m=M(f'lily_{v}')
    for q in range((7,5,9)[v]):
        for _ in range(30):
            a=R.uniform(0,6.28);d=R.uniform(0,(.95,.7,1.2)[v]);c=V(np.cos(a)*d,.018+.004*q,np.sin(a)*d)
            if not hasattr(m,'L'):m.L=[]
            r=R.uniform(.14,.27)
            if all(np.linalg.norm(c-e[0])>(r+e[1])*.93 for e in m.L):break
        m.L.append((c,r));o=R.uniform(0,6.28);n=9;col=hx(R.choice([0x5f8f45,0x74a04a,0x4f7f4a,0x8a9a45]));g=[c+V(np.cos(o+k*5.8/n)*r,.012*(k%2)+.01*R.random(),np.sin(o+k*5.8/n)*r) for k in range(n+1)]
        for k in range(n):m.tri(g[k],g[k+1],c,col*(1.05 if k%2 else .86),c-V(0,3,0))
        if q%3==0:
            pc=hx([0xf6e6ee,0xf3b8cc,0xfff2c8][v]);b=c+V(.02,.03,.02)
            for ring,(w,t,l) in enumerate(((8,.35,.13),(6,.8,.11))):
                for k in range(w):m.leaf(b,k*6.2832/w+ring*.3,l,.03,t,pc*(1-.08*ring),.4)
            m.blob(b+V(0,.03,0),.022,hx(0xf2b63a),5,rows=2)
# driftwood
for v in range(3):
    m=M(f'drift_{v}');GR=hx(0xb8a894);L=(1.9,1.3,2.6)[v]
    p=[V(-L/2+L*i/6,.1+.09*np.sin(i*1.3+v)+(.12*i/6 if v==2 else 0),.2*np.sin(i*.8+v*2)) for i in range(7)];m.tube(p,[.12,.115,.1,.09,.075,.05,.02],GR,7,jit=.16)
    for q in range(3+v):
        i=R.integers(1,5);b=p[i];a=R.uniform(0,6.28);l=R.uniform(.3,.7);e=b+V(np.cos(a)*l,R.uniform(.15,.5),np.sin(a)*l);m.tube([b,(b+e)/2+V(0,.07,0),e],[.055,.035,.012],GR*.95,5,jit=.15)
# hanging vines (hang down from y=0)
for v in range(3):
    m=M(f'vine_{v}')
    for q in range(6):
        x=(q-2.5)*.16+R.uniform(-.05,.05);l=R.uniform(.9,2.4);p=[V(x+.05*np.sin(i+q),-l*i/7,.05*np.cos(i*1.3+q)) for i in range(8)];m.tube(p,[.013]*7+[.005],hx(0x5d6a35),3,jit=.05)
        for i in range(1,8):
            for sd in(0,1):m.leaf(p[i],R.uniform(0,6.28),R.uniform(.1,.19),.045,-R.uniform(.3,1.1),hx(R.choice([0x5f8138,0x789a45,0x4c6d33,0x93a84a])))
# campfire: charred teepee of logs with cut ends; flames are separate
m=M('fire_logs')
for q in range(7):
    a=q*.898+R.uniform(-.1,.1);b=V(np.cos(a)*.42,.05,np.sin(a)*.42);e=V(np.cos(a+2.9)*.07,.52+.06*R.random(),np.sin(a+2.9)*.07);mid=b*.45+e*.55
    m.tube([b,b*.7+e*.3],[.062,.058],hx(0x8a6646),6,cap=WOOD);m.tube([b*.7+e*.3,mid],[.058,.054],hx(0x57412f),6);m.tube([mid,e],[.054,.034],hx(0x2c2623),6,cap=hx(0x3a302b))
for q in range(16):a=R.uniform(0,6.28);d=.3*np.sqrt(R.random());m.blob(V(np.cos(a)*d,.02,np.sin(a)*d),R.uniform(.03,.055),hx(R.choice([0x2a2522,0x3a302b,0x8c2f1a,0xd8552a])),5,rows=2)
# folded flame tongues, base 0, height 1; white to red by height is a colour ramp
for v in range(4):
    m=M(f'flame_{v}');n=6;H=[0,.16,.38,.62,.82,1];W=[.2,.34,.3,.2,.1,0];G=[]
    for i in range(6):o=V(.09*np.sin(i*1.5+v*1.7),0,.07*np.cos(i*1.2+v));G.append([o+V(np.cos(k*6.2832/n+i*.35)*W[i],H[i],np.sin(k*6.2832/n+i*.35)*W[i]*.8)*V(1,1,1) for k in range(n)])
    cols=[hx(0xfff0a8),hx(0xffd257),hx(0xffa62e),hx(0xff7a1f),hx(0xf04e18)]
    for i in range(5):
        for k in range(n):m.quad(G[i][k],G[i][(k+1)%n],G[i+1][(k+1)%n],G[i+1][k],cols[i]*(1.04 if k%2 else .88),V(0,H[i]+.05,0))
# story stones. glow parts: colour with b>g>r and b==1.0 -> the game lets them shine at night
ST,ST2,GL=hx(0x8d8a80),hx(0x76766f),V(.45,.93,1.0)
def rune(m,c,s,z,kind):
    L={0:[(0,-1,0,1),(0,.9,.6,.4),(0,.2,.6,-.3)],1:[(-.5,-.9,0,.9),(0,.9,.5,-.9),(-.3,-.1,.3,-.1)],2:[(-.5,0,0,.8),(0,.8,.5,0),(.5,0,0,-.8),(0,-.8,-.5,0),(0,-.2,0,.2)],3:[(0,-1,0,1),(-.5,.5,.5,.5),(-.35,0,.35,0)]}[kind]
    for x0,y0,x1,y1 in L:
        a=c+V(x0*s,y0*s,z);b=c+V(x1*s,y1*s,z);d=b-a;w=np.cross(d/np.linalg.norm(d),V(0,0,1))*s*.09;m.quad(a-w,a+w,b+w,b-w,GL,c+V(0,0,z-1))
def slab(m,h,w,d,lean=0,moss=True):
    n=8;G=[]
    for i,(y,f) in enumerate(((-.3,1.04),(.25,1),(.6,.94),(.86,.8),(1,.45))):G.append([V(np.cos(a)*w*f*(abs(np.cos(a))**-.35 if abs(np.cos(a))>.2 else 1.1)+lean*y,y*h,np.sin(a)*d*f) for a in np.arange(n)*6.2832/n+.39])
    for i in range(4):
        for k in range(n):q=[G[i][k],G[i][(k+1)%n],G[i+1][(k+1)%n],G[i+1][k]];o=V(lean*.5,sum(x[1] for x in q)/4,0);m.quad(*q,(MOSS if moss and (i==3 or (i==0 and R.random()<.5)) and R.random()<.7 else ST)*R.uniform(.84,1.1),o)
    for k in range(n):m.tri(G[4][k],G[4][(k+1)%n],V(lean,h*1.02,0),MOSS*R.uniform(.9,1.1),V(lean,0,0))
for v in range(3):m=M(f'rune_stone_{v}');h=(1.7,1.25,2.2)[v];slab(m,h,.42,.24,(.05,-.08,0)[v]);rune(m,V((.03,-.04,0)[v],h*.55,0),.26,.262,v);
for v in range(3):
    for q in range(4):a=R.uniform(0,6.28);K[f'rune_stone_{v}'].blob(V(np.cos(a)*.6,.05,np.sin(a)*.45),V(.2,.14,.17)*R.uniform(.7,1.2),ST2,6,MOSS,rows=3)
m=M('shrine');   # watcher shrine: stepped base, a stone figure with a round glowing eye, candles, offering bowl
m.box(V(0,.09,0),V(.95,.13,.8),ST2);m.box(V(0,.3,-.05),V(.68,.11,.56),ST);m.tube([V(0,.38,-.1),V(0,.9,-.1),V(0,1.35,-.08),V(0,1.75,-.04)],[.36,.3,.27,.2],ST,8,moss=.55,jit=.08);m.blob(V(0,1.98,0),V(.3,.29,.28),ST,8,MOSS,rows=5,jit=.07)
for k in range(10):a,b=k*.62832,(k+1)*.62832;m.tri(V(np.cos(a)*.1,1.98+np.sin(a)*.1,.3),V(np.cos(b)*.1,1.98+np.sin(b)*.1,.3),V(0,1.98,.31),GL,V(0,1.98,0));m.quad(V(np.cos(a)*.12,1.98+np.sin(a)*.12,.31),V(np.cos(b)*.12,1.98+np.sin(b)*.12,.31),V(np.cos(b)*.16,1.98+np.sin(b)*.16,.27),V(np.cos(a)*.16,1.98+np.sin(a)*.16,.27),ST2*.6,V(0,1.98,0))
for sd in(-1,1):m.tube([V(sd*.3,1.45,-.05),V(sd*.42,1.05,.1),V(sd*.14,.86,.3)],[.09,.08,.07],ST,6,moss=.6)
rune(m,V(0,1.12,0),.12,.235,2);m.tube([V(0,.41,.34),V(0,.5,.34)],[.1,.19],hx(0x9a7a55),8)
for x,h in((-.62,.2),(-.5,.13),(.55,.17),(.68,.24)):m.tube([V(x,.22,.55),V(x,.22+h,.55)],[.045,.04],hx(0xf0e6cf),6,cap=hx(0xf0e6cf),jit=.04);m.tri(V(x-.02,.22+h,.55),V(x+.02,.22+h,.55),V(x,.3+h,.55),hx(0xffc45a),V(x,.2,0))
m=M('ruin_arch')
for sd in(-1,1):
    y=0
    for i in range(5):h=.26;m.box(V(sd*1.15+R.uniform(-.04,.04),y+h-.08,0),V(.34,h,.36),(ST,ST2)[i%2],R.uniform(-.08,.08));y+=h*2-.02
for i in range(7):
    if i==5:continue
    a=np.pi*(i+.5)/7;m.box(V(np.cos(a)*1.17,2.45+np.sin(a)*1.0,0),V(.3,.25,.34),(ST,ST2)[i%2],0,a-np.pi/2)
for q in range(4):m.box(V(R.uniform(-.9,.9),.1,R.uniform(.5,1.1)),V(.24,.16,.2)*R.uniform(.7,1.2),ST2,R.uniform(0,3),R.uniform(-.4,.4))
rune(m,V(0,3.44,0),.17,.37,3)
for q in range(14):x=R.uniform(-1.4,1.4);m.leaf(V(x,2.45+np.sqrt(max(0,2.0-x*x))*.85,R.uniform(-.3,.35)),R.uniform(0,6.28),.24,.06,-.4,hx(0x6f8f3c))
m=M('ruin_wall')
for i in range(4):
    for k in range(6-i-(i>1)):x=-1.9+k*.72+(i%2)*.3;m.box(V(x,.2+i*.38,R.uniform(-.04,.04)),V(.35,.2,.27),(ST,ST2)[(i+k)%2]*(1 if i<3 else 1.05),R.uniform(-.05,.05))
for q in range(6):m.box(V(R.uniform(-2,2),.08,R.uniform(.45,1.2)),V(.22,.14,.18)*R.uniform(.6,1.2),ST2,R.uniform(0,3),R.uniform(-.5,.5))
for q in range(16):m.leaf(V(R.uniform(-1.9,1.4),R.uniform(.4,1.5),.28),R.uniform(0,3.14),.2,.05,-.3,hx(0x7d9440))
m=M('cave')   # sealed cave mouth: big boulders round a dark opening with a carved door stone
for i,(x,y,z,s) in enumerate(((-1.9,.7,0,1.15),(1.95,.75,-.1,1.2),(-1.5,2.1,-.2,1.05),(1.45,2.2,-.25,1.1),(0,3.0,-.35,1.2),(-2.9,.35,.3,.8),(2.9,.4,.2,.85),(0,2.2,-1.6,1.9))):m.blob(V(x,y,z),V(s,s*.92,s*.85),(ST,ST2)[i%2],9,MOSS,rows=5,jit=.12)
m.quad(V(-1.3,-.3,-.35),V(1.3,-.3,-.35),V(1.15,2.4,-.5),V(-1.15,2.4,-.5),hx(0x15171c),V(0,1,-3));m.tube([V(.12,.92,-.02),V(.12,.92,.26)],[.95,.92],ST,12,cap=ST2,jit=.05)
for k in range(4):a=k*1.5708+.4;rune(m,V(.12+np.cos(a)*.5,.92+np.sin(a)*.5,.0),.15,.3,k)
rune(m,V(.12,.92,0),.2,.3,2)
m=M('wreck')   # old fishing boat, ribs showing, lying on its side
WD,WD2=hx(0x7a6350),hx(0x5d4b3e);L=7.2;pr=[];nx=11
for i in range(nx):
    t=i/(nx-1);x=-L/2+L*t;w=1.35*np.sin(np.pi*min(1,.18+t*.86))**.6;h=1.25+.75*abs(t-.45)**1.6*2;pr.append([V(x,h*(.02+.98*a),s_*w*np.sin(a*1.57)**.6) for s_ in(1,-1) for a in (0,.25,.5,.75,1)])
for i in range(nx-1):
    for s_ in(0,5):
        for a in range(4):
            if s_==5 and 3<i<8 and a>0:continue
            if R.random()<.07:continue
            m.quad(pr[i][s_+a],pr[i+1][s_+a],pr[i+1][s_+a+1],pr[i][s_+a+1],(WD if a%2 else hx(0x6f7f86))*R.uniform(.8,1.1),V(pr[i][s_][0],.9,0));m.quad(pr[i][s_+a]*V(1,1,.96),pr[i][s_+a+1]*V(1,1,.96),pr[i+1][s_+a+1]*V(1,1,.96),pr[i+1][s_+a]*V(1,1,.96),WD2*.7,V(pr[i][s_][0],.9,9 if s_ else -9))
for i in range(nx):
    for s_ in(0,5):m.tube([pr[i][s_+a]*V(1,1,1.02) for a in range(5)],[.07,.06,.06,.055,.045],WD2,4)
m.tube([V(-L/2,.0,0),V(0,-.05,0),V(L/2,.05,0)],[.12]*3,WD2,5);m.tube([V(-.4,.2,0),V(-.2,2.2,.1),V(.3,3.9,.4)],[.13,.11,.07],WD,6,cap=WOOD);m.box(V(-2,1.35,0),V(.75,.55,.6),hx(0xa8533c));m.box(V(-2,1.98,0),V(.9,.07,.72),WD2)
k_=K['wreck'];a=.42;q=np.array(k_.P);n_=np.array(k_.N);rt=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]);q=q@rt.T;q[:,1]-=.25;k_.P=list(q);k_.N=list(n_@rt.T)
m=M('butterfly')   # wings in x (the game flaps them by |x|), white: tinted per butterfly
for sd in(-1,1):
    for p in((V(0,0,.05),V(.9,0,.75),V(1.0,0,.1),V(0,0,-.05)),(V(0,0,-.02),V(.75,0,-.05),V(.6,0,-.7),V(0,0,-.15))):q=[x*V(sd,1,1) for x in p];m.quad(*q,V(1,1,1),V(0,-3,0));m.tri(q[0]*.3+q[1]*.7+V(0,.01,0),q[1]+V(0,.01,0),q[2]+V(0,.01,0),V(.25,.2,.2),V(0,-3,0))
m.tube([V(0,.02,-.35),V(0,.03,0),V(0,.02,.32)],[.03,.05,.03],V(.15,.12,.12),4)
m=M('fish')
c=hx(0x8a9aa0);sh=[(-.5,.02,.02),(-.32,.05,.1),(0,.09,.17),(.28,.08,.13),(.46,.04,.06),(.52,.01,.01)];G=[[V(np.cos(a)*w,np.sin(a)*h,z) for a in np.arange(6)*1.0472] for z,w,h in sh]
for i in range(5):
    for k in range(6):q=[G[i][k],G[i][(k+1)%6],G[i+1][(k+1)%6],G[i+1][k]];y=sum(x[1] for x in q)/4;m.quad(*q,(hx(0x55707a) if y>.03 else hx(0xe0905a) if y>-.05 else hx(0xe9e4d4))*R.uniform(.9,1.08),V(0,0,sum(x[2] for x in q)/4))
for a,b,d in((V(0,0,-.46),V(0,.17,-.74),V(0,-.15,-.72)),(V(0,.15,.08),V(0,.27,-.08),V(0,.13,-.16))):m.tri(a,b,d,hx(0xc97a4a),V(-1,0,0));m.tri(a,b,d,hx(0xc97a4a)*.9,V(1,0,0))
m=M('frog');g_=hx(0x7da33f);m.blob(V(0,.1,-.02),V(.12,.09,.16),g_,8,g_*1.12,rows=4,jit=.05);m.blob(V(0,.14,.14),V(.1,.065,.09),g_*1.06,7,rows=3,jit=.04)
for sd in(-1,1):m.blob(V(sd*.06,.21,.15),.032,hx(0xe8c13a),5,rows=3,jit=0);m.blob(V(sd*.075,.215,.17),.018,V(.08,.08,.08),4,rows=2,jit=0);m.blob(V(sd*.13,.07,-.08),V(.05,.055,.11),g_*.9,6,rows=3);m.tube([V(sd*.09,.09,.12),V(sd*.13,.01,.17)],[.025,.018],g_*.9,4);m.tube([V(sd*.15,.02,-.16),V(sd*.19,.01,.02)],[.022,.03],g_*.85,4)
m=M('rabbit');g_=hx(0xa88b6c);m.blob(V(0,.17,-.06),V(.115,.135,.19),g_,8,g_*1.08,rows=5,jit=.03,tw=0);m.blob(V(0,.19,.09),V(.085,.1,.12),g_*1.03,8,rows=4,jit=.03,tw=0);m.blob(V(0,.32,.19),V(.08,.082,.11),g_*1.08,8,rows=4,jit=.02,tw=0);m.blob(V(0,.29,.285),V(.045,.038,.035),V(.93,.88,.8),6,rows=3,jit=.02,tw=0);m.blob(V(0,.17,-.26),.05,V(.97,.95,.9),6,rows=3,tw=0)
for sd in(-1,1):
    b=V(sd*.036,.375,.15);t=b+V(sd*.03,.2,-.07);w=.028
    for a_,b_,c_ in((b-V(w,0,0),b+V(w,0,0),1),):
        md=(b+t)/2+V(0,.02,0);m.tri(a_,md+V(-w*1.1,0,0),b_,g_,V(0,.4,-1));m.tri(b_,md+V(-w*1.1,0,0),md+V(w*1.1,0,0),g_,V(0,.4,-1));m.tri(md-V(w*1.1,0,0),md+V(w*1.1,0,0),t,g_*1.05,V(0,.4,-1));o=V(0,0,.012);m.tri(a_*.8+b_*.2+o,b_*.8+a_*.2+o,md+o,hx(0xd9a08c),V(0,.4,-1));m.tri(md+V(-w*.6,0,.012),md+V(w*.6,0,.012),t*.8+md*.2+o,hx(0xd9a08c),V(0,.4,-1))
    m.blob(V(sd*.074,.345,.215),.015,V(.07,.05,.05),4,rows=2,jit=0);m.blob(V(sd*.085,.1,-.1),V(.045,.085,.1),g_*.92,6,rows=3,jit=.03,tw=0);m.blob(V(sd*.085,.022,-.05),V(.032,.024,.09),g_*.9,5,rows=2,jit=0,tw=0);m.tube([V(sd*.045,.17,.13),V(sd*.045,.02,.17)],[.034,.024],g_*.96,5,jit=.03);m.blob(V(sd*.045,.018,.19),V(.026,.02,.04),g_*1.02,5,rows=2,jit=0,tw=0)
for v in range(4):m=M(f'glyph_{v}');rune(m,V(0,0,0),.5,.0,v)
bb=b'';bv=[];ac=[];me=[]
def add(a,ct,ty,**k):
    global bb
    bv.append(dict(buffer=0,byteOffset=len(bb),byteLength=a.nbytes,target=34963 if ty=='SCALAR' else 34962));bb+=a.tobytes()+b'\0'*(-a.nbytes%4);ac.append(dict(bufferView=len(bv)-1,componentType=ct,count=len(a),type=ty,**k));return len(ac)-1
for n,m in K.items():
    P=np.array(m.P,'<f4');me.append(dict(name=n,primitives=[dict(attributes=dict(POSITION=add(P,5126,'VEC3',min=P.min(0).tolist(),max=P.max(0).tolist()),NORMAL=add(np.array(m.N,'<f4'),5126,'VEC3'),COLOR_0=add(np.array(m.C,'<f4'),5126,'VEC3')),indices=add(np.arange(len(P),dtype='<u4'),5125,'SCALAR'),material=0)]));print(n,len(P)//3,P.min(0).round(2),P.max(0).round(2))
j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(me))))],nodes=[dict(name=m['name'],mesh=i) for i,m in enumerate(me)],meshes=me,materials=[dict(name='vc',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=1),doubleSided=True)],accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(bb))])
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4);open(sys.argv[1]+'/naturekit.glb','wb').write(b'glTF'+(2).to_bytes(4,'little')+(28+len(js)+len(bb)).to_bytes(4,'little')+len(js).to_bytes(4,'little')+b'JSON'+js+len(bb).to_bytes(4,'little')+b'BIN\0'+bb);print(len(bb)//1024,'KB')
