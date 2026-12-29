"""Dec 28 f: the owner's main character (Hi3D "Stylized Hiker Adventurer", 2 M triangles, one closed surface, A pose, no bones) made ready for the game. His own proportions are kept: the SKELETON is fitted to him.
python3 hero.py low   : /home/claude/hero/src.glb -> low.blend (fewer triangles, new UVs with a big face, colour + normal baked from the original)
python3 hero.py skin  : weights (bone heat, then rigid head, pack, hands, boots) -> skin.blend
python3 hero.py glb   : -> models/hero.glb (JOINTS/WEIGHTS), models/hero_color.webp, hero_normal.webp, and the joints as JSON for index.html
Units: 1.70 m tall, y up (glTF), he looks along +z, body axis at z=0."""
import bpy,sys,json,math,os,numpy as np
from mathutils import Vector,Matrix
W='/home/claude/hero/';ZS=.08;TR=int(os.environ.get('TRIS','56000'));TX=int(os.environ.get('TEX','4096'))
J=dict(pelvis=(0,.80,-.01),spine=(0,.93,-.01),chest=(0,1.09,-.01),neck=(0,1.335,-.015),head=(0,1.40,-.005),headTip=(0,1.70,.02),armL=(.190,1.268,-.042),foreL=(.312,1.030,-.052),handL=(.430,.797,-.018),handTip=(.487,.624,.025),thighL=(.108,.79,-.01),shinL=(.132,.475,.0),footL=(.147,.135,-.012),toe=(.155,.03,.13))
PAR=dict(pelvis=None,spine='pelvis',chest='spine',neck='chest',head='neck',armL='chest',foreL='armL',handL='foreL',thighL='pelvis',shinL='thighL',footL='shinL')
TIP=dict(pelvis='spine',spine='chest',chest='neck',neck='head',head='headTip',armL='foreL',foreL='handL',handL='handTip',thighL='shinL',shinL='footL',footL='toe')
b2=lambda p:Vector((p[0],-p[2],p[1]))          # glTF -> Blender
mode=sys.argv[1]
def new():bpy.ops.wm.read_factory_settings(use_empty=True)
def only(*o):
    bpy.ops.object.select_all(action='DESELECT')
    for q in o:q.select_set(True)
    bpy.context.view_layer.objects.active=o[-1]
