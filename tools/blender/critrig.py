"""Dec 26 k: critkit.glb: the owner's fox and raccoon (models/anikit) with a real skeleton. Their legs are put straight under them (they were modelled mid-step), the body is centred, and every corner
gets up to 4 bones. The bones are the game's own four-legged rig (buildQuad: wolf clips for the fox, bear clips for the raccoon), so the joints below are written into the kit as `fit`.
python3 critrig.py models/anikit.glb <out dir>"""
import sys,json,struct,numpy as np
sys.path.insert(0,__file__.rsplit('/',1)[0]);from packglb import rd,arr
j,b=rd(sys.argv[1]);O=sys.argv[2]+'/critkit.glb'
def mesh(n):
    p=[m for m in j['meshes'] if m['name']==n][0]['primitives'][0];q=p['extras']['q'];g=lambda k:arr(j,b,p['attributes'][k]).astype(float)
    def dq(k):
        x=g(k);s=q.get(k)
        if s:c=len(s)//2;x=x[:,:c]*np.array(s[c:])+np.array(s[:c])
        return x
    return dq('POSITION'),dq('NORMAL'),dq('TEXCOORD_0'),g('_SK'),arr(j,b,p['indices']).ravel().reshape(-1,3).astype(np.int64),p.get('material',0)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
FIT={'fox':dict(hip=[0,.52,-.28],sh=[0,.52,.05],fsh=[.115,.40,.075],fknee=[.115,.20,.085],fpaw=[.115,.01,.135],hhip=[.115,.42,-.27],hknee=[.115,.19,-.355],hpaw=[.115,.01,-.27],neck=[0,.60,.12],head=[0,.69,.20],nose=[0,.60,.47],jaw=[0,.60,.27],jawTip=[0,.56,.43],
        ear=[.13,.80,.17],earTip=[.19,.93,.18],tail=[[0,.52,-.40],[0,.42,-.49],[0,.33,-.57],[0,.25,-.69]],s=1.15),
     'raccoon':dict(hip=[0,.31,-.17],sh=[0,.31,.05],fsh=[.10,.235,.07],fknee=[.10,.11,.075],fpaw=[.10,.01,.13],hhip=[.10,.23,-.16],hknee=[.10,.09,-.21],hpaw=[.10,.01,-.13],neck=[0,.36,.11],head=[0,.39,.18],nose=[0,.33,.37],jaw=[0,.34,.22],jawTip=[0,.31,.33],
        ear=[.10,.46,.20],earTip=[.14,.54,.21],tail=[[0,.29,-.27],[0,.22,-.34],[0,.17,-.40],[0,.13,-.48]],s=.8)}
JO={'fox':[[-0.17,0.4,0.09],[0.07,0.4,0.09],[-0.14,0.43,-0.31],[0.1,0.43,-0.31]],'raccoon':[[-0.13,0.24,0.05],[0.05,0.24,0.05],[-0.11,0.25,-0.19],[0.07,0.25,-0.19]]}
BN=['pelvis','chest','neck','head','jaw','earL','earR','tail1','tail2','tail3','flU','flL','frU','frL','hlU','hlL','hrU','hrL']
out=b'';bv=[];ac=[];ms=[]
def add(a,ct,ty,tg=None,mm=False):
    global out
    out+=b'\0'*(-len(out)%4);bv.append(dict(buffer=0,byteOffset=len(out),byteLength=a.nbytes,**({'target':tg} if tg else {})));out+=a.tobytes();e=dict(bufferView=len(bv)-1,componentType=ct,count=len(a),type=ty)
    if mm:e['min']=a.min(0).tolist();e['max']=a.max(0).tolist()
    ac.append(e);return len(ac)-1
