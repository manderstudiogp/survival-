"""open seams: boundary vertices whose neighbour surface is near but not touching"""
import json,sys,numpy as np
from scipy.spatial import cKDTree
def load(p):
    d=open(p,'rb').read();k=int.from_bytes(d[12:16],'little');j=json.loads(d[20:20+k]);return j,bytearray(d[28+k:])
def arr(j,b,i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];n={'VEC4':4,'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']];return np.frombuffer(b,{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],a['count']*n,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
def bnd(P,I,SZ):
    q=np.unique(np.round(P/SZ*2e5).astype(np.int64),axis=0,return_inverse=True)[1].ravel();F=q[I];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];e=np.r_[F[:,:2],F[:,1:],F[:,[2,0]]];s=np.sort(e,1);u,c=np.unique(s,axis=0,return_counts=True);B=u[c==1];pos=np.zeros((q.max()+1,3));pos[q]=P;return q,pos,B
if __name__=='__main__':
    for n in sys.argv[1:]:
        j,b=load(f'/home/claude/survival-/models/{n}.glb');o=[]
        for m in j['meshes']:
            if (m.get('name') or '').endswith(('far','fluff','lite')):continue
            p=m['primitives'][0];P=arr(j,b,p['attributes']['POSITION']).astype(float);I=arr(j,b,p['indices']).reshape(-1,3).astype(int);SZ=np.ptp(P,0).max();q,pos,B=bnd(P,I,SZ);L=np.linalg.norm(pos[B[:,0]]-pos[B[:,1]],axis=1).sum()/SZ if len(B) else 0;o.append((m.get('name'),len(I),len(B),round(L,1)))
        print(n,o[:12])
