"""Dec 27 m: second build of the caves (cavegen.py was the first). Same rooms, way and things; new: fine rock, cracks to the sky, a stream, falls, ground cover.
python3 cavegen2.py <models dir> <layout.json>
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
exec(open(__file__.replace('cavegen2.py','cave_stream.py')).read())                                # the stream bed and pools (F goes down there)
LK=3;kk=np.clip((.70-rho[LK])/.13,0,1);F-=(2.3*kk*kk*(3-2*kk)).astype('f4');WL=RY[LK]-.38      # the lake basin, with a ledge round it
HT=5;kk=np.clip((.30-rho[HT])/.10,0,1);F+=(.75*kk*kk*(3-2*kk)).astype('f4')                     # the heart stands on a low mound
smin=lambda a,b,k:(lambda h:b*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b-a)/k,0,1))
yy=Y[None,None,:].astype('f4');n1=noise((len(X),len(Z),len(Y)),5.5,3);n2=noise((len(X),len(Z),len(Y)),2.2,4)
Rt=1.95+.25*np.sin(L*.31)+.2*np.sin(L*.83+1);S=np.sqrt(dl[...,None]**2+((yy-F[...,None]-1.35)*.82)**2)-Rt[il][...,None]
for i in range(8):
    base=RY[i]-.2;e=(np.sqrt(rho[i][...,None]**2+((yy-base)/RH[i])**2)-1)*min(RR[i],RH[i])*.9;S=smin(S,e.astype('f4'),1.1)
S=np.where(True,S,S)
S=smin(S,(np.sqrt(dST[...,None]**2+((yy-F[...,None]-1.0)*.8)**2)-1.35).astype('f4'),.7)            # the tunnel is wider where the stream runs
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
        th=rg.uniform(0,6.28);rr=np.sqrt(rg.uniform(.03,.72));x,z=spot(i,rr,th);top=RY[i]+RH[i]*np.sqrt(max(.05,1-rr*rr))+.4;ln=rg.uniform(.9,2.6)*(1.2 if i==3 else 1);tube([(x,top,z),(x+rg.uniform(-.1,.1),top-ln*.5,z),(x,top-ln,z)],[.62,.27,.05],'rock',.5)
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
# ---- cracks to the sky: (room, share of the radius, angle, length, width, turn, lean x, lean z) ----
CK=[(0,.25,2.6,3.2,.45,.4,.25,.1),(1,.35,4.2,5.5,.50,1.1,.22,-.12),(1,.62,1.2,3.2,.36,2.6,-.2,-.2),(2,.25,5.2,4.4,.40,.2,-.18,.2),(3,.40,1.1,6.5,.55,.8,.2,.18),(3,.55,3.9,3.4,.40,2.0,-.25,.1),(4,.30,.6,3.0,.38,1.7,.15,-.2),
(5,.62,5.0,4.2,.42,.5,-.3,.15),(6,.25,2.0,2.2,.32,1.2,.2,.1),(7,.10,1.0,5.0,.70,.4,.12,.2),(7,.50,3.0,4.2,.50,2.2,-.2,-.1),(7,.55,5.3,3.6,.50,1.0,.1,.25)]
CR_=[]
Sf=lambda p:map_coordinates(S,[(p[...,0]-x0)/g,(p[...,2]-z0)/g,(p[...,1]-y0)/g],order=1,mode='nearest')
def addck(x,z,ry,ln_,w_,tu,lx,lz,room):
    y=ry+1.5
    while y<y1-1 and Sf(np.array([[x,y,z]]))[0]<0:y+=.1
    ct=y;tp=min(ct+2.6,y1-.8);u=(gx-x)*np.cos(tu)+(gz-z)*np.sin(tu);v=-(gx-x)*np.sin(tu)+(gz-z)*np.cos(tu)
    m=np.where((abs(u)<ln_/2+1.6)&(abs(v)<w_/2+3.4));a0_,a1_,b0_,b1_=m[0].min(),m[0].max()+1,m[1].min(),m[1].max()+1
    U,V=u[a0_:a1_,b0_:b1_,None],v[a0_:a1_,b0_:b1_,None];yy_=Y[None,None,:]
    # the slit leans with the light; its edges are ragged and it opens a little downwards
    sx_,sz_=lx*np.cos(tu)+lz*np.sin(tu),-lx*np.sin(tu)+lz*np.cos(tu);U=U-sx_*(tp-yy_);V=V-sz_*(tp-yy_)
    n_=n2[a0_:a1_,b0_:b1_];d=np.maximum(abs(U)-ln_/2+.18*n_,(abs(V)+.05*n_)-w_/2*(1-.55*np.clip(abs(U)/(ln_/2),0,1)**2)-.10*np.clip(tp-yy_,0,3)/3);d=np.maximum(d,yy_-tp);d=np.maximum(d,(ry+3.0)-yy_)
    S[a0_:a1_,b0_:b1_]=smin(S[a0_:a1_,b0_:b1_],d.astype('f4'),.25);CR_.append(dict(x=x,z=z,ct=ct,tp=tp,l=ln_,w=w_,t=tu,lx=lx,lz=lz,r=room,fy=ry))
for i,rr,th,ln_,w_,tu,lx,lz in CK:x,z=spot(i,rr,th);addck(x,z,RY[i],ln_,w_,tu,lx,lz,i)
# and a few along the tunnels
for s_ in(.215,.335,.60,.70,.79):
    i=int(s_*1500);addck(px[i],pz[i],fl[i],2.4,.32,float(np.arctan2(pz[i+5]-pz[i-5],px[i+5]-px[i-5])),.1*(1 if i%2 else -1),.14,8+int(np.argmin(np.hypot(C[:,0]-px[i],C[:,1]-pz[i]))))
S[[0,-1]]=3;S[:,[0,-1]]=3;S[:,:,[0,-1]]=3
# ---- the fine rock ----
g2=.2;NV=[gaussian_filter(np.random.default_rng(50+i).normal(size=(64,64,64)).astype('f4'),1.3,mode='wrap') for i in range(3)];NV=[n/n.std() for n in NV]
def nz(n,p,sc):return map_coordinates(NV[n],[(p[...,k]/sc)%64 for k in range(3)],order=1,mode='grid-wrap')
def fine(p,s):
    """s: the coarse field at p. Ledges, folds and cracks in the walls; the floor stays as flat as your feet need it"""
    fx_,fz_=(p[...,0]-x0)/g,(p[...,2]-z0)/g;fh=map_coordinates(F,[fx_,fz_],order=1,mode='nearest');up=p[...,1]-fh;w=np.clip((up-.12)/.7,0,1)
    a=nz(0,p,.62);b=nz(1,p,.26);h=p[...,1]*1.15+a*.55+.12*p[...,0]*.3;st=np.abs((h%1)-.5)*2;st=st*st*(3-2*st)
    rg_=1-np.abs(nz(2,p,.42));w2=np.clip((s+1)/.4,0,1)
    return s+w*(.20*(st-.5)+.17*a+.085*b+.10*rg_-.05)+(1-w)*.022*b
xs2=np.arange(x0,x1-1e-6,g2);zs2=np.arange(z0,z1-1e-6,g2);ys2=np.arange(y0,y1-1e-6,g2);VS=[];FS=[];off_=0
SW=100
for i in range(0,len(xs2)-1,SW):
    xa=xs2[i:i+SW+1];zz=np.stack(np.meshgrid(xa,ys2*0+0,indexing='ij'),-1)[:0]
    c0,c1=max(0,int((xa[0]-x0)/g)-1),int((xa[-1]-x0)/g)+3;act=np.where((S[c0:c1]<.6).any((0,2)))[0]
    if not len(act):continue
    za=zs2[max(0,int((z0+act[0]*g-z0)/g2)-3):int(act[-1]*g/g2)+6]
    A_,B_,D_=np.meshgrid(xa,za,ys2,indexing='ij');p=np.stack([A_,D_,B_],-1).astype('f4');s_=Sf(p).astype('f4');m=np.abs(s_)<1.1;s_[m]=fine(p[m],s_[m])
    if i==0:s_[0]=3
    if s_.min()>=0:continue
    v_,f_,_,_=marching_cubes(s_,0,spacing=(g2,g2,g2));VS.append(np.c_[v_[:,0]+xa[0],v_[:,2]+ys2[0],v_[:,1]+za[0]]);FS.append(f_[:,::-1]+off_);off_+=len(v_)
Vv=np.concatenate(VS);Ff=np.concatenate(FS);kk_,ix_,iv_=np.unique(np.round(Vv*500).astype(np.int64),axis=0,return_index=True,return_inverse=True);Vv=Vv[ix_];Ff=iv_.ravel()[Ff];Ff=Ff[(Ff[:,0]!=Ff[:,1])&(Ff[:,1]!=Ff[:,2])&(Ff[:,0]!=Ff[:,2])]
# loose crumbs away
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
G_=sp.coo_matrix((np.ones(len(Ff)*2),(np.r_[Ff[:,0],Ff[:,1]],np.r_[Ff[:,1],Ff[:,2]])),shape=(len(Vv),)*2);nc_,cl=connected_components(G_,False);big=np.bincount(cl)>1500;Ff=Ff[big[cl[Ff[:,0]]]]
TRI=int(__import__('os').environ.get('TRI','200000'))
P,Fc=fs.simplify(Vv.astype('f4'),Ff.astype('i4'),target_reduction=1-min(1,TRI/len(Ff)),agg=8);print('tris',len(Ff),'->',len(Fc),flush=True)
G_=sp.coo_matrix((np.ones(len(Fc)*2),(np.r_[Fc[:,0],Fc[:,1]],np.r_[Fc[:,1],Fc[:,2]])),shape=(len(P),)*2);_,cl=connected_components(G_,False);cn_=np.bincount(cl[Fc[:,0]],minlength=cl.max()+1);print('pieces',np.sort(cn_)[::-1][:6]);Fc=Fc[cn_[cl[Fc[:,0]]]>400]
e_=np.stack([np.linalg.norm(P[Fc[:,i]]-P[Fc[:,(i+1)%3]],axis=1) for i in range(3)]);print('longest edges',np.sort(e_.max(0))[::-1][:6].round(1))
sam=Sf
A,B,D=P[Fc[:,0]],P[Fc[:,1]],P[Fc[:,2]];N=np.cross(B-A,D-A);l=np.linalg.norm(N,axis=1);ok=l>1e-9;Fc=Fc[ok];A,B,D,N=A[ok],B[ok],D[ok],N[ok]/l[ok][:,None];l=l[ok];cen=(A+B+D)/3
if np.median(sam(cen+N*.5)-sam(cen-N*.5))>0:Fc=Fc[:,::-1];N=-N;print('flipped')
VN=np.zeros_like(P)
for i in range(3):np.add.at(VN,Fc[:,i],N*l[:,None])
VN/=np.linalg.norm(VN,axis=1)[:,None]+1e-9
np.savez('/tmp/geo.npz',P=P,Fc=Fc)
def light_(*a):pass
# ---- things that stand inside, and the lights ----
LAY=[];LI=[]                                                              # [kit, piece, x, z, turn, size, lift]; light: pos, colour, strength, reach
hexc=lambda h:np.array([(h>>16)&255,(h>>8)&255,h&255])/255
def light(x,y,z,c,s,r):LI.append((np.array([x,y,z],float),np.array(c,float),s,r))
def put(kit,k,x,z,a,s,dy=0,r=0):LAY.append([kit,k,round(float(x),2),round(float(z),2),round(float(a)%6.283,2),round(float(s),2),round(float(dy),2),round(float(r),2)])
CR={'purple':(.62,.35,1),'blue':(.3,.55,1),'geode':(.7,.45,1),'pale':(.7,.85,1),'violet':(.5,.4,1),'cubes':(.45,.6,1),'aqua':(.3,.95,1),'star':(.8,.55,1),'tall':(.6,.35,1)}
ks=list(CR)
for n,(x,z) in enumerate(ring(2,17,(.42,.9),2.0,1.1)):
    k=ks[n%9];s=rg.uniform(1.1,2.3)*(1.25 if k=='tall' else 1);put('crystalkit',k,x,z,rg.uniform(0,6.28),s,-.12,.55*s);light(x,RY[2]+1.2*s*.6+.4,z,CR[k],.45+.28*s,3.6)
for n,(x,z) in enumerate(ring(3,8,(.86,.97),1.3,.3)):k=['aqua','blue','pale'][n%3];s=rg.uniform(.7,1.2);put('crystalkit',k,x,z,rg.uniform(0,6.28),s,-.1,.5*s);light(x,RY[3]+1,z,CR[k],1.5,5)
for a in np.linspace(0,6.28,7)[:-1]:x,z=spot(3,.4,a);light(x,RY[3]+.1,z,(.12,.70,.85),.8,6)
light(C[3,0],RY[3]+3.5,C[3,1],(.35,.6,.8),.5,13)
for n,(x,z) in enumerate(ring(4,16,(.35,.93),2.1,.5)):
    if n<4:s=rg.uniform(1.5,2.2);put('fairykit','lamp',x,z,rg.uniform(0,6.28),s*1.5,-.06,.4*s);light(x,RY[4]+1.3*s,z,(.3,.75,1),1.8,5.5)
    elif n<9:s=rg.uniform(1.1,2.1);put('gardenkit','mushroom_log',x,z,rg.uniform(0,6.28),s*.7,-.08,.5*s);light(x,RY[4]+.8,z,(.35,1,.7),1.1,3.6)
    elif n<13:put('woodkit','fern',x,z,rg.uniform(0,6.28),rg.uniform(.8,1.3),-.06)
    else:s=rg.uniform(.8,1.1);put('fairykit','lamp',x,z,rg.uniform(0,6.28),s,-.05,.2);light(x,RY[4]+.8,z,(.4,.9,1),1.,3.5)
# the watcher camp in the garden, off the path
cx,cz=max(ring(4,14,(.45,.6),1.8,2),key=lambda p:clear(*p));CAMP=[round(float(cx),2),round(float(cz),2)];light(cx,RY[4]+.8,cz,(1,.6,.25),2.6,5)
LAY=[q_ for q_ in LAY if not(np.hypot(q_[2]-cx,q_[3]-cz)<2.6)]
light(C[5,0],RY[5]+3.4,C[5,1],(1,.46,.26),3.4,8);light(C[5,0],RY[5]+8,C[5,1],(1,.5,.34),.8,8)
for n,(x,z) in enumerate(ring(5,7,(.8,.92),2.6,.9)):k=['geode','violet','purple'][n%3];s=rg.uniform(.7,1.3);put('crystalkit',k,x,z,rg.uniform(0,6.28),s,-.1,.5*s);light(x,RY[5]+.9,z,CR[k],.9,3)
FH=['root','stump','toadstool','root','stump']
for n,(x,z) in enumerate(ring(6,5,(.68,.8),2.2,.4)):
    a=np.arctan2(C[6,0]-x,C[6,1]-z);k=FH[n];put('fairykit',k,x,z,a,rg.uniform(.75,.95),-.08,.95);light(x+np.sin(a)*1.3,RY[6]+1.0,z+np.cos(a)*1.3,(1,.7,.32),1.7,4.2)
for n,(x,z) in enumerate(ring(6,3,(.3,.5),1.9,2.4)):
    put('fairykit',['table','pot','sign'][n],x,z,rg.uniform(0,6.28),.9,-.03,[.6,.45,.12][n])
light(C[6,0],RY[6]+3,C[6,1],(1,.75,.42),1.3,7)
# light falling through the redwood roots
SH=[]
for n,(x,z) in enumerate(ring(7,5,(.0,.5),0,.7)):light(x,RY[7]+6.5,z,(1,.86,.6),.5,5)
for n,(x,z) in enumerate(ring(7,16,(.4,.93),1.9,1.3)):
    k=['fern','fern','redwood_stump','fern','rhodo_white','fern'][n%6];s=rg.uniform(.8,1.3)*(.6 if k=='redwood_stump' else 1);put('woodkit',k,x,z,rg.uniform(0,6.28),s,-.06,.9*s if 'stump' in k else 0)
for n,(x,z) in enumerate(ring(1,4,(.8,.92),2.2,2.2)):put('crystalkit',['pale','cubes'][n%2],x,z,rg.uniform(0,6.28),rg.uniform(.5,.75),-.08,.35);light(x,RY[1]+.6,z,(.6,.75,1),.8,3)
light(C[1,0],RY[1]+5.5,C[1,1],(1,.8,.55),.8,9);light(C[2,0],RY[2]+5,C[2,1],(.55,.45,1),.45,9)
# lanterns along the way
LAN=[]
for s in np.arange(6,L[-1]-5,11.5):
    i=np.searchsorted(L,s)
    if min(np.hypot(px[i]-c[0],pz[i]-c[1])/r for c,r in zip(C,RR))<.8:continue
    sd=1 if len(LAN)%2 else -1;th=np.arctan2(pz[min(i+4,1499)]-pz[i-4],px[min(i+4,1499)]-px[i-4]);sd=-1 if np.hypot(ST[:,0]-px[i],ST[:,1]-pz[i]).min()<3 else sd;x,z=px[i]-np.sin(th)*1.25*sd,pz[i]+np.cos(th)*1.25*sd
    LAN.append([round(float(x),2),round(float(z),2),round(float(np.arctan2(px[i]-x,pz[i]-z)),2)]);light(px[i]*.35+x*.65,fl[i]+1.75,pz[i]*.35+z*.65,(1,.68,.34),2.5,3.9)
for s,rr in((1,.8),(1,.8),):pass
for th in(.4,2.6,4.6):x,z=spot(1,.74,th);LAN.append([round(float(x),2),round(float(z),2),round(float(np.arctan2(C[1,0]-x,C[1,1]-z)),2)]);light(x,RY[1]+1.9,z,(1,.7,.36),2.,4.4)
# ---- small things: on faces of the finished rock. [type, place, normal, size, turn, tint, colour of its own light] ----
rs=np.random.default_rng(77);cN=N;area=l/2 if True else l
dt=T.query(cen[:,[0,2]])[0];ds_=cKDTree(ST).query(cen[:,[0,2]])[0];rd=np.array([np.hypot(cen[:,0]-C[i,0],cen[:,2]-C[i,1])/RR[i] for i in range(8)]);up=cN[:,1]
sl=T.query(cen[:,[0,2]])[1];edges=[0]
for i in range(7):
    a=np.argmin(np.hypot(px-C[i,0],pz-C[i,1]));b=np.argmin(np.hypot(px-C[i+1,0],pz-C[i+1,1]));edges.append((a+b)//2)
sec=np.searchsorted(edges,sl,side='right')-1
fh=map_coordinates(F,[(cen[:,0]-x0)/g,(cen[:,2]-z0)/g],order=1);hi=cen[:,1]-fh                 # height over the floor
gr=(up>.72)&(hi<.6)                                                                          # ground
wt_=np.zeros(len(cen),bool);inlake=(np.hypot(cen[:,0]-C[3,0],cen[:,2]-C[3,1])<RR[3]*1.1)&(cen[:,1]<WL-.05);wt_|=inlake
def und(x,z,m=0):
    r=cKDTree(ST).query(np.c_[x,z]);u=r[0]<WD[r[1]]*.9+m
    for p_ in POOL:u|=np.hypot(x-p_[0],z-p_[1])<p_[2]*.95+m
    return u
wt_|=und(cen[:,0],cen[:,2])&(hi<.4)
pat=nz(0,cen,1.4)*.6+nz(1,cen,.7)*.4                                                         # where things grow thick
IT=[]
taken=np.array([[q_[2],q_[3],max(q_[7],.3)] for q_ in LAY]);tT=cKDTree(taken[:,:2]);door=np.array([[px[0],pz[0]],[px[-1],pz[-1]]])
lamps=np.array([[q_[0],q_[1]] for q_ in LAN])
def scat(ty,n,mask,dens,size,lean=1.,tint=None,gap=0,sink=.02,col=None):
    w=np.where(mask,area*np.clip(dens,0,None),0);s_=w.sum()
    if s_<=0:print('no room for',ty);return
    k=rs.choice(len(w),int(n),p=w/s_);r=rs.random((len(k),2));q1=np.sqrt(r[:,:1]);p=A[k]*(1-q1)+B[k]*q1*(1-r[:,1:])+D[k]*q1*r[:,1:]
    d_,j_=tT.query(p[:,[0,2]]);keep=(d_>taken[j_,2]*.8)|(cen[k,1]>fh[k]+1.2)
    if gap:
        g_={};kp=[]
        for a,b in enumerate(p):
            c_=tuple((b//gap).astype(int));kp.append(c_ not in g_);g_[c_]=1
        keep&=np.array(kp)
    p,k=p[keep],k[keep];n_=N[k]*lean+np.array([0,1.,0])*(1-lean);n_/=np.linalg.norm(n_,axis=1)[:,None]+1e-9
    sz=size[0]+(size[1]-size[0])*rs.random(len(k))**size[2];t_=ty[rs.integers(0,len(ty),len(k))] if isinstance(ty,np.ndarray) else np.full(len(k),ty)
    tn=rs.random(len(k)) if tint is None else tint(p)
    for a in range(len(k)):IT.append((t_[a],p[a]-n_[a]*sink*sz[a],n_[a],sz[a],rs.random()*6.283,tn[a]))
CT=np.array([[.50,.27,1.],[.28,.42,1.],[.20,.85,1.],[.95,.35,.9],[1.,.62,.25],[1.,.36,.28]])          # tints 0..5 of the crystals: violet, blue, aqua, rose, amber, ember
tl=lambda c_:(lambda p:np.full(len(p),c_/8.+.03)+rs.random(len(p))*.06)
def mixt(*cs):
    cs=np.array(cs);return lambda p:(cs[np.clip(((nz(2,p,2.2)*.5+.5+rs.normal(size=len(p))*.10)*len(cs)).astype(int),0,len(cs)-1)])/8.+.03+rs.random(len(p))*.06
side=np.clip((dt-1.35)/.8,0,1);dry=~wt_;SHARD=np.array([6,7,8,9,8,7,9]);CLUS=np.array([10,11,12])
R_in=lambda i,k=1.12:rd[i]<k
bl=np.clip(pat*1.1+.15,0,3)**1.5
# the crystal gallery: a flower field of crystals, thick by the walls, up the walls and a few on the roof
c2=R_in(2,1.15)
scat(SHARD,1500,c2&gr&dry&(dt>1.25),side*(bl+.05),(.10,.55,2.2),.6,mixt(1,0,0,3,2));scat(CLUS,150,c2&gr&dry&(dt>1.7),side*(bl+.1),(.35,1.15,1.8),.5,mixt(1,0,3,2),gap=.6)
scat(SHARD,650,c2&(up<.6)&(up>-.5)&(hi>.2),bl+.05,(.12,.8,2.0),1.,mixt(0,1,0,3));scat(CLUS,60,c2&(up<.4)&(up>-.6)&(hi>.5),bl+.1,(.4,1.4,1.5),1.,mixt(0,1,2),gap=.8);scat(SHARD,220,c2&(up<-.55),bl,(.15,.9,2.),1.,mixt(0,1))
# crystals elsewhere: veins in the rock, thinner the further from the gallery
c3=R_in(3,1.2);scat(SHARD,520,c3&(hi>-.6)&(dt>1.2)&~((up>.7)&inlake),bl*(1+(cen[:,1]<WL+1.2)*2),(.12,.7,2.),1.,mixt(2,1,2));scat(CLUS,46,c3&(dt>1.6)&(up>-.3)&~inlake,bl+.05,(.35,1.0,1.6),.9,mixt(2,1),gap=1.)
scat(SHARD,170,inlake&(up>.4),bl+.1,(.12,.5,2.),.8,tl(2));scat(CLUS,16,inlake&(up>.4),bl+.1,(.4,.9,1.5),.8,tl(2),gap=1.2)
c5=R_in(5,1.1);scat(SHARD,520,c5&(dt>1.4)&(rd[5]>.45)&(hi<4),bl*np.clip(rd[5]-.3,0,1),(.12,.7,2.),1.,mixt(5,3,5));scat(CLUS,30,c5&(dt>1.8)&(rd[5]>.6)&(hi<2),bl+.05,(.4,1.0,1.5),.9,mixt(5,3),gap=1.)
c1=R_in(1,1.1);scat(SHARD,230,c1&(dt>1.5)&(rd[1]>.55),bl**2,(.10,.5,2.),1.,mixt(1,4));scat(CLUS,10,c1&(dt>2)&(rd[1]>.7)&(hi<2),bl+.02,(.4,.8,1.5),.9,mixt(1,4),gap=1.)
tun=(rd.min(0)>1.08);veins=np.clip(nz(1,cen,1.1)-.55,0,3)
scat(SHARD,1700,tun&(up<.75)&(hi>.15),veins,(.08,.45,2.),1.,mixt(0,1,2,4));scat(CLUS,60,tun&(up<.6)&(hi>.3)&(hi<2.6),veins,(.25,.6,1.5),1.,mixt(0,1,2),gap=1.)
scat(SHARD,260,(R_in(4,1.1)|R_in(7,1.1))&(up<.6)&(hi>.3),veins+.02,(.10,.5,2.),1.,mixt(2,4))
# stones and gravel, everywhere, more by the walls and in the stream
edge=np.clip((dt-.9)/1.2,0.12,1)
scat(np.array([0,1,2]),5200,gr&(up>.6),edge*(1+2.5*np.clip(1.3-ds_,0,1))*(1+np.clip(pat,0,2)),(.05,.20,1.8),.7);scat(np.array([3,4,5]),620,gr&(dt>1.45),side*(.3+np.clip(pat,0,2)),(.18,.75,2.2),.5,gap=.5,sink=.18)
scat(np.array([3,4,5]),110,gr&(dt>1.9)&(rd[6]>1.1),side,(.7,1.3,2.),.4,gap=1.6,sink=.22)
brim=np.clip(1-np.abs(ds_-.86)/.24,0,1)
scat(np.array([3,4,5,3,1]),620,(up>.35)&(hi<.6)&(brim>0),brim,(.16,.46,1.6),.5,gap=.22,sink=.22)
# standing and hanging stone
hang=(up<-.6)&(hi>2.3);scat(np.array([19,20,20]),1500,hang&(rd[4]>1.1),.25+np.clip(pat,0,3)**1.5,(.25,1.25,2.),0.,sink=-.02);scat(18,230,gr&dry&(dt>1.8)&(rd[4]>1.05)&(rd[2]>1.05)&(rd[6]>1.1),side*(.1+np.clip(pat,0,3)),(.3,1.2,1.8),0.,gap=.7,sink=.1)
# the garden: mushrooms from thumb size to knee high, moss and ferns; some along the damp stream too
c4=R_in(4,1.15);damp=np.clip(1.6-ds_,0,1);cr=np.min([np.hypot(cen[:,0]-(c_['x']+c_['lx']*(c_['tp']-c_['fy'])),cen[:,2]-(c_['z']+c_['lz']*(c_['tp']-c_['fy']))) for c_ in CR_],0);sunny=np.clip(1.5-cr/2.6,0,1)
scat(13,430,c4&gr&dry&(dt>1.2),side*(bl+.08),(.5,1.5,1.6),.5,sink=.03);scat(14,260,c4&gr&dry&(dt>1.5),side*(bl+.05),(.45,1.6,1.8),.3,gap=.35);scat(15,170,c4&(up<.45)&(up>-.3)&(hi>.3)&(hi<3.6),bl+.05,(.5,1.4,1.5),1.)
wood=(R_in(7,1.1)|R_in(0,1.3));scat(13,240,gr&dry&(dt>1.2)&~c4,side*(damp*2+wood*.8+.03)*(bl+.05),(.4,1.1,1.6),.5);scat(14,70,gr&dry&(dt>1.4)&~c4,side*(damp+wood*.6)*(bl+.03),(.4,.9,1.6),.4)
green=np.clip(c4*1.+R_in(7,1.15)*1.+R_in(0,1.4)*1.2+damp*1.1+sunny*1.8,0,3)
scat(16,3000,gr&dry&(dt>1.0)&(rd[2]>.9),green*side*(.25+np.clip(pat+.5,0,2)),(.5,1.35,1.3),.6);scat(17,330,gr&dry&(dt>1.4)&(rd[2]>1),green*side*(.1+bl),(.45,1.25,1.4),.5,gap=.4)
scat(21,70,(R_in(7,1.1)|(sl>1330))&gr&(dt>1.2),side+.05,(.5,1.2,1.5),.8,gap=.7);scat(22,420,gr&dry&((sunny>.2)|(np.hypot(cen[:,0]-door[0,0],cen[:,2]-door[0,1])<8)|(np.hypot(cen[:,0]-door[1,0],cen[:,2]-door[1,1])<9)),.4+sunny,(.7,1.3,1.),.8,sink=0)
print('small things',len(IT),np.bincount([i[0] for i in IT]))
# light from what grows: one lamp per handful
cellL={}
for ty,p,n_,s_,r_,t_ in IT:
    if 6<=ty<=12:c_=CT[min(5,int(t_*8))];w=s_**1.6*(3.2 if ty>=10 else 1);R_=1.7
    elif ty in(13,14,15):c_=np.array([.25,.95,.85]) if t_<.72 else np.array([1.,.62,.3]);w=.20*s_*(1.6 if ty==14 else 1)
    else:continue
    k=tuple((p//1.6).astype(int));e=cellL.setdefault(k,[0,np.zeros(3),np.zeros(3)]);e[0]+=w;e[1]+=w*(p+n_*(.35+.3*s_));e[2]+=w*c_
for w,p,c_ in cellL.values():
    if w>.05:LI.append((p/w,c_/w,min(1.15,.50*w**.6),1.25+min(1.2,w*.35)))
print('lamps',len(LI))
# ---- light ----
def gray(c,k):c=np.array(c,float);return c*(1-k)+c.mean()*k
LL=[(p,gray(c,.18),s,r) for p,c,s,r in LI]
HB=[(np.array([C[5,0],RY[5]+3.4,C[5,1]]))]
hd=rg.normal(size=(18,3));hd/=np.linalg.norm(hd,axis=1)[:,None]
def dayat(p,n=None):
    """how much of the sky comes in here: straight down the cracks, a soft edge that widens, and what bounces off the floor"""
    d=np.zeros(len(p));bn=np.zeros(len(p))
    for c in CR_:
        h=np.clip(c['tp']-p[:,1],0,40);x=p[:,0]-c['x']-c['lx']*h;z=p[:,2]-c['z']-c['lz']*h;near=np.where((abs(x)<c['l'])&(abs(z)<c['l'])&(p[:,1]<c['tp'])&(p[:,1]>c['fy']-3))[0]
        ct_,st_=np.cos(c['t']),np.sin(c['t'])
        if len(near):
            u=x[near]*ct_+z[near]*st_;v=-x[near]*st_+z[near]*ct_;hh=h[near];so=.10+.055*hh;a_=np.clip((c['l']/2-abs(u))/so+.5,0,1)*np.clip((c['w']/2*(1-.4*(2*u/c['l'])**2)-abs(v))/so+.5,0,1)
            dv=np.array([-c['lx'],1,-c['lz']]);dv/=np.linalg.norm(dv);nd=1. if n is None else np.clip(n[near]@dv,0,1)*.85+.15
            vis=np.ones(len(near));q=p[near]
            for f in np.linspace(.35,1,9):
                yy2=f*np.maximum(hh-1.2,0);vis=np.minimum(vis,np.clip(.45-sam(np.c_[q[:,0]-c['lx']*yy2,q[:,1]+yy2,q[:,2]-c['lz']*yy2])*3,0,1))
            d[near]+=a_*nd*vis*1.35
        for f_ in(-.3,.3):
            fx=np.array([c['x']-c['lx']*0+c['lx']*(c['tp']-c['fy'])+ct_*c['l']*f_,c['fy']+.8,c['z']+c['lz']*(c['tp']-c['fy'])+st_*c['l']*f_]);v=fx-p;dd=np.linalg.norm(v,axis=1);m=np.where(dd<14)[0]
            if len(m):
                nd=.6 if n is None else np.einsum('ij,ij->i',n[m],v[m]/dd[m][:,None])*.7+.3
                ev=np.ones(len(m))
                for f in(.25,.5,.75):ev=np.minimum(ev,np.clip(.5-sam(p[m]+v[m]*f)*2.5,0,1))
                d[m]+=np.clip(nd,0,1)*(.2+.8*ev)*.30*c['l']/4/(1+(dd[m]/2.6)**2)
    # the two ends, open to the day
    for e_,(i,o) in enumerate(((0,1.2),(1499,1.2))):
        q=np.array([px[i],fl[i]+1.6,pz[i]]);w_=np.array([px[i]-px[40 if e_==0 else 1459],0,pz[i]-pz[40 if e_==0 else 1459]]);q=q+w_/np.linalg.norm(w_)*o;v=q-p;dd=np.linalg.norm(v,axis=1);m=np.where(dd<22)[0];ev=np.ones(len(m));nd=.6 if n is None else np.clip(np.einsum('ij,ij->i',n[m],v[m]/dd[m][:,None])*.7+.3,0,1)
        for f in np.linspace(.15,.8,7):ev=np.minimum(ev,np.clip(.5-sam(p[m]+v[m]*f)*2.5,0,1))
        d[m]+=nd*(.12+.88*ev)*1.5/(1+(dd[m]/3.4)**2)
    return d
def shade2(p,n,flat=False):
    o=p+(n*.22 if n is not None else 0);E=np.zeros((len(p),3));ao=np.zeros(len(p))
    for h in hd:
        d_=h if n is None else np.where((n@h)[:,None]<0,-h,h)
        for s_ in(.35,.9,2.0):ao+=np.clip(-sam(o+d_*s_)/(s_*.55),0,1)
    ao/=54;E+=ao[:,None]*np.array([.26,.25,.29])
    d=np.array([np.hypot(p[:,0]-C[i,0],p[:,2]-C[i,1])/RR[i] for i in range(8)])
    for i in range(0,8):E+=gray(RM[i][6],.62 if i==5 else .34)*(.26*ao*np.clip(1.35-d[i],0,1))[:,None]            # the room's own air: no wall is black any more
    tr=cKDTree(p)
    for q_,c,s,r in LL:
        m=np.array(tr.query_ball_point(q_,min(r*3.4,17)),int)
        if not len(m):continue
        v=q_-o[m];dd=np.linalg.norm(v,axis=1)+1e-6;u=v/dd[:,None];ndl=np.full(len(m),.62) if n is None else np.einsum('ij,ij->i',n[m],u)*.70+.30;k=ndl>0;m=m[k];u=u[k];ndl=ndl[k];dd=dd[k];vis=np.ones(len(m))
        for f in np.linspace(.12,.88,9 if s<1.6 else 13):vis=np.minimum(vis,np.clip(.5-sam(o[m]+u*(dd*f)[:,None])*3.,0,1))
        E[m]+=c*(s*.82*ndl*(.14+.86*vis)/(1+(dd/r)**2*3.2)*np.clip((3.4-dd/r)/1.4,0,1))[:,None]
    return E,ao
tone=lambda c:1-np.exp(-c*1.35)
E_,ao=shade2(P.astype(float),VN);DY=dayat(P.astype(float)+VN*.2,VN);print('lit',flush=True)
# the rock's own colour: cooler or warmer per room but always rock; light does the rest
def rock(p,n):
    y=p[:,1];h=np.sin(y*2.1+1.3*np.sin(p[:,0]*.13)+np.sin(p[:,2]*.17));c=np.array([.56,.51,.475])+h[:,None]*np.array([.055,.04,.02]);c=c*(1+.09*nz(1,p,.5)[:,None])
    d=np.array([np.hypot(p[:,0]-C[i,0],p[:,2]-C[i,1])/RR[i] for i in range(8)])
    for i,t_ in((1,(.62,.52,.42)),(2,(.38,.36,.50)),(3,(.44,.53,.57)),(4,(.47,.52,.46)),(5,(.60,.43,.39)),(6,(.62,.51,.38)),(7,(.56,.46,.36))):k=(np.clip((1.25-d[i])/.35,0,1)*.7)[:,None];c=c*(1-k)+np.array(t_)*k*(1+.08*h[:,None])
    for kind,P_,R_ in FEAT:
        if kind not in('rib','root','pillar'):continue
        lo,hi_=P_.min(0)-1.6,P_.max(0)+1.6;m=np.where(((p>lo)&(p<hi_)).all(1))[0]
        if not len(m):continue
        b=np.full(len(m),9.);v=np.zeros(len(m))
        for i in range(len(P_)-1):
            u=P_[i+1]-P_[i];tt=np.clip(((p[m]-P_[i])@u)/max(u@u,1e-9),0,1);e=np.linalg.norm(p[m]-P_[i]-tt[:,None]*u,axis=1)-(R_[i]+(R_[i+1]-R_[i])*tt);v=np.where(e<b,i+tt,v);b=np.minimum(b,e)
        k=np.clip((.36-b)/.24,0,1)[:,None];tc={'rib':(.84,.76,.64),'root':(.56,.35,.24),'pillar':(.64,.55,.45)}[kind];c[m]=c[m]*(1-k)+np.array(tc)*k*(1+.10*np.sin(v*9)[:,None])
    return c.clip(.02,1)
RC=rock(P.astype(float),VN);upv=np.clip((VN[:,1]-.45)/.35,0,1);fhv=map_coordinates(F,[(P[:,0]-x0)/g,(P[:,2]-z0)/g],order=1);hv=P[:,1]-fhv
dtv=T.query(P[:,[0,2]])[0];dsv,jv=cKDTree(ST).query(P[:,[0,2]]);rv=np.array([np.hypot(P[:,0]-C[i,0],P[:,2]-C[i,1])/RR[i] for i in range(8)]);pv=nz(0,P,1.4)*.6+nz(1,P,.7)*.4
trail=np.clip((1.25+.22*nz(1,P,.9)-dtv)/.55,0,1)*upv*(hv<.7)*np.clip((dsv-1.12)/.45,0,1)
crv=np.min([np.hypot(P[:,0]-(c_['x']+c_['lx']*(c_['tp']-c_['fy'])),P[:,2]-(c_['z']+c_['lz']*(c_['tp']-c_['fy']))) for c_ in CR_],0)
moss=np.clip(np.clip(1.25-rv[4],0,.4)*2.4+np.clip(1.3-rv[7],0,.4)*2.+np.clip(1.6-rv[0],0,.5)*1.8+np.clip(1.7-dsv,0,1)*.9+np.clip(1.5-crv/2.4,0,1)*1.1,0,1.3)*np.clip((VN[:,1]+.25)/.7,0,1)*np.clip(.62+.55*pv,0,1)*(1-.9*trail);moss=np.where(rv[2]<1.05,moss*.35,moss);moss=np.where(rv[5]<1.05,moss*.15,moss).clip(0,1)
wetv=np.clip(np.clip(1.25-(dsv-WD[jv])/.6,0,1)*(hv<.9)+np.clip(1.4-rv[3],0,1)*np.clip(1.6-(P[:,1]-WL),0,1)+np.clip(nz(2,P,1.9)-.75,0,1)*1.2,0,1)
for p_ in POOL:wetv=np.maximum(wetv,np.clip(1.5-(np.hypot(P[:,0]-p_[0],P[:,2]-p_[1])-p_[2])/.7,0,1)*(hv<.8))
Q8=lambda c:np.round(np.clip(c,0,1)*255).astype('u1')
K={};nv0=P
fs_=sec[:len(Fc)];col=tone(E_*RC*1.9)
for i in range(8):
    f=Fc[sec==i];u_,inv=np.unique(f,return_inverse=True);K[f'deep_{i}']=dict(P=P[u_],C=np.c_[Q8(col[u_]),np.full(len(u_),255,'u1')],U=np.c_[moss[u_],trail[u_]],V=np.c_[DY[u_]*np.clip(ao[u_]*1.5,.35,1),wetv[u_]],I=inv.reshape(-1,3));print(RM[i][0],len(f),end=' ')
# ---- where you can stand (as before, on the new floor) ----
ng=.5;nxs=np.arange(-151,x1-1,ng);nzs=np.arange(-125,z1-1,ng);a,b=np.meshgrid(nxs,nzs,indexing='ij');Fi=map_coordinates(F,[(a-x0)/g,(b-z0)/g],order=1)
def s3(y):return map_coordinates(S,[(a-x0)/g,(b-z0)/g,(y-y0)/g],order=1)
top=Fi+1.2;yf=top.copy();act=s3(top)<-.25
for k in range(60):
    st=act&(s3(yf)<0);yf=np.where(st,yf-.04,yf)
good=act&(s3(yf+.55)<-.28)&(s3(yf+1.25)<-.28)&(s3(yf+1.7)<-.02)&(yf>Fi-.8);ii=T.query(np.c_[a.ravel(),b.ravel()])
rl=np.hypot(a-C[3,0],b-C[3,1])/(RR[3]*wob(3,np.arctan2(b-C[3,1],a-C[3,0])));wet=(rl<1)&(yf<WL+.12);good&=~wet
gy,gx_=np.gradient(yf,ng);good&=np.hypot(gy,gx_)<1.35;good&=~(np.hypot(a-C[5,0],b-C[5,1])<2.7)
lb,_=label(good);good=lb==lb[int((px[200]-nxs[0])/ng),int((pz[200]-nzs[0])/ng)]
print('\nstand on',good.sum()/4,'m2; every room',[int(good[(np.hypot(a-c[0],b-c[1])<r)].sum()/4) for c,r in zip(C,RR)],'ends',[bool(good[int(round((px[i]-nxs[0])/ng)),int(round((pz[i]-nzs[0])/ng))]) for i in(10,1485)])
nv=np.c_[a[good],yf[good],b[good]];K['deep_nav']=dict(P=nv)
# ---- the small things ----
IP=np.array([i[1] for i in IT]);IN=np.array([i[2] for i in IT]);Is,_=shade2(IP+IN*.15,None);Id=dayat(IP+IN*.25);isec=np.searchsorted(edges,T.query(IP[:,[0,2]])[1],side='right')-1
o_=np.argsort(isec*100+np.array([i[0] for i in IT]),kind='stable')
K['deep_c']=dict(P=IP[o_],N=IN[o_],C=np.c_[Q8(tone(Is*1.15)),np.full(len(IT),255,'u1')][o_],U=np.array([[i[0]+isec[n]*100,i[3]] for n,i in enumerate(IT)])[o_],V=np.array([[min(Id[n],1.6)+10*np.floor(i[4]*100),i[5]] for n,i in enumerate(IT)])[o_])
# ---- water: a ribbon for the stream, falls, pools. U: across (-1..1), along (m); V: how steep, daylight ----
W_P,W_U,W_V,W_I=[],[],[],[]
def ribbon(c,w,u0=0,stp=None,nrm=None):
    c=np.asarray(c,float);n0=sum(map(len,W_P));t_=np.gradient(c,axis=0);h=np.hypot(t_[:,0],t_[:,2])+1e-6
    sdx=np.c_[-t_[:,2]/h,h*0,t_[:,0]/h] if nrm is None else np.tile(nrm,(len(c),1));al=u0+np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];s_=np.clip(-t_[:,1]/h,0,3) if stp is None else np.full(len(c),stp)
    M=7;a_=np.linspace(-1,1,M);p=(c[:,None]+sdx[:,None]*(a_[None,:,None]*np.asarray(w)[:,None,None]));W_P.append(p.reshape(-1,3));W_U.append(np.stack(np.broadcast_arrays(a_[None],al[:,None]),-1).reshape(-1,2));W_V.append(np.repeat(s_,M))
    i=np.arange(len(c)-1)[:,None]*M+np.arange(M-1)[None];i=i.ravel()+n0;W_I.append(np.r_[np.c_[i,i+M,i+1],np.c_[i+1,i+M,i+M+1]]);return al[-1]
ribbon(np.c_[ST[:,0],SY,ST[:,1]],WD+.22)
FALL=[]
def fall(x,z,y1_,y0_,dx,dz,w_,n=26,out=.9):
    v=np.linspace(0,1,n);c=np.c_[x+dx*out*np.sqrt(v),y1_-(y1_-y0_)*v**1.15,z+dz*out*np.sqrt(v)];ribbon(c,w_*(.75+.35*v),0,3.,np.array([-dz,0,dx]));FALL.append([round(float(c[-1,0]),2),round(float(y0_),2),round(float(c[-1,2]),2),round(float(w_),2),round(float(y1_),2)])
# the spring in the echo hall's wall
t0=ST[6]-ST[0];t0/=np.hypot(*t0);q_=ST[0].copy()
while Sf(np.array([[q_[0],SY[0]+2.2,q_[1]]]))[0]<0:q_-=t0*.1
fall(q_[0]-t0[0]*.15,q_[1]-t0[1]*.15,SY[0]+2.25,SY[3]-.02,t0[0],t0[1],.42,out=float(np.hypot(*(ST[3]-q_)))+.15)
# the high fall in the lake
th=np.arctan2(C[3,1]-pz[1499-int(1499*.55)],1)*0+2.05;b_=None
for th in np.linspace(0,6.28,60):
    x,z=C[3,0]+np.cos(th)*RR[3]*.72,C[3,1]+np.sin(th)*RR[3]*.72;m_=np.hypot(px-x,pz-z).min()
    if b_ is None or m_>b_[0]:b_=(m_,x,z,th)
_,x,z,th=b_;y=WL+1.5
while Sf(np.array([[x,y,z]]))[0]<0:y+=.1
fall(x,z,y+.35,WL,-np.cos(th),-np.sin(th),.75,40,.7)
for p_ in POOL:
    n0=sum(map(len,W_P));a_=np.linspace(0,2*np.pi,29)[:-1];r_=np.array([.0,.45,.8,1.1]);pp=[[p_[0],p_[3],p_[1]]]+[[p_[0]+np.cos(q)*r*p_[2]*(1+.14*np.sin(3*q+p_[4])),p_[3],p_[1]+np.sin(q)*r*p_[2]*(1+.14*np.sin(3*q+p_[4]))] for r in r_[1:] for q in a_];W_P.append(np.array(pp));W_U.append(np.array([[0,0]]+[[r,0] for r in r_[1:] for q in a_]));W_V.append(np.full(len(pp),-1.))
    I=[[n0,n0+1+(k+1)%28,n0+1+k] for k in range(28)]
    for j in(0,1):
        for k in range(28):u,v=n0+1+j*28+k,n0+1+j*28+(k+1)%28;I+=[[u,v,u+28],[v,v+28,u+28]]
    W_I.append(np.array(I))
WP=np.concatenate(W_P);WE,_=shade2(WP+np.array([0,.25,0]),None);WDY=dayat(WP+np.array([0,.2,0]));K['deep_water']=dict(P=WP,C=np.c_[Q8(tone(WE)),np.full(len(WP),255,'u1')],U=np.concatenate(W_U),V=np.c_[np.concatenate(W_V),WDY],I=np.concatenate(W_I))
# ---- how far the rock is, once per metre, for the camera: a grey picture (x across, z then y down) ----
ax_,az_,ay_=np.arange(x0,x1),np.arange(z0,z1),np.arange(y0,y1);aa=np.stack(np.meshgrid(ax_,ay_,az_,indexing='ij'),-1).astype(float);av=Sf(aa.reshape(-1,3)).reshape(len(ax_),-1)
from PIL import Image
Image.fromarray(np.clip(av.T*40+128,0,255).astype('u1')).save(sys.argv[1]+'/deep_air.png');print('air',av.T.shape)
bb=b'';bv=[];ac=[];me=[];nodes=[]
def ad(d,ty,ct,tg,mm=False,nrm=False):
    global bb
    bb+=b'\0'*(-len(bb)%4);bv.append(dict(buffer=0,byteOffset=len(bb),byteLength=d.nbytes,target=tg));e=dict(bufferView=len(bv)-1,componentType=ct,count=len(d),type=ty)
    if nrm:e['normalized']=True
    if mm:e['min']=d.min(0).tolist();e['max']=d.max(0).tolist()
    ac.append(e);bb+=d.tobytes();return len(ac)-1
for n,k in K.items():
    p=k['P'];at=dict(POSITION=ad(p.astype('<f4'),'VEC3',5126,34962,True))
    if 'N' in k:at['NORMAL']=ad(k['N'].astype('<f4'),'VEC3',5126,34962)
    if 'C' in k:at['COLOR_0']=ad(np.ascontiguousarray(k['C']),'VEC4',5121,34962,nrm=True)
    if 'U' in k:at['TEXCOORD_0']=ad(k['U'].astype('<f4'),'VEC2',5126,34962);at['TEXCOORD_1']=ad(k['V'].astype('<f4'),'VEC2',5126,34962)
    ix=k.get('I',np.arange(len(p)-len(p)%3).reshape(-1,3)).ravel();ty='<u2' if len(p)<65536 else '<u4'
    me.append(dict(name=n,primitives=[dict(attributes=at,indices=ad(ix.astype(ty),'SCALAR',5123 if ty=='<u2' else 5125,34963),material=0)]));nodes.append(dict(mesh=len(me)-1,name=n))
j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=me,materials=[dict(name='deep',pbrMetallicRoughness=dict(metallicFactor=0))],accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(bb))])
h=json.dumps(j,separators=(',',':')).encode();h+=b' '*(-len(h)%4);bb+=b'\0'*(-len(bb)%4)
open(sys.argv[1]+'/deepkit.glb','wb').write(b'glTF'+struct.pack('<II',2,28+len(h)+len(bb))+struct.pack('<I',len(h))+b'JSON'+h+struct.pack('<I',len(bb))+b'BIN\0'+bb);print('MB',round(len(bb)/1e6,1))
way=[[round(float(px[i]),1),round(float(pz[i]),1)] for i in range(0,1500,25)]+[[round(float(px[-1]),1),round(float(pz[-1]),1)]]
r2=lambda v:round(float(v),2)
json.dump(dict(rooms=[[r[0],r[1],r[2],r[3],r[4],r[5]] for r in RM],wl=round(float(WL),2),way=way,things=LAY,lan=LAN,camp=CAMP,cracks=[[r2(c[k]) for k in('x','z','fy','ct','tp','l','w','t','lx','lz')]+[c['r']] for c in CR_],falls=FALL,pools=[[r2(p[0]),r2(p[1]),r2(p[2]),r2(p[3]),p[4]] for p in POOL],stream=[[r2(a),r2(b),r2(c)] for (a,b),c in list(zip(ST,SY))[::6]],ends=[[round(float(px[0]),1),round(float(pz[0]),1)],[round(float(px[-1]),1),round(float(pz[-1]),1)]]),open(sys.argv[2],'w'),separators=(',',':'))
