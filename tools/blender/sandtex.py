"""models/sand.webp: 1024 tile. R grain and wind ripples (height), G slope of the ripples, B pebbles. python3 -I sandtex.py <models dir>"""
import sys,numpy as np
from PIL import Image
n=1024;R=np.random.default_rng(4);f=np.fft.fftfreq(n)*n;FX,FY=np.meshgrid(f,f);K=np.hypot(FX,FY)+1e-9
def band(lo,hi,an=None):
    w=np.exp(-(np.log(K/np.sqrt(lo*hi))/np.log(hi/lo))**2*3);w[0,0]=0
    if an:a=np.arctan2(FY,FX);w=w*np.exp(-(np.sin(a-an)/.28)**2)
    q=np.fft.ifft2(np.fft.fft2(R.normal(size=(n,n)))*w).real;return q/q.std()
rip=band(11,19,1.2);rip=np.tanh(rip*.9);m=np.clip(band(1.5,4)*.5+.45,0,1);gr=band(160,420);mid=band(20,70)
h=rip*m*.55+gr*.34+mid*.16;r=.5+h*.19
sl=np.roll(rip*m,2,0)-np.roll(rip*m,-2,0);g=.5+sl*.5+gr*.04
# pebbles: round stones of three sizes, tiling
b=np.zeros((n,n));Y,X=np.mgrid[0:n,0:n]
for s,c in((15,520),(9,1500),(5,3600)):
    for _ in range(c):
        x,y=R.integers(0,n,2);a=s*R.uniform(.7,1.3);e=R.uniform(.65,1);t=R.uniform(0,3.14);p=int(a)+2
        dx,dy=np.meshgrid(np.arange(-p,p+1),np.arange(-p,p+1));u=dx*np.cos(t)+dy*np.sin(t);v=(-dx*np.sin(t)+dy*np.cos(t))/e;d=(u*u+v*v)/(a*a);z=np.sqrt(np.clip(1-d,0,1))*R.uniform(.55,1);z*=1-.25*(dx+dy)/(2*p)
        iy=(y+dy)%n;ix=(x+dx)%n;b[iy,ix]=np.where(d<1,np.maximum(z,b[iy,ix]*.35),b[iy,ix])
Image.fromarray((np.clip(np.stack([r,g,b],-1),0,1)*255).astype('u1')).save(sys.argv[1]+'/sand.webp',quality=86,method=6)
