import numpy as np
from skimage import measure
class F:
    """signed distance on a half grid (x>=0 mirrored), y up, z forward"""
    def __init__(s,lo,hi,h):
        s.h=h;s.lo=np.array(lo,float);s.ax=[np.arange(a,b+h,h,dtype='f4') for a,b in zip(lo,hi)];s.X,s.Y,s.Z=np.meshgrid(*s.ax,indexing='ij');s.d=np.full(s.X.shape,9.,'f4')
    def cone(s,a,b,ra,rb,sx=1.):
        a,b=np.array(a,'f4'),np.array(b,'f4');ab=b-a;t=((s.X-a[0])*ab[0]+(s.Y-a[1])*ab[1]+(s.Z-a[2])*ab[2])/max((ab**2).sum(),1e-9);t=np.clip(t,0,1)
        return np.sqrt(((s.X-a[0]-t*ab[0])/sx)**2+(s.Y-a[1]-t*ab[1])**2+(s.Z-a[2]-t*ab[2])**2)-(ra+(rb-ra)*t)
    def ell(s,c,r,rot=0.):
        y,z=s.Y-c[1],s.Z-c[2];cs,sn=np.cos(rot),np.sin(rot);y,z=y*cs+z*sn,z*cs-y*sn;x=s.X-c[0];k0=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2);k1=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2);return k0*(k0-1)/np.maximum(k1,1e-6)
    def add(s,q,k=.03):
        h=np.maximum(k-np.abs(s.d-q),0)/k;s.d=np.minimum(s.d,q)-h*h*k*.25
    def sub(s,q,k=.02):
        h=np.maximum(k-np.abs(-s.d-q),0)/k;s.d=np.maximum(s.d,-q)+h*h*k*.25
    def mesh(s):
        v,f,_,_=measure.marching_cubes(s.d,0,spacing=(s.h,)*3);return v+s.lo,f