for n,F in FIT.items():
    P,N,T,K,I,mt=mesh(n);bn=K[:,0].round().astype(int);w=K[:,1]
    # weights of the old rig, spread over the skin a little so the leg turn has no creases
    u,inv=np.unique(P.round(4),axis=0,return_inverse=True);inv=inv.ravel();m=len(u)
    from scipy.sparse import coo_matrix
    E=np.r_[I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]];E=inv[E];E=E[E[:,0]!=E[:,1]];A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(m,m)).tocsr();A.data[:]=1;dg=np.asarray(A.sum(1)).ravel()[:,None]
    def per(x):y=np.zeros((m,)+x.shape[1:]);np.maximum.at(y,inv,x);return y
    LW=np.zeros((m,4))
    for k in range(4):LW[:,k]=per(np.where(bn==k+1,w,0.))
    Q=u.copy();NN=np.zeros((m,3));np.add.at(NN,inv,N);NN/=np.linalg.norm(NN,axis=1)[:,None]+1e-9
    side={}
    for k in range(4):   # each leg: turn it so that the paw stands under the shoulder or hip, and square it up sideways
        s=-1 if JO[n][k][0]<0 else 1;fr=k<2;h=np.array(JO[n][k]);paw=(LW[:,k]>.5)&(u[:,1]<.06);c=u[paw].mean(0);tz=F['fpaw' if fr else 'hpaw'][2]-(.02 if fr else 0);a=np.arctan2(tz-c[2],h[1]-c[1])*1.0
        q=u-h;ca,sa=np.cos(-a),np.sin(-a);y=q[:,1]*ca-q[:,2]*sa;z=q[:,1]*sa+q[:,2]*ca;wk=LW[:,k:k+1];R=np.c_[q[:,0],y,z]+h
        R[:,0]+=(s*F['fpaw'][0]-c[0]);nr=np.c_[NN[:,0],NN[:,1]*ca-NN[:,2]*sa,NN[:,1]*sa+NN[:,2]*ca];Q=Q*(1-wk)+R*wk;NN=NN*(1-wk)+nr*wk;print(n,k,'side',s,'paw',c.round(3),'turn',round(float(np.degrees(a)),1))
    # head and body in the middle
    for z0,z1,ys in((-.9,-.05,.1),(.12,.6,.3)):
        sel=(Q[:,2]>z0)&(Q[:,2]<z1)&(LW.max(1)<.1)&(Q[:,1]>ys);cx=(Q[sel,0].min()+Q[sel,0].max())/2;f=(ss(.05,.18,Q[:,2]) if z0>0 else 1-ss(-.05,.05,Q[:,2]))*(1-LW.max(1));Q[:,0]-=cx*f;print(n,'centre',round(float(cx),3))
    for k in range(4):
        h=JO[n][k][1];L=LW[:,k]>.5;y0=np.percentile(Q[L,1],1);Q[:,1]-=y0*np.clip(1-Q[:,1]/h,0,1.2)*LW[:,k]
    # bones as lines; corners of a leg only listen to that leg and the body, ears and tail likewise
    g=F;mr=lambda p:[-p[0],p[1],p[2]];t=g['tail'];S={'pelvis':(g['hip'],g['sh']),'chest':(g['sh'],g['neck']),'neck':(g['neck'],g['head']),'head':(g['head'],g['nose']),'jaw':(g['jaw'],g['jawTip']),'earL':(g['ear'],g['earTip']),'earR':(mr(g['ear']),mr(g['earTip'])),'tail1':(t[0],t[1]),'tail2':(t[1],t[2]),'tail3':(t[2],t[3])}
    for nn,sg in(('l',1),('r',-1)):
        f=(lambda p:p) if sg>0 else mr
        S['f'+nn+'U']=(f(g['fsh']),f(g['fknee']));S['f'+nn+'L']=(f(g['fknee']),f(g['fpaw']));S['h'+nn+'U']=(f(g['hhip']),f(g['hknee']));S['h'+nn+'L']=(f(g['hknee']),f(g['hpaw']))
    D=np.zeros((m,len(BN)))
    for i,k in enumerate(BN):
        a0,b0=map(np.array,S[k]);ab=b0-a0;tt=np.clip(((Q-a0)@ab)/(ab@ab),0,1);D[:,i]=np.linalg.norm(Q-a0-tt[:,None]*ab,axis=1)
    big=9.;leg=LW.max(1);which=LW.argmax(1);tl=per(np.where(bn==5,w,0.));hd=per(np.where(bn==6,w,0.))
    for k,(U,Lw,s_) in enumerate((('frU','frL',-1),('flU','flL',1),('hrU','hrL',-1),('hlU','hlL',1))):
        own=(which==k)&(leg>.08);o=~own
        for q in(U,Lw):D[o,BN.index(q)]+=big
        D[own&(leg>.55),BN.index('pelvis')]+=.25;D[own&(leg>.55),BN.index('chest')]+=.25
        for q in('tail1','tail2','tail3','head','neck','jaw'):D[own,BN.index(q)]+=big
    for q in('tail1','tail2','tail3'):D[tl<.12,BN.index(q)]+=big
    for q in('pelvis','chest'):D[tl>.75,BN.index(q)]+=big
    for q in('head','jaw','earL','earR'):D[hd<.15,BN.index(q)]+=big
    for q in('pelvis','chest'):D[hd>.7,BN.index(q)]+=big
    for q,sg in(('earL',1),('earR',-1)):D[(Q[:,0]*sg<.03)|(Q[:,1]<F['ear'][1]-.02),BN.index(q)]+=big
    D[:,BN.index('jaw')]+=np.where((Q[:,1]<F['jaw'][1]-.0)&(Q[:,2]>F['jaw'][2]),0,big)
    kk=.030*F['s'];W=np.exp(-(D-D.min(1)[:,None])/kk);W/=W.sum(1)[:,None]
    for _ in range(9):W=W*.45+.55*(A@W)/dg
    o=np.argsort(-W,1)[:,:4];V=np.take_along_axis(W,o,1);V/=V.sum(1)[:,None];B8=np.round(V*255).astype(int);B8[:,0]+=255-B8.sum(1)
    pos=Q[inv].astype('<f4');nor=(NN/np.linalg.norm(NN,axis=1)[:,None])[inv].astype('<f4');at=dict(POSITION=add(pos,5126,'VEC3',34962,True),NORMAL=add(nor,5126,'VEC3',34962),TEXCOORD_0=add(T.astype('<f4'),5126,'VEC2',34962),_SI=add(o[inv].astype('u1'),5121,'VEC4',34962),_SW=add(B8[inv].astype('u1'),5121,'VEC4',34962))
    ms.append(dict(name=n,primitives=[dict(attributes=at,indices=add(I.ravel().astype('<u2'),5123,'SCALAR',34963),material=0,extras=dict(crit=dict(fit=F,bones=BN)))]));print(n,len(pos),len(I),pos.min(0),pos.max(0))
J=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(ms))))],nodes=[dict(name=m['name'],mesh=i) for i,m in enumerate(ms)],meshes=ms,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(out))],materials=[dict(name='crit')])
h=json.dumps(J,separators=(',',':')).encode();h+=b' '*(-len(h)%4);out+=b'\0'*(-len(out)%4);open(O,'wb').write(b'glTF'+struct.pack('<II',2,28+len(h)+len(out))+struct.pack('<I',len(h))+b'JSON'+h+struct.pack('<I',len(out))+b'BIN\0'+out)
