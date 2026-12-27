"""Dec 26 n: coastkit.glb: what grows and lies on the cliffs, sea stacks, the giant's face and the trailhead arch. python3 -I coastkit.py <out dir>, then packglb.py.
turf_* (hangs over an edge at z=0, +z is the drop), drape_* (hangs on a wall facing +z, top at y=0), heath_*, dune_*, windpine_*, salal_*, thrift, tide_*, kelp, roots_* (on a wall or slab), moss_*,
urn, urn_broken, column, cairn, bowl, board, ropepost, birdbox, antlers. Every plant has a lighter _far"""
src=open(__file__.replace('coastkit','naturekit')).read();exec(src.split("BARK,DARK,WOOD,MOSS=")[0]);TAIL=src[src.index("bb=b'';bv=[]"):].replace('naturekit.glb','coastkit.glb')
U=R.uniform;pk=lambda L:hx(L[int(R.integers(len(L)))])
GR=(0x76823c,0x67753a,0x8a8c42,0x9a9448);STRAW=(0xc9ad62,0xb99a55,0xd4bd78,0xa79a50);AUT=(0xb5532a,0xc9772f,0xd6a240,0x93402a,0x7d8440);HEA=(0x8d5a78,0x9d6a83,0x7a4c62,0xb07a6a);MO=(0x5f6f34,0x51602d,0x707a3a,0x475528)
BK=hx(0x6d5743);SOIL=hx(0x5b4636);ST=(0x8f8577,0xa19481,0x7b7268);WD=hx(0x8a6a48);CLAY=hx(0xb06a45)
def blade(m,p,a,h,w,lean,col,seg=2):
    p=np.asarray(p,float);d=V(np.cos(a),0,np.sin(a));s=V(-d[2],0,d[0])*w/2;q0=(p-s,p+s)
    for i in range(1,seg+1):
        t=i/seg;c=p+V(0,h*(t-.32*t*t*abs(lean)),0)+d*h*lean*t*t
        if i==seg:m.tri(q0[0],q0[1],c,col*(.9+.2*t),p-V(0,3,0))
        else:k=1-.35*t;q1=(c-s*k,c+s*k);m.quad(q0[0],q0[1],q1[1],q1[0],col*(.72+.3*t),p-V(0,3,0));q0=q1
def clump(m,p,n,h,cols,r=.12,w=.07,lean=(.2,.8),seg=2):
    for _ in range(n):a=U(0,6.283);d=r*np.sqrt(U(0,1));blade(m,np.asarray(p,float)+V(np.cos(a)*d,0,np.sin(a)*d),a+U(-.5,.5),h*U(.65,1.15),w,U(*lean),pk(cols)*U(.9,1.08),seg)
def leafball(m,c,r,cols,n,L=.16,w=.07):
    c=np.asarray(c,float)
    for _ in range(n):
        a=U(0,6.283);y=U(-.15,1);k=np.sqrt(max(0,1-y*y));p=c+V(np.cos(a)*k,y*.85,np.sin(a)*k)*r*U(.8,1);m.leaf(p,a+U(-.4,.4),L*U(.8,1.2),w*U(.8,1.2),U(-.2,.7),pk(cols)*(.78+.25*max(0,y)))
def both(name,f):
    st=R.bit_generator.state;f(M(name),1);R.bit_generator.state=st;f(M(name+'_far'),0)
