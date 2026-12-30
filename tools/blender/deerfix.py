"""Dec 30 b: the deer becomes a deer. python3 deerfix.py <orig dir> <out dir>
In: animalkit.glb + _color.jpg (plain floats, from animpack.py). The stag had dog paws and short thick legs: legs 1.26x longer, slim below the elbow and the hock, paws cut off, cloven hooves with
pasterns and dewclaws built on; neck longer and more upright, head a little smaller. Coats: warm brown deer with a dark back, white belly, throat, rump and under the tail; the wolf's pink and olive blotches calmed.
Prints the new Stag fit (goes into PLW_MODELS.Stag.fit) and the ankle points of all three. Then: packglb.py glb, webp."""
import json,sys,struct,numpy as np
from PIL import Image
sys.path.insert(0,'/home/claude/ani30');import gl
I_,O_=sys.argv[1:3];J,M=gl.load(I_+'/animalkit.glb');fit=json.load(open('/home/claude/ani30/fit.json'));T=Image.open(I_+'/animalkit_color.jpg').convert('RGB');W,H=T.size;tex=np.asarray(T).astype(np.float32)/255;tw=W//3
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# ---------- pictures: where on the body each texel lies
def posmap(m,i):
    A=m['A'];P=A['POSITION'].astype(float);N=A['NORMAL'].astype(float);uv=A['TEXCOORD_0'].astype(float)*[W,H]-.5;PM=np.full((H,tw,3),np.nan,np.float32);NM=np.zeros((H,tw,3),np.float32);x0=i*tw
    for t in m['I']:
        a,b,c=uv[t];lo=np.floor(np.minimum(np.minimum(a,b),c)).astype(int)-1;hi=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int)+1;d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9:continue
        X,Y=np.meshgrid(np.arange(max(lo[0],x0),min(hi[0],x0+tw-1)+1),np.arange(max(lo[1],0),min(hi[1],H-1)+1));v=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d;w=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d;u=1-v-w;k=(u>-.35)&(v>-.35)&(w>-.35)
        if not k.any():continue
        B=np.stack([u[k],v[k],w[k]],-1);PM[Y[k],X[k]-x0]=B@P[t];NM[Y[k],X[k]-x0]=B@N[t]
    return PM,NM
def paint(i,PM,f):
    k=~np.isnan(PM[...,0]);t=tex[:,i*tw:(i+1)*tw];c=t[k];t[k]=np.clip(f(c),0,1)
lum=lambda c:(c@np.array([.3,.59,.11],np.float32))[:,None]
PM,NM=posmap(M['stag'],2);k=~np.isnan(PM[...,0]);p,n=PM[k],NM[k];n=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-6);x,y,z=p.T
def deer(c):
    L=lum(c);head=ss(.40,.52,z)*ss(.95,1.05,y);ant=(y>1.24)&(np.abs(x)<.36)&~((np.abs(x)>.12)&(y<1.36)&(z<.47))
    warm=np.clip(L/.46,.35,1.9)*np.array([.60,.405,.245],np.float32);ear=(np.abs(x)>.115)&(y>1.08)&(z<.50);k=(.72*(1-.55*head)*(1-.6*ear))[:,None];o=c*(1-k)+warm*k
    top=ss(.55,.95,n[:,1])*ss(.86,.95,y)*(1-head);o*=1-.24*top[:,None]
    sho=ss(.46,.30,y);o*=1-.20*sho[:,None]
    wh=np.zeros(len(c))
    wh=np.maximum(wh,ss(-.15,-.65,n[:,1])*ss(.50,.58,y)*(z>-.86)*ss(.16,.08,z)*(y<.80))                # belly
    wh=np.maximum(wh,ss(.075,.045,np.abs(x))*ss(.62,.70,y)*ss(.28,.34,z)*ss(.10,-.25,n[:,1])*(y<1.02)*.8)  # throat and chest
    wh=np.maximum(wh,ss(-.80,-.86,z)*ss(.02,-.35,n[:,1])*(y>.60)*ss(.10,.06,np.abs(x)))            # under the tail
    wh=np.maximum(wh,ss(.075,.045,np.abs(x))*ss(-.70,-.78,z)*(y>.56)*(y<.90)*ss(.1,-.2,n[:,2])*.9)   # rump
    wh=np.maximum(wh,ss(.13,.09,np.abs(x))*ss(.62,.52,y)*ss(.30,.40,y)*.55)                       # inside of the legs
    wc=np.clip(L/.46,.6,1.5)*np.array([.86,.80,.70],np.float32);o=o*(1-wh[:,None]*.85)+wc*wh[:,None]*.85
    an=np.clip(L/.5,.4,1.7)*np.array([.60,.50,.38],np.float32);o=np.where(ant[:,None],an,o);return o
