"""Dec 25: storykit.glb: the sleeping giant (face, knee, foot), the cave under him, the lighthouse and spaceship inside. Sculpted as distance fields. python3 -I storykit.py <out dir>
Vertex colours; colours with b>=.985 & r<.6 (or warm r>=.985,b<.4,g>.7) shine. *_in pieces carry their light baked in and extras.mask (walkable cells, 0.25 m)."""
import sys,json,numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
import fast_simplification as fs
src=open(__file__.replace('storykit','naturekit')).read().split("BARK,DARK,WOOD,MOSS=")[0];exec(src)   # V, hx, M, K, R
def ell(P,c,r):r=np.asarray(r,float);return (np.linalg.norm((P-V(*c))/r,axis=-1)-1)*r.min()
def cap(P,a,b,ra,rb=None):
    a,b=V(*a),V(*b);rb=ra if rb is None else rb;d=b-a;t=np.clip(((P-a)@d)/(d@d),0,1);return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def box(P,c,h,r=.05):q=np.abs(P-V(*c))-V(*h)+r;return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def su(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def ss(a,b,k):return -su(-a,b,k)
def grid(lo,hi,s):
    ax=[np.arange(l,h+s,s) for l,h in zip(lo,hi)];return np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(np.float32),lo,s
def noise(shape,sg,seed):n=gaussian_filter(np.random.default_rng(seed).normal(size=shape),sg);return n/n.std()
def solid(name,F,lo,s,tris,col,scale=1,moss=.55,inv=False,colf=None):
    v,f,_,_=marching_cubes(F.astype(np.float32),0,spacing=(s,)*3);v=v+np.array(lo);v,f=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=tris,agg=4);gr=np.gradient(gaussian_filter(F,1.0),s)
    c=v[f].mean(1);at=lambda A:map_coordinates(A,((c-np.array(lo))/s).T,order=1,mode='nearest');N=np.stack([at(g) for g in gr],-1);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);l=np.linalg.norm(g,axis=1);ok=l>1e-10;g=g/np.maximum(l,1e-10)[:,None];fl=(g*N).sum(1)<0;f=f.copy();f[fl]=f[fl][:,::-1];g[fl]*=-1
    cav=at(gaussian_filter(F,2.2)-F)/s;ao=np.clip(1+.55*cav,.45,1.15)      # hollows darker, ridges lighter
    if inv:f=f[:,::-1];g=-g;ao=np.clip(1-.4*cav,.5,1.15)
    m=M(name);r=R.uniform(.9,1.08,len(f));C=np.asarray(col)[None]*(ao*r)[:,None]
    if moss is not None:k=np.clip((g[:,1]-moss+.25*R.uniform(-1,1,len(f)))*3,0,1)[:,None]*.85;C=C*(1-k)+hx(0x74863e)*(ao*r)[:,None]*k
    if colf is not None:C=colf(c,g,C)
    m.P=list((v[f[ok]]*scale).reshape(-1,3));m.N=list(np.repeat(g[ok],3,0));m.C=list(np.repeat(np.clip(C[ok],0,1),3,0));print(name,ok.sum(),flush=True);return m
ST=hx(0x9a958a)
# ---- the face, looking along +z
s=.027;P,lo,s=grid((-1.15,-1.15,-1.15),(1.15,1.35,1.2),s)
F=su(ell(P,(0,.18,-.15),(.8,1.0,.86)),ell(P,(0,-.55,.05),(.6,.5,.6)),.25);F=su(F,cap(P,(-.46,.30,.5),(.46,.30,.5),.12),.16);F=su(F,cap(P,(0,.24,.62),(0,-.08,.83),.07,.1),.1);F=su(F,ell(P,(0,-.13,.84),(.15,.11,.13)),.06)
for q in(-1,1):
    F=su(F,ell(P,(q*.12,-.15,.74),(.09,.08,.1)),.04);F=su(F,ell(P,(q*.4,-.14,.42),(.26,.22,.24)),.14);F=ss(F,ell(P,(q*.31,.1,.78),(.21,.12,.17)),.08);F=su(F,ell(P,(q*.31,.09,.575),(.185,.115,.135)),.03)
    for a,b in(((.15,.07),(.25,.015)),((.25,.015),(.38,.015)),((.38,.015),(.48,.075))):F=ss(F,cap(P,(q*a[0],a[1],.71-abs(a[0]-.31)*.35),(q*b[0],b[1],.71-abs(b[0]-.31)*.35),.017),.012)
    F=su(F,ell(P,(q*.8,.02,-.12),(.09,.26,.16)),.05);F=ss(F,ell(P,(q*.88,.02,-.06),(.05,.15,.08)),.03);F=su(F,cap(P,(q*.13,.36,.66),(q*.52,.33,.5),.055,.04),.05)
