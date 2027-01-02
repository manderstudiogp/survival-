# Jan 1 t: the Wendigo's skin from grey metal to wood and bone. In: orig_color.webp, out: wendigo_color.webp
import sys,numpy as np
from PIL import Image,ImageFilter
im=Image.open(sys.argv[1]).convert('RGB');a=np.asarray(im).astype(np.float32)/255
r,g,b=a[...,0],a[...,1],a[...,2];L=a@np.array([.3,.59,.11],np.float32);S=lambda x,l,h:(lambda t:t*t*(3-2*t))(np.clip((x-l)/(h-l),0,1))
teal=S(b-r,.16,.34)*S(b,.38,.62)             # really glowing parts stay
bone=S(r-b,.06,.16)*S(L,.50,.70)             # skull, claws, teeth
blur=np.asarray(Image.fromarray((L*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7*L.shape[0]/2048))).astype(np.float32)/255
d=np.clip(L+(L-blur)*.9,0,1)                 # grain of the wood stands out
t=np.clip(d/.55,0,1)**.80
K=np.array([[.050,.030,.022],[.235,.135,.080],[.470,.300,.185],[.700,.520,.350]],np.float32);x=t*3;i=np.clip(x.astype(int),0,2);f=(x-i)[...,None];w=K[i]*(1-f)+K[i+1]*f
q_=L.shape[0]//2048;rng=np.random.default_rng(4);n=np.zeros(L.shape,np.float32)
for s in(8*q_,32*q_,128*q_):
    n+=np.asarray(Image.fromarray((rng.random((L.shape[0]//s,L.shape[1]//s))*255).astype(np.uint8)).resize(L.shape[::-1],Image.BICUBIC)).astype(np.float32)/255/3
w*=(.80+.40*n)[...,None];m=S(n,.60,.70)[...,None]*S(t,.2,.5)[...,None]*.35;w=w*(1-m)+np.array([.20,.25,.13])*m     # a little moss
bo=np.clip(a*np.array([1.08,1.0,.84])*1.04,0,1);te=np.clip(np.stack([r*.35,g*1.0+.03,b*.86],-1),0,1)
o=w*(1-bone[...,None])+bo*bone[...,None];o=o*(1-teal[...,None])+te*teal[...,None]
Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(sys.argv[2],quality=88,method=6)
