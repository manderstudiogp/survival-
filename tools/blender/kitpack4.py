"""Dec 24: rebaked pieces -> <kit>.glb + _color.jpg + _normal.jpg. python3 -I kitpack4.py <out dir> <kit> <cols> <tile px> <scale> <prefix> <name>...   (names = out/<kit>_<name>_*)
extras.lights on each mesh = middle of its pale glass / flame, for the lamps"""
import sys,json,numpy as np,cv2
from scipy.cluster.hierarchy import fclusterdata
B='/home/claude/bake/';O,K,COLS,S,SC,PX=sys.argv[1]+'/',sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]),sys.argv[6];N=sys.argv[7:];RW=-(-len(N)//COLS);H=S*RW
C=np.zeros((H,COLS*S,3),np.uint8);NM=np.zeros((H//2,COLS*S//2,3),np.uint8);geo=b'';acc=[];bv=[];meshes=[];nodes=[]
def dil(a,m):
    d,l=cv2.distanceTransformWithLabels((~m).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);ys,xs=np.nonzero(m);t=np.zeros(l.max()+1,int);t[l[ys,xs]]=np.arange(len(ys));k=t[l];return a[ys[k],xs[k]]
def add(a,t):
    global geo
    geo+=b'\0'*((-len(geo))%4);bv.append(dict(buffer=0,byteOffset=len(geo),byteLength=a.nbytes,target=t));geo+=a.tobytes();return len(bv)-1
for q,n in enumerate(N):
    p=f'{B}out/{K}_{n}';al=cv2.imread(p+'_albedo.png');s0=al.shape[0];nm=cv2.imread(p+'_normal.png');ao=cv2.imread(p+'_ao.png',0);Z=np.load(p+'_lo.npz');h=nm.shape[0]
    cov=np.zeros((s0,s0),np.uint8);[cv2.fillConvexPoly(cov,t,255,shift=4) for t in (Z['lo_uv'][Z['lo_i'].reshape(-1,3)]*s0*16).round().astype(np.int32)]
    c2=cv2.resize(cov,(h,h),interpolation=cv2.INTER_NEAREST)>0;al=dil(al,(cov>0)&(al.max(2)>14));nm=dil(nm,c2);a=cv2.resize(cv2.GaussianBlur(dil(ao,c2),(0,0),1.2),(s0,s0)).astype(np.float32)/255
    al=np.clip(al*(.62+.38*np.minimum(1,a*1.15))[...,None],0,255).astype(np.uint8);x,y=q%COLS,q//COLS;C[y*S:(y+1)*S,x*S:(x+1)*S]=cv2.resize(al,(S,S),interpolation=cv2.INTER_AREA);NM[y*S//2:(y+1)*S//2,x*S//2:(x+1)*S//2]=cv2.resize(nm,(S//2,S//2),interpolation=cv2.INTER_AREA)
    U=Z['lo_uv'];px=(U*s0).astype(int).clip(0,s0-1);c=al[px[:,1],px[:,0]].astype(float)[:,::-1]/255;hot=(c[:,0]>.62)&(c[:,1]>.5)&(c[:,2]<c[:,0]*.86)&(c[:,2]>.3) if K=='walllamp' else np.zeros(len(c),bool);L=[]
    if n=='torch':hot=(c[:,0]>.85)&(c[:,1]>.45)&(c[:,2]<.5)
    if hot.sum()>8:
        P=Z['lo_p'][hot]*SC;g=fclusterdata(P,.07 if n=='lanterns' else .12,'distance');L=sorted(([*P[g==k].mean(0).round(3).tolist(),int((g==k).sum())] for k in set(g)),key=lambda t:-t[3])[:8 if n=='lanterns' else 2]
    print(n,L)
    for suf in('lo','far'):
        P=(Z[suf+'_p']*SC).astype(np.float32);NN=Z[suf+'_n'].astype(np.float32);U=Z[suf+'_uv'];U=np.c_[(U[:,0]+x)/COLS,(U[:,1]+y)/RW].astype(np.float32);I=Z[suf+'_i'].astype(np.uint16 if len(P)<65535 else np.uint32);A=[]
        for a_,ty in((P,'VEC3'),(NN,'VEC3'),(U,'VEC2')):acc.append(dict(bufferView=add(a_,34962),componentType=5126,count=len(a_),type=ty,**(dict(min=a_.min(0).tolist(),max=a_.max(0).tolist()) if a_ is P else {})));A.append(len(acc)-1)
        acc.append(dict(bufferView=add(I,34963),componentType=5123 if I.dtype==np.uint16 else 5125,count=I.size,type='SCALAR'));nam=PX+n+('' if suf=='lo' else '_far');m=dict(name=nam,primitives=[dict(attributes=dict(POSITION=A[0],NORMAL=A[1],TEXCOORD_0=A[2]),indices=len(acc)-1,material=0)])
        print('  ',nam,I.size//3,P.min(0).round(2),P.max(0).round(2));nodes.append(dict(mesh=len(meshes),name=nam));meshes.append(m)
cv2.imwrite(O+K+'_color.jpg',C,[1,88]);cv2.imwrite(O+K+'_normal.jpg',NM,[1,88])
j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(geo))],images=[dict(uri=K+'_color.jpg'),dict(uri=K+'_normal.jpg')],samplers=[{}],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],materials=[dict(name=K,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.9),normalTexture=dict(index=1))])
h=json.dumps(j,separators=(',',':')).encode();h+=b' '*((-len(h))%4);geo+=b'\0'*((-len(geo))%4);open(O+K+'.glb','wb').write(b'glTF'+(2).to_bytes(4,'little')+(28+len(h)+len(geo)).to_bytes(4,'little')+len(h).to_bytes(4,'little')+b'JSON'+h+len(geo).to_bytes(4,'little')+b'BIN\0'+geo)
