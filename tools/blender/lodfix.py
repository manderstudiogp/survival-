"""Dec 26 l: light versions of the owner's trees and bushes that keep their shape. The old ones were made by plain decimation, which tore the leaf clumps into shards (oak, maple, birch) and lost the flowers
(rhododendrons). Here every part (bark, leaves, flowers) is first closed into solid lumps (Blender voxel remesh), then thinned, and each new facet takes the colour of the spot it stands for on the original.
python3 lodfix.py            rewrites models/grovekit.glb and models/woodkit.glb and models/giantkit.glb in place (see JOBS)"""
import sys,json,struct,numpy as np,cv2,bpy,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import packglb
from packglb import rd,arr,wr
from scipy.spatial import cKDTree
def chroma(c):return (c.max(1)-c.min(1))/np.maximum(c.max(1),1)
LEAF=lambda c:np.where(chroma(c)>.60,1,0)
GREEN=lambda c:np.where(c[:,1]>=c[:,2]*.92,1,0)      # c is BGR: green against red
def FLOWER(c):b,g,r=c.T;return np.where(((b>g*1.08)&(r>g*1.12)&(r>60))|((c.min(1)>88)&(chroma(c)<.35)),1,0)
def LEAF3(c):b,g,r=c.T;return np.where(((b>g*1.08)&(r>g*1.12)&(r>70))|((c.min(1)>95)&(chroma(c)<.35)),2,np.where(g>=r*.93,1,0))
# kit: [(mesh, new name, source class function, [(class, voxel size, triangles, smooth)...])]
JOBS={'grovekit':[(t,t+s,LEAF,[(0,0,b,0),(1,vx,l,1)]) for t in('oak','maple','birch') for s,b,vx,l in(('_lite',1000,.17,2300),('_far',330,.26,720))],
      'woodkit':[('rhodo_'+k,'rhodo_%s_far'%k,FLOWER,[(0,.09,260,1),(1,0,1150,0)]) for k in('pink','purple','white')]+[('fern','fern_far',lambda c:np.zeros(len(c),int),[(0,.030,900,1)])],
      'giantkit':[('sequoia_flowers','sequoia_flowers_far',LEAF3,[(0,0,700,0),(1,.30,1300,1),(2,0,1100,0)]),('sequoia_flowers','sequoia_flowers_mid',LEAF3,[(0,0,1500,0),(1,.22,2900,1),(2,0,2600,0)]),('flowertree','flowertree_far',LEAF3,[(0,0,420,0),(1,.13,1100,1),(2,0,480,0)])]}
