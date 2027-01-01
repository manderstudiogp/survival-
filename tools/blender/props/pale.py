"""The swimmer's own skin is bright teal all over: make it pale and wet like something that never sees light, and let only the eyes and the row of dots glow. python3 pale.py"""
import cv2,numpy as np
O='/home/claude/survival-/models/swimmer';M='/home/claude/m19/w/aquatic'
import scipy.ndimage as nd
c=cv2.imread(M+'_color.png');bad=c.max(2)<2;_,ii=nd.distance_transform_edt(bad,return_indices=True);c=c[ii[0],ii[1]];f=c.astype('f4')/255
v=f.max(2);top=np.clip(v-cv2.GaussianBlur(v,(0,0),14),0,1);teal=np.clip((np.minimum(f[...,0],f[...,1])-f[...,2]-.10)*6,0,1);g=np.clip((top-.10)*7,0,1)*teal*np.clip((v-.62)*6,0,1);g=cv2.GaussianBlur(g,(0,0),1.3);g=np.clip(g*1.4,0,1);print('glow',float((g>.3).mean()))
l=f@np.array([.11,.59,.30],'f4');d=l[...,None]+(f-l[...,None])*.62;k=np.clip((l-.18)/.62,0,1)[...,None];d=d*(.62+.50*k)*np.array([.98,1.0,1.02],'f4');d=d*(1-g[...,None])+np.array([.85,1.,.72],'f4')*g[...,None]
cv2.imwrite(O+'_color.webp',np.clip(d*255,0,255).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,91]);cv2.imwrite(O+'_glow.webp',cv2.resize((g*255).astype('u1'),(1024,1024),interpolation=3),[cv2.IMWRITE_WEBP_QUALITY,86]);cv2.imwrite('/tmp/sw.jpg',np.hstack([cv2.resize(np.clip(d*255,0,255).astype('u1'),(700,700)),cv2.cvtColor(cv2.resize((g*255).astype('u1'),(700,700)),cv2.COLOR_GRAY2BGR)]))
