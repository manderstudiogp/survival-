import bpy,json,numpy as np,cv2,sys
B='/home/claude/bake/';Z=np.load(B+'stonekit_all.npz');V,UV,I,fl=Z['V'].astype(float),Z['UV'],Z['I'],Z['fl'];im=cv2.imread(B+'stonekit.img')[:,:,::-1]
im=cv2.GaussianBlur(im,(0,0),6)
out={}
for k in range(8):
    f=I[fl==k];u,i=np.unique(f,return_inverse=True);v=V[u];uv=UV[u];f=i.reshape(-1,3)
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);A=np.linalg.norm(fn,axis=1)/2;fn/=np.maximum(2*A[:,None],1e-12)
    # the broad top face: direction with most area within 18 degrees, among those facing up/front
    c=fn[np.random.RandomState(1).choice(len(fn),900)];c=c[(c[:,1]>.1)|(c[:,2]>.3)];s=((c@fn.T)>.95)@A;w=c[s.argmax()];w=(fn*(A*((fn@w)>.93))[:,None]).sum(0);w/=np.linalg.norm(w)
    t=np.cross(w,[0,1,0]);K=np.array([[0,-t[2],t[1]],[t[2],0,-t[0]],[-t[1],t[0],0]]);R=np.eye(3)+K+K@K/(1+w[1]);v=(v-v.mean(0))@R.T
    lo,hi=v.min(0),v.max(0);W=max(hi[0]-lo[0],hi[2]-lo[2]);v=(v-[(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2])/W
    px=(uv*4096).astype(int).clip(0,4095);col=im[px[:,1],px[:,0]]/255.
    out[f's{k}_v']=v;out[f's{k}_f']=f;out[f's{k}_c']=col;print(k,'up',w.round(2),'size',((hi-lo)/W).round(2),'colour',col.mean(0).round(2))
np.savez(B+'stones.npz',**out)
