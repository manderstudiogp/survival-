# sheet -> hi/<kit>_<name>.npz : weld, connected parts, parts grouped by overlapping boxes
import json,sys,numpy as np,os,cv2
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as CC
src,kit,gap=sys.argv[1],sys.argv[2],float(sys.argv[3]);B='/home/claude/bake/';os.makedirs(B+'hi',exist_ok=True);os.makedirs(B+'out',exist_ok=True)
d=np.fromfile(src,np.uint8);k=int(d[12:16].view('<u4')[0]);j=json.loads(d[20:20+k].tobytes());b=d[28+k:]
def acc(i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);T={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']];c={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
    return b[o:o+a['count']*c*np.dtype(T).itemsize].view(T).reshape(-1,c)
p=j['meshes'][0]['primitives'][0];V=acc(p['attributes']['POSITION']);UV=acc(p['attributes']['TEXCOORD_0']);I=acc(p['indices']).reshape(-1,3).astype(np.int64)
print(kit,V.min(0),V.max(0),len(I),[{q:n[q] for q in n if q!='name'} for n in j['nodes']][:3])
v=j['bufferViews'][j['images'][0]['bufferView']];o=v.get('byteOffset',0);open(B+kit+'.img','wb').write(b[o:o+v['byteLength']].tobytes())
_,w=np.unique(V.round(5),axis=0,return_inverse=True);w=w.ravel();F=w[I];n=w.max()+1
nc,l=CC(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(n,n)),directed=False);fl=l[F[:,0]]
lo=np.full((nc,3),9.);hi=-lo;C=V[I]
np.minimum.at(lo,fl,C.min(1));np.maximum.at(hi,fl,C.max(1));cnt=np.bincount(fl,minlength=nc);print(nc,'parts')
g=list(range(nc));f=lambda x:x if g[x]==x else f(g[x])
# grid cells: 4 x 2 on the sheet (x, y)
json.dump([[*map(float,lo[q]),*map(float,hi[q]),int(cnt[q])] for q in range(nc)],open(B+kit+'_parts.json','w'))
P=[q for q in range(nc) if cnt[q]>0]
for a in P:
    for c in P:
        if c>a and (lo[a]-gap<hi[c]).all() and (lo[c]-gap<hi[a]).all():g[f(a)]=f(c)
G={}
for q in P:G.setdefault(f(q),[]).append(q)
for q,m in sorted(G.items(),key=lambda t:-sum(cnt[t[1]])):
    s=sum(cnt[m]);print(s,len(m),lo[m].min(0).round(3),hi[m].max(0).round(3))
np.savez(B+kit+'_all.npz',V=V,UV=UV,I=I,fl=fl)