# turf mat over an edge
for v,(W,hang,cl) in enumerate(((2.6,.55,GR),(1.9,.8,GR+STRAW[:2]),(3.1,.4,GR+AUT[1:3]))):
    def f(m,q,W=W,hang=hang,cl=cl):
        n=9 if q else 5;xs=np.linspace(-W/2,W/2,n);prof=np.sin(np.linspace(0.08,np.pi-.08,n));G=[]
        for z,y in((-1.0,-.12),(-.45,.12),(.05,.1),(.3,-.1)):G.append([V(x+U(-.08,.08),y*(.4+.6*pr)+U(-.03,.03),z*(.45+.55*pr)) for x,pr in zip(xs,prof)])
        G.append([V(x+U(-.1,.1),-hang*pr*U(.5,1.2)-.05,.3*(.45+.55*pr)+U(-.05,.08)) for x,pr in zip(xs,prof)]);G.append([V(p[0],p[1]-.02,-.05) for p in G[-1]])
        for i in range(5):
            for k in range(n-1):m.quad(G[i][k],G[i][k+1],G[i+1][k+1],G[i+1][k],(pk(cl[:3])*U(.8,1) if i<3 else pk(cl)*U(.68,.85) if i==3 else SOIL*U(.8,1.1)),V(0,-.9,-.7))
        for _ in range(26 if q else 9):x=U(-.46,.46)*W;pr=np.cos(x/W*np.pi);blade(m,V(x,.04*pr,.12*pr+U(-.5,.18)),1.57+U(-.9,.9),U(.18,.36)*(1 if q else 1.3),.075 if q else .13,U(.5,1.3),pk(cl)*U(.9,1.12))
        for _ in range(16 if q else 6):
            x=U(-.42,.42)*W;pr=np.cos(x/W*np.pi);L=U(.25,.6);p=V(x,-hang*pr*.55,.3*pr);w=.09 if q else .15;c=pk(cl)*U(.75,.95);e=p+V(U(-.1,.1),-L,U(.02,.12));m.tri(p-V(w/2,0,0),p+V(w/2,0,0),e,c,p-V(0,0,3))
        if q:
            for _ in range(5):x=U(-.38,.38)*W;y=-hang*.6;m.tube([V(x,y,.1),V(x+U(-.1,.1),y-U(.15,.3),.16),V(x+U(-.2,.2),y-U(.4,.75),U(.06,.2))],[.022,.015,.005],BK,4)
    both(f'turf_{v}',f)
# hanging curtain
for v,(W,Hh,cl) in enumerate(((1.5,2.3,(0x6f7d38,0x82883e,0x5d6c33)),(1.1,3.0,(0xa8502c,0xbf6d30,0x8a3f2a,0x7f7a3a)),(2.1,1.5,MO))):
    def f(m,q,W=W,Hh=Hh,cl=cl):
        for s in range(9 if q else 6):
            x=(s/(8 if q else 5)-.5)*W;L=Hh*U(.45,1);p=V(x,.05,.05);n=int(L/(.17 if q else .32));w=.15 if q else .3
            for i in range(n):
                y=-L*i/n;pp=V(x+.09*np.sin(i*1.1+s),y,.06+.05*np.sin(i*.8+s*2))
                for sd in((-1,1) if q else (1 if i%2 else -1,)):m.leaf(pp,1.57+sd*U(.4,1.2),w*U(.8,1.3),w*.42,U(-1.15,-.5),pk(cl)*U(.85,1.1)*(.8+.25*i/n))
    both(f'drape_{v}',f)
# heather / low heath
for v,cl in enumerate((HEA,AUT[:4],HEA[:2]+GR[:2])):
    def f(m,q,cl=cl):
        for i in range(5):
            a=i*1.257+U(-.3,.3);d=U(.25,.5) if i else 0;r=U(.26,.42);c=V(np.cos(a)*d,r*.25,np.sin(a)*d);m.blob(c,V(r,r*.62,r),pk(GR)*.8,7 if q else 5,top=pk(cl),rows=4 if q else 3,jit=.2)
            if q:
                for _ in range(9):b=U(0,6.28);e=U(0,.9)*r;blade(m,c+V(np.cos(b)*e,r*.5*np.sqrt(max(.05,1-(e/r)**2)),np.sin(b)*e),b,U(.1,.2),.05,U(.1,.5),pk(cl)*U(.95,1.2),1)
    both(f'heath_{v}',f)
