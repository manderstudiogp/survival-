"""Dec 24: hand at sheet size with a light mesh from fast_simplification (as catdump.py) -> hi/hand_hand.npz. args: tris"""
import sys,numpy as np,fast_simplification as fs
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
D=dict(np.load('hi/hand_hand.npz'));V=D['v']/27 if np.ptp(D['v'][:,2])>5 else D['v'];F=D['f'];q=np.unique(np.round(V*3e5).astype(np.int64),axis=0,return_inverse=True)[1].ravel();W=np.zeros((q.max()+1,3),np.float32);W[q]=V;F=q[F];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
n,L=cc(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(len(W),)*2),directed=False);c=np.bincount(L[F[:,0]],minlength=n);print('pieces',sorted(c)[-8:]);F=F[c[L[F[:,0]]]>1500]
lv,lf=fs.simplify(W,F.astype(np.int32),target_count=int(sys.argv[1]),agg=5);print('light',len(lf));D.update(v=V.astype(np.float32),lv=lv.astype(np.float32),lf=lf.astype(np.int32));np.savez('hi/hand_hand.npz',**D)
