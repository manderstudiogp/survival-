"""Dec 25 o: rebaked animals (out/anikit_<name>_*) -> models/anikit: straightened, scaled, with bone weights in _SK (bone, weight, second joint, side) and a table of joints.
python3 -I rigani.py <out dir>"""
import sys,json,numpy as np,cv2
B='/home/claude/bake/';O=sys.argv[1]+'/';S=1024;COLS=3;N=['fox','raccoon','rabbit','eagle','orca','salmon','frog','butterfly','bluefish']
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def rx(d):a=np.radians(d);return np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
def rz(d):a=np.radians(d);return np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
def quad(P,F,c):
    """cores (this is surely a leg, the tail, the head, the body), the rest is found by letting the weights flow over the skin; each corner follows its strongest joint, fading to nothing where two meet"""
    from scipy.sparse import coo_matrix
    x,y,z=P.T;u,inv=np.unique(P.round(4),axis=0,return_inverse=True);inv=inv.ravel();n=len(u);E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]];E=inv[E];E=E[E[:,0]!=E[:,1]]
    W=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();W.data[:]=1;dg=np.maximum(1,np.asarray(W.sum(1)).ravel())[:,None]
    X,Y,Z_=u.T;C=c['core'](X,Y,Z_);lab=np.full(n,-1)
    for k,m in C:lab[m&(lab<0)]=k
    V=np.zeros((n,7));V[lab<0,0]=.5;fx=lab>=0;V[fx,lab[fx]]=1;V0=V.copy()
    for _ in range(c.get('it',260)):V=(W@V)/dg;V[fx]=V0[fx]
    V/=np.maximum(V.sum(1),1e-6)[:,None];o=np.sort(V,1);w=np.clip((o[:,-1]-o[:,-2])*1.25,0,1);b=V.argmax(1);w=np.where(b==0,0,ss(0,.85,w))
    K=np.zeros((len(P),4));K[:,0]=np.where(w>0,b,0)[inv];K[:,1]=w[inv];fr=K[:,0]<3
    K[:,2]=np.where(fr,1-ss(c['kf']-c['kw'],c['kf']+c['kw'],y),1-ss(c['kh']-c['kw'],c['kh']+c['kw'],y))
    J=[[c['xf']-c['dx'],*c['hf']],[c['xf']+c['dx'],*c['hf']],[c['xh']-c['dx'],*c['hh']],[c['xh']+c['dx'],*c['hh']],c.get('tail',[0,0,-9]),[c.get('nx',0),*c['neck']],[0,c['kf'],c['kzf']],[0,c['kh'],c['kzh']]]
    return K,J
