"""Dec 28 b: wildkit.glb: undergrowth for every open metre of the island. python3 wildkit.py <out dir>, then packglb.py. All colours in the vertices; each piece has a lighter _far.
w_tuft_0-5 grasses, w_plume, w_fern_0-2, w_ivy_0-1 vine creeping on the ground, w_trunk_0-1 ivy round a trunk (radius 1, height in m), w_hang_0-2 curtain of vines (top at y=0, +z is out),
w_bramble, w_branch_0-3 fallen branches, w_twigs, w_log_0-1, w_stump, w_caps_0-1 mushrooms, w_glow_0-1 mushrooms that shine, w_bell, w_aster, w_gold, w_poppy, w_fox, w_cotton, w_star (alpine),
w_heath_0-1, w_berry, w_stone_0-2 boulders with moss, w_pine_0-1 bent mountain pines, w_reed, w_seed"""
src=open(__file__.replace('wildkit','naturekit')).read();exec(src.split("BARK,DARK,WOOD,MOSS=")[0].replace("0x74863e,0x637a36,0x84934a","0x5f6f34,0x51602d,0x6d7a3a"));TAIL=src[src.index("bb=b'';bv=[]"):].replace('naturekit.glb','wildkit.glb')
R=np.random.default_rng(828);U=lambda a,b:float(R.uniform(a,b));pk=lambda L:hx(L[int(R.integers(len(L)))])
GR=(0x76823c,0x67753a,0x8a8c42,0x9a9448);DG=(0x4c6034,0x5a6e38,0x3f5530,0x6b7c3e);STRAW=(0xc9ad62,0xb99a55,0xd4bd78,0xa79a50);RUST=(0xb5532a,0xc9772f,0x93402a,0xd08a3a);RED=(0xa8342a,0xc24a2e,0x8c2c2c);MO=(0x5f6f34,0x51602d,0x74803c,0x84934a);BK=hx(0x6d5743);DK=hx(0x4d3d31);WD=hx(0xc9a374);STN=(0x8f8577,0xa19481,0x7b7268)
GEN={};FARNOW=[0]
def both(name,f):
    GEN[name]=type(f)(f.__code__,dict(globals()),name,f.__defaults__,f.__closure__);st=R.bit_generator.state;FARNOW[0]=0;f(M(name),1);R.bit_generator.state=st;FARNOW[0]=1;f(M(name+'_far'),0)
def blade(m,p,a,h,w,lean,col,seg=3,tip=None):
    """a folded blade: bends over, a crease down the middle, lighter to the tip"""
    p=np.asarray(p,float);d=V(np.cos(a),0,np.sin(a));s=V(-d[2],0,d[0])*w/2;q0=(p-s,p+s);col=np.asarray(col);tip=col*1.25 if tip is None else np.asarray(tip)
    for i in range(1,seg+1):
        t=i/seg;c=p+V(0,h*(t-.34*t*t*abs(lean)),0)+d*h*lean*t*t;cl=col*(.66+.2*t)*(1-t*.6)+tip*(.95*t*.6)
        if i==seg:m.tri(q0[0],q0[1],c,cl,p-V(0,3,0))
        else:k=1-.42*t;q1=(c-s*k,c+s*k);m.quad(q0[0],q0[1],q1[1],q1[0],cl,p-V(0,3,0));q0=q1
def clump(m,p,n,h,cols,r=.12,w=.05,lean=(.2,.8),seg=3,tip=None):
    for i in range(n):a=U(0,6.283);d=r*np.sqrt(U(0,1));k=1-.35*d/r;blade(m,np.asarray(p,float)+V(np.cos(a)*d,-.02,np.sin(a)*d),a+U(-.6,.6),h*k*U(.6,1.12),w*U(.8,1.2),U(*lean)*(.5+.7*d/r),pk(cols)*U(.88,1.08),seg,None if tip is None else pk(tip))
def stem(m,path,r,col,n=4):m.tube(path,[r*(1-.55*i/(len(path)-1)) for i in range(len(path))],col,n,jit=.05)
def frond(m,p,a,L,lift,col,n,tip,wide=.30):
    """one fern leaf: an arching rib with folded leaflets that get smaller to the tip"""
    p=np.asarray(p,float);d=V(np.cos(a),0,np.sin(a));s=V(-d[2],0,d[0]);P=lambda t:p+d*L*(t*.86+.1*t*t)+V(0,L*(lift*t-(.95*lift+.18)*t*t),0);col=np.asarray(col);tip=np.asarray(tip)
    m.quad(P(0)-s*.010,P(0)+s*.010,P(.97)+s*.003,P(.97)-s*.003,col*.62,p-V(0,3,0))
    for i in range(n):
        t=.10+.86*i/(n-1);k=np.sin(np.pi*(t*.80+.17))**.8*L*wide;c=P(t);f=P(min(1,t+.09))-c;f=f/(np.linalg.norm(f)+1e-9);cl=(col*(1-t)+tip*t)*U(.88,1.1)
        for sd in(-1,1):e=c+s*sd*k+f*k*.45-V(0,k*.20,0);w=.9*L/n*1.10;b=c+f*w*.8;mid=(c+e)/2+V(0,k*.07,0);m.tri(c,mid+f*w*.32,e,cl*(1.05 if sd>0 else .84),p-V(0,3,0));m.tri(c,mid-f*w*.30,e,cl*(.92 if sd>0 else .74),p-V(0,3,0))
