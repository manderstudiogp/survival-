"""Dec 26 h: the cave system under the giant. python3 cavegen.py <models dir> <layout.json>
One rock shape (distance field: tunnels, eight rooms, pillars, roots, ribs) turned into a light mesh in sections, with all light and shade painted into the vertex colours.
x, z are map places, y starts at 0 at the lake door. deep_nav = every half metre you can stand on. layout.json: what stands where."""
import sys,json,struct,numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter,map_coordinates,binary_erosion,label
from skimage.measure import marching_cubes
import fast_simplification as fs
rg=np.random.default_rng(8);g=.4
#      name       x    z    y   r   h   light colour
RM=[('mouth',131,-66,0,4.6,4.2,(1,.93,.8)),('echo',114,-60,-2,9,8.5,(1,.78,.5)),('crystal',95,-47,-5,10,7.5,(.62,.5,1)),('lake',58,-86,-11,15,9.5,(.4,.85,1)),
('garden',28,-98,-14,9.5,7,(.45,1,.8)),('heart',4,-108,-17,14,12.5,(1,.42,.28)),('burrow',-62,-96,-12,7.5,5.2,(1,.76,.42)),('root',-124,-52,-8,12,11,(1,.86,.6))]
C=np.array([[r[1],r[2]] for r in RM],float);RY=np.array([r[3] for r in RM],float);RR=np.array([r[4] for r in RM],float);RH=np.array([r[5] for r in RM],float)
WAY=[C[0]+[4.5,0],C[0],C[1],C[2],(80,-66),C[3],C[4],C[5],(-28,-112),C[6],(-98,-78),C[7],(-140,-36),(-146,-29)];IR=[1,2,3,5,6,7,9,11]
WAY=np.array(WAY,float);t=np.r_[0,np.cumsum(np.hypot(*np.diff(WAY,axis=0).T))];q=np.linspace(0,t[-1],1500)
px,pz=PchipInterpolator(t,WAY[:,0])(q),PchipInterpolator(t,WAY[:,1])(q)
w=np.zeros(1500)
for f,a in((.06,1.),(.13,.6)):w+=a*np.sin(q*f*2*np.pi/3+f*50)
far=np.min([np.hypot(px-c[0],pz-c[1])-r for c,r in zip(C,RR)],0);w*=np.clip(far/8,0,1)*1.8;nx,nz=np.gradient(pz),-np.gradient(px);nl=np.hypot(nx,nz);px+=nx/nl*w;pz+=nz/nl*w
L=np.r_[0,np.cumsum(np.hypot(np.diff(px),np.diff(pz)))]
ky,kl=[],[]
for i in range(8):
    n=np.where(np.hypot(px-C[i,0],pz-C[i,1])<RR[i]*.86)[0];kl+=[L[n[0]],L[n[-1]]];ky+=[RY[i]]*2
kl+=[L[-1]+.01];ky+=[-4.];fl=np.interp(L,kl,ky);fl=gaussian_filter(fl,6,mode='nearest')
print('length',round(L[-1]),'steepest',round(float(np.max(abs(np.gradient(fl,L)))),2))
x0,x1,z0,z1,y0,y1=-152,141,-126,-22,-22,12
X=np.arange(x0,x1,g);Z=np.arange(z0,z1,g);Y=np.arange(y0,y1,g);gx,gz=np.meshgrid(X,Z,indexing='ij')
from scipy.spatial import cKDTree
T=cKDTree(np.c_[px,pz]);dl,il=T.query(np.c_[gx.ravel(),gz.ravel()]);dl=dl.reshape(gx.shape);il=il.reshape(gx.shape)
wob=lambda i,a:1+.10*np.sin(3*a+C[i,0])+.06*np.sin(5*a+C[i,1])+.03*np.sin(9*a+i)
def noise(sh,s,seed):n=gaussian_filter(np.random.default_rng(seed).normal(size=sh).astype('f4'),s,mode='wrap');return n/n.std()
# floor
F=fl[il].astype('f4');rho=[]
for i in range(8):
    a=np.arctan2(gz-C[i,1],gx-C[i,0]);r=np.hypot(gx-C[i,0],gz-C[i,1])/(RR[i]*wob(i,a));rho.append(r);k=np.clip((1.12-r)/.25,0,1);k=k*k*(3-2*k);F=F*(1-k)+RY[i]*k
