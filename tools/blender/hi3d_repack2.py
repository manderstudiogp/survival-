"""Pack rebaked props into one atlas with big tiles. python3 repack2.py <kit> <cols> <ao> <atlas px>   (names from jobs.json; trees also get _xfar and leaf cards)"""
import sys,json,numpy as np,cv2
kit,COLS,AO=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]);R='/home/claude/survival-/models/'
S=int(sys.argv[4]);JB=[(n,p) for k,n,p in json.load(open('jobs.json')) if k==kit];rows=-(-len(JB)//COLS);tx,ty=S//COLS,S//rows
C=np.zeros((S,S,3),np.uint8);C[:]=(80,90,90);NM=np.zeros((S//2,S//2,3),np.uint8);NM[:]=(255,128,128)
def dil(a,m):
    # every empty texel takes the nearest baked colour, so far-away mips never mix in black
    d,l=cv2.distanceTransformWithLabels((~m).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);ys,xs=np.nonzero(m);lut=np.zeros(l.max()+1,int);lut[l[ys,xs]]=np.arange(len(ys));k=lut[l];return a[ys[k],xs[k]]
sys.path.insert(0,'/home/claude/survival-/tools');CATS={i['name']:i['cat'] for q in json.load(open('/home/claude/survival-/tools/cfg/treekit.json'))['sheets'] for i in q['items']};AUT={k for k,v in CATS.items() if v=='autumn'} if kit=='treekit' else ()
_d=open('old/'+kit+'.glb','rb').read();_k=int.from_bytes(_d[12:16],'little');_j=json.loads(_d[20:20+_k]);OLD={m['name']:_j['accessors'][m['primitives'][0]['attributes']['POSITION']] for m in _j['meshes']}
geo=b'';acc=[];bv=[];meshes=[];nodes=[]
def add(a,t):
    global geo
    geo+=b'\0'*((-len(geo))%4);bv.append(dict(buffer=0,byteOffset=len(geo),byteLength=a.nbytes,target=t));geo+=a.tobytes();return len(bv)-1
FL=[]
for k,(n,src) in enumerate(JB):
    c,r=k%COLS,k//COLS;a=cv2.imread('out/'+src+'_albedo.png').astype(np.float32);nm=cv2.imread('out/'+src+'_normal.png');ao=cv2.imread('out/'+src+'_ao.png',0).astype(np.float32)/255
    m=a.sum(2)>4;m=cv2.erode(m.astype(np.uint8),np.ones((3,3),np.uint8),iterations=2)>0;m=m|(n=='fence_wire');a=np.maximum(a,(30,29,28)) if n=='fence_wire' else a;ao=cv2.resize(ao,(a.shape[1],a.shape[0]));ao[~m]=1;a=a*((1-AO*(1-ao))*(1.08 if n in AUT else 1))[...,None];a=dil(a.clip(0,255).astype(np.uint8),m)
    PT={'plantkit':(78,36),'cliffkit':(78,36),'buildkit':(58,26),'treekit':(34,20)}.get(kit) if n not in('roof_tarpaper','fence_wire','snag_burnt') else None
    if kit in('furnkit','cabinkit') and n in('stool','chair','side_table','table_lantern'):PT=(52,24)
    if PT:   # the sheet itself has unpainted black patches on many leaves: take the nearest painted colour there
        v=a.max(2).astype(np.float32);g=v>PT[0]
        if g.any():fl=cv2.GaussianBlur(dil(a,g),(0,0),3).astype(np.float32);w=np.clip((PT[0]-v)/PT[1],0,1)[...,None];a=(a*(1-w)+fl*.92*w).clip(0,255).astype(np.uint8)
    C[r*ty:(r+1)*ty,c*tx:(c+1)*tx]=cv2.resize(a,(tx,ty),interpolation=cv2.INTER_AREA);h=(ty//2,tx//2);mm=cv2.resize(m.astype(np.uint8),(nm.shape[1],nm.shape[0]),interpolation=cv2.INTER_NEAREST)>0;nm=dil(nm,mm);NM[r*h[0]:(r+1)*h[0],c*h[1]:(c+1)*h[1]]=cv2.resize(nm,(h[1],h[0]),interpolation=cv2.INTER_AREA)
    Z=np.load('out/'+src+'_lo.npz')
    Z=dict(Z)
    if n=='table_lantern' or n.startswith('snag'):   # loose specks and twigs that hang in the air
        from scipy.spatial import cKDTree
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components as cc
        for pre in('lo_','far_','lite_'):
            if pre+'p' not in Z:continue
            P,I=Z[pre+'p'],Z[pre+'i'].reshape(-1,3);e=np.r_[cKDTree(P).query_pairs(.02 if kit!='treekit' else .06,output_type='ndarray'),I[:,:2],I[:,1:]];nc,L=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(P),)*2),directed=False);big=np.bincount(L).argmax();I=I[L[I[:,0]]==big];u,v=np.unique(I,return_inverse=True)
            for q in('p','n','uv'):Z[pre+q]=Z[pre+q][u]
            Z[pre+'i']=v.ravel()
    for pre,suf in(('lo_',''),('far_','_far'),('xfar_','_xfar'),('lite_','_lite')):
        if pre+'p' not in Z or (pre=='far_' and n+'_far' not in OLD):continue
        P,N,U,I=[Z[pre+q] for q in('p','n','uv','i')];uv=np.c_[(c+U[:,0].clip(0,1))*tx/S,(r+U[:,1].clip(0,1))*ty/S].astype('<f4');P=P.astype('<f4');b=len(acc)
        acc+=[dict(bufferView=add(P,34962),componentType=5126,count=len(P),type='VEC3',min=P.min(0).tolist(),max=P.max(0).tolist()),dict(bufferView=add(N.astype('<f4'),34962),componentType=5126,count=len(P),type='VEC3'),dict(bufferView=add(uv,34962),componentType=5126,count=len(P),type='VEC2'),dict(bufferView=add(I.astype('<u4'),34963),componentType=5125,count=len(I),type='SCALAR')]
        if suf=='' and kit=='treekit' and CATS.get(n,'dead')!='dead':FL.append((n,P,N,uv,I))
        meshes.append(dict(name=n+suf,primitives=[dict(attributes=dict(POSITION=b,NORMAL=b+1,TEXCOORD_0=b+2),indices=b+3,material=0)]));nodes.append(dict(name=n+suf,mesh=len(meshes)-1))
if FL:
    from blender_kit_pack import fluff_cards
    from PIL import Image
    im=Image.fromarray(C[:,:,::-1])
    for q,(n,P,N,uv,I) in enumerate(FL):
        cp,cn,cu,cc,ci=fluff_cards(P,N,uv,I,im,0,0,1.0,CATS[n],q+1);b=len(acc)
        acc+=[dict(bufferView=add(cp,34962),componentType=5126,count=len(cp),type='VEC3',min=cp.min(0).tolist(),max=cp.max(0).tolist())]+[dict(bufferView=add(x,34962),componentType=5126,count=len(cp),type=t) for x,t in((cn,'VEC3'),(cu,'VEC2'),(cc.astype('<f4'),'VEC3'))]+[dict(bufferView=add(ci,34963),componentType=5125,count=len(ci),type='SCALAR')]
        meshes.append(dict(name=n+'_fluff',primitives=[dict(attributes=dict(POSITION=b,NORMAL=b+1,TEXCOORD_0=b+2,COLOR_0=b+3),indices=b+4,material=1)]));nodes.append(dict(name=n+'_fluff',mesh=len(meshes)-1))
new={m['name']:acc[m['primitives'][0]['attributes']['POSITION']] for m in meshes};print('missing',set(OLD)-set(new),'extra',set(new)-set(OLD))
for n in new:
    if n in OLD and not n.endswith(('far','fluff')):
        e=max(abs(a-b) for q in('min','max') for a,b in zip(new[n][q],OLD[n][q]))
        if e>.05*max(b-a for a,b in zip(OLD[n]['min'],OLD[n]['max'])):print('  box differs',n,round(e,3),OLD[n]['min'],OLD[n]['max'],new[n]['min'],new[n]['max'])
cv2.imwrite(R+kit+'_color.jpg',C,[cv2.IMWRITE_JPEG_QUALITY,90]);cv2.imwrite(R+kit+'_normal.jpg',NM,[cv2.IMWRITE_JPEG_QUALITY,90])
J=dict(asset=dict(version='2.0',generator='Paperland repack'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(geo))],images=[dict(uri=kit+'_color.jpg'),dict(uri=kit+'_normal.jpg')],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],materials=[dict(name=kit,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),normalTexture=dict(index=1),doubleSided=True)])
if FL:J['images'].append(dict(uri=kit+'_leaf.png'));J['textures'].append(dict(source=2,sampler=0));J['materials'].append(dict(name=kit+'_leaf',pbrMetallicRoughness=dict(baseColorTexture=dict(index=2),metallicFactor=0,roughnessFactor=1),alphaMode='MASK',alphaCutoff=.5,doubleSided=True))
j=json.dumps(J,separators=(',',':')).encode();j+=b' '*((-len(j))%4);geo+=b'\0'*((-len(geo))%4);L=28+len(j)+len(geo)
open(R+kit+'.glb','wb').write(b'glTF'+np.array([2,L,len(j)],'<u4').tobytes()+b'JSON'+j+np.array([len(geo)],'<u4').tobytes()+b'BIN\0'+geo);print(kit,L//1024,'KB')
