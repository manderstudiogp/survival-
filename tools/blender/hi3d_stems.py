"""plantkit / fern cliffs: pieces of a plant that hang free in the air (the sheet lost their stems) get a thin stem to the nearest part that stands.
python3 stems.py"""
import json,os,shutil,numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
for k,n,src in json.load(open('jobs.json')):
    if k!='plantkit' and n not in('fern_cliff','sprout_cliff'):continue
    p=f'out/{src}_lo.npz';q=f'nostem/{src}_lo.npz'
    if not os.path.exists(q):shutil.copy(p,q)
    Z=dict(np.load(q));P,N,U,I=Z['lo_p'].astype(float),Z['lo_n'],Z['lo_uv'],Z['lo_i'].reshape(-1,3);SZ=np.ptp(P,0).max();T=cKDTree(P)
    pr=T.query_pairs(SZ*.018,output_type='ndarray');e=np.r_[pr,I[:,:2],I[:,1:]];nc,L=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(P),)*2),directed=False)
    cnt=np.bincount(L);low=np.array([P[L==c,1].min() for c in range(nc)]);big=cnt.argmax();ok={big}|{c for c in range(nc) if low[c]<P[:,1].min()+.08*SZ and cnt[c]>30};add=[[],[],[],[]];ns=0;dead=[]
    for c in sorted(set(range(nc))-ok,key=lambda c:low[c]):
        m=L==c;A=P[m];g=np.isin(L,list(ok));G=np.nonzero(g)[0]
        if cnt[c]<14 and np.ptp(A,0).max()<.05*SZ:dead.append(c);continue   # crumbs
        if not n.startswith(('flowers','cattails','reeds','shrub_f','shrub_g','shrub_y','rock_f')):
            if cnt[c]<.04*len(P):dead.append(c)   # loose bits of bushes, ferns and logs just go
            continue
        a=A[A[:,1].argmin()];B=P[G];d=np.linalg.norm(B-a,axis=1)+np.where(B[:,1]>a[1]-.02*SZ,SZ,0)*.6;j=G[d.argmin()];b=P[j];ax=b-a;ln=np.linalg.norm(ax)
        if ln<1e-6:continue
        ax/=ln;u=np.cross(ax,[.3,.1,.9]);u/=np.linalg.norm(u);w=np.cross(ax,u);r=SZ*.011;a=a+(A.mean(0)-a)*.25;mid=(a+b)/2+np.array([0,-.06*ln,0])+ (np.array([a[0],0,a[2]])-np.array([b[0],0,b[2]]))*.12;o=len(P)+len(add[0])
        for s,(pt,rr) in enumerate(((a,r*.8),(mid,r),(b,r*1.3))):
            for h in range(3):
                dr=u*np.cos(h*2.0944)+w*np.sin(h*2.0944);add[0].append(pt+dr*rr);add[1].append(dr);add[2].append(U[j])
        for s in range(2):
            for h in range(3):
                q0,q1=o+s*3+h,o+s*3+(h+1)%3;add[3]+=[q0,q0+3,q1,q1,q0+3,q1+3]
        ns+=1;ok.add(c)
    keep=~np.isin(L[I[:,0]],dead);Z['lo_i']=np.r_[I[keep].ravel(),np.array(add[3],int)]
    if ns:Z['lo_p']=np.r_[P,add[0]].astype(np.float32);Z['lo_n']=np.r_[N,add[1]].astype(np.float32);Z['lo_uv']=np.r_[U,add[2]].astype(np.float32)
    np.savez(p,**Z);print(n,'stems',ns,'crumbs',len(dead))