fb=noise(gx.shape,4.5,1)*.09+noise(gx.shape,1.8,2)*.035;F=F+fb
LK=3;kk=np.clip((.70-rho[LK])/.13,0,1);F-=(2.3*kk*kk*(3-2*kk)).astype('f4');WL=RY[LK]-.38      # the lake basin, with a ledge round it
HT=5;kk=np.clip((.30-rho[HT])/.10,0,1);F+=(.75*kk*kk*(3-2*kk)).astype('f4')                     # the heart stands on a low mound
smin=lambda a,b,k:(lambda h:b*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b-a)/k,0,1))
yy=Y[None,None,:].astype('f4');n1=noise((len(X),len(Z),len(Y)),5.5,3);n2=noise((len(X),len(Z),len(Y)),2.2,4)
Rt=1.95+.25*np.sin(L*.31)+.2*np.sin(L*.83+1);S=np.sqrt(dl[...,None]**2+((yy-F[...,None]-1.35)*.82)**2)-Rt[il][...,None]
for i in range(8):
    base=RY[i]-.2;e=(np.sqrt(rho[i][...,None]**2+((yy-base)/RH[i])**2)-1)*min(RR[i],RH[i])*.9;S=smin(S,e.astype('f4'),1.1)
S=S.astype('f4');S+=n1*.36+n2*.10+.10*np.sin(yy*2.3+n1*1.2)
S=-smin(-S,yy-F[...,None]+0,.25).astype('f4')*1.                                    # flat floor
FEAT=[]                                                                    # solids that are not plain rock: (kind, points, radii)
def tube(P,R,kind,k=.5):
    global S
    P=np.array(P,float);R=np.array(R,float);m=R.max()+2;lo=P.min(0)-m;hi=P.max(0)+m
    a=[max(0,int((lo[c]-o)/g)) for c,o in((0,x0),(2,z0),(1,y0))];b=[int((hi[c]-o)/g)+1 for c,o in((0,x0),(2,z0),(1,y0))];s=tuple(slice(p,q_) for p,q_ in zip(a,b))
    A,B,D=np.meshgrid(X[s[0]],Z[s[1]],Y[s[2]],indexing='ij');d=np.full(A.shape,99.,'f4')
    for i in range(len(P)-1):
        u=P[i+1]-P[i];v=np.clip(((A-P[i,0])*u[0]+(D-P[i,1])*u[1]+(B-P[i,2])*u[2])/max(u@u,1e-9),0,1);d=np.minimum(d,np.sqrt((A-P[i,0]-u[0]*v)**2+(D-P[i,1]-u[1]*v)**2+(B-P[i,2]-u[2]*v)**2)-(R[i]+(R[i+1]-R[i])*v))
    S[s]=-smin(-S[s],d.astype('f4'),k);FEAT.append((kind,P,R))
def spot(i,rr,th):return C[i,0]+np.cos(th)*RR[i]*wob(i,th)*rr,C[i,1]+np.sin(th)*RR[i]*wob(i,th)*rr
clear=lambda x,z:np.hypot(px-x,pz-z).min()
def ring(i,n,rr,mind,off=0):
    o=[]
    for k in range(n*3):
        th=off+k*2.399;r=rr[0]+(rr[1]-rr[0])*((k*.618)%1);x,z=spot(i,r,th)
        if clear(x,z)>mind and all(np.hypot(x-a,z-b)>1.9 for a,b in o):o.append((x,z))
        if len(o)==n:break
    return o
# pillars in the echo hall
for x,z in ring(1,5,(.45,.62),2.5,.6):tube([(x,-3,z),(x+.2,-.4,z),(x+.1,2.2,z),(x-.1,4.6,z),(x,8,z)],[1.5,.85,.62,.95,2.2],'pillar',.8)
# hanging and standing stones
for i,n in((1,16),(2,7),(3,20),(4,6),(5,10),(6,3),(7,4)):
    for k in range(n):
        th=rg.uniform(0,6.28);rr=np.sqrt(rg.uniform(.03,.72));x,z=spot(i,rr,th);top=RY[i]+RH[i]*np.sqrt(max(.05,1-rr*rr))+.4;ln=rg.uniform(.9,2.6)*(1.2 if i==3 else 1);tube([(x,top,z),(x+rg.uniform(-.1,.1),top-ln*.5,z),(x,top-ln,z)],[.5,.24,.04],'rock',.4)
        if rr>.6 and clear(x,z)>2.6 and i!=4:tube([(x,RY[i]-.3,z),(x,RY[i]+rg.uniform(.5,1.5),z)],[.45,.07],'rock',.35)