F=su(F,cap(P,(-.2,-.40,.62),(0,-.425,.68),.045),.03);F=su(F,cap(P,(.2,-.40,.62),(0,-.425,.68),.045),.03);F=su(F,cap(P,(-.15,-.49,.61),(.15,-.49,.61),.055),.04)
for a,b in(((-.27,-.40,.6),(-.12,-.455,.70)),((-.12,-.455,.70),(.12,-.455,.70)),((.12,-.455,.70),(.27,-.40,.6))):F=ss(F,cap(P,a,b,.016),.012)
F=su(F,ell(P,(0,-.76,.46),(.22,.16,.18)),.08)
for i in range(9):a=-1.2+i*.3;F=su(F,cap(P,(np.sin(a)*.62,.72,.25+.32*np.cos(a)),(np.sin(a)*.85,.35-.3*abs(a),-.25+.1*np.cos(a)),.1,.13),.05)   # hair in thick locks
F+=noise(F.shape,3,1)*.006+noise(F.shape,8,2)*.009;q_=noise(F.shape,6,3);F+=np.where(np.abs(q_)<.035,.012,0)
solid('giant_face',F,lo,s,9000,ST,7.5,.62)
# ---- foot, toes up (heel and leg under the sea), knee arch
P,lo,s=grid((-.9,-1.2,-1.0),(.9,1.9,1.1),.034);F=su(ell(P,(0,-.7,-.1),(.45,.48,.5)),cap(P,(0,-.5,0),(0,.6,.08),.36,.44),.3);F=su(F,ell(P,(-.18,.55,.12),(.42,.42,.33)),.2);F=su(F,cap(P,(0,-.7,-.3),(0,-.9,-1.4),.36,.42),.3)
for i,(x,y,r) in enumerate(((-.42,1.22,.2),(-.08,1.28,.13),(.14,1.2,.12),(.33,1.08,.11),(.5,.92,.1))):F=su(F,cap(P,(x*.9,.7,.12),(x,y,.2),r*.95,r),.07);F=ss(F,ell(P,(x,y+r*.55,.2-r*1.02),(r*.62,r*.5,r*.18)),.02)
F+=noise(F.shape,3,4)*.007+noise(F.shape,8,5)*.012;q_=noise(F.shape,6,6);F+=np.where(np.abs(q_)<.035,.014,0);solid('giant_foot',F,lo,s,4200,ST,5.2,.7)
P,lo,s=grid((-2.6,-.5,-1),(2.4,2.5,1),.045);F=su(cap(P,(-2.0,-.6,0),(-.05,1.55,0),.62,.44),cap(P,(0,1.55,0),(1.5,-.6,.05),.42,.34),.18);F=su(F,ell(P,(.05,1.72,0),(.42,.34,.4)),.14);F=su(F,ell(P,(1.0,.45,-.12),(.35,.6,.33)),.25)
F+=noise(F.shape,3,7)*.008+noise(F.shape,8,8)*.014;q_=noise(F.shape,6,9);F+=np.where(np.abs(q_)<.03,.016,0);solid('giant_knee',F,lo,s,3600,ST,4.6,.6)
# ---- the cave: a crooked tunnel into a great hall
def lit(LS,amb):
    def f(c,g,C):
        L=np.tile(np.asarray(amb,float),(len(c),1))
        for p,col,r in LS:d=V(*p)-c;q=np.linalg.norm(d,axis=1);w=np.maximum(.25,(d/np.maximum(q,.01)[:,None]*g).sum(1)*.75+.25)/(1+(q/r)**2);L+=w[:,None]*np.asarray(col)
        return C*L
    return f
