"""Bones for one of the owner's thin models (prop.py): python3 rigx.py NAME OUT [TRIS_FAR]. joints in joints.json: bone: [parent, head, tail] (Blender frame, 1 high, front = -y)"""
import scipy.ndimage as nd_,scipy.sparse as sp,scipy.sparse.csgraph as cg
"""Dec 28 j: the DWELLER, the owner's spider (Hi3D, 720 k triangles, one mesh, standing pose, no bones) made ready for the game.
python3 dweller.py low  : thin, new picture layout, colour + relief baked, glow picked out of the colour
python3 dweller.py rig  : finds the 8 legs and their joints, solves the weights
python3 dweller.py glb  : models/dweller.glb (near and far, weights inside, joints in the extras)
Frame: glTF, y up, it looks along +z, 1 unit = the file's own unit (leg span .94); the game scales it."""
import bpy,sys,json,math,struct,os,numpy as np,cv2
W='/home/claude/sw/';TX=2048;TR=30000
NM,ON=sys.argv[1:3];TF=int(sys.argv[3]) if len(sys.argv)>3 else 4200
def only(*o):
    bpy.ops.object.select_all(action='DESELECT')
    for q in o:q.select_set(True)
    bpy.context.view_layer.objects.active=o[-1]
co=lambda o:(lambda a:(o.data.vertices.foreach_get('co',a),a.reshape(-1,3))[1])(np.empty(len(o.data.vertices)*3,'f4'))
fc=lambda o:(lambda a:(o.data.loops.foreach_get('vertex_index',a),a.reshape(-1,3))[1])(np.empty(len(o.data.loops),'i4'))
G=lambda P:np.c_[P[:,0],P[:,2],-P[:,1]]     # Blender -> glTF