# the giant's ribs round the heart
for k in range(8):
    th=.35+k*2*np.pi/8;x,z=spot(5,.94,th)
    if clear(x,z)<3.2:continue
    P=[]
    for v in np.linspace(0,1,9):r=.95*np.cos(v*1.35)**.75;P.append((C[5,0]+np.cos(th+v*.16)*RR[5]*r,RY[5]-.6+(RH[5]-1.2)*np.sin(v*1.45),C[5,1]+np.sin(th+v*.16)*RR[5]*r))
    tube(P,np.linspace(.85,.5,9),'rib',.3)
# redwood roots in the root cathedral
for k,(x,z) in enumerate(ring(7,8,(.32,.78),2.3,.2)):
    top=RY[7]+RH[7]+1;P=[];ph=rg.uniform(0,6.28)
    for v in np.linspace(0,1,9):P.append((x+np.sin(v*5+ph)*.55*(1-v*.4)+(C[7,0]-x)*.35*(1-v)**2,top-(top-RY[7]+.5)*v,z+np.cos(v*4+ph)*.55*(1-v*.4)+(C[7,1]-z)*.35*(1-v)**2))
    tube(P,[1.1,.85,.66,.55,.5,.5,.58,.8,1.2],'root',.35)
    for j in range(2):
        a=rg.uniform(0,6.28);tube([P[5],(P[6][0]+np.cos(a)*.9,P[6][1]+.2,P[6][2]+np.sin(a)*.9),(x+np.cos(a)*2,RY[7]-.05,z+np.sin(a)*2)],[.32,.26,.2],'root',.3)
for a in range(26):   # small roots on the walls near the redwoods
    s=rg.integers(1230,1480);sd=rg.choice([-1,1]);th=np.arctan2(pz[s]-pz[s-5],px[s]-px[s-5])+np.pi/2;x,z=px[s]+np.cos(th)*1.7*sd,pz[s]+np.sin(th)*1.7*sd
    if min(np.hypot(x-C[7,0],z-C[7,1])/RR[7],9)<.9:continue
    tube([(x-np.cos(th)*sd*.9,fl[s]+3.3,z-np.sin(th)*sd*.9),(x,fl[s]+1.9,z),(x+.2,fl[s]-.1,z)],[.24,.19,.12],'root',.25)
print('field',S.shape,'air',round(float((S<0).sum()*g**3)),'m3')
S[[0,-1]]=3;S[:,[0,-1]]=3;S[:,:,[0,-1]]=3
lb,_=label(S<0);main=lb[int((C[1,0]-x0)/g),int((C[1,1]-z0)/g),int((RY[1]+1.5-y0)/g)];S[(lb!=main)&(S<0)]=.05
Vv,Ff,_,_=marching_cubes(S,0,spacing=(g,g,g));Vv=Vv[:,[0,2,1]]+[x0,y0,z0]      # x, y, z
Ff=Ff[:,::-1]
P,Fc=fs.simplify(Vv.astype('f4'),Ff.astype('i4'),target_reduction=1-min(1,52000/len(Ff)),agg=4);print('tris',len(Ff),'->',len(Fc))
sam=lambda p:map_coordinates(S,[(p[...,0]-x0)/g,(p[...,2]-z0)/g,(p[...,1]-y0)/g],order=1,mode='nearest')
A,B,D=P[Fc[:,0]],P[Fc[:,1]],P[Fc[:,2]];N=np.cross(B-A,D-A);l=np.linalg.norm(N,axis=1);ok=l>1e-8;Fc=Fc[ok];A,B,D,N=A[ok],B[ok],D[ok],N[ok]/l[ok][:,None];cen=(A+B+D)/3
if np.median(sam(cen+N*.5)-sam(cen-N*.5))>0:Fc=Fc[:,::-1];N=-N;A,D=D,A;print('flipped')
# ---- things that stand inside, and the lights ----
LAY=[];LI=[]                                                              # [kit, piece, x, z, turn, size, lift]; light: pos, colour, strength, reach
hexc=lambda h:np.array([(h>>16)&255,(h>>8)&255,h&255])/255
def light(x,y,z,c,s,r):LI.append((np.array([x,y,z],float),np.array(c,float),s,r))
def put(kit,k,x,z,a,s,dy=0,r=0):LAY.append([kit,k,round(float(x),2),round(float(z),2),round(float(a)%6.283,2),round(float(s),2),round(float(dy),2),round(float(r),2)])
CR={'purple':(.62,.35,1),'blue':(.3,.55,1),'geode':(.7,.45,1),'pale':(.7,.85,1),'violet':(.5,.4,1),'cubes':(.45,.6,1),'aqua':(.3,.95,1),'star':(.8,.55,1),'tall':(.6,.35,1)}
ks=list(CR)
for n,(x,z) in enumerate(ring(2,17,(.42,.9),2.0,1.1)):
    k=ks[n%9];s=rg.uniform(1.1,2.3)*(1.25 if k=='tall' else 1);put('crystalkit',k,x,z,rg.uniform(0,6.28),s,-.12,.55*s);light(x,RY[2]+1.2*s*.6+.4,z,CR[k],.8+.4*s,3.8)