paint(2,PM,deer)
PW,NW=posmap(M['wolf'],0);k=~np.isnan(PW[...,0]);x,y,z=PW[k].T
def wolf(c):
    L=lum(c);h=ss(.34,.44,z);t=L*np.array([1.0,.985,.985],np.float32)*(1+.10*ss(.30,.55,y)[:,None]*np.array([.02,0,-.02],np.float32));kk=(.86*(1-.8*h))[:,None]
    under=ss(.36,.24,y)*ss(-.5,-.3,z)*(1-h);t=t*(1+.22*under[:,None]);return c*(1-kk)+t*kk
paint(0,PW,wolf)
# ---------- the deer's shape
S=M['stag'];A=S['A'];P=A['POSITION'].astype(float);N=A['NORMAL'].astype(float);UV=A['TEXCOORD_0'].astype(float);I=S['I']
LK=.62;UP=.165;SC=.93;b0=np.array([0,.93,.24]);b1=np.array([0,1.1457,.494]);dn=(b1-b0);dl=np.linalg.norm(dn);dn/=dl
def cz(y,front):return np.interp(y,[.12,.24,.36,.48,.58],[.142,.111,.104,.095,.09]) if front else np.interp(y,[.12,.20,.28,.36,.44,.52,.60],[-.735,-.766,-.771,-.739,-.673,-.606,-.593])
def shape(P):
    P=np.array(P,float).reshape(-1,3).copy();x,y,z=P.T;fr=z>-.2;s=1-ss(.60,.40,y)*(.36+.12*ss(.34,.16,y));ax=.1385*np.sign(x);c=np.where(fr,cz(y,True),cz(y,False));leg=(np.abs(x)>.015)&(y<.60)
    kn=.10*np.exp(-((y-np.where(fr,.36,.33))/.05)**2);s=np.clip(s+kn,0,1);x2=np.where(leg,ax+(x-ax)*s,x);z2=np.where(leg,c+(z-c)*s,z)
    w=ss(.05,1.0,((np.c_[x,y,z]-b0)@dn)/dl)*(y>.80);hd=ss(.9,1.15,((np.c_[x,y,z]-b0)@dn)/dl)*(y>.88)
    Q=np.c_[x2,y,z2];q=b1+(Q-b1)*(1-.12*hd[:,None]);Q=q+w[:,None]*np.array([0,.125,-.015])
    Q[:,1]=np.where(y<LK,y*(1+UP/LK),Q[:,1]+UP);return Q*SC
keep=~np.all(P[I][...,1]<.146,axis=1);cut=P[:,1]<.146;P2=shape(np.c_[P[:,0],np.maximum(P[:,1],.118),P[:,2]]);I=I[keep]
# normals follow the shape: finite differences would do, but the change is mild: recompute smooth normals per position group, keep the old split
nose=np.argmax(P[:,2]-1e3*(P[:,1]<.9));
def texel(q):   # atlas place of the vertex nearest to q
    return UV[np.argmin(((P-q)**2).sum(1))]
furF,furH=texel([.18,.20,.115]),texel([.18,.22,-.77])
# a dark horn patch and a fur patch painted into a free corner of the deer's tile
occ=~np.isnan(PM[...,0]);from scipy.ndimage import distance_transform_edt as edt
D=edt(np.pad(~occ,1))[1:-1,1:-1];yy,xx=np.unravel_index(np.argmax(D),D.shape);r=min(int(D[yy,xx])-2,14);print('free patch',xx,yy,D[yy,xx]);yb,xb=np.mgrid[0:H,0:tw];d_=np.hypot(xb-xx,yb-yy);t=tex[:,2*tw:];t[d_<r+1]=[.115,.092,.078];HORN=np.array([(2*tw+xx+.5)/W,(yy+.5)/H])
V,NV,U,F=[],[],[],[]
def tri(a,b,c,uv,cen):
    a,b,c=map(np.asarray,(a,b,c));n=np.cross(b-a,c-a);l=np.linalg.norm(n)
    if l<1e-12:return
    n/=l
    if n@((a+b+c)/3-cen)<0:b,c=c,b;n=-n
    k=len(V);V.extend([a,b,c]);NV.extend([n]*3);U.extend([np.asarray(uv)+np.array([(v[0]-cen[0]+.6*(v[2]-cen[2]))*90/W,(v[1]-cen[1])*90/H]) for v in(a,b,c)]);F.append([k,k+1,k+2])   # a little texture gradient: with none the normal map turns to noise
