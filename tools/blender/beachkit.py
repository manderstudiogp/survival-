"""Jan 1 m: beachkit (models/beachkit.glb + color + normal): what the sea leaves on a beach. Every piece is carved as a distance field (numpy), turned into a dense mesh, coloured point by point,
then cut down in Blender and its detail and soft shade baked (Cycles) into one shared picture.  python3 -I beachkit.py <models dir> [names...]
Frame: y up, ground at y=0. Pieces have a lighter <name>_far on the same picture."""
import sys,json,struct,numpy as np,bpy,bmesh,os
from skimage.measure import marching_cubes
OUT=sys.argv[1];ONLY=sys.argv[2:];TEX=2048
R=np.random.default_rng(11);U=R.uniform
V=lambda *a:np.array(a,float);hx=lambda h:np.array([(h>>16)&255,(h>>8)&255,h&255],float)/255
_g=np.random.default_rng(5).uniform(-1,1,(64,64,64))
def n3(P,f,o=0.):
    q=P*f+o*7.31+100;i=np.floor(q).astype(int);t=q-i;t=t*t*(3-2*t);i&=63;j=(i+1)&63;x,y,z=i[...,0],i[...,1],i[...,2];X,Y,Z=j[...,0],j[...,1],j[...,2];a,b,c=t[...,0],t[...,1],t[...,2]
    return (((_g[x,y,z]*(1-a)+_g[X,y,z]*a)*(1-b)+(_g[x,Y,z]*(1-a)+_g[X,Y,z]*a)*b)*(1-c)+((_g[x,y,Z]*(1-a)+_g[X,y,Z]*a)*(1-b)+(_g[x,Y,Z]*(1-a)+_g[X,Y,Z]*a)*b)*c)
def fbm(P,f,o=0,k=4):return sum(n3(P,f*2**i,o+i)*.5**i for i in range(k))
def cap(P,a,b,ra,rb):
    a=np.asarray(a,float);b=np.asarray(b,float);d=b-a;t=np.clip(((P-a)@d)/(d@d),0,1);return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def path(P,pts,rs):
    d=None
    for a,b,ra,rb in zip(pts,pts[1:],rs,rs[1:]):e=cap(P,a,b,ra,rb);d=e if d is None else smin(d,e,.03)
    return d
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def box(P,c,h,ang=(0,0,0),r=.012):
    Q=P-np.asarray(c,float);ax,ay,az=ang;
    for i,j,a in((1,2,ax),(0,2,ay),(0,1,az)):
        if a:co,si=np.cos(a),np.sin(a);q=Q.copy();q[...,i]=co*Q[...,i]+si*Q[...,j];q[...,j]=-si*Q[...,i]+co*Q[...,j];Q=q
    d=np.abs(Q)-np.asarray(h,float)+r;return np.linalg.norm(np.maximum(d,0),axis=-1)+np.minimum(d.max(-1),0)-r,Q
def grid(lo,hi,res):
    ax=[np.arange(l-res*2,h+res*3,res) for l,h in zip(lo,hi)];return np.stack(np.meshgrid(*ax,indexing='ij'),-1),ax
PIECES={}
def piece(name,lo,hi,res,tris,far,dens=1.):
    def w(f):PIECES[name]=(f,lo,hi,res,tris,far,dens);return f
    return w
# ---- woods
def woodcol(P,N,ax,seed,warm=.35,rot=0.):
    """bleached by sun and salt: silver outside, warm in the cracks, grain along the axis"""
    ax=np.asarray(ax,float);ax/=np.linalg.norm(ax);a=P@ax;Q=P-a[:,None]*ax;st=Q*26+ax*a[:,None]*1.6;g=fbm(st,1.,seed,3);g2=fbm(Q*60+ax*a[:,None]*3,1.,seed+3,2)
    c=hx(0xb9ad9c)+(hx(0xd6cdbd)-hx(0xb9ad9c))*np.clip(.5+g*1.1,0,1)[:,None];w=np.clip(fbm(P,1.1,seed+9,3)*1.6+warm,0,1)[:,None];c=c*(1-w*.55)+hx(0x9a7452)*w*.55
    cr=np.clip((-.20-g)*5,0,1)[:,None];c=c*(1-cr*.55)+hx(0x5e4835)*cr*.55;c*=(.92+.16*np.clip(.5+g2,0,1))[:,None]
    wet=np.clip((.10-P[:,1])/.16,0,1)[:,None];c=c*(1-wet*.45)+hx(0x6d5a42)*wet*.28;return c*(hx(0xe6f2ff)*1.06 if warm<.5 else 1.),(g*.5+.25*g2)
def mosscap(c,P,N,seed,amt=.5,col=0x6f7a3c):m=np.clip((N[:,1]-.55)*3+fbm(P,3.,seed)*2.2-1+amt,0,1)[:,None];return c*(1-m*.8)+hx(col)*(.8+.3*n3(P,30,seed))[:,None]*m*.8
def log(name,L,r,bend,stubs,root,seed,split):
    lo=(-L/2-.5,-.35,-.75-abs(bend));hi=(L/2+.5,1.25,.75+abs(bend))
    def f(P):
        xs=np.linspace(-L/2,L/2,9);pts=[V(x,r*.72+.05*np.sin(x*1.3+seed),bend*(1-(2*x/L)**2)) for x in xs];rs=[r*(1.05-.28*i/8)*(1+.06*np.sin(i*2.1+seed)) for i in range(9)]
        d=path(P,pts,rs)
        for t,a,l,rr in stubs:
            i=int(t*8);b=pts[i];e=b+V(.35*l*np.sign(np.cos(a*3)),np.sin(a)*l,np.cos(a)*l);d=smin(d,cap(P,b,e,rr*1.2,rr*.55),.07)
        if root:
            e=pts[0]
            for k in range(8):
                a=k*.785+.2;q=e+V(-.14-.10*(k%3),np.sin(a)*r*1.9,np.cos(a)*r*1.9);q[1]=max(q[1],-.2);z=q+V(-.05,np.sin(a)*.25,np.cos(a)*.25);d=smin(d,path(P,[e+V(.18,0,0),q,z],[r*.55,r*.24,.03]),.10)
        # splintered end
        x1=L/2;sp=x1-.12+.34*fbm(np.stack([P[...,0]*0,P[...,1]*9,P[...,2]*9],-1),1.,seed+2,2);d=np.maximum(d,P[...,0]-sp)
        if split:d=np.maximum(d,-(np.abs(P[...,2]-pts[6][2]-.3*(P[...,1]-r)*.3)-.018-.05*np.clip((P[...,0]-L*.05)/L*2,0,1))*1. if False else d)
        return d+.018*fbm(P,2.4,seed,3)
    def c(P,N):return woodcol(P,N,(1,0,0),seed)
    PIECES[name]=((f,c,.022),lo,hi,.021,760,150,1.)
