import bpy,numpy as np,json,bmesh
import scipy.sparse as sp,scipy.sparse.csgraph as cg
W='/home/claude/wd/';bpy.ops.wm.open_mainfile(filepath=W+'low.blend');o=bpy.data.objects['low'];me=o.data
def arr():
    P=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',P);e=np.empty(len(me.edges)*2,'i4');me.edges.foreach_get('vertices',e);return P.reshape(-1,3),e.reshape(-1,2)
B=dict(hips=(None,(0,.115,-.01),(0,.115,.045)),s1=('hips',(0,.115,.045),(0,.118,.11)),s2=('s1',(0,.118,.11),(0,.112,.175)),chest=('s2',(0,.112,.175),(0,.065,.245)),
n1=('chest',(0,.065,.245),(0,.015,.252)),n2=('n1',(0,.015,.252),(0,-.035,.262)),head=('n2',(0,-.035,.262),(0,-.205,.20)),jaw=('head',(0,-.066,.243),(0,-.155,.145)),
cf1=('hips',(0,.045,-.025),(0,.082,-.10)),cf2=('cf1',(0,.082,-.10),(0,.09,-.21)),cb1=('hips',(0,.165,-.0),(0,.172,-.08)),cb2=('cb1',(0,.172,-.08),(0,.17,-.17)),
uL=('chest',(.098,.115,.205),(.205,.157,.068)),fL=('uL',(.205,.157,.068),(.277,.163,-.048)),hL=('fL',(.277,.163,-.048),(.296,.163,-.095)),
uR=('chest',(-.098,.095,.205),(-.212,.070,.068)),fR=('uR',(-.212,.070,.068),(-.281,.027,-.048)),hR=('fR',(-.281,.027,-.048),(-.298,.015,-.095)),
aL=('hips',(.060,.110,-.015),(.097,.080,-.195)),bL=('aL',(.097,.080,-.195),(.110,.155,-.338)),cL=('bL',(.110,.155,-.338),(.135,.112,-.462)),dL=('cL',(.135,.112,-.462),(.160,.045,-.487)),
aR=('hips',(-.060,.104,-.015),(-.103,.050,-.195)),bR=('aR',(-.103,.050,-.195),(-.122,.133,-.338)),cR=('bR',(-.122,.133,-.338),(-.149,.082,-.462)),dR=('cR',(-.149,.082,-.462),(-.172,.010,-.487)))
for s,k,ky,T in((1,'L',.163,((.297,.196,-.198),(.318,.177,-.200),(.287,.211,-.172),(.295,.148,-.177))),(-1,'R',.015,((-.313,.036,-.194),(-.324,.010,-.198),(-.298,.054,-.171),(-.303,-.011,-.175)))):
    for i,t in enumerate(sorted(T,key=lambda q:q[1])):
        m=sum(q[1] for q in T)/4;K=(s*.296,ky+(t[1]-m)*.62,-.095);M=(s*.329,ky+(t[1]-m)*.95,-.140)
        B[f'g{i}{k}']=('h'+k,K,M);B[f'k{i}{k}']=(f'g{i}{k}',M,t)
    B['th'+k]=('h'+k,(s*.272,ky-.010,-.076),(s*.265,ky+(-.005 if s>0 else .006),-.152))
# only the loose crumbs that hang free in the air go away
P,e=arr();n=len(P);k,l=cg.connected_components(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False);c=np.bincount(l);mn=c.argmax();Q=P[l==mn];kill=[i for i in range(k) if i!=mn and c[i]<9];print('kill',len(kill))
bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(np.isin(l,kill))[0]],context='VERTS');bm.to_mesh(me);bm.free()
A=bpy.data.armatures.new('A');a=bpy.data.objects.new('A',A);bpy.context.scene.collection.objects.link(a);bpy.context.view_layer.objects.active=a;bpy.ops.object.mode_set(mode='EDIT')
for b,(p,h,t) in B.items():
    q=A.edit_bones.new(b);q.head=h;q.tail=t
    if p:q.parent=A.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
P,e=arr();n=len(P);k,l=cg.connected_components(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False);c=np.bincount(l);main=c.argmax()
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);a.select_set(True);bpy.context.view_layer.objects.active=a;print(bpy.ops.object.parent_set(type='ARMATURE_AUTO'))
N=list(B);I={b:i for i,b in enumerate(N)};WT=np.zeros((n,len(N)));gi={g.index:I[g.name] for g in o.vertex_groups if g.name in I}
for v in me.vertices:
    for g in v.groups:
        if g.group in gi:WT[v.index,gi[g.group]]=g.weight
s=WT.sum(1);print('no weight',int((s<.01).sum()),'of',n,'parts',k)
# distance to the bones fills what the heat could not reach
def dseg(p,a,b):
    a,b=np.array(a),np.array(b);d=b-a;t=np.clip(((p-a)@d)/(d@d),0,1);return np.linalg.norm(p-a-t[:,None]*d,axis=1)
bad=np.where(s<.01)[0]
if len(bad):
    D=np.array([dseg(P[bad],B[b][1],B[b][2]) for b in N]).T;WT[bad]=0;WT[bad,D.argmin(1)]=1
WT/=WT.sum(1,keepdims=True)
# hard facts the heat cannot know
x,y,z=P.T;one=lambda m,b:(WT.__setitem__(m,0),WT.__setitem__((m,I[b]),1.))
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
ant=(z>.300)&((abs(x)>.034)|(z>.325))&~((y>.055)&(z<.325));one(ant,'head')
skull=(y<-.052)&(abs(x)<.075)&(z>.12);line=.24+(y+.075)*(.24-.165)/(-.075+.17);jw=skull&(z<line)&(y>-.183);one(skull,'head');one(jw,'jaw');print('antler',ant.sum(),'skull',skull.sum(),'jaw',jw.sum())
for nm,m,z0,z1 in(('cf',(abs(x)<.036)&(z<-.03)&(y<.125),-.03,-.06),('cb',(abs(x)<.05)&(z<-.01)&(y>.15),-.01,-.05)):
    w=ss(z0,z1,z);u=ss(-.07,-.13,z)
    for i in np.where(m)[0]:WT[i]*=0;WT[i,I['hips']]=1-w[i];WT[i,I[nm+'1']]=w[i]*(1-u[i]);WT[i,I[nm+'2']]=w[i]*u[i]
    print(nm,m.sum())
np.savez(W+'w.npz',P=P,e=e,l=l,main=main,WT=WT);json.dump({b:[p,h,t] for b,(p,h,t) in B.items()},open(W+'bones.json','w'));bpy.ops.wm.save_as_mainfile(filepath=W+'rig.blend');print('bones',len(N),[(b,int((WT.argmax(1)==I[b]).sum())) for b in N])