def shape(n,P,Nn,F):
    J=[];K=np.zeros((len(P),4));R=np.eye(3)
    def app(R,c=(0,0,0),w=None):
        nonlocal P,Nn
        c=np.array(c);Q=(P-c)@R.T+c;M=Nn@R.T
        if w is None:P,Nn=Q,M
        else:
            w=w[:,None];P=P*(1-w)+Q*w;Nn=Nn*(1-w)+M*w;Nn/=np.linalg.norm(Nn,axis=1)[:,None]
    def fit(s):
        nonlocal P
        P=P*s;P[:,1]-=P[:,1].min()
    if n=='fox':
        app(rx(-13));fit(1.18);K,J=quad(P,F,dict(xf=-.05,xh=-.02,dx=.12,kf=.19,kh=.20,kw=.05,kzf=.15,kzh=-.38,hf=(.40,.09),hh=(.43,-.31),tail=[.02,.38,-.47],neck=(.56,.12),nx=.02,
          core=lambda x,y,z:[(1,(z>.0)&(y<.2)&(x<-.05)),(2,(z>.0)&(y<.2)&(x>=-.05)),(5,z<-.55),(3,(z<-.08)&(y<.2)&(x<-.02)),(4,(z<-.08)&(y<.2)&(x>=-.02)),(6,((y>.62)&(z>.2))|(y>.74)),(0,((y>.42)&(z<.06)&(z>-.38))|((abs(z+.06)<.05)&(y>.25))|((z>.1)&(y>.34)&(y<.42)))]))
    elif n=='raccoon':
        app(rx(-11));fit(1.15);K,J=quad(P,F,dict(xf=-.04,xh=-.02,dx=.09,kf=.10,kh=.10,kw=.03,kzf=.10,kzh=-.24,hf=(.24,.05),hh=(.25,-.19),tail=[.03,.22,-.31],neck=(.37,.15),nx=.02,
          core=lambda x,y,z:[(1,(z>-.01)&(y<.11)&(x<-.04)),(2,(z>-.01)&(y<.11)&(x>=-.04)),(5,z<-.38),(3,(z<-.04)&(y<.11)&(x<-.02)),(4,(z<-.04)&(y<.11)&(x>=-.02)),(6,((y>.30)&(z>.25))|((y>.47)&(z>.12))),(0,((y>.27)&(z<.05)&(z>-.24))|((abs(z+.04)<.03)&(y>.13))|((z>.05)&(y>.2)&(y<.26)))]))
    elif n=='rabbit':
        app(rx(-9));fit(1.45);K,J=quad(P,F,dict(xf=.02,xh=.0,dx=.05,kf=.05,kh=.04,kw=.02,kzf=.08,kzh=-.10,hf=(.15,.05),hh=(.13,-.16),neck=(.29,.03),nx=.02,
          core=lambda x,y,z:[(1,(z>.04)&(y<.07)&(x<.02)),(2,(z>.04)&(y<.07)&(x>=.02)),(3,(z<.0)&(y<.05)&(x<.0)),(4,(z<.0)&(y<.05)&(x>=.0)),(6,((y>.29)&(z>.09))|((y>.35)&(z>-.03))),(0,((y>.17)&(z<-.02))|((z<-.2))|((z>.03)&(y>.15)&(y<.23)))]))
        ear=ss(.41,.49,P[:,1]);m=ear>0;K[m]=0;K[m,0]=7;K[m,1]=ear[m];J.append([.02,.40,.04])
    elif n=='eagle':
        P-=[0,.55,0];nt=1-ss(-.06,-.13,P[:,1])*(np.abs(P[:,0])<.42)   # not the white tail
        app(rx(88),(0,-.27,-.10),ss(-.22,-.33,P[:,1])*np.where(P[:,1]<-.41,1,ss(-.24,-.19,P[:,2])))   # legs tucked
        for s in(-1,1):app(rz(-s*-24.),(s*.17,.12,-.02),ss(.16,.34,P[:,0]*s)*nt)   # wings straight out
        hd=ss(.10,.24,P[:,1])*(np.abs(P[:,0])<.2)*ss(-.10,.06,P[:,2]);wg=ss(.15,.30,np.abs(P[:,0]))*nt;c0=np.array([0,.10,.0]);app(rx(40),c0);H0=c0+rx(40)@(np.array([0,.17,.12])-c0);app(rx(-34),H0,hd);S0=c0+rx(40)@(np.array([0,.12,-.02])-c0)
        app(rx(33),S0,wg);P-=S0;P*=1.22;x=np.abs(P[:,0]);K[:,0]=np.where(P[:,0]>0,1,2);K[:,1]=ss(.17,.36,x)*nt;K[:,2]=ss(.62,1.1,x)*nt;K[K[:,1]<=0]=0;J=[[.2,.0,0],[-.2,.0,0],[.8,.02,0],[-.8,.02,0]]
    elif n=='orca':P=(P-[0,1.35,0])*1.06
    elif n in('salmon','bluefish'):P=(P-[0,(P[:,1].min()+P[:,1].max())/2-.02,0])*(1.5 if n=='salmon' else 2.3)
    elif n=='frog':
        P=P*2.3;x,z=P[:,0],P[:,2];h=ss(.08,.16,np.abs(x))*(z<.0)*(1-ss(.10,.17,P[:,1]));K[:,0]=np.where(h>0,3,0);K[:,1]=h
        th=(z>.03)*(P[:,1]>.03)*(P[:,1]<.15)*(np.abs(x)<.1)*ss(.0,.12,z);K[(th>0)&(h<=0),0]=8;K[:,2]=th
    elif n=='butterfly':
        P-=[0,.68,0];M=np.array([[-1,0,0],[0,0,1],[0,1,0]]);app(M)
    return P,Nn,K,J
