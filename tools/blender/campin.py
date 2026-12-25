"""Dec 24 d: tent + camp pieces from the owner's sheets, each moved onto the game's own mesh (same place, size, turn) -> hi/campkit_*.npz, and his paper mountains -> hi/mount.npz. After sheetsplit (campsrc, pcsrc)."""
import json,sys,numpy as np
from scipy.spatial import cKDTree
B='/home/claude/bake/';G='/home/claude/survival-/'
def src(k,gap):
    Z=np.load(B+k+'_all.npz');V,UV,I,fl=Z['V'].astype(float),Z['UV'],Z['I'],Z['fl'];P=json.load(open(B+k+'_parts.json'));n=len(P);g=list(range(n));f=lambda x:x if g[x]==x else f(g[x]);lo=np.array([p[:3] for p in P]);hi=np.array([p[3:6] for p in P])
    for a in range(n):
        for c in range(a+1,n):
            if P[a][6]>40 and P[c][6]>40 and (lo[a]-gap<hi[c]).all() and (lo[c]-gap<hi[a]).all():g[f(a)]=f(c)
    R={}
    for q in range(n):
        if P[q][6]>40:R.setdefault(f(q),[]).append(q)
    out=[]
    for m in R.values():
        k_=np.isin(fl,m);u,i=np.unique(I[k_],return_inverse=True);out.append((V[u],UV[u],i.reshape(-1,3).astype(np.int32)))
    return sorted(out,key=lambda t:-len(t[2]))
def fit(S,T):   # S -> T : scale, turn, shift (T = game mesh points)
    s=S[np.random.default_rng(1).choice(len(S),min(6000,len(S)),replace=False)];tr=cKDTree(T);best=None
    for a in np.linspace(0,2*np.pi,16,endpoint=False):
        c,n=np.cos(a),np.sin(a);R=np.array([[c,0,n],[0,1,0],[-n,0,c]]);k=np.linalg.norm(T-T.mean(0),axis=1).mean()/np.linalg.norm(s-s.mean(0),axis=1).mean();t=T.mean(0)-k*(R@s.mean(0))
        for it in range(26):
            q=k*s@R.T+t;d,i=tr.query(q);w=d<=np.quantile(d,.85);x,y=s[w],T[i[w]];mx,my=x.mean(0),y.mean(0);U,D,Vt=np.linalg.svd((y-my).T@(x-mx));E=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]);R=U@E@Vt;k=(D*np.diag(E)).sum()/((x-mx)**2).sum();t=my-k*R@mx
        e=np.median(tr.query(k*s@R.T+t)[0]);b=np.median(cKDTree(k*s@R.T+t).query(T[::max(1,len(T)//3000)])[0]);
        if best is None or e+b<best[0]:best=(e+b,k,R,t)
    return best
b=open(G+'models/campkit.glb','rb').read();n=int.from_bytes(b[12:16],'little');j=json.loads(b[20:20+n]);bb=b[28+n:]
def pos(m):a=j['accessors'][m['primitives'][0]['attributes']['POSITION']];v=j['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',12);return np.array([np.frombuffer(bb,'<f4',3,o+i*st) for i in range(a['count'])],float)
S=src('campsrc',.004);print([len(s[2]) for s in S])
for m in j['meshes']:
    T=pos(m);c=[]
    for q,s in enumerate(S):
        r=np.sort(np.ptp(s[0],0));t=np.sort(np.ptp(T,0));h=np.ptp(s[0][:,1])/np.ptp(T[:,1]);
        c.append((*fit(s[0],T),q))
    e=min(c,key=lambda t:t[0]/np.ptp(T,0).max());s=S[e[4]];v=e[1]*s[0]@e[2].T+e[3];nm=m['name'][5:];np.savez(B+f'hi/campkit_{nm}.npz',v=v.astype(np.float32),uv=s[1],f=s[2],img='campsrc.img',kit='campkit');print(nm,'piece',e[4],'fit',round(e[0],4),'size',np.ptp(T,0).round(2),np.ptp(v,0).round(2))
