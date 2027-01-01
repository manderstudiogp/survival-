import cv2,numpy as np,sys
from PIL import Image
a=np.load('/tmp/hall0.npy');a=np.clip(a,0,4)**(1/2.2);b=cv2.bilateralFilter(a,5,.045,1.6);l=b.mean(2,keepdims=True);a=l+(b-l)*.92
bl=cv2.GaussianBlur(a,(0,0),2.2);a=a+(a-bl)*.55
a=np.clip(a,0,1.15);a=a**.80;a=a/(1+.12*a**4);rg=np.random.default_rng(1);a=a*255+rg.uniform(-.5,.5,a.shape[:2])[:,:,None]
cv2.imwrite('/tmp/hall0.png',np.clip(a,0,255).round().astype(np.uint8)[:,:,::-1]);im=Image.open('/tmp/hall0.png').convert('RGB');im.save('models/crypt0_color.webp',quality=92,method=6);im.crop((600,600,1200,1200)).save('/tmp/hc.png')
