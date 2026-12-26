"""leafy trees: three light meshes (near, phone, far), leaves and wood slimmed apart so the leaves keep their corners; each is baked on its own.  python3 fsim2.py name:near:lite:far:woodnear ..."""
import numpy as np,sys,fast_simplification as fs,cv2
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
from scipy.ndimage import uniform_filter
def clean(P,G,m):
    E=np.r_[G[:,:2],G[:,1:]];k,l=cc(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(P),len(P))));c=np.bincount(l[G[:,0]],minlength=k);return G[c[l[G[:,0]]]>=m]
def simp(P,G,t,agg):
    for s in(150000,40000,t):
        if s<t:continue
        for ag in range(agg,11):
            if len(G)<=s*1.06:break
            P,G=fs.simplify(P.astype(np.float32),G.astype(np.int32),target_count=int(s),agg=ag)
    return P,G
for a in sys.argv[1:]:
    n,*t=a.split(':');t=list(map(int,t));ONLY=len(t)>4;p=f'hi/{n}.npz';D=dict(np.load(p));D.pop('lv',None);D.pop('lf',None);v,f,uv=D['v'],D['f'],D['uv'];im=cv2.imread(str(D['img']));S=im.shape[0]
    H=float(v[:,1].max());c=im[(uv[:,1]*S).astype(int).clip(0,S-1),(uv[:,0]*S).astype(int).clip(0,S-1)][:,::-1].astype(float)/255;mx=c.max(1);sat=(mx-c.min(1))/np.maximum(mx,.02);green=(c[:,1]>c[:,0]*1.03)
    lf=((sat>.62)&(mx>.28))|(green&(sat>.2))
    if 'flower' in n:lf|=(mx>.7)&(sat<.35)&(v[:,1]>H*.3)
    q=H/60;ijk=np.floor((v-v.min(0))/q).astype(int)+2;sh=ijk.max(0)+3;A=np.zeros(sh);B=np.zeros(sh);np.add.at(A,tuple(ijk.T),lf);np.add.at(B,tuple(ijk.T),1);r=uniform_filter(A,3)/np.maximum(uniform_filter(B,3),1e-9);L=r[tuple(ijk.T)]>.42
    if 'sequoia' not in n:L&=v[:,1]>H*.16
    u,i=np.unique(v.round(4),axis=0,return_inverse=True);F=i.ravel()[f];ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0]);F=F[ok];fl=L[f[ok]].sum(1)>=2
    wood=clean(u,F[~fl],400);leaf=clean(u,F[fl],60)
    for s,T,W in(('',t[0],t[3]),('_L',t[1],int(t[3]*.6)),('_F',t[2],int(t[3]*.22))) if not ONLY else(('_M',t[4],int(t[3]*.33)),('_F',t[2],int(t[3]*.09))):
        P1,G1=simp(u,wood,W,3);P2,G2=simp(u,leaf,T-W,2 if not s else 4)
        G2=clean(P2,G2,2);e=.012*H if s=='_F' else .005*H   # what collapsing took away at the leaf edges
        cen=np.zeros((len(P2),3));q2=H/9;key=np.floor(P2/q2).astype(int);_,iv=np.unique(key,axis=0,return_inverse=True);iv=iv.ravel();cn=np.zeros((iv.max()+1,3));np.add.at(cn,iv,P2);cn/=np.bincount(iv)[:,None]
        d=P2-cn[iv];P2=P2+d/np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None]*e
        O=dict(D);O['lv']=np.r_[P1,P2].astype(np.float32);O['lf']=np.r_[G1,G2+len(P1)];np.savez(f'hi/{n}{s}.npz' if s else p,**O);print(n+s,'wood',len(G1),'leaf',len(G2),flush=True)