def remesh(P,I,vx,n,sm):
    bpy.ops.wm.read_factory_settings(use_empty=True);u,inv=np.unique(P.round(5),axis=0,return_inverse=True);F=inv.ravel()[I];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    me=bpy.data.meshes.new('m');me.from_pydata(u.tolist(),[],F.tolist());me.update();o=bpy.data.objects.new('m',me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o
    # thin leaf sheets need some body before they can be closed
    if sm:s=o.modifiers.new('t','SOLIDIFY');s.thickness=vx*1.15;s.offset=0
    if vx:r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=vx;r.adaptivity=0
    def ev():
        d=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();return len(d.polygons)
    t=o.modifiers.new('tri','TRIANGULATE');k=ev();d=o.modifiers.new('d','DECIMATE');d.ratio=min(1,n/max(k,1))
    for _ in range(3):
        c=ev()
        if c>n*1.03:d.ratio*=n/c
    m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();V=np.array([v.co[:] for v in m.vertices]);T=np.array([p.vertices[:] for p in m.polygons if len(p.vertices)==3]);return V,T
def drop_bits(V,T,k):
    """tiny loose crumbs go"""
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    e=np.r_[T[:,[0,1]],T[:,[1,2]]];n,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(V),len(V))),False);c=np.bincount(l[T[:,0]],minlength=n);return T[c[l[T[:,0]]]>=k]
def run(kit):
    f='models/%s.glb'%kit;j,b=rd(f);tx=cv2.imread('models/%s_color.webp'%kit);H,W=tx.shape[:2]
    if any('q' in p.get('extras',{}) for m in j['meshes'] for p in m['primitives']):
        packglb.plain(f,'/tmp/plain.glb');j,b=rd('/tmp/plain.glb')
    A={m['name']:m['primitives'][0] for m in j['meshes']};b=bytearray(b);src={}
    def add(a,ct,ty,tg,mm=False):
        b.extend(b'\0'*(-len(b)%4));j['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=a.nbytes,target=tg));b.extend(a.tobytes());e=dict(bufferView=len(j['bufferViews'])-1,componentType=ct,count=len(a),type=ty)
        if mm:e['min']=a.min(0).tolist();e['max']=a.max(0).tolist()
        j['accessors'].append(e);return len(j['accessors'])-1
    B0=bytes(b)
    for name,new,cls,parts in JOBS[kit]:
        p=A[name];P=arr(j,B0,p['attributes']['POSITION']).astype(float);UV=arr(j,B0,p['attributes']['TEXCOORD_0']).astype(float);I=arr(j,B0,p['indices']).ravel().reshape(-1,3).astype(int)
        # colour of each facet: the mean of a few spots on it
        w=np.array([[1/3]*3,[.6,.2,.2],[.2,.6,.2],[.2,.2,.6]]);q=np.einsum('ij,fjk->fik',w,UV[I]);S=tx[(np.clip(q[...,1]%1,0,.9999)*H).astype(int),(np.clip(q[...,0]%1,0,.9999)*W).astype(int)].astype(float);C=S.mean(1);C2=cls(C)
        cen=P[I].mean(1)
        # a facet of the odd class in the middle of others follows its neighbours
        kd=cKDTree(cen);_,nb=kd.query(cen,k=9);C2=np.stack([(C2[nb]==q).mean(1) for q in range(3)],1).argmax(1)
        VV=[];TT=[];UU=[];NN=[];o=0
        for c,vx,n,sm in parts:
            sel=C2==c;V,T=remesh(P,I[sel],vx,n,sm);T=drop_bits(V,T,6);Q=V[T];g=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);a=np.linalg.norm(g,axis=1)[:,None];g=g/np.maximum(a,1e-9)
            # colour: the original facets near this one that look the same way, their middle colour, then the real spot closest to it
            cc=cen[sel];co=C[sel];uq=UV[I[sel]].mean(1);ng=np.cross(P[I[sel]][:,1]-P[I[sel]][:,0],P[I[sel]][:,2]-P[I[sel]][:,0]);ng/=np.linalg.norm(ng,axis=1)[:,None]+1e-9;t=cKDTree(cc);kk=min(24,len(cc));dd,ii=t.query(Q.mean(1),k=kk)
            ww=np.exp(-(dd/(dd[:,:1]+max(vx,.06)*1.3))**2)*(.35+np.clip((ng[ii]*g[:,None]).sum(2),0,1));mc=(co[ii]*ww[...,None]).sum(1)/ww.sum(1)[:,None];mc=mc*1.04;best=ii[np.arange(len(ii)),np.abs(co[ii]-mc[:,None]).sum(2).argmin(1)];U=uq[best]
            # soft normals on leaves (half facet, half round), so lumps read as lumps
            vn=np.zeros_like(V);np.add.at(vn,T.ravel(),np.repeat(g*a,3,0));vn/=np.linalg.norm(vn,axis=1)[:,None]+1e-9;mix=.62 if sm else .45;fn=g[:,None]*(1-mix)+vn[T]*mix;fn/=np.linalg.norm(fn,axis=2)[...,None]+1e-9
            e=1.3/W;VV.append(Q.reshape(-1,3));NN.append(fn.reshape(-1,3));UU.append((U[:,None]+np.array([[-e,-e],[e,-e],[0,e]])).reshape(-1,2));TT.append(np.arange(len(Q)*3)+o);o+=len(Q)*3
        V=np.concatenate(VV).astype('<f4');N=np.concatenate(NN).astype('<f4');U=np.concatenate(UU).astype('<f4');T=np.concatenate(TT)
        # share corners that are really the same
        key=np.round(np.c_[V*2000,N*60,U*W*4]).astype(np.int64);_,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();V,N,U=V[ix],N[ix],U[ix];T=inv[T].astype('<u4' if len(ix)>65535 else '<u2')
        pr=dict(attributes=dict(POSITION=add(V,5126,'VEC3',34962,True),NORMAL=add(N,5126,'VEC3',34962),TEXCOORD_0=add(U,5126,'VEC2',34962)),indices=add(T,5125 if len(ix)>65535 else 5123,'SCALAR',34963),material=A[name].get('material',0))
        if new in A:[m for m in j['meshes'] if m['name']==new][0]['primitives'][0]=pr
        else:j['meshes'].append(dict(name=new,primitives=[pr]));j['nodes'].append(dict(name=new,mesh=len(j['meshes'])-1));j['scenes'][0]['nodes'].append(len(j['nodes'])-1)
        print(new,len(T)//3,'tris',len(V),'corners',flush=True)
    # drop what nothing uses any more
    used=sorted({a for m in j['meshes'] for p in m['primitives'] for a in [*p['attributes'].values(),p['indices']]});out=b'';bv=[];ac=[];mp={}
    for a in used:
        x=arr(j,bytes(b),a);e={k:v for k,v in j['accessors'][a].items() if k not in('bufferView','byteOffset')};out+=b'\0'*(-len(out)%4);bv.append(dict(buffer=0,byteOffset=len(out),byteLength=x.nbytes));out+=x.tobytes();e['bufferView']=len(bv)-1;mp[a]=len(ac);ac.append(e)
    for m in j['meshes']:
        for p in m['primitives']:p['attributes']={k:mp[v] for k,v in p['attributes'].items()};p['indices']=mp[p['indices']]
    j['accessors']=ac;j['bufferViews']=bv;j['buffers']=[dict(byteLength=len(out))];wr(f,j,out);packglb.glb(f)
if __name__=='__main__':
    for k in sys.argv[1:] or JOBS:run(k)
