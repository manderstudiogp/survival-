"""Dec 25 k: cragkit.glb: sea stacks (radius 1, height = their aspect), skerries, rock arch (x 0..1 along, metres across), summit crags, snow drifts, axe and rod in the hiker's hand frame,
and far ranges (ranges.json, embedded in FARMT). python3 -I cragkit.py <models dir>"""
src=open(__file__.replace('cragkit','naturekit')).read();exec(src.split("BARK,DARK,WOOD,MOSS=")[0]);TAIL=src[src.index("bb=b'';bv=[]"):].replace('naturekit.glb','cragkit.glb')
import base64
MS=[hx(c) for c in(0x7f9147,0x6c8440,0x93a352)];BAND=[hx(c) for c in(0x8a7f72,0x9b8b76,0x766d66,0xa8957a,0x857a70,0x6f665f)];WET=hx(0x4a4642);SALT=hx(0xb9ae9b);SN=hx(0xeef2f5)
pk=lambda L:L[R.integers(len(L))]
def tuft(m,p,h,cols=(0x9fae55,0x7f9147,0xc2b05a),n=5):
    for k in range(n):a=k*6.2832/n+R.uniform(-.4,.4);d=V(np.cos(a),0,np.sin(a));m.tri(p-V(-d[2],0,d[0])*h*.13,p+V(-d[2],0,d[0])*h*.13,p+V(0,h*R.uniform(.7,1.1),0)+d*h*.35,hx(int(R.choice(cols)))*R.uniform(.9,1.1),p-d-V(0,1,0))