if mode=='low':
    new();bpy.ops.import_scene.gltf(filepath=W+'src.glb');H=[o for o in bpy.data.objects if o.type=='MESH'][0];H.parent=None;H.name='hi'
    me=H.data;n=len(me.vertices);P=np.empty(n*3,'f4');me.vertices.foreach_get('co',P);P=P.reshape(-1,3);M=np.array(H.matrix_world);P=P@M[:3,:3].T+M[:3,3];s=1.7/np.ptp(P[:,2]);P[:,2]-=P[:,2].min();P*=s;P[:,1]+=ZS;H.matrix_world=Matrix.Identity(4);me.vertices.foreach_set('co',P.ravel());me.update()   # Blender y = -z
    L=H.copy();L.data=me.copy();L.name='hero';bpy.context.scene.collection.objects.link(L)
    # weld (the file splits points at texture seams) so that thinning can not open cracks
    import bmesh;bm=bmesh.new();bm.from_mesh(L.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(L.data);bm.free();L.data.update();m=len(L.data.vertices);print('welded',m)
    # even thinning first; then a second pass that is a little kinder to face and hands (a group weight of 0 would forbid thinning there and eat the rest)
    def dec(ratio,grp=None):
        d=L.modifiers.new('d','DECIMATE');d.ratio=ratio;d.use_collapse_triangulate=True
        if grp:d.vertex_group=grp;d.vertex_group_factor=1.
        only(L);bpy.ops.object.modifier_apply(modifier='d');print('tris',len(L.data.polygons))
    dec(3.2*TR/len(L.data.polygons));m=len(L.data.vertices)
    Q=np.empty(m*3,'f4');L.data.vertices.foreach_get('co',Q);Q=Q.reshape(-1,3);face=(Q[:,2]>1.37)&(Q[:,2]<1.60)&(Q[:,1]<-.02)&(abs(Q[:,0])<.12);hand=(abs(Q[:,0])>.42)&(Q[:,2]<.82)
    g=L.vertex_groups.new(name='thin');w=np.where(face,.25,np.where(hand,.5,1.));[g.add([i],float(w[i]),'REPLACE') for i in range(m)]
    dec(TR/len(L.data.polygons),'thin');Q=np.empty(len(L.data.vertices)*3,'f4');L.data.vertices.foreach_get('co',Q);Q=Q.reshape(-1,3);print('face points',int(((Q[:,2]>1.37)&(Q[:,2]<1.60)&(Q[:,1]<-.02)&(abs(Q[:,0])<.12)).sum()));L.vertex_groups.clear()
    # new picture layout with xatlas (few big pieces); it is shown a body whose head is blown up, so the face gets about four times the pixels
    import xatlas
    while L.data.uv_layers:L.data.uv_layers.remove(L.data.uv_layers[0])
    L.data.uv_layers.new(name='UVMap');L.data.materials.clear();me=L.data;nl=len(me.loops);lv=np.empty(nl,'i4');me.loops.foreach_get('vertex_index',lv);F=lv.reshape(-1,3)
    t=np.clip((Q[:,2]-1.33)/.10,0,1);t=t*t*(3-2*t)*np.clip((.06-Q[:,1])/.08+.45,.45,1);c=np.array([0,-.05,1.36]);V2=c+(Q-c)*(1+1.0*t)[:,None]
    at=xatlas.Atlas();at.add_mesh(V2.astype('f4'),F.astype('u4'));co=xatlas.ChartOptions();co.max_cost=5.;co.normal_deviation_weight=1.2;co.roundness_weight=.02;co.max_iterations=3;po=xatlas.PackOptions();po.resolution=TX;po.padding=5;po.bilinear=True;po.create_image=False;po.bruteForce=False
    at.generate(co,po);vm,ix,uvs=at[0];print('charts',at.chart_count,'use',at.utilization,at.width,at.height);assert (vm[ix]==F).all()
    me.uv_layers[0].data.foreach_set('uv',uvs[ix].reshape(-1).astype('f4'))
    for p in me.polygons:p.use_smooth=True
    # bake
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=4;s.render.bake.use_selected_to_active=True;s.render.bake.cage_extrusion=.0045;s.render.bake.max_ray_distance=.012;s.render.bake.margin=8;s.view_settings.view_transform='Standard'
    hm=H.data.materials[0];nt=hm.node_tree;tx=[n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image and n.image.name.startswith('Image_0')][0];em=nt.nodes.new('ShaderNodeEmission');nt.links.new(tx.outputs[0],em.inputs[0]);out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0];nt.links.new(em.outputs[0],out.inputs[0])
    mt=bpy.data.materials.new('hero');mt.use_nodes=True;me.materials.append(mt);nd=mt.node_tree.nodes.new('ShaderNodeTexImage');mt.node_tree.nodes.active=nd
    im=bpy.data.images.new('color',TX,TX,float_buffer=False);nd.image=im;im.generated_color=(1,0,1,1)
    def bake(ex,rd,fn):s.render.bake.cage_extrusion=ex;s.render.bake.max_ray_distance=rd;only(H,L);bpy.ops.object.bake(type='EMIT');im.filepath_raw=W+fn;im.file_format='PNG';im.save()
    bake(.0045,.012,'c1.png');bake(.02,.05,'c2.png')
    import cv2;a=cv2.imread(W+'c1.png');b=cv2.imread(W+'c2.png');bad=(a.max(2)<3);print('missed',float(bad.mean()));a[bad]=b[bad]
    bad=(a.max(2)<3).astype('u1');cv2.imwrite(W+'hero_color.png',cv2.inpaint(a,cv2.dilate(bad,np.ones((3,3),'u1')),4,cv2.INPAINT_TELEA) if bad.mean()<.02 else a);print('left',float(bad.mean()))
    # true round normals from the original
    d=L.modifiers.new('n','DATA_TRANSFER');d.object=H;d.use_loop_data=True;d.data_types_loops={'CUSTOM_NORMAL'};d.loop_mapping='POLYINTERP_NEAREST';only(L);bpy.ops.object.modifier_apply(modifier='n');print('baked normal')
    bpy.data.objects.remove(H);bpy.ops.wm.save_as_mainfile(filepath=W+'low.blend')