def weld_n(P,I):
    u,i=np.unique(P.round(4),axis=0,return_inverse=True);i=i.ravel();T=P[I];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.zeros((len(u),3))
    for k in range(3):np.add.at(A,i[I[:,k]],n)
    A/=np.maximum(np.linalg.norm(A,axis=1),1e-9)[:,None];return A[i]
def rot(P,c,deg,w,ax='x'):
    a=np.radians(deg)*w;Q=P-np.array(c);s,k=np.sin(a),np.cos(a);x,y,z=Q.T
    q=np.c_[x,y*k-z*s,y*s+z*k] if ax=='x' else np.c_[x*k+z*s,y,z*k-x*s];return q+np.array(c)
def rest(n,P,K,J,P0,F):
    """the second pose: sitting fox, sleeping raccoon, eagle on a perch"""
    b,w,k=K[:,0],K[:,1],K[:,2];one=np.ones(len(P))
    if n in('fox','raccoon'):
        Q=P.copy();fr=(b==1)|(b==2);hi=(b==3)|(b==4);hx=np.array(J)
        def leg(m,kn,h,ak,ah):
            q=Q[m];q=rot(q,kn,ak,k[m]*w[m]);Q[m]=rot(q,h,ah,w[m])
        if n=='fox':
            leg(fr,J[6],J[0],0,44);leg(hi,J[7],J[2],142,-36);m=b==5;Q[m]=rot(Q[m],J[4],44,w[m]);m=b==6;Q[m]=rot(Q[m],J[5],38,w[m]);Q=rot(Q,J[2],-46,one);nk=rot(np.array([J[5]]),J[2],-46,np.ones(1))[0]
            y0=np.percentile(Q[fr][:,1],2);Q[:,1]=np.maximum(Q[:,1]-y0,0);nk[1]-=y0
        else:
            leg(fr,J[6],J[0],25,-78);leg(hi,J[7],J[2],120,-62);m=b==5;Q[m]=rot(rot(Q[m],J[4],70,w[m],'y'),J[4],-14,w[m]);m=b==6;Q[m]=rot(rot(Q[m],J[5],30,w[m]),J[5],24,w[m],'y');nk=np.array(J[5]).astype(float)
            y0=np.percentile(Q[b==0][:,1],2)+.01;Q[:,1]=np.maximum(Q[:,1]-y0,0);nk[1]-=y0
        while len(J)<8:J.append([0,0,0])
        J.append(nk.tolist());return Q
    if n=='eagle':
        P=P0.copy();x=np.abs(P[:,0]);nt=1-ss(-.06,-.13,P[:,1]-.55)*(x<.42);W=ss(.15,.27,x)*nt;s=np.sign(P[:,0]);sh=np.c_[s*.17,np.full(len(P),.67),np.full(len(P),-.02)];q=P-sh;a=np.radians(35)
        l=np.abs(q[:,0])*np.cos(a)+q[:,1]*np.sin(a);c=-np.abs(q[:,0])*np.sin(a)+q[:,1]*np.cos(a);dn=np.array([0,-.86,-.5]);fw=np.array([0,-.30,.95])
        f=sh+dn*(l*.60)[:,None]+fw*(c*.42+.04)[:,None];f[:,0]=s*(.165+.05*np.sin(np.clip(l/1.0,0,1)*3.1)+.02*q[:,2]);P=P*(1-W[:,None])+f*W[:,None];return P*1.22
    return None
