"""rebuilt cats -> models/catkit.glb (skeleton data kept from the old file), catkit_color.jpg, catkit_normal.jpg. Then run tools/cat_skin.py"""
import json,sys,numpy as np,cv2
R='/home/claude/survival-/models/';d=open('old/catkit.glb','rb').read();k=int.from_bytes(d[12:16],'little');o=json.loads(d[20:20+k]);C=np.zeros((2048,3072,3),np.uint8);NM=C.copy();T=1024;geo=b'';acc=[];bv=[];meshes=[];nodes=[]
def dil(a,m):
    _,l=cv2.distanceTransformWithLabels((~m).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);ys,xs=np.nonzero(m);lut=np.zeros(l.max()+1,int);lut[l[ys,xs]]=np.arange(len(ys));k=lut[l];return a[ys[k],xs[k]]
def add(a,t):
    global geo
    geo+=b'\0'*(-len(geo)%4);bv.append(dict(buffer=0,byteOffset=len(geo),byteLength=a.nbytes,target=t));geo+=a.tobytes();return len(bv)-1
for i,nd in enumerate(o['nodes']):
    n=nd['name'];a=cv2.imread(f'out/cat_{n}_albedo.png').astype(np.float32);nm=cv2.imread(f'out/cat_{n}_normal.png').astype(np.float32);ao=cv2.resize(cv2.imread(f'out/cat_{n}_ao.png',0),(2048,2048)).astype(np.float32)/255
    m=a.sum(2)>4;m2=cv2.erode(m.astype(np.uint8),np.ones((3,3),np.uint8))>0;m=m2 if m2.any() else m;ao[~m]=1;a=dil((a*(1-.2*(1-ao))[...,None]).astype(np.uint8),m)
    x=nm/127.5-1;w=np.clip((x[...,:1]-.1)/.3,0,1);x=x*w+np.array([1,0,0],np.float32)*(1-w);x/=np.linalg.norm(x,axis=2,keepdims=True)+1e-6
    c,r=i%3,i//3;C[r*T:r*T+T,c*T:c*T+T]=cv2.resize(a,(T,T),interpolation=cv2.INTER_AREA);NM[r*T:r*T+T,c*T:c*T+T]=((x+1)*127.5).round().clip(0,255).astype(np.uint8)
    Z=np.load(f'out/cat_{n}_lo.npz');P=Z['lo_p'].astype('<f4');P[:,1]-=P[:,1].min();uv=np.c_[(c+Z['lo_uv'][:,0].clip(.001,.999))/3,(r+Z['lo_uv'][:,1].clip(.001,.999))/2].astype('<f4');I=Z['lo_i'].astype('<u4');b=len(acc)
    acc+=[dict(bufferView=add(P,34962),componentType=5126,count=len(P),type='VEC3',min=P.min(0).tolist(),max=P.max(0).tolist()),dict(bufferView=add(Z['lo_n'].astype('<f4'),34962),componentType=5126,count=len(P),type='VEC3'),dict(bufferView=add(uv,34962),componentType=5126,count=len(P),type='VEC2'),dict(bufferView=add(I,34963),componentType=5125,count=len(I),type='SCALAR')]
    meshes.append(dict(name=o['meshes'][nd['mesh']]['name'],primitives=[dict(attributes=dict(POSITION=b,NORMAL=b+1,TEXCOORD_0=b+2),indices=b+3,material=0)]));nodes.append(dict(nd,mesh=i));print(n,len(I)//3,P.max(0).round(3))
cv2.imwrite(R+'catkit_color.jpg',C,[1,91]);cv2.imwrite(R+'catkit_normal.jpg',NM,[1,91]);geo+=b'\0'*(-len(geo)%4)
J=dict(asset=dict(version='2.0',generator='catpack'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(geo))],images=[dict(uri='catkit_color.jpg'),dict(uri='catkit_normal.jpg')],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],materials=[dict(name='cat',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),normalTexture=dict(index=1))])
j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(R+'catkit.glb','wb').write(b'glTF'+np.array([2,28+len(j)+len(geo),len(j)],'<u4').tobytes()+b'JSON'+j+np.array([len(geo)],'<u4').tobytes()+b'BIN\0'+geo)
