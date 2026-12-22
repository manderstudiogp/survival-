"""Pack rebaked props into one atlas with big tiles. python3 repack.py <kit> <cols> <ao>"""
import sys,json,numpy as np,cv2
kit,COLS,AO=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]);R='/home/claude/survival-/models/'
names=[i['name'] for i in json.load(open('/mnt/user-data/uploads/props/propitems.json'))[kit]];rows=-(-len(names)//COLS);S=4096
tx,ty=S//COLS,S//COLS
ty=S//rows
C=np.zeros((S,S,3),np.uint8);C[:]=(80,90,90);NM=np.zeros((S//2,S//2,3),np.uint8);NM[:]=(255,128,128)
def dil(a,m):
    # every empty texel takes the nearest baked colour, so far-away mips never mix in black
    d,l=cv2.distanceTransformWithLabels((~m).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);ys,xs=np.nonzero(m);lut=np.zeros(l.max()+1,int);lut[l[ys,xs]]=np.arange(len(ys));k=lut[l];return a[ys[k],xs[k]]
geo=b'';acc=[];bv=[];meshes=[];nodes=[]
def add(a,t):
    global geo
    geo+=b'\0'*((-len(geo))%4);bv.append(dict(buffer=0,byteOffset=len(geo),byteLength=a.nbytes,target=t));geo+=a.tobytes();return len(bv)-1
for k,n in enumerate(names):
    c,r=k%COLS,k//COLS;a=cv2.imread(n+'_albedo.png').astype(np.float32);nm=cv2.imread(n+'_normal.png');ao=cv2.imread(n+'_ao.png',0).astype(np.float32)/255
    m=a.sum(2)>4;ao=cv2.resize(ao,(a.shape[1],a.shape[0]));ao[~m]=1;a=a*(1-AO*(1-ao))[...,None];a=dil(a.clip(0,255).astype(np.uint8),m)
    C[r*ty:(r+1)*ty,c*tx:(c+1)*tx]=cv2.resize(a,(tx,ty),interpolation=cv2.INTER_AREA);h=(ty//2,tx//2);mm=nm.sum(2)>4;nm=dil(nm,mm);NM[r*h[0]:(r+1)*h[0],c*h[1]:(c+1)*h[1]]=cv2.resize(nm,(h[1],h[0]),interpolation=cv2.INTER_AREA)
    Z=np.load(n+'_lo.npz')
    for pre,suf in(('lo_',''),('far_','_far')):
        P,N,U,I=[Z[pre+q] for q in('p','n','uv','i')];uv=np.c_[(c+U[:,0].clip(0,1))*tx/S,(r+U[:,1].clip(0,1))*ty/S].astype('<f4');P=P.astype('<f4');b=len(acc)
        acc+=[dict(bufferView=add(P,34962),componentType=5126,count=len(P),type='VEC3',min=P.min(0).tolist(),max=P.max(0).tolist()),dict(bufferView=add(N.astype('<f4'),34962),componentType=5126,count=len(P),type='VEC3'),dict(bufferView=add(uv,34962),componentType=5126,count=len(P),type='VEC2'),dict(bufferView=add(I.astype('<u4'),34963),componentType=5125,count=len(I),type='SCALAR')]
        meshes.append(dict(name=n+suf,primitives=[dict(attributes=dict(POSITION=b,NORMAL=b+1,TEXCOORD_0=b+2),indices=b+3,material=0)]));nodes.append(dict(name=n+suf,mesh=len(meshes)-1))
    print(n,P.min(0).round(2),P.max(0).round(2))
cv2.imwrite(R+kit+'_color.jpg',C,[cv2.IMWRITE_JPEG_QUALITY,90]);cv2.imwrite(R+kit+'_normal.jpg',NM,[cv2.IMWRITE_JPEG_QUALITY,90])
J=dict(asset=dict(version='2.0',generator='Paperland repack'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(geo))],images=[dict(uri=kit+'_color.jpg'),dict(uri=kit+'_normal.jpg')],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],materials=[dict(name=kit,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),normalTexture=dict(index=1),doubleSided=True)])
j=json.dumps(J,separators=(',',':')).encode();j+=b' '*((-len(j))%4);geo+=b'\0'*((-len(geo))%4);L=28+len(j)+len(geo)
open(R+kit+'.glb','wb').write(b'glTF'+np.array([2,L,len(j)],'<u4').tobytes()+b'JSON'+j+np.array([len(geo)],'<u4').tobytes()+b'BIN\0'+geo);print(kit,L//1024,'KB')
