"""Splash film (Dec 26 u): 120 000 drops thrown up by a wave hitting rock, with air drag, wind-torn mist and fall back; drawn as a 32 picture film.
models/splash_film.webp 8 x 4 pictures of 256 px: R = how thick, G = how lit from above, B = fine drops.  python3 tools/blender/splashsim.py"""
import numpy as np,cv2
from PIL import Image
R=np.random.RandomState(8);n=120000;S=256;F=32;DT=1/60
# jets: the crown is thrown in fingers, not evenly
k=26;ang=np.sort(R.normal(0,.42,k));pw=R.uniform(.45,1,k)*np.exp(-(ang/.62)**2);j=R.choice(k,n,p=pw**1.5/(pw**1.5).sum())
t0=np.abs(R.normal(0,.10,n))+R.uniform(0,.10,k)[j];a=ang[j]*1.15+R.normal(0,.03,n)+R.normal(0,.12,n)*(R.rand(n)<.3);v=8.6*pw[j]*R.beta(1.9,1.25,n);x=ang[j]*.75+R.normal(0,.05,n);y=np.zeros(n)
vx=np.sin(a)*v*.62;vy=np.cos(a)*v;sz=R.beta(1.1,4.5,n);drag=.18+1.9*(1-sz)**4;mist=sz<.10
f=lambda z:(lambda a:cv2.GaussianBlur(np.tile(a,(3,3)),(0,0),z)[64:128,64:128])(R.randn(64,64).astype(np.float32))
nx,ny=f(4)*9,f(4)*9;out=np.zeros((4*S,8*S,3),np.float32);D=[]
W=3.1;x0,y0=-W/2,-.18
for i in range(F*3+1):
    al=(i*DT*.95)>=t0
    if i%3==0 and i//3<F:
        q=al&(y>-.05);px=(x[q]-x0)/W*S;py=S-(y[q]-y0)/W*S;m=mist[q];w=np.where(m,.35,1.0)*np.where(sz[q]>.3,1.6,1);ag=i*DT*.95
        def h(s,ww):return cv2.GaussianBlur(np.histogram2d(py[s],px[s],bins=S,range=[[0,S],[0,S]],weights=ww[s])[0].astype(np.float32),(0,0),.55)
        big=h(~m,w);mi=h(m,w);soft=cv2.GaussianBlur(big,(0,0),1.1+2.0*ag);haze=cv2.GaussianBlur(mi+big*.25,(0,0),4+9*ag);D.append((big,soft,haze,ag))
    d=DT*.95;ix=((x*9+40)%64).astype(int);iy=((y*9+40)%64).astype(int);tb=(1-sz)*1.6
    vx+=al*(-drag*vx+nx[iy,ix]*tb)*d;vy+=al*(-9.81-drag*vy+ny[iy,ix]*tb*.8)*d;x+=al*vx*d;y+=al*vy*d
for c,(big,soft,haze,ag) in enumerate(D):
    th=1-np.exp(-(soft*.15+haze*.15));fd=1-np.clip((ag-1.35)/.75,0,1)**1.3;
    # light from above: what lies over a drop shades it
    ab=np.cumsum(cv2.GaussianBlur(soft+haze*.5,(0,0),2),0);li=np.exp(-ab*.0022)*.5+.5;fine=1-np.exp(-big*.3)
    e=np.ones((S,S),np.float32);b=np.minimum(np.arange(S),np.arange(S)[::-1]);g=np.clip(b/14,0,1);e*=g[None,:]*np.clip((np.arange(S))/14,0,1)[:,None]*np.clip((S-np.arange(S))/10,0,1)[:,None]
    yy,xx=c//8*S,c%8*S;out[yy:yy+S,xx:xx+S]=np.dstack([th*fd*e,li,fine*fd*e])
Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save('models/splash_film.webp',quality=84,method=5)
o=out[...,0]*1.0;cv2.imwrite('/home/claude/work/c2.jpg',cv2.resize(np.clip((np.maximum(o,out[...,2]*.9)*out[...,1])[...,None]*np.array([235,240,240])+(1-np.maximum(o,out[...,2]*.9))[...,None]*np.array([90,80,60]),0,255).astype(np.uint8),(1600,800)))
