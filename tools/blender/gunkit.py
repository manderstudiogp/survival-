"""Dec 28 h: the owner's Tripo sheets (7 guns; ammo) -> models/gunkit.glb + gunkit_color/normal/spec.webp.
python3 gunkit.py low   (thin, one picture layout with xatlas, bake)   python3 gunkit.py out   (own frame and real size for each, far copies, glb)
Sources: /home/claude/tri/z1 (guns), z3 (ammo), split into pieces by tri/split.py (c1.npz, c3.npz). Every piece is one closed surface in the sheets.
Frame in the kit: lies as you find it, bottom at y=0; guns: muzzle +x, on their side (sights -z), those on a bipod stand (sights +y)."""
import bpy,sys,json,math,struct,numpy as np,cv2
W='/home/claude/tri/';TX=4096
# name: (sheet, components, triangles, texel weight, length in metres along its longest side)
IT=dict(rifle_ak=(1,[1],11000,1.25,.90),rifle_carbine=(1,[2],13000,1.25,.86),rifle_scoped=(1,[4],11000,1.25,1.12),rifle_50=(1,[6],15000,1.15,1.40),rifle_lmg=(1,[5,7],17000,1.15,1.06),pistol_1911=(1,[0],7500,1.5,.235),pistol_green=(1,[3],7500,1.5,.215),
 ammo_can=(3,[0],5000,.8,.34),ammo_can_open=(3,[5],9000,.8,.42),ammo_crate=(3,[16],8000,.8,.66),ammo_box=(3,[3,1],8000,.9,.24),mag_rifle=(3,[6],3000,1.,.22),mag_pistol=(3,[11],2600,1.,.17),ammo_belt=(3,[17],14000,.9,.36),
 ammo_clip=(3,[2,4],7000,.9,.30),rounds_rifle=(3,[7,8,9,10,12,13,14,15],6000,.9,.30),rounds_pistol=(3,[18,19,20,21,22,23],5200,.9,.24))
def rd(z,nm):
    d=open(W+f'z{z}/{nm}.glb','rb').read();n=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+n]);b=d[28+n:]
    img=lambda i:cv2.imdecode(np.frombuffer(b[j['bufferViews'][j['images'][i]['bufferView']].get('byteOffset',0):][:j['bufferViews'][j['images'][i]['bufferView']]['byteLength']],'u1'),1)
    def acc(i,t,dt):a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];return np.frombuffer(b,dt,a['count']*t,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,t)
    p=j['meshes'][0]['primitives'][0];return acc(p['attributes']['POSITION'],3,'<f4'),acc(p['attributes']['TEXCOORD_0'],2,'<f4'),acc(p['indices'],1,'<u4').reshape(-1,3),j,img
def only(*o):
    bpy.ops.object.select_all(action='DESELECT')
    for q in o:q.select_set(True)
    bpy.context.view_layer.objects.active=o[-1]
def mesh(nm,V,F):
    me=bpy.data.meshes.new(nm);me.vertices.add(len(V));me.vertices.foreach_set('co',np.asarray(V,'f4').ravel());me.loops.add(len(F)*3);me.loops.foreach_set('vertex_index',np.asarray(F,'i4').ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(len(F),dtype='i4')*3);me.update(calc_edges=True);me.validate();o=bpy.data.objects.new(nm,me);bpy.context.scene.collection.objects.link(o);return o
co=lambda o:(lambda a:(o.data.vertices.foreach_get('co',a),a.reshape(-1,3))[1])(np.empty(len(o.data.vertices)*3,'f4'))
fc=lambda o:(lambda a:(o.data.loops.foreach_get('vertex_index',a),a.reshape(-1,3))[1])(np.empty(len(o.data.loops),'i4'))
def dec(o,n):
    k=len(o.data.polygons)
    if k>n*4:dec1(o,n*3/k)
    dec1(o,n/len(o.data.polygons))
def dec1(o,r):
    if r<1:d=o.modifiers.new('d','DECIMATE');d.ratio=r;d.use_collapse_triangulate=True;only(o);bpy.ops.object.modifier_apply(modifier='d')
