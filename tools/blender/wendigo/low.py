"""Dec 28 j: the DWELLER, the owner's spider (Hi3D, 720 k triangles, one mesh, standing pose, no bones) made ready for the game.
python3 dweller.py low  : thin, new picture layout, colour + relief baked, glow picked out of the colour
python3 dweller.py rig  : finds the 8 legs and their joints, solves the weights
python3 dweller.py glb  : models/dweller.glb (near and far, weights inside, joints in the extras)
Frame: glTF, y up, it looks along +z, 1 unit = the file's own unit (leg span .94); the game scales it."""
import bpy,sys,json,math,struct,os,numpy as np,cv2
W='/home/claude/wd/';TX=2048;TR=36000
mode=sys.argv[1]
def only(*o):
    bpy.ops.object.select_all(action='DESELECT')
    for q in o:q.select_set(True)
    bpy.context.view_layer.objects.active=o[-1]
co=lambda o:(lambda a:(o.data.vertices.foreach_get('co',a),a.reshape(-1,3))[1])(np.empty(len(o.data.vertices)*3,'f4'))
fc=lambda o:(lambda a:(o.data.loops.foreach_get('vertex_index',a),a.reshape(-1,3))[1])(np.empty(len(o.data.loops),'i4'))
G=lambda P:np.c_[P[:,0],P[:,2],-P[:,1]]     # Blender -> glTF
if mode=='low':
    import xatlas,bmesh
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=W+'src.glb');H=[o for o in bpy.data.objects if o.type=='MESH'][0];H.parent=None;H.name='hi';me=H.data;from mathutils import Matrix as MX_;me.transform(H.matrix_world);me.transform(MX_.Scale(10,4));H.matrix_world=MX_();M=np.eye(4);P=co(H)@M[:3,:3].T+M[:3,3];from mathutils import Matrix;H.matrix_world=Matrix.Identity(4);me.vertices.foreach_set('co',P.ravel());me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(me);bm.free();[setattr(p,'use_smooth',True) for p in me.polygons]
    for q in [x for x in bpy.data.images if x.size[0]>4096]:q.scale(4096,4096)
    d=H.modifiers.new('d','DECIMATE');d.ratio=900000/len(me.polygons);only(H);bpy.ops.object.modifier_apply(modifier='d');me=H.data;print('hi',len(me.polygons),[tuple(x.size) for x in bpy.data.images])
    L=H.copy();L.data=me.copy();L.name='low';bpy.context.scene.collection.objects.link(L);print('welded',len(me.vertices),len(me.polygons))
    for r in(4*TR/len(L.data.polygons),None):
        d=L.modifiers.new('d','DECIMATE');d.ratio=r or TR/len(L.data.polygons);d.use_collapse_triangulate=True;only(L);bpy.ops.object.modifier_apply(modifier='d')
    print('tris',len(L.data.polygons))
    while L.data.uv_layers:L.data.uv_layers.remove(L.data.uv_layers[0])
    l=L.data.uv_layers.new(name='UVMap');L.data.materials.clear();Q=co(L);F=fc(L);at=xatlas.Atlas();at.add_mesh(Q.astype('f4'),F.astype('u4'));c=xatlas.ChartOptions();c.max_cost=5.;c.normal_deviation_weight=1.2;c.max_iterations=3;p=xatlas.PackOptions();p.resolution=TX;p.padding=3;p.bilinear=True;at.generate(c,p);vm,ix,uv=at[0];assert (vm[ix]==F).all();l.data.foreach_set('uv',uv[ix].reshape(-1).astype('f4'));print('charts',at.chart_count,'use',at.utilization)
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=4;b=s.render.bake;b.use_selected_to_active=True;b.margin=5;b.cage_extrusion=.004;b.max_ray_distance=.012;s.view_settings.view_transform='Standard'
    hm=H.data.materials[0];nt=hm.node_tree;tx=[q for q in nt.nodes if q.type=='TEX_IMAGE'][0];em=nt.nodes.new('ShaderNodeEmission');nt.links.new(tx.outputs[0],em.inputs[0]);out=[q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'][0];nt.links.new(em.outputs[0],out.inputs[0])
    m=bpy.data.materials.new('low');m.use_nodes=True;L.data.materials.append(m);nd=m.node_tree.nodes.new('ShaderNodeTexImage');m.node_tree.nodes.active=nd
    for k,t,cs in(('color','EMIT','sRGB'),('normal','NORMAL','Non-Color')):
        im=bpy.data.images.new(k,TX,TX);im.colorspace_settings.name=cs;nd.image=im;only(H,L);bpy.ops.object.bake(type=t);im.filepath_raw=W+k+'.png';im.file_format='PNG';im.save()
    bpy.data.objects.remove(H);bpy.ops.wm.save_as_mainfile(filepath=W+'low.blend');print('done low')
CX=.023;GY=-.256   # his middle in the file, and the ground under his feet
LEG=['L1','L2','L3','L4','R1','R2','R3','R4'];BN=['body','head','abd','palpL','palpR']+[p+k for k in LEG for p in('fem','tib','met','claw')]
def joints():
    J=np.load(W+'cen.npy',allow_pickle=True)[0];out={}
    for k,(C,R) in J.items():
        kn=int(C[:42,1].argmax());h=[i for i in range(kn+6,len(C)) if R[i]<.0255];hip=kn+6
        while hip+1<len(C) and R[hip+1]<.0255 and hip<45:hip+=1
        md=int(18+np.argmin(R[18:24]));wr=int(6+np.argmax([np.dot(-(C[i]-C[i-4])/np.linalg.norm(C[i]-C[i-4]),(C[i+4]-C[i])/np.linalg.norm(C[i+4]-C[i])) for i in range(6,11)]))
        out[k]=dict(C=C,R=R,i=[0,wr,md,kn,hip])
    return out
if mode=='rig':
    import scipy.sparse as sp,scipy.sparse.csgraph as cg,scipy.sparse.linalg as sl
    bpy.ops.wm.open_mainfile(filepath=W+'low.blend');o=bpy.data.objects['low'];P=G(co(o)).astype('f8');n=len(P);J=joints();I={b:i for i,b in enumerate(BN)};ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    e=np.empty(len(o.data.edges)*2,'i4');o.data.edges.foreach_get('vertices',e);e=e.reshape(-1,2);ln=np.linalg.norm(P[e[:,0]]-P[e[:,1]],axis=1);A=sp.coo_matrix((np.r_[ln,ln],(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr()
    WT=np.zeros((n,len(BN)));K=np.zeros(n,bool);D={}
    for k,j in J.items():
        C,R,ix=j['C'],j['R'],j['i'];s=np.argmin(np.linalg.norm(P-C[0],axis=1));g=cg.dijkstra(A,indices=s,limit=.7);seg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
        q=((P[:,None]-C[None])**2).sum(2);near=np.sqrt(q.min(1));arc=seg[q.argmin(1)]
        # finer: between the two nearest centres
        i0=q.argmin(1).clip(1,len(C)-2);t_=C[i0+1]-C[i0-1];arc=arc+np.clip(((P-C[i0])*t_).sum(1)/np.linalg.norm(t_,axis=1),-.008,.008)
        a=[seg[i] for i in ix];m=(np.isfinite(g))&(g<a[4]*1.35+.05)&(near<.062)&(arc<a[4]-.012)&(arc<a[4]);B=.009
        c1=ss(a[1]-B,a[1]+B,arc);c2=ss(a[2]-B,a[2]+B,arc);c3=ss(a[3]-B*1.3,a[3]+B*1.3,arc)
        # one leg only: the nearest one wins
        better=m&(near<D.get('best',np.full(n,9.)));D['best']=np.where(better,near,D.get('best',np.full(n,9.)));w=np.zeros((n,len(BN)));w[:,I['claw'+k]]=1-c1;w[:,I['met'+k]]=c1*(1-c2);w[:,I['tib'+k]]=c1*c2*(1-c3);w[:,I['fem'+k]]=c1*c2*c3;WT[better]=w[better];K|=better
        print(k,'joints',[C[i].round(3).tolist() for i in ix],'points',int(better.sum()))
    x,y,z=P[:,0]-CX,P[:,1],P[:,2];r=np.linalg.norm(P-[CX,.065,-.205],axis=1);leg=K.copy()
    def seed(m,b):m=m&~K;WT[m]=0;WT[m,I[b]]=1;K[m]=True
    seed((r<.21)&(z<-.118)&(y>-.075),'abd');seed((y<-.112)&(z>.055)&(x>.016)&(x<.12),'palpL');seed((y<-.112)&(z>.055)&(x<-.016)&(x>-.12),'palpR');seed((z>.075)&(abs(x)<.09)&(y>-.095),'head');seed((z<.035)&(z>-.075)&(abs(x)<.05),'body')
    ks=np.where(K)[0];us=np.where(~K)[0];w=1/np.maximum(ln,1e-4);AD=sp.coo_matrix((np.r_[w,w],(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();Dg=np.asarray(AD.sum(1)).ravel()
    from mathutils.kdtree import KDTree;kd=KDTree(len(ks));[kd.insert(P[i],int(i)) for i in ks];kd.balance();W0=np.array([WT[kd.find(P[i])[1]] for i in us]);WT[us]=sl.splu((sp.diags(Dg[us]*1.00001)-AD[us][:,us]).tocsc()).solve(AD[us][:,ks]@WT[ks]+1e-5*Dg[us][:,None]*W0);print('seeds',len(ks),'solved',len(us));WT=np.clip(WT,0,1)
    A1=sp.diags(1/(2*Dg))@(AD+sp.diags(Dg))
    for _ in range(2):WT=np.where(leg[:,None],WT,A1@WT)
    q=np.argsort(-WT,1)[:,4:];np.put_along_axis(WT,q,0,1);WT/=np.maximum(WT.sum(1,keepdims=True),1e-9);np.save(W+'wt.npy',WT)
    S=lambda p:[round(float(v),5) for v in (np.array(p)-[CX,GY,0])]
    json.dump(dict(bones=BN,legs={k:[S(j['C'][i]) for i in reversed(j['i'])] for k,j in J.items()},body=S([CX,-.06,-.02]),head=S([CX,-.05,.055]),abd=S([CX,-.035,-.095]),spin=S([CX,.045,-.336]),palpL=S([CX+.045,-.10,.085]),palpR=S([CX-.045,-.10,.085])),open(W+'rig.json','w'));print('done rig')
if mode=='glb':
    import scipy.ndimage as nd_
    bpy.ops.wm.open_mainfile(filepath=W+'low.blend');o=bpy.data.objects['low'];WT=np.load(W+'wt.npy');rig=json.load(open(W+'rig.json'));OUT='/home/claude/survival-/models/';B_=b'';bv=[];ac=[];ms=[]
    def add(a,t):
        global B_
        while len(B_)%4:B_+=b'\0'
        bv.append(dict(buffer=0,byteOffset=len(B_),byteLength=len(a),target=t));B_+=a;return len(bv)-1
    def put(nm,o,WT,ex):
        me=o.data;P=G(co(o)).astype('f8')-[CX,GY,0];lv=fc(o).ravel();N=G(np.array([c.vector for c in me.corner_normals]));uv=np.empty(len(lv)*2,'f4');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);U=np.clip(np.round(uv*65535),0,65535).astype('i8');U[:,1]=65535-U[:,1];Ni=np.clip(np.round(N*127),-127,127).astype('i8')
        u,inv=np.unique(np.c_[lv,U,Ni],axis=0,return_inverse=True);inv=inv.ravel();v=u[:,0];lo=P.min(0);hi=P.max(0);sc=(hi-lo)/65535;c=len(v);oo=np.argsort(-WT[v],1)[:,:4];w=np.take_along_axis(WT[v],oo,1);w/=w.sum(1,keepdims=True);wi=np.round(w*255).astype(int);wi[:,0]+=255-wi.sum(1);ji=np.where(wi>0,oo,0)
        a=len(ac);z=np.zeros(c);ac.extend([dict(bufferView=add(np.c_[np.round((P[v]-lo)/sc),z].astype('<u2').tobytes(),34962),componentType=5123,count=c,type='VEC4',min=[0]*4,max=[65535]*3+[0]),dict(bufferView=add(np.c_[u[:,3:6],z].astype('i1').tobytes(),34962),componentType=5120,count=c,type='VEC4'),dict(bufferView=add(u[:,1:3].astype('<u2').tobytes(),34962),componentType=5123,count=c,type='VEC2'),dict(bufferView=add(ji.astype('u1').tobytes(),34962),componentType=5121,count=c,type='VEC4'),dict(bufferView=add(wi.astype('u1').tobytes(),34962),componentType=5121,normalized=True,count=c,type='VEC4'),dict(bufferView=add(inv.astype('<u2' if c<65536 else '<u4').tobytes(),34963),componentType=5123 if c<65536 else 5125,count=len(inv),type='SCALAR')])
        ms.append(dict(name=nm,primitives=[dict(attributes=dict(POSITION=a,NORMAL=a+1,TEXCOORD_0=a+2,JOINTS_0=a+3,WEIGHTS_0=a+4),indices=a+5,material=0,extras=dict(q=dict(POSITION=[float(x) for x in lo]+[float(x) for x in sc],NORMAL=[0,0,0]+[1/127]*3,TEXCOORD_0=[0,0]+[1/65535]*2),**ex))]));print(nm,'points',c,'tris',len(inv)//3)
    put('dweller',o,WT,dict(rig=rig));P0=co(o);only(o);bpy.ops.object.duplicate();f=bpy.context.view_layer.objects.active;d=f.modifiers.new('d','DECIMATE');d.ratio=5200/len(f.data.polygons);d.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
    from mathutils.kdtree import KDTree;kd=KDTree(len(P0));[kd.insert(p,i) for i,p in enumerate(P0)];kd.balance();put('dweller_far',f,np.array([WT[kd.find(p)[1]] for p in co(f)]),{})
    n=len(ms);J_=dict(asset=dict(version='2.0',generator='dweller.py'),scene=0,scenes=[dict(nodes=list(range(n)))],nodes=[dict(name=m['name'],mesh=i) for i,m in enumerate(ms)],meshes=ms,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=0)],images=[dict(uri='dweller_color.webp'),dict(uri='dweller_normal.webp')],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],materials=[dict(name='dweller',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),normalTexture=dict(index=1))])
    while len(B_)%4:B_+=b'\0'
    J_['buffers'][0]['byteLength']=len(B_);h=json.dumps(J_,separators=(',',':')).encode();h+=b' '*(-len(h)%4);open(OUT+'dweller.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(h)+len(B_))+struct.pack('<II',len(h),0x4E4F534A)+h+struct.pack('<II',len(B_),0x004E4942)+B_)
    c=cv2.imread(W+'color.png');bad=c.max(2)<2;_,ii=nd_.distance_transform_edt(bad,return_indices=True);c=c[ii[0],ii[1]];nr=cv2.imread(W+'normal.png')[ii[0],ii[1]];cv2.imwrite(OUT+'dweller_color.webp',c,[cv2.IMWRITE_WEBP_QUALITY,91]);cv2.imwrite(OUT+'dweller_normal.webp',nr,[cv2.IMWRITE_WEBP_QUALITY,90])
    f=c.astype('f4')/255;g=np.clip((np.minimum(f[...,0],f[...,1])-f[...,2]-.07)*4.2,0,1)*np.clip((f[...,:2].mean(2)-.24)*3.2,0,1);g=cv2.GaussianBlur(g,(0,0),1.2);cv2.imwrite(OUT+'dweller_glow.webp',cv2.resize((g*255).astype('u1'),(1024,1024),interpolation=3),[cv2.IMWRITE_WEBP_QUALITY,86]);print('glow share',float((g>.3).mean()),[os.path.getsize(OUT+'dweller'+k)//1024 for k in('.glb','_color.webp','_normal.webp','_glow.webp')])