def full():
    B={}
    for k in PAR:
        B[k]=dict(p=J[k],t=J[TIP[k]],par=PAR[k])
        if k[-1]=='L':m=lambda q:(-q[0],q[1],q[2]);B[k[:-1]+'R']=dict(p=m(J[k]),t=m(J[TIP[k]]),par=(PAR[k][:-1]+'R') if PAR[k][-1]=='L' else PAR[k])
    return B
ORD='base pelvis spine chest neck head armL foreL handL thighL shinL footL armR foreR handR thighR shinR footR'.split()   # as buildHiker makes them
if mode=='skin':
    bpy.ops.wm.open_mainfile(filepath=W+'low.blend');L=bpy.data.objects['hero'];B=full();ad=bpy.data.armatures.new('rig');A=bpy.data.objects.new('rig',ad);bpy.context.scene.collection.objects.link(A);only(A);bpy.ops.object.mode_set(mode='EDIT')
    for k,b in B.items():e=ad.edit_bones.new(k);e.head=b2(b['p']);e.tail=b2(b['t'])
    for k,b in B.items():
        if b['par']:ad.edit_bones[k].parent=ad.edit_bones[b['par']]
    bpy.ops.object.mode_set(mode='OBJECT')
    only(L,A);bpy.ops.object.parent_set(type='ARMATURE_NAME');me=L.data;n=len(me.vertices)
    P=np.empty(n*3,'f4');me.vertices.foreach_get('co',P);P=P.reshape(-1,3);X,Y,Z=P[:,0],P[:,2],-P[:,1];ax=abs(X);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    I={k:i for i,k in enumerate(ORD)};J_={k:np.array(b['p']) for k,b in B.items()};pt=np.c_[X,Y,Z]
    # colour under each point tells scarf from chin
    import cv2;im=cv2.imread(W+'hero_color.png')[:,:,::-1].astype('f4');lv=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',lv);uv=np.empty(len(lv)*2,'f4');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);c=im[np.clip(((1-uv[:,1])*im.shape[0]).astype(int),0,im.shape[0]-1),np.clip((uv[:,0]*im.shape[1]).astype(int),0,im.shape[1]-1)];C=np.zeros((n,3));k=np.zeros(n);np.add.at(C,lv,c);np.add.at(k,lv,1);C/=k[:,None]
    def seg(a,b):d=b-a;t=np.clip(((pt-a)@d)/(d@d),0,1);return np.linalg.norm(pt-(a+t[:,None]*d),axis=1),((pt-a)@d)/(d@d)
    # sure parts are marked by hand ("seeds"); every point between them gets the smooth in-between, solved over the surface itself (so a sleeve never pulls the coat it only hangs next to)
    WT=np.zeros((n,18));K=np.zeros(n,bool);arm=np.zeros(n,bool)
    def seed(m,w=None,**k_):
        m=m&~K if not k_.pop('over',0) else m
        if w is None:w=np.zeros((n,18));[w.__setitem__((slice(None),I[a]),b) for a,b in k_.items()]
        WT[m]=w[m];K[m]=True
    for q in 'LR':
        m=(X>0)==(q=='L');d1,t1=seg(J_['arm'+q],J_['fore'+q]);d2,t2=seg(J_['fore'+q],J_['hand'+q]);d3,t3=seg(J_['hand'+q],np.array(B['hand'+q]['t']));d=np.minimum(np.minimum(d1,d2),d3);cream=(C.min(1)>120)&(C[:,0]-C[:,2]<75)
        near=m&(t1>.25)&(Y<1.25)&(Z>-.15)&(ax>np.interp(Y,[.6,.8,.85,.9,.95,1.,1.05,1.19],[.35,.33,.30,.28,.25,.243,.228,.205]));arm|=near   # measured gap between sleeve and coat / ropes
        S=lambda k_:{k_+q:1.}
        seed(near&(t2>1.06),**S('hand'));seed(near&(t2>.94)&~cream&(C[:,0]>C[:,2]*1.25)&(t2>.99),**S('hand'));seed(near&(t2>.24)&(t2<.95),**S('fore'));seed(near&(t2>=.95)&cream&(t2<1.06),**S('fore'));seed(near&(t1>.50)&(t1<.78),**S('arm'))
    body=~arm&(ax<.32)
    # head: hat, hair, ears and chin are one piece; the scarf is shared by neck and chest
    scarf=(C[:,0]>120)&(C[:,2]<C[:,0]*.52)&(C[:,1]<C[:,0]*.80)&(C[:,1]>C[:,0]*.42)&(Y>1.24)&(Y<1.45)&(ax<.16)&(Z>-.12)
    roll=(Z<-.075)&(Y<1.475);seed((Y>1.475)&(ax<.16),head=1.);seed((Y>1.395)&(ax<.13)&~scarf&~roll,head=1.)
    g=ss(1.27,1.42,Y)*.75;w=np.zeros((n,18));w[:,I['neck']]=g;w[:,I['chest']]=1-g;seed(scarf,w)
    # backpack, bed roll and ropes: one stiff piece on the chest. What dangles under it goes with the hips
    seed(body&(Z<-.118)&(Y>.872)&(Y<1.49),chest=1.);seed(body&(ax>.205)&(Z<-.03)&(Y>.95)&(Y<1.22),chest=1.);seed(body&(Z<-.115)&(Y<.835)&(Y>.62),pelvis=1.)
    seed(body&(Y>1.10)&(Y<1.36)&(ax<.165),chest=1.);seed(body&(Y>.90)&(Y<.98),spine=1.);seed(body&(Y>.79)&(Y<.865),pelvis=1.);seed(body&(Y>.64)&(ax>.215),pelvis=.75,**{}) if 0 else None
    # coat skirt: from the belt down it follows the leg under it more and more (front more than back); dark cloth in the opening is trousers
    dark=(C.max(1)<92);coat=body&(Y<.79)&(Y>.612)&~(dark&(ax<.12)&(Z>0))
    bk=ss(.03,-.10,Z);f=ss(.80,.70,Y)*(1-bk)+ss(.785,.64,Y)*.5*bk;L_=ss(-.045,.045,X);w=np.zeros((n,18));w[:,I['thighL']]=f*L_;w[:,I['thighR']]=f*(1-L_);w[:,I['pelvis']]=1-f;seed(coat,w)
    for q in 'LR':
        m=((X>0)==(q=='L'))&body;S=lambda k_:{k_+q:1.}
        seed(m&(Y<.605)&(Y>.545),**S('thigh'));seed(m&(Y<.415)&(Y>.18),**S('shin'));seed(m&(Y<.09),**S('foot'))
    import scipy.sparse as sp,scipy.sparse.linalg as sl
    ed=np.empty(len(me.edges)*2,'i4');me.edges.foreach_get('vertices',ed);ed=ed.reshape(-1,2);ln=(1/np.maximum(np.linalg.norm(P[ed[:,0]]-P[ed[:,1]],axis=1),1e-4)).astype('f8')
    AD=sp.coo_matrix((np.r_[ln,ln],(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),shape=(n,n)).tocsr();D=np.asarray(AD.sum(1)).ravel()
    ks=np.where(K)[0];us=np.where(~K)[0];from mathutils.kdtree import KDTree;kd=KDTree(len(ks));[kd.insert(P[i],int(i)) for i in ks];kd.balance();W0=np.array([WT[kd.find(P[i])[1]] for i in us]);e=1e-5*D[us]
    M_=sp.diags(D[us]*(1+1e-5))-AD[us][:,us];lu=sl.splu(M_.tocsc());WT[us]=lu.solve(AD[us][:,ks]@WT[ks]+e[:,None]*W0);WT=np.clip(WT,0,1);print('seeds',len(ks),'solved',len(us),'arm',int(arm.sum()),'scarf',int(scarf.sum()),'coat',int(coat.sum()))
    stiff=(WT[:,I['head']]>.99)|(body&(Z<-.118)&(Y>.872));A1=sp.diags(1/(D+D.mean()*0+D))@(AD+sp.diags(D))
    for it in range(4):WT=np.where(stiff[:,None],WT,A1@WT)
    o=np.argsort(-WT,1)[:,4:];np.put_along_axis(WT,o,0,1);WT/=WT.sum(1,keepdims=True);np.save(W+'wt.npy',WT)
    for i,k in enumerate(ORD):
        g=L.vertex_groups.get(k) or L.vertex_groups.new(name=k);[g.add([int(v)],float(WT[v,i]),'REPLACE') for v in np.where(WT[:,i]>0)[0]]
    bpy.ops.wm.save_as_mainfile(filepath=W+'skin.blend');print('skinned')

def grip(G):
    """Dec 28 h: the closed hand. G: points (glTF frame, bind pose). Fingers curl in three joints toward the palm, the thumb comes round. Returns the offsets"""
    ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));sg=np.where(G[:,0]<0,-1,1);x,y,z=abs(G[:,0]).copy(),G[:,1].copy(),G[:,2].copy();hand=(x>.40)&(y<.79);y0=y.copy();x0=x.copy();thumb=hand&(x0<.4505-np.clip(y0-.735,0,.05)*.9)&(y0<.765);fin=hand&~thumb
    def rot(m,px,py,a,w):   # about a front-to-back axis; + closes toward the palm
        nonlocal x,y
        t=-np.radians(a)*w*m;c,s_=np.cos(t),np.sin(t);dx,dy=x-px,y-py;x,y=np.where(m,px+dx*c-dy*s_,x),np.where(m,py+dx*s_+dy*c,y)
    rot(fin,.492,.650,38,ss(.659,.642,y0));rot(fin,.497,.681,82,ss(.694,.668,y0));rot(fin,.486,.737,58,ss(.752,.724,y0))
    wt=ss(.765,.715,y0);rot(thumb,.428,.745,-14,wt);z=z+np.where(thumb,.016*wt,0);x=x-np.where(thumb,.010*wt,0)
    return np.c_[(x-x0)*sg,y-y0,z-G[:,2]]
