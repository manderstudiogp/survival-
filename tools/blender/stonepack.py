"""Stones pack -> new pebbles_*/rock_* pieces of pathkit (same names and format) + stonekit.glb (8 stones, ~320 and ~70 triangles, vertex colours)."""
import sys,json,math,random,numpy as np
sys.path.insert(0,'/home/claude/survival-/tools/blender')
import bpy
from vckit import *
Z=np.load('/home/claude/bake/stones.npz');reset()
def light(k,n):   # one stone, n triangles, 1 m wide, z up; colours from the sheet's picture
    v,f,c=Z[f's{k}_v'],Z[f's{k}_f'],Z[f's{k}_c'];v=np.c_[v[:,0],-v[:,2],v[:,1]]
    me=bpy.data.meshes.new('t');me.from_pydata(v.tolist(),[],f.tolist());o=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-4);bm.to_mesh(me);bm.free()
    q=o.modifiers.new('d','DECIMATE');q.ratio=n/len(me.polygons);bpy.ops.object.modifier_apply(modifier='d')
    from mathutils.kdtree import KDTree
    t=KDTree(len(v)//4+1)
    for i,p in enumerate(v[::4]):t.insert(p,i)
    t.balance();cc=c[::4];P=[Vector(x.co) for x in o.data.vertices];F=[tuple(x.vertices) for x in o.data.polygons]
    col=[]
    for x in F:
        m=sum((P[i] for i in x),Vector())/3;h=[i for _,i,_ in t.find_n(m,60)];col.append(np.median(cc[h],axis=0))
    bpy.data.objects.remove(o);return P,F,np.array(col)
L={(k,n):light(k,n) for k in range(8) for n in(320,70,22)}
def put(p,k,n,s,x,y,rz,sink,tone,sq=1):
    P,F,C=L[(k,n)];M=T(x,y,-sink*s,rz=rz,s=s);b=len(p.V)
    bm=bmesh.new();vs=[bm.verts.new(M@Vector((q.x,q.y,q.z*sq))) for q in P]
    for f in F:
        try:bm.faces.new([vs[i] for i in f])
        except ValueError:pass
    bm.faces.ensure_lookup_table()
    # colour: the stone's own, brightened to the game's stone tones
    from mathutils.kdtree import KDTree
    t=KDTree(len(F))
    for i,f in enumerate(F):t.insert(M@Vector((sum(P[j].x for j in f)/3,sum(P[j].y for j in f)/3,sum(P[j].z for j in f)/3*sq)),i)
    t.balance()
    def col(co,i,nn):
        c=C[t.find(co)[1]];return tuple(float(min(1,max(.05,(v**.85)*1.18*tone*(.84+.26*max(0,nn.z))))) for v in c)
    p.add(bm,col,False)
out=[]
for k in range(3):
    p=Piece('pebbles_%d'%k);R=random.Random(10+k);n=9+2*k
    for j in range(n):
        a,d=R.uniform(0,6.28),.34*math.sqrt(R.random());s=R.uniform(.045,.10)*(1.35 if j<2 else 1);put(p,R.choice([0,1,2,3,4,5,6]),22,s,d*math.cos(a),d*math.sin(a),R.uniform(0,6.28),.12,R.uniform(.9,1.12),R.uniform(1,1.5))
    out.append(p)
for k in range(3):
    p=Piece('rock_%d'%k);R=random.Random(40+k);put(p,(3,1,7)[k],70 if 0 else 70,(.34,.40,.36)[k],0,0,R.uniform(0,6),.14,1,.95)
    for j in range(3):a=R.uniform(0,6.28);put(p,R.randrange(7),22,R.uniform(.06,.11),math.cos(a)*.25,math.sin(a)*.25,a,.1,1,1.2)
    out.append(p)
obs=[p.mesh() for p in out]
for o in obs:bake_ao(o,True,.6,.12)
export(obs,'/home/claude/work/newkit/peb.glb');preview(obs,'/home/claude/work/s1.png',3,.75)
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
out=[]
for k in range(8):
    for n,sf in((320,''),(70,'_far')):p=Piece('stone_%d%s'%(k,sf));put(p,k,n,.6,0,0,0,0,1);out.append(p)
obs=[p.mesh() for p in out]
for o in obs:bake_ao(o,True,.5,.12)
export(obs,'/home/claude/work/newkit/stonekit.glb');preview(obs,'/home/claude/work/s2.png',4,.8)