def loft(R,uv,cap=True):   # rings of equal size
    R=[np.asarray(r) for r in R];m=len(R[0]);cen=np.mean(np.concatenate(R),0)
    for a,b in zip(R,R[1:]):
        for i in range(m):
            q=(i+1)%m;c=(a.mean(0)+b.mean(0))/2;tri(a[i],a[q],b[q],uv,c);tri(a[i],b[q],b[i],uv,c)
    if cap:
        for r in(R[0],R[-1]):
            for i in range(1,m-1):tri(r[0],r[i],r[i+1],uv,cen)
ring=lambda c,rx,rz,tilt=0,m=8:np.array([[c[0]+rx*np.cos(a),c[1]+tilt*rz*np.sin(a),c[2]+rz*np.sin(a)] for a in np.arange(m)/m*2*np.pi+np.pi/m])
FT={}
for name,front,uvf in(('f',True,furF),('h',False,furH)):
    for sx in(1,-1):
        X=.1385*sx*SC;e=shape([[.1385*sx,.14,cz(.14,front)]])[0];z0=e[2];yf=.150;k=1.0 if front else .95
        # shank end, fetlock, pastern running forward and down, coronet
        q0=np.abs(P2[:,0]-X)<.09;print('shank',name,sx,[(yy_,np.ptp(P2[q0&(np.abs(P2[:,1]-yy_)<.012)&((P2[:,2]>-.2)==front)],0).round(3)[[0,2]].tolist(),P2[q0&(np.abs(P2[:,1]-yy_)<.012)&((P2[:,2]>-.2)==front)].mean(0)[2].round(3)) for yy_ in(.145,.17,.2,.225) if (q0&(np.abs(P2[:,1]-yy_)<.012)&((P2[:,2]>-.2)==front)).any()],z0) if sx==1 else 0;k0=len(V)
        zt=.0 if front else -.001;loft([ring((X,.222,z0-(.016 if front else .017)),.017,.017),ring((X,.198,z0-(.012 if front else .012)),.0232,.0235*(1 if front else 1.12)),ring((X,.172,z0-.003),.0250,.0275),ring((X,yf,z0-.001),.0305*k,.0360*k),ring((X,.118,z0+.012),.0275*k,.0310*k,-.25),ring((X,.080,z0+.034),.0345*k,.0385*k,-.40)],uvf,False)
        VA=np.array(V[k0:]);NA=np.array(NV[k0:]);ky=[tuple(v) for v in VA.round(5)];ac={}
        for i_,kk_ in enumerate(ky):ac[kk_]=ac.get(kk_,0)+NA[i_]
        for i_,kk_ in enumerate(ky):NV[k0+i_]=ac[kk_]/max(1e-9,np.linalg.norm(ac[kk_]))   # round, not faceted
        for t in(1,-1):   # two toes, open toward the tip
            g=.0035;o=.0385*k;prof=[(-.030,.082),(.026,.074),(.078,.014),(.084,0),(-.026,0),(-.034,.020)];cx=X
            inn=[[cx+t*(g+(.006 if zz>.05 else 0)),yy_,z0+.026+zz*k] for zz,yy_ in prof];out=[[cx+t*(o*(.86 if yy_>.05 else 1.0)*(.62 if zz>.05 else 1)+(.004 if zz>.05 else 0)),yy_,z0+.026+zz*k*(1 if zz<.05 else .97)] for zz,yy_ in prof];loft([inn,out],HORN)
            b_=np.array([X+t*.016,yf-.012,z0-.040*k]);loft([[b_+[.008,.006,.010],b_+[-.008,.006,.010],b_+[-.007,-.006,.002],b_+[.007,-.006,.002]],[b_+[.004,-.014,.000],b_+[-.004,-.014,.000],b_+[-.003,-.018,-.004],b_+[.003,-.018,-.004]]],HORN)   # dewclaws
        if sx==1:FT[name]=([X,yf,z0],[X,.012,z0+.026+.070*k])