# dune and brink grass, straw gold to green
for v,(cl,h) in enumerate(((STRAW,.75),(STRAW[:2]+GR[2:],.55),(GR,.5))):
    def f(m,q,cl=cl,h=h):
        for i in range(4 if q else 3):a=i*1.6+U(-.3,.3);d=.26*(i>0);clump(m,V(np.cos(a)*d,-.02,np.sin(a)*d),15 if q else 9,h*U(.8,1.1),cl,w=.05 if q else .075,lean=(.2,.8) if q else (.35,1.1),seg=3 if q else 2)
        if q and v==0:
            for _ in range(7):a=U(0,6.28);L=h*U(1,1.3);e=V(np.cos(a)*.2,L,np.sin(a)*.2);blade(m,V(0,0,0),a,L,.02,.2,pk(STRAW),2);m.blob(e,V(.03,.1,.03),hx(0xe0cc94),4,rows=3)
    both(f'dune_{v}',f)
# wind-bent pine: the crown streams to +x
for v,(h,cl) in enumerate(((1.9,(0x3f5a3a,0x4c6a3e,0x5a7540)),(1.25,(0x6a5b34,0x4c6a3e,0x8a6a34)))):
    def f(m,q,h=h,cl=cl):
        P=[V(0,-.15,0),V(.05*h,.25*h,0),V(.24*h,.52*h,.04),V(.55*h,.74*h,.02),V(.92*h,.86*h,-.03)];m.tube(P,[.11*h/1.9,.1*h/1.9,.075*h/1.9,.05*h/1.9,.015],BK,6 if q else 4)
        for i,(t,r) in enumerate(((1.6,.36),(2.2,.46),(2.8,.5),(3.4,.42),(3.95,.3))):
            k=int(t);c=P[k]+(P[k+1]-P[k])*(t-k) if k<4 else P[4];c=c+V(.1,.1,U(-.12,.12));m.blob(c,V(r*1.25,r*.36,r*.8)*h/1.9,pk(cl)*.82,8 if q else 5,top=pk(cl)*1.15,rows=4 if q else 3,jit=.24)
        if q:m.tube([P[2],P[2]+V(-.12,.3,.1)*h/1.9,P[2]+V(-.1,.55,.2)*h/1.9],[.03,.02,.006],hx(0x9b8b76),4)
    both(f'windpine_{v}',f)
for v,cl in enumerate(((0x5f7036,0x74823c,0x8a8a40),(0xa24a2a,0xbf7030,0x74823c,0xcf9a3c))):
    def f(m,q,cl=cl):
        for i in range(4):a=i*1.57+U(-.3,.3);d=U(.18,.34)*(i>0);r=U(.3,.42);c=V(np.cos(a)*d,r*.6,np.sin(a)*d);m.blob(c,r*.8,pk(cl)*.62,6 if q else 5,rows=3);leafball(m,c,r,cl,24 if q else 8,.2 if q else .32,.085 if q else .15)
        if q and v==0:
            for _ in range(9):a=U(0,6.28);m.blob(V(np.cos(a)*U(.2,.5),U(.45,.7),np.sin(a)*U(.2,.5)),.035,hx(0x4a4668),4,rows=2)
    both(f'salal_{v}',f)
def f(m,q):
    for i in range(3):
        a=i*2.1;c=V(np.cos(a)*.17*(i>0),.02,np.sin(a)*.17*(i>0));m.blob(c,V(.17,.1,.17),pk(MO),6,rows=3)
        for _ in range(6 if q else 3):b=U(0,6.28);h=U(.16,.3);e=c+V(np.cos(b)*.12,h,np.sin(b)*.12);blade(m,c,b,h,.014,.3,pk(GR),1);m.blob(e,.036 if q else .05,pk((0xc97f8e,0xd89aa0,0xb7667c)),5 if q else 4,rows=3 if q else 2)