log('log_0',4.2,.27,.22,[(.3,1.1,.55,.07),(.5,2.3,.42,.06),(.7,.5,.5,.05),(.85,2.0,.25,.045)],1,1,0)
log('log_1',2.7,.33,-.12,[(.4,1.3,.3,.08),(.65,2.6,.35,.07)],0,2,1)
log('log_2',3.3,.17,.35,[(.35,.9,.95,.06),(.55,2.4,.8,.05),(.72,1.2,.7,.045),(.85,.6,.5,.035)],1,3,0)
def _root(P):
    d=path(P,[V(0,-.1,0),V(.06,.45,.02),V(.10,.95,-.03)],[.36,.30,.24])
    for k in range(10):
        a=k*.628+.2*np.sin(k*3);l=.75+.35*np.sin(k*2.3);e=V(np.cos(a),0,np.sin(a));d=smin(d,path(P,[V(0,.18+.10*(k%3),0),e*.42*l+V(0,.22+.16*(k%2),0),e*.85*l+V(0,.02+.30*(k%3==0),0),e*1.15*l+V(.1*np.sin(k),-.06+.42*(k%3==0),.1*np.cos(k))],[.17,.11,.065,.02]),.09)
    d=np.maximum(d,P[...,1]-.86-.2*fbm(P*V(8,0,8),1.,4,2));return d+.02*fbm(P,2.6,4,3)
PIECES['root_0']=((_root,lambda P,N:(lambda c,g:(mosscap(c,P,N,3,.25),g))(*woodcol(P,N,(0,1,0),4,.45)),.022),(-1.4,-.3,-1.4),(1.4,1.2,1.4),.023,900,170,1.)
def _sticks(P):
    r=np.random.default_rng(3);d=None
    for k in range(9):
        a=r.uniform(0,3.14);l=r.uniform(.35,.85);c=V(r.uniform(-.3,.3),.03+.028*k*.6,r.uniform(-.25,.25));e=V(np.cos(a)*l,r.uniform(-.05,.07),np.sin(a)*l);q=path(P,[c-e,c+V(0,.03,.03),c+e],[.035,.03,.016]);d=q if d is None else np.minimum(d,q)
    return d+.006*fbm(P,7,2,2)
PIECES['sticks']=((_sticks,lambda P,N:woodcol(P,N,(1,0,.3),8,.3),.006),(-1.15,-.1,-1.15),(1.15,.45,1.15),.013,520,120,.7)
# ---- tide rocks: worn round, barnacles above, mussels in a dark belt, weed on top, sand-scoured foot
def rock(name,r,seed,tris=620):
    r=V(*r);rs=np.random.default_rng(seed);cut=[(lambda v:v/np.linalg.norm(v))(rs.normal(size=3)*V(1,.7,1)) for _ in range(7)]
    lo=-r*1.3;hi=r*1.3;lo[1]=-.35;hi[1]=r[1]*1.75
    def f(P):
        q=P-V(0,r[1]*.45,0);d=(np.linalg.norm(q/r,axis=-1)-1)*r.min()
        for i,n in enumerate(cut):d=-smin(-d,-((q/r)@n-(.66+.06*(i%3)))*r.min(),.06)
        la=np.sin((P[...,1]*1.0+.25*P[...,0]+.15*P[...,2])*11+2*n3(P,1.2,seed));return d+.085*fbm(P,1.7,seed,3)*r.min()/.5+.012*la
    def c(P,N):
        n=fbm(P,2.2,seed,4);base=hx(0x6f665c)+(hx(0x97897a)-hx(0x6f665c))*np.clip(.5+n,0,1)[:,None];ru=np.clip(fbm(P,1.3,seed+5)*2-.35,0,1)[:,None];base=base*(1-ru*.45)+hx(0x9b6a46)*ru*.45
        h=P[:,1]/r[1];g=.5*n
        mu=np.clip(1-np.abs(h-.28-.18*n)/.20,0,1)*np.clip(.9-np.abs(N[:,1]),0,1);cell=n3(P,34,seed);m=np.clip(mu*2.2+cell*1.1-.9,0,1);base=base*(1-m[:,None]*.85)+(hx(0x2b2a3a)+(hx(0x4b4560)-hx(0x2b2a3a))*np.clip(.5+n3(P,60,2),0,1)[:,None])*m[:,None]*.85;g=g+m*.9*np.clip(.5+cell,0,1)
        ba=np.clip(1-np.abs(h-.66-.2*n)/.22,0,1);ce=n3(P,46,seed+3);b=np.clip((ba*1.5+ce*1.6-1.35)*3,0,1);base=base*(1-b[:,None]*.85)+hx(0xded6c4)*b[:,None]*.85;g=g+b*1.1
        w=np.clip((N[:,1]-.45)*2.4+fbm(P,2.6,seed+7)*2.4-.45,0,1)*np.clip((h-.25)*3,0,1);base=base*(1-w[:,None]*.9)+(hx(0x56702c)+(hx(0x8a9440)-hx(0x56702c))*np.clip(.5+n3(P,17,1),0,1)[:,None])*w[:,None]*.9;g=g+w*.5*n3(P,24,6)
        ft=np.clip((.10-P[:,1])/.18,0,1)[:,None];base=base*(1-ft*.55)+hx(0x4a4036)*ft*.55;return base,g
    PIECES[name]=((f,c,.03),lo,hi,float(r.max()/34),tris,120,1.)
rock('rock_0',(.95,.72,.75),21);rock('rock_1',(.62,.42,.55),22,420);rock('rock_2',(1.35,1.15,1.05),23,760);rock('rock_3',(.85,.34,.68),24,420)
def _pool(P):
    d=None
    for k in range(9):
        a=k*.698+.1*np.sin(k*5);l=.82+.12*np.sin(k*2.7);r=V(.34+.08*np.sin(k*1.9),.26+.11*np.sin(k*3.1+1),.30);q=(np.linalg.norm((P-V(np.cos(a)*l,.06,np.sin(a)*l))/r,axis=-1)-1)*r.min();d=q if d is None else smin(d,q,.07)
    b=(np.linalg.norm((P-V(0,-.10,0))/V(.95,.17,.95),axis=-1)-1)*.17;d=smin(d,b,.05);return d+.035*fbm(P,2.6,31,3)