# smooth normals of the reshaped body: transform by the local stretch
eps=1e-3;Jm=np.stack([(shape(np.c_[P[:,0],np.maximum(P[:,1],.118),P[:,2]]+np.eye(3)[a]*eps)-P2)/eps for a in range(3)],-1);iv=np.linalg.pinv(Jm);N2=np.einsum('nji,nj->ni',iv,N);l=np.linalg.norm(N2,axis=1,keepdims=True);N2=np.where(l>1e-6,N2/np.maximum(l,1e-6),N)
used=np.unique(I);mp=np.full(len(P),-1);mp[used]=np.arange(len(used));I=mp[I]
S['A']={'POSITION':np.r_[P2[used],np.array(V)],'NORMAL':np.r_[N2[used],np.array(NV)],'TEXCOORD_0':np.r_[UV[used],np.array(U)]};S['I']=np.r_[I,np.array(F)+len(used)]
# ---------- the skeleton's points
f=fit['Stag'];q=lambda k:shape([f[k]])[0].round(4).tolist();o=dict(f)
for a in('hip','sh','fsh','fknee','hhip','hknee','neck','head','nose','jaw','jawTip','ear','earTip'):o[a]=q(a)
o['fknee'][2]=round(float(shape([[.133,.40,cz(.40,True)]])[0][2]),4);o['hknee'][2]=round(float(shape([[.1425,.345,cz(.33,False)]])[0][2]),4)
for a in('fsh','fknee','hhip','hknee'):o[a][0]=round(.1385*SC,4)
o['tail']=[shape([t_])[0].round(4).tolist() for t_ in f['tail']];r3=lambda v:[round(float(c),4) for c in v]
o['fank'],o['ftoe']=map(r3,FT['f']);o['hank'],o['htoe']=map(r3,FT['h']);o['fpaw']=o['ftoe'];o['hpaw']=o['htoe']
w=dict(fit['Wolf'],fank=[.1087,.100,.165],ftoe=[.1087,.014,.285],hank=[.1087,.100,-.392],htoe=[.1087,.014,-.285]);b=dict(fit['Bear'],fank=[.168,.100,.150],ftoe=[.150,.020,.320],hank=[.187,.108,-.575],htoe=[.180,.020,-.360])
json.dump({'Stag':o,'Wolf':w,'Bear':b},open(O_+'/fit_new.json','w'))
# ---------- out
def save(fn):
    geo=b'';acc=[];bv=[];ms=[]
    def add(a,t):
        nonlocal geo;geo+=b'\0'*(-len(geo)%4);bv.append(dict(buffer=0,byteOffset=len(geo),byteLength=a.nbytes,target=t));geo+=a.tobytes();return len(bv)-1
    for n in('wolf','bear','stag'):
        A=M[n]['A'];p=A['POSITION'].astype('<f4');b=len(acc);ix=M[n]['I'].astype('<u4').reshape(-1)
        acc+=[dict(bufferView=add(p,34962),componentType=5126,count=len(p),type='VEC3',min=p.min(0).tolist(),max=p.max(0).tolist()),dict(bufferView=add(A['NORMAL'].astype('<f4'),34962),componentType=5126,count=len(p),type='VEC3'),dict(bufferView=add(A['TEXCOORD_0'].astype('<f4'),34962),componentType=5126,count=len(p),type='VEC2'),dict(bufferView=add(ix,34963),componentType=5125,count=len(ix),type='SCALAR')]
        ms.append(dict(name=n,primitives=[dict(attributes=dict(POSITION=b,NORMAL=b+1,TEXCOORD_0=b+2),indices=b+3,material=0)]));print(n,len(ix)//3,len(p),p.min(0).round(3),p.max(0).round(3))
    geo+=b'\0'*(-len(geo)%4);j=dict(J,meshes=ms,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(geo))]);j.pop('extensionsUsed',None)
    h=json.dumps(j,separators=(',',':')).encode();h+=b' '*(-len(h)%4);open(fn,'wb').write(b'glTF'+struct.pack('<III',2,28+len(h)+len(geo),len(h))+b'JSON'+h+struct.pack('<I',len(geo))+b'BIN\0'+geo)
save(O_+'/animalkit.glb');Image.fromarray((np.clip(tex,0,1)*255).round().astype('uint8')).save(O_+'/animalkit_color.png')