both('thrift',f)
# tide pool rocks
for v in(0,1):
    def f(m,q,v=v):
        for i in range(5):a=i*1.257+U(-.3,.3);d=U(.3,.75)*(i>0);r=U(.25,.6)*(1.2 if i==0 else .8);c=V(np.cos(a)*d,r*.2,np.sin(a)*d);m.blob(c,V(r,r*.62,r*.9),pk((0x5d564e,0x6d645a,0x4c4742)),8 if q else 5,top=pk((0x7d8a44,0x8a7f72,0x6a7a3a)),rows=4 if q else 3,jit=.2)
        if q:
            for _ in range(16):a=U(0,6.28);d=U(.15,.8);m.blob(V(np.cos(a)*d,U(.12,.34),np.sin(a)*d),V(.035,.03,.035),pk((0xd8d0bd,0xc6bca6,0x2f3440)),4,rows=2)
            for s,co in((.0,0xc8623a),(2.4,0x8a4a72)):
                c=V(np.cos(s)*.42,.34,np.sin(s)*.42)
                for k in range(5):b=k*1.257+s;blade(m,c,b,.03,.07,4,hx(co),1);d=V(np.cos(b),0,np.sin(b));m.tri(c+V(-d[2],0,d[0])*.04+V(0,.03,0),c-V(-d[2],0,d[0])*.04+V(0,.03,0),c+d*.15-V(0,.01,0),hx(co)*U(.9,1.1),c-V(0,2,0))
            for _ in range(8):a=U(0,6.28);blade(m,V(np.cos(a)*.5,.2,np.sin(a)*.5),a,.14,.09,2.2,pk((0x5f5a2a,0x77702e,0x4d5a2c)),2)
    both(f'tide_{v}',f)
def f(m,q):
    for i in range(9 if q else 5):a=U(-.7,.7)+(i%2)*3.14;blade(m,V(U(-.35,.35),.05,U(-.15,.15)),a,.16,U(.09,.16),U(3,6),pk((0x5a5226,0x6d6230,0x47482a,0x7a5a30)),3)
    for i in range(3):m.blob(V(U(-.4,.4),.07,U(-.2,.2)),V(.08,.06,.06),hx(0x7a6a34),5,rows=3)
both('kelp',f)
# roots creeping over stone (lie in the x-y plane, stand off +z a little)
for v in range(3):
    def f(m,q,v=v):
        for i in range(6 if q else 4):
            a=(i/(5 if q else 3)-.5)*1.9-1.57;p=V(U(-.1,.1),0,.03);P=[p];L=U(1.1,2)*(1 if v else .8);n=6 if q else 4
            for k in range(n):a+=U(-.38,.38);p=p+V(np.cos(a),np.sin(a),0)*L/n;p[2]=.03+.04*np.sin(k*1.7+i);P.append(p.copy())
            m.tube(P,[.075*(1-k/(n+.6))+.008 for k in range(n+1)],BK*U(.85,1.15),5 if q else 3,moss=.3)
        m.blob(V(0,.02,.02),V(.2,.15,.12),BK*.9,6,rows=3)
    both(f'roots_{v}',f)
# moss pads (flat domes with a ragged rim and little sprouts)
for v,(rx,rz) in enumerate(((.7,.5),(1.1,.7),(.45,.4))):
    def f(m,q,rx=rx,rz=rz):
        n=11 if q else 7;J=[U(.72,1.15) for _ in range(n)];ring=lambda k,y:[V(np.cos(i*6.283/n)*rx*J[i]*k,y+U(-.012,.012),np.sin(i*6.283/n)*rz*J[i]*k) for i in range(n)];A,B,C=ring(1,-.06),ring(.84,.03),ring(.45,.06);t=V(0,.075,0)
        for i in range(n):k=(i+1)%n;m.quad(A[i],A[k],B[k],B[i],pk(MO)*.8,V(0,-1,0));m.quad(B[i],B[k],C[k],C[i],pk(MO),V(0,-1,0));m.tri(C[i],C[k],t,pk(MO)*1.08,V(0,-1,0))
        if q:
            for _ in range(10):a=U(0,6.28);d=U(0,.75);clump(m,V(np.cos(a)*rx*d,.06,np.sin(a)*rz*d),2,U(.07,.15),MO+GR[2:],.03,.035,(.1,.5),1)
            for _ in range(2):a=U(0,6.28);m.shroom(V(np.cos(a)*rx*.5,.06,np.sin(a)*rz*.5),U(.1,.17),(0xb5532a,0xd6a240)[int(R.integers(2))])
    both(f'moss_{v}',f)