def _poolc(P,N):
    c,g=PIECES['rock_0'][0][1](P*V(1,2.2,1)*.9,N);l=np.hypot(P[:,0],P[:,2]);i=np.clip((.66-l)/.12,0,1)*np.clip((.16-P[:,1])/.06,0,1);co=hx(0x2f5a58)+(hx(0x6a8f5a)-hx(0x2f5a58))*np.clip(.5+1.4*fbm(P,5,3),0,1)[:,None];c=c*(1-i[:,None])+co*i[:,None]
    for k,(x,z,r,h) in enumerate(((.2,.1,.09,0xd9566a),(-.28,.2,.07,0x6fc08a),(.05,-.32,.08,0xe08a3c),(-.1,-.06,.05,0xd9566a),(.38,-.18,.06,0x9a6bc0))):
        d=np.hypot(P[:,0]-x,P[:,2]-z);a=np.arctan2(P[:,2]-z,P[:,0]-x);m=np.clip((r*(.75+.25*np.cos(a*(9 if k!=2 else 5)))-d)/.012,0,1)[:,None]*(l<.7)[:,None];c=c*(1-m)+hx(h)*(1.1-.5*np.clip(d/r,0,1))[:,None]*m
    return c,g
PIECES['pool']=((_pool,_poolc,.02),(-1.35,-.3,-1.35),(1.35,.55,1.35),.024,780,150,1.3)
def _stones(P):
    r=np.random.default_rng(9);d=None
    for k in range(17):
        a=r.uniform(0,6.28);l=.62*r.uniform(0,1)**.6;s=r.uniform(.07,.17);e=V(s,s*r.uniform(.5,.75),s*r.uniform(.75,1));q=(np.linalg.norm((P-V(np.cos(a)*l,e[1]*.45,np.sin(a)*l))/e,axis=-1)-1)*e.min();d=q if d is None else np.minimum(d,q)
    return d+.006*fbm(P,5,9,2)
def _stonesc(P,N):
    i=np.floor(P[:,[0,2]]*5.+20);k=np.abs(np.sin(i[:,0]*12.9+i[:,1]*78.2)*437.5)%1;pal=np.array([hx(h) for h in(0x8d877c,0x6e7177,0xa99d8b,0x59606a,0xb9a68d,0x7c6a5c)]);b=n3(P,3.,4)*.5+.5;c=pal[(b*5.99).clip(0,5).astype(int)]*(.9+.2*n3(P,9,3))[:,None]
    v=np.clip(1-np.abs(n3(P,7,8))*16,0,1)[:,None]*.5;return c*(1-v)+hx(0xe4ddcf)*v,n3(P,40,2)*.2
PIECES['stones']=((_stones,_stonesc,.006),(-.95,-.12,-.95),(.95,.3,.95),.0155,520,110,.9)
# ---- small life
def star(name,ca,cb,seed):
    def f(P):
        d=None
        for k in range(5):
            a=k*1.2566+.15*np.sin(k*4+seed);e=V(np.cos(a),0,np.sin(a));s=V(-e[2],0,e[0]);q=path(P*V(1,1.5,1),[V(0,.03,0),e*.13+s*.01+V(0,.028,0),e*.25+s*.045*np.sin(k*2+seed)+V(0,.014,0)],[.060,.040,.012]);d=q if d is None else smin(d,q,.03)
        return np.maximum(d,-P[...,1]-.01)
    def c(P,N):
        b=np.clip(n3(P,75,seed)*3-.5,0,1)[:,None];l=np.hypot(P[:,0],P[:,2])[:,None]/.26;return (hx(ca)*(1-l)+hx(cb)*l)*(1-b*.65)+hx(0xf0dcc0)*b*.65,b[:,0]*1.
    PIECES[name]=((f,c,.004),(-.31,-.03,-.31),(.31,.1,.31),.0062,260,60,.55)
star('star_0',0xe0703a,0xc8502c,1);star('star_1',0x8a4a8c,0xb0628a,5)
def _shell(P):
    d=None
    for k,(x,z,s,ry,ti) in enumerate(((-.16,.02,.15,.4,.35),(.12,.12,.11,2.2,.5),(.06,-.16,.13,-1.2,.25))):
        Q=P-V(x,.0,z);c,si=np.cos(ry),np.sin(ry);q=np.stack([c*Q[...,0]+si*Q[...,2],Q[...,1],-si*Q[...,0]+c*Q[...,2]],-1);a=np.arctan2(q[...,0],q[...,2]+s*.9);l=np.hypot(q[...,0],q[...,2]+s*.9)/(1.75*s);rb=.010*np.cos(a*26)*np.clip(l,0,1)
        h=s*.42*np.sqrt(np.clip(1-(l*1.9-1)**2,0,1))*np.clip(1.15-np.abs(a)*1.05,0,1);top=q[...,1]-(h+rb);fan=np.maximum(l-1,np.abs(a)-.80)*s;e=np.maximum(np.maximum(top,-q[...,1]-.012),fan);d=e if d is None else np.minimum(d,e)
    # a turban snail and a sand dollar
    for i in range(5):t=i/4;r=.060*(1-t*.78);q=np.linalg.norm(P-V(-.02+.02*i,.045+.030*i,.20+.004*i),axis=-1)-r;d=np.minimum(d,q)
    sd=np.maximum(np.hypot(P[...,0]-.27,P[...,2]+.02)-.085,np.abs(P[...,1]-.012)-.014);return np.minimum(d,sd)
def _shellc(P,N):
    c=np.tile(hx(0xe9d8c2),(len(P),1));b=n3(P,7,3)*.5+.5;c=c*(1-.45*b[:,None])+hx(0xd89a86)*.45*b[:,None];rg=(.5+.5*np.sin(np.linalg.norm(P*V(1,.3,1),axis=1)*130))[:,None];c=c*(1-.22*rg)+hx(0x9a6a5a)*.22*rg
    s=np.linalg.norm(P-V(.02,.1,.208),axis=1)<.115;c[s]=c[s]*.45+hx(0x7a8a86)*.55;d=np.hypot(P[:,0]-.27,P[:,2]+.02);a=np.arctan2(P[:,2]+.02,P[:,0]-.27);m=(d<.09);pt=np.clip((np.cos(a*5)*.03+.022-np.abs(d-.03))*60,0,1)[:,None]*m[:,None];c[m]=hx(0xe8e2d4);c=c*(1-pt*.45)+hx(0x8f8676)*pt*.45;return c,rg[:,0]*.2
