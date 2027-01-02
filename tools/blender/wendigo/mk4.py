import numpy as np,cv2
from scipy.ndimage import distance_transform_edt as E
M='/home/claude/survival-/models/'
n=cv2.imread('normal4.png');c=cv2.imread('color4.png');T=np.load('/home/claude/wd/uvt.npy').copy();T[...,1]=1-T[...,1];m=np.zeros((4096,4096),np.uint8)
for t in (T*4096*16).round().astype(np.int32):cv2.fillConvexPoly(m,t,1,lineType=8,shift=4)
m=m>0;print('filled',m.mean())
ix=E(~m,return_distances=False,return_indices=True).astype(np.int32);n=n[ix[0],ix[1]];c=c[ix[0],ix[1]];cv2.imwrite('color4d.png',c)
x=cv2.resize(n,(2048,2048),interpolation=cv2.INTER_AREA).astype(np.float32)/127.5-1;x/=np.linalg.norm(x,axis=2,keepdims=True)+1e-6;cv2.imwrite(M+'wendigo_normal.webp',((x+1)*127.5).round().clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
f=c.astype('f4')/255;b,g,r=f[...,0],f[...,1],f[...,2];mx=np.maximum(b,g);S=lambda a,l,h:(lambda t:t*t*(3-2*t))(np.clip((a-l)/(h-l),0,1));sat=(mx-r)/np.maximum(mx,.02);k=S(sat,.42,.72)*(S(mx,.16,.55)*.55+S(mx,.50,.85)*.45);k=cv2.GaussianBlur(k,(0,0),1.6);print('glow',(k>.3).mean());cv2.imwrite(M+'wendigo_glow.webp',cv2.resize((k*255).astype(np.uint8),(2048,2048),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,84])
