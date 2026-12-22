"""owner's original animal, moved into the game model's pose -> hi/cat_<mesh>.npz for rebake2.py. python3 -I catdump.py <glb> <mesh> <hi glb> <img>"""
import sys,json,numpy as np
from scipy.spatial import cKDTree
glb,name,hi,img=sys.argv[1:5]
def rd(p,name=None):
    d=open(p,'rb').read();k=int.from_bytes(d[12:16],'little');j=json.loads(d[20:20+k]);b=d[28+k:]
    def A(i):q=j['accessors'][i];v=j['bufferViews'][q['bufferView']];n={'VEC3':3,'VEC2':2,'SCALAR':1}[q['type']];return np.frombuffer(b,{5126:'<f4',5125:'<u4',5123:'<u2'}[q['componentType']],q['count']*n,v.get('byteOffset',0)+q.get('byteOffset',0)).reshape(-1,n)
    m=[m for m in j['meshes'] if name in(None,m.get('name'))][0]['primitives'][0];t=m['attributes'];return A(t['POSITION']).astype(float),A(m['indices']).reshape(-1,3).astype(np.int32),A(t['TEXCOORD_0']),A(t['NORMAL']) if 'NORMAL' in t else None
P,I,U,N=rd(glb,name);H,HI,HU,_=rd(hi);best=None
for c,s in((1,0),(0,1),(-1,0),(0,-1)):
    R=np.c_[H[:,0]*c+H[:,2]*s,H[:,1],-H[:,0]*s+H[:,2]*c];R*=np.ptp(P[:,1])/np.ptp(R[:,1]);R+=(P.min(0)+P.max(0))/2-(R.min(0)+R.max(0))/2;d=cKDTree(R[::20]).query(P[::10])[0].mean()
    if best is None or d<best[0]:best=(d,R)
R=best[1]
# settle small offsets (the decimated box is not exactly the original's)
T=cKDTree(R[::5])
for _ in range(8):
    d,i=T.query(P);k=d<np.quantile(d,.8);R+=(P[k]-R[::5][i[k]]).mean(0);T=cKDTree(R[::5])
V=R.astype(np.float32)
import fast_simplification as fs
S=float(np.ptp(R,0).max());q=np.unique(np.round(R/S*3e5).astype(np.int64),axis=0,return_inverse=True)[1].ravel();W=np.zeros((q.max()+1,3),np.float32);W[q]=V;F=q[HI];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
n,L=cc(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(len(W),)*2),directed=False);c=np.bincount(L[F[:,0]],minlength=n);F=F[c[L[F[:,0]]]>400]
lv,lf=fs.simplify(W,F.astype(np.int32),target_count=int(sys.argv[5]),agg=int(sys.argv[6]) if len(sys.argv)>6 else 2)
e=np.sort(np.r_[lf[:,:2],lf[:,1:],lf[:,[2,0]]],1);_,k=np.unique(e,axis=0,return_counts=True);print(name,'pieces',(c>400).sum(),'light',len(lf),'open edges',(k==1).sum(),'odd',(k>2).sum())
np.savez(f'/home/claude/bake/hi/cat_{name}.npz',v=V,uv=HU,f=HI,img=img,kit='catkit',lv=lv.astype(np.float32),lf=lf.astype(np.int32))