PIECES['shells']=((_shell,_shellc,.002),(-.36,-.03,-.36),(.4,.26,.36),.0072,420,70,.6)
def kelp(name,n,seed,sz):
    r=np.random.default_rng(seed);RB=[]
    for k in range(n):
        a=r.uniform(0,6.28);p=V(r.uniform(-.2,.2)*sz,.035+.02*(k%3),r.uniform(-.2,.2)*sz);pts=[p]
        for i in range(7):a+=r.uniform(-.75,.75);p=p+V(np.cos(a),0,np.sin(a))*.16*sz;p[1]=.022+.03*r.uniform(0,1)*(1-i/7);pts.append(p)
        RB.append((pts,r.uniform(.045,.075)*sz))
    def f(P):
        d=None
        for pts,w in RB:
            q=path(P*V(1,2.6,1),[p*V(1,2.6,1) for p in pts],[.02]+[w*.95,w,w*.9,w*.8,w*.6,w*.4,.012]);d=q if d is None else np.minimum(d,q)
            d=np.minimum(d,np.linalg.norm(P-pts[0]-V(0,.03,0),axis=-1)-.048*sz)
        return d+.008*n3(P,16,seed)
    def c(P,N):
        b=(.5+n3(P,6,seed))[:,None].clip(0,1);c=hx(0x4a4a1c)*(1-b)+hx(0x7d6a24)*b;s=np.clip(1-np.abs(n3(P*V(1,.2,1),22,seed+2))*7,0,1)[:,None]*.4;return c*(1-s)+hx(0x2c2f14)*s,n3(P,30,seed)*.5
    PIECES[name]=((f,c,.004),(-1.25*sz,-.05,-1.25*sz),(1.25*sz,.2*sz+.05,1.25*sz),.0165*sz,520,110,.8)
kelp('kelp_0',7,2,1.);kelp('kelp_1',4,6,.75)
# ---- what people lost
def _float(P):
    q=np.linalg.norm(P-V(0,.16,0),axis=-1)-.165;d=q
    Q=P-V(0,.16,0);a=np.arctan2(Q[...,2],Q[...,0]);e=np.arcsin(np.clip(Q[...,1]/(np.linalg.norm(Q,axis=-1)+1e-9),-1,1));m=np.minimum(np.abs(np.sin(a*4+e*4)),np.abs(np.sin(a*4-e*4)))*.05*np.cos(e);net=np.hypot(np.maximum(m,0),np.abs(q))-.011;d=np.minimum(d,net);d=np.minimum(d,np.linalg.norm(P-V(.02,.325,.01),axis=-1)-.030);return np.minimum(d,path(P,[V(.02,.33,0),V(.10,.30,.10),V(.20,.10,.18),V(.30,.02,.10),V(.42,.02,.16)],[.012]*5))
def _floatc(P,N):
    Q=P-V(0,.16,0);r=np.linalg.norm(Q,axis=1);g=r<.1682;c=np.tile(hx(0xa88f5e),(len(P),1));t=np.clip((Q[:,1]+.16)/.32,0,1)[:,None];c[g]=(hx(0x2f8f86)*(1-t)+hx(0x9fe0cc)*t)[g];return c*(.9+.2*n3(P,50,3)[:,None]),n3(P,80,2)*.2
PIECES['float']=((_float,_floatc,.002),(-.22,-.02,-.22),(.46,.38,.26),.0066,420,80,.6)
def _barrel(P):
    a=.38;c,s=np.cos(a),np.sin(a);q=np.stack([c*P[...,0]+s*(P[...,1]-.12),-s*P[...,0]+c*(P[...,1]-.12),P[...,2]],-1);l=q[...,0];rr=np.hypot(q[...,1],q[...,2]);th=np.arctan2(q[...,2],q[...,1]);R0=.40-.16*(l/.55)**2*.55
    st=np.abs(((th/6.2832*14)%1)-.5);sh=np.maximum(np.abs(rr-R0+.02)-.024-.006*np.clip(st-.42,0,1)*-10,np.abs(l)-.56-.03*np.sin(np.floor(th/6.2832*14)*3.7));mi=(np.floor(th/6.2832*14)%14==3)|(np.floor(th/6.2832*14)%14==4);sh=np.where(mi&(l>-.1),np.maximum(sh,l+.1+.1*np.sin(th*20)),sh)
    d=sh
    for x in(-.42,-.2,.2,.42):d=np.minimum(d,np.maximum(np.abs(rr-(.40-.16*(x/.55)**2*.55)-.012)-.010,np.abs(l-x)-.026))
    d=np.minimum(d,np.maximum(rr-R0+.02,np.abs(l+.47)-.022));return d+.004*fbm(P,6,3,2)
def _barrelc(P,N):
    a=.38;c_,s=np.cos(a),np.sin(a);l=c_*P[:,0]+s*(P[:,1]-.12);y=-s*P[:,0]+c_*(P[:,1]-.12);rr=np.hypot(y,P[:,2]);th=np.arctan2(P[:,2],y);c,g=woodcol(P,N,(c_,s,0),12,.75);c=c*hx(0xd8b48c)*1.15;k=np.floor(th/6.2832*14);c*=(.86+.25*(np.abs(np.sin(k*12.9))%1))[:,None];gp=np.clip(1-np.abs(((th/6.2832*14)%1)-.0)*16,0,1)+np.clip(1-np.abs(((th/6.2832*14)%1)-1)*16,0,1);c*=(1-.55*gp)[:,None]
    R0=.40-.16*(l/.55)**2*.55
    for x in(-.42,-.2,.2,.42):m=((np.abs(l-x)<.027)&(rr>R0-.005))[:,None];ru=np.clip(.5+fbm(P,8,3),0,1)[:,None];c=np.where(m,hx(0x4a3a34)*(1-ru)+hx(0x9a5430)*ru,c)
    return mosscap(c,P,N,8,-.1),g*.6
PIECES['barrel']=((_barrel,_barrelc,.008),(-.75,-.35,-.5),(.75,.75,.5),.0165,760,150,1.)
def planks(name,bx,seed):
    def f(P):
        d=None
        for c,h,a in bx:q,_=box(P,c,h,a);d=q if d is None else np.minimum(d,q)
        return d+.010*fbm(P*V(1,3,3),2.5,seed,3)
    def c(P,N):
        c,g=woodcol(P,N,(1,.1,.15),seed,.9);c=c*hx(0xcaa27c)*1.1;n=np.clip(n3(P,9,seed)*4-2.2,0,1)[:,None];c=c*(1-n)+hx(0x6b3f2a)*n;b=np.clip(n3(P,55,seed)*3-1.1+fbm(P,2,seed)*1.6,0,1)[:,None];return mosscap(c*(1-b*.7)+hx(0xd8d0c0)*b*.7,P,N,seed,-.05),g+b[:,0]*.4
    lo=(-1.9,-.3,-.9);hi=(1.9,1.1,.9);PIECES[name]=((f,c,.012),lo,hi,.019,520,120,.9)
