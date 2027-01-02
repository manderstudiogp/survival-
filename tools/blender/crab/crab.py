"""Jan 1 o: the Spiny Crab (owner's model "shell back", made light in m19/w/shell_back.blend: 16 k triangles, one picture). python3 crab.py <models dir>
Bones from the real middle lines of its limbs (walking distance over the skin from every claw tip). models/crab.glb (crab, crab_far; extras rig) + crab_color / normal / glow.webp.
Frame: glTF, y up, looks along +z, leg span 1.57, stands at y=0."""
import bpy,sys,json,struct,numpy as np,cv2,scipy.sparse as sp,scipy.sparse.csgraph as cg
OUT=sys.argv[1];SRC='/home/claude/m19/w/shell_back'
bpy.ops.wm.open_mainfile(filepath=SRC+'.blend');o=bpy.data.objects['low'];me=o.data;n=len(me.vertices)
P=np.empty(n*3);me.vertices.foreach_get('co',P);P=P.reshape(-1,3);e=np.empty(len(me.edges)*2,'i4');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
w=np.linalg.norm(P[e[:,0]]-P[e[:,1]],axis=1);A=sp.coo_matrix((np.r_[w,w],(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr()
geo=lambda q:(lambda t:(cg.dijkstra(A,indices=t),P[t]))(np.argmin(np.linalg.norm(P-np.array(q),axis=1)))
def mid(d,a,c=None,r=.16):
    m=(d>=a-.025)&(d<a+.025);Q=P[m]
    if c is not None:Q=Q[np.linalg.norm(Q-c,axis=1)<r]
    return Q.mean(0)
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
B={};W={}   # bone -> (parent, head, tail)
B['body']=(None,(0,0,.5),(0,-.3,.5));left=np.ones(n)
def give(b,w_):
    """takes a share of what is still free"""
    global left
    W[b]=W.get(b,0)+left*w_;left=left*(1-w_)
LEG=dict(L1=(.56,-.378,.02),L2=(.723,-.009,.02),L3=(.655,.36,.04),L4=(.481,.611,0),R1=(-.591,-.367,.06),R2=(-.729,0,.04),R3=(-.669,.367,.05),R4=(-.486,.569,.02))
rig=dict(legs={},order=['body']);D={k:geo(q) for k,q in LEG.items()}
for k,(d,tip) in D.items():
    o_=np.min([D[j][0] for j in D if j!=k],0);mine=d<o_
    K=mid(d,.565);J=mid(d,.325);R_=mid(d,.79,mid(d,.72));T=tip.copy()
    give('c'+k,mine*(1-ss(.285,.365,d)));give('b'+k,mine*(1-ss(.50,.62,d)));give('a'+k,mine*(1-ss(.74,.85,d)))
    B['a'+k]=('body',R_,K);B['b'+k]=('a'+k,K,J);B['c'+k]=('b'+k,J,T)
CL=dict(L=dict(f=(.108,-.526,.175),t=(.091,-.536,.238),wr=.415,el=.53,sh=.68,tl=.20),R=dict(f=(-.008,-.571,.172),t=(.007,-.56,.26),wr=.555,el=.665,sh=.84,tl=.235))
for k,c in CL.items():
    d,ft=geo(c['f']);q,tt=geo(c['t']);th=(q<d)*(1-ss(c['tl']-.035,c['tl']+.035,q));piv=mid(q,c['tl'],None) if 0 else P[(abs(q-c['tl'])<.03)&(q<d+.05)].mean(0)
    give('t'+k,th);near=np.minimum(d,q+.05);give('h'+k,1-ss(c['wr']-.05,c['wr']+.05,near));give('f'+k,1-ss(c['el']-.05,c['el']+.05,near));give('u'+k,1-ss(c['sh']-.06,c['sh']+.05,near))
    S=mid(d,c['sh'],None) ;S=P[(abs(d-c['sh'])<.03)&(P[:,2]<.62)&(np.abs(P[:,0])<.34)].mean(0);E=P[(abs(d-c['el'])<.03)].mean(0);Wr=P[abs(d-c['wr'])<.03].mean(0)
    B['u'+k]=('body',S,E);B['f'+k]=('u'+k,E,Wr);B['h'+k]=('f'+k,Wr,ft);B['t'+k]=('h'+k,piv,tt)
for k,s in(('L',1),('R',-1)):
    d,t=geo((.142*s,-.375,.80));give('e'+k,1-ss(.075,.12,d));m=(d<.13)&(d>.09);B['e'+k]=('body',P[m].mean(0),t)
W['body']=left;N=list(B);WT=np.stack([np.broadcast_to(W.get(b,0),n) for b in N],1).astype('f8')
# smooth a little over the skin
e1=np.r_[e[:,0],e[:,1]];e2=np.r_[e[:,1],e[:,0]];AA=sp.coo_matrix((np.ones(len(e1)),(e1,e2)),shape=(n,n)).tocsr();dg=np.asarray(AA.sum(1)).ravel()
for _ in range(2):WT=.5*WT+.5*(AA@WT)/dg[:,None]
for b,(p,h,t) in B.items():print(b,p,np.round(h,3),np.round(t,3),int((WT.argmax(1)==N.index(b)).sum()))
G=lambda q:[round(float(q[0]),4),round(float(q[2]),4),round(float(-q[1]),4)]
rigx=dict(bones=N,b={b:[p,G(h),G(t)] for b,(p,h,t) in B.items()})
# pictures: glow = the blue-green specks and the eyes
c=cv2.imread(SRC+'_color.png').astype('f4')/255;b_,g_,r_=c[...,0],c[...,1],c[...,2];mx=np.maximum(b_,g_);gl=np.clip(((mx-r_)/np.maximum(mx,.02)-.10)*6,0,1)*np.clip((mx-.42)*4,0,1);gl=cv2.GaussianBlur(gl,(0,0),1.1)
hsv=cv2.cvtColor(c,cv2.COLOR_BGR2HSV);hsv[...,2]=np.clip(hsv[...,2]**.86*1.12,0,1);hsv[...,1]=np.clip(hsv[...,1]*1.22,0,1);c2=cv2.cvtColor(hsv,cv2.COLOR_HSV2BGR)
cv2.imwrite(OUT+'/crab_color.webp',(c2*255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,88]);cv2.imwrite(OUT+'/crab_normal.webp',cv2.imread(SRC+'_normal.png'),[cv2.IMWRITE_WEBP_QUALITY,86]);cv2.imwrite(OUT+'/crab_glow.webp',cv2.resize((np.stack([gl]*3,-1)*255).astype('u1'),(1024,1024),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,84]);print('glow',gl.mean(),c.shape)
Bf=b'';bv=[];ac=[];ms=[]
def add(x,t):
    global Bf
    while len(Bf)%4:Bf+=b'\0'
    bv.append(dict(buffer=0,byteOffset=len(Bf),byteLength=len(x),target=t));Bf+=x;return len(bv)-1
def put(nm,me,WT,ex):
    me.calc_loop_triangles();Q=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',Q);Q=Q.reshape(-1,3);Q=np.c_[Q[:,0],Q[:,2],-Q[:,1]].astype('f8');lv=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',lv);Nn=np.array([c.vector[:] for c in me.corner_normals]);Nn=np.c_[Nn[:,0],Nn[:,2],-Nn[:,1]];Ni=np.round(Nn*127).astype('i4');u=np.empty(len(me.loops)*2,'f4');me.uv_layers.active.data.foreach_get('uv',u);u=u.reshape(-1,2);UV=np.round(np.clip(np.c_[u[:,0],1-u[:,1]],0,1)*65535).astype('i4');tr=np.array([t.loops[:] for t in me.loop_triangles])
    q,inv=np.unique(np.c_[lv,UV,Ni],axis=0,return_inverse=True);inv=inv.ravel()[tr];v=q[:,0];lo,hi=Q.min(0),Q.max(0);sc=(hi-lo)/65535;k=len(v);z=np.zeros(k);oo=np.argsort(-WT[v],1)[:,:4];ww=np.take_along_axis(WT[v],oo,1);ww/=ww.sum(1,keepdims=True);wi=np.round(ww*255).astype('i4');wi[:,0]+=255-wi.sum(1);i=len(ac)
    ac.extend([dict(bufferView=add(np.c_[np.round((Q[v]-lo)/sc),z].astype('<u2').tobytes(),34962),componentType=5123,count=k,type='VEC4',min=[0]*4,max=[65535]*3+[0]),dict(bufferView=add(np.c_[q[:,3:6],z].astype('i1').tobytes(),34962),componentType=5120,count=k,type='VEC4'),dict(bufferView=add(q[:,1:3].astype('<u2').tobytes(),34962),componentType=5123,count=k,type='VEC2'),dict(bufferView=add(oo.astype('u1').tobytes(),34962),componentType=5121,count=k,type='VEC4'),dict(bufferView=add(wi.astype('u1').tobytes(),34962),componentType=5121,count=k,type='VEC4',normalized=True),dict(bufferView=add(inv.astype('<u2').tobytes(),34963),componentType=5123,count=inv.size,type='SCALAR')])
    ms.append(dict(name=nm,primitives=[dict(attributes=dict(POSITION=i,NORMAL=i+1,TEXCOORD_0=i+2,JOINTS_0=i+3,WEIGHTS_0=i+4),indices=i+5,material=0,extras=dict(q=dict(POSITION=[float(x) for x in lo]+[float(x) for x in sc],NORMAL=[0,0,0]+[1/127]*3,TEXCOORD_0=[0,0]+[1/65535]*2),**ex))]));print(nm,len(tr),'tris',k,'points')
S=bpy.context.scene
for q in bpy.data.objects:q.select_set(False)
o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.shade_smooth_by_angle(angle=.9);put('crab',o.data,WT,dict(rig=rigx))
m=o.modifiers.new('d','DECIMATE');m.ratio=2600/len(me.polygons);bpy.ops.object.modifier_apply(modifier='d');from mathutils.kdtree import KDTree
kd=KDTree(n);[kd.insert(p,i) for i,p in enumerate(P)];kd.balance();put('crab_far',o.data,np.array([WT[kd.find(v.co)[1]] for v in o.data.vertices]),{})
J=dict(asset=dict(version='2.0',generator='crab.py'),scene=0,scenes=[dict(nodes=[0,1])],nodes=[dict(name=q['name'],mesh=i) for i,q in enumerate(ms)],meshes=ms,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=0)],images=[dict(uri='crab_color.webp'),dict(uri='crab_normal.webp')],samplers=[{}],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],materials=[dict(name='crab',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.8),normalTexture=dict(index=1))])
while len(Bf)%4:Bf+=b'\0'
J['buffers'][0]['byteLength']=len(Bf);h=json.dumps(J,separators=(',',':')).encode();h+=b' '*(-len(h)%4);open(OUT+'/crab.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(h)+len(Bf))+struct.pack('<II',len(h),0x4E4F534A)+h+struct.pack('<II',len(Bf),0x004E4942)+Bf)
