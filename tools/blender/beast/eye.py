import numpy as np,cv2
D=np.load('/home/claude/bake/hi/cat_Wolf.npz',allow_pickle=True);v=D['v'];uv=D['uv']
im=cv2.imread('/home/claude/bake/anim_Wolf.img') if True else None
import os
if im is None:
    from PIL import Image;Image.MAX_IMAGE_PIXELS=None;im=np.array(Image.open('/home/claude/bake/anim_Wolf.img').convert('RGB'))[:,:,::-1]
H,W=im.shape[:2];c=im[(uv[:,1]*(H-1)).astype(int).clip(0,H-1),(uv[:,0]*(W-1)).astype(int).clip(0,W-1)][:,::-1]
np.save('wolf_vc.npy',c)
m=(v[:,2]>.35)&(v[:,2]<.62)&(v[:,1]>.6)&(v[:,1]<.8)
br=c.min(1);w=m&(br>150)
for s in(1,-1):
    q=v[w&(np.sign(v[:,0])==s)]
    print(s,len(q),q.min(0) if len(q) else'',q.max(0) if len(q) else'',np.median(q,0) if len(q) else'')
    k=q[np.linalg.norm(q-np.median(q,0),axis=1)<.03];A=np.c_[2*k,np.ones(len(k))];x=np.linalg.lstsq(A,(k**2).sum(1),rcond=None)[0];print('sphere',x[:3],np.sqrt(x[3]+(x[:3]**2).sum()),len(k))
red=m&(c[:,0].astype(int)-c[:,1]>45);
for s in(1,-1):
    q=v[red&(np.sign(v[:,0])==s)];print('red',s,len(q),np.median(q,0) if len(q) else'')