# old things left at the gate
def lathe(m,prof,col,n=9,cut=None,o=V(0,0,0),tilt=0):
    c,s=np.cos(tilt),np.sin(tilt);T=lambda p:o+V(p[0]*c-p[1]*s,p[0]*s+p[1]*c,p[2]);G=[[T(V(np.cos(k*6.283/n)*r,y,np.sin(k*6.283/n)*r)) for k in range(n)] for r,y in prof]
    for i in range(len(G)-1):
        for k in range(n):
            if cut and cut(i,k):continue
            a,b,cc,d=G[i][k],G[i][(k+1)%n],G[i+1][(k+1)%n],G[i+1][k];m.quad(a,b,cc,d,np.asarray(col)*U(.86,1.1)*(1.14 if i in(2,5) else 1),T(V(0,(prof[i][1]+prof[i+1][1])/2,0)))
UP=[(.0,0),(.13,0),(.2,.14),(.24,.3),(.2,.45),(.1,.55),(.09,.62),(.14,.66),(.11,.655),(.07,.55)]
m=M('urn');lathe(m,UP,CLAY,10);leafball(m,V(0,.68,0),.13,MO+GR[2:],14,.16,.05);[m.tube([V(s*.1,.6,0),V(s*.24,.55,0),V(s*.21,.4,0)],[.022,.024,.02],CLAY*.9,5) for s in(-1,1)]
m=M('urn_broken');lathe(m,UP,CLAY*.92,10,cut=lambda i,k:i>3 and (k+i)%10<5,o=V(0,.17,0),tilt=1.25);[m.leaf(V(-.45+U(-.2,.2),.02,U(-.25,.25)),U(0,6),.16,.07,.08,CLAY*U(.8,1.1)) for _ in range(5)];clump(m,V(-.5,.02,0),12,.3,GR,.08,.04)
m=M('column')
for i,(r,y0,y1) in enumerate(((.42,-.1,.12),(.34,.12,.2),(.27,.2,.72),(.26,.72,1.18))):lathe(m,[(0,y1) if False else (r,y0),(r*(.99-.02*i),y1),(0,y1+(.06 if i==3 else 0))],pk(ST),10,o=V(.03*i,0,.02*i),tilt=.03*i)
m.blob(V(.1,1.2,.05),V(.24,.07,.22),pk(MO),7,rows=3);lathe(m,[(.25,0),(.25,.5),(0,.53)],pk(ST),9,o=V(.62,.22,.5),tilt=1.5);m.blob(V(.4,.42,.5),V(.2,.06,.16),pk(MO),6,rows=3);[clump(m,V(np.cos(a)*.45,0,np.sin(a)*.45),6,.3,GR,.07,.05) for a in(.4,2.1,3.9,5.2)]
m=M('cairn');y=0
for r,h in((.34,.17),(.27,.15),(.21,.13),(.15,.1),(.09,.08)):m.blob(V(U(-.03,.03),y+h*.5,U(-.03,.03)),V(r,h*.62,r*.86),pk(ST),8,top=pk(MO) if r>.25 else None,rows=4,jit=.12);y+=h*.93
m=M('bowl');lathe(m,[(.12,0),(.2,.05),(.33,.17),(.36,.22),(.31,.21),(.22,.12),(0,.1)],pk(ST),10)
for i in range(7):a=U(0,6.28);d=U(0,.2);m.blob(V(np.cos(a)*d,.17,np.sin(a)*d),V(.045,.04,.045),pk((0xb5402a,0xd6a240,0x7a3a5a,0xc9b070)),5,rows=3)
for x,z,h in((.45,.1,.16),(-.4,.28,.11)):m.tube([V(x,0,z),V(x,h,z)],[.045,.04],hx(0xe6dcc2),6,cap=hx(0xf0e6cc));m.tube([V(x,h,z),V(x+.01,h+.03,z)],[.006,.004],hx(0x2f2a26),3)
# reserve furniture
m=M('board')
for s in(-1,1):m.box(V(s*.62,.45,0),V(.05,.5,.05),WD);m.box(V(s*.62,.0,0),V(.11,.05,.11),pk(ST))
c,s_=np.cos(.6),np.sin(.6);T=lambda x,y,z:V(x,.98+y*c+z*s_*0-0*z,0)+V(0,0,0)
def slab(m,x,u,w,h,d,col,lift=0):   # a plate on the slanted face
    X=V(1,0,0);Y=V(0,np.sin(.75),-np.cos(.75));N=V(0,np.cos(.75),np.sin(.75));o=V(0,.98,.03)+X*x+Y*u+N*lift;q=[o+X*a*w+Y*b*h+N*e*d for a in(-1,1) for b in(-1,1) for e in(-1,1)]
    for f_ in((0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)):m.quad(*[q[i] for i in f_],np.asarray(col)*U(.95,1.05),o)
