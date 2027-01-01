"""Puts several thin models (prop.py) into one kit: models/NAME.glb with one picture (colour), one relief, one glow. Each part keeps its own frame: 1 high, standing on 0. python3 pack.py KIT SIZE part:source:tris:col:row:span ... (grid of 2 x 2 squares)"""
import bpy,sys,json,struct,numpy as np,cv2,os
import scipy.ndimage as nd
M='/home/claude/m19/w/';kit,SZ=sys.argv[1],int(sys.argv[2]);GR=int(sys.argv[3]);OUT='/home/claude/survival-/models/';cell=SZ//GR
C=np.zeros((SZ,SZ,3),'u1');N=np.zeros((SZ,SZ,3),'u1');N[:]=(255,128,128);B=b'';bv=[];ac=[];ms=[]
def add(a,t):
    global B
    while len(B)%4:B+=b'\0'
    bv.append(dict(buffer=0,byteOffset=len(B),byteLength=len(a),target=t));B+=a;return len(bv)-1
for a in sys.argv[4:]:
    nm,src,tr,cx,cy,sp=a.split(':');tr,cx,cy,sp=int(tr),int(cx),int(cy),int(sp);bpy.ops.wm.open_mainfile(filepath=M+src+'.blend');o=bpy.data.objects['low'];me=o.data;s=cell*sp
    c=cv2.imread(M+src+'_color.png');bad=c.max(2)<2;_,ii=nd.distance_transform_edt(bad,return_indices=True);c=c[ii[0],ii[1]];n=cv2.imread(M+src+'_normal.png')[ii[0],ii[1]];C[cy*cell:cy*cell+s,cx*cell:cx*cell+s]=cv2.resize(c,(s,s),interpolation=cv2.INTER_AREA);N[cy*cell:cy*cell+s,cx*cell:cx*cell+s]=cv2.resize(n,(s,s),interpolation=cv2.INTER_AREA)
    if len(me.polygons)>tr*1.05:
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;d=o.modifiers.new('d','DECIMATE');d.ratio=tr/len(me.polygons);d.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d');me=o.data
    import bmesh;bm=bmesh.new();bm.from_mesh(me);be=[e for e in bm.edges if e.is_boundary]
    if be and len(be)<400:
        r=bmesh.ops.holes_fill(bm,edges=be,sides=60);ul=bm.loops.layers.uv[0];[l.__getitem__(ul).__setattr__('uv',next((q[ul].uv.copy() for q in l.vert.link_loops if q.face not in r['faces']),l[ul].uv)) for f in r['faces'] for l in f.loops];bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bm.to_mesh(me);print('  holes filled',len(r['faces']))
    bm.free()
    P=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',P);P=P.reshape(-1,3);P=np.c_[P[:,0],P[:,2],-P[:,1]].astype('f8');lv=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',lv);NN=np.array([q.vector for q in me.corner_normals]);NN=np.c_[NN[:,0],NN[:,2],-NN[:,1]];uv=np.empty(len(lv)*2,'f4');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);e=.5/s;u=np.clip(uv[:,0],e,1-e);v=np.clip(1-uv[:,1],e,1-e);U=np.round(np.c_[(cx*cell+u*s)/SZ,(cy*cell+v*s)/SZ]*65535).astype('i8');Ni=np.clip(np.round(NN*127),-127,127).astype('i8')
    q,inv=np.unique(np.c_[lv,U,Ni],axis=0,return_inverse=True);inv=inv.ravel();v_=q[:,0];lo,hi=P.min(0),P.max(0);sc=(hi-lo)/65535;k=len(v_);z=np.zeros(k);i=len(ac)
    ac+=[dict(bufferView=add(np.c_[np.round((P[v_]-lo)/sc),z].astype('<u2').tobytes(),34962),componentType=5123,count=k,type='VEC4',min=[0]*4,max=[65535]*3+[0]),dict(bufferView=add(np.c_[q[:,3:6],z].astype('i1').tobytes(),34962),componentType=5120,count=k,type='VEC4'),dict(bufferView=add(q[:,1:3].astype('<u2').tobytes(),34962),componentType=5123,count=k,type='VEC2'),dict(bufferView=add(inv.astype('<u2' if k<65536 else '<u4').tobytes(),34963),componentType=5123 if k<65536 else 5125,count=len(inv),type='SCALAR')]
    ms.append(dict(name=nm,primitives=[dict(attributes=dict(POSITION=i,NORMAL=i+1,TEXCOORD_0=i+2),indices=i+3,material=0,extras=dict(q=dict(POSITION=[float(x) for x in lo]+[float(x) for x in sc],NORMAL=[0,0,0]+[1/127]*3,TEXCOORD_0=[0,0]+[1/65535]*2)))]));print(nm,'points',k,'tris',len(inv)//3,'size',(hi-lo).round(3))
while len(B)%4:B+=b'\0'
J=dict(asset=dict(version='2.0',generator='pack.py'),scene=0,scenes=[dict(nodes=list(range(len(ms))))],nodes=[dict(name=m['name'],mesh=i) for i,m in enumerate(ms)],meshes=ms,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(B))],images=[dict(uri=kit+'_color.webp'),dict(uri=kit+'_normal.webp')],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],materials=[dict(name=kit,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),normalTexture=dict(index=1))])
h=json.dumps(J,separators=(',',':')).encode();h+=b' '*(-len(h)%4);open(OUT+kit+'.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(h)+len(B))+struct.pack('<II',len(h),0x4E4F534A)+h+struct.pack('<II',len(B),0x004E4942)+B)
cv2.imwrite(OUT+kit+'_color.webp',C,[cv2.IMWRITE_WEBP_QUALITY,90]);cv2.imwrite(OUT+kit+'_normal.webp',cv2.resize(N,(SZ//2,SZ//2),interpolation=cv2.INTER_AREA) if SZ>1024 else N,[cv2.IMWRITE_WEBP_QUALITY,88])
f=C.astype('f4')/255;g=np.clip((np.minimum(f[...,0],f[...,1])-f[...,2]-.045)*6.5,0,1)*np.clip((f[...,:2].mean(2)-.30)*3.2,0,1);g=cv2.GaussianBlur(g,(0,0),1.);cv2.imwrite(OUT+kit+'_glow.webp',cv2.resize((g*255).astype('u1'),(SZ//2,SZ//2),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,84]);print('glow',float((g>.3).mean()),[os.path.getsize(OUT+kit+k)//1024 for k in('.glb','_color.webp','_normal.webp','_glow.webp')])