def heart(m,p,nrm,up,s,col):
    """an ivy leaf lying on a surface: five points, folded along the middle"""
    p=np.asarray(p,float);nrm=np.asarray(nrm,float)/np.linalg.norm(nrm);up=np.asarray(up,float);up=up-nrm*np.dot(up,nrm);up/=np.linalg.norm(up)+1e-9;sd=np.cross(up,nrm);o=p-nrm*2;q=lambda x,y,z=0:p+sd*x*s+up*y*s+nrm*(z*s+.02);col=np.asarray(col)
    if m.P is not None and not FARNOW[0]:   # Jan 2: near ones have the real five-lobed outline, each half in shades from rib to edge
        O=[(0,-.66,.10),(.13,-.34,.12),(.22,-.16,.15),(.50,-.10,.22),(.33,.12,.17),(.46,.38,.22),(.22,.36,.13),(.10,.54,.09),(0,.40,.05)]
        for sg,k in((-1,.84),(1,1.07)):
            for i in range(len(O)-1):
                A,B=O[i],O[i+1];c=(0,.02,.03);m.tri(q(*c),q(sg*A[0],A[1],A[2]),q(sg*B[0],B[1],B[2]),col*k*(.90+.20*((i*7+3)%5)/4),o)
        return
    m.tri(q(0,.42,.05),q(-.42,.18,.20),q(0,-.62,.10),col*.84,o);m.tri(q(0,.42,.05),q(0,-.62,.10),q(.42,.18,.20),col*1.08,o);m.tri(q(0,.42,.05),q(-.26,.52,.14),q(-.42,.18,.20),col*.76,o);m.tri(q(0,.42,.05),q(.42,.18,.20),q(.26,.52,.14),col*.98,o)
def flower(m,c,r,n,col,eye,tilt=.25,ca=None):
    c=np.asarray(c,float);a0=U(0,6);ax=V(np.cos(a0),0,np.sin(a0))*tilt
    for k in range(n):
        a=a0+k*6.2832/n;d=V(np.cos(a),0,np.sin(a));s=V(-d[2],0,d[0]);t=lambda q:c+q+V(0,-np.dot(q,ax),0);e=t(d*r+V(0,r*.22,0));m.tri(c,t(d*r*.55+s*r*.30+V(0,r*.10,0)),e,np.asarray(col)*U(.95,1.1),c-V(0,2,0));m.tri(c,e,t(d*r*.55-s*r*.30+V(0,r*.10,0)),np.asarray(col)*U(.74,.88),c-V(0,2,0))
    if eye is not None:
        for k in range(4):a=k*1.571+a0;m.tri(c+V(np.cos(a),0,np.sin(a))*r*.24+V(0,.004,0),c+V(np.cos(a+1.571),0,np.sin(a+1.571))*r*.24+V(0,.004,0),c+V(0,r*.22,0),np.asarray(eye)*U(.9,1.1),c-V(0,2,0))
