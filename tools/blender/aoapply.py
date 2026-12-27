"""python3 aoapply.py kit ao.png [amount=.8] : multiplies the baked light into models/kit_color.webp. The untouched sheet is taken from git (run once per kit, from the version before)"""
import sys,cv2,numpy as np
k,f=sys.argv[1:3];am=float(sys.argv[3]) if len(sys.argv)>3 else .8;p='models/%s_color.webp'%k;im=cv2.imread(p,cv2.IMREAD_UNCHANGED);h,w=im.shape[:2];a=cv2.resize(cv2.imread(f,0),(w,h),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
a=np.clip(a/.92,0,1);a=1-am*(1-a);a=np.where(a<.55,.55-(.55-a)*.45,a)   # rooms stay readable: the darkest corners are lifted
out=im.copy()
for c,e in((0,1.12),(1,1.0),(2,.84)):out[...,c]=np.clip(im[...,c]*a**e+.5,0,255).astype(np.uint8)   # shadows stay warm
from PIL import Image
o=cv2.cvtColor(out,cv2.COLOR_BGRA2RGBA) if out.shape[2]==4 else cv2.cvtColor(out,cv2.COLOR_BGR2RGB);Image.fromarray(o).save(p,quality=int(sys.argv[4]) if len(sys.argv)>4 else 82,method=5)