P,lo,s=grid((-9.5,-1.2,-9.5),(9.5,9.4,17.5),.17);n1=noise(P.shape[:3],5,11);n2=noise(P.shape[:3],2,12)
A=su(ell(P,(0,1.6,0),(7.4,6.2,7.4)),ell(P,(-3.6,1,3),(4,3.4,4)),1.2);T_=[(0,1.1,6),(1.6,1.1,9),(.6,1.1,12),(0,1.1,15.6)]
for a,b in zip(T_,T_[1:]):A=su(A,cap(P,a,b,1.45),.8)
A+=n1*.28+n2*.07;A=np.maximum(A,-(P[...,1]+.02*n2)-0.0)
CR=[(-5.4,.2,2.8,(.25,.75,.95)),(5.6,.3,2.2,(.35,.6,1.0)),(-4.2,.2,-4.4,(.6,.45,1.0)),(4.6,.2,-4.0,(.3,.9,.85)),(1.9,.2,10.6,(.3,.75,1.0)),(-6.2,3.4,-.4,(.4,.6,1.0)),(6.0,3.2,-1.2,(.35,.85,.95))]
LS=[((x,y+1.0,z),np.array(c)*1.05,2.4) for x,y,z,c in CR]+[((0,3,-2.2),(1.0,.62,.28),3.2),((0,1.6,2.6),(1.0,.68,.34),2.6),((0,1.6,15.4),(.9,.95,.85),1.8)]
m=solid('cave_in',A,lo,s,9000,hx(0xb4aa9c),1,None,True,lit(LS,(.16,.18,.24)))
hold=dict(R=None)
def mask(A,lo,s,y,dmin):   # 0.25 m cells you can stand in
    j=int((y-lo[1])/s);S=A[:,j,:];nx=int((S.shape[0]*s)/.25);nz=int((S.shape[1]*s)/.25);X,Z=np.meshgrid(np.arange(nx)*.25/s,np.arange(nz)*.25/s,indexing='ij');D=map_coordinates(S,[X,Z],order=1);b=(D<-dmin).astype(int);return dict(x0=float(lo[0]),z0=float(lo[2]),nx=nx,nz=nz,d=''.join('%x'%(b.ravel()[i:i+4]@[1,2,4,8][:len(b.ravel()[i:i+4])]) for i in range(0,b.size,4)))
MK={'cave_in':mask(A,lo,s,1.0,.35)}
def shard(m,p,h,w,c,tilt,a):
    p=V(*p);t=V(np.sin(tilt)*np.cos(a),np.cos(tilt),np.sin(tilt)*np.sin(a));u=np.cross(t,V(.3,.1,1));u/=np.linalg.norm(u);v=np.cross(t,u);n=5;B=[p+(np.cos(k*1.2566)*u+np.sin(k*1.2566)*v)*w for k in range(n)];Q=[q+t*h*.72 for q in B];T=p+t*h
    for k in range(n):cc=np.asarray(c)*R.uniform(.75,1.05);m.quad(B[k],B[(k+1)%n],Q[(k+1)%n],Q[k],cc,p+t*h*.4);m.tri(Q[k],Q[(k+1)%n],T,np.minimum(cc*1.25,1),p)
m=M('cave_crystals')
for x,y,z,c in CR:
    g=np.array([min(.58,c[0]),c[1],1.0])
    for i in range(7):shard(m,(x+R.uniform(-.5,.5),y-.25,z+R.uniform(-.5,.5)),R.uniform(.5,1.7),R.uniform(.09,.2),g,R.uniform(.05,.6),R.uniform(0,6.28))
