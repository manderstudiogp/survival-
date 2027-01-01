"""Jan 1 d: the torn galleon for the game. python3 wreckgame.py (in tools/blender/concepts): models/wreckkit.glb (wreck, wreck_far; no picture of its own, it wears galleonkit's), /tmp/wreck_pose.json (how the halves lie, game frame)"""
import sys,json,struct;sys.path.insert(0,'.')
import wreck as W_
from wreck import *
from mathutils import Matrix,Euler
POSE=dict(wreck_front=((-1.3,-2.7,-.30),(-.10,.17,.25)),wreck_back=((1.0,2.4,-.22),(-.035,-.09,-.08)))
y_hi=lambda b:b>0
HOLE=[(1.,-.2,1.1),(1.,-3.9,-2.6)]   # a way up through the deck in each half: x, y from, y to (ship's frame, Blender)
reset();mats()
o0=W_.imp
def imp2(f,pick=None):
    o=o0(f,pick);q=o[0];bm=bmesh.new();bm.from_mesh(q.data)
    for c,n in(((.45,0,0),(1,0,0)),((1.55,0,0),(1,0,0))):g=bm.verts[:]+bm.edges[:]+bm.faces[:];bmesh.ops.bisect_plane(bm,geom=g,plane_co=c,plane_no=n)
    for x,a,b in HOLE:
        for y in(a,b):g=bm.verts[:]+bm.edges[:]+bm.faces[:];bmesh.ops.bisect_plane(bm,geom=g,plane_co=(0,y,0),plane_no=(0,1,0))
    d=[f for f in bm.faces if (lambda c:any(.45<c.x<1.55 and a<c.y<b and 4.3<c.z<(5.9 if y_hi(b) else 6.6) for x,a,b in HOLE))(f.calc_center_median())];print('hatch faces',len(d));bmesh.ops.delete(bm,geom=d,context='FACES');bm.to_mesh(q.data);bm.free();return o
W_.build.__globals__['imp']=imp2
a,b=scene_();M={}
for o in(a,b):
    l,r=POSE[o.name.split('.')[0]];m=Matrix.Translation(l)@Euler(r).to_matrix().to_4x4();o.data.transform(m);C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)));g=C@m@C.inverted();M[o.name.split('.')[0]]=[[round(g[i][j],5) for j in range(4)] for i in range(3)]
json.dump(M,open('/tmp/wreck_pose.json','w'));print(M)
bpy.ops.object.select_all(action='DESELECT');a.select_set(True);b.select_set(True);bpy.context.view_layer.objects.active=a;bpy.ops.object.join();a.name='wreck';bpy.ops.object.shade_smooth_by_angle(angle=.7)
B=b'';bv=[];ac=[];ms=[]
def add(x,t):
    global B
    while len(B)%4:B+=b'\0'
    bv.append(dict(buffer=0,byteOffset=len(B),byteLength=len(x),target=t));B+=x;return len(bv)-1
def put(nm,me):
    me.calc_loop_triangles();P=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',P);P=P.reshape(-1,3);P=np.c_[P[:,0],P[:,2],-P[:,1]].astype('f8');lv=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',lv);N=np.array([q.vector for q in me.corner_normals]);N=np.c_[N[:,0],N[:,2],-N[:,1]];uv=np.empty(len(lv)*2,'f4');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);U=np.round(np.c_[uv[:,0],1-uv[:,1]].clip(0,1)*65535).astype('i8');Ni=np.clip(np.round(N*127),-127,127).astype('i8');tr=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('loops',tr)
    q,inv=np.unique(np.c_[lv,U,Ni],axis=0,return_inverse=True);inv=inv.ravel()[tr];v=q[:,0];lo,hi=P.min(0),P.max(0);sc=(hi-lo)/65535;k=len(v);z=np.zeros(k);i=len(ac)
    ac.extend([dict(bufferView=add(np.c_[np.round((P[v]-lo)/sc),z].astype('<u2').tobytes(),34962),componentType=5123,count=k,type='VEC4',min=[0]*4,max=[65535]*3+[0]),dict(bufferView=add(np.c_[q[:,3:6],z].astype('i1').tobytes(),34962),componentType=5120,count=k,type='VEC4'),dict(bufferView=add(q[:,1:3].astype('<u2').tobytes(),34962),componentType=5123,count=k,type='VEC2'),dict(bufferView=add(inv.astype('<u2' if k<65536 else '<u4').tobytes(),34963),componentType=5123 if k<65536 else 5125,count=len(inv),type='SCALAR')])
    ms.append(dict(name=nm,primitives=[dict(attributes=dict(POSITION=i,NORMAL=i+1,TEXCOORD_0=i+2),indices=i+3,material=0,extras=dict(q=dict(POSITION=[float(x) for x in lo]+[float(x) for x in sc],NORMAL=[0,0,0]+[1/127]*3,TEXCOORD_0=[0,0]+[1/65535]*2)))]));print(nm,k,len(inv)//3,lo.round(2),hi.round(2))
put('wreck',a.data);d=a.modifiers.new('d','DECIMATE');d.ratio=12000/len(a.data.loop_triangles);bpy.ops.object.modifier_apply(modifier='d');put('wreck_far',a.data)
J=dict(asset=dict(version='2.0',generator='wreckgame.py'),scene=0,scenes=[dict(nodes=[0,1])],nodes=[dict(name=m['name'],mesh=i) for i,m in enumerate(ms)],meshes=ms,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=0)],materials=[dict(name='wreckkit',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=1))])
while len(B)%4:B+=b'\0'
J['buffers'][0]['byteLength']=len(B);h=json.dumps(J,separators=(',',':')).encode();h+=b' '*(-len(h)%4);open('/home/claude/survival-/models/wreckkit.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(h)+len(B))+struct.pack('<II',len(h),0x4E4F534A)+h+struct.pack('<II',len(B),0x004E4942)+B)