planks('planks_0',[((0,.06,.12),(1.5,.032,.14),(0,.10,.03)),((-.25,.10,-.22),(1.1,.03,.13),(.05,-.22,-.02)),((.5,.16,.0),(.75,.035,.12),(0,.9,.10))],14)
planks('planks_1',[((.1,.30,0),(1.35,.10,.10),(0,.15,.30)),((.15,.34,.16),(.9,.03,.15),(.9,.15,.30)),((-.6,.05,-.35),(.8,.03,.13),(0,-.5,.05))],15)
def _crate(P):
    d=None
    for i in range(4):
        for s in(-1,1):
            for c,h,a in((V(s*.34,-.24+.165*i+.1,0),(.018,.072,.36),0),(V(0,-.24+.165*i+.1,s*.34),(.36,.072,.018),0)):
                if (i==3 and s==1) or (i==2 and s==1 and c[2]>0):continue
                q,_=box(P,c,h,(.05*np.sin(i*3+s),0,.04*np.cos(i*5+s)));d=q if d is None else np.minimum(d,q)
    for x in(-1,1):
        for z in(-1,1):q,_=box(P,(x*.31,.1,z*.31),(.035,.36-.1*(x+z>1),.035));d=np.minimum(d,q)
    q,_=box(P,(.55,.03,.25),(.33,.018,.07),(0,.7,.05));return np.minimum(d,q)+.006*fbm(P,6,3,2)
PIECES['crate']=((lambda P:_crate((lambda a:np.stack([np.cos(a)*P[...,0]+np.sin(a)*P[...,1],-np.sin(a)*P[...,0]+np.cos(a)*P[...,1],P[...,2]],-1))(.22)),lambda P,N:(lambda c,g:(c*hx(0xcfa67c)*1.15,g))(*woodcol(P*V(1,.35,1),N,(1,0,.6),16,.8)),.008),(-.6,-.35,-.6),(1.,.75,.65),.0165,620,130,.9)
def rust(P,N,seed):
    n=np.clip(.5+fbm(P,5,seed),0,1)[:,None];c=hx(0x5a3626)*(1-n)+hx(0xa75c30)*n;k=np.clip(fbm(P,2.2,seed+4)*2.4,0,1)[:,None];c=c*(1-k*.7)+hx(0x3c3a3c)*k*.7;b=np.clip(n3(P,44,seed)*3-1.3+fbm(P,1.8,seed)*1.5,0,1)[:,None];return c*(1-b*.8)+hx(0xdcd4c4)*b*.8,fbm(P,14,seed,2)*.5+b[:,0]*.8
def _anchor(P):
    d=path(P,[V(-.9,.05,0),V(.55,.62,.05)],[.075,.06]);t=V(.64,.66,.05);Q=P-t;rg=np.hypot(np.hypot(Q[...,0]*.9+Q[...,1]*.4,Q[...,2])-.13,Q[...,1]*.9-Q[...,0]*.4)-.026;d=np.minimum(d,rg);d=np.minimum(d,path(P,[V(.36,.54,-.62),V(.42,.57,.05),V(.36,.54,.70)],[.05,.075,.05]))
    pts=[V(-.9+.30*(1-np.cos(a)),.05+.10*(1-np.cos(a)),np.sin(a)*.62) for a in np.linspace(-1.35,1.35,9)];pts=[p+V(.35*abs(p[2])**1.5,0,0) for p in pts];d=smin(d,path(P,pts,[.03]+[.07]*7+[.03]),.05)
    for s in(-1,1):q,_=box(P,(-.56,.16,s*.58),(.16,.026,.11),(0,s*.5,.3));d=np.minimum(d,q)
    return d+.010*fbm(P,7,3,2)
PIECES['anchor']=((_anchor,lambda P,N:rust(P,N,17),.012),(-1.1,-.2,-.95),(.95,.95,.95),.0175,720,150,1.)
def _cannon(P):
    a=V(-1.0,.06,0);b=V(1.0,.40,.0);ax=(b-a)/np.linalg.norm(b-a);t=(P-a)@ax;r=np.linalg.norm(P-a-t[...,None]*ax,axis=-1);L=np.linalg.norm(b-a);prof=.205-.075*np.clip(t/L,0,1)
    for x,w,h in((.06,.05,.045),(.62,.03,.025),(1.18,.03,.025),(L-.06,.07,.05)):prof=prof+h*np.exp(-((t-x)/w)**2)
    d=np.maximum(r-prof,np.maximum(-t,t-L));d=np.maximum(d,-(np.maximum(r-.065,L-.5-t)));d=np.minimum(d,np.linalg.norm(P-a+ax*.10,axis=-1)-.085);d=np.minimum(d,cap(P,a+ax*.95+V(0,0,-.32),a+ax*.95+V(0,0,.32),.06,.06));return d+.010*fbm(P,6,8,2)
PIECES['cannon']=((_cannon,lambda P,N:rust(P,N,19),.012),(-1.35,-.3,-.45),(1.25,.75,.45),.0175,620,130,1.)
def _ribs(P):
    d=path(P,[V(-2.0,.05,0),V(-1,.12,.05),V(0,.16,0),V(1,.12,-.06),V(2.1,.02,0)],[.10,.14,.15,.13,.07])
    for i in range(11):x=-2.+i*.4;q,_=box(P,(x,.16,0),(.07,.17,.10),(0,0,.1*np.sin(i)),.04);d=smin(d,q,.05)
    for i in range(6):
        x=-1.55+i*.62;h=(1.05,1.5,1.75,1.7,1.35,.95)[i]
        for s in(-1,1):
            if (i,s)==(4,1):h_=.5
            else:h_=h
            pts=[V(x,.14,s*.08)]+[V(x+.18*t*s*.3+.12*t,.14+h_*np.sin(t*1.45)*1.0,s*(.10+h*.78*np.sin(t*2.35)**.8 if t<1 else .1+h*.62)) for t in np.linspace(.2,1,7)];d=smin(d,path(P,pts,[.07,.075,.072,.066,.058,.05,.042,.022]),.03)
    return d+.010*fbm(P,4,5,3)
