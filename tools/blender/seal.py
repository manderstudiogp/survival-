"""Close the hairline gaps along the picture seams of a decimated character or animal: every open-edge corner is moved onto the open edge facing it.
Triangles, UVs and skin weights stay. python3 seal.py <glb> [max gap, share of size]"""
import json,sys,numpy as np
from scipy.spatial import cKDTree
from cracks import load,bnd
TOL=float(sys.argv[2]) if len(sys.argv)>2 else .012;p=sys.argv[1];j,b=load(p)
def view(i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];n={'VEC3':3,'SCALAR':1}[a['type']];return np.frombuffer(b,{5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],a['count']*n,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
def facing(pos,B):
    """nearest point on an open edge that is not next to the corner itself"""
    nb={};
    for x,y in B:nb.setdefault(x,set()).add(y);nb.setdefault(y,set()).add(x)
    V=np.array(sorted(nb));T=np.linspace(.0,1,7);S=(pos[B[:,0]][:,None]*(1-T)[:,None]+pos[B[:,1]][:,None]*T[:,None]).reshape(-1,3);E=np.repeat(np.arange(len(B)),7);t=cKDTree(S);d,i=t.query(pos[V],k=60);out={}
    for n,v in enumerate(V):
        near=nb[v]|{v};near|=set().union(*(nb[x] for x in nb[v]))
        for dd,k in zip(d[n],i[n]):
            x,y=B[E[k]]
            if x in near or y in near:continue
            e=pos[y]-pos[x];u=np.clip(((pos[v]-pos[x])@e)/(e@e+1e-20),0,1);q=pos[x]+e*u;out[v]=(np.linalg.norm(q-pos[v]),x,y,u,q);break
    return out
for m in j['meshes']:
    a=m['primitives'][0]['attributes'];P=view(a['POSITION']);N=view(a['NORMAL']);I=view(m['primitives'][0]['indices']).reshape(-1,3).astype(int);SZ=np.ptp(P,0).max();q,pos,B=bnd(P.astype(float),I,SZ)
    f=facing(pos,B);g0=np.array([x[0] for x in f.values()])/SZ;P0=pos.copy();nor=np.zeros_like(pos);np.add.at(nor,q,N)
    # 1: corners that face a corner meet half way
    ends={}
    for v,(d,x,y,u,_) in f.items():
        if d<TOL*SZ:ends[v]=min((x,y),key=lambda w:np.linalg.norm(pos[w]-pos[v]))
    par=np.arange(len(pos));fd=lambda i:i if par[i]==i else fd(par[i])
    for v,w in ends.items():
        if ends.get(w)==v and v<w:
            L=min(np.linalg.norm(P0[v]-P0[x]) for x in (set(B[(B==v).any(1)].ravel())-{v}))
            if np.linalg.norm(P0[v]-P0[w])<max(TOL*.6*SZ,.5*L) and np.linalg.norm(P0[v]-P0[w])<TOL*SZ:par[fd(w)]=fd(v)
    r=np.array([fd(i) for i in range(len(pos))]);c=np.bincount(r,minlength=len(pos));M=np.stack([np.bincount(r,pos[:,k],len(pos)) for k in range(3)],1)/np.maximum(c,1)[:,None];nr=np.stack([np.bincount(r,nor[:,k],len(pos)) for k in range(3)],1);pos=M[r];nor=nr[r];done=c[r]>1
    # 2: the rest slide onto the edge they face
    for _ in range(3):
        for v,(d,x,y,u,s) in f.items():
            if done[v] or d>=TOL*SZ:continue
            e=pos[y]-pos[x];u=np.clip(((pos[v]-pos[x])@e)/(e@e+1e-20),0,1);pos[v]=pos[x]+e*u;nn=nor[x]*(1-u)+nor[y]*u;nor[v]=nor[v]+nn/(np.linalg.norm(nn)+1e-9)*np.linalg.norm(nor[v])
    P[:]=pos[q];sm=np.isin(q,list(f));n=nor[q]/(np.linalg.norm(nor[q],axis=1,keepdims=True)+1e-9);N[sm]=n[sm];ac=j['accessors'][a['POSITION']];ac['min'],ac['max']=P.min(0).tolist(),P.max(0).tolist()
    left=[]
    for v,(d,x,y,u,s) in f.items():
        e=pos[y]-pos[x];w=np.clip(((pos[v]-pos[x])@e)/(e@e+1e-20),0,1);left.append(np.linalg.norm(pos[x]+e*w-pos[v]))
    left=np.array(left)/SZ;print(m.get('name'),'open corners',len(f),'gap % of size: before mean',(g0.mean()*100).round(3),'p95',(np.quantile(g0,.95)*100).round(2),'after',(left.mean()*100).round(3),(np.quantile(left,.95)*100).round(3),'moved max %',(np.linalg.norm(pos-P0,axis=1).max()/SZ*100).round(2))
J=json.dumps(j,separators=(',',':')).encode();J+=b' '*(-len(J)%4);open(p,'wb').write(b'glTF'+np.array([2,28+len(J)+len(b),len(J)],'<u4').tobytes()+b'JSON'+J+np.array([len(b)],'<u4').tobytes()+b'BIN\0'+bytes(b))