for n,(x,z) in enumerate(ring(3,8,(.86,.97),1.3,.3)):k=['aqua','blue','pale'][n%3];s=rg.uniform(.7,1.2);put('crystalkit',k,x,z,rg.uniform(0,6.28),s,-.1,.5*s);light(x,RY[3]+1,z,CR[k],1.5,5)
for a in np.linspace(0,6.28,7)[:-1]:x,z=spot(3,.4,a);light(x,RY[3]+.1,z,(.12,.75,.85),1.7,8)
light(C[3,0],RY[3]+3.5,C[3,1],(.3,.65,.8),1.0,13)
for n,(x,z) in enumerate(ring(4,16,(.35,.93),2.1,.5)):
    if n<4:s=rg.uniform(1.5,2.2);put('fairykit','lamp',x,z,rg.uniform(0,6.28),s*1.5,-.06,.4*s);light(x,RY[4]+1.3*s,z,(.3,.75,1),1.8,5.5)
    elif n<9:s=rg.uniform(1.1,2.1);put('gardenkit','mushroom_log',x,z,rg.uniform(0,6.28),s*.7,-.08,.5*s);light(x,RY[4]+.8,z,(.35,1,.7),1.1,3.6)
    elif n<13:put('woodkit','fern',x,z,rg.uniform(0,6.28),rg.uniform(.8,1.3),-.06)
    else:s=rg.uniform(.8,1.1);put('fairykit','lamp',x,z,rg.uniform(0,6.28),s,-.05,.2);light(x,RY[4]+.8,z,(.4,.9,1),1.,3.5)
# the watcher camp in the garden, off the path
cx,cz=max(ring(4,14,(.45,.6),1.8,2),key=lambda p:clear(*p));CAMP=[round(float(cx),2),round(float(cz),2)];light(cx,RY[4]+.8,cz,(1,.6,.25),2.6,5)
LAY=[q_ for q_ in LAY if not(np.hypot(q_[2]-cx,q_[3]-cz)<2.6)]
light(C[5,0],RY[5]+3.4,C[5,1],(1,.34,.18),4.2,9);light(C[5,0],RY[5]+8,C[5,1],(1,.3,.16),1.2,8)
for n,(x,z) in enumerate(ring(5,7,(.8,.92),2.6,.9)):k=['geode','violet','purple'][n%3];s=rg.uniform(.7,1.3);put('crystalkit',k,x,z,rg.uniform(0,6.28),s,-.1,.5*s);light(x,RY[5]+.9,z,CR[k],.9,3)
FH=['root','stump','toadstool','root','stump']
for n,(x,z) in enumerate(ring(6,5,(.68,.8),2.2,.4)):
    a=np.arctan2(C[6,0]-x,C[6,1]-z);k=FH[n];put('fairykit',k,x,z,a,rg.uniform(.75,.95),-.08,.95);light(x+np.sin(a)*1.3,RY[6]+1.0,z+np.cos(a)*1.3,(1,.7,.32),1.7,4.2)
