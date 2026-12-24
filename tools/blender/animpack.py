"""Usage: animpack.py <out dir> [<kit> <tile px> <Mesh>...]   (default animalkit 1365 Wolf Bear Stag; birds: birdkit 1024 bird_sparrow bird_robin bird_jay; owlkit 1024 Owl)
wolf, bear, stag rebuilt from the owner's originals (catdump -> hi3d_rebake2) -> models/animalkit.glb + _color.jpg + _normal.jpg. Same space as the old meshes, so the game's own
skinning (KIT.reskin) puts them on the old skeletons. python3 animpack.py <out dir>"""
import json,sys,numpy as np,cv2
OUT=sys.argv[1]+'/';K,T,NS=(sys.argv[2],int(sys.argv[3]),sys.argv[4:]) if len(sys.argv)>2 else ('animalkit',1365,['Wolf','Bear','Stag']);N_=len(NS);C=np.zeros((T,T*N_,3),np.uint8);NM=C.copy();geo=b'';acc=[];bv=[];meshes=[];nodes=[]
def dil(a,m):
    _,l=cv2.distanceTransformWithLabels((~m).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);ys,xs=np.nonzero(m);lut=np.zeros(l.max()+1,int);lut[l[ys,xs]]=np.arange(len(ys));k=lut[l];return a[ys[k],xs[k]]
def add(a,t):
    global geo
    geo+=b'\0'*(-len(geo)%4);bv.append(dict(buffer=0,byteOffset=len(geo),byteLength=a.nbytes,target=t));geo+=a.tobytes();return len(bv)-1
for i,n in enumerate(NS):
    a=cv2.imread(f'out/cat_{n}_albedo.png').astype(np.float32);nm=cv2.imread(f'out/cat_{n}_normal.png').astype(np.float32);ao=cv2.resize(cv2.imread(f'out/cat_{n}_ao.png',0),(2048,2048)).astype(np.float32)/255
    if nm.shape[0]!=2048:nm=cv2.resize(nm,(2048,2048))
    m=a.sum(2)>4;m2=cv2.erode(m.astype(np.uint8),np.ones((3,3),np.uint8))>0;ao[~m2]=1;a=dil((a*(1-.35*(1-ao))[...,None]).clip(0,255).astype(np.uint8),m2)
    x=nm/127.5-1;w=np.clip((x[...,:1]-.1)/.3,0,1);x=x*w+np.array([1,0,0],np.float32)*(1-w);x/=np.linalg.norm(x,axis=2,keepdims=True)+1e-6
    C[:,i*T:i*T+T]=cv2.resize(a,(T,T),interpolation=cv2.INTER_AREA);NM[:,i*T:i*T+T]=cv2.resize(((x+1)*127.5).round().clip(0,255).astype(np.uint8),(T,T),interpolation=cv2.INTER_AREA)
    Z=np.load(f'out/cat_{n}_lo.npz');P=Z['lo_p'].astype('<f4');uv=np.c_[(i+Z['lo_uv'][:,0].clip(.001,.999))/N_,Z['lo_uv'][:,1].clip(.001,.999)].astype('<f4');I=Z['lo_i'].astype('<u4');b=len(acc)
    acc+=[dict(bufferView=add(P,34962),componentType=5126,count=len(P),type='VEC3',min=P.min(0).tolist(),max=P.max(0).tolist()),dict(bufferView=add(Z['lo_n'].astype('<f4'),34962),componentType=5126,count=len(P),type='VEC3'),dict(bufferView=add(uv,34962),componentType=5126,count=len(P),type='VEC2'),dict(bufferView=add(I,34963),componentType=5125,count=len(I),type='SCALAR')]
    meshes.append(dict(name=n.lower(),primitives=[dict(attributes=dict(POSITION=b,NORMAL=b+1,TEXCOORD_0=b+2),indices=b+3,material=0)]));nodes.append(dict(name=n.lower(),mesh=i));print(n,len(I)//3,len(P),P.min(0).round(2),P.max(0).round(2))
cv2.imwrite(OUT+K+'_color.jpg',C,[1,91]);cv2.imwrite(OUT+K+'_normal.jpg',NM,[1,90]);geo+=b'\0'*(-len(geo)%4)
J=dict(asset=dict(version='2.0',generator='animpack'),scene=0,scenes=[dict(nodes=list(range(N_)))],nodes=nodes,meshes=meshes,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(geo))],images=[dict(uri=K+'_color.jpg'),dict(uri=K+'_normal.jpg')],samplers=[{}],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],materials=[dict(name=K,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.95),normalTexture=dict(index=1))])
j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(OUT+K+'.glb','wb').write(b'glTF'+np.array([2,28+len(j)+len(geo),len(j)],'<u4').tobytes()+b'JSON'+j+np.array([len(geo)],'<u4').tobytes()+b'BIN\0'+geo)