# grasses
for v,(n,h,r,cols,tip) in enumerate(((34,.46,.17,GR,STRAW),(30,.62,.16,GR+DG[:2],GR),(38,.40,.22,STRAW,(0xe6d59a,0xd9c07a)),(30,.52,.18,RUST+STRAW[:1],(0xe0a04a,0xd9883c)),(44,.26,.24,DG+GR[:2],GR),(26,.78,.15,GR[2:]+STRAW[:2],STRAW))):
    both(f'w_tuft_{v}',lambda m,q:clump(m,V(0,0,0),n if q else n//3,h,cols,r,.042 if q else .085,(.25,.95),3 if q else 2,tip))
def f(m,q):
    clump(m,V(0,0,0),20 if q else 8,.55,GR+STRAW[:2],.14,.045 if q else .08,(.3,.9),3 if q else 2)
    for i in range(9 if q else 5):
        a=U(0,6.28);l=U(.12,.4);h=U(.75,1.15);b=V(np.cos(a)*.07,0,np.sin(a)*.07);d=V(np.cos(a),0,np.sin(a));t=b+d*l+V(0,h,0);blade(m,b,a,h,.022 if q else .04,l/h,hx(0xb5a25a),3 if q else 2)
        for k in range(7 if q else 2):c=t+V(0,-.03*k*(1 if q else 3),0)-d*.012*k;m.leaf(c,a+k*2.4+U(-.3,.3),(.13-.008*k)*(1 if q else 1.7),.022*(1 if q else 2.2),U(.35,.9),hx(0xe2cf9c if k%2 else 0xd2b67c)*U(.92,1.08))
both('w_plume',f)
# ferns
for v,(L,n,nl,c0,c1) in enumerate(((.78,9,11,0x4f6a34,0x8a9a48),(.62,8,10,0xa8542a,0xe0a048),(.98,11,12,0x3f5c32,0x74883e))):
    def f(m,q):
        for i in range(n if q else n-3):frond(m,V(U(-.03,.03),0,U(-.03,.03)),i*6.2832/(n if q else n-3)+U(-.25,.25),L*U(.72,1.08),U(.62,1.15),hx(c0),nl if q else 4,hx(c1),.27 if q else .30)
        if q:
            for i in range(3):a=U(0,6.28);b=V(np.cos(a)*.03,.0,np.sin(a)*.03);stem(m,[b,b+V(0,L*.22,0),b+V(np.cos(a)*.03,L*.33,np.sin(a)*.03),b+V(np.cos(a)*.07,L*.31,np.sin(a)*.07)],.014,hx(c1),4)
    both(f'w_fern_{v}',f)
IV=(0x3f5a30,0x4d6a36,0x5f7a3c,0x35502e);IVA=(0x9c3a2a,0xb8552c,0xc9812f,0x6b7a38,0x4d6a36)
for v,cols in enumerate((IV,IVA)):
    def f(m,q):
        for i in range(6 if q else 4):
            a=i*6.2832/(6 if q else 4)+U(-.3,.3);p=V(0,.02,0);pa=[p];
            for k in range(6):a+=U(-.5,.5);p=p+V(np.cos(a),0,np.sin(a))*U(.13,.22);p[1]=.02+.03*np.sin(k*1.9+i);pa.append(p)
            if q:stem(m,pa,.013,DK,3)
            for k in range(1,7):
                for w in range(3 if q else 1):b=a+U(-2.2,2.2);c=pa[k]+V(np.cos(b),0,np.sin(b))*U(.02,.10);c[1]=U(.03,.09);heart(m,c,V(np.cos(b)*.5,1,np.sin(b)*.5),V(-np.cos(b),0,-np.sin(b)),U(.10,.16)*(1 if q else 1.9),pk(cols)*U(.88,1.12))
    both(f'w_ivy_{v}',f)
    def f(m,q):
        for i in range(5 if q else 3):
            a=i*1.35+U(-.2,.2);y=-.1;H=U(1.5,2.9);n=11;pa=[]
            for k in range(n):pa.append(V(np.cos(a)*1.03,y,np.sin(a)*1.03));a+=U(-.10,.26);y+=H/n
            if q:stem(m,pa,.030,DK,3)
            for k in range(n):
                for w in range(4 if q else 1):b=a*0+np.arctan2(pa[k][2],pa[k][0])+U(-.34,.34);o=V(np.cos(b),0,np.sin(b));t=k/n;heart(m,o*1.05+V(0,pa[k][1]+U(-.12,.12),0),o+V(0,.45,0),V(0,1,0),U(.15,.25)*(1-.45*t)*(1 if q else 2.0),pk(cols)*U(.85,1.12))
    both(f'w_trunk_{v}',f)
# curtains
for v,(W,D,cols) in enumerate(((1.3,1.5,IV),(1.0,2.3,IV+IVA[:1]),(1.5,1.1,IVA))):
    def f(m,q):
        n=11 if q else 6
        for i in range(n):
            x=-W/2+W*(i+.5)/n+U(-.05,.05);dl=D*U(.45,1.05)*(1-.35*abs(x)/W*2);pa=[V(x,.06,-.18),V(x+U(-.03,.03),.05,.04)];k_=5
            for k in range(1,k_+1):pa.append(V(x+.07*np.sin(k*1.4+i),-dl*k/k_,.07+.05*np.sin(k*1.1+i*2)))
            if q:stem(m,pa,.012,DK*1.1,3)
            N=int(dl*(9 if q else 3))
            for k in range(N):t=(k+U(0,.9))/N;j=1+t*(k_-.01);b=int(j);c=pa[b]*(1-(j-b))+pa[min(b+1,len(pa)-1)]*(j-b);sd=1 if k%2 else -1;heart(m,c+V(sd*.05,0,.02),V(sd*.55,.18,1),V(U(-.3,.3),1,0),U(.10,.165)*(1-.35*t)*(1 if q else 1.9),pk(cols)*U(.82,1.12)*(1.05-.2*t))
        for i in range(8 if q else 3):heart(m,V(U(-W/2,W/2),.07,U(-.2,.03)),V(0,1,.4),V(0,0,-1),U(.11,.17)*(1 if q else 1.8),pk(cols)*U(.9,1.1))
    both(f'w_hang_{v}',f)
def f(m,q):
    for i in range(7 if q else 4):
        a=i*.9+U(-.2,.2);L=U(.7,1.25);d=V(np.cos(a),0,np.sin(a));pa=[d*L*t+V(0,L*(1.9*t-1.95*t*t)*.62,0) for t in np.linspace(0,.97,6)];stem(m,pa,.016,hx(0x7c4636),4 if q else 3)
        for k in range(1,6):
            for w in range(3 if q else 1):m.leaf(pa[k]+V(0,.01,0),a+(1.4 if (k+w)%2 else -1.4)+U(-.5,.5),U(.11,.17)*(1 if q else 1.7),.05*(1 if q else 1.6),U(-.1,.6),pk((0x5a6e38,0x74843c,0x9c3a2a,0xb5652c))*U(.88,1.1))
            if q and k>1 and U(0,1)<.7:m.blob(pa[k]+V(U(-.05,.05),-.035,U(-.05,.05)),.030,hx(0x3a2440) if U(0,1)<.6 else hx(0xa8283a),5,rows=3,jit=.05)
both('w_bramble',f)
def limb(m,p,a,L,r,q,cols,dep=0,yaw=0):
    p=np.asarray(p,float);n=5 if q else 3;d=V(np.cos(a),0,np.sin(a));pa=[p]
    for k in range(1,n+1):pa.append(p+d*L*k/n+V(-d[2],0,d[0])*L*.07*np.sin(k*1.5+a*3)+V(0,(U(.0,.05)*L if dep else .02*np.sin(k*2))+(.22*L*k/n if dep else 0),0))
    m.tube(pa,[r*(1-.62*k/n) for k in range(n+1)],BK*U(.85,1.1) if dep==0 else DK*1.2,(7 if q else 4) if dep==0 else 4,cap=WD if dep==0 else None,moss=.35 if dep==0 else None,jit=.12)
    if dep<(2 if q else 1):
        for k in range(1,n+1):
            if U(0,1)<(.85 if dep==0 else .6):limb(m,pa[k],a+(1 if k%2 else -1)*U(.5,1.05),L*U(.28,.5),r*.42,q,cols,dep+1)
    if cols and dep>0:
        for k in range(1,n+1):
            for w in range(2 if q else 1):m.leaf(pa[k],a+U(-1.3,1.3),U(.10,.16)*(1 if q else 1.9),U(.035,.055)*(1 if q else 1.8),U(-.1,.7),pk(cols)*U(.85,1.12))
for v,(L,r,c) in enumerate(((1.7,.065,RUST+RED[:1]),(2.3,.085,None),(1.5,.055,GR+STRAW[:1]),(2.0,.075,RED+RUST[:2]))):both(f'w_branch_{v}',lambda m,q:limb(m,V(-L/2,r*.75,0),0,L,r,q,c))
def f(m,q):
    for i in range(8 if q else 4):a=U(0,3.14);c=V(U(-.35,.35),.018,U(-.35,.35));d=V(np.cos(a),0,np.sin(a))*U(.12,.3);m.tube([c-d,c+V(0,.012,0),c+d*.9+V(0,.02,0)],[.013,.012,.006],BK*U(.75,1.15),4 if q else 3,jit=.1)
    for i in range(6 if q else 2):m.leaf(V(U(-.4,.4),.02,U(-.4,.4)),U(0,6),U(.09,.14)*(1 if q else 1.6),.045*(1 if q else 1.6),U(.05,.35),pk(RUST+RED+STRAW[:2]))
both('w_twigs',f)
def shelf(m,p,a,s,col):
    """a half round bracket fungus on a side facing a"""
    p=np.asarray(p,float);d=V(np.cos(a),0,np.sin(a));t=V(-d[2],0,d[0]);n=6;E=[p+(t*np.cos(k*np.pi/n)+d*np.sin(k*np.pi/n))*s for k in range(n+1)];I=[p+(t*np.cos(k*np.pi/n)+d*np.sin(k*np.pi/n))*s*.84+V(0,s*.12,0) for k in range(n+1)];tp=p+V(0,s*.26,0)
    for k in range(n):m.quad(E[k],E[k+1],I[k+1],I[k],hx(0xf0dcae)*U(.95,1.04),p-V(0,1,0));m.tri(I[k],I[k+1],tp,np.asarray(col)*U(.88,1.1),p-V(0,1,0));m.tri(E[k],E[k+1],p-V(0,s*.10,0),hx(0xe6d3b0)*.8,tp)
for v,(L,r) in enumerate(((1.7,.17),(2.5,.22))):
    def f(m,q):
        n=6 if q else 3;m.tube([V(-L/2+L*i/n,r*.8+.02*np.sin(i*2),.05*np.sin(i*1.3)) for i in range(n+1)],[r*(1.05-.22*i/n) for i in range(n+1)],BK,9 if q else 6,cap=WD,moss=.18,jit=.10)
        for i in range(5 if q else 2):x=U(-.42,.42)*L;shelf(m,V(x,r*U(.6,1.25),r*.82),1.571,U(.07,.12)*(1 if q else 1.5),pk((0xc9772f,0xb5532a,0xd6a240)))
        for i in range(12 if q else 3):x=U(-.46,.46)*L;m.blob(V(x,r*1.62,U(-.07,.07)),V(U(.07,.13),.045,U(.06,.1)),pk(MO),6 if q else 5,rows=2,jit=.2)
        if q:
            for i in range(4):m.shroom(V(U(-.45,.45)*L,0,r+U(.03,.18)),U(.07,.14),0xb5532a)
            for i in range(3):frond(m,V(U(-.4,.4)*L,.0,-r-.02),-1.571+U(-.7,.7),U(.28,.42),U(.7,1.1),hx(0x4f6a34),8,hx(0x8a9a48),.28)
    both(f'w_log_{v}',f)
def f(m,q):
    n=10 if q else 6;m.tube([V(0,-.05,0),V(0,.10,0),V(.01,.30,0),V(.02,.42,.01)],[.36,.27,.235,.225],BK,n,cap=WD,moss=.75,jit=.14)
    for i in range(6 if q else 3):a=i*1.05+U(-.2,.2);d=V(np.cos(a),0,np.sin(a));m.tube([d*.18+V(0,.10,0),d*.38+V(0,.05,0),d*U(.52,.72)+V(0,-.02,0)],[.085,.055,.02],BK*.9,5 if q else 3,moss=.5)
    if q:
        for r_ in(.17,.11,.05):
            for k in range(10):a=k*.6283;A=lambda t,z:V(.02+np.cos(t)*z,.424,.01+np.sin(t)*z);m.quad(A(a,r_),A(a+.6283,r_),A(a+.6283,r_-.012),A(a,r_-.012),WD*.70,V(0,-3,0))
        for i in range(4):a=U(0,6.28);shelf(m,V(np.cos(a)*.235,U(.12,.34),np.sin(a)*.235),a,U(.06,.10),pk((0xc9772f,0xd6a240)))
    for i in range(9 if q else 3):a=U(0,6.28);m.blob(V(np.cos(a)*.19,.42,np.sin(a)*.19),V(.09,.045,.08),pk(MO),6 if q else 4,rows=2,jit=.2)
both('w_stump',f)
def cap(m,p,h,w,cols,sp,q,glow=False):
    p=np.asarray(p,float);l=V(U(-.12,.12),0,U(-.12,.12))*h;st=hx(0xbfe6e0) if glow else hx(0xeadfc6);m.tube([p,p+l*.4+V(0,h*.5,0),p+l+V(0,h*.86,0)],[h*.10,h*.075,h*.085],st,6 if q else 4,jit=.06);n=9 if q else 6;c=p+l+V(0,h*.80,0);A=[c+V(np.cos(k*6.2832/n)*w,U(-.015,.015)*h,np.sin(k*6.2832/n)*w) for k in range(n)];B=[c+V(np.cos(k*6.2832/n)*w*.62,h*.22,np.sin(k*6.2832/n)*w*.62) for k in range(n)];tp=c+V(0,h*.32,0);cl=pk(cols)
    for k in range(n):
        j=(k+1)%n;m.quad(A[k],A[j],B[j],B[k],cl*U(.80,.95),c-V(0,.2,0));m.tri(B[k],B[j],tp,cl*U(1.0,1.15),c-V(0,.2,0));m.tri(A[k],A[j],c+V(0,h*.02,0),(hx(0x8ff2ff) if glow else hx(0xf2e4c6))*(.95 if k%2 else .78),tp)
        if q and sp and k%2==0:e=(A[k]+B[k]*1.3)/2.3;u=(tp-e)*.16;s=np.cross(u,V(0,1,0));s=s/(np.linalg.norm(s)+1e-9)*w*.09;nn=V(0,.012,0);m.tri(e-s+nn,e+s+nn,e+u+nn*1.6,hx(0xfff3dc),c-V(0,.2,0))
for v,(cols,sp,n) in enumerate((((0xc23b2a,0xb03226),True,5),((0xc9772f,0xd6a240,0xb5652c),False,9))):both(f'w_caps_{v}',lambda m,q:[cap(m,V(np.cos(i*2.4)*.075*np.sqrt(i*1.4),0,np.sin(i*2.4)*.075*np.sqrt(i*1.4)),U(.10,.26)*(1-.05*i),U(.055,.11)*(1.2 if v==0 else .85),cols,sp,q) for i in range(n if q else 3)])
for v,(cols,n) in enumerate((((0x2fb6e8,0x46c8f2),7),((0x35d0c4,0x5be0d0),10))):both(f'w_glow_{v}',lambda m,q:[cap(m,V(np.cos(i*2.4)*.07*np.sqrt(i*1.5),0,np.sin(i*2.4)*.07*np.sqrt(i*1.5)),U(.10,.30)*(1-.05*i)*(1 if v==0 else .7),U(.05,.10)*(1 if v==0 else .7),cols,False,q,True) for i in range(n if q else 3)])
# flowers: a loose clump with its own leaves
def bed(name,n,h,r,leafc,head,lh=.22,ln=16):
    def f(m,q):
        clump(m,V(0,0,0),ln if q else 5,lh,leafc,r,.05 if q else .10,(.4,1.1),2)
        for i in range(n if q else max(4,n//2)):a=U(0,6.28);d=r*1.05*np.sqrt(U(0,1));b=V(np.cos(a)*d,0,np.sin(a)*d);H=h*U(.65,1.12);t=b+V(np.cos(a)*H*.16,H,np.sin(a)*H*.16);blade(m,b,a,H,.016 if q else .03,.16,hx(0x6b7a3c),2 if q else 1);head(m,t,H,q)
    both(name,f)
k_=lambda q:1 if q else 1.5
def bell(m,t,H,q):
    for k in range(4 if q else 1):
        a=k*2.1+U(-.4,.4);c=t+V(np.cos(a)*.035,-.05*k,np.sin(a)*.035);s=.038*k_(q);cl=pk((0x5b6fd0,0x6f7fe0,0x7a5fc8));n=5
        for j in range(n):A=V(np.cos(j*1.2566),0,np.sin(j*1.2566));B=V(np.cos((j+1)*1.2566),0,np.sin((j+1)*1.2566));m.quad(c+A*s*.35,c+B*s*.35,c+B*s-V(0,s*1.6,0),c+A*s-V(0,s*1.6,0),cl*U(.85,1.15),c);m.tri(c+A*s*.35,c+B*s*.35,c+V(0,s*.4,0),cl*.8,c-V(0,1,0))
bed('w_bell',9,.36,.18,GR+DG[:1],bell)
bed('w_aster',12,.34,.20,DG,lambda m,t,H,q:flower(m,t,.052*k_(q),9 if q else 5,pk((0x9a6fc0,0xb08ad0,0x8460b0,0xd8b8e0)),hx(0xe8b23a)))
def gold(m,t,H,q):
    for k in range(9 if q else 3):a=k*2.4;s=H*.33*(k/(9 if q else 3));c=t+V(np.cos(a)*(.015+s*.32),.02-s,np.sin(a)*(.015+s*.32));m.leaf(c,a,.075*k_(q),.024*k_(q),U(.2,.8),pk((0xe8b83a,0xf0c850,0xd89f2c))*U(.92,1.08))
bed('w_gold',9,.58,.16,GR,gold,.3)
def poppy(m,t,H,q):
    cl=pk((0xd84a2a,0xe0622e,0xc93826));flower(m,t,.075*k_(q),5 if q else 4,cl,hx(0x2e2426),.45)
bed('w_poppy',9,.40,.20,GR,poppy)
def fox(m,t,H,q):
    for k in range(10 if q else 3):
        a=k*1.9;s=H*.52*k/(10 if q else 3);w=(.022+.022*k/(10 if q else 3))*k_(q);c=t+V(np.cos(a)*.018,-s+.03,np.sin(a)*.018);d=V(np.cos(a)*.85,-.5,np.sin(a)*.85);e=c+d*w*2.3;u=V(-np.sin(a),0,np.cos(a))*w;v_=np.cross(d,u);cl=pk((0xc2608a,0xd67fa2,0xa84a78))
        for A,B in((u,v_),(v_,-u),(-u,-v_),(-v_,u)):m.tri(c,e+A,e+B,cl*U(.82,1.15),c+d*w)
bed('w_fox',4,.92,.13,DG,fox,.3,18)
def cotton(m,t,H,q):m.blob(t,V(.038,.044,.038)*k_(q),hx(0xf6efe0),6 if q else 4,rows=3 if q else 2,jit=.16)
bed('w_cotton',12,.40,.20,GR+STRAW[:1],cotton,.28)
bed('w_star',13,.13,.18,(0x9aa08a,0xaab09a,0x8a9478),lambda m,t,H,q:flower(m,t,.050*k_(q),7 if q else 5,hx(0xf4f0e4),hx(0xe0b848),.15),.12,20)
def seed(m,t,H,q):m.blob(t,V(.024,.055,.024)*k_(q),pk((0x8a5a32,0x7a4a2a)),5,rows=3 if q else 2,jit=.1);m.tri(t+V(0,.05,0)*k_(q),t+V(.006,.05,0),t+V(0,.13,0)*k_(q),hx(0xb59a5a),t-V(0,0,1))
bed('w_seed',10,.66,.15,STRAW+GR[2:],seed,.42)
def reed(m,t,H,q):m.tube([t-V(0,.13,0),t+V(0,.03,0)],[.022*k_(q),.020*k_(q)],hx(0x6d4630),6 if q else 4,cap=hx(0x5a3826),jit=.04);m.tri(t+V(-.004,.03,0),t+V(.004,.03,0),t+V(0,.13,0),hx(0xb59a5a),t-V(0,0,1))
bed('w_reed',6,1.25,.17,GR+STRAW[:1],reed,1.05,20)
for v,cols in enumerate(((0x8d5a78,0x9d6a83,0xb07a8a,0x7a4c62),(0xb5532a,0xa06a4a,0x93583a,0x8a7a42))):
    def f(m,q):
        for i in range(5 if q else 3):a=i*1.35;c=V(np.cos(a)*.15*(i>0),.055,np.sin(a)*.15*(i>0));m.blob(c,V(.17,.10,.16)*U(.8,1.15),pk(DG),7 if q else 5,rows=3 if q else 2,jit=.15)
        for i in range(80 if q else 14):a=U(0,6.28);r=.30*np.sqrt(U(0,1));c=V(np.cos(a)*r,.13-.55*r*r+U(0,.02),np.sin(a)*r);blade(m,c,a,U(.07,.14)*(1 if q else 1.4),.020 if q else .055,U(.1,.6),pk(cols)*U(.88,1.14),1)
    both(f'w_heath_{v}',f)
def f(m,q):
    for i in range(7 if q else 3):
        a=i*.95;L=U(.35,.6);d=V(np.cos(a),0,np.sin(a));pa=[d*.03,d*L*.3+V(0,L*.55,0),d*L*.55+V(0,L*.95,0)];stem(m,pa,.018,BK,4 if q else 3)
        for k in range(12 if q else 3):t=U(.3,1);c=pa[1]*(1-t)+pa[2]*t+V(U(-.09,.09),U(-.08,.1),U(-.09,.09));m.leaf(c,U(0,6.28),U(.075,.115)*(1 if q else 2),.030*(1 if q else 2),U(-.2,.7),pk((0x5a6e38,0x4c6034,0x7a8a40,0xb5532a))*U(.85,1.12))
        if q:
            for k in range(5):t=U(.4,1);m.blob(pa[1]*(1-t)+pa[2]*t+V(U(-.1,.1),U(-.09,.05),U(-.1,.1)),.021,pk((0xc92f2f,0xd8432f)),5,rows=3,jit=.04)
both('w_berry',f)
for v,(s,n) in enumerate(((V(.42,.30,.36),1),(V(.62,.44,.52),2),(V(.30,.24,.28),3))):
    def f(m,q):
        for i in range(n):c=V(0,s[1]*.45,0) if i==0 else V(np.cos(i*2.3)*s[0]*1.15,s[1]*.22,np.sin(i*2.3)*s[2]*1.15);k=1 if i==0 else U(.4,.6);m.blob(c,s*k,pk(STN),8 if q else 6,rows=4 if q else 3,jit=.17,tw=.5,top=hx(0xb3a892))
        for i in range(10 if q else 3):a=U(0,6.28);r=U(0,.55);m.blob(V(np.cos(a)*r*s[0],s[1]*(1.34-.42*r),np.sin(a)*r*s[2]),V(U(.08,.15),.045,U(.07,.13))*(1 if q else 1.4),pk(MO),6 if q else 4,rows=2,jit=.22)
        if q:clump(m,V(s[0]*.8,0,s[2]*.4),12,.22,GR,.10,.032,(.3,.9),2);clump(m,V(-s[0]*.7,0,s[2]*.6),9,.18,GR+STRAW[:1],.08,.032,(.3,.9),2)
    both(f'w_stone_{v}',f)
for v,(H,ln) in enumerate(((1.5,.55),(1.0,.9))):
    def f(m,q):
        N=5;pa=[V(ln*H*(i/N)**1.5,H*(i/N)**.9,.06*np.sin(i*2)) for i in range(N+1)];pa[0][1]=-.08;m.tube(pa,[.10*H**.6*(1-.75*i/N) for i in range(N+1)],BK,7 if q else 4,moss=.8,jit=.12)
        for i in range(1,N+1):
            for w in range(3 if q else 2):
                a=U(-1.1,1.1)+(3.14 if U(0,1)<.18 else 0);L=H*U(.30,.52)*(1.1-.10*i);c=pa[i];d=V(np.cos(a),.10,np.sin(a));e=c+d*L;m.tube([c,e],[.026,.012],DK*1.1,3,jit=.05)
                for k in range(7 if q else 2):
                    t=(k+1)/(7 if q else 2);p=c+(e-c)*t+V(0,.02,0)
                    for z in range(3 if q else 2):m.leaf(p,a+U(-1.5,1.5),U(.13,.20)*H**.4*(1 if q else 1.8),.045*(1 if q else 2),U(-.05,.55),pk((0x3f5a40,0x4d6a48,0x36503a,0x5f7a50))*U(.86,1.14))
    both(f'w_pine_{v}',f)
# mats: turf that covers bare paper ground, ragged edge, short blades and tiny flowers
for v,(cols,top,fl) in enumerate(((DG+GR[:2],GR,None),(MO,GR+STRAW[:1],(0xf4f0e4,0xe8d070)),((0x7a6a42,0x8a7a42,0x6b6f3a),RUST+STRAW[:2],(0x9d6a83,0xb07a8a)))):
    def f(m,q):
        n=13 if q else 8;E=[];I=[]
        for k in range(n):a=k*6.2832/n;d=V(np.cos(a),0,np.sin(a));r=U(.72,1.12);E.append(d*r+V(0,-.05,0));I.append(d*r*.66+V(0,U(.05,.085),0))
        c=V(0,.10,0)
        for k in range(n):j=(k+1)%n;m.quad(E[k],E[j],I[j],I[k],pk(cols)*U(.78,.96),V(0,-3,0));m.tri(I[k],I[j],c,pk(cols)*U(.92,1.08),V(0,-3,0))
        for i in range(70 if q else 9):a=U(0,6.28);r=1.02*np.sqrt(U(0,1));blade(m,V(np.cos(a)*r,.06*(1-r*r)+.01,np.sin(a)*r),U(0,6.28),U(.07,.17)*(1 if q else 1.5),.022 if q else .075,U(.2,.9),pk(top)*U(.85,1.08),1)
        if fl and q:
            for i in range(12):a=U(0,6.28);r=.9*np.sqrt(U(0,1));flower(m,V(np.cos(a)*r,.12*(1-r*r)+.05,np.sin(a)*r),.032,5,pk(fl),hx(0xe0b848),.2)
    both(f'w_mat_{v}',f)
# beds: many plants grown together, about 2.4 m across. The far shape is a few broad blades and dots of colour per plant
def bedof(name,L,Rr,far):
    st=R.bit_generator.state;m=M(name);pts=[];tf=[];tot=sum(n for _,n,_,_ in L);i=0
    for nm,n,s0,s1 in L:
        for _ in range(n):
            for t in range(14):
                a=U(0,6.283);r=Rr*np.sqrt(U(0,1));p=(np.cos(a)*r,np.sin(a)*r)
                if all((p[0]-q[0])**2+(p[1]-q[1])**2>(.62*Rr/np.sqrt(tot)*1.5)**2 for q in pts):break
            pts.append(p);t=M('_t');GEN[nm](t,1);P=np.array(t.P);N=np.array(t.N);C=np.array(t.C);a=U(0,6.283);c,sn=np.cos(a),np.sin(a);Q=np.array([[c,0,sn],[0,1,0],[-sn,0,c]]);k=U(s0,s1);P=P@Q.T*k+V(p[0],-.05,p[1]);cc=U(.86,1.10)*V(U(.96,1.04),1,U(.94,1.06));tf.append((nm,p,a,k,cc));C=np.clip(C*cc,0,1);m.P+=list(P);m.N+=list(N@Q.T);m.C+=list(C)
    f=M(name+'_far')
    for nm,p,a,k,cc in tf:
        if nm in SKIP:continue
        t=M('_t');GEN[nm](t,0);c,sn=np.cos(a),np.sin(a);Q=np.array([[c,0,sn],[0,1,0],[-sn,0,c]]);f.P+=list(np.array(t.P)@Q.T*k+V(p[0],-.05,p[1]));f.N+=list(np.array(t.N)@Q.T);f.C+=list(np.clip(np.array(t.C)*cc,0,1))
    del K['_t']
SKIP=('w_twigs','w_star','w_ivy_9')
for nm,L in dict(fern=[('w_fern_2',2,.8,1.1),('w_fern_0',4,.7,1.1),('w_tuft_4',3,.8,1.3),('w_ivy_0',1,.7,.9)],rust=[('w_fern_1',4,.8,1.2),('w_tuft_3',3,.7,1.1),('w_fern_0',1,.7,.9),('w_caps_1',1,.8,1.1)],grass=[('w_tuft_1',4,.8,1.2),('w_tuft_0',4,.9,1.3),('w_tuft_5',3,.8,1.1),('w_plume',2,.8,1.1),('w_tuft_2',2,.9,1.2)],
    meadow=[('w_tuft_0',4,.8,1.2),('w_aster',3,1,1.4),('w_gold',2,.9,1.2),('w_cotton',2,.9,1.2),('w_fox',1,.8,1),('w_tuft_1',2,.7,1)],poppy=[('w_poppy',5,.9,1.3),('w_tuft_2',3,.8,1.1),('w_seed',2,.8,1.1),('w_tuft_0',2,.8,1)],bell=[('w_bell',6,.9,1.4),('w_fern_0',2,.6,.9),('w_tuft_4',3,.8,1.2)],shrub=[('w_berry',2,.9,1.3),('w_bramble',1,.8,1),('w_fern_1',1,.7,.9),('w_tuft_1',2,.7,1)],
    heath=[('w_heath_0',4,.9,1.4),('w_heath_1',2,.9,1.3),('w_star',2,1,1.4),('w_tuft_2',3,.7,1.1),('w_stone_2',1,.6,.9)],straw=[('w_tuft_2',5,1,1.5),('w_tuft_3',4,.8,1.2),('w_seed',2,.9,1.1),('w_plume',1,.8,1)],floor=[('w_ivy_0',2,.8,1.1),('w_ivy_1',2,.8,1.1),('w_twigs',2,.9,1.2),('w_caps_1',2,.8,1.2),('w_tuft_4',2,.7,1)]).items():bedof('w_patch_'+nm,L,1.2,0)
exec(TAIL)