for n,(x,z) in enumerate(ring(6,3,(.3,.5),1.9,2.4)):
    put('fairykit',['table','pot','sign'][n],x,z,rg.uniform(0,6.28),.9,-.03,[.6,.45,.12][n])
light(C[6,0],RY[6]+3,C[6,1],(1,.75,.42),1.3,7)
# light falling through the redwood roots
SH=[]
for n,(x,z) in enumerate(ring(7,5,(.0,.5),0,.7)):SH.append([round(float(x),2),round(float(z),2)]);light(x,RY[7]+7.5,z,(1,.92,.68),2.6,6);light(x,RY[7]+.7,z,(1,.9,.6),1.3,3.4)
for n,(x,z) in enumerate(ring(7,16,(.4,.93),1.9,1.3)):
    k=['fern','fern','redwood_stump','fern','rhodo_white','fern'][n%6];s=rg.uniform(.8,1.3)*(.6 if k=='redwood_stump' else 1);put('woodkit',k,x,z,rg.uniform(0,6.28),s,-.06,.9*s if 'stump' in k else 0)
for n,(x,z) in enumerate(ring(1,4,(.8,.92),2.2,2.2)):put('crystalkit',['pale','cubes'][n%2],x,z,rg.uniform(0,6.28),rg.uniform(.5,.75),-.08,.35);light(x,RY[1]+.6,z,(.6,.75,1),.8,3)
light(px[0]+1,fl[0]+2.2,pz[0],(.95,1,1.05),4.2,6);light(px[-1],fl[-1]+2.3,pz[-1],(1,.96,.8),3.6,5)
light(C[1,0],RY[1]+5.5,C[1,1],(1,.8,.55),.8,9);light(C[2,0],RY[2]+5,C[2,1],(.55,.45,1),.8,9)
# lanterns along the way
LAN=[]
for s in np.arange(6,L[-1]-5,11.5):
    i=np.searchsorted(L,s)
    if min(np.hypot(px[i]-c[0],pz[i]-c[1])/r for c,r in zip(C,RR))<.8:continue
    sd=1 if len(LAN)%2 else -1;th=np.arctan2(pz[min(i+4,1499)]-pz[i-4],px[min(i+4,1499)]-px[i-4]);x,z=px[i]-np.sin(th)*1.25*sd,pz[i]+np.cos(th)*1.25*sd
    LAN.append([round(float(x),2),round(float(z),2),round(float(np.arctan2(px[i]-x,pz[i]-z)),2)]);light(px[i]*.35+x*.65,fl[i]+1.75,pz[i]*.35+z*.65,(1,.68,.34),2.1,3.4)
for s,rr in((1,.8),(1,.8),):pass
for th in(.4,2.6,4.6):x,z=spot(1,.74,th);LAN.append([round(float(x),2),round(float(z),2),round(float(np.arctan2(C[1,0]-x,C[1,1]-z)),2)]);light(x,RY[1]+1.9,z,(1,.7,.36),2.,4.4)
print('lights',len(LI),'things',len(LAY))
# ---- painting ----
def alb(p,n):
    y=p[:,1];h=np.sin(y*1.7+1.3*np.sin(p[:,0]*.13)+np.sin(p[:,2]*.17));c=np.array([.47,.43,.41])+h[:,None]*np.array([.05,.035,.02]);c=c*(1+.10*rg.normal(size=(len(p),1)).clip(-1.6,1.6))
    d=np.array([np.hypot(p[:,0]-C[i,0],p[:,2]-C[i,1])/RR[i] for i in range(8)]);wt=lambda i,k=1.25:np.clip((k-d[i])/.35,0,1)[:,None]
    for i,t_ in((1,(.56,.45,.35)),(2,(.43,.40,.55)),(3,(.36,.46,.52)),(4,(.40,.45,.40)),(5,(.56,.34,.31)),(6,(.56,.44,.31)),(7,(.50,.39,.29))):c=c*(1-wt(i)*.75)+np.array(t_)*wt(i)*.75*(1+.09*h[:,None])
    up=np.clip((n[:,1]-.6)/.3,0,1)[:,None];ii=T.query(p[:,[0,2]]);tr=np.clip((1.5-ii[0])/.7,0,1)[:,None];c=c*(1-up*.6)+np.array([.50,.42,.33])*up*.6;c=c*(1-up*tr*.5)+np.array([.62,.51,.37])*up*tr*.5
    moss=np.clip(up[:,0]*(1-tr[:,0]),0,1)[:,None]
    for i,m_,s_ in((4,(.27,.50,.27),.9),(7,(.38,.40,.20),.7),(0,(.36,.42,.24),.6)):c=c*(1-moss*wt(i)*s_)+np.array(m_)*moss*wt(i)*s_
    for kind,P_,R_ in FEAT:
        if kind not in('rib','root','pillar'):continue
        lo,hi=P_.min(0)-1.6,P_.max(0)+1.6;m=np.where(((p>lo)&(p<hi)).all(1))[0]
        if not len(m):continue
        b=np.full(len(m),9.);v=np.zeros(len(m))
        for i in range(len(P_)-1):
            u=P_[i+1]-P_[i];tt=np.clip(((p[m]-P_[i])@u)/max(u@u,1e-9),0,1);e=np.linalg.norm(p[m]-P_[i]-tt[:,None]*u,axis=1)-(R_[i]+(R_[i+1]-R_[i])*tt);v=np.where(e<b,i+tt,v);b=np.minimum(b,e)
        k=np.clip((.30-b)/.22,0,1)[:,None];tc={'rib':(.80,.70,.58),'root':(.50,.28,.18),'pillar':(.60,.50,.40)}[kind];c[m]=c[m]*(1-k)+np.array(tc)*k*(1+.10*np.sin(v*9)[:,None])
    return c.clip(.02,1)