RW=3;H=S*RW;C=np.zeros((H,COLS*S,3),np.uint8);NM=np.zeros((H//2,COLS*S//2,3),np.uint8);geo=b'';acc=[];bv=[];meshes=[];nodes=[];JT={}
def dil(a,m):
    d,l=cv2.distanceTransformWithLabels((~m).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);ys,xs=np.nonzero(m);t=np.zeros(l.max()+1,int);t[l[ys,xs]]=np.arange(len(ys));k=t[l];return a[ys[k],xs[k]]
def add(a,t):
    global geo
    geo+=b'\0'*((-len(geo))%4);bv.append(dict(buffer=0,byteOffset=len(geo),byteLength=a.nbytes,target=t));geo+=a.tobytes();return len(bv)-1
for q,n in enumerate(N):
    p=f'{B}out/ani_{n}';al=cv2.imread(p+'_albedo.png');s0=al.shape[0];nm=cv2.imread(p+'_normal.png');ao=cv2.imread(p+'_ao.png',0);Z=np.load(p+'_lo.npz');h=nm.shape[0]
    cov=np.zeros((s0,s0),np.uint8);[cv2.fillConvexPoly(cov,t,255,shift=4) for t in (Z['lo_uv'][Z['lo_i'].reshape(-1,3)]*s0*16).round().astype(np.int32)]
    c2=cv2.resize(cov,(h,h),interpolation=cv2.INTER_NEAREST)>0;al=dil(al,cov>0);nm=dil(nm,c2);a=cv2.resize(cv2.GaussianBlur(dil(ao,c2),(0,0),1.2),(s0,s0)).astype(np.float32)/255
    k=.0 if n=='butterfly' else .22;al=np.clip(al*(1-k+k*np.minimum(1,a*1.15))[...,None],0,255).astype(np.uint8);x,y=q%COLS,q//COLS;C[y*S:(y+1)*S,x*S:(x+1)*S]=cv2.resize(al,(S,S),interpolation=cv2.INTER_AREA);NM[y*S//2:(y+1)*S//2,x*S//2:(x+1)*S//2]=cv2.resize(nm,(S//2,S//2),interpolation=cv2.INTER_AREA)
    P0=Z['lo_p'].astype(float);P,NN,K,J=shape(n,P0.copy(),Z['lo_n'].astype(float),Z['lo_i'].reshape(-1,3));F_=Z['lo_i'].reshape(-1,3);J=list(J);PS=rest(n,P,K,J,P0,F_);JT[n]=np.round(J,3).tolist();U=Z['lo_uv'];U=np.c_[(U[:,0]+x)/COLS,(U[:,1]+y)/RW];I=Z['lo_i'].astype(np.uint16);A=[]
    for a_,ty in((P,'VEC3'),(NN,'VEC3'),(U,'VEC2'),(K,'VEC4'))+(((PS,'VEC3'),(weld_n(PS,F_),'VEC3')) if PS is not None else ()):a_=a_.astype(np.float32);acc.append(dict(bufferView=add(a_,34962),componentType=5126,count=len(a_),type=ty,min=a_.min(0).tolist(),max=a_.max(0).tolist()));A.append(len(acc)-1)
    acc.append(dict(bufferView=add(I,34963),componentType=5123,count=I.size,type='SCALAR'));meshes.append(dict(name=n,primitives=[dict(attributes=dict(POSITION=A[0],NORMAL=A[1],TEXCOORD_0=A[2],_SK=A[3],**(dict(_PS=A[4],_PN=A[5]) if PS is not None else {})),indices=len(acc)-1,material=0)]));nodes.append(dict(mesh=q,name=n))
    print(n,I.size//3,P.min(0).round(2),P.max(0).round(2))
K='anikit';cv2.imwrite(O+K+'_color.jpg',C,[1,90]);cv2.imwrite(O+K+'_normal.jpg',NM,[1,88])
j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(geo))],images=[dict(uri=K+'_color.jpg'),dict(uri=K+'_normal.jpg')],samplers=[{}],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],materials=[dict(name=K,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.9),normalTexture=dict(index=1))])
h=json.dumps(j,separators=(',',':')).encode();h+=b' '*((-len(h))%4);geo+=b'\0'*((-len(geo))%4);open(O+K+'.glb','wb').write(b'glTF'+(2).to_bytes(4,'little')+(28+len(h)+len(geo)).to_bytes(4,'little')+len(h).to_bytes(4,'little')+b'JSON'+h+len(geo).to_bytes(4,'little')+b'BIN\0'+geo)
json.dump(JT,open(O+'joints.json','w'));print(json.dumps(JT,separators=(',',':')))