def frame(nm,P):
    """points of the sheet (y up) -> kit frame matrix (4x4)"""
    z,cs,_,_,L=IT[nm];Q=P[:,[0,2]]-P[:,[0,2]].mean(0);w,v=np.linalg.eigh(Q.T@Q);d=v[:,1];gun=nm.startswith(('rifle','pistol'));yaw=YAW.get(nm)
    if yaw is not None:d=np.array([math.cos(yaw),math.sin(yaw)])
    if gun and d@np.array(MUZ[nm])<0:d=-d
    x=np.array([d[0],0,d[1]]);up=np.array([0,1.,0]);zz=np.cross(x,up)
    if nm.startswith('pistol'):up,zz=-np.cross(x,up),up;zz=np.cross(x,up)   # pistols lie on their side in the sheet: sights point to -z there
    R=np.array([x,up,zz])
    if gun:   # straighten by the gun's own flat sides, then (pistols) by the top of the slide
        o=bpy.data.objects[nm];f=fc(o);a=P[f[:,1]]-P[f[:,0]];b=P[f[:,2]]-P[f[:,0]];n=np.cross(a,b);A=np.linalg.norm(n,axis=1);n/=np.maximum(A,1e-12)[:,None]
        def turn(ax,lim):   # mean shift of the face directions near one axis of the gun
            nonlocal R
            t=R[ax].copy()
            for w in(lim,lim,lim*.6,lim*.35,lim*.2,lim*.2,lim*.2):
                c=n@t;k=(abs(c)>math.cos(w));v=(n[k]*(np.sign(c[k])*A[k])[:,None]).sum(0);t=v/np.linalg.norm(v)
            print(nm,'axis',ax,'off by',round(math.degrees(math.acos(min(1,abs(t@R[ax])))),1));return t
        z_=turn(2,.5);x_=R[0]-z_*(R[0]@z_);x_/=np.linalg.norm(x_);R=np.array([x_,np.cross(z_,x_),z_])
        if nm.startswith('pistol'):u_=turn(1,.45);u_-=R[2]*(u_@R[2]);u_/=np.linalg.norm(u_);R=np.array([np.cross(u_,R[2]),u_,R[2]])
    if nm in PITCH:a=PITCH[nm];R=np.array([[math.cos(a),math.sin(a),0],[-math.sin(a),math.cos(a),0],[0,0,1]])@R
    if nm.startswith('mag'):   # magazines lie on their flat side
        C_=P-P.mean(0);e,V_=np.linalg.eigh(C_.T@C_);a,t_=V_[:,2],V_[:,0];a=a*np.sign(a[1]);R=np.array([a,t_,np.cross(a,t_)])
    if gun and nm not in STAND:R=np.array([[1,0,0],[0,0,1],[0,-1,0]])@R   # lay on the side: sights to -z
    q=P@R.T;s=L/np.ptp(q,axis=0).max();q=q*s;t=-np.array([(q[:,0].min()+q[:,0].max())/2,q[:,1].min(),(q[:,2].min()+q[:,2].max())/2]);M=np.eye(4);M[:3,:3]=R*s;M[:3,3]=t;return M