# little hearth of the Watchers: cushions, bowl, hanging lights, painted wall strip
m=M('cave_home');m.tube([V(0,.0,2.6),V(0,.22,2.6)],[.55,.6],hx(0x6f6a62),9,cap=hx(0x3a302b));
for q in range(6):a=q*1.05;m.blob(V(np.cos(a)*.3,.24,2.6+np.sin(a)*.3),.09,hx(0xd8552a),5,rows=2)
for q in range(5):a=.5+q*1.25;x,z=np.cos(a)*1.7,2.6+np.sin(a)*1.5;m.blob(V(x,.12,z),V(.36,.13,.36),hx([0xb2553a,0xd9a441,0x5f8a7a,0x8a6aa8,0xc97a4a][q]),9,rows=4,jit=.05,tw=0)
m.tube([V(1.0,.0,3.9),V(1.0,.35,3.9)],[.34,.4],hx(0x9a7a55),8,cap=hx(0x7d5a3a));[m.blob(V(1.0+R.uniform(-.2,.2),.42,3.9+R.uniform(-.2,.2)),.06,hx(0xb3202c),5,rows=2) for _ in range(9)]
for q in range(9):
    a=q*.7;x,z=np.cos(a)*3.6,np.sin(a)*3.4;y=4.4+.5*np.sin(q*2);m.tube([V(x,y,z),V(x,y+2.6,z)],[.012,.012],hx(0x5a4a3a),3,jit=0);m.blob(V(x,y-.16,z),V(.13,.18,.13),V(1,.80,.36),6,rows=4,jit=.04,tw=0)
# ---- lighthouse inside: r 3.05, spiral stair r 1.75..2.95, 3 turns to 9.6 m
WA,WO,WD=hx(0xe6dcc8),hx(0xa87b52),hx(0x7a5638);LL=[((0,1.6,0),(1,.75,.45),2.6),((0,5,0),(.95,.8,.6),2.8),((0,8.6,0),(1,.8,.5),3.4),((0,11.4,0),(1,.85,.55),2.6)]
def bake(m,LS,amb,skip=0):
    P_=np.array(m.P).reshape(-1,3,3);N_=np.array(m.N)[::3];C_=np.array(m.C)[::3];sh=((C_[:,2]>=.985)&(C_[:,0]<.6))|((C_[:,0]>=.985)&(C_[:,2]<.4)&(C_[:,1]>.7));L=lit(LS,amb)(P_.mean(1),N_,C_);L[sh]=C_[sh];m.C=list(np.repeat(np.clip(L,0,1),3,0))
m=M('lh_in');n=20;H=[0,2.4,4.8,7.2,9.6,12.6]
for i in range(5):
    for k in range(n):
        a,b=k/n*6.2832,(k+1)/n*6.2832;r0,r1=3.05,3.05;q=[V(np.cos(t)*3.05,y,np.sin(t)*3.05) for t,y in((a,H[i]),(b,H[i]),(b,H[i+1]),(a,H[i+1]))]
        if i<4 and k in(3,13) :   # deep little windows, bright sky
            c=sum(q)/4;w=[c+(x-c)*V(.62,.5,.62) for x in q];o=[x*V(1.12,1,1.12) for x in w];[m.quad(q[j],q[(j+1)%4],w[(j+1)%4],w[j],WA*R.uniform(.92,1.04),c*V(3,1,3)) for j in range(4)];[m.quad(w[j],w[(j+1)%4],o[(j+1)%4],o[j],WA*.8,V(*(c*V(3,1,3)))) for j in range(4)];m.quad(*o,V(.55,.86,1.0),c*V(3,1,3))
        elif i==4:   # lamp room: glass
            m.quad(q[0],q[1],q[1]*V(1,0,1)+V(0,10.3,0),q[0]*V(1,0,1)+V(0,10.3,0),WA*.8,V(q[0][0]*3,10,q[0][2]*3));g0=[q[0]*V(1,0,1)+V(0,10.3,0),q[1]*V(1,0,1)+V(0,10.3,0),q[2],q[3]];m.quad(*g0,V(.42,.72,1.0)*V(1,1,1),V(q[0][0]*3,11,q[0][2]*3));m.tube([g0[0]*V(.985,1,.985),g0[3]*V(.985,1,.985)],[.05,.05],WD,4,jit=0)
        else:m.quad(*q,(WA if (k+i)%7 else WA*.9)*R.uniform(.94,1.03),V(q[0][0]*3,q[0][1],q[0][2]*3))