slab(m,0,0,.78,.42,.03,WD*.85);slab(m,0,0,.7,.35,.012,hx(0xe9dfc4),.035);slab(m,-.33,.02,.29,.25,.006,hx(0x8fa35c),.05);slab(m,-.42,.1,.09,.06,.005,hx(0x6fa0a8),.058);slab(m,-.25,-.06,.1,.018,.005,hx(0xb5532a),.058);slab(m,-.36,-.1,.03,.08,.005,hx(0x4c6a3e),.058)
for i in range(6):slab(m,.32,.24-i*.09,.25-.07*(i%3==2),.018 if i else .034,.004,hx(0x5b4636 if i else 0xb5532a),.05)
m=M('ropepost')
for x in(-1.2,1.2):m.tube([V(x,-.15,0),V(x+.01,.62,0)],[.075,.065],WD*U(.9,1.1),7,cap=hx(0xc9a374));m.tube([V(x,.5,0),V(x,.55,0)],[.09,.09],hx(0xcbb583),7)
for y,sg in((.52,.2),):P=[V(x,y-sg*(1-(x/1.2)**2),.02) for x in np.linspace(-1.2,1.2,9)];m.tube(P,[.022]*9,hx(0xcbb583),5)
m=M('birdbox');m.tube([V(0,-.15,0),V(.02,1.75,0)],[.06,.05],BK,6);m.box(V(0,1.75,.02),V(.15,.2,.13),WD);m.box(V(-.09,2.0,.03),V(.14,.02,.19),hx(0x8a4a2e),tilt=.5);m.box(V(.09,2.0,.03),V(.14,.02,.19),hx(0x8a4a2e),tilt=-.5)
for k in range(8):a,b=k*.785,(k+1)*.785;m.tri(V(np.cos(a)*.045,1.8+np.sin(a)*.045,.16),V(np.cos(b)*.045,1.8+np.sin(b)*.045,.16),V(0,1.8,.16),hx(0x241d18),V(0,1.8,0))
m=M('antlers');m.blob(V(0,.1,0),V(.09,.1,.17),hx(0xd8ccb0),7,rows=4)
for s in(-1,1):
    P=[V(s*.06,.17,-.06),V(s*.2,.34,-.14),V(s*.33,.52,-.1),V(s*.36,.74,.02)];m.tube(P,[.026,.024,.018,.006],hx(0xb89a70),5)
    for i,e in((1,V(s*.05,.18,.16)),(2,V(s*.17,.1,.1)),(2,V(-s*.02,.2,-.1))):m.tube([P[i],P[i]+e],[.018,.004],hx(0xc4a87e),4)