def shade(p,n):
    o=p+n*.32;E=np.zeros((len(p),3));ao=np.zeros(len(p));hd=rg.normal(size=(14,3));hd/=np.linalg.norm(hd,axis=1)[:,None]
    for h in hd:
        d_=np.where((n@h)[:,None]<0,-h,h);
        for s_ in(.5,1.1,2.2):ao+=np.clip(-sam(o+d_*s_)/(s_*.55),0,1)
    ao/=42;E+=ao[:,None]*np.array([.075,.072,.10])+ao[:,None]**2*.02
    d=np.array([np.hypot(p[:,0]-C[i,0],p[:,2]-C[i,1])/RR[i] for i in range(8)])
    for i in range(1,8):E+=np.array(RM[i][6])*(.085*ao*np.clip(1.3-d[i],0,1))[:,None]
    for q_,c,s,r in LI:
        v=q_-o;dd=np.linalg.norm(v,axis=1);m=np.where(dd<r*4)[0]
        if not len(m):continue
        u=v[m]/dd[m][:,None];ndl=np.einsum('ij,ij->i',n[m],u)*.78+.22;k=ndl>0;m=m[k];u=u[k];ndl=ndl[k];vis=np.ones(len(m))
        for f in np.linspace(.08,.92,14):vis=np.minimum(vis,np.clip(.5-sam(o[m]+u*(dd[m]*f)[:,None])*3.,0,1))
        E[m]+=c*(s*ndl*(.12+.88*vis)/(1+(dd[m]/r)**2*3.2)*np.clip(2.2-dd[m]/r*.55,0,1))[:,None]
    return E
