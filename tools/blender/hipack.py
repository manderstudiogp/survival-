"""rebaked pieces -> <kit>.glb + _color.jpg + _normal.jpg.  python3 -I hipack.py <out> <kit> <cols> <tile px> <prefix> <src prefix> name[:yaw[:scale]]...   piece turned (degrees) so its front looks to +z"""
import sys,json,numpy as np,cv2
B='/home/claude/bake/';O,K,COLS,S,PX,SP=sys.argv[1]+'/',sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6];N=sys.argv[7:];
SL=[];BIG=[n for n in N if '@' not in n];HF=[n.replace('@','') for n in N if '@' in n];N=BIG+HF
for i in range(len(BIG)):SL.append((i%COLS*S,i//COLS*S,S))
for i in range(len(HF)):k=len(BIG)+i//4;SL.append((k%COLS*S+i%4%2*S//2,k//COLS*S+i%4//2*S//2,S//2))
RW=-(-(len(BIG)+-(-len(HF)//4))//COLS);W_,H_=COLS*S,RW*S;OFF={}
C=np.zeros((S*RW,COLS*S,3),np.uint8);NM=np.zeros((S*RW//2,COLS*S//2,3),np.uint8);geo=b'';acc=[];bv=[];meshes=[];nodes=[]
def dil(a,m):
    d,l=cv2.distanceTransformWithLabels((~m).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);ys,xs=np.nonzero(m);t=np.zeros(l.max()+1,int);t[l[ys,xs]]=np.arange(len(ys));k=t[l];return a[ys[k],xs[k]]
def add(a,t):
    global geo
    geo+=b'\0'*((-len(geo))%4);bv.append(dict(buffer=0,byteOffset=len(geo),byteLength=a.nbytes,target=t));geo+=a.tobytes();return len(bv)-1
for q,n in enumerate(N):
    n,*r=n.split(':');yaw=np.radians(float(r[0])) if r else 0;sc=float(r[1]) if len(r)>1 else 1
    p=f'{B}out/{SP}{n}';al=cv2.imread(p+'_albedo.png');s0=al.shape[0];nm=cv2.imread(p+'_normal.png');ao=cv2.imread(p+'_ao.png',0);Z=np.load(p+'_lo.npz');h=nm.shape[0]
    cov=np.zeros((s0,s0),np.uint8);[cv2.fillConvexPoly(cov,t,255,shift=4) for t in (Z['lo_uv'][Z['lo_i'].reshape(-1,3)]*s0*16).round().astype(np.int32)]
    c2=cv2.resize(cov,(h,h),interpolation=cv2.INTER_NEAREST)>0;al=dil(al,cov>0);nm=dil(nm,c2);a=cv2.resize(cv2.GaussianBlur(dil(ao,c2),(0,0),1.2),(s0,s0)).astype(np.float32)/255
    al=np.clip(al*(.78+.22*np.minimum(1,a*1.15))[...,None],0,255).astype(np.uint8);x,y,s_=SL[q];C[y:y+s_,x:x+s_]=cv2.resize(al,(s_,s_),interpolation=cv2.INTER_AREA);h_=s_//2;NM[y//2:y//2+h_,x//2:x//2+h_]=cv2.resize(nm,(h_,h_),interpolation=cv2.INTER_AREA)
    c,s=np.cos(yaw),np.sin(yaw);R=lambda v:np.c_[v[:,0]*c+v[:,2]*s,v[:,1],-v[:,0]*s+v[:,2]*c]
    L=R(Z['lo_p']);off=np.array([(L[:,0].min()+L[:,0].max())/2,0,(L[:,2].min()+L[:,2].max())/2])
    base=n[:-2] if n[-2:] in('_L','_F','_M') else n;off=OFF.setdefault(base,off);n=base;own={'_L':'_mid','_F':'_far','_M':'_lite'}.get(sys.modules and N[q].split(':')[0][-2:],'')
    for suf in(('lo','lite','far') if not own and not any(m.startswith(base+'_F') for m in N) else ('lo',)):
        if suf+'_p' not in Z.files:continue
        P=((R(Z[suf+'_p'])-off)*sc).astype(np.float32);Q=R(Z[suf+'_n']).astype(np.float32);U=Z[suf+'_uv'];U=np.c_[(U[:,0]*s_+x)/W_,(U[:,1]*s_+y)/H_];U=U.astype(np.float32);I=Z[suf+'_i'].astype(np.uint16 if len(P)<65535 else np.uint32);A=[]
        acc.append(dict(bufferView=add(P,34962),componentType=5126,count=len(P),type='VEC3',min=P.min(0).tolist(),max=P.max(0).tolist()));A.append(len(acc)-1)
        for a_,ty in((Q,'VEC3'),(U,'VEC2')):acc.append(dict(bufferView=add(a_,34962),componentType=5126,count=len(P),type=ty));A.append(len(acc)-1)
        acc.append(dict(bufferView=add(I,34963),componentType=5123 if I.dtype==np.uint16 else 5125,count=I.size,type='SCALAR'));nam=PX+n+(own if suf=='lo' else '_'+suf);nodes.append(dict(mesh=len(meshes),name=nam));meshes.append(dict(name=nam,primitives=[dict(attributes=dict(POSITION=A[0],NORMAL=A[1],TEXCOORD_0=A[2]),indices=len(acc)-1,material=0)]))
        if suf=='lo':print(n,I.size//3,P.min(0).round(2),P.max(0).round(2))
cv2.imwrite(O+K+'_color.jpg',C,[1,88]);cv2.imwrite(O+K+'_normal.jpg',NM,[1,85])
j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(geo))],images=[dict(uri=K+'_color.jpg'),dict(uri=K+'_normal.jpg')],samplers=[{}],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],materials=[dict(name=K,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.9),normalTexture=dict(index=1))])
h=json.dumps(j,separators=(',',':')).encode();h+=b' '*((-len(h))%4);geo+=b'\0'*((-len(geo))%4);open(O+K+'.glb','wb').write(b'glTF'+(2).to_bytes(4,'little')+(28+len(h)+len(geo)).to_bytes(4,'little')+len(h).to_bytes(4,'little')+b'JSON'+h+len(geo).to_bytes(4,'little')+b'BIN\0'+geo)