# Dec 26 o: rivers. Boulders worn round by water (wet and dark at the foot, moss on top), slabs, gravel, stepping stones, log jams, reeds, two bridges (deck top at y=0, along x)
WETR=(0x4c4a47,0x56524c,0x433f3b);RIV=(0x8d877c,0x9c9486,0x7a746a,0xa39a88)
def stone(m,c,r,n=9,rows=5,moss=.5,jit=.09,wet=.12):
    c=np.asarray(c,float);r=np.asarray(r,float);G=[];f=U(-.22,.22,(6,3));w=U(0,6.28,6);base=pk(RIV)
    for i in range(rows+1):
        t=np.pi*i/rows;ring=[]
        for k in range(n if 0<i<rows else 1):
            a=k*6.2832/n+i*.35;d=V(np.sin(t)*np.cos(a),np.cos(t),np.sin(t)*np.sin(a));q=1+sum(.13*np.sin(3.1*(d@f[j])*4+w[j]) for j in range(6))/2+jit*U(-1,1);e=np.sign(d)*np.abs(d)**.82;ring.append(c+e*r*q)
        G.append(ring if len(ring)>1 else ring*n)
    for i in range(rows):
        for k in range(n):
            q=[G[i][k],G[i][(k+1)%n],G[i+1][(k+1)%n],G[i+1][k]];mid=sum(q)/4;nn=(mid-c)/r;y=mid[1]
            cl=pk(MO)*U(.95,1.15) if moss and nn[1]>1-moss+U(-.18,.18) else pk(WETR) if y<wet+U(-.05,.05) else base*U(.9,1.08);s_=.8+.22*nn[1];m.quad(*q,cl*s_,c)
for v,(r,mo) in enumerate((((.62,.42,.5),.45),((.5,.5,.46),0),((.95,.6,.7),.55),((.42,.26,.36),0),((1.15,.95,.9),.5),((.75,.34,.6),.35))):
    def f(m,q,r=r,mo=mo):
        stone(m,V(0,r[1]*.32,0),r,10 if q else 8,6 if q else 5,mo)
        if q and v in(2,4):stone(m,V(r[0]*.95,r[1]*.1,r[2]*.35),np.array(r)*.42,7,4,mo);stone(m,V(-r[0]*.7,r[1]*.05,-r[2]*.7),np.array(r)*.34,7,4,0);clump(m,V(.1,r[1]*1.25,0),8,.24,GR,.12,.05)
    both(f'rv_rock_{v}',f)
for v,(w,h,d) in enumerate(((1.5,.26,.95),(2.1,.34,.8))):
    def f(m,q,w=w,h=h,d=d):
        for i in range(3 if q else 2):stone(m,V(U(-.12,.12),h*(.1+i*.75),U(-.1,.1)),V(w*(1-.17*i)/2,h*.62,d*(1-.14*i)/2),10 if q else 6,4 if q else 3,.3 if i==2 else 0,.07,.1)
    both(f'rv_slab_{v}',f)
for v in(0,1):
    def f(m,q):
        for i in range(17 if q else 7):a=U(0,6.28);e=np.sqrt(U(0,1))*.95;s=U(.05,.17)*(1 if q else 1.5);m.blob(V(np.cos(a)*e*1.3,s*.25,np.sin(a)*e*.7),V(s*1.2,s*.6,s),pk(RIV+WETR[:2])*U(.9,1.1),6 if q else 4,rows=3 if q else 2,jit=.1)
    both(f'rv_gravel_{v}',f)
def f(m,q):stone(m,V(0,-.1,0),V(.44,.2,.38),10 if q else 6,4 if q else 3,.18,.05,-.05)
both('rv_step',f)
for v in(0,1):
    def f(m,q,v=v):
        for i in range((5,7)[v] if q else (4,5)[v]):
            a=U(-.45,.45)+(i%2)*.7;L=U(1.1,2.2);y=.12+.13*i*.6;c=V(U(-.3,.3),y,U(-.25,.25));u=V(np.cos(a),U(-.12,.12),np.sin(a))*L/2;r=U(.07,.16);m.tube([c-u,c+V(0,.03,0),c+u],[r,r*.95,r*.7],(BK if i%3 else hx(0x9b8b76))*U(.85,1.1),7 if q else 5,cap=hx(0xc9a374),moss=.35)
        if q:
            for _ in range(7):a=U(0,6.28);p=V(U(-.7,.7),U(.2,.5),U(-.3,.3));m.tube([p,p+V(np.cos(a)*.35,U(0,.3),np.sin(a)*.35)],[.02,.005],BK,4)
            leafball(m,V(0,.15,0),.55,AUT,16,.13,.06)
    both(f'rv_jam_{v}',f)