for k in range(n):a,b=k/n*6.2832,(k+1)/n*6.2832;m.tri(V(0,0,0),V(np.cos(a)*3.05,0,np.sin(a)*3.05),V(np.cos(b)*3.05,0,np.sin(b)*3.05),WO*(1 if k%2 else .9),V(0,-3,0));m.tri(V(0,13.9,0),V(np.cos(a)*3.05,12.6,np.sin(a)*3.05),V(np.cos(b)*3.05,12.6,np.sin(b)*3.05),hx(0x9c3a2c),V(0,20,0))
NS=54
for k in range(NS):
    a=k/18*6.2832;y=(k+1)*9.6/NS;b=a+.3491*1.04;q=[V(np.cos(t)*r,y,np.sin(t)*r) for r,t in((1.72,a),(2.98,a),(2.98,b),(1.72,b))];lo_=[x-V(0,.09,0) for x in q];m.quad(*q,WO*R.uniform(.88,1.06),V(0,y-3,0));m.quad(*lo_,WD,V(0,y+3,0));m.quad(q[0],q[1],lo_[1],lo_[0],WO*.8,(q[2]+q[3])/2);m.quad(q[0],q[3],lo_[3],lo_[0],WO*.75,(q[1]+q[2])/2)
    if k%2==0:p=V(np.cos(a+.17)*1.72,y,np.sin(a+.17)*1.72);m.tube([p,p+V(0,.85,0)],[.022,.022],hx(0x3c3f45),4,jit=0)
m.tube([V(np.cos(k/18*6.2832+.17)*1.72,(k+1)*9.6/NS+.86,np.sin(k/18*6.2832+.17)*1.72) for k in range(0,NS,2)],[.035]*27,WD,5,jit=.02)
for k in range(n):   # lamp room floor with the stair hole
    a,b=k/n*6.2832,(k+1)/n*6.2832
    r0=1.7 if .74<k/n<1.0 else 0
    m.quad(V(np.cos(a)*r0,0,np.sin(a)*r0),V(np.cos(a)*(3.05 if not r0 else 1.7),0,np.sin(a)*(3.05 if not r0 else 1.7)),V(np.cos(b)*(3.05 if not r0 else 1.7),0,np.sin(b)*(3.05 if not r0 else 1.7)),V(np.cos(b)*r0+1e-3,0,np.sin(b)*r0),WO,V(0,-3,0)) if not r0 else m.tri(V(0,0,0),V(np.cos(a)*1.7,0,np.sin(a)*1.7),V(np.cos(b)*1.7,0,np.sin(b)*1.7),WO*.95,V(0,-3,0))
    if True:
        i0=len(m.P)-(3 if r0 else 3)