if mode=='grip':
    bpy.ops.wm.open_mainfile(filepath=W+'skin.blend');me=bpy.data.objects['hero'].data;P=np.array([v.co for v in me.vertices]);np.save(W+'grip.npy',grip(np.c_[P[:,0],P[:,2],-P[:,1]]));sys.exit()
if mode=='glb':
    import cv2,scipy.ndimage as nd
    bpy.ops.wm.open_mainfile(filepath=W+'skin.blend');L=bpy.data.objects['hero'];me=L.data;WT=np.load(W+'wt.npy');n=len(me.vertices);P=np.empty(n*3,'f4');me.vertices.foreach_get('co',P);P=P.reshape(-1,3)[:,[0,2,1]]*[1,1,-1]
    lv=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',lv);uv=np.empty(len(lv)*2,'f4');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);N=np.array([c.vector for c in me.corner_normals],'f4')[:,[0,2,1]]*[1,1,-1]
    U=np.clip(np.round(uv*65535),0,65535).astype('i8');U[:,1]=65535-U[:,1]   # glTF: v runs down
    # one normal per point and picture place (an average, unless the edge is really hard)
    s_=np.zeros((n,3));np.add.at(s_,lv,N);s_/=np.maximum(np.linalg.norm(s_,axis=1,keepdims=True),1e-6);hard=(N*s_[lv]).sum(1)<.55;N=np.where(hard[:,None],N,s_[lv]);Ni=np.clip(np.round(N*127),-127,127).astype('i8')
    k=np.c_[lv,U,Ni];u,inv=np.unique(k,axis=0,return_inverse=True);inv=inv.ravel();v=u[:,0];lo=P.min(0);hi=P.max(0);sc=(hi-lo)/65535
    pos=np.c_[np.round((P[v]-lo)/sc),np.zeros(len(v))].astype('<u2');nor=np.c_[u[:,3:6],np.zeros(len(v))].astype('i1');tuv=u[:,1:3].astype('<u2')
    o=np.argsort(-WT[v],1)[:,:4];w=np.take_along_axis(WT[v],o,1);w/=w.sum(1,keepdims=True);wi=np.round(w*255).astype(int);wi[:,0]+=255-wi.sum(1);ji=np.where(wi>0,o,0).astype('u1');wi=wi.astype('u1')
    # draw order that suits the graphics chip is left to the file's own order (already local)
    ind=inv.reshape(-1,3).astype('<u4')
    # the pack's triangles go last, so the game can leave them out while he lies down
    q_=P[v][ind];a_=WT[v][ind][:,:,[i for i,k in enumerate(ORD) if k[:4] in('armL','armR','fore','hand')]].sum(2);bp=((q_[:,:,2]<-.122)&(q_[:,:,1]>.80)&(q_[:,:,1]<1.335)&(a_<.2)).all(1);ind=np.concatenate([ind[~bp],ind[bp]]);body_n=int((~bp).sum()*3);print('pack triangles',int(bp.sum()))
    im=cv2.imread(W+'hero_color.png');bad=im.max(2)<3;_,ii=nd.distance_transform_edt(bad,return_indices=True);im=im[ii[0],ii[1]]
    ok,tx=cv2.imencode('.webp' if 0 else '.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,88,cv2.IMWRITE_JPEG_PROGRESSIVE,0,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]);tx=tx.tobytes()
    bufs=[pos.tobytes(),nor.tobytes(),tuv.tobytes(),ji.tobytes(),wi.tobytes(),ind.tobytes(),tx];B_=b'';bv=[]
    for i,b in enumerate(bufs):
        while len(B_)%4:B_+=b'\0'
        bv.append(dict(buffer=0,byteOffset=len(B_),byteLength=len(b),**({'target':34962} if i<5 else {'target':34963} if i==5 else {})));B_+=b
    while len(B_)%4:B_+=b'\0'
    c=len(v);ac=[dict(bufferView=0,componentType=5123,count=c,type='VEC4',min=[0,0,0,0],max=[65535,65535,65535,0]),dict(bufferView=1,componentType=5120,count=c,type='VEC4'),dict(bufferView=2,componentType=5123,count=c,type='VEC2'),dict(bufferView=3,componentType=5121,count=c,type='VEC4'),dict(bufferView=4,componentType=5121,normalized=True,count=c,type='VEC4'),dict(bufferView=5,componentType=5125,count=ind.size,type='SCALAR')]
    # the closed hand as offsets (points and normals), only used by the game as two morph targets
    D_=grip(P);tri=lv.reshape(-1,3)
    def vn(Q):f=np.cross(Q[tri[:,1]]-Q[tri[:,0]],Q[tri[:,2]]-Q[tri[:,0]]);n_=np.zeros((n,3));[np.add.at(n_,tri[:,k],f) for k in range(3)];return n_/np.maximum(np.linalg.norm(n_,axis=1,keepdims=True),1e-12)
    DN=np.where((abs(D_).max(1)>1e-5)[:,None],vn(P+D_)-vn(P),0);g_=abs(D_).max()/32767;gb=np.c_[np.round(D_[v]/g_),np.zeros(c)].astype('<i2').tobytes();gn=np.c_[np.round(DN[v]/2*127),np.zeros(c)].astype('i1').tobytes();print('grip points',int((abs(D_).max(1)>1e-5).sum()))
    for b in(gb,gn):bv.append(dict(buffer=0,byteOffset=len(B_),byteLength=len(b),target=34962));B_+=b+b'\0'*(-len(b)%4)
    ac+=[dict(bufferView=7,componentType=5122,count=c,type='VEC4'),dict(bufferView=8,componentType=5120,count=c,type='VEC4')]
    f3=lambda a:[round(float(x),6) for x in a];bones={k:f3(b['p']) for k,b in full().items()};tip={k:f3(b['t']) for k,b in full().items()}
    q=dict(POSITION=f3(lo)+[float(x) for x in sc],NORMAL=[0,0,0]+[1/127]*3,TEXCOORD_0=[0,0]+[1/65535]*2,_GRIP=[0,0,0]+[float(g_)]*3,_GRIPN=[0,0,0]+[2/127]*3)
    J_=dict(asset=dict(version='2.0',generator='hero.py'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='hero',mesh=0)],meshes=[dict(name='hero',primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2,JOINTS_0=3,WEIGHTS_0=4,_GRIP=6,_GRIPN=7),indices=5,material=0,extras=dict(q=q,rig=dict(body=body_n,order=ORD,p=bones,tip=tip)))])],
        accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(B_))],images=[dict(bufferView=6,mimeType='image/jpeg',name='hero')],textures=[dict(source=0,sampler=0)],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)],materials=[dict(name='hero',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))])
    h=json.dumps(J_,separators=(',',':')).encode();h+=b' '*(-len(h)%4);import struct
    open('/home/claude/survival-/models/hero.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(h)+len(B_))+struct.pack('<II',len(h),0x4E4F534A)+h+struct.pack('<II',len(B_),0x004E4942)+B_);print('points',c,'tris',len(ind),'picture kB',len(tx)//1024,'file kB',(28+len(h)+len(B_))//1024)