for v,(h,cl) in enumerate(((1.15,GR+STRAW[:2]),(.85,STRAW+GR[2:]))):
    def f(m,q,h=h,cl=cl):
        for i in range(5 if q else 3):a=U(0,6.28);d=.32*np.sqrt(U(0,1));clump(m,V(np.cos(a)*d,-.05,np.sin(a)*d),7 if q else 6,h*U(.75,1.15),cl,.07,.045 if q else .06,(.05,.35) if q else (.1,.55),3 if q else 2)
        if v==0:
            for _ in range(4 if q else 2):a=U(0,6.28);b=V(np.cos(a)*.2,0,np.sin(a)*.2);H_=h*U(.95,1.2);m.tube([b,b+V(0,H_,0)],[.012,.01],pk(GR),3);m.tube([b+V(0,H_*.84,0),b+V(0,H_,0)],[.035,.03],hx(0x6a4028),5,cap=hx(0x6a4028))
    both(f'rv_reeds_{v}',f)
def f(m,q):   # the footbridge: split-log deck on two beams, one rail of branches
    for s in(-1,1):m.tube([V(-3.7,-.2,s*.55),V(0,-.13,s*.55),V(3.7,-.2,s*.55)],[.15,.16,.15],BK,8 if q else 5,moss=.4,cap=hx(0xc9a374))
    n=27 if q else 13
    for i in range(n):x=-3.6+7.2*i/(n-1);m.box(V(x,-.035,U(-.04,.04)),V(3.35/n,.035,.86*U(.95,1.05)),pk((0x9a7a55,0x8a6a48,0xa98a62,0x7c6248)),rot=U(-.03,.03))
    for s in(-1,1):
        for x in(-3.3,-1.1,1.1,3.3):m.tube([V(x,-.3,s*.86),V(x+U(-.03,.03),.92,s*.9)],[.06,.05],BK*U(.9,1.15),6 if q else 4,cap=hx(0xc9a374))
        m.tube([V(x,.88+.02*np.sin(x*2),s*.9) for x in np.linspace(-3.5,3.5,7)],[.05]*7,hx(0x9b7f5a),6 if q else 4,moss=.5);m.tube([V(x,.45,s*.88) for x in(-3.4,0,3.4)],[.032]*3,hx(0x8a6a48),5 if q else 3)
both('rv_foot',f)
def f(m,q):   # the road bridge: stone feet, heavy beams, cross planks, low log curbs
    for s in(-1,1):
        for i in range(5 if q else 3):stone(m,V(s*(5.05+U(-.15,.15)),-.75+U(-.1,.1),-2.1+4.2*i/(4 if q else 2)),V(.62,.75,.62),9 if q else 6,5 if q else 3,.35,.06,-1.1)
        for z in(-1.7,-.6,.6,1.7):m.box(V(s*2.6,-.27,z),V(2.65,.15,.13),pk((0x6d5743,0x7a624b)))
    n=34 if q else 15
    for i in range(n):x=-5.15+10.3*i/(n-1);m.box(V(x,-.055,U(-.05,.05)),V(5.0/n,.055,2.45*U(.97,1.03)),pk((0x9a7a55,0x8a6a48,0xa98a62,0x7c6248,0x8f7350)),rot=U(-.012,.012))
    for s in(-1,1):
        m.tube([V(x,.12,s*2.3) for x in np.linspace(-5.2,5.2,6)],[.13]*6,BK,7 if q else 5,moss=.4,cap=hx(0xc9a374))
        for x in(-4.9,-1.65,1.65,4.9):m.tube([V(x,-.5,s*2.5),V(x,1.0,s*2.52)],[.1,.085],BK*1.1,6 if q else 4,cap=hx(0xc9a374))
        m.tube([V(x,.92,s*2.52) for x in np.linspace(-5.1,5.1,6)],[.075]*6,hx(0x9b7f5a),6 if q else 4,moss=.5)
both('rv_road',f)
exec(TAIL)
