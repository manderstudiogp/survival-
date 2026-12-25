import json,numpy as np,cv2
from scipy.spatial import cKDTree
import sys;sys.argv=['x'];src=open('/home/claude/survival-/tools/blender/campin.py').read().split("b=open(G+'models/campkit.glb'")[0];exec(src)
S=src_=src and None
exec("S=src('pcsrc',.0)") if False else None
Z=np.load(B+'pcsrc_all.npz');P=json.load(open(B+'pcsrc_parts.json'));V,UV,I,fl=Z['V'].astype(float),Z['UV'],Z['I'],Z['fl']
def piece(k):m=fl==k;u,i=np.unique(I[m],return_inverse=True);return V[u],UV[u],i.reshape(-1,3).astype(np.int32)
big=sorted(range(len(P)),key=lambda q:-P[q][6]);cen={q:((P[q][0]+P[q][3])/2,(P[q][1]+P[q][4])/2) for q in big};print({q:(P[q][6],[round(c,2) for c in cen[q]]) for q in big})
tent=[q for q in big if cen[q][0]<0 and abs(cen[q][1])<.1][0];mA=[q for q in big if cen[q][0]<0 and cen[q][1]>.3][0];mB=[q for q in big if cen[q][0]>0 and cen[q][1]>.3][0]
# tent onto the game's tent
s=open('/home/claude/survival-/index.html',encoding='utf-8').read();i=s.index('PLW_MODELS=');i=s.index('{',i);J,e=json.JSONDecoder().raw_decode(s[i:]);T=J['props']['Tent'];print({k:(v if not isinstance(v,str) else len(v)) for k,v in T.items() if k!='v'})
import base64
raw=np.frombuffer(base64.b64decode(T['v']),'<u2').astype(float);n=T['n'];q=raw[:n*3].reshape(-1,3) if len(raw)>=n*3 else None;lo,hi=np.array(T['lo']),np.array(T['hi']);pt=lo+q/65535*(hi-lo);print(pt.min(0),pt.max(0))
v,uv,f=piece(tent);best=fit(v,pt);w=best[1]*v@best[2].T+best[3];print('tent fit',best[0],np.ptp(w,0),np.ptp(pt,0));np.savez(B+'hi/campkit_tent.npz',v=w.astype(np.float32),uv=uv,f=f,img='pcsrc.img',kit='campkit')
import fast_simplification as fs
im=cv2.imread(B+'pcsrc.img')[:,:,::-1];O={}
for n_,k in(('a',mA),('b',mB)):
    v,uv,f=piece(k);qk=np.unique(np.round(v*3e5).astype(np.int64),axis=0,return_inverse=True)[1].ravel();W=np.zeros((qk.max()+1,3),np.float32);W[qk]=v;F=qk[f];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    lv,lf=fs.simplify(W,F.astype(np.int32),target_count=420,agg=7);c=lv[lf].mean(1);d,ix=cKDTree(v).query(c,k=24);px=(uv[ix]*im.shape[0]).astype(int).clip(0,im.shape[0]-1);col=np.median(im[px[...,1],px[...,0]].reshape(len(c),-1,3),axis=1)/255
    lv=lv-[lv[:,0].mean(),lv[:,1].min(),lv[:,2].mean()];lv/=np.ptp(lv[:,0]);O['v'+n_]=lv[lf].reshape(-1,3).astype(np.float32);O['c'+n_]=np.repeat(col,3,0).astype(np.float32);print('mount',n_,len(lf),np.ptp(lv,0).round(2))
np.savez(B+'mount.npz',**O)