fl=[i for i,p in enumerate(m.P)]
P_=np.array(m.P);
# lift the lamp room floor (the last n fans) to 9.6
cnt=0
for k in range(n):pass
m.P=[p for p in m.P]
hold['lh']=m
T=np.array(m.P).reshape(-1,3,3);C_=np.array(m.C)[::3];isf=(np.abs(T[:,:,1]).max(1)<1e-6);ix=np.nonzero(isf)[0];up=ix[n:];T[up,:,1]=9.6;m.P=list(T.reshape(-1,3))
m.tube([V(0,9.6,0),V(0,10.4,0)],[.5,.36],hx(0x51565e),8,jit=0);m.blob(V(0,11.0,0),V(.48,.62,.48),V(1,.86,.39),10,rows=6,jit=.02,tw=0);m.tube([V(0,11.6,0),V(0,12.0,0)],[.4,.15],hx(0x8a6a3a),8,jit=0)
m.box(V(-.7,.42,-.3),V(.5,.05,.32),WO,.4);[m.box(V(-.7+x,.2,-.3+z),V(.04,.2,.04),WD,.4) for x in(-.35,.35) for z in(-.2,.2)];m.box(V(-.75,.5,-.3),V(.2,.03,.15),hx(0x8c2f2a),.6);m.tube([V(-.4,.47,-.2),V(-.4,.62,-.2)],[.05,.04],V(1,.84,.38),6,jit=0)
m.box(V(.5,.24,.9),V(.42,.24,.75),hx(0x5a7a8a),.9);m.box(V(.5,.5,.9),V(.44,.06,.78),WA*.95,.9);m.box(V(-2.0,.9,1.3),V(.28,.9,.5),WD,-.6);[m.box(V(-2.0,.45+i*.42,1.3),V(.24,.11,.42),hx([0x9c3a2c,0x4c6a86,0xc99a4a,0x5f7a4a][i]),-.6) for i in range(4)]
bake(m,LL,(.42,.44,.48));MK['lh_in']=None
# ---- spaceship inside: a round cabin with consoles, a window on the stars and a picture of the sleeping giant
m=M('ship_in');n=16;HU,HD=hx(0x8fa3a0),hx(0x4d5c60);CY=V(.38,.95,1.0);prof=[(3.6,0),(3.9,.9),(3.7,2.0),(2.7,2.9),(1.2,3.3),(0,3.4)]
for i in range(5):
    for k in range(n):
        a,b=(k+.5)/n*6.2832,(k+1.5)/n*6.2832;(r0,y0),(r1,y1)=prof[i],prof[i+1];q=[V(np.cos(a)*r0,y0,np.sin(a)*r0),V(np.cos(b)*r0,y0,np.sin(b)*r0),V(np.cos(b)*r1,y1,np.sin(b)*r1),V(np.cos(a)*r1,y1,np.sin(a)*r1)];o=V(0,1.5,0)+(sum(q)/4-V(0,1.5,0))*4
        if i in(1,2) and k in(10,11,12):m.quad(*q,V(.10,.16,.34)*(1.2 if i==1 else 1),o);[m.blob(q[0]*(.98)*u*v+q[1]*.98*(1-u)*v+q[3]*.98*u*(1-v)+q[2]*.98*(1-u)*(1-v),R.uniform(.012,.03),V(.58,.9,1.0),4,rows=2,jit=0) for u,v in R.uniform(.05,.95,(7,2))]
        else:m.quad(*q,(HU if (k+i)%3 else HU*.86)*R.uniform(.95,1.04),o)
        if i==1:m.tube([q[3]*V(.985,1,.985),q[2]*V(.985,1,.985)],[.03,.03],CY,4,jit=0)
        if i<4 and k%4==1:m.tube([q[0]*V(.97,1,.97),q[3]*V(.97,1,.97)],[.09,.08],HD,5,jit=0)
for k in range(n):a,b=(k+.5)/n*6.2832,(k+1.5)/n*6.2832;m.tri(V(0,0,0),V(np.cos(a)*3.6,0,np.sin(a)*3.6),V(np.cos(b)*3.6,0,np.sin(b)*3.6),HD*(1.15 if k%2 else 1),V(0,-3,0))
for k in range(5):
    a=-2.35+k*.39;c=V(np.cos(a)*2.95,.45,np.sin(a)*2.95);m.box(c,V(.34,.45,.5),HD,-a);m.box(c+V(-np.cos(a)*.1,.5,-np.sin(a)*.1),V(.3,.05,.46),HU*.8,-a)
    for j in range(5):m.blob(c+V(R.uniform(-.25,.25)-np.cos(a)*.1,.57,R.uniform(-.25,.25)-np.sin(a)*.1),.035,CY if j%2 else V(1,.8,.3),5,rows=2,jit=0)