MUZ=dict(rifle_ak=(0,-1),rifle_carbine=(0,-1),rifle_scoped=(0,-1),rifle_50=(0,1),rifle_lmg=(0,1),pistol_1911=(1,0),pistol_green=(1,0));STAND={'rifle_50','rifle_lmg'};YAW={};PITCH=dict(pistol_1911=-.606,pistol_green=-.14)
if __name__=='__main__' and sys.argv[1]=='low':
    import xatlas
    bpy.ops.wm.read_factory_settings(use_empty=True);lows={}
    for z in(1,3):
        c=np.load(W+f'c{z}.npz');u,inv,tc=c['u'],c['inv'],c['tc'];P,uv,F,j,img=rd(z,'base_basic_pbr');G=inv[F]
        for nm,(zz,cs,n,wt,L) in IT.items():
            if zz!=z:continue
            f=G[np.isin(tc,cs)];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];ids,k=np.unique(f,return_inverse=True);o=mesh(nm,u[ids][:,[0,2,1]]*[1,-1,1],k.reshape(-1,3));dec(o,n);lows[nm]=o;print(nm,len(o.data.polygons),flush=True)
    at=xatlas.Atlas()
    for nm,o in lows.items():
        p=co(o);z,cs,n,wt,L=IT[nm];at.add_mesh((p*L/np.ptp(p,axis=0).max()*wt*(1 if L>.5 else (.5/L)**.55)).astype('f4'),fc(o).astype('u4'))
    c_=xatlas.ChartOptions();c_.max_cost=4.;c_.normal_deviation_weight=1.4;c_.max_iterations=3;po=xatlas.PackOptions();po.resolution=TX;po.padding=4;po.bilinear=True;at.generate(c_,po);print('charts',at.chart_count,'use',at.utilization,at.width,at.height,flush=True)
    mats=bpy.data.materials.new('low');mats.use_nodes=True;nd=mats.node_tree.nodes.new('ShaderNodeTexImage')
    for (nm,o),i in zip(lows.items(),range(99)):
        vm,ix,uvs=at[i];assert (vm[ix]==fc(o)).all();l=o.data.uv_layers.new(name='UVMap');l.data.foreach_set('uv',(uvs[ix]).reshape(-1).astype('f4'));o.data.materials.append(mats);[setattr(p,'use_smooth',True) for p in o.data.polygons]
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=4;b=s.render.bake;b.use_selected_to_active=True;b.margin=6;b.use_clear=False;s.view_settings.view_transform='Standard'
    IM={}
    for k,cs in(('color','sRGB'),('spec','Non-Color'),('normal','Non-Color')):im=bpy.data.images.new(k,TX,TX);im.colorspace_settings.name=cs;im.generated_color=(0,0,0,1);IM[k]=im
    for z in(1,3):
        P,uv,F,j,img=rd(z,'base_basic_pbr');uv2=rd(z,'base_basic_shaded')[1];print('same layout',np.abs(uv-uv2).max());sh=rd(z,'base_basic_shaded')[4](0).astype('f4');mt=j['materials'][0];df=img(mt['pbrMetallicRoughness']['baseColorTexture']['index']).astype('f4');mr=img(mt['pbrMetallicRoughness']['metallicRoughnessTexture']['index']).astype('f4')/255;nrm=img(mt['normalTexture']['index'])
        # painted light: part of the light and shine the owner's preview shows goes into the colour, but no black undersides
        lum=lambda a:a@np.array([.11,.59,.30],'f4');r=np.clip(lum(sh)/np.maximum(lum(df),6),.5,2.1)**.6;col=np.clip(df*r[...,None],0,255);sp=np.clip((1-mr[...,1])*(.18+1.1*mr[...,0]),0,1);
        for k,a in(('col',col),('sp',np.repeat(sp[...,None]*255,3,2)),('nr',nrm)):cv2.imwrite(W+f'{k}{z}.png',a.astype('u1'))
        H=mesh('hi',P[:,[0,2,1]]*[1,-1,1],F);H.data.polygons.foreach_set('use_smooth',np.ones(len(F),bool));l=H.data.uv_layers.new(name='UVMap');l.data.foreach_set('uv',(uv[F.ravel()]*[1,-1]+[0,1]).reshape(-1).astype('f4'))
        N=None
        hm=bpy.data.materials.new('hi');hm.use_nodes=True;H.data.materials.append(hm);nt=hm.node_tree;tx=nt.nodes.new('ShaderNodeTexImage');em=nt.nodes.new('ShaderNodeEmission');nt.links.new(tx.outputs[0],em.inputs[0]);out=[q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'][0];bs=[q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'][0]
        # vertices are split at picture seams: weld for smooth normals
        import bmesh;bm=bmesh.new();bm.from_mesh(H.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(H.data);bm.free()
        ls=[o for nm,o in lows.items() if IT[nm][0]==z];only(*ls);bpy.ops.object.duplicate();dl=list(bpy.context.selected_objects);only(*dl);bpy.ops.object.join();T=bpy.context.view_layer.objects.active
        mats2=T.data.materials[0]
        for k,f,cs in(('color','col','sRGB'),('spec','sp','Non-Color'),('normal','nr','Non-Color')):
            i=bpy.data.images.load(W+f'{f}{z}.png');i.colorspace_settings.name=cs;nd.image=IM[k];mats.node_tree.nodes.active=nd
            if k!='normal':tx.image=i;nt.links.new(em.outputs[0],out.inputs[0])
            else:
                t2=nt.nodes.new('ShaderNodeTexImage');t2.image=i;nm_=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(t2.outputs[0],nm_.inputs[1]);nt.links.new(nm_.outputs[0],bs.inputs['Normal']);nt.links.new(bs.outputs[0],out.inputs[0])
            b.cage_extrusion=.0035;b.max_ray_distance=.010;only(H,T);bpy.ops.object.bake(type='NORMAL' if k=='normal' else 'EMIT');print('baked',z,k,flush=True)
        bpy.data.objects.remove(T);bpy.data.objects.remove(H)
    for k,im in IM.items():im.filepath_raw=W+f'k_{k}.png';im.file_format='PNG';im.save()
    bpy.ops.wm.save_as_mainfile(filepath=W+'gunlow.blend');print('done low')
if __name__=='__main__' and sys.argv[1]=='out':
    import scipy.ndimage as nd_
    OUT=sys.argv[2] if len(sys.argv)>2 else '/home/claude/survival-/models/'
    bpy.ops.wm.open_mainfile(filepath=W+'gunlow.blend');B_=b'';bv=[];ac=[];ms=[];rep=[]
    def add(a,tgt):
        global B_
        while len(B_)%4:B_+=b'\0'
        bv.append(dict(buffer=0,byteOffset=len(B_),byteLength=len(a),target=tgt));B_+=a;return len(bv)-1
    def put(nm,o,M):
        me=o.data;P=co(o).astype('f8')[:,[0,2,1]]*[1,1,-1];lv=fc(o).ravel();N=np.array([c.vector for c in me.corner_normals])[:,[0,2,1]]*[1,1,-1];uv=np.empty(len(lv)*2,'f4');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
        P=P@M[:3,:3].T+M[:3,3];R=M[:3,:3]/np.cbrt(np.linalg.det(M[:3,:3]));N=N@R.T
        U=np.clip(np.round(uv*65535),0,65535).astype('i8');U[:,1]=65535-U[:,1];Ni=np.clip(np.round(N*127),-127,127).astype('i8');u,inv=np.unique(np.c_[lv,U,Ni],axis=0,return_inverse=True);inv=inv.ravel();v=u[:,0];lo=P.min(0);hi=P.max(0);sc=np.maximum(hi-lo,1e-9)/65535;c=len(v)
        a=len(ac);ac.extend([dict(bufferView=add(np.c_[np.round((P[v]-lo)/sc),np.zeros(c)].astype('<u2').tobytes(),34962),componentType=5123,count=c,type='VEC4',min=[0]*4,max=[65535]*3+[0]),dict(bufferView=add(np.c_[u[:,3:6],np.zeros(c)].astype('i1').tobytes(),34962),componentType=5120,count=c,type='VEC4'),dict(bufferView=add(u[:,1:3].astype('<u2').tobytes(),34962),componentType=5123,count=c,type='VEC2')])
        big=c>65535;ac.append(dict(bufferView=add(inv.astype('<u4' if big else '<u2').tobytes(),34963),componentType=5125 if big else 5123,count=len(inv),type='SCALAR'));f=lambda x:[round(float(q),8) for q in x]
        ms.append(dict(name=nm,primitives=[dict(attributes=dict(POSITION=a,NORMAL=a+1,TEXCOORD_0=a+2),indices=a+3,material=0,extras=dict(q=dict(POSITION=f(lo)+[float(x) for x in sc],NORMAL=[0,0,0]+[1/127]*3,TEXCOORD_0=[0,0]+[1/65535]*2)))]));return lo,hi,len(inv)//3
    for nm in IT:
        o=bpy.data.objects[nm];P=co(o)[:,[0,2,1]]*[1,1,-1];M=frame(nm,P);lo,hi,n=put(nm,o,M);only(o);bpy.ops.object.duplicate();f=bpy.context.view_layer.objects.active;dec1(f,max(260,IT[nm][2]*.045)/len(f.data.polygons));_,_,nf=put(nm+'_far',f,M);bpy.data.objects.remove(f);print(nm,n,nf,(hi-lo).round(3))
    n=len(ms);J=dict(asset=dict(version='2.0',generator='gunkit.py'),scene=0,scenes=[dict(nodes=list(range(n)))],nodes=[dict(name=m['name'],mesh=i) for i,m in enumerate(ms)],meshes=ms,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(B_))],images=[dict(uri='gunkit_color.webp'),dict(uri='gunkit_normal.webp')],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],materials=[dict(name='gunkit',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),normalTexture=dict(index=1),doubleSided=True)])
    while len(B_)%4:B_+=b'\0'
    h=json.dumps(J,separators=(',',':')).encode();h+=b' '*(-len(h)%4);J['buffers'][0]['byteLength']=len(B_);open(OUT+'gunkit.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(h)+len(B_))+struct.pack('<II',len(h),0x4E4F534A)+h+struct.pack('<II',len(B_),0x004E4942)+B_)
    c=cv2.imread(W+'k_color.png');bad=c.max(2)<2;_,ii=nd_.distance_transform_edt(bad,return_indices=True)
    for k,sz,q in(('color',4096,90),('normal',2048,90),('spec',1024,86)):
        x=cv2.imread(W+f'k_{k}.png')
        if k=='normal':x[bad&(x.max(2)<2)]=(255,128,128)
        x=x[ii[0],ii[1]]
        if sz<TX:x=cv2.resize(x,(sz,sz),interpolation=cv2.INTER_AREA)
        cv2.imwrite(OUT+f'gunkit_{k}.webp',x,[cv2.IMWRITE_WEBP_QUALITY,q])