def stack(name,A,n=14,m=None,o0=(0,0),sc=1,tl=None):
    top=m is None;m=m or M(name);tl=tl or (R.uniform(.18,.4),R.uniform(0,6.28));el=R.uniform(.72,.86);eo=R.uniform(0,6.28);ny=max(7,int(A*3.1));ys=[0];
    for i in range(ny):ys.append(ys[-1]+R.uniform(.7,1.3))
    ys=np.array(ys)*A/ys[-1];lx,lz=R.uniform(-.06,.06,2);wl=1.25;G=[];ph=R.uniform(0,6.28)
    # every side is a sheer face that steps back at its own heights; neighbours often step together, so it reads as big split blocks
    rk=np.array([R.uniform(1.02,1.3) for _ in range(n)]);rk=(rk*2+np.roll(rk,1))/3;k0=0
    while k0<n:w_=int(R.integers(2,5));rk[k0%n]-=.27;rk[(k0+w_//2)%n]+=.1;k0+=w_
    rk0=rk.copy();ang=ph+(np.arange(n)+R.uniform(-.28,.28,n))*6.2832/n;half=.62+.1*R.random();low=int(R.integers(n))
    for i,y in enumerate(ys):
        t=y/A
        if 0<i<ny:
            for k in range(n):
                if R.random()<.2:
                    d=R.uniform(.05,.17);rk[k]-=d
                    if R.random()<.6:rk[(k+1)%n]-=d*.8
                elif R.random()<.07:rk[k]+=.1       # small overhang
            if abs(t-half)<.5/ny:                    # a shoulder: one side drops away
                for q in range(4):rk[(low+q)%n]-=.2
        rk=np.clip(rk,.42+.2*(1-t),1.36-.38*t)
        row=[]
        for a,r in zip(ang,rk*R.uniform(.96,1.04,n)):
            x,z=np.cos(a)*r,np.sin(a)*r*el;x,z=x*np.cos(eo)-z*np.sin(eo),x*np.sin(eo)+z*np.cos(eo);dy=0 if i==0 else tl[0]*(np.cos(tl[1])*x+np.sin(tl[1])*z)*min(1,t*2.2)*(1 if i<ny else .8)
            row.append(V(o0[0]+(x+lx*y)*sc,y+dy+(0 if i==0 else R.uniform(-.08,.08)),o0[1]+(z+lz*y)*sc))
        G.append(row)
    for i in range(ny):
        base=BAND[(int(ys[i]*1.7)+len(name))%6];y=(ys[i]+ys[i+1])/2
        for k in range(n):
            q=[G[i][k],G[i][(k+1)%n],G[i+1][(k+1)%n],G[i+1][k]];c=sum(q)/4;nn=np.cross(q[1]-q[0],q[3]-q[0]);up=abs(nn[1])/(np.linalg.norm(nn)+1e-9);sh=(G[i+1][k][0]-o0[0])**2+(G[i+1][k][2]-o0[1])**2<((G[i][k][0]-o0[0])**2+(G[i][k][2]-o0[1])**2)*.86
            col=base*R.uniform(.82,1.14)
            if y<wl:col=WET*R.uniform(.85,1.15)
            elif y<wl+.28:col=SALT*R.uniform(.85,1.05)
            elif up>.42 and sh:col=pk(MS)*R.uniform(.88,1.1)
            s=V(o0[0]+lx*c[1]*sc,c[1],o0[1]+lz*c[1]*sc);m.quad(*q,col,s)
            if up>.42 and sh and y>wl+.5 and R.random()<.5:tuft(m,G[i+1][k]*.5+G[i][k]*.5,.2,n=4)
    T=G[-1];c=sum(T)/n+V(0,.12,0)     # grass cap folded over the edge
    for k in range(n):
        a,b=T[k],T[(k+1)%n];A1=c+(a-c)*1.07-V(0,.08+.12*R.random(),0);B1=c+(b-c)*1.07-V(0,.08+.1*R.random(),0);a2=c+(a-c)*.62+V(0,.06,0);b2=c+(b-c)*.62+V(0,.06,0)
        m.quad(A1,B1,b2,a2,pk(MS)*R.uniform(.9,1.1),V(c[0],0,c[2]));m.tri(a2,b2,c+V(0,.05,0),pk(MS)*R.uniform(.95,1.12),V(c[0],0,c[2]))
    for _ in range(9 if top else 4):a=R.uniform(0,6.28);d=.5*sc*R.random()**.5;tuft(m,c+V(np.cos(a)*d,-.05,np.sin(a)*d),R.uniform(.2,.34))
    for k in range(3):a=R.uniform(0,6.28);s=R.uniform(.3,.5)*sc;top and m.blob(V(np.cos(a)*.95,R.uniform(.75,1.2),np.sin(a)*.95),V(s,s*1.2,s),pk(BAND)*.8,7,jit=.2,rows=4)
for i,A in enumerate((2.2,2.8,3.5,4.3,5.2,6.3)):
    nm=f'stack_{i}';stack(nm,A);a=R.uniform(0,6.28)
    for q in range(1+i%2):a+=R.uniform(1.8,2.8);stack(nm,A*R.uniform(.45,.74),9,K[nm],(np.cos(a)*.72,np.sin(a)*.72),.55)
for v in range(3):
    m=M(f'skerry_{v}');m.blob(V(0,.1,0),V(1,.9,.85),BAND[v]*.72,9,top=BAND[3]*.95,jit=.2,rows=5);m.blob(V(.62,-.1,.3),V(.5,.55,.45),WET*1.2,7,jit=.2,rows=4)
# arch: sections along x 0..1, y relative to the deck line, z in metres
m=M('arch');NS=22;S=[]
for i in range(NS+1):
    t=i/NS;e=abs(2*t-1)**3;th=1.35+4.6*e+R.uniform(-.12,.12);w=1.3+.5*e;j=lambda:R.uniform(.88,1.12)
    S.append([V(t,.02,-w*.72*j()),V(t,.04,w*.72*j()),V(t,-.32,w*j()),V(t,-.32-th*.38,w*1.04*j()),V(t,-.32-th*.8,w*.72*j()),V(t,-.32-th,w*.1),V(t,-.32-th*.8,-w*.72*j()),V(t,-.32-th*.38,-w*1.04*j()),V(t,-.32,-w*j())])
for i in range(NS):
    for k in range(9):
        q=[S[i][k],S[i][(k+1)%9],S[i+1][(k+1)%9],S[i+1][k]];c=(S[i][0]+S[i+1][0])/2-V(0,.9,0);c[2]=0;m.quad(*q,(pk(MS) if k==0 or (k in(1,8) and R.random()<.7) else BAND[(k*2+i//4)%6]*(.72 if k in(4,5) else 1))*R.uniform(.86,1.1),c)
# summit crags: tilted fins of bedded rock with jagged crests
def fin(m,x,z,L,h,w,ry,lean,col,snow):
    n=max(4,int(L/.36));cr=[];lo=[];hi=[];c,s=np.cos(ry),np.sin(ry);P=lambda u,y,v:V(x+u*c+v*s,y,z-u*s+v*c)
    prof=[max(.12,np.sin(np.pi*(i+.35)/(n+.7))**.8*(R.uniform(.88,1.2) if (i+int(L*7))%2 else R.uniform(.5,.76))) for i in range(n+1)]
    for i in range(n+1):
        u=(i/n-.5)*L;y=h*prof[i];cr.append(P(u+R.uniform(-.08,.08)*L/n,y,lean*y));lo.append([P(u,-.5,-w*R.uniform(.8,1.15)),P(u,-.5,w*R.uniform(.8,1.15))]);hi.append([P(u,y*R.uniform(.36,.62),lean*y*.5-w*R.uniform(.45,.85)),P(u,y*R.uniform(.36,.62),lean*y*.5+w*R.uniform(.45,.85))])
    o=V(x,h*.2,z)
    for i in range(n):
        for sd in(0,1):
            oo=(cr[i]+cr[i+1])/2-V(0,h*.3,0)
            m.quad(lo[i][sd],lo[i+1][sd],hi[i+1][sd],hi[i][sd],col*R.uniform(.72,.98),o);cc=SN if snow and sd==1 and R.random()<.8 else col;m.quad(hi[i][sd],hi[i+1][sd],cr[i+1],cr[i],cc*R.uniform(.92,1.12),oo)
    for i,sg in((0,-1),(n,1)):o2=P(0,h*.2,0);m.tri(lo[i][0],lo[i][1],hi[i][0],col*.8,o2);m.tri(lo[i][1],hi[i][1],hi[i][0],col*.85,o2);m.tri(hi[i][0],hi[i][1],cr[i],col,o2)
for v in range(6):
    sn=v>=3;m=M(f'crag_{v}');col=(hx(0x8d8f93) if sn else BAND[v*2%6]*1.02);ry=R.uniform(-.25,.25);ln=R.uniform(.25,.5)
    for q in range(3+v%3):fin(m,R.uniform(-.7,.7),(q-1.3)*.72,R.uniform(1.7,3.4)*(1-.12*q),R.uniform(.9,2.1)*(1-.1*q)*(1.25 if v%3==2 else 1),R.uniform(.38,.55),ry+R.uniform(-.12,.12),ln,col*R.uniform(.9,1.08),sn)
    for q in range(6):a=q*1.05+R.uniform(-.3,.3);s=R.uniform(.16,.42);m.blob(V(np.cos(a)*R.uniform(1.25,1.75),s*.2,np.sin(a)*R.uniform(1.0,1.5)),V(s,s*.75,s*.9),col*R.uniform(.8,1.02),7,top=(SN if sn else pk(MS)) if q%2 else None,jit=.2,rows=4)
    if not sn:[tuft(m,V(R.uniform(-1.5,1.5),.02,R.uniform(-1.4,1.4)),.26) for _ in range(5)]
for v in range(2):   # snow drift: a crescent with a sharp lee edge
    m=M(f'drift_snow_{v}');n=10;L=2.6+v
    for i in range(n):
        a,b=[(k/n-.5)*2 for k in(i,i+1)];f=lambda t:(V(t*L,-.3,-1.1*(1-t*t)-.1),V(t*L,(1-t*t)*(.62+.1*np.sin(t*5+v)),.15+.35*t*t),V(t*L,-.3,.75*(1-t*t)+.45*t*t+.1));p,q=f(a),f(b);m.quad(p[0],q[0],q[1],p[1],SN*R.uniform(.97,1.02),V(0,-2,0));m.quad(p[1],q[1],q[2],p[2],hx(0xcfdbe6)*R.uniform(.97,1.03),V(0,-2,0))
# tools, in the frame of the hand (they hang down -y)
def lathe(m,pts,col,n=8,cx=0,cz=0,ax=1):
    for (y0,r0),(y1,r1) in zip(pts,pts[1:]):
        for k in range(n):
            a,b=k*6.2832/n,(k+1)*6.2832/n;f=(lambda a,r,y:V(cx+np.cos(a)*r,y,cz+np.sin(a)*r)) if ax==1 else (lambda a,r,y:V(cx+y,ax+np.cos(a)*r,cz+np.sin(a)*r));c=V(cx,(y0+y1)/2,cz) if ax==1 else V(cx+(y0+y1)/2,ax,cz)
            m.quad(f(a,r0,y0),f(b,r0,y0),f(b,r1,y1),f(a,r1,y1),np.asarray(col)*(.86+.2*(k%2)),c)
m=M('axe');HK=hx(0xb98245);path=[V(0,.075,-.02),V(0,.05,-.006),V(0,-.05,.006),V(0,-.22,.0),V(0,-.4,-.008),V(0,-.6,0)];m.tube(path,[.03,.027,.021,.019,.02,.022],HK,8,cap=HK*1.2,jit=.02)
for k in range(4):lathe(m,[(.0-k*.032,.026),(-.026-k*.032,.026)],hx(0x8c2f24)*(1 if k%2 else .85),8)
ST,BR=hx(0x59626a),hx(0xcfd8dc)
prof=[(-.075,.036,.042),(-.03,.04,.044),(.03,.036,.034),(.09,.05,.016),(.135,.082,.004)]   # z, half height, half thickness
Q=[[V(sx*t,-.55+sy*h*(1.25 if sy<0 and z>.08 else 1),z) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))] for z,h,t in prof]
for i in range(4):
    for k in range(4):m.quad(Q[i][k],Q[i][(k+1)%4],Q[i+1][(k+1)%4],Q[i+1][k],(BR if i==3 else ST*(1.15 if i==2 else 1))*R.uniform(.94,1.06),V(0,-.55,(prof[i][0]+prof[i+1][0])/2))
m.quad(*Q[0],ST*.8,V(0,-.55,0));m.quad(*Q[4],BR,V(0,-.55,0));m.tube([V(0,-.602,0),V(0,-.612,0)],[.016,.012],hx(0xe0c08c),6,jit=0)
m=M('rod');CK=hx(0xd9b98a);RDK=hx(0x2f5a4a)
lathe(m,[(.13,.012),(.125,.024),(.06,.022),(.02,.026),(-.1,.022),(-.16,.017)],CK);lathe(m,[(-.16,.02),(-.19,.02)],hx(0xc9a24a));yy=np.linspace(-.19,-1.9,9);rr=np.linspace(.0135,.0045,9);lathe(m,list(zip(yy,rr)),RDK,6)
for i in range(1,9):lathe(m,[(yy[i]+.012,rr[i]+.004),(yy[i]-.012,rr[i]+.004)],hx(0xc8432f if i%2 else 0xf0e2c4),6);z=rr[i]+.02;m.tube([V(0,yy[i]+.012,rr[i]),V(0,yy[i],z),V(0,yy[i]-.012,rr[i])],[.003]*3,BR,3,jit=0)
m.tube([V(0,-.13,.015),V(0,-.13,.055)],[.009,.009],ST,5,jit=0);lathe(m,[(-.03,.0),(-.03,.045),(-.024,.045),(-.024,.03),(.024,.03),(.024,.045),(.03,.045),(.03,0)],ST*1.3,9,0,.085,-.13)
lathe(m,[(-.022,.036),(.022,.036)],hx(0xe8e0c8),9,0,.085,-.13);m.tube([V(.03,-.13,.085),V(.05,-.13,.085),V(.052,-.165,.085)],[.005,.005,.005],BR,4,jit=0);m.blob(V(.066,-.167,.085),V(.016,.012,.012),hx(0x8c2f24),6,rows=3,jit=0,tw=0)
RG={}
def far(name,seed,n=26,isle=False):
    """a far range: ridged height field, eroded a little, cut to facets; x,z in -1..1, y 0..0.6"""
    r=np.random.default_rng(seed);g=np.linspace(-1,1,n);X,Z=np.meshgrid(g,g,indexing='ij');X=X+r.uniform(-.6,.6,X.shape)/n;Z=Z+r.uniform(-.6,.6,X.shape)/n
    pk_=[(r.uniform(-.62,.62),r.uniform(-.3,.3),r.uniform(.55,1)) for _ in range(4)];pk_[0]=(r.uniform(-.15,.15),0,1.05);H=np.zeros_like(X)
    for x,z,h in pk_:
        d=np.hypot(X-x,(Z-z)*1.15);a=np.arctan2(Z-z,X-x);H=np.maximum(H,h*np.clip(1-d*(1.28-.24*np.abs(np.cos(a*2.5+x*9))-.16*np.abs(np.sin(a*4+z*7))),0,1)**(1.28 if not isle else .9))
    for f,am in((3,.10),(6,.05)):q=r.uniform(0,6,4);H=H*(1+am*2*(np.abs(np.sin(X*f+q[0])*np.cos(Z*f+q[1]))-.5))
    ed=np.clip((1-np.maximum(np.abs(X),np.abs(Z)))*5,0,1);H=H*ed+r.uniform(0,.018,X.shape)*(H>.02);H*=.6/H.max();T=[];C=[];pal=[(96,108,96),(112,112,104),(130,122,112)] if not isle else [(84,104,72),(104,112,82),(122,116,102)]
    for i in range(n-1):
        for k in range(n-1):
            q=[(X[a,b],H[a,b],Z[a,b]) for a,b in((i,k),(i+1,k),(i+1,k+1),(i,k+1))];t=((q[0],q[2],q[1]),(q[0],q[3],q[2])) if abs(q[0][1]-q[2][1])<abs(q[1][1]-q[3][1]) else ((q[0],q[3],q[1]),(q[1],q[3],q[2]))
            for a in t:
                if max(p[1] for p in a)<.012:continue
                y=sum(p[1] for p in a)/3/.6;T.append([c for p in a for c in p]);c=pal[min(2,int(y*3.4+r.uniform(-.4,.4)) if y>0 else 0)];k_=r.uniform(.88,1.1);C.append([min(255,int(v*k_)) for v in c])
    RG[name]=(base64.b64encode((np.clip(np.array(T),-1.6,1.6)*2e4).astype('<i2').tobytes()).decode(),base64.b64encode(np.array(C,np.uint8).tobytes()).decode());print(name,len(T))
far('a',3);far('b',11);far('c',29);far('i',41,17,True);far('j',52,17,True)
json.dump([RG[k] for k in 'abcij'],open(sys.argv[1]+'/../../work/ranges.json','w'))
exec(TAIL)
