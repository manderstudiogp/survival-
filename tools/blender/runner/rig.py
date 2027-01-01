import bpy,numpy as np,json,math,bmesh
from mathutils import Vector as V
import scipy.sparse as sp,scipy.sparse.csgraph as cg
W='/home/claude/nr/';bpy.ops.wm.open_mainfile(filepath=W+'low.blend');o=bpy.data.objects['low'];me=o.data
def arr():
    P=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',P);e=np.empty(len(me.edges)*2,'i4');me.edges.foreach_get('vertices',e);return P.reshape(-1,3),e.reshape(-1,2)
P,e=arr();n=len(P);k,l=cg.connected_components(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False);c=np.bincount(l)
for i in np.argsort(-c):print('part',i,c[i],P[l==i].min(0).round(2),P[l==i].max(0).round(2))
kill=[i for i in range(k) if (lambda m:m[0]<-.25 and .15<m[1]<.42 and m[2]<.12)(P[l==i].mean(0))];mn=c.argmax();Q=P[l==mn];gap={i:min(np.sqrt(((Q-p)**2).sum(1)).min() for p in P[l==i]) for i in range(k) if i!=mn};kill+=[i for i in gap if gap[i]>.04];print('kill',kill);sh=np.where(np.isin(l,[i for i in gap if .01<gap[i]<=.04]))[0]
for i in sh:me.vertices[int(i)].co.z-=.022
bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(np.isin(l,kill))[0]],context='VERTS');bm.to_mesh(me);bm.free()
B=dict(hips=(None,(0,.44,.16),(0,.17,.17)),spine=('hips',(0,.17,.17),(0,-.10,.18)),chest=('spine',(0,-.10,.18),(.02,-.36,.15)),neck=('chest',(.02,-.36,.15),(.07,-.55,.12)),head=('neck',(.07,-.55,.12),(.12,-.83,.05)),jaw=('head',(.08,-.57,.03),(.085,-.70,-.22)),
t1=('hips',(.01,.52,.15),(.10,.67,.08)),t2=('t1',(.10,.67,.08),(.25,.77,.02)),t3=('t2',(.25,.77,.02),(.42,.85,.04)),t4=('t3',(.42,.85,.04),(.30,.83,.25)),
uL=('chest',(.17,-.20,.10),(.42,-.10,-.08)),fL=('uL',(.42,-.10,-.08),(.34,-.37,-.29)),hL=('fL',(.34,-.37,-.29),(.29,-.49,-.46)),
uR=('chest',(-.17,-.26,.10),(-.43,-.30,-.08)),fR=('uR',(-.43,-.30,-.08),(-.36,-.60,-.33)),hR=('fR',(-.36,-.60,-.33),(-.34,-.82,-.45)),
aL=('hips',(.17,.38,.13),(.24,.42,-.14)),bL=('aL',(.24,.42,-.14),(.28,.73,-.15)),cL=('bL',(.28,.73,-.15),(.33,.75,-.37)),dL=('cL',(.33,.75,-.37),(.39,.66,-.42)),
aR=('hips',(-.14,.42,.14),(-.22,.40,-.13)),bR=('aR',(-.22,.40,-.13),(-.09,.64,-.16)),cR=('bR',(-.09,.64,-.16),(-.14,.61,-.37)),dR=('cR',(-.14,.61,-.37),(-.27,.55,-.42)))
A=bpy.data.armatures.new('A');a=bpy.data.objects.new('A',A);bpy.context.scene.collection.objects.link(a);bpy.context.view_layer.objects.active=a;bpy.ops.object.mode_set(mode='EDIT')
for b,(p,h,t) in B.items():
    q=A.edit_bones.new(b);q.head=h;q.tail=t
    if p:q.parent=A.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
# weights on a welded copy
P,e=arr();n=len(P);k,l=cg.connected_components(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False);c=np.bincount(l);main=c.argmax()
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);a.select_set(True);bpy.context.view_layer.objects.active=a;print(bpy.ops.object.parent_set(type='ARMATURE_AUTO'))
N=list(B);WT=np.zeros((n,len(N)));gi={g.index:N.index(g.name) for g in o.vertex_groups if g.name in N}
for v in me.vertices:
    for g in v.groups:
        if g.group in gi:WT[v.index,gi[g.group]]=g.weight
s=WT.sum(1);print('no weight',int((s<.01).sum()),'of',n,'parts',k)
np.savez(W+'w.npz',P=P,e=e,l=l,main=main,WT=WT);json.dump({b:[p,h,t] for b,(p,h,t) in B.items()},open(W+'bones.json','w'));bpy.ops.wm.save_as_mainfile(filepath=W+'rig.blend')