def _ribsc(P,N):
    n=np.clip(.5+fbm(P,3,7)*1.2,0,1)[:,None];c=hx(0xcfc3a8)*(1-n)+hx(0xefe6d2)*n;p=np.clip(-.15-n3(P,24,5),0,1)[:,None]*1.6;c=c*(1-p.clip(0,1)*.5)+hx(0x8a7656)*p.clip(0,1)*.5;f=np.clip((.25-P[:,1])/.3,0,1)[:,None];c=c*(1-f*.4)+hx(0x8b7a58)*f*.4;return mosscap(c,P,N,9,-.05,0x7c8648),n3(P,24,5)*.5
PIECES['ribs']=((_ribs,_ribsc,.008),(-2.4,-.25,-1.75),(2.4,2.1,1.75),.031,1500,300,1.6)
def _skiff(P):
    a=.48;c,s=np.cos(a),np.sin(a);Q=P-V(0,.42,0);y=c*Q[...,1]-s*Q[...,2];z=s*Q[...,1]+c*Q[...,2];x=Q[...,0];t=np.clip(x/1.75,-1,1);w=.66*(1-np.clip(t,0,1)**2.4)*(1-.28*np.clip(-t,0,1)**2);kl=-.42+.20*np.clip(t,0,1)**3;h=np.clip((y-kl)/(.34-kl),0,1.);sec=w*h**.55
    sh=np.maximum(np.maximum(np.abs(np.abs(z)-sec)*.72-.020,y-.30-.10*np.clip(t,0,1)**2+.02*np.sin(x*9)),kl-.02-y);sh=np.maximum(sh,np.abs(x)-1.75);st=np.maximum(np.abs(x+1.70)-.03,np.maximum(np.abs(z)-sec,np.maximum(kl-y,y-.28)));d=np.minimum(sh,st)
    hole=np.linalg.norm((np.stack([x+.35,y+.14,z-.45],-1))/V(.5,.26,.5),axis=-1)-1+.35*n3(P,5,3);d=np.maximum(d,-hole*.25)
    for X in(-.95,-.1,.75):d=np.minimum(d,np.maximum(np.abs(x-X)-.10,np.maximum(np.abs(y-.10)-.016,np.abs(z)-w*.93)))
    for X in np.arange(-1.4,1.4,.35):d=np.minimum(d,np.maximum(np.abs(x-X)-.022,np.maximum(np.abs(np.abs(z)-sec+.028)*.75-.020,np.maximum(y-.24,kl-y))))
    d=np.minimum(d,np.maximum(np.maximum(np.abs(np.abs(z)-sec)-.045,np.abs(y-.30-.10*np.clip(t,0,1)**2)-.028),np.abs(x)-1.72));return d+.006*fbm(P,5,3,2)
def _skiffc(P,N):
    a=.48;c_,s=np.cos(a),np.sin(a);y=c_*(P[:,1]-.42)-s*P[:,2];c,g=woodcol(P,N,(1,0,0),22,.6);pl=np.floor((y+.5)/.115);c=c*hx(0xd9b690)*1.1*(.88+.22*(np.abs(np.sin(pl*7.7))))[:,None];gp=np.clip(1-np.abs(((y+.5)/.115)%1-.02)*14,0,1);c*=(1-.6*gp)[:,None];pt=(np.clip(fbm(P,2.,5)*3+.6,0,1)*(np.abs(N@V(0,-s*0+c_*0,1))>.25)*(y<.27))[:,None];c=c*(1-pt*.62)+hx(0x4f7f86)*pt*.62*(.85+.3*n3(P,20,2)[:,None]);return mosscap(c,P,N,23,-.15),g*.7-gp*.6
PIECES['skiff']=((_skiff,_skiffc,.010),(-1.95,-.35,-1.15),(1.95,1.25,1.15),.021,1500,300,1.5)
# ---- for the wreck's sides (backs at z=0, they look to +z, tops at y=0 for what hangs)
def _barn(P):
    r=np.random.default_rng(13);d=(np.linalg.norm((P-V(0,0,-.05))/V(.40,.30,.085),axis=-1)-1)*.085
    for k in range(46):
        a=r.uniform(0,6.28);l=r.uniform(0,1)**.6;c=V(np.cos(a)*l*.37,np.sin(a)*l*.27,0);h=.028+.035*r.uniform(0,1)*(1.2-l);w=.022+.020*r.uniform(0,1);z=P[...,2]-.01;q=np.hypot(P[...,0]-c[0],P[...,1]-c[1]);co=np.maximum(q-w*(1-.55*np.clip(z/h,0,1)),z-h);co=np.maximum(co,-(np.maximum(q-w*.30,h*.45-z)));d=np.minimum(d,np.maximum(co,-z-.03))
    return d
def _barnc(P,N):
    b=(.5+n3(P,14,3))[:,None].clip(0,1);c=hx(0xcfc6b2)*(1-b)+hx(0xece6d8)*b;lo=np.clip((.018-P[:,2])/.02,0,1)[:,None];c=c*(1-lo*.8)+hx(0x3d3a34)*lo*.8;m=np.clip(n3(P,6,8)*3-.6,0,1)[:,None]*lo;return c*(1-m)+hx(0x55632e)*m,n3(P,60,2)*.2
PIECES['barn']=((_barn,_barnc,.003),(-.44,-.34,-.03),(.44,.34,.12),.0085,560,90,.7)
def _weed(P):
    r=np.random.default_rng(17);d=None
    for k in range(13):
        x=-.62+k*.103+r.uniform(-.03,.03);L=r.uniform(.5,1.5);z=.03+.03*(k%3);pts=[V(x+.05*np.sin(i*.9+k),-L*i/6,z+.03*np.sin(i*1.3+k*2)) for i in range(7)];w=r.uniform(.028,.050);q=path(P*V(1,1,2.2),[p*V(1,1,2.2) for p in pts],[w*.5,w,w*1.05,w,w*.9,w*.6,.008]);d=q if d is None else np.minimum(d,q)
        if k%3==0:d=np.minimum(d,np.linalg.norm(P-pts[3]-V(.03,0,.02),axis=-1)-.030)
    return d+.006*n3(P,20,4)
PIECES['weed']=((_weed,PIECES['kelp_0'][0][1],.004),(-.78,-1.62,-.06),(.78,.08,.22),.0165,620,110,.8)
def _ropes(P):
    d=None
    for k,(a,b,sag,z) in enumerate(((-1.25,.25,.75,.05),(-.35,1.25,.95,.10),(-1.1,1.1,.35,.02))):
        pts=[V(a+(b-a)*t,-.05-sag*(1-(2*t-1)**2)+(.03 if k==2 else 0),z+.05*np.sin(t*9)) for t in np.linspace(0,1,13)];q=path(P,pts,[.026]*13);d=q if d is None else np.minimum(d,q)
    for x,L in((-1.2,1.3),(1.15,.9),(.3,.5)):d=np.minimum(d,path(P,[V(x,0,.05),V(x+.04,-L*.5,.08),V(x-.03,-L,.05)],[.026,.025,.030]));d=np.minimum(d,np.linalg.norm(P-V(x-.03,-L,.05),axis=-1)-.055)
    a=np.arctan2(P[...,1],P[...,2]);return d-.004*np.sin(P[...,0]*150+P[...,1]*150)