for sd in(-1,1):m.box(V(sd*.75,.45,-1.55),V(.32,.1,.32),hx(0x7a4a3a),0);m.box(V(sd*.75,.95,-1.25),V(.32,.42,.07),hx(0x7a4a3a),0,0);m.tube([V(sd*.75,0,-1.5),V(sd*.75,.38,-1.5)],[.12,.1],HD,6,jit=0)
m.tube([V(0,0,.7),V(0,.55,.7)],[.75,.62],HD,10,cap=HU*.7,jit=0);[m.tube([V(np.cos(k*.785)*.62,.58,.7+np.sin(k*.785)*.62),V(np.cos((k+1)*.785)*.62,.58,.7+np.sin((k+1)*.785)*.62)],[.025,.025],CY,4,jit=0) for k in range(8)]
bake(m,[((0,1.3,.7),(.4,.95,1.0),2.2),((0,2.6,0),(.8,.9,.95),2.6),((0,1.4,-2.4),(.5,.8,1),1.8),((0,1.5,3),(1,.8,.55),1.6)],(.3,.34,.38))
m=M('holo')   # the giant asleep under the land, drawn in light: head, chest, arm with the open hand, knee, foot
for c,r in(((-.42,.1,0),(.1,.09,.09)),((-.2,.1,0),(.16,.09,.13)),((.02,.08,0),(.13,.07,.11)),((.2,.2,.05),(.12,.06,.05)),((.33,.12,.05),(.05,.11,.05)),((.2,.08,-.06),(.2,.05,.05)),((.45,.13,-.06),(.04,.08,.04)),((-.2,.08,.24),(.17,.04,.04)),((-.02,.1,.3),(.05,.03,.05))):m.blob(V(*c),V(*r),V(.36,.92,1.0),7,rows=4,jit=.05,tw=0)
for k in range(16):a,b=k*.3927,(k+1)*.3927;m.quad(V(np.cos(a)*.56,0,np.sin(a)*.56),V(np.cos(b)*.56,0,np.sin(b)*.56),V(np.cos(b)*.53,0,np.sin(b)*.53),V(np.cos(a)*.53,0,np.sin(a)*.53),V(.4,.95,1),V(0,-3,0))
bb=b'';bv=[];ac=[];me=[];nd=[]
def add(a,ct,ty,**k):
    global bb
    bv.append(dict(buffer=0,byteOffset=len(bb),byteLength=a.nbytes,target=34963 if ty=='SCALAR' else 34962));bb+=a.tobytes()+b'\0'*(-a.nbytes%4);ac.append(dict(bufferView=len(bv)-1,componentType=ct,count=len(a),type=ty,**k));return len(ac)-1
for n,m in K.items():
    P=np.array(m.P,'<f4');me.append(dict(name=n,primitives=[dict(attributes=dict(POSITION=add(P,5126,'VEC3',min=P.min(0).tolist(),max=P.max(0).tolist()),NORMAL=add(np.array(m.N,'<f4'),5126,'VEC3'),COLOR_0=add(np.array(m.C,'<f4'),5126,'VEC3')),indices=add(np.arange(len(P),dtype='<u4'),5125,'SCALAR'),material=0)]));print(n,len(P)//3,P.min(0).round(2),P.max(0).round(2))
open(sys.argv[2],'w').write(json.dumps(MK['cave_in']))
j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(me))))],nodes=[dict(name=m['name'],mesh=i) for i,m in enumerate(me)],meshes=me,materials=[dict(name='vc',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=1),doubleSided=True)],accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(bb))])
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4);open(sys.argv[1]+'/storykit.glb','wb').write(b'glTF'+(2).to_bytes(4,'little')+(28+len(js)+len(bb)).to_bytes(4,'little')+len(js).to_bytes(4,'little')+b'JSON'+js+len(bb).to_bytes(4,'little')+b'BIN\0'+bb);print(len(bb)//1024,'KB')