VN=np.zeros_like(P)
for i in range(3):np.add.at(VN,Fc[:,i],N)
VN/=np.linalg.norm(VN,axis=1)[:,None]+1e-9
Cf=alb(cen,N);Ef=shade(cen,N);Ev=shade(P.astype(float),VN);print('painted')
# shade differs across a face, colour is one per face: folded paper look
tone=lambda c:1-np.exp(-c*1.55)
sec=np.zeros(len(cen),int);sl=T.query(cen[:,[0,2]])[1];edges=[0]
for i in range(7):   # cut half way between rooms
    a=np.argmin(np.hypot(px-C[i,0],pz-C[i,1]));b=np.argmin(np.hypot(px-C[i+1,0],pz-C[i+1,1]));edges.append((a+b)//2)
sec=np.searchsorted(edges,sl,side='right')-1
K={}
for i in range(8):
    m=sec==i;f=Fc[m];pp=P[f].reshape(-1,3);e=(Ef[m][:,None]*.45+Ev[f]*.55).reshape(-1,3);c=np.repeat(Cf[m],3,0);K[f'deep_{i}']=(pp,np.repeat(N[m],3,0),tone(c*e*1.25)**1.75*.74);print(RM[i][0],m.sum(),end=' ')
# where you can stand
ng=.5;nxs=np.arange(x0+1,x1-1,ng);nzs=np.arange(z0+1,z1-1,ng);a,b=np.meshgrid(nxs,nzs,indexing='ij');Fi=map_coordinates(F,[(a-x0)/g,(b-z0)/g],order=1)
def s3(y):return map_coordinates(S,[(a-x0)/g,(b-z0)/g,(y-y0)/g],order=1)
top=Fi+1.2;lo=np.full(a.shape,-1);yf=top.copy();act=s3(top)<-.25
for k in range(60):
    st=act&(s3(yf)<0);yf=np.where(st,yf-.04,yf)
good=act&(s3(yf+.55)<-.28)&(s3(yf+1.25)<-.28)&(s3(yf+1.7)<-.02)&(yf>Fi-.8);ii=T.query(np.c_[a.ravel(),b.ravel()])
rl=np.hypot(a-C[3,0],b-C[3,1])/(RR[3]*wob(3,np.arctan2(b-C[3,1],a-C[3,0])));wet=(rl<1)&(yf<WL+.12);good&=~wet
gy,gx_=np.gradient(yf,ng);good&=np.hypot(gy,gx_)<1.35
good&=~(np.hypot(a-C[5,0],b-C[5,1])<2.7)
lb,_=label(good);good=lb==lb[int((px[200]-nxs[0])/ng),int((pz[200]-nzs[0])/ng)]
print('\nstand on',good.sum()/4,'m2; every room',[int(good[(np.hypot(a-c[0],b-c[1])<r)].sum()/4) for c,r in zip(C,RR)],'ends',[bool(good[int(round((px[i]-nxs[0])/ng)),int(round((pz[i]-nzs[0])/ng))]) for i in(10,1485)])
nv=np.c_[a[good],yf[good],b[good]]
K['deep_nav']=(nv,np.tile([0,1.,0],(len(nv),1)),np.ones((len(nv),3))*.5)
np.savez('/tmp/deep.npz',nv=nv,px=px,pz=pz,fl=fl)
bb=b'';bv=[];ac=[];me=[]
def ad(d,ty,ct,tg,mm=False):
    global bb
    bb+=b'\0'*(-len(bb)%4);bv.append(dict(buffer=0,byteOffset=len(bb),byteLength=d.nbytes,target=tg));e=dict(bufferView=len(bv)-1,componentType=ct,count=len(d),type=ty)
    if mm:e['min']=d.min(0).tolist();e['max']=d.max(0).tolist()
    ac.append(e);bb+=d.tobytes();return len(ac)-1
nodes=[]
for n,(p,nn,c) in K.items():
    ix=np.arange(len(p)-len(p)%3,dtype='<u4');at=dict(POSITION=ad(p.astype('<f4'),'VEC3',5126,34962,True),COLOR_0=ad(c.clip(0,1).astype('<f4'),'VEC3',5126,34962));me.append(dict(name=n,primitives=[dict(attributes=at,indices=ad(ix,'SCALAR',5125,34963),material=0)]));nodes.append(dict(mesh=len(me)-1,name=n))
j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=me,materials=[dict(name='deep',pbrMetallicRoughness=dict(metallicFactor=0))],accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(bb))])
h=json.dumps(j,separators=(',',':')).encode();h+=b' '*(-len(h)%4);bb+=b'\0'*(-len(bb)%4)
open(sys.argv[1]+'/deepkit.glb','wb').write(b'glTF'+struct.pack('<II',2,28+len(h)+len(bb))+struct.pack('<I',len(h))+b'JSON'+h+struct.pack('<I',len(bb))+b'BIN\0'+bb)
way=[[round(float(px[i]),1),round(float(pz[i]),1)] for i in range(0,1500,25)]+[[round(float(px[-1]),1),round(float(pz[-1]),1)]]
json.dump(dict(rooms=[[r[0],r[1],r[2],r[3],r[4],r[5]] for r in RM],wl=round(float(WL),2),way=way,things=LAY,lan=LAN,camp=CAMP,shaft=SH,ends=[[round(float(px[0]),1),round(float(pz[0]),1)],[round(float(px[-1]),1),round(float(pz[-1]),1)]]),open(sys.argv[2],'w'),separators=(',',':'))