PIECES['ropes']=((_ropes,lambda P,N:(lambda b,g:((hx(0x9a8256)*(1-b)+hx(0x6a5a38)*b)*(1-.35*g[:,None]),g*.6))((.5+n3(P,5,2))[:,None].clip(0,1),np.clip(.5+.5*np.sin(P[:,0]*150+P[:,1]*150),0,1)),.002),(-1.35,-1.45,-.06),(1.35,.1,.24),.0175,760,140,.9)
def _brk(P):
    d=None
    for k,(y,L,w,a,b) in enumerate(((0,1.5,.12,.05,.10),(-.25,1.05,.115,-.06,.22),(-.50,1.3,.12,.10,.05))):
        q,Q=box(P,(0,y,.10),(L/2,w,.026),(0,b,a));e=L/2-.16+.20*fbm(np.stack([P[...,1]*13,P[...,2]*9,P[...,0]*0+k],-1),1.,k+2,2);q=np.maximum(q,Q[...,0]-e);d=q if d is None else np.minimum(d,q)
    q,_=box(P,(-.45,-.25,.05),(.055,.44,.05));return np.minimum(d,q)+.006*fbm(P*V(1,4,4),3,3,2)
PIECES['brk']=((_brk,PIECES['planks_0'][0][1],.008),(-.9,-.78,-.05),(.9,.25,.36),.0155,460,110,.9)
# ---- build
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=12;S.cycles.device='CPU';S.render.bake.margin=6;S.render.bake.use_selected_to_active=True
S.world=bpy.data.worlds.new('w')
def mk(name,Vv,F):
    me=bpy.data.meshes.new(name);me.vertices.add(len(Vv));me.vertices.foreach_set('co',np.c_[Vv[:,0],-Vv[:,2],Vv[:,1]].ravel());me.loops.add(len(F)*3);me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3));me.loops.foreach_set('vertex_index',F.ravel());me.update(calc_edges=True);o=bpy.data.objects.new(name,me);S.collection.objects.link(o);return o
LOW=[];HI_={}
for nm,((f,cf,dp),lo,hi,res,tris,far,dens) in PIECES.items():
    if ONLY and nm not in ONLY:continue
    G,ax=grid(lo,hi,res);D=f(G);Vv,F,N,_=marching_cubes(D,0.,spacing=(res,)*3,gradient_direction='ascent');Vv=Vv+np.array([a[0] for a in ax]);
    e=res*.7;N=np.stack([f(Vv+V(*(e*(np.arange(3)==i))))-f(Vv-V(*(e*(np.arange(3)==i)))) for i in range(3)],1);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    C,g=cf(Vv,N);H=Vv+N*(np.asarray(g)*dp)[:,None]
    a_,b_,c_=(Vv[F[:,i]] for i in range(3));fn=np.cross(b_-a_,c_-a_);
    if (fn*(N[F[:,0]])).sum()<0:F=F[:,::-1].copy()
    o=mk(nm+'_hi',H,F);o.data.polygons.foreach_set('use_smooth',[True]*len(F));at=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.c_[np.clip(C,0,1)**2.2,np.ones(len(C))].ravel());HI_[nm]=o
    l=mk(nm,Vv,F);bpy.context.view_layer.objects.active=l;bpy.ops.object.select_all(action='DESELECT');l.select_set(True)
    m=l.modifiers.new('d','DECIMATE');m.ratio=min(1,tris/len(F));bpy.ops.object.modifier_apply(modifier='d')
    bm=bmesh.new();bm.from_mesh(l.data);z=min(v.co.z for v in bm.verts);zl=-.10 if z<-.14 and nm not in('barn','weed','ropes','brk') else -9;bmesh.ops.delete(bm,geom=[q for q in bm.faces if all(v.co.z<zl for v in q.verts)],context='FACES');bm.to_mesh(l.data);bm.free()
    bpy.ops.object.shade_smooth_by_angle(angle=.9);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.002,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
    l['dens']=dens;LOW.append(l);print(nm,len(F),'->',len(l.data.polygons),flush=True)
# one picture: islands scaled by size and by how close you look
bpy.ops.object.select_all(action='DESELECT')
for l in LOW:
    l.select_set(True);uv=l.data.uv_layers.active.data;a3=sum(p.area for p in l.data.polygons);U_=np.empty(len(uv)*2);uv.foreach_get('uv',U_);U_=U_.reshape(-1,2);li=np.array([p.loop_indices[:3] for p in l.data.polygons]);q=U_[li];d1=q[:,1]-q[:,0];d2=q[:,2]-q[:,0];a2=np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]).sum()/2
    k=np.sqrt(a3**.62*l['dens']/max(a2,1e-9));uv.foreach_set('uv',(U_*k).ravel())
bpy.context.view_layer.objects.active=LOW[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,margin=.0016,scale=True);bpy.ops.object.mode_set(mode='OBJECT')
ic=bpy.data.images.new('c',TEX,TEX,alpha=False);inn=bpy.data.images.new('n',TEX,TEX,alpha=False);inn.colorspace_settings.name='Non-Color';ic.generated_color=(.3,.26,.2,1)
mh=bpy.data.materials.new('h');mh.use_nodes=True;nt=mh.node_tree;nt.nodes.clear();ou=nt.nodes.new('ShaderNodeOutputMaterial');em=nt.nodes.new('ShaderNodeEmission');at=nt.nodes.new('ShaderNodeVertexColor');at.layer_name='Col';ao=nt.nodes.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.22;ao.samples=8;mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.78
nt.links.new(at.outputs[0],mx.inputs[6]);nt.links.new(ao.outputs[0],mx.inputs[7]);nt.links.new(mx.outputs[2],em.inputs[0]);nt.links.new(em.outputs[0],ou.inputs[0])
ml=bpy.data.materials.new('l');ml.use_nodes=True;ti=ml.node_tree.nodes.new('ShaderNodeTexImage');ml.node_tree.nodes.active=ti
for o in HI_.values():o.data.materials.append(mh);o.hide_render=True
for l in LOW:l.data.materials.append(ml);l.hide_render=True
fst=True
for l in LOW:
    h=HI_[l.name];h.hide_render=l.hide_render=False;bpy.ops.object.select_all(action='DESELECT');h.select_set(True);l.select_set(True);bpy.context.view_layer.objects.active=l;ext=max(l.dimensions)
    S.render.bake.cage_extrusion=ext*.012+.012;S.render.bake.max_ray_distance=ext*.03+.03;S.render.bake.use_clear=fst;ti.image=ic;bpy.ops.object.bake(type='EMIT');S.cycles.samples=2;ti.image=inn;bpy.ops.object.bake(type='NORMAL');S.cycles.samples=12;fst=False;h.hide_render=l.hide_render=True
