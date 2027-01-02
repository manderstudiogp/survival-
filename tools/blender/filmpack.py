# packs filmbough.py pictures: models/bough.webp (R light, G wood, B one number per leaf, A shape) and models/bough_n.webp (normal). 2 x 2 tiles: pineA pineB / maple birch
import numpy as np,sys
from PIL import Image
from scipy.ndimage import distance_transform_edt as E
I,O=sys.argv[1]+'/',sys.argv[2]+'/';T=768;c=np.zeros((T*2,T*2,4),np.uint8);n=np.zeros((T*2,T*2,3),np.uint8)
for i,k in enumerate(['pineA','pineB','maple','birch']):
    a=np.asarray(Image.open(I+k+'_lit.png').convert('RGBA')).astype(np.float32)/255;w=np.asarray(Image.open(I+k+'_wood.png').convert('RGBA')).astype(np.float32)/255;q=np.asarray(Image.open(I+k+'_nor.png').convert('RGBA')).astype(np.float32)/255
    m=a[...,3];l=a[...,0];s=m>.6;lo,hi=np.percentile(l[s],[2,98]);l=np.clip((l-lo)/(hi-lo),0,1)*.92+.06
    ix=E(~s,return_distances=False,return_indices=True);l=l[ix[0],ix[1]];g=w[...,0][ix[0],ix[1]];h=np.asarray(Image.open(I+k+'_hue.png').convert('RGBA')).astype(np.float32)[...,0]/255;h=h[ix[0],ix[1]];v=q[...,:3][ix[0],ix[1]]
    y,x=i//2*T,i%2*T;c[y:y+T,x:x+T]=(np.stack([l,g,h,m],-1)*255).astype(np.uint8);n[y:y+T,x:x+T]=(v*255).astype(np.uint8)
Image.fromarray(c).save(O+'bough.webp',quality=90,alpha_quality=95,method=6,exact=True);Image.fromarray(n).save(O+'bough_n.webp',quality=88,method=6)
b=np.full((T*2,T*2,3),(38,54,78),np.float32);f=c.astype(np.float32)/255;col=np.zeros_like(b)
for i,k in enumerate([(62,92,58),(62,92,58),(226,104,34),(238,180,52)]):y,x=i//2*T,i%2*T;col[y:y+T,x:x+T]=k
col=col*(1+np.array([.25,1.0,.35])*(f[...,2:3]-.5));col=col*(1-f[...,1:2])+np.array([92,66,48])*f[...,1:2];b=b*(1-f[...,3:])+col*(.35+1.05*f[...,:1])*f[...,3:];Image.fromarray(b.clip(0,255).astype(np.uint8)).resize((1100,1100)).save('/tmp/co.jpg',quality=92)