CX=0.;GY=0.;OUT='/home/claude/survival-/models/';B_=b'';bv=[];ac=[];ms=[];M19='/home/claude/m19/w/'
JB=json.load(open(W+'joints.json'))[NM];bpy.ops.wm.open_mainfile(filepath=M19+NM+'.blend');o=bpy.data.objects['low'];me=o.data;N=list(JB)
if 1:
    A=bpy.data.armatures.new('A');a=bpy.data.objects.new('A',A);bpy.context.scene.collection.objects.link(a);bpy.context.view_layer.objects.active=a;bpy.ops.object.mode_set(mode='EDIT')
    for b,(p,h,t) in JB.items():
        q=A.edit_bones.new(b);q.head=h;q.tail=t
        if p:q.parent=A.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT');only(o,a);print(bpy.ops.object.parent_set(type='ARMATURE_AUTO'))
    P=co(o).astype('f8');n=len(P);e=np.empty(len(me.edges)*2,'i4');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);WT=np.zeros((n,len(N)));gi={g.index:N.index(g.name) for g in o.vertex_groups if g.name in N}
    for v in me.vertices:
        for g in v.groups:
            if g.group in gi:WT[v.index,gi[g.group]]=g.weight
    bad=WT.sum(1)<.01;print('no weight',int(bad.sum()),'of',n)
    if bad.mean()>.5:   # heat failed: nearest bone, soft
        H_=np.array([JB[b][1] for b in N]);T_=np.array([JB[b][2] for b in N]);d=T_-H_;t=np.clip(((P[:,None]-H_[None])*d[None]).sum(2)/(d*d).sum(1),0,1);D=np.linalg.norm(P[:,None]-(H_[None]+d[None]*t[...,None]),axis=2);WT=1/(D+.01)**5
    else:
        ok=np.where(~bad)[0]
        for i in np.where(bad)[0]:WT[i]=WT[ok[np.argmin(((P[ok]-P[i])**2).sum(1))]]
    WT/=WT.sum(1,keepdims=True);A1=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();D=np.asarray(A1.sum(1)).ravel()
    for _ in range(2):WT=.5*WT+.5*(A1@WT)/np.maximum(D,1)[:,None]
    q=np.argsort(-WT,1)[:,4:];np.put_along_axis(WT,q,0,1);WT/=WT.sum(1,keepdims=True);f=lambda p:[round(p[0],4),round(p[2],4),round(-p[1],4)];rig=dict(bones=N,b={k:[v[0],f(v[1]),f(v[2])] for k,v in JB.items()});o.parent=None;[o.modifiers.remove(m) for m in list(o.modifiers)]
    def add(a,t):
        global B_
        while len(B_)%4:B_+=b'\0'
        bv.append(dict(buffer=0,byteOffset=len(B_),byteLength=len(a),target=t));B_+=a;return len(bv)-1
    def put(nm,o,WT,ex):
        me=o.data;P=G(co(o)).astype('f8')-[CX,GY,0];lv=fc(o).ravel();N=G(np.array([c.vector for c in me.corner_normals]));uv=np.empty(len(lv)*2,'f4');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);U=np.clip(np.round(uv*65535),0,65535).astype('i8');U[:,1]=65535-U[:,1];Ni=np.clip(np.round(N*127),-127,127).astype('i8')
        u,inv=np.unique(np.c_[lv,U,Ni],axis=0,return_inverse=True);inv=inv.ravel();v=u[:,0];lo=P.min(0);hi=P.max(0);sc=(hi-lo)/65535;c=len(v);oo=np.argsort(-WT[v],1)[:,:4];w=np.take_along_axis(WT[v],oo,1);w/=w.sum(1,keepdims=True);wi=np.round(w*255).astype(int);wi[:,0]+=255-wi.sum(1);ji=np.where(wi>0,oo,0)
        a=len(ac);z=np.zeros(c);ac.extend([dict(bufferView=add(np.c_[np.round((P[v]-lo)/sc),z].astype('<u2').tobytes(),34962),componentType=5123,count=c,type='VEC4',min=[0]*4,max=[65535]*3+[0]),dict(bufferView=add(np.c_[u[:,3:6],z].astype('i1').tobytes(),34962),componentType=5120,count=c,type='VEC4'),dict(bufferView=add(u[:,1:3].astype('<u2').tobytes(),34962),componentType=5123,count=c,type='VEC2'),dict(bufferView=add(ji.astype('u1').tobytes(),34962),componentType=5121,count=c,type='VEC4'),dict(bufferView=add(wi.astype('u1').tobytes(),34962),componentType=5121,normalized=True,count=c,type='VEC4'),dict(bufferView=add(inv.astype('<u2' if c<65536 else '<u4').tobytes(),34963),componentType=5123 if c<65536 else 5125,count=len(inv),type='SCALAR')])
        ms.append(dict(name=nm,primitives=[dict(attributes=dict(POSITION=a,NORMAL=a+1,TEXCOORD_0=a+2,JOINTS_0=a+3,WEIGHTS_0=a+4),indices=a+5,material=0,extras=dict(q=dict(POSITION=[float(x) for x in lo]+[float(x) for x in sc],NORMAL=[0,0,0]+[1/127]*3,TEXCOORD_0=[0,0]+[1/65535]*2),**ex))]));print(nm,'points',c,'tris',len(inv)//3)
    put(ON,o,WT,dict(rig=rig));P0=co(o);only(o);bpy.ops.object.duplicate();f=bpy.context.view_layer.objects.active;d=f.modifiers.new('d','DECIMATE');d.ratio=TF/len(f.data.polygons);d.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
    from mathutils.kdtree import KDTree;kd=KDTree(len(P0));[kd.insert(p,i) for i,p in enumerate(P0)];kd.balance();put(ON+'_far',f,np.array([WT[kd.find(p)[1]] for p in co(f)]),{})
    n=len(ms);J_=dict(asset=dict(version='2.0',generator='rigx.py'),scene=0,scenes=[dict(nodes=list(range(n)))],nodes=[dict(name=m['name'],mesh=i) for i,m in enumerate(ms)],meshes=ms,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=0)],images=[dict(uri=ON+'_color.webp'),dict(uri=ON+'_normal.webp')],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],materials=[dict(name=ON,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),normalTexture=dict(index=1))])
    while len(B_)%4:B_+=b'\0'
    J_['buffers'][0]['byteLength']=len(B_);h=json.dumps(J_,separators=(',',':')).encode();h+=b' '*(-len(h)%4);open(OUT+ON+'.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(h)+len(B_))+struct.pack('<II',len(h),0x4E4F534A)+h+struct.pack('<II',len(B_),0x004E4942)+B_)
    c=cv2.imread(M19+NM+'_color.png');bad=c.max(2)<2;_,ii=nd_.distance_transform_edt(bad,return_indices=True);c=c[ii[0],ii[1]];nr=cv2.imread(M19+NM+'_normal.png')[ii[0],ii[1]];cv2.imwrite(OUT+ON+'_color.webp',c,[cv2.IMWRITE_WEBP_QUALITY,91]);cv2.imwrite(OUT+ON+'_normal.webp',cv2.resize(nr,(1024,1024),interpolation=3),[cv2.IMWRITE_WEBP_QUALITY,90])
    f=c.astype('f4')/255;g=np.clip((np.minimum(f[...,0],f[...,1])-f[...,2]-.045)*6.5,0,1)*np.clip((f[...,:2].mean(2)-.24)*3.2,0,1);g=cv2.GaussianBlur(g,(0,0),1.2);cv2.imwrite(OUT+ON+'_glow.webp',cv2.resize((g*255).astype('u1'),(1024,1024),interpolation=3),[cv2.IMWRITE_WEBP_QUALITY,86]);print('glow share',float((g>.3).mean()),[os.path.getsize(OUT+ON+k)//1024 for k in('.glb','_color.webp','_normal.webp','_glow.webp')])