from PIL import Image
def save(im,f,q,srgb):
    a=np.empty(TEX*TEX*4,'f4');im.pixels.foreach_get(a);a=a.reshape(TEX,TEX,4)[::-1,:,:3]
    Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(f,quality=q,method=6);return a
C=save(ic,OUT+'/beachkit_color.webp',88,1);save(inn,OUT+'/beachkit_normal.webp',86,0);print('mean',C.mean((0,1)))
# ---- glb
NEAR={};B=b'';bv=[];ac=[];ms=[]
def add(x,t):
    global B
    while len(B)%4:B+=b'\0'
    bv.append(dict(buffer=0,byteOffset=len(B),byteLength=len(x),target=t));B+=x;return len(bv)-1
def put(nm,me):
    me.calc_loop_triangles();P=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',P);P=P.reshape(-1,3);P=np.c_[P[:,0],P[:,2],-P[:,1]].astype('f8');lv=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',lv);N=np.array([c.vector[:] for c in me.corner_normals]);N=np.c_[N[:,0],N[:,2],-N[:,1]];Ni=np.round(N*127).astype('i4');u=np.empty(len(me.loops)*2,'f4');me.uv_layers.active.data.foreach_get('uv',u);u=u.reshape(-1,2);UV=np.round(np.clip(np.c_[u[:,0],1-u[:,1]],0,1)*65535).astype('i4');tr=np.array([t.loops[:] for t in me.loop_triangles])
    q,inv=np.unique(np.c_[lv,UV,Ni],axis=0,return_inverse=True);inv=inv.ravel()[tr];v=q[:,0];lo,hi=P.min(0),P.max(0);sc=np.maximum(hi-lo,1e-6)/65535;k=len(v);z=np.zeros(k);i=len(ac)
    ac.extend([dict(bufferView=add(np.c_[np.round((P[v]-lo)/sc),z].astype('<u2').tobytes(),34962),componentType=5123,count=k,type='VEC4',min=[0]*4,max=[65535]*3+[0]),dict(bufferView=add(np.c_[q[:,3:6],z].astype('i1').tobytes(),34962),componentType=5120,count=k,type='VEC4'),dict(bufferView=add(q[:,1:3].astype('<u2').tobytes(),34962),componentType=5123,count=k,type='VEC2'),dict(bufferView=add(inv.astype('<u2').tobytes(),34963),componentType=5123,count=inv.size,type='SCALAR')])
    ms.append(dict(name=nm,primitives=[dict(attributes=dict(POSITION=i,NORMAL=i+1,TEXCOORD_0=i+2),indices=i+3,material=0,extras=dict(q=dict(POSITION=[float(x) for x in lo]+[float(x) for x in sc],NORMAL=[0,0,0]+[1/127]*3,TEXCOORD_0=[0,0]+[1/65535]*2)))]))
for l in LOW:l['o']=0;l.location=(0,0,0)
for l in LOW:
    put(l.name,l.data);NEAR[l.name]=l.data.copy();bpy.context.view_layer.objects.active=l;m=l.modifiers.new('d','DECIMATE');m.ratio=min(1,PIECES[l.name][5]/len(l.data.polygons));bpy.ops.object.modifier_apply(modifier='d');put(l.name+'_far',l.data)
J=dict(asset=dict(version='2.0',generator='beachkit.py'),scene=0,scenes=[dict(nodes=list(range(len(ms))))],nodes=[dict(name=m['name'],mesh=i) for i,m in enumerate(ms)],meshes=ms,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=0)],images=[dict(uri='beachkit_color.webp'),dict(uri='beachkit_normal.webp')],samplers=[{}],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],materials=[dict(name='beachkit',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.9),normalTexture=dict(index=1))])
while len(B)%4:B+=b'\0'
J['buffers'][0]['byteLength']=len(B);h=json.dumps(J,separators=(',',':')).encode();h+=b' '*(-len(h)%4);open(OUT+'/beachkit.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(h)+len(B))+struct.pack('<II',len(h),0x4E4F534A)+h+struct.pack('<II',len(B),0x004E4942)+B);print('glb',len(B))
# ---- a look at everything, lit from the side
if os.environ.get('SHEET'):
    for o in HI_.values():bpy.data.objects.remove(o)
    nt=ml.node_tree;bs=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0];ti.image=ic;ic.update();nt.links.new(ti.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.9;t2=nt.nodes.new('ShaderNodeTexImage');t2.image=inn;nm=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(t2.outputs[0],nm.inputs[1]);nt.links.new(nm.outputs[0],bs.inputs['Normal'])
    x=y=0;row=0
    for l in LOW:l.data=NEAR[l.name]
    for l in LOW:
        w=l.dimensions.x+.5;s=1. if l.dimensions.x>.9 else 2.4
        if x+w*s>12:x=0;y+=2.7
        l.hide_render=False;l.scale=(s,s,s);l.location=(x+w*s/2,y,0);x+=w*s
    gr=bpy.data.meshes.new('g');gr.from_pydata([(-5,-5,0),(20,-5,0),(20,30,0),(-5,30,0)],[],[(0,1,2,3)]);go=bpy.data.objects.new('g',gr);S.collection.objects.link(go);gm=bpy.data.materials.new('g');gm.use_nodes=True;gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.52,.42,.28,1);gr.materials.append(gm)
    su=bpy.data.lights.new('s','SUN');su.energy=3.2;su.angle=.03;so=bpy.data.objects.new('s',su);so.rotation_euler=(.9,.2,-.7);S.collection.objects.link(so);S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.66,.8,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.7
    cm=bpy.data.cameras.new('c');cm.type='ORTHO';cm.ortho_scale=14;co=bpy.data.objects.new('c',cm);co.location=(6,y/2-13,13);co.rotation_euler=(.86,0,0);S.collection.objects.link(co);S.camera=co;S.render.resolution_x=1500;S.render.resolution_y=1300;S.cycles.samples=24;S.render.filepath='/tmp/beach.png';S.view_settings.view_transform='Standard';bpy.ops.render.render(write_still=True)
